#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jmorris@namei.org>
"""io-service's judge (planning/mvp-m15-design.md, section 5; M15-3f).

  check-io.py words INPUTS --out WORDS
  check-io.py judge INPUTS --oracle RECORD --console LOG --disk IMAGE
      [--stop auto|none|done|failed] --out RECORD
  check-io.py --self-test --scratch DIR [--no-removals]

  INPUTS: --scenario scenario.json --description DESCRIPTION
      --layout mvp-layout.h --unit-layout mvp-unit-layout.h
      --unit-header mvp-unit.h

Purpose: the witness of every io-service run, read by tests/qemu_oracle.py
with the machine stopped. `words` writes the oracle's words file (schema
be-mvp-oracle-words-v2) of an io-service run: the owner's unit state; the
tables' extent whole (the record, the directory, the MSI page table, the
second-stage root and level-1 table, the queues, and the spare pages);
the IOMMU model's registers; both APLICs' words for sources 34 to 39;
both functions' configuration headers through ECAM; BAR0's CAP, CC,
CSTS, MSI-X table, and pending bits; and each hart's hgeip and mip.
`judge` judges one run by its rules, each a function of the oracle's
record, the capture, and the disk file, and writes its findings, one line
for each rule, and last `BE_MVP_IO: PASS ...` or `BE_MVP_IO: FAIL ...`:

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
          source's configuration and target; each page of those tables
          equal to it word for word.
  blocks  requests inside the reach (5.2 item 3): each block that the
          served VS domain wrote and saw answered ok holds its data in
          the disk file, by the guest's own rule and digest.

A run that cannot be judged (an input missing or malformed, or an oracle
record that is not a complete v2 read) has the one line `BE_MVP_IO: FAIL
<reason>`.

Trust: a test harness reader. It reads only the files that it is given,
writes only --out, and uses the Python standard library only. Its
constants are the RISC-V IOMMU 1.0's, the AIA's, and the NVMe kind's
encodings, restated here apart from tools/gen-scenario.py's.

Scope: QEMU, io-service's runs.
"""

import argparse
import hashlib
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
# queue's error bits; an MSI page-table entry's V and basic mode. The unit's
# GSCID is its own (4.5): its index plus one.
ONE_LEVEL, SV39X4, FLAT, CONTEXT_BYTES = 2, 8, 1, 64
COMMAND_BYTES, RECORD_BYTES, TC_VALID, GSCID = 16, 32, 1, 1
QUEUE_ON, QUEUE_BUSY, CQ_ERRORS, MSI_BASIC = 0x10001, 0x20000, 0xf00, 0x7
IOMMU_REGISTERS = (("capabilities", 0x0, 8), ("ddtp", 0x10, 8),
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


def read_json(path):
    try:
        return json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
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
        reach = unit["masters"][0]["reach"]
        require(len(unit["masters"]) == 1 and len(reach) == 1,
                "the unit has not one master with one reach")
        self.reach = (hex_int(reach[0]["gpa"]), hex_int(reach[0]["hpa"]),
                      hex_int(reach[0]["bytes"]), reach[0]["rights"])
        devices = {device["name"]: device for device in platform["devices"]}
        files = {item["name"]: item for item in platform["interrupt_files"]}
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
        file = files[route["file"]]
        self.target = file["hart"] << TARGET_HART | \
            file["guest"] << TARGET_GUEST | route["identity"]

    @staticmethod
    def base(device, name):
        return hex_int(next(item["base"] for item in device["registers"]
                            if item["name"] == name))


def words_file(facts, row=None):
    """The oracle's words file of an io-service run (4.2), and of a test
    ROW's (3.6)."""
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
        "words": [{"name": "served-entered",
                   "address": f"0x{facts.served_entered:x}",
                   "expected": None}],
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
        "events": [],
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
    """6.2: the unit's stop, as the capture or the declaration has it."""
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
    if stray:
        findings.append(f"the record's page holds a word at +0x"
                        f"{stray[0]:x}, outside its header and steps")
    world["facts_line"]["steps"] = f"{len(parts[0][2])}+{len(parts[1][2])}"
    return findings


def expected_state(facts):
    """6.3, by this judge's encoding: {page: (base, bytes, {offset:
    value})} of the tables, every other word of a page zero, and
    {register: (value, mask)}."""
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
    entries = {"cq": layout["UNIT_CQ_BYTES"] // COMMAND_BYTES,
               "fq": layout["UNIT_FQ_BYTES"] // RECORD_BYTES}
    registers = {
        "iommu-ddtp": (at["DDT"] >> 12 << 10 | ONE_LEVEL, MASK),
        **{f"iommu-{queue}b": (at[queue.upper()] >> 12 << 10 |
                               count.bit_length() - 2, MASK)
           for queue, count in entries.items()},
        "iommu-cqcsr": (QUEUE_ON, QUEUE_ON | QUEUE_BUSY | CQ_ERRORS),
        "iommu-fqcsr": (QUEUE_ON, QUEUE_ON | QUEUE_BUSY),
        "aplic-s-domaincfg": (DOMAINCFG_READ, MASK),
        f"aplic-s-sourcecfg-{facts.source}": (LEVEL_HIGH, MASK),
        f"aplic-s-target-{facts.source}": (facts.target, MASK)}
    return pages, registers


def rule_state(world):
    """5.2 item 4: the state of I32 in force, read back, equal to 6.3's
    encoding."""
    machine = world["machine"]
    pages, registers = expected_state(world["facts"])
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
    if head is None or head != tail:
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
# scenarios/io-service/tests.json (section 3.1): each row's guests' test
# arguments, in the guest's own grammar (guest/mvp-io-args.h, restated
# here); its leaf switches and its widening (a leaf control's profile
# widened over its leaf, tools/gen-partition.py --test-widen); its
# declared end; and
# its rules. The test images' run budget (mvp-io-test.h) bounds the rows
# whose owner never ends.
TESTS_SCHEMA = "be-mvp-io-tests-v1"
GPA_FORM = r"0x(?:0|[1-9a-f][0-9a-f]{0,15})"
ACCESS_FORM = re.compile(rf"(ld|lw|sd|sw):({GPA_FORM})(?::({GPA_FORM}))?")
ITEMS = {"act": ACCESS_FORM, "land": ACCESS_FORM,
         "cfg": re.compile(rf"([01][0-9a-f])\.([0-7]):({GPA_FORM}):"
                           rf"([124]):({GPA_FORM})"),
         "file": re.compile(rf"(store|kload|uload):({GPA_FORM})"
                            rf"(?::({GPA_FORM}))?")}
WIDTHS = {"ld": 8, "lw": 4, "sd": 8, "sw": 4}
SCRIPTS = ("main", "shutdown", "hostile", "pause", "terminate", "none")
ATTACKS = ("withhold", "seq", "status", "size", "head", "data", "fill")
GUEST_KEYS = {"served": {"tree", "script", "act", "land"},
              "service": {"attack", "act", "land", "cfg", "file"}}
ROW_KEYS = {"name", "cases", "control_of", "switches", "widen", "served",
            "service", "end", "counts", "witness", "lands"}
RULE_KEYS = {"word": {"name", "mask", "equal", "differ"}, "canary": set(),
             "snapshot": {"pending", "clear"}, "masked": set(),
             "fill": set(), "sources": set()}
SWITCHES = ("PASS", "LEAF_MODEL", "LEAF_SERVED")
ENDS = {"access-fault": (5, 7), "guest-page-fault": (21, 23)}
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


def check_rule(name, rule, rows_canary):
    require(isinstance(rule, dict) and rule.get("rule") in RULE_KEYS and
            set(rule) - {"rule"} <= RULE_KEYS[rule["rule"]],
            f"row {name}: rule {rule!r} is not of its form")
    if rule["rule"] == "word":
        require(isinstance(rule.get("name"), str) and
                len({"equal", "differ"} & set(rule)) == 1, f"row {name}: a "
                f"word rule names one word and one of equal or differ")
        for key in {"mask", "equal", "differ"} & set(rule):
            hex_int(rule[key])
    if rule["rule"] == "snapshot":
        require(all(isinstance(ident, int) and 0 < ident < 256 for ident in
                    rule.get("pending", []) + rule.get("clear", [])),
                f"row {name}: a snapshot's identities are 1 to 255")
    require(rule["rule"] != "canary" or rows_canary, f"row {name}: canaries "
            f"need the served VS domain's low tree")


def load_tests(path):
    """tests.json's widenings ({name: switch}) and rows ({name: row})."""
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
            SWITCHES) and len(set(switches)) == len(switches) and not {
                "PASS", "LEAF_MODEL"} <= set(switches),
                f"row {name}: its switches")
        widen = row.get("widen")
        require(widen is None or (widen in widenings and all(
            switch == widenings[widen] for switch in switches)),
                f"row {name}: its widening is none of tests.json's, or "
                f"not its leaf's")
        for role in ("served", "service"):
            guest = row.get(role, {})
            require(isinstance(guest, dict) and set(guest) <=
                    GUEST_KEYS[role], f"row {name}: the {role}'s keys")
            for key in set(guest) & set(ITEMS):
                check_items(role, key, guest[key])
        served, service = row.get("served", {}), row.get("service", {})
        require(served.get("tree", "low") == "low" and served.get(
            "script", "main") in SCRIPTS and service.get(
                "attack", "withhold") in ATTACKS, f"row {name}: the served "
                f"VS domain's tree or script, or the service's attack")
        end = row.get("end")
        require(end is None or (isinstance(end, dict) and set(end) == {
            "fail", "domain", "cause"} and end["fail"] in ENDS and
                                end["domain"] in (0, 1) and end["cause"] in
                                ENDS[end["fail"]]), f"row {name}: its end")
        test = name[0] == "t"
        require(test == ("witness" in row) != ("lands" in row) and
                test != ("control_of" in row), f"row {name}: a test has a "
                f"witness, a control its lands and its test")
        for rule in row.get("witness", row.get("lands", [])):
            check_rule(name, rule, served.get("tree") == "low")
        rows[name] = row
    for name, row in rows.items():
        require("control_of" not in row or row["control_of"] in rows and
                row["control_of"][0] == "t", f"row {name}: its test is not "
                f"a test row")
    return widenings, rows


def leaf_of(facts, switch):
    """A leaf switch's (VS domain index, GPA and HPA, bytes)."""
    layout = facts.layout
    if switch == "LEAF_SERVED":
        return (1 - facts.owner, layout["UNIT_BAR_GPA"],
                layout["UNIT_BAR_BYTES"])
    part = "PASS" if switch == "PASS" else "LEAF"
    return (facts.owner, layout[f"IO_T_{part}_GPA"],
            layout[f"IO_T_{part}_BYTES"])


def guest_args(row, role):
    """A role's test arguments, as its bootargs end."""
    guest = row.get(role, {})
    return " ".join([f"be.{key}={guest[key]}" for key in ("script", "attack")
                     if key in guest] + [f"be.{key}=" + ",".join(guest[key])
                                         for key in ITEMS if key in guest])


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
    """The pinned tree's SOURCE with the row's edits (3.2): its bootargs'
    test arguments; the served VS domain's low tree, its memory from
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
    pinned = pathlib.Path(args.pinned).read_bytes()
    role = "service" if args.domain == facts.owner else "served"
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


def row_expectation(args, facts, row):
    """`expect`: io-service's expectation for a test row (3.2): its trees'
    and launch registers' values the row's, its run budget, its image,
    its bootargs and command lines, each domain's init lines, denials,
    and management calls under its script and arguments, its order, and
    its end: a declared fault, a run-timeout where the served VS domain's
    script never ends the owner, or a pass."""
    text = pathlib.Path(args.expect).read_text(encoding="utf-8")
    for old, new in row_hashes(args).items():
        text = text.replace(old, new)
    budget = facts.layout["IO_T_RUN_BUDGET"]
    text = text.replace(f"budget_ticks=0x{facts.layout['RUN_BUDGET']:x}",
                        f"budget_ticks=0x{budget:x}")
    expect = json.loads(text)
    # Each tree's source the row's own (tools/gen-reference.py reads it).
    for item in expect["log"]["ranges"]:
        if item["object"] == "device-tree":
            item["source"] = (f"gen/io-service/tests/{row['name']}/"
                              f"mvp-guest-g{item['domain']}.dtb")
    owner, served = facts.owner, 1 - facts.owner
    script = row.get("served", {}).get("script", "main")
    attack = row.get("service", {}).get("attack", "none")
    calls = {"main": ["pause", "terminate"], "pause": ["pause"],
             "terminate": ["terminate"]}.get(script, [])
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
    new = {served: inits[served][:2] + [
        f"MVPINIT 15 IO role=served pages={pages} script={script}",
        inits[served][3]] + body + inits[served][-3:]}
    new[owner] = inits[owner][:5] + [
        f"MVPINIT 15 IO role=service pages={pages} attack={attack}"] + \
        actor_lines(row, "service") + (
            [f"MVPINIT 16 FILL blocks={blocks} status=0"] if attack == "fill"
            else []) + [inits[owner][6]] + (
                [f"MVPINIT 16 SERVE n={n} op={op} block={block} status=0"
                 for n, op, block in REQUESTS]
                if script in ("main", "shutdown", "hostile") and
                attack != "withhold" else [])
    for domain, role in ((served, "served"), (owner, "service")):
        binding = expect["domains"][domain]
        args_text = guest_args(row, role)
        own = []
        for line in kernel[domain]:
            if args_text and line.endswith("] Kernel command line: " +
                                           binding["bootargs"]):
                line += " <rest>"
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
    if end:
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
    if "widen" in row:
        expect["boundary"]["pair"] = row["widen"]
    if "counts" in row:
        expect["boundary"]["counts"] = row["counts"]
    return json.dumps(expect, indent=1, sort_keys=True) + "\n"


def row_ranges(facts, row):
    """A row's reads beyond every io-service run's (3.6): the canary
    pages, and the owner's snapshot of its guest interrupt file."""
    layout, kinds = facts.layout, {rule["rule"] for rule in row.get(
        "witness", row.get("lands", []))}
    return ([{"name": "canaries",
              "address": f"0x{layout['IO_T_CANARY_HPA']:x}",
              "words": layout["IO_T_CANARY_PAGES"] * 512}]
            if "canary" in kinds else []) + (
                [{"name": "snapshot", "address":
                  f"0x{facts.unit_state + layout['IO_T_SNAP_END']:x}",
                  "words": layout["IO_T_SNAP_WORDS"]}]
                if "snapshot" in kinds else [])


def rule_row(world):
    """The row's own rules (6.1): a test's witness, a control's lands."""
    row, machine, layout = world["row"], world["machine"], \
        world["facts"].layout
    findings = []
    for rule in (row or {}).get("witness", (row or {}).get("lands", [])):
        kind = rule["rule"]
        if kind == "word":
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
            words = machine.ranges["snapshot"][1]
            pending = {ident for ident in range(256)
                       if words[2 + ident // 64] >> ident % 64 & 1}
            findings += [f"identity {ident} is {'not ' * want}pending in "
                         f"the owner's snapshot" for want, key in (
                             (1, "pending"), (0, "clear"))
                         for ident in rule.get(key, [])
                         if (ident in pending) != want]
        elif kind == "masked":
            open_ = [entry for entry in range(65) if not machine.values.get(
                f"bar0-msix-{entry:02d}-3", 0) & 1]
            if open_:
                findings.append(f"MSI-X vectors {open_[:4]} are not masked")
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
    if row:
        world["facts_line"]["row"] = row["name"]
    return findings


RULES = (("stop", rule_stop), ("order", rule_order), ("state", rule_state),
         ("blocks", rule_blocks), ("row", rule_row))


def judge(facts, record, console, disk, stop="auto", row=None,
          sources=()):
    """(findings, lines, facts) of one run; ROW a test row's, and
    SOURCES its boot sources' (SHA-256, path) before its boot."""
    world = {"facts": facts, "machine": Machine(record), "console": console,
             "disk": disk, "stop": stop, "facts_line": {}, "row": row,
             "sources": sources}
    findings, lines = [], []
    for name, rule in RULES:
        found = rule(world)
        findings += [f"{name}: {item}" for item in found]
        lines.append(f"rule {name} {'FAIL' if found else 'ok'}")
    world["facts_line"]["disk_sha256"] = hashlib.sha256(disk).hexdigest()
    return findings, lines, world["facts_line"]


def record_text(findings, lines, line_facts):
    return "".join(f"finding {item}\n" for item in findings) + \
        "".join(f"{line}\n" for line in lines) + \
        f"BE_MVP_IO: {'FAIL' if findings else 'PASS'} rules=" + \
        ",".join(name for name, _ in RULES) + "".join(
            f" {key}={value}" for key, value in line_facts.items()) + "\n"


def judge_files(args):
    facts = Facts(args)
    record = read_json(args.oracle)
    row = test_row(args)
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
                                  row, sources))
    except (KeyError, IndexError, TypeError, ValueError) as error:
        raise Refused(f"the oracle record is not of its form ({error!r})") \
            from error


def write_new(path, text):
    with open(path, "x", encoding="utf-8", newline="\n") as handle:
        handle.write(text)


def self_test(scratch, removals=True):
    """Each rule's misbehaving cases on a machine made from the build's
    inputs; then, unless NO_REMOVALS, a copy of this file without each
    rule, whose self-test must fail."""
    scratch = pathlib.Path(scratch)
    shutil.rmtree(scratch, ignore_errors=True)
    scratch.mkdir(parents=True)
    root = HERE.parent
    args = argparse.Namespace(
        scenario=root / "scenarios/io-service/scenario.json",
        description=root / "platform/io-service.description.json",
        layout=root / "src/mvp-layout.h",
        unit_layout=root / "src/mvp-unit-layout.h",
        unit_header=root / "src/mvp-unit.h",
        test_header=root / "src/mvp-io-test.h")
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
                "snapshot": [0, 0, 0, 0, 0, 1 << 63] + [0] * 4,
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
                                layout["IO_T_SNAP_END"], world["snapshot"])],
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
            ("a test row's canaries", None, row({"rule": "canary"}), None),
            ("a canary word changed", lambda world: world["canaries"]
             .__setitem__(7, 0), row({"rule": "canary"}),
             "1 canary words changed, the first at 0x110000038"),
            ("identity 255 pending in the owner's snapshot", None, row(
                {"rule": "snapshot", "pending": [255], "clear": [254]}),
             None),
            ("identity 255 not pending", lambda world: world.update(
                snapshot=[0] * 10), row({"rule": "snapshot",
                                         "pending": [255]}),
             "identity 255 is not pending"),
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
                    "served"].pop("tree"), "need the served VS domain's")):
        declaration(name, change, wanted)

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

    def words_case():
        path = scratch / "words.json"
        path.write_text(json.dumps(words_file(facts)), encoding="utf-8")
        found = qemu_oracle.words_from_file(path)
        qemu_oracle.OracleConfig(
            8, "k3-like", False, "readable", "readable", "absent",
            0x80000000, 0x200000000, found.words, devices=found.devices,
            platform="io-service", version=found.version,
            ranges=found.ranges, csrs=found.csrs,
            events=found.events).validate()
        counts = (len(found.words), len(found.devices), len(found.ranges),
                  len(found.csrs))
        return counts == (1, 14 + 2 * 15 + 128 + 3 + 264, 2, 16), \
            f"words, registers, ranges, CSR reads {counts}, which the " \
            f"oracle's reader and declaration admit"
    try:
        cases.append(("the words file of an io-service run", *words_case()))
    except qemu_oracle.OracleError as error:
        cases.append(("the words file of an io-service run", False,
                      str(error)))
    failures = sum(not ok for _, ok, _ in cases)
    for name, ok, detail in cases:
        print(f"{'ok  ' if ok else 'FAIL'} {name}: {detail}")
    if removals and not failures:
        failures += removal_test(scratch, cases)
    print(f"BE_MVP_IO_SELF_TEST: {'PASS' if not failures else 'FAIL'} "
          f"cases={len(cases)}")
    return 0 if not failures else 1


def removal_test(scratch, cases):
    """Each rule removed in a copy of this file: the copy's self-test must
    fail, run under a 60-second limit. Returns the count of rules whose
    removal went unseen."""
    text = pathlib.Path(__file__).read_text(encoding="utf-8")
    place = "HERE = pathlib.Path(__file__).resolve().parent\n"
    text = text.replace(place, f"HERE = pathlib.Path({str(HERE)!r})\n", 1)
    unseen = 0
    for name, _ in RULES:
        head = f"def rule_{name}(world):\n"
        copy = scratch / f"without-{name}.py"
        copy.write_text(text.replace(head, head + "    return []\n", 1),
                        encoding="utf-8")
        try:
            status = subprocess.run(
                [sys.executable, "-I", "-B", str(copy), "--self-test",
                 "--scratch", str(scratch / f"without-{name}"),
                 "--no-removals"], capture_output=True, timeout=60,
                check=False).returncode
        except subprocess.TimeoutExpired:
            status = None
        seen = status == 1 and text.count(head) == 1
        unseen += not seen
        cases.append((f"the rule {name} removed", seen,
                      f"the copy's self-test returned {status}"))
        print(f"{'ok  ' if seen else 'FAIL'} the rule {name} removed: the "
              f"copy's self-test returned {status}")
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
        return " ".join(f"{name}:{','.join(row.get('switches', [])) or '-'}"
                        f":{row.get('widen', '-')}" for name, row in
                        load_tests(args.tests)[1].items()) + "\n"
    if args.command == "header":
        return row_header(args)
    facts = Facts(args)
    if args.command == "widen":
        widenings = load_tests(args.tests)[0]
        require(args.name in widenings, f"tests.json has no {args.name}")
        domain, base, size = leaf_of(facts, widenings[args.name])
        extent = {"base": f"0x{base:x}", "size": f"0x{size:x}"}
        return json.dumps(dict(
            name=args.name, hart=facts.owner_hart if domain == facts.owner
            else facts.served_hart, rights=["read", "write"],
            leaves=[extent], **extent), indent=1, sort_keys=True) + "\n"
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
        "words", "judge", "rows", "widen", "dtb", "header", "expect")}
    for name in ("words", "judge", "widen", "dtb", "expect"):
        for option in ("scenario", "description", "layout", "unit-layout",
                       "unit-header"):
            named[name].add_argument(f"--{option}", required=True)
        named[name].add_argument("--test-header")
    for name in ("words", "judge", "rows", "widen", "dtb", "expect"):
        named[name].add_argument("--tests", required=name not in (
            "words", "judge"))
    for name in ("words", "judge", "dtb", "expect"):
        named[name].add_argument("--row", required=name in ("dtb", "expect"))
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
