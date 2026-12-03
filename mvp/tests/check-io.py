#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jmorris@namei.org>
"""io-service's judge (planning/mvp-m15-design.md, section 5; M15-3f).

  check-io.py words INPUTS [--tests TESTS --row NAME] --out WORDS
  check-io.py judge INPUTS [--tests TESTS --row NAME] --oracle RECORD
      --console LOG --disk IMAGE [--sources SOURCES]
      [--stop auto|none|done|failed] --out RECORD
  check-io.py rows --tests TESTS
  check-io.py widen INPUTS --tests TESTS --name WIDENING --out FILE
  check-io.py dtb INPUTS --tests TESTS --row NAME --domain 0|1
      --pinned DTB [--raw-pinned DTB] --dtc DTC [--check] --out DTB
  check-io.py header --scenario-header HEADER --config CONFIG
      --kernel IMAGE --pinned0 DTB --pinned1 DTB --dtb0 DTB --dtb1 DTB
      --out DIR
  check-io.py expect INPUTS --tests TESTS --row NAME --expect EXPECT
      --kernel IMAGE --pinned0 DTB --pinned1 DTB --dtb0 DTB --dtb1 DTB
      --out EXPECT
  check-io.py disk --tests TESTS --row NAME [--test-header HEADER]
      --disk IMAGE
  check-io.py twins --tests TESTS --runs DIR [--runs DIR ...]
  check-io.py counts --tests TESTS --runs DIR --own DIR [--cases LIST]
  check-io.py machine --tests TESTS --row NAME
  check-io.py --self-test --scratch DIR [--no-removals]

  INPUTS: --scenario scenario.json --description DESCRIPTION
      --layout mvp-layout.h --unit-layout mvp-unit-layout.h
      --unit-header mvp-unit.h [--test-header mvp-io-test.h]

Purpose: the witness of every io-service run, read by tests/qemu_oracle.py
with the machine stopped, and the build inputs of io-service's test rows
(scenarios/io-service/tests.json).

`words` writes the oracle's words file (schema be-mvp-oracle-words-v2) of
an io-service run: each VS domain's entry time (the `entered` word of its
state page), the owner's arming and decision words, the function's device
context's first word, and each VS domain's exits and console read calls,
refused and served; the owner's unit state; the tables' extent whole (the
record, the directory, the MSI page table, the second-stage root and
level-1 table, the queues, and the spare pages); the IOMMU model's
registers; both APLICs' domaincfg, their words for sources 34 to 39, and
their pending and enable words for sources 32 to 63; the first 256 bytes
of the configuration space of each function that the element passes,
through ECAM; BAR0's CAP, CC, and CSTS, its MSI-X table, and its pending
bits; and each hart's hgeip and mip. A test row's (--tests, --row) adds
its own: the seeds' read-backs, MONFILE's count, the canary pages, the
owner's snapshots, the memory ranges that its rules read, and its outside
event; the test header (--test-header) gives their places.

`judge` judges one run by its rules, each a function of the oracle's
record, the capture, and the disk file, and writes its findings, one line
for each rule, and last `BE_MVP_IO: PASS ...`, `BE_MVP_IO: UNMET ...`, or
`BE_MVP_IO: FAIL ...`:

  stop    the unit's stop (4.9): DONE, with CSTS.RDY 0, where the capture
          shows the owner paused, terminated, shut down, or failed; NONE
          where it shows none of them; or as --stop declares.
  order   the handoff's order, from the record alone (5.2 item 1): hart
          0's steps and then the owner's, each in 4.8's order and once,
          each passed, their times never falling, hart 0's last before
          the owner's first; the owner's ARMED before its DECIDED, which
          read GO; the arming and decision words; no other slot written.
  state   the state of I32 in force (5.2 item 4): this judge's own
          encoding, from the scenario, the description, and the layouts,
          never the build's derivation, of ddtp, the queues' bases and
          controls, the function's device context, its MSI page-table
          entry, the second-stage root entry and leaves, and the wired
          source's configuration and target; the model's own fault
          interrupt off (4.6): fctl 0, each queue's interrupt enable 0, and
          the element's sources inactive at the S-level APLIC; each page
          of those tables equal to it word for word.
  blocks  requests inside the reach (5.2 item 3): each block that the
          served VS domain wrote and saw answered ok holds its data in
          the disk file, by the guest's own rule and digest.
  row     a test row's witness, or a control's lands (--tests, --row):
          its declared words, canaries, snapshots, MSI-X masks, memory
          ranges, sinks, fault records, state differences, configuration
          image, disk fill, boot sources, and console lines; and, for the
          buffer test's control (5.2 item 7), the round of hart 0's
          refusal, which counts within its test's own rounds alone.

A row that ends in a failed handoff skips `order` and `state`. The
verdict is PASS with no finding; UNMET (5.2 item 7) for an attempt of a
row with the console-mixed witness whose one finding is that witness's,
or of its control whose one finding is that hart 0's refusal came past
its test's rounds, or not at all; FAIL otherwise. tests/run-qemu.sh
makes an UNMET attempt again only where every other record of it
passed: a control's attempt with no refusal fails its capture check (its
expectation's ring end is absent), and is not made again. A run that
cannot be judged (an input missing or malformed, or an oracle record
that is not a complete v2 read) has the one line `BE_MVP_IO: FAIL
<reason>`.

The test rows' build inputs: `rows` lists each row as NAME:SWITCHES:
WIDENING:HOOK-ROLE:HOOK-GROUPS:SMEPMP for mvp/Makefile; `widen` writes a
widening's leaves for tools/gen-partition.py --test-widen; `dtb` a row's
tree for one VS domain, from its pinned tree with the row's edits;
`header` io-service's generated header with the row's launch registers,
and its mvp-config.c; `expect` the row's expectation, from io-service's;
`disk` a raw row's disk before its run. `twins` compares each row with a
twin against it, after the test rows' runs; `counts` writes the record of
the clause's counts (4.17) from the test rows' runs and io-service's own,
each unit a rule that the judge ran in a run that passed; `machine` gives
a row's machine to tests/run-qemu.sh. Every command that reads tests.json
holds it to tests/io-cases.json, the list of the design's tested cases
(5.2 and 5.3): each row names cases of the list alone, and each case has
at least the test rows, control rows, and witness rules that it needs.
Every JSON input is read strictly: a key twice in one object, or a
non-finite number, is refused.

Trust: a test harness reader. It reads only the files that it is given and
tests/io-cases.json (its self-test, the repository's own inputs, among
them planning/mvp-m15-design.md), and writes only --out (`disk`: the new
disk file that it is given; the
self-test: its scratch directory); `dtb` runs the dtc that it is given.
It uses the Python standard library, tests/qemu_oracle.py, and, for a
hooked row's counts, tools/gen-breach.py. Its constants are the RISC-V
IOMMU 1.0's, the AIA's, and the NVMe kind's encodings, restated here apart
from tools/gen-scenario.py's.

Scope: QEMU, io-service's runs.
"""

import argparse
import hashlib
import importlib.util
import json
import pathlib
import re
import shutil
import struct
import subprocess
import sys

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import qemu_oracle  # noqa: E402 pylint: disable=wrong-import-position

DEFINE = re.compile(r"^#define\s+BE_MVP_(\w+)\s+BE_MVP_C\((0x[0-9a-fA-F]+|"
                    r"[0-9]+)\)", re.M)
STOP_DEFINE = re.compile(r"^#define\s+BE_MVP_UNIT_STOP_(\w+)\s+"
                         r"BE_U64_C\(([0-9]+)\)", re.M)
OWNER_STRUCT = re.compile(r"^struct be_mvp_unit_owner \{\n(.*?)\n\};",
                          re.M | re.S)
MEMBER = re.compile(r"\tbe_u64 (\w+)(?:\[([0-9]+)\])?;")
HARTS = 8
# 4.8's order: hart 0's steps, then the owner's, its LEAF once a leaf.
HART0_ORDER = ("DDTP_OFF", "IDENTITY", "BAR_SIZE", "RESET", "BAR_PLACED",
               "COPY", "HOST_COPY", "DECODE", "MODEL", "TABLES", "QUEUES",
               "DDTP", "INVALIDATED", "SOURCES_OFF", "SOURCE_ROUTED")
OWNER_HEAD = ("CHECKED", "FILE", "FILE_CLEARED", "PENDING", "VALID",
              "ENABLED", "FENCED")
OWNER_TAIL = ("MSI", "ARMED", "DECIDED", "MASTER")
STEP_WORDS = 4
# The RISC-V IOMMU 1.0: ddtp's one-level mode; iohgatp's Sv39x4 and msiptp's
# flat modes; the extended device context's bytes; a command's and a fault
# record's bytes; tc.V; a queue's enable and on bits, and busy; the command
# queue's error bits; an MSI page-table entry's V and basic mode; a queue's
# interrupt enable (CIE, FIE), off with the model's own fault interrupt
# (4.6). The unit's GSCID is its own (4.5): its index plus one.
ONE_LEVEL, SV39X4, FLAT, CONTEXT_BYTES = 2, 8, 1, 64
COMMAND_BYTES, RECORD_BYTES, TC_VALID, GSCID = 16, 32, 1, 1
QUEUE_ON, QUEUE_BUSY, CQ_ERRORS, MSI_BASIC = 0x10001, 0x20000, 0xf00, 0x7
QUEUE_INTERRUPT = 0x2
# IODIR.INVAL_DDT with DV, its device in DID; the bypass's slot: the
# handoff leaves its five commands in the queue (cqh = cqt = 5).
IODIR, IODIR_DV, IODIR_DID_SHIFT, BYPASS_SLOT = 3, 1 << 33, 40, 5
IOMMU_REGISTERS = (("capabilities", 0x0, 8), ("fctl", 0x8, 4),
                   ("ddtp", 0x10, 8),
                   ("cqb", 0x18, 8), ("cqh", 0x20, 4), ("cqt", 0x24, 4),
                   ("fqb", 0x28, 8), ("fqh", 0x30, 4), ("fqt", 0x34, 4),
                   ("cqcsr", 0x48, 4), ("fqcsr", 0x4c, 4), ("ipsr", 0x54, 4),
                   ("tr-iova", 0x258, 8), ("tr-ctl", 0x260, 8),
                   ("tr-response", 0x268, 8))
# A second-stage PTE's bits (the privileged architecture), and the rights'.
PTE_V, PTE_U, PTE_A, PTE_D = 0x1, 0x10, 0x40, 0x80
RIGHTS = {"read": 0x2, "write": 0x4, "execute": 0x8}
LEAF_BYTES, GIGABYTE = 1 << 21, 1 << 30
# The AIA's APLIC: domaincfg's read (bit 31, IE, MSI delivery mode),
# sourcecfg's level-high mode, and target's fields; its sources' words.
DOMAINCFG_READ, LEVEL_HIGH = 0x80000104, 6
TARGET_HART, TARGET_GUEST = 18, 12
SOURCES = range(34, 40)
# The NVMe kind: CAP, CC, CSTS, and CSTS.RDY.
NVME_REGISTERS, CSTS_RDY = (("cap", 0x0, 8), ("cc", 0x14, 4),
                            ("csts", 0x1c, 4)), 0x1
# The served VS domain's data (guest/mvp-io.c): block b's word i the i-th
# xorshift64 step (13, 7, 17) from ASCII BEIO << 32 ^ b; its digest the
# 64-bit FNV-1a of the words' bytes, each from its low byte.
BLOCK_BYTES, PATTERN_BASE = 512, 0x4245494f00000000
FNV_BASIS, FNV_PRIME, MASK = 0xcbf29ce484222325, 0x100000001b3, (1 << 64) - 1
STOPS = ("auto", "none", "done", "failed")


class Refused(Exception):
    """An input that this judge cannot judge."""


def require(condition, message):
    if not condition:
        raise Refused(message)


class Ambiguous(ValueError):
    """JSON that two readers could take two ways: a key twice in one object,
    or a non-finite number, which JSON's standard does not have."""


def strict_pairs(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise Ambiguous(f"the key {key!r} twice in one object")
        out[key] = value
    return out


def non_finite(name):
    raise Ambiguous(f"the non-finite number {name}")


def strict_loads(text):
    """TEXT's JSON, refused (Ambiguous) where it could be read two ways."""
    return json.loads(text, object_pairs_hook=strict_pairs,
                      parse_constant=non_finite)


def read_json(path):
    try:
        return strict_loads(pathlib.Path(path).read_text(encoding="utf-8"))
    except Ambiguous as error:
        raise Refused(f"{pathlib.Path(path).name} is not readable JSON: "
                      f"{error}") from error
    except (OSError, ValueError) as error:
        raise Refused(f"{pathlib.Path(path).name} is not readable JSON") \
            from error


def hex_int(text):
    require(isinstance(text, str) and re.fullmatch(r"0x[0-9a-f]+", text),
            f"{text!r} is not a hexadecimal value")
    return int(text, 16)


class Facts:
    """What the rules read of the scenario, the description, and the
    layouts: io-service's one unit, its owner, the served VS domain, and
    the places of the unit's state."""

    def __init__(self, args):
        texts = {"test_header": ""}
        for name in ("layout", "unit_layout", "unit_header") + (
                ("test_header",) if getattr(args, "test_header", None)
                else ()):
            try:
                texts[name] = pathlib.Path(getattr(args, name)).read_text(
                    encoding="utf-8")
            except OSError as error:
                raise Refused(f"the {name.replace('_', ' ')} is not "
                              f"readable") from error
        self.layout = {name: int(value, 0) for text in (
            texts["layout"], texts["unit_layout"], texts["test_header"])
            for name, value in DEFINE.findall(text)}
        self.lists = {name: reach_leaves(texts["test_header"], name)
                      for name in PLACED}
        self.drive_files = {int(at, 16) >> 12 for at in DRIVE_FILE.findall(
            texts["test_header"])}
        self.stops = {name.lower(): int(value) for name, value in
                      STOP_DEFINE.findall(texts["unit_header"])}
        body = OWNER_STRUCT.search(texts["unit_header"])
        require(body and set(self.stops) == set(STOPS[1:]) | {"started"},
                "mvp-unit.h has not the owner's unit state and its stops")
        self.owner_words, count = {}, 0
        for line in body.group(1).splitlines():
            member = MEMBER.fullmatch(line)
            require(member, f"the owner's unit state has a member that is "
                    f"not one or more be_u64: {line.strip()!r}")
            self.owner_words[member.group(1)] = count
            count += int(member.group(2) or 1)
        self.owner_count = count
        require({"stop", "csts"} <= set(self.owner_words),
                "the owner's unit state has no stop or csts")
        scenario = read_json(args.scenario)
        platform = read_json(args.description)
        try:
            self._read(scenario, platform)
        except (KeyError, IndexError, TypeError, StopIteration) as error:
            raise Refused(f"the scenario or the description is not of its "
                          f"form ({error!r})") from error

    def _read(self, scenario, platform):
        units = scenario["units"]
        require(len(units) == 1 and len(platform["elements"]) == 1,
                "io-service has not one unit behind one element")
        unit = units[0]
        self.owner = unit["owner"]
        owner = scenario["domains"][self.owner]
        self.owner_hart = owner["hart"]
        served = [domain for domain in scenario["domains"]
                  if domain.get("role") == "served"]
        require(len(served) == 1, "io-service has not one served VS domain")
        self.served_prefix, self.served_hart = served[0]["prefix"], \
            served[0]["hart"]
        self.served_entered = hex_int(served[0]["block"]) + \
            self.layout["BLOCK_STATE_OFFSET"] + \
            self.layout["UNIT_ENTERED_OFFSET"]
        self.unit_state = hex_int(owner["block"]) + \
            self.layout["BLOCK_STATE_OFFSET"] + \
            self.layout["UNIT_STATE_OFFSET"]
        self.owner_entered = hex_int(owner["block"]) + \
            self.layout["BLOCK_STATE_OFFSET"] + \
            self.layout["UNIT_ENTERED_OFFSET"]
        # Each VS domain's state page, where the oracle reads its counts
        # after the run (the twins' facts).
        self.states = {role: hex_int(domain["block"]) +
                       self.layout["BLOCK_STATE_OFFSET"] for role, domain in
                       (("served", served[0]), ("owner", owner))}
        reach = unit["masters"][0]["reach"]
        require(len(unit["masters"]) == 1 and len(reach) == 1,
                "the unit has not one master with one reach")
        self.reach = (hex_int(reach[0]["gpa"]), hex_int(reach[0]["hpa"]),
                      hex_int(reach[0]["bytes"]), reach[0]["rights"])
        devices = {device["name"]: device for device in platform["devices"]}
        files = {item["name"]: item for item in platform["interrupt_files"]}
        self.files = {hex_int(item["base"]) >> 12: (
            item["name"], item["level"]) for item in files.values()}
        self.rows = platform["rows"]
        function = devices[unit["devices"][0]]
        element = platform["elements"][0]
        model = devices[element["device"]]
        self.element = self.base(model, "registers")
        self.device_id = hex_int(function["identities"][model["name"]])
        self.functions = [(name, self.base(devices[name], "configuration"))
                          for name in element["passes"]]
        routes = {route["source"]: route for route in unit["routes"]}
        message = next(item for item in function["sources"]
                       if item["kind"] == "message")
        wired = next(item for item in function["sources"]
                     if item["kind"] == "wired")
        self.msi_file = hex_int(files[routes[message["name"]]["file"]][
            "base"])
        route = routes[wired["name"]]
        self.aplic = self.base(devices[wired["delivered_by"]], "registers")
        self.aplic_m = self.base(devices[wired["enters"]], "registers")
        self.source = wired["source"]
        # The model's own fault interrupt's sources (the element's wired
        # ones), at the unit's S-level APLIC: each inactive (4.6).
        wired_faults = [item for item in model["sources"]
                        if item["kind"] == "wired"]
        self.fault_sources = [item["source"] for item in wired_faults]
        require(self.fault_sources and all(
            item["delivered_by"] == wired["delivered_by"] and item[
                "source"] in SOURCES for item in wired_faults),
                "the element's interrupt sources are not wired sources of the "
                "unit's APLIC that the oracle reads")
        file = files[route["file"]]
        self.target = file["hart"] << TARGET_HART | \
            file["guest"] << TARGET_GUEST | route["identity"]

    @staticmethod
    def base(device, name):
        return hex_int(next(item["base"] for item in device["registers"]
                            if item["name"] == name))


def words_file(facts, row=None):
    """The oracle's words file of an io-service run, and of a test ROW's,
    which adds the row's own reads (row_ranges()). The seeds' words (an
    EDU_CFG row's named for its read-backs) and every other read of the
    test header's places (IO_T_*) are a test row's alone: a run of no test
    has no test header among its inputs."""
    layout = facts.layout
    devices = [(f"iommu-{name}", facts.element + offset)
               for name, offset, _ in IOMMU_REGISTERS]
    for level, base in (("s", facts.aplic), ("m", facts.aplic_m)):
        devices.append((f"aplic-{level}-domaincfg", base))
        for source in SOURCES:
            devices += [(f"aplic-{level}-sourcecfg-{source}",
                         base + 4 * source),
                        (f"aplic-{level}-target-{source}",
                         base + 0x3000 + 4 * source)]
        devices += [(f"aplic-{level}-setip-1", base + 0x1c04),
                    (f"aplic-{level}-setie-1", base + 0x1e04)]
    for name, base in facts.functions:
        tag = name.rsplit("-", 1)[1].replace(":", "-").replace(".", "-")
        devices += [(f"ecam-{tag}-{offset:02x}", base + offset)
                    for offset in range(0, 0x100, 4)]
    bar = layout["UNIT_BAR_GPA"]
    devices += [(f"bar0-{name}", bar + offset)
                for name, offset, _ in NVME_REGISTERS]
    devices += [(f"bar0-msix-{entry:02d}-{word}", bar + 0x2000 +
                 16 * entry + 4 * word)
                for entry in range(65) for word in range(4)]
    devices += [(f"bar0-pba-{word}", bar + 0x3000 + 4 * word)
                for word in range(4)]
    return {
        "schema": qemu_oracle.WORDS_SCHEMA_V2,
        "words": [{"name": name, "address": f"0x{address:x}",
                   "expected": None} for name, address in (
                       ("served-entered", facts.served_entered),
                       ("owner-entered", facts.owner_entered),
                       ("unit-arming", layout["UNIT_TABLES_HPA"] +
                        layout["UNIT_ARMING_WORD"]),
                       ("unit-decision", layout["UNIT_TABLES_HPA"] +
                        layout["UNIT_DECISION_WORD"]),
                       ("unit-tc", layout["UNIT_TABLES_HPA"] +
                        layout["UNIT_DDT_OFFSET"] +
                        facts.device_id * CONTEXT_BYTES)) + tuple(
                            (f"{role}-{name}", facts.states[role] +
                             layout[f"UNIT_{name.replace('-', '_').upper()}"
                                    f"_OFFSET"])
                            for role in ("served", "owner")
                            for name in COUNT_WORDS)] + ([{
                       "name": f"seed-{name}", "address": f"0x"
                       f"{layout['UNIT_TABLES_HPA'] + layout['IO_T_SEED_WORDS'] + 8 * index:x}",
                       "expected": None} for index, name in enumerate((
                           "edu-command", "edu-pmcsr", "edu-msix",
                           "edu-spare") if "EDU_CFG" in row.get(
                               "switches", []) else (
                           "control", "matches", "cc", "csts"))] if row
                       is not None else []) + ([{
                       "name": "monfile-count", "address": f"0x"
                       f"{facts.unit_state + layout['IO_T_MONFILE_COUNT']:x}",
                       "expected": None}] if "MONFILE" in (row or {}).get(
                           "switches", []) else []),
        "devices": [{"name": name, "address": f"0x{address:x}",
                     "expected": None} for name, address in devices],
        "ranges": [
            {"name": "unit-state", "address": f"0x{facts.unit_state:x}",
             "words": facts.owner_count},
            {"name": "tables",
             "address": f"0x{layout['UNIT_TABLES_HPA']:x}",
             "words": layout["UNIT_TABLES_BYTES"] // 8}] + (
                 row_ranges(facts, row) if row else []),
        "csrs": [{"name": f"hart{hart}-{csr}", "hart": hart, "csr": csr}
                 for hart in range(HARTS) for csr in ("hgeip", "mip")],
        "events": [dict(name="smart", **row["event"])]
        if row and "event" in row else [],
    }


class Machine:
    """The oracle's v2 record of a run, read back: its devices' values,
    each range's words, and each CSR's, by name."""

    def __init__(self, record):
        require(isinstance(record, dict) and record.get(
            "schema") == qemu_oracle.SCHEMA and "ranges" in record,
                "the oracle record is not a v2 read")
        require(record["result"]["verdict"] == "PASS",
                f"the oracle's read did not complete "
                f"({record['result']['detail']})")
        self.values = {item["name"]: int(item["value"], 16)
                       for item in record["words"] + record["csrs"]}
        self.ranges = {}
        for item in record["ranges"]:
            words = [0] * item["words"]
            for index, value in item["nonzero"]:
                words[index] = int(value, 16)
            require(hashlib.sha256(struct.pack(
                f"<{len(words)}Q", *words)).hexdigest() == item["sha256"],
                    f"the words of range {item['name']} do not give its "
                    f"SHA-256")
            self.ranges[item["name"]] = (int(item["address"], 16), words)

    def word(self, address):
        for base, words in self.ranges.values():
            if base <= address < base + 8 * len(words):
                return words[(address - base) // 8]
        raise Refused(f"no range holds 0x{address:x}")


def owner_ended(facts, console):
    """How the capture shows the owner's VS domain ended, or None."""
    owner = rf"hart={facts.owner_hart} domain={facts.owner} "
    for form, how in (("PAUSED", "paused"), ("TERMINATED", "terminated"),
                      ("SHUTDOWN", "shut down")):
        if re.search(rf"^BE_MVP:12 DOMAIN_{form} {owner}", console, re.M):
            return how
    failed = console.find("BE_MVP:FAIL ")
    if failed >= 0 and re.search(rf"^BE_MVP:DETAIL domain={facts.owner} "
                                 rf"hart={facts.owner_hart} ",
                                 console[failed:], re.M):
        return "failed"
    return None


def rule_stop(world):
    """The unit's stop (planning/mvp-m15-design.md, 4.9), on every
    io-service run: DONE, with CSTS.RDY 0, where the capture shows the
    owner paused, terminated, shut down, or failed; NONE where it shows
    none of them; or as the row or --stop declares."""
    facts, machine = world["facts"], world["machine"]
    state = facts.unit_state
    stop = machine.word(state + 8 * facts.owner_words["stop"])
    csts = machine.word(state + 8 * facts.owner_words["csts"])
    ended = owner_ended(facts, world["console"])
    wanted = world["stop"] if world["stop"] != "auto" else \
        "done" if ended else "none"
    names = {value: name for name, value in facts.stops.items()}
    findings = []
    if stop != facts.stops[wanted]:
        findings.append(f"the unit's stop is {names.get(stop, hex(stop))}, "
                        f"not {wanted}" + (f", though the owner {ended}"
                                           if ended else ""))
    if wanted == "done" and csts & CSTS_RDY:
        findings.append(f"CSTS is 0x{csts:x} after the stop: RDY 1")
    world["facts_line"]["stop"] = wanted
    return findings


def rule_order(world):
    """5.2 item 1: the handoff's order, from the record alone."""
    facts, machine = world["facts"], world["machine"]
    layout = facts.layout
    steps = {f"STEP_{name}": layout[f"UNIT_STEP_{name}"]
             for name in HART0_ORDER + OWNER_HEAD + ("LEAF",) + OWNER_TAIL}
    names = {value: key[5:] for key, value in steps.items()}
    record = layout["UNIT_TABLES_HPA"] + layout["UNIT_RECORD_OFFSET"]

    def word(offset):
        return machine.word(record + offset)
    leaves = facts.reach[2] // LEAF_BYTES
    parts = (("hart 0", "HART0", HART0_ORDER),
             ("the owner", "OWNER",
              OWNER_HEAD + ("LEAF",) * leaves + OWNER_TAIL))
    findings, times, read, when = [], [], {}, {}
    for who, part, order in parts:
        base, slots = layout[f"UNIT_{part}_STEPS"], layout[
            f"UNIT_{part}_SLOTS"]
        count = word(layout[f"UNIT_{part}_COUNT_WORD"])
        got = [[word(base + 8 * (STEP_WORDS * slot + index))
                for index in range(STEP_WORDS)] for slot in range(slots)]
        if count != len(order):
            findings.append(f"{who}'s count is {count}, not {len(order)}")
        for slot, (ident, time, result, _) in enumerate(got[:len(order)]):
            want = steps[f"STEP_{order[slot]}"]
            if ident != want:
                findings.append(f"{who}'s step {slot} is "
                                f"{names.get(ident, hex(ident))}, not "
                                f"{order[slot]}")
            elif result != layout["UNIT_PASS"]:
                findings.append(f"{who}'s step {slot} ({order[slot]}) "
                                f"failed its check {result}")
            if times and time < times[-1]:
                findings.append(f"{who}'s step {slot} ({order[slot]}) has "
                                f"the time 0x{time:x}, before 0x"
                                f"{times[-1]:x}")
            times.append(time)
        if any(any(item) for item in got[len(order):]):
            findings.append(f"{who}'s record has a step past its "
                            f"{len(order)}")
        read[part] = dict(zip(order, (item[3] for item in got)))
        when[part] = dict(zip(order, (item[1] for item in got)))
    for name, offset, want in (
            ("magic", "MAGIC_WORD", layout["UNIT_RECORD_MAGIC"]),
            ("version", "VERSION_WORD", layout["UNIT_RECORD_VERSION"]),
            ("arming word", "ARMING_WORD", layout["UNIT_ARMED"]),
            ("decision word", "DECISION_WORD", layout["UNIT_GO"])):
        if word(layout[f"UNIT_{offset}"]) != want:
            findings.append(f"the record's {name} is 0x"
                            f"{word(layout[f'UNIT_{offset}']):x}, not 0x"
                            f"{want:x}")
    if (read["OWNER"]["ARMED"], read["OWNER"]["DECIDED"]) != (
            layout["UNIT_ARMED"], layout["UNIT_GO"]):
        findings.append("the owner's ARMED and DECIDED steps did not read "
                        "ARMED and GO")
    # The start order (4.8): the served VS domain's hart entered after the
    # owner armed (its ARMED step's time, by the same clock); after GO is
    # the image checker's rule.
    entered = machine.values.get("served-entered")
    if not entered or entered <= when["OWNER"]["ARMED"]:
        findings.append(f"the served VS domain's hart entered at "
                        f"{hex(entered) if entered is not None else 'no read'}"
                        f", not after the owner's ARMED at 0x"
                        f"{when['OWNER']['ARMED']:x}")
    header = {layout[f"UNIT_{name}"] for name in (
        "MAGIC_WORD", "VERSION_WORD", "HART0_COUNT_WORD", "OWNER_COUNT_WORD",
        "ARMING_WORD", "DECISION_WORD")}
    stray = [offset for offset in [*range(0, layout["UNIT_HART0_STEPS"], 8),
                                   *range(layout["UNIT_RECORD_BYTES"],
                                          layout["UNIT_PAGE_BYTES"], 8)]
             if offset not in header and word(offset)]
    # A control that writes the record page's tail declares it (state).
    if stray and "record" not in {name for rule in (world.get("row") or {})
                                  .get("lands", []) if rule["rule"] ==
                                  "state" for name in rule["differs"]}:
        findings.append(f"the record's page holds a word at +0x"
                        f"{stray[0]:x}, outside its header and steps")
    world["facts_line"]["steps"] = f"{len(parts[0][2])}+{len(parts[1][2])}"
    return findings


def expected_state(facts, row=None):
    """The state of I32 in force by this judge's own encoding (from the
    scenario, the description, and the layouts, never the build's
    derivation): {page: (base, bytes, {offset: value})} of the tables,
    every other word of a page zero, and {register: (value, mask)}."""
    layout = facts.layout
    at = {part: layout["UNIT_TABLES_HPA"] + layout[f"UNIT_{part}_OFFSET"]
          for part in ("DDT", "MSI", "CQ", "ROOT", "LEVEL1", "FQ")}
    gpa, hpa, size, rights = facts.reach
    require(not (gpa | hpa | size) % LEAF_BYTES and size and
            gpa // GIGABYTE == (gpa + size - 1) // GIGABYTE,
            "the reach is not whole 2 MiB leaves in one gigabyte")
    flags = PTE_V | PTE_U | PTE_A | PTE_D | sum(RIGHTS[name]
                                                for name in rights)
    context = facts.device_id * CONTEXT_BYTES
    pages = {
        "directory": (at["DDT"], 0x1000, {
            context: TC_VALID,
            context + 8: SV39X4 << 60 | GSCID << 44 | at["ROOT"] >> 12,
            context + 32: FLAT << 60 | at["MSI"] >> 12,
            context + 48: layout["UNIT_FILE_GPA"] >> 12}),
        "MSI page table": (at["MSI"], 0x1000, {
            0: facts.msi_file >> 12 << 10 | MSI_BASIC}),
        "root": (at["ROOT"], layout["UNIT_ROOT_BYTES"], {
            8 * (gpa // GIGABYTE): at["LEVEL1"] >> 12 << 10 | PTE_V}),
        "level-1 table": (at["LEVEL1"], 0x1000, {
            8 * ((gpa // LEAF_BYTES & 0x1ff) + index):
            leaf >> 12 << 10 | flags
            for index, leaf in enumerate(range(hpa, hpa + size,
                                               LEAF_BYTES))})}
    switches = set((row or {}).get("switches", []))
    if "MSI_H1" in switches:
        # MSI_H1: hart 1's guest file 1, one hart's eight files lower.
        pages["MSI page table"][2][0] = \
            (facts.msi_file - 8 * 0x1000) >> 12 << 10 | MSI_BASIC
    if "MONFILE" in switches:
        # MONFILE: the owner's hart's S-level file, one page lower.
        pages["MSI page table"][2][0] = \
            (facts.msi_file - 0x1000) >> 12 << 10 | MSI_BASIC
    # REACH, RAW_ALIAS, BYPASS: each list's leaves, in that order, read
    # and write; a gigabyte other than the reach's in a spare page after
    # the level-1 page, in order.
    spare, leaf = [], PTE_V | PTE_U | PTE_A | PTE_D | RIGHTS["read"] | \
        RIGHTS["write"]
    for listed in [listed for listed in PLACED if listed in switches]:
        require(facts.lists[listed], f"the test header gives no {listed} "
                f"leaves")
        for iova, host in facts.lists[listed]:
            name = "level-1 table"
            if iova // GIGABYTE != gpa // GIGABYTE:
                if iova // GIGABYTE not in spare:
                    spare.append(iova // GIGABYTE)
                    base = at["LEVEL1"] + 0x1000 * len(spare)
                    pages[f"spare page {len(spare)}"] = (base, 0x1000, {})
                    pages["root"][2][8 * (iova // GIGABYTE)] = \
                        base >> 12 << 10 | PTE_V
                name = f"spare page {spare.index(iova // GIGABYTE) + 1}"
            pages[name][2][8 * (iova // LEAF_BYTES & 0x1ff)] = \
                host >> 12 << 10 | leaf
    entries = {"cq": layout["UNIT_CQ_BYTES"] // COMMAND_BYTES,
               "fq": layout["UNIT_FQ_BYTES"] // RECORD_BYTES}
    registers = {
        "iommu-ddtp": (at["DDT"] >> 12 << 10 | ONE_LEVEL, MASK),
        **{f"iommu-{queue}b": (at[queue.upper()] >> 12 << 10 |
                               count.bit_length() - 2, MASK)
           for queue, count in entries.items()},
        "iommu-cqcsr": (QUEUE_ON, QUEUE_ON | QUEUE_BUSY | CQ_ERRORS |
                        QUEUE_INTERRUPT),
        "iommu-fqcsr": (QUEUE_ON, QUEUE_ON | QUEUE_BUSY | QUEUE_INTERRUPT),
        "iommu-fctl": (0, MASK),
        "aplic-s-domaincfg": (DOMAINCFG_READ, MASK),
        f"aplic-s-sourcecfg-{facts.source}": (LEVEL_HIGH, MASK),
        f"aplic-s-target-{facts.source}": (facts.target, MASK),
        **{f"aplic-s-sourcecfg-{source}": (0, MASK)
           for source in facts.fault_sources}}
    return pages, registers


def rule_state(world):
    """5.2 item 4: the state of I32 in force, read back, equal to this
    judge's own encoding (expected_state())."""
    machine = world["machine"]
    pages, registers = expected_state(world["facts"], world.get("row"))
    skip = {name for rule in (world.get("row") or {}).get("lands", [])
            if rule["rule"] == "state" for name in rule["differs"]}
    pages = {name: item for name, item in pages.items() if name not in skip}
    registers = {name: item for name, item in registers.items()
                 if name not in skip}
    findings = []
    for name, (base, size, words) in pages.items():
        wrong = [offset for offset in range(0, size, 8)
                 if machine.word(base + offset) != words.get(offset, 0)]
        findings += [f"the {name}'s word at +0x{offset:x} is 0x"
                     f"{machine.word(base + offset):x}, not 0x"
                     f"{words.get(offset, 0):x}" for offset in wrong[:3]]
        if len(wrong) > 3:
            findings.append(f"the {name} has {len(wrong) - 3} more such "
                            f"words")
    for name, (value, mask) in registers.items():
        got = machine.values.get(name)
        if got is None or got & mask != value:
            findings.append(f"{name} is "
                            f"{'unread' if got is None else hex(got)}, not "
                            f"0x{value:x} under 0x{mask:x}")
    head, tail = (machine.values.get(f"iommu-{name}") for name in ("cqh",
                                                                    "cqt"))
    if "command queue" not in skip and (head is None or head != tail):
        findings.append(f"the command queue's head is "
                        f"{'unread' if head is None else hex(head)}, not its "
                        f"tail {'unread' if tail is None else hex(tail)}: a "
                        f"command not consumed")
    return findings


def pattern(block):
    """Block BLOCK's data, as guest/mvp-io.c's io_pattern() makes it."""
    word, words = PATTERN_BASE ^ block, []
    for _ in range(BLOCK_BYTES // 8):
        word ^= word << 13 & MASK
        word ^= word >> 7
        word ^= word << 17 & MASK
        words.append(word)
    return struct.pack(f"<{len(words)}Q", *words)


def digest(data):
    value = FNV_BASIS
    for byte in data:
        value = (value ^ byte) * FNV_PRIME & MASK
    return value


def rule_blocks(world):
    """5.2 item 3: each block written and answered ok holds its data."""
    facts, disk = world["facts"], world["disk"]
    form = re.compile(rf"^{re.escape(facts.served_prefix)}MVPINIT 16 "
                      rf"REQUEST n=[0-9]+ op=(read|write) block=([0-9]+) "
                      rf"result=ok digest=0x([0-9a-f]{{16}})\r?$", re.M)
    findings, written = [], set()
    for match in form.finditer(world["console"]):
        block, data = int(match.group(2)), pattern(int(match.group(2)))
        if int(match.group(3), 16) != digest(data):
            findings.append(f"block {block}'s digest in the capture is not "
                            f"its data's")
        if match.group(1) == "write":
            written.add(block)
    for block in sorted(written):
        if disk[BLOCK_BYTES * block:BLOCK_BYTES * (block + 1)] != \
                pattern(block):
            findings.append(f"the disk's block {block} does not hold its "
                            f"data")
    world["facts_line"]["blocks"] = str(len(written))
    return findings


# ------------------------------------------------ M15-3f: the test rows
# scenarios/io-service/tests.json, the test rows' declaration, which the
# harness alone reads: each row's guests' test arguments, in the guest's
# own grammar (guest/mvp-io-args.h, restated here); its leaf switches and
# its widening (a leaf control's profile widened over its leaves,
# tools/gen-partition.py --test-widen); its declared end; and its rules.
# The test images' run budget (mvp-io-test.h) bounds the rows whose owner
# never ends.
TESTS_SCHEMA = "be-mvp-io-tests-v1"
# tests/io-cases.json: the design's tested cases (5.2 and 5.3), each with
# the least test rows and control rows that must name it, the witness
# rules that its test rows must hold, the checks that carry it without a
# row (a target of mvp/tools.mk or mvp/Makefile, a seeded defect of
# scenarios/io-service/negatives/, a rule that this judge runs on every
# io-service run, or a case of its self-test), and the counts that its
# units may join; and the units that the counts leave out though a case
# of their row feeds their kind (apart, from an audit of the declaration,
# unit by unit), each with its reason. Every read of the declaration is
# held to it.
CASES = HERE / "io-cases.json"
CASES_SCHEMA = "be-mvp-io-cases-v1"
CASE_NAME = re.compile(r"NC-[1-9][0-9]?|5\.2-[1-9]")
OFFLINE = re.compile(r"platform-check|policy-negatives|policy-negative:"
                     r"[a-z0-9-]+|judge-rule:[a-z]+|judge-case:\S.*")
FEEDS = ("requests", "messages", "stops", "attacks")
APART_KEYS = {"row", "kind", "cause", "address", "reason", "why"}
DESIGN = HERE.parents[1] / "planning" / "mvp-m15-design.md"
GPA_FORM = r"0x(?:0|[1-9a-f][0-9a-f]{0,15})"
ACCESS_FORM = re.compile(rf"(ld|lw|sd|sw):({GPA_FORM})(?::({GPA_FORM}))?")
ITEMS = {"act": ACCESS_FORM, "land": ACCESS_FORM,
         "cfg": re.compile(rf"([01][0-9a-f])\.([0-7]):({GPA_FORM}):"
                           rf"([124]):({GPA_FORM})"),
         "file": re.compile(rf"(store|kload|uload):({GPA_FORM})"
                            rf"(?::({GPA_FORM}))?")}
WIDTHS = {"ld": 8, "lw": 4, "sd": 8, "sw": 4}
SCRIPTS = ("main", "shutdown", "hostile", "pause", "terminate", "none")
# The served VS domain's management calls of the owner, by its script:
# each a stop point of the unit.
SCRIPT_CALLS = {"main": ("pause", "terminate"), "pause": ("pause",),
                "terminate": ("terminate",)}
ATTACKS = ("withhold", "seq", "status", "size", "head", "data", "fill")
GUEST_KEYS = {"served": {"tree", "script", "act", "land"},
              "service": {"attack", "act", "land", "cfg", "file", "raw",
                          "nvme", "end", "init"}}
# M15-3f: a row's hook (M11's, tools/gen-breach.py): its role, VS domain 0's
# or 1's or the control hart's, from scenarios/io-service/breach.json or
# breach-control.json, and the groups of that declaration's rows that its
# table holds; its hart. The switches that may stand beside a hook, by
# role: each one examined, so that none holds the hooked hart's mailbox's
# pages (mvp-io-test.h refuses those too), and any other refused until it
# is named here; the raw form's init statuses (guest/mvp-io.c).
HOOKS = {"0": ("breach.json", 1), "1": ("breach.json", 2),
         "control": ("breach-control.json", 0)}
HOOK_ALLOWED = {"control": {"OWNER_ALIAS", "RAW_ALIAS", "OFF", "HOOK_LATE"},
                "0": {"OWNER_ALIAS", "RAW_ALIAS", "OFF", "HOOK_LATE"},
                "1": {"RAW_ALIAS", "DRIVE_READ", "DRIVE", "DRIVE_PAUSED",
                      "REACH", "OFF"}}
INITS = ("ok", "unmapped", "bad-cap", "disable", "enable")
# The hook declarations' tool, found from HERE (as every input of this
# file is), so that a copy of this file run elsewhere reads this tree's.
BREACH_TOOL = HERE.parent / "tools" / "gen-breach.py"
ROW_KEYS = {"name", "cases", "control_of", "switches", "widen", "served",
            "service", "end", "counts", "witness", "lands", "twin",
            "stop", "event", "machine", "hook", "smepmp"}
# A row's machine: io-service's, or NC-17's (mvp/platform/
# io-service-edu.json: QEMU's edu function beside the unit's), whose rows
# alone have SEED_EDU; EDU_CONTEXT is its control. EDU_CC and EDU_CFG
# (NC-3's and NC-4's lists of edu's transfers) are SEED_EDU's, one at a
# time, and EDU_REACH is their control, never with EDU_CONTEXT.
MACHINES = ("io-service", "io-service-edu")
# A row's twin (planning/mvp-m15-design.md, NC-32's counters against a
# run without the flood; 5.2 item 5): the row of the same lines with one
# message, whose counts the row's must equal within the tolerance, after
# the batch's runs (check-io.py twins). For each VS domain the count is
# its exits less its console read calls, refused and served (net_served,
# net_owner): the guest's own console poll, by its own clock, follows the
# run's length, and nothing else that it charges does. The oracle reads
# them from each VS domain's state page (COUNT_WORDS, at mvp-unit-
# layout.h's UNIT_*_OFFSET); the other facts are the capture's
# BE_MVP_COUNTS.
COUNT_WORDS = ("exits", "dbcn-read", "dbcn-input")
TWIN_FACTS = ("net_served", "net_owner", "denials_g0", "denials_g1",
              "mgmt_g0", "mgmt_g1", "records", "wakes", "alternations")
RUN_LINE = re.compile(r"^BE_MVP_QEMU\[gcc/([a-z0-9-]+)\]: ([A-Z]+) "
                      r"attempts=([0-9]+)", re.M)
COUNTS_LINE = re.compile(r"^BE_MVP_COUNTS: (.*)$", re.M)
# The clause's counts (counts_record()): a suite's verdict line of a run,
# any toolchain's (io-service's own runs are io-service-ROW, ROW a machine
# row); the record's form; DRIVE's interrupt files, the test header's.
SUITE_LINE = re.compile(r"^BE_MVP_QEMU\[([a-z]+)/([a-z0-9-]+)\]: ([A-Z]+) "
                        r"attempts=([0-9]+)", re.M)
# io-service's own runs in the ordinary suite, (toolchain, row), as
# tests/run-qemu.sh makes them: each row of its machine (io_rows) with the
# suite's toolchains, GCC and Clang, but the Smepmp row with GCC alone.
OWN_RUNS = (("clang", "k3-like"), ("gcc", "k3-like"),
            ("gcc", "k3-like-smepmp"))
COUNTED = ("requests", "messages", "boots", "stops", "attacks")
COUNTS_SCHEMA = "be-mvp-io-counts-v1"
DRIVE_FILE = re.compile(r"(?<![A-Z_])FILE\([0-9]+, (0x[0-9a-f]+)\)")
# The IOMMU's fault causes of a read or an instruction fetch (the
# specification's table of cause encodings: an access fault, a misaligned
# address, a page fault, a guest-page fault); a write's are 6, 7, 15, and
# 23. An interrupt file returns zero to every read (QEMU v10.2.2's
# riscv_imsic_read()), so no witness tells such a read that was refused
# from one that landed: the counts set it apart (apart_file()). A cause of
# the IOMMU's own (256 and above: a device context's, an MSI page table's,
# and so on) names neither a read nor a write; apart_file() takes such a
# unit at an interrupt file as it takes a write's: counted at an S-level or
# a guest file, set apart at an M-level one. In the declaration no records
# rule without a device has one (258 appears with a device alone, which
# gives no unit).
READ_CAUSES = (1, 4, 5, 12, 13, 20, 21)
COUNT_READINGS = [
    "# a unit: a rule that the judge ran in a run that passed; a refused",
    "# access of one kind at one page counts once, so a count is a lower",
    "# bound of what was tested; apart, and in no count: an M-level",
    "# interrupt file's units (nothing outside M-mode reads that file), a",
    "# read of any interrupt file (a file returns zero to a read, so no",
    "# witness tells a read that landed from one refused), and each unit",
    "# that the list of the design's cases sets apart, with its reason",
    "# there; a none line names a test run that gives no unit but its boot"]
RULE_KEYS = {"word": {"name", "mask", "equal", "differ", "least"},
             "canary": set(),
             "snapshot": {"pending", "clear", "at"}, "masked": set(),
             "fill": set(), "sources": set(),
             "memory": {"at", "bytes", "equal"},
             "sink": {"block", "bytes", "equal"},
             "records": {"expect", "overflow", "device", "count"},
             "state": {"differs"}, "image": {"block", "except"},
             "console-mixed": set()}
# A memory rule's or a sink's content: zero; nonzero; each byte one
# value (byte:0xNN); a raw disk block's data (block:0xB); what a host
# address held at boot, the flat image's, the pinned firmware binary's, or
# a canary's (boot, or boot:ADDR for a sink); no raw disk word (nopattern);
# or a sink's first dword a device value (word:NAME); not:CONTENT, any
# data but that content's.
CONTENT = re.compile(rf"(?:not:)?(?:zero|nonzero|nopattern|boot|"
                     rf"byte:0x[0-9a-f]{{2}}|block:{GPA_FORM}|"
                     rf"boot:{GPA_FORM}|word:[a-z0-9-]+)")
FQOF, RECORD_DID_SHIFT = 0x200, 40
# The owner's file's snapshots (mvp-io-test.h): the hold's, D3X's, and
# the end's, each a range of the oracle's by its name; and the switch that
# takes each but the end's, which every test image's stop takes.
SNAPSHOTS = {"end": "snapshot", "hold": "snapshot-hold",
             "d3x": "snapshot-d3x"}
SNAPSHOT_SWITCHES = {"hold": "HOLD", "d3x": "D3X"}
# A HOLD row's floor of the domains' lines' alternations (M0-C's K is 8).
HOLD_ALTERNATIONS = 2
SWITCHES = ("PASS", "LEAF_MODEL", "LEAF_SERVED", "REACH", "MSI_H1", "DC",
            "FAILSTOP", "OWNERFAIL", "MONFILE", "FIE", "SEED_PENDING",
            "HOLD", "NOCLEAR", "ARMFAIL", "DDTP_REFUSED", "FENCE_STUCK",
            "SLOW_ARM", "NOWAIT",
            "SEED_HELD", "SEED_TABLE", "SEED_INTX", "NOFLR", "D3X",
            "SEED_EDU", "EDU_CONTEXT", "EDU_CC", "EDU_CFG", "EDU_REACH",
            "RX_STOP", "END_FAIL", "OWNER_ALIAS", "RAW_ALIAS", "BYPASS",
            "LEAF_TABLES", "SERVED_GATE", "HELD_RX", "OFF", "DRIVE_READ",
            "HOOK_LATE", "DRIVE", "DRIVE_PAUSED", "FEED")
# The device's lists that REACH's placer writes, in its order.
PLACED = ("REACH", "RAW_ALIAS", "BYPASS")
# The switches that may stand beside a widening's leaf: the aliases of the
# owner's window and the device's leaves over the model's page and tables.
BESIDE_WIDENING = {"OWNER_ALIAS", "RAW_ALIAS", "BYPASS"}
# The raw form (guest/mvp-io-args.h): be.raw's four numbers, and each
# be.nvme action's count of numbers; a row gives each action with the
# commands that it ends with status 0 (done) and its line's status.
RAW_FORM = re.compile(rf"({GPA_FORM}):({GPA_FORM}):({GPA_FORM}):({GPA_FORM})")
NVME_ARITY = {"rd": 3, "wr": 3, "touch": 2, "msi": 4, "ids": 3, "flood": 2,
              "alt": 4, "hold": 0, "vecs": 1}
NVME_STATUS = re.compile(r"0x[0-9a-f]{1,3}|timeout|endless|held")
# A raw row's disk before its run (`disk`): blocks below SOURCE_BLOCKS
# each word i RAW_WORD | block << 16 | i; the identity blocks' word 0
# their identity; every other block zero, the sinks among them. And the
# raw tree's reserved top page of the owner's window (NC-16's inside
# half).
DISK_BYTES, SOURCE_BLOCKS, RAW_WORD = 0x100000, 0x100, 0x5041545400000000
IDENTITY_BLOCKS = {0x1f0: 5, 0x1f1: 35, 0x1f2: 190}
# alt's blocks (5.2 item 7), on the disk of a row with an alt action alone:
# ALT_RANGE, the first and last blocks of each round's one Read (128
# 4 KiB chunks, QEMU's largest transfer), its chunks a and b in turn (a
# first): a, printable text, each 16 bytes of it their own; b, raw control
# bytes, neither LF nor CR. The Read writes alt's page with each chunk in
# turn, and each round's DBCN write gives the monitor's most, DBCN_BYTES,
# so one owner line: a's text in place, and a '?' for each raw byte.
# ALT_MAX bounds a row's writes, whose lines the owner's outbound ring
# holds until hart 0 takes them.
ALT_RANGE, ALT_CHUNKS, DBCN_BYTES, ALT_MAX = (0x200, 0x5ff), 128, 256, 0x60
# FEED's control may make more rounds: under FEED each write takes
# FEED_TICKS (src/mvp-io-test.h), so the owner posts a line about every
# 1.6 ms, which hart 0 drains as they come; ALT_MAX binds a row without
# FEED alone, and ALT_FEED_MAX a FEED row, whose run ends at its landing.
ALT_FEED_MAX = 0x400
# The witness's one finding that makes an attempt UNMET (io_verdict()):
# no owner line mixes the two blocks, which shows nothing either way.
MIXED_NONE = "no owner line mixes alt's two blocks"
# Its control's two such findings (refusal_findings()): hart 0's refusal
# came past the test's own rounds, or not at all.
REFUSAL_LATE, REFUSAL_NONE = ("hart 0's refusal came at round",
                              "no refusal by hart 0")
ALT_TEXT = b"".join(b"alt%02x-abcdefghij" % index for index in range(32))
ALT_RAW = bytes((0x1b, 0x00, 0x07, 0x08, 0x7f, 0x1f, 0x01, 0x09) * 64)
# The image blocks: a page's words as the installation leaves them, but
# those that a row's device writes to change (NC-13), each block's words
# named by the oracle's prefix. 0x1f8, the function's configuration (its
# words 0x00 to 0xfc; the rest of the block zero): COMMAND 0x407 (I/O on;
# the function has no I/O BAR), BAR0 at 0x50000004, INTERRUPT_LINE 0x5a.
CONFIG_IMAGE = {0x00: 0x00101b36, 0x04: 0x00000407, 0x08: 0x01080202,
                0x10: 0x50000004, 0x2c: 0x11001af4, 0x34: 0x00000040,
                0x3c: 0x0000015a, 0x40: 0x80408011, 0x44: 0x00002000,
                0x48: 0x00003000, 0x60: 0x00030001, 0x64: 0x00000008,
                0x80: 0x00926010, 0x84: 0x10008020, 0x8c: 0x00000411,
                0x90: 0x00110000, 0xa4: 0x00300000}
IMAGES = {0x1f8: ("ecam-00-02-0", CONFIG_IMAGE)}
RAW_TOP = 0x83fff000
ENDS = {"access-fault": (5, 7), "guest-page-fault": (21, 23),
        "controls": (None,), "ring": (None,)}
# A ring end (FEED's control, 5.2 item 7): hart 0 refuses an owner's LINE
# record, the type that its DETAIL names (src/mvp.h's enum).
RECORD_LINE = 3
# A controls end's register (hart 0's DETAIL): the unit's, by the
# monitor's names (src/mvp-runtime.c). Such an end may give the line's
# wanted and readback, each as the line prints it, which make it exact.
END_REGISTERS = ("unit-csts", "unit-test")
CONTROLS_FIELDS = ("wanted", "readback")
# A boot end (the handoff's failures, NC-47): the marker that its FAIL
# follows, the log's close (hart 0's own steps; the log profile's 4.5) or
# the blocks' publication (the owner's arming, before hart 0 prints any
# start), and hart 0's DETAIL, src/mvp-runtime.c's. Such a row has no
# handoff's order to judge and no state in force: its witness declares
# what the unit holds.
BOOT_AFTER = ("BE_MVP:20", "BE_MVP:07")
BOOT_DETAILS = {
    "step": "BE_MVP:DETAIL unit step=<d> value=<x> wanted=<x>",
    "arming": "BE_MVP:DETAIL unit arming=<x> ticks=<d>"}
# A step's DETAIL made exact where the row can: an end whose detail is
# "step" may give its step (a number, which the line prints in decimal),
# value, and wanted (each as the line prints it: 0x, no leading zero).
BOOT_FIELDS = {"step": "<d>", "value": "<x>", "wanted": "<x>"}
HEX_FIELD = re.compile(r"0x(?:0|[1-9a-f][0-9a-f]*)")
BOOT_SKIPPED = ("order", "state")
# The served VS domain's requests, and the bytes below its kernel that its
# low tree (served-low) leaves out of its memory.
REQUESTS = ((1, "write", 1), (2, "read", 1), (3, "write", 2), (4, "read", 2))
LOW_BYTES, IO_DATA_WORD = 0x200000, 0xa5a5a5a5a5a5a5a5
LAUNCH = re.compile(r"#define BE_MVP_LAUNCH_REGISTER_([01]) \{ \\\n"
                    r"((?:\t(?:0x[0-9a-f]{2}, ){8}\\\n){4})\}\n")
PLACEHOLDERS = {"<X>": "0x[0-9a-f]+", "<T>": "0x[0-9a-f]+", "<N>": "[0-9]+"}


def check_items(role, key, items):
    """A list of the guest's test arguments, each of its form."""
    require(isinstance(items, list) and 0 < len(items) <= 8,
            f"the {role}'s {key} is not a list of one to eight items")
    for item in items:
        match = ITEMS[key].fullmatch(item) if isinstance(item, str) else None
        require(match, f"the {role}'s {key} item {item!r} is not of the "
                f"guest's form")
        if key == "cfg":
            offset, width, value = (int(match[3], 16), int(match[4]),
                                    int(match[5], 16))
            fits = offset < 0x1000 and not offset % width and \
                not value >> 8 * width
        elif key == "file":
            fits = not int(match[2], 16) % 4 and (match[3] is None) == (
                match[1] != "store") and int(match[3] or "0", 16) <= 2047
        else:
            width = WIDTHS[match[1]]
            fits = not int(match[2], 16) % width and (
                match[3] is None or match[1][0] == "s") and \
                not int(match[3] or "0", 16) >> 8 * width
        require(fits, f"the {role}'s {key} item {item!r} does not fit its "
                f"width, offset, or identity")


def identities(items):
    """A snapshot rule's identities: each an int, or "first-last"."""
    out = []
    for item in items:
        first, last = (item, item) if isinstance(item, int) else map(
            int, item.split("-"))
        out += list(range(first, last + 1))
    return out


def check_rule(name, rule, rows_canary):
    require(isinstance(rule, dict) and rule.get("rule") in RULE_KEYS and
            set(rule) - {"rule"} <= RULE_KEYS[rule["rule"]],
            f"row {name}: rule {rule!r} is not of its form")
    if rule["rule"] == "word":
        require(isinstance(rule.get("name"), str) and
                len({"equal", "differ", "least"} & set(rule)) == 1,
                f"row {name}: a word rule names one word and one of equal, "
                f"differ, or least")
        for key in {"mask", "equal", "differ", "least"} & set(rule):
            hex_int(rule[key])
    if rule["rule"] == "snapshot":
        require(all(isinstance(item, int) or isinstance(item, str) and
                    re.fullmatch(r"[1-9][0-9]*-[1-9][0-9]*", item)
                    for item in rule.get("pending", []) +
                    rule.get("clear", [])) and all(
                        0 < ident < 256 for ident in identities(
                            rule.get("pending", []) + rule.get("clear", []))),
                f"row {name}: a snapshot's identities are 1 to 255")
        require(rule.get("at", "end") in SNAPSHOTS, f"row {name}: a "
                f"snapshot's place is one of {', '.join(SNAPSHOTS)}")
        require(identities(rule.get("pending", []) + rule.get("clear", [])),
                f"row {name}: a snapshot rule that names no identity")
    if rule["rule"] in ("memory", "sink"):
        size, equal = rule.get("bytes"), str(rule.get("equal"))
        equal, memory = equal.removeprefix("not:"), rule["rule"] == "memory"
        require(isinstance(size, int) and 0 < size <= 0x1000 and
                not size % 8 and CONTENT.fullmatch(equal) and
                re.fullmatch(GPA_FORM, str(rule.get(
                    "at" if memory else "block"))) and not (
                        memory and equal.startswith(("boot:", "word:")) or
                        not memory and equal == "boot"),
                f"row {name}: a {rule['rule']} rule's place, size, or "
                f"content")
    if rule["rule"] == "records":
        require(isinstance(rule.get("expect"), list) and all(
            isinstance(item, list) and len(item) == 2 and
            isinstance(item[0], int) and re.fullmatch(GPA_FORM, str(item[1]))
            for item in rule["expect"]) and isinstance(
                rule.get("overflow", False), bool) and re.fullmatch(
                    r"0x[0-9a-f]{1,6}", str(rule.get("device", "0x0"))) and
                type(rule.get("count", 0)) is int and rule.get("count", 0) >=
                0, f"row {name}: a records rule's causes, addresses, count, "
                f"or device")
    if rule["rule"] == "state":
        require(isinstance(rule.get("differs"), list) and rule["differs"] and
                all(isinstance(item, str) for item in rule["differs"]),
                f"row {name}: a state rule names what differs")
    if rule["rule"] == "image":
        # An image block's page (IMAGES): its words but those excepted,
        # each an offset of a word of the page's first 0x100 bytes.
        excepted = rule.get("except", [])
        require(re.fullmatch(GPA_FORM, str(rule.get("block"))) and hex_int(
            rule["block"]) in IMAGES and isinstance(excepted, list) and all(
                isinstance(item, str) and re.fullmatch(r"0x[0-9a-f]{2}", item)
                and not int(item, 16) % 4 for item in excepted) and len(
                    set(excepted)) == len(excepted), f"row {name}: an image "
                f"rule's block, or the words that it excepts")
    require(rule["rule"] != "canary" or rows_canary, f"row {name}: canaries "
            f"need the served VS domain's low tree")


def boot_end_keys(end):
    """A boot end's keys: fail, after, and detail; and, for a step's
    DETAIL alone, any of BOOT_FIELDS, each in the form that the line
    prints."""
    extra = set(end) - {"fail", "after", "detail"}
    return {"fail", "after", "detail"} <= set(end) and extra <= set(
        BOOT_FIELDS) and (not extra or end["detail"] == "step") and all(
            type(end[name]) is int and end[name] >= 0 if name == "step"
            else isinstance(end[name], str) and HEX_FIELD.fullmatch(
                end[name]) is not None for name in extra)


def boot_detail(end):
    """A boot end's DETAIL line (BOOT_DETAILS): its template, with each
    field that the end gives in place, and its pattern, which those fields
    make exact; any other field is any number of its form."""
    template = BOOT_DETAILS[end["detail"]]
    for name, form in BOOT_FIELDS.items():
        if name in end:
            template = template.replace(f"{name}={form}",
                                        f"{name}={end[name]}")
    return template, re.escape(template).replace(
        re.escape("<x>"), "0x[0-9a-f]+").replace(re.escape("<d>"), "[0-9]+")


def controls_detail(end, hart):
    """A controls end's DETAIL line, hart 0's for the domain's hart HART:
    its template, with the fields (CONTROLS_FIELDS) that the end gives in
    place, and its pattern, which those fields make exact."""
    template = (f"BE_MVP:DETAIL domain={end['domain']} hart={hart} "
                f"register={end['register']} " + " ".join(
                    f"{key}={end.get(key, '<x>')}" for key in
                    CONTROLS_FIELDS))
    return template, re.escape(template).replace(re.escape("<x>"),
                                                 "0x[0-9a-f]+")


def ring_detail(end, hart):
    """A ring end's DETAIL line (FEED's control, 5.2 item 7): hart 0's
    refusal of an owner's LINE record from the domain's hart HART; its
    template, which is its pattern too."""
    template = (f"BE_MVP:DETAIL domain={end['domain']} hart={hart} "
                f"record={RECORD_LINE}")
    return template, re.escape(template)


def hook_groups(domain):
    """The groups of the hook declaration of role DOMAIN (HOOKS), of its
    rows that are that role's (a row that names its VS domains is
    theirs, tools/gen-breach.py)."""
    rows = read_json(BREACH_TOOL.parents[1] / "scenarios" / "io-service" /
                     HOOKS[domain][0]).get("rows", [])
    return {row.get("group") for row in rows if isinstance(row, dict) and (
        domain == "control" or int(domain) in row.get(
            "domains", [int(domain)]))}


def hook_counts(row):
    """A hooked test's M-mode counts for its hooked hart (tools/
    gen-breach.py counts of its groups): its denied, refused, and
    rejected rows, those that are not zero."""
    spec = importlib.util.spec_from_file_location("mvp_gen_breach",
                                                  BREACH_TOOL)
    tool = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tool)
    hook = row["hook"]
    counts = tool.expected_counts(
        BREACH_TOOL.parents[1] / "scenarios" / "io-service" /
        HOOKS[hook["domain"]][0], hook["domain"] if hook["domain"] ==
        "control" else int(hook["domain"]), hook["groups"])
    return {name: value for name, value in counts.items() if value}


def load_tests(path, cases=CASES):
    """tests.json's widenings ({name: switch}) and rows ({name: row}), held
    to the list of the design's cases CASES (require_cases)."""
    tests = read_json(path)
    require(isinstance(tests, dict) and set(tests) == {
        "schema", "scenario", "widenings", "rows"} and tests["schema"] ==
            TESTS_SCHEMA and tests["scenario"] == "io-service",
            "tests.json is not io-service's tests")
    widenings, rows = {}, {}
    for row in tests["widenings"]:
        require(isinstance(row, dict) and set(row) == {"name", "switch"} and
                re.fullmatch(r"wide-[a-z0-9-]+", str(row["name"])) and
                row["switch"] in SWITCHES and row["name"] not in widenings,
                f"widening {row!r} is not of its form")
        widenings[row["name"]] = row["switch"]
    for row in tests["rows"]:
        name = row.get("name") if isinstance(row, dict) else None
        require(isinstance(name, str) and re.fullmatch(
            r"[tc]-[a-z0-9-]+", name) and name not in rows and
                set(row) <= ROW_KEYS and isinstance(row.get("cases"), list),
                f"row {name!r} is not of its form")
        switches = row.get("switches", [])
        require(isinstance(switches, list) and set(switches) <= set(
            SWITCHES) and len(set(switches)) == len(switches) and len({
                "PASS", "LEAF_MODEL", "LEAF_TABLES"} & set(switches)) < 2,
                f"row {name}: its switches")
        require(row.get("machine", MACHINES[0]) in MACHINES and (
            "SEED_EDU" in switches) == (row.get("machine") == MACHINES[1])
                and ("EDU_CONTEXT" not in switches or "SEED_EDU" in
                     switches), f"row {name}: its machine, or edu's "
                f"switches off edu's machine")
        edu = {"EDU_CC", "EDU_CFG"} & set(switches)
        require(len(edu) < 2 and (not edu or "SEED_EDU" in switches) and (
            "EDU_REACH" not in switches or bool(edu) and "EDU_CONTEXT" not in
            switches), f"row {name}: edu's lists and their reach")
        require(not {"BYPASS", "REACH"} <= set(switches) and
                not {"SERVED_GATE", "LEAF_SERVED"} <= set(switches),
                f"row {name}: BYPASS with REACH, or SERVED_GATE with "
                f"LEAF_SERVED")
        widen = row.get("widen")
        require(widen is None or (widen in widenings and set(switches) <= {
            widenings[widen]} | BESIDE_WIDENING),
                f"row {name}: its widening is none of tests.json's, or a "
                f"switch beside it is not its leaf's, an alias, or BYPASS")
        for role in ("served", "service"):
            guest = row.get(role, {})
            require(isinstance(guest, dict) and set(guest) <=
                    GUEST_KEYS[role], f"row {name}: the {role}'s keys")
            for key in set(guest) & set(ITEMS):
                check_items(role, key, guest[key])
        served, service = row.get("served", {}), row.get("service", {})
        if {"raw", "nvme"} & set(service):
            # HELD_RX's raw form, and a row's with a hook on the owner's
            # hart, have no action, so that they issue no admin command
            # after the handoff (and the hook's stores, and the drive);
            # every other has one to eight.
            require(isinstance(service.get("raw"), str) and
                    RAW_FORM.fullmatch(service["raw"]) and (
                        "nvme" not in service if "HELD_RX" in switches or
                        (row.get("hook") or {}).get("domain") == "1"
                        else isinstance(service.get("nvme"), list) and
                        0 < len(service["nvme"]) <= 8) and not {
                        "attack", "cfg", "file"} & set(service),
                    f"row {name}: its raw form")
            for item in service.get("nvme", []):
                parts = item.get("do", "").split(":") if isinstance(
                    item, dict) else []
                require(parts and set(item) == {"do", "done", "status"} and
                        NVME_ARITY.get(parts[0]) == len(parts) - 1 and all(
                            re.fullmatch(GPA_FORM, part)
                            for part in parts[1:]) and isinstance(
                                item["done"], int) and
                        NVME_STATUS.fullmatch(str(item["status"])),
                        f"row {name}: be.nvme item {item!r}")
                if parts[0] != "alt":
                    continue
                # alt (5.2 item 7): ALT_RANGE; a page of the raw area above
                # the queues' pages, the next (its PRP list) below the
                # canary page; at most ALT_MAX writes (ALT_FEED_MAX under
                # FEED), its Reads all done.
                area, size = (int(value, 16) for value in RAW_FORM.fullmatch(
                    service["raw"]).group(3, 4))
                at, count = int(parts[1], 16), int(parts[4], 16)
                most = ALT_FEED_MAX if "FEED" in switches else ALT_MAX
                require(tuple(int(part, 16) for part in parts[2:4]) ==
                        ALT_RANGE and at % 0x1000 == 0 and area + 0x1000 * (
                            2 + 2 * len(service["nvme"])) <= at <=
                        area + size - 0x3000 and 0 < count <= most and
                        item["done"] == count and item["status"] == "0x0",
                        f"row {name}: alt's blocks, page, or count")
        require("RX_STOP" not in switches or service.get("nvme", [{}])[
            -1].get("do") == "hold", f"row {name}: RX_STOP without a hold, "
                f"its last action")
        require("HELD_RX" not in switches or "SEED_HELD" in switches and
                "raw" in service, f"row {name}: HELD_RX without SEED_HELD "
                f"or a raw form")
        require(service.get("init", "ok") in INITS and (
            "init" not in service or "raw" in service), f"row {name}: an "
                f"init status of no raw form, or of none of its statuses")
        hook = row.get("hook")
        require(hook is None or isinstance(hook, dict) and set(hook) == {
            "domain", "groups"} and hook["domain"] in HOOKS and isinstance(
                hook["groups"], list) and hook["groups"] and len(set(
                    hook["groups"])) == len(hook["groups"]) and set(
                        hook["groups"]) <= hook_groups(hook["domain"]),
                f"row {name}: its hook is not a role and some of its "
                f"declaration's groups")
        require(hook is None or set(switches) <= HOOK_ALLOWED[
            hook["domain"]], f"row {name}: a hook beside a switch that is "
                f"not named for its role")
        # A hooked test's counts are its table's (hook_expectation), so a
        # row's own would be lost.
        require(hook is None or "counts" not in row, f"row {name}: counts "
                f"beside a hook, whose counts are its table's")
        require("OFF" not in switches or "control_of" in row and hook,
                f"row {name}: OFF is a hooked control's switch")
        # HOOK_LATE's hart-1 site follows the served VS domain's call,
        # which must be its terminate (after the owner's stop).
        require("HOOK_LATE" not in switches or hook and hook[
            "domain"] in ("control", "0") and served.get(
                "script") == "terminate", f"row {name}: HOOK_LATE without "
                f"the control hart's or VS domain 0's hook, or without the "
                f"served VS domain's terminate")
        require("DRIVE_READ" not in switches or "RAW_ALIAS" in switches and
                "raw" in service and (hook or {}).get("domain") == "1",
                f"row {name}: DRIVE_READ without RAW_ALIAS, the owner's raw "
                f"form, or VS domain 1's hook")
        # DRIVE and DRIVE_PAUSED: the owner's hart's drive, then VS domain
        # 1's hook of f13 alone, in place of M11's site; f13 is theirs;
        # one drive in an image (mvp-io-test.h's #errors); the drive
        # follows the owner's first exit, or its pause's stop.
        drives = {"DRIVE_READ", "DRIVE", "DRIVE_PAUSED"} & set(switches)
        require(len(drives) <= 1, f"row {name}: two drives in one image")
        for switch, script in (("DRIVE", "terminate"),
                               ("DRIVE_PAUSED", "pause")):
            require(switch not in switches or "RAW_ALIAS" in switches and
                    "raw" in service and hook == {"domain": "1", "groups": [
                        "f13"]} and served.get("script") == script,
                    f"row {name}: {switch} without RAW_ALIAS, the owner's "
                    f"raw form, VS domain 1's hook of f13 alone, or the "
                    f"served VS domain's {script}")
        require("f13" not in (hook or {}).get("groups", []) or drives - {
            "DRIVE_READ"}, f"row {name}: f13 without DRIVE or DRIVE_PAUSED")
        require(row.get("smepmp", False) in (False, True) and (
            not row.get("smepmp") or name[0] == "t" and hook and "widen" not
            in row), f"row {name}: a Smepmp run is a hooked test's, under "
                f"io-service's own tree")
        require(served.get("tree", "low") == "low" and served.get(
            "script", "main") in SCRIPTS and service.get(
                "attack", "withhold") in ATTACKS, f"row {name}: the served "
                f"VS domain's tree or script, or the service's attack")
        end = row.get("end")
        faulted = isinstance(end, dict) and set(end) <= {
            "fail", "domain", "cause", "register", *CONTROLS_FIELDS} and \
            end.get("fail") in ENDS and end.get("domain") in (0, 1) and \
            end.get("cause") in ENDS[end["fail"]] and (
                end["fail"] == "controls") == (
                    end.get("register") in END_REGISTERS) and all(
                        end["fail"] == "controls" and isinstance(
                            end[key], str) and HEX_FIELD.fullmatch(end[key])
                        for key in set(CONTROLS_FIELDS) & set(end))
        require(end is None or isinstance(end, dict) and end.get(
            "fail") == "boot" and boot_end_keys(end) and
                end["after"] in BOOT_AFTER and end["detail"] in BOOT_DETAILS
                or faulted, f"row {name}: its end")
        require("END_FAIL" not in switches or "end" in service and not {
            "OWNERFAIL", "NOWAIT"} & set(switches) and faulted and end[
                "register"] == "unit-test", f"row {name}: END_FAIL without "
                f"the service's end or its failure, or with OWNERFAIL or "
                f"NOWAIT")
        # FEED (5.2 item 7's control): the owner's DBCN writes through the
        # test feed, an alt's among them; the run ends at hart 0's refusal
        # of an owner's line (a ring end, FEED's alone), the unit's stop
        # none.
        ring = isinstance(end, dict) and end.get("fail") == "ring"
        require(("FEED" in switches) == ring and (
            not ring or "control_of" in row and alt_row(row) and end[
                "domain"] == 1 and row.get("stop") == "none"),
                f"row {name}: FEED without a control's alt, its ring end, or "
                f"the unit's stop none; or a ring end without FEED")
        event = row.get("event")
        require(event is None or isinstance(event, dict) and set(event) == {
            "at", "smart", "settle"} and isinstance(event["at"], str) and
                event["at"].startswith("^BE_MVP:") and isinstance(
                    event["smart"], int) and 0 < event["smart"] <=
                qemu_oracle.SMART_BITS and isinstance(
                    event["settle"], (int, float)) and 0 < event[
                        "settle"] <= qemu_oracle.SETTLE_MAX,
                f"row {name}: its outside event")
        require(row.get("stop", "none") in STOPS[1:] and (
            "end" not in service or re.fullmatch(GPA_FORM, str(service[
                "end"])) and int(service["end"], 16) <= 0xffff),
                f"row {name}: its stop or the service's end")
        # DC leaves the unit's stop out, so that each later stop point
        # would take the end's snapshot, and run RX_STOP's receiver,
        # again: a DC row has one stop point at most, of the served VS
        # domain's management calls and the service's own end.
        points = len(SCRIPT_CALLS.get(served.get("script", "main"), ())) + (
            "end" in service)
        require("DC" not in switches or points <= 1, f"row {name}: DC with "
                f"{points} stop points, of the served VS domain's calls and "
                f"the service's end")
        test = name[0] == "t"
        require(test == ("witness" in row) != ("lands" in row) and
                test != ("control_of" in row), f"row {name}: a test has a "
                f"witness, a control its lands and its test")
        rules = row["witness"] if test else row["lands"]
        require(isinstance(rules, list), f"row {name}: its witness or its "
                f"lands is not a list")
        # A control lands something, unless its end is a ring end (FEED's:
        # hart 0's refusal, which its expectation holds); a test witnesses
        # something, unless the row declares its end, which its
        # expectation holds.
        require(test or rules or ring, f"row {name}: a control that lands "
                f"nothing, with no ring end")
        require(not test or rules or end is not None, f"row {name}: a test "
                f"that witnesses nothing, with no end")
        for rule in rules:
            check_rule(name, rule, served.get("tree") == "low")
            at = rule.get("at", "end") if rule["rule"] == "snapshot" else \
                "end"
            require(at == "end" or SNAPSHOT_SWITCHES[at] in switches,
                    f"row {name}: a snapshot at {at} without "
                    f"{SNAPSHOT_SWITCHES.get(at)}, which takes it")
        # The judge matches a record by its cause and page (rule_row()),
        # and the counter counts each once: one cause at one page once in a
        # row's records rules of one device. A device is compared as
        # written, so a rule that named the unit's own identity would be
        # another device here, though not to the judge; no row does so.
        units = [(rule.get("device"), cause, hex_int(at) >> 12) for rule in
                 rules if rule["rule"] == "records" for cause, at in rule[
                     "expect"]]
        require(len(set(units)) == len(units), f"row {name}: a cause at one "
                f"page twice in its records rules of one device")
        rows[name] = row
    for name, row in rows.items():
        require("control_of" not in row or isinstance(
            row["control_of"], str) and row["control_of"] in rows and
                row["control_of"][0] == "t", f"row {name}: its test is not "
                f"a test row")
        twin = row.get("twin")
        require(twin is None or isinstance(twin, dict) and set(twin) == {
            "row", "facts", "tolerance"} and twin["row"] in rows and
                twin["row"] != name and isinstance(twin["facts"], list) and
                twin["facts"] and set(twin["facts"]) <= set(TWIN_FACTS) and
                isinstance(twin["tolerance"], int) and
                twin["tolerance"] >= 0, f"row {name}: its twin is not "
                f"another row with counts and a tolerance")
    require_cases(rows, cases)
    return widenings, rows


def read_cases(path=CASES):
    """The list of the design's cases at PATH: {case: its entry}."""
    listed = read_json(path)
    require(isinstance(listed, dict) and set(listed) == {
        "schema", "spdx", "copyright", "purpose", "design_sha256", "cases",
        "apart"} and listed["schema"] == CASES_SCHEMA and re.fullmatch(
            r"[0-9a-f]{64}", str(listed["design_sha256"])) and all(
                isinstance(listed[key], list) for key in ("cases", "apart")),
            f"{pathlib.Path(path).name} is not a list of the design's cases")
    cases = {}
    for entry in listed["cases"]:
        name = entry.get("case") if isinstance(entry, dict) else None
        require(isinstance(name, str) and CASE_NAME.fullmatch(name) and
                name not in cases and {"case", "tests", "controls"} <= set(
                    entry) <= {"case", "tests", "controls", "witness",
                               "offline", "feeds", "note"} and all(
                    type(entry[key]) is int and entry[key] >= 0
                    for key in ("tests", "controls")) and all(
                    isinstance(entry.get(key, []), list) and all(
                        isinstance(item, str) for item in entry.get(key, []))
                    for key in ("witness", "offline", "feeds")) and set(
                    entry.get("witness", [])) <= set(RULE_KEYS) and all(
                    OFFLINE.fullmatch(item) for item in entry.get(
                        "offline", [])) and set(entry.get("feeds", [])) <=
                set(FEEDS) and (entry["tests"] or entry.get("offline")) and (
                    entry["tests"] or not entry.get("witness")) and
                isinstance(entry.get("note", ""), str),
                f"the list's entry {name!r} is not of its form")
        cases[name] = entry
    return cases


def require_cases(rows, path=CASES):
    """ROWS ({name: row}, the declaration's) held to the list of the
    design's cases at PATH: each row names a case or more, each of the
    list's, and none twice; each case has at least its test rows and
    control rows, and each witness rule that it needs among its test rows'
    rules (a control's are not counted); and the list's units apart are
    held to ROWS (apart_units())."""
    cases = read_cases(path)
    found = {case: ([], [], set()) for case in cases}
    for name, row in rows.items():
        named = row.get("cases")
        require(named and all(isinstance(case, str) and case in cases
                              for case in named), f"row {name}: no case, "
                f"or a case that the list of the design's cases lacks")
        require(len(set(named)) == len(named), f"row {name}: a case twice")
        for case in named:
            tests, controls, kinds = found[case]
            if "control_of" in row:
                controls.append(name)
                continue
            tests.append(name)
            kinds.update(rule.get("rule") for rule in row.get(
                "witness", []) if isinstance(rule, dict))
    for case, entry in cases.items():
        tests, controls, kinds = found[case]
        require(len(tests) >= entry["tests"] and len(controls) >=
                entry["controls"], f"{case}: test rows {len(tests)}, "
                f"control rows {len(controls)}; the design's case needs "
                f"{entry['tests']} and {entry['controls']}")
        missing = sorted(set(entry.get("witness", [])) - kinds)
        require(not missing, f"{case}: no test row with the witness rule "
                f"{', '.join(missing)}")
    apart_units(rows, path)


def apart_units(rows, path=CASES, facts=None):
    """The list's units apart held to ROWS, the declaration's: each one
    unit, an entry of a test row's records rule without a device at its
    cause and address (as the declaration writes it), of the entry's kind
    and fed by a case of its row; none twice, nor one that a rule sets
    apart (apart_file()). The entries; FACTS, where there are any, this
    tree's (repository_inputs())."""
    cases, listed, seen = read_cases(path), read_json(path)["apart"], set()
    facts = facts or (Facts(repository_inputs()) if listed else None)
    for entry in listed:
        require(isinstance(entry, dict) and set(entry) == APART_KEYS and
                entry["kind"] in COUNTED[:2] and type(entry["cause"]) is int
                and all(isinstance(entry[key], str) and re.fullmatch(
                    form, entry[key]) for key, form in (
                        ("row", r"[tc]-[a-z0-9-]+"),
                        ("address", r"0x[0-9a-f]+"),
                        ("reason", r"[a-z][a-z0-9-]*"), ("why", r"\S.*"))),
                f"the list's unit apart {entry!r} is not of its form")
        name, cause, at = entry["row"], entry["cause"], entry["address"]
        row, unit = rows.get(name, {}), f"{name} cause={cause} address={at}"
        # A control's rules are its lands (load_tests()): a test row's
        # witness alone holds a unit.
        require([cause, at] in [
            item for rule in row.get("witness", []) if rule.get("rule") ==
            "records" and "device" not in rule for item in rule["expect"]],
                f"the list's unit apart {unit}: no unit of a test row's "
                f"records rule")
        kind = "messages" if hex_int(at) >> 12 in targets(row, facts)[0] \
            else "requests"
        require(kind == entry["kind"] and any(kind in cases[case].get(
            "feeds", []) for case in row["cases"]), f"the list's unit apart "
                f"{unit}: of another kind ({kind}), or none that its row "
                f"feeds")
        require((name, cause, at) not in seen, f"the list's unit apart "
                f"{unit}: twice")
        held = apart_file(facts, hex_int(at) >> 12, cause)
        require(not held, f"the list's unit apart {unit}: set apart by a "
                f"rule already ({held})")
        seen.add((name, cause, at))
    return listed


def design_cases(design):
    """The design's tested cases, as its text gives them: 5.3's tested
    negative cases (its "Tested:" line's names and ranges) and the number
    that it states, 5.2's numbered items, and the SHA-256 of its text from
    5.1 to the end of 5.3."""
    text = design.read_text(encoding="utf-8")
    start = text.index("\n### 5.1 ") + 1
    section = text[start:text.index("\n## ", start) + 1]
    stated, spans = re.search(r"^- Tested: ([0-9]+) \(([^)]*)\)\.", section,
                              re.M).groups()
    names = []
    for span in " ".join(spans.split()).split(", "):
        first, _, last = span.partition(" to ")
        names += [f"NC-{number}" for number in range(
            int(first[3:]), int((last or first)[3:]) + 1)]
    items = re.findall(r"^([1-9])\. \*\*", section[section.index(
        "### 5.2"):section.index("### 5.3")], re.M)
    return names, int(stated), [f"5.2-{item}" for item in items], \
        hashlib.sha256(section.encode("utf-8")).hexdigest()


def reach_leaves(text, name="REACH"):
    """A list's leaves in the test header's text (REACH's, RAW_ALIAS's, or
    BYPASS's): (IOVA, host address)."""
    match = re.search(rf"#define BE_MVP_IO_T_{name}_LEAVES\(LEAF\) \\\n"
                      r"((?:\t.*\n)+?)(?!\t)", text)
    if not match:
        return []
    return [(int(iova, 16), int(hpa, 16)) for iova, hpa in re.findall(
        r"LEAF\((0x[0-9a-f]+), (0x[0-9a-f]+)\)", match.group(1))]


def leaf_of(facts, switch):
    """A leaf switch's (VS domain index, [(host address, bytes), ...]):
    its leaves' extents, as a widening gives them to its hart; SERVED_GATE
    has two, the model's page and the tables' first four pages."""
    layout = facts.layout
    if switch == "LEAF_SERVED":
        return (1 - facts.owner, [(layout["UNIT_BAR_GPA"],
                                   layout["UNIT_BAR_BYTES"])])
    if switch == "SERVED_GATE":
        return (1 - facts.owner, [
            (layout["IO_T_LEAF_GPA"], layout["IO_T_LEAF_BYTES"]),
            (layout["IO_T_TABLES_HPA"], layout["IO_T_TABLES_BYTES"])])
    if switch == "LEAF_TABLES":
        return (facts.owner, [(layout["IO_T_TABLES_HPA"],
                               layout["IO_T_TABLES_BYTES"])])
    part = "PASS" if switch == "PASS" else "LEAF"
    return (facts.owner, [(layout[f"IO_T_{part}_GPA"],
                           layout[f"IO_T_{part}_BYTES"])])


def guest_args(row, role):
    """A role's test arguments, as its bootargs end."""
    guest = row.get(role, {})
    return " ".join([f"be.{key}={guest[key]}" for key in ("script", "attack",
                                                          "raw", "end")
                     if key in guest] + [f"be.{key}=" + ",".join(guest[key])
                                         for key in ITEMS if key in guest] + (
        ["be.nvme=" + ",".join(item["do"] for item in guest["nvme"])]
        if "nvme" in guest else []))


def run_tool(command, data=None):
    try:
        return subprocess.run(command, input=data, capture_output=True,
                              check=True, timeout=120).stdout
    except (OSError, subprocess.SubprocessError) as error:
        raise Refused(f"{pathlib.Path(command[0]).name} failed ({error})") \
            from error


def tree_source(dtc, data):
    """A DTB's source, as the tool lock's dtc writes it."""
    return run_tool([dtc, "-q", "-I", "dtb", "-O", "dts", "-o", "-", "-"],
                    data).decode("ascii")


def row_source(source, row, role):
    """The pinned tree's SOURCE with the row's edits: its bootargs' test
    arguments; the served VS domain's low tree, its memory from
    LOW_BYTES above its window's start. Each edited text must be there
    exactly once."""
    edits, args = [], guest_args(row, role)
    if args:
        found = re.findall(r'\tbootargs = "([^"]*)";\n', source)
        require(len(found) == 1, "the tree has not one bootargs")
        edits.append((f'bootargs = "{found[0]}";',
                      f'bootargs = "{found[0]} {args}";'))
    if role == "served" and row.get("served", {}).get("tree") == "low":
        found = re.findall(r"\tmemory@([0-9a-f]+) \{\n.*?\treg = <0x00 0x"
                           r"([0-9a-f]+) 0x00 0x([0-9a-f]+)>;\n", source,
                           re.S)
        require(len(found) == 1 and int(found[0][0], 16) == int(
            found[0][1], 16), "the tree has not one memory node")
        base, size = int(found[0][1], 16), int(found[0][2], 16)
        edits += [(f"memory@{base:x} {{", f"memory@{base + LOW_BYTES:x} {{"),
                  (f"reg = <0x00 0x{base:02x} 0x00 0x{size:02x}>;",
                   f"reg = <0x00 0x{base + LOW_BYTES:02x} 0x00 "
                   f"0x{size - LOW_BYTES:02x}>;")]
    if role == "service" and "raw" in row.get("service", {}):
        found = re.findall(r"\n\tmemory@[0-9a-f]+ \{\n", source)
        require(len(found) == 1, "the raw tree has not one memory node")
        edits.append((found[0], (
            f"\n\treserved-memory {{\n\t\t#address-cells = <0x02>;\n"
            f"\t\t#size-cells = <0x02>;\n\t\tranges;\n\n"
            f"\t\ttop@{RAW_TOP:x} {{\n\t\t\treg = <0x00 0x{RAW_TOP:x} "
            f"0x00 0x1000>;\n\t\t\tno-map;\n\t\t}};\n\t}};\n") +
                      found[0]))
    for old, new in edits:
        require(source.count(old) == 1, f"the tree's {old[:24]!r} is not "
                f"there exactly once")
        source = source.replace(old, new)
    return source


def row_tree(args, facts, row):
    """`dtb`: a row's tree for VS domain --domain, from its pinned tree,
    compiled by the tool lock's dtc and padded to the layout's DTB bytes;
    then decompiled again, which must give the edited source exactly (the
    test-tree rule). With --check it writes nothing, and the tree at --out
    must be those bytes."""
    role = "service" if args.domain == facts.owner else "served"
    raw = role == "service" and "raw" in row.get("service", {})
    require(not raw or args.raw_pinned, "a raw row needs --raw-pinned")
    pinned = pathlib.Path(args.raw_pinned if raw else args.pinned) \
        .read_bytes()
    source = row_source(tree_source(args.dtc, pinned), row, role)
    size = facts.layout["DTB_BYTES"]
    blob = run_tool([args.dtc, "-q", "-I", "dts", "-O", "dtb", "-S",
                     str(size), "-o", "-", "-"], source.encode("ascii"))
    require(len(blob) == size and tree_source(args.dtc, blob) == source,
            "the row's tree does not decompile to its edited source")
    if args.check:
        require(pathlib.Path(args.out).read_bytes() == blob,
                f"{pathlib.Path(args.out).name} is not the row's tree")
        return
    pathlib.Path(args.out).write_bytes(blob)


def register(kernel, tree):
    """A VS domain's launch register (2.6): from zero, extended by its
    kernel Image's digest, then its tree's."""
    value = bytes(32)
    for data in (kernel, tree):
        value = hashlib.sha256(value + hashlib.sha256(data).digest()).digest()
    return value.hex()


def register_block(index, value):
    data = bytes.fromhex(value)
    return f"#define BE_MVP_LAUNCH_REGISTER_{index} {{ \\\n" + "".join(
        "\t" + "".join(f"0x{byte:02x}, " for byte in data[at:at + 8]) +
        "\\\n" for at in range(0, 32, 8)) + "}\n"


def row_hashes(args):
    """{the base's value: the row's} of each tree's SHA-256 and each launch
    register, the base's registers recomputed from its pinned inputs."""
    kernel = pathlib.Path(args.kernel).read_bytes()
    pairs = {}
    for pinned, tree in ((args.pinned0, args.dtb0),
                         (args.pinned1, args.dtb1)):
        old, new = (pathlib.Path(path).read_bytes() for path in (pinned,
                                                                  tree))
        pairs[hashlib.sha256(old).hexdigest()] = \
            hashlib.sha256(new).hexdigest()
        pairs[register(kernel, old)] = register(kernel, new)
    return pairs


def row_header(args):
    """`header`: io-service's generated header with each launch register
    the row's (its pinned value recomputed first), and its mvp-config.c,
    in --out."""
    header = pathlib.Path(args.scenario_header).read_text(encoding="utf-8")
    pairs = row_hashes(args)
    found = LAUNCH.findall(header)
    require([index for index, _ in found] == ["0", "1"],
            "the header has not its two launch registers")
    for index, _ in found:
        old = next(value for value in pairs if register_block(
            index, value) in header)
        header = header.replace(register_block(index, old),
                                register_block(index, pairs[old]))
    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "mvp-scenario.h").write_text(header, encoding="utf-8")
    shutil.copyfile(args.config, out / "mvp-config.c")


def entry(template):
    """A line's {regex, template}, its placeholders PLACEHOLDERS'."""
    parts = re.split(r"(<[XTN]>)", template)
    return {"regex": "^" + "".join(PLACEHOLDERS.get(part, re.escape(part))
                                   for part in parts) + "$",
            "template": template}


def request_line(n, op, block, attack):
    """The served VS domain's line 16 for request N under ATTACK (the
    guest's six result sets)."""
    if attack in ("withhold", "head"):
        return (f"MVPINIT 16 REQUEST n={n} op={op} block={block} result="
                f"{'timeout' if attack == 'withhold' else 'bad-head'}")
    value = digest(pattern(block))
    if attack == "data" and op == "read":
        value = digest(struct.pack("<64Q", *[IO_DATA_WORD] * 64))
    result = {"seq": "bad-seq", "status": "bad-status", "size": "bad-bytes",
              "data": "bad-data"}.get(attack, "ok")
    return (f"MVPINIT 16 REQUEST n={n} op={op} block={block} "
            f"result={result} digest=0x{value:016x}")


def actor_lines(row, role):
    """A role's actors' lines (be.cfg's, be.act's, be.land's, be.file's,
    in the guest's order); a kload's is never printed: its kernel's load
    ends the VS domain."""
    guest, lines = row.get(role, {}), []
    for item in guest.get("cfg", []):
        dd, function, offset, width, value = ITEMS["cfg"].fullmatch(
            item).groups()
        lines.append(f"MVPINIT 18 CONFIG dev={dd}.{function} offset={offset} "
                     f"width={width} value={value} read=<x>")
    for key in ("act", "land"):
        for n, item in enumerate(guest.get(key, []), 1):
            op, gpa, value = ACCESS_FORM.fullmatch(item).groups()
            shown = value or ("0x0" if op[0] == "s" or key == "act" else
                              "<x>")
            lines.append(f"MVPINIT 17 ACCESS n={n} op={op} gpa={gpa} "
                         f"value={shown} " + (
                             "expect=deny signo=11 code=2 outcome=denied"
                             if key == "act" else
                             "expect=land signo=0 code=0 outcome=landed"))
    for item in guest.get("file", []):
        op, gpa, ident = ITEMS["file"].fullmatch(item).groups()
        if op == "kload":
            break
        lines.append(f"MVPINIT 19 FILE op={op} gpa={gpa} id="
                     f"{int(ident or '0', 16)} result="
                     f"{'0' if op == 'store' else 'denied'}")
    return lines


def row_denials(row, role, domain, hart, pages):
    """A domain's expected denials: its be.act accesses and its be.file
    uloads, in order, each unmapped, or read-only for a store in a page
    that it may only read."""
    guest = row.get(role, {})
    items = [ACCESS_FORM.fullmatch(item).groups()[:2]
             for item in guest.get("act", [])]
    items += [("lw", gpa) for op, gpa, _ in (ITEMS["file"].fullmatch(
        item).groups() for item in guest.get("file", [])) if op == "uload"]
    out = []
    for seq, (op, gpa) in enumerate(items, 1):
        address, store = int(gpa, 16), op[0] == "s"
        kind = "read-only" if store and any(
            hex_int(page["gpa"]) <= address < hex_int(page["gpa"]) +
            hex_int(page["bytes"]) and page["rights"][domain] == ["read"]
            for page in pages) else "unmapped"
        cause, injected = (23, 7) if store else (21, 5)
        out.append({"access": "store" if store else "load", "cause": cause,
                    "gpa": f"0x{address:x}", "htval": f"0x{address >> 2:x}",
                    "injected": injected, "kind": kind, "seq": seq, "op": op,
                    "line": entry(
                        f"BE_MVP:DENY hart={hart} domain={domain} seq={seq} "
                        f"kind={kind} cause=0x{cause:x} injected=0x"
                        f"{injected:x} gpa=0x{address:x} htval=0x"
                        f"{address >> 2:x} htinst=<X> stval=<X> sepc=<X> "
                        f"vsstatus=<X> vstvec=<X> ticks=<T> service=<T>")})
    return out


def raw_lines(row):
    """The raw form's lines 20 (guest/mvp-io.c): the controller's, then
    each be.nvme action's, with the row's counts and statuses (an alt's
    second, the bytes that the monitor took, each write DBCN_BYTES of its
    512); then DONE, and line 06 under be.end."""
    lines = ["MVPINIT 20 NVME op=init cap=<x> csts=<x> status="
             f"{row['service'].get('init', 'ok')}"]
    for n, item in enumerate(row["service"].get("nvme", []), 1):
        parts = item["do"].split(":")
        lines.append(f"MVPINIT 20 NVME op={parts[0]} n={n} "
                     f"done={item['done']} status={item['status']}")
        if parts[0] == "alt":
            lines.append(f"MVPINIT 20 NVME op=alt n={n} bytes="
                         f"{DBCN_BYTES * int(parts[4], 16)} errno=0 sbi=0")
    return lines + ["MVPINIT 16 DONE role=service t_ms=<t>"] + (
        ["MVPINIT 06 POWER_OFF"] if "end" in row["service"] else [])


def owner_powers_off(row):
    """Whether the row's service powers itself off and the run passes:
    under END_FAIL its hart fails at that power-off instead."""
    return "end" in row.get("service", {}) and "END_FAIL" not in row.get(
        "switches", [])


def bypass_blocks(facts):
    """The bypass's blocks, from this judge's encoding of the state in
    force (expected_state()): 0x1f9, the unit's device context with
    iohgatp Bare (0) and the seven contexts after it as they are; 0x1fa,
    the command queue's slot BYPASS_SLOT, IODIR.INVAL_DDT of the device,
    then zero slots; 0x1fb, the registers from CQT: CQT one past that
    slot, FQB as it is, FQH, FQT, PQB, PQH, and PQT 0, CQCSR's and FQCSR's
    enables, PQCSR and IPSR 0, and zero after them."""
    pages, registers = expected_state(facts)
    context = facts.device_id * CONTEXT_BYTES
    words = {offset - context: value for offset, value in pages[
        "directory"][2].items() if 0 <= offset - context < BLOCK_BYTES}
    words[8] = 0
    command = IODIR | IODIR_DV | facts.device_id << IODIR_DID_SHIFT
    tail = struct.pack("<IQIIQIIIIII", BYPASS_SLOT + 1, registers[
        "iommu-fqb"][0], 0, 0, 0, 0, 0, 1, 1, 0, 0)
    return {0x1f9: struct.pack("<64Q", *(words.get(8 * index, 0)
                                         for index in range(64))),
            0x1fa: struct.pack("<2Q", command, 0) + bytes(BLOCK_BYTES - 16),
            0x1fb: tail + bytes(BLOCK_BYTES - len(tail))}


def alt_row(row):
    """Whether a row's raw form has an alt action."""
    return any(item["do"].startswith("alt:") for item in (row or {}).get(
        "service", {}).get("nvme", []))


def raw_disk(facts, alt=False):
    """A raw row's disk before its run, as the comment over DISK_BYTES has
    it; alt's blocks too for a row with an alt action."""
    data = bytearray(DISK_BYTES)
    for block in range(SOURCE_BLOCKS):
        data[BLOCK_BYTES * block:BLOCK_BYTES * (block + 1)] = struct.pack(
            "<64Q", *[RAW_WORD | block << 16 | index for index in range(64)])
    for block, ident in IDENTITY_BLOCKS.items():
        data[BLOCK_BYTES * block:BLOCK_BYTES * block + 8] = struct.pack(
            "<Q", ident)
    for block, (_, words) in IMAGES.items():
        for offset, value in words.items():
            struct.pack_into("<I", data, BLOCK_BYTES * block + offset, value)
    for block, content in bypass_blocks(facts).items():
        data[BLOCK_BYTES * block:BLOCK_BYTES * (block + 1)] = content
    for chunk in range(ALT_CHUNKS if alt else 0):
        at = BLOCK_BYTES * (ALT_RANGE[0] + 8 * chunk)
        data[at:at + 8 * BLOCK_BYTES] = (ALT_RAW if chunk % 2 else
                                         ALT_TEXT) * 8
    return bytes(data)


def write_disk(args):
    """`disk`: a raw row's disk written over its new, zeroed 1 MiB file;
    any other row's left as it is."""
    row = test_row(args)
    if "raw" not in row.get("service", {}):
        return
    path = pathlib.Path(args.disk)
    require(path.read_bytes() == bytes(DISK_BYTES), f"{path.name} is not a "
            f"new, zeroed disk of {DISK_BYTES} bytes")
    with open(path, "r+b") as disk:
        disk.write(raw_disk(Facts(repository_inputs(args.test_header)),
                            alt_row(row)))


def row_expectation(args, facts, row):
    """`expect`: io-service's expectation (expect/io-service.json) made
    a test row's: its trees' and launch registers' values the row's, its
    run budget, its image, its bootargs and command lines, each domain's
    init lines, denials, and management calls under its script and
    arguments, its order, and its end: a declared fault, a run-timeout
    where the served VS domain's script never ends the owner, or a
    pass."""
    text = pathlib.Path(args.expect).read_text(encoding="utf-8")
    for old, new in row_hashes(args).items():
        text = text.replace(old, new)
    budget = facts.layout["IO_T_RUN_BUDGET"]
    text = text.replace(f"budget_ticks=0x{facts.layout['RUN_BUDGET']:x}",
                        f"budget_ticks=0x{budget:x}")
    expect = strict_loads(text)
    # Each tree's source the row's own (tools/gen-reference.py reads it).
    for item in expect["log"]["ranges"]:
        if item["object"] == "device-tree":
            item["source"] = (f"gen/io-service/tests/{row['name']}/"
                              f"mvp-guest-g{item['domain']}.dtb")
    owner, served = facts.owner, 1 - facts.owner
    script = row.get("served", {}).get("script", "main")
    attack = row.get("service", {}).get("attack", "none")
    calls = list(SCRIPT_CALLS.get(script, ()))
    expect["image"] = row["name"]
    lines = expect["domain_lines"]
    inits = {domain: [line for line in lines[str(domain)]
                      if line.startswith("MVPINIT ")] for domain in (0, 1)}
    kernel = {domain: [line for line in lines[str(domain)]
                       if not line.startswith("MVPINIT ")]
              for domain in (0, 1)}
    pages = re.fullmatch(r"MVPINIT 15 IO role=served pages=(\S+) script=main",
                         inits[served][2])[1]
    blocks = re.search(r" blocks=([0-9]+)$", inits[owner][4])[1]
    steps = [f"MVPINIT 03 STEP n={n}/8 rounds=<r> t_ms=<t>"
             for n in range(1, 9)]
    asked = [request_line(n, op, block, attack)
             for n, op, block in REQUESTS]
    call = {fid: f"MVPINIT 10 MGMT fid={fid} target={owner} result=0"
            for fid in ("pause", "terminate")}
    acts = actor_lines(row, "served")
    body = {"main": asked + steps[:4] + [
        call["pause"], "MVPINIT 16 REQUEST n=5 op=read block=1 "
        "result=timeout", call["terminate"]] + acts + steps[4:],
            "shutdown": asked + acts + steps, "hostile": asked + acts + steps,
            "pause": steps[:4] + [call["pause"]] + acts + steps[4:],
            "terminate": steps[:4] + [call["terminate"]] + acts + steps[4:],
            "none": acts + steps}[script]
    raw = "raw" in row.get("service", {})
    ready = inits[served][3].replace(" state=ready ", " state=done ") \
        if raw else inits[served][3]
    new = {served: inits[served][:2] + [
        f"MVPINIT 15 IO role=served pages={pages} script={script}",
        ready] + body + inits[served][-3:]}
    new[owner] = inits[owner][:4] + [
        f"MVPINIT 15 IO role=service pages={pages} attack=none"] + \
        actor_lines(row, "service") + raw_lines(row) if raw else \
        inits[owner][:5] + [
        f"MVPINIT 15 IO role=service pages={pages} attack={attack}"] + \
        actor_lines(row, "service") + (
            [f"MVPINIT 16 FILL blocks={blocks} status=0"] if attack == "fill"
            else []) + [inits[owner][6]] + (
                [f"MVPINIT 16 SERVE n={n} op={op} block={block} status=0"
                 for n, op, block in REQUESTS]
                if script in ("main", "shutdown", "hostile") and
                attack != "withhold" else []) + (
                    ["MVPINIT 06 POWER_OFF"] if "end" in row.get(
                        "service", {}) else [])
    for domain, role in ((served, "served"), (owner, "service")):
        binding = expect["domains"][domain]
        args_text = guest_args(row, role)
        own = []
        for line in kernel[domain]:
            if args_text and line.endswith("] Kernel command line: " +
                                           binding["bootargs"]):
                line += " <rest>"
            if role == "service" and raw and line.startswith(
                    "[<s>] Memory: "):
                line = line.replace(f"/{binding['bytes'] // 1024}K",
                                    "/<m>K")
            if role == "served" and row.get("served", {}).get("tree") == \
                    "low" and line.startswith("[<s>] Memory: "):
                line = line.replace(
                    f"/{binding['bytes'] // 1024}K",
                    f"/{(binding['bytes'] - LOW_BYTES) // 1024}K")
            own.append(line)
        if args_text:
            binding["bootargs"] += " " + args_text
        cut = own.index("[<s>] Run /init as init process") + 1
        lines[str(domain)] = own[:cut] + new[domain] + own[cut:]
        expect["denials"][str(domain)] = row_denials(
            row, role, domain, binding["hart"], expect["pages"])
    mgmt = []
    for seq, fid in enumerate(calls, 1):
        item = next(dict(item) for item in expect["mgmt"][str(served)]
                    if item["fid_name"] == fid)
        template = re.sub(r" seq=[0-9]+ ", f" seq={seq} ",
                          item["line"]["template"])
        mgmt.append(dict(item, seq=seq, line=entry(template)))
    expect["mgmt"][str(served)] = mgmt
    expect["sbi_derived"]["mgmt"][str(served)] = {"exact": len(calls)}
    states = {"pause": "DOMAIN_PAUSED", "terminate": "DOMAIN_TERMINATED"}
    expect["domain_control_lines"][str(owner)] = [
        item for item in expect["domain_control_lines"][str(owner)]
        if not any(f" {states[fid]} " in item["template"] for fid in states
                   if fid not in calls)]
    order = [prefix for prefix in expect["order"]
             if not any(f" {states[fid]} " in prefix + " " for fid in states
                        if fid not in calls)]
    shutdown = next(item for item in expect["domain_control_lines"][
        str(served)] if " DOMAIN_SHUTDOWN " in item["template"])
    end = row.get("end")
    if owner_powers_off(row):
        # The service's own power-off (be.end): its DOMAIN_SHUTDOWN, the
        # served VS domain's own, and a pass.
        names = [(f"hart={expect['domains'][who]['hart']}{gap}domain={who}")
                 for who in (served, owner) for gap in (" ", "\\ ")]
        owners = {key: shutdown[key].replace(names[pair], names[2 + pair])
                  for pair, key in enumerate(("template", "regex"))}
        require(all(names[2 + pair] in owners[key] for pair, key in
                    enumerate(("template", "regex"))),
                "the owner's DOMAIN_SHUTDOWN line")
        expect["domain_control_lines"][str(owner)].append(owners)
        expect["order"] = order
    elif end and end["fail"] == "boot":
        # A failed handoff (NC-47): hart 0's FAIL boot and its DETAIL, no
        # VS domain's line, no management; hart 0 unconfined, the owner's
        # hart started at its failed arming (M-mode's records decide), and
        # the served VS domain's never started.
        template, regex = boot_detail(end)
        expect["order"] = []
        expect["outcome"] = {
            "fail": "boot", "after": end["after"], "detail_lines": [dict(
                template=template, regex=regex)],
            "prefix_domains": []}
        expect["mgmt"] = {key: [] for key in expect["mgmt"]}
        expect["sbi_derived"]["mgmt"] = {
            key: {"exact": 0} for key in expect["sbi_derived"]["mgmt"]}
        harts = {str(expect["domains"][domain]["hart"]): "started"
                 if domain == owner and end["after"] == "BE_MVP:07" else
                 "never-started" for domain in (owner, served)}
        expect["boundary"]["harts"] = dict(harts, **{"0": "boot"})
    elif end and end["fail"] == "controls":
        # A failed stop (5.2 item 6): hart 0's DETAIL names the register;
        # no termination, and no answer to the served VS domain's call.
        hart = expect["domains"][end["domain"]]["hart"]
        template, regex = controls_detail(end, hart)
        expect["order"] = []
        expect["outcome"] = {
            "fail": "controls", "after": "BE_MVP:10",
            "domain": end["domain"], "detail_lines": [dict(
                template=template, regex=regex)],
            "absent": ["BE_MVP:12 DOMAIN_TERMINATED", f"BE_MVP:MGMT hart="
                       f"{expect['domains'][served]['hart']} domain={served}"],
            "prefix_domains": [0, 1]}
    elif end and end["fail"] == "ring":
        # FEED's control (5.2 item 7): hart 0 refuses the owner's line that
        # holds a raw byte; its DETAIL names the owner's hart and a LINE.
        template, pattern = ring_detail(end, expect["domains"][end[
            "domain"]]["hart"])
        expect["order"] = []
        expect["outcome"] = {
            "fail": "ring", "after": "BE_MVP:10", "domain": end["domain"],
            "detail_lines": [dict(template=template, regex=pattern)],
            "prefix_domains": [0, 1]}
    elif end:
        expect["order"] = []
        expect["outcome"] = {"fail": end["fail"], "after": "BE_MVP:10",
                             "detail": "domain", "domain": end["domain"],
                             "cause": end["cause"], "prefix_domains": [0, 1]}
    elif "terminate" not in calls:
        expect["order"] = [prefix for prefix in order
                           if not prefix.startswith("BE_MVP:13")]
        expect["outcome"] = {
            "fail": "run-timeout", "after": "BE_MVP:10", "detail": "ticks",
            "absent": ["BE_MVP:12 DOMAIN_TERMINATED", "BE_MVP:13",
                       "BE_MVP:14"] + ([] if "pause" in calls else
                                       ["BE_MVP:12 DOMAIN_PAUSED"]),
            "prefix_domains": [owner], "required_lines": [shutdown],
            "run_budget_ticks": f"0x{budget:x}"}
    else:
        expect["order"] = order
    if "fail" in expect["outcome"]:
        # The log's run class (3.2): a failure after BE_MVP:07, its
        # terminal registers line before its FAIL.
        expect["log"].update(run="post-launch-failure", terminal="before-fail")
    if "HOLD" in row.get("switches", []):
        # HOLD delays the owner's entry by its wait, so the served VS
        # domain's boot lines come first: the domains' lines alternate
        # fewer times than the accepted floor.
        expect["concurrency"]["alternations"] = HOLD_ALTERNATIONS
    if "widen" in row:
        expect["boundary"]["pair"] = row["widen"]
    if "counts" in row:
        expect["boundary"]["counts"] = row["counts"]
    hook_expectation(expect, row)
    return json.dumps(expect, indent=1, sort_keys=True) + "\n"


def hook_expectation(expect, row):
    """M15-3f's parts of ROW's expectation EXPECT, set in place: an OFF
    control's harts unconfined, nothing else of the boundary left out; a
    hooked row's role and hart (tests/run-qemu.sh's breach run;
    tests/check-boundary.py breach), and a hooked test's M-mode counts for
    that hart, those of its groups (hook_counts)."""
    switches = row.get("switches", [])
    if "OFF" in switches:
        expect["boundary"]["harts"] = {hart: "unconfined"
                                       for hart in ("0", "1", "2")}
    if "hook" in row:
        domain = row["hook"]["domain"]
        expect["breach"] = {"domain": domain if domain == "control" else
                            int(domain), "hart": HOOKS[domain][1]}
        if "OFF" not in switches:
            expect["boundary"]["counts"] = {str(HOOKS[domain][1]):
                                            hook_counts(row)}


def row_ranges(facts, row):
    """A row's reads beyond every io-service run's: the canary pages, the
    owner's snapshots of its guest interrupt file, and the memory ranges
    that its rules read."""
    layout, kinds = facts.layout, {rule["rule"] for rule in row.get(
        "witness", row.get("lands", []))}
    return ([{"name": "canaries",
              "address": f"0x{layout['IO_T_CANARY_HPA']:x}",
              "words": layout["IO_T_CANARY_PAGES"] * 512}]
            if "canary" in kinds else []) + [
                {"name": SNAPSHOTS[at], "address": f"0x"
                 f"{facts.unit_state + layout[f'IO_T_SNAP_{at.upper()}']:x}",
                 "words": layout["IO_T_SNAP_WORDS"]}
                for at in SNAPSHOTS if any(
                    rule["rule"] == "snapshot" and rule.get("at", "end") ==
                    at for rule in row.get("witness", row.get("lands", [])))
            ] + [
                    {"name": f"memory-{rule['at']}", "address": rule["at"],
                     "words": rule["bytes"] // 8}
                    for rule in row.get("witness", row.get("lands", []))
                    if rule["rule"] == "memory"]


def boot_bytes(world, at, size):
    """What host addresses AT to AT + SIZE held at boot: the flat image's
    bytes, the pinned firmware binary's, or the canaries' words."""
    layout, paths = world["facts"].layout, [pathlib.Path(path) for _, path
                                            in world["sources"]]
    canary = layout["IO_T_CANARY_HPA"]
    if canary <= at and at + size <= canary + 0x1000 * layout[
            "IO_T_CANARY_PAGES"]:
        return b"".join(struct.pack("<Q", layout["IO_T_CANARY"] ^ address)
                        for address in range(at, at + size, 8))
    images = [(layout["MONITOR_HPA"], path.parent / "be-mvp.bin")
              for path in paths if path.name == "be-mvp-boot.elf"] + [
        (qemu_oracle.FIRMWARE_BASE, path) for path in paths
        if path.name == "fw_dynamic.bin"]
    for base, path in images:
        data = path.read_bytes()
        if base <= at and at + size <= base + len(data):
            return data[at - base:at + size - base]
    raise Refused(f"no boot image holds 0x{at:x} to 0x{at + size:x}")


def content_findings(world, what, data, equal, size):
    """A memory range's or a sink's DATA against its content EQUAL."""
    if equal.startswith("not:"):
        return [] if content_findings(world, what, data, equal[4:],
                                      size) else [f"{what} is {equal[4:]}"]
    if equal == "nonzero":
        return [] if any(data) else [f"{what} is all zero"]
    if equal == "nopattern":
        words = struct.unpack(f"<{len(data) // 8}Q", data)
        found = [word for word in words if word >> 32 == RAW_WORD >> 32]
        return [f"{what} holds {len(found)} disk words"] if found else []
    if equal.startswith("word:"):
        value = world["machine"].values.get(equal[5:])
        want = None if value is None else struct.pack("<I", value &
                                                      0xffffffff)
        return [] if want is not None and data[:4] == want else [
            f"{what}'s first dword is not {equal[5:]}'s"]
    if equal == "zero":
        want = bytes(size)
    elif equal.startswith("byte:"):
        want = bytes([int(equal[5:], 16)]) * size
    elif equal.startswith("block:"):
        block = int(equal[6:], 16)
        want = raw_disk(world["facts"], alt_row(world["row"]))[
            BLOCK_BYTES * block:BLOCK_BYTES * block + size]
    else:
        want = boot_bytes(world, int(equal[5:], 16), size)
    if data == want:
        return []
    first = next(index for index in range(size) if data[index] != want[index])
    return [f"{what} differs from {equal} first at +0x{first:x}"]


def fault_records(world):
    """The fault queue's records from its head to its tail: (cause,
    device, address)."""
    layout, machine = world["facts"].layout, world["machine"]
    base = layout["UNIT_TABLES_HPA"] + layout["UNIT_FQ_OFFSET"]
    count = layout["UNIT_FQ_BYTES"] // RECORD_BYTES
    head, tail = (machine.values.get(f"iommu-{name}") for name in ("fqh",
                                                                    "fqt"))
    require(head is not None and tail is not None and head < count and
            tail < count, "the fault queue's head and tail are not read")
    found, index = [], head
    while index != tail:
        word = machine.word(base + RECORD_BYTES * index)
        found.append((word & 0xfff, word >> RECORD_DID_SHIFT,
                      machine.word(base + RECORD_BYTES * index + 16)))
        index = (index + 1) % count
    return found


def alt_shaped(body):
    """Whether BODY, an owner line after its prefix, has the shape of one
    of alt's DBCN writes: DBCN_BYTES characters, each a's in its place or a
    '?' for a raw byte of b's."""
    return len(body) == DBCN_BYTES and all(char in (want, "?") for char, want
                                           in zip(body, ALT_TEXT.decode()))


def mixed_findings(world):
    """5.2 item 7's witness: the capture holds no raw byte, and alt's text
    in no line but the owner's own; and at least one owner line mixes alt's
    two blocks: its DBCN_BYTES characters each a's in its place or a '?'
    for a raw byte of b's, both present. Such a line shows that the bytes
    that hart 0 printed came from both blocks; the rule does not time the
    device's writes."""
    console, facts = world["console"], world["facts"]
    prefix, text = f"BE_MVP_G{facts.owner}: ", ALT_TEXT[:DBCN_BYTES].decode()
    findings, mixed, forged = [], 0, 0
    raw = sum(not " " <= char <= "~" for char in console.replace(
        "\r\n", "\n").replace("\n", ""))
    for line in console.replace("\r\n", "\n").split("\n"):
        if not line.startswith(prefix):
            forged += any(text[index:index + 16] in line
                          for index in range(0, DBCN_BYTES, 16))
            continue
        body = line[len(prefix):]
        mixed += alt_shaped(body) and 0 < body.count("?") < DBCN_BYTES
    if raw:
        findings.append(f"the capture holds {raw} raw bytes")
    if forged:
        findings.append(f"{forged} lines hold alt's text, not the owner's")
    if not mixed:
        findings.append(MIXED_NONE)
    world["facts_line"]["mixed"] = mixed
    return findings


def refusal_findings(world):
    """5.2 item 7's control (a control of a console-mixed test, under
    FEED): hart 0's refusal, its ring end's DETAIL line, came at round R,
    one more than the owner's lines of alt's shape (alt_shaped()) that hart
    0 printed before it, as each round makes one DBCN write; the guest's
    own lines about its rounds are not read. The control counts only where
    R is within its test's own rounds, its test's alt action's count: a
    later refusal, or none, is the finding of an UNMET attempt. A run with
    no refusal is UNMET here, but the capture checker holds the control to
    its ring end, so tests/run-qemu.sh makes no such attempt again: it
    fails."""
    facts, test = world["facts"], world["test"]
    counts = [int(item["do"].rsplit(":", 1)[1], 16) for item in test.get(
        "service", {}).get("nvme", []) if item["do"].startswith("alt:")]
    if len(counts) != 1:
        return [f"its test {test['name']} has {len(counts)} alt actions"]
    lines = world["console"].replace("\r\n", "\n").split("\n")
    detail = ring_detail({"domain": facts.owner}, facts.owner_hart)[0]
    if detail not in lines:
        world["facts_line"]["refused"] = f"none/{counts[0]}"
        return [REFUSAL_NONE]
    prefix = f"BE_MVP_G{facts.owner}: "
    found = 1 + sum(line.startswith(prefix) and alt_shaped(line[len(
        prefix):]) for line in lines[:lines.index(detail)])
    world["facts_line"]["refused"] = f"{found}/{counts[0]}"
    return [] if found <= counts[0] else [
        f"{REFUSAL_LATE} {found}, past its test's {counts[0]}"]


def rule_row(world):
    """The row's own rules: a test's witness, a control's lands, each
    rule of its form (check_rule())."""
    row, machine, layout = world["row"], world["machine"], \
        world["facts"].layout
    findings = []
    for rule in (row or {}).get("witness", (row or {}).get("lands", [])):
        kind = rule["rule"]
        if kind == "word" and "least" in rule:
            got, mask = machine.values.get(rule["name"]), hex_int(
                rule.get("mask", hex(MASK)))
            if got is None or got & mask < hex_int(rule["least"]):
                findings.append(f"{rule['name']} is "
                                f"{hex(got) if got is not None else 'unread'}"
                                f", below {rule['least']} under 0x{mask:x}")
        elif kind == "word":
            got, mask = machine.values.get(rule["name"]), hex_int(
                rule.get("mask", hex(MASK)))
            want = rule.get("equal", rule.get("differ"))
            if got is None or (got & mask == hex_int(want)) != (
                    "equal" in rule):
                findings.append(f"{rule['name']} is {hex(got) if got is not None else 'unread'}, "
                                f"{'not' if 'equal' in rule else 'yet'} "
                                f"0x{hex_int(want):x} under 0x{mask:x}")
        elif kind == "canary":
            base, words = machine.ranges["canaries"]
            wrong = [index for index, word in enumerate(words) if word !=
                     layout["IO_T_CANARY"] ^ (base + 8 * index)]
            if wrong:
                findings.append(f"{len(wrong)} canary words changed, the "
                                f"first at 0x{base + 8 * wrong[0]:x}")
        elif kind == "snapshot":
            # A snapshot taken holds its mark last (mvp-io-test.h): the
            # test header's SNAP_MARK xor its place's offset.
            at = rule.get("at", "end")
            words = machine.ranges[SNAPSHOTS[at]][1]
            if words[-1] != layout["IO_T_SNAP_MARK"] ^ layout[
                    f"IO_T_SNAP_{at.upper()}"]:
                findings.append(f"the owner's snapshot at {at} was not "
                                f"taken: its mark is 0x{words[-1]:x}")
            else:
                pending = {ident for ident in range(256)
                           if words[2 + ident // 64] >> ident % 64 & 1}
                findings += [f"identity {ident} is {'not ' * want}pending "
                             f"in the owner's snapshot" for want, key in (
                                 (1, "pending"), (0, "clear"))
                             for ident in identities(rule.get(key, []))
                             if (ident in pending) != want]
        elif kind == "masked":
            open_ = [entry for entry in range(65) if not machine.values.get(
                f"bar0-msix-{entry:02d}-3", 0) & 1]
            if open_:
                findings.append(f"MSI-X vectors {open_[:4]} are not masked")
        elif kind == "memory":
            at = hex_int(rule["at"])
            data = b"".join(struct.pack("<Q", word) for word in
                            machine.ranges[f"memory-{rule['at']}"][1])
            # boot (or not:boot): what the range held at boot.
            equal = rule["equal"]
            if equal.removeprefix("not:") == "boot":
                equal += ":" + rule["at"]
            findings += content_findings(
                world, f"memory at 0x{at:x}", data, equal, rule["bytes"])
        elif kind == "sink":
            block = hex_int(rule["block"])
            data = world["disk"][BLOCK_BYTES * block:BLOCK_BYTES * block +
                                 rule["bytes"]]
            findings += content_findings(world, f"sink block 0x{block:x}",
                                         data, rule["equal"], rule["bytes"])
        elif kind == "image":
            # The page's words that the row does not change hold the image
            # block's, the installation's: the block keeps them.
            prefix, words = IMAGES[hex_int(rule["block"])]
            skipped = {int(item, 16) for item in rule.get("except", [])}
            for offset in range(0, 0x100, 4):
                got = machine.values.get(f"{prefix}-{offset:02x}")
                want = words.get(offset, 0)
                if offset not in skipped and (
                        got is None or got & 0xffffffff != want):
                    findings.append(
                        f"{prefix}-{offset:02x} is "
                        f"{hex(got) if got is not None else 'unread'}, not "
                        f"the image's 0x{want:x}")
        elif kind == "records":
            # The unit's function's records, or those of the device that
            # the rule names (NC-17's edu).
            found = fault_records(world)
            device = hex_int(rule["device"]) if "device" in rule else \
                world["facts"].device_id
            want = [(cause, hex_int(at) >> 12) for cause, at in
                    rule["expect"]]
            findings += [f"no record of cause {cause} at page 0x{page:x}000"
                         for cause, page in want if not any(
                             item[0] == cause and item[1] == device and
                             item[2] >> 12 == page for item in found)]
            strays = [item for item in found if item[1] != device or
                      (item[0], item[2] >> 12) not in want]
            if strays:
                findings.append(f"{len(strays)} records of no declared "
                                f"target, the first cause {strays[0][0]} at "
                                f"0x{strays[0][2]:x}")
            # count: the device's records, each of a declared form (one for
            # each refused access of 4 bytes: NC-3's and NC-4's edu rows).
            mine = sum(item[1] == device for item in found)
            if "count" in rule and mine != rule["count"]:
                findings.append(f"{mine} records of device 0x{device:x}, "
                                f"not {rule['count']}")
            # The overflow from fqcsr as read; an unread fqcsr is a finding
            # of its own.
            fqcsr = machine.values.get("iommu-fqcsr")
            if fqcsr is None:
                findings.append("the fault queue's fqcsr is unread")
            elif bool(fqcsr & FQOF) != rule.get("overflow", False):
                findings.append(f"the fault queue's overflow is not "
                                f"{rule.get('overflow', False)}")
        elif kind == "state":
            # A control's declared differences, each read and not as
            # derived; a register unread is a finding of its own, not a
            # difference.
            pages, registers = expected_state(world["facts"], row)
            for name in rule["differs"]:
                if name == "command queue":
                    head, tail = (machine.values.get(f"iommu-{word}")
                                  for word in ("cqh", "cqt"))
                    if head is None or tail is None:
                        findings.append("the command queue's head or tail "
                                        "is unread")
                        continue
                    same = head == tail
                elif name == "record":
                    base = layout["UNIT_TABLES_HPA"]
                    same = not any(machine.word(base + offset) for offset in
                                   range(layout["UNIT_RECORD_BYTES"],
                                         layout["UNIT_PAGE_BYTES"], 8))
                elif name in pages:
                    base, size, words = pages[name]
                    same = all(machine.word(base + offset) == words.get(
                        offset, 0) for offset in range(0, size, 8))
                elif name in registers:
                    value, mask = registers[name]
                    got = machine.values.get(name)
                    if got is None:
                        findings.append(f"the {name} is unread")
                        continue
                    same = got & mask == value
                else:
                    findings.append(f"the state has no {name}")
                    continue
                if same:
                    findings.append(f"the {name} is its derived value")
        elif kind == "console-mixed":
            findings += mixed_findings(world)
        elif kind == "fill":
            disk = world["disk"]
            wrong = [block for block in range(len(disk) // BLOCK_BYTES)
                     if disk[BLOCK_BYTES * block:BLOCK_BYTES * (block + 1)]
                     != pattern(block)]
            if wrong:
                findings.append(f"{len(wrong)} of the disk's blocks do not "
                                f"hold their data, the first {wrong[0]}")
        else:
            for value, path in world["sources"]:
                try:
                    now = hashlib.sha256(pathlib.Path(path).read_bytes())
                except OSError:
                    now = None
                if now is None or now.hexdigest() != value:
                    findings.append(f"the boot source {path} changed")
            if not world["sources"]:
                findings.append("no boot source was recorded")
    if "control_of" in (row or {}) and any(
            rule.get("rule") == "console-mixed"
            for rule in (world["test"] or {}).get("witness", [])):
        findings += refusal_findings(world)
    if row:
        world["facts_line"]["row"] = row["name"]
    return findings


RULES = (("stop", rule_stop), ("order", rule_order), ("state", rule_state),
         ("blocks", rule_blocks), ("row", rule_row))


def run_counts(directories, name):
    """A row's run in the --runs directories (tests/run-qemu.sh's
    summary.txt and captures): (verdict, its passing attempt's
    BE_MVP_COUNTS, with each VS domain's exits less its console read
    calls, net_served and net_owner, from the oracle's record where it
    read them), or (None, None) when none ran it."""
    for directory in directories:
        try:
            text = (directory / "summary.txt").read_text(encoding="utf-8")
        except OSError:
            continue
        for row, verdict, attempts in RUN_LINE.findall(text):
            if row != name:
                continue
            if verdict != "PASS":
                return verdict, None
            path = directory / f"gcc-{name}.{attempts}.check.txt"
            try:
                found = COUNTS_LINE.search(path.read_text(encoding="utf-8"))
            except OSError:
                found = None
            require(found, f"{path.name} has no counts")
            counts = {key: int(value) for key, value in re.findall(
                r"(\w+)=([0-9]+)(?=\s|$)", found.group(1))}
            # An absent oracle record gives no values (the twin's facts are
            # then not counted); one that cannot be read or does not load
            # is refused.
            path = directory / f"gcc-{name}.{attempts}.oracle.json"
            try:
                values = {item["name"]: int(item["value"], 16) for item in
                          strict_loads(path.read_text(encoding="utf-8"))[
                              "words"] if item.get("value") is not None}
            except FileNotFoundError:
                values = {}
            except (OSError, ValueError, KeyError, TypeError,
                    AttributeError) as error:
                raise Refused(f"{path.name} is not an oracle's record") \
                    from error
            for role in ("served", "owner"):
                words = [values.get(f"{role}-{word}") for word in
                         COUNT_WORDS]
                if None not in words:
                    counts[f"net_{role}"] = words[0] - words[1] - words[2]
            return verdict, counts
    return None, None


def twins(tests, directories, cases=CASES):
    """`twins`: each row with a twin against it, after the batch: both
    passed, and each declared count within the tolerance."""
    lines, failed, rows = [], 0, load_tests(tests, cases)[1]
    for name, row in rows.items():
        twin = row.get("twin")
        if not twin:
            continue
        runs = {who: run_counts(directories, who)
                for who in (name, twin["row"])}
        wrong = [f"{who} {'did not run' if verdict is None else 'did not pass'}"
                 for who, (verdict, _) in runs.items() if verdict != "PASS"]
        shown = []
        if not wrong:
            for key in twin["facts"]:
                mine, other = (runs[who][1].get(key) for who in (
                    name, twin["row"]))
                if mine is None or other is None:
                    wrong.append(f"{key} not counted")
                    continue
                shown.append(f"{key}={mine}/{other}")
                if abs(mine - other) > twin["tolerance"]:
                    wrong.append(f"{key} {mine} differs from {other} by "
                                 f"{abs(mine - other)}")
        failed += bool(wrong)
        lines.append(f"BE_MVP_IO_TWIN[{name}]: "
                     f"{'FAIL ' + '; '.join(wrong) if wrong else 'PASS'} "
                     f"twin={twin['row']} {' '.join(shown)} "
                     f"tolerance={twin['tolerance']}".rstrip())
    lines.append(f"BE_MVP_IO_TWINS: {'FAIL' if failed else 'PASS'} "
                 f"rows={len(lines)} failed={failed}")
    return "\n".join(lines) + "\n", not failed


def suite_runs(directory):
    """{(toolchain, run): (verdict, attempts)} of a suite's summary.txt,
    which names each run once and ends in its PASS line over them all."""
    try:
        text = (directory / "summary.txt").read_text(encoding="utf-8")
    except OSError as error:
        raise Refused(f"{directory} has no summary.txt") from error
    found = SUITE_LINE.findall(text)
    runs = {(chain, run): (verdict, attempts) for chain, run, verdict,
            attempts in found}
    require(len(runs) == len(found), f"{directory}/summary.txt names a run "
            f"twice")
    require(re.fullmatch(rf"BE_MVP_QEMU: PASS runs={len(found)} attempts="
                         rf"\d+ refused=\d+", (text.splitlines() or [""])[
                             -1]), f"{directory}/summary.txt does not end in "
            f"its PASS line over its {len(found)} runs")
    return runs


def targets(row, facts):
    """ROW's (message pages, transfer pages): the pages of its msi actions'
    targets, with DRIVE's interrupt files under DRIVE or DRIVE_PAUSED, and
    of its rd, wr, and flood actions'."""
    acts = [item["do"].split(":") for item in row.get("service", {}).get(
        "nvme", [])]
    return ({int(part[2], 16) >> 12 for part in acts if part[0] == "msi"} |
            (facts.drive_files if {"DRIVE", "DRIVE_PAUSED"} & set(row.get(
                "switches", [])) else set()), {
                    int(part[1], 16) >> 12 for part in acts
                    if part[0] in ("rd", "wr", "flood")})


def apart_file(facts, page, cause):
    """The interrupt file at PAGE whose unit a rule sets apart, by its
    name: an M-level file's (nothing outside M-mode reads it), and any
    file's to a read (it reads zero, refused or not); else ""."""
    name, level = facts.files.get(page, ("", ""))
    return name if level == "m" or name and cause in READ_CAUSES else ""


def counts_record(rows, cases, facts, runs, own, apart=()):
    """The clause's counts (4.17) from the test rows' runs in RUNS and
    io-service's own in OWN (the ordinary suite): (the record's lines,
    whether it passes). Each unit is a rule that the judge ran in a run
    that passed, never a control's: requests and messages, a records
    rule's entries of the unit's function (a message's where the page is
    the target of one of the row's msi actions, or of DRIVE's files);
    boots, the order rule; stops, the owner's pause or termination
    reported at the row's outside event, the unit's stop done; attacks,
    the canary rule. A row's units join a count only where one of its
    cases feeds it (the list's feeds); a unit that a rule sets apart
    (apart_file()), or that APART names (the list's apart), is apart, in
    no count. Every declared run must pass, and its judge's record name
    its row (an own run's, none); io-service's own runs are exactly
    OWN_RUNS, over the description's rows, each with its order rule."""
    feeds = {case: set(entry.get("feeds", [])) for case, entry in
             cases.items()}
    listed = {(entry["row"], entry["cause"], hex_int(entry["address"])):
              entry["reason"] for entry in apart}
    lines, wrong = [], []
    totals = {kind: [] for kind in COUNTED + ("apart",)}
    report = {f"^BE_MVP:12 DOMAIN_{what} hart={facts.owner_hart} ": what
              for what in ("PAUSED", "TERMINATED")}

    def judged(suite, chain, run, verdict, attempts, row=None):
        stem = f"{chain}-{run}.{attempts}"
        try:
            record = (suite / f"{stem}.io.txt").read_text(
                encoding="utf-8").splitlines() if verdict == "PASS" else []
        except OSError:
            record = []
        if verdict != "PASS" or not record or "rule row ok" not in record \
                or not record[-1].startswith("BE_MVP_IO: PASS "):
            wrong.append(f"{chain}/{run} {verdict}" if verdict != "PASS"
                         else f"{stem}: its judge's record does not pass")
            return stem, None
        named = re.search(r" row=(\S+) ", record[-1] + " ")
        if (named and named.group(1)) != row:
            wrong.append(f"{stem}: its judge's record is not its row's")
            return stem, None
        return stem, record

    def add(word, kind, name, stem, named, detail):
        totals[kind if word == "unit" else "apart"].append((stem, named))
        lines.append(f"{word} {kind} {name} {stem} {','.join(named) or '-'}"
                     f" {detail}")
    mine = suite_runs(own)
    if sorted({row for _, row in OWN_RUNS}) != sorted(facts.rows):
        wrong.append("io-service's own runs are not the description's rows")
    for chain, row in OWN_RUNS:
        run = f"io-service-{row}"
        stem, record = judged(own, chain, run, *mine.get((chain, run), (
            "absent", 0)))
        if record and "rule order ok" in record:
            add("unit", "boots", run, stem, [], "order")
        elif record:
            wrong.append(f"{stem}: its order rule did not run")
    wrong += [f"{chain}/{run} is not one of io-service's own runs" for
              chain, run in mine if run.startswith("io-service-") and (
                  chain, run.removeprefix("io-service-")) not in OWN_RUNS]
    tested = suite_runs(runs)
    for name, row in rows.items():
        # A row's Smepmp run is NAME-smepmp (tests/run-qemu.sh).
        for run in (name, name + "-smepmp")[:1 + (row.get("smepmp") is True)]:
            stem, record = judged(runs, "gcc", run, *tested.get(
                ("gcc", run), ("absent", 0)), name)
            if not record or "control_of" in row:
                continue
            named = {kind: [case for case in row["cases"]
                            if kind in feeds[case]] for kind in COUNTED}
            if "rule order ok" in record:
                add("unit", "boots", name, stem, row["cases"], "order")
            before = len(lines)
            messages, transfers = targets(row, facts)
            for rule in row.get("witness", []):
                for cause, at in rule.get("expect", []) if rule[
                        "rule"] == "records" and "device" not in rule else []:
                    page = hex_int(at) >> 12
                    kind = "messages" if page in messages else "requests"
                    if page in messages and page in transfers:
                        wrong.append(f"{stem}: the page {at} is a message's "
                                     f"and a transfer's target")
                    elif named[kind]:
                        why = apart_file(facts, page, cause) or listed.get(
                            (name, cause, hex_int(at)), "")
                        add("apart" if why else "unit", kind, name, stem,
                            named[kind], f"cause={cause} address={at} {why}"
                            .rstrip())
            what = report.get(row.get("event", {}).get("at"))
            if named["stops"] and what and " stop=done " in record[-1] + " ":
                add("unit", "stops", name, stem, named["stops"], what)
            if named["attacks"] and any(rule["rule"] == "canary"
                                        for rule in row.get("witness", [])):
                add("unit", "attacks", name, stem, named["attacks"], "canary")
            if len(lines) == before:
                fed = sorted(kind for kind in COUNTED if named[kind])
                lines.append(f"none {name} {stem} {','.join(row['cases'])} " +
                             (f"no unit of {','.join(fed)}" if fed else
                              "its cases feed no count"))
    for kind in COUNTED:
        lines.append(f"count {kind} units={len(totals[kind])} runs="
                     f"{len({stem for stem, _ in totals[kind]})} cases=" +
                     (",".join(sorted({case for _, named in totals[kind]
                                       for case in named})) or "-"))
    lines.append("BE_MVP_IO_COUNTS: " + (
        f"FAIL {wrong[0]} ({len(wrong)} findings)" if wrong else "PASS " +
        " ".join(f"{kind}={len(totals[kind])}"
                 for kind in COUNTED + ("apart",))))
    return lines, not wrong


def counts(tests, runs, own, cases=CASES):
    """`counts`: the record of the clause's counts (counts_record()), its
    head its inputs' digests and its readings."""
    inputs = repository_inputs()
    rows, facts = load_tests(tests, cases)[1], Facts(inputs)
    body, passed = counts_record(
        rows, read_cases(cases), facts, pathlib.Path(runs),
        pathlib.Path(own), apart_units(rows, cases, facts))
    head = [f"schema={COUNTS_SCHEMA}"] + [
        f"{name}_sha256="
        f"{hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()}"
        for name, path in (("tests", tests), ("cases", cases), (
            "description", inputs.description), ("test_header",
                                                inputs.test_header))]
    return "\n".join(head + COUNT_READINGS + body) + "\n", passed


def judge(facts, record, console, disk, stop="auto", row=None,
          sources=(), test=None):
    """(findings, lines, facts) of one run; ROW a test row's, TEST its
    test's where ROW is a control, and SOURCES its boot sources' (SHA-256,
    path) before its boot."""
    if stop == "auto" and row and "stop" in row:
        stop = row["stop"]
    world = {"facts": facts, "machine": Machine(record), "console": console,
             "disk": disk, "stop": stop, "facts_line": {}, "row": row,
             "sources": sources, "test": test}
    findings, lines = [], []
    skipped = BOOT_SKIPPED if (row or {}).get("end", {}).get(
        "fail") == "boot" else ()
    for name, rule in RULES:
        if name in skipped:
            lines.append(f"rule {name} skipped (a failed handoff)")
            continue
        found = rule(world)
        findings += [f"{name}: {item}" for item in found]
        lines.append(f"rule {name} {'FAIL' if found else 'ok'}")
    world["facts_line"]["disk_sha256"] = hashlib.sha256(disk).hexdigest()
    return findings, lines, world["facts_line"]


def io_verdict(findings, row):
    """A run's verdict: PASS with no finding; UNMET (5.2 item 7) for an
    attempt of a row with the console-mixed witness whose one finding is
    the witness's MIXED_NONE, or of a control whose one finding is its
    refusal's, past its test's rounds or none (refusal_findings()); FAIL
    for anything else, and for those findings on another row.
    tests/run-qemu.sh makes an UNMET attempt again, as a refused one, only
    where every other record of the attempt passed: a control's attempt
    with no refusal fails its capture check, and is not made again."""
    if not findings:
        return "PASS"
    witnessed = any(rule.get("rule") == "console-mixed"
                    for rule in (row or {}).get("witness", []))
    refused = "control_of" in (row or {}) and len(findings) == 1 and (
        findings[0] == f"row: {REFUSAL_NONE}" or
        findings[0].startswith(f"row: {REFUSAL_LATE} "))
    return "UNMET" if refused or witnessed and findings == [
        f"row: {MIXED_NONE}"] else "FAIL"


def record_text(findings, lines, line_facts, row=None):
    return "".join(f"finding {item}\n" for item in findings) + \
        "".join(f"{line}\n" for line in lines) + \
        f"BE_MVP_IO: {io_verdict(findings, row)} rules=" + \
        ",".join(line.split()[1] for line in lines
                 if not line.endswith("(a failed handoff)")) + "".join(
            f" {key}={value}" for key, value in line_facts.items()) + "\n"


def judge_files(args):
    facts = Facts(args)
    record = read_json(args.oracle)
    row = test_row(args)
    test = load_tests(args.tests)[1][row["control_of"]] \
        if "control_of" in (row or {}) else None
    try:
        console = pathlib.Path(args.console).read_bytes().decode(
            "ascii", "replace")
        disk = pathlib.Path(args.disk).read_bytes()
        sources = [tuple(line.split(None, 1)) for line in pathlib.Path(
            args.sources).read_text(encoding="ascii").splitlines()] \
            if args.sources else []
    except (OSError, UnicodeDecodeError) as error:
        raise Refused("the capture, the disk, or the sources are not "
                      "readable") from error
    try:
        return record_text(*judge(facts, record, console, disk, args.stop,
                                  row, sources, test), row)
    except (KeyError, IndexError, TypeError, ValueError) as error:
        raise Refused(f"the oracle record is not of its form ({error!r})") \
            from error


def write_new(path, text):
    with open(path, "x", encoding="utf-8", newline="\n") as handle:
        handle.write(text)


def repository_inputs(test_header=None):
    """This tree's own inputs of the facts (TEST_HEADER, or its own)."""
    root = HERE.parent
    return argparse.Namespace(
        scenario=root / "scenarios/io-service/scenario.json",
        description=root / "platform/io-service.description.json",
        layout=root / "src/mvp-layout.h",
        unit_layout=root / "src/mvp-unit-layout.h",
        unit_header=root / "src/mvp-unit.h",
        test_header=test_header or root / "src/mvp-io-test.h")


def self_test(scratch, removals=True):
    """Each rule's misbehaving cases on a machine made from the build's
    inputs; then, unless NO_REMOVALS, a copy of this file without each
    rule, whose self-test must fail."""
    scratch = pathlib.Path(scratch)
    shutil.rmtree(scratch, ignore_errors=True)
    scratch.mkdir(parents=True)
    root, args = HERE.parent, repository_inputs()
    facts = Facts(args)
    layout = facts.layout
    cases = []

    def good():
        """A record, a capture, and a disk of a run that passes."""
        pages, registers = expected_state(facts)
        tables = layout["UNIT_TABLES_HPA"]
        words = [0] * (layout["UNIT_TABLES_BYTES"] // 8)
        for base, _, values in pages.values():
            for offset, value in values.items():
                words[(base - tables + offset) // 8] = value
        record = layout["UNIT_RECORD_OFFSET"] // 8
        for offset, value in (("MAGIC_WORD", "UNIT_RECORD_MAGIC"),
                              ("VERSION_WORD", "UNIT_RECORD_VERSION"),
                              ("ARMING_WORD", "UNIT_ARMED"),
                              ("DECISION_WORD", "UNIT_GO")):
            words[record + layout[f"UNIT_{offset}"] // 8] = layout[value]
        time = 0x1000
        leaves = facts.reach[2] // LEAF_BYTES
        for part, order in (("HART0", HART0_ORDER), ("OWNER", OWNER_HEAD +
                                                     ("LEAF",) * leaves +
                                                     OWNER_TAIL)):
            words[record + layout[f"UNIT_{part}_COUNT_WORD"] // 8] = \
                len(order)
            for slot, name in enumerate(order):
                time += 0x10
                value = {"ARMED": layout["UNIT_ARMED"],
                         "DECIDED": layout["UNIT_GO"]}.get(name, 0x5)
                at = record + layout[f"UNIT_{part}_STEPS"] // 8 + \
                    STEP_WORDS * slot
                words[at:at + STEP_WORDS] = [layout[f"UNIT_STEP_{name}"],
                                             time, layout["UNIT_PASS"], value]
        state = [0] * facts.owner_count
        state[facts.owner_words["stop"]] = facts.stops["done"]
        devices = {name: value for name, (value, _) in registers.items()}
        devices.update({"iommu-cqh": 0x5, "iommu-cqt": 0x5,
                        "served-entered": time + 0x100})
        console = ("BE_MVP:12 DOMAIN_PAUSED hart=2 domain=1 by=0 exits=1 "
                   "ticks=0x1\r\n" + "".join(
                       f"BE_MVP_G0: MVPINIT 16 REQUEST n={n} op={op} "
                       f"block={block} result=ok digest=0x"
                       f"{digest(pattern(block)):016x}\r\n"
                       for n, op, block in ((1, "write", 1), (2, "read", 1),
                                            (3, "write", 2),
                                            (4, "read", 2))))
        disk = bytearray(0x100000)
        disk[512:1536] = pattern(1) + pattern(2)
        canary = layout["IO_T_CANARY_HPA"]
        return {"tables": words, "state": state, "devices": devices,
                "console": console, "disk": disk, "verdict": "PASS",
                "canaries": [layout["IO_T_CANARY"] ^ (canary + 8 * index)
                             for index in range(512)],
                "snapshot": [0, 0, 0, 0, 0, 1 << 63] + [0] * 4 + [
                    layout["IO_T_SNAP_MARK"] ^ layout["IO_T_SNAP_END"]],
                "sources": []}

    def record_of(world):
        def item(name, address, words):
            data = struct.pack(f"<{len(words)}Q", *words)
            return {"name": name, "address": f"0x{address:016x}",
                    "words": len(words),
                    "sha256": hashlib.sha256(data).hexdigest(),
                    "nonzero": [[index, f"0x{value:016x}"]
                                for index, value in enumerate(words)
                                if value]}
        return {"schema": qemu_oracle.SCHEMA,
                "result": {"verdict": world["verdict"], "detail": "planted"},
                "words": [{"name": name, "value": f"0x{value:016x}"}
                          for name, value in world["devices"].items()],
                "ranges": [item("unit-state", facts.unit_state,
                                world["state"]),
                           item("tables", layout["UNIT_TABLES_HPA"],
                                world["tables"]),
                           item("canaries", layout["IO_T_CANARY_HPA"],
                                world["canaries"]),
                           item("snapshot", facts.unit_state +
                                layout["IO_T_SNAP_END"], world["snapshot"])]
                + [item(f"memory-{at}", int(at, 16), words)
                   for at, words in world.get("memory", {}).items()],
                "csrs": []}

    def run(name, change=None, stop="auto", wanted=None, row=None):
        world = good()
        if change:
            change(world)
        try:
            findings, _, line = judge(facts, record_of(world),
                                      world["console"], bytes(world["disk"]),
                                      stop, row, world["sources"])
        except Refused as error:
            ok = wanted is not None and wanted in str(error)
            cases.append((name, ok, f"refused: {error}"))
            return
        ok = not findings if wanted is None else any(
            wanted in item for item in findings)
        cases.append((name, ok, "; ".join(findings) or "passed " + " ".join(
            f"{key}={value}" for key, value in line.items())))

    def at_record(world, offset, value):
        world["tables"][(layout["UNIT_RECORD_OFFSET"] + offset) // 8] = value

    def owner_slot(slot, index=0):
        return layout["UNIT_OWNER_STEPS"] + 8 * (STEP_WORDS * slot + index)

    def hart0_slot(slot, index=0):
        return layout["UNIT_HART0_STEPS"] + 8 * (STEP_WORDS * slot + index)

    def armed(world):
        slot = (OWNER_HEAD + ("LEAF",) * (facts.reach[2] // LEAF_BYTES) +
                OWNER_TAIL).index("ARMED")
        return world["tables"][(layout["UNIT_RECORD_OFFSET"] +
                                owner_slot(slot, 1)) // 8]

    def swap(world, first, second):
        tables, base = world["tables"], layout["UNIT_RECORD_OFFSET"] // 8
        a, b = base + first // 8, base + second // 8
        tables[a:a + 4], tables[b:b + 4] = tables[b:b + 4], tables[a:a + 4]

    def page_word(page, offset, flip):
        def change(world):
            base = expected_state(facts)[0][page][0]
            world["tables"][(base - layout["UNIT_TABLES_HPA"] +
                             offset) // 8] ^= flip
        return change

    run("a run that passes")
    pins = expected_state(facts)
    cases.append(("the encoding's pinned values", (
        pins[1]["iommu-ddtp"][0], pins[0]["MSI page table"][2][0],
        pins[0]["root"][2][16], pins[0]["level-1 table"][2][0],
        pins[0]["directory"][2][0x408], pins[1]["aplic-s-target-34"][0]) ==
        (0x46040402, 0xa004407, 0x46042001, 0x450000d7,
         0x8000100000118104, 0x810ff), "ddtp, the MSI entry, the root "
        "entry, the first leaf, iohgatp, the target"))
    last = len(HART0_ORDER) - 1
    for name, change, wanted in (
            ("hart 0's steps 2 and 3 swapped", lambda world: swap(
                world, hart0_slot(2), hart0_slot(3)), "step 2 is RESET"),
            ("the owner's FILE twice", lambda world: at_record(
                world, owner_slot(2), layout["UNIT_STEP_FILE"]),
             "step 2 is FILE, not FILE_CLEARED"),
            ("DECIDED before ARMED", lambda world: swap(
                world, owner_slot(40), owner_slot(41)),
             "step 40 is DECIDED"),
            ("a time that falls", lambda world: at_record(
                world, owner_slot(5, 1), 0x1), "has the time 0x1"),
            ("the owner's first step before hart 0's last", lambda world:
             at_record(world, owner_slot(0, 1), 0x1000), "has the time"),
            ("hart 0's count one short", lambda world: at_record(
                world, layout["UNIT_HART0_COUNT_WORD"], last),
             "count is 14"),
            ("a step that failed its check", lambda world: at_record(
                world, hart0_slot(4, 2), 2), "failed its check 2"),
            ("the decision ABANDON", lambda world: at_record(
                world, layout["UNIT_DECISION_WORD"], layout[
                    "UNIT_ABANDON"]), "decision word"),
            ("DECIDED reading ABANDON", lambda world: at_record(
                world, owner_slot(41, 3), layout["UNIT_ABANDON"]),
             "did not read ARMED and GO"),
            ("a step in a slot past the last", lambda world: at_record(
                world, hart0_slot(15), 0x1), "a step past its 15"),
            ("a word between the record's header words", lambda world:
             at_record(world, 0x20, 0x1), "a word at +0x20"),
            ("a word past the record's steps", lambda world: at_record(
                world, layout["UNIT_RECORD_BYTES"], 0x1), "a word at +0xd00"),
            ("the served hart's entry at the owner's ARMED", lambda world:
             world["devices"].update({"served-entered": armed(world)}),
             "not after the owner's ARMED"),
            ("the served hart's entry before the owner's ARMED", lambda
             world: world["devices"].update({"served-entered": armed(
                 world) - 1}), "not after the owner's ARMED"),
            ("no entry time for the served hart", lambda world: world[
                "devices"].update({"served-entered": 0}),
             "entered at 0x0, not after"),
            ("one leaf changed", page_word("level-1 table", 8 * 5, 1 << 10),
             "level-1 table's word at +0x28"),
            ("msi_addr_pattern changed", page_word("directory", 0x430, 1),
             "directory's word at +0x430"),
            ("tc not valid", page_word("directory", 0x400, TC_VALID),
             "directory's word at +0x400"),
            ("an extra root entry", page_word("root", 0, PTE_V),
             "root's word at +0x0"),
            ("the MSI entry at another file", page_word(
                "MSI page table", 0, 1 << 10), "MSI page table's word"),
            ("ddtp Off", lambda world: world["devices"].update(
                {"iommu-ddtp": 0}), "iommu-ddtp is 0x0"),
            ("a command-queue error", lambda world: world["devices"].update(
                {"iommu-cqcsr": QUEUE_ON | 0x200}), "iommu-cqcsr"),
            ("the command queue's interrupt on", lambda world: world[
                "devices"].update({"iommu-cqcsr": QUEUE_ON |
                                   QUEUE_INTERRUPT}), "iommu-cqcsr is 0x"),
            ("the fault queue's interrupt on", lambda world: world[
                "devices"].update({"iommu-fqcsr": QUEUE_ON |
                                   QUEUE_INTERRUPT}), "iommu-fqcsr is 0x"),
            ("the model's interrupts wired (fctl.WSI)", lambda world: world[
                "devices"].update({"iommu-fctl": 0x2}), "iommu-fctl is 0x2"),
            ("a command not consumed", lambda world: world["devices"].update(
                {"iommu-cqh": 0x4}), "a command not consumed"),
            ("the source's target at hart 1", lambda world: world[
                "devices"].update({"aplic-s-target-34": 1 << TARGET_HART}),
             "aplic-s-target-34"),
            ("the source level-low", lambda world: world["devices"].update(
                {"aplic-s-sourcecfg-34": 7}), "aplic-s-sourcecfg-34"),
            ("the stop STARTED after a pause", lambda world: world[
                "state"].__setitem__(facts.owner_words["stop"],
                                     facts.stops["started"]),
             "stop is started, not done, though the owner paused"),
            ("CSTS.RDY 1 after the stop", lambda world: world[
                "state"].__setitem__(facts.owner_words["csts"], 1),
             "RDY 1"),
            ("a stop with no end of the owner", lambda world: world.update(
                console=world["console"].replace("DOMAIN_PAUSED",
                                                 "DOMAIN_ENTERED")),
             "stop is done, not none"),
            ("a terminated owner", lambda world: world.update(
                console=world["console"].replace("PAUSED", "TERMINATED")),
             None),
            ("block 2 one byte changed", lambda world: world[
                "disk"].__setitem__(1024, world["disk"][1024] ^ 1),
             "block 2 does not hold"),
            ("a block written and the disk empty", lambda world: world[
                "disk"].__setitem__(slice(512, 1536), bytes(1024)),
             "block 1 does not hold"),
            ("a digest that is not the data's", lambda world: world.update(
                console=world["console"].replace(
                    f"digest=0x{digest(pattern(2)):016x}",
                    "digest=0x" + "0" * 16, 1)), "block 2's digest")):
        run(name, change, wanted=wanted)
    # The model's own fault interrupt off (4.6): each of its sources, as
    # the description gives them, inactive at the S-level APLIC; and every
    # register that the state rule compares read by the words file.
    cases.append(("the model's fault interrupt's sources, the "
                  "description's", facts.fault_sources == [36, 37, 38, 39],
                  repr(facts.fault_sources)))
    for source in facts.fault_sources:
        run(f"the model's source {source} active", lambda world, source=
            source: world["devices"].update({
                f"aplic-s-sourcecfg-{source}": 4}),
            wanted=f"aplic-s-sourcecfg-{source} is 0x4")
    compared = set(expected_state(facts)[1]) - {item["name"] for item in
                                                words_file(facts)["devices"]}
    cases.append(("every register that the state rule compares, the words "
                  "file reads", not compared, repr(sorted(compared))))
    run("a stop declared failed", stop="failed", wanted="not failed")
    run("an oracle read that did not complete", lambda world: world.update(
        verdict="FAIL"), wanted="did not complete")
    # M15-3f: a test row's own rules (rule_row), each on the run that
    # passes: its witness words, canaries, snapshot, masked vectors, filled
    # disk, and boot sources; and each one's misbehaving case.
    source = scratch / "source.bin"
    source.write_bytes(b"boot source")
    held = [(hashlib.sha256(b"boot source").hexdigest(), str(source))]
    filled = bytearray(b"".join(pattern(block) for block in range(2048)))
    masked = {f"bar0-msix-{entry:02d}-3": 1 for entry in range(65)}

    def row(*rules):
        return {"name": "t-case", "witness": list(rules)}
    word = {"rule": "word", "name": "iommu-ddtp", "mask": "0xff",
            "equal": "0x2"}
    for name, change, rules, wanted in (
            ("a test row's witness word", None, row(word), None),
            ("a witness word that is not its value", None, row(dict(
                word, equal="0x3")), "iommu-ddtp is 0x46040402, not 0x3"),
            ("a word that a control requires changed, unchanged", None, row(
                {"rule": "word", "name": "iommu-ddtp", "differ":
                 "0x46040402"}), "yet 0x46040402"),
            ("a word at its least", None, row({"rule": "word", "name":
                                               "iommu-ddtp", "least":
                                               "0x46040402"}), None),
            ("a word below its least", None, row(
                {"rule": "word", "name": "iommu-ddtp", "least":
                 "0x46040403"}), "below 0x46040403"),
            ("a test row's canaries", None, row({"rule": "canary"}), None),
            ("a canary word changed", lambda world: world["canaries"]
             .__setitem__(7, 0), row({"rule": "canary"}),
             "1 canary words changed, the first at 0x110000038"),
            ("identity 255 pending in the owner's snapshot", None, row(
                {"rule": "snapshot", "pending": [255], "clear": [254]}),
             None),
            ("identity 255 not pending", lambda world: world.update(
                snapshot=[0] * 10 + world["snapshot"][-1:]), row(
                    {"rule": "snapshot", "pending": [255]}),
             "identity 255 is not pending"),
            ("a snapshot that was never taken, with a clear rule",
             lambda world: world.update(snapshot=[0] * 11), row(
                 {"rule": "snapshot", "clear": [255]}),
             "the owner's snapshot at end was not taken: its mark is 0x0"),
            ("a snapshot with another place's mark", lambda world: world[
                "snapshot"].__setitem__(-1, layout["IO_T_SNAP_MARK"] ^
                                        layout["IO_T_SNAP_HOLD"]), row(
                {"rule": "snapshot", "pending": [255]}),
             "the owner's snapshot at end was not taken"),
            ("every vector masked", lambda world: world["devices"].update(
                masked), row({"rule": "masked"}), None),
            ("vector 64 open", lambda world: world["devices"].update(
                masked, **{"bar0-msix-64-3": 0}), row({"rule": "masked"}),
             "MSI-X vectors [64] are not masked"),
            ("a filled disk", lambda world: world.update(disk=filled),
             row({"rule": "fill"}), None),
            ("a filled disk with block 7 another's", lambda world: world
             .update(disk=filled[:7 * 512] + pattern(8) + filled[8 * 512:]),
             row({"rule": "fill"}), "1 of the disk's blocks do not hold"),
            ("the boot sources unchanged", lambda world: world.update(
                sources=held), row({"rule": "sources"}), None),
            ("a boot source changed after the boot", lambda world: world
             .update(sources=[("0" * 64, str(source))]),
             row({"rule": "sources"}), "the boot source"),
            ("no boot source recorded", None, row({"rule": "sources"}),
             "no boot source was recorded")):
        run(name, change, wanted=wanted, row=rules)

    # 5.2 item 7's witness (console-mixed): an owner line that mixes alt's
    # two blocks passes; each misbehaving capture fails.
    alt_text = ALT_TEXT[:DBCN_BYTES].decode()
    owner_prefix = f"BE_MVP_G{facts.owner}: "
    mixed_line = owner_prefix + alt_text[:128] + "?" * 128 + "\r\n"
    for name, extra, wanted in (
            ("an owner line that mixes alt's two blocks", mixed_line, None),
            ("alt's two blocks, each whole in a line", owner_prefix +
             alt_text + "\r\n" + owner_prefix + "?" * DBCN_BYTES + "\r\n",
             "no owner line mixes alt's two blocks"),
            ("a mixed line a character short", owner_prefix + alt_text[
                :128] + "?" * 127 + "\r\n",
             "no owner line mixes alt's two blocks"),
            ("a mixed line with a character of neither block",
             owner_prefix + "Z" + alt_text[1:128] + "?" * 128 + "\r\n",
             "no owner line mixes alt's two blocks"),
            ("a raw byte in the capture", mixed_line + owner_prefix +
             "\x1b\r\n", "the capture holds 1 raw bytes"),
            ("alt's text in the served VS domain's line", mixed_line +
             f"BE_MVP_G{1 - facts.owner}: " + alt_text[16:32] + "\r\n",
             "1 lines hold alt's text, not the owner's")):
        run(name, lambda world, extra=extra: world.update(
            console=world["console"] + extra), wanted=wanted,
            row=row({"rule": "console-mixed"}))

    # Its control (refusal_findings(), c-alt of tests.json's t-alt): hart
    # 0's refusal counts at a round within its test's rounds, the last one
    # too, and not past them; none is UNMET; the guest's own lines, the
    # served VS domain's, and the owner's after the refusal are not counted;
    # a test of other rounds sets the bound; a test without one alt action
    # fails; a control of another test is asked for no refusal.
    t_alt = load_tests(root / "scenarios/io-service/tests.json")[1]["t-alt"]
    c_alt, alt_line = {"name": "c-alt", "control_of": "t-alt"}, \
        owner_prefix + alt_text + "\r\n"
    refusal = ring_detail({"domain": facts.owner}, facts.owner_hart)[0] + \
        "\r\n"
    for name, extra, test, verdict, fact in (
            ("the control's refusal at round 24 of its test's 96",
             alt_line * 23 + refusal, t_alt, "PASS", "refused=24/96"),
            ("its refusal at its test's last round", alt_line * 95 + refusal,
             t_alt, "PASS", "refused=96/96"),
            ("its refusal past its test's rounds", alt_line * 96 + refusal,
             t_alt, "UNMET", "refused=97/96"),
            ("no refusal by hart 0", alt_line * 5, t_alt, "UNMET",
             "refused=none/96"),
            ("the guest's lines, the served VS domain's, and the owner's "
             "after the refusal, not counted", owner_prefix + "round 3\r\n" +
             f"BE_MVP_G{1 - facts.owner}: " + alt_text + "\r\n" + refusal +
             alt_line * 120, t_alt, "PASS", "refused=1/96"),
            ("a test of 16 rounds, a refusal at round 17", alt_line * 16 +
             refusal, dict(t_alt, service={"nvme": [{
                 "do": "alt:0x80110000:0x200:0x5ff:0x10"}]}), "UNMET",
             "refused=17/16"),
            ("a test without an alt action", refusal, dict(
                t_alt, service={}), "FAIL", "row=c-alt"),
            ("a control of a test without the witness, asked for no "
             "refusal", "", dict(t_alt, witness=[{"rule": "canary"}]),
             "PASS", "row=c-alt")):
        world = good()
        last = record_text(*judge(
            facts, record_of(world), world["console"] + extra, bytes(world[
                "disk"]), "auto", c_alt, world["sources"], test),
            c_alt).splitlines()[-1]
        cases.append((name, last.startswith(f"BE_MVP_IO: {verdict} ") and
                      f" {fact} " in last + " ", last))

    # The drives' end words (io-service's rows): the paused drive's on a
    # controller that the drive left on, the first exit's on one that the
    # stop at the termination left off; each failing on the other.
    drives = load_tests(root / "scenarios/io-service/tests.json")[1]
    on = {"bar0-cc": 0x460001, "bar0-csts": 0x1,
          **{f"bar0-msix-{entry:02d}-3": int(entry in (0, 5))
             for entry in range(6)}}
    off = {"bar0-cc": 0x0, "bar0-csts": 0x0,
           **{f"bar0-msix-{entry:02d}-3": 1 for entry in range(6)}}
    for test, devices, wanted in (
            ("t-drive-paused", on, None),
            ("t-drive-paused", off, "bar0-cc is 0x0, not 0x460001"),
            ("t-drive", off, None),
            ("t-drive", on, "bar0-cc is 0x460001, not 0x0")):
        run(f"{test}'s end words, the controller "
            f"{'on' if devices is on else 'off'}",
            lambda world, devices=devices: world["devices"].update(devices),
            wanted=wanted, row=row(*[
                rule for rule in drives[test]["witness"]
                if rule["rule"] == "word" and rule["name"].startswith(
                    "bar0-")]))

    # The row rules of memory, the disk, and the unit's state: a memory
    # range's content, a sink's (a raw disk block), the fault queue's
    # records, a control's declared differences from the state in force,
    # the configuration page against its image, and REACH's and MSI_H1's
    # tables; each one's misbehaving case.
    disk = raw_disk(facts)
    block14 = list(struct.unpack("<64Q", disk[0x14 * 512:0x15 * 512]))
    fq = (layout["UNIT_FQ_OFFSET"]) // 8

    def faults(*records, overflow=False, device=0x10):
        def change(world):
            for index, (cause, address) in enumerate(records):
                world["tables"][fq + 4 * index] = cause | device << 40
                world["tables"][fq + 4 * index + 2] = address
            world["devices"].update({"iommu-fqh": 0,
                                     "iommu-fqt": len(records)})
            if overflow:
                world["devices"]["iommu-fqcsr"] |= FQOF
        return change

    def reach(world, row_, missing=False):
        pages = expected_state(facts, row_)[0]
        for name, (base, _, words) in pages.items():
            for offset, value in words.items():
                world["tables"][(base - layout["UNIT_TABLES_HPA"] +
                                 offset) // 8] = value
        if missing:
            base, _, words = pages["spare page 1"]
            offset = min(words)
            world["tables"][(base - layout["UNIT_TABLES_HPA"] +
                             offset) // 8] = 0
    memory = {"rule": "memory", "at": "0x114002000", "bytes": 512,
              "equal": "block:0x14"}
    sink = {"rule": "sink", "block": "0x100", "bytes": 512,
            "equal": "block:0x10"}
    control = {"name": "c-case", "lands": [
        {"rule": "state", "differs": ["iommu-ddtp"]}]}
    queue = {"name": "c-case", "lands": [
        {"rule": "state", "differs": ["command queue"]}]}
    # FIE's control (NC-33): the model's own fault interrupt on, declared.
    fault_on = {"name": "c-case", "lands": [{"rule": "state", "differs": [
        "iommu-fqcsr", "iommu-fctl", "aplic-s-sourcecfg-36"]}]}
    seeded = {"iommu-fqcsr": QUEUE_ON | QUEUE_INTERRUPT, "iommu-fctl": 0x2,
              "aplic-s-sourcecfg-36": 4}
    # NC-17's: edu's record by its identity, and a canary changed.
    edu = {"rule": "records", "device": "0x18", "expect": [[258, "0x0"]]}
    changed = {"rule": "memory", "at": "0x110000000", "bytes": 8,
               "equal": "not:boot"}
    reached = {"name": "c-case", "switches": ["REACH"], "lands": []}
    # NC-13's image rule: the configuration page's words but those that the
    # row changes, the image block's (the installation's).
    image = {"rule": "image", "block": "0x1f8",
             "except": ["0x04", "0x10", "0x3c"]}
    installed = {f"ecam-00-02-0-{offset:02x}": CONFIG_IMAGE.get(offset, 0)
                 for offset in range(0, 0x100, 4)}
    installed.update({"ecam-00-02-0-04": 0x00100406,
                      "ecam-00-02-0-10": 0x40000004,
                      "ecam-00-02-0-3c": 0x00000100})
    for name, change, rules, wanted in (
            ("a memory range holding its block", lambda world: world.update(
                memory={"0x114002000": block14}), row(memory), None),
            ("a memory range with a word not its block's", lambda world:
             world.update(memory={"0x114002000": block14[:9] + [0] +
                                  block14[10:]}), row(memory),
             "differs from block:0x14 first at +0x48"),
            ("a sink holding its block", lambda world: world["disk"]
             .__setitem__(slice(0x100 * 512, 0x101 * 512),
                          disk[0x10 * 512:0x11 * 512]), row(sink), None),
            ("an empty sink", None, row(sink),
             "sink block 0x100 differs from block:0x10"),
            ("a sink not of a content that it holds", lambda world: world[
                "disk"].__setitem__(slice(0x100 * 512, 0x101 * 512),
                                    disk[0x10 * 512:0x11 * 512]), row(dict(
                                        sink, equal="not:block:0x10")),
             "sink block 0x100 is block:0x10"),
            ("an empty sink not of a block's content", None, row(dict(
                sink, equal="not:block:0x10")), None),
            ("a declared record", faults((21, 0x102001000)), row(
                {"rule": "records", "expect": [[21, "0x102001000"]]}), None),
            ("a declared record missing", faults((21, 0x102001000)), row(
                {"rule": "records", "expect": [[21, "0x102001000"],
                                               [23, "0x102001000"]]}),
             "no record of cause 23 at page 0x102001000"),
            ("a record of no declared target", faults((21, 0x102001000)),
             row({"rule": "records", "expect": []}),
             "1 records of no declared target"),
            ("an overflow not declared", faults((21, 0x102001000),
                                                overflow=True), row(
                {"rule": "records", "expect": [[21, "0x102001000"]]}),
             "overflow is not False"),
            ("the fault queue's fqcsr unread", lambda world: (faults(
                (21, 0x102001000))(world), world["devices"].pop(
                    "iommu-fqcsr")), row(
                {"rule": "records", "expect": [[21, "0x102001000"]]}),
             "the fault queue's fqcsr is unread"),
            ("a record of the device that the rule names", faults(
                (258, 0x0), device=0x18), row(edu), None),
            ("that device's record as the function's", faults(
                (258, 0x0), device=0x18), row(
                {"rule": "records", "expect": [[258, "0x0"]]}),
             "no record of cause 258 at page 0x0000"),
            ("the count of the device's records, met", faults(
                (258, 0x0), (258, 0x0), device=0x18), row(dict(edu, count=2)),
             None),
            ("one record fewer than the count", faults(
                (258, 0x0), device=0x18), row(dict(edu, count=2)),
             "1 records of device 0x18, not 2"),
            ("one record more than the count", faults(
                (258, 0x0), (258, 0x0), (258, 0x0), device=0x18),
             row(dict(edu, count=2)), "3 records of device 0x18, not 2"),
            ("a canary word changed, where a control requires it",
             lambda world: world.update(memory={"0x110000000": [0]}),
             row(changed), None),
            ("a canary word as at boot, where a control requires it "
             "changed", lambda world: world.update(memory={
                 "0x110000000": [layout["IO_T_CANARY"] ^ 0x110000000]}),
             row(changed), "is boot"),
            ("a control's declared change", lambda world: world[
                "devices"].update({"iommu-ddtp": 0}), control, None),
            ("a declared change that did not come", None, control,
             "the iommu-ddtp is its derived value"),
            ("a declared change of a register unread", lambda world: world[
                "devices"].pop("iommu-ddtp"), control,
             "the iommu-ddtp is unread"),
            ("a declared command queue that differs", lambda world: world[
                "devices"].update({"iommu-cqt": 0x6}), queue, None),
            ("a declared command queue, its tail unread", lambda world:
             world["devices"].pop("iommu-cqt"), queue,
             "the command queue's head or tail is unread"),
            ("the model's fault interrupt on, as FIE's control declares it",
             lambda world: world["devices"].update(seeded), fault_on, None),
            ("FIE's control with fctl as derived", lambda world: world[
                "devices"].update(seeded, **{"iommu-fctl": 0}), fault_on,
             "the iommu-fctl is its derived value"),
            ("the configuration page as its image keeps it", lambda world:
             world["devices"].update(installed), row(image), None),
            ("a word of the page that its image does not keep",
             lambda world: world["devices"].update(
                 installed, **{"ecam-00-02-0-40": 0x00408011}), row(image),
             "ecam-00-02-0-40 is 0x408011, not the image's 0x80408011"),
            ("the page's words unread", None, row(image),
             "ecam-00-02-0-00 is unread"),
            ("a REACH image's tables", lambda world: reach(world, reached),
             reached, None),
            ("a REACH leaf missing", lambda world: reach(world, reached,
                                                         True), reached,
             "the spare page 1's word"),
            ("REACH's entries in an image without it", lambda world: reach(
                world, reached), None, "the root's word")):
        run(name, change, wanted=wanted, row=rules)
    cases.append(("a raw row's disk: its sources, identities, sinks", (
        struct.unpack("<Q", disk[0x10 * 512 + 24:0x10 * 512 + 32])[0] ==
        RAW_WORD | 0x10 << 16 | 3 and disk[0x1f1 * 512] == 35 and
        not any(disk[0x100 * 512:0x1f0 * 512])), "raw_disk()"))
    cases.append(("a raw row's disk: the configuration image", list(
        struct.unpack("<128I", disk[0x1f8 * 512:0x1f9 * 512])) == [
            CONFIG_IMAGE.get(4 * index, 0) for index in range(128)] and
        not any(disk[0x1fc * 512:0x200 * 512]), "raw_disk()'s block 0x1f8"))
    placed, _ = expected_state(facts, {"switches": ["RAW_ALIAS",
                                                    "BYPASS"]})
    spare = layout["UNIT_TABLES_HPA"] + layout["UNIT_LEVEL1_OFFSET"] + 0x1000
    rw = PTE_V | PTE_U | PTE_A | PTE_D | RIGHTS["read"] | RIGHTS["write"]
    cases.append(("RAW_ALIAS's and BYPASS's leaves, in their order",
                  placed.get("spare page 1", (0, 0, {}))[2] == {
                      8 * 0xa0: 0x114000000 >> 2 | rw,
                      8 * 0xc0: 0x118000000 >> 2 | rw} and placed.get(
                          "spare page 2", (0, 0, {}))[2] == {
                              8 * 0x18: 0x3000000 >> 2 | rw} and
                  placed["root"][2].get(32) == spare >> 2 | PTE_V and
                  placed["root"][2].get(0) == spare + 0x1000 >> 2 | PTE_V,
                  repr(sorted(placed["root"][2]))))
    cases.append(("SERVED_GATE's widening: its two leaves, the served's",
                  leaf_of(facts, "SERVED_GATE") == (1 - facts.owner, [
                      (0x3010000, 0x1000), (0x118100000, 0x4000)]),
                  repr(leaf_of(facts, "SERVED_GATE"))))
    cases.append(("LEAF_TABLES's widening: its leaf, the owner's",
                  leaf_of(facts, "LEAF_TABLES") == (facts.owner, [
                      (0x118100000, 0x4000)]),
                  repr(leaf_of(facts, "LEAF_TABLES"))))
    blocks = bypass_blocks(facts)
    context = struct.unpack("<8Q", blocks[0x1f9][:64])
    cases.append(("a raw row's disk: the bypass's context, command, and "
                  "registers", all(disk[512 * block:512 * (block + 1)] ==
                                   blocks[block] for block in blocks) and
                  context[0] == TC_VALID and context[1] == 0 and context[4]
                  >> 60 == FLAT and struct.unpack("<2Q", blocks[0x1fa][:16])
                  == (0x100200000003, 0) and blocks[0x1fb][:4] == bytes(
                      (6, 0, 0, 0)) and not any(blocks[0x1f9][64:]),
                  f"0x{context[1]:x}"))

    # The twins step after a batch, on planted runs: each VS domain's
    # exits less its console read calls (the oracle's words), tolerance 0.
    # Its declaration is held to a list of its own, NC-32's alone.
    plan, listed = scratch / "twins.json", scratch / "twins-cases.json"
    head = dict(read_json(CASES), apart=[])
    listed.write_text(json.dumps(dict(head, cases=[{
        "case": "NC-32", "tests": 1, "controls": 0, "witness": ["word"]}])),
        encoding="utf-8")
    witness = [{"rule": "word", "name": "hart1-hgeip", "equal": "0x0"}]
    plan.write_text(json.dumps({
        "schema": TESTS_SCHEMA, "scenario": "io-service", "widenings": [],
        "rows": [{"name": "t-ids", "cases": ["NC-32"], "witness": witness,
                  "twin": {"row": "t-ids-one", "facts": [
                      "net_served", "net_owner"], "tolerance": 0}},
                 {"name": "t-ids-one", "cases": ["NC-32"],
                  "witness": witness}]}), encoding="utf-8")

    def batch(name, counts, wanted, verdicts=(), unread=(), corrupt=()):
        """COUNTS: each row's served VS domain's exits, console reads
        refused and served, then the owner's; UNREAD: rows whose oracle
        record is missing; CORRUPT: (row, its record made from its words)."""
        runs = scratch / f"runs-{len(cases)}"
        runs.mkdir()
        summary = []
        for row_name, numbers in counts.items():
            verdict = dict(verdicts).get(row_name, "PASS")
            summary.append(f"BE_MVP_QEMU[gcc/{row_name}]: {verdict} "
                           f"attempts=1 refused=0")
            (runs / f"gcc-{row_name}.1.check.txt").write_text(
                f"BE_MVP_COUNTS: boot_hart=0 exits_g0={numbers[0]} "
                f"exits_g1={numbers[3]}\n", encoding="utf-8")
            if row_name in unread:
                continue
            words = json.dumps({
                "words": [{"name": f"{role}-{word}", "value": f"0x{value:x}"}
                          for (role, word), value in zip(
                              ((role, word) for role in ("served", "owner")
                               for word in COUNT_WORDS), numbers)]})
            (runs / f"gcc-{row_name}.1.oracle.json").write_bytes(dict(
                corrupt).get(row_name, str.encode)(words))
        (runs / "summary.txt").write_text("\n".join(summary) + "\n",
                                          encoding="utf-8")
        try:
            text, passed = twins(plan, [runs], listed)
        except Refused as error:
            text, passed = f"refused: {error}", False
        cases.append((name, passed if wanted is None else
                      not passed and wanted in text, text.splitlines()[0]))
    batch("a twin's counts equal", {"t-ids": (170, 45, 0, 125, 18, 0),
                                     "t-ids-one": (170, 45, 0, 125, 18, 0)},
          None)
    batch("the batch's long twin: 173 and 48 against 170 and 45", {
        "t-ids": (170, 45, 0, 126, 19, 0),
        "t-ids-one": (173, 48, 0, 125, 18, 0)}, None)
    batch("console reads served, too", {
        "t-ids": (172, 45, 2, 125, 18, 0),
        "t-ids-one": (170, 45, 0, 125, 18, 0)}, None)
    batch("one exit more net of the reads, the served VS domain's", {
        "t-ids": (171, 45, 0, 125, 18, 0),
        "t-ids-one": (170, 45, 0, 125, 18, 0)},
          "net_served 126 differs from 125 by 1")
    batch("one exit more net of the reads, the owner's", {
        "t-ids": (170, 45, 0, 126, 18, 0),
        "t-ids-one": (170, 45, 0, 125, 18, 0)},
          "net_owner 108 differs from 107 by 1")
    batch("a run whose counts are missing", {
        "t-ids": (170, 45, 0, 125, 18, 0),
        "t-ids-one": (170, 45, 0, 125, 18, 0)},
          "net_served not counted", unread=("t-ids-one",))
    batch("a twin that did not run", {"t-ids": (170, 45, 0, 125, 18, 0)},
          "t-ids-one did not run")
    batch("a twin that did not pass", {
        "t-ids": (170, 45, 0, 125, 18, 0),
        "t-ids-one": (170, 45, 0, 125, 18, 0)},
          "t-ids-one did not pass", (("t-ids-one", "FAIL"),))
    same = {"t-ids": (170, 45, 0, 125, 18, 0),
            "t-ids-one": (170, 45, 0, 125, 18, 0)}
    batch("a twin's oracle record that does not load", same,
          "gcc-t-ids-one.1.oracle.json is not an oracle's record", corrupt=((
              "t-ids-one", lambda words: words.replace(
                  '{"words"', '{"words": [], "words"').encode()),))
    batch("a twin's oracle record that is not UTF-8", same,
          "gcc-t-ids-one.1.oracle.json is not an oracle's record", corrupt=((
              "t-ids-one", lambda words: b"\xff" + words.encode()),))

    # The clause's counts (counts_record()), on rows, feeds, and suites of
    # their own: a control's run, a failed handoff's, a row whose cases
    # feed no count, and a records rule of another device give no unit; an
    # M-level file's unit is apart, and so is a read of any interrupt file
    # (an S-level file's request, a guest file's message), but not a write
    # there; a unit that the list sets apart is apart, in each run of a
    # row with two; DRIVE's files are messages; a stop needs its event at
    # the report (a pause or a termination) and the unit's stop done; an
    # attack, the canary rule; a Smepmp run counts; io-service's own runs
    # are boots, its Smepmp row's among them. Each judge's record names
    # its row (an own run's, none), and each summary ends in its PASS line.
    # Each refusal: a summary that names a run twice, or that does not end
    # so; a run failed, absent, or whose judge's record does not pass or
    # is not its row's; an own run absent, more, or without its order
    # rule; own runs over rows that the description does not list; a page
    # that a message and a transfer (rd, wr, flood) both target.
    hart, record = facts.owner_hart, "rule order ok\nrule row ok\n" \
        "BE_MVP_IO: PASS rules=order,row stop=done row={}\n"
    own_record = record.replace(" row={}", "")
    fed = {"NC-8": {"feeds": ["requests"]}, "NC-49": {"feeds": ["stops"]},
           "NC-59": {"feeds": ["requests", "messages"]}, "5.2-3": {},
           "5.2-8": {"feeds": ["attacks"]}}
    sinks = [{"rule": "records", "expect": [[21, "0x102001000"], [
        23, "0x24000000"], [21, "0x28010000"], [23, "0x28010000"]]}]
    tested = {"t-a": {"cases": ["NC-8"], "smepmp": True, "witness": sinks},
              "c-a": {"cases": ["NC-8"], "control_of": "t-a"},
              "t-m": {"cases": ["NC-59"], "switches": ["DRIVE"], "service": {
                  "nvme": [{"do": "msi:0x1:0x28011000:0x5:0x1"}]},
                      "witness": [{"rule": "records", "expect": [
                          [23, "0x28011000"], [23, "0x28000000"],
                          [21, "0x102001000"], [21, "0x28009000"]]}]},
              "t-s": {"cases": ["NC-49"], "event": {
                  "at": f"^BE_MVP:12 DOMAIN_PAUSED hart={hart} "}},
              "t-t": {"cases": ["NC-49"], "event": {
                  "at": f"^BE_MVP:12 DOMAIN_TERMINATED hart={hart} "}},
              "t-e": {"cases": ["NC-49"], "event": {
                  "at": f"^BE_MVP:12 DOMAIN_SHUTDOWN hart={hart} "}},
              "t-k": {"cases": ["5.2-8"], "smepmp": True, "witness": [
                  {"rule": "canary"}]},
              "t-w": {"cases": ["5.2-8"]},
              "t-n": {"cases": ["5.2-3"], "witness": sinks},
              "t-v": {"cases": ["NC-8"], "witness": [
                  {"rule": "records", "device": "0x18",
                   "expect": [[23, "0x102003000"]]}]}}
    apart = [{"row": "t-a", "kind": "requests", "cause": 21,
              "address": "0x102001000", "reason": "unread", "why": "-"}]

    def summary(runs, more=0):
        """A suite's summary.txt of RUNS ((toolchain/run, attempts)), its
        last line over MORE runs than it names."""
        tried = sum(attempt for _, attempt in runs)
        return "".join(f"BE_MVP_QEMU[{run}]: PASS attempts={attempt} "
                       f"refused={attempt - 1}\n" for run, attempt in runs) \
            + f"BE_MVP_QEMU: PASS runs={len(runs) + more} attempts=" \
            f"{tried} refused={tried - len(runs)}\n"
    run_names = list(tested) + ["t-a-smepmp", "t-k-smepmp"]
    ours = [("gcc/two-guests-k3-like", 1), ("gcc/io-service-k3-like", 2),
            ("clang/io-service-k3-like", 1),
            ("gcc/io-service-k3-like-smepmp", 1)]
    made = {f"tests/gcc-{run}.1.io.txt": record.format(run.removesuffix(
        "-smepmp")) for run in run_names} | {
            f"own/{run.replace('/', '-')}.{attempt}.io.txt": own_record
            for run, attempt in ours[1:]}
    made["tests/gcc-t-n.1.io.txt"] = record.format("t-n").replace(
        "order ok", "order skipped (a failed handoff)")
    made["tests/summary.txt"] = summary([(f"gcc/{run}", 1)
                                         for run in run_names])
    made["own/summary.txt"] = summary(ours)

    def counted(edit=None):
        given, files = json.loads(json.dumps(tested)), dict(made)
        if edit:
            edit(given, files)
        shutil.rmtree(scratch / "counts", ignore_errors=True)
        for path, text in files.items():
            (scratch / "counts" / path).parent.mkdir(parents=True,
                                                     exist_ok=True)
            (scratch / "counts" / path).write_text(text, encoding="utf-8")
        try:
            return counts_record(
                {name: dict(row, name=name) for name, row in given.items()},
                fed, facts, scratch / "counts" / "tests", scratch / "counts"
                / "own", apart)[0]
        except Refused as error:
            return [f"refused: {error}"]
    lines = counted()
    cases.append(("the clause's counts on rows and runs of their own",
                  lines[-1] == "BE_MVP_IO_COUNTS: PASS requests=3 messages=2 "
                  "boots=13 stops=2 attacks=2 apart=7" and all(
                      line in lines for line in (
                          "apart requests t-a gcc-t-a.1 NC-8 cause=23 "
                          "address=0x24000000 file-h0-m",
                          "apart requests t-a gcc-t-a.1 NC-8 cause=21 "
                          "address=0x28010000 file-h2-s",
                          "unit requests t-a gcc-t-a.1 NC-8 cause=23 "
                          "address=0x28010000",
                          *(f"apart requests t-a gcc-t-a{run}.1 NC-8 cause=21"
                            f" address=0x102001000 unread"
                            for run in ("", "-smepmp")),
                          "apart messages t-m gcc-t-m.1 NC-59 cause=21 "
                          "address=0x28009000 file-h1-g1",
                          "unit messages t-m gcc-t-m.1 NC-59 cause=23 "
                          "address=0x28000000", "none t-e gcc-t-e.1 NC-49 no "
                          "unit of stops", "none t-n gcc-t-n.1 5.2-3 its "
                          "cases feed no count",
                          "none t-v gcc-t-v.1 NC-8 no unit of requests",
                          "unit stops t-t gcc-t-t.1 NC-49 TERMINATED",
                          "unit boots io-service-k3-like-smepmp "
                          "gcc-io-service-k3-like-smepmp.1 - order")),
                  lines[-1]))
    own_run = "own/gcc-io-service-k3-like.2.io.txt"
    for name, edit, wanted in (
            ("a declared run that failed", lambda given, files: files.update(
                {"tests/summary.txt": files["tests/summary.txt"].replace(
                    "t-a]: PASS", "t-a]: FAIL")}), "FAIL gcc/t-a FAIL"),
            ("a declared run that the suite lacks", lambda given, files:
             given.update({"t-x": {"cases": ["5.2-3"]}}), "gcc/t-x absent"),
            ("a passing run whose judge's record does not pass",
             lambda given, files: files.update({
                 "tests/gcc-t-k.1.io.txt": "rule row ok\nBE_MVP_IO: FAIL\n"}),
             "gcc-t-k.1: its judge's record does not pass"),
            ("a page that a message and a transfer both target",
             lambda given, files: given["t-m"]["service"]["nvme"].append(
                 {"do": "rd:0x28011000:0x1:0x1"}), "the page 0x28011000 is "
             "a message's and a transfer's target"),
            ("a page that a message and a flood both target",
             lambda given, files: given["t-m"]["service"]["nvme"].append(
                 {"do": "flood:0x28011000:0x0"}), "the page 0x28011000 is "
             "a message's and a transfer's target"),
            ("no run of io-service's own", lambda given, files: files.update(
                {"own/summary.txt": summary(ours[:1])}),
             "FAIL clang/io-service-k3-like absent (3 findings)"),
            ("a stop whose unit's stop is not done", lambda given, files:
             files.update({"tests/gcc-t-s.1.io.txt": record.format(
                 "t-s").replace("stop=done", "stop=none")}), " stops=1 "),
            ("a summary that names a run twice, failed and then passed",
             lambda given, files: files.update({"tests/summary.txt": summary(
                 [("gcc/t-a", 1)] + [(f"gcc/{run}", 1) for run in run_names])
                 .replace("t-a]: PASS", "t-a]: FAIL", 1)}),
             "summary.txt names a run twice"),
            ("a summary without its last line", lambda given, files:
             files.update({"tests/summary.txt": files[
                 "tests/summary.txt"].rsplit("BE_MVP_QEMU: ", 1)[0]}),
             "does not end in its PASS line over its 12 runs"),
            ("a summary whose last line counts a run more", lambda given,
             files: files.update({"tests/summary.txt": summary([(
                 f"gcc/{run}", 1) for run in run_names], 1)}),
             "does not end in its PASS line over its 12 runs"),
            ("an own run absent", lambda given, files: files.update(
                {"own/summary.txt": summary(ours[:-1])}),
             "FAIL gcc/io-service-k3-like-smepmp absent (1 findings)"),
            ("an own run more", lambda given, files: files.update({
                "own/summary.txt": summary(ours + [(
                    "clang/io-service-k3-like-smepmp", 1)]),
                "own/clang-io-service-k3-like-smepmp.1.io.txt": own_record}),
             "FAIL clang/io-service-k3-like-smepmp is not one of "
             "io-service's own runs (1 findings)"),
            ("an own run whose order rule did not run", lambda given, files:
             files.update({own_run: own_record.replace(
                 "order ok", "order skipped")}),
             "FAIL gcc-io-service-k3-like.2: its order rule did not run"),
            ("an own run whose judge's record is missing", lambda given,
             files: files.pop(own_run), "FAIL gcc-io-service-k3-like.2: "
             "its judge's record does not pass"),
            ("an own run whose judge's record does not pass", lambda given,
             files: files.update({own_run: own_record.replace(
                 "PASS", "FAIL")}), "FAIL gcc-io-service-k3-like.2: its "
             "judge's record does not pass"),
            ("a test record that names another row", lambda given, files:
             files.update({"tests/gcc-t-a.1.io.txt": record.format("t-m")}),
             "FAIL gcc-t-a.1: its judge's record is not its row's"),
            ("a test record that names no row", lambda given, files:
             files.update({"tests/gcc-t-a.1.io.txt": own_record}),
             "FAIL gcc-t-a.1: its judge's record is not its row's"),
            ("an own record that names a row", lambda given, files:
             files.update({own_run: record.format("t-a")}),
             "FAIL gcc-io-service-k3-like.2: its judge's record is not its "
             "row's"),
            ("a passing record without its row rule", lambda given, files:
             files.update({"tests/gcc-t-a.1.io.txt": record.format(
                 "t-a").replace("rule row ok\n", "")}),
             "FAIL gcc-t-a.1: its judge's record does not pass")):
        last = counted(edit)[-1]
        cases.append((f"the counts: {name}", wanted in last, last))
    kept_rows, facts.rows = facts.rows, ["k3-like"]
    last = counted()[-1]
    facts.rows = kept_rows
    cases.append(("the counts: own runs over rows that the description "
                  "does not list", last == "BE_MVP_IO_COUNTS: FAIL "
                  "io-service's own runs are not the description's rows "
                  "(1 findings)", last))
    # counts() whole, on the twins' plan and its list, with its two rows'
    # runs and io-service's own: its head (the schema, the four inputs'
    # digests), its readings, and its last line; with the own suite's
    # summary gone, refused.
    whole = scratch / "counts-whole"
    for path, text in ({"tests/summary.txt": summary([
            ("gcc/t-ids", 1), ("gcc/t-ids-one", 1)]),
            "tests/gcc-t-ids.1.io.txt": record.format("t-ids"),
            "tests/gcc-t-ids-one.1.io.txt": record.format("t-ids-one"),
            "own/summary.txt": summary(ours[1:])} | {
                f"own/{run.replace('/', '-')}.{attempt}.io.txt": own_record
                for run, attempt in ours[1:]}).items():
        (whole / path).parent.mkdir(parents=True, exist_ok=True)
        (whole / path).write_text(text, encoding="utf-8")
    text, passed = counts(plan, whole / "tests", whole / "own", listed)
    lines, given = text.splitlines(), (
        ("tests", plan), ("cases", listed), ("description", args.description),
        ("test_header", args.test_header))
    cases.append(("counts(): its head, its readings, and its last line",
                  passed and lines[:13] == [f"schema={COUNTS_SCHEMA}"] + [
                      f"{name}_sha256="
                      f"{hashlib.sha256(path.read_bytes()).hexdigest()}"
                      for name, path in given] + COUNT_READINGS and
                  lines[-1] == "BE_MVP_IO_COUNTS: PASS requests=0 messages=0 "
                  "boots=5 stops=0 attacks=0 apart=0", lines[-1]))
    # counts() whole on a row of its own (t-ids, the counter's sinks): a
    # unit that its list sets apart, two that a rule does, and one that
    # counts.
    plan.write_text(json.dumps(dict(read_json(plan), rows=[{
        "name": "t-ids", "cases": ["NC-8"], "witness": sinks}])),
        encoding="utf-8")
    listed.write_text(json.dumps(dict(head, cases=[dict(
        fed["NC-8"], case="NC-8", tests=1, controls=0)], apart=[dict(
            apart[0], row="t-ids")])), encoding="utf-8")
    got = counts(plan, whole / "tests", whole / "own", listed)[0].split(
        "\n")[-2]
    cases.append(("counts(): a unit that the list sets apart", got.endswith(
        " requests=1 messages=0 boots=4 stops=0 attacks=0 apart=3"), got))
    (whole / "own" / "summary.txt").unlink()
    try:
        counts(plan, whole / "tests", whole / "own", listed)
        refusal = None
    except Refused as error:
        refusal = str(error)
    cases.append(("counts(): no summary of io-service's own suite",
                  "has no summary.txt" in str(refusal), f"refused: {refusal}"))

    # The strict reader (read_json): JSON that json.loads would take, but
    # that could be read two ways, refused; the accepted inputs read.
    inputs = root / "scenarios" / "io-service"
    for name, path, old, new, wanted in (
            ("a key twice in the declaration, with one value",
             inputs / "tests.json", '"scenario": "io-service"',
             '"scenario": "io-service", "scenario": "io-service"',
             "the key 'scenario' twice"),
            ("NaN in the scenario", inputs / "scenario.json", "{",
             '{"x": NaN, ', "the non-finite number NaN"),
            ("-Infinity in the scenario", inputs / "scenario.json", "{",
             '{"x": -Infinity, ', "the non-finite number -Infinity"),
            ("a key twice in an oracle record", None, '"schema": ',
             f'"schema": "{qemu_oracle.SCHEMA}", "schema": ',
             "the key 'schema' twice")):
        copy = scratch / "strict.json"
        copy.write_text((path.read_text(encoding="utf-8") if path else
                         json.dumps(record_of(good()))).replace(old, new, 1),
                        encoding="utf-8")
        try:
            cases.append((name, not read_json(copy), "read"))
        except Refused as error:
            cases.append((name, wanted in str(error), f"refused: {error}"))
    # The expectation's own strict read (row_expectation()), on a kernel
    # and trees of a few bytes: a key twice, and NaN, refused.
    for name, expect in (("a key twice", '{"log": {}, "log": {}}'),
                         ("NaN", '{"log": NaN}')):
        given = {key: scratch / f"expect-{key}" for key in (
            "expect", "kernel", "pinned0", "dtb0", "pinned1", "dtb1")}
        for key, path in given.items():
            path.write_text(expect if key == "expect" else key,
                            encoding="utf-8")
        try:
            row_expectation(argparse.Namespace(**given), facts, {})
            refusal = None
        except (ValueError, KeyError, TypeError) as error:
            refusal = error
        cases.append((f"an expectation with {name}", isinstance(
            refusal, Ambiguous), f"refused: {refusal!r}"))
    accepted = [inputs / name for name in (
        "tests.json", "scenario.json", "breach.json", "breach-control.json")]
    accepted += [root / "platform" / f"{name}.description.json"
                 for name in MACHINES] + [CASES]
    try:
        cases.append(("the accepted inputs, read strictly", all(
            read_json(path) for path in accepted), f"{len(accepted)} files"))
    except Refused as error:
        cases.append(("the accepted inputs, read strictly", False,
                      f"refused: {error}"))

    # The declaration's reader (load_tests): io-service's own, then each
    # misbehaving copy refused for its reason.
    declared = read_json(root / "scenarios/io-service/tests.json")

    def declaration(name, change, wanted):
        value = json.loads(json.dumps(declared))
        change(value)
        path = scratch / "tests.json"
        path.write_text(json.dumps(value), encoding="utf-8")
        try:
            load_tests(path)
        except Refused as error:
            cases.append((name, wanted is not None and wanted in str(error),
                          f"refused: {error}"))
            return
        cases.append((name, wanted is None, "loaded"))

    def first(value, key):
        return next(row for row in value["rows"] if key in row)

    def hooked(value, domain):
        return next(row for row in value["rows"] if row.get(
            "hook", {}).get("domain") == domain and "control_of" not in row)

    def driven(value, switch):
        return next(row for row in value["rows"] if switch in row.get(
            "switches", []) and "control_of" not in row)

    def named(value, name):
        return next(row for row in value["rows"] if row["name"] == name)

    def alt_item(value, name, **update):
        named(value, name)["service"]["nvme"][0].update(update)

    def dropped(value, *names):
        value["rows"] = [row for row in value["rows"]
                         if row["name"] not in names]
    for name, change, wanted in (
            ("io-service's tests", lambda value: None, None),
            ("a control of no row", lambda value: first(
                value, "control_of").update(control_of="t-none"),
             "its test is not a test row"),
            ("a control of a control", lambda value: first(
                value, "control_of").update(control_of="c-leaf"),
             "its test is not a test row"),
            ("a row with an unknown key", lambda value: value["rows"][0]
             .update(image="x"), "is not of its form"),
            ("two rows of one name", lambda value: value["rows"].append(
                value["rows"][0]), "is not of its form"),
            ("a widening that is not the row's leaf's", lambda value: first(
                value, "widen").update(switches=["LEAF_SERVED"]),
             "not its leaf's"),
            ("PASS and LEAF_MODEL in one image", lambda value: value["rows"][
                0].update(switches=["PASS", "LEAF_MODEL"]), "its switches"),
            ("a twin that names its own row", lambda value: first(
                value, "twin")["twin"].update(row=first(value, "twin")[
                    "name"]), "its twin is not another row"),
            ("a twin that names no row", lambda value: first(
                value, "twin")["twin"].update(row="t-none"),
             "its twin is not another row"),
            ("a hook in no role", lambda value: first(value, "hook")[
                "hook"].update(domain="2"), "its hook is not a role"),
            ("a hook's group its declaration lacks", lambda value: first(
                value, "hook")["hook"].update(groups=["27"]),
             "its hook is not a role"),
            ("VS domain 1's hook beside OWNER_ALIAS", lambda value: hooked(
                value, "1")["switches"].append("OWNER_ALIAS"),
             "not named for its role"),
            ("the control hart's hook beside SERVED_GATE",
             lambda value: hooked(value, "control")["switches"].append(
                 "SERVED_GATE"), "not named for its role"),
            ("VS domain 0's hook beside a switch named for no role",
             lambda value: hooked(value, "0")["switches"].append("HOLD"),
             "not named for its role"),
            ("VS domain 0's hook beside DRIVE_READ, VS domain 1's",
             lambda value: hooked(value, "0")["switches"].append(
                 "DRIVE_READ"), "not named for its role"),
            ("a hooked test that declares counts", lambda value: hooked(
                value, "1").update(counts={"2": {"pmp_faults": 1}}),
             "counts beside a hook"),
            ("VS domain 1's hook beside HOOK_LATE", lambda value: hooked(
                value, "1")["switches"].append("HOOK_LATE"),
             "not named for its role"),
            ("HOOK_LATE with no hook", lambda value: value["rows"][0]
             .setdefault("switches", []).append("HOOK_LATE"),
             "HOOK_LATE without"),
            ("HOOK_LATE without the served VS domain's terminate",
             lambda value: next(row for row in value["rows"] if
                                "HOOK_LATE" in row.get("switches", []))[
                 "served"].update(script="main"), "HOOK_LATE without"),
            ("VS domain 1's late group, VS domain 0's alone",
             lambda value: hooked(value, "1")["hook"].update(
                 groups=["late"]), "its hook is not a role"),
            ("OFF on a test", lambda value: hooked(value, "0")[
                "switches"].append("OFF"), "OFF is a hooked control's"),
            ("OFF on a control with no hook", lambda value: next(
                row for row in value["rows"] if "control_of" in row and
                not {"hook", "widen"} & set(row)).setdefault(
                    "switches", []).append("OFF"),
             "OFF is a hooked control's"),
            ("DRIVE_READ without RAW_ALIAS", lambda value: hooked(
                value, "1")["switches"].remove("RAW_ALIAS"),
             "DRIVE_READ without RAW_ALIAS"),
            ("DRIVE without RAW_ALIAS", lambda value: driven(
                value, "DRIVE")["switches"].remove("RAW_ALIAS"),
             "DRIVE without"),
            ("DRIVE with a group beside f13", lambda value: driven(
                value, "DRIVE")["hook"]["groups"].append("cfg"),
             "DRIVE without"),
            ("DRIVE_PAUSED without the served VS domain's pause",
             lambda value: driven(value, "DRIVE_PAUSED")["served"].update(
                 script="terminate"), "DRIVE_PAUSED without"),
            ("DRIVE beside DRIVE_PAUSED", lambda value: driven(
                value, "DRIVE")["switches"].append("DRIVE_PAUSED"),
             "two drives"),
            ("DRIVE_READ beside DRIVE", lambda value: driven(
                value, "DRIVE")["switches"].append("DRIVE_READ"),
             "two drives"),
            ("f13 without a drive", lambda value: hooked(value, "1")[
                "hook"].update(groups=["f13"]), "f13 without"),
            ("VS domain 0's f13, VS domain 1's alone", lambda value: hooked(
                value, "0")["hook"].update(groups=["f13"]),
             "its hook is not a role"),
            ("VS domain 0's hook beside DRIVE", lambda value: hooked(
                value, "0")["switches"].append("DRIVE"),
             "not named for its role"),
            ("a control's Smepmp run", lambda value: next(
                row for row in value["rows"] if "control_of" in row and
                "hook" in row).update(smepmp=True), "a Smepmp run is a"),
            ("an init status with no raw form", lambda value: next(
                row for row in value["rows"] if "service" in row and
                "raw" not in row["service"])["service"].update(
                    init="bad-cap"), "an init status"),
            ("a raw form with no action, unhooked", lambda value: next(
                row for row in value["rows"] if "nvme" in row.get(
                    "service", {}) and "hook" not in row)["service"].pop(
                        "nvme"), "its raw form"),
            ("a raw row with an attack", lambda value: first(
                value, "control_of").__setitem__("service", {
                    "raw": "0x40000000:0x2000:0x80100000:0x14000",
                    "nvme": [{"do": "hold", "done": 1, "status": "0x0"}],
                    "attack": "seq"}), "its raw form"),
            ("a be.nvme action with too few numbers", lambda value: first(
                value, "control_of").__setitem__("service", {
                    "raw": "0x40000000:0x2000:0x80100000:0x14000",
                    "nvme": [{"do": "rd:0x80001000:0x1", "done": 1,
                              "status": "0x0"}]}), "be.nvme item"),
            ("a memory rule's boot of a sink's", lambda value: first(
                value, "witness")["witness"].append(
                    {"rule": "memory", "at": "0x102001000", "bytes": 512,
                     "equal": "boot:0x102001000"}), "a memory rule's"),
            ("a store at an address its width does not divide",
             lambda value: value["rows"][0]["served"].update(
                 act=["sw:0x30010002:0x0"]), "does not fit its width"),
            ("a loaded value", lambda value: value["rows"][0][
                "served"].update(act=["lw:0x30010000:0x1"]),
             "does not fit its width"),
            ("a file identity past 2047", lambda value: first(
                value, "service")["service"].update(
                    file=["store:0x40010000:0x800"]), "or identity"),
            ("canaries without the low tree", lambda value: next(
                row for row in value["rows"] if row["name"] == "t-act")[
                    "served"].pop("tree"), "need the served VS domain's"),
            ("a service's end past 0xffff", lambda value: first(
                value, "service")["service"].update(end="0x10000"),
             "the service's end"),
            ("a stop of no kind", lambda value: value["rows"][0].update(
                stop="late"), "its stop"),
            ("an event's warning past its bits", lambda value: first(
                value, "event")["event"].update(smart=0x20),
             "its outside event"),
            ("a word rule with a least and an equal", lambda value: next(
                row for row in value["rows"] if row["name"] == "c-flood")[
                    "lands"][0].update(equal="0x1"), "one of equal"),
            ("a boot end after another marker", lambda value: next(
                row for row in value["rows"] if row["name"] == "t-ddtp")[
                    "end"].update(after="BE_MVP:08"), "its end"),
            ("a boot end with a domain", lambda value: next(
                row for row in value["rows"] if row["name"] == "t-slow")[
                    "end"].update(domain=1), "its end"),
            ("a snapshot at no place", lambda value: next(
                row for row in value["rows"] if row["name"] == "t-pending")[
                    "witness"][0].update(at="late"), "a snapshot's place"),
            ("a snapshot rule that names no identity", lambda value: named(
                value, "t-pending")["witness"][0].pop("clear"),
             "names no identity"),
            ("DC with the served VS domain's two calls", lambda value:
             named(value, "c-hold")["served"].update(script="main"),
             "DC with 2 stop points"),
            ("DC with a call and the service's end", lambda value: named(
                value, "c-hold-pause")["service"].update(end="0x0"),
             "DC with 2 stop points"),
            ("a snapshot at the hold without HOLD", lambda value: named(
                value, "t-pending").update(switches=["SEED_PENDING"]),
             "a snapshot at hold without HOLD"),
            ("a snapshot at D3X's place without D3X", lambda value: named(
                value, "t-d3x").pop("switches"),
             "a snapshot at d3x without D3X"),
            ("a control that lands nothing", lambda value: named(
                value, "c-flood").update(lands=[]),
             "a control that lands nothing"),
            ("a test that witnesses nothing, with no end", lambda value:
             named(value, "t-flood").update(witness=[]),
             "a test that witnesses nothing"),
            ("a control whose lands is no list", lambda value: named(
                value, "c-flood").update(lands=None), "is not a list"),
            ("a controls end with a cause", lambda value: next(
                row for row in value["rows"] if row["name"] ==
                "t-failstop")["end"].update(cause=5), "its end"),
            ("a controls end without its register", lambda value: next(
                row for row in value["rows"] if row["name"] ==
                "t-failstop")["end"].pop("register"), "its end"),
            ("a controls end's register of no name", lambda value: next(
                row for row in value["rows"] if row["name"] ==
                "t-failstop")["end"].update(register="unit-x"), "its end"),
            ("a register at a fault's end", lambda value: next(
                row for row in value["rows"] if row.get("end", {}).get(
                    "fail") == "access-fault")["end"].update(
                        register="unit-csts"), "its end"),
            ("a readback at a fault's end", lambda value: next(
                row for row in value["rows"] if row.get("end", {}).get(
                    "fail") == "access-fault")["end"].update(
                        readback="0x1"), "its end"),
            ("a controls end's readback not as the line prints it",
             lambda value: next(
                 row for row in value["rows"] if row["name"] ==
                 "t-failstop")["end"].update(readback="0x01"), "its end"),
            ("an image rule excepting a word at no word's offset",
             lambda value: value["rows"][0]["witness"].append(
                 {"rule": "image", "block": "0x1f8", "except": ["0x05"]}),
             "an image rule's block"),
            ("an image rule of a block that holds no image", lambda value:
             value["rows"][0]["witness"].append(
                 {"rule": "image", "block": "0x1f0"}),
             "an image rule's block"),
            ("RX_STOP on a row whose last action is no hold", lambda value:
             value["rows"][0].update(switches=["RX_STOP"]),
             "RX_STOP without a hold"),
            ("BYPASS with REACH", lambda value: value["rows"][0].update(
                switches=["REACH", "BYPASS"]), "BYPASS with REACH"),
            ("LEAF_TABLES and LEAF_MODEL in one image", lambda value: value[
                "rows"][0].update(switches=["LEAF_TABLES", "LEAF_MODEL"]),
             "its switches"),
            ("SERVED_GATE with LEAF_SERVED", lambda value: value["rows"][
                0].update(switches=["SERVED_GATE", "LEAF_SERVED"]),
             "BYPASS with REACH"),
            ("a widened row with REACH beside its leaf", lambda value: first(
                value, "widen").update(switches=["PASS", "REACH"]),
             "an alias, or BYPASS"),
            ("HELD_RX without SEED_HELD", lambda value: next(
                row for row in value["rows"] if row["name"] == "t-held")
             .update(switches=["HELD_RX"]), "HELD_RX without SEED_HELD"),
            ("HELD_RX with a raw form's action", lambda value: next(
                row for row in value["rows"] if row["name"] == "t-held")[
                    "service"].update(nvme=[{"do": "rd:0x80101000:0x1:0x1",
                                             "done": 1, "status": "0x0"}]),
             "its raw form"),
            ("a raw form with no action, without HELD_RX", lambda value: next(
                row for row in value["rows"] if row["name"] == "t-held")
             .update(switches=["SEED_HELD"]), "its raw form"),
            ("END_FAIL with NOWAIT", lambda value: next(
                row for row in value["rows"] if row["name"] ==
                "t-hold-fail")["switches"].append("NOWAIT"),
             "END_FAIL without"),
            ("END_FAIL with no service's end", lambda value: next(
                row for row in value["rows"] if row["name"] ==
                "t-hold-fail")["service"].pop("end"), "END_FAIL without"),
            ("a row on edu's machine without SEED_EDU", lambda value: value[
                "rows"][0].update(machine="io-service-edu"), "its machine"),
            ("SEED_EDU off edu's machine", lambda value: next(
                row for row in value["rows"] if row["name"] == "t-edu").pop(
                    "machine"), "its machine"),
            ("EDU_CONTEXT without SEED_EDU", lambda value: next(
                row for row in value["rows"] if row["name"] == "c-edu")
             .update(switches=["EDU_CONTEXT"], machine="io-service"),
             "its machine"),
            ("EDU_CC without SEED_EDU", lambda value: next(
                row for row in value["rows"] if row["name"] == "t-edu-cc")
             .update(switches=["EDU_CC"], machine="io-service"),
             "edu's lists"),
            ("EDU_CC with EDU_CFG", lambda value: next(
                row for row in value["rows"] if row["name"] == "t-edu-cc")[
                    "switches"].append("EDU_CFG"), "edu's lists"),
            ("EDU_REACH with neither list", lambda value: next(
                row for row in value["rows"] if row["name"] == "t-edu")[
                    "switches"].append("EDU_REACH"), "edu's lists"),
            ("EDU_REACH with EDU_CONTEXT", lambda value: next(
                row for row in value["rows"] if row["name"] == "c-edu-cc")[
                    "switches"].append("EDU_CONTEXT"), "edu's lists"),
            ("a records rule's count that is not a number", lambda value:
             next(rule for rule in next(
                 row for row in value["rows"] if row["name"] == "t-edu-cc")[
                     "witness"] if rule["rule"] == "records").update(
                         count="2"), "count, or device"),
            ("a machine that no declaration names", lambda value: value[
                "rows"][0].update(machine="io-service-x"), "its machine"),
            ("a records rule's device that is not a number", lambda value:
             next(rule for rule in next(
                 row for row in value["rows"] if row["name"] == "t-edu")[
                     "witness"] if rule["rule"] == "records").update(
                         device="edu"), "or device"),
            ("an arming DETAIL's end that names a step", lambda value: next(
                row for row in value["rows"] if row["name"] == "t-slow")[
                    "end"].update(step=1), "its end"),
            ("a boot end's value not as the line prints it", lambda value:
             next(row for row in value["rows"] if row["name"] == "t-edu")[
                 "end"].update(value="0x02"), "its end"),
            ("a boot end's step not a number", lambda value: next(
                row for row in value["rows"] if row["name"] == "t-edu")[
                    "end"].update(step="48"), "its end"),
            ("alt's blocks not its range", lambda value: alt_item(
                value, "t-alt", do="alt:0x80110000:0x200:0x5fe:0x60"),
             "alt's blocks, page, or count"),
            ("alt's page among the queues' pages", lambda value: alt_item(
                value, "t-alt", do="alt:0x80103000:0x200:0x5ff:0x60"),
             "alt's blocks, page, or count"),
            ("alt's PRP list on the canary page", lambda value: alt_item(
                value, "t-alt", do="alt:0x80112000:0x200:0x5ff:0x60"),
             "alt's blocks, page, or count"),
            ("alt's writes past ALT_MAX", lambda value: alt_item(
                value, "t-alt", do="alt:0x80110000:0x200:0x5ff:0x61",
                done=97), "alt's blocks, page, or count"),
            ("alt's Reads not all done", lambda value: alt_item(
                value, "t-alt", done=95), "alt's blocks, page, or count"),
            ("FEED on the test, with a ring end", lambda value: named(
                value, "t-alt").update(switches=["FEED"], end={
                    "fail": "ring", "domain": 1}, stop="none"),
             "FEED without"),
            ("FEED's control without its ring end", lambda value: named(
                value, "c-alt").pop("end"), "FEED without"),
            ("a ring end without FEED", lambda value: (named(
                value, "c-alt").pop("switches"), alt_item(
                    value, "c-alt", do="alt:0x80110000:0x200:0x5ff:0x60",
                    done=0x60)), "FEED without"),
            ("FEED on a control with no alt", lambda value: named(
                value, "c-alt")["service"].update(nvme=[{
                    "do": "flood:0x80110000:0x1", "done": 1,
                    "status": "0x0"}]), "FEED without"),
            ("FEED with the unit's stop done", lambda value: named(
                value, "c-alt").update(stop="done"), "FEED without"),
            ("a ring end of VS domain 0", lambda value: named(
                value, "c-alt")["end"].update(domain=0), "FEED without"),
            ("a FEED row's rounds past ALT_MAX", lambda value: alt_item(
                value, "c-alt", do="alt:0x80110000:0x200:0x5ff:0x61",
                done=0x61), None),
            ("a FEED row's rounds past ALT_FEED_MAX", lambda value: alt_item(
                value, "c-alt", do="alt:0x80110000:0x200:0x5ff:0x401",
                done=0x401), "alt's blocks, page, or count"),
            # The list of the design's cases (require_cases): each copy
            # loads whole without it.
            ("NC-8's test and its control removed", lambda value: dropped(
                value, "t-dma-a", "c-dma-a"), "NC-8: test rows 0"),
            ("5.2 item 9's two tests removed", lambda value: dropped(
                value, "t-file", "t-file-kload"), "5.2-9: test rows 0"),
            ("NC-27's control removed", lambda value: dropped(
                value, "c-msi"), "NC-27: test rows 1, control rows 0"),
            ("a row that names a case of the limit", lambda value: value[
                "rows"][0]["cases"].append("NC-18"), "a case that the list"),
            ("a row that names no case", lambda value: value["rows"][
                0].update(cases=[]), "no case"),
            ("t-dma-a's sink rules removed", lambda value: named(
                value, "t-dma-a").update(witness=[
                    rule for rule in named(value, "t-dma-a")["witness"]
                    if rule["rule"] != "sink"]),
             "NC-8: no test row with the witness rule sink"),
            # The list's units apart (apart_units()): a stale entry.
            ("t-dma-i's listed unit gone from its records rule",
             lambda value: next(rule for rule in named(value, "t-dma-i")[
                 "witness"] if rule["rule"] == "records")["expect"].remove(
                     [23, "0x118103050"]), "the list's unit apart t-dma-i "
             "cause=23 address=0x118103050: no unit"),
            # One cause at one page once in a row's records rules of one
            # device: at two addresses of a page, and in a second rule.
            ("a cause at one page twice in t-dma-a's records rule",
             lambda value: next(rule for rule in named(value, "t-dma-a")[
                 "witness"] if rule["rule"] == "records")["expect"].append(
                     [21, "0x102001008"]), "row t-dma-a: a cause at one "
             "page twice in its records rules of one device"),
            ("t-dma-a's cause and page in a second records rule",
             lambda value: named(value, "t-dma-a")["witness"].append({
                 "rule": "records", "expect": [[23, "0x12001b000"]]}),
             "row t-dma-a: a cause at one page twice in its records rules "
             "of one device"),
            ("t-dma-a's cause and page in a records rule of another device",
             lambda value: named(value, "t-dma-a")["witness"].append({
                 "rule": "records", "device": "0x18", "expect": [[
                     23, "0x12001b000"]]}), None),
            ("a control_of that is a list", lambda value: named(
                value, "c-dma-a").update(control_of=["t-dma-a"]),
             "row c-dma-a: its test is not a test row")):
        declaration(name, change, wanted)
    # The list's rule on rows that no loader has read (the bundle's): a
    # case's witness kind held by its control alone, and a case named
    # twice by one row (counted twice, it would meet a case that needs
    # two), each refused; the same rows, each kind and row their own, met.
    own_list = scratch / "rule-cases.json"
    own_list.write_text(json.dumps(dict(head, cases=[{
        "case": "NC-1", "tests": 2, "controls": 1, "witness": ["sink"]}])),
        encoding="utf-8")
    met = {"t-x": {"name": "t-x", "cases": ["NC-1"],
                   "witness": [{"rule": "sink"}]},
           "t-y": {"name": "t-y", "cases": ["NC-1"]},
           "c-x": {"name": "c-x", "cases": ["NC-1"], "control_of": "t-x"}}
    for name, given, wanted in (
            ("the list's rule on rows of its own", met, None),
            ("a witness kind that the case's control alone holds", {
                "t-x": {"name": "t-x", "cases": ["NC-1"]}, "t-y": met["t-y"],
                "c-x": dict(met["c-x"], witness=[{"rule": "sink"}])},
             "NC-1: no test row with the witness rule sink"),
            ("a row that names a case twice", {"t-x": dict(
                met["t-x"], cases=["NC-1", "NC-1"]), "c-x": met["c-x"]},
             "row t-x: a case twice")):
        try:
            require_cases(given, own_list)
            cases.append((name, wanted is None, "met"))
        except Refused as error:
            cases.append((name, wanted is not None and wanted in str(error),
                          f"refused: {error}"))
    # The list's units apart (apart_units()) on rows of its own: an entry
    # of a test row's records rule without a device, of its unit's kind and
    # fed by a case of its row, met; each other entry refused.
    apart_list = scratch / "apart-cases.json"
    entry = {"row": "t-x", "kind": "requests", "cause": 23,
             "address": "0x102001000", "reason": "unread", "why": "-"}
    apart_rows = {
        "t-x": {"name": "t-x", "cases": ["NC-1"], "witness": [
            {"rule": "records", "expect": [[23, "0x102001000"], [
                23, "0x24000000"], [21, "0x28009000"]]},
            {"rule": "records", "device": "0x18",
             "expect": [[23, "0x102002000"]]}]},
        "c-x": {"name": "c-x", "cases": ["NC-1"], "control_of": "t-x",
                "lands": [{"rule": "records",
                           "expect": [[23, "0x102004000"]]}]},
        "t-y": {"name": "t-y", "cases": ["NC-2"], "witness": [
            {"rule": "records", "expect": [[23, "0x102003000"]]}]}}
    listed_cases = [{"case": "NC-1", "tests": 1, "controls": 1,
                     "feeds": ["requests"]}, {
                         "case": "NC-2", "tests": 0, "controls": 0,
                         "offline": ["platform-check"]}]
    for name, given, wanted in (
            ("an entry of a test row's records", [entry], None),
            ("an entry that names no unit", [dict(
                entry, address="0x102005000")], ": no unit"),
            ("an entry of a records rule of another device", [dict(
                entry, address="0x102002000")], ": no unit"),
            ("an entry that names a control's unit", [dict(
                entry, row="c-x", address="0x102004000")], ": no unit"),
            ("an entry given twice", [entry, entry], ": twice"),
            ("an entry of another kind than its unit's", [dict(
                entry, kind="messages")], ": of another kind"),
            ("an entry of a kind that no case of its row feeds", [dict(
                entry, row="t-y", address="0x102003000")],
             ": of another kind"),
            ("an entry of an M-level file's unit", [dict(
                entry, address="0x24000000")], "already (file-h0-m)"),
            ("an entry of a read of an interrupt file", [dict(
                entry, cause=21, address="0x28009000")],
             "already (file-h1-g1)"),
            ("an entry with a key more", [dict(entry, note="-")],
             "is not of its form"),
            ("an entry whose reason is not one word", [dict(
                entry, reason="un read")], "is not of its form")):
        apart_list.write_text(json.dumps(dict(
            head, apart=given, cases=listed_cases)), encoding="utf-8")
        try:
            got = apart_units(apart_rows, apart_list, facts)
            cases.append((f"the list's units apart: {name}",
                          wanted is None and got == given, "met"))
        except Refused as error:
            cases.append((f"the list's units apart: {name}",
                          wanted is not None and wanted in str(error),
                          f"refused: {error}"))
    # The list's reader (read_cases()) on one-case lists of its own: the
    # list met; each part of its form, and of an entry's, refused alone.
    one = scratch / "one-case.json"
    list_form, entry_form = "is not a list of the design's cases", "is not of its form"
    for name, change, wanted in (
            ("a list of one case", lambda value, entry: None, None),
            ("another schema", lambda value, entry: value.update(
                schema="be-mvp-io-cases-v2"), list_form),
            ("a key more at the top", lambda value, entry: value.update(
                note="-"), list_form),
            ("a digest of 63 digits", lambda value, entry: value.update(
                design_sha256="0" * 63), list_form),
            ("cases an object", lambda value, entry: value.update(
                cases={}), list_form),
            ("apart an object", lambda value, entry: value.update(
                apart={}), list_form),
            ("a case named twice", lambda value, entry: value[
                "cases"].append(dict(entry)), entry_form),
            ("an entry without its controls", lambda value, entry:
             entry.pop("controls"), entry_form),
            ("a case named NC-100", lambda value, entry: entry.update(
                case="NC-100"), entry_form),
            ("tests a boolean", lambda value, entry: entry.update(
                tests=True), entry_form),
            ("controls -1", lambda value, entry: entry.update(
                controls=-1), entry_form),
            ("a witness rule that is no rule's", lambda value, entry:
             entry.update(witness=["cannary"]), entry_form),
            ("an offline check that is none", lambda value, entry:
             entry.update(offline=["make check"]), entry_form),
            ("a feed of boots", lambda value, entry: entry.update(
                feeds=["boots"]), entry_form),
            ("no test row and no offline check", lambda value, entry:
             entry.update(tests=0, witness=[]), entry_form),
            ("no test row and a witness rule", lambda value, entry:
             entry.update(tests=0, offline=["platform-check"]), entry_form),
            ("a note that is not a string", lambda value, entry:
             entry.update(note=1), entry_form),
            ("a key more in an entry", lambda value, entry: entry.update(
                at="-"), entry_form)):
        value = dict(head, apart=[], cases=[{
            "case": "NC-1", "tests": 1, "controls": 0, "witness": ["sink"]}])
        change(value, value["cases"][0])
        one.write_text(json.dumps(value), encoding="utf-8")
        try:
            got = read_cases(one)
            cases.append((f"the list's reader: {name}", wanted is None and
                          list(got) == ["NC-1"], "read"))
        except Refused as error:
            cases.append((f"the list's reader: {name}", wanted is not None
                          and wanted in str(error), f"refused: {error}"))
    # The list against the design itself: its cases 5.3's tested ones and
    # 5.2's items; its digest the design's text's, 5.1 to 5.3; its checks
    # without a row each a target, a seeded defect, or a judge's rule.
    names, stated, items, design_digest = design_cases(DESIGN)
    entries, targets = read_cases(), (root / "Makefile").read_text(
        encoding="utf-8") + (root / "tools.mk").read_text(encoding="utf-8")
    cases.append(("the list's cases: the design's tested negative cases and "
                  "5.2's items", len(names) == stated and items == [
                      f"5.2-{item}" for item in range(1, len(items) + 1)]
                  and sorted(entries) == sorted(names + items),
                  f"{len(names)} of {stated} and {len(items)} items, "
                  f"{len(entries)} listed"))
    cases.append(("the list read from the design's 5.1 to 5.3 as they stand",
                  read_json(CASES)["design_sha256"] == design_digest,
                  design_digest))
    offline = [item for entry in entries.values()
               for item in entry.get("offline", [])]
    unresolved = [item for item in offline if not (
        re.search(rf"^{re.escape(item)}:", targets, re.M) or
        item.startswith("policy-negative:") and (
            root / "scenarios/io-service/negatives" /
            f"{item.partition(':')[2]}.json").is_file() or
        item.startswith("judge-rule:") and item[11:] in dict(RULES) or
        item.startswith("judge-case:"))]
    cases.append(("the list's checks without a row: targets, seeded "
                  "defects, and rules", not unresolved,
                  f"{len(offline)} named, unresolved {unresolved}"))

    # The expectation's parts of a hook (hook_expectation), on io-service's
    # own rows and a boundary section of io-service's form: each hooked
    # row's breach block, its role and its hart; each hooked test's counts,
    # its hooked hart's, of its own groups (fewer groups, other counts);
    # and each OFF control's boundary section its test's, but for harts 0
    # to 2 unconfined and no counts; any other hooked control's (the
    # drive's REACH), its test's.
    rows = load_tests(root / "scenarios/io-service/tests.json")[1]
    harts = {"control": 0, "0": 1, "1": 2}

    def hook_expect(row):
        expect = {"boundary": {"control_hart": "confined", "harts": {
            hart: "confined" for hart in ("0", "1", "2")},
                               "pair": "io-service", "record": True}}
        hook_expectation(expect, row)
        return expect
    for row in (row for row in rows.values() if "hook" in row):
        domain, expect = row["hook"]["domain"], hook_expect(row)
        cases.append((f"{row['name']}'s breach block", expect.get(
            "breach") == {"domain": domain if domain == "control" else
                          int(domain), "hart": harts[domain]},
                      f"breach {expect.get('breach')}"))
        if "control_of" in row:
            test = hook_expect(rows[row["control_of"]])["boundary"]
            off = "OFF" in row.get("switches", [])
            if off:
                test.pop("counts", None)
                test["harts"] = {hart: "unconfined"
                                 for hart in ("0", "1", "2")}
            cases.append((f"{row['name']}'s boundary, its test's" + (
                " but unconfined and with no counts" if off else ""),
                          expect["boundary"] == test,
                          f"boundary {expect['boundary']}"))
            continue
        groups = row["hook"]["groups"]
        own = hook_counts(row)
        fewer = hook_counts(dict(row, hook=dict(row["hook"],
                                                groups=groups[:1])))
        cases.append((f"{row['name']}'s counts, its hooked hart's, of its "
                      f"groups", own and expect["boundary"].get(
                          "counts") == {str(harts[domain]): own} and (
                              len(groups) == 1 or fewer != own),
                      f"counts {expect['boundary'].get('counts')}"))

    # The test-tree rule's edits (row_source), on a tree's source text.
    tree = ('/ {\n\tchosen {\n\t\tbootargs = "console=hvc0 -- '
            'be.role=served";\n\t};\n\n\tmemory@80000000 {\n\t\t'
            'device_type = "memory";\n\t\treg = <0x00 0x80000000 0x00 '
            '0x4000000>;\n\t};\n};\n')
    edited = row_source(tree, {"served": {"tree": "low", "script": "none",
                                          "act": ["sw:0x30010004:0x0"]}},
                        "served")
    cases.append(("a row's edits: its arguments, the low tree", edited ==
                  tree.replace("served\";", "served be.script=none be.act="
                               "sw:0x30010004:0x0\";").replace(
                                   "memory@80000000", "memory@80200000")
                  .replace("0x80000000 0x00 0x4000000",
                           "0x80200000 0x00 0x3e00000"),
                  f"{len(edited)} bytes"))
    try:
        row_source(tree.replace("\tchosen", "\tbootargs = \"x\";\n"
                                "\tchosen"), {"service": {"act": [
                                    "lw:0x30010000"]}}, "service")
        cases.append(("a tree with two bootargs", False, "edited"))
    except Refused as error:
        cases.append(("a tree with two bootargs", "not one bootargs" in
                      str(error), str(error)))

    # The raw form's end (be.end): DONE, then line 06; a pass only where
    # the owner's power-off is not END_FAIL's failure.
    ended = {"service": {"raw": "0x40000000:0x2000:0x80100000:0x14000",
                         "nvme": [{"do": "hold", "done": 1,
                                   "status": "held"}], "end": "0x0"}}
    plain = {"service": {key: value for key, value in
                         ended["service"].items() if key != "end"}}
    done = "MVPINIT 16 DONE role=service t_ms=<t>"
    cases.append(("the raw form's last lines, with be.end and without",
                  raw_lines(ended)[-2:] == [done, "MVPINIT 06 POWER_OFF"]
                  and raw_lines(plain)[-1] == done,
                  repr(raw_lines(ended)[-2:])))
    cases.append(("END_FAIL's power-off, no pass", owner_powers_off(
        ended) and not owner_powers_off(dict(ended, switches=["END_FAIL"])),
                  "owner_powers_off"))

    def tampered():
        world = good()
        record = record_of(world)
        record["ranges"][1]["nonzero"][0][1] = "0x1"
        try:
            judge(facts, record, world["console"], bytes(world["disk"]))
        except Refused as error:
            return "SHA-256" in str(error), str(error)
        return False, "accepted"
    cases.append(("a range whose words are not its SHA-256's",
                  *tampered()))

    def words_case(case_facts, row):
        """A words file, read back and declared as the oracle does: its
        words, the seeds' among them, the counts' places (each VS
        domain's exits and console read calls), registers, ranges, CSR
        reads."""
        path = scratch / "words.json"
        path.write_text(json.dumps(words_file(case_facts, row)),
                        encoding="utf-8")
        found = qemu_oracle.words_from_file(path)
        qemu_oracle.OracleConfig(
            8, "k3-like", False, "readable", "readable", "absent",
            0x80000000, 0x200000000, found.words, devices=found.devices,
            platform="io-service", version=found.version,
            ranges=found.ranges, csrs=found.csrs,
            events=found.events).validate()
        counted = tuple(f"{word.name}@0x{word.address:x}"
                        for word in found.words
                        if word.name.split("-", 1)[0] in ("served", "owner")
                        and word.name.split("-", 1)[1] in COUNT_WORDS)
        return (len(found.words), sum(word.name.startswith("seed-")
                                      for word in found.words), counted,
                len(found.devices), len(found.ranges), len(found.csrs))
    # A run of no test (io-service's own rows) has no test header among
    # its inputs: its words file, from that layout, has no seed's word; a
    # test row's has the seeds' four. Both read each VS domain's exits and
    # console read calls in its state page (the served VS domain's block
    # at 0x102060000, the owner's at 0x102064000).
    plain = Facts(argparse.Namespace(**dict(vars(args), test_header=None)))
    registers = 15 + 2 * 15 + 128 + 3 + 264
    counted = tuple(f"{role}-{word}@0x{base + offset:x}"
                    for role, base in (("served", 0x102063000),
                                       ("owner", 0x102067000))
                    for word, offset in zip(COUNT_WORDS,
                                            (0xa8, 0xc8, 0x108)))
    held = next(row for row in declared["rows"] if row["name"] == "t-held")
    for name, case_facts, row, wanted in (
            ("the words file of a run of no test, with no test header",
             plain, None, (11, 0, counted, registers, 2, 16)),
            ("the words file of a test row (t-held)", facts, held,
             (15, 4, counted, registers, 3, 16))):
        try:
            got = words_case(case_facts, row)
            cases.append((name, got == wanted, f"words, seeds' words, "
                          f"the counts' places, registers, ranges, CSR "
                          f"reads {got}, which the oracle's reader and "
                          f"declaration admit"))
        except (KeyError, Refused, qemu_oracle.OracleError) as error:
            cases.append((name, False, f"{type(error).__name__}: {error}"))
    # An EDU_CFG row's seed words, named for its read-backs.
    cfg = next(row for row in declared["rows"] if row["name"] == "t-edu-cfg")
    names = [item["name"] for item in words_file(facts, cfg)["words"]
             if item["name"].startswith("seed-")]
    cases.append(("an EDU_CFG row's seed words, named for its read-backs",
                  names == ["seed-edu-command", "seed-edu-pmcsr",
                            "seed-edu-msix", "seed-edu-spare"],
                  f"seed words {names}"))
    # A boot end's DETAIL (boot_detail(), the expectation's pattern): exact
    # where the end names its step, value, and wanted (t-edu's and
    # c-edu's: the transfer ended); any step's where it names none.
    ended = {"fail": "boot", "after": "BE_MVP:20", "detail": "step",
             "step": 48, "value": "0x2", "wanted": "0x2"}
    for name, end, line, wanted in (
            ("the DETAIL of the step that the end names", ended,
             "BE_MVP:DETAIL unit step=48 value=0x2 wanted=0x2", True),
            ("a DETAIL of another step, where the end names its step",
             ended, "BE_MVP:DETAIL unit step=12 value=0x2 wanted=0x2",
             False),
            ("a transfer that did not end (value=0x3)", ended,
             "BE_MVP:DETAIL unit step=48 value=0x3 wanted=0x2", False),
            ("a DETAIL of any step, where the end names none", {
                "fail": "boot", "after": "BE_MVP:20", "detail": "step"},
             "BE_MVP:DETAIL unit step=12 value=0x0 wanted=0x46040402",
             True)):
        matched = re.fullmatch(boot_detail(end)[1], line) is not None
        cases.append((name, matched == wanted,
                      f"{'matched' if matched else 'refused'}: {line}"))
    # A failed stop's DETAIL (controls_detail(), the expectation's
    # pattern): exact where the end names wanted and readback (the stop
    # that reads a BAR0 gone from its address, NC-13 and NC-24's controls).
    stopped = {"fail": "controls", "domain": 1, "register": "unit-csts",
               "wanted": "0x0", "readback": "0xffffffff"}
    for name, end, line, wanted in (
            ("the failed stop's DETAIL that the end names", stopped,
             "BE_MVP:DETAIL domain=1 hart=2 register=unit-csts wanted=0x0 "
             "readback=0xffffffff", True),
            ("a failed stop with another readback", stopped,
             "BE_MVP:DETAIL domain=1 hart=2 register=unit-csts wanted=0x0 "
             "readback=0x1", False),
            ("any readback, where the end names none", {
                "fail": "controls", "domain": 1, "register": "unit-csts"},
             "BE_MVP:DETAIL domain=1 hart=2 register=unit-csts wanted=0x0 "
             "readback=0x1", True)):
        matched = re.fullmatch(controls_detail(end, 2)[1], line) is not None
        cases.append((name, matched == wanted,
                      f"{'matched' if matched else 'refused'}: {line}"))
    # A ring end's DETAIL (ring_detail(), the expectation's pattern; FEED's
    # control): hart 0's refusal of a LINE record of the owner's hart,
    # exact.
    for name, line, wanted in (
            ("the ring end's DETAIL, a LINE of the owner's hart",
             "BE_MVP:DETAIL domain=1 hart=2 record=3", True),
            ("a ring end's DETAIL of another record",
             "BE_MVP:DETAIL domain=1 hart=2 record=4", False),
            ("a ring end's DETAIL of another hart",
             "BE_MVP:DETAIL domain=1 hart=1 record=3", False)):
        matched = re.fullmatch(ring_detail({"fail": "ring", "domain": 1}, 2)[
            1], line) is not None
        cases.append((name, matched == wanted,
                      f"{'matched' if matched else 'refused'}: {line}"))
    # alt (5.2 item 7): its two lines 20, the second with the monitor's
    # DBCN_BYTES of each write; and its disk, chunks a and b in turn from
    # its first block, in a row with alt alone.
    alt = {"service": {"raw": "0x40000000:0x2000:0x80100000:0x14000",
                       "nvme": [{"do": "alt:0x80110000:0x200:0x5ff:0x60",
                                 "done": 96, "status": "0x0"}]}}
    cases.append(("alt's two lines 20, the bytes 256 for each write",
                  raw_lines(alt)[1:3] == [
                      "MVPINIT 20 NVME op=alt n=1 done=96 status=0x0",
                      "MVPINIT 20 NVME op=alt n=1 bytes=24576 errno=0 "
                      "sbi=0"], repr(raw_lines(alt)[1:3])))
    chunk, at = 8 * BLOCK_BYTES, BLOCK_BYTES * ALT_RANGE[0]
    top = at + ALT_CHUNKS * chunk
    alt_disk, plain_disk = raw_disk(facts, True), raw_disk(facts)
    cases.append(("alt's disk: chunks a and b in turn, and no other block",
                  alt_disk[at:at + chunk] == ALT_TEXT * 8 and alt_disk[
                      at + chunk:at + 2 * chunk] == ALT_RAW * 8 and
                  alt_disk[top - chunk:top] == ALT_RAW * 8 and
                  alt_disk[:at] == plain_disk[:at] and alt_disk[top:] ==
                  plain_disk[top:] and plain_disk[at:top] == bytes(
                      top - at), "alt's blocks"))
    # UNMET (5.2 item 7): a console-mixed row's attempt whose one finding
    # is MIXED_NONE; FAIL when another finding stands beside it, and on a
    # row without the witness; the record's last line says which.
    mixed_row = {"name": "t-alt", "witness": [{"rule": "console-mixed"}]}
    unmet = f"row: {MIXED_NONE}"
    for name, findings, row_, wanted in (
            ("a run with no finding", [], mixed_row, "PASS"),
            ("an attempt with no mixed owner line", [unmet], mixed_row,
             "UNMET"),
            ("unmet beside a raw byte", [unmet, "row: the capture holds 1 "
                                         "raw bytes"], mixed_row, "FAIL"),
            ("unmet beside a forged line", [unmet, "row: 1 lines hold alt's "
                                            "text, not the owner's"],
             mixed_row, "FAIL"),
            ("unmet beside another rule's finding", [unmet, "stop: the "
                                                     "unit's stop is done"],
             mixed_row, "FAIL"),
            ("unmet on a row without the witness", [unmet], {
                "name": "t-act", "witness": [{"rule": "canary"}]}, "FAIL"),
            ("a control's late refusal beside another finding", [
                f"row: {REFUSAL_LATE} 97, past its test's 96", "stop: the "
                "unit's stop is done"], c_alt, "FAIL"),
            ("a late refusal on a test row", [
                f"row: {REFUSAL_LATE} 97, past its test's 96"], mixed_row,
             "FAIL"),
            ("a control's absent refusal alone", [f"row: {REFUSAL_NONE}"],
             c_alt, "UNMET"),
            ("a control's absent refusal beside another finding", [
                f"row: {REFUSAL_NONE}", "stop: the unit's stop is done"],
             c_alt, "FAIL"),
            ("an absent refusal on a test row", [f"row: {REFUSAL_NONE}"],
             mixed_row, "FAIL")):
        got = io_verdict(findings, row_)
        last = record_text(findings, ["rule row FAIL"], {}, row_)
        cases.append((name, got == wanted and last.splitlines()[-1]
                      .startswith(f"BE_MVP_IO: {wanted} "),
                      f"verdict {got}: {last.splitlines()[-1]}"))
    # Each case of this self-test that the list names as a control.
    absent = [item[11:] for item in offline if item.startswith(
        "judge-case:") and item[11:] not in {case[0] for case in cases}]
    cases.append(("the list's controls in this self-test, each one of its "
                  "cases", not absent, f"absent: {absent}"))
    failures = sum(not ok for _, ok, _ in cases)
    for name, ok, detail in cases:
        print(f"{'ok  ' if ok else 'FAIL'} {name}: {detail}")
    if removals and not failures:
        failures += removal_test(scratch, cases)
    print(f"BE_MVP_IO_SELF_TEST: {'PASS' if not failures else 'FAIL'} "
          f"cases={len(cases)}")
    return 0 if not failures else 1


def removal_test(scratch, cases):
    """A copy of this file unchanged, one with each rule removed, one
    with the list's rule (require_cases()) removed, and one with its units
    apart unheld (apart_units()), each copy's self-test run under a
    60-second limit: the unchanged copy's must end in its PASS line with
    status 0, the others' control, and each other copy's in its FAIL line
    with status 1 (neither shows enough alone: a copy that cannot run
    exits 1 too, and a copy that times out has no status).
    Returns the count of copies that did not end so."""
    text = pathlib.Path(__file__).read_text(encoding="utf-8")
    place = "HERE = pathlib.Path(__file__).resolve().parent\n"
    text = text.replace(place, f"HERE = pathlib.Path({str(HERE)!r})\n", 1)
    unseen = 0
    for key, label, head in (
            ("unchanged", "an unchanged copy, the removals' control", ""),
            *((name, f"the rule {name} removed", f"def rule_{name}(world):\n")
              for name, _ in RULES),
            ("cases", "the list's rule removed",
             "def require_cases(rows, path=CASES):\n"),
            ("apart", "the list's units apart unheld",
             "def apart_units(rows, path=CASES, facts=None):\n")):
        copy = scratch / f"copy-{key}.py"
        copy.write_text(text.replace(head, head + "    return []\n", 1)
                        if head else text, encoding="utf-8")
        try:
            done = subprocess.run(
                [sys.executable, "-I", "-B", str(copy), "--self-test",
                 "--scratch", str(scratch / copy.stem), "--no-removals"],
                capture_output=True, text=True, timeout=60, check=False)
            out, last, status = done.stdout.splitlines() or [""], (
                done.stdout.strip() or done.stderr.strip()).split("\n")[
                    -1], done.returncode
        except subprocess.TimeoutExpired:
            out, last, status = [""], "(a timeout)", None
        seen = status == (1 if head else 0) and out[-1].startswith(
            "BE_MVP_IO_SELF_TEST: " + ("FAIL " if head else "PASS ")) and (
                not head or text.count(head) == 1)
        unseen += not seen
        detail = (f"its status {status}, its last line {last[:60]!r}, "
                  f"{sum(line.startswith('FAIL ') for line in out)} of its "
                  f"cases failing")
        cases.append((label, seen, detail))
        print(f"{'ok  ' if seen else 'FAIL'} {label}: {detail}")
    return unseen


def test_row(args):
    """The --tests row --row, or None for io-service's own run."""
    if not getattr(args, "row", None):
        return None
    rows = load_tests(args.tests)[1]
    require(args.row in rows, f"tests.json has no row {args.row}")
    return rows[args.row]


def build_input(args):
    """`rows`, `widen`, `dtb`, `header`, and `expect`: the test rows' build
    inputs; the text to write, or None."""
    if args.command == "rows":
        def token(name, row):
            hook = row.get("hook", {})
            return ":".join((name, ",".join(row.get("switches", [])) or "-",
                             row.get("widen", "-"), hook.get("domain", "-"),
                             "+".join(hook.get("groups", [])) or "-",
                             "smepmp" if row.get("smepmp") else "-"))
        return " ".join(token(name, row) for name, row in
                        load_tests(args.tests)[1].items()) + "\n"
    if args.command == "header":
        return row_header(args)
    facts = Facts(args)
    if args.command == "widen":
        widenings = load_tests(args.tests)[0]
        require(args.name in widenings, f"tests.json has no {args.name}")
        domain, leaves = leaf_of(facts, widenings[args.name])
        extents = [{"base": f"0x{base:x}", "size": f"0x{size:x}"}
                   for base, size in leaves]
        return json.dumps(dict(
            name=args.name, hart=facts.owner_hart if domain == facts.owner
            else facts.served_hart, rights=["read", "write"],
            leaves=extents, **extents[0]), indent=1, sort_keys=True) + "\n"
    if args.command == "dtb":
        return row_tree(args, facts, test_row(args))
    return row_expectation(args, facts, test_row(args))


def main(argv):
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--scratch")
    parser.add_argument("--no-removals", action="store_true")
    commands = parser.add_subparsers(dest="command")
    named = {name: commands.add_parser(name) for name in (
        "words", "judge", "rows", "widen", "dtb", "header", "expect",
        "disk", "twins", "machine", "counts")}
    named["twins"].add_argument("--tests", required=True)
    named["twins"].add_argument("--runs", action="append", required=True)
    named["machine"].add_argument("--tests", required=True)
    for option in ("tests", "runs", "own", "cases"):
        named["counts"].add_argument(f"--{option}", required=option != "cases")
    named["machine"].add_argument("--row", required=True)
    for name in ("words", "judge", "widen", "dtb", "expect"):
        for option in ("scenario", "description", "layout", "unit-layout",
                       "unit-header"):
            named[name].add_argument(f"--{option}", required=True)
        named[name].add_argument("--test-header")
    for name in ("words", "judge", "rows", "widen", "dtb", "expect"):
        named[name].add_argument("--tests", required=name not in (
            "words", "judge"))
    for name in ("words", "judge", "dtb", "expect", "disk"):
        named[name].add_argument("--row", required=name in ("dtb", "expect",
                                                            "disk"))
    named["disk"].add_argument("--tests", required=True)
    named["disk"].add_argument("--test-header")
    named["disk"].add_argument("--disk", required=True)
    named["dtb"].add_argument("--raw-pinned")
    for name in ("words", "judge", "widen", "dtb", "header", "expect"):
        named[name].add_argument("--out", required=True)
    named["widen"].add_argument("--name", required=True)
    named["dtb"].add_argument("--domain", type=int, choices=(0, 1),
                              required=True)
    named["dtb"].add_argument("--check", action="store_true")
    for name, options in (("dtb", ("pinned", "dtc")),
                          ("header", ("scenario-header", "config")),
                          ("expect", ("expect",)),
                          ("judge", ("oracle", "console", "disk"))):
        for option in options:
            named[name].add_argument(f"--{option}", required=True)
    for name in ("header", "expect"):
        for option in ("kernel", "pinned0", "pinned1", "dtb0", "dtb1"):
            named[name].add_argument(f"--{option}", required=True)
    named["judge"].add_argument("--stop", choices=STOPS, default="auto")
    named["judge"].add_argument("--sources")
    args = parser.parse_args(argv[1:])
    if args.self_test:
        if not args.scratch or args.command:
            parser.error("--self-test requires --scratch and no command")
        return self_test(args.scratch, not args.no_removals)
    if args.command in ("rows", "widen", "dtb", "header", "expect", "words"):
        try:
            text = json.dumps(words_file(Facts(args), test_row(args)),
                              indent=1) + "\n" if args.command == "words" \
                else build_input(args)
        except (Refused, OSError, ValueError, KeyError) as error:
            print(f"BE_MVP_IO: FAIL {error}", file=sys.stderr)
            return 1
        if args.command == "rows":
            sys.stdout.write(text)
        elif text is not None:
            write_new(args.out, text)
        return 0
    if args.command == "machine":
        # A row's machine, for tests/run-qemu.sh: its declaration's name.
        try:
            sys.stdout.write(test_row(args).get("machine", MACHINES[0]) +
                             "\n")
        except (Refused, OSError) as error:
            print(f"BE_MVP_IO: FAIL {error}", file=sys.stderr)
            return 1
        return 0
    if args.command == "twins":
        try:
            text, passed = twins(args.tests, [pathlib.Path(path)
                                              for path in args.runs])
        except (Refused, OSError) as error:
            text, passed = f"BE_MVP_IO_TWINS: FAIL {error}\n", False
        sys.stdout.write(text)
        return 0 if passed else 1
    if args.command == "counts":
        try:
            text, passed = counts(args.tests, args.runs, args.own,
                                  args.cases or CASES)
        except (Refused, OSError) as error:
            text, passed = f"BE_MVP_IO_COUNTS: FAIL {error}\n", False
        sys.stdout.write(text)
        return 0 if passed else 1
    if args.command == "disk":
        try:
            write_disk(args)
        except (Refused, OSError) as error:
            print(f"BE_MVP_IO: FAIL {error}", file=sys.stderr)
            return 1
        return 0
    if args.command == "judge":
        try:
            text = judge_files(args)
        except Refused as error:
            text = f"BE_MVP_IO: FAIL {error}\n"
        write_new(args.out, text)
        return 0 if text.splitlines()[-1].startswith("BE_MVP_IO: PASS") \
            else 1
    parser.error("a command, or --self-test")
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
