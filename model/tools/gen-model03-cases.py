#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
"""
gen-model03-cases.py [--root DIR] [--out DIR]
gen-model03-cases.py --self-test [--scratch DIR]

Purpose: the cases of Architecture Model 0.3's differential check (MVP
M17; planning/architecture-model-0.3.md, 4.8), from one list, written at
each build and never committed, in two forms:

  Model03Cases.v  model03_cases, each case its index, its inventory, and
      its proposal, as model/proof/Model03Repr.v's constructors applied
      to the fields in their records' order;
  model03-cases.h  MODEL03_CASES and model03_cases, each case its name,
      its inventory, and its proposal, as positional initializers of the
      ported header's structures, whose fields have that same order, for
      model/tests/model03-harness.c.

The scenarios are two-guests, te-poc, anchor, and io-service, as the
instances' generator computes them (model/tools/gen-model03-instances.py,
run from the bytes recorded: its compute(), which also gives the bounds
and the ported header's codes). The cases, for each scenario in turn: the
scenario; each kind of KINDS, in order, that applies to it (a kind applies
where it finds what it changes, and changes it); and RANDOM random
defects, each one field of one record set to another value of POOL32 or
POOL64, as WIDTHS gives the field's width in the ported header, drawn by
random.Random(SEED), one generator for the four scenarios. A case is
named SCENARIO, SCENARIO/KIND, or SCENARIO/random-N:RECORD.FIELD=VALUE.
Inputs, each recorded with its SHA-256 in both outputs' header comments:
the instances' generator, and the inputs that its compute() records.

Output: the two files in the output directory (default build/model/model03;
it must lie under the root's build/), each written only when its bytes
change; a line of the counts by group; and last BE_MODEL03_CASES: PASS
cases=N kinds=K inputs=I sha256=<Model03Cases.v's, 12 hex>. Refused, with
a FAIL line and nothing written: a refusal of the instances' computation;
a kind that applies to no scenario; two cases of one name; and a case
with more records in a list than the bound for its C array (BE_MAX_RESOURCES
for resources and their requests, BE_MAX_DOMAINS, BE_MAX_AUTHORITIES,
BE_MAX_CHANNELS). The C compilers that build the harness refuse, under
-Werror, a value that does not fit its field and a record without each
of its fields. --self-test runs the generator on copies of the
repository's inputs, with the instances' generator's synthetic header,
in a scratch directory that it owns (default
build/model/model03/cases-self-test), seeds one defect in each copy, and
compiles the generated module with Rocq (ROCQ, default rocq) against
copies of model/proof/Binding.v and Model03Repr.v. Exit status: 0 PASS;
1 FAIL (a refusal, a file that cannot be written, or a failed self-test
case); 2 usage, or an input that cannot be read (the instances'
generator absent, not UTF-8, or not runnable, or an input of its own).
"""

import argparse
import copy
import hashlib
import importlib.util
import os
import pathlib
import random
import re
import shutil
import subprocess
import sys

sys.dont_write_bytecode = True

REPO = pathlib.Path(__file__).resolve().parents[2]
TAG = "BE_MODEL03_CASES"
MARKER = ".gen-model03-cases-self-test"
GENERATOR = "model/tools/gen-model03-cases.py"
INSTANCES = "model/tools/gen-model03-instances.py"
OUT = "build/model/model03"
MODULE = "Model03Cases.v"
C_HEADER = "model03-cases.h"
SEED = 0x4D17
RANDOM = 20
POOL32 = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 0x1000, 0x3FFF, 0x4000, 2**32 - 1]
POOL64 = POOL32[:-1] + [0x1000 - 8, 0x80000000, 0x102000000,
                        2**64 - 0x1000, 2**64 - 1]
# A case's records, in the order of Model03Repr.v's fields and the ported
# header's: "header" and "proposal" hold the inventory's and the
# proposal's words (the proposal's identifier, vocabulary, and published
# roots, mappings, and active binding); each other key a list of records.
# Each field's width in bits in the ported header (be_u64 and be_size 64;
# be_u32 and an enum 32).
WIDTHS = {"header": [32] * 5, "resources": [32, 64, 64, 32],
          "requests": [32, 64, 64, 32, 32], "domains": [32] * 10,
          "authorities": [32, 64, 32, 32], "channels": [32] * 6,
          "proposal": [64, 32, 64, 64, 32]}
LISTS = (("resources", "mk_resource", "b_max_resources"),
         ("domains", "mk_domain_request", "b_domains"),
         ("requests", "mk_resource_request", "b_max_resources"),
         ("authorities", "mk_authority_request", "b_max_authorities"),
         ("channels", "mk_channel_request", "b_max_channels"))
GROUPS = {"inv": "header", "res": "resource", "prop": "proposal",
          "rq": "request", "dom": "domain", "ch": "channel",
          "au": "authority"}


class Refusal(Exception):
    """An input or a case list that is refused: nothing is written."""


class Unreadable(Exception):
    """An input that cannot be read."""


def load_instances(root):
    """The instances' generator, run from the bytes recorded."""
    path = root / INSTANCES
    try:
        data = path.read_bytes()
        text = data.decode("utf-8")
    except (OSError, UnicodeDecodeError) as why:
        raise Unreadable(f"{INSTANCES}: {why}") from None
    module = importlib.util.module_from_spec(
        importlib.util.spec_from_file_location("model03_instances", path))
    try:
        exec(compile(text, str(path), "exec"), module.__dict__)
        module.compute, module.Refusal, module.Unreadable
    except Exception as why:  # a generator that cannot be run
        raise Unreadable(f"{INSTANCES}: {type(why).__name__}: {why}") \
            from None
    return module, hashlib.sha256(data).hexdigest()


def scenarios(root):
    """(the bounds; the codes' lookup; each scenario's name and records;
    the inputs, each with its SHA-256)."""
    module, digest = load_instances(root)
    try:
        bounds, instances, inputs, codes = module.compute(root)
    except module.Refusal as why:
        raise Refusal(f"{INSTANCES}: {why}") from None
    except module.Unreadable as why:
        raise Unreadable(f"{INSTANCES}: {why}") from None
    def code(name):
        try:
            return codes.value(name)
        except module.Refusal as why:
            raise Refusal(f"{INSTANCES}: {why}") from None
    named = []
    for name, _, _, parts in instances:
        inventory, resources, proposal, domains, requests, authorities, \
            channels, published = parts
        named.append((name, copy.deepcopy({
            "header": inventory, "resources": resources,
            "requests": requests, "domains": domains,
            "authorities": authorities, "channels": channels,
            "proposal": proposal + published})))
    return dict(bounds), code, named, [(INSTANCES, digest), *inputs]


def kinds(code, bound):
    """KINDS: (name, change), in order; change edits a copy of a case and
    returns whether it found what it changes."""
    kind = lambda name: code("BE_RESOURCE_" + name)  # noqa: E731
    frame = lambda name: code("BE_FRAME_" + name)  # noqa: E731
    read, write, execute = (code("BE_RIGHT_" + right) for right in
                            ("READ", "WRITE", "EXECUTE"))
    domain, no_domain = code("BE_DOMAIN_MANAGEMENT"), code("BE_DOMAIN_COUNT")
    protected = code("BE_DOMAIN_PROTECTED")
    wrap = 2 ** bound["b_word_bits"] - bound["b_page"]

    def index(case, key, test):
        return next((at for at, row in enumerate(case[key])
                     if test(case, row)), None)

    def find(case, key, test):
        at = index(case, key, test)
        return None if at is None else case[key][at]

    def ids(case, cls):
        return {row[0] for row in case["requests"] if row[3] == cls}

    def every(case, row):
        return True

    def of_kind(name):
        return lambda case, row: row[3] == kind(name)

    def of_class(*names):
        return lambda case, row: row[3] in {frame(name) for name in names}

    def on(name, rights=None):
        return lambda case, row: row[2] in ids(case, frame(name)) and \
            rights in (None, row[3])

    def first_id(case, name):
        row = find(case, "resources", of_kind(name))
        return row[0] if row else None

    def field(key, test, position, value):
        def change(case):
            row = find(case, key, test)
            if row is None:
                return False
            row[position] = value(case, row) if callable(value) else value
            return row[position] is not None
        return change

    def word(key, position, value):
        def change(case):
            case[key][position] = value
            return True
        return change

    def same(key, position):
        def change(case):
            rows = case[key]
            if len(rows) < 2:
                return False
            rows[1][position] = rows[0][position]
            return True
        return change

    def drop(key, pick):
        def change(case):
            at = pick(case)
            if at is None:
                return False
            del case[key][at]
            return True
        return change

    def empty(key):
        def change(case):
            found, case[key] = bool(case[key]), []
            return found
        return change

    def append(key, limit, make):
        def change(case):
            row = make(case) if len(case[key]) < bound[limit] else None
            if row is not None:
                case[key].append(row)
            return row is not None
        return change

    def swap(case):
        rows = case["channels"]
        if len(rows) < 2:
            return False
        rows[0], rows[1] = rows[1], rows[0]
        return True

    def overlap(case):
        if min(len(case["resources"]), len(case["requests"])) < 2:
            return False
        case["resources"][1][1] = case["resources"][0][1]
        case["requests"][1][1] = case["requests"][0][1]
        return True

    def other_window(case):
        windows = [row[0] for row in case["resources"]
                   if row[3] == kind("GUEST_CODE")]
        row = find(case, "authorities", on("GUEST_CODE"))
        if len(windows) < 2 or row is None:
            return False
        row[2] = windows[1]
        return True

    def gpa_overlap(case):
        rows = case["authorities"]
        for before, after in zip(rows, rows[1:]):
            if before[0] == after[0]:
                after[1] = before[1]
                return True
        return False

    def frame_twice(case):
        rows = case["authorities"]
        return [rows[0][0], rows[0][1] + 0x8000000, *rows[0][2:]] \
            if rows else None

    return [
        ("inv-version", word("header", 0, bound["b_version"] + 1)),
        ("inv-arch", word("header", 1, code("BE_ARCH_COUNT"))),
        ("inv-profile", word("header", 2, code(
            "BE_PROFILE_FIXED_SINGLE_HART_TWO_DOMAIN"))),
        ("inv-control-hart", word("header", 3, bound["b_control_hart"] + 1)),
        ("inv-hart-count", word("header", 4, bound["b_min_harts"] - 1)),
        ("inv-empty", empty("resources")),
        ("res-id-zero", field("resources", every, 0, 0)),
        ("res-size-zero", field("resources", every, 2, 0)),
        ("res-base-misaligned", field("resources", every, 1,
                                      lambda case, row: row[1] + 8)),
        ("res-size-misaligned", field("resources", every, 2,
                                      lambda case, row: row[2] + 8)),
        ("res-wrap", field("resources", of_kind("GUEST_CODE"), 1, wrap)),
        ("res-kind-invalid", field("resources", every, 3,
                                   kind("KIND_COUNT") + 1)),
        ("res-kind-zero", field("resources", every, 3, kind("INVALID"))),
        ("res-duplicate-id", same("resources", 0)),
        ("res-overlap", overlap),
        ("res-root-as-assignable", field("resources", of_kind("ROOT_TABLE"),
                                         3, kind("ASSIGNABLE"))),
        ("res-drop", drop("resources", lambda case: index(
            case, "resources", of_kind("MONITOR_DATA")))),
        ("res-drop-stack", drop("resources", lambda case: index(
            case, "resources", of_kind("TRUSTED_STACK")))),
        ("prop-id-zero", word("proposal", 0, 0)),
        ("prop-vocab-invalid", word("proposal", 1,
                                    code("BE_VOCABULARY_COUNT"))),
        ("prop-vocab-b", word("proposal", 1, code("BE_VOCABULARY_B"))),
        ("prop-published-roots", word("proposal", 2, 1)),
        ("prop-published-mappings", word("proposal", 3, 1)),
        ("prop-published-active", word("proposal", 4, domain)),
        ("prop-no-authority", empty("authorities")),
        ("rq-base-mismatch", field("requests", every, 1, lambda case, row:
                                   row[1] + bound["b_page"])),
        ("rq-size-mismatch", field("requests", every, 2, lambda case, row:
                                   row[2] + bound["b_page"])),
        ("rq-fixed-class-wrong", field("requests", of_class("MONITOR_CODE"),
                                       3, frame("MONITOR_DATA"))),
        ("rq-fixed-owner", field("requests", of_class("MONITOR_CODE"), 4,
                                 domain)),
        ("rq-private-owner-invalid", field("requests", of_class("PRIVATE"),
                                           4, no_domain)),
        ("rq-shared-with-owner", field("requests", of_class("SHARED"), 4,
                                       domain)),
        ("rq-guest-owner-zero", field("requests", of_class("GUEST_CODE"), 4,
                                      code("BE_DOMAIN_INVALID"))),
        ("rq-class-invalid", field("requests", every, 3,
                                   frame("CLASS_COUNT"))),
        ("rq-unknown-resource", field("requests", every, 0, 99)),
        ("rq-duplicate", same("requests", 0)),
        ("rq-guest-on-assignable", field("requests",
                                         of_class("PRIVATE", "SHARED"), 3,
                                         frame("GUEST_CODE"))),
        ("dom-id-invalid", field("domains", every, 0, no_domain)),
        ("dom-id-duplicate", same("domains", 0)),
        ("dom-vcpu-zero", field("domains", every, 1, 0)),
        ("dom-vmid-zero", field("domains", every, 4, 0)),
        ("dom-vmid-limit", field("domains", every, 4, bound["b_vmid_limit"])),
        ("dom-hart-control", field("domains", every, 8,
                                   bound["b_control_hart"])),
        ("dom-hart-same", same("domains", 8)),
        ("dom-hart-beyond-count", field("domains", every, 8, lambda case,
                                        row: case["header"][4] + 1)),
        ("dom-console-2", field("domains", every, 9, 2)),
        ("dom-console-1", field("domains", every, 9, 1)),
        ("dom-root-wrong-kind", field("domains", every, 3, lambda case, row:
                                      first_id(case, "TRUSTED_STACK"))),
        ("dom-stack-wrong-kind", field("domains", every, 5, lambda case,
                                       row: first_id(case, "SAVED_STATE"))),
        ("dom-saved-wrong-kind", field("domains", every, 7, lambda case,
                                       row: first_id(case, "ROOT_TABLE"))),
        ("dom-root-id-same", same("domains", 2)),
        ("dom-root-frame-same", same("domains", 3)),
        ("dom-saved-id-zero", field("domains", every, 6, 0)),
        ("dom-single", drop("domains", lambda case: 1 if len(
            case["domains"]) > 1 else None)),
        ("ch-id-zero", field("channels", every, 0, 0)),
        ("ch-source-is-target", field("channels", every, 2,
                                      lambda case, row: row[1])),
        ("ch-source-rights", field("channels", every, 4, read)),
        ("ch-target-rights", field("channels", every, 5, read | write)),
        ("ch-frame-not-shared", field("channels", every, 3, lambda case,
                                      row: first_id(case, "GUEST_CODE"))),
        ("ch-source-invalid", field("channels", every, 1, no_domain)),
        ("ch-id-duplicate", same("channels", 0)),
        ("ch-frame-duplicate", same("channels", 3)),
        ("ch-swap", swap),
        ("ch-unknown-resource", field("channels", every, 3, 99)),
        ("au-domain-invalid", field("authorities", every, 0, no_domain)),
        ("au-gpa-misaligned", field("authorities", every, 1,
                                    lambda case, row: row[1] + 8)),
        ("au-gpa-wrap", field("authorities", every, 1, wrap)),
        ("au-rights-zero", field("authorities", every, 3, 0)),
        ("au-rights-eight", field("authorities", every, 3, execute << 1)),
        ("au-write-only", field("authorities", every, 3, write)),
        ("au-guest-read-exec", field("authorities", on("GUEST_CODE"), 3,
                                     read | execute)),
        ("au-guest-no-exec", field("authorities", on("GUEST_CODE"), 3,
                                   read | write)),
        ("au-private-exec", field("authorities", on("PRIVATE"), 3,
                                  read | execute)),
        ("au-shared-all-rights", field("authorities",
                                       on("SHARED", read | write), 3,
                                       read | write | execute)),
        ("au-monitor-frame", field("authorities", every, 2, lambda case,
                                   row: case["resources"][0][0])),
        ("au-other-window", other_window),
        ("au-shared-wrong-rights", field("authorities",
                                         on("SHARED", read | write), 3,
                                         read)),
        ("au-gpa-overlap", gpa_overlap),
        ("au-same-frame-twice", append("authorities", "b_max_authorities",
                                       frame_twice)),
        ("au-drop-window", drop("authorities", lambda case: index(
            case, "authorities", on("GUEST_CODE")))),
        ("au-drop-last", drop("authorities", lambda case:
                              len(case["authorities"]) - 1
                              if case["authorities"] else None)),
        ("au-unknown-frame", field("authorities", every, 2, 99)),
        ("au-duplicate", append("authorities", "b_max_authorities",
                                lambda case: list(case["authorities"][0])
                                if case["authorities"] else None)),
        ("au-other-private", field("authorities", on("PRIVATE"), 0,
                                   lambda case, row: domain if row[0] ==
                                   protected else protected)),
        ("au-target-rights", field("authorities", on("SHARED", read), 3,
                                   read | write)),
        ("au-drop-shared", drop("authorities", lambda case: index(
            case, "authorities", on("SHARED")))),
    ]


def random_defect(case, rng):
    """One field of one record set to another value of its width's pool;
    the label names it."""
    names = ["header", "resources", "requests", "domains", "authorities",
             "channels", "proposal"]
    while True:
        key = rng.choice(names)
        if key in ("header", "proposal"):
            row, label = case[key], key
        elif not case[key]:
            continue
        else:
            index = rng.randrange(len(case[key]))
            row, label = case[key][index], f"{key}[{index}]"
        position = rng.randrange(len(row))
        value = rng.choice(POOL32 if WIDTHS[key][position] == 32 else POOL64)
        if value != row[position]:
            row[position] = value
            return f"{label}.{position}={value:#x}"


def make_cases(named, kind_list, bounds):
    """The cases, each its name and its records, in order."""
    rng, cases = random.Random(SEED), []
    applied = {name: 0 for name, _ in kind_list}
    for scenario, base in named:
        cases.append((scenario, base))
        for name, change in kind_list:
            case = copy.deepcopy(base)
            if change(case) and case != base:
                cases.append((f"{scenario}/{name}", case))
                applied[name] += 1
        for count in range(RANDOM):
            case = copy.deepcopy(base)
            label = random_defect(case, rng)
            cases.append((f"{scenario}/random-{count}:{label}", case))
    nowhere = [name for name, count in applied.items() if count == 0]
    if nowhere:
        raise Refusal(f"the kind {nowhere[0]} applies to no scenario")
    names = [name for name, _ in cases]
    if len(set(names)) != len(names):
        raise Refusal("two cases of one name: " + next(
            name for name in names if names.count(name) > 1))
    for name, case in cases:
        for key, _, limit in LISTS:
            if len(case[key]) > bounds[limit]:
                raise Refusal(f"{name}: {len(case[key])} {key}, more than "
                              f"{limit} {bounds[limit]}")
    return cases


def group(name):
    if "/" not in name:
        return "scenario"
    kind = name.split("/", 1)[1]
    return "random" if kind.startswith("random-") else \
        GROUPS[kind.split("-", 1)[0]]


def n(value):
    return str(value) if value < 10 else f"{value:#x}"


def comment(inputs, opener, closer):
    return [opener, " * Copyright (C) 2026 James Morris "
            "<jamorris@linux.microsoft.com>", " *",
            f" * Generated by {GENERATOR} at each build; do not",
            " * edit, and do not commit. The cases of Architecture Model 0.3's",
            " * differential check (planning/architecture-model-0.3.md, 4.8),",
            f" * seed {SEED:#x}. The inputs, each with its SHA-256:",
            *(f" *   {digest}  {path}" for path, digest in inputs), closer]


def render_rocq(cases, inputs):
    def rows(key, constructor, case):
        return "[" + "; ".join(f"{constructor} " + " ".join(map(n, row))
                               for row in case[key]) + "]"
    lines = ["(* SPDX-License-Identifier: GPL-3.0-only *)",
             *comment(inputs, "(*", " *)"), "",
             "From Stdlib Require Import List NArith.",
             "Require Import Model03Repr.", "Import ListNotations.",
             "Local Open Scope N_scope.", "",
             "(* Each case: its index, its inventory, its proposal. *)",
             "Definition model03_cases : list (N * (inventory * proposal)) "
             ":= ["]
    for index, (name, case) in enumerate(cases):
        header, words = case["header"], case["proposal"]
        lists = [rows(key, constructor, case) for key, constructor, _ in
                 LISTS[1:]]
        lines += [f"  (* {index} {name} *)",
                  f"  ({index}, (mk_inventory {' '.join(map(n, header))} "
                  f"{rows('resources', 'mk_resource', case)},",
                  f"    mk_proposal {n(words[0])} {n(words[1])} "
                  f"{' '.join(lists)} {' '.join(map(n, words[2:]))}))"
                  + (";" if index + 1 < len(cases) else "")]
    return "\n".join(lines + ["]."]) + "\n"


def render_c(cases, inputs):
    def rows(key, case):
        return "{ " + ", ".join("{ " + ", ".join(map(n, row)) + " }"
                                for row in case[key]) + " }" \
            if case[key] else "{}"
    lines = ["/* SPDX-License-Identifier: GPL-3.0-only */",
             *comment(inputs, "/*", " */"), "",
             f"#define MODEL03_CASES {len(cases)}U", "",
             "static const struct model03_case model03_cases[MODEL03_CASES] "
             "= {"]
    for name, case in cases:
        header, words = case["header"], case["proposal"]
        lists = [f"{len(case[key])}, {rows(key, case)}" for key, _, _ in
                 LISTS[1:]]
        lines += [f'\t{{ "{name}",',
                  f"\t  {{ {', '.join(map(n, header))}, "
                  f"{len(case['resources'])}, {rows('resources', case)} }},",
                  f"\t  {{ {n(words[0])}, {n(words[1])}, {', '.join(lists)}, "
                  f"{', '.join(map(n, words[2:]))} }} }},"]
    return "\n".join(lines + ["};"]) + "\n"


def build(root):
    """(the cases, the inputs with their SHA-256)."""
    bounds, code, named, inputs = scenarios(root)
    return make_cases(named, kinds(code, bounds), bounds), inputs


def write(out, name, data):
    target = out / name
    if not (target.is_file() and target.read_bytes() == data):
        temporary = out / f".{name}.{os.getpid()}.tmp"
        try:
            with open(temporary, "xb") as stream:
                stream.write(data)
            os.replace(temporary, target)
        finally:
            temporary.unlink(missing_ok=True)


def run(root, out):
    try:
        cases, inputs = build(root)
    except (Refusal, Unreadable) as why:
        print(f"{TAG}: FAIL {why}")
        return 2 if isinstance(why, Unreadable) else 1
    module = render_rocq(cases, inputs).encode("utf-8")
    try:
        out.mkdir(parents=True, exist_ok=True)
        write(out, MODULE, module)
        write(out, C_HEADER, render_c(cases, inputs).encode("utf-8"))
    except OSError as why:
        print(f"{TAG}: FAIL {out}: {why}")
        return 1
    counts = {key: 0 for key in ("scenario", *GROUPS.values(), "random")}
    for name, _ in cases:
        counts[group(name)] += 1
    kinds_seen = {name.split("/", 1)[1] for name, _ in cases
                  if group(name) not in ("scenario", "random")}
    print(f"{TAG}: groups " + " ".join(f"{key}={value}" for key, value in
                                       counts.items()))
    print(f"{TAG}: PASS cases={len(cases)} kinds={len(kinds_seen)} "
          f"inputs={len(inputs)} "
          f"sha256={hashlib.sha256(module).hexdigest()[:12]}")
    return 0


def flat_c(case):
    """A case's numbers in the order that its C initializers hold them."""
    words, numbers = case["proposal"], [*case["header"]]
    for key, _, _ in LISTS:
        if key == "domains":
            numbers += words[:2]
        numbers += [len(case[key]), *(value for row in case[key] for value
                                      in row)]
    return numbers + words[2:]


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
    staging = scratch / "instances"
    (staging / INSTANCES).parent.mkdir(parents=True)
    shutil.copyfile(REPO / INSTANCES, staging / INSTANCES)
    instances, _ = load_instances(staging)
    scenario_files = [f"mvp/scenarios/{name}/scenario.json" for name in
                      instances.SCENARIOS]
    inputs = [INSTANCES, instances.POLICY, instances.LAYOUT,
              instances.HEADER, *scenario_files]
    sources = {path: (REPO / path).read_bytes() for path in inputs
               if path != instances.HEADER}
    sources[instances.HEADER] = instances.SYNTHETIC.encode("utf-8")
    results = []

    def case(name, passed, detail=""):
        results.append(bool(passed))
        print(f"{'ok  ' if passed else 'FAIL'} {name}"
              f"{'' if passed else ': ' + str(detail).strip()[-600:]}")

    def tree(name, edits=()):
        root, files = scratch / name, dict(sources)
        for path, data in edits:
            files[path] = data
        for path, data in files.items():
            if data is not None:
                (root / path).parent.mkdir(parents=True, exist_ok=True)
                (root / path).write_bytes(data)
        return root

    def command(root, *options, tool=__file__):
        done = subprocess.run([sys.executable, "-I", "-B", str(pathlib.Path(
            tool).resolve()), "--root", str(root), *options],
            capture_output=True, text=True, check=False)
        return done.returncode, done.stdout + done.stderr

    def rocq(directory, *modules):
        for module in modules:
            try:
                done = subprocess.run(
                    [rocq_command, "compile", "-q", "-R", str(scratch / "lib"),
                     "", "-R", str(directory), "", f"{module}.v"],
                    cwd=directory, capture_output=True, text=True, check=False)
            except OSError as why:
                return 127, str(why)
            if done.returncode != 0:
                return done.returncode, done.stdout + done.stderr
        return 0, ""

    def recorded(path):
        text = path.read_text(encoding="utf-8") if path.is_file() else ""
        return re.findall(r"^ \* {3}([0-9a-f]{64}) {2}(\S+)$", text, re.M)

    good = tree("good")
    outputs = [good / OUT / MODULE, good / OUT / C_HEADER]
    code, out = command(good)
    case("generate", code == 0 and all(path.is_file() for path in outputs)
         and out.strip().splitlines()[-1].startswith(f"{TAG}: PASS cases="),
         out)
    wanted = [(hashlib.sha256((good / path).read_bytes()).hexdigest(), path)
              for path in inputs]
    case("inputs-recorded", all(recorded(path) == wanted for path in outputs),
         [recorded(path) for path in outputs])
    stamps = [path.stat().st_mtime_ns if path.is_file() else None
              for path in outputs]
    code, out = command(good)
    case("unchanged", code == 0 and None not in stamps and stamps == [
        path.stat().st_mtime_ns for path in outputs], out)
    code, out = command(good, "--out", str(good / "build/second"))
    case("deterministic", code == 0 and all(
        (good / "build/second" / path.name).is_file() and
        (good / "build/second" / path.name).read_bytes() == path.read_bytes()
        for path in outputs if path.is_file()), out)
    code, out = command(good, "--out", str(scratch / "outside"))
    case("out-outside-build", code == 2 and "must lie under" in out and
         not (scratch / "outside").exists(), out)
    (good / "build").mkdir(exist_ok=True)
    (good / "build/blocked").write_text("a file, not a directory\n")
    code, out = command(good, "--out", str(good / "build/blocked"))
    case("out-unwritable", code == 1 and out.startswith(
        f"{TAG}: FAIL {good / 'build/blocked'}"), out)
    usages = [subprocess.run([sys.executable, "-I", "-B", __file__, *words],
                             capture_output=True, text=True, check=False)
              for words in (["--bogus"], ["--self-test", "--root", "x"],
                            ["--scratch", "x"])]
    case("usage", all(done.returncode == 2 and "usage:" in done.stderr
                      for done in usages),
         [done.stderr for done in usages])
    te_poc = (REPO / scenario_files[1]).read_text(encoding="utf-8")
    header = instances.SYNTHETIC
    for name, edits, status, cause in (
            ("instances-refusal", [(scenario_files[1], te_poc.replace(
                '"be-mvp-scenario-v2"', '"be-mvp-scenario-v9"', 1).encode())],
             1, "schema is not one of"),
            ("instances-not-json", [(scenario_files[2], b"{\n")], 2,
             "not JSON"),
            ("instances-absent", [(INSTANCES, None)], 2, INSTANCES),
            ("instances-unrunnable", [(INSTANCES, b"def (\n")], 2,
             "SyntaxError"),
            ("instances-no-compute", [(INSTANCES, b"x = 1\n")], 2,
             "AttributeError"),
            ("code-absent", [(instances.HEADER, header.replace(
                "\tBE_VOCABULARY_COUNT,\n", "", 1).encode())], 1,
             "has no member BE_VOCABULARY_COUNT")):
        root = tree(f"case-{name}", edits)
        code, out = command(root)
        case(name, code == status and len(out.strip().splitlines()) == 1
             and out.startswith(f"{TAG}: FAIL ") and cause in out and
             not (root / OUT / MODULE).exists() and
             not (root / OUT / C_HEADER).exists(), out)
    bounds, lookup, named, _ = scenarios(good)
    kind_list = kinds(lookup, bounds)
    for name, extra, change, cause in (
            ("bound", [], {"b_max_authorities": 6},
             "7 authorities, more than b_max_authorities 6"),
            ("kind-nowhere", [("x-never", lambda one: False)], {},
             "the kind x-never applies to no scenario"),
            ("kind-no-change", [("x-same", lambda one: True)], {},
             "the kind x-same applies to no scenario"),
            ("names-twice", [kind_list[0]], {}, "two cases of one name")):
        try:
            make_cases(named, kind_list + extra, dict(bounds, **change))
            case(name, False, "not refused")
        except Refusal as why:
            case(name, cause in str(why), why)
    tight = dict(bounds, b_max_authorities=7)
    try:
        grown = [name for name, _ in make_cases(named, kinds(lookup, tight),
                                                tight)]
        case("grow-at-bound", all(f"te-poc/{kind}" in grown and
                                  f"anchor/{kind}" not in grown for kind in
                                  ("au-same-frame-twice", "au-duplicate")),
             grown[-1])
    except Refusal as why:
        case("grow-at-bound", False, why)

    def fields(one):
        """Each field of a case: its record, position, value, and width."""
        return [(key if key in ("header", "proposal") else f"{key}[{at}]",
                 position, value, WIDTHS[key][position]) for key in WIDTHS
                for at, row in enumerate([one[key]] if key in (
                    "header", "proposal") else one[key])
                for position, value in enumerate(row)]
    cases = make_cases(named, kind_list, bounds)
    bases, wrong = dict(named), []
    for name, one in cases:
        if group(name) == "random":
            moved = [now for now, was in zip(fields(one), fields(
                bases[name.split("/", 1)[0]])) if now != was]
            record, position, value, width = moved[0] if len(moved) == 1 \
                else (None, None, None, 0)
            if record is None or value not in (
                    POOL32 if width == 32 else POOL64) or not name.endswith(
                        f":{record}.{position}={value:#x}"):
                wrong.append(name)
    case("random-one-field", not wrong and [group(name) for name, _ in
                                            cases].count("random") ==
         RANDOM * len(named), wrong[:3])
    repeated = [(name, len(one["requests"]) == len(bases[name.split(
        "/", 1)[0]]["requests"]) and len({row[0] for row in one["requests"]})
                 == len(one["requests"]) - 1) for name, one in cases
                if name.endswith("/rq-duplicate")]
    case("duplicate-keeps-count", len(repeated) == len(named) and all(
        kept for _, kept in repeated), repeated)
    text = outputs[1].read_text(encoding="utf-8") if outputs[1].is_file() \
        else ""
    blocks = re.findall(r'^\t\{ "([^"]+)",\n(.*?)\n(.*?)\n', text, re.M)
    found = [(name, [int(word, 0) for word in re.findall(
        r"0x[0-9a-f]+|\d+", first + second)])
        for name, first, second in blocks]
    case("c-values", found == [(name, flat_c(one)) for name, one in cases]
         and f"#define MODEL03_CASES {len(cases)}U" in text,
         f"{len(found)} of {len(cases)}")
    (scratch / "lib").mkdir()
    for path in ("model/proof/Binding.v", "model/proof/Model03Repr.v"):
        shutil.copyfile(REPO / path, scratch / "lib" / pathlib.Path(path).name)
    code, out = rocq(scratch / "lib", "Binding", "Model03Repr")
    case("rocq-library", code == 0, out)
    directory = good / OUT
    code, out = command(good, tool=good / INSTANCES)
    places = [index for index, (name, _) in enumerate(cases) if "/" not in name]
    checks = [f"Example base_{name.replace('-', '_')} : nth {index} "
              f"model03_cases (0, ({name.replace('-', '_')}_inventory, "
              f"{name.replace('-', '_')}_proposal)) = ({index}, "
              f"({name.replace('-', '_')}_inventory, "
              f"{name.replace('-', '_')}_proposal)) := eq_refl."
              for index, (name, _) in zip(places, named)]
    (directory / "Check.v").write_text(
        "From Stdlib Require Import List NArith.\nRequire Import Model03Repr "
        "Model03Instances Model03Cases.\nImport ListNotations.\n"
        "Local Open Scope N_scope.\n"
        + "\n".join(checks) + f"\nExample count : length model03_cases = "
        f"{len(cases)}%nat := eq_refl.\n", encoding="utf-8")
    if code == 0:
        code, out = rocq(directory, "Model03Instances", "Model03Cases",
                         "Check")
    case("rocq-cases", code == 0 and len(checks) == len(named), out)
    (directory / "Wrong.v").write_text(
        (directory / "Check.v").read_text(encoding="utf-8").replace(
            f"model03_cases (0, (two_guests", "model03_cases (0, (te_poc", 1)
        .replace("= (0, (two_guests", "= (0, (te_poc", 1), encoding="utf-8")
    code, out = rocq(directory, "Wrong")
    case("rocq-wrong-value-refused", code not in (0, 127) and "eq_refl" in
         out and "te_poc" in (directory / "Wrong.v").read_text(
             encoding="utf-8"), out)
    case("no-bytecode", not list(scratch.rglob("__pycache__")),
         list(scratch.rglob("__pycache__")))
    passed = all(results)
    if passed:
        shutil.rmtree(scratch, ignore_errors=True)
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
        return self_test(args.scratch or REPO / OUT / "cases-self-test")
    if args.scratch:
        parser.error("--scratch goes with --self-test")
    root = (args.root or REPO).resolve()
    out = (args.out or root / OUT).resolve()
    if not out.is_relative_to((root / "build").resolve()):
        parser.error(f"--out {out} must lie under {root / 'build'}")
    return run(root, out)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
