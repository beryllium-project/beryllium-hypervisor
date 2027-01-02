#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2027 James Morris <jmorris@namei.org>
#
# Dry run of a slow console (BE_MVP_QEMU_CONSOLE_TICKS of tests/run-qemu.sh
# and tests/session-typist.py; tests/slow_console.py), with a stand-in
# QEMU that logs its arguments, one a line, and exits, so that no machine
# runs (each attempt then fails at the oracle's setup, as the dry run's
# other stand-ins do):
#   refusals     each value of BE_MVP_QEMU_CONSOLE_TICKS that is not a
#                whole positive number of one to nine digits without a
#                leading zero, and a valid one with the CHERI-aware
#                monitor: run-qemu.sh and the typist exit 2, and no
#                stand-in QEMU starts
#   unchanged    run-qemu.sh's gcc/k3-like and gcc/rva23 rows and the
#                typist's two-guests-shell session, with the variable
#                unset and set empty: the stand-in's arguments byte for
#                byte as before (their file names aside), attempts.tsv's
#                columns, and no launcher record
#   slow         the same with BE_MVP_QEMU_CONSOLE_TICKS=2083: the same
#                arguments but for the serial port, QEMU's first one the
#                launcher's socket (-chardev socket,id=be-console,fd=M
#                -serial chardev:be-console, last) in place of the capture
#                file or the stdio chardev, through the launcher; each
#                attempt's launcher record; the summary's first line, the
#                attempt's BE_MVP_QEMU_CONSOLE line, the last line's
#                console_ticks=2083, and attempts.tsv's last column (the
#                typist's tables and last lines likewise); the limits
#                raised by 219 s
#   evidence     tools/evidence.py's qemu_attempts() and session_attempts()
#                refuse the slow suite's summary and table, each gate alone
#   launcher     tests/slow_console.py --self-test --quick: its refusals,
#                every byte of a stream in order, the status and the
#                signal passed on, the relay both ways, QEMU's death with
#                it, and its record's verdicts (no timing: its full
#                self-test adds the rate over three seconds)
#
#   slow-console-dry-run.sh BUILD_DIR OUT
#
# with FIRMWARE_BIN, the pinned firmware base (its ELF beside it), in the
# environment, and PYTHON (default python3). Its last line is
# BE_MVP_SLOW_CONSOLE_DRY_RUN: PASS, or FAIL and the first failure.
set -euo pipefail

if [ "$#" -ne 2 ]; then
	printf 'usage: %s BUILD_DIR OUT\n' "$0" >&2
	exit 2
fi
build=$(cd -- "$1" && pwd)
here=$(cd -- "$(dirname -- "$0")" && pwd)
mvp_dir=$(dirname -- "$here")
python=${PYTHON:-python3}
rm -rf -- "$2"
mkdir -p -- "$2"
out=$(cd -- "$2" && pwd)

fail() {
	printf 'BE_MVP_SLOW_CONSOLE_DRY_RUN: FAIL %s\n' "$*"
	exit 1
}

[ -f "${FIRMWARE_BIN:-}" ] && [ -f "${FIRMWARE_BIN%.bin}.elf" ] ||
	fail "FIRMWARE_BIN, the pinned firmware base with its ELF beside it, is not readable"
fw=$out/firmware
mkdir -p -- "$fw"
cp -- "$FIRMWARE_BIN" "$fw/base.bin"
cp -- "${FIRMWARE_BIN%.bin}.elf" "$fw/base.elf"
cat >"$out/qemu" <<'EOF'
#!/usr/bin/env bash
{ printf '%s\n' "$@"; printf '%s\n' '=='; } >>"$FAKE_QEMU_LOG"
# As QEMU, the stdio chardev's log file.
for argument in "$@"; do
	case $argument in
	stdio,*logfile=*)
		log=${argument#*logfile=}
		: >"${log%%,*}"
		;;
	esac
done
EOF
chmod +x -- "$out/qemu"

# run-qemu.sh into OUT/NAME with SETTING (unset, empty, or a value) of the
# variable, the stand-in, and extra's settings; its output OUT/NAME.txt;
# echoes its status.
extra=()
suite() {
	local name=$1 setting=$2 status=0
	local settings=(QEMU="$out/qemu" FAKE_QEMU_LOG="$out/$name.argv"
		PYTHON="$python" "${extra[@]}")
	shift 2
	case $setting in
	unset) ;;
	empty) settings+=(BE_MVP_QEMU_CONSOLE_TICKS=) ;;
	*) settings+=("BE_MVP_QEMU_CONSOLE_TICKS=$setting") ;;
	esac
	env -u BE_MVP_QEMU_CONSOLE_TICKS "${settings[@]}" "$here/run-qemu.sh" \
		"$build" "$fw/base.bin" "$out/$name" "$@" >"$out/$name.txt" 2>&1 ||
		status=$?
	echo "$status"
}

# The typist's two-guests-shell session into OUT/NAME likewise.
shell_image=two-guests-shell
shell_expect=$build/gen/expect/$shell_image.json
shell_session=$("$python" -I -B -c 'import json, sys
expect = json.load(open(sys.argv[1]))
print(sys.argv[2] + "/" + expect["scenario"] + "/" +
      expect["console_input"]["session"]["file"])' "$shell_expect" \
	"$mvp_dir/scenarios")
typist() {
	local name=$1 setting=$2 status=0
	local settings=(FAKE_QEMU_LOG="$out/$name.argv" "${extra[@]}")
	case $setting in
	unset) ;;
	empty) settings+=(BE_MVP_QEMU_CONSOLE_TICKS=) ;;
	*) settings+=("BE_MVP_QEMU_CONSOLE_TICKS=$setting") ;;
	esac
	env -u BE_MVP_QEMU_CONSOLE_TICKS "${settings[@]}" "$python" -B \
		"$here/session-typist.py" run --qemu "$out/qemu" \
		--firmware "$fw/base.bin" \
		--elf "$build/variants/gcc/$shell_image/be-mvp-boot.elf" \
		--expect "$shell_expect" --session "$shell_session" \
		--output "$out/$name" --toolchain gcc --build "$build" \
		--attempts 1 >"$out/$name.txt" 2>&1 || status=$?
	echo "$status"
}

# ----------------------------------------------------------- refusals
count=0
for bad in 0 01 -1 2.5 2083x ' 2083' 1234567890 x; do
	count=$((count + 1))
	[ "$(suite "refused-$count" "$bad" gcc/k3-like)" = 2 ] ||
		fail "run-qemu.sh did not refuse BE_MVP_QEMU_CONSOLE_TICKS='$bad' (exit 2)"
	grep -qF "BE_MVP_QEMU_CONSOLE_TICKS=$bad is not a whole positive number of ticks" \
		"$out/refused-$count.txt" ||
		fail "run-qemu.sh did not name BE_MVP_QEMU_CONSOLE_TICKS='$bad'"
	[ "$(typist "typist-refused-$count" "$bad")" = 2 ] ||
		fail "the typist did not refuse BE_MVP_QEMU_CONSOLE_TICKS='$bad' (exit 2)"
	grep -qF "BE_MVP_QEMU_CONSOLE_TICKS=$bad is not a whole positive number of ticks" \
		"$out/typist-refused-$count.txt" ||
		fail "the typist did not name BE_MVP_QEMU_CONSOLE_TICKS='$bad'"
done
extra=(BE_MVP_MONITOR=cheri)
if [ "$(suite refused-cheri 2083 gcc/k3-like)" != 2 ] ||
	! grep -qF 'BE_MVP_QEMU_CONSOLE_TICKS is for the RISC-V monitor alone' \
		"$out/refused-cheri.txt"; then
	fail "run-qemu.sh did not refuse a slow console for the CHERI-aware monitor"
fi
if [ "$(typist typist-refused-cheri 2083)" != 2 ] ||
	! grep -qF 'BE_MVP_QEMU_CONSOLE_TICKS is for the RISC-V monitor alone' \
		"$out/typist-refused-cheri.txt"; then
	fail "the typist did not refuse a slow console for the CHERI-aware monitor"
fi
extra=()
for log in "$out"/refused-*.argv "$out"/typist-refused-*.argv; do
	[ ! -e "$log" ] || fail "a refused value started the stand-in QEMU ($log)"
done

# ----------------------------------------------- unchanged, and slow
# The arguments as before: each stand-in start's, one a line, the
# oracle's descriptor as fd=N.
masked() {
	sed 's/\(socket,id=be-[a-z]*,fd=\)[0-9]*$/\1N/' -- "$1"
}
k3_row="-machine
virt,aia=aplic-imsic,aia-guests=7
-cpu
rv64,h=true,sstc=true,svadu=false,svade=true,sv48=off,sv57=off,smstateen=true
-smp
8
-m
8G
-bios
$fw/base.bin
-kernel
$build/gcc/be-mvp-boot.elf
-dtb
$build/partition/two-guests/two-guests/plain/two-guests.dtb
-display
none"
rva23_row="-machine
virt,aia=aplic-imsic
-cpu
rva23s64
-smp
8
-m
8G
-bios
$fw/base.bin
-kernel
$build/variants/gcc/two-guests-off/be-mvp-boot.elf
-display
none"
oracle_tail="-no-shutdown
-chardev
socket,id=be-oracle,fd=N
-mon
chardev=be-oracle,mode=control"
serial_tail="-chardev
socket,id=be-console,fd=N
-serial
chardev:be-console"
columns='toolchain	run	attempt	boot_hart	qemu_exit	verdict	capture_sha256	elf	elf_sha256	boundary	pmp_mode	dtb_sha256	control_hart'
for setting in unset empty; do
	[ "$(suite "$setting" "$setting" gcc/k3-like gcc/rva23)" = 1 ] ||
		fail "run-qemu.sh with the variable $setting: not the stand-in's failed runs"
	[ "$(masked "$out/$setting.argv")" = "$k3_row
-serial
file:$out/$setting/gcc-k3-like.1.console.log
-no-reboot
$oracle_tail
==
$rva23_row
-serial
file:$out/$setting/gcc-rva23.1.console.log
-no-reboot
$oracle_tail
==" ] || fail "run-qemu.sh with the variable $setting: QEMU's arguments changed"
	[ "$(head -n 1 -- "$out/$setting/attempts.tsv")" = "$columns" ] ||
		fail "run-qemu.sh with the variable $setting: attempts.tsv's columns changed"
	! grep -q 'console' -- "$out/$setting/summary.txt" ||
		fail "run-qemu.sh with the variable $setting: the summary names a console"
	[ -z "$(find "$out/$setting" -name '*.console.json')" ] ||
		fail "run-qemu.sh with the variable $setting: a launcher record"
done
[ "$(suite slow 2083 gcc/k3-like gcc/rva23)" = 1 ] ||
	fail "run-qemu.sh with a slow console: not the stand-in's failed runs"
[ "$(masked "$out/slow.argv")" = "$k3_row
-no-reboot
$oracle_tail
$serial_tail
==
$rva23_row
-no-reboot
$oracle_tail
$serial_tail
==" ] || fail "run-qemu.sh with a slow console: QEMU's arguments are not the same but for the serial port"
[ "$(head -n 1 -- "$out/slow/summary.txt")" = 'BE_MVP_QEMU_CONSOLE: ticks_per_byte=2083 timebase_hz=10000000 timeout=519 (a slow console: no run of record)' ] ||
	fail "run-qemu.sh with a slow console: the summary's first line"
for run in k3-like rva23; do
	"$python" -I -B "$here/slow_console.py" result \
		"$out/slow/gcc-$run.1.console.json" >"$out/slow-$run.result" ||
		fail "the launcher's record of gcc/$run does not pass"
	grep -q "^BE_MVP_QEMU_CONSOLE\[gcc/$run\]: attempt=1 PASS ticks=2083 rate=4800.8 bytes=0 " \
		-- "$out/slow/summary.txt" ||
		fail "run-qemu.sh with a slow console: gcc/$run's BE_MVP_QEMU_CONSOLE line"
done
[ "$(head -n 1 -- "$out/slow/attempts.tsv")" = "$columns	console_ticks" ] &&
	[ "$(awk -F '\t' 'NR > 1 { print $14 }' "$out/slow/attempts.tsv" | sort -u)" = 2083 ] ||
	fail "run-qemu.sh with a slow console: attempts.tsv's last column"
grep -q '^BE_MVP_QEMU: FAIL runs=2 attempts=2 refused=0 failed=2 console_ticks=2083$' \
	-- "$out/slow/summary.txt" ||
	fail "run-qemu.sh with a slow console: the last line's field"

# The typist: its stand-in's arguments and its argv line as before, or
# the launcher's.
typist_row="-machine
virt,aia=aplic-imsic,aia-guests=7
-cpu
rv64,h=true,sstc=true,svadu=false,svade=true,sv48=off,sv57=off,smstateen=true
-smp
8
-m
8G
-bios
$fw/base.bin
-kernel
$build/variants/gcc/$shell_image/be-mvp-boot.elf
-display
none
-no-reboot"
typist_dtb="-dtb
$build/partition/two-guests/$shell_image/plain/$shell_image.dtb"
[ -f "$build/partition/two-guests/$shell_image/plain/$shell_image.dtb" ] ||
	fail "no tree for $shell_image's session (the dry run needs the boundary-on build)"
typed_columns='toolchain	run	attempt	boot_hart	qemu_exit	verdict	capture_sha256	elf	elf_sha256	keys	steps	seconds	boundary	pmp_mode	dtb_sha256	control_hart'
for setting in unset empty; do
	[ "$(typist "typist-$setting" "$setting")" = 1 ] ||
		fail "the typist with the variable $setting: not the stand-in's failed session"
	[ "$(masked "$out/typist-$setting.argv")" = "$typist_row
-chardev
stdio,id=uart0,signal=off,logfile=$out/typist-$setting/attempt-1/console.log,logappend=off
-serial
chardev:uart0
$typist_dtb
$oracle_tail
==" ] || fail "the typist with the variable $setting: QEMU's arguments changed"
	head -n 1 -- "$out/typist-$setting/attempt-1/qemu.txt" |
		grep -q "^argv: $out/qemu -machine " ||
		fail "the typist with the variable $setting: its argv line is not QEMU's"
	[ "$(head -n 1 -- "$out/typist-$setting/attempts.tsv")" = "$typed_columns" ] ||
		fail "the typist with the variable $setting: attempts.tsv's columns changed"
	! grep -q console_ticks -- "$out/typist-$setting/result.txt" ||
		fail "the typist with the variable $setting: its line names a console"
done
[ "$(typist typist-slow 2083)" = 1 ] ||
	fail "the typist with a slow console: not the stand-in's failed session"
[ "$(masked "$out/typist-slow.argv")" = "$typist_row
$typist_dtb
$oracle_tail
$serial_tail
==" ] || fail "the typist with a slow console: QEMU's arguments are not the same but for the serial port"
line=$(head -n 1 -- "$out/typist-slow/attempt-1/qemu.txt")
case $line in
"argv: "*" -I -B $here/slow_console.py run --ticks 2083 --capture $out/typist-slow/attempt-1/console.log --record $out/typist-slow/attempt-1/console.json --terminal "*" --relay -- $out/qemu -machine "*) ;;
*) fail "the typist with a slow console: its argv line is not the launcher's ($line)" ;;
esac
"$python" -I -B "$here/slow_console.py" result \
	"$out/typist-slow/attempt-1/console.json" >"$out/typist-slow.result" ||
	fail "the launcher's record of the typist's attempt does not pass"
[ "$(head -n 1 -- "$out/typist-slow/attempts.tsv")" = "$typed_columns	console_ticks" ] &&
	[ "$(awk -F '\t' 'NR > 1 { print $17 }' "$out/typist-slow/attempts.tsv")" = 2083 ] ||
	fail "the typist with a slow console: attempts.tsv's last column"
grep -q '^BE_MVP_SESSION\[gcc/two-guests-shell\]: FAIL .* seconds=[0-9.]* console_ticks=2083 (' \
	-- "$out/typist-slow/result.txt" ||
	fail "the typist with a slow console: its line's field"

# ----------------------------------------------------------- evidence
# tools/evidence.py's gates, on a copy laid out as its suites are: the slow
# suite's table and last line each refused alone, the table and lines as
# before taken by those two gates.
"$python" -I -B - "$mvp_dir/tools/evidence.py" "$out" >"$out/evidence.txt" 2>&1 <<'EOF' ||
import importlib.util, pathlib, shutil, sys
spec = importlib.util.spec_from_file_location("evidence", sys.argv[1])
evidence = importlib.util.module_from_spec(spec)
spec.loader.exec_module(evidence)
out = pathlib.Path(sys.argv[2])


def refused(kind, summary, table, last=None):
    build = out / "evidence" / kind
    suite = build / "qemu" / ("suite" if kind.startswith("q") else "")
    suite.mkdir(parents=True)
    if kind.startswith("q"):
        text = summary.read_text()
        if last is not None:
            text = "\n".join(text.splitlines()[:-1] + [last]) + "\n"
        (suite / "summary.txt").write_text(text)
        shutil.copy(table, suite / "attempts.tsv")
        call = evidence.qemu_attempts
    else:
        text = summary.read_text()
        if last is not None:
            text = "\n".join(text.splitlines()[:-1] + [last]) + "\n"
        (suite / "sessions.txt").write_text(text)
        shutil.copy(table, suite / "sessions.tsv")
        call = evidence.session_attempts
    try:
        call(build)
    except evidence.Refused as error:
        return str(error)
    return None


slow, plain = out / "slow", out / "unset"
checks = {
    "qemu-slow-line": refused("q1", slow / "summary.txt",
                              plain / "attempts.tsv"),
    "qemu-slow-table": refused(
        "q2", plain / "summary.txt", slow / "attempts.tsv"),
}
typed = out / "typist-slow"
line = (typed / "result.txt").read_text().splitlines()[-1]
(out / "sessions-slow.txt").write_text(
    line + "\nBE_MVP_SESSIONS: FAIL sessions=1 attempts=1 refused=0 "
    "failed=1 console_ticks=2083\n")
(out / "sessions-plain.txt").write_text(
    "BE_MVP_SESSIONS: FAIL sessions=1 attempts=1 refused=0 failed=1\n")
checks["sessions-slow-line"] = refused(
    "s1", out / "sessions-slow.txt", out / "typist-unset" / "attempts.tsv")
checks["sessions-slow-table"] = refused(
    "s2", out / "sessions-plain.txt", typed / "attempts.tsv")
failed = 0
for name, reason in checks.items():
    print(f"{name}: {'refused: ' + reason if reason else 'TAKEN'}")
    failed += reason is None
want = {"qemu-slow-line": "did not finish",
        "qemu-slow-table": "lacks the columns",
        "sessions-slow-line": "did not finish",
        "sessions-slow-table": "lacks the columns"}
for name, words in want.items():
    if not checks[name] or words not in checks[name]:
        print(f"{name}: not refused by its gate ({words})")
        failed += 1
sys.exit(1 if failed else 0)
EOF
	fail "tools/evidence.py's gates: $(tr '\n' '|' <"$out/evidence.txt")"

# ----------------------------------------------------------- launcher
"$python" -I -B "$here/slow_console.py" --self-test --quick \
	--scratch "$out/launcher" >"$out/launcher.txt" 2>&1 ||
	fail "tests/slow_console.py --self-test --quick: $(grep '^FAIL' "$out/launcher.txt" | head -n 3 | tr '\n' '|')"
tail -n 1 -- "$out/launcher.txt" | grep -q '^BE_MVP_SLOW_CONSOLE_SELF_TEST: PASS ' ||
	fail "tests/slow_console.py --self-test --quick did not pass"

printf 'BE_MVP_SLOW_CONSOLE_DRY_RUN: PASS refusals=%s unchanged=run-qemu.sh,typist slow=run-qemu.sh,typist evidence=refused launcher=%s\n' \
	"$((count * 2 + 2))" "$(tail -n 1 -- "$out/launcher.txt" | sed 's/.* cases=\([0-9]*\).*/\1/')"
