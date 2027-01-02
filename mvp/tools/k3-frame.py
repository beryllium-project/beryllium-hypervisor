#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jmorris@namei.org>
"""M11-B's frame: the source policy of mvp/k3/ and of the board's new
tools, the board gate's first step and record, and the comparison of a
candidate's gate with the round of board runs.

  k3-frame.py check [--root DIR]
  k3-frame.py published --pins FILE --dir DIR --out FILE
  k3-frame.py record --gate DIR --pins FILE STEP...
  k3-frame.py same --gate DIR --round DIR [--round DIR...] --pins FILE
                   --cards DIR --check FILE --lock FILE --out FILE
  k3-frame.py --self-test --scratch DIR

Purpose: planning/mvp-m11-board-addendum.md (B-1, B-10) puts M11-B's
tests in two tiers: tier 1 inside check, which reads no file of the board
vendor's, and tier 2, the board gate (mvp/k3/frame.mk), which reads the
vendor's published release files from the directory K3_PUBLISHED names.

check (tier 1, k3-frame-check) requires of the tree at --root: mvp/tools.mk's
one include directive, as tools/make-control.py --fragments reads it for
mvp/mvp and the Make controls; each fragment it names present, and no
other .mk under mvp/k3/; each fragment opening with the header and
tools.mk's guard naming itself, with no ?= and no include directive,
assigning only K3B_ and k3b_ names and using no export, unexport,
override, undefine, or vpath, and making rules only for k3- names and
paths under K3B_ variables, joining .PHONY, tools-check, and qemu-test
by k3- prerequisites alone; under
mvp/k3/, no symbolic link, executable, or script, and outside fixtures/
only .mk and .txt files with the header and .json files that parse; the
three pins files present (published-pins.txt, sitting-pins.txt, and
firmware-pins.txt), their lines of their forms (sitting-pins.txt's
`firmware` and `card` lines), each name of a kind once (a card's name
once for each size), and
published-pins.txt pinning at least one file; observed.json named by no
fragment but session.mk, and sitting-pins.txt by none but card.mk; the
images under test (common.mk's K3B_IMAGES), distinct, each with its whole
row, a variable of each of ROWS, assigned once, in common.mk alone, and not
empty, a session file for a `-shell` image and for no other, a form of
first or second, and a staged name of the card environment's form
(tools/k3-env.sh) and its own, and no row for an image not under test; the
header in each new mvp/tools/k3-* and mvp/tests/test-k3-*; and, in all of
these but the fixtures, none of the words that the claim's phrasing rules
keep out.

published (the gate's first step) reports each pinned file under --dir as
missing, not a regular file, of another size, or of another SHA-256, or
as passing, into --out, a new file. record (k3-board-gate) requires each
named step's record, ending in its PASS line, and no other; then writes
images.sha256, gate.txt, and MANIFEST.sha256 beside them.

same (k3-gate-same) shows, at a release's candidate, that each image
that its board gate made passed on the board with the same bytes, in a
sitting of the round of board runs, whose sittings' records under
mvp/results/ are the --round directories, so that the round serves the
candidate. Each record must verify against its MANIFEST.sha256, and the
gate's record against its own; each output that the gate's images.sha256
lists must be as it lists it now. In every record: the gate's gate.txt
equal to the record's mvp/gate/gate.txt but for its one source_commit=
line; the tool lock (--lock) the record's mvp/tool-lock.conf, byte for
byte; the sitting pins (--pins) of the SHA-256 that its mvp/bundle.txt
names; and the gate's outputs that belong to no image that it made
equal to the record's, in mvp/gate/images.sha256, line for line. A
record's bundle.txt gives the result of each image of its plan, each
image once, in a line `image=NAME result=PASS|FAIL|NOT-RUN
boots=PASSED/PLANNED spares=USED`. For each image that the gate made
(--gate's images/IMAGE/): at least one record in which it passed; in
each of those, its outputs (k3/gate/images/IMAGE/) equal to the
record's, line for line; every boot of its plan passed (PASSED equal to
PLANNED, at least one), and as many of its boots there of verdict=PASS
(boot-*/run.txt's) as PLANNED, each of its board.json's board image
(image_sha256) and of that board.json (board_json_sha256); its boots of
another verdict, each listed as not counted, as many as USED; its
firmware (fw_dynamic.bin) of its `firmware IMAGE` pin's SHA-256 and
size; its card image, made again for each size of card that a `card
IMAGE` pin names (--cards' SIZE/IMAGE/card.img), of that pin's, and at
least one such pin; and its board image the one that the candidate's
check listed (--check, the development bundle's images.sha256), and its
file, measured under the build, of that SHA-256. A boot of an image in a
record where the image did not pass is listed as not counted, and
compared with nothing; a boot of an image that the gate did not make is
a difference. Each difference
is a FAIL line that names what differs; the record, --out, a new file
that names no directory, ends with the verdict and the count of the
images that passed.

Trust: it opens the published files read-only, without blocking on one
that is not a regular file, and writes only its outputs and its scratch.
Scope: M11-B's frame, and the board's gate at a candidate. Exit 0 pass, 1
fail or refused, 2 usage.
"""

import argparse
import contextlib
import hashlib
import importlib.util
import io
import itertools
import json
import os
import pathlib
import re
import shutil
import stat
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
TAG = "BE_MVP_K3_FRAME"
FIRST = "k3-gate-published"
HEADER = ("SPDX-License-Identifier: GPL-3.0-only",
          "Copyright (C) 2026 James Morris <jmorris@namei.org>")
GUARD = ("ifneq ($(origin MVP_MAKE_CONTROL),file)",
         "$(error mvp/k3/{} is read through mvp/Makefile: make -C mvp "
         "TARGET)", "endif")
# MVP 1.0's board tools, which keep the header of their time.
EARLIER = {f"tools/k3-{name}" for name in (
    "campaign.sh", "console.sh", "env.sh", "input-characterize.sh",
    "make-partition.sh", "preflight.sh", "run.sh", "stage.sh",
    "uboot.py")} | {"tests/test-k3-make-partition.sh"}
OPTIONAL = re.compile(r" *(?:(?:override|export) +)*[A-Za-z_][\w.-]* *\?=")
# The words, written in parts so that this file holds none of them whole.
WORDS = re.compile(r"(?<![A-Za-z0-9_])(?:(?i:veri(?:fied)|isola(?:ted)|"
                   r"sandbo(?:xed)|certi(?:fied))|T(?:EE)|S(?:D))"
                   r"(?![A-Za-z0-9_])")
PIN = re.compile(r"(published|firmware|card) ([\w.-]+(?:/[\w.-]+)*) "
                 r"sha256=([0-9a-f]{64}) bytes=([1-9][0-9]*)")
PINS = {"published-pins.txt": "published",
        "sitting-pins.txt": ("firmware", "card"),
        "firmware-pins.txt": "firmware"}
NAMED_BY = {"observed.json": "session.mk", "sitting-pins.txt": "card.mk"}
STEP = re.compile(r"k3-gate-[a-z0-9]+(?:-[a-z0-9]+)*")
# A fragment's own targets, and the existing ones that it may join.
OWN = re.compile(r"k3-[a-z0-9]+(?:-[a-z0-9]+)*|\$\(K3B_[A-Z0-9_]+\)\S*")
JOINED = (".PHONY", "tools-check", "qemu-test")
# The names a fragment may assign, and the directives it may not use.
NAMED = re.compile(r"(?:K3B_|k3b_)\S*")
BARRED = ("export", "unexport", "override", "undefine", "vpath")
SKIPPED = re.compile(r" *(?:ifn?eq|ifn?def|else|endif|endef|export|"
                     r"unexport|override|vpath|-?include|sinclude)"
                     r"(?:[ \t(]|$)")
OPERATOR = re.compile(r":::?=|::?=|[?+!]?=|::?")
# An image's row (common.mk), K3B_<ROW>_<IMAGE> each, and a shell image's
# session file; the forms of an image's name and of its staged name.
ROWS = ("SCENARIO", "DESCRIPTOR", "FORM", "BOARD_IMAGE", "ELF", "EXPECT",
        "REFERENCE", "STAGED")
SESSION_FILE = "SESSION_FILE"
IMAGE = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
STAGED = re.compile(r"be-mvp-[a-z0-9]+(?:-[a-z0-9]+)*-gcc\.img")
ASSIGNED = re.compile(r"(K3B_[A-Za-z0-9_-]+) *::?= *(.*)")
# k3-gate-same: where a sitting's record keeps the gate's record, the tool
# lock, and its summary, whose line for each image of its plan gives the
# image's result and its boots (tools/evidence.py's, by k3-sitting.py's
# rule); its boots' records; a gate.txt's commit; and an image's output,
# under k3/gate/images/IMAGE/.
SAME = "k3-gate-same"
ROUND_GATE, ROUND_LOCK, ROUND_BUNDLE = "mvp/gate", "mvp/tool-lock.conf", \
    "mvp/bundle.txt"
RESULT = re.compile(rf"image=({IMAGE.pattern}) result=(PASS|FAIL|NOT-RUN) "
                    r"boots=([0-9]+)/([0-9]+) spares=([0-9]+)")
BOOT = re.compile(r"boot-[0-9.]+-a[0-9]+")
COMMIT_LINE = re.compile(r"source_commit=[0-9a-f]{40}")
OUTPUT = re.compile(r"k3/gate/images/([^/]+)/.+")


def load(name, file):
    spec = importlib.util.spec_from_file_location(name, HERE / file)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


CONTROL = load("make_control", "make-control.py")
EVIDENCE = load("evidence", "evidence.py")


class Refused(Exception):
    """An input the gate cannot be run on."""


def pins(path, kind, required=False):
    """{name: (SHA-256, bytes)} of PATH's `KIND NAME sha256=HEX bytes=N`
    lines, or {(KIND, name): ...} when KIND is a tuple of kinds, and then
    {("card", name, bytes): ...} for a card image, of which a name may
    have one line for each size; comments and blank lines aside, any other
    line is refused."""
    kinds, found = kind if isinstance(kind, tuple) else (kind,), {}
    for number, line in enumerate(path.read_text(
            encoding="utf-8").splitlines(), 1):
        if not line.strip() or line.startswith("#"):
            continue
        match = PIN.fullmatch(line)
        if not match or match.group(1) not in kinds or \
                {".", ".."} & set(match.group(2).split("/")):
            raise Refused(f"{path.name} line {number} is not " + " or ".join(
                f"`{each} NAME sha256=HEX bytes=N`" for each in kinds))
        key = match.group(1, 2) if isinstance(kind, tuple) else \
            match.group(2)
        if isinstance(kind, tuple) and key[0] == "card":
            key += (int(match.group(4)),)
        if key in found:
            shown = " ".join(key[:2]) + (f" of {key[2]} bytes" if len(
                key) > 2 else "") if isinstance(key, tuple) else key
            raise Refused(f"{path.name} names {shown} twice")
        found[key] = (match.group(3), int(match.group(4)))
    if required and not found:
        raise Refused(f"{path.name} pins no file")
    return found


def headed(text, exact=False):
    """Whether TEXT opens with the header: as its first two lines, each
    `# PART` (EXACT), or among its first five, in a comment's marks."""
    lines = text.splitlines()
    if exact:
        return lines[:2] == [f"# {part}" for part in HEADER]
    return all(part in [line.strip("#/* ") for line in lines[:5]]
               for part in HEADER)


def masked(line):
    """LINE with each variable reference, the references and parentheses
    nested in it included, written as `x`s: what is left is Make's own."""
    out, depth, at = list(line), 0, 0
    while at < len(line):
        if line[at] == "$":
            depth += line[at + 1:at + 2] in ("(", "{")
            out[at:at + 2], at = "xx"[:len(line) - at], at + 2
            continue
        if depth:
            depth += (line[at] in "({") - (line[at] in ")}")
            out[at] = "x"
        at += 1
    return "".join(out)


def joins(text):
    """The problems of TEXT's statements: a directive of BARRED; a name
    assigned (by an assignment, a define, or a target-specific variable)
    that NAMED does not match; a target that is not a `k3-` name or a
    path under a K3B_ variable, unless it is one of JOINED, and that one
    joined other than by `k3-` prerequisites alone, with no recipe.
    Bodies of `define` are not read."""
    lines, depth, problems = re.sub(r"\\\n", " ", text).split("\n"), 0, []
    for at, line in enumerate(lines):
        words = [] if line.startswith("\t") or depth else line.split()
        if words[:1] and words[0] in BARRED:
            problems.append(f"uses {words[0]}")
        head = re.sub(r"^ *(?:(?:override|export) +)*", "", line).split()
        if head[:1] == ["define"] or depth:
            name = (head + [""])[1]
            if not depth and not NAMED.fullmatch(name):
                problems.append(f"defines {name}, which is not a K3B_ or "
                                "k3b_ name")
            depth += (head[:1] == ["define"]) - (head[:1] == ["endef"])
            continue
        code = masked(line).split("#", 1)[0]
        found = OPERATOR.search(code)
        if line.startswith("\t") or SKIPPED.match(line) or not found:
            continue
        rule = found.group(0) in (":", "::")
        late = OPERATOR.search(code, found.end()) if rule else found
        if late and late.group(0) not in (":", "::"):
            name = (line[found.end():late.start()] if rule else
                    line[:found.start()]).strip()
            if not NAMED.fullmatch(name):
                problems.append(f"assigns {name}{' for a target' * rule}, "
                                "which is not a K3B_ or k3b_ name")
        if not rule:
            continue
        targets = line[:found.start()].split()
        problems += [f"joins {target}, which is not M11-B's"
                     for target in targets
                     if target not in JOINED and not OWN.fullmatch(target)]
        if not set(targets) & set(JOINED):
            continue
        later = next((each for each in lines[at + 1:] if each.strip() and
                      not each.lstrip(" ").startswith("#") and
                      not SKIPPED.match(each)), "")
        if len(targets) > 1 or found.group(0) != ":" or later[:1] == "\t" \
                or not all(OWN.fullmatch(word) for word in
                           line[found.end():len(code)].split()):
            problems.append(f"joins {targets[0]} other than by k3- "
                            "prerequisites alone")
    return problems


def fragment(path, text):
    """The problems of a fragment's own rules."""
    lines = text.splitlines()
    code = [line for line in lines if line.strip() and line[0] != "#"]
    problems = [] if code[:3] == [GUARD[0], GUARD[1].format(path.name),
                                  GUARD[2]] else [
        "does not open with tools.mk's guard naming it"]
    for line in lines:
        if not line.startswith("\t") and OPTIONAL.match(line):
            problems.append("assigns with ?=")
        if not line.startswith("\t") and CONTROL.DIRECTIVE.match(line):
            problems.append("holds an include directive")
    return problems + joins(text) + [
        f"names {name}, which only {owner} may"
        for name, owner in NAMED_BY.items()
        if name in text and path.name != owner]


def table(fragments):
    """The problems of the images under test, in FRAGMENTS ({name: text}
    of mvp/k3/'s fragments): common.mk's K3B_IMAGES and each image's row."""
    rows, where = {}, {}
    for name, text in fragments.items():
        for line in re.sub(r"\\\n", " ", text).split("\n"):
            found = ASSIGNED.fullmatch(
                re.split(r"(?<!\\)#", line, maxsplit=1)[0].rstrip())
            if found:
                rows.setdefault(found.group(1), []).append(
                    found.group(2).strip())
                where.setdefault(found.group(1), set()).add(name)
    if len(rows.get("K3B_IMAGES", [])) != 1 or \
            where["K3B_IMAGES"] != {"common.mk"}:
        return ["mvp/k3/common.mk does not assign K3B_IMAGES once"]
    listed, problems, staged = rows["K3B_IMAGES"][0].split(), [], {}
    if not listed or len(set(listed)) != len(listed) or \
            not all(IMAGE.fullmatch(image) for image in listed):
        problems.append("K3B_IMAGES is not distinct names of images")
    kinds = ROWS + (SESSION_FILE,)
    for name, values in sorted(rows.items()):
        kind = next((kind for kind in kinds
                     if name.startswith(f"K3B_{kind}_")), None)
        if kind is None:
            continue
        image = name[len(f"K3B_{kind}_"):]
        if image not in listed:
            problems.append(f"assigns {name}, a row of {image}, which is "
                            "not under test")
        elif where[name] != {"common.mk"}:
            problems.append(f"assigns {name} outside common.mk")
        elif len(values) > 1:
            problems.append(f"assigns {name} twice")
        elif not values[0]:
            continue
        elif kind == SESSION_FILE and not image.endswith("-shell"):
            problems.append(f"gives {image} a session file, but it is not "
                            "a shell image")
        elif kind == "FORM" and values[0] not in ("first", "second"):
            problems.append(f"gives {image} the form {values[0]}, not "
                            "first or second")
        elif kind == "STAGED" and not (STAGED.fullmatch(values[0]) and
                                       len(values[0]) <= 44):
            problems.append(f"gives {image} the staged name {values[0]}, "
                            "not of its form")
        elif kind == "STAGED":
            staged.setdefault(values[0], []).append(image)
    problems += [f"gives {' and '.join(images)} one staged name, {name}"
                 for name, images in staged.items() if len(images) > 1]
    for image in listed:
        wanted = ROWS + ((SESSION_FILE,) if image.endswith("-shell")
                         else ())
        lacking = [f"K3B_{kind}_{image}" for kind in wanted
                   if not any(rows.get(f"K3B_{kind}_{image}", []))]
        if lacking:
            problems.append(f"gives {image} no {', '.join(lacking)}")
    return [f"mvp/k3/common.mk {problem}" if problem[0].islower() else
            f"mvp/k3/common.mk: {problem}" for problem in problems]


def kept(path, top):
    """The problems of a file under mvp/k3/ but its fixtures; TOP, whether
    it lies in mvp/k3/ itself."""
    text = path.read_text(encoding="utf-8")
    problems = [f"holds {match.group(0)!r}, a word kept out"
                for match in WORDS.finditer(text)]
    if path.suffix not in (".mk", ".txt", ".json"):
        problems.append("is not a .mk, .txt, or .json file")
    elif path.suffix != ".json" and not headed(text, exact=True):
        problems.append("does not open with the header")
    elif path.suffix == ".json":
        try:
            json.loads(text)
        except ValueError:
            problems.append("does not parse as JSON")
    if top and path.suffix == ".mk":
        problems += fragment(path, text)
    if top and path.name in PINS:
        try:
            pins(path, PINS[path.name], path.name == "published-pins.txt")
        except Refused as error:
            problems.append(str(error))
    return problems


def check(root):
    """(findings, counts) of the frame's rules on the tree at ROOT."""
    mvp, findings, files = root / "mvp", [], 0
    k3 = mvp / "k3"
    try:
        named = CONTROL.fragments(mvp)
    except CONTROL.Refused as error:
        findings.append(str(error))
        named = None
    if named is not None:
        findings += [f"mvp/k3/{name} is named by mvp/tools.mk but missing"
                     for name in named if not (k3 / name).is_file()]
        findings += [f"{path.relative_to(root)} is not named by "
                     "mvp/tools.mk" for path in sorted(k3.rglob("*.mk"))
                     if path.relative_to(k3).parts[0] != "fixtures" and
                     path.relative_to(k3).as_posix() not in named]
    findings += [f"mvp/k3/{name} is missing" for name in PINS
                 if not (k3 / name).is_file()]
    for path in sorted(k3.rglob("*")):
        if path.is_symlink() or not (path.is_dir() or path.is_file()):
            findings.append(f"{path.relative_to(root)} is a symbolic link "
                            "or special file")
            continue
        if path.is_dir():
            continue
        files += 1
        problems = ["is executable"] if path.stat().st_mode & 0o111 else []
        if path.suffix in (".py", ".sh"):
            problems.append("is a script, which lives under mvp/tools/ or "
                            "mvp/tests/")
        elif path.relative_to(k3).parts[0] != "fixtures":
            problems += kept(path, path.parent == k3)
        findings += [f"{path.relative_to(root)} {problem}"
                     for problem in problems]
    if (k3 / "common.mk").is_file():
        findings += table({path.name: path.read_text(encoding="utf-8")
                           for path in sorted(k3.glob("*.mk"))})
    tools = [path for path in sorted((mvp / "tools").glob("k3-*")) +
             sorted((mvp / "tests").glob("test-k3-*"))
             if str(path.relative_to(mvp)) not in EARLIER]
    for path in tools:
        text = path.read_text(encoding="utf-8")
        if not headed(text):
            findings.append(f"{path.relative_to(root)} does not open with "
                            "the header")
        findings += [f"{path.relative_to(root)} holds {match.group(0)!r}, "
                     "a word kept out" for match in WORDS.finditer(text)]
    return findings, (f"fragments={len(named or [])} files={files} "
                      f"tools={len(tools)}")


def measure(path):
    """(bytes, SHA-256) of PATH, following a symbolic link, or why not."""
    try:
        descriptor = os.open(path, os.O_RDONLY | os.O_NONBLOCK)
    except FileNotFoundError:
        return "missing"
    except OSError as error:
        return f"unreadable ({error.strerror})"
    if not stat.S_ISREG(os.fstat(descriptor).st_mode):
        os.close(descriptor)
        return "not a regular file"
    with os.fdopen(descriptor, "rb") as file:
        digest, size = hashlib.sha256(), 0
        for block in iter(lambda: file.read(1 << 20), b""):
            digest.update(block)
            size += len(block)
    return size, digest.hexdigest()


def published(pins_path, directory, out):
    """The gate's first step, each pinned file reported; True if all pass."""
    known = pins(pins_path, "published", required=True)
    if not directory.is_absolute() or not directory.is_dir():
        raise Refused(f"{directory} is not an absolute path to a directory")
    lines = []
    for name, (digest, size) in known.items():
        found = measure(directory / name)
        if isinstance(found, str):
            lines.append(f"file {name}: FAIL {found}")
        elif found[0] != size:
            lines.append(f"file {name}: FAIL bytes={found[0]}, pinned {size}")
        elif found[1] != digest:
            lines.append(f"file {name}: FAIL sha256={found[1]}, pinned "
                         f"{digest}")
        else:
            lines.append(f"file {name}: PASS bytes={size} sha256={digest}")
    failed = sum(": FAIL " in line for line in lines)
    lines.append(f"BE_MVP_K3_GATE[{FIRST}]: {'FAIL' if failed else 'PASS'} "
                 f"files={len(known)}" + (f" failed={failed}" if failed
                                          else "") +
                 f" pins_sha256={EVIDENCE.file_sha(pins_path)}")
    text = "\n".join(lines) + "\n"
    try:
        with open(out, "x", encoding="ascii") as file:
            file.write(text)
    except FileExistsError as error:
        raise Refused(f"{out} exists; the gate removes its outputs "
                      "first") from error
    print(text, end="")
    return not failed


def record(gate, pins_path, steps):
    """The gate's record, written once every named step has passed."""
    if FIRST not in steps or len(set(steps)) != len(steps) or \
            not all(STEP.fullmatch(step) for step in steps):
        raise Refused(f"the steps are not distinct k3-gate-* steps among "
                      f"them {FIRST}: {' '.join(steps)}")
    directory = gate / "record"
    others = sorted(path.name for path in (directory / "steps").iterdir()
                    if path.name not in {f"{step}.txt" for step in steps})
    if others:
        raise Refused(f"steps/{others[0]} is the record of no named step")
    verdicts = []
    for step in steps:
        path = directory / "steps" / f"{step}.txt"
        text = path.read_text(encoding="utf-8") if path.is_file() else ""
        last = text.splitlines()[-1] if text.strip() else ""
        if not re.fullmatch(rf"BE_MVP_K3_GATE\[{step}\]: PASS(?: .*)?", last):
            raise Refused(f"step {step} did not pass: {last!r}")
        verdicts.append(f"step_{step}={last}")
    pinned = EVIDENCE.file_sha(pins_path)
    if not verdicts[steps.index(FIRST)].endswith(f" pins_sha256={pinned}"):
        raise Refused(f"step {FIRST} checked other pins than "
                      f"{pins_path.name}'s")
    images = sorted(path for path in (gate / "images").rglob("*")
                    if path.is_file())
    commit, tree = EVIDENCE.source_state()
    last = f"BE_MVP_K3_GATE: PASS steps={len(steps)} images={len(images)}"
    texts = {"images.sha256": "".join(
        f"{EVIDENCE.file_sha(path)}  {path.relative_to(gate.parent.parent)}"
        "\n" for path in images), "gate.txt": "\n".join([
            "schema=be-mvp-k3-gate-v1", f"source_commit={commit}",
            f"source_tree={tree}", f"published_pins_sha256={pinned}",
            "steps=" + ",".join(steps), *verdicts, f"images={len(images)}",
            last]) + "\n"}
    for name, text in texts.items():
        with open(directory / name, "x", encoding="ascii") as file:
            file.write(text)
    EVIDENCE.write_manifest(directory)
    print(last)


def listing(path):
    """{path: SHA-256} of an images.sha256 PATH, or why it cannot be read,
    naming no directory."""
    try:
        return EVIDENCE.read_manifest(path)
    except OSError as error:
        return f"{path.name} cannot be read: {error.strerror}"
    except (EVIDENCE.Refused, UnicodeDecodeError) as error:
        return f"{path.name} cannot be read: " + str(error).replace(
            str(path), path.name)


def checked(directory):
    """EVIDENCE.verify's findings on DIRECTORY, naming no directory, or
    None."""
    return "; ".join(finding.replace(f"{directory}/", "") for finding in
                     EVIDENCE.verify(directory)) or None


def text_of(path):
    """PATH's text, or None if it is not a file that reads as UTF-8."""
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return None


class Uncounted(str):
    """A boot that same lists, and compares with nothing."""


def lists_against(ours, theirs):
    """[a difference] of OURS, the gate's images.sha256 lines of one image
    or of none, {path: SHA-256} in their order, against THEIRS, the
    round's lines of the same: line for line."""
    differences = [f"{path}: " + (
        "only in the gate's" if path not in theirs else
        "only in the round's" if path not in ours else
        f"the gate's {ours[path]}, the round's {theirs[path]}")
        for path in sorted(set(ours) | set(theirs))
        if ours.get(path) != theirs.get(path)]
    if not differences and list(ours) != list(theirs):
        differences.append("the same lines, in another order")
    return differences


def owners(listed, images):
    """{IMAGE, or None: {path: SHA-256}} of an images.sha256's LISTED, each
    in its order: an output under k3/gate/images/IMAGE/ is IMAGE's, for
    each of the gate's IMAGES, and any other belongs to no image."""
    found = {}
    for path, digest in listed.items():
        match = OUTPUT.fullmatch(path)
        found.setdefault(match.group(1) if match and match.group(1) in
                         images else None, {})[path] = digest
    return found


def gates_against(ours, theirs):
    """[a difference] of the gate's gate.txt text OURS against the round's,
    THEIRS (None if it cannot be read), but for their source_commit=
    lines, one in each."""
    kept = []
    for whose, text in (("the gate's", ours), ("the round's", theirs)):
        lines = (text or "").splitlines()
        commits = [line for line in lines if line.startswith(
            "source_commit=")]
        if len(commits) != 1 or not COMMIT_LINE.fullmatch(commits[0]):
            return [f"{whose} has not one source_commit= line of its form"]
        kept.append([line for line in lines if line != commits[0]])
    return [f"line {number}, source_commit= aside: the gate's `{mine}`, "
            f"the round's `{other}`" for number, (mine, other) in enumerate(
                itertools.zip_longest(*kept, fillvalue="(none)"), 1)
            if mine != other]


def against_round(record, gate_text, lock, pins_sha):
    """[(what, a difference, or None for none)] of the gate's GATE_TEXT,
    the tool lock's SHA-256 LOCK, and the sitting pins' PINS_SHA against
    the round's sitting record RECORD, which every named round shares."""
    found = [("gate.txt", difference) for difference in gates_against(
        gate_text, text_of(record / ROUND_GATE / "gate.txt")) or [None]]
    theirs = measure(record / ROUND_LOCK)
    theirs = theirs[1] if isinstance(theirs, tuple) else theirs
    found.append(("tool lock", None if theirs == lock else "the round's "
                  f"{ROUND_LOCK} is {theirs}, the candidate's {lock}"))
    theirs = None
    if (record / ROUND_BUNDLE).is_file():
        with contextlib.suppress(OSError, UnicodeDecodeError):
            theirs = EVIDENCE.run_fields(record / ROUND_BUNDLE).get(
                "sitting_pins_sha256")
    found.append(("sitting pins", None if theirs == pins_sha else "the "
                  f"round's {ROUND_BUNDLE} names sitting_pins_sha256={theirs}"
                  f", the candidate's pins are {pins_sha}"))
    return [(f"round {record.name}: {what}", difference)
            for what, difference in found]


def results_of(record):
    """({image: PASS, FAIL, or NOT-RUN}, {image: (PASSED, PLANNED, USED)},
    [(what, a difference)]) of the round's sitting record RECORD: its
    bundle.txt's line for each image of its plan, image=NAME result=RESULT
    boots=PASSED/PLANNED spares=USED, each image once."""
    what, found, rows = f"round {record.name}: {ROUND_BUNDLE}", {}, []
    counts = {}
    text = text_of(record / ROUND_BUNDLE)
    for number, line in enumerate((text or "").splitlines(), 1):
        if not line.startswith("image="):
            continue
        match = RESULT.fullmatch(line)
        if not match:
            rows.append((what, f"line {number} is not image=NAME "
                         "result=PASS|FAIL|NOT-RUN boots=PASSED/PLANNED "
                         "spares=USED"))
        elif match.group(1) in found:
            rows.append((what, f"gives {match.group(1)}'s result twice"))
        else:
            found[match.group(1)] = match.group(2)
            counts[match.group(1)] = tuple(map(int, match.group(3, 4, 5)))
    if not found and not rows:
        rows.append((what, "cannot be read" if text is None else
                     "gives no image's result (image=NAME result=)"))
    return found, counts, rows


def boots_of(record):
    """([(boot, run.txt's fields)], [(what, a difference)]) of the round's
    sitting record RECORD: each boot's record, boot-S.B-aN/, with its
    run.txt; one that stopped before its capture has none, and is not
    counted."""
    boots, found = [], []
    for entry in sorted(record.iterdir()):
        if not entry.name.startswith("boot-"):
            continue
        what = f"round {record.name}: {entry.name}"
        if not BOOT.fullmatch(entry.name) or not entry.is_dir():
            found.append((what, "is not a boot's record of its form"))
        elif (entry / "run.txt").is_file():
            try:
                boots.append((entry.name, EVIDENCE.run_fields(
                    entry / "run.txt")))
            except (OSError, UnicodeDecodeError) as error:
                found.append((what, "run.txt cannot be read: " + (
                    error.strerror if isinstance(error, OSError) else
                    str(error))))
    return boots, found


def image_rows(gate, image, pins_found, cards, check):
    """([(what, a difference, or None)], BOARD) of the gate's IMAGE: its
    firmware, and its card image made again for each size of card that it
    has a pin for, against their pins PINS_FOUND; and its board image
    against the check's images.sha256 CHECK. BOARD is (the board image's
    SHA-256, board.json's), or None where board.json gives no board
    image."""
    directory = gate / "images" / image
    sizes = sorted(key[2] for key in pins_found if key[:2] == ("card",
                                                               image))
    found = [] if sizes else [(f"image {image}: card", f"no `card {image}` "
                               "pin")]
    for what, path, pinned in [
            ("firmware", directory / "fw_dynamic.bin",
             pins_found.get(("firmware", image)))] + [
            (f"card of {size} bytes", cards / str(size) / image / "card.img",
             pins_found[("card", image, size)]) for size in sizes]:
        made = measure(path)
        found.append((f"image {image}: {what}", None if isinstance(
            made, tuple) and pinned == (made[1], made[0]) else (
                f"{path.name} is {made}" if isinstance(made, str) else
                f"sha256={made[1]} bytes={made[0]}, " + (
                    f"pinned sha256={pinned[0]} bytes={pinned[1]}" if pinned
                    else f"and no `firmware {image}` pin"))))
    try:
        data = (directory / "board.json").read_bytes()
        entry = json.loads(data)["board_image"]
        file, digest = entry["file"], entry["sha256"]
    except (OSError, TypeError, ValueError, KeyError):
        found.append((f"image {image}: board image", "board.json gives no "
                      "board image"))
        return found, None
    found.append((f"image {image}: board image", None if check.get(
        file) == digest else f"the check's images.sha256 gives "
        f"{check.get(file)} for {file}, board.json {digest}"))
    made = measure(gate.parent.parent / file)
    made = made[1] if isinstance(made, tuple) else made
    found.append((f"image {image}: board image's file", None if
                  made == digest else f"{file} is {made}, board.json gives "
                  f"{digest}"))
    return found, (digest, hashlib.sha256(data).hexdigest())


def boots_against(image, record, ran, board, counts, others):
    """[(what, a difference, or None)] of IMAGE's boots in the round's
    record RECORD, where it passed, by its bundle line's COUNTS (PASSED,
    PLANNED, USED): every boot of its plan passed, at least one; RAN,
    [(boot, run.txt's fields)] of its boots of verdict=PASS, as many as
    PLANNED, each of the gate's BOARD, (the board image's SHA-256,
    board.json's), where board.json gives one; and OTHERS, the number of
    its boots of another verdict, USED."""
    what = f"image {image}: boots in round {record}"
    passed, planned, spares = counts
    found = [] if passed == planned > 0 else [
        f"bundle.txt gives boots={passed}/{planned}: not every boot of its "
        "plan passed"]
    if len(ran) != planned:
        found.append(f"{len(ran)} of its boots there passed, its plan's "
                     f"{planned}")
    if others != spares:
        found.append(f"{others} of its boots there of another verdict, "
                     f"bundle.txt's spares={spares}")
    if board is not None:
        found += [f"{boot}/run.txt gives {key}={fields.get(key)}, not "
                  f"{want}" for boot, fields in ran for key, want in zip((
                      "image_sha256", "board_json_sha256"), board)
                  if fields.get(key) != want]
    return [(what, difference) for difference in found or [None]]


def same(gate, rounds, pins_path, cards, check, lock, out):
    """k3-gate-same: the gate at GATE against the round's sitting records
    ROUNDS: each image that it made against the rounds in which the image
    passed, at least one, and the rest against every round; each
    difference a FAIL line, and each boot of an image in a round where it
    did not pass listed as not counted; the record OUT written; True if
    none differs."""
    if not rounds or not all(record.is_dir() for record in rounds):
        raise Refused("each --round is not a sitting's record")
    if len({record.name for record in rounds}) != len(rounds):
        raise Refused("a --round is named twice")
    gate_text = text_of(gate / "record" / "gate.txt")
    listed = listing(gate / "record" / "images.sha256")
    if gate_text is None or isinstance(listed, str):
        raise Refused(f"{gate} holds no gate's record: run k3-board-gate "
                      "first")
    pins_found = pins(pins_path, ("firmware", "card"))
    check_found = listing(check)
    if isinstance(check_found, str):
        raise Refused(f"the check's list: {check_found}")
    lock_sha, pins_sha = EVIDENCE.file_sha(lock), EVIDENCE.file_sha(
        pins_path)
    images = sorted(path.name for path in (gate / "images").iterdir()
                    if path.is_dir())
    ours = owners(listed, images)
    rows = [("gate's record", checked(gate / "record"))]
    for path, digest in sorted(listed.items()):
        found = measure(gate.parent.parent / path)
        now = found[1] if isinstance(found, tuple) else found
        rows.append((f"gate's output {path}", None if now == digest else
                     f"is {now}, images.sha256 lists {digest}"))
    results, counts, lists, ran, others = {}, {}, {}, {}, {}
    for record in rounds:
        name = record.name
        rows.append((f"round {name}: record", checked(record)))
        theirs = listing(record / ROUND_GATE / "images.sha256")
        if isinstance(theirs, str):
            rows.append((f"round {name}: images.sha256", theirs))
        else:
            lists[name] = owners(theirs, images)
            rows += [(f"round {name}: outputs of no image", difference)
                     for difference in lists_against(ours.get(
                         None, {}), lists[name].get(None, {})) or [None]]
        rows += against_round(record, gate_text, lock_sha, pins_sha)
        results[name], counts[name], more = results_of(record)
        rows += more
        found, more = boots_of(record)
        rows += more
        for boot, fields in found:
            image = fields.get("image")
            if image not in images:
                rows.append((f"round {name}: {boot}", f"is of {image}, "
                             "which the gate did not make"))
            elif results[name].get(image) != "PASS":
                rows.append((f"round {name}: {boot}", Uncounted(
                    f"{image} did not pass in {name}")))
            elif fields.get("verdict") != "PASS":
                verdict = (fields.get("verdict") or "none").split()[0]
                rows.append((f"round {name}: {boot}", Uncounted(
                    f"{image}'s boot of verdict {verdict}")))
                others[(image, name)] = others.get((image, name), 0) + 1
            else:
                ran.setdefault((image, name), []).append((boot, fields))
    passed = 0
    for image in images:
        won = [record.name for record in rounds
               if results[record.name].get(image) == "PASS"]
        passed += bool(won)
        rows.append((f"image {image}: a pass on the board" + (
            f" in {', '.join(won)}" if won else ""), None if won else
            "no round named passed it"))
        more, board = image_rows(gate, image, pins_found, cards, check_found)
        rows += more
        for name in won:
            if name in lists:
                rows += [(f"image {image}: outputs in round {name}",
                          difference) for difference in lists_against(
                              ours.get(image, {}), lists[name].get(
                                  image, {})) or [None]]
            rows += boots_against(image, name, ran.get((image, name), []),
                                  board, counts[name][image],
                                  others.get((image, name), 0))
    uncounted = sum(isinstance(difference, Uncounted)
                    for _, difference in rows)
    failed = sum(difference is not None for _, difference in rows) - \
        uncounted
    lines = [f"{what}: " + ("PASS" if difference is None else
                            f"not counted: {difference}" if isinstance(
                                difference, Uncounted) else
                            f"FAIL {difference}")
             for what, difference in rows] + [
        f"BE_MVP_K3_GATE[{SAME}]: {'FAIL' if failed else 'PASS'} "
        f"images={len(images)} passed={passed} rounds={len(rounds)} "
        f"boots={sum(map(len, ran.values()))} not_counted={uncounted}" +
        (f" failed={failed}" if failed else "")]
    text = "\n".join(lines) + "\n"
    try:
        with open(out, "x", encoding="utf-8") as file:
            file.write(text)
    except FileExistsError as error:
        raise Refused(f"{out} exists; k3-gate-same removes it first") from \
            error
    print(text, end="")
    return not failed


def self_test(scratch):
    """Each rule's seeded defect fails by that rule alone."""
    shutil.rmtree(scratch, ignore_errors=True)
    mvp, results, runs = HERE.parent, [], iter(range(1000))

    def case(name, condition):
        results.append(bool(condition))
        print(f"{'ok  ' if condition else 'FAIL'} {name}")

    def tree(name):
        top = scratch / "check" / name
        shutil.copytree(mvp / "k3", top / "mvp" / "k3", symlinks=True)
        for path in [mvp / "tools.mk"] + sorted(
                (mvp / "tools").glob("k3-*")) + sorted(
                    (mvp / "tests").glob("test-k3-*")):
            target = top / "mvp" / path.relative_to(mvp)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, target)
        return top

    def edit(path, old, new):
        text = path.read_text(encoding="utf-8")
        path.write_text(text.replace(old, new, 1), encoding="utf-8")
        return old in text

    def put(path, data, mode=0o644):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data.encode("utf-8") if isinstance(data, str)
                         else data)
        path.chmod(mode)
        return True

    head = "".join(f"# {part}\n" for part in HEADER)
    word, k3, mk = "S" + "D", "mvp/k3/", "mvp/tools.mk"
    # A made-up file's pin and a made-up image's. Each case that changes a
    # copied pins file writes it whole, so that each rests on its own lines
    # alone, whatever the tree's files pin, or whether they pin anything
    # (mvp/README.md, item 144).
    first, name = f"published x.bin sha256={'1' * 64} bytes=1", "x.bin"
    card = f"card x sha256={'0' * 64} bytes=1\n"
    mutations = [
        ("the tree as committed", None, None),
        ("a word in a fixture, and MVP 1.0's tools", lambda t: put(
            t / k3 / "fixtures/x/capture.txt", word), None),
        ("fragments found by a wildcard", lambda t: edit(
            t / mk, "include $(addprefix", "include $(wildcard"),
         "one include directive"),
        ("a second include directive", lambda t: edit(
            t / mk, "\ninclude ", "\n-include $(MVP_DIR)/k3/x.mk\ninclude "),
         "one include directive"),
        ("common.mk not named first", lambda t: edit(
            t / mk, "common.mk frame.mk", "frame.mk common.mk"),
         "one include directive"),
        ("a fragment named twice", lambda t: edit(
            t / mk, "frame.mk ", "frame.mk frame.mk "),
         "one include directive"),
        ("an unnamed fragment", lambda t: put(
            t / k3 / "extra.mk", head + "\n".join(GUARD).format("extra.mk")),
         "extra.mk is not named"),
        ("an unnamed .mk below mvp/k3/", lambda t: put(
            t / k3 / "breach/extra.mk", head), "breach/extra.mk is not"),
        ("a named fragment missing", lambda t: (
            t / k3 / "session.mk").unlink() is None, "session.mk is named"),
        ("a fragment without the header", lambda t: edit(
            t / k3 / "tree.mk", "# " + HEADER[0], "#"),
         "tree.mk does not open with the header"),
        ("a fragment without the guard", lambda t: edit(
            t / k3 / "tree.mk", "),file)", "),undefined)"), "guard"),
        ("a guard naming another fragment", lambda t: edit(
            t / k3 / "tree.mk", "k3/tree.mk is", "k3/card.mk is"), "guard"),
        ("a ?= in a fragment", lambda t: edit(
            t / k3 / "tree.mk", "\nendif\n", "\nendif\nK3B_X ?= 1\n"),
         "assigns with ?="),
        ("an include directive in a fragment", lambda t: edit(
            t / k3 / "tree.mk", "\nendif\n", "\nendif\ninclude x.mk\n"),
         "holds an include directive"),
        ("a fragment joining an existing target", lambda t: edit(
            t / k3 / "breach.mk", "\nendif\n",
            "\nendif\nimage: k3-frame-check\n"), "joins image, which is not"),
        ("tools-check joined with a recipe", lambda t: edit(
            t / k3 / "frame.mk", "tools-check: k3-frame-check\n",
            "tools-check: k3-frame-check\n\t@true\n"),
         "joins tools-check other than"),
        ("qemu-test joined with a variable", lambda t: edit(
            t / k3 / "tree.mk", "\nendif\n",
            "\nendif\nqemu-test: K3B_X := 1\n"), "joins qemu-test other"),
        ("an existing variable assigned", lambda t: edit(
            t / k3 / "tree.mk", "\nendif\n", "\nendif\nPYTHON := x\n"),
         "assigns PYTHON, which is not"),
        ("an existing variable defined", lambda t: edit(
            t / k3 / "tree.mk", "\nendif\n",
            "\nendif\ndefine PYTHON\nx\nendef\n"), "defines PYTHON, which"),
        ("an existing variable for one target", lambda t: edit(
            t / k3 / "tree.mk", "\nendif\n",
            "\nendif\nk3-recipe-check: PYTHON := x\n"),
         "assigns PYTHON for a target,"),
        ("an export directive", lambda t: edit(
            t / k3 / "tree.mk", "\nendif\n", "\nendif\nexport K3B_X := 1\n"),
         "uses export"),
        ("observed.json named by another fragment", lambda t: edit(
            t / k3 / "tree.mk", "\nendif\n", "\nendif\n# observed.json\n"),
         "names observed.json, which only session.mk may"),
        ("sitting-pins.txt named by another fragment", lambda t: edit(
            t / k3 / "session.mk", "\nendif\n",
            "\nendif\n# sitting-pins.txt\n"),
         "names sitting-pins.txt, which only card.mk may"),
        ("a script under mvp/k3/", lambda t: put(
            t / k3 / "fixtures/x/run.py", "print()\n"), "is a script"),
        ("an executable file", lambda t: put(
            t / k3 / "notes.txt", head, 0o755), "notes.txt is executable"),
        ("a symbolic link", lambda t: (t / k3 / "link.txt").symlink_to(
            "published-pins.txt") is None, "link.txt is a symbolic link"),
        ("another kind of file", lambda t: put(t / k3 / "notes.md", head),
         "notes.md is not a .mk"),
        ("a .txt file without the header", lambda t: put(
            t / k3 / "sitting-pins.txt", f"# {HEADER[0]}\n#\n"),
         "sitting-pins.txt does not open with the header"),
        ("a .json file that does not parse", lambda t: put(
            t / k3 / "platform.json", "{\n"), "does not parse as JSON"),
        ("the published pins missing", lambda t: (
            t / k3 / "published-pins.txt").unlink(missing_ok=True) is None,
         "published-pins.txt is missing"),
        ("the sitting pins missing", lambda t: (
            t / k3 / "sitting-pins.txt").unlink(missing_ok=True) is None,
         "sitting-pins.txt is missing"),
        ("the firmware pins missing", lambda t: (
            t / k3 / "firmware-pins.txt").unlink(missing_ok=True) is None,
         "firmware-pins.txt is missing"),
        ("a pin not of its form", lambda t: put(
            t / k3 / "published-pins.txt",
            head + first.replace("sha256=", "sha256=x") + "\n"),
         "is not `published NAME"),
        ("a pin naming a parent directory", lambda t: put(
            t / k3 / "published-pins.txt",
            head + first.replace(" ", " ../", 1) + "\n"),
         "is not `published NAME"),
        ("a file pinned twice", lambda t: put(
            t / k3 / "published-pins.txt", f"{head}{first}\n{first}\n"),
         f"names {name} twice"),
        ("no published file pinned", lambda t: put(
            t / k3 / "published-pins.txt", head), "pins no file"),
        ("a sitting pin of another kind", lambda t: put(
            t / k3 / "sitting-pins.txt", head + first + "\n"),
         "is not `firmware NAME"),
        ("a firmware pin and a card pin for one image", lambda t: put(
            t / k3 / "sitting-pins.txt",
            head + card.replace("card", "firmware", 1) + card), None),
        ("a second card pin for one image and size", lambda t: put(
            t / k3 / "sitting-pins.txt", head + card + card),
         "names card x of 1 bytes twice"),
        ("card pins for one image of two sizes", lambda t: put(
            t / k3 / "sitting-pins.txt", head + card + card.replace(
                "bytes=1", "bytes=2")), None),
        ("a card pin among the published ones", lambda t: put(
            t / k3 / "published-pins.txt",
            head + "card" + first[len("published"):] + "\n"),
         "is not `published NAME"),
        ("a pin of another kind among the firmware pins", lambda t: put(
            t / k3 / "firmware-pins.txt", head + card),
         "firmware-pins.txt line 3 is not `firmware NAME"),
        ("a new tool without the header", lambda t: put(
            t / "mvp/tools/k3-new.py", "print()\n"),
         "k3-new.py does not open with the header"),
        ("a word in a new tool", lambda t: put(
            t / "mvp/tests/test-k3-new.sh", head + f"# an {word} card\n"),
         "a word kept out"),
        ("a word under mvp/k3/", lambda t: edit(
            t / k3 / "tree.mk", "\nendif\n", f"\nendif\n# an {word} card\n"),
         "tree.mk holds"),
        ("an image under test without a row", lambda t: edit(
            t / k3 / "common.mk", "K3B_IMAGES := ", "K3B_IMAGES := x "),
         "gives x no K3B_SCENARIO_x, K3B_DESCRIPTOR_x, K3B_FORM_x"),
        ("an image's monitor left out", lambda t: edit(
            t / k3 / "common.mk", "\nK3B_ELF_anchor := ", "\nK3B_ELFX := "),
         "gives anchor no K3B_ELF_anchor"),
        ("an image's staged name empty", lambda t: edit(
            t / k3 / "common.mk", "K3B_STAGED_anchor := be-mvp-anchor-gcc",
            "K3B_STAGED_anchor := #"), "gives anchor no K3B_STAGED_anchor"),
        ("a shell image without its session file", lambda t: edit(
            t / k3 / "common.mk", "\nK3B_SESSION_FILE_anchor-shell := ",
            "\nK3B_SESSIONX := "), "gives anchor-shell no K3B_SESSION_"),
        ("a session file for a scenario image", lambda t: edit(
            t / k3 / "common.mk", "\n\n# The board gate's",
            "\nK3B_SESSION_FILE_anchor := x\n\n# The board gate's"),
         "gives anchor a session file, but"),
        ("a row for an image not under test", lambda t: edit(
            t / k3 / "common.mk", "\n\n# The board gate's",
            "\nK3B_ELF_x := x\n\n# The board gate's"),
         "assigns K3B_ELF_x, a row of x, which is not"),
        ("a row assigned twice", lambda t: edit(
            t / k3 / "common.mk", "\n\n# The board gate's",
            "\nK3B_FORM_anchor := second\n\n# The board gate's"),
         "assigns K3B_FORM_anchor twice"),
        ("a row assigned in another fragment", lambda t: edit(
            t / k3 / "tree.mk", "\nendif\n", "\nendif\nK3B_ELF_remap := x\n"),
         "assigns K3B_ELF_remap outside common.mk"),
        ("a form of no sitting", lambda t: edit(
            t / k3 / "common.mk", "K3B_FORM_anchor := second",
            "K3B_FORM_anchor := third"), "gives anchor the form third"),
        ("a staged name not of its form", lambda t: edit(
            t / k3 / "common.mk", "be-mvp-anchor-gcc.img",
            "be-mvp-anchor-clang.img"), "gives anchor the staged name"),
        ("two images with one staged name", lambda t: edit(
            t / k3 / "common.mk", "be-mvp-remap-gcc.img",
            "be-mvp-restart-gcc.img"), "gives remap and restart one staged"),
        ("an image named twice", lambda t: edit(
            t / k3 / "common.mk", "K3B_IMAGES := ",
            "K3B_IMAGES := anchor "), "K3B_IMAGES is not distinct"),
    ]
    for label, mutate, expected in mutations:
        top = tree(re.sub(r"\W+", "-", label))
        changed = mutate(top) if mutate else True
        findings = check(top)[0]
        case(f"check: {label}", changed and (
            findings == [] if expected is None else
            len(findings) == 1 and expected in findings[0]))

    release, files = scratch / "release", {"a.bin": b"first\n",
                                           "sub/b.bin": b"second file\n"}
    for name, data in files.items():
        put(release / name, data)
    shutil.copytree(release, scratch / "other")
    good = scratch / "pins.txt"
    put(good, head + "".join(
        f"published {name} sha256={hashlib.sha256(data).hexdigest()} "
        f"bytes={len(data)}\n" for name, data in files.items()))

    def step(directory=release, pins_path=good, out=None):
        out = out or scratch / f"step-{next(runs)}.txt"
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                passed = published(pins_path, directory, out)
        except Refused as error:
            return f"refused {error}"
        return "PASS" if passed else out.read_text(encoding="ascii")

    case("published: the pinned files pass", step() == "PASS")
    (release / "a.bin").unlink()
    (release / "a.bin").symlink_to(scratch / "other" / "a.bin")
    case("published: a symbolic link to a pinned file passes",
         step() == "PASS")
    (release / "a.bin").unlink()
    report = step()
    case("published: a missing file fails, and every file is reported",
         "file a.bin: FAIL missing\nfile sub/b.bin: PASS " in report and
         " files=2 failed=1 " in report)
    for label, change, expected in (
            ("a file of another size", lambda path: put(path, "first!\n"),
             "FAIL bytes=7, pinned 6"),
            ("a file with another SHA-256", lambda path: put(path, "FIRST\n"),
             "FAIL sha256="),
            ("a directory in a file's place", lambda path: path.mkdir(),
             "FAIL not a regular file"),
            ("a FIFO in a file's place, never read", os.mkfifo,
             "FAIL not a regular file")):
        change(release / "a.bin")
        case(f"published: {label}: fails", f"file a.bin: {expected}" in
             step())
        if (release / "a.bin").is_dir():
            (release / "a.bin").rmdir()
        else:
            (release / "a.bin").unlink()
    put(release / "a.bin", files["a.bin"])
    for label, directory, text, out, expected in (
            ("a directory that does not exist", scratch / "absent", None,
             None, "not an absolute path to a directory"),
            ("a relative directory", pathlib.Path("release"), None, None,
             "not an absolute path"),
            ("pins not of their form", release, head + first + "x", None,
             "is not `published NAME"),
            ("pins of no file", release, head, None, "pins no file"),
            ("an existing record", release, None, good, "exists")):
        pins_path = good
        if text is not None:
            pins_path = scratch / f"pins-{next(runs)}.txt"
            put(pins_path, text)
        case(f"published: {label}: refused",
             expected in step(directory, pins_path, out))

    def gate(steps, extra=None, pins_path=good):
        top = scratch / "record" / str(next(runs)) / "k3" / "gate"
        put(top / "images" / "two-guests-off" / "board.json", "{}\n")
        steps_directory = top / "record" / "steps"
        steps_directory.mkdir(parents=True)
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                published(good, release, steps_directory / f"{FIRST}.txt")
                for name, text in (extra or {}).items():
                    put(steps_directory / name, text)
                record(top, pins_path, steps)
        except Refused as error:
            return top, str(error)
        return top, ""

    passing = {"k3-gate-x.txt": "BE_MVP_K3_GATE[k3-gate-x]: PASS\n"}
    top, error = gate([FIRST, "k3-gate-x"], passing)
    text = "" if error else (top / "record" / "gate.txt").read_text(
        encoding="ascii")
    case("record: each step's verdict, every image, and a manifest that "
         "verifies", "\nstep_k3-gate-x=BE_MVP_K3_GATE[k3-gate-x]: PASS\n" in
         text and text.endswith("\nBE_MVP_K3_GATE: PASS steps=2 images=1\n")
         and (top / "record" / "images.sha256").read_text(
             encoding="ascii").endswith(
                 "  k3/gate/images/two-guests-off/board.json\n") and
         EVIDENCE.verify(top / "record") == [])
    other = scratch / "other-pins.txt"
    put(other, good.read_text(encoding="utf-8") + "# changed\n")
    for label, steps, extra, pins_path, expected in (
            ("a named step without its record", [FIRST, "k3-gate-x"], None,
             good, "step k3-gate-x did not pass"),
            ("a step that failed", [FIRST, "k3-gate-x"],
             {"k3-gate-x.txt": "BE_MVP_K3_GATE[k3-gate-x]: FAIL\n"}, good,
             "step k3-gate-x did not pass"),
            ("a step's record that no step names", [FIRST], passing, good,
             "steps/k3-gate-x.txt is the record of no named step"),
            ("a gate without its first step", ["k3-gate-x"], passing, good,
             "among them k3-gate-published"),
            ("a first step of other pins", [FIRST], None, other,
             "checked other pins")):
        case(f"record: {label}: refused",
             expected in gate(steps, extra, pins_path)[1])

    wrapper = scratch / "wrapper" / "mvp"
    (wrapper / "tools").mkdir(parents=True)
    shutil.copy2(mvp / "mvp", wrapper / "mvp")
    shutil.copy2(mvp / "tools" / "make-control.py", wrapper / "tools")
    put(wrapper / "Makefile", "MVP_DIR := $(abspath $(dir $(lastword "
        "$(MAKEFILE_LIST))))\ninclude $(MVP_DIR)/tools.mk\n")
    put(wrapper / "tools.mk",
        "include $(addprefix $(MVP_DIR)/k3/,common.mk frame.mk)\n")
    put(wrapper / "k3" / "common.mk", "\n")
    target = "k3-board-gate:\n\t@echo BE_MVP_K3_FRAME: reached\n"

    def wrap():
        result = subprocess.run(
            ["/usr/bin/bash", str(wrapper / "mvp"), "k3-board-gate",
             "K3_PUBLISHED=/nonexistent"], capture_output=True, text=True,
            env={"PATH": "/usr/bin", "HOME": str(scratch)}, check=False)
        return result.returncode, result.stdout + result.stderr

    put(wrapper / "k3" / "frame.mk", target)
    case("mvp/mvp: a target in a named fragment is run",
         wrap() == (0, "BE_MVP_K3_FRAME: reached\n"))
    put(wrapper / "k3" / "frame.mk", "\n")
    put(wrapper / "k3" / "other.mk", target)
    status, output = wrap()
    case("mvp/mvp: a target in an unnamed fragment is not run", status == 3
         and "not-implemented-until-M11-B1 k3-board-gate" in output)
    edit(wrapper / "tools.mk", "$(addprefix", "$(wildcard")
    status, output = wrap()
    case("mvp/mvp: an include other than the frame's is refused",
         status == 2 and "BE_MVP_MAKE_CONTROL: FAIL" in output)

    same_tests(scratch / "same", case, put)
    shutil.rmtree(scratch, ignore_errors=True)
    failed = results.count(False)
    print(f"{TAG}_SELF_TEST: {'FAIL' if failed else 'PASS'} "
          f"cases={len(results)}")
    return 1 if failed else 0


def same_tests(scratch, case, put):
    """same on a made-up candidate's gate of two images, with its cards
    made again, its check's list, the tool lock, and the sitting pins, and
    two sittings' records of the round, each image passing in one: every
    comparison holds where the gate.txt files differ in their
    source_commit= lines alone; an image that failed in one round with
    other bytes and passed in another with the candidate's passes, its
    boots in the first listed and not counted; and each difference below
    fails by its own line. same refuses a gate without its record, a
    --round that is no directory or is named twice, a check's list that
    cannot be read, and a record that exists."""
    def sha(data):
        return hashlib.sha256(data).hexdigest()

    def listed(gate):
        return "".join(f"{sha(path.read_bytes())}  "
                       f"{path.relative_to(gate.parent.parent)}\n"
                       for path in sorted((gate / "images").rglob("*"))
                       if path.is_file())

    gate_text = "".join(f"{line}\n" for line in (
        "schema=be-mvp-k3-gate-v1", "source_commit={}", "source_tree=clean",
        f"published_pins_sha256={'2' * 64}", "steps=k3-gate-published",
        "step_k3-gate-published=BE_MVP_K3_GATE[k3-gate-published]: PASS "
        "files=1", "images=6", "BE_MVP_K3_GATE: PASS steps=1 images=6"))
    made = {"anchor": b"a", "k3-breach-g1": b"b"}
    boards = {image: json.dumps({"image": image, "board_image": {
        "file": f"gcc/{image}/be-mvp-boot.img", "sha256": sha(byte * 64)}})
        + "\n" for image, byte in made.items()}

    def pinned(sizes):
        return "# made up\n" + "".join(
            f"firmware {image} sha256={sha(byte * 100)} bytes=100\n" +
            "".join(f"card {image} sha256={sha(byte * size)} bytes={size}\n"
                    for size in sizes) for image, byte in made.items())
    names = ("20270105-com260-a", "20270105-com260-b")
    # Each round's plan, with each image's result: anchor passed in the
    # first, k3-breach-g1 in the second, whose one boot of anchor stopped
    # before its capture.
    plans = {names[0]: {"anchor": ("PASS", "boot-1.1-a1")},
             names[1]: {"k3-breach-g1": ("PASS", "boot-2.1-a1"),
                        "anchor": ("NOT-RUN", "boot-3.1-a1")}}

    def world(label, sizes=(4096,)):
        """A candidate and a round whose every comparison holds, with a
        card image of each of SIZES for each image."""
        top = scratch / label
        build = top / "build"
        gate = build / "k3" / "gate"
        for image, byte in made.items():
            directory = gate / "images" / image
            put(build / f"gcc/{image}/be-mvp-boot.img", byte * 64)
            put(directory / "fw_dynamic.bin", byte * 100)
            put(directory / f"{image}.dtb", byte * 10)
            put(directory / "board.json", boards[image])
            for size in sizes:
                put(build / "k3/card" / str(size) / image / "card.img",
                    byte * size)
        put(build / "evidence/check/images.sha256", "".join(
            f"{sha(byte)}  gcc/{image}/be-mvp-boot.img\n" for image, byte in (
                ("x", b"x"), *((image, byte * 64) for image, byte in
                               made.items()))))
        put(gate / "record/steps/k3-gate-published.txt",
            "BE_MVP_K3_GATE[k3-gate-published]: PASS files=1\n")
        put(gate / "record/images.sha256", listed(gate))
        put(gate / "record/gate.txt", gate_text.format("1" * 40))
        EVIDENCE.write_manifest(gate / "record")
        pins_text = pinned(sizes)
        put(top / "pins.txt", pins_text)
        put(top / "tool-lock.conf", "lock\n")
        for name, commit in zip(names, "34"):
            record = top / "results" / name
            put(record / "mvp/gate/gate.txt", gate_text.format(commit * 40))
            put(record / "mvp/gate/images.sha256", listed(gate))
            put(record / "mvp/gate/board-json.sha256", "made up\n")
            put(record / "mvp/tool-lock.conf", "lock\n")
            put(record / "mvp/bundle.txt", "schema=be-mvp-evidence-v1\n"
                f"sitting_pins_sha256={sha(pins_text.encode())}\n" + "".join(
                    f"image={image} result={result} boots="
                    f"{int(result == 'PASS')}/1 spares=0\n"
                    for image, (result, _) in plans[name].items()))
            for image, (result, boot) in plans[name].items():
                put(record / boot / "reset.txt", "made up\n")
                if result == "PASS":
                    put(record / boot / "run.txt", f"run={boot}\nimage="
                        f"{image}\nimage_sha256={sha(made[image] * 64)}\n"
                        "board_json_sha256="
                        f"{sha(boards[image].encode())}\nverdict=PASS\n")
            EVIDENCE.write_manifest(record)
        return top

    def compare(top, rounds=None):
        """(verdict, the record) of same on TOP's world, or (None, why it
        was refused); a verdict is None too if the record is not what was
        printed."""
        build = top / "build"
        printed = io.StringIO()
        try:
            with contextlib.redirect_stdout(printed):
                passed = same(build / "k3/gate", rounds or sorted(
                    (top / "results").iterdir()), top / "pins.txt",
                    build / "k3/card", build / "evidence/check/images.sha256",
                    top / "tool-lock.conf", top / "same.txt")
        except (Refused, OSError) as error:
            return None, f"refused {error}"
        text = (top / "same.txt").read_text(encoding="utf-8")
        return passed if text == printed.getvalue() else None, text

    def change(path, old, new, seal=None):
        """PATH's text with OLD made NEW, and SEAL's manifest made again."""
        text = path.read_text(encoding="utf-8")
        path.write_text(text.replace(old, new), encoding="utf-8")
        if seal:
            EVIDENCE.write_manifest(seal)
        return old in text

    def relisted(top):
        """TOP's gate record made again from its outputs, as the gate
        would make it."""
        gate = top / "build/k3/gate"
        put(gate / "record/images.sha256", listed(gate))
        EVIDENCE.write_manifest(gate / "record")
        return True

    one, two = (f"results/{name}" for name in names)
    dtb = "build/k3/gate/images/anchor/anchor.dtb"
    old_dtb, new_dtb = sha(b"a" * 10), sha(b"a" * 9 + b"!")
    card = "build/k3/card/4096/anchor/card.img"
    board = f"board.json {sha(b'a' * 64)}"
    anchor_boot = f"image_sha256={sha(b'a' * 64)}"

    def result(top, where, image, verdict):
        """IMAGE's result in the round WHERE made VERDICT, its one planned
        boot passed with PASS, else not."""
        path = top / where / "mvp/bundle.txt"
        text = path.read_text(encoding="utf-8")
        path.write_text(re.sub(
            rf"(?m)^image={image} result=\S+ boots=[0-9]+/",
            f"image={image} result={verdict} boots="
            f"{int(verdict == 'PASS')}/", text), encoding="utf-8")
        EVIDENCE.write_manifest(top / where)
        return f"\nimage={image} result=" in text

    def other_bytes(top):
        """The first round's anchor of other bytes than the candidate's:
        one of its outputs, and its boot's board image."""
        return change(top / one / "mvp/gate/images.sha256",
                      f"{old_dtb}  k3/gate/images/anchor/",
                      f"{new_dtb}  k3/gate/images/anchor/") and change(
            top / one / "boot-1.1-a1/run.txt", anchor_boot,
            f"image_sha256={'0' * 64}", top / one)

    def passed_later(top):
        """anchor passed in the second round, with the candidate's
        bytes."""
        put(top / two / "boot-3.1-a1/run.txt", "run=boot-3.1-a1\nimage="
            f"anchor\n{anchor_boot}\nboard_json_sha256="
            f"{sha(boards['anchor'].encode())}\nverdict=PASS\n")
        return result(top, two, "anchor", "PASS")

    passed, text = compare(world("same-pass"))
    case("same: each image passed in a round with the gate's bytes, and "
         "every comparison holds, the gate.txt files differing in their "
         "source_commit= lines alone", passed is True and text.endswith(
             f"BE_MVP_K3_GATE[{SAME}]: PASS images=2 passed=2 rounds=2 "
             "boots=2 not_counted=0\n") and "FAIL" not in text and
         f"round {names[1]}: gate.txt: PASS\n" in text and
         f"image anchor: a pass on the board in {names[0]}: PASS\n" in text
         and f"image anchor: outputs in round {names[0]}: PASS\n" in text
         and f"image anchor: boots in round {names[0]}: PASS\n" in text and
         "image anchor: card of 4096 bytes: PASS\n" in text)
    passed, text = compare(world("same-pass-sizes", (4096, 8192)))
    case("same: an image's card images of two sizes, each made again and "
         "of its pin", passed is True and "FAIL" not in text and all(
             f"image {image}: card of {size} bytes: PASS\n" in text
             for image in made for size in (4096, 8192)))
    top = world("passed-with-a-spare")
    put(top / one / "boot-1.2-a1/run.txt", "run=boot-1.2-a1\nimage=anchor\n"
        f"{anchor_boot}\nverdict=FAIL class=margin x\n")
    changed = change(top / one / "mvp/bundle.txt", "anchor result=PASS "
                     "boots=1/1 spares=0", "anchor result=PASS boots=1/1 "
                     "spares=1", top / one)
    passed, text = compare(top)
    case("same: a spare boot in place of one of another verdict: passes, "
         "that boot listed, not counted", changed and passed is True and
         f"round {names[0]}: boot-1.2-a1: not counted: anchor's boot of "
         "verdict FAIL\n" in text and f"image anchor: boots in round "
         f"{names[0]}: PASS\n" in text and "image anchor: board image's "
         "file: PASS\n" in text and text.endswith(
             " PASS images=2 passed=2 rounds=2 boots=2 not_counted=1\n"))
    top = world("passed-in-no-round")
    changed = result(top, one, "anchor", "FAIL")
    passed, text = compare(top)
    case("same: an image that passed in no round named: fails, naming it, "
         "and its boots there listed, not counted", changed and
         passed is False and "image anchor: a pass on the board: FAIL no "
         "round named passed it\n" in text and f"round {names[0]}: "
         f"boot-1.1-a1: not counted: anchor did not pass in {names[0]}\n" in
         text and text.endswith(" images=2 passed=1 rounds=2 boots=1 "
                                "not_counted=1 failed=1\n"))
    top = world("passed-later")
    changed = other_bytes(top) and result(top, one, "anchor", "FAIL") and \
        passed_later(top)
    passed, text = compare(top)
    case("same: an image that failed in one round with other bytes and "
         "passed in another with the candidate's: passes, its boots in the "
         "first not counted", changed and passed is True and
         f"image anchor: a pass on the board in {names[1]}: PASS\n" in text
         and f"image anchor: outputs in round {names[1]}: PASS\n" in text and
         f"round {names[0]}: boot-1.1-a1: not counted: anchor did not pass "
         f"in {names[0]}\n" in text and text.endswith(
             " PASS images=2 passed=2 rounds=2 boots=2 not_counted=1\n"))
    top = world("passed-apart")
    changed = other_bytes(top) and passed_later(top)
    passed, text = compare(top)
    case("same: an image that passed in two rounds with different bytes: "
         "fails, naming the outputs and the boot of the round with others",
         changed and passed is False and f"image anchor: a pass on the "
         f"board in {names[0]}, {names[1]}: PASS\n" in text and
         f"image anchor: outputs in round {names[0]}: FAIL k3/gate/images/"
         f"anchor/anchor.dtb: the gate's {old_dtb}, the round's {new_dtb}\n"
         in text and f"image anchor: boots in round {names[0]}: FAIL "
         f"boot-1.1-a1/run.txt gives image_sha256={'0' * 64}, not "
         f"{sha(b'a' * 64)}\n" in text and
         f"image anchor: outputs in round {names[1]}: PASS\n" in text and
         text.endswith(" images=2 passed=2 rounds=2 boots=3 not_counted=0 "
                       "failed=2\n"))
    for label, mutate, expected in (
            ("one changed output of the gate", lambda t: put(
                t / dtb, b"a" * 9 + b"!") and relisted(t),
             f"image anchor: outputs in round {names[0]}: FAIL k3/gate/"
             f"images/anchor/anchor.dtb: the gate's {new_dtb}, the round's "
             f"{old_dtb}"),
            ("an output changed after the gate listed it", lambda t: put(
                t / dtb, b"a" * 9 + b"!"),
             "gate's output k3/gate/images/anchor/anchor.dtb: FAIL is "
             f"{new_dtb}, images.sha256 lists {old_dtb}"),
            ("an output of no image only in the round's list", lambda t:
             change(t / one / "mvp/gate/images.sha256", "/anchor.dtb\n",
                    f"/anchor.dtb\n{'0' * 64}  k3/gate/images/x.bin\n",
                    t / one),
             f"round {names[0]}: outputs of no image: FAIL k3/gate/images/"
             "x.bin: only in the round's"),
            ("an output of no image only in the gate's list", lambda t: put(
                t / "build/k3/gate/images/x.bin", b"x") and relisted(t),
             f"round {names[1]}: outputs of no image: FAIL k3/gate/images/"
             "x.bin: only in the gate's"),
            ("an output of an image that the gate did not make", lambda t:
             change(t / one / "mvp/gate/images.sha256", "/anchor.dtb\n",
                    f"/anchor.dtb\n{'0' * 64}  k3/gate/images/te-poc/x.bin\n",
                    t / one),
             f"round {names[0]}: outputs of no image: FAIL k3/gate/images/"
             "te-poc/x.bin: only in the round's"),
            ("an image's output only in the gate's list", lambda t: put(
                t / "build/k3/gate/images/anchor/x.bin", b"x") and
             relisted(t),
             f"image anchor: outputs in round {names[0]}: FAIL k3/gate/"
             "images/anchor/x.bin: only in the gate's"),
            ("the round's list in another order", lambda t: put(
                t / one / "mvp/gate/images.sha256", "".join(reversed((
                    t / one / "mvp/gate/images.sha256").read_text(
                        encoding="utf-8").splitlines(True)))) and
             EVIDENCE.write_manifest(t / one),
             f"image anchor: outputs in round {names[0]}: FAIL the same "
             "lines, in another order"),
            ("a round's record without the gate's list", lambda t: (
                t / one / "mvp/gate/images.sha256").unlink() or
             EVIDENCE.write_manifest(t / one),
             f"round {names[0]}: images.sha256: FAIL images.sha256 cannot "
             "be read: No such file or directory\n"),
            ("a gate.txt that differs beyond source_commit=", lambda t:
             change(t / two / "mvp/gate/gate.txt", "2" * 64, "5" * 64,
                    t / two),
             f"round {names[1]}: gate.txt: FAIL line 3, source_commit= "
             f"aside: the gate's `published_pins_sha256={'2' * 64}`, the "
             f"round's `published_pins_sha256={'5' * 64}`"),
            ("a round's gate.txt without its source_commit=", lambda t:
             change(t / two / "mvp/gate/gate.txt",
                    f"source_commit={'4' * 40}\n", "", t / two),
             f"round {names[1]}: gate.txt: FAIL the round's has not one "
             "source_commit= line of its form"),
            ("a round's gate.txt whose source_commit= is no commit",
             lambda t: change(t / two / "mvp/gate/gate.txt",
                              f"source_commit={'4' * 40}",
                              f"source_commit={'4' * 39}", t / two),
             f"round {names[1]}: gate.txt: FAIL the round's has not one "
             "source_commit= line of its form"),
            ("another tool lock", lambda t: change(
                t / one / "mvp/tool-lock.conf", "lock", "other", t / one),
             f"round {names[0]}: tool lock: FAIL the round's "
             f"mvp/tool-lock.conf is {sha(b'other' + bytes([10]))}"),
            ("other sitting pins", lambda t: change(
                t / two / "mvp/bundle.txt", "sitting_pins_sha256=",
                f"sitting_pins_sha256={'0' * 64}#", t / two),
             f"round {names[1]}: sitting pins: FAIL the round's "
             "mvp/bundle.txt names sitting_pins_sha256="),
            ("a round's record that does not verify", lambda t: change(
                t / one / "mvp/gate/board-json.sha256", "made", "changed"),
             f"round {names[0]}: record: FAIL mvp/gate/board-json.sha256 "
             "has changed"),
            ("a round's record without its manifest", lambda t: (
                t / one / "MANIFEST.sha256").unlink() is None,
             f"round {names[0]}: record: FAIL MANIFEST.sha256 is missing"),
            ("a gate's record that does not verify", lambda t: change(
                t / "build/k3/gate/record/steps/k3-gate-published.txt",
                "files=1", "files=2"),
             "gate's record: FAIL steps/k3-gate-published.txt has changed"),
            ("a result line not of its form", lambda t: change(
                t / one / "mvp/bundle.txt", "image=anchor result=PASS",
                "image=anchor result=pass", t / one),
             f"round {names[0]}: mvp/bundle.txt: FAIL line 3 is not "
             "image=NAME result=PASS|FAIL|NOT-RUN boots=PASSED/PLANNED "
             "spares=USED"),
            ("a result line without its boots", lambda t: change(
                t / one / "mvp/bundle.txt", " boots=1/1 spares=0", "",
                t / one),
             f"round {names[0]}: mvp/bundle.txt: FAIL line 3 is not "
             "image=NAME result=PASS|FAIL|NOT-RUN boots=PASSED/PLANNED "
             "spares=USED"),
            ("an image's result given twice", lambda t: change(
                t / two / "mvp/bundle.txt", "image=anchor result=NOT-RUN",
                "image=anchor result=FAIL boots=0/1 spares=0\n"
                "image=anchor result=NOT-RUN",
                t / two),
             f"round {names[1]}: mvp/bundle.txt: FAIL gives anchor's "
             "result twice"),
            ("a record that gives no image's result", lambda t: change(
                t / one / "mvp/bundle.txt", "image=anchor result=",
                "result=", t / one),
             f"round {names[0]}: mvp/bundle.txt: FAIL gives no image's "
             "result"),
            ("an image that passed in a round holding no boot of it",
             lambda t: shutil.rmtree(t / one / "boot-1.1-a1") is None and
             EVIDENCE.write_manifest(t / one),
             f"image anchor: boots in round {names[0]}: FAIL 0 of its boots "
             "there passed, its plan's 1"),
            ("one boot fewer than planned", lambda t: change(
                t / one / "mvp/bundle.txt", "anchor result=PASS boots=1/1",
                "anchor result=PASS boots=2/2", t / one),
             f"image anchor: boots in round {names[0]}: FAIL 1 of its boots "
             "there passed, its plan's 2"),
            ("a boot of another verdict counted", lambda t: change(
                t / one / "boot-1.1-a1/run.txt", "verdict=PASS",
                "verdict=FAIL class=image x", t / one),
             f"image anchor: boots in round {names[0]}: FAIL 0 of its boots "
             f"there passed, its plan's 1\nimage anchor: boots in round "
             f"{names[0]}: FAIL 1 of its boots there of another verdict, "
             "bundle.txt's spares=0"),
            ("a boot without its verdict counted", lambda t: change(
                t / one / "boot-1.1-a1/run.txt", "verdict=PASS\n", "",
                t / one),
             f"round {names[0]}: boot-1.1-a1: not counted: anchor's boot of "
             "verdict none"),
            ("not every boot of the plan passed", lambda t: change(
                t / one / "mvp/bundle.txt", "anchor result=PASS boots=1/1",
                "anchor result=PASS boots=0/1", t / one),
             f"image anchor: boots in round {names[0]}: FAIL bundle.txt "
             "gives boots=0/1: not every boot of its plan passed"),
            ("a plan of no boot", lambda t: change(
                t / one / "mvp/bundle.txt", "anchor result=PASS boots=1/1",
                "anchor result=PASS boots=0/0", t / one),
             f"image anchor: boots in round {names[0]}: FAIL bundle.txt "
             "gives boots=0/0: not every boot of its plan passed"),
            ("a spare boot used that the bundle does not count", lambda t:
             put(t / one / "boot-1.2-a1/run.txt", "run=boot-1.2-a1\nimage="
                 f"anchor\n{anchor_boot}\nverdict=FAIL class=margin x\n")
             and EVIDENCE.write_manifest(t / one),
             f"image anchor: boots in round {names[0]}: FAIL 1 of its boots "
             "there of another verdict, bundle.txt's spares=0"),
            ("the board image's file changed, both lists unchanged",
             lambda t: put(t / "build/gcc/anchor/be-mvp-boot.img",
                           b"a" * 63 + b"!"),
             "image anchor: board image's file: FAIL gcc/anchor/"
             f"be-mvp-boot.img is {sha(b'a' * 63 + b'!')}, board.json gives "
             f"{sha(b'a' * 64)}"),
            ("the board image's file missing", lambda t: (
                t / "build/gcc/anchor/be-mvp-boot.img").unlink() is None,
             "image anchor: board image's file: FAIL gcc/anchor/"
             f"be-mvp-boot.img is missing, board.json gives "
             f"{sha(b'a' * 64)}"),
            ("a firmware of another pin", lambda t: change(
                t / "pins.txt", sha(b"a" * 100), "0" * 64),
             f"image anchor: firmware: FAIL sha256={sha(b'a' * 100)} "
             f"bytes=100, pinned sha256={'0' * 64} bytes=100"),
            ("a firmware with no pin", lambda t: change(
                t / "pins.txt", f"firmware anchor sha256={sha(b'a' * 100)} "
                "bytes=100\n", ""),
             f"image anchor: firmware: FAIL sha256={sha(b'a' * 100)} "
             "bytes=100, and no `firmware anchor` pin"),
            ("a card made again of another card image", lambda t: put(
                t / card, b"a" * 4095 + b"!"),
             "image anchor: card of 4096 bytes: FAIL sha256="
             f"{sha(b'a' * 4095 + b'!')} bytes=4096, pinned sha256="
             f"{sha(b'a' * 4096)} bytes=4096"),
            ("a card made again of another size", lambda t: put(
                t / card, b"a" * 8192),
             "image anchor: card of 4096 bytes: FAIL sha256="
             f"{sha(b'a' * 8192)} bytes=8192, pinned"),
            ("no card made again", lambda t: (t / card).unlink() is None,
             "image anchor: card of 4096 bytes: FAIL card.img is missing"),
            ("a card pin of a second size, its card not made", lambda t:
             change(t / "pins.txt", "# made up\n", "# made up\ncard anchor "
                    f"sha256={sha(b'a' * 8192)} bytes=8192\n"),
             "image anchor: card of 8192 bytes: FAIL card.img is missing"),
            ("an image without a card pin", lambda t: change(
                t / "pins.txt", f"card anchor sha256={sha(b'a' * 4096)} "
                "bytes=4096\n", ""),
             "image anchor: card: FAIL no `card anchor` pin"),
            ("the check built another board image", lambda t: change(
                t / "build/evidence/check/images.sha256", sha(b"a" * 64),
                "0" * 64),
             f"image anchor: board image: FAIL the check's images.sha256 "
             f"gives {'0' * 64} for gcc/anchor/be-mvp-boot.img, {board}"),
            ("a boot of another board image", lambda t: change(
                t / one / "boot-1.1-a1/run.txt", anchor_boot,
                f"image_sha256={'0' * 64}", t / one),
             f"image anchor: boots in round {names[0]}: FAIL boot-1.1-a1/"
             f"run.txt gives image_sha256={'0' * 64}, not {sha(b'a' * 64)}"),
            ("a boot with another board.json", lambda t: change(
                t / two / "boot-2.1-a1/run.txt", "board_json_sha256=",
                f"board_json_sha256={'0' * 64}#", t / two),
             f"image k3-breach-g1: boots in round {names[1]}: FAIL "
             "boot-2.1-a1/run.txt gives board_json_sha256="),
            ("a boot of an image that the gate did not make", lambda t: put(
                t / one / "boot-1.2-a1/run.txt", "image=te-poc\n") and
             EVIDENCE.write_manifest(t / one),
             f"round {names[0]}: boot-1.2-a1: FAIL is of te-poc, which the "
             "gate did not make"),
            ("a boot's record of another form", lambda t: put(
                t / one / "boot-x/run.txt", "image=anchor\n") and
             EVIDENCE.write_manifest(t / one),
             f"round {names[0]}: boot-x: FAIL is not a boot's record of its "
             "form"),
            ("a board.json without its board image", lambda t: put(
                t / "build/k3/gate/images/anchor/board.json", "{}\n") and
             relisted(t),
             "image anchor: board image: FAIL board.json gives no board "
             "image")):
        top = world(re.sub(r"\W+", "-", label))
        changed = mutate(top)
        passed, text = compare(top)
        case(f"same: {label}: fails, naming it", changed is not False and
             passed is False and f"\n{expected}" in f"\n{text}" and
             text.splitlines()[-1].startswith(f"BE_MVP_K3_GATE[{SAME}]: "
                                              "FAIL ") and
             str(scratch) not in text)
    for label, mutate, rounds, expected in (
            ("a gate without its record", lambda t: (
                t / "build/k3/gate/record/gate.txt").unlink(), None,
             "holds no gate's record"),
            ("a gate's record without its list", lambda t: (
                t / "build/k3/gate/record/images.sha256").unlink(), None,
             "holds no gate's record"),
            ("a --round that is no directory", lambda t: None,
             lambda t: [scratch / "none"], "is not a sitting's record"),
            ("a --round named twice", lambda t: None,
             lambda t: [t / one, t / one], "a --round is named twice"),
            ("a check's list that cannot be read", lambda t: (
                t / "build/evidence/check/images.sha256").unlink(), None,
             "the check's list: images.sha256 cannot be read"),
            ("a record that exists", lambda t: put(t / "same.txt", ""),
             None, "exists; k3-gate-same removes it first")):
        top = world("refused-" + re.sub(r"\W+", "-", label))
        mutate(top)
        passed, text = compare(top, rounds and rounds(top))
        case(f"same: {label}: refused", passed is None and text.startswith(
            "refused ") and expected in text)


def main(argv):
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--scratch", type=pathlib.Path)
    commands = parser.add_subparsers(dest="command")
    command = commands.add_parser("check")
    command.add_argument("--root", type=pathlib.Path, default=HERE.parents[1])
    command = commands.add_parser("published")
    for option in ("--pins", "--dir", "--out"):
        command.add_argument(option, type=pathlib.Path, required=True)
    command = commands.add_parser("record")
    command.add_argument("--gate", type=pathlib.Path, required=True)
    command.add_argument("--pins", type=pathlib.Path, required=True)
    command.add_argument("steps", nargs="+")
    command = commands.add_parser("same")
    for option in ("--gate", "--pins", "--cards", "--check", "--lock",
                   "--out"):
        command.add_argument(option, type=pathlib.Path, required=True)
    command.add_argument("--round", type=pathlib.Path, action="append",
                         required=True, dest="rounds")
    args = parser.parse_args(argv[1:])
    if args.self_test == bool(args.command) or \
            args.self_test != bool(args.scratch):
        parser.error("give one of check, published, record, same, or "
                     "--self-test --scratch DIR")
    try:
        if args.self_test:
            return self_test(args.scratch.resolve())
        if args.command == "published":
            return 0 if published(args.pins, args.dir, args.out) else 1
        if args.command == "record":
            record(args.gate, args.pins, args.steps)
            return 0
        if args.command == "same":
            return 0 if same(args.gate, args.rounds, args.pins, args.cards,
                             args.check, args.lock, args.out) else 1
    except (Refused, OSError) as error:
        print(f"BE_MVP_K3_GATE: FAIL refused: {error}")
        return 1
    findings, counts = check(args.root.resolve())
    print("".join(f"finding: {finding}\n" for finding in findings), end="")
    print(f"{TAG}: {'FAIL' if findings else 'PASS'} {counts}")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
