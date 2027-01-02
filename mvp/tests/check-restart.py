#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jmorris@namei.org>
"""restart's test rows, and the judge of restart's runs
(planning/mvp-m18-design.md, 5.2, 5.3, and section 6).

scenarios/restart/tests.json declares the rows: each its name (t- a test,
c- a control, r15- a path of 5.3 row 15's table, h- a hostile-monitor row
of 5.3 row 16; a name that ends -off is an image of the off copy's
monitor, the boundary off), its kind, its cases (tests/restart-cases.json,
the list of 5.3's cases, holds every read of the declaration to each
case's rows and each row's switches), its switches (src/mvp-restart.h's;
a row with NOHOLD, RELEASE.md's S-06, declares its run's failure at VS
domain 1's own request, which an order meets: tick, VS domain 1 failed so
in the oracle's state, and no line of VS domain 0's), its machines,
each VS domain's script (be.steps, in the guests' grammar),
its ends, the oracle's witnesses that it names, the capture findings that
it admits, VS domain 1's further kernel argument, its management lines
where it declares them, the test scenario whose configuration its image
is built with (scenarios/restart/test-scenarios/), and in a hooked row
(5.3, rows 5 and 16) the VS domain on whose hart the hostile monitor's
hook stores, with row 16's table of those stores
(scenarios/restart/breach.json; row 5's is breach-copy.json).

The build's commands, each refusing a declaration not of its form: `rows`
prints one token a row, NAME:KIND:SWITCHES:MASK:MACHINES:HOOK:SCENARIO:
DECLARATION, its eight fields as row_tokens() makes them and mvp/Makefile
reads them, each by its place (HOOK the hooked VS domain, SCENARIO the
row's test scenario, DECLARATION its table of stores, each - for none);
`dtb` writes a row's tree for one VS domain, its pinned tree with the
row's script (and argument) in its bootargs, at the pinned tree's size;
`header` writes the row's header directory, restart's with each launch
register the row's (tests/check-io.py's row_header()); `expect` writes
the row's expectation: restart's (or the off copy's) with the row's
trees, bootargs, run budget, end, and management rows, and the mark
restart_test, which gives each earlier run's refused counter, which its
DOMAIN_RESTARTED line reports.

A run's commands: `words` writes the oracle's further reads, a v3 file of
the saves and the CSRs that the row's witnesses name (none for restart's
own runs; in a row whose dump is at its start, every CSR of the dump that
its image holds, by name, and VS domain 1's copy); `judge` judges the run.
In every run of restart's images, each guest's script line ties its run
to its tree's be.steps (the first 8 bytes of its SHA-256); in restart's
own runs, the expectation's management rows are the calls of VS domain
1's script, so that the chain and the expectation cannot drift apart; in
a test row's run, each witness that the row names, against the oracle's
record and its saves, each value expected from the build's files and the
declaration, never from a run, but hedeleg's at the cut point, which the
hart's WARL field leaves open and the first entry's READY line gives (the
monitor's ELF, --elf, gives the trap vector); before any witness reads a
save, the record's saves are exactly those that the row names, each at
its declared address, of its declared size, in the file that the oracle
writes for it. In every run,
each restart that hart 0 reports done is measured (the design's 4.10):
from its request to hart 0's taking of RESTARTED, by the capture's own
stamps, each interval on a path line of the record; a path above half
of the requester's window is a finding, and so is a DOMAIN_RESTARTED
line, or a served restart's management line, not of its form, twice for
one run, or without the other. The judge's record ends
`BE_MVP_RESTART: PASS`, `BE_MVP_RESTART: FAIL`, or `BE_MVP_RESTART:
MARGIN` where its every finding is a path above half its window (a
restart's or a request's: the responsible human's `restart margin:
retry`, run-qemu.sh making such an attempt again), each path and each
finding on a line of its own before it.

`judge` without --oracle judges restart's own run on its capture alone,
as a run on a board is judged, with no witness outside the machine: the
same findings as with the oracle's record (restart's own runs name no
witness), and its verdict's line ends ` witness=capture margin=<N>`, N
the paths above half their window among the findings, or `none`; a row's
run (--row) needs --oracle, and an expectation of a test row (its
restart_test) is refused on the capture alone, exit 2. The judge's
--layout and --restart are the tree's own headers unless given. Since the
review of 2027-01-01, an input of the judge's that cannot be read (the
expectation, the row that --tests and --row name, a header, the row's
image or tree, the ELF, or the console: a file missing or not of its
form) is no run's fault but the tools': the judge writes no record and
no verdict, gives its reason on its standard error, and exits 2, as it
does for its options; what the console shows wrongly, and the oracle's
record, the run's own, are judged as before.

`counts` writes 5.5's record of the claim's counts, from the check's own
runs (restart's in the ordinary suite, and every row's): each unit on a
line of its own, naming its attempt and its judge's record; each run that
the record's rule (5.5's "with honest HS code": no row of case 16, no
boundary-off copy, no test switch but STOP) leaves out on an apart line;
and the totals last. Its [p] counts the restarts of restart's own runs
alone (5.5: 5.2's runs 3, 4, and 6); a row's restarts add to no p.
"""

import argparse
import hashlib
import importlib.util
import io
import json
import pathlib
import re
import shutil
import struct
import sys

HERE = pathlib.Path(__file__).resolve().parent
CASES = HERE / "restart-cases.json"
DESIGN = HERE.parents[1] / "planning" / "mvp-m18-design.md"
TESTS_SCHEMA = "be-mvp-restart-tests-v1"
CASES_SCHEMA = "be-mvp-restart-cases-v1"
EXPECT_SCHEMA = "be-mvp-expect-v6"
WORDS_SCHEMA = "be-mvp-oracle-words-v3"
DEFINE = re.compile(r"^#define\s+BE_MVP_(\w+)\s+BE_(?:MVP|U64)_C\("
                    r"(0x[0-9a-fA-F]+|[0-9]+)\)", re.M)
# M18-3f (row 16): a hostile-monitor row, its hook on a hart's HS code
# (a test, or the boundary-off copy or the honest form that is its
# control), by its own prefix, as remap's h- rows are.
KINDS = {"test": "t-", "control": "c-", "run": "r15-", "hostile": "h-"}
ROW_KEYS = {"name", "kind", "cases", "switches", "machines", "steps", "ends",
            "oracle", "capture", "kernel", "hook", "scenario", "mgmt",
            "declaration"}
# A hooked row's table of stores (M18-3f, row 16), beside row 5's
# breach-copy.json: scenarios/restart/<name>.json.
DECLARATIONS = ("breach",)
# M18-3c: the test scenarios that a row may name (scenarios/restart/
# test-scenarios/NAME.json; planning/mvp-m18-design.md, 5.3), each a
# configuration of its own that pairs with restart's trees and tables.
TEST_SCENARIOS = tuple(sorted(path.stem for path in (
    HERE.parent / "scenarios" / "restart" / "test-scenarios").glob("*.json")))
MACHINES = (["k3-like"], ["k3-like", "k3-like-smepmp"])
OFF_MACHINES = (["k3-like"], ["k3-like", "rva23", "plic"])
# Each class of end that a row may declare, and the end's further keys:
# a register (restart's and the route's DETAIL), a VS domain (an exit
# class's), and the run of VS domain 1 in which the boot ends (1 if none);
# run-timeout only as a row's second end (two_ends()), the VS domain that
# it names silent in its run (silent_findings()). M18-3f (5.3, row 16):
# ring and tick, a record that hart 0 or a VS-domain hart refused, by the
# VS domain whose record or hart it was; a run that hart 0 refused, its
# BE_MVP:RUN line's record and run word. exception: a trap that the
# monitor takes from HS mode on a VS domain's hart (a restart's helper
# past a guest interrupt file's registers), by that VS domain, and, since
# the review of 2027-01-01, the trap's cause where the row fixes it, as
# the DETAIL prints it (HEX), with its VS domain (detail_line()).
FAILS = {"restart": {"register"}, "gstage": {"register"},
         "controls": {"register"}, "guest-page-fault": {"domain", "run"},
         "guest-failure": {"domain"}, "guest-reboot": {"domain"},
         "run": {"domain", "run", "record", "word"},
         "run-timeout": {"domain", "run"},
         "ring": {"domain", "run"}, "tick": {"domain", "run"},
         "exception": {"domain", "cause"}}
# RELEASE.md's S-06: a NOHOLD row's end, the one that it declares, tick at
# VS domain 1, whose wait refuses the order that meets it; its DETAIL is
# the reboot call's exit, an ecall from VS mode.
HOLD_END, HOLD_CAUSE = {"fail": "tick", "domain": 1}, 10
# The review of 2027-01-01: a register's end may also give the values
# that its DETAIL prints, where the row's control fixes them, both or
# neither, each as the monitor prints it (HEX): expected, the DETAIL's
# wanted=, and readback; its DETAIL is then those values' alone.
REGISTER_VALUES = {"expected", "readback"}
# M18-3c (4.4; appendix B): the management functions by name, each with
# the FID that a guest's C step names (a VS domain's own reboot is its
# reset's, with none), the state that a success shows, and the states
# that refuse it with SBI_ERR_INVALID_STATE (4.4's checks). M18-3d: the
# notify (FID 4), whose success shows its receiver running or paused;
# FID 5, the take, is no request (it has no line of hart 0's).
FUNCTIONS = {"pause": 0, "terminate": 1, "resume": 2, "restart": 3,
             "notify": 4, "reboot": None}
NAMES = {fid: name for name, fid in FUNCTIONS.items() if fid is not None}
SHOWN = {"pause": "paused", "terminate": "terminated", "resume": "running",
         "restart": "restarted", "notify": "running",
         "reboot": "restarted"}
REFUSING = {"pause": {"paused", "terminated", "shutdown", "pending",
                      "restarting", "stale"},
            "resume": {"running", "terminated", "shutdown", "pending",
                       "restarting", "stale"},
            "terminate": {"terminated", "shutdown", "pending", "restarting",
                          "stale"},
            "restart": {"running", "shutdown", "pending", "restarting",
                        "stale"},
            "notify": {"terminated", "shutdown", "pending", "restarting",
                       "stale"},
            "reboot": {"pending"}}
# A script's call and reset steps (the guests' grammar, guest/mvp-io.c):
# a call's FID, target, bits, and expected error.
STEP_CALL = re.compile(r"C([0-5])(?::(0x[0-9a-f]+|[0-9]+)(?::(0x[0-9a-f]+"
                       r"|[0-9]+))?)?(?:=(0|-[0-9]+))?")
STEP_RESET = re.compile(r"T(0x[0-9a-f]+|[0-9]+):(0x[0-9a-f]+|[0-9]+)"
                        r"(?:=(0|-[0-9]+))?")
ORACLE = {"window": ("placed", "canary", "placed-or-zero", "image-byte"),
          "response": ("zero", "earlier"), "request": ("kept",),
          "dump": ("start", "seeded-hvip", "seeded-hvien", "seeded-files",
                   "seeded-sstateen0"),
          "vsatp": ("zero",)}
CAPTURE = ("launch-register", "hook-exits", "hook-mgmt", "hook-notice")
# M18-3f (5.3, row 16): the hart that a row 16 switch hooks, and for each
# hook-* capture finding the hooked harts on whose own lines alone a row
# admits it: hook-exits a VS-domain hart's, its BE_MVP:12 short of its
# hook's requests, which no exit made; hook-mgmt and hook-notice hart 0's
# audit lines (a request's line with the hook's bits, a NOTICE that no
# DOMAIN_RESTARTED named).
HOOKED = {"HOOK_FAKE": 2, "HOOK_RUN": 1, "HOOK_BITS": 1, "HOOK_BOUND": 0,
          "HOOK_UNBOUND": 0, "HOOK_RESTART_BIT": 0, "HOOK_RESUME": 0,
          "HOOK_RESTART": 0, "HOOK_RESTART_RUN": 0,
          # Rows 8's, 9's, and 10's: hart 0's test code at its honest
          # sites, which 5.3's row 16 cites: records of an
          # earlier run, and a restart out of order with respect to the
          # marks and to the involvement check.
          "STALE_RESUME": 0, "STALE_RESULT": 0, "STALE_NOTIFY": 0,
          "EARLY_RESTART": 0, "SKIP_INVOLVED": 0}
ADMITS = {"hook-exits": (1, 2), "hook-mgmt": (0,), "hook-notice": (0,)}
# M18-3f (5.3, row 16, a witness outside the monitor): a VS-domain hart's
# own state words, which the oracle reads at a run's end
# (src/mvp-restart.h's offsets): its phase and its failure's class
# (mvp.h's enums, as restart's images compile them), its run, and its
# pending bits.
MVP_H = HERE.parent / "src" / "mvp.h"
PHASES = ("running", "stopped", "failed", "paused", "terminated",
          "restarting")
ENUM = re.compile(r"enum be_mvp_(phase|class) \{(.*?)\n\};", re.S)
MEMBER = re.compile(r"^\s*BE_MVP_(?:PHASE|CLASS)_([A-Z0-9_]+)"
                    r"(?: = ([0-9]+))?,", re.M)
KERNEL_ARGS = ("reboot=w",)
STEPS = re.compile(r"[A-Z0-9a-fx:=,/-]*[A-Z]")
TEST_BUDGET = 0x10000000
KERNEL = "[<s>] Kernel command line: "
SHUTDOWN_HEAD = "BE_MVP:12 DOMAIN_SHUTDOWN "
HEX = r"0x(?:0|[1-9a-f][0-9a-f]{0,15})"
SCRIPT = re.compile(r"MVPINIT 22 RESTART script lists=[0-9]+ steps=[0-9]+ "
                    r"sha256=([0-9a-f]{16})")
# The guests' page words (guest/mvp-io.c's restart program: RS_STAGE,
# RS_REQUEST, RS_MEMORY): a stage, a request word, and an anonymous word
# of VS domain 1's child, each tag above its low word's number; and VS
# domain 1's on the response page (RS_ACK, RS_INTENT, RS_RESPONSE): its
# ack, its intent, and its response word.
STAGE, REQUEST, CANARY = 0x42455354, 0x42455251, 0x4245434e
ACK, INTENT, RESPONSE = 0x4245414b, 0x4245494e, 0x42455253
# A restart that hart 0 reports done: its management line, whose ticks is
# the request's own time (its MGMT_REQUEST record's, since the barrier)
# and whose service is the restart's path, from the request's post to
# hart 0's answer, which hart 0 makes once it has taken RESTARTED; and the
# target's RESTARTED line: its new run's entry (the time at which the
# restart re-arms the hart's tick for the new run, its start), its four
# stamps (after the restart's steps 1, 4, 5, and 6: RESTART taken, the
# clear, the placement, and the hashes), and its ticks, the time of
# RESTARTED's post (step 18), not of hart 0's taking of it.
# restart_paths() holds the management line's ticks in the name decided,
# and RESTARTED's ticks in the name take: names kept from an earlier
# reading of the management line's ticks as hart 0's decision's time, as
# the path line's decision and handoff are. They are historical, and their
# rename is owed with this judge's next change.
SERVED = re.compile(rf"BE_MVP:MGMT .* target=(\d+) target_run=(\d+) "
                    rf"result=0 target_state=restarted ticks=({HEX}) "
                    rf"service=({HEX})")
RESTARTED = re.compile(
    rf"BE_MVP:12 DOMAIN_RESTARTED hart=\d+ domain=(\d+) run=(\d+) .* "
    rf"entered=({HEX}) dropped=\S+ notices=\S+ taken=({HEX}) "
    rf"cleared=({HEX}) placed=({HEX}) hashed=({HEX}) sha256=[0-9a-f]{{64}} "
    rf"ticks=({HEX})")
# The cut point's dump (src/mvp-restart.h): its magic, then the CSRs in
# be_mvp_arch_restart_dump()'s order, then each file's four words.
DUMP_CSRS = ("sstatus", "sie", "stvec", "sscratch", "sepc", "scause",
             "stval", "sip", "satp", "scounteren", "senvcfg", "stimecmp",
             "hstatus", "hedeleg", "hideleg", "hie", "hip", "hvip",
             "hcounteren", "htimedelta", "henvcfg", "hgeie", "hgeip",
             "hgatp", "htval", "htinst", "vsstatus", "vsie", "vstvec",
             "vsscratch", "vsepc", "vscause", "vstval", "vsip", "vsatp",
             "vstimecmp", "hvien", "hstateen0", "sstateen0", "vsiselect")
OFF_ABSENT = ("hvien", "hstateen0", "sstateen0", "vsiselect")
VSSIP, VSTIP, LOCAL13 = 1 << 2, 1 << 6, 1 << 13
# sstatus.UXL, vsstatus.UXL, and hstatus.VSXL: 2 (64 bits), read only on
# these harts (src/mvp.h's BE_MVP_VSSTATUS_UXL64 is the same field).
XL64 = 2 << 32
# The dump's CSRs that a start row sets apart (4.2's matrix; C-13), each
# moved by time and by sends, not by a run: stimecmp, the tick's time;
# sip, HS's own pending interrupts (hart 0's sends set SSIP, the tick
# STIP), which the entry reset does not write. A restart's failure path
# moves both after the dump (hart_fail's wait for its acknowledgement and
# its park rearm the tick), so the oracle's reads leave them out too.
APART = ("stimecmp", "sip")
# hvip's own bits, VSSIP, VSTIP, and VSEIP, and with AIA bits 13
# to 63, are what the judge compares of hvip, in the dump's word and in
# the oracle's read alike. QEMU 10.2.2's rmw_hvip64() (target/riscv/
# csr.c) reads hvip through the alias mask hideleg | ~hvien |
# VS_MODE_INTERRUPTS: with hvien zero, as at the cut point, the mask is
# all ones, and a read returns all of mip, an M-level IPI pending at the
# read (MSIP 0x8, MEIP 0x800) with it. Both reads, the monitor's csrr and
# the oracle's, go through it. The off copy's machines have no AIA.
HVIP_OWN = VSSIP | VSTIP | 1 << 10
HVIP_AIA = ((1 << 64) - 1) ^ ((1 << 13) - 1)


def own_bits(facts, name, value):
    """VALUE, a word of the dump's CSR NAME, as the judge compares it:
    hvip's own bits alone (HVIP_OWN), every other CSR whole."""
    if name != "hvip":
        return value
    return value & (HVIP_OWN | (0 if facts.off else HVIP_AIA))


READY = re.compile(r"^BE_MVP:09 HART_READY hart=(\d+) domain=1 .* "
                   r"hedeleg=(0x[0-9a-f]+) ", re.M)
# The byte of VS domain 1's copy that the copy's seed inverts, the first
# of the Image header's reserved word res2 (src/mvp-runtime.c's test code).
COPY_SEED = 0x28


class Refused(Exception):
    """An input that cannot be judged."""


def require(condition, message):
    if not condition:
        raise Refused(message)


def strict_pairs(pairs):
    out = {}
    for key, value in pairs:
        require(key not in out, f"a key twice: {key}")
        out[key] = value
    return out


def loads(text):
    def bad(text):
        raise Refused(f"a non-finite number: {text}")
    return json.loads(text, object_pairs_hook=strict_pairs,
                      parse_constant=bad)


def read_json(path):
    return loads(pathlib.Path(path).read_text(encoding="utf-8"))


def defines(path):
    return {name: int(value, 0) for name, value in DEFINE.findall(
        pathlib.Path(path).read_text(encoding="utf-8"))}


def switch_bits(restart):
    """The test switches of src/mvp-restart.h's block, each its bit."""
    found = re.findall(r"\(defined\(BE_MVP_RESTART_TEST_(\w+)\) << (\d+)\)",
                       pathlib.Path(restart).read_text(encoding="utf-8"))
    bits = {name: int(bit) for name, bit in found}
    require(found and len(bits) == len(found) and sorted(
        bits.values()) == list(range(len(found))),
        f"{restart}'s switches are not bits 0 to n - 1, once each")
    return bits


def lists(steps):
    """A script's lists: a run of its guest each."""
    return steps.split("/")


def script_runs(steps):
    """A script's runs: its lists that hold steps, in order (VS domain 1's
    list s is its run that reads stage s; an empty list is a stage that
    no run of it reads)."""
    return [part for part in lists(steps) if part]


def restartable(row, domain):
    """Whether VS domain DOMAIN is restartable in ROW's scenario: VS domain
    1, in each of restart's (no-restart-bit drops the restart bit of VS
    domain 1's binding to VS domain 0, not its restart)."""
    return domain == 1


def reboot_type(row):
    """The type of VS domain 1's Linux reboot: warm under reboot=w."""
    return "warm" if row.get("kernel", {}).get("1") == "reboot=w" else "cold"


def run_calls(part, own, kind):
    """A run's management requests (4.4), in order, (function, target,
    error, type, bits): each C step of FIDs 0 to 4 (its target, 0 if none;
    its expected error, None for any; a notify's bits, else None), and,
    where OWN (its VS domain restartable), each own reboot: a T step of a
    cold or warm reboot with reason none (its error, None for any), and
    the list's R or X (0, of type KIND)."""
    out = []
    for step in part.split(","):
        call, reset = STEP_CALL.fullmatch(step), STEP_RESET.fullmatch(step)
        if call and int(call[1]) in NAMES:
            out.append((NAMES[int(call[1])], int(call[2] or "0", 0),
                        None if call[4] is None else int(call[4]), None,
                        int(call[3] or "0", 0) if NAMES[int(call[1])] ==
                        "notify" else None))
        elif own and reset and int(reset[1], 0) in (1, 2) and \
                int(reset[2], 0) == 0:
            out.append(("reboot", None, None if reset[3] is None else int(
                reset[3]), ("cold", "warm")[int(reset[1], 0) - 1], None))
        elif own and step in ("R", "X"):
            out.append(("reboot", None, 0, kind, None))
    return out


def end_form(end):
    """Whether END is a row's end: pass, or a FAIL class with its keys, a
    register's with its values or without (REGISTER_VALUES)."""
    if end == "pass":
        return True
    return isinstance(end, dict) and end.get("fail") in FAILS and \
        set(end) - {"fail"} <= FAILS[end["fail"]] | (
            REGISTER_VALUES if "register" in end else set()) and \
        end.keys() & REGISTER_VALUES in (set(), REGISTER_VALUES) and all(
            isinstance(end[key], str) and re.fullmatch(HEX, end[key])
            for key in end.keys() & (REGISTER_VALUES | {"cause"})) and (
                "cause" not in end or "domain" in end) and all(
            isinstance(end[key], str) and re.fullmatch(r"[a-z-]+",
                                                       end[key])
            for key in end.keys() & {"register"}) and all(
                type(end[key]) is int and 0 <= end[key] <= 8
                for key in end.keys() & {"domain", "run"}) and (
                    "record" in end) == ("word" in end) and all(
                        type(end[key]) is int and 0 <= end[key] < 1 << 32
                        for key in end.keys() & {"record", "word"})


def two_ends(ends):
    """Whether a row's ENDS are one end, pass or a failure but run-timeout,
    or two: a failure that names a VS domain and its run, then
    run-timeout with that VS domain silent in that run."""
    if len(ends) == 1:
        return ends[0] == "pass" or ends[0]["fail"] != "run-timeout"
    first = ends[0]
    return len(ends) == 2 and isinstance(first, dict) and first[
        "fail"] != "run-timeout" and {"domain", "run"} <= first.keys() and \
        ends[1] == {"fail": "run-timeout", "domain": first["domain"],
                    "run": first["run"]}


def mgmt_form(entry):
    """Whether ENTRY is one of a row's management lines (4.5): a request's
    line, {`domain`, run, fid, target, target_run, result, state} (a
    reboot's without target: its line names its requester; a notify's
    with its bits, "0x..."), or a DOMAIN_RESTARTED line's, {restarted,
    by}, with its notices (the VS domains that it names, in order) and
    its dropped bits ("0x..."), each where the row declares them. M18-3f
    (5.3, row 16): a request's line may be a hook's (hook, true), a
    request that no step of the script makes."""
    if not isinstance(entry, dict):
        return False
    if "restarted" in entry:
        return {"restarted", "by"} <= set(entry) <= {
            "restarted", "by", "notices", "dropped"} and all(
                type(entry[key]) is int and entry[key] in (0, 1)
                for key in ("restarted", "by")) and (
            type(entry.get("notices", [])) is list and all(
                type(item) is int and item in (0, 1)
                for item in entry.get("notices", [])) and
            entry.get("notices", []) == sorted(set(entry.get(
                "notices", []))) and isinstance(entry.get(
                    "dropped", "0x0"), str) and re.fullmatch(
                        HEX, entry.get("dropped", "0x0")))
    keys = {"domain", "run", "fid", "target_run", "result", "state"} | (
        set() if entry.get("fid") == "reboot" else {"target"}) | (
        {"bits"} if entry.get("fid") == "notify" else set())
    return set(entry) - {"hook"} == keys and entry.get(
        "hook", True) is True and entry["fid"] in FUNCTIONS and all(
        type(entry[key]) is int for key in keys - {"fid", "state",
                                                   "bits"}) and \
        entry["domain"] in (0, 1) and entry.get("target", 0) in (0, 1) and \
        1 <= entry["run"] <= 8 and 1 <= entry["target_run"] <= 8 and \
        isinstance(entry["state"], str) and (
            "bits" not in entry or isinstance(entry["bits"], str) and
            re.fullmatch(HEX, entry["bits"]) is not None)


def mgmt_table(entry):
    """Whether a request's line gives a result and a state that 4.4's
    checks give its function: a success, its function's state;
    SBI_ERR_INVALID_PARAM or SBI_ERR_DENIED (never a reboot's), -; and
    SBI_ERR_INVALID_STATE, a state that refuses the function."""
    if "restarted" in entry:
        return True
    fid, result, state = entry["fid"], entry["result"], entry["state"]
    if result == 0:
        return state == SHOWN[fid] or (fid == "notify" and
                                       state == "paused")
    if result in (-3, -4):
        return fid != "reboot" and state == "-"
    return result == -10 and state in REFUSING[fid]


def hooked_hart(row):
    """The hart that ROW's row 16 switch hooks (M18-3f), or None."""
    harts = {HOOKED[name] for name in row.get("switches", ())
             if name in HOOKED}
    return harts.pop() if len(harts) == 1 else None


def state_form(value):
    """Whether VALUE is a row's oracle state words (M18-3f), by VS
    domain: its hart's phase and run, its failure's class where it failed
    (else none, which the judge holds), and its pending bits where they
    decide."""
    return isinstance(value, dict) and bool(value) and set(value) <= {
        "0", "1"} and all(
            isinstance(item, dict) and {"phase", "run"} <= set(item) <= {
                "phase", "failure", "run", "bits"} and item["phase"] in
            PHASES and type(item["run"]) is int and 1 <= item["run"] <= 8
            and ("failure" in item) == (item["phase"] == "failed") and (
                "failure" not in item or isinstance(item["failure"], str)
                and re.fullmatch(r"[a-z-]+", item["failure"]) is not None)
            and ("bits" not in item or isinstance(item["bits"], str) and
                 re.fullmatch(HEX, item["bits"]) is not None)
            for item in value.values())


def row_form(row, bits):
    """The findings against ROW's form (an empty list where it holds)."""
    name, off = row.get("name"), str(row.get("name")).endswith("-off")
    checks = (
        ("its keys", lambda: {"name", "kind", "cases", "switches",
                              "machines", "steps", "ends"} <= set(row) <=
         ROW_KEYS),
        ("its name, by its kind", lambda: isinstance(name, str) and
         re.fullmatch(r"[a-z0-9-]+", name) and name.startswith(
             KINDS.get(row["kind"], "?"))),
        ("its cases", lambda: type(row["cases"]) is list and row["cases"]
         and all(isinstance(case, str) for case in row["cases"])),
        ("its switches, each once, EXTEND_LOG an -off row's alone",
         lambda: type(row["switches"]) is list and set(row["switches"]) <=
         set(bits) and len(set(row["switches"])) == len(row["switches"])
         and (off or "EXTEND_LOG" not in row["switches"])),
        # RELEASE.md's S-06: the order first and its control, as
        # src/mvp-restart.h holds them.
        ("its switches, ORDER_FIRST an ORDER_HOLD row's, NOHOLD an "
         "ORDER_FIRST row's", lambda: ("ORDER_FIRST" not in row[
             "switches"] or "ORDER_HOLD" in row["switches"]) and (
                 "NOHOLD" not in row["switches"] or "ORDER_FIRST" in row[
                     "switches"])),
        ("its machines", lambda: row["machines"] in (
            OFF_MACHINES if off else MACHINES)),
        ("each VS domain's script", lambda: isinstance(row["steps"], dict)
         and set(row["steps"]) == {"0", "1"} and all(
             isinstance(text, str) and STEPS.fullmatch(text) and len(
                 text) <= 1200 for text in row["steps"].values()) and
         "/" not in row["steps"]["0"] and lists(row["steps"]["1"])[-1]),
        ("its ends", lambda: type(row["ends"]) is list and row["ends"] and
         all(end_form(end) for end in row["ends"]) and two_ends(row["ends"])),
        ("its witnesses", lambda: isinstance(row.get("oracle", {}), dict)
         and all(state_form(value) if key == "state" else
                 ORACLE.get(key, ()).count(value) == 1
                 for key, value in row.get("oracle", {}).items())),
        # M18-3f (5.3, row 16): a hook-* finding, a row's whose switch
        # hooks a hart on whose lines it is admitted.
        ("its admitted capture findings", lambda: type(row.get(
            "capture", [])) is list and set(row.get("capture", [])) <=
         set(CAPTURE) and all(name not in ADMITS or hooked_hart(row) in
                              ADMITS[name]
                              for name in row.get("capture", []))),
        ("its kernel argument", lambda: row.get("kernel", {}) in (
            {}, {"1": KERNEL_ARGS[0]})),
        ("its hook, a test's or a control's", lambda: "hook" not in row or
         type(row["hook"]) is int and row["hook"] in (0, 1) and
         row["kind"] != "run"),
        ("its table of stores, a hooked row's", lambda: "declaration" not
         in row or row["declaration"] in DECLARATIONS and "hook" in row),
        ("its scenario, a test scenario, the boundary on", lambda:
         "scenario" not in row or row["scenario"] in TEST_SCENARIOS and
         not off),
        # M18-3f: none, in a row whose every end is a failure (its run
        # ends before any request's answer: a hooked hart 0's).
        ("its management lines", lambda: "mgmt" not in row or type(
            row["mgmt"]) is list and (row["mgmt"] or "pass" not in row[
                "ends"]) and all(mgmt_form(entry) for entry in row["mgmt"])),
        ("its management lines' results, as 4.4's checks give them",
         lambda: all(mgmt_table(entry) for entry in row.get("mgmt", []))),
        # M18-3f (5.3, row 16): a hook's request, its hooked VS-domain hart's.
        ("its hook's requests, its hooked VS domain's", lambda: all(
            not entry.get("hook") or hooked_hart(row) in (1, 2) and
            entry["domain"] == hooked_hart(row) - 1
            for entry in row.get("mgmt", []))),
        # RELEASE.md's S-06: a NOHOLD row's run fails at VS domain 1's own
        # request, which an order meets: no line of VS domain 0's.
        ("a NOHOLD row's end, tick at VS domain 1 and VS domain 1 failed "
         "so in its witnesses, and no line of VS domain 0's", lambda:
         "NOHOLD" not in row["switches"] or row["ends"] == [HOLD_END] and
         {"phase": "failed", "failure": "tick"}.items() <= row.get(
             "oracle", {}).get("state", {}).get("1", {}).items() and all(
                 entry.get("domain") != 0 for entry in row.get("mgmt", []))),
    )
    out = []
    for what, check in checks:
        try:
            if not check():
                out.append(f"row {name}: not {what}")
        except (KeyError, TypeError, AttributeError):
            out.append(f"row {name}: not {what}")
    return out


def load_tests(path, restart, cases=CASES):
    """The declaration at PATH, {name: row}, each row of its form, and the
    whole held to the list of 5.3's cases at CASES."""
    tests = read_json(path)
    require(isinstance(tests, dict) and set(tests) == {
        "schema", "scenario", "rows"} and tests["schema"] == TESTS_SCHEMA
        and tests["scenario"] == "restart" and type(tests["rows"]) is list
        and tests["rows"], f"{path} is not restart's tests' declaration")
    bits, rows = switch_bits(restart), {}
    for row in tests["rows"]:
        require(isinstance(row, dict), "a row that is not an object")
        bad = row_form(row, bits)
        require(not bad, "; ".join(bad))
        if "mgmt" in row:
            declared(row)
        else:
            plain_requests(row)
        require(row["name"] not in rows, f"row {row['name']} twice")
        rows[row["name"]] = row
    require_cases(rows, cases)
    return rows


def read_cases(path=CASES):
    """The list of 5.3's cases at PATH: its entries, in 5.3's order."""
    listed = read_json(path)
    require(isinstance(listed, dict) and set(listed) == {
        "schema", "spdx", "copyright", "purpose", "design_sha256", "cases"}
        and listed["schema"] == CASES_SCHEMA and type(
            listed["cases"]) is list, f"{path} is not the list of 5.3's "
            f"cases")
    for number, entry in enumerate(listed["cases"], 1):
        require(isinstance(entry, dict) and set(entry) == {
            "case", "row", "property", "package", "rows", "switches"} and
            entry["row"] == number and type(entry["rows"]) is list and
            isinstance(entry["switches"], dict) and set(
                entry["switches"]) == set(entry["rows"]), f"the list's "
            f"entry {number} is not of its form")
    return listed["cases"]


def require_cases(rows, path=CASES):
    """ROWS held to the list at PATH: each row's cases are the list's; each
    case's rows exactly the list's; each row's switches the list's for it,
    as a set, so that a change of the declaration alone cannot take a
    row's defect away."""
    entries = read_cases(path)
    found = {entry["case"]: set() for entry in entries}
    for name, row in rows.items():
        unknown = sorted(set(row["cases"]) - set(found))
        require(not unknown, f"row {name}: a case that the list lacks: "
                f"{', '.join(unknown)}")
        for case in row["cases"]:
            found[case].add(name)
    for entry in entries:
        require(found[entry["case"]] == set(entry["rows"]), f"case "
                f"{entry['case']}: rows {sorted(found[entry['case']])}; the "
                f"list names {sorted(entry['rows'])}")
        for name, want in entry["switches"].items():
            require(set(rows[name]["switches"]) == set(want), f"row {name}: "
                    f"switches {sorted(rows[name]['switches'])}; the list "
                    f"gives {sorted(want)}")
    return entries


def design_check(cases=CASES, design=DESIGN):
    """The list at CASES against the page: an entry for each row of 5.3's
    table, in order, its property the row's second cell; and its digest
    that of 5.3's text, from its heading to the next. The differences."""
    text = pathlib.Path(design).read_text(encoding="utf-8")
    start = text.index("\n### 5.3 ") + 1
    section = text[start:text.index("\n### 5.4 ", start) + 1]
    cells = re.findall(r"^\| ([0-9]+) \| (.+?) \| ", section, re.M)
    listed = read_cases(cases)
    bad = [f"5.3's row {number}: {cell!r}" for number, cell in cells
           if not any(entry["row"] == int(number) and
                      entry["property"] == cell for entry in listed)]
    if len(cells) != len(listed):
        bad.append(f"5.3 has {len(cells)} rows, the list {len(listed)}")
    digest = hashlib.sha256(section.encode("utf-8")).hexdigest()
    if read_json(cases)["design_sha256"] != digest:
        bad.append(f"5.3's text's SHA-256 is {digest}")
    return bad


def row_tokens(rows, bits):
    """One token a row for the build, NAME:KIND:SWITCHES:MASK:MACHINES:HOOK:
    SCENARIO:DECLARATION (HOOK the hooked VS domain, SCENARIO the row's test
    scenario, DECLARATION its table of stores, each - for none)."""
    return [":".join((name, row["kind"], ",".join(row["switches"]) or "-",
                      f"0x{sum(1 << bits[s] for s in row['switches']):x}",
                      ",".join(row["machines"]), str(row.get("hook", "-")),
                      row.get("scenario", "-"), row.get("declaration", "-")))
            for name, row in rows.items()]


IO_TOOLS = []
BREACH_TOOLS = []
REFERENCE_TOOLS = []
LOG_TOOLS = []
# Row 5's stores (planning/mvp-m18-design.md, 5.3), which a hooked row's
# hook makes (tools/gen-breach.py --restart).
BREACH_DECLARATION = HERE.parent / "scenarios" / "restart" / \
    "breach-copy.json"


def hook_counts(hook, declaration=None):
    """The hooked VS domain HOOK's M-mode counts of the stores of
    DECLARATION (scenarios/restart/<DECLARATION>.json; BREACH_DECLARATION,
    row 5's, by default), by tools/gen-breach.py's expected_counts(),
    loaded once, its zeros left out."""
    if not BREACH_TOOLS:
        spec = importlib.util.spec_from_file_location(
            "mvp_gen_breach", HERE.parent / "tools" / "gen-breach.py")
        tool = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(tool)
        BREACH_TOOLS.append(tool)
    try:
        counts = BREACH_TOOLS[0].expected_counts(
            BREACH_DECLARATION if declaration is None else
            BREACH_DECLARATION.with_name(f"{declaration}.json"), hook)
    except BREACH_TOOLS[0].Refused as error:
        raise Refused(f"gen-breach.py's expected_counts: {error}") from error
    return {name: value for name, value in counts.items() if value}


def reference_tool():
    """tools/gen-reference.py, loaded once."""
    if not REFERENCE_TOOLS:
        spec = importlib.util.spec_from_file_location(
            "mvp_gen_reference", HERE.parent / "tools" / "gen-reference.py")
        tool = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(tool)
        REFERENCE_TOOLS.append(tool)
    return REFERENCE_TOOLS[0]


def trap_vector(path):
    """The monitor ELF PATH's be_mvp_trap_vector, the entry reset's stvec
    (tools/gen-reference.py's Elf)."""
    tool = reference_tool()
    try:
        return tool.Elf(pathlib.Path(path).read_bytes()).symbol(
            "be_mvp_trap_vector")
    except tool.Refused as error:
        raise Refused(f"the monitor's ELF: {error}") from error


def log_line(text):
    """Whether TEXT is one of the log's lines, which hart 0 prints among
    its own (tests/log_module.py's is_log_line(), loaded once, by
    importlib): a refused record's RUN line is the line before its FAIL
    line but for them (M18-3f)."""
    if not LOG_TOOLS:
        spec = importlib.util.spec_from_file_location("mvp_log_module",
                                                      HERE / "log_module.py")
        tool = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(tool)
        LOG_TOOLS.append(tool)
    return LOG_TOOLS[0].is_log_line(text)


def io_call(name, *args):
    """check-io.py's NAME (loaded once, by importlib) on ARGS."""
    if not IO_TOOLS:
        spec = importlib.util.spec_from_file_location("mvp_check_io",
                                                      HERE / "check-io.py")
        tools = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(tools)
        IO_TOOLS.append(tools)
    try:
        return getattr(IO_TOOLS[0], name)(*args)
    except IO_TOOLS[0].Refused as error:
        raise Refused(f"check-io.py's {name}: {error}") from error


def once(pattern, new, text):
    """TEXT with the one match of PATTERN replaced by NEW."""
    require(len(re.findall(pattern, text)) == 1,
            f"{pattern} is not once in {text!r}")
    return re.sub(pattern, lambda _: new, text)


def row_bootargs(text, row, domain):
    """A VS domain's bootargs TEXT with ROW's script, and VS domain 1's
    with the row's kernel argument before the guests' arguments."""
    text = once(r" be\.steps=\S+", f" be.steps={row['steps'][str(domain)]}",
                text)
    extra = row.get("kernel", {}).get(str(domain))
    return once(" -- ", f" {extra} -- ", text) if extra else text


def build_tree(args, row):
    """`dtb`: the row's tree for VS domain --domain: the pinned tree's
    source with the row's bootargs, compiled at the pinned tree's size,
    which must decompile to that source exactly."""
    pinned = pathlib.Path(args.pinned).read_bytes()
    source = io_call("tree_source", args.dtc, pinned)
    found = re.findall(r'\tbootargs = "([^"]*)";\n', source)
    require(len(found) == 1, "the pinned tree has not one bootargs")
    source = source.replace(f'\tbootargs = "{found[0]}";\n', f'\tbootargs = '
                            f'"{row_bootargs(found[0], row, args.domain)}";\n')
    blob = io_call("run_tool", [args.dtc, "-q", "-I", "dts", "-O", "dtb",
                                "-S", str(len(pinned)), "-o", "-", "-"],
                   source.encode("ascii"))
    require(len(blob) == len(pinned) and io_call(
        "tree_source", args.dtc, blob) == source,
        "the row's tree does not decompile to its edited source")
    pathlib.Path(args.out).write_bytes(blob)


def build_header(args, row):
    """`header`: restart's header with the row's launch registers, its
    mvp-config.c, and its authority report beside them, in --out."""
    io_call("row_header", args)
    shutil.copyfile(args.report, pathlib.Path(args.out) /
                    "authority-report.json")


def run_ends(row):
    """How each of VS domain 1's runs but its last ends: ("reboot", type),
    its own reboot, its list's R or X (Linux's reboot, warm under
    reboot=w), or a T step of a reboot that expects no error (its run
    ends there); or ("peer", None), a list that ends in H, which another
    VS domain's restart ends (4.4's row 9; the row's management lines name
    it). Refused for a run that ends in neither."""
    out = []
    for part in script_runs(row["steps"]["1"])[:-1]:
        own = [call for call in run_calls(part, True, reboot_type(row))
               if call[0] == "reboot" and call[2] in (None, 0)]
        if own:
            out.append(("reboot", own[0][3]))
            continue
        require(part.split(",")[-1] == "H", f"row {row['name']}: a run of "
                f"VS domain 1 before its last that ends in no reboot and "
                f"no hold")
        out.append(("peer", None))
    return out


def reboots(row):
    """The type of each of VS domain 1's own reboots that ROW's script
    makes, one for each run that its own reboot ends (run_ends())."""
    return [kind for how, kind in run_ends(row) if how == "reboot"]


def plain_requests(row):
    """A row without management lines (M18-3b's): no request but VS
    domain 1's own reboots, each its run's end and its run's only one, and
    none in its last run. Refused otherwise."""
    kind = reboot_type(row)
    parts = script_runs(row["steps"]["1"])
    require(not run_calls(row["steps"]["0"], False, kind) and all(
        how == "reboot" for how, _ in run_ends(row)) and all(
            [call[0] for call in run_calls(part, restartable(row, 1), kind)]
            == ["reboot"] * (index < len(parts) - 1)
            for index, part in enumerate(parts)), f"row {row['name']}: "
        f"requests, or a run that another VS domain ends, without the row's "
        f"management lines")


def declared(row):
    """ROW's management lines (4.5), each request's with its seq and a
    reboot's type, from the row's scripts: [(entry, seq, type)], so that
    the declaration and the scripts cannot drift apart (for a row, as
    restart's chain has it). A requester's lines of a run are its run's
    requests (run_calls()), each its function, its target, and a result
    that its step expects, in their order (but under EARLY_ANSWER, whose
    answer comes before its line), all of them but in a run that another
    VS domain's terminate or restart ends or in a row that ends in a
    failure, where they may stop short (M18-3f, 5.3's row 16: a hook's
    requests, its run 1's first lines, before any of its script's, each
    seq after the one before, and its script's after them); each line is
    its requester's run
    then, its target_run its target's run (a success's: a restart's, the
    next), or for a refusal that run or the next (a decided restart's,
    4.8); each restart that succeeds is followed by its DOMAIN_RESTARTED,
    which begins its target's next run; and VS domain 1's runs are its
    script's (all of them in a row that passes). Refused where the two
    disagree."""
    name, kind = row["name"], reboot_type(row)
    runs = {domain: script_runs(row["steps"][str(domain)])
            for domain in (0, 1)}
    calls = {(domain, run): run_calls(part, restartable(row, domain), kind)
             for domain in (0, 1)
             for run, part in enumerate(runs[domain], 1)}
    current, used, ended, out, pending = {0: 1, 1: 1}, {}, set(), [], None
    hooks = {}
    for entry in row["mgmt"]:
        if "restarted" in entry:
            require(pending == (entry["restarted"], entry["by"]), f"row "
                    f"{name}: DOMAIN_RESTARTED of VS domain "
                    f"{entry['restarted']} by {entry['by']}, after no "
                    f"restart of it by that VS domain")
            current[entry["restarted"]] += 1
            pending = None
            out.append((entry, None, None))
            continue
        require(pending is None, f"row {name}: a restart that succeeds, "
                f"without its DOMAIN_RESTARTED next")
        domain, run, fid = entry["domain"], entry["run"], entry["fid"]
        target = domain if fid == "reboot" else entry["target"]
        require(run == current[domain], f"row {name}: VS domain {domain}'s "
                f"line in run {run}, in its run {current[domain]}")
        want = {current[target] + (fid in ("restart", "reboot"))} \
            if entry["result"] == 0 else {current[target],
                                          current[target] + 1}
        require(entry["target_run"] in want, f"row {name}: VS domain "
                f"{domain}'s {fid} of VS domain {target}, target_run "
                f"{entry['target_run']}, not {sorted(want)}")
        if entry.get("hook"):
            require(run == 1 and not used.get((domain, run)), f"row "
                    f"{name}: a hook's request of VS domain {domain}, after "
                    f"a request of its script or in its run {run}")
            hooks[(domain, run)] = hooks.get((domain, run), 0) + 1
            out.append((entry, hooks[(domain, run)], None))
            continue
        listed = calls.get((domain, run), [])
        taken = used.setdefault((domain, run), [])
        seq = next((index for index, call in enumerate(listed)
                    if index not in taken and call[:2] == (
                        fid, None if fid == "reboot" else target) and
                    call[2] in (None, entry["result"]) and (
                        fid != "notify" or call[4] == int(entry["bits"],
                                                          16))), None)
        require(seq is not None, f"row {name}: VS domain {domain}'s {fid} "
                f"in run {run}, result {entry['result']}, is no request of "
                f"its script")
        require("EARLY_ANSWER" in row["switches"] or not taken or
                seq > taken[-1], f"row {name}: VS domain {domain}'s lines "
                f"of run {run} out of its requests' order")
        taken.append(seq)
        if entry["result"] == 0 and fid in ("terminate", "restart"):
            ended.add((target, current[target]))
        if entry["result"] == 0 and fid in ("restart", "reboot"):
            pending = (target, domain)
        out.append((entry, seq + 1 + hooks.get((domain, run), 0),
                    listed[seq][3]))
    require(pending is None, f"row {name}: its last restart, without its "
            f"DOMAIN_RESTARTED")
    passes = row["ends"][0] == "pass"
    for (domain, run), listed in sorted(calls.items()):
        taken = sorted(used.get((domain, run), []))
        require(taken == list(range(len(taken))) and (
            len(taken) == len(listed) or not passes or
            (domain, run) in ended), f"row {name}: VS domain {domain}'s "
            f"requests of run {run}, {len(listed)}, of which its lines name "
            f"{len(taken)}")
    require(current[0] == 1 and (current[1] == len(runs[1]) or not passes and
                                 current[1] <= len(runs[1])), f"row {name}: "
            f"VS domain 1's runs, {current[1]} in its lines, "
            f"{len(runs[1])} in its script")
    end = row["ends"][0]
    if not passes and "run" in end:
        require(end["run"] == current[1], f"row {name}: it ends in VS "
                f"domain 1's run {end['run']}, its lines in run "
                f"{current[1]}")
    return out


def mgmt_line(hart, entry, seq, kind):
    """A request's line in the expectation's form (appendix B), as a
    management row of it: its fields, and its template and regex."""
    fid = entry["fid"]
    target = entry["domain"] if fid == "reboot" else entry["target"]
    bits = f" bits={int(entry['bits'], 16):#x}" if fid == "notify" else ""
    template = (f"BE_MVP:MGMT hart={hart} domain={entry['domain']} "
                f"run={entry['run']} seq={seq} fid={fid}"
                f"{f' type={kind}' if fid == 'reboot' else ''} "
                f"target={target} target_run={entry['target_run']}{bits} "
                f"result={entry['result']} target_state={entry['state']} "
                f"ticks=<T> service=<T>")
    row = {"fid": FUNCTIONS[fid], "fid_name": fid, "run": entry["run"],
           "seq": seq, "target": target, "target_run": entry["target_run"],
           "result": entry["result"], "target_state": entry["state"],
           "line": {"template": template, "regex": "^" + re.escape(
               template).replace("<T>", "0x[0-9a-f]+") + "$"}}
    if fid == "reboot":
        row["type"] = kind
    if fid == "notify":
        row["bits"] = int(entry["bits"], 16)
    if entry.get("hook"):
        row["hook"] = True
    return row


def items_of(expect, lines=None):
    """The management lines of a run in hart 0's order, [("mgmt", requester,
    its row) or ("restarted", target, requester)]: a row's declaration
    (LINES, declared()), or else the expectation's rows, by VS domain 1's
    run (restart's own runs, its stages: VS domain 0's requests of each run
    of VS domain 1, which waits through them, its target_run, then VS
    domain 1's own; a row of M18-3b, VS domain 1's alone), each restart
    that succeeds followed by its DOMAIN_RESTARTED."""
    out = []
    if lines is not None:
        for entry, seq, kind in lines:
            if "restarted" in entry:
                out.append(("restarted", entry["restarted"], entry["by"]))
            else:
                hart = expect["domains"][entry["domain"]]["hart"]
                out.append(("mgmt", entry["domain"],
                            mgmt_line(hart, entry, seq, kind)))
        return out
    require(set(expect["mgmt"]) <= {"0", "1"}, "mgmt: a requester that is "
            "neither VS domain")
    host, guest = (list(expect["mgmt"].get(key, [])) for key in "01")
    epoch = 1
    while host or guest:
        if host and host[0]["target"] == 1 and host[0]["target_run"]:
            epoch = host[0]["target_run"]
        domain = 0 if host and (not guest or epoch <= guest[0]["run"]) \
            else 1
        item = (guest, host)[domain == 0].pop(0)
        out.append(("mgmt", domain, item))
        if item["result"] == 0 and item["target_state"] == "restarted":
            out.append(("restarted", item["target"], domain))
    return out


def terminated_ends(expect, lines):
    """In EXPECT, the end of each VS domain whose last run another
    terminates (its last request that succeeds and changes its run is a
    terminate): its DOMAIN_TERMINATED in place of its DOMAIN_SHUTDOWN, by
    its requester, with its launch register (as hart 0 prints it)."""
    last = {}
    for entry, _, _ in lines:
        if "restarted" in entry:
            last[entry["restarted"]] = None
        elif entry["result"] == 0 and entry["fid"] == "terminate":
            last[entry["target"]] = entry["domain"]
    for domain, by in sorted(last.items()):
        if by is None:
            continue
        hart = expect["domains"][domain]["hart"]
        launch = [re.search(r" register=([0-9a-f]{64}) ", item["template"])
                  for item in expect["control_lines"]
                  if item["template"].startswith(
                      f"BE_MVP:06 LAUNCH domain={domain} ")]
        require(len(launch) == 1 and launch[0], f"the base has not VS "
                f"domain {domain}'s launch register once")
        template = (f"BE_MVP:12 DOMAIN_TERMINATED hart={hart} "
                    f"domain={domain} by={by} exits=<N> "
                    f"sha256={launch[0].group(1)} ticks=<T>")
        entries = expect["domain_control_lines"][str(domain)]
        at = [index for index, item in enumerate(entries)
              if item["template"].startswith(SHUTDOWN_HEAD)]
        require(len(at) == 1, f"VS domain {domain}'s lines have not its "
                f"DOMAIN_SHUTDOWN once")
        entries[at[0]] = {"template": template, "regex": "^" + re.escape(
            template).replace("<N>", "[0-9]+").replace(
                "<T>", "0x[0-9a-f]+") + "$"}


def field(text, name, value):
    """TEXT, an MGMT line's template or regex, with field NAME's value."""
    return once(rf"(?<![_a-z]){name}=[^\\ ]+", f"{name}={value}", text)


def mgmt_rows(base, row, completed):
    """VS domain 1's management rows for ROW's first COMPLETED own reboots,
    from BASE, restart's first such row: each request's own run, the first
    of its run (seq 1: a run's counts start again), and the new run."""
    out = []
    for run, kind in enumerate(reboots(row)[:completed], 1):
        line = {}
        for key, text in base["line"].items():
            for name, value in (("run", run), ("seq", 1), ("type", kind),
                                ("target_run", run + 1)):
                text = field(text, name, value)
            line[key] = text
        out.append(dict(base, run=run, seq=1, type=kind, target_run=run + 1,
                        line=line))
    return out


def outcome_of(end, harts=None):
    """(END's outcome, its log's run class and terminal): pass, or a
    failure after the launch, both VS domains' lines a prefix of theirs;
    run-timeout at the test budget, which its DETAIL's ticks reach
    (check-capture.py, required_findings()); HARTS each VS domain's hart,
    the expectation's, which an exception's end that gives its cause
    needs (check-mgmt.py's rows give none)."""
    if end == "pass":
        return {"pass": True}, {"run": "complete",
                                "terminal": "before-shutdown"}
    outcome = {"fail": end["fail"], "after": "BE_MVP:10",
               "prefix_domains": [0, 1]}
    if end["fail"] == "run-timeout":
        outcome["run_budget_ticks"] = f"0x{TEST_BUDGET:x}"
    elif "domain" in end:
        outcome["domain"] = end["domain"]
    if detail_line(end, harts):
        outcome["detail_lines"] = [detail_line(end, harts)]
    return outcome, {"run": "post-launch-failure", "terminal": "before-fail"}


def run_line(expect, end):
    """The BE_MVP:RUN line of END's refusal by hart 0 (M18-3f): the
    record's VS domain's hart, its record, its run word, and the run that
    hart 0 held."""
    return (f"BE_MVP:RUN hart={expect['domains'][end['domain']]['hart']} "
            f"domain={end['domain']} record={end['record']} "
            f"run={end['word']} held={end['run']}")


def detail_line(end, harts=None):
    """The DETAIL line that END's failure prints, as a declared entry, or
    None where the class's own form judges it (an exit class's); a
    register's with the values that END gives, else any; an exception's
    that gives its cause, the exit's form of restart's at that cause, on
    its VS domain's hart (HARTS, each VS domain's)."""
    if end["fail"] == "exception" and "cause" in end:
        template = (f"BE_MVP:DETAIL domain={end['domain']} hart="
                    f"{harts[end['domain']]} cause={end['cause']} pc=<X> "
                    f"tval=<X> htval=<X> htinst=<X> spvp=<B> vsatp=<X>")
        return {"template": template, "regex": "^" + re.escape(
            template).replace("<X>", HEX).replace("<B>", "[01]") + "$"}
    if end["fail"] not in ("restart", "gstage", "controls"):
        return None
    head = "BE_MVP:DETAIL domain=1 hart=2 "
    if "register" in end:
        tail = (f"register={end['register']} wanted="
                f"{end.get('expected', '<X>')} readback="
                f"{end.get('readback', '<X>')}")
    else:
        tail = " ".join(f"{name}=<X>" for name in (
            "hgatp", "hstatus_controls", "hedeleg", "hideleg", "hcounteren",
            "sie", "henvcfg"))
    template = head + tail
    return {"template": template, "regex": "^" + re.escape(template).replace(
        "<X>", HEX) + "$"}


def refused_rule(steps, index=-1):
    """The refused counter of a VS domain's run INDEX (its last by
    default), the calls that the monitor answers NOT_SUPPORTED or
    INVALID_PARAM (src/mvp-sbi.c, count_call()): that list's C and T
    steps that expect either, and up to each one more that expects
    nothing."""
    calls = [step for step in script_runs(steps)[index].split(",")
             if step[:1] in ("C", "T")]
    known = sum(1 for step in calls
                if step.rpartition("=")[2] in ("-2", "-3") and "=" in step)
    unknown = sum(1 for step in calls if "=" not in step)
    return {"min": known, "max": known + unknown} if unknown else \
        {"exact": known}


def expect_document(base, row, pairs):
    """ROW's expectation from BASE, restart's (or the off copy's), each
    digest and launch register of PAIRS the row's: its run budget, each VS
    domain's bootargs and command line, its trees' sources, its image, its
    end (a NOHOLD row's with its DETAIL's cause), its management rows, each
    VS domain's refused counter, and its mark."""
    text = json.dumps(base)
    for old, new in pairs.items():
        text = text.replace(old, new)
    expect = loads(re.sub(r"budget_ticks=0x[0-9a-f]+",
                          f"budget_ticks=0x{TEST_BUDGET:x}", text))
    name, end = row["name"], row["ends"][0]
    require(expect.get("schema") == EXPECT_SCHEMA and "restart" in expect,
            "the base is not a restart expectation")
    for domain, binding in enumerate(expect["domains"]):
        lines, old = expect["domain_lines"][str(domain)], binding["bootargs"]
        require(lines.count(KERNEL + old) == 1, f"VS domain {domain}'s "
                f"lines have not its command line once")
        binding["bootargs"] = row_bootargs(old, row, domain)
        lines[lines.index(KERNEL + old)] = KERNEL + binding["bootargs"]
    for item in expect["log"]["ranges"]:
        if item["object"] == "device-tree":
            item["source"] = (f"gen/restart/tests/{name}/mvp-guest-g"
                              f"{item['domain']}.dtb")
    expect["image"] = name
    harts = [binding["hart"] for binding in expect["domains"]]
    outcome, log = outcome_of(end, harts)
    if "NOHOLD" in row["switches"]:
        # RELEASE.md's S-06: the order refused in the reboot call's wait.
        outcome.update(cause=HOLD_CAUSE, detail="domain")
    expect["outcome"] = outcome
    expect["log"].update(log)
    if end != "pass" and "record" in end:
        # M18-3f (5.3, row 16): hart 0's refusal of a record of another
        # run, its BE_MVP:RUN line, which the capture checker holds right
        # before the FAIL line.
        expect["outcome"]["run_line"] = run_line(expect, end)
    completed = len(reboots(row)) if end == "pass" else end.get("run", 1) - 1
    if "mgmt" in row:
        # M18-3c: the row's management lines, declared (4.5), each
        # requester's in hart 0's order; a VS domain whose last run
        # another terminates ends in its DOMAIN_TERMINATED.
        lines = declared(row)
        expect["mgmt"] = {"0": [], "1": []}
        for kind, domain, item in items_of(expect, lines):
            if kind == "mgmt":
                expect["mgmt"][str(domain)].append(item)
        terminated_ends(expect, lines)
        runs = {domain: 1 + sum(1 for entry, _, _ in lines
                                if entry.get("restarted") == domain)
                for domain in (0, 1)}
    else:
        # M18-3b's rows: VS domain 1's own reboots alone, from the first
        # such row of the base's (in any run: the chain's first is in its
        # second run), its runs each ended by one.
        found = [item for item in expect["mgmt"]["1"]
                 if item["fid_name"] == "reboot"]
        require(found, "the base has no own reboot of VS domain 1")
        plain_requests(row)
        expect["mgmt"] = {"0": [], "1": mgmt_rows(found[0], row, completed)}
        runs = {0: 1, 1: completed + 1}
    # Each VS domain's last run: its refused counter, in its shutdown
    # line's template too, and its requests (sbi_derived's mgmt).
    expect["counters"]["refused"] = {}
    for domain, last in sorted(runs.items()):
        rule = refused_rule(row["steps"][str(domain)])
        expect["counters"]["refused"][str(domain)] = rule
        word, form = (str(rule["exact"]),) * 2 if "exact" in rule else \
            ("<N>", "[0-9]+")
        for entry in expect["domain_control_lines"][str(domain)]:
            if entry["template"].startswith(SHUTDOWN_HEAD):
                entry["template"] = re.sub(r" refused=[^ ]+ ", lambda _: (
                    f" refused={word} "), entry["template"])
                entry["regex"] = re.sub(r"\\ refused=[^\\]+\\ ", lambda _: (
                    f"\\ refused={form}\\ "), entry["regex"])
        expect["sbi_derived"]["mgmt"][str(domain)] = {"exact": sum(
            1 for item in expect["mgmt"].get(str(domain), [])
            if item["run"] == last)}
    expect["restart_test"] = dict({"row": name, "switches": row["switches"]},
                                  **({"capture": row["capture"]}
                                     if row.get("capture") else {}))
    if any(name in ADMITS for name in row.get("capture", [])):
        # M18-3f (5.3, row 16): the hart on whose own lines alone the
        # capture checker admits the row's hook-* findings.
        expect["restart_test"]["hooked"] = hooked_hart(row)
    if len(row["ends"]) == 2:
        # A row of two ends, each with its outcome and its log's run
        # class and terminal, the capture judged under the one that its
        # console shows (check-capture.py, restart_outcomes()).
        expect["restart_test"]["outcomes"] = [
            dict(zip(("outcome", "log"), outcome_of(item, harts)))
            for item in row["ends"]]
    # Each earlier run's refused counter, which its DOMAIN_RESTARTED line
    # reports (check-capture.py's restart_findings()): a list a run.
    expect["restart_test"]["refused"] = {
        domain: [refused_rule(text, index)
                 for index in range(len(script_runs(text)) - 1)]
        for domain, text in sorted(row["steps"].items())}
    if name.endswith("-off"):
        expect.pop("boundary", None)
    if "hook" in row:
        # A hooked image (row 5): its hook's VS domain and hart, and with
        # the boundary on, that hart's M-mode counts of its stores.
        hart = expect["domains"][row["hook"]]["hart"]
        expect["breach"] = {"domain": row["hook"], "hart": hart}
        if "declaration" in row:
            # Row 16's (M18-3f): its own table, which the image checker
            # takes in place of row 5's.
            expect["breach"]["declaration"] = row["declaration"]
        if "boundary" in expect:
            expect["boundary"]["counts"] = {str(hart): hook_counts(
                row["hook"], row.get("declaration"))}
    return expect


def build_expect(args, row):
    """`expect`: the row's expectation, in --out."""
    expect = expect_document(read_json(args.expect), row,
                             io_call("row_hashes", args))
    with open(args.out, "x", encoding="utf-8", newline="\n") as handle:
        handle.write(json.dumps(expect, indent=1, sort_keys=True) + "\n")


def run_build(args):
    """`rows`, `dtb`, `header`, and `expect`; one FAIL line on stderr and
    status 1 for an input that is refused."""
    try:
        rows = load_tests(args.tests, args.restart)
        if args.command == "rows":
            text = " ".join(row_tokens(rows, switch_bits(args.restart)))
            sys.stdout.write(text + "\n")
            return 0
        require(args.row in rows, f"tests.json has no {args.row}")
        {"dtb": build_tree, "header": build_header,
         "expect": build_expect}[args.command](args, rows[args.row])
    except (Refused, KeyError, TypeError, ValueError, OSError) as error:
        print(f"BE_MVP_RESTART: FAIL {type(error).__name__}: {error}",
              file=sys.stderr)
        return 1
    return 0


class Facts:
    """What a run's judge reads of the build: the expectation, the layout,
    restart's header, and for a test row its declaration's row and the
    files that its witnesses compare (the Image and VS domain 1's tree)."""

    def __init__(self, expect, layout, restart, row=None, kernel=None,
                 tree=None, enums=None):
        self.expect, self.row = expect, row
        self.layout, self.restart = layout, restart
        self.kernel, self.tree = kernel, tree
        # M18-3f: mvp.h's phases and classes, for a row's state words,
        # and the run's notes: each finding that the row admits.
        self.enums, self.notes = enums if enums is not None or not (
            row and "state" in row.get("oracle", {})) else mvp_enums(), []
        require(expect.get("schema") == EXPECT_SCHEMA and "restart" in
                expect, "the expectation is not restart's")
        mark = expect.get("restart_test")
        require((mark is None) == (row is None) and (
            row is None or mark["row"] == row["name"] == expect["image"]),
            "the expectation's mark is not the row's")
        self.window = expect["domains"][1]
        self.pages = {page["name"]: page for page in expect["pages"]}
        self.placed = {item["object"]: item for item in expect["log"][
            "ranges"] if item.get("domain") == 1 and item["object"] in (
                "kernel-image", "device-tree")}
        self.dump = layout["G1_BLOCK_HPA"] + layout["BLOCK_STATE_OFFSET"] + \
            restart["RESTART_DUMP_OFFSET"]
        self.off = row is not None and row["name"].endswith("-off")
        self.vector = None

    def saves(self):
        """The oracle's saves that the row's witnesses read, by name:
        (address, bytes)."""
        oracle = self.row.get("oracle", {}) if self.row else {}
        out = {}
        if "window" in oracle:
            out["window"] = (self.window["hpa"], self.window["bytes"])
        for name in ("request", "response"):
            if name in oracle:
                page = self.pages[f"{name}_page"]
                out[name] = (int(page["hpa"], 16), int(page["bytes"], 16))
        if "dump" in oracle:
            out["dump"] = (self.dump, 8 * (1 + len(DUMP_CSRS) + 7 * 4))
        if oracle.get("dump") == "start":
            copy = self.copy()
            out["copy"] = (int(copy["hpa"], 16), int(copy["bytes"], 16))
        return out

    def copy(self):
        """VS domain 1's pristine copy (4.2), as the expectation has it."""
        copies = [item for item in self.expect["restart"]["restartable"]
                  if item["domain"] == 1]
        require(len(copies) == 1, "the expectation has not one copy of VS "
                "domain 1")
        return copies[0]

    def csrs(self):
        """The CSRs of VS domain 1's hart that the oracle reads by name: in
        a `start` row those of the dump that the row's image holds (4.14),
        each on every machine of the row; vsatp where the row reads it."""
        oracle = self.row.get("oracle", {}) if self.row else {}
        names = ("vsatp",) if "vsatp" in oracle else ()
        if oracle.get("dump") == "start":
            names = tuple(name for name in DUMP_CSRS if not (
                self.off and name in OFF_ABSENT))
        return names

    def state_words(self):
        """(name, address) of each state word that the row's oracle reads
        (M18-3f), by VS domain: its hart's phase and failure's class
        (one word, the class its upper half), its run, and its pending
        bits where the row gives them."""
        oracle = self.row.get("oracle", {}) if self.row else {}
        out = []
        require(self.restart["RESTART_STATE_FAILURE_OFFSET"] ==
                self.restart["RESTART_STATE_PHASE_OFFSET"] + 4,
                "the phase's and the failure's words are not one")
        for domain, item in sorted(oracle.get("state", {}).items()):
            base = self.layout[f"G{domain}_BLOCK_HPA"] + \
                self.layout["BLOCK_STATE_OFFSET"]
            out += [(f"g{domain}-{name}", base + self.restart[
                f"RESTART_STATE_{name.upper()}_OFFSET"])
                for name in ("phase", "run", "bits") if name in item]
        return out

    def words(self):
        """The oracle's v3 words file of the row's reads."""
        hart = self.window["hart"]
        return {"schema": WORDS_SCHEMA, "words": [
            {"name": name, "address": f"0x{address:x}", "expected": None}
            for name, address in self.state_words()], "devices": [],
                "ranges": [], "events": [], "csrs": [
                    {"name": f"h{hart}-{name}", "hart": hart, "csr": name,
                     "class": "readable"} for name in self.csrs()],
                "saves": [
                    {"name": name, "address": f"0x{address:x}",
                     "bytes": size} for name, (address, size) in
                    self.saves().items()]}


def words_of(data):
    return struct.unpack(f"<{len(data) // 8}Q", data)


def mvp_enums(path=MVP_H):
    """mvp.h's phases and failure classes, {kind: {name: number}}, each
    name in lower case with hyphens, as restart's images compile them
    (BE_MVP_RESTART defined: every member counts)."""
    text = re.sub(r"/\*.*?\*/", "", pathlib.Path(path).read_text(
        encoding="utf-8"), flags=re.S)
    out = {}
    for kind, body in ENUM.findall(text):
        names, value = {}, 0
        for member, given in MEMBER.findall(body):
            value = int(given) if given else value
            names[member.lower().replace("_", "-")] = value
            value += 1
        out[kind] = names
    require(set(out) == {"phase", "class"} and set(PHASES) <= set(
        out["phase"]), "mvp.h's enums are not as the judge reads them")
    return out


def vs_ecall_cause(path=MVP_H):
    """mvp.h's cause of an ecall from VS mode, BE_MVP_SCAUSE_VS_ECALL, by
    which the MVP's images decode a VS domain's exits: its one line of
    definition, BE_U64_C of a number, read as that number. The judges'
    self-tests tie their HOLD_CAUSE to it (RELEASE.md's S-06)."""
    lines = [line for line in pathlib.Path(path).read_text(
        encoding="utf-8").split("\n") if re.match(
            r"\s*#\s*define\s+BE_MVP_SCAUSE_VS_ECALL\b", line)]
    form = [re.fullmatch(r"#define BE_MVP_SCAUSE_VS_ECALL\t+BE_U64_C\("
                         r"([0-9]+)\)", line) for line in lines]
    require(len(lines) == 1 and form[0], f"mvp.h defines "
            f"BE_MVP_SCAUSE_VS_ECALL in {len(lines)} lines, not in one of "
            f"the form BE_U64_C(number)")
    return int(form[0][1])


def state_findings(facts, record):
    """The oracle's read of each VS-domain hart's own state words that the
    row names (M18-3f; 5.3, row 16), outside hart 0's console: its phase,
    its failure's class (none, where the row gives none), its run, and
    its pending bits where the row gives them, each the row's."""
    words = {item["name"]: int(item["value"], 16)
             for item in record.get("words", ())
             if isinstance(item.get("value"), str)}
    names = {kind: {number: name for name, number in table.items()}
             for kind, table in facts.enums.items()}
    out = []
    for domain, item in sorted(facts.row["oracle"]["state"].items()):
        key = f"g{domain}-"
        require(all(key + name in words for name in item
                    if name != "failure"), f"the oracle's record has not "
                f"VS domain {domain}'s state words")
        require(item.get("failure", "none") in facts.enums["class"],
                f"no class {item.get('failure')} in mvp.h")
        word = words[key + "phase"]
        got = {"phase": names["phase"].get(word & 0xffffffff,
                                           f"#{word & 0xffffffff}"),
               "failure": names["class"].get(word >> 32, f"#{word >> 32}"),
               "run": words[key + "run"]}
        want = {"phase": item["phase"], "failure": item.get("failure",
                                                            "none"),
                "run": item["run"]}
        if "bits" in item:
            got["bits"] = f"0x{words[key + 'bits']:x}"
            want["bits"] = f"0x{int(item['bits'], 16):x}"
        out += [f"state: VS domain {domain}'s hart's {name} {got[name]}, "
                f"not {want[name]}" for name in want
                if got[name] != want[name]]
    return out


def witness_lines(row):
    """Which witness decides ROW's end, and which hold it (M18-3f; 5.3,
    row 16), for a row with state words or a hook: where hart 0 is hooked,
    none of its lines; the oracle's saves decide where the row has them,
    else the oracle's state words for a failure, else (a pass) the guests'
    accounts. Where hart 0 is honest, its lines decide; the others named
    hold."""
    oracle = row.get("oracle", {})
    saves = [key for key in ("window", "request", "response", "dump")
             if key in oracle]
    state = sorted(oracle.get("state", {}))
    if not state and hooked_hart(row) is None:
        return []
    named = {"saves": f"the oracle's {', '.join(saves)}" if saves else None,
             "state": "the oracle's state words of VS domain " +
             " and ".join(state) if state else None,
             "accounts": "the guests' accounts"}
    if hooked_hart(row) == 0:
        order = ("saves", "accounts", "state") if row["ends"] == [
            "pass"] else ("saves", "state", "accounts")
        held = [named[key] for key in order if named[key]]
        return [f"witness decides: {held[0]}",
                f"witness holds: {'; '.join(held[1:])}",
                "witness none: hart 0's lines (hart 0 hooked)"]
    held = [named[key] for key in ("saves", "state", "accounts")
            if named[key]]
    return ["witness decides: hart 0's lines (hart 0 honest)",
            f"witness holds: {'; '.join(held)}"]


def bits_lie(item, text):
    """Whether TEXT is ITEM's request line (an expectation's management
    row) but for its bits, which hold ITEM's and more: a hooked hart 0's
    delivery (M18-3f, h-c-bound)."""
    match = re.search(r" bits=(0x[0-9a-f]+) ", text)
    if "bits" not in item or not match:
        return False
    bits = int(match.group(1), 16)
    return bits != item["bits"] and bits & item["bits"] == item["bits"] and \
        re.fullmatch(item["line"]["regex"], text.replace(
            match.group(0), f" bits={item['bits']:#x} ", 1)) is not None


def placed_ranges(facts):
    """The window's placed ranges: (offset, the build's bytes), the Image
    and VS domain 1's tree."""
    out = []
    for name, data in (("kernel-image", facts.kernel),
                       ("device-tree", facts.tree)):
        item = facts.placed[name]
        require(int(item["length"], 16) == len(data), f"the {name}'s length "
                f"is not the build's file's")
        out.append((int(item["base"], 16) - facts.window["hpa"], data))
    return out


def outside(window, ranges):
    """The window's bytes outside RANGES, each range's span zeroed."""
    rest = bytearray(window)
    for at, data in ranges:
        rest[at:at + len(data)] = bytes(len(data))
    return rest


def has_canary(data):
    """Whether DATA holds a word of VS domain 1's child, its tag the high
    half of a little-endian word."""
    tag = struct.pack("<I", CANARY)
    at = data.find(tag)
    while at >= 0 and at % 8 != 4:
        at = data.find(tag, at + 1)
    return at >= 0


def window_findings(facts, how, window):
    """The window's witness HOW: placed (the build's Image and tree, every
    other word zero), canary (a word of VS domain 1's child outside the
    placed ranges), placed-or-zero (each range the build's or zero, every
    other word zero), image-byte (as placed, but for the Image's byte that
    the copy's seed inverts, inverted)."""
    ranges = placed_ranges(facts)
    rest = outside(window, ranges)
    if how == "canary":
        return [] if has_canary(bytes(rest)) else [
            "window: no canary word of the run before"]
    out = [] if rest.count(0) == len(rest) else [
        f"window: a nonzero byte outside the placed ranges, at offset "
        f"0x{len(rest) - len(rest.lstrip(bytes(1))):x}"]
    for at, data in ranges:
        found = window[at:at + len(data)]
        if how == "placed-or-zero" and found.count(0) == len(found):
            continue
        if how == "image-byte" and data is facts.kernel:
            want = bytearray(data)
            want[COPY_SEED] ^= 0xff
            if found != want:
                out.append("window: the Image is not the build's with the "
                           "seed's byte inverted")
        elif found != data:
            out.append(f"window: the range at offset 0x{at:x} is not the "
                       f"build's")
    return out


def page_findings(facts, name, how, data):
    """A page's witness: the response page zero, or as VS domain 1's
    earlier run left it (earlier_findings()); the request page kept (word
    0 a stage that VS domain 0's script writes, each other word its
    request word where the script has K, else zero)."""
    words = words_of(data)
    if how == "zero":
        return [] if not any(words) else [f"{name}: a nonzero word"]
    if how == "earlier":
        return earlier_findings(facts, words)
    script = facts.row["steps"]["0"].split(",")
    stages = {STAGE << 32 | int(step[1:]) for step in script
              if re.fullmatch(r"S[0-9]+", step)}
    keep = "K" in script
    out = [] if words[0] in stages else [f"request: word 0 is "
                                         f"0x{words[0]:x}, no stage of VS "
                                         f"domain 0's script"]
    bad = [n for n in range(1, len(words)) if words[n] != (
        REQUEST << 32 | n if keep else 0)]
    return out + ([f"request: word {bad[0]} is 0x{words[bad[0]]:x}"]
                  if bad else [])


def earlier_findings(facts, words):
    """M18-3d (row 17's control, SKIP_PAGES): the response page at the cut
    point as VS domain 1's earlier run left it (guest/mvp-io.c): word 0
    its ack of the stage that it read, a stage of VS domain 0's script,
    whose list of VS domain 1's script holds steps; word 1 its intent at
    that stage, one of that list's N kinds, or zero where it has no N;
    each other word its response word where that list has K, else zero.
    A list with a sync (N5) moves the stage; no row reads its page."""
    script = facts.row["steps"]["0"].split(",")
    stages = {int(step[1:]) for step in script
              if re.fullmatch(r"S[0-9]+", step)}
    parts, stage = lists(facts.row["steps"]["1"]), words[0] & 0xffffffff
    if words[0] >> 32 != ACK or stage not in stages or not (
            stage <= len(parts) and parts[stage - 1]):
        return [f"response: word 0 is 0x{words[0]:x}, no ack of a stage "
                f"of VS domain 0's script"]
    steps = parts[stage - 1].split(",")
    intents = {INTENT << 32 | int(step[1:]) << 8 | stage for step in steps
               if re.fullmatch(r"N[0-9]+", step)} or {0}
    keep = "K" in steps
    out = [] if words[1] in intents else [f"response: word 1 is "
                                          f"0x{words[1]:x}"]
    bad = [n for n in range(2, len(words)) if words[n] != (
        RESPONSE << 32 | n if keep else 0)]
    return out + ([f"response: word {bad[0]} is 0x{words[bad[0]]:x}"]
                  if bad else [])


def first_entry(facts, console):
    """The first entry's value of each CSR of the dump (4.2's matrix: zero,
    but stvec, hstatus, and what the arm helper sets; C-13: at the cut
    point every CSR equals the first entry's but the time fields), by its
    source: the expectation's READY line of VS domain 1's hart (hgatp, the
    hstatus controls, the arm helper's hideleg, hcounteren, sie, henvcfg,
    and vstimecmp, all ones); the console's READY line of that hart, the
    first entry's readback, for hedeleg, which the expectation leaves open
    (WARL); the layout for sscratch, the trusted stack's top; the monitor's
    ELF for stvec, the trap vector; the read-only XL fields of sstatus,
    vsstatus, and hstatus; the doorbell's route for hideleg's VSSIP (4.7);
    zero for every other. hstateen0, which no code of restart's images
    writes, and vsiselect, which step 7 and the dump save and restore, keep
    the hart's reset value, zero: a dump taken at the first entry, under
    QEMU, read both zero, and every other CSR as here. Of the others that
    the entry reset (be_r3_arch_reset_state) does not write: htinst holds
    the last trap's word, the reboot's ecall's or an interrupt's, zero;
    hip and hgeip, views of hvip, the tick, and the files, read nothing
    pending; hvien and sstateen0 are step 7's, cleared. None for the CSRs
    set apart (APART)."""
    hart = facts.window["hart"]
    head = f"BE_MVP:09 HART_READY hart={hart} domain=1 "
    lines = [item["template"] for item in facts.expect["control_lines"]
             if item["template"].startswith(head)]
    require(len(lines) == 1, "the expectation has not one READY line of VS "
            "domain 1's hart")
    ready = dict(field.split("=", 1) for field in lines[0][len(head):].split())
    seen = [int(value, 16) for number, value in READY.findall(console)
            if int(number) == hart]
    require(len(seen) == 1, f"the console has {len(seen)} READY lines of "
            f"hart {hart}")
    require(facts.vector is not None, "a start row needs the monitor's ELF")
    first = dict.fromkeys(DUMP_CSRS, 0)
    first.update({name: int(ready[name], 16) for name in (
        "hgatp", "hcounteren", "sie", "henvcfg", "vstimecmp")})
    first.update(
        sstatus=XL64, vsstatus=XL64, stvec=facts.vector,
        sscratch=facts.layout["G1_BLOCK_HPA"] +
        facts.layout["BLOCK_STACK_TOP_OFFSET"],
        hstatus=XL64 | int(ready["hstatus_controls"], 16), hedeleg=seen[0],
        hideleg=int(ready["hideleg"], 16) | VSSIP)
    first.update(dict.fromkeys(APART))
    return first


def dump_findings(facts, how, data, first=None):
    """The dump's witness HOW: start (each CSR at its first entry's value,
    FIRST, but those set apart, hvip by its own bits (own_bits()), and the
    files cleared, or in the off copy the words that it does not read its
    marker), or one seeded class's seeded value."""
    words = words_of(data)
    require(len(words) == 1 + len(DUMP_CSRS) + 28, "the dump's length")
    if words[0] != facts.restart["RESTART_DUMP_MAGIC"]:
        return ["dump: no magic (not whole)"]
    csr = dict(zip(DUMP_CSRS, words[1:]))
    files = [words[1 + len(DUMP_CSRS) + 4 * n:][:4] for n in range(7)]
    absent = facts.restart["RESTART_DUMP_ABSENT"]
    seeded = {
        "seeded-hvip": csr["hvip"] & VSSIP != 0,
        "seeded-hvien": csr["hvien"] & LOCAL13 != 0,
        "seeded-files": all(file[0] == 1 and file[2] & 2 and file[3] & 2
                            for file in files),
        "seeded-sstateen0": csr["sstateen0"] != 0}
    if how in seeded:
        return [] if seeded[how] else [f"dump: {how[7:]} not as seeded"]
    out = []
    for name in DUMP_CSRS:
        label, want = name, first[name]
        if facts.off and name in OFF_ABSENT:
            label, want = f"{name} absent", absent
        if want is not None and own_bits(facts, name, csr[name]) != \
                own_bits(facts, name, want):
            out.append(f"dump: {label} 0x{csr[name]:x}, not its start value "
                       f"0x{want:x}")
    if facts.off:
        if not all(word == absent for file in files for word in file):
            out.append("dump: files absent not at their start value")
    elif any(word for file in files for word in file):
        out.append("dump: files not at their start value")
    return out


def read_findings(facts, record, data):
    """In a start row, the oracle's read of each CSR of the dump by name
    (4.14), held to the dump's word: the dump against a witness outside
    the monitor. APART aside, which the failure path moves; hvip, which
    the halt path writes (F14), is held, since a restart's failure waits
    for its acknowledgement and parks, and writes it not: its own bits
    alone, on both sides (own_bits())."""
    words = words_of(data)
    if words[0] != facts.restart["RESTART_DUMP_MAGIC"]:
        return []
    csr = dict(zip(DUMP_CSRS, words[1:]))
    reads = {}
    for item in record.get("csrs", ()):
        reads.setdefault(item["name"], []).append(item["value"])
    out = []
    for name in facts.csrs():
        values = reads.get(f"h{facts.window['hart']}-{name}", [])
        if len(values) != 1:
            out.append(f"oracle: {len(values)} reads of {name}")
        elif name not in APART and own_bits(facts, name, int(
                values[0], 16)) != own_bits(facts, name, csr[name]):
            out.append(f"oracle: {name} {values[0]}, the dump's "
                       f"0x{csr[name]:x}")
    return out


def copy_findings(facts, data):
    """VS domain 1's copy at the cut point (4.14): the build's Image at its
    offset and the tree at its own, every other byte zero, as hart 0 fills
    it before the barrier (tools/gen-breach.py models it so)."""
    copy = facts.copy()
    want = bytearray(int(copy["bytes"], 16))
    for at, part in ((int(copy["image_offset"], 16), facts.kernel),
                     (int(copy["dtb_offset"], 16), facts.tree)):
        want[at:at + len(part)] = part
    require(len(want) == len(data), "the copy's length")
    differ = [at for at in range(len(data)) if data[at] != want[at]] \
        if data != want else []
    return [f"copy: {len(differ)} of {len(data)} bytes not the build's Image "
            f"and tree, the first at offset 0x{differ[0]:x}"] if differ else []


def script_findings(expect, console, row=None, notes=None):
    """Each guest's script lines: at least one, each naming its tree's
    be.steps (the first 8 bytes of its SHA-256). M18-3f: none, admitted
    (and noted in NOTES) in a ROW that ends in a failure, where its first
    BE_MVP:FAIL line, of a class that ROW declares, comes before any line
    of that guest's init."""
    out, lines = [], console.splitlines()
    fail = next((index for index, line in enumerate(lines)
                 if line.startswith("BE_MVP:FAIL ")), None)
    early = row is not None and "pass" not in row["ends"] and \
        fail is not None and lines[fail][len("BE_MVP:FAIL "):] in {
            end["fail"] for end in row["ends"]}
    for domain, binding in enumerate(expect["domains"]):
        steps = re.search(r" be\.steps=(\S+)", binding["bootargs"])
        require(steps, f"VS domain {domain}'s bootargs name no script")
        want = hashlib.sha256(steps.group(1).encode()).hexdigest()[:16]
        found = [match.group(1) for match in SCRIPT.finditer(
            "\n".join(line.split(binding["prefix"], 1)[1] for line in
                      console.splitlines() if binding["prefix"] in line))]
        if not found and early and not any(
                binding["prefix"] + "MVPINIT " in line
                for line in lines[:fail]):
            if notes is not None:
                notes.append(f"admitted G{domain}: no script line, its "
                             f"init's first line after the FAIL line")
            continue
        if not found or any(value != want for value in found):
            out.append(f"G{domain}: script lines {found or 'none'}, not "
                       f"its tree's {want}")
    return out


def own_row(expect):
    """restart's own runs as a row of the declaration's form: each VS
    domain's script, from its bootargs."""
    steps = {str(domain): re.search(r" be\.steps=(\S+)", binding[
        "bootargs"]).group(1) for domain, binding in enumerate(
            expect["domains"])}
    return {"name": "restart", "steps": steps, "switches": [],
            "kernel": {}}


def bits_of(item):
    """An expectation's management row's bits (a notify's), as a number,
    or None."""
    value = item.get("bits")
    return value if value is None or type(value) is int else int(value, 16)


def chain_findings(expect):
    """restart's own runs: the expectation's management rows against the
    chain's scripts (scenarios/restart/steps.json): VS domain 0's, in
    order, the requests of its script, each its function, its target, its
    result, and a notify's bits, in its run 1; VS domain 1's, run by run,
    the requests of its run's list, each so (a request's seq counts from
    1 in each run), its own reboots among them, of their type, each into
    the next run, one for each run that one ends; and for each run of VS
    domain 1 that another VS domain's restart ends (its list ends in H),
    a restart of it by VS domain 0 that succeeds into its next run. An
    expected error of None (a step without one) holds any result."""
    row = own_row(expect)
    host = run_calls(row["steps"]["0"], False, "cold")
    want = [(1, seq, fid, target, error, bits) for seq, (
        fid, target, error, _, bits) in enumerate(host, 1)]
    got = [(item["run"], item["seq"], item["fid_name"], item["target"],
            item["result"], bits_of(item))
           for item in expect["mgmt"].get("0", [])]
    out = [] if got == want else [f"mgmt: VS domain 0's rows {got}, its "
                                  f"script's requests {want}"]
    ends = list(enumerate(run_ends(row), 1))
    kind = reboot_type(row)
    want = [(run, seq, fid, 1 if fid == "reboot" else target, error, bits,
             how, run + 1 if fid == "reboot" else None)
            for run, part in enumerate(script_runs(row["steps"]["1"]), 1)
            for seq, (fid, target, error, how, bits) in enumerate(
                run_calls(part, restartable(row, 1), kind), 1)]
    got = [(item["run"], item["seq"], item["fid_name"], item["target"],
            item["result"], bits_of(item), item.get("type"),
            item["target_run"]) for item in expect["mgmt"].get("1", [])]
    if len(got) != len(want) or any(
            any(wanted is not None and wanted != have
                for wanted, have in zip(one, other))
            for one, other in zip(want, got)) or [
                (item[0], item[6]) for item in got if item[2] ==
                "reboot" and item[4] == 0] != [
                    (run, how) for run, (end, how) in ends
                    if end == "reboot"]:
        out.append(f"mgmt: VS domain 1's rows {got}, its script's requests "
                   f"{want}")
    for run, (how, _) in ends:
        if how == "peer" and not any(
                (item["fid_name"], item["target"], item["target_run"],
                 item["result"]) == ("restart", 1, run + 1, 0)
                for item in expect["mgmt"].get("0", [])):
            out.append(f"mgmt: VS domain 1's run {run} holds, and no "
                       f"restart of VS domain 0's ends it")
    return out


# The responsible human's `restart margin: retry` (2026-12-09): the two
# forms of a path above half its window, restart_paths()' and
# call_paths()'. A record whose every finding is one of them is MARGIN;
# any other finding beside them makes it FAIL.
MARGIN = re.compile(r"path: (?:VS domain [01]'s restart into run [0-9]+|"
                    r"G[01] run [0-9]+ request [0-9]+ \([a-z_]+\)), "
                    r"[0-9]+ ticks, above half its window \([0-9]+ ticks\)")


def verdict_of(findings):
    """A record's verdict word: PASS without a finding, MARGIN where every
    finding is a path above half its window (MARGIN), FAIL otherwise."""
    if not findings:
        return "PASS"
    return "MARGIN" if all(MARGIN.fullmatch(text) for text in findings) \
        else "FAIL"


def restart_paths(console, window):
    """Each restart that hart 0 reports done in CONSOLE, measured: a path
    line of seven intervals, by the capture's own stamps, and its path, the
    management line's service, from the request's post to hart 0's answer,
    which the seven sum to. In the order of the restart's events (the line
    gives decision first): handoff, from the request's post to the start of
    the restart on the restarting hart, once it has taken RESTART (the
    request's wait for hart 0, hart 0's decision and its drain to the
    marks, and RESTART's wait for the target, among it); clear, the
    restart's steps 2 to 4 (the earlier run's state reset, the window and
    each declared page that the VS domain may write cleared); copy, step 5
    (the Image and the device tree placed); hash, step 6 (their digests);
    entry, steps 7 to 15, to the time at which the restart re-arms the
    hart's tick for the new run, its start; report, from that start to
    RESTARTED's post (steps 16 to 18); and decision, from that post to
    hart 0's answer (RESTARTED's wait in the restarting hart's ring, and
    hart 0's taking of it). The names decision and handoff are historical
    (the comment above SERVED), and the line keeps them; their rename is
    owed with this judge's next change. A finding for each path above
    half of WINDOW, the requester's, and for each report that cannot be
    measured: a RESTARTED line, or a management line of a restart served
    (result 0, target_state restarted), not of its form, or twice for one
    run, or without the other."""
    served, restarted, findings = {}, {}, []
    for line in console.splitlines():
        for pattern, found, name, head in (
                (SERVED, served, "management line", "BE_MVP:MGMT "),
                (RESTARTED, restarted, "RESTARTED line",
                 "BE_MVP:12 DOMAIN_RESTARTED ")):
            if not line.startswith(head) or found is served and \
                    " result=0 target_state=restarted " not in line:
                continue
            match = pattern.fullmatch(line)
            if not match:
                findings.append(f"restart: a {name} not of its form")
                continue
            key = int(match[1]), int(match[2])
            if key in found:
                findings.append(f"restart: VS domain {key[0]}'s run "
                                f"{key[1]}, its {name} twice")
            found[key] = [int(value, 16) for value in match.groups()[2:]]
    for domain, run in sorted(served.keys() ^ restarted.keys()):
        name = "management line" if (domain, run) in served else \
            "RESTARTED line"
        findings.append(f"restart: VS domain {domain}'s run {run}, its "
                        f"{name} alone")
    lines = []
    for domain, run in sorted(served.keys() & restarted.keys()):
        decided, path = served[domain, run]
        entered, taken, cleared, placed, hashed, take = \
            restarted[domain, run]
        lines.append(f"path domain={domain} run={run} decision="
                     f"{decided - take + path} handoff={taken - decided} "
                     f"clear={cleared - taken} copy={placed - cleared} "
                     f"hash={hashed - placed} entry={entered - hashed} "
                     f"report={take - entered} path={path} window={window}")
        if 2 * path > window:
            findings.append(f"path: VS domain {domain}'s restart into run "
                            f"{run}, {path} ticks, above half its window "
                            f"({window} ticks)")
    return lines, findings


# M18-3c: the guests' lines that the judge reads (guest/mvp-io.c),
# and hart 0's lines of a request and of its target's transitions.
GUEST_LINES = {
    "beat": re.compile(r"MVPINIT 22 RESTART beat n=[0-9]+ count=([0-9]+) "
                       r"time=([0-9]+)"),
    "stage": re.compile(r"MVPINIT 22 RESTART stage read=([0-9]+) "
                        r"word=0x[0-9a-f]+ count=0 time=[0-9]+"),
    "ack": re.compile(r"MVPINIT 22 RESTART ack write=([0-9]+)(?: n=[0-9]+)? "
                      r"count=[0-9]+ time=[0-9]+"),
    "go": re.compile(r"MVPINIT 22 RESTART go stage=([0-9]+) .*"),
    "call": re.compile(r"MVPINIT 23 CALL n=([0-9]+) fid=([0-9]+) "
                       r"target=[0-9]+ bits=0x[0-9a-f]+ count=[0-9]+ "
                       r"time=([0-9]+)"),
    "done": re.compile(r"MVPINIT 23 DONE n=([0-9]+) fid=([0-9]+) "
                       r"error=(-?[0-9]+) value=(0x[0-9a-f]+) "
                       r"expect=(?:-?[0-9]+|any) ok=([01]) count=[0-9]+ "
                       r"time=([0-9]+)"),
    # M18-3d: a take of the handler's log (seq, time, sip, error, bits),
    # and a D step met (want, have, time).
    "take": re.compile(r"MVPINIT 24 TAKE seq=([0-9]+) time=([0-9]+) "
                       r"sip=(0x[0-9a-f]+) error=(-?[0-9]+) "
                       r"bits=(0x[0-9a-f]+)"),
    "bits": re.compile(r"MVPINIT 22 RESTART bits want=(0x[0-9a-f]+) "
                       r"have=(0x[0-9a-f]+) n=[0-9]+ count=[0-9]+ "
                       r"time=([0-9]+)"),
    "reset": re.compile(r"MVPINIT 25 RESET how=call type=(0x[0-9a-f]+) "
                        r"reason=(0x[0-9a-f]+) n=([0-9]+) count=[0-9]+ "
                        r"time=([0-9]+)"),
    "returned": re.compile(r"MVPINIT 25 RESET returned error=(-?[0-9]+) "
                           r"expect=(?:-?[0-9]+|any) ok=([01]) n=([0-9]+) "
                           r"count=[0-9]+ time=([0-9]+)"),
    "reboot": re.compile(r"MVPINIT 25 RESET how=(?:reboot|panic) n=[0-9]+ "
                         r"count=[0-9]+ time=[0-9]+"),
    "stall": re.compile(r"MVPINIT 22 RESTART (?:stall|error) .*"),
    # The line after which a run's takes go unprinted (guest/mvp-io.c,
    # RS_TAKES).
    "capped": re.compile(r"MVPINIT 22 RESTART takes printed=([0-9]+)"),
    "line": re.compile(r".*")}
MONITOR_LINES = {
    "mgmt": re.compile(rf"BE_MVP:MGMT hart=\d+ domain=(\d+) run=(\d+) "
                       rf"seq=(\d+) fid=([a-z]+)(?: type=[a-z]+)? "
                       rf"target=\d+ target_run=(?:\d+|none)"
                       rf"(?: bits=({HEX}))? result=(0|-\d+) "
                       rf"target_state=(?:[a-z]+|-) ticks={HEX} "
                       rf"service=({HEX})"),
    "PAUSED": re.compile(r"BE_MVP:12 DOMAIN_PAUSED hart=\d+ domain=(\d+) "
                         r"by=(\d+) .*"),
    "RESUMED": re.compile(r"BE_MVP:12 DOMAIN_RESUMED hart=\d+ "
                          r"domain=(\d+) by=(\d+) .*"),
    "TERMINATED": re.compile(r"BE_MVP:12 DOMAIN_TERMINATED hart=\d+ "
                             r"domain=(\d+) by=(\d+) .*"),
    "restarted": re.compile(r"BE_MVP:12 DOMAIN_RESTARTED hart=\d+ "
                            r"domain=(\d+) run=(\d+) by=(\d+)"
                            r"(?: .* dropped=(0x[0-9a-f]+) "
                            r"notices=(none|g[0-9]+(?:,g[0-9]+)*))? .*"),
    # M18-3d (4.7): a notice's receipt, or its drop (receiver, its run,
    # sender, its new run, bits, result, ticks, service); and a VS
    # domain's shutdown, which ends it as a receiver.
    "notice": re.compile(rf"BE_MVP:NOTICE hart=\d+ domain=(\d+) "
                         rf"run=(\d+) from=(\d+) from_run=(\d+) "
                         rf"bits=({HEX}) result=(pending|not-delivered) "
                         rf"ticks=({HEX}) service=({HEX})"),
    "SHUTDOWN": re.compile(r"BE_MVP:12 DOMAIN_SHUTDOWN hart=\d+ "
                           r"domain=(\d+) .*")}
# hart 0's lines of requests and transitions, in hart 0's order
# (order_findings()); a notice's and a shutdown's lines are not among them.
ORDERED = ("mgmt", "PAUSED", "RESUMED", "TERMINATED", "restarted")
TRANSITION = {"pause": "PAUSED", "resume": "RESUMED",
              "terminate": "TERMINATED"}


def events_of(expect, console):
    """The run's lines that the judge reads, in order: hart 0's (kind,
    match), and each guest's (kind, VS domain, run, match), its run counted
    by its VS domain's DOMAIN_RESTARTED lines (a run's lines come between
    its start and the next one's: restart's drain)."""
    run, out = {0: 1, 1: 1}, []
    prefixes = [binding["prefix"] for binding in expect["domains"]]
    for line in console.splitlines():
        for kind, pattern in MONITOR_LINES.items():
            match = pattern.fullmatch(line)
            if match:
                if kind == "restarted":
                    run[int(match[1])] = int(match[2])
                out.append((kind, None, None, match))
        for domain, prefix in enumerate(prefixes):
            if line.startswith(prefix):
                text = line[len(prefix):]
                for kind, pattern in GUEST_LINES.items():
                    match = pattern.fullmatch(text)
                    if match:
                        out.append((kind, domain, run[domain], match))
                        break
    return out


def account_findings(row, expect, events):
    """Each guest's own account of its runs (guest/mvp-io.c's lines): each
    call's and each returned reset's ok=1; in a row that passes, each
    call's DONE in its run, and no stall or error line; each run's beats
    counted from 1, one by one; and each run of VS domain 1 reading the
    stage of its list, run k the stage of its script's k-th list that
    holds steps (script_runs())."""
    out, passes = [], expect["outcome"].get("pass") is True
    stages = [index for index, part in enumerate(lists(row["steps"]["1"]),
                                                 1) if part]
    beats, read, open_calls = {}, {}, {}
    for kind, domain, run, match in events:
        if domain is None:
            continue
        where = f"G{domain} run {run}"
        if kind == "beat":
            last = beats.get((domain, run), 0)
            if int(match[1]) != last + 1:
                out.append(f"{where}: beat count={match[1]} after {last}")
            beats[domain, run] = int(match[1])
        elif kind == "stage" and domain == 1:
            read.setdefault(run, []).append(int(match[1]))
        elif kind == "call":
            open_calls.setdefault((domain, run), set()).add(match[1])
        elif kind in ("done", "returned") and \
                match[5 if kind == "done" else 2] != "1":
            out.append(f"{where}: {match[0][:80]!r}, not as its step "
                       f"expects")
        elif kind == "stall" and passes:
            out.append(f"{where}: {match[0][:80]!r}")
        if kind == "done":
            open_calls.get((domain, run), set()).discard(match[1])
    if passes:
        out += [f"G{domain} run {run}: a call without its DONE (n={n})"
                for (domain, run), calls in sorted(open_calls.items())
                for n in sorted(calls)]
    runs = {run for _, domain, run, _ in events if domain == 1}
    for run in sorted(runs):
        want = stages[run - 1:run]
        if read.get(run, []) != want:
            out.append(f"G1 run {run}: stages read {read.get(run, [])}, "
                       f"its list's {want}")
    return out


def requests_of(row, events):
    """Each guest's management requests (4.4), by (VS domain, run), in their
    order (hart 0's seq): (function, call, return), each a guest line's
    match and its event's index: a call of FIDs 0 to 3 but one that its
    own hart refuses unsupported (-2: a VS domain without the extension),
    and, where its VS domain is restartable, a reset call of a cold or
    warm reboot with reason none, and its R's or X's reboot (no return).
    An unanswered call's return is None."""
    out, waiting = {}, {}
    for index, (kind, domain, run, match) in enumerate(events):
        if domain is None:
            continue
        key = domain, run
        if kind == "call" and int(match[2]) in NAMES:
            waiting[key] = (NAMES[int(match[2])], (match, index))
        elif kind == "done" and key in waiting and match[1] == waiting[
                key][1][0][1]:
            name, call = waiting.pop(key)
            if match[3] != "-2":
                out.setdefault(key, []).append((name, call, (match,
                                                             index)))
        elif kind == "reset" and restartable(row, domain) and \
                int(match[1], 16) in (1, 2) and int(match[2], 16) == 0:
            waiting[key] = ("reboot", (match, index))
        elif kind == "returned" and key in waiting and \
                waiting[key][0] == "reboot":
            name, call = waiting.pop(key)
            out.setdefault(key, []).append((name, call, (match, index)))
        elif kind == "reboot" and restartable(row, domain):
            out.setdefault(key, []).append(("reboot", (match, index),
                                            None))
    for key, (name, call) in waiting.items():
        out.setdefault(key, []).append((name, call, None))
    return out


def call_paths(row, events, window):
    """Each guest's request, from its call to its answer (4.10: M18-3c, a
    peer's request): its path, its return's time less its call's (both
    the time CSR), matched to hart 0's line of it (its requester, its run,
    and its seq), of its function and its result, whose service= is no
    longer than the path (but a pause that EARLY_ANSWER answers at its
    post, before its line); a finding for a path above half of WINDOW,
    and for a request without its line in a row that passes; and a path
    line for each function, its greatest."""
    lines, findings, greatest = [], [], {}
    mgmt = {(int(match[1]), int(match[2]), int(match[3])): match
            for kind, domain, _, match in events
            if kind == "mgmt" and domain is None}
    early = "EARLY_ANSWER" in row.get("switches", [])
    for (domain, run), asked in sorted(requests_of(row, events).items()):
        for seq, (name, (call, _), answer) in enumerate(asked, 1):
            where = f"G{domain} run {run} request {seq} ({name})"
            line = mgmt.get((domain, run, seq))
            if line is None:
                if answer is not None:
                    findings.append(f"{where}: no line of hart 0's")
                continue
            if line[4] != name:
                findings.append(f"{where}: hart 0's line names {line[4]}")
            if answer is None:
                continue
            answered = answer[0]
            error = answered[3] if name != "reboot" else answered[1]
            if int(error) != int(line[6]):
                findings.append(f"{where}: answered {error}, hart 0's line "
                                f"result={line[6]}")
            path = int(answered[6 if name != "reboot" else 4]) - int(
                call[3] if name != "reboot" else call[4])
            service = int(line[7], 16)
            if service > path and not (early and name == "pause"):
                findings.append(f"{where}: hart 0's service {service} "
                                f"above its path {path}")
            if 2 * path > window:
                findings.append(f"path: {where}, {path} ticks, above half "
                                f"its window ({window} ticks)")
            if path > greatest.get(name, (-1,))[0]:
                greatest[name] = (path, service, domain, run, seq)
    for name, (path, service, domain, run, seq) in sorted(greatest.items()):
        lines.append(f"call fid={name} domain={domain} run={run} seq={seq} "
                     f"path={path} service={service} window={window}")
    return lines, findings


def run_budget(expect):
    """The run budget's ticks, the expectation's BE_MVP:07 line's."""
    found = [int(match[1], 16) for match in (
        re.fullmatch(r"BE_MVP:07 BLOCKS_PUBLISHED .* "
                     r"budget_ticks=(0x[0-9a-f]+)", item["template"])
        for item in expect["control_lines"]) if match]
    require(len(found) == 1, "the expectation's run budget, not one line")
    return found[0]


def notice_paths(events, budget):
    """M18-3d (4.10): each notice's post-to-receipt, its NOTICE
    line's service= (hart 0's take of the receiver's NOTIFIED less its
    post of the notice), held to the run budget alone (BUDGET's ticks)
    and never to the window's margin, since a notice has no window: a
    finding for one above BUDGET; and a path line for each receiver's
    run, its greatest. A notice not delivered has no receipt and no
    path."""
    lines, findings, greatest = [], [], {}
    for kind, domain, _, match in events:
        if kind != "notice" or domain is not None or match[6] != "pending":
            continue
        receiver, run, service = int(match[1]), int(match[2]), int(
            match[8], 16)
        if service > budget:
            findings.append(f"path: the notice to VS domain {receiver}'s "
                            f"run {run} from VS domain {match[3]}'s run "
                            f"{match[4]}, {service} ticks, above the run "
                            f"budget ({budget} ticks)")
        if service > greatest.get((receiver, run), (-1,))[0]:
            greatest[(receiver, run)] = (service, match[3], match[4],
                                         match[5])
    for (receiver, run), (service, sender, sender_run, bits) in sorted(
            greatest.items()):
        lines.append(f"notice domain={receiver} run={run} from={sender} "
                     f"from_run={sender_run} bits={bits} service={service} "
                     f"budget={budget}")
    return lines, findings


def hold_findings(row, events):
    """ORDER_HOLD's crossing (4.4's row 10; a regression test of the
    dispatch's park): VS domain 1's reset call that returns does so after
    hart 0 has paused it and resumed it, both lines between its call and
    its return; or, in a row whose requests are VS domain 0's notify
    (M18-3d, t-pending-notify: 5.3's row 14), after hart 0's line of that
    notify to it, answered with success (the held NOTIFY, taken with the
    reset's answer in the wait's pass)."""
    notify = any(entry.get("fid") == "notify" for entry in row.get(
        "mgmt", []))
    want, words = (["notify"], "a notify") if notify else (
        ["PAUSED", "RESUMED"], "a pause and a resume")
    out, since = [], None
    for kind, domain, _, match in events:
        if kind == "reset" and domain == 1:
            since = []
        elif kind in ("PAUSED", "RESUMED") and domain is None and \
                since is not None and match[1] == "1":
            since.append(kind)
        elif kind == "mgmt" and domain is None and since is not None and \
                match[4] == "notify" and match[6] == "0" and \
                target_of(match)[0] == 1:
            since.append("notify")
        elif kind == "returned" and domain == 1 and since is not None:
            if since[:len(want)] != want:
                out.append(f"hold: VS domain 1's reset returned after "
                           f"{since or 'no transition'}, not {words}")
            since = None
    return out


def chain_witnesses(events):
    """restart's own runs, stages 1 and 2 (the chain's): VS domain 1
    beating before hart 0's first pause of it and after its first resume,
    before stage 2's go; and in stage 2, no line of it from its
    acknowledgement to its second resume, and its first line after that
    resume a beat, later than VS domain 0's call of the resume."""
    paused = [n for n, (kind, domain, _, match) in enumerate(events)
              if kind == "PAUSED" and domain is None and match[1] == "1"]
    resumed = [n for n, (kind, domain, _, match) in enumerate(events)
               if kind == "RESUMED" and domain is None and match[1] == "1"]
    mine = [(n, kind, match) for n, (kind, domain, _, match) in enumerate(
        events) if domain == 1]
    go = next((n for n, kind, match in mine if kind == "go" and
               match[1] == "2"), None)
    ack = next((n for n, kind, match in mine if kind == "ack" and
                match[1] == "2"), None)
    if len(paused) < 2 or len(resumed) < 2 or go is None or ack is None:
        return ["chain: stage 1's or stage 2's lines missing"]
    out, beats = [], [n for n, kind, _ in mine if kind == "beat"]
    if not any(n < paused[0] for n in beats) or not any(
            resumed[0] < n < go for n in beats):
        out.append("chain: stage 1, VS domain 1 not beating at its pause "
                   "and at its resume")
    if any(ack < n < resumed[1] for n, _, _ in mine):
        out.append("chain: stage 2, VS domain 1's line before its sleep's "
                   "end")
    first = next(((kind, match) for n, kind, match in mine
                  if n > resumed[1]), (None, None))
    calls = [match for n, (kind, domain, _, match) in enumerate(events)
             if kind == "call" and domain == 0 and match[2] == "2" and
             n < resumed[1]]
    if first[0] != "beat" or not calls or int(first[1][2]) <= int(
            calls[-1][3]):
        out.append("chain: stage 2, VS domain 1's first line after its "
                   "resume not a beat after the resume's call")
    return out


def chain_takes(row, events):
    """restart's own runs, stage 7 (M18-3d; 5.2, runs 5 and 6), where VS
    domain 1's script has a list 7 with steps: its run that reads stage 7
    takes once, one TAKE of 0x3, the two notifies of its pause in one
    take. Stages 7 to 11's other witnesses are the expectation's
    management lines, notice_findings(), bits_findings(), and
    chain_bits()."""
    parts = lists(row["steps"]["1"])
    if len(parts) < 7 or not parts[6]:
        return []
    seven = next((run for kind, domain, run, match in events
                  if kind == "stage" and domain == 1 and match[1] == "7"),
                 None)
    takes = [(kind, match) for kind, domain, run, match in events
             if domain == 1 and run == seven and (
                 kind == "take" or kind == "done" and match[2] == "5" and
                 match[3] == "0" and int(match[4], 16))]
    if seven is None or [(kind, int(match[5], 16)) for kind, match in
                         takes if kind == "take"] != [("take", 3)] or len(
                             takes) != 1:
        return [f"chain: stage 7, VS domain 1's takes "
                f"{[match[0][:40] for _, match in takes]}, not one TAKE of "
                f"0x3"]
    return []


def shown_end(row, console):
    """The end of ROW's that CONSOLE shows: the one whose class is
    its first BE_MVP:FAIL line's, else the row's first."""
    fail = next((line[len("BE_MVP:FAIL "):] for line in console.splitlines()
                 if line.startswith("BE_MVP:FAIL ")), None)
    return next((end for end in row["ends"] if end != "pass" and
                 end["fail"] == fail), row["ends"][0])


BIT63 = 1 << 63


def chain_bits(row, events):
    """restart's own runs, stages 7 to 11 (M18-3d; 5.2, runs 5 and 6),
    where VS domain 0's script takes (a C5): its first take (a DONE of fid
    5) returns bit 63, and its next line is its D's bits line of bit 63,
    which that take's own value meets; then each later bits line of bit 63
    of VS domain 0 (stages 9 and 11) comes after the notice of VS domain
    1's next run from 5 on, the restart that it waits for, and after a
    take of bit 63 (a TAKE, or a DONE of fid 5, with error 0) that follows
    that notice. A notice is read at its NOTICE line (to VS domain 0, from
    VS domain 1, bit 63, pending), which hart 0 prints as it takes the
    record that VS domain 0's hart posts when the notice reaches its word.
    That record and VS domain 0's lines are one ring's, printed in the
    order that the hart posted them, whatever hart 0 printed of VS domain
    1's ring between them; so, among VS domain 0's lines, a NOTICE line
    stands where its notice was received, and a take after it. The
    notices of runs 2 to 4 come before the first take, each once, and no
    other; between two D's of bit 63, the next run's notice alone, and
    exactly one take of bit 63, after that notice: the notices to a word
    are one bit in it, and a take clears the whole word (src/mvp-sbi.c),
    so that a second take, or one before the notice, has no notice to
    take. No take of bit 63 comes before the first take, or after the last
    D. Anything else is a finding: a D met by an earlier run's notice, a
    notice that the first take could not take, or a take of bit 63 that
    no notice gave.
    A DOMAIN_RESTARTED line is hart 0's own, printed as it reads VS domain
    1's ring: its place among VS domain 0's lines orders nothing."""
    if not any(step.startswith("C5") for step in row["steps"]["0"].split(
            ",")):
        return []
    mine = [(n, kind, match) for n, (kind, domain, _, match) in enumerate(
        events) if domain == 0]
    first = next((index for index, (_, kind, match) in enumerate(mine)
                  if kind == "done" and match[2] == "5"), None)
    if first is None:
        return ["chain: stage 7, VS domain 0's take missing"]
    out, (at, _, taken) = [], mine[first]
    after = mine[first + 1] if first + 1 < len(mine) else (None, None, None)
    if int(taken[4], 16) != BIT63 or int(taken[3]) != 0:
        out.append(f"chain: stage 7, VS domain 0's first take "
                   f"{taken[0][:60]!r}, not bit 63")
    if after[1] != "bits" or int(after[2][1], 16) != BIT63:
        out.append("chain: stage 7, VS domain 0's line after its first take "
                   "not its D of bit 63")
    later = [n for n, kind, match in mine[first + 2:]
             if kind == "bits" and int(match[1], 16) == BIT63]
    notices = [(n, int(match[4])) for n, (kind, domain, _, match) in
               enumerate(events) if kind == "notice" and domain is None and
               match[1] == "0" and match[3] == "1" and
               match[6] == "pending" and int(match[5], 16) & BIT63]
    early = [run for n, run in notices if n < at]
    if sorted(early) != [2, 3, 4]:
        out.append(f"chain: stage 7, VS domain 0's first take after the "
                   f"notices of runs {early}, not of runs 2 to 4")
    if len(later) != 2:
        out.append(f"chain: stages 9 and 11, VS domain 0's D of bit 63 "
                   f"{len(later)} times; 2 due")
    takes = [n for n, kind, match in mine
             if (kind == "take" and int(match[5], 16) & BIT63 and
                 match[4] == "0") or
             (kind == "done" and match[2] == "5" and match[3] == "0" and
              int(match[4], 16) & BIT63)]
    start = after[0] if after[1] == "bits" else at
    if any(n < at for n in takes):
        out.append("chain: stage 7, VS domain 0 took bit 63 before its first "
                   "take")
    for run, (since, met) in enumerate(zip([start] + later, later), 5):
        between = [(n, number) for n, number in notices if since < n < met]
        group = [n for n in takes if since < n < met]
        if [number for _, number in between] != [run]:
            out.append(f"chain: VS domain 0's D of bit 63 for run {run}'s "
                       f"notice, the notices of runs "
                       f"{[number for _, number in between]} since the D "
                       f"before it")
        elif len(group) != 1 or group[0] < between[0][0]:
            out.append(f"chain: VS domain 0's D of bit 63 for run {run}'s "
                       f"notice met after {len(group)} takes of bit 63 since "
                       f"the D before it, "
                       f"{sum(n < between[0][0] for n in group)} of them "
                       f"before the notice; exactly one due, after it")
    if any(n > ([start] + later)[-1] for n in takes):
        out.append("chain: VS domain 0 took bit 63 after its last D of it")
    return out


def have_findings(events):
    """restart's own runs: each D's bits line (guest/mvp-io.c, step D), for
    each VS domain and run, its have= the guest's word as the D met it:
    the bits of its run's takes so far (each TAKE line, and each DONE of
    FID 5, with error 0), less the bits that its earlier D's cleared, each
    D clearing its own want= after its line. A D after the line that
    stops the takes' lines (RS_TAKES) cannot be judged so, and is a
    finding too."""
    out, words, capped = [], {}, set()
    for kind, domain, run, match in events:
        if domain is None:
            continue
        key = (domain, run)
        if kind == "take" and int(match[4]) == 0:
            words[key] = words.get(key, 0) | int(match[5], 16)
        elif kind == "done" and match[2] == "5" and int(match[3]) == 0:
            words[key] = words.get(key, 0) | int(match[4], 16)
        elif kind == "capped":
            capped.add(key)
        elif kind == "bits":
            want, have = int(match[1], 16), int(match[2], 16)
            if key in capped:
                out.append(f"G{domain} run {run}: a D of 0x{want:x} after "
                           f"its takes' lines stopped, its have= not judged")
            elif have != words.get(key, 0):
                out.append(f"G{domain} run {run}: a D of 0x{want:x} with "
                           f"have=0x{have:x}, not its takes' "
                           f"0x{words.get(key, 0):x} less its earlier D's")
            words[key] = words.get(key, 0) & ~want
    return out


def notice_findings(row, expect, events, lines=None):
    """M18-3d (4.7): each DOMAIN_RESTARTED's
    notices, the row's declaration's where its restarted entry names them
    (LINES, declared()), else by 4.7's rule as the run shows it: each
    receiver of a binding from the restarted VS domain with a restart bit
    (the expectation's restart.bindings), but one whose own end (its
    DOMAIN_SHUTDOWN, or a DOMAIN_TERMINATED that no restart of it
    follows) came first; where the row declares its restarted entries,
    dropped= the declaration's (0x0 by default); and each declared notice
    received: its NOTICE line, of that sender and run, pending."""
    bindings = [(int(item["from"]), int(item["to"]),
                 int(item["restart"], 16))
                for item in expect.get("restart", {}).get("bindings", [])]
    entries = [entry for entry, _, _ in lines or []
               if "restarted" in entry]
    out, ended, index = [], set(), 0
    for n, (kind, domain, _, match) in enumerate(events):
        if domain is not None:
            continue
        if kind in ("SHUTDOWN", "TERMINATED"):
            ended.add(int(match[1]))
            continue
        if kind != "restarted":
            continue
        sender, run = int(match[1]), int(match[2])
        ended.discard(sender)
        entry = entries[index] if index < len(entries) else {}
        index += 1
        want = entry["notices"] if "notices" in entry else sorted({
            to for source, to, restart in bindings
            if source == sender and restart and to not in ended})
        got = [] if match[5] in (None, "none") else [
            int(name[1:]) for name in match[5].split(",")]
        where = f"notices: VS domain {sender}'s restart into run {run}"
        if got != want:
            out.append(f"{where} names {got}, {want} due")
        if lines is not None and int(match[4] or "0x0", 16) != int(
                entry.get("dropped", "0x0"), 16):
            out.append(f"{where} dropped={match[4]}, "
                       f"{entry.get('dropped', '0x0')} due")
        for receiver in entry.get("notices", []):
            notice = next((other for kind_, domain_, _, other in events[n:]
                           if kind_ == "notice" and domain_ is None and (
                               int(other[1]), int(other[3]),
                               int(other[4])) == (receiver, sender, run)),
                          None)
            if notice is None or notice[6] != "pending":
                out.append(f"{where}: its notice to VS domain {receiver} "
                           f"not received")
    return out


def target_of(match):
    """A MGMT line's or a guest CALL line's target, and for a MGMT line
    its target's run (None for none)."""
    found = re.search(r" target=([0-9]+)(?: target_run=([0-9]+|none))? ",
                      match[0])
    return int(found[1]), (int(found[2]) if found[2] not in (None, "none")
                           else None)


def bits_findings(row, events):
    """M18-3d (4.7, the accounting of bits), for each VS domain
    and run, in the console's order, in which a delivery's line, hart
    0's, comes before the line of any take of its bits: a delivery, a
    notify's MGMT line answered with success, a NOTICE line received
    (pending), and, in an image with RAISE_AT_POINT, bit 0 at each
    DOMAIN_RESTARTED, in its new run; a take, a TAKE line, or a DONE of
    FID 5 with error 0 (its value). Each take holds only bits delivered to
    its run before it, and of each bit no more takes up to it than
    deliveries before it; a DOMAIN_RESTARTED's dropped= the bits delivered
    to the earlier run and taken after their last delivery by no take;
    each TAKE has sip bit 1 (0x2) and error 0, comes after its run's first
    CALL of FID 5 (armed), its time later than that CALL's, and, for each
    bit that it holds delivered while its VS domain was paused (after hart
    0's DOMAIN_PAUSED of it, before its DOMAIN_RESUMED or its next run),
    later than the CALL of the first resume after that delivery (the last
    FID 2 CALL with that VS domain its target before the DOMAIN_RESUMED),
    until a take of the bit. By the console's order the accounting is
    exact only where a take's line is printed before the next delivery of
    its bits to that run: with a second delivery of a bit between a take
    and the take's line, and then the run's restart, the judge can both
    fail a right dropped= and pass a wrong one (no row delivers one bit
    twice to one run of a VS domain before its restart)."""
    count, last, took, armed = {}, {}, {}, {}
    runs, paused, waiting, after, resume = {0: 1, 1: 1}, set(), {}, {}, {}
    out = []

    def deliver(domain, run, bits, n):
        for bit in range(64):
            if bits >> bit & 1:
                count[domain, run, bit] = count.get((domain, run, bit), 0) + 1
                last[domain, run, bit] = n
        if domain in paused:
            waiting[domain, run] = waiting.get((domain, run), 0) | bits

    for n, (kind, domain, run, match) in enumerate(events):
        if domain is None:
            if kind == "PAUSED":
                paused.add(int(match[1]))
            elif kind == "RESUMED":
                held = int(match[1])
                paused.discard(held)
                bound = after.setdefault((held, runs[held]), {})
                for bit in range(64):
                    if waiting.get((held, runs[held]), 0) >> bit & 1:
                        bound.setdefault(bit, resume.get(held))
                waiting.pop((held, runs[held]), None)
            elif kind == "mgmt" and match[4] == "notify" and match[6] == "0":
                deliver(*target_of(match), int(match[5], 16), n)
            elif kind == "notice" and match[6] == "pending":
                deliver(int(match[1]), int(match[2]), int(match[5], 16), n)
            elif kind == "restarted":
                held, new = int(match[1]), int(match[2])
                due = sum(1 << bit for bit in range(64)
                          if (held, runs[held], bit) in last and took.get(
                              (held, runs[held], bit), -1) < last[
                                  held, runs[held], bit])
                if match[4] is not None and int(match[4], 16) != due:
                    out.append(f"bits: VS domain {held}'s restart into run "
                               f"{new} dropped={match[4]}, 0x{due:x} due")
                runs[held] = new
                paused.discard(held)
                if "RAISE_AT_POINT" in row["switches"]:
                    deliver(held, new, 1, n)
            continue
        key, where = (domain, run), f"bits: G{domain} run {run}'s "
        if kind == "call" and match[2] in ("2", "5"):
            if match[2] == "5":
                armed.setdefault(key, int(match[3]))
            else:
                resume[target_of(match)[0]] = int(match[3])
            continue
        if kind == "take":
            bits, time, where = int(match[5], 16), int(match[2]), \
                where + f"TAKE seq={match[1]}"
            if int(match[4]) != 0 or not int(match[3], 16) & 0x2:
                out.append(f"{where}: sip={match[3]} error={match[4]}")
            if key not in armed or time <= armed[key]:
                out.append(f"{where}: not after its run's first CALL of "
                           f"FID 5")
            bound = after.get(key, {})
            if any(bits >> bit & 1 and (called is None or time <= called)
                   for bit, called in bound.items()):
                out.append(f"{where}: not after the CALL of its resume")
            for bit in [bit for bit in bound if bits >> bit & 1]:
                del bound[bit]
            if int(match[4]) != 0:
                continue
        elif kind == "done" and match[2] == "5" and match[3] == "0":
            bits, where = int(match[4], 16), where + f"DONE n={match[1]}"
        else:
            continue
        over = 0
        for bit in range(64):
            if bits >> bit & 1:
                took[domain, run, bit] = n
                count[domain, run, bit] = count.get(
                    (domain, run, bit), 0) - 1
                if count[domain, run, bit] < 0:
                    over |= 1 << bit
        if over:
            out.append(f"{where}: 0x{over:x} beyond its deliveries")
    return out


def end_findings(row, console, expect=None):
    """A row that ends in a failure in a run of VS domain d's, r: its
    BE_MVP:FAIL line after r - 1 DOMAIN_RESTARTED lines of d, no more.
    M18-3f (5.3, row 16): a record that hart 0 refused, its BE_MVP:RUN line
    (run_line()) the monitor's line right before that FAIL line, the
    log's lines aside (log_line(): hart 0 prints its registers
    between)."""
    end = shown_end(row, console)
    if end == "pass" or "run" not in end:
        return []
    out, count = [], 0
    if "record" in end:
        monitor = [line for line in console.splitlines()
                   if line.startswith("BE_MVP:") and
                   not log_line(line)]
        at = next((index for index, line in enumerate(monitor)
                   if line.startswith("BE_MVP:FAIL ")), 0)
        want = run_line(expect, end)
        if not at or monitor[at - 1] != want:
            out.append(f"end: hart 0's line before its FAIL line is not "
                       f"{want!r}")
    for line in console.splitlines():
        match = MONITOR_LINES["restarted"].fullmatch(line)
        if match and int(match[1]) == end["domain"]:
            count += 1
        elif line.startswith("BE_MVP:FAIL "):
            return out + ([] if count == end["run"] - 1 else [
                f"end: the failure in VS domain {end['domain']}'s run "
                f"{count + 1}, not its run {end['run']}"])
    return out + ["end: no BE_MVP:FAIL line"]


# The other VS domain's lines after the silent one's restart, its
# wait for that VS domain's ack ended, then its result.
SILENT_OTHER = (re.compile(r"MVPINIT 22 RESTART stall n=[0-9]+ want=ack "
                           rf"value={HEX} count=[0-9]+ time=[0-9]+"),
                re.compile(r"MVPINIT 05 RESULT fail"))


def silent_findings(row, expect, console):
    """A row's run-timeout end: after the DOMAIN_RESTARTED that
    begins VS domain d's run r, no line of d's guest and no DENY or MGMT
    line of its hart; the console's one BE_MVP:FAIL line, run-timeout's;
    the other VS domain's lines after it a prefix of its stall waiting for
    the ack and its RESULT fail (none, the stall, or both, in that order:
    their timing is that guest's own), no more."""
    end = shown_end(row, console)
    if end == "pass" or end["fail"] != "run-timeout":
        return []
    lines, domain = console.splitlines(), end["domain"]
    begin = next((at for at, line in enumerate(lines) if (
        match := MONITOR_LINES["restarted"].fullmatch(line)) and (
            int(match[1]), int(match[2])) == (domain, end["run"])), None)
    if begin is None:
        return [f"silence: no DOMAIN_RESTARTED of VS domain {domain} into "
                f"its run {end['run']}"]
    mine, other = (expect["domains"][index] for index in (domain, 1 - domain))
    hart = mine["hart"]
    out = [f"silence: {line[:80]!r} after VS domain {domain}'s restart"
           for line in lines[begin + 1:] if line.startswith((
               mine["prefix"], f"BE_MVP:DENY hart={hart} ",
               f"BE_MVP:MGMT hart={hart} "))]
    fails = [line for line in lines if line.startswith("BE_MVP:FAIL ")]
    if fails != ["BE_MVP:FAIL run-timeout"]:
        out.append(f"silence: the BE_MVP:FAIL lines {fails[:3]!r}, not "
                   f"run-timeout's alone")
    said = [line[len(other["prefix"]):] for line in lines[begin + 1:]
            if line.startswith(other["prefix"])]
    if len(said) > len(SILENT_OTHER) or not all(
            form.fullmatch(text) for form, text in zip(SILENT_OTHER, said)):
        out.append(f"silence: VS domain {1 - domain}'s lines after the "
                   f"restart, {[text[:40] for text in said[:3]]!r}, not a "
                   f"prefix of its stall for the ack and its RESULT fail")
    return out


def order_findings(items, events, notes=None):
    """hart 0's management lines in order (4.4; appendix B): each request's
    line as ITEMS (items_of()) have it, a pause, a resume, or a terminate
    that succeeds right after its target's transition line by its
    requester, and each DOMAIN_RESTARTED of its target by its requester;
    no such line more or fewer. M18-3f (5.3, row 16): with NOTES (a row
    that names hook-mgmt, hart 0 hooked), a request's line whose bits are
    the hook's (bits_lie()) is admitted, and noted in NOTES."""
    want = []
    for kind, who, item in items:
        if kind == "restarted":
            want.append(("restarted", who, item))
            continue
        if item["result"] == 0 and item["fid_name"] in TRANSITION:
            want.append((TRANSITION[item["fid_name"]], item["target"], who))
        want.append(("mgmt", who, item))
    got = [(kind, match) for kind, domain, _, match in events
           if domain is None and kind in ORDERED]
    for index, ((kind, match), wanted) in enumerate(zip(got, want), 1):
        if kind == "mgmt" == wanted[0] and notes is not None and bits_lie(
                wanted[2], match[0]):
            notes.append(f"admitted hook-mgmt: hart 0's request line "
                         f"{index}, its bits " + re.search(
                             r" bits=(0x[0-9a-f]+) ", match[0]).group(1) +
                         f", where the request's are "
                         f"{wanted[2]['bits']:#x}")
            continue
        if kind != wanted[0] or (
                kind == "mgmt" and not re.fullmatch(
                    wanted[2]["line"]["regex"], match[0])) or (
                kind != "mgmt" and (int(match[1]), int(match[
                    3 if kind == "restarted" else 2])) != wanted[1:]):
            due = wanted[2]["line"]["template"] if wanted[0] == "mgmt" \
                else f"{wanted[0]} of VS domain {wanted[1]} by {wanted[2]}"
            return [f"order: hart 0's line {index} of requests, "
                    f"{match[0][:80]!r}, where {due[:80]!r} is due"]
    if len(got) != len(want):
        return [f"order: hart 0's lines of requests, {len(got)}; due, "
                f"{len(want)}"]
    return []


def bound_saves(facts, saves):
    """SAVES, {name: its bytes}, exactly the saves that the row's
    witnesses read (Facts.saves()), each of its declared size, before any
    witness reads one: a witness reads its save whole (5.3, row 1: the
    whole window, every other word zero), and a save that is short, or
    empty, would leave words unread; else Refused, by name."""
    want = facts.saves()
    for name in saves:
        require(name in want, f"save {name}: not one that the row's "
                f"witnesses read")
    for name, (_, size) in want.items():
        require(name in saves, f"no save {name}")
        require(len(saves[name]) == size, f"save {name}: "
                f"{len(saves[name])} bytes, not its declared {size}")


def record_saves(facts, record, path):
    """The oracle's saves in RECORD, the record at PATH, each bound to the
    row's declaration (Facts.saves()) before any witness reads it: named
    once, by a name that the row's witnesses read; at its declared
    address, in the oracle's form (qemu_oracle.py's hex64()), and of its
    declared size; its file the one that the oracle writes for it beside
    PATH (save_path()), of that size and the record's digest. Returns
    {name: its bytes}, else Refused, by name; judge() holds the names and
    sizes again (bound_saves()), and so refuses a save missing."""
    want = facts.saves()
    items = record.get("saves", [])
    require(isinstance(items, list), "the record's saves are not a list")
    saves = {}
    for item in items:
        name = item.get("name") if isinstance(item, dict) else None
        require(isinstance(name, str), f"a save without a name: {item}")
        require(name in want, f"save {name}: not one that the row's "
                f"witnesses read")
        require(name not in saves, f"save {name}: twice")
        address, size = want[name]
        require(item.get("address") == f"0x{address:016x}",
                f"save {name}: at {item.get('address')}, not its declared "
                f"0x{address:016x}")
        require(type(item.get("bytes")) is int and item["bytes"] == size,
                f"save {name}: {item.get('bytes')} bytes recorded, not its "
                f"declared {size}")
        require(item.get("file") == f"{path.name}.{name}.bin",
                f"save {name}: its file {item.get('file')}, not the "
                f"oracle's {path.name}.{name}.bin")
        data = (path.parent / item["file"]).read_bytes()
        require(hashlib.sha256(data).hexdigest() == item.get("sha256") and
                len(data) == item["bytes"], f"save {name} is not its "
                f"record's")
        saves[name] = data
    return saves


def judge(facts, record, saves, console):
    """The findings against one run; first, its saves bound to the row's
    (bound_saves())."""
    bound_saves(facts, saves)
    out = script_findings(facts.expect, console, facts.row, facts.notes)
    events = events_of(facts.expect, console)
    row = facts.row or own_row(facts.expect)
    lines = declared(row) if "mgmt" in row else None
    # M18-3f (5.3, row 16): a row that names hook-mgmt, hart 0 hooked,
    # admits its request's line with the hook's bits, and has one.
    admit = "hook-mgmt" in row.get("capture", []) and hooked_hart(row) == 0
    out += order_findings(items_of(facts.expect, lines), events,
                          facts.notes if admit else None)
    if admit and not any(note.startswith("admitted hook-mgmt")
                         for note in facts.notes):
        out.append("the row's capture finding hook-mgmt is not in the run")
    out += account_findings(row, facts.expect, events)
    out += notice_findings(row, facts.expect, events, lines)
    out += bits_findings(row, events)
    if "ORDER_HOLD" in row["switches"]:
        out += hold_findings(row, events)
    if facts.row is None:
        return out + chain_findings(facts.expect) + \
            chain_witnesses(events) + chain_takes(row, events) + \
            chain_bits(row, events) + have_findings(events)
    out += end_findings(facts.row, console, facts.expect)
    out += silent_findings(facts.row, facts.expect, console)
    oracle = facts.row.get("oracle", {})
    require(record.get("result", {}).get("verdict") == "PASS",
            "the oracle's record did not pass")
    if "window" in oracle:
        out += window_findings(facts, oracle["window"], saves["window"])
    for name in ("request", "response"):
        if name in oracle:
            out += page_findings(facts, name, oracle[name], saves[name])
    if "dump" in oracle:
        start = oracle["dump"] == "start"
        out += dump_findings(facts, oracle["dump"], saves["dump"],
                             first_entry(facts, console) if start else None)
        if start:
            out += read_findings(facts, record, saves["dump"])
            out += copy_findings(facts, saves["copy"])
    if "vsatp" in oracle:
        values = [item["value"] for item in record.get("csrs", ())
                  if item["name"] == "h2-vsatp"]
        if values != ["0x0000000000000000"]:
            out.append(f"vsatp: {values}, not zero")
    if "state" in oracle:
        out += state_findings(facts, record)
    return out


def facts_of(args):
    expect = read_json(args.expect)
    row = None
    if args.row:
        rows = load_tests(args.tests, args.restart)
        require(args.row in rows, f"tests.json has no {args.row}")
        row = rows[args.row]
    kernel = tree = None
    oracle = row.get("oracle", {}) if row is not None else {}
    if "window" in oracle or oracle.get("dump") == "start":
        kernel = pathlib.Path(args.kernel).read_bytes()
        tree = pathlib.Path(args.dtb1).read_bytes()
    return Facts(expect, defines(args.layout), defines(args.restart), row,
                 kernel, tree)


def run_words(args):
    """`words`: the oracle's v3 file of the run's further reads."""
    try:
        facts = facts_of(args)
        with open(args.out, "x", encoding="utf-8", newline="\n") as handle:
            handle.write(json.dumps(facts.words(), indent=1) + "\n")
    except (Refused, KeyError, TypeError, ValueError, OSError) as error:
        print(f"BE_MVP_RESTART: FAIL {type(error).__name__}: {error}",
              file=sys.stderr)
        return 1
    return 0


def run_judge(args):
    """`judge`: the run's record in --out, its last line the verdict; before
    its findings, M18-3f's witness lines and each finding that the row
    admits. With no --oracle (and so no --row), restart's own run judged
    on its capture alone, as a board's run is, which has no witness outside
    the machine. Of an own run's oracle record the judge reads only that
    it is one and holds no save (restart's own runs name no witness), so
    the findings are the capture's, as with the record; the verdict's line
    then ends `witness=capture margin=<N>`, N the paths above half their
    window among the findings (the MARGIN rule's), or none. Its inputs
    read first: one that cannot be read, or an expectation of a test row
    (restart_test) on the capture alone, is no run's fault, and the judge
    writes no record, gives its reason on stderr, and returns 2."""
    notes = []
    capture = args.oracle is None
    try:
        # An expectation of a test row (restart_test) without its row, as
        # on the capture alone, is refused here: Facts holds the mark to
        # the row.
        facts = facts_of(args)
        if args.elf:
            facts.vector = trap_vector(args.elf)
        console = pathlib.Path(args.console).read_text(encoding="utf-8",
                                                       errors="replace")
        window = facts.layout["FAIL_ACK_TICKS"]
    except (Refused, KeyError, IndexError, TypeError, ValueError,
            AttributeError, OSError, struct.error) as error:
        print(f"BE_MVP_RESTART_JUDGE: not judged, an input not read: "
              f"{type(error).__name__}: {error}", file=sys.stderr)
        return 2
    try:
        require(not capture or facts.row is None,
                "a row's run judged without its oracle's record")
        record = {} if capture else read_json(args.oracle)
        saves = {} if capture else record_saves(
            facts, record, pathlib.Path(args.oracle))
        findings = judge(facts, record, saves, console)
        paths, over = restart_paths(console, window)
        events = events_of(facts.expect, console)
        calls, late = call_paths(facts.row or own_row(facts.expect),
                                 events, window)
        notices, slow = notice_paths(events, run_budget(facts.expect))
        paths += calls + notices
        findings += over + late + slow
        notes = (witness_lines(facts.row) if facts.row else []) + \
            facts.notes
    except (Refused, KeyError, IndexError, TypeError, ValueError,
            AttributeError, OSError, struct.error) as error:
        paths, findings = [], [f"{type(error).__name__}: {error}"]
    lines = paths + notes + [f"finding {text}" for text in findings]
    word = verdict_of(findings)
    tail = ""
    if capture:
        margin = sum(1 for text in findings if MARGIN.fullmatch(text))
        tail = f" witness=capture margin={margin or 'none'}"
    lines.append(f"BE_MVP_RESTART: {word} findings={len(findings)}{tail}")
    pathlib.Path(args.out).write_text("\n".join(lines) + "\n",
                                      encoding="utf-8")
    return 0 if word == "PASS" else 1


# M18-3f (5.5): the counts of the claim's clause, from the check's own runs:
# restart's own runs of the ordinary suite (tests/run-qemu.sh's
# restart-MACHINE) and its rows' (restart-test/gcc/NAME, and NAME-smepmp,
# NAME-rva23, NAME-plic on a row's further machines), each run's attempt
# that passed. COUNTS_RULE is the record's reading of 5.5's "with honest
# HS code"; each run that it leaves out is an apart line.
COUNTS_SCHEMA = "be-mvp-restart-counts-v1"
COUNTS_RULE = (
    "rule 5.5's \"with honest HS code\", read: no row of case 16 (the "
    "hostile-monitor images), no boundary-off copy (an attempt whose "
    "boundary is off), and no test switch but STOP (the cut point's, which "
    "changes nothing before the completion point); each run left out is an "
    "apart line, with its reasons and its switches")
COUNTS_END = re.compile(r"BE_MVP_RESTART_COUNTS: n=\d+ m=\d+ p=\d+ k=\d+ "
                        r"j=\d+ taken=\d+ apart=\d+")
RUN_SUFFIX = {"k3-like": "", "k3-like-smepmp": "-smepmp", "rva23": "-rva23",
              "plic": "-plic"}
# Hart 0's audit line whole (MONITOR_LINES' leaves out the target), the
# stop's DETAIL line at the cut point, and a guest's first line of its
# init and its fill lines (guest/mvp-io.c).
COUNTED_MGMT = re.compile(
    rf"BE_MVP:MGMT hart=\d+ domain=(\d+) run=(\d+) seq=(\d+) "
    rf"fid=([a-z]+)(?: type=[a-z]+)? target=(\d+) target_run=(\d+|none)"
    rf"(?: bits=({HEX}))? result=(0|-\d+) target_state=(?:[a-z]+|-) "
    rf"ticks={HEX} service={HEX}")
STOPPED_AT = re.compile(r"BE_MVP:DETAIL domain=(\d+) hart=\d+ register=stop "
                        r".*")
ENTRY = re.compile(r"MVPINIT 01 START guest=\d+ pid=1")
FILLED = re.compile(r"MVPINIT 22 RESTART fill (memory|page=0x[0-9a-f]+) "
                    r"words=(\d+) .*")
DENIED = -4
# A counted attempt's judge's record ends in PASSED, as run_judge() writes
# its last line with no finding; a digest compared is a SHA-256 as hashlib
# writes it. An attempt's boundary record, as tools/evidence.py's
# boundary_row() reads tests/check-boundary.py's: a boundary-off run's
# NOT-APPLICABLE record, or a boundary-on run's last line, in its PMP mode.
# restart's own runs on OWN_OFF's machines boot its off copy (tests/
# run-qemu.sh's te-poc machines), the others its image, the boundary on;
# a row's runs are off where its name ends -off (mvp/Makefile's
# restart_row_off).
PASSED = "BE_MVP_RESTART: PASS findings=0"
DIGEST = re.compile(r"[0-9a-f]{64}")
OFF_RECORD = "BE_MVP_BOUNDARY: NOT-APPLICABLE boundary=off\n"
ON_RECORD = re.compile(r"BE_MVP_BOUNDARY: (?:PASS|FAIL) image=\S+ pair=\S+ "
                       r"pmp_mode=(plain|smepmp) control_hart=(?:boot|"
                       r"confined) .*")
OWN_OFF = ("plic", "rva23")


def counted_units(console, prefixes, stopped):
    """5.5's units in one attempt's CONSOLE, its lines numbered as `sed -n`
    numbers them, each VS domain's lines told by its PREFIXES and its run
    counted by hart 0's DOMAIN_RESTARTED lines (restart's drain, as
    events_of()): (units, findings), each unit (word, VS domain, run,
    fields). p: a restart whose new run's guest printed its init's first
    line; none: one whose new run printed none before the boot's end. k: a
    request refused SBI_ERR_DENIED (4.4's check 3: no grant, no binding, a
    bit that the binding does not name, or the caller itself), its audit
    line paired, in its requester's run, with that guest's DONE line of
    the same FID and answer. j: a notification made pending, the audit
    line of a notify that succeeded or a notice's receipt; taken where its
    receiver's run's FID 5 (a TAKE, or a DONE of FID 5) returned each of
    its bits after its line, in console order (bits_findings()' note
    holds here too). Where STOPPED (a row whose one switch is STOP):
    n, the stop at its restart's completion point (its DETAIL line), and
    m, the words of the restarting VS domain's fill lines in its earlier
    run; and no p or none, since 5.5 counts no restart of a stopped
    boot's among them."""
    run, units, findings, stops, fills = {}, [], [], [], []
    waiting, refused, answers, pending = {}, {}, {}, {}

    def took(key, bits, number):
        for unit in pending.get(key, []):
            unit["left"] &= ~bits
            if not unit["left"] and unit["taken"] == "-":
                unit["taken"] = str(number)
    for number, raw in enumerate(console.split("\n"), 1):
        line = raw.rstrip("\r")
        restarted = MONITOR_LINES["restarted"].fullmatch(line)
        mgmt = COUNTED_MGMT.fullmatch(line)
        notice = MONITOR_LINES["notice"].fullmatch(line)
        stop = STOPPED_AT.fullmatch(line)
        if restarted:
            domain = int(restarted[1])
            if domain in waiting:
                units.append(("none", domain, *waiting[domain]))
            run[domain] = int(restarted[2])
            waiting[domain] = (run[domain], f"restarted={number}")
        elif mgmt and int(mgmt[8]) == DENIED:
            refused.setdefault((int(mgmt[1]), int(mgmt[2])), []).append(
                (mgmt[3], mgmt[4], mgmt[5], number))
        elif mgmt and mgmt[4] == "notify" and mgmt[8] == "0":
            unit = {"from": mgmt[1], "run": mgmt[2], "to": mgmt[5],
                    "at": mgmt[6], "bits": int(mgmt[7], 16), "how":
                    "notify", "audit": number, "taken": "-"}
            unit["left"] = unit["bits"]
            pending.setdefault((int(mgmt[5]), int(mgmt[6])), []).append(unit)
        elif notice and notice[6] == "pending":
            unit = {"from": notice[3], "run": notice[4], "to": notice[1],
                    "at": notice[2], "bits": int(notice[5], 16), "how":
                    "notice", "audit": number, "taken": "-"}
            unit["left"] = unit["bits"]
            pending.setdefault((int(notice[1]), int(notice[2])), []).append(
                unit)
        elif stop:
            stops.append(int(stop[1]))
        for domain, prefix in enumerate(prefixes):
            if not line.startswith(prefix):
                continue
            text, now = line[len(prefix):], run.get(domain, 1)
            done = GUEST_LINES["done"].fullmatch(text)
            take = GUEST_LINES["take"].fullmatch(text)
            filled = FILLED.fullmatch(text)
            if ENTRY.fullmatch(text) and domain in waiting:
                new, restarted_at = waiting.pop(domain)
                units.append(("p", domain, new,
                              f"{restarted_at} entry={number}"))
            elif filled:
                fills.append((domain, now, filled[1].replace("=", ":"),
                              int(filled[2]), number))
            elif done and int(done[3]) == DENIED:
                answers.setdefault((domain, now), []).append(
                    (int(done[2]), number))
            elif done and done[2] == "5" and done[3] == "0":
                took((domain, now), int(done[4], 16), number)
            elif take and take[4] == "0":
                took((domain, now), int(take[5], 16), number)
    units += [("none", domain, new, at) for domain, (new, at) in
              waiting.items()]
    for key in sorted(set(refused) | set(answers)):
        audits, accounts = refused.get(key, []), answers.get(key, [])
        for (seq, fid, target, audit), (number, account) in zip(audits,
                                                                accounts):
            if FUNCTIONS.get(fid) != number:
                findings.append(f"k: VS domain {key[0]}'s run {key[1]}: "
                                f"the audit line {audit} ({fid}) and its "
                                f"account {account} (FID {number}) differ")
            units.append(("k", key[0], key[1], f"seq={seq} fid={fid} "
                          f"target={target} audit={audit} "
                          f"account={account}"))
        if len(audits) != len(accounts):
            findings.append(f"k: VS domain {key[0]}'s run {key[1]} has "
                            f"{len(audits)} refused audit lines and "
                            f"{len(accounts)} DENIED accounts")
    units += [("j", int(unit["from"]), int(unit["run"]),
               f"to={unit['to']} target_run={unit['at']} bits=0x"
               f"{unit['bits']:x} how={unit['how']} audit={unit['audit']} "
               f"taken={unit['taken']}") for unit in sorted((
                   unit for key in pending for unit in pending[key]),
                   key=lambda unit: unit["audit"])]
    if not stopped:
        return units, findings + ["a stop's DETAIL line in a row "
                                  "without STOP"] * bool(stops)
    if len(stops) != 1:
        return units, findings + [f"{len(stops)} stops' DETAIL lines"]
    domain = stops[0]
    earlier = run.get(domain, 1)
    words = [(where, count, number) for owner, at, where, count, number
             in fills if (owner, at) == (domain, earlier)]
    return [unit for unit in units if unit[0] not in ("p", "none")] + [
        ("n", domain, earlier + 1, "")] + [
            ("m", domain, earlier, f"words={count} where={where} "
             f"line={number}") for where, count, number in words], \
        findings + ["m: no fill line of the earlier run"] * (not words)


def boundary_of(suite, stem, entry, declared):
    """SUITE's attempt STEM's boundary, on or off, where its attempts.tsv
    row ENTRY (boundary and pmp_mode), its boundary record there
    (STEM.boundary.txt, by OFF_RECORD and ON_RECORD), and its run's
    DECLARED boundary agree; else None."""
    try:
        data = (suite / f"{stem}.boundary.txt").read_bytes()
        last = (data.decode("utf-8").splitlines() or [""])[-1]
    except (OSError, ValueError):
        return None
    match, mode = ON_RECORD.fullmatch(last), entry.get("boundary")
    agree = (data == OFF_RECORD.encode() and entry.get("pmp_mode") == "-") \
        if mode == "off" else bool(match) and match[1] == entry.get(
            "pmp_mode")
    return mode if agree and mode == declared else None


def counts_record(rows, runs, own, references, prefixes, bind=True):
    """5.5's counts (the claim's clause's [n], [m], [p], [k], and [j])
    from restart's own runs in the suite OWN and its rows' in RUNS (each
    BUILD/qemu/NAME of tests/run-qemu.sh's), each run's attempt that
    passed, its judge's record too: (the record's lines after its head,
    the findings that refuse it). Each run's attempt, the last that its
    suite's summary.txt names, has a boundary on which its attempts.tsv
    row, its boundary record, and the run's declared boundary (its row's,
    or OWN_OFF's) agree (boundary_of()). Each run that COUNTS_RULE leaves
    out is an apart line, its reasons case-16, switch, or boundary-off
    (that boundary); every other run's attempt passed there, in its
    attempts.tsv row, and in its judge's record (its last line PASSED),
    and its console is that row's capture (capture_sha256). Each unit line
    names its attempt by its stem and its judge's record's SHA-256
    (counted_units() for each word); an n line names, where BIND, the
    attempt's image as it now is (attempts.tsv's elf and its SHA-256 now,
    a digest), and the log reference in REFERENCES
    (BUILD/restart-tests/references/gcc) that the build made of that image
    and that judged the attempt, with the restarting VS domain's as-placed
    ranges (mvp/docs/log-profile.md); m sums words. p and none come from
    restart's own runs alone: 5.5's [p] counts the restarts of 5.2's runs
    3, 4, and 6, which are those runs' stages."""
    apart, units, wrong, tables = [], [], [], {}

    def attempt(suite, chain, name, number):
        if suite not in tables:
            try:
                head, *body = (suite / "attempts.tsv").read_text(
                    encoding="utf-8").splitlines()
                tables[suite] = [dict(zip(head.split("\t"), item.split(
                    "\t"))) for item in body]
            except (OSError, ValueError):
                tables[suite] = []
        found = [item for item in tables[suite] if (
            item.get("toolchain"), item.get("run"), item.get("attempt")) ==
            (chain, name, number)]
        return found[0] if len(found) == 1 else {}
    mine, theirs = io_call("suite_runs", own), io_call("suite_runs", runs)
    declared = {("gcc", name + RUN_SUFFIX[machine]): row for name, row in
                rows.items() for machine in row["machines"]}
    wrong += [f"{chain}/{name} is not a row's run" for chain, name in theirs
              if (chain, name) not in declared]
    plan = [(own, mine, key, None) for key in sorted(mine)
            if key[1].startswith("restart-")] + [
                (runs, theirs, key, row) for key, row in declared.items()]
    for suite, table, (chain, name), row in plan:
        switches = row["switches"] if row else []
        verdict, number = table.get((chain, name), ("absent", "0"))
        entry, stem = attempt(suite, chain, name, number), \
            f"{chain}-{name}.{number}"
        if row:
            side = "off" if row["name"].endswith("-off") else "on"
        else:
            side = "off" if name[len("restart-"):] in OWN_OFF else "on"
        mode = boundary_of(suite, stem, entry, side)
        if mode is None:
            wrong.append(f"{chain}/{name} {verdict}: no attempt whose "
                         f"attempts.tsv row, boundary record, and declared "
                         f"boundary ({side}) agree")
            continue
        why = ["case-16"] * ("attackers" in (row or {}).get("cases", [])) + [
            "switch"] * bool(set(switches) - {"STOP"}) + [
                "boundary-off"] * (mode == "off")
        if why:
            apart.append(f"apart {chain}/{name} reason={','.join(why)} "
                          f"switches={','.join(switches) or '-'}")
            continue
        try:
            record = (suite / f"{stem}.restart.txt").read_bytes()
            capture = (suite / f"{stem}.console.log").read_bytes()
        except OSError:
            record, capture = b"", b""
        if verdict != "PASS" or entry.get("verdict") != "PASS" or not \
                record.endswith(b"\n") or record.splitlines()[-1] != \
                PASSED.encode():
            wrong.append(f"{chain}/{name} {verdict}: no attempt that passed, "
                         f"its judge's record too")
            continue
        if hashlib.sha256(capture).hexdigest() != entry.get("capture_sha256"):
            wrong.append(f"{stem}: its console is not its attempt's capture "
                         f"(attempts.tsv's capture_sha256)")
            continue
        console = capture.decode("utf-8", "replace").replace(
            "\r\n", "\n").replace("\r", "\n")
        elf = entry.get("elf", "")
        try:
            now = hashlib.sha256((suite.parent.parent / elf).read_bytes(
                )).hexdigest() if elf else "missing"
        except OSError:
            now = "missing"
        if bind and not (DIGEST.fullmatch(now) and entry.get("elf_sha256") ==
                         now):
            wrong.append(f"{stem} ran {elf or 'no image'} "
                         f"{entry.get('elf_sha256')}, not its image as it "
                         f"now is ({now}): run it again")
            continue
        found, findings = counted_units(console, prefixes,
                                        switches == ["STOP"])
        wrong += [f"{stem}: {text}" for text in findings]
        if row is not None:
            found = [unit for unit in found if unit[0] not in ("p", "none")]
        sha = hashlib.sha256(record).hexdigest()
        for word, domain, at, fields in found:
            if word == "n":
                fields = n_fields(row, references, domain,
                                  suite.parent.parent / elf, now, bind, wrong,
                                  suite / f"{stem}.result.json")
            units.append(f"{word} {stem} {sha} domain={domain} run={at} "
                         f"{fields}".rstrip())
    tally = lambda word: sum(line.startswith(word + " ") for line in units)
    words = sum(int(line.split(" words=")[1].split()[0]) for line in units
                if line.startswith("m "))
    taken = sum(line.startswith("j ") and not line.endswith(" taken=-")
                for line in units)
    return apart + units + [
        f"BE_MVP_RESTART_COUNTS: n={tally('n')} m={words} p={tally('p')} "
        f"k={tally('k')} j={tally('j')} taken={taken} apart={len(apart)}"], \
        wrong


def n_fields(row, references, domain, elf, elf_sha256, bind, wrong, result):
    """An n line's fields: the attempt's image (its boot ELF's SHA-256),
    and its log reference's SHA-256 with VS DOMAIN's as-placed ranges
    (each object, base, length, and digest). The reference is the one
    that judged the attempt (the log reference's SHA-256 in RESULT, its
    capture check's record); where BIND, it was made of that image's build
    (its monitor's ELF and its boot image, beside the boot ELF, as they
    now are: mvp/Makefile's reference rule for a row). The row's window
    witness must be the placed one (5.3, row 1: the Image and the tree,
    every other word zero, no canary left)."""
    path = references / f"{row['name']}.json"
    try:
        data = path.read_bytes()
        reference = json.loads(data)
        ranges = [item for item in reference["ranges"]
                  if item["domain"] == domain]
    except (OSError, ValueError, KeyError, TypeError) as error:
        wrong.append(f"{path}: no log reference ({error})")
        return ""
    try:
        judged = json.loads(result.read_bytes())["log"]["reference"]
    except (OSError, ValueError, KeyError, TypeError):
        judged = None
    if judged != hashlib.sha256(data).hexdigest():
        wrong.append(f"{path}: not the log reference that judged its "
                     f"attempt ({result.name}: {judged})")
    if row.get("oracle", {}).get("window") != "placed":
        wrong.append(f"{row['name']}: a stopped row whose window witness is "
                     f"not the placed one")
    try:
        made = [hashlib.sha256((elf.parent / name).read_bytes()).hexdigest()
                for name in ("be-mvp.elf", "be-mvp-boot.img")]
    except OSError:
        made = []
    if bind and [reference.get("elf_sha256"), reference.get(
            "boot_image_sha256")] != made:
        wrong.append(f"{path}: made of another image")
    if sorted(item["object"] for item in ranges) != ["device-tree",
                                                      "kernel-image"]:
        wrong.append(f"{path}: VS domain {domain}'s ranges are not its "
                     f"Image and its tree")
    return f"elf_sha256={elf_sha256} reference_sha256=" \
        f"{hashlib.sha256(data).hexdigest()} " + " ".join(
            f"{item['object']}={item['base']}:{item['length']}:"
            f"{item['digest']}" for item in sorted(
                ranges, key=lambda item: item["object"], reverse=True))


def run_counts(args):
    """`counts`: 5.5's record (counts_record()) in --out, a file that is
    not there: its head the schema, the SHA-256 of the declaration, the
    list of cases, and restart's expectation, then COUNTS_RULE; where a
    finding refuses it, nothing written, one FAIL line on stderr, and
    status 1."""
    try:
        expect = read_json(args.expect)
        lines, wrong = counts_record(
            load_tests(args.tests, args.restart), pathlib.Path(args.runs),
            pathlib.Path(args.own), pathlib.Path(args.references),
            [item["prefix"] for item in expect["domains"]])
        if wrong:
            raise Refused(f"{wrong[0]} ({len(wrong)} findings)")
        head = [f"schema={COUNTS_SCHEMA}"] + [
            f"{name}_sha256="
            f"{hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()}"
            for name, path in (("tests", args.tests), ("cases", CASES),
                               ("expect", args.expect))] + [COUNTS_RULE]
        with open(args.out, "x", encoding="utf-8", newline="\n") as handle:
            handle.write("\n".join(head + lines) + "\n")
    except (Refused, KeyError, TypeError, ValueError, OSError) as error:
        print(f"BE_MVP_RESTART_COUNTS: FAIL {type(error).__name__}: {error}",
              file=sys.stderr)
        return 1
    return 0


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--scratch")
    commands = parser.add_subparsers(dest="command")
    rows = commands.add_parser("rows")
    for key in ("--tests", "--restart"):
        rows.add_argument(key, required=True)
    tree = commands.add_parser("dtb")
    for key in ("--tests", "--restart", "--row", "--pinned", "--dtc",
                "--out"):
        tree.add_argument(key, required=True)
    tree.add_argument("--domain", type=int, choices=(0, 1), required=True)
    for name, keys in (("header", ("--scenario-header", "--config",
                                   "--report")), ("expect", ("--expect",))):
        command = commands.add_parser(name)
        for key in ("--tests", "--restart", "--row") + keys + (
                "--kernel", "--pinned0", "--pinned1", "--dtb0", "--dtb1",
                "--out"):
            command.add_argument(key, required=True)
    for name in ("words", "judge"):
        command = commands.add_parser(name)
        for key in ("--expect", "--out") + (
                ("--console",) if name == "judge" else (
                    "--layout", "--restart")):
            command.add_argument(key, required=True)
        for key in ("--tests", "--row", "--kernel", "--dtb1", "--elf"):
            command.add_argument(key)
    # The judge's headers, the tree's own unless given; its oracle's
    # record, a row's run's alone (run_judge(): without it, restart's own
    # run on its capture alone).
    judged = commands.choices["judge"]
    judged.add_argument("--layout", default=str(LAYOUT_H))
    judged.add_argument("--restart", default=str(RESTART_H))
    judged.add_argument("--oracle")
    counts = commands.add_parser("counts")
    for key in ("--tests", "--restart", "--expect", "--runs", "--own",
                "--references", "--out"):
        counts.add_argument(key, required=True)
    args = parser.parse_args(argv)
    if args.self_test:
        if not args.scratch:
            parser.error("--self-test needs --scratch")
        return self_test(pathlib.Path(args.scratch))
    if args.command in ("words", "judge") and args.row and not args.tests:
        parser.error("--row needs --tests")
    if args.command == "judge" and args.row and not args.oracle:
        parser.error("--row needs --oracle")
    if args.command == "words":
        return run_words(args)
    if args.command == "judge":
        return run_judge(args)
    if args.command == "counts":
        return run_counts(args)
    if args.command in ("rows", "dtb", "header", "expect"):
        return run_build(args)
    parser.error("a command, or --self-test")
    return 2


TESTS = HERE.parent / "scenarios" / "restart" / "tests.json"
RESTART_H = HERE.parent / "src" / "mvp-restart.h"
LAYOUT_H = HERE.parent / "src" / "mvp-layout.h"
IMAGE_BYTES = bytes(range(1, 0x81))
TREE_BYTES = bytes(range(0x81, 0xc1))
FIXTURE_READY = ("BE_MVP:09 HART_READY hart=2 domain=1 hgatp=0x8000200000102030 "
                 "hstatus_controls=0x180 hedeleg=<h> hideleg=0x40 "
                 "hcounteren=0x2 sie=0x22 henvcfg=0x8000000000000000 "
                 "vstimecmp=0xffffffffffffffff")
FIXTURE_BLOCKS = ("BE_MVP:07 BLOCKS_PUBLISHED region=0x102040000 "
                  "bytes=0x28000 generation=1 budget_ticks=")
FIXTURE_VECTOR = 0x1020084d4


def fixture_base():
    """A small expectation of restart's form, the fields that a row's
    expectation and the judge read: each VS domain's window of 64 KiB,
    its Image (0x80 bytes) at 0x1000 and its tree (0x40 bytes) at 0x8000,
    the two pages, VS domain 1's first own reboot, each shutdown line, the
    run budget, VS domain 1's hart's READY line, and its copy of 4 KiB."""
    domains, lines, control, ranges = [], {}, {}, []
    for n, steps in enumerate(("S1,A1,I1,S2,A2,E", "N1,R/E")):
        args = f"console=hvc0 -- be.role=r{n} be.steps={steps}"
        hpa = 0x110000000 + 0x4000000 * n
        domains.append({"hpa": hpa, "bytes": 0x10000, "hart": n + 1,
                        "prefix": f"BE_MVP_G{n}: ", "bootargs": args})
        lines[str(n)] = ["[<s>] Linux", KERNEL + args]
        text = f"{SHUTDOWN_HEAD}domain={n} srst=1 refused=1 lines=<N>"
        control[str(n)] = [{"template": text, "regex": "^" + re.escape(
            text).replace("<N>", "[0-9]+") + "$"}]
        ranges += [{"object": "kernel-image", "domain": n, "base":
                    f"0x{hpa + 0x1000:x}", "length": "0x80"},
                   {"object": "device-tree", "domain": n, "base":
                    f"0x{hpa + 0x8000:x}", "length": "0x40"}]
    copy = {"domain": 1, "hart": 2, "hpa": "0x108c00000", "bytes": "0x1000",
            "image_offset": "0x0", "dtb_offset": "0x800"}
    return {"schema": EXPECT_SCHEMA, "restart": {"restartable": [copy]},
            "image": "restart", "scenario_sha256": "aa" * 32,
            "domains": domains, "domain_lines": lines,
            "domain_control_lines": control,
            "control_lines": [{"template": FIXTURE_BLOCKS + "0x100"},
                              {"template": FIXTURE_READY}] + [
                {"template": f"BE_MVP:06 LAUNCH domain={n} hart={n + 1} "
                 f"register={word * 32} expected=match ticks=<T>"}
                for n, word in enumerate(("cc", "dd"))],
            "pages": [{"name": f"{name}_page", "bytes": "0x1000", "hpa":
                       f"0x{0x118000000 + 0x1000 * n:x}"} for n, name in
                      enumerate(("request", "response"))],
            "log": {"ranges": ranges}, "outcome": {"pass": True},
            "counters": {"refused": {"exact": 1}}, "boundary": {},
            "sbi_derived": {"mgmt": {"0": {"exact": 0}, "1": {"exact": 1}}},
            "mgmt": {"0": [], "1": [mgmt_line(2, {
                "domain": 1, "run": 1, "fid": "reboot", "target_run": 2,
                "result": 0, "state": "restarted"}, 1, "cold")]}}


FIXTURE_HOST = "S1,A1,C0:1=0,C2:1=0,I1,S2,A2,C0:1=0,C2:1=0,E"


def fixture_chain():
    """fixture_base() as restart's own runs, VS domain 0's script pausing
    and resuming VS domain 1 twice (its four requests, its rows), as the
    chain's first two stages do."""
    base = fixture_base()
    binding = base["domains"][0]
    binding["bootargs"] = binding["bootargs"].replace(
        "be.steps=S1,A1,I1,S2,A2,E", f"be.steps={FIXTURE_HOST}")
    base["domain_lines"]["0"][1] = KERNEL + binding["bootargs"]
    base["mgmt"]["0"] = [mgmt_line(1, {
        "domain": 0, "run": 1, "fid": fid, "target": 1, "target_run": 1,
        "result": 0, "state": SHOWN[fid]}, seq, None) for seq, fid in
        enumerate(("pause", "resume", "pause", "resume"), 1)]
    base["sbi_derived"]["mgmt"]["0"] = {"exact": 4}
    return base


def fixture_console(base):
    """A console of fixture_chain()'s run that each rule of the judge
    passes, line by line: each guest's script line, VS domain 1 beating
    at the first pause and after its resume, its stage 2 asleep through
    the second, and its own reboot into its run 2."""
    digest = [hashlib.sha256(re.search(r" be\.steps=(\S+)", binding[
        "bootargs"]).group(1).encode()).hexdigest()[:16]
        for binding in base["domains"]]
    host, guest = "BE_MVP_G0: MVPINIT ", "BE_MVP_G1: MVPINIT "
    out = [f"BE_MVP_G0: [    1.0] MVPINIT 22 RESTART script lists=1 "
           f"steps=11 sha256={digest[0]}",
           f"BE_MVP_G1: [    1.0] MVPINIT 22 RESTART script lists=2 "
           f"steps=3 sha256={digest[1]}",
           f"{guest}22 RESTART stage read=1 word=0x4245535400000001 count=0 "
           f"time=100", f"{guest}22 RESTART beat n=1 count=1 time=200"]
    for at, (n, fid, name) in zip((300, 500, 900, 1100), (
            (3, 0, "pause"), (4, 2, "resume"), (8, 0, "pause"),
            (9, 2, "resume"))):
        out += [f"{host}23 CALL n={n} fid={fid} target=1 bits=0x0 count=0 "
                f"time={at}",
                f"BE_MVP:12 DOMAIN_{TRANSITION[name]} hart=2 domain=1 by=0 "
                f"exits=10 ticks=0x{at:x}",
                base["mgmt"]["0"][(n > 4) * 2 + (fid == 2)]["line"][
                    "template"].replace("<T>", "0x50"),
                f"{host}23 DONE n={n} fid={fid} error=0 value=0x0 expect=0 "
                f"ok=1 count=0 time={at + 100}"]
        if n == 4:
            out += [f"{guest}22 RESTART beat n=1 count=2 time=700",
                    f"{guest}22 RESTART go stage=2 word=0x4245535400000002 "
                    f"n=2 count=2 time=800",
                    f"{guest}22 RESTART ack write=2 n=2 count=2 time=810"]
    return out + [
        f"{guest}22 RESTART beat n=1 count=3 time=1300",
        f"{guest}25 RESET how=reboot n=3 count=3 time=1400",
        base["mgmt"]["1"][0]["line"]["template"].replace("<T>", "0x60"),
        "BE_MVP:12 DOMAIN_RESTARTED hart=2 domain=1 run=2 by=1 exits=30",
        f"BE_MVP_G1: [    1.0] MVPINIT 22 RESTART script lists=2 steps=3 "
        f"sha256={digest[1]}",
        f"{guest}22 RESTART stage read=2 word=0x4245535400000002 count=0 "
        f"time=1500"]


def counts_cases(check, work):
    """counts_record() on two small suites made here (never a run): every
    unit word, the record's totals, each apart reason; and each finding
    that refuses a record, each in its case and in no other."""
    build = work / "counts" / "build"
    runs, own = build / "qemu" / "restart-tests", build / "qemu" / "suite"
    references = build / "restart-tests" / "references" / "gcc"
    for path in (runs, own, references):
        path.mkdir(parents=True)

    def row(name, cases, switches, machines=("k3-like",)):
        return name, {"name": name, "cases": cases, "switches": switches,
                      "machines": list(machines),
                      "oracle": {"window": "placed"}}
    rows = dict((row("t-x", ["canary"], ["STOP"]),
                 row("r-x", ["self-reboot"], []),
                 row("c-x", ["canary"], ["SKIP_CLEAR"]),
                 row("h-x", ["attackers"], []),
                 row("c-x-off", ["canary"], [], ("k3-like", "rva23"))))
    mgmt = ("BE_MVP:MGMT hart={} domain={} run={} seq=1 fid={} target={} "
            "target_run={}{} result={} target_state=- ticks=0x1 service=0x1")
    notice = ("BE_MVP:NOTICE hart=1 domain=0 run=1 from=1 from_run=2 "
              "bits=0x8000000000000000 result=pending ticks=0x1 service=0x1")
    restarted = "BE_MVP:12 DOMAIN_RESTARTED hart=2 domain=1 run=2 by=1 x"
    start = "MVPINIT 01 START guest={} pid=1"
    take = "BE_MVP_G1: MVPINIT 24 TAKE seq=1 time=1 sip=0x2 error=0 bits=0x3"
    denied = mgmt.format(2, 1, 1, "pause", 0, 1, "", -4)
    account = ("BE_MVP_G1: MVPINIT 23 DONE n=1 fid=0 error=-4 value=0x0 "
               "expect=-4 ok=1 count=0 time=1")
    consoles = {
        "t-x": ["BE_MVP_G1: MVPINIT 22 RESTART fill page=0x84001000 "
                "words=2 first=0x1 n=1 count=0 time=1",
                "BE_MVP_G1: MVPINIT 22 RESTART fill memory words=6 "
                "first=0x1 n=2 count=0 time=2",
                "BE_MVP:DETAIL domain=1 hart=2 register=stop wanted=0x0 "
                "readback=0x1"],
        "r-x": ["BE_MVP_G1: " + start.format(1), denied, account,
                mgmt.format(1, 0, 1, "notify", 1, 1, " bits=0x3", 0), take,
                restarted, notice, "BE_MVP_G1: " + start.format(1),
                "BE_MVP_G0: MVPINIT 23 DONE n=9 fid=5 error=0 "
                "value=0x8000000000000000 expect=0 ok=1 count=0 time=9"],
        "restart-k3-like": [restarted, "BE_MVP_G1: " + start.format(1),
                            restarted.replace(" run=2 ", " run=3 ")]}
    tables = {runs: [], own: []}
    sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()

    def made(suite, chain, name, image, boundary="on", verdict="PASS",
             number="1", console=None):
        stem = f"{chain}-{name}.{number}"
        elf = build / chain / ("." if suite == own else
                               "restart-tests") / image / "be-mvp-boot.elf"
        elf.parent.mkdir(parents=True, exist_ok=True)
        elf.write_text(f"{image}\n", encoding="ascii")
        log = suite / f"{stem}.console.log"
        log.write_text("\r\n".join(consoles.get(name, []) if console is None
                                   else console) + "\r\n", encoding="utf-8")
        (suite / f"{stem}.restart.txt").write_text(
            f"BE_MVP_RESTART: {verdict} findings=0\n", encoding="ascii")
        mode = "-" if boundary == "off" else "plain"
        (suite / f"{stem}.boundary.txt").write_text(
            OFF_RECORD if boundary == "off" else on_record, encoding="ascii")
        tables[suite].append((chain, name, verdict, "\t".join((
            chain, name, number, "0", "0", verdict, sha(log),
            elf.relative_to(build).as_posix(), sha(elf), boundary, mode))))

    def write(suite):
        (suite / "attempts.tsv").write_text("\n".join(
            ["toolchain\trun\tattempt\tboot_hart\tqemu_exit\tverdict\t"
             "capture_sha256\telf\telf_sha256\tboundary\tpmp_mode"] + [
                 item[3] for item in tables[suite]]) + "\n",
            encoding="ascii")
        last = {(chain, name): (verdict, item.split("\t")[2]) for chain,
                name, verdict, item in tables[suite]}
        (suite / "summary.txt").write_text("".join(
            f"BE_MVP_QEMU[{chain}/{name}]: {verdict} attempts={number}\n"
            for (chain, name), (verdict, number) in last.items()) +
            f"BE_MVP_QEMU: PASS runs={len(last)} attempts="
            f"{len(tables[suite])} refused=0\n", encoding="ascii")
    on_record = ("BE_MVP_BOUNDARY: PASS image=x pair=restart pmp_mode=plain "
                 "control_hart=confined harts=0:confined\n")
    for name in ("t-x", "r-x", "c-x", "h-x"):
        made(runs, "gcc", name, name)
    for name in ("c-x-off", "c-x-off-rva23"):
        made(runs, "gcc", name, "c-x-off", "off")
    # A retry: its first attempt MARGIN (its units twice), its second the
    # one that the summary names and that counts.
    made(own, "gcc", "restart-k3-like", "restart", verdict="MARGIN",
         console=consoles["restart-k3-like"] * 2)
    made(own, "gcc", "restart-k3-like", "restart", number="2")
    made(own, "gcc", "restart-rva23", "restart-off", "off")
    # Another scenario's passing run in the own suite, with its
    # attempts.tsv row and no judge's record of restart's.
    made(own, "gcc", "anchor-k3-like", "anchor")
    (own / "gcc-anchor-k3-like.1.restart.txt").unlink()
    write(runs)
    write(own)
    elf = (build / "gcc" / "restart-tests" / "t-x" / "be-mvp-boot.elf")
    image = hashlib.sha256(elf.read_bytes()).hexdigest()
    made = []
    for name in ("be-mvp.elf", "be-mvp-boot.img"):
        (elf.parent / name).write_text(f"t-x {name}\n", encoding="ascii")
        made.append(hashlib.sha256((elf.parent / name).read_bytes())
                    .hexdigest())
    reference = references / "t-x.json"
    reference.write_text(json.dumps({
        "elf_sha256": made[0], "boot_image_sha256": made[1], "ranges": [
        {"domain": domain, "object": item, "base": "0x1", "length": "0x2",
         "digest": item[0] * 64} for domain in (0, 1) for item in (
             "kernel-image", "device-tree")]}), encoding="ascii")
    judged = runs / "gcc-t-x.1.result.json"
    judged.write_text(json.dumps({"log": {"reference": sha(reference)}}),
                      encoding="ascii")
    prefixes = ["BE_MVP_G0: ", "BE_MVP_G1: "]
    lines, wrong = counts_record(rows, runs, own, references, prefixes)
    words = {line.split()[0] for line in lines}
    check("the counts: each unit, each apart reason, and the totals",
          not wrong and lines[-1] == "BE_MVP_RESTART_COUNTS: n=1 m=8 p=1 "
          "k=1 j=2 taken=2 apart=5" and words == {
              "apart", "n", "m", "p", "none", "k", "j",
              "BE_MVP_RESTART_COUNTS:"} and [
                  line.split(" reason=")[1] for line in lines
                  if line.startswith("apart ")] == [
                      "boundary-off switches=-", "switch switches=SKIP_CLEAR",
                      "case-16 switches=-", "boundary-off switches=-",
                      "boundary-off switches=-"], (lines, wrong))
    check("an n line: the image, its reference, and the restarting VS "
          "domain's ranges", any(line.startswith("n gcc-t-x.1 ") and line
                                 .endswith(f"domain=1 run=2 elf_sha256="
                                           f"{image} reference_sha256="
                                           f"{hashlib.sha256(reference.read_bytes()).hexdigest()} "
                                           f"kernel-image=0x1:0x2:{'k' * 64} "
                                           f"device-tree=0x1:0x2:{'d' * 64}")
                                 for line in lines), lines)
    check("a p line, credited by the guest's entry line in its new run; "
          "a none line, a restart without one; from the attempt that the "
          "summary names, not the MARGIN one before it",
          any(line.startswith("p gcc-restart-k3-like.2 ") and line.endswith(
              " domain=1 run=2 restarted=1 entry=2") for line in lines) and
          any(line.startswith("none gcc-restart-k3-like.2 ") and
              line.endswith(" domain=1 run=3 restarted=3") for line in lines),
          lines)
    check("counts: a row's restart is no p (5.5: 5.2's runs 3, 4, and 6)",
          not any(line.startswith(("p gcc-r-x.1 ", "none gcc-r-x.1 "))
                  for line in lines), lines)
    check("a k line, its audit line and its requester's account",
          any(line.startswith("k gcc-r-x.1 ") and line.endswith(
              " domain=1 run=1 seq=1 fid=pause target=0 audit=2 account=3")
              for line in lines), lines)
    check("counts: another scenario's run in the own suite is none of "
          "restart's, and no finding", not wrong and not any(
              "anchor" in line for line in lines), (lines, wrong))

    def changed(files, test, bind=True):
        """counts_record() with FILES changed for it and put back after it
        (each path's new bytes, a function of its text, or None, removed),
        its findings tested by TEST: (TEST's verdict, the findings)."""
        saved = {path: path.read_bytes() if path.exists() else None
                 for path in files}
        for path, new in files.items():
            if new is None:
                path.unlink()
            else:
                path.write_bytes(new(saved[path].decode()).encode()
                                 if callable(new) else new)
        found = counts_record(rows, runs, own, references, prefixes, bind)
        for path, old in saved.items():
            path.unlink(missing_ok=True)
            if old is not None:
                path.write_bytes(old)
        return test(*found), found

    def tsv(name, old, new):
        """An attempts.tsv's text with run NAME's rows' OLD made NEW."""
        return lambda text: "".join(
            line.replace(old, new) if line.startswith(f"gcc\t{name}\t")
            else line for line in text.splitlines(True))

    def again(name, edit, test, bind=True):
        """counts_record() with RUN's console edited by EDIT (a function
        of its lines), its capture's SHA-256 with it, its findings tested
        by TEST."""
        path = runs / f"gcc-{name}.1.console.log"
        new = ("\r\n".join(edit(consoles[name])) + "\r\n").encode()
        return changed({path: new, runs / "attempts.tsv": tsv(
            name, sha(path), hashlib.sha256(new).hexdigest())}, test, bind)
    for name, run, edit, want in (
            ("a refused audit line without its requester's account", "r-x",
             lambda lines: [line for line in lines if line != account],
             "1 refused audit lines and 0 DENIED"),
            ("an account of another FID", "r-x", lambda lines: [
                line.replace("fid=0 error=-4", "fid=2 error=-4")
                for line in lines], "(FID 2) differ"),
            ("a stopped row without its stop's line", "t-x",
             lambda lines: lines[:2], "0 stops' DETAIL lines"),
            ("a stopped row without its earlier run's fill lines", "t-x",
             lambda lines: lines[2:], "no fill line"),
            ("a stopped row with two stops' lines", "t-x",
             lambda lines: lines + lines[2:], "2 stops' DETAIL lines"),
            ("a stop's line in a row without STOP", "r-x",
             lambda lines: lines + consoles["t-x"][2:],
             "a stop's DETAIL line in a row without STOP")):
        held, found = again(run, edit, lambda lines, wrong: any(
            want in text for text in wrong))
        check(f"counts: {name}", held, found)
    held, found = again("r-x", lambda lines: lines[:3] + [take] + lines[
        3:4] + lines[5:], lambda lines, wrong: not wrong and lines[-1]
        .endswith(" j=2 taken=1 apart=5"))
    check("counts: a take before its notification's line takes none of it",
          held, found)
    held, found = again("r-x", lambda lines: [
        line.replace("error=0 bits=0x3", "error=0 bits=0x1")
        for line in lines], lambda lines, wrong: not wrong and lines[-1]
        .endswith(" j=2 taken=1 apart=5"))
    check("counts: a take of some of its bits takes none of it", held,
          found)
    held, found = again("t-x", lambda lines: [
        restarted, "BE_MVP_G1: " + start.format(1)] + [
            line for line in lines if "fill page" not in line],
        lambda lines, wrong: not wrong and not any(
            line.startswith(("p gcc-t-x.1 ", "none gcc-t-x.1 "))
            for line in lines) and any(line.startswith("n gcc-t-x.1 ") and
                                       " domain=1 run=3 " in line
                                       for line in lines))
    check("counts: a stopped boot's earlier restart is no p, and its n "
          "and m are its last run's", held, found)
    console = "\r\n".join([restarted, "BE_MVP_G1: " + start.format(1)] + [
        line for line in consoles["t-x"] if "fill page" not in line]) + "\r\n"
    stopped, unstopped = (counted_units(console, prefixes, flag)[0]
                          for flag in (True, False))
    check("counts: a stopped boot's restarts are no p in its own reading",
          not any(unit[0] in ("p", "none") for unit in stopped) and any(
              unit[0] == "p" for unit in unstopped), (stopped, unstopped))
    unchanged = " k=1 j=2 taken=2 apart=5"
    for name, more, tail, kind in (
            ("a request refused otherwise than DENIED (-3) is no k", [
                mgmt.format(2, 1, 2, "pause", 7, "none", "", -3),
                "BE_MVP_G1: MVPINIT 23 DONE n=2 fid=0 error=-3 value=0x0 "
                "expect=-3 ok=1 count=0 time=2"], unchanged, None),
            ("a notify refused DENIED is a k unit with its account, no j", [
                mgmt.format(2, 1, 2, "notify", 0, 1, " bits=0x4", -4),
                "BE_MVP_G1: MVPINIT 23 DONE n=3 fid=4 error=-4 value=0x0 "
                "expect=-4 ok=1 count=0 time=3"], " k=2 j=2 taken=2 apart=5",
             " domain=1 run=2 seq=1 fid=notify target=0 audit=10 "
             "account=11"),
            ("a notify refused INVALID_STATE (-10) is no j and no k", [
                mgmt.format(2, 1, 2, "notify", 0, 2, " bits=0x4", -10),
                "BE_MVP_G1: MVPINIT 23 DONE n=3 fid=4 error=-10 value=0x0 "
                "expect=-10 ok=1 count=0 time=3"], unchanged, None),
            ("a notice not delivered is no j", [notice.replace(
                "result=pending", "result=not-delivered")], unchanged,
             None)):
        held, found = again("r-x", lambda lines: lines + more,
                            lambda lines, wrong: not wrong and lines[-1]
                            .endswith(tail) and (kind is None or any(
                                line.startswith("k gcc-r-x.1 ") and
                                line.endswith(kind) for line in lines)))
        check(f"counts: {name}", held, found)
    rows["t-x"]["oracle"]["window"] = "zero"
    found = counts_record(rows, runs, own, references, prefixes)
    rows["t-x"]["oracle"]["window"] = "placed"
    check("counts: a stopped row whose window witness is not the placed one",
          any(text == "t-x: a stopped row whose window witness is not the "
              "placed one" for text in found[1]), found)
    held, found = again("t-x", lambda lines: lines[:2] + [
        restarted, "BE_MVP_G1: " + start.format(1)] + lines[1:],
        lambda lines, wrong: not wrong and lines[-1].startswith(
            "BE_MVP_RESTART_COUNTS: n=1 m=6 "))
    check("counts: m is the earlier run's fill lines alone, not another "
          "run's of that VS domain", held, found)
    record = runs / "gcc-r-x.1.restart.txt"
    record.write_text("BE_MVP_RESTART: PASS findings=0", encoding="ascii")
    found = counts_record(rows, runs, own, references, prefixes)
    record.write_text("BE_MVP_RESTART: PASS findings=0\n", encoding="ascii")
    check("counts: a judge's record without its last newline",
          any(text.startswith("gcc/r-x PASS: no attempt") for text in
              found[1]), found)
    expected = counts_record(rows, runs, own, references, prefixes)[0]
    expect_file, out = work / "counts" / "expect.json", work / "counts" / \
        "restart-counts.txt"
    expect_file.write_text(json.dumps({"domains": [
        {"prefix": prefix} for prefix in prefixes]}), encoding="utf-8")
    command = ["counts", "--tests", str(TESTS), "--restart", str(RESTART_H),
               "--expect", str(expect_file), "--runs", str(runs), "--own",
               str(own), "--references", str(references), "--out", str(out)]
    loaded = globals()["load_tests"]

    def counts_command(declared):
        """main(COMMAND) with the rows DECLARED in place of TESTS' (the
        fixture's runs are no row's of the declaration): (its status, its
        stderr's lines)."""
        stderr, sys.stderr = sys.stderr, io.StringIO()
        globals()["load_tests"] = lambda path, restart: declared
        try:
            return main(command), sys.stderr.getvalue().splitlines()
        finally:
            sys.stderr, globals()["load_tests"] = stderr, loaded
    head = [f"schema={COUNTS_SCHEMA}"] + [
        f"{name}_sha256={digest}" for name, digest in zip((
            "tests", "cases", "expect"), (hashlib.sha256(path.read_bytes(
                )).hexdigest() for path in (TESTS, CASES, expect_file)))] + [
                    COUNTS_RULE]
    status, said = counts_command(rows)
    written = out.read_text(encoding="utf-8").splitlines() \
        if out.exists() else []
    check("the counts command: no finding, status 0, and the record, its "
          "head and then its lines", status == 0 and not said and
          written == head + expected, (status, said, written))
    before = out.read_bytes() if out.exists() else b""
    status, said = counts_command(rows)
    check("the counts command: its --out already there, status 1, one FAIL "
          "line, and the file as it was", status == 1 and out.exists() and
          out.read_bytes() == before and len(said) == 1 and said[0]
          .startswith("BE_MVP_RESTART_COUNTS: FAIL "), (status, said))
    out.unlink(missing_ok=True)
    status, said = counts_command({name: row for name, row in rows.items()
                                   if name != "h-x"})
    check("the counts command: a finding, status 1, one FAIL line, and "
          "nothing written", status == 1 and not out.exists() and
          len(said) == 1 and said[0].startswith(
              "BE_MVP_RESTART_COUNTS: FAIL Refused: gcc/h-x is not a row's "
              "run"), (status, said))
    record = runs / "gcc-r-x.1.restart.txt"
    record.write_text("BE_MVP_RESTART: FAIL findings=1\n", encoding="ascii")
    found = counts_record(rows, runs, own, references, prefixes)
    record.write_text("BE_MVP_RESTART: PASS findings=0\n", encoding="ascii")
    check("counts: a counted run whose judge's record does not pass",
          any(text.startswith("gcc/r-x PASS: no attempt") for text in
              found[1]), found)
    elf.write_text("moved\n", encoding="ascii")
    found = counts_record(rows, runs, own, references, prefixes)
    unbound = counts_record(rows, runs, own, references, prefixes, False)
    elf.write_text("t-x\n", encoding="ascii")
    check("counts: an image that moved since its run, bound and not",
          any("not its image as it now is" in text for text in found[1])
          and not unbound[1], (found, unbound))
    reference.write_text(reference.read_text(encoding="ascii").replace(
        made[0], "0" * 64), encoding="ascii")
    found = counts_record(rows, runs, own, references, prefixes)
    reference.write_text(reference.read_text(encoding="ascii").replace(
        "0" * 64, made[0]), encoding="ascii")
    check("counts: a reference made of another image",
          any("made of another image" in text for text in found[1]), found)
    tables_file, scrubbed = runs / "attempts.tsv", json.dumps({
        "ranges": json.loads(reference.read_bytes())["ranges"]}).encode()
    agree = ("gcc/{} PASS: no attempt whose attempts.tsv row, boundary "
             "record, and declared boundary ({}) agree")
    unpassed = "gcc/r-x PASS: no attempt that passed, its judge's record too"
    for name, files, want in (
            ("an attempts.tsv row whose verdict is not PASS",
             {tables_file: tsv("r-x", "\tPASS\t", "\tFAIL\t")}, unpassed),
            ("a console that is not its attempt's capture",
             {runs / "gcc-r-x.1.console.log": lambda text: text + "x\r\n"},
             "gcc-r-x.1: its console is not its attempt's capture"),
            ("a judge's record of PASS with a finding",
             {record: b"BE_MVP_RESTART: PASS findings=1\n"}, unpassed),
            ("an absent image, its attempts.tsv digest missing too",
             {elf: None, tables_file: tsv("t-x", image, "missing")},
             "gcc-t-x.1 ran gcc/restart-tests/t-x/be-mvp-boot.elf missing, "
             "not its image as it now is (missing): run it again"),
            ("a reference without its images' digests, its images absent",
             {reference: scrubbed, elf.parent / "be-mvp.elf": None,
              elf.parent / "be-mvp-boot.img": None, judged: json.dumps(
                  {"log": {"reference": hashlib.sha256(scrubbed).hexdigest(
                      )}}).encode()}, "made of another image"),
            ("a reference re-pinned, not the one that judged its attempt",
             {reference: lambda text: text.replace('"k' + "k" * 63,
                                                   '"0' + "k" * 63, 1)},
             "not the log reference that judged its attempt"),
            ("a boundary neither on nor off",
             {tables_file: tsv("r-x", "\ton\tplain", "\tmaybe\tplain")},
             agree.format("r-x", "on")),
            ("an off copy's record, its attempts.tsv row saying on",
             {tables_file: tsv("c-x-off", "\toff\t-", "\ton\tplain")},
             agree.format("c-x-off", "off")),
            ("an off run whose boundary record is an on run's",
             {runs / "gcc-c-x-off.1.boundary.txt": on_record.encode()},
             agree.format("c-x-off", "off")),
            ("an on run whose boundary record is an off run's",
             {runs / "gcc-r-x.1.boundary.txt": OFF_RECORD.encode()},
             agree.format("r-x", "on")),
            ("a row's run that the suite lacks, though its row sets it apart",
             {runs / "summary.txt": lambda text: text.replace(
                 "BE_MVP_QEMU[gcc/h-x]: PASS attempts=1\n", "").replace(
                     "runs=6", "runs=5")},
             agree.format("h-x", "on").replace(" PASS: ", " absent: ")),
            ("an off run's boundary record with carriage returns",
             {runs / "gcc-c-x-off.1.boundary.txt": OFF_RECORD.replace(
                 "\n", "\r\n").encode()}, agree.format("c-x-off", "off")),
            ("an off run's attempts.tsv row with a PMP mode",
             {tables_file: tsv("c-x-off", "\toff\t-", "\toff\tplain")},
             agree.format("c-x-off", "off")),
            ("an on row's run made off, its row and its record both",
             {tables_file: tsv("r-x", "\ton\tplain", "\toff\t-"),
              runs / "gcc-r-x.1.boundary.txt": OFF_RECORD.encode()},
             agree.format("r-x", "on")),
            ("an own run of the off copy made on, its row and record both",
             {own / "attempts.tsv": tsv("restart-rva23", "\toff\t-",
                                        "\ton\tplain"),
              own / "gcc-restart-rva23.1.boundary.txt": on_record.encode()},
             agree.format("restart-rva23", "off")),
            ("a boundary record in another PMP mode than its row's",
             {runs / "gcc-r-x.1.boundary.txt": on_record.replace(
                 "plain", "smepmp").encode()}, agree.format("r-x", "on"))):
        held, found = changed(files, lambda lines, wrong: any(
            want in text for text in wrong))
        check(f"counts: {name}", held, found)
    del rows["h-x"]
    found = counts_record(rows, runs, own, references, prefixes)
    check("counts: a run of the suite that is no row's",
          found[1] == ["gcc/h-x is not a row's run"], found)


def self_test(scratch):
    """Each rule of the declaration's form refuses its case by its own
    words; each witness, each line rule, and the build's expectation, on
    small inputs made here (never a run), finds in its cases and in no
    other; and the judge and the words through their commands."""
    work = scratch / "restart-self-test"
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True)
    failures, count = [], [0]

    def check(name, held, detail=""):
        count[0] += 1
        if not held:
            failures.append(f"{name}{': ' if detail else ''}{detail}")

    def refuses(name, call, text):
        try:
            call()
        except Refused as error:
            check(name, text in str(error), str(error))
            return
        check(name, False, "not refused")

    tests, cases = read_json(TESTS), read_json(CASES)
    rows = load_tests(TESTS, RESTART_H)
    bits = switch_bits(RESTART_H)
    layout, restart = defines(LAYOUT_H), defines(RESTART_H)
    check("the declaration's rows", list(rows) == [
        row["name"] for row in tests["rows"]])
    check("the list against 5.3", not design_check(), design_check())
    # no-restart-bit drops a binding's restart bit: VS domain 1's own
    # reboot is still a request there (t-no-notice's).
    check("a reboot on no-restart-bit, a request", run_calls(
        "N1,R", restartable(rows["t-no-notice"], 1), "cold") == [
            ("reboot", None, 0, "cold", None)])

    def refused(name, change, text, raw=None):
        copy = json.loads(json.dumps(tests))
        if change:
            change(copy)
        path = work / f"tests-{count[0]}.json"
        path.write_text(raw or json.dumps(copy, indent=1), encoding="utf-8")
        refuses(f"the declaration, {name}", lambda: load_tests(
            path, RESTART_H), text)

    first = tests["rows"][0]
    off = next(n for n, row in enumerate(tests["rows"])
               if row["name"].endswith("-off"))
    form = (
        ("an unknown key", lambda t: t["rows"][0].update(x=1), "its keys"),
        ("a key missing", lambda t: t["rows"][0].pop("ends"), "its keys"),
        ("a name not its kind's", lambda t: t["rows"][0].update(
            kind="control"), "its name, by its kind"),
        ("no case", lambda t: t["rows"][0].update(cases=[]), "its cases"),
        ("a case not a name", lambda t: t["rows"][0]["cases"].append(1),
         "its cases"),
        ("an unknown switch", lambda t: t["rows"][0]["switches"].append(
            "NONE"), "its switches"),
        ("a switch twice", lambda t: t["rows"][0]["switches"].append(
            first["switches"][0]), "its switches"),
        ("EXTEND_LOG on the boundary's monitor", lambda t: t["rows"][0][
            "switches"].append("EXTEND_LOG"), "its switches"),
        ("the off copy's machines", lambda t: t["rows"][0].update(
            machines=OFF_MACHINES[1]), "its machines"),
        ("an -off row on Smepmp", lambda t: t["rows"][off].update(
            machines=MACHINES[1]), "its machines"),
        ("a list in VS domain 0's script", lambda t: t["rows"][0][
            "steps"].update({"0": "S1/E"}), "each VS domain's script"),
        ("a step out of the grammar", lambda t: t["rows"][0][
            "steps"].update({"1": "N1;E"}), "each VS domain's script"),
        ("a script too long", lambda t: t["rows"][0]["steps"].update(
            {"1": "N1," * 400 + "E"}), "each VS domain's script"),
        ("a third VS domain", lambda t: t["rows"][0]["steps"].update(
            {"2": "E"}), "each VS domain's script"),
        ("no end", lambda t: t["rows"][0].update(ends=[]), "its ends"),
        ("an end of no class", lambda t: t["rows"][0].update(ends=[
            {"fail": "none"}]), "its ends"),
        ("an end's key not its class's", lambda t: t["rows"][0].update(
            ends=[{"fail": "restart", "domain": 1}]), "its ends"),
        ("a register not a word", lambda t: t["rows"][0].update(ends=[
            {"fail": "restart", "register": "Stop"}]), "its ends"),
        ("a run out of range", lambda t: t["rows"][0].update(ends=[
            {"fail": "guest-page-fault", "domain": 1, "run": 9}]),
         "its ends"),
        # run-timeout only as the second of two ends, of the first's
        # VS domain and run.
        ("run-timeout alone", lambda t: t["rows"][0].update(ends=[
            {"fail": "run-timeout", "domain": 1, "run": 2}]), "its ends"),
        ("run-timeout after pass", lambda t: t["rows"][0].update(ends=[
            "pass", {"fail": "run-timeout", "domain": 1, "run": 1}]),
         "its ends"),
        ("run-timeout of another run", lambda t: t["rows"][0].update(ends=[
            {"fail": "guest-page-fault", "domain": 1, "run": 2},
            {"fail": "run-timeout", "domain": 1, "run": 3}]), "its ends"),
        ("a second end not run-timeout", lambda t: t["rows"][0].update(ends=[
            {"fail": "guest-page-fault", "domain": 1, "run": 2},
            {"fail": "run", "domain": 1, "run": 2}]), "its ends"),
        ("three ends", lambda t: t["rows"][0].update(ends=[
            {"fail": "guest-page-fault", "domain": 1, "run": 2}] + [
                {"fail": "run-timeout", "domain": 1, "run": 2}] * 2),
         "its ends"),
        ("a witness of no class", lambda t: t["rows"][0].update(
            oracle={"none": "zero"}), "its witnesses"),
        ("a witness's unknown value", lambda t: t["rows"][0].update(
            oracle={"window": "zero"}), "its witnesses"),
        ("an unknown capture finding", lambda t: t["rows"][0].update(
            capture=["exits"]), "its admitted capture findings"),
        ("another kernel argument", lambda t: t["rows"][0].update(
            kernel={"1": "reboot=c"}), "its kernel argument"),
        ("VS domain 0's kernel argument", lambda t: t["rows"][0].update(
            kernel={"0": "reboot=w"}), "its kernel argument"),
        ("a hook of no VS domain", lambda t: t["rows"][0].update(hook=2),
         "its hook"),
        ("a hook that is no number", lambda t: t["rows"][0].update(
            hook=True), "its hook"),
        ("a run's hook", lambda t: next(row for row in t["rows"] if row[
            "kind"] == "run").update(hook=0), "its hook"),
        # M18-3f: a table of stores, a hooked row's, and one of the list.
        ("a table of stores without a hook", lambda t: t["rows"][0].update(
            declaration="breach"), "its table of stores"),
        ("a table of stores of no name", lambda t: next(
            row for row in t["rows"] if "hook" in row).update(
                declaration="breach-copy"), "its table of stores"),
        ("tick with a register", lambda t: t["rows"][0].update(ends=[
            {"fail": "tick", "register": "stop"}]), "its ends"),
        # The review of 2027-01-01: a register's values, both or neither,
        # each as the monitor prints it, and none without a register.
        ("a register's value without its other", lambda t: t["rows"][
            0].update(ends=[{"fail": "restart", "register": "hip",
                             "expected": "0x0"}]), "its ends"),
        ("a register's value not as the monitor prints it", lambda t: t[
            "rows"][0].update(ends=[{"fail": "restart", "register": "hip",
                                     "expected": "0x00",
                                     "readback": "0x40"}]), "its ends"),
        ("a register's value without a register", lambda t: t["rows"][
            0].update(ends=[{"fail": "controls", "expected": "0x0",
                             "readback": "0x40"}]), "its ends"),
        ("an exception's cause without its VS domain", lambda t: t["rows"][
            0].update(ends=[{"fail": "exception", "cause": "0x2"}]),
         "its ends"),
        ("an exception's cause not as the monitor prints it", lambda t: t[
            "rows"][0].update(ends=[{"fail": "exception", "domain": 1,
                                     "cause": "2"}]), "its ends"),
        ("no management lines in a row that passes", lambda t: next(
            row for row in t["rows"] if "mgmt" in row and row["ends"] == [
                "pass"]).update(mgmt=[]), "its management lines"),
        ("a hostile row named as a test", lambda t: t["rows"][0].update(
            kind="hostile"), "its name, by its kind"),
        ("a row twice", lambda t: t["rows"].append(t["rows"][0]), "twice"),
        ("its schema", lambda t: t.update(schema="x"), "declaration"),
        ("a case that the list lacks", lambda t: t["rows"][0][
            "cases"].append("none"), "a case that the list lacks"),
        ("a case's rows", lambda t: t["rows"][0].update(cases=t["rows"][
            3]["cases"]), "the list names"),
        ("a row's switches", lambda t: t["rows"][0].update(switches=[]),
         "the list gives"),
    )

    def named(rows_, name):
        return next(row for row in rows_ if row["name"] == name)

    def state(name, domain, **change):
        return lambda t: named(t["rows"], name)["oracle"]["state"][
            domain].update(change)
    # M18-3f (5.3, row 16): the state words, the hook-* findings, the
    # hook's requests, and the RUN line's end, each by its words.
    form += (
        ("a state word's phase of no name", state(
            "h-c-unbound", "1", phase="asleep"), "its witnesses"),
        ("a failure's class where the hart did not fail", state(
            "h-g0-run", "1", failure="tick"), "its witnesses"),
        ("a failed hart without its class", lambda t: named(
            t["rows"], "h-c-unbound")["oracle"]["state"]["1"].pop(
                "failure"), "its witnesses"),
        ("a state word's bits not hexadecimal", state(
            "h-c-unbound", "1", bits="40"), "its witnesses"),
        ("a state word of no VS domain", lambda t: named(
            t["rows"], "h-c-unbound")["oracle"]["state"].update(
                {"2": {"phase": "running", "run": 1}}), "its witnesses"),
        ("hook-exits in a row that no switch hooks", lambda t: t["rows"][
            0].update(capture=["hook-exits"]),
         "its admitted capture findings"),
        ("hook-exits in a row whose hart 0 is hooked", lambda t: named(
            t["rows"], "h-c-bound").update(capture=["hook-exits"]),
         "its admitted capture findings"),
        ("hook-mgmt in a row whose VS-domain hart is hooked", lambda t:
         named(t["rows"], "h-g0-bits").update(capture=["hook-mgmt"]),
         "its admitted capture findings"),
        ("hook-notice in a row that no switch hooks", lambda t: named(
            t["rows"], "c-bits").update(capture=["hook-notice"]),
         "its admitted capture findings"),
        ("a hook's request in a row that hart 0 hooks", lambda t: named(
            t["rows"], "h-c-bound")["mgmt"][0].update(hook=True),
         "its hook's requests"),
        ("a hook's request of the VS domain not hooked", lambda t: named(
            t["rows"], "h-g0-bits")["mgmt"][0].update(domain=1),
         "its hook's requests"),
        ("a hook's mark not true", lambda t: named(
            t["rows"], "h-g0-bits")["mgmt"][0].update(hook=False),
         "its management lines"),
        ("a refused record's end without its run word", lambda t: named(
            t["rows"], "h-g0-run")["ends"][0].pop("word"), "its ends"),
        ("a hook's request after its script's", lambda t: named(
            t["rows"], "h-g0-bits").update(steps={
                "0": "S1,A1,I1,C4:1:0x1=0,S2,E", "1": "C5=0,N4,D1,E"},
                mgmt=[{"domain": 0, "run": 1, "fid": "notify", "target": 1,
                       "target_run": 1, "bits": "0x1", "result": 0,
                       "state": "running"}] + named(t["rows"], "h-g0-bits")[
                           "mgmt"]), "after a request of its script"),
    )
    # RELEASE.md's S-06: the order first's switches, and its control's
    # end, witnesses, and lines, each by its words.
    nohold = "a NOHOLD row's end"
    form += (
        ("ORDER_FIRST without ORDER_HOLD", lambda t: named(
            t["rows"], "t-order-first").update(switches=["ORDER_FIRST"]),
         "ORDER_FIRST an ORDER_HOLD row's"),
        ("NOHOLD without ORDER_FIRST", lambda t: named(
            t["rows"], "c-order-first").update(switches=[
                "ORDER_HOLD", "NOHOLD"]), "NOHOLD an ORDER_FIRST row's"),
        ("a NOHOLD row that passes", lambda t: named(
            t["rows"], "c-order-first").update(ends=["pass"]), nohold),
        ("a NOHOLD row's end at VS domain 0", lambda t: named(
            t["rows"], "c-order-first").update(ends=[
                {"fail": "tick", "domain": 0}]), nohold),
        # Its end and a second, the run-timeout that its ends admit after
        # a failure of a VS domain's run: named by this rule as well as by
        # its ends' (HOLD_END names no run).
        ("a NOHOLD row's end and a run-timeout after it", lambda t: named(
            t["rows"], "c-order-first").update(ends=[dict(HOLD_END), {
                "fail": "run-timeout", "domain": 1, "run": 1}]), nohold),
        ("a NOHOLD row without its failed hart", lambda t: named(
            t["rows"], "c-order-first").pop("oracle"), nohold),
        ("a NOHOLD row's hart failed otherwise", state(
            "c-order-first", "1", failure="ring"), nohold),
        ("a NOHOLD row with VS domain 0's order answered", lambda t: named(
            t["rows"], "c-order-first")["mgmt"].append(named(
                t["rows"], "t-order-first")["mgmt"][1]), nohold),
    )
    for name, change, text in form:
        refused(name, change, text)
    raw = TESTS.read_text(encoding="utf-8")
    refused("a key twice", None, "a key twice", raw.replace(
        '"kind": "test"', '"kind": "test", "kind": "test"', 1))
    refused("a non-finite number", None, "non-finite", raw.replace(
        '"kind": "test"', '"kind": NaN', 1))

    def listed(name, change, text):
        copy = json.loads(json.dumps(cases))
        change(copy)
        path = work / f"cases-{count[0]}.json"
        path.write_text(json.dumps(copy, indent=1), encoding="utf-8")
        refuses(f"the list, {name}", lambda: require_cases(rows, path),
                text)
    listed("an entry's number", lambda c: c["cases"][0].update(row=2),
           "not of its form")
    listed("an entry's unknown key", lambda c: c["cases"][0].update(x=1),
           "not of its form")
    listed("its schema", lambda c: c.update(schema="x"), "5.3's cases")
    text = DESIGN.read_text(encoding="utf-8")
    cell = re.search(r"^\| 1 \| (.+?) \| ", text[text.index(
        "\n### 5.3 "):], re.M).group(1)
    page = work / "design.md"
    page.write_text(text.replace(f"| 1 | {cell} | ", "| 1 | x | ", 1),
                    encoding="utf-8")
    found = design_check(CASES, page)
    check("5.3 with a row's property changed", len(found) == 2 and
          found[0].startswith("5.3's row 1") and "SHA-256" in found[1],
          found)
    extra = json.loads(json.dumps(cases))
    extra["cases"].append(dict(extra["cases"][-1], row=len(cases[
        "cases"]) + 1, rows=[], switches={}))
    longer = work / "cases-extra.json"
    longer.write_text(json.dumps(extra), encoding="utf-8")
    found = design_check(longer)
    check("the list with an entry more", found == [
        f"5.3 has {len(cases['cases'])} rows, the list "
        f"{len(cases['cases']) + 1}"], found)

    for name, text, want in (
            ("bits 0 and 1", "(defined(BE_MVP_RESTART_TEST_A) << 0) | "
             "(defined(BE_MVP_RESTART_TEST_B) << 1)", {"A": 0, "B": 1}),
            ("a bit missing", "(defined(BE_MVP_RESTART_TEST_A) << 0) | "
             "(defined(BE_MVP_RESTART_TEST_B) << 2)", None),
            ("a name twice", "(defined(BE_MVP_RESTART_TEST_A) << 0) | "
             "(defined(BE_MVP_RESTART_TEST_A) << 1)", None),
            ("no switch", "", None)):
        header = work / f"switches-{count[0]}.h"
        header.write_text(text, encoding="utf-8")
        if want:
            check(f"the switches, {name}", switch_bits(header) == want)
        else:
            refuses(f"the switches, {name}", lambda: switch_bits(header),
                    "not bits 0 to n - 1")
    tokens = row_tokens(rows, bits)
    check("a row's token", "t-canary:test:STOP:0x1:k3-like,k3-like-smepmp:-:"
          "-:-" in tokens and "c-fail:control:-:0x0:k3-like:-:-:-" in tokens
          and f"c-copy-stop:control:COPY_SEED,SKIP_DIGEST,STOP:0x{1 << 23 | 5:x}"
          ":k3-like:-:-:-" in tokens and "t-store-own:test:-:0x0:k3-like,"
          "k3-like-smepmp:1:-:-" in tokens and "c-store-peer-off:control:-:0x0:"
          "k3-like:0:-:-" in tokens and "c-nogrant:control:-:0x0:k3-like:-:"
          "g1-grants:-" in tokens and "h-g1-stores-off:hostile:-:0x0:k3-like:"
          "1:-:breach" in tokens and f"h-c-restart:hostile:HOOK_RESTART,STOP:"
          f"0x{1 << 43 | 1:x}:k3-like:-:-:-" in tokens, tokens[:3])
    check("the order first's tokens", f"t-order-first:test:ORDER_HOLD,"
          f"ORDER_FIRST:0x{1 << 45 | 1 << 30:x}:k3-like:-:-:-" in tokens and
          f"c-order-first:control:ORDER_HOLD,ORDER_FIRST,NOHOLD:"
          f"0x{3 << 45 | 1 << 30:x}:k3-like:-:-:-" in tokens)
    refuses("once, absent", lambda: once("x=", "y", "a b"), "not once")
    refuses("once, twice", lambda: once("x=", "y", "x= x="), "not once")
    check("a row's bootargs", row_bootargs(
        "a -- be.steps=E b", rows["r15-4"], 1) ==
        "a reboot=w -- be.steps=N1,R/W1000,E b" and row_bootargs(
            "a -- be.steps=E b", rows["r15-4"], 0) ==
        "a -- be.steps=S1,A1,I1,S2,A2,E b")

    def scripted(steps, kernel=None):
        return {"name": "x", "steps": {"0": "E", "1": steps},
                "kernel": {"1": kernel} if kernel else {}}
    check("reboots, cold", reboots(rows["r15-3"]) == ["cold"])
    check("reboots, warm", reboots(rows["r15-4"]) == ["warm"])
    check("reboots, X and none", reboots(scripted("N1,X/R/E")) == [
        "cold", "cold"] and reboots(rows["r15-1"]) == [])
    refuses("reboots, a list that ends in no reboot", lambda: reboots(
        scripted("N1,E/E")), "ends in no reboot")
    # M18-3c: a run ended by its own T step, or by another VS domain's
    # restart (its list ends in H); a T step that expects an error ends
    # no run.
    check("run ends, a T step's reboot", run_ends(scripted("T1:0,H/E")) ==
          [("reboot", "cold")] and reboots(scripted("T2:0=0,B1:1/E")) == [
              "warm"])
    check("run ends, a peer's restart", run_ends(scripted("H/N1,R/E")) == [
        ("peer", None), ("reboot", "cold")] and reboots(scripted(
            "H/N1,R/E")) == ["cold"])
    refuses("run ends, a T step refused", lambda: run_ends(scripted(
        "T1:0=-10,N1/E")), "ends in no reboot and no hold")
    check("a run's requests", run_calls(
        "C0:1=0,C3:1=-10,T1:0,T0:1,C4:0:0x80=-4,C5=0,R", True, "warm") == [
        ("pause", 1, 0, None, None), ("restart", 1, -10, None, None),
        ("reboot", None, None, "cold", None), ("notify", 0, -4, None, 0x80),
        ("reboot", None, 0, "warm", None)] and run_calls(
            "C2=-4,T1:0,R", False, "cold") == [("resume", 0, -4, None,
                                                None)])
    lines = declared(rows["t-pending-pause"])
    check("declared lines, EARLY_ANSWER's order", [seq for _, seq, _ in
                                                   lines] == [2, 1, 3])
    check("declared lines, a reboot's type and DOMAIN_RESTARTED", [
        (entry.get("fid"), seq, kind) for entry, seq, kind in declared(
            rows["t-involved"])] == [("pause", 1, None),
                                     ("reboot", 1, "cold"), (None, None,
                                                             None)])

    def redeclared(name, row, change, text):
        copy = json.loads(json.dumps(row))
        change(copy)
        refuses(f"declared lines, {name}", lambda: declared(copy), text)
    pause, terminate = rows["t-grant-pause"], rows["t-grant-terminate"]
    for name, row, change, text in (
            ("a line in another run", pause, lambda r: r["mgmt"][0].update(
                run=2), "in run 2, in its run 1"),
            ("a target_run not the target's", pause, lambda r: r["mgmt"][
                0].update(target_run=2), "target_run 2, not [1]"),
            ("a result that no step expects", pause, lambda r: r["mgmt"][
                0].update(result=-4, state="-"), "no request of its script"),
            ("a line of another target", pause, lambda r: r["mgmt"][
                0].update(target=0), "no request of its script"),
            ("a line between a restart and its DOMAIN_RESTARTED", rows[
                "t-grant-restart"], lambda r: r["mgmt"].insert(4, r["mgmt"][
                    1]), "without its DOMAIN_RESTARTED next"),
            ("two lines out of order", pause, lambda r: r["mgmt"].insert(
                1, r["mgmt"].pop(2)), "out of its requests' order"),
            ("a request without its line", terminate, lambda r: r[
                "mgmt"].pop(), "of which its lines name 3"),
            ("a restart without its DOMAIN_RESTARTED", rows[
                "t-grant-restart"], lambda r: r["mgmt"].pop(),
             "without its DOMAIN_RESTARTED"),
            ("a DOMAIN_RESTARTED of no restart", rows["c-involved"],
             lambda r: r["mgmt"].append({"restarted": 1, "by": 1}),
             "after no restart of it"),
            ("VS domain 1's runs", rows["t-grant-restart"], lambda r: r[
                "steps"].update({"1": "H/B3:100,E/E"}), "2 in its lines, 3 "
             "in its script"),
            ("the end's run", rows["t-stale-result"], lambda r: r[
                "ends"][0].update(run=3), "ends in VS domain 1's run 3")):
        redeclared(name, row, change, text)
    for name, entry, text in (
            ("a resume refused by paused", {
                "domain": 0, "run": 1, "fid": "resume", "target": 1,
                "target_run": 1, "result": -10, "state": "paused"},
             "results, as 4.4's checks give them"),
            ("a success with another state", {
                "domain": 0, "run": 1, "fid": "pause", "target": 1,
                "target_run": 1, "result": 0, "state": "running"},
             "results, as 4.4's checks give them"),
            ("a denial with a state", {
                "domain": 0, "run": 1, "fid": "pause", "target": 1,
                "target_run": 1, "result": -4, "state": "running"},
             "results, as 4.4's checks give them"),
            ("a reboot denied", {
                "domain": 1, "run": 1, "fid": "reboot", "target_run": 1,
                "result": -4, "state": "-"},
             "results, as 4.4's checks give them"),
            ("a reboot's line with a target", {
                "domain": 1, "run": 1, "fid": "reboot", "target": 1,
                "target_run": 2, "result": 0, "state": "restarted"},
             "its management lines"),
            ("an unknown key", {"restarted": 1, "by": 1, "x": 1},
             "its management lines")):
        found = row_form(dict(rows["t-resume-states"], mgmt=[entry]), bits)
        check(f"a management line's form, {name}", any(
            text in finding for finding in found), found)
    refuses("a row without lines that calls", lambda: plain_requests(dict(
        rows["r15-3"], steps={"0": "S1,C0:1=0,E", "1": "N1,R/E"})),
        "without the row's management lines")
    base = fixture_base()
    made = mgmt_rows(base["mgmt"]["1"][0], scripted("N1,R/N2,R/E"), 2)
    check("management rows", [(m["run"], m["seq"], m["target_run"]) for m
                              in made] == [(1, 1, 2), (2, 1, 3)] and
          made[1]["line"]["template"].startswith(
              "BE_MVP:MGMT hart=2 domain=1 run=2 seq=1 ") and
          "target_run=3" in made[1]["line"]["template"] and re.fullmatch(
              made[1]["line"]["regex"], made[1]["line"]["template"].replace(
                  "<T>", "0x1")))
    check("management rows, warm", mgmt_rows(base["mgmt"]["1"][0], rows[
        "r15-4"], 1)[0]["line"]["template"].count(" type=warm ") == 1)
    line = detail_line({"fail": "restart", "register": "stop"})
    check("a register's DETAIL line", line["template"] ==
          "BE_MVP:DETAIL domain=1 hart=2 register=stop wanted=<X> "
          "readback=<X>" and re.fullmatch(line["regex"], line[
              "template"].replace("<X>", "0x1f")))
    check("the controls' DETAIL line", detail_line({"fail": "controls"})[
        "template"].endswith("sie=<X> henvcfg=<X>"))
    check("an exit class's DETAIL", detail_line({
        "fail": "guest-page-fault", "domain": 1, "run": 2}) is None)
    for steps, index, want in (
            ("N4,T3:0=-3,T1:2=-3,E", -1, {"exact": 2}),
            ("N4,T1:1,E", -1, {"min": 0, "max": 1}),
            ("T3:0=-3/N1,E", -1, {"exact": 0}),
            ("T3:0=-3,N1,R/E", 0, {"exact": 1}),
            ("N1,R/T1:1,N1,X/E", 1, {"min": 0, "max": 1}),
            ("C2=-2,T1:1=0,E", -1, {"exact": 1}),
            ("C1:1=-3,T1:1,E", -1, {"min": 1, "max": 2})):
        check(f"the refused counter, {steps}, list {index}", refused_rule(
            steps, index) == want, refused_rule(steps, index))

    def made_for(name, the_base=None):
        return expect_document(the_base or fixture_base(), rows[name],
                               {"aa" * 32: "bb" * 32})
    warm = made_for("r15-4")
    shut = [entry for entry in warm["domain_control_lines"]["1"]
            if entry["template"].startswith(SHUTDOWN_HEAD)][0]
    check("a pass row's expectation", warm["image"] == "r15-4" and warm[
        "outcome"] == {"pass": True} and warm["log"]["run"] == "complete"
        and warm["scenario_sha256"] == "bb" * 32 and warm["control_lines"][
            0]["template"] == f"{FIXTURE_BLOCKS}0x{TEST_BUDGET:x}"
        and warm["domains"][1]["bootargs"] == "console=hvc0 reboot=w -- "
        "be.role=r1 be.steps=N1,R/W1000,E" and KERNEL + warm["domains"][1][
            "bootargs"] in warm["domain_lines"]["1"] and warm["log"][
                "ranges"][3]["source"] ==
        "gen/restart/tests/r15-4/mvp-guest-g1.dtb" and "boundary" in warm
        and warm["restart_test"] == {"row": "r15-4", "switches": [],
                                     "refused": {"0": [], "1": [{
                                         "exact": 0}]}})
    check("a pass row's own reboots", [(m["run"], m["type"], m["seq"]) for
                                       m in warm["mgmt"]["1"]] == [
        (1, "warm", 1)] and warm["sbi_derived"]["mgmt"] == {
            "0": {"exact": 0}, "1": {"exact": 0}})
    check("a pass row's refused counter", warm["counters"]["refused"] == {
        "0": {"exact": 0}, "1": {"exact": 0}} and " refused=0 " in shut[
            "template"] and re.fullmatch(shut["regex"], shut[
                "template"].replace("<N>", "5")))
    called = expect_document(fixture_base(), dict(rows["r15-4"], steps=dict(
        rows["r15-4"]["steps"], **{"1": "T3:0=-3,N1,R/E"})),
        {"aa" * 32: "bb" * 32})
    check("an earlier run's refused counter, in the mark", called[
        "restart_test"]["refused"] == {"0": [], "1": [{"exact": 1}]} and
        called["counters"]["refused"]["1"] == {"exact": 0})
    eight = made_for("r15-8")
    shut = [entry for entry in eight["domain_control_lines"]["1"]
            if entry["template"].startswith(SHUTDOWN_HEAD)][0]
    check("refused calls counted", eight["counters"]["refused"]["1"] == {
        "exact": 2} and " refused=2 " in shut["template"])
    ranged = made_for("r15-2")
    shut = [entry for entry in ranged["domain_control_lines"]["1"]
            if entry["template"].startswith(SHUTDOWN_HEAD)][0]
    check("a failure's expectation", ranged["outcome"] == {
        "fail": "guest-failure", "after": "BE_MVP:10", "prefix_domains": [
            0, 1], "domain": 1} and ranged["log"]["run"] ==
        "post-launch-failure" and ranged["mgmt"]["1"] == [] and ranged[
            "counters"]["refused"]["1"] == {"min": 0, "max": 1} and
        " refused=<N> " in shut["template"] and re.fullmatch(shut[
            "regex"], shut["template"].replace("<N>", "1")))
    canary = made_for("t-canary")
    check("a restart failure's DETAIL", canary["outcome"]["detail_lines"]
          == [detail_line(rows["t-canary"]["ends"][0])])
    # The review of 2027-01-01: a register's values, where the row gives
    # them, in its DETAIL; c-vstip-stuck's against the line that its
    # image printed (VSTIP, 0x40, where hip wants none), and not its
    # wanted and readback swapped.
    stuck = "BE_MVP:DETAIL domain=1 hart=2 register=hip wanted=0x0 " \
        "readback=0x40"
    line = made_for("c-vstip-stuck")["outcome"]["detail_lines"]
    check("a register's DETAIL with its values, c-vstip-stuck's", len(
        line) == 1 and line[0]["template"] == stuck and re.fullmatch(
            line[0]["regex"], stuck) and not re.fullmatch(
                line[0]["regex"], "BE_MVP:DETAIL domain=1 hart=2 "
                "register=hip wanted=0x40 readback=0x0") and not re.fullmatch(
                        line[0]["regex"], stuck.replace("hip", "hvip")),
          line)
    # c-files-odd's and c-files-sink's, the first file and its count, 0
    # and all ones, each against the line that its image printed, and
    # neither with the two rows' readbacks swapped; c-files-short's, hart
    # 2's illegal instruction, at its cause and on its hart alone.
    files = "BE_MVP:DETAIL domain=1 hart=2 register=files wanted=0x1 " \
        "readback="
    printed = {"c-files-odd": files + "0x0",
               "c-files-sink": files + "0xffffffffffffffff"}
    for name, other in (("c-files-odd", "c-files-sink"),
                        ("c-files-sink", "c-files-odd")):
        line = made_for(name)["outcome"]["detail_lines"]
        swapped = detail_line(dict(rows[name]["ends"][0], readback=rows[
            other]["ends"][0]["readback"]))
        check(f"a register's DETAIL with its values, {name}'s", len(
            line) == 1 and re.fullmatch(line[0]["regex"], printed[
                name]) and not re.fullmatch(line[0]["regex"], printed[
                    other]) and not re.fullmatch(swapped["regex"], printed[
                        name]), line)
    short = ("BE_MVP:DETAIL domain=1 hart=2 cause=0x2 pc=0x10200a4a0 "
             "tval=0x25101073 htval=0x0 htinst=0x0 spvp=1 "
             "vsatp=0x8000100000080991")
    line = made_for("c-files-short")["outcome"]["detail_lines"]
    check("an exception's DETAIL at its cause, c-files-short's", len(
        line) == 1 and re.fullmatch(line[0]["regex"], short) and not any(
            re.fullmatch(line[0]["regex"], short.replace(old, new))
            for old, new in (("cause=0x2", "cause=0x5"),
                             ("hart=2", "hart=1"), ("spvp=1", "spvp=2"),
                             (" vsatp=", " exits=0x0 vsatp="))), line)
    later = made_for("c-canary")
    check("a failure in run 2", [m["run"] for m in later["mgmt"]["1"]] ==
          [1] and later["sbi_derived"]["mgmt"]["1"] == {"exact": 0})
    failed = {"run": "post-launch-failure", "terminal": "before-fail"}
    check("two ends' outcomes, the first the top level's", later[
        "restart_test"]["outcomes"] == [
            {"outcome": later["outcome"], "log": failed},
            {"outcome": {"fail": "run-timeout", "after": "BE_MVP:10",
                         "prefix_domains": [0, 1], "run_budget_ticks":
                         f"0x{TEST_BUDGET:x}"}, "log": failed}] and
          "outcomes" not in made_for("t-canary")["restart_test"])
    check("the off copy's row", "boundary" not in made_for(
        "t-seed-vssip-off") and made_for("c-log-off")["restart_test"][
            "capture"] == ["launch-register"])
    own, peer, off = (made_for(name) for name in (
        "t-store-own", "t-store-peer", "c-store-peer-off"))
    check("a hooked row's expectation: its hook, and its hart's M-mode "
          "counts of its stores", own["breach"] == {"domain": 1, "hart": 2}
          and own["boundary"]["counts"] == {"2": {"pmp_faults": 2}} and
          peer["breach"] == {"domain": 0, "hart": 1} and peer["boundary"][
              "counts"] == {"1": {"pmp_faults": 2}}, own.get("breach"))
    check("a hooked -off row's expectation: its hook, no boundary", off[
        "breach"] == {"domain": 0, "hart": 1} and "boundary" not in off and
        off["outcome"]["detail_lines"] == [detail_line(rows[
            "c-store-peer-off"]["ends"][0])])
    stores, stores_off = (made_for(name) for name in (
        "h-g1-stores", "h-g1-stores-off"))
    check("row 16's hooked rows: their table, and its ten stores' M-mode "
          "counts", stores["breach"] == {"domain": 1, "hart": 2,
                                         "declaration": "breach"} and
          stores["boundary"]["counts"] == {"2": {"pmp_faults": 10}} and
          stores_off["breach"] == stores["breach"] and "boundary" not in
          stores_off, stores.get("breach"))
    check("row 16's ends, a refusal of a record by its VS domain", [
        made_for(name)["outcome"] for name in ("h-g1-fake", "h-c-unbound")]
          == [{"fail": "ring", "after": "BE_MVP:10", "prefix_domains": [
              0, 1], "domain": 1}, {"fail": "tick", "after": "BE_MVP:10",
                                    "prefix_domains": [0, 1], "domain": 1}])
    check("the order first's ends, its control's with its DETAIL's cause",
          made_for("c-order-first")["outcome"] == dict(
              HOLD_END, after="BE_MVP:10", prefix_domains=[0, 1],
              cause=HOLD_CAUSE, detail="domain") and made_for(
                  "t-order-first")["outcome"] == {"pass": True})
    check("an unhooked row's expectation has no hook", "breach" not in
          made_for("t-canary") and "counts" not in made_for("t-canary")[
              "boundary"])
    bare = fixture_base()
    del bare["restart"]
    refuses("an expectation not restart's", lambda: made_for("r15-3", bare),
            "not a restart expectation")
    bare = fixture_base()
    bare["domain_lines"]["1"].pop()
    refuses("a base without the command line", lambda: made_for(
        "r15-3", bare), "command line once")
    bare = fixture_base()
    bare["mgmt"]["1"] = []
    refuses("a base without a reboot", lambda: made_for("r15-3", bare),
            "no own reboot of VS domain 1")
    # M18-3b's rows take the base's first own reboot of VS domain 1 in any
    # run (the chain's is in its second), and make it each row's run's.
    bare = fixture_base()
    bare["mgmt"]["1"] = [mgmt_line(2, {
        "domain": 1, "run": 2, "fid": "reboot", "target_run": 3,
        "result": 0, "state": "restarted"}, 1, "cold")]
    first = made_for("r15-3", bare)["mgmt"]["1"]
    check("a base's first own reboot in its run 2", [
        (m["run"], m["target_run"]) for m in first] == [(1, 2)] and
        " run=1 seq=1 " in first[0]["line"]["template"] and
        " target_run=2 " in first[0]["line"]["template"])
    # M18-3c: a row's declared lines, in the expectation's form.
    ended = made_for("t-grant-terminate")
    want = ("BE_MVP:MGMT hart=1 domain=0 run=1 seq=1 fid=pause target=1 "
            "target_run=1 result=-4 target_state=- ticks=<T> service=<T>")
    killed = [entry for entry in ended["domain_control_lines"]["1"]
              if "TERMINATED" in entry["template"]]
    check("a declared row's expectation", ended["mgmt"]["1"] == [] and [
        m["line"]["template"] for m in ended["mgmt"]["0"]][0] == want and
        re.fullmatch(ended["mgmt"]["0"][0]["line"]["regex"], want.replace(
            "<T>", "0x1f")) and [m["seq"] for m in ended["mgmt"]["0"]] == [
                1, 2, 3, 4] and ended["sbi_derived"]["mgmt"] == {
                    "0": {"exact": 4}, "1": {"exact": 0}})
    check("a VS domain whose last run another terminates", len(killed) == 1
          and killed[0]["template"] == "BE_MVP:12 DOMAIN_TERMINATED hart=2 "
          f"domain=1 by=0 exits=<N> sha256={'dd' * 32} ticks=<T>" and
          re.fullmatch(killed[0]["regex"], killed[0]["template"].replace(
              "<N>", "9").replace("<T>", "0x1")) and not any(
                  entry["template"].startswith(SHUTDOWN_HEAD) for entry in
                  ended["domain_control_lines"]["1"]))
    held = made_for("c-involved")
    check("a declared row's reboot", [m["line"]["template"] for m in held[
        "mgmt"]["1"]] == ["BE_MVP:MGMT hart=2 domain=1 run=1 seq=1 "
                          "fid=reboot type=cold target=1 target_run=1 "
                          "result=-10 target_state=pending ticks=<T> "
                          "service=<T>"] and held["sbi_derived"]["mgmt"] ==
          {"0": {"exact": 2}, "1": {"exact": 1}})
    check("a declared row's order, by requester", [m["seq"] for m in
                                                   made_for(
        "t-pending-pause")["mgmt"]["0"]] == [2, 1, 3])

    def facts(name):
        row = rows[name] if name else None
        made = Facts(made_for(name) if name else fixture_chain(), layout,
                     restart, row, IMAGE_BYTES, TREE_BYTES)
        made.vector = FIXTURE_VECTOR
        return made
    refuses("a mark not the row's", lambda: Facts(
        made_for("t-canary"), layout, restart, rows["c-canary"]), "mark")
    refuses("a row without its mark", lambda: Facts(
        fixture_base(), layout, restart, rows["c-canary"]), "mark")
    # The dtb command, by stand-ins of the tool lock's dtc: each decompiles
    # a blob to its bytes before the first NUL, and compiles a source to
    # its bytes padded to -S (a byte past it if the source is as long);
    # the lossy one decompiles with a line more.
    for name, more in (("dtc", ""), ("dtc-lossy", " + '// lossy\\n'")):
        (work / name).write_text(
            f"#!{sys.executable} -IB\nimport sys\n"
            "data, argv = sys.stdin.buffer.read(), sys.argv\n"
            "if argv[argv.index('-I') + 1] == 'dtb':\n"
            f"    sys.stdout.write(data.split(bytes(1))[0].decode(){more})\n"
            "else:\n    size = int(argv[argv.index('-S') + 1])\n"
            "    sys.stdout.buffer.write(data + bytes(max(size - len(data), "
            "1)))\n", encoding="ascii")
        (work / name).chmod(0o755)
    source = ('/dts-v1/;\n\n/ {\n\tbootargs = "console=hvc0 -- be.role=r1 '
              'be.steps=N1,E";\n};\n')

    def tree(name, text=source, size=0x100, dtc="dtc"):
        (work / "pinned.dtb").write_bytes(text.encode() + bytes(
            size - len(text)))
        build_tree(argparse.Namespace(
            pinned=str(work / "pinned.dtb"), dtc=str(work / dtc),
            out=str(work / "row.dtb"), domain=1), rows[name])
        return (work / "row.dtb").read_bytes()
    for name, args in (("t-canary", "console=hvc0 -- be.role=r1 "
                        "be.steps=K,M,N1,R/W1000,E"),
                       ("r15-4", "console=hvc0 reboot=w -- be.role=r1 "
                        "be.steps=N1,R/W1000,E")):
        made = tree(name)
        check(f"the dtb command, {name}", len(made) == 0x100 and made.split(
            bytes(1))[0].decode() == source.replace(
                "console=hvc0 -- be.role=r1 be.steps=N1,E", args), made)
    refuses("the dtb command, a tree past the pinned size", lambda: tree(
        "t-canary", size=len(source) + 1), "does not decompile")
    refuses("the dtb command, a source that does not come back", lambda:
            tree("t-canary", dtc="dtc-lossy"), "does not decompile")
    refuses("the dtb command, a tree without bootargs", lambda: tree(
        "t-canary", source.replace("bootargs", "chosen")), "not one bootargs")
    canary = facts("t-canary")
    dump_at = layout["G1_BLOCK_HPA"] + layout["BLOCK_STATE_OFFSET"] + \
        restart["RESTART_DUMP_OFFSET"]
    check("a row's saves", canary.saves() == {
        "window": (0x114000000, 0x10000), "request": (0x118000000, 0x1000),
        "response": (0x118001000, 0x1000), "dump": (dump_at, 552),
        "copy": (0x108c00000, 0x1000)})
    names = [item["csr"] for item in canary.words()["csrs"]]
    check("a start row reads the dump's CSRs by name", names == list(
        DUMP_CSRS) and {item["name"] for item in canary.words()["csrs"]} ==
        {f"h2-{name}" for name in DUMP_CSRS})
    check("an off copy's start row reads those that its dump holds", [
        item["csr"] for item in facts("t-seed-vssip-off").words()["csrs"]] ==
        [name for name in DUMP_CSRS if name not in OFF_ABSENT])
    words = facts("t-fail-reset").words()
    check("a row's words", words["csrs"] == [{
        "name": "h2-vsatp", "hart": 2, "csr": "vsatp", "class": "readable"}]
        and words["saves"] == [{"name": "window", "address": "0x114000000",
                                "bytes": 0x10000}])
    check("restart's own words", facts(None).words() == {
        "schema": WORDS_SCHEMA, "words": [], "devices": [], "ranges": [],
        "events": [], "csrs": [], "saves": []})

    def window(image=IMAGE_BYTES, tree=TREE_BYTES, at=None, value=0):
        data = bytearray(0x10000)
        data[0x1000:0x1080], data[0x8000:0x8040] = image, tree
        if at is not None:
            data[at:at + len(value)] = value
        return bytes(data)
    tag = struct.pack("<Q", CANARY << 32 | 7)
    seeded = bytearray(IMAGE_BYTES)
    seeded[COPY_SEED] ^= 0xff
    for how, data, finds in (
            ("placed", window(), False),
            ("placed", window(at=0x20, value=b"\x01"), True),
            ("placed", window(tree=bytes(0x40)), True),
            ("canary", window(at=0x4000, value=tag), False),
            ("canary", window(), True),
            ("canary", window(at=0x4001, value=tag), True),
            ("canary", window(image=tag * 16), True),
            ("placed-or-zero", window(), False),
            ("placed-or-zero", window(bytes(0x80), bytes(0x40)), False),
            ("placed-or-zero", window(bytes(0x40) + IMAGE_BYTES[0x40:]),
             True),
            ("placed-or-zero", window(at=0xff00, value=b"\x01"), True),
            ("image-byte", window(bytes(seeded)), False),
            ("image-byte", window(), True)):
        found = window_findings(canary, how, data)
        check(f"the window, {how}, {'finding' if finds else 'clean'}",
              bool(found) == finds, found)
    short = Facts(made_for("t-canary"), layout, restart, rows["t-canary"],
                  IMAGE_BYTES[1:], TREE_BYTES)
    refuses("a placed range not the build's length", lambda:
            window_findings(short, "placed", window()), "length")
    request = [STAGE << 32 | 2] + [REQUEST << 32 | n for n in range(1, 512)]
    for name, how, data, finds in (
            ("response", "zero", bytes(0x1000), False),
            ("response", "zero", struct.pack("<Q", 1) + bytes(0xff8), True),
            ("request", "kept", struct.pack("<512Q", *request), False),
            ("request", "kept", struct.pack("<512Q", STAGE << 32 | 3,
                                            *request[1:]), True),
            ("request", "kept", struct.pack("<512Q", *request[:5], 0,
                                            *request[6:]), True)):
        found = page_findings(canary, name, how, data)
        check(f"the {name} page, {'finding' if finds else 'clean'}",
              bool(found) == finds, found)
    # M18-3d: the response page as VS domain 1's earlier run left it
    # (t-canary's scripts: its list 1, K,M,N1,R, read stage 1).
    earlier = [ACK << 32 | 1, INTENT << 32 | 0x101] + [
        RESPONSE << 32 | n for n in range(2, 512)]
    for name, words, finds in (
            ("its run's words", earlier, False),
            ("zero, as step 4 leaves it", [0] * 512, True),
            ("its ack of a stage that no S writes", [
                ACK << 32 | 3] + earlier[1:], True),
            ("its ack of stage 2, whose list has no N and no K", [
                ACK << 32 | 2] + earlier[1:], True),
            ("an intent of a kind not its list's", earlier[:1] + [
                INTENT << 32 | 0x201] + earlier[2:], True),
            ("a response word missing", earlier[:9] + [0] + earlier[10:],
             True)):
        found = page_findings(canary, "response", "earlier", struct.pack(
            "<512Q", *words))
        check(f"the response page earlier, {name}", bool(found) == finds,
              found)
    check("the response page zero, its earlier run's words", page_findings(
        canary, "response", "zero", struct.pack("<512Q", *earlier)) != [])

    # Lists that tell the ack's rule and the K rule apart: VS domain 1's
    # list 2, N1,R, has no K; in First no S writes stage 2.
    class Second:
        row = {"steps": {"0": "K,S1,A1,I1,S2,A2,E", "1": "K,M,N1,R/N1,R"}}

    class First:
        row = {"steps": {"0": "K,S1,A1,I1,E", "1": "K,M,N1,R/N1,R"}}
    second = [ACK << 32 | 2, INTENT << 32 | 0x102] + [0] * 510
    for name, which, words, finds in (
            ("stage 2's run, its words", Second, second, False),
            ("stage 2's run, response words without its list's K", Second,
             second[:2] + earlier[2:], True),
            ("an ack of a stage that no S of the script writes", First,
             second, True)):
        found = page_findings(which, "response", "earlier", struct.pack(
            "<512Q", *words))
        check(f"the response page earlier, {name}", bool(found) == finds,
              found)
    plain = facts("t-seed-vssip")
    check("the request page without K", not page_findings(
        plain, "request", "kept", struct.pack("<Q", STAGE << 32 | 1) +
        bytes(0xff8)) and page_findings(plain, "request", "kept",
                                        struct.pack("<512Q", *request)))
    absent = restart["RESTART_DUMP_ABSENT"]

    ready = FIXTURE_READY.replace("<h>", "0xb15d")
    console_ready = f"BE_MVP:09 HART_READY hart=1 domain=0 hgatp=0x1 " \
        f"hstatus_controls=0x180 hedeleg=0xb15c hideleg=0x40 \n{ready}\n"
    start = {"sstatus": XL64, "sie": 0x22, "stvec": FIXTURE_VECTOR,
             "sscratch": layout["G1_BLOCK_HPA"] +
             layout["BLOCK_STACK_TOP_OFFSET"], "hstatus": XL64 | 0x180,
             "hedeleg": 0xb15d, "hideleg": VSSIP | VSTIP, "hcounteren": 2,
             "henvcfg": 1 << 63, "hgatp": 0x8000200000102030,
             "vsstatus": XL64, "vstimecmp": (1 << 64) - 1}

    def dump(is_off=False, files=None, **values):
        csr = dict.fromkeys(DUMP_CSRS, 0)
        csr.update(start)
        if is_off:
            csr.update(dict.fromkeys(OFF_ABSENT, absent))
        csr.update(values)
        files = files or [[absent if is_off else 0] * 4] * 7
        return struct.pack("<69Q", restart["RESTART_DUMP_MAGIC"], *[
            csr[name] for name in DUMP_CSRS], *[w for f in files for w in f])
    # The CSRs set apart, by name here, so that the values expected below
    # do not follow APART.
    apart = ("stimecmp", "sip")
    check("the CSRs set apart, stimecmp and sip", APART == apart, APART)
    first = first_entry(plain, console_ready)
    check("the first entry's values", first == dict(dict.fromkeys(
        DUMP_CSRS, 0), **start, **dict.fromkeys(apart)), first)
    check("hedeleg, the first entry's readback on its own hart", first_entry(
        plain, console_ready.replace("hedeleg=0xb15d", "hedeleg=0xb15c"))[
            "hedeleg"] == 0xb15c)
    off = facts("t-seed-vssip-off")
    check("the dump at start", not dump_findings(plain, "start", dump(),
                                                 first))
    check("the off copy's dump at start", not dump_findings(
        off, "start", dump(True), first))
    check("the dump at start, stimecmp and sip apart", not dump_findings(
        plain, "start", dump(stimecmp=5, sip=VSTIP | 2), first))
    # 4.2's matrix: the earlier run's VS-level values, its scounteren,
    # and each other CSR at a value not the first entry's: every CSR of
    # the dump not set apart, each by a case of its own.
    cases = (
        ("vsepc", 0xffffffff80001234), ("vstvec", 0xffffffff80002000),
        ("vsscratch", 0xff60000000a00000), ("scounteren", 2),
        ("senvcfg", 0x80), ("vsatp", 1 << 63 | 0x80000),
        ("vstimecmp", 5), ("vsip", 0x20), ("hip", VSTIP), ("hvip", VSSIP),
        ("hideleg", VSSIP | VSTIP | 1 << 10), ("hie", VSTIP),
        ("hgeie", 2), ("hgeip", 2), ("htinst", 0x3002),
        ("hstatus", XL64 | 0x180 | 1 << 12),
        ("hstatus", XL64 | 0x180 | 1 << 6), ("stvec", FIXTURE_VECTOR + 4),
        ("sscratch", 0), ("hedeleg", 0xb15c), ("sstatus", XL64 | 2),
        ("hgatp", 0), ("henvcfg", 0), ("hcounteren", 7),
        ("hstateen0", 1 << 58), ("vsiselect", 0x70), ("hvien", LOCAL13),
        ("sstateen0", 1), ("sie", 0x2), ("sepc", 0xffffffff80001238),
        ("scause", 10), ("stval", 0x84000000), ("satp", 1 << 63 | 0x102000),
        ("htimedelta", 0x1000), ("htval", 0x21000000),
        ("vsstatus", XL64 | 2), ("vsie", 0x222),
        ("vscause", 1 << 63 | 5), ("vstval", 0x1000))
    check("a dump case for each CSR not set apart", {
        name for name, _ in cases} == set(DUMP_CSRS) - set(apart) and len(
            DUMP_CSRS) == 40, sorted(set(DUMP_CSRS) - {
                name for name, _ in cases} - set(apart)))
    for name, value in cases:
        found = dump_findings(plain, "start", dump(**{name: value}), first)
        want = first[name]
        check(f"the dump, {name} 0x{value:x}", want is not None and found == [
            f"dump: {name} 0x{value:x}, not its start value "
            f"0x{want:x}"], found)
    check("the dump, files", dump_findings(plain, "start", dump(
        files=[[0, 0, 0, 1]] + [[0] * 4] * 6), first) == [
            "dump: files not at their start value"])
    for name in OFF_ABSENT:
        check(f"the off copy's dump, {name}", dump_findings(
            off, "start", dump(True, **{name: 0}), first) == [
                f"dump: {name} absent 0x0, not its start value 0x{absent:x}"])
    check("the off copy's dump, files", dump_findings(off, "start", dump(
        True, files=[[0] * 4] * 7), first) == [
            "dump: files absent not at their start value"])
    check("a dump not whole", dump_findings(plain, "start", bytes(552),
                                            first) ==
          ["dump: no magic (not whole)"])
    refuses("a dump's length", lambda: dump_findings(plain, "start",
                                                     bytes(8)), "length")
    refuses("no READY line of the hart", lambda: first_entry(
        plain, console_ready.replace("hart=2", "hart=3")), "0 READY lines")
    refuses("two READY lines of the hart", lambda: first_entry(
        plain, console_ready + ready + "\n"), "2 READY lines")
    lacking = Facts(made_for("t-seed-vssip"), layout, restart, rows[
        "t-seed-vssip"])
    lacking.vector = FIXTURE_VECTOR
    lacking.expect["control_lines"] = lacking.expect["control_lines"][:1]
    refuses("an expectation without the READY line", lambda: first_entry(
        lacking, console_ready), "not one READY line")
    refuses("a start row without the monitor's ELF", lambda: first_entry(
        Facts(made_for("t-seed-vssip"), layout, restart, rows[
            "t-seed-vssip"]), console_ready), "monitor's ELF")

    def record_of(data, **values):
        csr = dict(zip(DUMP_CSRS, words_of(data)[1:]))
        csr.update(values)
        return {"result": {"verdict": "PASS"}, "csrs": [
            {"name": f"h2-{name}", "hart": 2, "csr": name,
             "value": f"0x{value:016x}"} for name, value in csr.items()]}
    data = dump()
    check("the oracle's reads, the dump's", not read_findings(
        canary, record_of(data), data))
    check("the oracle's reads, stimecmp and sip apart", not read_findings(
        canary, record_of(data, stimecmp=7, sip=VSTIP), data))
    dumped = dict(zip(DUMP_CSRS, words_of(data)[1:]))
    for name in DUMP_CSRS:
        if name in apart:
            continue
        # hvip by a bit of its own: bit 0 is none of them.
        value = dumped[name] ^ (VSSIP if name == "hvip" else 1)
        found = read_findings(canary, record_of(data, **{name: value}),
                              data)
        check(f"an oracle read not the dump's, {name}", found == [
            f"oracle: {name} 0x{value:016x}, the dump's "
            f"0x{dumped[name]:x}"], found)
    # hvip by its own bits alone, on both sides. An M-level IPI
    # pending at a read (MEIP 0x800 under AIA, MSIP 0x8 under the PLIC),
    # which QEMU's read of hvip carries, is no finding; a bit of its own,
    # and with AIA one of 13 to 63, is. The off copy's machines have no
    # AIA.
    off_data, raised = dump(True), (0x800, 0x8)
    for name, held, judged in [
            (f"the oracle's read 0x{bit:x}", True, lambda bit=bit:
             read_findings(canary, record_of(data, hvip=bit), data))
            for bit in raised] + [
            (f"the dump's word 0x{bit:x}", True, lambda bit=bit:
             read_findings(canary, record_of(dump(hvip=bit), hvip=0), dump(
                 hvip=bit)) + dump_findings(plain, "start", dump(hvip=bit),
                                            first)) for bit in raised] + [
            ("the off copy's, MEIP and bit 13", True, lambda: read_findings(
                off, record_of(off_data, hvip=0x800 | LOCAL13), off_data) +
             dump_findings(off, "start", dump(True, hvip=LOCAL13), first)),
            ("the oracle's read, VSEIP", False, lambda: read_findings(
                canary, record_of(data, hvip=1 << 10), data)),
            ("the oracle's read, bit 13 with AIA", False, lambda:
             read_findings(canary, record_of(data, hvip=LOCAL13), data)),
            ("the dump's word, bit 13 with AIA", False, lambda: dump_findings(
                plain, "start", dump(hvip=LOCAL13), first))]:
        found = judged()
        check(f"hvip's own bits, {name}", not found if held else bool(found),
              found)
    record = record_of(data)
    record["csrs"].pop()
    check("an oracle read missing", read_findings(canary, record, data) ==
          ["oracle: 0 reads of vsiselect"])
    record = record_of(data)
    record["csrs"].append(record["csrs"][0])
    check("an oracle read twice", read_findings(canary, record, data) ==
          ["oracle: 2 reads of sstatus"])
    check("no reads judged against a dump not whole", not read_findings(
        canary, {"csrs": []}, bytes(552)))
    copy = bytearray(0x1000)
    copy[:0x80], copy[0x800:0x840] = IMAGE_BYTES, TREE_BYTES
    check("the copy, the build's", not copy_findings(canary, bytes(copy)))
    for at in (COPY_SEED, 0x810, 0x900):
        changed = bytearray(copy)
        changed[at] ^= 1
        check(f"the copy, a byte at 0x{at:x}", copy_findings(
            canary, bytes(changed)) == [
                f"copy: 1 of 4096 bytes not the build's Image and tree, the "
                f"first at offset 0x{at:x}"])
    refuses("a copy's length", lambda: copy_findings(canary, bytes(8)),
            "length")
    tool = reference_tool()
    (work / "monitor.elf").write_bytes(tool.fake_elf([], {
        "be_mvp_trap_vector": FIXTURE_VECTOR}))
    check("the trap vector, by the monitor's ELF", trap_vector(
        work / "monitor.elf") == FIXTURE_VECTOR)
    (work / "other.elf").write_bytes(tool.fake_elf([], {"other": 1}))
    refuses("an ELF without the trap vector", lambda: trap_vector(
        work / "other.elf"), "no symbol")
    for how, values in (("seeded-hvip", {"hvip": VSSIP}),
                        ("seeded-hvien", {"hvien": LOCAL13}),
                        ("seeded-files", {"files": [[1, 0, 2, 2]] * 7}),
                        ("seeded-sstateen0", {"sstateen0": 1})):
        check(f"the dump, {how}", not dump_findings(plain, how, dump(
            **values)) and dump_findings(plain, how, dump()) == [
                f"dump: {how[7:]} not as seeded"])
    check("the dump, files seeded but one", dump_findings(
        plain, "seeded-files", dump(files=[[1, 0, 2, 2]] * 6 + [
            [1, 0, 2, 0]])))

    def console(base, wrong=None):
        out = []
        for n, binding in enumerate(base["domains"]):
            steps = re.search(r" be\.steps=(\S+)", binding["bootargs"])
            digest = hashlib.sha256(steps.group(1).encode()).hexdigest()
            if n != wrong:
                out.append(f"{binding['prefix']}[    1.0] MVPINIT 22 RESTART "
                           f"script lists=2 steps=3 sha256={digest[:16]}")
        out.append("BE_MVP_G1: MVPINIT 22 RESTART stage read=1 word="
                   "0x4245535400000001 count=0 time=1")
        return "\n".join(out) + "\n"
    own = fixture_chain()
    text = fixture_console(own)

    def joined(lines):
        return "\n".join(lines) + "\n"
    found = judge(facts(None), {}, {}, joined(text))
    check("restart's own run", not found, found)
    check("a script line missing", judge(facts(None), {}, {}, joined(
        line for line in text if not line.startswith(
            "BE_MVP_G1: [    1.0]"))) == ["G1: script lines none, not its "
                                          "tree's " + hashlib.sha256(
                                              b"N1,R/E").hexdigest()[:16]])
    check("a script line not its tree's", script_findings(own, console(
        own).replace(hashlib.sha256(b"N1,R/E").hexdigest()[:16],
                     "0" * 16)) != [])
    for name, change in (
            ("a reboot's type", lambda b: b["mgmt"]["1"][0].update(
                type="warm")),
            ("a reboot more", lambda b: b["mgmt"]["1"].append(dict(b[
                "mgmt"]["1"][0], run=2, target_run=3))),
            ("VS domain 0's row more", lambda b: b["mgmt"]["0"].append(
                dict(b["mgmt"]["0"][0], seq=5))),
            ("VS domain 0's row's result", lambda b: b["mgmt"]["0"][
                1].update(result=-4)),
            ("VS domain 0's script with a call more", lambda b: b[
                "domains"][0].update(bootargs=b["domains"][0][
                    "bootargs"].replace("S1,", "C1:1=0,S1,"))),
            ("a hold that no restart ends", lambda b: (b["domains"][
                1].update(bootargs=b["domains"][1]["bootargs"].replace(
                    "N1,R/E", "H/E")), b["mgmt"].update({"1": []})))):
        other = fixture_chain()
        change(other)
        check(f"the chain, {name}", chain_findings(other), other["mgmt"])
    check("the chain, its rows", not chain_findings(own))

    def mutated(name, change, want):
        lines = list(text)
        change(lines)
        found = judge(facts(None), {}, {}, joined(lines))
        check(f"restart's own run, {name}", any(want in finding
                                                for finding in found), found)

    def at(lines, head, nth=0):
        return [n for n, line in enumerate(lines) if line.startswith(
            head)][nth]

    def swap(lines, first, second):
        lines[first], lines[second] = lines[second], lines[first]
    for name, change, want in (
            ("a transition after its line", lambda ls: swap(
                ls, at(ls, "BE_MVP:12 DOMAIN_PAUSED"),
                at(ls, "BE_MVP:12 DOMAIN_PAUSED") + 1), "order: "),
            ("a DOMAIN_RESTARTED missing", lambda ls: ls.pop(at(
                ls, "BE_MVP:12 DOMAIN_RESTARTED")), "order: "),
            ("a transition of another kind", lambda ls: ls.__setitem__(at(
                ls, "BE_MVP:12 DOMAIN_PAUSED"), ls[at(
                    ls, "BE_MVP:12 DOMAIN_PAUSED")].replace("PAUSED",
                                                             "RESUMED")),
             "order: "),
            ("a transition by another requester", lambda ls: ls.__setitem__(
                at(ls, "BE_MVP:12 DOMAIN_PAUSED"), ls[at(
                    ls, "BE_MVP:12 DOMAIN_PAUSED")].replace("by=0", "by=1")),
             "order: "),
            ("a management line with another result", lambda ls:
             ls.__setitem__(at(ls, "BE_MVP:MGMT"), ls[at(
                 ls, "BE_MVP:MGMT")].replace("result=0", "result=-10")),
             "order: "),
            ("a management line more", lambda ls: ls.insert(-1, ls[at(
                ls, "BE_MVP:MGMT")]), "order: "),
            ("a DONE not as its step expects", lambda ls: ls.__setitem__(
                at(ls, "BE_MVP_G0: MVPINIT 23 DONE"), ls[at(
                    ls, "BE_MVP_G0: MVPINIT 23 DONE")].replace(
                        "ok=1", "ok=0")), "not as its step expects"),
            ("a beat's count skipped", lambda ls: ls.__setitem__(at(
                ls, "BE_MVP_G1: MVPINIT 22 RESTART beat", 1), ls[at(
                    ls, "BE_MVP_G1: MVPINIT 22 RESTART beat",
                    1)].replace("count=2", "count=5")),
             "beat count=5 after 1"),
            ("a stage not its list's", lambda ls: ls.__setitem__(-1, ls[
                -1].replace("read=2", "read=1")), "stages read [1], its "
             "list's [2]"),
            ("a call without its DONE", lambda ls: ls.pop(at(
                ls, "BE_MVP_G0: MVPINIT 23 DONE", 1)),
             "a call without its DONE (n=4)"),
            ("a stall", lambda ls: ls.append(
                "BE_MVP_G0: MVPINIT 22 RESTART stall n=5 want=ack "
                "value=0x0 count=0 time=1600"), "RESTART stall"),
            ("no beat at the first pause", lambda ls: ls.pop(at(
                ls, "BE_MVP_G1: MVPINIT 22 RESTART beat")), "chain: stage 1"),
            ("no beat between the first resume and stage 2", lambda ls:
             ls.pop(at(ls, "BE_MVP_G1: MVPINIT 22 RESTART beat", 1)),
             "chain: stage 1"),
            ("a line in stage 2's sleep", lambda ls: ls.insert(at(
                ls, "BE_MVP_G1: MVPINIT 22 RESTART ack") + 1,
                "BE_MVP_G1: MVPINIT 22 RESTART beat n=1 count=3 time=850"),
             "chain: stage 2, VS domain 1's line before"),
            ("a kernel line in stage 2's sleep", lambda ls: ls.insert(at(
                ls, "BE_MVP_G1: MVPINIT 22 RESTART ack") + 1,
                "BE_MVP_G1: [    2.000000] random: crng init done"),
             "chain: stage 2, VS domain 1's line before"),
            ("a hold line in stage 2's sleep", lambda ls: ls.insert(at(
                ls, "BE_MVP_G1: MVPINIT 22 RESTART ack") + 1,
                "BE_MVP_G1: MVPINIT 22 RESTART hold n=2 count=2 time=850"),
             "chain: stage 2, VS domain 1's line before"),
            # The window's far end: a line just before the resume.
            ("a line just before the second resume", lambda ls: ls.insert(
                at(ls, "BE_MVP:12 DOMAIN_RESUMED", 1),
                "BE_MVP_G1: MVPINIT 22 RESTART beat n=1 count=3 time=1150"),
             "chain: stage 2, VS domain 1's line before"),
            ("another line first after the second resume", lambda ls:
             ls.insert(at(ls, "BE_MVP_G1: MVPINIT 22 RESTART beat", 2),
                       "BE_MVP_G1: MVPINIT 22 RESTART hold n=2 count=2 "
                       "time=1250"), "chain: stage 2, VS domain 1's first"),
            ("its beat before the resume's call", lambda ls:
             ls.__setitem__(at(ls, "BE_MVP_G1: MVPINIT 22 RESTART beat", 2),
                            ls[at(ls, "BE_MVP_G1: MVPINIT 22 RESTART beat",
                                  2)].replace("time=1300", "time=1050")),
             "chain: stage 2, VS domain 1's first")):
        mutated(name, change, want)
    # Stages 7 to 11 (5.2, runs 5 and 6), VS domain 0's D of bit 63, each
    # met by a take after the notice of the restart that it waits for, a
    # notice read at its NOTICE line, which hart 0 prints from VS domain
    # 0's own ring; a DOMAIN_RESTARTED line, printed from VS domain 1's,
    # orders nothing.
    host = "BE_MVP_G0: MVPINIT "
    restarted = ("BE_MVP:12 DOMAIN_RESTARTED hart=2 domain=1 run={} by=1 "
                 "exits=30 dropped={} notices={} taken=0x1")
    told = ("BE_MVP:NOTICE hart=1 domain=0 run=1 from=1 from_run={} "
            "bits=0x8000000000000000 result=pending ticks=0x10 service=0x2")
    wanted = (f"{host}22 RESTART bits want=0x8000000000000000 "
              f"have=0x8000000000000000 n={{}} count=0 time={{}}")
    stages = [
        told.format(2), told.format(3), told.format(4),
        f"{host}23 CALL n=40 fid=5 target=0 bits=0x0 count=0 time=2000",
        f"{host}23 DONE n=40 fid=5 error=0 value=0x8000000000000000 "
        f"expect=0 ok=1 count=0 time=2010", wanted.format(41, 2020),
        restarted.format(5, "0x0", "g0"), told.format(5),
        f"{host}24 TAKE seq=2 time=3000 sip=0x2 error=0 "
        f"bits=0x8000000000000000", wanted.format(50, 3010),
        restarted.format(6, "0x80", "g0"), told.format(6),
        f"{host}24 TAKE seq=3 time=4000 sip=0x2 error=0 "
        f"bits=0x8000000000000000", wanted.format(58, 4010)]
    taking = {"steps": {"0": "S7,A7,C5=0,D0x8000000000000000,E",
                        "1": "N1,R/E"}}

    def bits_found(lines):
        return chain_bits(taking, events_of(own, joined(lines)))

    def since(run, runs):
        return (f"chain: VS domain 0's D of bit 63 for run {run}'s notice, "
                f"the notices of runs {runs} since the D before it")

    def met(run, takes, early):
        return (f"chain: VS domain 0's D of bit 63 for run {run}'s notice "
                f"met after {takes} takes of bit 63 since the D before it, "
                f"{early} of them before the notice; exactly one due, after "
                f"it")
    # The order that the place of a DOMAIN_RESTARTED line once passed: run
    # 4's notice received after the first take, which a later take then
    # meets, and run 5's after stage 9's D.
    late = (stages[:2] + stages[3:7] + stages[2:3] + stages[8:10] +
            stages[7:8] + stages[10:])
    for name, lines, want in (
            ("each D of bit 63 after its take", stages, []),
            ("stage 9's D met before run 5's notice", stages[:7] +
             stages[9:10] + stages[7:9] + stages[10:],
             [since(5, []), since(6, [5, 6])]),
            ("stage 9's D met after run 5's notice, before its take",
             stages[:7] + stages[8:9] + stages[7:8] + stages[9:],
             [met(5, 1, 1)]),
            ("a take of bit 63 before run 5's notice", stages[:7] +
             stages[8:9] + stages[7:], [met(5, 2, 1)]),
            ("a second take of bit 63 after run 5's notice", stages[:9] +
             stages[8:], [met(5, 2, 0)]),
            ("a take of bit 63 before the first take", stages[:3] +
             stages[8:9] + stages[3:], ["chain: stage 7, VS domain 0 took "
                                        "bit 63 before its first take"]),
            ("a take of bit 63 after the last D", stages + stages[12:13],
             ["chain: VS domain 0 took bit 63 after its last D of it"]),
            ("a notice of run 4 after the first take", late, [
                "chain: stage 7, VS domain 0's first take after the notices "
                "of runs [2, 3], not of runs 2 to 4", since(5, [4]),
                since(6, [5, 6])]),
            ("a second notice of run 4 before stage 9's D", stages[:7] +
             stages[2:3] + stages[7:], [since(5, [4, 5])]),
            ("no D of bit 63 at stage 11", stages[:-1], [
                "chain: stages 9 and 11, VS domain 0's D of bit 63 1 times; "
                "2 due", "chain: VS domain 0 took bit 63 after its last D of "
                "it"])):
        found = bits_found(lines)
        check(f"stages 7 to 11, {name}", found == want, found)
    check("stages 7 to 11, stage 7's D not after its take", any(
        "line after its first take" in finding for finding in bits_found(
            stages[:5] + stages[6:])))
    check("stages 7 to 11, the first take not bit 63", any(
        "first take" in finding for finding in bits_found(
            stages[:4] + [stages[4].replace("value=0x8000000000000000",
                                            "value=0x0")] + stages[5:])))
    check("stages 7 to 11, a script without a take", not chain_bits(
        {"steps": {"0": "S1,E", "1": "E"}}, []))
    # Each D's have=: the takes' bits less the earlier D's, VS domain by VS
    # domain and run by run; after the takes' last printed line, no
    # judgement.
    took = [f"{host}24 TAKE seq=1 time=10 sip=0x2 error=0 bits=0x3",
            f"{host}23 DONE n=2 fid=5 error=0 value=0x4 expect=0 ok=1 "
            f"count=0 time=20",
            f"{host}24 TAKE seq=2 time=30 sip=0x2 error=-1 bits=0x8",
            f"{host}22 RESTART bits want=0x1 have=0x7 n=3 count=0 time=40",
            f"{host}22 RESTART bits want=0x6 have=0x6 n=4 count=0 time=50"]
    for name, lines, want in (
            ("the takes' bits less the earlier D's", took, []),
            ("a have= of no take's", took[:4] + [took[4].replace(
                "have=0x6", "have=0xe")], [
                "G0 run 1: a D of 0x6 with have=0xe, not its takes' 0x6 less "
                "its earlier D's"]),
            ("a D's bits not cleared", took[:4] + [took[3].replace(
                "n=3", "n=5")], [
                "G0 run 1: a D of 0x1 with have=0x7, not its takes' 0x6 less "
                "its earlier D's"]),
            ("a D after the takes' lines stopped", took[:3] + [
                f"{host}22 RESTART takes printed=64"] + took[3:4], [
                "G0 run 1: a D of 0x1 after its takes' lines stopped, its "
                "have= not judged"])):
        found = have_findings(events_of(own, joined(lines)))
        check(f"a D's have=, {name}", found == want, found)
    # The chain and the D's on the run that the capture checker's fixture
    # holds (tests/fixtures/qemu-restart-gcc-m18.log, restart's own run),
    # and the review's edits of it: a TAKE of VS domain 0 holding bit 63
    # before run 5's notice, whose bit the first take cleared; a D's have=
    # 0x0; and a second take of bit 63 after run 5's notice.
    run = (HERE / "fixtures" / "qemu-restart-gcc-m18.log").read_text(
        encoding="utf-8").splitlines()
    chained = {"steps": {"0": "S7,A7,W1250,C5=0,D0x8000000000000000,E",
                         "1": "N1,R/E"}}

    def edited(number, old, new, copy=False):
        lines = list(run)
        require(old in lines[number - 1], f"the fixture's line {number}")
        if copy:
            lines.insert(number, lines[number - 1].replace(old, new))
        else:
            lines[number - 1] = lines[number - 1].replace(old, new)
        events = events_of(own, joined(lines))
        return chain_bits(chained, events) + have_findings(events)
    for name, found, want in (
            ("restart's own run", edited(700, "", ""), []),
            ("a TAKE of bit 63 before run 5's notice", edited(
                724, " bits=0x4", " bits=0x8000000000000004"), [
                "chain: VS domain 0's D of bit 63 for run 5's notice met "
                "after 2 takes of bit 63 since the D before it, 1 of them "
                "before the notice; exactly one due, after it",
                "G0 run 1: a D of 0xc with have=0xc, not its takes' "
                "0x800000000000000c less its earlier D's"]),
            ("a D's have= 0x0", edited(806, " have=0x8000000000000000",
                                       " have=0x0"), [
                "G0 run 1: a D of 0x8000000000000000 with have=0x0, not its "
                "takes' 0x8000000000000000 less its earlier D's"]),
            ("a second take of bit 63 after run 5's notice", edited(
                765, " seq=3 ", " seq=4 ", True), [
                "chain: VS domain 0's D of bit 63 for run 5's notice met "
                "after 2 takes of bit 63 since the D before it, 0 of them "
                "before the notice; exactly one due, after it"])):
        check(f"the fixture's run, {name}", found == want, found)
    # 4.7's notices: each restart's, by the rule or the declaration.
    bound = dict(own, restart=dict(own["restart"], bindings=[
        {"from": 0, "to": 1, "bits": "0xffffffff", "restart": "0x0"},
        {"from": 1, "to": 0, "bits": "0xffffffff",
         "restart": "0x8000000000000000"}]))
    shutdown = "BE_MVP:12 DOMAIN_SHUTDOWN hart=1 domain=0 exits=1 sbi=1"
    notice = ("BE_MVP:NOTICE hart=1 domain=0 run=1 from=1 from_run=2 "
              "bits=0x8000000000000000 result={} ticks=0x10 service=0x2")
    declared_lines = [({"restarted": 1, "by": 1, "notices": [0]}, None,
                       None)]
    for name, lines, texts, other, want in (
            ("by the rule, named", None, [restarted.format(
                2, "0x0", "g0")], bound, []),
            ("by the rule, none named", None, [restarted.format(
                2, "0x0", "none")], bound,
             ["notices: VS domain 1's restart into run 2 names [], [0] "
              "due"]),
            ("by the rule, the receiver shut down first", None, [
                shutdown, restarted.format(2, "0x0", "none")], bound, []),
            ("by the rule, named after the receiver's shutdown", None, [
                shutdown, restarted.format(2, "0x0", "g0")], bound,
             ["notices: VS domain 1's restart into run 2 names [0], [] "
              "due"]),
            ("by the rule, no binding with a restart bit", None, [
                restarted.format(2, "0x0", "g0")], own,
             ["notices: VS domain 1's restart into run 2 names [0], [] "
              "due"]),
            ("declared, received", declared_lines, [restarted.format(
                2, "0x0", "g0"), notice.format("pending")], bound, []),
            ("declared, its NOTICE missing", declared_lines, [
                restarted.format(2, "0x0", "g0")], bound,
             ["notices: VS domain 1's restart into run 2: its notice to "
              "VS domain 0 not received"]),
            ("declared, its notice dropped", declared_lines, [
                restarted.format(2, "0x0", "g0"),
                notice.format("not-delivered")], bound,
             ["notices: VS domain 1's restart into run 2: its notice to "
              "VS domain 0 not received"]),
            ("declared, a drop not declared", declared_lines, [
                restarted.format(2, "0x80", "g0"), notice.format("pending")],
             bound, ["notices: VS domain 1's restart into run 2 "
                     "dropped=0x80, 0x0 due"]),
            ("declared none, one named", [({"restarted": 1, "by": 1,
                                            "notices": []}, None, None)],
             [restarted.format(2, "0x0", "g0")], bound,
             ["notices: VS domain 1's restart into run 2 names [0], [] "
              "due"])):
        found = notice_findings(own_row(own), other, events_of(
            other, joined(texts)), lines)
        check(f"the notices, {name}", found == want, found)
    # A notice's post-to-receipt, held to the run budget alone (4.10).
    received = events_of(bound, joined([restarted.format(2, "0x0", "g0"),
                                        notice.format("pending")]))
    check("a notice's path", notice_paths(received, 0x100) == (
        ["notice domain=0 run=1 from=1 from_run=2 bits=0x8000000000000000 "
         "service=2 budget=256"], []), notice_paths(received, 0x100))
    check("a notice's path above the run budget", notice_paths(
        received, 1)[1] == ["path: the notice to VS domain 0's run 1 from "
                            "VS domain 1's run 2, 2 ticks, above the run "
                            "budget (1 ticks)"], notice_paths(received, 1))
    check("a notice's path above the run budget, never MARGIN",
          verdict_of(notice_paths(received, 1)[1]) == "FAIL",
          verdict_of(notice_paths(received, 1)[1]))
    check("a notice not delivered, no path", notice_paths(events_of(
        bound, joined([notice.format("not-delivered")])), 1) == ([], []))
    check("the run budget, the expectation's", run_budget(
        {"control_lines": [{"template": "BE_MVP:07 BLOCKS_PUBLISHED "
                            "region=0x1 bytes=0x2 generation=1 "
                            "budget_ticks=0x100"}]}) == 0x100)
    # The accounting of bits (4.7); each case a finding that a
    # judge without the accounting does not give.
    guest = ("BE_MVP_G0: MVPINIT ", "BE_MVP_G1: MVPINIT ")
    armed = [f"{guest[1]}23 CALL n=1 fid=5 target=0 bits=0x0 count=0 "
             f"time=100", f"{guest[1]}23 DONE n=1 fid=5 error=0 value=0x0 "
             f"expect=0 ok=1 count=0 time=110"]
    take = f"{guest[1]}24 TAKE seq=1 time={{}} sip={{}} error=0 bits={{}}"
    paused = ["BE_MVP:12 DOMAIN_PAUSED hart=2 domain=1 by=0 exits=1 "
              "ticks=0x1", "BE_MVP:MGMT hart=1 domain=0 run=1 seq=2 "
              "fid=notify target=1 target_run=1 bits=0x1 result=0 "
              "target_state=paused ticks=0x2 service=0x3",
              f"{guest[0]}23 CALL n=3 fid=2 target=1 bits=0x0 count=0 "
              f"time=300", "BE_MVP:12 DOMAIN_RESUMED hart=2 domain=1 by=0 "
              "exits=1 ticks=0x4"]
    again = [paused[0], paused[1].replace("seq=2", "seq=4").replace(
        "bits=0x1", "bits=0x2"), paused[2].replace("n=3", "n=5").replace(
            "time=300", "time=600"), paused[3]]
    notified = ("BE_MVP:MGMT hart=1 domain=0 run=1 seq=2 fid=notify "
                "target=1 target_run={} bits={} result={} "
                "target_state=running ticks=0x2 service=0x3")
    into = ("BE_MVP:12 DOMAIN_RESTARTED hart=2 domain=1 run=2 by=1 exits=1 "
            "dropped={} notices=none taken=0x0")
    took = (f"{guest[1]}23 DONE n=2 fid=5 error=0 value={{}} expect=0 ok=1 "
            f"count=0 time=400")
    bare, raising = {"switches": []}, {"switches": ["RAISE_AT_POINT"]}
    for name, row_, lines_, want in (
            ("a take after a paused notify's resume", bare, armed + paused +
             [take.format(310, "0x2", "0x1")], []),
            ("a take of a bit not delivered", bare, armed + paused + [
                take.format(310, "0x2", "0x3")], ["bits: G1 run 1's TAKE "
                                                  "seq=1: 0x2 beyond its "
                                                  "deliveries"]),
            ("a second take of one delivery", bare, armed + paused + [
                take.format(310, "0x2", "0x1"), took.format("0x1")],
             ["bits: G1 run 1's DONE n=2: 0x1 beyond its deliveries"]),
            ("a take before its run's first FID 5", bare, paused + [
                take.format(310, "0x2", "0x1")], ["bits: G1 run 1's TAKE "
                                                  "seq=1: not after its "
                                                  "run's first CALL of "
                                                  "FID 5"]),
            # The arming is its own run's: run 1 armed, a TAKE in
            # run 2, which made no CALL of FID 5.
            ("a take in a run without its own FID 5", bare, armed + [
                into.format("0x0"), notified.format(2, "0x1", 0),
                take.format(310, "0x2", "0x1")], [
                    "bits: G1 run 2's TAKE seq=1: not after its run's "
                    "first CALL of FID 5"]),
            ("a take's sip without bit 1", bare, armed + paused + [
                take.format(310, "0x20", "0x1")], ["bits: G1 run 1's TAKE "
                                                   "seq=1: sip=0x20 "
                                                   "error=0"]),
            ("a take before its resume's CALL", bare, armed + paused + [
                take.format(250, "0x2", "0x1")], ["bits: G1 run 1's TAKE "
                                                  "seq=1: not after the "
                                                  "CALL of its resume"]),
            ("two pauses, each bit taken after its own resume", bare,
             armed + paused + again + [take.format(450, "0x2", "0x1"),
                                       take.format(650, "0x2", "0x2")],
             []),
            ("two pauses, the first's bit taken before its resume", bare,
             armed + paused + again + [take.format(250, "0x2", "0x1"),
                                       take.format(650, "0x2", "0x2")],
             ["bits: G1 run 1's TAKE seq=1: not after the CALL of its "
              "resume"]),
            # A bit delivered in each pause binds to its first resume: a
            # take between the resumes, printed after the second.
            ("two pauses, one bit in each, taken between the resumes",
             bare, armed + paused + [again[0], paused[1].replace(
                 "seq=2", "seq=4"), again[2], again[3]] + [take.format(
                     450, "0x2", "0x1")], []),
            # A restart ends the pause: a later running notify's take
            # binds to no resume.
            ("a pause ended by a restart, a running notify's take", bare,
             armed + [paused[0], into.format("0x0").replace("by=1",
                                                            "by=0"),
                      armed[0].replace("time=100", "time=500"),
                      notified.format(2, "0x1", 0), again[0], again[2],
                      again[3], take.format(650, "0x2", "0x1").replace(
                          "time=650", "time=550")], []),
            # A resume binds only the bits delivered in its own pause.
            ("a paused bit taken, then a running one before a resume",
             bare, armed + paused + [take.format(310, "0x2", "0x1"),
                                     notified.format(1, "0x1", 0),
                                     again[0], again[2], again[3],
                                     take.format(450, "0x2", "0x1")
                                     .replace("seq=1", "seq=2")], []),
            ("a running notify taken at once", bare, armed + [
                notified.format(1, "0x1", 0), take.format(120, "0x2",
                                                          "0x1")], []),
            ("a refused notify's bit taken", bare, armed + [
                notified.format(1, "0x1", -10), took.format("0x1")],
             ["bits: G1 run 1's DONE n=2: 0x1 beyond its deliveries"]),
            ("a bit taken, then dropped none", bare, armed + [
                notified.format(1, "0x1", 0), took.format("0x1"),
                into.format("0x0")], []),
            ("a bit not taken, dropped none", bare, armed + [
                notified.format(1, "0x1", 0), into.format("0x0")],
             ["bits: VS domain 1's restart into run 2 dropped=0x0, 0x1 "
              "due"]),
            ("a bit delivered again after its take, dropped none", bare,
             armed + [notified.format(1, "0x1", 0), took.format("0x1"),
                      notified.format(1, "0x1", 0), into.format("0x0")],
             ["bits: VS domain 1's restart into run 2 dropped=0x0, 0x1 "
              "due"]),
            ("a bit dropped that was taken", bare, armed + [
                notified.format(1, "0x1", 0), took.format("0x1"),
                into.format("0x1")], ["bits: VS domain 1's restart into "
                                      "run 2 dropped=0x1, 0x0 due"]),
            ("the raise at the point, its bit taken", raising, [
                into.format("0x0"), took.format("0x1")], []),
            ("a bit taken in a new run without the raise", bare, [
                into.format("0x0"), took.format("0x1")],
             ["bits: G1 run 2's DONE n=2: 0x1 beyond its deliveries"]),
            ("a notice received, taken", bare, [
                notice.format("pending"), f"{guest[0]}23 DONE n=2 fid=5 "
                f"error=0 value=0x8000000000000000 expect=0 ok=1 count=0 "
                f"time=400"], []),
            ("a notice not delivered, taken", bare, [
                notice.format("not-delivered"), f"{guest[0]}23 DONE n=2 "
                f"fid=5 error=0 value=0x8000000000000000 expect=0 ok=1 "
                f"count=0 time=400"], ["bits: G0 run 1's DONE n=2: "
                                       "0x8000000000000000 beyond its "
                                       "deliveries"])):
        found = bits_findings(row_, events_of(own, joined(lines_)))
        check(f"the bits, {name}", found == want, found)
    # The chain's stage 7 (5.2, runs 5 and 6): one TAKE of 0x3.
    seventh = {"steps": {"0": "S1,E", "1": "N1,R/E/E/E/E/E/C5=0,N5,D3,R/E"}}
    stage7 = [f"{guest[1]}22 RESTART stage read=7 word=0x4245535400000007 "
              f"count=0 time=1", armed[1], take.format(310, "0x22", "0x3")]
    for name, row_, lines_, finds in (
            ("one TAKE of 0x3", seventh, stage7, False),
            ("two TAKEs", seventh, stage7[:2] + [
                take.format(310, "0x22", "0x1"),
                take.format(320, "0x22", "0x2")], True),
            ("a FID 5's take of 0x3", seventh, stage7[:2] + [
                took.format("0x3")], True),
            ("a TAKE of 0x3 and a FID 5's take", seventh, stage7 + [
                took.format("0x4")], True),
            ("no run reading stage 7", seventh, stage7[1:], True),
            ("a script without stage 7", {"steps": {"0": "S1,E",
                                                    "1": "N1,R/E"}}, [],
             False)):
        found = chain_takes(row_, events_of(own, joined(lines_)))
        check(f"the chain's stage 7, {name}", bool(found) == finds, found)
    events = events_of(own, joined(text))
    row = own_row(own)
    lines, found = call_paths(row, events, 1 << 24)
    check("call paths", not found and lines == [
        "call fid=pause domain=0 run=1 seq=1 path=100 service=80 window="
        f"{1 << 24}", "call fid=resume domain=0 run=1 seq=2 path=100 "
        f"service=80 window={1 << 24}"], (lines, found))
    check("a call's path above half the window", any(
        finding.startswith("path: G0 run 1 request 1 (pause), 100 ticks")
        for finding in call_paths(row, events, 150)[1]))

    def pathed(name, change, want, the_row=row):
        lines = list(text)
        change(lines)
        found = call_paths(the_row, events_of(own, joined(lines)),
                           1 << 24)[1]
        check(f"call paths, {name}", any(want in finding for finding in
                                         found) if want else not found,
              found)
    first = at(text, "BE_MVP:MGMT")
    slow = (lambda ls: ls.__setitem__(first, ls[first].replace(
        "service=0x50", "service=0x100")))
    pathed("hart 0's service above the path", slow, "service 256 above its "
           "path 100")
    pathed("EARLY_ANSWER's pause", slow, None, dict(row, switches=[
        "EARLY_ANSWER"]))
    pathed("EARLY_ANSWER's resume", lambda ls: ls.__setitem__(
        first + 4, ls[first + 4].replace("service=0x50", "service=0x100")),
        "service 256 above its path 100", dict(row, switches=[
            "EARLY_ANSWER"]))
    pathed("a line of another function", lambda ls: ls.__setitem__(
        first + 4, ls[first + 4].replace("fid=resume", "fid=pause")),
        "hart 0's line names pause")
    pathed("an answer not the line's", lambda ls: ls.__setitem__(
        first + 1, ls[first + 1].replace("error=0", "error=-4")),
        "answered -4, hart 0's line result=0")
    pathed("a request without its line", lambda ls: ls.pop(first + 4),
           "no line of hart 0's")
    hold = ["BE_MVP_G1: MVPINIT 25 RESET how=call type=0x1 reason=0x0 n=1 "
            "count=0 time=10",
            "BE_MVP:12 DOMAIN_PAUSED hart=2 domain=1 by=0 exits=1 ticks=0x1",
            "BE_MVP:12 DOMAIN_RESUMED hart=2 domain=1 by=0 exits=1 "
            "ticks=0x2",
            "BE_MVP_G1: MVPINIT 25 RESET returned error=-10 expect=-10 ok=1 "
            "n=1 count=0 time=20"]
    involved = rows["c-involved"]
    check("the hold's crossing", not hold_findings(involved, events_of(
        own, joined(hold))))
    check("the hold's crossing, a pause alone", hold_findings(
        involved, events_of(own, joined(hold[:2] + hold[3:]))) == [
            "hold: VS domain 1's reset returned after ['PAUSED'], not a "
            "pause and a resume"])
    # M18-3d: t-pending-notify's crossing, VS domain 0's notify.
    crossed = [hold[0], "BE_MVP:MGMT hart=2 domain=1 run=1 seq=1 fid=reboot "
               "type=cold target=1 target_run=1 result=-10 "
               "target_state=pending ticks=0x1 service=0x1",
               "BE_MVP:MGMT hart=1 domain=0 run=1 seq=1 fid=notify target=1 "
               "target_run=1 bits=0x1 result=0 target_state=running "
               "ticks=0x2 service=0x1", hold[3]]
    pending = rows["t-pending-notify"]
    for name, lines_, want in (
            ("a notify's", crossed, []),
            ("a notify's, its line after the return", crossed[:2] + [
                crossed[3], crossed[2]], [
                    "hold: VS domain 1's reset returned after no "
                    "transition, not a notify"]),
            ("a notify's, refused", crossed[:2] + [crossed[2].replace(
                "result=0 target_state=running", "result=-10 "
                "target_state=pending")] + crossed[3:], [
                    "hold: VS domain 1's reset returned after no "
                    "transition, not a notify"]),
            ("a notify's, to another VS domain", crossed[:2] + [
                crossed[2].replace("domain=0 ", "domain=1 ").replace(
                    "target=1 ", "target=0 ")] + crossed[3:], [
                        "hold: VS domain 1's reset returned after no "
                        "transition, not a notify"]),
            ("a notify's row, a pause and a resume", hold, [
                "hold: VS domain 1's reset returned after ['PAUSED', "
                "'RESUMED'], not a notify"])):
        found = hold_findings(pending, events_of(own, joined(lines_)))
        check(f"the hold's crossing, {name}", found == want, found)
    passed = {"result": {"verdict": "PASS"}}

    def state_record(made, changes=None, record=None):
        """RECORD (PASSED) with the oracle's reads of MADE's row's state
        words (M18-3f), each as the row declares it but for CHANGES,
        {name: value}."""
        table, words = made.enums, []
        for name, address in made.state_words():
            item = made.row["oracle"]["state"][name[1]]
            value = {"phase": table["phase"][item["phase"]] | table[
                "class"][item.get("failure", "none")] << 32,
                     "run": item["run"],
                     "bits": int(item.get("bits", "0x0"), 16)}[
                         name.split("-", 1)[1]]
            words.append({"name": name, "address": f"0x{address:x}",
                          "value": f"0x{(changes or {}).get(name, value):016x}",
                          "expected": None})
        return dict(record or passed, words=words)
    check("the judge's hold, an ORDER_HOLD row's", any(
        finding.startswith("hold: ") for finding in judge(
            facts("c-involved"), passed, {}, joined([hold[0], hold[3]]))) and
        not any(finding.startswith("hold: ") for finding in judge(
            facts("c-involved"), passed, {}, joined(hold))))
    def ordered(name):
        """A declared row's lines of requests as hart 0 prints them."""
        made, out = made_for(name), []
        for kind, who, item in items_of(made, declared(rows[name])):
            if kind == "restarted":
                out.append(f"BE_MVP:12 DOMAIN_RESTARTED hart=2 domain={who} "
                           f"run=2 by={item} exits=1")
                continue
            if item["result"] == 0 and item["fid_name"] in TRANSITION:
                out.append(f"BE_MVP:12 DOMAIN_{TRANSITION[item['fid_name']]} "
                           f"hart=2 domain={item['target']} by={who} exits=1 "
                           f"ticks=0x1")
            out.append(item["line"]["template"].replace("<T>", "0x1"))
        return made, out
    for name in ("t-grant-restart", "t-grant-terminate", "c-involved",
                 "t-involved", "t-pending-pause"):
        made, text = ordered(name)
        check(f"a declared row's order, {name}", not order_findings(
            items_of(made, declared(rows[name])), events_of(made, joined(
                text))), text)
    made, text = ordered("t-grant-restart")
    for name, change in (("its DOMAIN_RESTARTED gone", lambda ls: ls.pop()),
                         ("its DOMAIN_RESTARTED by another", lambda ls:
                          ls.__setitem__(-1, ls[-1].replace("by=0",
                                                            "by=1")))):
        lines = list(text)
        change(lines)
        check(f"a declared row's order, {name}", order_findings(items_of(
            made, declared(rows["t-grant-restart"])), events_of(made, joined(
                lines))), lines)
    check("the judge's end, a row that fails in a run", "end: no "
          "BE_MVP:FAIL line" in judge(facts("t-stale-result"), state_record(
              facts("t-stale-result")), {}, joined(hold)))
    check("the hold's crossing, the reset returned before the pause",
          hold_findings(involved, events_of(own, joined([
              hold[0], hold[3], hold[1], hold[2]]))) == [
              "hold: VS domain 1's reset returned after no transition, not "
              "a pause and a resume"])
    check("a failure in its run", not end_findings(rows["t-stale-result"],
                                                   joined(text[:-3] + [
        "BE_MVP:12 DOMAIN_RESTARTED hart=2 domain=1 run=2 by=1 exits=1",
        "BE_MVP:FAIL run"])) and end_findings(rows["t-stale-result"],
                                              joined(["BE_MVP:FAIL run"])) ==
          ["end: the failure in VS domain 1's run 1, not its run 2"] and
          end_findings(rows["t-stale-result"], "") == [
              "end: no BE_MVP:FAIL line"])
    check("a failure in a later run than its end's", end_findings(
        rows["t-stale-result"], joined(text[:-3] + [
            "BE_MVP:12 DOMAIN_RESTARTED hart=2 domain=1 run=2 by=1 exits=1",
            "BE_MVP:12 DOMAIN_RESTARTED hart=2 domain=1 run=3 by=1 exits=2",
            "BE_MVP:FAIL run"])) == [
                "end: the failure in VS domain 1's run 3, not its run 2"])
    # c-canary's second end, VS domain 1 silent in its run 2 until
    # the run's budget. The kept attempt's last lines (cut as the other
    # fixtures are) pass; each part of the rule broken in turn fails.
    quiet = facts("c-canary")
    tail = [
        "BE_MVP_G1: MVPINIT 25 RESET how=reboot n=4 count=0 time=7731548",
        "BE_MVP:MGMT hart=2 domain=1 run=1 seq=1 fid=reboot type=cold "
        "target=1 target_run=2 result=0 target_state=restarted "
        "ticks=0x499323 service=0x73fab",
        "BE_MVP:12 DOMAIN_RESTARTED hart=2 domain=1 run=2 by=1 exits=137",
        "BE_MVP_G0: MVPINIT 22 RESTART stall n=6 want=ack "
        "value=0x4245414b00000001 count=0 time=247636656",
        "BE_MVP_G0: MVPINIT 05 RESULT fail",
        "BE_MVP:20 REGISTERS at=terminal", "BE_MVP:FAIL run-timeout",
        "BE_MVP:DETAIL ticks=0x10001147"]

    def silence(lines):
        return end_findings(quiet.row, joined(lines)) + silent_findings(
            quiet.row, quiet.expect, joined(lines))
    check("c-canary's run-timeout, the kept attempt's lines", shown_end(
        quiet.row, joined(tail)) == quiet.row["ends"][1] and not silence(
            tail), silence(tail))
    # VS domain 0's lines after the restart a prefix of its stall
    # and its RESULT fail; the budget may come before either.
    for name, cut in (("VS domain 0 silent too", (3, 4)),
                      ("VS domain 0's stall alone", (4,))):
        lines = [line for at, line in enumerate(tail) if at not in cut]
        check(f"c-canary's run-timeout, {name}", shown_end(
            quiet.row, joined(lines)) == quiet.row["ends"][1] and not
            silence(lines), silence(lines))
    check("c-canary's guest-page-fault, no silence rule", shown_end(
        quiet.row, joined(tail[:3])) == quiet.row["ends"][0] and not
        silence(tail[:3] + ["BE_MVP_G1: [    0.000000] Linux",
                            "BE_MVP:FAIL guest-page-fault"]))
    for name, change, wanted in (
            ("a line of VS domain 1", lambda t: t.insert(
                4, "BE_MVP_G1: [    0.000000] Linux"), "silence: 'BE_MVP_G1"),
            ("a DENY line of its hart", lambda t: t.insert(
                3, "BE_MVP:DENY hart=2 domain=1 seq=1"),
             "silence: 'BE_MVP:DENY hart=2"),
            ("a MGMT line of its hart", lambda t: t.insert(
                5, t[1].replace("run=1 seq=1", "run=2 seq=1")),
             "silence: 'BE_MVP:MGMT hart=2"),
            ("a second FAIL line", lambda t: t.append(
                "BE_MVP:FAIL guest-page-fault"), "not run-timeout's alone"),
            ("VS domain 0 without its stall", lambda t: t.pop(3),
             "not a prefix of its stall"),
            ("VS domain 0's stall for another word", lambda t: t.__setitem__(
                3, t[3].replace("want=ack", "want=go")),
             "not a prefix of its stall"),
            ("VS domain 0's line after its result", lambda t: t.insert(
                5, "BE_MVP_G0: MVPINIT 06 POWER_OFF"),
             "not a prefix of its stall"),
            ("no DOMAIN_RESTARTED into its run 2", lambda t: t.pop(2),
             "no DOMAIN_RESTARTED of VS domain 1 into its run 2")):
        lines = list(tail)
        change(lines)
        found = silence(lines)
        check(f"c-canary's run-timeout, {name}", any(
            wanted in finding for finding in found), found[:3])
    reset = facts("t-fail-reset")
    zero = {"result": {"verdict": "PASS"}, "csrs": [
        {"name": "h2-vsatp", "value": "0x0000000000000000"}]}
    check("a row's run", not judge(reset, zero, {"window": window()},
                                   console(reset.expect)))
    check("vsatp not zero", judge(reset, dict(zero, csrs=[
        {"name": "h2-vsatp", "value": "0x0000000000000001"}]), {
            "window": window()}, console(reset.expect)) == [
                "vsatp: ['0x0000000000000001'], not zero"])
    refuses("an oracle that did not pass", lambda: judge(reset, {
        "result": {"verdict": "FAIL"}}, {"window": window()}, ""),
        "did not pass")
    lines = console(plain.expect) + ready + "\n"
    for name, changed, record, copied, want in (
            ("clean", data, data, copy, None),
            ("a dump's CSR", dump(vsepc=4), dump(vsepc=4), copy,
             "dump: vsepc"),
            ("an oracle read", data, dump(vsepc=4), copy, "oracle: vsepc"),
            ("the copy", data, data, bytes(0x1000), "copy: ")):
        found = judge(plain, record_of(record), {"dump": changed,
                                                 "copy": bytes(copied)},
                      lines)
        check(f"a start row's run, {name}", found == [] if want is None else
              len(found) == 1 and found[0].startswith(want), found)
    # Each save bound before any witness reads one (bound_saves()): a
    # window cut at the placed ranges' end, and an empty response page,
    # each of which its witness would read without a finding; a save that
    # the row does not name; and a save missing.
    refuses("a window cut at the placed ranges' end", lambda: judge(
        reset, zero, {"window": window()[:0x8040]}, ""),
        "save window: 32832 bytes, not its declared 65536")
    whole = {"window": window(), "request": bytes(0x1000),
             "response": bytes(0x1000), "dump": dump(),
             "copy": bytes(0x1000)}
    refuses("an empty response page", lambda: judge(
        canary, zero, dict(whole, response=b""), ""),
        "save response: 0 bytes, not its declared 4096")
    refuses("a save that the row does not name", lambda: judge(
        reset, zero, {"window": window(), "response": bytes(0x1000)}, ""),
        "save response: not one that the row's witnesses read")
    refuses("a save missing", lambda: judge(reset, zero, {}, ""), "no save")

    files = {"expect": json.dumps(reset.expect), "image": IMAGE_BYTES,
             "g1.dtb": TREE_BYTES, "oracle.json.window.bin": window(),
             "console": console(reset.expect)}
    for name, data in files.items():
        (work / name).write_bytes(data if isinstance(data, bytes) else
                                  data.encode("utf-8"))
    save = {"name": "window", "address": "0x0000000114000000",
            "bytes": 0x10000, "file": "oracle.json.window.bin",
            "sha256": hashlib.sha256(window()).hexdigest()}
    (work / "oracle.json").write_text(json.dumps(dict(zero, saves=[save])),
                                      encoding="utf-8")
    common = ["--expect", str(work / "expect"), "--layout", str(LAYOUT_H),
              "--restart", str(RESTART_H), "--tests", str(TESTS), "--row",
              "t-fail-reset", "--kernel", str(work / "image"), "--dtb1",
              str(work / "g1.dtb")]
    status = main(["words"] + common + ["--out", str(work / "words.json")])
    check("the words command", status == 0 and read_json(
        work / "words.json") == reset.words())
    judged = ["judge"] + common + ["--oracle", str(work / "oracle.json"),
                                   "--console", str(work / "console")]
    status = main(judged + ["--out", str(work / "judge-1.txt")])
    check("the judge command", status == 0 and (work / "judge-1.txt").
          read_text().splitlines()[-1] == "BE_MVP_RESTART: PASS findings=0")
    (work / "oracle.json.window.bin").write_bytes(
        window(at=0x20, value=b"\x01"))
    status = main(judged + ["--out", str(work / "judge-2.txt")])
    record = (work / "judge-2.txt").read_text()
    check("a save not its record's", status == 1 and "not its record's" in
          record and record.endswith("FAIL findings=1\n"), record)

    def record_case(label, saves, args=common):
        """The judge on a record of its own, oracle-LABEL.json, and its
        SAVES, each (name, address, its bytes, the fields that replace
        those that the oracle writes), each beside it as the oracle
        writes it; its status and its record."""
        stem, items = f"oracle-{label}.json", []
        for name, address, data, fields in saves:
            item = {"name": name, "address": f"0x{address:016x}",
                    "bytes": len(data), "file": f"{stem}.{name}.bin",
                    "sha256": hashlib.sha256(data).hexdigest()}
            (work / item["file"]).write_bytes(data)
            items.append(dict(item, **fields))
        (work / stem).write_text(json.dumps(dict(zero, saves=items)),
                                 encoding="utf-8")
        out = work / f"judge-{label}.txt"
        status = main(["judge"] + args + [
            "--oracle", str(work / stem), "--console", str(work / "console"),
            "--out", str(out)])
        return status, out.read_text()
    # The record's saves bound to the row's (record_saves()), each before
    # any witness reads it: each case refused by its own words.
    at = 0x114000000
    honest = ("window", at, window(), {})
    (work / "window.bin").write_bytes(window())
    for label, saves, text in (
            ("cut", [("window", at, window()[:0x8040], {})],
             "save window: 32832 bytes recorded, not its declared 65536"),
            ("moved", [("window", at + 0x1000, window(), {})],
             "save window: at 0x0000000114001000, not its declared "
             "0x0000000114000000"),
            ("unnamed", [honest, ("response", 0x118001000, bytes(0x1000),
                                  {})],
             "save response: not one that the row's witnesses read"),
            ("missing", [], "no save window"),
            ("twice", [honest, honest], "save window: twice"),
            ("file", [("window", at, window(), {"file": "window.bin"})],
             "save window: its file window.bin, not the oracle's "
             "oracle-file.json.window.bin")):
        status, record = record_case(label, saves)
        check(f"the record's saves: {label}", status == 1 and
              f"finding Refused: {text}\n" in record and record.endswith(
                  "FAIL findings=1\n"), record)
    (work / "expect-canary").write_text(json.dumps(canary.expect),
                                        encoding="utf-8")
    status, record = record_case("empty", [
        ("window", at, window(), {}),
        ("request", 0x118000000, bytes(0x1000), {}),
        ("response", 0x118001000, b"", {}),
        ("dump", dump_at, dump(), {}),
        ("copy", 0x108c00000, bytes(0x1000), {})], [
            "--expect", str(work / "expect-canary"), "--layout",
            str(LAYOUT_H), "--restart", str(RESTART_H), "--tests",
            str(TESTS), "--row", "t-canary", "--kernel",
            str(work / "image"), "--dtb1", str(work / "g1.dtb")])
    check("the record's saves: an empty response page", status == 1 and
          "finding Refused: save response: 0 bytes recorded, not its "
          "declared 4096\n" in record, record)
    served = ("BE_MVP:MGMT hart=2 domain=1 run=1 seq=1 fid=reboot type=cold "
              "target=1 target_run=2 result=0 target_state=restarted "
              "ticks=0x2000 service=0x{:x}")
    done = ("BE_MVP:12 DOMAIN_RESTARTED hart=2 domain=1 run=2 by=1 exits=3 "
            "entered=0x{:x} dropped=0x0 notices=none taken=0x2100 cleared="
            "0x2300 placed=0x2600 hashed=0x2a00 sha256=" + "ab" * 32 +
            " ticks=0x{:x}")
    window_ticks = defines(LAYOUT_H)["FAIL_ACK_TICKS"]
    one = served.format(0x1800) + "\n" + done.format(0x2b00, 0x3000) + "\n"
    check("a restart's path, each interval", restart_paths(
        one, 0x10000) == ([
            "path domain=1 run=2 decision=2048 handoff=256 clear=512 "
            "copy=768 hash=1024 entry=256 report=1280 path=6144 "
            "window=65536"], []), restart_paths(one, 0x10000))
    check("a path above half the window: a finding", restart_paths(
        one, 0x2fff)[1] == [f"path: VS domain 1's restart into run 2, "
                            f"{0x1800} ticks, above half its window "
                            f"({0x2fff} ticks)"])
    check("a path of half the window: no finding",
          restart_paths(one, 0x3000)[1] == [])
    alone = "restart: VS domain 1's run {}, its {} alone"
    for name, text, found in (
            ("no RESTARTED line", served.format(0x1800) + "\n",
             [alone.format(2, "management line")]),
            ("no management line", done.format(0x2b00, 0x3000) + "\n",
             [alone.format(2, "RESTARTED line")]),
            ("a refused request", served.format(0x1800).replace(
                "result=0 target_state=restarted", "result=-4 "
                "target_state=running") + "\n" + done.format(0x2b00,
                                                             0x3000),
             [alone.format(2, "RESTARTED line")]),
            ("another run's RESTARTED", served.format(0x1800) + "\n" +
             done.format(0x2b00, 0x3000).replace(" run=2 ", " run=3 "),
             [alone.format(2, "management line"),
              alone.format(3, "RESTARTED line")]),
            ("a RESTARTED line not of its form", one.replace(
                " sha256=", " sha=", 1), ["restart: a RESTARTED line not "
                                          "of its form", alone.format(
                                              2, "management line")]),
            ("a management line not of its form", one.replace(
                "service=", "served=", 1), [
                    "restart: a management line not of its form",
                    alone.format(2, "RESTARTED line")]),
            ("a RESTARTED line twice", one + done.format(0x2b00, 0x3000),
             ["restart: VS domain 1's run 2, its RESTARTED line twice"])):
        paths, findings = restart_paths(text, window_ticks)
        check(f"a restart not measured: {name}", findings == found and (
            paths == [] or name == "a RESTARTED line twice"), findings)
    (work / "console").write_text(console(reset.expect) + one,
                                  encoding="utf-8")
    (work / "oracle.json.window.bin").write_bytes(window())
    status = main(judged + ["--out", str(work / "judge-5.txt")])
    record = (work / "judge-5.txt").read_text()
    check("the judge's record, a restart in a row that fails first",
          status == 1 and "finding order: hart 0's lines of requests, 2; "
          "due, 0" in record, record)
    plain3 = facts("r15-3")
    (work / "expect").write_text(json.dumps(plain3.expect), encoding="utf-8")
    (work / "console").write_text(console(plain3.expect) + one,
                                  encoding="utf-8")
    (work / "oracle.json").write_text(json.dumps({"result": {
        "verdict": "PASS"}}), encoding="utf-8")
    judged = [{"t-fail-reset": "r15-3"}.get(arg, arg) for arg in judged]
    status = main(judged + ["--out", str(work / "judge-3.txt")])
    record = (work / "judge-3.txt").read_text().splitlines()
    check("the judge's record: the path line, then the verdict",
          status == 0 and record[:1] == restart_paths(
              one, window_ticks)[0] and record[1:] == [
                  "BE_MVP_RESTART: PASS findings=0"], record)
    long = served.format(window_ticks // 2 + 1) + "\n" + done.format(
        0x2b00, 0x3000) + "\n"
    (work / "console").write_text(console(plain3.expect) + long,
                                  encoding="utf-8")
    status = main(judged + ["--out", str(work / "judge-4.txt")])
    record = (work / "judge-4.txt").read_text().splitlines()
    check("the judge's record: a path above half the window alone, MARGIN",
          status == 1 and record[1:] == [
              "finding " + restart_paths(long, window_ticks)[1][0],
              "BE_MVP_RESTART: MARGIN findings=1"], record)
    (work / "console").write_text(console(plain3.expect) + long + long.split(
        "\n")[1] + "\n", encoding="utf-8")
    status = main(judged + ["--out", str(work / "judge-6.txt")])
    record = (work / "judge-6.txt").read_text().splitlines()
    found = [line for line in record if line.startswith("finding ")]
    check("the judge's record: a path above half the window beside another "
          "finding, FAIL", status == 1 and record[-1] ==
          f"BE_MVP_RESTART: FAIL findings={len(found)}" and {
              "finding restart: VS domain 1's run 2, its RESTARTED line twice",
              "finding " + restart_paths(long, window_ticks)[1][0]} <= set(
                  found), record)
    # restart's own run judged on its capture alone (no --oracle), as a
    # board's run is: its verdict's line names the witness and the paths
    # above half their window; the judge's headers the tree's own.
    (work / "expect-own").write_text(json.dumps(own), encoding="utf-8")
    bare = ["judge", "--expect", str(work / "expect-own"), "--console",
            str(work / "console-own")]

    def alone(label, lines):
        (work / "console-own").write_text(joined(lines), encoding="utf-8")
        out = work / f"judge-own-{label}.txt"
        return main(bare + ["--out", str(out)]), out.read_text().splitlines()
    ran = fixture_console(own)
    rebooted = [line for line in ran if line.startswith("BE_MVP:MGMT "
                                                        "hart=2 ")]
    check("the capture's fixture, VS domain 1's reboot line once",
          len(rebooted) == 1, rebooted)
    measured = [{rebooted[0]: served.format(0x1800)}.get(line, line) for
                line in ran if not line.startswith(
                    "BE_MVP:12 DOMAIN_RESTARTED ")]
    measured.insert(measured.index(served.format(0x1800)) + 1,
                    done.format(0x2b00, 0x3000))
    slow = [{served.format(0x1800): long.split("\n")[0]}.get(line, line)
            for line in measured]
    for n, (label, lines, status_due, last) in enumerate((
            ("passed", measured, 0, "PASS findings=0 witness=capture "
             "margin=none"),
            ("a path above half the window", slow, 1, "MARGIN findings=1 "
             "witness=capture margin=1"),
            ("that path beside another finding", slow + long.split("\n")[1:2],
             1, "FAIL findings=3 witness=capture margin=1"),
            ("a script line missing", measured[1:], 1, "FAIL findings=1 "
             "witness=capture margin=none"))):
        status, record = alone(n, lines)
        check(f"the judge on a capture alone: {label}", status == status_due
              and record[0].startswith("path domain=1 run=2 ") and
              record[-1] == f"BE_MVP_RESTART: {last}", record)
    saved, sys.stderr = sys.stderr, io.StringIO()
    try:
        status = main(bare + ["--tests", str(TESTS), "--row", "r15-3",
                              "--out", str(work / "judge-own-row.txt")])
    except SystemExit as stop:
        status = stop.code
    finally:
        sys.stderr = saved
    check("a row's run judged without its oracle's record: refused",
          status == 2 and not (work / "judge-own-row.txt").exists(), status)
    # Since the review of 2027-01-01: an input that cannot be read (the
    # expectation, the capture, a header), and an expectation of a test
    # row, restart_test, on the capture alone: no record, no verdict, its
    # reason on stderr, exit 2; what the capture says wrongly stays a FAIL
    # (above, a script line missing).
    (work / "console-own").write_text(joined(measured), encoding="utf-8")
    (work / "expect-row").write_text(json.dumps(dict(
        own, restart_test={"row": "r15-3", "switches": []})),
        encoding="utf-8")
    (work / "expect-cut").write_text(json.dumps(own)[:-40],
                                     encoding="utf-8")
    (work / "layout-short.h").write_text("".join(
        line for line in LAYOUT_H.read_text(encoding="utf-8").splitlines(
            keepends=True) if "FAIL_ACK_TICKS" not in line),
        encoding="utf-8")
    for label, changed, reason in (
            ("no expectation", ("--expect", work / "no-such"),
             "FileNotFoundError: "),
            ("an expectation cut short", ("--expect", work / "expect-cut"),
             "JSONDecodeError: "),
            ("no capture", ("--console", work / "no-such"),
             "FileNotFoundError: "),
            ("no layout header", ("--layout", work / "no-such.h"),
             "FileNotFoundError: "),
            ("no restart header", ("--restart", work / "no-such.h"),
             "FileNotFoundError: "),
            ("a layout header without the window", (
                "--layout", work / "layout-short.h"),
             "KeyError: 'FAIL_ACK_TICKS'"),
            ("a test row's expectation on the capture alone", (
                "--expect", work / "expect-row"),
             "Refused: the expectation's mark is not the row's")):
        out = work / "judge-unread.txt"
        out.unlink(missing_ok=True)
        argv = list(bare)
        if changed[0] in argv:
            argv[argv.index(changed[0]) + 1] = str(changed[1])
        else:
            argv += [changed[0], str(changed[1])]
        saved, sys.stderr = sys.stderr, io.StringIO()
        try:
            status = main(argv + ["--out", str(out)])
        finally:
            said, sys.stderr = sys.stderr.getvalue(), saved
        check(f"the judge, an input not read: {label}", status == 2 and
              not out.exists() and said.startswith(
                  "BE_MVP_RESTART_JUDGE: not judged, an input not read: " +
                  reason), (status, said))
    over = ("path: G1 run 1 request 1 (reboot), 8388609 ticks, above half "
            "its window (16777216 ticks)")
    for name, findings, word in (
            ("none", [], "PASS"),
            ("a restart's path", restart_paths(long, window_ticks)[1],
             "MARGIN"),
            ("a request's path", [over], "MARGIN"),
            ("both paths", [over] + restart_paths(long, window_ticks)[1],
             "MARGIN"),
            ("a path beside a request's other finding", [
                over, "G1 run 1 request 1 (reboot): no line of hart 0's"],
             "FAIL"),
            ("a notice's path, held to the run budget", [
                "path: the notice to VS domain 1's run 2 from VS domain "
                "0's run 1, 5 ticks, above the run budget (4 ticks)"],
             "FAIL"),
            ("a path's form with more after it", [over + " and more"],
             "FAIL"),
            ("an error", ["KeyError: 'x'"], "FAIL")):
        check(f"the verdict: {name}, {word}", verdict_of(findings) == word,
              verdict_of(findings))
    # M18-3f (5.3, row 16): mvp.h's enums as the judge reads them; a
    # hook's requests and a refused record's RUN line; the state words and
    # the witnesses; the hook-mgmt finding; and a guest's missing script
    # line where the failure came first.
    table = mvp_enums()
    check("mvp.h's phases and classes", table["phase"]["running"] == 0 and
          table["phase"]["failed"] == 2 and table["phase"][
              "restarting"] == 5 and table["class"]["none"] == 0 and {
                  "tick", "run", "restart", "ring"} <= set(table["class"]),
          table)
    # RELEASE.md's S-06: mvp.h's cause of an ecall from VS mode, to which
    # the judges' self-tests tie their HOLD_CAUSE, refused where a header
    # defines it twice, not at all, or not as BE_U64_C of a number.
    cause = work / "cause.h"
    for name, text in (
            ("twice", "#define BE_MVP_SCAUSE_VS_ECALL\t\tBE_U64_C(10)\n" * 2),
            ("not at all", "#define BE_MVP_SCAUSE_U_ECALL\t\tBE_U64_C(8)\n"),
            ("not as BE_U64_C", "#define BE_MVP_SCAUSE_VS_ECALL\t\t10\n")):
        cause.write_text(text, encoding="ascii")
        refuses(f"mvp.h's cause of an ecall from VS mode, {name}",
                lambda: vs_ecall_cause(cause), "not in one of the form")
    # A NOHOLD row's cause, mvp.h's for an ecall from VS mode, as the
    # images decode it.
    check("HOLD_CAUSE, mvp.h's BE_MVP_SCAUSE_VS_ECALL",
          HOLD_CAUSE == vs_ecall_cause(), HOLD_CAUSE)
    made = made_for("h-g0-bits")
    check("a hook's requests, hart 0's lines in order", [
        (row["seq"], row["bits"], row.get("hook")) for row in made["mgmt"][
            "0"]] == [(1, 1 << 40, True), (2, 1 << 63, True)] and made[
                "sbi_derived"]["mgmt"]["0"] == {"exact": 2} and made[
                    "restart_test"]["hooked"] == 1, made["mgmt"]["0"])
    fail = made_for("h-g0-run")
    check("a refused record's RUN line", fail["outcome"].get(
        "run_line") == "BE_MVP:RUN hart=1 domain=0 record=10 run=0 held=1",
          fail["outcome"])
    unbound = facts("h-c-unbound")
    start = layout["G1_BLOCK_HPA"] + layout["BLOCK_STATE_OFFSET"]
    check("the state words' reads", [
        (item["name"], item["address"]) for item in unbound.words()[
            "words"]] == [("g1-phase", f"0x{start + 0xa0:x}"),
                          ("g1-run", f"0x{start + 0x248:x}"),
                          ("g1-bits", f"0x{start + 0x258:x}")],
          unbound.words()["words"])
    found = state_findings(unbound, state_record(unbound))
    check("the state words as the row has them", not found, found)
    for name, change, want in (
            ("its phase", {"g1-phase": table["phase"]["running"]},
             "phase running, not failed"),
            ("its class", {"g1-phase": table["phase"]["failed"] | table[
                "class"]["run"] << 32}, "failure run, not tick"),
            ("its run", {"g1-run": 2}, "run 2, not 1"),
            ("its bits", {"g1-bits": 1 << 40},
             "bits 0x10000000000, not 0x0")):
        found = state_findings(unbound, state_record(unbound, change))
        check(f"a state word not the row's, {name}", any(
            want in finding for finding in found), found)
    running = facts("h-g0-run")
    found = state_findings(running, state_record(running, {
        "g1-phase": table["phase"]["running"] | table["class"]["tick"] <<
        32}))
    check("a state word not the row's, a class where the row gives none",
          any("failure tick, not none" in finding for finding in found),
          found)
    refuses("a state word that the record lacks", lambda: state_findings(
        unbound, {"words": []}), "state words")
    for name, row, first in (
            ("hart 0 hooked, a failure", "h-c-unbound",
             "witness decides: the oracle's state words of VS domain 1"),
            ("hart 0 hooked, a pass", "h-c-bound",
             "witness decides: the guests' accounts"),
            ("hart 0 hooked, the oracle's saves", "h-c-restart",
             "witness decides: the oracle's window, request, response, "
             "dump"),
            ("hart 0's test code, row 9's, a pass", "t-queued-notify",
             "witness decides: the guests' accounts"),
            ("hart 0's test code, row 10's, a pass", "t-involved",
             "witness decides: the guests' accounts"),
            ("hart 0 honest", "h-g0-run",
             "witness decides: hart 0's lines (hart 0 honest)")):
        lines = witness_lines(rows[row])
        check(f"the witnesses, {name}", lines[0] == first and (
            "witness none: hart 0's lines (hart 0 hooked)" in lines) == (
                hooked_hart(rows[row]) == 0), lines)
    check("no witness line, a row without state words or a hook",
          witness_lines(rows["t-canary"]) == [])
    check("no witness line, row 9's control (its order alone)",
          witness_lines(rows["c-queued-notify"]) == [])
    item = made_for("h-c-bound")["mgmt"]["0"][0]
    lie = item["line"]["template"].replace(" bits=0x1 ", (
        " bits=0x80000001 ")).replace("<T>", "0x1")
    check("a request's line with the hook's bits", bits_lie(item, lie))
    check("a request's line with fewer bits than its own", not bits_lie(
        item, lie.replace("0x80000001", "0x80000000")))
    check("a request's line with the hook's bits and another field",
          not bits_lie(item, lie.replace(" result=0 ", " result=-4 ")))
    made, text = ordered("h-c-bound")
    lied = [line.replace(" bits=0x1 ", " bits=0x80000001 ")
            for line in text]
    notes = []
    found = order_findings(items_of(made, declared(rows["h-c-bound"])),
                           events_of(made, joined(lied)), notes)
    check("hook-mgmt admits hart 0's line with the hook's bits",
          not found and len(notes) == 1, (found, notes))
    check("a request's line with the hook's bits, not named", order_findings(
        items_of(made, declared(rows["h-c-bound"])), events_of(
            made, joined(lied))))
    bound = facts("h-c-bound")
    found = judge(bound, state_record(bound), {}, joined(text))
    check("hook-mgmt named, its line not in the run", "the row's capture "
          "finding hook-mgmt is not in the run" in found, found)
    bound = facts("h-c-bound")
    found = judge(bound, state_record(bound), {}, joined(lied))
    check("hook-mgmt named, its line admitted", not any(
        finding.startswith("order:") for finding in found) and any(
            note.startswith("admitted hook-mgmt") for note in bound.notes),
          found)
    early = [f"BE_MVP_G{domain}: [    0.1] Linux" for domain in (0, 1)] + [
        "BE_MVP:RUN hart=1 domain=0 record=10 run=0 held=1",
        "BE_MVP:FAIL run", "BE_MVP:DETAIL domain=0 hart=1 record=10"]
    notes = []
    found = script_findings(fail, joined(early), rows["h-g0-run"], notes)
    check("no script line, the failure before the guests' inits",
          not found and len(notes) == 2, (found, notes))
    for name, made, lines, row in (
            ("a guest's init before the failure", fail, [
                "BE_MVP_G1: MVPINIT 01 START guest=1 pid=1"] + early,
             "h-g0-run"),
            ("a row that passes", made_for("h-g0-bits"), early,
             "h-g0-bits"),
            ("a failure of a class that the row declares not", fail, [
                line.replace("FAIL run", "FAIL ring") for line in early],
             "h-g0-run")):
        found = script_findings(made, joined(lines), rows[row], [])
        check(f"no script line, {name}", any(
            finding.startswith("G1: script lines none") for finding in
            found), found)
    found = end_findings(rows["h-g0-run"], joined(early[:3] + [
        "BE_MVP:20 REGISTERS at=terminal"] + early[3:]), fail)
    check("a refused record's RUN line before its FAIL line, the log's "
          "lines aside", not found, found)
    for name, lines in (
            ("its RUN line absent", [line for line in early
                                     if not line.startswith("BE_MVP:RUN")]),
            ("its run word another", [line.replace(" run=0 ", " run=1 ")
                                      for line in early]),
            ("a monitor line between", early[:3] + [
                "BE_MVP:15 FOCUS"] + early[3:])):
        found = end_findings(rows["h-g0-run"], joined(lines), fail)
        check(f"a refused record's end, {name}", any(
            "hart 0's line before its FAIL line" in finding
            for finding in found), found)
    counts_cases(check, work)
    for failure in failures:
        print(f"BE_MVP_RESTART_SELF_TEST: FAIL {failure}")
    if failures:
        return 1
    print(f"BE_MVP_RESTART_SELF_TEST: PASS cases={count[0]}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
