#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jmorris@namei.org>
"""The extents of the images under test's descriptors in U-Boot's readers.

  test-k3-extents.py --scratch DIR

Purpose: beside the layout's list of MVP extents, every extent of the
images under test's partition descriptors beyond it (tools/platform-
probe.py's descriptor_regions(), each descriptor made as
tools/gen-partition.py makes it, from mvp/k3/common.mk's table), in the
two readers of U-Boot that tests/test-platform-probe.py does not run:
tools/k3-uboot.py extents, U-Boot's memory use as its `bdinfo` and `fdt
print /reserved-memory` print it at a boot from the NOR; and
tests/check-capture.py's EXTENTS, against which its uboot and card modes
hold the tree that U-Boot relocates. For each extent beyond the list
(remap's states, restart's pristine copy): a reserved-memory node, a
reserved region of LMB's, and relocaddr inside it, each an overlap that
names it; U-Boot's tree relocated into it, a finding that names it; next
to it, where no extent lies, none of these. EXTENTS holds the layout's
eight first, as before, then the same list as the others; the tree that
U-Boot relocated in each of M11-B's boots from a card (fdt_loaded and
fdt_end of its records' check.txt) meets none of them.

Trust: a test; it writes only under --scratch, which it makes afresh.
Exit 0 pass, 1 fail, 2 usage.
"""

import argparse
import contextlib
import importlib.util
import io
import pathlib
import re
import shutil
import sys
import types

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
MVP = HERE.parent
LAYOUT_H = MVP / "src" / "mvp-layout.h"
TAG = "BE_MVP_K3_EXTENTS_TEST"
# M11-B's sittings with boots from a card, whose check.txt each records
# U-Boot's relocated tree.
M11B = ("20261121-com260-m11b-first", "20261122-com260-m11b-second")
TREE = re.compile(r" fdt_loaded=(0x[0-9a-f]+) fdt_end=(0x[0-9a-f]+)")


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


PROBE = load("platform_probe", MVP / "tools" / "platform-probe.py")
UBOOT = load("k3_uboot", MVP / "tools" / "k3-uboot.py")
CC = load("check_capture", HERE / "check-capture.py")
MORE = PROBE.named_regions(LAYOUT_H)
EVERY = [(low, high) for _, low, high in PROBE.staging_regions(
    PROBE.read_layout(LAYOUT_H))] + [(low, high) for _, low, high in MORE]


def free(low, high):
    """Whether [LOW, HIGH) meets no MVP extent."""
    return not any(start < high and low < end for start, end in EVERY)


def named(name):
    """An extent's name, IMAGE:EXTENT, as check-capture.py's EXTENTS names
    it."""
    return name.replace(":", "'s ", 1)


def cells(value):
    return f"0x{value >> 32:08x} 0x{value & 0xffffffff:08x}"


def uboot(scratch, name, text):
    """(status, lines) of k3-uboot.py extents on one file of TEXT."""
    path = scratch / f"{name}.txt"
    path.write_text(text, encoding="ascii")
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        status = UBOOT.extents(str(LAYOUT_H), [str(path)])
    return status, out.getvalue().splitlines()


def node(low, size):
    """`fdt print /reserved-memory` with one node at LOW of SIZE bytes."""
    return ("reserved-memory {\n\t#address-cells = <0x00000002>;\n"
            "\t#size-cells = <0x00000002>;\n\tranges;\n"
            f"\tx@{low:x} {{\n\t\treg = <{cells(low)} {cells(size)}>;\n"
            "\t\tno-map;\n\t};\n};\n")


def lmb(low, size):
    """`bdinfo`'s LMB dump with one reserved region of SIZE bytes at LOW."""
    return ("lmb_dump_all:\n memory.cnt = 0x1 / max = 0x10\n"
            " memory[0]\t[0x100000000-0x2ffffffff], 0x200000000 bytes\n"
            " reserved.cnt = 0x1 / max = 0x10\n"
            f" reserved[0]\t[0x{low:x}-0x{low + size - 1:x}], "
            f"0x{size:x} bytes\n")


def relocated(fdt, end):
    """check-capture.py's findings that U-Boot's tree, [FDT, END],
    overlaps an extent, on a load of that tree alone."""
    loader = ["Hit any key to stop autoboot:  0",
              f"Loading Device Tree to {fdt:016x}, end {end:016x} ... OK",
              "Starting kernel ..."]
    findings = []
    CC.uboot_load(types.SimpleNamespace(loader=loader),
                  [CC.uboot_text(line) for line in loader], {}, findings,
                  {}, CC.UBOOT_NOISE)
    return [finding for finding in findings if " overlaps " in finding]


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scratch", type=pathlib.Path, required=True)
    args = parser.parse_args(argv[1:])
    scratch = args.scratch.resolve()
    shutil.rmtree(scratch, ignore_errors=True)
    scratch.mkdir(parents=True)
    results = []

    def case(name, condition):
        results.append(bool(condition))
        print(f"{'ok  ' if condition else 'FAIL'} {name}")

    layout = CC.LAYOUT
    rows = list(CC.EXTENTS)
    case("EXTENTS: the layout's eight first, as before", rows[:8] == [
        ("the core", layout["MONITOR_HPA"], layout["CORE_BYTES"]),
        ("the pool", layout["POOL_HPA"], layout["POOL_BYTES"]),
        ("the hart region", layout["HART_REGION_HPA"],
         layout["HART_REGION_BYTES"]),
        ("the MVP region", layout["REGION_HPA"], layout["REGION_BYTES"]),
        ("the staging reserve", layout["STAGING_HPA"],
         layout["STAGING_BYTES"]),
        ("G0's window", layout["G0_HPA"], layout["GUEST_BYTES"]),
        ("G1's window", layout["G1_HPA"], layout["GUEST_BYTES"]),
        ("the shared pages", layout["SHARED_PAGES_HPA"],
         layout["SHARED_PAGES_BYTES"])])
    case("EXTENTS: then the descriptors' extents beyond the list, the "
         "preflight's list", [(name, base, base + size) for name, base, size
                              in rows[8:]] == [
             (named(name), low, high) for name, low, high in MORE] and
         {name.split(":")[0] for name, _, _ in MORE} >= {"remap",
                                                         "restart"})
    for name, low, high in MORE:
        said = f"in {name} 0x{low:x}-0x{high:x}"
        for label, text in (
                ("a reserved-memory node inside", node(low, 0x1000)),
                ("a reserved-memory node over the end", node(
                    high - 0x1000, 0x2000)),
                ("LMB's reserved region inside", lmb(low, 0x1000)),
                ("relocaddr inside", f"relocaddr   = 0x{low:016x}\n")):
            status, lines = uboot(scratch, f"in-{len(results)}", text)
            case(f"k3-uboot.py extents: {label} {name}: an overlap that "
                 "names it", status == 1 and any(
                     line.startswith("overlap ") and line.endswith(said)
                     for line in lines) and
                 re.fullmatch(r"ranges=1 overlaps=[1-9][0-9]*", lines[-1]))
        case(f"check-capture.py: U-Boot's tree relocated into {name}: a "
             "finding that names it", any(finding.endswith(
                 f"overlaps {named(name)} 0x{low:x}-0x{high - 1:x}")
                 for finding in relocated(low, low + 0xfff)))
        for start in (low - 0x1000, high):
            if not free(start, start + 0x1000):
                continue
            status, lines = uboot(scratch, f"by-{len(results)}",
                                  node(start, 0x1000) + lmb(start, 0x1000))
            case(f"k3-uboot.py extents: a node and a region at 0x{start:x}, "
                 f"next to {name}: no overlap", status == 0 and
                 lines == ["ranges=2 overlaps=0"])
            case(f"check-capture.py: U-Boot's tree at 0x{start:x}, next to "
                 f"{name}: no finding", not relocated(start, start + 0xfff))
    for record in M11B:
        trees = [(int(low, 16), int(high, 16)) for path in sorted(
            (MVP / "results" / record).glob("boot-*/check.txt"))
            for low, high in TREE.findall(path.read_text(encoding="utf-8"))]
        case(f"check-capture.py: each tree that U-Boot relocated in "
             f"{record} meets no extent", trees and not any(
                 relocated(low, high) for low, high in trees))
    shutil.rmtree(scratch, ignore_errors=True)
    failed = results.count(False)
    print(f"{TAG}: {'FAIL' if failed else 'PASS'} cases={len(results)}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
