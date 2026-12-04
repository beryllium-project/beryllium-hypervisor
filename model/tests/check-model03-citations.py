#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
"""
check-model03-citations.py [--root DIR]
check-model03-citations.py --self-test [--scratch DIR]

Purpose: the check of Architecture Model 0.3's citations (MVP M17;
planning/architecture-model-0.3.md, 4.3 and 4.9). Each definition of the
model that states a rule of the monitor's validator names what it was read
against, in comments of two forms, each a whole comment:

  (* reads: PATH:FUNCTION *)  a function of a source file of this
      repository, for a rule of the validator one of the accepted
      virt/be/manifest.c;
  (* port: mvp/tools/port.py:virt/be/manifest.c:RULE *)  a rule of the
      port tool's CORE_RULES for that file.

Inputs, under the root (default: this repository): model/proof/Model03*.v
and, when it exists, model/tests/Model03Oracle.v; the accepted
virt/be/manifest.c; and mvp/tools/port.py, imported unedited for its
CORE_RULES, which are applied to the accepted file in the port's own
order, as the port applies them, to find which functions each rule's
replaced text meets, over its whole span. A definition is the one at its
place in its module: two of one name are two definitions. Nothing is
written. Rules, each a finding:

  malformed      a comment that begins as a citation and is not one;
  unattached     a citation not followed, past comments and blanks, by a
                 Definition or a Fixpoint, to which it belongs;
  path           a path that is absolute, has a "." or ".." part, or lies
                 under build/, where outputs (the port's among them) live;
  file-absent    the cited file does not exist;
  symbol-absent  the file defines no function of that name (a C function
                 definition: its body opens with "{" alone on a line);
  port-helper    virt/be/manifest.c's function is one that only the port
                 defines: the check reads the accepted file, not the port;
  rule-absent    the port has no such rule for virt/be/manifest.c;
  rule-beside    the rule's replaced text lies in no function that the
                 same definition's reads of virt/be/manifest.c name;
  rule-uncited   a rule of the port for that file that no definition cites
                 and that this check does not list (LISTED, with reasons);
  listed-cited   a listed rule that a definition cites;
  listed-absent  a listed rule that the port does not have;
  port-apply     a rule that does not apply to the accepted file as the
                 port applies it (its pinned span or its count differs).

Output: one line for each finding, then BE_MODEL03_CITATIONS: FAIL
findings=N; or BE_MODEL03_CITATIONS: PASS reads=N port_rules=M, the counts
of the two kinds of citation. --self-test runs this check on a fixture of
its own, copied with the accepted file and the port tool into a scratch
directory that it owns (default build/model/model03/citations-self-test),
and seeds one wrong citation or input in each copy. Exit status: 0 PASS;
1 FAIL (a finding, or a failed self-test case); 2 usage, or an input that
cannot be read (a module, or a cited source file, that cannot be read or
is not UTF-8, among them).
"""

import argparse
import hashlib
import importlib.util
import pathlib
import re
import shutil
import subprocess
import sys

sys.dont_write_bytecode = True

REPO = pathlib.Path(__file__).resolve().parents[2]
TAG = "BE_MODEL03_CITATIONS"
MARKER = ".check-model03-citations-self-test"
PORT_TOOL = "mvp/tools/port.py"
PORTED = "virt/be/manifest.c"
MODULES = "model/proof"
ORACLE = "model/tests/Model03Oracle.v"

# Rules of the port for virt/be/manifest.c that no definition cites, each
# with its reason (planning/architecture-model-0.3.md, 4.3).
LISTED = {
    "note": "a sentence of the file's header comment; it changes no check",
    "profile-name": "be_profile_name's string; it changes no check",
    "find-channel": "adds find_channel, the helper that authority_result "
                    "calls",
    "root-hart": "of be_check_enforcement, whose properties are theorems of "
                 "the model's derivation",
    "root-console": "of be_check_enforcement, whose properties are theorems "
                    "of the model's derivation",
    "mappings": "of be_check_enforcement, whose properties are theorems of "
                "the model's derivation",
}

CITATION_START = re.compile(r"\(\*\s*(reads|port)\s*:")
READS = re.compile(r"\(\* reads: ([A-Za-z0-9_./-]+):([A-Za-z_][A-Za-z0-9_]*)"
                   r" \*\)")
PORT = re.compile(r"\(\* port: mvp/tools/port\.py:virt/be/manifest\.c:"
                  r"([a-z0-9-]+) \*\)")
DEFINITION = re.compile(r"(?:Definition|Fixpoint)\s+([A-Za-z_][A-Za-z0-9_']*)")
NAME = re.compile(r"([A-Za-z_][A-Za-z0-9_]*)\s*\(")


class Unreadable(Exception):
    """An input that cannot be read: exit status 2."""


def comments(text):
    """[(start, end)] of each outermost Rocq comment; comments nest, and a
    string literal is skipped inside a comment and outside one."""
    spans, depth, index, start = [], 0, 0, 0
    while index < len(text):
        if text.startswith('"', index):
            end = index + 1
            while True:
                end = text.find('"', end)
                if end < 0:
                    return spans
                if text.startswith('""', end):
                    end += 2
                    continue
                break
            index = end + 1
        elif text.startswith("(*", index):
            if depth == 0:
                start = index
            depth += 1
            index += 2
        elif depth and text.startswith("*)", index):
            depth -= 1
            index += 2
            if depth == 0:
                spans.append((start, index))
        else:
            index += 1
    return spans


def line_of(text, index):
    return text.count("\n", 0, index) + 1


def citations(path, text):
    """([(kind, value, definition, line, place)], [(finding, line,
    detail)]) of one module: kind is reads or port, value (PATH, FUNCTION)
    or RULE, place the definition's offset in the module."""
    found, problems = [], []
    spans = comments(text)
    for number, (start, end) in enumerate(spans):
        body = text[start:end]
        if not CITATION_START.match(body):
            continue
        line = line_of(text, start)
        reads, port = READS.fullmatch(body), PORT.fullmatch(body)
        if not (reads or port):
            problems.append(("malformed", line, body))
            continue
        after = end
        for next_start, next_end in spans[number + 1:]:
            if text[after:next_start].strip():
                break
            after = next_end
        while after < len(text) and text[after].isspace():
            after += 1
        head = DEFINITION.match(text, after)
        if not head:
            problems.append(("unattached", line, body))
            continue
        value = (reads.group(1), reads.group(2)) if reads else port.group(1)
        found.append(("reads" if reads else "port", value, head.group(1),
                      line, after))
    return found, problems


def c_functions(text):
    """[(name, start, end)] of each C function definition: a line "{" opens
    its body and the next line "}" closes it; its head is the lines above
    the "{" back to a blank line, a line that ends a comment, a "}", or a
    preprocessor line, and its name the head's first identifier before
    "("."""
    lines = text.splitlines(keepends=True)
    offsets, offset = [], 0
    for line in lines:
        offsets.append(offset)
        offset += len(line)
    functions = []
    for index, line in enumerate(lines):
        if line.rstrip("\r\n") != "{":
            continue
        first = index
        while first > 0:
            above = lines[first - 1].rstrip("\r\n")
            if (not above.strip() or above.rstrip().endswith("*/") or
                    above == "}" or above.startswith("#")):
                break
            first -= 1
        name = NAME.search("".join(lines[first:index]))
        last = index + 1
        while last < len(lines) and lines[last].rstrip("\r\n") != "}":
            last += 1
        if name and last < len(lines):
            functions.append((name.group(1), offsets[first],
                              offsets[last] + len(lines[last])))
    return functions


def sha256(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def port_rules(root):
    """The port's rules for virt/be/manifest.c, and its Span type."""
    path = root / PORT_TOOL
    spec = importlib.util.spec_from_file_location("model03_port_tool", path)
    if spec is None or spec.loader is None:
        raise Unreadable(f"{PORT_TOOL}: cannot be imported")
    module = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(module)
        return list(module.CORE_RULES[PORTED]), module.Span
    except (OSError, SyntaxError, AttributeError, KeyError) as why:
        raise Unreadable(f"{PORT_TOOL}: {why}") from why


def apply_rules(text, rules, span):
    """Apply the rules in order, as the port does. Return the ported text,
    {rule: names of the functions where its replaced text lies}, and the
    rules that do not apply."""
    where, failed = {}, []
    for name, old, new, count in rules:
        if isinstance(old, span):
            first, last, digest = old
            start = text.find(first)
            end = text.find(last, start) + len(last)
            old = text[start:end] if start >= 0 and end >= len(last) \
                else first
            if sha256(old) != digest:
                failed.append((name, "its span is not the pinned text"))
                continue
        if text.count(old) != count:
            failed.append((name, f"found {text.count(old)} times, expected "
                                 f"{count}"))
            continue
        functions, names, at = c_functions(text), set(), text.find(old)
        while at >= 0:
            names |= {n for n, start, end in functions
                      if start < at + len(old) and at < end}
            at = text.find(old, at + len(old))
        where[name] = names
        text = text.replace(old, new)
    return text, where, failed


def path_ok(root, path):
    parts = path.split("/")
    if parts[0] == "build" or any(p in ("", ".", "..") for p in parts):
        return False
    return (root / path).resolve().is_relative_to(root)


def module_paths(root):
    paths = sorted((root / MODULES).glob("Model03*.v"))
    if (root / ORACLE).is_file():
        paths.append(root / ORACLE)
    return paths


def check(root):
    """Return (findings, reads, ports): each finding (kind, where,
    detail)."""
    root = root.resolve()
    try:
        accepted = (root / PORTED).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as why:
        raise Unreadable(f"{PORTED}: {why}") from why
    rules, span = port_rules(root)
    ported, where, failed = apply_rules(accepted, rules, span)
    names = {name for name, _, _, _ in rules}
    accepted_functions = {n for n, _, _ in c_functions(accepted)}
    ported_functions = {n for n, _, _ in c_functions(ported)}
    findings = [("port-apply", PORTED, f"rule {name}: {why}")
                for name, why in failed]
    findings += [("listed-absent", PORT_TOOL, f"listed rule {name}")
                 for name in sorted(set(LISTED) - names)]
    reads_count = ports_count = 0
    cited, definitions = set(), {}
    for path in module_paths(root):
        label = str(path.relative_to(root))
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as why:
            raise Unreadable(f"{label}: {why}") from why
        found, problems = citations(path, text)
        findings += [(kind, f"{label}:{line}", detail)
                     for kind, line, detail in problems]
        for kind, value, definition, line, place in found:
            entry = definitions.setdefault((label, place, definition),
                                           {"reads": [], "port": []})
            entry[kind].append((value, line))
    sources = {}
    for (label, _, definition), entry in definitions.items():
        functions = set()
        for (path, symbol), line in entry["reads"]:
            reads_count += 1
            where_at = f"{label}:{line}"
            cited_as = f"{definition} reads {path}:{symbol}"
            if not path_ok(root, path):
                findings.append(("path", where_at, cited_as))
                continue
            if not (root / path).is_file():
                findings.append(("file-absent", where_at, cited_as))
                continue
            if path == PORTED:
                if symbol in accepted_functions:
                    functions.add(symbol)
                elif symbol in ported_functions:
                    findings.append(("port-helper", where_at, cited_as))
                else:
                    findings.append(("symbol-absent", where_at, cited_as))
                continue
            if path not in sources:
                try:
                    sources[path] = {n for n, _, _ in c_functions(
                        (root / path).read_text(encoding="utf-8"))}
                except (OSError, UnicodeDecodeError) as why:
                    raise Unreadable(f"{path}: {why}") from why
            if symbol not in sources[path]:
                findings.append(("symbol-absent", where_at, cited_as))
        for rule, line in entry["port"]:
            ports_count += 1
            cited.add(rule)
            where_at = f"{label}:{line}"
            cited_as = f"{definition} cites port rule {rule}"
            if rule not in names:
                findings.append(("rule-absent", where_at, cited_as))
            elif rule in where and not where[rule] & functions:
                rewrites = ", ".join(sorted(where[rule])) or "no function"
                findings.append(("rule-beside", where_at,
                                 f"{cited_as}, which rewrites {rewrites}"))
            if rule in LISTED:
                findings.append(("listed-cited", where_at, cited_as))
    for name, _, _, _ in rules:
        if name not in cited and name not in LISTED:
            findings.append(("rule-uncited", PORT_TOOL,
                             f"rule {name} of {PORTED}"))
    return findings, reads_count, ports_count


def run(root):
    try:
        findings, reads, ports = check(root)
    except Unreadable as why:
        print(f"{TAG}: FAIL {why}")
        return 2
    for kind, where, detail in findings:
        print(f"{TAG}: FAIL {kind} {where}: {detail}")
    if findings:
        print(f"{TAG}: FAIL findings={len(findings)}")
        return 1
    print(f"{TAG}: PASS reads={reads} port_rules={ports}")
    return 0


def reads(function):
    return f"(* reads: virt/be/manifest.c:{function} *)\n"


def port(rule):
    return f"(* port: mvp/tools/port.py:virt/be/manifest.c:{rule} *)\n"


# Each port rule for virt/be/manifest.c that is not listed, beside the
# accepted function whose text it replaces, as the page's tables have them
# (4.3); the check finds the functions itself, from the port.
FIXTURE_RULES = (
    ("be_check_inventory", ("profile", "inventory-harts", "monitor-extents",
                            "assignable")),
    ("be_canonicalize", ("counts", "canonical-harts")),
    ("canonicalize_domains", ("domain-binding", "request-console",
                              "domain-hart", "domain-console",
                              "domains-distinct")),
    ("canonicalize_channel", ("channels",)),
    ("canonicalize_authorities", ("authorities",)),
    ("rights_are_valid", ("rights",)),
    ("be_check_canonical", ("canonical-counts", "canonical-channels")),
    ("check_canonical_frames", ("assignable-frames",)),
    ("check_canonical_domains", ("canonical-binding", "canonical-console",
                                 "canonical-distinct")),
    ("check_canonical_channel", ("check-channels",)),
    ("check_canonical_authorities", ("check-authorities",)),
    ("be_configuration_identity", ("identity-harts", "identity-hart",
                                   "identity-console")),
    ("be_derive_enforcement", ("derive-hart", "derive-console")),
)
FIXTURE = "(* A fixture of the citations' self-test. *)\n\n" + "".join(
    reads(function) + "".join(port(rule) for rule in rules) +
    f"Definition reads_{function} := 0.\n\n"
    for function, rules in FIXTURE_RULES) + \
    "Lemma fixture_lemma : True.\nProof. exact I. Qed.\n"
FIXTURE_READS = len(FIXTURE_RULES)
FIXTURE_PORTS = sum(len(rules) for _, rules in FIXTURE_RULES)
INVENTORY = "Definition reads_be_check_inventory := 0.\n"
CANONICALIZE = reads("be_canonicalize") + port("counts")
RIGHTS = ("\tif ((rights & BE_RIGHT_WRITE) != 0U &&\n\t    (rights & "
          "BE_RIGHT_EXECUTE) != 0U)\n\t\treturn 0;\n")
# A line inside the text that the rule check-authorities pins by its SHA-256.
SPANNED = "\t\t\t\t++management_guest_code;\n"
NOTE_RULE = re.compile(r'\n        \("note", " \*          abstract roots.*?'
                       r'NOTE \+ " \*/\\n", 1\),', re.S)
# A rule, put first in the port tool's copy, whose replaced text begins
# on the blank line above be_check_inventory and runs into its head.
HEAD_SPAN = ('\n        ("head-span", "\\nenum be_check_result\\nbe_check_'
             'inventory(", "\\nenum be_check_result\\nbe_check_inventory(", '
             '1),')

# (name, the module's (old, new), the accepted file's, the port tool's,
# the one finding that the check must give).
CASES = (
    ("file-absent", (INVENTORY, reads("be_check_inventory").replace(
        "virt/be/manifest.c", "virt/be/no-such-file.c") + INVENTORY), None,
     None, "file-absent"),
    ("symbol-absent", (INVENTORY, reads("no_such_function") + INVENTORY),
     None, None, "symbol-absent"),
    ("port-helper", (INVENTORY, reads("channel_result") + INVENTORY), None,
     None, "port-helper"),
    ("rule-absent", (INVENTORY, port("no-such-rule") + INVENTORY), None,
     None, "rule-absent"),
    ("rule-beside", (INVENTORY, port("counts") + INVENTORY), None, None,
     "rule-beside"),
    ("rule-beside-after", ("Definition reads_be_check_canonical", port(
        "counts") + "Definition reads_be_check_canonical"), None, None,
     "rule-beside"),
    ("rule-uncited", (CANONICALIZE, reads("be_canonicalize")), None, None,
     "rule-uncited"),
    ("malformed-reads", (INVENTORY, "(* reads: virt/be/manifest.c *)\n" +
                         INVENTORY), None, None, "malformed"),
    ("malformed-port", (INVENTORY, port("counts").replace(
        "virt/be/manifest.c", "virt/be/state.c") + INVENTORY), None, None,
     "malformed"),
    ("unattached", ("Lemma fixture_lemma", reads("be_check_inventory") +
                    "Lemma fixture_lemma"), None, None, "unattached"),
    ("path-parent", (INVENTORY, reads("be_check_inventory").replace(
        "virt/be/", "virt/be/../be/") + INVENTORY), None, None, "path"),
    ("path-build", (INVENTORY, reads("channel_result").replace(
        "virt/be/", "build/model/model03/port/virt/be/") + INVENTORY), None,
     None, "path"),
    ("path-absolute", (INVENTORY, reads("be_check_inventory").replace(
        "virt/be/", "/virt/be/") + INVENTORY), None, None, "path"),
    ("listed-cited", (INVENTORY, reads("be_check_enforcement") +
                      port("mappings") + INVENTORY), None, None,
     "listed-cited"),
    ("listed-absent", None, None, (NOTE_RULE, ""), "listed-absent"),
    ("port-apply", None, (RIGHTS, RIGHTS.replace("return 0;", "return  0;")),
     None, "port-apply"),
    ("port-apply-span", None, (SPANNED, SPANNED.replace(
        "++management_guest_code", "management_guest_code++")), None,
     "port-apply"),
    ("definition-place", (INVENTORY, INVENTORY + reads("be_canonicalize") +
                          "Definition twice := 0.\n" + port("counts") +
                          "Definition twice := 1.\n"), None, None,
     "rule-beside"),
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
    accepted = (REPO / PORTED).read_text(encoding="utf-8")
    tool = (REPO / PORT_TOOL).read_text(encoding="utf-8")
    results = []

    def case(name, passed, detail=""):
        results.append(bool(passed))
        print(f"{'ok  ' if passed else 'FAIL'} {name}"
              f"{'' if passed else ': ' + str(detail).strip()[-600:]}")

    def tree(name, module=None, source=None, port_tool=None):
        root = scratch / name
        text = FIXTURE
        if module is not None:
            old, new = module
            if text.count(old) < 1:
                raise ValueError(f"{name}: {old!r} is not in the fixture")
            text = text.replace(old, new, 1)
        files = {f"{MODULES}/Model03Fixture.v": text, PORTED: accepted,
                 PORT_TOOL: tool}
        if source is not None:
            if accepted.count(source[0]) != 1:
                raise ValueError(f"{name}: {source[0]!r} is not in {PORTED} "
                              "once")
            files[PORTED] = accepted.replace(*source)
        if port_tool is not None:
            pattern, new = port_tool
            files[PORT_TOOL], replaced = pattern.subn(new, tool)
            if replaced != 1:
                raise ValueError(f"{name}: the port tool's rule is not there "
                              "once")
        for path, data in files.items():
            (root / path).parent.mkdir(parents=True, exist_ok=True)
            (root / path).write_text(data, encoding="utf-8")
        return root

    def command(root):
        done = subprocess.run([sys.executable, "-I", "-B", str(
            pathlib.Path(__file__).resolve()), "--root", str(root)],
            capture_output=True, text=True, check=False)
        return done.returncode, done.stdout + done.stderr

    try:
        good = tree("good")
        findings, reads_count, ports_count = check(good)
        case("baseline", not findings and reads_count == FIXTURE_READS and
             ports_count == FIXTURE_PORTS, findings)
        code, out = command(good)
        case("baseline-command", code == 0 and out == (
            f"{TAG}: PASS reads={FIXTURE_READS} "
            f"port_rules={FIXTURE_PORTS}\n"), out)
        for name, module, source, port_tool, expected in CASES:
            findings, _, _ = check(tree(name, module, source, port_tool))
            case(name, [kind for kind, _, _ in findings] == [expected],
                 findings)
        findings, _, _ = check(tree("rule-span", (INVENTORY, port(
            "head-span") + INVENTORY), None, (NOTE_RULE, lambda found:
                                               HEAD_SPAN + found.group(0))))
        case("rule-span", not findings, findings)
        code, out = command(scratch / "rule-uncited")
        case("finding-command", code == 1 and out.splitlines()[-1] ==
             f"{TAG}: FAIL findings=1", out)
        absent = scratch / "no-port-tool"
        (absent / MODULES).mkdir(parents=True)
        (absent / PORTED).parent.mkdir(parents=True)
        (absent / PORTED).write_text(accepted, encoding="utf-8")
        code, out = command(absent)
        case("unreadable-input", code == 2 and
             out.startswith(f"{TAG}: FAIL {PORT_TOOL}"), out)
        undecodable = tree("unreadable-module")
        bad = f"{MODULES}/Model03Undecodable.v"
        (undecodable / bad).write_bytes(b"(* not UTF-8: \xff *)\n")
        code, out = command(undecodable)
        case("unreadable-module", code == 2 and len(out.splitlines()) == 1
             and out.startswith(f"{TAG}: FAIL {bad}: "), out)
        cited = tree("unreadable-source", (INVENTORY, "(* reads: virt/be/"
                                           "state.c:be_runtime_copy_inventory"
                                           " *)\n" + INVENTORY))
        (cited / "virt/be/state.c").write_bytes(b"/* not UTF-8: \xff */\n")
        code, out = command(cited)
        case("unreadable-source", code == 2 and len(out.splitlines()) == 1
             and out.startswith(f"{TAG}: FAIL virt/be/state.c: "), out)
    except (Unreadable, ValueError) as why:
        case("fixture", False, why)
    bytecode = [str(p) for p in scratch.rglob("__pycache__")]
    case("no-bytecode", not bytecode, bytecode)
    passed = all(results)
    if passed:
        shutil.rmtree(scratch)
    print(f"{label}: {'PASS' if passed else 'FAIL'} cases={len(results)}")
    return 0 if passed else 1


def main(argv):
    parser = argparse.ArgumentParser(
        description="Check Architecture Model 0.3's citations.")
    parser.add_argument("--root", type=pathlib.Path)
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--scratch", type=pathlib.Path)
    args = parser.parse_args(argv[1:])
    if args.self_test:
        if args.root:
            parser.error("--self-test takes only --scratch")
        return self_test(args.scratch or
                         REPO / "build/model/model03/citations-self-test")
    if args.scratch:
        parser.error("--scratch goes with --self-test")
    return run(args.root or REPO)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
