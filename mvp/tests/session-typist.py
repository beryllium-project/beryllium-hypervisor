#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
"""The QEMU typist (planning/mvp-m7-plan.md, M7-4; D-11, Q8, Q15): a
console variant's session typed into its image under QEMU, the run judged
by tests/check-capture.py.

  session-typist.py run --qemu QEMU --firmware FW --elf BOOT_ELF
      --expect EXPECT --session SESSION --output DIR --toolchain T
      [--report REPORT] [--kernel IMAGE --dtb DTB] [--attempts N]
      [--step-timeout S] [--run-timeout S] [--build BUILD]
      [--pins PINS --role ROLE --tree DIR]
  session-typist.py suite --qemu QEMU --firmware FW --build BUILD
      --scenarios DIR --output ROOT [--toolchains "gcc clang"]
  session-typist.py --self-test

Purpose: run boots BOOT_ELF as tests/run-qemu.sh boots a variant (QEMU
virt k3-like, eight harts, 8 GiB, FW as -bios, the ELF as -kernel), its
UART a stdio chardev on the typist's pipes whose log, QEMU's own, is the
run's console.log, the bytes tests/run-qemu.sh's file chardev would hold
(the typist requires the bytes it read to be the same). It waits for
EXPECT's console_input ready lines (BE_MVP:15 INPUT_ARMED, BE_MVP:16 FOCUS
none, each shell's MVPINIT 11 line), then takes each step of the session
as the generator wrote it into EXPECT (tools/gen-scenario.py,
session_plan()): it types the step's bytes, one key per 10 ms, NONCE
replaced by the run's nonce, 16 hex digits from os.urandom (Q15), after
0.5 s of quiet for a typed line; then waits, each within 30 s, for the
step's lines in order: a focus pair's BE_MVP:16 FOCUS line, a line's echo
from its focused domain and the text the session expects, a negative's
BE_MVP:17 INPUT_DROP line (the reason's first) or, for a literal ~~, the
guest's echo. Then it waits for the run's end, hart 0's BE_MVP:14 or a
failure. For the plain monitor, the oracle sees the guest's shutdown
within the run's timeout (300 s by default, inside the shell images' run
budget, 2^35 ticks since 2027-01-01, 3,436 s at QEMU's timebase, 2^32 and
429 s before), reads all eight harts and the boot ELF's
first loadable word while the machine is stopped, then quits QEMU. The
typist runs the checker on console.log with typed.txt, nonce.txt, and the
session.
A run whose boot hart is a domain hart (the checker's REFUSED, Plan
revision M0-A.2) is made again, up to --attempts (8) in all.

M11-7: a session whose expectation declares the physical boundary runs as
tests/run-qemu.sh runs a boundary-on row: under its pair's tree in
plain PMP (-dtb BUILD/partition/SCENARIO/PAIR/plain/PAIR.dtb), admitted
only by the partition checker's record of that tree
(tests/check-boundary.py gate; refused, no QEMU starts), the oracle
reading the firmware's commit records (found through FW's ELF beside it,
with the lock's nm) and the declared words, and each attempt judged by
tests/check-boundary.py check as well (boundary.txt; an off session's is
NOT-APPLICABLE). Its boot is on hart 0, so it has one attempt.

B-10 (planning/mvp-m11-board-addendum.md; mvp/k3/firmware.mk's
k3-rehearsal): a session whose expectation names boundary.reset, the
rehearsal's form of a shell image, whose machine halts, runs as
tests/run-qemu.sh runs such a row: FW is the firmware role ROLE's build,
its SHA-256 the `firmware ROLE` line of PINS (k3/firmware-pins.txt) in
place of the lock's; the gate admits the tree without reset devices under
DIR (PAIR.dtb, PAIR-pmp.json, and its record, record.json), which a tree
built in (boundary.tree built-in) leaves off QEMU's command line; and the
oracle stops the machine HALT_SETTLE seconds after its halt line, the
commit record of QEMU's last hart (tests/run-qemu.sh's halt_line), only
that end passing. --pins, --role, and --tree go together, exactly for
such an expectation, whose reset must be halt.

Records, in DIR/attempt-N/: console.log (QEMU's log of the UART),
stdout.log (the bytes the typist read), qemu.txt (the command line, then
QEMU's messages), exit.txt (QEMU's status), typed.txt (every key with
its time after QEMU's start, its UTC time, its step, and its byte),
steps.txt (each wait's line and time), nonce.txt, session.txt (the
session's file and SHA-256, the expectation's, and the ELF's), check.txt
and result.json (the checker's), oracle.json (a full read, or CHERI's
fixed NOT-ATTACHED record), and boundary.txt; in DIR, attempts.tsv (with
each attempt's boundary, PMP mode, tree, and control hart) and
result.txt, last its BE_MVP_SESSION[TOOLCHAIN/IMAGE]: line.

suite runs every console variant whose expectation the generator wrote
(BUILD/gen/expect, BUILD/gen/te-poc/expect, BUILD/gen/anchor/expect: each
with a console_input section) for each toolchain in --toolchains its
expectation names, its image BUILD/variants/TOOLCHAIN/IMAGE/
be-mvp-boot.elf, its session under --scenarios, its scenario's authority
report, and anchor's measured domain's kernel and DTB as built, into
ROOT/TOOLCHAIN/IMAGE; then ROOT/sessions.tsv, every attempt's row, and
ROOT/sessions.txt, each run's line and last BE_MVP_SESSIONS: PASS|FAIL
sessions=N attempts=A refused=R. Exit 0 PASS, 1 FAIL, 2 usage.

Trust: a test driver; it writes only under DIR or ROOT, types only the
expectation's bytes, and reads no path from a record. FW is M-mode
firmware that sees the whole run, so before every QEMU launch its SHA-256
must be the tool lock's MVP_PIN_FIRMWARE_BIN_SHA256, or the typist exits
refusing it and no QEMU starts (the release's security review, S-01).

beryllium-cheri: as tests/run-qemu.sh, it reads BE_MVP_MONITOR (riscv, the
default, or cheri: each firmware's SBI version is 3.0, and the
checker's --monitor), BE_MVP_GUEST_PINS (the guest flavour's pins for the
checker, when set), and BE_MVP_QEMU_K3_LIKE=plic (planning/
cheri-platform.md; tools/cheri-check.sh sets all three), and, for the
CHERI-aware monitor only, BE_MVP_QEMU_CHERI_CPU, its addition to the CPU
string (cheri_pte=on from tools/cheri-check.sh; planning/
cheri-enforcement-plan.md, CE-2, Q7), which qemu.txt's command line
shows. suite's --build, and run's optional --build, is the checker's
--build-root, whose references it reads; without it, the checker's
default, build/mvp, the RISC-V monitor's tree. Under cheri, FW's pin is
the firmware line of guest/cheri-pins.txt in this tree, not the lock's.
The CHERI emulator's test finisher exits directly, outside QEMU's shutdown
request path, so its sessions keep the existing self-exit rule with no
oracle attached and the fixed NOT-ATTACHED record.

A slow console, as tests/run-qemu.sh's (no run of record): with
BE_MVP_QEMU_CONSOLE_TICKS=N, a whole positive decimal of one to nine
digits without a leading zero (anything else refused, exit 2; unset or
empty, nothing changes; not for the CHERI-aware monitor), each attempt's
QEMU starts under tests/slow_console.py run --relay in place of the stdio
chardev: QEMU's first serial port is a socket whose bytes the launcher
takes at one byte per N ticks of QEMU's 10 MHz timebase until the terminal
line, writing them to console.log and to the typist, whose keys it passes
to QEMU. Its record is console.json; one that does not pass fails the
attempt as the oracle's does. The boot, step, and run timeouts each grow
by the time that 2^20 bytes take at the rate (219 s at N=2083); the
tables (attempts.tsv, sessions.tsv) gain a last column console_ticks, and
result.txt's and sessions.txt's last lines a field console_ticks=N, which
the evidence tool (tools/evidence.py) does not take.
"""

import argparse
import contextlib
import dataclasses
import datetime
import hashlib
import io
import json
import os
import pathlib
import re
import select
import shlex
import shutil
import subprocess
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import qemu_oracle  # noqa: E402 pylint: disable=wrong-import-position
import slow_console  # noqa: E402 pylint: disable=wrong-import-position

CHECKER = HERE / "check-capture.py"
# The tool lock, whose MVP_PIN_FIRMWARE_BIN_SHA256 FW must have.
LOCK = HERE.parent / "tools" / "lock" / "tool-lock.conf"
FIRMWARE_PIN = "MVP_PIN_FIRMWARE_BIN_SHA256"
# beryllium-cheri: the CHERI-aware monitor's FW pin, the firmware line of
# guest/cheri-pins.txt in this tree (S-01 for that monitor).
CHERI_PINS = HERE.parent / "guest" / "cheri-pins.txt"
# tests/run-qemu.sh's k3-like machine and CPU, and its terminal markers.
MACHINE = "virt,aia=aplic-imsic,aia-guests=7"
CPU = ("rv64,h=true,sstc=true,svadu=false,svade=true,sv48=off,sv57=off,"
       "smstateen=true")
# beryllium-cheri: the CHERI QEMU (8.1) has no svade or svadu property;
# BE_MVP_QEMU_K3_LIKE=plic types on the plic machine instead, as
# tests/run-qemu.sh does.
if os.environ.get("BE_MVP_QEMU_K3_LIKE") == "plic":
    MACHINE, CPU = "virt", "rv64,h=true"
# beryllium-cheri: the monitor variant (tests/run-qemu.sh's
# BE_MVP_MONITOR): its firmware's SBI version, 3.0 for both variants, and
# the checker's arguments, with the guest flavour's pins when
# BE_MVP_GUEST_PINS names them.
MONITOR = os.environ.get("BE_MVP_MONITOR", "riscv")
FIRMWARE_SBI = {"riscv": "3.0", "cheri": "3.0"}.get(MONITOR)
CHECKED = (["--monitor", "cheri"] if MONITOR == "cheri" else []) + \
    (["--pins", os.environ["BE_MVP_GUEST_PINS"]]
     if os.environ.get("BE_MVP_GUEST_PINS") else [])
# beryllium-cheri: tests/run-qemu.sh's BE_MVP_QEMU_CHERI_CPU, the CHERI-aware
# monitor's addition to the CPU string (cheri_pte=on, the CHERI emulator's
# Zcheripte; planning/cheri-enforcement-plan.md, CE-2, Q7), which main()
# refuses for the RISC-V monitor and in any other form.
CHERI_CPU = os.environ.get("BE_MVP_QEMU_CHERI_CPU", "")
CHERI_CPU_FORM = re.compile(r"[a-z0-9_]+=[a-z0-9_]+"
                            r"(?:,[a-z0-9_]+=[a-z0-9_]+)*")
TERMINAL = re.compile(r"^(?:BE_MVP:14 SHUTDOWN|BE_MVP:FAIL|BE_K3_B3: FAIL)")
# B-10: tests/run-qemu.sh's halt_line and halt_settle, a halting run's end
# (self_test() holds them to that script's), and a role's pin line.
HALT_LINE = (r"^Domain commit hart7: (committed=0 pmp_faults=[0-9]+ "
             r"blocked_calls=[0-9]+ failed_calls=[0-9]+|pmpaddr8="
             r"(0x[0-9a-f]{16},){7}0x[0-9a-f]{16})\r?\n")
HALT_SETTLE = 2
ROLE_PIN = re.compile(r"firmware ([\w.-]+) sha256=([0-9a-f]{64}) "
                      r"bytes=[1-9][0-9]*")
PREFIX = re.compile(r"^BE_MVP_G([0-9]): ")
NONCE = "NONCE"
NONCE_BYTES = 8
KEY_DELAY, SETTLE = 0.01, 0.5
STEP_TIMEOUT, BOOT_TIMEOUT, RUN_TIMEOUT, GRACE = 30.0, 120.0, 300.0, 10.0
ATTEMPTS = 8
# The generated scenarios the suite reads, BUILD-relative, and anchor's
# measured domain's inputs (tests/run-qemu.sh's).
GENERATED = ("gen", "gen/te-poc", "gen/anchor")
MEASURED = ("guest/Image", "guest/mvp-guest-g1-anchor.dtb")
REPORT = "authority-report.json"
ATTEMPT_COLUMNS = ("toolchain", "run", "attempt", "boot_hart", "qemu_exit",
                   "verdict", "capture_sha256", "elf", "elf_sha256", "keys",
                   "steps", "seconds", "boundary", "pmp_mode", "dtb_sha256",
                   "control_hart")
# A slow console (tests/run-qemu.sh's BE_MVP_QEMU_CONSOLE_TICKS), main()'s
# to check: its launcher, the tables' last column, and the last lines'
# field.
CONSOLE_TICKS = os.environ.get("BE_MVP_QEMU_CONSOLE_TICKS", "")
SLOW_CONSOLE = HERE / "slow_console.py"
TABLE_COLUMNS = ATTEMPT_COLUMNS + (("console_ticks",) if CONSOLE_TICKS
                                   else ())
CONSOLE_CELL = (CONSOLE_TICKS,) if CONSOLE_TICKS else ()
CONSOLE_LAST = f" console_ticks={CONSOLE_TICKS}" if CONSOLE_TICKS else ""
# M11-7: the boundary's checker, the headers it reads, and the lock's nm.
BOUNDARY_CHECKER = HERE / "check-boundary.py"
LAYOUT_HEADER = HERE.parent / "src" / "mvp-layout.h"
BOUNDARY_HEADER = HERE.parent / "src" / "mvp-boundary.h"
NM_ROLE = "MVP_TOOL_cross_nm_command"
NAME = re.compile(r"[a-z0-9][a-z0-9.-]{0,63}")


class Stop(Exception):
    """A wait that did not end as the session needs."""


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def utc():
    now = datetime.datetime.now(datetime.timezone.utc)
    return f"{now:%Y-%m-%dT%H:%M:%S}.{now.microsecond // 1000:03d}Z"


def firmware_pin(lock=LOCK):
    """The lock's MVP_PIN_FIRMWARE_BIN_SHA256."""
    for line in lock.read_text(encoding="utf-8").splitlines():
        name, _, value = line.partition("=")
        if name == FIRMWARE_PIN and re.fullmatch(r"[0-9a-f]{64}", value):
            return value
    raise SystemExit(f"{lock} pins no OpenSBI binary ({FIRMWARE_PIN})")


def lock_command(name, lock=LOCK):
    """The lock's absolute command for role NAME."""
    for line in lock.read_text(encoding="utf-8").splitlines():
        key, _, value = line.partition("=")
        if key == name and value.startswith("/"):
            return value
    raise SystemExit(f"{lock} has no {name}")


def boundary_inputs(build, expect, toolchain, form=None):
    """A boundary-on expectation's pair's tree and tables (of the step it
    declares), the partition checker's record of them, and the partition
    authority, under BUILD as tests/run-qemu.sh finds them; a halting
    one's (B-10) in the directory FORM, the tree without reset devices of
    its firmware role; None for an off one."""
    boundary = expect.get("boundary")
    if not isinstance(boundary, dict):
        return None
    if not build:
        raise SystemExit("a boundary-on session needs --build")
    if ("reset" in boundary) != (form is not None):
        raise SystemExit("--pins, --role, and --tree are for a session "
                         "whose machine halts (boundary.reset), and it "
                         "needs them")
    if boundary.get("reset", "halt") != "halt":
        raise SystemExit(f"a session's reset is halt, not "
                         f"{boundary['reset']}")
    build, pair = pathlib.Path(build), boundary["pair"]
    scenario = expect["scenario"]
    tree = build / "partition" / scenario / pair / "plain"
    inputs = {"dtb": tree / f"{pair}.dtb",
              "tables": tree / f"{pair}-pmp.json",
              "record": build / "records" / "partition" / "plain" /
              toolchain / scenario / f"{pair}.json",
              "authority": build / "gen" / "partition" / scenario / REPORT}
    if form is not None:
        form = pathlib.Path(form)
        inputs.update(dtb=form / f"{pair}.dtb",
                      tables=form / f"{pair}-pmp.json",
                      record=form / "record.json")
    return inputs


def role_pin(pins, role):
    """The SHA-256 of PINS's one `firmware ROLE` line."""
    found = [match[2] for match in (
        ROLE_PIN.fullmatch(line) for line in pathlib.Path(pins).read_text(
            encoding="utf-8").splitlines()) if match and match[1] == role]
    if len(found) != 1:
        raise SystemExit(f"{pins} pins firmware {role} {len(found)} times, "
                         "not once: refused")
    return found[0]


def boundary_tool(*argv):
    """tests/check-boundary.py ARGV: (its exit status, its output)."""
    done = subprocess.run([sys.executable, "-I", "-B", str(BOUNDARY_CHECKER),
                           *argv], capture_output=True, text=True,
                          check=False)
    return done.returncode, (done.stdout + done.stderr).strip()


def cheri_firmware_pin(pins=CHERI_PINS):
    """guest/cheri-pins.txt's one firmware line's SHA-256."""
    found = [match[1] for match in (re.fullmatch(
        r"firmware fw_dynamic\.bin sha256=([0-9a-f]{64}) bytes=[0-9]+", line)
        for line in pins.read_text(encoding="utf-8").splitlines()) if match]
    if len(found) != 1:
        raise SystemExit(f"{pins} pins no CHERI firmware (one firmware line)")
    return found[0]


def expected_firmware(monitor, cheri_pins=CHERI_PINS, lock=LOCK):
    """FW's pin for MONITOR, and whose it is: the lock's for the RISC-V
    monitor, guest/cheri-pins.txt's for the CHERI-aware monitor."""
    if monitor == "cheri":
        return (cheri_firmware_pin(cheri_pins),
                "guest/cheri-pins.txt's firmware pin")
    return firmware_pin(lock), f"the lock's {FIRMWARE_PIN}"


def pinned_firmware(path, pin, source=f"the lock's {FIRMWARE_PIN}"):
    """Refuse FW at PATH unless its SHA-256 is PIN, SOURCE's."""
    digest = sha256(pathlib.Path(path).read_bytes())
    if digest != pin:
        raise SystemExit(f"--firmware {path} has SHA-256 {digest}, not "
                         f"{source} {pin}: refused")


class Lines:
    """The capture's complete lines as they arrive: each (stream, text),
    stream None for hart 0's and the loader's, else the domain whose
    prefix the line begins with, its text after the prefix."""

    def __init__(self):
        self.pending = b""
        self.rows = []

    def feed(self, data):
        self.pending += data
        *done, self.pending = self.pending.split(b"\n")
        for raw in done:
            text = raw.decode("utf-8", "replace").rstrip("\r")
            match = PREFIX.match(text)
            self.rows.append((int(match.group(1)), text[match.end():])
                             if match else (None, text))

    def find(self, wait, start, nonce):
        """The index of the first row at or after START that WAIT names,
        NONCE in place of the session's token; or None."""
        value = (wait.get("monitor") or wait.get("line") or
                 wait.get("contains")).replace(NONCE, nonce)
        for index in range(start, len(self.rows)):
            stream, text = self.rows[index]
            if "monitor" in wait:
                if stream is None and text == value:
                    return index
            elif stream == wait["domain"] and (
                    text == value if "line" in wait else value in text):
                return index
        return None

    def terminal(self):
        return any(stream is None and TERMINAL.match(text)
                   for stream, text in self.rows)


class Console:
    """The typist's side of QEMU's stdio chardev: what it reads, logged."""

    def __init__(self, qemu, log):
        self.qemu, self.log = qemu, log
        self.lines = Lines()
        self.data = bytearray()
        self.closed = False

    def write(self, data):
        os.write(self.qemu.stdin.fileno(), data)

    def read_some(self, timeout):
        if self.closed:
            time.sleep(timeout)
            return
        ready, _, _ = select.select([self.qemu.stdout], [], [], timeout)
        if not ready:
            return
        chunk = os.read(self.qemu.stdout.fileno(), 65536)
        if not chunk:
            self.closed = True
            return
        self.data += chunk
        self.log.write(chunk)
        self.log.flush()
        self.lines.feed(chunk)

    def wait(self, test, timeout, stage):
        deadline = time.monotonic() + timeout
        while True:
            found = test()
            if found is not None:
                return found
            if self.closed:
                raise Stop(f"{stage}: QEMU exited")
            if self.lines.terminal():
                raise Stop(f"{stage}: the run ended")
            if time.monotonic() >= deadline:
                raise Stop(f"{stage}: not within {timeout:g} s")
            self.read_some(0.05)

    def quiet(self, seconds):
        deadline = time.monotonic() + seconds
        while time.monotonic() < deadline:
            self.read_some(max(0.0, min(0.05, deadline - time.monotonic())))


class Record:
    """typed.txt and steps.txt."""

    def __init__(self, directory, started):
        self.typed = open(directory / "typed.txt", "w", encoding="ascii")
        self.typed.write("# session-typist.py's keys: seconds after QEMU's "
                         "start, UTC, the session step, the byte\n")
        self.steps = open(directory / "steps.txt", "w", encoding="utf-8")
        self.started = started
        self.keys = 0

    def stamp(self):
        return f"+{time.monotonic() - self.started:.3f} {utc()}"

    def key(self, step, byte):
        self.typed.write(f"{self.stamp()} step={step} key=0x{byte:02x}\n")
        self.typed.flush()
        self.keys += 1

    def note(self, text):
        self.steps.write(f"{self.stamp()} {text}\n")
        self.steps.flush()

    def close(self):
        self.typed.close()
        self.steps.close()


def type_bytes(console, record, step, data, delay):
    for byte in data:
        console.write(bytes([byte]))
        record.key(step, byte)
        time.sleep(delay)


def run_steps(console, record, section, nonce, args):
    """The ready lines, then every step: its keys, then its waits."""
    lines = console.lines
    cursor = 0
    for wait in section["ready"]:
        found = console.wait(lambda: lines.find(wait, 0, nonce),
                             args.boot_timeout, f"ready {wait}")
        record.note(f"ready line={found + 1} {json.dumps(wait)}")
        cursor = max(cursor, found + 1)
    for step in section["steps"]:
        typed = step["typed"].replace(NONCE, nonce).encode("ascii")
        if typed:
            if step["kind"] in ("send", "negative"):
                console.quiet(args.settle)
            cursor = len(lines.rows)
            record.note(f"step={step['index']} {step['kind']} "
                        f"{json.dumps(step['value'])} keys={len(typed)}")
            type_bytes(console, record, step["index"], typed, args.key_delay)
        for wait in step["waits"]:
            found = console.wait(
                lambda: lines.find(wait, cursor, nonce), args.step_timeout,
                f"step {step['index']} ({step['kind']} "
                f"{step['value']!r}) {wait}")
            record.note(f"step={step['index']} line={found + 1} "
                        f"{json.dumps(wait)}")
            cursor = found + 1


def stop_process(process, grace=0.0):
    """The legacy CHERI path's exit status, killing after GRACE."""
    try:
        return str(process.wait(timeout=grace))
    except subprocess.TimeoutExpired:
        pass
    process.kill()
    try:
        return f"killed:{process.wait(timeout=10)}"
    except subprocess.TimeoutExpired:
        return "killed:none"


def oracle_config(args, directory, lock, inputs):
    """The oracle's machine facts for one attempt into DIRECTORY: the boot
    ELF's first word; for a boundary-on session (INPUTS), the declared
    words (check-boundary.py words) and the firmware's commit records."""
    words, devices = [qemu_oracle.word_from_elf("boot-entry", args.elf)], ()
    if inputs:
        status, text = boundary_tool(
            "words", "--expect", args.expect, "--layout", str(LAYOUT_HEADER),
            "--boundary-header", str(BOUNDARY_HEADER), "--out",
            str(directory / "words.json"))
        if status:
            raise qemu_oracle.OracleError(f"the words: {text}")
        words += qemu_oracle.record_table_words(
            lock_command(NM_ROLE, lock),
            pathlib.Path(args.firmware).with_suffix(".elf"), 8)
        found = qemu_oracle.words_from_file(directory / "words.json")
        words += found.words
        devices = found.devices
    config = qemu_oracle.OracleConfig(
        8, "k3-like", bool(inputs), "readable", "readable", "absent",
        0x80000000, 0x200000000, tuple(words), "plain" if inputs else "none",
        devices)
    config.validate()
    return config


def attempt(args, expect, directory, session_sha, elf_sha, monitor=MONITOR,
            cheri_pins=CHERI_PINS, lock=LOCK, inputs=None):
    """One QEMU boot through the session into DIRECTORY; (QEMU's exit,
    the error that ended it early or None, keys, seconds). FW first, by
    its pin for MONITOR, before anything of the attempt is written; a
    boundary-on session (INPUTS, boundary_inputs()) under its tree; a
    form's (B-10) FW by its role's pin, under the tree that it carries."""
    role = getattr(args, "role", None)
    if role:
        pinned_firmware(args.firmware, role_pin(args.pins, role),
                        f"{args.pins}'s firmware {role} pin")
    else:
        pinned_firmware(args.firmware,
                        *expected_firmware(monitor, cheri_pins, lock))
    cpu = CPU + (f",{CHERI_CPU}" if CHERI_CPU else "")
    if directory.exists():
        shutil.rmtree(directory)
    directory.mkdir(parents=True)
    config = None
    if monitor != "cheri":
        try:
            config = oracle_config(args, directory, lock, inputs)
        except (qemu_oracle.OracleError, OSError,
                subprocess.CalledProcessError) as error:
            qemu_oracle.write_failure_record(directory / "oracle.json",
                                             "the oracle's setup failed")
            (directory / "exit.txt").write_text("killed:none\n",
                                                encoding="ascii")
            return "killed:none", f"oracle: setup failed: {error}", 0, 0.0
    nonce = os.urandom(NONCE_BYTES).hex()
    (directory / "nonce.txt").write_text(nonce + "\n", encoding="ascii")
    section = expect["console_input"]
    (directory / "session.txt").write_text(
        f"session={section['session']['file']} name="
        f"{section['session']['name']} sha256={session_sha} "
        f"steps={len(section['steps'])}\n"
        f"expect={pathlib.Path(args.expect).name} image={expect['image']} "
        f"sha256={sha256(pathlib.Path(args.expect).read_bytes())}\n"
        f"elf={args.elf} sha256={elf_sha}\n", encoding="utf-8")
    serial = ["-chardev",
              f"stdio,id=uart0,signal=off,logfile={directory / 'console.log'},"
              "logappend=off", "-serial", "chardev:uart0"]
    launcher = []
    if CONSOLE_TICKS:
        # A slow console: the launcher's socket in place of the stdio
        # chardev, its capture console.log, its record console.json.
        launcher = [sys.executable, "-I", "-B", str(SLOW_CONSOLE), "run",
                    "--ticks", CONSOLE_TICKS, "--capture",
                    str(directory / "console.log"), "--record",
                    str(directory / "console.json"), "--terminal",
                    TERMINAL.pattern, "--relay", "--"]
        serial = []
    argv = launcher + [
        args.qemu, "-machine", MACHINE, "-cpu", cpu, "-smp", "8", "-m", "8G",
        "-bios", args.firmware, "-kernel", args.elf, "-display", "none",
        "-no-reboot"] + serial
    boundary = expect.get("boundary") or {}
    if inputs and boundary.get("tree") != "built-in":
        argv += ["-dtb", str(inputs["dtb"])]
    # B-10: a halting run's end, tests/run-qemu.sh's.
    halting = qemu_oracle.RunLimits(
        0.0, GRACE, re.compile(TERMINAL.pattern.encode("ascii"), re.M),
        qemu_oracle.halt_limit(HALT_LINE, HALT_SETTLE, GRACE),
        HALT_SETTLE) if "reset" in boundary else None
    if monitor == "cheri":
        argv += ["-monitor", "none"]
    error, status = None, "none"
    with open(directory / "qemu.txt", "wb") as qemu_out, \
            open(directory / "stdout.log", "wb") as log:
        qemu_out.write(f"argv: {shlex.join(argv)}\n".encode())
        qemu_out.flush()
        started = time.monotonic()
        record = Record(directory, started)
        try:
            if monitor == "cheri":
                qemu_oracle.write_not_attached_record(
                    directory / "oracle.json")
                oracle = None
                qemu = subprocess.Popen(
                    argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                    stderr=qemu_out)
            else:
                oracle = qemu_oracle.OracleProcess.launch(
                    argv, config, directory / "oracle.json",
                    stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                    stderr=qemu_out)
                qemu = oracle.process
        except (qemu_oracle.OracleError, OSError):
            if monitor != "cheri":
                qemu_oracle.write_failure_record(
                    directory / "oracle.json", "QEMU or QMP setup failed")
            record.close()
            status = "killed:none"
            (directory / "exit.txt").write_text(status + "\n",
                                                encoding="ascii")
            detail = ("QEMU setup failed" if monitor == "cheri" else
                      "oracle: QEMU or QMP setup failed")
            return status, detail, 0, time.monotonic() - started
        console = Console(qemu, log)
        end_state, harness_reason = None, None
        try:
            try:
                run_steps(console, record, section, nonce, args)
                record.note("session typed")
            except Stop as stopped:
                error = str(stopped)
                record.note(f"stopped: {error}")
            deadline = started + args.run_timeout
            ended = None
            if halting:
                halting = dataclasses.replace(halting, deadline=deadline)
            seen = qemu_oracle.Seen()
            while not console.closed:
                if oracle is not None:
                    try:
                        end_state = oracle.poll_end()
                    except qemu_oracle.OracleError as failure:
                        error = (error + "; " if error else "") + str(failure)
                        break
                    if end_state is not None:
                        break
                console.read_some(0.1)
                if halting:
                    seen, harness_reason = qemu_oracle.decide(
                        bytes(console.data), time.monotonic(), seen, halting)
                    if harness_reason:
                        break
                    continue
                if ended is None and console.lines.terminal():
                    ended = time.monotonic()
                if ended is not None and time.monotonic() - ended >= GRACE:
                    harness_reason = "grace period after terminal marker"
                    break
                if time.monotonic() >= deadline:
                    harness_reason = "run timeout"
                    break
            if harness_reason:
                record.note(("oracle stop: " if oracle is not None else
                             "launcher stop: ") + harness_reason)
        finally:
            if oracle is None:
                status = stop_process(
                    qemu, GRACE if console.closed else 0.0)
            else:
                outcome = oracle.finish(end=end_state,
                                        harness_reason=harness_reason,
                                        halting=halting is not None)
                if not outcome.passed:
                    error = (error + "; " if error else "") + \
                        f"oracle: {outcome.detail}"
                status = qemu_oracle.launcher_exit(qemu.returncode)
            drain_deadline = time.monotonic() + 2
            while not console.closed and time.monotonic() < drain_deadline:
                console.read_some(0.1)
            for pipe in (qemu.stdin, qemu.stdout):
                try:
                    pipe.close()
                except OSError:
                    pass
            record.close()
    (directory / "exit.txt").write_text(status + "\n", encoding="ascii")
    seconds = time.monotonic() - started
    if CONSOLE_TICKS:
        verdict, detail = slow_console.judged(directory / "console.json")
        if verdict != "PASS":
            error = (error + "; " if error else "") + \
                f"oracle: console: {detail}"
    logged = (directory / "console.log").read_bytes()
    if logged != bytes(console.data):
        error = (error or "") + " QEMU's log of the UART is not the bytes " \
            "the typist read"
    return status, error, record.keys, seconds


def judge(args, directory, session):
    """The checker on DIRECTORY's capture: its verdict, the boot hart."""
    command = [sys.executable, "-B", str(CHECKER),
               str(directory / "console.log"), "--expect", args.expect,
               "--mode", "direct", *CHECKED, "--sbi-version", FIRMWARE_SBI,
               "--toolchain", args.toolchain, "--json",
               str(directory / "result.json"),
               "--typed", str(directory / "typed.txt"), "--nonce",
               str(directory / "nonce.txt"), "--session", str(session)]
    if args.report:
        command += ["--report", args.report]
    if args.kernel:
        command += ["--kernel", args.kernel, "--dtb", args.dtb]
    # beryllium-cheri: --build, the suite's or run's, is the checker's build
    # root, whose references it reads (its default, build/mvp, is the
    # RISC-V monitor's tree).
    if args.build:
        command += ["--build-root", str(args.build)]
    with open(directory / "check.txt", "wb") as out:
        subprocess.run(command, stdout=out, stderr=subprocess.STDOUT,
                       check=False)
    text = (directory / "check.txt").read_text(encoding="utf-8")
    verdict = re.search(r"^BE_MVP_RESULT: ([A-Z]+) ", text, re.M)
    try:
        fields = json.loads((directory / "result.json").read_text(
            encoding="utf-8"))["fields"]
    except (OSError, ValueError, KeyError):
        fields = {}
    return (verdict.group(1) if verdict else "none",
            fields.get("boot_hart", "none"),
            text.rstrip().splitlines()[-1] if text.strip() else "")


def judge_boundary(args, directory, inputs):
    """DIRECTORY's boundary.txt by tests/check-boundary.py: NOT-APPLICABLE
    for an off session; else its check of the run (its last line in the
    record whatever the verdict). The failure's line, or None."""
    out = str(directory / "boundary.txt")
    if not inputs:
        status, text = boundary_tool("not-applicable", "--out", out)
        return f"not-applicable: {text}" if status else None
    boundary_tool(
        "check", "--oracle", str(directory / "oracle.json"), "--console",
        str(directory / "console.log"), "--expect", args.expect, "--tables",
        str(inputs["tables"]), "--pmp-mode", "plain",
        "--partition-authority", str(inputs["authority"]), "--firmware-elf",
        str(pathlib.Path(args.firmware).with_suffix(".elf")), "--nm",
        lock_command(NM_ROLE), "--layout", str(LAYOUT_HEADER),
        "--boundary-header", str(BOUNDARY_HEADER), "--out", out)
    try:
        lines = pathlib.Path(out).read_text(encoding="utf-8").splitlines()
    except OSError:
        return "no boundary record"
    last = lines[-1] if lines else ""
    return None if last.startswith("BE_MVP_BOUNDARY: PASS ") else \
        (last or "no boundary record")


def run(args):
    """One session's run: attempts until one is not refused."""
    expect = json.loads(pathlib.Path(args.expect).read_text(encoding="utf-8"))
    section = expect.get("console_input")
    if not section:
        raise SystemExit(f"{args.expect} declares no console input")
    session = pathlib.Path(args.session)
    session_sha = sha256(session.read_bytes())
    if session_sha != section["session"]["sha256"]:
        raise SystemExit(f"{session} is not the session {args.expect} was "
                         f"generated from")
    elf_sha = sha256(pathlib.Path(args.elf).read_bytes())
    out = pathlib.Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    # A former run's records, and only those, go first.
    for old in out.glob("attempt-*"):
        if old.is_dir():
            shutil.rmtree(old)
    for name in ("attempts.tsv", "result.txt"):
        (out / name).unlink(missing_ok=True)
    label = f"{args.toolchain}/{expect['image']}"
    rows, verdict, refused, check, total = [], "none", 0, "", 0.0
    # M11-7: a boundary-on session's tree, admitted by its partition
    # record before any QEMU start; one attempt.
    inputs = boundary_inputs(getattr(args, "build", None), expect,
                             args.toolchain, getattr(args, "tree", None))
    limit, columns = args.attempts, ("off", "-", "-", "-")
    if inputs:
        status, text = boundary_tool(
            "gate", "--expect", args.expect, "--record",
            str(inputs["record"]), "--dtb", str(inputs["dtb"]), "--tables",
            str(inputs["tables"]))
        if status:
            line = (f"BE_MVP_SESSION[{label}]: FAIL attempts=0 refused=0 "
                    f"steps={len(section['steps'])} keys=0 seconds=0.0 "
                    f"({text.splitlines()[-1] if text else 'gate'})")
            (out / "result.txt").write_text(line + "\n", encoding="utf-8")
            print(line, flush=True)
            return False, []
        # M11-8: the tree's step, as the expectation declares it.
        limit, columns = 1, ("on", "plain", sha256(
            inputs["dtb"].read_bytes()), expect["boundary"]["control_hart"])
    for number in range(1, limit + 1):
        directory = out / f"attempt-{number}"
        status, error, keys, seconds = attempt(args, expect, directory,
                                               session_sha, elf_sha,
                                               inputs=inputs)
        verdict, hart, check = judge(args, directory, session)
        total += seconds
        if status != "0" and verdict == "PASS":
            verdict, check = "FAIL", f"QEMU's exit {status}"
        if error and "oracle:" in error:
            verdict, check = "FAIL", error
        if error and verdict == "PASS":
            verdict, check = "FAIL", error
        bounded = judge_boundary(args, directory, inputs)
        if bounded and verdict != "REFUSED":
            verdict, check = "FAIL", f"boundary: {bounded}; {check}"
        rows.append((args.toolchain, expect["image"], str(number), hart,
                     status, verdict,
                     sha256((directory / "console.log").read_bytes()),
                     getattr(args, "elf_label", None) or args.elf, elf_sha,
                     str(keys),
                     str(len(section["steps"])), f"{seconds:.1f}") + columns +
                    CONSOLE_CELL)
        if verdict != "REFUSED":
            break
        refused += 1
    if verdict == "REFUSED":
        verdict, check = "FAIL", "every attempt refused"
    (out / "attempts.tsv").write_text("\n".join(
        "\t".join(row) for row in [TABLE_COLUMNS] + rows) + "\n",
        encoding="utf-8")
    line = (f"BE_MVP_SESSION[{label}]: {verdict} attempts={len(rows)} "
            f"refused={refused} steps={len(section['steps'])} "
            f"keys={rows[-1][9]} seconds={rows[-1][11]}{CONSOLE_LAST} "
            f"({check})")
    (out / "result.txt").write_text(line + "\n", encoding="utf-8")
    print(line, flush=True)
    return verdict == "PASS", rows


def suite(args):
    """Every console variant's session, for each toolchain."""
    build, root = pathlib.Path(args.build), pathlib.Path(args.output)
    toolchains = args.toolchains.split()
    runs = []
    for generated in GENERATED:
        directory = build / generated
        for path in sorted((directory / "expect").glob("*.json")):
            expect = json.loads(path.read_text(encoding="utf-8"))
            if "console_input" not in expect:
                continue
            report = directory / REPORT
            for toolchain in toolchains:
                if toolchain not in expect["toolchains"]:
                    continue
                runs.append((toolchain, expect, path, report if
                             report.is_file() else None))
    if not runs:
        raise SystemExit(f"no console variant's expectation under {build}")
    for name in ("sessions.txt", "sessions.tsv"):
        (root / name).unlink(missing_ok=True)
    passed, rows, lines = 0, [], []
    for toolchain, expect, path, report in runs:
        image, scenario = expect["image"], expect["scenario"]
        if not NAME.fullmatch(image) or not NAME.fullmatch(scenario):
            raise SystemExit(f"{path} names image {image!r}")
        one = argparse.Namespace(**vars(args))
        one.toolchain, one.expect = toolchain, str(path)
        # The ELF as the evidence bundle binds it: BUILD-relative.
        one.elf_label = f"variants/{toolchain}/{image}/be-mvp-boot.elf"
        one.elf = str(build / one.elf_label)
        one.session = str(pathlib.Path(args.scenarios) / scenario /
                          expect["console_input"]["session"]["file"])
        one.report = str(report) if report else None
        one.kernel = one.dtb = None
        if "measurement" in expect:
            one.kernel, one.dtb = (str(build / name) for name in MEASURED)
        one.output = str(root / toolchain / image)
        ok, run_rows = run(one)
        passed += ok
        rows += run_rows
        lines.append((root / toolchain / image / "result.txt").read_text(
            encoding="utf-8").rstrip())
    refused = sum(row[5] == "REFUSED" for row in rows)
    verdict = "PASS" if passed == len(runs) else "FAIL"
    last = (f"BE_MVP_SESSIONS: {verdict} sessions={len(runs)} "
            f"attempts={len(rows)} refused={refused}" +
            ("" if verdict == "PASS" else f" failed={len(runs) - passed}") +
            CONSOLE_LAST)
    root.mkdir(parents=True, exist_ok=True)
    (root / "sessions.tsv").write_text("\n".join(
        "\t".join(row) for row in [TABLE_COLUMNS] + rows) + "\n",
        encoding="utf-8")
    (root / "sessions.txt").write_text("\n".join(lines + [last]) + "\n",
                                       encoding="utf-8")
    print(last)
    return 0 if verdict == "PASS" else 1


def self_test():
    """The line tracker and the waits on a synthetic capture, and the key
    record's form, as tests/check-capture.py reads it."""
    failed = 0
    lines = Lines()
    lines.feed(b"OpenSBI v1.6\r\nBE_MVP:15 INPUT_ARMED grants=g0,g1 prefix")
    lines.feed(b"=0x7e\nBE_MVP:16 FOCUS none\nBE_MVP_G0: # echo 0123456789abcd"
               b"ef\nBE_MVP_G1: 0123456789abcdef\nBE_MVP_G0: 0123456789abcdef"
               b"\nBE_MVP_G1: BE_MVP:16 FOCUS g1\nBE_MVP:16 FOCUS g1\nBE_MVP_G")
    nonce = "0123456789abcdef"
    cases = (
        ("the rows so far", len(lines.rows) == 8 and lines.pending ==
         b"BE_MVP_G"),
        ("a monitor line", lines.find({"monitor": "BE_MVP:16 FOCUS none"},
                                      0, nonce) == 2),
        ("a monitor line is never a domain's", lines.find(
            {"monitor": "BE_MVP:16 FOCUS g1"}, 0, nonce) == 7),
        ("an echo, the nonce in place", lines.find(
            {"domain": 0, "line": "# echo NONCE"}, 0, nonce) == 3),
        ("a domain's text, its own", lines.find(
            {"domain": 0, "contains": "NONCE"}, 4, nonce) == 5),
        ("not before START", lines.find(
            {"domain": 1, "contains": "NONCE"}, 5, nonce) is None),
        ("the loader's lines", lines.rows[0] == (None, "OpenSBI v1.6")),
        ("no terminal line", not lines.terminal()))
    lines.feed(b"0: x\nBE_MVP:14 SHUTDOWN type=0 reason=0\n")
    cases += (("the end", lines.terminal() and lines.rows[-2] == (0, "x")),)
    for name, ok in cases:
        failed += not ok
        print(f"{'ok  ' if ok else 'FAIL'} {name}")
    total = len(cases)
    scratch = pathlib.Path(os.environ.get("TMPDIR", ".")) / \
        f"session-typist-self-test-{os.getpid()}"
    scratch.mkdir(parents=True, exist_ok=True)
    try:
        record = Record(scratch, time.monotonic())
        record.key(3, 0x7e)
        record.key(3, 0x0d)
        record.close()
        rows = [line for line in (scratch / "typed.txt").read_text(
            encoding="ascii").splitlines() if not line.startswith("#")]
        ok = len(rows) == 2 and all(re.fullmatch(
            r"\+[0-9]+\.[0-9]{3} [0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9:]{8}\."
            r"[0-9]{3}Z step=3 key=0x(?:7e|0d)", row) for row in rows)
        firmware_cases = firmware_self_test(scratch)
        firmware_cases += boundary_self_test(scratch)
        firmware_cases += form_self_test(scratch)
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    failed += not ok
    total += 1
    print(f"{'ok  ' if ok else 'FAIL'} typed.txt's rows")
    for name, ok in firmware_cases:
        failed += not ok
        total += 1
        print(f"{'ok  ' if ok else 'FAIL'} {name}")
    print(f"BE_MVP_SESSION_TYPIST_SELF_TEST: {'PASS' if not failed else 'FAIL'}"
          f" cases={total} failed={failed}")
    return 0 if not failed else 1


def firmware_self_test(scratch):
    """FW by its pin, in SCRATCH: [(case, ok)]. A firmware passes against
    its own digest and, with one byte changed, is refused; and attempt(),
    given that firmware and a QEMU that records any start, refuses it
    against the lock's pin before QEMU starts or the attempt's directory
    is made."""
    firmware = scratch / "fw_dynamic.bin"
    firmware.write_bytes(bytes(range(256)) * 64)
    digest = sha256(firmware.read_bytes())

    def refused(action):
        try:
            action()
        except SystemExit as error:
            return "refused" in str(error)
        except Exception:  # pylint: disable=broad-except
            return False
        return False

    cases = [("a firmware against its own digest", not refused(
        lambda: pinned_firmware(firmware, digest)))]
    changed = bytearray(firmware.read_bytes())
    changed[len(changed) // 2] ^= 0x01
    firmware.write_bytes(bytes(changed))
    cases.append(("the firmware with one byte changed, refused", refused(
        lambda: pinned_firmware(firmware, digest))))
    started = scratch / "qemu-started"
    qemu = scratch / "qemu"
    qemu.write_text(f"#!/bin/sh\n: >{shlex.quote(str(started))}\n",
                    encoding="ascii")
    qemu.chmod(0o755)
    directory = scratch / "attempt-1"
    args = argparse.Namespace(firmware=str(firmware), qemu=str(qemu),
                              elf=str(firmware), expect=str(firmware),
                              run_timeout=1.0)
    cases.append(("a launch with that firmware, refused before QEMU starts",
                  refused(lambda: attempt(args, {}, directory, "0" * 64,
                                          "0" * 64)) and
                  not started.exists() and not directory.exists()))
    # beryllium-cheri: under cheri, FW by a scratch guest/cheri-pins.txt's
    # firmware line, beside a scratch lock: the bytes it pins pass; that
    # firmware with one byte changed, and the lock's pinned firmware, are
    # refused before QEMU starts.
    pinned, locked = scratch / "fw_cheri.bin", scratch / "fw_lock.bin"
    pinned.write_bytes(bytes(range(256)) * 64)
    locked.write_bytes(bytes(range(255, -1, -1)) * 64)
    pins, lock = scratch / "cheri-pins.txt", scratch / "tool-lock.conf"
    pins.write_text(f"firmware fw_dynamic.bin sha256={digest} bytes="
                    f"{len(changed)}\n", encoding="ascii")
    lock.write_text(f"{FIRMWARE_PIN}={sha256(locked.read_bytes())}\n",
                    encoding="ascii")

    def cheri_launch(path, name):
        run = argparse.Namespace(firmware=str(path), qemu=str(qemu),
                                 elf=str(path), expect=str(path),
                                 run_timeout=1.0)
        return refused(lambda: attempt(run, {}, scratch / name, "0" * 64,
                                       "0" * 64, "cheri", pins, lock)) and \
            not started.exists() and not (scratch / name).exists()
    cases += [
        ("under cheri, the firmware guest/cheri-pins.txt pins", not refused(
            lambda: pinned_firmware(pinned, *expected_firmware(
                "cheri", pins, lock)))),
        ("under cheri, that firmware with one byte changed, refused before "
         "QEMU starts", cheri_launch(firmware, "attempt-cheri-changed")),
        ("under cheri, the lock's pinned firmware, refused before QEMU "
         "starts", not refused(lambda: pinned_firmware(
             locked, *expected_firmware("riscv", pins, lock))) and
         cheri_launch(locked, "attempt-cheri-lock")),
    ]
    return cases


def boundary_self_test(scratch):
    """M11-7's session inputs, in SCRATCH: [(case, ok)]. An off
    expectation has none; a boundary-on one needs --build and names its
    pair's tree, tables, record, and authority under it; a session whose
    tree no partition record admits is refused (FAIL, no attempt) before
    any QEMU start; an off attempt's boundary.txt is NOT-APPLICABLE."""
    def refused(action):
        try:
            action()
        except SystemExit:
            return True
        return False

    on = {"image": "te-poc-shell", "scenario": "te-poc",
          "boundary": {"control_hart": "boot", "pair": "te-poc-shell",
                       "record": True, "harts": {
                           "0": "boot", "1": "confined", "2": "confined"}}}
    build = scratch / "build"
    inputs = boundary_inputs(str(build), on, "clang")
    tree = build / "partition" / "te-poc" / "te-poc-shell" / "plain"
    cases = [
        ("an off expectation has no boundary inputs",
         boundary_inputs(None, {"image": "x"}, "gcc") is None),
        ("a boundary-on expectation needs --build",
         refused(lambda: boundary_inputs(None, on, "gcc"))),
        ("a boundary-on session's tree, tables, record, and authority",
         inputs == {"dtb": tree / "te-poc-shell.dtb",
                    "tables": tree / "te-poc-shell-pmp.json",
                    "record": build / "records" / "partition" / "plain" /
                    "clang" / "te-poc" / "te-poc-shell.json",
                    "authority": build / "gen" / "partition" / "te-poc" /
                    REPORT})]
    session = scratch / "shell.json"
    session.write_text("{}\n", encoding="ascii")
    expect = scratch / "te-poc-shell.json"
    expect.write_text(json.dumps(dict(on, console_input={
        "session": {"sha256": sha256(session.read_bytes()), "file": "s",
                    "name": "s"}, "steps": [], "ready": []})),
                      encoding="ascii")
    tree.mkdir(parents=True)
    for path in (inputs["dtb"], inputs["tables"]):
        path.write_text("{}\n", encoding="ascii")
    started = scratch / "qemu-started"
    qemu = scratch / "qemu"
    qemu.write_text(f"#!/bin/sh\n: >{shlex.quote(str(started))}\n",
                    encoding="ascii")
    qemu.chmod(0o755)
    out = scratch / "session"
    args = argparse.Namespace(
        expect=str(expect), session=str(session), elf=str(session),
        output=str(out), toolchain="clang", build=str(build),
        attempts=8, qemu=str(qemu), firmware=str(session))
    with contextlib.redirect_stdout(io.StringIO()):
        ok, rows = run(args)
    cases.append((
        "a session whose tree no partition record admits: FAIL before QEMU",
        not ok and rows == [] and not started.exists() and
        not (out / "attempt-1").exists() and
        "FAIL attempts=0" in (out / "result.txt").read_text(
            encoding="utf-8")))
    directory = scratch / "attempt-off"
    directory.mkdir()
    cases.append(("an off attempt's boundary record is NOT-APPLICABLE",
                  judge_boundary(args, directory, None) is None and
                  (directory / "boundary.txt").read_text(
                      encoding="ascii").startswith(
                          "BE_MVP_BOUNDARY: NOT-APPLICABLE")))
    return cases


def form_self_test(scratch):
    """B-10's halting form, in SCRATCH: [(case, ok)]. Its end is
    tests/run-qemu.sh's; FW by its role's one pin line, any other refused
    before QEMU starts; its tree, tables, and record under --tree, which a
    session that does not halt refuses, as a halting one refuses its
    absence, and a reset other than halt."""
    def refused(action):
        try:
            action()
        except SystemExit:
            return True
        return False

    script = (HERE / "run-qemu.sh").read_text(encoding="utf-8").splitlines()
    firmware = scratch / "fw_form.bin"
    firmware.write_bytes(bytes(range(256)) * 16)
    digest = sha256(firmware.read_bytes())
    pins = scratch / "firmware-pins.txt"
    pins.write_text(f"firmware board sha256={'0' * 64} bytes=1\n"
                    f"firmware form-x sha256={digest} bytes=4096\n"
                    f"firmware form-y sha256={digest} bytes=4096\n"
                    f"firmware form-y sha256={digest} bytes=4096\n",
                    encoding="ascii")
    halting = {"image": "x", "scenario": "te-poc", "boundary": {
        "pair": "x", "record": True, "firmware": "board", "reset": "halt",
        "tree": "built-in"}}
    build, form = scratch / "form-build", scratch / "no-reset"
    started = scratch / "form-qemu-started"
    qemu = scratch / "form-qemu"
    qemu.write_text(f"#!/bin/sh\n: >{shlex.quote(str(started))}\n",
                    encoding="ascii")
    qemu.chmod(0o755)

    def launch(role, wanted):
        """A launch of FW as ROLE's: refused with WANTED before QEMU starts
        or its directory is made; or, WANTED None, past the pin (its
        directory made), to the oracle's setup, which a firmware that is
        no ELF fails before QEMU starts."""
        args = argparse.Namespace(
            firmware=str(firmware), qemu=str(qemu), elf=str(firmware),
            expect=str(firmware), run_timeout=1.0, pins=str(pins),
            role=role)
        try:
            attempt(args, halting, scratch / role, "0" * 64, "0" * 64)
            ok = wanted is None and (scratch / role).exists()
        except SystemExit as error:
            ok = wanted is not None and wanted in str(error) and \
                not (scratch / role).exists()
        return ok and not started.exists()

    return [
        ("a halting run's end is tests/run-qemu.sh's",
         f"halt_line='{HALT_LINE}'" in script and
         f"halt_settle={HALT_SETTLE}" in script),
        ("a role's firmware by its one pin line",
         role_pin(pins, "form-x") == digest and not refused(
             lambda: pinned_firmware(firmware, role_pin(pins, "form-x")))),
        ("a role's firmware, past its pin",
         launch("form-x", None)),
        ("a role without its pin, refused before QEMU starts",
         launch("form-z", "pins firmware form-z 0 times")),
        ("a role pinned twice, refused before QEMU starts",
         launch("form-y", "pins firmware form-y 2 times")),
        ("another role's firmware, refused before QEMU starts",
         launch("board", f"firmware board pin {'0' * 64}: refused")),
        ("a halting session's tree, tables, and record under --tree",
         boundary_inputs(str(build), halting, "gcc", str(form)) == {
             "dtb": form / "x.dtb", "tables": form / "x-pmp.json",
             "record": form / "record.json", "authority": build / "gen" /
             "partition" / "te-poc" / REPORT}),
        ("a halting session without --tree, refused",
         refused(lambda: boundary_inputs(str(build), halting, "gcc"))),
        ("--tree for a session that does not halt, refused",
         refused(lambda: boundary_inputs(str(build), {
             "image": "x", "scenario": "te-poc", "boundary": {
                 "pair": "x"}}, "gcc", str(form)))),
        ("a reset other than halt, refused",
         refused(lambda: boundary_inputs(str(build), {
             "image": "x", "scenario": "te-poc", "boundary": {
                 "pair": "x", "reset": "absent"}}, "gcc", str(form))))]


def main(argv):
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--self-test", action="store_true")
    commands = parser.add_subparsers(dest="command")
    for name in ("run", "suite"):
        command = commands.add_parser(name)
        command.add_argument("--qemu", required=True)
        command.add_argument("--firmware", required=True)
        command.add_argument("--output", required=True)
        command.add_argument("--attempts", type=int, default=ATTEMPTS)
        command.add_argument("--step-timeout", type=float,
                             default=STEP_TIMEOUT)
        command.add_argument("--boot-timeout", type=float,
                             default=BOOT_TIMEOUT)
        command.add_argument("--run-timeout", type=float, default=RUN_TIMEOUT)
        command.add_argument("--key-delay", type=float, default=KEY_DELAY)
        command.add_argument("--settle", type=float, default=SETTLE)
        if name == "run":
            command.add_argument("--elf", required=True)
            command.add_argument("--expect", required=True)
            command.add_argument("--session", required=True)
            command.add_argument("--toolchain", required=True,
                                 choices=("gcc", "clang"))
            command.add_argument("--report")
            command.add_argument("--kernel")
            command.add_argument("--dtb")
            # beryllium-cheri: the build tree, as suite's --build, for the
            # checker's build root.
            command.add_argument("--build")
            # B-10: a halting form's firmware role, its pin, and its tree.
            command.add_argument("--pins")
            command.add_argument("--role")
            command.add_argument("--tree")
        else:
            command.add_argument("--build", required=True)
            command.add_argument("--scenarios", required=True)
            command.add_argument("--toolchains", default="gcc clang")
    args = parser.parse_args(argv[1:])
    if args.self_test:
        return self_test()
    if args.command is None:
        parser.error("run, suite, or --self-test")
    if FIRMWARE_SBI is None:
        parser.error(f"BE_MVP_MONITOR={MONITOR} is neither riscv nor cheri")
    if CHERI_CPU and (MONITOR != "cheri" or
                      not CHERI_CPU_FORM.fullmatch(CHERI_CPU)):
        parser.error(f"BE_MVP_QEMU_CHERI_CPU={CHERI_CPU} is not property="
                     "value pairs for the CHERI-aware monitor "
                     "(BE_MVP_MONITOR=cheri)")
    if args.attempts < 1:
        parser.error("--attempts must be at least 1")
    if CONSOLE_TICKS:
        if not slow_console.TICKS_FORM.fullmatch(CONSOLE_TICKS):
            parser.error(f"BE_MVP_QEMU_CONSOLE_TICKS={CONSOLE_TICKS} is not a "
                         "whole positive number of ticks (one to nine "
                         "digits, no leading zero)")
        if MONITOR != "riscv":
            parser.error("BE_MVP_QEMU_CONSOLE_TICKS is for the RISC-V monitor "
                         f"alone, not BE_MVP_MONITOR={MONITOR}")
        # A slow console: each host-second limit of an attempt raised by
        # the time that 2^20 bytes take at its rate.
        rise = slow_console.raised(0, int(CONSOLE_TICKS))
        args.boot_timeout += rise
        args.step_timeout += rise
        args.run_timeout += rise
    if args.command == "run":
        if bool(args.kernel) != bool(args.dtb):
            parser.error("--kernel and --dtb go together")
        if len({bool(args.pins), bool(args.role), bool(args.tree)}) != 1:
            parser.error("--pins, --role, and --tree go together")
        return 0 if run(args)[0] else 1
    return suite(args)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
