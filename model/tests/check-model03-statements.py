#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
"""
check-model03-statements.py --root ROOT [--out FILE]
check-model03-statements.py --self-test [--scratch DIR]

Purpose: the check of Architecture Model 0.3's statements and their
assumption reports (MVP M17; planning/architecture-model-0.3.md, 4.9, step
6), so that every proof that the eleven proof modules close is a statement
that the gate counts and reports. It reads, under ROOT, model/proof/
Model03{List,Repr,Validate,Sound,Derive,Machine,Order,Facts,Stage1,Policy,
Claims}.v, in that order, then model/proof/Model03Assumptions.v, each with
its comments and string literals replaced by spaces (newlines kept, so that
every line keeps its number), as Rocq's lexer reads them: a comment nests,
and a string inside a comment is read as a string, so that a "*)" inside it
does not end the comment. The rest is split into sentences at each period
that white space or the end of the text follows, as Rocq ends a sentence;
a sentence's words begin after the focusing braces and bullets ({, }, -,
+, *) that open it. The modules use no notation that holds such a period;
the check does not split text that may, and a period after a period (as in
"..") is a finding, split, as are a period that ends no sentence and text
after the last sentence.

A statement is a sentence that begins with Theorem, Lemma, or Corollary. Of
each of the eleven modules, a finding for each breach, with its line:
statement-indent, a statement that does not begin its line; statement-name,
one whose word no name follows; statement-with, one whose sentence holds a
number of words "with" other than its number of words "match" (each match
has its one with, and "Theorem a : P with b : Q." states two constants in
one sentence, closed by one Qed.); statement-twice, a name stated twice;
qed-count, a number of sentences "Qed." other than the number of statements
(at the first statement that the next one follows before a Qed., or the
first Qed. that follows no statement); proof-form, a sentence that begins
with Proof and is not "Proof."; forbidden, a sentence that begins with
Defined, Admitted, Abort, Save, Proposition, Fact, Remark, Property, or
Goal, or with attributes (#[...]) or the words Local, Global, Program,
Polymorphic, or Monomorphic, then one of those words or a statement's. And
statements-none, if the eleven state nothing. Of the reports module, whose
sentences must be Require sentences (Require and module names alone) that
between them name exactly the eleven modules, each once, then "Print
Assumptions M.n." for each statement, in the statements' order, each once,
each compared by its words: require-other, require-twice, require-missing,
require-order (a Require after a report), report-twice, report-unknown (not
a statement), report-order (at the first report out of order), report-other
(any other sentence, or one that a brace or a bullet opens), and
report-missing, at the statement. A statement inside a Module is counted by
its plain name, so its report names no constant and the reports module does
not compile, which fails the gate's step 5; one inside a Section keeps its
plain name when the Section ends.

Output: BE_MODEL03_STATEMENTS: PASS statements=N modules=11, and with --out
FILE (under ROOT's build/; written only when its bytes change) the
statements' qualified names, one a line, in order; or a line
BE_MODEL03_STATEMENTS: FAIL KIND FILE:LINE: DETAIL for each finding, then
BE_MODEL03_STATEMENTS: FAIL findings=N, and nothing written. --self-test
runs the check on copies of the repository's twelve modules, each with one
seeded defect, in a scratch directory that it owns (default
build/model/model03/statements-self-test). Exit status: 0 PASS; 1 FAIL (a
finding, a file that cannot be written, or a failed self-test case); 2
usage, or an input that cannot be read (absent, not UTF-8, or with a
comment or a string that does not end).
"""

import argparse
import bisect
import os
import pathlib
import re
import shutil
import subprocess
import sys

sys.dont_write_bytecode = True

REPO = pathlib.Path(__file__).resolve().parents[2]
TAG = "BE_MODEL03_STATEMENTS"
MARKER = ".check-model03-statements-self-test"
PROOF = "model/proof"
MODULES = ("Model03List", "Model03Repr", "Model03Validate", "Model03Sound",
           "Model03Derive", "Model03Machine", "Model03Order", "Model03Facts",
           "Model03Stage1", "Model03Policy", "Model03Claims")
REPORTS = "Model03Assumptions"
STATEMENTS = ("Theorem", "Lemma", "Corollary")
FORBIDDEN = ("Defined", "Admitted", "Abort", "Save", "Proposition", "Fact",
             "Remark", "Property", "Goal")
PREFIXES = ("Local", "Global", "Program", "Polymorphic", "Monomorphic")
SPECIAL = re.compile(r'"|\(\*|\*\)')
END = re.compile(r"\.(?=\s|\Z)")
LEAD = re.compile(r"[\s{}+*-]*")
WORD = re.compile(r"#\[[^\]]*\]|[A-Za-z_][A-Za-z0-9_']*")
SPACE = re.compile(r"\s*")
NAME = re.compile(r"\s+([A-Za-z_][A-Za-z0-9_']*)(?![.A-Za-z0-9_'])")
IDENT = re.compile(r"[A-Za-z_][A-Za-z0-9_']*")
QUALIFIED = re.compile(r"[A-Za-z_][A-Za-z0-9_']*\.[A-Za-z_][A-Za-z0-9_']*")


class Unreadable(Exception):
    """An input that cannot be read: exit status 2."""


def line(text, at):
    return text.count("\n", 0, at) + 1


def removed(label, text):
    """The text with each comment and each string literal outside comments
    replaced by spaces, newlines kept."""
    spans, depth, index, start = [], 0, 0, 0
    while (match := SPECIAL.search(text, index)) is not None:
        at = match.start()
        if match.group() == '"':
            end = text.find('"', at + 1)
            while end >= 0 and text.startswith('""', end):
                end = text.find('"', end + 2)
            if end < 0:
                raise Unreadable(f"{label}:{line(text, at)}: a string that "
                                 "does not end")
            index = end + 1
            if depth == 0:
                spans.append((at, index))
        elif match.group() == "(*":
            start = at if depth == 0 else start
            depth, index = depth + 1, at + 2
        else:
            index = at + 2
            if depth:
                depth -= 1
                if depth == 0:
                    spans.append((start, index))
    if depth:
        raise Unreadable(f"{label}:{line(text, start)}: a comment that does "
                         "not end")
    pieces, last = [], 0
    for begin, end in spans:
        pieces += [text[last:begin], re.sub(r"[^\n]", " ", text[begin:end])]
        last = end
    return "".join(pieces) + text[last:]


def sentences(code):
    """([(begin, start, period, text)], [(offset, problem)]): each sentence
    from the end of the one before, its first word, its period, and its
    text before the period."""
    found, problems, begin = [], [], 0
    for match in END.finditer(code):
        period = match.start()
        start = LEAD.match(code, begin, period).end()
        if period and code[period - 1] == ".":
            problems.append((period, "a period after a period: this check "
                             "does not split such text"))
        elif start == period:
            problems.append((period, "a period that ends no sentence"))
        else:
            found.append((begin, start, period, code[start:period]))
        begin = period + 1
    if code[begin:].strip():
        problems.append((LEAD.match(code, begin).end(),
                         "text after the last sentence"))
    return found, problems


def opening(body):
    """(the attributes and prefix words that open a sentence, the word after
    them or None)."""
    prefixes, position = [], 0
    while (match := WORD.match(body, position)) is not None:
        if not (match.group().startswith("#[") or match.group() in PREFIXES):
            return prefixes, match.group()
        prefixes.append(match.group())
        position = SPACE.match(body, match.end()).end()
    return prefixes, None


def unpaired(events):
    """The offset of the first statement that the next statement follows
    before a Qed., or of the first Qed. that follows no statement."""
    waiting = None
    for kind, at in events:
        if kind == "statement":
            if waiting is not None:
                return waiting
            waiting = at
        elif waiting is None:
            return at
        else:
            waiting = None
    return waiting or 0


def placer(label, text):
    newlines = [match.start() for match in re.finditer("\n", text)]
    return lambda at: f"{label}:{bisect.bisect_left(newlines, at) + 1}"


def module_statements(label, text):
    """(each statement's name, or None, and its place; the findings, each
    (kind, place, detail), in the text's order)."""
    code, place = removed(label, text), placer(label, text)
    found, problems = sentences(code)
    findings = [(at, "split", problem) for at, problem in problems]
    statements, events, qeds = [], [], 0
    for _, start, _, body in found:
        words, (prefixes, word) = body.split(), opening(body)
        if prefixes:
            if word in STATEMENTS + FORBIDDEN:
                findings.append((start, "forbidden", " ".join(prefixes) +
                                 f" before {word}"))
        elif word in FORBIDDEN:
            findings.append((start, "forbidden", f"a sentence begins with "
                             f"{word}"))
        elif word in STATEMENTS:
            if start and code[start - 1] != "\n":
                findings.append((start, "statement-indent", f"{word} does "
                                 "not begin its line"))
            match = NAME.match(code, start + len(word))
            name = match.group(1) if match and match.group(1) != "_" else None
            if name is None:
                findings.append((start, "statement-name", f"{word} is not "
                                 "followed by a name"))
            idents = IDENT.findall(body)
            if idents.count("with") != idents.count("match"):
                findings.append((start, "statement-with", f"{word} {name}: "
                                 f"{idents.count('with')} words with, "
                                 f"{idents.count('match')} match"))
            statements.append((name, start))
            events.append(("statement", start))
        elif word == "Proof" and words != ["Proof"]:
            findings.append((start, "proof-form", " ".join(words)))
        if words == ["Qed"]:
            qeds += 1
            events.append(("qed", start))
    if qeds != len(statements):
        findings.append((unpaired(events), "qed-count",
                         f"{len(statements)} statements, {qeds} sentences "
                         "Qed."))
    first = {}
    for name, start in statements:
        if name in first:
            findings.append((start, "statement-twice", f"{name} is stated "
                             f"first at {place(first[name])}"))
        elif name is not None:
            first[name] = start
    findings.sort(key=lambda finding: finding[0])
    return ([(name, place(start)) for name, start in statements],
            [(kind, place(at), detail) for at, kind, detail in findings])


def report_findings(label, text, expected):
    """The reports module's findings; expected: each statement's qualified
    name and place, in order."""
    code, place = removed(label, text), placer(label, text)
    found, problems = sentences(code)
    findings = [(at, "split", problem) for at, problem in problems]
    required, reported, last = {}, [], 0
    for begin, start, _, body in found:
        words = body.split()
        if code[begin:start].strip():
            findings.append((start, "report-other", "a sentence after a "
                             "brace or a bullet"))
        elif words[0] == "Require" and len(words) > 1 and all(
                IDENT.fullmatch(word) and word not in ("Import", "Export")
                for word in words[1:]):
            if reported:
                findings.append((start, "require-order", "a Require "
                                 "sentence after a report"))
            for module in words[1:]:
                if module not in MODULES:
                    findings.append((start, "require-other", f"{module} is "
                                     "not one of the eleven modules"))
                elif module in required:
                    findings.append((start, "require-twice", f"{module}, "
                                     f"required first at "
                                     f"{place(required[module])}"))
                else:
                    required[module] = start
            last = start
        elif len(words) == 3 and words[:2] == ["Print", "Assumptions"] and \
                QUALIFIED.fullmatch(words[2]):
            reported.append((words[2], start))
        else:
            findings.append((start, "report-other", " ".join(words)))
    findings += [(last, "require-missing", f"no Require of {module}")
                 for module in MODULES if module not in required]
    places, first = {}, {}
    for name, at in expected:
        places.setdefault(name, at)
    for name, start in reported:
        if name in first:
            findings.append((start, "report-twice", f"{name}, reported first "
                             f"at {place(first[name])}"))
            continue
        first[name] = start
        if name not in places:
            findings.append((start, "report-unknown", f"{name} is not a "
                             "statement of the eleven modules"))
    for got, wanted in zip([name for name in first if name in places],
                           [name for name in places if name in first]):
        if got != wanted:
            findings.append((first[got], "report-order", f"{got} is reported "
                             f"where {wanted} is expected"))
            break
    findings.sort(key=lambda finding: finding[0])
    return [(kind, place(at), detail) for at, kind, detail in findings] + [
        ("report-missing", at, f"{name} has no report in {label}")
        for name, at in places.items() if name not in first]


def read(root, label):
    try:
        return (root / label).read_bytes().decode("utf-8")
    except (OSError, UnicodeDecodeError) as why:
        raise Unreadable(f"{label}: {why}") from None


def check(root):
    """(the statements' qualified names, in order; the findings)."""
    names, findings = [], []
    for module in MODULES:
        label = f"{PROOF}/{module}.v"
        statements, found = module_statements(label, read(root, label))
        findings += found
        names += [(f"{module}.{name}", at) for name, at in statements if name]
    if not names:
        findings.append(("statements-none", f"{PROOF}/{MODULES[0]}.v:1",
                         "the eleven modules state no Theorem, Lemma, or "
                         "Corollary"))
    label = f"{PROOF}/{REPORTS}.v"
    findings += report_findings(label, read(root, label), names)
    return [name for name, _ in names], findings


def run(root, out):
    try:
        names, findings = check(root)
    except Unreadable as why:
        print(f"{TAG}: FAIL {why}")
        return 2
    for kind, at, detail in findings:
        print(f"{TAG}: FAIL {kind} {at}: {detail}")
    if findings:
        print(f"{TAG}: FAIL findings={len(findings)}")
        return 1
    data = "".join(f"{name}\n" for name in names).encode("utf-8")
    try:
        if out is not None and not (out.is_file() and
                                    out.read_bytes() == data):
            out.parent.mkdir(parents=True, exist_ok=True)
            temporary = out.parent / f".{out.name}.{os.getpid()}.tmp"
            try:
                with open(temporary, "xb") as stream:
                    stream.write(data)
                os.replace(temporary, out)
            finally:
                temporary.unlink(missing_ok=True)
    except OSError as why:
        print(f"{TAG}: FAIL {out}: {why}")
        return 1
    print(f"{TAG}: PASS statements={len(names)} modules={len(MODULES)}")
    return 0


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
    paths = [f"{PROOF}/{module}.v" for module in MODULES + (REPORTS,)]
    sources = {path: (REPO / path).read_text(encoding="utf-8")
               for path in paths}
    first, repr_, validate, reports = paths[0], paths[1], paths[2], paths[-1]
    # The old step 6's two extractions, which agree on the repository's
    # modules: the control is checked against them.
    plain = re.findall(r"^Print Assumptions (\S+)\.$", sources[reports],
                       re.M)
    count = sum(len(re.findall(r"^(?:Theorem|Lemma|Corollary) ",
                               sources[path], re.M)) for path in paths[:-1])
    results = []

    def case(name, passed, detail=""):
        results.append(bool(passed))
        print(f"{'ok  ' if passed else 'FAIL'} {name}"
              f"{'' if passed else ': ' + str(detail).strip()[-600:]}")

    def tree(name, texts):
        root = scratch / name
        for path, text in texts.items():
            if text is not None:
                (root / path).parent.mkdir(parents=True, exist_ok=True)
                (root / path).write_bytes(text if isinstance(text, bytes)
                                          else text.encode("utf-8"))
        return root

    def command(*options):
        done = subprocess.run([sys.executable, "-I", "-B", str(pathlib.Path(
            __file__).resolve()), *options], capture_output=True, text=True,
            check=False)
        return done.returncode, done.stdout + done.stderr

    def at(path, test, n=0, after=-1):
        """(start, end, line) of path's n-th sentence past after whose
        words pass test."""
        found = sentences(removed(path, sources[path]))[0]
        start, period = [(start, period) for _, start, period, body in found
                         if start > after and test(body.split())][n]
        return start, period + 1, line(sources[path], start)

    def statement(path, n=0):
        start, end, number = at(path, lambda words: words[0] in STATEMENTS, n)
        word = WORD.match(sources[path], start).group()
        name = NAME.match(sources[path], start + len(word)).group(1)
        return start, end, word, f"{pathlib.Path(path).stem}.{name}", number

    def opening_case(path, form, kind="forbidden",
                     more=("qed-count", "report-unknown")):
        start, _, word, _, number = statement(path)
        return [(path, start, start + len(word), form.format(word))], [
            (kind, path, number)] + [(other, reports if other.startswith(
                "report") else path, None) for other in more]

    def appended(path, new, kind):
        end = len(sources[path])
        return [(path, end, end, new)], [(kind, path, sources[path].count(
            "\n") + new.count("\n"))]

    try:
        one, two = statement(first), statement(first, 1)
        qed = at(first, lambda words: words == ["Qed"], after=one[0])
        lemma = sources[first][one[0]:qed[1]]
        r1, r2 = (at(reports, lambda words, name=name: words[-1:] == [name])
                  for name in (one[3], two[3]))
        texts = [sources[reports][r[0]:r[1]] for r in (r1, r2)]
        q = at(validate, lambda words: words == ["Qed"])
        proof = at(first, lambda words: words == ["Proof"])
        require = at(reports, lambda words: words[0] == "Require", 2)
        derive = at(reports, lambda words: "Model03Derive" in words)
        claims = at(reports, lambda words: words == ["Require",
                                                     "Model03Claims"])
        end = len(sources[reports])

        def requires(new, kind):
            return [(reports, require[1], require[1], f"\n{new}")], [
                (kind, reports, require[2] + 1)]
        cases = [
            ("statement-indented", *opening_case(
                paths[3], "  {}", "statement-indent", ())),
            ("local-lemma", *opening_case(paths[4], "Local {}")),
            ("global-lemma", *opening_case(paths[5], "Global {}")),
            ("attribute-lemma", *opening_case(paths[6], "#[local] {}")),
            ("program-lemma", *opening_case(paths[7], "Program {}")),
            ("polymorphic-lemma", *opening_case(paths[8], "Polymorphic {}")),
            ("monomorphic-lemma", *opening_case(paths[9], "Monomorphic {}")),
            ("local-fact", *opening_case(paths[3], "Local Fact")),
            *((word.lower(), *opening_case(paths[3], word)) for word in (
                "Proposition", "Fact", "Remark", "Property", "Goal")),
            *((word.lower(), [(validate, q[0], q[1] - 1, word)], [
                ("forbidden", validate, q[2]), ("qed-count", validate, None)])
              for word in ("Defined", "Admitted", "Abort", "Save")),
            ("statement-nameless", *opening_case(
                first, "{} _", "statement-name", ("report-unknown",))),
            ("statement-with", [(first, one[1] - 1, one[1] - 1,
                                 " with seeded : True")],
             [("statement-with", first, one[4])]),
            ("statement-match-with", [(first, one[1] - 1, one[1] - 1, r" /\ "
                                       "match tt with tt => True end")], []),
            ("statement-twice", [(first, qed[1], qed[1], "\n" + lemma)],
             [("statement-twice", first, qed[2] + 1)]),
            ("statement-in-comment", [(first, one[0], qed[1], f"(* {lemma} "
                                       "*)")],
             [("report-unknown", reports, r1[2])]),
            ("definition-qed", *appended(repr_, "\nDefinition seeded : True."
                                         "\nProof.\nexact I.\nQed.\n",
                                         "qed-count")),
            ("proof-term", [(first, proof[0], proof[1] - 1, "Proof I")],
             [("proof-form", first, proof[2])]),
            ("qed-in-comment", [(first, one[0], one[0], "(* Qed. *)\n")], []),
            ("braces-and-bullets", [(first, qed[0], qed[0], "- { idtac. }\n")],
             []),
            ("comment-nested", [(first, one[0], one[0], "(* (* *)\nLemma "
                                 "seeded : True.\nProof.\nexact I.\nQed.\n*)\n"
                                 )], []),
            ("string-holds-sentences", [(first, one[0], one[0], 'Definition '
                                         's := "Qed.\nLemma s : True.".\n')],
             []),
            ("string-in-comment", [(first, one[0], one[0], (
                '(* A comment that holds a string that holds "*)", then\n'
                "Lemma seeded : True.\nProof.\nexact I.\nQed.\n*)\n"))], []),
            ("split-dots", *appended(repr_, "\nDefinition seeded := 0 .. 1.\n",
                                     "split")),
            ("split-empty", *appended(repr_, "\n.\n", "split")),
            ("split-tail", *appended(repr_, "\nCheck 0\n", "split")),
            ("report-missing", [(reports, r1[0], r1[1], "")],
             [("report-missing", first, one[4])]),
            ("report-twice", [(reports, r1[1], r1[1], f"\n{texts[0]}")],
             [("report-twice", reports, r1[2] + 1)]),
            ("report-in-comment", [(reports, r1[0], r1[1], f"(* {texts[0]} "
                                    "*)")],
             [("report-missing", first, one[4])]),
            ("report-comment-and-double-space", [(
                reports, r2[0], r2[1], f"(*\n{texts[1]}\n*)\nPrint  "
                f"Assumptions {one[3]}.")],
             [("report-missing", first, two[4]),
              ("report-twice", reports, r2[2] + 3)]),
            ("report-unknown", *appended(
                reports, "Print Assumptions Model03List.not_a_statement.\n",
                "report-unknown")),
            ("report-order", [(reports, r1[0], r1[1], texts[1]),
                              (reports, r2[0], r2[1], texts[0])],
             [("report-order", reports, r1[2])]),
            ("report-bullet", [(reports, r1[0], r1[0], "- ")],
             [("report-other", reports, r1[2]),
              ("report-missing", first, one[4])]),
            ("report-extra-word", [(reports, r1[1] - 1, r1[1] - 1, " x")],
             [("report-other", reports, r1[2]),
              ("report-missing", first, one[4])]),
            ("report-unqualified", [(reports, r1[0], r1[1], "Print Assumptions"
                                     f" {one[3].split('.')[1]}.")],
             [("report-other", reports, r1[2]),
              ("report-missing", first, one[4])]),
            ("require-other", *requires("Require Model03Oracle.",
                                        "require-other")),
            ("require-twice", *requires("Require Model03List.",
                                        "require-twice")),
            ("report-other", *requires("Check 0.", "report-other")),
            ("require-missing", [(reports, derive[0], derive[1], sources[
                reports][derive[0]:derive[1]].replace(" Model03Derive", ""))],
             [("require-missing", reports, None)]),
            ("require-import", [(reports, claims[0], claims[1],
                                 "Require Import Model03Claims.")],
             [("report-other", reports, claims[2]),
              ("require-missing", reports, None)]),
            ("require-late", [(reports, claims[0], claims[1], ""), (
                reports, end, end, "Require Model03Claims.\n")],
             [("require-order", reports, sources[reports].count("\n") + 1)
              ]),
        ]
    except (IndexError, AttributeError, Unreadable) as why:
        case("seeds", False, f"{type(why).__name__}: {why}")
        cases = []
    control = tree("control", sources)
    try:
        names, findings = check(control)
        case("control", not findings and names == plain and len(names) ==
             count, findings or names[:3])
    except Unreadable as why:
        case("control", False, why)
    out = control / "build/statements.txt"
    code, text = command("--root", str(control), "--out", str(out))
    case("control-command", code == 0 and text == f"{TAG}: PASS statements="
         f"{count} modules={len(MODULES)}\n" and out.is_file() and
         out.read_text(encoding="utf-8") == "".join(
             f"{name}\n" for name in plain), text)
    for name, edits, expected in cases:
        texts = dict(sources)
        for path, start, end, new in sorted(edits, key=lambda e: -e[1]):
            texts[path] = texts[path][:start] + new + texts[path][end:]
        try:
            findings = check(tree(name, texts))[1]
        except Unreadable as why:
            case(name, False, why)
            continue
        got = sorted((kind, *at.rsplit(":", 1)) for kind, at, _ in findings)
        want = sorted(expected, key=lambda item: item[:2])
        case(name, len(got) == len(want) and all(
            one[:2] == other[:2] and other[2] in (None, int(one[2]))
            for one, other in zip(got, want)), findings)
    none = {path: "(* No sentence. *)\n" for path in paths[:-1]}
    none[reports] = f"Require {' '.join(MODULES)}.\n"
    findings = check(tree("statements-none", none))[1]
    case("statements-none", [item[:2] for item in findings] == [
        ("statements-none", f"{first}:1")], findings)
    failing = scratch / "report-missing"
    code, text = command("--root", str(failing), "--out", str(
        failing / "build/statements.txt"))
    case("finding-command", code == 1 and text.splitlines()[-1] ==
         f"{TAG}: FAIL findings=1" and not (
             failing / "build/statements.txt").exists(), text)
    for name, path, data, cause in (
            ("comment-unterminated", repr_, sources[repr_] + "(* open\n",
             "a comment that does not end"),
            ("string-unterminated", repr_, sources[repr_] + 'Check "open.\n',
             "a string that does not end"),
            ("module-absent", paths[6], None, "No such file"),
            ("module-not-utf8", paths[6], b"(* \xff *)\n", "utf-8")):
        code, text = command("--root", str(tree(f"unreadable-{name}", dict(
            sources, **{path: data}))))
        case(name, code == 2 and len(text.splitlines()) == 1 and
             text.startswith(f"{TAG}: FAIL {path}") and cause in text, text)
    code, text = command("--root", str(control), "--out", str(
        scratch / "outside.txt"))
    case("out-outside-build", code == 2 and "must lie under" in text and
         not (scratch / "outside.txt").exists(), text)
    (control / "build/blocked").mkdir(parents=True)
    code, text = command("--root", str(control), "--out", str(
        control / "build/blocked"))
    case("out-unwritable", code == 1 and text.startswith(
        f"{TAG}: FAIL {control / 'build/blocked'}"), text)
    usages = [command(*words) for words in (
        [], ["--self-test", "--root", "x"], ["--root", "x", "--scratch", "y"])]
    case("usage", all(code == 2 and "usage:" in text for code, text in
                      usages), usages)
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
        return self_test(args.scratch or REPO /
                         "build/model/model03/statements-self-test")
    if args.scratch or not args.root:
        parser.error("--root is required; --scratch goes with --self-test")
    root = args.root.resolve()
    out = args.out.resolve() if args.out else None
    if out is not None and not out.is_relative_to((root / "build").resolve()):
        parser.error(f"--out {out} must lie under {root / 'build'}")
    return run(root, out)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
