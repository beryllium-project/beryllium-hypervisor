#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jmorris@namei.org>
"""A board session's list of runs (planning/mvp-m19-plan.md, rule 5;
mvp/k3-runs-pico-itx.txt), checked against the release's record
(mvp/results/20261108-release/host) before any copy.

  k3-runs.py LIST stage|first|groups

LIST: a run a line (blank and `#` lines aside), as tools/k3-campaign.sh's
NAME:1:TOOLCHAIN:IMAGE:FLAT:EXPECT:REPORT[:VARIANT[:SESSION]], SESSION
relative to the repository, the other paths to the build (K3_BUILD,
default build/mvp). IMAGE and FLAT must have the record's images.sha256
digests; EXPECT, REPORT, and the run's reference (references/TOOLCHAIN/
IMAGE.json, IMAGE the expectation's, as tests/log_module.py finds it)
those of the record's copies (MANIFEST.sha256; the build's gen/ is its
scenario/), but for a reference's elf_sha256 and source.commit, which
name its build (set_aside=PATH fields=...); each of the record's copies,
and its images.sha256, must first be its MANIFEST.sha256's. An EXPECT,
REPORT, or reference that the record does not hold is a finding (PATH: not
in the record); SESSION, which it does not hold, must be the tag's own blob
of its path (mvp-1.0:PATH; else PATH: not mvp-1.0's), and is named with its
SHA-256 (not_in_record=PATH sha256=DIGEST). Each run's IMAGE is named with
the record's SHA-256 (image_sha256=NAME DIGEST), against which
tools/k3-stage.sh checks its copy. A build or repository path that holds
':' is a usage error. Stdout,
paths absolute: stage, NAME=IMAGE pairs (tools/k3-stage.sh); first, the
first NAME (tools/k3-env.sh install); groups, the groups
(tools/k3-campaign.sh). Stderr: run_list_sha256=, the names, and each
finding. Exit status: 0; 1 a finding (the plan's stop 3), nothing on
stdout; 2 a usage error, or a list that cannot be read.
"""

import hashlib
import json
import os
import pathlib
import re
import subprocess
import sys

REPO = pathlib.Path(__file__).resolve().parents[2]
RECORD = REPO / "mvp" / "results" / "20261108-release" / "host"
RUN = re.compile(r"(be-mvp-[a-z0-9-]+-(gcc|clang)\.img):1:\2:([^:]+):"
                 r"([^:]+):([^:]+):([^:]*)(?::([a-z0-9-]*)(?::([^:]+))?)?")
SET_ASIDE = ("elf_sha256", "source.commit")
GIT = "/usr/bin/git"


def digest(path):
    try:
        return hashlib.sha256(path.read_bytes()).hexdigest()
    except OSError:
        return None


def same(pin, path):
    return pin is not None and pin == digest(path)


def pins(name):
    """NAME's digests by path; None when a line is not `SHA-256  PATH`."""
    try:
        lines = (RECORD / name).read_text(encoding="utf-8").splitlines()
    except (OSError, ValueError):
        return None
    pairs = [re.fullmatch(r"([0-9a-f]{64})  (\S.*)", line) for line in lines]
    return {pair[2]: pair[1] for pair in pairs} if all(pairs) else None


def unbuilt(path, build):
    """Whether PATH, a reference, is the record's copy but for SET_ASIDE."""
    try:
        ours, theirs = (json.loads((root / path).read_text(encoding="utf-8"))
                        for root in (build, RECORD))
        for value in (ours, theirs):
            del value["elf_sha256"], value["source"]["commit"]
    except (OSError, ValueError, KeyError, TypeError):
        return False
    return ours == theirs


def tagged(path, notes):
    """PATH, a run's session file, which the record does not hold: the
    tag's own blob of PATH, named with its SHA-256; else a finding."""
    blobs = [subprocess.run(
        [GIT, "-C", str(REPO), *args], capture_output=True, text=True,
        env={"PATH": "/usr/bin", "LC_ALL": "C", "GIT_OPTIONAL_LOCKS": "0"},
        check=False).stdout.strip() for args in (
            ["rev-parse", "--verify", "-q", f"mvp-1.0:{path}"],
            ["hash-object", "--no-filters", "--", path])]
    if not blobs[0] or blobs[0] != blobs[1]:
        return [f"{path}: not mvp-1.0's"]
    notes.append(f"not_in_record={path} sha256={digest(REPO / path)}")
    return []


def check(run, build, images, held, notes):
    _, toolchain, image, flat, expect, report, _, session = run.groups()
    found = [f"{path}: not the release's image" for path in (image, flat)
             if not same(images.get(path), build / path)]
    try:
        stem = json.loads((build / expect).read_text(
            encoding="utf-8"))["image"]
    except (OSError, ValueError, KeyError, TypeError):
        return found + [f"{expect}: not an expectation"]
    for path in filter(None, (expect, report,
                              f"references/{toolchain}/{stem}.json")):
        copy = re.sub(r"^gen/", "scenario/", path)
        if copy not in held:
            found.append(f"{path}: not in the record")
        elif not same(held[copy], RECORD / copy):
            found.append(f"the record's {copy}: not its MANIFEST.sha256's")
        elif not same(held[copy], build / path):
            if path.startswith("references/") and unbuilt(path, build):
                notes.append(f"set_aside={path} fields={','.join(SET_ASIDE)}")
            else:
                found.append(f"{path}: not the record's copy")
    return found + (tagged(session, notes) if session else [])


def main(argv):
    if len(argv) != 3 or argv[2] not in ("stage", "first", "groups"):
        print("usage: k3-runs.py LIST stage|first|groups", file=sys.stderr)
        return 2
    build = pathlib.Path(os.path.abspath(os.environ.get("K3_BUILD") or
                                         REPO / "build" / "mvp"))
    listed = pathlib.Path(argv[1])
    for root in (build, REPO):
        if ":" in str(root):
            print(f"k3-runs.py: {root}: a path with ':' would shift the "
                  "groups' fields", file=sys.stderr)
            return 2
    try:
        lines = listed.read_text(encoding="utf-8").splitlines()
    except (OSError, ValueError) as error:
        print(f"k3-runs.py: {listed}: {error}", file=sys.stderr)
        return 2
    held, images = pins("MANIFEST.sha256"), None
    if held and same(held.get("images.sha256"), RECORD / "images.sha256"):
        images = pins("images.sha256")
    found, notes, out = [], [f"run_list_sha256={digest(listed)}"], []
    if images is None:
        print(f"{notes[0]}\nfinding the record's images.sha256 is not its "
              "MANIFEST.sha256's, or either is not a digest list",
              file=sys.stderr)
        return 1
    for line in lines:
        run = RUN.fullmatch(line)
        if not line.strip() or line.startswith("#"):
            continue
        if not run or any(path.startswith("/") or ".." in path.split("/")
                          for path in filter(None, run.groups()[2:])):
            found.append(f"not a run of the list's form: {line}")
            continue
        found += check(run, build, images, held, notes)
        name, toolchain, image, flat, expect, report, variant, session = \
            run.groups()
        notes.append(f"image_sha256={name} {images.get(image)}")
        out.append({"stage": f"{name}={build / image}", "first": name,
                    "groups": ":".join((
                        name, "1", toolchain, str(build / image),
                        str(build / flat), str(build / expect),
                        str(build / report) if report else "", variant or "",
                        str(REPO / session) if session else ""))}[argv[2]])
    found += [] if out else ["the list holds no run"]
    print("\n".join(notes + [f"finding {text}" for text in found]),
          file=sys.stderr)
    if found:
        return 1
    print("\n".join(out[:1] if argv[2] == "first" else out))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
