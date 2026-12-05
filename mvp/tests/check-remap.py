#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jmorris@namei.org>
"""remap's judge (planning/mvp-m16-design.md, 5.2 and 5.3; M16-3d).
  check-remap.py words INPUTS --out WORDS
  check-remap.py judge INPUTS [--row ROW.json] --oracle RECORD
      --console LOG --out RECORD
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
`judge` writes one line for each finding of its rules, then its facts,
then `BE_MVP_REMAP: PASS ...`, `UNMET ...`, or `FAIL ...`:
  account  each guest's REMAP lines by its grammar, its order, and the
           invariants of its account; a fault or an error line unless the
           row declares it (`faults`), and a declared one not seen; an
           unmet guest's end at its limit is no finding (4.10);
  w1       each kind of access's results, in order, the declared states'
           (5.2's W1, and stronger: each regime that a state gives); an
           account that ends by its changes, the protocol's cut where its
           own count is reached; one still running where every step was
           done, the whole;
  w2       no change of P's value seen by a guest (5.2's W2: no state of
           remap lets one VS domain write P while another holds it);
  w3       VS domain 1's first value, and P's frame at the end, VS domain
           0's last stores (5.2's W3);
  w4       each VS-domain hart's hgatp the last state's (5.2's W4);
  reach    each guest's successful accesses within the union, each
           VS-domain hart's hgatp a declared state's root (unless the
           row ends before the barrier: row 14's), hart 0's zero;
  extents  each extent whole, this judge's encoding of it (likewise);
  words    each VS-domain hart's request, record, and private words,
           each a value or a form (nonzero-aligned, nonzero-unaligned);
  given    for a row whose step fails: nothing that the failed change, or
           a later one, would give (4.18), a root where it is not the one
           that the row declares for the hart at the end.
The verdict is PASS when the rules that find are exactly the row's
`findings`; UNMET when a guest's first round already shows a later
state's results and no rule finds that the row does not declare (4.10:
the attempt is not judged, and is made again); FAIL otherwise. A
row's `alternatives` are named wholes (ends, fails, oracle, findings,
faults): the run is judged under each whose ends its end meets, and
passes when exactly one holds (an unmet attempt's with its findings
among its declared ones). A run that cannot be judged has the one
line `BE_MVP_REMAP: FAIL <why>`.
Trust: a test harness reader. It reads only the files that it is given,
and writes only --out (the self-test: its scratch directory).
Scope: QEMU, remap's runs.
"""
import argparse
import hashlib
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
SIGNED = r"(-?(?:0|[1-9][0-9]*))"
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
# An alternative replaces these keys of its row (decision 6).
ALTERNATIVE = {"name", "ends", "fails", "oracle", "findings", "faults"}
ENDS = ("changes", "shutdown", "budget")
# scenarios/remap/tests.json (DESIGN-3D §5): a row's kind, by its name's
# start (a boundary-off copy's name ends -off); its keys (B5 adds
# `capture`); the guests' arguments, within INTERFACES 5's ranges.
TESTS_SCHEMA = "be-mvp-remap-tests-v1"
KINDS = {"test": "t-", "control": "c-", "hostile": "h-", "off": "h-"}
ROW_KEYS = ALTERNATIVE | {"kind", "cases", "switches", "guests", "header",
                          "hook", "machines", "alternatives"}
ARGS = {"pace": (0, 0x3e8), "changes": (1, 0x20), "limit": (1, 0x258)}
MACHINES = (["k3-like"], ["k3-like", "k3-like-smepmp"])
WORD = re.compile(r"g[01]-(request-(state|number)|record-(state|hgatp|"
                  r"position|number)|private-(state|served))")


class Refused(Exception):
    """A run that cannot be judged."""


def require(condition, message):
    if not condition:
        raise Refused(message)


# The strict reader is check-io.py's, kept here: importing that file would
# run io-service's judge, and its import of the oracle, for these lines.
def strict_pairs(pairs):
    out = {}
    for key, value in pairs:
        require(key not in out, f"a key twice: {key}")
        out[key] = value
    return out


def read_json(path):
    def bad(text):
        raise Refused(f"a non-finite number: {text}")
    return json.loads(pathlib.Path(path).read_text(encoding="utf-8"),
                      object_pairs_hook=strict_pairs, parse_constant=bad)


def defines(path):
    return {name: int(value, 0) for name, value in DEFINE.findall(
        pathlib.Path(path).read_text(encoding="utf-8"))}


def hexint(text):
    require(isinstance(text, str) and re.fullmatch(r"0x[0-9a-f]+", text),
            f"not a hex value: {text!r}")
    return int(text, 16)


class Facts:
    """What a run of this expectation must show (appendix C's protocol,
    the layout's places, the protocol header's offsets)."""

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
        (INTERFACES 3), every other byte zero."""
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


def account(lines, writer, declared=(), first=None):
    """The guest's REMAP lines parsed, and the findings of its grammar,
    its order, and its invariants (appendix A, 4.1 to 4.3). A fault or an
    error line is a finding unless the row declares it: DECLARED holds
    ("fault", kind) and ("error", step), each for one line, and each that
    no line meets is a finding too. FIRST, the state at boot's result of
    each kind: a kind whose r=1 line differs is unmet (4.10), and so is
    the guest; its end at its limit with the init's `error step=child
    error=1` is then no finding."""
    found = []
    acc = {"load": [], "store": [], "values": [], "end": None,
           "faults": [], "errors": [], "args": None, "map": None}
    last_r = 0
    for line in lines:
        if not line.startswith(REMAP):
            continue
        body = line[len(REMAP):]
        name = next((n for n, rule in GRAMMAR.items()
                     if rule.fullmatch(body)), None)
        if name is None:
            found.append(f"a line of no form: {body}")
            continue
        fields = dict(re.findall(r"(\w+)=(\S+)", body))
        if "r" in fields:
            r = int(fields["r"])
            if r < last_r:
                found.append(f"r goes down at: {body}")
            last_r = max(last_r, r)
        if name in ("args", "map"):
            if acc[name] is not None or acc["load"]:
                found.append(f"{name} out of order")
            acc[name] = fields
        elif name.startswith(("load", "store")):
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
        if [row["r"] for row in rows].count(1) > 1:
            found.append(f"{kind}: two lines at r=1")
        for before, after in zip(rows, rows[1:]):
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
        if limit and (fields["step"], fields["error"]) == ("child", "1"):
            limit = False
            continue
        exempt(("error", fields["step"]), f"error step={fields['step']}")
    found += [f"a declared {kind} line ({what}) not seen"
              for kind, what in expected]
    return acc, found


def oracle_reads(record):
    """{name: value} of the record's words and CSRs, {name: range}."""
    require(record.get("schema") == "be-mvp-qemu-oracle-v1",
            "not an oracle record")
    values = {item["name"]: hexint(item["value"])
              for item in record.get("words", []) + record.get("csrs", [])}
    ranges = {item["name"]: item for item in record.get("ranges", [])}
    return values, ranges


def end_form(end):
    """An end of DESIGN-3D §5's forms."""
    return end in ENDS or isinstance(end, dict) and set(end) == {
        "hart", "class", "detail"} and isinstance(end["hart"], int) and all(
            isinstance(end[key], str) for key in ("class", "detail"))


def boot_end(end):
    """A boot failure's end before the barrier (row 14's)."""
    return isinstance(end, dict) and end["detail"].startswith("states ")


def fault_form(entry, domains):
    """A `faults` entry: a VS domain's fault of a kind, or its error."""
    return isinstance(entry, dict) and len(entry) == 2 and entry.get(
        "domain") in domains and (entry.get("fault") in ("load", "store") or
                                  entry.get("error") in STEPS)


def judge(facts, row, record, console):
    """{rule: [findings]}, [facts], the rules that find and that the row
    declares, the unmet guests, and whether the run ended as one of the
    row's `ends`, of one run."""
    values, ranges = oracle_reads(record)
    oracle = row.get("oracle", {})
    findings = {rule: [] for rule in RULES}
    notes = []
    accounts = {}
    admitted = row.get("ends") or []
    require(isinstance(admitted, list) and all(map(end_form, admitted)),
            "ends of no form")
    # No extent written, no VS-domain hart started.
    boot = any(map(boot_end, admitted))
    for entry in row.get("faults", []):
        require(fault_form(entry, facts.domains),
                f"a faults entry of no form: {entry}")
    # Every step done: each VS-domain hart's record its last step's.
    done = not row.get("fails") and all(
        values.get(f"g{d}-record-number") == max(
            (step["number"] for step in facts.steps if step["domain"] == d),
            default=0) for d in facts.domains)
    for d in facts.domains:
        kinds = ("load", "store") if d == facts.writer else ("load",)
        declared = [(kind, entry[kind]) for entry in row.get("faults", [])
                    for kind in ("fault", "error")
                    if kind in entry and entry["domain"] == d]
        acc, found = account(guest_lines(console, d), d == facts.writer,
                             declared, {kind: facts.sequence(d, kind)[0]
                                        for kind in kinds})
        accounts[d] = acc
        findings["account"] += [f"g{d}: {text}" for text in found]
        # 4.10: an unmet kind is judged from its second regime on.
        skip = {kind: int(kind in acc["unmet"]) for kind in kinds}
        complete = acc["end"] is not None and acc["end"]["how"] == "changes"
        upto = None
        if complete and acc["args"] is not None:
            # Decision 4: the protocol cut where the guest's own count is.
            told = int(acc["args"]["changes"], 16)
            upto = next((c for c in range(len(facts.changes) + 1) if sum(
                max(len(facts.sequence(d, kind, c)) - skip[kind] - 1, 0)
                for kind in kinds) >= told), None)
        # Decision 5: one still running where every step was done, whole.
        whole = complete or (acc["end"] is None and not acc["unmet"] and done)
        for kind in kinds:
            seen = [line["ok"] for line in acc[kind]]
            want = facts.sequence(d, kind, upto)[skip[kind]:]
            if (whole and seen != want) or seen != want[:len(seen)]:
                findings["w1"].append(f"g{d} {kind}: {seen}, not {want}")
        seen_any = [line for line in acc["load"] + acc["store"]
                    if line["fields"].get("seen", "0") != "0"]
        if acc["values"] or seen_any or (
                acc["end"] and acc["end"]["seen"] != "0"):
            findings["w2"].append(f"g{d}: {len(acc['values'])} value "
                                  f"lines")
    unmet = [f"unmet g{d}" for d, acc in accounts.items() if acc["unmet"]]
    notes += unmet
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
    require(frame is not None, "the record has no read of P's frame")
    if writer["end"] is not None and writer["end"]["stored"] != "none":
        word = dict((index, hexint(value)) for index, value in
                    frame["nonzero"]).get(0, 0)
        if word != int(writer["end"]["stored"]):
            findings["w3"].append(f"P's frame holds {word}, not "
                                  f"{writer['end']['stored']}")
    ends = {}
    for d in facts.domains:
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
    require(hart0 is not None, "the record has no hgatp of hart 0")
    if hart0 != 0:
        findings["reach"].append("hart 0's hgatp is not zero")
    seeds = {(int(d), hexint(offset)): hexint(value) for d, offset, value in
             oracle.get("seeds", [])}
    for extent in [] if boot else facts.extents:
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
    expected = expected_words(facts, oracle)
    for name, want in expected.items():
        got = values.get(name)
        if want in FORMS:
            if not FORMS[want](got or 0):
                findings["words"].append(f"{name}: 0x{got or 0:x}")
        elif got != want:
            findings["words"].append(f"{name}: 0x{got or 0:x}, not "
                                     f"0x{want:x}")
    for d in facts.domains:
        hart = facts.hart[d]
        value = values.get(f"hgatp-{hart}")
        state = next((s for s in range(len(facts.states))
                      if facts.hgatp(s, d) == value), None)
        notes.append(f"hart {hart}: request number "
                     f"{values.get(f'g{d}-request-number', 0)}, hgatp "
                     f"{'of state ' + str(state) if state is not None else 'of no declared state'}")
    failure = [line for line in console.splitlines()
               if line.startswith(("BE_MVP:FAIL", "BE_MVP:DETAIL"))]
    notes += [f"end: {line}" for line in failure[:2]]
    fails = row.get("fails")
    if fails:
        findings["given"] = given(facts, fails, accounts, values, ends)
    found = sorted(rule for rule, items in findings.items() if items)
    declared = sorted(row.get("findings", []))
    return findings, notes, found, declared, unmet, end_met(
        admitted, console, accounts)


def end_met(ends, console, accounts):
    """Whether the run ended as one of ENDS (DESIGN-3D §5's forms): the
    first BE_MVP:FAIL line's class with the first DETAIL after it (in a
    template, `<N>` a decimal and `<X>` a hex value); `budget`, the class
    run-timeout; `shutdown`, BE_MVP:14 SHUTDOWN and no FAIL; `changes`,
    that with each guest by its changes, or unmet. No ENDS: any end. The
    hart that reports is the capture checker's (its DETAIL's form)."""
    lines = console.splitlines()
    fail = next((at for at, line in enumerate(lines)
                 if line.startswith("BE_MVP:FAIL ")), len(lines))
    detail = next((line[len("BE_MVP:DETAIL "):] for line in lines[fail:]
                   if line.startswith("BE_MVP:DETAIL ")), None)
    down = fail == len(lines) and any(
        line.startswith("BE_MVP:14 SHUTDOWN") for line in lines)
    run = {"budget": lines[fail:fail + 1] == ["BE_MVP:FAIL run-timeout"],
           "shutdown": down, "changes": down and all(
               acc["end"] is not None and (acc["end"]["how"] == "changes" or
                                           acc["unmet"])
               for acc in accounts.values())}
    return not ends or any(run[end] if isinstance(end, str) else (
        lines[fail:fail + 1] == ["BE_MVP:FAIL " + end["class"]] and
        detail is not None and re.fullmatch(re.escape(end["detail"]).replace(
            "<N>", DEC).replace("<X>", HEX), detail) is not None)
        for end in ends)


def alternatives(row):
    """[(name, row)]: the row itself (no name), or each of its
    alternatives in its place, each a consistent whole (decision 6), its
    name of a row name's form."""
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


def form(row, switches, states):
    """ROW's keys (a row or an alternative) not of their form."""
    once = lambda v: type(v) is list and len(set(v)) == len(v)
    # An end's hart: the one that its DETAIL names, or 0 (hart 0's own).
    hart = lambda end: str(end["hart"]) == (re.findall(
        r"(?:^| )hart=(\S+)", end["detail"]) or ["0"])[0]
    checks = {
        "cases": lambda v: once(v) and v and all(type(c) is str for c in v),
        "switches": lambda v: once(v) and set(v) <= switches,
        "guests": lambda v: set(v) <= {"0", "1"} and all(
            re.fullmatch(HEX, x) and ARGS[k][0] <= int(x, 16) <= ARGS[k][1]
            for args in v.values() for k, x in args.items()),
        "header": lambda v: v in (None, "outside"),
        "hook": lambda v: v in (None, "control", 0, 1),
        "machines": lambda v: v in MACHINES,
        "fails": lambda v: v is None or set(v) == {"change", "step"} and all(
            x > 0 for x in v.values()),
        "ends": lambda v: type(v) is list and v and all(
            end_form(end) and (end in ENDS or hart(end)) for end in v),
        "findings": lambda v: once(v) and set(v) <= set(RULES),
        "oracle": lambda v: set(v) <= {"hgatp", "words", "seeds"} and all(
            h in ("1", "2") and (s == "zero" or 0 <= s < states)
            for h, s in v.get("hgatp", {}).items()) and all(
            WORD.fullmatch(n) and (x in FORMS or re.fullmatch(HEX, x))
            for n, x in v.get("words", {}).items()) and all(
            d in (0, 1) and re.fullmatch(HEX, o) and int(o, 16) % 8 == 0 and
            re.fullmatch(HEX, x) for d, o, x in v.get("seeds", [])),
        "faults": lambda v: type(v) is list and all(
            fault_form(e, (0, 1)) for e in v)}

    def good(key, value):
        try:
            return key not in checks or checks[key](value)
        except (AttributeError, KeyError, TypeError, ValueError):
            return False
    return [key for key, value in row.items() if not good(key, value)]


def load_tests(path, remap):
    """tests.json's rows ({name: row}), each key of its form."""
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
    states = defines(remap)["REMAP_STATES_MAX"]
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
            "alternatives") or []) for key in form(alt, switches, states)]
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
    return rows


def expected_words(facts, oracle):
    """Each VS-domain hart's words at the end of a run with every change
    done, or as the row declares them."""
    out = {}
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
        require(name in out or re.fullmatch(r"g[01]-\w+-\w+", name),
                f"no such word: {name}")
        out[name] = value if value in FORMS else hexint(value)
    return out


def given(facts, fails, accounts, values, ends):
    """4.18: nothing that the failed change, or a later one, would give.
    A give's root is judged where it differs from the root that the row
    declares for the hart at the end (ENDS, w4's): where the two are one,
    the hart holds it by the row's own end."""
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
        if values.get(f"g{d}-request-number", 0) >= step["number"]:
            found.append(f"change {step['change']} step {step['step']}: "
                         f"asked")
        kinds = ("load", "store") if d == facts.writer else ("load",)
        for kind in kinds:
            allowed = facts.sequence(d, kind, fails["change"] - 1)
            seen = [line["ok"] for line in accounts[d][kind]]
            if len(seen) > len(allowed) and seen[len(allowed)]:
                found.append(f"g{d} {kind}: a result that change "
                             f"{step['change']} would give")
    return found


def run_judge(args):
    try:
        facts = Facts(read_json(args.expect), defines(args.layout),
                      defines(args.remap))
        row = read_json(args.row) if args.row else {}
        record = read_json(args.oracle)
        console = pathlib.Path(args.console).read_text(encoding="utf-8",
                                                       errors="replace")
        results = [(name, judge(facts, alt, record, console))
                   for name, alt in alternatives(row)]
    except (Refused, KeyError, IndexError, TypeError, ValueError,
            StopIteration, OSError) as error:
        pathlib.Path(args.out).write_text(
            f"BE_MVP_REMAP: FAIL {type(error).__name__}: {error}\n")
        return 1
    # An alternative holds where its end is met and its findings are its
    # declared ones: in an unmet attempt, among them (4.10, RB1-1).
    held = [(name, result) for name, result in results
            if name is None or result[5] and (set(result[2]) <= set(
                result[3]) if result[4] else result[2] == result[3])]
    summary = [f"fact alternative {name}: end "
               f"{'met' if result[5] else 'not met'}, found="
               f"{','.join(result[2]) or '-'} declared="
               f"{','.join(result[3]) or '-'}"
               for name, result in results if name is not None]
    if len(held) != 1:
        lines = summary + [f"BE_MVP_REMAP: FAIL alternatives held="
                           f"{len(held)} of {len(results)}"]
    else:
        name, (findings, notes, found, declared, unmet, _) = held[0]
        lines = [f"finding {rule}: {text}" for rule in RULES
                 for text in findings[rule]]
        lines += [f"fact {text}" for text in notes] + summary
        lines += [f"fact alternative={name}"] if name else []
        verdict = ("UNMET" if set(found) <= set(declared) else "FAIL") \
            if unmet else "PASS" if found == declared else "FAIL"
        lines.append(f"BE_MVP_REMAP: {verdict} found="
                     f"{','.join(found) or '-'} declared="
                     f"{','.join(declared) or '-'}")
    pathlib.Path(args.out).write_text("\n".join(lines) + "\n")
    return 0 if lines[-1].startswith("BE_MVP_REMAP: PASS") else 1


def run_words(args):
    facts = Facts(read_json(args.expect), defines(args.layout),
                  defines(args.remap))
    pathlib.Path(args.out).write_text(
        json.dumps(facts.words_document(), indent=1) + "\n")
    return 0


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--scratch")
    parser.add_argument("--no-removals", action="store_true")
    commands = parser.add_subparsers(dest="command")
    for name in ("words", "judge"):
        command = commands.add_parser(name)
        for key in ("--expect", "--layout", "--remap", "--out"):
            command.add_argument(key, required=True)
        if name == "judge":
            command.add_argument("--row")
            command.add_argument("--oracle", required=True)
            command.add_argument("--console", required=True)
    args = parser.parse_args(argv)
    if args.self_test:
        return self_test(pathlib.Path(args.scratch), not args.no_removals)
    if args.command == "words":
        return run_words(args)
    if args.command == "judge":
        return run_judge(args)
    parser.error("a command, or --self-test")
    return 2


REPO = pathlib.Path(__file__).resolve().parents[2]


def fixture_expect():
    """remap's protocol, as appendix C of the interfaces gives it."""
    def domain(d, root, root_hpa, hgatp, rights):
        return {"domain": d, "hart": d + 1, "root": root,
                "root_hpa": root_hpa, "hgatp": hgatp,
                "pages": [{"page": 0, "rights": rights}]}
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
                         "extents": extents}}


def fixture_console():
    """A passing run's guest lines (appendix A)."""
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
    return "\n".join([f"BE_MVP_G0: {line}" for line in g0] +
                     [f"BE_MVP_G1: {line}" for line in g1]) + "\n"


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
    return {"schema": "be-mvp-qemu-oracle-v1", "words": words,
            "csrs": csrs, "ranges": [range_read("p-frame", frame)] + [
                range_read(f"extent-{e['domain']}", facts.extent(e))
                for e in facts.extents]}


def self_cases(facts):
    """(name, row, edit of the console, edit of the record, the rules
    that must find, or the message of a refusal or of the alternatives'
    FAIL, and the verdict, with the alternative that must hold, or
    "Refused" for a run that cannot be judged). Each case finds by one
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

    def frame(record):
        record["ranges"][0]["nonzero"] = [[0, "0x5"]]

    def seeded(record):
        record["ranges"][1] = range_read("extent-0", facts.extent(
            facts.extents[0], {(0, 0x1000): 5}))
    keep = lambda thing: None
    same = lambda text: text
    b_g0 = 0x80001000001020c8
    before_600 = g1 + "load r=600 refused seen=0 t_ms=13500"
    end_1 = g1 + "end how=changes r=610 changes=2"
    fault = g1 + "fault r=605 kind=load signo=11 code=2 addr=0x3f8a000000 " \
        "pc=0x10a8\n"
    error = "\n" + g1 + "error step=child error=1"
    end_g1 = "stored=none t_ms=13700"
    no_form = (g0 + "store r=1 ok stored=1 seen=0",
               g0 + "store r=1 ok stored=1 seen=x")
    failed = {"fails": {"change": 1, "step": 1}, "oracle": {
        "hgatp": {"1": 0, "2": 0},
        "words": {"g0-request-number": "0x1", "g1-request-number": "0x0"}}}
    asked = {"fails": failed["fails"], "oracle": {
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
    running = account_of(
        0, "load r=1 ok value=0 seen=0 t_ms=900", "store r=1 ok stored=1 "
        "seen=0 t_ms=900", "load r=700 refused seen=0 t_ms=6800",
        "store r=700 refused stored=699 seen=0 t_ms=6800")
    shutdown = tail("BE_MVP:14 SHUTDOWN type=0 reason=0")
    by_end = lambda other: {"alternatives": [
        {"name": "a", "ends": ["changes"]}, {"name": "b", "ends": [other]}]}
    tick = lambda d, kind="tick": {"hart": 0, "class": kind, "detail": (
        f"domain={d} hart={d + 1} request number=<N> waited=<N>")}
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
        ("a value out of its numbering", {}, line(
            (before_600, g1 + "value k=2 r=400 since=300 now=700 was=699 "
             "t_ms=7000\n" + before_600)), keep, ["account", "w2"], "FAIL"),
        ("a value with no change", {}, line(
            (before_600, g1 + "value k=1 r=400 since=300 now=699 was=699 "
             "t_ms=7000\n" + before_600)), keep, ["account", "w2"], "FAIL"),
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
         "a faults entry of no form", "Refused"),
        ("a faults entry with a third key", {"faults": [
            {"domain": 1, "fault": "load", "error": "child"}]}, same, keep,
         "a faults entry of no form", "Refused"),
        ("a faults entry for no VS domain",
         {"faults": [{"domain": 7, "fault": "load"}]}, same, keep,
         "a faults entry of no form", "Refused"),
        ("a line of no form", {}, line(no_form), keep, ["account", "w1"],
         "FAIL"),
        ("a complete account that lacks a regime", {}, line(
            (before_600 + "\n" + end_1, g1 + "end how=changes r=610 "
             "changes=1")), keep, ["w1"], "FAIL"),
        ("an account that is no prefix", {}, line(
            (end_1, g1 + "load r=605 ok value=1300 seen=0 t_ms=13600\n" +
             g1 + "end how=limit r=610 changes=3")), keep, ["w1"], "FAIL"),
        ("a first value that is not the writer's last", {}, line(
            ("load r=300 ok value=699", "load r=300 ok value=650")), keep,
         ["w3"], "FAIL"),
        ("P's frame not the last store", {}, same, frame, ["w3"], "FAIL"),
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
        ("a control whose declared findings are found",
         {"findings": ["w4"]}, same, value(("hgatp-1", b_g0)), ["w4"],
         "PASS"),
        ("a declared finding not found", {"findings": ["w3", "w4"]}, same,
         value(("hgatp-1", b_g0)), ["w4"], "FAIL"),
        ("a finding beside the declared one", {"findings": ["w4"]}, same,
         value(("hgatp-1", b_g0), ("g0-record-position", 0x44)),
         ["w4", "words"], "FAIL"),
        ("a give made after a failed step",
         {"fails": {"change": 1, "step": 1},
          "oracle": {"hgatp": {"1": 0}}}, same,
         value(("hgatp-2", 0x80002000001020e8)), ["given", "w4"], "FAIL"),
        ("a failed run that gave nothing", failed, line(refused_only), value(
            *numbers), [], "PASS"),
        ("a failed run: the given root alone", failed, line(refused_only),
         value(*numbers, ("hgatp-2", 0x80002000001020e8)), ["given", "w4"],
         "FAIL"),
        ("a failed run: the give asked alone", asked, line(refused_only),
         value(*numbers, ("g1-request-number", 2)), ["given"], "FAIL"),
        ("a failed run: the given regime alone", failed, line(
            (before_600 + "\n" + end_1, g1 + "end how=limit r=610 "
             "changes=1")), value(*numbers), ["given"], "FAIL"),
        ("an unmet reader", {}, line(late, limit1, (end_g1, end_g1 + error)),
         keep, [], "UNMET"),
        ("an unmet reader's second error line", {}, line(
            late, limit1, (end_g1, end_g1 + error + error)), keep,
         ["account"], "FAIL"),
        ("an unmet reader told one change, by its changes", {}, line(
            ("changes=0x2 limit", "changes=0x1 limit"), late,
            (end_1, end_1[:-1] + "1")), keep, [], "UNMET"),
        ("an unmet reader still running where every step was done", {},
         account_of(1, "load r=1 ok value=699 seen=0 t_ms=6800"), keep, [],
         "UNMET"),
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
            1, "load r=1 refused seen=0 t_ms=13900", "end how=limit r=40 "
            "changes=0 seen=0 stored=none t_ms=60000",
            "error step=child error=1"), keep, ["account"], "FAIL"),
        ("an unmet writer", {}, line(account_of(
            0, "load r=1 refused seen=0 t_ms=900", "store r=1 refused "
            "stored=none seen=0 t_ms=900", "load r=200 ok value=0 seen=0 "
            "t_ms=5000", "store r=500 ok stored=500 seen=0 t_ms=9000",
            "end how=limit r=1300 changes=2 seen=0 stored=1300 t_ms=60000",
            "error step=child error=1"), ("value=699 seen=0 t_ms=6800",
                                          "value=0 seen=0 t_ms=6800")),
         keep, [], "UNMET"),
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
            late, limit1, (end_g1, end_g1 + error), shutdown), keep, [],
         "UNMET a"),
        ("an unmet reader, an alternative that does not declare w1", {
            "alternatives": [{"name": "a", "ends": ["changes"], "findings": [
                "w2"]}, {"name": "b", "ends": ["budget"]}]}, line(
            late, (end_1, g1 + "load r=605 ok value=1300 seen=0 t_ms=13600\n"
                   + end_1), shutdown), keep, "alternatives held=0 of 2",
         "FAIL"),
        ("a reader told one change", {}, line(
            ("changes=0x2 limit", "changes=0x1 limit"),
            (before_600 + "\n" + end_1, g1 + "end how=changes r=310 "
             "changes=1")), keep, [], "PASS"),
        ("a writer told three changes", {}, line(
            ("changes=0x4 limit", "changes=0x3 limit"),
            (g0 + "store r=1200 ok stored=1200 seen=0 t_ms=13500\n" + g0 +
             "end how=changes r=1300 changes=4 seen=0 stored=1300",
             g0 + "end how=changes r=1000 changes=3 seen=0 stored=699")),
         lambda record: record["ranges"][0].update(nonzero=[[0, "0x2bb"]]),
         [], "PASS"),
        ("an account still running where every step was done", {}, running,
         keep, ["w1"], "FAIL"),
        ("an account still running where a step was not done",
         {"oracle": {"words": {"g0-record-number": "0x3"}}}, running,
         value(("g0-record-number", 3)), [], "PASS"),
        ("an account still running where the row's step fails",
         {"fails": {"change": 3, "step": 2}, "findings": ["given"]}, running,
         keep, ["given"], "PASS"),
        ("a position that the row declares not aligned", position, same,
         value(("g0-record-position", 0x41)), [], "PASS"),
        ("an aligned position where the row declares it not", position, same,
         keep, ["words"], "FAIL"),
        ("the alternative of the guests' changes", by_end("budget"),
         shutdown, keep, [], "PASS a"),
        ("the alternative of the run budget", by_end("budget"), tail(
            "BE_MVP:FAIL run-timeout", "BE_MVP:DETAIL ticks=0x10000322"),
         keep, [], "PASS b"),
        ("no alternative's end", by_end("budget"), same, keep,
         "alternatives held=0 of 2", "FAIL"),
        ("a met run, its end's alternative declaring w2 not found", {
            "alternatives": [{"name": "a", "ends": ["changes"], "findings": [
                "w2"]}, {"name": "b", "ends": ["budget"]}]}, shutdown, keep,
         "alternatives held=0 of 2", "FAIL"),
        ("a shutdown that returned", by_end("budget"), tail(
            "BE_MVP:14 SHUTDOWN type=0 reason=0",
            "BE_MVP:FAIL shutdown-returned"), keep,
         "alternatives held=0 of 2", "FAIL"),
        ("an unmet reader, the alternative of the guests' changes",
         by_end("budget"), line(late, limit1, (end_g1, end_g1 + error),
                                shutdown), keep, [], "UNMET a"),
        ("a guest at its limit, no end by its changes", by_end("shutdown"),
         line(("how=changes r=610", "how=limit r=610"), shutdown), keep, [],
         "PASS b"),
        ("an end by its class and its DETAIL", {"alternatives": [
            {"name": "a", "ends": [tick(1)]}, {"name": "b", "ends": [tick(0)]},
            {"name": "c", "ends": [tick(1, "ring")]}]}, tail(
            "BE_MVP:FAIL tick", "BE_MVP:DETAIL domain=1 hart=2 request "
            "number=4 waited=33"), keep, [], "PASS a"),
        ("two alternatives that hold", {"alternatives": [
            {"name": "a"}, {"name": "b"}]}, same, keep,
         "alternatives held=2 of 2", "FAIL"),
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
         "ends of no form", "Refused"),
        ("a boot failure before the barrier", boot, lambda text: "",
         unstarted, [], "PASS"),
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
        ("no hgatp of a VS-domain hart", {}, same, drop("csrs", "hgatp-2"),
         "the record has no hgatp of hart 2", "Refused"),
        ("no hgatp of hart 0", {}, same, drop("csrs", "hgatp-0"),
         "the record has no hgatp of hart 0", "Refused"),
    ]


def reader_cases():
    """(row, or None for the file; key; value, or ... to delete; refusal)"""
    keys = {"cases": [[], [1]], "switches": [["NONE"]], "header": ["x"],
            "findings": [{"w2": 0}, ["w2", "w2"], ["w9"]], "hook": [2],
            "guests": [{"2": {}}] + [{"0": {k: x}} for k, x in (
                ("limit", "8"), ("pace", "0x3e9"), ("changes", "0x0"),
                ("lim", "0x8"))], "machines": [["k3-like-smepmp"]],
            "fails": [{"change": 1}, {"change": 1, "step": 0}],
            "ends": [[], {"changes": 0}, [{"hart": 0, "detail": ""}]] + [
                [{"hart": h, "class": "x", "detail": d}]
                for h, d in ((2, "hart=1"), (1, ""))],
            "oracle": [{"seed": []}, {"words": {"g0-request-hgatp": "0x1"}},
                       {"words": {"g0-request-state": "0x01"}}] + [
                {"hgatp": {h: s}} for h, s in (("0", 0), ("1", -1), ("1", 4))
            ] + [{"seeds": [s]} for s in (
                [2, "0x100", "0x1"], [0, "100", "0x1"], [0, "0x104", "0x1"],
                [0, "0x100", "1"])],
            "faults": [{}, [{"domain": 0, "fault": "exec"}],
                       [{"domain": 0, "error": "exec"}]]}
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
                                    {"name": "b"}], "a's findings")]


def self_test(scratch, removals=True):
    """Each rule finds in its cases and in no other, each case's line
    exactly as it must be; each rule removed in a copy of this judge makes
    the copy's self-test fail, and an unchanged copy passes."""
    scratch.mkdir(parents=True, exist_ok=True)
    layout = REPO / "mvp/src/mvp-layout.h"
    remap = REPO / "mvp/src/mvp-remap.h"
    expect = fixture_expect()
    facts = Facts(expect, defines(layout), defines(remap))
    (scratch / "expect.json").write_text(json.dumps(expect))
    failures = []
    cases = self_cases(facts)
    for number, (name, row, edit_console, edit_record, rules, verdict) in \
            enumerate(cases):
        record = fixture_record(facts)
        edited = edit_record(record)
        paths = {key: scratch / f"{number}.{key}" for key in
                 ("row", "record", "console", "out")}
        try:
            console = edit_console(fixture_console())
        except ValueError as error:
            failures.append(f"{name}: {error}")
            continue
        paths["row"].write_text(json.dumps(row))
        paths["record"].write_text(edited if isinstance(edited, str)
                                   else json.dumps(record))
        paths["console"].write_text(console)
        status = run_judge(argparse.Namespace(
            expect=str(scratch / "expect.json"), layout=str(layout),
            remap=str(remap), row=str(paths["row"]),
            oracle=str(paths["record"]), console=str(paths["console"]),
            out=str(paths["out"])))
        out = paths["out"].read_text().splitlines()
        word, _, alt = verdict.partition(" ")
        held = dict(row, **next(item for item in row["alternatives"]
                                if item["name"] == alt)) if alt else row
        if isinstance(rules, str):
            good = out[-1].startswith("BE_MVP_REMAP: FAIL " + "Refused: " * (
                word == "Refused") + rules)
        else:
            good = out[-1] == (
                f"BE_MVP_REMAP: {word} found={','.join(rules) or '-'} "
                f"declared={','.join(sorted(held.get('findings', []))) or '-'}"
            ) and (not alt or f"fact alternative={alt}" in out)
        if not good or status != (0 if word == "PASS" else 1):
            failures.append(f"{name}: {out[-1]} (exit {status})")
    reader = reader_cases()
    for row, key, value, want in reader:
        doc = read_json(REPO / "mvp/scenarios/remap/tests.json")
        at = {None: doc, **{item["name"]: item for item in doc["rows"]}}[row]
        at.pop(key) if value is ... else at.update({key: value})
        (scratch / "tests.json").write_text(json.dumps(doc))
        try:
            got = load_tests(scratch / "tests.json", remap) and None
        except Refused as error:
            got = str(error)
        if got != want and not (want and got and want in got):
            failures.append(f"tests.json, {row}'s {key}: {got}")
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
    print(f"BE_MVP_REMAP_SELF_TEST: PASS cases={len(cases)}"
          f" reader={len(reader)}"
          f"{' removals=' + str(len(RULES)) if removals else ''}")
    return 0


def removed(scratch):
    """Each rule removed in a copy: the copy's self-test fails; an
    unchanged copy's passes."""
    import subprocess
    source = pathlib.Path(__file__).read_text(encoding="utf-8")
    anchor = "    found = sorted(rule for rule, items in findings.items() if items)\n"
    require(source.count(anchor) == 1, "the removals' anchor")
    failures = []
    for rule in (None,) + RULES:
        text = source if rule is None else source.replace(
            anchor, f"    findings[{rule!r}] = []\n" + anchor)
        where = scratch / f"copy-{rule or 'unchanged'}"
        (where / "mvp/tests").mkdir(parents=True, exist_ok=True)
        (where / "mvp/scenarios/remap").mkdir(parents=True, exist_ok=True)
        for name in ("mvp-layout.h", "mvp-remap.h",
                     "../scenarios/remap/tests.json"):
            (where / "mvp/src").mkdir(parents=True, exist_ok=True)
            (where / "mvp/src" / name).write_bytes(
                (REPO / "mvp/src" / name).read_bytes())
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
# was checked by hand against the interfaces' extents and the design's
# 4.3 and 4.4 (R3D-2): never a digest taken from a run.
PINNED = {
    "extent-0":
    "423453f9ffd8221b16d588901c8c81a3694f55211797708c4273cb67fe82543a",
    "extent-1":
    "966143ca531d97ed43807b26c4f8ed632a713be75fe659cb674ac5574eca542d"}


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
