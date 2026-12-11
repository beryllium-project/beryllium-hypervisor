#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jmorris@namei.org>
"""Independent checker for be-partition-v1, its tree, tables, and image.

--control-hart boot (M11-7, step 1): the tree has no OpenSBI domain for
hart 0, which be_boot alone lists, and the tables no confined table for
it; confined (M11-8, step 2), the default: be_control holds hart 0, and the
tables its confined tables. The tables name their step ("control_hart",
required), and the record names it and binds the tree's and tables'
SHA-256.

A be-mvp-scenario-v4 scenario (planning/mvp-m15-design.md, 4.3): each
record of a unit's registers is an extent of its own, in its owner's
profile alone, never executable, meeting no other extent; the devices row
and each owner's hart's interrupts (own-timer, then its unit's routes'
sources) follow from the units. Its check needs its platform description
(--platform-description), whose identity its record names: no profile
extent meets a fixed register of the description's devices, an
interrupt file, or the tables' extent of src/mvp-unit-layout.h, beside
--layout; and each unit's record is a placed register of one of its
devices, not state of I32, of that register's size, inside a window that
the register names.

A be-mvp-scenario-v6 scenario (planning/mvp-m18-design.md, 4.3 and
4.7): each restartable VS domain's pristine copy, g<d>-pristine, of
content pristine-copy and PRISTINE_BYTES, aligned to its size, lies
between the staging reserve's end and the first VS domain's window,
meets no other extent, and is read by its own hart alone, in no other
profile; the authority report's restartable rows are the copies; and
each VS-domain hart's interrupts are own-timer, then own-software, hart
0's own-timer alone, so that own-software is nowhere else (a unit's
route never names a hart's own interrupt)."""

import argparse
import contextlib
import copy
import dataclasses
import hashlib
import io
import json
import os
import pathlib
import re
import shutil
import struct
import subprocess
import sys

sys.dont_write_bytecode = True
FDT_MAGIC = 0xD00DFEED
BEGIN, END_NODE, PROP, NOP, END = 1, 2, 3, 4, 9
RIGHTS = ("read", "write", "execute")
DEFINE = re.compile(
    r"#define\s+BE_MVP_([A-Z0-9_]+)\s+BE_MVP_C\((0x[0-9a-f]+|[0-9]+)\)\s*\Z"
)
ANY_DEFINE = re.compile(r"#define\s+BE_MVP_([A-Z0-9_]+)\b")
DIRECTIVE = re.compile(r"#\s*(if|ifdef|ifndef|elif|else|endif)\b")
PMP_A, PMP_R, PMP_W, PMP_X, PMP_L = 0x18, 1, 2, 4, 0x80
V4, UNIT_LAYOUT = "be-mvp-scenario-v4", "mvp-unit-layout.h"
V5 = "be-mvp-scenario-v5"
V6 = "be-mvp-scenario-v6"
# A pristine copy's size (planning/mvp-m18-design.md, 4.3).
PRISTINE_BYTES = 0x400000
PLATFORM_SCHEMA = "be-mvp-platform-description-v1"
TABLES = re.compile(r"^#define\s+BE_MVP_UNIT_TABLES_(HPA|BYTES)\s+"
                    r"BE_MVP_C\((0x[0-9a-f]+)\)\s*$", re.M)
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
    "G0_HART_MAILBOX_HPA", "G1_HART_MAILBOX_HPA", "HART_MAILBOX_BYTES",
    "G0_BLOCK_HPA", "G1_BLOCK_HPA", "BLOCK_BYTES",
    "MVP_CONTROL_TEXT_HPA", "MVP_CONTROL_TEXT_BYTES",
    "MVP_DOMAIN_TEXT_HPA", "MVP_DOMAIN_TEXT_BYTES",
    "PARK_HPA", "PARK_BYTES", "MVP_SEALED_HPA", "MVP_SEALED_BYTES",
    "MVP_LOG_HPA", "MVP_LOG_BYTES", "G0_HPA", "G1_HPA", "GUEST_BYTES",
    "MONITOR_HPA", "IMAGE_BYTES", "FEDORA_KERNEL_HPA",
    "STAGING_HPA", "STAGING_BYTES", "MONITOR_BOOT_TEXT_HPA",
    "MONITOR_BOOT_TEXT_BYTES", "MONITOR_INPUT_HPA", "MONITOR_INPUT_BYTES",
    "MVP_BOOT_TEXT_HPA", "MVP_BOOT_TEXT_BYTES", "MVP_BOOT_RODATA_HPA",
    "MVP_BOOT_RODATA_BYTES", "MVP_BOOT_DATA_HPA", "MVP_BOOT_DATA_BYTES",
    "CONTROL_CONFINED_ENTRY_HPA", "G0_CONFINED_ENTRY_HPA",
    "G1_CONFINED_ENTRY_HPA", "PARK_ENTRY_HPA",
}


class Refused(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise Refused(message)


def pairs(values):
    out = {}
    for key, value in values:
        require(key not in out, f"duplicate JSON key {key!r}")
        out[key] = value
    return out


def read_json(path, canonical=False):
    data = pathlib.Path(path).read_bytes()
    value = json.loads(data, object_pairs_hook=pairs)
    if canonical:
        require((json.dumps(value, sort_keys=True, separators=(",", ":")) +
                 "\n").encode() == data, "P-CANON: JSON is not canonical")
    return value, data


def canonical(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":")) +
            "\n").encode()


def sha(path):
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()


def write_new(path, data):
    path = pathlib.Path(path)
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    require(path.parent.stat().st_mode & 0o022 == 0,
            f"record directory {path.parent} is writable by another user")
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    fd = os.open(path, flags, 0o600)
    with os.fdopen(fd, "wb") as output:
        output.write(data)


def parse_layout(path, used=USED, guard="BE_MVP_LAYOUT_H"):
    found = {name: [] for name in used}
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
                                 line == f"#ifndef {guard}")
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
        if any_define and any_define.group(1) in used:
            literal = DEFINE.fullmatch(line)
            found[any_define.group(1)].append((
                number, branches[-1][1] if branches else False,
                int(literal.group(2), 0) if literal and
                literal.group(1) == any_define.group(1) else None))
    require(not branches, f"{path}: unterminated preprocessor branch")
    out = {}
    for name, rows in found.items():
        require(len(rows) == 1, f"BE_MVP_{name} has {len(rows)} definitions")
        line, conditional, value = rows[0]
        require(not conditional, f"BE_MVP_{name} at line {line} is inside "
                "a conditional other than the include guard")
        require(value is not None, f"BE_MVP_{name} at line {line} is not "
                "one literal BE_MVP_C value")
        out[name] = value
    return out


# A v5 scenario's extents' sizes (planning/mvp-m16-design.md, 4.2): those of
# src/mvp-remap.h, the protocol's header beside the layout, by name.
REMAP_USED = {"REMAP_POOL_BYTES", "REMAP_EXTENT_SMALL", "REMAP_EXTENT_LARGE"}


def remap_layout(layout, path, scenario):
    """LAYOUT, and for a v5 scenario REMAP_USED from src/mvp-remap.h, the
    header beside the layout header PATH."""
    return dict(layout, **parse_layout(pathlib.Path(path).with_name(
        "mvp-remap.h"), REMAP_USED, "BE_MVP_REMAP_H")) if scenario.get(
            "schema") == V5 else layout


def num(value, label):
    require(type(value) is int or isinstance(value, str) and
            re.fullmatch(r"0x(?:0|[1-9a-f][0-9a-f]*)", value),
            f"{label}: invalid number {value!r}")
    return value if type(value) is int else int(value, 16)


def rights(value, label, empty=False):
    require(isinstance(value, list) and (empty or value) and
            value == [right for right in RIGHTS if right in value] and
            len(value) == len(set(value)), f"{label}: invalid rights")
    return tuple(value)


def scenario_view(scenario):
    domains = sorted(scenario["domains"], key=lambda row: row["index"])
    require([row["index"] for row in domains] == [0, 1],
            "scenario has no two indexed VS domains")
    names = {row["name"]: row["index"] for row in domains}
    pages = []
    if "pages" in scenario:
        for row in scenario["pages"]:
            pages.append({
                "object": row["name"], "extent": row["name"].replace("_", "-"),
                "base": num(row["hpa"], "page hpa"),
                "size": num(row["bytes"], "page bytes"),
                "gpa": num(row["gpa"], "page gpa"),
                "writer": row.get("writer"), "reader": row["reader"],
                "rights": [rights(value, "page rights", True)
                           for value in row["rights"]],
            })
    elif "channels" in scenario:
        objects = {row["name"]: row for row in scenario["objects"]}
        for row in scenario["channels"]:
            writer, reader = names[row["writer"]], names[row["reader"]]
            held = [tuple(), tuple()]
            held[writer] = rights(row["writer_rights"], "writer rights")
            held[reader] = rights(row["reader_rights"], "reader rights")
            obj = objects[row["object"]]
            pages.append({
                "object": row["object"],
                "extent": row["object"].replace("_", "-"),
                "base": num(obj["hpa"], "channel hpa"),
                "size": num(obj["bytes"], "channel bytes"),
                "gpa": num(row["gpa"], "channel gpa"),
                "writer": writer, "reader": reader, "rights": held,
            })
    return domains, pages


def unit_view(scenario, domains):
    """A v4 scenario's units: each one's name, devices, owner's hart, its
    registers' extents {name: (base, size, rights)}, and its sources."""
    if scenario.get("schema") != V4:
        return []
    units = []
    for unit in scenario["units"]:
        extents = {}
        for index, row in enumerate(unit["registers"]):
            held = rights(row["rights"], "unit register rights")
            require(row["domain"] == unit["owner"] and
                    "execute" not in held, f"unit {unit['name']}: registers "
                    "outside its owner's root, or executable")
            extents[f"{unit['name']}-registers-{index + 1}"] = (
                num(row["hpa"], "register hpa"),
                num(row["bytes"], "register bytes"), held)
        units.append({"name": unit["name"], "devices": unit["devices"],
                      "hart": domains[unit["owner"]]["hart"],
                      "extents": extents, "sources": [
                          row["source"] for row in unit["routes"]]})
    return units


def states_view(scenario, layout):
    """A v5 scenario's extents (planning/mvp-m16-design.md, 4.2 and 4.3),
    each a changed VS domain's states page and further G-stage pools,
    g<d>-states: {name: (index, base, size)}. Which VS domains have one,
    and its size, come from the states: a VS domain's G-stage roots are
    its distinct mappings, and its extent is REMAP_EXTENT_SMALL for one
    further root, REMAP_EXTENT_LARGE for two or three (remap_layout());
    the scenario's extents give their addresses, each VS domain's once,
    with those sizes."""
    if scenario.get("schema") != V5:
        return {}
    require(REMAP_USED <= set(layout), "a v5 scenario is checked with "
            "src/mvp-remap.h beside the layout")
    count, states, rows = len(scenario["domains"]), scenario.get(
        "states"), scenario.get("extents")
    require(isinstance(states, list) and states and all(
        isinstance(state, dict) and isinstance(state.get("rights"), list) and
        all(isinstance(page, list) and len(page) == count
            for page in state["rights"]) for state in states),
            "states are not rights on each page by VS domain")
    roots = [len({json.dumps([page[index] for page in state["rights"]])
                  for state in states}) for index in range(count)]
    small, large, pool = (layout[f"REMAP_{name}"] for name in (
        "EXTENT_SMALL", "EXTENT_LARGE", "POOL_BYTES"))
    wanted = {index: small if own * pool <= small else large
              for index, own in enumerate(roots) if own > 1}
    require(isinstance(rows, list) and all(
        isinstance(row, dict) and set(row) == {"domain", "hpa", "bytes"} and
        type(row["domain"]) is int for row in rows), "states extents are not "
            "{domain, hpa, bytes} rows, each VS domain by its index")
    named = [row["domain"] for row in rows]
    require(len(set(named)) == len(named),
            "a VS domain is named by two states extents")
    require(sorted(named) == sorted(wanted), "states extents are not those "
            "of the VS domains with two G-stage roots or more")
    view = {}
    for row in rows:
        index = row["domain"]
        require(num(row["bytes"], "extent bytes") == wanted[index],
                f"states extent g{index}-states is not {wanted[index]:#x} "
                "bytes, the size that its VS domain's further G-stage roots "
                "take")
        view[f"g{index}-states"] = (index, num(row["hpa"], "extent hpa"),
                                    wanted[index])
    return view


def pristine_view(scenario, layout):
    """A v6 scenario's pristine copies (planning/mvp-m18-design.md, 4.3),
    g<d>-pristine: {name: (index, base, size)}, each restartable VS
    domain's once, of PRISTINE_BYTES; its place is pristine_check()'s."""
    if scenario.get("schema") != V6:
        return {}
    rows = scenario.get("restartable")
    require(isinstance(rows, list) and all(
        isinstance(row, dict) and set(row) == {"domain", "hpa", "bytes"} and
        type(row["domain"]) is int and row["domain"] in (0, 1)
        for row in rows), "restartable is not {domain, hpa, bytes} rows, "
            "each VS domain by its index")
    named = [row["domain"] for row in rows]
    require(len(set(named)) == len(named),
            "a VS domain is restartable twice")
    view = {}
    for row in rows:
        name = f"g{row['domain']}-pristine"
        require(num(row["bytes"], "copy bytes") == PRISTINE_BYTES,
                f"copy {name} is not {PRISTINE_BYTES:#x} bytes")
        view[name] = (row["domain"], num(row["hpa"], "copy hpa"),
                      PRISTINE_BYTES)
    return view


def meeting(got, base, size):
    """Whether an extent of GOT, by name, meets BASE+SIZE."""
    def meets(other):
        start, length = got.get(other, (base + size, 0))
        return start < base + size and base < start + length
    return meets


def read_alone(value, label, meets, hart):
    """Every profile row of the descriptor VALUE that MEETS, by address,
    is HART's and reads alone, and HART's profile holds one (LABEL's
    rule: a states extent's, a copy's)."""
    held = [(row["hart"], rights(access["rights"], "profile rights"))
            for row in value["profiles"] for access in row["access"]
            if meets(access["extent"])]
    for at, kept in held:
        require(at == hart, f"{label} is in hart {at}'s profile")
        require(kept == ("read",),
                f"{label} is not read alone in hart {at}'s profile")
    require(held, f"{label} is not in hart {hart}'s profile")


def states_check(value, scenario, domains, layout):
    """A v5 scenario's extents in the descriptor VALUE, each by its own
    rule, before the profiles' equality: it meets no other extent; it is
    in the free memory after the image; every profile row that meets it,
    by address, is its own VS domain's hart's and reads alone; and that
    hart's profile holds it."""
    got = {row["name"]: (num(row["base"], "extent base"),
                         num(row["size"], "extent size"))
           for row in value["extents"]}
    for name, (index, base, size) in states_view(scenario, layout).items():
        meets = meeting(got, base, size)
        require(not any(meets(other) for other in got if other != name),
                f"states extent {name} meets another extent")
        require(layout["MONITOR_HPA"] + layout["IMAGE_BYTES"] <= base and
                base + size <= layout["FEDORA_KERNEL_HPA"], f"states extent "
                f"{name} is not in the free memory after the image")
        read_alone(value, f"states extent {name}", meets,
                   domains[index]["hart"])


def pristine_check(value, scenario, domains, layout):
    """A v6 scenario's copies in the descriptor VALUE, each by its own
    rule, before the profiles' equality: of content pristine-copy; aligned
    to its size; between the staging reserve's end and the first VS
    domain's window; meeting no other extent (a declared page among
    them); and read by its own hart alone, in no other profile."""
    got = {row["name"]: (num(row["base"], "extent base"),
                         num(row["size"], "extent size"))
           for row in value["extents"]}
    contents = {row["name"]: row.get("content") for row in value["extents"]}
    for name, (index, base, size) in pristine_view(scenario, layout).items():
        label, meets = f"copy {name}", meeting(got, base, size)
        require(contents.get(name) == "pristine-copy",
                f"{label} is not of content pristine-copy")
        require(base % size == 0, f"{label} is not aligned to its size")
        require(layout["STAGING_HPA"] + layout["STAGING_BYTES"] <= base and
                base + size <= layout["G0_HPA"], f"{label} is not between "
                "the staging reserve and the first window")
        require(not any(meets(other) for other in got if other != name),
                f"{label} meets another extent")
        read_alone(value, label, meets, domains[index]["hart"])


def ranges(layout, scenario):
    domains, pages = scenario_view(scenario)
    out = {
        "monitor-control-code": (layout["MONITOR_CONTROL_TEXT_HPA"],
                                 layout["MONITOR_CONTROL_TEXT_BYTES"]),
        "monitor-shared-code": (layout["MONITOR_SHARED_TEXT_HPA"],
                                layout["MONITOR_SHARED_TEXT_BYTES"]),
        "monitor-vs-code": (layout["MONITOR_DOMAIN_TEXT_HPA"],
                            layout["MONITOR_DOMAIN_TEXT_BYTES"]),
        "control-data": (layout["CONTROL_DATA_HPA"],
                         layout["CONTROL_DATA_BYTES"]),
        "diagnostic": (layout["DIAGNOSTIC_HPA"], layout["DIAGNOSTIC_BYTES"]),
        "control-stack": (layout["CONTROL_STACK_HPA"],
                          layout["CONTROL_STACK_BYTES"]),
        "g0-gstage-pool": (layout["G0_ROOT_HPA"],
                           layout["GUEST_POOL_BYTES"]),
        "g1-gstage-pool": (layout["G1_ROOT_HPA"],
                           layout["GUEST_POOL_BYTES"]),
        "g0-published": (layout["G0_PUBLISHED_HPA"],
                         layout["PUBLISHED_BYTES"]),
        "g1-published": (layout["G1_PUBLISHED_HPA"],
                         layout["PUBLISHED_BYTES"]),
        "g0-control-mailbox": (layout["G0_CONTROL_MAILBOX_HPA"],
                               layout["CONTROL_MAILBOX_BYTES"]),
        "g1-control-mailbox": (layout["G1_CONTROL_MAILBOX_HPA"],
                               layout["CONTROL_MAILBOX_BYTES"]),
        "g0-hart-mailbox": (layout["G0_HART_MAILBOX_HPA"],
                            layout["HART_MAILBOX_BYTES"]),
        "g1-hart-mailbox": (layout["G1_HART_MAILBOX_HPA"],
                            layout["HART_MAILBOX_BYTES"]),
        "g0-private": (layout["G0_BLOCK_HPA"], layout["BLOCK_BYTES"]),
        "g1-private": (layout["G1_BLOCK_HPA"], layout["BLOCK_BYTES"]),
        "mvp-control-code": (layout["MVP_CONTROL_TEXT_HPA"],
                             layout["MVP_CONTROL_TEXT_BYTES"]),
        "mvp-vs-code": (layout["MVP_DOMAIN_TEXT_HPA"],
                        layout["MVP_DOMAIN_TEXT_BYTES"]),
        "park-entry": (layout["PARK_HPA"], layout["PARK_BYTES"]),
        "sealed-configuration": (layout["MVP_SEALED_HPA"],
                                 layout["MVP_SEALED_BYTES"]),
        "measurement-log": (layout["MVP_LOG_HPA"], layout["MVP_LOG_BYTES"]),
        "g0-window": (num(domains[0]["window"]["hpa"], "g0 window"),
                      num(domains[0]["window"]["bytes"], "g0 bytes")),
        "g1-window": (num(domains[1]["window"]["hpa"], "g1 window"),
                      num(domains[1]["window"]["bytes"], "g1 bytes")),
    }
    out.update({page["extent"]: (page["base"], page["size"]) for page in pages})
    out.update({name: row[:2] for unit in unit_view(scenario, domains)
                for name, row in unit["extents"].items()})
    out.update({name: row[1:] for name, row in states_view(
        scenario, layout).items()})
    out.update({name: row[1:] for name, row in pristine_view(
        scenario, layout).items()})
    control_gap = layout["DIAGNOSTIC_HPA"] + layout["DIAGNOSTIC_BYTES"]
    control_tail = layout["CONTROL_STACK_HPA"] + layout["CONTROL_STACK_BYTES"]
    out["control-padding"] = (control_gap,
                              layout["CONTROL_STACK_HPA"] - control_gap)
    out["control-tail"] = (
        control_tail, layout["CONTROL_PROFILE_HPA"] +
        layout["CONTROL_PROFILE_BYTES"] - control_tail)
    for index in range(2):
        start = layout[f"G{index}_PUBLISHED_HPA"] + layout["PUBLISHED_BYTES"]
        end = layout[f"G{index}_CONTROL_MAILBOX_HPA"]
        out[f"g{index}-read-padding-1"] = (start, 0x1000)
        out[f"g{index}-read-padding-2"] = (start + 0x1000,
                                           end - start - 0x1000)
    return out, domains, pages


def expected_profiles(layout, scenario):
    _, domains, pages = ranges(layout, scenario)
    r, rw, rx, rwx = ("read",), ("read", "write"), \
        ("read", "execute"), ("read", "write", "execute")
    profiles = {
        0: {
            "monitor-control-code": rx, "monitor-shared-code": rx,
            "control-data": rw, "diagnostic": rw, "control-padding": rw,
            "control-stack": rw, "control-tail": rw,
            "g0-control-mailbox": rw, "g1-control-mailbox": rw,
            "g0-hart-mailbox": r, "g1-hart-mailbox": r,
            "mvp-control-code": rx, "sealed-configuration": r,
            "measurement-log": r,
        },
        domains[0]["hart"]: {
            "monitor-shared-code": rx, "monitor-vs-code": rx,
            "g0-gstage-pool": r, "g0-published": r,
            "g0-read-padding-1": r, "g0-read-padding-2": r,
            "g0-control-mailbox": r, "g0-hart-mailbox": rw,
            "g0-private": rw, "mvp-vs-code": rx, "g0-window": rwx,
        },
        domains[1]["hart"]: {
            "monitor-shared-code": rx, "monitor-vs-code": rx,
            "g1-gstage-pool": r, "g1-published": r,
            "g1-read-padding-1": r, "g1-read-padding-2": r,
            "g1-control-mailbox": r, "g1-hart-mailbox": rw,
            "g1-private": rw, "mvp-vs-code": rx, "g1-window": rwx,
        },
    }
    for page in pages:
        for index, held in enumerate(page["rights"]):
            if held:
                profiles[domains[index]["hart"]][page["extent"]] = held
    for unit in unit_view(scenario, domains):
        profiles[unit["hart"]].update({name: row[2] for name, row in
                                       unit["extents"].items()})
    for name, (index, _, _) in states_view(scenario, layout).items():
        profiles[domains[index]["hart"]][name] = r
    for name, (index, _, _) in pristine_view(scenario, layout).items():
        profiles[domains[index]["hart"]][name] = r
    return profiles, domains, pages


def image_consoles(scenario, image):
    domains = sorted(scenario["domains"], key=lambda row: row["index"])
    values = [row["console_input"] for row in domains]
    for variant in scenario.get("variants", []):
        if variant.get("name") == image and "console_input" in variant:
            values = variant["console_input"]
    require(len(values) == 2 and all(type(value) is bool for value in values),
            "console-input grants are malformed")
    return values


def widened(value, widen, expected_ranges, profiles):
    """A test image's widening (M15-3f; tools/gen-partition.py
    --test-widen): recorded in the descriptor, its extent one of its
    leaves, read and write for one VS-domain hart, added to what the
    descriptor must hold, each of its leaves an extent. Returns the
    widened extents' names."""
    require(value.get("test_widen") == widen and value["image"] ==
            widen["name"] and widen["hart"] in (1, 2) and widen["rights"] ==
            ["read", "write"] and {"base": widen["base"], "size":
                                   widen["size"]} in widen["leaves"],
            "the test widening is not the descriptor's, or no leaf")
    names = []
    for index, leaf in enumerate(widen["leaves"]):
        extent = (num(leaf.get("base"), "widening"), num(leaf.get("size"),
                                                         "widening"))
        name = next((name for name, row in expected_ranges.items()
                     if row == extent), f"test-{widen['name']}" + (
                         f"-{index + 1}" if index else ""))
        expected_ranges.setdefault(name, extent)
        profiles[widen["hart"]][name] = ("read", "write")
        names.append(name)
    return names


# M15-3f: each widening switch's leaves, by the headers' constants (each
# base's _BYTES beside it), and whether the unit's owner's root holds
# them (else the served VS domain's): PASS's configuration window,
# LEAF_MODEL's model page, LEAF_TABLES's tables' first four pages,
# LEAF_SERVED's BAR0, SERVED_GATE's model page and those four pages.
WIDEN_LEAVES = {"PASS": (("IO_T_PASS_GPA",), True),
                "LEAF_MODEL": (("IO_T_LEAF_GPA",), True),
                "LEAF_TABLES": (("IO_T_TABLES_HPA",), True),
                "LEAF_SERVED": (("UNIT_BAR_GPA",), False),
                "SERVED_GATE": (("IO_T_LEAF_GPA", "IO_T_TABLES_HPA"), False)}
IO_TEST_HEADER = "mvp-io-test.h"


def header_value(text, name):
    """BE_MVP_NAME's value in TEXT, defined once as BE_MVP_C(VALUE)."""
    found = re.findall(rf"^#define BE_MVP_{name}[ \t]+BE_MVP_C\("
                       r"(0x[0-9a-fA-F]+|[0-9]+)\)[ \t]*$", text, re.M)
    require(len(found) == 1, f"BE_MVP_{name} is not defined once")
    return int(found[0], 0)


def declared_widening(widen, tests, headers, layout):
    """The rule of a test image's widening WIDEN: its name one of the
    declaration's (TESTS, scenarios/io-service/tests.json), its extent its
    switch's leaf as the HEADERS' constants give it (src/mvp-io-test.h,
    src/mvp-unit-layout.h), and its hart the hart of the VS domain whose
    root holds that leaf; the file's own leaves list only a copy that must
    agree."""
    switch = {row.get("name"): row.get("switch") for row in tests.get(
        "widenings", []) if isinstance(row, dict)}.get(widen.get("name"))
    require(switch in WIDEN_LEAVES, f"the test widening "
            f"{str(widen.get('name'))[:40]!r} is not one of the "
            f"declaration's")
    bases, owned = WIDEN_LEAVES[switch]
    leaves = [(header_value(headers, base), header_value(
        headers, base.rsplit("_", 1)[0] + "_BYTES")) for base in bases]
    copies = [(num(row.get("base"), "a leaf"), num(row.get("size"), "a leaf"))
              for row in widen.get("leaves", []) if isinstance(row, dict)]
    require((num(widen.get("base"), "widening"), num(widen.get("size"),
                                                     "widening")) == leaves[0]
            and copies == leaves, f"the test widening is not its switch "
            f"{switch}'s " + ("leaf " if len(leaves) == 1 else "leaves ") +
            ", ".join(f"0x{base:x}+0x{size:x}" for base, size in leaves))
    owner = header_value(headers, "UNIT_OWNER_DOMAIN")
    domain = owner if owned else 1 - owner
    require(widen.get("hart") == layout[f"DOMAIN{domain}_HART"],
            f"the test widening's hart is not VS domain {domain}'s, whose "
            f"root holds its leaf")
    return widen


def widening_headers(layout_path):
    """The text of the headers that state the widenings' leaves."""
    return "".join(pathlib.Path(layout_path).with_name(name).read_text(
        encoding="utf-8") for name in (IO_TEST_HEADER, UNIT_LAYOUT))


def test_widening(widen, descriptor):
    """--test-widen's widening WIDEN, refused unless DESCRIPTOR lies in a
    test image's directory, io-tests/<the widening's name>."""
    folder = pathlib.PurePath(descriptor).parent
    require(isinstance(widen, dict) and folder.parent.name == "io-tests"
            and folder.name == widen.get("name"), "a test widening outside "
            "a test image's directory")
    return widen


def descriptor_check(value, identity, scenario, layout, widen=None):
    require((layout["CONTROL_HART"], layout["DOMAIN0_HART"],
             layout["DOMAIN1_HART"]) == (0, 1, 2),
            "D-6/D-9 require control, G0, and G1 on harts 0, 1, and 2")
    require(value.get("schema") == "be-partition-v1" and
            value.get("scenario") == scenario["name"], "descriptor identity")
    require(widen or "test_widen" not in value, "a widened descriptor "
            "checked without its widening")
    expected_ranges, domains, pages = ranges(layout, scenario)
    profiles, _, _ = expected_profiles(layout, scenario)
    wide = widened(value, widen, expected_ranges, profiles) if widen \
        else []
    got_ranges = {row["name"]: (num(row["base"], "extent base"),
                                num(row["size"], "extent size"))
                  for row in value["extents"]}
    require(got_ranges == expected_ranges, "descriptor extents differ from "
            "the scenario and layout")
    # A v5 scenario's extents (planning/mvp-m16-design.md, 4.2), and a v6
    # scenario's copies (planning/mvp-m18-design.md, 4.3).
    states_check(value, scenario, domains, layout)
    pristine_check(value, scenario, domains, layout)
    got_profiles = {row["hart"]: {
        access["extent"]: rights(access["rights"], "profile rights")
        for access in row["access"]} for row in value["profiles"]}
    require(got_profiles == profiles, "descriptor profiles differ from D-5")
    roles = {row["hart"]: row["role"] for row in value["harts"]}
    used = {0, domains[0]["hart"], domains[1]["hart"]}
    require(set(roles) == set(range(layout["HARTS"])) and
            {hart for hart, role in roles.items() if role != "parked"} == used,
            "descriptor hart roles differ")
    life = {row["hart"]: row for row in value["lifecycle"]}
    require(life[0]["resume"] == hex(layout["CONTROL_CONFINED_ENTRY_HPA"]) and
            life[domains[0]["hart"]]["resume"] ==
            hex(layout["G0_CONFINED_ENTRY_HPA"]) and
            life[domains[1]["hart"]]["resume"] ==
            hex(layout["G1_CONFINED_ENTRY_HPA"]) and
            all(life[hart]["after"] == ("profile" if hart in used else
                                        "stopped") for hart in life),
            "descriptor lifecycle differs")
    calls = {row["role"]: row["allow"] for row in value["calls"]}
    wanted = {(0x4442434e, 0, "any", 0),
              (0x53525354, 0, 0, 0)}
    if any(image_consoles(scenario, value["image"])):
        wanted.add((0x4442434e, 1, "any", 0))
    got = {(int(row["extension"], 16), int(row["function"], 16),
            row["argument"], int(row["maximum"], 16))
           for row in calls["control"]}
    require(got == wanted and calls["vs-domain"] == [] and
            calls["parked"] == [], "descriptor call lists differ")
    units = unit_view(scenario, domains)
    sources = {hart: ["own-timer"] if hart in used else []
               for hart in range(layout["HARTS"])}
    if scenario.get("schema") == V6:
        # The doorbell, hvip.VSSIP (planning/mvp-m18-design.md, 4.7).
        for row in domains:
            sources[row["hart"]].append("own-software")
    require(not any({"own-timer", "own-software"} & set(unit["sources"])
                    for unit in units),
            "a unit's route names a hart's own interrupt")
    for unit in units:
        sources[unit["hart"]] += unit["sources"]
    require(value["devices"] == [{"unit": unit["name"], "hart": unit["hart"],
                                  "extents": list(unit["extents"])}
                                 for unit in units] and
            value["interrupts"] == [{"hart": hart, "sources": sources[hart]}
                                    for hart in range(layout["HARTS"])],
            "descriptor devices or interrupts differ")
    for name in (name for unit in units for name in unit["extents"]):
        base, size = got_ranges[name]
        require(all(other == name or base + size <= start or
                    start + length <= base
                    for other, (start, length) in got_ranges.items()),
                f"unit extent {name} meets another extent")
    # I23: every physical overlap of used-hart profiles is listed once.
    shared = {row["extent"]: row for row in value["shared"]}
    overlaps = {name for name in got_ranges
                if sum(name in profile for profile in profiles.values()) > 1}
    require(set(shared) == overlaps, "shared-region list is incomplete")
    for name, row in shared.items():
        parties = {party["hart"]: rights(party["rights"], "party rights")
                   for party in row["parties"]}
        expected = {hart: profile[name] for hart, profile in profiles.items()
                    if name in profile}
        writers = [hart for hart, held in parties.items() if "write" in held]
        require(writers == ([] if "writer" not in row else [row["writer"]])
                or (name in wide and row["kind"] == "test-widen" and
                    "writer" not in row),
                f"shared region {name}: writer differs")
        require(parties == expected, f"shared region {name}: parties differ")
    # I22(d)-(f): explicit forbidden overlaps.
    forbidden = [
        (layout["MONITOR_BOOT_TEXT_HPA"], layout["MONITOR_BOOT_TEXT_BYTES"]),
        (layout["MONITOR_INPUT_HPA"], layout["MONITOR_INPUT_BYTES"]),
        (layout["MVP_BOOT_TEXT_HPA"], layout["MVP_BOOT_TEXT_BYTES"]),
        (layout["MVP_BOOT_RODATA_HPA"], layout["MVP_BOOT_RODATA_BYTES"]),
        (layout["MVP_BOOT_DATA_HPA"], layout["MVP_BOOT_DATA_BYTES"]),
        (layout["STAGING_HPA"], layout["STAGING_BYTES"]),
    ]
    for profile in profiles.values():
        for name in profile:
            base, size = got_ranges[name]
            require(all(base + size <= other or other + length <= base
                        for other, length in forbidden),
                    f"profile extent {name} overlaps boot-only memory")
    require(re.fullmatch(r"[0-9a-f]{64}", identity) is not None,
            "descriptor SHA-256 is malformed")
    return expected_ranges, profiles, domains, pages, wide


def authority_check(section, descriptor_file, identity, scenario_file,
                    layout_file, image):
    scenario_path = pathlib.Path(scenario_file).resolve()
    layout_path = pathlib.Path(layout_file).resolve()
    mvp = scenario_path.parents[2]
    require(section.get("schema") == "be-partition-authority-v1" and
            section["scenario"] == {"file":
                                    scenario_path.relative_to(mvp).as_posix(),
                                    "sha256": sha(scenario_file)} and
            section["layout"] == {"file":
                                  layout_path.relative_to(mvp).as_posix(),
                                  "sha256": sha(layout_file)},
            "partition-authority sources differ")
    rows = [row for row in section["descriptors"] if row["image"] == image]
    require(len(rows) == 1 and rows[0]["identity"] == identity and
            pathlib.PurePosixPath(rows[0]["file"]).name ==
            pathlib.Path(descriptor_file).name,
            "partition-authority descriptor differs")


def platform_check(scenario, description, unit_layout, extent_ranges,
                   profiles, domains, wide=()):
    """A v4 scenario's profiles against its platform description (the
    module's docstring); UNIT_LAYOUT is src/mvp-unit-layout.h's text."""
    require(description.get("schema") == PLATFORM_SCHEMA and
            scenario["platform_description"]["sha256"] == hashlib.sha256(
                json.dumps(description, sort_keys=True, separators=(
                    ",", ":")).encode()).hexdigest(),
            "the platform description is not the scenario's")
    tables = TABLES.findall(unit_layout)
    require(sorted(name for name, _ in tables) == ["BYTES", "HPA"],
            "the tables' extent is not defined once")
    tables = dict(tables)
    devices = {row["name"]: row for row in description["devices"]}
    windows = {f"{device['name']}:{row['name']}": (
        num(row["base"], "window base"), num(row["size"], "window size"))
               for device in description["devices"]
               for row in device.get("windows", [])}
    for unit in unit_view(scenario, domains):
        require(all(name in devices for name in unit["devices"]),
                f"unit {unit['name']}: a device is not the description's")
        placed = [row for name in unit["devices"]
                  for row in devices[name]["registers"]
                  if "placed_by" in row and not row["state_of_i32"]]
        for name, (base, size, _) in unit["extents"].items():
            require(any(num(row["size"], "register size") == size and any(
                windows[window][0] <= base and base + size <=
                sum(windows[window]) for window in row["windows"])
                        for row in placed), f"unit extent {name} is not a "
                    "placed register of its devices inside its window")
    forbidden = [(f"{device['name']}:{row['name']}", num(
        row["base"], "register base"), num(row["size"], "register size"))
                 for device in description["devices"]
                 for row in device["registers"] if "base" in row]
    forbidden += [(row["name"], num(row["base"], "file base"),
                   num(row["size"], "file size"))
                  for row in description["interrupt_files"]]
    forbidden.append(("the tables' extent", int(tables["HPA"], 16),
                      int(tables["BYTES"], 16)))
    for hart, profile in profiles.items():
        for name in [name for name in profile if name not in wide]:
            base, size = extent_ranges[name]
            for what, start, length in forbidden:
                require(base + size <= start or start + length <= base,
                        f"profile {hart} extent {name} meets {what}")


def policy_check(report, pages, domains, copies=None):
    if report is None:
        require(not pages, "a scenario with pages lacks an authority report")
        return
    # A v6 scenario's copies (pristine_view()): the report's restartable
    # rows, which no other report has.
    require(sorted((row["domain_index"], num(row["hpa"], "report hpa"),
                    num(row["bytes"], "report bytes"))
                   for row in report.get("restartable", [])) ==
            sorted((copies or {}).values()),
            "authority report restartable differs from the copies")
    subjects = {row["name"]: row["domain_index"] for row in report["subjects"]}
    objects = {row["name"]: row for row in report["objects"]
               if row["class"] == "memory"}
    grants = [row for row in report["grants"] if row["class"] == "memory"]
    for page in pages:
        obj = objects.get(page["object"])
        require(obj and num(obj["extent"]["base"], "report base") ==
                page["base"] and num(obj["extent"]["size"], "report size") ==
                page["size"], f"authority report object {page['object']}")
        for index, held in enumerate(page["rights"]):
            rows = [row for row in grants if row["object"] == page["object"]
                    and subjects.get(row["subject"]) == index]
            require(len(rows) == (1 if held else 0),
                    f"authority grants for {page['object']} VS domain {index}")
            if rows:
                permission = tuple(right for right in RIGHTS
                                   if right in rows[0]["permissions"])
                derived = rows[0]["derived"]
                require(permission == held and
                        num(derived["size"], "derived size") == page["size"] and
                        num(derived["gpa"], "derived gpa") == page["gpa"],
                        f"authority grant for {page['object']} differs")


def align4(value):
    return (value + 3) & ~3


def cstring(data, at):
    end = data.find(b"\0", at)
    require(end >= 0, "FDT unterminated string")
    return data[at:end].decode("ascii")


@dataclasses.dataclass
class Fdt:
    nodes: dict
    order: list


def fdt_parse(data):
    require(len(data) >= 40, "FDT short header")
    magic, total, struct_at, strings_at, reserve_at, version, last, _, \
        strings_size, struct_size = struct.unpack_from(">10I", data)
    require(magic == FDT_MAGIC and total == len(data) and version >= 17 and
            last <= version and struct_at + struct_size <= total and
            strings_at + strings_size <= total and reserve_at < total,
            "FDT malformed header")
    names = data[strings_at:strings_at + strings_size]
    at, end, stack, nodes, order = struct_at, struct_at + struct_size, [], {}, []
    while at < end:
        token, = struct.unpack_from(">I", data, at)
        at += 4
        if token == BEGIN:
            name = cstring(data, at)
            at = align4(at + len(name) + 1)
            stack.append(name)
            path = "/" + "/".join(item for item in stack if item)
            require(path not in nodes, f"duplicate FDT node {path}")
            nodes[path] = {}
            order.append(path)
        elif token == END_NODE:
            require(stack, "unmatched FDT end node")
            stack.pop()
        elif token == PROP:
            require(stack and at + 8 <= end, "FDT property outside node")
            length, name_at = struct.unpack_from(">II", data, at)
            at += 8
            require(name_at < len(names) and at + length <= end,
                    "FDT property out of bounds")
            name = cstring(names, name_at)
            path = "/" + "/".join(item for item in stack if item)
            require(name not in nodes[path], f"duplicate FDT property {name}")
            nodes[path][name] = data[at:at + length]
            at = align4(at + length)
        elif token == NOP:
            continue
        elif token == END:
            require(not stack, "FDT ended inside node")
            break
        else:
            raise Refused(f"unknown FDT token {token:#x}")
    require(token == END and at == end, "FDT has data after its end token")
    return Fdt(nodes, order)


def fdt_strings(value):
    require(value.endswith(b"\0"), "FDT string list unterminated")
    return [item.decode("ascii") for item in value[:-1].split(b"\0")]


def fdt_cells(value):
    require(len(value) % 4 == 0, "FDT partial cell")
    return list(struct.unpack(f">{len(value) // 4}I", value))


def fdt_prop(fdt, path, name, required=True):
    value = fdt.nodes.get(path, {}).get(name)
    if required:
        require(value is not None, f"FDT lacks {path}:{name}")
    return value


def fdt_parent(path):
    return path.rsplit("/", 1)[0] or "/"


def fdt_count(fdt, path, name, default):
    value = fdt_prop(fdt, path, name, False)
    if value is None:
        return default
    row = fdt_cells(value)
    require(len(row) == 1, f"{path}:{name}")
    return row[0]


def fdt_reg(fdt, path):
    row = fdt_cells(fdt_prop(fdt, path, "reg"))
    p = fdt_parent(path)
    ac, sc = fdt_count(fdt, p, "#address-cells", 2), \
        fdt_count(fdt, p, "#size-cells", 1)
    width = ac + sc
    require(width and len(row) % width == 0, f"{path}: bad reg")

    def word(values):
        out = 0
        for value in values:
            out = out << 32 | value
        return out

    return [(word(row[at:at + ac]), word(row[at + ac:at + width]))
            for at in range(0, len(row), width)]


def cpu_phandles(fdt, harts=8):
    out = {}
    for path in fdt.order:
        if fdt_prop(fdt, path, "device_type", False) != b"cpu\0":
            continue
        hart = fdt_reg(fdt, path)[0][0]
        handle = fdt_prop(fdt, path, "phandle", False) or \
            fdt_prop(fdt, path, "linux,phandle", False)
        require(handle is not None and len(fdt_cells(handle)) == 1,
                f"CPU {hart} has no phandle")
        out[fdt_cells(handle)[0]] = hart
    require(set(out.values()) == set(range(harts)),
            f"FDT CPUs are not harts 0-{harts - 1}")
    return out


def domain_nodes(fdt):
    configs = [path for path in fdt.order if
               "opensbi,domain,config" in fdt_strings(
                   fdt_prop(fdt, path, "compatible", False) or b"\0")]
    require(len(configs) == 1, "FDT does not have one OpenSBI config")
    base = configs[0]
    instances = [path for path in fdt.order if fdt_parent(path) == base and
                 "opensbi,domain,instance" in fdt_strings(
                     fdt_prop(fdt, path, "compatible", False) or b"\0")]
    require(len(instances) in (4, 5),
            "FDT does not have four or five OpenSBI domains")
    return base, {path.rsplit("/", 1)[1]: path for path in instances}


def all_phandles(fdt):
    out = {}
    for path in fdt.order:
        for name in ("phandle", "linux,phandle"):
            value = fdt_prop(fdt, path, name, False)
            if value is None:
                continue
            row = fdt_cells(value)
            require(len(row) == 1 and row[0] not in out,
                    f"duplicate/invalid phandle at {path}")
            out[row[0]] = path
    return out


def u64_property(fdt, path, name, required=True):
    value = fdt_prop(fdt, path, name, required)
    if value is None:
        return None
    row = fdt_cells(value)
    require(len(row) == 2, f"{path}:{name} is not 64 bits")
    return row[0] << 32 | row[1]


def call_property(fdt, path):
    value = fdt_prop(fdt, path, "ecall-allowlist", False)
    if value is None:
        return None
    row = fdt_cells(value)
    require(len(row) % 4 == 0 and len(row) <= 32,
            f"{path}: malformed ecall-allowlist")
    return [tuple(row[at:at + 4]) for at in range(0, len(row), 4)]


def expected_calls(value):
    out = {}
    for row in value["calls"]:
        out[row["role"]] = [(
            int(call["extension"], 16), int(call["function"], 16),
            0xffffffff if call["argument"] == "any" else call["argument"],
            int(call["maximum"], 16)) for call in row["allow"]]
    return out


def expected_tree_model(value, domains, extent_ranges, profiles,
                        control="confined", parked=range(3, 8)):
    calls = expected_calls(value)
    life = {row["hart"]: row for row in value["lifecycle"]}
    combined = {hart: combine(profile, extent_ranges)
                for hart, profile in profiles.items()}
    model = {
        "cold": [0],
        "domains": {
            "be_boot": {"harts": [0, 1, 2], "boot": 0, "order": 1,
                        "inherit": "all", "allow": None, "reset": True,
                        "next": None, "arg": None, "mode": None,
                        "regions": []},
            "be_control": {"harts": [0], "boot": 0, "order": 10,
                           "inherit": "m-only", "allow": calls["control"],
                           "reset": True,
                           "next": int(life[0]["resume"], 16), "arg": 0,
                           "mode": 1, "regions": combined[0]},
            "be_g0": {"harts": [domains[0]["hart"]],
                      "boot": domains[0]["hart"], "order": 11,
                      "inherit": "m-only", "allow": calls["vs-domain"],
                      "reset": False,
                      "next": int(life[domains[0]["hart"]]["resume"], 16),
                      "arg": extent_ranges["g0-private"][0], "mode": 1,
                      "regions": combined[domains[0]["hart"]]},
            "be_g1": {"harts": [domains[1]["hart"]],
                      "boot": domains[1]["hart"], "order": 12,
                      "inherit": "m-only", "allow": calls["vs-domain"],
                      "reset": False,
                      "next": int(life[domains[1]["hart"]]["resume"], 16),
                      "arg": extent_ranges["g1-private"][0], "mode": 1,
                      "regions": combined[domains[1]["hart"]]},
            "be_park": {"harts": list(parked), "boot": 0, "order": 100,
                        "inherit": "m-only", "allow": None, "reset": False,
                        "next": extent_ranges["park-entry"][0], "arg": 0,
                        "mode": 1, "regions": [
                            Region("park-entry", *extent_ranges["park-entry"],
                                   (), ("execute",))]},
        },
    }
    if control == "boot":
        del model["domains"]["be_control"]
    return model


def guard_model(model, expected, count=8):
    require(model["cold"] == [0] and set(model["domains"]) ==
            set(expected["domains"]), "cold boot or OpenSBI domain set")
    for name, wanted in expected["domains"].items():
        got = model["domains"][name]
        for field in ("harts", "boot", "order", "inherit", "allow", "reset",
                      "next", "arg", "mode"):
            require(got[field] == wanted[field],
                    f"{name}: {field} differs")
    listed = {hart: [] for hart in range(count)}
    for name, row in model["domains"].items():
        for hart in row["harts"]:
            listed[hart].append(name)
    own = {0: [name for name in ("be_control",) if name in model["domains"]],
           1: ["be_g0"], 2: ["be_g1"]}
    require(all(sorted(listed[hart]) == sorted(["be_boot"] + own[hart])
                for hart in (0, 1, 2)) and
            all(listed[hart] == ["be_park"] for hart in range(3, count)),
            "OpenSBI domain membership fails the guard")


def tree_check(fdt, value, identity, profiles, domains, extent_ranges,
               control="confined", count=8, heap=None):
    handles = cpu_phandles(fdt, count)
    config, nodes = domain_nodes(fdt)
    expected = expected_tree_model(value, domains, extent_ranges, profiles,
                                   control, range(3, count))
    require(set(nodes) == set(expected["domains"]),
            "OpenSBI domain names differ")
    digest_cells = fdt_cells(fdt_prop(fdt, config, "config-digest"))
    require("".join(f"{cell:08x}" for cell in digest_cells) == identity,
            "config-digest differs")
    open_config = [path for path in fdt.order if
                   "opensbi,config" in fdt_strings(
                       fdt_prop(fdt, path, "compatible", False) or b"\0")]
    require(len(open_config) == 1 and
            [handles[cell] for cell in fdt_cells(fdt_prop(
                fdt, open_config[0], "cold-boot-harts"))] == [0],
            "cold-boot restriction differs")
    # The firmware's heap: the board description's firmware.heap, HEAP, in
    # one cell, where a board tree gives it; else none, the firmware base
    # sizing the heap itself (platform/generic/platform.c).
    require(fdt_prop(fdt, open_config[0], "heap-size", False) == (
        None if heap is None else heap.to_bytes(4, "big")),
            "heap-size differs")
    require(not [path for path in fdt.order if path not in open_config and
                 fdt_prop(fdt, path, "heap-size", False) is not None],
            "a heap-size outside /chosen/opensbi-config")
    phandles = all_phandles(fdt)

    def harts(path):
        return [handles[cell] for cell in fdt_cells(fdt_prop(
            fdt, path, "possible-harts"))]

    def boot(path):
        row = fdt_cells(fdt_prop(fdt, path, "boot-hart"))
        require(len(row) == 1, "boot-hart is not one cell")
        return handles[row[0]]

    model = {"cold": [handles[cell] for cell in fdt_cells(fdt_prop(
        fdt, open_config[0], "cold-boot-harts"))], "domains": {}}
    for name, path in nodes.items():
        order = fdt_cells(fdt_prop(fdt, path, "init-order"))
        require(len(order) == 1, f"{name}: init-order")
        inherit = fdt_strings(fdt_prop(fdt, path,
                                      "root-regions-inheritance"))
        require(len(inherit) == 1, f"{name}: inheritance")
        region_cells = fdt_cells(fdt_prop(fdt, path, "regions", False) or b"")
        require(len(region_cells) % 2 == 0, f"{name}: regions")
        regions = []
        for at in range(0, len(region_cells), 2):
            region_path = phandles.get(region_cells[at])
            require(region_path is not None and
                    "opensbi,domain,memregion" in fdt_strings(fdt_prop(
                        fdt, region_path, "compatible")),
                    f"{name}: region phandle")
            base = u64_property(fdt, region_path, "base")
            region_order = fdt_cells(fdt_prop(fdt, region_path, "order"))
            require(len(region_order) == 1 and region_order[0] < 64,
                    f"{region_path}: order")
            held = tuple(right for right, bit in (
                ("read", 0x8), ("write", 0x10), ("execute", 0x20))
                         if region_cells[at + 1] & bit)
            require(region_cells[at + 1] & ~0x38 == 0,
                    f"{name}: region access has non-SU bits")
            regions.append(Region(region_path.rsplit("/", 1)[1], base,
                                  1 << region_order[0], (), held))
        model["domains"][name] = {
            "harts": harts(path), "boot": boot(path), "order": order[0],
            "inherit": inherit[0], "allow": call_property(fdt, path),
            "reset": fdt_prop(fdt, path, "system-reset-allowed",
                              False) is not None,
            "next": u64_property(fdt, path, "next-addr", False),
            "arg": u64_property(fdt, path, "next-arg1", False),
            "mode": (fdt_cells(fdt_prop(fdt, path, "next-mode"))[0]
                     if fdt_prop(fdt, path, "next-mode", False) is not None
                     else None),
            "regions": regions,
        }
    guard_model(model, expected, count)
    for name, row in model["domains"].items():
        wanted = expected["domains"][name]["regions"]
        got = row["regions"]
        require([(item.base, item.size, item.su) for item in got] ==
                [(item.base, item.size, item.su) for item in wanted],
                f"{name}: region table differs")
    used_regions = {(item.base, item.size) for row in model["domains"].values()
                    for item in row["regions"]}
    declared_regions = set()
    for path in fdt.order:
        compatible = fdt_prop(fdt, path, "compatible", False)
        if compatible is None or "opensbi,domain,memregion" not in \
                fdt_strings(compatible):
            continue
        order = fdt_cells(fdt_prop(fdt, path, "order"))
        declared_regions.add((u64_property(fdt, path, "base"),
                              1 << order[0]))
    require(declared_regions == used_regions, "unused or missing memregion")
    device_ranges = []
    for path in fdt.order:
        kind = fdt_prop(fdt, path, "device_type", False)
        if kind in (b"cpu\0", b"memory\0") or \
                fdt_prop(fdt, path, "reg", False) is None:
            continue
        device_ranges += [(path, base, size) for base, size in fdt_reg(fdt, path)]
    # A test image's widened extent is a device's own by design.
    wide = {f"test-{value['test_widen']['name']}" + (
        f"-{index + 1}" if index else "") for index in range(len(
            value["test_widen"]["leaves"]))} if "test_widen" in value else ()
    for hart, profile in profiles.items():
        for name in [name for name in profile if name not in wide]:
            base, size = extent_ranges[name]
            for path, device, length in device_ranges:
                require(base + size <= device or device + length <= base,
                        f"I22(c): profile {hart} extent {name} overlaps "
                        f"device {path}")


@dataclasses.dataclass(frozen=True)
class Region:
    name: str
    base: int
    size: int
    m: tuple = ()
    su: tuple = ()
    firmware: bool = False
    shared: bool = False
    mmio: bool = False

    @property
    def order(self):
        return 64 if self.size == 1 << 64 else self.size.bit_length() - 1

    @property
    def flags(self):
        return self.m, self.su, self.firmware, self.shared


def dwarf_size(path, readelf, type_name):
    text = run([readelf, "--debug-dump=info", path])
    blocks = re.split(r"(?=^\s*<[0-9]+><[0-9a-f]+>:)", text, flags=re.M)
    found = []
    for block in blocks:
        if "DW_TAG_structure_type" not in block or type_name not in block:
            continue
        name = re.search(r"DW_AT_name\s*:\s*(?:\([^)]*\):\s*)?"
                         r"([A-Za-z0-9_]+)", block)
        size = re.search(r"DW_AT_byte_size\s*:\s*(0x[0-9a-f]+|[0-9]+)",
                         block)
        if name and name.group(1) == type_name and size:
            found.append(int(size.group(1), 0))
    unique = set(found)
    require(len(unique) == 1, f"firmware DWARF {type_name} sizes "
            f"{sorted(unique)}")
    return unique.pop()


def firmware_symbols(path, nm, readelf):
    result = subprocess.run([nm, "-n", path], check=False,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    require(result.returncode == 0, "nm failed on firmware")
    out = {}
    for line in result.stdout.decode("ascii").splitlines():
        row = line.split()
        if len(row) == 3 and row[2] in ("_fw_start", "_fw_rw_start",
                                        "_fw_end"):
            require(row[2] not in out, f"duplicate {row[2]}")
            out[row[2]] = int(row[0], 16)
    require(set(out) == {"_fw_start", "_fw_rw_start", "_fw_end"} and
            out["_fw_start"] == 0 < out["_fw_rw_start"] < out["_fw_end"],
            "firmware symbols are missing, unordered, or not position-independent")
    out["_tlb_info_size"] = dwarf_size(path, readelf, "sbi_tlb_info")
    return out


def rounded(base, size):
    order = (size - 1).bit_length()
    while order < 64:
        start = base & ~((1 << order) - 1)
        if base + size <= start + (1 << order):
            return start, 1 << order
        order += 1
    return 0, 1 << 64


def test_device_rooted(fdt):
    """Whether the root OpenSBI domain holds the test device's page
    (0x100000): OpenSBI adds it with the device's syscon regmap, which it
    makes for an enabled syscon-poweroff or syscon-reboot node whose regmap
    property is the device's phandle (lib/utils/reset/fdt_reset_syscon.c,
    lib/utils/regmap/fdt_regmap_syscon.c; M11-B's tree without reset
    devices has none)."""
    handles = set()
    for path in fdt.order:
        names = fdt_strings(fdt_prop(fdt, path, "compatible", False) or b"\0")
        if not any(name.startswith("sifive,test") for name in names):
            continue
        try:
            at_base = any(address == 0x100000
                          for address, _ in fdt_reg(fdt, path))
        except Refused:
            continue
        for name in ("phandle", "linux,phandle"):
            value = fdt_prop(fdt, path, name, False)
            if at_base and value is not None and len(value) == 4:
                handles.add(fdt_cells(value)[0])
    for path in fdt.order:
        regmap = fdt_prop(fdt, path, "regmap", False)
        status = fdt_prop(fdt, path, "status", False)
        names = fdt_strings(fdt_prop(fdt, path, "compatible", False) or b"\0")
        if regmap is not None and len(regmap) >= 4 and \
                fdt_cells(regmap[:4])[0] in handles and \
                (status is None or status[:2] == b"ok") and \
                {"syscon-poweroff", "syscon-reboot"} & set(names):
            return True
    return False


def platform_regions(fdt, symbols):
    memory = [path for path in fdt.order if
              fdt_prop(fdt, path, "device_type", False) == b"memory\0"]
    require(len(memory) == 1 and fdt_reg(fdt, memory[0])[0] ==
            (0x80000000, 0x200000000), "k3-like RAM differs")
    load = 0x80000000
    rx = rounded(load + symbols["_fw_start"],
                 symbols["_fw_rw_start"] - symbols["_fw_start"])
    harts = 8
    heap = 0x8000 + 0x1000 * harts + \
        symbols["_tlb_info_size"] * harts * harts
    heap = (heap + 1023) & ~1023
    runtime_end = symbols["_fw_end"] + harts * 8192 + heap
    rw = rounded(load + symbols["_fw_rw_start"],
                 runtime_end - symbols["_fw_rw_start"])

    def sized(base, part, fixed=None):
        rows = []
        for path in fdt.order:
            compatible = fdt_prop(fdt, path, "compatible", False)
            if compatible is None or part not in compatible.decode(
                    "ascii", "ignore"):
                continue
            try:
                registers = fdt_reg(fdt, path)
            except Refused:
                continue
            if fixed and registers and all(
                    base <= address and address + size <= base + fixed
                    for address, size in registers):
                rows.append((path, fixed))
            else:
                rows += [(path, size) for address, size in registers
                         if address == base]
        require(len(rows) == 1, f"base tree {part} at {base:#x}")
        return fixed or rows[0][1]

    rows = [
        Region("firmware-rw", *rw, ("read", "write"), (), True),
        Region("firmware-rx", *rx, ("read", "execute"), (), True),
        Region("test-device", 0x100000, 0x1000, ("read", "write"),
               ("read", "write"), False, True),
        Region("uart", 0x10000000, 0x1000, ("read", "write"),
               ("read", "write"), False, True),
        Region("aplic-m", 0x0c000000,
               sized(0x0c000000, "riscv,aplic"), ("read", "write")),
        Region("imsic-m", 0x24000000,
               sized(0x24000000, "riscv,imsics"), ("read", "write")),
        Region("aclint-mtimer", 0x02000000,
               sized(0x02000000, "riscv,clint0", 0x10000),
               ("read", "write")),
        Region("all-addresses", 0, 1 << 64, (),
               ("read", "write", "execute")),
    ]
    return [row for row in rows
            if row.name != "test-device" or test_device_rooted(fdt)]


def board_facts(path):
    """The board's description (B-3), mvp/k3/platform.json's form, read as
    an input, as the layout header is."""
    value, _ = read_json(path)
    require(value.get("schema") == "be-mvp-k3-platform-v1",
            "the board description is not be-mvp-k3-platform-v1")
    return value


def board_heap(facts):
    """The description's firmware.heap, which a board tree with OpenSBI
    domains gives the firmware as /chosen/opensbi-config's heap-size: a
    hex number of whole KiB, which the firmware's alignment leaves as it
    is, that one cell holds."""
    text = facts["firmware"].get("heap")
    require(isinstance(text, str), "the board description has no "
            "firmware.heap")
    heap = num(text, "firmware.heap")
    require(0 < heap < 1 << 32 and heap % 1024 == 0,
            f"firmware.heap {text} is not a whole number of KiB in one cell")
    return heap


def tree_heap(fdt):
    """The heap-size that the firmware takes from the tree, as
    platform/generic/platform.c's fw_platform_get_heap_size() finds it:
    the first cell of the first opensbi,config node after /chosen, in the
    tree's order; None where there is none."""
    if "/chosen" not in fdt.nodes:
        return None
    after = fdt.order[fdt.order.index("/chosen") + 1:]
    config = next((path for path in after
                   if "opensbi,config" in compatibles(fdt, path)), None)
    value = None if config is None else fdt_prop(fdt, config, "heap-size",
                                                 False)
    return int.from_bytes(value[:4], "big") if value else None


def compatibles(fdt, path):
    return fdt_strings(fdt_prop(fdt, path, "compatible", False) or b"\0")


def active(fdt, path):
    """PATH's own status is okay, as the firmware reads it."""
    return fdt_prop(fdt, path, "status", False) in (None, b"okay\0", b"ok\0")


def enabled(fdt, path):
    """PATH and each of its ancestors active, as U-Boot binds devices."""
    return active(fdt, path) and (path == "/" or enabled(
        fdt, fdt_parent(path)))


def extensions(fdt, path):
    """A CPU node's ISA extensions as OpenSBI reads them: its
    riscv,isa-extensions, or else its riscv,isa string's."""
    listed = fdt_prop(fdt, path, "riscv,isa-extensions", False)
    if listed is not None:
        return set(fdt_strings(listed))
    head, *rest = fdt_strings(fdt_prop(fdt, path, "riscv,isa", False) or
                             b"\0")[0].lower().split("_")
    return set(head[4:]) | set(rest)


def board_harts(fdt, count):
    """{hart: CPU node}, each CPU node by its reg: harts 0 to COUNT - 1,
    each once."""
    out = {}
    for path in fdt.order:
        if fdt_prop(fdt, path, "device_type", False) == b"cpu\0":
            hart = fdt_reg(fdt, path)[0][0]
            require(hart not in out, f"two CPU nodes are hart {hart}")
            out[hart] = path
    require(sorted(out) == list(range(count)),
            f"the tree's CPUs are not harts 0-{count - 1}")
    return out


def board_rules(fdt, facts):
    """The board's own rules on its tree (B-3, B-6): harts 0 to 15 by reg;
    the board's memory; the console named intel,xscale-uart first, for
    which alone the firmware base keeps the UART's unit enable, then its
    published name; no flash with an enabled path to the root; the RPMI
    mailbox, and each node whose mboxes holds its phandle, disabled; no
    CPU listing smepmp, and harts 0 to 2 listing h; no active syscon
    reset node with a regmap, whose page the firmware would add to the
    root OpenSBI domain."""
    harts = board_harts(fdt, facts["harts"]["count"])
    memory = [path for path in fdt.order if
              fdt_prop(fdt, path, "device_type", False) == b"memory\0"]
    require(len(memory) == 1 and fdt_reg(fdt, memory[0]) == [(
        num(facts["memory"]["base"], "memory base"),
        num(facts["memory"]["size"], "memory size"))],
            "the tree's memory is not the board's")
    console = facts["root_devices"]["console"]
    require(compatibles(fdt, console["path"]) == [
        "intel,xscale-uart", console["compatible"]],
            f"the console {console['path']} is not named "
            "intel,xscale-uart, then its published name")
    mailboxes = {handle for handle, path in all_phandles(fdt).items()
                 if "riscv,rpmi-shmem-mbox" in compatibles(fdt, path)}
    for path in fdt.order:
        names, users = compatibles(fdt, path), fdt_prop(fdt, path, "mboxes",
                                                        False)
        require("jedec,spi-nor" not in names or not enabled(fdt, path),
                f"the flash {path} is enabled")
        require("riscv,rpmi-shmem-mbox" not in names or not active(
            fdt, path), f"the RPMI mailbox {path} is not disabled")
        require(users is None or not mailboxes & set(fdt_cells(users)) or
                not active(fdt, path),
                f"{path} names the RPMI mailbox and is not disabled")
        require(not {"syscon-poweroff", "syscon-reboot"} & set(names) or
                fdt_prop(fdt, path, "regmap", False) is None or
                not active(fdt, path), "the tree has a syscon reset node")
    for hart, path in harts.items():
        listed = extensions(fdt, path)
        require("smepmp" not in listed, f"CPU {hart} lists smepmp")
        require(hart > 2 or "h" in listed, f"hart {hart} does not list h")


def board_regions(fdt, symbols, facts):
    """The root OpenSBI domain's regions on the board, from the board's
    facts and the tree's reg, as platform_regions() has k3-like's: the
    firmware's two at its load address, with the board's harts, ending by
    firmware.end_max; the console's page, shared; the M-level APLIC and
    IMSIC, each its reg at the fact's base; the CLINT's 64 KiB, these
    four MMIO and found at their facts' paths; and every address. The
    firmware's heap is the tree's heap-size, as the firmware reads it
    (tree_heap()), else the firmware base's default for the board's
    harts."""
    load, harts = num(facts["firmware"]["load"], "load"), \
        facts["harts"]["count"]
    heap = tree_heap(fdt)
    if heap is None:
        heap = 0x8000 + 0x1000 * harts + \
            symbols["_tlb_info_size"] * harts * harts
    end = symbols["_fw_end"] + harts * 8192 + ((heap + 1023) & ~1023)
    rows = [Region("firmware-rw", *rounded(
        load + symbols["_fw_rw_start"], end - symbols["_fw_rw_start"]),
                   ("read", "write"), (), True),
            Region("firmware-rx", *rounded(
                load + symbols["_fw_start"],
                symbols["_fw_rw_start"] - symbols["_fw_start"]),
                   ("read", "execute"), (), True)]
    require(all(row.base + row.size <= num(facts["firmware"]["end_max"],
                                           "end_max") for row in rows),
            "the firmware's regions pass end_max")
    for key, name, fixed in (("console", "uart", 0x1000),
                             ("aplic-m", "aplic-m", None),
                             ("imsic-m", "imsic-m", None),
                             ("clint", "aclint-mtimer", 0x10000)):
        fact = facts["root_devices"][key]
        base, path = num(fact["base"], key), fact["path"]
        require(path in fdt.nodes and active(fdt, path) and
                fact["compatible"] in "\0".join(compatibles(fdt, path)),
                f"the root device {key} is not {path}")
        registers = fdt_reg(fdt, path)
        size = fixed or registers[0][1]
        require(registers[0][0] == base and all(
            base <= address and address + length <= base + size
            for address, length in registers) and size & (size - 1) == 0
                and base % size == 0,
                f"the root device {key} is not one region at {base:#x}")
        shared = key == "console"
        rows.append(Region(name, base, size, ("read", "write"), (
            "read", "write") if shared else (), False, shared, True))
    return rows + [Region("all-addresses", 0, 1 << 64, (), RIGHTS)]


def banner_line(row):
    """ROW as sbi_domain_dump() prints a region of an OpenSBI domain,
    after its name: its first and last address, then its M and S/U
    marks, MMIO and firmware first."""
    def marks(first, held):
        return "(" + ",".join(first + [mark for right, mark in zip(
            RIGHTS, "RWX") if right in held]) + ")"
    last = (1 << 64) - 1 if row.order == 64 else row.base + row.size - 1
    return (f"0x{row.base:016x}-0x{last:016x} M: " +
            marks(["I"] * row.mmio + ["F"] * row.firmware, row.m) +
            " S/U: " + marks([], row.su))


def root_check(root, image, firmware, base_dts, roots):
    """IMAGE-root.json (be-mvp-k3-root-v1): its image, its firmware's and
    step 4's SHA-256, and the root regions in the firmware's order
    (sort_regions(), sanitize_domain()'s), each as its banner prints it."""
    require(sorted(root) == ["base_tree_sha256", "firmware_sha256", "image",
                             "regions", "schema"] and
            root["schema"] == "be-mvp-k3-root-v1" and
            root["image"] == image and
            root["firmware_sha256"] == sha(firmware) and
            root["base_tree_sha256"] == sha(base_dts),
            "root file identities differ")
    require(root["regions"] == [banner_line(row)
                                for row in sort_regions(roots)],
            "the root regions differ")


def off_rules(fdt):
    """Boundary off: no OpenSBI node and no config-digest; and no
    heap-size, so that the firmware sizes its heap itself."""
    require(not any(name.startswith("opensbi,") for path in fdt.order
                    for name in compatibles(fdt, path)) and
            not any("config-digest" in rows for rows in fdt.nodes.values()),
            "the boundary-off tree holds an OpenSBI node or a digest")
    require(not any("heap-size" in rows for rows in fdt.nodes.values()),
            "the boundary-off tree holds a heap-size")


def combine(profile, extent_ranges):
    rows = [Region(name, *extent_ranges[name], (), held)
            for name, held in profile.items()]
    rows.sort(key=lambda row: (row.base, row.size, row.name))
    changed = True
    while changed:
        changed, result, at = False, [], 0
        while at < len(rows):
            if at + 1 < len(rows):
                a, b = rows[at:at + 2]
                size = a.size + b.size
                if (a.su == b.su and a.base + a.size == b.base and
                        size & (size - 1) == 0 and a.base % size == 0):
                    result.append(Region(f"{a.name}+{b.name}", a.base, size,
                                         (), a.su))
                    at += 2
                    changed = True
                    continue
            result.append(rows[at])
            at += 1
        rows = result
    return rows


def sort_regions(rows):
    rows = sorted(rows, key=lambda row: (
        0 if row.firmware else 1, row.order, row.base))
    return [row for at, row in enumerate(rows)
            if not any(row.flags == later.flags and
                       later.base <= row.base and
                       row.base + row.size <= later.base + later.size
                       for later in rows[at + 1:])]


def pmpaddr(row):
    if row.order == 64:
        return (1 << 64) - 1
    mask = (1 << (row.order - 2)) - 1
    return ((row.base >> 2) & ~mask) | (mask >> 1)


def cfg(row, mode):
    bits = {"read": PMP_R, "write": PMP_W, "execute": PMP_X}
    if mode == "plain":
        return PMP_A | sum(bits[right] for right in row.su)
    if row.shared:
        return PMP_A | PMP_W | PMP_X
    if row.m and not row.su:
        return PMP_A | PMP_L | sum(bits[right] for right in row.m)
    require(row.su and not row.m, "unsupported Smepmp rights")
    return PMP_A | sum(bits[right] for right in row.su)


def pmp_table(rows, mode):
    out = []
    if mode == "smepmp":
        out.append({"index": 0, "config": "0x00",
                    "address": "not-compared", "region": "reserved"})
    for row in sort_regions(rows):
        out.append({"index": len(out), "config": f"0x{cfg(row, mode):02x}",
                    "address": hex(pmpaddr(row)), "region": row.name})
    while len(out) < 16:
        out.append({"index": len(out), "config": "0x00",
                    "address": "not-compared", "region": "off"})
    require(len(out) == 16, "PMP table exceeds sixteen")
    return out


def table_equal(got, wanted, label):
    require(len(got) == len(wanted) == 16, f"{label}: entry count differs")
    for actual, expected in zip(got, wanted):
        require(actual["index"] == expected["index"] and
                actual["config"] == expected["config"] and
                actual["region"] == expected["region"],
                f"{label}: entry {expected['index']} metadata differs")
        if expected["config"] != "0x00":
            require(actual["address"] == expected["address"],
                    f"{label}: entry {expected['index']} address differs")


def tables_check(tables, identity, firmware, base_dts, fdt, extent_ranges,
                 profiles, symbols, control="confined", roots=None, count=8,
                 modes=("plain", "smepmp")):
    require(tables.get("schema") == "be-pmp-tables-v1" and
            tables.get("control_hart") == control and
            tables["descriptor_identity"] == identity and
            tables["firmware_sha256"] == sha(firmware) and
            tables["base_tree_sha256"] == sha(base_dts),
            "expected-table identities differ")
    roots = platform_regions(fdt, symbols) if roots is None else roots
    inherited = [row for row in roots if row.firmware or
                 (row.m and not row.su)]
    require(sorted(tables["modes"]) == sorted(modes), "PMP modes differ")
    for mode in modes:
        rows = tables["modes"][mode]
        require(sum(row["state"] == "never-started" for row in rows) ==
                count and
                sum(row["state"] == "boot" for row in rows) == 3 and
                sum(row["state"] == "confined" for row in rows) ==
                3 - (control == "boot"),
                f"{mode}: state table counts")
        for hart in range(count):
            never = [row for row in rows if row["hart"] == hart and
                     row["state"] == "never-started"]
            require(len(never) == 1, f"{mode}: hart {hart} never-started")
            table_equal(never[0]["entries"], [
                {"index": index, "config": "0x00",
                 "address": "not-compared", "region": "off"}
                for index in range(16)], f"{mode}: hart {hart} never-started")
        boot = pmp_table(roots, mode)
        for hart in profiles:
            got_boot = next(row["entries"] for row in rows
                            if row["hart"] == hart and row["state"] == "boot")
            table_equal(got_boot, boot, f"{mode}: hart {hart} boot table")
            if (hart, control) == (0, "boot"):
                continue
            got_confined = next(row["entries"] for row in rows
                                if row["hart"] == hart and
                                row["state"] == "confined")
            expected = pmp_table(combine(profiles[hart], extent_ranges) +
                                 inherited, mode)
            table_equal(got_confined, expected,
                        f"{mode}: hart {hart} confined table")


def run(command):
    result = subprocess.run(command, check=False, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE)
    require(result.returncode == 0, f"{command[0]} failed: "
            f"{result.stderr.decode('utf-8', 'replace').strip()}")
    return result.stdout.decode("ascii")


def elf_view(elf, nm, readelf):
    symbols = {}
    for line in run([nm, "-n", elf]).splitlines():
        row = line.split()
        if len(row) == 3:
            symbols.setdefault(row[2], []).append(int(row[0], 16))
    sections = {}
    section_re = re.compile(
        r"\s*\[\s*\d+\]\s+(\S+)\s+(\S+)\s+([0-9a-f]+)\s+"
        r"([0-9a-f]+)\s+([0-9a-f]+)\s+\S+\s+([A-Z]*)\b")
    for line in run([readelf, "-SW", elf]).splitlines():
        match = section_re.match(line)
        if match:
            name, kind, address, offset, size, flags = match.groups()
            sections[name] = {"kind": kind, "base": int(address, 16),
                              "offset": int(offset, 16),
                              "size": int(size, 16), "flags": flags}
    loads = []
    load_re = re.compile(
        r"\s*LOAD\s+0x[0-9a-f]+\s+0x([0-9a-f]+)\s+0x[0-9a-f]+\s+"
        r"0x([0-9a-f]+)\s+0x([0-9a-f]+)")
    for line in run([readelf, "-lW", elf]).splitlines():
        match = load_re.match(line)
        if match:
            loads.append(tuple(int(value, 16) for value in match.groups()))
    require(sections and loads, "ELF has no sections or LOAD segments")
    return symbols, sections, loads


def empty_padding(name, section_name, sections, loads, base, size):
    section = sections.get(section_name)
    require(section and section["kind"] == "NOBITS" and
            section["base"] == base and section["size"] == size,
            f"padding {name} is not its empty NOBITS section")
    for other_name, other in sections.items():
        if other_name == section_name or "A" not in other["flags"] or \
                other["kind"] == "NOBITS":
            continue
        require(other["base"] + other["size"] <= base or
                base + size <= other["base"],
                f"allocated section {other_name} lies in padding {name}")
    require(all(load_base + file_size <= base or base + size <= load_base
                for load_base, file_size, _ in loads),
            f"a file-backed LOAD byte lies in padding {name}")


def image_check(elf, nm, readelf, extent_ranges, layout):
    symbols, sections, loads = elf_view(elf, nm, readelf)

    def one(name):
        require(len(symbols.get(name, [])) == 1, f"ELF symbol {name}")
        return symbols[name][0]

    pairs = {
        "monitor-control-code": ("__be_monitor_control_start",
                                 "__be_monitor_control_end"),
        "monitor-shared-code": ("__be_monitor_shared_start",
                                "__be_monitor_shared_end"),
        "monitor-vs-code": ("__be_monitor_domain_start",
                            "__be_monitor_domain_end"),
        "control-data": ("__be_control_data_start", "__be_control_data_end"),
        "diagnostic": ("__be_diagnostic_start", "__be_diagnostic_end"),
        "control-stack": ("__be_control_stack_start",
                          "__be_control_stack_end"),
        "g0-gstage-pool": ("__be_mvp_pool_start", "__be_g0_pool_end"),
        "g0-published": ("__be_g0_published_start",
                         "__be_g0_published_end"),
        "g0-control-mailbox": ("__be_g0_control_mailbox_start",
                               "__be_g0_control_mailbox_end"),
        "g1-published": ("__be_g1_published_start",
                         "__be_g1_published_end"),
        "g1-control-mailbox": ("__be_g1_control_mailbox_start",
                               "__be_g1_control_mailbox_end"),
        "g0-hart-mailbox": ("__be_g0_hart_mailbox_start",
                            "__be_g0_hart_mailbox_end"),
        "g1-hart-mailbox": ("__be_g1_hart_mailbox_start",
                            "__be_g1_hart_mailbox_end"),
        "g0-private": ("__be_g0_private_start", "__be_g0_private_end"),
        "g1-private": ("__be_g1_private_start", "__be_g1_private_end"),
        "mvp-control-code": ("__be_mvp_control_text_start",
                             "__be_mvp_control_text_end"),
        "mvp-vs-code": ("__be_mvp_domain_text_start",
                        "__be_mvp_domain_text_end"),
        "sealed-configuration": ("__be_mvp_sealed_start",
                                 "__be_mvp_sealed_end"),
        "measurement-log": ("__be_mvp_log_start", "__be_mvp_log_end"),
    }
    # G1's pool begins at the preceding G0 mailbox end.
    pairs["g1-gstage-pool"] = ("__be_g0_control_mailbox_end",
                               "__be_g1_pool_end")
    for name, (start, end) in pairs.items():
        require(extent_ranges[name] == (one(start), one(end) - one(start)),
                f"ELF extent {name} differs")
    boot_ranges = {
        "monitor boot text": ("__be_monitor_boot_start",
                              "__be_monitor_boot_end",
                              layout["MONITOR_BOOT_TEXT_HPA"],
                              layout["MONITOR_BOOT_TEXT_BYTES"]),
        "monitor input": ("__be_input_start", "__be_input_end",
                          layout["MONITOR_INPUT_HPA"],
                          layout["MONITOR_INPUT_BYTES"]),
        "MVP boot text": ("__be_mvp_boot_text_start",
                          "__be_mvp_boot_text_end",
                          layout["MVP_BOOT_TEXT_HPA"],
                          layout["MVP_BOOT_TEXT_BYTES"]),
        "MVP boot rodata": ("__be_mvp_rodata_start",
                            "__be_mvp_rodata_end",
                            layout["MVP_BOOT_RODATA_HPA"],
                            layout["MVP_BOOT_RODATA_BYTES"]),
        "MVP boot data": ("__be_mvp_bss_start", "__be_mvp_sealed_start",
                          layout["MVP_BOOT_DATA_HPA"],
                          layout["MVP_BOOT_DATA_BYTES"]),
    }
    for name, (start, end, base, size) in boot_ranges.items():
        require((one(start), one(end) - one(start)) == (base, size),
                f"ELF boot-only range {name} differs")
    require(one("__be_control_confined_entry_slot_start") ==
            layout["CONTROL_CONFINED_ENTRY_HPA"] and
            one("be_mvp_hart_entry") == layout["G0_CONFINED_ENTRY_HPA"] ==
            layout["G1_CONFINED_ENTRY_HPA"] and
            one("__be_mvp_boot_text_start") == layout["PARK_HPA"] ==
            one("be_mvp_park_entry") == layout["PARK_ENTRY_HPA"],
            "ELF confined entry differs")
    padding = {
        "control-padding": ".control.pad", "control-tail": ".control.tail",
        "g0-read-padding-1": ".readpad.g0.1",
        "g0-read-padding-2": ".readpad.g0.2",
        "g1-read-padding-1": ".readpad.g1.1",
        "g1-read-padding-2": ".readpad.g1.2",
    }
    for name, section_name in padding.items():
        base, size = extent_ranges[name]
        empty_padding(name, section_name, sections, loads, base, size)


def expected_refusal(name, prefix, action):
    try:
        action()
    except Refused as error:
        require(str(error).startswith(prefix), f"{name}: {error!s} does not "
                f"start with {prefix!r}")
        return
    raise Refused(f"{name}: mutation was accepted")


def tree_mutations(descriptor_path, value, identity, domains, extent_ranges,
                   profiles, dtc, backend, scratch, control="confined"):
    scratch = pathlib.Path(scratch)
    if scratch.exists():
        shutil.rmtree(scratch)
    scratch.mkdir(mode=0o700, parents=True)
    base = scratch / "base.dts"
    base.write_text("""/dts-v1/;
/ { #address-cells = <2>; #size-cells = <2>;
 cpus { #address-cells = <1>; #size-cells = <0>;
  cpu@0 { device_type = "cpu"; reg = <0>; }; cpu@1 { device_type = "cpu"; reg = <1>; };
  cpu@2 { device_type = "cpu"; reg = <2>; }; cpu@3 { device_type = "cpu"; reg = <3>; };
  cpu@4 { device_type = "cpu"; reg = <4>; }; cpu@5 { device_type = "cpu"; reg = <5>; };
  cpu@6 { device_type = "cpu"; reg = <6>; }; cpu@7 { device_type = "cpu"; reg = <7>; };
 };
 memory@80000000 { device_type = "memory"; reg = <0 0x80000000 2 0>; };
 test@100000 { compatible = "sifive,test1"; reg = <0 0x100000 0 0x1000>; };
 uart@10000000 { compatible = "ns16550a"; reg = <0 0x10000000 0 0x100>; };
 aplic@c000000 { compatible = "riscv,aplic"; reg = <0 0xc000000 0 0x8000>; };
 imsic@24000000 { compatible = "riscv,imsics"; reg = <0 0x24000000 0 0x8000>; };
 timer@2000000 { compatible = "riscv,clint0"; reg = <0 0x2000000 0 0x10000>; };
}; 
""", encoding="utf-8")
    def render(name, mode):
        result = subprocess.run([
            sys.executable, "-I", "-B", backend, "--render", "--descriptor",
            descriptor_path, "--base-name", base.name, "--out-dts",
            scratch / name, "--dtc", dtc, "--control-hart", mode],
            check=False, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        require(result.returncode == 0, "backend render failed")
        return (scratch / name).read_text(encoding="utf-8")
    original = render("tree.dts", control)
    rendered = scratch / "tree.dts"
    clean_dtb = scratch / "clean.dtb"
    subprocess.run([dtc, "-I", "dts", "-O", "dtb", "-i", str(scratch),
                    "-o", str(clean_dtb), str(rendered)], check=True,
                   stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    raw = clean_dtb.read_bytes()
    clean_fdt = fdt_parse(raw)
    tree_check(clean_fdt, value, identity, profiles, domains, extent_ranges,
               control)
    _, total, struct_at, strings_at, _, _, _, _, _, struct_size = \
        struct.unpack_from(">10I", raw)
    at = struct_at + struct_size
    trailing = bytearray(raw[:at] + struct.pack(">I", NOP) + raw[at:])
    struct.pack_into(">I", trailing, 4, total + 4)
    struct.pack_into(">I", trailing, 12, strings_at + 4)
    struct.pack_into(">I", trailing, 36, struct_size + 4)
    expected_refusal("FDT trailing data", "FDT has data after",
                     lambda: fdt_parse(trailing))
    firmware = scratch / "firmware.bin"
    firmware.write_bytes(b"synthetic firmware\n")
    table_path = scratch / "tables.json"
    made = subprocess.run([
        sys.executable, "-I", "-B", backend, "--test-tables",
        "--descriptor", descriptor_path, "--base-dtb", clean_dtb,
        "--firmware-elf", firmware, "--base-dts", base,
        "--out-tables", table_path, "--dtc", dtc, "--control-hart",
        control], check=False,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    require(made.returncode == 0, "backend test-table generation failed")
    table_document, _ = read_json(table_path, True)
    symbols = {"_fw_start": 0, "_fw_rw_start": 0x40000,
               "_fw_end": 0x48000, "_tlb_info_size": 32}

    def block(text, name, edit):
        start = text.index(f"\t\t\t{name} {{")
        end = text.index("\t\t\t};", start) + len("\t\t\t};")
        return text[:start] + edit(text[start:end]) + text[end:]

    def check(name, prefix, edit, text=original):
        source = scratch / f"{name}.dts"
        output = scratch / f"{name}.dtb"
        source.write_text(edit(text), encoding="utf-8")
        compiled = subprocess.run([dtc, "-I", "dts", "-O", "dtb", "-i",
                                   str(scratch), "-o", str(output), str(source)],
                                  check=False, stdout=subprocess.PIPE,
                                  stderr=subprocess.PIPE)
        require(compiled.returncode == 0, f"{name}: dtc failed")
        expected_refusal(name, prefix, lambda: tree_check(
            fdt_parse(output.read_bytes()), value, identity, profiles,
            domains, extent_ranges, control))

    check("two-narrow", "be_g1: harts differs", lambda text: block(
        text, "be_g1", lambda body: body.replace(
            "possible-harts = <&{/cpus/cpu@2}>;",
            "possible-harts = <&{/cpus/cpu@1} &{/cpus/cpu@2}>;")))
    check("wrong-boot", "be_g0: boot differs", lambda text: block(
        text, "be_g0", lambda body: body.replace(
            "boot-hart = <&{/cpus/cpu@1}>;",
            "boot-hart = <&{/cpus/cpu@2}>;")))
    check("missing-list", "be_g0: allow differs", lambda text: block(
        text, "be_g0", lambda body: body.replace(
            "\n\t\t\t\tecall-allowlist;", "")))
    check("missing-cold",
          "FDT lacks /chosen/opensbi-config:cold-boot-harts", lambda text:
          text.replace("\n\t\t\tcold-boot-harts = <&{/cpus/cpu@0}>;", ""))
    check("heap-size", "heap-size differs", lambda text: text.replace(
        "\n\t\t\tcold-boot-harts = <&{/cpus/cpu@0}>;",
        "\n\t\t\tcold-boot-harts = <&{/cpus/cpu@0}>;"
        "\n\t\t\theap-size = <0x40000>;"))
    check("vs-reset", "be_g0: reset differs", lambda text: block(
        text, "be_g0", lambda body: body.replace(
            "\n\t\t\t};", "\n\t\t\t\tsystem-reset-allowed;\n\t\t\t};")))
    check("digest-bit", "config-digest differs", lambda text: re.sub(
        r"(config-digest = <)0x([0-9a-f]{8})",
        lambda match: match.group(1) + f"0x{int(match.group(2), 16) ^ 1:08x}",
        text, count=1))
    check("wrong-resume", "be_g0: next differs", lambda text: block(
        text, "be_g0", lambda body: re.sub(
            r"(next-addr = <0x[0-9a-f]+ 0x)([0-9a-f]+)>;",
            lambda match: match.group(1) +
            f"{int(match.group(2), 16) + 0x1000:x}>;", body, count=1)))
    check("wrong-argument", "be_g0: arg differs", lambda text: block(
        text, "be_g0", lambda body: re.sub(
            r"(next-arg1 = <0x[0-9a-f]+ 0x)([0-9a-f]+)>;",
            lambda match: match.group(1) +
            f"{int(match.group(2), 16) + 0x1000:x}>;", body, count=1)))
    check("device-overlap", "I22(c):", lambda text: text.rsplit("};", 1)[0] +
          "\tdevice@102004000 { reg = <0x1 0x02004000 0 0x1000>; };\n};\n")
    def table_case(name, prefix, mutate):
        changed = copy.deepcopy(table_document)
        mutate(changed)
        expected_refusal(name, prefix, lambda: tables_check(
            changed, identity, firmware, base, clean_fdt, extent_ranges,
            profiles, symbols, control))

    own = 0 if control == "confined" else 1
    confined = lambda doc, mode: next(
        row for row in doc["modes"][mode]
        if row["hart"] == own and row["state"] == "confined")["entries"]
    table_case("active config",
               f"plain: hart {own} confined table: entry 0 metadata differs",
               lambda doc: confined(doc, "plain")[0].update(config="0x19"))
    table_case("active address",
               f"plain: hart {own} confined table: entry 0 address differs",
               lambda doc: confined(doc, "plain")[0].update(address="0x1"))
    inherited_at = next(index for index, row in enumerate(
        confined(table_document, "plain")) if row["region"] == "aplic-m")
    table_case("missing inherited",
               f"plain: hart {own} confined table: entry {inherited_at} "
               "metadata differs",
               lambda doc: confined(doc, "plain")[inherited_at].update(
                   config="0x00", address="not-compared", region="off"))
    table_case("reserved entry",
               f"smepmp: hart {own} confined table: entry 0 metadata differs",
               lambda doc: confined(doc, "smepmp")[0].update(config="0x19"))
    off = copy.deepcopy(table_document)
    next(row for row in confined(off, "plain")
         if row["config"] == "0x00")["address"] = "0x1"
    tables_check(off, identity, firmware, base, clean_fdt, extent_ranges,
                 profiles, symbols, control)
    # M11-8: the tables name their step, the tree's.
    table_case("tables of the other step", "expected-table identities differ",
               lambda doc: doc.update(control_hart="boot" if control ==
                                      "confined" else "confined"))
    table_case("tables that name no step", "expected-table identities differ",
               lambda doc: doc.pop("control_hart"))
    # M11-B: the boot table holds the test device's page only where
    # the tree has a reset node that names the device, as OpenSBI's root
    # OpenSBI domain does. A base with one, its tree, and the backend's
    # tables of it; then each tree against the other's tables.
    reset_base = scratch / "base-reset.dts"
    test_node = ' test@100000 { compatible = "sifive,test1";'
    require(base.read_text(encoding="utf-8").count(test_node) == 1,
            "the synthetic base's test device")
    reset_base.write_text(base.read_text(encoding="utf-8").replace(
        test_node, ' poweroff { compatible = "syscon-poweroff"; '
        'regmap = <0x15>;\n  offset = <0>; value = <0x5555>; };\n'
        ' test@100000 { phandle = <0x15>; compatible = "sifive,test1";'),
        encoding="utf-8")
    reset_source, reset_dtb = scratch / "reset.dts", scratch / "reset.dtb"
    reset_source.write_text(original.replace(
        f'/include/ "{base.name}"', f'/include/ "{reset_base.name}"', 1),
        encoding="utf-8")
    subprocess.run([dtc, "-I", "dts", "-O", "dtb", "-i", str(scratch),
                    "-o", str(reset_dtb), str(reset_source)], check=True,
                   stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    reset_fdt = fdt_parse(reset_dtb.read_bytes())
    reset_path = scratch / "reset-tables.json"
    made = subprocess.run([
        sys.executable, "-I", "-B", backend, "--test-tables",
        "--descriptor", descriptor_path, "--base-dtb", reset_dtb,
        "--firmware-elf", firmware, "--base-dts", reset_base,
        "--out-tables", reset_path, "--dtc", dtc, "--control-hart",
        control], check=False, stdout=subprocess.PIPE,
        stderr=subprocess.PIPE)
    require(made.returncode == 0, "backend test-table generation failed")
    reset_tables, _ = read_json(reset_path, True)
    tables_check(reset_tables, identity, firmware, reset_base, reset_fdt,
                 extent_ranges, profiles, symbols, control)
    boot_regions = [[row["region"] for row in next(
        table["entries"] for table in doc["modes"]["plain"]
        if table["state"] == "boot")] for doc in (table_document,
                                                   reset_tables)]
    require("test-device" not in boot_regions[0] and
            "test-device" in boot_regions[1],
            "the backend's boot tables do not follow the reset node")
    wanted = f"plain: hart {next(iter(profiles))} boot table: entry " \
        f"{boot_regions[1].index('test-device')} metadata differs"
    expected_refusal("the test device's page, the tree without a reset node",
                     wanted, lambda: tables_check(
                         reset_tables, identity, firmware, reset_base,
                         clean_fdt, extent_ranges, profiles, symbols,
                         control))
    expected_refusal("no test device's page, the tree with a reset node",
                     wanted, lambda: tables_check(
                         table_document, identity, firmware, base, reset_fdt,
                         extent_ranges, profiles, symbols, control))
    check("hart 0 in a narrow domain", "be_g0: harts differs",
          lambda text: block(text, "be_g0", lambda body: body.replace(
              "possible-harts = <&{/cpus/cpu@1}>;",
              "possible-harts = <&{/cpus/cpu@0} &{/cpus/cpu@1}>;")))
    if control == "boot":
        check("step 1 with be_control", "OpenSBI domain names differ",
              lambda text: text, render("step-2.dts", "confined"))
        table_case("hart 0 confined in step 1", "plain: state table counts",
                   lambda doc: doc["modes"]["plain"].append(dict(
                       hart=0, state="confined", entries=confined(doc,
                                                                  "plain"))))
    else:
        check("step 2 without be_control", "OpenSBI domain names differ",
              lambda text: text, render("step-1.dts", "boot"))
    shutil.rmtree(scratch)
    return 23 + (control == "boot")


def actual_check(args, facts=None):
    """The check of one image; with FACTS, the board's (B-3), whose image
    may be named apart from its descriptor (--image)."""
    descriptor, descriptor_bytes = read_json(args.descriptor, True)
    identity = hashlib.sha256(descriptor_bytes).hexdigest()
    scenario, _ = read_json(args.scenario)
    layout = remap_layout(parse_layout(args.layout), args.layout, scenario)
    require(bool(args.test_widen) == bool(args.tests),
            "--test-widen and --tests go together")
    widen = declared_widening(test_widening(
        read_json(args.test_widen)[0], pathlib.Path(
            args.descriptor).resolve()), read_json(args.tests)[0],
        widening_headers(args.layout), layout) if args.test_widen else None
    extent_ranges, profiles, domains, pages, wide = descriptor_check(
        descriptor, identity, scenario, layout, widen)
    authority, _ = read_json(args.partition_authority, True)
    authority_check(authority, args.descriptor, identity, args.scenario,
                    args.layout, descriptor["image"])
    policy = read_json(args.authority_report)[0] if args.authority_report else None
    policy_check(policy, pages, domains, pristine_view(scenario, layout))
    require((scenario.get("schema") == V4) == bool(args.platform_description),
            "a v4 scenario's check, and only it, takes --platform-description")
    if args.platform_description:
        platform_check(scenario, read_json(args.platform_description)[0],
                       pathlib.Path(args.layout).with_name(UNIT_LAYOUT)
                       .read_text(encoding="utf-8"), extent_ranges, profiles,
                       domains, wide)
    fdt = fdt_parse(pathlib.Path(args.dtb).read_bytes())
    count = 8 if facts is None else facts["harts"]["count"]
    if facts is not None:
        board_rules(fdt, facts)
    tree_check(fdt, descriptor, identity, profiles, domains, extent_ranges,
               args.control_hart, count,
               None if facts is None else board_heap(facts))
    tables, _ = read_json(args.tables, True)
    symbols = firmware_symbols(args.firmware_elf, args.nm, args.readelf)
    roots = None if facts is None else board_regions(fdt, symbols, facts)
    tables_check(tables, identity, args.firmware_elf, args.base_dts, fdt,
                 extent_ranges, profiles, symbols, args.control_hart, roots,
                 count, ("plain", "smepmp") if facts is None else ("plain",))
    if facts is not None:
        root_check(read_json(args.root, True)[0], args.image or
                   descriptor["image"], args.firmware_elf, args.base_dts,
                   roots)
    image_check(args.image_elf, args.nm, args.readelf, extent_ranges, layout)
    result = {"schema": "be-partition-check-v1",
              "image": descriptor["image"], "identity": identity,
              "profiles": [{"hart": hart, "entries":
                            len(combine(profile, extent_ranges))}
                           for hart, profile in sorted(profiles.items())],
              "shared": len(descriptor["shared"]), "result": "pass",
              "control_hart": args.control_hart, "dtb_sha256": sha(args.dtb),
              "tables_sha256": sha(args.tables)}
    if facts is not None:
        result.update(image=args.image or descriptor["image"],
                      descriptor=descriptor["image"],
                      platform=facts["platform"], boundary="on",
                      root_sha256=sha(args.root))
    data = canonical(result)
    if args.record:
        write_new(args.record, data)
    print(f"BE_MVP_PARTITION_CHECK: PASS image={result['image']} "
          f"identity={identity[:12]} profiles="
          f"{','.join(str(row['entries']) for row in result['profiles'])}")


def off_check(args, facts):
    """The board's boundary-off image (B-3): its tree, the recipe's
    step 4, holds no OpenSBI node or digest and keeps the board's rules,
    and its root file is the root OpenSBI domain's regions of its own
    build. Not required, because nothing gives it: an OpenSBI domain of
    the project's, or a cold-boot hart (the firmware cold-boots on the
    hart that the SPL enters it on); the monitor's own code starts harts
    1 and 2, as every boundary-off image's does."""
    fdt = fdt_parse(pathlib.Path(args.dtb).read_bytes())
    off_rules(fdt)
    board_rules(fdt, facts)
    roots = board_regions(fdt, firmware_symbols(
        args.firmware_elf, args.nm, args.readelf), facts)
    root_check(read_json(args.root, True)[0], args.image, args.firmware_elf,
               args.base_dts, roots)
    if args.record:
        write_new(args.record, canonical({
            "schema": "be-partition-check-v1", "image": args.image,
            "platform": facts["platform"], "boundary": "off",
            "opensbi_domains": "none", "cold_boot": "any",
            "dtb_sha256": sha(args.dtb), "root_sha256": sha(args.root),
            "result": "pass"}))
    print(f"BE_MVP_PARTITION_CHECK: PASS image={args.image} boundary=off "
          f"root_regions={len(sort_regions(roots))}")


# The self-test's v4 unit (io-service's, design 4.3 to 4.7) and a platform
# description of its own, in the form that platform_check() reads.
UNIT_FIXTURE = {"name": "unit0", "owner": 1, "devices": ["function-00:02.0"],
                "registers": [{"domain": 1, "gpa": "0x40000000",
                               "hpa": "0x40000000", "bytes": "0x4000",
                               "rights": ["read", "write"]}],
                "routes": [{"source": "function-00:02.0:message"},
                           {"source": "aplic-s:34"}]}
PLATFORM_FIXTURE = {"schema": PLATFORM_SCHEMA, "devices": [
    {"name": "host", "registers": [{"name": "ecam", "base": "0x30000000",
                                    "size": "0x10000000", "state_of_i32": True}],
     "windows": [{"name": "memory-32", "base": "0x40000000",
                  "size": "0x40000000"}]},
    {"name": "function-00:02.0", "registers": [
        {"name": "bar0", "size": "0x4000", "placed_by": {
            "extent": "host:ecam", "offset": 16}, "windows": ["host:memory-32"],
         "state_of_i32": False}]}],
    "interrupt_files": [{"name": "file-h2-g1", "base": "0x28011000",
                         "size": "0x1000"}]}


def v4_cases(value, identity, scenario, layout, unit_layout):
    """SCENARIO and its descriptor VALUE made v4 ones, with UNIT_FIXTURE and
    PLATFORM_FIXTURE: they pass, and each misbehaving copy is refused by
    its own rule. Returns the cases' count."""
    hart, other = layout["DOMAIN1_HART"], layout["DOMAIN0_HART"]

    def check(edit_unit=None, edit_platform=None, after=None,
              text=unit_layout):
        unit, platform = copy.deepcopy(UNIT_FIXTURE), copy.deepcopy(
            PLATFORM_FIXTURE)
        for edit, item in ((edit_unit, unit), (edit_platform, platform)):
            if edit:
                edit(item)
        row, name = unit["registers"][0], "unit0-registers-1"
        good = dict(scenario, schema=V4, units=[unit], platform_description={
            "name": "fixture", "sha256": hashlib.sha256(json.dumps(
                platform, sort_keys=True, separators=(",", ":")).encode(
                )).hexdigest()})
        got = copy.deepcopy(value)
        got["extents"].append({"name": name, "base": row["hpa"], "size":
                               row["bytes"], "content": "device-registers"})
        next(row for row in got["profiles"] if row["hart"] == hart)[
            "access"].append({"extent": name, "rights": unit["registers"][0][
                "rights"]})
        got["devices"] = [{"unit": "unit0", "hart": hart, "extents": [name]}]
        got["interrupts"][hart]["sources"] += [
            row["source"] for row in unit["routes"]]
        if after:
            after(good, got)
        found = descriptor_check(got, identity, good, layout)
        platform_check(good, platform, text, *found[:3])

    def moved(good, got):
        for row in got["profiles"]:
            if row["hart"] in (hart, other):
                row["access"] = [access for access in row["access"]
                                 if access["extent"] != "unit0-registers-1"]
                row["access"] += [{"extent": "unit0-registers-1", "rights":
                                   ["read", "write"]}] * (row["hart"] == other)

    def bar(key, change):
        return lambda unit: unit["registers"][0].update({key: change})

    def h_bar(key, change):
        return lambda platform: platform["devices"][1]["registers"][0].update(
            {key: change})

    def tables_at(address):
        text, count = re.subn(r"(?m)^(#define\s+BE_MVP_UNIT_TABLES_HPA\s+)"
                              r"BE_MVP_C\(0x[0-9a-f]+\)",
                              rf"\g<1>BE_MVP_C({address})", unit_layout)
        require(count == 1, "the tables' extent is not in the unit layout")
        return text
    check()
    window = next(row for row in scenario["domains"]
                  if row["index"] == 1)["window"]["hpa"]
    extra = {"name": "extra", "base": hex(layout["G1_BLOCK_HPA"]),
             "size": "0x1000", "state_of_i32": False}
    cases = [
        ("BAR0 in the other profile", "descriptor profiles differ",
         {"after": moved}),
        ("no devices row", "descriptor devices or interrupts differ",
         {"after": lambda good, got: got.update(devices=[])}),
        ("a route's source missing", "descriptor devices or interrupts "
         "differ", {"after": lambda good, got: got["interrupts"][hart][
             "sources"].pop()}),
        ("registers in the other root", "unit unit0: registers outside",
         {"edit_unit": bar("domain", 0)}),
        ("executable registers", "unit unit0: registers outside",
         {"edit_unit": bar("rights", ["read", "write", "execute"])}),
        ("BAR0 over the window", "unit extent unit0-registers-1 meets",
         {"edit_unit": bar("hpa", window)}),
        ("another description", "the platform description is not",
         {"after": lambda good, got: good["platform_description"].update(
             sha256="0" * 64)}),
        ("a register in a profile", f"profile {hart} extent g1-private meets "
         "function-00:02.0:extra", {"edit_platform": lambda platform:
                                    platform["devices"][1][
                                        "registers"].append(extra)}),
        ("an interrupt file in a profile", "profile 0 extent g0-hart-mailbox "
         "meets file-x", {"edit_platform": lambda platform: platform[
             "interrupt_files"].append({"name": "file-x", "base": hex(
                 layout["G0_HART_MAILBOX_HPA"]), "size": "0x1000"})}),
        ("the tables' extent in a profile", f"profile {hart} extent g1-window "
         "meets the tables' extent", {"text": tables_at(hex(
             layout["G1_HPA"]))}),
        ("the tables' extent twice", "the tables' extent is not defined once",
         {"text": unit_layout + "#define BE_MVP_UNIT_TABLES_HPA "
          "BE_MVP_C(0x0)\n"}),
        ("BAR0 outside its window", "unit extent unit0-registers-1 is not",
         {"edit_platform": lambda platform: platform["devices"][0][
             "windows"][0].update(base="0x80000000")}),
        ("BAR0 of another size", "unit extent unit0-registers-1 is not",
         {"edit_platform": h_bar("size", "0x8000")}),
        ("BAR0 as state of I32", "unit extent unit0-registers-1 is not",
         {"edit_platform": h_bar("state_of_i32", True)}),
        ("a device not the description's", "unit unit0: a device is not",
         {"edit_unit": lambda unit: unit.update(devices=["function-00:03.0"])}),
    ]
    for name, prefix, edits in cases:
        expected_refusal(f"v4: {name}", prefix, lambda: check(**edits))
    return 1 + len(cases)


def v5_cases(value, identity, scenario, layout):
    """A v5 scenario and its descriptor VALUE (planning/mvp-m16-design.md,
    4.2): they pass; and, for each of its extents, g<d>-states, each copy is
    refused by its own rule whose extent is in another hart's profile,
    writable, absent from its own hart's profile or from the extents, or,
    in the scenario and the descriptor alike, inside another extent (the
    other VS domain's window, past its base), over the image's end, or over
    the Fedora kernel's load address; and each copy of the scenario is
    refused by its own rule of states_view() whose last extent names VS
    domain true, or the first's VS domain, or is absent, or is of another
    size than its VS domain's further G-stage roots take, or whose state
    gives a page rights for one VS domain alone. Returns the cases'
    count."""

    def check(edit=None):
        good, got = copy.deepcopy(scenario), copy.deepcopy(value)
        if edit:
            edit(good, got)
        descriptor_check(got, identity, good, layout)

    def held(name, holder, kept):
        def edit(good, got):
            row = next(row for row in got["profiles"]
                       if row["hart"] == holder)
            row["access"] = [item for item in row["access"] if item[
                "extent"] != name] + ([{"extent": name, "rights": kept}]
                                      if kept else [])
        return edit

    def placed(name, at, base):
        def edit(good, got):
            good["extents"][at]["hpa"] = hex(base)
            next(row for row in got["extents"] if row["name"] == name)[
                "base"] = hex(base)
        return edit

    def dropped(name):
        return lambda good, got: got.update(extents=[
            row for row in got["extents"] if row["name"] != name])
    check()
    count, end = 1, layout["MONITOR_HPA"] + layout["IMAGE_BYTES"]
    for at, row in enumerate(scenario["extents"]):
        index, size = row["domain"], num(row["bytes"], "extent bytes")
        name, hart = f"g{index}-states", layout[f"DOMAIN{index}_HART"]
        other, control = layout[f"DOMAIN{1 - index}_HART"], layout[
            "CONTROL_HART"]
        cases = [
            ("in the other VS domain's profile", f"states extent {name} is "
             f"in hart {other}'s profile", held(name, other, ["read"])),
            ("in the control hart's profile", f"states extent {name} is in "
             f"hart {control}'s profile", held(name, control, ["read"])),
            ("writable", f"states extent {name} is not read alone in hart "
             f"{hart}'s profile", held(name, hart, ["read", "write"])),
            ("absent from its profile", f"states extent {name} is not in "
             f"hart {hart}'s profile", held(name, hart, [])),
            ("absent from the extents", "descriptor extents differ",
             dropped(name)),
            ("inside the other VS domain's window", f"states extent {name} "
             "meets another extent", placed(name, at, layout[
                 f"G{1 - index}_HPA"] + size)),
            ("over the image's end", f"states extent {name} is not in the "
             "free memory", placed(name, at, end - end % size)),
            ("over the Fedora kernel's load address", f"states extent {name}"
             " is not in the free memory", placed(name, at, layout[
                 "FEDORA_KERNEL_HPA"] - size // 2)),
        ]
        for case, prefix, edit in cases:
            expected_refusal(f"v5: {name} {case}", prefix,
                             lambda: check(edit))
        count += len(cases)
    last, small = scenario["extents"][-1], layout["REMAP_EXTENT_SMALL"]
    size = num(last["bytes"], "extent bytes")
    name = f"g{last['domain']}-states"
    other = layout["REMAP_EXTENT_LARGE"] if size == small else small
    cases = [
        ("naming VS domain true", "states extents are not {domain",
         lambda good, got: good["extents"][-1].update(domain=True)),
        ("naming the first's VS domain", "a VS domain is named by two",
         lambda good, got: good["extents"][-1].update(
             domain=scenario["extents"][0]["domain"])),
        ("absent from the scenario", "states extents are not those",
         lambda good, got: good["extents"].pop()),
        ("of another size", f"states extent {name} is not {size:#x}",
         lambda good, got: good["extents"][-1].update(bytes=hex(other))),
        ("beside a state of one VS domain's rights", "states are not rights",
         lambda good, got: good["states"][0]["rights"].__setitem__(
             0, [["read"]]))]
    for case, prefix, edit in cases:
        expected_refusal(f"v5: {name} {case}", prefix, lambda: check(edit))
    return count + len(cases)


def v6_cases(value, identity, scenario, layout):
    """A v6 scenario and its descriptor VALUE (planning/mvp-m18-design.md,
    4.3 and 4.7): they pass; for each copy, g<d>-pristine, the copy moved
    in both to end at the first VS domain's window passes (that end is
    inclusive), and each changed copy is refused by its own rule: in
    another hart's profile, writable, absent from its own hart's profile
    or from the extents, of another content, or, in the scenario and the
    descriptor alike, off its alignment, over the staging reserve's end,
    at the first VS domain's window, or over another copy; each changed
    scenario by pristine_view()'s rules; own-software on hart 0, absent
    from a VS-domain hart, or before own-timer, and a v4 unit's route
    that names it; and the authority report's restartable rows of another
    place or absent. Returns the cases' count."""

    def check(edit=None):
        good, got = copy.deepcopy(scenario), copy.deepcopy(value)
        if edit:
            edit(good, got)
        descriptor_check(got, identity, good, layout)

    def held(name, holder, kept):
        def edit(good, got):
            row = next(row for row in got["profiles"]
                       if row["hart"] == holder)
            row["access"] = [item for item in row["access"] if item[
                "extent"] != name] + ([{"extent": name, "rights": kept}]
                                      if kept else [])
        return edit

    def placed(name, at, base):
        def edit(good, got):
            good["restartable"][at]["hpa"] = hex(base)
            next(row for row in got["extents"] if row["name"] == name)[
                "base"] = hex(base)
        return edit

    def doubled(name, at, index):
        def edit(good, got):
            twin = f"g{1 - index}-pristine"
            good["restartable"].append(dict(good["restartable"][at],
                                            domain=1 - index))
            got["extents"].append(dict(next(
                row for row in got["extents"] if row["name"] == name),
                                       name=twin))
            held(twin, layout[f"DOMAIN{1 - index}_HART"], ["read"])(good,
                                                                     got)
        return edit

    def unit_named(good, got):
        """VALUE made a v4 one with UNIT_FIXTURE, a route of its named
        own-software."""
        unit = copy.deepcopy(UNIT_FIXTURE)
        unit["routes"].append({"source": "own-software"})
        good.update(schema=V4, units=[unit])
        row, name = unit["registers"][0], "unit0-registers-1"
        got["extents"] = [item for item in got["extents"] if item[
            "content"] != "pristine-copy"] + [{
                "name": name, "base": row["hpa"], "size": row["bytes"],
                "content": "device-registers"}]
        for profile in got["profiles"]:
            profile["access"] = [item for item in profile["access"] if not
                                 item["extent"].endswith("-pristine")] + (
                [{"extent": name, "rights": row["rights"]}] if
                profile["hart"] == layout["DOMAIN1_HART"] else [])
    check()
    count, top = 1, layout["STAGING_HPA"] + layout["STAGING_BYTES"]
    control = layout["CONTROL_HART"]
    for at, row in enumerate(scenario["restartable"]):
        index, base = row["domain"], num(row["hpa"], "copy hpa")
        name, hart = f"g{index}-pristine", layout[f"DOMAIN{index}_HART"]
        other = layout[f"DOMAIN{1 - index}_HART"]
        check(placed(name, at, layout["G0_HPA"] - PRISTINE_BYTES))
        cases = [
            ("in the other VS domain's profile", f"copy {name} is in hart "
             f"{other}'s profile", held(name, other, ["read"])),
            ("in the control hart's profile", f"copy {name} is in hart "
             f"{control}'s profile", held(name, control, ["read"])),
            ("writable", f"copy {name} is not read alone in hart {hart}'s "
             "profile", held(name, hart, ["read", "write"])),
            ("absent from its profile", f"copy {name} is not in hart "
             f"{hart}'s profile", held(name, hart, [])),
            ("absent from the extents", "descriptor extents differ",
             lambda good, got: got.update(extents=[
                 item for item in got["extents"] if item["name"] != name])),
            ("of another content", f"copy {name} is not of content",
             lambda good, got: next(item for item in got["extents"] if item[
                 "name"] == name).update(content="padding")),
            ("off its alignment", f"copy {name} is not aligned", placed(
                name, at, base + PRISTINE_BYTES // 2)),
            ("over the staging reserve's end", f"copy {name} is not between",
             placed(name, at, top - PRISTINE_BYTES // 2)),
            ("at the first VS domain's window", f"copy {name} is not between",
             placed(name, at, layout["G0_HPA"])),
            ("over another copy", f"copy {name} meets another extent",
             doubled(name, at, index)),
        ]
        for case, prefix, edit in cases:
            expected_refusal(f"v6: {name} {case}", prefix,
                             lambda: check(edit))
        count += 1 + len(cases)
    first, harts = scenario["restartable"][0], [
        layout["DOMAIN0_HART"], layout["DOMAIN1_HART"]]
    cases = [
        ("a copy for VS domain true", "restartable is not {domain",
         lambda good, got: good["restartable"][0].update(domain=True)),
        ("a copy for no VS domain", "restartable is not {domain",
         lambda good, got: good["restartable"][0].update(domain=2)),
        ("a copy with a key of its own", "restartable is not {domain",
         lambda good, got: good["restartable"][0].update(rights=["read"])),
        ("no restartable", "restartable is not {domain",
         lambda good, got: good.pop("restartable")),
        ("two copies for one VS domain", "a VS domain is restartable twice",
         lambda good, got: good["restartable"].append(dict(first, hpa=hex(
             num(first["hpa"], "copy hpa") - PRISTINE_BYTES)))),
        ("a copy of another size", f"copy g{first['domain']}-pristine is "
         f"not {PRISTINE_BYTES:#x}", lambda good, got: good["restartable"][
             0].update(bytes=hex(PRISTINE_BYTES // 2))),
        ("own-software on hart 0", "descriptor devices or interrupts differ",
         lambda good, got: got["interrupts"][control]["sources"].append(
             "own-software")),
        ("own-software absent from VS domain 0's hart", "descriptor devices "
         "or interrupts differ", lambda good, got: got["interrupts"][harts[
             0]]["sources"].remove("own-software")),
        ("own-software before own-timer on VS domain 1's hart", "descriptor "
         "devices or interrupts differ", lambda good, got: got["interrupts"][
             harts[1]]["sources"].reverse()),
        ("a v4 unit's route named own-software", "a unit's route names a "
         "hart's own interrupt", unit_named)]
    for case, prefix, edit in cases:
        expected_refusal(f"v6: {case}", prefix, lambda: check(edit))
    copies = pristine_view(scenario, layout)
    domains, _ = scenario_view(scenario)
    report = {"subjects": [], "objects": [], "grants": [], "restartable": [
        {"domain_index": index, "hpa": hex(base), "bytes": hex(size),
         "subject": "x"} for index, base, size in copies.values()]}
    policy_check(report, [], domains, copies)
    for case, edit in (("of another place", lambda rows: rows[0].update(
            hpa=hex(num(rows[0]["hpa"], "hpa") - PRISTINE_BYTES))),
                       ("absent", lambda rows: rows.clear())):
        bad = copy.deepcopy(report)
        edit(bad["restartable"])
        expected_refusal(f"v6: the report's restartable rows {case}",
                         "authority report restartable differs",
                         lambda: policy_check(bad, [], domains, copies))
    return count + len(cases) + 3


def widen_cases(descriptor, scenario, layout, unit_layout, description,
                tests, headers):
    """io-service's descriptor widened as tools/gen-partition.py widens
    it for a test image: hart 1 given the unit's extent, shared, and hart 2
    given ECAM's buses 0 and 1, a new extent that the description's
    registers do not refuse, each pass; each misbehaving copy is refused.
    Returns the cases' count."""
    def widening(name, hart, base, size):
        extent = {"base": base, "size": size}
        return dict(extent, name=name, hart=hart, rights=["read", "write"],
                    leaves=[extent])

    def check(widen, checked=True, extra=None, recorded=None):
        value = copy.deepcopy(descriptor)
        value.update(image=widen["name"], test_widen=recorded or widen)
        name = "unit0-registers-1" if widen["hart"] == 1 else \
            f"test-{widen['name']}"
        if widen["hart"] == 1:
            value["shared"].append({"extent": name, "kind": "test-widen",
                                    "parties": [{"hart": hart, "rights": [
                                        "read", "write"]} for hart in (1, 2)]})
        else:
            value["extents"].append({"name": name, "base": widen["base"],
                                     "size": widen["size"],
                                     "content": "test-widen"})
        for hart in (widen["hart"],) + ((extra,) if extra else ()):
            next(row for row in value["profiles"] if row["hart"] == hart)[
                "access"].append({"extent": name, "rights": ["read",
                                                            "write"]})
        found = descriptor_check(value, "0" * 64, scenario, layout,
                                 widen if checked else None)
        platform_check(scenario, description, unit_layout, *found[:3],
                       found[4])

    bar0 = widening("wide-bar0", 1, "0x40000000", "0x4000")
    ecam = widening("wide-pass", 2, "0x30000000", "0x200000")
    check(bar0)
    check(ecam)
    test_widening(bar0, "build/io-tests/wide-bar0/wide-bar0.json")
    gate = dict(widening("wide-gate", 1, "0x3010000", "0x1000"), leaves=[
        {"base": "0x3010000", "size": "0x1000"},
        {"base": "0x118100000", "size": "0x4000"}])
    tables = widening("wide-tables", 2, "0x118100000", "0x4000")
    for widen in (bar0, ecam, gate, tables):
        declared_widening(widen, tests, headers, layout)
    other = {"base": "0x30200000", "size": "0x200000"}

    def declared(widen):
        return lambda: declared_widening(widen, tests, headers, layout)
    cases = [
        ("a widening that lists its own wrong leaf", "the test widening "
         "is not its switch PASS's leaf", declared(dict(ecam, leaves=[
             other], **other))),
        ("a widening that the declaration lacks", "the test widening "
         "'wide-none' is not one of", declared(dict(ecam,
                                                    name="wide-none"))),
        ("a switch whose leaf is not the extent", "the test widening is "
         "not its switch LEAF_MODEL's leaf", declared(dict(
             ecam, name="wide-leaf"))),
        ("SERVED_GATE's widening without its second leaf", "the test "
         "widening is not its switch SERVED_GATE's leaves", declared(dict(
             gate, leaves=gate["leaves"][:1]))),
        ("the wrong hart", "the test widening's hart is not VS domain 0's",
         declared(dict(bar0, hart=2))),
        ("widened, checked without it", "a widened descriptor checked",
         lambda: check(bar0, checked=False)),
        ("widened for another hart too", "descriptor profiles differ",
         lambda: check(ecam, extra=1)),
        ("a widening that is not the descriptor's", "the test widening is "
         "not the descriptor's", lambda: check(ecam, recorded=dict(
             ecam, base="0x30200000"))),
        ("a widening that is no leaf", "the test widening is not the",
         lambda: check(dict(ecam, leaves=[]))),
        ("outside a test image's directory", "a test widening outside",
         lambda: test_widening(bar0, "build/wide-bar0/wide-bar0.json"))]
    for name, prefix, run in cases:
        expected_refusal(f"widening: {name}", prefix, run)
    return 5 + len(cases)


def self_test(descriptor_path, scenario_path, layout_path, scratch,
              mutations=False, dtc=None, backend=None, control="confined",
              platform=None):
    descriptor, data = read_json(descriptor_path, True)
    scenario, _ = read_json(scenario_path)
    layout = remap_layout(parse_layout(layout_path), layout_path, scenario)
    identity = hashlib.sha256(data).hexdigest()
    extent_ranges, profiles, domains, *_ = descriptor_check(
        descriptor, identity, scenario, layout)
    unit_layout = pathlib.Path(layout_path).with_name(UNIT_LAYOUT).read_text(
        encoding="utf-8")
    # A v4 scenario's own descriptor against its platform description
    # (PLATFORM); a v5 or v6 scenario's own cases (v5_cases(), v6_cases());
    # the fixture's v4 cases on every other scenario.
    require((scenario.get("schema") == V4) == bool(platform),
            "a v4 scenario, and no other, takes --platform-description")
    if platform:
        platform_check(scenario, read_json(platform)[0], unit_layout,
                       extent_ranges, profiles, domains)
    cases = 1 + (1 + widen_cases(descriptor, scenario, layout, unit_layout,
                                 read_json(platform)[0], read_json(
                                     pathlib.Path(scenario_path).with_name(
                                         "tests.json"))[0],
                                 widening_headers(layout_path))
                 if platform else v5_cases(descriptor, identity, scenario,
                                           layout)
                 if scenario.get("schema") == V5 else
                 v6_cases(descriptor, identity, scenario, layout)
                 if scenario.get("schema") == V6 else
                 v4_cases(descriptor, identity, scenario, layout,
                          unit_layout))

    def refused(name, prefix, mutate):
        nonlocal cases
        value = copy.deepcopy(descriptor)
        mutate(value)
        expected_refusal(name, prefix, lambda: descriptor_check(
            value, identity, scenario, layout))
        cases += 1

    if mutations:
        # The first five are D-3's descriptor mutations.
        page = next(row["name"] for row in descriptor["extents"]
                    if row["content"] == "declared-page")
        refused("widened right", "descriptor profiles differ", lambda value: next(
            row for row in next(p for p in value["profiles"] if p["hart"] == 2)
            ["access"] if row["extent"] == page)["rights"].append("write"))
        refused("added extent", "descriptor profiles differ", lambda value: next(
            p for p in value["profiles"] if p["hart"] == 1)["access"].append(
                {"extent": "g1-window",
                 "rights": ["read", "write", "execute"]}))
        if scenario["name"] == "anchor":
            refused("secret extent", "descriptor profiles differ", lambda value: next(
                p for p in value["profiles"] if p["hart"] == 1)["access"].
                append({"extent": "secret-page", "rights": ["read"]}))
        refused("second writer", f"shared region {page}: writer differs",
                lambda value: next(
            party for party in next(row for row in value["shared"]
                                    if row["extent"] == page)["parties"]
            if party["hart"] == 2)["rights"].append("write"))
        refused("missing party", f"shared region {page}: parties differ",
                lambda value: next(
            row for row in value["shared"] if row["extent"] == page).
                update(parties=[next(row for row in value["shared"]
                                     if row["extent"] == page)["parties"][0]]))
        require(dtc and backend and scratch,
                "mutation test needs --dtc, --backend, and --scratch")
        scratch_path = pathlib.Path(scratch)
        scratch_path.mkdir(mode=0o700, parents=True, exist_ok=True)
        layout_text = pathlib.Path(layout_path).read_text(encoding="utf-8")
        duplicate = scratch_path / "layout-duplicate.h"
        duplicate.write_text(layout_text +
                             "\n#define BE_MVP_CONTROL_HART (0)\n",
                             encoding="utf-8")
        expected_refusal("layout alternate duplicate",
                         "BE_MVP_CONTROL_HART has 2 definitions",
                         lambda: parse_layout(duplicate))
        line = next(row for row in layout_text.splitlines()
                    if row.startswith("#define BE_MVP_CONTROL_HART"))
        inactive = scratch_path / "layout-inactive.h"
        inactive.write_text(layout_text.replace(
            line, f"#if 0\n{line}\n#endif", 1), encoding="utf-8")
        expected_refusal("layout #if 0",
                         "BE_MVP_CONTROL_HART at line",
                         lambda: parse_layout(inactive))
        cases += 2
        cases += tree_mutations(descriptor_path, descriptor, identity, domains,
                                extent_ranges, profiles, dtc, backend, scratch,
                                control)
        refused("console read in plain image", "descriptor call lists differ",
                lambda value: value["calls"][0]["allow"].insert(1, {
                    "extension": "0x4442434e", "function": "0x1",
                    "argument": "any", "maximum": "0x0"}))
        refused("profile for parked hart", "descriptor profiles differ",
                lambda value: value["profiles"].append(
                    {"name": "parked", "hart": 3, "access": []}))
        refused("foreign interrupt", "descriptor devices or interrupts differ",
                lambda value: value["interrupts"][0].update(sources=["ipi"]))
        shell_path = pathlib.Path(descriptor_path).with_name(
            f"{scenario['name']}-shell.json")
        shell, shell_data = read_json(shell_path, True)
        shell["calls"][0]["allow"] = [row for row in shell["calls"][0]["allow"]
                                      if row["function"] != "0x1"]
        expected_refusal("console read absent in shell",
                         "descriptor call lists differ", lambda:
                         descriptor_check(shell, hashlib.sha256(
                             shell_data).hexdigest(), scenario, layout))
        cases += 1
        authority, _ = read_json(pathlib.Path(descriptor_path).with_name(
            "authority-report.json"), True)
        next(row for row in authority["descriptors"]
             if row["image"] == descriptor["image"])["identity"] = "0" * 64
        expected_refusal("authority identity", "partition-authority "
                         "descriptor differs", lambda: authority_check(
                             authority, descriptor_path, identity,
                             scenario_path, layout_path, descriptor["image"]))
        cases += 1
        noncanonical = pathlib.Path(scratch).parent / "noncanonical.json"
        noncanonical.write_text(json.dumps(descriptor, indent=1) + "\n",
                                encoding="utf-8")
        expected_refusal("noncanonical descriptor", "P-CANON:",
                         lambda: read_json(noncanonical, True))
        noncanonical.unlink()
        cases += 1
        many = [Region(f"r{index}", 0x200000000 + index * 0x1000, 0x1000,
                       (), ("read",)) for index in range(17)]
        expected_refusal("seventeenth entry", "PMP table exceeds", lambda:
                         pmp_table(many, "plain"))
        cases += 1
        # Padding must stay empty: this exercises the same overlap predicate
        # as image_check without requiring a compiler.
        base, size = ranges(layout, scenario)[0]["control-padding"]
        sections = {
            ".control.pad": {"kind": "NOBITS", "base": base, "size": size,
                             "flags": "WA"},
            ".planted": {"kind": "PROGBITS", "base": base, "size": 4,
                         "flags": "A"},
        }
        expected_refusal("padding section", "allocated section .planted",
                         lambda: empty_padding("control-padding",
                                               ".control.pad", sections, [],
                                               base, size))
        cases += 1
    print(f"BE_MVP_PARTITION_CHECK_{'MUTATION' if mutations else 'SELF_TEST'}:"
          f" PASS cases={cases}")


def board_mutations(args, facts):
    """The board's mutations (B-3), each refused by its own rule, on the
    base of --base-dts (a stand-in at tier 1, the recipe's step 4 at the
    gate): the backend renders the descriptor onto it and writes its
    tables and root file from --firmware-elf, and each mutation of a tree
    is an override, by path, appended to the joined source."""
    scratch = pathlib.Path(args.scratch)
    if scratch.exists():
        shutil.rmtree(scratch)
    scratch.mkdir(mode=0o700, parents=True)
    descriptor, data = read_json(args.descriptor, True)
    identity = hashlib.sha256(data).hexdigest()
    extent_ranges, profiles, domains, *_ = descriptor_check(
        descriptor, identity, read_json(args.scenario)[0],
        parse_layout(args.layout))
    count, name = facts["harts"]["count"], descriptor["image"]
    base = pathlib.Path(args.base_dts).resolve()
    backend = [sys.executable, "-I", "-B", args.backend, "--platform",
               "k3-com260", "--platform-file", args.platform_file,
               "--base-dts", str(base), "--dtc", args.dtc, "--descriptor",
               args.descriptor, "--control-hart", args.control_hart]
    run(backend + ["--board-tree", "--out", str(scratch / "tree")])
    run(backend + ["--board-tables", "--firmware-elf", args.firmware_elf,
                   "--nm", args.nm, "--readelf", args.readelf, "--out",
                   str(scratch / "tables")])
    joined = (scratch / "tree" / f"{name}.dts").read_text(encoding="utf-8")
    fdt = fdt_parse((scratch / "tree" / f"{name}.dtb").read_bytes())
    tables, _ = read_json(scratch / "tables" / f"{name}-pmp.json", True)
    root, _ = read_json(scratch / "tables" / f"{name}-root.json", True)
    symbols = firmware_symbols(args.firmware_elf, args.nm, args.readelf)
    harts, runs, cases = board_harts(fdt, count), iter(range(1 << 16)), 0

    def checked(tree, tables=tables, root=root, board=facts):
        board_rules(tree, board)
        tree_check(tree, descriptor, identity, profiles, domains,
                   extent_ranges, args.control_hart, count, board_heap(board))
        roots = board_regions(tree, symbols, board)
        tables_check(tables, identity, args.firmware_elf, base, tree,
                     extent_ranges, profiles, symbols, args.control_hart,
                     roots, count, ("plain",))
        root_check(root, name, args.firmware_elf, base, roots)

    def compiled(text, source=joined):
        path = scratch / f"m-{next(runs)}.dts"
        path.write_text(source + text, encoding="utf-8")
        run([args.dtc, "-I", "dts", "-O", "dtb", "-i", str(base.parent),
             "-o", str(path.with_suffix(".dtb")), str(path)])
        return fdt_parse(path.with_suffix(".dtb").read_bytes())

    def refused(label, prefix, action):
        nonlocal cases
        expected_refusal(label, prefix, action)
        cases += 1

    def called(argv, prefix):
        with contextlib.redirect_stdout(io.StringIO()) as said:
            code = main(["--platform", "k3-com260"] + argv)
        if code != 1 or prefix not in said.getvalue():
            return
        raise Refused(prefix)

    def override(path, body):
        return f"\n&{{{path}}} {{\n{body}\n}};\n"

    def cells(*values):
        return "reg = <" + " ".join(f"{value >> 32:#x} {value & 0xffffffff:#x}"
                                    for value in values) + ">;"

    def isa(hart, drop=(), add=()):
        held = [item for item in fdt_strings(fdt_prop(
            fdt, harts[hart], "riscv,isa-extensions")) if item not in drop]
        return "riscv,isa-extensions = " + ", ".join(
            f'"{item}"' for item in held + list(add)) + ";"

    checked(fdt)
    memory = next(path for path in fdt.order if fdt_prop(
        fdt, path, "device_type", False) == b"memory\0")
    flash = next(path for path in fdt.order
                 if "jedec,spi-nor" in compatibles(fdt, path))
    lines, up = [], flash
    while up != "/":
        lines += [] if active(fdt, up) else [up]
        up = fdt_parent(up)
    mailbox = next(path for path in fdt.order
                   if "riscv,rpmi-shmem-mbox" in compatibles(fdt, path))
    handle = fdt_cells(fdt_prop(fdt, mailbox, "phandle"))[0]
    client = next(path for path in fdt.order if handle in fdt_cells(
        fdt_prop(fdt, path, "mboxes", False) or b""))
    published = [num(facts["tree_memory"][key], key) for key in ("base",
                                                                 "size")]
    console = facts["root_devices"]["console"]["path"]
    aplic = facts["root_devices"]["aplic-m"]
    park, rest = (" ".join(f"&{{{harts[hart]}}}" for hart in span)
                  for span in (range(3, 8), range(8, count)))
    be_park = "/chosen/opensbi-domains/be_park"
    config, heap = "/chosen/opensbi-config", board_heap(facts)
    for label, text, prefix in (
            ("be_park as QEMU's, harts 3 to 7", override(
                be_park, f"possible-harts = <{park}>;"),
             "CPU 8 has no phandle"),
            ("be_park as QEMU's, the other harts named elsewhere", override(
                be_park, f"possible-harts = <{park}>;\nk3-x = <{rest}>;"),
             "be_park: harts differs"),
            ("two CPU nodes of one hart", override(
                harts[count - 1], f"reg = <{count - 2:#x}>;"),
             "two CPU nodes are hart"),
            ("the published tree's memory", override(memory, cells(
                *published)), "the tree's memory is not the board's"),
            ("the flash's controller enabled", "".join(
                override(path, 'status = "okay";') for path in lines),
             f"the flash {flash} is enabled"),
            ("the RPMI mailbox enabled", override(mailbox,
                                                  'status = "okay";'),
             f"the RPMI mailbox {mailbox} is not disabled"),
            ("a client of the mailbox enabled", override(
                client, 'status = "okay";'),
             f"{client} names the RPMI mailbox"),
            ("a CPU listing smepmp", override(harts[3], isa(
                3, add=["smepmp"])), "CPU 3 lists smepmp"),
            ("a CPU listing smepmp in riscv,isa alone", override(
                harts[3], "/delete-property/ riscv,isa-extensions;\n"
                'riscv,isa = "rv64imac_smepmp";'), "CPU 3 lists smepmp"),
            ("hart 1 without h", override(harts[1], isa(1, drop=["h"])),
             "hart 1 does not list h"),
            ("a syscon reset node", "\n/ {\n\tk3-poweroff {\n\t\t"
             'compatible = "syscon-poweroff";\n\t\t'
             f"regmap = <&{{{console}}}>;\n\t}};\n}};\n",
             "the tree has a syscon reset node"),
            ("an M-level APLIC of more than one region", override(
                aplic["path"], cells(num(aplic["base"], "base"), 0x3000)),
             "the root device aplic-m is not one region"),
            ("the heap-size deleted", override(
                config, "/delete-property/ heap-size;"), "heap-size differs"),
            ("a heap-size 1 KiB larger, which moves no region", override(
                config, f"heap-size = <{heap + 1024:#x}>;"),
             "heap-size differs"),
            ("a heap-size of two cells", override(
                config, f"heap-size = <0x0 {heap:#x}>;"), "heap-size differs"),
            ("a second heap-size, in /chosen", override(
                "/chosen", f"heap-size = <{heap:#x}>;"),
             "a heap-size outside /chosen/opensbi-config")):
        refused(label, prefix, lambda: checked(compiled(text)))
    moved = copy.deepcopy(facts)
    moved["firmware"]["heap"] = "0x100000"
    # The tree's heap-size and the description's agree, so the heap's rule
    # holds; the regions, which the firmware takes from the tree's, move.
    refused("a heap-size that moves the firmware's regions, the "
            "description's too", "plain: hart 0 boot table",
            lambda: checked(compiled(override(
                config, "heap-size = <0x100000>;")), board=moved))
    for label, heap_text, prefix in (
            ("a description without firmware.heap", None,
             "the board description has no firmware.heap"),
            ("a description's heap of part of a KiB", "0x40001",
             "firmware.heap 0x40001 is not a whole number of KiB")):
        changed = copy.deepcopy(facts)
        changed["firmware"].pop("heap")
        if heap_text:
            changed["firmware"]["heap"] = heap_text
        refused(label, prefix, lambda: board_heap(changed))
    elsewhere = copy.deepcopy(facts)
    elsewhere["root_devices"]["console"]["path"] = "/soc/x"
    # The regions' path rule alone: the console's rule refuses this first.
    refused("a root device at another path", "the root device console is "
            "not /soc/x", lambda: board_regions(fdt, symbols, elsewhere))
    serial = facts["root_devices"]["console"]["compatible"]
    for label, names in (
            ("the console named as published alone", [serial]),
            ("the console's two names in the other order",
             [serial, "intel,xscale-uart"]),
            ("a third name before the console's two",
             ["snps,dw-apb-uart", "intel,xscale-uart", serial])):
        text = override(console, "compatible = " + ", ".join(
            f'"{item}"' for item in names) + ";")
        refused(label, f"the console {console} is not named",
                lambda: checked(compiled(text)))
    guarded = expected_tree_model(descriptor, domains, extent_ranges,
                                  profiles, args.control_hart,
                                  range(3, count - 1))
    refused("be_park without the last hart, the expectation too",
            "OpenSBI domain membership fails the guard",
            lambda: guard_model(guarded, guarded, count))
    refused("a boundary-off tree holding OpenSBI domains",
            "the boundary-off tree holds", lambda: off_rules(fdt))
    refused("a boundary-off tree with a heap-size",
            "the boundary-off tree holds a heap-size",
            lambda: off_rules(compiled(override(
                "/chosen", f"heap-size = <{heap:#x}>;"),
                f'/include/ "{base.name}"\n')))
    refused("a boundary-off tree without its last hart",
            f"the tree's CPUs are not harts 0-{count - 1}",
            lambda: board_rules(compiled(
                f"\n/delete-node/ &{{{harts[count - 1]}}};\n",
                f'/include/ "{base.name}"\n'), facts))
    narrow, both = copy.deepcopy(tables), copy.deepcopy(tables)
    narrow["modes"]["plain"] = [row for row in narrow["modes"]["plain"]
                                if row["state"] != "never-started" or
                                row["hart"] < 8]
    both["modes"]["smepmp"] = both["modes"]["plain"]
    refused("tables with QEMU's 8 never-started rows",
            "plain: state table counts", lambda: checked(fdt, tables=narrow))
    refused("tables with a Smepmp mode", "PMP modes differ",
            lambda: checked(fdt, tables=both))
    refused("a firmware past end_max", "the firmware's regions pass end_max",
            lambda: board_regions(fdt, dict(symbols, _fw_end=num(
                facts["firmware"]["end_max"], "end_max") - num(
                    facts["firmware"]["load"], "load")), facts))
    test = "0x0000000000100000-0x0000000000100fff M: (I,R,W) S/U: (R,W)"
    for label, edit, prefix in (
            ("a root file with a test-device region", lambda doc: doc[
                "regions"].insert(2, test), "the root regions differ"),
            ("a root region's marks changed", lambda doc: doc.update(
                regions=[doc["regions"][0].replace(") S/U", ",W) S/U")] +
                doc["regions"][1:]), "the root regions differ"),
            ("a root file of another firmware", lambda doc: doc.update(
                firmware_sha256="0" * 64), "root file identities differ")):
        changed = copy.deepcopy(root)
        edit(changed)
        refused(label, prefix, lambda: checked(fdt, root=changed))
    plain = ["--platform-file", args.platform_file]
    for label, argv, prefix in (
            ("arguments: no description", [], "needs --platform-file"),
            ("arguments: mutations without a firmware", plain + [
                "--mutation-test"], "board mutation arguments"),
            ("arguments: boundary off without an image", plain + [
                "--off"], "boundary-off arguments"),
            ("arguments: a check without a root file", plain,
             "board check arguments"),
            ("arguments: not a board description", [
                "--platform-file", args.descriptor], "is not be-mvp-k3")):
        refused(label, prefix, lambda: called(argv, prefix))
    shutil.rmtree(scratch)
    print(f"BE_MVP_PARTITION_CHECK_MUTATION: PASS platform="
          f"{facts['platform']} cases={cases + 1}")


def main(argv):
    parser = argparse.ArgumentParser()
    parser.add_argument("--descriptor")
    parser.add_argument("--partition-authority")
    parser.add_argument("--scenario")
    parser.add_argument("--layout")
    parser.add_argument("--authority-report")
    parser.add_argument("--dtb")
    parser.add_argument("--base-dts")
    parser.add_argument("--tables")
    parser.add_argument("--firmware-elf")
    parser.add_argument("--image-elf")
    parser.add_argument("--nm")
    parser.add_argument("--readelf")
    parser.add_argument("--record")
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--mutation-test", action="store_true")
    parser.add_argument("--scratch")
    parser.add_argument("--dtc")
    parser.add_argument("--backend")
    parser.add_argument("--control-hart", choices=("boot", "confined"),
                        default="confined")
    parser.add_argument("--platform", choices=("k3-like", "k3-com260"),
                        default="k3-like")
    parser.add_argument("--platform-file")
    parser.add_argument("--platform-description")
    parser.add_argument("--test-widen")
    parser.add_argument("--tests")
    parser.add_argument("--root")
    parser.add_argument("--image")
    parser.add_argument("--off", action="store_true")
    args = parser.parse_args(argv)
    checked = (args.descriptor, args.partition_authority, args.scenario,
               args.layout, args.dtb, args.base_dts, args.tables,
               args.firmware_elf, args.image_elf, args.nm, args.readelf)
    try:
        if args.platform == "k3-com260":
            require(args.platform_file, "the board needs --platform-file")
            facts = board_facts(args.platform_file)
            if args.mutation_test:
                require(all((args.descriptor, args.scenario, args.layout,
                             args.base_dts, args.dtc, args.backend,
                             args.firmware_elf, args.nm, args.readelf,
                             args.scratch)),
                        "board mutation arguments are missing")
                board_mutations(args, facts)
            elif args.off:
                require(all((args.dtb, args.base_dts, args.root,
                             args.firmware_elf, args.nm, args.readelf,
                             args.image)),
                        "boundary-off arguments are missing")
                off_check(args, facts)
            else:
                require(all(checked + (args.root,)),
                        "board check arguments are missing")
                actual_check(args, facts)
        elif args.self_test or args.mutation_test:
            require(args.descriptor and args.scenario and args.layout,
                    "self-tests require descriptor, scenario, and layout")
            self_test(args.descriptor, args.scenario, args.layout,
                      args.scratch, args.mutation_test, args.dtc, args.backend,
                      args.control_hart, args.platform_description)
        else:
            require(all(checked), "check arguments are missing")
            actual_check(args)
        return 0
    except (Refused, OSError, ValueError, KeyError, TypeError,
            subprocess.SubprocessError) as error:
        print(f"BE_MVP_PARTITION_CHECK: FAIL {error}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
