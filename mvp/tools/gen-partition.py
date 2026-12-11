#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jmorris@namei.org>
"""Generate be-partition-v1 descriptors from a scenario and the layout.

Inputs are exactly scenario.json and mvp-layout.h. The policy authority
report is deliberately not an input: the independent checker compares the
scenario-derived declared pages with that report.

A be-mvp-scenario-v4 scenario's units (planning/mvp-m15-design.md, 4.3)
add, for each record of a unit's registers, an extent of content
device-registers, named <unit>-registers-<n>, in its owner's profile with
the record's rights, never execute; a devices row naming them; and its
routes' sources, after own-timer, in its owner's hart's interrupts.

A test image of io-service (M15-3f; --test-widen FILE, from
tests/check-io.py widen) has one hart's profile widened, read and write,
over each of the leaves that FILE lists, its row's leaf switch's (one,
or SERVED_GATE's two): refused unless its output directory is a test
image's (io-tests/<its name>), its one --image is its name, and FILE's
extent is one of those leaves; each leaf an extent that is that leaf
already (the unit's own), or a new one, test-<name>, then test-<name>-2
and on; a shared row of kind test-widen for each such extent that two
harts then hold; and the widening recorded in the descriptor, so in its
identity.

A be-mvp-scenario-v6 scenario (planning/mvp-m18-design.md, 4.3 and 4.7:
restart) has, for each restartable VS domain, its pristine copy: one
4 MiB extent of content pristine-copy, named g<d>-pristine, in the free
memory between the staging reserve and the first VS domain's window, in
its own hart's profile alone, read; and each VS-domain hart's interrupts
are own-timer, then own-software (the doorbell, hvip.VSSIP), hart 0's
own-timer alone.
"""

import argparse
import copy
import hashlib
import json
import os
import pathlib
import re
import shutil
import sys

sys.dont_write_bytecode = True
MVP = pathlib.Path(__file__).resolve().parents[1]
SCHEMA = "be-partition-v1"
AUTH_SCHEMA = "be-partition-authority-v1"
RIGHTS = ("read", "write", "execute")
NAME = re.compile(r"[a-z][a-z0-9-]{0,63}\Z")
SOURCE = re.compile(r"[a-z][a-z0-9:.-]{0,63}\Z")
V4, V5 = "be-mvp-scenario-v4", "be-mvp-scenario-v5"
V6 = "be-mvp-scenario-v6"
# A pristine copy's size (planning/mvp-m18-design.md, 4.3).
PRISTINE_BYTES = 0x400000
HEX = re.compile(r"0x(?:0|[1-9a-f][0-9a-f]*)\Z")
DEFINE = re.compile(
    r"#define\s+BE_MVP_([A-Z0-9_]+)\s+BE_MVP_C\((0x[0-9a-f]+|[0-9]+)\)\s*\Z"
)
ANY_DEFINE = re.compile(r"#define\s+BE_MVP_([A-Z0-9_]+)\b")
DIRECTIVE = re.compile(r"#\s*(if|ifdef|ifndef|elif|else|endif)\b")
USED = {
    "HARTS", "CONTROL_HART", "DOMAIN0_HART", "DOMAIN1_HART",
    "MONITOR_CONTROL_TEXT_HPA", "MONITOR_CONTROL_TEXT_BYTES",
    "MONITOR_SHARED_TEXT_HPA", "MONITOR_SHARED_TEXT_BYTES",
    "MONITOR_DOMAIN_TEXT_HPA", "MONITOR_DOMAIN_TEXT_BYTES",
    "CONTROL_PROFILE_HPA", "CONTROL_PROFILE_BYTES",
    "CONTROL_DATA_HPA", "CONTROL_DATA_BYTES", "DIAGNOSTIC_HPA",
    "DIAGNOSTIC_BYTES", "CONTROL_STACK_HPA", "CONTROL_STACK_BYTES",
    "G0_ROOT_HPA", "G1_ROOT_HPA", "GUEST_POOL_BYTES",
    "G0_PUBLISHED_HPA", "G1_PUBLISHED_HPA", "PUBLISHED_BYTES",
    "G0_CONTROL_MAILBOX_HPA", "G1_CONTROL_MAILBOX_HPA",
    "CONTROL_MAILBOX_BYTES", "READ_CLUSTER_BYTES",
    "G0_HART_MAILBOX_HPA", "G1_HART_MAILBOX_HPA",
    "HART_MAILBOX_BYTES", "G0_BLOCK_HPA", "G1_BLOCK_HPA", "BLOCK_BYTES",
    "MVP_CONTROL_TEXT_HPA", "MVP_CONTROL_TEXT_BYTES",
    "MVP_DOMAIN_TEXT_HPA", "MVP_DOMAIN_TEXT_BYTES",
    "PARK_HPA", "PARK_BYTES", "MVP_SEALED_HPA", "MVP_SEALED_BYTES",
    "MVP_LOG_HPA", "MVP_LOG_BYTES", "G0_HPA", "G1_HPA", "GUEST_BYTES",
    "CONTROL_CONFINED_ENTRY_HPA", "G0_CONFINED_ENTRY_HPA",
    "G1_CONFINED_ENTRY_HPA", "PARK_ENTRY_HPA", "STAGING_HPA",
    "STAGING_BYTES",
}


class Refused(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise Refused(message)


def strict_json(path):
    def pairs(values):
        out = {}
        for key, value in values:
            require(key not in out, f"{path}: duplicate JSON key {key!r}")
            out[key] = value
        return out

    return json.loads(pathlib.Path(path).read_bytes(), object_pairs_hook=pairs)


def canonical(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"),
                       ensure_ascii=False) + "\n").encode()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def parse_layout(path):
    """Read only top-level literal definitions.

    D-5's unnamed-memory rule permits an alignment-padding extent only when
    it is the empty remainder of one role's own power-of-two cluster. The
    checker proves from the linked ELF that no file-backed allocated byte is
    in such an extent.
    """
    found = {name: [] for name in USED}
    branches = []
    guard_seen = False
    for number, raw in enumerate(pathlib.Path(path).read_text(
            encoding="utf-8").splitlines(), 1):
        line = raw.strip()
        directive = DIRECTIVE.match(line)
        if directive:
            kind = directive.group(1)
            if kind in ("if", "ifdef", "ifndef"):
                include_guard = (not branches and not guard_seen and
                                 line == "#ifndef BE_MVP_LAYOUT_H")
                guard_seen |= include_guard
                branches.append((include_guard,
                                 (branches[-1][1] if branches else False) or
                                 not include_guard))
            elif kind in ("else", "elif"):
                require(branches, f"{path}:{number}: unmatched #{kind}")
                branches[-1] = (False, True)
            elif kind == "endif":
                require(branches, f"{path}:{number}: unmatched #endif")
                branches.pop()
            continue
        any_define = ANY_DEFINE.match(line)
        if any_define and any_define.group(1) in USED:
            literal = DEFINE.fullmatch(line)
            found[any_define.group(1)].append((
                number, branches[-1][1] if branches else False,
                int(literal.group(2), 0) if literal and
                literal.group(1) == any_define.group(1) else None))
    require(not branches, f"{path}: unterminated preprocessor branch")
    values = {}
    for name, rows in found.items():
        require(len(rows) == 1, f"{path}: BE_MVP_{name} is defined "
                f"{len(rows)} times, not once")
        number, conditional, value = rows[0]
        require(not conditional, f"{path}:{number}: BE_MVP_{name} is inside "
                "a conditional other than the include guard")
        require(value is not None, f"{path}:{number}: BE_MVP_{name} is not "
                "one literal BE_MVP_C value")
        values[name] = value
    return values


def number(value, label):
    require((type(value) is int and value >= 0) or
            (isinstance(value, str) and HEX.fullmatch(value)),
            f"{label}: {value!r} is not a nonnegative integer")
    return value if type(value) is int else int(value, 16)


def ordered_rights(value, label, empty=False):
    require(isinstance(value, list) and (empty or value) and
            value == [right for right in RIGHTS if right in value] and
            len(value) == len(set(value)), f"{label}: rights are not in "
            f"{RIGHTS} order")
    return tuple(value)


def power(value):
    return value > 0 and value & (value - 1) == 0


def extent(name, base, size, content):
    require(NAME.fullmatch(name) and power(size) and base % size == 0,
            f"extent {name}: {base:#x}+{size:#x} is not aligned power-of-two")
    return {"name": name, "base": hex(base), "size": hex(size),
            "content": content}


def decompose(base, size, prefix):
    rows = []
    end = base + size
    index = 1
    while base < end:
        remaining = end - base
        piece = 1 << (remaining.bit_length() - 1)
        while base % piece:
            piece >>= 1
        rows.append(extent(f"{prefix}-{index}", base, piece, "padding"))
        base += piece
        index += 1
    return rows


def complement(cluster_base, cluster_size, occupied, prefix):
    end = cluster_base + cluster_size
    cursor = cluster_base
    out = []
    for base, size in sorted(occupied):
        require(cluster_base <= base and base + size <= end and cursor <= base,
                f"{prefix}: occupied extents overlap or leave the cluster")
        if cursor < base:
            out += decompose(cursor, base - cursor, prefix)
        cursor = base + size
    if cursor < end:
        out += decompose(cursor, end - cursor, prefix)
    return out


def domain_rows(scenario, layout):
    domains = scenario.get("domains")
    require(isinstance(domains, list) and len(domains) == 2,
            "scenario: domains is not the two VS domains")
    by_index = {}
    for row in domains:
        require(isinstance(row, dict) and type(row.get("index")) is int and
                row["index"] in (0, 1) and row["index"] not in by_index,
                "scenario: VS domain indices are not 0 and 1")
        by_index[row["index"]] = row
    require(set(by_index) == {0, 1}, "scenario: missing VS domain")
    out = []
    for index in range(2):
        row = by_index[index]
        window = row.get("window")
        require(isinstance(window, dict), f"domains[{index}]: no window")
        item = {
            "index": index,
            "name": row.get("name"),
            "hart": row.get("hart"),
            "block": number(row.get("block"), f"domains[{index}].block"),
            "base": number(window.get("hpa"), f"domains[{index}].window.hpa"),
            "size": number(window.get("bytes"),
                           f"domains[{index}].window.bytes"),
            "console_input": row.get("console_input"),
        }
        require(isinstance(item["name"], str) and
                re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", item["name"]) and
                item["hart"] == layout[f"DOMAIN{index}_HART"] and
                item["block"] == layout[f"G{index}_BLOCK_HPA"] and
                item["base"] == layout[f"G{index}_HPA"] and
                item["size"] == layout["GUEST_BYTES"] and
                type(item["console_input"]) is bool,
                f"domains[{index}] differs from the layout or lacks "
                "console_input")
        out.append(item)
    return out


def declared_pages(scenario, domains):
    names = {row["name"]: row["index"] for row in domains}
    pages = []
    if "pages" in scenario:
        for at, row in enumerate(scenario["pages"]):
            require(isinstance(row, dict) and row.get("index") == at and
                    isinstance(row.get("rights"), list) and
                    len(row["rights"]) == 2, f"pages[{at}] is malformed")
            rights = [ordered_rights(value, f"pages[{at}].rights[{index}]",
                                     empty=True)
                      for index, value in enumerate(row["rights"])]
            writer = row.get("writer")
            reader = row.get("reader")
            require(writer is None or writer in (0, 1), f"pages[{at}].writer")
            require(reader in (0, 1), f"pages[{at}].reader")
            pages.append({
                "name": row.get("name"), "kind": row.get("kind"),
                "base": number(row.get("hpa"), f"pages[{at}].hpa"),
                "size": number(row.get("bytes"), f"pages[{at}].bytes"),
                "writer": writer, "reader": reader, "rights": rights,
            })
    elif "channels" in scenario:
        objects = {row.get("name"): row for row in scenario.get("objects", [])
                   if isinstance(row, dict)}
        for at, row in enumerate(scenario["channels"]):
            obj = objects.get(row.get("object"))
            require(obj is not None and row.get("writer") in names and
                    row.get("reader") in names, f"channels[{at}] is malformed")
            writer, reader = names[row["writer"]], names[row["reader"]]
            rights = [tuple(), tuple()]
            rights[writer] = ordered_rights(row.get("writer_rights"),
                                            f"channels[{at}].writer_rights")
            rights[reader] = ordered_rights(row.get("reader_rights"),
                                            f"channels[{at}].reader_rights")
            pages.append({
                "name": row["object"], "kind": "channel",
                "base": number(obj.get("hpa"), f"objects[{row['object']}].hpa"),
                "size": number(obj.get("bytes"),
                               f"objects[{row['object']}].bytes"),
                "writer": writer, "reader": reader, "rights": rights,
            })
    for at, page in enumerate(pages):
        require(isinstance(page["name"], str) and re.fullmatch(
                    r"[A-Za-z_][A-Za-z0-9_]*", page["name"]) and
                page["kind"] in ("channel", "secret") and
                power(page["size"]) and page["base"] % page["size"] == 0,
                f"declared page {at} has an invalid extent")
        page["extent"] = page["name"].replace("_", "-")
        require(NAME.fullmatch(page["extent"]),
                f"declared page {at} has no canonical extent name")
        writers = [index for index, rights in enumerate(page["rights"])
                   if "write" in rights]
        require(writers == ([] if page["writer"] is None else [page["writer"]]),
                f"declared page {at}: writer and rights disagree")
    return pages


def unit_rows(scenario, domains):
    """A v4 scenario's units: each one's name, its owner's index and hart,
    its registers' extents with their rights, and its routes' sources."""
    if scenario.get("schema") != V4:
        return []
    units = scenario.get("units")
    require(isinstance(units, list) and units, "scenario: v4 has no units")
    out = []
    for at, unit in enumerate(units):
        label = f"units[{at}]"
        require(isinstance(unit, dict) and isinstance(unit.get("name"), str)
                and NAME.fullmatch(unit["name"]) and unit.get("owner") in
                (0, 1) and isinstance(unit.get("registers"), list) and
                isinstance(unit.get("routes"), list),
                f"{label}: name, owner, registers, or routes")
        registers = []
        for index, row in enumerate(unit["registers"]):
            where = f"{label}.registers[{index}]"
            require(isinstance(row, dict) and row.get("domain") ==
                    unit["owner"], f"{where} is not in its owner's root")
            held = ordered_rights(row.get("rights"), f"{where}.rights")
            require("execute" not in held, f"{where}: registers execute")
            registers.append((extent(
                f"{unit['name']}-registers-{index + 1}",
                number(row.get("hpa"), f"{where}.hpa"),
                number(row.get("bytes"), f"{where}.bytes"),
                "device-registers"), held))
        sources = [isinstance(row, dict) and row.get("source")
                   for row in unit["routes"]]
        require(all(isinstance(name, str) and SOURCE.fullmatch(name)
                    for name in sources) and
                len(set(sources)) == len(sources) and not {
                    "own-timer", "own-software"} & set(sources),
                f"{label}: a route's source is malformed or twice")
        out.append({"name": unit["name"], "index": unit["owner"],
                    "hart": domains[unit["owner"]]["hart"],
                    "registers": registers, "sources": sources})
    return out


def states_rows(scenario):
    """A v5 scenario's extents (planning/mvp-m16-design.md, 4.2): each a
    changed VS domain's states page and further G-stage pools, named
    g<d>-states (so at most one for each VS domain) and read by its own
    hart alone; in the units' shape, for extents() and profile_rows()."""
    if scenario.get("schema") != V5:
        return []
    rows = scenario.get("extents")
    require(isinstance(rows, list) and all(
        isinstance(row, dict) and set(row) == {"domain", "hpa", "bytes"} and
        type(row["domain"]) is int and row["domain"] in (0, 1)
        for row in rows),
            "scenario: v5's extents are not {domain, hpa, bytes} rows")
    return [{"index": row["domain"], "registers": [(extent(
        f"g{row['domain']}-states", number(row["hpa"], "extents.hpa"),
        number(row["bytes"], "extents.bytes"), "gstage-states"),
        ("read",))]} for row in rows]


def pristine_rows(scenario, layout):
    """A v6 scenario's pristine copies (planning/mvp-m18-design.md, 4.3):
    for each restartable VS domain, once, a PRISTINE_BYTES extent
    g<d>-pristine between the staging reserve's end and the first VS
    domain's window, read by its own hart alone; in the units' shape, for
    extents() (which refuses one that meets another extent) and
    profile_rows()."""
    if scenario.get("schema") != V6:
        return []
    rows = scenario.get("restartable")
    require(isinstance(rows, list) and all(
        isinstance(row, dict) and set(row) == {"domain", "hpa", "bytes"} and
        type(row["domain"]) is int and row["domain"] in (0, 1)
        for row in rows),
            "scenario: v6's restartable is not {domain, hpa, bytes} rows")
    named = [row["domain"] for row in rows]
    require(len(set(named)) == len(named),
            "scenario: a VS domain is restartable twice")
    out, free = [], (layout["STAGING_HPA"] + layout["STAGING_BYTES"],
                     layout["G0_HPA"])
    for row in rows:
        name = f"g{row['domain']}-pristine"
        base = number(row["hpa"], "restartable.hpa")
        size = number(row["bytes"], "restartable.bytes")
        require(size == PRISTINE_BYTES,
                f"{name} is not {PRISTINE_BYTES:#x} bytes")
        require(free[0] <= base and base + size <= free[1], f"{name} is not "
                "between the staging reserve and the first window")
        out.append({"index": row["domain"], "registers": [(extent(
            name, base, size, "pristine-copy"), ("read",))]})
    return out


def extents(layout, domains, pages, units=()):
    rows = [
        extent("monitor-control-code", layout["MONITOR_CONTROL_TEXT_HPA"],
               layout["MONITOR_CONTROL_TEXT_BYTES"], "monitor-control"),
        extent("monitor-shared-code", layout["MONITOR_SHARED_TEXT_HPA"],
               layout["MONITOR_SHARED_TEXT_BYTES"], "monitor-shared"),
        extent("monitor-vs-code", layout["MONITOR_DOMAIN_TEXT_HPA"],
               layout["MONITOR_DOMAIN_TEXT_BYTES"], "monitor-vs"),
        extent("control-data", layout["CONTROL_DATA_HPA"],
               layout["CONTROL_DATA_BYTES"], "control-data"),
        extent("diagnostic", layout["DIAGNOSTIC_HPA"],
               layout["DIAGNOSTIC_BYTES"], "diagnostic"),
        extent("control-stack", layout["CONTROL_STACK_HPA"],
               layout["CONTROL_STACK_BYTES"], "control-stack"),
    ]
    control_occupied = [(int(row["base"], 16), int(row["size"], 16))
                        for row in rows if row["name"] in (
                            "control-data", "diagnostic", "control-stack")]
    padding = complement(layout["CONTROL_PROFILE_HPA"],
                         layout["CONTROL_PROFILE_BYTES"], control_occupied,
                         "control-padding")
    require([(row["base"], row["size"]) for row in padding] == [
        (hex(layout["DIAGNOSTIC_HPA"] + layout["DIAGNOSTIC_BYTES"]), "0x1000"),
        (hex(layout["CONTROL_STACK_HPA"] + layout["CONTROL_STACK_BYTES"]),
         "0x2000")], "control padding is not M11-3's two empty remainders")
    padding[0]["name"] = "control-padding"
    padding[1]["name"] = "control-tail"
    rows += padding
    for index in range(2):
        pool = extent(f"g{index}-gstage-pool", layout[f"G{index}_ROOT_HPA"],
                      layout["GUEST_POOL_BYTES"], "gstage-pool")
        published = extent(f"g{index}-published",
                           layout[f"G{index}_PUBLISHED_HPA"],
                           layout["PUBLISHED_BYTES"], "published")
        mailbox = extent(f"g{index}-control-mailbox",
                         layout[f"G{index}_CONTROL_MAILBOX_HPA"],
                         layout["CONTROL_MAILBOX_BYTES"], "control-mailbox")
        rows += [pool, published]
        pads = complement(layout[f"G{index}_ROOT_HPA"],
                          layout["READ_CLUSTER_BYTES"],
                          [(int(row["base"], 16), int(row["size"], 16))
                           for row in (pool, published, mailbox)],
                          f"g{index}-read-padding")
        require(len(pads) == 2, f"G{index} read cluster padding changed")
        rows += pads + [mailbox]
    for index in range(2):
        rows += [
            extent(f"g{index}-hart-mailbox",
                   layout[f"G{index}_HART_MAILBOX_HPA"],
                   layout["HART_MAILBOX_BYTES"], "hart-mailbox"),
            extent(f"g{index}-private", layout[f"G{index}_BLOCK_HPA"],
                   layout["BLOCK_BYTES"], "vs-private"),
        ]
    rows += [
        extent("mvp-control-code", layout["MVP_CONTROL_TEXT_HPA"],
               layout["MVP_CONTROL_TEXT_BYTES"], "mvp-control"),
        extent("mvp-vs-code", layout["MVP_DOMAIN_TEXT_HPA"],
               layout["MVP_DOMAIN_TEXT_BYTES"], "mvp-vs"),
        extent("park-entry", layout["PARK_HPA"], layout["PARK_BYTES"],
               "park-entry"),
        extent("sealed-configuration", layout["MVP_SEALED_HPA"],
               layout["MVP_SEALED_BYTES"], "sealed-configuration"),
        extent("measurement-log", layout["MVP_LOG_HPA"],
               layout["MVP_LOG_BYTES"], "measurement-log"),
    ]
    for row in domains:
        rows.append(extent(f"g{row['index']}-window", row["base"], row["size"],
                           "vs-domain-memory"))
    for page in pages:
        rows.append(extent(page["extent"], page["base"], page["size"],
                           "declared-page"))
    for unit in units:
        for row, _ in unit["registers"]:
            base, size = int(row["base"], 16), int(row["size"], 16)
            require(not any(base < int(other["base"], 16) +
                            int(other["size"], 16) and
                            int(other["base"], 16) < base + size
                            for other in rows),
                    f"extent {row['name']} meets another extent")
            rows.append(row)
    require(len({row["name"] for row in rows}) == len(rows),
            "extent names are not unique")
    return sorted(rows, key=lambda row: (int(row["base"], 16),
                                         int(row["size"], 16), row["name"]))


def access(name, rights):
    return {"extent": name, "rights": list(rights)}


def profile_rows(extent_rows, domains, pages, units=()):
    address = {row["name"]: int(row["base"], 16) for row in extent_rows}
    rx, rw, r, rwx = ("read", "execute"), ("read", "write"), ("read",), \
        ("read", "write", "execute")
    control = [
        access("monitor-control-code", rx), access("monitor-shared-code", rx),
        access("control-data", rw), access("diagnostic", rw),
        access("control-padding", rw), access("control-stack", rw),
        access("control-tail", rw), access("g0-control-mailbox", rw),
        access("g1-control-mailbox", rw), access("g0-hart-mailbox", r),
        access("g1-hart-mailbox", r), access("mvp-control-code", rx),
        access("sealed-configuration", r), access("measurement-log", r),
    ]
    profiles = [{"name": "control", "hart": 0, "access": control}]
    for index in range(2):
        rows = [
            access("monitor-shared-code", rx), access("monitor-vs-code", rx),
            access(f"g{index}-gstage-pool", r),
            access(f"g{index}-published", r),
            access(f"g{index}-read-padding-1", r),
            access(f"g{index}-read-padding-2", r),
            access(f"g{index}-control-mailbox", r),
            access(f"g{index}-hart-mailbox", rw),
            access(f"g{index}-private", rw), access("mvp-vs-code", rx),
            access(f"g{index}-window", rwx),
        ]
        rows += [access(page["extent"], page["rights"][index])
                 for page in pages if page["rights"][index]]
        rows += [access(row["name"], held) for unit in units
                 if unit["index"] == index for row, held in unit["registers"]]
        profiles.append({"name": f"g{index}", "hart": domains[index]["hart"],
                         "access": rows})
    for profile in profiles:
        profile["access"].sort(key=lambda row: (address[row["extent"]],
                                                row["extent"]))
    return profiles


def combined_count(profile, extents_by_name):
    rows = [(int(extents_by_name[row["extent"]]["base"], 16),
             int(extents_by_name[row["extent"]]["size"], 16),
             tuple(row["rights"])) for row in profile["access"]]
    rows.sort()
    changed = True
    while changed:
        changed, out, at = False, [], 0
        while at < len(rows):
            if at + 1 < len(rows):
                base, size, rights = rows[at]
                other, other_size, other_rights = rows[at + 1]
                total = size + other_size
                if (rights == other_rights and base + size == other and
                        power(total) and base % total == 0):
                    out.append((base, total, rights))
                    at += 2
                    changed = True
                    continue
            out.append(rows[at])
            at += 1
        rows = out
    return len(rows)


def shared_rows(domains, pages):
    r, rw, rx = ["read"], ["read", "write"], ["read", "execute"]
    rows = [
        {"extent": "monitor-shared-code", "kind": "immutable",
         "parties": [{"hart": hart, "rights": rx} for hart in range(3)]},
        {"extent": "monitor-vs-code", "kind": "immutable",
         "parties": [{"hart": hart, "rights": rx} for hart in (1, 2)]},
        {"extent": "g0-control-mailbox", "kind": "mailbox", "writer": 0,
         "parties": [{"hart": 0, "rights": rw}, {"hart": 1, "rights": r}]},
        {"extent": "g1-control-mailbox", "kind": "mailbox", "writer": 0,
         "parties": [{"hart": 0, "rights": rw}, {"hart": 2, "rights": r}]},
        {"extent": "g0-hart-mailbox", "kind": "mailbox", "writer": 1,
         "parties": [{"hart": 0, "rights": r}, {"hart": 1, "rights": rw}]},
        {"extent": "g1-hart-mailbox", "kind": "mailbox", "writer": 2,
         "parties": [{"hart": 0, "rights": r}, {"hart": 2, "rights": rw}]},
        {"extent": "mvp-vs-code", "kind": "immutable",
         "parties": [{"hart": hart, "rights": rx} for hart in (1, 2)]},
    ]
    for page in pages:
        parties = [{"hart": domains[index]["hart"], "rights": list(rights)}
                   for index, rights in enumerate(page["rights"]) if rights]
        if len(parties) > 1:
            row = {"extent": page["extent"], "kind": "declared-page",
                   "parties": parties}
            if page["writer"] is not None:
                row["writer"] = domains[page["writer"]]["hart"]
            rows.append(row)
    return rows


def test_widening(path, output):
    """FILE's widening, refused unless OUTPUT is a test image's directory
    and its extent one of its row's leaves."""
    widen = strict_json(pathlib.Path(path))
    require(isinstance(widen, dict) and set(widen) == {
        "name", "hart", "base", "size", "rights", "leaves"} and
            NAME.fullmatch(str(widen["name"])) and widen["hart"] in (1, 2)
            and widen["rights"] == ["read", "write"],
            "test widening: not of its form")
    output = pathlib.Path(output)
    require(output.parent.name == "io-tests" and output.name ==
            widen["name"], "test widening: outside a test image's directory")
    require({"base": widen["base"], "size": widen["size"]} in
            widen["leaves"], "test widening: its extent is none of its "
            "row's leaves")
    return widen


def widened(rows, profiles, widen):
    """The extents and profiles with WIDEN's, each of its leaves an extent
    (named test-NAME, then test-NAME-2 and on, where no extent is that
    leaf already) read and write for its hart; the extents' names."""
    names = []
    for index, leaf in enumerate(widen["leaves"]):
        base, size = int(leaf["base"], 16), int(leaf["size"], 16)
        same = [row["name"] for row in rows if (int(row["base"], 16),
                                                int(row["size"], 16)) ==
                (base, size)]
        if not same:
            require(not any(base < int(row["base"], 16) + int(row["size"],
                                                               16)
                            and int(row["base"], 16) < base + size
                            for row in rows), "test widening: its extent "
                    "meets another")
            same = [f"test-{widen['name']}" + (f"-{index + 1}" if index
                                                 else "")]
            rows = sorted(rows + [extent(same[0], base, size, "test-widen")],
                          key=lambda row: (int(row["base"], 16),
                                           int(row["size"], 16), row["name"]))
        profile = next(row for row in profiles
                       if row["hart"] == widen["hart"])
        require(all(row["extent"] != same[0] for row in profile["access"]),
                "test widening: its hart holds the extent already")
        address = {row["name"]: int(row["base"], 16) for row in rows}
        profile["access"] = sorted(profile["access"] + [access(
            same[0], ("read", "write"))], key=lambda row: (
                address[row["extent"]], row["extent"]))
        names.append(same[0])
    return rows, profiles, names


def descriptor(scenario, layout, image, widen=None):
    require((layout["CONTROL_HART"], layout["DOMAIN0_HART"],
             layout["DOMAIN1_HART"]) == (0, 1, 2),
            "D-6/D-9 require control, G0, and G1 on harts 0, 1, and 2")
    require(scenario.get("schema") in ("be-mvp-scenario-v1",
                                       "be-mvp-scenario-v2",
                                       "be-mvp-scenario-v3", V4, V5, V6) and
            isinstance(scenario.get("name"), str) and
            NAME.fullmatch(scenario["name"]),
            "scenario: unsupported schema or name")
    require(scenario.get("platform") == {
        "harts": layout["HARTS"], "control_hart": layout["CONTROL_HART"],
        "timebase_hz": scenario.get("platform", {}).get("timebase_hz")},
        "scenario platform differs from the layout")
    domains = domain_rows(scenario, layout)
    pages = declared_pages(scenario, domains)
    units = unit_rows(scenario, domains)
    states = units + states_rows(scenario) + pristine_rows(scenario, layout)
    extent_rows = extents(layout, domains, pages, states)
    profiles = profile_rows(extent_rows, domains, pages, states)
    widened_names = []
    if widen:
        extent_rows, profiles, widened_names = widened(extent_rows, profiles,
                                                       widen)
    extents_by_name = {row["name"]: row for row in extent_rows}
    counts = [combined_count(row, extents_by_name) for row in profiles]
    require(max(counts) <= 10, f"profile entry counts {counts} exceed ten")
    variants = {row.get("name"): row for row in scenario.get("variants", [])
                if isinstance(row, dict)}
    require(image == widen["name"] if widen else
            image == scenario["name"] or image in variants,
            f"image {image!r} is not the scenario, one of its variants, or "
            f"its test widening")
    consoles = [row["console_input"] for row in domains]
    if image in variants and "console_input" in variants[image]:
        consoles = variants[image]["console_input"]
        require(isinstance(consoles, list) and len(consoles) == 2 and
                all(type(value) is bool for value in consoles),
                f"variant {image}: console_input is malformed")
    calls = [
        {"role": "control", "allow": [
            {"extension": "0x4442434e", "function": "0x0",
             "argument": "any", "maximum": "0x0"},
        ] + ([{"extension": "0x4442434e", "function": "0x1",
               "argument": "any", "maximum": "0x0"}] if any(consoles)
             else []) + [
            {"extension": "0x53525354", "function": "0x0",
             "argument": 0, "maximum": "0x0"},
        ]},
        {"role": "vs-domain", "allow": []},
        {"role": "parked", "allow": []},
    ]
    harts = [{"hart": 0, "role": "control"}] + [
        {"hart": row["hart"], "role": "vs-domain",
         "vs_domain": row["name"]} for row in domains]
    used = {row["hart"] for row in harts}
    harts += [{"hart": hart, "role": "parked"}
              for hart in range(layout["HARTS"]) if hart not in used]
    harts.sort(key=lambda row: row["hart"])
    lifecycle = [
        {"hart": 0, "initial": "boot-access", "after": "profile",
         "profile": "control", "resume":
             hex(layout["CONTROL_CONFINED_ENTRY_HPA"]),
         "reentry": "reset-only"},
    ] + [
        {"hart": row["hart"], "initial": "boot-access", "after": "profile",
         "profile": f"g{row['index']}",
         "resume": hex(layout[f"G{row['index']}_CONFINED_ENTRY_HPA"]),
         "reentry": "reset-only"} for row in domains
    ] + [{"hart": hart, "initial": "stopped", "after": "stopped"}
         for hart in range(layout["HARTS"]) if hart not in used]
    lifecycle.sort(key=lambda row: row["hart"])
    shared = shared_rows(domains, pages)
    for name in widened_names:
        holders = [{"hart": row["hart"], "rights": held["rights"]}
                   for row in profiles for held in row["access"]
                   if held["extent"] == name]
        if len(holders) > 1:
            shared.append({"extent": name, "kind": "test-widen",
                           "parties": holders})
    addresses = {row["name"]: int(row["base"], 16) for row in extent_rows}
    shared.sort(key=lambda row: (addresses[row["extent"]], row["extent"]))
    # A v6 scenario's doorbell (planning/mvp-m18-design.md, 4.7).
    software = {row["hart"] for row in domains} if scenario[
        "schema"] == V6 else set()
    return {**({"test_widen": widen} if widen else {}),
        "schema": SCHEMA, "scenario": scenario["name"], "image": image,
        "harts": harts, "extents": extent_rows, "profiles": profiles,
        "shared": shared, "lifecycle": lifecycle, "calls": calls,
        "interrupts": [{"hart": hart, "sources": ["own-timer"] + (
            ["own-software"] if hart in software else []) + [
            source for unit in units if unit["hart"] == hart
            for source in unit["sources"]] if hart in used else []}
                       for hart in range(layout["HARTS"])],
        "devices": [{"unit": unit["name"], "hart": unit["hart"],
                     "extents": [row["name"] for row, _ in unit["registers"]]}
                    for unit in units],
    }


def private_directory(path):
    path = pathlib.Path(path)
    require(not path.exists(), f"output {path} already exists")
    path.mkdir(mode=0o700, parents=True)
    require(path.stat().st_mode & 0o077 == 0, f"output {path} is not private")
    return path


def write_new(path, data):
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    descriptor_fd = os.open(path, flags, 0o600)
    with os.fdopen(descriptor_fd, "wb") as output:
        output.write(data)


def identity_header(identity):
    values = ", ".join(f"0x{byte:02x}" for byte in bytes.fromhex(identity))
    return f"""/* SPDX-License-Identifier: GPL-3.0-only */
/* Copyright (C) 2026 James Morris <jmorris@namei.org> */
#ifndef BE_MVP_PARTITION_IDENTITY_H
#define BE_MVP_PARTITION_IDENTITY_H
#define BE_MVP_PARTITION_IDENTITY_HEX "{identity}"
static const unsigned char be_mvp_partition_identity[32] = {{ {values} }};
#endif
""".encode()


def generate(scenario_path, layout_path, images, output, widen=None):
    scenario_path, layout_path = (pathlib.Path(value).resolve()
                                  for value in (scenario_path, layout_path))
    scenario = strict_json(scenario_path)
    layout = parse_layout(layout_path)
    widen = widen and test_widening(widen, output)
    require(not widen or len(set(images)) == 1, "test widening: one image")
    output = private_directory(output)
    records = []
    for image in sorted(set(images)):
        value = descriptor(scenario, layout, image, widen)
        data = canonical(value)
        identity = digest(data)
        write_new(output / f"{image}.json", data)
        write_new(output / f"{image}-identity.h", identity_header(identity))
        records.append({"image": image, "file": f"partition/{image}.json",
                        "identity": identity})
    try:
        scenario_label = scenario_path.relative_to(MVP).as_posix()
        layout_label = layout_path.relative_to(MVP).as_posix()
    except ValueError as error:
        raise Refused("scenario and layout must be inside mvp/") from error
    authority = {
        "schema": AUTH_SCHEMA,
        "scenario": {"file": scenario_label,
                     "sha256": digest(scenario_path.read_bytes())},
        "layout": {"file": layout_label,
                   "sha256": digest(layout_path.read_bytes())},
        "descriptors": records,
    }
    write_new(output / "authority-report.json", canonical(authority))
    print(f"BE_MVP_PARTITION_GEN: PASS scenario={scenario['name']} "
          f"images={len(records)} max_entries="
          f"{max(combined_count(row, {item['name']: item for item in descriptor(scenario, layout, scenario['name'])['extents']}) for row in descriptor(scenario, layout, scenario['name'])['profiles'])}")


def v4_cases(scenario, layout, scratch):
    """SCENARIO made a v4 one, with one unit of VS domain 1: BAR0's record
    and two routes' sources; its descriptor holds them, and each
    misbehaving copy of the unit is refused. Returns the cases' count."""
    unit = {"name": "unit0", "owner": 1, "registers": [
        {"domain": 1, "gpa": "0x40000000", "hpa": "0x40000000",
         "bytes": "0x4000", "rights": ["read", "write"]}], "routes": [
             {"source": "function-00:02.0:message"}, {"source": "aplic-s:34"}]}
    good = dict(scenario, schema=V4, units=[unit])
    value = descriptor(good, layout, scenario["name"])
    hart = layout["DOMAIN1_HART"]
    require(value["devices"] == [{"unit": "unit0", "hart": hart, "extents":
                                  ["unit0-registers-1"]}] and
            value["interrupts"][hart]["sources"] == [
                "own-timer", "function-00:02.0:message", "aplic-s:34"] and
            {"extent": "unit0-registers-1", "rights": ["read", "write"]} in
            value["profiles"][2]["access"] and
            {"name": "unit0-registers-1", "base": "0x40000000", "size":
             "0x4000", "content": "device-registers"} in value["extents"],
            "v4: the unit's extent, profile row, device, or sources differ")
    window = next(row for row in scenario["domains"]
                  if row["index"] == 1)["window"]["hpa"]
    cases = (("in the other VS domain's root", "domain", 0),
             ("executable", "rights", ["read", "write", "execute"]),
             ("over its owner's window", "hpa", window),
             ("off its alignment", "hpa", "0x40001000"),
             ("a source twice", None, None), ("no unit", None, None))
    for name, key, change in cases:
        bad = copy.deepcopy(unit)
        if key:
            bad["registers"][0][key] = change
        else:
            bad["routes"].append({"source": "aplic-s:34"})
        try:
            descriptor(dict(good, units=[] if name == "no unit" else [bad]),
                       layout, scenario["name"])
        except Refused:
            continue
        raise Refused(f"v4: a unit's registers {name} were accepted")
    return 1 + len(cases) + widen_cases(good, layout, value, scratch)


def widen_cases(good, layout, value, scratch):
    """A widening over the unit's own extent, for hart 1, recorded and
    shared; each misbehaving widening refused. Returns the cases' count."""
    leaf = {"base": "0x40000000", "size": "0x4000"}
    widen = dict(leaf, name="wide-bar0", hart=1, rights=["read", "write"],
                 leaves=[leaf])
    got = descriptor(good, layout, "wide-bar0", widen)
    require(got["test_widen"] == widen and {"extent": "unit0-registers-1",
                                            "rights": ["read", "write"]} in
            got["profiles"][1]["access"] and any(
                row["extent"] == "unit0-registers-1" and row["kind"] ==
                "test-widen" for row in got["shared"]) and
            canonical(got) != canonical(value),
            "widening: not in the profile, the shared rows, or the identity")
    two = [{"base": "0x3010000", "size": "0x1000"},
           {"base": "0x118100000", "size": "0x4000"}]
    got = descriptor(good, layout, "wide-gate", dict(
        two[0], name="wide-gate", hart=1, rights=["read", "write"],
        leaves=two))
    require({"test-wide-gate", "test-wide-gate-2"} <= {
        row["extent"] for row in got["profiles"][1]["access"]} and {
            ("test-wide-gate", "0x3010000"), ("test-wide-gate-2",
                                               "0x118100000")} <= {
            (row["name"], row["base"]) for row in got["extents"]},
            "widening: not each of its leaves an extent of its hart")
    cases = (("a directory not a test image's", {}, "other", "wide-bar0"),
             ("an extent that is no leaf", {"base": "0x40001000",
                                            "size": "0x1000"}, "io-tests",
              "wide-bar0"),
             ("the scenario's own image", {}, "io-tests", good["name"]),
             ("an extent over a window", {"base": "0x114000000", "leaves": [
                 {"base": "0x114000000", "size": "0x4000"}]}, "io-tests",
              "wide-bar0"))
    for name, change, parent, image in cases:
        path = scratch / "widen.json"
        path.write_bytes(canonical(dict(widen, **change)))
        try:
            descriptor(good, layout, image, test_widening(
                path, scratch / parent / "wide-bar0"))
        except Refused:
            continue
        raise Refused(f"widening: {name} was accepted")
    return 1 + len(cases)


def v5_cases(scenario, layout):
    """SCENARIO's extents: each one in the descriptor, read by its own VS
    domain's hart alone; each misbehaving copy refused, the profile of
    more than ten entries among them, and an extent naming VS domain true
    by the rows' own rule. Returns the cases' count."""
    value = descriptor(scenario, layout, scenario["name"])
    rows = scenario["extents"]
    names = {row["name"] for row in value["extents"]
             if row["content"] == "gstage-states"}
    require(sorted((profile["hart"], row["extent"], row["rights"])
                   for profile in value["profiles"]
                   for row in profile["access"] if row["extent"] in names) ==
            sorted((layout[f"DOMAIN{row['domain']}_HART"],
                    f"g{row['domain']}-states", ["read"]) for row in rows) and
            all({"name": f"g{row['domain']}-states", "base": row["hpa"],
                 "size": row["bytes"], "content": "gstage-states"} in
                value["extents"] for row in rows),
            "v5: the extents or their profile rows differ")
    first, page = rows[0], scenario["pages"][0]
    window = scenario["domains"][first["domain"]]["window"]["hpa"]
    moved = [dict(row, hpa=hex(int(row["hpa"], 16) + offset))
             for row, offset in ((first, 0x38000), (first, 0x40000),
                                 (page, 0x2000), (page, 0x4000),
                                 (page, 0x6000))]
    extra = [dict(row, index=at + 1, name=f"page_{at + 1}")
             for at, row in enumerate(moved[2:])]
    cases = (("not a power of two", [dict(first, bytes="0x18000")], None),
             ("off its alignment", moved[:1], None),
             ("over its VS domain's window", [dict(first, hpa=hex(
                 int(window, 16) + int(first["bytes"], 16)))], None),
             ("twice for one VS domain", [first, moved[1]], None),
             ("with rights of its own", [dict(first, rights=["read"])], None),
             ("for no VS domain", [dict(first, domain=2)], None),
             ("for VS domain true", [dict(first, domain=True)], None,
              "scenario: v5's extents are not"),
             ("in a profile of eleven entries", rows, [page] + extra))
    for name, extents_, pages, *prefix in cases:
        try:
            descriptor(dict(scenario, extents=extents_,
                            pages=pages or scenario["pages"]),
                       layout, scenario["name"])
        except Refused as error:
            require(str(error).startswith(prefix[0] if prefix else ""),
                    f"v5: an extent {name} is refused otherwise: {error}")
            continue
        raise Refused(f"v5: an extent {name} was accepted")
    return 1 + len(cases)


def v6_cases(scenario, layout):
    """SCENARIO's copies: each in the descriptor, read by its own VS
    domain's hart alone; one for each VS domain, each in its own hart's
    profile; the interrupts, own-software on each VS-domain hart alone; a
    copy that ends at the first VS domain's window, in its own hart's
    profile (the free range's end is inclusive); and each misbehaving copy
    refused for its own reason. Returns the cases' count."""
    def held(value, names):
        return sorted((profile["hart"], row["extent"], row["rights"])
                      for profile in value["profiles"]
                      for row in profile["access"] if row["extent"] in names)

    rows = scenario["restartable"]
    value = descriptor(scenario, layout, scenario["name"])
    hart = {index: layout[f"DOMAIN{index}_HART"] for index in (0, 1)}
    require(held(value, {f"g{row['domain']}-pristine" for row in rows}) ==
            sorted((hart[row["domain"]], f"g{row['domain']}-pristine",
                    ["read"]) for row in rows) and
            all({"name": f"g{row['domain']}-pristine", "base": row["hpa"],
                 "size": row["bytes"], "content": "pristine-copy"} in
                value["extents"] for row in rows),
            "v6: the copies or their profile rows differ")
    require([row["sources"] for row in value["interrupts"]] == [
        ["own-timer", "own-software"] if at in hart.values() else
        ["own-timer"] if at == layout["CONTROL_HART"] else []
        for at in range(layout["HARTS"])], "v6: the interrupts differ")
    both = [{"domain": 0, "hpa": "0x108800000", "bytes": "0x400000"},
            {"domain": 1, "hpa": "0x108c00000", "bytes": "0x400000"}]
    require(held(descriptor(dict(scenario, restartable=both), layout,
                            scenario["name"]), {"g0-pristine",
                                                "g1-pristine"}) == [
        (hart[0], "g0-pristine", ["read"]), (hart[1], "g1-pristine",
                                             ["read"])],
            "v6: a copy for each VS domain is not in its own hart's profile")
    first, top = rows[0], layout["STAGING_HPA"] + layout["STAGING_BYTES"]
    other = dict(first, domain=1 - first["domain"])

    def copies(*rows_):
        return dict(scenario, restartable=list(rows_))
    last = dict(first, hpa=hex(layout["G0_HPA"] - PRISTINE_BYTES))
    own = f"g{first['domain']}-pristine"
    ended = descriptor(copies(last), layout, scenario["name"])
    require(held(ended, {own}) == [(hart[first["domain"]], own, ["read"])] and
            {"name": own, "base": last["hpa"], "size": last["bytes"],
             "content": "pristine-copy"} in ended["extents"],
            "v6: a copy that ends at the first window differs")
    unit = {"name": "unit0", "owner": 1, "registers": [
        {"domain": 1, "gpa": "0x40000000", "hpa": "0x40000000",
         "bytes": "0x4000", "rights": ["read", "write"]}],
            "routes": [{"source": "own-software"}]}
    cases = (("a copy of another size", copies(dict(
                 first, bytes="0x200000")), "is not 0x400000 bytes"),
             ("a copy off its alignment", copies(dict(first, hpa=hex(int(
                 first["hpa"], 16) + 0x200000))), "is not aligned"),
             ("a copy over the staging reserve", copies(dict(first, hpa=hex(
                 top - PRISTINE_BYTES // 2))), "is not between"),
             ("a copy at the first window", copies(dict(first, hpa=hex(
                 layout["G0_HPA"]))), "is not between"),
             ("a copy over another copy", copies(first, other),
              "meets another extent"),
             ("two copies for one VS domain", copies(first, dict(
                 first, hpa=hex(int(first["hpa"], 16) - PRISTINE_BYTES))),
              "restartable twice"),
             ("a copy for no VS domain", copies(dict(first, domain=2)),
              "rows"),
             ("a copy for VS domain true", copies(dict(first, domain=True)),
              "rows"),
             ("a copy with rights of its own", copies(dict(
                 first, rights=["read"])), "rows"),
             ("no restartable", {key: item for key, item in scenario.items()
                                 if key != "restartable"}, "rows"),
             ("a v4 unit's route named own-software", dict(
                 scenario, schema=V4, units=[unit]), "a route's source"))
    for name, changed, reason in cases:
        try:
            descriptor(changed, layout, scenario["name"])
        except Refused as error:
            require(reason in str(error),
                    f"v6: {name} is refused otherwise: {error}")
            continue
        raise Refused(f"v6: {name} was accepted")
    return 4 + len(cases)


def self_test(scenario_path, layout_path, scratch):
    scratch = pathlib.Path(scratch)
    if scratch.exists():
        shutil.rmtree(scratch)
    scratch.mkdir(mode=0o700, parents=True)
    scenario = strict_json(scenario_path)
    layout = parse_layout(layout_path)
    base = descriptor(scenario, layout, scenario["name"])
    require(json.loads(canonical(base)) == base, "canonical round trip")
    require(all(combined_count(row, {item["name"]: item
                                     for item in base["extents"]}) <= 10
                for row in base["profiles"]), "profile count")
    header = pathlib.Path(layout_path).read_text(encoding="utf-8")
    used = next(name for name in sorted(USED)
                if f"#define BE_MVP_{name}" in header)
    duplicate = scratch / "duplicate.h"
    duplicate.write_text(header + f"\n#define BE_MVP_{used} (0x1)\n",
                         encoding="utf-8")
    try:
        parse_layout(duplicate)
    except Refused:
        pass
    else:
        raise Refused("duplicate layout constant was accepted")
    branched = scratch / "branched.h"
    lines = header.splitlines()
    at = next(index for index, line in enumerate(lines)
              if re.match(rf"#define\s+BE_MVP_{re.escape(used)}\s", line))
    lines[at:at + 1] = ["#ifdef __ASSEMBLER__", lines[at], "#else",
                        "/* no alternate value */", "#endif"]
    branched.write_text("\n".join(lines) + "\n", encoding="utf-8")
    try:
        parse_layout(branched)
    except Refused:
        pass
    else:
        raise Refused("branched layout constant was accepted")
    inactive = scratch / "inactive.h"
    lines = header.splitlines()
    at = next(index for index, line in enumerate(lines)
              if re.match(rf"#define\s+BE_MVP_{re.escape(used)}\s", line))
    lines[at:at + 1] = ["#if 0", lines[at], "#endif"]
    inactive.write_text("\n".join(lines) + "\n", encoding="utf-8")
    try:
        parse_layout(inactive)
    except Refused:
        pass
    else:
        raise Refused("inactive layout constant was accepted")
    cases = 4 + v4_cases(scenario, layout, scratch) + (
        v5_cases(scenario, layout) if scenario["schema"] == V5 else 0) + (
        v6_cases(scenario, layout) if scenario["schema"] == V6 else 0)
    shutil.rmtree(scratch)
    print(f"BE_MVP_PARTITION_GEN_SELF_TEST: PASS scenario={scenario['name']} "
          f"cases={cases}")


def main(argv):
    parser = argparse.ArgumentParser()
    parser.add_argument("--scenario", required=True)
    parser.add_argument("--layout", required=True)
    parser.add_argument("--image", action="append", default=[])
    parser.add_argument("--out")
    parser.add_argument("--test-widen")
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--scratch")
    args = parser.parse_args(argv)
    try:
        if args.self_test:
            require(args.scratch, "--self-test requires --scratch")
            self_test(args.scenario, args.layout, args.scratch)
        else:
            require(args.out and args.image, "generation requires --out and "
                    "at least one --image")
            generate(args.scenario, args.layout, args.image, args.out,
                     args.test_widen)
        return 0
    except (Refused, OSError, ValueError, KeyError, TypeError) as error:
        print(f"BE_MVP_PARTITION_GEN: FAIL {error}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
