#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
#
# A copy of B7's tests/run-qemu.sh (accepted at 7b6b846b) with the counted
# changes listed in mvp/README.md.
#
# Purpose: boot the MVP boot ELF (linked at the staging address L) directly
# under QEMU virt with eight harts and the firmware base's fw_dynamic as its
# next stage
# (8 GiB RAM covers L, the monitor's flat image at 0x1_0200_0000-
# 0x1_020a_3fff with the pool, the hart region, and the MVP region, and both
# domain windows), and judge each run with tests/check-capture.py against
# its image's expectation file (BUILD_DIR/gen/expect/IMAGE.json, from the
# scenario). A plain-monitor run ends with the allowlisted SBI SRST
# shutdown. With -no-shutdown, tests/qemu_oracle.py sees that guest request,
# reads all eight harts and the boot ELF's first loadable word while the
# machine is stopped, then quits QEMU. One still running
# BE_MVP_QEMU_GRACE seconds after its terminal marker, or
# BE_MVP_QEMU_TIMEOUT seconds (default 300) after start, is stopped, read,
# and failed. The checker requires the run's firmware (its banner's SBI
# version). Outcomes are judged in guest terms, never by wall time.
# Trust: a test driver; it writes only under OUT_DIR.
# Scope: M0's QEMU scenarios (planning/mvp-m0-plan.md, QEMU scenarios), on
# the images BUILD_DIR/TOOLCHAIN/be-mvp-boot.elf for each toolchain in
# BE_MVP_QEMU_TOOLCHAINS (default gcc clang):
#   k3-like  AIA/IMSIC with 7 guest interrupt lines, and QEMU's rv64 CPU
#            with Sstc, Svade without Svadu, Sv39 only, and Smstateen, as
#            recorded for the COM260; the firmware base (SBI 3.0):
#            two-guests
#   k3-like-smepmp  k3-like with Smepmp, under the Smepmp tree; GCC only,
#            as for te-poc and anchor (M11-7; D-12, Q10): two-guests
# and, from the off copy (BUILD_DIR/variants/TOOLCHAIN/two-guests-off, the
# image built without the physical boundary; M11-7), the rows whose machine
# or firmware has none:
#   rva23    QEMU's RVA23S64 profile CPU with AIA/IMSIC; the firmware base:
#            two-guests
#   plic     QEMU's rv64,h=true CPU with the PLIC; the firmware base:
#            two-guests
#   no-sstc  the accepted R5 QEMU CPU profile (no Sstc); the firmware base:
#            no-sstc expectation
#   firmware-version  k3-like with the earlier firmware, OpenSBI v1.6 as
#            pinned by MVP_PIN_OPENSBI_* (SBI 2.0): the firmware-version
#            expectation
# then each variant BUILD_DIR/variants/TOOLCHAIN/VARIANT/be-mvp-boot.elf on
# k3-like with the firmware base, against its own expectation, for each toolchain
# in BE_MVP_QEMU_VARIANT_TOOLCHAINS (default gcc clang, beyond the plan's
# GCC rows), M7-4's hostile guest among them (planning/mvp-m7-plan.md,
# D-4; its console variants' sessions are tests/session-typist.py's), and
# each probe image BUILD_DIR/probes/TOOLCHAIN/PROBE/
# be-mvp-boot.elf on k3-like with the firmware base for each toolchain in
# BE_MVP_QEMU_PROBE_TOOLCHAINS (default gcc clang), probe-console-input's
# window 2^29 ticks (54 s at QEMU's timebase) with nothing typed (M7-5;
# planning/mvp-m7-plan.md, D-12). Then M1's te-poc
# (planning/mvp-m1-plan.md, "Scenarios and the harness", QEMU), each run
# judged against BUILD_DIR/gen/te-poc/expect and with the authority report
# BUILD_DIR/gen/te-poc/authority-report.json (--report): te-poc's image
# BUILD_DIR/TOOLCHAIN/te-poc/be-mvp-boot.elf on k3-like, rva23, and plic
# (runs te-poc-MACHINE) for each toolchain in BE_MVP_QEMU_TOOLCHAINS, and
# its variants reader-write and no-inject on k3-like for each toolchain in
# BE_MVP_QEMU_VARIANT_TOOLCHAINS. Then M2's anchor (planning/mvp-m2-plan.md,
# "Scenarios and the harness", QEMU), each run judged against
# BUILD_DIR/gen/anchor/expect, with its authority report
# BUILD_DIR/gen/anchor/authority-report.json and the measured domain's
# kernel and DTB as built, BUILD_DIR/guest/Image and
# mvp-guest-g1-anchor.dtb (--kernel, --dtb), from which the checker
# computes the measurement: anchor's image BUILD_DIR/TOOLCHAIN/anchor/
# be-mvp-boot.elf on k3-like, rva23, and plic (runs anchor-MACHINE) for
# each toolchain in BE_MVP_QEMU_TOOLCHAINS, and its four runtime negatives
# secret-shared, response-writable, wrong-measurement, and no-grant-check,
# and M9's self-report-flip (planning/mvp-m9-plan.md, D-4), on k3-like
# for each toolchain in BE_MVP_QEMU_VARIANT_TOOLCHAINS;
# no-grant-check ends in BE_MVP:FAIL run-timeout after its 2^27-tick budget
# (13.4 s at QEMU's 10 MHz timebase), well inside the attempt's timeout.
#
# M11-7 (planning/mvp-m11-plan.md, D-10, D-12): a run whose
# expectation declares the physical boundary (its "boundary" section,
# tools/gen-scenario.py's) is boundary-on. It must be a k3-like row whose
# PMP mode is plain or smepmp; QEMU boots it with -dtb, the backend's tree
# of the image it is paired with for that mode (BUILD_DIR/partition/
# SCENARIO/PAIR/MODE/PAIR.dtb), and only if tests/check-boundary.py's gate
# admits that tree by the partition checker's record of it (BUILD_DIR/
# records/partition/MODE/TOOLCHAIN/SCENARIO/PAIR.json); the oracle reads
# the PMP of the mode and the firmware's commit records (its record table,
# located in the base firmware's ELF beside FIRMWARE_BIN with the lock's
# nm); the run takes one attempt (the tree restricts the cold boot to hart
# 0), but for an UNMET or a MARGIN one (M15-3f, M18-3c, below), made
# again under the bound;
# and tests/check-boundary.py judges its end state: it passes only when
# the capture checker, the oracle, and check-boundary all pass. Each
# boundary-off row on k3-like keeps its plain machine.
#
# M11-7 (D-10's hostile-monitor rows): anchor's breach images, whose HS
# code on one VS-domain hart attempts every row of
# scenarios/anchor/breach.json at that VS domain's first exit, run
# boundary-on on k3-like under their own trees in both PMP modes
# (breach-gN, breach-gN-smepmp), and their -off copies, the discrimination
# builds, boundary-off on k3-like under QEMU's own tree (breach-gN-off),
# for each toolchain in BE_MVP_QEMU_VARIANT_TOOLCHAINS. Each run's oracle
# also reads the image's breach words (breach-words.json beside its ELF),
# and tests/check-boundary.py breach judges the hook's record, each
# witness word, and each device register against the image's plan
# (breach-plan.json beside its ELF): OUT_DIR/TOOLCHAIN-NAME.ATTEMPT.
# breach.txt. Such a run passes only when that judge passes too. M11-8's
# breach-c (D-10's control-hart column) is run the same way: its hook is
# hart 0's, once, after its activation, from
# scenarios/anchor/breach-control.json (breach-c, breach-c-smepmp,
# breach-c-off).
#
# M11-7 (D-10's negatives): two-guests' own boot image, boundary-on on
# k3-like under plain PMP, for each toolchain in
# BE_MVP_QEMU_VARIANT_TOOLCHAINS, against the expectation of each negative
# (BUILD_DIR/gen/expect/NAME.json): boundary-absent under the pair's tree
# and the firmware without the boundary extension, BE_MVP_NO_BOUNDARY_FIRMWARE
# (its SHA-256 the lock's MVP_PIN_FIRMWARE_NO_BOUNDARY_BIN_SHA256, checked
# before the suite and before each run; the oracle and check-boundary read
# the record table of its own ELF beside it); every other under its own
# tree and tables (BUILD_DIR/partition/two-guests/negatives/NAME/), which
# the gate admits only by that tree's own record (record.json there), for
# the run that declares that negative and the checker's refusal of it.
# M11-8 adds the control hart's five, each under its own tree likewise.
#
# M11-B: a boundary-on run whose expectation names boundary.reset (halt or
# absent) has no shutdown; the oracle stops its machine a settle after its
# last line (halt_line, below), and only that end passes. Such a run boots
# under the tree without reset devices that check made for its firmware
# role (BUILD_DIR/k3/check/firmware/no-reset/ROLE/). B-2's rows (k3-halt,
# k3-reset-absent, k3-halt-fallback; GCC, where check made their inputs)
# boot the firmware role board, the board's configuration without a tree
# (BUILD_DIR/k3/check/firmware/board/fw_dynamic.bin, its SHA-256 the
# firmware board line of k3/firmware-pins.txt, checked before the suite
# and before each run), or base. The sittings' forms, k3-first and
# k3-second, boot the roles first and second, the board's configuration
# with a tree built in (pinned likewise), under QEMU's own tree. A run whose
# expectation check made under BUILD_DIR/k3/check/ is judged against its
# reference there, under BUILD_DIR/k3/check/references/.
# B-10: the rehearsal's rows (mvp/k3/firmware.mk's k3-rehearsal), each run
# only when named, rehearsal/gcc/IMAGE, where the rehearsal made its form:
# the image's boot ELF on k3-like with the firmware role form-IMAGE, the
# board's configuration with the tree without reset devices of the image's
# descriptor built in (BUILD_DIR/k3/rehearsal/firmware/form-IMAGE/, pinned
# as the board's roles are), against its form expectation (BUILD_DIR/k3/
# rehearsal/expect/IMAGE.json), its tree's record, and its own reference,
# report, and measured inputs (the line of BUILD_DIR/k3/rehearsal/
# rows.txt that names it: IMAGE BOOT_ELF REFERENCE REPORT MEASURED, the
# last two - where it has none), judged as k3-second is, and by remap's or
# restart's judge where its scenario is theirs.
#
# M15-3d (planning/mvp-m15-design.md, 4.11): io-service's image
# BUILD_DIR/TOOLCHAIN/io-service/be-mvp-boot.elf, where the build made its
# expectation (BUILD_DIR/gen/io-service/expect/io-service.json), on
# k3-like for each toolchain in BE_MVP_QEMU_TOOLCHAINS and on
# k3-like-smepmp with GCC (runs io-service-ROW), boundary-on as above and
# judged with its authority report (BUILD_DIR/gen/io-service/
# authority-report.json). Its machine is the declaration's: the options of
# mvp/platform/io-service.json for the row, as tools/gen-platform.py argv
# gives them (the system IOMMU model and the NVMe function at 00:02.0),
# each token checked before use; the run adds only its own options. The
# function's disk is a new raw file of 1 MiB of zeros beside the attempt's
# capture (OUT_DIR/TOOLCHAIN-NAME.ATTEMPT.drive.img, mode 0600), kept.
# M15-3f (planning/mvp-m15-design.md, section 5): the oracle reads
# io-service's state, by the words that tests/check-io.py words gives
# (STEM.io-words.json, merged by the boundary's words), on its platform's
# device list; tests/check-io.py judge then judges the run (STEM.io.txt,
# last its BE_MVP_IO: line), and a run whose judge does not pass fails.
# Its test rows (scenarios/io-service/tests.json), each run only when
# named, io-test/gcc/NAME, with GCC on k3-like: the boot image
# BUILD_DIR/gcc/io-tests/NAME/, the
# expectation and the reference where the build made them (BUILD_DIR/gen/
# io-service/tests/NAME/expect/NAME.json, BUILD_DIR/io-tests/references/
# gcc/NAME.json), a widened tree's own partition authority, and the row's
# reads and rules; the boot sources' SHA-256 before the boot
# (STEM.sources.txt), for the judge. A test row runs on its machine
# (tests/check-io.py machine: NC-17's rows on io-service-edu, the edu
# function beside the unit's), with that machine's description and the
# oracle's device list of that platform. A hooked test's Smepmp run,
# io-test/gcc/NAME-smepmp, is its image on k3-like-smepmp.
# M16-3d (planning/mvp-m16-design.md, 5.3): remap's test rows
# (scenarios/remap/tests.json), each run only when named,
# remap-test/gcc/NAME, with GCC on te-poc's k3-like row: the boot image
# BUILD_DIR/gcc/remap-tests/NAME/, the expectation and the references
# where the build made them (BUILD_DIR/gen/remap/tests/NAME/expect/
# NAME.json; BUILD_DIR/remap-tests/references/gcc/NAME.json, and gcc/
# CLASS/NAME.json for each further run class of its expectation), and
# remap's authority report; remap's judge reads and judges it with its row
# (tests/check-remap.py words and judge, --tests and --row) and its own
# expectation. A row whose machines include k3-like-smepmp also runs as
# remap-test/gcc/NAME-smepmp, its image on that row.
# M18-3b (planning/mvp-m18-design.md, 5.2 and 5.3): restart's runs,
# restart/TOOLCHAIN/ROW on te-poc's rows, as anchor's; and its test rows
# (scenarios/restart/tests.json), each run only when named,
# restart-test/gcc/NAME on te-poc's k3-like row: the boot image
# BUILD_DIR/gcc/restart-tests/NAME/, its expectation and reference
# (BUILD_DIR/gen/restart/tests/NAME/expect/NAME.json; BUILD_DIR/
# restart-tests/references/gcc/NAME.json), and its authority report
# (restart's, or its test scenario's, beside its header); NAME-smepmp,
# its image on k3-like-smepmp, and an -off row's NAME-rva23 and
# NAME-plic, on te-poc's rva23 and plic rows. restart's judge
# (tests/check-restart.py words and judge) reads each run, a test row's
# by its row, and judges it; a run's saved window, 64 MiB, is removed
# once judged.
# Item 191 (mvp/README.md): anchor's test rows (scenarios/anchor/
# tests.json), each run only when named, anchor-test/gcc/NAME on te-poc's
# k3-like row: the boot image BUILD_DIR/gcc/anchor-tests/NAME/, its
# expectation and authority report (BUILD_DIR/gen/anchor/tests/NAME/
# expect/NAME.json, and authority-report.json beside its header), and its
# reference (BUILD_DIR/anchor-tests/references/gcc/NAME.json); the rows'
# judge (tests/check-mgmt.py judge) judges each run by its row (STEM.
# mgmt.txt, last its BE_MVP_MGMT: line), and a run whose judge does not
# pass fails.
#
# QEMU's boot hart is a lottery (planning research 2). A boot hart that is
# a domain hart of its run is refused, as Plan revision M0-A.2 declares:
# the checker's REFUSED verdict, a precondition failing rather than an
# outcome. Such a run is made again, up to BE_MVP_QEMU_ATTEMPTS attempts in
# all (default 8), until one completes; a run whose every attempt is
# refused fails. M15-3f (5.2 item 7): an attempt that io-service's judge
# calls UNMET, every other record of it passing (unmet_attempt()), is made
# again likewise, under the same bound, a boundary-on run's too (whose
# refused attempt is not: refused_limit); M16-3d (4.10): so is an attempt
# that remap's judge and the capture checker both call UNMET, every other
# record of it passing, and an UNMET of the checker's that is not one of
# these fails (unmet_decision()); M18-3c (the responsible human's
# `restart margin: retry`, 2026-12-09): so is an attempt that restart's
# judge calls MARGIN (its every finding a path above half its window),
# every other record of it passing (margin_attempt()), at most
# margin_limit (3) such attempts in a run; a run whose every attempt is
# refused, unmet, or over the margin fails and says which (ran_out()). A
# run passes only when an attempt completes and its verdict is PASS.
# Every attempt's
# capture, checker output, checker record,
# oracle record (a full read, or CHERI's fixed NOT-ATTACHED record), and
# boundary record (tests/check-boundary.py's; a boundary-off run's is its
# one NOT-APPLICABLE line) are kept: OUT_DIR/TOOLCHAIN-NAME.ATTEMPT.
# {console.log,check.txt,result.json,oracle.json,boundary.txt}, and
# OUT_DIR/attempts.tsv lists each attempt's boot hart and verdict, with the
# boot ELF it ran (relative to BUILD_DIR) and that ELF's SHA-256, which bind
# the run to its image (tools/evidence.py), and whether the boundary was
# on, with its PMP mode, its device tree's SHA-256, and the control_hart
# its expectation declares (the tree's step: boot, M11-7's step 1, or
# confined, M11-8's step 2), or off, with - for each.
#
#   run-qemu.sh BUILD_DIR FIRMWARE_BIN OUT_DIR [RUN ...]
#
# FIRMWARE_BIN is the firmware base for the plain monitor. It is M-mode
# firmware that sees all of a run's memory and its console, so its SHA-256
# must be the tool lock's MVP_PIN_FIRMWARE_BIN_SHA256 (the release's security
# review, S-01): checked before anything else, and again before every QEMU
# run that boots it; other bytes are refused (exit 2) and no QEMU run boots
# them. BE_MVP_EARLIER_FIRMWARE names OpenSBI v1.6, checked against
# MVP_PIN_OPENSBI_BIN_SHA256, and is required exactly when the selected runs
# include firmware-version. No run uses QEMU's bundled firmware.
# beryllium-cheri: for the CHERI-aware monitor (BE_MVP_MONITOR=cheri,
# below), FIRMWARE_BIN is its own firmware and the pin is instead the
# firmware line of guest/cheri-pins.txt in this script's tree, checked in
# the same way. It has no firmware-version row.
#
# beryllium-cheri: BE_MVP_MONITOR names the monitor variant BUILD_DIR holds
# (planning/cheri-platform.md): riscv, the default, whose firmware is the
# base (SBI 3.0), as above; or cheri, the CHERI-aware monitor, whose
# firmware is its own OpenSBI (SBI 3.0), and whose captures the checker judges with
# --monitor cheri. BE_MVP_GUEST_PINS, when set, names the guest flavour's
# pins for the checker (guest/cheri-pins.txt for the CHERI Linux guest).
# The checker's build root is BUILD_DIR, whose references, boot images, and
# measured inputs it reads (its default, build/mvp, is the RISC-V monitor's
# tree, and the CHERI-aware monitor's is build/mvp.cheri.cheri-linux).
# BE_MVP_QEMU_K3_LIKE=plic runs the k3-like runs on the plic machine.
# tools/cheri-check.sh sets all three. For the CHERI-aware monitor only,
# the existing exit rule remains: its emulator's test finisher exits
# directly, outside QEMU's shutdown-request path, so no oracle is attached.
# Each attempt keeps the fixed NOT-ATTACHED oracle record instead.
# For the CHERI-aware monitor only,
# BE_MVP_QEMU_CHERI_CPU, when set, is an addition to every run's CPU
# string, property=value pairs joined by commas: tools/cheri-check.sh gives
# cheri_pte=on, the CHERI emulator's Zcheripte, under which every
# translation stage checks the capability-write PTE bit (planning/
# cheri-enforcement-plan.md, CE-2, Q7); the RISC-V monitor's runs, on the
# tool lock's QEMU, refuse it. The CHERI-aware monitor's te-poc runs also
# take channel-cw, a te-poc variant (te-poc/TOOLCHAIN/channel-cw), and,
# with its CHERI Linux guests, cheri-fault-hs and cap-store, and
# cap-store's image once more, its control (te-poc/TOOLCHAIN/
# cap-store-control), which alone runs without the CPU addition, and its
# captures are judged with --cheri-mutations, the CHERI rules' mutations of
# each passing capture (tests/check-capture.py).
#
# RUN names a scenario (TOOLCHAIN/NAME), a variant (variant/TOOLCHAIN/NAME),
# a probe image (probe/TOOLCHAIN/NAME), a te-poc run (te-poc/TOOLCHAIN/
# MACHINE), a te-poc variant (te-poc/TOOLCHAIN/VARIANT), an anchor run
# (anchor/TOOLCHAIN/MACHINE), an anchor variant (anchor/TOOLCHAIN/
# VARIANT), an io-service run (io-service/TOOLCHAIN/ROW), a remap run
# (remap/TOOLCHAIN/ROW), or a restart run (restart/TOOLCHAIN/ROW); the
# default is every one. A test row (io-test/gcc/NAME, remap-test/gcc/NAME,
# restart-test/gcc/NAME, anchor-test/gcc/NAME) runs only when named. The
# last line is BE_MVP_QEMU: PASS or FAIL, with the numbers of runs,
# attempts, and refused attempts; a line per toolchain gives its own. A run
# with unmet attempts has a BE_MVP_QEMU_UNMET line before its own, and
# their total one before the toolchains' lines. M18-3c: each MARGIN
# attempt has a BE_MVP_QEMU_MARGIN line for each of its paths above half
# its window (margin_lines()), a run with such attempts one with their
# number before its own, and their total with every attempt of a restart
# run that was judged (not refused), the rate's two numbers, comes
# before the toolchains' lines.
#
# A slow console, the board's rate (no run of record): with
# BE_MVP_QEMU_CONSOLE_TICKS=N, a whole positive decimal of one to nine
# digits without a leading zero (anything else is refused, exit 2, before
# any run; unset or empty, nothing changes), each boot goes through
# tests/slow_console.py, which gives QEMU's first serial port a socket in
# place of the capture file and takes its bytes at one byte per N ticks of
# the machine's timebase (QEMU's virt counts 10 MHz: N=2083, the K3
# board's byte at 115,200 baud and 24 MHz, is 4,800.8 bytes a second), so
# that the firmware's putc waits for each byte as it does on the board,
# until the terminal marker; the capture is judged as any. Its record is
# OUT_DIR/TOOLCHAIN-NAME.ATTEMPT.console.json; one that does not pass
# (slow_console.py result) fails the attempt as the oracle's does, and
# each attempt has its BE_MVP_QEMU_CONSOLE line. The attempt's timeout
# grows by the time that 2^20 bytes take at the rate (slow_console.py
# limit: 219 s at N=2083). The summary's first line states the rate,
# attempts.tsv has a last column console_ticks, and the last line a field
# console_ticks=N, so that the evidence tool (tools/evidence.py) takes no
# such suite. Not for the CHERI-aware monitor.
set -euo pipefail

# M15-3f (5.2 item 7): run()'s decisions about an UNMET attempt, as
# functions of run()'s variables, so that --loop-self-test runs the code
# that run() runs. An attempt is UNMET when io-service's judge says so
# (tests/check-io.py: no copy met the device's writes, its one finding)
# and every other record of it passes as for a PASS: the capture checker
# (the lines 20 among its rules), the exit, the oracle, the boundary, and
# the halt and breach records. M16-3d (planning/mvp-m16-design.md, 4.10):
# or when remap's judge and the capture checker both say so, each by
# itself (a guest that started after the first change), every other
# record passing; the two verdicts' words alone are read.
unmet_attempt() {
	{ { [ "${io_verdict:-}" = UNMET ] && [ "$verdict" = PASS ]; } ||
		{ [ "${remap_verdict:-}" = UNMET ] && [ "$verdict" = UNMET ]; }; } &&
		[ "$status" = 0 ] && [ "$oracle_verdict" = PASS ] &&
		[ -z "$boundary_failure$halt_failure$breach_failure" ]
}

# M18-3c (the responsible human's `restart margin: retry`): an attempt is
# MARGIN when restart's judge says so (tests/check-restart.py: its every
# finding a path above half its window, a restart's or a request's) and
# every other record of it passes as for a PASS: the capture checker, the
# exit, the oracle, and the boundary, halt, and breach records, and
# io-service's and remap's judges where they run. The judge's word alone
# is read (restart_word()).
margin_attempt() {
	[ "${restart_verdict:-}" = MARGIN ] && [ "$verdict" = PASS ] &&
		[ "$status" = 0 ] && [ "$oracle_verdict" = PASS ] &&
		[ -z "$boundary_failure$halt_failure$breach_failure" ] &&
		[ -z "$io_failure$remap_failure" ]
}

# The decision on a MARGIN attempt, once for each attempt, after
# unmet_decision(): it is made again (again()), its judge's finding set
# aside; its record keeps it.
margin_decision() {
	if margin_attempt; then
		verdict=MARGIN restart_failure=''
	fi
}

# The decision, once for each attempt: an UNMET attempt (unmet_attempt())
# is made again, its judges' findings set aside; the capture checker's
# UNMET in any other attempt fails it.
unmet_decision() {
	if unmet_attempt; then
		verdict=UNMET io_failure='' remap_failure=''
	elif [ "$verdict" = UNMET ]; then
		verdict=FAIL
	fi
}

# An attempt's failures beside its capture's verdict, after the decision:
# QEMU's exit, the oracle, and the boundary each fail it; a judge's, the
# halt record's, or the breach record's failure fails it unless it was
# refused (a refused attempt's judges have no run to judge, its hook never
# ran, and it halted from another boot: it is made again).
attempt_failures() {
	[ "$status" = 0 ] || verdict=FAIL
	if { [ "$monitor" = cheri ] &&
		[ "$oracle_verdict" != NOT-ATTACHED ]; } ||
		{ [ "$monitor" != cheri ] &&
			[ "$oracle_verdict" != PASS ]; }; then
		oracle_failure=$oracle_detail
		verdict=FAIL
	fi
	[ -z "$boundary_failure" ] || verdict=FAIL
	[ -z "$io_failure" ] || [ "$verdict" = REFUSED ] || verdict=FAIL
	[ -z "$remap_failure" ] || [ "$verdict" = REFUSED ] || verdict=FAIL
	[ -z "$restart_failure" ] || [ "$verdict" = REFUSED ] || verdict=FAIL
	[ -z "$mgmt_failure" ] || [ "$verdict" = REFUSED ] || verdict=FAIL
	[ -z "$halt_failure" ] || [ "$verdict" = REFUSED ] || verdict=FAIL
	[ -z "$breach_failure" ] || [ "$verdict" = REFUSED ] || verdict=FAIL
}

# Whether an attempt is made again: a REFUSED, an UNMET, or a MARGIN one
# is, counted, while attempts remain; a REFUSED one only below
# refused_limit (1 for a boundary-on run, whose tree restricts the cold
# boot to hart 0), a MARGIN one only below margin_limit (at most twice
# more: the responsible human's word).
margin_limit=3
again() {
	case $verdict in
	REFUSED)
		refusals=$((refusals + 1))
		[ "$refusals" -lt "$refused_limit" ]
		;;
	UNMET) unmet=$((unmet + 1)) ;;
	MARGIN)
		margins=$((margins + 1))
		[ "$margins" -lt "$margin_limit" ]
		;;
	*) return 1 ;;
	esac
}

# A run whose every attempt was REFUSED, UNMET, or MARGIN fails, and says
# which, with each kind's number where it names more than one.
ran_out() {
	local kinds=() counts=()
	case $verdict in
	REFUSED | UNMET | MARGIN) ;;
	*) return 0 ;;
	esac
	verdict=FAIL
	[ "$refusals" = 0 ] || { kinds+=(refused); counts+=("$refusals refused"); }
	[ "$unmet" = 0 ] || { kinds+=(unmet); counts+=("$unmet unmet"); }
	[ "${margins:-0}" = 0 ] ||
		{ kinds+=("over the margin"); counts+=("$margins over the margin"); }
	case ${#kinds[@]} in
	0 | 1) check="every attempt ${kinds[0]:-refused}" ;;
	2) check="every attempt ${kinds[0]} or ${kinds[1]} (${counts[0]}, ${counts[1]})" ;;
	*) check="every attempt ${kinds[0]}, ${kinds[1]}, or ${kinds[2]} (${counts[0]}, ${counts[1]}, ${counts[2]})" ;;
	esac
}

# M16: the failure that remap's judge's record names, for run(); the record
# read once: its first finding, else its last line, else that there is no
# record, so that an absent record and an empty one each fail the attempt.
remap_failure_of() {
	local text failure
	text=$(cat -- "$1" 2>/dev/null) || true
	failure=$(grep -m 1 '^finding ' <<<"$text" || tail -n 1 <<<"$text")
	printf '%s\n' "${failure:-no remap record}"
}

# M16: the remap check of an attempt, from the judge's exit status and
# its record, read once: nothing where the status is 0 and the record's
# last line is BE_MVP_REMAP: PASS (the word ended by a space or the
# line's end); else the failure, remap_failure_of()'s, or the status
# where the record says PASS.
remap_check() {
	local text verdict
	text=$(cat -- "$2" 2>/dev/null) || true
	verdict=$(remap_word /dev/stdin <<<"$text")
	if [ "$verdict" != PASS ]; then
		remap_failure_of /dev/stdin <<<"$text"
	elif [ "$1" != 0 ]; then
		printf 'the judge exited %s after a PASS record\n' "$1"
	fi
}

# M16: the word of a remap record's last line, BE_MVP_REMAP: WORD (the
# word ended by a space or the line's end), or nothing: remap_check()'s
# reading, and run()'s of the judge's UNMET.
remap_word() {
	tail -n 1 -- "$1" 2>/dev/null |
		sed -n 's/^BE_MVP_REMAP: \([A-Z]*\)\( .*\)\{0,1\}$/\1/p'
}

# M18-3c: the word of a restart record's last line, BE_MVP_RESTART: WORD
# (the word ended by a space or the line's end), or nothing: run()'s
# reading of the judge's MARGIN, as remap_word()'s of its UNMET.
restart_word() {
	tail -n 1 -- "$1" 2>/dev/null |
		sed -n 's/^BE_MVP_RESTART: \([A-Z]*\)\( .*\)\{0,1\}$/\1/p'
}

# M18-3c: a MARGIN attempt's paths above half their window, from its
# judge's record: each path line (a restart's) or call line (a function's
# greatest request) whose path= is above half its window=, one a line;
# none where the record cannot be read.
margin_lines() {
	awk '$1 == "path" || $1 == "call" {
		path = window = -1
		for (i = 2; i <= NF; i++) {
			if ($i ~ /^path=[0-9]+$/) path = substr($i, 6) + 0
			if ($i ~ /^window=[0-9]+$/) window = substr($i, 8) + 0
		}
		if (path >= 0 && window >= 0 && 2 * path > window) print
	}' "$1" 2>/dev/null || true
}

# M18-3b: the restart check of an attempt, as remap_check()'s, from the
# judge's status and its record, read once: nothing where the status is 0
# and the record's last line is BE_MVP_RESTART: PASS (the word ended by a
# space or the line's end); else its first finding, else its last line,
# else that there is no record, or the status after a PASS record.
restart_check() {
	local text failure
	text=$(cat -- "$2" 2>/dev/null) || true
	if tail -n 1 <<<"$text" | grep -q '^BE_MVP_RESTART: PASS\( \|$\)'; then
		[ "$1" = 0 ] || printf 'the judge exited %s after a PASS record\n' "$1"
		return 0
	fi
	failure=$(grep -m 1 '^finding ' <<<"$text" || tail -n 1 <<<"$text")
	printf '%s\n' "${failure:-no restart record}"
}

# Item 191: the check of an attempt by anchor's test rows' judge, as
# restart_check()'s: nothing where the judge's status is 0 and its
# record's last line is BE_MVP_MGMT: PASS (the word ended by a space or
# the line's end); else its first finding, else its last line, else that
# there is no record, or the status after a PASS record.
mgmt_check() {
	local text failure
	text=$(cat -- "$2" 2>/dev/null) || true
	if tail -n 1 <<<"$text" | grep -q '^BE_MVP_MGMT: PASS\( \|$\)'; then
		[ "$1" = 0 ] || printf 'the judge exited %s after a PASS record\n' "$1"
		return 0
	fi
	failure=$(grep -m 1 '^finding ' <<<"$text" || tail -n 1 <<<"$text")
	printf '%s\n' "${failure:-no management record}"
}

# M16-3d: a remap test row's further run classes, one a line: each
# distinct class of its expectation's outcomes (remap_test.outcomes,
# log.run) after the first, in their order. Each has a reference of its
# own, and the capture checker judges a run against its class's.
further_classes() {
	"$python" -I -B -c 'import json, sys
classes = []
for outcome in json.load(open(sys.argv[1]))["remap_test"]["outcomes"]:
    if outcome["log"]["run"] not in classes:
        classes.append(outcome["log"]["run"])
print(*classes[1:], sep="\n")' "$1"
}

# --loop-self-test: run()'s loop on planted attempts; its decision
# (unmet_attempt(), unmet_decision(), attempt_failures()) on planted
# records; remap_failure_of(), remap_check(), remap_word(),
# further_classes(), and restart_check() on planted records; each case's
# line, then the
# verdict line.
if [ "${1:-}" = --loop-self-test ]; then
	failures=0
	cases=0
	report() {
		cases=$((cases + 1))
		if [ "$1" = yes ]; then
			printf 'ok   %s\n' "$2"
		else
			failures=$((failures + 1))
			printf 'FAIL %s\n' "$2"
		fi
	}
	loop_case() {
		local name=$1 limit=$2 want=$3 want_check=$4
		shift 4
		local planted=("$@") attempt=0 refusals=0 unmet=0 margins=0 verdict=none
		local check=checked records=0 ok=no refused_limit=${refused_limit:-$limit}
		while [ "$attempt" -lt "$limit" ]; do
			attempt=$((attempt + 1))
			verdict=${planted[attempt - 1]}
			records=$((records + 1))
			again || break
		done
		ran_out
		[ "$verdict" = "$want" ] && [ "$check" = "$want_check" ] &&
			[ "$records" = "$attempt" ] && ok=yes
		report "$ok" "$name: $verdict after $attempt attempts, each recorded ($check)"
	}
	loop_case "an unmet attempt, then a pass" 8 PASS checked UNMET PASS
	loop_case "a pass at once" 8 PASS checked PASS
	loop_case "the bound reached, every attempt unmet" 3 FAIL \
		"every attempt unmet" UNMET UNMET UNMET
	loop_case "every attempt refused" 2 FAIL "every attempt refused" \
		REFUSED REFUSED
	loop_case "refused and unmet to the bound" 2 FAIL \
		"every attempt refused or unmet (1 refused, 1 unmet)" REFUSED UNMET
	loop_case "a failed attempt after an unmet one" 8 FAIL checked UNMET FAIL
	refused_limit=1 loop_case "under the boundary, an unmet attempt, then a pass" \
		8 PASS checked UNMET PASS
	refused_limit=1 loop_case "under the boundary, a refused attempt alone" 8 \
		FAIL "every attempt refused" REFUSED PASS
	refused_limit=1 loop_case "under the boundary, every attempt unmet" 3 \
		FAIL "every attempt unmet" UNMET UNMET UNMET
	# M18-3c (restart margin: retry): a MARGIN attempt made again, at most
	# margin_limit in a run, each counted under the bound.
	loop_case "a margin attempt, then a pass" 8 PASS checked MARGIN PASS
	loop_case "two margin attempts, then a pass" 8 PASS checked MARGIN \
		MARGIN PASS
	loop_case "a third margin attempt, the last" 8 FAIL \
		"every attempt over the margin" MARGIN MARGIN MARGIN PASS
	loop_case "the bound before the margin's limit" 2 FAIL \
		"every attempt over the margin" MARGIN MARGIN
	loop_case "a failed attempt after a margin one" 8 FAIL checked MARGIN FAIL
	loop_case "refused, then over the margin to its limit" 8 FAIL \
		"every attempt refused or over the margin (1 refused, 3 over the margin)" \
		REFUSED MARGIN MARGIN MARGIN
	loop_case "refused, unmet, and over the margin to the bound" 3 FAIL \
		"every attempt refused, unmet, or over the margin (1 refused, 1 unmet, 1 over the margin)" \
		REFUSED UNMET MARGIN
	refused_limit=1 loop_case "under the boundary, a margin attempt, then a pass" \
		8 PASS checked MARGIN PASS
	# An attempt's records planted as its judges leave them (io-service's
	# and remap's verdicts, - where a judge does not run; the capture's;
	# and one failure beside them, or -), then run()'s decision, failure
	# lines, and again(): the verdict, whether the attempt is made again,
	# and the judges' failures, set aside where the decision takes it.
	attempt_case() {
		local name=$1 want=$2 want_again=$3 io_verdict=${4#-}
		local remap_verdict=${5#-} verdict=$6 status=0 oracle_verdict=PASS
		local oracle_detail=x oracle_failure='' boundary_failure=''
		local halt_failure='' breach_failure='' io_failure='' remap_failure=''
		local restart_failure='' mgmt_failure='' monitor=riscv refusals=0
		local unmet=0 made=no
		local restart_verdict=${8:-} margins=0 kept ok=no
		local refused_limit=${refused_limit:-8}
		case $7 in
		exit) status=1 ;;
		oracle) oracle_verdict=FAIL ;;
		boundary) boundary_failure=x ;;
		halt) halt_failure=x ;;
		breach) breach_failure=x ;;
		restart) restart_failure=x ;;
		mgmt) mgmt_failure=x ;;
		esac
		[ "${io_verdict:-PASS}" = PASS ] || io_failure="finding io"
		[ "${remap_verdict:-PASS}" = PASS ] || remap_failure="finding remap"
		[ "${restart_verdict:-PASS}" = PASS ] ||
			restart_failure="finding restart"
		kept=$io_failure$remap_failure$restart_failure
		case $want in UNMET | MARGIN) kept='' ;; esac
		unmet_decision
		margin_decision
		attempt_failures
		again && made=yes
		[ "$verdict" = "$want" ] && [ "$made" = "$want_again" ] &&
			[ "$io_failure$remap_failure$restart_failure" = "$kept" ] && ok=yes
		report "$ok" "$name: $verdict, made again $made"
	}
	attempt_case "the judge's UNMET, every other record passing" UNMET yes \
		UNMET - PASS -
	attempt_case "a capture that fails beside it (a wrong line 20)" FAIL no \
		UNMET - FAIL -
	attempt_case "an exit status beside it" FAIL no UNMET - PASS exit
	attempt_case "an oracle failure beside it" FAIL no UNMET - PASS oracle
	attempt_case "a boundary finding beside it" FAIL no UNMET - PASS boundary
	attempt_case "a halt finding beside it" FAIL no UNMET - PASS halt
	attempt_case "a breach finding beside it" FAIL no UNMET - PASS breach
	attempt_case "the judge's FAIL" FAIL no FAIL - PASS -
	attempt_case "a refused attempt" REFUSED yes UNMET - REFUSED -
	attempt_case "remap: both PASS" PASS no - PASS PASS -
	attempt_case "remap: both UNMET, every other record passing" UNMET yes \
		- UNMET UNMET -
	attempt_case "remap: the judge's FAIL, the capture's UNMET" FAIL no \
		- FAIL UNMET -
	attempt_case "remap: the judge's UNMET, the capture's FAIL" FAIL no \
		- UNMET FAIL -
	attempt_case "remap: the judge's PASS, the capture's UNMET" FAIL no \
		- PASS UNMET -
	attempt_case "remap: the judge's UNMET, the capture's PASS" FAIL no \
		- UNMET PASS -
	for beside in exit oracle boundary halt breach; do
		attempt_case "remap: both UNMET beside a failure ($beside)" \
			FAIL no - UNMET UNMET "$beside"
	done
	attempt_case "remap: the judge's UNMET, a refused capture" REFUSED yes \
		- UNMET REFUSED -
	attempt_case "restart: the judge's FAIL" FAIL no - - PASS restart
	attempt_case "restart: the judge's FAIL, a refused capture" REFUSED yes \
		- - REFUSED restart
	# M18-3c: restart's judge's MARGIN (the judge's word in the eighth
	# argument), made again only with every other record passing.
	attempt_case "restart: the judge's MARGIN, every other record passing" \
		MARGIN yes - - PASS - MARGIN
	attempt_case "restart: the judge's MARGIN, a capture that fails" FAIL no \
		- - FAIL - MARGIN
	for beside in exit oracle boundary halt breach; do
		attempt_case "restart: the judge's MARGIN beside a failure ($beside)" \
			FAIL no - - PASS "$beside" MARGIN
	done
	attempt_case "restart: the judge's MARGIN beside io-service's FAIL" FAIL \
		no FAIL - PASS - MARGIN
	attempt_case "restart: the judge's MARGIN, a refused capture" REFUSED yes \
		- - REFUSED - MARGIN
	attempt_case "restart: the judge's FAIL word, every other record passing" \
		FAIL no - - PASS - FAIL
	# Item 191: anchor's test rows' judge's failure, as restart's.
	attempt_case "item 191: the judge's FAIL" FAIL no - - PASS mgmt
	attempt_case "item 191: the judge's FAIL, a refused capture" REFUSED yes \
		- - REFUSED mgmt
	word_case() {
		local got
		got=$(remap_word "$2")
		report "$([ "$got" = "$3" ] && echo yes || echo no)" \
			"$1: ${got:-none}"
	}
	word_case "an UNMET record of alternatives" <(printf '%s\n' \
		"finding w1: a: b" "BE_MVP_REMAP: UNMET alternatives held=2 of 2") \
		UNMET
	word_case "a word that begins UNMET" <(printf '%s\n' \
		"BE_MVP_REMAP: UNMET-BROKEN found=- declared=-") ""
	classes_case() {
		local python=${PYTHON:-python3} got
		got=$(further_classes "$2")
		report "$([ "$got" = "$3" ] && echo yes || echo no)" \
			"$1: ${got:-none}"
	}
	classes_case "a row of two run classes" <(printf '%s' '{"remap_test":
{"outcomes": [{"log": {"run": "complete"}}, {"log": {"run":
"post-launch-failure"}}, {"log": {"run": "complete"}}]}}') \
		post-launch-failure
	classes_case "a row of one run class" <(printf '%s' '{"remap_test":
{"outcomes": [{"log": {"run": "complete"}}, {"log": {"run":
"complete"}}]}}') ""
	failure_case() {
		local got
		got=$(remap_failure_of "$2")
		report "$([ "$got" = "$3" ] && echo yes || echo no)" "$1: $got"
	}
	failure_case "an empty remap record" /dev/null "no remap record"
	failure_case "an absent remap record" /dev/null/x "no remap record"
	failure_case "a remap record's first finding" <(printf '%s\n' "fact a" \
		"finding w1: b" "finding w2: c" "BE_MVP_REMAP: FAIL") "finding w1: b"
	failure_case "a remap record with no finding" <(printf '%s\n' "fact a" \
		"BE_MVP_REMAP: FAIL d") "BE_MVP_REMAP: FAIL d"
	check_case() {
		local got
		got=$(remap_check "$2" "$3")
		report "$([ "$got" = "$4" ] && echo yes || echo no)" \
			"$1: ${got:-passes}"
	}
	check_case "a PASS record, the judge's status 0" 0 <(printf '%s\n' \
		"fact a" "BE_MVP_REMAP: PASS found=- declared=-") ""
	check_case "a PASS record, the judge's status 1" 1 <(printf '%s\n' \
		"BE_MVP_REMAP: PASS found=- declared=-") \
		"the judge exited 1 after a PASS record"
	check_case "a word that begins PASS" 0 <(printf '%s\n' \
		"BE_MVP_REMAP: PASS-BROKEN") "BE_MVP_REMAP: PASS-BROKEN"
	check_case "a PASS line that is not the record's last" 0 <(printf \
		'%s\n' "BE_MVP_REMAP: PASS found=- declared=-" "fact b") "fact b"
	check_case "a FAIL record, the judge's status 1" 1 <(printf '%s\n' \
		"finding w1: x" "BE_MVP_REMAP: FAIL found=w1 declared=-") \
		"finding w1: x"
	restart_case() {
		local got
		got=$(restart_check "$2" "$3")
		report "$([ "$got" = "$4" ] && echo yes || echo no)" \
			"restart: $1: ${got:-passes}"
	}
	restart_case "a PASS record, the judge's status 0" 0 <(printf '%s\n' \
		"BE_MVP_RESTART: PASS findings=0") ""
	restart_case "a PASS record, the judge's status 1" 1 <(printf '%s\n' \
		"BE_MVP_RESTART: PASS findings=0") \
		"the judge exited 1 after a PASS record"
	restart_case "a word that begins PASS" 0 <(printf '%s\n' \
		"BE_MVP_RESTART: PASSED") "BE_MVP_RESTART: PASSED"
	restart_case "a FAIL record's first finding" 1 <(printf '%s\n' \
		"finding a" "finding b" "BE_MVP_RESTART: FAIL findings=2") \
		"finding a"
	restart_case "an absent record" 0 /dev/null/x "no restart record"
	restart_case "a MARGIN record's first finding" 1 <(printf '%s\n' \
		"path domain=1 run=2 path=9 window=16" "finding path: a" \
		"BE_MVP_RESTART: MARGIN findings=1") "finding path: a"
	mgmt_case() {
		local got
		got=$(mgmt_check "$2" "$3")
		report "$([ "$got" = "$4" ] && echo yes || echo no)" \
			"item 191: $1: ${got:-passes}"
	}
	mgmt_case "a PASS record, the judge's status 0" 0 <(printf '%s\n' \
		"order first=1 gap=9 order=declared" "BE_MVP_MGMT: PASS findings=0") ""
	mgmt_case "a PASS record, the judge's status 1" 1 <(printf '%s\n' \
		"BE_MVP_MGMT: PASS findings=0") \
		"the judge exited 1 after a PASS record"
	mgmt_case "a word that begins PASS" 0 <(printf '%s\n' \
		"BE_MVP_MGMT: PASSED") "BE_MVP_MGMT: PASSED"
	mgmt_case "a PASS line that is not the record's last" 0 <(printf \
		'%s\n' "BE_MVP_MGMT: PASS findings=0" "finding a") "finding a"
	mgmt_case "a FAIL record's first finding" 1 <(printf '%s\n' \
		"finding a" "finding b" "BE_MVP_MGMT: FAIL findings=2") "finding a"
	mgmt_case "an absent record" 0 /dev/null/x "no management record"
	restart_word_case() {
		local got
		got=$(restart_word "$2")
		report "$([ "$got" = "$3" ] && echo yes || echo no)" \
			"restart: $1: ${got:-none}"
	}
	restart_word_case "a MARGIN record" <(printf '%s\n' "finding path: a" \
		"BE_MVP_RESTART: MARGIN findings=1") MARGIN
	restart_word_case "a longer word that begins MARGIN, read whole" \
		<(printf '%s\n' "BE_MVP_RESTART: MARGINAL findings=1") MARGINAL
	restart_word_case "a word that begins MARGIN and goes on" \
		<(printf '%s\n' "BE_MVP_RESTART: MARGIN-X findings=1") ""
	restart_word_case "a MARGIN line that is not the record's last" \
		<(printf '%s\n' "BE_MVP_RESTART: MARGIN findings=1" "finding a") ""
	margin_case() {
		local got
		got=$(margin_lines "$2")
		report "$([ "$got" = "$3" ] && echo yes || echo no)" \
			"restart: $1: $(tr '\n' ' ' <<<"${got:-none}")"
	}
	margin_case "the paths above half their window" <(printf '%s\n' \
		"path domain=1 run=2 clear=3 path=9 window=16" \
		"path domain=1 run=3 clear=3 path=8 window=16" \
		"call fid=reboot domain=1 run=1 seq=1 path=10 window=16" \
		"finding path: a" "BE_MVP_RESTART: MARGIN findings=2") \
		"$(printf '%s\n' "path domain=1 run=2 clear=3 path=9 window=16" \
			"call fid=reboot domain=1 run=1 seq=1 path=10 window=16")"
	margin_case "a record without such a path" <(printf '%s\n' \
		"path domain=1 run=2 path=8 window=16" \
		"BE_MVP_RESTART: PASS findings=0") ""
	printf 'BE_MVP_QEMU_LOOP_SELF_TEST: %s cases=%s\n' \
		"$([ "$failures" = 0 ] && echo PASS || echo FAIL)" "$cases"
	[ "$failures" = 0 ]
	exit
fi

if [ "$#" -lt 3 ]; then
	printf 'usage: %s BUILD_DIR FIRMWARE_BIN OUT_DIR [RUN ...]\n' "$0" >&2
	exit 2
fi

build=$1
firmware=$2
output=$3
shift 3
selected=("$@")
here=$(cd -- "$(dirname -- "$0")" && pwd)
checker=$here/check-capture.py
oracle=$here/qemu_oracle.py
boundary_checker=$here/check-boundary.py
# M15-3d: io-service's machine declaration and its tool.
gen_platform=$(dirname -- "$here")/tools/gen-platform.py
platform_dir=$(dirname -- "$here")/platform
platform_args=()
lock=$(dirname -- "$here")/tools/lock/tool-lock.conf
# M11-7: the layout and the boundary's header (the state word's offset),
# the base firmware's ELF (its commit records), and the lock's nm.
layout_header=$(dirname -- "$here")/src/mvp-layout.h
boundary_header=$(dirname -- "$here")/src/mvp-boundary.h
# M15-3f: io-service's judge and its inputs: the scenario, the layouts and
# the unit's header, and the platform description of the run's machine
# (io-service's, or NC-17's, io-service-edu's, for its test rows).
io_checker=$here/check-io.py
io_inputs=(--scenario "$(dirname -- "$here")/scenarios/io-service/scenario.json"
	--layout "$layout_header"
	--unit-layout "$(dirname -- "$here")/src/mvp-unit-layout.h"
	--unit-header "$(dirname -- "$here")/src/mvp-unit.h")
# M16: remap's judge (tests/check-remap.py) and its inputs: the layout and
# the protocol's header.
remap_checker=$here/check-remap.py
remap_inputs=(--layout "$layout_header"
	--remap "$(dirname -- "$here")/src/mvp-remap.h")
# M18-3b: restart's judge (tests/check-restart.py) and its inputs: the
# layout and the restart's header.
restart_checker=$here/check-restart.py
restart_inputs=(--layout "$layout_header"
	--restart "$(dirname -- "$here")/src/mvp-restart.h")
# Item 191: anchor's test rows' judge (tests/check-mgmt.py) and its
# inputs: the rows' declaration and the switches' header.
mgmt_checker=$here/check-mgmt.py
mgmt_inputs=(--tests "$(dirname -- "$here")/scenarios/anchor/tests.json"
	--mgmt "$(dirname -- "$here")/src/mvp-mgmt-test.h")
firmware_elf=${firmware%.bin}.elf
nm_tool=$(sed -n 's/^MVP_TOOL_cross_nm_command=\(\/[^ ]*\)$/\1/p' -- "$lock")
expect_dir=$build/gen/expect
te_poc_dir=$build/gen/te-poc
anchor_dir=$build/gen/anchor
io_dir=$build/gen/io-service
remap_dir=$build/gen/remap
restart_dir=$build/gen/restart
# The measured domain's kernel and DTB as built (anchor's measurement).
measured="$build/guest/Image:$build/guest/mvp-guest-g1-anchor.dtb"
qemu=${QEMU:-qemu-system-riscv64}
python=${PYTHON:-python3}
timeout_seconds=${BE_MVP_QEMU_TIMEOUT:-300}
grace_seconds=${BE_MVP_QEMU_GRACE:-10}
max_attempts=${BE_MVP_QEMU_ATTEMPTS:-8}
read -r -a toolchains <<<"${BE_MVP_QEMU_TOOLCHAINS:-gcc clang}"
read -r -a variant_toolchains <<<"${BE_MVP_QEMU_VARIANT_TOOLCHAINS:-gcc clang}"
read -r -a probe_toolchains <<<"${BE_MVP_QEMU_PROBE_TOOLCHAINS:-gcc clang}"
terminal_regex='BE_MVP:14 SHUTDOWN|BE_MVP:FAIL|BE_K3_B3: FAIL|BE_MVP_SHIM: FAIL'
# M11-B (planning/mvp-m11-board-addendum.md, B-2): a run whose expectation
# names boundary.reset has a machine that halts, and ends halt_settle
# seconds after its last line: under the halt-only device (halt), the
# commit record of QEMU's last hart, hart7 under -smp 8 (its counts line,
# or a committed hart's pmpaddr8 line); with no reset device (absent), the
# monitor's SRST_RETURNED.
halt_line='^Domain commit hart7: (committed=0 pmp_faults=[0-9]+ blocked_calls=[0-9]+ failed_calls=[0-9]+|pmpaddr8=(0x[0-9a-f]{16},){7}0x[0-9a-f]{16})\r?\n'
returned_line='^BE_MVP:SRST_RETURNED\r?\n'
# A boundary-off run whose firmware halts (the expectation's halt mark):
# the monitor's last line, its shutdown line, or the FAIL line of a boot
# refused at BE_MVP:02, which has no DETAIL line.
monitor_line='^BE_MVP:(14 SHUTDOWN type=0 reason=0|FAIL firmware)\r?\n'
halt_settle=2
# The plan's k3-like machine and CPU (B6's).
k3_machine='virt,aia=aplic-imsic,aia-guests=7'
k3_cpu='rv64,h=true,sstc=true,svadu=false,svade=true,sv48=off,sv57=off,smstateen=true'
# beryllium-cheri: the CHERI QEMU (8.1) has no svade or svadu property,
# so k3-like cannot run there; BE_MVP_QEMU_K3_LIKE=plic runs the runs
# that use k3-like (the scenarios' k3-like rows, the variants, and the
# probes) on the plic machine.
if [ "${BE_MVP_QEMU_K3_LIKE:-}" = plic ]; then
	k3_machine=virt
	k3_cpu='rv64,h=true'
fi
# The accepted R5 QEMU CPU profile (tests/r5/run-qemu.sh).
minimal='rv64,h=true,f=false,d=false,v=false,zfa=false,sv48=off,sv57=off,sstc=false,smstateen=false,svadu=false,debug=false'
# beryllium-cheri: the monitor variant, its firmware's SBI version, and the
# checker's variant arguments.
monitor=${BE_MVP_MONITOR:-riscv}
case $monitor in
riscv) firmware_sbi=3.0 checked=() ;;
cheri) firmware_sbi=3.0 checked=(--monitor cheri --cheri-mutations) ;;
*)
	printf 'BE_MVP_MONITOR=%s is neither riscv nor cheri\n' "$monitor" >&2
	exit 2
	;;
esac
[ -z "${BE_MVP_GUEST_PINS:-}" ] || checked+=(--pins "$BE_MVP_GUEST_PINS")
# beryllium-cheri: the CHERI-aware monitor's addition to every CPU string
# (BE_MVP_QEMU_CHERI_CPU, above), never the RISC-V monitor's.
cheri_cpu=${BE_MVP_QEMU_CHERI_CPU:-}
if [ -n "$cheri_cpu" ]; then
	if [ "$monitor" != cheri ]; then
		printf 'BE_MVP_QEMU_CHERI_CPU is for the CHERI-aware monitor (BE_MVP_MONITOR=cheri) only\n' >&2
		exit 2
	fi
	if ! [[ $cheri_cpu =~ ^[a-z0-9_]+=[a-z0-9_]+(,[a-z0-9_]+=[a-z0-9_]+)*$ ]]; then
		printf 'BE_MVP_QEMU_CHERI_CPU=%s is not property=value pairs\n' "$cheri_cpu" >&2
		exit 2
	fi
fi
# A slow console (BE_MVP_QEMU_CONSOLE_TICKS, above): its rate checked, the
# attempt's limit raised; console_boot() gives boot() the launcher and the
# serial port for one boot (without the option, the capture file and no
# launcher, as before), and console_check() reads the launcher's record
# after it, in run()'s variables.
console_ticks=${BE_MVP_QEMU_CONSOLE_TICKS:-}
console_tool=$here/slow_console.py
console_launch=()
console_serial=()
console_head='' console_cell='' console_last=''
if [ -n "$console_ticks" ]; then
	if ! [[ $console_ticks =~ ^[1-9][0-9]{0,8}$ ]]; then
		printf 'BE_MVP_QEMU_CONSOLE_TICKS=%s is not a whole positive number of ticks (one to nine digits, no leading zero)\n' "$console_ticks" >&2
		exit 2
	fi
	if [ "$monitor" != riscv ]; then
		printf 'BE_MVP_QEMU_CONSOLE_TICKS is for the RISC-V monitor alone, not BE_MVP_MONITOR=%s\n' "$monitor" >&2
		exit 2
	fi
	timeout_seconds=$("$python" -I -B "$console_tool" limit \
		--ticks "$console_ticks" "$timeout_seconds") || exit 2
	# attempts.tsv's last column, and the last line's field.
	console_head=$'\t'console_ticks console_cell=$'\t'$console_ticks
	console_last=" console_ticks=$console_ticks"
fi
console_boot() {
	if [ -z "$console_ticks" ]; then
		console_serial=(-serial "file:$2")
		return
	fi
	console_launch=("$python" -I -B "$console_tool" run --ticks "$console_ticks"
		--capture "$2" --record "$1.console.json"
		--terminal "$terminal_regex" --)
	console_serial=()
}
console_check() {
	local verdict=FAIL detail='no console record'

	[ -n "$console_ticks" ] || return 0
	IFS=$'\t' read -r verdict detail < <("$python" -I -B "$console_tool" \
		result "$1.console.json") || true
	verdict=${verdict:-FAIL} detail=${detail:-no console record}
	printf 'BE_MVP_QEMU_CONSOLE[%s/%s]: attempt=%s %s %s\n' "$toolchain" \
		"$name" "$attempt" "$verdict" "$detail" | tee -a -- "$summary"
	if [ "$verdict" != PASS ]; then
		oracle_detail="console: $detail${oracle_detail:+; $oracle_detail}"
		oracle_verdict=FAIL
	fi
}
# The oracle's declared register classes for each plain machine row, and
# its boundary field: off, or the PMP mode a boundary-on run of the row
# uses (k3-like's, plain; M11-7).
oracle_k3='k3-like readable readable absent plain'
# M11-7 (D-12, Q10): each scenario once under its Smepmp tree, GCC only.
oracle_smepmp='k3-like readable readable readable smepmp'
oracle_rva23='rva23 absent readable absent off'
oracle_plic='plic readable readable absent off'
oracle_minimal='no-sstc readable readable absent off'
if [ "$monitor" = cheri ]; then
	oracle_k3='cheri not-attached not-attached not-attached off'
	oracle_plic=$oracle_k3
fi
# Every scenario on each toolchain's boot ELF: the scenario, the QEMU
# machine and CPU, the oracle's machine class and three register classes
# and boundary state, the firmware role (base or earlier), its SBI version,
# the expectation file, and the image (the scenario's, or its off copy's).
scenarios=(
	"k3-like $k3_machine $k3_cpu $oracle_k3 base $firmware_sbi two-guests two-guests"
	"rva23 virt,aia=aplic-imsic rva23s64 $oracle_rva23 base $firmware_sbi two-guests-off two-guests-off"
	"plic virt rv64,h=true $oracle_plic base $firmware_sbi two-guests-off two-guests-off"
	"no-sstc virt,aia=none $minimal $oracle_minimal base $firmware_sbi no-sstc two-guests-off"
)
# The plain monitor's firmware-version negative alone boots the earlier
# firmware. The CHERI-aware monitor has its own run matrix and no such row.
[ "$monitor" != riscv ] ||
	scenarios+=("firmware-version $k3_machine $k3_cpu $oracle_k3 earlier 2.0 firmware-version two-guests-off"
		"k3-like-smepmp $k3_machine $k3_cpu,smepmp=true $oracle_smepmp base $firmware_sbi two-guests two-guests")
# A row's boot ELF: the scenario's image, or an off copy's. $1 toolchain,
# $2 scenario's directory under BUILD_DIR/TOOLCHAIN ('' for two-guests),
# $3 image
row_elf() {
	case $3 in
	*-off) printf '%s\n' "$build/variants/$1/$3/be-mvp-boot.elf" ;;
	*) printf '%s\n' "$build/$1/${2:+$2/}be-mvp-boot.elf" ;;
	esac
}
# The variants (planning/mvp-m0-plan.md, Negative images) and the probe
# images (Platform record: probes), on k3-like with the base, each
# against the expectation file of its own name; ring-full-off, ring-full's
# monitor without the boundary (M11-7), under QEMU's own tree.
variants=(payload exit-budget run-timeout ring-full hart-start init-exit
	rdcycle sbi-time shim-rule hostile ring-full-off)
probes=(probe-platform probe-vmid-distinct probe-vmid-shared probe-console-input)
# te-poc's machines (its QEMU table's rows, rva23 and plic from its off
# copy, the image's suffix last: . for none) and its two variants.
te_poc_machines=(
	"k3-like $k3_machine $k3_cpu $oracle_k3 ."
	"rva23 virt,aia=aplic-imsic rva23s64 $oracle_rva23 -off"
	"plic virt rv64,h=true $oracle_plic -off"
)
[ "$monitor" != riscv ] ||
	te_poc_machines+=("k3-like-smepmp $k3_machine $k3_cpu,smepmp=true $oracle_smepmp .")
te_poc_variants=(reader-write no-inject)
# beryllium-cheri: and the CHERI-aware monitor's channel-cw (planning/
# cheri-enforcement-plan.md, section 6, B2), and, where BUILD_DIR's CHERI
# Linux guests have it (tools/gen-scenario.py writes its expectation for
# them only), cheri-fault-hs (C3).
[ "$monitor" != cheri ] || te_poc_variants+=(channel-cw)
[ "$monitor" != cheri ] || [ ! -e "$te_poc_dir/expect/cheri-fault-hs.json" ] ||
	te_poc_variants+=(cheri-fault-hs)
# beryllium-cheri: and, where they have it, cap-store (CE-4, B3), whose
# image runs once more as its control (B4), cap-store-control, against its
# own expectation and without BE_MVP_QEMU_CHERI_CPU (run()).
[ "$monitor" != cheri ] || [ ! -e "$te_poc_dir/expect/cap-store.json" ] ||
	te_poc_variants+=(cap-store)
cap_store_control=
[ "$monitor" != cheri ] || [ ! -e "$te_poc_dir/expect/cap-store-control.json" ] ||
	cap_store_control=cap-store-control
# anchor's machines are te-poc's; its four runtime negatives and
# self-report-flip.
anchor_variants=(secret-shared response-writable wrong-measurement
	no-grant-check self-report-flip)
# M11-7: the boundary negatives' runs, each "run firmware-role" (the plain
# monitor only, where the build made their expectations); M11-8: the
# control hart's, where the build made theirs (a step-2 build).
negative_runs=()
[ "$monitor" != riscv ] || [ ! -e "$expect_dir/boundary-absent.json" ] ||
	negative_runs=("boundary-absent no-boundary" "boundary-no-identity base"
		"boundary-identity base" "boundary-two-narrow base"
		"boundary-wrong-boot base" "boundary-no-list base"
		"boundary-no-window base")
[ "$monitor" != riscv ] ||
	[ ! -e "$expect_dir/boundary-control-absent.json" ] ||
	negative_runs+=("boundary-control-absent base"
		"boundary-control-no-list base"
		"boundary-control-wrong-boot base"
		"boundary-control-two-narrow base"
		"boundary-control-no-mailbox base")
no_boundary_firmware=${BE_MVP_NO_BOUNDARY_FIRMWARE:-}
# M15-3d: io-service's rows, each "row oracle-fields" (the plain monitor
# only, where the build made its expectation).
io_rows=()
[ "$monitor" != riscv ] || [ ! -e "$io_dir/expect/io-service.json" ] ||
	io_rows=("k3-like $oracle_k3" "k3-like-smepmp $oracle_smepmp")
io_test_rows=()
# M16-3d: remap's test rows, likewise; M18-3b: restart's; item 191:
# anchor's.
remap_test_rows=()
restart_test_rows=()
anchor_test_rows=()
# B-10: the rehearsal's rows, likewise.
rehearsal_rows=()
for name in "${selected[@]}"; do
	case $monitor:$name in
	riscv:io-test/gcc/*) io_test_rows+=("${name#io-test/gcc/}") ;;
	riscv:remap-test/gcc/*) remap_test_rows+=("${name#remap-test/gcc/}") ;;
	riscv:restart-test/gcc/*)
		restart_test_rows+=("${name#restart-test/gcc/}")
		;;
	riscv:anchor-test/gcc/*) anchor_test_rows+=("${name#anchor-test/gcc/}") ;;
	riscv:rehearsal/gcc/*) rehearsal_rows+=("${name#rehearsal/gcc/}") ;;
	esac
done
# M11-7: the breach rows, each "run image CPU oracle-fields" (the plain
# monitor only): the boundary-on images in both PMP modes, and their -off
# copies under QEMU's own tree (their expectations declare no boundary).
breach_runs=()
[ "$monitor" != riscv ] || breach_runs=(
	"breach-g0 breach-g0 $k3_cpu $oracle_k3"
	"breach-g1 breach-g1 $k3_cpu $oracle_k3"
	"breach-g0-smepmp breach-g0 $k3_cpu,smepmp=true $oracle_smepmp"
	"breach-g1-smepmp breach-g1 $k3_cpu,smepmp=true $oracle_smepmp"
	"breach-g0-off breach-g0-off $k3_cpu $oracle_k3"
	"breach-g1-off breach-g1-off $k3_cpu $oracle_k3"
	"breach-c breach-c $k3_cpu $oracle_k3"
	"breach-c-smepmp breach-c $k3_cpu,smepmp=true $oracle_smepmp"
	"breach-c-off breach-c-off $k3_cpu $oracle_k3")
# beryllium-cheri: the CHERI-aware monitor's firmware has its own pin, the
# firmware line of guest/cheri-pins.txt in this script's tree (S-01).
if [ "$monitor" = cheri ]; then
	[ -r "$firmware" ] ||
		{ printf 'firmware %s is not readable\n' "$firmware" >&2; exit 2; }
	cheri_pins=$(dirname -- "$here")/guest/cheri-pins.txt
	firmware_pin=$(sed -n 's/^firmware fw_dynamic\.bin sha256=\([0-9a-f]\{64\}\) bytes=[0-9]\{1,\}$/\1/p' \
		-- "$cheri_pins")
	[[ $firmware_pin =~ ^[0-9a-f]{64}$ ]] ||
		{ printf '%s pins no CHERI firmware (one firmware line)\n' "$cheri_pins" >&2; exit 2; }
	pin_source="guest/cheri-pins.txt's firmware pin"
	pin_label=firmware
else
	[ -r "$firmware" ] ||
		{ printf 'FIRMWARE_BIN %s is not readable\n' "$firmware" >&2; exit 2; }
	firmware_pin=$(sed -n 's/^MVP_PIN_FIRMWARE_BIN_SHA256=\([0-9a-f]\{64\}\)$/\1/p' -- "$lock")
	[ -n "$firmware_pin" ] ||
		{ printf '%s pins no firmware base binary (MVP_PIN_FIRMWARE_BIN_SHA256)\n' "$lock" >&2; exit 2; }
	pin_source="the lock's MVP_PIN_FIRMWARE_BIN_SHA256"
	pin_label=FIRMWARE_BIN
fi
# A firmware's bytes, its own pin, or the suite ends here (exit 2).
pinned_firmware() {
	local path=$1 pin=$2 source=$3 label=$4 digest

	digest=$(sha256sum -- "$path" | cut -d' ' -f1)
	[ "$digest" = "$pin" ] && return 0
	printf '%s %s has SHA-256 %s, not %s %s: refused\n' \
		"$label" "$path" "$digest" "$source" "$pin" >&2
	exit 2
}
pinned_base() {
	pinned_firmware "$firmware" "$firmware_pin" "$pin_source" "$pin_label"
}
pinned_base
case $max_attempts in
'' | *[!0-9]* | 0) printf 'BE_MVP_QEMU_ATTEMPTS must be a positive integer\n' >&2; exit 2 ;;
esac
wanted() {
	local name

	[ "${#selected[@]}" = 0 ] && return 0
	for name in "${selected[@]}"; do
		[ "$name" = "$1" ] && return 0
	done
	return 1
}
# The runs, each "label elf machine cpu machine-class pmp menvcfg mseccfg
# boundary firmware-role sbi expectation report measured", the expectation
# a file, the report one or "-", and the measured inputs KERNEL:DTB or "-".
runs=()
for toolchain in "${toolchains[@]}"; do
	for entry in "${scenarios[@]}"; do
		read -r name machine cpu machine_class pmp menvcfg mseccfg boundary \
			firmware_role sbi expect image <<<"$entry"
		[ "$boundary" != smepmp ] || [ "$toolchain" = gcc ] || continue
		wanted "$toolchain/$name" || continue
		runs+=("$toolchain/$name $(row_elf "$toolchain" '' "$image") $machine $cpu $machine_class $pmp $menvcfg $mseccfg $boundary $firmware_role $sbi $expect_dir/$expect.json - -")
	done
done
for toolchain in "${variant_toolchains[@]}"; do
	for name in "${variants[@]}"; do
		wanted "variant/$toolchain/$name" || continue
		runs+=("$toolchain/$name $build/variants/$toolchain/$name/be-mvp-boot.elf $k3_machine $k3_cpu $oracle_k3 base $firmware_sbi $expect_dir/$name.json - -")
	done
done
for toolchain in "${probe_toolchains[@]}"; do
	for name in "${probes[@]}"; do
		wanted "probe/$toolchain/$name" || continue
		runs+=("$toolchain/$name $build/probes/$toolchain/$name/be-mvp-boot.elf $k3_machine $k3_cpu $oracle_k3 base $firmware_sbi $expect_dir/$name.json - -")
	done
done
for toolchain in "${toolchains[@]}"; do
	for entry in "${te_poc_machines[@]}"; do
		read -r name machine cpu machine_class pmp menvcfg mseccfg boundary \
			copy <<<"$entry"
		[ "$boundary" != smepmp ] || [ "$toolchain" = gcc ] || continue
		wanted "te-poc/$toolchain/$name" || continue
		runs+=("$toolchain/te-poc-$name $(row_elf "$toolchain" te-poc "te-poc${copy#.}") $machine $cpu $machine_class $pmp $menvcfg $mseccfg $boundary base $firmware_sbi $te_poc_dir/expect/te-poc${copy#.}.json $te_poc_dir/authority-report.json -")
	done
done
for toolchain in "${variant_toolchains[@]}"; do
	for name in "${te_poc_variants[@]}"; do
		wanted "te-poc/$toolchain/$name" || continue
		runs+=("$toolchain/$name $build/variants/$toolchain/$name/be-mvp-boot.elf $k3_machine $k3_cpu $oracle_k3 base $firmware_sbi $te_poc_dir/expect/$name.json $te_poc_dir/authority-report.json -")
	done
	if [ -n "$cap_store_control" ] &&
		wanted "te-poc/$toolchain/$cap_store_control"; then
		runs+=("$toolchain/$cap_store_control $build/variants/$toolchain/cap-store/be-mvp-boot.elf $k3_machine $k3_cpu $oracle_k3 base $firmware_sbi $te_poc_dir/expect/$cap_store_control.json $te_poc_dir/authority-report.json -")
	fi
done
for toolchain in "${toolchains[@]}"; do
	for entry in "${te_poc_machines[@]}"; do
		read -r name machine cpu machine_class pmp menvcfg mseccfg boundary \
			copy <<<"$entry"
		[ "$boundary" != smepmp ] || [ "$toolchain" = gcc ] || continue
		wanted "anchor/$toolchain/$name" || continue
		runs+=("$toolchain/anchor-$name $(row_elf "$toolchain" anchor "anchor${copy#.}") $machine $cpu $machine_class $pmp $menvcfg $mseccfg $boundary base $firmware_sbi $anchor_dir/expect/anchor${copy#.}.json $anchor_dir/authority-report.json $measured")
	done
done
# M15-3d: io-service's machine is platform:ROW (boot()), its CPU the row's.
for toolchain in "${toolchains[@]}"; do
	for entry in "${io_rows[@]}"; do
		read -r name machine_class pmp menvcfg mseccfg boundary <<<"$entry"
		[ "$boundary" != smepmp ] || [ "$toolchain" = gcc ] || continue
		wanted "io-service/$toolchain/$name" || continue
		runs+=("$toolchain/io-service-$name $(row_elf "$toolchain" io-service io-service) platform:$name - $machine_class $pmp $menvcfg $mseccfg $boundary base $firmware_sbi $io_dir/expect/io-service.json $io_dir/authority-report.json -")
	done
done
# M16: remap's rows, te-poc's machines that run its own image (k3-like, and
# k3-like-smepmp with GCC), where the build made its expectation.
for toolchain in "${toolchains[@]}"; do
	for entry in "${te_poc_machines[@]}"; do
		read -r name machine cpu machine_class pmp menvcfg mseccfg boundary \
			copy <<<"$entry"
		[ "$copy" = . ] && [ -e "$remap_dir/expect/remap.json" ] || continue
		[ "$boundary" != smepmp ] || [ "$toolchain" = gcc ] || continue
		wanted "remap/$toolchain/$name" || continue
		runs+=("$toolchain/remap-$name $(row_elf "$toolchain" remap remap) $machine $cpu $machine_class $pmp $menvcfg $mseccfg $boundary base $firmware_sbi $remap_dir/expect/remap.json $remap_dir/authority-report.json -")
	done
done
# M18-3b: restart's runs, as anchor's: te-poc's rows, its own image or its
# off copy, where the build made its expectation.
for toolchain in "${toolchains[@]}"; do
	for entry in "${te_poc_machines[@]}"; do
		read -r name machine cpu machine_class pmp menvcfg mseccfg boundary \
			copy <<<"$entry"
		[ -e "$restart_dir/expect/restart${copy#.}.json" ] || continue
		[ "$boundary" != smepmp ] || [ "$toolchain" = gcc ] || continue
		wanted "restart/$toolchain/$name" || continue
		runs+=("$toolchain/restart-$name $(row_elf "$toolchain" restart "restart${copy#.}") $machine $cpu $machine_class $pmp $menvcfg $mseccfg $boundary base $firmware_sbi $restart_dir/expect/restart${copy#.}.json $restart_dir/authority-report.json -")
	done
done
# M15-3f: NAME-smepmp, a hooked test's Smepmp run (tests.json's smepmp):
# its image on k3-like-smepmp, under io-service's Smepmp tree.
for name in "${io_test_rows[@]}"; do
	test_row=${name%-smepmp} test_platform=k3-like test_class=$oracle_k3
	[ "$test_row" = "$name" ] ||
		test_platform=k3-like-smepmp test_class=$oracle_smepmp
	runs+=("gcc/$name $build/gcc/io-tests/$test_row/be-mvp-boot.elf platform:$test_platform - $test_class base $firmware_sbi $io_dir/tests/$test_row/expect/$test_row.json $io_dir/authority-report.json -")
done
# M16-3d: remap's test rows, each on te-poc's k3-like row, as remap's own
# runs are; NAME-smepmp, its image on k3-like-smepmp.
for name in "${remap_test_rows[@]}"; do
	test_row=${name%-smepmp} test_cpu="$k3_cpu $oracle_k3"
	[ "$test_row" = "$name" ] ||
		test_cpu="$k3_cpu,smepmp=true $oracle_smepmp"
	runs+=("gcc/$name $build/gcc/remap-tests/$test_row/be-mvp-boot.elf $k3_machine $test_cpu base $firmware_sbi $remap_dir/tests/$test_row/expect/$test_row.json $remap_dir/authority-report.json -")
done
# M18-3b: restart's test rows, each on te-poc's k3-like row; NAME-smepmp,
# NAME-rva23, and NAME-plic, its image on that te-poc row.
for name in "${restart_test_rows[@]}"; do
	case $name in
	*-smepmp) test_row=${name%-smepmp} want=k3-like-smepmp ;;
	*-rva23 | *-plic) test_row=${name%-*} want=${name##*-} ;;
	*) test_row=$name want=k3-like ;;
	esac
	for entry in "${te_poc_machines[@]}"; do
		read -r machine_name machine cpu machine_class pmp menvcfg mseccfg \
			boundary copy <<<"$entry"
		[ "$machine_name" != "$want" ] ||
			runs+=("gcc/$name $build/gcc/restart-tests/$test_row/be-mvp-boot.elf $machine $cpu $machine_class $pmp $menvcfg $mseccfg $boundary base $firmware_sbi $restart_dir/tests/$test_row/expect/$test_row.json $restart_dir/tests/$test_row/authority-report.json -")
	done
done
# Item 191: anchor's test rows, each on te-poc's k3-like row.
for name in "${anchor_test_rows[@]}"; do
	for entry in "${te_poc_machines[@]}"; do
		read -r machine_name machine cpu machine_class pmp menvcfg mseccfg \
			boundary copy <<<"$entry"
		[ "$machine_name" != k3-like ] ||
			runs+=("gcc/$name $build/gcc/anchor-tests/$name/be-mvp-boot.elf $machine $cpu $machine_class $pmp $menvcfg $mseccfg $boundary base $firmware_sbi $anchor_dir/tests/$name/expect/$name.json $anchor_dir/tests/$name/authority-report.json -")
	done
done
for toolchain in "${variant_toolchains[@]}"; do
	for name in "${anchor_variants[@]}"; do
		wanted "anchor/$toolchain/$name" || continue
		runs+=("$toolchain/$name $build/variants/$toolchain/$name/be-mvp-boot.elf $k3_machine $k3_cpu $oracle_k3 base $firmware_sbi $anchor_dir/expect/$name.json $anchor_dir/authority-report.json $measured")
	done
	for entry in "${negative_runs[@]}"; do
		read -r name role <<<"$entry"
		wanted "variant/$toolchain/$name" || continue
		runs+=("$toolchain/$name $(row_elf "$toolchain" '' two-guests) $k3_machine $k3_cpu $oracle_k3 $role $firmware_sbi $expect_dir/$name.json - -")
	done
	for entry in "${breach_runs[@]}"; do
		read -r name image cpu machine_class pmp menvcfg mseccfg boundary \
			<<<"$entry"
		wanted "anchor/$toolchain/$name" || continue
		runs+=("$toolchain/$name $build/variants/$toolchain/$image/be-mvp-boot.elf $k3_machine $cpu $machine_class $pmp $menvcfg $mseccfg $boundary base $firmware_sbi $anchor_dir/expect/$image.json $anchor_dir/authority-report.json $measured")
	done
done
# M11-B (planning/mvp-m11-board-addendum.md, B-2): the halt-only reset
# device's rows, each "run image firmware-role", the plain monitor's and
# GCC's alone, where check made their expectations (mvp/k3/firmware.mk).
k3_firmware=$build/k3/check/firmware
k3_runs=()
[ "$monitor" != riscv ] || [ ! -e "$k3_firmware/rows/expect/k3-halt.json" ] ||
	k3_runs=("k3-halt two-guests board" "k3-reset-absent two-guests base"
		"k3-halt-fallback two-guests-off board"
		"k3-first two-guests-off first" "k3-second two-guests second")
for entry in "${k3_runs[@]}"; do
	read -r name image role <<<"$entry"
	wanted "variant/gcc/$name" || continue
	runs+=("gcc/$name $(row_elf gcc '' "$image") $k3_machine $k3_cpu $oracle_k3 $role $firmware_sbi $k3_firmware/rows/expect/$name.json - -")
done
# M11-B (B-10): the board's two hostile-monitor images, GCC's, on anchor's
# rows, where check made their expectations (mvp/k3/breach.mk); each run's
# banner is then compared with the backend's root regions (below).
k3_breach=$build/k3/check/breach
k3_banners=()
for name in k3-breach-g1 k3-breach-c; do
	[[ $monitor = riscv && -e $k3_breach/expect/$name.json ]] || continue
	wanted "anchor/gcc/$name" || continue
	runs+=("gcc/$name $k3_breach/gcc/$name/be-mvp-boot.elf $k3_machine $k3_cpu $oracle_k3 base $firmware_sbi $k3_breach/expect/$name.json $anchor_dir/authority-report.json $measured")
	k3_banners+=("$name")
done
# B-10: the rehearsal's rows, each by its line of rows.txt.
k3_rehearsal=$build/k3/rehearsal
declare -A rehearsal_reference=()
for name in "${rehearsal_rows[@]}"; do
	row=$(awk -v name="$name" '$1 == name && NF == 5' \
		"$k3_rehearsal/rows.txt" 2>/dev/null) || true
	[[ $name =~ ^[a-z0-9][a-z0-9-]*$ && -n $row && $row != *$'\n'* ]] ||
		{ printf 'no rehearsal row %s in %s\n' "$name" "$k3_rehearsal/rows.txt" >&2; exit 2; }
	read -r _ boot reference report inputs <<<"$row"
	rehearsal_reference[$name]=$reference
	runs+=("gcc/$name $boot $k3_machine $k3_cpu $oracle_k3 form-$name $firmware_sbi $k3_rehearsal/expect/$name.json $report $inputs")
done
earlier_firmware=${BE_MVP_EARLIER_FIRMWARE:-}
needs_earlier=0
needs_no_boundary=0
# Each board role's directory: check's, or the rehearsal's (B-10).
declare -A board_roles=() board_pin=() role_root=()
for entry in "${runs[@]}"; do
	read -r _ _ _ _ _ _ _ _ _ firmware_role _ _ _ _ <<<"$entry"
	case $firmware_role in
	base) ;;
	earlier) needs_earlier=1 ;;
	no-boundary) needs_no_boundary=1 ;;
	board | first | second)
		board_roles[$firmware_role]=1
		role_root[$firmware_role]=$k3_firmware
		;;
	form-*)
		board_roles[$firmware_role]=1
		role_root[$firmware_role]=$k3_rehearsal/firmware
		;;
	*) printf 'unknown firmware role %s\n' "$firmware_role" >&2; exit 2 ;;
	esac
done
if [ "$needs_no_boundary" = 1 ]; then
	[ -n "$no_boundary_firmware" ] ||
		{ printf 'boundary-absent requires BE_MVP_NO_BOUNDARY_FIRMWARE\n' >&2; exit 2; }
	[ -r "$no_boundary_firmware" ] ||
		{ printf 'BE_MVP_NO_BOUNDARY_FIRMWARE %s is not readable\n' "$no_boundary_firmware" >&2; exit 2; }
	no_boundary_pin=$(sed -n 's/^MVP_PIN_FIRMWARE_NO_BOUNDARY_BIN_SHA256=\([0-9a-f]\{64\}\)$/\1/p' -- "$lock")
	[ -n "$no_boundary_pin" ] ||
		{ printf '%s pins no firmware without the boundary extension (MVP_PIN_FIRMWARE_NO_BOUNDARY_BIN_SHA256)\n' "$lock" >&2; exit 2; }
	pinned_firmware "$no_boundary_firmware" "$no_boundary_pin" \
		"the lock's MVP_PIN_FIRMWARE_NO_BOUNDARY_BIN_SHA256" \
		BE_MVP_NO_BOUNDARY_FIRMWARE
fi
board_pins=$(dirname -- "$here")/k3/firmware-pins.txt
for role in "${!board_roles[@]}"; do
	[ -r "${role_root[$role]}/$role/fw_dynamic.bin" ] ||
		{ printf 'the board firmware %s is not readable\n' "${role_root[$role]}/$role/fw_dynamic.bin" >&2; exit 2; }
	board_pin[$role]=$(sed -n "s/^firmware $role sha256=\\([0-9a-f]\\{64\\}\\) bytes=[1-9][0-9]*\$/\\1/p" \
		-- "$board_pins")
	[[ ${board_pin[$role]} =~ ^[0-9a-f]{64}$ ]] ||
		{ printf '%s pins no %s firmware (one firmware %s line)\n' "$board_pins" "$role" "$role" >&2; exit 2; }
	pinned_firmware "${role_root[$role]}/$role/fw_dynamic.bin" "${board_pin[$role]}" \
		"k3/firmware-pins.txt's firmware $role pin" BOARD_FIRMWARE
done
if [ "$needs_earlier" = 1 ]; then
	[ "$monitor" = riscv ] ||
		{ printf 'the CHERI-aware monitor has no firmware-version run\n' >&2; exit 2; }
	[ -n "$earlier_firmware" ] ||
		{ printf 'firmware-version requires BE_MVP_EARLIER_FIRMWARE\n' >&2; exit 2; }
	[ -r "$earlier_firmware" ] ||
		{ printf 'BE_MVP_EARLIER_FIRMWARE %s is not readable\n' "$earlier_firmware" >&2; exit 2; }
	earlier_pin=$(sed -n 's/^MVP_PIN_OPENSBI_BIN_SHA256=\([0-9a-f]\{64\}\)$/\1/p' -- "$lock")
	[ -n "$earlier_pin" ] ||
		{ printf '%s pins no earlier firmware binary (MVP_PIN_OPENSBI_BIN_SHA256)\n' "$lock" >&2; exit 2; }
	pinned_firmware "$earlier_firmware" "$earlier_pin" \
		"the lock's MVP_PIN_OPENSBI_BIN_SHA256" BE_MVP_EARLIER_FIRMWARE
fi
# M11-7: a run's paired image when its expectation declares the boundary,
# else -; and one field of an expectation.
boundary_pair() {
	"$python" -I -B -c 'import json, sys
boundary = json.load(open(sys.argv[1])).get("boundary")
print(boundary["pair"] if isinstance(boundary, dict) else "-")' "$1"
}
expect_field() {
	"$python" -I -B -c 'import json, sys
print(json.load(open(sys.argv[1]))[sys.argv[2]])' "$1" "$2"
}
# M11-7: one field of an expectation's boundary section, or -.
boundary_field() {
	"$python" -I -B -c 'import json, sys
boundary = json.load(open(sys.argv[1])).get("boundary") or {}
print(boundary.get(sys.argv[2], "-"))' "$1" "$2"
}
# M11-7: whether a run's expectation is a breach image's (its "breach"
# section): yes or no.
breach_image() {
	"$python" -I -B -c 'import json, sys
print("yes" if "breach" in json.load(open(sys.argv[1])) else "no")' "$1"
}
# M11-B: whether a run's expectation has the halt mark of a boundary-off run
# whose firmware halts: yes or no.
halt_mark() {
	"$python" -I -B -c 'import json, sys
print("yes" if "halt" in json.load(open(sys.argv[1])) else "no")' "$1"
}
missing=()
for entry in "${runs[@]}"; do
	read -r label elf _ _ _ _ _ _ boundary _ _ expect report inputs <<<"$entry"
	[ -r "$elf" ] || missing+=("$elf")
	[ -r "$expect" ] || missing+=("$expect")
	if [ -r "$expect" ] && [ "$(boundary_pair "$expect")" != - ]; then
		[ "$boundary" != off ] ||
			{ printf '%s declares the boundary, but its row %s has no PMP mode\n' "$expect" "$label" >&2; exit 2; }
		[ -r "$firmware_elf" ] || missing+=("$firmware_elf")
		[ -x "$nm_tool" ] || missing+=("the lock's nm ($lock)")
		negative=$(boundary_field "$expect" refusal)
		if [ "$negative" != - ]; then
			negative=$build/partition/two-guests/negatives/$(boundary_field "$expect" negative)
			[ -r "$negative/record.json" ] || missing+=("$negative/record.json")
		fi
	fi
	[[ $entry != *" no-boundary "* ]] ||
		[ -r "${no_boundary_firmware%.bin}.elf" ] ||
		missing+=("${no_boundary_firmware%.bin}.elf")
	read -r _ _ _ _ _ _ _ _ _ role _ <<<"$entry"
	[ -z "${board_roles[$role]:-}" ] ||
		[ -r "${role_root[$role]}/$role/fw_dynamic.elf" ] ||
		missing+=("${role_root[$role]}/$role/fw_dynamic.elf")
	case $expect in
	"$build"/k3/check/*)
		[ -r "$build/k3/check/references/${label%%/*}/${label#*/}.json" ] ||
			missing+=("$build/k3/check/references/${label%%/*}/${label#*/}.json")
		;;
	"$k3_rehearsal"/expect/*)
		[ -r "${rehearsal_reference[${label#*/}]}" ] ||
			missing+=("${rehearsal_reference[${label#*/}]}")
		[ -r "${elf%.elf}.img" ] || missing+=("${elf%.elf}.img")
		;;
	esac
	if [ -r "$expect" ] && [ "$(breach_image "$expect")" = yes ]; then
		[ -r "${elf%/*}/breach-plan.json" ] ||
			missing+=("${elf%/*}/breach-plan.json")
		[ -r "${elf%/*}/breach-words.json" ] ||
			missing+=("${elf%/*}/breach-words.json")
	fi
	[ "$report" = - ] || [ -r "$report" ] || missing+=("$report")
	[[ $entry != *" platform:"* ]] ||
		[ -r "$platform_dir/io-service.json" ] ||
		missing+=("$platform_dir/io-service.json")
	[ "$inputs" = - ] || [ -r "${inputs%%:*}" ] || missing+=("${inputs%%:*}")
	[ "$inputs" = - ] || [ -r "${inputs#*:}" ] || missing+=("${inputs#*:}")
done
if [ "${#missing[@]}" != 0 ]; then
	printf 'not readable: %s\n' "${missing[@]}" >&2
	exit 2
fi
rm -rf -- "$output"
mkdir -p -- "$output"
summary=$output/summary.txt
attempts_file=$output/attempts.tsv
: >"$summary"
# beryllium-cheri: the CPU addition, for the record.
[ -z "$cheri_cpu" ] ||
	printf 'BE_MVP_QEMU_CHERI_CPU: %s\n' "$cheri_cpu" | tee -a -- "$summary"
# A slow console's rate and the raised limit, for the record.
[ -z "$console_ticks" ] ||
	printf 'BE_MVP_QEMU_CONSOLE: ticks_per_byte=%s timebase_hz=10000000 timeout=%s (a slow console: no run of record)\n' \
		"$console_ticks" "$timeout_seconds" | tee -a -- "$summary"
printf 'toolchain\trun\tattempt\tboot_hart\tqemu_exit\tverdict\tcapture_sha256\telf\telf_sha256\tboundary\tpmp_mode\tdtb_sha256\tcontrol_hart%s\n' \
	"$console_head" >"$attempts_file"

# Check and select the firmware for one run immediately before QEMU starts.
pinned_role() {
	case $1 in
	base)
		pinned_base
		run_firmware=$firmware
		run_firmware_elf=$firmware_elf
		;;
	earlier)
		pinned_firmware "$earlier_firmware" "$earlier_pin" \
			"the lock's MVP_PIN_OPENSBI_BIN_SHA256" \
			BE_MVP_EARLIER_FIRMWARE
		run_firmware=$earlier_firmware
		run_firmware_elf=-
		;;
	no-boundary)
		pinned_firmware "$no_boundary_firmware" "$no_boundary_pin" \
			"the lock's MVP_PIN_FIRMWARE_NO_BOUNDARY_BIN_SHA256" \
			BE_MVP_NO_BOUNDARY_FIRMWARE
		run_firmware=$no_boundary_firmware
		run_firmware_elf=${no_boundary_firmware%.bin}.elf
		;;
	board | first | second | form-*)
		pinned_firmware "${role_root[$1]}/$1/fw_dynamic.bin" "${board_pin[$1]}" \
			"k3/firmware-pins.txt's firmware $1 pin" BOARD_FIRMWARE
		run_firmware=${role_root[$1]}/$1/fw_dynamic.bin
		run_firmware_elf=${role_root[$1]}/$1/fw_dynamic.elf
		;;
	*)
		printf 'unknown firmware role %s\n' "$1" >&2
		exit 2
		;;
	esac
}

# M15-3d: io-service's machine for ROW into platform_args: tools/
# gen-platform.py argv's tokens, one a line, each of the declaration's forms
# (-cpu, -machine, -smp 8, -m 8G, -drive, -device, in that order, and no
# other option), its disk a new 1 MiB raw file beside STEM's capture (a test
# row of the raw form: tests/check-io.py disk writes its blocks). M15-3f:
# the run's declaration, io_machine's (NC-17's rows: io-service-edu, whose
# second -device is the edu function).
platform_argv() {
	local stem=$1 row=$2 disk text index=0
	local declaration=${io_machine:-io-service}
	local forms=(-cpu - -machine - -smp 8 -m 8G -drive - -device -)

	[ "$declaration" != io-service-edu ] || forms+=(-device -)
	case $stem in
	/*) disk=$stem.drive.img ;;
	*) disk=$PWD/$stem.drive.img ;;
	esac
	(umask 077 && set -o noclobber && : >"$disk") || return 1
	truncate -s 1M -- "$disk" || return 1
	# M15-3f: a test row of the raw form, its disk's blocks first.
	if [ -n "${io_row+set}" ] && [ "${#io_row[@]}" != 0 ]; then
		"$python" -I -B "$io_checker" disk "${io_row[@]}" \
			--disk "$disk" || return 1
	fi
	text=$("$python" -I -B "$gen_platform" argv \
		--machine "$platform_dir/$declaration.json" \
		--table "$platform_dir/qemu-virt.json" --row "$row" \
		--disk "$disk") || return 1
	mapfile -t platform_args <<<"$text"
	[ "${#platform_args[@]}" = "${#forms[@]}" ] || return 1
	for text in "${platform_args[@]}"; do
		if [ "${forms[index]}" = - ]; then
			[[ $text =~ ^[A-Za-z0-9_.][A-Za-z0-9_.,=:/+-]*$ ]] || return 1
		else
			[ "$text" = "${forms[index]}" ] || return 1
		fi
		index=$((index + 1))
	done
}

# One QEMU boot into STEM.console.log; its exit status in STEM.exit.txt.
boot() {
	local stem=$1 elf=$2 machine=$3 cpu=$4 firmware_role=$5 machine_class=$6
	local pmp=$7 menvcfg=$8 mseccfg=$9 boundary=${10} dtb=${11:--}
	local words=${12:--} halt=${13:--}
	local console=$stem.console.log
	local boundary_arg=() tree_arg=() halt_arg=() platform_arg=()
	local qemu_machine=(-machine "$machine" -cpu "$cpu" -smp 8 -m 8G)
	local qemu_pid deadline terminal_at status

	pinned_role "$firmware_role"
	: >"$console"
	if [ "$monitor" = cheri ]; then
		"$qemu" -machine "$machine" -cpu "$cpu" \
			-smp 8 -m 8G -bios "$run_firmware" \
			-kernel "$elf" -display none -serial "file:$console" \
			-monitor none -no-reboot </dev/null >"$stem.qemu.txt" 2>&1 &
		qemu_pid=$!
		deadline=$((SECONDS + timeout_seconds))
		terminal_at=
		while kill -0 "$qemu_pid" 2>/dev/null; do
			if [ -z "$terminal_at" ] &&
				grep -aqE "$terminal_regex" -- "$console"; then
				terminal_at=$SECONDS
			fi
			if [ -n "$terminal_at" ] &&
				[ $((SECONDS - terminal_at)) -ge "$grace_seconds" ]; then
				break
			fi
			if [ "$SECONDS" -ge "$deadline" ]; then
				break
			fi
			sleep 0.2
		done
		if kill -0 "$qemu_pid" 2>/dev/null; then
			kill "$qemu_pid" 2>/dev/null || true
			wait "$qemu_pid" 2>/dev/null || true
			status=killed
		else
			set +e
			wait "$qemu_pid"
			status=$?
			set -e
		fi
		printf '%s\n' "$status" >"$stem.exit.txt"
		"$python" -I -B "$oracle" not-attached "$stem.oracle.json"
		return
	fi
	case $boundary in
	plain | smepmp)
		# M11-7: a boundary-on run, its tree, its PMP mode, the
		# firmware's commit records, and its declared words.
		boundary_arg=(--boundary-on --pmp-mode "$boundary"
			--record-table "$run_firmware_elf" --nm "$nm_tool"
			--words "$stem.words.json")
		[ "$dtb" = - ] || tree_arg=(-dtb "$dtb")
		;;
	off)
		# M11-7: a breach image's -off run reads its breach words.
		[ "$words" = - ] || boundary_arg=(--words "$words")
		;;
	*) printf 'oracle boundary declaration %s is not off, plain, or smepmp\n' "$boundary" >&2; return 2 ;;
	esac
	case $machine in
	platform:*)
		platform_argv "$stem" "${machine#platform:}" ||
			{ printf 'the declaration gives no machine for %s\n' "${machine#platform:}" >&2; return 2; }
		qemu_machine=("${platform_args[@]}")
		platform_arg=(--platform "${io_machine:-io-service}")
		;;
	esac
	case $halt in
	-) ;;
	halt) halt_arg=(--halt-line "$halt_line" --halt-settle "$halt_settle") ;;
	absent) halt_arg=(--halt-line "$returned_line" --halt-settle "$halt_settle") ;;
	monitor) halt_arg=(--halt-line "$monitor_line" --halt-settle "$halt_settle") ;;
	*) printf 'the halt %s is not halt, absent, or monitor\n' "$halt" >&2; return 2 ;;
	esac
	console_boot "$stem" "$console"
	"$python" -I -B "$oracle" run --record "$stem.oracle.json" \
		--exit-file "$stem.exit.txt" --qemu-output "$stem.qemu.txt" \
		--terminal-file "$console" --terminal-regex "$terminal_regex" \
		--timeout "$timeout_seconds" --grace "$grace_seconds" --harts 8 \
		--machine-class "$machine_class" "${boundary_arg[@]}" \
		"${halt_arg[@]}" "${platform_arg[@]}" \
		--pmp "$pmp" --menvcfg "$menvcfg" --mseccfg "$mseccfg" \
		--ram-base 0x80000000 --ram-size 0x200000000 \
		--elf-word "boot-entry=$elf" -- \
		"${console_launch[@]}" "$qemu" "${qemu_machine[@]}" \
		-bios "$run_firmware" -kernel "$elf" "${tree_arg[@]}" \
		-display none "${console_serial[@]}" -no-reboot || true
}

# One run: attempts until one completes (PASS, or another verdict that
# ends it), or every attempt is refused. Its summary line names the
# attempts, the refused attempts, and each attempt's boot hart.
run() {
	local label=$1 elf=$2 machine=$3 cpu=$4 machine_class=$5 pmp=$6
	local menvcfg=$7 mseccfg=$8 boundary=$9 firmware_role=${10} sbi=${11}
	local expect=${12} report=${13} inputs=${14}
	local toolchain=${label%%/*} name=${label#*/}
	local attempt=0 refusals=0 unmet=0 margins=0 harts='' verdict=none status stem
	local hart sha check elf_sha reported=() addition=$cheri_cpu
	local oracle_verdict oracle_detail oracle_failure=''
	local pair mode=off dtb=- tables=- record=- authority=- dtb_sha=-
	local negative control=- halt=- no_reset
	local scenario_name limit=$max_attempts refused_limit=$max_attempts
	local boundary_verdict
	local boundary_failure='' breach=no plan=- breach_words=- extra=()
	local breach_verdict breach_failure='' boot_dtb=- halt_verdict
	local halt_failure='' io=no io_verdict io_failure='' words_extra off_words
	local io_row=() io_sources=() io_machine=io-service io_name=-
	local remap=no remap_status remap_failure='' remap_verdict='' remap_row=()
	local remap_name class restart=no restart_status restart_failure=''
	local restart_row=() restart_name restart_verdict='' margin_paths line
	local mgmt=no mgmt_status mgmt_failure='' mgmt_row=() mgmt_name

	[ "$report" = - ] || reported=(--report "$report")
	[ "$inputs" = - ] ||
		reported+=(--kernel "${inputs%%:*}" --dtb "${inputs#*:}")
	# M11-B: a board row's reference, and its boot image beside its ELF;
	# M15-3f: an io-service test row's, its tests' words, rules, and
	# sources.
	case $expect in
	"$build"/k3/check/*)
		reported+=(--reference "$build/k3/check/references/$toolchain/$name.json"
			--image "${elf%.elf}.img")
		;;
	"$k3_rehearsal"/expect/*)
		# B-10: a rehearsal row's reference, its image's own.
		reported+=(--reference "${rehearsal_reference[$name]}"
			--image "${elf%.elf}.img")
		;;
	"$io_dir"/tests/*)
		# The row, its expectation's name (a Smepmp run's too).
		io_name=${expect##*/} io_name=${io_name%.json}
		reported+=(--reference "$build/io-tests/references/$toolchain/$io_name.json"
			--image "${elf%.elf}.img")
		io_row=(--test-header "$(dirname -- "$here")/src/mvp-io-test.h"
			--tests "$(dirname -- "$here")/scenarios/io-service/tests.json"
			--row "$io_name")
		# The row's machine (NC-17's rows: io-service-edu).
		io_machine=$("$python" -I -B "$io_checker" machine \
			--tests "$(dirname -- "$here")/scenarios/io-service/tests.json" \
			--row "$io_name") || io_machine=none
		;;
	"$remap_dir"/tests/*)
		# M16-3d: a remap test row's references, its first run class's
		# and each further one's, and its row, its expectation's name (a
		# Smepmp run's too).
		remap_name=${expect##*/} remap_name=${remap_name%.json}
		reported+=(--reference "$build/remap-tests/references/$toolchain/$remap_name.json")
		for class in $(further_classes "$expect"); do
			reported+=(--reference "$build/remap-tests/references/$toolchain/$class/$remap_name.json")
		done
		reported+=(--image "${elf%.elf}.img")
		remap_row=(--tests "$(dirname -- "$here")/scenarios/remap/tests.json"
			--row "$remap_name")
		;;
	"$restart_dir"/tests/*)
		# M18-3b: a restart test row's reference and its row, its
		# expectation's name (a further machine's run's too), with the
		# Image and VS domain 1's tree that its window and its copy
		# compare, and the monitor's ELF beside the boot ELF, whose
		# trap vector a start row's dump holds.
		restart_name=${expect##*/} restart_name=${restart_name%.json}
		reported+=(--reference "$build/restart-tests/references/$toolchain/$restart_name.json"
			--image "${elf%.elf}.img")
		restart_row=(--tests "$(dirname -- "$here")/scenarios/restart/tests.json"
			--row "$restart_name" --kernel "$build/guest/Image"
			--dtb1 "$restart_dir/tests/$restart_name/mvp-guest-g1.dtb"
			--elf "${elf%/*}/be-mvp.elf")
		;;
	"$anchor_dir"/tests/*)
		# Item 191: an anchor test row's reference and its row, its
		# expectation's name.
		mgmt_name=${expect##*/} mgmt_name=${mgmt_name%.json} mgmt=yes
		reported+=(--reference "$build/anchor-tests/references/$toolchain/$mgmt_name.json"
			--image "${elf%.elf}.img")
		mgmt_row=(--row "$mgmt_name")
		;;
	esac
	# beryllium-cheri: the control runs cap-store's image without the CPU
	# addition, and its checker reads that image (--image) for the log.
	if [ "$name" = cap-store-control ]; then
		addition=
		reported+=(--image "${elf%.elf}.img")
		printf 'BE_MVP_QEMU_CHERI_CPU[%s/%s]: none (B4, the control)\n' \
			"$toolchain" "$name" | tee -a -- "$summary"
	fi
	elf_sha=$(sha256sum -- "$elf" | cut -d' ' -f1)
	# M11-7: a boundary-on run (its expectation declares the boundary) on
	# the row's PMP mode, under its pair's tree, which the gate admits by
	# the partition checker's record; one attempt, but for an UNMET one
	# (again()).
	pair=$(boundary_pair "$expect")
	if [ "$pair" != - ]; then
		mode=$boundary refused_limit=1
		# M11-8: the tree's step, as the expectation declares it.
		control=$(boundary_field "$expect" control_hart)
		# M11-B: whether its machine halts, and how.
		halt=$(boundary_field "$expect" reset)
		scenario_name=$(expect_field "$expect" scenario)
		dtb=$build/partition/$scenario_name/$pair/$mode/$pair.dtb
		tables=$build/partition/$scenario_name/$pair/$mode/$pair-pmp.json
		record=$build/records/partition/$mode/$toolchain/$scenario_name/$pair.json
		# A boundary negative whose tree the checker refuses runs under
		# that tree, admitted only by its own record (A-9).
		if [ "$(boundary_field "$expect" refusal)" != - ]; then
			negative=$build/partition/$scenario_name/negatives/$(boundary_field "$expect" negative)
			dtb=$negative/${negative##*/}.dtb
			tables=$negative/${negative##*/}-pmp.json
			record=$negative/record.json
		fi
		# M11-B: the tree without reset devices of the run's firmware role
		# (base's, a board role's, or a rehearsal role's).
		if [ "$halt" != - ]; then
			no_reset=${role_root[$firmware_role]:-$k3_firmware}/no-reset/$firmware_role
			dtb=$no_reset/$pair.dtb
			tables=$no_reset/$pair-pmp.json
			record=$no_reset/record.json
		fi
		authority=$build/gen/partition/$scenario_name/authority-report.json
		# M15-3f: a test row's widened tree's own.
		[ ! -e "$build/gen/partition/io-tests/$pair/authority-report.json" ] ||
			authority=$build/gen/partition/io-tests/$pair/authority-report.json
		if ! check=$("$python" -I -B "$boundary_checker" gate \
			--expect "$expect" --record "$record" --dtb "$dtb" \
			--tables "$tables" 2>&1); then
			printf 'BE_MVP_QEMU[%s/%s]: FAIL attempts=0 refused=0 boot_harts= qemu_exit=- (%s)\n' \
				"$toolchain" "$name" "$check" | tee -a -- "$summary"
			run_attempts=0
			run_refusals=0
			return 1
		fi
		dtb_sha=$(sha256sum -- "$dtb" | cut -d' ' -f1)
		# M11-B: a firmware with its tree built in replaces QEMU's own.
		boot_dtb=$dtb
		[ "$(boundary_field "$expect" tree)" != built-in ] || boot_dtb=-
	elif [ "$(halt_mark "$expect")" = yes ]; then
		halt=monitor
	fi
	# M15-3f: an io-service run's reads and judge (tests/check-io.py).
	case $machine in platform:*) io=yes ;; esac
	# M16: a remap run's reads and judge (tests/check-remap.py), its own
	# or a test row's.
	case $expect in "$remap_dir"/expect/* | "$remap_dir"/tests/*) remap=yes ;; esac
	# M18-3b: a restart run's reads and judge (tests/check-restart.py), its
	# own or a test row's.
	case $expect in "$restart_dir"/expect/* | "$restart_dir"/tests/*) restart=yes ;; esac
	# B-10: a rehearsal row's, by its scenario.
	case $expect:${scenario_name:-} in
	"$k3_rehearsal"/expect/*:remap) remap=yes ;;
	"$k3_rehearsal"/expect/*:restart) restart=yes ;;
	esac
	# M11-7: a breach image's plan and words, beside its ELF.
	breach=$(breach_image "$expect")
	if [ "$breach" = yes ]; then
		plan=${elf%/*}/breach-plan.json
		breach_words=${elf%/*}/breach-words.json
		extra=(--extra "$breach_words")
	fi
	while [ "$attempt" -lt "$limit" ]; do
		attempt=$((attempt + 1))
		oracle_failure=
		boundary_failure=
		breach_failure=
		halt_failure=
		io_failure=
		remap_failure=
		restart_failure=
		restart_verdict=
		mgmt_failure=
		stem=$output/$toolchain-$name.$attempt
		# M15-3f: an io-service run's reads join a breach image's words,
		# after them, in one words file; a boundary-off run's oracle
		# reads the breach image's own words, or that merged file.
		words_extra=("${extra[@]}")
		off_words=$breach_words
		if [ "$io" = yes ]; then
			"$python" -I -B "$io_checker" words "${io_inputs[@]}" \
				--description "$platform_dir/$io_machine.description.json" \
				"${io_row[@]}" --out "$stem.io-words.json"
			words_extra+=(--extra "$stem.io-words.json")
			[ "$mode" != off ] || off_words=$stem.words.json
		fi
		# M16: a remap run's reads (tests/check-remap.py words) join them
		# in the same way, in the same file; a test row's by its row.
		if [ "$remap" = yes ]; then
			"$python" -I -B "$remap_checker" words "${remap_inputs[@]}" \
				--expect "$expect" "${remap_row[@]}" \
				--out "$stem.remap-words.json"
			words_extra+=(--extra "$stem.remap-words.json")
			[ "$mode" != off ] || off_words=$stem.words.json
		fi
		# M18-3b: a restart run's reads likewise (tests/check-restart.py
		# words): a test row's, by its row.
		if [ "$restart" = yes ]; then
			"$python" -I -B "$restart_checker" words "${restart_inputs[@]}" \
				--expect "$expect" "${restart_row[@]}" \
				--out "$stem.restart-words.json"
			words_extra+=(--extra "$stem.restart-words.json")
			[ "$mode" != off ] || off_words=$stem.words.json
		fi
		if [ "$mode" != off ]; then
			"$python" -I -B "$boundary_checker" words \
				--expect "$expect" --layout "$layout_header" \
				--boundary-header "$boundary_header" \
				"${words_extra[@]}" --out "$stem.words.json"
		elif [ "$io" = yes ] || [ "$remap" = yes ] ||
			[ "$restart" = yes ]; then
			"$python" -I -B "$boundary_checker" words \
				"${words_extra[@]}" --out "$stem.words.json"
		fi
		if [ "${#io_row[@]}" != 0 ]; then
			sha256sum -- "$firmware" "$elf" "${elf%.elf}.img" \
				"$io_dir/tests/$io_name"/mvp-guest-g[01].dtb \
				>"$stem.sources.txt"
			io_sources=(--sources "$stem.sources.txt")
		fi
		boot "$stem" "$elf" "$machine" "$cpu${addition:+,$addition}" \
			"$firmware_role" \
			"$machine_class" "$pmp" "$menvcfg" "$mseccfg" "$mode" "$boot_dtb" \
			"$([ "$mode" = off ] && echo "$off_words" || echo -)" \
			"$halt"
		status=$(cat -- "$stem.exit.txt")
		set +e
		"$python" -B "$checker" "$stem.console.log" \
			--expect "$expect" --mode direct "${reported[@]}" \
			"${checked[@]}" --build-root "$build" \
			--sbi-version "$sbi" --toolchain "$toolchain" \
			--json "$stem.result.json" >"$stem.check.txt" 2>&1
		set -e
		verdict=$(sed -n 's/^BE_MVP_RESULT: \([A-Z]*\) .*$/\1/p' \
			"$stem.check.txt")
		hart=$("$python" -B -c 'import json, sys
fields = json.load(open(sys.argv[1]))["fields"]
print(fields.get("boot_hart", "none"))' "$stem.result.json" 2>/dev/null || echo none)
		if ! IFS=$'\t' read -r oracle_verdict oracle_detail < <(
			"$python" -I -B "$oracle" result "$stem.oracle.json"); then
			oracle_verdict=FAIL
			oracle_detail='record unavailable'
		fi
		console_check "$stem"
		if [ "$mode" = off ]; then
			"$python" -I -B "$boundary_checker" not-applicable \
				--out "$stem.boundary.txt"
			# M11-B: a boundary-off run whose firmware halts is judged
			# in a record of its own; its boundary record stays as it is.
			if [ "$halt" = monitor ]; then
				"$python" -I -B "$boundary_checker" halt \
					--oracle "$stem.oracle.json" \
					--console "$stem.console.log" --expect "$expect" \
					--firmware-elf "$run_firmware_elf" --nm "$nm_tool" \
					--out "$stem.halt.txt" >/dev/null 2>&1 || true
				halt_verdict=$(sed -n 's/^BE_MVP_HALT: \([A-Z]*\).*$/\1/p' \
					-- "$stem.halt.txt" 2>/dev/null | tail -n 1)
				[ "$halt_verdict" = PASS ] ||
					halt_failure=$(tail -n 1 -- "$stem.halt.txt" 2>/dev/null ||
						echo 'no halt record')
			fi
		else
			"$python" -I -B "$boundary_checker" check \
				--oracle "$stem.oracle.json" \
				--console "$stem.console.log" --expect "$expect" \
				--tables "$tables" --pmp-mode "$mode" \
				--partition-authority "$authority" \
				--firmware-elf "$run_firmware_elf" --nm "$nm_tool" \
				--layout "$layout_header" \
				--boundary-header "$boundary_header" \
				--out "$stem.boundary.txt" >/dev/null 2>&1 || true
			boundary_verdict=$(sed -n 's/^BE_MVP_BOUNDARY: \([A-Z-]*\).*$/\1/p' \
				-- "$stem.boundary.txt" 2>/dev/null | tail -n 1)
			[ "$boundary_verdict" = PASS ] ||
				boundary_failure=$(tail -n 1 -- "$stem.boundary.txt" 2>/dev/null ||
					echo 'no boundary record')
		fi
		if [ "$io" = yes ]; then
			"$python" -I -B "$io_checker" judge "${io_inputs[@]}" \
				--description "$platform_dir/$io_machine.description.json" \
				"${io_row[@]}" "${io_sources[@]}" \
				--oracle "$stem.oracle.json" \
				--console "$stem.console.log" --disk "$stem.drive.img" \
				--out "$stem.io.txt" >/dev/null 2>&1 || true
			io_verdict=$(sed -n 's/^BE_MVP_IO: \([A-Z]*\).*$/\1/p' \
				-- "$stem.io.txt" 2>/dev/null | tail -n 1)
			[ "$io_verdict" = PASS ] ||
				io_failure=$(grep -m 1 '^finding ' -- "$stem.io.txt" 2>/dev/null ||
					tail -n 1 -- "$stem.io.txt" 2>/dev/null ||
					echo 'no io record')
		fi
		if [ "$remap" = yes ]; then
			# The record read is this judge's alone: a judge that stops
			# before writing one (an error that it does not catch) leaves
			# none, and the attempt fails on "no remap record", as it does
			# on an empty record (remap_failure_of()); a PASS record fails
			# too where the judge's status is not 0 (remap_check()).
			rm -f -- "$stem.remap.txt"
			remap_status=0
			"$python" -I -B "$remap_checker" judge "${remap_inputs[@]}" \
				--expect "$expect" "${remap_row[@]}" \
				--oracle "$stem.oracle.json" \
				--console "$stem.console.log" --out "$stem.remap.txt" \
				>/dev/null 2>&1 || remap_status=$?
			remap_failure=$(remap_check "$remap_status" "$stem.remap.txt")
			remap_verdict=$(remap_word "$stem.remap.txt")
		fi
		if [ "$restart" = yes ]; then
			# M18-3b: as remap's, the record read restart's judge's
			# alone; then the window's save, 64 MiB, removed.
			rm -f -- "$stem.restart.txt"
			restart_status=0
			"$python" -I -B "$restart_checker" judge "${restart_inputs[@]}" \
				--expect "$expect" "${restart_row[@]}" \
				--oracle "$stem.oracle.json" \
				--console "$stem.console.log" --out "$stem.restart.txt" \
				>/dev/null 2>&1 || restart_status=$?
			restart_failure=$(restart_check "$restart_status" "$stem.restart.txt")
			restart_verdict=$(restart_word "$stem.restart.txt")
			rm -f -- "$stem.oracle.json.window.bin"
		fi
		if [ "$mgmt" = yes ]; then
			# Item 191: as restart's, the record read the rows' judge's
			# alone.
			rm -f -- "$stem.mgmt.txt"
			mgmt_status=0
			"$python" -I -B "$mgmt_checker" judge "${mgmt_inputs[@]}" \
				"${mgmt_row[@]}" --expect "$expect" \
				--console "$stem.console.log" --out "$stem.mgmt.txt" \
				>/dev/null 2>&1 || mgmt_status=$?
			mgmt_failure=$(mgmt_check "$mgmt_status" "$stem.mgmt.txt")
		fi
		if [ "$breach" = yes ]; then
			"$python" -I -B "$boundary_checker" breach --plan "$plan" \
				--oracle "$stem.oracle.json" \
				--out "$stem.breach.txt" >/dev/null 2>&1 || true
			breach_verdict=$(sed -n 's/^BE_MVP_BREACH: \([A-Z]*\).*$/\1/p' \
				-- "$stem.breach.txt" 2>/dev/null | tail -n 1)
			[ "$breach_verdict" = PASS ] ||
				breach_failure=$(grep -m 1 '^finding ' -- "$stem.breach.txt" 2>/dev/null ||
					tail -n 1 -- "$stem.breach.txt" 2>/dev/null ||
					echo 'no breach record')
		fi
		# M15-3f (5.2 item 7), M16-3d (4.10): the decision on an UNMET
		# attempt, made again (again()), or a capture's UNMET that fails;
		# M18-3c: on a MARGIN attempt, made again, each of its paths above
		# half its window on a line of the summary.
		unmet_decision
		margin_decision
		if [ "$verdict" = MARGIN ]; then
			margin_paths=$(margin_lines "$stem.restart.txt")
			while IFS= read -r line; do
				printf 'BE_MVP_QEMU_MARGIN[%s/%s]: attempt=%s %s\n' \
					"$toolchain" "$name" "$attempt" "${line:-(no path line)}"
			done <<<"$margin_paths" | tee -a -- "$summary"
		fi
		sha=$(sha256sum -- "$stem.console.log" | cut -d' ' -f1)
		printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s%s\n' \
			"$toolchain" "$name" "$attempt" "$hart" "$status" \
			"${verdict:-none}" "$sha" "${elf#"$build"/}" "$elf_sha" \
			"$([ "$mode" = off ] && echo off || echo on)" \
			"$([ "$mode" = off ] && echo - || echo "$mode")" "$dtb_sha" \
			"$control" "$console_cell" >>"$attempts_file"
		harts=${harts:+$harts,}$hart
		attempt_failures
		again || break
	done
	check=$(tail -n 1 -- "$stem.check.txt")
	[ -z "$oracle_failure" ] ||
		check="oracle: $oracle_failure; checker: $check"
	[ -z "$boundary_failure" ] ||
		check="boundary: $boundary_failure; $check"
	[ -z "$io_failure" ] || [ "$verdict" = REFUSED ] ||
		check="io: $io_failure; $check"
	[ -z "$remap_failure" ] || [ "$verdict" = REFUSED ] ||
		check="remap: $remap_failure; $check"
	[ -z "$restart_failure" ] || [ "$verdict" = REFUSED ] ||
		check="restart: $restart_failure; $check"
	[ -z "$mgmt_failure" ] || [ "$verdict" = REFUSED ] ||
		check="mgmt: $mgmt_failure; $check"
	[ -z "$halt_failure" ] || [ "$verdict" = REFUSED ] ||
		check="halt: $halt_failure; $check"
	[ -z "$breach_failure" ] || [ "$verdict" = REFUSED ] ||
		check="breach: $breach_failure; $check"
	ran_out
	[ "$unmet" = 0 ] ||
		printf 'BE_MVP_QEMU_UNMET[%s/%s]: unmet=%s attempts=%s\n' \
			"$toolchain" "$name" "$unmet" "$attempt" | tee -a -- "$summary"
	[ "$margins" = 0 ] ||
		printf 'BE_MVP_QEMU_MARGIN[%s/%s]: margin=%s attempts=%s\n' \
			"$toolchain" "$name" "$margins" "$attempt" | tee -a -- "$summary"
	printf 'BE_MVP_QEMU[%s/%s]: %s attempts=%s refused=%s boot_harts=%s qemu_exit=%s (%s)\n' \
		"$toolchain" "$name" "$verdict" "$attempt" "$refusals" "$harts" \
		"$status" "$check" | tee -a -- "$summary"
	run_attempts=$attempt
	run_refusals=$refusals
	run_unmet=$unmet
	run_margins=$margins
	if [ "$restart" = yes ]; then
		run_judged=$((attempt - refusals))
	fi
	if [ "$verdict" != PASS ]; then
		grep '^finding\|^stop' -- "$stem.check.txt" | head -n 5 >&2 || true
		return 1
	fi
}

failed=0
total_runs=0
total_attempts=0
total_refused=0
total_unmet=0
total_margins=0
total_judged=0
declare -A tc_runs=() tc_attempts=() tc_refused=()
for entry in "${runs[@]}"; do
	read -r label elf machine cpu machine_class pmp menvcfg mseccfg boundary \
		firmware_role sbi expect report inputs <<<"$entry"
	toolchain=${label%%/*}
	run_attempts=0
	run_refusals=0
	run_unmet=0
	run_margins=0
	run_judged=0
	run "$label" "$elf" "$machine" "$cpu" "$machine_class" "$pmp" \
		"$menvcfg" "$mseccfg" "$boundary" "$firmware_role" "$sbi" "$expect" \
		"$report" "$inputs" || failed=$((failed + 1))
	total_runs=$((total_runs + 1))
	total_attempts=$((total_attempts + run_attempts))
	total_refused=$((total_refused + run_refusals))
	total_unmet=$((total_unmet + run_unmet))
	total_margins=$((total_margins + run_margins))
	total_judged=$((total_judged + run_judged))
	tc_runs[$toolchain]=$((${tc_runs[$toolchain]:-0} + 1))
	tc_attempts[$toolchain]=$((${tc_attempts[$toolchain]:-0} + run_attempts))
	tc_refused[$toolchain]=$((${tc_refused[$toolchain]:-0} + run_refusals))
done
# M11-B: each board image's run, its banner's Domain0 regions in
# number, order, and text the backend's for its pair's tree and the
# firmware base, with three mutations refused (tools/k3-board.py banner).
for name in "${k3_banners[@]}"; do
	pair=${name#k3-}
	"$python" -I -B "$(dirname -- "$here")/tools/k3-board.py" banner \
		--image "$name" --dtb "$build/partition/anchor/$pair/plain/$pair.dtb" \
		--firmware-elf "$firmware_elf" --nm "$nm_tool" \
		--readelf "$(sed -n 's/^MVP_TOOL_cross_readelf_command=\(\/[^ ]*\)$/\1/p' -- "$lock")" \
		--console "$output/gcc-$name.1.console.log" | tee -a -- "$summary" ||
		failed=$((failed + 1))
done
[ "$total_unmet" = 0 ] ||
	printf 'BE_MVP_QEMU_UNMET: unmet=%s\n' "$total_unmet" | tee -a -- "$summary"
# M18-3c: the rate's two numbers, MARGIN attempts of all the restart runs'
# attempts that were judged.
[ "$total_judged" = 0 ] ||
	printf 'BE_MVP_QEMU_MARGIN: margin=%s restart_attempts=%s\n' \
		"$total_margins" "$total_judged" | tee -a -- "$summary"
for toolchain in gcc clang; do
	[ -n "${tc_runs[$toolchain]:-}" ] || continue
	printf 'BE_MVP_QEMU_TOOLCHAIN[%s]: runs=%s attempts=%s refused=%s\n' \
		"$toolchain" "${tc_runs[$toolchain]}" \
		"${tc_attempts[$toolchain]}" "${tc_refused[$toolchain]}" |
		tee -a -- "$summary"
done
if [ "$failed" = 0 ] && [ "$total_runs" != 0 ]; then
	printf 'BE_MVP_QEMU: PASS runs=%s attempts=%s refused=%s%s\n' \
		"$total_runs" "$total_attempts" "$total_refused" "$console_last" |
		tee -a -- "$summary"
	exit 0
fi
printf 'BE_MVP_QEMU: FAIL runs=%s attempts=%s refused=%s failed=%s%s\n' \
	"$total_runs" "$total_attempts" "$total_refused" "$failed" \
	"$console_last" | tee -a -- "$summary"
exit 1
