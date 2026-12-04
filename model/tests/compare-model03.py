#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
"""
compare-model03.py --gcc FILE --clang FILE --model FILE [--out FILE]
compare-model03.py --self-test [--scratch DIR]

Purpose: the comparison of Architecture Model 0.3's differential check
(MVP M17; planning/architecture-model-0.3.md, 4.8). It reads the C side's
output under GCC and under Clang (model/tests/model03-harness.c: a line
CASE <index> <name> <phase> <code> <result> [<encoding>] for each case,
in order) and the model's (the output of model/tests/Model03Oracle.v: one
printed list of each case's index and encoding), and judges each case:

  agree          both refuse, and the C's code is the model's first
                 finding; or both accept, and the derived roots (each
                 root's binding and mappings), the sealed frames, VS
                 domains, authorities, and channels, and the identity are
                 equal;
  first-finding  both refuse, and the C's code is one of the model's
                 findings, not its first (4.3's second difference by
                 design): counted, and an agreement;
  channel-order  both accept, all equal but the channels and the identity,
                 the model's channels are the C's sorted by ID, and the
                 model's identity is not zero and not the C's (4.3's first
                 difference by design; the identity itself is not computed
                 here, since the encoding holds no sealed state's header):
                 counted, and an agreement;
  verdict        one side accepts and the other refuses;
  finding        both refuse, and the model lacks the C's code;
  mapping        both accept, and the derived roots differ;
  state          both accept with equal roots, and the sealed state or the
                 identity differs otherwise;
  compilers      the case's GCC and Clang lines differ.

The table (--out, default build/model/model03/differential.txt) has a
line for each case, its index, name, judgement, the C's phase and result,
and the model's verdict; then the counts of the C's results in the cases
that both refuse, the two differences' counts, and a last line, also
printed: BE_MODEL03_DIFFERENTIAL: PASS cases=N agree=N accepted=N
refused=N gcc_clang_equal=N, accepted and refused counting the cases that
both sides accept and refuse; or FAIL cases=N disagree=N and each kind's
count. Unreadable: a C output that holds no case; a C line not of the
harness's form, or out of order; GCC's and Clang's case names not the
same; a model output that is not one list of as many cases, indexed in
order, or whose list is empty; an encoding of another shape. --self-test
judges a fixture of four cases, then each copy of it with one seeded
defect, in memory, and runs this tool once on files in a scratch
directory that it owns, which must not hold the repository and, inside
it, must lie under build/ (default build/model/model03/compare-self-test).
Exit status: 0 PASS; 1 FAIL (a disagreement, or a failed self-test case);
2 usage, or an input that cannot be read.
"""

import argparse
import ast
import collections
import pathlib
import re
import shutil
import subprocess
import sys

sys.dont_write_bytecode = True

REPO = pathlib.Path(__file__).resolve().parents[2]
TAG = "BE_MODEL03_DIFFERENTIAL"
MARKER = ".compare-model03-self-test"
LINE = re.compile(r"CASE (\d+) (\S+) (copy-inventory|copy-proposal|"
                  r"validate|seal|derive|derived) (\d+) ([a-z-]+)((?: \d+)*)")
MODEL = re.compile(r"\s*=\s*(\[[\d\s;,()\[\]]*\])\s*:\s*list\s*"
                   r"\(\s*N\s*\*\s*list\s*N\s*\)\s*")
SHAPES = (("frames", 5), ("domains", 10), ("authorities", 4),
          ("channels", 6))
DISAGREE = ("verdict", "finding", "mapping", "state", "compilers")


class Unreadable(Exception):
    pass


def decode(numbers):
    """An accepted case's encoding, as the harness prints it."""
    position = 0

    def take(count):
        nonlocal position
        if count < 0 or position + count > len(numbers):
            raise Unreadable("an encoding shorter than its counts")
        position += count
        return tuple(numbers[position - count:position])
    state = {"identity": take(1)[0]}
    for key, width in SHAPES:
        state[key] = [take(width) for _ in range(take(1)[0])]
    state["roots"] = [(take(10), take(3 * take(1)[0]))
                      for _ in range(take(1)[0])]
    if position != len(numbers):
        raise Unreadable("an encoding longer than its counts")
    return state


def read_c(text):
    cases = []
    for index, line in enumerate(text.splitlines()):
        match = LINE.fullmatch(line)
        if not match or int(match[1]) != index:
            raise Unreadable(f"C line {index + 1} not of the form, or out "
                             f"of order")
        numbers = [int(word) for word in match[6].split()]
        derived = match[3] == "derived"
        if derived != (match[4] == "0") or derived != bool(numbers):
            raise Unreadable(f"C line {index + 1}: phase, code, encoding")
        cases.append((match[2], match[3], int(match[4]), match[5], line,
                      decode(numbers) if derived else None))
    if not cases:
        raise Unreadable("a C output holds no case")
    return cases


def read_model(text, count):
    match = MODEL.fullmatch(text)
    if not match:
        raise Unreadable("the model's output is not one printed list")
    try:
        cases = ast.literal_eval(match[1].replace(";", ","))
    except (ValueError, SyntaxError) as error:
        raise Unreadable(f"the model's output: {error}") from error
    if cases == []:
        raise Unreadable("the model's list holds no case")
    if (not isinstance(cases, list) or len(cases) != count or any(
            not isinstance(case, tuple) or len(case) != 2 or case[0] != index
            or not isinstance(case[1], list) or not case[1]
            or case[1][0] not in (0, 1)
            or not all(isinstance(n, int) for n in case[1])
            for index, case in enumerate(cases))):
        raise Unreadable("the model's cases not the C's, or not in order")
    return [case[1] for case in cases]


def judge(c_case, model):
    code, state = c_case[2], c_case[5]
    if state is not None and model[0] == 0:
        mine = decode(model[1:])
        if mine["roots"] != state["roots"]:
            return "mapping"
        if any(mine[key] != state[key]
               for key in ("frames", "domains", "authorities")):
            return "state"
        if mine["channels"] == state["channels"]:
            return "agree" if mine["identity"] == state["identity"] \
                else "state"
        return "channel-order" if mine["channels"] == sorted(
            state["channels"], key=lambda channel: channel[0]) and \
            mine["identity"] not in (0, state["identity"]) else "state"
    if state is None and model[0] == 1:
        if code not in model[1:]:
            return "finding"
        return "agree" if model[1] == code else "first-finding"
    return "verdict"


def compare(gcc_text, clang_text, model_text):
    gcc, clang = read_c(gcc_text), read_c(clang_text)
    if [case[0] for case in gcc] != [case[0] for case in clang]:
        raise Unreadable("GCC's and Clang's cases not the same")
    model = read_model(model_text, len(gcc))
    rows, kinds, results = [], collections.Counter(), collections.Counter()
    for index, (one, other, verdict) in enumerate(zip(gcc, clang, model)):
        kind = judge(one, verdict) if one[4] == other[4] else "compilers"
        kinds[kind] += 1
        if one[5] is None and kind in ("agree", "first-finding"):
            results[one[3]] += 1
        mine = "accepted" if verdict[0] == 0 else "refused:" + ",".join(
            str(code) for code in verdict[1:])
        rows.append(f"{index} {one[0]} {kind} {one[1]}:{one[3]} {mine}")
    agree = sum(kinds[kind] for kind in
                ("agree", "first-finding", "channel-order"))
    refused = sum(results.values())
    rows.append(f"{TAG}: refused " + " ".join(
        f"{name}={count}" for name, count in sorted(results.items())))
    rows.append(f"{TAG}: by-design channel_order={kinds['channel-order']} "
                f"first_finding={kinds['first-finding']}")
    if agree != len(gcc):
        rows.append(f"{TAG}: FAIL cases={len(gcc)} disagree="
                    f"{len(gcc) - agree} " + " ".join(
                        f"{kind}={kinds[kind]}" for kind in DISAGREE))
    else:
        rows.append(f"{TAG}: PASS cases={len(gcc)} agree={agree} "
                    f"accepted={agree - refused} refused={refused} "
                    f"gcc_clang_equal={len(gcc) - kinds['compilers']}")
    return agree == len(gcc), rows


def self_test(scratch):
    scratch = scratch.resolve()
    if REPO.is_relative_to(scratch) or (scratch.is_relative_to(REPO) and
                                        not scratch.is_relative_to(
                                            REPO / "build")):
        print(f"{TAG}_SELF_TEST: FAIL {scratch} would hold the source")
        return 1
    if scratch.is_dir() and any(scratch.iterdir()) and \
            not (scratch / MARKER).is_file():
        print(f"{TAG}_SELF_TEST: FAIL {scratch} is not this self-test's own")
        return 1

    def enc(identity, channels, rights=3, size=0x1000):
        # The identity; a frame; a VS domain; an authority; the channels;
        # a root, its binding and its one mapping.
        return ([identity, 1, 9, 0x1000, size, 6, 2,
                 1, 1, 1, 101, 3, 1, 4, 1, 5, 2, 0,
                 1, 1, 0x80000000, 9, 3, len(channels)]
                + [n for channel in channels for n in channel]
                + [1, 101, 3, 1, 1, 1, 4, 1, 5, 2, 0, 1, 0x80000000, 9,
                   rights])
    one, two = [1, 1, 2, 7, 3, 1], [2, 2, 1, 8, 3, 1]
    good_c = [("s", "derived", 0, "ok", enc(5, [one, two])),
              ("s/swap", "derived", 0, "ok", enc(6, [two, one])),
              ("s/refuse", "validate", 4, "unsupported", []),
              ("s/second", "validate", 8, "inventory-closure", [])]
    good_model = [[0] + enc(5, [one, two]), [0] + enc(7, [one, two]),
                  [1, 4, 15], [1, 6, 8]]

    def c_text(cases):
        return "".join(f"CASE {index} {name} {phase} {code} {result}"
                       + "".join(f" {n}" for n in numbers) + "\n"
                       for index, (name, phase, code, result, numbers)
                       in enumerate(cases))

    def model_text(cases):
        return "     = [" + ";\n ".join(
            f"({index}, [{'; '.join(str(n) for n in case)}])"
            for index, case in enumerate(cases)) + "]\n     : list (N * list N)\n"
    failed, ran = [], []

    def case(name, expect, gcc=None, clang=None, model=None):
        ran.append(name)
        texts = [c_text(good_c) if gcc is None else gcc,
                 c_text(good_c) if clang is None else clang,
                 model_text(good_model) if model is None else model]
        try:
            got = compare(*texts)[1][-1]
        except Unreadable as error:
            got = f"unreadable: {error}"
        if kind_line(expect) and got != kind_line(expect) or \
                not kind_line(expect) and not got.startswith(expect):
            failed.append(name)
            print(f"FAIL {name}: {got}")

    def kind_line(kind):
        return f"{TAG}: FAIL cases=4 disagree=1 " + " ".join(
            f"{one}={int(one == kind)}" for one in DISAGREE) \
            if kind in DISAGREE else None

    def edit(rows, index, value):
        return [value if position == index else row
                for position, row in enumerate(rows)]
    case("control", f"{TAG}: PASS cases=4 agree=4 accepted=2 refused=2 "
         "gcc_clang_equal=4")
    ran.append("named")
    try:
        rows = compare(c_text(good_c), c_text(good_c),
                       model_text(good_model))[1]
    except Unreadable as error:
        rows = [str(error)]
    if (f"{TAG}: by-design channel_order=1 first_finding=1" not in rows
            or f"{TAG}: refused inventory-closure=1 unsupported=1" not in rows
            or "1 s/swap channel-order derived:ok accepted" not in rows):
        failed.append("named")
        print("FAIL named:", rows)
    for name, index, value, kind in (
            ("verdict", 2, [0] + enc(5, [one, two]), "verdict"),
            ("finding", 2, [1, 5, 15], "finding"),
            ("mapping", 0, [0] + enc(5, [one, two], rights=1), "mapping"),
            ("state", 0, [0] + enc(5, [one, two], size=0x2000), "state"),
            ("state-identity", 0, [0] + enc(4, [one, two]), "state"),
            ("state-channels", 1, [0] + enc(7, [one, two[:5] + [3]]),
             "state"),
            ("order-identity-zero", 1, [0] + enc(0, [one, two]), "state"),
            ("order-identity-same", 1, [0] + enc(6, [one, two]), "state"),
            ("model-short", 0, [0] + enc(5, [one, two])[:-1],
             "unreadable: an encoding shorter"),
            ("model-long", 0, [0] + enc(5, [one, two]) + [1],
             "unreadable: an encoding longer")):
        case(name, kind, model=model_text(edit(good_model, index, value)))
    case("compilers", "compilers", clang=c_text(edit(
        good_c, 2, ("s/refuse", "validate", 5, "direct-authority", []))))
    case("names", "unreadable: GCC's and Clang's", clang=c_text(edit(
        good_c, 3, ("s/other", "validate", 8, "inventory-closure", []))))
    case("c-form", "unreadable: C line 3 not", gcc=c_text(edit(
        good_c, 2, ("s/refuse", "validated", 4, "unsupported", []))))
    case("c-order", "unreadable: C line 2 not",
         gcc=c_text(good_c).replace("CASE 1 ", "CASE 2 "))
    case("c-derived", "unreadable: C line 3: phase", gcc=c_text(edit(
        good_c, 2, ("s/refuse", "derived", 4, "unsupported", []))))
    case("model-count", "unreadable: the model's cases",
         model=model_text(good_model[:3]))
    case("model-index", "unreadable: the model's cases",
         model=model_text(good_model).replace("(3, ", "(4, "))
    case("model-elided", "unreadable: the model's output",
         model=model_text(good_model).replace("15]", "15; ...]"))
    case("no-case", "unreadable: a C output holds no case", gcc="",
         clang="", model="     = []\n     : list (N * list N)\n")
    case("no-case-model", "unreadable: the model's list holds no case",
         model="     = []\n     : list (N * list N)\n")
    ran.append("files")
    shutil.rmtree(scratch, ignore_errors=True)
    scratch.mkdir(parents=True, mode=0o700)
    (scratch / MARKER).touch(exist_ok=False)
    for name, text in (("gcc.txt", c_text(good_c)), ("clang.txt",
                       c_text(good_c)), ("model.txt", model_text(good_model))):
        (scratch / name).write_text(text, encoding="utf-8")
    run = subprocess.run(
        [sys.executable, "-I", "-B", str(pathlib.Path(__file__).resolve())]
        + [
            f"--{side}={scratch / f'{side}.txt'}"
            for side in ("gcc", "clang", "model")]
        + [f"--out={scratch / 'table.txt'}"],
        capture_output=True, text=True, check=False)
    table = (scratch / "table.txt").read_text(encoding="utf-8") \
        if (scratch / "table.txt").exists() else ""
    if run.returncode != 0 or not table.endswith(run.stdout) or \
            "0 s agree derived:ok accepted" not in table:
        failed.append("files")
        print("FAIL files:", run.returncode, run.stdout, run.stderr)
    shutil.rmtree(scratch)
    print(f"{TAG}_SELF_TEST: {'FAIL' if failed else 'PASS'} "
          f"cases={len(ran)}" + (f" failed={len(failed)}" if failed else ""))
    return 1 if failed else 0


def main(argv):
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    for side in ("gcc", "clang", "model", "out", "scratch"):
        parser.add_argument(f"--{side}", type=pathlib.Path)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args(argv[1:])
    if args.self_test:
        return self_test(args.scratch or
                         REPO / "build/model/model03/compare-self-test")
    if not (args.gcc and args.clang and args.model) or args.scratch:
        parser.error("--gcc, --clang, and --model are required")
    try:
        ok, rows = compare(*(path.read_text(encoding="utf-8") for path in
                             (args.gcc, args.clang, args.model)))
        (args.out or REPO / "build/model/model03/differential.txt"
         ).write_text("\n".join(rows) + "\n", encoding="utf-8")
    except (OSError, UnicodeError, Unreadable) as error:
        print(f"{TAG}: unreadable: {error}", file=sys.stderr)
        return 2
    print(rows[-1])
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
