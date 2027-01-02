#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2027 James Morris <jmorris@namei.org>
"""A serial console at a fixed rate under QEMU.

  slow_console.py run --ticks N [--timebase-hz HZ] --capture FILE
      --record FILE [--terminal REGEX] [--relay] -- QEMU ARG...
  slow_console.py result RECORD
  slow_console.py limit --ticks N [--timebase-hz HZ] SECONDS
  slow_console.py --self-test --scratch DIR [--quick]

Purpose: under QEMU a byte of the serial console costs the guest nothing,
so no run shows what a slow console does to the monitor. On the K3 board
the firmware's putc waits for every byte (its 8250 driver spins on the
line status register's THRE bit before each one), and the line carries
one byte per 2,083 ticks of the 24 MHz timebase (10 bits at 115,200
baud). run stands between its caller (the QEMU oracle, or the typist)
and QEMU, and takes the machine's serial output at one byte per N ticks
of the machine's timebase, HZ (QEMU's virt machine: 10 MHz), so that the
guest waits as it does on the board.

How: a Unix stream socket pair. QEMU gets one end as its first serial
port (-chardev socket,id=be-console,fd=M -serial chardev:be-console,
added after its arguments; the caller gives no -serial), and every other
descriptor that this process inherited (the oracle's QMP end) as it is;
this process keeps those open until it ends, so that its caller sees
QEMU's end only once the record is written. QEMU's end has its send
buffer shrunk first so that about 64 one-byte writes fill it, counted
before QEMU starts (the record's queue). QEMU's 16550 model keeps a byte
that the socket refuses, and its THRE bit clear, until the socket is
writable again (inference, checked below), so the guest's putc waits.
The other end, this process's, is read with a token bucket at the rate:
each step (5 ms) takes at most the bytes due, its credit never more than
10 ms of bytes, and none while nothing waits. The bytes go to the
capture (the file the oracle watches and the checker reads), and with
--relay to stdout too, while stdin's bytes go to QEMU (the typist's
keys). The socket is never closed or half-closed while QEMU runs. Pacing
ends at the first line that matches --terminal (the caller's terminal
pattern: after it nothing is judged in time, and the bytes still in
QEMU's UART when QEMU quits would be lost), and once QEMU has exited its
end is read to the end at once. QEMU dies with this process (its
parent-death signal is SIGKILL), takes SIGTERM, SIGINT, and SIGHUP from
it, and its exit status is this process's.

Record (RECORD, new, JSON, schema be-mvp-slow-console-v1): the rate as
stated (ticks_per_byte, timebase_hz, bytes_per_second), the queue
(one-byte writes that fill QEMU's end by default and as set, and the
most bytes seen waiting at a step), the bytes, those paced, where pacing
ended (the terminal line's end offset, or none), the credit lost while
bytes waited (behind_bytes: the reader was late), the effective rate
while paced (bytes_per_second scaled by paced / (paced + behind)), the
seconds the queue was never empty between two steps (saturated: the
guest waiting on the console), times in seconds from the start, input
bytes relayed, QEMU's exit, and a verdict: PASS, or FAIL when the reader
failed, the stream did not end within 5 s of QEMU's exit, or the
effective rate was under 95 % of the stated one; and, where the terminal
line was found, when the console was not slow for the run: no byte was
paced, QEMU having exited before the reader took one, or the bytes paced
fell short of the terminal line's end by more than QEMU's end of the
socket and its UART can hold when it quits (the queue's one-byte writes
and the 16550's FIFO), the rest read after its exit at once. A run with
no terminal line keeps its verdict by the rules before: its own judge
fails it. result prints the
verdict and its detail, tab-separated, and exits 0 for PASS; a missing or
malformed record is a FAIL. limit prints SECONDS raised by the time the
console needs for 2^20 bytes at the rate, the rule by which a run's own
host-second limits grow under a slow console.

N is a whole positive decimal of one to nine digits without a leading
zero; anything else is refused (exit 2) before QEMU starts, as are an
existing RECORD and a CAPTURE that is not a new or empty regular file.

Trust: a test harness; it writes only CAPTURE and RECORD (and, in its
self-test, under DIR), runs only the command it is given, and uses the
Python standard library only. What it says of QEMU's 16550 model is
inference: the self-test checks it against a stand-in writer that keeps a
refused byte as the model does, and a run's capture is judged as any.
"""

import argparse
import ctypes
import fcntl
import hashlib
import json
import math
import os
import pathlib
import re
import select
import signal
import socket
import stat
import struct
import subprocess
import sys
import termios
import time

SCHEMA = "be-mvp-slow-console-v1"
TICKS_FORM = re.compile(r"[1-9][0-9]{0,8}")
# QEMU's virt machine counts its timebase at 10 MHz
# (mvp/partition/base/k3-like-pmp.dts, timebase-frequency).
QEMU_TIMEBASE_HZ = 10_000_000
CHARDEV = "be-console"
QUEUE_WRITES = 64
STEP = 0.005
CREDIT = 0.010
EFFECTIVE_FLOOR = 0.95
# QEMU's 16550 model's FIFO (include/hw/char/serial.h, UART_FIFO_LENGTH, in
# the lock's QEMU 10.2.2): with the queue's one-byte writes, what may be
# in flight when QEMU quits, and so be read after its exit, unpaced. In
# the 73 records of the ten images at the board's rate that the console
# lane kept on cv0 (2027-01-01), every terminal line's end was read while
# paced (the bytes paced at or past it), so a good run ends inside this
# allowance by all of it.
UART_FIFO_BYTES = 16
END_WAIT = 5.0
LIMIT_BYTES = 1 << 20
LINE_MAX = 1 << 16
FILL_MAX = 1 << 20
PR_SET_PDEATHSIG = 1
FORWARDED = (signal.SIGTERM, signal.SIGINT, signal.SIGHUP)


class Refused(Exception):
    """An argument or an input that stops the run before QEMU starts."""


def whole(text, what):
    """TEXT as a whole positive number of the ticks' form, or Refused."""
    if not isinstance(text, str) or not TICKS_FORM.fullmatch(text):
        raise Refused(f"{what} {text!r} is not a whole positive number (one "
                      "to nine digits, no leading zero)")
    return int(text)


def raised(seconds, ticks, timebase_hz=QEMU_TIMEBASE_HZ):
    """SECONDS, a run's limit, raised by the time that 2^20 bytes take at
    one byte per TICKS ticks of TIMEBASE_HZ, rounded up to a second."""
    return seconds + math.ceil(LIMIT_BYTES * ticks / timebase_hz)


def queued(sock):
    """The bytes waiting to be read on SOCK (FIONREAD)."""
    return struct.unpack("i", fcntl.ioctl(sock.fileno(), termios.FIONREAD,
                                          b"\0\0\0\0"))[0]


def fill(sock):
    """One-byte writes into SOCK, non-blocking, until it refuses one."""
    count = 0
    while count < FILL_MAX:
        try:
            sock.send(b"\0")
        except BlockingIOError:
            return count
        count += 1
    raise Refused("the socket took 2^20 one-byte writes")


def drain(sock, count):
    """COUNT bytes read from SOCK and dropped."""
    while count > 0:
        count -= len(sock.recv(min(count, 65536)))


def size_queue(ours, theirs, writes=QUEUE_WRITES):
    """THEIRS' send buffer set so that about WRITES one-byte writes fill
    it: (one-byte writes by default, as set, the buffer as set). THEIRS is
    left non-blocking, as QEMU uses it."""
    theirs.setblocking(False)
    default = fill(theirs)
    drain(ours, default)
    if default < 1:
        raise Refused("the socket took no one-byte write")
    per_write = theirs.getsockopt(socket.SOL_SOCKET, socket.SO_SNDBUF) / \
        default
    # The kernel doubles the value given.
    theirs.setsockopt(socket.SOL_SOCKET, socket.SO_SNDBUF,
                      max(1, int(writes * per_write / 2)))
    limit = fill(theirs)
    drain(ours, limit)
    if limit < 1:
        raise Refused("the socket as set takes no one-byte write")
    return default, limit, theirs.getsockopt(socket.SOL_SOCKET,
                                             socket.SO_SNDBUF)


def open_capture(path):
    """The capture, opened to append: a new regular file, or an empty one
    (the oracle's caller makes it first); never through a symbolic link."""
    flags = os.O_WRONLY | os.O_APPEND | os.O_CREAT | os.O_NOFOLLOW | \
        os.O_CLOEXEC
    try:
        descriptor = os.open(path, flags, 0o644)
    except OSError as error:
        raise Refused(f"the capture {path} cannot be opened: "
                      f"{error.strerror}") from error
    info = os.fstat(descriptor)
    if not stat.S_ISREG(info.st_mode) or info.st_size != 0:
        os.close(descriptor)
        raise Refused(f"the capture {path} is not a new or empty regular "
                      "file")
    return descriptor


def write_all(descriptor, data):
    view = memoryview(data)
    while view:
        view = view[os.write(descriptor, view):]


def dies_with(parent):
    """A preexec function: the child gets SIGKILL when PARENT ends."""
    libc = ctypes.CDLL(None, use_errno=True)

    def setup():
        if libc.prctl(ctypes.c_int(PR_SET_PDEATHSIG),
                      ctypes.c_ulong(signal.SIGKILL), ctypes.c_ulong(0),
                      ctypes.c_ulong(0), ctypes.c_ulong(0)) != 0 or \
                os.getppid() != parent:
            os._exit(127)
    return setup


class Console:
    """One run: QEMU, its serial socket, and the paced reader."""

    def __init__(self, args):
        self.ticks = whole(args.ticks, "--ticks")
        self.timebase = whole(args.timebase_hz, "--timebase-hz")
        self.rate = self.timebase / self.ticks
        self.credit = max(1.0, self.rate * CREDIT)
        self.terminal = None
        if args.terminal:
            try:
                self.terminal = re.compile(args.terminal.encode("ascii"))
            except (re.error, UnicodeError) as error:
                raise Refused(f"--terminal is not a pattern: {error}") \
                    from error
        self.relay = args.relay
        self.command = list(args.qemu)
        if self.command[:1] == ["--"]:
            self.command = self.command[1:]
        if not self.command:
            raise Refused("no QEMU command after --")
        self.record = pathlib.Path(args.record)
        if self.record.exists() or self.record.is_symlink():
            raise Refused(f"the record {args.record} already exists")
        self.capture = open_capture(args.capture)
        self.qemu = None
        self.bytes = self.paced = self.input = self.peak = 0
        self.behind = self.saturated = 0.0
        self.offset = None
        self.partial = self.pending = b""
        self.stdin_open = self.relay
        self.times, self.at = {}, {}
        self.error = None
        self.eof = False

    def start(self):
        """The socket pair and QEMU, which gets one end and every other
        descriptor that this process inherited (the oracle's QMP end);
        those stay open here until this process ends, so that its caller
        sees QEMU's end only once the record is written."""
        self.ours, theirs = socket.socketpair(socket.AF_UNIX,
                                              socket.SOCK_STREAM)
        self.default, self.limit, self.sndbuf = size_queue(self.ours,
                                                           theirs)
        self.ours.setblocking(False)
        theirs.set_inheritable(True)
        argv = self.command + [
            "-chardev", f"socket,id={CHARDEV},fd={theirs.fileno()}",
            "-serial", f"chardev:{CHARDEV}"]
        streams = {"stdin": subprocess.DEVNULL, "stdout": 2} if \
            self.relay else {}
        self.started = time.monotonic()
        try:
            self.qemu = subprocess.Popen(argv, close_fds=False,
                                         preexec_fn=dies_with(os.getpid()),
                                         **streams)
        except OSError as error:
            raise Refused(f"QEMU did not start: {error.strerror}") from error
        finally:
            theirs.close()
        for number in FORWARDED:
            signal.signal(number, self.forward)
        if self.relay:
            os.set_blocking(0, False)

    def forward(self, number, _frame):
        if self.qemu is not None and self.qemu.poll() is None:
            self.qemu.send_signal(number)

    def mark(self, name):
        """When NAME first happened, in seconds from QEMU's start, and the
        bytes read by then."""
        if name not in self.times:
            self.times[name] = round(time.monotonic() - self.started, 6)
            self.at[name] = self.bytes

    def take(self, data):
        """DATA read from QEMU: the capture, the relay, and the terminal
        line, whose end ends pacing."""
        start = self.bytes
        self.bytes += len(data)
        self.mark("first_byte")
        write_all(self.capture, data)
        if self.relay:
            write_all(1, data)
        if self.offset is not None or self.terminal is None:
            return
        position = 0
        while True:
            newline = data.find(b"\n", position)
            if newline < 0:
                self.partial = (self.partial + data[position:])[-LINE_MAX:]
                return
            line = self.partial + data[position:newline]
            self.partial, position = b"", newline + 1
            if self.terminal.search(line.rstrip(b"\r")):
                self.offset = start + position
                self.mark("terminal")
                return

    def relay_input(self, readable):
        if self.stdin_open and 0 in readable:
            try:
                data = os.read(0, 4096)
            except BlockingIOError:
                data = None
            if data == b"":
                self.stdin_open = False
            elif data:
                self.pending += data
                self.input += len(data)
        if self.pending:
            try:
                sent = self.ours.send(self.pending)
            except BlockingIOError:
                sent = 0
            self.pending = self.pending[sent:]

    def serve(self):
        """The paced reader, until QEMU has exited and its end is read.
        Each step accrues the rate's credit; the credit is capped at
        CREDIT's bytes, and what the cap cuts while bytes waited through
        the whole step is behind_bytes; none is banked while nothing
        waits."""
        tokens, last, left = 0.0, time.monotonic(), 0
        exited = None
        while True:
            now = time.monotonic()
            if exited is None and self.qemu.poll() is not None:
                exited = now
                self.mark("qemu_exit")
            waiting = queued(self.ours)
            self.peak = max(self.peak, waiting)
            pacing = exited is None and self.offset is None
            if pacing:
                if left:
                    self.saturated += now - last
                tokens += (now - last) * self.rate
                if not waiting:
                    tokens = min(tokens, 1.0)
                elif tokens > self.credit:
                    if left:
                        self.behind += tokens - self.credit
                    tokens = self.credit
                want = int(tokens)
            else:
                want = 65536
            last, left = now, 0
            if want and waiting:
                data = self.ours.recv(min(want, waiting, 65536))
                if pacing:
                    tokens -= len(data)
                    self.paced += len(data)
                    left = waiting - len(data)
                self.take(data)
            elif exited is not None:
                try:
                    data = self.ours.recv(65536)
                except BlockingIOError:
                    data = None
                if data == b"":
                    self.eof = True
                    self.mark("eof")
                    return
                if data:
                    self.take(data)
                elif now - exited > END_WAIT:
                    self.error = "the stream did not end within " \
                        f"{END_WAIT:g} s of QEMU's exit"
                    return
            readable = [0] if self.stdin_open else []
            if not pacing:
                readable.append(self.ours)
            writable = [self.ours] if self.pending else []
            ready, _, _ = select.select(readable, writable, [], STEP)
            self.relay_input(ready)

    def finish(self):
        """The record; QEMU's exit status."""
        status = self.qemu.wait() if self.qemu is not None else None
        paced_total = self.paced + self.behind
        effective = self.rate * self.paced / paced_total if paced_total \
            else self.rate
        verdict, detail = "PASS", None
        if self.error:
            verdict, detail = "FAIL", self.error
        elif self.offset is not None and not self.paced and self.bytes:
            verdict = "FAIL"
            detail = (f"no byte was paced: QEMU exited before the reader "
                      f"took one, and all {self.bytes} bytes, the terminal "
                      f"line's end at {self.offset} among them, were read "
                      "after it")
        elif self.offset is not None and \
                self.offset - self.paced > self.limit + UART_FIFO_BYTES:
            verdict = "FAIL"
            detail = (f"the terminal line's end at {self.offset} was "
                      f"{self.offset - self.paced} bytes past the "
                      f"{self.paced} paced, more than the {self.limit} "
                      "one-byte writes of the queue and the "
                      f"{UART_FIFO_BYTES} bytes of the UART's FIFO hold "
                      "when QEMU quits: read after its exit, unpaced")
        elif effective < EFFECTIVE_FLOOR * self.rate:
            verdict = "FAIL"
            detail = (f"the console ran at {effective:.1f} bytes a second, "
                      f"under 95 % of {self.rate:.1f}")
        value = {
            "schema": SCHEMA,
            "ticks_per_byte": self.ticks,
            "timebase_hz": self.timebase,
            "bytes_per_second": round(self.rate, 3),
            "queue": {"default_writes": self.default,
                      "limit_writes": self.limit, "sndbuf": self.sndbuf,
                      "peak_bytes": self.peak},
            "credit_bytes": round(self.credit, 3),
            "bytes": self.bytes,
            "paced_bytes": self.paced,
            "terminal_offset": self.offset,
            "behind_bytes": round(self.behind, 3),
            "effective_bytes_per_second": round(effective, 3),
            "saturated_seconds": round(self.saturated, 6),
            "seconds": self.times,
            "bytes_at": self.at,
            "eof": self.eof,
            "input_bytes": self.input,
            "qemu_exit": status,
            "verdict": verdict,
            "detail": detail,
        }
        with open(self.record, "x", encoding="ascii") as out:
            out.write(json.dumps(value, indent=2) + "\n")
        print(f"BE_MVP_SLOW_CONSOLE: {verdict} {summary(value)}",
              file=sys.stderr, flush=True)
        return status


def summary(value):
    """A record's numbers, one line."""
    end = "terminal" if value["terminal_offset"] is not None else "exit"
    text = (f"ticks={value['ticks_per_byte']} "
            f"rate={value['bytes_per_second']:.1f} "
            f"bytes={value['bytes']} paced={value['paced_bytes']} "
            f"end={end} queue={value['queue']['limit_writes']} "
            f"peak={value['queue']['peak_bytes']} "
            f"behind={value['behind_bytes']:.1f} "
            f"effective={value['effective_bytes_per_second']:.1f} "
            f"saturated={value['saturated_seconds']:.2f}s")
    return text + (f" ({value['detail']})" if value["detail"] else "")


def exit_as(status):
    """This process ends as QEMU did: its status, or its signal."""
    if status is None:
        sys.exit(1)
    if status < 0:
        signal.signal(-status, signal.SIG_DFL)
        os.kill(os.getpid(), -status)
        sys.exit(128 - status)
    sys.exit(status)


def run(args):
    try:
        console = Console(args)
        console.start()
    except Refused as error:
        print(f"slow_console: REFUSED {error}", file=sys.stderr, flush=True)
        return 2
    try:
        console.serve()
    except OSError as error:
        console.error = f"the reader failed: {error}"
        if console.qemu.poll() is None:
            console.qemu.kill()
    exit_as(console.finish())
    return 1


def judged(path):
    """(VERDICT, DETAIL) of a record: its verdict and summary(), or FAIL
    where it is missing or malformed."""
    try:
        value = json.loads(pathlib.Path(path).read_text(encoding="ascii"))
        if value.get("schema") != SCHEMA or value.get("verdict") not in (
                "PASS", "FAIL"):
            raise ValueError("not a record of this tool")
        return value["verdict"], summary(value)
    except (OSError, ValueError, KeyError, TypeError) as error:
        return "FAIL", f"no console record ({error})"


def result(path):
    """A record's verdict and detail, tab-separated; exit 0 for PASS."""
    verdict, detail = judged(path)
    print(f"{verdict}\t{detail}")
    return 0 if verdict == "PASS" else 1


# ------------------------------------------------------------ self-test
WRITER = r'''
import fcntl, json, os, select, signal, socket, struct, sys, termios, time
argv = sys.argv[1:]
fd = int(argv[argv.index("-chardev") + 1].split("fd=")[1])
assert argv[-2:] == ["-serial", "chardev:be-console"], argv
out, mode = argv[0], argv[1]
sock = socket.socket(fileno=fd)
sock.setblocking(False)
with open(out + ".pid", "x") as handle:
    handle.write(str(os.getpid()))
if mode == "hang":
    time.sleep(60)
    sys.exit(0)
stream = open(argv[2], "rb").read()
mark = int(argv[3])
started = time.monotonic()
blocked = refused = 0.0
marked = None
echo = b""
for index, byte in enumerate(stream):
    if mode == "burst" and index == mark:
        break
    while True:
        try:
            sock.send(bytes([byte]))
            break
        except BlockingIOError:
            # A byte that the socket refused is kept, as the 16550 keeps
            # it, and sent again only once the socket says it is
            # writable; a refusal after that is one the model would
            # count towards dropping the byte.
            waited = time.monotonic()
            select.select([], [sock], [])
            blocked += time.monotonic() - waited
            try:
                sock.send(bytes([byte]))
                break
            except BlockingIOError:
                refused += 1
    if index + 1 == mark:
        marked = time.monotonic() - started
    ready, _, _ = select.select([sock], [], [], 0)
    if ready:
        echo += sock.recv(4096)
if mode == "burst":
    # The head taken by the reader (this end's send queue empty), then the
    # rest in one write, the buffer enlarged for it first, and the writer
    # gone at once: its last lines the reader can take only after its exit.
    deadline = time.monotonic() + 10
    while time.monotonic() < deadline and struct.unpack("i", fcntl.ioctl(
            fd, termios.TIOCOUTQ, b"\0\0\0\0"))[0]:
        time.sleep(0.005)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_SNDBUF, 1 << 20)
    sock.setblocking(True)
    sock.sendall(stream[mark:])
    os._exit(0)
ended = time.monotonic() - started
if mode == "echo":
    deadline = time.monotonic() + 2
    while len(echo) < int(argv[4]) and time.monotonic() < deadline:
        ready, _, _ = select.select([sock], [], [], 0.05)
        if ready:
            echo += sock.recv(4096)
with open(out, "x") as handle:
    json.dump({"bytes": len(stream), "seconds": ended, "blocked": blocked,
               "refused_after_writable": refused, "marked": marked,
               "echo": echo.hex()}, handle)
if mode.startswith("signal"):
    os.kill(os.getpid(), signal.SIGTERM)
sys.exit(int(mode[4:]) if mode.startswith("exit") else 0)
'''


def stream_bytes(count, terminal_at=None):
    """COUNT bytes of lines, each its number and a digest; with
    TERMINAL_AT, a terminal line whose newline ends there or just after."""
    data, number = bytearray(), 0
    while len(data) < count:
        if terminal_at is not None and len(data) >= terminal_at - 80 and \
                b"SHUTDOWN" not in data:
            data += b"BE_MVP:14 SHUTDOWN type=0 reason=0\r\n"
            continue
        digest = hashlib.sha256(str(number).encode()).hexdigest()
        data += f"line {number:06d} {digest[:40]}\r\n".encode("ascii")
        number += 1
    return bytes(data[:count])


def read_json(path):
    return json.loads(path.read_text(encoding="ascii")) if path.exists() \
        else None


def launch(scratch, name, stream, mode="exit0", mark=0, extra=(),
           ticks="2083", keys=None):
    """The launcher on the stand-in writer, KEYS on its stdin: (its
    status, the capture, the writer's record, the launcher's record or
    None, its stdout, seconds, its stderr, the case's directory)."""
    base = scratch / name
    base.mkdir()
    (base / "stream.bin").write_bytes(stream)
    command = [sys.executable, "-I", "-B", str(pathlib.Path(__file__)),
               "run", "--ticks", ticks, "--capture", str(base / "capture"),
               "--record", str(base / "record.json"), *extra, "--",
               sys.executable, "-I", "-B", str(scratch / "writer.py"),
               str(base / "writer.json"), mode, str(base / "stream.bin"),
               str(mark)]
    if keys is not None:
        command.append(str(len(keys)))
    feed = {"input": keys} if keys is not None else \
        {"stdin": subprocess.DEVNULL}
    started = time.monotonic()
    process = subprocess.run(command, stdout=subprocess.PIPE,
                             stderr=subprocess.PIPE, timeout=120,
                             check=False, **feed)
    seconds = time.monotonic() - started
    capture = (base / "capture").read_bytes() if \
        (base / "capture").exists() else b""
    return (process.returncode, capture, read_json(base / "writer.json"),
            read_json(base / "record.json"), process.stdout, seconds,
            process.stderr.decode("utf-8", "replace"), base)


def self_test(scratch, quick=False):
    scratch = pathlib.Path(scratch)
    scratch.mkdir(parents=True, exist_ok=False)
    (scratch / "writer.py").write_text(WRITER, encoding="ascii")
    cases, failures = 0, 0

    def check(name, ok, detail=""):
        nonlocal cases, failures
        cases += 1
        if not ok:
            failures += 1
            print(f"FAIL {name} {detail}")
        else:
            print(f"ok   {name}")

    rate = QEMU_TIMEBASE_HZ / 2083
    # Each form that is not a whole positive number, refused before the
    # writer starts; and the rule of the limits.
    for index, bad in enumerate(("0", "01", "-1", "2.5", "2083x", " 2083",
                                 "1234567890", "", "x")):
        status, capture, writer, record, _, _, text, base = launch(
            scratch, f"refuse-{index}", b"x", ticks=bad)
        check(f"ticks {bad!r} refused", status == 2 and record is None and
              not (base / "writer.json.pid").exists() and
              "REFUSED --ticks" in text, text.strip())
    check("the limit rule", raised(300, 2083) == 519 and
          raised(300, 1) == 301 and raised(10.5, 20830) == 10.5 + 2185,
          str(raised(300, 2083)))
    # An existing record, and a capture that is not empty, refused.
    base = scratch / "exists"
    base.mkdir()
    (base / "record.json").write_text("{}")
    status = subprocess.run(
        [sys.executable, "-I", "-B", __file__, "run", "--ticks", "2083",
         "--capture", str(base / "capture"), "--record",
         str(base / "record.json"), "--", "/bin/false"],
        capture_output=True, check=False).returncode
    check("an existing record refused", status == 2 and
          (base / "record.json").read_text() == "{}")
    (base / "full").write_bytes(b"x")
    status = subprocess.run(
        [sys.executable, "-I", "-B", __file__, "run", "--ticks", "2083",
         "--capture", str(base / "full"), "--record",
         str(base / "new.json"), "--", "/bin/false"],
        capture_output=True, check=False).returncode
    check("a capture with bytes refused", status == 2 and
          not (base / "new.json").exists())
    os.symlink(base / "empty", base / "link")
    status = subprocess.run(
        [sys.executable, "-I", "-B", __file__, "run", "--ticks", "2083",
         "--capture", str(base / "link"), "--record",
         str(base / "new.json"), "--", "/bin/false"],
        capture_output=True, check=False).returncode
    check("a capture through a link refused", status == 2 and
          not (base / "empty").exists())

    # Every byte, in order, and the status passed on.
    stream = stream_bytes(2048)
    status, capture, writer, record, _, _, text, _ = launch(
        scratch, "short", stream, mode="exit3")
    check("a short stream, byte for byte", capture == stream and
          record is not None and record["bytes"] == len(stream) and
          record["eof"], text.strip())
    check("the writer's status passed on", status == 3 and
          record["qemu_exit"] == 3, str(status))
    check("no byte refused once the socket was writable",
          writer["refused_after_writable"] == 0, str(writer))
    check("the queue as set", 0 < record["queue"]["limit_writes"] <=
          2 * QUEUE_WRITES and record["queue"]["peak_bytes"] <=
          record["queue"]["limit_writes"] + 2, str(record["queue"]))
    # A writer that ends by a signal: this process ends by it too.
    status, _, _, record, _, _, _, _ = launch(scratch, "signal",
                                              stream_bytes(256),
                                              mode="signal")
    check("the writer's signal passed on", status == -signal.SIGTERM and
          record["qemu_exit"] == -signal.SIGTERM, str(status))
    # The relay: stdout is the capture; stdin's bytes reach the writer.
    keys = b"echo 0123456789abcdef\r"
    status, capture, writer, record, stdout, _, text, _ = launch(
        scratch, "relay", stream_bytes(1024), mode="echo", extra=("--relay",),
        keys=keys)
    check("the relay's output is the capture", stdout == capture and
          len(capture) == 1024, text.strip())
    check("the relay's input reaches the writer",
          bytes.fromhex(writer["echo"]) == keys and
          record["input_bytes"] == len(keys), str(writer))
    # A record passes only if the console was slow for the run. A writer
    # gone before the reader took a byte (at a byte in 100 s, the reader
    # takes none while it paces): its terminal line, and every byte, read
    # after its exit, FAIL; with no terminal line, the verdict by the
    # rules before, PASS, its own judge failing such a run.
    line = b"BE_MVP:14 SHUTDOWN type=0 reason=0\r\n"
    terminal = ("--terminal", "BE_MVP:14 SHUTDOWN|BE_MVP:FAIL")
    tail = b"line 000000\r\n" + line
    _, capture, _, record, _, _, text, _ = launch(
        scratch, "unpaced", tail, ticks="999999999", extra=terminal)
    check("no byte paced, the terminal line after the exit: FAIL",
          capture == tail and record is not None and
          record["paced_bytes"] == 0 and
          record["terminal_offset"] == len(tail) and
          record["verdict"] == "FAIL" and
          "no byte was paced" in (record["detail"] or ""), text.strip())
    _, capture, _, record, _, _, text, _ = launch(
        scratch, "unpaced-no-terminal", tail, ticks="999999999")
    check("no byte paced, no terminal line: the verdict as before",
          capture == tail and record is not None and
          record["paced_bytes"] == 0 and record["terminal_offset"] is None
          and record["verdict"] == "PASS", text.strip())
    # A writer that writes its last lines at once, once the reader has
    # taken its head, and is gone: its terminal line's end more bytes past
    # those paced than the queue and the UART's FIFO hold (FAIL, the
    # numbers in the detail), and fewer (PASS). Neither case rests on how
    # soon a loaded machine shows the reader the writer's exit: the
    # reader paces at most the rate's bytes until it sees it, so the long
    # burst, 16 KiB, over three seconds at the board's rate, stays beyond
    # the allowance through a delay of a second or two; and the short one
    # passes whether the reader took some of it, all of it, or none
    # before it saw the exit. A reader late on a loaded machine may fail
    # the record by the rate's floor (the head is paced): the short one
    # then holds no detail of either rule above.
    head = stream_bytes(256)
    for name, rest, verdict in (
            ("beyond", stream_bytes(16384) + line, "FAIL"),
            ("within", b"x" * 32 + b"\r\n" + line, "PASS")):
        stream = head + rest
        _, capture, _, record, _, _, text, _ = launch(
            scratch, f"burst-{name}", stream, mode="burst", mark=len(head),
            extra=terminal)
        short = record["terminal_offset"] - record["paced_bytes"] if \
            record is not None and record["terminal_offset"] else None
        allowance = record["queue"]["limit_writes"] + UART_FIFO_BYTES if \
            record is not None else 0
        check(f"the terminal line after the exit, {name} the allowance: "
              f"{verdict}", capture == stream and short is not None and
              record["terminal_offset"] == len(stream) and
              record["paced_bytes"] >= len(head) and
              (short > allowance and record["verdict"] == "FAIL" and
               f"{record['terminal_offset']} was {short} bytes past the "
               f"{record['paced_bytes']} paced" in record["detail"]
               if verdict == "FAIL" else short <= allowance and
               (record["verdict"] == "PASS" or
                "under 95 %" in (record["detail"] or ""))),
              text.strip())
    # The launcher killed: the writer dies with it.
    base = scratch / "killed"
    base.mkdir()
    (base / "stream.bin").write_bytes(b"")
    launcher = subprocess.Popen(
        [sys.executable, "-I", "-B", __file__, "run", "--ticks", "2083",
         "--capture", str(base / "capture"), "--record",
         str(base / "record.json"), "--", sys.executable, "-I", "-B",
         str(scratch / "writer.py"), str(base / "writer.json"), "hang",
         str(base / "stream.bin"), "0"], stderr=subprocess.DEVNULL)
    pid_file = base / "writer.json.pid"
    deadline = time.monotonic() + 10
    while time.monotonic() < deadline and not (
            pid_file.exists() and pid_file.read_text().strip()):
        time.sleep(0.05)
    writer_pid = int(pid_file.read_text()) if pid_file.exists() and \
        pid_file.read_text().strip() else None
    launcher.kill()
    launcher.wait()
    gone = False
    deadline = time.monotonic() + 5
    while writer_pid and time.monotonic() < deadline:
        try:
            os.kill(writer_pid, 0)
        except ProcessLookupError:
            gone = True
            break
        time.sleep(0.05)
    check("the writer dies with the launcher", gone, str(writer_pid))
    # result: a passing record, a failing one, none.
    rec = scratch / "short" / "record.json"
    value = json.loads(rec.read_text())
    value.update(verdict="PASS", detail=None)
    (scratch / "passed.json").write_text(json.dumps(value))
    text = subprocess.run([sys.executable, "-I", "-B", __file__, "result",
                           str(scratch / "passed.json")],
                          capture_output=True, text=True, check=False)
    check("result of a passing record", text.returncode == 0 and
          text.stdout.startswith("PASS\tticks=2083 "), text.stdout)
    value.update(verdict="FAIL", detail="the console ran at 1.0 bytes a "
                 "second, under 95 % of 4800.8")
    (scratch / "failed.json").write_text(json.dumps(value))
    text = subprocess.run([sys.executable, "-I", "-B", __file__, "result",
                           str(scratch / "failed.json")],
                          capture_output=True, text=True, check=False)
    check("result of a failing record", text.returncode == 1 and
          text.stdout.startswith("FAIL\t") and "under 95 %" in text.stdout,
          text.stdout)
    text = subprocess.run([sys.executable, "-I", "-B", __file__, "result",
                           str(scratch / "none.json")],
                          capture_output=True, text=True, check=False)
    check("result of no record", text.returncode == 1 and
          text.stdout.startswith("FAIL\tno console record"), text.stdout)

    if not quick:
        # The rate over three seconds: never faster than stated, within
        # 3 % of it; the writer waited; every byte.
        count = int(3 * rate)
        stream = stream_bytes(count)
        status, capture, writer, record, _, seconds, text, _ = launch(
            scratch, "rate", stream)
        times, at = record["seconds"], record["bytes_at"]
        observed = (at["qemu_exit"] - at["first_byte"]) / \
            (times["qemu_exit"] - times["first_byte"])
        ahead = record["queue"]["limit_writes"] + record["credit_bytes"] + 2
        check("the rate within 3 %", abs(observed / rate - 1) <= 0.03,
              f"{observed:.1f} against {rate:.1f}")
        check("the effective rate recorded within 3 %",
              abs(record["effective_bytes_per_second"] / rate - 1) <= 0.03 and
              record["verdict"] == "PASS", summary(record))
        check("the writer waited", writer["blocked"] >=
              0.9 * (count - ahead) / rate and
              writer["refused_after_writable"] == 0, str(writer))
        check("every byte of the rate's stream", capture == stream and
              status == 0, str(status))
        check("the guest was kept waiting", record["saturated_seconds"] >=
              0.9 * (count - ahead) / rate, summary(record))
        # Pacing ends at the terminal line: the rest at once.
        head = int(0.5 * rate)
        tail = int(5 * rate)
        stream = stream_bytes(head + tail, terminal_at=head)
        end = stream.index(b"SHUTDOWN")
        end = stream.index(b"\n", end) + 1
        status, capture, writer, record, _, seconds, text, _ = launch(
            scratch, "terminal", stream, mark=end,
            extra=("--terminal", "BE_MVP:14 SHUTDOWN|BE_MVP:FAIL"))
        check("the terminal line's offset", record["terminal_offset"] == end,
              f"{record['terminal_offset']} against {end}")
        check("the rest after it at once", seconds < 3.0 and
              writer["seconds"] - writer["marked"] < 1.0 and
              capture == stream, f"{seconds:.2f} s, {writer}")
        check("only the head paced", end <= record["paced_bytes"] <=
              end + record["credit_bytes"] + record["queue"]["limit_writes"],
              summary(record))
    print(f"BE_MVP_SLOW_CONSOLE_SELF_TEST: {'PASS' if not failures else 'FAIL'}"
          f" cases={cases}{' quick' if quick else ''}")
    return 0 if not failures else 1


def main(argv):
    if argv[:1] == ["--self-test"]:
        parser = argparse.ArgumentParser(prog="slow_console.py")
        parser.add_argument("--self-test", action="store_true")
        parser.add_argument("--scratch", required=True)
        parser.add_argument("--quick", action="store_true")
        args = parser.parse_args(argv)
        return self_test(args.scratch, args.quick)
    parser = argparse.ArgumentParser(prog="slow_console.py")
    commands = parser.add_subparsers(dest="command", required=True)
    serve = commands.add_parser("run")
    serve.add_argument("--ticks", required=True)
    serve.add_argument("--timebase-hz", default=str(QEMU_TIMEBASE_HZ))
    serve.add_argument("--capture", required=True)
    serve.add_argument("--record", required=True)
    serve.add_argument("--terminal")
    serve.add_argument("--relay", action="store_true")
    serve.add_argument("qemu", nargs=argparse.REMAINDER)
    read = commands.add_parser("result")
    read.add_argument("record")
    limit = commands.add_parser("limit")
    limit.add_argument("--ticks", required=True)
    limit.add_argument("--timebase-hz", default=str(QEMU_TIMEBASE_HZ))
    limit.add_argument("seconds")
    args = parser.parse_args(argv)
    if args.command == "run":
        return run(args)
    if args.command == "result":
        return result(args.record)
    try:
        seconds = float(args.seconds)
        if not math.isfinite(seconds) or seconds <= 0:
            raise ValueError(args.seconds)
        value = raised(seconds, whole(args.ticks, "--ticks"),
                       whole(args.timebase_hz, "--timebase-hz"))
    except (Refused, ValueError) as error:
        print(f"slow_console: REFUSED {error}", file=sys.stderr)
        return 2
    print(int(value) if value == int(value) else value)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
