# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
"""The text rules of the mapping protocol model's gate.

tests/run-mapping.sh runs this file (planning/mvp-m16-design.md, 4.14,
"The gate"):

  check-mapping.py --self-test
  check-mapping.py sources PROOF MODULES CLAIMS REPORTS
  check-mapping.py outputs PROOF MODULES CLAIMS REPORTS REPORTS_LOG CHECK_LOG

PROOF is the directory of the modules; MODULES names them in their order
of compilation, and CLAIMS the claim modules among them (each a string of
names separated by spaces); REPORTS is the reports module. `sources`
reads the modules before they are compiled; `outputs` reads the reports
module's compile output and the output of `rocq check -o`.

Comments (nested, with the strings inside them read as Rocq reads them)
and strings are removed first, and the rest is cut into sentences at each
period that white space or the end follows. One fixed cut marks the
proofs: a proof runs from a sentence that begins with Proof to the next
that begins with an end word. A statement is a sentence outside a proof
whose first word, after any prefix or attribute, is one of Rocq's
statement kinds. The rules are independent checks over that cut; each
has a case in the self-test that it alone refuses. Rules 1 to 13 and 19
read the sources; rules 14 to 18 the outputs.

 1 an unterminated comment or string
 2 text after the last sentence
 3 outside a proof, a sentence that is not on the allowlist
 4 a statement that holds `with` or `:=`
 5 a statement that a proof's opening sentence does not follow at once
 6 a proof that ends other than in Qed
 7 inside a proof, a sentence that declares or opens a statement
 8 a proof's opening sentence that is not Proof alone
 9 a module whose counts of statements, of proofs opened, and of proofs
   ended differ
10 a set of files PROOF/Mapping*.v that is not the list, or one that is
   not a regular file
11 a Theorem outside the claim modules
12 a reports module that is not one Require Import of the claim modules,
   in order, then one Print Assumptions for each Theorem of the claim
   modules, in order
13 no Theorem in the claim modules
14 a reports output whose count of "Closed under the global context" is
   not the count of the claim modules' theorems
15 a checker output without "Modules were successfully checked"
16 a statement that the checker's output does not name as a checked
   constant
17 a context summary whose axioms, type-in-type constants, unsafe
   fixpoints, or assumed positivity are not <none>
18 a context summary that does not say that Set is predicative and that
   rewrite rules are not allowed
19 a name declared twice, in one module or in two: the name after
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

TAG_SOURCES = "BE_MODEL_MAPPING_SOURCES"
TAG_OUTPUTS = "BE_MODEL_MAPPING_OUTPUTS"
TAG_SELF_TEST = "BE_MODEL_MAPPING_CHECK_SELF_TEST"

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
REQUIRE = re.compile(r"Require Import((?: Mapping[A-Za-z0-9_]*)+)")
MODULE_FILE = re.compile(r"Mapping[A-Za-z0-9_]*\.v")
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


def rule_19(context):
    seen = {}
    for module in context["modules"]:
        for label in context["texts"][module].declared:
            if label in seen:
                yield (f"{label} is declared twice: in {seen[label]} and "
                       f"in {module}")
            seen.setdefault(label, module)


SET_RULES = {10: rule_10, 12: rule_12, 13: rule_13, 19: rule_19}


def rule_14(context):
    closed = sum(1 for line in context["reports_log"].splitlines()
                 if line.strip() == CLOSED)
    if closed != len(claim_theorems(context)):
        yield (f"{closed} of {len(claim_theorems(context))} assumption "
               "reports closed under the global context")


def rule_15(context):
    if CHECKED not in [line.strip() for line in
                       context["check_log"].splitlines()]:
        yield "rocq check did not say that the modules were checked"


def rule_16(context):
    checked = {line.strip() for line in context["check_log"].splitlines()}
    for module in context["modules"]:
        for _, label, _ in context["texts"][module].statements:
            if f"checking cst:{module}.{label}" not in checked:
                yield f"rocq check did not check {module}.{label}"


def rule_17(context):
    lines = [line.strip() for line in context["check_log"].splitlines()]
    for line in NONE_LINES:
        if line not in lines:
            yield f"the context summary lacks {line!r}"


def rule_18(context):
    lines = [line.strip() for line in context["check_log"].splitlines()]
    for line in THEORY_LINES:
        if line not in lines:
            yield f"the context summary lacks {line!r}"


OUTPUT_RULES = {14: rule_14, 15: rule_15, 16: rule_16, 17: rule_17,
                18: rule_18}


# ----------------------------------------------------------------- drive
def context_of(modules, claims, reports, texts, listing):
    return {"modules": modules, "claims": claims, "reports": reports,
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


def read_sources(proof, modules, claims, reports):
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
    return context_of(modules, claims, reports, texts, listing)


def arguments(argv):
    proof, modules, claims, reports = argv[:4]
    modules, claims = modules.split(), claims.split()
    if not modules or not set(claims) <= set(modules) or reports in modules:
        raise SystemExit("check-mapping.py: the claim modules must be among "
                         "the modules, and the reports module apart")
    return proof, modules, claims, reports


def report(found):
    for rule, message in found:
        print(f"check-mapping.py: FAIL rule {rule}: {message}")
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
          f"statements={statements} lemmas={statements - theorems} "
          f"theorems={theorems}")
    return 0


def outputs(argv):
    context = read_sources(*arguments(argv))
    found = source_findings(context)
    if found:
        return report(found)
    for key, path in (("reports_log", argv[4]), ("check_log", argv[5])):
        with open(path, encoding="utf-8", errors="replace") as log:
            context[key] = log.read()
    found = output_findings(context)
    if found:
        return report(found)
    statements = sum(len(context["texts"][module].statements)
                     for module in context["modules"])
    print(f"{TAG_OUTPUTS}: PASS assumptions_closed="
          f"{len(claim_theorems(context))} constants_checked={statements}")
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
Require Import MappingA.
Theorem claim_b : forall n, n + 0 = n.
Proof. { intros n. } { rewrite <- plus_n_O. reflexivity. } Qed.
Lemma helper_b : True.
Proof. exact I. Qed.
"""
GOOD_R = """\
(* the reports *)
Require Import MappingB.
Print Assumptions claim_b.
"""
GOOD_REPORTS_LOG = "Closed under the global context\n"
GOOD_CHECK_LOG = """\
  checking cst:MappingA.helper_a
  checking cst:MappingB.claim_b
  checking cst:MappingB.helper_b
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
LISTING = [("MappingA.v", True), ("MappingB.v", True), ("MappingR.v", True)]
TAIL = "\nLemma tail_a : True.\nProof. exact I. Qed.\n"

# (rule, module A's text, B's, the reports', the listing)
SOURCE_CASES = [
    (1, "(* x", None, None, None),
    (1, '"x.', None, None, None),
    (2, "Lemma a : True", None, None, None),
    (3, "Corollary a : True. Proof. exact I. Qed.", None, None, None),
    (3, "Local Lemma a : True. Proof. exact I. Qed.", None, None, None),
    (3, "#[local] Lemma a : True. Proof. exact I. Qed.", None, None, None),
    (3, "#[ local ] Lemma a : True. Proof. exact I. Qed.", None, None, None),
    (3, "Program Definition x : nat := 0.", None, None, None),
    (3, "Require Import Policy.", None, None, None),
    (3, "Declare ML Module \"x\".", None, None, None),
    (3, "Require Import MappingB.", None, None, None),
    (4, "Lemma a : True with b : True. Proof. exact I. Qed.", None, None,
     None),
    (4, "Lemma a : let x := 0 in x = 0. Proof. reflexivity. Qed.", None,
     None, None),
    (5, "Lemma a : True. Definition x := 0. Proof. exact I. Qed.", None,
     None, None),
    (6, "Lemma a : True. Proof. exact I. Defined.", None, None, None),
    (6, "Lemma a : True. Proof. exact I. Admitted.", None, None, None),
    (7, "Lemma a : True. Proof. Lemma b : True. exact I. Qed.", None, None,
     None),
    (7, "Lemma a : True. Proof. Axiom b : False. exact I. Qed.", None, None,
     None),
    (8, "Lemma a : True. Proof using. exact I. Qed.", None, None, None),
    (9, "Proof. exact I. Qed.", None, None, None),
    (9, "Lemma a : True. Proof. exact I.", None, None, None),
    (10, None, None, None, LISTING + [("MappingX.v", True)]),
    (10, None, None, None, LISTING[:2]),
    (10, None, None, None, LISTING[:2] + [("MappingR.v", False)]),
    (11, "Theorem a : True. Proof. exact I. Qed.", None, None, None),
    (12, None, None, "Require Import MappingB.", None),
    (12, None, None, GOOD_R + "Check claim_b.\n", None),
    (12, None, GOOD_B + "Theorem claim_c : True.\nProof. exact I. Qed.\n",
     "Require Import MappingB.\nPrint Assumptions claim_c.\n"
     "Print Assumptions claim_b.\n", None),
    (12, None, None, "Require Import MappingA MappingB.\n"
     "Print Assumptions claim_b.\n", None),
    (13, None, GOOD_B.replace("Theorem claim_b", "Lemma claim_b"),
     "Require Import MappingB.\n", None),
    (19, "Lemma helper_b : True. Proof. exact I. Qed.", None, None, None),
    (19, "Definition label_a := 1.", None, None, None),
    (19, "Inductive helper_b : Type := Hb.", None, None, None),
    (19, "Ltac finish := idtac.", None, None, None),
]

# (rule, the reports' compile output, the checker's output)
OUTPUT_CASES = [
    (14, "Axioms:\nfalse_case : False\n", None),
    (15, None, GOOD_CHECK_LOG.replace(CHECKED + "\n", "")),
    (16, None, GOOD_CHECK_LOG.replace("  checking cst:MappingB.helper_b\n",
                                      "")),
    (17, None, GOOD_CHECK_LOG.replace("* Axioms: <none>",
                                      "* Axioms:\n    MappingA.false_case")),
    (17, None, GOOD_CHECK_LOG.replace(
        "* Inductives whose positivity is assumed: <none>",
        "* Inductives whose positivity is assumed:\n    MappingA.colour")),
    (18, None, GOOD_CHECK_LOG.replace(
        "* Theory: Rewrite rules are not allowed", "")),
]


def fixture(text_a=None, text_b=None, text_r=None, listing=None):
    texts = {"MappingA": GOOD_A + TAIL if text_a is None else
             GOOD_A + text_a + "\n",
             "MappingB": GOOD_B if text_b is None else text_b,
             "MappingR": GOOD_R if text_r is None else text_r}
    return context_of(["MappingA", "MappingB"], ["MappingB"], "MappingR",
                      texts, LISTING if listing is None else listing)


def self_test():
    failures, cases = [], 0
    good = fixture()
    good["reports_log"], good["check_log"] = GOOD_REPORTS_LOG, GOOD_CHECK_LOG
    good["check_log"] += "  checking cst:MappingA.tail_a\n"
    for found in (source_findings(good), output_findings(good)):
        if found:
            failures.append(f"the good fixture: {found}")
    for rule, text_a, text_b, text_r, listing in SOURCE_CASES:
        cases += 1
        context = fixture(text_a, text_b, text_r, listing)
        rules = {found for found, _ in source_findings(context)}
        if rules != {rule}:
            failures.append(f"rule {rule}'s case found rules {sorted(rules)}"
                            f": {(text_a or text_b or text_r or '')[:50]!r}")
    for rule, reports_log, check_log in OUTPUT_CASES:
        cases += 1
        context = fixture()
        context["reports_log"] = GOOD_REPORTS_LOG if reports_log is None \
            else reports_log
        context["check_log"] = (GOOD_CHECK_LOG if check_log is None else
                                check_log) + "  checking cst:MappingA.tail_a\n"
        rules = {found for found, _ in output_findings(context)}
        if rules != {rule}:
            failures.append(f"rule {rule}'s output case found rules "
                            f"{sorted(rules)}")
    covered = {case[0] for case in SOURCE_CASES + OUTPUT_CASES}
    if covered != set(MODULE_RULES) | set(SET_RULES) | set(OUTPUT_RULES):
        failures.append("a rule without a case")
    for failure in failures:
        print(f"{TAG_SELF_TEST}: FAIL {failure}")
    if failures:
        return 1
    print(f"{TAG_SELF_TEST}: PASS cases={cases}")
    return 0


def main(argv):
    if argv == ["--self-test"]:
        return self_test()
    if len(argv) == 5 and argv[0] == "sources":
        return sources(argv[1:])
    if len(argv) == 7 and argv[0] == "outputs":
        return outputs(argv[1:])
    print(__doc__.split("\n\n")[1], file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
