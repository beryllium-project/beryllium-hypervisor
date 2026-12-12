#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
"""The MVP claim ledger and the release surfaces (planning/mvp-m4-plan.md,
"The claim ledger (M4-1)"), and the ledger's second set: a milestone
candidate's claim, kept apart from the release's rows
(planning/mvp-m11-plan.md, "Claim text").

  claim-ledger.py check [--ledger PATH] [--docs DIR] [--repo DIR] [--no-git]
  claim-ledger.py render [--ledger PATH] [--out PATH]
  claim-ledger.py join --bundle DIR RECORD ...
  claim-ledger.py --self-test --scratch DIR

render writes mvp/docs/claim-ledger.md from claim-ledger.json, and the
second set's table beside it (claim-ledger-boundary.md for the set's page
claim-boundary.md). check prints
one line per check, then BE_MVP_CLAIM_LEDGER: PASS|FAIL: the schema, exactly,
with the fixed method vocabulary and claim.md's review items; the methods
(`not run` alone and without evidence, none naming "verified", "hardware
validation", or "formal verification"); each artifact a regular file with its
stated SHA-256, a cited MANIFEST.sha256's record verified against it, and
a sitting's record (record=sitting) made by its source's own tool (its
bundle's tool_tree=source); each
named commit a commit, skipped, saying so, with --no-git, where git finds
no repository (the evaluator mounts a linked worktree without one), in a
fresh-history snapshot of another repository, which SNAPSHOT.txt at the
repository root declares (schema=be-snapshot-v1 and the source commit, which
must not be a commit of the snapshot itself; a malformed marker is a
finding), or in MVP 1.0's clean repository, which RELEASE.txt at the root
declares likewise (schema=be-release-v1; the cited commits are then the
private internal repository's; a malformed marker, or both markers, is a
finding); the rendering; the release surfaces (claim.md, guide.md, and
ai-assistance.md each name the ledger's current candidate, by number in
their self-description sentence and by the release-candidate commit's first
eight hex digits once it is named, and none describes itself as another
candidate's); each ./mvp/mvp command in guide.md's code against `mvp/mvp help`;
claim.md's "Forbidden phrasings", its list's single source and only allowed
place, over mvp/docs/*.md; the privacy rule over mvp/docs/*.md and
mvp/results/*-rc/; and the SPDX and copyright lines. Then the second set's
nine checks: its schema (exactly its keys; its name, M<number> candidate,
whose first word prefixes its IDs, in order; its page, a claim-<name>.md;
its tree null or 40 hex digits; no text naming a row of the first set), and
if that fails, the other eight skip; its methods (host unit test,
adversarial test, semantic checker, and emulation alone, from M16's set
on (its name's number 16 or more) with the proof about the abstract model,
and in a board row
the release's diagnostic board run (M11-B, B-11), every board row after
every clause row; and evidence for every row); its evidence, by the
release's rules, a board record (a MANIFEST.sha256 beside mvp/bundle.txt
of kind=board) cited by each board row and by no clause row, and a gates'
record (a cited MANIFEST.sha256 beside an rc.txt) only once the set names
its tree, which the record's rc.txt must name; its tree, a tree of this
repository that a commit on this line (HEAD and its ancestors) has, skipped
as the commits check is but never for a marker, and skipped in a shallow
clone where the tree is not found; its OpenSBI commit, the one in
mvp/firmware/pins.mk; its rendering; its page (exactly two blockquotes: the
claim rows' parts, each ending at . , ; or :, joined by one space, are the
first, and the non-claim rows' sentences, one each, the second; with board
rows three, their parts the second, the limit with a sentence that the
board's evidence is diagnostic and not hardware validation, and each of its
sentences that names the emulator starting "Under emulation,"; once the
set names its tree, the page names it too); the plan's three words,
never used of the boundary; and the clause's counts (each "each of N
tested KIND", for requests, messages, boots, pauses and terminations, and
attacks, once each, in that order, N [n] until a clause row cites a gates'
record, then its kind's total in that record's host/records/io-counts.txt;
from M16's set on, for changes and failures of a step, its total in that
record's host/records/remap-counts.txt, which must be the lines that the
ledger derives again, from the candidate's tree and from the runs and
judge's records that the gates' record holds (where git cannot run, those
that the record alone gives); from M18's set on, for tested restarts,
canary words (each "none of the N canary words"), other tested restarts,
tested requests outside its grant, and tested notifications, each N its
kind's letter ([n], [m], [p], [k], [j]) until then, and then its total in
groups of three digits, in that record's host/records/restart-counts.txt,
which must be the lines that the ledger derives again as the restart
judge's counter makes them, from the tree and from the runs, judges'
records, consoles, and log references that the gates' record holds;
skipped where the set's methods or evidence fail). A further candidate's
set (a later milestone's claim on a page of its own) goes in the list
"candidates", which is absent or not empty:
each set is held to the second set's rules, its checks named with its
prefix (candidate M15 schema); neither its name nor its page is an
earlier set's, and no text of it names another set's row. A cited
file inside a gates' record (a directory above it holds MANIFEST.sha256
and rc.txt) is held as a cited MANIFEST.sha256 of the record is: the
record verifies, and its rc.txt names the set's tree. join adds records to a
verified bundle under records/claim-ledger/ and writes its manifest again
(`check` runs it after the bundle). --self-test: seeded single-defect
mutations of a copy, each failing exactly its own check (S1 H39), variants
that pass, and the two markers' cases in a scratch repository; then the
second set's cases, from a generator of their own and counted apart, with
its tree's cases in another scratch repository and a shallow clone of it.
The second set's board cases run on a board base: the docs themselves where
the set has board rows; else the docs with two made-up board rows, their
paragraph, "Under emulation," in the limit, and its diagnostic sentence, so
that every case holds before the board's rows exist and after. Each
further set's cases run likewise on a base of their own: the docs where
the ledger has a set from M18's on, else the docs with a made-up one (M99)
after the ledger's further sets, so that every case of a set from M18's on
holds before its set exists and after.
"""

import argparse
import ast
import contextlib
import hashlib
import importlib.util
import io
import json
import os
import pathlib
import random
import re
import shutil
import subprocess
import sys
import textwrap

sys.dont_write_bytecode = True

HERE = pathlib.Path(__file__).resolve()
REPO = HERE.parents[2]
DOCS = REPO / "mvp" / "docs"
GIT, BASH = "/usr/bin/git", "/usr/bin/bash"
SCHEMA, RELEASE = "be-mvp-claim-ledger-v1", "MVP 1.0 release candidate"
# The release's name is RELEASE followed by the candidate's number (RC1, RC2,
# RC3, ...): the one source of the current candidate's name and commit, which
# the release surfaces carry (check_release) and the snapshot's README is
# filled from (tools/snapshot.sh).
RELEASE_NAME = re.compile(re.escape(RELEASE) + r" ([1-9][0-9]*)")
# Each surface's sentence naming the candidate it describes; its number
# must be the ledger's (row H of the RC3 snapshot reviews, 2026-11-01:
# claim.md called itself the RC2 claim and guide.md documented RC2 while
# the README named RC3).
SELF_DESCRIPTION = re.compile(
    r"(?:statement of the claim for|This guide documents|discloses the AI "
    r"assistance in developing) MVP 1\.0 release candidate ([1-9][0-9]*)")
# The release's method for a run on a board, which the second set's board
# rows (M11-B, planning/mvp-m11-board-addendum.md, B-11) take from it.
BOARD_RUN = "diagnostic board run"
VOCABULARY = ["by construction", "host unit test", "adversarial test",
              "deterministic report", "semantic checker", "emulation",
              BOARD_RUN, "proof about the abstract model",
              "differential agreement", "not run"]
COVERAGE = ["host unit test", "semantic checker", "not run"]
NOT_RUN = "not run"
# Evidence terms the vocabulary has none of, so that no row can claim them.
OVERCLAIM = re.compile(r"verified|hardware validation|formal verification",
                       re.I)
KEYS = {"ledger": "schema release method_vocabulary claims unproved_boundary "
                  "review_items candidate",
        "release": "name candidate_tree_commit release_candidate_commit",
        "claim": "id claim methods evidence non_claim historical",
        "evidence": "path sha256 evidence_source_commit note",
        "boundary": "id item coverage note",
        "candidate": "name scope page opensbi_commit candidate_tree claims "
                     "non_claims",
        "candidate claim": "id claim methods evidence",
        "candidate evidence": "path sha256 note",
        "candidate non-claim": "id sentence note"}
COMMIT, SHA256 = re.compile(r"[0-9a-f]{40}"), re.compile(r"[0-9a-f]{64}")
# A fresh-history snapshot of another repository (tools/snapshot.sh) carries
# this marker at its root; the ledger's commits are then the source's.
SNAPSHOT, SNAPSHOT_SCHEMA = "SNAPSHOT.txt", "be-snapshot-v1"
# MVP 1.0's clean repository, made with fresh history from the private
# internal repository (the release path's step 3), carries this one.
RELEASE_TXT, RELEASE_SCHEMA = "RELEASE.txt", "be-release-v1"
# Each marker: its file, its schema, the source commit's description and
# whose the cited commits are, as the commits check's skip says them, and
# what the repository is not where its source commit is its own.
MARKERS = ((SNAPSHOT, SNAPSHOT_SCHEMA, "snapshot of",
            "the source repository's", "snapshot"),
           (RELEASE_TXT, RELEASE_SCHEMA, "release from",
            "the private internal repository's", "fresh-history release"))
HEADER = ["<!-- SPDX-License-Identifier: GPL-3.0-only -->",
          "<!-- Copyright (C) 2026 James Morris "
          "<jamorris@linux.microsoft.com> -->"]
SECTION = "## Forbidden phrasings"
ITEM = re.compile(r'- (?:literal: "([^"]+)"|conditional: "([^"]+)" '
                  r'requires: "([^"]+)"|review: (\S.*\S))')
OCTET = r"(?:25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)"
PRIVACY = [(name, re.compile(pattern)) for name, pattern in (
    ("home path", r"/home/"), ("machine ID", r"machineid"),
    ("terminal response", r"3008;"), ("unredacted UUID", r"UUID=[0-9a-fA-F]"),
    ("credential", r"(?i)\b(?:password|passwd|token)\s*=|"
                   r"BEGIN [^\n]*PRIVATE KEY"),
    # A dotted quad after a hyphen is a package version (dnf5-5.4.2.1), and
    # an @sha256: reference is an image digest, not an ssh target.
    ("IPv4 address", rf"(?<![\w.-]){OCTET}(?:\.{OCTET}){{3}}(?!\w|\.\d)"),
    # A name@host: whose host is hexadecimal with a digit is a device-tree
    # node and its unit address (pcie@80000000:), which U-Boot prints.
    ("ssh user and host", r"ssh://|[\w.+-]+@(?!sha(?:256|384|512):)"
                          r"(?![0-9a-fA-F]*\d[0-9a-fA-F]*:)"
                          r"[A-Za-z0-9][\w.-]*:|(?i:\b(?:ssh|scp)\s+(?:-\S+\s+)*[\w.+-]+@"
                          r"|ssh\w*\s*=\s*\S*@)"),
    ("private remote URL", r"(?i)github\.com[/:](?:jamorris_microsoft|"
                           r"beryllium-project/beryllium-hypervisor)"),
    # U-Boot's banners and environment may print the board's MAC addresses
    # and serial# (planning/mvp-m5-plan.md, Q8).
    ("MAC address", r"(?<![0-9A-Fa-f:])[0-9A-Fa-f]{2}(?::[0-9A-Fa-f]{2}){5}"
                    r"(?![0-9A-Fa-f:])"),
    ("serial number", r"(?i:serial#)\s*[=:]\s*(?!<serial>)\S"))]
WRAPPER_COMMAND = re.compile(r"(?<![\w./-])\./mvp(?:/mvp)?[ \t]+([^\s;&|)`]+)")
SEED = 20261028
# The second set (planning/mvp-m11-plan.md, "Claim text"): a milestone
# candidate's claim on a page of its own, which the set's rows quote, kept
# apart from the release's rows, which none of its texts names.
CANDIDATE_NAME = re.compile(r"(M[1-9][0-9]*) candidate")
CANDIDATE_PAGE = re.compile(r"claim-(?!ledger)[a-z0-9]+(?:-[a-z0-9]+)*\.md")
CANDIDATE_METHODS = ["host unit test", "adversarial test", "semantic checker",
                     "emulation", BOARD_RUN]
# From M16's set on (its name's number 16 or more) a set's rows may also use
# the proof about the abstract model (planning/mvp-m16-design.md, 4.18).
PROOF, FROM_M16 = "proof about the abstract model", 16
RELEASE_ROW = re.compile(r"(?<![A-Za-z0-9-])[CU]-[0-9]{2,}")
# The further sets, in the order that they came; each is kept apart from
# every other set, as the second set is from the release's rows.
FURTHER = "candidates"
SET_ROW = re.compile(r"(?<![A-Za-z0-9-])(M[1-9][0-9]*)-[CN][0-9]{2,}")
ORDINALS = ("second", "third", "fourth", "fifth", "sixth", "seventh")
# The words that the plan's "Claim text" never uses of the boundary: whole,
# or in a hyphenated compound, in any case ("unverified" is another word).
WORDS = ("isolated", "sandboxed", "verified")
WORD = re.compile(r"(?<![A-Za-z0-9_])(?:" + "|".join(WORDS) +
                  r")(?![A-Za-z0-9_])", re.I)
PINS = "mvp/firmware/pins.mk"
FIRMWARE_COMMIT = re.compile(r"^MVP_FIRMWARE_COMMIT :=[ \t]*(\S+)[ \t]*$",
                             re.M)
SHALLOW = ("a shallow clone: the commit that has the candidate's tree may be "
           "absent (fetch the history to check it)")
SITTING_TOOL = ("a sitting's record that its source's own tool did not make "
                "(its bundle does not say tool_tree=source)")
# The clause's counts (planning/mvp-m15-design.md, 4.17): each "each of N
# tested KIND", N "[n]" or a number, each KIND once, in this order, each
# the name of its total in a counts' record (tests/check-io.py counts) in
# a gates' record (rc-record.py's: the bundle under host/).
COUNT_SLOT = re.compile(r"each of (\S+) tested (requests|messages|boots|"
                        r"pauses and terminations|attacks)\b")
COUNT_KINDS = {"requests": "requests", "messages": "messages",
               "boots": "boots", "pauses and terminations": "stops",
               "attacks": "attacks"}
COUNTS = "host/records/io-counts.txt"
COUNTS_HEAD = "schema=be-mvp-io-counts-v1"
COUNTS_LAST = re.compile(r"BE_MVP_IO_COUNTS: PASS requests=([0-9]+) "
                         r"messages=([0-9]+) boots=([0-9]+) stops=([0-9]+) "
                         r"attacks=([0-9]+) apart=[0-9]+")
# From M16's set on (planning/mvp-m16-design.md, 4.18), the clause counts
# changes and failures of a step, once each, in this order, each the name
# of its total in the counts' record that tests/check-remap.py counts
# writes. The ledger derives that record's lines again (remap_lines()) and
# holds the record to them, line by line (remap_read()).
REMAP_SLOT = re.compile(r"each of (\S+) tested (changes|failures of a "
                        r"step)\b")
REMAP_KINDS = {"changes": "changes", "failures of a step": "failures"}
REMAP_COUNTS = "host/records/remap-counts.txt"
# A run's name, as tools/evidence.py's NAME_FORM has it.
RUN_NAME = r"[a-z0-9][a-z0-9.-]{0,63}"
# From M18's set on (planning/mvp-m18-design.md, 5.5), the clause counts
# tested restarts, the canary words of which none was left, other tested
# restarts, tested requests outside a grant, and tested notifications, once
# each, in this order, each count its kind's letter until the clause rows
# cite a gates' record, then the total that bears that letter in the counts'
# record that tests/check-restart.py counts writes, in groups of three
# digits where it has more than three. The ledger derives that record's
# lines again (restart_lines()) and holds the record to them, line by line
# (restart_read()).
FROM_M18 = 18
RESTART_SLOT = re.compile(
    r"(?:each of(?= \S+ (?:other )?tested )|none of the(?= \S+ canary "
    r"words\b)) (\S+) (tested restarts|canary words|other tested restarts|"
    r"tested requests outside its grant|tested notifications)\b")
RESTART_KINDS = {"tested restarts": "n", "canary words": "m",
                 "other tested restarts": "p",
                 "tested requests outside its grant": "k",
                 "tested notifications": "j"}
RESTART_COUNTS = "host/records/restart-counts.txt"
# The judge's forms that restart_lines() mirrors (tests/check-restart.py's
# COUNTED_MGMT, STOPPED_AT, ENTRY, FILLED, MONITOR_LINES' restarted and
# notice, GUEST_LINES' done and take, and ON_RECORD; tests/check-io.py's
# SUITE_LINE), frozen with the form, which the self-test holds to the
# judge's at this tree.
RESTART_HEX = r"0x(?:0|[1-9a-f][0-9a-f]{0,15})"
RESTART_LINES = {
    "mgmt": re.compile(
        rf"BE_MVP:MGMT hart=\d+ domain=(\d+) run=(\d+) seq=(\d+) "
        rf"fid=([a-z]+)(?: type=[a-z]+)? target=(\d+) target_run=(\d+|none)"
        rf"(?: bits=({RESTART_HEX}))? result=(0|-\d+) target_state=(?:[a-z]+"
        rf"|-) ticks={RESTART_HEX} service={RESTART_HEX}"),
    "stop": re.compile(r"BE_MVP:DETAIL domain=(\d+) hart=\d+ register=stop "
                       r".*"),
    "entry": re.compile(r"MVPINIT 01 START guest=\d+ pid=1"),
    "fill": re.compile(r"MVPINIT 22 RESTART fill (memory|page=0x[0-9a-f]+) "
                       r"words=(\d+) .*"),
    "restarted": re.compile(r"BE_MVP:12 DOMAIN_RESTARTED hart=\d+ "
                            r"domain=(\d+) run=(\d+) by=(\d+)"
                            r"(?: .* dropped=(0x[0-9a-f]+) "
                            r"notices=(none|g[0-9]+(?:,g[0-9]+)*))? .*"),
    "notice": re.compile(rf"BE_MVP:NOTICE hart=\d+ domain=(\d+) "
                         rf"run=(\d+) from=(\d+) from_run=(\d+) "
                         rf"bits=({RESTART_HEX}) result=(pending|"
                         rf"not-delivered) ticks=({RESTART_HEX}) "
                         rf"service=({RESTART_HEX})"),
    "done": re.compile(r"MVPINIT 23 DONE n=([0-9]+) fid=([0-9]+) "
                       r"error=(-?[0-9]+) value=(0x[0-9a-f]+) "
                       r"expect=(?:-?[0-9]+|any) ok=([01]) count=[0-9]+ "
                       r"time=([0-9]+)"),
    "take": re.compile(r"MVPINIT 24 TAKE seq=([0-9]+) time=([0-9]+) "
                       r"sip=(0x[0-9a-f]+) error=(-?[0-9]+) "
                       r"bits=(0x[0-9a-f]+)"),
    "boundary": re.compile(r"BE_MVP_BOUNDARY: (?:PASS|FAIL) image=\S+ "
                           r"pair=\S+ pmp_mode=(plain|smepmp) control_hart="
                           r"(?:boot|confined) .*"),
    "suite": re.compile(r"^BE_MVP_QEMU\[([a-z]+)/([a-z0-9-]+)\]: ([A-Z]+) "
                        r"attempts=([0-9]+)", re.M)}


class Skip(Exception):
    """A check that cannot run here, with the reason it prints."""


def clean_environment(**extra):
    return {"PATH": "/usr/bin", "LC_ALL": "C", "LANG": "C",
            "HOME": os.environ.get("HOME", "/"), **extra}


def git(repo, *arguments, stdin=None):
    return subprocess.run([GIT, "-C", str(repo), *arguments], input=stdin,
                          capture_output=True, text=True, check=False,
                          env=clean_environment(GIT_OPTIONAL_LOCKS="0"))


def git_missing(repo):
    """None where git finds the repository, else why it does not."""
    try:
        return None if git(repo, "rev-parse", "--git-dir").returncode == 0 \
            else "no repository"
    except OSError:
        return "no repository"


def file_sha(path):
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()


def evidence_tool():
    """tools/evidence.py, for its manifest rules (verify and the writer)."""
    sys.path.insert(0, str(HERE.parent))
    import evidence  # pylint: disable=import-outside-toplevel
    return evidence


def line_of(text, offset):
    return text.count("\n", 0, offset) + 1


# ------------------------------------------------------ forbidden phrasings
def forbidden_list(docs):
    """claim.md's literals, (phrase, condition) pairs, review items, and
    section [start, end); every list item there must be of its form."""
    lines = (docs / "claim.md").read_text(encoding="utf-8").splitlines()
    if SECTION not in lines:
        raise ValueError(f'claim.md has no "{SECTION}" section')
    start = lines.index(SECTION)
    end = next((number for number in range(start + 1, len(lines))
                if lines[number].startswith(("# ", "## "))), len(lines))
    literals, conditionals, reviews = [], [], []
    for number in range(start + 1, end):
        match = ITEM.fullmatch(lines[number])
        if lines[number].startswith("- ") and not match:
            raise ValueError(f"claim.md line {number + 1} is not a literal, "
                             "conditional, or review item")
        if match and match.group(1):
            literals.append(match.group(1))
        elif match and match.group(2):
            conditionals.append((match.group(2), match.group(3)))
        elif match:
            reviews.append(match.group(4))
    if not literals:
        raise ValueError("claim.md's list has no literal")
    return literals, conditionals, reviews, (start, end)


def phrase(text):
    """Case-insensitive; any run of spaces and hyphens matches any other;
    the whole phrase, not touching a word character or a hyphen."""
    words = [re.escape(word) for word in re.split(r"[\s-]+", text) if word]
    return re.compile(r"(?<![\w-])" + r"[\s-]+".join(words) + r"(?![\w-])",
                      re.I)


def surface_text(path, bounds=None):
    """A surface without its blockquote, emphasis, and code marks, BOUNDS'
    lines (claim.md's section) blanked, line numbers kept."""
    lines = path.read_text(encoding="utf-8").splitlines()
    if bounds:
        lines[bounds[0]:bounds[1]] = [""] * (bounds[1] - bounds[0])
    return re.sub(r"[*`]", "", "\n".join(
        re.sub(r"^[ \t]*(?:>[ \t]?)+", "", line) for line in lines))


def code_segments(text):
    """(line, text) of each fenced code line and each inline code span."""
    fenced = False
    for number, line in enumerate(text.splitlines(), 1):
        if line.lstrip().startswith(("```", "~~~")):
            fenced = not fenced
        elif fenced:
            yield number, line
        else:
            yield from ((number, span) for span in re.findall(r"`([^`]+)`",
                                                              line))


# ------------------------------------------------------------------ checks
def check_schema(context):
    data, out = context["data"], []
    if data is None:
        return [f"cannot read the ledger: {context['error']}"], ""

    def want(condition, where, what):
        if not condition:
            out.append(f"{where}: {what}")
        return bool(condition)

    def shape(value, kind, where):
        return want(isinstance(value, dict) and set(value) == set(
            KEYS[kind].split()), where, f"keys are not exactly {KEYS[kind]}")

    def commit(value):
        return isinstance(value, str) and COMMIT.fullmatch(value)

    def one_line(value):
        return isinstance(value, str) and value.strip() == value != "" and \
            not re.search(r"[|\x00-\x1f]", value)
    if not shape({key: value for key, value in data.items() if key != FURTHER}
                 if isinstance(data, dict) else data, "ledger", "ledger"):
        return out, ""
    further = data.get(FURTHER, [None])
    want(isinstance(further, list) and further, FURTHER,
         "is not a non-empty list of sets (with none, the key is left out)")
    want(data["schema"] == SCHEMA, "schema", f"is not {SCHEMA}")
    want(data["method_vocabulary"] == VOCABULARY, "method_vocabulary",
         "is not the fixed vocabulary")
    if shape(data["release"], "release", "release"):
        want(isinstance(data["release"]["name"], str) and
             RELEASE_NAME.fullmatch(data["release"]["name"]) is not None,
             "release", f"name is not {RELEASE!r} followed by the "
             "candidate's number")
        for key in ("candidate_tree_commit", "release_candidate_commit"):
            value = data["release"][key]
            want(value is None or commit(value), "release",
                 f"{key} is neither null nor a full commit")
    for kind, prefix, key in (("claim", "C", "claims"),
                              ("boundary", "U", "unproved_boundary")):
        rows = data[key] if isinstance(data[key], list) else []
        want(rows, key, "is not a non-empty list")
        for number, row in enumerate(rows, 1):
            name = f"{prefix}-{number:02d}"
            if not shape(row, kind, f"{key} {number}") or not want(
                    row["id"] == name, f"{key} {number}", f"id is not {name}"):
                continue
            terms = row["methods" if kind == "claim" else "coverage"]
            want(isinstance(terms, list) and terms and all(
                isinstance(term, str) for term in terms), name,
                "methods or coverage is not a non-empty list of terms")
            texts = [row["item"], row["note"]] if kind == "boundary" else [
                row["claim"], row["non_claim"]]
            if kind == "claim":
                want(isinstance(row["historical"], bool), name,
                     "historical is not true or false")
                evidence = row["evidence"] if want(isinstance(
                    row["evidence"], list), name, "evidence is not a list") \
                    else []
                for index, entry in enumerate(evidence, 1):
                    where = f"{name} evidence {index}"
                    if shape(entry, "evidence", where):
                        texts += [entry["path"], entry["note"]]
                        want(isinstance(entry["sha256"], str) and
                             SHA256.fullmatch(entry["sha256"]), where,
                             "sha256 is not 64 hex digits")
                        want(commit(entry["evidence_source_commit"]), where,
                             "evidence_source_commit is not a full commit")
            want(all(one_line(text) for text in texts), name,
                 "a text is not one line without '|'")
    try:
        want(data["review_items"] == forbidden_list(context["docs"])[2],
             "review_items", "are not claim.md's review items")
    except (OSError, ValueError) as error:
        out.append(f"claim.md's review items: {error}")
    return out, ""


def check_methods(context):
    out, data = [], context["data"]
    rows = [(row["id"], row["methods"], row["evidence"], VOCABULARY)
            for row in data["claims"]]
    rows += [(row["id"], row["coverage"], None, COVERAGE)
             for row in data["unproved_boundary"]]
    for name, methods, evidence, allowed in rows:
        for method in methods:
            if OVERCLAIM.search(method):
                out.append(f"{name}: {method!r} names an evidence term the "
                           "vocabulary excludes")
            elif method not in allowed:
                out.append(f"{name}: {method!r} is not in the vocabulary")
        if len(set(methods)) != len(methods):
            out.append(f"{name}: a method is repeated")
        if NOT_RUN in methods and (len(methods) > 1 or evidence):
            out.append(f"{name}: `not run` is exclusive: no other method and "
                       "no evidence")
        if evidence is not None and NOT_RUN not in methods and not evidence:
            out.append(f"{name}: a method other than `not run` needs evidence")
    return out, ""


def repository_file(repo, relative):
    """REPO/RELATIVE where it is a regular file of the repository REPO
    (resolved): no absolute or backslashed path, no empty, '.', or '..' part,
    and no symbolic link; else None."""
    path = repo / relative
    if relative.startswith("/") or "\\" in relative or any(
            part in ("", ".", "..") for part in relative.split("/")) \
            or path.is_symlink() or not path.is_file() or \
            not path.resolve().is_relative_to(repo):
        return None
    return path


def sitting_tool(repo, relative):
    """[a finding] where RELATIVE, a cited MANIFEST.sha256 of REPO, is a
    sitting's record (record=sitting in its bundle) that its source's own
    tool did not make: its bundle does not say tool_tree=source
    (tools/evidence.py, sitting_tool_tree()). The reading of a record's
    form, board_record(), takes any; a row cites only such a record."""
    bundle = repository_file(repo, relative[:-len("MANIFEST.sha256")] +
                             "mvp/bundle.txt")
    lines = bundle.read_text(encoding="utf-8", errors="replace").splitlines(
    ) if bundle else []
    return [SITTING_TOOL] if "record=sitting" in lines and \
        "tool_tree=source" not in lines else []


def check_evidence(context):
    repo, out, count, records = context["repo"].resolve(), [], 0, {}
    for row in context["data"]["claims"]:
        for index, entry in enumerate(row["evidence"], 1):
            where, relative = f"{row['id']} evidence {index}", entry["path"]
            path = repository_file(repo, relative)
            if path is None:
                out.append(f"{where}: {relative} is not a regular file in the "
                           "repository" + (" (cite a record by its "
                                           "MANIFEST.sha256)"
                                           if (repo / relative).is_dir()
                                           else ""))
                continue
            count += 1
            digest = file_sha(path)
            if digest != entry["sha256"]:
                out.append(f"{where}: {relative} has SHA-256 {digest}, not "
                           f"{entry['sha256']}")
            if path.name == "MANIFEST.sha256":
                if path.parent not in records:
                    records[path.parent] = evidence_tool().verify(
                        path.parent) + sitting_tool(repo, relative)
                out += [f"{where}: {relative}: {finding}"
                        for finding in records[path.parent]]
    return out, f"artifacts={count} records={len(records)}"


def marker_source(repo):
    """None where REPO has no marker at its root; else (marker, source
    commit, findings), the marker as MARKERS has it: the commit SNAPSHOT.txt
    or RELEASE.txt names when the marker is well formed and that commit is
    not one of REPO's own, and the findings otherwise. Both markers at once
    is a finding, with no marker and no commit."""
    present = [marker for marker in MARKERS
               if (pathlib.Path(repo) / marker[0]).is_file()]
    if not present:
        return None
    if len(present) > 1:
        return None, "", [f"{SNAPSHOT} and {RELEASE_TXT} are both at the "
                          "root, and a repository carries one marker"]
    name, schema, _, _, noun = marker = present[0]
    fields = {}
    for line in (pathlib.Path(repo) / name).read_text(
            encoding="utf-8").splitlines():
        key, equals, value = line.partition("=")
        if equals and key not in fields:
            fields[key] = value
    source = fields.get("source_commit", "")
    findings = [f"{name}: {finding}" for finding, wrong in (
        (f"schema is not {schema}", fields.get("schema") != schema),
        ("source_commit is not a full commit", not COMMIT.fullmatch(source)),
        ("source_repository is missing", not fields.get("source_repository")))
        if wrong]
    if not findings and git(repo, "cat-file", "-e", f"{source}^{{commit}}"
                            ).returncode == 0:
        findings.append(f"{name}: source_commit {source[:8]} is a commit "
                        f"of this repository, which is then no {noun} of it")
    return marker, source, findings


def check_commits(context):
    if context["git"]:
        raise Skip(context["git"])
    found = marker_source(context["repo"])
    if found is not None:
        marker, source, findings = found
        if findings:
            return findings, f"{marker[4]} marker" if marker else "markers"
        name, _, what, whose, _ = marker
        raise Skip(f"{what} {source[:8]}: the cited commits are {whose} "
                   f"({name})")
    data = context["data"]
    named = {entry["evidence_source_commit"] for row in data["claims"]
             for entry in row["evidence"]} | {
        data["release"]["candidate_tree_commit"],
        data["release"]["release_candidate_commit"]}
    shas = sorted(sha for sha in named if isinstance(sha, str) and
                  COMMIT.fullmatch(sha))
    answers = git(context["repo"], "cat-file", "--batch-check", stdin="".join(
        f"{sha}^{{commit}}\n" for sha in shas)).stdout.splitlines()
    out = [] if len(answers) == len(shas) else [
        f"git cat-file answered {len(answers)} of {len(shas)} names"]
    out += [f"{sha} is not a commit in the repository"
            for sha, answer in zip(shas, answers)
            if not answer.startswith(f"{sha} commit ")]
    return out, f"commits={len(shas)}"


def stale(path, rendered):
    """[finding] where PATH does not hold RENDERED: the first line that
    differs."""
    committed = path.read_text(encoding="utf-8") if path.is_file() else ""
    if committed == rendered:
        return []
    first = next((number for number, (left, right) in enumerate(zip(
        committed.splitlines(), rendered.splitlines()), 1) if left != right),
        min(committed.count("\n"), rendered.count("\n")) + 1)
    return [f"{path.name} differs from the rendered JSON from line "
            f"{first}; run tools/claim-ledger.py render"]


def check_rendering(context):
    return stale(context["docs"] / "claim-ledger.md",
                 render(context["data"])), ""


def check_release(context):
    """The release surfaces (claim.md, guide.md, ai-assistance.md) name the
    ledger's current candidate: each self-description sentence names its
    number, each surface holds the candidate's name, and, once the
    release-candidate commit is named, its first eight hex digits; no
    surface describes itself as another candidate's."""
    data, docs, out = context["data"], context["docs"], []
    name = data["release"]["name"]
    match = RELEASE_NAME.fullmatch(name) if isinstance(name, str) else None
    if match is None:
        raise Skip("the release's name is not well formed (schema)")
    number, commit = match.group(1), data["release"]["release_candidate_commit"]
    short = commit[:8] if isinstance(commit, str) and COMMIT.fullmatch(
        commit) else None
    for surface in ("claim.md", "guide.md", "ai-assistance.md"):
        # Sentences wrap: the text is read with its whitespace collapsed.
        text = " ".join((docs / surface).read_text(encoding="utf-8").split())
        described = SELF_DESCRIPTION.findall(text)
        if not described:
            out.append(f"{surface} has no sentence naming the candidate it "
                       "describes")
        out += [f"{surface} describes release candidate {other}, not "
                f"{number}" for other in described if other != number]
        if f"release candidate {number}" not in text:
            out.append(f"{surface} does not name release candidate {number}")
        if short and f"`{short}`" not in text and commit not in text:
            out.append(f"{surface} does not name the release-candidate "
                       f"commit {short}")
    return out, f"candidate={number} commit={short or 'not named yet'}"


def check_guide(context):
    guide, repo = context["docs"] / "guide.md", context["repo"]
    if not guide.is_file():
        raise Skip("no guide")
    help_text = subprocess.run([BASH, str(repo / "mvp" / "mvp"), "help"],
                               capture_output=True, text=True, check=False,
                               env=clean_environment())
    commands = set(re.findall(r"^\s*\./mvp ([a-z0-9][\w-]*)",
                              help_text.stdout, re.M))
    if help_text.returncode != 0 or not commands:
        return [f"mvp/mvp help exited {help_text.returncode} and listed "
                f"{len(commands)} commands"], ""
    used = [(number, match.group(1)) for number, code in code_segments(
        guide.read_text(encoding="utf-8"))
        for match in WRAPPER_COMMAND.finditer(code)]
    return [f"guide.md line {number}: ./mvp/mvp {command} is not a command "
            "`mvp/mvp help` lists" for number, command in used
            if command not in commands], f"commands={len(used)}"


def check_phrasing(context):
    literals, conditionals, reviews, bounds = forbidden_list(context["docs"])
    surfaces, out = sorted(context["docs"].glob("*.md")), []
    for path in surfaces:
        text = surface_text(path, bounds if path.name == "claim.md" else None)
        for literal in literals:
            out += [f"{path.name} line {line_of(text, match.start())}: "
                    f'"{literal}" outside claim.md\'s "Forbidden phrasings"'
                    for match in phrase(literal).finditer(text)]
        for name, condition in conditionals:
            match = phrase(name).search(text)
            if match and not phrase(condition).search(text):
                out.append(f"{path.name} line {line_of(text, match.start())}:"
                           f' "{name}" without "{condition}"')
    return out, (f"surfaces={len(surfaces)} literals={len(literals)} "
                 f"conditionals={len(conditionals)} review_items={len(reviews)}")


def check_privacy(context):
    results = context["repo"] / "mvp" / "results"
    files = [(path.name, path) for path in sorted(context["docs"].glob("*.md"))]
    files += [(str(path.relative_to(results)), path) for record in sorted(
        results.glob("*-rc")) for path in sorted(record.rglob("*"))
        if path.is_file()]
    out = []
    for name, path in files:
        text = path.read_text(encoding="utf-8", errors="replace")
        # The kind and the line only: a finding that quoted the match would
        # put the string into the log that reports it.
        out += [f"{name} line {line_of(text, match.start())}: {kind}"
                for kind, pattern in PRIVACY
                for match in pattern.finditer(text)]
    return out, f"files={len(files)}"


def check_headers(context):
    surfaces = sorted(context["docs"].glob("*.md"))
    return [f"{path.name} does not open with the SPDX and copyright lines"
            for path in surfaces if path.read_text(
                encoding="utf-8").splitlines()[:2] != HEADER], \
        f"surfaces={len(surfaces)}"


# ------------------------------------------------------- the second set
def candidate_texts(candidate):
    """(where, text) of each free text of the second set."""
    yield "candidate name", candidate["name"]
    yield "candidate scope", candidate["scope"]
    for row in candidate["claims"]:
        yield f"{row['id']} part", row["claim"]
        yield from ((f"{row['id']} evidence {index} note", entry["note"])
                    for index, entry in enumerate(row["evidence"], 1))
    for row in candidate["non_claims"]:
        yield f"{row['id']} sentence", row["sentence"]
        yield f"{row['id']} note", row["note"]


def rendering_name(candidate):
    """The set's table: its page's name, claim- made claim-ledger-."""
    return "claim-ledger-" + candidate["page"][len("claim-"):]


def candidate_sets(data):
    """[(label, place, set, the sets before it)]: the second set (label "",
    place 2), then each further set (place 3 on), labelled by its name's
    prefix where the name is well formed, else by its place (#3)."""
    further = data.get(FURTHER) if isinstance(data, dict) else None
    sets = [data.get("candidate") if isinstance(data, dict) else None,
            *(further if isinstance(further, list) else [])]
    out = []
    for place, candidate in enumerate(sets, 2):
        name = candidate.get("name") if isinstance(candidate, dict) else None
        name = CANDIDATE_NAME.fullmatch(name) if isinstance(name, str) \
            else None
        out.append(("" if place == 2 else name.group(1) if name else
                    f"#{place}", place, candidate, sets[:place - 2]))
    return out


def check_candidate_schema(context):
    """A candidate set's form: its keys, name, page, OpenSBI commit, and
    tree; its rows, with their IDs in order; and its texts, each one line
    and none naming a row of the first set or of another candidate's set;
    and neither its name nor its page an earlier set's (the sets are kept
    apart)."""
    candidate, out = context["set"], []

    def keys(value, kind, where):
        if isinstance(value, dict) and set(value) == set(KEYS[kind].split()):
            return True
        out.append(f"{where}: keys are not exactly {KEYS[kind]}")
        return False

    def matches(pattern, value):
        return isinstance(value, str) and pattern.fullmatch(value) is not None
    if not keys(candidate, "candidate", "candidate"):
        return out, ""
    name = CANDIDATE_NAME.fullmatch(candidate["name"]) if isinstance(
        candidate["name"], str) else None
    prefix, tree = name.group(1) if name else "M?", candidate["candidate_tree"]
    out += [f"candidate: {key} {what}" for key, wrong, what in (
        ("name", name is None, "is not 'M<number> candidate'"),
        ("page", not matches(CANDIDATE_PAGE, candidate["page"]),
         "is not a claim-<name>.md of docs/ other than the release's"),
        ("opensbi_commit", not matches(COMMIT, candidate["opensbi_commit"]),
         "is not a full commit"),
        ("candidate_tree", tree is not None and not matches(COMMIT, tree),
         "is neither null nor 40 hex digits"),
        ("claims", not (isinstance(candidate["claims"], list) and
                        candidate["claims"]), "is not a non-empty list"),
        ("non_claims", not (isinstance(candidate["non_claims"], list) and
                            candidate["non_claims"]),
         "is not a non-empty list")) if wrong]
    for key, kind, letter in (("claims", "candidate claim", "C"),
                              ("non_claims", "candidate non-claim", "N")):
        rows = candidate[key] if isinstance(candidate[key], list) else []
        for number, row in enumerate(rows, 1):
            where = f"candidate {key} {number}"
            wanted = f"{prefix}-{letter}{number:02d}"
            if not keys(row, kind, where):
                continue
            if row["id"] != wanted:
                out.append(f"{where}: id is not {wanted}")
            if letter == "N":
                continue
            if not (isinstance(row["methods"], list) and row["methods"] and
                    all(isinstance(term, str) for term in row["methods"])):
                out.append(f"{where}: methods is not a non-empty list of "
                           "terms")
            if not isinstance(row["evidence"], list):
                out.append(f"{where}: evidence is not a list")
                continue
            for index, entry in enumerate(row["evidence"], 1):
                if keys(entry, "candidate evidence",
                        f"{where} evidence {index}") and \
                        not matches(SHA256, entry["sha256"]):
                    out.append(f"{where} evidence {index}: sha256 is not 64 "
                               "hex digits")
    if out:
        return out, ""
    paths = [(f"{row['id']} evidence {index} path", entry["path"])
             for row in candidate["claims"]
             for index, entry in enumerate(row["evidence"], 1)]
    for where, text in [*candidate_texts(candidate), *paths]:
        if not (isinstance(text, str) and text.strip() == text != "" and
                not re.search(r"[|\x00-\x1f]", text)):
            out.append(f"{where} is not one line without '|'")
        elif not where.endswith(" path"):
            out += [f"{where} names {match.group(0)}, a row of MVP 1.0's set; "
                    "the sets are kept apart"
                    for match in RELEASE_ROW.finditer(text)]
            out += [f"{where} names {match.group(0)}, a row of another "
                    "candidate's set; the sets are kept apart"
                    for match in SET_ROW.finditer(text)
                    if match.group(1) != prefix]
    out += [f"candidate: {key} {candidate[key]} is an earlier set's; the "
            "sets are kept apart" for earlier in context.get("earlier", [])
            for key in ("name", "page") if isinstance(earlier, dict) and
            earlier.get(key) == candidate[key]]
    return out, (f"candidate={prefix} claims={len(candidate['claims'])} "
                 f"non_claims={len(candidate['non_claims'])}")


def board_rows(candidate):
    """The set's board rows: the claim rows whose methods include the
    release's diagnostic board run (B-11). The others are the clause's."""
    return [row for row in candidate["claims"] if BOARD_RUN in row["methods"]]


def milestone(candidate):
    """The number of a set's milestone, from its name (M16 candidate: 16);
    0 where it has no such name, as no set past its schema check has."""
    name = candidate.get("name") if isinstance(candidate, dict) else None
    name = CANDIDATE_NAME.fullmatch(name) if isinstance(name, str) else None
    return int(name.group(1)[1:]) if name else 0


def candidate_methods(candidate):
    """The methods of a set's rows: CANDIDATE_METHODS, and from M16's set on
    the proof about the abstract model (planning/mvp-m16-design.md, 4.18)."""
    return CANDIDATE_METHODS + [PROOF] * (milestone(candidate) >= FROM_M16)


def check_candidate_methods(context):
    """The methods that the plan's "Claim text" names, from M16's set on
    with the proof about the abstract model (candidate_methods()), and a
    board row's diagnostic board run, and no other (no proof in a set
    before M16's, never `not run`); none repeated; evidence for every row;
    and every board row after every clause row, so that the page is cut by
    method."""
    out, board = [], None
    allowed = candidate_methods(context["set"])
    for row in context["set"]["claims"]:
        if BOARD_RUN in row["methods"]:
            board = board or row
        elif board:
            out.append(f"{board['id']}: a board row before the clause row "
                       f"{row['id']}")
        name, methods = row["id"], row["methods"]
        for method in methods:
            if OVERCLAIM.search(method):
                out.append(f"{name}: {method!r} names an evidence term the "
                           "vocabulary excludes")
            elif method not in allowed:
                out.append(f"{name}: {method!r} is not a method of the "
                           "candidate's rows "
                           f"({', '.join(allowed)})")
        if len(set(methods)) != len(methods):
            out.append(f"{name}: a method is repeated")
        if not row["evidence"]:
            out.append(f"{name}: a claim of the candidate needs evidence")
    return out, ""


def record_trees(manifest):
    """The candidate_tree= values of the rc.txt beside a gates' record's
    MANIFEST.sha256."""
    return [line.partition("=")[2] for line in manifest.with_name(
        "rc.txt").read_text(encoding="utf-8", errors="replace").splitlines()
        if line.startswith("candidate_tree=")]


def board_record(repo, relative):
    """Whether RELATIVE is a board record's MANIFEST.sha256: its directory
    holds mvp/bundle.txt with the evidence tool's schema and kind=board, as
    tools/evidence.py writes a board record."""
    if not relative.endswith("/MANIFEST.sha256"):
        return False
    bundle = repository_file(repo, relative[:-len("MANIFEST.sha256")] +
                             "mvp/bundle.txt")
    lines = bundle.read_text(encoding="utf-8", errors="replace").splitlines(
    ) if bundle else []
    return f"schema={evidence_tool().SCHEMA}" in lines and \
        "kind=board" in lines


def gates_record(repo, path):
    """The gates' record that PATH, a file of the repository REPO, lies in:
    the nearest directory above it, below REPO, that holds MANIFEST.sha256
    and rc.txt; else None."""
    for directory in path.parents:
        if directory == repo or not directory.is_relative_to(repo):
            return None
        if (directory / "MANIFEST.sha256").is_file() and \
                (directory / "rc.txt").is_file():
            return directory
    return None


def check_candidate_evidence(context):
    """The release's evidence rules over the set's rows; a board row cites a
    board record, and no clause row cites one (the clause is about
    emulation); and a cited gates' record (a MANIFEST.sha256 beside an
    rc.txt), or a cited file inside one, only once the set names its tree,
    which the record's rc.txt names on its one candidate_tree= line; a
    file inside one is held to its record, which must verify, as a cited
    MANIFEST.sha256 is."""
    candidate, repo = context["set"], context["repo"].resolve()
    out, detail = check_evidence({"repo": repo,
                                  "data": {"claims": candidate["claims"]}})
    tree, verified = candidate["candidate_tree"], {}
    for row in candidate["claims"]:
        cited = any(board_record(repo, entry["path"])
                    for entry in row["evidence"])
        if BOARD_RUN in row["methods"] and not cited:
            out.append(f"{row['id']}: a board row cites no board record")
        elif BOARD_RUN not in row["methods"] and cited:
            out.append(f"{row['id']}: a row without the board method cites "
                       "a board record")
        for index, entry in enumerate(row["evidence"], 1):
            where = f"{row['id']} evidence {index}"
            path = repository_file(repo, entry["path"])
            record = gates_record(repo, path) if path else None
            if record is None:
                continue
            manifest = record / "MANIFEST.sha256"
            if path != manifest:
                if record not in verified:
                    verified[record] = evidence_tool().verify(record)
                out += [f"{where}: {entry['path']} lies in the gates' record "
                        f"{record.relative_to(repo)}: {finding}"
                        for finding in verified[record]]
            named = record_trees(manifest)
            if tree is None:
                out.append(f"{where}: cites a gates' record while the set "
                           "names no candidate tree")
            elif len(named) != 1:
                out.append(f"{where}: the record's rc.txt holds {len(named)} "
                           "candidate_tree= lines, not one")
            elif named[0] != tree:
                out.append(f"{where}: the record's rc.txt names the tree "
                           f"{named[0][:8]}, not the set's candidate tree "
                           f"{tree[:8]}")
    return out, detail


def not_found(repo, finding):
    """([FINDING], "") where the candidate's tree is not found in a full
    clone. In a shallow clone the commit that has it may be absent, and a
    check does not fail for how the repository was cloned: it skips."""
    if git(repo, "rev-parse", "--is-shallow-repository").stdout.strip() == \
            "true":
        raise Skip(SHALLOW)
    return [finding], ""


def check_candidate_tree(context):
    """The candidate's tree: null until the gates have passed at it, then a
    tree of this repository that a commit on this line (HEAD and its
    ancestors) has as its root tree, the nearest such commit named. The
    responsible human's sign-off rewrites a range's commits and keeps their
    trees, so the set names a tree. Skipped as the commits check is, but
    never for a marker: RELEASE.txt speaks for the release's rows alone.
    Skipped too in a shallow clone where the tree is not found (not_found);
    found, it passes there as anywhere."""
    if context["git"]:
        raise Skip(context["git"])
    tree = context["set"]["candidate_tree"]
    repo = context["repo"]
    if tree is None:
        return [], "tree=none (not named yet)"
    if git(repo, "cat-file", "-t", tree).stdout.strip() != "tree":
        return not_found(repo, f"candidate_tree {tree[:8]} is not a tree in "
                         "the repository")
    # Commit: [tree, parents...], HEAD first; then a walk by parents, so
    # that the first commit found is the nearest.
    graph = {fields[0]: fields[1:] for fields in (
        line.split() for line in git(repo, "log", "--format=%H %T %P",
                                     "HEAD").stdout.splitlines()) if fields}
    order = list(graph)[:1]
    seen = set(order)
    for commit in order:
        if graph[commit][0] == tree:
            return [], f"tree={tree[:8]} commit={commit[:8]}"
        for parent in graph[commit][1:]:
            if parent in graph and parent not in seen:
                seen.add(parent)
                order.append(parent)
    return not_found(repo, f"candidate_tree {tree[:8]} is the tree of no "
                     "commit on this line (HEAD and its ancestors)")


def check_candidate_firmware(context):
    """The set's OpenSBI commit is the firmware build's: the one
    MVP_FIRMWARE_COMMIT line of mvp/firmware/pins.mk."""
    commit = context["set"]["opensbi_commit"]
    pins = context["repo"] / PINS
    pinned = FIRMWARE_COMMIT.findall(pins.read_text(encoding="utf-8")) \
        if pins.is_file() else []
    if len(pinned) != 1:
        return [f"{PINS} holds {len(pinned)} MVP_FIRMWARE_COMMIT lines, not "
                "one"], ""
    if pinned[0] != commit:
        return [f"opensbi_commit {commit} is not {PINS}'s "
                f"MVP_FIRMWARE_COMMIT {pinned[0]}"], ""
    return [], f"commit={commit[:8]}"


def check_candidate_rendering(context):
    name = rendering_name(context["set"])
    return stale(context["docs"] / name, render_candidate(
        context["set"], context["place"])), name


def blockquotes(text):
    """The blockquotes outside fenced code, each its text with its
    whitespace collapsed, and the numbers of the lines that continue one
    without '>': a blockquote ends at a blank line or at the end."""
    quotes, lazy, current, fenced = [], [], None, False
    for number, line in enumerate(text.splitlines(), 1):
        if not fenced and re.match(r" {0,3}>", line):
            if current is None:
                current = []
                quotes.append(current)
            current.append(re.sub(r"^ {0,3}> ?", "", line))
            continue
        if current is not None and line.strip():
            lazy.append(number)
        current = None
        if line.lstrip().startswith(("```", "~~~")):
            fenced = not fenced
    return [" ".join(" ".join(lines).split()) for lines in quotes], lazy


def parting(rows, page):
    """Where the rows' text and the page's part: the first word that
    differs."""
    left, right = rows.split(" "), page.split(" ")
    number = next((number for number, (one, other) in enumerate(zip(
        left, right)) if one != other), min(len(left), len(right)))

    def word(words):
        return repr(words[number]) if number < len(words) else "no more words"
    return (f"from word {number + 1} (the page has {word(right)}, the rows "
            f"{word(left)})")


def check_candidate_page(context):
    """The set's page: a regular file of docs/ with exactly two blockquotes
    outside fenced code, the clause and then the limit, each ended by a
    blank line or the end. The claim rows' parts, joined by one space, are
    the clause, each ending at a mark of punctuation; the non-claim rows'
    sentences, joined by one space, are the limit, each one sentence. With
    board rows (B-11), three: the clause rows' parts, the board rows' parts
    (the page's paragraph about the board), and the limit, one of whose
    sentences says that the board's evidence is diagnostic and not hardware
    validation, and each of whose sentences that names the emulator starts
    "Under emulation,". Once the set names its tree, the page names it, by
    its first eight hex digits in backticks or in full."""
    candidate = context["set"]
    page = context["docs"] / candidate["page"]
    if page.is_symlink() or not page.is_file():
        return [f"{page.name} is not a regular file in docs/"], ""
    text = page.read_text(encoding="utf-8")
    quotes, lazy = blockquotes(text)
    out = [f"{page.name} line {number} continues a blockquote without '>'"
           for number in lazy]
    board = [row["claim"] for row in board_rows(candidate)]
    parts = [row["claim"] for row in candidate["claims"]
             if BOARD_RUN not in row["methods"]]
    sentences = [row["sentence"] for row in candidate["non_claims"]]
    wanted = [(parts, "the claim rows' parts are not the page's clause")] + [
        (board, "the board rows' parts are not the page's board paragraph")
    ] * bool(board) + [(sentences, "the non-claim rows' sentences are not "
                        "the page's limit")]
    if len(quotes) != len(wanted):
        out.append(f"{page.name} has {len(quotes)} blockquotes, " + (
            "not three (the clause, the board's paragraph, then the limit)"
            if board else "not two (the clause, then the limit)"))
    else:
        out += [f"{what}, {parting(' '.join(rows), quote)}" for (rows, what),
                quote in zip(wanted, quotes) if " ".join(rows) != quote]
    if board and not any("diagnostic" in sentence and
                         "not hardware validation" in sentence
                         for sentence in sentences):
        out.append("the limit has no sentence that the board's evidence is "
                   "diagnostic and not hardware validation")
    out += [f"{row['id']} names the emulator without 'Under emulation,'"
            for row in candidate["non_claims"] if board and "the emulator"
            in row["sentence"] and not row["sentence"].startswith(
                "Under emulation,")]
    out += [f"{row['id']}'s part does not end at a mark of punctuation "
            "(. , ; :)" for row in candidate["claims"]
            if not row["claim"].endswith((".", ",", ";", ":"))]
    out += [f"{row['id']} is not one sentence of the limit"
            for row in candidate["non_claims"]
            if not re.fullmatch(r"[A-Z0-9].*\.", row["sentence"]) or
            re.search(r"[.!?] [A-Z0-9]", row["sentence"])]
    tree = candidate["candidate_tree"]
    if tree and f"`{tree[:8]}`" not in text and tree not in text:
        out.append(f"{page.name} does not name the candidate tree {tree[:8]}")
    return out, (f"page={page.name} parts={len(parts)} "
                 f"sentences={len(sentences)}" + (f" board={len(board)}"
                                                  if board else ""))


def check_candidate_words(context):
    """The plan's three words, never used of a candidate's claim: not on
    the set's page, not in its table, and not in any text of the set."""
    candidate, docs, out = context["set"], context["docs"], []
    why = "is not used of a candidate's claim"
    for name in (candidate["page"], rendering_name(candidate)):
        path = docs / name
        text = path.read_text(encoding="utf-8") if path.is_file() else ""
        out += [f"{name} line {line_of(text, match.start())}: "
                f"{match.group(0)!r} {why}" for match in WORD.finditer(text)]
    out += [f"{where}: {match.group(0)!r} {why}"
            for where, text in candidate_texts(candidate)
            for match in WORD.finditer(text)]
    return out, f"words={len(WORDS)}"


def io_totals(text):
    """The totals of the counts' record TEXT that tests/check-io.py counts
    writes, a match of COUNTS_LAST, where its first line is its head and
    its last ends PASS; else None."""
    lines = text.splitlines()
    return COUNTS_LAST.fullmatch(lines[-1]) if lines[:1] == [COUNTS_HEAD] \
        else None


def io_units(text):
    """Each total's units in that record: {total: (its unit lines of that
    kind, the words that name them)}."""
    heads = [line.split()[:2] for line in text.splitlines()]
    return {name: (heads.count(["unit", name]),
                   f"its {heads.count(['unit', name])} unit lines")
            for name in COUNT_KINDS.values()}


def io_read(context, record, text, where):
    """Before M16's set: the counts' record TEXT at WHERE, which
    tests/check-io.py counts writes, held to its head, a last line that
    ends PASS, and as many unit lines of each kind as its total. (Its
    totals or None, the findings, the detail's words.)"""
    del context, record
    totals = io_totals(text)
    if not totals:
        return None, [f"{where} is not a counts' record that passed"], ""
    totals = dict(zip(COUNT_KINDS.values(), totals.groups()))
    return totals, [f"{where}: its {name} total {totals[name]} is not "
                    f"{words}" for name, (units, words) in io_units(
                        text).items() if units != int(totals[name])], ""


class Underived(Exception):
    """Why a line of M16's counts' record cannot be derived."""


def strict_json(data):
    """DATA (bytes) as JSON, read as the judge reads it
    (tests/check-remap.py's read_json()): UTF-8, no key twice in an object,
    and no NaN or infinity."""
    def pairs(items):
        if len({key for key, _ in items}) != len(items):
            raise ValueError("a key twice in an object")
        return dict(items)

    def constant(word):
        raise ValueError(f"a non-finite number: {word}")
    return json.loads(data.decode("utf-8"), object_pairs_hook=pairs,
                      parse_constant=constant)


def git_blob(repo, tree, path):
    """PATH's bytes in TREE, a tree of the repository REPO, as git reads
    them; None where the tree has no such file."""
    result = subprocess.run([GIT, "-C", str(repo), "cat-file", "blob",
                             f"{tree}:{path}"], capture_output=True,
                            check=False,
                            env=clean_environment(GIT_OPTIONAL_LOCKS="0"))
    return result.stdout if result.returncode == 0 else None


def remap_lines(context, record, given):
    """M16's counts' record as tests/check-remap.py counts writes it for
    the set's candidate tree and the runs that the gates' record RECORD
    holds, derived as tools/evidence.py's remap_counts() derives it for the
    bundle (its rules mirrored here, that file not imported); else
    Underived. Its head: the schema, the SHA-256 of the test declaration
    and of the list of cases as the candidate's tree holds them (read by
    git), and of the record's expectation. Then a changes line for each of
    the form's own runs, in order, with the expectation's number of
    changes; for each case of the list in its order, for each of its pairs,
    a failure line for each test, each followed by a paired line for each
    of the pair's controls; each of those lines naming its run's one
    attempt that passed in its suite's attempts.tsv (gcc's, for a test
    row's run) and the SHA-256 of that attempt's judge's record, which is
    there, listed with that digest in the record's MANIFEST.sha256, and
    ends in a line that begins BE_MVP_REMAP: PASS. Last, both totals.
    Where git cannot run, the lines that the record alone gives, from GIVEN
    (the record's lines): the tree's two digests held to their form, and
    each failure or paired line before the last line to its own run (a
    failure line's, its test's), a line whose run cannot be derived the
    reason, in angle brackets."""
    form, repo = REMAP_FORM, context["repo"].resolve()
    tree, tables = context["set"].get("candidate_tree"), {}
    listed = {match.group(2): match.group(1) for match in (
        re.fullmatch(r"([0-9a-f]{64})  (\S.*)", line) for line in (
            record / "MANIFEST.sha256").read_text(
                encoding="utf-8", errors="replace").splitlines()) if match}

    def held(name):
        path = record / name
        return path.read_bytes() if path.is_file() and \
            not path.is_symlink() else None

    def named(suite, toolchain, run):
        """'STEM SHA' of TOOLCHAIN/RUN's one attempt that passed in SUITE."""
        if not re.fullmatch(RUN_NAME, run):
            raise Underived(f"{run!r} is no run's name")
        if suite not in tables:
            rows = (held(f"{suite}/attempts.tsv") or b"").decode(
                "utf-8", "replace").splitlines()
            head = rows[0].split("\t") if rows else []
            if not {"toolchain", "run", "attempt", "verdict"} <= set(head):
                raise Underived(f"{suite}/attempts.tsv is missing, or lacks "
                                "a column toolchain, run, attempt, or "
                                "verdict")
            tables[suite] = [dict(zip(head, row.split("\t")))
                             for row in rows[1:]]
        passed = [row["attempt"] for row in tables[suite] if (
            row.get("toolchain"), row.get("run"), row.get("verdict")) == (
                toolchain, run, "PASS") and re.fullmatch(
                    r"[0-9]+", row.get("attempt", ""))]
        if len(passed) != 1:
            raise Underived(f"the run {toolchain}/{run} has {len(passed)} "
                            f"attempts that passed in {suite}/attempts.tsv, "
                            "where one is wanted")
        stem = f"{toolchain}-{run}.{passed[0]}"
        name = f"{suite}/{stem}.remap.txt"
        data = held(name)
        if data is None:
            raise Underived(f"{name} is missing")
        digest = hashlib.sha256(data).hexdigest()
        if listed.get(name) != digest:
            raise Underived(f"{name} is not listed with its SHA-256 in the "
                            "record's MANIFEST.sha256")
        if not data.endswith(b"\n") or not data.splitlines()[-1].startswith(
                b"BE_MVP_REMAP: PASS "):
            raise Underived(f"{name}: its last line does not begin "
                            "BE_MVP_REMAP: PASS")
        return f"{stem} {digest}"
    expect = held(form["expect"])
    if expect is None:
        raise Underived(f"{form['expect']} is missing")
    try:
        changes = len(strict_json(expect)["protocol"]["changes"])
    except (AttributeError, KeyError, TypeError, ValueError) as error:
        raise Underived(f"{form['expect']} is no expectation whose protocol "
                        f"lists its changes ({error!r})") from None
    if tree is None:
        raise Underived("the set names no candidate tree, from which the "
                        "record's lines are derived")
    inputs = None
    if not context.get("git"):
        if git(repo, "cat-file", "-t", tree).stdout.strip() != "tree":
            # Skipped in a shallow clone, as the tree check is.
            raise Underived(not_found(repo, f"candidate_tree {tree[:8]} is "
                                      "not a tree in the repository")[0][0])
        inputs = {name: git_blob(repo, tree, path)
                  for name, path in form["inputs"]}
        for name, path in form["inputs"]:
            if inputs[name] is None:
                raise Underived(f"the candidate's tree {tree[:8]} has no "
                                f"{path}")
    lines = [f"schema={form['schema']}"]
    for name, path in form["inputs"]:
        mine = (given[len(lines):] or [""])[0]
        lines.append(
            f"{name}_sha256={hashlib.sha256(inputs[name]).hexdigest()}"
            if inputs else mine if re.fullmatch(
                rf"{name}_sha256=[0-9a-f]{{64}}", mine) else
            f"{name}_sha256=<the SHA-256 of {path} in the candidate's tree>")
    lines.append(f"expect_sha256={hashlib.sha256(expect).hexdigest()}")
    lines += [f"changes {changes} "
              f"{named(form['suites'][0], toolchain, 'remap-' + machine)}"
              for toolchain, machine in form["own"]]
    suite = form["suites"][1]
    if inputs:
        try:
            for case in strict_json(inputs["cases"])["cases"]:
                for pair in case.get("pairs", []):
                    for test in pair["tests"]:
                        lines += [f"failure {case['case']} {test} "
                                  f"{named(suite, 'gcc', test)}"] + [
                            f"paired {case['case']} {test} "
                            f"{named(suite, 'gcc', control)}"
                            for control in pair["controls"]]
        except (AttributeError, KeyError, TypeError, ValueError) as error:
            raise Underived(f"the candidate's tree's {form['inputs'][1][1]} "
                            f"is no list of cases ({error!r})") from None
    else:
        # Each line held to its own run, so that what a line names that
        # cannot be derived is found at that line.
        for line in given[len(lines):-1]:
            match = re.fullmatch(rf"(failure|paired) (\S+) (\S+) "
                                 rf"gcc-({RUN_NAME})\.[0-9]+ [0-9a-f]{{64}}",
                                 line)
            word, case, test, run = match.groups() if match else [None] * 4
            try:
                lines.append(
                    f"{word} {case} {test} {named(suite, 'gcc', run)}"
                    if match and (word == "paired" or test == run) else
                    "<a failure or paired line of a test row's attempt that "
                    "passed>")
            except Underived as why:
                lines.append(f"<{why}>")
    failures = sum(line.startswith("failure ") for line in lines)
    lines.append(f"BE_MVP_REMAP_COUNTS: changes={changes * len(form['own'])} "
                 f"failures={failures}")
    return lines


def remap_read(context, record, text, where):
    """From M16's set on: the counts' record TEXT at WHERE held to the
    lines that remap_lines() derives, one by one, the first that differs
    named as tools/evidence.py names it, and to the newline after its last;
    its totals, the derived last line's. (Its totals or None, the findings,
    the detail's words.)"""
    given = text.split("\n")
    ended = given[-1] == ""
    given = given[:-1] if ended else given
    try:
        lines = remap_lines(context, record, given)
    except Underived as why:
        return None, [f"{where}: {why}"], ""
    source = "the gates' record gives" if context.get("git") else \
        "the candidate's tree and the gates' record give"
    for number, (got, want) in enumerate(zip(
            given + [None] * (len(lines) - len(given)),
            lines + [None] * (len(given) - len(lines))), 1):
        if got != want:
            return None, [f"{where}: its line {number} is "
                          f"{'no line' if got is None else repr(got)}, where "
                          f"{source} "
                          f"{'no line' if want is None else repr(want)}"], ""
    if not ended:
        return None, [f"{where}: its last line has no newline at its end"], ""
    return dict(re.findall(r"(\w+)=([0-9]+)", lines[-1])), [], \
        " inputs=unchecked (no git)" if context.get("git") else ""


def restart_units(console, prefixes, stopped):
    """M18's units in one attempt's CONSOLE (its text, read as the judge
    reads it), found again as tests/check-restart.py's counted_units()
    finds them: (units, findings), each unit (word, VS domain, run, fields),
    each VS domain's lines told by its prefix in PREFIXES, its run counted
    by hart 0's DOMAIN_RESTARTED lines, each line numbered as the judge
    numbers it. p, a restart whose new run's guest printed its init's first
    line, and none, one whose new run printed none; k, an audit line
    answered DENIED, paired in its requester's run with that guest's DONE
    lines answered DENIED, of the same FID; j, a notification made
    pending, the audit line of a notify that succeeded or a notice's
    receipt, taken where its receiver's run's FID 5 then returned each of
    its bits; where STOPPED, n, the one stop, and m, the restarting VS
    domain's fill lines in its earlier run, and no p or none."""
    form, lines = RESTART_FORM, RESTART_LINES
    run, units, findings, stops, fills = {}, [], [], [], []
    waiting, refused, answers, pending = {}, {}, {}, {}

    def took(key, bits, number):
        for unit in pending.get(key, []):
            unit["left"] &= ~bits
            if not unit["left"] and unit["taken"] == "-":
                unit["taken"] = str(number)
    for number, raw in enumerate(console.split("\n"), 1):
        line = raw.rstrip("\r")
        restarted = lines["restarted"].fullmatch(line)
        mgmt = lines["mgmt"].fullmatch(line)
        notice = lines["notice"].fullmatch(line)
        stop = lines["stop"].fullmatch(line)
        if restarted:
            domain = int(restarted[1])
            if domain in waiting:
                units.append(("none", domain, *waiting[domain]))
            run[domain] = int(restarted[2])
            waiting[domain] = (run[domain], f"restarted={number}")
        elif mgmt and int(mgmt[8]) == form["denied"]:
            refused.setdefault((int(mgmt[1]), int(mgmt[2])), []).append(
                (mgmt[3], mgmt[4], mgmt[5], number))
        elif mgmt and mgmt[4] == "notify" and mgmt[8] == "0":
            unit = {"from": mgmt[1], "run": mgmt[2], "to": mgmt[5],
                    "at": mgmt[6], "bits": int(mgmt[7], 16), "how":
                    "notify", "audit": number, "taken": "-"}
            unit["left"] = unit["bits"]
            pending.setdefault((int(mgmt[5]), int(mgmt[6])), []).append(unit)
        elif notice and notice[6] == "pending":
            unit = {"from": notice[3], "run": notice[4], "to": notice[1],
                    "at": notice[2], "bits": int(notice[5], 16), "how":
                    "notice", "audit": number, "taken": "-"}
            unit["left"] = unit["bits"]
            pending.setdefault((int(notice[1]), int(notice[2])), []).append(
                unit)
        elif stop:
            stops.append(int(stop[1]))
        for domain, prefix in enumerate(prefixes):
            if not line.startswith(prefix):
                continue
            text, now = line[len(prefix):], run.get(domain, 1)
            done = lines["done"].fullmatch(text)
            take = lines["take"].fullmatch(text)
            filled = lines["fill"].fullmatch(text)
            if lines["entry"].fullmatch(text) and domain in waiting:
                new, restarted_at = waiting.pop(domain)
                units.append(("p", domain, new,
                              f"{restarted_at} entry={number}"))
            elif filled:
                fills.append((domain, now, filled[1].replace("=", ":"),
                              int(filled[2]), number))
            elif done and int(done[3]) == form["denied"]:
                answers.setdefault((domain, now), []).append(
                    (int(done[2]), number))
            elif done and done[2] == "5" and done[3] == "0":
                took((domain, now), int(done[4], 16), number)
            elif take and take[4] == "0":
                took((domain, now), int(take[5], 16), number)
    units += [("none", domain, new, at) for domain, (new, at) in
              waiting.items()]
    for key in sorted(set(refused) | set(answers)):
        audits, accounts = refused.get(key, []), answers.get(key, [])
        for (seq, fid, target, audit), (number, account) in zip(audits,
                                                                accounts):
            if form["functions"].get(fid) != number:
                findings.append(f"k: VS domain {key[0]}'s run {key[1]}: "
                                f"the audit line {audit} ({fid}) and its "
                                f"account {account} (FID {number}) differ")
            units.append(("k", key[0], key[1], f"seq={seq} fid={fid} "
                          f"target={target} audit={audit} "
                          f"account={account}"))
        if len(audits) != len(accounts):
            findings.append(f"k: VS domain {key[0]}'s run {key[1]} has "
                            f"{len(audits)} refused audit lines and "
                            f"{len(accounts)} DENIED accounts")
    units += [("j", int(unit["from"]), int(unit["run"]),
               f"to={unit['to']} target_run={unit['at']} bits=0x"
               f"{unit['bits']:x} how={unit['how']} audit={unit['audit']} "
               f"taken={unit['taken']}") for unit in sorted((
                   unit for key in pending for unit in pending[key]),
                   key=lambda unit: unit["audit"])]
    if not stopped:
        return units, findings + ["a stop's DETAIL line in a row "
                                  "without STOP"] * bool(stops)
    if len(stops) != 1:
        return units, findings + [f"{len(stops)} stops' DETAIL lines"]
    domain = stops[0]
    earlier = run.get(domain, 1)
    words = [(where, count, number) for owner, at, where, count, number
             in fills if (owner, at) == (domain, earlier)]
    return [unit for unit in units if unit[0] not in ("p", "none")] + [
        ("n", domain, earlier + 1, "")] + [
            ("m", domain, earlier, f"words={count} where={where} "
             f"line={number}") for where, count, number in words], \
        findings + ["m: no fill line of the earlier run"] * (not words)


def restart_lines(context, record, given):
    """M18's counts' record as tests/check-restart.py counts writes it for
    the set's candidate tree and the runs that the gates' record RECORD
    holds (its rules, counts_record(), counted_units(), and n_fields(),
    mirrored here, that file not imported); else Underived. Its head: the
    schema, the SHA-256 of the test declaration and of the list of cases as
    the candidate's tree holds them (read by git), and of the record's
    expectation, then the counter's rule. Then the plan of runs: restart's
    own runs, the form's, which the ordinary suite's summary must name
    alone among its runs named restart-, then each declared row's run on
    each of its machines, rows in the declaration's order (each run that
    the test suite's summary names must be one); each run that the rule
    leaves out an apart line, with its reasons (case-16, a switch other
    than STOP, and its attempt's boundary off) and its switches; every
    other run's unit lines (restart_units()), each naming the run's attempt
    that its suite's summary names, which must have passed there and in
    its attempts.tsv, its console being its capture, and the SHA-256 of
    its judge's record, listed with it in the record's MANIFEST.sha256 and
    ending in the form's passing line; an n line also with its image, the
    attempt's and the record's images.sha256's (a digest there), and its
    row's log reference in the record, its pin beside it, the reference
    that judged the attempt (its result.json's), made of that image's
    build by images.sha256, its VS domain's ranges its Image and its tree,
    its row's window witness the placed one. Before a run is set apart or
    counted, its attempt's boundary in attempts.tsv (boundary and
    pmp_mode), its boundary record, and the run's declared boundary (an own
    run's by the form; a row's, off where its name ends -off) agree. Last,
    the totals. Where git cannot run, the lines that the record alone
    gives, from GIVEN (the record's lines): the tree's two digests held to
    their form; the rows' runs, each that an apart line of the record
    names, apart where its line's reasons and switches and its attempt bear
    it out, and each other one that the test suite's summary names, in the
    order of the record's lines, a STOP row where its console holds a
    stop's DETAIL line, its row's name its run's less a machine's suffix
    where the record holds that name's reference; the window and a row's
    declared boundary not held."""
    form, repo = RESTART_FORM, context["repo"].resolve()
    tree, root, tables = context["set"].get("candidate_tree"), \
        record.resolve(), {}
    columns = ("toolchain", "run", "attempt", "verdict", "capture_sha256",
               "elf", "elf_sha256", "boundary", "pmp_mode")

    def held(name):
        path = record / name
        return path.read_bytes() if path.is_file() and \
            not path.is_symlink() and path.resolve().is_relative_to(root) \
            else None

    def text(name, errors="strict"):
        """NAME's text, read as the judge reads it (universal newlines)."""
        data = held(name)
        if data is None:
            raise Underived(f"{name} is missing")
        try:
            return data.decode("utf-8", errors).replace(
                "\r\n", "\n").replace("\r", "\n")
        except UnicodeDecodeError as error:
            raise Underived(f"{name} is not UTF-8 ({error})") from None

    def digests(name):
        return {match.group(2): match.group(1) for match in (
            re.fullmatch(r"([0-9a-f]{64})  (\S.*)", line)
            for line in text(name, "replace").splitlines()) if match}

    def summary(suite):
        """{(toolchain, run): (verdict, attempts)} of SUITE's summary.txt,
        as tests/check-io.py's suite_runs() reads it."""
        said = text(f"{suite}/summary.txt")
        found = RESTART_LINES["suite"].findall(said)
        runs = {(chain, run): (verdict, attempts)
                for chain, run, verdict, attempts in found}
        if len(runs) != len(found) or not re.fullmatch(
                rf"BE_MVP_QEMU: PASS runs={len(found)} attempts=\d+ "
                rf"refused=\d+", (said.splitlines() or [""])[-1]):
            raise Underived(f"{suite}/summary.txt names a run twice, or does "
                            f"not end in its PASS line over its {len(found)} "
                            "runs")
        return runs

    def attempt(suite, chain, name, number):
        """The one row of SUITE's attempts.tsv of CHAIN/NAME's attempt
        NUMBER, else {}."""
        if suite not in tables:
            rows = text(f"{suite}/attempts.tsv").splitlines()
            head = rows[0].split("\t") if rows else []
            if not set(columns) <= set(head):
                raise Underived(f"{suite}/attempts.tsv is missing a column "
                                f"of {', '.join(columns)}")
            tables[suite] = [dict(zip(head, row.split("\t")))
                             for row in rows[1:]]
        found = [row for row in tables[suite] if (
            row.get("toolchain"), row.get("run"), row.get("attempt")) == (
                chain, name, number)]
        return found[0] if len(found) == 1 else {}

    def n_fields(row, domain, elf, now, judged):
        """An n line's fields: the attempt's image, and its row's log
        reference, the one that judged it (its capture check's JUDGED
        result.json), with VS DOMAIN's ranges."""
        place = f"{form['references']}/{row['name']}"
        data = held(f"{place}.json")
        if data is None:
            raise Underived(f"{place}.json is missing")
        digest = hashlib.sha256(data).hexdigest()
        if held(f"{place}.sha256") != \
                f"{digest}  {row['name']}.json\n".encode():
            raise Underived(f"{place}.sha256 is not the pin of {place}.json")
        try:
            reference = strict_json(held(judged) or b"")["log"]["reference"]
        except (AttributeError, KeyError, TypeError, ValueError,
                RecursionError):
            reference = None
        if reference != digest:
            raise Underived(f"{judged}: its log reference ({reference}) is "
                            f"not {place}.json's")
        if inputs and row.get("oracle", {}).get("window") != "placed":
            raise Underived(f"{row['name']}: a stopped row whose window "
                            "witness is not the placed one")
        beside = pathlib.PurePosixPath(elf).parent
        made = [images.get(str(beside / name)) for name in (
            "be-mvp.elf", "be-mvp-boot.img")]
        try:
            reference = json.loads(data)
            ranges = sorted((item for item in reference["ranges"]
                             if item["domain"] == domain),
                            key=lambda item: item["object"], reverse=True)
            if [item["object"] for item in ranges] != ["kernel-image",
                                                         "device-tree"]:
                raise ValueError(f"VS domain {domain}'s ranges are not its "
                                 "Image and its tree")
            if None in made or [reference.get("elf_sha256"), reference.get(
                    "boot_image_sha256")] != made:
                raise ValueError("made of another image than "
                                 "host/images.sha256 lists beside "
                                 f"{elf}")
            return f"elf_sha256={now} reference_sha256={digest} " + \
                " ".join(f"{item['object']}={item['base']}:"
                         f"{item['length']}:{item['digest']}"
                         for item in ranges)
        except (AttributeError, KeyError, TypeError, ValueError,
                RecursionError) as error:
            raise Underived(f"{place}.json: {error}") from None

    def counted(suite, table, chain, name, entry, switches, row):
        """CHAIN/NAME's unit lines: its attempt that passed in SUITE."""
        verdict, number = table.get((chain, name), ("absent", "0"))
        stem = f"{chain}-{name}.{number}"
        judge = held(f"{suite}/{stem}.restart.txt")
        console = held(f"{suite}/{stem}.console.log")
        judge = b"" if judge is None or console is None else judge
        if verdict != "PASS" or entry.get("verdict") != "PASS" or \
                not judge.endswith(b"\n") or judge.splitlines()[-1] != \
                form["passed"].encode():
            raise Underived(f"{chain}/{name} {verdict}: no attempt that "
                            "passed, its judge's record too")
        sha = hashlib.sha256(judge).hexdigest()
        if listed.get(f"{suite}/{stem}.restart.txt") != sha:
            raise Underived(f"{suite}/{stem}.restart.txt is not listed with "
                            "its SHA-256 in the record's MANIFEST.sha256")
        if entry.get("capture_sha256") != hashlib.sha256(
                console).hexdigest():
            raise Underived(f"{suite}/{stem}.console.log is not its "
                            "attempt's capture")
        # A digest that images.sha256 lists is a SHA-256 (digests()).
        elf = entry.get("elf", "")
        now = images.get(elf) if elf else None
        if now is None or entry.get("elf_sha256") != now:
            raise Underived(f"{stem} ran {elf or 'no image'} "
                            f"{entry.get('elf_sha256')}, not its image as "
                            "host/images.sha256 lists it "
                            f"({now or 'missing'})")
        console = console.decode("utf-8", "replace").replace(
            "\r\n", "\n").replace("\r", "\n")
        try:
            found, findings = restart_units(console, prefixes, (
                switches == ["STOP"]) if switches is not None else any(
                    RESTART_LINES["stop"].fullmatch(line)
                    for line in console.split("\n")))
        except (TypeError, ValueError) as error:
            raise Underived(f"{stem}: {error}") from None
        if findings:
            raise Underived(f"{stem}: {findings[0]}")
        return [(f"{word} {stem} {sha} domain={domain} run={at} " + (
            n_fields(row, domain, elf, now, f"{suite}/{stem}.result.json")
            if word == "n" else fields))
            .rstrip() for word, domain, at, fields in found
            if row is None or word not in ("p", "none")]
    expect = held(form["expect"])
    if expect is None:
        raise Underived(f"{form['expect']} is missing")
    try:
        prefixes = [domain["prefix"] for domain in strict_json(expect)[
            "domains"]]
        if not all(isinstance(prefix, str) for prefix in prefixes):
            raise TypeError("a prefix that is no string")
    except (AttributeError, KeyError, TypeError, ValueError) as error:
        raise Underived(f"{form['expect']} is no expectation that lists its "
                        f"VS domains' prefixes ({error!r})") from None
    listed, images = digests("MANIFEST.sha256"), digests(
        "host/images.sha256")
    if tree is None:
        raise Underived("the set names no candidate tree, from which the "
                        "record's lines are derived")
    inputs = None
    if not context.get("git"):
        if git(repo, "cat-file", "-t", tree).stdout.strip() != "tree":
            # Skipped in a shallow clone, as the tree check is.
            raise Underived(not_found(repo, f"candidate_tree {tree[:8]} is "
                                      "not a tree in the repository")[0][0])
        inputs = {name: git_blob(repo, tree, path)
                  for name, path in form["inputs"]}
        for name, path in form["inputs"]:
            if inputs[name] is None:
                raise Underived(f"the candidate's tree {tree[:8]} has no "
                                f"{path}")
    lines = [f"schema={form['schema']}"]
    for name, path in form["inputs"]:
        said = (given[len(lines):] or [""])[0]
        lines.append(
            f"{name}_sha256={hashlib.sha256(inputs[name]).hexdigest()}"
            if inputs else said if re.fullmatch(
                rf"{name}_sha256=[0-9a-f]{{64}}", said) else
            f"{name}_sha256=<the SHA-256 of {path} in the candidate's tree>")
    lines += [f"expect_sha256={hashlib.sha256(expect).hexdigest()}",
              form["rule"]]
    own_suite, test_suite = form["suites"]
    mine, theirs = summary(own_suite), summary(test_suite)
    own = sorted(key for key in mine if key[1].startswith("restart-"))
    if own != list(form["own"]):
        raise Underived(f"{own_suite}/summary.txt names restart's own runs "
                        f"{' '.join(map('/'.join, own)) or 'none'}, not the "
                        f"form's {' '.join(map('/'.join, form['own']))}")
    plan = [(own_suite, mine, key, [], [], None) for key in own]
    if inputs:
        try:
            rows = {}
            for row in strict_json(inputs["tests"])["rows"]:
                words = (row["switches"], row["machines"],
                         row.get("cases", []))
                if not isinstance(row["name"], str) or row["name"] in rows \
                        or not all(type(items) is list and all(isinstance(
                            word, str) for word in items) for items in words) \
                        or not set(row["machines"]) <= set(form["suffix"]) \
                        or not isinstance(row.get("oracle", {}), dict):
                    raise ValueError(f"a row named twice, or not of its "
                                     f"form: {row['name']!r}")
                rows[row["name"]] = row
        except (AttributeError, KeyError, TypeError, ValueError) as error:
            raise Underived(f"the candidate's tree's {form['inputs'][0][1]} "
                            f"is no declaration of restart's rows "
                            f"({error!r})") from None
        declared = {("gcc", name + form["suffix"][machine]): row
                    for name, row in rows.items()
                    for machine in row["machines"]}
        for chain, name in theirs:
            if (chain, name) not in declared:
                raise Underived(f"{chain}/{name} is not a row's run")
        plan += [(test_suite, theirs, key, row["switches"], row.get(
            "cases", []), row) for key, row in declared.items()]
    else:
        def row_name(name):
            for suffix in sorted(set(form["suffix"].values()) - {""},
                                 key=len, reverse=True):
                if name.endswith(suffix) and held(
                        f"{form['references']}/{name[:-len(suffix)]}"
                        ".json") is not None:
                    return name[:-len(suffix)]
            return name
        order = {}
        for line in given:
            apart = re.fullmatch(
                rf"apart ([a-z]+)/({RUN_NAME}) reason=((?:case-16|switch|"
                rf"boundary-off)(?:,(?:case-16|switch|boundary-off))*) "
                rf"switches=(-|[A-Z0-9_]+(?:,[A-Z0-9_]+)*)", line)
            unit = re.match(rf"(?:n|m|p|none|k|j) ([a-z]+)-({RUN_NAME})\."
                            rf"[0-9]+ ", line)
            key = (apart or unit) and ((apart or unit)[1], (apart or unit)[2])
            if key and key not in order and key not in own:
                order[key] = (apart[4].split(",") * (apart[4] != "-"), [
                    "attackers"] * ("case-16" in apart[3])) if apart else (
                        None, [])
        order.update({key: (None, []) for key in sorted(theirs)
                      if key not in order})
        plan += [(test_suite, theirs, key, switches, cases, {
            "name": row_name(key[1])}) for key, (switches, cases) in
            order.items() if key in theirs or switches is not None]
    apart, units = [], []

    def boundary(suite, stem, entry):
        """SUITE's attempt STEM's boundary, on or off, where its
        attempts.tsv row ENTRY (boundary and pmp_mode) and its boundary
        record (the form's off record, or the judge's last line of one that
        is on, in that PMP mode) agree on it; else None."""
        data = held(f"{suite}/{stem}.boundary.txt") or b""
        try:
            last = (data.decode("utf-8").splitlines() or [""])[-1]
        except UnicodeDecodeError:
            return None
        match, mode = RESTART_LINES["boundary"].fullmatch(last), \
            entry.get("boundary")
        if mode == "off":
            return mode if data == form["off_record"].encode() and \
                entry.get("pmp_mode") == "-" else None
        return mode if mode == "on" and match and \
            match[1] == entry.get("pmp_mode") else None
    for suite, table, (chain, name), switches, cases, row in plan:
        verdict, number = table.get((chain, name), ("absent", "0"))
        entry = attempt(suite, chain, name, number)
        mode = boundary(suite, f"{chain}-{name}.{number}", entry)
        if row is None:
            side = "off" if name[len("restart-"):] in form["off"] else "on"
        else:
            side = ("off" if row["name"].endswith("-off") else "on") if \
                inputs else None
        if mode is None or side not in (None, mode):
            raise Underived(f"{chain}/{name} {verdict}: no attempt whose "
                            "attempts.tsv row, boundary record, and declared "
                            f"boundary ({side or 'unread'}) agree")
        why = ["case-16"] * ("attackers" in cases) + ["switch"] * bool(
            set(switches or []) - {"STOP"}) + ["boundary-off"] * (
                mode == "off")
        if why:
            apart.append(f"apart {chain}/{name} reason={','.join(why)} "
                         f"switches={','.join(switches or []) or '-'}")
        else:
            units += counted(suite, table, chain, name, entry, switches, row)

    def tally(word):
        return sum(line.startswith(word + " ") for line in units)
    words = sum(int(line.split(" words=")[1].split()[0]) for line in units
                if line.startswith("m "))
    taken = sum(line.startswith("j ") and not line.endswith(" taken=-")
                for line in units)
    return lines + apart + units + [
        f"BE_MVP_RESTART_COUNTS: n={tally('n')} m={words} p={tally('p')} "
        f"k={tally('k')} j={tally('j')} taken={taken} apart={len(apart)}"]


def restart_read(context, record, text, where):
    """From M18's set on: the counts' record TEXT at WHERE held to the
    lines that restart_lines() derives, one by one, the first that differs
    named, and to the newline after its last; its totals, the derived last
    line's. (Its totals or None, the findings, the detail's words.)"""
    given = text.split("\n")
    ended = given[-1] == ""
    given = given[:-1] if ended else given
    try:
        lines = restart_lines(context, record, given)
    except Underived as why:
        return None, [f"{where}: {why}"], ""
    source = "the gates' record gives" if context.get("git") else \
        "the candidate's tree and the gates' record give"
    for number, (got, want) in enumerate(zip(
            given + [None] * (len(lines) - len(given)),
            lines + [None] * (len(given) - len(lines))), 1):
        if got != want:
            return None, [f"{where}: its line {number} is "
                          f"{'no line' if got is None else repr(got)}, where "
                          f"{source} "
                          f"{'no line' if want is None else repr(want)}"], ""
    if not ended:
        return None, [f"{where}: its last line has no newline at its end"], ""
    return dict(re.findall(r"(\w+)=([0-9]+)", lines[-1])), [], \
        " inputs=unchecked (no git)" if context.get("git") else ""


# The clause's counts by the set's form (counts_form()): its slot, its
# kinds, its counts' record in a gates' record, the function that reads
# that record (its totals, or the findings), and the rendering's paragraph
# on the record; M16's and M18's, what its record's lines are derived from.
# Where a count's span starts, how far it runs, what makes it a span that
# must be a count, each kind's placeholder, a count's figures, their name
# in a finding, a total written as a count, and a count's span written from
# its count and its kind (the self-test's edits of a clause): [n], bare
# digits, and "each of N tested KIND" before M18's set; from it each kind's
# letter, groups of three digits, "each of N KIND" (each such KIND holds
# "tested"), and "none of the N canary words".
EACH_OF = {"start": r"\beach of\b", "span": r"[^.,;:]*",
           "qualifier": r"\btested\b", "placeholder": lambda kind: "[n]",
           "figures": re.compile(r"[1-9][0-9]*"), "number": "a number",
           "figure": str,
           "write": lambda count, kind: f"each of {count} tested {kind}"}
IO_FORM = {
    **EACH_OF, "slot": COUNT_SLOT, "kinds": COUNT_KINDS, "record": COUNTS,
    "read": io_read, "paragraph": [
        "Each count of the clause (each of N tested requests, messages,",
        "boots, pauses and terminations, or attacks) is `[n]` until the",
        "clause rows cite the candidate's gates' record, one of them by its",
        "`MANIFEST.sha256`, and then the total of its kind in that record's",
        "`host/records/io-counts.txt`, which `tests/check-io.py counts`",
        "writes: the ledger's check holds each count to that record."]}
REMAP_FORM = {
    **EACH_OF, "slot": REMAP_SLOT, "kinds": REMAP_KINDS,
    "record": REMAP_COUNTS, "read": remap_read,
    "schema": "be-mvp-remap-counts-v1",
    # The test declaration and the list of cases, as the candidate's tree
    # holds them; the expectation and the two suites, as the gates' record
    # (its bundle, under host/) holds them; and remap's own runs, frozen
    # with the form, so that a later change of the judge's (OWN_RUNS of
    # tests/check-remap.py) does not move M16's set (the self-test holds
    # the two equal at this tree).
    "inputs": (("tests", "mvp/scenarios/remap/tests.json"),
               ("cases", "mvp/tests/remap-cases.json")),
    "expect": "host/scenario/remap/expect/remap.json",
    "suites": ("host/qemu", "host/qemu/remap-tests"),
    "own": (("clang", "k3-like"), ("gcc", "k3-like"),
            ("gcc", "k3-like-smepmp")),
    "paragraph": [
        "Each count of the clause (each of N tested changes, and each of N",
        "tested failures of a step) is `[n]` until the clause rows cite the",
        "candidate's gates' record, one of them by its `MANIFEST.sha256`, and",
        "then the total of its kind in that record's",
        "`host/records/remap-counts.txt`, which `tests/check-remap.py counts`",
        "writes: the ledger's check derives that record's lines again, from",
        "the candidate's tree and from the runs and judge's records that the",
        "gates' record holds, requires the record to be those lines, and",
        "holds each count to its total there."]}
RESTART_FORM = {
    "slot": RESTART_SLOT, "kinds": RESTART_KINDS, "record": RESTART_COUNTS,
    "read": restart_read, "schema": "be-mvp-restart-counts-v1",
    "start": r"\b(?:each of|none of the)\b",
    "span": r"(?:[^.,;:]|(?<=[0-9]),(?=[0-9]))*",
    "qualifier": r"\b(?:tested|canary words)\b",
    "placeholder": lambda kind: f"[{RESTART_KINDS[kind]}]",
    "figures": re.compile(r"[1-9][0-9]{0,2}(?:,[0-9]{3})*"),
    "number": "a figure in groups of three",
    "figure": lambda total: f"{int(total):,}",
    "write": lambda count, kind: (
        f"none of the {count} {kind}" if RESTART_KINDS[kind] == "m" else
        f"each of {count} {kind}"),
    # As M16's: the declaration and the list of cases by the candidate's
    # tree; the expectation, the two suites, and the rows' log references
    # as the gates' record holds them; and, frozen with the form, so that a
    # later change of the judge's or of the suite's does not move M18's set
    # (the self-test holds each of the judge's to it at this tree), its
    # rule, the numbers of its functions, its answer DENIED, its record's
    # passing last line, its machines' suffixes, restart's own runs (the
    # ordinary suite's runs whose name begins restart-, as
    # tests/run-qemu.sh makes them), the machines of those that boot its
    # off copy, and a boundary-off attempt's boundary record. Its clause
    # counts its five kinds (required).
    "inputs": (("tests", "mvp/scenarios/restart/tests.json"),
               ("cases", "mvp/tests/restart-cases.json")),
    "expect": "host/scenario/restart/expect/restart.json",
    "suites": ("host/qemu", "host/qemu/restart-tests"),
    "references": "host/restart-tests/references/gcc",
    "rule": "rule 5.5's \"with honest HS code\", read: no row of case 16 "
            "(the hostile-monitor images), no boundary-off copy (an attempt "
            "whose boundary is off), and no test switch but STOP (the cut "
            "point's, which changes nothing before the completion point); "
            "each run left out is an apart line, with its reasons and its "
            "switches",
    "functions": {"pause": 0, "terminate": 1, "resume": 2, "restart": 3,
                  "notify": 4, "reboot": None},
    "denied": -4,
    "passed": "BE_MVP_RESTART: PASS findings=0",
    "suffix": {"k3-like": "", "k3-like-smepmp": "-smepmp",
               "rva23": "-rva23", "plic": "-plic"},
    "own": (("clang", "restart-k3-like"), ("clang", "restart-plic"),
            ("clang", "restart-rva23"), ("gcc", "restart-k3-like"),
            ("gcc", "restart-k3-like-smepmp"), ("gcc", "restart-plic"),
            ("gcc", "restart-rva23")),
    "off": ("plic", "rva23"),
    "off_record": "BE_MVP_BOUNDARY: NOT-APPLICABLE boundary=off\n",
    "required": True,
    "paragraph": [
        "Each count of the clause (each of N tested restarts, none of the N",
        "canary words, each of N other tested restarts, each of N tested",
        "requests outside its grant, and each of N tested notifications) is",
        "its own letter, `[n]`, `[m]`, `[p]`, `[k]`, or `[j]`, until the",
        "clause rows cite the candidate's gates' record, one of them by its",
        "`MANIFEST.sha256`, and then the total of its kind in that record's",
        "`host/records/restart-counts.txt`, which",
        "`tests/check-restart.py counts` writes, in groups of three digits",
        "where it has more than three: the ledger's check derives that",
        "record's lines again, from the candidate's tree and from the runs,",
        "the judges' records, the consoles, and the log references that the",
        "gates' record holds, requires the record to be those lines, and",
        "holds each count to its total there."]}


def counts_form(candidate):
    """The form of a set's counts: 5.5's (RESTART_FORM,
    planning/mvp-m18-design.md) from M18's set on, 4.18's (REMAP_FORM) from
    M16's, and before it the device path's (IO_FORM,
    planning/mvp-m15-design.md, 4.17). A later set that counts other things
    fails until its form is added."""
    number = milestone(candidate)
    return RESTART_FORM if number >= FROM_M18 else REMAP_FORM if \
        number >= FROM_M16 else IO_FORM


def check_candidate_counts(context):
    """The clause's counts, in the set's form (counts_form()): each "each
    of N tested KIND" of the clause rows' parts, joined by one space, whose
    every "each of" with "tested" before the next . , ; or : is one (from
    M18's set on, also each "none of the N canary words", every "none of
    the" with "canary words" before them being one, and a comma between
    two digits not ending a span); the form's kinds, once each, in that
    order; each N its kind's placeholder ("[n]", and from M18's set on the
    kind's letter) while no clause row cites a file of a gates' record,
    and, once one does, its kind's total in that one record's counts'
    record (the form's; from M18's set on written in groups of three
    digits where it has more than three), which the form's reader holds
    (before M16's set: its head, a last line that ends PASS, and as many
    unit lines of each kind as its total, io_read(); from it: the lines
    that remap_lines() derives again, remap_read(); from M18's: those that
    restart_lines() derives again, restart_read()), and one row cites the
    record's MANIFEST.sha256, which a digest of the ledger binds. A clause
    with no count passes before M18's set; from it, the form requires its
    kinds (its required)."""
    repo, form = context["repo"].resolve(), counts_form(context["set"])
    kinds, mark = form["kinds"], form["placeholder"]
    rows = [row for row in context["set"]["claims"]
            if BOARD_RUN not in row["methods"]]
    clause = " ".join(row["claim"] for row in rows)
    found = form["slot"].findall(clause)
    out = [f"{span!r} is no count of the clause" for span in (
        re.match(form["span"], clause[match.start():]).group(0)
        for match in re.finditer(form["start"], clause))
        if re.search(form["qualifier"], span) and
        not form["slot"].match(span)]
    if not found and form.get("required"):
        return out + [f"the clause counts none, not {', '.join(kinds)} once "
                      "each, in that order"], ""
    if not found:
        return out, "slots=0"
    if [kind for _, kind in found] != list(kinds):
        out.append(f"the clause counts {', '.join(kind for _, kind in found)}"
                   f", not {', '.join(kinds)} once each, in that order")
    slots = [(token, kind) for token, kind in found
             if token == mark(kind) or form["figures"].fullmatch(token)]
    out += [f"the count {token} of {kind} is neither {mark(kind)} nor "
            f"{form['number']}" for token, kind in found
            if (token, kind) not in slots]
    records = {gates_record(repo, path) for row in rows
               for entry in row["evidence"]
               for path in [repository_file(repo, entry["path"])]
               if path} - {None}
    if len(records) > 1:
        return out + [f"the clause rows cite {len(records)} gates' records, "
                      "not one"], ""
    if not records:
        return out + [f"the count {token} of {kind} is given while no clause "
                      "row cites a gates' record" for token, kind in slots
                      if token != mark(kind)], f"slots={len(found)} " \
            "record=none"
    record = records.pop()
    manifest = f"{record.relative_to(repo)}/MANIFEST.sha256"
    if manifest not in {entry["path"] for row in rows
                        for entry in row["evidence"]}:
        return out + [f"no clause row cites {manifest}, so the ledger does "
                      "not bind its counts' record"], ""
    where = f"{record.relative_to(repo)}/{form['record']}"
    path = repository_file(repo, where)
    text = path.read_bytes().decode("utf-8", "replace") if path else ""
    totals, findings, said = form["read"](context, record, text, where)
    if totals is None:
        return out + findings, ""
    out += findings + [
        f"the count {token} of {kind} is not the record's total "
        f"{form['figure'](totals[kinds[kind]])}" for token, kind in slots
        if token.replace(",", "") != totals[kinds[kind]]]
    return out, f"slots={len(found)} record={record.relative_to(repo)}{said}"


CANDIDATE_CHECKS = (("candidate schema", check_candidate_schema),
                    ("candidate methods", check_candidate_methods),
                    ("candidate evidence", check_candidate_evidence),
                    ("candidate tree", check_candidate_tree),
                    ("candidate firmware", check_candidate_firmware),
                    ("candidate rendering", check_candidate_rendering),
                    ("candidate page", check_candidate_page),
                    ("candidate words", check_candidate_words),
                    ("candidate counts", check_candidate_counts))
CHECKS = (("schema", check_schema), ("methods", check_methods),
          ("evidence", check_evidence), ("commits", check_commits),
          ("rendering", check_rendering), ("release surfaces", check_release),
          ("guide commands", check_guide),
          ("phrasing", check_phrasing), ("privacy", check_privacy),
          ("headers", check_headers))
LEDGER_CHECKS = ("methods", "evidence", "commits", "rendering",
                 "release surfaces")


def run_checks(ledger, docs, repo, git_reason):
    """[(check, PASS|FAIL|skipped, findings, detail)], and the ledger;
    GIT_REASON is None, or why the commit check and the sets' tree checks
    cannot run. Each candidate set's checks follow the first set's, the
    second set's under their own names and a further set's with its label;
    a set's checks after its schema are skipped when that fails, and its
    counts check when its methods or its evidence check fails (the record
    that the counts are held to is not trusted then)."""
    context = {"docs": docs, "repo": repo, "git": git_reason, "data": None}
    try:
        context["data"] = json.loads(ledger.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        context["error"] = str(error)
    results, ledger_ = [], isinstance(context["data"], dict)

    def run(name, function, skip):
        try:
            if skip:
                raise Skip(skip)
            findings, detail = function(context)
            status = "FAIL" if findings else "PASS"
        except Skip as reason:
            status, findings, detail = "skipped", [], f"({reason})"
        except (OSError, ValueError, KeyError, TypeError,
                AttributeError) as error:
            status, findings, detail = "FAIL", [repr(error)], ""
        results.append((name, status, findings, detail))
        return status
    for name, function in CHECKS:
        run(name, function, "no ledger" if name in LEDGER_CHECKS and
            not ledger_ else None)
    for label, place, candidate, earlier in candidate_sets(context["data"]):
        context.update({"set": candidate, "place": place, "earlier": earlier})
        failed, untrusted = None if ledger_ else "no ledger", None
        for name, function in CANDIDATE_CHECKS:
            status = run(name.replace("candidate", f"candidate {label}"
                                      .rstrip(), 1), function, failed or (
                untrusted if function is check_candidate_counts else None))
            if status != "PASS" and function is check_candidate_schema:
                failed = failed or "the candidate set's schema failed"
            if status == "FAIL" and function in (check_candidate_methods,
                                                 check_candidate_evidence):
                untrusted = "the candidate set's methods or evidence failed"
    return results, context["data"]


# ----------------------------------------------------------------- render
def render(data):
    """claim-ledger.md: the release identity, the claims, the unproved
    boundary, the review items, and each artifact's full identity."""
    release = data["release"]

    def named(key):
        return f"`{release[key]}`" if release[key] else "not named yet"
    lines = HEADER + [
        "", "# The Beryllium MVP 1.0 claim ledger", "",
        "This file is rendered from [`claim-ledger.json`](claim-ledger.json)",
        "by `tools/claim-ledger.py render`, and `tools/claim-ledger.py check`",
        "fails if the two differ: edit the JSON, then render. It maps each",
        "claim of the [MVP claim](claim.md), read with its",
        "[required limit](claim.md#required-limit), to its method, its",
        "evidence, and its non-claim. Each artifact's full SHA-256 and source",
        "commit (the accepted result that holds the evidence, or the",
        "candidate tree for the release candidate's own records) are under",
        "[Evidence](#evidence), with a note. A row marked historical has",
        "board evidence made at images other than the release candidate's.",
        "", "## Release", "", "| Field | Value |", "| --- | --- |",
        f"| Name | {release['name']} |",
        f"| Candidate tree commit | {named('candidate_tree_commit')} |",
        f"| Release-candidate commit | {named('release_candidate_commit')} |",
        "", "## Claims", "",
        "| ID | Claim | Method | Evidence | Non-claim | Historical |",
        "| --- | --- | --- | --- | --- | --- |"]
    lines += [f"| {row['id']} | {row['claim']} | {'; '.join(row['methods'])} "
              "| " + ("; ".join(f"`{entry['path']}` (`{entry['sha256'][:12]}`"
                                f", `{entry['evidence_source_commit'][:8]}`)"
                                for entry in row["evidence"]) or "none")
              + f" | {row['non_claim']} | "
              f"{'yes' if row['historical'] else 'no'} |"
              for row in data["claims"]]
    lines += ["", "## Unproved boundary", "",
              "| ID | Item | Coverage | Note |", "| --- | --- | --- | --- |"]
    lines += [f"| {row['id']} | {row['item']} | {'; '.join(row['coverage'])} "
              f"| {row['note']} |" for row in data["unproved_boundary"]]
    lines += ["", "## Review items", "",
              "These are judged by the responsible human's review, not",
              "matched as text ([Forbidden phrasings]"
              "(claim.md#forbidden-phrasings)):", ""]
    lines += [f"- {item}" for item in data["review_items"]] + ["",
                                                               "## Evidence"]
    for row in (row for row in data["claims"] if row["evidence"]):
        lines += ["", f"### {row['id']}", ""] + [
            f"- [`{entry['path']}`](../../{entry['path']}): SHA-256 "
            f"`{entry['sha256']}`, source commit "
            f"`{entry['evidence_source_commit']}`. {entry['note']}"
            for entry in row["evidence"]]
    return "\n".join(lines) + "\n"


def render_candidate(candidate, place=2):
    """A candidate set's table (rendering_name): the candidate, its claim
    rows (the parts of its page's clause, and a board row's of its
    paragraph about the board), its non-claim rows (the sentences of the
    limit), and each artifact's full identity; where the clause has
    counts, a paragraph on the record that they are held to, in the set's
    form (counts_form()). PLACE is the set's place among the ledger's sets,
    the second set's 2, which the table names."""
    tree, form = candidate["candidate_tree"], counts_form(candidate)
    named = f"`{tree}`" if tree else "not named yet"
    ordinal = ORDINALS[place - 2] if place - 2 < len(ORDINALS) else \
        f"{place}th"
    apart = [
        "[the MVP 1.0 claim ledger](claim-ledger.md). No row here names one",
        "of those, and nothing here is part of MVP 1.0's claim. Each claim"
    ] if place == 2 else [
        "[the MVP 1.0 claim ledger](claim-ledger.md) and from every other",
        "candidate's set. No row here names one of those, and nothing here is",
        "part of their claims. Each claim"]
    parts = [
        "row without the board method is a part of the page's clause, in",
        "order, and those parts are the whole clause; each board row, a",
        "diagnostic board run on one board, is a part of the page's",
        "paragraph about the board, in order, and those parts are the whole",
        "paragraph. Each non-claim row is a sentence of the page's limit,"
    ] if board_rows(candidate) else [
        "row is a part of the page's clause, in order, and the parts are the",
        "whole clause. Each non-claim row is a sentence of the page's limit,"]
    counts = form["paragraph"] if form["slot"].search(" ".join(
        row["claim"] for row in candidate["claims"]
        if BOARD_RUN not in row["methods"])) else []
    lines = HEADER + [
        "", f"# The claim ledger: the {candidate['name']}", "",
        "This file is rendered from [`claim-ledger.json`](claim-ledger.json)",
        "by `tools/claim-ledger.py render`, and `tools/claim-ledger.py check`",
        "fails if the two differ: edit the JSON, then render. It is the",
        f"ledger's {ordinal} set: the rows of [the page]({candidate['page']})",
        "that states the claim, kept apart from MVP 1.0's rows in",
        *apart,
        *parts,
        "in order, and every sentence has its row. Every part is read with",
        "the whole limit. Each artifact's full SHA-256 is under",
        "[Evidence](#evidence), with a note. The evidence is the candidate's",
        "own, at the tree that the table below names once the gates have",
        "passed at it.",
        *counts,
        "", "## Candidate", "", "| Field | Value |", "| --- | --- |",
        f"| Name | {candidate['name']} |",
        f"| Scope | {candidate['scope']} |",
        f"| Page | [`{candidate['page']}`]({candidate['page']}) |",
        f"| OpenSBI commit | `{candidate['opensbi_commit']}` |",
        f"| Candidate tree | {named} |",
        "", "## Claims", "",
        "| ID | Part of the clause" + " or of the board's paragraph" * bool(
            board_rows(candidate)) + " | Method | Evidence |",
        "| --- | --- | --- | --- |"]
    lines += [f"| {row['id']} | {row['claim']} | {'; '.join(row['methods'])} "
              "| " + ("; ".join(f"`{entry['path']}` (`{entry['sha256'][:12]}`)"
                                for entry in row["evidence"]) or "none")
              + " |" for row in candidate["claims"]]
    lines += ["", "## Non-claims", "", "| ID | Sentence of the limit | Note |",
              "| --- | --- | --- |"]
    lines += [f"| {row['id']} | {row['sentence']} | {row['note']} |"
              for row in candidate["non_claims"]]
    lines += ["", "## Evidence"]
    for row in (row for row in candidate["claims"] if row["evidence"]):
        lines += ["", f"### {row['id']}", ""] + [
            f"- [`{entry['path']}`](../../{entry['path']}): SHA-256 "
            f"`{entry['sha256']}`. {entry['note']}"
            for entry in row["evidence"]]
    return "\n".join(lines) + "\n"


# --------------------------------------------------------------- commands
def check(ledger, docs, repo, no_git):
    results, data = run_checks(ledger, docs, repo,
                               "--no-git" if no_git else git_missing(repo))
    for name, status, findings, detail in results:
        print("".join(f"finding {name}: {finding}\n" for finding in findings)
              + f"claim ledger {name}: {status}" + (f" {detail}" * bool(detail)))
    failed = any(status == "FAIL" for _, status, _, _ in results)
    sizes = [len(data[key]) if isinstance(data, dict) and
             isinstance(data.get(key), list) else 0
             for key in ("claims", "unproved_boundary")]
    candidate = data.get("candidate") if isinstance(data, dict) else None
    candidate = candidate if isinstance(candidate, dict) else {}
    name = CANDIDATE_NAME.fullmatch(str(candidate.get("name")))
    sizes += [len(candidate[key]) if isinstance(candidate.get(key), list)
              else 0 for key in ("claims", "non_claims")]
    further = [(label, *(len(set_[key]) if isinstance(set_, dict) and
                         isinstance(set_.get(key), list) else 0
                         for key in ("claims", "non_claims")))
               for label, _, set_, _ in candidate_sets(data)[1:]]
    print(f"BE_MVP_CLAIM_LEDGER: {'FAIL' if failed else 'PASS'} checks="
          f"{sum(status == 'PASS' for _, status, _, _ in results)} "
          f"claims={sizes[0]} boundary={sizes[1]} "
          f"candidate={name.group(1) if name else 'none'} "
          f"candidate_claims={sizes[2]} candidate_non_claims={sizes[3]}" +
          (f" candidates={','.join(label for label, *_ in further)}" +
           "".join(f" {label}_claims={claims} {label}_non_claims={rest}"
                   for label, claims, rest in further)) * bool(further))
    return int(failed)


def render_command(ledger, out):
    """claim-ledger.md (OUT) and each candidate set's table beside it, each
    written only once every set's page is a claim-<name>.md and no two
    sets have one page (they would write one table)."""
    data = json.loads(ledger.read_text(encoding="utf-8"))
    sets = candidate_sets(data)
    pages = [str(candidate["page"]) for _, _, candidate, _ in sets]
    if not all(CANDIDATE_PAGE.fullmatch(page) for page in pages) or \
            len(set(pages)) != len(pages):
        print("claim ledger render: FAIL a candidate set's page is not a "
              "claim-<name>.md, or is another set's")
        return 1
    outputs = [(out, render(data), f"claims={len(data['claims'])} "
                f"boundary={len(data['unproved_boundary'])}")] + [
        (out.parent / rendering_name(candidate),
         render_candidate(candidate, place),
         f"candidate={candidate['name'].split()[0]} "
         f"claims={len(candidate['claims'])} "
         f"non_claims={len(candidate['non_claims'])}")
        for _, place, candidate, _ in sets]
    for path, text, detail in outputs:
        path.write_text(text, encoding="utf-8")
        print(f"claim ledger render: PASS {path.name} {detail}")
    return 0


def join(bundle, records):
    """The records into the verified bundle, its manifest written again."""
    tool = evidence_tool()
    findings = [f"{record.name} is not a record name" for record in records
                if not re.fullmatch(r"[a-z0-9-]+\.txt", record.name)]
    findings = findings or tool.verify(bundle)
    if not findings:
        writer = tool.Writer(bundle, tool.rewriter(os.environ.get("HOME", "")))
        for record in records:
            writer.copy(f"records/claim-ledger/{record.name}", record)
        tool.write_manifest(bundle)
        findings = tool.verify(bundle)
    print("".join(f"finding join: {finding}\n" for finding in findings)
          + f"claim ledger join: {'FAIL' if findings else 'PASS'} "
          f"records/claim-ledger records={len(records)} "
          f"files={len(tool.bundle_files(bundle)) + 1}")
    return int(bool(findings))


# --------------------------------------------------------------- self-test
def mutate(work, kind, argument):
    """A ledger edit, ARGUMENT(data), or for "both" ARGUMENT(data, work),
    which may edit a surface too, every table rendered again so that only
    the edit differs; or a surface's text edit: (name, old, new), or new
    appended."""
    if kind in ("ledger", "both"):
        data = json.loads((work / "claim-ledger.json").read_text("utf-8"))
        if kind == "both":
            argument(data, work)
        else:
            argument(data)
        (work / "claim-ledger.json").write_text(json.dumps(data, indent=2)
                                                + "\n", encoding="utf-8")
        (work / "claim-ledger.md").write_text(render(data), encoding="utf-8")
        for _, place, candidate, _ in candidate_sets(data):
            (work / rendering_name(candidate)).write_text(
                render_candidate(candidate, place), encoding="utf-8")
    elif kind == "text":
        path, old, new = work / argument[0], argument[1], argument[2]
        text = path.read_text("utf-8") if path.is_file() else "\n".join(
            HEADER) + "\n"
        path.write_text(text.replace(old, new, 1) if old else
                        f"{text}\n{new}\n", encoding="utf-8")


def candidate_cases(head_tree, claims, base, place):
    """A candidate set's cases for self_test's loop, as its own: (name,
    expected check or None, (target, kind, argument)), on the set at PLACE
    (the second set's 2) of the ledger in the base BASE, with picks from a
    generator of their own, so that the first set's do not move and the
    second set's are as they were; a gates' record that the release's rows
    CLAIMS cite, with an evidence entry for it; and a board record that
    they cite, for board_base(). HEAD_TREE is a tree on this line."""
    rng = random.Random(SEED + 9 + place)
    label, _, candidate, earlier = candidate_sets(json.loads((
        base / "claim-ledger.json").read_text("utf-8")))[place - 2]

    def get(data):
        return candidate_sets(data)[place - 2][2]
    parts, sentences = candidate["claims"], candidate["non_claims"]
    prefix, page = candidate["name"].split()[0], candidate["page"]
    # Drawn from the clause rows (every row until the set has board rows),
    # so that no case lands on a board row.
    clause = [number for number, part in enumerate(parts)
              if BOARD_RUN not in part["methods"]]
    cited = [(row, index) for row in clause
             for index in range(len(parts[row]["evidence"]))]
    rows = [clause[rng.randrange(len(clause))] for _ in range(7)]
    swap = rng.sample(clause, 2)
    notes = [rng.randrange(len(sentences)) for _ in range(2)]
    picks = [rng.choice(cited) for _ in range(3)]
    record = rng.choice(sorted({
        entry["path"] for claim in claims for entry in claim["evidence"]
        if entry["path"].endswith("/MANIFEST.sha256") and
        (REPO / entry["path"]).with_name("rc.txt").is_file()}))
    entry = {"path": record, "sha256": file_sha(REPO / record),
             "note": "A gates' record of the candidate."}
    # The board base's record, a board record that the release's rows
    # cite, drawn after every other pick so that none of them depends on it.
    board = rng.choice(sorted({
        entry_["path"] for claim in claims for entry_ in claim["evidence"]
        if board_record(REPO, entry_["path"])}))
    # The first line of each of the page's blockquotes, with a word added.
    lines = (base / page).read_text("utf-8").splitlines()
    starts = [f"\n{line}\n" for number, line in enumerate(lines)
              if line.startswith(">") and not (
                  number and lines[number - 1].startswith(">"))]

    def plainly(start):
        return re.sub(r"\n> ?", "\n> plainly ", start, count=1)

    def flip(sha):
        return f"{int(sha[0], 16) ^ 1:x}" + sha[1:]

    def row(number, change):
        return (parts[number]["id"], "ledger", lambda data: change(
            get(data)["claims"][number]))

    def note(number, change):
        return (sentences[number]["id"], "ledger", lambda data: change(
            get(data)["non_claims"][number]))

    def artifact(pick, key, change):
        def edit(data):
            item = get(data)["claims"][pick[0]]["evidence"][pick[1]]
            item[key] = change(item[key])
        return (f"{parts[pick[0]]['id']} evidence {pick[1] + 1}", "ledger",
                edit)

    def text(name, new, old=None):
        return ("", "text", (name, old, new))

    def swapped(data):
        first, second = (get(data)["claims"][number]
                         for number in swap)
        first["id"], second["id"] = second["id"], first["id"]

    def cites(number, tree):
        """Row NUMBER cites the gates' record, and the set names TREE, which
        the page names too; with None, the set names no tree, whatever the
        ledger named."""
        def edit(data, work):
            get(data)["claims"][number]["evidence"].append(
                dict(entry))
            get(data)["candidate_tree"] = tree
            if tree:
                path = work / page
                path.write_text(path.read_text("utf-8") + f"\nIts tree is "
                                f"`{tree[:8]}`.\n", encoding="utf-8")
        return (f"{parts[number]['id']} evidence "
                f"{len(parts[number]['evidence']) + 1}", "both", edit)

    def split(key, field, letter, at=-1):
        """Row AT of KEY (the last) cut in two at the space nearest the
        middle of its FIELD after a word that ends in no mark of
        punctuation; the second half a new row after it, with the rest
        copied, and the rows from it numbered again."""
        def edit(data):
            rows_, last = get(data)[key], get(data)[key][at]
            words = last[field]
            cut = min((index for index, char in enumerate(words)
                       if char == " " and words[index - 1] not in ".,;:!?"),
                      key=lambda index: abs(2 * index - len(words)))
            rows_.insert(rows_.index(last) + 1, dict(last, **{
                field: words[cut + 1:]}))
            last[field] = words[:cut]
            for number, row_ in enumerate(rows_, 1):
                row_["id"] = f"{prefix}-{letter}{number:02d}"
        return (candidate[key][at]["id"], "ledger", edit)

    def unnamed(data, work):
        """The set names a tree that the page does not: its own where it
        names one, so that the gates' records that its rows cite still
        name it, else HEAD_TREE; and wherever the page named that tree,
        in full or by its first eight hex digits in backticks, it names
        flip()'s tree instead, in the same form."""
        tree = get(data)["candidate_tree"] or head_tree
        get(data)["candidate_tree"] = tree
        other, path = flip(tree), work / page
        path.write_text(path.read_text("utf-8").replace(tree, other).replace(
            f"`{tree[:8]}`", f"`{other[:8]}`"), encoding="utf-8")

    def renamed(data):
        """The set named as the second set, its rows' IDs with that name's
        prefix."""
        name = data["candidate"]["name"]
        get(data)["name"] = name
        for key, letter in (("claims", "C"), ("non_claims", "N")):
            for number, row_ in enumerate(get(data)[key], 1):
                row_["id"] = f"{name.split()[0]}-{letter}{number:02d}"
    another = "M98" if prefix != "M98" else "M97"
    cases = [
        ("an extra key in a candidate row", "candidate schema", row(
            rows[0], lambda part: part.update(extra=True))),
        ("two candidate rows' IDs swapped", "candidate schema",
         (" and ".join(parts[number]["id"] for number in swap), "ledger",
          swapped)),
        ("a candidate note naming a release row", "candidate schema", note(
            notes[0], lambda row_: row_.update(note=row_["note"] +
                                               " (C-25)"))),
        # A proof among a row's methods: refused in a set before M16's, and
        # taken from M16's set on (on a row without one, so that none
        # repeats).
        ("a proof as a candidate method", "candidate methods", row(
            rows[2], lambda part: part["methods"].append(
                "proof about the abstract model")))
        if milestone(candidate) < FROM_M16 else
        ("a proof as a candidate method of a set from M16's on", None, row(
            next((number for number in (rows[2], *clause)
                  if PROOF not in parts[number]["methods"]), rows[2]),
            lambda part: part["methods"].append(PROOF))),
        ("not run as a candidate method", "candidate methods", row(
            rows[3], lambda part: part.update(methods=[NOT_RUN]))),
        ("a candidate row without evidence", "candidate methods", row(
            rows[4], lambda part: part.update(evidence=[]))),
        ("a wrong hash in a candidate row", "candidate evidence",
         artifact(picks[0], "sha256", flip)),
        ("a missing path in a candidate row", "candidate evidence",
         artifact(picks[1], "path", lambda path: path + ".missing")),
        ("a cited record whose rc.txt names another tree",
         "candidate evidence", cites(rows[5], head_tree)),
        ("a cited record while the set names no tree", "candidate evidence",
         cites(rows[6], None)),
        ("an OpenSBI commit that is not the build's", "candidate firmware",
         ("", "ledger", lambda data: get(data).update(
             opensbi_commit=flip(get(data)["opensbi_commit"])))),
        ("a stale candidate table", "candidate rendering",
         text(rendering_name(candidate), "A row the JSON does not hold.")),
        ("a word added to the page's clause", "candidate page",
         text(page, plainly(starts[0]), starts[0])),
        ("a word added to the page's limit", "candidate page",
         text(page, plainly(starts[-1]), starts[-1])),
        ("an extra blockquote on the page", "candidate page",
         text(page, "> An extra quote.")),
        ("a sentence of the limit cut over two rows", "candidate page",
         split("non_claims", "sentence", "N")),
        ("a part of the clause cut mid-phrase", "candidate page",
         split("claims", "claim", "C", clause[-1])),
        ("a named tree that the page does not name", "candidate page",
         ("", "both", unnamed)),
        ('"isolated" in a candidate note', "candidate words", note(
            notes[1], lambda row_: row_.update(note=row_["note"] +
                                               " The run is isolated."))),
        ('"Sandboxed" on the page', "candidate words",
         text(page, "Sandboxed runs are another matter.")),
        ('"verified" in a candidate evidence note', "candidate words",
         artifact(picks[2], "note", lambda note_: note_ +
                  " The tool verified it.")),
        ("the three words in a release surface", None, text(
            "guide.md", "Isolated, sandboxed, and verified are words of the "
                        "release's text.")),
        ('"unverified", "isolation", and "verify" on the page', None,
         text(page, "The unverified parts, the isolation, and how to verify "
                    "them are elsewhere.")),
        ("a candidate note naming another candidate's row",
         "candidate schema", note(notes[0], lambda row_: row_.update(
             note=row_["note"] + f" ({another}-C01)")))]
    # The clause's counts, where it has them, in the set's form: the first
    # count's row edited, and the page's clause written again from the
    # clause rows, so that the counts check alone fails; with that row's
    # evidence gone too, the methods check alone (the counts check is not
    # run on such a set).
    form = counts_form(candidate)
    kinds = list(form["kinds"])
    first = next((number for number in clause if form["slot"].search(
        parts[number]["claim"])), None)

    def count(change, bare=False):
        def edit(data, work):
            row_ = get(data)["claims"][first]
            row_["claim"] = form["slot"].sub(change, row_["claim"], count=1)
            row_["evidence"] = [] if bare else row_["evidence"]
            requote(work / page, 0, " ".join(
                get(data)["claims"][number]["claim"] for number in clause))
        return (parts[first]["id"], "both", edit)

    def bumped(match):
        """A count's slot with its count not the record's, in the form's
        words: its placeholder made 7, and a figure made the next, in the
        form's figures."""
        token, kind = match.groups()
        return form["write"]("7" if token == form["placeholder"](kind) else
                             form["figure"](int(token.replace(",", "")) + 1),
                             kind)

    def gone(data, work):
        """Every count of the clause rows left out (each slot its kind's
        words alone), the page's clause written again from them."""
        for number in clause:
            row_ = get(data)["claims"][number]
            row_["claim"] = form["slot"].sub(lambda match: match.group(2),
                                             row_["claim"])
        requote(work / page, 0, " ".join(
            get(data)["claims"][number]["claim"] for number in clause))
    cases += [
        ("a count that is not the record's", "candidate counts",
         count(bumped)),
        ("a count [m]", "candidate counts", count(
            lambda match: form["write"]("[m]", match.group(2)))),
        ("a kind of count named twice", "candidate counts", count(
            lambda match: form["write"](match.group(1), kinds[-1] if
                                        match.group(2) != kinds[-1] else
                                        kinds[0]))),
        ("the clause's counts all gone, the page's with them",
         "candidate counts" if form.get("required") else None,
         (parts[first]["id"], "both", gone)),
        ("a row without evidence whose count is not the record's",
         "candidate methods", count(bumped, True))
    ] if first is not None else []
    cases = [(f"{label}: {name}" if label else name, expected and
              expected.replace("candidate", f"candidate {label}".rstrip(), 1),
              change) for name, expected, change in cases]
    # A further set named as an earlier set: its checks then bear that
    # set's prefix, and its schema fails alone.
    if earlier:
        cases.append((f"{label}: a set named as an earlier set", "candidate "
                      f"{earlier[0]['name'].split()[0]} schema",
                      ("", "ledger", renamed)))
    return cases, (record, entry), board


def quote_spans(lines):
    """[first, end] of each blockquote among LINES outside fenced code, as
    blockquotes() reads them."""
    spans, fenced = [], False
    for number, line in enumerate(lines):
        if not fenced and re.match(r" {0,3}>", line):
            if spans and spans[-1][1] == number:
                spans[-1][1] += 1
            else:
                spans.append([number, number + 1])
        elif line.lstrip().startswith(("```", "~~~")):
            fenced = not fenced
    return spans


def quoted(text):
    """TEXT as a blockquote's lines, broken at spaces alone, so that
    blockquotes() reads TEXT back."""
    return ["> " + line for line in textwrap.wrap(
        text, 70, break_on_hyphens=False, break_long_words=False)]


def requote(path, index, text):
    """The page PATH with its blockquote INDEX written again as TEXT."""
    lines = path.read_text("utf-8").splitlines()
    first, end = quote_spans(lines)[index]
    lines[first:end] = quoted(text)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def further_base(base):
    """The further sets' cases' base, the copy of the docs BASE: as it is
    where the ledger has a set from M18's on; else with one made-up set
    from M18's on, M99, after the ledger's further sets, on a page of its
    own, claim-example.md: three rows of a clause, the first two holding
    the five counts of M18's form and the third the proof about the
    abstract model, two sentences of a limit, rows citing three files of
    the tree, and its table rendered."""
    further = json.loads((base / "claim-ledger.json").read_text(
        "utf-8")).get(FURTHER, [])
    if not isinstance(further, list) or any(
            milestone(set_) >= FROM_M18 for set_ in further):
        return

    def cites(path, note):
        return [{"path": path, "sha256": file_sha(REPO / path), "note": note}]
    judge = ("mvp/tests/check-restart.py", "The judge of the example's runs.")
    declaration = ("mvp/scenarios/restart/tests.json",
                   "The declaration of the example's runs.")
    model = ("model/proof/LifecycleClaims.v", "The example's rule, stated "
             "about an abstract model.")
    parts = (("In the self-test's example, each of [n] tested restarts "
              "placed again its VS domain's Image, with none of the [m] "
              "canary words left;", ["adversarial test", "emulation"], judge),
             ("each of [p] other tested restarts reached its init; each of "
              "[k] tested requests outside its grant was refused; and each "
              "of [j] tested notifications was made pending,",
              ["adversarial test"], declaration),
             ("and a rule of the example is stated about an abstract model "
              "of it.", [PROOF], model))
    sentences = ("The example is made up, and its page is no claim of the "
                 "project.", "Its rows and its page are written by the "
                 "self-test alone.")
    example = {
        "name": "M99 candidate", "page": "claim-example.md",
        "scope": "The self-test's made-up example of a further set.",
        "opensbi_commit": FIRMWARE_COMMIT.findall((REPO / PINS).read_text(
            encoding="utf-8"))[0], "candidate_tree": None,
        "claims": [{"id": f"M99-C{number:02d}", "claim": claim,
                    "methods": methods, "evidence": cites(*evidence)}
                   for number, (claim, methods, evidence) in enumerate(
                       parts, 1)],
        "non_claims": [{"id": f"M99-N{number:02d}", "sentence": sentence,
                        "note": "A made-up sentence of the example."}
                       for number, sentence in enumerate(sentences, 1)]}
    (base / example["page"]).write_text("\n".join([
        *HEADER, "", "# A made-up claim", "",
        "The self-test's example of a further set's page. Its clause:", "",
        *quoted(" ".join(part for part, _, _ in parts)), "", "Its limit:", "",
        *quoted(" ".join(sentences))]) + "\n", encoding="utf-8")
    mutate(base, "ledger", lambda data: data.update(
        {FURTHER: data.get(FURTHER, []) + [example]}))


def board_base(base, record):
    """The board cases' base (B-11), the copy of the docs BASE: as it is
    where the set has board rows; else with two made-up board rows after the
    clause rows, citing RECORD, a board record; their paragraph after the
    clause; "Under emulation, " before each sentence of the limit that
    names the emulator; and the board's diagnostic sentence at the limit's
    end, the tables rendered again."""
    def edit(data, work):
        candidate = data["candidate"]
        prefix = candidate["name"].split()[0]
        parts, sentences = candidate["claims"], candidate["non_claims"]
        for claim in ("On one board, booted from a card, the images ran,",
                      "and M-mode's record showed each hart confined."):
            parts.append({"id": f"{prefix}-C{len(parts) + 1:02d}",
                          "claim": claim, "methods": [BOARD_RUN],
                          "evidence": [{"path": record,
                                        "sha256": file_sha(REPO / record),
                                        "note": "A board record."}]})
        for row in sentences:
            if "the emulator" in row["sentence"] and \
                    not row["sentence"].startswith("Under emulation,"):
                row["sentence"] = f"Under emulation, {row['sentence']}"
        sentences.append({"id": f"{prefix}-N{len(sentences) + 1:02d}",
                          "sentence": "On the board this is diagnostic "
                                      "evidence from one board, and it is not "
                                      "hardware validation.",
                          "note": "A made-up sentence of the board base."})
        path = work / candidate["page"]
        lines = path.read_text("utf-8").splitlines()
        end = quote_spans(lines)[0][1]
        lines[end:end] = ["", *quoted(" ".join(
            row["claim"] for row in board_rows(candidate)))]
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        requote(path, -1, " ".join(row["sentence"] for row in sentences))
    if not board_rows(json.loads((base / "claim-ledger.json").read_text(
            "utf-8"))["candidate"]):
        mutate(base, "both", edit)


def board_cases(base):
    """The second set's board cases (B-11), as candidate_cases() gives its
    own, each with its base, the board base BASE, by name, and a part of the
    finding wanted (None for a variant)."""
    candidate = json.loads((base / "claim-ledger.json").read_text("utf-8"))[
        "candidate"]
    parts, page = candidate["claims"], candidate["page"]
    prefix = candidate["name"].split()[0]
    board = [number for number, part in enumerate(parts)
             if BOARD_RUN in part["methods"]]
    clause = [number for number in range(len(parts)) if number not in board]
    record = next(entry for number in board
                  for entry in parts[number]["evidence"]
                  if board_record(REPO, entry["path"]))
    plain = next(entry for number in clause
                 for entry in parts[number]["evidence"]
                 if not entry["path"].endswith("/MANIFEST.sha256"))
    lines = (base / page).read_text("utf-8").splitlines()
    first, end = quote_spans(lines)[1]
    paragraph = "\n" + "\n".join(lines[first:end]) + "\n"
    emulator = next(row["id"] for row in candidate["non_claims"]
                    if "the emulator" in row["sentence"])

    def row(number, change):
        return (parts[number]["id"], "ledger", lambda data: change(
            data["candidate"]["claims"][number]))

    def before(data):
        rows_ = data["candidate"]["claims"]
        rows_.insert(clause[-1], rows_.pop(board[0]))
        for number, row_ in enumerate(rows_, 1):
            row_["id"] = f"{prefix}-C{number:02d}"

    def limit(keep, change=None):
        """The limit's rows that KEEP holds for, the one with the emulator's
        ID changed by CHANGE, numbered again, and the page's limit written
        from them."""
        def edit(data, work):
            rows_ = [row_ for row_ in data["candidate"]["non_claims"]
                     if keep(row_["sentence"])]
            for number, row_ in enumerate(rows_, 1):
                if change and row_["id"] == emulator:
                    row_["sentence"] = change(row_["sentence"])
                row_["id"] = f"{prefix}-N{number:02d}"
            data["candidate"]["non_claims"] = rows_
            requote(work / page, -1, " ".join(row_["sentence"]
                                              for row_ in rows_))
        return edit

    def unqualified(sentence):
        rest = sentence.removeprefix("Under emulation, ")
        return rest[:1].upper() + rest[1:]

    def text(new, old):
        return ("", "text", (page, old, new))
    return [(name, expected, change, base.name, finding)
            for name, expected, change, finding in (
        ("the board base as it is", None, ("", None, None), None),
        ("a board row citing a board record and a plain file", None,
         row(board[0], lambda part: part["evidence"].append(dict(plain))),
         None),
        ("a board row with other methods beside the board's", None,
         row(board[-1], lambda part: part.update(methods=[
             *(method for method in ("adversarial test", "semantic checker")
               if method not in part["methods"]), *part["methods"]])),
         None),
        ("a board row without a board record", "candidate evidence",
         row(board[0], lambda part: part.update(evidence=[dict(plain)])),
         ": a board row cites no board record"),
        ("a clause row citing a board record", "candidate evidence",
         row(clause[-1], lambda part: part["evidence"].append(dict(record))),
         ": a row without the board method cites a board record"),
        ("a board row before a clause row", "candidate methods",
         (parts[board[0]]["id"], "ledger", before),
         ": a board row before the clause row "),
        ("a word added to the board's paragraph", "candidate page",
         text(re.sub(r"\n> ?", "\n> plainly ", paragraph, count=1),
              paragraph),
         "the board rows' parts are not the page's board paragraph"),
        ("the board's paragraph missing", "candidate page",
         text("", paragraph), "blockquotes, not three"),
        ("the board's diagnostic sentence missing", "candidate page",
         ("", "both", limit(lambda sentence: not (
             "diagnostic" in sentence and
             "not hardware validation" in sentence))),
         "the limit has no sentence that the board's evidence is "
         "diagnostic"),
        ("an emulator sentence unqualified", "candidate page",
         (emulator, "both", limit(lambda sentence: True, unqualified)),
         "names the emulator without 'Under emulation,'"))]


def remap_base(scratch):
    """M16's counts' record as tests/check-remap.py counts writes it, its
    lines written here and not by remap_lines(), in a gates' record of its
    own, remap, in a scratch repository, remapline, whose index's tree
    holds a made-up declaration and list of cases (a case with a control,
    one with no pair, and one with two controls). The record: rc.txt
    naming that tree; the expectation, its three changes; each suite's
    attempts.tsv, a run of each passing at its second attempt (after a
    refused one, and an unmet one); each attempt's judge's record but the
    refused one's; the counts' record; and MANIFEST.sha256. {the
    repository, the tree, a tree of it without the list of cases, the
    record, its lines, each judge's record's SHA-256 by its stem, and the
    writers of a judge's record and of an attempts.tsv row}."""
    columns, repo = evidence_tool().ATTEMPT_COLUMNS, scratch / "remapline"
    record, sha = repo / "remap", {}
    cases = [{"case": "c1", "pairs": [{"tests": ["t-a"],
                                       "controls": ["c-a"]}]},
             {"case": "c0"},
             {"case": "c2", "pairs": [{"tests": ["t-b"],
                                       "controls": ["c-b1", "c-b2"]}]}]
    expect = {"protocol": {"changes": [{"change": number}
                                       for number in (1, 2, 3)]}}
    data = {"tests": b'{"schema": "a made-up declaration"}\n',
            "cases": json.dumps({"cases": cases}).encode() + b"\n",
            "expect": json.dumps(expect).encode() + b"\n"}
    for name, path in REMAP_FORM["inputs"]:
        (repo / path).parent.mkdir(parents=True, exist_ok=True)
        (repo / path).write_bytes(data[name])
    git(repo, "-c", "init.defaultBranch=main", "init", "-q")
    git(repo, "add", "mvp")
    tree = git(repo, "write-tree").stdout.strip()
    git(repo, "rm", "-q", "--cached", REMAP_FORM["inputs"][1][1])
    bare = git(repo, "write-tree").stdout.strip()
    (record / REMAP_FORM["expect"]).parent.mkdir(parents=True)
    (record / REMAP_FORM["expect"]).write_bytes(data["expect"])
    (record / "rc.txt").write_text(f"candidate_tree={tree}\n",
                                   encoding="utf-8")

    def judge(directory, stem, verdict):
        """STEM's judge's record in DIRECTORY, its verdict VERDICT; its
        SHA-256."""
        text = f"fact run: {stem}\nBE_MVP_REMAP: {verdict} found=- " \
            "declared=-\n"
        (directory / f"{stem}.remap.txt").write_text(text, encoding="utf-8")
        return hashlib.sha256(text.encode()).hexdigest()

    def row(toolchain, run, attempt, verdict):
        """An attempts.tsv row, each other column's value -."""
        values = {"toolchain": toolchain, "run": run, "attempt": attempt,
                  "verdict": verdict}
        return "\t".join(values.get(column, "-") for column in columns) + "\n"
    for suite, attempts in zip(REMAP_FORM["suites"], (
            ("clang remap-k3-like 1 PASS", "gcc remap-k3-like 1 REFUSED",
             "gcc remap-k3-like 2 PASS", "gcc remap-k3-like-smepmp 1 PASS",
             "gcc two-guests 1 PASS"),
            ("gcc t-a 1 PASS", "gcc c-a 1 UNMET", "gcc c-a 2 PASS",
             "gcc t-b 1 PASS", "gcc c-b1 1 PASS", "gcc c-b2 1 PASS"))):
        (record / suite).mkdir(parents=True, exist_ok=True)
        table = "\t".join(columns) + "\n" + "".join(
            row(*words.split()) for words in attempts)
        (record / suite / "attempts.tsv").write_text(table, encoding="utf-8")
        for toolchain, run, attempt, verdict in map(str.split, attempts):
            if verdict != "REFUSED" and run != "two-guests":
                stem = f"{toolchain}-{run}.{attempt}"
                sha[stem] = judge(record / suite, stem, verdict)
    lines = ["schema=be-mvp-remap-counts-v1"] + [
        f"{name}_sha256={hashlib.sha256(data[name]).hexdigest()}"
        for name in ("tests", "cases", "expect")] + [
        f"changes 3 {stem} {sha[stem]}" for stem in (
            "clang-remap-k3-like.1", "gcc-remap-k3-like.2",
            "gcc-remap-k3-like-smepmp.1")] + [
        f"{word} {case} {test} {stem} {sha[stem]}"
        for word, case, test, stem in (
            ("failure", "c1", "t-a", "gcc-t-a.1"),
            ("paired", "c1", "t-a", "gcc-c-a.2"),
            ("failure", "c2", "t-b", "gcc-t-b.1"),
            ("paired", "c2", "t-b", "gcc-c-b1.1"),
            ("paired", "c2", "t-b", "gcc-c-b2.1"))] + [
        "BE_MVP_REMAP_COUNTS: changes=9 failures=2"]
    (record / REMAP_COUNTS).parent.mkdir(parents=True)
    (record / REMAP_COUNTS).write_text("\n".join(lines) + "\n",
                                       encoding="utf-8")
    evidence_tool().write_manifest(record)
    return {"repo": repo, "tree": tree, "bare": bare, "record": record,
            "lines": lines, "sha": sha, "judge": judge, "row": row}


def restart_judge():
    """tests/check-restart.py at this tree, loaded by path once, for the
    self-test alone: its counter writes restart_base()'s counts' record,
    and its forms are those that the restart form freezes."""
    name = "be_mvp_check_restart"
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(
            name, REPO / "mvp" / "tests" / "check-restart.py")
        sys.modules[name] = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sys.modules[name])
    return sys.modules[name]


def restart_base(scratch):
    """M18's counts' record as tests/check-restart.py counts writes it,
    written by that counter itself (restart_judge()'s counts_record(), its
    images not bound) on runs made up here, in a gates' record of its own,
    restart, in a scratch repository, restartline, whose index's tree
    holds a made-up declaration (t-stop, STOP alone, on two machines, its
    window the placed one; t-call, no switch; c-x, STOP and another
    switch; h-x, of case 16) and list of cases. The record: rc.txt naming
    that tree; under host/, the expectation, images.sha256, each suite's
    summary.txt and attempts.tsv, and the log references, as
    tools/evidence.py bundles them (restart's seven own runs, three of
    them counted, gcc/restart-k3-like at its second attempt after a
    MARGIN one, sharing a console with p, none, k, and j units, a lone CR
    among its line ends, and the four on rva23 and plic boundary-off; the
    rows' runs: t-stop's n and m units, t-call's k and j, a j not taken,
    and a p that no test row counts); each counted attempt's console and
    judge's record; each attempt's boundary record (an on run's in its PMP
    mode, as its attempts.tsv row says); t-stop's reference, its pin, and
    its attempts' result.json naming it; the counts' record; and
    MANIFEST.sha256. {the repository, the tree, a tree of it without
    the declaration, the record, its lines, the counter's findings, the
    rows, and the bytes of the declaration}."""
    form, judge, repo = RESTART_FORM, restart_judge(), scratch / "restartline"
    columns, record, build = evidence_tool().ATTEMPT_COLUMNS, \
        repo / "restart", repo / "build"
    rows = [{"name": "t-stop", "switches": ["STOP"], "machines": [
        "k3-like", "k3-like-smepmp"], "cases": ["c1"],
             "oracle": {"window": "placed"}},
            {"name": "t-call", "switches": [], "machines": ["k3-like"],
             "cases": ["c2"]},
            {"name": "c-x", "switches": ["STOP", "SEED"],
             "machines": ["k3-like"], "cases": ["c1"]},
            {"name": "h-x", "switches": [], "machines": ["k3-like"],
             "cases": ["attackers"]}]
    g0, g1 = prefixes = ["BE_MVP_G0: ", "BE_MVP_G1: "]
    data = {"tests": json.dumps({"schema": "a made-up declaration",
                                 "rows": rows}, indent=1).encode() + b"\n",
            "cases": b'{"cases": "a made-up list"}\n',
            "expect": json.dumps({"domains": [{"prefix": prefix} for prefix
                                              in prefixes]}).encode() + b"\n"}
    for name, path in form["inputs"]:
        (repo / path).parent.mkdir(parents=True, exist_ok=True)
        (repo / path).write_bytes(data[name])
    git(repo, "-c", "init.defaultBranch=main", "init", "-q")
    git(repo, "add", "mvp")
    tree = git(repo, "write-tree").stdout.strip()
    git(repo, "rm", "-q", "--cached", form["inputs"][0][1])
    bare = git(repo, "write-tree").stdout.strip()
    mgmt = "BE_MVP:MGMT hart=0 domain={} run={} seq={} fid={} target={} " \
        "target_run={}{} result={} target_state={} ticks=0x10 service=0x20"
    start = [f"{g0}MVPINIT 01 START guest=0 pid=1",
             f"{g1}MVPINIT 01 START guest=1 pid=1"]
    restarted = "BE_MVP:12 DOMAIN_RESTARTED hart=2 domain=1 run={} by={} " \
        "refused=0"
    consoles = {"own": start[:1] + [
        f"{g1}a line of its guest's\rand its next, after a lone CR",
        start[1], restarted.format(2, 0), start[1],
        mgmt.format(0, 1, 1, "restart", 1, 2, "", -4, "-"),
        f"{g0}MVPINIT 23 DONE n=1 fid=3 error=-4 value=0x0 expect=-4 ok=1 "
        "count=1 time=1",
        mgmt.format(0, 1, 2, "notify", 1, 2, " bits=0x5", 0, "running"),
        "BE_MVP:NOTICE hart=2 domain=1 run=2 from=0 from_run=1 bits=0x2 "
        "result=pending ticks=0x10 service=0x20",
        f"{g1}MVPINIT 24 TAKE seq=1 time=2 sip=0x2 error=0 bits=0x5",
        f"{g1}MVPINIT 23 DONE n=2 fid=5 error=0 value=0x2 expect=0 ok=1 "
        "count=2 time=3", restarted.format(3, 0), "BE_MVP:14 SHUTDOWN"],
        "t-stop": start + [
            f"{g1}MVPINIT 22 RESTART fill memory words=4096 time=1",
            f"{g1}MVPINIT 22 RESTART fill page=0x84000000 words=512 time=2",
            "BE_MVP:DETAIL domain=1 hart=2 register=stop point=completion"],
        "t-call": start + [
            restarted.format(2, 1), start[1],
            mgmt.format(1, 2, 1, "pause", 0, 1, "", -4, "-"),
            f"{g1}MVPINIT 23 DONE n=1 fid=0 error=-4 value=0x0 expect=-4 "
            "ok=1 count=1 time=1",
            mgmt.format(1, 2, 2, "notify", 0, 1, " bits=0x1", 0, "running"),
            "BE_MVP:14 SHUTDOWN"]}
    consoles = {name: ("\r\n".join(text) + "\r\n").encode()
                for name, text in consoles.items()}
    images = {}
    for path, text in (("clang/restart/be-mvp-boot.elf", "clang's"),
                       ("gcc/restart/be-mvp-boot.elf", "gcc's"),
                       ("gcc/restart-tests/t-stop/be-mvp-boot.elf", "t-stop"),
                       ("gcc/restart-tests/t-stop/be-mvp.elf", "its monitor"),
                       ("gcc/restart-tests/t-stop/be-mvp-boot.img", "its img"),
                       ("gcc/restart-tests/t-call/be-mvp-boot.elf", "t-call")):
        (build / path).parent.mkdir(parents=True, exist_ok=True)
        (build / path).write_text(f"{text}\n", encoding="utf-8")
        images[path] = file_sha(build / path)
    reference = {"elf_sha256": images["gcc/restart-tests/t-stop/be-mvp.elf"],
                 "boot_image_sha256": images[
                     "gcc/restart-tests/t-stop/be-mvp-boot.img"],
                 "ranges": [{"domain": None, "object": "monitor-text",
                             "base": "0x0000000102000000", "length":
                             "0x000000000000c000", "digest": "a" * 64}] + [
                     {"domain": domain, "object": item, "base": base,
                      "length": "0x0000000000001000", "digest": digit * 64}
                     for domain, item, base, digit in (
                         (1, "device-tree", "0x0000000117e00000", "d"),
                         (1, "kernel-image", "0x0000000114200000", "e"),
                         (0, "kernel-image", "0x0000000104200000", "f"))]}
    references = build / "restart-tests" / "references" / "gcc"
    references.mkdir(parents=True)
    (references / "t-stop.json").write_text(json.dumps(reference, indent=1)
                                            + "\n", encoding="utf-8")
    (references / "t-stop.sha256").write_text(
        f"{file_sha(references / 't-stop.json')}  t-stop.json\n",
        encoding="utf-8")
    suites = {"own": build / "qemu" / "suite",
              "tests": build / "qemu" / "restart-tests"}
    for suite, attempts in (("own", (
            "clang restart-k3-like 1 PASS on own clang/restart",
            "clang restart-plic 1 PASS off - variants/clang/restart-off",
            "clang restart-rva23 1 PASS off - variants/clang/restart-off",
            "gcc restart-k3-like 1 MARGIN on own gcc/restart",
            "gcc restart-k3-like 2 PASS on own gcc/restart",
            "gcc restart-k3-like-smepmp 1 PASS on own gcc/restart",
            "gcc restart-plic 1 PASS off - variants/gcc/restart-off",
            "gcc restart-rva23 1 PASS off - variants/gcc/restart-off",
            "gcc two-guests 1 PASS on - gcc/two-guests")), ("tests", (
                "gcc t-stop 1 PASS on t-stop gcc/restart-tests/t-stop",
                "gcc t-stop-smepmp 1 PASS on t-stop gcc/restart-tests/t-stop",
                "gcc t-call 1 PASS on t-call gcc/restart-tests/t-call",
                "gcc c-x 1 PASS on - gcc/restart-tests/c-x",
                "gcc h-x 1 PASS on - gcc/restart-tests/h-x"))):
        directory, table, said = suites[suite], [], {}
        directory.mkdir(parents=True)
        for chain, run, attempt, verdict, boundary, console, image in map(
                str.split, attempts):
            stem = f"{chain}-{run}.{attempt}"
            elf = f"{image}/be-mvp-boot.elf"
            pmp = "-" if boundary == "off" else "smepmp" if run.endswith(
                "-smepmp") else "plain"
            (directory / f"{stem}.boundary.txt").write_text(
                judge.OFF_RECORD if boundary == "off" else
                f"BE_MVP_BOUNDARY: PASS image={run} pair=restart "
                f"pmp_mode={pmp} control_hart=confined harts=0:confined\n",
                encoding="utf-8")
            if console != "-":
                (directory / f"{stem}.console.log").write_bytes(
                    consoles[console])
                (directory / f"{stem}.restart.txt").write_text(
                    f"fact run: {stem}\nBE_MVP_RESTART: {verdict} "
                    "findings=0\n", encoding="utf-8")
            if console == "t-stop":
                (directory / f"{stem}.result.json").write_text(json.dumps(
                    {"log": {"reference": file_sha(references /
                                                   "t-stop.json")}}) + "\n",
                    encoding="utf-8")
            values = {"toolchain": chain, "run": run, "attempt": attempt,
                      "verdict": verdict, "boundary": boundary, "elf": elf,
                      "pmp_mode": pmp,
                      "elf_sha256": images.get(elf, "0" * 64),
                      "capture_sha256": hashlib.sha256(consoles.get(
                          console, b"")).hexdigest()}
            table.append("\t".join(values.get(column, "-")
                                   for column in columns))
            said[(chain, run)] = (verdict, attempt)
        (directory / "attempts.tsv").write_text("\n".join(
            ["\t".join(columns)] + table) + "\n", encoding="utf-8")
        (directory / "summary.txt").write_text("".join(
            f"BE_MVP_QEMU[{chain}/{run}]: {verdict} attempts={attempt} "
            "refused=0\n" for (chain, run), (verdict, attempt) in
            said.items()) + f"BE_MVP_QEMU: PASS runs={len(said)} "
            f"attempts={len(table)} refused=0\n", encoding="utf-8")
    lines, wrong = judge.counts_record(
        {row["name"]: row for row in rows}, suites["tests"], suites["own"],
        references, prefixes, bind=False)
    lines = [f"schema={judge.COUNTS_SCHEMA}"] + [
        f"{name}_sha256={hashlib.sha256(data[name]).hexdigest()}"
        for name in ("tests", "cases", "expect")] + [
            judge.COUNTS_RULE] + lines
    for source, target in (
            (suites["own"], "qemu"), (suites["tests"], "qemu/restart-tests"),
            (references, "restart-tests/references/gcc")):
        shutil.copytree(source, record / "host" / target)
    (record / form["expect"]).parent.mkdir(parents=True)
    (record / form["expect"]).write_bytes(data["expect"])
    (record / "host" / "images.sha256").write_text("".join(
        f"{digest}  {path}\n" for path, digest in sorted(images.items())),
        encoding="utf-8")
    (record / RESTART_COUNTS).parent.mkdir(parents=True)
    (record / RESTART_COUNTS).write_text("\n".join(lines) + "\n",
                                         encoding="utf-8")
    (record / "rc.txt").write_text(f"candidate_tree={tree}\n",
                                   encoding="utf-8")
    evidence_tool().write_manifest(record)
    return {"repo": repo, "tree": tree, "bare": bare, "record": record,
            "lines": lines, "wrong": wrong, "rows": rows,
            "tests": data["tests"]}


def restart_cases(scratch, shallow, run, only):
    """M18's counts' cases (the counts check alone), cases of
    candidate_direct_cases(), whose RUN and ONLY they use: 5.5's clause in
    a set named M18 candidate, each count its letter or a figure in groups
    of three, its spans and kinds held; M18's counts in the other forms'
    clauses, and held to their records (SCRATCH's, which that function
    made); restart_base()'s record, which the judge's counter wrote, and
    copies of it, each with one thing changed, where git runs and where it
    cannot; its tree absent from SHALLOW; and the form's frozen values, the
    judge's at this tree."""
    restart, form, judge = restart_base(scratch), RESTART_FORM, \
        restart_judge()
    lines, tree, repo = restart["lines"], restart["tree"], restart["repo"]
    out = [("M18's counts' record: restart_base()'s runs, which the judge's "
            "counter takes", "PASS", "FAIL" if restart["wrong"] else "PASS",
            restart["wrong"], f"lines={len(lines)}", "lines=35")]
    said = ("In the `restart` scenario, in the tested runs under emulation "
            "and with honest HS code, each of {} tested restarts, stopped at "
            "its completion point, had placed again its VS domain's kernel "
            "Image and device tree as measured at launch, read there by a "
            "witness outside the monitor, with none of the {} canary words "
            "that its earlier run wrote in its window and its response page "
            "left; each of {} other tested restarts reached its new run's "
            "init; each of {} tested requests outside its grant was "
            "refused; and each of {} tested notifications was made pending "
            "only at the receiver that the sealed configuration binds.")
    others, init = "each of {} other tested restarts reached its new " \
        "run's init", "each of {} tested requests outside its grant was " \
        "refused"
    swapped = said.replace(others, "@").replace(init, others).replace(
        "@", init)
    kinds, give = ", ".join(RESTART_KINDS), \
        "the candidate's tree and the gates' record give"

    def clause(tokens, record_=None, text=said):
        """A clause row of TEXT, its counts TOKENS, citing RECORD_."""
        return {"id": "M18-C01", "methods": ["emulation"],
                "claim": text.format(*tokens.split()), "evidence": [
                    {"path": f"{record_}/MANIFEST.sha256"}] * bool(record_)}

    def neither(token, kind):
        return f"the count {token} of {kind} is neither " \
            f"{form['placeholder'](kind)} nor {form['number']}"

    def counted(*places):
        """The finding that the clause counts the kinds at PLACES of the
        form's order, and not the form's."""
        return "the clause counts " + ", ".join(list(RESTART_KINDS)[place]
                                                for place in places) + \
            f", not {kinds} once each, in that order"
    letters, totals = "[n] [m] [p] [k] [j]", "2 9,216 3 4 7"
    for name, tokens, record_, text, wanted, *named in (
            ("each its letter while no row cites a gates' record", letters,
             None, said, "slots=5 record=none"),
            ("a figure while no row cites a gates' record",
             "2 [m] [p] [k] [j]", None, said, "the count 2 of tested "
             "restarts is given while no clause row cites a gates' record"),
            ("a figure in groups of three while no row cites one",
             "[n] 9,216 [p] [k] [j]", None, said, "the count 9,216 of canary "
             "words is given while no clause row cites a gates' record"),
            ("another kind's letter", "[n] [n] [p] [k] [j]", None, said,
             neither("[n]", "canary words")),
            ("a figure without its groups", "[n] 9216 [p] [k] [j]", None,
             said, neither("9216", "canary words")),
            ("a figure whose groups are not of three", "[n] 92,16 [p] [k] "
             "[j]", None, said, neither("92,16", "canary words")),
            ("a count 0", "0 [m] [p] [k] [j]", None, said,
             neither("0", "tested restarts")),
            ("no count at all", "", None, "In the `restart` scenario, the "
             "tested runs passed.", f"the clause counts none, not {kinds} "
             "once each, in that order"),
            ("no count at all in M16's clause", "", None, "The tested runs "
             "passed.", "slots=0", "M16 candidate"),
            ("the kinds out of order", "[n] [m] [k] [p] [j]", None, swapped,
             counted(0, 1, 3, 2, 4)),
            ("the none-of span gone", "[n] [p] [k] [j]", None, said.replace(
                "none of the {} canary words", "the canary words"),
             counted(0, 2, 3, 4)),
            ("an each of ... canary words that is no count", letters, None,
             said[:-1] + "; and each of [m] canary words was read.",
             "'each of [m] canary words was read' is no count of the "
             "clause"),
            ("a none-of span that is no count", letters, None, said[:-1] +
             "; and none of the [m] other canary words was read.", "'none "
             "of the [m] other canary words was read' is no count of the "
             "clause"),
            ("a span with a figure in groups of three that is no count",
             letters, None, said[:-1] + "; and each of 1,234 tested pages "
             "was read.", "'each of 1,234 tested pages was read' is no count "
             "of the clause"),
            ("M16's count in M18's clause", letters, None, said[:-1] +
             "; and each of [n] tested changes was made.", "'each of [n] "
             "tested changes was made' is no count of the clause"),
            ("M15's count in M18's clause", letters, None, said[:-1] +
             "; and each of [n] tested requests was made.", "'each of [n] "
             "tested requests was made' is no count of the clause"),
            ("M18's count in M16's clause", "[n]", None, "each of {} tested "
             "restarts,", "'each of [n] tested restarts' is no count of the "
             "clause", "M16 candidate"),
            ("M18's count in M15's clause", "[n]", None, "each of {} tested "
             "restarts,", "'each of [n] tested restarts' is no count of the "
             "clause", "M15 candidate"),
            ("M18's counts held to the device path's record", totals,
             "counts", said, f"counts/{RESTART_COUNTS}: {form['expect']} is "
             "missing"),
            ("M18's counts held to a remap counts' record", totals,
             "remapline/remap", said, f"remapline/remap/{RESTART_COUNTS}: "
             f"{form['expect']} is missing")):
        passes = wanted.startswith("slots=")
        out.append((f"M18's clause: {name} (the counts check alone)",
                    "PASS" if passes else "FAIL", *only(run(
                        check_candidate_counts, {"repo": scratch, "set": {
                            "name": (named or ["M18 candidate"])[0],
                            "claims": [clause(tokens, record_, text)]}}),
                        None if passes else wanted), wanted if passes else
                    None))
    # M18's counts' record, derived again (the counts check alone), on
    # restart_base()'s record and on copies of it, each with one thing
    # changed: taken where it is the derived lines, where git runs and where
    # it cannot (then the lines that the record alone gives); else refused,
    # by its first line that is not the derived one, or by why a line
    # cannot be derived.
    own, tests = form["suites"]
    other, elf = hashlib.sha256(b"another file\n").hexdigest(), \
        "gcc/restart-tests/t-stop/be-mvp-boot.elf"
    images = dict(line_.split("  ", 1)[::-1] for line_ in (
        restart["record"] / "host/images.sha256").read_text(
            "utf-8").splitlines())
    judged, declared = f"{tests}/gcc-t-call.1.restart.txt", \
        restart["tests"].decode()
    moved = "fact run: another\nBE_MVP_RESTART: PASS findings=0\n"

    def again(name, given=None, change=None, late=None):
        """restart's record as NAME: its counts' record's lines GIVEN, CHANGE
        (of its directory) made, its manifest written again, then LATE
        made."""
        directory = repo / name
        shutil.copytree(restart["record"], directory)
        if given is not None:
            (directory / RESTART_COUNTS).write_text("\n".join(given) + "\n",
                                                    encoding="utf-8")
        for step in (change, evidence_tool().write_manifest, late):
            if step:
                step(directory)
        return name

    def put(path, text=None):
        """A change: the file PATH removed, or written as TEXT."""
        def change(directory):
            if text is None:
                (directory / path).unlink()
            else:
                (directory / path).write_text(text, encoding="utf-8")
        return change

    def rewrite(path, *pairs):
        """A change: in the file PATH, each OLD of PAIRS made NEW."""
        def change(directory):
            text = (directory / path).read_text("utf-8")
            for old, new in pairs:
                text = text.replace(old, new)
            (directory / path).write_text(text, encoding="utf-8")
        return change

    def console(suite, old, new):
        """A change: OLD made NEW in each console of SUITE that holds it
        (the own runs' share one text), each attempt's capture digest in
        attempts.tsv made its console's again."""
        def change(directory):
            table = directory / suite / "attempts.tsv"
            text = table.read_text("utf-8")
            for path in sorted((directory / suite).glob("*.console.log")):
                was = path.read_bytes()
                path.write_bytes(was.replace(old.encode(), new.encode()))
                text = text.replace(hashlib.sha256(was).hexdigest(),
                                    file_sha(path))
            table.write_text(text, encoding="utf-8")
        return change

    def cell(suite, stem, column, value):
        """A change: SUITE's attempts.tsv, STEM's row (chain-run.attempt),
        its COLUMN VALUE."""
        def change(directory):
            table = directory / suite / "attempts.tsv"
            head, *rows = table.read_text("utf-8").splitlines()
            keys, fixed = head.split("\t"), [head]
            for row in rows:
                values = dict(zip(keys, row.split("\t")))
                if "{toolchain}-{run}.{attempt}".format(**values) == stem:
                    values[column] = value
                fixed.append("\t".join(values[key] for key in keys))
            table.write_text("\n".join(fixed) + "\n", encoding="utf-8")
        return change

    def refer(edit, judged=True):
        """A change: t-stop's log reference EDIT(ed), its pin made again,
        and (JUDGED) its attempts' result.json naming it."""
        def change(directory):
            place = directory / form["references"]
            reference = json.loads((place / "t-stop.json").read_text("utf-8"))
            edit(reference)
            (place / "t-stop.json").write_text(json.dumps(reference) + "\n",
                                               encoding="utf-8")
            digest = file_sha(place / "t-stop.json")
            (place / "t-stop.sha256").write_text(f"{digest}  t-stop.json\n",
                                                 encoding="utf-8")
            for stem in ("gcc-t-stop.1", "gcc-t-stop-smepmp.1") * judged:
                (directory / tests / f"{stem}.result.json").write_text(
                    json.dumps({"log": {"reference": digest}}) + "\n",
                    encoding="utf-8")
        return change

    def steps(*changes):
        """A change: each of CHANGES, in turn."""
        def change(directory):
            for step in changes:
                step(directory)
        return change

    def relist(path, sha=None):
        """A late change: the manifest's line of PATH left out, or (SHA)
        listing another SHA-256."""
        def late(directory):
            listed = directory / "MANIFEST.sha256"
            listed.write_text("".join(
                line_ if not line_.endswith(f"  {path}\n") else
                f"{sha}  {path}\n" * bool(sha) for line_ in listed.read_text(
                    "utf-8").splitlines(True)), encoding="utf-8")
        return late

    def linked(within):
        """A change: t-call's judge's record a symbolic link to a copy of
        it, WITHIN the record or beside it."""
        def change(directory):
            path = directory / judged
            target = path.with_name(f"{path.name}.copy") if within else \
                directory.with_name(f"{directory.name}.copy")
            shutil.copyfile(path, target)
            path.unlink()
            path.symlink_to(target.resolve())
        return change

    def outside(directory):
        """The rows' log references a symbolic link to a copy of them
        beside the record."""
        place, target = directory / form["references"], directory.with_name(
            f"{directory.name}.references")
        shutil.copytree(place, target)
        shutil.rmtree(place)
        place.symlink_to(target.resolve())

    def tree_with(text):
        """A tree of restart's repository: TEXT its declaration (its index
        then as it was)."""
        was, blob = git(repo, "write-tree").stdout.strip(), git(
            repo, "hash-object", "-w", "--stdin", stdin=text).stdout.strip()
        git(repo, "update-index", "--add", "--cacheinfo",
            f"100644,{blob},{form['inputs'][0][1]}")
        made = git(repo, "write-tree").stdout.strip()
        git(repo, "read-tree", was)
        return made

    def edited(number, line_):
        return lines[:number - 1] + [line_] + lines[number:]

    def at(number, got, source=give, want=None):
        """The finding that the record's line NUMBER is GOT, where SOURCE
        gives WANT (the record's own line NUMBER, unless given)."""
        return (f"its line {number} is {got!r}, where {source} "
                f"{lines[number - 1] if want is None else want!r}")

    def names(keys):
        return " ".join(map("/".join, keys))
    unpassed, gates = "PASS: no attempt that passed, its judge's record " \
        "too", "the gates' record gives"
    apart_on = "apart gcc/t-call reason=boundary-off switches=-"
    stop_line = "BE_MVP:DETAIL domain=1 hart=2 register=stop " \
        "point=completion"
    summary = f"{own}/summary.txt"
    agree = "no attempt whose attempts.tsv row, boundary record, and " \
        "declared boundary ({}) agree"
    on_record, plic, called = (restart["record"] / tests /
                               "gcc-t-call.1.boundary.txt").read_text(
        "utf-8"), "clang-restart-plic.1", \
        "gcc/restart-tests/t-call/be-mvp-boot.elf"
    forged = steps(cell(tests, "gcc-t-call.1", "boundary", "off"),
                   cell(tests, "gcc-t-call.1", "pmp_mode", "-"),
                   put(f"{tests}/gcc-t-call.1.boundary.txt",
                       judge.OFF_RECORD))
    made_on = (cell(own, plic, "boundary", "on"),
               cell(own, plic, "pmp_mode", "plain"))
    cases = [
        ("the record as the counter writes it", "restart", None, tree,
         "slots=5 record=restart"),
        ("where git cannot run, the record as the counter writes it",
         "restart", "no repository", tree,
         "slots=5 record=restart inputs=unchecked (no git)"),
        ("a count that is not its total", "restart", None, tree, "the count "
         "4 of other tested restarts is not the record's total 3",
         "2 9,216 4 4 7"),
        ("a letter once a row cites the record", "restart", None, tree,
         "the count [p] of other tested restarts is not the record's total "
         "3", "2 9,216 [p] 4 7"),
        ("its total, without its groups", "restart", None, tree, neither(
            "9216", "canary words"), "2 9216 3 4 7"),
        *((f"its {kind} line {name}", again(f"restart-{kind}-{name}", (
            lines[:number - 1] + lines[number:], lines[:number] + lines[
                number - 1:])[name == "twice"]), None, tree, at(
                    number + (name == "twice"), lines[number - (
                        name == "twice")])) for number, kind in (
            (27, "n"), (28, "m"), (12, "p"), (13, "none"), (14, "k"),
            (15, "j")) for name in ("missing", "twice")),
        *((f"its line {number}, {old.strip()[:16]} made {new.strip()[:16]}",
           again(f"restart-line-{number}-{index}", edited(
               number, lines[number - 1].replace(old, new))), None, tree,
           at(number, lines[number - 1].replace(old, new)))
          for index, (number, old, new) in enumerate((
              (1, "restart", "remap"), (2, lines[1][13:], other),
              (3, lines[2][13:], other), (4, lines[3][14:], other),
              (5, "case 16", "case 17"),
              (6, "boundary-off", "case-16"), (11, "case-16", "switch"),
              (12, " entry=6", " entry=7"),
              (13, " restarted=13", " restarted=12"),
              (14, " account=8", " account=9"),
              (14, " fid=restart", " fid=pause"),
              (15, " taken=11", " taken=12"), (16, "how=notice",
                                               "how=notify"),
              (27, " run=2", " run=3"), (27, "e" * 64, "f" * 64),
              (28, " line=3", " line=4"), (34, " taken=-", " taken=8"),
              (35, " p=3", " p=4"), (35, "m=9216", "m=9217"),
              (35, "taken=6", "taken=5"), (35, "apart=6", "apart=7")))),
        ("its last line left out", again("restart-unfinished", lines[:34]),
         None, tree, f"its line 35 is no line, where {give} {lines[34]!r}"),
        ("a line after its last line", again("restart-after", lines + [
            lines[34]]), None, tree,
         f"its line 36 is {lines[34]!r}, where {give} no line"),
        ("two lines exchanged", again("restart-exchanged", lines[:14] + [
            lines[15], lines[14]] + lines[16:]), None, tree,
         at(15, lines[15])),
        ("no newline after its last line", again("restart-unended", change=put(
            RESTART_COUNTS, "\n".join(lines))), None, tree,
         "its last line has no newline at its end"),
        ("where git cannot run, a head digest not of its form", again(
            "restart-head", edited(2, "tests_sha256=0")), "no repository",
         tree, at(2, "tests_sha256=0", gates, "tests_sha256=<the SHA-256 "
                  f"of {form['inputs'][0][1]} in the candidate's tree>")),
        ("where git cannot run, a line left out", "restart-none-missing",
         "no repository", tree, at(13, lines[13], gates)),
        ("where git cannot run, an apart line left out", again(
            "restart-c-x", lines[:9] + lines[10:]), "no repository", tree,
         f"gcc/c-x {unpassed}"),
        ("where git cannot run, a run put apart as boundary-off whose "
         "attempt's boundary is on", again("restart-on", lines[:11] + [
             apart_on] + lines[11:32] + [lines[34]]), "no repository", tree,
         at(12, apart_on, gates)),
        ("a row's run made off, its attempts.tsv row and its boundary "
         "record both", again("restart-off", change=forged), None, tree,
         f"gcc/t-call PASS: {agree.format('on')}"),
        ("where git cannot run, a row's run made off, its attempts.tsv row "
         "and its boundary record both", "restart-off", "no repository",
         tree, at(12, lines[11], gates, apart_on)),
        ("an off own run's boundary record, its attempts.tsv row saying on",
         again("restart-plic-on", change=steps(*made_on)), None, tree,
         f"clang/restart-plic PASS: {agree.format('off')}"),
        ("an own run of the off copy made on, its attempts.tsv row and its "
         "boundary record both", again("restart-plic-made", change=steps(
             *made_on, put(f"{own}/{plic}.boundary.txt", on_record))), None,
         tree, f"clang/restart-plic PASS: {agree.format('off')}"),
        ("an off own run whose boundary record is an on run's", again(
            "restart-plic-record", change=put(f"{own}/{plic}.boundary.txt",
                                              on_record)), None, tree,
         f"clang/restart-plic PASS: {agree.format('off')}"),
        ("an on row's run whose boundary record is an off run's", again(
            "restart-t-call-record", change=put(
                f"{tests}/gcc-t-call.1.boundary.txt", judge.OFF_RECORD)),
         None, tree, f"gcc/t-call PASS: {agree.format('on')}"),
        ("an off own run's attempts.tsv row with a PMP mode", again(
            "restart-plic-pmp", change=cell(own, plic, "pmp_mode", "plain")),
         None, tree, f"clang/restart-plic PASS: {agree.format('off')}"),
        ("where git cannot run, an attempts.tsv boundary neither on nor off",
         again("restart-maybe", change=cell(tests, "gcc-t-call.1",
                                            "boundary", "maybe")),
         "no repository", tree, f"gcc/t-call PASS: {agree.format('unread')}"),
        ("a boundary record in another PMP mode than its attempts.tsv row's",
         again("restart-pmp", change=put(
             f"{tests}/gcc-t-call.1.boundary.txt", on_record.replace(
                 "pmp_mode=plain", "pmp_mode=smepmp"))), None, tree,
         f"gcc/t-call PASS: {agree.format('on')}"),
        ("an own run missing", again("restart-own-missing", change=rewrite(
            summary, ("BE_MVP_QEMU[clang/restart-k3-like]: PASS attempts=1 "
                      "refused=0\n", ""), ("runs=8", "runs=7"))), None, tree,
         f"{summary} names restart's own runs {names(form['own'][1:])}, "
         f"not the form's {names(form['own'])}"),
        ("an own run more", again("restart-own-more", change=rewrite(
            summary, ("BE_MVP_QEMU: PASS runs=8", "BE_MVP_QEMU[gcc/restart-x"
                      "]: PASS attempts=1 refused=0\nBE_MVP_QEMU: PASS "
                      "runs=9"))), None, tree,
         f"{summary} names restart's own runs "
         f"{names(form['own'] + (('gcc', 'restart-x'),))}, not the form's "
         f"{names(form['own'])}"),
        ("a summary naming a run twice", again(
            "restart-own-twice", change=rewrite(summary, (
                "BE_MVP_QEMU: PASS runs=8", "BE_MVP_QEMU[gcc/two-guests]: "
                "PASS attempts=1 refused=0\nBE_MVP_QEMU: PASS runs=9"))),
         None, tree, f"{summary} names a run twice, or does not end in its "
         "PASS line over its 9 runs"),
        ("a summary naming an attempt that did not pass", again(
            "restart-margin", change=rewrite(summary, (
                "restart-k3-like]: PASS attempts=2", "restart-k3-like]: PASS "
                "attempts=1"))), None, tree,
         f"gcc/restart-k3-like {unpassed}"),
        ("a run that no row declares", again(
            "restart-undeclared", change=rewrite(f"{tests}/summary.txt", (
                "BE_MVP_QEMU: PASS runs=5", "BE_MVP_QEMU[gcc/t-other]: PASS "
                "attempts=1 refused=0\nBE_MVP_QEMU: PASS runs=6"))), None,
         tree, "gcc/t-other is not a row's run"),
        ("a row's run that the suite lacks", again(
            "restart-absent", change=rewrite(f"{tests}/summary.txt", (
                "BE_MVP_QEMU[gcc/t-call]: PASS attempts=1 refused=0\n", ""),
                ("runs=5", "runs=4"))), None, tree,
         f"gcc/t-call absent: {agree.format('on')}"),
        ("an attempt that did not pass", again("restart-failed", change=cell(
            tests, "gcc-t-call.1", "verdict", "FAIL")), None, tree,
         f"gcc/t-call {unpassed}"),
        ("an attempts.tsv without its boundary column", again(
            "restart-columns", change=rewrite(f"{tests}/attempts.tsv", (
                "\tboundary", "\tbounds"))), None, tree,
         f"{tests}/attempts.tsv is missing a column of toolchain, run, "
         "attempt, verdict, capture_sha256, elf, elf_sha256, boundary, "
         "pmp_mode"),
        *((f"a judge's record {name}", again(
            f"restart-judge-{index}", change=change), None, tree,
           f"gcc/t-call {unpassed}") for index, (name, change) in enumerate((
               ("missing", put(judged)),
               ("that is a symbolic link to a copy beside the record",
                linked(False)),
               ("that is a symbolic link to a copy within the record",
                linked(True)),
               ("that does not pass", put(judged, "fact run: gcc-t-call.1\n"
                                          "BE_MVP_RESTART: FAIL findings=1\n")
                ), ("that passes with a finding", put(
                    judged, "fact run: gcc-t-call.1\nBE_MVP_RESTART: PASS "
                    "findings=1\n")), ("with no newline after its last line",
                                       put(judged, moved[:-1]))))),
        ("a judge's record that the manifest does not list", again(
            "restart-unlisted", late=relist(judged)), None, tree,
         f"{judged} is not listed with its SHA-256 in the record's "
         "MANIFEST.sha256"),
        ("a judge's record listed with another SHA-256", again(
            "restart-relisted", late=relist(judged, other)), None, tree,
         f"{judged} is not listed with its SHA-256 in the record's "
         "MANIFEST.sha256"),
        ("a judge's record whose SHA-256 is not its lines'", again(
            "restart-moved", change=put(judged, moved)), None, tree, at(
                33, lines[32], want=lines[32].replace(
                    lines[32].split()[2], hashlib.sha256(
                        moved.encode()).hexdigest()))),
        ("a console that is not its attempt's capture", again(
            "restart-capture", change=rewrite(
                f"{tests}/gcc-t-call.1.console.log", ("SHUTDOWN", "ENDED"))),
         None, tree, f"{tests}/gcc-t-call.1.console.log is not its "
         "attempt's capture"),
        ("an account of another FID", again("restart-fid", change=console(
            own, "DONE n=1 fid=3", "DONE n=1 fid=0")), None, tree,
         "clang-restart-k3-like.1: k: VS domain 0's run 1: the audit line 7 "
         "(restart) and its account 8 (FID 0) differ"),
        ("a refused audit line without its account", again(
            "restart-account", change=console(own, "fid=3 error=-4",
                                              "fid=3 error=0")), None, tree,
         "clang-restart-k3-like.1: k: VS domain 0's run 1 has 1 refused "
         "audit lines and 0 DENIED accounts"),
        ("a stop in a row without STOP", again("restart-unstopped",
                                               change=console(
            tests, "BE_MVP:14 SHUTDOWN", stop_line)), None, tree,
         "gcc-t-call.1: a stop's DETAIL line in a row without STOP"),
        ("two stops", again("restart-stops", change=console(
            tests, stop_line, f"{stop_line}\r\n{stop_line}")), None, tree,
         "gcc-t-stop.1: 2 stops' DETAIL lines"),
        ("a stop with no fill line", again("restart-unfilled", change=console(
            tests, "RESTART fill", "RESTART kept")), None, tree,
         "gcc-t-stop.1: m: no fill line of the earlier run"),
        ("n's image not its attempt's", again("restart-elf", change=cell(
            tests, "gcc-t-stop.1", "elf_sha256", other)), None, tree,
         f"gcc-t-stop.1 ran {elf} {other}, not its image as "
         f"host/images.sha256 lists it ({images[elf]})"),
        ("n's image that host/images.sha256 does not list", again(
            "restart-unimaged", change=rewrite("host/images.sha256", (
                f"{images[elf]}  {elf}\n", ""))), None, tree,
         f"gcc-t-stop.1 ran {elf} {images[elf]}, not its image as "
         "host/images.sha256 lists it (missing)"),
        ("an absent image, its attempts.tsv digest missing too", again(
            "restart-image-gone", change=steps(
                rewrite("host/images.sha256", (
                    f"{images[called]}  {called}\n", "")),
                cell(tests, "gcc-t-call.1", "elf_sha256", "missing"))),
         None, tree, f"gcc-t-call.1 ran {called} missing, not its image as "
         "host/images.sha256 lists it (missing)"),
        ("n's log reference without its images' digests, host/images.sha256 "
         "without those images", again("restart-made-none", change=steps(
             refer(lambda reference: [reference.pop("elf_sha256"),
                                      reference.pop("boot_image_sha256")]),
             rewrite("host/images.sha256", *(
                 (f"{images[path]}  {path}\n", "") for path in (
                     elf.replace("-boot.elf", ".elf"),
                     elf.replace(".elf", ".img")))))), None, tree,
         f"{form['references']}/t-stop.json: made of another image than "
         f"host/images.sha256 lists beside {elf}"),
        ("n's log reference re-pinned, not the one that judged its attempt",
         again("restart-repinned", change=refer(
             lambda reference: reference["ranges"][1].update(
                 digest="0" * 64), judged=False)), None, tree,
         f"{tests}/gcc-t-stop.1.result.json: its log reference "
         f"({file_sha(restart['record'] / form['references'] / 't-stop.json')}"
         f") is not {form['references']}/t-stop.json's"),
        ("n's log references through a symbolic link out of the record",
         again("restart-outside", change=outside), None, tree,
         f"{form['references']}/t-stop.json is missing"),
        ("n's log reference missing", again("restart-unreferenced",
                                            change=put(
            f"{form['references']}/t-stop.json")), None, tree,
         f"{form['references']}/t-stop.json is missing"),
        ("n's log reference not its pin's", again("restart-pin", change=put(
            f"{form['references']}/t-stop.sha256", f"{other}  t-stop.json\n")),
         None, tree, f"{form['references']}/t-stop.sha256 is not the pin of "
         f"{form['references']}/t-stop.json"),
        ("n's ranges not its Image and its tree", again(
            "restart-ranges", change=refer(lambda reference: reference[
                "ranges"][1].update(object="initrd"))), None, tree,
         f"{form['references']}/t-stop.json: VS domain 1's ranges are not "
         "its Image and its tree"),
        ("n's log reference made of another image", again(
            "restart-made", change=refer(lambda reference: reference.update(
                elf_sha256=other))), None, tree,
         f"{form['references']}/t-stop.json: made of another image than "
         f"host/images.sha256 lists beside {elf}"),
        ("its expectation missing", again("restart-unexpected", change=put(
            form["expect"])), None, tree, f"{form['expect']} is missing"),
        ("its expectation with a key twice", again("restart-expect-twice",
                                                   change=put(
            form["expect"], '{"domains": [], "domains": []}\n')), None, tree,
         f"{form['expect']} is no expectation that lists its VS domains' "
         "prefixes (ValueError('a key twice in an object'))"),
        ("a set that names no tree", "restart", None, None, "the set names "
         "no candidate tree, from which the record's lines are derived"),
        ("a tree that the repository lacks", "restart", None, "0123456789"
         * 4, "candidate_tree 01234567 is not a tree in the repository"),
        ("a tree without the declaration", "restart", None, restart["bare"],
         f"the candidate's tree {restart['bare'][:8]} has no "
         f"{form['inputs'][0][1]}"),
        ("a declaration with a key twice", "restart", None, tree_with(
            declared.replace('"schema": ', '"rows": [], "schema": ', 1)),
         f"the candidate's tree's {form['inputs'][0][1]} is no declaration "
         "of restart's rows (ValueError('a key twice in an object'))"),
        ("a declaration naming a row twice", "restart", None, tree_with(
            json.dumps({"rows": restart["rows"] + restart["rows"][1:2]})),
         f"the candidate's tree's {form['inputs'][0][1]} is no declaration "
         "of restart's rows (ValueError(\"a row named twice, or not of its "
         "form: 't-call'\"))"),
        ("a declared off row's run that the suite lacks", "restart", None,
         tree_with(json.dumps({"rows": restart["rows"] + [dict(
             restart["rows"][2], name="c-x-off")]})),
         f"gcc/c-x-off absent: {agree.format('off')}"),
        ("a stopped row whose window is not the placed one", "restart", None,
         tree_with(declared.replace('"placed"', '"seen"')),
         "t-stop: a stopped row whose window witness is not the placed one")]
    for name, record_, reason, tree_, wanted, *tokens in cases:
        passes = wanted.startswith("slots=")
        finding = wanted if passes or wanted.startswith("the count ") else \
            f"{record_}/{RESTART_COUNTS}: {wanted}"
        out.append((f"M18's counts' record: {name} (the counts check "
                    "alone)", "PASS" if passes else "FAIL", *only(run(
                        check_candidate_counts, {
                            "repo": repo, "git": reason, "set": {
                                "name": "M18 candidate", "candidate_tree":
                                tree_, "claims": [clause(
                                    (tokens or [totals])[0], record_)]}}),
                        None if passes else finding), wanted if passes else
                    None))
    # Its tree absent from a shallow clone, the record copied into one:
    # skipped, as the tree check is (not_found()).
    shutil.copytree(restart["record"], shallow / "restart")
    out.append(("M18's counts' record: its tree absent from a shallow clone "
                "(the counts check alone)", "skipped", *run(
                    check_candidate_counts, {
                        "repo": shallow, "git": None, "set": {
                            "name": "M18 candidate", "candidate_tree": tree,
                            "claims": [clause(totals, "restart")]}}),
                f"({SHALLOW})"))
    # The form's frozen values are the judge's at this tree (its patterns
    # with their flags; tests/check-io.py's SUITE_LINE as the judge loads
    # it, which its counter did in restart_base()).
    theirs = {"mgmt": judge.COUNTED_MGMT, "stop": judge.STOPPED_AT,
              "entry": judge.ENTRY, "fill": judge.FILLED,
              "restarted": judge.MONITOR_LINES["restarted"],
              "notice": judge.MONITOR_LINES["notice"],
              "done": judge.GUEST_LINES["done"],
              "take": judge.GUEST_LINES["take"],
              "suite": judge.IO_TOOLS[0].SUITE_LINE,
              "boundary": judge.ON_RECORD}
    differ = [f"its {key} pattern is not the judge's" for key, pattern in
              RESTART_LINES.items() if (pattern.pattern, pattern.flags) != (
                  theirs[key].pattern, theirs[key].flags)] + [
        f"its {key} is not the judge's" for key, mine, judge_s in (
            ("schema", form["schema"], judge.COUNTS_SCHEMA),
            ("rule", form["rule"], judge.COUNTS_RULE),
            ("functions", form["functions"], judge.FUNCTIONS),
            ("suffixes", form["suffix"], judge.RUN_SUFFIX),
            ("DENIED", form["denied"], judge.DENIED),
            ("passed", form["passed"], judge.PASSED),
            ("off record", form["off_record"], judge.OFF_RECORD),
            ("off machines", form["off"], judge.OWN_OFF)) if mine != judge_s]
    out.append(("M18's form, the judge's at this tree", "PASS", "FAIL" if
                differ else "PASS", differ, f"patterns={len(theirs)}", None))
    return out


def candidate_direct_cases(scratch, record, further):
    """The candidate sets' cases that call one check alone: the tree's, in a
    scratch repository whose line is a first commit and its child (HEAD), with
    a side branch from the first, and in a shallow clone of that line; a cited
    gates' record whose rc.txt names the set's tree; board records made here,
    each cited alone (the evidence check alone); a proof among a row's methods
    in a set named M15 candidate and in one named M16 candidate (the methods
    check alone); a gates' record made here, a file in it cited alone; clauses
    and gates' records with counts' records of each form made here, each clause
    in a set named M15 candidate or M16 candidate, and M16's in remap_base()'s
    repository, its record and copies of it with one thing changed, where git
    runs and where it cannot (the counts check alone); M16's own runs, the
    judge's at this tree; M18's, restart_cases(); and, of the further sets'
    base FURTHER, the first further set's page the second set's (the schema
    check alone), its sets (a set from M18's on among them, M99 only where
    the ledger has none), the first further set's table, which names its
    place, render on it, and each form's paragraph, and no other's, in that
    set's table with it named M15 candidate, M16 candidate, and M18
    candidate.
    [(name, the outcome wanted, the outcome, findings, detail, the detail
    wanted or None)], a skip's detail its reason in parentheses, as check
    prints it; a FAIL wanted is a FAIL by the one finding wanted."""
    line = scratch / "line"
    line.mkdir()
    git(line, "-c", "init.defaultBranch=main", "init", "-q")
    ids = {}
    for name, parent in (("first", None), ("child", "first"),
                         ("side", "first")):
        blob = git(line, "hash-object", "-w", "--stdin",
                   stdin=f"{name}\n").stdout.strip()
        ids[f"{name} tree"] = git(line, "mktree", stdin=f"100644 blob {blob}"
                                  "\tfile\n").stdout.strip()
        ids[name] = git(line, "-c", "user.name=t", "-c", "user.email=t@t",
                        "commit-tree", "--no-gpg-sign", "-m", name,
                        *(("-p", ids[parent]) if parent else ()),
                        ids[f"{name} tree"]).stdout.strip()
    git(line, "update-ref", "refs/heads/main", ids["child"])
    git(line, "update-ref", "refs/heads/side", ids["side"])
    # A reader's clone of the line's tip alone (a local URL, no network).
    shallow = scratch / "shallow"
    git(scratch, "clone", "-q", "--depth", "1", "--no-checkout",
        line.as_uri(), str(shallow))

    def run(check_, context):
        try:
            findings, detail = check_(context)
        except Skip as reason:
            return "skipped", [], f"({reason})"
        return "FAIL" if findings else "PASS", findings, detail
    out = []
    for name, wanted, repo, tree, detail in (
            ("a commit named where a tree is wanted", "FAIL", line,
             ids["child"], None),
            ("a tree that only a side branch's commit has", "FAIL", line,
             ids["side tree"], None),
            ("the tree of an ancestor of HEAD", "PASS", line,
             ids["first tree"],
             f"tree={ids['first tree'][:8]} commit={ids['first'][:8]}"),
            ("the first commit's tree in a shallow clone of the line",
             "skipped", shallow, ids["first tree"], f"({SHALLOW})")):
        out.append((name, wanted, *run(check_candidate_tree, {
            "git": None, "repo": repo,
            "set": {"candidate_tree": tree}}), detail))
    path, entry = record
    out.append(("a cited record whose rc.txt names the set's tree (the "
                "evidence check alone)", "PASS", *run(
                    check_candidate_evidence, {
                        "repo": REPO, "set": {
                            "candidate_tree": (record_trees(REPO / path) +
                                               [None])[0],
                            "claims": [{"id": "M11-C01",
                                        "methods": ["emulation"],
                                        "evidence": [entry]}]}}), None))
    # A board record of its own, cited alone, each its bundle's lines and
    # its manifest: a sitting's made by another tree's tool, or naming no
    # tree, fails by the rule alone; the source's own, or a record of no
    # sitting, passes.
    head = [f"schema={evidence_tool().SCHEMA}", "kind=board"]
    for name, wanted, lines in (
            ("sitting-other", "FAIL", ["record=sitting", "tool_tree=other"]),
            ("sitting-none", "FAIL", ["record=sitting"]),
            ("sitting-source", "PASS", ["record=sitting", "tool_tree=source"]),
            ("campaign-other", "PASS", ["tool_tree=other"])):
        directory = scratch / "records" / name
        (directory / "mvp").mkdir(parents=True)
        (directory / "mvp" / "bundle.txt").write_text(
            "\n".join(head + lines) + "\n", encoding="utf-8")
        evidence_tool().write_manifest(directory)
        cited = {"path": f"{name}/MANIFEST.sha256",
                 "sha256": file_sha(directory / "MANIFEST.sha256")}
        outcome, findings, detail = run(check_evidence, {
            "repo": scratch / "records", "data": {"claims": [{
                "id": "M11-C08", "evidence": [cited]}]}})
        alone = findings == [f"M11-C08 evidence 1: {cited['path']}: "
                             f"{SITTING_TOOL}"]
        out.append((f"a cited board record, its bundle {' '.join(lines)}",
                    wanted, outcome if alone or not findings else
                    "FAIL by another finding", findings, detail, None if
                    findings else "artifacts=1 records=1"))

    def only(result, finding):
        """RESULT, a FAIL by another finding than FINDING so called."""
        outcome, findings, detail = result
        return ("FAIL by another finding" if findings and findings != [
            finding] else outcome), findings, detail
    # A proof among a row's methods (the methods check alone): refused, by
    # its one finding, in a set before M16's, and taken in M16's.
    for name, finding in (("M15", f"M15-C01: {PROOF!r} is not a method of "
                           "the candidate's rows (" +
                           ", ".join(CANDIDATE_METHODS) + ")"),
                          ("M16", None)):
        out.append((f"a proof among the methods of a set named {name} "
                    "candidate (the methods check alone)", "FAIL" if finding
                    else "PASS", *only(run(check_candidate_methods, {
                        "set": {"name": f"{name} candidate", "claims": [{
                            "id": f"{name}-C01", "methods": [
                                "emulation", PROOF], "evidence": [
                                {"path": "mvp/docs/claim.md"}]}]}}),
                        finding), None))
    # A gates' record of its own, a file in it cited alone: held to the
    # record as its MANIFEST.sha256 is, so that a citation fails where the
    # set names no tree or another, or the record does not verify.
    tree = "a" * 40
    for name, trees in (("gates", 1), ("gates-changed", 1),
                        ("gates-none", 0), ("gates-two", 2)):
        (scratch / name / "host" / "records").mkdir(parents=True)
        (scratch / name / "rc.txt").write_text(
            f"candidate_tree={tree}\n" * trees, encoding="utf-8")
        (scratch / name / "host" / "records" / "counts.txt").write_text(
            "A record of the gates.\n", encoding="utf-8")
        evidence_tool().write_manifest(scratch / name)
    (scratch / "gates-changed" / "host" / "records" / "later.txt"
     ).write_text("A file written after the manifest.\n", encoding="utf-8")
    where = "M99-C01 evidence 1"
    for name, record_, tree_, finding in (
            ("whose rc.txt names the set's tree", "gates", tree, None),
            ("while the set names no tree", "gates", None, f"{where}: cites "
             "a gates' record while the set names no candidate tree"),
            ("whose rc.txt names another tree", "gates", "b" * 40,
             f"{where}: the record's rc.txt names the tree {tree[:8]}, not "
             f"the set's candidate tree {'b' * 8}"),
            ("that its manifest does not cover", "gates-changed", tree,
             f"{where}: gates-changed/host/records/counts.txt lies in the "
             "gates' record gates-changed: host/records/later.txt is not "
             "listed"),
            ("whose rc.txt names no tree", "gates-none", tree, f"{where}: "
             "the record's rc.txt holds 0 candidate_tree= lines, not one"),
            ("whose rc.txt names two trees", "gates-two", tree, f"{where}: "
             "the record's rc.txt holds 2 candidate_tree= lines, not one")):
        cited = f"{record_}/host/records/counts.txt"
        out.append((f"a cited file of a gates' record {name} (the evidence "
                    "check alone)", "FAIL" if finding else "PASS", *only(run(
                        check_candidate_evidence, {"repo": scratch, "set": {
                            "candidate_tree": tree_, "claims": [{
                                "id": "M99-C01", "methods": ["emulation"],
                                "evidence": [{
                                    "path": cited, "note": "A file.",
                                    "sha256": file_sha(scratch / cited)}]}]}}),
                        finding), None))
    # The clause's counts (the counts check alone), on a clause and gates'
    # records of their own: each [n] while no clause row cites a gates'
    # record, and each its kind's total once one does.
    totals = {"requests": 5, "messages": 4, "boots": 3, "stops": 2,
              "attacks": 1}
    lines = [COUNTS_HEAD] + [f"unit {kind} t-x gcc-t-x.1 NC-1 rule"
                             for kind, total in totals.items()
                             for _ in range(total)] + [
        "BE_MVP_IO_COUNTS: PASS " + " ".join(f"{kind}={total}" for kind, total
                                             in totals.items()) + " apart=0"]
    for name, given in (("counts", lines), ("counts-two", lines),
                        ("counts-fail", lines[:-1] + [lines[-1].replace(
                            "PASS", "FAIL")]),
                        ("counts-short", lines[:1] + lines[2:]),
                        ("counts-long", lines[:2] + lines[1:]),
                        ("counts-head", [COUNTS_HEAD[:-1] + "0"] + lines[1:]),
                        ("counts-none", None)):
        (scratch / name / COUNTS).parent.mkdir(parents=True)
        (scratch / name / "rc.txt").write_text(f"candidate_tree={tree}\n",
                                               encoding="utf-8")
        if given:
            (scratch / name / COUNTS).write_text("\n".join(given) + "\n",
                                                 encoding="utf-8")
        evidence_tool().write_manifest(scratch / name)
    # And M16's: its counts' record as the counter writes it, in a gates'
    # record of its own in a repository that holds the candidate's tree.
    remap = remap_base(scratch)
    numbers, kinds = ["5", "4", "3", "2", "1"], list(COUNT_KINDS)
    sixteen = list(REMAP_KINDS)
    # Each case's clause in a set named M15 candidate, or in the set that a
    # sixth field names.
    for name, tokens, said, cited, finding, *named in (
            ("each [n] while no row cites a gates' record", ["[n]"] * 5,
             kinds, (), "slots=5 record=none"),
            ("a number while no row cites a gates' record", ["3"] + [
                "[n]"] * 4, kinds, (), "the count 3 of requests is given "
             "while no clause row cites a gates' record"),
            ("[n] while a row cites a gates' record", ["[n]"] + numbers[1:],
             kinds, ("counts",), "the count [n] of requests is not the "
             "record's total 5"),
            ("each its kind's total in the cited record", numbers, kinds, (
                "counts",), "slots=5 record=counts"),
            ("a number that is not its kind's total", ["4"] + numbers[1:],
             kinds, ("counts",), "the count 4 of requests is not the "
             "record's total 5"),
            ("a gates' record cited by its rc.txt alone", numbers, kinds, (
                "counts/rc.txt",), "no clause row cites counts/MANIFEST.sha256"
             ", so the ledger does not bind its counts' record"),
            ("a gates' record without its counts' record", numbers, kinds, (
                "counts-none",), f"counts-none/{COUNTS} is not a counts' "
             "record that passed"),
            ("a counts' record that ends FAIL", numbers, kinds, (
                "counts-fail",), f"counts-fail/{COUNTS} is not a counts' "
             "record that passed"),
            ("a counts' record of another schema", numbers, kinds, (
                "counts-head",), f"counts-head/{COUNTS} is not a counts' "
             "record that passed"),
            ("a counts' record whose unit lines are not its totals", numbers,
             kinds, ("counts-short",), f"counts-short/{COUNTS}: its requests "
             "total 5 is not its 4 unit lines"),
            ("a counts' record with a unit line more than its total", numbers,
             kinds, ("counts-long",), f"counts-long/{COUNTS}: its requests "
             "total 5 is not its 6 unit lines"),
            ("two gates' records cited", numbers, kinds, (
                "counts", "counts-two"), "the clause rows cite 2 gates' "
             "records, not one"),
            ("an each of ... tested that is no count", ["[n]"] * 6, kinds + [
                "devices"], (), "'each of [n] tested devices' is no count of "
             "the clause"),
            ("an each of ... tested, the clause's only one, that is no count",
             ["[n]"], ["devices"], (), "'each of [n] tested devices' is no "
             "count of the clause"),
            ("the kinds out of order", ["[n]"] * 5, kinds[1::-1] + kinds[2:],
             (), "the clause counts messages, requests, boots, pauses and "
             "terminations, attacks, not requests, messages, boots, pauses "
             "and terminations, attacks once each, in that order"),
            ("a count 07", ["07"] + ["[n]"] * 4, kinds, (), "the count 07 of "
             "requests is neither [n] nor a number"),
            # M16's form: its two kinds, in its clause; and each form's kinds
            # in the other's clause, or held to the other's record (M16's
            # record derived again: the cases after this table).
            ("M16's kinds, each [n] while no row cites a gates' record",
             ["[n]"] * 2, sixteen, (), "slots=2 record=none", "M16 candidate"),
            ("M16's kinds held to a counts' record of the device path's form",
             ["9", "2"], sixteen, ("counts",), f"counts/{REMAP_COUNTS}: "
             f"{REMAP_FORM['expect']} is missing", "M16 candidate"),
            ("M15's kinds in M16's clause", ["[n]"], ["requests"], (),
             "'each of [n] tested requests' is no count of the clause",
             "M16 candidate"),
            ("M16's kinds out of order", ["[n]"] * 2, sixteen[::-1], (),
             "the clause counts failures of a step, changes, not changes, "
             "failures of a step once each, in that order", "M16 candidate"),
            ("M16's kinds in M15's clause", ["[n]"], ["changes"], (),
             "'each of [n] tested changes' is no count of the clause"),
            ("M15's kinds held to a remap counts' record", numbers, kinds, (
                "remapline/remap/MANIFEST.sha256",), f"remapline/remap/"
             f"{COUNTS} is not a counts' record that passed")):
        passes = finding.startswith("slots=")
        claim = {"id": "M99-C01", "methods": ["emulation"], "claim": " ".join(
            f"each of {token} tested {kind}," for token, kind in zip(
                tokens, said)), "evidence": [
            {"path": record_ + "/MANIFEST.sha256" * ("/" not in record_)}
            for record_ in cited]}
        outcome, findings, detail = only(run(check_candidate_counts, {
            "repo": scratch, "set": {"name": (named or ["M15 candidate"])[0],
                                     "claims": [claim]}}),
            None if passes else finding)
        out.append((f"the clause's counts: {name} (the counts check alone)",
                    "PASS" if passes else "FAIL", outcome, findings, detail,
                    finding if passes else None))
    # M16's counts' record, derived again (the counts check alone), on
    # remap_base()'s record and on copies of it, each with one thing
    # changed: taken where it is the derived lines, where git runs and
    # where it cannot (then the lines that the record alone gives); else
    # refused, by its first line that is not the derived one, or by why a
    # line cannot be derived.
    lines, sha, tree = remap["lines"], remap["sha"], remap["tree"]
    give = "the candidate's tree and the gates' record give"

    def copy(name, given=None, change=None, unlisted=None, relisted=None):
        """remap's record as NAME: its counts' record's lines GIVEN, CHANGE
        (of its directory) made, its manifest written again, and the file
        UNLISTED then left out of it, or the file RELISTED listed in it with
        another file's SHA-256."""
        directory = remap["repo"] / name
        shutil.copytree(remap["record"], directory)
        if given is not None:
            (directory / REMAP_COUNTS).write_text("\n".join(given) + "\n",
                                                  encoding="utf-8")
        if change:
            change(directory)
        evidence_tool().write_manifest(directory)
        if unlisted:
            listed = directory / "MANIFEST.sha256"
            listed.write_text("".join(
                line_ for line_ in listed.read_text("utf-8").splitlines(True)
                if not line_.endswith(f"  {unlisted}\n")), encoding="utf-8")
        if relisted:
            listed = directory / "MANIFEST.sha256"
            listed.write_text(re.sub(
                rf"(?m)^[0-9a-f]{{64}}(?=  {re.escape(relisted)}$)", other,
                listed.read_text("utf-8")), encoding="utf-8")
        return name

    def at(number, got, source=give, want=None):
        """The finding that the record's line NUMBER is GOT, where SOURCE
        gives WANT (the record's own line NUMBER, unless given)."""
        return (f"its line {number} is {got!r}, where {source} "
                f"{lines[number - 1] if want is None else want!r}")
    other, suite = hashlib.sha256(b"another file\n").hexdigest(), \
        REMAP_FORM["suites"][1]
    old = lines[:1] + [f"{name}_sha256={'0' * 64}" for name in (
        "tests", "cases", "expect")] + [
        f"changes 3 gcc-remap-k3-like.1 {'1' * 64}"] * 3 + [
        f"failure c t gcc-t.1 {'2' * 64}"] * 2 + [
        f"paired c t gcc-c.1 {'3' * 64}", lines[-1]]
    unmet = f"paired c1 t-a gcc-c-a.1 {sha['gcc-c-a.1']}"
    moved = "fact run: another\nBE_MVP_REMAP: PASS found=- declared=-\n"
    unended = moved[:-1]
    expect_twice = (remap["record"] / REMAP_FORM["expect"]).read_text(
        "utf-8").replace('{"change": 1}', '{"change": 1, "change": 1}', 1)
    listed_cases = git(remap["repo"], "cat-file", "blob",
                       f"{tree}:{REMAP_FORM['inputs'][1][1]}").stdout
    cases_twice = listed_cases.replace('{"case": "c1"',
                                       '{"case": "c1", "case": "c1"', 1)

    def edited(number, line_):
        return lines[:number - 1] + [line_] + lines[number:]

    def changed(path, text=None):
        """A change of a copy: its file PATH removed, or written as TEXT."""
        def change(directory):
            if text is None:
                (directory / path).unlink()
            else:
                (directory / path).write_text(text, encoding="utf-8")
        return change

    def clause(tokens, record_):
        """M16's clause, its counts TOKENS, citing the record RECORD_."""
        return {"id": "M16-C01", "methods": ["emulation"],
                "claim": "each of {} tested changes, each of {} tested "
                         "failures of a step,".format(*tokens.split()),
                "evidence": [{"path": f"{record_}/MANIFEST.sha256"}]}

    def twice(directory):
        """A second attempt of c-a that passed, with its judge's record."""
        with open(directory / suite / "attempts.tsv", "a",
                  encoding="utf-8") as table:
            table.write(remap["row"]("gcc", "c-a", "3", "PASS"))
        remap["judge"](directory / suite, "gcc-c-a.3", "PASS")

    def linked(directory):
        """c-b2's judge's record a symbolic link to a copy of it beside the
        record."""
        path = directory / suite / "gcc-c-b2.1.remap.txt"
        target = directory.with_name(f"{directory.name}.copy")
        shutil.copyfile(path, target)
        path.unlink()
        path.symlink_to(target.resolve())

    def lettered(directory):
        """t-a's attempt that passed numbered one, not 1, and its judge's
        record named so."""
        table = directory / suite / "attempts.tsv"
        table.write_text(table.read_text("utf-8").replace(
            remap["row"]("gcc", "t-a", "1", "PASS"),
            remap["row"]("gcc", "t-a", "one", "PASS")), encoding="utf-8")
        (directory / suite / "gcc-t-a.1.remap.txt").rename(
            directory / suite / "gcc-t-a.one.remap.txt")

    def tree_with(text):
        """A tree of remap's repository: its test declaration and the list
        of cases TEXT (its index then as it was)."""
        repo, path = remap["repo"], REMAP_FORM["inputs"][1][1]
        was, blob = git(repo, "write-tree").stdout.strip(), git(
            repo, "hash-object", "-w", "--stdin", stdin=text).stdout.strip()
        git(repo, "update-index", "--add", "--cacheinfo",
            f"100644,{blob},{path}")
        made = git(repo, "write-tree").stdout.strip()
        git(repo, "read-tree", was)
        return made

    def digest(text):
        return hashlib.sha256(text.encode()).hexdigest()
    for name, record_, reason, tree_, tokens, wanted in (
            ("the record as the counter writes it", "remap", None, tree,
             "9 2", "slots=2 record=remap"),
            ("where git cannot run, the record as the counter writes it",
             "remap", "no repository", tree, "9 2",
             "slots=2 record=remap inputs=unchecked (no git)"),
            ("a count that is not its total", "remap", None, tree, "8 2",
             "the count 8 of changes is not the record's total 9"),
            ("the record that its form alone took before, its lines alike "
             "and its head's digests none", copy("remap-old", old), None,
             tree, "9 2", at(2, old[1])),
            ("where git cannot run, that record", "remap-old",
             "no repository", tree, "9 2", at(
                 4, old[3], "the gates' record gives")),
            ("a line left out", copy("remap-short", lines[:8] + lines[9:]),
             None, tree, "9 2", at(9, lines[9])),
            ("a line added", copy("remap-long", lines[:12] + [
                f"failure c3 t-c gcc-t-c.1 {other}"] + lines[12:]), None,
             tree, "9 2", at(13, f"failure c3 t-c gcc-t-c.1 {other}")),
            ("its last line left out", copy("remap-unfinished", lines[:12]),
             None, tree, "9 2",
             f"its line 13 is no line, where {give} {lines[12]!r}"),
            ("a line after its last line", copy("remap-after", lines + [
                lines[12]]), None, tree, "9 2",
             f"its line 14 is {lines[12]!r}, where {give} no line"),
            ("two lines exchanged", copy("remap-exchanged", lines[:10] + [
                lines[11], lines[10]] + lines[12:]), None, tree, "9 2",
             at(11, lines[11])),
            ("a changes line twice", copy("remap-changes-twice", lines[:5] +
                                          lines[4:]), None, tree, "9 2",
             at(6, lines[4])),
            ("a failure line twice", copy("remap-failure-twice", lines[:8] +
                                          lines[7:]), None, tree, "9 2",
             at(9, lines[7])),
            *((f"its {kind} digest not the one that its inputs give",
               copy(f"remap-{kind}", edited(number, f"{kind}_sha256={other}")),
               None, tree, "9 2", at(number, f"{kind}_sha256={other}"))
              for number, kind in ((2, "tests"), (3, "cases"),
                                   (4, "expect"))),
            ("a changes line's count not the expectation's", copy(
                "remap-changes", edited(5, lines[4].replace(
                    "changes 3 ", "changes 2 ", 1))), None, tree, "9 2",
             at(5, lines[4].replace("changes 3 ", "changes 2 ", 1))),
            ("its expectation with a key twice", copy(
                "remap-expect-twice", edited(
                    4, f"expect_sha256={digest(expect_twice)}"), changed(
                        REMAP_FORM["expect"], expect_twice)), None, tree,
             "9 2", f"{REMAP_FORM['expect']} is no expectation whose "
             "protocol lists its changes (ValueError('a key twice in an "
             "object'))"),
            ("a changes line naming a refused attempt", copy(
                "remap-refused", edited(
                    6, f"changes 3 gcc-remap-k3-like.1 {other}")), None, tree,
             "9 2", at(6, f"changes 3 gcc-remap-k3-like.1 {other}")),
            ("a paired line naming an unmet attempt", copy(
                "remap-unmet", edited(9, unmet)), None, tree, "9 2",
             at(9, unmet)),
            ("where git cannot run, a paired line naming an unmet attempt",
             "remap-unmet", "no repository", tree, "9 2", at(
                 9, unmet, "the gates' record gives")),
            ("where git cannot run, a failure line naming another test's "
             "attempt that passed", copy("remap-other-test", edited(
                 8, f"failure c1 t-a gcc-t-b.1 {sha['gcc-t-b.1']}")),
             "no repository", tree, "9 2", at(
                 8, f"failure c1 t-a gcc-t-b.1 {sha['gcc-t-b.1']}",
                 "the gates' record gives", "<a failure or paired line of a "
                 "test row's attempt that passed>")),
            ("a failure line naming an attempt that attempts.tsv lacks", copy(
                "remap-lacked", edited(
                    8, lines[7].replace("gcc-t-a.1", "gcc-t-a.7"))), None,
             tree, "9 2", at(8, lines[7].replace("gcc-t-a.1", "gcc-t-a.7"))),
            ("a run with two attempts that passed", copy(
                "remap-twice", change=twice), None, tree, "9 2",
             f"the run gcc/c-a has 2 attempts that passed in {suite}/"
             "attempts.tsv, where one is wanted"),
            ("a run whose one attempt that passed is not a number", copy(
                "remap-lettered", edited(
                    8, f"failure c1 t-a gcc-t-a.one {sha['gcc-t-a.1']}"),
                lettered), None, tree, "9 2",
             f"the run gcc/t-a has 0 attempts that passed in {suite}/"
             "attempts.tsv, where one is wanted"),
            ("a judge's record missing", copy("remap-missing", change=changed(
                f"{suite}/gcc-c-b2.1.remap.txt")), None, tree, "9 2",
             f"{suite}/gcc-c-b2.1.remap.txt is missing"),
            ("a judge's record that is a symbolic link (to a copy of it)",
             copy("remap-linked", change=linked), None, tree, "9 2",
             f"{suite}/gcc-c-b2.1.remap.txt is missing"),
            ("a judge's record whose SHA-256 is not its line's", copy(
                "remap-moved", change=changed(f"{suite}/gcc-c-b2.1.remap.txt",
                                              moved)), None, tree, "9 2",
             at(12, lines[11], want="paired c2 t-b gcc-c-b2.1 " +
                hashlib.sha256(moved.encode()).hexdigest())),
            ("a judge's record that does not pass", copy(
                "remap-failed", change=changed(
                    f"{suite}/gcc-t-b.1.remap.txt", "fact run: gcc-t-b.1\n"
                    "BE_MVP_REMAP: FAIL found=given declared=-\n")), None,
             tree, "9 2", f"{suite}/gcc-t-b.1.remap.txt: its last line does "
             "not begin BE_MVP_REMAP: PASS"),
            ("a judge's record with no newline after its last line", copy(
                "remap-unended-judge", edited(
                    12, f"paired c2 t-b gcc-c-b2.1 {digest(unended)}"),
                changed(f"{suite}/gcc-c-b2.1.remap.txt", unended)), None,
             tree, "9 2", f"{suite}/gcc-c-b2.1.remap.txt: its last line does "
             "not begin BE_MVP_REMAP: PASS"),
            ("a judge's record that the manifest does not list", copy(
                "remap-unlisted", unlisted=f"{REMAP_FORM['suites'][0]}/"
                "clang-remap-k3-like.1.remap.txt"), None, tree, "9 2",
             f"{REMAP_FORM['suites'][0]}/clang-remap-k3-like.1.remap.txt is "
             "not listed with its SHA-256 in the record's MANIFEST.sha256"),
            ("a judge's record listed with another SHA-256", copy(
                "remap-relisted", relisted=f"{suite}/gcc-c-b2.1.remap.txt"),
             None, tree, "9 2", f"{suite}/gcc-c-b2.1.remap.txt is not listed "
             "with its SHA-256 in the record's MANIFEST.sha256"),
            ("a last line whose total its lines do not give", copy(
                "remap-total", edited(13, lines[12].replace(
                    "failures=2", "failures=3"))), None, tree, "9 2",
             at(13, lines[12].replace("failures=2", "failures=3"))),
            ("no newline after its last line", copy(
                "remap-unended", change=changed(REMAP_COUNTS, "\n".join(
                    lines))), None, tree, "9 2",
             "its last line has no newline at its end"),
            ("a set that names no tree", "remap", None, None, "9 2",
             "the set names no candidate tree, from which the record's "
             "lines are derived"),
            ("a tree that the repository lacks", "remap", None,
             "0123456789" * 4, "9 2", "candidate_tree 01234567 is not a "
             "tree in the repository"),
            ("a tree without the list of cases", "remap", None,
             remap["bare"], "9 2", f"the candidate's tree "
             f"{remap['bare'][:8]} has no {REMAP_FORM['inputs'][1][1]}"),
            ("a list of cases with a key twice", copy(
                "remap-cases-twice", edited(
                    3, f"cases_sha256={digest(cases_twice)}")), None,
             tree_with(cases_twice), "9 2", "the candidate's tree's "
             f"{REMAP_FORM['inputs'][1][1]} is no list of cases "
             "(ValueError('a key twice in an object'))"),
            ("a list of cases naming a test that is no run's name", "remap",
             None, tree_with(listed_cases.replace('"t-a"', '"t/a"', 1)),
             "9 2", "'t/a' is no run's name")):
        passes = wanted.startswith("slots=")
        finding = wanted if passes or wanted.startswith("the count ") else \
            f"{record_}/{REMAP_COUNTS}: {wanted}"
        outcome, findings, detail = only(run(check_candidate_counts, {
            "repo": remap["repo"], "git": reason, "set": {
                "name": "M16 candidate", "candidate_tree": tree_,
                "claims": [clause(tokens, record_)]}}),
            None if passes else finding)
        out.append((f"M16's counts' record: {name} (the counts check alone)",
                    "PASS" if passes else "FAIL", outcome, findings, detail,
                    wanted if passes else None))
    # Its tree absent from a shallow clone, the record copied into one:
    # skipped, as the tree check is (not_found()).
    shutil.copytree(remap["record"], shallow / "remap")
    out.append(("M16's counts' record: its tree absent from a shallow clone "
                "(the counts check alone)", "skipped", *run(
                    check_candidate_counts, {
                        "repo": shallow, "git": None, "set": {
                            "name": "M16 candidate", "candidate_tree": tree,
                            "claims": [clause("9 2", "remap")]}}),
                f"({SHALLOW})"))
    # M16's own runs, frozen with its form, are the judge's (OWN_RUNS of
    # tests/check-remap.py) at this tree.
    judges = [ast.literal_eval(node.value) for node in ast.parse(
        (REPO / "mvp/tests/check-remap.py").read_text("utf-8")).body
        if isinstance(node, ast.Assign) and [
            getattr(target, "id", None) for target in node.targets] == [
                "OWN_RUNS"]]
    out.append(("M16's own runs, the judge's at this tree", "PASS", "PASS" if
                judges == [REMAP_FORM["own"]] else "FAIL", [] if judges == [
                    REMAP_FORM["own"]] else [f"the judge's OWN_RUNS are "
                                             f"{judges!r}, not the form's "
                                             f"{REMAP_FORM['own']!r}"],
                f"runs={len(REMAP_FORM['own'])}", None))
    out += restart_cases(scratch, shallow, run, only)
    sets = candidate_sets(json.loads((further / "claim-ledger.json"
                                      ).read_text("utf-8")))
    second, later = sets[0][2], sets[1][2]
    for name, candidate, finding in (
            ("apart from the second set", later, None),
            ("whose page the second set has", dict(later, page=second["page"]),
             f"candidate: page {second['page']} is an earlier set's; the "
             "sets are kept apart")):
        out.append((f"a further set {name} (the schema check alone)",
                    "FAIL" if finding else "PASS", *only(run(
                        check_candidate_schema, {"set": candidate,
                                                 "earlier": [second]}),
                        finding), None))
    # The further sets' base holds a set from M18's on in every state: the
    # ledger's own where it has one, else M99 after the ledger's further
    # sets.
    own = [set_["name"] for _, _, set_, _ in candidate_sets(json.loads((
        DOCS / "claim-ledger.json").read_text("utf-8")))[1:]]
    names = [set_["name"] for _, _, set_, _ in sets[1:]]
    wanted = own + ["M99 candidate"] * all(
        milestone({"name": name}) < FROM_M18 for name in own)
    out.append(("the further sets' base, with a set from M18's on", "PASS",
                "PASS" if names == wanted else "FAIL", [] if names == wanted
                else [f"its further sets are {', '.join(names)}, not "
                      f"{', '.join(wanted)}"], "further=" + ",".join(
                          name.split()[0] for name in names), None))
    table = (further / rendering_name(later)).read_text("utf-8")
    missing = [words for words in ("ledger's third set", "and from every "
                                   "other") if words not in table]
    out.append(("a further set's table, which names its place and the other "
                "sets", "PASS", "FAIL" if missing else "PASS",
                [f"no {words!r}" for words in missing], "", None))
    # render on the further sets' base: no table written while a set's page
    # is not a claim-<name>.md, or is another set's; else each its
    # renderer's, byte for byte.
    work, text = scratch / "render", (further / "claim-ledger.json").read_text(
        "utf-8")
    for name, page, wanted in (
            ("whose page is not a claim-<name>.md", "claims.md", "FAIL"),
            ("whose page the second set has", second["page"], "FAIL"),
            ("apart from the second set", later["page"], "PASS")):
        shutil.rmtree(work, ignore_errors=True)
        work.mkdir()
        data = json.loads(text)
        data[FURTHER][0]["page"] = page
        (work / "claim-ledger.json").write_text(json.dumps(data), "utf-8")
        with contextlib.redirect_stdout(io.StringIO()):
            status = render_command(work / "claim-ledger.json",
                                    work / "claim-ledger.md")
        written = {path.name: path.read_text("utf-8")
                   for path in work.glob("*.md")}
        tables = {} if status else {"claim-ledger.md": render(data)} | {
            rendering_name(set_): render_candidate(set_, place)
            for _, place, set_, _ in candidate_sets(data)}
        out.append((f"render, a further set {name}", wanted, (
            "FAIL" if status else "PASS") if written == tables else
                    "tables not the renderers'", [], f"status={status} "
                    f"tables={len(written)}", None))
    # Each form's paragraph in a set's table, and no other's: the first
    # further set named M15 candidate, M16 candidate, and M18 candidate, each
    # with one clause row, of its form's counts.
    forms = (("M15 candidate", IO_FORM, "In each of [n] tested requests,"),
             ("M16 candidate", REMAP_FORM, "In each of [n] tested changes, "
              "and each of [n] tested failures of a step,"),
             ("M18 candidate", RESTART_FORM, "In each of [n] tested restarts, "
              "with none of the [m] canary words left,"))
    missing = [name for name, own, clause in forms
               for table in [render_candidate(dict(later, name=name, claims=[
                   dict(later["claims"][0], claim=clause,
                        methods=["emulation"])]), 4)]
               if "\n".join(own["paragraph"]) not in table or any(
                   other["paragraph"][0] in table
                   for _, other, _ in forms if other is not own)]
    out.append(("each set's table, with its form's paragraph on its counts' "
                "record", "PASS", "FAIL" if missing else "PASS",
                [f"{name}: not its form's paragraph" for name in missing], "",
                None))
    return out


def self_test(scratch):
    if REPO.is_relative_to(scratch) or (scratch.is_relative_to(REPO) and
                                        not scratch.is_relative_to(
                                            REPO / "build")):
        print(f"claim ledger self-test: FAIL {scratch} would hold the source")
        return 1
    shutil.rmtree(scratch, ignore_errors=True)
    (scratch / "base").mkdir(parents=True)
    for path in sorted(DOCS.glob("*.md")) + [DOCS / "claim-ledger.json"]:
        shutil.copyfile(path, scratch / "base" / path.name)
    reason, rng = git_missing(REPO), random.Random(SEED)
    # In a snapshot (SNAPSHOT.txt), or in MVP 1.0's clean repository
    # (RELEASE.txt), the commits check skips, so the mutation that expects
    # it to fail is skipped too, as where git finds no repository.
    found = None if reason else marker_source(REPO)
    commits_reason = reason or (
        f"{found[0][2]} {found[1][:8]}" if found and not found[2] else None)
    claims = json.loads((DOCS / "claim-ledger.json").read_text("utf-8"))[
        "claims"]
    cited = [(row, index) for row, claim in enumerate(claims)
             for index in range(len(claim["evidence"]))]
    picks = [rng.choice(cited), rng.choice(cited), rng.choice([
        pick for pick in cited if claims[pick[0]]["evidence"][pick[1]][
            "path"].endswith("/MANIFEST.sha256")]), rng.choice(cited)]
    rows = [rng.randrange(len(claims)) for _ in range(4)]
    literal = rng.choice(forbidden_list(DOCS)[0])
    tree = "" if reason else git(REPO, "rev-parse", "HEAD^{tree}").stdout
    # A commit of the repository (so the commits check passes) that no
    # release surface names: HEAD, which the surfaces never name.
    head = "f" * 40 if reason else git(REPO, "rev-parse", "HEAD").stdout.strip()

    def artifact(pick, key, change):
        def edit(data):
            entry = data["claims"][pick[0]]["evidence"][pick[1]]
            entry[key] = change(entry[key])
        return (f"{claims[pick[0]]['id']} evidence {pick[1] + 1}", "ledger",
                edit)

    def row(number, change):
        return (claims[number]["id"], "ledger",
                lambda data: change(data["claims"][number]))

    def text(name, new, old=None):
        return ("", "text", (name, old, new))
    cases = [
        ("the ledger and the surfaces as they are", None, ("", None, None)),
        ("a wrong hash", "evidence", artifact(
            picks[0], "sha256", lambda sha: f"{int(sha[0], 16) ^ 1:x}"
            + sha[1:])),
        ("a missing path", "evidence", artifact(
            picks[1], "path", lambda path: path + ".missing")),
        ("a record cited by its directory", "evidence", artifact(
            picks[2], "path", lambda path: path.rsplit("/", 1)[0])),
        ("an unknown method", "methods", row(
            rows[0], lambda claim: claim["methods"].insert(0, "smoke test"))),
        ("hardware validation as a method", "methods", row(
            rows[1], lambda claim: claim["methods"].append(
                "hardware validation"))),
        ("not run beside evidence", "methods", row(
            rows[2], lambda claim: claim.update(methods=[NOT_RUN]))),
        ("a tree named as a commit", "commits", artifact(
            picks[3], "evidence_source_commit", lambda _: tree.strip())),
        ("a stale rendered table", "rendering",
         text("claim-ledger.md", "A row the JSON does not hold.")),
        (f'a forbidden literal, "{literal}"', "phrasing",
         text("claim.md", f"The MVP is {literal} here.")),
        ("a conditional phrase without its condition", "phrasing",
         text("claim.md", "The MVP is an SMP design.")),
        ("a hyphen and space variant", "phrasing",
         text("claim.md", "The monitor is memory safe.")),
        ("a case variant", "phrasing", text("claim.md", "Certified.")),
        ("a home path", "privacy", text("claim.md", "See /home/user/notes.")),
        ("an IPv4 address", "privacy",
         text("claim.md", "The board answered at 192.0.2.7.")),
        ("an ssh user and host", "privacy",
         text("claim.md", "Run ssh fedora@board first.")),
        ("a guide command the wrapper lacks", "guide commands",
         text("guide.md", "```sh\n./mvp/mvp frobnicate\n```")),
        ("a surface describing another candidate", "release surfaces",
         text("guide.md", "This guide documents MVP 1.0 release candidate "
                          "2 as well.")),
        ("a release-candidate commit no surface names", "release surfaces",
         ("", "ledger", lambda data: data["release"].update(
             release_candidate_commit=head))),
        ("a release named without its candidate's number", "schema",
         ("", "ledger", lambda data: data["release"].update(name=RELEASE))),
        ("an extra key", "schema", row(
            rows[3], lambda claim: claim.update(extra=True))),
        ("review items unlike claim.md's", "schema", ("", "ledger", lambda
                                                     data: data[
            "review_items"].reverse())),
        ("a surface without its header", "headers",
         text("claim.md", "", HEADER[0] + "\n")),
        ("reproduction and certified-free (word boundaries)", None,
         text("claim.md", "Its reproduction is certified-free.")),
        ("a conditional phrase with its condition", None,
         text("claim.md", "SMP here means static hart ownership.")),
        ("an image digest and a package version (not an ssh target or an "
         "address)", None, text("claim.md", "The base is fedora@sha256:0a1b, "
                                 "and dnf5-5.4.2.1-1.fc44 is in the closure.")),
        ("an ssh target with a path", "privacy",
         text("claim.md", "Copy to fedora@board:/tmp first.")),
        ("an address after a space", "privacy",
         text("claim.md", "ssh: connect to host 192.0.2.7 port 22")),
        ("a MAC address", "privacy",
         text("claim.md", "U-Boot printed ethaddr=fe:fe:00:00:00:01.")),
        ("a serial# value", "privacy",
         text("claim.md", "The environment held serial#=FAKE0000.")),
        ("a time, a MAC's code name, and serial#'s (not a MAC or a serial "
         "number)", None, text("claim.md", "At 12:34:56 U-Boot printed "
                                "<mac> and serial#=<serial>.")),
        ("a guide of wrapper commands and kernel-repro", None, text(
            "guide.md", "```sh\n./mvp/mvp check\n"
            "make -C mvp kernel-repro LINUX_GIT=<mirror>\n```")),
        ("an empty list of further sets", "schema", ("", "ledger", lambda
                                                     data: data.update(
            {FURTHER: []}))),
        ("further sets given as an object, not a list", "schema", (
            "", "ledger", lambda data: data.update({FURTHER: {
                "name": "M99 candidate"}})))]
    # The second set's cases follow the first's, counted apart; its board
    # cases run on a base of their own, each naming a part of its finding;
    # and each further set's on the further sets' base (further_base()).
    head_tree = tree.strip() or "e" * 40
    second, record, board = candidate_cases(head_tree, claims,
                                            scratch / "base", 2)
    shutil.copytree(scratch / "base", scratch / "board")
    board_base(scratch / "board", board)
    second += board_cases(scratch / "board")
    shutil.copytree(scratch / "base", scratch / "further")
    further_base(scratch / "further")
    second.append(("the further sets' base as it is", None, ("", None, None),
                   "further", None))
    for place in range(3, len(candidate_sets(json.loads((
            scratch / "further" / "claim-ledger.json").read_text(
                "utf-8")))) + 2):
        second += [(*case, "further", None) for case in candidate_cases(
            head_tree, claims, scratch / "further", place)[0]]
    passed, counts = [], [0, 0, 0, 0]
    for number, (name, expected, (target, kind, argument), *within) in \
            enumerate(cases + second):
        if expected == "commits" and commits_reason:
            print(f"skip {name} ({commits_reason})")
            continue
        base, finding = within or ("base", None)
        work = scratch / "case"
        shutil.rmtree(work, ignore_errors=True)
        shutil.copytree(scratch / base, work)
        mutate(work, kind, argument)
        results, _ = run_checks(work / "claim-ledger.json", work, REPO, reason)
        failed = [check for check, status, _, _ in results if status == "FAIL"]
        missing = finding and not any(
            finding in item for check, _, findings, _ in results
            if check == expected for item in findings)
        passed.append(failed == ([expected] if expected else []) and
                      not missing)
        counts[2 * (number >= len(cases)) + (expected is None)] += 1
        print(f"{'ok  ' if passed[-1] else 'FAIL'} {name}"
              + (f" ({target})" * bool(target)) + ": "
              + (f"failed {', '.join(failed)}" if failed else "passed")
              + (f", no finding with {finding!r}" if missing else ""))
    # The two markers (SNAPSHOT.txt and RELEASE.txt), in a scratch
    # repository of its own so that the source is never marked: well formed,
    # the commits check skips; malformed, naming a commit of the repository
    # itself, or beside the other marker, it fails; and a marker is read
    # from the repository's root alone.
    source = "a" * 40 if reason else git(REPO, "rev-parse", "HEAD").stdout.strip()
    repo = scratch / "snapshot"
    repo.mkdir()
    for arguments in (("init", "-q"), ("-c", "user.name=t", "-c",
                                       "user.email=t@t", "commit", "-q",
                                       "--allow-empty", "-m", "snapshot")):
        git(repo, *arguments)
    own = git(repo, "rev-parse", "HEAD").stdout.strip()
    marker = []
    for file, schema, kind in ((SNAPSHOT, SNAPSHOT_SCHEMA, ""),
                               (RELEASE_TXT, RELEASE_SCHEMA, "release ")):
        good = (f"schema={schema}\nsource_repository=r\n"
                f"source_commit={'b' * 40}\n")
        marker += [
            (f"a well-formed {kind}marker (skipped)", None, {file: good}),
            (f"a {kind}marker without its schema", "commits",
             {file: f"source_repository=r\nsource_commit={'b' * 40}\n"}),
            (f"a {kind}marker with a short source commit", "commits",
             {file: f"schema={schema}\nsource_repository=r\n"
                    f"source_commit={'b' * 8}\n"}),
            (f"a {kind}marker naming a commit of the repository itself",
             "commits", {file: f"schema={schema}\nsource_repository=r\n"
                               f"source_commit={own}\n"}),
            (f"a {kind}marker in a subdirectory, not the root (no marker)",
             "commits", {f"mvp/{file}": good})]
    marker.append(("a release marker beside a snapshot marker", "commits", {
        file: f"schema={schema}\nsource_repository=r\n"
              f"source_commit={'b' * 40}\n"
        for file, schema, *_ in MARKERS}))
    data = {"claims": [{"evidence": [{"evidence_source_commit": source}]}],
            "release": {"candidate_tree_commit": None,
                        "release_candidate_commit": None}}
    for name, expected, files in marker:
        for file, *_ in MARKERS:
            (repo / file).unlink(missing_ok=True)
        for path, text_ in files.items():
            (repo / path).parent.mkdir(exist_ok=True)
            (repo / path).write_text(text_, encoding="utf-8")
        try:
            findings, _ = check_commits({"git": None, "repo": repo,
                                         "data": data})
            outcome = "FAIL" if findings else "PASS"
        except Skip as why:
            outcome, findings = "skipped", [str(why)]
        passed.append(outcome == ("FAIL" if expected else "skipped"))
        counts[expected is None] += 1
        print(f"{'ok  ' if passed[-1] else 'FAIL'} {name}: {outcome}"
              f"{' ' + findings[0] if findings else ''}")
    # The second set's direct cases: a FAIL wanted is a mutation, a PASS or
    # a skip a variant (as the first set counts a well-formed marker's).
    for name, wanted, outcome, findings, detail, details in \
            candidate_direct_cases(scratch, record, scratch / "further"):
        passed.append(outcome == wanted and details in (None, detail))
        counts[2 + (wanted != "FAIL")] += 1
        print(f"{'ok  ' if passed[-1] else 'FAIL'} {name}: {outcome} "
              f"{findings[0] if findings else detail}")
    shutil.rmtree(scratch)
    print(f"claim ledger self-test: {'PASS' if all(passed) else 'FAIL'} "
          f"mutations={counts[0]} variants={counts[1]} "
          f"candidate_mutations={counts[2]} candidate_variants={counts[3]}")
    return int(not all(passed))


def main(argv):
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", nargs="?",
                        choices=("check", "render", "join"))
    parser.add_argument("records", nargs="*", type=pathlib.Path)
    for option in ("--ledger", "--docs", "--repo", "--out", "--bundle",
                   "--scratch"):
        parser.add_argument(option, type=pathlib.Path)
    parser.add_argument("--no-git", action="store_true")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args(argv[1:])
    docs, repo = args.docs or DOCS, args.repo or REPO
    ledger = args.ledger or docs / "claim-ledger.json"
    if args.self_test and args.scratch and not args.command:
        return self_test(args.scratch.resolve())
    if args.command == "check" and not args.records:
        return check(ledger, docs, repo, args.no_git)
    if args.command == "render" and not args.records:
        return render_command(ledger, args.out or ledger.parent /
                              "claim-ledger.md")
    if args.command == "join" and args.bundle and args.records:
        return join(args.bundle, args.records)
    parser.error("give check, render, join --bundle DIR RECORD ..., or "
                 "--self-test --scratch DIR")
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
