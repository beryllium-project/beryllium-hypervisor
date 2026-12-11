#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
"""The offline policy check and authority report (planning/mvp-m1-plan.md,
"The offline pipeline and the authority report"; work package M1-1; and
planning/mvp-m2-plan.md, that section and "The policy, the labeling, and
the manifest"; work package M2-1).

  policy-check.py --scenario DIR --layout H --report OUT [--negative NAME]
                  [--platform FILE] [--test NAME]
  policy-check.py --self-test | --mutation-test

Purpose: security model v1's Part 3 analyses as pure functions over a
be-mvp-scenario-v2 scenario's policy, labeling, need sets, and manifest
(domains, objects, channels): A1 to A6 and A8 as defined, A7 pass and
vacuous once its vacuity holds. It writes the authority report (Part 4's
schema, the plan's identities, each memory grant's GPA, size, and leaf
flags: map V U A, read R, write W D, execute X) and exits 1, saying why,
on a grant whose source is none, an undeclared flow, or a check not pass
("must not be sealed"); gen-scenario.py imports it and writes no header
unless it passes. --negative NAME applies DIR/negatives/NAME.json and
passes only on exactly the failure it declares. Inputs: DIR/scenario.json;
its policy in Part 2's syntax (type and allow end at ";", class at "}";
"#" comments and blank lines are ignored; anything else fails A1); and
src/mvp-layout.h, whose extents the manifest's must equal, and whose
BE_MVP_CHANNEL_* must be Q1's channel page.
A v3 scenario (M2, Q12) has pages (Q1: page i is the channel page plus i
pages, a channel's or the secret page) with each domain's rights, the
management grants (Q3), the secret, and Q7's inputs. A domain is the
domain-class object its type labels (A2); A3 refuses a domain rule on
the source's type or a non-domain one; A7 holds while domains hold only
pause and terminate; A8 and the grants take the management grants.
Since M9 (planning/mvp-m9-plan.md, D-1 to D-3) the report holds no
measurement: M2's one digest over the protected domain's kernel, DTB,
secret page, and the configuration identity is gone from the monitor,
whose log records each object as placed (mvp/docs/log-profile.md); the
scenario's "measurement" field stays as written, inside the manifest
identity, naming that domain. This module also holds the log profile's
pre-link arithmetic, which tools/gen-scenario.py uses for each image's
expected launch registers: the register recurrence R := SHA-256(R ||
digest) (log_extend(), log_register()) and the console grants'
serialization (console_grants_digest(); the profile's 2.6 and 2.8).
A v4 scenario (M15; security model v1's Revision 5, R5.6 to R5.8) has
v3's fields but the secret and the measurement, and its units (each
one's devices, its registers in a VS domain's G-stage root, its masters
with their recorded reach, its routes, its control and access grants,
and its acts), every other master's kind, and the platform description
that it names (--platform FILE, be-mvp-platform-description-v1), whose
identity, digest() of it, the scenario records, so that the manifest
identity binds it; the description's loader refuses an object that
repeats a key. The class device { drive interrupt reset }: a unit is
labeled once, as a device object, by a type that labels it alone, and is
a subject if it has a master; A3, A5, A6, and the flows read a unit's
type, as a source, as its owner's; A8 takes the unit's grants (derived
null), which the report's units section places. A v4 scenario's check
runs A9 to A13 (R5.7) too: one owner (A9); the reach within the owner,
and within memory (A10); units closed, and assignable (A11); every
device and every master accounted for (A12); routes ending at the owner
(A13). Its report is be-mvp-authority-report-v3: v2's, with
platform_identity, the units, and the other masters. --mutation-test
adds Revision 5's ten failing variants of Instance 4. A negative's edit
whose path begins with "H" changes a copy of the description that
--platform gives, which the scenario then names by its identity.
A v5 scenario (M16; Revision 6, planning/mvp-m16-design.md, 4.3) has
v4's fields but its units, other masters, and description, with its
declared states, its changes, and the extents of its further G-stage
roots; its pages are the union of the states, which A1 to A8 check as
v3's. Its report is be-mvp-authority-report-v4: v2's, with the union,
each state's rights, and each change, of which the check judges the form
alone (gen-scenario.py judges the meaning); its manifest identity's keys
are changes, domains, extents, grants, objects, pages, and states.
A v6 scenario (M18; Revision 7, R7.6; planning/mvp-m18-design.md, 4.3,
4.5, and 4.13) has v3's fields but the secret, with its bindings and its
restart attributes, and declares no secret page, unit, or change of M16's
(Revision 7, Part 4): each refused by name. Its grants name the
vocabulary's functions (pause, terminate, enter, restart), restart only on
a restartable VS domain; a binding gives the bits that its sender may set
in its receiver's word, and, from a restartable sender, a restart bit; a
restartable VS domain's pristine copy is one 4 MiB extent, naturally
aligned, between the staging reserve and the windows. Its policy declares
class domain with restart and class notification { signal }: A2 reads a
VS domain as the notification object of its type; A3 refuses a
notification rule on no other VS domain's type; A5 refuses a bit of a
receiver's word that two bindings, or a binding and a restart bit, give;
A6 also requires S, the signal rules, equal to B, the bindings; A7 admits
the vocabulary; and A8 takes each binding as its sender's notification
grant. Its report is be-mvp-authority-report-v5: v2's, with the bindings
and the copies; its manifest identity's keys are bindings, domains,
grants, measurement, objects, pages, and restartable. --test NAME applies
DIR/test-scenarios/NAME.json (be-mvp-test-scenario-v1), a configuration
of its own that changes the grants, the bindings, the need sets, the
expectations, and the policy's rules alone.
Identities: SHA-256 of the policy's bytes; of the ASCII of json.dumps(
{"channels": C, "domains": D, "objects": O}, sort_keys=True, separators=
(",", ":")) (manifest; v3's domains, grants, measurement, objects, pages,
secret), each domain without its "console_input", a configuration fact
outside the policy (planning/mvp-m7-plan.md, D-5), which the report's
configuration section lists instead (be-mvp-authority-report-v2, M7-4):
each domain's grant, the scenario's and each console variant's, neither a
grant nor in an identity; likewise of the labeling; of the three hex
digests
concatenated, manifest, policy, labeling (configuration); and the MVP core
profile's (planning/mvp-m6-plan.md, D-1 and Q6; core()), the inventory and
proposal the scenario's images link, whose authorities are the grants.
Readings: D, like F, relates distinct types (the widened channel rule
fails A4 alone); a grant's source is each rule allowing one of its
permissions. Trust: it reads its inputs only, and a malformed one refuses
it with no report. Determinism: sorted keys, no time, no path.
"""

import argparse
import collections
import copy
import hashlib
import json
import pathlib
import re
import sys

sys.dont_write_bytecode = True
MVP_DIR = pathlib.Path(__file__).resolve().parents[1]
SECURITY_MODEL = MVP_DIR.parent / "planning" / "security-model-v1.md"
M2_PLAN = MVP_DIR.parent / "planning" / "mvp-m2-plan.md"
SCHEMA, REPORT_SCHEMA = "be-mvp-scenario-v2", "be-mvp-authority-report-v2"
SCHEMA_V3 = "be-mvp-scenario-v3"
SCHEMA_V4 = "be-mvp-scenario-v4"
SCHEMA_V5 = "be-mvp-scenario-v5"
SCHEMA_V6 = "be-mvp-scenario-v6"
REPORT_SCHEMA_V3 = "be-mvp-authority-report-v3"
REPORT_SCHEMA_V4 = "be-mvp-authority-report-v4"
REPORT_SCHEMA_V5 = "be-mvp-authority-report-v5"
PLATFORM_SCHEMA = "be-mvp-platform-description-v1"
NEGATIVE_SCHEMA = "be-mvp-policy-negative-v1"
TEST_SCHEMA = "be-mvp-test-scenario-v1"
# Every field of a v2 scenario; none holds a delegation (A7).
TOP = {"spdx", "copyright", "purpose", "trust", "scope", "schema", "name",
       "platform", "rings", "limits", "policy", "labeling", "need",
       "objects", "channels", "accepted_exits", "domains", "expect",
       "variants", "probes"}
# A v3 scenario's (M2 plan, Q12), still without a delegation, its
# measurement field kept as written (it is in the manifest identity),
# though M9's log records each object on its own; the only domain
# permissions a domain may hold (Q3, A7); and Q1's pages, their fields.
TOP_V3 = TOP - {"channels", "probes"} | {"pages", "grants", "secret",
                                         "measurement"}
MANAGEMENT, PAGES_MAX, PAGE = ("pause", "terminate"), 3, 0x1000
FIELDS = {"secret": {"index", "name", "kind", "gpa", "hpa", "bytes",
                     "reader", "rights"}}
FIELDS["channel"] = FIELDS["secret"] | {"channel", "writer"}
# A v4 scenario's (M15): v3's without the secret and the measurement, with
# the units, the other masters, and its platform description's identity;
# a unit's records (R5.8); its acts; an other master's kinds (I29); and a
# page that one VS domain holds alone.
TOP_V4 = TOP_V3 - {"secret", "measurement"} | {
    "units", "other_masters", "platform_description"}
# A v5 scenario's (M16, planning/mvp-m16-design.md, 4.3): v4's without the
# units, the other masters, and the description, with the declared states,
# the changes, and the extents; the analyses run on its pages, the union.
TOP_V5 = TOP_V4 - {"units", "other_masters", "platform_description"} | {
    "states", "changes", "extents"}
# A v6 scenario's (M18, planning/mvp-m18-design.md, 4.13): v3's without
# the secret, with the bindings and the restart attributes; the
# vocabulary's functions, which its grants and domain rules name (4.5);
# a pristine copy's bytes (4.3); and what it may not declare, by name
# (Revision 7, Part 4).
TOP_V6 = TOP_V3 - {"secret"} | {"bindings", "restartable"}
VOCABULARY, COPY_BYTES = ("pause", "terminate", "enter", "restart"), 0x400000
REFUSED_V6 = {"secret": "a secret page", "units": "a unit",
              "other_masters": "other masters",
              "platform_description": "a platform description",
              "states": "M16's states", "changes": "M16's changes",
              "extents": "M16's extents"}
UNIT = {"name", "owner", "devices", "registers", "masters", "routes",
        "controls", "accesses", "acts", "limit_names_owner"}
ACTS, OTHER = ("quiesce", "clear", "restart"), ("quiesced", "tcb", "limit")
# A labeling object's fields beyond its name, class, and type, by class.
EXTRA = {"memory": {"hpa", "bytes"}, "channel": {"object"}, "device": set()}
FIELDS["private"] = FIELDS["secret"]
# Part 2's object classes for v1, with Revision 5's device class (R5.6),
# and its statements: type and allow end at ";", class at "}".
CLASSES = {"memory": ("read", "write", "execute", "map"),
           "channel": ("send", "receive"),
           "domain": ("enter", "switch_to", "terminate", "pause"),
           "manifest": ("read",), "device": ("drive", "interrupt", "reset")}
# A v6 policy's (Revision 7, R7.6, Part 2): domain gains restart, and
# notification's object names its receiver.
CLASSES_V6 = dict(CLASSES, domain=CLASSES["domain"] + ("restart",),
                  notification=("signal",))
# The platform description's closed lists, and its relations' kinds.
DEVICE_KINDS = {"pci-host", "pci-function", "element", "interrupt-controller",
                "timer-and-ipi", "uart", "rtc", "reset-device",
                "firmware-configuration", "virtio-transport", "flash",
                "window"}
CLOSED = {"level": ("m", "s", "guest"), "who": ("firmware", "boot-chain"),
          "when": ("boot", "run"), "requests": ("read", "write", "message"),
          "reset": ("bounded", "unbounded", "not-established")}
RELATIONS = ("pages", "sources", "identities", "media", "behind", "through",
             "moves", "acts")
FORMS = (("type", re.compile(r"type\s+(\w+)\s*;", re.A)),
         ("class", re.compile(r"class\s+(\w+)\s*\{([\w\s]*)\}", re.A)),
         ("allow", re.compile(r"allow\s+(\w+)\s+(\w+)\s*:\s*(\w+)\s*"
                              r"\{([\w\s]*)\}\s*;", re.A)))
NAME = re.compile(r"(?!(?:type|class|allow)\Z)[A-Za-z_][A-Za-z0-9_]*\Z")
# A memory grant's leaf bits: map V U A, read R, write W D, execute X.
FLAGS = {"map": 0x51, "read": 0x02, "write": 0x84, "execute": 0x08}
RIGHTS = ("read", "write", "execute")
ANALYSES = [f"A{n}" for n in range(1, 9)]
ANALYSES_V4 = [f"A{n}" for n in range(1, 14)]
# Q1's channel page, which src/mvp-layout.h's BE_MVP_CHANNEL_* must be.
CHANNEL = {"CHANNEL_GPA": 0x84000000, "CHANNEL_HPA": 0x118000000,
           "CHANNEL_BYTES": 0x1000}
EXTENTS = {"accepted_image": ("MONITOR_HPA", "CORE_BYTES"),
           "pool": ("POOL_HPA", "POOL_BYTES"),
           "hart_region": ("HART_REGION_HPA", "HART_REGION_BYTES"),
           "mvp_region": ("REGION_HPA", "REGION_BYTES"),
           "staging": ("STAGING_HPA", "BOOT_IMAGE_MAX")}
Rule = collections.namedtuple("Rule", "source target cls perms text")
Policy = collections.namedtuple("Policy", "types classes rules")


class Refused(ValueError):
    """A malformed or misplaced input: no analysis, and no report."""


class IllFormed(ValueError):
    """An ill-formed policy or labeling: A1 fails, nothing downstream."""


def require(condition, message, error=Refused):
    if not condition:
        raise error(message)


def number(value, label, error=Refused):
    """A JSON integer, or a string holding one (hex for addresses)."""
    require(type(value) is int and value >= 0 or isinstance(value, str) and
            re.fullmatch(r"0x[0-9a-f]+|[0-9]+", value),
            f"{label} is not a number: {value!r}", error)
    return value if type(value) is int else int(value, 0)


def positive(value, label):
    """number(), above zero: a size, a page, or a grain of a platform
    description (an extent of no bytes, or a grain that divides nothing,
    breaks its form)."""
    value = number(value, label)
    require(value > 0, f"{label} is zero")
    return value


def digest(value):
    """The SHA-256 of bytes, or of a value's canonical JSON."""
    return hashlib.sha256(value if isinstance(value, bytes) else json.dumps(
        value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def render(report):
    return (json.dumps(report, indent=1, sort_keys=True) + "\n").encode()


def read_layout(path):
    """Every BE_MVP_* literal of mvp-layout.h, as integers."""
    values = {}
    for name, value in re.findall(
            r"^#define\s+BE_MVP_(\w+)\s+BE_MVP_C\((0x[0-9a-fA-F]+|\d+)\)",
            pathlib.Path(path).read_text(encoding="utf-8"), re.M):
        require(name not in values, f"BE_MVP_{name} is defined twice")
        values[name] = int(value, 0)
    return values


def load_platform(data):
    """A platform description's text, parsed; Refused if an object in it
    repeats a key, as the description's own loader refuses it."""
    def unique(pairs):
        keys = [key for key, _ in pairs]
        require(len(set(keys)) == len(keys), "platform description: an "
                f"object repeats a key: {sorted(keys)}")
        return dict(pairs)

    return json.loads(data, object_pairs_hook=unique)


def load(directory):
    """(scenario, policy bytes) from DIR/scenario.json and its policy."""
    directory = pathlib.Path(directory)
    scenario = json.loads((directory / "scenario.json").read_bytes())
    require(isinstance(scenario, dict) and scenario.get("schema") in (
        SCHEMA, SCHEMA_V3, SCHEMA_V4, SCHEMA_V5, SCHEMA_V6) and re.fullmatch(
            r"[a-z0-9][a-z0-9-]*\.te", str(scenario.get("policy"))),
            f"scenario: not a {SCHEMA} scenario naming a .te policy")
    return scenario, (directory / scenario["policy"]).read_bytes()


def parse(text, v6=False):
    """Part 2's concrete syntax as a Policy; IllFormed is A1's failure. A
    v6 policy's classes are CLASSES_V6, which declares domain and
    notification (Revision 7, R7.6, A1)."""
    known = CLASSES_V6 if v6 else CLASSES
    text = re.sub(r"#[^\n]*", "", text)
    stray = re.search(r"[^A-Za-z0-9_ \t\n{};:]", text)
    if stray:
        raise IllFormed(f"line {text.count(chr(10), 0, stray.start()) + 1}: "
                        f"{stray.group()!r} is not in the notation")
    types, classes, rules, position = [], {}, [], 0
    while text[position:].strip():
        position += len(text[position:]) - len(text[position:].lstrip())
        where = text.count("\n", 0, position) + 1

        def fail(condition, message):
            require(condition, f"line {where}: {message}", IllFormed)

        for keyword, form in FORMS:
            match = form.match(text, position)
            if match:
                break
        fail(match, f"{text[position:].split(chr(10))[0]!r} is not a "
             "statement of Part 2's notation")
        position = match.end()
        names = match.groups()[:3 if keyword == "allow" else 1]
        perms = tuple(match.group(match.lastindex).split()) \
            if keyword != "type" else ()
        fail(all(map(NAME.match, names + perms)) and len(set(perms)) == len(
            perms), "a name is a keyword or not a name, or repeats")
        fail(keyword == "allow" or not rules, f"a {keyword} statement after "
             "a rule (Part 2 declares every type and class before rules)")
        if keyword == "allow":
            undeclared = [name for name in names[:2] if name not in types] + \
                [name for name in names[2:] if name not in classes]
            fail(not undeclared, f"{' '.join(undeclared)} is not declared")
            fail(perms and set(perms) <= set(classes[names[2]]),
                 f"{{ {' '.join(perms)} }} is empty or not {names[2]}'s")
            rules.append(Rule(*names, perms, "allow {} {} : {} ".format(
                *names) + f"{{ {' '.join(perms)} }};"))
            continue
        fail(names[0] not in types + list(classes),
             f"{names[0]} is declared twice")
        if keyword == "type":
            types.append(names[0])
            continue
        fail(sorted(perms) == sorted(known.get(names[0], ())),
             f"class {names[0]} {{ {' '.join(perms)} }} is not a "
             f"{'v6' if v6 else 'v1'} class")
        classes[names[0]] = perms
    require(not v6 or {"domain", "notification"} <= set(classes),
            "a v6 policy without class domain or class notification (R7.6, "
            "A1)", IllFormed)
    return Policy(types, classes, rules)


def manifest(scenario):
    """The manifest's domains, objects, and channels, with their numbers."""
    def rows(key, fields, exact=True):
        value = scenario.get(key)
        require(isinstance(value, list) and all(isinstance(row, dict) and (
            set(row) == fields if exact else fields <= set(row))
            for row in value), f"scenario: {key} are not {sorted(fields)}")
        return value

    def rights(value):
        require(isinstance(value, list) and value and
                value == [right for right in RIGHTS if right in value],
                f"scenario: {value!r} is not rights in the order {RIGHTS}")
        return tuple(value)

    def extent(row):
        return {"base": number(row["hpa"], "an hpa"),
                "size": number(row["bytes"], "a size")}

    domains = []
    for index, row in enumerate(rows("domains", {"index", "name", "window"},
                                     False)):
        window = row["window"]
        require(row["index"] == index and type(row["index"]) is int and
                row["name"] == f"G{index}" and isinstance(window, dict) and
                set(window) == {"gpa", "hpa", "bytes", "rights"},
                f"scenario: domains[{index}] is not G{index} with a window")
        domains.append(dict(extent(window), name=row["name"], index=index,
                            gpa=number(window["gpa"], "a gpa"),
                            rights=rights(window["rights"])))
    objects = [dict(extent(row), name=row["name"], owner=row["owner"])
               for row in rows("objects", {"name", "class", "hpa", "bytes",
                                           "owner"})]
    v4 = scenario.get("schema") == SCHEMA_V4
    v5 = scenario.get("schema") == SCHEMA_V5
    v6 = scenario.get("schema") == SCHEMA_V6
    v3 = v4 or v5 or v6 or scenario.get("schema") == SCHEMA_V3
    channels = [] if v3 else [
        dict(row, gpa=number(row["gpa"], "a gpa"),
             writer_rights=rights(row["writer_rights"]),
             reader_rights=rights(row["reader_rights"]))
        for row in rows("channels", {"name", "object", "gpa", "writer",
                                     "reader", "writer_rights",
                                     "reader_rights"})]
    pages, granted = paged(domains, rows, rights, ("channel",) if v6 else (
        "channel", "private" if v4 or v5 else "secret"), VOCABULARY if v6
        else MANAGEMENT) if v3 else ([], [])
    bindings, copies = restarts(rows, domains, granted) if v6 else ([], [])
    # A channel page is its channel's object, the secret page its reader's
    # own (A3's I1).
    objects += [dict(name=p["name"], base=p["base"], size=p["size"],
                     owner=p.get("channel", p["reader"])) for p in pages]
    channels += [dict(name=p["channel"], object=p["name"], gpa=p["gpa"],
                      writer=p["writer"], reader=p["reader"], **{
                          end + "_rights": p["rights"].get(p[end], ())
                          for end in ("writer", "reader")})
                 for p in pages if "channel" in p]
    units, others, described = unit_records(scenario, rights, domains) \
        if v4 else ([], [], None)
    names = [row["name"] for row in domains + objects + channels + units]
    require(all(row["class"] == "memory" for row in scenario["objects"]) and
            all(isinstance(name, str) and NAME.match(name) for name in names
                + [row[key] for row in objects + channels for key in (
                    "owner", "object", "writer", "reader") if key in row])
            and len(set(names)) == len(names), "scenario: an object is not "
            "memory, or the manifest's names are not distinct names")
    return {"domains": domains, "objects": objects, "channels": channels,
            "pages": pages, "grants": granted, "units": units,
            "other_masters": others, "platform_description": described,
            "bindings": bindings, "restartable": copies}


def unit_records(scenario, rights, domains):
    """A v4 manifest's units, its other masters, and the platform
    description that it names (R5.8, "Where the authority is recorded"),
    by their form alone: bind() checks their names against the
    description, and the analyses judge them. Extents are base and size
    (HPA) and gpa, as integers."""
    def rows(value, fields, label, more=()):
        require(isinstance(value, list) and all(
            isinstance(row, dict) and fields <= set(row) <= fields | set(more)
            for row in value), f"scenario: {label} are not {sorted(fields)}")
        return value

    def names(value, label):
        require(isinstance(value, list) and all(
            isinstance(name, str) and name for name in value) and len(
            set(value)) == len(value), f"scenario: {label} are not names")
        return list(value)

    def extents(value, fields, label):
        return [dict(row, base=number(row["hpa"], "an hpa"), size=number(
            row["bytes"], "a size"), rights=rights(row["rights"]), **{
                key: number(row[key], key) for key in ("gpa",) if key in row})
            for row in rows(value, fields | {"hpa", "bytes", "rights"},
                            label)]

    units, count = [], len(domains)
    for at, row in enumerate(rows(scenario.get("units"), UNIT, "units")):
        label, acts = f"units[{at}]", row["acts"]
        require(type(row["owner"]) is int and 0 <= row["owner"] < count and
                isinstance(row["limit_names_owner"], bool) and isinstance(
                    acts, dict) and set(acts) == set(ACTS),
                f"scenario: {label} is not a VS domain's unit with its acts")
        registers = extents(row["registers"], {"domain", "gpa"},
                            f"{label}'s registers")
        masters = [dict(m, reach=extents(m["reach"], {"gpa"},
                                         f"{label}'s reach"),
                        registers=extents(m["registers"], set(),
                                          f"{label}'s reached registers"))
                   for m in rows(row["masters"], {"master", "reach",
                                                  "registers"},
                                 f"{label}'s masters")]
        routes = rows(row["routes"], {"source", "file"}, f"{label}'s routes",
                      {"identity"})
        controls = rows(row["controls"], {"permission", "control"},
                        f"{label}'s control grants")
        accesses = rows(row["accesses"], {"register", "read", "change"},
                        f"{label}'s access grants")
        require(all(type(r["domain"]) is int and 0 <= r["domain"] < count
                    for r in registers) and all(
                    c["permission"] == "reset" for c in controls) and all(
                    isinstance(name, str) and name for name in [
                        m["master"] for m in masters] + [
                        r[key] for r in routes for key in ("source", "file")]
                    + [c["control"] for c in controls] + [
                        a["register"] for a in accesses]),
                f"scenario: {label}'s registers are in no VS domain's root, "
                "a control grant is not of reset, or a record names nothing")
        units.append(dict(
            name=row["name"], owner=row["owner"],
            owner_name=domains[row["owner"]]["name"],
            devices=names(row["devices"], f"{label}'s devices"),
            registers=registers, masters=masters, routes=[dict(
                route, identity=number(route["identity"], "an identity")
                if "identity" in route else None) for route in routes],
            controls=controls, accesses=[dict(access, **{
                key: names(access[key], f"{label}'s access fields")
                for key in ("read", "change")}) for access in accesses],
            acts={key: names(acts[key], f"{label}'s acts") for key in ACTS},
            limit=row["limit_names_owner"]))
    require(units, "scenario: a v4 manifest assigns no unit")
    others = rows(scenario.get("other_masters"), {"master", "kind", "reach"},
                  "other_masters")
    require(all(isinstance(o["master"], str) and o["kind"] in OTHER and (
        o["kind"] != "quiesced" or o["reach"] is None) for o in others),
            f"scenario: an other master is not of a kind of {OTHER}, or a "
            "quiesced one has a reach")
    described = scenario.get("platform_description")
    require(isinstance(described, dict) and set(described) == {
        "name", "sha256"} and isinstance(described["name"], str) and
        re.fullmatch(r"[0-9a-f]{64}", str(described["sha256"])),
        "scenario: platform_description is not a name and a SHA-256")
    return units, others, described


def paged(domains, rows, rights, kinds, vocabulary=MANAGEMENT):
    """A v3 or v4 manifest's pages (Q1) and management grants (Q3),
    checked; their ends are domain indices. gen-scenario.py checks the
    secret and the measurement field. A v6 manifest's grants name the
    VOCABULARY's functions."""
    names, pages = [domain["name"] for domain in domains], []
    grants = rows("grants", {"from", "to", "permissions"})

    def member(value):
        return type(value) is int and 0 <= value < len(names)

    for at, row in enumerate(rows("pages", {"kind", "rights"}, False)):
        ends = [end for end in ("writer", "reader") if end in row]
        require(row["kind"] in kinds and set(row) == FIELDS.get(row["kind"])
                and row["index"] == at
                and type(row["index"]) is int and isinstance(
                    row["rights"], list) and len(row["rights"]) == len(
                    names) and all(member(row[end]) for end in ends),
                f"scenario: pages[{at}] is not a {' or '.join(kinds)} page "
                "with each domain's rights")
        pages.append(dict(row, gpa=number(row["gpa"], "a gpa"),
                          base=number(row["hpa"], "an hpa"),
                          size=number(row["bytes"], "a size"),
                          rights={names[index]: rights(value) for index,
                                  value in enumerate(row["rights"]) if value
                                  != []}, **{end: names[row[end]]
                                             for end in ends}))
    pairs = [(row["from"], row["to"]) for row in grants]
    require(all(map(member, sum(pairs, ()))) and len(set(pairs)) == len(
        pairs) and all(row["permissions"] and row["permissions"] == [
            perm for perm in vocabulary if perm in row["permissions"]]
        for row in grants), f"scenario: a grant is not {vocabulary}")
    return pages, [{"from": names[a], "to": names[b],
                    "permissions": tuple(row["permissions"])}
                   for (a, b), row in zip(pairs, grants)]


def restarts(rows, domains, granted):
    """A v6 manifest's bindings and restart attributes, by VS domain name
    (planning/mvp-m18-design.md, 4.3 and 4.5; Revision 7, Part 4), each by
    its form; structure() places each copy. A binding gives bits, not
    none, of its receiver's 64-bit word, and, from a restartable sender,
    may give one restart bit; a pristine copy is one 4 MiB extent,
    naturally aligned; a grant names two VS domains, and restart only on a
    restartable one."""
    names = [domain["name"] for domain in domains]

    def member(value):
        return type(value) is int and 0 <= value < len(names)

    held = rows("restartable", {"domain", "hpa", "bytes"})
    ends = [row["domain"] for row in held]
    require(all(map(member, ends)) and len(set(ends)) == len(ends),
            "scenario: restartable is not one copy for each of some VS "
            "domains")
    copies = [{"name": names[row["domain"]], "index": row["domain"],
               "base": number(row["hpa"], "an hpa"),
               "size": number(row["bytes"], "a size")} for row in held]
    require(all(c["size"] == COPY_BYTES and not c["base"] % COPY_BYTES
                for c in copies), "scenario: a pristine copy is not "
            f"{COPY_BYTES:#x} bytes, naturally aligned (4.3)")
    restartable = [c["name"] for c in copies]
    require(all(g["from"] != g["to"] for g in granted),
            "scenario: a grant's two ends are one VS domain (4.5)")
    for g in granted:
        require("restart" not in g["permissions"] or g["to"] in restartable,
                f"scenario: {g['from']}'s grant of restart names "
                f"{g['to']}, which is not restartable (4.5)")
    listed = rows("bindings", {"from", "to", "bits"}, False)
    pairs = [(row["from"], row["to"]) for row in listed]
    require(all(set(row) <= {"from", "to", "bits", "restart_bit"} and
                member(row["from"]) and member(row["to"]) and isinstance(
                    row["bits"], str) and re.fullmatch(
                    r"0x[1-9a-f][0-9a-f]{0,15}", row["bits"]) and type(
                    row.get("restart_bit", 0)) is int and 0 <= row.get(
                    "restart_bit", 0) < 64 for row in listed) and len(
        set(pairs)) == len(pairs), "scenario: bindings are not one for each "
        "sender and receiver, with bits, not none, of a 64-bit word in "
        "lower-case hex, and a restart bit from 0 to 63 (4.5)")
    bindings = [{"from": names[row["from"]], "to": names[row["to"]],
                 "bits": int(row["bits"], 16),
                 "restart": row.get("restart_bit")} for row in listed]
    for b in bindings:
        require(b["restart"] is None or b["from"] in restartable,
                f"scenario: {b['from']}'s binding to {b['to']} gives a "
                f"restart bit, and {b['from']} is not restartable (4.5)")
    return bindings, copies


def structure(sealed, layout):
    """The manifest's extents are the layout's, in pages, and disjoint."""
    def fail(condition, message):
        require(condition, f"structure: {message}")

    for name, value in CHANNEL.items():
        fail(layout.get(name) == value,
             f"mvp-layout.h's BE_MVP_{name} is not Q1's {value:#x}")
    page = (CHANNEL["CHANNEL_HPA"], CHANNEL["CHANNEL_BYTES"])
    wanted = {name: (layout[base], layout[size])
              for name, (base, size) in EXTENTS.items()}
    monitor = set(wanted)
    domains, objects, channels = (sealed[key] for key in (
        "domains", "objects", "channels"))
    fail([(d["gpa"], d["base"], d["size"]) for d in domains] == [
        (layout["GUEST_GPA"], layout[f"G{index}_HPA"], layout["GUEST_BYTES"])
        for index in range(2)], "the windows are not the layout's two")
    # Q1's pages: v2's channel page, or v3's page i, the channel page plus
    # i pages: a channel's, or the secret page, its reader's own.
    placed = {p["name"]: p["index"] for p in sealed["pages"]} or {
        c["object"]: 0 for c in channels}
    wanted.update({name: (page[0] + index * PAGE, page[1])
                   for name, index in placed.items()})
    for p in sealed["pages"]:
        fail(p["index"] < PAGES_MAX and p["gpa"] == CHANNEL["CHANNEL_GPA"] +
             p["index"] * PAGE and p.get("writer") != p["reader"],
             f"{p['name']} is not Q1's page {p['index']} with its endpoints")
    for c in channels:
        fail(c["gpa"] == CHANNEL["CHANNEL_GPA"] + placed[c["object"]] * PAGE
             and c["writer"] != c["reader"]
             and {c["writer"], c["reader"]} <= {d["name"] for d in domains}
             and all(c["gpa"] + page[1] <= d["gpa"] or
                     d["gpa"] + d["size"] <= c["gpa"] for d in domains),
             f"{c['name']}'s GPA is not Q1's 0x84000000 outside the windows,"
             " or its endpoints are not two domains")
    for o in objects:
        holders = [c["name"] for c in channels if c["object"] == o["name"]]
        fail((o["owner"] == "monitor") == (o["name"] in monitor) and
             holders == ([] if o["name"] in monitor or o["owner"] in [
                 d["name"] for d in domains] else [o["owner"]]) and
             wanted.get(o["name"]) == (o["base"], o["size"]),
             f"{o['name']} is not the layout's extent of that name, owned "
             "by the monitor, nor Q1's channel page held by its one channel")
    fail(monitor | {c["object"] for c in channels} <= {
        o["name"] for o in objects}, "the manifest lacks a monitor extent "
        "or a channel's page")
    extents = [(d["base"], d["size"], f"{d['name']}'s window")
               for d in domains] + [(o["base"], o["size"], o["name"])
                                    for o in objects] + [
        (c["base"], c["size"], f"{c['name']}'s copy")
        for c in sealed["restartable"]]
    for index, (base, size, name) in enumerate(extents):
        fail(size and not (base | size) & 0xfff, f"{name} is not in pages")
        for other_base, other_size, other in extents[index + 1:]:
            fail(base + size <= other_base or other_base + other_size <= base,
                 f"{name} overlaps {other}")
    # A v6 manifest's pristine copies (planning/mvp-m18-design.md, 4.3),
    # in the free range between the staging reserve and the windows.
    for c in sealed["restartable"]:
        low = layout["STAGING_HPA"] + layout["STAGING_BYTES"]
        fail(low <= c["base"] and c["base"] + c["size"] <= layout["G0_HPA"],
             f"{c['name']}'s copy is not in the free range {low:#x} to "
             f"{layout['G0_HPA']:#x}")
    # A v4 manifest's units: each extent in pages, and in each VS domain's
    # root its window, its pages, and the units' registers apart by GPA.
    for unit in sealed["units"]:
        for r in unit["registers"] + [extent for m in unit["masters"]
                                      for extent in m["reach"] +
                                      m["registers"]]:
            fail(r["size"] and not (r["base"] | r["size"] | r.get(
                "gpa", 0)) & 0xfff, f"{unit['name']}'s extent at "
                f"{r['base']:#x} is not in pages")
    for d in domains if sealed["units"] else []:
        held = [(d["gpa"], d["size"], "its window")] + [
            (p["gpa"], p["size"], p["name"]) for p in sealed["pages"]
            if d["name"] in p["rights"]] + [
            (r["gpa"], r["size"], f"{u['name']}'s registers")
            for u in sealed["units"] for r in u["registers"]
            if r["domain"] == d["index"]]
        for index, (gpa, size, name) in enumerate(held):
            for other_gpa, other_size, other in held[index + 1:]:
                fail(gpa + size <= other_gpa or other_gpa + other_size <= gpa,
                     f"in {d['name']}'s root, {name} overlaps {other}")


def platform_view(h):
    """The platform description (R5.1; be-mvp-platform-description-v1) as
    the analyses read it, keyed by the names that it gives: interrupt
    files; devices with their holders, registers, windows, sources,
    controls, and masters; elements; relations; and what it leaves not
    established. Refused only where its form is broken: a field that the
    analyses read is malformed, a closed list's value is not one of its
    own, or a name names nothing or two things. Every value that the form
    can hold is taken, so that the analyses judge it."""
    def fail(condition, what):
        require(condition, f"platform description: {what}")

    def listed(value, within=None):
        return isinstance(value, list) and all(
            isinstance(item, str) for item in value) and len(set(
                value)) == len(value) and (within is None or set(
                    value) <= set(within))

    fail(isinstance(h, dict) and h.get("schema") == PLATFORM_SCHEMA and
         isinstance(h.get("machine"), str) and
         isinstance(h.get("relations"), dict) and
         set(h["relations"]) == set(RELATIONS) and
         all(isinstance(entries, list) and all(
             isinstance(entry, dict) for entry in entries)
             for entries in h["relations"].values()) and
         all(isinstance(h.get(key), list) for key in (
             "interrupt_files", "devices", "elements", "not_established")),
         f"not a {PLATFORM_SCHEMA} description")
    view = {"name": h["machine"], "identity": digest(h), "grain": positive(
        h.get("page"), "its page"), "files": {}, "devices": {},
        "registers": {}, "windows": {}, "controls": {}, "sources": {},
        "masters": {}, "elements": {}, "relations": [], "unsettled": []}
    for f in h["interrupt_files"]:
        fail(isinstance(f, dict) and isinstance(f.get("name"), str) and
             f["name"] not in view["files"] and type(f.get("hart")) is int
             and f.get("level") in CLOSED["level"],
             f"the interrupt file {f!r} is malformed")
        view["files"][f["name"]] = dict(
            hart=f["hart"], level=f["level"], base=number(
                f.get("base"), "a file's base"), size=positive(
                f.get("size"), "a file's size"))
    sources = {}
    for d in h["devices"]:
        name = d.get("name") if isinstance(d, dict) else None
        fail(isinstance(name, str) and name not in view["devices"] and
             str(d.get("kind")) in DEVICE_KINDS and
             isinstance(d.get("boot_source"), dict) and
             isinstance(d["boot_source"].get("is"), bool) and
             isinstance(d.get("identities"), dict) and
             all(isinstance(d.get(key), list) for key in (
                 "registers", "windows", "sources", "controls", "holders"))
             and all(isinstance(x, dict) and x.get("who") in CLOSED["who"]
                     and x.get("when") in CLOSED["when"]
                     for x in d["holders"]) and
             (d.get("master") is None or isinstance(d["master"], dict)),
             f"the device {name!r} is malformed")
        view["devices"][name] = dict(
            kind=d["kind"], boot=d["boot_source"]["is"],
            identities=d["identities"],
            holders=[(x["who"], x["when"]) for x in d["holders"]])
        for w in d["windows"]:
            key = f"{name}:{w.get('name')}" if isinstance(w, dict) else None
            fail(isinstance(w, dict) and isinstance(w.get("name"), str) and
                 key not in view["windows"], f"the window {key!r} is "
                 "malformed")
            view["windows"][key] = (number(w.get("base"), "a window's base"),
                                    positive(w.get("size"),
                                             "a window's size"))
        for r in d["registers"]:
            placed = isinstance(r, dict) and "placed_by" in r
            key = f"{name}:{r.get('name')}" if isinstance(r, dict) else None
            fail(isinstance(r, dict) and isinstance(r.get("name"), str) and
                 key not in view["registers"] and
                 isinstance(r.get("state_of_i32"), bool) and (
                     listed(r.get("windows")) and r["windows"] != []
                     if placed else "base" in r),
                 f"the register {key!r} is malformed")
            view["registers"][key] = dict(
                device=name, state=r["state_of_i32"], size=positive(
                    r.get("size"), "a register's size"), base=None if placed
                else number(r["base"], "a register's base"),
                windows=r["windows"] if placed else [])
        # A source that two devices can raise is under each, by one name
        # and with every field equal; a device lists it once.
        for s in d["sources"]:
            fail(isinstance(s, dict) and isinstance(s.get("name"), str) and
                 s["name"] and s.get("kind") in ("wired", "message") and
                 sources.get(s["name"], s) == s and
                 name not in view["sources"].get(s["name"], ()),
                 f"the source {s.get('name')!r} of {name} is malformed, "
                 "listed twice, or another source's name")
            sources[s["name"]] = s
            view["sources"].setdefault(s["name"], set()).add(name)
        for c in d["controls"]:
            fail(isinstance(c, dict) and isinstance(c.get("name"), str) and
                 c["name"] not in view["controls"] and
                 f"{name}:{c.get('extent')}" in view["registers"] and
                 listed(c.get("affects")) and c["affects"] != [],
                 f"a control of {name} is malformed, or is in no register "
                 "of it")
            view["controls"][c["name"]] = dict(
                device=name, register=f"{name}:{c['extent']}",
                affects=set(c["affects"]))
        m = d.get("master")
        fail(m is None or listed(m.get("requests"), CLOSED["requests"]) and
             listed(m.get("passes")) and m.get("reset") in CLOSED["reset"]
             and all(isinstance(m.get(key), bool) for key in (
                 "picks_identity", "translated", "fetch_marked")),
             f"the master {name} is malformed")
        if m is not None:
            view["masters"][name] = dict(
                requests=set(m["requests"]), passes=list(m["passes"]),
                picks=m["picks_identity"], translated=m["translated"],
                fetch=m["fetch_marked"], reach=m.get("reach"),
                reset=m["reset"])
    devices, registers = view["devices"], view["registers"]
    for e in h["elements"]:
        fail(isinstance(e, dict) and isinstance(e.get("name"), str) and
             e["name"] not in view["elements"] and
             str(e.get("device")) in devices and
             listed(e.get("passes"), devices) and
             listed(e.get("does_not_pass"), devices) and
             listed(e.get("applies"), CLOSED["requests"]),
             f"the element {e.get('name')!r} is malformed or names a device "
             "that it has not")
        view["elements"][e["name"]] = dict(
            device=e["device"], passes=set(e["passes"]),
            not_passed=set(e["does_not_pass"]), applies=set(e["applies"]),
            grain=positive(e.get("grain"), "an element's grain"))
    for key, c in view["controls"].items():
        fail(c["affects"] <= set(devices) and key not in view["sources"],
             f"the control {key} affects a device that the description has "
             "not, or is a source's name")
    for key, r in registers.items():
        fail(set(r["windows"]) <= set(view["windows"]),
             f"a window of {key} is none of the description's")
        r["windows"] = [view["windows"][w] for w in r["windows"]]
    fail(all(set(m["passes"]) <= set(view["elements"])
             for m in view["masters"].values()) and
         all(set(d["identities"]) <= set(view["elements"])
             for d in devices.values()),
         "a master passes, or a device has an identity at, an element "
         "that the description has not")
    # Shared pages, sources, and identities are derived from the devices
    # (A11), as the description's own generator derives them; through
    # names a device, a source of it, and what that source passes; acts, a
    # control and what it affects; media, behind, and moves, their devices.
    def through(e):
        return isinstance(e.get("device"), str) and str(e.get(
            "source")) in view["sources"] and e["device"] in view[
                "sources"][e["source"]] and listed(e.get("passes"), devices)

    def act(e):
        return str(e.get("control")) in view["controls"] and listed(e.get(
            "affects"), devices)

    def joined(e):
        return listed(e.get("devices"), devices) and len(
            e["devices"]) > 1 and e["devices"] == sorted(e["devices"])

    form = {"through": through, "acts": act, "media": joined,
            "behind": joined, "moves": joined}
    for kind, test in form.items():
        for entry in h["relations"][kind]:
            fail(test(entry), f"a relation of {kind} is malformed or names "
                 "what the description has not")
            view["relations"].append(dict(entry, kind=kind))
    for entry in h["not_established"]:
        fail(isinstance(entry, dict) and isinstance(entry.get("id"), str) and
             ("devices" not in entry or listed(entry["devices"], devices)),
             "a fact that it leaves not established is malformed")
        view["unsettled"].append((entry["id"], set(entry.get(
            "devices", devices))))
    return view


def bind(sealed, view):
    """A v4 manifest's names against the platform description: the
    scenario records its name and identity, and every device, master,
    source, file, control, and register that a record names is the
    description's; Refused otherwise. What the records do with them is
    the analyses'."""
    def fail(condition, message):
        require(condition, f"bind: {message}")

    fail(sealed["platform_description"] == {
        "name": view["name"], "sha256": view["identity"]},
         f"platform_description is not {view['name']} at {view['identity']}")
    for u in sealed["units"]:
        fail(set(u["devices"]) <= set(view["devices"]),
             f"{u['name']} names a device that the description has not")
        fail(sorted(m["master"] for m in u["masters"]) == sorted(
            d for d in u["devices"] if d in view["masters"]),
             f"{u['name']}'s masters are not one record for each master of "
             "its devices")
        fail(all(r["source"] in view["sources"] and r["file"] in view[
            "files"] for r in u["routes"]), f"{u['name']}'s routes name a "
             "source or a file that the description has not")
        fail(all(c["control"] in view["controls"] for c in u["controls"])
             and all(c in view["controls"] for act in u["acts"].values()
                     for c in act), f"{u['name']}'s control grants or acts "
             "name a control that the description has not")
        fail(all(a["register"] in view["registers"] for a in u["accesses"]),
             f"{u['name']}'s access grants name a register that the "
             "description has not")
    fail(all(o["master"] in view["masters"] for o in sealed["other_masters"]),
         "other_masters names what is no master of the description")


def label(sealed, labeling, policy):
    """A1's labeling half: ({subject: type}, [object]), each labeled once."""
    def fail(condition, message):
        require(condition, message, IllFormed)

    fail(isinstance(labeling, dict) and set(labeling) == {"subjects",
                                                          "objects"} and
         all(isinstance(value, list) for value in labeling.values()),
         "the labeling is not lists of subjects and objects")
    named = {o["name"]: o for o in sealed["objects"]}
    config = {("subject", name): {"name": name, "index": index}
              for name, index in [("monitor", None)] + [
                  (d["name"], d["index"]) for d in sealed["domains"]]}
    config.update({("memory", o["base"], o["size"]): o for o in [
        {"owner": d["name"], "base": d["base"], "size": d["size"]}
        for d in sealed["domains"]] + sealed["objects"]})
    config.update({("channel", c["name"]): dict(
        named[c["object"]], name=c["name"], owner=c["name"],
        object=c["object"]) for c in sealed["channels"]})
    # A unit: an object of class device, and a subject if it has a master.
    config.update({("device", u["name"]): {
        "name": u["name"], "owner": u["owner_name"],
        "master": bool(u["masters"])} for u in sealed["units"]})
    found, entries = {}, [("subject", entry) for entry in labeling[
        "subjects"]] + [("object", entry) for entry in labeling["objects"]]
    for group, entry in entries:
        fail(isinstance(entry, dict) and NAME.match(str(entry.get("name")))
             and isinstance(entry["name"], str) and entry.get("type") in
             policy.types, f"the labeling's {entry!r} is malformed or of an "
             "undeclared type")
        name, cls, index = entry["name"], entry.get("class"), entry.get(
            "domain_index")
        key = ("subject", name) if group == "subject" else (
            "memory", number(entry.get("hpa"), "an hpa", IllFormed),
            number(entry.get("bytes"), "a size", IllFormed)) \
            if cls == "memory" else (
                "device" if cls == "device" else "channel", name)
        item = config.get(key, {})
        fail((set(entry) - {"domain_index"} == {"name", "type"}
              if group == "subject" else cls in ("memory", "channel",
                                                 "device") and
              set(entry) == {"name", "class", "type"} | EXTRA[cls]) and
             item and key not in found and name not in [
                 other["name"] for other in found.values()] and
             item.get("name", name) == name and index == item.get("index")
             and type(index) is type(item.get("index")) and
             item.get("object") == entry.get("object"),
             f"the labeling's {name} is malformed, or labels nothing of the "
             "configuration, or labels it twice or under another name")
        found[key] = dict(item, name=name, cls=key[0], type=entry["type"])
    unlabeled = [o.get("name") or f"{o['owner']}'s window"
                 for key, o in config.items() if key not in found]
    fail(not unlabeled, f"{', '.join(unlabeled)} is not labeled")
    for key, unit in found.items():
        if key[0] == "device":
            others = [o["name"] for other, o in found.items()
                      if other != key and o["type"] == unit["type"]]
            fail(not others, f"{unit['type']} labels {unit['name']} and "
                 f"{', '.join(others)}: a unit's type labels it alone")
    return ({o["name"]: o["type"] for key, o in found.items()
             if key[0] == "subject" or key[0] == "device" and o["master"]},
            [o for key, o in found.items() if key[0] != "subject"])


def verdict(found, detail):
    return ("fail", "; ".join(found)) if found else ("pass", detail)


def a2(policy, subjects, objects, v6=False):
    # Each domain is the object of class domain that its own type labels,
    # and in v6 of class notification (R7.6, A2); a unit is an object of
    # class device (R5.6), never a domain.
    units = {item["name"] for item in objects if item["cls"] == "device"}
    labels = [(item["cls"], item["type"]) for item in objects] + [
        (cls, kind) for name, kind in subjects.items()
        if name != "monitor" and name not in units
        for cls in (("domain", "notification") if v6 else ("domain",))]
    return verdict([f"{rule.text}: its source labels no subject"
                    if rule.source not in subjects.values() else
                    f"{rule.text}: its target labels no {rule.cls} object"
                    for rule in policy.rules
                    if rule.source not in subjects.values() or
                    (rule.cls, rule.target) not in labels],
                   f"{len(policy.rules)} rules, each reachable under the "
                   "labeling")


def a3(policy, subjects, objects, sealed, owner_of):
    held = collections.defaultdict(set)
    for domain in sealed["domains"]:
        held[subjects[domain["name"]]].add(domain["name"])
    private = {(item["type"], item["owner"]) for item in objects
               if item["owner"] in subjects and item["owner"] != "monitor"}
    monitor = {item["type"] for item in objects if item["owner"] == "monitor"}
    memory, channel = collections.defaultdict(set), set()
    # Storage over owners (R5.7): a unit's type, as a source, is its
    # owner's; its channel rules are refused below.
    for rule in policy.rules:
        if rule.cls == "memory":
            memory[rule.target].add(owner_of.get(rule.source, rule.source))
        elif rule.cls == "channel":
            channel.add((rule.source, rule.target))
    found = []
    for rule in policy.rules:
        owners = held.get(rule.source, set())
        if owners and rule.target in monitor:
            found.append(f"{rule.text} gives a domain type a permission on "
                         f"{rule.target}, which labels monitor memory (I2)")
        if owners and rule.cls == "memory" and "map" in rule.perms and any(
                kind == rule.target and owner != domain
                for kind, owner in private for domain in owners):
            found.append(f"{rule.text} maps another domain's private type "
                         "(I1)")
        if rule.cls == "channel" and rule.source not in memory[rule.target]:
            found.append(f"{rule.text} declares a channel with no storage")
        if owners and rule.cls == "domain" and rule.target not in set(
                held) - {rule.source}:
            found.append(f"{rule.text} gives a domain type a domain "
                         "permission on its own type or on a non-domain one")
        # A v6 receiver is another VS domain (R7.6, A3).
        if rule.cls == "notification" and rule.target not in set(held) - {
                rule.source}:
            found.append(f"{rule.text} gives a type a notification on its "
                         "own type or on a non-domain one")
        if rule.source in owner_of and (rule.cls != "memory" or not set(
                rule.perms) <= {"read", "write"}):
            found.append(f"{rule.text} gives a unit's type more than read "
                         "or write on memory (R5.6)")
        if rule.cls == "memory" and rule.target in owner_of:
            found.append(f"{rule.text} makes a unit's registers memory "
                         "(R5.6)")
        if rule.source in owner_of and rule.target in monitor:
            found.append(f"{rule.text} gives a unit's type a permission on "
                         f"{rule.target}, which labels monitor memory")
    found += [f"{target} is storage {len(sources)} sources hold, with no "
              f"channel rule for {source}"
              for target, sources in sorted(memory.items())
              for source in sorted(sources)
              if len(sources) > 1 and (source, target) not in channel]
    domains = any(rule.cls == "domain" for rule in policy.rules)
    notices = any(rule.cls == "notification" for rule in policy.rules)
    return verdict(found, "no domain type holds a permission on monitor "
                   "memory or map on another domain's private type; every "
                   "channel rule has its storage, and all shared storage "
                   "its channel rules" + ("; every domain rule names another "
                                          "domain's type" if domains else "")
                   + ("; every notification rule names another domain's "
                      "type" if notices else "")
                   + ("; over owners, and each unit's type holds read or "
                      "write on memory alone, none on monitor memory, and "
                      "no memory rule targets it" if owner_of else ""))


def a4(policy, needs):
    sets, found = {}, []
    for entry in needs if isinstance(needs, list) else [needs]:
        try:
            key, perms = (entry["source"], entry["target"], entry["class"]), \
                entry["permissions"]
            require(set(entry) == {"source", "target", "class", "permissions"}
                    and key not in sets and set(key[:2]) <= set(policy.types)
                    and perms and len(set(perms)) == len(perms) and
                    set(perms) <= set(policy.classes[key[2]]), "")
            sets[key] = set(perms)
        except (Refused, KeyError, TypeError):
            found.append(f"the need entry {entry!r} is not one set of "
                         "declared names")
    for rule in policy.rules:
        need = sets.get((rule.source, rule.target, rule.cls))
        if need is None:
            found.append(f"{rule.text} has no need set")
        elif not set(rule.perms) <= need:
            extra = " ".join(perm for perm in rule.perms if perm not in need)
            found.append(f"{rule.text} grants {extra} outside its need set")
    return verdict(found, f"{len(policy.rules)} rules, each within its need "
                   "set")


def a5(policy, owner_of, bindings=()):
    # Over owners (R5.7); and each type that a unit reaches, if not shared;
    # and each bit of a v6 receiver's word one sender's, a binding's bits or
    # a restart's bit (R7.6, A5; I51 (b)).
    writers = collections.defaultdict(set)
    readers = collections.defaultdict(set)
    for rule in policy.rules:
        for perm, table in (("write", writers), ("read", readers)):
            if rule.cls == "memory" and perm in rule.perms:
                table[rule.target].add(owner_of.get(rule.source, rule.source))
    shared = sorted(target for target in writers if any(
        reader != writer for writer in writers[target]
        for reader in readers[target]))
    reached = collections.defaultdict(set)
    for rule in policy.rules:
        if rule.cls == "memory" and rule.source in owner_of and \
                rule.target not in shared:
            reached[rule.target].add(rule.source)
    words = collections.defaultdict(list)
    for b in bindings:
        words[b["to"]].append((b["bits"], f"{b['from']}'s bits"))
        if b["restart"] is not None:
            words[b["to"]].append((1 << b["restart"],
                                   f"{b['from']}'s restart bit"))
    shares = [f"{one} and {two} share bits {x & y:#x} of {to}'s word, and "
              "each bit has one sender (I51 (b))"
              for to, given in words.items()
              for at, (x, one) in enumerate(given)
              for y, two in given[at + 1:] if x & y]
    static = [f"binding {b['from']} -> {b['to']}: static, not revocable, "
              "one sender for each bit" for b in bindings]
    return verdict([f"{target} is shared writable storage with "
                    f"{len(writers[target])} writers "
                    f"({', '.join(sorted(writers[target]))}) and no "
                    "revocation path; a static instance admits one (V3)"
                    for target in shared if len(writers[target]) > 1] +
                   shares,
                   "; ".join([f"{target}: static, not revocable, single "
                              f"writer {min(writers[target])}"
                              for target in shared] + [
                       f"{target}: reached by {', '.join(sorted(units))}, "
                       "not shared over owners"
                       for target, units in sorted(reached.items())] +
                       static) or "no shared writable storage")


def a6(policy, owner_of, signals=None):
    def relation(cls, first, second):
        # {(s1, s2): targets}, s1 != s2: F (write, read), D (send, receive),
        # over owners (R5.7).
        out = collections.defaultdict(set)
        for one in policy.rules:
            for two in policy.rules:
                ends = tuple(owner_of.get(rule.source, rule.source)
                             for rule in (one, two))
                if one.cls == two.cls == cls and one.target == two.target \
                        and ends[0] != ends[1] and first in one.perms \
                        and second in two.perms:
                    out[ends].add(one.target)
        return out

    def closure(pairs):
        out, more = set(pairs), True
        while more:
            more = {(a, d) for a, b in out for c, d in out if b == c} - out
            out |= more
        return out

    flows = relation("memory", "write", "read")
    channels = relation("channel", "send", "receive")
    full_flows, full_channels = closure(flows), closure(channels)
    found = [f"F+ holds {a} -> {b} outside D+, an undeclared flow" + (
        f" through {', '.join(sorted(flows[(a, b)]))}" if (a, b) in flows
        else "") for a, b in sorted(full_flows - full_channels)]
    found += [f"D+ holds {a} -> {b} outside F+, a declared channel with no "
              "storage" for a, b in sorted(full_channels - full_flows)]
    named = ["{" + ", ".join(f"({a}, {b})" for a, b in sorted(pairs)) + "}"
             for pairs in (flows, channels)]
    detail = (f"F = D = {named[1]}" if named[0] == named[1] else
              f"F = {named[0]}, D = {named[1]}") + "; F+ = D+"
    if signals is not None:
        # A v6 scenario's notifications (R7.6, A6): S, the signal rules, and
        # B, the bindings, each a relation of types, equal; each binding
        # with no rule and each rule with no binding by name, apart from
        # F's and D's findings.
        rules, bound = signals
        found += [f"{bound[pair]} has no signal rule, from {pair[0]} on "
                  f"{pair[1]}" for pair in sorted(set(bound) - set(rules))]
        found += [f"{rules[pair]} signals with no binding"
                  for pair in sorted(set(rules) - set(bound))]
        detail += "; S = B = {" + ", ".join(
            f"({a}, {b})" for a, b in sorted(bound)) + "}"
    return verdict(found, detail)


def signals(policy, subjects, sealed):
    """A6's two relations of notifications in v6 (R7.6), each {(type,
    type): what names it}: S, each signal rule's source and target, where
    the target labels a VS domain; B, each sealed binding's sender's type
    and its receiver's."""
    domains = {subjects[domain["name"]] for domain in sealed["domains"]}
    rules, bound = {}, {}
    for rule in policy.rules:
        if rule.cls == "notification" and rule.target in domains:
            rules.setdefault((rule.source, rule.target), rule.text)
    for b in sealed["bindings"]:
        bound.setdefault((subjects[b["from"]], subjects[b["to"]]),
                         f"the binding {b['from']} -> {b['to']}")
    return rules, bound


def a7(policy, subjects, sealed, vocabulary=MANAGEMENT):
    # In v6, the vocabulary's functions, none of which makes a grant (R7.6).
    held = {subjects[domain["name"]] for domain in sealed["domains"]}
    rules = [rule for rule in policy.rules
             if rule.cls == "domain" and rule.source in held]
    v6 = vocabulary != MANAGEMENT
    held_only = ("domains hold only functions of the vocabulary, none of "
                 "which makes a grant, and" if v6 else "domains hold only "
                 "pause and terminate, which make no grant, and")
    return verdict([f"not vacuous: {rule.text} gives a domain the domain "
                    f"permission {perm}, " + (
                        "which names no function of the vocabulary" if v6
                        else "and A7's request vocabulary does not exist")
                    for rule in rules for perm in rule.perms
                    if perm not in vocabulary], "vacuous: " + (
        held_only if rules else "no domain holds a domain permission and") +
        " no delegation exists")


def grants(policy, subjects, objects, sealed):
    """[(grant, permissions no rule allows)]: each domain's window, its
    pages and channel endpoints, then its management grants (v3), and its
    bindings, each a notification grant (v6)."""
    named = {item["name"]: item for item in objects}
    ends = {c["object"]: c for c in sealed["channels"]}
    pages = sealed["pages"] or [
        {"name": c["object"], "gpa": c["gpa"], "rights": {
            c["writer"]: c["writer_rights"], c["reader"]: c["reader_rights"]}}
        for c in sealed["channels"]]

    def grant(subject, item, cls, perms, gpa):
        key = (subjects[subject], item["type"], cls)
        allows = [rule for rule in policy.rules if set(rule.perms) & set(
            perms) and (rule.source, rule.target, rule.cls) == key]
        missing = [perm for perm in perms
                   if not any(perm in rule.perms for rule in allows)]
        flags = sum(FLAGS[perm] for perm in perms) if gpa is not None else 0
        return {"subject": subject, "object": item["name"], "class": cls,
                "permissions": sorted(perms), "derived": None if gpa is None
                else {"gpa": f"{gpa:#x}", "size": f"{item['size']:#x}",
                      "flags": f"{flags:#x}"},
                "source": "none" if missing else
                " ".join(rule.text for rule in allows)}, missing

    out = []
    for domain in sealed["domains"]:
        name = domain["name"]
        window = next(item for item in objects if (
            item["owner"], item.get("base")) == (name, domain["base"]))
        out.append(grant(name, window, "memory", ("map",) + domain["rights"],
                         domain["gpa"]))
        for page in pages:
            c = ends.get(page["name"])
            if name in page["rights"]:
                out.append(grant(name, named[page["name"]], "memory",
                                 ("map",) + page["rights"][name],
                                 page["gpa"]))
            out += [grant(name, named[c["name"]], "channel", (perm,), None)
                    for role, perm in (("writer", "send"),
                                       ("reader", "receive"))
                    if c and c[role] == name]
        out += [grant(name, {"name": g["to"], "type": subjects[g["to"]]},
                      "domain", g["permissions"], None)
                for g in sealed["grants"] if g["from"] == name]
        out += [grant(name, {"name": b["to"], "type": subjects[b["to"]]},
                      "notification", ("signal",), None)
                for b in sealed["bindings"] if b["from"] == name]
    # Then each unit's (R5.7, A8): its registers in a root, its routes, its
    # control and access grants, and each master's reached registers and
    # recorded reach, whose subject is the unit; a register's leaf rights
    # are read and write alone, so execute is allowed by no rule.
    def drive(rights):
        return ("drive",) + ("execute",) * ("execute" in rights)

    for unit in sealed["units"]:
        item, owner = named[unit["name"]], unit["owner_name"]
        out += [grant(sealed["domains"][r["domain"]]["name"], item, "device",
                      drive(r["rights"]), None) for r in unit["registers"]]
        out += [grant(owner, item, "device", (perm,), None)
                for perm, key in (("interrupt", "routes"),
                                  ("reset", "controls"),
                                  ("drive", "accesses"))
                for _ in unit[key]]
        for m in unit["masters"]:
            out += [grant(owner, item, "device", drive(r["rights"]), None)
                    for r in m["registers"]]
            out += [grant(unit["name"], target, "memory", extent["rights"],
                          None) for extent in m["reach"]
                    for target in cover(extent, objects)]
    return out


def cover(extent, objects):
    """The labeled memory objects that an extent (HPA) meets, by base, and
    then each part of it that meets none, as an object that no type
    labels."""
    start, end = extent["base"], extent["base"] + extent["size"]
    met = sorted((o for o in objects if o["cls"] == "memory" and
                  o["base"] < end and start < o["base"] + o["size"]),
                 key=lambda o: o["base"])
    gaps, at = [], start
    for o in met + [{"base": end, "size": 0}]:
        if o["base"] > at:
            gaps.append({"name": f"unlabeled {at:#x}+{o['base'] - at:#x}",
                         "type": None, "base": at, "size": o["base"] - at})
        at = max(at, o["base"] + o["size"])
    return met + gaps


def flows(granted, sealed):
    """One subject's write and another's read of one object; declared if a
    channel names it in that direction. A unit's grant is its owner's
    (R5.7), and a flow is listed once."""
    owner, out = {u["name"]: u["owner_name"] for u in sealed["units"]}, []
    for name in dict.fromkeys(grant["object"] for grant in granted
                              if grant["class"] == "memory"):
        held = [dict(grant, subject=owner.get(grant["subject"], grant[
            "subject"])) for grant in granted if grant["object"] == name]
        out += [{"from_subject": w["subject"], "to_subject": r["subject"],
                 "via_object": name, "declared": "yes" if (
                     name, w["subject"], r["subject"]) in [
                     (c["object"], c["writer"], c["reader"])
                     for c in sealed["channels"]] else "no"}
                for w in held if "write" in w["permissions"]
                for r in held if "read" in r["permissions"] and
                r["subject"] != w["subject"]]
    return list({(f["from_subject"], f["to_subject"], f["via_object"]): f
                 for f in out}.values())


def a8(granted):
    return verdict([f"{grant['subject']} {grant['object']} {grant['class']} "
                    f"{{ {' '.join(grant['permissions'])} }}: "
                    f"{' '.join(missing)} allowed by no rule"
                    for grant, missing in granted if missing],
                   f"{len(granted)} grants, each allowed by its rule")


def a9(policy, subjects, types, sealed):
    """One owner (R5.7): at most one subject type has a device permission
    on a unit's type, exactly one if that type is a rule's source; it is
    the type of the VS domain that M assigns the unit to (so a VS
    domain's); and the unit's registers are in that domain's root alone.
    Its routes, reaches, and grants are the unit's records, its owner's."""
    found = []
    for u in sealed["units"]:
        kind, owner = types[u["name"]], u["owner_name"]
        held = sorted({rule.source for rule in policy.rules
                       if rule.cls == "device" and rule.target == kind})
        if len(held) > 1:
            found.append(f"{', '.join(held)} each hold a device permission "
                         f"on {kind}: two owners")
        if len(held) == 1 and held != [subjects[owner]]:
            found.append(f"{u['name']} is assigned to {owner}, of "
                         f"{subjects[owner]}, and {held[0]} holds the "
                         f"device permissions on {kind}")
        if not held and any(rule.source == kind for rule in policy.rules):
            found.append(f"{kind} is a rule's source, and no subject type "
                         "holds a device permission on it: a reach with no "
                         "owner")
        found += [f"{u['name']}'s registers at {r['gpa']:#x} are in "
                  f"{sealed['domains'][r['domain']]['name']}'s root, not its "
                  "owner's" for r in u["registers"]
                  if r["domain"] != u["owner"]]
    return verdict(found, "; ".join(
        f"{u['name']}: {subjects[u['owner_name']]} alone has a device "
        f"permission on {types[u['name']]}, and its registers are in "
        f"{u['owner_name']}'s root alone" for u in sealed["units"]))


def covers(start, end, pieces):
    """Whether the intervals PIECES cover [START, END)."""
    for low, high in sorted(pieces):
        if low > start:
            break
        start = max(start, high)
    return start >= end


def a10(policy, objects, sealed, view, owner_of):
    """Reach within the owner, and within memory (R5.7): a unit's memory
    rules are its owner's; its reach is mapped in its owner's root with
    its rights; no labeled memory meets a register, a window, or an
    interrupt file of H (so no memory grant, and no reach that the
    owner's root maps, does); each page of a unit's registers in a root
    holds its registers alone, none of them state of I32, or is the
    placement of one of them in its window, at a multiple of its size,
    and holds no other unit's registers as M places them; a
    master's reached registers lie in those pages; and an access grant's
    register, and a control grant's control, are the unit's own."""
    found, memory = [], collections.defaultdict(set)
    for rule in policy.rules:
        if rule.cls == "memory":
            memory[(rule.source, rule.target)] |= set(rule.perms)
    for rule in policy.rules:
        if rule.cls == "memory" and rule.source in owner_of:
            owner = owner_of[rule.source]
            missing = [perm for perm in rule.perms
                       if perm not in memory[(owner, rule.target)]]
            if missing:
                found.append(f"{rule.text}: {owner} has no "
                             f"{' '.join(missing)} on {rule.target} (I31 (b))")
    held = [(r["base"], r["size"], f"the register {key}", r)
            for key, r in view["registers"].items() if r["base"] is not None]
    held += [(base, size, f"the window {key}", None)
             for key, (base, size) in view["windows"].items()]
    held += [(f["base"], f["size"], f"the interrupt file {name}", None)
             for name, f in view["files"].items()]

    def meeting(base, size):
        return [item for item in held
                if item[0] < base + size and base < item[0] + item[1]]

    for o in objects:
        if o["cls"] == "memory":
            found += [f"{o['name']} meets {what} (I31 (c))"
                      for _, _, what, _ in meeting(o["base"], o["size"])]
    grain, records = view["grain"], [
        (r["base"], r["size"], u["name"]) for u in sealed["units"]
        for r in u["registers"]]
    for u in sealed["units"]:
        name, owner, devices = u["name"], u["owner_name"], set(u["devices"])
        root = [(d["gpa"], d["base"], d["size"], set(d["rights"]))
                for d in sealed["domains"] if d["name"] == owner] + [
            (p["gpa"], p["base"], p["size"], set(p["rights"][owner]))
            for p in sealed["pages"] if owner in p["rights"]]
        for m in u["masters"]:
            for e in m["reach"]:
                end = e["gpa"] + e["size"]
                if not covers(e["gpa"], end, [
                        (max(gpa, e["gpa"]), min(gpa + size, end))
                        for gpa, base, size, rights in root
                        if base - gpa == e["base"] - e["gpa"] and
                        set(e["rights"]) <= rights]):
                    found.append(f"{name}'s reach at {e['gpa']:#x} is not "
                                 f"mapped in {owner}'s root with its rights "
                                 "(I31 (b))")
            for e in m["registers"]:
                if not any(r["base"] <= e["base"] and e["base"] + e["size"]
                           <= r["base"] + r["size"] for r in u["registers"]):
                    found.append(f"{m['master']} reaches registers at "
                                 f"{e['base']:#x} outside {name}'s registers "
                                 "(I31 (e))")
        for r in u["registers"]:
            placed = [p for p in view["registers"].values()
                      if p["device"] in devices and
                      r["size"] == -(-p["size"] // grain) * grain and
                      r["base"] % p["size"] == 0 and
                      any(low <= r["base"] and r["base"] + r["size"] <=
                          low + size for low, size in p["windows"])]
            what = {"state of I32" for p in placed if p["state"]}
            for page in range(r["base"], r["base"] + r["size"], grain):
                there = meeting(page, grain)
                for base, size, label, item in there:
                    if item is None and not any((base, size) in p["windows"]
                                                for p in placed) or \
                            item and (item["device"] not in devices or
                                      item["state"]):
                        what.add(label)
                if not placed and not any(item and item["device"] in devices
                                          for _, _, _, item in there):
                    what.add("no register of it")
                what |= {f"the registers of {other}" for start, length, other
                         in records if other != name and
                         start < page + grain and page < start + length}
            found += [f"{name}'s registers at {r['base']:#x} hold {label}, "
                      "not its registers alone (I34 (a))"
                      for label in sorted(what)]
        for a in u["accesses"]:
            register = view["registers"][a["register"]]
            if register["device"] not in devices or register["state"]:
                found.append(f"{name}'s access to {a['register']} is to a "
                             "register that is not its own, or is state of "
                             "I32 (I34 (b))")
            controls = [c for c in a["change"] if c in view["controls"]]
            if controls:
                found.append(f"{name}'s access to {a['register']} may "
                             f"change {', '.join(controls)}, a control "
                             "(I34 (b))")
        found += [f"{name}'s grant of {c['control']} is of a control that "
                  "affects more than its devices (I34 (b))"
                  for c in u["controls"]
                  if not view["controls"][c["control"]]["affects"] <= devices]
    return verdict(found, "each unit's memory rules within its owner's, its "
                   "reach mapped in its owner's root with its rights; no "
                   "labeled memory on a register, a window, or an interrupt "
                   "file; each page of a unit's registers its own; its "
                   "reached registers, accesses, and controls its own")


def a11(sealed, view, objects):
    """Units are closed, and can be assigned (R5.7; I30): each unit's
    devices are closed under what joins devices (pages, of H's registers
    and of the units' as M places them; identities and routed sources
    that devices share, derived from H; H's media, behind,
    moves, and through; the controls of the unit's acts); no device is in
    two units; I30 (d) bars none (a holder at run, a boot source, a master
    that passes no element, or a fact not established but the reset
    bound, which A12 takes); and each labeled memory object that a reach
    meets is at its elements' grain (H07)."""
    found, grain, devices = [], view["grain"], view["devices"]
    units = collections.Counter(d for u in sealed["units"]
                                for d in u["devices"])
    routed = {r["source"] for u in sealed["units"] for r in u["routes"]}
    pages, claims = collections.defaultdict(set), collections.defaultdict(
        set)
    spans = [(r["base"], r["size"], {r["device"]})
             for r in view["registers"].values() if r["base"] is not None]
    spans += [(r["base"], r["size"], set(u["devices"]))
              for u in sealed["units"] for r in u["registers"]]
    for base, size, named in spans:
        for page in range(base // grain, -(-(base + size) // grain)):
            pages[page] |= named
    for name, d in devices.items():
        for element, identity in d["identities"].items():
            claims[(element, json.dumps(identity))].add(name)

    def acted(device):
        # I30 (b): a holder at run, the owner of a unit's device among
        # them, acts on a register that is not state of I32.
        return (units[device] or any(when == "run" for _, when in devices[
            device]["holders"])) and any(
                r["device"] == device and not r["state"]
                for r in view["registers"].values())

    joins = [(group, "pages") for group in pages.values()]
    joins += [(group, "identities") for group in claims.values()]
    joins += [({name} | {other for other, d in devices.items()
                         if element in d["identities"]}, "identities")
              for name, m in view["masters"].items() if m["picks"]
              for element in m["passes"]]
    joins += [(raisers, "sources") for source, raisers in view[
        "sources"].items() if source in routed]
    joins += [(set(e["devices"]), e["kind"]) for e in view["relations"]
              if e["kind"] in ("media", "behind", "moves")]
    joins += [({e["device"], device}, "through") for e in view["relations"]
              if e["kind"] == "through" and e["source"] in routed
              for device in e["passes"] if acted(device)]
    for u in sealed["units"]:
        closure, every = set(u["devices"]), joins + [
            (view["controls"][c]["affects"], "acts")
            for c in sorted({c for act in u["acts"].values() for c in act})]
        grown = True
        while grown:
            grown = False
            for group, _ in every:
                if group & closure and not group <= closure:
                    closure |= group
                    grown = True
        extra = closure - set(u["devices"])
        if extra:
            why = sorted({why for group, why in every
                          if group & extra and len(group) > 1})
            found.append(f"{u['name']} is not closed: "
                         f"{', '.join(sorted(extra))} join it by "
                         f"{', '.join(why)} (I30)")
        bars = [f"{d} is held at run" for d in sorted(closure)
                if any(when == "run" for _, when in devices[d]["holders"])]
        bars += [f"{d} is a boot source" for d in sorted(closure)
                 if devices[d]["boot"]]
        bars += [f"{d}'s master passes no element" for d in sorted(closure)
                 if d in view["masters"] and not view["masters"][d]["passes"]]
        bars += [f"{ident} is not established" for ident, group in view[
            "unsettled"] if ident != "reset-bound" and group & closure]
        if bars:
            found.append(f"{u['name']} cannot be assigned (I30 (d)): "
                         f"{'; '.join(bars)}")
        for m in u["masters"]:
            grains = {view["elements"][e]["grain"]
                      for e in view["masters"][m["master"]]["passes"]}
            found += [f"{o['name']}, which {u['name']}'s reach meets, is "
                      "finer than the grain at which its elements enforce "
                      "(H07)" for e in m["reach"] for o in cover(e, objects)
                      if o["type"] is not None and any(
                          o["base"] % g or o["size"] % g for g in grains)]
    found += [f"{d} is in {units[d]} units" for d in sorted(units)
              if units[d] > 1]
    return verdict(found, "; ".join(
        f"{u['name']}: closed over {', '.join(u['devices'])}, in one unit, "
        "barred by nothing of I30 (d), and its reach at its elements' grain"
        for u in sealed["units"]))


def a12(sealed, view):
    """Every device and every master is accounted for (R5.7; I29, I37):
    each device of H has at most one holder at run, its owner counted;
    each master of a unit passes elements that pass it, that it cannot
    pass under another identity, that apply its reach to every kind of
    request that it issues, at their grain, and a reset bounds it or the
    limit names its owner; every other master has one record of its kind,
    with H's reach unless quiesced."""
    found = []
    units = collections.Counter(d for u in sealed["units"]
                                for d in u["devices"])
    for name, d in sorted(view["devices"].items()):
        run = [who for who, when in d["holders"] if when == "run"]
        run += ["its owner"] * units[name]
        if len(run) > 1:
            found.append(f"{name} has {len(run)} holders at run: "
                         f"{', '.join(run)}")
    for u in sealed["units"]:
        for record in u["masters"]:
            name = record["master"]
            m = view["masters"][name]
            elements = [view["elements"][e] for e in m["passes"]]
            kinds = set(m["requests"]) | {kind for kind, issued in (
                ("translated", m["translated"]), ("fetch", m["fetch"]))
                if issued}
            unapplied = kinds - set().union(*(e["applies"] for e in elements))
            grains = {e["grain"] for e in elements}
            if not elements:
                found.append(f"{name} passes no element: nothing confines "
                             "it (I29)")
            elif unapplied:
                found.append(f"no element that {name} passes applies its "
                             f"reach to {', '.join(sorted(unapplied))}")
            found += [f"{e} does not pass {name}" for e in m["passes"]
                      if name not in view["elements"][e]["passes"] or
                      name in view["elements"][e]["not_passed"]]
            if m["picks"]:
                found.append(f"{name} picks its identity")
            found += [f"{name}'s reach at {e['gpa']:#x} is finer than its "
                      "elements' grain" for e in record["reach"]
                      if any(e["gpa"] % g or e["base"] % g or e["size"] % g
                             for g in grains)]
            if m["reset"] != "bounded" and not u["limit"]:
                found.append(f"{name}'s reset is {m['reset']}, and the limit "
                             f"does not name {u['owner_name']} (I37 (c))")
    records = collections.Counter(o["master"] for o in sealed["other_masters"])
    found += [f"the other master {name} has {records[name]} records of its "
              "kind, not one (I29)" for name in sorted(view["masters"])
              if not units[name] and records[name] != 1]
    for o in sealed["other_masters"]:
        if units[o["master"]]:
            found.append(f"{o['master']}, a unit's master, has an other "
                         "master's record")
        elif o["kind"] != "quiesced" and o["reach"] != view["masters"][
                o["master"]]["reach"]:
            found.append(f"{o['master']}'s recorded reach is not the "
                         "description's")
    return verdict(found, f"{len(view['devices'])} devices, each with at most "
                   "one holder at run; each unit's master confined at its "
                   "elements' grain, and bounded by a reset or named by the "
                   f"limit; {len(sealed['other_masters'])} other masters, "
                   "each of its recorded kind")


def a13(policy, subjects, types, sealed, view, harts):
    """Routes end at the owner (R5.7; I33): each source that a unit's
    devices raise has one route, and each route is of such a source, to a
    guest interrupt file on the owner's hart, the owner's type holding
    interrupt; no two routes share a file and an identity. A file of one
    VS domain's hart is no other's, so no route of another's unit ends at
    it."""
    found = []
    for u in sealed["units"]:
        name, owner = u["name"], u["owner_name"]
        raised = sorted(s for s, raisers in view["sources"].items()
                        if raisers & set(u["devices"]))
        routes = collections.Counter(r["source"] for r in u["routes"])
        found += [f"{name}'s source {s} has {routes[s]} routes, not one"
                  for s in raised if routes[s] != 1]
        found += [f"{name} routes {s}, which no device of it raises"
                  for s in sorted(routes) if s not in raised]
        found += [f"{name}'s route of {r['source']} ends at {r['file']}, not "
                  f"a guest interrupt file of {owner}'s hart "
                  f"{harts[u['owner']]} (I33 (a), (b))" for r in u["routes"]
                  if view["files"][r["file"]]["level"] != "guest" or
                  view["files"][r["file"]]["hart"] != harts[u["owner"]]]
        if u["routes"] and not any(
                rule.cls == "device" and "interrupt" in rule.perms and
                (rule.source, rule.target) == (subjects[owner],
                                               types[name])
                for rule in policy.rules):
            found.append(f"{subjects[owner]} has no interrupt on "
                         f"{types[name]}")
    ends = collections.Counter((r["file"], r["identity"])
                               for u in sealed["units"] for r in u["routes"]
                               if r["identity"] is not None)
    found += [f"{count} routes end at {file} with the identity {identity}"
              for (file, identity), count in sorted(ends.items())
              if count > 1]
    return verdict(found, "each source of a unit routed once, to a guest "
                   "interrupt file on its owner's hart, its owner holding "
                   "interrupt")


def identities(scenario, policy_bytes):
    keys = {SCHEMA_V3: ("domains", "grants", "measurement", "objects",
                        "pages", "secret"),
            SCHEMA_V4: ("domains", "grants", "objects", "other_masters",
                        "pages", "platform_description", "units"),
            SCHEMA_V5: ("changes", "domains", "extents", "grants", "objects",
                        "pages", "states"),
            SCHEMA_V6: ("bindings", "domains", "grants", "measurement",
                        "objects", "pages", "restartable")}.get(
        str(scenario.get("schema")), ("channels", "domains", "objects"))
    missing = [key for key in keys if key not in scenario]
    require(not missing, f"scenario: missing fields {missing}")
    hashed = {key: scenario[key] for key in keys}
    # M7's console input grant is a configuration fact, not the manifest's
    # (planning/mvp-m7-plan.md, D-5).
    hashed["domains"] = [{key: value for key, value in domain.items()
                          if key != "console_input"}
                         for domain in scenario["domains"]]
    parts = (digest(hashed),
             digest(policy_bytes), digest(scenario["labeling"]))
    return dict(zip(("manifest_identity", "policy_identity",
                     "labeling_identity", "configuration_identity"),
                    parts + (digest("".join(parts).encode()),)))


def configuration(scenario):
    """The report's configuration section (planning/mvp-m7-plan.md, D-5;
    M7-4): the facts the sealed configuration holds outside the policy,
    each domain's console input grant, the scenario's and each console
    variant's (tools/gen-scenario.py); neither a grant nor in the manifest
    identity."""
    def facts(grants):
        return [{"subject": domain["name"], "domain_index": domain["index"],
                 "console_input": grant} for domain, grant in zip(
                     scenario["domains"], grants)]
    require(all(isinstance(domain.get("console_input"), bool)
                for domain in scenario["domains"]),
            "domains: console_input is not each domain's true or false")
    return {"console_input": facts([domain["console_input"] for domain in
                                    scenario["domains"]]),
            "variants": [{"image": variant["name"], "console_input": facts(
                variant["console_input"])} for variant in scenario.get(
                    "variants", []) if "console_input" in variant]}


# The MVP core profile (planning/mvp-m6-plan.md, D-1, Q1, and Q6): the R1
# codes of each resource's kind and frame class, by name; each right's
# bit; and the proposal's reporting-only identity, ASCII "MVP-CORE".
KINDS = ("monitor-code", "monitor-data", "root-table", "trusted-stack",
         "saved-state", "assignable", "guest-code")
FRAMES = KINDS[:5] + ("private", "shared", "guest-code")
BITS = {"read": 1, "write": 2, "execute": 4}
PROPOSAL = 0x4D56502D434F5245


def core_inputs(scenario, sealed):
    """core()'s domains (each one's hart, VMID, root, block, and window)
    and pages (a v3 manifest's, or a v2 manifest's channel pages) from a
    scenario and its manifest()."""
    names = [domain["name"] for domain in sealed["domains"]]
    domains = [dict(window, **{key: number(row[key], key) for key in (
        "hart", "vmid", "root", "block")}, hpa=window["base"],
        bytes=window["size"]) for row, window in zip(
            scenario["domains"], sealed["domains"])]
    named = {o["name"]: o for o in sealed["objects"]}
    pages = [dict(name=p["name"], gpa=p["gpa"], hpa=p["base"],
                  bytes=p["size"], writer=p.get("writer"), reader=p["reader"],
                  rights=[p["rights"].get(name, ()) for name in names])
             for p in sealed["pages"]] or [
        dict(name=c["object"], gpa=c["gpa"], hpa=named[c["object"]]["base"],
             bytes=named[c["object"]]["size"], writer=c["writer"],
             reader=c["reader"], rights=[c["writer_rights"] if name == c[
                 "writer"] else c["reader_rights"] if name == c["reader"]
                 else () for name in names]) for c in sealed["channels"]]
    for page in pages:
        page.update({end: None if page[end] is None else names.index(
            page[end]) for end in ("writer", "reader")})
    return domains, pages


def core(domains, pages, layout):
    """The MVP core profile's inventory and proposal: every extent of the
    layout (the core's code and data, each domain's root pool, its block's
    stack, saved page, and the rest, the MVP region, the staging region,
    each window, and each page), each domain's binding and its authorities
    (its window, then its pages), each channel page's channel, and their
    identity (Q6): the SHA-256 of src/mvp-core.h's canonical words."""
    base, data = layout["MONITOR_HPA"], layout["DATA_HPA"]
    rows = [("monitor-code", base, data - base, "monitor-code", None),
            ("monitor-data", data, base + layout["CORE_BYTES"] - data,
             "monitor-data", None)] + [
        row for index, domain in enumerate(domains) for row in (
            (f"g{index}-root", domain["root"],
             layout["GUEST_POOL_BYTES"], "root-table", None),
            (f"g{index}-read-rest",
             domain["root"] + layout["GUEST_POOL_BYTES"],
             layout["READ_CLUSTER_BYTES"] -
             layout["GUEST_POOL_BYTES"], "monitor-data", None))]
    for index, domain in enumerate(domains):
        rows += [(f"g{index}-{name}", domain["block"] + layout[
            f"BLOCK_{key}_OFFSET"], size, kind, None) for name, key, size,
            kind in (("stack", "STACK", layout["BLOCK_STACK_BYTES"],
                      "trusted-stack"),
                     ("saved", "SAVED", layout["BLOCK_SAVED_BYTES"],
                      "saved-state"),
                     ("block", "STATE", layout["BLOCK_BYTES"] - layout[
                         "BLOCK_STATE_OFFSET"], "monitor-data"))]
        rows += [(f"g{index}-hart-mailbox",
                  layout[f"G{index}_HART_MAILBOX_HPA"],
                  layout["HART_MAILBOX_BYTES"], "monitor-data", None)]
    rows += [("mvp-region", layout["REGION_HPA"], layout["REGION_BYTES"],
              "monitor-code", None),
             ("staging", layout["STAGING_HPA"], layout["BOOT_IMAGE_MAX"],
              "monitor-data", None)] + [
        (f"g{index}-window", domain["hpa"], domain["bytes"], "guest-code",
         index) for index, domain in enumerate(domains)] + [
        (page["name"], page["hpa"], page["bytes"], "shared" if page[
            "writer"] is not None else "private", None if page["writer"]
         is not None else page["reader"]) for page in pages]
    ids = {row[0]: index + 1 for index, row in enumerate(rows)}

    def bits(rights):
        return sum(BITS[right] for right in rights)

    resources = [[ids[name], start, size, 1 + KINDS.index(
        kind if kind in KINDS else "assignable")]
        for name, start, size, kind, _ in rows]
    requests = [[ids[name], start, size, 1 + FRAMES.index(kind),
                 0 if owner is None else owner + 1]
                for name, start, size, kind, owner in rows]
    bound = [[index + 1, index + 1, 101 + index, ids[f"g{index}-root"],
              domain["vmid"], ids[f"g{index}-stack"], index + 1,
              ids[f"g{index}-saved"], domain["hart"]]
             for index, domain in enumerate(domains)]
    authorities = [row for index, domain in enumerate(domains) for row in [
        [index + 1, domain["gpa"], ids[f"g{index}-window"],
         bits(domain["rights"])]] + [
        [index + 1, page["gpa"], ids[page["name"]], bits(page["rights"][
            index])] for page in pages if page["rights"][index]]]
    channels = [[number + 1, page["writer"] + 1, page["reader"] + 1,
                 ids[page["name"]], bits(page["rights"][page["writer"]]),
                 bits(page["rights"][page["reader"]])]
                for number, page in enumerate(
                    page for page in pages if page["writer"] is not None)]
    words = [1, 1, 2, layout["CONTROL_HART"], layout["HARTS"], len(rows)] + \
        sum(resources, []) + [PROPOSAL, 1, len(bound)] + sum(bound, []) + \
        [len(requests)] + sum(requests, []) + [len(authorities)] + \
        sum(authorities, []) + [len(channels)] + sum(channels, []) + [0] * 3
    return {"names": [row[0] for row in rows], "resources": resources,
            "requests": requests, "domains": bound,
            "authorities": authorities, "channels": channels,
            "harts": [layout["CONTROL_HART"]] + [
                domain["hart"] for domain in domains],
            "hart_count": layout["HARTS"], "proposal_id": PROPOSAL,
            "identity": digest(b"".join(word.to_bytes(8, "little")
                                        for word in words))}


def log_extend(register, value):
    """The log profile's register recurrence (mvp/docs/log-profile.md,
    2.6): SHA-256 of the register's 32 bytes, then the digest's, both
    lower-case hex."""
    return digest(bytes.fromhex(register) + bytes.fromhex(value))


def log_register(values):
    """A register from zero over its stream's measured digests, in order
    (2.6): a domain's expected launch register over its launch records'
    digests."""
    register = "00" * 32
    for value in values:
        register = log_extend(register, value)
    return register


def console_grants_digest(grants):
    """The console-grants record's digest (2.8): SHA-256 of one byte per
    domain, in domain order, 0x01 granted and 0x00 not."""
    return digest(bytes(1 if grant else 0 for grant in grants))


def remapped(scenario, sealed):
    """A v5 report's own parts: the union (each page's rights by VS
    domain); each declared state's, by its index and name; and each
    change, the states that it leaves and reaches by name, and its tick.
    Their form alone is checked here, so that a malformed file is refused,
    not reported; tools/gen-scenario.py checks their meaning."""
    names = [domain["name"] for domain in sealed["domains"]]
    pages = [page["name"] for page in sealed["pages"]]
    states, changes = scenario.get("states"), scenario.get("changes")

    def rights(rows):
        return isinstance(rows, list) and len(rows) == len(pages) and all(
            isinstance(row, list) and len(row) == len(names) and all(
                isinstance(value, list) and value == [
                    right for right in RIGHTS if right in value]
                for value in row) for row in rows)

    def by_page(rows):
        return [{"object": page, "rights": dict(zip(names, map(list, row)))}
                for page, row in zip(pages, rows)]

    require(isinstance(states, list) and states and all(
        isinstance(state, dict) and isinstance(state.get("name"), str) and
        rights(state.get("rights")) for state in states),
        "scenario: states are not named rights on each page by VS domain")
    named = [state["name"] for state in states]
    require(isinstance(changes, list) and changes and all(
        isinstance(change, dict) and change.get("from") in named and
        change.get("to") in named and type(change.get("tick")) is int
        for change in changes), "scenario: changes are not ticks between "
        "declared states")
    return {"union": by_page([[page["rights"].get(name, ()) for name in names]
                              for page in sealed["pages"]]),
            "states": [{"index": index, "name": state["name"],
                        "pages": by_page(state["rights"])}
                       for index, state in enumerate(states)],
            "changes": [{"index": index, "from": change["from"],
                         "to": change["to"], "tick": change["tick"]}
                        for index, change in enumerate(changes)]}


def analyze(scenario, policy_bytes, layout, platform=None):
    """The authority report; Refused if an input is malformed. PLATFORM is
    a v4 scenario's platform description, parsed; no other takes one."""
    schema = scenario.get("schema") if isinstance(scenario, dict) else None
    v4, v5, v6 = (schema == name for name in (SCHEMA_V4, SCHEMA_V5,
                                               SCHEMA_V6))
    # What no v6 scenario declares, refused by name (Revision 7, Part 4: a
    # restartable VS domain holds no secret page, owns no unit, and
    # declares no change of M16's).
    if v6:
        pages = scenario.get("pages")
        declared = sorted({words for key, words in REFUSED_V6.items()
                           if key in scenario} | {
            "a secret page" for page in (pages if isinstance(pages, list)
                                         else [])
            if isinstance(page, dict) and page.get("kind") == "secret"})
        require(not declared, f"scenario: a v6 scenario declares "
                f"{', '.join(declared)} (Revision 7, Part 4)")
    unknown = sorted(set(scenario) - (TOP_V3 if schema == SCHEMA_V3 else
                                      TOP_V4 if v4 else TOP_V5 if v5 else
                                      TOP_V6 if v6 else TOP)) if \
        isinstance(scenario, dict) else ["?"]
    require(not unknown and schema in (SCHEMA, SCHEMA_V3, SCHEMA_V4,
                                       SCHEMA_V5, SCHEMA_V6)
            and re.fullmatch(r"[a-z][a-z0-9-]{0,31}", str(scenario.get(
                "name"))) and {"labeling", "need"} <= set(scenario),
            f"scenario: not a {SCHEMA} scenario; unknown fields {unknown}")
    require((platform is not None) == v4, "scenario: a v4 scenario, and no "
            "other, is checked with its platform description")
    sealed = manifest(scenario)
    structure(sealed, layout)
    view = platform_view(platform) if v4 else None
    if v4:
        bind(sealed, view)
    identity = identities(scenario, policy_bytes)
    identity["core_identity"] = core(*core_inputs(scenario, sealed),
                                     layout)["identity"]
    report = {"schema": REPORT_SCHEMA, "scenario": scenario["name"],
              "identity": identity,
              "configuration": configuration(scenario),
              "labeling": copy.deepcopy(scenario["labeling"]), "grants": [],
              "policy": {"types": [], "classes": [], "rules": []},
              "subjects": [], "objects": [], "flows": []}
    if v4:
        identity["platform_identity"] = view["identity"]
        report.update(schema=REPORT_SCHEMA_V3, units=[],
                      other_masters=copy.deepcopy(scenario["other_masters"]))
    if v5:
        report.update(schema=REPORT_SCHEMA_V4, **remapped(scenario, sealed))
    if v6:
        report.update(schema=REPORT_SCHEMA_V5, bindings=[
            {"from": b["from"], "to": b["to"], "bits": f"{b['bits']:#x}",
             "restart_bit": b["restart"]} for b in sealed["bindings"]],
            restartable=[{"subject": c["name"], "domain_index": c["index"],
                          "hpa": f"{c['base']:#x}",
                          "bytes": f"{c['size']:#x}"}
                         for c in sealed["restartable"]])
    results = {}
    try:
        policy = parse(policy_bytes.decode("ascii"), v6)
        subjects, objects = label(sealed, scenario["labeling"], policy)
    except (IllFormed, UnicodeDecodeError) as error:
        results["A1"] = ("fail", str(error))
    else:
        # owner(u) (R5.7): the type of the VS domain that M assigns u to.
        owner_of = {o["type"]: subjects[o["owner"]] for o in objects
                    if o["cls"] == "device"}
        granted = grants(policy, subjects, objects, sealed)
        results = {
            "A1": ("pass", f"{len(policy.types)} types, "
                   f"{len(policy.classes)} classes, {len(policy.rules)} "
                   f"rules; {len(subjects)} subjects and {len(objects)} "
                   "objects, each labeled once"),
            "A2": a2(policy, subjects, objects, v6),
            "A3": a3(policy, subjects, objects, sealed, owner_of),
            "A4": a4(policy, scenario["need"]),
            "A5": a5(policy, owner_of, sealed["bindings"]),
            "A6": a6(policy, owner_of, signals(policy, subjects, sealed)
                     if v6 else None),
            "A7": a7(policy, subjects, sealed, VOCABULARY if v6 else
                     MANAGEMENT),
            "A8": a8(granted)}
        if v4:
            types = {o["name"]: o["type"] for o in objects
                     if o["cls"] == "device"}
            harts = [number(d["hart"], "a hart") for d in scenario["domains"]]
            results.update(
                A9=a9(policy, subjects, types, sealed),
                A10=a10(policy, objects, sealed, view, owner_of),
                A11=a11(sealed, view, objects), A12=a12(sealed, view),
                A13=a13(policy, subjects, types, sealed, view, harts))
        report.update(
            grants=[grant for grant, _ in granted], policy={
                "types": policy.types, "classes": [
                    {"name": name, "permissions": list(perms)}
                    for name, perms in policy.classes.items()], "rules": [
                    dict(zip(("source", "target", "class", "permissions",
                              "text"), rule[:3] + (list(rule.perms),
                                                   rule.text)))
                    for rule in policy.rules]},
            subjects=[{"name": d["name"], "type": subjects[d["name"]],
                       "domain_index": d["index"]} for d in sealed["domains"]],
            objects=[{"name": o["name"], "class": o["cls"], "type": o["type"],
                      "extent": {"base": f"{o['base']:#x}",
                                 "size": f"{o['size']:#x}"}}
                     for o in objects if o["cls"] != "device"])
        report["flows"] = flows(report["grants"], sealed)
        if v4:
            report["units"] = report_units(sealed, view, objects)
    report["checks"] = [{"analysis": name, "result": results[name][0],
                         "detail": results[name][1]} if name in results else
                        {"analysis": name, "result": "not-run", "detail":
                         "A1 failed: nothing downstream is evaluated"}
                        for name in (ANALYSES_V4 if v4 else ANALYSES)]
    return report


def report_units(sealed, view, objects):
    """The report's units (R5.8, Part 4): what subjects and objects have no
    place for, a unit's register extents, its masters' reach, and its
    routes' delivery points, with its other records; addresses in hex."""
    types = {o["name"]: o["type"] for o in objects if o["cls"] == "device"}

    def extent(r, **more):
        return dict({"base": f"{r['base']:#x}", "size": f"{r['size']:#x}",
                     "rights": list(r["rights"])}, **more, **(
            {"gpa": f"{r['gpa']:#x}"} if "gpa" in r else {}))

    def route(r):
        file = view["files"][r["file"]]
        return {"source": r["source"], "file": r["file"],
                "hart": file["hart"], "base": f"{file['base']:#x}",
                "size": f"{file['size']:#x}", "identity": r["identity"]}

    return [{"name": u["name"], "type": types[u["name"]],
             "owner": u["owner_name"], "owner_index": u["owner"],
             "subject": bool(u["masters"]), "devices": u["devices"],
             "registers": [extent(r, root=sealed["domains"][r["domain"]][
                 "name"], flags=hex(sum(FLAGS[p] for p in ("map",) + r[
                     "rights"]))) for r in u["registers"]],
             "masters": [{"master": m["master"], "reach": [extent(r, objects=[
                 o["name"] for o in cover(r, objects)]) for r in m["reach"]],
                 "registers": [extent(r) for r in m["registers"]]}
                 for m in u["masters"]],
             "routes": [route(r) for r in u["routes"]],
             "controls": u["controls"], "accesses": [{
                 key: a[key] for key in ("register", "read", "change")}
                 for a in u["accesses"]], "acts": u["acts"],
             "limit_names_owner": u["limit"]} for u in sealed["units"]]


def problems(report):
    """Why the report's configuration must not be sealed (Part 4)."""
    return [f"{c['analysis']}: {c['detail']}" for c in report["checks"]
            if c["result"] == "fail"] + [
        f"grant {g['subject']} {g['object']} {g['class']} "
        f"{{ {' '.join(g['permissions'])} }}: source none"
        for g in report["grants"] if g["source"] == "none"] + [
        f"flow {f['from_subject']} -> {f['to_subject']} via "
        f"{f['via_object']}: declared no" for f in report["flows"]
        if f["declared"] != "yes"]


def negative(directory, name, scenario, policy_bytes):
    """DIR/negatives/NAME.json applied, with no platform description:
    (scenario, policy bytes, expect), as tools/gen-scenario.py takes it."""
    scenario, policy_bytes, _, expect = negative_applied(
        directory, name, scenario, policy_bytes, None)
    return scenario, policy_bytes, expect


def negative_applied(directory, name, scenario, policy_bytes, platform):
    """DIR/negatives/NAME.json applied: (scenario, policy bytes, platform
    description, expect). Its edits are applied()'s: one whose path
    begins with "H" changes a copy of PLATFORM, and the scenario then
    records that copy's identity."""
    folder = pathlib.Path(directory) / "negatives"
    require(re.fullmatch(r"[a-z][a-z0-9-]{0,31}", name),
            f"negative {name!r} is not a short lower-case name")
    data = json.loads((folder / f"{name}.json").read_bytes())
    require(data.get("schema") == NEGATIVE_SCHEMA and data["name"] == name
            and set(data) == {"spdx", "copyright", "purpose", "schema",
                              "name", "change", "expect"} and
            set(data["expect"]) == {"fail", "source_none", "undeclared"},
            f"negative {name}: not a {NEGATIVE_SCHEMA} declaration")
    change, scenario = data["change"], copy.deepcopy(scenario)
    if set(change) == {"policy_append"} and re.fullmatch(
            r"[a-z0-9-]+\.te", str(change["policy_append"])):
        return scenario, policy_bytes + (folder / change["policy_append"]) \
            .read_bytes(), platform, data["expect"]
    if set(change) == {"edits"} and isinstance(change["edits"], list):
        return applied(scenario, policy_bytes, change["edits"], platform) + (
            data["expect"],)
    found = [c for c in scenario["channels"]
             if c.get("name") == change.get("channel")]
    require(set(change) in ({"channel", "writer_rights"},
                            {"channel", "reader_rights"}) and len(found) == 1,
            f"negative {name}: the change is neither policy_append nor one "
            "channel's rights")
    key = (set(change) - {"channel"}).pop()
    found[0][key] = change[key]
    return scenario, policy_bytes, platform, data["expect"]


def judge(report, expect):
    """How a negative's report differs from its declared failure."""
    got = {"fail": [c["analysis"] for c in report["checks"]
                    if c["result"] != "pass"],
           "source_none": [{key: g[key] for key in (
               "subject", "object", "class", "permissions")}
               for g in report["grants"] if g["source"] == "none"],
           "undeclared": [{key: f[key] for key in (
               "from_subject", "to_subject", "via_object")}
               for f in report["flows"] if f["declared"] != "yes"]}
    return [f"{key} {got[key]} is not the declared {expect[key]}"
            for key in sorted(got) if got[key] != expect[key]]


def test_applied(directory, name, scenario, policy_bytes):
    """DIR/test-scenarios/NAME.json applied by test_scenario()."""
    require(re.fullmatch(r"[a-z][a-z0-9-]{0,23}", name),
            f"test scenario {name!r} is not a short lower-case name")
    return test_scenario(json.loads((pathlib.Path(directory) /
                                     "test-scenarios" /
                                     f"{name}.json").read_bytes()), name,
                         scenario, policy_bytes)


def test_scenario(data, name, scenario, policy_bytes):
    """A test scenario (planning/mvp-m18-design.md, 5.3, rows 6, 7, 11,
    and 21; be-mvp-test-scenario-v1): a configuration of its own, named
    SCENARIO-NAME, with no variant, whose edits (edit()'s) of a v6
    scenario change its grants, bindings, need sets, expectations, and
    policy rules alone, so that its image runs under the scenario's
    descriptor, trees, and tables. (scenario, policy bytes)."""
    require(isinstance(data, dict) and data.get("schema") == TEST_SCHEMA
            and data.get("name") == name and set(data) == {
                "spdx", "copyright", "purpose", "schema", "name", "change"}
            and isinstance(data["change"], dict) and set(data["change"]) ==
            {"edits"} and isinstance(data["change"]["edits"], list),
            f"test scenario {name}: not a {TEST_SCHEMA} declaration")
    try:
        edited, text = edit(scenario, policy_bytes, data["change"]["edits"])
    except (LookupError, TypeError, ValueError) as error:
        raise Refused(f"test scenario {name}: an edit does not apply: "
                      f"{error!r}") from None
    edited.update(name=f"{scenario.get('name')}-{name}", variants=[])

    def declared(source):
        try:
            found = parse(source.decode("ascii"), True)
        except (IllFormed, UnicodeDecodeError):
            return None
        return found.types, found.classes

    kept = (set(scenario) | set(edited)) - {
        "grants", "bindings", "need", "expect", "name", "variants"}
    require(scenario.get("schema") == SCHEMA_V6 and declared(text) is not
            None and declared(text) == declared(policy_bytes) and all(
                edited.get(key) == scenario.get(key) for key in kept),
            f"test scenario {name}: changes more of a v6 scenario than its "
            "grants, bindings, need sets, expectations, and policy rules")
    return edited, text


def applied(scenario, policy_bytes, edits, platform):
    """Copies of the inputs with each edit (edit()): an edit whose path
    begins with "H" changes a copy of PLATFORM, the platform description,
    whose new identity the scenario then records, as it would a new
    description's. (scenario, policy bytes, platform description)."""
    described = [one for one in edits if one[0] in ("set", "add", "drop")
                 and one[1][0] == "H"]
    data, text = edit(scenario, policy_bytes, [
        one for one in edits if one not in described])
    if described:
        require(platform is not None, "an edit of the platform "
                "description, and no description")
        platform = edit({"H": platform}, b"", described)[0]["H"]
        data["platform_description"]["sha256"] = digest(platform)
    return data, text, platform


def failing(scenario, policy_bytes, layout, edits=(), changes=(),
            platform=None):
    """The analyses that fail on applied()'s copies of the inputs with
    each edit; CHANGES are layout values."""
    data, text, platform = applied(scenario, policy_bytes, edits, platform)
    return [check["analysis"] for check in analyze(data, text, dict(
        layout, **dict(changes)), platform)["checks"]
        if check["result"] == "fail"]


def edit(scenario, policy_bytes, edits):
    """Copies of the inputs with each edit (a mutation's, or a v3
    negative's change): ("rule", TEXT) appends a rule, ("swap", OLD, NEW)
    replaces policy text found once; ("set", PATH, VALUE), ("add", PATH,
    VALUE), and ("drop", PATH) change the scenario."""
    data, text = copy.deepcopy(scenario), policy_bytes.decode("ascii")
    for kind, first, *rest in edits:
        require(len(rest) == {"rule": 0, "drop": 0}.get(kind, 1) and kind in (
            "rule", "swap", "set", "add", "drop"), f"{kind!r} is not an edit")
        if kind in ("rule", "swap"):
            require(kind == "rule" or text.count(first) == 1,
                    f"{first!r} is not in the policy once")
            text = text + first + "\n" if kind == "rule" else \
                text.replace(first, rest[0])
            continue
        node = data
        for step in first[:-1]:
            node = node[step]
        if kind == "drop":
            del node[first[-1]]
        else:
            # A copy: a later edit inside the value changes no other's.
            value = copy.deepcopy(rest[0])
            node[first[-1]] = node[first[-1]] + [value] if kind == "add" \
                else value
    return data, text.encode("ascii")


def need(source, target, cls, *perms):
    return ("add", ("need",), {"source": source, "target": target,
                               "class": cls, "permissions": list(perms)})


# The plan's policy-checker mutations (Scenarios and the harness): (row,
# mutation, failing analyses, edits); objects[6] is hart_region's label.
MUTATIONS = (
    ("A1", "a rule naming an undeclared type", ["A1"],
     [("rule", "allow writer_t ghost_t : memory { read };")]),
    ("A1", "an object left unlabeled (hart_region)", ["A1"],
     [("drop", ("labeling", "objects", 6))]),
    ("A2", "a rule whose target labels no object", ["A2"],
     [("swap", "type monitor_mem_t;", "type monitor_mem_t; type spare_t;"),
      ("rule", "allow writer_t spare_t : memory { read };"),
      need("writer_t", "spare_t", "memory", "read")]),
    ("A3 alone", "allow writer_t reader_mem_t : memory { map };, need "
     "included", ["A3"],
     [("rule", "allow writer_t reader_mem_t : memory { map };"),
      need("writer_t", "reader_mem_t", "memory", "map")]),
    ("A4 alone", "the writer's channel rule widened to { send receive }",
     ["A4"], [("swap", "channel { send };", "channel { send receive };")]),
    ("A5 and A6", "a reader write rule on shared_wr_t, need included",
     ["A5", "A6"], [("rule", "allow reader_t shared_wr_t : memory "
                     "{ write };"),
                    ("add", ("need", 4, "permissions"), "write")]),
    ("A8 alone", "the manifest granting G0 execute on shared_page", ["A8"],
     [("add", ("channels", 0, "writer_rights"), "execute")]))
# Other defects (case, failing analyses, edits); need[2], [4], and [5] are
# the writer's channel, the reader's memory, and its channel needs.
CASES = (
    ("a domain type on monitor memory", ["A3"],
     [("rule", "allow writer_t monitor_mem_t : memory { read };"),
      need("writer_t", "monitor_mem_t", "memory", "read")]),
    ("shared storage with no channel rule", ["A3", "A6", "A8"],
     [("swap", "allow reader_t shared_wr_t  : channel { receive };\n", ""),
      ("drop", ("need", 5))]),
    ("a rule with no need set", ["A4"], [("drop", ("need", 5))]),
    ("two writers, both declared", ["A5"],
     [("rule", "allow reader_t shared_wr_t : memory { write };"),
      ("rule", "allow reader_t shared_wr_t : channel { send };"),
      ("rule", "allow writer_t shared_wr_t : channel { receive };"),
      ("add", ("need", 4, "permissions"), "write"),
      ("add", ("need", 5, "permissions"), "send"),
      ("add", ("need", 2, "permissions"), "receive")]),
    ("a declared channel with no storage", ["A6", "A8"],
     [("swap", "shared_wr_t  : memory { read map };",
       "shared_wr_t  : memory { map };")]),
    ("a domain permission", ["A7"],
     [("swap", "class channel { send receive }\n", "class channel { send "
       "receive }\nclass domain { enter switch_to terminate pause }\n"),
      ("rule", "allow writer_t reader_t : domain { enter };"),
      need("writer_t", "reader_t", "domain", "enter")]))
# Instance 3's mutations (planning/mvp-m2-plan.md, M2-1): need[3] and [5]
# are the host's response-page memory and its domain needs.
MUTATIONS_V3 = (
    ("A3 alone", "a domain rule on its own type, need included", ["A3"],
     [("rule", "allow host_t host_t : domain { pause };"),
      need("host_t", "host_t", "domain", "pause")]),
    ("A2 and A3", "a domain rule on a type that labels no domain",
     ["A2", "A3"], [("rule", "allow host_t req_t : domain { pause };"),
                    need("host_t", "req_t", "domain", "pause")]),
    ("A8 alone", "a management grant without a rule (G1 pauses G0)", ["A8"],
     [("add", ("grants",), {"from": 1, "to": 0, "permissions": ["pause"]})]),
    ("A3 alone", "the secret readable by the host, need included", ["A3"],
     [("rule", "allow host_t secret_t : memory { read map };"),
      need("host_t", "secret_t", "memory", "read", "map")]),
    ("A3, A6, and A8", "a channel rule without memory (prot_t on req_t)",
     ["A3", "A6", "A8"],
     [("swap", "allow prot_t req_t      : memory { read map };\n", "")]),
    ("A5 alone", "a second writer on the response page, need included",
     ["A5"], [("rule", "allow host_t resp_t : memory { write };"),
              ("add", ("need", 3, "permissions"), "write")]),
    ("A7 alone", "a domain permission beyond pause and terminate", ["A7"],
     [("swap", "domain { pause terminate }",
       "domain { enter pause terminate }"),
      ("add", ("need", 5, "permissions"), "enter")]))
# Each instance's scenario, source text and heading (policy.te verbatim),
# grants (derived values last), declared flows, A5 to A7, and defects.
INSTANCES = (
    ("te-poc", SECURITY_MODEL, "### Instance 2", (
        "G0 g0_window memory execute map read write 0x80000000 0x4000000 "
        "0xdf", "G0 shared_page memory map read write 0x84000000 0x1000 "
        "0xd7", "G0 channel0 channel send", "G1 g1_window memory execute "
        "map read write 0x80000000 0x4000000 0xdf", "G1 shared_page memory "
        "map read 0x84000000 0x1000 0x53", "G1 channel0 channel receive"),
     ("G0 G1 shared_page",), (
        "shared_wr_t: static, not revocable, single writer writer_t",
        "F = D = {(writer_t, reader_t)}; F+ = D+", "vacuous: no domain "
        "holds a domain permission and no delegation exists"),
     CASES + tuple(row[1:] for row in MUTATIONS)),
    ("anchor", M2_PLAN, "### The policy, the labeling, and the manifest", (
        "G0 g0_window memory execute map read write 0x80000000 0x4000000 "
        "0xdf", "G0 request_page memory map read write 0x84000000 0x1000 "
        "0xd7", "G0 request channel send", "G0 response_page memory map "
        "read 0x84001000 0x1000 0x53", "G0 response channel receive",
        "G0 G1 domain pause terminate", "G1 g1_window memory execute map "
        "read write 0x80000000 0x4000000 0xdf", "G1 request_page memory "
        "map read 0x84000000 0x1000 0x53", "G1 request channel receive",
        "G1 response_page memory map read write 0x84001000 0x1000 0xd7",
        "G1 response channel send", "G1 secret_page memory map read "
        "0x84002000 0x1000 0x53"),
     ("G0 G1 request_page", "G1 G0 response_page"), (
        "req_t: static, not revocable, single writer host_t; resp_t: "
        "static, not revocable, single writer prot_t", "F = D = {(host_t, "
        "prot_t), (prot_t, host_t)}; F+ = D+", "vacuous: domains hold only "
        "pause and terminate, which make no grant, and no delegation "
        "exists"),
     tuple(row[1:] for row in MUTATIONS_V3)))
# Instance 4 (R5.6, R5.7) in the MVP's form: its scenario, its policy
# (R5.6's, verbatim), and its platform description; its grants (derived
# values last), its declared flow, and its A1, A5 to A7, and A9 to A13.
INSTANCE_4 = MVP_DIR / "tests" / "fixtures" / "instance-4"
IO_SERVICE = MVP_DIR / "scenarios" / "io-service"
# io-service's seeded defects (negatives/NAME.json) and the analyses that
# each fails.
IO_SERVICE_NEGATIVES = {
    "reach-over-served-window": ["A8", "A10"],
    "reach-over-served-window-ruled": ["A3", "A10"],
    "reach-over-request-page": ["A8", "A10"],
    "reach-over-element-registers": ["A8", "A10"],
    "reach-over-interrupt-file": ["A8", "A10"],
    "bar0-execute": ["A8"],
    "configuration-page-mapped": ["A10"],
    "bar0-in-served-root": ["A8", "A9"],
    "intx-route-left-out": ["A13"],
    "message-route-to-served-hart": ["A13"],
    "route-to-s-level-file": ["A13"],
    "firmware-holds-function": ["A11", "A12"],
    "edu-shares-source-34": ["A11"],
    "no-enforcing-element": ["A11", "A12"],
    "fw-cfg-unrecorded": ["A12"],
    "limit-names-no-owner": ["A12"],
    "function-a-boot-source": ["A11"],
    "served-type-drives-unit": ["A4", "A9"],
    "flr-control-grant": ["A8"],
    "access-changes-bar0-base": ["A10"],
    "unit-type-maps-memory": ["A3"],
    "element-grain-1gib": ["A11", "A12"]}
# remap (M16): its directory, and its two negatives (planning/mvp-m16-plan.md,
# stop 5) with the analysis that each fails.
REMAP = MVP_DIR / "scenarios" / "remap"
REMAP_NEGATIVES = {"two-writers": ["A8"], "private-shared": ["A3"]}
# restart (M18): its directory, the design whose lines its policy holds,
# its nine negatives (planning/mvp-m18-design.md, 5.3, row 20) with the
# analyses that each fails, and its grants, flows, and details; its seven
# test scenarios (rows 6, 7, 11, and 21), each with its domain and
# notification grants and its bindings ("from to bits restart-bit").
RESTART = MVP_DIR / "scenarios" / "restart"
M18_DESIGN = MVP_DIR.parent / "planning" / "mvp-m18-design.md"
RESTART_NEGATIVES = {
    "signal-monitor-memory": ["A2", "A3"], "need-without-restart": ["A4"],
    "shared-bit": ["A3", "A5"], "restart-bit-in-mask": ["A5"],
    "signal-without-binding": ["A6"], "switch-to": ["A7"],
    "self-restart-rule": ["A3"], "binding-without-rule": ["A6", "A8"],
    "restart-without-rule": ["A8"]}
RESTART_EXPECT = ((
    "G0 g0_window memory execute map read write 0x80000000 0x4000000 0xdf",
    "G0 request_page memory map read write 0x84000000 0x1000 0xd7",
    "G0 request channel send",
    "G0 response_page memory map read 0x84001000 0x1000 0x53",
    "G0 response channel receive",
    "G0 G1 domain enter pause restart terminate",
    "G0 G1 notification signal",
    "G1 g1_window memory execute map read write 0x80000000 0x4000000 0xdf",
    "G1 request_page memory map read 0x84000000 0x1000 0x53",
    "G1 request channel receive",
    "G1 response_page memory map read write 0x84001000 0x1000 0xd7",
    "G1 response channel send",
    "G1 G0 notification signal"), (
    "G0 G1 request_page yes", "G1 G0 response_page yes"), (
    "no domain type holds a permission on monitor memory or map on another "
    "domain's private type; every channel rule has its storage, and all "
    "shared storage its channel rules; every domain rule names another "
    "domain's type; every notification rule names another domain's type",
    "13 rules, each within its need set",
    "req_t: static, not revocable, single writer host_t; resp_t: static, "
    "not revocable, single writer prot_t; binding G0 -> G1: static, not "
    "revocable, one sender for each bit; binding G1 -> G0: static, not "
    "revocable, one sender for each bit",
    "F = D = {(host_t, prot_t), (prot_t, host_t)}; F+ = D+; S = B = "
    "{(host_t, prot_t), (prot_t, host_t)}",
    "vacuous: domains hold only functions of the vocabulary, none of which "
    "makes a grant, and no delegation exists"))
RESTART_ACTS = (("G0 G1 domain enter pause restart terminate",
                 "G0 G1 notification signal", "G1 G0 notification signal"),
                ("G0 G1 0xffffffff None", "G1 G0 0xffffffff 63"))


def restart_acts(domain=None, granted=(), bound=RESTART_ACTS[1]):
    """RESTART_ACTS with G0's domain grant on G1 as DOMAIN, the GRANTED
    lines after G0's signal, and the BOUND bindings."""
    acts = list(RESTART_ACTS[0])
    if domain is not None:
        acts[0] = f"G0 G1 domain {domain}"
    return tuple(acts[:2] + list(granted) + acts[2:]), bound


RESTART_TESTS = {
    "g1-grants": restart_acts(granted=[
        "G1 G0 domain enter pause terminate"]),
    "g0-pause": restart_acts("pause"),
    "g0-terminate": restart_acts("terminate"),
    "g0-resume": restart_acts("enter pause"),
    "g0-restart": restart_acts("pause restart"),
    "no-g0-binding": ((RESTART_ACTS[0][0], RESTART_ACTS[0][2]),
                      RESTART_ACTS[1][1:]),
    "no-restart-bit": restart_acts(bound=("G0 G1 0xffffffff None",
                                          "G1 G0 0xffffffff None"))}
# Each malformed v6 record refused, not reported (case, edit, reason): what
# Revision 7's Part 4 bars, by name; a grant, a binding, or a copy not of
# its form (planning/mvp-m18-design.md, 4.3 and 4.5).
GRANTS_V6 = "a grant is not ('pause', 'terminate', 'enter', 'restart')"
BOUND_V6 = "bindings are not one for each sender and receiver"
RESTART_REFUSALS = (
    ("a secret", ("set", ("secret",), {"page": 1, "bytes": "0x20",
                                       "hex": "00"}),
     "declares a secret page (Revision 7, Part 4)"),
    ("a page of kind secret", ("add", ("pages",), {
        "index": 2, "name": "secret_page", "kind": "secret",
        "gpa": "0x84002000", "hpa": "0x118002000", "bytes": "0x1000",
        "reader": 1, "rights": [[], ["read"]]}), "declares a secret page"),
    ("a unit", ("set", ("units",), []), "declares a unit"),
    ("other masters", ("set", ("other_masters",), []),
     "declares other masters"),
    ("a platform description", ("set", ("platform_description",), {}),
     "declares a platform description"),
    ("M16's states", ("set", ("states",), []), "declares M16's states"),
    ("M16's changes", ("set", ("changes",), []), "declares M16's changes"),
    ("M16's extents", ("set", ("extents",), []), "declares M16's extents"),
    ("v2's channels", ("set", ("channels",), []),
     "unknown fields ['channels']"),
    ("no bindings", ("drop", ("bindings",)), "bindings are not"),
    ("no restartable", ("drop", ("restartable",)), "restartable are not"),
    ("a private page", ("set", ("pages", 1, "kind"), "private"),
     "is not a channel page"),
    ("a grant out of order", ("set", ("grants", 0, "permissions"), [
        "terminate", "pause"]), GRANTS_V6),
    ("a grant that repeats", ("set", ("grants", 0, "permissions"), [
        "pause", "pause"]), GRANTS_V6),
    ("a grant of switch_to", ("set", ("grants", 0, "permissions"), [
        "switch_to"]), GRANTS_V6),
    ("a grant of nothing", ("set", ("grants", 0, "permissions"), []),
     GRANTS_V6),
    ("a pair granted twice", ("add", ("grants",), {
        "from": 0, "to": 1, "permissions": ["pause"]}), GRANTS_V6),
    ("a grant to a third VS domain", ("set", ("grants", 0, "to"), 2),
     GRANTS_V6),
    ("a grant to its own VS domain", ("set", ("grants", 0, "to"), 0),
     "a grant's two ends are one VS domain"),
    ("restart with no restartable VS domain", ("set", ("restartable",), []),
     "G0's grant of restart names G1, which is not restartable"),
    ("restart on G0", ("add", ("grants",), {
        "from": 1, "to": 0, "permissions": ["restart"]}),
     "G1's grant of restart names G0, which is not restartable"),
    ("a pair bound twice", ("add", ("bindings",), {
        "from": 0, "to": 1, "bits": "0x100000000"}), BOUND_V6),
    ("a binding of no bits", ("set", ("bindings", 0, "bits"), "0x0"),
     BOUND_V6),
    ("bits with a leading zero", ("set", ("bindings", 0, "bits"),
                                  "0x0ffffffff"), BOUND_V6),
    ("bits in upper case", ("set", ("bindings", 0, "bits"), "0xFFFFFFFF"),
     BOUND_V6),
    ("bits beyond 64", ("set", ("bindings", 0, "bits"),
                        "0x10000000000000000"), BOUND_V6),
    ("bits as a number", ("set", ("bindings", 0, "bits"), 4294967295),
     BOUND_V6),
    ("a restart bit of 64", ("set", ("bindings", 1, "restart_bit"), 64),
     BOUND_V6),
    ("a restart bit below 0", ("set", ("bindings", 1, "restart_bit"), -1),
     BOUND_V6),
    ("a restart bit in text", ("set", ("bindings", 1, "restart_bit"), "63"),
     BOUND_V6),
    ("a restart bit that is true", ("set", ("bindings", 1, "restart_bit"),
                                    True), BOUND_V6),
    ("a binding to a third VS domain", ("set", ("bindings", 0, "to"), 2),
     BOUND_V6),
    ("a binding of another field", ("set", ("bindings", 0, "notice"), 1),
     BOUND_V6),
    ("a restart bit from G0", ("set", ("bindings", 0, "restart_bit"), 0),
     "G0's binding to G1 gives a restart bit, and G0 is not restartable"),
    ("G1 restartable twice", ("add", ("restartable",), {
        "domain": 1, "hpa": "0x108800000", "bytes": "0x400000"}),
     "restartable is not one copy for each of some VS domains"),
    ("a third VS domain restartable", ("set", ("restartable", 0, "domain"),
                                       2), "restartable is not one copy"),
    ("a copy of 8 MiB", ("set", ("restartable", 0, "bytes"), "0x800000"),
     "a pristine copy is not 0x400000 bytes, naturally aligned"),
    ("a copy not aligned", ("set", ("restartable", 0, "hpa"),
                            "0x108a00000"), "naturally aligned"),
    ("a copy of another field", ("set", ("restartable", 0, "copy"), 1),
     "restartable are not"),
    ("a copy over G0's window", ("set", ("restartable", 0, "hpa"),
                                 "0x110000000"),
     "G0's window overlaps G1's copy"),
    ("a copy over the staging reserve", ("set", ("restartable", 0, "hpa"),
                                         "0x108400000"),
     "staging overlaps G1's copy"),
    ("two copies at one place", ("add", ("restartable",), {
        "domain": 0, "hpa": "0x108c00000", "bytes": "0x400000"}),
     "G1's copy overlaps G0's copy"),
    ("a copy below the free range", ("set", ("restartable", 0, "hpa"),
                                     "0x104000000"),
     "G1's copy is not in the free range 0x108600000 to 0x110000000"),
    ("a copy above the free range", ("set", ("restartable", 0, "hpa"),
                                     "0x118400000"), "free range"))
INSTANCE_4_EXPECT = ((
    "G0 g0_window memory execute map read write 0x80000000 0x4000000 0xdf",
    "G0 rx_page memory map read 0x84000000 0x1000 0x53",
    "G0 rx channel receive",
    "G1 g1_window memory execute map read write 0x80000000 0x4000000 0xdf",
    "G1 rx_page memory map read write 0x84000000 0x1000 0xd7",
    "G1 rx channel send",
    "G1 pool_page memory map read write 0x84001000 0x1000 0xd7",
    "G1 dev device drive", "G1 dev device interrupt", "G1 dev device reset",
    "dev pool_page memory read write"), ("G1 G0 rx_page yes",), (
    "9 types, 3 classes, 9 rules; 4 subjects and 11 objects, each labeled "
    "once", "rx_t: static, not revocable, single writer svc_t; svc_pool_t: "
    "reached by dev_t, not shared over owners", "F = D = {(svc_t, client_t)}"
    "; F+ = D+", "vacuous: no domain holds a domain permission and no "
    "delegation exists", "dev: svc_t alone has a device permission on dev_t, "
    "and its registers are in G1's root alone", "each unit's memory rules "
    "within its owner's, its reach mapped in its owner's root with its "
    "rights; no labeled memory on a register, a window, or an interrupt "
    "file; each page of a unit's registers its own; its reached registers, "
    "accesses, and controls its own", "dev: closed over dev0, in one unit, "
    "barred by nothing of I30 (d), and its reach at its elements' grain",
    "3 devices, each with at most one holder at run; each unit's master "
    "confined at its elements' grain, and bounded by a reset or named by the "
    "limit; 0 other masters, each of its recorded kind", "each source of a "
    "unit routed once, to a guest interrupt file on its owner's hart, its "
    "owner holding interrupt"))
CLIENT_RULES = ("allow client_t client_mem_t : memory { read write execute "
                "map };\nallow client_t rx_t         : memory { read map };\n"
                "allow client_t rx_t         : channel { receive };\n")
REGISTERS = {"gpa": "0x40000000", "hpa": "0x40000000", "bytes": "0x1000",
             "rights": ["read", "write"]}
WIRED = {"name": "aplic-s:5", "kind": "wired", "source": 5,
         "enters": "aplic-m", "delivered_by": "aplic-s"}
# Devices that the cases add to the description: one on the device's
# interrupt path, another master, and a host whose window places the
# device's registers (PLACED); a second unit, of the client's (SECOND).
DEV1 = {"name": "dev1", "kind": "interrupt-controller", "registers": [{
    "name": "registers", "base": "0x40003000", "size": "0x1000",
    "state_of_i32": False}], "windows": [], "sources": [], "identities": {},
    "controls": [], "boot_source": {"is": False}, "holders": [],
    "master": None}
DMA = dict(DEV1, name="dma0", kind="pci-function", registers=[], master={
    "requests": ["read", "write"], "passes": [], "picks_identity": False,
    "translated": False, "fetch_marked": False, "reset": "bounded",
    "reach": "all of memory"})
RUN = {"who": "firmware", "when": "run", "what": "it"}
THROUGH = ("set", ("H", "relations", "through", 0, "passes"), ["dev1", "e0"])
PLACED = [("add", ("H", "devices"), dict(DEV1, name="host", kind="pci-host",
                                         registers=[], windows=[{
                                             "name": "window",
                                             "base": "0x50000000",
                                             "size": "0x10000000"}])),
          ("set", ("H", "devices", 0, "registers", 0), {
              "name": "registers", "size": "0x1000", "placed_by": {},
              "windows": ["host:window"], "state_of_i32": False}),
          ("set", ("units", 0, "registers", 0, "hpa"), "0x50000000")]
SECOND = [("swap", "type monitor_mem_t;", "type monitor_mem_t; type ctl_t;"),
          ("rule", "allow client_t ctl_t : device { drive };"),
          need("client_t", "ctl_t", "device", "drive"),
          ("add", ("labeling", "objects"), {"name": "ctl", "class": "device",
                                            "type": "ctl_t"})]
CTL = {"name": "ctl", "owner": 0, "devices": ["dev1"], "registers": [dict(
    REGISTERS, domain=0, gpa="0x40003000", hpa="0x40003000")],
    "masters": [], "routes": [], "controls": [], "accesses": [],
    "acts": {"quiesce": [], "clear": [], "restart": []},
    "limit_names_owner": False}
NOT_SET = {"id": "holders", "what": "it"}
# The device's registers and the client's unit's, each a part of a page,
# placed in one page of the host's window.
SHARED = PLACED + [
    ("set", ("H", "devices", 0, "registers", 0, "size"), "0x100"),
    ("add", ("H", "devices"), dict(DEV1, registers=[dict(
        PLACED[1][2], size="0x100")]))] + SECOND + [
    ("add", ("units",), dict(CTL, registers=[dict(CTL["registers"][0],
                                                  hpa="0x50000000")]))]
COARSE = ("set", ("H", "elements", 0, "grain"), 8192)


def window_reach(gpa, hpa, size):
    """Edits that give the device, under the coarser grain, a reach of
    the service's window, and the rule that allows it."""
    return [COARSE, ("set", ("units", 0, "masters", 0, "reach"), [{
        "gpa": gpa, "hpa": hpa, "bytes": size, "rights": ["read", "write"]}]),
        ("rule", "allow dev_t svc_mem_t : memory { read write };"),
        need("dev_t", "svc_mem_t", "memory", "read", "write")]
# Its ten variants (R5.7): (variant, failing analyses, edits); an edit
# whose path begins with "H" is the platform description's. need[3] is
# svc_t's channel need.
VARIANTS_4 = (
    ("1", "a reach into the client's memory", ["A3", "A4", "A6", "A10"],
     [("rule", "allow dev_t client_mem_t : memory { read };")]),
    ("2", "a second type with a device permission", ["A4", "A9"],
     [("rule", "allow client_t dev_t : device { interrupt };")]),
    ("3", "the registers as memory", ["A2", "A3", "A4"],
     [("rule", "allow svc_t dev_t : memory { read write map };")]),
    # In the MVP's form a second VS domain of svc_t has a window of
    # svc_mem_t beside the service's, and the accepted A3 reads I1 per VS
    # domain: A3 fails beside A9, which refuses the variant (R5.9).
    ("4", "a second VS domain of svc_t, the registers in its root too",
     ["A3", "A9"], [("set", ("labeling", "subjects", 1, "type"), "svc_t"),
                    ("set", ("labeling", "objects", 0, "type"), "svc_mem_t"),
                    ("swap", CLIENT_RULES,
                     "allow svc_t rx_t : channel { receive };\n"),
                    ("add", ("need", 3, "permissions"), "receive"),
                    ("add", ("units", 0, "registers"),
                     dict(REGISTERS, domain=0))]),
    ("5", "a reach frame that the service's root does not map", ["A10"],
     [("set", ("pages", 1, "rights", 1), [])]),
    ("6", "registers of the device on a page of svc_pool_t", ["A10"],
     [("add", ("H", "devices", 0, "registers"), {
         "name": "pool", "base": "0x118001000", "size": "0x1000",
         "state_of_i32": False})]),
    ("7", "a register page shared with a device that the firmware drives",
     ["A10", "A11"],
     [("set", ("H", "devices", 0, "registers", 0, "size"), "0x800"),
      ("add", ("H", "devices"), {
          "name": "fwdev", "kind": "uart", "registers": [{
              "name": "registers", "base": "0x40000800", "size": "0x800",
              "state_of_i32": False}], "windows": [], "sources": [],
          "identities": {}, "controls": [], "boot_source": {"is": False},
          "master": None, "holders": [
              {"who": "firmware", "when": "run", "what": "its console"}]})]),
    ("8", "no enforcing element", ["A11", "A12"],
     [("set", ("H", "devices", 0, "master", "passes"), []),
      ("set", ("H", "elements", 0, "passes"), [])]),
    ("9", "the route's delivery point on the client's hart", ["A13"],
     [("set", ("units", 0, "routes", 0, "file"), "file-h1-g1")]),
    ("10", "an access that may change the register with the reset",
     ["A10"], [("add", ("units", 0, "accesses"), {
         "register": "rstc:registers", "read": [],
         "change": ["rstc:dev0-reset"]})]))
# Its other defects, each built to break one rule with a unit: (case,
# failing analyses, edits); labeling objects[3] is pool_page's, need[8]
# dev_t's.
UNIT_CASES = (
    ("a unit left unlabeled", ["A1"], [("drop", ("labeling", "objects", 5))]),
    ("a unit's type on another object", ["A1"],
     [("set", ("labeling", "objects", 3, "type"), "dev_t")]),
    ("a unit labeled twice", ["A1"], [("add", ("labeling", "objects"), {
        "name": "dev", "class": "device", "type": "dev_t"})]),
    ("a rule of a unit's type, the unit without a master", ["A2"],
     [("set", ("H", "devices", 0, "master"), None),
      ("set", ("units", 0, "masters"), [])]),
    ("map for a unit's type", ["A3"],
     [("swap", "svc_pool_t      : memory { read write };",
       "svc_pool_t      : memory { read write map };"),
      ("add", ("need", 8, "permissions"), "map")]),
    ("a channel permission for a unit's type", ["A3"],
     [("rule", "allow dev_t rx_t : channel { send };"),
      need("dev_t", "rx_t", "channel", "send")]),
    ("a read that is not of memory for a unit's type", ["A2", "A3"],
     [("swap", "class device  {", "class manifest { read }\nclass device  {"),
      ("rule", "allow dev_t svc_pool_t : manifest { read };"),
      need("dev_t", "svc_pool_t", "manifest", "read")]),
    ("a unit's type on monitor memory", ["A3", "A10"],
     [("rule", "allow dev_t monitor_mem_t : memory { read };"),
      need("dev_t", "monitor_mem_t", "memory", "read")]),
    ("a domain rule on a unit's type", ["A2", "A3"],
     [("swap", "class device  {", "class domain { enter switch_to "
       "terminate pause }\nclass device  {"),
      ("rule", "allow client_t dev_t : domain { pause };"),
      need("client_t", "dev_t", "domain", "pause")]),
    ("the registers' drive allowed by no rule", ["A8"],
     [("swap", "device { drive interrupt reset }",
       "device { interrupt reset }")]),
    ("the route's interrupt allowed by no rule", ["A8", "A13"],
     [("swap", "device { drive interrupt reset }", "device { drive reset }")]),
    ("the control grant's reset allowed by no rule", ["A8"],
     [("swap", "device { drive interrupt reset }",
       "device { drive interrupt }")]),
    ("an access grant's drive allowed by no rule", ["A8"],
     [("swap", "device { drive interrupt reset }",
       "device { interrupt reset }"), ("drop", ("units", 0, "registers", 0)),
      ("add", ("units", 0, "accesses"), {
          "register": "dev0:registers", "read": ["status"], "change": []})]),
    ("a reached register's drive allowed by no rule", ["A8", "A10"],
     [("swap", "device { drive interrupt reset }",
       "device { interrupt reset }"), ("drop", ("units", 0, "registers", 0)),
      ("add", ("units", 0, "masters", 0, "registers"), {
          key: REGISTERS[key] for key in ("hpa", "bytes", "rights")})]),
    ("the reach allowed by no rule", ["A8"],
     [("swap", "allow dev_t svc_pool_t      : memory { read write };\n",
       "")]),
    ("a reach beyond every labeled object", ["A8", "A10"],
     [("add", ("units", 0, "masters", 0, "reach"), {
         "gpa": "0x84002000", "hpa": "0x118002000", "bytes": "0x1000",
         "rights": ["read"]})]),
    ("execute in a register's leaf", ["A8"],
     [("set", ("units", 0, "registers", 0, "rights"),
       ["read", "write", "execute"])]),
    # R5.6 names no holder for the reset's register: the firmware holding
    # it as it runs changes no verdict.
    ("the reset's register held by the firmware at run", [],
     [("add", ("H", "devices", 1, "holders"), {
         "who": "firmware", "when": "run", "what": "the reset"})]),
    # Values that the description's form holds, judged by the analyses:
    # a boot source, a source that two devices raise, and each reset bound.
    ("the device a boot source", ["A11"],
     [("set", ("H", "devices", 0, "boot_source", "is"), True)]),
    ("a routed source that another device raises too", ["A11"],
     [("add", ("H", "devices", 0, "sources"), WIRED),
      ("add", ("H", "devices", 1, "sources"), WIRED),
      ("add", ("H", "relations", "sources"), {
          "source": WIRED["name"], "devices": ["dev0", "rstc"]}),
      ("add", ("units", 0, "routes"), {"source": WIRED["name"],
                                       "file": "file-h2-g1"})]),
    ("a reset that bounds nothing, the limit naming no owner", ["A12"],
     [("set", ("H", "devices", 0, "master", "reset"), "unbounded")]),
    ("a reset bound not established, the limit naming the owner", [],
     [("set", ("H", "devices", 0, "master", "reset"), "not-established"),
      ("add", ("H", "not_established"), {"id": "reset-bound", "what": "it"}),
      ("set", ("units", 0, "limit_names_owner"), True)]),
    # A9.
    ("the device permissions the client's alone", ["A8", "A9", "A13"],
     [("swap", "allow svc_t dev_t", "allow client_t dev_t"),
      need("client_t", "dev_t", "device", "drive", "interrupt", "reset")]),
    ("no device permission, and dev_t a rule's source", ["A8", "A9", "A13"],
     [("swap", "allow svc_t dev_t           : device { drive interrupt "
       "reset };\n", "")]),
    # A10.
    ("the reach's write beyond the root's", ["A10"],
     [("set", ("pages", 1, "rights", 1), ["read"])]),
    ("the reach on a frame that its GPA does not map", ["A8", "A10"],
     [("set", ("units", 0, "masters", 0, "reach", 0, "hpa"),
       "0x118000000")]),
    ("a register on the declared page", ["A10"],
     [("add", ("H", "devices", 0, "registers"), {
         "name": "rx", "base": "0x118000000", "size": "0x1000",
         "state_of_i32": False})]),
    ("a window on the declared page", ["A10"],
     [("add", ("H", "devices", 1, "windows"), {
         "name": "rx", "base": "0x118000000", "size": "0x1000"})]),
    ("an interrupt file on the declared page", ["A10"],
     [("set", ("H", "interrupt_files", 0, "base"), "0x118000000")]),
    ("state of I32 on the registers' page", ["A10"],
     [("set", ("H", "devices", 0, "registers", 0, "state_of_i32"), True)]),
    ("an interrupt file on the registers' page", ["A10"],
     [("set", ("H", "interrupt_files", 0, "base"), "0x40000000")]),
    ("a registers page with none of them", ["A10"],
     [("set", ("units", 0, "registers", 0, "hpa"), "0x40003000")]),
    ("a window on the registers' page", ["A10"],
     [("add", ("H", "devices", 1, "windows"), {
         "name": "bus", "base": "0x40000000", "size": "0x1000"})]),
    ("the registers placed in their window", [], PLACED),
    ("the registers placed outside their window", ["A10"], PLACED + [
        ("set", ("units", 0, "registers", 0, "hpa"), "0x60000000")]),
    ("the registers placed at no multiple of their size", ["A10"], PLACED + [
        ("set", ("H", "devices", 0, "registers", 0, "size"), "0x2000"),
        ("set", ("units", 0, "registers", 0, "bytes"), "0x2000"),
        ("set", ("units", 0, "registers", 0, "hpa"), "0x50001000")]),
    ("another unit's registers placed in the unit's page", ["A10", "A11"],
     SHARED),
    ("another unit's registers placed in the next page", [], SHARED[:-1] + [
        ("add", ("units",), dict(CTL, registers=[dict(CTL["registers"][0],
                                                      hpa="0x50001000")]))]),
    ("the registers placed, state of I32", ["A10"], PLACED + [
        ("set", ("H", "devices", 0, "registers", 0, "state_of_i32"), True)]),
    ("the registers' record larger than the placed register", ["A10"],
     PLACED + [("set", ("units", 0, "registers", 0, "bytes"), "0x2000")]),
    ("another device's register placed in the window", ["A10"],
     [PLACED[0], ("set", ("H", "devices", 1, "registers", 0), dict(
         PLACED[1][2], name="registers")), PLACED[2]]),
    ("a reached register within the unit's registers", [],
     [("add", ("units", 0, "masters", 0, "registers"), {
         key: REGISTERS[key] for key in ("hpa", "bytes", "rights")})]),
    ("a reached register outside the unit's registers", ["A10"],
     [("add", ("units", 0, "masters", 0, "registers"), {
         "hpa": "0x40001000", "bytes": "0x1000", "rights": ["read"]})]),
    ("an access to another device's register", ["A10"],
     [("add", ("units", 0, "accesses"), {
         "register": "rstc:registers", "read": ["status"], "change": []})]),
    ("an access to the unit's state of I32", ["A10"],
     [("add", ("H", "devices", 0, "registers"), {
         "name": "configuration", "base": "0x40004000", "size": "0x1000",
         "state_of_i32": True}),
      ("add", ("units", 0, "accesses"), {
          "register": "dev0:configuration", "read": [], "change": []})]),
    ("an access that may change a control in the unit's register", ["A10"],
     [("add", ("H", "devices", 0, "controls"), {
         "name": "dev0:enable", "extent": "registers", "offset": "0x0",
         "bits": [0], "affects": ["dev0"]}),
      ("add", ("units", 0, "accesses"), {
          "register": "dev0:registers", "read": [],
          "change": ["dev0:enable"]})]),
    ("a control grant of a control that affects another device", ["A10"],
     [("add", ("H", "devices", 0, "controls"), {
         "name": "dev0:all", "extent": "registers", "offset": "0x4",
         "bits": [0], "affects": ["dev0", "e0"]}),
      ("set", ("units", 0, "controls", 0, "control"), "dev0:all")]),
    # A11: what joins devices, I30 (d)'s bars, two units, and the grain.
    ("an act whose control affects another device", ["A11"],
     [("add", ("H", "devices", 1, "controls"), {
         "name": "rstc:all", "extent": "registers", "offset": "0x4",
         "bits": [1], "affects": ["dev0", "e0"]}),
      ("set", ("units", 0, "acts", "quiesce"), ["rstc:all"])]),
    ("an identity that another device claims", ["A11"],
     [("set", ("H", "devices", 1, "identities"), {"e0": "0x0008"})]),
    ("another master that picks its identity at the element", ["A11"],
     [("add", ("H", "devices"), dict(DMA, master=dict(
         DMA["master"], passes=["e0"], picks_identity=True))),
      ("add", ("other_masters",), {"master": "dma0", "kind": "quiesced",
                                   "reach": None})]),
    ("another master at the element, not picking its identity", [],
     [("add", ("H", "devices"), dict(DMA, master=dict(
         DMA["master"], passes=["e0"]))),
      ("add", ("other_masters",), {"master": "dma0", "kind": "quiesced",
                                   "reach": None})]),
    ("another master that picks its identity where the device has none", [],
     [("add", ("H", "devices"), dict(DMA, master=dict(
         DMA["master"], passes=["e0"], picks_identity=True))),
      ("set", ("H", "devices", 0, "identities"), {}),
      ("add", ("other_masters",), {"master": "dma0", "kind": "quiesced",
                                   "reach": None})]),
    ("a medium that another device drives", ["A11"],
     [("add", ("H", "relations", "media"), {"devices": ["dev0", "rstc"],
                                            "what": "one bus"})]),
    ("another device behind the device", ["A11"],
     [("add", ("H", "relations", "behind"), {"devices": ["dev0", "rstc"],
                                             "what": "it"})]),
    ("another device that moves data for the device", ["A11"],
     [("add", ("H", "relations", "moves"), {"devices": ["dev0", "rstc"],
                                            "what": "it"})]),
    ("an unrouted source that another device raises too", ["A13"],
     [("add", ("H", "devices", 0, "sources"), WIRED),
      ("add", ("H", "devices", 1, "sources"), WIRED)]),
    ("the interrupt passing a device that nothing holds", [],
     [("add", ("H", "devices"), DEV1), THROUGH]),
    ("the interrupt passing a device that the firmware holds", ["A11"],
     [("add", ("H", "devices"), dict(DEV1, holders=[RUN])), THROUGH]),
    ("the interrupt passing a held device's state of I32 alone", [],
     [("add", ("H", "devices"), dict(DEV1, holders=[RUN], registers=[dict(
         DEV1["registers"][0], state_of_i32=True)])), THROUGH]),
    ("the interrupt, unrouted, passing a held device", ["A13"],
     [("add", ("H", "devices"), dict(DEV1, holders=[RUN])), THROUGH,
      ("set", ("units", 0, "routes"), [])]),
    ("the interrupt passing a unit of the client's", ["A11"],
     [("add", ("H", "devices"), DEV1), THROUGH, ("add", ("units",), CTL)]
     + SECOND),
    ("the device held by the firmware at run", ["A11", "A12"],
     [("add", ("H", "devices", 0, "holders"), RUN)]),
    ("the device held by the boot chain at boot", [],
     [("add", ("H", "devices", 0, "holders"), {
         "who": "boot-chain", "when": "boot", "what": "it"})]),
    ("a fact not established of the device", ["A11"],
     [("add", ("H", "not_established"), dict(NOT_SET, devices=["dev0"]))]),
    ("a fact not established of another device", [],
     [("add", ("H", "not_established"), dict(NOT_SET, devices=["rstc"]))]),
    ("a fact not established that names no device", ["A11"],
     [("add", ("H", "not_established"), NOT_SET)]),
    ("the device in two units", ["A11", "A12", "A13"],
     [("add", ("units",), dict(CTL, devices=["dev0"], registers=[],
                               masters=[{"master": "dev0", "reach": [],
                                         "registers": []}]))] + SECOND),
    ("the element's grain coarser than the pool", ["A11", "A12"],
     [COARSE]),
    ("a reach of two pages, each finer than the grain", ["A11"],
     [COARSE,
      ("set", ("units", 0, "masters", 0, "reach", 0), {
          "gpa": "0x84000000", "hpa": "0x118000000", "bytes": "0x2000",
          "rights": ["read", "write"]}),
      ("rule", "allow dev_t rx_t : memory { read write };"),
      need("dev_t", "rx_t", "memory", "read", "write")]),
    ("a reach of unlabeled memory, finer than the grain", ["A8", "A10",
                                                          "A12"],
     [COARSE, ("set", ("units", 0, "masters", 0, "reach", 0), {
         "gpa": "0x80000000", "hpa": "0x120000000", "bytes": "0x1000",
         "rights": ["read", "write"]})]),
    # The declared page starts on the coarser grain and ends inside it.
    ("a reach of the declared page alone, finer than the grain",
     ["A11", "A12"],
     [COARSE, ("set", ("units", 0, "masters", 0, "reach"), [{
         "gpa": "0x84000000", "hpa": "0x118000000", "bytes": "0x1000",
         "rights": ["read", "write"]}]),
      ("rule", "allow dev_t rx_t : memory { read write };"),
      need("dev_t", "rx_t", "memory", "read", "write")]),
    # A12.
    ("a reach of the window, finer than the grain", ["A12"],
     window_reach("0x80000000", "0x114000000", "0x1000")),
    ("a reach whose GPA alone is finer than the grain", ["A10", "A12"],
     window_reach("0x80001000", "0x114002000", "0x2000")),
    ("a reach whose frame alone is finer than the grain", ["A10", "A12"],
     window_reach("0x80002000", "0x114001000", "0x2000")),
    ("another device with two holders at run", ["A12"],
     [("add", ("H", "devices", 1, "holders"), RUN),
      ("add", ("H", "devices", 1, "holders"), dict(RUN, who="boot-chain"))]),
    ("an element that does not pass the device", ["A12"],
     [("set", ("H", "elements", 0, "passes"), [])]),
    ("an element that says it does not pass the device", ["A12"],
     [("set", ("H", "elements", 0, "does_not_pass"), ["dev0"])]),
    ("the master picking its identity", ["A12"],
     [("set", ("H", "devices", 0, "master", "picks_identity"), True)]),
    ("an element that applies the reach to no message", ["A12"],
     [("set", ("H", "elements", 0, "applies"), ["read", "write"])]),
    ("the master's translated requests", ["A12"],
     [("set", ("H", "devices", 0, "master", "translated"), True)]),
    ("the master's marked fetches", ["A12"],
     [("set", ("H", "devices", 0, "master", "fetch_marked"), True)]),
    ("a master that issues nothing and passes no element", ["A11", "A12"],
     [("set", ("H", "devices", 0, "master", "requests"), []),
      ("set", ("H", "devices", 0, "master", "passes"), [])]),
    ("another master with no record", ["A12"],
     [("add", ("H", "devices"), DMA)]),
    ("another master in the limit, with its reach", [],
     [("add", ("H", "devices"), DMA), ("add", ("other_masters",), {
         "master": "dma0", "kind": "limit", "reach": "all of memory"})]),
    ("another master recorded with another reach", ["A12"],
     [("add", ("H", "devices"), DMA), ("add", ("other_masters",), {
         "master": "dma0", "kind": "tcb", "reach": "less"})]),
    ("another master recorded twice", ["A12"],
     [("add", ("H", "devices"), DMA)] + [("add", ("other_masters",), {
         "master": "dma0", "kind": "quiesced", "reach": None})] * 2),
    ("the unit's master recorded as another", ["A12"],
     [("add", ("other_masters",), {"master": "dev0", "kind": "quiesced",
                                   "reach": None})]),
    ("a reset bound not established, the limit naming no owner", ["A12"],
     [("set", ("H", "devices", 0, "master", "reset"), "not-established"),
      ("add", ("H", "not_established"), {"id": "reset-bound", "what": "it"})]),
    # A13.
    ("the route left out", ["A13"], [("set", ("units", 0, "routes"), [])]),
    ("a second route of the source", ["A13"],
     [("add", ("units", 0, "routes"), {"source": "dev0:message",
                                       "file": "file-h2-g1"})]),
    ("a route of another device's source", ["A13"],
     [("add", ("H", "devices", 1, "sources"), {
         "name": "rstc:message", "kind": "message", "vectors": 1}),
      ("add", ("units", 0, "routes"), {"source": "rstc:message",
                                       "file": "file-h2-g1"})]),
    ("a route to the owner's hart's S-level file", ["A13"],
     [("add", ("H", "interrupt_files"), {
         "name": "file-h2-s", "hart": 2, "level": "s", "base": "0x28010000",
         "size": "0x1000"}),
      ("set", ("units", 0, "routes", 0, "file"), "file-h2-s")]),
    ("two routes at one file with one identity", ["A13"],
     [("add", ("H", "devices", 0, "sources"), WIRED),
      ("set", ("units", 0, "routes", 0, "identity"), 7),
      ("add", ("units", 0, "routes"), {"source": WIRED["name"],
                                       "file": "file-h2-g1",
                                       "identity": 7})]),
    ("two routes at one file with no identity", [],
     [("add", ("H", "devices", 0, "sources"), WIRED),
      ("add", ("units", 0, "routes"), {"source": WIRED["name"],
                                       "file": "file-h2-g1"})]),
    ("a unit with no source, and no interrupt permission", [],
     [("set", ("H", "devices", 0, "sources"), []),
      ("set", ("H", "relations", "through"), []),
      ("set", ("units", 0, "routes"), []),
      ("swap", "device { drive interrupt reset };", "device { drive reset };"),
      ("set", ("need", 4, "permissions"), ["drive", "reset"])]))
# Each malformed record or description, refused with no report: (case,
# edits, its reason).
REFUSALS_4 = (
    ("no unit", [("set", ("units",), [])], "assigns no unit"),
    ("a unit's unknown field", [("set", ("units", 0, "spare"), 1)],
     "units are not"),
    ("a device named twice in a unit", [("add", ("units", 0, "devices"),
                                         "dev0")], "devices are not names"),
    ("a reach without its gpa", [("drop", ("units", 0, "masters", 0,
                                           "reach", 0, "gpa"))],
     "reach are not"),
    ("an access field that is no name", [("add", ("units", 0, "accesses"), {
        "register": "dev0:registers", "read": [1], "change": []})],
     "access fields are not names"),
    ("a description named by no SHA-256", [("set", (
        "platform_description", "sha256"), "x")],
     "is not a name and a SHA-256"),
    ("a unit of no VS domain", [("set", ("units", 0, "owner"), 2)],
     "is not a VS domain's unit"),
    ("a unit without its acts", [("drop", ("units", 0, "acts", "clear"))],
     "is not a VS domain's unit"),
    ("registers in no root", [("set", ("units", 0, "registers", 0,
                                       "domain"), 2)], "in no VS domain's"),
    ("a control grant of drive", [("set", ("units", 0, "controls", 0,
                                           "permission"), "drive")],
     "not of reset"),
    ("a route to no file", [("set", ("units", 0, "routes", 0, "file"), "")],
     "names nothing"),
    ("an act named twice", [("add", ("units", 0, "acts", "clear"),
                             "rstc:dev0-reset")], "acts are not names"),
    ("a secret page in v4", [("set", ("pages", 1, "kind"), "secret")],
     "is not a channel or private page"),
    ("registers not in pages", [("set", ("units", 0, "registers", 0,
                                         "bytes"), "0x800")],
     "is not in pages"),
    ("registers at the pool's GPA", [("set", ("units", 0, "registers", 0,
                                              "gpa"), "0x84001000")],
     "in G1's root, pool_page overlaps dev's registers"),
    ("a quiesced master with a reach", [("add", ("other_masters",), {
        "master": "dev0", "kind": "quiesced", "reach": []})],
     "a quiesced one has a reach"),
    ("an other master of no kind", [("add", ("other_masters",), {
        "master": "e0", "kind": "named", "reach": None})], "not of a kind"),
    ("another description's identity", [("set", (
        "platform_description", "sha256"), "0" * 64)],
     "platform_description is not"),
    ("a device that the description has not", [("set", (
        "units", 0, "devices"), ["dev1"])], "names a device"),
    ("a master without its record", [("set", ("units", 0, "masters"), [])],
     "one record for each master"),
    ("a source that the description has not", [("set", (
        "units", 0, "routes", 0, "source"), "dev0:wired")], "routes name"),
    ("an act that the description has not", [("set", (
        "units", 0, "acts", "clear"), ["dev0:stop"])],
     "control grants or acts"),
    ("an access to a register that it has not", [("add", (
        "units", 0, "accesses"), {"register": "dev0:bar", "read": [],
                                  "change": []})], "access grants name"),
    ("an other master that is no master", [("add", ("other_masters",), {
        "master": "rstc", "kind": "limit", "reach": None})],
     "no master of the description"),
    ("a description of another schema", [("set", ("H", "schema"),
                                          "be-mvp-platform-v1")],
     f"not a {PLATFORM_SCHEMA} description"),
    ("relations without media", [("drop", ("H", "relations", "media"))],
     f"not a {PLATFORM_SCHEMA} description"),
    ("a page that is no number", [("set", ("H", "page"), "4K")],
     "its page is not a number"),
    ("a page of no bytes", [("set", ("H", "page"), 0)], "its page is zero"),
    ("an element's grain of zero", [("set", ("H", "elements", 0, "grain"),
                                     0)], "an element's grain is zero"),
    ("a register of no bytes", [("set", ("H", "devices", 0, "registers", 0,
                                         "size"), "0x0")],
     "a register's size is zero"),
    ("a window of no bytes", [("add", ("H", "devices", 1, "windows"), {
        "name": "bus", "base": "0x50000000", "size": "0x0"})],
     "a window's size is zero"),
    ("an interrupt file of no bytes", [("set", (
        "H", "interrupt_files", 0, "size"), "0x0")], "a file's size is zero"),
    ("a file at no level of the list", [("set", (
        "H", "interrupt_files", 0, "level"), "vs")], "the interrupt file"),
    ("a device of no kind of the list", [("set", (
        "H", "devices", 0, "kind"), "dma")], "the device 'dev0'"),
    ("the monitor as a holder", [("add", ("H", "devices", 0, "holders"), {
        "who": "monitor", "when": "run", "what": "it"})],
     "the device 'dev0'"),
    ("a holder at no time of the list", [("add", (
        "H", "devices", 0, "holders"), {"who": "firmware", "when": "later",
                                        "what": "it"})], "the device 'dev0'"),
    ("a placed register without windows", [("add", (
        "H", "devices", 0, "registers"), {
            "name": "bar", "size": "0x1000", "placed_by": {}, "windows": [],
            "state_of_i32": False})], "the register 'dev0:bar'"),
    ("a placed register in a window that it has not", [("add", (
        "H", "devices", 0, "registers"), {
            "name": "bar", "size": "0x1000", "placed_by": {},
            "windows": ["e0:none"], "state_of_i32": False})],
     "a window of dev0:bar is none"),
    ("a boot source that is no truth value", [("set", (
        "H", "devices", 0, "boot_source"), {"is": "no"})],
     "the device 'dev0'"),
    ("a source listed twice by its device", [("add", (
        "H", "devices", 0, "sources"), {"name": "dev0:message",
                                        "kind": "message", "vectors": 1})],
     "the source 'dev0:message' of dev0"),
    ("one name for two sources", [("add", ("H", "devices", 1, "sources"), {
        "name": "dev0:message", "kind": "message", "vectors": 2})],
     "the source 'dev0:message' of rstc"),
    ("a control named as a source", [("set", (
        "H", "devices", 1, "controls", 0, "name"), "dev0:message")],
     "is a source's name"),
    ("a source of no kind of the list", [("set", (
        "H", "devices", 0, "sources", 0, "kind"), "level")],
     "the source 'dev0:message' of dev0"),
    ("a control in no register of its device", [("set", (
        "H", "devices", 1, "controls", 0, "extent"), "none")],
     "a control of rstc"),
    ("a control of a device that it has not", [("set", (
        "H", "devices", 1, "controls", 0, "affects"), ["dev9"])],
     "the control rstc:dev0-reset affects"),
    ("a request of no kind of the list", [("add", (
        "H", "devices", 0, "master", "requests"), "fetch")],
     "the master dev0"),
    ("a reset bound of no value of the list", [("set", (
        "H", "devices", 0, "master", "reset"), "maybe")], "the master dev0"),
    ("an element applied to no kind of the list", [("add", (
        "H", "elements", 0, "applies"), "fetch")], "the element 'e0'"),
    ("an element passing a device that it has not", [("add", (
        "H", "elements", 0, "passes"), "dev9")], "the element 'e0'"),
    ("a master passing an element that it has not", [("set", (
        "H", "devices", 0, "master", "passes"), ["e9"])],
     "an element that the description has not"),
    ("a relation that is no object", [("add", ("H", "relations", "pages"),
                                       "dev0")],
     f"not a {PLATFORM_SCHEMA} description"),
    ("a medium of a device that it has not", [("add", (
        "H", "relations", "media"), {"devices": ["dev0", "dev9"]})],
     "a relation of media"),
    ("a medium of one device", [("add", ("H", "relations", "media"), {
        "devices": ["dev0"]})], "a relation of media"),
    ("a medium whose devices are not sorted", [("add", (
        "H", "relations", "media"), {"devices": ["rstc", "dev0"]})],
     "a relation of media"),
    ("a source passing what its device does not raise", [("add", (
        "H", "relations", "through"), {"device": "rstc", "source":
                                       "dev0:message", "passes": ["e0"]})],
     "a relation of through"),
    ("a source passing by a device that is no name", [("add", (
        "H", "relations", "through"), {"device": ["dev0"], "source":
                                       "dev0:message", "passes": ["e0"]})],
     "a relation of through"),
    ("an act of a control that it has not", [("add", (
        "H", "relations", "acts"), {"control": "rstc:none",
                                    "affects": ["dev0"]})],
     "a relation of acts"),
    ("a fact not established without its id", [("add", (
        "H", "not_established"), {"what": "it"})],
     "not established is malformed"))
# Each ill-formed policy: (statements after HEAD, its refusal).
HEAD = "type a; type b;\nclass memory { read write execute map }\n"
PARSER = (
    ("allow a c : memory { read };", "line 3: c is not declared"),
    ("allow a b : channel { send };", "channel is not declared"),
    ("allow a b : memory { fly };", "{ fly } is empty or not memory's"),
    ("allow a b : memory { };", "{  } is empty or not memory's"),
    ("allow a b : memory { read };\ntype c;", "type statement after a rule"),
    ("type a;", "a is declared twice"),
    ("allow a b : memory { read read };", "or repeats"),
    ("class channel { send }", "class channel { send } is not a v1 class"),
    ("class channel { send receive };", "';' is not a statement"),
    ("type c, d;", "',' is not in the notation"),
    ("allow a b : memory { read", "'allow a b : memory { read' is not a"),
    ("type type;", "a name is a keyword or not a name"),
    ("type c;\r\n", "'\\r' is not in the notation"))


def mutation_test(layout_path):
    layout, wrong, rejected, total = read_layout(layout_path), [], 0, 0
    for name, directory, mutations, described in (
            ("te-poc", MVP_DIR / "scenarios" / "te-poc", MUTATIONS, False),
            ("anchor", MVP_DIR / "scenarios" / "anchor", MUTATIONS_V3,
             False), ("instance-4", INSTANCE_4, VARIANTS_4, True)):
        scenario, policy = load(directory)
        platform = load_platform((directory / "platform.json").read_bytes(
        )) if described else None
        wrong += [f"{name}: {problem}" for problem in problems(analyze(
            scenario, policy, layout, platform))]
        for row, case, wanted, edits in mutations:
            got = failing(scenario, policy, layout, edits, platform=platform)
            rejected += got == wanted
            print(f"ok {name} {row}: {case}: rejected by {','.join(got)}"
                  if got == wanted else f"BE_MVP_POLICY_MUTATIONS: FAIL "
                  f"{name}: {case}: rejected by {','.join(got) or 'none'}")
        total += len(mutations)
    for problem in wrong:
        print(f"BE_MVP_POLICY_MUTATIONS: FAIL {problem}")
    wrong += [None] * (total - rejected)
    print(f"BE_MVP_POLICY_MUTATIONS: {'FAIL' if wrong else 'PASS'} "
          f"mutations={total} rejected={rejected}")
    return 1 if wrong else 0


def restart_self_test(layout, check):
    """self_test()'s cases of restart (planning/mvp-m18-design.md, 4.3,
    4.5, and 5.3, rows 6, 7, 11, 20, and 21): its policy, anchor's with
    the design's lines, passes A1 to A8 with its grants, flows, and
    details; its report holds its bindings and its pristine copy; the
    configuration identity binds each grant, binding, restart bit, and
    copy, and the core identity none of them; a copy that ends at G0's
    window passes, the free range's end included; each malformed record is
    refused, not reported; a policy whose classes are not v6's fails A1,
    and v6's classes are no v1 scenario's; each negative fails as it
    declares; and each test scenario passes with its grants and bindings,
    and changes nothing else of restart."""
    scenario, policy = load(RESTART)
    base = analyze(scenario, policy, layout)
    granted, flowing, details = RESTART_EXPECT

    def acting(report):
        return tuple(" ".join([g["subject"], g["object"], g["class"]] + g[
            "permissions"]) for g in report["grants"] if g["class"] in (
                "domain", "notification")), tuple(
            f"{b['from']} {b['to']} {b['bits']} {b['restart_bit']}"
            for b in report["bindings"])

    def failed(report):
        return [c["analysis"] for c in report["checks"]
                if c["result"] == "fail"]

    ours = parse(policy.decode("ascii"), True)
    anchor = load(MVP_DIR / "scenarios" / "anchor")
    theirs = parse(anchor[1].decode("ascii"))
    block = re.search(r"^`restart`'s policy, with `anchor`'s types:\n\n```\n"
                      r"(.*?)^```", M18_DESIGN.read_text(encoding="utf-8"),
                      re.S | re.M)
    lines = [" ".join(line.split()) for line in (
        block.group(1) if block else "").splitlines() if line.strip()]
    added = [rule.text for rule in ours.rules if rule.text in lines]
    check("restart: policy.te is anchor's, without the secret, with the "
          "design's lines (4.5)", len(lines) == 5 and len(added) == 3 and [
              f"class {name} {{ {' '.join(perms)} }}" for name, perms in
              ours.classes.items() if name not in theirs.classes or
              perms != theirs.classes[name]] == lines[:2] and lines[2:] ==
          added and [rule.text for rule in ours.rules if rule.text not in
                     added] == [rule.text for rule in theirs.rules if
                                rule.cls != "domain" and "secret_t" not in
                                rule.text] and ours.types == [
              name for name in theirs.types if name != "secret_t"])
    check("restart: all eight checks pass, with its grants, each with its "
          "own rule, and its flows", not problems(base) and [
              item["result"] for item in base["checks"]] == ["pass"] * 8 and
          [" ".join([g["subject"], g["object"], g["class"]] +
                    g["permissions"] + list((g["derived"] or {}).values()))
           for g in base["grants"]] == list(granted) and [
              g["source"] for g in base["grants"]] == [
              rule["text"] for rule in base["policy"]["rules"]] and [
              " ".join(f[key] for key in ("from_subject", "to_subject",
                                          "via_object", "declared"))
              for f in base["flows"]] == list(flowing) and tuple(
              item["detail"] for item in base["checks"][2:7]) == details and
          acting(base) == RESTART_ACTS)
    check("restart: the report's bindings and pristine copy", base[
        "schema"] == REPORT_SCHEMA_V5 and sorted(base) == sorted((
            "schema", "scenario", "identity", "configuration", "policy",
            "labeling", "subjects", "objects", "grants", "flows", "checks",
            "bindings", "restartable")) and base["bindings"] == [
        {"from": "G0", "to": "G1", "bits": "0xffffffff",
         "restart_bit": None},
        {"from": "G1", "to": "G0", "bits": "0xffffffff",
         "restart_bit": 63}] and base["restartable"] == [
        {"subject": "G1", "domain_index": 1, "hpa": "0x108c00000",
         "bytes": "0x400000"}] and render(base) == render(analyze(
             scenario, policy, layout)))
    for what, change in (
            ("a grant", ("set", ("grants", 0, "permissions"), [
                "pause", "terminate", "enter"])),
            ("a binding's bits", ("set", ("bindings", 0, "bits"),
                                  "0xfffffff")),
            ("a restart bit", ("set", ("bindings", 1, "restart_bit"), 62)),
            ("a restart bit's absence", ("drop", ("bindings", 1,
                                                  "restart_bit"))),
            ("a pristine copy", ("set", ("restartable", 0, "hpa"),
                                 "0x108800000"))):
        other = analyze(*edit(scenario, policy, [change]), layout)
        check(f"restart: the configuration identity binds {what}, and the "
              "core identity does not", not problems(other) and other[
                  "identity"]["configuration_identity"] != base["identity"][
                  "configuration_identity"] and other["identity"][
                  "core_identity"] == base["identity"]["core_identity"])
    # The free range ends where G0's window starts, and that end is
    # included: the last copy, at G0_HPA less COPY_BYTES, passes (4.3).
    last = f"{layout['G0_HPA'] - COPY_BYTES:#x}"
    try:
        ended = analyze(*edit(scenario, policy, [
            ("set", ("restartable", 0, "hpa"), last)]), layout)
        check("restart: a copy that ends at G0's window passes", not problems(
            ended) and ended["restartable"][0]["hpa"] == last)
    except Refused as error:
        check(f"restart: a copy that ends at G0's window passes: {error}",
              False)
    for case, change, reason in RESTART_REFUSALS:
        try:
            analyze(*edit(scenario, policy, [change]), layout)
            check(f"restart: refuses {case}: accepted", False)
        except Refused as error:
            check(f"restart: refuses {case}: {error}", reason in str(error))
        except Exception as error:
            check(f"restart: refuses {case}: ended by {error!r}", False)
    # A1 (R7.6): v6's classes, and a v6 policy with both; v1's elsewhere.
    for case, (data, text), reason in (
            ("a v6 policy without class notification", edit(
                scenario, policy, [
                    ("swap", "class notification { signal }\n", ""),
                    ("swap", "allow host_t prot_t     : notification "
                     "{ signal };\n", ""),
                    ("swap", "allow prot_t host_t     : notification "
                     "{ signal };\n", ""), ("set", ("bindings",), [])]),
             "a v6 policy without class domain or class notification"),
            ("a v6 class domain without restart", edit(scenario, policy, [
                ("swap", "pause restart }", "pause }")]),
             "class domain { enter switch_to terminate pause } is not a v6 "
             "class"),
            ("a v6 class notification of two permissions", edit(
                scenario, policy, [("swap", "notification { signal }\n",
                                    "notification { signal send }\n")]),
             "is not a v6 class"),
            ("anchor's class domain with restart", edit(*anchor, [(
                "swap", "terminate pause }", "terminate pause restart }")]),
             "is not a v1 class"),
            ("anchor with class notification", edit(*anchor, [(
                "swap", "terminate pause }\n",
                "terminate pause }\nclass notification { signal }\n")]),
             "class notification { signal } is not a v1 class")):
        report = analyze(data, text, layout)
        check(f"restart: {case} fails A1 alone", failed(report) == ["A1"]
              and reason in report["checks"][0]["detail"])
    check("restart: its negatives, each with its analyses", sorted(
        path.stem for path in (RESTART / "negatives").glob("*.json")) ==
        sorted(RESTART_NEGATIVES))
    for name, wanted in sorted(RESTART_NEGATIVES.items()):
        data, text, _, expect = negative_applied(RESTART, name, scenario,
                                                 policy, None)
        report = analyze(data, text, layout)
        check(f"restart negative {name}: fails as declared, "
              f"{','.join(wanted)}", expect["fail"] == wanted and problems(
                  report) and not judge(report, expect))
    check("restart: its test scenarios, each with its grants and bindings",
          sorted(path.stem for path in (RESTART / "test-scenarios").glob(
              "*.json")) == sorted(RESTART_TESTS))
    for name, acts in sorted(RESTART_TESTS.items()):
        data, text = test_applied(RESTART, name, scenario, policy)
        report = analyze(data, text, layout)
        check(f"restart test scenario {name}: passes, with its grants and "
              "bindings, a configuration of its own", not problems(
                  report) and [item["result"] for item in report[
                      "checks"]] == ["pass"] * 8 and acting(
                  report) == acts and (report["scenario"], data[
                      "variants"], data["expect"]["mgmt"]) == (
                  f"restart-{name}", [], []) and report["identity"][
                  "configuration_identity"] != base["identity"][
                  "configuration_identity"] and report["identity"][
                  "core_identity"] == base["identity"]["core_identity"])
    plain = {"spdx": "GPL-3.0-only", "copyright": "-", "purpose": "-",
             "schema": TEST_SCHEMA, "name": "case", "change": {"edits": []}}
    check("restart: a test scenario of no edits is restart, renamed",
          test_scenario(plain, "case", scenario, policy) == (dict(
              scenario, name="restart-case", variants=[]), policy))
    more = "changes more of a v6 scenario than"
    for case, data, inputs, reason in (
            ("another schema", dict(plain, schema=NEGATIVE_SCHEMA), None,
             "not a be-mvp-test-scenario-v1 declaration"),
            ("another name", dict(plain, name="other"), None,
             "not a be-mvp-test-scenario-v1 declaration"),
            ("an expect field", dict(plain, expect={}), None,
             "not a be-mvp-test-scenario-v1 declaration"),
            ("edits that are not a list", dict(plain, change={
                "edits": {}}), None,
             "not a be-mvp-test-scenario-v1 declaration"),
            ("a page moved", dict(plain, change={"edits": [[
                "set", ["pages", 1, "hpa"], "0x118003000"]]}), None, more),
            ("a type added", dict(plain, change={"edits": [[
                "swap", "type monitor_mem_t;",
                "type monitor_mem_t; type spare_t;"]]}), None, more),
            ("a class's permissions reordered", dict(plain, change={
                "edits": [["swap", "channel      { send receive }",
                           "channel      { receive send }"]]}), None,
             more),
            ("a policy that does not parse", dict(plain, change={
                "edits": [["rule", "allow"]]}), None, more),
            ("a VS domain made restartable", dict(plain, change={
                "edits": [["add", ["restartable"], {
                    "domain": 0, "hpa": "0x108800000",
                    "bytes": "0x400000"}]]}), None, more),
            ("a VS domain's arguments", dict(plain, change={"edits": [[
                "set", ["domains", 0, "bootargs"], "-"]]}), None, more),
            ("an edit of no page", dict(plain, change={"edits": [[
                "set", ["pages", 9, "hpa"], "0x0"]]}), None,
             "an edit does not apply: IndexError"),
            ("an edit of no field", dict(plain, change={"edits": [[
                "set", ["notices", "bits"], 1]]}), None,
             "an edit does not apply: KeyError"),
            ("an edit that is not one", dict(plain, change={"edits": [[
                "move", ["grants"], []]]}), None,
             "an edit does not apply: Refused"),
            ("a v3 scenario", plain, anchor, more)):
        try:
            test_scenario(data, "case", *(inputs or (scenario, policy)))
            check(f"restart: a test scenario refuses {case}: accepted",
                  False)
        except Refused as error:
            check(f"restart: a test scenario refuses {case}: {error}",
                  reason in str(error))
        except Exception as error:
            check(f"restart: a test scenario refuses {case}: ended by "
                  f"{error!r}", False)
    try:
        test_applied(RESTART, "../negatives/switch-to", scenario, policy)
        check("restart: a test scenario's name is a name: accepted", False)
    except Refused as error:
        check(f"restart: a test scenario's name is a name: {error}",
              "is not a short lower-case name" in str(error))


def self_test(layout_path):
    layout, checks, failures = read_layout(layout_path), [], []

    def check(name, condition):
        checks.append(name)
        failures.extend([name] * (not condition))

    # The parser: each statement form, comments, and each ill-formedness.
    text = (MVP_DIR / "scenarios" / "te-poc" / "policy.te").read_text(
        encoding="ascii")
    check("the statement forms and comments", [len(parse(source).rules)
                                               for source in (
        text, "# one\n\n" + HEAD + "allow a b : memory { read }; # two\n",
        HEAD + "allow a\n b :\n memory { read\n map } ; allow b a : memory"
        "{write};")] == [6, 1, 2] and parse(text).rules[1].text ==
        "allow writer_t shared_wr_t : memory { read write map };")
    for source, reason in PARSER:
        try:
            check(f"refuses {reason}: accepted", parse(HEAD + source) and 0)
        except IllFormed as error:
            check(f"refuses {reason}: {error}", reason in str(error))
    # Instances 2 (te-poc) and 3 (anchor): verbatim, every check passing
    # with the instance's grants and declared flows, each defect failing
    # its own analyses, and each build-time negative failing as declared.
    for name, source, heading, granted, flowing, details, cases in INSTANCES:
        scenario, policy = load(MVP_DIR / "scenarios" / name)
        base, text = analyze(scenario, policy, layout), policy.decode("ascii")
        block = re.search(rf"^{heading}.*?^```text\n(.*?)^```",
                          source.read_text(encoding="utf-8"), re.S | re.M)
        check(f"{name}: policy.te is verbatim", block is not None and "".join(
            line + "\n" for line in text.splitlines()
            if not line.startswith("#")).lstrip("\n") == block.group(1))
        check(f"{name}: the grants, each with its own rule, and the flows", [
            " ".join([g["subject"], g["object"], g["class"]] +
                     g["permissions"] + list((g["derived"] or {}).values()))
            for g in base["grants"]] == list(granted) and [
            g["source"] for g in base["grants"]] == [
            rule["text"] for rule in base["policy"]["rules"]] and [
            " ".join(f[key] for key in ("from_subject", "to_subject",
                                        "via_object", "declared"))
            for f in base["flows"]] == [flow + " yes" for flow in flowing])
        check(f"{name}: every check passes, A5 to A7 as the plan states",
              not problems(base) and [item["result"] for item in base[
                  "checks"]] == ["pass"] * 8 and tuple(
                  item["detail"] for item in base["checks"][4:7]) == details)
        # Each analysis fails on its own defects; gen-scenario.py's
        # self-test has the structural refusals, and the Makefile's
        # policy-negatives the build-time negatives.
        for case, wanted, edits in cases:
            got = failing(scenario, policy, layout, edits)
            check(f"{name}: {case}: fails {','.join(got)}, not "
                  f"{','.join(wanted)}", got == wanted)
        # M7-4: the console input grants, the scenario's (none) and its
        # shell variant's, as configuration facts: flipping one changes
        # the section, never an identity or a grant.
        flipped = copy.deepcopy(scenario)
        flipped["domains"][0]["console_input"] = True
        other = analyze(flipped, policy, layout)
        shell = [variant for variant in scenario["variants"]
                 if "console_input" in variant]
        check(f"{name}: the configuration section, outside the identities "
              f"and the grants", [entry["console_input"] for entry in base[
                  "configuration"]["console_input"]] == [False, False] and [
                  (entry["image"], [fact["console_input"] for fact in entry[
                      "console_input"]]) for entry in base["configuration"][
                          "variants"]] == [(variant["name"], variant[
                              "console_input"]) for variant in shell] and
              len(shell) == 1 and other["configuration"]["console_input"][
                  0]["console_input"] is True and other["identity"] == base[
                      "identity"] and other["grants"] == base["grants"] and
              base["schema"] == REPORT_SCHEMA)
        check(f"{name}: the report's shape", sorted(base) == sorted(
            ("schema", "scenario", "identity", "configuration", "policy",
             "labeling", "subjects", "objects", "grants", "flows",
             "checks")) and [
            item["analysis"] for item in base["checks"]] == ANALYSES and
            base["subjects"][1]["domain_index"] == 1 and
            render(base) == render(analyze(scenario, policy, layout)))
    check("a policy that is not ASCII", analyze(
        scenario, policy + "# caf\u00e9\n".encode(), layout)["checks"][0][
        "result"] == "fail")
    # The identity of fixed bytes; the report measures nothing (M9).
    check("the identity of fixed bytes", identities(
        {"channels": [], "domains": [], "objects": [], "labeling": {}}, b"")[
        "configuration_identity"] == "a6ccff5c028c9ad1fd5bd4b901266bca217e"
        "6e7eca46835079d0ee47f3ed8277")
    check("a report without a measurement", not {
        "measurement", "measurement_hex"} & set(base))
    # The log profile's arithmetic against its own values (2.6, 2.8,
    # 2.10): the console grants' four digests, and the te-poc example's
    # domain registers from its labels' digests.
    check("the console grants' four values", [console_grants_digest(
        grants) for grants in ((False, False), (True, False), (False, True),
                               (True, True))] == [
        "96a296d224f285c67bee93c30f8a309157f0daa35dc5b87e410b78630a09cfc7",
        "47dc540c94ceb704a23875c11273e16bb0b8a87aed84de911f2133568115f254",
        "b413f47d13ee2fe6c845b2ee141af81de858df4ec549a58b7970bb96645bc8d2",
        "9dcf97a184f32623d11a73124ceb99a5709b083721e878a16d78f596718ba7b2"])

    def label(text):
        return digest(f"beryllium-log-profile-v1 example: {text}".encode())

    check("the example's launch registers", [log_register([label(
        "kernel-image"), label(f"device-tree d{domain}")])
        for domain in (0, 1)] == [
        "b89e71c193a2e04957a903a7c6bbf39b7f277a6b25ee822a0138c2f73191b792",
        "7f68367be55d51972af9e85145ad30396b36d4832fd2bf73fe46a665564c8dc5"]
        and log_register([]) == "00" * 32 and log_extend(
            "00" * 32, label("kernel-image")) == digest(bytes(32) + bytes.
                                                       fromhex(label(
                                                           "kernel-image"))))
    # Instance 4 (R5.6, R5.7) in the MVP's form: verbatim, with its grants,
    # its flow, all thirteen checks passing with their details, and the
    # report's units; each variant failing R5.7's analyses (variant 4 A3
    # as well), each other defect its own; and each malformed record or
    # description refused.
    scenario, policy = load(INSTANCE_4)
    platform = load_platform((INSTANCE_4 / "platform.json").read_bytes())
    base = analyze(scenario, policy, layout, platform)
    present = [item["analysis"] for item in base["checks"]]
    block = re.search(r"^\*\*Instance 4: one unit.*?^```text\n(.*?)^```",
                      SECURITY_MODEL.read_text(encoding="utf-8"),
                      re.S | re.M)
    check("instance-4: policy.te is verbatim", block is not None and "".join(
        line + "\n" for line in policy.decode("ascii").splitlines()
        if not line.startswith("#")).lstrip("\n") == block.group(1))
    granted, flowing, details = INSTANCE_4_EXPECT
    check("instance-4: the grants, each with its rule, and the flow", [
        " ".join([g["subject"], g["object"], g["class"]] + g["permissions"]
                 + list((g["derived"] or {}).values()))
        for g in base["grants"]] == list(granted) and sorted({
            g["source"] for g in base["grants"]}) == sorted(
            rule["text"] for rule in base["policy"]["rules"]) and [
        " ".join(f[key] for key in ("from_subject", "to_subject",
                                    "via_object", "declared"))
        for f in base["flows"]] == list(flowing))
    check("instance-4: all thirteen checks pass, with their details",
          not problems(base) and present == ANALYSES_V4 and all(
              item["result"] == "pass" for item in base["checks"]) and tuple(
              base["checks"][at]["detail"] for at in (0, 4, 5, 6, 8, 9, 10,
                                                      11, 12)) == details)
    unit = base["units"][0]
    check("instance-4: the report's identities and units", base[
        "schema"] == REPORT_SCHEMA_V3 and base["identity"][
        "platform_identity"] == digest(platform) == scenario[
        "platform_description"]["sha256"] and (
        unit["type"], unit["owner"], unit["subject"], unit["registers"][0][
            "flags"], unit["masters"][0]["reach"][0]["objects"], unit[
            "routes"][0]["hart"]) == ("dev_t", "G1", True, "0xd7",
                                      ["pool_page"], 2) and [
        item["name"] for item in base["subjects"]] == ["G0", "G1"] and
        "dev" not in [item["name"] for item in base["objects"]] and
        render(base) == render(analyze(scenario, policy, layout, platform)))
    values = json.dumps(VARIANTS_4 + UNIT_CASES)
    for row, case, wanted, edits in VARIANTS_4 + tuple(
            ("", *row) for row in UNIT_CASES):
        got = failing(scenario, policy, layout, edits, platform=platform)
        check(f"instance-4 {row or 'defect'}: {case}: fails "
              f"{','.join(got)}, not {','.join(wanted)}", got == wanted)
    check("instance-4: the edits change none of the cases' values",
          json.dumps(VARIANTS_4 + UNIT_CASES) == values)
    # R5.6: the device's reach may include the declared page, which the
    # service writes; every check passes, and the flow stays svc_t ->
    # client_t, listed once.
    other = analyze(*edit(scenario, policy, [
        ("rule", "allow dev_t rx_t : memory { write };"),
        need("dev_t", "rx_t", "memory", "write"),
        ("add", ("units", 0, "masters", 0, "reach"), {
            "gpa": "0x84000000", "hpa": "0x118000000", "bytes": "0x1000",
            "rights": ["write"]})]), layout, platform)
    check("instance-4: the declared page in the reach (R5.6)", not problems(
        other) and [" ".join(f[key] for key in (
            "from_subject", "to_subject", "via_object", "declared"))
        for f in other["flows"]] == list(flowing))
    check("instance-4: the manifest identity binds the units, the other "
          "masters, and the description", all(identities(edit(
              scenario, policy, [change])[0], policy)["manifest_identity"]
              != base["identity"]["manifest_identity"] for change in (
              ("set", ("units", 0, "limit_names_owner"), True),
              ("add", ("other_masters",), {}),
              ("set", ("platform_description", "name"), "other"))))
    anchor = load(MVP_DIR / "scenarios" / "anchor")
    for case, edits, reason in REFUSALS_4 + (
            ("a v4 scenario without its description", None,
             "with its platform description"),
            ("a v3 scenario with a description", ("anchor", [], True),
             "with its platform description"),
            ("a private page in v3", ("anchor", [("set", (
                "pages", 2, "kind"), "private")], False),
             "is not a channel or secret page"),
            ("a description that repeats a key", b'{"a": 1, "a": 1}',
             "repeats a key"),
            ("a description that repeats a key inside", b'{"a": [{"b": 1, '
             b'"c": 2, "b": 3}]}', "repeats a key")):
        try:
            if edits is None:
                analyze(scenario, policy, layout)
            elif isinstance(edits, bytes):
                load_platform(edits)
            elif edits[0] == "anchor":
                failing(*anchor, layout, edits[1], platform=platform
                        if edits[2] else None)
            else:
                failing(scenario, policy, layout, edits, platform=platform)
            check(f"instance-4: refuses {case}: accepted", False)
        except Refused as error:
            check(f"instance-4: refuses {case}: {error}", reason in str(
                error))
    # io-service (planning/mvp-m15-design.md, 4.3 to 4.17): every check
    # passes against the description that it names; each seeded defect
    # fails exactly as it declares, the table's analyses; one that edits
    # the description edits a copy, which the scenario then names.
    scenario, policy = load(IO_SERVICE)
    platform = load_platform((MVP_DIR / "platform" /
                              "io-service.description.json").read_bytes())
    base, given = analyze(scenario, policy, layout, platform), digest(
        platform)
    check("io-service: all thirteen checks pass, against its description",
          not problems(base) and [item["analysis"] for item in base[
              "checks"]] == ANALYSES_V4 and all(
              item["result"] == "pass" for item in base["checks"]) and base[
              "identity"]["platform_identity"] == given == scenario[
              "platform_description"]["sha256"])
    check("io-service: its seeded defects, each with its analyses", sorted(
        path.stem for path in (IO_SERVICE / "negatives").glob("*.json")) ==
        sorted(IO_SERVICE_NEGATIVES))
    for name, wanted in sorted(IO_SERVICE_NEGATIVES.items()):
        data, text, edited, expect = negative_applied(
            IO_SERVICE, name, scenario, policy, platform)
        report = analyze(data, text, layout, edited)
        check(f"io-service negative {name}: fails as declared, "
              f"{','.join(wanted)}", expect["fail"] == wanted and problems(
                  report) and not judge(report, expect))
    check("io-service: the defects edit copies of the description",
          digest(platform) == given)
    try:
        negative(IO_SERVICE, "firmware-holds-function", scenario, policy)
        check("io-service: refuses an edit of no description: accepted",
              False)
    except Refused as error:
        check(f"io-service: refuses an edit of no description: {error}",
              "and no description" in str(error))
    # remap (planning/mvp-m16-design.md, 4.3 and 4.10): its union passes A1
    # to A8 with te-poc's grants, flow, policy, and core profile; its report
    # holds the union, each state's rights, and each change; the
    # configuration identity binds the states, the changes, and the
    # extents, and the core identity (the union's) none of them; a
    # malformed state or change, or a scenario without one of its schema's
    # keys, is refused, not reported; and each negative fails as it
    # declares.
    scenario, policy = load(REMAP)
    base = analyze(scenario, policy, layout)
    poc = analyze(*load(MVP_DIR / "scenarios" / "te-poc"), layout)
    check("remap: all eight checks pass, with te-poc's grants and flow",
          not problems(base) and [item["result"] for item in base[
              "checks"]] == ["pass"] * 8 and (base["grants"], base[
                  "flows"]) == (poc["grants"], poc["flows"]) and [
              base["identity"][key] for key in ("policy_identity",
                                                "core_identity")] == [
              poc["identity"][key] for key in ("policy_identity",
                                               "core_identity")])
    check("remap: the report's union, states, and changes", base[
        "schema"] == REPORT_SCHEMA_V4 and base["union"] == [
        {"object": "shared_page", "rights": {"G0": ["read", "write"],
                                             "G1": ["read"]}}] and [
        (state["index"], state["name"], [page["rights"] for page in state[
            "pages"]]) for state in base["states"]] == [
        (0, "A", [{"G0": ["read", "write"], "G1": []}]),
        (1, "B", [{"G0": [], "G1": ["read"]}]),
        (2, "C", [{"G0": ["read"], "G1": ["read"]}])] and [
        (change["index"], change["from"], change["to"], change["tick"])
        for change in base["changes"]] == [(0, "A", "B", 256),
                                           (1, "B", "C", 384),
                                           (2, "C", "A", 512)] and
        render(base) == render(analyze(scenario, policy, layout)))
    for what, change in (
            ("a state's rights", ("set", ("states", 2, "rights", 0, 0), [])),
            ("a state's root", ("set", ("states", 2, "roots", 1), 2)),
            ("a change's tick", ("set", ("changes", 1, "tick"), 385)),
            ("an extent", ("set", ("extents", 1, "hpa"), "0x1020f0000"))):
        other = analyze(*edit(scenario, policy, [change]), layout)["identity"]
        check(f"remap: the configuration identity binds {what}, and the core "
              "identity does not", other["configuration_identity"] != base[
                  "identity"]["configuration_identity"] and other[
                  "core_identity"] == base["identity"]["core_identity"])
    named, ticks = "states are not named rights", "changes are not ticks"
    for case, change, reason in (
            ("a unit", ("set", ("units",), []), "unknown fields ['units']"),
            ("no states", ("drop", ("states",)), "missing fields ['states']"),
            ("no changes", ("drop", ("changes",)),
             "missing fields ['changes']"),
            ("no extents", ("drop", ("extents",)),
             "missing fields ['extents']"),
            ("states that are a number", ("set", ("states",), 3), named),
            ("no state", ("set", ("states",), []), named),
            ("a state that is not an object", ("set", ("states", 0), "A"),
             named),
            ("a state with no name", ("set", ("states", 0, "name"), 0), named),
            ("rights that are a number", ("set", ("states", 0, "rights"), 1),
             named),
            ("rights for two pages", ("add", ("states", 0, "rights"), [
                [], []]), named),
            ("a page's rights that are a number", ("set", (
                "states", 0, "rights", 0), 1), named),
            ("one VS domain's rights", ("set", ("states", 0, "rights", 0),
                                        [["read"]]), named),
            ("rights that are not a list", ("set", (
                "states", 0, "rights", 0, 1), None), named),
            ("rights out of order", ("set", ("states", 0, "rights", 0, 0), [
                "write", "read"]), named),
            ("changes that are a number", ("set", ("changes",), 3), ticks),
            ("no change", ("set", ("changes",), []), ticks),
            ("a change that is not an object", ("set", ("changes", 0), "A"),
             ticks),
            ("a change from no state", ("set", ("changes", 0, "from"), "D"),
             ticks),
            ("a change to no state", ("set", ("changes", 0, "to"), "D"),
             ticks),
            ("a tick in text", ("set", ("changes", 0, "tick"), "256"), ticks),
            ("a tick that is true", ("set", ("changes", 0, "tick"), True),
             ticks)):
        try:
            analyze(*edit(scenario, policy, [change]), layout)
            check(f"remap: refuses {case}: accepted", False)
        except Refused as error:
            check(f"remap: refuses {case}: {error}", reason in str(error))
        except Exception as error:
            check(f"remap: refuses {case}: ended by {error!r}", False)
    check("remap: its negatives, each with its analysis", sorted(
        path.stem for path in (REMAP / "negatives").glob("*.json")) ==
        sorted(REMAP_NEGATIVES))
    for name, wanted in sorted(REMAP_NEGATIVES.items()):
        data, text, _, expect = negative_applied(REMAP, name, scenario,
                                                 policy, None)
        report = analyze(data, text, layout)
        check(f"remap negative {name}: fails as declared, {','.join(wanted)}",
              expect["fail"] == wanted and problems(report) and not judge(
                  report, expect))
    restart_self_test(layout, check)
    check("negative() keeps tools/gen-scenario.py's three values", len(
        negative(MVP_DIR / "scenarios" / "te-poc", "undeclared-flow",
                 *load(MVP_DIR / "scenarios" / "te-poc"))) == 3)
    for failure in failures:
        print(f"BE_MVP_POLICY_SELF_TEST: FAIL {failure}")
    print(f"BE_MVP_POLICY_SELF_TEST: {'FAIL' if failures else 'PASS'} "
          f"cases={len(checks)}")
    return 1 if failures else 0


def main(argv):
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    for option in ("--scenario", "--layout", "--report", "--negative",
                   "--platform", "--test", "--self-test", "--mutation-test"):
        parser.add_argument(option, **{"action": "store_true"} if option in (
            "--self-test", "--mutation-test") else {})
    args = parser.parse_args(argv[1:])
    layout, expect = args.layout or MVP_DIR / "src" / "mvp-layout.h", None
    try:
        if args.self_test or args.mutation_test:
            return (self_test if args.self_test else mutation_test)(layout)
        require(args.scenario and args.layout and args.report,
                "--scenario, --layout, and --report are required")
        require(args.negative is None or args.test is None,
                "--test takes no --negative")
        scenario, policy = load(args.scenario)
        platform = None if args.platform is None else load_platform(
            pathlib.Path(args.platform).read_bytes())
        if args.negative is not None:
            scenario, policy, platform, expect = negative_applied(
                args.scenario, args.negative, scenario, policy, platform)
        if args.test is not None:
            scenario, policy = test_applied(args.scenario, args.test,
                                            scenario, policy)
        report = analyze(scenario, policy, read_layout(layout), platform)
        pathlib.Path(args.report).write_bytes(render(report))
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        print(f"BE_MVP_POLICY: FAIL {error}")
        return 1
    found = problems(report)
    out = [f"BE_MVP_POLICY: FAIL {problem}" for problem in found]
    if expect is not None:
        found = judge(report, expect) or ([] if found else ["it passes"])
        out += [f"BE_MVP_POLICY_NEGATIVE: FAIL {args.negative}: {problem}"
                for problem in found] or [
            f"BE_MVP_POLICY_NEGATIVE: PASS name={args.negative} fails="
            f"{','.join(expect['fail'])} source_none="
            f"{len(expect['source_none'])} undeclared="
            f"{len(expect['undeclared'])}"]
    elif not found:
        out.append(f"BE_MVP_POLICY: PASS scenario={report['scenario']} "
                   f"grants={len(report['grants'])} flows="
                   f"{len(report['flows'])} checks={len(report['checks'])} "
                   f"config={report['identity']['configuration_identity']}")
    print("\n".join(out))
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
