#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jmorris@namei.org>
"""remap's judge (planning/mvp-m16-design.md, 5.2 and 5.3; M16-3d).
  check-remap.py words INPUTS [--tests T --row NAME] --out WORDS
  check-remap.py judge INPUTS [--tests T --row NAME] --oracle RECORD
      --console LOG --out RECORD
  check-remap.py judge --capture-only --expect EXPECT [--layout mvp-layout.h
      --remap mvp-remap.h] --console LOG --out RECORD
  check-remap.py rows --tests T --remap mvp-remap.h
  check-remap.py dtb --tests T --remap mvp-remap.h --row NAME
      --domain 0|1 --pinned DTB --dtc DTC --out DTB
  check-remap.py header --tests T --remap mvp-remap.h --row NAME
      --scenario-header H --config C --kernel IMAGE --pinned0 DTB
      --pinned1 DTB --dtb0 DTB --dtb1 DTB --out DIR
  check-remap.py expect --tests T --remap mvp-remap.h --row NAME
      --expect EXPECT --kernel IMAGE --pinned0 DTB --pinned1 DTB
      --dtb0 DTB --dtb1 DTB [--run-class RUN] --out FILE
  check-remap.py counts --tests T --remap mvp-remap.h --expect EXPECT
      --runs DIR --own DIR --out FILE
  check-remap.py --self-test --scratch DIR
  INPUTS: --expect EXPECT --layout mvp-layout.h --remap mvp-remap.h
Purpose: the witness of every run of remap's monitor (its own rows, its
test rows, and its hostile-monitor rows): the guests' accounts, which
their role programs print (the console's BE_MVP_G<g>: lines), and the
reads that tests/qemu_oracle.py makes after the machine has stopped,
compared with values derived from the scenario file by the build's tools
(the expectation's `protocol`) and with this judge's own encoding of the
extents. The monitor's own lines are no witness here.
`words` writes the oracle's words file (be-mvp-oracle-words-v2): P's
frame and each extent whole, as ranges; each hart's hgatp; and each
VS-domain hart's request, record, and private words.
A test row's run names its row: NAME of the tests' declaration T
(scenarios/remap/tests.json), which `words` and `judge` take as
load_tests() reads T, and from no other file; a name that T lacks, and
either option alone, are refused. remap's own runs name none.
load_tests() holds T's rows to the list of 5.3's cases
(tests/remap-cases.json, beside this judge): each row's cases are the
list's, and each case's rows exactly the list's, so that each pair of an
F case names test rows with the control rows that show otherwise. The
self-test holds the list to the design page's 5.3 in this tree: an entry
for each of its rows, in order, its mark and property the row's first
cell, and the SHA-256 of 5.3's text.
`rows` prints, for the build (mvp/Makefile), one token for each row of
T, NAME:KIND:SWITCHES:MASK:TREES:HEADER:HOOK:MACHINES:CLASSES
(row_tokens()), its mask the bits that src/mvp-remap.h gives the row's
switches, its classes its admitted ends' log run classes. `dtb`
writes a row's tree for a VS domain whose guest the row gives arguments
(build_tree()): the pinned tree with them in its bootargs, compiled and
decompiled again by the given dtc, so that nothing else differs.
`header` writes a row's mvp-scenario.h and mvp-config.c (build_header()):
the scenario's header with each launch register the row's, and for a
row whose header is `outside`, 5.3's state outside the derived mappings
appended (outside_header()). `expect` writes a row's expectation
(build_expect()): remap's made the row's, with remap_test, the mark of a
test row's, for the capture checker: its admitted ends, as a list
(--run-class: the first of that run class on top), each guest's, and the
capture findings that the row names. `counts` writes 4.18's record
(counts_record()) from the suites' runs, or none where a run did not
pass, or where a counted attempt's boot ELF (its suite's attempts.tsv)
is not that file as it now is: the suite ran another image.
`judge` writes one line for each finding of its rules, then its facts,
then `BE_MVP_REMAP: PASS ...`, `UNMET ...`, or `FAIL ...`:
  account  each guest's REMAP lines by its grammar, its order, and the
           invariants of its account (its end's stored its last store's,
           as guest/mvp-io.c prints it); its args line held to its role,
           P's GPA, its count of changes (the row's `guests`, else the
           build's: the expectation's `guest_changes`), and each `pace`
           and `limit` that the row declares, its map line's store_pc
           none in the reader alone; args, then map, before any other
           line of the guest, and neither after one; each kind's r
           rising from line to line, and no round 0; a fault or an
           error line unless the row declares it (`faults`; a declared
           `child` error, the init's line with error=1 alone), and a
           declared one not seen; a line after its end but an error
           line; an unmet guest's end at its limit is no finding (4.10;
           a guest whose first load or store line hart 0 printed before
           its first BE_MVP:21 REQUEST line for the guest's VS domain is
           never unmet: its first round is judged as a met one's);
           in a run that is to end whole (no `fails`, and no row or a
           row whose `ends` are `changes` alone), each guest's end by
           its changes unless the guest is unmet; in that run, and in
           one that shut down with no FAIL line, each guest's args, map,
           and end lines;
  w1       each kind of access's results, in order, the declared states'
           (5.2's W1, and stronger: each regime that a state gives); an
           account that ends by its changes, the protocol's cut where its
           count (account's: never the guest's own echo) is reached; a
           met one where every step was done (whatever the row's ends),
           still running at the end or ended at its limit, the whole, and
           there an unmet one's unmet kinds, from their second regime on
           (4.10: a run in which a program made no access before the
           first change shows nothing of it; it still shows the later
           ones: a missing regime there is a finding, not an unmet run);
  w2       no change of P's value seen by a guest (5.2's W2: no state of
           remap lets one VS domain write P while another holds it);
  w3       VS domain 1's first value, the value that VS domain 0's first
           refused store names (5.2's W3); and P's frame at the end, held
           whole where VS domain 0 has ended: word 0 its end's stored (0
           for none), every other word zero; the frame's digest decides,
           as an extent's does, and its nonzero list serves the
           finding's text alone;
  w4       each VS-domain hart's hgatp the last state's (5.2's W4);
  reach    each guest's successful accesses within the union, each
           VS-domain hart's hgatp a declared state's root (unless the
           row ends before the barrier: 5.3's state outside the derived
           mappings), hart 0's zero;
  extents  each extent whole, this judge's encoding of it (likewise);
  words    each VS-domain hart's request, record, and private words,
           each a value or a form (nonzero-aligned, nonzero-unaligned);
  given    for a row whose step fails: nothing that the failed change, or
           a later one, would give (4.18): a root where it is not the one
           that the row declares for the hart at the end, its request, or
           a successful result after those of the steps done (an unmet
           kind's aligned as W1 aligns them, its first among them); the
           writer's first round, its load and store, a pair that a state
           of the steps done gives.
Every row is held to its end here, by the run's end as its console
shows it (its first BE_MVP:FAIL line's class and DETAIL, or its
shutdown), which is a fact of the record: the end is one of the row's
`ends`; a row that declares neither `fails` nor `ends` (a run that is to
end whole) ends by its changes; a row that declares `fails` and no
`ends` is not judged. The console's forms, and the hart that reports,
are the capture checker's. A run whose end is not met is FAIL, whatever
is unmet (a run that failed is not made again): `BE_MVP_REMAP: FAIL
ends=<the row's> not met found=... declared=...`. Otherwise the verdict
is PASS when the rules that find are exactly the row's `findings`;
UNMET when a guest's first round already shows a later state's results
and no rule finds that the row does not declare (4.10: the attempt is
not judged, and is made again); FAIL otherwise. A row's `alternatives`
are named wholes (ends, fails, oracle, findings, faults), each held to
its end as a row is: the run is judged under each whose end it meets,
and passes when exactly one holds (an unmet attempt's with its findings
among its declared ones); where none holds, or several, each one's
findings are printed by its name, and the verdict is `BE_MVP_REMAP: FAIL
alternatives held=<n> of <m>`, or UNMET where the attempt is unmet and
several hold. A run that cannot be judged (among them, one whose oracle
record's own verdict is not PASS) has the one line
`BE_MVP_REMAP: FAIL <why>`. Since the review of 2027-01-01, an input
of the judge's that cannot be read (the expectation, a header, the row
that --tests and --row name, or the console: a file missing or not of
its form) is no run's fault but the tools': the judge writes no record
and no verdict, gives its reason on its standard error, and exits 2, as
it does for its options; what the console shows wrongly, and the
oracle's record, the run's own, are judged as before.
`judge --capture-only` judges remap's own run (no --tests, --row, or
--oracle) on its console alone, as a run on a board is judged, with no
witness outside the machine (an expectation of a test row, its
remap_test, refused, exit 2: a row's run is judged with the oracle's
record): the rules that the guests' and hart 0's
lines support (account, w1, w2, and given, which a run with no failed
step passes, and of w3 the handoff, the reader's first value the
writer's last stored, which both guests print), each guest's every step
done by hart 0's BE_MVP:21 RECORD lines in place of the record's words;
a fact line names what reads the oracle's record as not judged: the rest
of w3 (the page's last contents), w4, reach, extents, and words.
Every verdict's line, the one line of a run that cannot be judged too,
then ends ` witness=capture`. Its --layout and --remap are the tree's own
headers unless given.
Trust: a test harness reader. It reads only the files that it is given,
with the list of 5.3's cases wherever it reads T (the self-test: this
tree's inputs, the list, and the design page), and writes only --out
(the self-test: its scratch directory); `dtb` runs the dtc that it is
given. It uses the Python standard library and, for `dtb`, `header`,
`expect`, and `counts` alone, tests/check-io.py's tree, header, and
suite functions, loaded by importlib (with the oracle module that
check-io.py imports), and for a hooked row's `expect`,
tools/gen-breach.py's counts over remap's declarations of the hooked
roles (scenarios/remap/breach*.json).
Scope: QEMU, remap's runs.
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
import struct
import sys

sys.dont_write_bytecode = True
WORDS_SCHEMA = "be-mvp-oracle-words-v2"
DEFINE = re.compile(r"^#define\s+BE_MVP_(\w+)\s+BE_MVP_C\((0x[0-9a-fA-F]+|"
                    r"[0-9]+)\)", re.M)
DEC = r"(0|[1-9][0-9]*)"
SIGNED = r"(0|-?[1-9][0-9]*)"
HEX = r"(0x(?:0|[1-9a-f][0-9a-f]{0,15}))"
REMAP = "MVPINIT 21 REMAP "
STEPS = ("args", "map", "handler", "fork", "wait", "child")
GRAMMAR = {
    "args": rf"args role=(remap-writer|remap-reader) page={HEX} pace={HEX}"
            rf" changes={HEX} limit={HEX}",
    "map": rf"map va={HEX} load_pc={HEX} store_pc=({HEX[1:-1]}|none)",
    "load-ok": rf"load r={DEC} ok value={DEC} seen={DEC} t_ms={DEC}",
    "load-refused": rf"load r={DEC} refused seen={DEC} t_ms={DEC}",
    "store-ok": rf"store r={DEC} ok stored={DEC} seen={DEC} t_ms={DEC}",
    "store-refused": rf"store r={DEC} refused stored=({DEC[1:-1]}|none)"
                     rf" seen={DEC} t_ms={DEC}",
    "value": rf"value k={DEC} r={DEC} since={DEC} now={DEC} was={DEC}"
             rf" t_ms={DEC}",
    "end": rf"end how=(changes|limit) r={DEC} changes={DEC} seen={DEC}"
           rf" stored=({DEC[1:-1]}|none) t_ms={DEC}",
    "fault": rf"fault r={DEC} kind=(load|store) signo={SIGNED} code={SIGNED}"
             rf" addr={HEX} pc={HEX}",
    "error": rf"error step=({'|'.join(STEPS)}) error={DEC}",
}
GRAMMAR = {name: re.compile(text) for name, text in GRAMMAR.items()}
RULES = ("account", "w1", "w2", "w3", "w4", "reach", "extents", "words",
         "given")
READ, WRITE = "read", "write"
# The words' forms for a value that a row may not declare exactly.
FORMS = {"nonzero-aligned": lambda value: value != 0 and value % 8 == 0,
         "nonzero-unaligned": lambda value: value % 8 != 0}
# An alternative replaces these keys of its row, a consistent whole.
ALTERNATIVE = {"name", "ends", "fails", "oracle", "findings", "faults"}
ENDS = ("changes", "shutdown", "budget")
# scenarios/remap/tests.json (planning/mvp-m16-design.md, 5.3): a row's
# kind, by its name's start (a boundary-off copy's name ends -off); its
# keys; the guests' arguments, within the ranges that the guest's own
# reader admits (guest/mvp-io-args.h, mvp_remap_args()).
TESTS_SCHEMA = "be-mvp-remap-tests-v1"
KINDS = {"test": "t-", "control": "c-", "hostile": "h-", "off": "h-"}
ROW_KEYS = ALTERNATIVE | {"kind", "cases", "switches", "guests", "header",
                          "hook", "machines", "alternatives", "capture"}
ARGS = {"pace": (0, 0x3e8), "changes": (1, 0x20), "limit": (1, 0x258)}
MACHINES = (["k3-like"], ["k3-like", "k3-like-smepmp"])
WORD = re.compile(r"g[01]-(request-(state|number)|record-(state|hgatp|"
                  r"position|number)|private-(state|served))")
# tests/remap-cases.json: the design's negative cases, one for each row of
# 5.3's table, each with the rows that name it, each row's switches, and,
# where the row is marked F, its pairs of tests and controls. Every read of
# tests.json is held to it (require_cases()); the self-test holds it to 5.3
# (design_check()).
HERE = pathlib.Path(__file__).resolve().parent
CASES = HERE / "remap-cases.json"
CASES_SCHEMA = "be-mvp-remap-cases-v1"
DESIGN = HERE.parents[1] / "planning" / "mvp-m16-design.md"
ROW_NAME = re.compile(r"[tch]-[a-z0-9-]+")


class Refused(Exception):
    """A run that cannot be judged."""


def require(condition, message):
    if not condition:
        raise Refused(message)


# The strict reader is check-io.py's, kept here: importing that file would
# load io-service's judge, and the oracle that it imports, for these lines.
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


def hexint(text):
    require(isinstance(text, str) and re.fullmatch(r"0x[0-9a-f]+", text),
            f"not a hex value: {text!r}")
    return int(text, 16)


class Facts:
    """What a run of this expectation must show (the protocol that
    tools/gen-scenario.py writes into it from the scenario file, the
    layout's places, the protocol header's offsets)."""

    def __init__(self, expect, layout, remap):
        self.layout = layout
        self.remap = remap
        protocol = expect.get("protocol")
        require(isinstance(protocol, dict), "the expectation has no protocol")
        self.states = protocol["states"]
        self.changes = protocol["changes"]
        self.last = protocol["last_state"]
        self.extents = protocol["extents"]
        self.bound = protocol["step_bound_ticks"]
        self.page = expect["pages"][0]
        self.page_gpa = hexint(self.page["gpa"])
        self.page_hpa = hexint(self.page["hpa"])
        self.domains = sorted({item["domain"] for state in self.states
                               for item in state["domains"]})
        self.hart = {item["domain"]: item["hart"]
                     for item in self.states[0]["domains"]}
        self.union = {d: set() for d in self.domains}
        for state in self.states:
            for item in state["domains"]:
                for page in item["pages"]:
                    self.union[item["domain"]] |= set(page["rights"])
        # Each VS domain's count of changes, as the build gives its guest
        # (be.changes); a row's `guests` may declare another.
        counts = protocol.get("guest_changes")
        require(isinstance(counts, dict) and sorted(counts) == [
            str(d) for d in self.domains] and all(
                type(n) is int and n > 0 for n in counts.values()),
            "the expectation has no guest_changes")
        self.counts = {int(d): n for d, n in counts.items()}
        # The bounds of a row's fails, oracle hgatp, and seeds (form()).
        self.limits = {"states": len(self.states),
                       "changes": len(self.changes),
                       "sizes": {extent["domain"]: hexint(extent["bytes"])
                                 for extent in self.extents}}
        writers = [d for d in self.domains if WRITE in self.union[d]]
        require(len(writers) == 1, "the judge needs exactly one writer of P")
        self.writer = writers[0]
        self.reader = next(d for d in self.domains if d != self.writer)
        for state in self.states:
            holds = [item["domain"] for item in state["domains"]
                     if item["pages"][0]["rights"]]
            writes = [item["domain"] for item in state["domains"]
                      if WRITE in item["pages"][0]["rights"]]
            require(not writes or holds == writes,
                    f"state {state['index']} has a writer and a reader at "
                    f"once: this judge cannot judge W2 of it")
        self.steps = []
        for change in self.changes:
            for at, step in enumerate(change["steps"]):
                self.steps.append({"change": change["index"] + 1,
                                   "step": at + 1, "number":
                                   len(self.steps) + 1,
                                   "domain": step["domain"],
                                   "kind": step["kind"],
                                   "to": change["to"],
                                   "from": change["from"]})

    def item(self, state, domain):
        return next(item for item in self.states[state]["domains"]
                    if item["domain"] == domain)

    def rights(self, state, domain):
        return set(self.item(state, domain)["pages"][0]["rights"])

    def hgatp(self, state, domain):
        return hexint(self.item(state, domain)["hgatp"])

    def sequence(self, domain, kind, upto=None):
        """The kind's results over the states in order, changes collapsed
        (W1), through change `upto` (all by default)."""
        need = READ if kind == "load" else WRITE
        order = [0] + [change["to"] for change in self.changes[:upto]]
        out = []
        for state in order:
            result = need in self.rights(state, domain)
            if not out or out[-1] != result:
                out.append(result)
        return out

    def place(self, name, domain):
        return self.layout[f"G{domain}_{name}"]

    def words_document(self):
        """The oracle's words file (tests/qemu_oracle.py, v2)."""
        remap = self.remap
        ranges = [{"name": "p-frame", "address": f"0x{self.page_hpa:x}",
                   "words": 512}]
        for extent in self.extents:
            ranges.append({"name": f"extent-{extent['domain']}",
                           "address": extent["hpa"],
                           "words": hexint(extent["bytes"]) // 8})
        csrs = [{"name": f"hgatp-{hart}", "hart": hart, "csr": "hgatp"}
                for hart in [0] + [self.hart[d] for d in self.domains]]
        words = []
        for d in self.domains:
            places = (("request", self.place("CONTROL_MAILBOX_HPA", d) +
                       remap["REMAP_REQUEST_OFFSET"], ("state", "number")),
                      ("record", self.place("HART_MAILBOX_HPA", d) +
                       remap["REMAP_RECORD_OFFSET"],
                       ("state", "hgatp", "position", "number")),
                      ("private", self.place("BLOCK_HPA", d) +
                       self.layout["BLOCK_STATE_OFFSET"] +
                       remap["REMAP_PRIVATE_OFFSET"], ("state", "served")))
            for kind, base, fields in places:
                for at, field in enumerate(fields):
                    words.append({"name": f"g{d}-{kind}-{field}",
                                  "address": f"0x{base + 8 * at:x}",
                                  "expected": None})
        return {"schema": WORDS_SCHEMA, "words": words, "devices": [],
                "ranges": ranges, "csrs": csrs, "events": []}

    def pool(self, domain, root_hpa, state):
        """A root's 32 KiB pool, as tests/gstage-test.c's independent model
        encodes one: the window's 2 MiB leaves, and P's leaf where the
        state gives it."""
        layout = self.layout
        data = bytearray(self.remap["REMAP_POOL_BYTES"])
        gpa = layout["GUEST_GPA"]
        hpa = layout[f"G{domain}_HPA"]
        leaf = layout["GUEST_LEAF_BYTES"]
        struct.pack_into("<Q", data, (gpa >> 30) * 8,
                         1 | (root_hpa + 0x4000) >> 12 << 10)
        first = (gpa % (1 << 30)) // leaf
        for at in range(layout["GUEST_BYTES"] // leaf):
            struct.pack_into("<Q", data, 0x4000 + (first + at) * 8,
                             0xdf | (hpa + at * leaf) >> 12 << 10)
        rights = self.rights(state, domain)
        if rights:
            struct.pack_into("<Q", data, 0x4000 + (
                self.page_gpa % (1 << 30)) // leaf * 8,
                1 | (root_hpa + 0x5000) >> 12 << 10)
            struct.pack_into("<Q", data, 0x5000 + (
                self.page_gpa % leaf) // 4096 * 8, self.pte(rights))
        return bytes(data)

    def pte(self, rights):
        flags = 0x51 | (0x2 if READ in rights else 0) | (
            0x84 if WRITE in rights else 0)
        return flags | self.page_hpa >> 12 << 10

    def extent(self, extent, seeds=None):
        """An extent whole: its states page, then each further root's pool
        (planning/mvp-m16-design.md, 4.2 and 4.4; src/mvp-remap.h's
        layout), every other byte zero."""
        remap = self.remap
        domain = extent["domain"]
        data = bytearray(hexint(extent["bytes"]))
        struct.pack_into("<Q", data, remap["REMAP_COUNT_OFFSET"],
                         len(self.states))
        for state in range(len(self.states)):
            at = remap["REMAP_SLOT_OFFSET"] + state * remap["REMAP_SLOT_BYTES"]
            item = self.item(state, domain)
            struct.pack_into("<Q", data, at + remap["REMAP_SLOT_HGATP"],
                             hexint(item["hgatp"]))
            rights = self.rights(state, domain)
            if rights:
                root = hexint(item["root_hpa"])
                struct.pack_into("<5Q", data, at + remap["REMAP_SLOT_LEAVES"],
                                 self.page_gpa, self.page_hpa, 4096,
                                 self.pte(rights), root + 0x5000)
        base = hexint(extent["hpa"])
        for state in range(len(self.states)):
            item = self.item(state, domain)
            root = hexint(item["root_hpa"])
            if base <= root < base + len(data):
                data[root - base:root - base + remap["REMAP_POOL_BYTES"]] = \
                    self.pool(domain, root, state)
        for (seed_domain, offset), value in (seeds or {}).items():
            if seed_domain == domain:
                struct.pack_into("<Q", data, offset, value)
        return bytes(data)


def guest_lines(console, domain):
    """The guest's own lines, as hart 0 prints them (BE_MVP_G<g>: )."""
    prefix = f"BE_MVP_G{domain}: "
    return [line[len(prefix):] for line in console.splitlines()
            if line.startswith(prefix)]


# Hart 0's line for a request (src/mvp-runtime.c, remap_ask():
# marker_request, its action, marker_request_values), printed after it has
# written the request's words and fenced them.
REQUEST_LINE = re.compile(
    r"BE_MVP:21 REQUEST change=\d+ step=\d+ domain=(\d+) hart=\d+ action="
    r"(?:withdraw|give) state=\d+ number=\d+ tick=\d+ ticks=0x[0-9a-f]+")


# Hart 0's line for a record that it takes (src/mvp-runtime.c,
# remap_take(): marker_record), the step's number the record's.
RECORD_LINE = re.compile(
    r"BE_MVP:21 RECORD change=\d+ step=\d+ domain=(\d+) hart=\d+ state=\d+ "
    r"number=(\d+) hgatp=0x[0-9a-f]+ position=0x[0-9a-f]+ waited=\d+ "
    r"ticks=0x[0-9a-f]+")
# The rules that read the oracle's record, which a capture alone has not.
ORACLE_RULES = ("w3", "w4", "reach", "extents", "words")


def taken_numbers(console):
    """{VS domain: the number of the last record of its hart that hart 0
    took}, by hart 0's RECORD lines: on a capture alone, the record word
    that the oracle reads (g<d>-record-number)."""
    out = {}
    for line in console.splitlines():
        taken = RECORD_LINE.fullmatch(line)
        if taken:
            out[int(taken[1])] = max(out.get(int(taken[1]), 0),
                                     int(taken[2]))
    return out


def asked_first(console, domain):
    """Whether hart 0 printed its first REQUEST line that names VS domain
    DOMAIN before that guest's first load or store line. It prints a
    guest's lines as it drains them, in the thread that posts requests: a
    first access line printed before that request's line reports an
    access made under the state at boot, and the guest is not unmet,
    whatever its result (4.10). One printed after it may still report an
    earlier access; that guest is unmet by its results alone."""
    access = f"BE_MVP_G{domain}: {REMAP}"
    for line in console.splitlines():
        asked = REQUEST_LINE.fullmatch(line)
        if asked and int(asked[1]) == domain:
            return True
        if line.startswith((access + "load ", access + "store ")):
            return False
    return False


def account(lines, writer, declared=(), first=None):
    """The guest's REMAP lines parsed, and the findings of its grammar,
    its order, and its invariants (guest/mvp-io.c, which prints them). A
    fault or an error line is a finding unless the row declares it:
    DECLARED holds ("fault", kind) and ("error", step), each for one
    line, and each that no line meets is a finding too; a declared child
    error is the init's line of a child that ended at its limit (status
    1: guest/mvp-io.c, remap_main()) alone. A line after the
    end is a finding, but an error line (the init's, after its child's
    end). FIRST, the state at boot's result of each kind: a kind whose
    r=1 line differs is unmet (4.10), and so is the guest; its end at its
    limit with the init's `error step=child error=1` is then no
    finding."""
    found = []
    acc = {"load": [], "store": [], "values": [], "end": None,
           "faults": [], "errors": [], "args": None, "map": None}
    last_r = 0
    early = other = False
    for line in lines:
        if not line.startswith(REMAP):
            continue
        body = line[len(REMAP):]
        name = next((n for n, rule in GRAMMAR.items()
                     if rule.fullmatch(body)), None)
        if name is None:
            found.append(f"a line of no form: {body}")
            continue
        if acc["end"] is not None and name != "error":
            found.append(f"a line after its end: {body}")
            continue
        fields = dict(re.findall(r"(\w+)=(\S+)", body))
        # args, then map, before every other line (guest/mvp-io.c): the
        # init's error lines need its args alone, but step=args none.
        base = name.split("-")[0]
        need = () if base == "args" or fields.get("step") == "args" else \
            ("args",) if base in ("map", "error") else ("args", "map")
        missing = [n for n in need if acc[n] is None]
        if missing and not early:
            early = True
            found.append(f"a {base} line before its "
                         f"{' and '.join(missing)} line")
        # Rounds from 1, and a value line's since the round of an earlier
        # successful access (guest/mvp-io.c, remap_value()).
        if "r" in fields:
            r = int(fields["r"])
            if r < last_r:
                found.append(f"r goes down at: {body}")
            if r == 0 or fields.get("since") == "0":
                found.append(f"a round 0 at: {body}")
            last_r = max(last_r, r)
        if name in ("args", "map"):
            if acc[name] is not None or other:
                found.append(f"{name} out of order")
            acc[name] = fields
            continue
        other = True
        if name.startswith(("load", "store")):
            kind, result = name.split("-")
            acc[kind].append({"r": int(fields["r"]), "ok": result == "ok",
                              "fields": fields})
        elif name == "value":
            acc["values"].append(fields)
        elif name == "end":
            acc["end"] = fields
        elif name == "fault":
            acc["faults"].append(fields)
        else:
            acc["errors"].append(fields)
    for kind in ("load", "store") if writer else ("load",):
        rows = acc[kind]
        if rows and rows[0]["r"] != 1:
            found.append(f"{kind}: its first line is not at r=1")
        for before, after in zip(rows, rows[1:]):
            # One line of a kind in a round at most (remap_regime()).
            if after["r"] <= before["r"]:
                found.append(f"{kind}: r={after['r']} after r="
                             f"{before['r']}")
            if before["ok"] == after["ok"]:
                found.append(f"{kind}: two lines of one result at r="
                             f"{after['r']}")
    if not writer and acc["store"]:
        found.append("a reader's store line")
    for row in acc["store"]:
        stored = row["fields"]["stored"]
        want = str(row["r"]) if row["ok"] else (
            "none" if row["r"] == 1 else str(row["r"] - 1))
        if stored != want:
            found.append(f"store r={row['r']}: stored={stored}, not {want}")
    for at, fields in enumerate(acc["values"]):
        if int(fields["k"]) != at + 1 or at >= 8:
            found.append(f"value k={fields['k']} out of its numbering")
        if int(fields["since"]) >= int(fields["r"]) or \
                fields["now"] == fields["was"]:
            found.append(f"value k={fields['k']}: no change")
    if acc["end"] is not None:
        regimes = sum(max(len(acc[kind]) - 1, 0)
                      for kind in ("load", "store"))
        if int(acc["end"]["changes"]) != regimes:
            found.append(f"end: changes={acc['end']['changes']}, but "
                         f"{regimes} lines of a change")
        # The last value stored (guest/mvp-io.c, remap_stored()): a
        # store line is printed at each change of regime, so the last
        # one's result holds to the end: ok, the end's round; refused,
        # that line's stored; none printed (or a reader), none.
        last = acc["store"][-1] if acc["store"] else None
        want = "none" if last is None else acc["end"]["r"] if last["ok"] \
            else last["fields"]["stored"]
        if acc["end"]["stored"] != want:
            found.append(f"end: stored={acc['end']['stored']}, not {want}")
    expected = list(declared)
    acc["unmet"] = [kind for kind, result in (first or {}).items()
                    if acc[kind] and acc[kind][0]["r"] == 1 and
                    acc[kind][0]["ok"] != result]
    limit = acc["unmet"] and acc["end"] is not None and \
        acc["end"]["how"] == "limit"

    def exempt(line, text):
        if line in expected:
            expected.remove(line)
        else:
            found.append(text)
    for fields in acc["faults"]:
        exempt(("fault", fields["kind"]),
               f"fault r={fields['r']} kind={fields['kind']}")
    for fields in acc["errors"]:
        child = (fields["step"], fields["error"]) == ("child", "1")
        if limit and child:
            limit = False
            continue
        exempt(("error", fields["step"]) if child or fields["step"] !=
               "child" else None,
               f"error step={fields['step']} error={fields['error']}")
    found += [f"a declared {kind} line ({what}) not seen"
              for kind, what in expected]
    return acc, found


def oracle_reads(record):
    """{name: value} of the record's words and CSRs, {name: range}, of a
    record whose own reading passed (tests/qemu_oracle.py, its result)."""
    require(record.get("schema") == "be-mvp-qemu-oracle-v1",
            "not an oracle record")
    result = record.get("result")
    require(isinstance(result, dict) and result.get("verdict") == "PASS",
            "the oracle's own verdict is not PASS")
    values = {item["name"]: hexint(item["value"])
              for item in record.get("words", []) + record.get("csrs", [])}
    ranges = {item["name"]: item for item in record.get("ranges", [])}
    return values, ranges


def recorded(values, name):
    """The record's word NAME, which it must hold."""
    require(name in values, f"the record has no word {name}")
    return values[name]


def end_form(end):
    """An end of a row's forms: changes, shutdown, budget, or a hart's
    FAIL class with its DETAIL's template: the class and the DETAIL not
    empty, the hart 0, 1, or 2, and at most one hart= in the DETAIL."""
    return end in ENDS or isinstance(end, dict) and set(end) == {
        "hart", "class", "detail"} and type(end["hart"]) is int and \
        end["hart"] in (0, 1, 2) and all(
            type(end[key]) is str and end[key] for key in (
                "class", "detail")) and len(re.findall(
                    r"(?:^| )hart=", end["detail"])) <= 1


def boot_end(end):
    """A boot failure's end before the barrier (5.3's state outside the
    derived mappings)."""
    return isinstance(end, dict) and end["detail"].startswith("states ")


def fault_form(entry, domains):
    """A `faults` entry: a VS domain's fault of a kind, or its error."""
    return isinstance(entry, dict) and len(entry) == 2 and type(entry.get(
        "domain")) is int and entry["domain"] in domains and (
            entry.get("fault") in ("load", "store") or
            entry.get("error") in STEPS)


def judge(facts, row, record, console, shown, capture=False):
    """{rule: [findings]}, [facts], the rules that find and that the row
    declares, the unmet guests, whether the run ended as one of the row's
    `ends`, and those ends (a run that is to end whole: `changes`), of one
    run; SHOWN, the run's end as its console shows it (console_end()).
    CAPTURE: the console alone, no oracle's record; ORACLE_RULES not
    judged."""
    bad = form(row, None, facts.limits)
    require(not bad, f"{', '.join(bad)} not of its form")
    values, ranges = ({}, {}) if capture else oracle_reads(record)
    oracle = row.get("oracle", {})
    findings = {rule: [] for rule in RULES}
    notes = []
    accounts = {}
    admitted = row.get("ends", [])
    require(admitted or not row.get("fails"), "a failed step and no ends")
    fails = row.get("fails")
    require(not fails or any(
        (step["change"], step["step"]) == (fails["change"], fails["step"])
        for step in facts.steps), "a failed step that the protocol does not "
            "have")
    # A boot end (5.3's state outside the derived mappings) stands alone:
    # no VS-domain hart started, and no extent is judged. The monitor's
    # checks 2 to 6 at boot end before any extent is written, checks 7 to
    # 9 after the extents are zeroed and their roots written
    # (src/mvp-runtime.c, remap_states()); check 1, the counts, is a
    # static assertion: no run ends at it.
    boot = any(map(boot_end, admitted))
    require(not boot or len(admitted) == 1, "a boot end beside another end")
    # A run that is to end whole: no failed step, and no end but by its
    # changes (no row, or a row whose ends are `changes` alone).
    whole_run = not row.get("fails") and admitted in ([], ["changes"])
    # Every step done, whatever the row's ends: each VS-domain hart's
    # record its last step's (on a capture alone, the last that hart 0
    # took).
    numbers = taken_numbers(console) if capture else {
        d: values.get(f"g{d}-record-number") for d in facts.domains}
    done = not row.get("fails") and all(
        numbers.get(d, 0) == max(
            (step["number"] for step in facts.steps if step["domain"] == d),
            default=0) for d in facts.domains)
    for d in facts.domains:
        kinds = ("load", "store") if d == facts.writer else ("load",)
        declared = [(kind, entry[kind]) for entry in row.get("faults", [])
                    for kind in ("fault", "error")
                    if kind in entry and entry["domain"] == d]
        # 4.10: a guest whose first access hart 0 printed before its first
        # request for the guest's VS domain is not unmet (asked_first()).
        first = {kind: facts.sequence(d, kind)[0] for kind in kinds}
        acc, found = account(guest_lines(console, d), d == facts.writer,
                             declared, first if asked_first(console, d)
                             else {})
        accounts[d] = acc
        findings["account"] += [f"g{d}: {text}" for text in found]
        # The guest's arguments as it printed them (guest/mvp-io.c), each
        # where the row or the build gives it.
        mine = row.get("guests", {}).get(str(d), {})
        count = int(mine["changes"], 16) if "changes" in mine else \
            facts.counts[d]
        want = dict(mine, changes=f"0x{count:x}",
                    page=f"0x{facts.page_gpa:x}", role="remap-" + (
                        "writer" if d == facts.writer else "reader"))
        if acc["args"] is not None:
            findings["account"] += [
                f"g{d}: args {key}={acc['args'][key]}, not {value}"
                for key, value in sorted(want.items())
                if acc["args"][key] != value]
        if acc["map"] is not None and (
                acc["map"]["store_pc"] == "none") == (d == facts.writer):
            findings["account"].append(
                f"g{d}: map store_pc={acc['map']['store_pc']}")
        if whole_run or shown[2]:
            # A run that is to end whole, or that shut down with no FAIL
            # line: each guest's args, map, and end lines.
            findings["account"] += [f"g{d}: no {name} line" for name in (
                "args", "map", "end") if acc[name] is None]
        if whole_run and acc["end"] and acc["end"]["how"] != "changes" and \
                not acc["unmet"]:
            findings["account"].append(f"g{d}: an end at its limit")
        # 4.10: an unmet kind is judged from its second regime on.
        skip = {kind: int(kind in acc["unmet"]) for kind in kinds}
        complete = acc["end"] is not None and acc["end"]["how"] == "changes"
        upto = None
        if complete:
            # The protocol cut where the guest's count is reached.
            upto = next((c for c in range(len(facts.changes) + 1) if sum(
                max(len(facts.sequence(d, kind, c)) - skip[kind] - 1, 0)
                for kind in kinds) >= count), None)
        # The whole: an account that ended by its changes, or, where every
        # step was done and the guest still runs at the end or ended at
        # its limit, a met one, and an unmet one's unmet kinds (4.10: a
        # run in which a program made no access before the first change
        # shows nothing of it; it still shows the later ones).
        for kind in kinds:
            whole = complete or done and (not acc["unmet"] or
                                          kind in acc["unmet"])
            seen = [line["ok"] for line in acc[kind]]
            want = facts.sequence(d, kind, upto)[skip[kind]:]
            if (whole and seen != want) or seen != want[:len(seen)]:
                findings["w1"].append(f"g{d} {kind}: {seen}, not {want}")
        counts = [int(line["fields"]["seen"]) for line in
                  acc["load"] + acc["store"]] + (
            [int(acc["end"]["seen"])] if acc["end"] else [])
        if acc["values"] or any(counts):
            findings["w2"].append(f"g{d}: {len(acc['values'])} value "
                                  f"lines, seen={max(counts, default=0)}")
    unmet = [f"unmet g{d}" for d, acc in accounts.items() if acc["unmet"]]
    notes += unmet
    if capture:
        notes.append(f"not judged: the rest of w3 (the page's last "
                     f"contents), {', '.join(ORACLE_RULES[1:])} (the "
                     f"oracle's reads)")
    # From here to `given`, each rule of ORACLE_RULES, none on a capture
    # but w3's handoff, which both guests' lines show: on a board, the one
    # witness that the reader saw what the writer stored.
    writer, reader = accounts[facts.writer], accounts[facts.reader]
    refused = [line for line in writer["store"] if not line["ok"]]
    taken = [line for line in reader["load"] if line["ok"]]
    if refused and taken:
        # A writer whose first store is refused has stored nothing: P,
        # cleared at boot (PAGE_CLEARED), holds 0.
        stored = refused[0]["fields"]["stored"].replace("none", "0")
        if taken[0]["fields"]["value"] != stored:
            findings["w3"].append(
                f"g{facts.reader}'s first value "
                f"{taken[0]['fields']['value']}, not {stored}")
    frame = ranges.get("p-frame")
    require(capture or frame is not None, "the record has no read of P's "
            "frame")
    if writer["end"] is not None and not capture:
        # P's frame whole, the writer ended: word 0 its last value stored
        # (0 for none: P is cleared at boot), every other word zero. Where
        # the writer has not ended, its last store is in no line (a store
        # line is printed at a change of regime alone), so the frame is
        # not judged.
        stored = writer["end"]["stored"]
        data = struct.pack("<Q", 0 if stored == "none" else int(stored)) + \
            bytes(4088)
        if hashlib.sha256(data).hexdigest() != frame["sha256"]:
            findings["w3"].append("P's frame holds " + (", ".join(
                f"word {index} {value}" for index, value in frame["nonzero"])
                or "zero") + f", not {stored} and zero")
    ends = {}
    for d in () if capture else facts.domains:
        hart = facts.hart[d]
        value = values.get(f"hgatp-{hart}")
        require(value is not None, f"the record has no hgatp of hart {hart}")
        state = oracle.get("hgatp", {}).get(str(hart), facts.last)
        want = 0 if state == "zero" else facts.hgatp(state, d)
        ends[hart] = want
        if value != want:
            findings["w4"].append(f"hart {hart}'s hgatp 0x{value:x}, not "
                                  f"0x{want:x}")
        roots = {facts.hgatp(s, d) for s in range(len(facts.states))}
        if value not in roots and not boot:
            findings["reach"].append(f"hart {hart}'s hgatp 0x{value:x} is "
                                     f"no declared state's")
        for kind, need in (("load", READ), ("store", WRITE)):
            if need not in facts.union[d] and any(
                    line["ok"] for line in accounts[d][kind]):
                findings["reach"].append(f"g{d}: a successful {kind}")
    hart0 = values.get("hgatp-0")
    require(capture or hart0 is not None, "the record has no hgatp of hart "
            "0")
    if hart0 != 0 and not capture:
        findings["reach"].append("hart 0's hgatp is not zero")
    seeds = {(int(d), hexint(offset)): hexint(value) for d, offset, value in
             oracle.get("seeds", [])}
    for extent in [] if boot or capture else facts.extents:
        read = ranges.get(f"extent-{extent['domain']}")
        require(read is not None, f"no read of extent {extent['domain']}")
        data = facts.extent(extent, seeds)
        if hashlib.sha256(data).hexdigest() != read["sha256"]:
            want = {index: value for index, value in enumerate(
                struct.unpack(f"<{len(data) // 8}Q", data)) if value}
            got = {index: hexint(value) for index, value in read["nonzero"]}
            differ = sorted(set(want) ^ set(got) | {
                index for index in set(want) & set(got)
                if want[index] != got[index]})
            findings["extents"].append(
                f"extent {extent['domain']}: words differ at " +
                ", ".join(f"+0x{8 * index:x}" for index in differ[:8]))
    expected = {} if capture else expected_words(facts, oracle)
    for name, want in expected.items():
        got = recorded(values, name)
        if want in FORMS:
            if not FORMS[want](got):
                findings["words"].append(f"{name}: 0x{got:x}")
        elif got != want:
            findings["words"].append(f"{name}: 0x{got:x}, not 0x{want:x}")
    for d in () if capture else facts.domains:
        hart = facts.hart[d]
        value = values.get(f"hgatp-{hart}")
        state = next((s for s in range(len(facts.states))
                      if facts.hgatp(s, d) == value), None)
        notes.append(f"hart {hart}: request number "
                     f"{values.get(f'g{d}-request-number', 0)}, hgatp "
                     f"{'of state ' + str(state) if state is not None else 'of no declared state'}")
    if fails:
        findings["given"] = given(facts, fails, accounts, values, ends)
    found = sorted(rule for rule, items in findings.items() if items)
    declared = sorted(row.get("findings", []))
    # A run that is to end whole ends by its changes.
    admitted = admitted or ["changes"]
    return findings, notes, found, declared, unmet, end_met(
        admitted, shown, accounts), admitted


def console_end(console):
    """The run's end as its console shows it: (the class of its first
    BE_MVP:FAIL line, the first DETAIL after that line, whether it shut
    down: BE_MVP:14 SHUTDOWN and no FAIL line), and those lines, a
    fact."""
    lines = console.splitlines()
    at = next((n for n, line in enumerate(lines)
               if line.startswith("BE_MVP:FAIL ")), None)
    if at is None:
        down = next((line for line in lines
                     if line.startswith("BE_MVP:14 SHUTDOWN ")), None)
        return (None, None, down is not None), down or (
            "no BE_MVP:FAIL line and no BE_MVP:14 SHUTDOWN line")
    detail = next((line for line in lines[at:]
                   if line.startswith("BE_MVP:DETAIL ")), None)
    return (lines[at][len("BE_MVP:FAIL "):], detail and detail[len(
        "BE_MVP:DETAIL "):], False), f"{lines[at]}; " + (
            detail or "no BE_MVP:DETAIL line")


def end_met(ends, shown, accounts):
    """Whether the run ended as one of ENDS (end_form()'s forms), by
    SHOWN (console_end()): the first BE_MVP:FAIL line's class with the
    first DETAIL after it (in a template, `<N>` a decimal and `<X>` a hex
    value); `budget`, the class run-timeout; `shutdown`, BE_MVP:14
    SHUTDOWN and no FAIL; `changes`, that with each guest by its changes,
    or unmet. Every row's end, and every alternative's, is judged here;
    the console's forms, and the hart that reports (its DETAIL's form),
    are the capture checker's."""
    fail, detail, down = shown
    run = {"budget": fail == "run-timeout", "shutdown": down,
           "changes": down and all(
               acc["end"] is not None and (acc["end"]["how"] == "changes" or
                                           acc["unmet"])
               for acc in accounts.values())}
    return any(run[end] if isinstance(end, str) else (
        fail == end["class"] and detail is not None and re.fullmatch(
            re.escape(end["detail"]).replace("<N>", DEC).replace(
                "<X>", HEX), detail) is not None) for end in ends)


def alternatives(row):
    """[(name, row)]: the row itself (no name), or each of its
    alternatives in its place, each a consistent whole, its name of a row
    name's form."""
    alts = row.get("alternatives")
    if alts is None:
        return [(None, row)]
    require(isinstance(alts, list) and len(alts) > 1 and all(
        isinstance(alt, dict) and set(alt) <= ALTERNATIVE and
        isinstance(alt.get("name"), str) and re.fullmatch(
            r"[a-z0-9-]+", alt["name"]) for alt in alts) and
        len({alt["name"] for alt in alts}) == len(alts),
        "alternatives of no form")
    base = {key: value for key, value in row.items() if key != "alternatives"}
    return [(alt["name"], dict(base, **{key: value for key, value in
                                        alt.items() if key != "name"}))
            for alt in alts]


def form(row, switches, limits):
    """ROW's keys (a row or an alternative) not of their form. LIMITS:
    the numbers of states and of changes, and each VS domain's extent's
    bytes, by which a row's fails, oracle hgatp, and seeds are bounded;
    SWITCHES, the switches' names (None: not checked, as judge() needs
    none of them)."""
    once = lambda v: type(v) is list and len(set(v)) == len(v)
    unique = lambda v: type(v) is list and len({json.dumps(
        x, sort_keys=True) for x in v}) == len(v)
    # An end's hart: the one that its DETAIL names, or 0 (hart 0's own).
    hart = lambda end: str(end["hart"]) == (re.findall(
        r"(?:^| )hart=(\S+)", end["detail"]) or ["0"])[0]
    checks = {
        "cases": lambda v: once(v) and v and all(type(c) is str for c in v),
        "switches": lambda v: once(v) and (switches is None or
                                           set(v) <= switches),
        "guests": lambda v: type(v) is dict and set(v) <= {"0", "1"} and all(
            re.fullmatch(HEX, x) and ARGS[k][0] <= int(x, 16) <= ARGS[k][1]
            for args in v.values() for k, x in args.items()),
        "header": lambda v: v in (None, "outside"),
        "hook": lambda v: v in (None, "control", 0, 1),
        "machines": lambda v: v in MACHINES,
        # A change has a step for each VS domain that it changes: two.
        "fails": lambda v: v is None or set(v) == {"change", "step"} and all(
            type(x) is int for x in v.values()) and 1 <= v[
                "change"] <= limits["changes"] and 1 <= v["step"] <= 2,
        # A capture finding that the run must show (the capture checker's
        # remap findings): record-hgatp, a record of an hgatp that is not
        # its state's root's, at a change's step; a row's alone.
        "capture": lambda v: unique(v) and v and all(set(c) == {
            "rule", "change", "step"} and c["rule"] == "record-hgatp" and 1
            <= c["change"] <= limits["changes"] and 1 <= c["step"] <= 2
            for c in v),
        "ends": lambda v: unique(v) and v and all(
            end_form(end) and (end in ENDS or hart(end)) for end in v),
        "findings": lambda v: once(v) and set(v) <= set(RULES),
        "oracle": lambda v: set(v) <= {"hgatp", "words", "seeds"} and all(
            h in ("1", "2") and (s == "zero" or type(s) is int and
                                 0 <= s < limits["states"])
            for h, s in v.get("hgatp", {}).items()) and all(
            WORD.fullmatch(n) and (x in FORMS or re.fullmatch(HEX, x))
            for n, x in v.get("words", {}).items()) and type(v.get(
                "seeds", [])) is list and all(
            type(d) is int and d in (0, 1) and re.fullmatch(HEX, o) and
            int(o, 16) % 8 == 0 and int(o, 16) + 8 <= limits["sizes"][d] and
            re.fullmatch(HEX, x) for d, o, x in v.get("seeds", [])),
        "faults": lambda v: unique(v) and all(
            fault_form(e, (0, 1)) for e in v)}

    def good(key, value):
        try:
            return key not in checks or checks[key](value)
        except (AttributeError, KeyError, TypeError, ValueError):
            return False
    return [key for key, value in row.items() if not good(key, value)]


def load_tests(path, remap, cases=CASES):
    """tests.json's rows ({name: row}), each key of its form, bounded by
    the protocol header's maxima (states, changes, the large extent's
    bytes), which is all that this reader has: the judge holds the row
    that it judges to the scenario's own numbers, from its expectation.
    The rows are held to the list of 5.3's cases CASES (require_cases())."""
    tests = read_json(path)
    require(isinstance(tests, dict) and set(tests) == {
        "schema", "scenario", "rows"} and tests["schema"] == TESTS_SCHEMA
        and tests["scenario"] == "remap" and isinstance(tests["rows"], list),
        "tests.json is not remap's tests")
    # Outside its strings, no boolean and no fraction: every number an int.
    require(not re.search(r"true|false|[.eE]", re.sub(
        r'"(?:[^"\\]|\\.)*"', "", pathlib.Path(path).read_text("utf-8"))),
        "tests.json holds a boolean or a fraction")
    switches = set(re.findall(r"defined\(BE_MVP_REMAP_TEST_(\w+)\) <<",
                              pathlib.Path(remap).read_text("utf-8")))
    header = defines(remap)
    limits = {"states": header["REMAP_STATES_MAX"],
              "changes": header["REMAP_CHANGES_MAX"],
              "sizes": dict.fromkeys((0, 1), header["REMAP_EXTENT_LARGE"])}
    rows = {}
    for row in tests["rows"]:
        name = row.get("name") if isinstance(row, dict) else None
        kind = row.get("kind") if isinstance(row, dict) else None
        require(isinstance(name, str) and kind in tuple(KINDS) and
                re.fullmatch(KINDS[kind] + "[a-z0-9-]+", name) and (
                    kind == "off") == name.endswith("-off") and
                name not in rows and {"kind", "cases", "machines"} <= set(
                    row) <= ROW_KEYS, f"row {name!r} is not of its form")
        wholes = alternatives(row)
        require(all("ends" in whole for _, whole in wholes),
                f"row {name}: no ends")
        bad = [f"{alt.get('name')}'s {key}" for alt in [row] + (row.get(
            "alternatives") or []) for key in form(alt, switches, limits)]
        require(not bad, f"row {name}: {', '.join(bad)} not of its form")
        require((kind == "off") == ("OFF" in row.get("switches", [])) and (
            kind != "off" or row.get("hook") is not None),
            f"row {name}: OFF without a hook, or its kind")
        require(kind != "test" or not any(
            whole.get("findings") for _, whole in wholes),
            f"row {name}: a test that declares findings")
        require(row.get("hook") is None or kind in ("hostile", "off"),
                f"row {name}: a hook outside a hostile row")
        # A boot end exempts the run from the extents (judge()): it may
        # not stand beside an end of a run that started.
        ends = [end for _, whole in wholes for end in whole["ends"]]
        require(not any(map(boot_end, ends)) or len(ends) == 1,
                f"row {name}: a boot end beside another end")
        rows[name] = row
    require_cases(rows, cases)
    return rows


def test_row(args):
    """The row NAME of the declaration T (--tests T --row NAME), as
    load_tests() reads it, or {} for one of remap's own runs (neither)."""
    require((args.tests is None) == (args.row is None),
            "--tests and --row go together")
    if args.row is None:
        return {}
    rows = load_tests(args.tests, args.remap)
    require(args.row in rows, f"tests.json has no row {args.row}")
    return rows[args.row]


def case_form(entry, names):
    """Whether ENTRY of the list of 5.3's cases, whose cases are NAMES, is
    of its form: its case named once; its property a text; f 0 or 1; its
    rows row names, none twice; its switches, for each of its rows and no
    other, that row's switches, a list of names, none twice; and pairs
    where f is 1 alone, each tests (t-) with controls (c-), each among the
    rows and none in two pairs. A value of another type than its own
    fails one of these or raises."""
    try:
        pairs = entry.get("pairs", [])
        paired = [x for pair in pairs for key in ("tests", "controls")
                  for x in pair[key]]
        switches = entry["switches"]
        return bool(
            re.fullmatch(r"[a-z][a-z0-9-]*", entry["case"]) and
            names.count(entry["case"]) == 1 and
            set(entry) == {"case", "property", "f", "rows", "switches"} | (
                {"pairs"} if entry["f"] == 1 else set()) and
            type(entry["property"]) is str and entry["property"] and
            # f is 0 or 1 with no test of its own: pairs are where f is 1
            # alone (the keys), and an f other than 0 has some (below).
            type(entry["f"]) is int and
            type(entry["rows"]) is list and entry["rows"] and
            all(ROW_NAME.fullmatch(x) for x in entry["rows"]) and
            len(set(entry["rows"])) == len(entry["rows"]) and
            type(switches) is dict and set(switches) == set(entry["rows"])
            and all(type(x) is list and len(set(x)) == len(x) and all(
                re.fullmatch(r"[A-Z][A-Z0-9_]*", s) for s in x)
                for x in switches.values()) and
            (pairs or not entry["f"]) and
            all(set(pair) == {"tests", "controls"} for pair in pairs) and
            all(type(pair[key]) is list for pair in pairs
                for key in ("tests", "controls")) and
            all({x[:1] for x in pair["tests"]} == {"t"} for pair in pairs)
            and all({x[:1] for x in pair["controls"]} == {"c"}
                    for pair in pairs) and
            len(set(paired)) == len(paired) and
            set(paired) <= set(entry["rows"]))
    except (AttributeError, KeyError, TypeError):
        return False


def read_cases(path=CASES):
    """The list of 5.3's cases at PATH: its entries, in 5.3's order."""
    listed = read_json(path)
    require(isinstance(listed, dict) and set(listed) == {
        "schema", "spdx", "copyright", "purpose", "design_sha256",
        "cases"} and listed["schema"] == CASES_SCHEMA and re.fullmatch(
            r"[0-9a-f]{64}", str(listed["design_sha256"])) and type(
            listed["cases"]) is list,
            f"{pathlib.Path(path).name} is not the list of 5.3's cases")
    names = [entry.get("case") if isinstance(entry, dict) else None
             for entry in listed["cases"]]
    for name, entry in zip(names, listed["cases"]):
        require(case_form(entry, names),
                f"the list's entry {name!r} is not of its form")
    return listed["cases"]


def require_cases(rows, path=CASES):
    """ROWS ({name: row}, the declaration's) held to the list of 5.3's
    cases at PATH: each row's cases are the list's, and each case's rows
    are exactly the list's, so that each of a pair's tests and controls is
    a test row or a control row by its name; and each row's switches are
    the list's for it, as a set, so that a change of the declaration alone
    cannot take a row's defect away. The list's entries."""
    entries = read_cases(path)
    found = {entry["case"]: set() for entry in entries}
    for name, row in rows.items():
        unknown = sorted(set(row["cases"]) - set(found))
        require(not unknown, f"row {name}: a case that the list of 5.3's "
                f"cases lacks: {', '.join(unknown)}")
        for case in row["cases"]:
            found[case].add(name)
    for entry in entries:
        got = found[entry["case"]]
        require(got == set(entry["rows"]), f"{entry['case']}: rows "
                f"{', '.join(sorted(got)) or 'none'}; the list of 5.3's "
                f"cases names {', '.join(sorted(entry['rows']))}")
        for name, want in entry["switches"].items():
            have = sorted(rows[name].get("switches", []))
            require(set(have) == set(want), f"row {name}: switches "
                    f"{', '.join(have) or 'none'}; the list of 5.3's cases "
                    f"gives {', '.join(sorted(want)) or 'none'}")
    return entries


def design_cases(design=DESIGN):
    """5.3's rows as the design page gives them: each row's first cell, in
    order, its mark **F.** among it; and the SHA-256 of 5.3's text, from
    its heading to the next heading."""
    text = pathlib.Path(design).read_text(encoding="utf-8")
    start = text.index("\n### 5.3 ") + 1
    section = text[start:text.index("\n### 5.4 ", start) + 1]
    cells = re.findall(r"^\| (.+?) \| ", section, re.M)
    require(cells[:2] == ["Property", "---"], "5.3's table is not of its "
            "form")
    return cells[2:], hashlib.sha256(section.encode("utf-8")).hexdigest()


def design_check(cases=CASES, design=DESIGN):
    """The list at CASES against the page at DESIGN: an entry for each row
    of 5.3, in its order, its mark and property the row's first cell; and
    the list's digest that of 5.3's text. The differences."""
    cells, digest = design_cases(design)
    listed = ["**F.** " * entry["f"] + entry["property"]
              for entry in read_cases(cases)]
    bad = [f"5.3's row {n + 1}: {cell!r}, listed {got!r}" for n, (
        cell, got) in enumerate(itertools.zip_longest(cells, listed))
           if cell != got]
    if read_json(cases)["design_sha256"] != digest:
        bad.append(f"5.3's text's SHA-256 is {digest}")
    return bad


def expected_words(facts, oracle):
    """Each VS-domain hart's words at the end of a run with every change
    done, or as the row declares them: every word that the oracle reads
    (words_document()), 0 where no step writes it."""
    out = {item["name"]: 0 for item in facts.words_document()["words"]}
    for d in facts.domains:
        mine = [step for step in facts.steps if step["domain"] == d]
        last = mine[-1] if mine else None
        if last is not None:
            out[f"g{d}-request-state"] = last["to"]
            out[f"g{d}-request-number"] = last["number"]
            out[f"g{d}-record-state"] = last["to"]
            out[f"g{d}-record-hgatp"] = facts.hgatp(last["to"], d)
            out[f"g{d}-record-position"] = "nonzero-aligned"
            out[f"g{d}-record-number"] = last["number"]
            out[f"g{d}-private-state"] = last["to"]
            out[f"g{d}-private-served"] = last["number"]
    for name, value in oracle.get("words", {}).items():
        require(name in out, f"no such word: {name}")
        out[name] = value if value in FORMS else hexint(value)
    return out


def given(facts, fails, accounts, values, ends):
    """4.18: nothing that the failed change, or a later one, would give.
    A give's root is judged where it differs from the root that the row
    declares for the hart at the end (ENDS, w4's): where the two are one,
    the hart holds it by the row's own end. An account may show no
    successful result after the kind's results through the last step
    done before the failing one: the changes before the failing change,
    and of it each VS domain whose step comes before the failing step.
    An unmet kind's results are aligned as W1 aligns them, its first with
    the kind's second regime: each successful one beyond the steps done
    is a finding, its first among them; where a step done gives its
    first, the attempt is unmet (4.10). The writer makes each round's
    load and store in one state (guest/mvp-io.c, remap_child()): its
    first round's pair of results is a state's that the steps done give
    (the boot state's for a met writer; an unmet writer's pair differs
    from it, so it is a later state's)."""
    found = []
    first = next(step for step in facts.steps
                 if step["change"] == fails["change"] and
                 step["step"] == fails["step"])
    for step in facts.steps[first["number"] - 1:]:
        if step["kind"] != "give":
            continue
        d = step["domain"]
        hart = facts.hart[d]
        target = facts.hgatp(step["to"], d)
        if target != ends[hart] and values.get(f"hgatp-{hart}") == target:
            found.append(f"change {step['change']} step {step['step']}: "
                         f"hart {hart} holds the given state's root")
        if recorded(values, f"g{d}-request-number") >= step["number"]:
            found.append(f"change {step['change']} step {step['step']}: "
                         f"asked")
    for d in facts.domains:
        done = any(step["domain"] == d and step["number"] < first["number"]
                   for step in facts.steps
                   if step["change"] == fails["change"])
        upto = fails["change"] - 1 + done
        mine = accounts[d]
        if d == facts.writer and all(mine[kind] and mine[kind][0]["r"] == 1
                                     for kind in ("load", "store")):
            # One round's load and store are made in one state: the
            # first round's pair is a state's that the steps done give.
            pair = [mine[kind][0]["ok"] for kind in ("load", "store")]
            if pair not in ([READ in facts.rights(s, d), WRITE in
                             facts.rights(s, d)] for s in [0] + [
                                 change["to"] for change in
                                 facts.changes[:upto]]):
                found.append(f"g{d}'s first round {pair}: no state that "
                             f"the steps done give")
        for kind in ("load", "store") if d == facts.writer else ("load",):
            allowed = facts.sequence(d, kind, upto)
            skip = int(kind in accounts[d]["unmet"])
            seen = [line["ok"] for line in accounts[d][kind]]
            if any(seen[max(len(allowed) - skip, 0):]):
                found.append(f"g{d} {kind}: {seen}, a result beyond "
                             f"{allowed}")
    return found


def run_judge(args, row=None):
    """The judge's record of one run; ROW, the self-test's own row in place
    of the declaration's (test_row()). With --capture-only, remap's own
    run on its console alone, each verdict's line ending witness=capture.
    Its inputs read first: one that cannot be read, or an expectation of a
    test row (remap_test) on the capture alone, is no run's fault, and
    the judge writes no record, gives its reason on stderr, and returns 2.
    """
    capture = getattr(args, "capture_only", False)
    tail = " witness=capture" if capture else ""
    try:
        expect = read_json(args.expect)
        require(not capture or "remap_test" not in expect,
                "an expectation of a test row (remap_test), whose run is "
                "judged with the oracle's record, on the capture alone")
        facts = Facts(expect, defines(args.layout), defines(args.remap))
        row = test_row(args) if row is None else row
        console = pathlib.Path(args.console).read_text(encoding="utf-8",
                                                       errors="replace")
    except (Refused, KeyError, IndexError, TypeError, ValueError,
            StopIteration, OSError, AttributeError, struct.error) as error:
        print(f"BE_MVP_REMAP_JUDGE: not judged, an input not read: "
              f"{type(error).__name__}: {error}", file=sys.stderr)
        return 2
    try:
        require(isinstance(row, dict), "a row that is not an object")
        require(not capture or not row, "a row's run on its capture alone")
        record = None if capture else read_json(args.oracle)
        shown, end = console_end(console)
        results = [(name, judge(facts, alt, record, console, shown, capture))
                   for name, alt in alternatives(row)]
    except (Refused, KeyError, IndexError, TypeError, ValueError,
            StopIteration, OSError, AttributeError, struct.error) as error:
        pathlib.Path(args.out).write_text(
            f"BE_MVP_REMAP: FAIL {type(error).__name__}: {error}{tail}\n",
            encoding="utf-8")
        return 1
    # An alternative holds where its end is met and its findings are its
    # declared ones: in an unmet attempt, among them (4.10).
    held = [(name, result) for name, result in results
            if name is None or result[5] and (set(result[2]) <= set(
                result[3]) if result[4] else result[2] == result[3])]
    summary = [f"fact end: {end}"] + [
        f"fact alternative {name}: end {'met' if result[5] else 'not met'}, "
        f"found={','.join(result[2]) or '-'} declared="
        f"{','.join(result[3]) or '-'}"
        for name, result in results if name is not None]
    if len(held) != 1:
        # No one alternative holds: each alternative's findings, by its
        # name. An unmet attempt that several hold, each UNMET by its own
        # findings, is unmet (4.10).
        verdict = "UNMET" if held and all(
            result[4] for _, result in held) else "FAIL"
        lines = [f"finding {rule}: {name}: {text}" for name, result in
                 results for rule in RULES for text in result[0][rule]]
        # The record's and the console's facts, every alternative's alike.
        lines += [f"fact {text}" for text in results[0][1][1]] + summary
        lines += [f"BE_MVP_REMAP: {verdict} alternatives held="
                  f"{len(held)} of {len(results)}{tail}"]
    else:
        name, (findings, notes, found, declared, unmet, met, ends) = held[0]
        lines = [f"finding {rule}: {text}" for rule in RULES
                 for text in findings[rule]]
        lines += [f"fact {text}" for text in notes] + summary
        lines += [f"fact alternative={name}"] if name else []
        verdict = ("UNMET" if set(found) <= set(declared) else "FAIL") \
            if unmet else "PASS" if found == declared else "FAIL"
        if not met:
            # A row's end not met: whatever is unmet, a run that failed
            # is not made again.
            verdict = "FAIL ends=" + ",".join(
                e if isinstance(e, str) else e["class"] for e in ends) + \
                " not met"
        lines.append(f"BE_MVP_REMAP: {verdict} found="
                     f"{','.join(found) or '-'} declared="
                     f"{','.join(declared) or '-'}{tail}")
    pathlib.Path(args.out).write_text("\n".join(lines) + "\n",
                                      encoding="utf-8")
    return 0 if lines[-1].startswith("BE_MVP_REMAP: PASS") else 1


def run_words(args):
    """The oracle's words file, every run's alike; a test row's name held
    to the declaration first, as `judge` holds it."""
    try:
        facts = Facts(read_json(args.expect), defines(args.layout),
                      defines(args.remap))
        test_row(args)
    except (Refused, KeyError, TypeError, ValueError, OSError) as error:
        print(f"BE_MVP_REMAP: FAIL {type(error).__name__}: {error}",
              file=sys.stderr)
        return 1
    pathlib.Path(args.out).write_text(
        json.dumps(facts.words_document(), indent=1) + "\n",
        encoding="utf-8")
    return 0


def switch_bits(remap):
    """Each switch's bit in a test image's mask ({name: bit}), as the
    protocol header's block gives it: each name once, each bit once."""
    found = re.findall(r"defined\(BE_MVP_REMAP_TEST_(\w+)\) << (\d+)\)",
                       pathlib.Path(remap).read_text("utf-8"))
    bits = {name: int(bit) for name, bit in found}
    require(found and len(bits) == len(found) == len(set(bits.values())),
            "the protocol header's switches are not one bit each")
    return bits


def row_tokens(rows, bits):
    """`rows`: one token for each row of ROWS, in its order, for the
    build: NAME:KIND:SWITCHES:MASK:TREES:HEADER:HOOK:MACHINES:CLASSES, a
    list's items joined by commas, and - for none. MASK is the bits of the
    row's switches (its image's BE_MVP_REMAP_TEST_MASK); TREES, the VS
    domains whose trees the row's guests' arguments change (`dtb`);
    HEADER, the row's header (`outside`: `header` adds a state outside the
    derived mappings, 5.3); HOOK, the hooked role; CLASSES, the log run
    classes of its admitted ends (row_outcomes()), each once, in their
    order: `expect` writes the first's expectation, `expect --run-class`
    each further one's."""
    listed = lambda items: ",".join(items) or "-"
    return [":".join((
        name, row["kind"], listed(row.get("switches", [])),
        hex(sum(1 << bits[switch] for switch in row.get("switches", []))),
        listed(sorted(domain for domain, args in (
            row.get("guests") or {}).items() if args)),
        row.get("header") or "-",
        "-" if row.get("hook") is None else str(row["hook"]),
        listed(row["machines"]), listed(dict.fromkeys(
            entry["log"]["run"] for entry in row_outcomes(row)))))
            for name, row in rows.items()]


def tree_args(source, args):
    """A VS domain's tree's SOURCE, as the locked dtc decompiles it, with
    ARGS, a row's guest's ({key: value}), in its one bootargs: each of
    be.pace, be.changes, and be.limit there once, as the guest's reader
    requires (guest/mvp-io-args.h, mvp_remap_args()), its value the row's
    where the row gives one. Nothing else changes."""
    found = re.findall(r'\tbootargs = "([^"]*)";\n', source)
    require(len(found) == 1, "the tree has not one bootargs")
    words = found[0].split(" ")
    for key in ARGS:
        at = [n for n, word in enumerate(words)
              if word.startswith(f"be.{key}=")]
        require(len(at) == 1, f"the tree's be.{key} is not there once")
        if key in args:
            words[at[0]] = f"be.{key}={args[key]}"
    return source.replace(f'\tbootargs = "{found[0]}";\n',
                          f'\tbootargs = "{" ".join(words)}";\n')


IO_TOOLS = []


def io_call(name, *args):
    """check-io.py's NAME (loaded once, by importlib, for the build's
    commands and `counts` alone) on ARGS; its refusals, and a launch
    register that its header does not find, are this judge's."""
    if not IO_TOOLS:
        spec = importlib.util.spec_from_file_location("mvp_check_io",
                                                      HERE / "check-io.py")
        tools = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(tools)
        IO_TOOLS.append(tools)
    try:
        return getattr(IO_TOOLS[0], name)(*args)
    except (IO_TOOLS[0].Refused, StopIteration) as error:
        raise Refused(f"check-io.py's {name}: {error}") from error


def build_tree(args, row):
    """`dtb`: ROW's tree for VS domain --domain: its pinned tree with the
    row's guest's arguments (tree_args()), compiled by the dtc that it is
    given at the pinned tree's size, then decompiled, which must give the
    edited source exactly, so that nothing differs but those arguments. A
    VS domain whose guest the row gives none keeps its pinned tree: it is
    refused here."""
    guest = (row.get("guests") or {}).get(str(args.domain))
    require(guest, f"row {args.row}: VS domain {args.domain}'s tree is "
            f"the pinned one")
    pinned = pathlib.Path(args.pinned).read_bytes()
    source = tree_args(io_call("tree_source", args.dtc, pinned), guest)
    blob = io_call("run_tool", [args.dtc, "-q", "-I", "dts", "-O", "dtb",
                                "-S", str(len(pinned)), "-o", "-", "-"],
                   source.encode("ascii"))
    require(len(blob) == len(pinned) and io_call(
        "tree_source", args.dtc, blob) == source,
        "the row's tree does not decompile to its edited source")
    pathlib.Path(args.out).write_bytes(blob)


PAGE = r"\t\{ \{ [^{}]*\{[^{}]*\} \} \}, \\\n"
ROOT = r"\t\{ BE_MVP_C\([0-9]+\), BE_MVP_C\([0-9]+\) \}, \\\n"


def outside_header(text, most):
    """`header`, for a row whose header is `outside` (5.3: a state outside
    the derived mappings): the scenario's header TEXT with a state that no
    change names appended, VS domain 0 read and VS domain 1 read and
    write on the last state's declared page, with the last state's roots
    (no root added), and the states' count one more, at most MOST (the
    protocol header's). Its states must be in the generator's form, a
    page each; nothing else changes (the identity is the scenario's)."""
    count = re.findall(r"#define BE_MVP_SCENARIO_STATES\t\tBE_MVP_C\(([0-9]+)"
                       r"\)\n", text)
    pages, roots = (re.findall(
        rf"#define BE_MVP_SCENARIO_STATE_{name}_INITIALIZER \{{ \\\n"
        rf"((?:{entry})+)\}}\n", text) for name, entry in (
            ("PAGES", PAGE), ("ROOTS", ROOT)))
    require(len(count) == len(pages) == len(roots) == 1,
            "the header has not its states once, in the generator's form")
    n, page, root = int(count[0]), re.findall(PAGE, pages[0]), re.findall(
        ROOT, roots[0])
    require(n == len(page) == len(root), "the header's states are not its "
            "count")
    require(n < most, f"the header has the most states already, {most}")
    outside = page[-1][:page[-1].rindex("{") + 1] + (
        " (BE_MVP_GSTAGE_RIGHT_READ), \\\n\t      (BE_MVP_GSTAGE_RIGHT_READ"
        " | BE_MVP_GSTAGE_RIGHT_WRITE) } } }, \\\n")
    states = "#define BE_MVP_SCENARIO_STATES\t\tBE_MVP_C({})\n"
    for old, new in ((states.format(n), states.format(n + 1)),
                     (pages[0] + "}\n", pages[0] + outside + "}\n"),
                     (roots[0] + "}\n", roots[0] + root[-1] + "}\n")):
        require(text.count(old) == 1, "the header's states are not once")
        text = text.replace(old, new)
    return text


def build_header(args, row):
    """`header`: ROW's mvp-scenario.h and mvp-config.c in --out, by
    check-io.py's row_header() (the scenario's header with each launch
    register the row's, each recomputed from its pinned inputs first);
    for a row whose header is `outside`, with outside_header(), whose
    refusal comes before anything is written."""
    most = defines(args.remap)["REMAP_STATES_MAX"]
    outside = row.get("header") == "outside"
    if outside:
        outside_header(pathlib.Path(args.scenario_header).read_text("utf-8"),
                       most)
    io_call("row_header", args)
    if outside:
        path = pathlib.Path(args.out) / "mvp-scenario.h"
        path.write_text(outside_header(path.read_text("utf-8"), most),
                        "utf-8")


# A test image's run budget (src/mvp-runtime.c under BE_MVP_REMAP_TEST:
# 2^28 ticks), in place of remap's own in its BE_MVP:07 line.
TEST_BUDGET = 0x10000000
KERNEL = "[<s>] Kernel command line: "
POST = {"run": "post-launch-failure", "terminal": "before-fail"}
BREACH_TOOLS = []


def once(pattern, new, text):
    """TEXT with the one match of the expression PATTERN replaced by NEW."""
    require(len(re.findall(pattern, text)) == 1,
            f"{pattern} is not once in {text!r}")
    return re.sub(pattern, lambda _: new, text)


def hook_counts(hook):
    """The hooked role HOOK's M-mode counts, its zeros left out."""
    # tools/gen-breach.py's expected_counts() (loaded once, by importlib)
    # over remap's declaration of the role, as check-io.py's hook_counts()
    # over io-service's.
    if not BREACH_TOOLS:
        spec = importlib.util.spec_from_file_location(
            "mvp_gen_breach", HERE.parent / "tools" / "gen-breach.py")
        tool = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(tool)
        BREACH_TOOLS.append(tool)
    try:
        counts = BREACH_TOOLS[0].expected_counts(
            HERE.parent / "scenarios" / "remap" / ("breach-control.json" if
                                                   hook == "control" else
                                                   "breach.json"), hook)
    except BREACH_TOOLS[0].Refused as error:
        raise Refused(f"gen-breach.py's expected_counts: {error}") from error
    return {name: value for name, value in counts.items() if value}


def row_outcomes(row):
    """ROW's admitted ends: remap_test's outcomes."""
    # One entry for each kind of end (a pass, the run budget, each FAIL
    # class) that the row's ends and then its alternatives' declare, in
    # the order of its first end, each an outcome with its log's run class
    # (tests/log_module.py's); each end's DETAIL in its entry once, its
    # <N> and <X> by end_met()'s forms.
    entries = {}
    for end in row.get("ends", []) + [end for alt in row.get(
            "alternatives") or [] for end in alt.get("ends", [])]:
        boot = boot_end(end)
        if end in ("changes", "shutdown"):
            entry = {"outcome": {"pass": True}, "log": {
                "run": "complete", "terminal": "before-shutdown"}}
        elif end == "budget":
            entry = {"outcome": {"fail": "run-timeout", "after": "BE_MVP:10",
                                 "detail": "ticks", "prefix_domains": [0, 1],
                                 "run_budget_ticks": f"0x{TEST_BUDGET:x}"},
                     "log": dict(POST)}
        else:
            entry = {"outcome": {"fail": end["class"], "after": (
                "BE_MVP:02" if boot else "BE_MVP:10"), "detail_lines": [],
                "prefix_domains": [] if boot else [0, 1]}, "log": {
                    "run": "pre-measurement", "terminal": "none"} if boot
                     else dict(POST)}
        entry = entries.setdefault(entry["outcome"].get("fail"), entry)
        if isinstance(end, dict):
            template = "BE_MVP:DETAIL " + end["detail"]
            line = {"template": template, "regex": "^" + re.escape(
                template).replace("<N>", "(?:" + DEC[1:]).replace(
                    "<X>", HEX[1:-1]) + "$"}
            if line not in entry["outcome"]["detail_lines"]:
                entry["outcome"]["detail_lines"].append(line)
    return list(entries.values())


# `expect`: remap's expectation (tools/gen-scenario.py's) made a test row's,
# written to --out (a file that is not there): each pinned tree's digest
# and launch register the row's tree's (check-io.py's row_hashes()); the
# test images' run budget; each pace, changes, and limit that the row gives
# a guest in its command line, args line, and bootargs, and its lines cut
# after its role's r=1 lines (the capture checker holds the rest by the
# guest's grammar); a tree's source the row's; GIVE_FIRST's gives first; for
# `outside`, the state outside the derived mappings on its BE_MVP:03 lines,
# the last state's own lines held to its protocol first; the boundary's and
# the hook's parts; and remap_test, the test row's mark: its name, its
# admitted ends (row_outcomes()), the first of them the top level's (or
# --run-class's first, put first), each guest's admitted ends of its own
# (a declared child error, its limit; else its changes), and the capture
# findings that the row names, each at a step that remap's changes have.
def build_expect(args, row):
    """`expect`: ROW's expectation, in --out."""
    text = pathlib.Path(args.expect).read_text(encoding="utf-8")
    for old, new in io_call("row_hashes", args).items():
        text = text.replace(old, new)
    expect = loads(re.sub(r"budget_ticks=0x[0-9a-f]+",
                          f"budget_ticks=0x{TEST_BUDGET:x}", text))
    name, guests = row["name"], row.get("guests") or {}
    switches, hook = row.get("switches", []), row.get("hook")
    wholes = [whole for _, whole in alternatives(row)]
    require(all(fault.get("error") == "child" for whole in wholes
                for fault in whole.get("faults", [])),
            f"row {name}: a fault that is not its child's error")
    child = lambda d: [{"domain": d, "error": "child"} in whole.get(
        "faults", []) for whole in wholes]
    entries = row_outcomes(row)
    first = [entry for entry in entries if entry["log"]["run"] == (
        args.run_class or entries[0]["log"]["run"])][:1]
    require(first, f"row {name} has no end of the run class "
            f"{args.run_class}")
    expect["remap_test"] = {"row": name, "outcomes": first + [
        entry for entry in entries if entry is not first[0]],
                            "guest_ends": {str(d): [kind for kind, held in (
                                ("changes", not all(child(d))),
                                ("limit", any(child(d)))) if held]
                                for d in (0, 1)}}
    expect["outcome"] = first[0]["outcome"]
    expect["log"].update(first[0]["log"])
    expect["image"] = name
    if "capture" in row:
        changes = expect["protocol"]["changes"]
        require(all(c["change"] <= len(changes) and c["step"] <= len(
            changes[c["change"] - 1]["steps"]) for c in row["capture"]),
            f"row {name}: a capture finding at a step that remap's "
            f"changes do not have")
        expect["remap_test"]["capture"] = row["capture"]
    for item in expect["log"]["ranges"]:
        if item["object"] == "device-tree" and guests.get(str(
                item["domain"])):
            item["source"] = (f"gen/remap/tests/{name}/mvp-guest-g"
                              f"{item['domain']}.dtb")
    for d, binding in enumerate(expect["domains"]):
        lines, old = expect["domain_lines"][str(d)], binding["bootargs"]
        at = [n for n, line in enumerate(lines)
              if line.startswith(REMAP + "args ")]
        require(lines.count(KERNEL + old) == 1 and len(at) == 1,
                f"VS domain {d}'s lines have not one command line, as its "
                f"bootargs, and one args line")
        for key, value in (guests.get(str(d)) or {}).items():
            binding["bootargs"] = once(rf" be\.{key}=0x[0-9a-f]+",
                                       f" be.{key}={value}",
                                       binding["bootargs"])
            lines[at[0]] = once(rf" {key}=0x[0-9a-f]+", f" {key}={value}",
                                lines[at[0]])
            if key == "changes":
                expect["protocol"]["guest_changes"][str(d)] = int(value, 16)
        lines[lines.index(KERNEL + old)] = KERNEL + binding["bootargs"]
        cut = [n for n, line in enumerate(lines)
               if re.match(REMAP + "(load|store) r=1 ", line)]
        require(cut, f"VS domain {d}'s lines have no r=1 line")
        expect["domain_lines"][str(d)] = lines[:cut[-1] + 1]
    if "GIVE_FIRST" in switches:
        for change in expect["protocol"]["changes"]:
            change["steps"].sort(key=lambda step: (step["kind"] != "give",
                                                   step["domain"]))
    if row.get("header") == "outside":
        lines, states = expect["control_lines"], expect["protocol"]["states"]
        n = len(states)
        own = [f"BE_MVP:03 STATE_CHECKED state={n - 1} domain="
               f"{item['domain']} hart={item['hart']} root={item['root']} "
               f"page={item['pages'][0]['page']} pte="
               f"{item['pages'][0]['leaf'] or '0x0'}"
               for item in states[-1]["domains"]]
        at = [k for k, line in enumerate(lines) if line["template"] == own[0]]
        require(at and [line["template"] for line in lines[
            at[0]:at[0] + len(own)]] == own, f"the last state's "
                f"STATE_CHECKED lines are not its protocol's: {own}")
        lines[at[0] + len(own):at[0] + len(own)] = [
            {key: once(f"state={n - 1}", f"state={n}", text)
             for key, text in line.items()}
            for line in lines[at[0]:at[0] + len(own)]]
        for line in lines:
            if re.match("BE_MVP:03 (EXTENT_WRITTEN|STATES_CHECKED) ",
                        line["template"]):
                line.update({key: once(f"states={n}", f"states={n + 1}", text)
                             for key, text in line.items()})
    harts = expect["boundary"]["harts"]
    if "OFF" in switches:
        harts.update(dict.fromkeys(harts, "unconfined"))
    if hook is not None:
        hart = 0 if hook == "control" else expect["domains"][hook]["hart"]
        expect["breach"] = {"domain": hook, "hart": hart}
        if "OFF" not in switches:
            expect["boundary"]["counts"] = {str(hart): hook_counts(hook)}
    if any(entry["outcome"].get("after") == "BE_MVP:02" for entry in entries):
        harts.update({key: "boot" if key == "0" else "never-started"
                      for key in harts})
    with open(args.out, "x", encoding="utf-8", newline="\n") as handle:
        handle.write(json.dumps(expect, indent=1, sort_keys=True) + "\n")


# 4.18's counts: remap's own runs in the ordinary suite, each a toolchain
# and a machine (tests/run-qemu.sh names the run remap-MACHINE); a row's
# runs are gcc's, NAME, and on its second machine NAME-smepmp.
OWN_RUNS = (("clang", "k3-like"), ("gcc", "k3-like"),
            ("gcc", "k3-like-smepmp"))
COUNTS_SCHEMA = "be-mvp-remap-counts-v1"


def run_image(chain, run):
    """The boot ELF, relative to the build, that tests/run-qemu.sh boots
    for the run CHAIN/RUN that `counts` counts (its row_elf() and its test
    rows): remap's own image for remap-MACHINE, else the test row's."""
    if run.startswith("remap-"):
        return f"{chain}/remap/be-mvp-boot.elf"
    image = run.removesuffix("-smepmp")
    return f"{chain}/remap-tests/{image}/be-mvp-boot.elf"


def counts_record(rows, cases, runs, own, changes, bind=True):
    """4.18's counts from remap's own runs in the suite OWN and the rows'
    in RUNS (directories of tests/run-qemu.sh's): (the record's lines, the
    findings that refuse it). Each passing own run's CHANGES are tested
    changes; each F test of the list's pairs, whose step fails (so that
    its given rule runs), a tested failure, with its paired controls.
    Where BIND, each counted attempt is bound to its image as it now is:
    its row of its suite's attempts.tsv names the run's own boot ELF
    (run_image(), relative to the build: the suites are run-qemu.sh's
    BUILD/qemu/NAME) and that file's SHA-256, else the suite ran another
    image. (The evidence bundle binds attempts by rules of its own.)"""
    # Every run of every row, and of remap's own, must pass, its judge's
    # record too: in a record, each F test passed, its given rule finding
    # nothing (a test declares no findings), and each control passed.
    lines, wrong, ran = [], [], {}
    again = {own: "make qemu-test", runs: "make remap-test-check"}

    def bound(suite, chain, run, attempts):
        """'' where the attempt CHAIN/RUN number ATTEMPTS in SUITE ran its
        image as it now is, else the finding."""
        if suite not in ran:
            try:
                head, *body = (suite / "attempts.tsv").read_text(
                    encoding="utf-8").splitlines()
                ran[suite] = [dict(zip(head.split("\t"), line.split("\t")))
                              for line in body]
            except (OSError, ValueError):
                ran[suite] = []
        found = [(item.get("elf"), item.get("elf_sha256")) for item in ran[
            suite] if (item.get("toolchain"), item.get("run"), item.get(
                "attempt")) == (chain, run, str(attempts))]
        elf = run_image(chain, run)
        try:
            now = hashlib.sha256((suite.parent.parent / elf).read_bytes(
                )).hexdigest()
        except OSError:
            now = "missing"
        return "" if found == [(elf, now)] else (
            f"{suite}: {chain}-{run}.{attempts} ran " + (" and ".join(
                f"{x} {d}" for x, d in found) or "no image") + f", not {elf}"
            f" as it now is ({now}): the suite ran another image; run it "
            f"again ({again[suite]})")

    def judged(suite, table, chain, run):
        verdict, attempts = table.get((chain, run), ("absent", 0))
        stem = f"{chain}-{run}.{attempts}"
        try:
            text = (suite / f"{stem}.remap.txt").read_bytes()
        except OSError:
            text = b""
        passed = verdict == "PASS" and text.endswith(b"\n") and \
            text.splitlines()[-1].startswith(b"BE_MVP_REMAP: PASS ")
        image = bind and passed and bound(suite, chain, run, attempts)
        if passed and not image:
            return f"{stem} {hashlib.sha256(text).hexdigest()}"
        wrong.append(image or (f"{chain}/{run} {verdict}" if verdict != "PASS"
                               else f"{stem}: its judge's record does not "
                               f"pass"))
        return None
    mine, theirs = io_call("suite_runs", own), io_call("suite_runs", runs)
    for chain, machine in OWN_RUNS:
        lines.append(f"changes {changes} "
                     f"{judged(own, mine, chain, 'remap-' + machine)}")
    wrong += [f"{chain}/{run} is not one of remap's own runs" for chain,
              run in mine if run.startswith("remap-") and (
                  chain, run.removeprefix("remap-")) not in OWN_RUNS]
    done = {run: judged(runs, theirs, "gcc", run) for name, row in
            rows.items() for run in (name, name + "-smepmp")[:len(
                row["machines"])]}
    wrong += [f"{chain}/{run} is not a row's run" for chain, run in theirs
              if chain != "gcc" or run not in done]
    for case in cases:
        for pair in case.get("pairs", []):
            for test in pair["tests"]:
                if not all(whole.get("fails") for _, whole in alternatives(
                        rows[test])):
                    wrong.append(f"{test}: an F test whose step does not "
                                 f"fail")
                lines += [f"failure {case['case']} {test} {done[test]}"] + [
                    f"paired {case['case']} {test} {done[control]}"
                    for control in pair["controls"]]
    tally = lambda word: sum(line.startswith(word + " ") for line in lines)
    total = changes * tally("changes")
    return lines + [f"BE_MVP_REMAP_COUNTS: changes={total} failures="
                    f"{tally('failure')}"], wrong


def run_counts(args):
    """`counts`: 4.18's record (counts_record()) in --out, a file that is
    not there, its head its inputs' digests; where a finding refuses it,
    nothing written, one FAIL line on stderr, and status 1."""
    try:
        lines, wrong = counts_record(
            load_tests(args.tests, args.remap), read_json(CASES)["cases"],
            pathlib.Path(args.runs), pathlib.Path(args.own),
            len(read_json(args.expect)["protocol"]["changes"]))
        if wrong:
            raise Refused(f"{wrong[0]} ({len(wrong)} findings)")
        head = [f"schema={COUNTS_SCHEMA}"] + [
            f"{name}_sha256="
            f"{hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()}"
            for name, path in (("tests", args.tests), ("cases", CASES),
                               ("expect", args.expect))]
        with open(args.out, "x", encoding="utf-8", newline="\n") as handle:
            handle.write("\n".join(head + lines) + "\n")
    except (Refused, KeyError, TypeError, ValueError, OSError) as error:
        print(f"BE_MVP_REMAP_COUNTS: FAIL {type(error).__name__}: {error}",
              file=sys.stderr)
        return 1
    return 0


def run_build(args):
    """`rows`, `dtb`, `header`, and `expect`: the build's inputs from the
    declaration, each row held to its reader and to the list of 5.3's
    cases; one FAIL line on stderr, and status 1, for an input that is
    refused."""
    try:
        rows = load_tests(args.tests, args.remap)
        if args.command == "rows":
            text = " ".join(row_tokens(rows, switch_bits(args.remap))) + "\n"
        else:
            require(args.row in rows, f"tests.json has no {args.row}")
            text = {"dtb": build_tree, "header": build_header,
                    "expect": build_expect}[args.command](args, rows[args.row])
    except (Refused, KeyError, TypeError, ValueError, OSError) as error:
        print(f"BE_MVP_REMAP: FAIL {type(error).__name__}: {error}",
              file=sys.stderr)
        return 1
    sys.stdout.write(text or "")
    return 0


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--scratch")
    parser.add_argument("--no-removals", action="store_true")
    commands = parser.add_subparsers(dest="command")
    for name in ("words", "judge"):
        command = commands.add_parser(name)
        for key in ("--expect", "--out") + (
                ("--console",) if name == "judge" else (
                    "--layout", "--remap")):
            command.add_argument(key, required=True)
        command.add_argument("--tests")
        command.add_argument("--row")
        if name == "judge":
            # The tree's own headers unless given; the oracle's record,
            # or --capture-only (run_judge()).
            command.add_argument("--layout", default=str(
                REPO / "mvp/src/mvp-layout.h"))
            command.add_argument("--remap", default=str(
                REPO / "mvp/src/mvp-remap.h"))
            command.add_argument("--oracle")
            command.add_argument("--capture-only", action="store_true")
    rows = commands.add_parser("rows")
    for key in ("--tests", "--remap"):
        rows.add_argument(key, required=True)
    tree = commands.add_parser("dtb")
    for key in ("--tests", "--remap", "--row", "--pinned", "--dtc", "--out"):
        tree.add_argument(key, required=True)
    tree.add_argument("--domain", type=int, choices=(0, 1), required=True)
    for name, keys in (("header", ("--scenario-header", "--config")),
                       ("expect", ("--expect",))):
        command = commands.add_parser(name)
        for key in ("--tests", "--remap", "--row") + keys + (
                "--kernel", "--pinned0", "--pinned1", "--dtb0", "--dtb1",
                "--out"):
            command.add_argument(key, required=True)
    command.add_argument("--run-class")
    counts = commands.add_parser("counts")
    for key in ("--tests", "--remap", "--expect", "--runs", "--own",
                "--out"):
        counts.add_argument(key, required=True)
    args = parser.parse_args(argv)
    if args.self_test:
        if not args.scratch:
            parser.error("--self-test needs --scratch")
        return self_test(pathlib.Path(args.scratch), not args.no_removals)
    if args.command == "words":
        return run_words(args)
    if args.command == "judge":
        if args.capture_only and (args.oracle or args.tests or args.row):
            parser.error("--capture-only judges remap's own run: no "
                         "--oracle, --tests, or --row")
        if not args.capture_only and not args.oracle:
            parser.error("--oracle, or --capture-only")
        return run_judge(args)
    if args.command in ("rows", "dtb", "header", "expect"):
        return run_build(args)
    if args.command == "counts":
        return run_counts(args)
    parser.error("a command, or --self-test")
    return 2


REPO = pathlib.Path(__file__).resolve().parents[2]
# Hart 0's shutdown line in a run that ended by its changes.
DOWN = "BE_MVP:14 SHUTDOWN type=0 reason=0"


def fixture_expect():
    """remap's protocol (planning/mvp-m16-design.md, 4.10), in the form
    of the expectation that tools/gen-scenario.py writes."""
    def domain(d, root, root_hpa, hgatp, rights):
        return {"domain": d, "hart": d + 1, "root": root,
                "root_hpa": root_hpa, "hgatp": hgatp,
                "pages": [{"page": 0, "rights": rights, "leaf": [
                    None, "0x46000053", "0x460000d7"][len(rights)]}]}
    states = [
        {"index": 0, "name": "A", "domains": [
            domain(0, 0, "0x102020000", "0x8000100000102020",
                   [READ, WRITE]),
            domain(1, 0, "0x102030000", "0x8000200000102030", [])]},
        {"index": 1, "name": "B", "domains": [
            domain(0, 1, "0x1020c8000", "0x80001000001020c8", []),
            domain(1, 1, "0x1020e8000", "0x80002000001020e8", [READ])]},
        {"index": 2, "name": "C", "domains": [
            domain(0, 2, "0x1020d0000", "0x80001000001020d0", [READ]),
            domain(1, 1, "0x1020e8000", "0x80002000001020e8", [READ])]}]
    changes = [
        {"index": 0, "from": 0, "to": 1, "tick": 256, "bound_ticks": 64,
         "steps": [{"domain": 0, "hart": 1, "kind": "withdraw"},
                   {"domain": 1, "hart": 2, "kind": "give"}]},
        {"index": 1, "from": 1, "to": 2, "tick": 384, "bound_ticks": 32,
         "steps": [{"domain": 0, "hart": 1, "kind": "give"}]},
        {"index": 2, "from": 2, "to": 0, "tick": 512, "bound_ticks": 64,
         "steps": [{"domain": 1, "hart": 2, "kind": "withdraw"},
                   {"domain": 0, "hart": 1, "kind": "give"}]}]
    extents = [{"domain": 0, "hart": 1, "hpa": "0x1020c0000",
                "bytes": "0x20000"},
               {"domain": 1, "hart": 2, "hpa": "0x1020e0000",
                "bytes": "0x10000"}]
    return {"pages": [{"gpa": "0x84000000", "hpa": "0x118000000"}],
            "protocol": {"step_bound_ticks": 32, "states": states,
                         "changes": changes, "last_state": 0,
                         "extents": extents,
                         "guest_changes": {"0": 4, "1": 2}}}


# Change 1's REQUEST lines, as hart 0 printed them in a run of remap's own.
ASKED = ("BE_MVP:21 REQUEST change=1 step=1 domain=0 hart=1 action=withdraw "
         "state=1 number=1 tick=256 ticks=0x40754be",
         "BE_MVP:21 REQUEST change=1 step=2 domain=1 hart=2 action=give "
         "state=1 number=2 tick=257 ticks=0x40c9cac")


def fixture_console():
    """A passing run's console: change 1's REQUEST lines (hart 0 prints a
    guest's lines as it drains them, and these guests' after them: each is
    then unmet or met by its results, asked_first()), the guests' lines
    (guest/mvp-io.c), then hart 0's shutdown."""
    g0 = ["MVPINIT 01 START", "MVPINIT 02 UNAME",
          REMAP + "args role=remap-writer page=0x84000000 pace=0x14 "
          "changes=0x4 limit=0x3c",
          REMAP + "map va=0x3f8a000000 load_pc=0x10a8 store_pc=0x10b4",
          REMAP + "load r=1 ok value=0 seen=0 t_ms=900",
          REMAP + "store r=1 ok stored=1 seen=0 t_ms=900",
          REMAP + "load r=700 refused seen=0 t_ms=6800",
          REMAP + "store r=700 refused stored=699 seen=0 t_ms=6800",
          REMAP + "load r=900 ok value=699 seen=0 t_ms=10200",
          REMAP + "store r=1200 ok stored=1200 seen=0 t_ms=13500",
          REMAP + "end how=changes r=1300 changes=4 seen=0 stored=1300 "
          "t_ms=13600", "MVPINIT 05 RESULT pass", "MVPINIT 06 POWER_OFF"]
    g1 = ["MVPINIT 01 START", "MVPINIT 02 UNAME",
          REMAP + "args role=remap-reader page=0x84000000 pace=0x14 "
          "changes=0x2 limit=0x3c",
          REMAP + "map va=0x3f8a000000 load_pc=0x10a8 store_pc=none",
          REMAP + "load r=1 refused seen=0 t_ms=900",
          REMAP + "load r=300 ok value=699 seen=0 t_ms=6800",
          REMAP + "load r=600 refused seen=0 t_ms=13500",
          REMAP + "end how=changes r=610 changes=2 seen=0 stored=none "
          "t_ms=13700", "MVPINIT 05 RESULT pass", "MVPINIT 06 POWER_OFF"]
    return "\n".join(list(ASKED) + [f"BE_MVP_G0: {line}" for line in g0] +
                     [f"BE_MVP_G1: {line}" for line in g1] +
                     [DOWN]) + "\n"


def range_read(name, data):
    """The oracle's read of a range (tests/qemu_oracle.py)."""
    words = struct.unpack(f"<{len(data) // 8}Q", data)
    return {"name": name, "address": "0x0", "words": len(words),
            "sha256": hashlib.sha256(data).hexdigest(),
            "nonzero": [[i, f"0x{w:016x}"] for i, w in enumerate(words)
                        if w]}


def fixture_record(facts):
    """The oracle's record of that run."""
    frame = struct.pack("<Q", 1300) + bytes(4088)
    words = []
    for name, value in expected_words(facts, {}).items():
        value = 0x40 if value == "nonzero-aligned" else value
        words.append({"name": name, "value": f"0x{value:016x}"})
    csrs = [{"name": "hgatp-0", "value": "0x0"},
            {"name": "hgatp-1", "value": "0x8000100000102020"},
            {"name": "hgatp-2", "value": "0x8000200000102030"}]
    return {"schema": "be-mvp-qemu-oracle-v1", "result": {
        "verdict": "PASS", "detail": "guest shutdown; read complete"},
        "words": words, "csrs": csrs, "ranges": [
            range_read("p-frame", frame)] + [
            range_read(f"extent-{e['domain']}", facts.extent(e))
            for e in facts.extents]}


def words_check(facts):
    """The words' document against the two headers: each word at its
    place plus its field's own offset (src/mvp-remap.h), every field and
    no other; P's frame and each extent at its address and size; each
    hart's hgatp."""
    doc, remap = facts.words_document(), facts.remap
    places = {"REQUEST": ("CONTROL_MAILBOX_HPA", 0), "RECORD": (
        "HART_MAILBOX_HPA", 0), "PRIVATE": (
        "BLOCK_HPA", facts.layout["BLOCK_STATE_OFFSET"])}
    want = {f"g{d}-{kind}-{field}".lower(): facts.place(place, d) + at +
            remap[f"REMAP_{kind}_OFFSET"] + value
            for d in facts.domains for kind, (place, at) in places.items()
            for name, value in remap.items() for field in re.findall(
                rf"^REMAP_{kind}_(\w+)$", name) if field != "OFFSET"}
    got = {item["name"]: hexint(item["address"]) for item in doc["words"]}
    bad = [name for name in sorted(set(want) | set(got))
           if want.get(name) != got.get(name)]
    # P, one 4 KiB page; each extent the small or the large one.
    sizes = {remap["REMAP_EXTENT_SMALL"], remap["REMAP_EXTENT_LARGE"]}
    ranges = {"p-frame": (facts.page_hpa, 4096)} | {
        f"extent-{e['domain']}": (hexint(e["hpa"]), hexint(e["bytes"]))
        for e in facts.extents if hexint(e["bytes"]) in sizes}
    bad += [] if ranges == {item["name"]: (hexint(item["address"]), 8 * item[
        "words"]) for item in doc["ranges"]} else ["the ranges"]
    harts = [0] + [facts.hart[d] for d in facts.domains]
    return bad + ([] if doc["csrs"] == [{"name": f"hgatp-{h}", "hart": h,
                                         "csr": "hgatp"} for h in harts]
                  else ["the CSRs"])


def self_cases(facts):
    """(name, row, edit of the console, edit of the record, the rules
    that must find, or the message of a refusal or of a verdict line's
    rest, and the verdict, with the alternative that must hold, or
    "Refused" for a run that cannot be judged, "Error" for one whose
    judge stops on another error). Each case finds by one
    arm of each rule that it names."""
    g0, g1 = "BE_MVP_G0: " + REMAP, "BE_MVP_G1: " + REMAP

    def line(*pairs):
        def edit(text):
            for pair in pairs:
                if callable(pair):
                    text = pair(text)
                    continue
                old, new = pair
                if text.count(old) != 1:
                    raise ValueError(f"an edit that does not apply: {old}")
                text = text.replace(old, new)
            return text
        return edit

    def account_of(g, *bodies):
        """Guest G's REMAP lines after its map line, BODIES in their
        place."""
        def edit(text):
            lines = text.splitlines()
            mine = [n for n, text in enumerate(lines)
                    if text.startswith(f"BE_MVP_G{g}: {REMAP}")]
            return "\n".join(lines[:mine[1] + 1] + [
                f"BE_MVP_G{g}: {REMAP}{body}" for body in bodies] +
                lines[mine[-1] + 1:]) + "\n"
        return edit
    tail = lambda *more: lambda text: text + "\n".join(more) + "\n"
    # The run's end: hart 0's shutdown left out, or lines in its place.
    no_down = line((DOWN + "\n", ""))
    ended = lambda *more: line((DOWN, "\n".join(more)))

    def value(*pairs):
        def edit(record):
            for name, number in pairs:
                for item in record["words"] + record["csrs"]:
                    if item["name"] == name:
                        item["value"] = f"0x{number:x}"
        return edit

    def drop(key, name):
        def edit(record):
            record[key] = [item for item in record[key]
                           if item["name"] != name]
        return edit

    def extent_word(record):
        item = record["ranges"][1]
        item["sha256"] = "0" * 64
        item["nonzero"].append([0x40, "0x1"])

    def p_frame(*words):
        """P's frame read whole, WORDS (index, value) in it."""
        def edit(record):
            data = bytearray(4096)
            for index, number in words:
                struct.pack_into("<Q", data, 8 * index, number)
            record["ranges"][0] = range_read("p-frame", bytes(data))
        return edit

    def seeded(record):
        record["ranges"][1] = range_read("extent-0", facts.extent(
            facts.extents[0], {(0, 0x1000): 5}))
    keep = lambda thing: None
    same = lambda text: text
    b_g0, b_g1 = 0x80001000001020c8, 0x80002000001020e8
    before_600 = g1 + "load r=600 refused seen=0 t_ms=13500"
    end_1 = g1 + "end how=changes r=610 changes=2"
    fault = g1 + "fault r=605 kind=load signo=11 code=2 addr=0x3f8a000000 " \
        "pc=0x10a8\n"
    error = "\n" + g1 + "error step=child error=1"
    end_g1 = "stored=none t_ms=13700"
    no_form = (g0 + "store r=1 ok stored=1 seen=0",
               g0 + "store r=1 ok stored=1 seen=x")
    tick = lambda d, kind="tick": {"hart": d + 1, "class": kind, "detail": (
        f"domain={d} hart={d + 1} request number=<N> waited=<N>")}
    # These cases' failed steps end at hart 0's bound (which step the
    # DETAIL names is not this judge's to check).
    stopped = ended("BE_MVP:FAIL tick", "BE_MVP:DETAIL domain=0 hart=1 "
                    "request number=1 waited=33")
    timed_out = ended("BE_MVP:FAIL run-timeout",
                      "BE_MVP:DETAIL ticks=0x10000322")
    failed = {"fails": {"change": 1, "step": 1}, "ends": [tick(0)],
              "oracle": {"hgatp": {"1": 0, "2": 0}, "words": {
                  "g0-request-number": "0x1", "g1-request-number": "0x0"}}}
    asked = {"fails": failed["fails"], "ends": failed["ends"], "oracle": {
        "hgatp": failed["oracle"]["hgatp"],
        "words": {"g0-request-number": "0x1", "g1-request-number": "0x2"}}}
    refused_only = (g1 + "load r=300 ok value=699 seen=0 t_ms=6800\n" +
                    before_600 + "\n" + end_1,
                    g1 + "end how=limit r=610 changes=0")
    numbers = (("g0-request-number", 1), ("g1-request-number", 0))
    raw = lambda old, new: lambda record: json.dumps(record).replace(
        old, new, 1)
    late = (g1 + "load r=1 refused seen=0 t_ms=900\n" + g1 + "load r=300 ok "
            "value=699 seen=0 t_ms=6800", g1 + "load r=1 ok value=699 "
            "seen=0 t_ms=6800")
    limit1 = ("end how=changes r=610 changes=2",
              "end how=limit r=610 changes=1")
    told_1 = line(("changes=0x2 limit", "changes=0x1 limit"),
                  (before_600 + "\n" + end_1, g1 + "end how=changes r=310 "
                   "changes=1"))
    late_start = ("load r=1 refused seen=0 t_ms=13900", "end how=limit r=40 "
                  "changes=0 seen=0 stored=none t_ms=60000")
    regimes = ("load r=1 ok value=0 seen=0 t_ms=900", "store r=1 ok stored=1 "
               "seen=0 t_ms=900", "load r=700 refused seen=0 t_ms=6800",
               "store r=700 refused stored=699 seen=0 t_ms=6800")
    running = account_of(0, *regimes)
    # A run that fails at change 1 step 1: VS domain 0's first regime.
    cut_0 = account_of(0, *regimes[:2])
    unmet_w = ("load r=1 refused seen=0 t_ms=900", "store r=1 refused "
               "stored=none seen=0 t_ms=900", "load r=200 ok value=0 seen=0 "
               "t_ms=5000", "store r=500 ok stored=500 seen=0 t_ms=9000")
    first_0 = ("value=699 seen=0 t_ms=6800", "value=0 seen=0 t_ms=6800")
    second = {"fails": {"change": 1, "step": 2}, "ends": failed["ends"],
              "oracle": {"hgatp": {"1": 1, "2": 0},
                         "words": failed["oracle"]["words"]}}
    # Change 1 done: VS domain 1 given P, VS domain 0's give of change 2
    # the failing step.
    third = {"fails": {"change": 2, "step": 1}, "ends": failed["ends"],
             "oracle": {"hgatp": {"1": 1, "2": 1}, "words": {
                 "g0-request-number": "0x1", "g1-request-number": "0x2"}}}
    by_end = lambda other: {"alternatives": [
        {"name": "a", "ends": ["changes"]}, {"name": "b", "ends": [other]}]}
    position = {"oracle": {"words": {
        "g0-record-position": "nonzero-unaligned"}}}
    boot = {"ends": [{"hart": 0, "class": "gstage", "detail": "states "
                      "check=2 state=3 domain=<N> page=0 value=<X> "
                      "wanted=<X>"}],
            "oracle": {"hgatp": {"1": "zero", "2": "zero"}, "words": {
                name: "0x0" for name in expected_words(facts, {})}}}

    def unstarted(record):
        for item in record["words"] + record["csrs"]:
            item["value"] = "0x0"
        record["ranges"][1:] = [range_read(
            f"extent-{e['domain']}", bytes(hexint(e["bytes"])))
            for e in facts.extents]
    return [
        ("a passing run", {}, same, keep, [], "PASS"),
        ("a reader that sees P change", {}, line(
            (before_600, g1 + "value k=1 r=400 since=300 now=700 was=699 "
             "t_ms=7000\n" + before_600),
            ("load r=600 refused seen=0", "load r=600 refused seen=1"),
            ("end how=changes r=610 changes=2 seen=0",
             "end how=changes r=610 changes=2 seen=1")), keep, ["w2"],
         "FAIL"),
        ("a value line alone", {}, line(
            (before_600, g1 + "value k=1 r=400 since=300 now=700 was=699 "
             "t_ms=7000\n" + before_600)), keep, ["w2"], "FAIL"),
        ("a regime line's seen alone", {}, line(
            ("load r=600 refused seen=0", "load r=600 refused seen=1")),
         keep, ["w2"], "FAIL"),
        ("the end's seen alone", {}, line(
            ("changes=2 seen=0 " + end_g1, "changes=2 seen=1 " + end_g1)),
         keep, ["w2"], "FAIL"),
        ("a withdrawal that never took", {}, line(
            (g0 + "store r=700 refused stored=699 seen=0 t_ms=6800\n", "")),
         keep, ["account", "w1"], "FAIL"),
        ("r going down", {}, line((end_1, g1 + "end how=changes r=500 "
                                   "changes=2")), keep, ["account"], "FAIL"),
        ("map after a load", {}, line((
            g1 + "map va=0x3f8a000000 load_pc=0x10a8 store_pc=none\n" + g1 +
            "load r=1 refused seen=0 t_ms=900", g1 + "load r=1 refused "
            "seen=0 t_ms=900\n" + g1 + "map va=0x3f8a000000 load_pc=0x10a8 "
            "store_pc=none")), keep, ["account"], "FAIL"),
        ("a kind's first line not at r=1", {}, line(
            (g1 + "load r=1 refused", g1 + "load r=2 refused")), keep,
         ["account"], "FAIL"),
        ("two lines at r=1", {}, line(
            (g1 + "load r=300 ok", g1 + "load r=1 ok")), keep, ["account"],
         "FAIL"),
        ("two loads at one r", {}, line(
            (before_600, g1 + "load r=300 refused seen=0 t_ms=13500")),
         keep, ["account"], "FAIL"),
        ("a fault line at round 0", {"faults": [
            {"domain": 1, "fault": "load"}]}, line((
                g1 + "load r=1 refused", fault.replace("r=605", "r=0") + g1 +
                "load r=1 refused")), keep, ["account"], "FAIL"),
        ("a value since round 0", {}, line(
            (before_600, g1 + "value k=1 r=400 since=0 now=700 was=699 "
             "t_ms=7000\n" + before_600)), keep, ["account", "w2"], "FAIL"),
        ("map before args", {}, line((
            g1 + "args role=remap-reader page=0x84000000 pace=0x14 "
            "changes=0x2 limit=0x3c\n" + g1 + "map va=0x3f8a000000 "
            "load_pc=0x10a8 store_pc=none", g1 + "map va=0x3f8a000000 "
            "load_pc=0x10a8 store_pc=none\n" + g1 + "args role=remap-reader "
            "page=0x84000000 pace=0x14 changes=0x2 limit=0x3c")), keep,
         ["account"], "FAIL"),
        ("map after an error line", {"faults": [
            {"domain": 1, "error": "handler"}]}, line((
                g1 + "map va=", g1 + "error step=handler error=22\n" + g1 +
                "map va=")), keep, ["account"], "FAIL"),
        ("two lines of one result", {}, line(
            (before_600, g1 + "load r=400 ok value=699 seen=0 t_ms=7000\n" +
             before_600), (end_1, g1 + "end how=changes r=610 changes=3")),
         keep, ["account", "w1"], "FAIL"),
        ("a reader's store line", {}, line(
            (g1 + "load r=1 refused seen=0 t_ms=900", g1 + "load r=1 "
             "refused seen=0 t_ms=900\n" + g1 + "store r=1 refused "
             "stored=none seen=0 t_ms=900")), keep, ["account"], "FAIL"),
        ("a store's stored value", {}, line(
            ("store r=1200 ok stored=1200", "store r=1200 ok stored=1199")),
         keep, ["account"], "FAIL"),
        ("a refused store's stored value", {}, line((
            "store r=700 refused stored=699",
            "store r=700 refused stored=698")), keep, ["account", "w3"],
         "FAIL"),
        ("a value out of its numbering", {}, line(
            (before_600, g1 + "value k=2 r=400 since=300 now=700 was=699 "
             "t_ms=7000\n" + before_600)), keep, ["account", "w2"], "FAIL"),
        ("a value with no change", {}, line(
            (before_600, g1 + "value k=1 r=400 since=300 now=699 was=699 "
             "t_ms=7000\n" + before_600)), keep, ["account", "w2"], "FAIL"),
        ("a value since its own round", {}, line(
            (before_600, g1 + "value k=1 r=400 since=400 now=700 was=699 "
             "t_ms=7000\n" + before_600)), keep, ["account", "w2"], "FAIL"),
        ("a ninth value line", {}, line((before_600, "".join(
            f"{g1}value k={k} r={300 + k} since={299 + k} now={k} was="
            f"{k - 1} t_ms=7000\n" for k in range(1, 10)) + before_600)),
         keep, ["account", "w2"], "FAIL"),
        ("the end's changes not its regimes", {}, line(
            (end_1, g1 + "end how=changes r=610 changes=3")), keep,
         ["account"], "FAIL"),
        ("a fault line", {}, line((end_1, fault + end_1)), keep,
         ["account"], "FAIL"),
        ("an error line", {}, line((end_g1, end_g1 + error)), keep,
         ["account"], "FAIL"),
        ("a declared fault line", {"faults": [{"domain": 1, "fault": "load"}]},
         line((end_1, fault + end_1)), keep, [], "PASS"),
        ("a declared error line", {"faults": [{"domain": 1, "error": "child"}]},
         line((end_g1, end_g1 + error)), keep, [], "PASS"),
        ("a declared child error of status 2", {"faults": [
            {"domain": 0, "error": "child"}]}, line((
                "t_ms=13600", "t_ms=13600\n" + g0 + "error step=child error=2")),
         keep, ["account"], "FAIL"),
        ("a declared child error of status 139", {"faults": [
            {"domain": 0, "error": "child"}]}, line((
                "t_ms=13600", "t_ms=13600\n" + g0 +
                "error step=child error=139")), keep, ["account"], "FAIL"),
        ("a declared fault line, and a line of no form",
         {"faults": [{"domain": 1, "fault": "load"}]},
         line((end_1, fault + end_1), no_form), keep, ["account", "w1"],
         "FAIL"),
        ("a declared fault line not seen",
         {"faults": [{"domain": 1, "fault": "load"}]}, same, keep,
         ["account"], "FAIL"),
        ("a declared fault line, and a second such line",
         {"faults": [{"domain": 1, "fault": "load"}]},
         line((end_1, fault + fault.replace("r=605", "r=606") + end_1)),
         keep, ["account"], "FAIL"),
        ("a declared fault line, and an error line",
         {"faults": [{"domain": 1, "fault": "load"}]},
         line((end_1, fault + end_1), (end_g1, end_g1 + error)), keep,
         ["account"], "FAIL"),
        ("a declared fault line, and an error line in its place",
         {"faults": [{"domain": 1, "fault": "load"}]},
         line((end_g1, end_g1 + error)), keep, ["account"], "FAIL"),
        ("a faults entry of no form", {"faults": [{"domain": 1}]}, same, keep,
         "faults not of its form", "Refused"),
        ("a faults entry with a third key", {"faults": [
            {"domain": 1, "fault": "load", "error": "child"}]}, same, keep,
         "faults not of its form", "Refused"),
        ("a faults entry for no VS domain",
         {"faults": [{"domain": 7, "fault": "load"}]}, same, keep,
         "faults not of its form", "Refused"),
        ("a faults entry whose VS domain is a boolean",
         {"faults": [{"domain": False, "fault": "load"}]}, same, keep,
         "faults not of its form", "Refused"),
        ("a faults entry twice", {"faults": [
            {"domain": 1, "fault": "load"}] * 2}, same, keep,
         "faults not of its form", "Refused"),
        ("a line of no form", {}, line(no_form), keep, ["account", "w1"],
         "FAIL"),
        ("a fault line's signo -0", {"faults": [
            {"domain": 1, "fault": "load"}]}, line((end_1, fault.replace(
                "signo=11", "signo=-0") + end_1)), keep, ["account"], "FAIL"),
        ("a complete account that lacks a regime", {}, line(
            (before_600 + "\n" + end_1, g1 + "end how=changes r=610 "
             "changes=1")), keep, ["w1"], "FAIL"),
        ("an account that is no prefix", {"ends": ["shutdown"]}, line(
            (end_1, g1 + "load r=605 ok value=1300 seen=0 t_ms=13600\n" +
             g1 + "end how=limit r=610 changes=3")), keep, ["w1"], "FAIL"),
        ("a first value that is not the writer's last", {}, line(
            ("load r=300 ok value=699", "load r=300 ok value=650")), keep,
         ["w3"], "FAIL"),
        ("P's frame not the last store", {}, same, p_frame((0, 5)), ["w3"],
         "FAIL"),
        ("P's frame with a word other than word 0", {}, same, p_frame(
            (0, 1300), (5, 1)), ["w3"], "FAIL"),
        ("a writer's end stored=none after its stores", {}, line(
            ("changes=4 seen=0 stored=1300", "changes=4 seen=0 stored=none")),
         keep, ["account", "w3"], "FAIL"),
        ("a writer's end not its last round's, P's frame the end's", {}, line(
            ("changes=4 seen=0 stored=1300", "changes=4 seen=0 stored=1200")),
         p_frame((0, 1200)), ["account"], "FAIL"),
        ("a reader's end with a stored value", {}, line(
            ("changes=2 seen=0 stored=none", "changes=2 seen=0 stored=5")),
         keep, ["account"], "FAIL"),
        ("a hart left in another state", {}, same, value(("hgatp-1", b_g0)),
         ["w4"], "FAIL"),
        ("a hart in the state that the row declares",
         {"oracle": {"hgatp": {"1": 1}}}, same, value(("hgatp-1", b_g0)),
         [], "PASS"),
        ("a hart that the row declares zero",
         {"oracle": {"hgatp": {"1": "zero"}}, "findings": ["reach"]}, same,
         value(("hgatp-1", 0)), ["reach"], "PASS"),
        ("a hart in no declared state", {}, same,
         value(("hgatp-2", 0x8000200000102099)), ["reach", "w4"], "FAIL"),
        ("a successful access outside the union", {}, line(
            (g1 + "load r=1 refused seen=0 t_ms=900", g1 + "load r=1 "
             "refused seen=0 t_ms=900\n" + g1 + "store r=1 ok stored=1 "
             "seen=0 t_ms=900")), keep, ["account", "reach"], "FAIL"),
        ("hart 0 with a G-stage root", {}, same, value(("hgatp-0", 1)),
         ["reach"], "FAIL"),
        ("an extent written", {}, same, extent_word, ["extents"], "FAIL"),
        ("an extent that the row seeds",
         {"oracle": {"seeds": [[0, "0x1000", "0x5"]]}}, same, seeded, [],
         "PASS"),
        ("a request out of its run", {}, same,
         value(("g1-request-number", 3)), ["words"], "FAIL"),
        ("a record's position not aligned", {}, same,
         value(("g0-record-position", 0x44)), ["words"], "FAIL"),
        ("words that the row declares",
         {"oracle": {"words": {"g1-request-number": "0x2"}}}, same,
         value(("g1-request-number", 2)), [], "PASS"),
        ("a declared word that the oracle does not read",
         {"oracle": {"words": {"g1-request-served": "0x2"}}}, same, keep,
         "oracle not of its form", "Refused"),
        ("a control whose declared findings are found",
         {"findings": ["w4"]}, same, value(("hgatp-1", b_g0)), ["w4"],
         "PASS"),
        ("a declared finding not found", {"findings": ["w3", "w4"]}, same,
         value(("hgatp-1", b_g0)), ["w4"], "FAIL"),
        ("a finding beside the declared one", {"findings": ["w4"]}, same,
         value(("hgatp-1", b_g0), ("g0-record-position", 0x44)),
         ["w4", "words"], "FAIL"),
        ("a give made after a failed step",
         {"fails": {"change": 1, "step": 1}, "ends": failed["ends"],
          "oracle": {"hgatp": {"1": 0}}}, stopped,
         value(("hgatp-2", 0x80002000001020e8)), ["given", "w4"], "FAIL"),
        ("a failed run that gave nothing", failed, line(
            refused_only, cut_0, stopped), value(*numbers), [], "PASS"),
        ("a failed run: the given root alone", failed, line(
            refused_only, cut_0, stopped), value(*numbers, ("hgatp-2", b_g1)),
         ["given", "w4"], "FAIL"),
        ("a failed run: the give asked alone", asked, line(
            refused_only, cut_0, stopped), value(*numbers, (
                "g1-request-number", 2)), ["given"], "FAIL"),
        ("a failed run: the given regime alone", failed, line(
            (before_600 + "\n" + end_1, g1 + "end how=limit r=610 "
             "changes=1"), cut_0, stopped), value(*numbers), ["given"],
         "FAIL"),
        ("a give after a withdrawal that was done", second, line(
            refused_only, account_of(0, *regimes, "load r=900 ok value=699 "
                                     "seen=0 t_ms=10200"), stopped),
         value(*numbers, ("hgatp-1", b_g0)), ["given"], "FAIL"),
        ("a withdrawal done before the failing step", second, line(
            refused_only, running, stopped), value(*numbers, (
                "hgatp-1", b_g0)), [], "PASS"),
        ("an unmet reader whose first result a failed change would give",
         failed, line(account_of(1, "load r=1 ok value=699 seen=0 t_ms=6800"),
                      cut_0, stopped), value(*numbers), ["given"], "FAIL"),
        ("an unmet reader whose first result a step done gives", third, line(
            account_of(1, "load r=1 ok value=699 seen=0 t_ms=6800"),
            running, stopped), value(("g0-request-number", 1), (
                "g1-request-number", 2), ("hgatp-1", b_g0), ("hgatp-2", b_g1)),
         [], "UNMET"),
        ("a writer's first round of a state that the failed change gives",
         third, line(account_of(0, "load r=1 ok value=0 seen=0 t_ms=4250",
                                "store r=1 refused stored=none seen=0 "
                                "t_ms=4250"), account_of(
             1, "load r=1 refused seen=0 t_ms=900", "load r=300 ok value=0 "
             "seen=0 t_ms=6800"), stopped), value(
             ("g0-request-number", 1), ("g1-request-number", 2),
             ("hgatp-1", b_g0), ("hgatp-2", b_g1)), ["given"], "FAIL"),
        ("an unmet writer's later result that a failed change would give", {
            "fails": {"change": 3, "step": 2}, "ends": failed["ends"],
            "oracle": {"hgatp": {"1": 2}, "words": {
                "g0-request-number": "0x3", "g1-request-number": "0x4"}}},
         line(account_of(0, *unmet_w), first_0, stopped), value(
             ("g0-request-number", 3), ("g1-request-number", 4),
             ("hgatp-1", 0x80001000001020d0)), ["given"], "FAIL"),
        ("a successful result after a refused one, beyond a failed step", {
            "fails": {"change": 3, "step": 1}, "ends": failed["ends"],
            "oracle": {"hgatp": {"1": 2, "2": 1}, "words": {
                "g0-request-number": "0x3", "g1-request-number": "0x2"}}},
         line(account_of(0, *regimes, "load r=900 ok value=699 seen=0 t_ms="
                         "10200", "load r=1000 refused seen=0 t_ms=11000",
                         "load r=1100 ok value=699 seen=0 t_ms=12000"),
              account_of(1, "load r=1 refused seen=0 t_ms=900", "load r=300 "
                         "ok value=699 seen=0 t_ms=6800"), stopped), value(
             ("g0-request-number", 3), ("g1-request-number", 2), (
                 "hgatp-1", 0x80001000001020d0), ("hgatp-2", b_g1)),
         ["given", "w1"], "FAIL"),
        ("an unmet reader", {}, line(late, limit1, (end_g1, end_g1 + error)),
         keep, [], "UNMET"),
        # The same first load printed before hart 0's first request for
        # VS domain 1 (the review's case): made under the state at boot, it
        # is judged so, and fails; printed just after it, still unmet.
        ("an early reader's first load before its first request", {}, line(
            late, limit1, (end_g1, end_g1 + error), (ASKED[1] + "\n", ""),
            (late[1], late[1] + "\n" + ASKED[1])), keep,
         "ends=changes not met found=account,w1 declared=-", "FAIL"),
        ("an unmet reader's first load just after its first request", {},
         line(late, limit1, (end_g1, end_g1 + error), (ASKED[1] + "\n", ""),
              (late[1], ASKED[1] + "\n" + late[1])), keep, [], "UNMET"),
        ("an unmet reader's second error line", {}, line(
            late, limit1, (end_g1, end_g1 + error + error)), keep,
         ["account"], "FAIL"),
        ("an unmet reader told one change, by its changes", {"guests": {
            "1": {"changes": "0x1"}}}, line(
            ("changes=0x2 limit", "changes=0x1 limit"), late,
            (end_1, end_1[:-1] + "1")), keep, [], "UNMET"),
        ("an unmet reader still running where every step was done",
         {"ends": ["budget"]}, line(account_of(
             1, "load r=1 ok value=699 seen=0 t_ms=6800"), timed_out), keep,
         ["w1"], "FAIL"),
        ("an unmet reader still running, in a run that ends whole", {},
         account_of(1, "load r=1 ok value=699 seen=0 t_ms=6800"), keep,
         "ends=changes not met found=account,w1 declared=-", "FAIL"),
        ("an unmet reader at its limit without the last withdrawal", {},
         account_of(1, "load r=1 ok value=699 seen=0 t_ms=2820", "end how="
                    "limit r=10000000 changes=0 seen=0 stored=none t_ms=60000",
                    "error step=child error=1"), keep, ["w1"], "FAIL"),
        ("an unmet reader at its limit, the last withdrawal seen", {},
         account_of(1, "load r=1 ok value=699 seen=0 t_ms=2820", "load r="
                    "4000000 refused seen=0 t_ms=5605", "end how=limit r="
                    "10000000 changes=1 seen=0 stored=none t_ms=60000",
                    "error step=child error=1"), keep, [], "UNMET"),
        ("an unmet writer that started in a state that reads, its loads met",
         {}, line(account_of(
             0, "load r=1 ok value=0 seen=0 t_ms=10000", "store r=1 refused "
             "stored=none seen=0 t_ms=10000", "store r=1200 ok stored=1200 "
             "seen=0 t_ms=13500", "end how=limit r=1300 changes=1 seen=0 "
             "stored=1300 t_ms=60000", "error step=child error=1"), first_0),
         keep, [], "UNMET"),
        ("an unmet reader's error of another status", {}, line(
            late, limit1, (end_g1, end_g1 + error[:-1] + "2")), keep,
         ["account"], "FAIL"),
        ("an unmet reader's fault line", {}, line(
            late, limit1, (end_g1, end_g1 + error),
            (g1 + "end how=limit", fault + g1 + "end how=limit")), keep,
         ["account"], "FAIL"),
        ("an unmet reader's error, its end by its changes", {}, line(
            late, (end_1, end_1[:-1] + "1"), (end_g1, end_g1 + error)), keep,
         ["account"], "FAIL"),
        ("a reader that started after every change", {}, account_of(
            1, *late_start, "error step=child error=1"), keep,
         "ends=changes not met found=account,w1 declared=-", "FAIL"),
        ("a reader that started after every change, no error line", {},
         account_of(1, *late_start), keep,
         "ends=changes not met found=account,w1 declared=-", "FAIL"),
        ("no guest line", {}, lambda text: DOWN + "\n", keep,
         "ends=changes not met found=account,w1 declared=-", "FAIL"),
        ("no end line", {}, lambda text: "".join(
            at for at in text.splitlines(True) if " REMAP end " not in at),
         keep, "ends=changes not met found=account declared=-", "FAIL"),
        ("a console cut after its seventh guest line", {}, lambda text:
         "".join(text.splitlines(True)[:7]), keep,
         "ends=changes not met found=account,w1 declared=-", "FAIL"),
        ("a row whose ends are changes alone, a met guest at its limit",
         {"ends": ["changes"]}, line(("how=changes r=610", "how=limit r=610")),
         keep, "ends=changes not met found=account declared=-", "FAIL"),
        ("a failed run: an account with no args line", failed, line(
            refused_only, cut_0, stopped, (g1 + "args role=remap-reader page="
                                          "0x84000000 pace=0x14 changes=0x2 "
                                          "limit=0x3c\n", "")),
         value(*numbers), ["account"], "FAIL"),
        ("a shutdown, an account with no end line", {"ends": ["shutdown"]},
         line((end_1 + " seen=0 " + end_g1 + "\n", "")), keep, ["account"],
         "FAIL"),
        ("a shutdown, a met reader at its limit without the last withdrawal",
         {"ends": ["shutdown"]}, line((before_600 + "\n" + end_1, g1 +
                                       "end how=limit r=610 changes=1")),
         keep, ["w1"], "FAIL"),
        ("an unmet writer", {}, line(account_of(
            0, *unmet_w, "end how=limit r=1300 changes=2 seen=0 stored=1300 "
            "t_ms=60000", "error step=child error=1"), first_0), keep, [],
         "UNMET"),
        ("an unmet writer, the reader's first value not 0", {}, account_of(
            0, *unmet_w, "end how=limit r=1300 changes=2 seen=0 stored=1300 "
            "t_ms=60000", "error step=child error=1"), keep, ["w3"], "FAIL"),
        ("an attempt UNMET whose later regimes are wrong", {}, line(
            late, (end_1, g1 + "load r=605 ok value=1300 seen=0 t_ms=13600\n"
                   + end_1)), keep, ["w1"], "FAIL"),
        ("an unmet reader, w2 declared and not found", {"findings": ["w2"]},
         line(late, limit1, (end_g1, end_g1 + error)), keep, [], "UNMET"),
        ("an unmet reader, w2 declared, w1 found", {"findings": ["w2"]}, line(
            late, (end_1, g1 + "load r=605 ok value=1300 seen=0 t_ms=13600\n"
                   + end_1)), keep, ["w1"], "FAIL"),
        ("w2 declared and not found in a met run", {"findings": ["w2"]},
         same, keep, [], "FAIL"),
        ("an unmet reader, the alternative whose w2 is not found", {
            "alternatives": [{"name": "a", "ends": ["changes"], "findings": [
                "w2"]}, {"name": "b", "ends": ["budget"]}]}, line(
            late, limit1, (end_g1, end_g1 + error)), keep, [], "UNMET a"),
        ("an unmet reader, an alternative that does not declare w1", {
            "alternatives": [{"name": "a", "ends": ["changes"], "findings": [
                "w2"]}, {"name": "b", "ends": ["budget"]}]}, line(
            late, (end_1, g1 + "load r=605 ok value=1300 seen=0 t_ms=13600\n"
                   + end_1)), keep, "alternatives held=0 of 2", "FAIL"),
        ("a reader told one change", {"guests": {"1": {"changes": "0x1"}}},
         told_1, keep, [], "PASS"),
        ("a writer told three changes", {"guests": {"0": {"changes": "0x3"}}},
         line(("changes=0x4 limit", "changes=0x3 limit"),
              (g0 + "store r=1200 ok stored=1200 seen=0 t_ms=13500\n" + g0 +
               "end how=changes r=1300 changes=4 seen=0 stored=1300",
               g0 + "end how=changes r=1000 changes=3 seen=0 stored=699")),
         p_frame((0, 699)), [], "PASS"),
        ("no row, a reader that echoes one change and ends by it", {},
         told_1, keep, ["account", "w1"], "FAIL"),
        ("no row, an echo of no change", {}, line(
            ("changes=0x2 limit", "changes=0x0 limit")), keep, ["account"],
         "FAIL"),
        ("a declared pace not echoed", {"guests": {"0": {"pace": "0x0"}}},
         same, keep, ["account"], "FAIL"),
        ("a writer's args of the reader's role", {}, line(
            ("role=remap-writer", "role=remap-reader")), keep, ["account"],
         "FAIL"),
        ("an args page that is not P's", {}, line(
            ("page=0x84000000 pace=0x14 changes=0x2",
             "page=0x84001000 pace=0x14 changes=0x2")), keep, ["account"],
         "FAIL"),
        ("a reader's map with a store_pc", {}, line(
            ("store_pc=none", "store_pc=0x10b4")), keep, ["account"], "FAIL"),
        ("a writer's map with no store_pc", {}, line(
            ("store_pc=0x10b4", "store_pc=none")), keep, ["account"], "FAIL"),
        ("an account still running where every step was done",
         {"ends": ["budget"]}, line(running, timed_out), keep, ["w1"],
         "FAIL"),
        ("an account still running where a step was not done",
         {"ends": ["budget"], "oracle": {"words": {
             "g0-record-number": "0x3"}}}, line(running, timed_out),
         value(("g0-record-number", 3)), [], "PASS"),
        ("an account still running where the row's step fails",
         {"fails": {"change": 3, "step": 2}, "ends": failed["ends"],
          "findings": ["given"]}, line(running, stopped), keep, ["given"],
         "PASS"),
        ("a position that the row declares not aligned", position, same,
         value(("g0-record-position", 0x41)), [], "PASS"),
        ("an aligned position where the row declares it not", position, same,
         keep, ["words"], "FAIL"),
        ("the alternative of the guests' changes", by_end("budget"),
         same, keep, [], "PASS a"),
        ("the alternative of the run budget", by_end("budget"), timed_out,
         keep, [], "PASS b"),
        ("no alternative's end", by_end("budget"), no_down, keep,
         "alternatives held=0 of 2", "FAIL"),
        ("a met run, its end's alternative declaring w2 not found", {
            "alternatives": [{"name": "a", "ends": ["changes"], "findings": [
                "w2"]}, {"name": "b", "ends": ["budget"]}]}, same, keep,
         "alternatives held=0 of 2", "FAIL"),
        ("a shutdown that returned", by_end("budget"), tail(
            "BE_MVP:FAIL shutdown-returned"), keep,
         "alternatives held=0 of 2", "FAIL"),
        ("a SHUTDOWN line of another form", {}, line(
            (DOWN, "BE_MVP:14 SHUTDOWNx")), keep,
         "ends=changes not met found=- declared=-", "FAIL"),
        ("an unmet reader, the alternative of the guests' changes",
         by_end("budget"), line(late, limit1, (end_g1, end_g1 + error)),
         keep, [], "UNMET a"),
        ("a guest at its limit, no end by its changes", by_end("shutdown"),
         line(("how=changes r=610", "how=limit r=610")), keep, [],
         "PASS b"),
        ("an end by its class and its DETAIL", {"alternatives": [
            {"name": "a", "ends": [tick(1)]}, {"name": "b", "ends": [tick(0)]},
            {"name": "c", "ends": [tick(1, "ring")]}]}, ended(
            "BE_MVP:FAIL tick", "BE_MVP:DETAIL domain=1 hart=2 request "
            "number=4 waited=33"), keep, [], "PASS a"),
        ("two alternatives that hold", {"alternatives": [
            {"name": "a"}, {"name": "b"}]}, same, keep,
         "alternatives held=2 of 2", "FAIL"),
        ("an unmet reader that two alternatives hold", {"alternatives": [
            {"name": "a", "findings": ["w2"]}, {"name": "b", "findings": [
                "w2", "w3"]}]}, line(late, limit1, (end_g1, end_g1 + error)),
         keep, "alternatives held=2 of 2", "UNMET"),
        ("the alternative that its findings hold", {"alternatives": [
            {"name": "a", "findings": ["w4"]}, {"name": "b"}]}, same,
         value(("hgatp-1", b_g0)), ["w4"], "PASS a"),
        ("one alternative alone", {"alternatives": [{"name": "a"}]}, same,
         keep, "alternatives of no form", "Refused"),
        ("an alternative's key that it cannot replace", {"alternatives": [
            {"name": "a", "switches": []}, {"name": "b"}]}, same, keep,
         "alternatives of no form", "Refused"),
        ("two alternatives of one name", {"alternatives": [
            {"name": "a"}, {"name": "a"}]}, same, keep,
         "alternatives of no form", "Refused"),
        ("an alternative of an empty name", {"alternatives": [
            {"name": ""}, {"name": "b"}]}, same, keep,
         "alternatives of no form", "Refused"),
        ("an end of no form", {"ends": ["sometime"]}, same, keep,
         "ends not of its form", "Refused"),
        ("ends declared empty", {"ends": []}, same, keep,
         "ends not of its form", "Refused"),
        ("an end twice", {"ends": ["changes", "changes"]}, same, keep,
         "ends not of its form", "Refused"),
        ("an end of an empty class", {"ends": [
            {"hart": 0, "class": "", "detail": "x"}]}, same, keep,
         "ends not of its form", "Refused"),
        ("an end whose DETAIL names two harts", {"ends": [
            {"hart": 1, "class": "x", "detail": "hart=1 hart=2"}]}, same, keep,
         "ends not of its form", "Refused"),
        ("an end whose hart is a boolean", {"ends": [dict(
            tick(0), hart=True, detail="domain=0 hart=True request")]}, same,
         keep, "ends not of its form", "Refused"),
        ("a boot end beside another end", {"ends": boot["ends"] + [
            "changes"]}, same, keep, "a boot end beside another end",
         "Refused"),
        ("a state's index below zero", {"oracle": {"hgatp": {"1": -1}}}, same,
         keep, "oracle not of its form", "Refused"),
        ("a state's index past the scenario's states",
         {"oracle": {"hgatp": {"1": 3}}}, same, keep,
         "oracle not of its form", "Refused"),
        ("seeds that are not a list", {"oracle": {"seeds": ""}}, same, keep,
         "oracle not of its form", "Refused"),
        ("a seed outside its VS domain's extent",
         {"oracle": {"seeds": [[1, "0x10000", "0x1"]]}}, same, keep,
         "oracle not of its form", "Refused"),
        ("a failed change past the protocol's", {
            "fails": {"change": 4, "step": 1}, "ends": [tick(0)]}, stopped,
         keep, "fails not of its form", "Refused"),
        ("a failed step that the protocol does not have", {
            "fails": {"change": 2, "step": 2}, "ends": [tick(0)]}, stopped,
         keep, "a failed step that the protocol does not have", "Refused"),
        ("a row that is not an object", [], same, keep,
         "a row that is not an object", "Refused"),
        ("an oracle record that is not an object", {}, same,
         lambda record: "[]", "AttributeError: 'list' object", "Error"),
        ("a writer's end stored past 64 bits", {}, line((
            "stored=1300 t_ms=13600", "stored=18446744073709551616 "
            "t_ms=13600")), keep, "error: 'Q' format requires", "Error"),
        ("a failed step and no ends", {"fails": {"change": 1, "step": 1}},
         stopped, keep, "a failed step and no ends", "Refused"),
        ("a single row's end the run budget, a run ended by its changes",
         {"ends": ["budget"]}, same, keep,
         "ends=budget not met found=- declared=-", "FAIL"),
        ("a single row's end a FAIL class, a run ended by its changes",
         {"ends": [tick(0)]}, same, keep,
         "ends=tick not met found=- declared=-", "FAIL"),
        ("a single row's end by its changes, no SHUTDOWN line",
         {"ends": ["changes"]}, no_down, keep,
         "ends=changes not met found=- declared=-", "FAIL"),
        ("a run that is to end whole, a FAIL after the guests' end lines",
         {}, ended("BE_MVP:FAIL ring", "BE_MVP:DETAIL domain=0 hart=1 "
                   "record=9"), keep,
         "ends=changes not met found=- declared=-", "FAIL"),
        ("a run that is to end whole, cut after the guests' end lines", {},
         no_down, keep, "ends=changes not met found=- declared=-", "FAIL"),
        ("an unmet reader, its run's end met", {"ends": ["changes"]}, line(
            late, limit1, (end_g1, end_g1 + error)), keep, [], "UNMET"),
        ("an unmet reader, its run's end not met", {"ends": ["changes"]},
         line(late, limit1, (end_g1, end_g1 + error), no_down), keep,
         "ends=changes not met found=- declared=-", "FAIL"),
        ("an alternative that declares neither, held to its changes", {
            "alternatives": [{"name": "a"}, {"name": "b", "ends": [
                "budget"]}]}, timed_out, keep, [], "PASS b"),
        ("a boot failure before the barrier", boot, lambda text: (
            "BE_MVP:FAIL gstage\nBE_MVP:DETAIL states check=2 state=3 "
            "domain=1 page=0 value=0x0 wanted=0x1\n"), unstarted, [], "PASS"),
        ("a record of another schema", {}, same, lambda record: record.update(
            schema="be-mvp-qemu-oracle-v0"), "not an oracle record",
         "Refused"),
        ("a key twice", {}, same, lambda record: json.dumps(record)[:-1] +
         ', "schema": "be-mvp-qemu-oracle-v1"}', "a key twice: schema",
         "Refused"),
        ("a number that is not finite", {}, same,
         raw('"words": [', '"extra": NaN, "words": ['),
         "a non-finite number: NaN", "Refused"),
        ("no read of P's frame", {}, same, lambda record: record.update(
            ranges=record["ranges"][1:]),
         "the record has no read of P's frame", "Refused"),
        ("no read of extent 1", {}, same, drop("ranges", "extent-1"),
         "no read of extent 1", "Refused"),
        ("an oracle record whose own reading failed", {}, same,
         lambda record: record["result"].update(verdict="FAIL"),
         "the oracle's own verdict is not PASS", "Refused"),
        ("an end line twice", {}, line((end_g1, end_g1 + "\n" + end_1 +
                                        " seen=0 " + end_g1)), keep,
         ["account"], "FAIL"),
        ("a load line after its end", {}, line((end_g1, end_g1 + "\n" + g1 +
         "load r=620 ok value=1300 seen=0 t_ms=13800")), keep, ["account"],
         "FAIL"),
        ("a word that the record lacks", {}, same, drop(
            "words", "g1-request-number"),
         "the record has no word g1-request-number", "Refused"),
        ("no hgatp of a VS-domain hart", {}, same, drop("csrs", "hgatp-2"),
         "the record has no hgatp of hart 2", "Refused"),
        ("no hgatp of hart 0", {}, same, drop("csrs", "hgatp-0"),
         "the record has no hgatp of hart 0", "Refused"),
    ]


def reader_cases():
    """(row, or None for the file; key; value, or ... to delete; refusal)"""
    cap = {"rule": "record-hgatp", "change": 1, "step": 1}
    keys = {"cases": [[], [1]], "switches": [["NONE"]], "header": ["x"],
            "findings": [{"w2": 0}, ["w2", "w2"], ["w9"]], "hook": [2],
            "guests": [{"2": {}}] + [{"0": {k: x}} for k, x in (
                ("limit", "8"), ("pace", "0x3e9"), ("changes", "0x0"),
                ("lim", "0x8"), ("limit", "0x08"), ("limit", "0xA"))],
            "machines": [["k3-like-smepmp"]],
            "fails": [{"change": 1}, {"change": 1, "step": 0},
                      {"change": 9, "step": 1}, {"change": 1, "step": 3}],
            "ends": [[], {"changes": 0}, [{"hart": 0, "detail": ""}],
                     [{"hart": 0, "class": "", "detail": ""}],
                     ["changes", "changes"]] + [
                [{"hart": h, "class": "x", "detail": d}]
                for h, d in ((2, "hart=1"), (1, ""), (3, "hart=3"),
                             (1, "hart=1 hart=1"))],
            "oracle": [{"seed": []}, {"words": {"g0-request-hgatp": "0x1"}},
                       {"words": {"g0-request-state": "0x01"}},
                       {"seeds": ""}] + [
                {"hgatp": {h: s}} for h, s in (("0", 0), ("1", -1), ("1", 4))
            ] + [{"seeds": [s]} for s in (
                [2, "0x100", "0x1"], [0, "100", "0x1"], [0, "0x104", "0x1"],
                [0, "0x100", "1"], [0, "0x20000", "0x1"])],
            "faults": [{}, [{"domain": 0, "fault": "exec"}],
                       [{"domain": 0, "error": "exec"}],
                       [{"domain": 0, "error": "child"}] * 2],
            "capture": [[], cap, [{}], [cap] * 2] + [
                [dict(cap, **c)] for c in (
                    {"rule": "record-state"}, {"change": 0}, {"change": 9},
                    {"step": 0}, {"step": 3}, {"change": "1"}, {"x": 0})]}
    c, h, off, t = "c-order", "h-extent-c", "h-extent-c-off", "t-outside"
    boot = {"hart": 0, "class": "x", "detail": "states "}
    return [("t-hgatp", key, value, f"'s {key} not of its form")
            for key, values in keys.items() for value in values] + [
        (None, "schema", TESTS_SCHEMA, None), (None, "x", 0, "remap's"),
        (None, "schema", "x", "remap's"), (None, "rows", {}, "remap's"),
        (None, "scenario", "anchor", "remap's"), (None, "rows", [1], "None"),
        (c, "hook", True, "boolean"), (c, "fails", {"step": 0.5}, "fraction"),
        (c, "name", 1, "row 1 "), (c, "kind", "x", "order'"),
        (c, "kind", "test", "order'"), (c, "machines", ..., "order'"),
        (c, "x", 0, "order'"), (c, "name", "c-fence", "fence'"),
        (c, "ends", ..., "no ends"), (off, "kind", "hostile", "-off'"),
        (h, "switches", ["OFF"], "OFF"), (off, "switches", [], "OFF"),
        (off, "hook", None, "OFF"), (t, "ends", [boot, "changes"], "boot"),
        (t, "alternatives", [{"name": "a"}, {"name": "b"}], "boot end"),
        ("t-ended", "findings", ["w2"], "a test"), (c, "hook", 0, "a hook"),
        ("t-ring", "alternatives", [{"name": "a", "findings": ["w9"]},
                                    {"name": "b"}], "a's findings"),
        (c, "alternatives", [{"name": "a", "capture": [cap]}, {"name": "b"}],
         "alternatives of no form"),
        # The list of 5.3's cases (require_cases()): a case that the list
        # lacks; a case whose rows are fewer, or more, than the list's; a
        # row's switches other than the list's (fewer, more), and the same
        # set in another order.
        (c, "cases", ["order", "x"], "lacks: x"),
        (c, "cases", ["order"], "give-first: rows none"),
        (c, "cases", ["order", "give-first", "fence"],
         "fence: rows c-fence, c-order"),
        ("t-ring", "name", "t-ring-2", "ring: rows t-ring-2"),
        ("c-fence", "switches", ..., "row c-fence: switches none; the list "
         "of 5.3's cases gives INSTALL_NOFENCE"),
        ("c-fence", "switches", ["INSTALL_NOFENCE", "NO_BOUND"],
         "row c-fence: switches INSTALL_NOFENCE, NO_BOUND; the list"),
        ("t-ended", "switches", ["NO_BOUND"], "the list of 5.3's cases "
         "gives none"),
        ("c-hgatp-take", "switches", ["NO_TAKE_HGATP_CHECK", "HGATP_REFUSED",
                                      "NO_RESUME_CHECK", "NO_INSTALL_CHECK"],
         None)]


def list_cases():
    """(the case, an edit of a copy of the list of 5.3's cases, which
    changes it or returns another document, and the refusal that the edit
    must meet, or None)"""
    whole, entry = "is not the list of 5.3's cases", "is not of its form"
    top = lambda **changes: lambda doc: doc.update(changes)
    at = lambda n, **changes: lambda doc: doc["cases"][n].update(changes)
    pair = lambda tests, controls, **more: dict(tests=tests,
                                                controls=controls, **more)
    hgatp = lambda *pairs: at(4, pairs=list(pairs))

    def unpaired(doc):
        doc["cases"][4].pop("pairs")

    def unswitched(doc):
        doc["cases"][0].pop("switches")
    return [
        ("the list as it stands", lambda doc: None, None),
        ("an array of its keys", lambda doc: list(doc), whole),
        ("another schema", top(schema="be-mvp-remap-cases-v0"), whole),
        ("a key more at the top", top(note="-"), whole),
        ("a digest of 63 digits", top(design_sha256="0" * 63), whole),
        ("cases an object", top(cases={}), whole),
        ("an entry that is not an object",
         lambda doc: doc["cases"].append([]), entry),
        ("a case named twice",
         lambda doc: doc["cases"].append(dict(doc["cases"][0])), entry),
        ("a case's name of no form", at(0, case="Order"), entry),
        ("a property empty", at(0, property=""), entry),
        ("a property a number", at(0, property=5), entry),
        ("f a boolean", at(0, f=False), entry),
        ("f 2", at(0, f=2), entry),
        ("a key more in an entry", at(0, note="-"), entry),
        ("pairs where f is 0", at(0, rows=["t-x", "c-order"], switches={
            "t-x": [], "c-order": ["GIVE_FIRST"]}, pairs=[
            pair(["t-x"], ["c-order"])]), entry),
        ("f 1 and no pairs", unpaired, entry),
        ("f 1 and pairs empty", hgatp(), entry),
        ("no rows", at(0, rows=[], switches={}), entry),
        ("rows an object", at(0, rows={"c-order": 1}), entry),
        ("a row twice", at(0, rows=["c-order", "c-order"]), entry),
        ("a row's name of no form", at(0, rows=["x-order"], switches={
            "x-order": ["GIVE_FIRST"]}), entry),
        ("an entry with no switches", unswitched, entry),
        ("switches a list", at(0, switches=[["GIVE_FIRST"]]), entry),
        ("switches for a row that the rows lack", at(0, switches={
            "c-order": ["GIVE_FIRST"], "c-x": []}), entry),
        ("a row's switches a text", at(0, switches={
            "c-order": "GIVE_FIRST"}), entry),
        ("a switch twice", at(0, switches={
            "c-order": ["GIVE_FIRST", "GIVE_FIRST"]}), entry),
        ("a switch's name of no form", at(0, switches={
            "c-order": ["give_first"]}), entry),
        ("a pair with a key more", hgatp(pair(["t-hgatp"], [
            "c-hgatp-take"], x=[])), entry),
        ("a pair's tests an object", hgatp(pair({"t-hgatp": 1}, [
            "c-hgatp-take"])), entry),
        ("a pair's controls an object", hgatp(pair(["t-hgatp"], {
            "c-hgatp-take": 1})), entry),
        ("a pair with no test", hgatp(pair([], ["c-hgatp-take"])), entry),
        ("a pair with no control", hgatp(pair(["t-hgatp"], [])), entry),
        ("a pair's test named as a control", hgatp(pair([
            "c-hgatp-install"], ["c-hgatp-take"])), entry),
        ("a pair's control named as a test", at(11, pairs=[pair([
            "t-ended"], ["t-ended-both"])]), entry),
        ("a pair's row that the entry's rows lack", hgatp(pair([
            "t-hgatp"], ["c-other"])), entry),
        ("a row in two pairs", hgatp(pair(["t-hgatp"], ["c-hgatp-install"]),
                                     pair(["t-hgatp"], ["c-hgatp-take"])),
         entry)]


def design_variants(page):
    """(the case, an edit of a copy of the list, an edit of a copy of the
    design PAGE, and the difference that design_check() must find, or
    None)"""
    def one(old, new):
        require(page.count(old) == 1, f"an edit that does not apply: {old}")
        return lambda text: text.replace(old, new)
    same, keep = (lambda text: text), (lambda doc: None)

    def unmark(doc):
        doc["cases"][7].update(f=0)
        doc["cases"][7].pop("pairs")
    return [
        ("as they stand", keep, same, None),
        ("a property changed", lambda doc: doc["cases"][2].update(
            property="The fence's operand"), same, "5.3's row 3: "),
        ("an F mark taken away", unmark, same, "5.3's row 8: "),
        ("a case more", lambda doc: doc["cases"].append(dict(
            doc["cases"][0], case="more")), same, "5.3's row 18: None"),
        ("a row of 5.3 changed", keep, one("| The fence's operands |",
                                           "| The fences' operands |"),
         "5.3's row 3: "),
        ("5.3's text changed outside its table", keep, one(
            "**By tools, with no run**", "**By tools, and no run**"),
         "SHA-256"),
        ("5.3's table's head changed", keep, one(
            "| Property | Test |", "| Properties | Test |"),
         "5.3's table is not of its form"),
        ("5.2 changed", keep, one("hart's `hgatp` at the end is the root",
                                  "hart's `hgatp` at its end is the root"),
         None),
        ("5.4's heading changed", keep, one(
            "### 5.4 What is not tested,", "### 5.4 What is not tested;"),
         None)]


def named_cases(facts, scratch, inputs):
    """The row by name (--tests T --row NAME): a copy of tests.json whose
    c-order declares w4 alone, judged with hart 1 left at state B's root,
    and the same run with no row; a name that T lacks, and either option
    alone, refused; `words`, which holds the name to T as `judge` does
    and writes every run's document. The failures, and the cases' count."""
    doc = read_json(REPO / "mvp/scenarios/remap/tests.json")
    at = next(n for n, row in enumerate(doc["rows"])
              if row["name"] == "c-order")
    doc["rows"][at] = {key: doc["rows"][at][key] for key in (
        "name", "kind", "cases", "switches", "machines")} | {
            "ends": ["changes"], "findings": ["w4"]}
    tests, record = scratch / "named-tests.json", fixture_record(facts)
    tests.write_text(json.dumps(doc), encoding="utf-8")
    next(item for item in record["csrs"] if item["name"] == "hgatp-1")[
        "value"] = "0x80001000001020c8"
    run = {"oracle": scratch / "named.record",
           "console": scratch / "named.console", "out": scratch / "named.out"}
    run["oracle"].write_text(json.dumps(record), encoding="utf-8")
    run["console"].write_text(fixture_console(), encoding="utf-8")
    # A row that the declaration lacks, or either option alone: an input
    # not read, no record (since the review of 2027-01-01), its reason on
    # stderr.
    both = "NONE Refused: --tests and --row go together"
    judged = ((tests, "c-order", "PASS found=w4 declared=w4"),
              (None, None, "FAIL found=w4 declared=-"),
              (tests, "c-none", "NONE Refused: tests.json has no row c-none"),
              (None, "c-order", both), (tests, None, both))
    failures = []
    for path, name, want in judged:
        run["out"].unlink(missing_ok=True)
        with contextlib.redirect_stderr(io.StringIO()) as err:
            status = run_judge(argparse.Namespace(**inputs, **{
                key: str(value) for key, value in run.items()}, row=name,
                tests=path and str(path)))
        if want.startswith("NONE "):
            if status != 2 or run["out"].exists() or err.getvalue() != (
                    f"BE_MVP_REMAP_JUDGE: not judged, an input not read: "
                    f"{want[5:]}\n"):
                failures.append(f"--tests {path and path.name} --row "
                                f"{name}: exit {status}, {err.getvalue()!r}")
            continue
        got = run["out"].read_text(encoding="utf-8").splitlines()[-1]
        if got != f"BE_MVP_REMAP: {want}" or status != (want[0] == "F"):
            failures.append(f"--tests {path and path.name} --row {name}: "
                            f"{got} (exit {status})")
    plain = scratch / "named-words"
    run_words(argparse.Namespace(**inputs, tests=None, row=None,
                                 out=str(plain)))
    for name, want in (("c-order", 0), ("c-none", 1)):
        out = scratch / f"named-words-{name}"
        with contextlib.redirect_stderr(io.StringIO()):
            status = run_words(argparse.Namespace(
                **inputs, tests=str(tests), row=name, out=str(out)))
        if status != want or out.exists() != (want == 0) or (
                not want and out.read_bytes() != plain.read_bytes()):
            failures.append(f"words with the row {name}: exit {status}")
    return failures, len(judged) + 2


# The list's two rules, each removed in a copy by returning at its head:
# the declaration's rows held to the list, and the list held to 5.3.
LIST_RULES = (("cases", "def require_cases(rows, path=CASES):\n"),
              ("design", "def design_check(cases=CASES, design=DESIGN):\n"))


def outcome(function, *args):
    """FUNCTION's value on ARGS; or `refused: ` and its refusal's text;
    or, for any other error, `raised: ` and the error (a rule that
    raises: a finding)."""
    try:
        return function(*args)
    except Refused as error:
        return f"refused: {error}"
    except Exception as error:  # a rule that raises: a finding
        return f"raised: {error!r}"


def build_cases(scratch, remap):
    """The build's inputs: `rows`' tokens, each field's, and the header's
    bits; `dtb`'s edit of a tree's source, and the command with stand-ins
    for check-io.py's two tools (no dtc here). The failures, and the
    number of cases."""
    tests = REPO / "mvp/scenarios/remap/tests.json"
    rows = outcome(load_tests, tests, remap)
    if isinstance(rows, str):  # the declaration as it stands refused
        return [f"build: tests.json {rows}"], 0
    tokens = outcome(row_tokens, rows, switch_bits(remap))
    if isinstance(tokens, str):
        return [f"build: rows {tokens}"], 0
    # Worked by hand from the declaration and src/mvp-remap.h's bits;
    # c-bound's mask holds the lowest bit (NO_SERVE) and the highest
    # (NO_BOUND); c-position-below's ends are of two log run classes.
    P = "post-launch-failure"
    want = [
        "c-order:control:GIVE_FIRST:0x8000:0,1:-:-:k3-like,k3-like-smepmp:"
        "complete", f"c-bound:control:NO_SERVE,NO_BOUND:0x4000001:-:-:-:"
        f"k3-like:{P}",
        "c-hgatp-take:control:HGATP_REFUSED,NO_INSTALL_CHECK,NO_RESUME_CHECK,"
        f"NO_TAKE_HGATP_CHECK:0x810018:-:-:-:k3-like:{P}",
        "c-index-count:control:BAD_INDEX_COUNT,NO_REQUEST_CHECK,NO_SLOT_CHECK"
        f":0x40006:-:-:-:k3-like:{P}", f"t-ended:test:-:0x0:1:-:-:k3-like:{P}",
        f"t-ring:test:-:0x0:0:-:-:k3-like:{P}",
        "t-outside:test:-:0x0:-:outside:-:k3-like:pre-measurement",
        "c-outside:control:NO_STATE_CHECK:0x20000:0,1:outside:-:k3-like:"
        "complete", "c-position-below:control:POSITION_BELOW,"
        f"NO_POSITION_CHECK:0x1000040:0,1:-:-:k3-like:complete,{P}",
        "h-extent-g0:hostile:-:0x0:0,1:-:0:k3-like,k3-like-smepmp:complete",
        "h-extent-c-off:off:OFF:0x400:0,1:-:control:k3-like:complete"]
    failures = [f"rows: {token} not given" for token in want
                if token not in tokens]
    if [token.split(":")[0] for token in tokens] != list(rows):
        failures.append("rows: not a token for each row, in its order")
    # A VS domain whose guest has no arguments keeps its pinned tree. A
    # row's classes: each once, in its admitted ends' order (a run budget,
    # a ring, then a pass), none for a row with no ends.
    guests = ({"1": {"limit": "0x8"}, "0": {"pace": "0x0"}},
              {"0": {}, "1": {"limit": "0x8"}})
    ring = {"hart": 1, "class": "ring", "detail": "domain=0 hart=1 record=9"}
    ends = ([], ["budget", ring, "changes"])
    if row_tokens({str(n): {"kind": "test", "machines": ["k3-like"],
                            "guests": g, "ends": e} for n, (g, e) in
                   enumerate(zip(guests, ends))},
                  {}) != ["0:test:-:0x0:0,1:-:-:k3-like:-",
                          f"1:test:-:0x0:1:-:-:k3-like:{P},complete"]:
        failures.append("rows: a row's trees, or its classes")
    text = pathlib.Path(remap).read_text("utf-8")
    for name, old, new in (
            ("a bit twice", "REQUEST_CHECK) << 1)", "REQUEST_CHECK) << 0)"),
            ("a name twice", "TEST_NO_REQUEST_CHECK) << 1)",
             "TEST_NO_SERVE) << 1)"), ("no switch", "<<", "<")):
        (scratch / "mvp-remap.h").write_text(text.replace(old, new), "utf-8")
        got = str(outcome(switch_bits, scratch / "mvp-remap.h"))
        if not got.startswith("refused: "):
            failures.append(f"the header's bits, {name}: {got[:60]}")
    # The command: its one line; a declaration refused, one FAIL line on
    # stderr and status 1 (here, a row renamed, which the list refuses).
    doc = read_json(tests)
    doc["rows"][-1]["name"] += "-2"
    (scratch / "tests.json").write_text(json.dumps(doc), encoding="utf-8")
    for declaration, line in ((tests, " ".join(tokens) + "\n"),
                              (scratch / "tests.json", "")):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            status = outcome(main, ["rows", "--tests", str(declaration),
                                    "--remap", str(remap)])
        if (out.getvalue(), status, err.getvalue()[:18]) != (
                line, int(not line), "" if line else "BE_MVP_REMAP: FAIL"):
            failures.append(f"rows on {declaration.name}: {status}")
    # `dtb`: the row's arguments in the tree's one bootargs, nothing else
    # changed (another property, and a word that holds an argument's name).
    tree = ('/dts-v1/;\n\n/ {\n\tmodel = "be.pace=0x14";\n\n\tchosen {\n'
            '\t\tbootargs = "console=hvc0 -- be.guest=0 be.pace=0x14 '
            'xbe.limit=0x1 be.changes=0x4 be.limit=0x3c";\n\t};\n};\n')
    for args, old, new in (
            ({"pace": "0x0"}, " be.pace=0x14 x", " be.pace=0x0 x"),
            ({"changes": "0x20", "limit": "0x258", "pace": "0x3e8"},
             "0x14 xbe.limit=0x1 be.changes=0x4 be.limit=0x3c",
             "0x3e8 xbe.limit=0x1 be.changes=0x20 be.limit=0x258"),
            ({}, "", "")):
        if outcome(tree_args, tree, args) != tree.replace(old, new):
            failures.append(f"dtb: {args}")
    for name, old, new, reason in (
            ("an argument twice", "be.guest=0", "be.pace=0x1 be.guest=0",
             "be.pace is not there once"),
            ("an argument absent", " be.changes=0x4", "",
             "be.changes is not there once"),
            ("two bootargs", "\tmodel", '\tbootargs = "be.pace=0x1 '
             'be.changes=0x1 be.limit=0x1";\n\tmodel', "not one bootargs"),
            ("no bootargs", "\t\tbootargs", "\t\tbootarg",
             "not one bootargs")):
        got = str(outcome(tree_args, tree.replace(old, new), {"pace": "0x0"}))
        if not (got.startswith("refused: ") and reason in got):
            failures.append(f"dtb, {name}: {got[:60]}")
    # The command: the stand-ins compile at -S and decompile, each for the
    # dtc given; one that loses a byte, one of another size, and one that
    # refuses (check-io.py's refusal, a class apart), each refused for its
    # reason. A refused tree is written nowhere.
    class ToolRefused(Exception):
        """check-io.py's refusal, in the stand-ins."""

    def refuse(data, size):
        raise ToolRefused(f"dtc refused {len(data)} bytes at -S {size}")
    pinned = scratch / "pinned.dtb"
    pinned.write_bytes(tree.encode("ascii").ljust(1024, b"\0"))
    whole = lambda data, size: data.ljust(size, b"\0")
    for row, domain, build, want_out in (
            ("t-ended-both", 0, whole, "0x3"),
            ("t-ended-both", 1, whole, "0x1"),
            ("t-ended", 0, whole, "VS domain 0's tree is the pinned one"),
            ("t-outside", 1, whole, "VS domain 1's tree is the pinned one"),
            ("t-none", 0, whole, "tests.json has no t-none"),
            ("t-ended", 1, lambda data, size: whole(data[:-1], size),
             "does not decompile to its edited source"),
            ("t-ended", 1, lambda data, size: whole(data, size + 8),
             "does not decompile to its edited source"),
            ("t-ended", 1, refuse, "dtc refused")):
        IO_TOOLS[:] = [argparse.Namespace(
            Refused=ToolRefused, tree_source=lambda dtc, data: data.rstrip(
                b"\0").decode("ascii") if dtc == "dtc-stand-in" else "",
            run_tool=lambda command, data, build=build: build(data, int(
                command[command.index("-S") + 1])) if command[0] ==
            "dtc-stand-in" else b"")]
        out = scratch / f"{row}-{domain}.dtb"
        out.unlink(missing_ok=True)
        err = io.StringIO()
        with contextlib.redirect_stdout(io.StringIO()), \
                contextlib.redirect_stderr(err):
            status = outcome(main, [
                "dtb", "--tests", str(tests), "--remap", str(remap), "--row",
                row, "--domain", str(domain), "--pinned", str(pinned),
                "--dtc", "dtc-stand-in", "--out", str(out)])
        IO_TOOLS.clear()
        blob, err = out.read_bytes() if out.exists() else None, err.getvalue()
        if want_out.startswith("0x"):
            good = (status, blob, err) == (0, tree.replace(
                " be.changes=0x4 ", f" be.changes={want_out} ").encode(
                    "ascii").ljust(1024, b"\0"), "")
        else:
            good = (status, blob) == (1, None) and err.startswith(
                "BE_MVP_REMAP: FAIL ") and want_out in err
        if not good:
            failures.append(f"dtb {row} {domain}: {status} {err[:60]}")
    # `header`: the states in the generator's form, a page each; the
    # outside state appended, VS domain 1 read and write, the last
    # state's roots; the block after them as it was. Each refusal for its
    # reason.
    right = {"r": "(BE_MVP_GSTAGE_RIGHT_READ)", "-": "BE_MVP_C(0)",
             "rw": "(BE_MVP_GSTAGE_RIGHT_READ | BE_MVP_GSTAGE_RIGHT_WRITE)"}
    fields = ("\t{ { BE_MVP_SCENARIO_PAGE0_GPA, BE_MVP_SCENARIO_PAGE0_HPA, "
              "\\\n\t    BE_MVP_SCENARIO_PAGE0_BYTES, BE_MVP_SCENARIO_PAGE0_"
              "KIND, \\\n\t    BE_MVP_SCENARIO_PAGE0_WRITER, BE_MVP_SCENARIO_"
              "PAGE0_READER, \\\n\t    {")
    scenario = lambda states: (
        f"#define BE_MVP_SCENARIO_STATES\t\tBE_MVP_C({len(states)})\n"
        "#define BE_MVP_SCENARIO_CHANGES\t\tBE_MVP_C(3)\n#define BE_MVP_"
        "SCENARIO_STATE_PAGES_INITIALIZER { \\\n" + "".join(
            f"{fields} {right[a]}, \\\n\t      {right[b]} }} }} }}, \\\n"
            for a, b, _ in states) + "}\n#define BE_MVP_SCENARIO_STATE_"
        "ROOTS_INITIALIZER { \\\n" + "".join(
            f"\t{{ BE_MVP_C({r[0]}), BE_MVP_C({r[1]}) }}, \\\n"
            for _, _, r in states) + "}\n#define BE_MVP_SCENARIO_ROOT_HGATP_"
        "INITIALIZER { \\\n\t{ BE_MVP_C(0x8000100000102020), BE_MVP_C(0) "
        "}, \\\n}\n")
    three = [("rw", "-", "00"), ("-", "r", "11"), ("r", "r", "21")]
    base = scenario(three)
    if outcome(outside_header, base, 4) != scenario(three + [("r", "rw",
                                                               "21")]):
        failures.append("header: the outside state")
    for name, text, reason in (
            ("at the most", scenario(three + [("r", "r", "21")]),
             "the most states already, 4"),
            ("a count not its states'", base.replace(
                "STATES\t\tBE_MVP_C(3)", "STATES\t\tBE_MVP_C(2)"),
             "not its count"),
            ("a state's roots missing", base.replace(
                "\t{ BE_MVP_C(2), BE_MVP_C(1) }, \\\n", ""), "not its count"),
            ("the count twice", base + base.splitlines(True)[0],
             "not its states once"),
            ("no roots", base.replace("STATE_ROOTS", "STATE_ROOT"),
             "not its states once"),
            ("a state of another form", base.replace(
                " } } }, \\\n}", " } } } \\\n}"), "not its states once"),
            ("the roots' entries twice", base + "#define BE_MVP_X { \\\n" +
             base.split("ROOTS_INITIALIZER { \\\n")[1].split("}\n")[0] +
             "}\n", "the header's states are not once")):
        got = str(outcome(outside_header, text, 4))
        if not (got.startswith("refused: ") and reason in got):
            failures.append(f"header, {name}: {got[:60]}")
    # The command, with stand-ins for check-io.py's row_header: one that
    # writes the header and the configuration as given, and one that does
    # not find a launch register (its StopIteration).
    def copied(args):
        out = pathlib.Path(args.out)
        out.mkdir(parents=True, exist_ok=True)
        for name, path in (("mvp-scenario.h", args.scenario_header),
                           ("mvp-config.c", args.config)):
            (out / name).write_bytes(pathlib.Path(path).read_bytes())

    def lost(args):
        raise StopIteration(args.row)
    (scratch / "scenario.h").write_text(base, "utf-8")
    (scratch / "scenario-4.h").write_text(
        scenario(three + [("r", "r", "21")]), "utf-8")
    (scratch / "config.c").write_text("config\n", "utf-8")
    for n, (row, given, row_header, want_out) in enumerate((
            ("t-outside", "scenario.h", copied,
             scenario(three + [("r", "rw", "21")])),
            ("c-outside", "scenario.h", copied,
             scenario(three + [("r", "rw", "21")])),
            ("t-ended", "scenario.h", copied, base),
            ("t-outside", "scenario-4.h", copied,
             "the most states already, 4"),
            ("t-outside", "scenario.h", lost, "check-io.py's row_header"),
            ("t-none", "scenario.h", copied, "tests.json has no t-none"))):
        IO_TOOLS[:] = [argparse.Namespace(Refused=ToolRefused,
                                          row_header=row_header)]
        out = scratch / f"header-{n}"
        for name in ("mvp-scenario.h", "mvp-config.c"):
            (out / name).unlink(missing_ok=True)
        err = io.StringIO()
        with contextlib.redirect_stdout(io.StringIO()), \
                contextlib.redirect_stderr(err):
            status = outcome(main, [
                "header", "--tests", str(tests), "--remap", str(remap),
                "--row", row, "--scenario-header", str(scratch / given),
                "--config", str(scratch / "config.c"), "--kernel", "-",
                "--pinned0", "-", "--pinned1", "-", "--dtb0", "-", "--dtb1",
                "-", "--out", str(out)])
        IO_TOOLS.clear()
        written, err = [(out / name).read_text("utf-8") if (
            out / name).exists() else None for name in (
                "mvp-scenario.h", "mvp-config.c")], err.getvalue()
        if want_out.startswith("#define"):
            good = (status, written, err) == (0, [want_out, "config\n"], "")
        else:
            good = (status, written) == (1, [None, None]) and err.startswith(
                "BE_MVP_REMAP: FAIL ") and want_out in err
        if not good:
            failures.append(f"header {row} {given}: {status} {err[:60]}")
    return failures, len(want) + 36


def expect_cases(scratch, remap):
    """`expect` on an expectation in its generated form (the fixture's
    protocol, and lines by their templates) for the declaration's rows,
    with stand-ins for check-io.py's row_hashes() and gen-breach.py's
    counts. The failures, and the number of cases."""
    tests, base = REPO / "mvp/scenarios/remap/tests.json", fixture_expect()
    boot = lambda d, limit="0x3c", changes=None: (
        f"c -- be.guest={d} be.pace=0x14 be.changes={changes or hex(4 >> d)}"
        f" be.limit={limit}")
    args = lambda d, limit="0x3c", changes=None: (
        REMAP + f"args role=x page=0x84000000 pace=0x14 changes="
        f"{changes or hex(4 >> d)} limit={limit}")
    t = lambda text: {"template": text, "regex": "^" + re.escape(text) + "$"}
    checked = lambda s, d, root, pte: (f"BE_MVP:03 STATE_CHECKED state={s} "
                                       f"domain={d} hart={d + 1} root={root}"
                                       f" page=0 pte={pte}")
    states = lambda n: [t(f"BE_MVP:03 EXTENT_WRITTEN domain={d} roots=3 "
                          f"states={n}") for d in (0, 1)] + [
        t(f"BE_MVP:03 STATES_CHECKED states={n} changes=3")]
    base.update(image="remap", outcome={"pass": True}, boundary={
        "harts": dict.fromkeys("012", "confined")}, domains=[
            {"hart": d + 1, "bootargs": boot(d)} for d in (0, 1)],
                domain_lines={str(d): [KERNEL + boot(d), "MVPINIT 01 START",
                                       args(d), REMAP + "load r=1 ok",
                                       REMAP + "store r=1 ok", REMAP +
                                       "load r=<n> ok", "MVPINIT 05 RESULT"]
                              for d in (0, 1)},
                log={"run": "complete", "terminal": "before-shutdown",
                     "ranges": [{"object": "device-tree", "domain": d,
                                 "source": f"guest/g{d}.dtb",
                                 "digest": str(d) * 64} for d in (0, 1)]},
                control_lines=[t(checked(*line)) for line in (
                    (0, 0, 0, "0x460000d7"), (0, 1, 0, "0x0"),
                    (1, 0, 1, "0x0"), (1, 1, 1, "0x46000053"),
                    (2, 0, 2, "0x46000053"), (2, 1, 1, "0x46000053"))] +
                states(3) + [t("BE_MVP:07 BLOCKS budget_ticks=0x100000000")])
    del base["domain_lines"]["1"][4]
    lines, steps = base["domain_lines"], base["protocol"]["changes"]

    class ToolRefused(Exception):
        """The tools' refusals, in the stand-ins."""
    names = {"control": "breach-control.json", 0: "breach.json",
             1: "breach.json"}
    IO_TOOLS[:] = [argparse.Namespace(Refused=ToolRefused, row_hashes=(
        lambda args: {"0" * 64: "a" * 64}))]
    BREACH_TOOLS[:] = [argparse.Namespace(
        Refused=ToolRefused, expected_counts=lambda path, hook: {
            "pmp_faults": 4 if path.name == names[hook] else 9,
            "failed_calls": 0})]

    def render(name, run_class=None, edit=None, row=None, keep=False):
        doc, declared = json.loads(json.dumps(base)), read_json(tests)
        if edit:
            edit(doc)
        next(item for item in declared["rows"] if item["name"] == name
             ).update(row or {})
        for path, value in (("expect-in.json", doc),
                            ("expect-tests.json", declared)):
            (scratch / path).write_text(json.dumps(value), "utf-8")
        out = scratch / "expect-out.json"
        if not keep:
            out.unlink(missing_ok=True)
        err = io.StringIO()
        with contextlib.redirect_stdout(io.StringIO()), \
                contextlib.redirect_stderr(err):
            status = outcome(main, [
                "expect", "--tests", str(scratch / "expect-tests.json"),
                "--remap", str(remap), "--row", name, "--expect",
                str(scratch / "expect-in.json"), "--out", str(out)] + [
                    word for key in ("kernel", "pinned0", "pinned1", "dtb0",
                                     "dtb1") for word in ("--" + key, "-")] +
                (["--run-class", run_class] if run_class else []))
        return outcome(read_json, out) if status == 0 else err.getvalue()
    D, post = "BE_MVP:DETAIL ", "post-launch-failure"
    PASS = {"log": {"run": "complete", "terminal": "before-shutdown"},
            "outcome": {"pass": True}}
    fail = lambda cls, *details, after="BE_MVP:10": {
        "log": POST if after == "BE_MVP:10" else {
            "run": "pre-measurement", "terminal": "none"},
        "outcome": {"fail": cls, "after": after, "detail_lines": [
            t(D + detail) for detail in details], "prefix_domains": [
                0, 1] if after == "BE_MVP:10" else []}}
    give = lambda d, kind: {"domain": d, "hart": d + 1, "kind": kind}
    cap = {"rule": "record-hgatp", "change": 1, "step": 1}
    cases = [
        ("t-hgatp", None, None, None, {
            "image": "t-hgatp", "remap_test/row": "t-hgatp",
            "remap_test/outcomes": [fail("gstage", "domain=0 hart=1 register"
                                         "=hgatp wanted=0x90001000001020c8 "
                                         "readback=0x8000100000102020")],
            "remap_test/guest_ends": {"0": ["changes"], "1": ["changes"]},
            "control_lines/9": t("BE_MVP:07 BLOCKS budget_ticks=0x10000000"),
            "domain_lines": {"0": lines["0"][:5], "1": lines["1"][:4]},
            "log/ranges/0": dict(base["log"]["ranges"][0], digest="a" * 64),
            "log/ranges/1/digest": "1" * 64, "breach": None,
            "remap_test/capture": None,
            "protocol": base["protocol"], "boundary": base["boundary"]}),
        ("c-hgatp-take", None, None, None, {"remap_test/outcomes": [{
            "log": POST, "outcome": {
                "fail": "run-timeout", "after": "BE_MVP:10",
                "detail": "ticks", "prefix_domains": [0, 1],
                "run_budget_ticks": "0x10000000"}}],
            "remap_test/capture": [cap], "capture": None}),
        ("c-position-below", None, None, None, {
            "remap_test/outcomes": [PASS, fail(
                "ring", "domain=1 hart=2 record=9", "domain=0 hart=1 "
                "record=9")], "domains/0/bootargs": boot(0, "0x8"),
            "domain_lines/0/0": KERNEL + boot(0, "0x8"),
            "domain_lines/1/2": args(1, "0x8"), "log/ranges/1/source":
            "gen/remap/tests/c-position-below/mvp-guest-g1.dtb"}),
        ("c-position-below", post, None, None, {
            "remap_test/outcomes/0/outcome/fail": "ring",
            "remap_test/outcomes/1": PASS, "log/run": post}),
        ("t-outside", None, None, None, {
            "remap_test/outcomes": [fail(
                "gstage", "states check=2 state=3 domain=1 page=0 value=0x3"
                " wanted=0x1", after="BE_MVP:02")],
            "boundary/harts": {"0": "boot", "1": "never-started",
                               "2": "never-started"},
            "control_lines": base["control_lines"][:6] + [
                t(checked(3, 0, 2, "0x46000053")),
                t(checked(3, 1, 1, "0x46000053"))] + states(4) + [
                    t("BE_MVP:07 BLOCKS budget_ticks=0x10000000")]}),
        ("c-order", None, None, None, {
            "protocol/changes/0/steps": [give(1, "give"),
                                         give(0, "withdraw")],
            "protocol/changes/1/steps": steps[1]["steps"],
            "protocol/changes/2/steps": [give(0, "give"),
                                         give(1, "withdraw")]}),
        ("t-ended", None, None, None, {
            "protocol/guest_changes": {"0": 4, "1": 1},
            "domains/1/bootargs": boot(1, changes="0x1"),
            "domain_lines/1/2": args(1, changes="0x1"),
            "domain_lines/0": lines["0"][:5],
            "log/ranges/0/source": "guest/g0.dtb"}),
        ("h-record", None, None, None, {
            "remap_test/guest_ends": {"0": ["limit"], "1": ["changes"]},
            "remap_test/outcomes": [PASS]}),
        ("h-record", None, None, {"ends": ["budget"], "alternatives": [
            {"name": "a", "ends": ["changes"]}, {"name": "b", "faults": []}]},
         {"remap_test/guest_ends": {"0": ["changes", "limit"],
                                    "1": ["changes"]},
          "remap_test/outcomes/1": PASS,
          "remap_test/outcomes/0/outcome/fail": "run-timeout"}),
        ("h-extent-c", None, None, None, {
            "breach": {"domain": "control", "hart": 0},
            "boundary/counts": {"0": {"pmp_faults": 4}},
            "boundary/harts": base["boundary"]["harts"]}),
        ("h-extent-g1", None, None, None, {
            "breach": {"domain": 1, "hart": 2},
            "boundary/counts": {"2": {"pmp_faults": 4}}}),
        ("h-extent-g0", None, None, None, {
            "breach": {"domain": 0, "hart": 1},
            "boundary/counts": {"1": {"pmp_faults": 4}}}),
        ("h-extent-g1-off", None, None, None, {
            "breach": {"domain": 1, "hart": 2}, "boundary/counts": None,
            "boundary/harts": dict.fromkeys("012", "unconfined")}),
        ("c-leaves", None, None, None, {
            "remap_test/outcomes/0/outcome/detail_lines/1/template":
            D + "domain=0 hart=1 cause=0x17 pc=<X> tval=<X> htval="
            "0x21000000 htinst=<X> spvp=0 vsatp=<X> exits=<N>"}),
        ("t-hgatp", "complete", None, None, "no end of the run class"),
        ("c-hgatp-take", None, None, {"capture": [dict(cap, change=4)]},
         "do not have"),
        ("c-hgatp-take", None, None, {"capture": [dict(
            cap, change=2, step=2)]}, "do not have"),
        ("h-record", None, None, {"faults": [{"domain": 0, "fault": "load"}]},
         "not its child's error"),
        ("t-outside", None, lambda doc: doc["control_lines"][4].update(
            t(checked(2, 0, 2, "0x460000d7"))), None, "not its protocol's"),
        ("t-outside", None, lambda doc: doc["protocol"]["states"][2][
            "domains"][1]["pages"][0].update(leaf="0x460000d7"), None,
         "not its protocol's"),
        ("t-outside", None, lambda doc: doc["protocol"]["states"][2][
            "domains"][1].update(root=2), None, "not its protocol's"),
        ("t-hgatp", None, lambda doc: doc["domain_lines"]["0"].__setitem__(
            0, KERNEL + "c"), None, "not one command line"),
        ("t-hgatp", None, lambda doc: doc["domain_lines"]["1"].insert(
            3, args(1)), None, "and one args line"),
        ("t-hgatp", None, lambda doc: doc["domain_lines"]["1"].__setitem__(
            3, REMAP + "load r=2 ok"), None, "no r=1 line"),
        ("c-fence", None, lambda doc: doc["domain_lines"]["1"].__setitem__(
            2, args(1).replace(" limit=0x3c", "")), None, "is not once"),
        ("c-fence", None, lambda doc: [doc["domains"][1].update(
            bootargs=boot(1) + " be.limit=0x1"), doc["domain_lines"][
                "1"].__setitem__(0, KERNEL + boot(1) + " be.limit=0x1")],
         None, "is not once")]
    failures = []
    for name, run_class, edit, row, want in cases:
        got = render(name, run_class, edit, row)
        top = got["remap_test"]["outcomes"][0] if isinstance(
            got, dict) else None
        if isinstance(want, str) != isinstance(got, str) or (
                isinstance(want, str) and want not in got) or top and (
                    got["outcome"] != top["outcome"] or {
                        key: got["log"][key] for key in top["log"]} !=
                    top["log"] or (scratch / "expect-out.json").read_text(
                        "utf-8") != json.dumps(got, indent=1,
                                               sort_keys=True) + "\n"):
            failures.append(f"expect {name} {run_class}: {str(got)[:80]}")
            continue
        for path, value in (want.items() if top else ()):
            at = got
            try:
                for key in path.split("/"):
                    at = at.get(key) if isinstance(at, dict) else at[int(key)]
            except (IndexError, TypeError):
                at = "absent"
            if at != value:
                failures.append(f"expect {name} {run_class}: {path}")
    # The DETAIL's forms: the judge's <N> and <X> (end_met()), whole.
    regex = str(outcome(lambda: render("c-leaves")["remap_test"]["outcomes"][
        0]["outcome"]["detail_lines"][0]["regex"]))
    line = (D + "domain=0 hart=1 cause=0x15 pc=0x80201f2a tval=0x0 htval="
            "0x21000000 htinst=0x0 spvp=0 vsatp=0x8000000000080000 exits=17")
    if not re.fullmatch(regex, line) or any(re.fullmatch(regex, line.replace(
            old, new)) for old, new in (
                (" exits=17", " exits=017"), ("pc=0x8", "pc=0x08"),
                ("tval=0x0", "tval=0x"), ("htinst=0x0", "htinst=0xA"),
                ("pc=0x80201f2a", "pc=0x1" + "0" * 16))):
        failures.append("expect c-leaves: a DETAIL's regex")
    # A file that is there already is refused, and left as it was.
    if "FileExistsError" not in str(render("t-hgatp", keep=True)):
        failures.append("expect: an --out that is there")
    IO_TOOLS.clear()
    BREACH_TOOLS.clear()
    return failures, len(cases) + 2


def counts_cases(scratch, remap):
    """`counts` on run directories made here (every row's runs, and
    remap's own, each judge's record passing and each attempt's boot ELF
    as it now is but where a case says), with a stand-in for check-io.py's
    suite_runs() (each suite's table): the record, and each refusal with
    nothing written. The failures, and the number of cases."""
    tests, out = REPO / "mvp/scenarios/remap/tests.json", scratch / "c.txt"
    rows = outcome(load_tests, tests, remap)
    if isinstance(rows, str):  # the declaration as it stands refused
        return [f"counts: tests.json {rows}"], 0
    sha = lambda data: hashlib.sha256(data).hexdigest()
    good = b"fact end: -\nBE_MVP_REMAP: PASS found=- declared=-\n"
    own = [("gcc", "two-guests")] + [(chain, "remap-" + machine)
                                     for chain, machine in OWN_RUNS]
    runs = [("gcc", run) for name, row in rows.items()
            for run in (name, name + "-smepmp")[:len(row["machines"])]]
    base = {"own": dict.fromkeys(own, ("PASS", 1)),
            "runs": dict.fromkeys(runs, ("PASS", 1))}
    tables, whole = {}, "changes=9 failures=9"
    IO_TOOLS[:] = [argparse.Namespace(Refused=Refused,
                                      suite_runs=lambda d: tables[d.name])]
    elf, stale = sha(b"elf\n"), sha(b"x\n")
    again = ": the suite ran another image; run it again"
    cases = [
        (None, None, whole), ("expect", 2, "changes=6 failures=9"),
        ("runs", (("gcc", "t-record"), ("PASS", 2)), whole),
        ("runs", (("gcc", "t-hgatp"), ("FAIL", 1)), "gcc/t-hgatp FAIL"),
        ("runs", (("gcc", "h-record-smepmp"), None), "smepmp absent"),
        ("runs", (("gcc", "t-x"), ("PASS", 1)), "gcc/t-x is not a row's"),
        ("runs", (("clang", "t-ring"), ("PASS", 1)), "clang/t-ring is not"),
        ("own", (("clang", "remap-k3-like"), None), "k3-like absent"),
        ("own", (("clang", "remap-k3-like-smepmp"), ("PASS", 1)),
         "not one of remap's own runs"),
        ("record", ("gcc-c-hgatp-take.1", b"BE_MVP_REMAP: FAIL -\n"),
         "gcc-c-hgatp-take.1: its judge's record"),
        ("record", ("gcc-t-ended.1", good[:-1]), "gcc-t-ended.1: its"),
        ("out", None, "FileExistsError"),
        # The image as it now is (bind): rebuilt since the run (a stale
        # digest), missing, or not the run's own.
        ("elf", ("gcc/remap-tests/t-hgatp/be-mvp-boot.elf", b"x\n"),
         f"t-hgatp/be-mvp-boot.elf as it now is ({stale}){again} (make "
         f"remap-test-check)"),
        ("elf", ("clang/remap/be-mvp-boot.elf", None),
         f"remap/be-mvp-boot.elf as it now is (missing){again} (make "
         f"qemu-test)"),
        ("named", ("gcc-t-ring.1", "gcc/remap/be-mvp-boot.elf"),
         f"gcc-t-ring.1 ran gcc/remap/be-mvp-boot.elf {elf}, not "
         f"gcc/remap-tests/t-ring/be-mvp-boot.elf as it now is ({elf})")]
    failures = []
    for n, (where, edit, want) in enumerate(cases):
        tables.update({name: dict(table) for name, table in base.items()})
        doc, at = fixture_expect(), scratch / f"counts-{n}"
        if where == "expect":
            doc["protocol"]["changes"] = doc["protocol"]["changes"][:edit]
        elif where in tables:
            tables[where].pop(edit[0]) if edit[1] is None else tables[
                where].update([edit])
        # Each suite as tests/run-qemu.sh leaves it in BUILD/qemu (here
        # AT/qemu): each attempt's judge's record, and attempts.tsv, whose
        # rows name each attempt's boot ELF under AT with its SHA-256.
        for name, table in tables.items():
            suite, ran = at / "qemu" / name, ["toolchain\trun\tattempt\t"
                                              "elf\telf_sha256"]
            suite.mkdir(parents=True, exist_ok=True)
            for (chain, run), (_, attempts) in table.items():
                stem, image = f"{chain}-{run}.{attempts}", run_image(chain,
                                                                      run)
                (suite / f"{stem}.remap.txt").write_bytes(
                    edit[1] if where == "record" and edit[0] == stem else good)
                (at / image).parent.mkdir(parents=True, exist_ok=True)
                (at / image).write_bytes(b"elf\n")
                ran.append(f"{chain}\t{run}\t{attempts}\t" + (
                    edit[1] if where == "named" and edit[0] == stem else
                    image) + f"\t{elf}")
            (suite / "attempts.tsv").write_text("\n".join(ran) + "\n",
                                                encoding="utf-8")
        if where == "elf":
            (at / edit[0]).write_bytes(edit[1]) if edit[1] else (
                at / edit[0]).unlink()
        (at / "expect.json").write_text(json.dumps(doc), encoding="utf-8")
        out.unlink(missing_ok=True)
        if where == "out":
            out.write_text("x", encoding="utf-8")
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            status = outcome(main, [
                "counts", "--tests", str(tests), "--remap", str(remap),
                "--expect", str(at / "expect.json"), "--runs", str(
                    at / "qemu" / "runs"), "--own", str(at / "qemu" / "own"),
                "--out", str(out)])
        text = out.read_text(encoding="utf-8") if out.exists() else ""
        lines = text.splitlines() or [""]
        if want.startswith("changes="):
            bad = status != 0 or lines[-1] != "BE_MVP_REMAP_COUNTS: " + want
        else:
            bad = status != 1 or want not in err.getvalue() or text != (
                "x" if where == "out" else "")
        # The record: its head, each run with its attempt and its judge's
        # record's digest, each F test with its pair's controls.
        head = [f"schema={COUNTS_SCHEMA}"] + [
            f"{key}_sha256={sha(path.read_bytes())}" for key, path in (
                ("tests", tests), ("cases", CASES),
                ("expect", at / "expect.json"))]
        named = {f"changes {len(doc['protocol']['changes'])} clang-remap-"
                 f"k3-like.1 {sha(good)}", f"paired request t-index-count "
                 f"gcc-c-index-count.1 {sha(good)}", f"failure record "
                 f"t-record gcc-t-record."
                 f"{tables['runs'][('gcc', 't-record')][1]} {sha(good)}"}
        if bad or status == 0 and (lines[:4] != head or len(lines) != 28 or
                                   not named <= set(lines)):
            failures.append(f"counts {want}: {status} {err.getvalue()[:80]}")
    rows["t-ended"] = dict(rows["t-ended"], fails=None)
    # With no BIND, the runs of the stale image's case are counted.
    rebuilt = next(n for n, case in enumerate(cases) if case[0] == "elf")
    for at, bind in ((0, True), (rebuilt, False)):
        here = scratch / f"counts-{at}" / "qemu"
        wrong = counts_record(rows, read_json(CASES)["cases"], here / "runs",
                              here / "own", 3, bind)[1]
        if wrong != ["t-ended: an F test whose step does not fail"]:
            failures.append(f"counts: an F test whose step does not fail "
                            f"(bind {bind}): {wrong}")
    IO_TOOLS.clear()
    return failures, len(cases) + 2


def self_test(scratch, removals=True):
    """Each rule finds in its cases and in no other, each case's line
    exactly as it must be; each rule removed in a copy of this judge makes
    the copy's self-test fail, and an unchanged copy passes."""
    scratch.mkdir(parents=True, exist_ok=True)
    layout = REPO / "mvp/src/mvp-layout.h"
    remap = REPO / "mvp/src/mvp-remap.h"
    expect = fixture_expect()
    facts = Facts(expect, defines(layout), defines(remap))
    (scratch / "expect.json").write_text(json.dumps(expect), encoding="utf-8")
    failures = []
    bare = json.loads(json.dumps(expect))
    del bare["protocol"]["guest_changes"]
    try:
        Facts(bare, facts.layout, facts.remap)
        failures.append("an expectation without guest_changes: judged")
    except Refused:
        pass
    failures += [f"the words' document: {text}" for text in words_check(
        facts)]
    # A VS domain that no step changes: its eight words expected 0.
    lone = json.loads(json.dumps(expect))
    for change in lone["protocol"]["changes"]:
        change["steps"] = [s for s in change["steps"] if s["domain"] == 0]
    if [value for name, value in expected_words(Facts(
            lone, facts.layout, facts.remap), {}).items()
            if name.startswith("g1-")] != [0] * 8:
        failures.append("a VS domain that no step changes: its words")
    with contextlib.redirect_stderr(io.StringIO()):
        try:
            main(["--self-test"])
            failures.append("--self-test without --scratch: run")
        except SystemExit as stop:
            if stop.code != 2:
                failures.append(f"--self-test without --scratch: {stop}")
    cases = self_cases(facts)
    for number, (name, row, edit_console, edit_record, rules, verdict) in \
            enumerate(cases):
        record = fixture_record(facts)
        edited = edit_record(record)
        paths = {key: scratch / f"{number}.{key}" for key in
                 ("record", "console", "out")}
        try:
            console = edit_console(fixture_console())
        except ValueError as error:
            failures.append(f"{name}: {error}")
            continue
        paths["record"].write_text(edited if isinstance(edited, str)
                                   else json.dumps(record), encoding="utf-8")
        paths["console"].write_text(console, encoding="utf-8")
        status = run_judge(argparse.Namespace(
            expect=str(scratch / "expect.json"), layout=str(layout),
            remap=str(remap), tests=None, row=None,
            oracle=str(paths["record"]), console=str(paths["console"]),
            out=str(paths["out"])), json.loads(json.dumps(row)))
        out = paths["out"].read_text(encoding="utf-8").splitlines()
        word, _, alt = verdict.partition(" ")
        held = dict(row, **next(item for item in row["alternatives"]
                                if item["name"] == alt)) if alt else row
        if isinstance(rules, str):
            good = out[-1].startswith("BE_MVP_REMAP: " + (
                "UNMET " if word == "UNMET" else "FAIL ") + "Refused: " * (
                word == "Refused") + rules)
        else:
            good = out[-1] == (
                f"BE_MVP_REMAP: {word} found={','.join(rules) or '-'} "
                f"declared={','.join(sorted(held.get('findings', []))) or '-'}"
            ) and (not alt or f"fact alternative={alt}" in out)
        if " alternatives held=" in out[-1]:
            # No one alternative holds: each one's findings by its name,
            # each rule that its own line of facts names.
            told = {(m[1], rule) for m in map(re.compile(
                r"fact alternative ([a-z0-9-]+): .* found=(\S+) ").match,
                out) if m for rule in m[2].split(",") if rule != "-"}
            good &= told == {(m[2], m[1]) for m in map(re.compile(
                r"finding (\w+): ([a-z0-9-]+): ").match, out) if m}
        # A judged run's record has its end as the console shows it, once.
        good &= word in ("Refused", "Error") or out.count(
            "fact end: " + console_end(console)[1]) == 1
        if not good or status != (0 if word == "PASS" else 1):
            failures.append(f"{name}: {out[-1]} (exit {status})")
    captured, judged_alone = capture_cases(facts, scratch, layout, remap)
    failures += captured
    shown = {DOWN: fixture_console(), "BE_MVP:FAIL x; BE_MVP:DETAIL y":
             "BE_MVP:FAIL x\nBE_MVP:DETAIL y\n", "BE_MVP:FAIL x; no "
             "BE_MVP:DETAIL line": "BE_MVP:DETAIL y\nBE_MVP:FAIL x\n",
             "no BE_MVP:FAIL line and no BE_MVP:14 SHUTDOWN line": ""}
    failures += [f"the console's end: {want}" for want, console in
                 shown.items() if console_end(console)[1] != want]
    named, count = named_cases(facts, scratch, {
        "expect": str(scratch / "expect.json"), "layout": str(layout),
        "remap": str(remap)})
    failures += named
    reader = reader_cases()
    for row, key, value, want in reader:
        doc = read_json(REPO / "mvp/scenarios/remap/tests.json")
        at = {None: doc, **{item["name"]: item for item in doc["rows"]}}[row]
        at.pop(key) if value is ... else at.update({key: value})
        (scratch / "tests.json").write_text(json.dumps(doc), encoding="utf-8")
        try:
            got = load_tests(scratch / "tests.json", remap) and None
        except Refused as error:
            got = str(error)
        except Exception as error:  # a reader that raises: a finding
            failures.append(f"tests.json, {row}'s {key}: {error!r}")
            continue
        if got != want and not (want and got and want in got):
            failures.append(f"tests.json, {row}'s {key}: {got}")
    listed, page = read_json(CASES), DESIGN.read_text(encoding="utf-8")
    listing, variants = list_cases(), design_variants(page)
    for name, edit, want in listing:
        doc = json.loads(json.dumps(listed))
        new = edit(doc)
        doc = doc if new is None else new
        (scratch / "cases.json").write_text(json.dumps(doc), encoding="utf-8")
        try:
            got = read_cases(scratch / "cases.json") and None
        except Refused as error:
            got = str(error)
        except Exception as error:  # a reader that raises: a finding
            failures.append(f"the list's reader, {name}: {error!r}")
            continue
        if got != want and not (want and got and want in got):
            failures.append(f"the list's reader, {name}: {got}")
    failures += [f"the list against 5.3: {text}" for text in design_check()]
    for name, edit, edit_page, want in variants:
        doc = json.loads(json.dumps(listed))
        edit(doc)
        (scratch / "cases.json").write_text(json.dumps(doc), encoding="utf-8")
        (scratch / "design.md").write_text(edit_page(page), encoding="utf-8")
        try:
            got = design_check(scratch / "cases.json", scratch / "design.md")
        except Refused as error:
            got = [str(error)]
        except Exception as error:  # a check that raises: a finding
            failures.append(f"the list against 5.3, {name}: {error!r}")
            continue
        if (want is None) != (not got) or want and not any(
                text.startswith(want) or want in text for text in got):
            failures.append(f"the list against 5.3, {name}: {got}")
    built, build = build_cases(scratch, remap)
    failures += built
    rendered, expected = expect_cases(scratch, remap)
    failures += rendered
    counted, tallied = counts_cases(scratch, remap)
    failures += counted
    extent = facts.extent(facts.extents[1])
    pins = {"extent-0": hashlib.sha256(facts.extent(
        facts.extents[0])).hexdigest(), "extent-1": hashlib.sha256(
        extent).hexdigest()}
    for name, digest in pins.items():
        if digest != PINNED.get(name):
            failures.append(f"{name}'s encoding: {digest}")
    if removals and not failures:
        failures += removed(scratch)
    for failure in failures:
        print(f"BE_MVP_REMAP_SELF_TEST: FAIL {failure}")
    if failures:
        return 1
    copies = f" removals={len(RULES) + len(LIST_RULES)}" if removals else ""
    print(f"BE_MVP_REMAP_SELF_TEST: PASS cases={len(cases)}"
          f" reader={len(reader)} named={count}"
          f" list={len(listing) + len(variants)} build={build}"
          f" expect={expected} counts={tallied} capture={judged_alone}"
          f"{copies}")
    return 0


def capture_cases(facts, scratch, layout, remap):
    """remap's own run judged on its console alone (--capture-only): the
    rules of the guests' and hart 0's lines found as with the oracle's
    record, ORACLE_RULES named as not judged, each guest's every step done
    by hart 0's RECORD lines; every verdict's line, and that of a run not
    judged, ending witness=capture; the options held. The failures, and
    the cases' count."""
    taken = []
    for step in facts.steps:
        d = step["domain"]
        taken.append(f"BE_MVP:21 RECORD change={step['change']} step="
                     f"{step['step']} domain={d} hart={facts.hart[d]} "
                     f"state={step['to']} number={step['number']} hgatp="
                     f"0x{facts.hgatp(step['to'], d):x} position=0x40 "
                     f"waited=1 ticks=0x10")
    plain = fixture_console()
    # The reader ended at its limit, its last regime not reached: with
    # every step done, w1 holds its loads whole.
    short = plain.replace(f"BE_MVP_G1: {REMAP}load r=600 refused seen=0 "
                          f"t_ms=13500\n", "").replace(
        f"BE_MVP_G1: {REMAP}end how=changes r=610 changes=2",
        f"BE_MVP_G1: {REMAP}end how=limit r=610 changes=1")
    cases = (
        ("passed", plain, "PASS found=- declared=-"),
        ("passed, its RECORD lines", "\n".join(taken) + "\n" + plain,
         "PASS found=- declared=-"),
        ("a value line", plain.replace(
            f"BE_MVP_G1: {REMAP}load r=600 ", f"BE_MVP_G1: {REMAP}value "
            f"k=1 r=400 since=300 now=700 was=699 t_ms=7000\nBE_MVP_G1: "
            f"{REMAP}load r=600 "), "FAIL found=w2 declared=-"),
        ("the reader's first value not the refused store's", plain.replace(
            "load r=300 ok value=699", "load r=300 ok value=698"),
         "FAIL found=w3 declared=-"),
        ("a reader at its limit, every step done",
         "\n".join(taken) + "\n" + short,
         "FAIL ends=changes not met found=account,w1 declared=-"),
        ("a reader at its limit, not every step taken", short,
         "FAIL ends=changes not met found=account declared=-"))
    failures = []
    for name, console, last in cases:
        (scratch / "capture.console").write_text(console, encoding="utf-8")
        status = run_judge(argparse.Namespace(
            expect=str(scratch / "expect.json"), layout=str(layout),
            remap=str(remap), tests=None, row=None, oracle=None,
            capture_only=True, console=str(scratch / "capture.console"),
            out=str(scratch / "capture.out")))
        out = (scratch / "capture.out").read_text(
            encoding="utf-8").splitlines()
        if out[-1] != f"BE_MVP_REMAP: {last} witness=capture" or status != (
                last[0] == "F") or "fact not judged: the rest of w3 (the "\
                "page's last contents), w4, reach, extents, words (the "\
                "oracle's reads)" not in out:
            failures.append(f"on a capture alone, {name}: {out[-1]} "
                            f"(exit {status})")
    # Since the review of 2027-01-01: an input that cannot be read (the
    # console, the expectation, a header), and an expectation of a test
    # row, remap_test, on the capture alone: no record, no verdict, its
    # reason on stderr, exit 2.
    (scratch / "capture.console").write_text(plain, encoding="utf-8")
    marked = read_json(scratch / "expect.json")
    marked["remap_test"] = {"row": "c-order"}
    (scratch / "expect-row.json").write_text(json.dumps(marked),
                                             encoding="utf-8")
    (scratch / "expect-cut.json").write_text((scratch / "expect.json").
                                             read_text(encoding="utf-8")[
                                                 :-40], encoding="utf-8")
    unread = (
        ("no console", {"console": str(scratch / "no-such.console")},
         "FileNotFoundError: "),
        ("no expectation", {"expect": str(scratch / "no-such.json")},
         "FileNotFoundError: "),
        ("an expectation cut short", {
            "expect": str(scratch / "expect-cut.json")},
         "JSONDecodeError: "),
        ("no layout header", {"layout": str(scratch / "no-such.h")},
         "FileNotFoundError: "),
        ("no protocol header", {"remap": str(scratch / "no-such.h")},
         "FileNotFoundError: "),
        ("a test row's expectation", {
            "expect": str(scratch / "expect-row.json")},
         "Refused: an expectation of a test row (remap_test)"))
    for name, changed, reason in unread:
        (scratch / "capture.out").unlink(missing_ok=True)
        with contextlib.redirect_stderr(io.StringIO()) as err:
            status = run_judge(argparse.Namespace(**dict(dict(
                expect=str(scratch / "expect.json"), layout=str(layout),
                remap=str(remap), tests=None, row=None, oracle=None,
                capture_only=True, console=str(scratch / "capture.console"),
                out=str(scratch / "capture.out")), **changed)))
        if status != 2 or (scratch / "capture.out").exists() or not err.\
                getvalue().startswith("BE_MVP_REMAP_JUDGE: not judged, an "
                                      "input not read: " + reason):
            failures.append(f"on a capture alone, {name}: exit {status}, "
                            f"{err.getvalue()!r}")
    base = ["judge", "--expect", str(scratch / "expect.json"), "--console",
            str(scratch / "capture.console"), "--out",
            str(scratch / "capture-main.out")]
    options = (
        ("the tree's headers", base + ["--capture-only"], 0),
        ("with --oracle", base + ["--capture-only", "--oracle",
                                  str(scratch / "capture.out")], 2),
        ("with a row", base + ["--capture-only", "--tests",
                               str(CASES), "--row", "c-order"], 2),
        ("neither --oracle nor --capture-only", base, 2))
    for name, argv, want in options:
        (scratch / "capture.console").write_text(plain, encoding="utf-8")
        with contextlib.redirect_stderr(io.StringIO()):
            try:
                status = main(argv)
            except SystemExit as stop:
                status = stop.code
        if status != want:
            failures.append(f"judge --capture-only, {name}: exit {status}")
    return failures, len(cases) + len(unread) + len(options)


def removed(scratch):
    """Each rule removed in a copy: the copy's self-test fails; an
    unchanged copy's passes. A finding's rule is removed by emptying its
    findings; the list's two (the rows held to it, it held to 5.3) by
    returning at once."""
    import subprocess
    source = pathlib.Path(__file__).read_text(encoding="utf-8")
    anchor = "    found = sorted(rule for rule, items in findings.items() if items)\n"
    require(source.count(anchor) == 1, "the removals' anchor")
    require(all(source.count(head) == 1 for _, head in LIST_RULES),
            "the list's rules' heads")
    failures = []
    for rule, head in ((None, None),) + tuple((rule, None) for rule in
                                              RULES) + LIST_RULES:
        if head:
            text = source.replace(head, head + "    return []\n")
        elif rule:
            text = source.replace(anchor, f"    findings[{rule!r}] = []\n"
                                  + anchor)
        else:
            text = source
        where = scratch / f"copy-{rule or 'unchanged'}"
        for name in ("mvp/src/mvp-layout.h", "mvp/src/mvp-remap.h",
                     "mvp/scenarios/remap/tests.json",
                     "mvp/tests/remap-cases.json",
                     "planning/mvp-m16-design.md"):
            (where / name).parent.mkdir(parents=True, exist_ok=True)
            (where / name).write_bytes((REPO / name).read_bytes())
        copy = where / "mvp/tests/check-remap.py"
        copy.write_text(text, encoding="utf-8")
        result = subprocess.run(
            [sys.executable, "-I", "-B", str(copy), "--self-test",
             "--scratch", str(where / "run"), "--no-removals"],
            capture_output=True, text=True, timeout=120, check=False)
        if (result.returncode == 0) != (rule is None):
            failures.append(f"a copy {'unchanged' if rule is None else 'without ' + rule}: "
                            f"exit {result.returncode}")
    return failures


# The encoder's own output for remap's two extents, pinned once each word
# was checked by hand against src/mvp-remap.h's layout of an extent and
# the design's 4.2 to 4.4: never a digest taken from a run.
PINNED = {
    "extent-0":
    "423453f9ffd8221b16d588901c8c81a3694f55211797708c4273cb67fe82543a",
    "extent-1":
    "966143ca531d97ed43807b26c4f8ed632a713be75fe659cb674ac5574eca542d"}


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
