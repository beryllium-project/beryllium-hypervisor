#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
#
# The model of MVP M16's mapping and invalidation protocol
# (planning/mvp-m16-design.md, 4.14, "The gate"): run the text checker's
# own cases (tests/check-mapping.py --self-test); check the modules' text
# before they are compiled (the files proof/Mapping*.v exactly this
# script's list; no statement kind but Theorem and Lemma, each opened by
# Proof and closed by Qed; nothing declared inside a proof; Theorem in the
# claim modules alone; the reports module's exact form); grep them with
# tests/run-proofs.sh's escape-hatch pattern; compile them in order
# against the standard library alone; check them with rocq check -o,
# which must name every statement among the constants that it checked
# and give a context summary with no axiom; and require one assumption
# report for each theorem of the claim modules, each closed under the
# global context. It reads nothing that another gate builds, and writes
# only build/model/mapping/.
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
build=$repository/build/model/mapping
ROCQ=${ROCQ:-rocq}
tag='Beryllium MVP mapping protocol model (M16)'
modules='MappingModel MappingFacts MappingLocal MappingProtocol MappingSimulation
	MappingProgress MappingClaims MappingRemap'
claims='MappingClaims MappingRemap'
reports='MappingAssumptions'

fail()
{
	printf '%s: FAIL %s\n' "$tag" "$*"
	exit 1
}

started=$(date +%s)

# This is the runner's own output directory; replace only it.
rm -rf -- "$build"
mkdir -p -- "$repository/build/model"
mkdir -m 700 -- "$build"

# The text checker's own cases: each of its rules refuses its case alone.
python3 -I -B "$tests/check-mapping.py" --self-test \
	>"$build/self-test.log" 2>&1 ||
	fail "tests/check-mapping.py --self-test failed: see $build/self-test.log"
cases=$(sed -n \
	's/^BE_MODEL_MAPPING_CHECK_SELF_TEST: PASS cases=\([0-9][0-9]*\)$/\1/p' \
	"$build/self-test.log")
[ -n "$cases" ] ||
	fail "tests/check-mapping.py --self-test printed no PASS line: see $build/self-test.log"

# The modules' text, before any is compiled.
python3 -I -B "$tests/check-mapping.py" sources "$proof" "$modules" \
	"$claims" "$reports" >"$build/sources.log" 2>&1 ||
	fail "the modules' text was refused: see $build/sources.log"
sources=$(sed -n 's/^BE_MODEL_MAPPING_SOURCES: PASS \(.*\)$/\1/p' \
	"$build/sources.log")
[ -n "$sources" ] ||
	fail "tests/check-mapping.py printed no PASS line: see $build/sources.log"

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
if grep -En "$escape_pattern" "$proof"/Mapping*.v; then
	fail 'prohibited proof escape hatch found'
fi

# Compiled in order from build/model/mapping/, where lia keeps its cache,
# with no load path but that directory's: the standard library alone, and
# the modules before each.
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
python3 -I -B "$tests/check-mapping.py" outputs "$proof" "$modules" \
	"$claims" "$reports" "$build/$reports.log" "$build/rocq-check.log" \
	>"$build/outputs.log" 2>&1 ||
	fail "the reports or the checker's output were refused: see $build/outputs.log"
outputs=$(sed -n 's/^BE_MODEL_MAPPING_OUTPUTS: PASS \(.*\)$/\1/p' \
	"$build/outputs.log")
[ -n "$outputs" ] ||
	fail "tests/check-mapping.py printed no PASS line: see $build/outputs.log"

printf '%s: PASS %s %s self_test=%s seconds=%s\n' "$tag" "$sources" \
	"$outputs" "$cases" "$(($(date +%s) - started))"
