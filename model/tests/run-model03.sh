#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
#
# Purpose: Architecture Model 0.3's gate (MVP M17;
# planning/architecture-model-0.3.md, 4.9), in the manner of
# tests/run-concrete.sh and after it. It reads the accepted scripts' outputs
# (build/model/proof/checked/, build/model/input-ring/, and
# build/model/concrete/) and writes only build/model/model03/, which it
# removes and makes again at its start, so that the accepted gates' outputs,
# counts, and evidence are as they were. It runs the self-tests of its six
# tools (the instances', the names', and the cases' generators, the citation
# check, the comparison, and the statements' check), each of which must pass
# and print its PASS line with one case at least, and then its steps:
#
#   1. its own copy of the MVP's port, made with the port's two scripts as
#      the MVP's build runs them (bringup/k3-b2/scripts/port.py, then
#      mvp/tools/port.py) and checked with the port tool's own --check;
#   2. the three generators: Model03Instances.v, Model03Names.v, and
#      Model03Cases.v with its C header;
#   3. the citation check, over model/proof/Model03*.v and
#      model/tests/Model03Oracle.v;
#   4. the search for an escape, with tests/run-proofs.sh's pattern read
#      from that script, in the three generated files and in
#      Model03Oracle.v (tests/run-proofs.sh searches every model/proof/*.v);
#   5. the modules compiled in the page's order, the generated instances
#      before Model03Facts and the generated names before Model03Policy,
#      then Model03Assumptions; and rocq check of them all, with every
#      dependency;
#   6. the statements' check, model/tests/check-model03-statements.py: in the
#      eleven proof modules (Model03List to Model03Claims), without comments
#      and strings, each proof a Theorem, Lemma, or Corollary that begins its
#      line, and in Model03Assumptions.v one report for each, in order, and
#      nothing else; then as many reports "Closed under the global context"
#      as it counts statements, and nothing else in their output;
#   7. the differential check: model/tests/model03-harness.c built with the
#      port's virt/be/manifest.c and virt/be/state.c by gcc and by clang,
#      and run; the model's side evaluated (Model03Cases, then
#      Model03Oracle); and the comparison, model/tests/compare-model03.py,
#      whose PASS line must count at least one case, each an agreement and
#      equal under gcc and clang, and as many cases as the cases' generator
#      wrote in step 2; then two checks of the oracle: rocq check -norec of
#      Model03Cases and Model03Oracle, whose dependencies step 5 checks, and
#      one closed assumption report for oracle_verdict, from a module of two
#      lines that it writes and compiles under build/model/model03/;
#   8. its PASS lines, the last three lines that it prints.
#
# Settings, as the accepted scripts and model/Makefile name them: ROCQ
# (default rocq); PYTHON (default python3), with -B for the port's scripts,
# as the MVP's build runs them, and isolated (-I -B) for the model's tools;
# node; and gcc and clang, with model/Makefile's CFLAGS, its -Iinclude
# replaced by the port's include directory and the cases' header's.
#
# tests/run-model03.sh --self-test, which the gate does not run, needs the
# outputs of a passing run of the gate. It copies them, with the inputs that
# the steps read, into build/model/model03/self-test/, which it removes and
# makes again, and there, in the copy and never in the tree, it seeds one
# defect for each rule of the script. For each, it runs the step that the
# rule is of, as the gate runs it, over the copy, the earlier steps' outputs
# being the passing run's, requires the step to fail by that rule's message,
# and puts the copy back. Controls run the steps unseeded, but for the
# model's evaluation and step 5's rocq check (a minute or more each; the
# passing run is their control); one runs the gate itself, its steps
# replaced by records of them, so that their order is checked too. It
# prints one line for each case, then BE_MODEL03_SELF_TEST: PASS cases=N, or
# FAIL cases=N failed=M. A passing self-test removes
# build/model/model03/self-test/; a failing one keeps it, and names it.
# Exit status: 0 PASS; 1 FAIL; 2 usage.
set -eu

tests=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
repository=$(CDPATH='' cd -- "$tests/../.." && pwd)
ROCQ=${ROCQ:-rocq}
PYTHON=${PYTHON:-python3}
tag=BE_MODEL03
closed_line='Closed under the global context'
# model/Makefile's CFLAGS, but for its -Iinclude.
cflags='-std=gnu11 -O2 -g3 -Wall -Wextra -Werror -Wconversion -Wformat=2
-Wmissing-prototypes -Wshadow -Wstrict-prototypes -Wundef'
# The eleven proof modules, in the page's order.
modules='Model03List Model03Repr Model03Validate Model03Sound Model03Derive
Model03Machine Model03Order Model03Facts Model03Stage1 Model03Policy
Model03Claims'
# Step 5's order: the generated instances before Model03Facts, and the
# generated names before Model03Policy.
compiled='Model03List Model03Repr Model03Validate Model03Sound Model03Derive
Model03Machine Model03Order Model03Instances Model03Facts Model03Stage1
Model03Names Model03Policy Model03Claims Model03Assumptions'

# Every path, from the repository that holds this script (or, in the
# self-test, from its copy).
paths()
{
	model=$repository/model
	proof=$model/proof
	checked=$repository/build/model/proof/checked
	input_ring=$repository/build/model/input-ring
	concrete=$repository/build/model/concrete
	build=$repository/build/model/model03
	objects=$build/proof
}

fail()
{
	label=$1
	shift
	printf '%s: FAIL %s: %s\n' "$tag" "$label" "$*"
	exit 1
}

# The accepted scripts' outputs that the modules are compiled against.
inputs()
{
	for module in Model Binding Policy Instances; do
		[ -f "$checked/$module.vo" ] || fail inputs \
			"$checked/$module.vo is missing: run tests/run-proofs.sh first"
	done
	[ -f "$input_ring/InputRing.vo" ] || fail inputs \
		"$input_ring/InputRing.vo is missing: run tests/run-input-ring.sh first"
	for module in ConcreteLayout Concrete ConcreteBridge; do
		[ -f "$concrete/$module.vo" ] || fail inputs \
			"$concrete/$module.vo is missing: run tests/run-concrete.sh first"
	done
}

# self_test_of NAME TAG LOG COMMAND...: a tool's self-test, which must pass
# and print its PASS line, TAG_SELF_TEST: PASS cases=N, with N at least 1.
self_test_of()
{
	name=$1
	pass="${2}_SELF_TEST: PASS cases=[1-9][0-9]*"
	log=$build/self-test-$3.log
	shift 3
	"$@" --self-test >"$log" 2>&1 ||
		fail self-tests "$name --self-test failed: see $log"
	grep -x -q -E "$pass" "$log" || fail self-tests \
		"$name --self-test printed no PASS line with a case: see $log"
}

# The six tools' self-tests, each in its own scratch directory under
# build/model/model03/.
tool_self_tests()
{
	self_test_of gen-model03-instances.py BE_MODEL03_INSTANCES instances \
		"$PYTHON" -I -B "$model/tools/gen-model03-instances.py"
	self_test_of gen-model03-names.mjs BE_MODEL03_NAMES names \
		node "$model/tools/gen-model03-names.mjs"
	self_test_of gen-model03-cases.py BE_MODEL03_CASES cases \
		"$PYTHON" -I -B "$model/tools/gen-model03-cases.py"
	self_test_of check-model03-citations.py BE_MODEL03_CITATIONS citations \
		"$PYTHON" -I -B "$model/tests/check-model03-citations.py"
	self_test_of compare-model03.py BE_MODEL03_DIFFERENTIAL compare \
		"$PYTHON" -I -B "$model/tests/compare-model03.py"
	self_test_of check-model03-statements.py BE_MODEL03_STATEMENTS statements \
		"$PYTHON" -I -B "$model/tests/check-model03-statements.py"
}

# Step 1: the port's two scripts, as the MVP's build runs them, into
# build/model/model03/b2-port/ and build/model/model03/port/.
make_port()
{
	rm -rf -- "$build/b2-port" "$build/port"
	"$PYTHON" -B "$repository/bringup/k3-b2/scripts/port.py" \
		"$repository" "$build/b2-port" >"$build/port.log" 2>&1 ||
		fail 'step 1' "B2's port.py did not derive its port: see $build/port.log"
	"$PYTHON" -B "$repository/mvp/tools/port.py" "$repository" \
		"$build/b2-port" "$build/port" >>"$build/port.log" 2>&1 ||
		fail 'step 1' "the MVP's port.py did not derive its port: see $build/port.log"
	"$PYTHON" -B "$repository/mvp/tools/port.py" --check "$repository" \
		"$build/b2-port" "$build/port" >>"$build/port.log" 2>&1 ||
		fail 'step 1' "the port tool's --check refuses the copy: see $build/port.log"
}

# Step 2: the three generators.
generate()
{
	"$PYTHON" -I -B "$model/tools/gen-model03-instances.py" \
		--root "$repository" --out "$build" >"$build/instances.log" 2>&1 ||
		fail 'step 2' "gen-model03-instances.py failed: see $build/instances.log"
	node "$model/tools/gen-model03-names.mjs" \
		--root "$repository" --out "$build" >"$build/names.log" 2>&1 ||
		fail 'step 2' "gen-model03-names.mjs failed: see $build/names.log"
	"$PYTHON" -I -B "$model/tools/gen-model03-cases.py" \
		--root "$repository" --out "$build" >"$build/cases.log" 2>&1 ||
		fail 'step 2' "gen-model03-cases.py failed: see $build/cases.log"
}

# Step 3: the citations.
check_citations()
{
	"$PYTHON" -I -B "$model/tests/check-model03-citations.py" \
		--root "$repository" >"$build/citations.log" 2>&1 ||
		fail 'step 3' "the citation check failed: see $build/citations.log"
	citations=$(sed -n \
		'/^BE_MODEL03_CITATIONS: PASS reads=[0-9][0-9]* port_rules=[0-9][0-9]*$/p' \
		"$build/citations.log" || true)
	[ -n "$citations" ] || fail 'step 3' \
		"the citation check printed no PASS line: see $build/citations.log"
}

# Step 4: tests/run-proofs.sh's escape-hatch pattern, read from it.
search_escape()
{
	pattern=$(sed -n "s/^escape_pattern='\(.*\)'$/\1/p" \
		"$model/tests/run-proofs.sh")
	[ -n "$pattern" ] ||
		fail 'step 4' 'tests/run-proofs.sh: escape_pattern not found'
	status=0
	grep -En "$pattern" "$build/Model03Instances.v" "$build/Model03Names.v" \
		"$build/Model03Cases.v" "$model/tests/Model03Oracle.v" \
		>"$build/escape.log" 2>&1 || status=$?
	case $status in
	1)
		;;
	0)
		fail 'step 4' "prohibited proof escape hatch found: see $build/escape.log"
		;;
	*)
		fail 'step 4' "the search for an escape could not read its files: see $build/escape.log"
		;;
	esac
}

# compile LABEL MODULE SOURCE: compile SOURCE into build/model/model03/proof/
# from build/model/model03/, where lia keeps its cache; its output is
# build/model/model03/MODULE.log.
compile()
{
	mkdir -p "$objects"
	(cd "$build" && "$ROCQ" compile -q -R "$checked" '' \
		-R "$input_ring" '' -R "$concrete" '' -R "$objects" '' \
		-o "$objects/$2.vo" "$3") >"$build/$2.log" 2>&1 ||
		fail "$1" "$2.v did not compile: see $build/$2.log"
}

# rocq_check LABEL LOG ARGUMENT...: rocq check, which must succeed.
rocq_check()
{
	label=$1
	log=$2
	shift 2
	"$ROCQ" check -R "$checked" '' -R "$input_ring" '' -R "$concrete" '' \
		-R "$objects" '' "$@" >"$log" 2>&1 ||
		fail "$label" "rocq check failed: see $log"
	grep -F 'Modules were successfully checked' "$log" >/dev/null ||
		fail "$label" "rocq check did not succeed: see $log"
}

# Step 5: the modules, compiled; then rocq check of them all.
compile_modules()
{
	for module in $compiled; do
		case $module in
		Model03Instances | Model03Names)
			compile 'step 5' "$module" "$build/$module.v"
			;;
		*)
			compile 'step 5' "$module" "$proof/$module.v"
			;;
		esac
	done
}

check_modules()
{
	# shellcheck disable=SC2086
	rocq_check 'step 5' "$build/rocq-check.log" $compiled
}

# Step 6: the statements' check; then each report closed.
check_reports()
{
	"$PYTHON" -I -B "$model/tests/check-model03-statements.py" \
		--root "$repository" --out "$build/statements.txt" \
		>"$build/statements.log" 2>&1 || {
		cat -- "$build/statements.log"
		fail 'step 6' "the statements' check failed: see $build/statements.log"
	}
	statements=$(sed -n \
		's/^BE_MODEL03_STATEMENTS: PASS statements=\([1-9][0-9]*\) modules=11$/\1/p' \
		"$build/statements.log")
	[ -n "$statements" ] || fail 'step 6' \
		"the statements' check printed no PASS line: see $build/statements.log"
	[ "$(grep -c '' "$build/statements.txt" 2>/dev/null)" = "$statements" ] ||
		fail 'step 6' "the statements' check wrote other than $statements names: see $build/statements.txt"
	closed=$(grep -c -x -F "$closed_line" \
		"$build/Model03Assumptions.log" || true)
	[ "$closed" -eq "$statements" ] || fail 'step 6' \
		"$closed of $statements assumption reports closed: see $build/Model03Assumptions.log"
	if grep -v -x -F "$closed_line" "$build/Model03Assumptions.log" \
		>/dev/null; then
		fail 'step 6' "an assumption report is not closed: see $build/Model03Assumptions.log"
	fi
}

# Step 7: the C side, the model's side, and the comparison.
build_harness()
{
	mkdir -p "$build/harness"
	for compiler in gcc clang; do
		# shellcheck disable=SC2086
		"$compiler" $cflags -I"$build/port/include" -I"$build" \
			-o "$build/harness/$compiler" "$model/tests/model03-harness.c" \
			"$build/port/virt/be/manifest.c" "$build/port/virt/be/state.c" \
			>"$build/harness/$compiler.log" 2>&1 || fail 'step 7' \
			"the harness did not build with $compiler: see $build/harness/$compiler.log"
		"$build/harness/$compiler" >"$build/harness/$compiler.txt" \
			2>>"$build/harness/$compiler.log" || fail 'step 7' \
			"the harness failed under $compiler: see $build/harness/$compiler.log"
	done
}

evaluate_oracle()
{
	mkdir -p "$objects"
	(cd "$build" && "$ROCQ" compile -q -R "$checked" '' \
		-R "$input_ring" '' -R "$concrete" '' -R "$objects" '' \
		-o "$objects/Model03Oracle.vo" "$model/tests/Model03Oracle.v") \
		>"$build/model03-oracle.txt" 2>"$build/Model03Oracle.log" ||
		fail 'step 7' "Model03Oracle.v did not compile: see $build/Model03Oracle.log"
}

evaluate_model()
{
	compile 'step 7' Model03Cases "$build/Model03Cases.v"
	evaluate_oracle
}

compare_sides()
{
	rm -f -- "$build/differential.txt"
	"$PYTHON" -I -B "$model/tests/compare-model03.py" \
		--gcc "$build/harness/gcc.txt" --clang "$build/harness/clang.txt" \
		--model "$build/model03-oracle.txt" --out "$build/differential.txt" \
		>"$build/compare.log" 2>&1 ||
		fail 'step 7' "the differential check failed: see $build/compare.log"
	differential=$(sed -n \
		'/^BE_MODEL03_DIFFERENTIAL: PASS cases=[0-9][0-9]* agree=[0-9][0-9]* accepted=[0-9][0-9]* refused=[0-9][0-9]* gcc_clang_equal=[0-9][0-9]*$/p' \
		"$build/differential.txt" 2>/dev/null || true)
	[ -n "$differential" ] || fail 'step 7' \
		"the differential check wrote no PASS line: see $build/compare.log"
	compared=${differential#*cases=}
	compared=${compared%% *}
	agreed=${differential#* agree=}
	agreed=${agreed%% *}
	equal=${differential##*gcc_clang_equal=}
	[ "$compared" -ge 1 ] || fail 'step 7' \
		"the differential check compared no case: see $build/differential.txt"
	if [ "$agreed" -ne "$compared" ] || [ "$equal" -ne "$compared" ]; then
		fail 'step 7' "the differential check's PASS line counts $agreed agreements and $equal cases equal under gcc and clang, of $compared: see $build/differential.txt"
	fi
	generated=$(sed -n \
		's/^BE_MODEL03_CASES: PASS cases=\([0-9][0-9]*\) .*$/\1/p' \
		"$build/cases.log" 2>/dev/null || true)
	[ -n "$generated" ] || fail 'step 7' \
		"the cases' generator printed no PASS line: see $build/cases.log"
	[ "$compared" -eq "$generated" ] || fail 'step 7' \
		"the differential check compared $compared cases, the cases' generator wrote $generated: see $build/cases.log"
}

# After step 7, the oracle's own checks.
check_oracle()
{
	rocq_check oracle "$build/rocq-check-oracle.log" \
		-norec Model03Cases -norec Model03Oracle
	printf '%s\n' 'Require Model03Oracle.' \
		'Print Assumptions Model03Oracle.oracle_verdict.' \
		>"$build/Model03OracleAssumptions.v"
	compile oracle Model03OracleAssumptions \
		"$build/Model03OracleAssumptions.v"
	[ "$(cat "$build/Model03OracleAssumptions.log")" = "$closed_line" ] ||
		fail oracle "oracle_verdict's assumption report is not closed: see $build/Model03OracleAssumptions.log"
}

# Step 8.
print_pass()
{
	printf '%s\n%s\n%s: PASS statements=%s assumptions_closed=%s\n' \
		"$citations" "$differential" "$tag" "$statements" "$closed"
}

gate()
{
	paths
	inputs
	rm -rf -- "$build"
	mkdir -p "$build"
	tool_self_tests
	make_port
	generate
	check_citations
	search_escape
	compile_modules
	check_modules
	check_reports
	build_harness
	evaluate_model
	compare_sides
	check_oracle
	print_pass >"$build/run-model03.out"
	cat "$build/run-model03.out"
}

# The self-test's seeds. seed_save saves a file or a directory of the copy,
# and of the copy alone, the first time that a case names it; restore puts
# each back after the case.
seed_save()
{
	case $1 in
	"$tree"/*)
		;;
	*)
		printf 'a seed outside the copy: %s\n' "$1"
		exit 3
		;;
	esac
	if cut -d ' ' -f 2- "$saved/list" | grep -F -x -q -- "$1"; then
		return 0
	fi
	number=$(($(grep -c . "$saved/list" || true) + 1))
	if [ -e "$1" ]; then
		cp -R -p -- "$1" "$saved/$number"
	fi
	printf '%s %s\n' "$number" "$1" >>"$saved/list"
}

restore()
{
	while read -r number path; do
		rm -rf -- "$path"
		if [ -e "$saved/$number" ]; then
			mv -- "$saved/$number" "$path"
		fi
	done <"$saved/list"
	: >"$saved/list"
}

# seed_file FILE: FILE, which must be a file of the copy, saved.
seed_file()
{
	if [ ! -f "$1" ]; then
		printf 'no file to seed: %s\n' "$1"
		exit 3
	fi
	seed_save "$1"
}

# seed_edit FILE SCRIPT: FILE through sed SCRIPT, which must change it.
seed_edit()
{
	seed_file "$1"
	sed -e "$2" "$1" >"$saved/edit" || {
		printf 'the seed could not edit %s\n' "$1"
		exit 3
	}
	if cmp -s "$1" "$saved/edit"; then
		printf 'the seed did not change %s\n' "$1"
		exit 3
	fi
	cat "$saved/edit" >"$1"
}

seed_append()
{
	seed_file "$1"
	printf '%s\n' "$2" >>"$1"
}

seed_drop()
{
	seed_file "$1"
	rm -f -- "$1"
}

seed_empty()
{
	seed_file "$1"
	: >"$1"
}

# seed_stub FILE STATUS [LINE]: the tool FILE made one that prints LINE, and
# writes it to the file that follows its --out if it is given one, exits
# with STATUS, and does nothing else.
seed_stub()
{
	seed_file "$1"
	case $1 in
	*.mjs)
		{
			[ -z "${3-}" ] || printf 'console.log("%s");\n' "$3"
			printf 'process.exit(%s);\n' "$2"
		} >"$1"
		;;
	*)
		{
			printf 'import sys\n'
			[ -z "${3-}" ] || printf 'line = "%s\\n"\nsys.stdout.write(line)\nif "--out" in sys.argv:\n    open(sys.argv[sys.argv.index("--out") + 1], "w").write(line)\n' "$3"
			printf 'sys.exit(%s)\n' "$2"
		} >"$1"
		;;
	esac
}

# Every output of the steps, saved before each case: each entry of
# build/model/model03/ in the copy but the modules' objects and the tools'
# own scratch directories, and the objects of the modules that a case
# compiles.
seed_outputs()
{
	for entry in "$build"/* "$build"/.[!.]*; do
		[ -e "$entry" ] || continue
		case ${entry##*/} in
		proof | *self-test)
			;;
		*)
			seed_save "$entry"
			;;
		esac
	done
	for module in Model03List Model03Claims Model03Assumptions Model03Cases \
		Model03Oracle Model03OracleAssumptions; do
		for file in "$module.vo" "$module.glob" ".$module.aux" \
			".coq-native/N$module.cmi" ".coq-native/N$module.cmx" \
			".coq-native/N$module.cmxs" ".coq-native/N$module.o"; do
			seed_save "$objects/$file"
		done
	done
}

# The cases. Each seeds the copy and runs one step, as the gate runs it; a
# case whose name begins with "control" seeds nothing that the step reads,
# and must pass.
control_inputs() { inputs; }
inputs_proofs() { seed_drop "$checked/Binding.vo"; inputs; }
inputs_ring() { seed_drop "$input_ring/InputRing.vo"; inputs; }
inputs_concrete() { seed_drop "$concrete/ConcreteBridge.vo"; inputs; }

# tool FILE TAG HOW: the tool FILE made one whose self-test passes (0),
# fails (1), passes without its PASS line (silent), or with no case (none);
# or left as it is (real).
tool()
{
	case $3 in
	real) ;;
	silent) seed_stub "$1" 0 ;;
	none) seed_stub "$1" 0 "${2}_SELF_TEST: PASS cases=0" ;;
	*) seed_stub "$1" "$3" "${2}_SELF_TEST: PASS cases=1" ;;
	esac
}
# tools INSTANCES NAMES CASES CITATIONS COMPARE STATEMENTS: each tool made as
# tool makes it, then the self-tests.
tools()
{
	tool "$model/tools/gen-model03-instances.py" BE_MODEL03_INSTANCES "$1"
	tool "$model/tools/gen-model03-names.mjs" BE_MODEL03_NAMES "$2"
	tool "$model/tools/gen-model03-cases.py" BE_MODEL03_CASES "$3"
	tool "$model/tests/check-model03-citations.py" BE_MODEL03_CITATIONS "$4"
	tool "$model/tests/compare-model03.py" BE_MODEL03_DIFFERENTIAL "$5"
	tool "$model/tests/check-model03-statements.py" BE_MODEL03_STATEMENTS "$6"
	tool_self_tests
}
control_tools() { tools 0 0 0 0 0 0; }
tools_instances() { tools 1 0 0 0 0 0; }
tools_names() { tools 0 1 0 0 0 0; }
tools_cases() { tools 0 0 1 0 0 0; }
tools_citations() { tools 0 0 0 1 0 0; }
tools_compare() { tools 0 0 0 0 1 0; }
tools_statements() { tools 0 0 0 0 0 1; }
# A self-test that passes without its PASS line, and one with no case.
tools_line() { tools 0 silent 0 0 0 0; }
tools_none() { tools 0 0 0 none 0 0; }
# The comparison's own self-test, the other tools made ones that pass.
control_tools_compare() { tools 0 0 0 0 real 0; }
# The comparison with one of its rules broken: a case that only one side
# accepts, judged an agreement.
tools_compare_rule()
{
	seed_edit "$model/tests/compare-model03.py" \
		's/^    return "verdict"$/    return "agree"/'
	tools 0 0 0 0 real 0
}

control_port() { make_port; }
# An input of B2's port, changed: B2's pinned digests refuse it.
port_b2() { seed_append "$repository/virt/be/state.c" '/* seeded */'; make_port; }
# The MVP's port tool, expecting another number of B2's files.
port_mvp()
{
	seed_edit "$repository/mvp/tools/port.py" \
		's/^B2_PORTED_FILES = \([0-9]*\)$/B2_PORTED_FILES = 1\1/'
	make_port
}
# The MVP's port tool, leaving a stray file in its port.
port_check()
{
	seed_edit "$repository/mvp/tools/port.py" \
		's|^        manifest_path.write_text(manifest_text)$|&; (out / "STRAY").write_text("stray")|'
	make_port
}

control_generate() { generate; }
generate_instances()
{
	seed_edit "$repository/mvp/scenarios/te-poc/scenario.json" \
		's/"be-mvp-scenario-v2"/"be-mvp-scenario-v9"/'
	generate
}
generate_names() { seed_stub "$model/tools/gen-model03-names.mjs" 1; generate; }
generate_cases() { seed_stub "$model/tools/gen-model03-cases.py" 1; generate; }

control_citations() { check_citations; }
# A wrong citation: a function that virt/be/manifest.c does not define.
citations_wrong()
{
	seed_edit "$proof/Model03Validate.v" \
		's/manifest\.c:be_check_inventory \*)/manifest.c:be_check_inventry *)/'
	check_citations
}
citations_line()
{
	seed_stub "$model/tests/check-model03-citations.py" 0
	check_citations
}

control_escape() { search_escape; }
escape_instances()
{
	seed_append "$build/Model03Instances.v" 'Axiom model03_seeded : False.'
	search_escape
}
escape_names()
{
	seed_append "$build/Model03Names.v" 'Axiom model03_seeded : False.'
	search_escape
}
escape_cases()
{
	seed_append "$build/Model03Cases.v" 'Axiom model03_seeded : False.'
	search_escape
}
escape_oracle()
{
	seed_append "$model/tests/Model03Oracle.v" 'Axiom model03_seeded : False.'
	search_escape
}
escape_pattern()
{
	seed_edit "$model/tests/run-proofs.sh" "s/^escape_pattern='/pattern='/"
	search_escape
}
escape_unread() { seed_drop "$build/Model03Names.v"; search_escape; }

# The modules compiled afresh, in step 5's order, into an empty directory.
control_compile()
{
	seed_save "$objects"
	rm -rf -- "$objects"
	compile_modules
}
compile_broken()
{
	seed_append "$proof/Model03List.v" 'Definition model03_broken := .'
	compile_modules
}
check_status() { ROCQ=$fake/rocq-exit-1; check_modules; }
check_line() { ROCQ=$fake/rocq-silent; check_modules; }
check_object() { seed_drop "$objects/Model03Order.vo"; check_modules; }

control_reports() { check_reports; }
control_names() { seed_drop "$build/statements.txt"; check_reports; }
# A statement without a report: the last report removed.
reports_missing() { seed_edit "$proof/Model03Assumptions.v" "\$d"; check_reports; }
# A report without a statement: a definition's.
reports_extra()
{
	seed_append "$proof/Model03Assumptions.v" \
		'Print Assumptions Model03Derive.access.'
	check_reports
}
# A statement that rests on an axiom, at the end of Model03Claims.v, with
# its report.
unproved()
{
	seed_append "$proof/Model03Claims.v" 'Axiom model03_unproved : False.'
	seed_append "$proof/Model03Claims.v" 'Lemma model03_seeded : False.'
	seed_append "$proof/Model03Claims.v" 'Proof. exact model03_unproved. Qed.'
	seed_append "$proof/Model03Assumptions.v" \
		'Print Assumptions Model03Claims.model03_seeded.'
	compile 'step 5' Model03Claims "$proof/Model03Claims.v"
}
reports_open()
{
	unproved
	compile 'step 5' Model03Assumptions "$proof/Model03Assumptions.v"
	check_reports
}
# A report in a comment, which reports nothing.
reports_comment()
{
	seed_edit "$proof/Model03Assumptions.v" "\$s/.*/(*\\
&\\
*)/"
	compile 'step 5' Model03Assumptions "$proof/Model03Assumptions.v"
	check_reports
}
# An open report beside another statement's, made twice (Print  Assumptions).
reports_hidden()
{
	unproved
	seed_append "$proof/Model03Assumptions.v" \
		'Print  Assumptions Model03Claims.architecture_model_0_3_claims.'
	compile 'step 5' Model03Assumptions "$proof/Model03Assumptions.v"
	check_reports
}
# One report's closed line with more after it, nothing compiled again: a
# closed line is the whole line.
reports_inexact()
{
	seed_edit "$build/Model03Assumptions.log" "\$s/\$/ (seeded)/"
	check_reports
}
reports_none()
{
	for module in $modules Model03Assumptions; do
		seed_empty "$proof/$module.v"
	done
	seed_empty "$build/Model03Assumptions.log"
	check_reports
}
# A closed line with more, beside an exact one more: only the second grep sees.
reports_more()
{
	seed_edit "$build/Model03Assumptions.log" "\$s/\$/ (seeded)/"
	seed_append "$build/Model03Assumptions.log" "$closed_line"
	check_reports
}
# The review's first path: the last report in a comment, the first doubled.
first_path()
{
	report=$(sed -n '/^Print Assumptions /{s//Print  Assumptions /p;q;}' \
		"$proof/Model03Assumptions.v")
	seed_edit "$proof/Model03Assumptions.v" "\$s/.*/(*\\
&\\
*)/"
	seed_append "$proof/Model03Assumptions.v" "$report"
	compile 'step 5' Model03Assumptions "$proof/Model03Assumptions.v"
	check_reports
}
reports_bypass() { first_path; }
# The same, the last report a statement's that a standard library axiom opens.
reports_classic()
{
	seed_append "$proof/Model03Claims.v" 'From Stdlib Require Import Classical.'
	seed_append "$proof/Model03Claims.v" \
		'Lemma model03_seeded : forall P : Prop, P \/ ~ P. Proof. exact classic. Qed.'
	seed_append "$proof/Model03Assumptions.v" \
		'Print Assumptions Model03Claims.model03_seeded.'
	compile 'step 5' Model03Claims "$proof/Model03Claims.v"
	first_path
}
# A proof stated as WORDS model03_seeded, closed by Qed., with no report.
unreported()
{
	seed_append "$proof/Model03Claims.v" "$1 model03_seeded : True. Proof. exact I. Qed."
	check_reports
}
reports_proposition() { unreported Proposition; }
reports_local() { unreported 'Local Lemma'; }
# The statements' check printing no PASS line, and writing it as its names.
stub_statements()
{
	seed_stub "$model/tests/check-model03-statements.py" 0 ${1+"$1"}
	check_reports
}
statements_line() { stub_statements; }
statements_names() { stub_statements "BE_MODEL03_STATEMENTS: PASS statements=$statements modules=11"; }

control_harness() { build_harness; }
harness_build()
{
	seed_edit "$model/tests/model03-harness.c" \
		's/^static struct be_runtime runtime;$/& static int model03_unused;/'
	build_harness
}
harness_run()
{
	seed_edit "$model/tests/model03-harness.c" \
		's/^\([[:space:]]*\)return 0;$/\1return 1;/'
	build_harness
}
# A clang that fails: each compiler builds the harness.
harness_clang() { PATH=$fake/clang:$PATH; build_harness; }
model_cases()
{
	seed_append "$build/Model03Cases.v" 'Definition model03_broken := .'
	evaluate_model
}
model_oracle()
{
	seed_edit "$model/tests/Model03Oracle.v" \
		's/^Import ListNotations\.$/& Definition model03_broken := ./'
	evaluate_model
}
control_compare() { compare_sides; }
# A disagreement: the C side's frames one byte longer.
compare_disagree()
{
	seed_edit "$model/tests/model03-harness.c" \
		's/put(f->size);/put(f->size + 1U);/'
	build_harness
	compare_sides
}
# Clang's output differing from GCC's in one case's result, nothing built
# again: the comparison reads each compiler's own output.
compare_compilers()
{
	seed_edit "$build/harness/clang.txt" \
		'1s/^\(CASE 0 [^ ]* derived 0 ok\) [0-9][0-9]* /\1 0 /'
	compare_sides
}
compare_line()
{
	seed_stub "$model/tests/compare-model03.py" 0
	compare_sides
}
# The comparison made one that writes a PASS line of its own: with no case;
# with a case that is not an agreement; with one that is not equal under
# gcc and clang.
seeded_result()
{
	seed_stub "$model/tests/compare-model03.py" 0 \
		"BE_MODEL03_DIFFERENTIAL: PASS cases=$1 agree=$2 accepted=0 refused=$2 gcc_clang_equal=$3"
	compare_sides
}
compare_none() { seeded_result 0 0 0; }
compare_agree() { seeded_result "$generated" $((generated - 1)) "$generated"; }
compare_equal() { seeded_result "$generated" "$generated" $((generated - 1)); }
# The cases' generator's output without its PASS line, and with another
# count in it.
compare_generated() { seed_empty "$build/cases.log"; compare_sides; }
compare_count()
{
	seed_edit "$build/cases.log" 's/^BE_MODEL03_CASES: PASS cases=/&1/'
	compare_sides
}

control_oracle() { check_oracle; }
oracle_object() { seed_drop "$objects/Model03Oracle.vo"; check_oracle; }
# A Model03Cases.vo that only its own check refuses (a dropped one is refused
# by the check of Model03Oracle too, which loads it).
oracle_cases() { ROCQ=$fake/rocq-cases; check_oracle; }
# An oracle without its theorem, and so without its evaluation.
oracle_missing()
{
	seed_edit "$model/tests/Model03Oracle.v" "/^Theorem oracle_verdict :/,\$d"
	evaluate_oracle
	check_oracle
}
# oracle_verdict proved from an axiom, in an oracle that evaluates nothing.
oracle_report()
{
	seed_edit "$model/tests/Model03Oracle.v" "/^Theorem oracle_verdict :/,\$d"
	seed_append "$model/tests/Model03Oracle.v" \
		'Axiom model03_unproved : forall b inv p, oracle b inv p = verdict b inv p.'
	seed_append "$model/tests/Model03Oracle.v" \
		'Theorem oracle_verdict : forall b inv p, oracle b inv p = verdict b inv p.'
	seed_append "$model/tests/Model03Oracle.v" \
		'Proof. exact model03_unproved. Qed.'
	evaluate_oracle
	check_oracle
}

# Step 8, as a control: the three lines, in the page's order and form.
control_pass()
{
	check_citations
	compare_sides
	check_reports
	print_pass >"$saved/pass"
	line1=$(sed -n 1p "$saved/pass")
	line2=$(sed -n 2p "$saved/pass")
	line3=$(sed -n 3p "$saved/pass")
	if [ "$(grep -c . "$saved/pass")" -ne 3 ] ||
		! printf '%s\n' "$line1" | grep -x -q -E \
			'BE_MODEL03_CITATIONS: PASS reads=[0-9]+ port_rules=[0-9]+' ||
		! printf '%s\n' "$line2" | grep -x -q -E \
			'BE_MODEL03_DIFFERENTIAL: PASS cases=[0-9]+ agree=[0-9]+ accepted=[0-9]+ refused=[0-9]+ gcc_clang_equal=[0-9]+' ||
		[ "$line3" != "$tag: PASS statements=$statements assumptions_closed=$statements" ]; then
		printf 'the PASS lines are not the page'"'"'s: %s | %s | %s\n' \
			"$line1" "$line2" "$line3"
		exit 1
	fi
}

# record STEP: a step replaced by a line in a list.
record() { printf '%s\n' "$1" >>"$saved/steps"; }

# The gate itself, with its steps replaced by records: it removes and makes
# its directory, runs the steps in the page's order (the tools' self-tests
# first, and the oracle's two checks after step 7), and prints the PASS
# lines last.
control_gate()
{
	paths() { :; }
	inputs() { record inputs; }
	tool_self_tests() { record tool_self_tests; }
	make_port() { record make_port; }
	generate() { record generate; }
	check_citations() { record check_citations; }
	search_escape() { record search_escape; }
	compile_modules() { record compile_modules; }
	check_modules() { record check_modules; }
	check_reports() { record check_reports; }
	build_harness() { record build_harness; }
	evaluate_model() { record evaluate_model; }
	compare_sides() { record compare_sides; }
	check_oracle() { record check_oracle; }
	print_pass()
	{
		record print_pass
		printf 'PASS 1\nPASS 2\nPASS 3\n'
	}
	build=$scratch/gate
	mkdir -p "$build"
	: >"$build/stale"
	: >"$saved/steps"
	gate >"$saved/gate"
	steps=$(tr '\n' ' ' <"$saved/steps")
	[ "$steps" = 'inputs tool_self_tests make_port generate check_citations search_escape compile_modules check_modules check_reports build_harness evaluate_model compare_sides check_oracle print_pass ' ] ||
		fail gate "the steps, out of order: $steps"
	if [ ! -d "$build" ] || [ -e "$build/stale" ]; then
		fail gate 'the gate did not remove and make its directory'
	fi
	if [ "$(cat "$saved/gate")" != "$(printf 'PASS 1\nPASS 2\nPASS 3')" ] ||
		! cmp -s "$saved/gate" "$build/run-model03.out"; then
		fail gate 'the PASS lines are not the last lines, or not kept'
	fi
}

# An argument that the script does not know. timeout ends a run that does
# not stop at once: a script that took --self-test --check for --self-test
# would run its self-test again, and that one again.
usage_unknown() { timeout 10 "$model/tests/run-model03.sh" --check; }
usage_extra() { timeout 10 "$model/tests/run-model03.sh" --self-test --check; }

self_test()
{
	paths
	inputs
	for output in "$build/run-model03.out" "$build/Model03Assumptions.log" \
		"$build/differential.txt" "$objects/Model03Oracle.vo"; do
		[ -f "$output" ] || fail self-test \
			"$output is missing: run tests/run-model03.sh first"
	done
	scratch=$build/self-test
	tree=$scratch/tree
	saved=$scratch/saved
	fake=$scratch/fake
	rm -rf -- "$scratch"
	mkdir -p "$saved" "$fake/clang" "$tree/mvp/tools" "$tree/mvp/scenarios" \
		"$tree/bringup/k3-b2/scripts" "$tree/build/model/proof" \
		"$tree/build/model/model03"
	: >"$saved/list"
	cp -R "$model" "$tree/model"
	cp "$repository/mvp/tools/port.py" "$repository/mvp/tools/policy-check.py" \
		"$tree/mvp/tools/"
	cp -R "$repository/mvp/src" "$tree/mvp/"
	for scenario in two-guests te-poc anchor io-service; do
		cp -R "$repository/mvp/scenarios/$scenario" "$tree/mvp/scenarios/"
	done
	cp "$repository/bringup/k3-b2/scripts/port.py" \
		"$tree/bringup/k3-b2/scripts/"
	for input in $("$PYTHON" -B "$repository/bringup/k3-b2/scripts/port.py" \
		--inputs); do
		mkdir -p "$tree/$(dirname -- "$input")"
		cp "$repository/$input" "$tree/$input"
	done
	cp -R "$checked" "$tree/build/model/proof/checked"
	cp -R "$input_ring" "$tree/build/model/input-ring"
	cp -R "$concrete" "$tree/build/model/concrete"
	for entry in "$build"/* "$build"/.[!.]*; do
		[ -e "$entry" ] || continue
		case ${entry##*/} in
		*self-test)
			;;
		*)
			cp -R "$entry" "$tree/build/model/model03/"
			;;
		esac
	done
	printf '#!/bin/sh\nprintf "Modules were successfully checked\\n"\nexit 1\n' \
		>"$fake/rocq-exit-1"
	printf '#!/bin/sh\nexit 0\n' >"$fake/rocq-silent"
	printf '#!/bin/sh\ncase " $* " in *" Model03Cases "*)\n\techo seeded; exit 1 ;;\nesac\nexec "%s" "$@"\n' \
		"$ROCQ" >"$fake/rocq-cases"
	printf '#!/bin/sh\nexit 1\n' >"$fake/clang/clang"
	chmod 755 "$fake/rocq-exit-1" "$fake/rocq-silent" "$fake/rocq-cases" \
		"$fake/clang/clang"
	statements=$(for module in $modules; do cat "$proof/$module.v"; done |
		grep -c -E '^(Theorem|Lemma|Corollary) ' || true)
	generated=$(sed -n 's/^BE_MODEL03_CASES: PASS cases=\([0-9]*\) .*$/\1/p' \
		"$build/cases.log")
	out=$tree/build/model/model03
	cases=0
	failed=0

	run_case control_inputs
	run_case inputs_proofs "$tag: FAIL inputs: $tree/build/model/proof/checked/Binding.vo is missing: run tests/run-proofs.sh first"
	run_case inputs_ring "$tag: FAIL inputs: $tree/build/model/input-ring/InputRing.vo is missing: run tests/run-input-ring.sh first"
	run_case inputs_concrete "$tag: FAIL inputs: $tree/build/model/concrete/ConcreteBridge.vo is missing: run tests/run-concrete.sh first"

	run_case control_tools
	run_case tools_instances "$tag: FAIL self-tests: gen-model03-instances.py --self-test failed: see $out/self-test-instances.log"
	run_case tools_names "$tag: FAIL self-tests: gen-model03-names.mjs --self-test failed: see $out/self-test-names.log"
	run_case tools_cases "$tag: FAIL self-tests: gen-model03-cases.py --self-test failed: see $out/self-test-cases.log"
	run_case tools_citations "$tag: FAIL self-tests: check-model03-citations.py --self-test failed: see $out/self-test-citations.log"
	run_case tools_compare "$tag: FAIL self-tests: compare-model03.py --self-test failed: see $out/self-test-compare.log"
	run_case tools_statements "$tag: FAIL self-tests: check-model03-statements.py --self-test failed: see $out/self-test-statements.log"
	run_case tools_line "$tag: FAIL self-tests: gen-model03-names.mjs --self-test printed no PASS line with a case: see $out/self-test-names.log"
	run_case tools_none "$tag: FAIL self-tests: check-model03-citations.py --self-test printed no PASS line with a case: see $out/self-test-citations.log"
	run_case control_tools_compare
	run_case tools_compare_rule "$tag: FAIL self-tests: compare-model03.py --self-test failed: see $out/self-test-compare.log"

	run_case control_port
	run_case port_b2 "$tag: FAIL step 1: B2's port.py did not derive its port: see $out/port.log"
	run_case port_mvp "$tag: FAIL step 1: the MVP's port.py did not derive its port: see $out/port.log"
	run_case port_check "$tag: FAIL step 1: the port tool's --check refuses the copy: see $out/port.log"

	run_case control_generate
	run_case generate_instances "$tag: FAIL step 2: gen-model03-instances.py failed: see $out/instances.log"
	run_case generate_names "$tag: FAIL step 2: gen-model03-names.mjs failed: see $out/names.log"
	run_case generate_cases "$tag: FAIL step 2: gen-model03-cases.py failed: see $out/cases.log"

	run_case control_citations
	run_case citations_wrong "$tag: FAIL step 3: the citation check failed: see $out/citations.log"
	run_case citations_line "$tag: FAIL step 3: the citation check printed no PASS line: see $out/citations.log"

	run_case control_escape
	for file in instances names cases oracle; do
		run_case "escape_$file" "$tag: FAIL step 4: prohibited proof escape hatch found: see $out/escape.log"
	done
	run_case escape_pattern "$tag: FAIL step 4: tests/run-proofs.sh: escape_pattern not found"
	run_case escape_unread "$tag: FAIL step 4: the search for an escape could not read its files: see $out/escape.log"

	run_case control_compile
	run_case compile_broken "$tag: FAIL step 5: Model03List.v did not compile: see $out/Model03List.log"
	run_case check_status "$tag: FAIL step 5: rocq check failed: see $out/rocq-check.log"
	run_case check_line "$tag: FAIL step 5: rocq check did not succeed: see $out/rocq-check.log"
	run_case check_object "$tag: FAIL step 5: rocq check failed: see $out/rocq-check.log"

	run_case control_reports
	run_case control_names
	tool6="$tag: FAIL step 6: the statements' check failed: see $out/statements.log"
	run_case reports_missing "$tool6" 1 'FAIL report-missing '
	run_case reports_extra "$tool6" 1 'FAIL report-unknown '
	run_case reports_open "$tag: FAIL step 6: $statements of $((statements + 1)) assumption reports closed: see $out/Model03Assumptions.log"
	run_case reports_comment "$tool6" 1 'FAIL report-missing '
	run_case reports_hidden "$tool6" 1 'FAIL report-twice '
	run_case reports_inexact "$tag: FAIL step 6: $((statements - 1)) of $statements assumption reports closed: see $out/Model03Assumptions.log"
	run_case reports_none "$tool6" 1 'FAIL statements-none '
	run_case reports_more "$tag: FAIL step 6: an assumption report is not closed: see $out/Model03Assumptions.log"
	run_case reports_bypass "$tool6" 1 'FAIL report-missing '
	run_case reports_classic "$tool6" 1 'Model03Claims.model03_seeded has no report'
	run_case reports_proposition "$tool6" 1 'a sentence begins with Proposition'
	run_case reports_local "$tool6" 1 'Local before Lemma'
	run_case statements_line "$tag: FAIL step 6: the statements' check printed no PASS line: see $out/statements.log"
	run_case statements_names "$tag: FAIL step 6: the statements' check wrote other than $statements names: see $out/statements.txt"

	run_case control_harness
	run_case harness_build "$tag: FAIL step 7: the harness did not build with gcc: see $out/harness/gcc.log"
	run_case harness_run "$tag: FAIL step 7: the harness failed under gcc: see $out/harness/gcc.log"
	run_case harness_clang "$tag: FAIL step 7: the harness did not build with clang: see $out/harness/clang.log"
	run_case model_cases "$tag: FAIL step 7: Model03Cases.v did not compile: see $out/Model03Cases.log"
	run_case model_oracle "$tag: FAIL step 7: Model03Oracle.v did not compile: see $out/Model03Oracle.log"
	run_case control_compare
	run_case compare_disagree "$tag: FAIL step 7: the differential check failed: see $out/compare.log"
	run_case compare_compilers "$tag: FAIL step 7: the differential check failed: see $out/compare.log"
	run_case compare_line "$tag: FAIL step 7: the differential check wrote no PASS line: see $out/compare.log"
	run_case compare_none "$tag: FAIL step 7: the differential check compared no case: see $out/differential.txt"
	run_case compare_agree "$tag: FAIL step 7: the differential check's PASS line counts $((generated - 1)) agreements and $generated cases equal under gcc and clang, of $generated: see $out/differential.txt"
	run_case compare_equal "$tag: FAIL step 7: the differential check's PASS line counts $generated agreements and $((generated - 1)) cases equal under gcc and clang, of $generated: see $out/differential.txt"
	run_case compare_generated "$tag: FAIL step 7: the cases' generator printed no PASS line: see $out/cases.log"
	run_case compare_count "$tag: FAIL step 7: the differential check compared $generated cases, the cases' generator wrote 1$generated: see $out/cases.log"

	run_case control_oracle
	run_case oracle_object "$tag: FAIL oracle: rocq check failed: see $out/rocq-check-oracle.log"
	run_case oracle_cases "$tag: FAIL oracle: rocq check failed: see $out/rocq-check-oracle.log"
	run_case oracle_missing "$tag: FAIL oracle: Model03OracleAssumptions.v did not compile: see $out/Model03OracleAssumptions.log"
	run_case oracle_report "$tag: FAIL oracle: oracle_verdict's assumption report is not closed: see $out/Model03OracleAssumptions.log"

	run_case control_pass
	run_case control_gate
	run_case usage_unknown "usage: $tree/model/tests/run-model03.sh [--self-test]" 2
	run_case usage_extra "usage: $tree/model/tests/run-model03.sh [--self-test]" 2

	if [ "$failed" -ne 0 ]; then
		printf 'the copy is kept: %s\n' "$scratch"
		printf '%s_SELF_TEST: FAIL cases=%s failed=%s\n' "$tag" "$cases" \
			"$failed"
		exit 1
	fi
	rm -rf -- "$scratch"
	printf '%s_SELF_TEST: PASS cases=%s\n' "$tag" "$cases"
}

# run_case NAME [LINE [STATUS [FINDING]]]: the case NAME, run over the copy
# in a subshell, with the steps' outputs saved first; then the copy put back.
# A control must pass; any other case must end with the line LINE and the
# exit status STATUS (1 if it is not given), its output holding FINDING.
run_case()
{
	set +e
	(
		set -e
		repository=$tree
		paths
		seed_outputs
		"$1"
	) >"$scratch/case.log" 2>&1
	status=$?
	set -e
	restore
	last=$(sed -n '$p' "$scratch/case.log")
	cases=$((cases + 1))
	case $1 in
	control*)
		if [ "$status" -eq 0 ]; then
			printf 'ok   %s\n' "$1"
			return 0
		fi
		;;
	*)
		if [ "$status" -eq "${3:-1}" ] && [ "$last" = "$2" ] &&
			grep -F -q -- "${4-}" "$scratch/case.log"; then
			printf 'ok   %s\n' "$1"
			return 0
		fi
		;;
	esac
	printf 'FAIL %s: exit %s, last line: %s\n' "$1" "$status" "$last"
	failed=$((failed + 1))
}

if [ "$#" -eq 0 ]; then
	gate
elif [ "$#" -eq 1 ] && [ "$1" = --self-test ]; then
	self_test
else
	printf 'usage: %s [--self-test]\n' "$0" >&2
	exit 2
fi
