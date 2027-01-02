#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jmorris@namei.org>
"""M11-B's firmware rows: the board's firmware build as QEMU's rows boot
it, the rows' expectations, and the tree without reset devices.

  k3-firmware-rows.py board --pins FILE [--name NAME] --build DIR
                            --out DIR [--like ELF --nm NM]
  k3-firmware-rows.py expect --source DIR --out DIR
  k3-firmware-rows.py form --image NAME --descriptor D --expect FILE
                           --out FILE
  k3-firmware-rows.py summary --layout FILE --runs DIR --sessions DIR
                              [--run NAME ...] [--session NAME ...]
                              [--console-ticks N]
  k3-firmware-rows.py tree-check --base FILE --no-reset FILE --dtc DTC
                                 --scratch DIR
  k3-firmware-rows.py --self-test --scratch DIR --base FILE
                      --no-reset FILE --dtc DTC

Purpose: planning/mvp-m11-board-addendum.md, B-2's two tests, run as
rows of tests/run-qemu.sh (mvp/k3/firmware.mk), and the rehearsal's form
rows, one for each image that the board runs (B-10; k3-rehearsal).

board requires the build's fw_dynamic.bin (DIR/platform/generic/
firmware/) to have the SHA-256 and the size of the pins file's one
`firmware NAME` line (NAME board by default), and copies it, its ELF,
DIR's FIRMWARE-BUILD.txt, and the tree built in (DIR/fdt/board.dtb, as
board.dtb), if any, into OUT, a new directory. With --like, the build's
_fw_start, _fw_rw_start, and _fw_end (nm's) must be ELF's: a tree built
in that moved the firmware's regions is refused.

expect derives the rows' expectations from the generated ones under
--source (tools/gen-scenario.py's, which it never changes): k3-halt
from two-guests, under the board's firmware, whose one reset device
halts; k3-reset-absent from two-guests, with firmware-version's failure
at the monitor's first check, under a firmware with no reset device;
k3-halt-fallback from two-guests-off, under the board's firmware where
QEMU's own reset devices are present; and the sittings' two forms, each
under a build with its tree built in and QEMU's own tree handed over:
k3-first from two-guests-off, with a top-level halt mark (its firmware
halts with the boundary off), and k3-second from k3-halt, its boundary's
tree built in. Each is for GCC and QEMU alone. Sources of another form
are refused. OUT, a new directory,
gets expect/NAME.json and, beside expect/, the scenario header that
tools/gen-reference.py reads there.

form derives the rehearsal's form of one image that the board runs from
the image's own expectation FILE (tools/gen-scenario.py's, or
tools/gen-breach.py's for the board's hostile-monitor images), as expect
derives k3-second from two-guests's: the board's firmware configuration
with the tree without reset devices of the image's descriptor built in,
under QEMU's own tree, which the firmware replaces with its own, the run
ending in M-mode's halt after the commit records. FILE must be NAME's,
with the boundary on, paired with its descriptor D, with the commit
record, passing, and naming no firmware, reset, or tree; an expectation
of another image or of another form is refused. OUT, a new file, is for
GCC and QEMU alone, and the run is judged against the image's own
reference, which the expectation's other fields keep.

summary reads the rehearsal's records: tests/run-qemu.sh's under --runs
(its summary.txt, and each attempt's files, TOOLCHAIN-NAME.N.*) for each
--run NAME, and tests/session-typist.py's under --sessions (NAME/
result.txt, NAME/attempt-N/) for each --session NAME. For each, in that
order, a line: its verdict and attempts, and, of its last attempt's
measures, the one nearest its limit as a share of it, or the monitor's
FAIL line; then the last line, BE_MVP_K3_REHEARSAL: PASS or FAIL, with
the numbers of images and sessions, each image's verdict, and with
--console-ticks N, the ticks a byte of a console at the board's rate that
the runs were given (BE_MVP_QEMU_CONSOLE_TICKS), N and the records' rate.
With N, every image's own console record (its last attempt's
console.json, tests/slow_console.py's) must be there, of N ticks a byte,
its verdict PASS, and its run's or session's line must give
console_ticks=N; without N, no image may have a console record or a
console_ticks. The measures: each VS domain's ring_peak (its
DOMAIN_SHUTDOWN line) against
BE_MVP_RING_PEAK_BUDGET; each management request's service (hart 0's
MGMT lines) against the requester's window, BE_MVP_FAIL_ACK_TICKS, a
service above which is no failure by itself; each path of restart's judge
against half that window; the run's ticks (RUN_COMPLETE) against
BE_MVP_RUN_BUDGET, each limit from --layout (src/mvp-layout.h); and the
bytes that waited for a late reader of the console against what its
floor allows (tests/slow_console.py's EFFECTIVE_FLOOR of the paced
bytes).

tree-check compiles both trees with the lock's dtc and decompiles them
sorted: the tree without reset devices must be the plain base with its
poweroff and reboot nodes removed, its console named intel,xscale-uart,
then ns16550a, as tools/k3-recipe.py's step 4 names the board's, and
nothing else changed.

Trust: it reads its inputs, runs dtc on the two trees, and writes only
OUT or its scratch. Scope: M11-B, B-2's tests. Exit 0 pass, 1 fail or
refused, 2 usage.
"""

import argparse
import contextlib
import copy
import hashlib
import importlib.util
import io
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys

TAG = "BE_MVP_K3_FIRMWARE"
REHEARSAL = "BE_MVP_K3_REHEARSAL"
PIN = re.compile(r"firmware ([\w.-]+) sha256=([0-9a-f]{64}) "
                 r"bytes=([1-9][0-9]*)")
FIRMWARE = pathlib.PurePosixPath("platform/generic/firmware")
SOURCES = ("two-guests", "firmware-version", "two-guests-off")
ROWS = ("k3-halt", "k3-reset-absent", "k3-halt-fallback", "k3-first",
        "k3-second")
LAYOUT = ("_fw_start", "_fw_rw_start", "_fw_end")
NM_LINE = re.compile(r"([0-9a-f]+) [A-Za-z] (\S+)")
REMOVED = ("poweroff", "reboot")
# QEMU's console under soc: its node, its name in the base, and its names
# in the tree without reset devices.
CONSOLE = ("\t\tserial@10000000 {", '\t\t\tcompatible = "ns16550a";',
           '\t\t\tcompatible = "intel,xscale-uart", "ns16550a";')
CONFINED = {"0": "confined", "1": "confined", "2": "confined"}
CHANGES = {
    "k3-halt": "the board's firmware configuration (the candidate's with "
    "CONFIG_SBI_SYSTEM_RESET_HALT), built without a tree, on QEMU's "
    "k3-like tree without its reset devices: the halt device is the one "
    "reset device, so the run ends in M-mode's halt after the commit "
    "records (planning/mvp-m11-board-addendum.md, B-2)",
    "k3-reset-absent": "the candidate's pinned firmware on the same tree: "
    "the board's configuration is the candidate's with the one option "
    "CONFIG_SBI_SYSTEM_RESET_HALT, so this firmware is that configuration "
    "without the addition; it finds no reset device and offers no SRST, "
    "and the monitor's first check fails (B-2)",
    "k3-halt-fallback": "the board's firmware configuration with "
    "two-guests-off under QEMU's own tree, whose syscon reset devices "
    "the base prefers to the halt device: the run ends with QEMU's "
    "shutdown (B-2)",
    "k3-first": "the first sitting's form: the board's firmware "
    "configuration with the tree without reset devices built in, no "
    "descriptor, and two-guests-off, under QEMU's own tree, which the "
    "firmware replaces with its own: the run ends in M-mode's halt after "
    "the monitor's last line (B-1 to B-3)",
    "k3-second": "the second sitting's form: the board's firmware "
    "configuration with k3-halt's tree built in, and two-guests, under "
    "QEMU's own tree, which the firmware replaces with its own: k3-halt's "
    "end, against that build's tables (B-1 to B-3)",
}

# The rehearsal's form of an image (form()), and summary()'s inputs: the
# limits' names in src/mvp-layout.h, and the console's records' tool.
FORM = ("the rehearsal's form of {image}: the board's firmware "
        "configuration with the tree without reset devices of its "
        "descriptor {pair} built in, under QEMU's own tree, which the "
        "firmware replaces with its own: the run ends in M-mode's halt "
        "after the commit records (planning/mvp-m11-board-addendum.md, "
        "B-10)")
LIMITS = ("RING_PEAK_BUDGET", "FAIL_ACK_TICKS", "RUN_BUDGET")
DEFINE = re.compile(r"#define\s+BE_MVP_(\w+)\s+BE_MVP_C\((0x[0-9a-f]+)\)")
SLOW_CONSOLE = pathlib.Path(__file__).resolve().parents[1] / "tests" / \
    "slow_console.py"
IMAGE = re.compile(r"[a-z0-9][a-z0-9-]{0,63}")


class Refused(Exception):
    """An input of another form than this tool accepts."""


def require(condition, message):
    if not condition:
        raise Refused(message)


def new_directory(path):
    """PATH made afresh: it must not exist, and its parent must."""
    path = pathlib.Path(path)
    require(not path.exists() and not path.is_symlink(), f"{path} exists")
    path.mkdir(mode=0o700)
    return path


def regular(path):
    require(path.is_file() and not path.is_symlink(),
            f"{path} is not a regular file")
    return path


def pin(pins, name):
    """The SHA-256 and size that the pins file's one line for NAME gives."""
    found = []
    for line in regular(pathlib.Path(pins)).read_text(
            encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        match = PIN.fullmatch(line)
        require(match is not None, f"{pins}: not a pin line: {line!r}")
        if match.group(1) == name:
            found.append((match.group(2), int(match.group(3))))
    require(len(found) == 1,
            f"{pins} pins firmware {name} {len(found)} times, not once")
    return found[0]


def layout(listing):
    """_fw_start, _fw_rw_start, and _fw_end, each defined once in nm's
    LISTING."""
    found = {}
    for line in listing.splitlines():
        match = NM_LINE.fullmatch(line.strip())
        if match and match.group(2) in LAYOUT:
            require(match.group(2) not in found,
                    f"{match.group(2)} is defined twice")
            found[match.group(2)] = int(match.group(1), 16)
    require(set(found) == set(LAYOUT), "the ELF does not define " +
            ", ".join(sorted(set(LAYOUT) - set(found))))
    return found


def same_layout(mine, like):
    """MINE's firmware regions, from nm's listing, are LIKE's."""
    mine, like = layout(mine), layout(like)
    require(mine == like, "the tree built in moves the firmware's regions: " +
            ", ".join(f"{name} 0x{mine[name]:x}, not 0x{like[name]:x}"
                      for name in LAYOUT if mine[name] != like[name]))


def listed(nm, elf):
    done = subprocess.run([nm, "--", str(elf)], stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, check=False)
    require(done.returncode == 0, f"nm failed on {elf}")
    return done.stdout.decode("ascii", "replace")


def board(args):
    digest, size = pin(args.pins, args.name)
    build = pathlib.Path(args.build)
    binary = build / FIRMWARE / "fw_dynamic.bin"
    files = [regular(path) for path in (binary, binary.with_suffix(".elf"),
                                        build / "FIRMWARE-BUILD.txt")]
    tree = build / "fdt" / "board.dtb"
    if tree.exists() or tree.is_symlink():
        files.append(regular(tree))
    data = binary.read_bytes()
    actual = hashlib.sha256(data).hexdigest()
    require(actual == digest and len(data) == size,
            f"{binary} has SHA-256 {actual} and {len(data)} bytes, not "
            f"the pin's {digest} and {size}")
    if args.like:
        same_layout(listed(args.nm, files[1]), listed(args.nm, args.like))
    out = new_directory(args.out)
    for path in files:
        shutil.copyfile(path, out / path.name)
    print(f"{TAG}: PASS {args.name} sha256={digest} bytes={size}")


def load(path):
    try:
        value = json.loads(regular(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise Refused(f"{path}: {error}") from error
    require(isinstance(value, dict), f"{path} is not an object")
    return value


def derived(source, image):
    value = copy.deepcopy(source)
    value.update(image=image, toolchains=["gcc"], where=["qemu"],
                 change=CHANGES[image])
    return value


def rows(pair, earlier, off):
    """The rows' expectations, from two-guests's, firmware-version's, and
    two-guests-off's."""
    boundary = pair.get("boundary")
    require(isinstance(boundary, dict), "two-guests declares no boundary")
    require(boundary.get("pair") == "two-guests",
            "two-guests's boundary pair is not two-guests")
    require(boundary.get("control_hart") == "confined" and
            boundary.get("harts") == CONFINED,
            "two-guests's harts are not all confined")
    require(boundary.get("record") is True,
            "two-guests's boundary has no commit record")
    require(not {"firmware", "reset", "tree"} & set(boundary),
            "two-guests's boundary already names its firmware, reset, or "
            "tree")
    require(pair.get("outcome") == {"pass": True}, "two-guests does not pass")
    log = earlier.get("log")
    require(earlier.get("outcome") == {"fail": "boot", "after": "none"} and
            isinstance(log, dict) and log.get("run") == "pre-measurement"
            and log.get("terminal") == "none",
            "firmware-version is not the failure at the first check")
    require("boundary" not in off and "halt" not in off and
            off.get("outcome") == {"pass": True},
            "two-guests-off is not a passing run without the boundary")
    halt = derived(pair, "k3-halt")
    halt["boundary"].update(firmware="board", reset="halt")
    absent = derived(pair, "k3-reset-absent")
    absent["boundary"].update(reset="absent", harts={
        "0": "boot", "1": "never-started", "2": "never-started"})
    absent["outcome"] = dict(earlier["outcome"])
    absent["log"].update(run=log["run"], terminal=log["terminal"])
    first = derived(off, "k3-first")
    first["halt"] = {"firmware": "board", "tree": "built-in"}
    second = derived(pair, "k3-second")
    second["boundary"].update(firmware="board", reset="halt",
                              tree="built-in")
    return halt, absent, derived(off, "k3-halt-fallback"), first, second


def expect(args):
    source = pathlib.Path(args.source)
    values = rows(*(load(source / "expect" / f"{name}.json")
                    for name in SOURCES))
    header = regular(source / "mvp-scenario.h")
    out = new_directory(args.out)
    (out / "expect").mkdir(mode=0o700)
    for value in values:
        (out / "expect" / f"{value['image']}.json").write_text(
            json.dumps(value, indent=1, sort_keys=True) + "\n",
            encoding="utf-8")
    shutil.copyfile(header, out / header.name)
    print(f"{TAG}: PASS expect images={','.join(ROWS)}")


def form(source, image, descriptor):
    """The rehearsal's form of IMAGE, from SOURCE, its own expectation,
    whose boundary pairs it with its descriptor DESCRIPTOR."""
    require(source.get("image") == image, f"the expectation is "
            f"{source.get('image')!r}'s, not {image}'s")
    boundary = source.get("boundary")
    require(isinstance(boundary, dict), f"{image} declares no boundary")
    require(boundary.get("pair") == descriptor, f"{image}'s boundary pair "
            f"is {boundary.get('pair')!r}, not its descriptor {descriptor}")
    require(boundary.get("record") is True,
            f"{image}'s boundary has no commit record")
    require(not {"firmware", "reset", "tree"} & set(boundary),
            f"{image}'s boundary already names its firmware, reset, or tree")
    require("halt" not in source, f"{image} has a halt mark")
    require(source.get("outcome") == {"pass": True},
            f"{image} does not pass")
    value = copy.deepcopy(source)
    value.update(toolchains=["gcc"], where=["qemu"],
                 change=FORM.format(image=image, pair=descriptor))
    value["boundary"].update(firmware="board", reset="halt",
                             tree="built-in")
    return value


def form_command(args):
    require(IMAGE.fullmatch(args.image) and IMAGE.fullmatch(args.descriptor),
            f"the names {args.image!r} and {args.descriptor!r}")
    require(not os.path.lexists(args.out), f"{args.out} exists")
    value = form(load(pathlib.Path(args.expect)), args.image,
                 args.descriptor)
    with open(args.out, "x", encoding="utf-8") as out:
        out.write(json.dumps(value, indent=1, sort_keys=True) + "\n")
    print(f"{TAG}: PASS form image={args.image} pair={args.descriptor}")


def limits(layout):
    """The measures' limits, each defined once in LAYOUT's text."""
    found = {}
    for match in DEFINE.finditer(layout):
        if match.group(1) in LIMITS:
            require(match.group(1) not in found,
                    f"BE_MVP_{match.group(1)} is defined twice")
            found[match.group(1)] = int(match.group(2), 16)
    require(set(found) == set(LIMITS), "the layout does not define " +
            ", ".join(f"BE_MVP_{name}" for name in LIMITS
                      if name not in found))
    return found


def console_tool(path=SLOW_CONSOLE):
    """tests/slow_console.py, for its EFFECTIVE_FLOOR and its records'
    SCHEMA."""
    spec = importlib.util.spec_from_file_location("slow_console", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def measures(text, record, judge, bound, floor):
    """A last attempt's measure nearest its limit, from its capture TEXT,
    its console's RECORD (or None), and restart's judge's lines JUDGE,
    against BOUND (limits()) and FLOOR: (the share, its words), a FAIL
    line of the monitor first."""
    failing = [line.strip() for line in text.splitlines()
               if line.startswith("BE_MVP:FAIL")]
    if failing:
        return None, failing[0][:80]
    ring, window = bound["RING_PEAK_BUDGET"], bound["FAIL_ACK_TICKS"]
    found = []
    for match in re.finditer(r"DOMAIN_SHUTDOWN hart=\d+ domain=(\d+) .*?"
                             r"ring_peak=(0x[0-9a-f]+)", text):
        value = int(match[2], 16)
        found.append((value / ring, f"ring G{match[1]} {value:,} of "
                      f"{ring:,}"))
    for match in re.finditer(r"BE_MVP:MGMT hart=\d+ domain=(\d+) "
                             r"(?:run=\d+ )?seq=(\d+) fid=(\w+) .*"
                             r"service=(0x[0-9a-f]+)", text):
        value = int(match[4], 16)
        found.append((value / window, f"mgmt G{match[1]} {match[3]} "
                      f"seq={match[2]} {value:,} of {window:,}"))
    for line in judge:
        match = re.match(r"(path domain=1 run=(\d+)|call fid=(\w+)) .*"
                         r"path=(\d+) ", line)
        if match:
            value = int(match[4])
            what = f"restart into run {match[2]}" if match[2] else match[3]
            found.append((value / (window // 2), f"path {what} {value:,} "
                          f"of {window // 2:,}"))
    match = re.search(r"BE_MVP:13 RUN_COMPLETE .*ticks=(0x[0-9a-f]+)", text)
    if match:
        value = int(match[1], 16)
        found.append((value / bound["RUN_BUDGET"], f"run {value:,} of "
                      f"{bound['RUN_BUDGET']:,}"))
    if record:
        allowed = record["paced_bytes"] * (1 / floor - 1)
        found.append((record["behind_bytes"] / allowed if allowed else 0.0,
                      f"console behind {record['behind_bytes']:,.1f} bytes "
                      f"of {allowed:,.0f} allowed"))
    return max(found) if found else (0.0, "none")


def read_text(path):
    try:
        return pathlib.Path(path).read_text(encoding="utf-8",
                                            errors="replace")
    except OSError:
        return None


def read_record(path, schema):
    """A console record (tests/slow_console.py's, of SCHEMA), or None."""
    text = read_text(path)
    if text is None:
        return None
    try:
        value = json.loads(text)
    except ValueError as error:
        raise Refused(f"{path}: {error}") from error
    require(isinstance(value, dict) and value.get("schema") == schema and
            type(value.get("ticks_per_byte")) is int and value.get(
                "verdict") in ("PASS", "FAIL") and isinstance(
                    value.get("paced_bytes"), int) and isinstance(
                        value.get("behind_bytes"), (int, float)) and
            isinstance(value.get("bytes_per_second"), (int, float)),
            f"{path} is not a console record")
    return value


def console_problems(rows, wanted):
    """[failure] of ROWS' consoles, (name, _, _, its line's console_ticks,
    its console record) each, against WANTED, the ticks a byte given, or
    None: with them, each record there, of those ticks, PASS, and each
    line's console_ticks those; without, no record and no
    console_ticks."""
    found = []
    for name, _, _, ticks, record in rows:
        if wanted is None:
            if record is not None or ticks is not None:
                found.append(f"{name}: a console record or console_ticks, "
                             "with no ticks given")
        elif record is None:
            found.append(f"{name}: no console record")
        elif record["ticks_per_byte"] != wanted:
            found.append(f"{name}: a console record of "
                         f"{record['ticks_per_byte']} ticks a byte, not "
                         f"{wanted}")
        elif record["verdict"] != "PASS":
            found.append(f"{name}: its console record is "
                         f"{record['verdict']}")
        elif ticks != wanted:
            found.append(f"{name}: console_ticks={ticks} in its line, not "
                         f"{wanted}")
    return found


def console_field(line):
    """A last line's console_ticks, or None."""
    found = re.findall(r" console_ticks=([1-9][0-9]{0,8})(?= |$)", line)
    require(len(found) <= 1, f"two console_ticks in {line!r}")
    return int(found[0]) if found else None


def rehearsed(kind, name, line, last, record, judge, ticks, bound, floor):
    """One image's row: (verdict, line, the console's ticks, its record)
    from its verdict LINE, its last attempt's capture LAST, its console's
    RECORD, restart's judge's lines JUDGE, and its records' TICKS."""
    match = re.match(rf"BE_MVP_{kind}\[gcc/{re.escape(name)}\]: ([A-Z]+) "
                     r"attempts=([0-9]+) ", line or "")
    if not match or last is None:
        return "FAIL", "no record", ticks, None
    share, what = measures(last, record, judge, bound, floor)
    words = what if share is None else f"{what} ({share:.0%})"
    return match[1], f"attempts={match[2]} nearest: {words}", ticks, record


def summary(args):
    """The rehearsal's table and last line; 0 if every image passed."""
    try:
        return summarized(args)
    except (Refused, OSError) as error:
        print(f"{REHEARSAL}: FAIL ({error})")
        return 1


def summarized(args):
    bound = limits(pathlib.Path(args.layout).read_text(encoding="utf-8"))
    tool = console_tool()
    floor, schema = tool.EFFECTIVE_FLOOR, tool.SCHEMA
    wanted = args.console_ticks
    require(wanted is None or tool.TICKS_FORM.fullmatch(wanted),
            f"--console-ticks {wanted} is not ticks of their form")
    wanted = wanted and int(wanted)
    runs, sessions = pathlib.Path(args.runs), pathlib.Path(args.sessions)
    names = list(args.run) + list(args.session)
    require(names and all(IMAGE.fullmatch(name) for name in names) and
            len(set(names)) == len(names), f"the images {names}")
    table = read_text(runs / "summary.txt") or ""
    lines = table.splitlines()
    tail = [line for line in lines if line.startswith("BE_MVP_QEMU: ")]
    rows = []
    for name in args.run:
        found = [line for line in lines
                 if line.startswith(f"BE_MVP_QEMU[gcc/{name}]: ")]
        stems = sorted((int(path.name.split(".")[-3]), path) for path in
                       runs.glob(f"gcc-{name}.*.console.log")
                       if path.name.split(".")[-3].isdigit())
        last = stems[-1][1] if stems else None
        stem = str(last)[:-len(".console.log")] if last else ""
        rows.append((name, *rehearsed(
            "QEMU", name, found[-1] if found else None,
            read_text(last) if last else None,
            read_record(stem + ".console.json", schema) if last else None,
            (read_text(stem + ".restart.txt") or "").splitlines()
            if last else [], console_field(tail[-1]) if tail else None,
            bound, floor)))
    for name in args.session:
        result = read_text(sessions / name / "result.txt") or ""
        found = result.strip().splitlines()
        attempts = sorted(
            (int(path.name[8:]), path) for path in
            (sessions / name).glob("attempt-*")
            if path.name[8:].isdigit()) if (sessions / name).is_dir() \
            else []
        last = attempts[-1][1] if attempts else None
        rows.append((name, *rehearsed(
            "SESSION", name, found[-1] if found else None,
            read_text(last / "console.log") if last else None,
            read_record(last / "console.json", schema) if last else None,
            [],
            console_field(found[-1]) if found else None, bound, floor)))
    failed = [name for name, verdict, *_ in rows if verdict != "PASS"]
    failed += console_problems(rows, wanted)
    rates = {round(row[4]["bytes_per_second"], 1) for row in rows
             if row[4] is not None}
    console = "" if wanted is None else f" console_ticks={wanted}" + (
        f" rate={min(rates):.1f}" if len(rates) == 1 else "")
    if wanted is not None and len(rates) > 1:
        failed.append("the console records' rates differ")
    for name, verdict, words, _, _ in rows:
        print(f"{REHEARSAL}[gcc/{name}]: {verdict} {words}")
    print(f"{REHEARSAL}: {'FAIL' if failed else 'PASS'} "
          f"images={len(rows)} sessions={len(args.session)}{console} " +
          " ".join(f"{name}={verdict}" for name, verdict, *_ in rows) +
          (f" ({'; '.join(failed)})" if failed else ""))
    return 1 if failed else 0


def decompiled(dtc, source, scratch, name):
    """SOURCE compiled with its own directory on the include path, then
    decompiled with its nodes sorted."""
    source = pathlib.Path(source)
    dtb, dts = scratch / f"{name}.dtb", scratch / f"{name}.dts"
    for argv in ([dtc, "-q", "-I", "dts", "-O", "dtb", "-i",
                  str(source.parent), "-o", str(dtb), str(source)],
                 [dtc, "-q", "-s", "-I", "dtb", "-O", "dts", "-o", str(dts),
                  str(dtb)]):
        done = subprocess.run(argv, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, check=False)
        require(done.returncode == 0, f"dtc failed on {source}: " +
                done.stderr.decode("utf-8", "replace").strip())
    return dts.read_text(encoding="utf-8")


def top_nodes(text):
    """A decompiled tree's root children, each by name with its lines, and
    the root's other lines that hold anything."""
    lines, children, rest, index = text.splitlines(), {}, [], 0
    while index < len(lines):
        match = re.fullmatch(r"\t([^\s{}]+) \{", lines[index])
        if match:
            require("\t};" in lines[index:], f"node {match.group(1)} is "
                    "not closed")
            end = lines.index("\t};", index)
            require(match.group(1) not in children,
                    f"node {match.group(1)} twice")
            children[match.group(1)] = lines[index:end + 1]
            index = end + 1
            continue
        if lines[index].strip():
            rest.append(lines[index])
        index += 1
    return children, rest


def console(children):
    """The index, in soc's lines, of the compatible of QEMU's console."""
    soc = children.get("soc", [])
    require(CONSOLE[0] in soc, "the tree has no soc/serial@10000000")
    start = soc.index(CONSOLE[0])
    found = [index for index in range(start, soc.index("\t\t};", start))
             if soc[index].startswith("\t\t\tcompatible = ")]
    require(len(found) == 1, "the console has not one compatible")
    return found[0]


def tree_check(base, no_reset, dtc, scratch):
    """The number of root children that the tree without reset devices
    keeps, each the base's but for the console's names."""
    scratch = new_directory(scratch)
    whole, whole_rest = top_nodes(decompiled(dtc, base, scratch, "base"))
    cut, cut_rest = top_nodes(decompiled(dtc, no_reset, scratch, "no-reset"))
    for name in REMOVED:
        require(name in whole, f"the base has no {name} node")
        require(name not in cut,
                f"the tree without reset devices keeps {name}")
    lost = sorted(set(whole) - set(cut) - set(REMOVED))
    require(not lost, "the tree without reset devices also removes " +
            ", ".join(lost))
    added = sorted(set(cut) - set(whole))
    require(not added, "the tree without reset devices adds " +
            ", ".join(added))
    at, now = console(whole), console(cut)
    require(whole["soc"][at] == CONSOLE[1],
            "the base's console is not named ns16550a alone")
    require(cut["soc"][now] == CONSOLE[2], "the tree without reset devices "
            "does not name its console intel,xscale-uart, then ns16550a")
    whole["soc"][at] = CONSOLE[2]
    changed = sorted(name for name in cut if cut[name] != whole[name])
    require(not changed, "the tree without reset devices changes " +
            ", ".join(changed))
    require(cut_rest == whole_rest,
            "the tree without reset devices changes the root's properties")
    return len(cut)


def tree_command(args):
    kept = tree_check(args.base, args.no_reset, args.dtc, args.scratch)
    print(f"{TAG}: PASS tree-check removed={','.join(REMOVED)} kept={kept}")


def self_test(args):
    scratch = new_directory(args.scratch)
    passed = failed = 0

    def case(name, function, wanted=None):
        """FUNCTION passes, or, with WANTED, is refused with it."""
        nonlocal passed, failed
        try:
            function()
            ok, detail = wanted is None, "accepted"
        except Refused as error:
            ok, detail = wanted is not None and wanted in str(error), \
                str(error)
        passed, failed = passed + ok, failed + (not ok)
        print(f"{'ok  ' if ok else 'FAIL'} {name}: {detail}")

    # board: a stand-in build and its pin.
    build = scratch / "build"
    (build / FIRMWARE).mkdir(parents=True)
    binary = build / FIRMWARE / "fw_dynamic.bin"
    binary.write_bytes(b"a firmware\n")
    binary.with_suffix(".elf").write_bytes(b"its ELF\n")
    (build / "FIRMWARE-BUILD.txt").write_text("binary=x\n", encoding="ascii")
    digest = hashlib.sha256(b"a firmware\n").hexdigest()
    good = f"firmware board sha256={digest} bytes=11"
    runs = iter(range(1000))

    def board_case(lines, out=None, remove=None, name="board"):
        pins = scratch / f"pins-{next(runs)}.txt"
        pins.write_text("# header\n" + "".join(f"{line}\n" for line in lines),
                        encoding="ascii")
        if remove:
            remove.rename(remove.with_name(remove.name + ".away"))
        target = out or scratch / f"out-{next(runs)}"
        try:
            board(argparse.Namespace(pins=pins, name=name, build=build,
                                     out=target, like=None, nm=None))
        finally:
            if remove:
                remove.with_name(remove.name + ".away").rename(remove)
        require((target / "fw_dynamic.bin").read_bytes() == b"a firmware\n",
                "the copy is not the build's")

    other = good.replace("firmware board", "firmware other")
    case("board: the build has its pin", lambda: board_case([other, good]))
    case("board: no pin line for board", lambda: board_case(
        [other]), "pins firmware board 0 times")
    case("board: two pin lines for board", lambda: board_case(
        [good, good]), "pins firmware board 2 times")
    case("board: another SHA-256", lambda: board_case(
        [good.replace(digest, "0" * 64)]), "not the pin's")
    case("board: another size", lambda: board_case(
        [good.replace("bytes=11", "bytes=12")]), "not the pin's")
    case("board: a line of another form", lambda: board_case(
        [good + " extra"]), "not a pin line")
    case("board: no ELF beside the binary", lambda: board_case(
        [good], remove=binary.with_suffix(".elf")),
         "fw_dynamic.elf is not a regular file")
    (scratch / "taken").mkdir()
    case("board: OUT exists", lambda: board_case(
        [good], out=scratch / "taken"), "taken exists")
    case("board: the pin of another name", lambda: board_case(
        [good, other.replace(digest, "0" * 64)], name="other"),
         "not the pin's")

    def with_tree():
        (build / "fdt").mkdir()
        (build / "fdt" / "board.dtb").write_bytes(b"a tree\n")
        try:
            board_case([good], out=scratch / "tree-out")
        finally:
            shutil.rmtree(build / "fdt")
        require((scratch / "tree-out" / "board.dtb").read_bytes() ==
                b"a tree\n", "the tree built in is not copied")

    case("board: the tree built in, copied", with_tree)
    listing = ("0000000000000000 T _fw_start\n"
               "0000000000040000 A _fw_rw_start\n"
               "0000000000047000 A _fw_end\n")
    for name, mine, wanted in (
            ("the regions unmoved", listing, None),
            ("_fw_rw_start moved", listing.replace("40000 A", "80000 A"),
             "_fw_rw_start 0x80000, not 0x40000"),
            ("_fw_end missing", listing.replace(" _fw_end", " _fw_tail"),
             "does not define _fw_end"),
            ("_fw_end twice", listing + "0000000000047000 A _fw_end\n",
             "_fw_end is defined twice")):
        case(f"board --like: {name}", lambda mine=mine: same_layout(
            mine, listing), wanted)

    # expect: stand-ins of the three generated expectations.
    pair = {"image": "two-guests", "toolchains": ["gcc", "clang"],
            "outcome": {"pass": True},
            "log": {"run": "complete", "terminal": "before-shutdown"},
            "boundary": {"pair": "two-guests", "control_hart": "confined",
                         "harts": dict(CONFINED), "record": True}}
    earlier = {"image": "firmware-version", "where": ["qemu"],
               "outcome": {"fail": "boot", "after": "none"},
               "log": {"run": "pre-measurement", "terminal": "none"}}
    off = {"image": "two-guests-off", "where": ["qemu"],
           "outcome": {"pass": True},
           "log": {"run": "complete", "terminal": "before-shutdown"}}

    def made():
        halt, absent, fallback, first, second = rows(pair, earlier, off)
        require(halt["boundary"] == dict(pair["boundary"], firmware="board",
                                         reset="halt"), "k3-halt's boundary")
        require(absent["boundary"]["harts"] == {
            "0": "boot", "1": "never-started", "2": "never-started"} and
            absent["boundary"]["reset"] == "absent" and
            "firmware" not in absent["boundary"], "k3-reset-absent's boundary")
        require(absent["outcome"] == earlier["outcome"] and
                absent["log"] == earlier["log"], "k3-reset-absent's failure")
        require("boundary" not in fallback and fallback["outcome"] ==
                {"pass": True}, "k3-halt-fallback's form")
        require("boundary" not in first and first["halt"] == {
            "firmware": "board", "tree": "built-in"} and
            first["outcome"] == {"pass": True}, "k3-first's form")
        require(second["boundary"] == dict(halt["boundary"],
                                           tree="built-in"),
                "k3-second's boundary")
        for value, name in zip((halt, absent, fallback, first, second),
                               ROWS):
            require(value["image"] == name and value["toolchains"] == ["gcc"]
                    and value["where"] == ["qemu"] and
                    value["change"] == CHANGES[name], f"{name}'s fields")
        require(pair["image"] == "two-guests" and "reset" not in
                pair["boundary"], "a source was changed")

    case("expect: the five rows", made)

    def spoilt(source, change):
        def run():
            values = {"pair": copy.deepcopy(pair),
                      "earlier": copy.deepcopy(earlier),
                      "off": copy.deepcopy(off)}
            change(values[source])
            rows(values["pair"], values["earlier"], values["off"])
        return run

    for name, source, change, wanted in (
            ("no boundary", "pair", lambda v: v.pop("boundary"),
             "declares no boundary"),
            ("another pair", "pair",
             lambda v: v["boundary"].update(pair="te-poc"),
             "pair is not two-guests"),
            ("a hart not confined", "pair",
             lambda v: v["boundary"]["harts"].update({"2": "started"}),
             "not all confined"),
            ("the control hart not confined", "pair",
             lambda v: v["boundary"].update(control_hart="boot"),
             "not all confined"),
            ("no record", "pair",
             lambda v: v["boundary"].update(record=False),
             "has no commit record"),
            ("a reset already named", "pair",
             lambda v: v["boundary"].update(reset="halt"),
             "already names"),
            ("a tree already named", "pair",
             lambda v: v["boundary"].update(tree="built-in"),
             "already names"),
            ("two-guests failing", "pair",
             lambda v: v.update(outcome={"fail": "boot", "after": "none"}),
             "two-guests does not pass"),
            ("another failure", "earlier",
             lambda v: v.update(outcome={"fail": "launch", "after": "none"}),
             "not the failure at the first check"),
            ("a measured failure", "earlier",
             lambda v: v["log"].update(run="complete"),
             "not the failure at the first check"),
            ("an off copy with a boundary", "off",
             lambda v: v.update(boundary={"pair": "two-guests"}),
             "not a passing run without the boundary"),
            ("an off copy with a halt mark", "off",
             lambda v: v.update(halt={"firmware": "board"}),
             "not a passing run without the boundary")):
        case(f"expect: {name}", spoilt(source, change), wanted)

    source = scratch / "gen"
    (source / "expect").mkdir(parents=True)
    for name, value in zip(SOURCES, (pair, earlier, off)):
        (source / "expect" / f"{name}.json").write_text(
            json.dumps(value), encoding="utf-8")

    def written():
        expect(argparse.Namespace(source=source, out=scratch / "rows"))
        names = sorted(path.name for path in
                       (scratch / "rows" / "expect").iterdir())
        require(names == sorted(f"{name}.json" for name in ROWS),
                "the rows' files")

    case("expect: no scenario header", written, "mvp-scenario.h")
    (source / "mvp-scenario.h").write_text("#define X 1\n", encoding="ascii")
    case("expect: the files, and the header beside them", written)

    # form: a stand-in of an image's own expectation, and of a board image
    # that runs under another image's descriptor.
    own = {"image": "anchor", "scenario": "anchor",
           "toolchains": ["gcc", "clang"], "outcome": {"pass": True},
           "log": {"run": "complete", "terminal": "before-shutdown"},
           "boundary": {"pair": "anchor", "control_hart": "confined",
                        "harts": dict(CONFINED), "record": True}}
    hostile = copy.deepcopy(own)
    hostile["image"], hostile["boundary"]["pair"] = "k3-breach-g1", \
        "breach-g1"

    def formed(source, image, pair):
        def run():
            before = copy.deepcopy(source)
            value = form(source, image, pair)
            require(value["boundary"] == dict(
                source["boundary"], firmware="board", reset="halt",
                tree="built-in"), "the form's boundary")
            require(value["toolchains"] == ["gcc"] and value["where"] ==
                    ["qemu"] and value["change"] == FORM.format(
                        image=image, pair=pair), "the form's fields")
            require({key: item for key, item in value.items() if key not in
                     ("boundary", "toolchains", "where", "change")} ==
                    {key: item for key, item in source.items()
                     if key not in ("boundary", "toolchains")},
                    "the form's other fields")
            require(source == before, "the source was changed")
        return run

    case("form: an image's own", formed(own, "anchor", "anchor"))
    case("form: an image under another descriptor",
         formed(hostile, "k3-breach-g1", "breach-g1"))
    for name, change, image, pair, wanted in (
            ("another image's expectation", None, "te-poc", "anchor",
             "not te-poc's"),
            ("a board image's under another name", None, "breach-g1",
             "breach-g1", "not breach-g1's"),
            ("another descriptor", None, "anchor", "anchor-shell",
             "not its descriptor anchor-shell"),
            ("no boundary", lambda v: v.pop("boundary"), "anchor", "anchor",
             "declares no boundary"),
            ("no record", lambda v: v["boundary"].pop("record"), "anchor",
             "anchor", "has no commit record"),
            ("a firmware already named",
             lambda v: v["boundary"].update(firmware="board"), "anchor",
             "anchor", "already names"),
            ("a reset already named",
             lambda v: v["boundary"].update(reset="halt"), "anchor",
             "anchor", "already names"),
            ("a tree already named",
             lambda v: v["boundary"].update(tree="built-in"), "anchor",
             "anchor", "already names"),
            ("a halt mark", lambda v: v.update(halt={"firmware": "board"}),
             "anchor", "anchor", "has a halt mark"),
            ("a failing run",
             lambda v: v.update(outcome={"fail": "boot", "after": "none"}),
             "anchor", "anchor", "does not pass")):
        source = copy.deepcopy(hostile if image.endswith("breach-g1")
                               else own)
        if change:
            change(source)
        case(f"form: {name}", lambda source=source, image=image,
             pair=pair: form(source, image, pair), wanted)
    (scratch / "own.json").write_text(json.dumps(own), encoding="utf-8")

    def form_file(out, image="anchor"):
        form_command(argparse.Namespace(
            image=image, descriptor="anchor", expect=scratch / "own.json",
            out=out))
        require(json.loads(pathlib.Path(out).read_text(encoding="utf-8"))
                == form(own, "anchor", "anchor"), "the form's file")

    case("form: the file", lambda: form_file(scratch / "form.json"))
    case("form: OUT exists", lambda: form_file(scratch / "form.json"),
         "form.json exists")
    case("form: a name of another form", lambda: form_file(
        scratch / "other.json", image="Anchor"), "the names")

    # summary: stand-in records of two runs and one session, and the
    # limits' defines; each case on a fresh copy, changed.
    layout = ("#define BE_MVP_RING_PEAK_BUDGET\t\tBE_MVP_C(0x4000)\n"
              "#define BE_MVP_FAIL_ACK_TICKS\t\tBE_MVP_C(0x1000000)\n"
              "#define BE_MVP_RUN_BUDGET\t\tBE_MVP_C(0x100000000)\n")
    console = {"schema": "be-mvp-slow-console-v1", "ticks_per_byte": 2083,
               "bytes_per_second": 4800.768, "paced_bytes": 100000,
               "behind_bytes": 5000.0, "verdict": "PASS"}
    files = {
        "mvp-layout.h": layout,
        "runs/summary.txt":
        "BE_MVP_QEMU[gcc/anchor]: PASS attempts=1 refused=0 (x)\n"
        "BE_MVP_QEMU[gcc/restart]: PASS attempts=2 refused=1 (x)\n"
        "BE_MVP_QEMU: PASS runs=2 attempts=3 refused=1\n",
        "runs/gcc-anchor.1.console.log":
        "BE_MVP:11 DOMAIN_SHUTDOWN hart=1 domain=0 exits=3 "
        "ring_peak=0x2000\nBE_MVP:13 RUN_COMPLETE hart=0 "
        "ticks=0x10000000\n",
        "runs/gcc-restart.1.console.log": "BE_MVP:FAIL refused\n",
        "runs/gcc-restart.2.console.log":
        "BE_MVP:13 RUN_COMPLETE hart=0 ticks=0x80000000\n",
        "runs/gcc-restart.2.restart.txt":
        "path domain=1 run=2 decision=1 handoff=2 path=6291456 x\n",
        "sessions/anchor-shell/result.txt":
        "BE_MVP_SESSION[gcc/anchor-shell]: PASS attempts=1 refused=0 "
        "steps=4 keys=9 seconds=3.0 (x)\n",
        "sessions/anchor-shell/attempt-1/console.log":
        "BE_MVP:MGMT hart=0 domain=1 seq=3 fid=PAUSE result=0 "
        "service=0x400000\n"}
    slow = {"runs/gcc-anchor.1.console.json": console,
            "runs/gcc-restart.2.console.json": console,
            "sessions/anchor-shell/attempt-1/console.json": console}
    tables = iter(range(1000))

    def summarized_case(change, wanted, lines=(), ticks=None):
        def run():
            root = scratch / f"summary-{next(tables)}"
            made = dict(files)
            if change:
                change(made)
            for name, text in made.items():
                if text is None:
                    continue
                (root / name).parent.mkdir(parents=True, exist_ok=True)
                (root / name).write_text(
                    text if isinstance(text, str) else json.dumps(text),
                    encoding="utf-8")
            printed = io.StringIO()
            with contextlib.redirect_stdout(printed):
                status = summary(argparse.Namespace(
                    layout=root / "mvp-layout.h", runs=root / "runs",
                    sessions=root / "sessions", run=["anchor", "restart"],
                    session=["anchor-shell"], console_ticks=ticks))
            out = printed.getvalue().splitlines()
            require(status == (0 if out and " PASS " in out[-1] else 1),
                    f"the status {status}")
            for text in (wanted,) + tuple(lines):
                require(any(text in line for line in
                            (out[-1:] if text is wanted else out)),
                        f"no {text!r} in {out}")
        return run

    def console_on(made):
        made.update(slow)
        made["runs/summary.txt"] = made["runs/summary.txt"].replace(
            "refused=1\n", "refused=1 console_ticks=2083\n")
        made["sessions/anchor-shell/result.txt"] = made[
            "sessions/anchor-shell/result.txt"].replace(
                " (x)", " console_ticks=2083 (x)")

    def console_record(name, **change):
        """console_on, then the record NAME changed by CHANGE, or gone."""
        def run(made):
            console_on(made)
            made[name] = dict(console, **change) if change else None
        return run

    for name, change, wanted, lines, *ticks in (
            ("every image passed", None,
             f"{REHEARSAL}: PASS images=3 sessions=1 anchor=PASS "
             "restart=PASS anchor-shell=PASS",
             ("[gcc/anchor]: PASS attempts=1 nearest: ring G0 8,192 of "
              "16,384 (50%)",
              "[gcc/restart]: PASS attempts=2 nearest: path restart into "
              "run 2 6,291,456 of 8,388,608 (75%)",
              "[gcc/anchor-shell]: PASS attempts=1 nearest: mgmt G1 PAUSE "
              "seq=3 4,194,304 of 16,777,216 (25%)")),
            ("a run failed", lambda m: m.update({
                "runs/summary.txt": m["runs/summary.txt"].replace(
                    "restart]: PASS", "restart]: FAIL")}),
             f"{REHEARSAL}: FAIL images=3 sessions=1 anchor=PASS "
             "restart=FAIL", ()),
            ("a session without its result", lambda m: m.update({
                "sessions/anchor-shell/result.txt": None}),
             "anchor-shell=FAIL", ("[gcc/anchor-shell]: FAIL no record",)),
            ("a run without its capture", lambda m: m.update({
                "runs/gcc-anchor.1.console.log": None}),
             "anchor=FAIL", ("[gcc/anchor]: FAIL no record",)),
            ("the monitor's FAIL line", lambda m: m.update({
                "runs/gcc-anchor.1.console.log": "BE_MVP:FAIL run-timeout"
                "\n"}), f"{REHEARSAL}: PASS",
             ("nearest: BE_MVP:FAIL run-timeout",)),
            ("the console at the board's rate", console_on,
             f"{REHEARSAL}: PASS images=3 sessions=1 console_ticks=2083 "
             "rate=4800.8 anchor=PASS",
             ("[gcc/anchor]: PASS attempts=1 nearest: console behind "
              "5,000.0 bytes of 5,263 allowed (95%)",), "2083"),
            ("a session's line without the ticks given", lambda m: (
                console_on(m), m.update({
                    "sessions/anchor-shell/result.txt": files[
                        "sessions/anchor-shell/result.txt"]})),
             "(anchor-shell: console_ticks=None in its line, not 2083)", (),
             "2083"),
            ("no console record, with the ticks given", lambda m: (
                console_on(m), m.update({
                    "runs/gcc-restart.2.console.json": None,
                    "sessions/anchor-shell/attempt-1/console.json": None,
                    "runs/gcc-anchor.1.console.json": None})),
             "(anchor: no console record; restart: no console record; "
             "anchor-shell: no console record)", (), "2083"),
            ("one console record missing, with the ticks given",
             console_record("runs/gcc-restart.2.console.json"),
             f"{REHEARSAL}: FAIL images=3 sessions=1 console_ticks=2083 "
             "rate=4800.8 anchor=PASS restart=PASS anchor-shell=PASS "
             "(restart: no console record)", (), "2083"),
            ("one console record of other ticks", console_record(
                "sessions/anchor-shell/attempt-1/console.json",
                ticks_per_byte=1000),
             "(anchor-shell: a console record of 1000 ticks a byte, not "
             "2083)", (), "2083"),
            ("one console record FAIL", console_record(
                "runs/gcc-anchor.1.console.json", verdict="FAIL"),
             "(anchor: its console record is FAIL)", (), "2083"),
            ("one console record with no ticks given", lambda m: m.update(
                {"runs/gcc-anchor.1.console.json": console}),
             f"{REHEARSAL}: FAIL images=3 sessions=1 anchor=PASS "
             "restart=PASS anchor-shell=PASS (anchor: a console record or "
             "console_ticks, with no ticks given)", ()),
            ("a console record of another tool", console_record(
                "runs/gcc-anchor.1.console.json", schema="other"),
             "gcc-anchor.1.console.json is not a console record)", (),
             "2083"),
            ("ticks given of another form", console_on,
             f"{REHEARSAL}: FAIL (--console-ticks 02083 is not ticks of "
             "their form)", (), "02083"),
            ("a limit not defined", lambda m: m.update({
                "mvp-layout.h": layout.replace("RUN_BUDGET", "RUN_LIMIT")}),
             f"{REHEARSAL}: FAIL (the layout does not define "
             "BE_MVP_RUN_BUDGET)", ()),
            ("a limit defined twice", lambda m: m.update({
                "mvp-layout.h": layout + layout.splitlines()[0] + "\n"}),
             "BE_MVP_RING_PEAK_BUDGET is defined twice", ())):
        case(f"summary: {name}", summarized_case(change, wanted, lines,
                                                 *ticks))

    # tree-check: the committed rule, and wrong forms of it beside a copy
    # of the base.
    trees = scratch / "trees"
    trees.mkdir()
    base = pathlib.Path(args.base)
    shutil.copyfile(base, trees / base.name)
    rule = pathlib.Path(args.no_reset).read_text(encoding="utf-8")
    deleted = "\t/delete-node/ poweroff;\n\t/delete-node/ reboot;\n"
    require(rule.count(deleted) == 1, "the rule's two deletions")
    names = '"intel,xscale-uart", "ns16550a"'
    named = "&{/soc/serial@10000000} {\n\tcompatible = " + names + ";\n};\n"
    require(rule.count(named) == 1, "the rule's console")
    count = iter(range(1000))

    def tree_case(text):
        def run():
            index = next(count)
            path = trees / f"rule-{index}.dts"
            path.write_text(text, encoding="utf-8")
            tree_check(trees / base.name, path, args.dtc,
                       scratch / f"tree-{index}")
        return run

    case("tree-check: the committed rule", tree_case(rule))
    for name, text, wanted in (
            ("reboot kept", rule.replace("\t/delete-node/ reboot;\n", ""),
             "keeps reboot"),
            ("a third node removed",
             rule.replace(deleted, deleted + "\t/delete-node/ chosen;\n"),
             "also removes chosen"),
            ("a node added",
             rule.replace(deleted, deleted + "\textra {\n\t};\n"),
             "adds extra"),
            ("another node changed",
             rule.replace(deleted, deleted + "\tchosen {\n"
                          "\t\tbootargs = \"x\";\n\t};\n"),
             "changes chosen"),
            ("a root property changed",
             rule.replace(deleted, "\tmodel = \"x\";\n" + deleted),
             "changes the root's properties"),
            ("the console named as QEMU's alone", rule.replace(named, ""),
             "does not name its console"),
            ("the console's two names swapped", rule.replace(
                names, '"ns16550a", "intel,xscale-uart"'),
             "does not name its console")):
        case(f"tree-check: {name}", tree_case(text), wanted)

    print(f"{TAG}_SELF_TEST: {'PASS' if not failed else 'FAIL'} "
          f"cases={passed + failed}")
    return 0 if not failed else 1


def main(argv):
    parser = argparse.ArgumentParser(prog="k3-firmware-rows.py")
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--scratch")
    parser.add_argument("--base")
    parser.add_argument("--no-reset")
    parser.add_argument("--dtc")
    commands = parser.add_subparsers(dest="command")
    command = commands.add_parser("board")
    command.add_argument("--pins", required=True)
    command.add_argument("--name", default="board")
    command.add_argument("--build", required=True)
    command.add_argument("--out", required=True)
    command.add_argument("--like")
    command.add_argument("--nm")
    command = commands.add_parser("expect")
    command.add_argument("--source", required=True)
    command.add_argument("--out", required=True)
    command = commands.add_parser("form")
    for name in ("--image", "--descriptor", "--expect", "--out"):
        command.add_argument(name, required=True)
    command = commands.add_parser("summary")
    for name in ("--layout", "--runs", "--sessions"):
        command.add_argument(name, required=True)
    command.add_argument("--run", action="append", default=[])
    command.add_argument("--session", action="append", default=[])
    command.add_argument("--console-ticks")
    command = commands.add_parser("tree-check")
    for name in ("--base", "--no-reset", "--dtc", "--scratch"):
        command.add_argument(name, required=True)
    args = parser.parse_args(argv)
    try:
        if args.self_test:
            if args.command or not all((args.scratch, args.base,
                                        args.no_reset, args.dtc)):
                parser.error("--self-test takes --scratch, --base, "
                             "--no-reset, and --dtc alone")
            return self_test(args)
        if args.command is None:
            parser.error("a command, or --self-test")
        if args.command == "board" and (args.like is None) != (args.nm is
                                                                None):
            parser.error("board: --like and --nm go together")
        if args.command == "summary":
            return summary(args)
        {"board": board, "expect": expect, "form": form_command,
         "tree-check": tree_command}[args.command](args)
        return 0
    except (Refused, OSError) as error:
        print(f"{TAG}: FAIL {error}")
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
