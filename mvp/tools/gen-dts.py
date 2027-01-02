#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
"""Render the MVP guest device tree sources (planning/mvp-m0-plan.md, Guest
software, Q3; B7's scripts/gen-dts.py with MVP names) from
guest/mvp-guest.dts.in and the constants of src/mvp-layout.h, so that no DTB
can drift from the monitor's guest window.

  gen-dts.py --layout H --template T [--guest G] [--variant V] [--output DTS]
  gen-dts.py --layout H --template T --self-test [--plan P] [--b6-plan P]
  gen-dts.py --layout H --query NAME

beryllium-cheri: --guest-flavour linux|cheri-linux (default linux; the
CHERI platform branch's, planning/cheri-platform.md) names the guest
flavour: the CHERI Linux guest's DTBs (tools/build-guest-cheri.sh) also
name CHERI v0.9.3's Zcherihybrid and Zcheripurecap after svade, and its
self-test expects them. That flavour alone also has the variant cap-store,
te-poc's DTB with " rdinit=/init-cap-store" before the "--", G0's, for
te-poc's cap-store image (planning/cheri-enforcement-plan.md, CE-4), the
last of its DTBS and its dtbs query.

Every value comes from a `#define BE_MVP_<NAME> BE_MVP_C(<literal>)` line of
the layout header: the window (BE_MVP_GUEST_GPA, BE_MVP_GUEST_BYTES), the
timebase (BE_MVP_TIMEBASE_HZ), the DTB size for dtc -S (BE_MVP_DTB_BYTES),
the domain count (BE_MVP_DOMAINS, one guest per domain), and, for the
reference boot, the kernel's GPA and the 2 MiB leaf. Each guest window has
the same guest-physical layout, so G0's and G1's DTBs differ only in
bootargs: B6's bootargs, then `-- be.guest=<g>`, which Linux hands to /init
as an argument. Each guest's hart is 0 in its DTB, whatever physical hart
runs its domain. For a role in an M1 scenario (planning/mvp-m1-plan.md,
Scenarios and the harness), role_arguments() renders the init's further
arguments after be.guest=<g>: be.role=, be.channel=, and be.deny=, which
tools/gen-scenario.py requires of a be-mvp-scenario-v2 domain's bootargs;
for an M2 role (planning/mvp-m2-plan.md, Guest software), page_arguments()
renders be.role=, be.pages= (each page's GPA), and be.deny=, which it
requires of a be-mvp-scenario-v3 domain's.

Variants of one guest's DTB, each exactly one change from that guest's
`base` (all but `base`, `te-poc`, and `anchor` are QEMU-only test inputs):
  base       the guest's DTB, for QEMU and the board
  init-exit  " rdinit=/init-exit" before the "--"
  rdcycle    " rdinit=/init-rdcycle" before the "--"
  sbi-time   "sstc" leaves riscv,isa-extensions
  reference  the memory node starts at the kernel's GPA, 0x8020_0000, past
             QEMU's OpenSBI at 0x8000_0000, for the reference boot under
             plain OpenSBI
  te-poc     the te-poc scenario's DTB, for QEMU and the board
             (planning/mvp-m1-plan.md, "Scenarios and the harness"): the
             guest's role arguments after `be.guest=<g>`, TE_POC_ROLES'
             role and denied accesses with the channel page's GPA
             (BE_MVP_CHANNEL_GPA), which scenarios/te-poc/scenario.json's
             bootargs must equal (tools/check-image.py compares them)
  anchor     the anchor scenario's DTB, for QEMU and the board
             (planning/mvp-m2-plan.md, "Scenarios and the harness"): the
             guest's role arguments after `be.guest=<g>`, ANCHOR_ROLES'
             role and denied accesses with Q1's three pages' GPAs, which
             scenarios/anchor/scenario.json's bootargs must equal
  shell      M7's shell (planning/mvp-m7-plan.md, Q4; M7-4): the guest's
             base DTB with " rdinit=/init-shell" before the "--", for
             two-guests' shell variant
  te-poc-shell, anchor-shell
             te-poc's and anchor's DTB with that one change, for their
             shell variants (anchor's G0 alone: its protected domain keeps
             its role, Q27)
  hostile    " rdinit=/init-hostile" before the "--" (M7-4, D-4): G0's,
             for two-guests' QEMU-only hostile variant
  io-service the io-service scenario's DTBs (planning/mvp-m15-design.md,
             4.3), the plain guest's alone: the served VS domain's is its
             base DTB with " be.role=served be.pages=<request>,<response>"
             after be.guest=<g>; the I/O service VS domain's
             (BE_MVP_UNIT_OWNER_DOMAIN) renders guest/mvp-guest-io.dts.in,
             read beside --template, with "ssaia" after svade, the
             service's arguments, and its interrupt file's node and its
             PCI host's node at the GPAs of src/mvp-unit-layout.h, read
             beside --layout (io_nodes()); a rule of its own replaces the
             one-change rule for it (io_tree_check())
  io-raw     the I/O service VS domain's tree for io-service's test images
             that drive the function from user space: its base DTB with
             the memory node from the kernel's GPA to the window's end, and
             the service's arguments
  restart    the restart scenario's DTBs (planning/mvp-m18-design.md,
             4.13), the plain guest's alone: anchor's role arguments
             without the secret page (RESTART_ROLES, Q1's pages 0 and 1),
             then be.steps=, each VS domain's chain from
             scenarios/restart/steps.json beside tools/ (restart_steps())

DTBS names the DTBs that tools/build-guest.sh makes: both guests' base,
sbi-time, reference, te-poc, anchor, shell, and te-poc-shell DTBs, G1's
init-exit, and G0's rdcycle, anchor-shell, and hostile, as the plans' QEMU
scenarios and images use them. io-service's DTBs are FLAVOUR_DTBS["linux"]'s,
never DTBS's, so that the CHERI Linux guest's list, and every byte of its
DTBs, stay as they are. Every DTB's bootargs fit Linux's command line
(COMMAND_LINE_BYTES, with its NUL).

Queries (for guest.mk, build-guest.sh, and the reference boot): dtb-bytes
(decimal); dtbs (one `NAME GUEST VARIANT` line per DTB); and
reference-kernel, reference-dtb, and reference-size (hexadecimal): the
reference boot loads the kernel at the start of the reference memory node,
which is the window's size, and the DTB at the start of its last 2 MiB, as
the MVP places each DTB in its window.

--self-test renders every DTB and requires each variant to differ from its
guest's `base` in exactly its one change, and G0's base to differ from G1's
in the guest digit alone. Each base DTS must match, token for token, the DTS
block of the accepted B6 plan (--b6-plan, default planning/k3-b6-plan.md)
with the MVP model, compatible, and bootargs, which the accepted MVP M0 plan
(--plan, default planning/mvp-m0-plan.md) must state. It also ties
guest/mvp-guest-id.h to BE_MVP_DOMAINS and checks the layout parser and the
renderer's refusals. For the plain guest it requires G0's io-service DTS to
differ from G0's base in its bootargs alone and G1's io-raw in its bootargs
and its memory node alone; G1's io-service DTS to pass io_tree_check(), on
a template that it makes from the base template with design 4.3's two nodes
and, where guest/mvp-guest-io.dts.in is beside --template (as it must be
once an io-service DTB is listed), on that file; and each refusal of the
unit layout's parser (with_unit()), of the rows, and of io_tree_check().
"""

import argparse
import json
import pathlib
import re
import string
import sys

BOOTARGS = "earlycon=sbi console=hvc0 panic=-1 oops=panic panic_on_warn=1"
GUEST_ARG = "be.guest="
# M7's shell and M7-4's hostile guest, each an rdinit= variant of the init
# (guest/mvp-init.c): the kernel option before the "--".
SHELL_ARG = " rdinit=/init-shell"
HOSTILE_ARG = " rdinit=/init-hostile"
# The init's roles and denied accesses (planning/mvp-m1-plan.md, Guest
# software).
ROLES = ("writer", "reader")
ACCESSES = ("load", "store")
# te-poc's roles (planning/mvp-m1-plan.md, Q3): G0 the writer, whose one
# denial loads from the page beside the channel page; G1 the reader, which
# stores into the channel page's last doubleword and then loads from M0's
# K3 probe GPA. Each GPA is the channel page's plus an offset, or absolute.
TE_POC_ROLES = {
    0: ("writer", (("load", "channel", 0x1000),)),
    1: ("reader", (("store", "channel", 0xff8), ("load", None, 0x90000000))),
}
# anchor's roles (planning/mvp-m2-plan.md, Q9 and Guest software): G0 the
# host, whose child stores into the response page's last doubleword, then
# loads from the secret page, from the protected window's HPA read as a
# GPA, and from the MVP region's base read as a GPA (the measurement's
# stand-in); G1 the protected domain, whose child stores into the request
# page's last doubleword. Each GPA is a page's plus an offset (Q1: page i
# is the channel page plus i 4 KiB pages), or a layout constant's.
PAGE_ROLES = ("host", "prot", "served", "service")
ANCHOR_PAGES, PAGE_BYTES = 3, 0x1000
ANCHOR_ROLES = {
    0: ("host", (("store", 1, 0xff8), ("load", 2, 0), ("load", "G1_HPA", 0),
                 ("load", "ANCHOR_DENIED_HPA", 0))),
    1: ("prot", (("store", 0, 0xff8),)),
}
MODEL = "Beryllium MVP guest"
COMPATIBLE = "beryllium,mvp-guest"
B6_MODEL = "Beryllium K3 B6 guest"
B6_COMPATIBLE = "beryllium,k3-b6-guest"
ISA_EXTENSIONS = ("i", "m", "a", "c", "zicsr", "zifencei", "zihintpause",
                  "zba", "zbb", "zbs", "sstc", "svade")
# beryllium-cheri: each guest flavour's further extensions, after svade
# (--guest-flavour): the CHERI Linux guest's DTBs also name CHERI v0.9.3's
# Zcherihybrid and Zcheripurecap, without which CHERI Alliance Linux never
# enables CHERI for user space (senvcfg.CRE; arch/riscv/kernel/
# cpufeature.c). main() selects the flavour.
FLAVOUR_EXTENSIONS = {"linux": (),
                      "cheri-linux": ("zcherihybrid", "zcheripurecap")}
FLAVOUR = "linux"
VARIANTS = ("base", "init-exit", "rdcycle", "sbi-time", "reference",
            "te-poc", "anchor", "shell", "te-poc-shell", "anchor-shell",
            "hostile")
DTBS = (
    ("mvp-guest-g0.dtb", 0, "base"),
    ("mvp-guest-g1.dtb", 1, "base"),
    ("mvp-guest-g1-init-exit.dtb", 1, "init-exit"),
    ("mvp-guest-g0-rdcycle.dtb", 0, "rdcycle"),
    ("mvp-guest-g0-sbi-time.dtb", 0, "sbi-time"),
    ("mvp-guest-g1-sbi-time.dtb", 1, "sbi-time"),
    ("mvp-guest-g0-reference.dtb", 0, "reference"),
    ("mvp-guest-g1-reference.dtb", 1, "reference"),
    ("mvp-guest-g0-te-poc.dtb", 0, "te-poc"),
    ("mvp-guest-g1-te-poc.dtb", 1, "te-poc"),
    ("mvp-guest-g0-anchor.dtb", 0, "anchor"),
    ("mvp-guest-g1-anchor.dtb", 1, "anchor"),
    ("mvp-guest-g0-shell.dtb", 0, "shell"),
    ("mvp-guest-g1-shell.dtb", 1, "shell"),
    ("mvp-guest-g0-te-poc-shell.dtb", 0, "te-poc-shell"),
    ("mvp-guest-g1-te-poc-shell.dtb", 1, "te-poc-shell"),
    ("mvp-guest-g0-anchor-shell.dtb", 0, "anchor-shell"),
    ("mvp-guest-g0-hostile.dtb", 0, "hostile"),
)
# beryllium-cheri: each guest flavour's own DTBs, after DTBS
# (select_flavour()): the CHERI Linux guest's cap-store, te-poc's G0 with
# rdinit=/init-cap-store, a link to /init, whose init loads the
# capability-store module before its pattern write (planning/
# cheri-enforcement-plan.md, CE-4).
CAP_STORE_ARG = " rdinit=/init-cap-store"
FLAVOUR_DTBS = {"linux": (("mvp-guest-g0-io-service.dtb", 0, "io-service"),
                          ("mvp-guest-g1-io-service.dtb", 1, "io-service"),
                          ("mvp-guest-g1-io-raw.dtb", 1, "io-raw"),
                          ("mvp-guest-g0-remap.dtb", 0, "remap"),
                          ("mvp-guest-g1-remap.dtb", 1, "remap"),
                          ("mvp-guest-g0-restart.dtb", 0, "restart"),
                          ("mvp-guest-g1-restart.dtb", 1, "restart")),
                "cheri-linux": (("mvp-guest-g0-cap-store.dtb", 0,
                                 "cap-store"),)}
# io-service (planning/mvp-m15-design.md, 4.3): its variants, the plain
# guest's alone, whose DTBs are FLAVOUR_DTBS["linux"]'s; its roles, the
# served VS domain's and the I/O service VS domain's
# (BE_MVP_UNIT_OWNER_DOMAIN), each with the request and response pages and
# no denied access; the I/O service VS domain's template, read beside
# --template; and io-service's layout header, read beside --layout
# (with_unit()).
IO_VARIANTS = ("io-service", "io-raw")
IO_ROLES, IO_PAGES = PAGE_ROLES[2:], 2
IO_TEMPLATE = "mvp-guest-io.dts.in"
UNIT_LAYOUT = "mvp-unit-layout.h"
UNIT_REQUIRED = ("UNIT_OWNER_DOMAIN", "UNIT_CONFIG_GPA", "UNIT_CONFIG_BYTES",
                 "UNIT_BAR_GPA", "UNIT_BAR_BYTES", "UNIT_FILE_GPA",
                 "UNIT_FILE_BYTES")
# Bus 0's configuration space under ECAM (32 devices of 8 functions, 4 KiB
# each); the first cell of a PCI ranges entry in 32-bit memory space, where
# BAR0's window lies, at one address on both sides; the I/O service VS
# domain's further extension, after svade; the interrupt identities that its
# tree gives Linux (design 4.3: those above are the monitor's); and Linux's
# COMMAND_LINE_SIZE on RISC-V, its NUL included.
ECAM_BUS_BYTES, PCI_MEMORY_32 = 0x100000, 0x2000000
IO_ISA, IO_NUM_IDS, COMMAND_LINE_BYTES = "ssaia", 191, 2048
# remap (planning/mvp-m16-design.md, 4.10): its variant, the plain
# guest's alone; each VS domain's role and count of changes of regime,
# which tools/gen-scenario.py derives from the scenario file and requires;
# and the variant's pace (guest ms) and limit (guest s). At a pace of 100
# ms the writer's denials in state B, two records and two lines of about
# 230 bytes a round, take 40 % of a 115,200-baud console; at 20 ms they
# took twice what it carries, and hart 0's drain never ended.
REMAP_VARIANTS = ("remap",)
REMAP_ROLES = {0: ("remap-writer", 0x4), 1: ("remap-reader", 0x2)}
REMAP_PACE, REMAP_LIMIT = 0x64, 0x3c
# restart (planning/mvp-m18-design.md, 4.13): its variant, the plain
# guest's alone; each VS domain's role and denied accesses, anchor's
# without the secret page; and the chain, scenarios/restart/steps.json
# (be-mvp-restart-steps-v1), whose form restart_steps() checks: each VS
# domain's be.steps, VS domain 0's one list.
RESTART_VARIANTS, RESTART_PAGES = ("restart",), 2
RESTART_ROLES = {
    0: ("restart-host", (("store", 1, 0xff8), ("load", "G1_HPA", 0),
                         ("load", "ANCHOR_DENIED_HPA", 0))),
    1: ("restart-prot", (("store", 0, 0xff8),)),
}
STEPS = pathlib.Path(__file__).resolve().parents[1] / "scenarios" / \
    "restart" / "steps.json"
STEPS_KEYS = {"spdx", "copyright", "schema", "purpose", "steps"}
STEPS_SCHEMA = "be-mvp-restart-steps-v1"
STEPS_TEXT = r"[0-9A-Za-z:=,/-]{1,1536}"
# Each flavour's variants beyond the shared ones (select_flavour()).
FLAVOUR_VARIANTS = {"linux": IO_VARIANTS + REMAP_VARIANTS + RESTART_VARIANTS,
                    "cheri-linux": ("cap-store",)}
# The self-test's own template for the I/O service VS domain's tree
# (io_fixture()): design 4.3's two nodes, at the root's end.
IO_FIXTURE_NODES = """
	imsics: interrupt-controller@${IMSIC_UNIT} {
		compatible = "riscv,imsics";
		reg = <${IMSIC_REG}>;
		interrupts-extended = <&cpu0_intc 9>;
		interrupt-controller;
		#interrupt-cells = <0>;
		msi-controller;
		#msi-cells = <0>;
		riscv,num-ids = <191>;
	};

	pci@${PCI_UNIT} {
		compatible = "pci-host-ecam-generic";
		device_type = "pci";
		reg = <${PCI_REG}>;
		bus-range = <0x0 0x0>;
		#address-cells = <3>;
		#size-cells = <2>;
		ranges = <${PCI_RANGES}>;
		msi-parent = <&imsics>;
		linux,pci-probe-only = <1>;
	};
"""
BASE_VARIANTS, BASE_DTBS = VARIANTS, DTBS
REQUIRED = ("DOMAINS", "GUEST_GPA", "GUEST_BYTES", "TIMEBASE_HZ",
            "DTB_BYTES", "KERNEL_GPA", "KERNEL_TEXT_OFFSET",
            "GUEST_LEAF_BYTES")
DEFINE = re.compile(r"^#define\s+BE_MVP_([A-Z0-9_]+)\s+"
                    r"BE_MVP_C\(\s*(0x[0-9a-fA-F]+|[0-9]+)\s*\)\s*$")
GUEST_IDS = re.compile(r"^#define\s+MVP_GUEST_IDS\s+([0-9]+)\s*$", re.M)
U32 = 0xffffffff
U64 = 0xffffffffffffffff


class LayoutError(Exception):
    """The layout header lacks a value or holds an inconsistent one."""


def parse_layout(text):
    """Return {NAME: value} for every BE_MVP_C() define, checked."""
    layout = {}
    for line in text.splitlines():
        match = DEFINE.match(line)
        if not match:
            continue
        name, literal = match.groups()
        if name in layout:
            raise LayoutError(f"BE_MVP_{name} is defined twice")
        layout[name] = int(literal, 0)
    for name in REQUIRED:
        if name not in layout:
            raise LayoutError(f"BE_MVP_{name} is missing")
        if not 0 < layout[name] <= U64:
            raise LayoutError(f"BE_MVP_{name} is out of range")
    if layout["DOMAINS"] != 2:
        raise LayoutError("BE_MVP_DOMAINS is not 2 (G0 and G1)")
    leaf = layout["GUEST_LEAF_BYTES"]
    if layout["GUEST_GPA"] + layout["KERNEL_TEXT_OFFSET"] != layout["KERNEL_GPA"]:
        raise LayoutError("BE_MVP_KERNEL_GPA is not the window plus "
                          "text_offset")
    for name in ("GUEST_GPA", "GUEST_BYTES", "KERNEL_GPA"):
        if layout[name] % leaf:
            raise LayoutError(f"BE_MVP_{name} is not 2 MiB aligned")
    if layout["GUEST_BYTES"] <= layout["KERNEL_TEXT_OFFSET"] + leaf:
        raise LayoutError("BE_MVP_GUEST_BYTES leaves no room for the kernel")
    if layout["TIMEBASE_HZ"] > U32 or layout["DTB_BYTES"] % 8:
        raise LayoutError("BE_MVP_TIMEBASE_HZ or BE_MVP_DTB_BYTES is "
                          "unusable")
    return layout


def with_unit(layout, text):
    """LAYOUT with the UNIT_ constants of src/mvp-unit-layout.h (TEXT),
    checked: the I/O service VS domain a guest; the configuration window
    bus 0's 1 MiB, the interrupt file one page, and BAR0's window in 32-bit
    memory space, each aligned to its size, a power of two, and none over
    another, the guest window, or the request and response pages."""
    unit = {}
    for line in text.splitlines():
        match = DEFINE.match(line)
        if match and match.group(1).startswith("UNIT_"):
            if match.group(1) in unit or match.group(1) in layout:
                raise LayoutError(f"BE_MVP_{match.group(1)} is defined twice")
            unit[match.group(1)] = int(match.group(2), 0)
    for name in UNIT_REQUIRED + ("CHANNEL_GPA",):
        if name not in unit and name not in layout:
            raise LayoutError(f"BE_MVP_{name} is missing")
    if unit["UNIT_OWNER_DOMAIN"] not in range(layout["DOMAINS"]):
        raise LayoutError("BE_MVP_UNIT_OWNER_DOMAIN is not a guest")
    if (unit["UNIT_CONFIG_BYTES"] != ECAM_BUS_BYTES or
            unit["UNIT_FILE_BYTES"] != PAGE_BYTES):
        raise LayoutError("the configuration window is not bus 0's, or the "
                          "interrupt file not one page")
    taken = [(layout["GUEST_GPA"], layout["GUEST_BYTES"]),
             (layout["CHANNEL_GPA"], IO_PAGES * PAGE_BYTES)]
    for name in ("CONFIG", "BAR", "FILE"):
        base, size = unit[f"UNIT_{name}_GPA"], unit[f"UNIT_{name}_BYTES"]
        if not size or size & (size - 1) or base % size:
            raise LayoutError(f"BE_MVP_UNIT_{name}_GPA is not aligned to its "
                              "size, a power of two")
        if any(base < start + length and start < base + size
               for start, length in taken):
            raise LayoutError(f"BE_MVP_UNIT_{name}_GPA meets another extent")
        taken.append((base, size))
    if unit["UNIT_BAR_GPA"] + unit["UNIT_BAR_BYTES"] > 1 << 32:
        raise LayoutError("BAR0's window is not in 32-bit memory space")
    return {**layout, **unit}


def unit_text(layout_path):
    """src/mvp-unit-layout.h's text, beside the layout header."""
    return pathlib.Path(layout_path).with_name(UNIT_LAYOUT).read_text(
        encoding="ascii")


def reference_memory(layout):
    """The reference node: the window's size, starting at the kernel."""
    return layout["KERNEL_GPA"], layout["GUEST_BYTES"]


def select_flavour(flavour):
    """beryllium-cheri: FLAVOUR's rules: its extensions, and its own
    variants and DTBs after the others (FLAVOUR_VARIANTS, FLAVOUR_DTBS)."""
    global FLAVOUR, VARIANTS, DTBS
    FLAVOUR = flavour
    VARIANTS = BASE_VARIANTS + FLAVOUR_VARIANTS[flavour]
    DTBS = BASE_DTBS + FLAVOUR_DTBS[flavour]


# The default flavour's lists, for a tool that loads this file as a module
# and selects no flavour (tools/guest-pins.py).
select_flavour(FLAVOUR)


def rows_check(base_dtbs, flavour_dtbs, flavour_variants):
    """Refuse a shared DTB of a flavour's variant, a flavour's DTB of a
    variant that is not that flavour's, and io-service's, remap's, and
    restart's variants given to any guest but the plain one."""
    for name, _, variant in base_dtbs:
        if variant not in BASE_VARIANTS:
            raise ValueError(f"{name} is shared, but {variant} is not")
    for flavour, rows in flavour_dtbs.items():
        for name, _, variant in rows:
            if variant not in flavour_variants[flavour]:
                raise ValueError(f"{name}: {variant} is not {flavour}'s")
    if any(set(IO_VARIANTS) & set(variants) for flavour, variants in
           flavour_variants.items() if flavour != "linux"):
        raise ValueError("io-service's variants are the plain guest's alone")
    if any(set(REMAP_VARIANTS) & set(variants) for flavour, variants in
           flavour_variants.items() if flavour != "linux"):
        raise ValueError("remap's variant is the plain guest's alone")
    if any(set(RESTART_VARIANTS) & set(variants) for flavour, variants in
           flavour_variants.items() if flavour != "linux"):
        raise ValueError("restart's variant is the plain guest's alone")


def query(layout, name):
    base, size = reference_memory(layout)
    if name == "dtb-bytes":
        return str(layout["DTB_BYTES"])
    if name == "dtbs":
        return "\n".join(f"{dtb} {guest} {variant}"
                         for dtb, guest, variant in DTBS)
    if name == "reference-kernel":
        return f"{base:#x}"
    if name == "reference-dtb":
        return f"{base + size - layout['GUEST_LEAF_BYTES']:#x}"
    if name == "reference-size":
        return f"{size:#x}"
    raise ValueError(f"unknown query {name!r}")


def guest_bootargs(guest, extra="", init=""):
    """B6's bootargs, any option for the kernel, then init's arguments."""
    return f"{BOOTARGS}{extra} -- {GUEST_ARG}{guest}{init}"


def role_arguments(role, channel, deny):
    """The init's arguments after be.guest=<g> for a role (planning/
    mvp-m1-plan.md, Scenarios and the harness): be.role=, be.channel= (the
    channel page's GPA), and be.deny=, each denied access as ACCESS@GPA in
    the order the init makes them, a load or a store (Q3: no fetch)."""
    if role not in ROLES:
        raise ValueError(f"unknown role {role!r}")
    return f" be.role={role} be.channel={channel:#x}" + deny_argument(deny)


def page_arguments(role, pages, deny, roles=PAGE_ROLES):
    """The init's arguments after be.guest=<g> for an M2 role (planning/
    mvp-m2-plan.md, Guest software), or one of ROLES: be.role=, be.pages=
    (each page's GPA, in the pages' order), and be.deny=, as
    role_arguments() writes it."""
    if role not in roles or not pages:
        raise ValueError(f"unknown role {role!r}, or no page")
    return (f" be.role={role} be.pages=" +
            ",".join(f"{gpa:#x}" for gpa in pages) + deny_argument(deny))


def deny_argument(deny):
    """be.deny=: each denied access as ACCESS@GPA, or nothing."""
    if any(access not in ACCESSES or not 0 <= gpa <= U64
           for access, gpa in deny):
        raise ValueError(f"a denied access in {deny!r} is not a load or a "
                         "store at a GPA")
    return (" be.deny=" + ",".join(f"{access}@{gpa:#x}"
                                   for access, gpa in deny) if deny else "")


def te_poc_arguments(layout, guest):
    """te-poc's init arguments for one guest (TE_POC_ROLES)."""
    if "CHANNEL_GPA" not in layout:
        raise LayoutError("BE_MVP_CHANNEL_GPA is missing")
    role, accesses = TE_POC_ROLES[guest]
    channel = layout["CHANNEL_GPA"]
    return role_arguments(role, channel, [
        (access, (channel if base == "channel" else 0) + offset)
        for access, base, offset in accesses])


def anchor_arguments(layout, guest, roles=ANCHOR_ROLES, count=ANCHOR_PAGES):
    """anchor's init arguments for one guest (ANCHOR_ROLES), with Q1's
    three pages from BE_MVP_CHANNEL_GPA; or ROLES' with Q1's first COUNT
    pages (restart_arguments())."""
    if "CHANNEL_GPA" not in layout:
        raise LayoutError("BE_MVP_CHANNEL_GPA is missing")
    role, accesses = roles[guest]
    pages = [layout["CHANNEL_GPA"] + index * PAGE_BYTES
             for index in range(count)]
    return page_arguments(role, pages, [
        (access, (pages[base] if isinstance(base, int) else layout[base]) +
         offset) for access, base, offset in accesses],
        [name for name, _ in roles.values()])


def restart_steps(text):
    """The chain (STEPS' TEXT): each VS domain's be.steps, refused unless
    the file has its keys and schema, VS domain 0's and 1's steps alone,
    each of the grammar's characters, at most 1,536 bytes, and VS domain
    0's one list (the guests and the judge parse the steps)."""
    chain = json.loads(text)
    if (not isinstance(chain, dict) or set(chain) != STEPS_KEYS or
            chain["schema"] != STEPS_SCHEMA or
            not isinstance(chain["steps"], dict) or
            set(chain["steps"]) != {"0", "1"} or any(
                not isinstance(steps, str) or
                re.fullmatch(STEPS_TEXT, steps) is None
                for steps in chain["steps"].values()) or
            "/" in chain["steps"]["0"]):
        raise ValueError(f"{STEPS.name} is not the chain's form")
    return chain["steps"]


def restart_arguments(layout, guest):
    """restart's init arguments for one guest (RESTART_ROLES), with Q1's
    request and response pages, then be.steps=, its chain's."""
    return (anchor_arguments(layout, guest, RESTART_ROLES, RESTART_PAGES) +
            " be.steps=" + restart_steps(STEPS.read_text(
                encoding="ascii"))[str(guest)])


def io_arguments(layout, guest):
    """io-service's init arguments for one guest (IO_ROLES): be.role=service
    for the I/O service VS domain, be.role=served for the other, each with
    be.pages=, the request and response pages from BE_MVP_CHANNEL_GPA."""
    if "CHANNEL_GPA" not in layout or "UNIT_OWNER_DOMAIN" not in layout:
        raise LayoutError("BE_MVP_CHANNEL_GPA or BE_MVP_UNIT_OWNER_DOMAIN "
                          "is missing")
    return page_arguments(IO_ROLES[guest == layout["UNIT_OWNER_DOMAIN"]],
                          [layout["CHANNEL_GPA"] + index * PAGE_BYTES
                           for index in range(IO_PAGES)], [])


def remap_role_arguments(role, page, pace, changes, limit):
    """The init's arguments after be.guest=<g> for a remap role
    (planning/mvp-m16-design.md, 4.10): be.role=, be.page= (the one
    declared page's GPA), be.pace=, be.changes=, and be.limit=, in
    mvp-guest-id.h's GPA form, each within the guest's range."""
    if (role not in (name for name, _ in REMAP_ROLES.values()) or not
            0 < page <= U64 or page % PAGE_BYTES or not 0 <= pace <= 0x3e8
            or not 1 <= changes <= 0x20 or not 1 <= limit <= 0x258):
        raise ValueError(f"remap arguments {role, page, pace, changes, limit}"
                         " are not a role, a page, and the guest's ranges")
    return (f" be.role={role} be.page={page:#x} be.pace={pace:#x} "
            f"be.changes={changes:#x} be.limit={limit:#x}")


def remap_arguments(layout, guest):
    """remap's init arguments for one guest (REMAP_ROLES), its page
    BE_MVP_CHANNEL_GPA, with the variant's pace and limit."""
    role, changes = REMAP_ROLES[guest]
    return remap_role_arguments(role, layout["CHANNEL_GPA"], REMAP_PACE,
                                changes, REMAP_LIMIT)


def reg_cells(base, size):
    """A reg entry's cells: two for the address, two for the size."""
    return (f"{base >> 32:#x} {base & U32:#x} "
            f"{size >> 32:#x} {size & U32:#x}")


def io_nodes(layout):
    """The I/O service VS domain's two nodes' values (design 4.3, 4.6,
    4.7): its interrupt file's page; the PCI host's configuration window;
    and its one range, BAR0's window, at BAR0's GPA on both sides."""
    if any(name not in layout for name in UNIT_REQUIRED):
        raise LayoutError("src/mvp-unit-layout.h's constants are missing")
    file, config, bar = (layout[f"UNIT_{name}_GPA"]
                         for name in ("FILE", "CONFIG", "BAR"))
    return {
        "IMSIC_UNIT": f"{file:x}",
        "IMSIC_REG": reg_cells(file, layout["UNIT_FILE_BYTES"]),
        "PCI_UNIT": f"{config:x}",
        "PCI_REG": reg_cells(config, layout["UNIT_CONFIG_BYTES"]),
        "PCI_RANGES": (f"{PCI_MEMORY_32:#x} {bar >> 32:#x} {bar & U32:#x} " +
                       reg_cells(bar, layout["UNIT_BAR_BYTES"])),
    }


def command_line(bootargs):
    """BOOTARGS, refused unless Linux's command line holds them."""
    if len(bootargs.encode("ascii")) >= COMMAND_LINE_BYTES:
        raise ValueError(f"bootargs of {len(bootargs)} bytes exceed Linux's "
                         "command line")
    return bootargs


def values(layout, guest, variant):
    """The template values of one guest's variant: its base plus one change
    (io-service's variants: their changes, the module's docstring)."""
    if variant not in VARIANTS:
        raise ValueError(f"unknown variant {variant!r}")
    if guest not in range(layout["DOMAINS"]):
        raise ValueError(f"unknown guest {guest!r}")
    bootargs = guest_bootargs(guest)
    isa = list(ISA_EXTENSIONS) + list(FLAVOUR_EXTENSIONS[FLAVOUR])
    base, size = layout["GUEST_GPA"], layout["GUEST_BYTES"]
    nodes = {}
    if variant == "init-exit":
        bootargs = guest_bootargs(guest, " rdinit=/init-exit")
    elif variant == "rdcycle":
        bootargs = guest_bootargs(guest, " rdinit=/init-rdcycle")
    elif variant == "te-poc":
        bootargs = guest_bootargs(guest,
                                  init=te_poc_arguments(layout, guest))
    elif variant == "cap-store":
        bootargs = guest_bootargs(guest, CAP_STORE_ARG,
                                  te_poc_arguments(layout, guest))
    elif variant == "anchor":
        bootargs = guest_bootargs(guest,
                                  init=anchor_arguments(layout, guest))
    elif variant == "shell":
        bootargs = guest_bootargs(guest, SHELL_ARG)
    elif variant == "te-poc-shell":
        bootargs = guest_bootargs(guest, SHELL_ARG,
                                  te_poc_arguments(layout, guest))
    elif variant == "anchor-shell":
        bootargs = guest_bootargs(guest, SHELL_ARG,
                                  anchor_arguments(layout, guest))
    elif variant == "hostile":
        bootargs = guest_bootargs(guest, HOSTILE_ARG)
    elif variant == "sbi-time":
        isa.remove("sstc")
    elif variant == "reference":
        base, size = reference_memory(layout)
    elif variant in REMAP_VARIANTS:
        bootargs = guest_bootargs(guest, init=remap_arguments(layout, guest))
    elif variant in RESTART_VARIANTS:
        bootargs = guest_bootargs(guest,
                                  init=restart_arguments(layout, guest))
    elif variant in IO_VARIANTS:
        bootargs = guest_bootargs(guest, init=io_arguments(layout, guest))
        service = guest == layout["UNIT_OWNER_DOMAIN"]
        if variant == "io-raw" and not service:
            raise ValueError("io-raw is the I/O service VS domain's alone")
        if variant == "io-raw":
            base = layout["KERNEL_GPA"]
            size = layout["GUEST_GPA"] + layout["GUEST_BYTES"] - base
        elif service:
            isa.insert(isa.index("svade") + 1, IO_ISA)
            nodes = io_nodes(layout)
    if base + size > U64 + 1:
        raise ValueError("the memory node wraps")
    return {
        "BOOTARGS": command_line(bootargs),
        "TIMEBASE_HZ": str(layout["TIMEBASE_HZ"]),
        "ISA_EXTENSIONS": ", ".join(f'"{name}"' for name in isa),
        "MEMORY_UNIT": f"{base:x}",
        "MEMORY_REG": reg_cells(base, size),
        **nodes,
    }


def render(template, layout, guest, variant):
    """The DTS text; every ${NAME} must be known, and every value used."""
    filled = values(layout, guest, variant)
    names = {match.group("named") or match.group("braced")
             for match in string.Template.pattern.finditer(template)
             if match.group("named") or match.group("braced")}
    if names != set(filled):
        raise ValueError("template placeholders "
                         f"{sorted(names)} differ from {sorted(filled)}")
    return string.Template(template).substitute(filled)


# ------------------------------------------------------------- self-test
TOKEN = re.compile(r'"[^"]*"|[<>{};,=]|[^\s<>{};,="]+')


def dts_tokens(text):
    """DTS tokens without comments, the /dts-v1/ tag, or layout."""
    text = re.sub(r"/\*.*?\*/", " ", text, flags=re.S)
    text = re.sub(r"//[^\n]*", " ", text)
    text = text.replace("/dts-v1/;", " ")
    return TOKEN.findall(text)


def plan_dts(plan_text):
    blocks = re.findall(r"^```dts\n(.*?)^```", plan_text, flags=re.S | re.M)
    if len(blocks) != 1:
        raise ValueError(f"the plan has {len(blocks)} dts blocks, not 1")
    return blocks[0]


def replace_once(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f"{old!r} occurs {text.count(old)} times, not once")
    return text.replace(old, new)


def flavour_isa_tail():
    """beryllium-cheri: svade and the flavour's further extensions, as the
    DTS's riscv,isa-extensions list ends."""
    return ", ".join(f'"{name}"' for name in
                     ("svade",) + FLAVOUR_EXTENSIONS[FLAVOUR]) + ";"


def mvp_plan_dts(b6_plan_text, guest):
    """B6's accepted DTS with the MVP model, compatible, and bootargs, and
    (beryllium-cheri) the flavour's further extensions after svade."""
    text = plan_dts(b6_plan_text)
    text = replace_once(text, f'"{B6_COMPATIBLE}"', f'"{COMPATIBLE}"')
    text = replace_once(text, f'"{B6_MODEL}"', f'"{MODEL}"')
    if FLAVOUR_EXTENSIONS[FLAVOUR]:
        text = replace_once(text, '"svade";', flavour_isa_tail())
    return replace_once(text, f'"{BOOTARGS}"', f'"{guest_bootargs(guest)}"')


def changed_lines(base, other):
    left, right = base.splitlines(), other.splitlines()
    if len(left) != len(right):
        return None
    return [(a, b) for a, b in zip(left, right) if a != b]


def take_node(tokens, name):
    """TOKENS without the one node NAME, which holds properties alone: its
    label or None, {property: its value's tokens}, and the other tokens."""
    starts = [index for index in range(len(tokens) - 1)
              if tokens[index] == name and tokens[index + 1] == "{"]
    if len(starts) != 1:
        raise ValueError(f"node {name} occurs {len(starts)} times, not once")
    start = starts[0]
    first = start - 1 if start and tokens[start - 1].endswith(":") else start
    end = tokens.index("}", start)
    if tokens[end + 1:end + 2] != [";"] or "{" in tokens[start + 2:end]:
        raise ValueError(f"node {name} is not one node of properties")
    props, words = {}, []
    for token in tokens[start + 2:end]:
        if token != ";":
            words.append(token)
            continue
        split = words.index("=") if "=" in words else len(words)
        key = "".join(words[:split])
        if not key or key in props:
            raise ValueError(f"node {name}: a property is empty or repeated")
        props[key] = words[split + 1:]
        words = []
    if words:
        raise ValueError(f"node {name}: a property lacks its ';'")
    return (tokens[first][:-1] if first < start else None, props,
            tokens[:first] + tokens[end + 2:])


def io_tree_check(rendered, base, layout):
    """Refuse the I/O service VS domain's tree RENDERED unless it holds
    design 4.3's two nodes, once each, with io_nodes()' values: the
    interrupt file's, its parent the hart's external interrupt, with 191
    identities; the PCI host's, with that file as its msi-parent, Linux
    kept to BAR0 as placed (linux,pci-probe-only), and no iommu-map or
    interrupt-map (the guest's device addresses are its guest physical
    ones, 4.5; the function's wire is the monitor's route, 4.6); and, with
    the two nodes and the hart controller's label taken out, the tokens of
    its guest's base tree BASE with ssaia after svade and the service's
    bootargs."""
    nodes = io_nodes(layout)
    file_label, imsic, rest = take_node(
        dts_tokens(rendered), f"interrupt-controller@{nodes['IMSIC_UNIT']}")
    _, pci, rest = take_node(rest, f"pci@{nodes['PCI_UNIT']}")
    labels = [index for index, token in enumerate(rest) if token.endswith(":")]
    if (len(labels) != 1 or rest[labels[0] + 1:labels[0] + 3] !=
            ["interrupt-controller", "{"]):
        raise ValueError("the hart's interrupt controller is not the one "
                         "label")
    hart = rest.pop(labels[0])[:-1]

    def cells(props, key):
        value = props.get(key, [])
        if value[:1] != ["<"] or value[-1:] != [">"]:
            raise ValueError(f"the I/O service tree's {key} is not one cell "
                             "list")
        return [word if word.startswith("&") else int(word, 0)
                for word in value[1:-1]]

    def ints(text):
        return [int(word, 0) for word in text.split()]
    for what, good in (
            ("interrupt file", imsic.get("compatible") == ['"riscv,imsics"']
             and imsic.get("msi-controller") == [] and
             cells(imsic, "reg") == ints(nodes["IMSIC_REG"]) and
             cells(imsic, "interrupts-extended") == [f"&{hart}", 9] and
             cells(imsic, "riscv,num-ids") == [IO_NUM_IDS]),
            ("PCI host", pci.get("compatible") == ['"pci-host-ecam-generic"']
             and pci.get("device_type") == ['"pci"'] and
             cells(pci, "reg") == ints(nodes["PCI_REG"]) and
             cells(pci, "ranges") == ints(nodes["PCI_RANGES"]) and
             cells(pci, "msi-parent") == [f"&{file_label}"] and
             cells(pci, "linux,pci-probe-only") == [1] and
             not {"iommu-map", "interrupt-map"} & set(pci))):
        if not good:
            raise ValueError(f"the I/O service tree's {what} node differs")
    want = dts_tokens(base)
    bootargs = '"' + guest_bootargs(layout["UNIT_OWNER_DOMAIN"]) + '"'
    if want.count(bootargs) != 1 or want.count('"svade"') != 1:
        raise ValueError("the base tree's bootargs or svade is not once")
    want[want.index(bootargs)] = '"' + values(
        layout, layout["UNIT_OWNER_DOMAIN"], "io-service")["BOOTARGS"] + '"'
    index = want.index('"svade"') + 1
    want[index:index] = [",", f'"{IO_ISA}"']
    if rest != want:
        raise ValueError("the I/O service tree differs from its base tree "
                         "beyond ssaia, its bootargs, and its two nodes")


def io_fixture(template):
    """The self-test's own template for the I/O service VS domain's tree:
    the base template with the hart's controller labelled and design 4.3's
    two nodes at the root's end (IO_FIXTURE_NODES)."""
    text = replace_once(template, "\tinterrupt-controller {",
                        "\tcpu0_intc: interrupt-controller {")
    end = text.rindex("};")
    return text[:end] + IO_FIXTURE_NODES + text[end:]


# Misbehaving inputs for io_self_test(): the unit layout with one constant
# removed (None), set twice (the value "twice"), or set to a value; and
# the fixture's I/O service tree with one text replaced by another.
UNIT_REFUSALS = (
    ("unit layout without the file's page", "UNIT_FILE_GPA", None),
    ("unit constant twice", "UNIT_BAR_GPA", "twice"),
    ("I/O service VS domain not a guest", "UNIT_OWNER_DOMAIN", "2"),
    ("configuration window beyond bus 0", "UNIT_CONFIG_BYTES", "0x200000"),
    ("interrupt file of two pages", "UNIT_FILE_BYTES", "0x2000"),
    ("BAR0 off its size's alignment", "UNIT_BAR_GPA", "0x40001000"),
    ("BAR0 above 4 GiB", "UNIT_BAR_GPA", "0x100000000"),
    ("interrupt file in the guest window", "UNIT_FILE_GPA", "0x80001000"),
    ("interrupt file on the response page", "UNIT_FILE_GPA", "0x84001000"),
    ("BAR0 over the configuration window", "UNIT_BAR_GPA", "0x30000000"),
)
TREE_REFUSALS = (
    ("a base change", '"riscv,sv39"', '"riscv,sv48"'),
    ("no ssaia", ', "ssaia"', ""),
    ("the hart's controller unlabelled", "cpu0_intc: interrupt-", "interrupt-"),
    ("not riscv,imsics", '"riscv,imsics"', '"riscv,aplic"'),
    ("the file's page elsewhere", "<0x0 0x40010000 0x0 0x1000>",
     "<0x0 0x40011000 0x0 0x1000>"),
    ("another parent interrupt", "<&cpu0_intc 9>", "<&cpu0_intc 5>"),
    ("no msi-controller", "\t\tmsi-controller;\n", ""),
    ("the monitor's identities too", "<191>", "<255>"),
    ("not pci-host-ecam-generic", '"pci-host-ecam-generic"', '"pci-host"'),
    ("the configuration window elsewhere", "<0x0 0x30000000 0x0 0x100000>",
     "<0x0 0x30000000 0x0 0x200000>"),
    ("BAR0's range elsewhere", "0x0 0x40000000 0x0 0x4000>",
     "0x0 0x40000000 0x0 0x8000>"),
    ("msi-parent elsewhere", "<&imsics>", "<&cpu0_intc>"),
    ("no linux,pci-probe-only", "\t\tlinux,pci-probe-only = <1>;\n", ""),
    ("an iommu-map", "\t\tmsi-parent",
     "\t\tiommu-map = <0x0 &imsics 0x0 0x10000>;\n\t\tmsi-parent"),
    ("an interrupt-map", "\t\tmsi-parent",
     "\t\tinterrupt-map = <0x0>;\n\t\tmsi-parent"),
    ("a second PCI host", "\tpci@30000000 {",
     "\tpci@30000000 {\n\t};\n\tpci@30000000 {"),
)


def io_self_test(expect, template, io_template, layout_text, unit, bases):
    """The plain guest's io-service rules (the module's docstring): UNIT is
    src/mvp-unit-layout.h's text, IO_TEMPLATE guest/mvp-guest-io.dts.in's
    or None, and BASES each guest's base DTS."""
    plain = parse_layout(layout_text)
    layout = with_unit(plain, unit)
    service = layout["UNIT_OWNER_DOMAIN"]
    served = 1 - service
    pages = "be.pages=0x84000000,0x84001000"
    expect([io_arguments(layout, guest) for guest in (served, service)] ==
           [f" be.role=served {pages}", f" be.role=service {pages}"],
           "io-service's arguments are not its roles' with its two pages")
    expect(io_nodes(layout) == {
        "IMSIC_UNIT": "40010000", "IMSIC_REG": "0x0 0x40010000 0x0 0x1000",
        "PCI_UNIT": "30000000", "PCI_REG": "0x0 0x30000000 0x0 0x100000",
        "PCI_RANGES": "0x2000000 0x0 0x40000000 0x0 0x40000000 0x0 0x4000"},
        "the I/O service tree's values are not mvp-unit-layout.h's GPAs")
    kernel = layout["KERNEL_GPA"]
    size = layout["GUEST_GPA"] + layout["GUEST_BYTES"] - kernel
    expect((kernel, size) == (0x80200000, 0x3e00000), "io-raw's memory is "
           "not the window from the kernel's GPA, 62 MiB")
    for guest, variant, changes in (
            (served, "io-service", ["bootargs"]),
            (service, "io-raw", ["bootargs", f"memory@{kernel:x} {{",
                                 f"reg = <{reg_cells(kernel, size)}>;"])):
        bootargs = guest_bootargs(guest, init=io_arguments(layout, guest))
        changes[0] = f'bootargs = "{bootargs}";'
        got = changed_lines(bases[guest], render(template, layout, guest,
                                                 variant))
        expect(got is not None and [new.strip() for _, new in got] ==
               changes, f"G{guest}'s {variant} differs from its base in "
               f"{got!r}, not its changes")
    fixture = io_fixture(template)
    for name, text in (("the fixture", fixture), (IO_TEMPLATE, io_template)):
        if text is None:
            continue
        try:
            io_tree_check(render(text, layout, service, "io-service"),
                          bases[service], layout)
        except (LayoutError, ValueError) as error:
            expect(False, f"{name}: {error}")
        else:
            expect(True, name)
    listed = {(guest, variant) for _, guest, variant in DTBS
              if variant in IO_VARIANTS}
    expect(listed <= {(served, "io-service"), (service, "io-service"),
                      (service, "io-raw")} and
           (not listed or io_template is not None),
           f"io-service's DTBs {sorted(listed)} are not its three, or "
           f"{IO_TEMPLATE} is not beside the template")
    expect(command_line("x" * (COMMAND_LINE_BYTES - 1)) and
           "riscv,imsics" not in render(template, layout, service, "io-raw"),
           "a full command line is refused, or io-raw has an I/O node")

    def define(name, value):
        line = rf"(?m)^#define\s+BE_MVP_{name}\s+BE_MVP_C\([^)]*\)$"
        expect(len(re.findall(line, unit)) == 1,
               f"BE_MVP_{name} is not defined once")
        if value == "twice":
            return unit + f"#define BE_MVP_{name} BE_MVP_C(0x0)\n"
        return re.sub(line, "" if value is None else
                      f"#define BE_MVP_{name} BE_MVP_C({value})", unit)

    def mutate(old, new):
        good = render(fixture, layout, service, "io-service")
        expect(good.count(old) == 1, f"{old!r} is not once in the fixture")
        return good.replace(old, new)
    refusals = [(name, lambda text=define(constant, value):
                 with_unit(plain, text))
                for name, constant, value in UNIT_REFUSALS]
    refusals += [(f"the I/O service tree: {name}", lambda text=mutate(
        old, new): io_tree_check(text, bases[service], layout))
                 for name, old, new in TREE_REFUSALS]
    refusals += [
        ("io-service's DTB among the shared ones", lambda: rows_check(
            BASE_DTBS + (("mvp-guest-g1-io-service.dtb", 1, "io-service"),),
            FLAVOUR_DTBS, FLAVOUR_VARIANTS)),
        ("the CHERI guest's io-raw DTB", lambda: rows_check(
            BASE_DTBS, {**FLAVOUR_DTBS, "cheri-linux": FLAVOUR_DTBS[
                "cheri-linux"] + (("mvp-guest-g1-io-raw.dtb", 1, "io-raw"),)},
            FLAVOUR_VARIANTS)),
        ("io-service's variants for the CHERI guest", lambda: rows_check(
            BASE_DTBS, FLAVOUR_DTBS, {**FLAVOUR_VARIANTS, "cheri-linux":
                                      ("cap-store",) + IO_VARIANTS})),
        ("io-raw of the served VS domain", lambda: values(layout, served,
                                                         "io-raw")),
        ("io-service without its layout header", lambda: values(
            plain, service, "io-service")),
        ("the I/O service tree from the base template", lambda: render(
            template, layout, service, "io-service")),
        ("the served tree from the I/O service template", lambda: render(
            fixture, layout, served, "io-service")),
        ("bootargs beyond Linux's command line", lambda: command_line(
            "x" * COMMAND_LINE_BYTES)),
    ]
    for name, action in refusals:
        try:
            action()
        except (LayoutError, ValueError):
            expect(True, name)
        else:
            expect(False, f"{name} was not refused")


def self_test(template, layout_text, plan_text, b6_plan_text, id_header,
              unit=None, io_template=None):
    failures = []
    cases = 0

    def expect(condition, message):
        nonlocal cases
        cases += 1
        if not condition:
            failures.append(message)

    layout = parse_layout(layout_text)
    for statement in (f"Kernel command line: {guest_bootargs('<g>')}",
                      f'DT model "{MODEL}" and compatible "{COMPATIBLE}"'):
        expect(statement in plan_text, f"the MVP plan lacks {statement}")
    ids = GUEST_IDS.findall(id_header)
    expect(ids == [str(layout["DOMAINS"])],
           f"mvp-guest-id.h MVP_GUEST_IDS {ids} is not BE_MVP_DOMAINS")

    bases = {}
    for guest in range(layout["DOMAINS"]):
        base = bases[guest] = render(template, layout, guest, "base")
        expect(dts_tokens(base) == dts_tokens(mvp_plan_dts(b6_plan_text,
                                                           guest)),
               f"G{guest}: the base DTS differs from B6's with the MVP "
               "names")
        window = (f"<{layout['GUEST_GPA'] >> 32:#x} "
                  f"{layout['GUEST_GPA'] & U32:#x}")
        expect(window in base, f"G{guest}: the base memory node is not "
               "the window")
    changes = changed_lines(bases[0], bases[1])
    expect(changes is not None and len(changes) == 1 and
           [a.replace(f"{GUEST_ARG}0", f"{GUEST_ARG}1") for a, _ in changes]
           == [b for _, b in changes] and "bootargs" in changes[0][0],
           f"G0 and G1 differ beyond the guest digit: {changes!r}")

    ref_base, ref_size = reference_memory(layout)
    one_change = {
        "init-exit": [("bootargs", '"' + guest_bootargs(
            "{g}", " rdinit=/init-exit") + '";')],
        "rdcycle": [("bootargs", '"' + guest_bootargs(
            "{g}", " rdinit=/init-rdcycle") + '";')],
        "shell": [("bootargs", '"' + guest_bootargs("{g}", SHELL_ARG) +
                   '";')],
        "hostile": [("bootargs", '"' + guest_bootargs("{g}", HOSTILE_ARG) +
                     '";')],
        "sbi-time": [("riscv,isa-extensions",
                      '"zbs", ' + flavour_isa_tail())],
        "reference": [("memory@", f"memory@{ref_base:x} {{"),
                      ("reg", f"{ref_base & U32:#x} {ref_size >> 32:#x} "
                       f"{ref_size & U32:#x}>;")],
        # beryllium-cheri: the CHERI Linux guest's cap-store, G0's alone.
        "cap-store": [("bootargs", '"' + guest_bootargs(
            "{g}", CAP_STORE_ARG, te_poc_arguments(layout, 0)) + '";')],
    }
    names = [name for name, _, _ in DTBS]
    expect(len(set(names)) == len(names), "DTBS repeats a name")
    for guest in range(layout["DOMAINS"]):
        for variant in ("base", "sbi-time", "reference"):
            expect((guest, variant) in [(g, v) for _, g, v in DTBS],
                   f"DTBS lacks G{guest}'s {variant} DTB")
    for name, guest, variant in DTBS:
        expect(name == f"mvp-guest-g{guest}" +
               ("" if variant == "base" else f"-{variant}") + ".dtb",
               f"{name} is not named for G{guest}'s {variant}")
        if variant == "base" or variant in (IO_VARIANTS + REMAP_VARIANTS +
                                            RESTART_VARIANTS):
            continue
        rendered = render(template, layout, guest, variant)
        if variant in ("te-poc", "anchor", "te-poc-shell", "anchor-shell"):
            arguments = (te_poc_arguments if variant.startswith("te-poc")
                         else anchor_arguments)(layout, guest)
            expected = [("bootargs", '"' + guest_bootargs(
                guest, SHELL_ARG if variant.endswith("-shell") else "",
                arguments) + '";')]
        else:
            expected = [(key, ending.replace("{g}", str(guest)))
                        for key, ending in one_change[variant]]
        changes = changed_lines(bases[guest], rendered)
        expect(changes is not None and len(changes) == len(expected),
               f"{name}: {changes!r} is not exactly its one change")
        for (old, new), (key, ending) in zip(changes or [], expected):
            expect(key in old and key in new and new.rstrip().endswith(ending),
                   f"{name}: {new.strip()!r} does not end {ending!r}")
        if variant == "sbi-time":
            expect('"sstc"' in bases[guest] and '"sstc"' not in rendered,
                   f"{name} still names sstc")
        if variant in ("init-exit", "rdcycle", "shell", "te-poc-shell",
                       "anchor-shell", "hostile", "cap-store"):
            expect(rendered.index("rdinit=") < rendered.index(" -- "),
                   f"{name}: rdinit= is not a kernel option before --")
    dtb = int(query(layout, "reference-dtb"), 16)
    expect(query(layout, "reference-kernel") == f"{ref_base:#x}" and
           query(layout, "reference-size") == f"{ref_size:#x}" and
           ref_size == layout["GUEST_BYTES"] and
           ref_base < dtb < ref_base + ref_size and
           dtb % layout["GUEST_LEAF_BYTES"] == 0,
           "the reference DTB is not 2 MiB aligned inside its node")
    expect("DTB_GPA" in layout and
           dtb - ref_base == layout["DTB_GPA"] - layout["GUEST_GPA"],
           "the reference DTB is not placed as the MVP places each DTB")
    expect(query(layout, "dtbs").splitlines() ==
           [f"{name} {guest} {variant}" for name, guest, variant in DTBS],
           "the dtbs query is not DTBS")
    expect(guest_bootargs(1, init=role_arguments(
        "reader", 0x84000000, [("store", 0x84000ff8), ("load", 0x90000000)]))
           == f"{BOOTARGS} -- {GUEST_ARG}1 be.role=reader "
           "be.channel=0x84000000 be.deny=store@0x84000ff8,load@0x90000000",
           "the reader's init arguments are not the M1 plan's")
    for guest, arguments in ((0, " be.role=writer be.channel=0x84000000 "
                              "be.deny=load@0x84001000"),
                             (1, " be.role=reader be.channel=0x84000000 "
                              "be.deny=store@0x84000ff8,load@0x90000000")):
        expect(te_poc_arguments(layout, guest) == arguments,
               f"G{guest}'s te-poc arguments are not the M1 plan's")
    pages = "0x84000000,0x84001000,0x84002000"
    for guest, arguments in ((0, f" be.role=host be.pages={pages} "
                              "be.deny=store@0x84001ff8,load@0x84002000,"
                              "load@0x114000000,load@0x102064000"),
                             (1, f" be.role=prot be.pages={pages} "
                              "be.deny=store@0x84000ff8")):
        expect(anchor_arguments(layout, guest) == arguments,
               f"G{guest}'s anchor arguments are not the M2 plan's")
    # remap (planning/mvp-m16-design.md, 4.10): each guest's tree is its
    # base with its role's arguments, the plain guest's alone.
    for guest, role, changes in ((0, "writer", 4), (1, "reader", 2)):
        arguments = (f" be.role=remap-{role} be.page=0x84000000 be.pace=0x64 "
                     f"be.changes=0x{changes} be.limit=0x3c")
        expect(remap_arguments(layout, guest) == arguments,
               f"G{guest}'s remap arguments are not M16's")
        if FLAVOUR == "linux":
            changed = changed_lines(bases[guest], render(
                template, layout, guest, "remap"))
            expect(changed and len(changed) == 1 and changed[0][1].strip() ==
                   f'bootargs = "{guest_bootargs(guest, init=arguments)}";',
                   f"G{guest}'s remap tree is not its base with its arguments")
    # restart (planning/mvp-m18-design.md, 4.13): each guest's tree is its
    # base with its role's arguments and its chain, the plain guest's alone.
    chain = json.loads(STEPS.read_text(encoding="ascii"))
    for guest, arguments in (
            (0, " be.role=restart-host be.pages=0x84000000,0x84001000 "
             "be.deny=store@0x84001ff8,load@0x114000000,load@0x102064000"),
            (1, " be.role=restart-prot be.pages=0x84000000,0x84001000 "
             "be.deny=store@0x84000ff8")):
        arguments += f" be.steps={chain['steps'][str(guest)]}"
        expect(restart_arguments(layout, guest) == arguments,
               f"G{guest}'s restart arguments are not M18's")
        if FLAVOUR == "linux":
            changed = changed_lines(bases[guest], render(
                template, layout, guest, "restart"))
            expect(changed and len(changed) == 1 and changed[0][1].strip() ==
                   f'bootargs = "{guest_bootargs(guest, init=arguments)}";',
                   f"G{guest}'s restart tree is not its base with its "
                   "arguments")
    longest = {**chain, "steps": {"0": "E", "1": "E" * 1536}}
    expect(restart_steps(json.dumps(longest)) == longest["steps"],
           "1,536 bytes of steps are refused")

    refusals = [
        ("unknown variant", lambda: render(template, layout, 0, "nonesuch")),
        ("removed variant", lambda: render(template, layout, 0, "memory")),
        ("third guest", lambda: render(template, layout, 2, "base")),
        ("negative guest", lambda: render(template, layout, -1, "base")),
        ("unknown query", lambda: query(layout, "nonesuch")),
        ("extra placeholder", lambda: render(template + "${EXTRA}\n",
                                             layout, 0, "base")),
        ("missing placeholder", lambda: render(
            template.replace("${BOOTARGS}", "x"), layout, 0, "base")),
        ("missing constant", lambda: parse_layout(
            re.sub(r"(?m)^#define\s+BE_MVP_TIMEBASE_HZ\b.*$", "",
                   layout_text))),
        ("duplicate constant", lambda: parse_layout(
            layout_text +
            "#define BE_MVP_GUEST_GPA BE_MVP_C(0x80000000)\n")),
        ("three domains", lambda: parse_layout(re.sub(
            r"(?m)^(#define\s+BE_MVP_DOMAINS\s+)BE_MVP_C\([0-9]+\)",
            r"\1BE_MVP_C(3)", layout_text))),
        ("misaligned window", lambda: parse_layout(re.sub(
            r"(?m)^(#define\s+BE_MVP_GUEST_BYTES\s+)"
            r"BE_MVP_C\(0x[0-9a-fA-F]+\)",
            r"\1BE_MVP_C(0x4001000)", layout_text))),
        ("inconsistent kernel GPA", lambda: parse_layout(re.sub(
            r"(?m)^(#define\s+BE_MVP_KERNEL_GPA\s+)"
            r"BE_MVP_C\(0x[0-9a-fA-F]+\)",
            r"\1BE_MVP_C(0x80400000)", layout_text))),
        ("B6 DTS without its model", lambda: mvp_plan_dts(
            b6_plan_text.replace(B6_MODEL, "x"), 0)),
        ("unknown role", lambda: role_arguments("owner", 0x84000000, [])),
        ("a denied fetch", lambda: role_arguments(
            "writer", 0x84000000, [("fetch", 0x84001000)])),
        ("te-poc without a channel", lambda: te_poc_arguments(
            {name: value for name, value in layout.items()
             if name != "CHANNEL_GPA"}, 0)),
        ("unknown page role", lambda: page_arguments(
            "writer", [0x84000000], [])),
        ("anchor without a channel", lambda: anchor_arguments(
            {name: value for name, value in layout.items()
             if name != "CHANNEL_GPA"}, 1)),
        ("remap for the CHERI guest", lambda: rows_check(BASE_DTBS, {
            "cheri-linux": (("mvp-guest-g0-remap.dtb", 0, "remap"),)},
            {"cheri-linux": REMAP_VARIANTS})),
        ("restart for the CHERI guest", lambda: rows_check(BASE_DTBS, {
            "cheri-linux": (("mvp-guest-g0-restart.dtb", 0, "restart"),)},
            {"cheri-linux": RESTART_VARIANTS})),
        ("restart's roles for anchor", lambda: page_arguments(
            "restart-host", [0x84000000], [])),
    ] + [(f"the chain {name}", lambda steps=steps: restart_steps(
        json.dumps(steps))) for name, steps in (
        ("not an object", sorted(STEPS_KEYS)),
        ("with a key more", {**chain, "more": 1}),
        ("with another schema", {**chain, "schema": "be-mvp-steps-v1"}),
        ("as a list", {**chain, "steps": ["0", "1"]}),
        ("without VS domain 1's", {**chain, "steps": {"0": "E"}}),
        ("with a third VS domain's", {**chain, "steps": {
            **chain["steps"], "2": "E"}}),
        ("as a number", {**chain, "steps": {"0": "E", "1": 1}}),
        ("with a space", {**chain, "steps": {"0": "E", "1": "B3:100, E"}}),
        ("empty", {**chain, "steps": {"0": "", "1": "E"}}),
        ("of 1,537 bytes", {**chain, "steps": {"0": "E", "1": "E" * 1537}}),
        ("with two lists of VS domain 0's", {**chain, "steps": {
            "0": "E/E", "1": "E"}}))
    ] + [(f"remap arguments {name}", lambda values=values:
          remap_role_arguments(*values)) for name, values in (
        ("with an unknown role", ("writer", 0x84000000, 0x14, 4, 0x3c)),
        ("with page 0", ("remap-writer", 0, 0x14, 4, 0x3c)),
        ("with a page past 64 bits", ("remap-writer", 1 << 64, 0x14, 4,
                                      0x3c)),
        ("with an unaligned page", ("remap-writer", 0x84000800, 0x14, 4,
                                    0x3c)),
        ("with a negative pace", ("remap-writer", 0x84000000, -1, 4, 0x3c)),
        ("with a pace over 0x3e8", ("remap-writer", 0x84000000, 0x3e9, 4,
                                    0x3c)),
        ("with no change", ("remap-writer", 0x84000000, 0x14, 0, 0x3c)),
        ("with changes over 0x20", ("remap-writer", 0x84000000, 0x14, 0x21,
                                    0x3c)),
        ("with limit 0", ("remap-writer", 0x84000000, 0x14, 4, 0)),
        ("with a limit over 0x258", ("remap-writer", 0x84000000, 0x14, 4,
                                     0x259)))]
    for name, action in refusals:
        try:
            action()
        except (LayoutError, ValueError, KeyError):
            expect(True, name)
        else:
            expect(False, f"{name} was not refused")
    try:
        rows_check(BASE_DTBS, FLAVOUR_DTBS, FLAVOUR_VARIANTS)
    except ValueError as error:
        expect(False, str(error))
    if set(IO_VARIANTS) <= set(VARIANTS):
        expect(unit is not None, f"{UNIT_LAYOUT} is not beside the layout")
        if unit is not None:
            io_self_test(expect, template, io_template, layout_text, unit,
                         bases)
    else:
        expect(not set(IO_VARIANTS) & {variant for _, _, variant in DTBS},
               f"the {FLAVOUR} guest lists an io-service DTB")
    for failure in failures:
        print(f"BE_MVP_DTS_SELF_TEST: FAIL {failure}")
    status = "FAIL" if failures else "PASS"
    print(f"BE_MVP_DTS_SELF_TEST: {status} cases={cases} dtbs={len(DTBS)} "
          f"variants={len(VARIANTS)}")
    return 1 if failures else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--layout", required=True, type=pathlib.Path)
    parser.add_argument("--template", type=pathlib.Path)
    parser.add_argument("--guest", type=int, default=0)
    parser.add_argument("--variant", default="base",
                        choices=BASE_VARIANTS + tuple(
                            variant for variants in FLAVOUR_VARIANTS.values()
                            for variant in variants))
    parser.add_argument("--output", type=pathlib.Path)
    parser.add_argument("--query")
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--plan", type=pathlib.Path)
    parser.add_argument("--b6-plan", type=pathlib.Path)
    # beryllium-cheri: the guest flavour.
    parser.add_argument("--guest-flavour", choices=tuple(FLAVOUR_EXTENSIONS),
                        default="linux")
    args = parser.parse_args()
    select_flavour(args.guest_flavour)
    layout_text = args.layout.read_text(encoding="ascii")
    try:
        layout = parse_layout(layout_text)
        if args.query:
            print(query(layout, args.query))
            return 0
        if args.template is None:
            parser.error("--template is required")
        template = args.template.read_text(encoding="ascii")
        if args.self_test:
            planning = args.layout.resolve().parents[2] / "planning"
            plan = args.plan or planning / "mvp-m0-plan.md"
            b6_plan = args.b6_plan or planning / "k3-b6-plan.md"
            id_header = args.template.resolve().parent / "mvp-guest-id.h"
            io_path = args.template.parent / IO_TEMPLATE
            return self_test(template, layout_text,
                             plan.read_text(encoding="utf-8"),
                             b6_plan.read_text(encoding="utf-8"),
                             id_header.read_text(encoding="ascii"),
                             unit_text(args.layout) if set(IO_VARIANTS) <=
                             set(VARIANTS) else None,
                             io_path.read_text(encoding="ascii")
                             if io_path.exists() else None)
        if args.variant in IO_VARIANTS:
            layout = with_unit(layout, unit_text(args.layout))
            # The I/O service VS domain's io-service: its own template.
            if (args.variant, args.guest) == ("io-service",
                                              layout["UNIT_OWNER_DOMAIN"]):
                template = (args.template.parent / IO_TEMPLATE).read_text(
                    encoding="ascii")
        text = render(template, layout, args.guest, args.variant)
    except (LayoutError, OSError, ValueError) as error:
        print(f"BE_MVP_DTS: FAIL {error}", file=sys.stderr)
        return 1
    if args.output:
        args.output.write_text(text, encoding="ascii")
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
