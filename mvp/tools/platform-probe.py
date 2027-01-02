#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
# tools/kexec-load.py's read-only probe and layout rule, kept when M5
# removed its loading code (planning/mvp-m5-plan.md, Q6).
"""The MVP's read-only platform probe and layout rule.

  platform-probe.py probe             report the board's FDT reservations
  platform-probe.py region-check LAYOUT PREFLIGHT
                                      offline: are the MVP's extents free in a
                                      preflight record
  platform-probe.py extents LAYOUT    the extents of the images under test's
                                      descriptors beyond the layout's list

probe reads /sys/firmware/fdt (as root, through tools/k3-preflight.sh,
which streams this file from / to /usr/bin/python3 -I -B, so that no
platform, re, or struct module of a working directory or PYTHONPATH is
imported in its place) and
prints one line, fdt_reserved=: every range of the FDT's reservation block
and of /reserved-memory's reg properties, `none`, or why it could not be
read. It reads nothing else and writes nothing; it calls no kexec
interface (S3-A policy item 2: kexec is not used).

The layout rule (planning/mvp-m0-plan.md, "Hart region"; Plan revision
M0-A.1) covers every MVP extent the shim and the monitor write: the
core [BE_MVP_MONITOR_HPA, + BE_MVP_CORE_BYTES) (M6: the flat image's
first 0x20000 bytes, split by M11-3 into role and writer extents), the
pool, the hart region,
the MVP region, the staging reserve [L, L + BE_MVP_STAGING_BYTES) (the
image's maximum rounded up to 2 MiB plus the 2 MiB slot the kexec era
kept after it, unchanged in extent), both domain windows, and the shared pages
[BE_MVP_SHARED_PAGES_HPA, + BE_MVP_SHARED_PAGES_BYTES)
(planning/mvp-m2-plan.md, Q1 and "Memory and load paths"), three pages
whose first is M1's channel page (planning/mvp-m1-plan.md, Q1), which
every image's layout holds whether or not its scenario maps them; and,
beyond that list, every extent of the partition descriptor of each image
under test (mvp/k3/common.mk's K3B_IMAGES) that none of the list holds:
remap's states and restart's pristine copy, which the monitor writes too.
Each descriptor is tools/gen-partition.py's, from the image's scenario and
the layout by the generator's own functions, the path by which the build
makes it, so no extent is written down here a second time. The
staging region keeps the slot after the image that the kexec loader gave
the FDT copy (the scenarios' kexec_fdt object): under U-Boot's booti it is
reserved and unused, and the extent list is unchanged (Q6). Each extent
must lie inside one System RAM range, clear of its children and of every
FDT reservation. region-check reads a k3-preflight.sh record (its
fdt_reserved= line and its iomem_system_ram_begin/_end section of every
System RAM range and child) and stops on any finding, and on descriptors
that cannot be made. extents prints each of the descriptors' extents
beyond the list, one line each, `NAME LOW HIGH`, the name
IMAGE:EXTENT: tools/k3-uboot.py and tests/check-capture.py take the same
list from descriptor_regions(). descriptor_inputs() names each file that
it reads beside the layout (the generator, common.mk's table, and each
image's scenario), for a test that runs the region check in a tree of its
own (tests/test-k3-m13-run.py).
"""

import platform
import re
import struct
import sys

PAGE = 0x1000
FDT_MAGIC = 0xD00DFEED
FDT_SOURCE = "/sys/firmware/fdt"
LAYOUT_DEFINE = re.compile(r"^#define[ \t]+BE_MVP_([A-Z0-9_]+)[ \t]+"
                           r"BE_MVP_C\(([0-9a-fA-Fx]+)\)[ \t]*$", re.M)
LAYOUT_NAMES = ("STAGING_HPA", "BOOT_IMAGE_MAX", "STAGING_BYTES",
                "G0_HPA", "G1_HPA", "GUEST_BYTES",
                "UBOOT_RAM_BASE", "MONITOR_HPA", "CORE_BYTES",
                "POOL_HPA", "POOL_BYTES", "HART_REGION_HPA",
                "HART_REGION_BYTES", "REGION_HPA", "REGION_BYTES",
                "SHARED_PAGES_HPA", "SHARED_PAGES_BYTES")
IOMEM_BEGIN = "iomem_system_ram_begin"
IOMEM_END = "iomem_system_ram_end"
# descriptor_regions()'s inputs beside the layout: the generator and each
# image's scenario, relative to mvp/, and the table of the images under
# test, in mvp/k3/.
GENERATOR = "tools/gen-partition.py"
SCENARIO = "scenarios/{}/scenario.json"
TABLE = "common.mk"


def parse_layout(text, source="layout"):
    """{NAME: value} for every `#define BE_MVP_NAME BE_MVP_C(literal)`."""
    layout = {}
    for name, literal in LAYOUT_DEFINE.findall(text):
        if name in layout:
            raise ValueError(f"{source}: BE_MVP_{name} is defined twice")
        layout[name] = int(literal, 0)
    missing = [name for name in LAYOUT_NAMES if name not in layout]
    if missing:
        raise ValueError(f"{source}: no BE_MVP_C value for "
                         f"{', '.join('BE_MVP_' + name for name in missing)}")
    return layout


def read_layout(path):
    with open(path, encoding="ascii") as handle:
        return parse_layout(handle.read(), path)


def align_up(value, alignment):
    return (value + alignment - 1) & ~(alignment - 1)


def read_bytes(path):
    with open(path, "rb") as handle:
        return handle.read()


def parse_iomem(text):
    """Top-level /proc/iomem ranges, each with all nested child ranges."""
    ranges = []
    for line in text.splitlines():
        if not line.strip():
            continue
        depth = len(line) - len(line.lstrip(" "))
        span, _, name = line.strip().partition(" : ")
        low, _, high = span.partition("-")
        entry = (int(low, 16), int(high, 16) + 1, name)
        if depth == 0:
            ranges.append((entry, []))
        elif ranges:
            ranges[-1][1].append(entry)
    return ranges


def cells(value):
    result = 0
    for index in range(0, len(value), 4):
        result = (result << 32) | struct.unpack_from(">I", value, index)[0]
    return result


def fdt_reserved(fdt):
    """Ranges in the FDT reservation block and /reserved-memory reg."""
    magic, totalsize, off_struct, off_strings, off_rsvmap = \
        struct.unpack_from(">5I", fdt, 0)
    if magic != FDT_MAGIC or totalsize > len(fdt):
        raise ValueError("not a complete flattened device tree")
    ranges = []
    position = off_rsvmap
    while True:
        address, size = struct.unpack_from(">QQ", fdt, position)
        position += 16
        if address == 0 and size == 0:
            break
        ranges.append((address, address + size))
    position = off_struct
    path = []
    address_cells, size_cells = 2, 2
    while True:
        token, = struct.unpack_from(">I", fdt, position)
        position += 4
        if token == 1:  # FDT_BEGIN_NODE
            end = fdt.index(b"\0", position)
            path.append(fdt[position:end].decode("ascii", "replace"))
            position = align_up(end + 1, 4)
        elif token == 2:  # FDT_END_NODE
            path.pop()
        elif token == 3:  # FDT_PROP
            length, name_offset = struct.unpack_from(">II", fdt, position)
            value = fdt[position + 8:position + 8 + length]
            position = align_up(position + 8 + length, 4)
            start = off_strings + name_offset
            name = fdt[start:fdt.index(b"\0", start)].decode("ascii")
            in_reserved = len(path) >= 2 and path[1] == "reserved-memory"
            if in_reserved and len(path) == 2 and name == "#address-cells":
                address_cells = cells(value)
            elif in_reserved and len(path) == 2 and name == "#size-cells":
                size_cells = cells(value)
            elif in_reserved and len(path) == 3 and name == "reg":
                step = 4 * (address_cells + size_cells)
                split = 4 * address_cells
                for offset in range(0, length - step + 1, step):
                    address = cells(value[offset:offset + split])
                    size = cells(value[offset + split:offset + step])
                    ranges.append((address, address + size))
        elif token == 4:  # FDT_NOP
            continue
        elif token == 9:  # FDT_END
            return ranges
        else:
            raise ValueError(f"bad FDT token {token:#x}")


def reservations(fdt_path=FDT_SOURCE):
    """fdt_reserved= value: every FDT reservation, none, or unreadable."""
    try:
        ranges = fdt_reserved(read_bytes(fdt_path))
    except PermissionError:
        return "unreadable-needs-root"
    except (OSError, ValueError, struct.error) as error:
        return f"unreadable-{type(error).__name__}"
    return ",".join(f"0x{low:x}-0x{high:x}" for low, high in ranges) or "none"


def system_ram_text(text):
    """The /proc/iomem System RAM lines a preflight record holds."""
    lines = text.splitlines()
    if IOMEM_BEGIN not in lines or IOMEM_END not in lines:
        return None
    return "\n".join(lines[lines.index(IOMEM_BEGIN) + 1:
                           lines.index(IOMEM_END)])


def staging_regions(layout):
    """(name, low, high) of every MVP extent: the flat image's core,
    pool, hart region, and MVP region, the staging reserve, both domain
    windows, and the shared pages."""
    staging = layout["STAGING_HPA"]
    return (("core", layout["MONITOR_HPA"],
             layout["MONITOR_HPA"] + layout["CORE_BYTES"]),
            ("pool", layout["POOL_HPA"],
             layout["POOL_HPA"] + layout["POOL_BYTES"]),
            ("hart-region", layout["HART_REGION_HPA"],
             layout["HART_REGION_HPA"] + layout["HART_REGION_BYTES"]),
            ("mvp-region", layout["REGION_HPA"],
             layout["REGION_HPA"] + layout["REGION_BYTES"]),
            ("staging", staging, staging + layout["STAGING_BYTES"]),
            ("g0-window", layout["G0_HPA"],
             layout["G0_HPA"] + layout["GUEST_BYTES"]),
            ("g1-window", layout["G1_HPA"],
             layout["G1_HPA"] + layout["GUEST_BYTES"]),
            ("shared-pages", layout["SHARED_PAGES_HPA"],
             layout["SHARED_PAGES_HPA"] + layout["SHARED_PAGES_BYTES"]))


def images_under_test(k3):
    """[(image, scenario, descriptor image)] of the images under test, in
    K3/common.mk's order: its K3B_IMAGES, each with its K3B_SCENARIO_ and
    K3B_DESCRIPTOR_ (tools/k3-frame.py check holds each image to its whole
    row); ValueError if the table is not so."""
    text = re.sub(r"\\\n", " ", (k3 / TABLE).read_text(encoding="utf-8"))
    values = {}
    for line in text.split("\n"):
        found = re.fullmatch(r"(K3B_[A-Za-z0-9_-]+) *::?= *(.*)", re.split(
            r"(?<!\\)#", line, maxsplit=1)[0].rstrip())
        if found:
            values[found.group(1)] = found.group(2).split()
    rows = [(image, values.get(f"K3B_SCENARIO_{image}", []),
             values.get(f"K3B_DESCRIPTOR_{image}", []))
            for image in values.get("K3B_IMAGES", [])]
    lacking = [image for image, scenario, name in rows
               if len(scenario) != 1 or len(name) != 1]
    if not rows or lacking:
        raise ValueError(f"{k3 / TABLE}: no images under test, or "
                         f"{', '.join(lacking)} without one scenario and "
                         "one descriptor")
    return [(image, scenario[0], name[0]) for image, scenario, name in rows]


def descriptor_regions(layout_path, mvp=None):
    """(image, extent, low, high) of each extent of the images under
    test's partition descriptors that no extent of staging_regions()
    holds, each range once, under the first image that has it. Each
    descriptor is tools/gen-partition.py's descriptor() of the image's
    scenario (MVP/scenarios/SCENARIO/scenario.json, read by its
    strict_json()) and the layout (its parse_layout()), as the build makes
    it. Exceptions propagate: a descriptor that cannot be made."""
    import importlib.util
    import pathlib
    mvp = mvp or pathlib.Path(__file__).resolve().parents[1]
    spec = importlib.util.spec_from_file_location("gen_partition",
                                                  mvp / GENERATOR)
    generator = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(generator)
    layout = generator.parse_layout(layout_path)
    held = [(low, high) for _, low, high in staging_regions(
        read_layout(layout_path))]
    found = []
    for image, scenario, name in images_under_test(mvp / "k3"):
        value = generator.descriptor(generator.strict_json(
            mvp / SCENARIO.format(scenario)), layout, name)
        for row in value["extents"]:
            low = int(row["base"], 16)
            high = low + int(row["size"], 16)
            if not any(start <= low and high <= end for start, end in
                       held + [entry[2:] for entry in found]):
                found.append((image, row["name"], low, high))
    return found


def descriptor_inputs(mvp=None):
    """Each file that descriptor_regions() reads beside the layout, once,
    relative to MVP (mvp/): the generator, common.mk's table, and the
    scenario of each image under test, in the table's order."""
    import pathlib
    mvp = mvp or pathlib.Path(__file__).resolve().parents[1]
    found = [GENERATOR, f"k3/{TABLE}"]
    for _, scenario, _ in images_under_test(mvp / "k3"):
        if SCENARIO.format(scenario) not in found:
            found.append(SCENARIO.format(scenario))
    return found


def region_findings(iomem_text, reserved, layout, more=()):
    """(findings, report lines) for every MVP extent (the layout rule), and
    MORE's, (name, low, high) each: each inside one System RAM range, clear
    of its children and of every FDT reservation."""
    parsed = parse_iomem(iomem_text)
    if not parsed or all(entry[0] == 0 for entry, _ in parsed):
        return ["/proc/iomem addresses are hidden or absent; read it as "
                "root"], []
    findings = []
    report = []
    for name, low, high in tuple(staging_regions(layout)) + tuple(more):
        before = len(findings)
        ram = [(entry, children) for entry, children in parsed
               if entry[2] == "System RAM" and entry[0] <= low and
               high <= entry[1]]
        if not ram:
            findings.append(f"{name} 0x{low:x}-0x{high:x} is not inside one "
                            f"System RAM range")
            children = []
        else:
            children = ram[0][1]
        for child_low, child_high, child in children:
            if child_low < high and low < child_high:
                findings.append(f"{name} 0x{low:x}-0x{high:x} holds the "
                                f"/proc/iomem child {child!r} "
                                f"0x{child_low:x}-0x{child_high:x}")
        for reserved_low, reserved_high in reserved:
            if reserved_low < high and low < reserved_high:
                findings.append(f"{name} 0x{low:x}-0x{high:x} holds the FDT "
                                f"reservation 0x{reserved_low:x}-"
                                f"0x{reserved_high:x}")
        report.append(f"region {name}=0x{low:x}-0x{high:x} "
                      f"result={'free' if len(findings) == before else 'busy'}")
    children = sum(len(children) for entry, children in parsed
                   if entry[2] == "System RAM")
    report.append(f"system_ram_children={children} "
                  f"fdt_reservations={len(reserved)}")
    return findings, report


def parse_reserved(value):
    """The ranges of an fdt_reserved= value (ValueError if unreadable)."""
    if value == "none":
        return []
    ranges = []
    for item in value.split(","):
        low, separator, high = item.partition("-")
        if not separator or not low.startswith("0x") or \
                not high.startswith("0x"):
            raise ValueError(f"FDT reservations are {value!r}")
        ranges.append((int(low, 16), int(high, 16)))
    return ranges


def region_report(text, layout, more=()):
    """(findings, report lines) for a k3-preflight.sh record's text, and
    MORE's extents beyond the layout's."""
    values = [line[len("fdt_reserved="):] for line in text.splitlines()
              if line.startswith("fdt_reserved=")]
    iomem_text = system_ram_text(text)
    findings = []
    reserved = []
    if len(values) != 1:
        findings.append(f"{len(values)} fdt_reserved= lines, expected 1")
    else:
        try:
            reserved = parse_reserved(values[0])
        except ValueError as error:
            findings.append(str(error))
    if iomem_text is None:
        findings.append(f"no {IOMEM_BEGIN}/{IOMEM_END} section (System RAM "
                        f"read as root)")
        return findings, []
    found, report = region_findings(iomem_text, reserved, layout, more)
    return findings + found, report


def named_regions(layout_path):
    """(name, low, high) of each descriptor_regions() extent, the name
    IMAGE:EXTENT."""
    return [(f"{image}:{extent}", low, high) for image, extent, low, high
            in descriptor_regions(layout_path)]


def region_check(layout_path, preflight_path):
    """region-check: every MVP extent in a preflight record, the images'
    descriptors' too."""
    layout = read_layout(layout_path)
    try:
        more = named_regions(layout_path)
    except Exception as error:  # a descriptor that cannot be made: a stop
        print(f"stop: the images' descriptors: {error}")
        print("region_check=STOP")
        return 1
    with open(preflight_path, encoding="utf-8", errors="replace") as handle:
        findings, report = region_report(handle.read(), layout, more)
    for line in report:
        print(line)
    for finding in findings:
        print(f"stop: {finding}")
    print(f"region_check={'PASS' if not findings else 'STOP'}")
    return 0 if not findings else 1


def emit(report):
    for key, value in report.items():
        print(f"{key}={value}")


def main(argv):
    command, args = (argv[1], argv[2:]) if len(argv) > 1 else ("", [])
    if command == "region-check" and len(args) == 2:
        return region_check(*args)
    if command == "extents" and len(args) == 1:
        for name, low, high in named_regions(args[0]):
            print(f"{name} 0x{low:x} 0x{high:x}")
        return 0
    if command != "probe" or args:
        print(__doc__)
        return 2
    if platform.machine() != "riscv64":
        print(f"refusing: machine is {platform.machine()}, not riscv64")
        return 2
    emit({"fdt_reserved": reservations()})
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
