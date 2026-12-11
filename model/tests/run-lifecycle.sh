#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
#
# The model of MVP M18's lifecycle and notification
# (planning/mvp-m18-design.md, 4.12, "The gate"): run the text checker's
# own cases; check the modules' text before they are compiled (the files
# proof/Lifecycle*.v exactly this script's list; no statement kind but
# Theorem and Lemma, each opened by Proof and closed by Qed; nothing
# declared inside a proof; Theorem in the claim modules alone; each named
# obligation of 4.12's table a Theorem of LifecycleClaims; the reports
# module's exact form); grep them with tests/run-proofs.sh's escape-hatch
# pattern; compile them in order against the standard library alone;
# check them with rocq check -o, which must name every statement among the
# constants that it checked and give a context summary with no axiom; and
# require one assumption report for each theorem of the claim modules,
# each closed under the global context. The text checker is this script's
# own: a Python program in a quoted here-document, which python3 -I -B
# reads. It reads nothing that another gate builds, and writes only
# build/model/lifecycle/.
set -eu
# The project's rule for its tools is set -euo pipefail; /bin/sh is bash
# on the host and in the model's pinned image, which both have the option.
# shellcheck disable=SC3040
set -o pipefail
umask 077
set -C

model=$(CDPATH='' cd -- "$(dirname -- "$0")/.." && pwd)
repository=$(CDPATH='' cd -- "$model/.." && pwd)
proof=$model/proof
tests=$model/tests
build=$repository/build/model/lifecycle
ROCQ=${ROCQ:-rocq}
tag='Beryllium MVP lifecycle model (M18)'
modules='LifecycleModel LifecycleFacts LifecycleInvariant LifecycleProgress
	LifecycleClaims LifecycleRestart'
claims='LifecycleClaims LifecycleRestart'
reports='LifecycleAssumptions'
obligations='entry_after_events authority_immutable request_safety
	first_entry_fresh install_before_entry no_wait_on_guest'

fail()
{
	printf '%s: FAIL %s\n' "$tag" "$*"
	exit 1
}

# check ARGUMENT...: the text checker, read from the here-document below;
# its usage is its opening text's second paragraph.
check()
{
	python3 -I -B - "$@" <<'CHECKER'
"""The text rules of the lifecycle model's gate.

  check --self-test
  check sources PROOF MODULES CLAIMS REPORTS OBLIGATIONS
  check outputs PROOF MODULES CLAIMS REPORTS OBLIGATIONS REPORTS_LOG CHECK_LOG

tests/run-lifecycle.sh runs this program, its own text
(planning/mvp-m18-design.md, 4.12, "The gate"). PROOF is the directory
of the modules; MODULES names them in their order of compilation, CLAIMS
the claim modules among them, and OBLIGATIONS the obligations of 4.12's
table, each to be declared by a Theorem of the first claim module (each a
string of names separated by white space); REPORTS is the reports
module. `sources` reads the modules before they are compiled; `outputs`
reads the reports module's compile output and the output of
`rocq check -o`.

Comments (nested, with the strings inside them read as Rocq reads them)
and strings are removed first, and the rest is cut into sentences at each
period that white space or the end follows. One fixed cut marks the
proofs: a proof runs from a sentence that begins with Proof to the next
that begins with an end word. A statement is a sentence outside a proof
whose first word, after any prefix or attribute, is one of Rocq's
statement kinds. The rules are independent checks over that cut; each
has a case in the self-test that it alone refuses. Rules 1 to 14 and 20
read the sources; rules 15 to 19 the outputs.

 1 an unterminated comment or string
 2 text after the last sentence
 3 outside a proof, a sentence that is not on the allowlist
 4 a statement that holds `with` or `:=`
 5 a statement that a proof's opening sentence does not follow at once
 6 a proof that ends other than in Qed
 7 inside a proof, a sentence that declares or opens a statement
 8 a proof's opening sentence that is not Proof alone
 9 a module whose counts of statements, of proofs opened, and of proofs
   ended differ (each end a Qed, by rule 6)
10 a set of files PROOF/Lifecycle*.v that is not the list, or one that is
   not a regular file
11 a Theorem outside the claim modules
12 a reports module that is not one Require Import of the claim modules,
   in order, then one Print Assumptions for each Theorem of the claim
   modules, in order
13 no Theorem in the claim modules (so no count of reports is zero)
14 a named obligation that no Theorem of the first claim module declares
15 a reports output whose count of "Closed under the global context" is
   not the count of reports
16 a checker output without "Modules were successfully checked"
17 a statement that the checker's output does not name as a checked
   constant
18 a context summary whose axioms, type-in-type constants, unsafe
   fixpoints, or assumed positivity are not <none>
19 a context summary that does not say that Set is predicative and that
   rewrite rules are not allowed
20 a name declared twice, in one module or in two: the name after
   Definition, Fixpoint, Inductive, Record, Ltac, Theorem, or Lemma at
   the head of a sentence outside a proof, all in one namespace. It does
   not see the names that such a sentence declares inside it: an
   inductive type's constructors, a record's constructor and fields, and
   the second and later names of a definition joined by `with`

It prints its findings and exits 1, or prints a PASS line with its
counts; it writes nothing.
"""

import os
import re
import stat
import sys

TAG_SOURCES = "BE_MODEL_LIFECYCLE_SOURCES"
TAG_OUTPUTS = "BE_MODEL_LIFECYCLE_OUTPUTS"
TAG_SELF_TEST = "BE_MODEL_LIFECYCLE_CHECK_SELF_TEST"

KINDS = ("Theorem", "Lemma", "Corollary", "Proposition", "Fact", "Remark",
         "Property", "Example", "Goal")
PREFIXES = ("Local", "Global", "Program", "Polymorphic", "Monomorphic",
            "Private", "Cumulative", "NonCumulative")
ENDS = ("Qed", "Defined", "Admitted", "Abort", "Save")
DECLARING = ("Definition", "Fixpoint", "Inductive", "Record", "Ltac",
             "Theorem", "Lemma")
DECLARE = KINDS + PREFIXES + (
    "Definition", "Fixpoint", "CoFixpoint", "Let", "Instance", "Axiom",
    "Axioms", "Parameter", "Parameters", "Variable", "Variables",
    "Hypothesis", "Hypotheses", "Conjecture", "Conjectures", "Context",
    "Section", "Module", "End", "Require", "Import", "Export", "From",
    "Hint", "Set", "Unset", "Opaque", "Transparent", "Ltac", "Notation",
    "Arguments", "Inductive", "CoInductive", "Variant", "Record",
    "Structure", "Class", "Existing", "Canonical", "Coercion", "Declare",
    "Load", "Extraction", "Redirect", "Proof")
IDENT = r"[A-Za-z_][A-Za-z0-9_']*"
ALLOW = [re.compile(pattern) for pattern in (
    r"From Stdlib Require Import( [A-Z][A-Za-z0-9_]*)+",
    r"Import ListNotations",
    rf"(Definition|Fixpoint) {IDENT}\b.*:=.*",
    rf"Inductive {IDENT}\b.*",
    rf"Record {IDENT}\b.*:=.*",
    rf"Ltac {IDENT}\b.*:=.*",
    rf"(Theorem|Lemma) {IDENT}\b.*")]
REQUIRE = re.compile(r"Require Import((?: Lifecycle[A-Za-z0-9_]*)+)")
MODULE_FILE = re.compile(r"Lifecycle[A-Za-z0-9_]*\.v")
CLOSED = "Closed under the global context"
CHECKED = "Modules were successfully checked"
NONE_LINES = (
    "* Axioms: <none>",
    "* Constants/Inductives relying on type-in-type: <none>",
    "* Constants/Inductives relying on unsafe (co)fixpoints: <none>",
    "* Inductives whose positivity is assumed: <none>")
THEORY_LINES = (
    "* Theory: Set is predicative",
    "* Theory: Rewrite rules are not allowed")


# ------------------------------------------------------------------ text
def string_end(text, start):
    """The index after the string that opens at START, or None."""
    index = start + 1
    while index < len(text):
        if text[index] == '"':
            if text.startswith('""', index):
                index += 2
                continue
            return index + 1
        index += 1
    return None


def lex(text):
    """(code, problem): TEXT with each comment replaced by a space and each
    string by "", and the first lexical problem, or None. At a problem the
    rest of TEXT is left out of the code."""
    out, index = [], 0
    while index < len(text):
        if text[index] == '"':
            end = string_end(text, index)
            if end is None:
                return "".join(out), "an unterminated string"
            out.append('""')
            index = end
        elif text.startswith("(*", index):
            depth, index = 1, index + 2
            while depth:
                if index >= len(text):
                    return "".join(out), "an unterminated comment"
                if text.startswith("(*", index):
                    depth, index = depth + 1, index + 2
                elif text.startswith("*)", index):
                    depth, index = depth - 1, index + 2
                elif text[index] == '"':
                    end = string_end(text, index)
                    if end is None:
                        return "".join(out), "an unterminated string"
                    index = end
                else:
                    index += 1
            out.append(" ")
        else:
            out.append(text[index])
            index += 1
    return "".join(out), None


def sentences(code):
    """(sentences, trailing): CODE cut at each period that white space or
    the end follows, each sentence with its white space made single and
    the bullets and braces that open it dropped; and the text after the
    last sentence."""
    parts = re.split(r"\.(?=\s|$)", code)
    cut = [re.sub(r"^[-+*{}\s]*", "", " ".join(part.split()))
           for part in parts[:-1]]
    return cut, re.sub(r"[-+*{}\s]", "", parts[-1])


def first(sentence):
    return sentence.split(" ", 1)[0]


def after_prefixes(sentence):
    """SENTENCE's words after its prefixes and attributes."""
    words, index = sentence.split(" "), 0
    while index < len(words):
        if words[index] in PREFIXES:
            index += 1
        elif words[index].startswith("#["):
            while index < len(words) and not words[index].endswith("]"):
                index += 1
            index += 1
        else:
            break
    return words[index:]


def kind(sentence):
    words = after_prefixes(sentence)
    return words[0] if words and words[0] in KINDS else None


def name(sentence):
    words = after_prefixes(sentence)
    found = re.match(IDENT, words[1]) if len(words) > 1 else None
    return found[0] if found else ""


def declaring(sentence):
    words = after_prefixes(sentence)
    return bool(words) and words[0] in DECLARING


def marks(cut):
    """[(sentence, role)], role open, body, or end inside a proof, and
    None outside one."""
    out, inside = [], False
    for sentence in cut:
        if not inside and first(sentence) == "Proof":
            out.append((sentence, "open"))
            inside = True
        elif inside and first(sentence) in ENDS:
            out.append((sentence, "end"))
            inside = False
        else:
            out.append((sentence, "body" if inside else None))
    return out


class Module:
    """One module's text, cut."""

    def __init__(self, module, text):
        self.module = module
        code, self.problem = lex(text)
        cut, self.trailing = sentences(code)
        self.marked = marks(cut)
        self.statements = [(kind(sentence), name(sentence), index)
                           for index, (sentence, role) in
                           enumerate(self.marked)
                           if role is None and kind(sentence)]
        self.declared = [name(sentence) for sentence, role in self.marked
                         if role is None and declaring(sentence)]

    def theorems(self):
        return [label for found, label, _ in self.statements
                if found == "Theorem"]


# ----------------------------------------------------------------- rules
def rule_1(module, context):
    if module.problem:
        yield f"{module.module}: {module.problem}"


def rule_2(module, context):
    if module.trailing:
        yield f"{module.module}: text after the last sentence"


def rule_3(module, context):
    earlier = context["modules"][:context["modules"].index(module.module)]
    for sentence, role in module.marked:
        if role is not None:
            continue
        required = REQUIRE.fullmatch(sentence)
        if required:
            if any(part not in earlier for part in required[1].split()):
                yield (f"{module.module}: requires a module that is not "
                       f"before it: {sentence[:60]!r}")
        elif not any(pattern.fullmatch(sentence) for pattern in ALLOW):
            yield f"{module.module}: not on the allowlist: {sentence[:60]!r}"


def rule_4(module, context):
    for _, label, index in module.statements:
        tokens = re.findall(rf"{IDENT}|:=", module.marked[index][0])
        if "with" in tokens or ":=" in tokens:
            yield f"{module.module}: {label}'s statement holds with or :="


def rule_5(module, context):
    for _, label, index in module.statements:
        if index + 1 >= len(module.marked) or \
                module.marked[index + 1][1] != "open":
            yield f"{module.module}: no proof follows {label}'s statement"


def rule_6(module, context):
    for sentence, role in module.marked:
        if role == "end" and sentence != "Qed":
            yield f"{module.module}: a proof ends in {sentence[:20]!r}"


def rule_7(module, context):
    for sentence, role in module.marked:
        if role == "body" and (first(sentence) in DECLARE or
                               sentence.startswith("#[")):
            yield f"{module.module}: inside a proof: {sentence[:60]!r}"


def rule_8(module, context):
    for sentence, role in module.marked:
        if role == "open" and sentence != "Proof":
            yield f"{module.module}: a proof opens with {sentence[:30]!r}"


def rule_9(module, context):
    opened = sum(1 for _, role in module.marked if role == "open")
    ended = sum(1 for _, role in module.marked if role == "end")
    if not len(module.statements) == opened == ended:
        yield (f"{module.module}: statements={len(module.statements)} "
               f"proofs_opened={opened} proofs_ended={ended}")


def rule_11(module, context):
    if module.module not in context["claims"]:
        for label in module.theorems():
            yield f"{module.module}: Theorem {label} outside the claim modules"


MODULE_RULES = {1: rule_1, 2: rule_2, 3: rule_3, 4: rule_4, 5: rule_5,
                6: rule_6, 7: rule_7, 8: rule_8, 9: rule_9, 11: rule_11}


def rule_10(context):
    wanted = set(context["modules"]) | {context["reports"]}
    found = {entry[:-2] for entry, _ in context["listing"]}
    for entry, regular in context["listing"]:
        if not regular:
            yield f"{entry} is not a regular file"
    for missing in sorted(wanted - found):
        yield f"{missing}.v is missing"
    for extra in sorted(found - wanted):
        yield f"{extra}.v is not in the list of modules"


def claim_theorems(context):
    return [label for claim in context["claims"]
            for label in context["texts"][claim].theorems()]


def rule_12(context):
    reports = context["texts"][context["reports"]]
    wanted = ["Require Import " + " ".join(context["claims"])] + \
        [f"Print Assumptions {label}" for label in claim_theorems(context)]
    if [sentence for sentence, _ in reports.marked] != wanted:
        yield (f"{context['reports']}: not exactly the claim modules' "
               "Require Import and one report for each claim, in order")


def rule_13(context):
    if not claim_theorems(context):
        yield "the claim modules hold no Theorem"


def rule_14(context):
    holder = context["claims"][0]
    theorems = context["texts"][holder].theorems()
    for label in context["obligations"]:
        if label not in theorems:
            yield f"the obligation {label} is not a Theorem of {holder}"


def rule_20(context):
    seen = {}
    for module in context["modules"]:
        for label in context["texts"][module].declared:
            if label in seen:
                yield (f"{label} is declared twice: in {seen[label]} and "
                       f"in {module}")
            seen.setdefault(label, module)


SET_RULES = {10: rule_10, 12: rule_12, 13: rule_13, 14: rule_14,
             20: rule_20}


def report_count(context):
    return sum(1 for sentence, _ in context["texts"][context["reports"]].marked
               if sentence.startswith("Print Assumptions "))


def closed_count(context):
    return sum(1 for line in context["reports_log"].splitlines()
               if line.strip() == CLOSED)


def rule_15(context):
    if closed_count(context) != report_count(context):
        yield (f"{closed_count(context)} of {report_count(context)} "
               "assumption reports closed under the global context")


def rule_16(context):
    if CHECKED not in [line.strip() for line in
                       context["check_log"].splitlines()]:
        yield "rocq check did not say that the modules were checked"


def rule_17(context):
    checked = {line.strip() for line in context["check_log"].splitlines()}
    for module in context["modules"]:
        for _, label, _ in context["texts"][module].statements:
            if f"checking cst:{module}.{label}" not in checked:
                yield f"rocq check did not check {module}.{label}"


def rule_18(context):
    lines = [line.strip() for line in context["check_log"].splitlines()]
    for line in NONE_LINES:
        if line not in lines:
            yield f"the context summary lacks {line!r}"


def rule_19(context):
    lines = [line.strip() for line in context["check_log"].splitlines()]
    for line in THEORY_LINES:
        if line not in lines:
            yield f"the context summary lacks {line!r}"


OUTPUT_RULES = {15: rule_15, 16: rule_16, 17: rule_17, 18: rule_18,
                19: rule_19}


# ----------------------------------------------------------------- drive
def context_of(modules, claims, reports, obligations, texts, listing):
    return {"modules": modules, "claims": claims, "reports": reports,
            "obligations": obligations,
            "texts": {module: Module(module, text)
                      for module, text in texts.items()},
            "listing": listing}


def source_findings(context):
    """[(rule, message)] of the source rules. A module that a rule needs
    and that is missing leaves its rules unrun: rule 10 names it."""
    found = []
    for rule, check in SET_RULES.items():
        if rule != 10 and any(module not in context["texts"] for module in
                              context["modules"] + [context["reports"]]):
            continue
        found += [(rule, message) for message in check(context)]
    for module in context["modules"]:
        if module in context["texts"]:
            for rule, check in MODULE_RULES.items():
                found += [(rule, message) for message in
                          check(context["texts"][module], context)]
    reports = context["texts"].get(context["reports"])
    if reports is not None:
        for rule in (1, 2):
            found += [(rule, message) for message in
                      MODULE_RULES[rule](reports, context)]
    return found


def output_findings(context):
    return [(rule, message) for rule, check in OUTPUT_RULES.items()
            for message in check(context)]


def read_sources(proof, modules, claims, reports, obligations):
    listing = []
    for entry in sorted(os.listdir(proof)):
        if MODULE_FILE.fullmatch(entry):
            mode = os.lstat(os.path.join(proof, entry)).st_mode
            listing.append((entry, stat.S_ISREG(mode)))
    regular = {entry[:-2] for entry, ok in listing if ok}
    texts = {}
    for module in modules + [reports]:
        if module in regular:
            with open(os.path.join(proof, module + ".v"),
                      encoding="utf-8") as source:
                texts[module] = source.read()
    return context_of(modules, claims, reports, obligations, texts, listing)


def arguments(argv):
    proof, modules, claims, reports, obligations = argv[:5]
    modules, claims = modules.split(), claims.split()
    obligations = obligations.split()
    if not modules or not claims or not set(claims) <= set(modules) or \
            reports in modules or not obligations:
        raise SystemExit("check: the claim modules must be among the "
                         "modules, the reports module apart, and the "
                         "obligations named")
    return proof, modules, claims, reports, obligations


def report(found):
    for rule, message in found:
        print(f"check: FAIL rule {rule}: {message}")
    return 1 if found else 0


def sources(argv):
    context = read_sources(*arguments(argv))
    found = source_findings(context)
    if found:
        return report(found)
    statements = sum(len(context["texts"][module].statements)
                     for module in context["modules"])
    theorems = len(claim_theorems(context))
    print(f"{TAG_SOURCES}: PASS modules={len(context['modules']) + 1} "
          f"statements={statements} theorems={theorems} "
          f"lemmas={statements - theorems}")
    return 0


def outputs(argv):
    context = read_sources(*arguments(argv))
    found = source_findings(context)
    if found:
        return report(found)
    for key, path in (("reports_log", argv[5]), ("check_log", argv[6])):
        with open(path, encoding="utf-8", errors="replace") as log:
            context[key] = log.read()
    found = output_findings(context)
    if found:
        return report(found)
    print(f"{TAG_OUTPUTS}: PASS reports={report_count(context)} "
          f"closed={closed_count(context)} "
          f"obligations={len(context['obligations'])}")
    return 0


# ------------------------------------------------------------- self-test
GOOD_A = """\
(* SPDX-License-Identifier: GPL-3.0-only *)
(* a comment (* nested, with a string " *) " *) and its end *)
From Stdlib Require Import Bool List.
Import ListNotations.
Definition label_a := "a. b (* c".
Inductive colour : Type := Red | Green.
Record pair_r : Type := { first_r : nat; second_r : nat }.
Fixpoint length_a (l : list nat) : nat :=
  match l with [] => 0 | _ :: r => S (length_a r) end.
Ltac finish := repeat match goal with |- _ /\\ _ => split end.
Lemma helper_a (n : nat) : n = n.
Proof.
  - reflexivity.
Qed.
"""
GOOD_B = """\
Require Import LifecycleA.
Theorem claim_b : forall n, n + 0 = n.
Proof. { intros n. } { rewrite <- plus_n_O. reflexivity. } Qed.
Lemma helper_b : True.
Proof. exact I. Qed.
"""
GOOD_C = """\
Require Import LifecycleA LifecycleB.
Theorem claim_c : True.
Proof. exact I. Qed.
"""
GOOD_R = """\
(* the reports *)
Require Import LifecycleB LifecycleC.
Print Assumptions claim_b.
Print Assumptions claim_c.
"""
GOOD_REPORTS_LOG = CLOSED + "\n" + CLOSED + "\n"
GOOD_CHECK_LOG = """\
  checking cst:LifecycleA.helper_a
  checking cst:LifecycleB.claim_b
  checking cst:LifecycleB.helper_b
  checking cst:LifecycleC.claim_c
Modules were successfully checked

CONTEXT SUMMARY
===============

* Theory: Set is predicative

* Theory: Rewrite rules are not allowed

* Axioms: <none>

* Constants/Inductives relying on type-in-type: <none>

* Constants/Inductives relying on unsafe (co)fixpoints: <none>

* Inductives whose positivity is assumed: <none>
"""
LISTING = [("LifecycleA.v", True), ("LifecycleB.v", True),
           ("LifecycleC.v", True), ("LifecycleR.v", True)]
TAIL = "\nLemma tail_a : True.\nProof. exact I. Qed.\n"
THREE = "Require Import LifecycleB LifecycleC.\n"

# (rule, the fixture's changes: a, b, c, r for module A's added text and
# B's, C's, and the reports' texts; listing; obligations)
SOURCE_CASES = [
    (1, {"a": "(* x"}),
    (1, {"a": '"x.'}),
    (1, {"a": '(* "x *)'}),
    (2, {"a": "Lemma a : True"}),
    (3, {"a": "Corollary a : True. Proof. exact I. Qed."}),
    (3, {"a": "Local Lemma a : True. Proof. exact I. Qed."}),
    (3, {"a": "#[local] Lemma a : True. Proof. exact I. Qed."}),
    (3, {"a": "#[ local ] Lemma a : True. Proof. exact I. Qed."}),
    (3, {"a": "Program Definition x : nat := 0."}),
    (3, {"a": "Axiom x : False."}),
    (3, {"a": "Require Import Policy."}),
    (3, {"a": "Declare ML Module \"x\"."}),
    (3, {"a": "Require Import LifecycleB."}),
    (4, {"a": "Lemma a : True with b : True. Proof. exact I. Qed."}),
    (4, {"a": "Lemma a : let x := 0 in x = 0. Proof. reflexivity. Qed."}),
    (5, {"a": "Lemma a : True. Definition x := 0. Proof. exact I. Qed."}),
    (6, {"a": "Lemma a : True. Proof. exact I. Defined."}),
    (6, {"a": "Lemma a : True. Proof. exact I. Admitted."}),
    (6, {"a": "Lemma a : True. Proof. Abort."}),
    (7, {"a": "Lemma a : True. Proof. Lemma b : True. exact I. Qed."}),
    (7, {"a": "Lemma a : True. Proof. Axiom b : False. exact I. Qed."}),
    (7, {"a": "Lemma a : True. Proof. #[local] Definition x := 0. "
              "exact I. Qed."}),
    (8, {"a": "Lemma a : True. Proof using. exact I. Qed."}),
    (9, {"a": "Proof. exact I. Qed."}),
    (9, {"a": "Lemma a : True. Proof. exact I."}),
    (10, {"listing": LISTING + [("LifecycleX.v", True)]}),
    (10, {"listing": LISTING[:3]}),
    (10, {"listing": LISTING[:3] + [("LifecycleR.v", False)]}),
    (11, {"a": "Theorem a : True. Proof. exact I. Qed."}),
    (12, {"r": THREE}),
    (12, {"r": GOOD_R + "Check claim_b.\n"}),
    (12, {"b": GOOD_B + "Theorem claim_x : True.\nProof. exact I. Qed.\n",
          "r": THREE + "Print Assumptions claim_x.\n"
               "Print Assumptions claim_b.\nPrint Assumptions claim_c.\n"}),
    (12, {"r": "Require Import LifecycleA LifecycleB LifecycleC.\n"
               "Print Assumptions claim_b.\nPrint Assumptions claim_c.\n"}),
    (12, {"r": "Require Import LifecycleC LifecycleB.\n"
               "Print Assumptions claim_c.\nPrint Assumptions claim_b.\n"}),
    (13, {"b": GOOD_B.replace("Theorem claim_b", "Lemma claim_b"),
          "c": GOOD_C.replace("Theorem claim_c", "Lemma claim_c"),
          "r": THREE, "obligations": []}),
    (14, {"obligations": ["claim_b", "claim_z"]}),
    (14, {"obligations": ["claim_b", "helper_b"]}),
    (14, {"obligations": ["claim_c"]}),
    (20, {"a": "Lemma helper_b : True. Proof. exact I. Qed."}),
    (20, {"a": "Definition label_a := 1."}),
    (20, {"a": "Inductive helper_b : Type := Hb."}),
    (20, {"a": "Ltac finish := idtac."}),
]

# (rule, the reports' compile output, the checker's output)
OUTPUT_CASES = [
    (15, "Axioms:\nfalse_case : False\n", None),
    (15, CLOSED + "\nAxioms:\nfalse_case : False\n", None),
    (16, None, GOOD_CHECK_LOG.replace(CHECKED + "\n", "")),
    (17, None, GOOD_CHECK_LOG.replace("  checking cst:LifecycleA.helper_a\n",
                                      "")),
    (17, None, GOOD_CHECK_LOG.replace("  checking cst:LifecycleB.helper_b\n",
                                      "")),
    (17, None, GOOD_CHECK_LOG.replace("  checking cst:LifecycleC.claim_c\n",
                                      "")),
    (18, None, GOOD_CHECK_LOG.replace(
        "* Axioms: <none>", "* Axioms:\n    LifecycleA.false_case")),
    (18, None, GOOD_CHECK_LOG.replace(
        "* Constants/Inductives relying on type-in-type: <none>",
        "* Constants/Inductives relying on type-in-type:\n"
        "    LifecycleA.colour")),
    (18, None, GOOD_CHECK_LOG.replace(
        "* Constants/Inductives relying on unsafe (co)fixpoints: <none>",
        "* Constants/Inductives relying on unsafe (co)fixpoints:\n"
        "    LifecycleA.length_a")),
    (18, None, GOOD_CHECK_LOG.replace(
        "* Inductives whose positivity is assumed: <none>",
        "* Inductives whose positivity is assumed:\n    LifecycleA.colour")),
    (19, None, GOOD_CHECK_LOG.replace("* Theory: Set is predicative", "")),
    (19, None, GOOD_CHECK_LOG.replace(
        "* Theory: Rewrite rules are not allowed", "")),
]


def fixture(a=None, b=None, c=None, r=None, listing=None, obligations=None):
    texts = {"LifecycleA": GOOD_A + (TAIL if a is None else a + "\n"),
             "LifecycleB": GOOD_B if b is None else b,
             "LifecycleC": GOOD_C if c is None else c,
             "LifecycleR": GOOD_R if r is None else r}
    return context_of(["LifecycleA", "LifecycleB", "LifecycleC"],
                      ["LifecycleB", "LifecycleC"], "LifecycleR",
                      ["claim_b"] if obligations is None else obligations,
                      texts, LISTING if listing is None else listing)


def with_logs(context, reports_log=None, check_log=None):
    context["reports_log"] = GOOD_REPORTS_LOG if reports_log is None \
        else reports_log
    context["check_log"] = (GOOD_CHECK_LOG if check_log is None else
                            check_log) + "  checking cst:LifecycleA.tail_a\n"
    return context


def self_test():
    failures, cases = [], 0
    good = with_logs(fixture())
    for found in (source_findings(good), output_findings(good)):
        if found:
            failures.append(f"the good fixture: {found}")
    for rule, changes in SOURCE_CASES:
        cases += 1
        rules = {found for found, _ in source_findings(fixture(**changes))}
        if rules != {rule}:
            failures.append(f"rule {rule}'s case found rules {sorted(rules)}"
                            f": {changes}"[:120])
    for rule, reports_log, check_log in OUTPUT_CASES:
        cases += 1
        context = with_logs(fixture(), reports_log, check_log)
        rules = {found for found, _ in output_findings(context)}
        if rules != {rule}:
            failures.append(f"rule {rule}'s output case found rules "
                            f"{sorted(rules)}")
    covered = {case[0] for case in SOURCE_CASES + OUTPUT_CASES}
    if not covered == set(MODULE_RULES) | set(SET_RULES) | \
            set(OUTPUT_RULES) == set(range(1, 21)):
        failures.append("a rule without a case, or a case without a rule")
    for failure in failures:
        print(f"{TAG_SELF_TEST}: FAIL {failure}")
    if failures:
        return 1
    print(f"{TAG_SELF_TEST}: PASS cases={cases}")
    return 0


def main(argv):
    if argv == ["--self-test"]:
        return self_test()
    if len(argv) == 6 and argv[0] == "sources":
        return sources(argv[1:])
    if len(argv) == 8 and argv[0] == "outputs":
        return outputs(argv[1:])
    print(__doc__.split("\n\n")[1], file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
CHECKER
}

started=$(date +%s)

# This is the runner's own output directory; replace only it.
rm -rf -- "$build"
mkdir -p -- "$repository/build/model"
mkdir -m 700 -- "$build"

# The text checker's own cases: each of its rules refuses its case alone.
check --self-test >"$build/self-test.log" 2>&1 ||
	fail "the text checker's self-test failed: see $build/self-test.log"
cases=$(sed -n \
	's/^BE_MODEL_LIFECYCLE_CHECK_SELF_TEST: PASS cases=\([0-9][0-9]*\)$/\1/p' \
	"$build/self-test.log")
[ -n "$cases" ] ||
	fail "the text checker's self-test printed no PASS line: see $build/self-test.log"

# The modules' text, before any is compiled.
check sources "$proof" "$modules" "$claims" "$reports" "$obligations" \
	>"$build/sources.log" 2>&1 ||
	fail "the modules' text was refused: see $build/sources.log"
sources=$(sed -n 's/^BE_MODEL_LIFECYCLE_SOURCES: PASS \(.*\)$/\1/p' \
	"$build/sources.log")
[ -n "$sources" ] ||
	fail "the text checker printed no PASS line: see $build/sources.log"

# tests/run-proofs.sh's escape-hatch pattern, read from it; it must catch
# its case, and nothing in the modules.
escape_pattern=$(sed -n "s/^escape_pattern='\(.*\)'$/\1/p" \
	"$tests/run-proofs.sh")
[ -n "$escape_pattern" ] ||
	fail 'tests/run-proofs.sh: escape_pattern not found'
printf '%s\n' 'Lemma escape_case : False.' 'Proof. admit. Qed.' \
	>"$build/escape-case.v"
grep -Eq "$escape_pattern" "$build/escape-case.v" ||
	fail 'the escape-hatch pattern does not catch its case'
if grep -En "$escape_pattern" "$proof"/Lifecycle*.v; then
	fail 'prohibited proof escape hatch found'
fi

# Compiled in order from build/model/lifecycle/, where lia keeps its
# cache, with no load path but that directory's: the standard library
# alone, and the modules before each.
for module in $modules $reports; do
	(cd "$build" && "$ROCQ" compile -q -R "$build" '' \
		-o "$build/$module.vo" "$proof/$module.v") \
		>"$build/$module.log" 2>&1 ||
		fail "$module.v did not compile: see $build/$module.log"
done

# shellcheck disable=SC2086
"$ROCQ" check -o -R "$build" '' $modules >"$build/rocq-check.log" 2>&1 ||
	fail "rocq check failed: see $build/rocq-check.log"

# Every statement checked, no axiom in the context, and one closed report
# for each claim.
check outputs "$proof" "$modules" "$claims" "$reports" "$obligations" \
	"$build/$reports.log" "$build/rocq-check.log" \
	>"$build/outputs.log" 2>&1 ||
	fail "the reports or the checker's output were refused: see $build/outputs.log"
outputs=$(sed -n 's/^BE_MODEL_LIFECYCLE_OUTPUTS: PASS \(.*\)$/\1/p' \
	"$build/outputs.log")
[ -n "$outputs" ] ||
	fail "the text checker printed no PASS line: see $build/outputs.log"

printf '%s: PASS %s %s self_test=%s seconds=%s\n' "$tag" "$sources" \
	"$outputs" "$cases" "$(($(date +%s) - started))"
