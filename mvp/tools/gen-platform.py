#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jmorris@namei.org>
"""Generate a machine's platform description (be-mvp-platform-description-v1).

Purpose: the platform description of planning/mvp-m15-design.md, 4.13: every
         device and every master of one machine, with what Revision 5's
         R5.8 asks of each, and what is not established. It is built offline
         from a machine declaration (platform/NAME.json: the machine row's
         QEMU options) and the table of QEMU's virt machine at the pinned tag
         (platform/qemu-virt.json), every entry of which cites its sources.
Trust:   this tool reads no QEMU source and runs no QEMU; tests/
         check-platform.py checks its output against the running machine's
         own reads, which it does not use. Every input is validated whole
         before anything is written; an option, a property, or a model that
         the table does not describe is refused, never described.
Scope:   the description's words are neutral (M15-R16): devices, masters, an
         element, interrupt files, sources, identities, holders, extents, and
         the state of I32. Its identity is the SHA-256 of its canonical
         compact form, tools/policy-check.py's digest().

  gen-platform.py generate --machine DECL --table TABLE --out DIR
  gen-platform.py fresh --machine DECL --table TABLE --description FILE
  gen-platform.py identity FILE
  gen-platform.py argv --machine DECL --table TABLE --row ROW --disk PATH
  gen-platform.py --self-test --machine DECL --table TABLE --scratch DIR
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
SCHEMA = "be-mvp-platform-description-v1"
MACHINE_SCHEMA = "be-mvp-machine-v1"
TABLE_SCHEMA = "be-mvp-platform-table-v1"
DISK = "@DISK@"
HEX = re.compile(r"0x(?:0|[1-9a-f][0-9a-f]*)\Z")
FIXED_HEX = {"vendor": re.compile(r"0x[0-9a-f]{4}\Z"),
             "device": re.compile(r"0x[0-9a-f]{4}\Z"),
             "class": re.compile(r"0x[0-9a-f]{6}\Z")}
IDENTITY = re.compile(r"0x[0-9a-f]{4}\Z")
CAPABILITY = re.compile(r"0x[0-9a-f]{2}\Z")
CITATION = re.compile(r"(?:qemu|opensbi|record):(?!/)(?![^:]*\.\.)"
                      r"[A-Za-z0-9_./-]+:[1-9][0-9]*(?:-[1-9][0-9]*)?\Z")
NAME = re.compile(r"(?:function-[0-9a-f]{2}:[0-9a-f]{2}\.[0-7]|virtio-mmio-[0-9]|"
                  r"flash-[01]|file-h[0-9]-(?:m|s|g[1-7])|test|rtc|clint|"
                  r"pci-host|element-0|platform-bus|aplic-m|aplic-s|uart-0|"
                  r"fw-cfg|ram|boot-rom)\Z")
TOKEN = re.compile(r"[a-z][a-z0-9-]{0,31}\Z")
PROPERTY = re.compile(r"([a-z][a-z0-9_.-]*)=([^,=]+)\Z")
SERIAL = re.compile(r"[A-Za-z0-9-]{1,20}\Z")
ADDR = re.compile(r"([0-9a-f]{2})\.0\Z")
KINDS = ("pci-host", "pci-function", "element", "interrupt-controller",
         "timer-and-ipi", "uart", "rtc", "reset-device",
         "firmware-configuration", "virtio-transport", "flash", "window")
REQUESTS = ("read", "write", "message")
WHO = ("firmware", "boot-chain")
WHEN = ("boot", "run")
RESET = ("bounded", "unbounded", "not-established")
TYPES = ("memory-32", "memory-64", "memory-32-prefetchable",
         "memory-64-prefetchable", "io")
TOP = ("schema", "machine", "rows", "inputs", "page", "harts", "memory",
       "interrupt_files", "devices", "elements", "relations", "not_established")
DEVICE = ("name", "kind", "registers", "windows", "identity", "capabilities",
          "sources", "identities", "controls", "persistent_state",
          "boot_source", "holders", "master")
MASTER = ("requests", "passes", "identities", "picks_identity", "translated",
          "fetch_marked", "coherent", "owner_can_change_coherence", "reach",
          "after_reset", "reset")
ELEMENT = ("name", "device", "passes", "applies", "how", "identity", "grain",
           "does_not_pass", "absent_ways_past", "writes", "after_reset",
           "state")
RELATIONS = ("pages", "sources", "identities", "media", "behind", "through",
             "moves", "acts")
DEFAULTS = {"windows": [], "identity": None, "capabilities": [],
            "identities": {}, "controls": [], "persistent_state": None,
            "master": None}


class Refused(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise Refused(message)


def load(path):
    data = pathlib.Path(path).read_bytes()
    require(data.isascii(), f"{path}: not ASCII")

    def pairs(items):
        out = {}
        for key, value in items:
            require(key not in out, f"{path}: duplicate key {key!r}")
            out[key] = value
        return out

    def constant(name):
        raise Refused(f"{path}: {name} is not JSON")

    try:
        return json.loads(data, object_pairs_hook=pairs,
                          parse_constant=constant)
    except json.JSONDecodeError as error:
        raise Refused(f"{path}: {error}") from error


def render(value):
    """The canonical rendering: keys sorted, and an object or a list on one
    line where it fits in 140 columns, else one entry a line, indented by
    one space a level."""
    def walk(item, pad):
        flat = json.dumps(item, sort_keys=True, ensure_ascii=True)
        if not isinstance(item, (dict, list)) or len(pad) + len(flat) <= 140:
            return flat
        inner = pad + " "
        if isinstance(item, dict):
            return "{\n" + ",\n".join(
                f"{inner}{json.dumps(key)}: {walk(item[key], inner)}"
                for key in sorted(item)) + f"\n{pad}}}"
        return "[\n" + ",\n".join(inner + walk(entry, inner)
                                   for entry in item) + f"\n{pad}]"

    return (walk(value, "") + "\n").encode("ascii")


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(
        ",", ":")).encode()).hexdigest()


def hx(number):
    return f"0x{number:x}"


def keys(value, wanted, label, optional=()):
    require(isinstance(value, dict), f"{label}: not an object")
    missing = sorted(set(wanted) - set(value))
    extra = sorted(set(value) - set(wanted) - set(optional))
    require(not missing and not extra,
            f"{label}: keys {missing} missing, {extra} not allowed")


def text(value, label):
    require(isinstance(value, str) and value and value.isascii() and
            "\n" not in value, f"{label}: not one line of ASCII text")


def number(value, label):
    require(isinstance(value, str) and HEX.match(value),
            f"{label}: {value!r} is not a hexadecimal string")
    return int(value, 16)


def integer(value, label, low=0, high=1 << 32):
    require(type(value) is int and low <= value <= high,
            f"{label}: {value!r} is not an integer from {low} to {high}")


def names(value, label, allowed=None):
    """A list of names: a closed tuple's in its order, others sorted."""
    require(isinstance(value, list) and all(isinstance(item, str)
                                            for item in value),
            f"{label}: not a list of names")
    for item in value:
        require(allowed is None or item in allowed,
                f"{label}: {item!r} is not one of {sorted(allowed or ())}")
    order = ([item for item in allowed if item in value]
             if isinstance(allowed, tuple) else sorted(set(value)))
    require(value == order, f"{label}: not in order, or a name twice")


def closed(value, allowed, label):
    require(value in allowed, f"{label}: {value!r} is not one of "
            f"{list(allowed)}")


def cited(entry, label):
    sources = entry.get("source") if isinstance(entry, dict) else None
    require(isinstance(sources, list) and sources,
            f"{label}: an entry without a source")
    for item in sources:
        require(isinstance(item, str) and CITATION.match(item),
                f"{label}: {item!r} is not a citation")


def uncite(entry):
    return {key: value for key, value in entry.items() if key != "source"}


# ------------------------------------------------------------ declaration
def properties(items, label):
    out = {}
    for item in items:
        match = PROPERTY.match(item)
        require(match, f"refused {label} property {item!r}")
        require(match.group(1) not in out,
                f"{label} property {match.group(1)} given twice")
        out[match.group(1)] = match.group(2)
    return out


def declaration(decl, table):
    keys(decl, ("schema", "name", "purpose", "options", "rows"), "declaration")
    require(decl["schema"] == MACHINE_SCHEMA, "declaration: not "
            f"{MACHINE_SCHEMA}")
    require(isinstance(decl["name"], str) and TOKEN.match(decl["name"]),
            "declaration: name is not a token")
    text(decl["purpose"], "declaration purpose")
    machine, rows = table["machine"], decl["rows"]
    require(isinstance(rows, dict) and rows, "declaration: no rows")
    for row, cpu in sorted(rows.items()):
        require(machine["cpus"].get(row) == cpu,
                f"row {row}: not a CPU of the table's")
    options = decl["options"]
    require(isinstance(options, list) and len(options) % 2 == 0 and all(
        isinstance(item, str) for item in options),
        "declaration options: not pairs of strings")
    seen, drives, functions = set(), {}, []
    root = table["pci"]["root"]["model"]
    for flag, value in zip(options[::2], options[1::2]):
        if flag in ("-machine", "-smp", "-m"):
            require(flag not in seen, f"option {flag} given twice")
            seen.add(flag)
        if flag == "-machine":
            kind, *rest = value.split(",")
            require(kind == machine["type"], f"refused machine {kind}")
            given = properties(rest, "machine")
            for key, wanted in sorted(machine["properties"].items()):
                require(key in given, f"machine property {key} missing")
            for key, item in sorted(given.items()):
                require(machine["properties"].get(key) == item,
                        f"refused machine property {key}={item}")
        elif flag in ("-smp", "-m"):
            require(value == machine[flag[1:]], f"refused {flag} {value}")
        elif flag == "-drive":
            given = properties(value.split(","), "drive")
            require(set(given) == {"if", "id", "format", "file"} and
                    given["if"] == "none" and given["format"] == "raw" and
                    given["file"] == DISK, f"refused drive {value}")
            require(TOKEN.match(given["id"]) and given["id"] not in drives,
                    f"refused drive id {given['id']}")
            drives[given["id"]] = False
        elif flag == "-device":
            model, *rest = value.split(",")
            entry = table["models"].get(model)
            require(entry is not None and model != root,
                    f"refused device model {model}")
            given = properties(rest, model)
            for key in sorted(given):
                require(key in entry["properties"],
                        f"refused property {key} of {model}")
            for key in entry["properties"]:
                require(key in given, f"property {key} of {model} missing")
            slot = ADDR.match(given["addr"])
            require(slot and 0 < int(slot.group(1), 16) < 32,
                    f"refused addr {given['addr']} of {model}")
            function = {"model": model, "slot": int(slot.group(1), 16),
                        "drive": given.get("drive")}
            if "serial" in given:
                require(SERIAL.match(given["serial"]),
                        f"refused serial {given['serial']} of {model}")
            if function["drive"] is not None:
                require(function["drive"] in drives,
                        f"drive {function['drive']} is not declared")
                require(not drives[function["drive"]],
                        f"drive {function['drive']} used twice")
                drives[function["drive"]] = True
            functions.append(function)
        else:
            raise Refused(f"refused option {flag}")
    for flag in ("-machine", "-smp", "-m"):
        require(flag in seen, f"option {flag} missing")
    for drive, used in sorted(drives.items()):
        require(used, f"drive {drive} is used by no device")
    slots = [item["slot"] for item in functions]
    for slot in slots:
        require(slots.count(slot) == 1, f"two functions at slot {slot:02x}")
    return functions


# ------------------------------------------------------------------ table
def check_table(table):
    keys(table, ("schema", "purpose", "pins", "machine", "boot", "masters",
                 "memory", "interrupt_files", "devices", "virtio", "pci",
                 "models", "elements", "absent", "not_established"), "table")
    require(table["schema"] == TABLE_SCHEMA, f"table: not {TABLE_SCHEMA}")
    text(table["purpose"], "table purpose")
    keys(table["pins"], ("qemu", "firmware"), "table pins")
    keys(table["pins"]["qemu"], ("tag", "commit", "package", "source"),
         "table pins.qemu")
    keys(table["pins"]["firmware"], ("commit", "source"), "table pins.firmware")
    entries = [("pins.qemu", table["pins"]["qemu"]),
               ("pins.firmware", table["pins"]["firmware"]),
               ("machine", table["machine"]), ("boot", table["boot"]),
               ("masters", table["masters"]), ("virtio", table["virtio"]),
               ("pci", table["pci"])]
    for section in ("memory", "interrupt_files", "devices", "elements",
                    "absent", "not_established"):
        require(isinstance(table[section], list), f"table {section}: not a "
                "list")
        entries += [(f"{section}[{index}]", item)
                    for index, item in enumerate(table[section])]
    require(isinstance(table["models"], dict), "table models: not an object")
    entries += [(f"models.{name}", item)
                for name, item in sorted(table["models"].items())]
    for label, entry in entries:
        cited(entry, f"table {label}")
    machine = table["machine"]
    keys(machine, ("type", "properties", "smp", "m", "harts", "page", "cpus",
                   "source"), "table machine")
    integer(machine["harts"], "table harts", 1, 10)
    require(machine["page"] == 4096, "table page: not 4096")
    keys(table["boot"], ("why", "source"), "table boot")
    keys(table["masters"], ("common", "source"), "table masters")
    keys(table["virtio"], ("count", "base", "stride", "size", "first_source",
                           "holds", "source"), "table virtio")
    integer(table["virtio"]["count"], "table virtio count", 0, 10)
    keys(table["pci"], ("configuration", "page", "swizzle", "element",
                        "header_controls", "holds", "holders", "root",
                        "source"), "table pci")
    keys(table["pci"]["swizzle"], ("first_source", "pins", "enters",
                                   "delivered_by"), "table swizzle")
    for name, model in sorted(table["models"].items()):
        keys(model, ("properties", "identity", "pin", "capabilities",
                     "registers", "vectors", "controls", "persistent_state",
                     "master", "source"), f"table models.{name}")
        require(name == table["pci"]["root"]["model"] or
                "addr" in model["properties"], f"table models.{name}: no addr")
        integer(model["pin"], f"table models.{name} pin", 0, 4)
    for index, item in enumerate(table["absent"]):
        keys(item, ("what", "source"), f"table absent[{index}]")
    for index, item in enumerate(table["interrupt_files"]):
        keys(item, ("level", "base", "stride", "size", "guests",
                    "identities", "holders", "source"),
             f"table interrupt_files[{index}]")
        closed(item["level"], ("m", "s"), f"table interrupt_files[{index}]")
        integer(item["guests"], f"table interrupt_files[{index}] guests", 0, 7)


# ------------------------------------------------------------ composition
def device(entry, boot):
    out = copy.deepcopy(DEFAULTS)
    out.update(copy.deepcopy(uncite(entry)))
    out.setdefault("boot_source", {"is": False, "why": boot})
    for item in out["sources"]:
        item["name"] = (f"{item['delivered_by']}:{item['source']}"
                        if item["kind"] == "wired" else f"{out['name']}:message")
    for item in out["controls"]:
        item["name"] = f"{out['name']}:{item['name']}"
    return out


def master(entry, common, passes=(), identities=()):
    out = dict(common)
    out.update(entry)
    out.setdefault("passes", list(passes))
    out.setdefault("identities", list(identities))
    return out


def function(table, slot, model_name, drive):
    model, pci = table["models"][model_name], table["pci"]
    name = f"function-00:{slot:02x}.0"
    identity = f"0x{slot << 3:04x}"
    element = pci["element"]
    sources = []
    if model["pin"]:
        swizzle = pci["swizzle"]
        sources.append({"kind": "wired", "source": swizzle["first_source"] + (
            slot + model["pin"] - 1) % swizzle["pins"],
            "enters": swizzle["enters"],
            "delivered_by": swizzle["delivered_by"]})
    if model["vectors"]:
        sources.append({"kind": "message", "vectors": model["vectors"]})
    controls = [dict(item, affects=[name])
                for item in pci["header_controls"] + model["controls"]]
    state = model["persistent_state"]
    return device({
        "name": name, "kind": "pci-function",
        "registers": [{"name": "configuration", "base": hx(
            number(pci["configuration"], "pci") + slot * 8 * number(
                pci["page"], "pci")), "size": pci["page"],
            "state_of_i32": True, "holds": pci["holds"]}] + copy.deepcopy(
                model["registers"]),
        "identity": dict(model["identity"]),
        "capabilities": copy.deepcopy(model["capabilities"]),
        "sources": sources, "identities": {element: identity},
        "controls": controls,
        "persistent_state": state.replace("{drive}", drive) if state and drive
        else state,
        "holders": copy.deepcopy(pci["holders"]),
        "master": master(model["master"], table["masters"]["common"],
                         [element], [identity])}, table["boot"]["why"])


def base_of(item):
    bases = [number(entry["base"], item["name"])
             for entry in item["registers"] + item["windows"]
             if "base" in entry]
    return (min(bases) if bases else 1 << 64, item["name"])


def describe(decl, table, decl_label, table_label):
    check_table(table)
    functions = declaration(decl, table)
    common, boot = table["masters"]["common"], table["boot"]["why"]
    devices = []
    for entry in table["devices"]:
        item = device(entry, boot)
        if item["master"] is not None:
            item["master"] = master(item["master"], common)
        devices.append(item)
    virtio = table["virtio"]
    for index in range(virtio["count"]):
        devices.append(device({
            "name": f"virtio-mmio-{index}", "kind": "virtio-transport",
            "registers": [{"name": "registers", "base": hx(
                number(virtio["base"], "virtio") + index * number(
                    virtio["stride"], "virtio")), "size": virtio["size"],
                "state_of_i32": False, "holds": virtio["holds"]}],
            "sources": [{"kind": "wired",
                         "source": virtio["first_source"] + index,
                         "enters": table["pci"]["swizzle"]["enters"],
                         "delivered_by": table["pci"]["swizzle"][
                             "delivered_by"]}],
            "holders": []}, boot))
    root = table["pci"]["root"]
    for item in [{"slot": root["slot"], "model": root["model"],
                  "drive": None}] + functions:
        devices.append(function(table, item["slot"], item["model"],
                                item["drive"]))
    devices.sort(key=base_of)
    everything = [item["name"] for item in devices]
    for item in devices:
        for control in item["controls"]:
            if control["affects"] == "all":
                control["affects"] = sorted(everything)
    elements = []
    for entry in table["elements"]:
        element = uncite(entry)
        element["passes"] = sorted(
            item["name"] for item in devices if item["master"] and
            element["name"] in item["master"]["passes"])
        elements.append(element)
    files = []
    for level in table["interrupt_files"]:
        for hart in range(table["machine"]["harts"]):
            start = number(level["base"], "file") + hart * number(
                level["stride"], "file")
            for guest in range(level["guests"] + 1):
                files.append({
                    "name": f"file-h{hart}-" + (f"g{guest}" if guest else
                                                level["level"]),
                    "hart": hart, "level": "guest" if guest else
                    level["level"], "guest": guest,
                    "base": hx(start + guest * number(level["size"], "file")),
                    "size": level["size"], "identities": level["identities"],
                    "holders": copy.deepcopy(level["holders"])})
    files.sort(key=lambda item: number(item["base"], item["name"]))
    value = {
        "schema": SCHEMA, "machine": decl["name"],
        "rows": sorted(decl["rows"]),
        "inputs": {"declaration": decl_label, "table": table_label},
        "page": table["machine"]["page"],
        "harts": list(range(table["machine"]["harts"])),
        "memory": [uncite(item) for item in table["memory"]],
        "interrupt_files": files, "devices": devices, "elements": elements,
        "relations": dict(relations(devices), media=[], behind=[], moves=[]),
        "not_established": [uncite(item) for item in table["not_established"]],
    }
    check_description(value)
    return value


def relations(devices):
    pages, sources, identities, through, acts = {}, {}, {}, [], []
    for item in devices:
        name = item["name"]
        for entry in item["registers"]:
            if "base" in entry:
                start = number(entry["base"], name)
                end = start + number(entry["size"], name) - 1
                for page in range(start >> 12, (end >> 12) + 1):
                    pages.setdefault(page, set()).add(name)
        for entry in item["sources"]:
            if entry["kind"] == "wired":
                sources.setdefault(entry["name"], set()).add(name)
                way = ["pci-host"] if item["kind"] == "pci-function" else []
                through.append({"device": name, "source": entry["name"],
                                "passes": way + [entry["enters"],
                                                 entry["delivered_by"]]})
            elif item["master"] and item["master"]["passes"]:
                through.append({"device": name, "source": entry["name"],
                                "passes": item["master"]["passes"]})
        for element, identity in sorted(item["identities"].items()):
            identities.setdefault((element, identity), set()).add(name)
        for control in item["controls"]:
            acts.append({"control": control["name"],
                         "affects": control["affects"]})
    return {
        "pages": [{"page": hx(page << 12), "devices": sorted(found)}
                  for page, found in sorted(pages.items()) if len(found) > 1],
        "sources": [{"source": source, "devices": sorted(found)}
                    for source, found in sorted(sources.items())
                    if len(found) > 1],
        "identities": [{"element": key[0], "identity": key[1],
                        "devices": sorted(found)}
                       for key, found in sorted(identities.items())
                       if len(found) > 1],
        "through": through, "acts": acts}


# ------------------------------------------------------------ the format
def holders(value, label):
    require(isinstance(value, list), f"{label} holders: not a list")
    for entry in value:
        keys(entry, ("who", "when", "what"), f"{label} holder")
        closed(entry["who"], WHO, f"{label} holder who")
        closed(entry["when"], WHEN, f"{label} holder when")
        text(entry["what"], f"{label} holder what")


def check_master(value, label, elements):
    keys(value, MASTER, f"{label} master")
    names(value["requests"], f"{label} requests", REQUESTS)
    names(value["passes"], f"{label} passes", elements)
    for item in value["identities"]:
        require(isinstance(item, str) and IDENTITY.match(item),
                f"{label} master identity {item!r}")
    for field in ("picks_identity", "translated", "fetch_marked", "coherent",
                  "owner_can_change_coherence"):
        require(type(value[field]) is bool, f"{label} {field}: not a boolean")
    require(value["reach"] is None or isinstance(value["reach"], str),
            f"{label} reach: not text or null")
    require((value["reach"] is None) == bool(value["passes"]) or not
            value["requests"], f"{label} reach: given where it passes an "
            "element, or missing where it passes none")
    text(value["after_reset"], f"{label} after_reset")
    closed(value["reset"], RESET, f"{label} master reset")


def check_registers(item, label, windows):
    fixed = []
    for entry in item["registers"]:
        if "base" in entry:
            keys(entry, ("name", "base", "size", "state_of_i32", "holds"),
                 f"{label} register")
            text(entry["holds"], f"{label} register holds")
            fixed.append(entry["name"])
        else:
            keys(entry, ("name", "size", "type", "placed_by", "windows",
                         "layout", "state_of_i32"), f"{label} register")
            closed(entry["type"], TYPES, f"{label} register type")
            keys(entry["placed_by"], ("extent", "offset"), f"{label} placed_by")
            require(entry["placed_by"]["extent"] in fixed,
                    f"{label} placed_by: no extent {entry['placed_by']['extent']}")
            number(entry["placed_by"]["offset"], f"{label} placed_by offset")
            names(entry["windows"], f"{label} windows", windows)
            for part in entry["layout"]:
                keys(part, ("name", "offset", "size"), f"{label} layout")
                require(number(part["offset"], label) + number(
                    part["size"], label) <= number(entry["size"], label),
                    f"{label} layout {part['name']} outside its register")
        require(TOKEN.match(entry["name"]), f"{label} register name")
        number(entry["size"], f"{label} register size")
        require(type(entry["state_of_i32"]) is bool, f"{label} state_of_i32")
    found = [entry["name"] for entry in item["registers"]]
    require(len(found) == len(set(found)), f"{label}: a register name twice")


def check_device(item, label, context):
    keys(item, DEVICE, label)
    closed(item["kind"], KINDS, f"{label} kind")
    check_registers(item, label, context["windows"])
    for entry in item["windows"]:
        keys(entry, ("name", "base", "size", "holds"), f"{label} window")
        require(TOKEN.match(entry["name"]), f"{label} window name")
    if item["kind"] == "pci-function":
        keys(item["identity"], FIXED_HEX, f"{label} identity")
        for field, pattern in FIXED_HEX.items():
            require(pattern.match(item["identity"][field]),
                    f"{label} identity {field}")
    else:
        require(item["identity"] is None, f"{label}: an identity, not a "
                "function")
    for entry in item["capabilities"]:
        keys(entry, ("id", "offset", "what"), f"{label} capability")
        require(CAPABILITY.match(entry["id"]), f"{label} capability id")
        text(entry["what"], f"{label} capability what")
        number(entry["offset"], f"{label} capability offset")
    own = set()
    for entry in item["sources"]:
        if entry.get("kind") == "wired":
            keys(entry, ("name", "kind", "source", "enters", "delivered_by"),
                 f"{label} source")
            integer(entry["source"], f"{label} source", 1, 1023)
            for field in ("enters", "delivered_by"):
                closed(entry[field], context["controllers"], f"{label} {field}")
            wanted = f"{entry['delivered_by']}:{entry['source']}"
        else:
            keys(entry, ("name", "kind", "vectors"), f"{label} source")
            require(entry["kind"] == "message", f"{label} source kind")
            integer(entry["vectors"], f"{label} vectors", 1, 2048)
            wanted = f"{item['name']}:message"
        require(entry["name"] == wanted, f"{label} source name "
                f"{entry['name']!r} is not {wanted!r}")
        require(entry["name"] not in own,
                f"{label}: source {entry['name']} listed twice")
        own.add(entry["name"])
        require(context["sources"].setdefault(entry["name"], entry) == entry,
                f"source {entry['name']} stands for two different sources")
    require(isinstance(item["identities"], dict), f"{label} identities")
    for element, identity in item["identities"].items():
        closed(element, context["elements"], f"{label} identities")
        require(isinstance(identity, str) and IDENTITY.match(identity),
                f"{label} identity at {element}")
    extents = [entry["name"] for entry in item["registers"]]
    for entry in item["controls"]:
        keys(entry, ("name", "extent", "offset", "bits", "affects"),
             f"{label} control")
        word = entry["name"]
        require(isinstance(word, str) and word.startswith(
            item["name"] + ":") and TOKEN.match(word[len(item["name"]) + 1:]),
            f"{label} control name {word!r} is not DEVICE:WORD")
        context["controls"].append(word)
        closed(entry["extent"], extents, f"{label} control extent")
        number(entry["offset"], f"{label} control offset")
        require(isinstance(entry["bits"], list) and entry["bits"] and all(
            type(bit) is int and 0 <= bit < 64 for bit in entry["bits"]),
            f"{label} control bits")
        require(entry["affects"] and isinstance(entry["affects"], list),
                f"{label} control {entry['name']} affects no device")
        names(entry["affects"], f"{label} control affects", context["devices"])
    require(item["persistent_state"] is None or isinstance(
        item["persistent_state"], str), f"{label} persistent_state")
    keys(item["boot_source"], ("is", "why"), f"{label} boot_source")
    require(item["boot_source"]["is"] is False, f"{label}: a boot source")
    text(item["boot_source"]["why"], f"{label} boot_source why")
    holders(item["holders"], label)
    if item["master"] is not None:
        check_master(item["master"], label, context["elements"])
        require(item["master"]["passes"] == sorted(item["identities"]) and
                item["master"]["identities"] == sorted(
                    item["identities"].values()),
                f"{label} master: its passes and identities are not its own")
    else:
        require(not item["identities"], f"{label}: identities, no master")


def extents(value):
    out = []
    for item in value["memory"] + value["interrupt_files"]:
        out.append((item["base"], item["size"], item["name"], None))
    for item in value["devices"]:
        for entry in item["registers"]:
            if "base" in entry:
                out.append((entry["base"], entry["size"], item["name"],
                            "page" if item["kind"] == "pci-function" and
                            entry["name"] == "configuration" else None))
        for entry in item["windows"]:
            out.append((entry["base"], entry["size"], item["name"],
                        "window" if entry["name"] == "configuration" else
                        None))
    return [(number(base, name), number(size, name), name, role)
            for base, size, name, role in out]


def check_description(value):
    keys(value, TOP, "description")
    require(value["schema"] == SCHEMA, f"description: not {SCHEMA}")
    require(isinstance(value["machine"], str) and TOKEN.match(
        value["machine"]), "description machine")
    names(value["rows"], "description rows")
    require(value["rows"], "description: no rows")
    keys(value["inputs"], ("declaration", "table"), "description inputs")
    require(value["page"] == 4096, "description page: not 4096")
    require(value["harts"] == list(range(len(value["harts"]))),
            "description harts")
    for field in ("memory", "interrupt_files", "devices", "elements",
                  "not_established"):
        require(isinstance(value[field], list) and all(
            isinstance(item, dict) for item in value[field]),
            f"description {field}: not a list of objects")
    every = []
    for item in value["memory"]:
        keys(item, ("name", "kind", "base", "size", "holders"), "memory")
        closed(item["kind"], ("ram", "rom"), "memory kind")
        holders(item["holders"], item["name"])
        every.append(item["name"])
    for item in value["interrupt_files"]:
        keys(item, ("name", "hart", "level", "guest", "base", "size",
                    "identities", "holders"), "interrupt file")
        closed(item["level"], ("m", "s", "guest"), "interrupt file level")
        integer(item["guest"], "interrupt file guest", 0, 63)
        require(item["hart"] in value["harts"] and item["name"] == (
            f"file-h{item['hart']}-" + (f"g{item['guest']}" if item["level"]
                                         == "guest" else item["level"])) and
                (item["guest"] == 0) == (item["level"] != "guest"),
                f"interrupt file {item['name']}: its name, hart, level, and "
                "guest disagree")
        integer(item["identities"], f"{item['name']} identities", 1, 2047)
        holders(item["holders"], item["name"])
        every.append(item["name"])
    devices = [item.get("name") for item in value["devices"]]
    elements = [item.get("name") for item in value["elements"]]
    windows = [f"{item.get('name')}:{entry.get('name')}"
               for item in value["devices"] for entry in item.get("windows",
                                                                   [])]
    controllers = [item.get("name") for item in value["devices"]
                   if item.get("kind") == "interrupt-controller"]
    context = {"devices": devices, "elements": elements, "windows": windows,
               "controllers": controllers, "sources": {}, "controls": []}
    every += devices
    for item in every:
        require(isinstance(item, str) and NAME.match(item),
                f"{item!r} is not a name of the format")
    require(len(every) == len(set(every)), "a name is given twice")
    for item in value["devices"]:
        check_device(item, f"device {item['name']}", context)
    controls = context["controls"]
    twice = sorted({item for item in controls if controls.count(item) > 1} |
                   (set(controls) & set(context["sources"])))
    require(not twice, f"control names used twice, or sources' names: {twice}")
    for item in value["elements"]:
        keys(item, ELEMENT, f"element {item.get('name')}")
        require(item["device"] == item["name"] and any(
            entry["name"] == item["name"] and entry["kind"] == "element"
            for entry in value["devices"]), f"element {item['name']}: no "
            "device of kind element")
        names(item["applies"], f"element {item['name']} applies", REQUESTS)
        require(item["passes"] == sorted(
            entry["name"] for entry in value["devices"] if entry["master"] and
            item["name"] in entry["master"]["passes"]),
            f"element {item['name']}: passes are not its masters'")
        names(item["does_not_pass"], f"element {item['name']} does_not_pass",
              devices)
        integer(item["grain"], f"element {item['name']} grain", 1, 1 << 30)
        for field in ("how", "identity", "writes", "after_reset"):
            text(item[field], f"element {item['name']} {field}")
        for entry in item["absent_ways_past"]:
            keys(entry, ("id", "what"), f"element {item['name']} way past")
            require(TOKEN.match(entry["id"]), f"element {item['name']} way id")
        names(item["state"], f"element {item['name']} state", [
            entry["name"] for device in value["devices"] if device["name"] ==
            item["name"] for entry in device["registers"]])
    spans = extents(value)
    for index, (base, size, name, role) in enumerate(spans):
        require(size > 0 and base + size <= 1 << 64, f"{name}: an empty or "
                "wrapping extent")
        for other_base, other_size, other, other_role in spans[index + 1:]:
            if base < other_base + other_size and other_base < base + size:
                inside = {role, other_role} == {"page", "window"} and (
                    (role == "window" and base <= other_base and
                     other_base + other_size <= base + size) or
                    (other_role == "window" and other_base <= base and
                     base + size <= other_base + other_size))
                require(inside, "extents of {} and {} overlap".format(
                    *sorted((name, other))))
    keys(value["relations"], RELATIONS, "relations")
    found = relations(value["devices"])
    for field in ("pages", "sources", "identities", "through", "acts"):
        require(value["relations"][field] == found[field],
                f"relations {field}: not the devices' own")
    for field in ("media", "behind", "moves"):
        require(value["relations"][field] == [], f"relations {field}: not "
                "empty, which no table entry describes")
    for item in value["not_established"]:
        keys(item, ("id", "what"), "not_established")
        require(TOKEN.match(item["id"]), "not_established id")
        text(item["what"], f"not_established {item['id']}")


# --------------------------------------------------------------- commands
def label(path):
    path = pathlib.Path(path).resolve()
    try:
        return path.relative_to(MVP.parent).as_posix()
    except ValueError as error:
        raise Refused(f"{path} is not inside the repository") from error


def from_files(machine, table):
    require(pathlib.Path(machine).resolve().parent ==
            pathlib.Path(table).resolve().parent == MVP / "platform",
            "the declaration and the table must be under mvp/platform/")
    return describe(load(machine), load(table), label(machine), label(table))


def private_directory(path):
    path = pathlib.Path(path)
    require(not path.exists(), f"output {path} already exists")
    path.mkdir(mode=0o700)
    require(path.stat().st_mode & 0o077 == 0, f"output {path} is not private")
    return path


def write_new(path, data):
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW
    with os.fdopen(os.open(path, flags, 0o600), "wb") as output:
        output.write(data)


def summary(value):
    masters = [item["name"] for item in value["devices"] if item["master"]]
    return (f"machine={value['machine']} devices={len(value['devices'])} "
            f"masters={len(masters)} files={len(value['interrupt_files'])} "
            f"identity={digest(value)}")


def identity(path):
    value = load(path)
    check_description(value)
    require(pathlib.Path(path).read_bytes() == render(value),
            f"{path} is not the canonical rendering of its description")
    return value


def fresh(value, path):
    require(pathlib.Path(path).read_bytes() == render(value),
            f"{path} is not a fresh generation: make platform-description, "
            "and copy its description.json")


def argv(decl, table, row, disk):
    check_table(table)
    declaration(decl, table)
    require(row in decl["rows"], f"row {row} is not the declaration's")
    require(disk.startswith("/") and disk.isascii() and disk.isprintable() and
            "," not in disk, f"refused disk {disk!r}")
    return ["-cpu", decl["rows"][row]] + [
        item.replace(DISK, disk) for item in decl["options"]]


def self_test(machine, table_path, scratch):
    scratch = pathlib.Path(scratch)
    if scratch.exists():
        shutil.rmtree(scratch)
    scratch.mkdir(mode=0o700, parents=True)
    decl, table = load(machine), load(table_path)
    base = describe(decl, table, "d", "t")
    count = 0

    def refused(wanted, function, *args):
        nonlocal count
        try:
            function(*args)
        except Refused as error:
            require(wanted in str(error), f"self-test: {wanted!r} refused "
                    f"by another rule: {error}")
        else:
            raise Refused(f"self-test: {wanted!r} was accepted")
        count += 1

    def options(change, wanted):
        seeded = copy.deepcopy(decl)
        seeded["options"] = change(seeded["options"])
        refused(wanted, describe, seeded, table, "d", "t")

    nvme = decl["options"][-1]
    for change, wanted in [
            (lambda o: o + ["-global", "gpex-pcihost.bypass-iommu=true"],
             "refused option -global"),
            (lambda o: o[:-1] + [nvme + ",cmb_size_mb=1"],
             "refused property cmb_size_mb of nvme"),
            (lambda o: o[:-1] + [nvme + ",pmrdev=pmr0"],
             "refused property pmrdev of nvme"),
            (lambda o: o[:-1] + [nvme + ",bootindex=1"],
             "refused property bootindex of nvme"),
            (lambda o: o[:-1] + [nvme + ",bus=rp0"],
             "refused property bus of nvme"),
            (lambda o: o + ["-device", "riscv-iommu-pci,addr=04.0"],
             "refused device model riscv-iommu-pci"),
            (lambda o: o + ["-device", "virtio-blk-pci,addr=03.0"],
             "refused device model virtio-blk-pci"),
            (lambda o: o + ["-device", "pcie-root-port,addr=04.0"],
             "refused device model pcie-root-port"),
            (lambda o: o + ["-device", "host-bridge,addr=05.0"],
             "refused device model host-bridge"),
            (lambda o: [item.replace("aia=aplic-imsic", "aia=aplic")
                        for item in o], "refused machine property aia=aplic"),
            (lambda o: [item.replace("iommu-sys=on", "iommu-sys=off")
                        for item in o],
             "refused machine property iommu-sys=off"),
            (lambda o: [item.replace(",iommu-sys=on", "") for item in o],
             "machine property iommu-sys missing"),
            (lambda o: o + ["-machine", o[1]], "option -machine given twice"),
            (lambda o: [item if item != "8" else "4" for item in o],
             "refused -smp 4"),
            (lambda o: [item if item != "8G" else "4G" for item in o],
             "refused -m 4G"),
            (lambda o: o + ["-device", nvme.replace("02.0", "03.0")],
             "drive be-unit0 used twice"),
            (lambda o: o + ["-drive", o[7].replace("be-unit0", "be-unit1")],
             "drive be-unit1 is used by no device"),
            (lambda o: o + ["-drive", o[7].replace("be-unit0", "be-unit1"),
                            "-device", nvme.replace("be-unit0", "be-unit1")],
             "two functions at slot 02"),
            (lambda o: o[:-1] + [nvme.replace("02.0", "00.0")],
             "refused addr 00.0 of nvme"),
            (lambda o: [item.replace("@DISK@", "/tmp/x") for item in o],
             "refused drive if=none,id=be-unit0,format=raw,file=/tmp/x"),
            (lambda o: o[:-2], "drive be-unit0 is used by no device"),
            (lambda o: o + ["-S"], "declaration options: not pairs")]:
        options(change, wanted)
    seeded = copy.deepcopy(decl)
    seeded["rows"]["k3-like"] += ",smepmp=true"
    refused("row k3-like: not a CPU of the table's", describe, seeded, table,
            "d", "t")

    def table_seed(change, wanted):
        seeded = copy.deepcopy(table)
        change(seeded, {item["name"]: item for item in seeded["devices"]})
        refused(wanted, describe, decl, seeded, "d", "t")

    table_seed(lambda t, d: d["rtc"].pop("source"),
               "an entry without a source")
    table_seed(lambda t, d: d["rtc"]["source"].append(
        "linux:drivers/x.c:1"), "is not a citation")
    table_seed(lambda t, d: d["rtc"]["source"].append("qemu:../x.c:1"),
               "is not a citation")
    table_seed(lambda t, d: d["rtc"]["registers"][0].update(base="0x100000"),
               "extents of rtc and test overlap")
    table_seed(lambda t, d: d["rtc"].update(kind="dma-engine"),
               "device rtc kind: 'dma-engine' is not one of")
    table_seed(lambda t, d: d["test"]["holders"][0].update(when="always"),
               "device test holder when: 'always' is not one of")
    table_seed(lambda t, d: d["test"]["holders"][0].update(who="monitor"),
               "device test holder who: 'monitor' is not one of")
    table_seed(lambda t, d: t["models"]["nvme"]["master"].update(
        reset="maybe"), "master reset: 'maybe' is not one of")
    table_seed(lambda t, d: t["elements"][0].update(applies=["fetch"]),
               "element-0 applies: 'fetch' is not one of")
    table_seed(lambda t, d: d["test"]["controls"][0].update(
        affects=["nowhere"]), "control affects: 'nowhere' is not one of")
    table_seed(lambda t, d: d["element-0"]["master"].update(
        passes=["element-0"]), "reach: given where it passes an element")

    def description_seed(change, wanted):
        seeded = copy.deepcopy(base)
        change(seeded)
        refused(wanted, check_description, seeded)

    def unit_seed(change, wanted):
        description_seed(lambda d: change(next(
            item for item in d["devices"]
            if item["name"] == "function-00:02.0")), wanted)

    description_seed(lambda d: d["relations"]["sources"].append(
        {"source": "aplic-s:34", "devices": ["function-00:02.0"]}),
        "relations sources: not the devices' own")
    description_seed(lambda d: d["elements"][0]["passes"].pop(),
                     "element element-0: passes are not its masters'")
    description_seed(lambda d: d["devices"].append(copy.deepcopy(
        d["devices"][0])), "a name is given twice")
    unit_seed(lambda u: u["master"].update(identities=["0x0018"]),
              "master: its passes and identities are not its own")
    unit_seed(lambda u: u["sources"][0].update(name="aplic-s:35"),
              "source name 'aplic-s:35' is not 'aplic-s:34'")
    unit_seed(lambda u: u["sources"][1].update(name="message"),
              "source name 'message' is not 'function-00:02.0:message'")
    unit_seed(lambda u: u["controls"][0].update(name="decode"),
              "control name 'decode' is not DEVICE:WORD")
    unit_seed(lambda u: u["controls"][0].update(name="test:decode"),
              "control name 'test:decode' is not DEVICE:WORD")
    unit_seed(lambda u: u["controls"].append(copy.deepcopy(u["controls"][0])),
              "control names used twice")
    unit_seed(lambda u: u["controls"][0].update(
        name="function-00:02.0:message"), "or sources' names")
    unit_seed(lambda u: u["sources"].append(copy.deepcopy(u["sources"][0])),
              "source aplic-s:34 listed twice")
    seeded = copy.deepcopy(decl)
    seeded["options"] += ["-device", "edu,addr=06.0"]
    shared = describe(seeded, table, "d", "t")
    twin = copy.deepcopy(shared)
    next(item for item in twin["devices"] if item["name"] ==
         "function-00:06.0")["sources"][0]["enters"] = "aplic-s"
    refused("source aplic-s:34 stands for two different sources",
            check_description, twin)
    by = {item["name"]: item for item in base["devices"]}
    unit = by["function-00:02.0"]
    controls = [entry["name"] for item in base["devices"]
                for entry in item["controls"]]
    facts = [
        unit["registers"][0]["base"] == "0x30010000",
        unit["identities"] == {"element-0": "0x0010"},
        unit["sources"][0]["name"] == "aplic-s:34" and
        unit["sources"][0]["source"] == 34,
        unit["sources"][1]["name"] == "function-00:02.0:message" and
        unit["sources"][1]["vectors"] == 65,
        "function-00:02.0:function-reset" in controls and
        "function-00:02.0:controller-enable" in controls,
        unit["master"]["reset"] == "not-established",
        by["function-00:00.0"]["identities"] == {"element-0": "0x0000"},
        len(base["interrupt_files"]) == 72,
        base["elements"][0]["passes"] == ["function-00:00.0",
                                          "function-00:02.0"],
        sorted(name for name, item in by.items() if item["master"]) == [
            "aplic-m", "aplic-s", "element-0", "function-00:00.0",
            "function-00:02.0", "fw-cfg"],
        by["test"]["controls"][0]["affects"] == sorted(by),
        base["relations"]["pages"] == base["relations"]["sources"] == [],
        base["not_established"][0]["id"] == "reset-bound",
        digest(base) == digest(json.loads(render(base))),
        render(base) == render(describe(decl, table, "d", "t"))]
    seeded = copy.deepcopy(decl)
    seeded["options"] += ["-device", "edu,addr=03.0"]
    other = {item["name"]: item for item in describe(seeded, table, "d",
                                                      "t")["devices"]}
    facts.append(shared["relations"]["sources"] == [{
        "devices": ["function-00:02.0", "function-00:06.0"],
        "source": "aplic-s:34"}])
    facts.append(other["function-00:03.0"]["sources"][0]["name"] ==
                 "aplic-s:35" and other["function-00:03.0"]["identities"] ==
                 {"element-0": "0x0018"} and other["function-00:03.0"][
                     "master"]["reset"] == "unbounded")
    require(all(facts), f"self-test: golden facts {facts}")
    count += len(facts)
    out = scratch / "out"
    write_new(scratch / "description.json", render(base))
    require(identity(scratch / "description.json") == base, "self-test: "
            "identity of a rendering")
    fresh(base, scratch / "description.json")
    write_new(scratch / "stale.json", render(base).replace(b"0x10", b"0x18"))
    refused("is not a fresh generation", fresh, base, scratch / "stale.json")
    write_new(scratch / "compact.json", json.dumps(base).encode())
    refused("is not the canonical rendering", identity,
            scratch / "compact.json")
    write_new(scratch / "twice.json", b'{"schema": 1, "schema": 2}')
    refused("duplicate key 'schema'", load, scratch / "twice.json")
    private_directory(out)
    refused("already exists", private_directory, out)
    refused("refused disk", argv, decl, table, "k3-like", "/a,b")
    require(argv(decl, table, "k3-like", "/d.img")[-1] ==
            decl["options"][-1] and "file=/d.img" in argv(
                decl, table, "k3-like", "/d.img")[9], "self-test: argv")
    count += 4
    shutil.rmtree(scratch)
    print(f"BE_MVP_PLATFORM_GEN_SELF_TEST: PASS cases={count}")


def main(arguments):
    parser = argparse.ArgumentParser()
    parser.add_argument("command", nargs="?",
                        choices=("generate", "fresh", "identity", "argv"))
    parser.add_argument("file", nargs="?")
    parser.add_argument("--machine")
    parser.add_argument("--table")
    parser.add_argument("--out")
    parser.add_argument("--description")
    parser.add_argument("--row")
    parser.add_argument("--disk")
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--scratch")
    args = parser.parse_args(arguments)
    try:
        if args.self_test:
            require(args.machine and args.table and args.scratch,
                    "--self-test needs --machine, --table, and --scratch")
            self_test(args.machine, args.table, args.scratch)
        elif args.command == "identity":
            require(args.file, "identity needs a FILE")
            print(digest(identity(args.file)))
        elif args.command == "argv":
            require(args.machine and args.table and args.row and args.disk,
                    "argv needs --machine, --table, --row, and --disk")
            print("\n".join(argv(load(args.machine), load(args.table),
                                 args.row, args.disk)))
        elif args.command == "generate":
            require(args.machine and args.table and args.out,
                    "generate needs --machine, --table, and --out")
            value = from_files(args.machine, args.table)
            out = private_directory(args.out)
            write_new(out / "description.json", render(value))
            write_new(out / "identity.txt", (digest(value) + "\n").encode())
            print(f"BE_MVP_PLATFORM_GEN: PASS {summary(value)}")
        elif args.command == "fresh":
            require(args.machine and args.table and args.description,
                    "fresh needs --machine, --table, and --description")
            value = from_files(args.machine, args.table)
            fresh(value, args.description)
            print(f"BE_MVP_PLATFORM_DESCRIPTION: PASS {summary(value)}")
        else:
            parser.error("a command or --self-test is needed")
        return 0
    except (Refused, OSError, KeyError, TypeError) as error:
        print(f"BE_MVP_PLATFORM_GEN: FAIL {error}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
