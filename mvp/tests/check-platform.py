#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jmorris@namei.org>
"""Check a platform description (be-mvp-platform-description-v1) against
the running machine.

Purpose: the independent check of planning/mvp-m15-design.md, 4.13: the
         platform description's devices, masters, element, interrupt files,
         sources, identities, controls, and relations against the machine's
         own reads, a source that its generator did not use.
Trust:   this tool reads neither tools/gen-platform.py nor the table of QEMU's
         virt machine. read starts the declared machine paused at reset (-S,
         no firmware, nothing run) and reads it by QMP: its device tree,
         info qtree, info mtree -f, query-pci, and each PCI function's
         configuration page (xp). check derives the machine from those reads
         by rules of its own, refuses each way past the enforcing element
         (F-7), and compares every field that the reads can show, name by
         name; its record lists the fields that they cannot show.
Scope:   QEMU's virt machine at the pinned tag, with the types, regions, and
         models that it has; anything else in the reads is refused.

  check-platform.py read --machine DECL --row ROW --qemu QEMU --out DIR
                         [--seed NAME]
  check-platform.py check --description FILE --reads DIR [--reads DIR]
  check-platform.py --mutation-test --description FILE --reads DIR
                    --reads DIR --scratch DIR
  check-platform.py --machine-test --machine DECL --qemu QEMU
                    --description FILE --scratch DIR [--seed NAME]
"""

import argparse
import copy
import hashlib
import importlib.util
import json
import os
import pathlib
import re
import shutil
import socket
import struct
import subprocess
import sys

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
SCHEMA = "be-mvp-platform-description-v1"
READS = "be-mvp-platform-reads-v1"
VERSION = {"qemu": {"major": 10, "minor": 2, "micro": 2},
           "package": "qemu-10.2.2-1.fc44"}
PAGE = 0x1000
TAIL = ["-S", "-bios", "none", "-display", "none", "-serial", "none",
        "-monitor", "none", "-no-reboot"]
SEED_DRIVE = ["-drive", "if=none,id=be-seed,format=raw,file=@SEED@"]
SEED_NVME = "nvme,serial=be-seed,drive=be-seed"
# The machine test's seeds, each a way past the element (F-7), and the
# finding that refuses it.
SEEDS = {
    "virtio": (SEED_DRIVE + ["-device",
                             "virtio-blk-pci,drive=be-seed,addr=03.0"],
               "own-space"),
    "bypass": (["-global", "gpex-pcihost.bypass-iommu=true"],
               "bypassing-host"),
    "class-0806": (["-device", "riscv-iommu-pci,addr=04.0"],
                   "element-class"),
    "cmb": (SEED_DRIVE + ["-device", SEED_NVME + ",addr=03.0,cmb_size_mb=1"],
            "controller-memory"),
    "pmr": (SEED_DRIVE + ["-object", "memory-backend-ram,id=be-pmr,size=1M",
                          "-device", SEED_NVME + ",addr=03.0,pmrdev=be-pmr"],
            "controller-memory"),
    "bridge": (SEED_DRIVE + [
        "-device", "pcie-root-port,id=be-port,addr=04.0,chassis=1",
        "-device", SEED_NVME + ",bus=be-port"], "bridge"),
}
WAYS = ("controller-memory", "bypassing-host", "element-class", "own-space",
        "bridge")
# The function models that the element confines, and each one's BARs.
MODELS = {"nvme": (0,), "edu": (0,), "gpex-root": ()}
SYSTEM = {"riscv-iommu-device", "cfi.pflash01", "goldfish_rtc", "serial-mm",
          "platform-bus-device", "gpex-pcihost", "virtio-mmio",
          "riscv.sifive.test", "fw_cfg_mem", "riscv.aplic", "riscv.imsic",
          "riscv.aclint.mtimer", "riscv.aclint.swi", "riscv.hart_array"}
# A region of the system view: its device (None: by another read), the
# device's kind, and the register that it is part of.
REGIONS = {
    "riscv.sifive.test": ("test", "reset-device", "registers"),
    "goldfish_rtc": ("rtc", "rtc", "registers"),
    "riscv.aclint.swi": ("clint", "timer-and-ipi", "software"),
    "riscv.aclint.mtimer": ("clint", "timer-and-ipi", "timer"),
    "riscv-iommu-regs": ("element-0", "element", "registers"),
    "msix-table": ("element-0", "element", "registers"),
    "msix-pba": ("element-0", "element", "registers"),
    "serial": ("uart-0", "uart", "registers"),
    "fwcfg.data": ("fw-cfg", "firmware-configuration", "data"),
    "fwcfg.ctl": ("fw-cfg", "firmware-configuration", "control"),
    "fwcfg.dma": ("fw-cfg", "firmware-configuration", "transfer"),
    "virt.flash0": ("flash-0", "flash", "array"),
    "virt.flash1": ("flash-1", "flash", "array"),
    "riscv.aplic": (None, "interrupt-controller", "registers"),
    "virtio-mmio": (None, "virtio-transport", "registers"),
}
OTHER_REGIONS = {"riscv.imsic", "riscv_virt_board.mrom", "riscv_virt_board.ram",
                 "gpex_ioport_window", "pcie-mmcfg-mmio", "gpex_mmio_window"}
UNCHECKED = ("requests", "picks_identity", "translated", "fetch_marked",
             "coherent", "owner_can_change_coherence", "reach", "after_reset",
             "reset", "applies", "state_of_i32", "persistent_state",
             "not_established", "holders (beyond the rule)", "texts")
DEVICE_NAME = re.compile(
    r"(?:function-[0-9a-f]{2}:[0-9a-f]{2}\.[0-7]|virtio-mmio-[0-9]|"
    r"flash-[01]|test|rtc|clint|pci-host|element-0|platform-bus|aplic-[ms]|"
    r"uart-0|fw-cfg)\Z")
CONTROL_NAME = re.compile(r"(.+):([a-z][a-z-]*)\Z")
WIRED_NAME = re.compile(r"aplic-s:([0-9]+)\Z")


class Refused(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise Refused(message)


def load_module(name, file):
    spec = importlib.util.spec_from_file_location(name, HERE / file)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


FDT = load_module("mvp_check_partition", "check-partition.py")


def strict_json(data, label):
    require(data.isascii(), f"{label}: not ASCII")

    def pairs(items):
        out = {}
        for key, value in items:
            require(key not in out, f"{label}: duplicate key {key!r}")
            out[key] = value
        return out

    def constant(name):
        raise Refused(f"{label}: {name} is not JSON")

    try:
        return json.loads(data, object_pairs_hook=pairs,
                          parse_constant=constant)
    except json.JSONDecodeError as error:
        raise Refused(f"{label}: {error}") from error


def sha(data):
    return hashlib.sha256(data).hexdigest()


def digest(value):
    return sha(json.dumps(value, sort_keys=True,
                          separators=(",", ":")).encode())


def hx(number):
    return f"0x{number:x}"


def write_new(path, data):
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW
    with os.fdopen(os.open(path, flags, 0o600), "wb") as output:
        output.write(data)


# ------------------------------------------------------------- the reads
def declaration(path, row):
    decl = strict_json(pathlib.Path(path).read_bytes(), str(path))
    require(isinstance(decl, dict) and set(decl) == {
        "schema", "name", "purpose", "options", "rows"} and
        decl["schema"] == "be-mvp-machine-v1", f"{path}: no declaration")
    require(isinstance(decl["rows"], dict) and row in decl["rows"],
            f"{path}: no row {row}")
    options = decl["options"]
    require(isinstance(options, list) and all(
        isinstance(item, str) and item.isascii() and item.isprintable()
        for item in options + [decl["rows"][row], decl["name"]]),
        f"{path}: its options are not printable text")
    return decl["name"], ["-cpu", decl["rows"][row]] + options


def bdfs(pci):
    return [f"{item['bus']:02x}:{item['slot']:02x}.{item['function']}"
            for item in pci[0]["devices"]]


def config_base(bdf):
    bus, slot, function = int(bdf[:2], 16), int(bdf[3:5], 16), int(bdf[6])
    return bus << 20 | slot << 15 | function << 12


def read(machine, row, qemu, out, seed=None):
    name, options = declaration(machine, row)
    require(seed is None or seed in SEEDS, f"no seed {seed}")
    out = pathlib.Path(out)
    require(out.is_absolute() and "," not in str(out) and
            not out.exists(), f"{out}: not a new absolute path")
    out.mkdir(mode=0o700)
    disks = {"@DISK@": out / "disk.img", "@SEED@": out / "seed.img"}
    for disk in disks.values():
        with open(disk, "xb") as handle:
            handle.truncate(1 << 20)
    argv = [qemu] + options + (SEEDS[seed][0] if seed else []) + TAIL
    for key, disk in disks.items():
        argv = [item.replace(key, str(disk)) for item in argv]
    parent, child = socket.socketpair()
    argv += ["-chardev", f"socket,id=be-read,fd={child.fileno()}",
             "-mon", "chardev=be-read,mode=control"]
    oracle = load_module("mvp_qemu_oracle", "qemu_oracle.py")
    with open(out / "qemu.txt", "xb") as log:
        process = subprocess.Popen(argv, pass_fds=(child.fileno(),),
                                   stdin=subprocess.DEVNULL, stdout=log,
                                   stderr=subprocess.STDOUT)
    child.close()
    texts = {}
    try:
        qmp = oracle.QMPClient(parent)
        try:
            version = qmp.command("query-version")
            require(version == VERSION, f"QEMU {version} is not the pinned")
            qmp.command("dumpdtb", {"filename": str(out / "machine.dtb")})

            def hmp(line):
                return qmp.command("human-monitor-command",
                                   {"command-line": line})
            texts["qtree.txt"] = hmp("info qtree")
            texts["mtree.txt"] = hmp("info mtree -f")
            pci = qmp.command("query-pci")
            texts["pci.json"] = json.dumps(pci, indent=1, sort_keys=True)
            for bdf in bdfs(pci):
                texts[f"config-{bdf}.txt"] = hmp(
                    f"xp /65wx {hx(0x30000000 + config_base(bdf))}")
        finally:
            qmp.quit()
            try:
                process.wait(timeout=10)
            finally:
                process.kill()
                qmp.close()
    except oracle.OracleError as error:
        process.kill()
        raise Refused(f"QMP: {error}") from error
    require(process.returncode == 0, f"QEMU exited {process.returncode}")
    for file, text in texts.items():
        write_new(out / file, text.encode())
    files = {file: sha((out / file).read_bytes())
             for file in ["machine.dtb", "qemu.txt"] + list(texts)}
    write_new(out / "reads.json", (json.dumps(
        {"schema": READS, "machine": name, "row": row, "seed": seed,
         "files": files}, indent=1, sort_keys=True) + "\n").encode())
    require(sorted(os.listdir(out)) == sorted(
        list(files) + ["reads.json", "disk.img", "seed.img"]),
        f"{out}: holds other files")
    return out


def load_reads(path):
    path = pathlib.Path(path)
    meta = strict_json((path / "reads.json").read_bytes(), "reads.json")
    require(isinstance(meta, dict) and set(meta) == {
        "schema", "machine", "row", "seed", "files"} and
        meta["schema"] == READS, f"{path}: reads.json is not of its form")
    contents = {}
    for file, value in sorted(meta["files"].items()):
        require(re.fullmatch(r"[a-z0-9.:-]+", file) is not None,
                f"reads.json names {file!r}")
        data = (path / file).read_bytes()
        require(sha(data) == value, f"{path}/{file}: not the file read")
        contents[file] = data
    return meta, contents


# ------------------------------------------------------------ the parsers
QTREE = (
    ("bus", re.compile(r"bus: (\S+)\Z")),
    ("type", re.compile(r"type (\S+)\Z")),
    ("dev", re.compile(r'dev: (\S+), id "([^"]*)"\Z')),
    ("gpio", re.compile(r'gpio-(in|out) "([^"]*)" ([0-9]+)\Z')),
    ("mmio", re.compile(r"mmio ([0-9a-f]{16})/([0-9a-f]{16})\Z")),
    ("pci", re.compile(r"class [^,]+, addr ([0-9a-f]{2}):([0-9a-f]{2})\.([0-7]),"
                       r" pci id [0-9a-f]{4}:[0-9a-f]{4} "
                       r"\(sub [0-9a-f]{4}:[0-9a-f]{4}\)\Z")),
    ("bar", re.compile(r"bar ([0-9]): (?:mem|i/o) at 0x[0-9a-f]+ "
                       r"\[0x[0-9a-f]+\]\Z")),
    ("prop", re.compile(r"([A-Za-z0-9_.-]+) = (.*)\Z")),
)
VALUE = re.compile(r'"([^"]*)"|(true|false)|(-?[0-9]+) \(.+\)|(<null>)|'
                   r"([0-9a-f]{2}\.[0-7])\Z")


def qtree(text):
    """info qtree: each device with its type, properties, mmio, gpio, PCI
    address, and buses, in a strict parse of every line."""
    devices, stack = [], []
    for number, line in enumerate(text.rstrip("\n").split("\n"), 1):
        body = line.lstrip(" ")
        indent = len(line) - len(body)
        for kind, pattern in QTREE:
            match = pattern.match(body)
            if match:
                break
        require(match and indent % 2 == 0,
                f"qtree.txt:{number}: {body!r} is no line that it knows")
        while stack and stack[-1][0] >= indent:
            stack.pop()
        parent = stack[-1][1] if stack else None
        require(parent is None and indent == 0 and kind == "bus" or
                parent is not None and stack[-1][0] == indent - 2 and
                ("props" in parent) == (kind not in ("dev", "type")),
                f"qtree.txt:{number}: {body!r} out of place")
        if kind == "bus":
            node = {"name": match[1], "devices": []}
            if parent:
                parent["buses"].append(node)
            stack.append((indent, node))
        elif kind == "dev":
            node = {"type": match[1], "bus": parent, "props": {},
                    "mmio": [], "gpio": {}, "buses": [], "addr": None}
            parent["devices"].append(node)
            devices.append(node)
            stack.append((indent, node))
        elif kind == "type":
            parent["type"] = match[1]
        else:
            if kind == "gpio":
                parent["gpio"][match[1]] = int(match[3])
            elif kind == "mmio":
                parent["mmio"].append((int(match[1], 16), int(match[2], 16)))
            elif kind == "pci":
                parent["addr"] = f"{match[1]}:{match[2]}.{match[3]}"
            elif kind == "prop":
                value = VALUE.fullmatch(match[2])
                require(value, f"qtree.txt:{number}: a value {match[2]!r}")
                parent["props"][match[1]] = (
                    value[1] if value[1] is not None else
                    value[2] == "true" if value[2] else
                    int(value[3]) if value[3] else None if value[4]
                    else value[5])
    return devices


FLAT = re.compile(r"FlatView #[0-9]+\Z")
SPACE = re.compile(r' AS "([^"]+)", root: (.+)\Z')
ROOT = re.compile(r" Root memory region: (.+)\Z")
REGION = re.compile(r"  ([0-9a-f]{16})-([0-9a-f]{16}) \(prio -?[0-9]+, "
                    r"([a-z/]+)\): (\S+)(?: @([0-9a-f]{16}))?\Z")


def mtree(text):
    """info mtree -f: each address space by name, with its root and its
    regions (start, end, kind, name); the views' order is not used."""
    spaces = {}
    for block in text.strip("\n").split("\n\n"):
        lines = block.split("\n")
        at = 1
        while at < len(lines) and SPACE.match(lines[at]):
            at += 1
        require(FLAT.match(lines[0]) and at > 1 and at < len(lines) and
                ROOT.match(lines[at]), f"mtree.txt: a view {lines[0]!r}")
        regions = []
        for line in lines[at + 1:]:
            match = REGION.match(line)
            require(match or line == "  No rendered FlatView" and
                    len(lines) == at + 2, f"mtree.txt: {line!r}")
            if match:
                regions.append((int(match[1], 16), int(match[2], 16) + 1,
                                match[3], match[4]))
        for line in lines[1:at]:
            name, root = SPACE.match(line).groups()
            require(spaces.setdefault(name, (root, regions)) == (
                root, regions), f"mtree.txt: {name} twice, unlike")
    return spaces


PCI_DEVICE = {"bus", "slot", "function", "class_info", "id", "regions",
              "qdev_id", "irq_pin"}
PCI_REGION = {"bar", "type", "address", "size"}


def pci(data):
    """query-pci: each function by bus, slot, and function, with its class,
    pin, and BARs; a bridge and the functions behind it marked."""
    value = strict_json(data, "pci.json")
    require(isinstance(value, list) and len(value) == 1 and
            set(value[0]) == {"bus", "devices"}, "pci.json: one root bus")
    functions = {}

    def walk(devices, behind):
        for item in devices:
            require(isinstance(item, dict) and PCI_DEVICE <= set(item) <= (
                PCI_DEVICE | {"irq", "pci_bridge"}) and
                set(item["class_info"]) <= {"class", "desc"} and
                {"device", "vendor"} <= set(item["id"]) <= {
                    "device", "vendor", "subsystem", "subsystem-vendor"},
                f"pci.json: a function of keys {sorted(item)}")
            bars = {}
            for region in item["regions"]:
                require(set(region) in (PCI_REGION, PCI_REGION | {
                    "prefetch", "mem_type_64"}), "pci.json: a region")
                bars[region["bar"]] = ("io" if region["type"] == "io" else (
                    "memory-64" if region["mem_type_64"] else "memory-32") +
                    ("-prefetchable" if region["prefetch"] else ""),
                    region["size"])
            bdf = f"{item['bus']:02x}:{item['slot']:02x}.{item['function']}"
            functions[bdf] = {"pin": item["irq_pin"], "bars": bars,
                              "behind": behind,
                              "bridge": "pci_bridge" in item}
            if "pci_bridge" in item:
                require(set(item["pci_bridge"]) <= {"bus", "devices"},
                        "pci.json: a bridge")
                walk(item["pci_bridge"].get("devices", []), bdf)

    walk(value[0]["devices"], None)
    return functions


XP = re.compile(r"([0-9a-f]{16}): (0x[0-9a-f]{8}(?: 0x[0-9a-f]{8}){0,3})\Z")


def xp(text, base, label):
    words = []
    for line in text.rstrip("\n").split("\n"):
        match = XP.match(line)
        require(match and int(match[1], 16) == base + 4 * len(words),
                f"{label}: {line!r}")
        words += [int(word, 16) for word in match[2].split()]
    require(len(words) == 65, f"{label}: {len(words)} words, not 65")
    return struct.pack("<65I", *words)


# ---------------------------------------------------------- the derivation
def text(reads, name):
    """A monitor's text, its lines ended as QEMU's monitor ends them."""
    return reads[name].decode("ascii").replace("\r\n", "\n")


def cells(tree, path, name, default=None):
    value = tree.nodes[path].get(name)
    return default if value is None else FDT.fdt_cells(value)


def compatible(tree, path, name):
    value = tree.nodes[path].get("compatible")
    return value is not None and name in FDT.fdt_strings(value)


def merge(ranges, label):
    ranges = sorted(ranges)
    for (_, end), (start, _) in zip(ranges, ranges[1:]):
        require(end == start, f"{label}: not one extent")
    return ranges[0][0], ranges[-1][1] - ranges[0][0]


def by_type(devices, kind):
    return [item for item in devices if item["type"] == kind]


def capabilities(config, label):
    found, seen = [], set()
    at = config[0x34] & ~3 if config[6] & 0x10 else 0
    while at:
        require(0x40 <= at <= 0xfc and at not in seen,
                f"{label}: its capability list")
        seen.add(at)
        found.append((config[at], at))
        at = config[at + 1] & ~3
    return sorted(found, key=lambda item: item[1])


def derive(reads, found):
    """The machine, by this tool's own rules, from one row's reads, in the
    projection's shape; each way past the element and each read that no
    rule names is a finding."""
    tree = FDT.fdt_parse(reads["machine.dtb"])
    devs = qtree(text(reads, "qtree.txt"))
    spaces = mtree(text(reads, "mtree.txt"))
    funcs = pci(reads["pci.json"])
    view = spaces.get("memory", (None, []))[1]
    phandles = {cells(tree, path, "phandle")[0]: path for path in tree.order
                if "phandle" in tree.nodes[path]}
    cpus = {}
    for path in tree.order:
        if re.fullmatch(r"/cpus/cpu@[0-9a-f]+", path):
            cpus[cells(tree, path + "/interrupt-controller", "phandle")[0]] \
                = cells(tree, path, "reg")[0]
    memory = [FDT.fdt_reg(tree, path) for path in tree.order
              if tree.nodes[path].get("device_type") == b"memory\0"]
    require(len(memory) == 1 and len(memory[0]) == 1, "one memory node")
    regions = {}
    for start, end, kind, name in view:
        regions.setdefault(name, []).append((start, end, kind))
    (base, size), = memory[0]
    rom = regions.get("riscv_virt_board.mrom", [(0, 0, "")])
    if regions.get("riscv_virt_board.ram") != [(base, base + size, "ram")]:
        found.append("memory: the tree's memory is not the system view's")
    facts = {"harts": sorted(cpus.values()), "page": PAGE,
             "memory": {"ram": ["ram", hx(base), hx(size)],
                        "boot-rom": ["rom", hx(rom[0][0]),
                                     hx(rom[0][1] - rom[0][0])]},
             "files": {}, "devices": {}, "elements": {}, "behind": []}
    # The interrupt files: the tree's riscv,imsics nodes, each file a page,
    # and info qtree's riscv.imsic devices must agree.
    blocks = set()
    for path in tree.order:
        if not compatible(tree, path, "riscv,imsics"):
            continue
        (base, size), = FDT.fdt_reg(tree, path)
        pairs = cells(tree, path, "interrupts-extended")
        pages = 1 << cells(tree, path, "riscv,guest-index-bits", [0])[0]
        for index in range(len(pairs) // 2):
            hart, line = cpus[pairs[2 * index]], pairs[2 * index + 1]
            require(line in (9, 11), f"{path}: interrupt {line}")
            level = "m" if line == 11 else "s"
            at = base + index * size * 2 // len(pairs)
            blocks.add((hart, level, at, pages))
            for guest in range(pages):
                facts["files"][f"file-h{hart}-" + (
                    f"g{guest}" if guest else level)] = [
                    hart, "guest" if guest else level, guest,
                    hx(at + guest * PAGE), hx(PAGE),
                    cells(tree, path, "riscv,num-ids")[0]]
    seen = {(item["props"]["hartid"], "m" if item["props"]["mmode"] else "s",
             item["mmio"][0][0], item["props"]["num-pages"])
            for item in by_type(devs, "riscv.imsic")}
    files = {(start, end) for start, end, _ in regions.get("riscv.imsic", [])}
    if seen != blocks or files != {(at, at + pages * PAGE)
                                   for _, _, at, pages in blocks}:
        found.append("interrupt files: the tree, info qtree, and the "
                     "system view do not agree")
    # The devices of the system view, each region by a rule.
    for item in devs:
        bus = item["bus"]
        if bus["type"] not in ("PCI", "PCIE") and (
                bus["name"] != "main-system-bus" or item["type"] not in SYSTEM):
            found.append(f"devices: {item['type']} on {bus['name']}: no "
                         f"rule names it")
    aplics = {item["mmio"][0][0]: "aplic-m" if item["props"]["mmode"]
              else "aplic-s" for item in by_type(devs, "riscv.aplic")}
    element = [extent for item in by_type(devs, "riscv-iommu-device")
               for extent in item["mmio"]]
    virtio = sorted(start for start, _, _, name in view
                    if name == "virtio-mmio")
    kinds, registers, windows = {}, {}, {}
    for start, end, kind, name in view:
        device, dkind, register = REGIONS.get(name, (None, None, None))
        if name == "riscv.aplic":
            device = aplics.get(start)
        elif name == "virtio-mmio":
            device = f"virtio-mmio-{virtio.index(start)}"
        elif name.startswith("msix-") and not any(
                base <= start and end <= base + size
                for base, size in element):
            device = None
        if name == "gpex_ioport_window":
            windows["io"] = (start, end - start)
        elif name == "pcie-mmcfg-mmio":
            windows["configuration"] = (start, end - start)
        elif name == "gpex_mmio_window":
            windows["window-low" if end <= 1 << 32 else "window-high"] = (
                start, end - start)
        elif device:
            kinds[device] = dkind
            registers.setdefault(device, {}).setdefault(
                register, []).append((start, end))
        elif name not in OTHER_REGIONS:
            found.append(f"regions: {name} at {hx(start)}: no rule names it")
    devices = facts["devices"]

    def add(name, kind, regs=None, wins=None):
        devices[name] = {"kind": kind, "registers": regs or {},
                         "windows": wins or {}, "identity": None,
                         "capabilities": [], "sources": {}, "identities": {},
                         "controls": {}, "master": None}
        return devices[name]

    for name, regs in registers.items():
        add(name, kinds[name], {register: [hx(at) for at in merge(
            ranges, f"{name}.{register}")] for register, ranges in
            regs.items()})
    if by_type(devs, "gpex-pcihost"):
        add("pci-host", "pci-host", wins={name: [hx(at) for at in extent]
                                          for name, extent in windows.items()})
    for item in by_type(devs, "platform-bus-device"):
        node = [path for path in tree.order
                if compatible(tree, path, "qemu,platform")]
        row = cells(tree, node[0], "ranges") if node else [0] * 4
        if item["buses"] or row[3] != item["props"]["mmio_size"]:
            found.append("platform-bus: it holds a device, or its window "
                         "is not the tree's")
        add("platform-bus", "window",
            wins={"platform": [hx(row[1] << 32 | row[2]), hx(row[3])]})
    owner = {int(extent[0], 16): name for name, item in devices.items()
             for extent in list(item["registers"].values()) +
             list(item["windows"].values())}

    def node_device(path):
        reg = FDT.fdt_reg(tree, path) if "reg" in tree.nodes[path] else []
        return owner.get(reg[0][0]) if reg else None

    facts["own_nodes"] = {owner.get(base) for path in tree.order
                          if "reg" in tree.nodes[path]
                          for base, _ in FDT.fdt_reg(tree, path)} - {None}
    roots = [aplics[item["mmio"][0][0]] for item in by_type(
        devs, "riscv.aplic") if "in" in item["gpio"]]
    require(len(roots) == 1, "info qtree: one APLIC takes the wired lines")

    def wired(device, parent, line, kind="wired"):
        name = f"{node_device(parent)}:{line}"
        devices[device]["sources"][name] = [kind, line, roots[0],
                                            node_device(parent), None]

    for path in tree.order:
        props = tree.nodes[path]
        if "interrupts" in props and node_device(path):
            parent = phandles[cells(tree, path, "interrupt-parent")[0]]
            width = cells(tree, parent, "#interrupt-cells")[0]
            for line in cells(tree, path, "interrupts")[::width]:
                wired(node_device(path), parent, line)
    if "element-0" in devices:
        table = [end - start for start, end, _ in regions.get("msix-table",
                                                               [])]
        devices["element-0"]["sources"]["element-0:message"] = [
            "message", None, None, None, sum(table) // 16]
        if not any(compatible(tree, path, "riscv,iommu")
                   for path in tree.order):
            found.append("element: info qtree has one, the tree none")
    functions(tree, devs, spaces, funcs, reads, facts, found, wired,
              phandles, add)
    masters(devs, aplics, facts, found)
    return facts


def functions(tree, devs, spaces, funcs, reads, facts, found, wired,
              phandles, add):
    """Each PCI function: its configuration page, identity, BARs,
    capabilities, controls, sources, and its address space at the element;
    each way past the element is a finding (F-7)."""
    hosts = [path for path in tree.order
             if compatible(tree, path, "pci-host-ecam-generic")]
    routes, mask = {}, [0] * 4
    if hosts:
        mask, row = (cells(tree, hosts[0], key) for key in (
            "interrupt-map-mask", "interrupt-map"))
        at = 0
        while at < len(row):
            parent = phandles[row[at + 4]]
            skip = cells(tree, parent, "#address-cells", [0])[0]
            routes[(row[at] & mask[0], row[at + 3] & mask[3])] = (
                parent, row[at + 5 + skip])
            at += 5 + skip + cells(tree, parent, "#interrupt-cells")[0]
    for item in by_type(devs, "gpex-pcihost"):
        if item["props"].get("bypass-iommu") is not False:
            found.append("bypassing-host: the host bridge's bypass-iommu "
                         "is on")
    models = {item["addr"]: item for item in devs if item["addr"]}
    ecam = int(facts["devices"]["pci-host"]["windows"]["configuration"][0],
               16)
    for bdf, function in sorted(funcs.items()):
        name = f"function-{bdf}"
        model = models.get(bdf, {"type": None, "props": {}})
        if function["bridge"] or function["behind"]:
            found.append(f"bridge: {name} is a bridge or behind one")
            if function["behind"]:
                facts["behind"].append([f"function-{function['behind']}",
                                        name])
            continue
        base = ecam + config_base(bdf)
        config = xp(text(reads, f"config-{bdf}.txt"), base,
                    f"config-{bdf}.txt")
        vendor, device = struct.unpack_from("<HH", config)
        klass = int.from_bytes(config[9:12], "little")
        if klass >> 8 == 0x0806:
            found.append(f"element-class: {name} is of class "
                         f"0x{klass:06x}")
        if model["type"] not in MODELS:
            found.append(f"own-space: {name}'s model {model['type']} is "
                         f"none that the element confines")
            continue
        if set(function["bars"]) - set(MODELS[model["type"]]) or \
                model["props"].get("cmb_size_mb", 0):
            found.append(f"controller-memory: {name} has a BAR beyond "
                         f"its model's")
        if config[0x0e] & 0x7f or struct.unpack_from(
                "<I", config, 0x100)[0] not in (0, 0xffffffff):
            found.append(f"extended: {name} has another header or an "
                         f"extended capability")
        caps = capabilities(config, name)
        entry = add(name, "pci-function", {"configuration": [
            hx(base), hx(PAGE)]})
        entry["identity"] = {"vendor": f"0x{vendor:04x}",
                             "device": f"0x{device:04x}",
                             "class": f"0x{klass:06x}"}
        entry["capabilities"] = [[f"0x{cap:02x}", hx(at)]
                                 for cap, at in caps]

        def control(word, offset, bits, extent="configuration"):
            entry["controls"][f"{name}:{word}"] = [extent, hx(offset), bits,
                                                   [name]]
        control("decode", 4, [0, 1])
        control("bus-master", 4, [2])
        control("wired-disable", 4, [10])
        table = None
        for cap, at in caps:
            word = struct.unpack_from("<H", config, at + 2)[0]
            if cap == 0x11:
                control("message-enable", at + 2, [15])
                control("function-mask", at + 2, [14])
                table = (word & 0x7ff) + 1, struct.unpack_from(
                    "<II", config, at + 4)
            elif cap == 0x05:
                control("message-enable", at + 2, [0])
                vectors = 1 << (word >> 1 & 7)
            elif cap == 0x01:
                control("power-state", at + 4, [0, 1])
            elif cap == 0x10 and struct.unpack_from(
                    "<I", config, at + 4)[0] & 1 << 28:
                control("function-reset", at + 8, [15])
        if klass == 0x010802:
            control("controller-enable", 0x14, [0], "bar0")
        if table:
            vectors = table[0]
        if table or 0x05 in dict(caps):
            entry["sources"][f"{name}:message"] = ["message", None, None,
                                                   None, vectors]
        for bar, (kind, size) in sorted(function["bars"].items()):
            layout = [["registers", "0x0", hx(size)]]
            if table and table[1][0] & 7 == bar == table[1][1] & 7:
                count, (where, pending) = table
                layout = [["controller", "0x0", hx(where & ~7)],
                          ["message-table", hx(where & ~7), hx(count * 16)],
                          ["pending-bits", hx(pending & ~7),
                           hx((count + 63) // 64 * 8)]]
            entry["registers"][f"bar{bar}"] = [
                hx(size), kind, "configuration", hx(0x10 + 4 * bar),
                ["pci-host:io"] if kind == "io" else
                ["pci-host:window-low"] if kind.startswith("memory-32") else
                ["pci-host:window-high", "pci-host:window-low"], layout]
        if function["pin"]:
            key = (int(bdf[:2], 16) << 16 | int(bdf[3:5], 16) << 11 |
                   int(bdf[6]) << 8, function["pin"])
            parent, line = routes.get((key[0] & mask[0], key[1] & mask[3]),
                                      (None, None))
            require(parent, f"{name}: its pin has no route in the tree")
            wired(name, parent, line)
        space = "riscv-iommu-%04x:%s-iova" % (int(bdf[:2], 16), bdf[3:])
        if spaces.get(space, (None,))[0] != "riscv_iommu":
            found.append(f"bypassing-host: {name} has no address space at "
                         f"the element")
        else:
            identity = int(bdf[:2], 16) << 8 | int(bdf[3:5], 16) << 3 | \
                int(bdf[6])
            entry["identities"] = {"element-0": f"0x{identity:04x}"}


def masters(devs, aplics, facts, found):
    """The masters, by this tool's rules: every function, the firmware
    configuration device with its DMA, each APLIC that sends messages, the
    element, and a virtio transport with a device behind it; then the
    element's passes and the relations."""
    devices = facts["devices"]
    for item in devs:
        name = {"fw_cfg_mem": "fw-cfg", "riscv-iommu-device": "element-0",
                "riscv.aplic": aplics.get((item["mmio"] or [(0, 0)])[0][0])
                }.get(item["type"])
        on = {"fw_cfg_mem": item["props"].get("dma_enabled"),
              "riscv.aplic": item["props"].get("msimode"),
              "riscv-iommu-device": True}.get(item["type"])
        if name in devices and on:
            devices[name]["master"] = [[], []]
        if item["type"] == "virtio-mmio" and any(
                bus["devices"] for bus in item["buses"]):
            found.append("devices: a virtio transport has a device")
    for name, entry in devices.items():
        if entry["kind"] == "pci-function":
            ids = sorted(entry["identities"].values())
            entry["master"] = [["element-0"] if ids else [], ids]
    drives = {}
    for item in devs:
        drive, name = item["props"].get("drive"), item["type"]
        if not drive:
            continue
        if name == "cfi.pflash01":
            name = f"flash-{item['props'].get('name', '')[-1:]}"
            found.append(f"boot-source: {name} has a drive")
        elif item["addr"]:
            name = f"function-{item['addr']}"
        else:
            found.append(f"devices: a drive on {name}: no rule names it")
        drives.setdefault(drive, set()).add(name)
    media = [sorted(names) for names in drives.values() if len(names) > 1]
    if "test" in devices:
        devices["test"]["controls"]["test:reset-and-power-off"] = [
            "registers", "0x0", list(range(16)), sorted(devices)]
    passes = sorted(name for name, entry in devices.items()
                    if entry["master"] and entry["master"][0])
    if "element-0" in devices:
        facts["elements"]["element-0"] = [
            "element-0", passes,
            sorted(name for name, entry in devices.items()
                   if entry["master"] and not entry["master"][0]),
            4096, [way for way in WAYS if not any(
                text.startswith(way + ":") for text in found)]]
    facts["relations"] = relations(devices, media, facts.pop("behind"))


def relations(devices, media, behind):
    pages, sources, identities, through, acts = {}, {}, {}, [], []
    for name, entry in devices.items():
        for extent in entry["registers"].values():
            if len(extent) == 2:
                start, size = (int(value, 16) for value in extent)
                for page in range(start >> 12, (start + size - 1 >> 12) + 1):
                    pages.setdefault(hx(page << 12), set()).add(name)
        for source, (kind, _, enters, by, _) in entry["sources"].items():
            if kind == "wired":
                sources.setdefault(source, set()).add(name)
                through.append({"device": name, "source": source, "passes": (
                    ["pci-host"] if entry["kind"] == "pci-function" else []) +
                    [enters, by]})
            elif entry["master"] and entry["master"][0]:
                through.append({"device": name, "source": source,
                                "passes": entry["master"][0]})
        for element, identity in entry["identities"].items():
            identities.setdefault((element, identity), set()).add(name)
        for control, (_, _, _, affects) in entry["controls"].items():
            acts.append({"control": control, "affects": affects})
    return canonical({
        "pages": [{"page": key, "devices": sorted(value)}
                  for key, value in pages.items() if len(value) > 1],
        "sources": [{"source": key, "devices": sorted(value)}
                    for key, value in sources.items() if len(value) > 1],
        "identities": [{"element": key[0], "identity": key[1],
                        "devices": sorted(value)}
                       for key, value in identities.items()
                       if len(value) > 1],
        "through": through, "acts": acts,
        "media": [sorted(item) for item in media],
        "behind": [sorted(item) for item in behind], "moves": []})


def canonical(value):
    return {key: sorted(json.dumps(entry, sort_keys=True) for entry in items)
            for key, items in value.items()}


# ---------------------------------------------------------- the comparison
def keyed(items, label, found, key="name"):
    out = {}
    for item in items:
        if item[key] in out:
            found.append(f"{label}: {item[key]} twice")
        out[item[key]] = item
    return out


def form(entry, key, devices, found):
    """An entry of media, behind, or moves: {devices, what}, two or more
    names of the description's devices, sorted, none twice; what a text."""
    good = isinstance(entry, dict) and set(entry) == {"devices", "what"} and \
        isinstance(entry["what"], str) and entry["what"].strip() != "" and \
        isinstance(entry["devices"], list) and len(entry["devices"]) > 1 and \
        all(isinstance(name, str) and name in devices
            for name in entry["devices"]) and \
        entry["devices"] == sorted(set(entry["devices"]))
    if not good:
        found.append(f"relations.{key}: {json.dumps(entry, sort_keys=True)} "
                     f"is not of the form")
    return good


def project(desc, found):
    """The description in the derivation's shape: the fields that the
    reads can show, each list keyed by its names."""
    devices = {}
    for name, item in keyed(desc["devices"], "devices", found).items():
        def by(field, value):
            return {key: value(entry) for key, entry in keyed(
                item[field], f"{name}.{field}", found).items()}
        devices[name] = {
            "kind": item["kind"],
            "registers": by("registers", lambda entry: [
                entry["base"], entry["size"]] if "base" in entry else [
                entry["size"], entry["type"], entry["placed_by"]["extent"],
                entry["placed_by"]["offset"], entry["windows"],
                [[part["name"], part["offset"], part["size"]]
                 for part in entry["layout"]]]),
            "windows": by("windows", lambda entry: [entry["base"],
                                                    entry["size"]]),
            "identity": item["identity"],
            "capabilities": [[entry["id"], entry["offset"]]
                             for entry in item["capabilities"]],
            "sources": by("sources", lambda entry: [
                entry["kind"], entry.get("source"), entry.get("enters"),
                entry.get("delivered_by"), entry.get("vectors")]),
            "identities": item["identities"],
            "controls": by("controls", lambda entry: [
                entry["extent"], entry["offset"], entry["bits"],
                entry["affects"]]),
            "master": item["master"] and [item["master"]["passes"],
                                          item["master"]["identities"]]}
    relations = desc["relations"]
    out = {"harts": desc["harts"], "page": desc["page"],
           "memory": {key: [item["kind"], item["base"], item["size"]]
                      for key, item in keyed(desc["memory"], "memory",
                                             found).items()},
           "files": {key: [item["hart"], item["level"], item["guest"],
                           item["base"], item["size"], item["identities"]]
                     for key, item in keyed(desc["interrupt_files"],
                                            "interrupt files", found).items()},
           "devices": devices,
           "elements": {key: [item["device"], item["passes"],
                              item["does_not_pass"], item["grain"],
                              [way["id"] for way in item["absent_ways_past"]]]
                        for key, item in keyed(desc["elements"], "elements",
                                               found).items()},
           "relations": canonical({key: relations[key] for key in (
               "pages", "sources", "identities", "through", "acts")})}
    for key in ("media", "behind", "moves"):
        out["relations"][key] = sorted(
            json.dumps(entry["devices"]) for entry in relations[key]
            if form(entry, key, devices, found))
    return out


def names(desc, found):
    """Source and control names: a wired source aplic-s:N, a device's
    messages DEVICE:message, a control DEVICE:WORD; one name never two
    sources, and no control named twice or as a source."""
    sources, controls = {}, set()
    for item in desc["devices"]:
        name = item["name"]
        if not DEVICE_NAME.match(name):
            found.append(f"names: no device is named {name!r}")
        for source in item["sources"]:
            wired = WIRED_NAME.match(source["name"])
            if not (wired and source["kind"] == "wired" and
                    int(wired[1]) == source.get("source") or
                    source["kind"] == "message" and
                    source["name"] == f"{name}:message"):
                found.append(f"names: source {source['name']!r} of {name}")
            if sources.setdefault(source["name"], source) != source:
                found.append(f"names: {source['name']} names two sources")
        for control in item["controls"]:
            match = CONTROL_NAME.match(control["name"])
            if not match or match[1] != name or control["name"] in controls:
                found.append(f"names: control {control['name']!r} of {name}")
            controls.add(control["name"])
    for name in sorted(controls & set(sources)):
        found.append(f"names: {name} names a control and a source")


def holders(desc, nodes, found):
    """A holder is the firmware or the boot chain, at boot or at run, never
    a VS domain or the monitor; the firmware holds only what has a node of
    its own in the machine's tree, the boot chain only the boot ROM."""
    for items, own in ((desc["devices"], nodes), (desc["memory"], {"ram"}), (
            desc["interrupt_files"], {item["name"] for item in
                                      desc["interrupt_files"]})):
        for item in items:
            for holder in item["holders"]:
                who = holder.get("who")
                if holder.get("when") not in ("boot", "run") or not (
                        who == "firmware" and item["name"] in own or
                        who == "boot-chain" and item["name"] == "boot-rom"):
                    found.append(f"holders: {who} holds {item['name']}")


def diff(said, seen, path, found):
    if isinstance(said, dict) and isinstance(seen, dict):
        for key in sorted(set(said) | set(seen)):
            if key not in seen:
                found.append(f"{path}{key}: the description's, not the "
                             f"machine's")
            elif key not in said:
                found.append(f"{path}{key}: the machine's, not the "
                             f"description's")
            else:
                diff(said[key], seen[key], f"{path}{key}.", found)
    elif said != seen:
        found.append(f"{path[:-1]}: the description says "
                     f"{json.dumps(said)}, the machine {json.dumps(seen)}")


def check(description, directories):
    found, reads = [], []
    for path in directories:
        try:
            reads.append(load_reads(path))
        except (ValueError, OSError, KeyError, TypeError) as error:
            found.append(f"reads {pathlib.Path(path).name}: {error}")
    return evaluate(strict_json(pathlib.Path(description).read_bytes(),
                                "the description"), reads, found)


def evaluate(desc, reads, found):
    """The record: one line per finding, the fields that the reads cannot
    show, and the verdict."""
    facts, rows = [], []
    for meta, contents in reads:
        try:
            rows.append(meta["row"])
            if meta["machine"] != desc.get("machine"):
                found.append(f"reads: of {meta['machine']}, not "
                             f"{desc.get('machine')}")
            row_found = []
            facts.append(derive(contents, row_found))
            found += row_found
        except (ValueError, KeyError, TypeError, IndexError,
                struct.error) as error:
            found.append(f"reads {meta.get('row')}: {error}")
    nodes = facts[0].pop("own_nodes") if facts else set()
    for other in facts[1:]:
        other.pop("own_nodes")
        diff(facts[0], other, "rows differ: ", found)
    try:
        if desc["schema"] != SCHEMA or sorted(desc["rows"]) != sorted(rows):
            found.append("the description: another schema, or other rows "
                         "than those read")
        said = project(desc, found)
        names(desc, found)
        if facts:
            holders(desc, nodes, found)
            diff(said, facts[0], "", found)
    except (KeyError, TypeError, AttributeError) as error:
        found.append(f"the description is not of its format: {error!r}")
    lines = [f"finding: {text}" for text in dict.fromkeys(found)]
    lines.append("BE_MVP_PLATFORM_UNCHECKED: " + ", ".join(UNCHECKED))
    head = f"BE_MVP_PLATFORM_CHECK: %s machine={desc.get('machine')}"
    if found or not facts:
        return lines + [head % "FAIL" + f" findings={len(lines) - 1}"]
    devices = facts[0]["devices"]
    return lines + [head % "PASS" + (
        f" rows={','.join(rows)} description={digest(desc)} "
        f"devices={len(devices)} masters="
        f"{sum(1 for item in devices.values() if item['master'])} "
        f"files={len(facts[0]['files'])}")]


# -------------------------------------------------------------- the tests
def private(path):
    path = pathlib.Path(path).resolve()
    require(path.is_dir() and not path.stat().st_mode & 0o077,
            f"{path}: not a private directory")
    return path


def mutation_test(description, directories, scratch):
    """Each seeded defect, in the description or in a row's reads, is
    refused by its own finding, and the unseeded inputs pass (design 9)."""
    scratch = private(scratch)
    desc = strict_json(pathlib.Path(description).read_bytes(),
                       "the description")
    reads = [load_reads(path) for path in directories]
    require(len(reads) == 2, "the mutation test reads both rows")

    def device(value, name):
        return next(item for item in value["devices"]
                    if item["name"] == name)

    def unit(value):
        return device(value, "function-00:02.0")

    def edit(rows, file, old, new, row=0):
        require(old in rows[row][1][file], f"a seed: {old!r} not in {file}")
        rows[row][1][file] = rows[row][1][file].replace(old, new, 1)

    def pci_edit(rows, change):
        value = json.loads(rows[0][1]["pci.json"])
        change(value[0]["devices"][1])
        rows[0][1]["pci.json"] = json.dumps(value).encode()

    def relation(key, devices, **more):
        return lambda v, r: v["relations"][key].append(
            dict({"devices": devices, "what": "a seed"}, **more))

    def holder(name, who, when="run"):
        return lambda v, r: device(v, name)["holders"].append(
            {"who": who, "when": when, "what": "a seed"})

    pair = ["function-00:00.0", "function-00:02.0"]
    cases = [
        ("unseeded", lambda v, r: None, None),
        ("fw-cfg's master removed", lambda v, r: device(v, "fw-cfg").update(
            master=None), "devices.fw-cfg.master:"),
        ("element-0's master removed", lambda v, r: device(
            v, "element-0").update(master=None), "devices.element-0.master:"),
        ("fw-cfg removed", lambda v, r: v["devices"].remove(device(
            v, "fw-cfg")), "devices.fw-cfg: the machine's"),
        ("the firmware holds the unit", holder("function-00:02.0",
                                               "firmware"),
         "holders: firmware holds function-00:02.0"),
        ("a VS domain holds the unit", holder("function-00:02.0", "vs-1"),
         "holders: vs-1 holds function-00:02.0"),
        ("the boot chain holds a device", holder("uart-0", "boot-chain"),
         "holders: boot-chain holds uart-0"),
        ("a holder at no time", holder("test", "firmware", "always"),
         "holders: firmware holds test"),
        ("the unit's identity", lambda v, r: unit(v)["identities"].update(
            {"element-0": "0x0018"}), "function-00:02.0.identities.element"),
        ("the unit's source 33", lambda v, r: unit(v)["sources"][0].update(
            source=33), "function-00:02.0.sources.aplic-s:34:"),
        ("its BAR0 32-bit", lambda v, r: unit(v)["registers"][1].update(
            type="memory-32"), "function-00:02.0.registers.bar0:"),
        ("its message table moved", lambda v, r: unit(v)["registers"][1][
            "layout"][1].update(offset="0x2800"), '"0x2800"'),
        ("a capability moved", lambda v, r: unit(v)["capabilities"][1].update(
            offset="0x68"), "function-00:02.0.capabilities:"),
        ("a control moved", lambda v, r: unit(v)["controls"][5].update(
            offset="0x66"), "controls.function-00:02.0:power-state:"),
        ("a control's devices", lambda v, r: unit(v)["controls"][6].update(
            affects=pair), "controls.function-00:02.0:function-reset:"),
        ("a file on another hart", lambda v, r: next(
            item for item in v["interrupt_files"]
            if item["name"] == "file-h2-g1").update(hart=3),
         "files.file-h2-g1:"),
        ("an extent shifted by a page", lambda v, r: device(v, "uart-0")[
            "registers"][0].update(base="0x10001000"),
         "devices.uart-0.registers.registers:"),
        ("a device added", lambda v, r: v["devices"].append(dict(device(
            v, "virtio-mmio-7"), name="virtio-mmio-8")),
         "devices.virtio-mmio-8: the description's"),
        ("a device's kind", lambda v, r: device(v, "rtc").update(
            kind="uart"), "devices.rtc.kind:"),
        ("a window moved", lambda v, r: device(v, "pci-host")["windows"][
            2].update(base="0x50000000"), "windows.window-low:"),
        ("the element passes fw-cfg", lambda v, r: v["elements"][0][
            "passes"].append("fw-cfg"), "elements.element-0:"),
        ("a way past it dropped", lambda v, r: v["elements"][0][
            "absent_ways_past"].pop(), "elements.element-0:"),
        ("a shared source added", lambda v, r: v["relations"][
            "sources"].append({"source": "aplic-s:34", "devices": pair}),
         "relations.sources:"),
        ("a dangling name", lambda v, r: v["relations"]["through"].append(
            {"device": "function-00:05.0", "source": "aplic-s:35",
             "passes": ["pci-host", "aplic-m", "aplic-s"]}),
         "relations.through:"),
        ("the memory's size", lambda v, r: v["memory"][1].update(
            size="0x100000000"), "memory.ram:"),
        ("a hart more", lambda v, r: v["harts"].append(8), "harts:"),
        ("a control of another device", lambda v, r: unit(v)["controls"][
            0].update(name="function-00:03.0:decode"),
         "names: control 'function-00:03.0:decode'"),
        ("a source's name and its number", lambda v, r: unit(v)["sources"][
            0].update(source=33), "names: source 'aplic-s:34' of function"),
        ("a control named as a source", lambda v, r: unit(v)["controls"][
            0].update(name="function-00:02.0:message"),
         "names a control and a source"),
        ("a control named twice", lambda v, r: unit(v)["controls"][1].update(
            name="function-00:02.0:decode"), "02.0:decode twice"),
        ("a source listed twice", lambda v, r: unit(v)["sources"].append(
            unit(v)["sources"][0]), "aplic-s:34 twice"),
        ("one name for two sources", lambda v, r: device(v, "rtc")[
            "sources"][0].update(name="aplic-s:10"), "names two sources"),
        ("a device misnamed", lambda v, r: device(v, "uart-0").update(
            name="uart-1"), "no device is named 'uart-1'"),
        ("a message source misnamed", lambda v, r: unit(v)["sources"][
            1].update(name="function-00:02.0:messages"), ":messages' of"),
        ("a media entry", relation("media", pair),
         "relations.media: the description says"),
        ("a behind entry", relation("behind", pair),
         "relations.behind: the description says"),
        ("a moves entry", relation("moves", ["function-00:02.0", "fw-cfg"]),
         "relations.moves: the description says"),
        ("an entry of one device", relation("media", pair[1:]),
         "relations.media: {"),
        ("an entry unsorted", relation("media", pair[::-1]),
         "relations.media: {"),
        ("an entry with a name twice", relation("behind", pair[1:] * 2),
         "relations.behind: {"),
        ("an entry with no such device", relation("moves", [
            "function-00:02.0", "function-00:09.0"]), "relations.moves: {"),
        ("an entry with a third key", relation("media", pair, why="a seed"),
         "relations.media: {"),
        ("an entry with no text", relation("media", pair, what=" "),
         "relations.media: {"),
        ("another schema", lambda v, r: v.update(schema="a seed"),
         "another schema"),
        ("other rows", lambda v, r: v.update(rows=["k3-like"]),
         "other rows than those read"),
        ("a device without its kind", lambda v, r: device(v, "rtc").pop(
            "kind"), "not of its format"),
        ("an unknown line", lambda v, r: edit(
            r, "qtree.txt", b'  dev: riscv.sifive.test, id ""\r\n',
            b'  dev: riscv.sifive.test, id ""\r\n    a line of a seed\r\n'),
         "'a line of a seed' is no line that it knows"),
        ("a line out of place", lambda v, r: edit(
            r, "qtree.txt", b"  type System\r\n",
            b"  type System\r\n  seed = 1 (0x1)\r\n"), "out of place"),
        ("a value of no form", lambda v, r: edit(
            r, "qtree.txt", b"num-irqs = 97 (0x61)", b"num-irqs = 97"),
         "a value '97'"),
        ("a view of no form", lambda v, r: edit(
            r, "mtree.txt", b"FlatView #0\r\n", b"Flat view #0\r\n"),
         "mtree.txt: a view"),
        ("a region of no form", lambda v, r: edit(
            r, "mtree.txt", b"(prio 0, i/o): goldfish_rtc\r\n",
            b"(prio 0, i/o) goldfish_rtc\r\n"), "mtree.txt: '  000000000010"),
        ("a space named twice", lambda v, r: edit(
            r, "mtree.txt", b' AS "cpu-memory-0", root: system',
            b' AS "nvme", root: system'), "nvme twice, unlike"),
        ("two root buses", lambda v, r: r[0][1].update({"pci.json": json.dumps(
            json.loads(r[0][1]["pci.json"]) * 2).encode()}),
         "pci.json: one root bus"),
        ("a BAR of no form", lambda v, r: pci_edit(r, lambda item: item[
            "regions"][0].update(seed=1)), "pci.json: a region"),
        ("a bridge of no form", lambda v, r: pci_edit(r, lambda item: item.update(
            pci_bridge={"bus": {}, "seed": 1})), "pci.json: a bridge"),
        ("a page cut short", lambda v, r: edit(
            r, "config-00:02.0.txt", b"0000000030010100: 0x00000000\r\n", b""),
         "64 words, not 65"),
        ("a register in two pieces", lambda v, r: edit(
            r, "mtree.txt", b"-000000000301034f (prio 0, i/o): msix-table",
            b"-000000000301033f (prio 0, i/o): msix-table"), "not one extent"),
        ("no memory node", lambda v, r: edit(
            r, "machine.dtb", b"memory\0", b"memorx\0"), "one memory node"),
        ("a file's line", lambda v, r: edit(r, "machine.dtb", bytes.fromhex(
            "000000100000000900"), bytes.fromhex("000000100000000500")),
         "@28000000: interrupt 5"),
        ("no APLIC takes the lines", lambda v, r: edit(
            r, "qtree.txt", b'    gpio-in "" 97\r\n', b""),
         "one APLIC takes the wired lines"),
        ("a header of another type", lambda v, r: edit(
            r, "config-00:02.0.txt", b"0x01080202 0x00000000",
            b"0x01080202 0x00010000"), "extended: function-00:02.0"),
        ("an unknown region", lambda v, r: edit(
            r, "mtree.txt", b"): goldfish_rtc\r\n", b"): goldfish_seed\r\n"),
         "regions: goldfish_seed"),
        ("a truncated tree", lambda v, r: r[0][1].update({
            "machine.dtb": r[0][1]["machine.dtb"][:-8]}), "k3-like: FDT"),
        ("an extra key", lambda v, r: pci_edit(r, lambda item: item.update(
            seed=1)), "pci.json: a function of keys"),
        ("a page out of order", lambda v, r: edit(
            r, "config-00:02.0.txt", b"0000000030010010:",
            b"0000000030010020:"), "config-00:02.0.txt:"),
        ("the rows differ", lambda v, r: edit(
            r, "mtree.txt", b"-000000000200bfff (prio 0, i/o)",
            b"-000000000200afff (prio 0, i/o)", 1),
         "rows differ: devices.clint.registers.timer"),
        ("a bypassing host", lambda v, r: edit(
            r, "qtree.txt", b"bypass-iommu = false", b"bypass-iommu = true"),
         "bypassing-host: the host bridge's"),
        ("no space at the element", lambda v, r: edit(
            r, "mtree.txt", b'"riscv-iommu-0000:02.0-iova"',
            b'"riscv-iommu-0000:02.1-iova"'),
         "bypassing-host: function-00:02.0"),
        ("the element's class", lambda v, r: edit(
            r, "config-00:02.0.txt", b"0x01080202", b"0x08060002"),
         "element-class: function-00:02.0"),
        ("a BAR beyond the model's", lambda v, r: pci_edit(
            r, lambda item: item["regions"].append(dict(
                item["regions"][0], bar=2))),
         "controller-memory: function-00:02.0"),
        ("controller memory", lambda v, r: edit(
            r, "qtree.txt", b"cmb_size_mb = 0 (0x0)",
            b"cmb_size_mb = 1 (0x1)"), "controller-memory: function-00:02.0"),
        ("a model not confined", lambda v, r: edit(
            r, "qtree.txt", b'dev: nvme, id ""', b'dev: virtio-blk-pci, id ""'),
         "own-space: function-00:02.0"),
        ("a bridge", lambda v, r: pci_edit(r, lambda item: item.update(
            pci_bridge={"bus": {}})), "bridge: function-00:02.0"),
        ("an extended capability", lambda v, r: edit(
            r, "config-00:02.0.txt", b"0000000030010100: 0x00000000",
            b"0000000030010100: 0x0001000f"), "extended: function-00:02.0"),
        ("a flash with a drive", lambda v, r: edit(
            r, "qtree.txt", b'drive = ""', b'drive = "be-seed"'),
         "boot-source: flash-1 has a drive"),
        ("a drive on another device", lambda v, r: edit(
            r, "qtree.txt", b'  dev: goldfish_rtc, id ""\r\n',
            b'  dev: goldfish_rtc, id ""\r\n    drive = "be-seed"\r\n'),
         "devices: a drive on goldfish_rtc"),
        ("a file's hart in info qtree", lambda v, r: edit(
            r, "qtree.txt", b"hartid = 7 (0x7)", b"hartid = 6 (0x6)"),
         "interrupt files: the tree"),
        ("the memory's extent", lambda v, r: edit(
            r, "mtree.txt", b"-000000027fffffff", b"-000000017fffffff"),
         "memory: the tree's memory"),
        ("the platform bus's size", lambda v, r: edit(
            r, "qtree.txt", b"mmio_size = 33554432 (0x2000000)",
            b"mmio_size = 16777216 (0x1000000)"), "platform-bus:"),
        ("the element only in info qtree", lambda v, r: edit(
            r, "machine.dtb", b"riscv,iommu\0", b"riscv,iommx\0"),
         "element: info qtree has one"),
        ("a device on a transport", lambda v, r: edit(
            r, "qtree.txt", b"      type virtio-mmio-bus\r\n",
            b'      type virtio-mmio-bus\r\n      dev: virtio-blk-device, '
            b'id ""\r\n'), "a virtio transport has a device"),
        ("a device of no rule", lambda v, r: edit(
            r, "qtree.txt", b"dev: riscv.sifive.test,",
            b"dev: riscv.sifive.seed,"), "devices: riscv.sifive.seed on"),
        ("reads of another machine", lambda v, r: r.__setitem__(0, (dict(
            r[0][0], machine="a seed"), r[0][1])), "reads: of a seed"),
        ("a pin with no route", lambda v, r: pci_edit(
            r, lambda item: item.update(irq_pin=5)), "its pin has no route"),
        ("a capability list that loops", lambda v, r: edit(
            r, "config-00:02.0.txt", b"0x00408011", b"0x00404011"),
         "its capability list"),
        ("no function reset", lambda v, r: edit(
            r, "config-00:02.0.txt", b"0x10008020", b"0x00008020"),
         "controls.function-00:02.0:function-reset: the description's"),
    ]
    failed = []
    for label, seed, expect in cases:
        value, rows = copy.deepcopy(desc), copy.deepcopy(reads)
        seed(value, rows)
        lines = evaluate(value, rows, [])
        verdict = lines[-1].split()[1]
        if not (verdict == "PASS" if expect is None else verdict == "FAIL" and
                any(expect in line for line in lines[:-2])):
            failed.append(label)
    reads_cases = (
        ("a read changed after it", "qtree.txt", b"\r\n", b" \r\n",
         "not the file read"),
        ("reads.json of another form", "reads.json", b'"seed"', b'"seeds"',
         "not of its form"),
        ("reads of another schema", "reads.json", b"-reads-v1", b"-reads-v2",
         "not of its form"),
        ("a read named by a path", "reads.json", b'"qtree.txt"',
         b'"./qtree.txt"', "reads.json names './qtree.txt'"))
    for label, file, old, new, expect in reads_cases:
        target = scratch / label.replace(" ", "-")
        shutil.copytree(directories[0], target)
        data = (target / file).read_bytes()
        require(old in data, f"a seed: {old!r} not in {file}")
        (target / file).write_bytes(data.replace(old, new, 1))
        lines = check(description, [str(target), directories[1]])
        if "FAIL" not in lines[-1] or not any(expect in line
                                              for line in lines[:-2]):
            failed.append(label)
    return failed, len(cases) + len(reads_cases)


def machine_test(machine, qemu, description, scratch, only=None):
    """Each seeded machine of the read (section 7), paused at reset, is
    refused by the finding of its own way past the element."""
    desc = strict_json(pathlib.Path(description).read_bytes(),
                       "the description")
    scratch = private(scratch)
    seeds = [seed for seed in SEEDS if only in (None, seed)]
    require(seeds, f"no seed {only}")
    failed = []
    for seed in seeds:
        try:
            lines = evaluate(desc, [load_reads(read(
                machine, desc["rows"][0], qemu, scratch / seed, seed))], [])
        except (Refused, OSError, subprocess.SubprocessError) as error:
            failed.append(f"{seed}: {error}")
            continue
        if "FAIL" not in lines[-1] or not any(
                line.startswith(f"finding: {SEEDS[seed][1]}:")
                for line in lines):
            failed.append(seed)
    return failed, len(seeds)


def main(arguments):
    parser = argparse.ArgumentParser()
    parser.add_argument("command", nargs="?", choices=("read", "check"))
    for option in ("--machine", "--row", "--qemu", "--out", "--seed",
                   "--description", "--scratch"):
        parser.add_argument(option)
    parser.add_argument("--reads", action="append")
    parser.add_argument("--mutation-test", action="store_true")
    parser.add_argument("--machine-test", action="store_true")
    args = parser.parse_args(arguments)
    try:
        if args.mutation_test or args.machine_test:
            if args.mutation_test:
                require(args.description and args.reads and args.scratch,
                        "--mutation-test needs --description, --reads, "
                        "and --scratch")
                failed, cases = mutation_test(args.description, args.reads,
                                              args.scratch)
            else:
                require(args.machine and args.qemu and args.description and
                        args.scratch, "--machine-test needs --machine, "
                        "--qemu, --description, and --scratch")
                failed, cases = machine_test(args.machine, args.qemu,
                                             args.description, args.scratch,
                                             args.seed)
            word = "MUTATIONS" if args.mutation_test else "MACHINES"
            for label in failed:
                print(f"FAILED {label}")
            print(f"BE_MVP_PLATFORM_{word}: {'FAIL' if failed else 'PASS'} "
                  f"cases={cases}")
            return 1 if failed else 0
        if args.command == "read":
            require(args.machine and args.row and args.qemu and args.out,
                    "read needs --machine, --row, --qemu, and --out")
            read(args.machine, args.row, args.qemu, args.out, args.seed)
            print(f"BE_MVP_PLATFORM_READ: PASS row={args.row} "
                  f"seed={args.seed or 'none'}")
            return 0
        if args.command == "check":
            require(args.description and args.reads,
                    "check needs --description and --reads")
            lines = check(args.description, args.reads)
            print("\n".join(lines))
            return 0 if "PASS" in lines[-1].split()[1] else 1
        parser.error("a command is needed")
    except (ValueError, OSError, KeyError, TypeError,
            subprocess.SubprocessError) as error:
        print(f"BE_MVP_PLATFORM_CHECK: FAIL {error}")
    return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
