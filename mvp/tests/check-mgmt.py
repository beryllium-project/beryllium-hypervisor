#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jmorris@namei.org>
"""The management path's test rows (mvp/README.md, item 191).

scenarios/anchor/tests.json declares the rows: each its name (t- a test,
c- its control), its kind, its switches (src/mvp-mgmt-test.h's names), and
each VS domain's script (be.steps, in the grammar of restart's roles,
guest/mvp-io-args.h), which the rows run in anchor's images, in place of
anchor's own programs. VS domain 0 writes stage 1 and waits for VS domain
1's acknowledgement, then orders VS domain 1 paused and terminated, or
terminated; VS domain 1 makes one management call of its own, which hart
0 refuses; the one of the two that waits (W) before its call makes the
later request. A control is its test with one switch more: NOPARK, or,
for a test with ORDER_FIRST (RELEASE.md's S-06: VS domain 1 takes the
order before its answer, in one pass, or under APART in two), NOHOLD, its
image built without the hold. Nothing else is declared: the reader
derives it from the two lists (derive()), so that the declaration and
what a run is held to cannot drift apart.

The build's commands, each refusing a declaration not of its form: `rows`
prints one token a row, NAME:KIND:SWITCHES:MASK, as mvp/Makefile reads
them; `dtb` writes a row's tree for one VS domain, anchor's pinned tree
with the init's arguments of restart's role and the row's script, at the
pinned tree's size; `header` writes the row's header directory, anchor's
header with each launch register the row's, with anchor's mvp-config.c and
authority report beside it; `expect` writes the row's expectation,
anchor's with the row's trees, registers, bootargs, run budget, end,
management rows, and floor of alternations (which the capture checker
holds a test's run to, and a control's, which fails, not), and the mark
mgmt_test.

`judge` reads a run's capture against its row and writes its record:
each fact once, beside the capture checker's (tests/check-capture.py,
which holds hart 0's management lines to the row's templates under the
mark, and a control's FAIL and DETAIL to its end). The calls: each VS
domain's call lines its list's, in order, each with its management line
after it, of its function and target, and VS domain 0's each answered
after that line as it says; VS domain 1's call answered by no line, and
the last line of its guest; a test's VS domain 0 ends RESULT pass; in a
test whose orders are a pause and a termination, VS domain 1's two
transitions have one exits=, no exit counted between them; a NOPARK
control fails after VS domain 1's transition; a NOHOLD control fails
before any transition of VS domain 1, its VS domain 0's order never
answered (no management line and no answer of VS domain 0's). And the
order in which the two first requests were posted, by their management
lines' ticks= (each request's own time, taken before it is posted), with
the gap, against the row's declared first: no verdict. The record's last
line is its verdict. A test's run alone does not show where its hart took
the order (in its call's wait, or at its next tick, whose park prints the
same lines): a control fails only if its hart takes the order in its
call's wait, so a check whose tests pass and whose controls fail as
declared shows the crossing in that build.
"""

import argparse
import contextlib
import hashlib
import importlib.util
import io
import itertools
import json
import pathlib
import re
import shutil
import sys

HERE = pathlib.Path(__file__).resolve().parent
TESTS = HERE.parent / "scenarios" / "anchor" / "tests.json"
MGMT_H = HERE.parent / "src" / "mvp-mgmt-test.h"
TESTS_SCHEMA = "be-mvp-mgmt-tests-v1"
EXPECT_SCHEMA = "be-mvp-expect-v3"
ITEM = 191
KINDS = {"test": "t-", "control": "c-"}
ROW_KEYS = {"name", "kind", "switches", "steps"}
# The rows' lists: VS domain 0's handshake (S1, A1), a wait or none, its
# orders, and its end; VS domain 1's wait or none, its one call, and its
# end. Each step is of the guests' grammar (guest/mvp-io-args.h).
WAIT = r"W([1-9][0-9]{0,4})"
NUMBER = r"(?:0|[1-9][0-9]*)"
CALL = rf"C{NUMBER}:{NUMBER}=(?:0|-[1-9][0-9]*)"
HOST_LIST = re.compile(rf"S1,A1(?:,{WAIT})?((?:,{CALL})+),E")
PROT_LIST = re.compile(rf"(?:{WAIT},)?({CALL}),E")
WAIT_MAX = 60000
# VS domain 0's orders of VS domain 1, each granted (anchor's policy): a
# pause, then a termination (a paused VS domain does not end a run,
# planning/mvp-m2-plan.md, Q15), or a termination alone.
ORDERS = ([("pause", 1, 0), ("terminate", 1, 0)], [("terminate", 1, 0)])
# Each delivered order's transition, a line of hart 0's about its target.
TRANSITIONS = {"pause": "BE_MVP:12 DOMAIN_PAUSED ",
               "terminate": "BE_MVP:12 DOMAIN_TERMINATED "}
# A NOPARK control's end: the guest's next exit after its call returns,
# before any further guest line, is the supervisor timer interrupt that
# the wait's last tick left pending at its entry (mvp/README.md, item 191).
CONTROL_CAUSE = 1 << 63 | 5
# A NOHOLD control's end (RELEASE.md's S-06): VS domain 1's wait refuses
# the order that meets it, a tick failure whose DETAIL is its management
# call's exit, an ecall from VS mode.
HOLD_CAUSE = 10
SECRET_HEX = re.compile(r'^#define BE_MVP_SCENARIO_SECRET_HEX \\\n'
                        r'\t"([0-9a-f]{64})"$', re.M)
HEADER_KEYS = ("--row", "--scenario-header", "--kernel", "--pinned0",
               "--pinned1", "--dtb0", "--dtb1", "--out")
# The lines that the judge reads: hart 0's management, transition, and
# FAIL lines, and the roles' call, answer, and result lines
# (guest/mvp-io.c).
MGMT_LINE = re.compile(r"BE_MVP:MGMT hart=[0-9]+ domain=([01]) seq=[0-9]+ "
                       r"fid=(pause|terminate) target=([0-9]+) result=(-?"
                       r"[0-9]+) target_state=[a-z-]+ ticks=(0x[0-9a-f]+) "
                       r"service=0x[0-9a-f]+")
MOVED_LINE = re.compile(r"BE_MVP:12 DOMAIN_(PAUSED|TERMINATED) hart=[0-9]+ "
                        r"domain=1 by=[0-9]+ exits=([0-9]+) .*")
CALL_LINE = re.compile(r"MVPINIT 23 CALL n=([0-9]+) fid=([0-9]+) target="
                       r"([0-9]+) bits=0x[0-9a-f]+ count=[0-9]+ time=[0-9]+")
DONE_LINE = re.compile(r"MVPINIT 23 DONE n=([0-9]+) fid=([0-9]+) (?:error=("
                       r"-?[0-9]+) value=0x[0-9a-f]+ expect=(?:-?[0-9]+|any) "
                       r"ok=([01])|ioctl=[0-9]+) count=[0-9]+ time=[0-9]+")
RESULT_PASS = "MVPINIT 05 RESULT pass"
FAIL_HEAD, DETAIL_HEAD = "BE_MVP:FAIL ", "BE_MVP:DETAIL "
MOVED_WORDS = {"pause": "PAUSED", "terminate": "TERMINATED"}
TOOLS = {}


class Refused(Exception):
    """An input that cannot be judged."""


def require(condition, message):
    if not condition:
        raise Refused(message)


def tool(name):
    """tests/NAME.py, check-io's or check-restart's, loaded once."""
    if name not in TOOLS:
        spec = importlib.util.spec_from_file_location(
            "mvp_" + name.replace("-", "_"), HERE / f"{name}.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        TOOLS[name] = module
    return TOOLS[name]


def shared(name, function, *args):
    """tests/NAME.py's FUNCTION on ARGS, its refusal this tool's."""
    module = tool(name)
    try:
        return getattr(module, function)(*args)
    except module.Refused as error:
        raise Refused(f"{name}.py's {function}: {error}") from error


def switch_bits(path):
    """The switches of src/mvp-mgmt-test.h's mask, {NAME: bit}, bits 0 to
    n - 1, each once."""
    found = re.findall(r"\(defined\(BE_MVP_MGMT_TEST_(\w+)\) << (\d+)\)",
                       pathlib.Path(path).read_text(encoding="utf-8"))
    bits = {name: int(bit) for name, bit in found}
    require(found and len(bits) == len(found) and sorted(
        bits.values()) == list(range(len(found))),
        f"{path}'s switches are not bits 0 to n - 1, once each")
    return bits


def alternations(after, handshake):
    """The fewest alternations of the two VS domains' guest lines in any
    order in which hart 0 may print them; AFTER[d], whether VS domain d's
    guest prints after its first call returns; HANDSHAKE, whether VS
    domain 0's first line comes before VS domain 1's call line. Hart 0
    prints each VS domain's lines in the order in which its guest posted
    them (its ring is first in, first out), and the two VS domains' in
    the order of its drain, which no list fixes but through two
    precedences. The calls: under ORDER_QUEUE neither first call returns
    before hart 0 has taken both first requests, each after the lines
    that its guest posted before it, so a VS domain's lines after its
    first call returns follow the other's call line. The handshake (S1,
    then A1, in VS domain 0's list): VS domain 0 posts its first line
    before it writes the stage word, and VS domain 1, once it has read
    that word, posts five records through its call line (its stage read,
    its denial's record and line 08, its acknowledgement, its call); hart
    0's drain takes the two rings in turn, one record a visit, and never
    two of one ring in a row while the other holds one (drain();
    ORDER_QUEUE holds a ring only once it has taken a request from it),
    and VS domain 0's ring holds at most two records before its first
    line (READY and ENTERED); so hart 0 prints VS domain 0's first line
    before the fourth of those five records, and so before VS domain 1's
    call line. (The handshake orders what the guests post, not each line
    that hart 0 prints: hart 0 may print VS domain 1's stage read before
    a line that VS domain 0 posted before its stage word.) The blocks, VS
    domain 0's first line, its other lines through its first call, and
    those after the call returns; VS domain 1's lines before its call
    line, its call line, and those after the call returns; are taken in
    every order that keeps the precedences, each VS domain's own in any
    order (which can only lower the fewest)."""
    blocks = [(domain, part) for domain in (0, 1)
              for part in range(2 + bool(after[domain]))]
    counts = []
    for order in itertools.permutations(blocks):
        at = {block: index for index, block in enumerate(order)}
        if all(at[1 - domain, 1] < at[domain, 2]
               for domain in (0, 1) if after[domain]) and (
                   not handshake or at[0, 0] < at[1, 1]):
            counts.append(sum(1 for left, right in zip(order, order[1:])
                              if left[0] != right[0]))
    return min(counts)


def derive(row):
    """What ROW's lists give: the order in the crossing (VS domain 0's
    first, its kind of crossing); the requester whose request comes
    first, the one that does not wait before its call; each VS domain's
    requests, (function, target, result); the end, a test's pass, or a
    control's failure at the crossed VS domain: a NOPARK control's at its
    next exit after its call returns, a NOHOLD control's in its call's
    wait, which refuses the order (tick); and the alternations that they
    fix, a test's floor (alternations(): VS domain 0 prints after its
    first call returns, the crossed VS domain, whose answer and order come
    in one pass, never does, and the handshake that VS domain 0's list
    opens with). Refused where the lists are not of the rows' form."""
    name, steps = row["name"], row["steps"]
    host, prot = HOST_LIST.fullmatch(steps["0"]), \
        PROT_LIST.fullmatch(steps["1"])
    require(host, f"row {name}: VS domain 0's script is not S1,A1, a wait "
            f"or none, its orders, and E")
    require(prot, f"row {name}: VS domain 1's script is not a wait or "
            f"none, its one call, and E")
    calls = [[call[:3] for call in shared(
        "check-restart", "run_calls", text, False, None)]
        for text in (host[2][1:], prot[2])]
    require([len(item) for item in calls] == [host[2].count(","), 1],
            f"row {name}: a call of no management request")
    require(calls[0] in ORDERS, f"row {name}: VS domain 0's orders are not "
            f"a pause of VS domain 1 and its termination, or its "
            f"termination, each granted")
    require(calls[1][0][0] in ("pause", "terminate") and
            calls[1][0][1:] == (0, -4), f"row {name}: VS domain 1's call "
            f"is not a pause or a termination of VS domain 0, refused")
    waits = [int(match[1]) for match in (host, prot) if match[1]]
    require(len(waits) == 1, f"row {name}: "
            f"{'both lists wait' if waits else 'neither list waits'} "
            f"before its call: the requests' order is not fixed")
    require(waits[0] <= WAIT_MAX, f"row {name}: a wait above {WAIT_MAX} ms")
    crossed = calls[0][0][1]
    return {"crossing": calls[0][0][0], "first": 0 if prot[1] else 1,
            "calls": calls, "end": "pass" if row["kind"] == "test" else
            {"fail": "exception" if "NOPARK" in row["switches"] else
             "tick", "domain": crossed},
            "alternations": alternations({0: True, 1: False}, True)}


def row_form(row, bits):
    """The findings against ROW's form (an empty list where it holds)."""
    name = row.get("name")
    checks = (
        ("its keys", lambda: set(row) == ROW_KEYS),
        ("its name, by its kind", lambda: isinstance(name, str) and
         re.fullmatch(r"[a-z0-9-]+", name) and name.startswith(
             KINDS.get(row["kind"], "?"))),
        ("its switches, src/mvp-mgmt-test.h's, each once", lambda: type(
            row["switches"]) is list and set(row["switches"]) <= set(bits)
         and len(set(row["switches"])) == len(row["switches"])),
        ("its switches, ORDER_QUEUE in each, NOPARK or NOHOLD a control's "
         "alone, one of them", lambda: "ORDER_QUEUE" in row["switches"] and
         ("NOPARK" in row["switches"]) + ("NOHOLD" in row["switches"]) ==
         (row["kind"] == "control")),
        ("its switches, APART and NOHOLD ORDER_FIRST's, and ORDER_FIRST not "
         "NOPARK's", lambda: ("ORDER_FIRST" in row["switches"] or not {
             "APART", "NOHOLD"} & set(row["switches"])) and not {
             "ORDER_FIRST", "NOPARK"} <= set(row["switches"])),
        ("each VS domain's script", lambda: isinstance(row["steps"], dict)
         and set(row["steps"]) == {"0", "1"} and all(
             isinstance(text, str) for text in row["steps"].values())),
    )
    out = []
    for what, check in checks:
        try:
            if not check():
                out.append(f"row {name}: not {what}")
        except (KeyError, TypeError, AttributeError):
            out.append(f"row {name}: not {what}")
    return out


def load_tests(path, mgmt):
    """The declaration at PATH, {name: row}: each row of its form and its
    lists the rows' (derive()); each test with its control and each
    control with its test (c- for t-), of the same lists, the control's
    switches the test's and one more."""
    tests = shared("check-restart", "read_json", path)
    require(isinstance(tests, dict) and set(tests) == {
        "schema", "scenario", "item", "rows"} and tests["schema"] ==
        TESTS_SCHEMA and tests["scenario"] == "anchor" and type(
            tests["item"]) is int and tests["item"] == ITEM and type(
                tests["rows"]) is list and tests["rows"],
        f"{path} is not the management path's tests' declaration")
    bits, rows = switch_bits(mgmt), {}
    for row in tests["rows"]:
        require(isinstance(row, dict), "a row that is not an object")
        bad = row_form(row, bits)
        require(not bad, "; ".join(bad))
        derive(row)
        require(row["name"] not in rows, f"row {row['name']} twice")
        rows[row["name"]] = row
    for name, row in rows.items():
        other = KINDS["control" if row["kind"] == "test" else "test"] + \
            name[2:]
        require(other in rows and rows[other]["steps"] == row["steps"],
                f"row {name}: no {other} of its lists")
        test, control = (row, rows[other]) if row["kind"] == "test" else (
            rows[other], row)
        require(control["switches"][:-1] == test["switches"], f"row "
                f"{control['name']}: not its test's switches and one more")
    return rows


def row_tokens(rows, bits):
    """One token a row for the build, NAME:KIND:SWITCHES:MASK."""
    return [":".join((name, row["kind"], ",".join(row["switches"]),
                      f"0x{sum(1 << bits[s] for s in row['switches']):x}"))
            for name, row in rows.items()]


def row_bootargs(text, row, domain):
    """Anchor's bootargs TEXT of VS domain DOMAIN with the init's arguments
    of restart's role and ROW's script: be.guest kept; be.role host or
    prot as restart-host or restart-prot; be.pages anchor's first two, its
    request and response pages, which restart's roles take; be.deny kept;
    then be.steps."""
    kernel, cut, init = text.partition(" -- ")
    words, role = init.split(" "), ("host", "prot")[domain]
    require(cut and len(words) == 4 and words[0] == f"be.guest={domain}"
            and words[1] == f"be.role={role}" and re.fullmatch(
                r"be\.pages=[^,]+,[^,]+,[^,]+", words[2]) and
            words[3].startswith("be.deny="), f"VS domain {domain}'s "
            f"bootargs {text!r} are not anchor's role's")
    return f"{kernel} -- " + " ".join((
        words[0], f"be.role=restart-{role}", words[2].rsplit(",", 1)[0],
        words[3], f"be.steps={row['steps'][str(domain)]}"))


def build_tree(args, row):
    """`dtb`: the row's tree for VS domain --domain: the pinned tree's
    source with the row's bootargs (row_bootargs()), compiled at the pinned
    tree's size, which must decompile to that source exactly."""
    pinned = pathlib.Path(args.pinned).read_bytes()
    source = shared("check-io", "tree_source", args.dtc, pinned)
    found = re.findall(r'\tbootargs = "([^"]*)";\n', source)
    require(len(found) == 1, "the pinned tree has not one bootargs")
    source = source.replace(
        f'\tbootargs = "{found[0]}";\n',
        f'\tbootargs = "{row_bootargs(found[0], row, args.domain)}";\n')
    blob = shared("check-io", "run_tool", [
        args.dtc, "-q", "-I", "dts", "-O", "dtb", "-S", str(len(pinned)),
        "-o", "-", "-"], source.encode("ascii"))
    require(len(blob) == len(pinned) and shared(
        "check-io", "tree_source", args.dtc, blob) == source,
        "the row's tree does not decompile to its edited source")
    pathlib.Path(args.out).write_bytes(blob)


def registers(args):
    """[(the base's launch register, the row's)] for each VS domain: from
    its kernel and its tree (check-io.py's register()), the pinned tree's
    and the row's, the measured VS domain's then extended by its secret
    page, the secret and the rest of the page zero (the header's)."""
    text = pathlib.Path(args.scenario_header).read_text(encoding="utf-8")
    values = shared("check-restart", "defines", args.scenario_header)
    secret, measured = SECRET_HEX.findall(text), values.get(
        "SCENARIO_MEASURED_DOMAIN")
    size = values.get(f"SCENARIO_PAGE{values.get('SCENARIO_SECRET_PAGE')}"
                      f"_BYTES")
    require(len(secret) == 1 and size and measured in (0, 1),
            "the header has no one secret page and measured VS domain")
    page = bytes.fromhex(secret[0]).ljust(size, b"\0")
    kernel = pathlib.Path(args.kernel).read_bytes()
    out = []
    for domain in (0, 1):
        pair = []
        for path in (getattr(args, f"pinned{domain}"),
                     getattr(args, f"dtb{domain}")):
            value = shared("check-io", "register", kernel,
                           pathlib.Path(path).read_bytes())
            if domain == measured:
                value = hashlib.sha256(bytes.fromhex(value) + hashlib.sha256(
                    page).digest()).hexdigest()
            pair.append(value)
        out.append(tuple(pair))
    return out


def build_header(args, row):
    """`header`: anchor's header with the row's launch registers in its
    plain block (between its one #else and the #endif after it, which no
    variant's define selects), each in place of the base's, recomputed
    first; with anchor's mvp-config.c and authority report beside it, in
    --out."""
    text = pathlib.Path(args.scenario_header).read_text(encoding="utf-8")
    require(text.count("\n#else\n") == 1, "the header has not one #else")
    head, rest = text.split("\n#else\n")
    plain, end, tail = rest.partition("\n#endif\n")
    require(end, "the header's #else has no #endif")
    plain += "\n"
    for index, (old, new) in enumerate(registers(args)):
        block = shared("check-io", "register_block", index, old)
        require(plain.count(block) == 1, f"the header's plain block has not "
                f"VS domain {index}'s launch register {old[:16]} once")
        plain = plain.replace(block, shared("check-io", "register_block",
                                            index, new))
    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "mvp-scenario.h").write_text(
        head + "\n#else\n" + plain + "#endif\n" + tail, encoding="utf-8")
    shutil.copyfile(args.config, out / "mvp-config.c")
    shutil.copyfile(args.report, out / "authority-report.json")


def line_regex(template):
    """A management line's regex, as its template gives it."""
    return "^" + re.escape(template).replace("<T>", "0x[0-9a-f]+") + "$"


def mgmt_entry(base, domain, seq, call):
    """VS domain DOMAIN's management row SEQ for CALL, (function, target,
    result), in anchor's line form: BASE's first row of that requester,
    function, target, and result, renumbered (anchor's own programs make
    each call that a row makes); each of BASE's rows the form that its
    template gives."""
    found = [entry for entry in base["mgmt"].get(str(domain), [])
             if (entry.get("fid_name"), entry.get("target"),
                 entry.get("result")) == call]
    require(found, f"anchor's expectation has no management row of VS "
            f"domain {domain}'s {call[0]} of VS domain {call[1]}, result "
            f"{call[2]}")
    entry = json.loads(json.dumps(found[0]))
    require(entry["line"]["regex"] == line_regex(entry["line"]["template"]),
            "anchor's management rows are not their templates' form")
    template = shared("check-restart", "once", r" seq=[0-9]+ ", f" seq={seq} ",
                      entry["line"]["template"])
    entry.update(seq=seq, line={"template": template,
                                "regex": line_regex(template)})
    return entry


def expect_document(base, row, pairs):
    """ROW's expectation from BASE, anchor's: each tree's digest and each
    launch register of PAIRS the row's, each found in BASE; the test images'
    run budget; each VS domain's bootargs and command line (row_bootargs())
    and its lines to its init's second (the roles' own lines are the
    capture's mark's); its trees' sources; its image; its end; no keyed
    requests (the roles exchange none); its management rows, VS domain 1's
    transitions, the order of hart 0's lines, the refused counters, and the
    requests, as its lists give them (derive()); the floor of the VS
    domains' lines' alternations, the base's or the lists' where fewer
    (alternations()); and its mark, mgmt_test. A guest's line longer than
    the monitor's console line arrives in pieces, so a long command line's
    template is its first piece, as tests/check-capture.py has a long
    banner's (CONSOLE_LINE_BYTES, BOOT_STAMP_BYTES)."""
    text = json.dumps(base)
    for old, new in pairs.items():
        require(old in text, f"anchor's expectation holds no {old}")
        text = text.replace(old, new)
    restart, expect = tool("check-restart"), json.loads(text)
    budget = [item for item in expect.get("control_lines", [])
              if "budget_ticks=" in item["template"]]
    require(len(budget) == 1 and text.count("budget_ticks=") == 2,
            "anchor's expectation has not one run budget")
    for key in ("template", "regex"):
        budget[0][key] = shared(
            "check-restart", "once", r"budget_ticks=0x[0-9a-f]+",
            f"budget_ticks=0x{restart.TEST_BUDGET:x}", budget[0][key])
    require(expect.get("schema") == EXPECT_SCHEMA and expect.get(
        "scenario") == "anchor" and expect.get("image") == "anchor" and
        "requests" in expect, "the base is not anchor's expectation")
    name, derived = row["name"], derive(row)
    capture = tool("check-capture")
    room = capture.CONSOLE_LINE_BYTES - capture.BOOT_STAMP_BYTES - len(
        restart.KERNEL.split("] ", 1)[1])
    for domain, binding in enumerate(expect["domains"]):
        lines, old = expect["domain_lines"][str(domain)], binding["bootargs"]
        second = [at for at, line in enumerate(lines)
                  if line.startswith("MVPINIT 02 ")]
        require(lines.count(restart.KERNEL + old) == 1 and len(second) == 1,
                f"VS domain {domain}'s lines have not its command line and "
                f"its init's second line once")
        binding["bootargs"] = row_bootargs(old, row, domain)
        lines = lines[:second[0] + 1]
        lines[lines.index(restart.KERNEL + old)] = restart.KERNEL + \
            binding["bootargs"][:room]
        expect["domain_lines"][str(domain)] = lines
    for item in expect["log"]["ranges"]:
        if item["object"] == "device-tree":
            item["source"] = (f"gen/anchor/tests/{name}/mvp-guest-g"
                              f"{item['domain']}.dtb")
    expect["image"] = name
    outcome, log = shared("check-restart", "outcome_of", derived["end"])
    if derived["end"] != "pass":
        outcome.update(cause=CONTROL_CAUSE if derived["end"]["fail"] ==
                       "exception" else HOLD_CAUSE, detail="domain")
    expect["outcome"] = outcome
    expect["log"].update(log)
    del expect["requests"]
    expect["mgmt"] = {str(domain): [
        mgmt_entry(expect, domain, seq, call)
        for seq, call in enumerate(calls, 1)]
        for domain, calls in enumerate(derived["calls"])}
    orders = [function for function, _, _ in derived["calls"][0]]
    crossed = str(derived["calls"][0][0][1])
    expect["domain_control_lines"][crossed] = [
        item for item in expect["domain_control_lines"][crossed]
        if not any(item["template"].startswith(head) and function not in
                   orders for function, head in TRANSITIONS.items())]
    made = [[entry for entry in expect["order"]
             if entry.startswith(TRANSITIONS[function])]
            for function in orders]
    require(all(len(found) == 1 for found in made),
            "anchor's order has not each transition once")
    kept = [entry for entry in expect["order"] if not any(
        entry.startswith(head) for head in TRANSITIONS.values())]
    expect["order"] = [found[0] for found in made] + kept \
        if derived["end"] == "pass" else []
    expect["counters"]["refused"] = {}
    for domain in (0, 1):
        rule = shared("check-restart", "refused_rule",
                      row["steps"][str(domain)])
        expect["counters"]["refused"][str(domain)] = rule
        for entry in expect["domain_control_lines"][str(domain)]:
            if entry["template"].startswith(restart.SHUTDOWN_HEAD):
                for key, pattern, new in (
                        ("template", r" refused=[0-9]+ ",
                         f" refused={rule['exact']} "),
                        ("regex", r"\\ refused=[0-9]+\\ ",
                         f"\\ refused={rule['exact']}\\ ")):
                    entry[key] = shared("check-restart", "once", pattern,
                                        new, entry[key])
    expect["sbi_derived"]["mgmt"] = {
        str(domain): {"exact": len(calls)}
        for domain, calls in enumerate(derived["calls"])}
    expect["concurrency"]["alternations"] = min(
        expect["concurrency"]["alternations"], derived["alternations"])
    expect["mgmt_test"] = {"row": name, "switches": row["switches"]}
    return expect


def row_pairs(args):
    """{the base's value: the row's} of each tree's SHA-256 and each launch
    register (registers())."""
    pairs = {}
    for domain in (0, 1):
        old, new = (pathlib.Path(getattr(args, f"{key}{domain}")).read_bytes()
                    for key in ("pinned", "dtb"))
        pairs[hashlib.sha256(old).hexdigest()] = \
            hashlib.sha256(new).hexdigest()
    pairs.update(registers(args))
    return pairs


def build_expect(args, row):
    """`expect`: the row's expectation, in --out."""
    expect = expect_document(shared("check-restart", "read_json",
                                    args.expect), row, row_pairs(args))
    with open(args.out, "x", encoding="utf-8", newline="\n") as handle:
        handle.write(json.dumps(expect, indent=1, sort_keys=True) + "\n")


def call_places(text):
    """A list's calls, each (its step's place from 1, its FID, its target),
    as the roles number them in their call lines."""
    return [(place, int(match[1]), int(match[2])) for place, match in (
        (place, re.fullmatch(r"C([0-9]+):([0-9]+)=-?[0-9]+", step))
        for place, step in enumerate(text.split(","), 1)) if match]


def run_lines(expect, text):
    """TEXT's lines, each (its number, its VS domain by the expectation's
    prefixes, or None for hart 0's, its text without the prefix)."""
    prefixes = [binding["prefix"] for binding in expect["domains"]]
    out = []
    for number, line in enumerate(text.split("\n"), 1):
        line = line.rstrip("\r")
        owner = next((domain for domain, prefix in enumerate(prefixes)
                      if line.startswith(prefix)), None)
        out.append((number, owner, line if owner is None else
                    line[len(prefixes[owner]):]))
    return out


def judged(row, expect, text):
    """(facts, findings) of a run of ROW: EXPECT its expectation (refused
    where it is not the row's), TEXT its capture; the rules of the module's
    docstring, each fact once. A control's VS domain 0 may end after its
    first call (its run fails); each call of it that it made is judged,
    a NOHOLD control's never answered."""
    require(expect.get("image") == row["name"] and expect.get(
        "mgmt_test") == {"row": row["name"], "switches": row["switches"]},
        f"the expectation is not row {row['name']}'s")
    derived, fids = derive(row), tool("check-restart").FUNCTIONS
    test, word = row["kind"] == "test", MOVED_WORDS[derived["crossing"]]
    nohold = not test and derived["end"]["fail"] == "tick"
    calls, mgmts, answers = ({0: [], 1: []} for _ in range(3))
    last, ended, took, failed, detail = {}, [], {}, None, None
    for number, owner, body in run_lines(expect, text):
        if owner is not None:
            last[owner] = number
            for pattern, seen in ((CALL_LINE, calls), (DONE_LINE, answers)):
                match = pattern.fullmatch(body)
                if match:
                    seen[owner].append((number, match))
            if owner == 0 and body == RESULT_PASS:
                ended.append(number)
            continue
        match, moving = MGMT_LINE.fullmatch(body), MOVED_LINE.fullmatch(body)
        if match:
            mgmts[int(match[1])].append((number, match))
        elif moving:
            took.setdefault(moving[1], (number, int(moving[2])))
        elif failed is None and body.startswith(FAIL_HEAD):
            failed = (number, body)
        elif failed and detail is None and body.startswith(DETAIL_HEAD):
            detail = (number, body)
    findings = []
    for domain in (0, 1):
        want = call_places(row["steps"][str(domain)])
        got = [tuple(int(match[at]) for at in (1, 2, 3))
               for _, match in calls[domain]]
        whole = test or domain == 1
        if got != want and (whole or not got or got != want[:len(got)]):
            findings.append(f"VS domain {domain}'s calls (place, FID, "
                            f"target) {got}, not its list's {want}" +
                            ("" if whole else " or a first part of them"))
        if nohold and domain == 0:
            if mgmts[0] or answers[0]:
                findings.append(f"VS domain 0's order answered in a NOHOLD "
                                f"control: {len(mgmts[0])} management lines "
                                f"and {len(answers[0])} answer lines")
        elif len(mgmts[domain]) != len(got):
            findings.append(f"VS domain {domain}: {len(got)} call lines and "
                            f"{len(mgmts[domain])} management lines")
        for (at, call), (where, line) in zip(calls[domain], mgmts[domain]):
            if (fids[line[2]], int(line[3])) != (int(call[2]), int(
                    call[3])) or where < at:
                findings.append(f"line {where}: VS domain {domain}'s "
                                f"management line, not its call's of line "
                                f"{at} after it")
    if answers[1]:
        findings.append(f"line {answers[1][0][0]}: VS domain 1's call "
                        f"answered: its guest ran again")
    if calls[1] and last[1] != calls[1][-1][0]:
        findings.append(f"line {last[1]}: VS domain 1's guest printed after "
                        f"its call's line {calls[1][-1][0]}")
    if (len(answers[0]) != len(calls[0])) if test else (
            len(answers[0]) > len(calls[0])):
        findings.append(f"VS domain 0: {len(calls[0])} call lines and "
                        f"{len(answers[0])} answer lines")
    for (at, answer), (where, line), (_, call) in zip(answers[0], mgmts[0],
                                                      calls[0]):
        if answer.group(1, 2) != call.group(1, 2) or answer[3] != line[4] or \
                answer[4] != "1" or at < where:
            findings.append(f"line {at}: VS domain 0's answer, not its call "
                            f"n={call[1]}'s, result {line[4]}, after line "
                            f"{where}")
    if test and not ended:
        findings.append("VS domain 0's guest printed no RESULT pass")
    pair = [took.get(kind, (None, None))[1] for kind in ("PAUSED",
                                                         "TERMINATED")]
    if test and derived["crossing"] == "pause" and (
            None in pair or pair[0] != pair[1]):
        findings.append(f"VS domain 1's DOMAIN_PAUSED and DOMAIN_TERMINATED "
                        f"exits= {pair}, not one value: an exit between its "
                        f"pause and its termination")
    moved = took.get(word, (None,))[0]
    if not test and not nohold and not (failed and moved and
                                        failed[0] > moved):
        findings.append(f"the run did not fail after VS domain 1's DOMAIN_"
                        f"{word} line")
    if nohold and not (failed and not took):
        findings.append("the run did not fail at VS domain 1's call, before "
                        "any transition of it")
    firsts = [mgmts[domain][0][1] if mgmts[domain] else None
              for domain in (0, 1)]
    if None in firsts:
        order = "posted order unseen"
    else:
        ticks = [int(line[5], 16) for line in firsts]
        first = None if ticks[0] == ticks[1] else ticks.index(min(ticks))
        order = (f"posted first={'none' if first is None else first} gap="
                 f"{abs(ticks[0] - ticks[1])} order=" + (
                     "equal" if first is None else "declared" if first ==
                     derived["first"] else "other"))
    facts = [f"row {row['name']} kind={row['kind']} crossing="
             f"{derived['crossing']} declared_first={derived['first']}",
             order] + [f"line {item[0]}: {item[1]}"
                       for item in (failed, detail) if item]
    return facts, findings


def run_judge(args):
    """`judge`: the run's record in --out: its facts, a line for each
    finding, and last its verdict; status 0 for a pass."""
    try:
        rows = load_tests(args.tests, args.mgmt)
        require(args.row in rows, f"tests.json has no {args.row}")
        facts, findings = judged(rows[args.row], shared(
            "check-restart", "read_json", args.expect), pathlib.Path(
                args.console).read_text(encoding="utf-8", errors="replace"))
    except (Refused, KeyError, IndexError, TypeError, ValueError,
            OSError) as error:
        facts, findings = [], [f"{type(error).__name__}: {error}"]
    word = "FAIL" if findings else "PASS"
    pathlib.Path(args.out).write_text("\n".join(
        facts + [f"finding {text}" for text in findings] + [
            f"BE_MVP_MGMT: {word} findings={len(findings)}"]) + "\n",
        encoding="utf-8")
    return 0 if word == "PASS" else 1


def run_build(args):
    """`rows`, `dtb`, `header`, and `expect`; one FAIL line on stderr and
    status 1 for an input that is refused."""
    try:
        rows = load_tests(args.tests, args.mgmt)
        if args.command == "rows":
            text = " ".join(row_tokens(rows, switch_bits(args.mgmt)))
            sys.stdout.write(text + "\n")
            return 0
        require(args.row in rows, f"tests.json has no {args.row}")
        {"dtb": build_tree, "header": build_header,
         "expect": build_expect}[args.command](args, rows[args.row])
    except (Refused, KeyError, TypeError, ValueError, OSError) as error:
        print(f"BE_MVP_MGMT: FAIL {type(error).__name__}: {error}",
              file=sys.stderr)
        return 1
    return 0


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--scratch")
    commands = parser.add_subparsers(dest="command")
    for name, keys in (("rows", ()),
                       ("dtb", ("--row", "--pinned", "--dtc", "--out")),
                       ("header", HEADER_KEYS + ("--config", "--report")),
                       ("expect", HEADER_KEYS + ("--expect",)),
                       ("judge", ("--row", "--expect", "--console",
                                  "--out"))):
        command = commands.add_parser(name)
        for key in ("--tests", "--mgmt") + keys:
            command.add_argument(key, required=True)
        if name == "dtb":
            command.add_argument("--domain", type=int, choices=(0, 1),
                                 required=True)
    args = parser.parse_args(argv)
    if args.self_test:
        if not args.scratch:
            parser.error("--self-test needs --scratch")
        return self_test(pathlib.Path(args.scratch))
    if args.command == "judge":
        return run_judge(args)
    if args.command:
        return run_build(args)
    parser.error("a command, or --self-test")
    return 2


def fixture_entry(text):
    """TEXT, a line of hart 0's in an expectation's form."""
    return {"template": text, "regex": "^" + re.escape(text).replace(
        "<N>", "[0-9]+").replace("<T>", "0x[0-9a-f]+") + "$"}


def fixture_row(domain, seq, function, target, result, state):
    """A management row of anchor's form, the test's own encoding of it."""
    return {"fid": ("pause", "terminate").index(function),
            "fid_name": function, "result": result, "seq": seq,
            "target": target, "target_state": state,
            "line": fixture_entry(
                f"BE_MVP:MGMT hart={domain + 1} domain={domain} seq={seq} "
                f"fid={function} target={target} result={result} "
                f"target_state={state} ticks=<T> service=<T>")}


def fixture_base(floor=8):
    """A small expectation of anchor's form, the fields that a row's is
    made from: each VS domain's binding and lines (its program's beyond its
    init's second), VS domain 0's shutdown line and VS domain 1's
    transitions, the run budget and the launch lines, the trees' ranges,
    each requester's management rows (more than a row needs), the order,
    the counters, the keyed requests, and the floor of alternations."""
    restart, domains, lines = tool("check-restart"), [], {}
    for n, (role, deny) in enumerate((("host", "0x84001ff8"),
                                      ("prot", "0x84000ff8"))):
        args = (f"console=hvc0 -- be.guest={n} be.role={role} be.pages="
                f"0x84000000,0x84001000,0x84002000 be.deny=store@{deny}")
        domains.append({"hart": n + 1, "bootargs": args})
        lines[str(n)] = ["[<s>] Linux", restart.KERNEL + args,
                         "MVPINIT 01 START guest=<g> pid=1",
                         "MVPINIT 02 UNAME release=7.2.0 machine=riscv64",
                         f"MVPINIT 07 PAGES role={role} count=2"]
    paused, ended = ("BE_MVP:12 DOMAIN_PAUSED hart=2 domain=1 by=0",
                     "BE_MVP:12 DOMAIN_TERMINATED hart=2 domain=1 by=0")
    return {
        "schema": EXPECT_SCHEMA, "scenario": "anchor", "image": "anchor",
        "domains": domains, "domain_lines": lines, "domain_control_lines": {
            "0": [fixture_entry(f"{restart.SHUTDOWN_HEAD}hart=1 domain=0 "
                                f"srst=1 refused=1 lines=<N> ticks=<T>")],
            "1": [fixture_entry("BE_MVP:11 TICK_PROBE hart=2 domain=1"),
                  fixture_entry(f"{paused} exits=<N> ticks=<T>"),
                  fixture_entry(f"{ended} exits=<N> sha256={'dd' * 32} "
                                f"ticks=<T>")]},
        "control_lines": [fixture_entry(
            "BE_MVP:07 BLOCKS_PUBLISHED budget_ticks=0x100000000")] + [
            fixture_entry(f"BE_MVP:06 LAUNCH domain={n} register={word * 32}")
            for n, word in enumerate(("cc", "dd"))],
        "log": {"ranges": [{"object": "device-tree", "domain": n, "source":
                            f"guest/mvp-guest-g{n}-anchor.dtb",
                            "digest": word * 32}
                           for n, word in enumerate(("aa", "bb"))]},
        "outcome": {"pass": True}, "requests": {"messages": []},
        "mgmt": {"0": [fixture_row(0, 1, "pause", 0, -4, "-"),
                       fixture_row(0, 2, "pause", 1, 0, "paused"),
                       fixture_row(0, 3, "terminate", 1, 0, "terminated")],
                 "1": [fixture_row(1, 1, "terminate", 0, -4, "-"),
                       fixture_row(1, 2, "pause", 0, -4, "-")]},
        "order": [paused, ended, "BE_MVP:12 DOMAIN_SHUTDOWN hart=1 domain=0",
                  "BE_MVP:13 RUN_COMPLETE"],
        "counters": {"refused": {"exact": 1}},
        "sbi_derived": {"mgmt": {"0": {"exact": 3}, "1": {"exact": 2}}},
        "concurrency": {"alternations": floor, "overlap": "half-of-shorter"}}


def fixture_run(row, ticks=None):
    """A run of ROW as the judge's cases have it: its lines, hart 0's and
    its guests' (prefixed), in an order that a run prints them: VS domain
    1's call and VS domain 0's first, VS domain 1's management line, the
    transition and VS domain 0's line of each order, VS domain 0's
    answers; then a test's RESULT pass and shutdown, or a NOPARK control's
    FAIL and DETAIL after its first order, or a NOHOLD control's before
    any. TICKS, each VS domain's first request's; by default the row's
    declared first the earlier."""
    derived, names = derive(row), ("pause", "terminate")
    places = [call_places(row["steps"][str(domain)]) for domain in (0, 1)]
    ticks = ticks or [0x100 + 0x10 * (domain != derived["first"])
                      for domain in (0, 1)]

    def call(domain, place, fid, target):
        return (f"BE_MVP_G{domain}: MVPINIT 23 CALL n={place} fid={fid} "
                f"target={target} bits=0x0 count=0 time={place}")

    def line(domain, seq, fid, target, result, state, tick):
        return (f"BE_MVP:MGMT hart={domain + 1} domain={domain} seq={seq} "
                f"fid={names[fid]} target={target} result={result} "
                f"target_state={state} ticks={tick:#x} service=0x1")
    out = [call(1, *places[1][0]), call(0, *places[0][0]),
           line(1, 1, *places[1][0][1:], -4, "-", ticks[1])]
    if "NOHOLD" in row["switches"]:
        return out + ["BE_MVP:FAIL tick",
                      f"BE_MVP:DETAIL domain=1 hart=2 cause={HOLD_CAUSE:#x}"]
    for seq, (place, fid, target) in enumerate(places[0], 1):
        if seq > 1:
            out.append(call(0, place, fid, target))
        word = MOVED_WORDS[names[fid]]
        out += [f"BE_MVP:12 DOMAIN_{word} hart=2 domain=1 by=0 exits=9 "
                f"ticks={0x300 + seq:#x}", line(
                    0, seq, fid, target, 0, word.lower(),
                    ticks[0] if seq == 1 else 0x200 + seq)]
        if row["kind"] == "control":
            return out + ["BE_MVP:FAIL exception", "BE_MVP:DETAIL domain=1 "
                          "hart=2 cause=0x8000000000000005"]
        out.append(f"BE_MVP_G0: MVPINIT 23 DONE n={place} fid={fid} error=0 "
                   f"value=0x0 expect=0 ok=1 count=0 time={place}")
    return out + ["BE_MVP_G0: MVPINIT 05 RESULT pass",
                  "BE_MVP:14 SHUTDOWN type=0 reason=0"]


def judge_cases(rows, work, check, refuses, attempt):
    """The self-test's cases of the judge and of the commands (self_test(),
    whose ROWS, scratch WORK, CHECK, REFUSES, and ATTEMPT they take)."""
    # The judge, on runs made here (fixture_run()): each row's passes, with
    # the order record; each witness's smallest edit fails for its own
    # finding.
    def marked(name):
        return {"image": name, "mgmt_test": {"row": name, "switches": rows[
            name]["switches"]}, "domains": [{"prefix": f"BE_MVP_G{domain}: "}
                                            for domain in (0, 1)]}

    def judge(name, lines, words=None, fact=None):
        out = attempt(lambda: judged(rows[name], marked(name),
                                     "\n".join(lines)))
        return not isinstance(out, str) and (
            not out[1] if words is None else any(
                words in text for text in out[1])) and (
                    fact is None or any(fact in text for text in out[0])), out

    def edit(lines, head, old, new, index=0):
        at = [n for n, text in enumerate(lines) if text.startswith(head)]
        out = list(lines)
        out[at[index]] = out[at[index]].replace(old, new, 1)
        return out

    def drop(lines, head, index=0):
        out = list(lines)
        del out[[n for n, text in enumerate(lines)
                 if text.startswith(head)][index]]
        return out

    def swap(lines, first, second):
        out = list(lines)
        at = [next(n for n, text in enumerate(lines) if text.startswith(head))
              for head in (first, second)]
        out[at[0]], out[at[1]] = out[at[1]], out[at[0]]
        return out
    runs = {name: fixture_run(row) for name, row in rows.items()}
    g0, g1, mgmt = "BE_MVP_G0: ", "BE_MVP_G1: ", "BE_MVP:MGMT "
    call0, call1 = g0 + "MVPINIT 23 CALL", g1 + "MVPINIT 23 CALL"
    done0, line1 = g0 + "MVPINIT 23 DONE", mgmt + "hart=2"
    for name in rows:
        test, nohold = name.startswith("t-"), "NOHOLD" in rows[name][
            "switches"]
        facts = ["order=declared"] if test else [
            "posted order unseen" if nohold else "order=declared",
            "BE_MVP:FAIL " + ("tick" if nohold else "exception"),
            "BE_MVP:DETAIL domain=1 hart=2"]
        check(f"the judge, {name}'s run", lambda: all(
            judge(name, runs[name], None, fact)[0] for fact in facts),
            lambda: judge(name, runs[name])[1])
    pause, ended = runs["t-crossing-pause"], runs["t-crossing-terminate"]
    control, stopped = runs["c-crossing-pause"], runs["c-crossing-terminate"]
    first_c, first_t = runs["c-order-first-pause"], runs[
        "t-order-first-pause"]
    check("the judge, a run with the console's line ends", lambda: judge(
        "t-crossing-pause", [text + "\r" for text in pause], None,
        "order=declared")[0], lambda: judge("t-crossing-pause", [
            text + "\r" for text in pause])[1])
    whole = ("VS domain 1's calls (place, FID, target) [(1, 1, 0)], not its "
             "list's [(1, 0, 0)]")
    check("the judge, a control's VS domain 1 held to its whole list",
          lambda: whole in judge("c-crossing-pause", edit(
              control, call1, "fid=0", "fid=1"))[1][1],
          lambda: judge("c-crossing-pause", edit(
              control, call1, "fid=0", "fid=1"))[1])
    for name, row, lines, words, fact in (
            ("the order other", "t-crossing-pause", fixture_run(rows[
                "t-crossing-pause"], [0x100, 0x110]), None,
             "posted first=0 gap=16 order=other"),
            ("the order equal", "t-crossing-terminate", fixture_run(rows[
                "t-crossing-terminate"], [0x100, 0x100]), None,
             "posted first=none gap=0 order=equal"),
            ("the order unseen", "t-crossing-terminate", drop(
                ended, mgmt + "hart=1"), "1 call lines and 0 management",
             "posted order unseen"),
            ("a call missing", "t-crossing-pause", drop(pause, call0, 1),
             "VS domain 0's calls", None),
            ("a call at another place", "t-crossing-pause", edit(
                pause, call0, "n=4", "n=3"), "VS domain 0's calls", None),
            ("a call of another target", "t-crossing-terminate", edit(
                ended, call0, "target=1", "target=0"), "VS domain 0's calls",
             None),
            ("VS domain 1's call of another function", "t-crossing-pause",
             edit(pause, call1, "fid=0", "fid=1"), "VS domain 1's calls",
             None),
            ("a control's VS domain 0 without its first call",
             "c-crossing-pause", drop(control, call0),
             "or a first part of them", None),
            ("a control's VS domain 0 with another first call",
             "c-crossing-pause", edit(control, call0, "n=4", "n=5"),
             "or a first part of them", None),
            ("a management line more", "t-crossing-terminate", ended + [
                ended[2]], "1 call lines and 2 management", None),
            ("a management line before its call", "t-crossing-pause", swap(
                pause, call1, line1), "management line, not its call's",
             None),
            ("a management line of another function", "t-crossing-terminate",
             edit(ended, mgmt + "hart=1", "fid=terminate", "fid=pause"),
             "management line, not its call's", None),
            ("a management line of another target", "t-crossing-terminate",
             edit(ended, mgmt + "hart=1", "target=1", "target=0"),
             "management line, not its call's", None),
            ("an answer of another result", "t-crossing-pause", edit(
                pause, done0, "error=0", "error=-4"), "VS domain 0's answer",
             None),
            ("an answer not ok", "t-crossing-terminate", edit(
                ended, done0, "ok=1", "ok=0"), "VS domain 0's answer", None),
            ("an answer before its management line", "t-crossing-terminate",
             swap(ended, mgmt + "hart=1", done0), "VS domain 0's answer",
             None),
            ("an answer of another call", "t-crossing-terminate", edit(
                ended, done0, "n=3", "n=9"), "VS domain 0's answer", None),
            ("an answer of another function", "t-crossing-terminate", edit(
                ended, done0, "fid=1", "fid=0"), "VS domain 0's answer",
             None),
            ("an answer of the ioctl's form", "t-crossing-terminate", edit(
                ended, done0, "error=0 value=0x0 expect=0 ok=1", "ioctl=5"),
             "VS domain 0's answer", None),
            ("a test's call unanswered", "t-crossing-pause", drop(
                pause, done0, 1), "2 call lines and 1 answer lines", None),
            ("a control's answers more than its calls", "c-crossing-terminate",
             stopped + [done0 + " n=3 fid=1 error=0 value=0x0 expect=0 ok=1 "
                        "count=0 time=3"] * 2,
             "1 call lines and 2 answer lines", None),
            ("VS domain 1's call answered", "t-crossing-pause", pause + [
                g1 + "MVPINIT 23 DONE n=1 fid=0 error=-4 value=0x0 "
                "expect=-4 ok=1 count=0 time=2"], "its guest ran again",
             None),
            ("VS domain 1's guest after its call", "c-crossing-terminate",
             stopped + [g1 + "MVPINIT 05 RESULT pass"],
             "printed after its call", None),
            ("a test without RESULT pass", "t-crossing-terminate", drop(
                ended, g0 + "MVPINIT 05"), "no RESULT pass", None),
            ("a control's FAIL before VS domain 1's transition",
             "c-crossing-pause", swap(control, "BE_MVP:12", "BE_MVP:FAIL"),
             "did not fail after VS domain 1's DOMAIN_PAUSED", None),
            ("a control without FAIL", "c-crossing-terminate", drop(
                stopped, "BE_MVP:FAIL"),
             "did not fail after VS domain 1's DOMAIN_TERMINATED", None),
            ("a control's transition of the other kind", "c-crossing-pause",
             edit(control, "BE_MVP:12", "DOMAIN_PAUSED", "DOMAIN_TERMINATED"),
             "did not fail after VS domain 1's DOMAIN_PAUSED", None),
            ("an exit between the pause and the termination",
             "t-crossing-pause",
             edit(pause, "BE_MVP:12 DOMAIN_TERMINATED", "exits=9",
                  "exits=10"), "exits= [9, 10], not one value", None),
            ("the termination's transition missing", "t-crossing-pause",
             drop(pause, "BE_MVP:12 DOMAIN_TERMINATED"),
             "exits= [9, None], not one value", None),
            ("both transitions missing", "t-crossing-pause", drop(drop(
                pause, "BE_MVP:12 DOMAIN_TERMINATED"), "BE_MVP:12 DOMAIN_"),
             "exits= [None, None], not one value", None),
            ("a NOHOLD control's order delivered", "c-order-first-pause",
             first_c[:3] + [next(text for text in first_t if text.startswith(
                 mgmt + "hart=1"))] + first_c[3:],
             "VS domain 0's order answered in a NOHOLD control", None),
            ("a NOHOLD control's order answered", "c-order-first-pause",
             first_c + [next(text for text in first_t
                             if text.startswith(done0))],
             "VS domain 0's order answered in a NOHOLD control", None),
            ("a NOHOLD control's transition", "c-order-first-pause",
             first_c[:3] + [next(text for text in first_t if text.startswith(
                 "BE_MVP:12"))] + first_c[3:],
             "did not fail at VS domain 1's call", None),
            ("a NOHOLD control that passes", "c-order-first-pause", first_t,
             "did not fail at VS domain 1's call", None),
            ("a NOHOLD control without FAIL", "c-order-apart-terminate",
             drop(runs["c-order-apart-terminate"], "BE_MVP:FAIL"),
             "did not fail at VS domain 1's call", None)):
        check(f"the judge, {name}", lambda: judge(row, lines, words, fact)[
            0], lambda: judge(row, lines, words, fact)[1])
    for name, change in (
            ("another row's expectation", marked("c-crossing-pause")),
            ("an expectation of another image", {"image": "c-crossing-pause"}),
            ("an expectation with another row's mark", {"mgmt_test": marked(
                "c-crossing-pause")["mgmt_test"]}),
            ("an expectation with other switches", {"mgmt_test": {
                "row": "t-crossing-pause", "switches": ["ORDER_QUEUE",
                                                        "NOPARK"]}})):
        refuses(f"the judge, {name}", lambda: judged(
            rows["t-crossing-pause"], dict(marked("t-crossing-pause"),
                                           **change), "\n".join(pause)),
                "is not row t-crossing-pause's")

    # The commands.
    def command(*words):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            status = attempt(lambda: main(list(words)))
        return status, out.getvalue(), err.getvalue()
    status, out, err = command("rows", "--tests", str(TESTS), "--mgmt",
                               str(MGMT_H))
    check("the rows command", lambda: status == 0 and out == " ".join(
        row_tokens(rows, switch_bits(MGMT_H))) + "\n", f"{status}: {out}")
    (work / "bad.json").write_text("{}", encoding="ascii")
    status, out, err = command("rows", "--tests", str(work / "bad.json"),
                               "--mgmt", str(MGMT_H))
    check("the rows command, a declaration refused", status == 1 and
          err.startswith("BE_MVP_MGMT: FAIL Refused: "), f"{status}: {err}")
    status, out, err = command(
        "dtb", "--tests", str(TESTS), "--mgmt", str(MGMT_H), "--row",
        "t-none", "--pinned", str(work / "pinned.dtb"), "--dtc", str(
            work / "dtc"), "--out", str(work / "none.dtb"), "--domain", "0")
    check("the dtb command, a row not declared", status == 1 and err ==
          "BE_MVP_MGMT: FAIL Refused: tests.json has no t-none\n",
          f"{status}: {err}")
    for name, row, lines, expect, finding in (
            ("a run that passes", "t-crossing-pause", pause, marked(
                "t-crossing-pause"), None),
            ("a run that fails", "t-crossing-pause", drop(
                pause, g0 + "MVPINIT 05"), marked("t-crossing-pause"),
             "VS domain 0's guest printed no RESULT pass"),
            ("another row's expectation", "t-crossing-pause", pause, marked(
                "c-crossing-pause"), "Refused: the expectation is not row "
             "t-crossing-pause's"),
            ("a row not declared", "t-none", pause, marked(
                "t-crossing-pause"), "Refused: tests.json has no t-none")):
        (work / "run.log").write_text("\n".join(lines) + "\n",
                                      encoding="ascii")
        (work / "run.json").write_text(json.dumps(expect), encoding="ascii")
        (work / "run.txt").unlink(missing_ok=True)
        status, out, err = command(
            "judge", "--tests", str(TESTS), "--mgmt", str(MGMT_H), "--row",
            row, "--expect", str(work / "run.json"), "--console", str(
                work / "run.log"), "--out", str(work / "run.txt"))
        record = attempt(lambda: (work / "run.txt").read_text(
            encoding="utf-8").splitlines())
        check(f"the judge command, {name}", lambda: (
            status, record[-1]) == (0, "BE_MVP_MGMT: PASS findings=0") and
              record[:-1] == judged(rows[row], expect, "\n".join(lines))[
                  0] if finding is None else (status, record[-2:]) == (
                      1, [f"finding {finding}",
                          "BE_MVP_MGMT: FAIL findings=1"]),
              f"{status}: {record}")


def self_test(scratch):
    """Each rule of the declaration's form refuses its case by its own
    words; what each row's lists give, for each kind of crossing and each
    form; the floor of alternations on each shape of its rule; and the
    trees, the header, and the expectation that the build's commands make,
    on small inputs made here (never a run); then the judge's and the
    commands' cases (judge_cases()). A case that raises fails as itself,
    with what it raised."""
    work = scratch / "mgmt-self-test"
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True)
    failures, count = [], [0]
    restart = tool("check-restart")

    def attempt(call):
        """CALL's value, or what it raised, as text."""
        try:
            return call()
        except Exception as error:  # a case that raises: a finding
            return f"raised {type(error).__name__}: {error}"

    def check(name, held, detail=""):
        """Case NAME: HELD, or a callable that gives it; where it fails,
        DETAIL, or a callable that gives it."""
        count[0] += 1
        try:
            held = held() if callable(held) else held
        except Exception as error:  # a case that raises: a finding
            held, detail = False, f"raised {type(error).__name__}: {error}"
        if not held:
            detail = attempt(detail) if callable(detail) else detail
            failures.append(f"{name}{': ' if detail else ''}{detail}")

    def refuses(name, call, text):
        try:
            call()
        except Refused as error:
            check(name, text in str(error), str(error))
            return
        except Exception as error:  # refused by no rule: a finding
            check(name, False, f"raised {type(error).__name__}: {error}")
            return
        check(name, False, "not refused")

    tests, rows = json.loads(TESTS.read_text(encoding="utf-8")), {}

    def declared():
        rows.update(load_tests(TESTS, MGMT_H))
        return list(rows) == [row["name"] for row in tests["rows"]] and \
            len(rows) == 12
    check("the declaration's rows", declared)
    check("the switches' bits", lambda: switch_bits(MGMT_H) == {
        "ORDER_QUEUE": 0, "NOPARK": 1, "ORDER_FIRST": 2, "APART": 3,
        "NOHOLD": 4})
    # RELEASE.md's S-06: a NOHOLD control's cause, mvp.h's for an ecall
    # from VS mode, as the images decode it.
    check("HOLD_CAUSE, mvp.h's BE_MVP_SCAUSE_VS_ECALL", lambda:
          HOLD_CAUSE == shared("check-restart", "vs_ecall_cause"))
    for name, text in (("a bit skipped", "(defined(BE_MVP_MGMT_TEST_A) << 1)"),
                       ("a switch twice", "(defined(BE_MVP_MGMT_TEST_A) << 0)"
                        " | (defined(BE_MVP_MGMT_TEST_A) << 1)")):
        (work / "switches.h").write_text(text + "\n", encoding="ascii")
        refuses(f"the switches' header, {name}", lambda: switch_bits(
            work / "switches.h"), "are not bits 0 to n - 1, once each")
    ahead, apart = "ORDER_QUEUE,ORDER_FIRST", "ORDER_QUEUE,ORDER_FIRST,APART"
    check("the tokens", lambda: row_tokens(rows, switch_bits(MGMT_H)) == [
        "t-crossing-pause:test:ORDER_QUEUE:0x1",
        "c-crossing-pause:control:ORDER_QUEUE,NOPARK:0x3",
        "t-crossing-terminate:test:ORDER_QUEUE:0x1",
        "c-crossing-terminate:control:ORDER_QUEUE,NOPARK:0x3"] + [
            token for kind in ("pause", "terminate") for token in (
                f"t-order-first-{kind}:test:{ahead}:0x5",
                f"c-order-first-{kind}:control:{ahead},NOHOLD:0x15",
                f"t-order-apart-{kind}:test:{apart}:0xd",
                f"c-order-apart-{kind}:control:{apart},NOHOLD:0x1d")])

    def refused(name, change, text, raw=None):
        copy = json.loads(json.dumps(tests))
        if change:
            change(copy)
        path = work / f"tests-{count[0]}.json"
        path.write_text(raw or json.dumps(copy, indent=1), encoding="utf-8")
        refuses(f"the declaration, {name}", lambda: load_tests(
            path, MGMT_H), text)

    def steps(index, domain, text):
        return lambda t: t["rows"][index]["steps"].update({domain: text})

    def both(switch):
        return lambda t: [t["rows"][index]["switches"].insert(1, switch)
                          for index in (0, 1)]
    form = "is not the management path's tests' declaration"
    alone, ahead_only = ("NOPARK or NOHOLD a control's alone",
                         "APART and NOHOLD ORDER_FIRST's")
    for name, change, text in (
            ("a key more", lambda t: t.update(x=1), form),
            ("another item", lambda t: t.update(item=190), form),
            ("the item not a number", lambda t: t.update(item="191"), form),
            ("another scenario", lambda t: t.update(scenario="restart"),
             form),
            ("no row", lambda t: t.update(rows=[]), form),
            ("an unknown key", lambda t: t["rows"][0].update(x=1),
             "its keys"),
            ("a key missing", lambda t: t["rows"][0].pop("switches"),
             "its keys"),
            ("a name not its kind's", lambda t: t["rows"][0].update(
                kind="control"), "its name, by its kind"),
            ("an unknown kind", lambda t: t["rows"][0].update(kind="run"),
             "its name, by its kind"),
            ("an unknown switch", lambda t: t["rows"][0]["switches"].append(
                "NONE"), "src/mvp-mgmt-test.h's, each once"),
            ("a switch twice", lambda t: t["rows"][0]["switches"].append(
                "ORDER_QUEUE"), "src/mvp-mgmt-test.h's, each once"),
            ("a test with NOPARK", lambda t: t["rows"][0]["switches"].append(
                "NOPARK"), alone),
            ("a test with NOHOLD", lambda t: t["rows"][4]["switches"].append(
                "NOHOLD"), alone),
            ("a control without NOPARK", lambda t: t["rows"][1].update(
                switches=["ORDER_QUEUE"]), alone),
            ("a control with NOPARK and NOHOLD", lambda t: t["rows"][5][
                "switches"].append("NOPARK"), "one of them"),
            ("a row without ORDER_QUEUE", lambda t: t["rows"][1].update(
                switches=["NOPARK"]), "ORDER_QUEUE in each"),
            ("ORDER_FIRST with NOPARK", both("ORDER_FIRST"),
             "ORDER_FIRST not NOPARK's"),
            ("APART without ORDER_FIRST", both("APART"), ahead_only),
            ("NOHOLD without ORDER_FIRST", lambda t: t["rows"][1].update(
                switches=["ORDER_QUEUE", "NOHOLD"]), ahead_only),
            ("a control's switches not its test's and one more", lambda t: t[
                "rows"][7].update(switches=["ORDER_QUEUE", "ORDER_FIRST",
                                            "NOHOLD"]),
             "c-order-apart-pause: not its test's switches and one more"),
            ("a control's switches its test's with one more inside",
             lambda t: t["rows"][5].update(switches=[
                 "ORDER_QUEUE", "ORDER_FIRST", "APART", "NOHOLD"]),
             "c-order-first-pause: not its test's switches and one more"),
            ("a control's switches its test's in another order", lambda t: t[
                "rows"][7].update(switches=["ORDER_QUEUE", "APART",
                                            "ORDER_FIRST", "NOHOLD"]),
             "c-order-apart-pause: not its test's switches and one more"),
            ("a third VS domain", lambda t: t["rows"][0]["steps"].update(
                {"2": "E"}), "each VS domain's script"),
            ("a script not a string", steps(0, "1", 7),
             "each VS domain's script"),
            ("VS domain 0's handshake missing", steps(0, "0", "C1:1=0,E"),
             "VS domain 0's script is not"),
            ("VS domain 0's end missing", steps(0, "0", "S1,A1,C1:1=0"),
             "VS domain 0's script is not"),
            ("a stage in VS domain 1's", steps(0, "1", "S1,C0:0=-4,E"),
             "VS domain 1's script is not"),
            ("a number with a leading zero", steps(0, "1", "C0:0=-04,E"),
             "VS domain 1's script is not"),
            ("two calls of VS domain 1's", steps(0, "1",
                                                 "C0:0=-4,C1:0=-4,E"),
             "VS domain 1's script is not"),
            ("a call of no request", steps(0, "0",
                                           "S1,A1,W200,C0:1=0,C7:1=0,E"),
             "a call of no management request"),
            ("a pause not followed by a termination", steps(
                0, "0", "S1,A1,W200,C0:1=0,E"), "VS domain 0's orders"),
            ("a termination followed by an order", steps(
                2, "0", "S1,A1,C1:1=0,C0:1=0,E"), "VS domain 0's orders"),
            ("an order of VS domain 0 itself", steps(
                2, "0", "S1,A1,C1:0=0,E"), "VS domain 0's orders"),
            ("an order that expects a refusal", steps(
                2, "0", "S1,A1,C1:1=-4,E"), "VS domain 0's orders"),
            ("VS domain 1's call answered", steps(0, "1", "C0:0=0,E"),
             "VS domain 1's call"),
            ("VS domain 1's call of itself", steps(0, "1", "C0:1=-4,E"),
             "VS domain 1's call"),
            ("VS domain 1's resume of VS domain 0", steps(0, "1",
                                                          "C2:0=-4,E"),
             "VS domain 1's call"),
            ("neither list waits", steps(0, "0", "S1,A1,C0:1=0,C1:1=0,E"),
             "neither list waits"),
            ("both lists wait", steps(2, "0", "S1,A1,W200,C1:1=0,E"),
             "both lists wait"),
            ("a wait above the guests' rule", steps(
                0, "0", "S1,A1,W60001,C0:1=0,C1:1=0,E"), "a wait above"),
            ("a control's lists not its test's", lambda t: t["rows"][
                1]["steps"].update({"0": "S1,A1,W100,C0:1=0,C1:1=0,E"}),
             "no c-crossing-pause of its lists"),
            ("a control without its test", lambda t: t["rows"].pop(0),
             "no t-crossing-pause"),
            ("a test without its control", lambda t: t["rows"].pop(1),
             "no c-crossing-pause"),
            ("a row twice", lambda t: t["rows"].append(t["rows"][0]),
             "twice"),
            ("a row not an object", lambda t: t["rows"].append(1),
             "a row that is not an object")):
        refused(name, change, text)
    refused("a key twice", None, "a key twice", raw='{"schema": "a", '
            '"schema": "b"}')

    # What each row's lists give, for each kind of crossing and form.
    pause = [("pause", 1, 0), ("terminate", 1, 0)]
    for name, crossing, first, orders, end in (
            ("t-crossing-pause", "pause", 1, pause, "pass"),
            ("c-crossing-pause", "pause", 1, pause,
             {"fail": "exception", "domain": 1}),
            ("t-crossing-terminate", "terminate", 0, pause[1:], "pass"),
            ("c-crossing-terminate", "terminate", 0, pause[1:],
             {"fail": "exception", "domain": 1}),
            ("t-order-apart-pause", "pause", 1, pause, "pass"),
            ("c-order-first-pause", "pause", 1, pause,
             {"fail": "tick", "domain": 1}),
            ("c-order-apart-terminate", "terminate", 0, pause[1:],
             {"fail": "tick", "domain": 1})):
        check(f"what {name}'s lists give", lambda: derive(rows[name]) == {
            "crossing": crossing, "first": first, "calls": [
                orders, [("pause", 0, -4)]], "end": end,
            "alternations": 2}, lambda: derive(rows[name]))
    for after, handshake, want in (
            ((True, False), True, 2), ((True, False), False, 1),
            ((True, True), True, 2), ((True, True), False, 2),
            ((False, False), True, 1), ((False, False), False, 1),
            ((False, True), True, 1), ((False, True), False, 1)):
        check(f"the alternations, {after}, handshake {handshake}",
              lambda: alternations(after, handshake) == want,
              lambda: alternations(after, handshake))

    # The dtb command, by stand-ins of the tool lock's dtc, as
    # check-restart.py's self-test has them.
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
    base = fixture_base()

    def source(domain):
        return '/dts-v1/;\n\n/ {\n\tbootargs = "' + base["domains"][
            domain]["bootargs"] + '";\n};\n'

    def tree(domain, text=None, size=0x200, dtc="dtc"):
        text = text or source(domain)
        (work / "pinned.dtb").write_bytes(text.encode() + bytes(
            size - len(text)))
        build_tree(argparse.Namespace(
            pinned=str(work / "pinned.dtb"), dtc=str(work / dtc),
            out=str(work / "row.dtb"), domain=domain),
            rows["t-crossing-pause"])
        return (work / "row.dtb").read_bytes()
    for domain, role, deny, script in (
            (0, "host", "0x84001ff8", "S1,A1,W200,C0:1=0,C1:1=0,E"),
            (1, "prot", "0x84000ff8", "C0:0=-4,E")):
        made, want = attempt(lambda: tree(domain)), (
            f'/dts-v1/;\n\n/ {{\n\tbootargs = "console=hvc0 -- be.guest='
            f'{domain} be.role=restart-{role} be.pages=0x84000000,'
            f'0x84001000 be.deny=store@{deny} be.steps={script}";\n}};\n')
        check(f"the dtb command, VS domain {domain}", lambda: isinstance(
            made, bytes) and len(made) == 0x200 and made.split(bytes(1))[
                0].decode() == want, made)
    refuses("the dtb command, a tree past the pinned size", lambda: tree(
        0, size=len(source(0)) + 1), "does not decompile")
    refuses("the dtb command, a source that does not come back", lambda:
            tree(0, dtc="dtc-lossy"), "does not decompile")
    refuses("the dtb command, a tree without bootargs", lambda: tree(
        0, text="/dts-v1/;\n"), "not one bootargs")
    for name, text in (
            ("another VS domain's role", base["domains"][1]["bootargs"]),
            ("a word more", base["domains"][0]["bootargs"] + " be.x=1"),
            ("two pages", base["domains"][0]["bootargs"].replace(
                ",0x84002000", "")),
            ("no init's arguments", "console=hvc0")):
        refuses(f"the bootargs, {name}", lambda text=text: row_bootargs(
            text, rows["t-crossing-pause"], 0), "are not anchor's role's")

    # The header command: the row's registers, computed here from the
    # chain's own definition (each part's SHA-256 into the register), in
    # the plain block alone.
    def chain(*parts):
        register = bytes(32)
        for part in parts:
            register = hashlib.sha256(
                register + hashlib.sha256(part).digest()).digest()
        return register.hex()
    kernel, files = b"K" * 64, [bytes([n + 1]) * 48 for n in range(4)]
    page = bytes.fromhex("42" * 32).ljust(0x1000, b"\0")
    old = [chain(kernel, files[0]), chain(kernel, files[1], page)]
    new = [chain(kernel, files[2]), chain(kernel, files[3], page)]
    for name, data in zip(("pinned0", "pinned1", "dtb0", "dtb1"), files):
        (work / f"{name}.dtb").write_bytes(data)
    (work / "Image").write_bytes(kernel)
    (work / "mvp-config.c").write_text("config\n", encoding="ascii")
    (work / "report.json").write_text("{}\n", encoding="ascii")

    def blocks(values):
        return "".join(shared("check-io", "register_block", index, word)
                       for index, word in enumerate(values))
    defines = ("#define BE_MVP_SCENARIO_SECRET_PAGE\tBE_MVP_C(2)\n"
               "#define BE_MVP_SCENARIO_PAGE2_BYTES\tBE_MVP_C(0x1000)\n"
               "#define BE_MVP_SCENARIO_MEASURED_DOMAIN\tBE_MVP_C(1)\n"
               "#define BE_MVP_SCENARIO_SECRET_HEX \\\n\t\"" + "42" * 32 +
               "\"\n")
    variant = "#if defined(X)\n" + blocks(old)
    header = defines + variant + "#else\n" + blocks(old) + "#endif\n"

    def made_header(text=header):
        (work / "anchor.h").write_text(text, encoding="ascii")
        args = argparse.Namespace(
            scenario_header=str(work / "anchor.h"), kernel=str(
                work / "Image"), out=str(work / "row"), config=str(
                    work / "mvp-config.c"), report=str(work / "report.json"),
            **{name: str(work / f"{name}.dtb")
               for name in ("pinned0", "pinned1", "dtb0", "dtb1")})
        build_header(args, rows["t-crossing-pause"])
        return args
    args = attempt(made_header)
    check("the header command", lambda: not isinstance(args, str) and (
        work / "row" / "mvp-scenario.h").read_text(encoding="ascii") ==
        defines + variant + "#else\n" + blocks(new) + "#endif\n" and (
            work / "row" / "mvp-config.c").read_text(encoding="ascii") ==
        "config\n" and (work / "row" / "authority-report.json").read_text(
            encoding="ascii") == "{}\n", args if isinstance(args, str) else "")
    check("the expectation's pairs", lambda: row_pairs(args) == {
        hashlib.sha256(files[0]).hexdigest(): hashlib.sha256(
            files[2]).hexdigest(), hashlib.sha256(files[1]).hexdigest():
        hashlib.sha256(files[3]).hexdigest(), old[0]: new[0],
        old[1]: new[1]}, lambda: row_pairs(args))
    for name, text, words in (
            ("two #else", header + "#else\n", "not one #else"),
            ("no #endif after its #else", header.replace("#endif\n", ""),
             "has no #endif"),
            ("the base's register not in its plain block", defines +
             variant + "#else\n" + blocks(new) + "#endif\n",
             "has not VS domain 0's launch register"),
            ("no secret", header.replace("SECRET_HEX", "SECRET_HEXES"),
             "no one secret page")):
        refuses(f"the header command, {name}", lambda text=text:
                made_header(text), words)

    # The expectation, for each kind of crossing and each form.
    pairs = {word * 32: word[0] + "1" * 63 for word in ("aa", "bb", "cc",
                                                        "dd")}
    made = {name: attempt(lambda: expect_document(base, row, pairs))
            for name, row in rows.items()}
    text = json.dumps(base)
    for old, new in pairs.items():
        text = text.replace(old, new)
    paired, text = json.loads(text), json.dumps(made.get("t-crossing-pause"))
    check("the expectation's pairs, the row's", all(
        old not in text and new in text for old, new in pairs.items()))
    check("the expectation's budget", lambda: made["t-crossing-pause"][
        "control_lines"][0]["template"] ==
        "BE_MVP:07 BLOCKS_PUBLISHED budget_ticks=0x10000000")
    for name, row in rows.items():
        expect, script = made[name], row["steps"]
        check(f"{name}'s expectation made", not isinstance(expect, str),
              expect)
        for domain, (role, deny) in enumerate((("host", "0x84001ff8"),
                                               ("prot", "0x84000ff8"))):
            args = (f"console=hvc0 -- be.guest={domain} be.role=restart-"
                    f"{role} be.pages=0x84000000,0x84001000 be.deny=store@"
                    f"{deny} be.steps={script[str(domain)]}")
            check(f"{name}'s VS domain {domain}'s bootargs and lines",
                  lambda: expect["domains"][domain]["bootargs"] == args and
                  expect["domain_lines"][str(domain)] == base[
                      "domain_lines"][str(domain)][:1] + [
                          restart.KERNEL + args] + base["domain_lines"][
                              str(domain)][2:4],
                  lambda: expect["domain_lines"][str(domain)])
        check(f"{name}'s trees, image, mark, and no keyed requests",
              lambda: [item["source"] for item in expect["log"][
                  "ranges"]] == [f"gen/anchor/tests/{name}/mvp-guest-g{n}"
                                 f".dtb" for n in (0, 1)] and expect[
                  "image"] == name and "requests" not in expect and expect[
                  "mgmt_test"] == {"row": name, "switches": row["switches"]})
        test, pausing = name.startswith("t-"), name.endswith("-pause")
        nohold = "NOHOLD" in row["switches"]
        check(f"{name}'s end", lambda: (expect["outcome"], expect["log"].get(
            "run"), expect["log"].get("terminal")) == ((
                {"pass": True}, "complete", "before-shutdown") if test else (
                {"fail": "tick" if nohold else "exception", "after":
                 "BE_MVP:10", "domain": 1, "prefix_domains": [0, 1],
                 "cause": HOLD_CAUSE if nohold else CONTROL_CAUSE,
                 "detail": "domain"}, "post-launch-failure", "before-fail")),
              lambda: expect["outcome"])
        orders = [("pause", 1, 0, "paused"), ("terminate", 1, 0,
                                              "terminated")][not pausing:]
        check(f"{name}'s management rows", lambda: expect["mgmt"] == {
            "0": [fixture_row(0, seq, *call) for seq, call in
                  enumerate(orders, 1)],
            "1": [fixture_row(1, 1, "pause", 0, -4, "-")]},
              lambda: expect["mgmt"])
        check(f"{name}'s requests and refused counters", lambda: expect[
            "sbi_derived"]["mgmt"] == {"0": {"exact": len(orders)},
                                       "1": {"exact": 1}} and expect[
            "counters"]["refused"] == {"0": {"exact": 0}, "1": {"exact": 0}}
              and expect["domain_control_lines"]["0"] == [fixture_entry(
                  f"{restart.SHUTDOWN_HEAD}hart=1 domain=0 srst=1 refused=0 "
                  f"lines=<N> ticks=<T>")])
        lines = paired["domain_control_lines"]["1"]
        check(f"{name}'s transitions and order", lambda: expect[
            "domain_control_lines"]["1"] == [line for line in lines if (
                pausing or "DOMAIN_PAUSED" not in line["template"])] and
            expect["order"] == ([] if not test else base["order"] if pausing
                                else base["order"][1:]),
              lambda: expect["order"])
        check(f"{name}'s floor", lambda: expect["concurrency"] == {
            "alternations": 2, "overlap": "half-of-shorter"})
    check("the floor, the base's where the lists' is not fewer",
          lambda: expect_document(fixture_base(0), rows["t-crossing-pause"],
                                  pairs)["concurrency"]["alternations"] == 0)
    long = fixture_base()
    wide = long["domains"][0]["bootargs"].replace(" -- ", " x" * 100 + " -- ")
    long["domains"][0]["bootargs"], long["domain_lines"]["0"][1] = \
        wide, restart.KERNEL + wide
    check("a command line longer than the console's line: its first piece",
          lambda: (lambda made: len(made["domains"][0]["bootargs"]) > 220 and
                   made["domain_lines"]["0"][1] == restart.KERNEL + made[
                       "domains"][0]["bootargs"][:220])(expect_document(
                           long, rows["t-crossing-pause"], pairs)))

    def bad(change):
        copy = fixture_base()
        change(copy)
        return lambda: expect_document(copy, rows["t-crossing-pause"], pairs)
    for name, change, words in (
            ("a pair that it does not hold", lambda e: e["log"].update(
                ranges=[]), "holds no aa"),
            ("two run budgets", lambda e: e["control_lines"].append(
                e["control_lines"][0]), "not one run budget"),
            ("another scenario's", lambda e: e.update(scenario="restart"),
             "is not anchor's expectation"),
            ("its command line twice", lambda e: e["domain_lines"][
                "0"].append(e["domain_lines"]["0"][1]),
             "its command line and its init's second line once"),
            ("no row of an order", lambda e: e["mgmt"]["0"].pop(1),
             "no management row of VS domain 0's pause of VS domain 1"),
            ("a row not its template's form", lambda e: e["mgmt"]["0"][1][
                "line"].update(regex="^x$"), "their templates' form"),
            ("a transition twice in its order", lambda e: e["order"].append(
                e["order"][0]), "has not each transition once")):
        refuses(f"the expectation, {name}", bad(change), words)

    # The judge's and the commands' cases (judge_cases()); one that raises
    # outside its case, a finding.
    made = attempt(lambda: judge_cases(rows, work, check, refuses, attempt))
    if isinstance(made, str):
        check("the judge's and the commands' cases", False, made)
    for failure in failures:
        print(f"BE_MVP_MGMT_SELF_TEST: FAIL {failure}")
    if failures:
        return 1
    print(f"BE_MVP_MGMT_SELF_TEST: PASS cases={count[0]}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
