#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
"""
gen-model03-instances.py [--root DIR] [--out DIR]
gen-model03-instances.py --self-test [--scratch DIR]

Purpose: Architecture Model 0.3's instances (MVP M17;
planning/architecture-model-0.3.md, 4.6): the profile's bounds, and the
core inventory and proposal of each of the scenarios two-guests, te-poc,
anchor, and io-service, as terms of model/proof/Model03Repr.v's records,
generated at each build and never committed. The generator computes no
rule of its own: each record is the one that the MVP's scenario generator
(mvp/tools/gen-scenario.py) writes into the configuration that the
monitor compiles, from the same functions, and each code is the ported
header's value of the name that it writes there. Inputs, under the root
(default: this repository), each recorded with its SHA-256 in the
output's header comment:

  mvp/tools/policy-check.py  run unedited, from the bytes recorded: its
      read_layout, manifest, core_inputs, and core give each core
      inventory and proposal, and its KINDS, FRAMES, and BITS name the
      codes that core gives;
  mvp/src/mvp-layout.h  through read_layout;
  build/model/model03/port/include/be/manifest.h  the gate's own copy of
      the port: the bounds (BE_CONFIGURATION_VERSION, BE_ARCH_RISCV64,
      BE_PROFILE_MVP_CORE, BE_CONFIGURATION_HART_ID, BE_MAX_HARTS,
      BE_MAX_DOMAINS, BE_MAX_RESOURCES, BE_MAX_AUTHORITIES,
      BE_MAX_MAPPINGS, BE_MAX_CHANNELS, BE_VMID_LIMIT, BE_PAGE_SIZE, and
      the word's width, N of the type be_uN of the fields that hold a
      base, a size, and a GPA); and the members of the enums that name the
      vocabulary, a VS domain, a resource kind, a frame class, and a right;
  mvp/scenarios/NAME/scenario.json  a v2 to v4 scenario through manifest
      and core_inputs; a v1 scenario's VS domains' hart, vmid, root,
      block, and window (gpa, hpa, bytes) read from it; and each VS
      domain's console grant, console_input, true or false.

Each VS domain's window has the rights read, write, and execute, the MVP
generator's WINDOW_RIGHTS: a v1 scenario states none, and a v2 to v4
scenario's window must state exactly those. A VS domain's number in
core's records (0 for none) names the member of enum be_domain_id at that
position, as the MVP generator's DOMAIN_IDS names it.

Output: Model03Instances.v in the output directory (default
build/model/model03; it must lie under the root's build/), written only
when its bytes change; one line for each instance; and last
BE_MODEL03_INSTANCES: PASS instances=4 inputs=7 sha256=<the module's, 12
hex>. Refused, with a FAIL line and nothing written: in the header, a
needed constant, enum, struct, field, or member that is absent or given
twice, a value that is not a literal (a constant N, NU, or BE_U64_C(N); a
member N, NU, or NU << M), a conditional other than the include guard or
an #undef, a continued line or an unterminated comment, a width field
whose type is not be_uN, or two widths that differ; a layout header that
read_layout refuses; a scenario of another schema, a v1 VS domain's field
that is not a number, a scenario that policy-check.py's functions refuse,
a window's rights other than read, write, and execute, or a console grant
that is not true or false; a code that names nothing (a kind or class
outside policy-check.py's tables, a right's bit outside its BITS, a VS
domain number past be_domain_id's members); a record of core's of
another shape; and a value that is not a natural number. --self-test runs
the generator on the repository's policy-check.py, layout header, and
scenarios, copied with a synthetic header into a scratch directory that
it owns (default build/model/model03/instances-self-test), with one
seeded defect in each copy, and compiles generated modules with Rocq
(ROCQ, default rocq) against copies of model/proof/Binding.v and
Model03Repr.v. Exit status: 0 PASS; 1 FAIL (a refusal, a file that
cannot be written, or a failed self-test case); 2 usage, or an input that
cannot be read (absent, not UTF-8, not JSON, a policy-check.py that
cannot be run, or a layout header whose bytes, read again after
read_layout has read it, are not the bytes recorded).
"""

import argparse
import hashlib
import importlib.util
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys

sys.dont_write_bytecode = True

REPO = pathlib.Path(__file__).resolve().parents[2]
TAG = "BE_MODEL03_INSTANCES"
MARKER = ".gen-model03-instances-self-test"
GENERATOR = "model/tools/gen-model03-instances.py"
POLICY = "mvp/tools/policy-check.py"
LAYOUT = "mvp/src/mvp-layout.h"
HEADER = "build/model/model03/port/include/be/manifest.h"
OUT = "build/model/model03"
MODULE = "Model03Instances.v"
SCENARIOS = ("two-guests", "te-poc", "anchor", "io-service")
SCHEMAS = {f"be-mvp-scenario-v{n}": n for n in (1, 2, 3, 4)}
# mvp/tools/gen-scenario.py's WINDOW_RIGHTS: the rights of every window.
WINDOW_RIGHTS = ["read", "write", "execute"]
# Model03Repr.v's bounds, in its order, each with the header's name; the
# word's width, the last field, is read from the fields' types.
BOUNDS = (("b_version", "BE_CONFIGURATION_VERSION"),
          ("b_arch", "BE_ARCH_RISCV64"),
          ("b_profile", "BE_PROFILE_MVP_CORE"),
          ("b_control_hart", "BE_CONFIGURATION_HART_ID"),
          ("b_min_harts", "BE_MAX_HARTS"), ("b_domains", "BE_MAX_DOMAINS"),
          ("b_max_resources", "BE_MAX_RESOURCES"),
          ("b_max_authorities", "BE_MAX_AUTHORITIES"),
          ("b_max_mappings", "BE_MAX_MAPPINGS"),
          ("b_max_channels", "BE_MAX_CHANNELS"),
          ("b_vmid_limit", "BE_VMID_LIMIT"), ("b_page", "BE_PAGE_SIZE"))
# The enums whose members name codes, each with its members' prefix.
ENUMS = {"be_architecture": "BE_ARCH_", "be_profile": "BE_PROFILE_",
         "be_proposal_vocabulary": "BE_VOCABULARY_",
         "be_domain_id": "BE_DOMAIN_", "be_resource_kind": "BE_RESOURCE_",
         "be_frame_class": "BE_FRAME_", "be_access_right": "BE_RIGHT_"}
WIDTH = (("be_resource_desc", "base"), ("be_resource_desc", "size"),
         ("be_resource_request", "base"), ("be_resource_request", "size"),
         ("be_authority_request", "gpa"))
# Model03Repr.v's records, each its fields in order; HEX are written as
# the MVP's generated configuration writes them.
INVENTORY = ("inv_version", "inv_arch", "inv_profile", "inv_hart_id",
             "inv_hart_count")
RESOURCE = ("res_id", "res_base", "res_size", "res_kind")
DOMAIN = ("dr_id", "dr_vcpu", "dr_root_id", "dr_root_resource", "dr_vmid",
          "dr_stack_resource", "dr_saved_id", "dr_saved_resource", "dr_hart",
          "dr_console")
REQUEST = ("rq_resource", "rq_base", "rq_size", "rq_class", "rq_owner")
AUTHORITY = ("ar_domain", "ar_gpa", "ar_resource", "ar_rights")
CHANNEL = ("cr_id", "cr_source", "cr_target", "cr_resource",
           "cr_source_rights", "cr_target_rights")
PUBLISHED = ("pr_published_roots", "pr_published_mappings",
             "pr_published_active")
HEX = {"res_base", "res_size", "rq_base", "rq_size", "ar_gpa", "pr_id"}

LEXEME = re.compile(r'/\*.*?\*/|//[^\n]*|"(?:\\.|[^"\\\n])*"|/\*', re.S)
LITERAL = r"(0[xX][0-9a-fA-F]+|0|[1-9][0-9]*)"
CONSTANT = re.compile(rf"{LITERAL}U?|BE_U64_C\(\s*{LITERAL}\s*\)")
MEMBER = re.compile(rf"([A-Za-z_]\w*)(?:\s*=\s*{LITERAL}U?"
                    rf"(?:\s*<<\s*{LITERAL}U?)?)?")
DIRECTIVE = re.compile(r"^[ \t]*#[ \t]*(\w*)[ \t]*(.*)$", re.M)
DEFINE = re.compile(r"([A-Za-z_]\w*)(\([^)]*\))?\s*(.*)", re.S)
ENUM = re.compile(r"\benum\s+(\w+)\s*\{([^{}]*)\}\s*;")
STRUCT = re.compile(r"\bstruct\s+(\w+)\s*\{([^{}]*)\}\s*;")


class Refusal(Exception):
    """An input that the generator does not read: nothing is written."""


class Unreadable(Exception):
    """An input that cannot be read."""


def prefixed(name):
    """The enum whose members' prefix NAME has, or None (a constant)."""
    return next((enum for enum, prefix in ENUMS.items()
                 if name.startswith(prefix)), None)


def read_header(text):
    """(the needed constants, the needed enums' members in order, the
    word's width) of the ported header's TEXT."""
    if "\\\n" in text:
        raise Refusal(f"{HEADER}: a continued line, which is not read")

    def blank(match):
        lexeme = match.group()
        if lexeme == "/*":
            raise Refusal(f"{HEADER}: an unterminated comment")
        return re.sub(r"[^\n]", " ", lexeme) if lexeme[0] == "/" else lexeme
    code = LEXEME.sub(blank, text)
    directives = [match.groups() for match in DIRECTIVE.finditer(code)]
    kinds = [kind for kind, _ in directives]
    if len(kinds) < 3 or kinds[:2] != ["ifndef", "define"] or \
            directives[0][1].strip() != directives[1][1].strip() or \
            kinds[-1] != "endif" or kinds.count("ifndef") != 1 or \
            kinds.count("endif") != 1 or \
            set(kinds) & {"if", "ifdef", "elif", "else", "undef"}:
        raise Refusal(f"{HEADER}: a conditional other than the include "
                      "guard, or an #undef")
    needed = [name for _, name in BOUNDS if prefixed(name) is None]
    constants = {}
    for kind, rest in directives:
        define = DEFINE.fullmatch(rest) if kind == "define" else None
        if define is None or define.group(1) not in needed:
            continue
        name, params, body = define.groups()
        if name in constants:
            raise Refusal(f"{HEADER}: {name} is defined twice")
        literal = CONSTANT.fullmatch(body.strip()) if params is None else None
        if literal is None:
            raise Refusal(f"{HEADER}: {name} is not a literal: "
                          f"{body.strip()!r}")
        constants[name] = int(literal.group(1) or literal.group(2), 0)
    absent = [name for name in needed if name not in constants]
    if absent:
        raise Refusal(f"{HEADER}: no constant {absent[0]}")
    enums = {}
    for match in ENUM.finditer(code):
        name, body = match.groups()
        if name not in ENUMS:
            continue
        if name in enums:
            raise Refusal(f"{HEADER}: enum {name} is defined twice")
        members, value = [], 0
        for item in (item.strip() for item in body.split(",")):
            if not item:
                continue
            member = MEMBER.fullmatch(item)
            if member is None:
                raise Refusal(f"{HEADER}: enum {name}: {item!r} is not a "
                              "member with a literal value")
            label, base, shift = member.groups()
            if base is not None:
                value = int(base, 0) << (int(shift, 0) if shift else 0)
            if any(label == other for other, _ in members):
                raise Refusal(f"{HEADER}: enum {name}: {label} is given "
                              "twice")
            members.append((label, value))
            value += 1
        enums[name] = members
    absent = [name for name in ENUMS if name not in enums]
    if absent:
        raise Refusal(f"{HEADER}: no enum {absent[0]}")
    structs = {}
    for match in STRUCT.finditer(code):
        name, body = match.groups()
        if name in {struct for struct, _ in WIDTH}:
            if name in structs:
                raise Refusal(f"{HEADER}: struct {name} is defined twice")
            structs[name] = body
    widths = set()
    for struct, field in WIDTH:
        if struct not in structs:
            raise Refusal(f"{HEADER}: no struct {struct}")
        found = [words for words in (part.split() for part in
                                     structs[struct].split(";"))
                 if words and words[-1] == field]
        if len(found) != 1:
            raise Refusal(f"{HEADER}: struct {struct} has no one field "
                          f"{field}")
        kind = " ".join(found[0][:-1])
        bits = re.fullmatch(r"be_u(8|16|32|64)", kind)
        if bits is None:
            raise Refusal(f"{HEADER}: struct {struct}'s {field} is "
                          f"{kind!r}, not a be_uN")
        widths.add(int(bits.group(1)))
    if len(widths) != 1:
        raise Refusal(f"{HEADER}: a base, a size, and a GPA of the widths "
                      f"{sorted(widths)}")
    return constants, enums, widths.pop()


class Codes:
    """Each code that core() gives, as the header's value of the name that
    the MVP's generated configuration writes for it."""

    def __init__(self, policy, header):
        self.policy = policy
        self.constants, self.enums, self.width = header

    def value(self, name):
        enum = prefixed(name)
        if enum is None:
            return self.constants[name]
        for label, value in self.enums[enum]:
            if label == name:
                return value
        raise Refusal(f"{HEADER}: enum {enum} has no member {name}")

    def named(self, prefix, table, code, what):
        if type(code) is not int or not 1 <= code <= len(table):
            raise Refusal(f"core: {what} {code!r} names nothing in "
                          f"{POLICY}'s table")
        return self.value(prefix + table[code - 1].upper().replace("-", "_"))

    def kind(self, code):
        return self.named("BE_RESOURCE_", self.policy.KINDS, code,
                          "the resource kind")

    def frame(self, code):
        return self.named("BE_FRAME_", self.policy.FRAMES, code,
                          "the frame class")

    def domain(self, number):
        members = [member for member in self.enums["be_domain_id"]
                   if not member[0].endswith("_COUNT")]
        if type(number) is not int or not 0 <= number < len(members):
            raise Refusal(f"core: the VS domain {number!r} is past enum "
                          "be_domain_id's members")
        return members[number][1]

    def rights(self, mask):
        if type(mask) is not int or mask < 0:
            raise Refusal(f"core: the rights {mask!r} are not a mask")
        value, rest = 0, mask
        for name, bit in self.policy.BITS.items():
            if mask & bit:
                value |= self.value("BE_RIGHT_" + name.upper())
                rest &= ~bit
        if rest:
            raise Refusal(f"core: the rights {mask:#x} hold a bit that "
                          f"{POLICY}'s BITS do not name")
        return value


def load_policy(root, text):
    """policy-check.py, run from TEXT, the bytes recorded."""
    path = root / POLICY
    spec = importlib.util.spec_from_file_location("model03_policy_check",
                                                  path)
    module = importlib.util.module_from_spec(spec)
    try:
        exec(compile(text, str(path), "exec"), module.__dict__)
    except Exception as why:  # an unedited tool that cannot be run
        raise Unreadable(f"{POLICY}: {type(why).__name__}: {why}") from None
    return module


def core_of(policy, layout, name, scenario):
    """core()'s records of SCENARIO, and each VS domain's console grant."""
    version = SCHEMAS.get(scenario.get("schema")) \
        if isinstance(scenario, dict) else None
    if version is None:
        raise Refusal(f"{name}: schema is not one of {', '.join(SCHEMAS)}")
    try:
        rows = scenario["domains"]
        consoles = [row["console_input"] for row in rows]
        for index, grant in enumerate(consoles):
            if type(grant) is not bool:
                raise Refusal(f"{name}: domains[{index}].console_input is "
                              "not true or false")
        if version == 1:
            domains = [dict({key: policy.number(row[key], f"domains[{index}]"
                                                f".{key}")
                             for key in ("hart", "vmid", "root", "block")},
                            **{key: policy.number(row["window"][key],
                                                  f"domains[{index}].window."
                                                  f"{key}")
                               for key in ("gpa", "hpa", "bytes")})
                       for index, row in enumerate(rows)]
            pages = []
        else:
            for index, row in enumerate(rows):
                if row["window"]["rights"] != WINDOW_RIGHTS:
                    raise Refusal(f"{name}: domains[{index}].window.rights "
                                  f"are not {' '.join(WINDOW_RIGHTS)}")
            domains, pages = policy.core_inputs(scenario,
                                                policy.manifest(scenario))
        core = policy.core([dict(domain, rights=list(WINDOW_RIGHTS))
                            for domain in domains], pages, layout)
    except (ValueError, KeyError, TypeError, IndexError, AttributeError,
            ArithmeticError) as why:
        raise Refusal(f"{name}: {type(why).__name__}: {why}") from None
    return version, core, consoles


def instance(core, consoles, codes):
    """(the inventory's fields, its resources; the proposal's fields, its
    VS domains, resources, authorities, channels, and published words),
    as the MVP's generated configuration holds them."""
    try:
        inventory = [codes.value("BE_CONFIGURATION_VERSION"),
                     codes.value("BE_ARCH_RISCV64"),
                     codes.value("BE_PROFILE_MVP_CORE"), core["harts"][0],
                     core["hart_count"]]
        resources = [[ident, base, size, codes.kind(kind)]
                     for ident, base, size, kind in core["resources"]]
        domains = [[codes.domain(ident), *rest, int(consoles[index])]
                   for index, (ident, *rest) in enumerate(core["domains"])]
        if any(len(row) != len(DOMAIN) for row in domains):
            raise Refusal("core: a VS domain's record is not of "
                          f"{len(DOMAIN) - 1} fields")
        requests = [[ident, base, size, codes.frame(frame),
                     codes.domain(owner)]
                    for ident, base, size, frame, owner in core["requests"]]
        authorities = [[codes.domain(domain), gpa, ident, codes.rights(bits)]
                       for domain, gpa, ident, bits in core["authorities"]]
        channels = [[ident, codes.domain(source), codes.domain(target),
                     resource, codes.rights(first), codes.rights(second)]
                    for ident, source, target, resource, first, second in
                    core["channels"]]
        proposal = [core["proposal_id"], codes.value("BE_VOCABULARY_A")]
    except (ValueError, KeyError, TypeError, IndexError) as why:
        raise Refusal(f"core: {type(why).__name__}: {why}") from None
    return (inventory, resources, proposal, domains, requests, authorities,
            channels, [0, 0, 0])


def number(field, value):
    if type(value) is not int or value < 0:
        raise Refusal(f"{field} is not a natural number: {value!r}")
    return f"{value:#x}" if field in HEX else str(value)


def record(fields, values):
    return "{| " + "; ".join(f"{field} := {number(field, value)}" for
                             field, value in zip(fields, values,
                                                 strict=True)) + " |}"


def records(fields, rows):
    if not rows:
        return "[]"
    return "[\n    " + ";\n    ".join(record(fields, row) for row in rows) + \
        " ]"


def render(bounds, instances, inputs):
    lines = [
        "(* SPDX-License-Identifier: GPL-3.0-only *)",
        "(*",
        " * Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>",
        " *)",
        "",
        "(*",
        f" * Generated by {GENERATOR} at each build; do not",
        " * edit, and do not commit. Architecture Model 0.3's instances",
        " * (planning/architecture-model-0.3.md, 4.6): the profile's bounds,",
        " * and each scenario's core inventory and proposal as the MVP's",
        " * generated configuration holds them, each code the ported",
        " * header's value. The inputs, each with its SHA-256:",
        *(f" *   {digest}  {path}" for path, digest in inputs),
        " *)",
        "",
        "From Stdlib Require Import List NArith.",
        "Require Import Model03Repr.",
        "Import ListNotations.",
        "Local Open Scope N_scope.",
        "",
        "Definition mvp_bounds : bounds :=",
        "  " + record([field for field, _ in bounds],
                      [value for _, value in bounds]) + ".",
    ]
    for name, version, identity, parts in instances:
        (inventory, resources, proposal, domains, requests, authorities,
         channels, published) = parts
        ident = name.replace("-", "_")
        lines += [
            "",
            f"(* {name} (scenario schema v{version}): its core inventory and "
            "proposal;",
            "   the SHA-256 of their canonical words, as core() computes it:",
            f"   {identity}. *)",
            f"Definition {ident}_inventory : inventory :=",
            "  {| " + "; ".join(f"{field} := {number(field, value)}" for
                                field, value in zip(INVENTORY, inventory,
                                                    strict=True)) + ";",
            f"     inv_resources := {records(RESOURCE, resources)} |}}.",
            "",
            f"Definition {ident}_proposal : proposal :=",
            "  {| " + "; ".join(f"{field} := {number(field, value)}" for
                                field, value in zip(("pr_id", "pr_vocabulary"),
                                                    proposal, strict=True)) +
            ";",
            f"     pr_domains := {records(DOMAIN, domains)};",
            f"     pr_resources := {records(REQUEST, requests)};",
            f"     pr_authorities := {records(AUTHORITY, authorities)};",
            f"     pr_channels := {records(CHANNEL, channels)};",
            "     " + "; ".join(f"{field} := {number(field, value)}" for
                                field, value in zip(PUBLISHED, published,
                                                    strict=True)) + " |}.",
        ]
    return "\n".join(lines) + "\n"


def compute(root):
    """(the bounds; for each scenario its name, its schema's version, the
    SHA-256 core identity of its records, and its records; the inputs read,
    each with its SHA-256; the codes). The cases' generator
    (model/tools/gen-model03-cases.py) takes its scenarios from here."""
    inputs = []

    def read(relative):
        try:
            data = (root / relative).read_bytes()
            text = data.decode("utf-8")
        except (OSError, UnicodeDecodeError) as why:
            raise Unreadable(f"{relative}: {why}") from None
        inputs.append((relative, hashlib.sha256(data).hexdigest()))
        return text

    policy = load_policy(root, read(POLICY))
    read(LAYOUT)
    try:
        layout = policy.read_layout(root / LAYOUT)
        again = hashlib.sha256((root / LAYOUT).read_bytes()).hexdigest()
    except (OSError, UnicodeDecodeError) as why:
        raise Unreadable(f"{LAYOUT}: {why}") from None
    except ValueError as why:
        raise Refusal(f"{LAYOUT}: {why}") from None
    if (LAYOUT, again) != inputs[-1]:
        raise Unreadable(f"{LAYOUT}: changed while it was read")
    codes = Codes(policy, read_header(read(HEADER)))
    bounds = [(field, codes.value(name)) for field, name in BOUNDS] + [
        ("b_word_bits", codes.width)]
    instances = []
    for name in SCENARIOS:
        relative = f"mvp/scenarios/{name}/scenario.json"
        try:
            scenario = json.loads(read(relative))
        except json.JSONDecodeError as why:
            raise Unreadable(f"{relative}: not JSON: {why}") from None
        version, core, consoles = core_of(policy, layout, name, scenario)
        parts = instance(core, consoles, codes)
        instances.append((name, version, core["identity"], parts))
    return bounds, instances, inputs, codes


def generate(root):
    """(the module's text, one summary line for each instance)."""
    bounds, instances, inputs, _ = compute(root)
    summaries = [
        f"{TAG}: {name} schema=v{version} resources={len(parts[1])} "
        f"domains={len(parts[3])} requests={len(parts[4])} "
        f"authorities={len(parts[5])} channels={len(parts[6])} "
        f"core_identity={identity[:16]}"
        for name, version, identity, parts in instances]
    return render(bounds, instances, inputs), summaries, len(inputs)


def run(root, out):
    try:
        module, summaries, count = generate(root)
    except Unreadable as why:
        print(f"{TAG}: FAIL {why}")
        return 2
    except Refusal as why:
        print(f"{TAG}: FAIL {why}")
        return 1
    data = module.encode("utf-8")
    target = out / MODULE
    try:
        out.mkdir(parents=True, exist_ok=True)
        if not (target.is_file() and target.read_bytes() == data):
            temporary = out / f".{MODULE}.{os.getpid()}.tmp"
            try:
                with open(temporary, "xb") as stream:
                    stream.write(data)
                os.replace(temporary, target)
            finally:
                temporary.unlink(missing_ok=True)
    except OSError as why:
        print(f"{TAG}: FAIL {target}: {why}")
        return 1
    for line in summaries:
        print(line)
    print(f"{TAG}: PASS instances={len(SCENARIOS)} inputs={count} "
          f"sha256={hashlib.sha256(data).hexdigest()[:12]}")
    return 0


SYNTHETIC = """\
/* SPDX-License-Identifier: GPL-3.0-only */
/*
 * A synthetic ported header: the parts that the instances' generator
 * reads, and some that it does not.
#define BE_MAX_MAPPINGS 99U
 */

#ifndef BE_MANIFEST_H
#define BE_MANIFEST_H

#include <be/types.h>

#define BE_CONFIGURATION_VERSION	1U
#define BE_CONFIGURATION_HART_ID	0U
#define BE_PAGE_SIZE			BE_U64_C(4096)

#define BE_MAX_DOMAINS			2U
#define BE_MAX_RESOURCES		24U
#define BE_MAX_AUTHORITIES		12U
#define BE_MAX_MAPPINGS			8U // a trailing comment
#define BE_MAX_CHANNELS			3U
#define BE_MAX_HARTS			3U
#define BE_VMID_LIMIT			0x4000U
#define BE_OWNER_VS_MASK		(BE_OWNER_MANAGEMENT | BE_OWNER_PROTECTED)

enum be_architecture {
	BE_ARCH_INVALID = 0,
	BE_ARCH_RISCV64,
	BE_ARCH_COUNT,
};

enum be_profile {
	BE_PROFILE_INVALID = 0,
	BE_PROFILE_FIXED_SINGLE_HART_TWO_DOMAIN,
	BE_PROFILE_MVP_CORE,
	BE_PROFILE_COUNT,
};

enum be_proposal_vocabulary {
	BE_VOCABULARY_INVALID = 0,
	BE_VOCABULARY_A,
	BE_VOCABULARY_B,
	BE_VOCABULARY_COUNT,
};

enum be_domain_id {
	BE_DOMAIN_INVALID = 0,
	BE_DOMAIN_MANAGEMENT,
	BE_DOMAIN_PROTECTED,
	BE_DOMAIN_COUNT,
};

enum be_resource_kind {
	BE_RESOURCE_INVALID = 0,
	BE_RESOURCE_MONITOR_CODE,
	BE_RESOURCE_MONITOR_DATA,
	BE_RESOURCE_ROOT_TABLE,
	BE_RESOURCE_TRUSTED_STACK,
	BE_RESOURCE_SAVED_STATE,
	BE_RESOURCE_ASSIGNABLE,
	BE_RESOURCE_GUEST_CODE,
	BE_RESOURCE_KIND_COUNT,
};

enum be_frame_class {
	BE_FRAME_INVALID = 0,
	BE_FRAME_MONITOR_CODE,
	BE_FRAME_MONITOR_DATA,
	BE_FRAME_ROOT_TABLE,
	BE_FRAME_TRUSTED_STACK,
	BE_FRAME_SAVED_STATE,
	BE_FRAME_PRIVATE,
	BE_FRAME_SHARED,
	BE_FRAME_GUEST_CODE,
	BE_FRAME_CLASS_COUNT,
};

enum be_access_right {
	BE_RIGHT_READ = 1U << 0,
	BE_RIGHT_WRITE = 1U << 1,
	BE_RIGHT_EXECUTE = 1U << 2,
};

struct be_resource_desc {
	be_u32 id;
	be_u64 base;
	be_u64 size;
	enum be_resource_kind kind;
};

struct be_resource_request {
	be_u32 resource_id;
	be_u64 base;
	be_u64 size;
	enum be_frame_class class;
	enum be_domain_id owner;
};

struct be_authority_request {
	enum be_domain_id domain;
	be_u64 gpa;
	be_u32 resource_id;
	be_u32 rights;
};

enum be_check_result
be_check_inventory(const struct be_resource_desc *resource);

#endif /* BE_MANIFEST_H */
"""
# What the synthetic header gives: each code as core() numbers it, and
# the bounds; and a header whose codes are not core()'s numbers (each VS
# domain, kind, class, and vocabulary moved by a base, each right's bit
# by four), with other words, harts, and widths, and what it gives.
SYNTHETIC_GIVES = {"domain": 0, "kind": 0, "frame": 0, "rights": 0,
                   "vocabulary": 1, "words": (1, 1, 2),
                   "bounds": (1, 1, 2, 0, 3, 2, 24, 12, 8, 3, 16384, 4096,
                              64)}
SHIFTED = (("BE_DOMAIN_INVALID = 0", "BE_DOMAIN_INVALID = 20"),
           ("BE_RESOURCE_INVALID = 0", "BE_RESOURCE_INVALID = 10"),
           ("BE_FRAME_INVALID = 0", "BE_FRAME_INVALID = 30"),
           ("BE_VOCABULARY_INVALID = 0", "BE_VOCABULARY_INVALID = 40"),
           ("1U << 0,", "1U << 4,"), ("1U << 1,", "0x20U,"),
           ("1U << 2,", "1U << 6,"), ("BE_ARCH_INVALID = 0",
                                      "BE_ARCH_INVALID = 50"),
           ("BE_PROFILE_INVALID = 0", "BE_PROFILE_INVALID = 60"),
           ("VERSION\t1U", "VERSION\t7U"), ("HARTS\t\t\t3U", "HARTS\t\t\t5U"),
           ("be_u64", "be_u32"))
SHIFTED_GIVES = {"domain": 20, "kind": 10, "frame": 30, "rights": 4,
                 "vocabulary": 41, "words": (7, 51, 62),
                 "bounds": (7, 51, 62, 0, 5, 2, 24, 12, 8, 3, 16384, 4096,
                            32)}
# (case, the header's text, its replacement, the refusal).
HEADER_CASES = (
    ("constant-absent", "#define BE_MAX_MAPPINGS\t\t\t8U // a trailing "
     "comment\n", "", "no constant BE_MAX_MAPPINGS"),
    ("constant-twice", "#define BE_MAX_HARTS\t\t\t3U\n",
     "#define BE_MAX_HARTS\t\t\t3U\n#define BE_MAX_HARTS\t\t\t3U\n",
     "BE_MAX_HARTS is defined twice"),
    ("constant-value", "#define BE_MAX_CHANNELS\t\t\t3U",
     "#define BE_MAX_CHANNELS\t\t\t(2U + 1U)",
     "BE_MAX_CHANNELS is not a literal"),
    ("constant-octal", "0x4000U", "040000U",
     "BE_VMID_LIMIT is not a literal"),
    ("constant-function-like", "#define BE_MAX_HARTS\t\t\t3U",
     "#define BE_MAX_HARTS(x)\t\t3U", "BE_MAX_HARTS is not a literal"),
    ("conditional", "#define BE_MAX_HARTS\t\t\t3U\n",
     "#ifdef BE_EXTRA\n#define BE_MAX_HARTS\t\t\t3U\n#endif\n",
     "a conditional other than the include guard"),
    ("undef", "#define BE_VMID_LIMIT", "#undef BE_MAX_HARTS\n"
     "#define BE_VMID_LIMIT", "a conditional other than the include guard"),
    ("continuation", "#define BE_MAX_HARTS\t\t\t3U",
     "#define BE_MAX_HARTS\t\t\t\\\n3U", "a continued line"),
    ("unterminated-comment", "#endif /* BE_MANIFEST_H */",
     "#endif /* BE_MANIFEST_H", "an unterminated comment"),
    ("enum-absent", "enum be_profile {\n\tBE_PROFILE_INVALID = 0,\n\t"
     "BE_PROFILE_FIXED_SINGLE_HART_TWO_DOMAIN,\n\tBE_PROFILE_MVP_CORE,\n\t"
     "BE_PROFILE_COUNT,\n};\n", "", "no enum be_profile"),
    ("enum-twice", "struct be_resource_desc {", "enum be_architecture {\n\t"
     "BE_ARCH_RISCV64,\n};\n\nstruct be_resource_desc {",
     "enum be_architecture is defined twice"),
    ("member-absent", "\tBE_FRAME_SHARED,", "\tBE_FRAME_SHARED_X,",
     "enum be_frame_class has no member BE_FRAME_SHARED"),
    ("member-value", "BE_RIGHT_WRITE = 1U << 1", "BE_RIGHT_WRITE = 1U << "
     "BE_ONE", "is not a member with a literal value"),
    ("member-twice", "\tBE_DOMAIN_PROTECTED,", "\tBE_DOMAIN_PROTECTED,\n\t"
     "BE_DOMAIN_PROTECTED,", "BE_DOMAIN_PROTECTED is given twice"),
    ("struct-absent", "struct be_authority_request {",
     "struct be_authority_request_x {", "no struct be_authority_request"),
    ("struct-twice", "enum be_check_result\n", "struct be_resource_desc {\n"
     "\tbe_u64 base;\n};\n\nenum be_check_result\n",
     "struct be_resource_desc is defined twice"),
    ("field-absent", "\tbe_u64 gpa;", "\tbe_u64 gpa_x;",
     "has no one field gpa"),
    ("width-type", "\tbe_u32 id;\n\tbe_u64 base;", "\tbe_u32 id;\n\t"
     "unsigned long base;", "is 'unsigned long', not a be_uN"),
    ("width-differ", "\tbe_u64 gpa;", "\tbe_u32 gpa;",
     "of the widths [32, 64]"),
)


def edit_scenario(name, change):
    """An edit of the copied files: CHANGE, of NAME's scenario object."""
    def edit(files):
        path = f"mvp/scenarios/{name}/scenario.json"
        scenario = json.loads(files[path])
        change(scenario)
        files[path] = json.dumps(scenario, indent=1) + "\n"
    return edit


def replace_once(path, old, new):
    def edit(files):
        if files[path].count(old) != 1:
            raise ValueError(f"{old!r} is not in {path} once")
        files[path] = files[path].replace(old, new)
    return edit


def set_text(path, text):
    def edit(files):
        files[path] = text
    return edit


# policy-check.py's read_layout opens the layout header itself, after the
# bytes recorded were read: two cases change the file from inside it.
LAYOUT_READ = ('    """Every BE_MVP_* literal of mvp-layout.h, as '
               'integers."""\n')
# (case, the edit, the exit status, what the FAIL line says).
INPUT_CASES = (
    ("schema", edit_scenario("te-poc", lambda s: s.update(
        schema="be-mvp-scenario-v9")), 1, "te-poc: schema is not one of"),
    ("v1-field", edit_scenario("two-guests", lambda s: s["domains"][0].update(
        root="0xZZ")), 1, "two-guests: Refused: domains[0].root is not a "
     "number"),
    ("policy-refusal", edit_scenario("anchor", lambda s: s["pages"][0].update(
        index=5)), 1, "anchor: Refused: scenario: pages[0] is not"),
    ("window-rights", edit_scenario("te-poc", lambda s: s["domains"][0][
        "window"].update(rights=["read", "write"])), 1,
     "te-poc: domains[0].window.rights are not read write execute"),
    ("console-grant", edit_scenario("io-service", lambda s: s["domains"][1]
                                    .update(console_input=1)), 1,
     "io-service: domains[1].console_input is not true or false"),
    ("console-absent", edit_scenario("two-guests", lambda s: s["domains"][0]
                                     .pop("console_input")), 1,
     "two-guests: KeyError: 'console_input'"),
    ("layout-negative-extent", replace_once(
        LAYOUT, "CORE_BYTES\t\tBE_MVP_C(0x20000)",
        "CORE_BYTES\t\tBE_MVP_C(0x2000)"), 1, "two-guests: OverflowError"),
    ("layout-twice", replace_once(
        LAYOUT, "#define BE_MVP_CORE_BYTES\t\tBE_MVP_C(0x20000)\n",
        "#define BE_MVP_CORE_BYTES\t\tBE_MVP_C(0x20000)\n" * 2), 1,
     f"{LAYOUT}: BE_MVP_CORE_BYTES is defined twice"),
    ("not-json", set_text("mvp/scenarios/te-poc/scenario.json", "{,\n"), 2,
     "mvp/scenarios/te-poc/scenario.json: not JSON"),
    ("policy-unrunnable", replace_once(POLICY, "\nimport argparse\n",
                                       "\nimport argparse\n1 // 0\n"), 2,
     f"{POLICY}: ZeroDivisionError"),
    ("layout-changed", replace_once(POLICY, LAYOUT_READ, LAYOUT_READ + (
        "    pathlib.Path(path).write_text(pathlib.Path(path).read_text("
        "encoding='utf-8') + '\\n', encoding='utf-8')\n")), 2,
     f"{LAYOUT}: changed while it was read"),
    ("layout-removed", replace_once(POLICY, LAYOUT_READ, LAYOUT_READ +
                                    "    pathlib.Path(path).unlink()\n"), 2,
     f"{LAYOUT}: [Errno 2]"),
)


def self_test(scratch):
    scratch, label = scratch.resolve(), f"{TAG}_SELF_TEST"
    if REPO.is_relative_to(scratch) or (scratch.is_relative_to(REPO) and
                                        not scratch.is_relative_to(
                                            REPO / "build")):
        print(f"{label}: FAIL {scratch} would hold the source")
        return 1
    if scratch.is_dir() and any(scratch.iterdir()) and \
            not (scratch / MARKER).is_file():
        print(f"{label}: FAIL {scratch} is not empty and not this "
              "self-test's own")
        return 1
    shutil.rmtree(scratch, ignore_errors=True)
    scratch.mkdir(parents=True, mode=0o700)
    (scratch / MARKER).touch(exist_ok=False)
    rocq_command = os.environ.get("ROCQ", "rocq")
    sources = {path: (REPO / path).read_text(encoding="utf-8") for path in
               (POLICY, LAYOUT, *(f"mvp/scenarios/{name}/scenario.json" for
                                  name in SCENARIOS))}
    results = []

    def case(name, passed, detail=""):
        results.append(bool(passed))
        print(f"{'ok  ' if passed else 'FAIL'} {name}"
              f"{'' if passed else ': ' + str(detail).strip()[-600:]}")

    def tree(name, header=SYNTHETIC, edit=None, *more):
        root = scratch / name
        files = dict(sources, **{HEADER: header})
        for change in filter(None, (edit, *more)):
            change(files)
        for path, text in files.items():
            (root / path).parent.mkdir(parents=True, exist_ok=True)
            (root / path).write_text(text, encoding="utf-8")
        return root

    def command(root, *options):
        done = subprocess.run([sys.executable, "-I", "-B", str(pathlib.Path(
            __file__).resolve()), "--root", str(root), *options],
            capture_output=True, text=True, check=False)
        return done.returncode, done.stdout + done.stderr

    def rocq(directory, *modules):
        paths = [scratch / "lib"] + ([directory] if directory != scratch /
                                     "lib" else [])
        for module in modules:
            try:
                done = subprocess.run(
                    [rocq_command, "compile", "-q",
                     *(word for path in paths for word in ("-R", str(path),
                                                           "")),
                     f"{module}.v"], cwd=directory, capture_output=True,
                    text=True, check=False)
            except OSError as why:
                return 127, str(why)
            if done.returncode != 0:
                return done.returncode, done.stdout + done.stderr
        return 0, ""

    def checks(root, gives):
        """A module of Examples: the bounds, the words, and each record of
        each instance, as core() gives it with each code as GIVES says."""
        policy = load_policy(root, (root / POLICY).read_text("utf-8"))
        layout = policy.read_layout(root / LAYOUT)
        shift = gives["rights"]

        def domain(number):
            return gives["domain"] + number
        lines = ["Require Import Model03Repr Model03Instances.",
                 "From Stdlib Require Import List NArith.",
                 "Import ListNotations.", "Local Open Scope N_scope.",
                 "Example bounds : (" + ", ".join(
                     f"{field} mvp_bounds" for field, _ in BOUNDS) +
                 ", b_word_bits mvp_bounds) = (" + ", ".join(
                     str(value) for value in gives["bounds"]) +
                 ") := eq_refl."]

        def example(name, fields, term, rows):
            tuples = "; ".join("(" + ", ".join(str(value) for value in row)
                               + ")" for row in rows)
            return (f"Example {name} : map (fun r => (" + ", ".join(
                f"{field} r" for field in fields) + f")) ({term}) = "
                    f"[{tuples}] := eq_refl.")
        for name in SCENARIOS:
            scenario = json.loads((root / "mvp/scenarios" / name /
                                   "scenario.json").read_text("utf-8"))
            _, core, consoles = core_of(policy, layout, name, scenario)
            ident = name.replace("-", "_")
            lines += [
                example(f"{ident}_resources", RESOURCE,
                        f"inv_resources {ident}_inventory",
                        [(i, b, s, gives["kind"] + k)
                         for i, b, s, k in core["resources"]]),
                example(f"{ident}_domains", DOMAIN,
                        f"pr_domains {ident}_proposal",
                        [(domain(row[0]), *row[1:], int(consoles[index]))
                         for index, row in enumerate(core["domains"])]),
                example(f"{ident}_requests", REQUEST,
                        f"pr_resources {ident}_proposal",
                        [(i, b, s, gives["frame"] + f, domain(o))
                         for i, b, s, f, o in core["requests"]]),
                example(f"{ident}_authorities", AUTHORITY,
                        f"pr_authorities {ident}_proposal",
                        [(domain(d), g, i, r << shift)
                         for d, g, i, r in core["authorities"]]),
                example(f"{ident}_channels", CHANNEL,
                        f"pr_channels {ident}_proposal",
                        [(i, domain(s), domain(t), r, a << shift, b << shift)
                         for i, s, t, r, a, b in core["channels"]]),
                f"Example {ident}_words : (inv_version {ident}_inventory, "
                f"inv_arch {ident}_inventory, inv_profile {ident}_inventory, "
                f"inv_hart_id {ident}_inventory, inv_hart_count "
                f"{ident}_inventory, pr_id {ident}_proposal, pr_vocabulary "
                f"{ident}_proposal, pr_published_roots {ident}_proposal, "
                f"pr_published_mappings {ident}_proposal, "
                f"pr_published_active {ident}_proposal) = (" + ", ".join(
                    str(value) for value in (
                        *gives["words"], core["harts"][0], core["hart_count"],
                        core["proposal_id"], gives["vocabulary"], 0, 0, 0)) +
                ") := eq_refl."]
        return "\n".join(lines) + "\n"

    good = tree("good")
    module = good / OUT / MODULE
    code, out = command(good)
    lines = out.splitlines()
    data = module.read_bytes() if module.is_file() else b""
    case("generate", code == 0 and len(lines) == len(SCENARIOS) + 1 and
         lines[-1] == f"{TAG}: PASS instances={len(SCENARIOS)} inputs="
         f"{len(sources) + 1} sha256={hashlib.sha256(data).hexdigest()[:12]}"
         and all(line.startswith(f"{TAG}: {name} schema=v") for line, name in
                 zip(lines, SCENARIOS)), out)
    text = data.decode("utf-8")
    case("bounds", "Definition mvp_bounds : bounds :=\n  {| " + "; ".join(
        f"{field} := {value}" for (field, _), value in zip(
            BOUNDS + (("b_word_bits", None),), SYNTHETIC_GIVES["bounds"])) +
         " |}.\n" in text, text[:2000])
    recorded = re.findall(r"^ \*   ([0-9a-f]{64})  (\S+)$", text, re.M)
    case("inputs-recorded", recorded == [
        (hashlib.sha256((good / path).read_bytes()).hexdigest(), path)
        for path in (POLICY, LAYOUT, HEADER, *(
            f"mvp/scenarios/{name}/scenario.json" for name in SCENARIOS))],
         recorded)
    stamp = module.stat().st_mtime_ns if module.is_file() else 0
    code, out = command(good)
    case("unchanged", code == 0 and module.stat().st_mtime_ns == stamp, out)
    code, out = command(good, "--out", str(good / "build/second"))
    second = good / "build/second" / MODULE
    case("deterministic", code == 0 and second.is_file() and
         second.read_bytes() == data, out)
    code, out = command(good, "--out", str(scratch / "outside"))
    case("out-outside-build", code == 2 and "must lie under" in out and
         not (scratch / "outside").exists(), out)
    for name, old, new, cause in HEADER_CASES:
        try:
            if SYNTHETIC.count(old) != 1:
                raise ValueError(f"{old!r} is not in the header once")
            root = tree(f"header-{name}", SYNTHETIC.replace(old, new))
        except ValueError as why:
            case(f"header-{name}", False, why)
            continue
        code, out = command(root)
        case(f"header-{name}", code == 1 and len(out.splitlines()) == 1 and
             out.startswith(f"{TAG}: FAIL {HEADER}: ") and cause in out and
             not (root / OUT / MODULE).exists(), out)
    for name, edit, status, cause in INPUT_CASES:
        try:
            root = tree(f"input-{name}", edit=edit)
        except (ValueError, KeyError, IndexError) as why:
            case(f"input-{name}", False, why)
            continue
        code, out = command(root)
        case(f"input-{name}", code == status and len(out.splitlines()) == 1
             and out.startswith(f"{TAG}: FAIL ") and cause in out and
             not (root / OUT / MODULE).exists(), out)
    absent = tree("input-absent")
    (absent / LAYOUT).unlink()
    code, out = command(absent)
    case("input-absent", code == 2 and out.startswith(f"{TAG}: FAIL {LAYOUT}:")
         and not (absent / OUT / MODULE).exists(), out)
    undecodable = tree("input-not-utf8")
    scenario = "mvp/scenarios/te-poc/scenario.json"
    (undecodable / scenario).write_bytes(b"{\"schema\": \"\xff\"}\n")
    code, out = command(undecodable)
    case("input-not-utf8", code == 2 and out.startswith(
        f"{TAG}: FAIL {scenario}: 'utf-8' codec") and
         not (undecodable / OUT / MODULE).exists(), out)
    (good / "build/blocked").write_text("a file, not a directory\n")
    code, out = command(good, "--out", str(good / "build/blocked"))
    case("out-unwritable", code == 1 and len(out.splitlines()) == 1 and
         out.startswith(f"{TAG}: FAIL {good / 'build/blocked' / MODULE}"),
         out)
    try:  # every unit case below needs the synthetic header's codes
        codes, why = Codes(load_policy(good, sources[POLICY]),
                           read_header(SYNTHETIC)), ""
    except (Refusal, Unreadable) as error:
        codes, why = None, error
    case("unit-codes", codes is not None, why)
    short = {"harts": [0, 1], "hart_count": 3, "resources": [],
             "domains": [[1, 1, 101, 3, 1, 7, 1, 8]], "requests": [],
             "authorities": [], "channels": [], "proposal_id": 1}
    for name, call, argument, cause in () if codes is None else (
            ("kind-names-nothing", codes.kind, 8, "names nothing"),
            ("class-names-nothing", codes.frame, 0, "names nothing"),
            ("domain-past-members", codes.domain, 3, "past enum"),
            ("right-bit-unnamed", codes.rights, 8, "do not name"),
            ("value-not-natural", lambda value: number("res_size", value),
             -1, "res_size is not a natural number: -1"),
            ("domain-record-length", lambda core: instance(core, [False],
                                                           codes), short,
             "a VS domain's record is not of 9 fields"),
            ("core-record-unreadable", lambda core: instance(core, [False],
                                                             codes),
             {key: value for key, value in dict(short, domains=[
                 [1, 1, 101, 3, 1, 7, 1, 8, 1]]).items() if key !=
              "channels"}, "core: KeyError: 'channels'")):
        try:
            call(argument)
            case(name, False, "not refused")
        except Refusal as why:
            case(name, cause in str(why), why)
        except Exception as why:  # a rule that crashes, not a refusal
            case(name, False, f"{type(why).__name__}: {why}")
    (scratch / "lib").mkdir()
    for source in ("Binding.v", "Model03Repr.v"):
        shutil.copyfile(REPO / "model/proof" / source, scratch / "lib" /
                        source)
    code, out = rocq(scratch / "lib", "Binding", "Model03Repr")
    case("rocq-library", code == 0, out)
    header = SYNTHETIC
    for old, new in SHIFTED:
        header = header.replace(old, new) if old in header else ""
    moved = tree("codes-follow-header", header, edit_scenario(
        "te-poc", lambda s: s["domains"][1].update(console_input=True)),
        replace_once(LAYOUT, "CONTROL_HART\t\tBE_MVP_C(0)",
                     "CONTROL_HART\t\tBE_MVP_C(6)"))
    code, out = command(moved)
    case("codes-generate", code == 0 and header != "", out)
    for name, root, gives in (("rocq-records", good, SYNTHETIC_GIVES),
                              ("rocq-codes-follow-header", moved,
                               SHIFTED_GIVES)):
        directory = root / OUT
        try:
            (directory / "Check.v").write_text(checks(root, gives),
                                               encoding="utf-8")
        except (OSError, Refusal, Unreadable) as why:
            case(name, False, why)
            continue
        code, out = rocq(directory, "Model03Instances", "Check")
        case(name, code == 0, out)
    check = (moved / OUT / "Check.v").read_text("utf-8") \
        if (moved / OUT / "Check.v").is_file() else ""
    first = "(inv_resources two_guests_inventory) = [(1, "
    (moved / OUT / "Wrong.v").write_text(check.replace(
        first, first[:-3] + "2, "), encoding="utf-8")
    code, out = rocq(moved / OUT, "Wrong")
    case("rocq-wrong-value-refused", code not in (0, 127) and first in check
         and "eq_refl" in out, out)
    bytecode = [str(path) for path in scratch.rglob("__pycache__")]
    case("no-bytecode", not bytecode, bytecode)
    passed = all(results)
    if passed:
        shutil.rmtree(scratch)
    print(f"{label}: {'PASS' if passed else 'FAIL'} cases={len(results)}"
          f"{'' if passed else f' failed={results.count(False)}'}")
    return 0 if passed else 1


def main(argv):
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--root", type=pathlib.Path)
    parser.add_argument("--out", type=pathlib.Path)
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--scratch", type=pathlib.Path)
    args = parser.parse_args(argv[1:])
    if args.self_test:
        if args.root or args.out:
            parser.error("--self-test takes only --scratch")
        return self_test(args.scratch or
                         REPO / "build/model/model03/instances-self-test")
    if args.scratch:
        parser.error("--scratch goes with --self-test")
    root = (args.root or REPO).resolve()
    out = (args.out or root / OUT).resolve()
    if not out.is_relative_to((root / "build").resolve()):
        parser.error(f"--out {out} must lie under {root / 'build'}")
    return run(root, out)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
