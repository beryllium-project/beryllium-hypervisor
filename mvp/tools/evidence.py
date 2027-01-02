#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
"""The MVP evidence bundle (planning/mvp-m0-plan.md, "Scenarios and the
harness", the Evidence stage; work package M0-4).

  evidence.py --build BUILD --out DIR
      the development bundle of the last `make -C mvp check`
  evidence.py --board CAMPAIGN --build BUILD --out DIR --preflight FILE
      --load-checks ROOT [--title TEXT]
      the board record of one campaign
  evidence.py --sitting RUN_ROOT --name NAME --build BUILD
      --out DIR [--gate DIR] [--source DIR] [--sitting-pins FILE]
      [--observed FILE] [--store DIR] [--title TEXT]
      the record of one of M11-B's sittings (its docstring: sitting())
  evidence.py --verify DIR
      every file of a bundle or record against its MANIFEST.sha256
  evidence.py --images BUILD
      BUILD's image manifest now, as images.sha256 holds it
  evidence.py --compare-images HOST OTHER
      two images.sha256 files, image by image (mvp evaluate: the host's
      images against the evaluator's)
  evidence.py --compare-bundles FIRST SECOND
      two development bundles' images.sha256, output by output, with the
      outputs that name their commit (COMMIT_NAMED) set aside where the
      bundles' commits differ: two builds made at one path (mvp/README.md,
      items 77 and 143)
  evidence.py --self-test --scratch DIR

Purpose: keep what the checks or a board campaign showed, with what they
ran on, as one directory under a SHA-256 manifest.

The development bundle (build/mvp/evidence/check, `make -C mvp evidence`,
the last step of `check`) holds:
  bundle.txt        the source commit and tree state, the lock's and the
                    closure's SHA-256, the scenario, and every total, among
                    them how many listed outputs name the commit
                    (images_commit_named), and io-service's test suite's,
                    each on an io_tests= line of its own, with the twins'
                    verdict (io_test_twins=), where the build has
                    io-service (M15-3f), and remap's on remap_tests= lines,
                    with its counts' last line (remap_counts=), where the
                    build has remap (M16), restart's on restart_tests=
                    lines, with its counts' last line (restart_counts=),
                    where it has restart (M18), anchor's test rows' on
                    anchor_tests= lines, where the build made them
                    (mvp/README.md, item 191), and the QEMU
                    suite's UNMET total, where it has one, and its MARGIN
                    total, where it has a restart run (M18-3c)
  tool-record.txt   tools/lock/tool-lock.py check, run while bundling
  tool-lock.conf    the lock itself
  scenario/         the scenario (two-guests) and every expectation file
                    generated from it; scenario/te-poc/, M1's scenario
                    (planning/mvp-m1-plan.md, "Scenarios and the harness",
                    Evidence), and scenario/anchor/, M2's
                    (planning/mvp-m2-plan.md, "Scenarios and the harness"),
                    each with its policy.te, its expectation files, and its
                    authority-report.json (anchor's with the expected
                    measurement), each bound to the generator's
                    SCENARIO.txt by its SHA-256
  images.sha256     every image, relative to BUILD: each toolchain's
                    monitor and boot ELFs, flat image, and boot images, its
                    te-poc and anchor images' (io-service's, M16's remap's,
                    and M18's restart's where the build made them), each
                    variant's and probe's,
                    io-service's test images' (M15-3f, where check made
                    them: gcc/io-tests/NAME/), remap's (M16:
                    gcc/remap-tests/NAME/, a directory for each row of
                    scenarios/remap/tests.json, and none other), restart's
                    (M18: gcc/restart-tests/NAME/, likewise for
                    scenarios/restart/tests.json), anchor's test rows'
                    (item 191: gcc/anchor-tests/NAME/, likewise for
                    scenarios/anchor/tests.json),
                    and the guest inputs and separately pinned userland
                    outputs (the Image, the init, the management module,
                    BusyBox, musl's libc archive, and every DTB), plus
                    M11's firmware binary (the OpenSBI base with the
                    project's patch series), and (M11-7) the firmware
                    without the boundary extension where the build made
                    it: required, the bundle refused without it, when an
                    attempt's expectation names it (its boundary's
                    "firmware": "no-boundary", D-10's negative 1,
                    boundary-absent); and every output that check makes
                    for the board under k3/check/ (M11-B), of which the
                    reference manifests and their pins under
                    k3/check/references/ (COMMIT_NAMED) name the commit
                    that built them: the list keeps them, and two commits'
                    lists differ in them (mvp/README.md, item 143)
  records/          the checks' outputs: the image checker on the images,
                    the variants, and the probes, with its mutation tests;
                    the budgets; the loader's layout rule; the board-tool
                    dry run; the capture checker's self-test and mutations;
                    and records/policy/, the policy check on te-poc and on
                    anchor, each with its report, its self-test and
                    mutations, and the build-time negatives; where the
                    build has io-service, its own image check
                    (image-check-io-service.txt), and (M15-3f) its test
                    images' check (image-check-io-tests.txt), the
                    twins' comparison of its test runs (io-test-twins.txt),
                    and the claim's counts from its runs (io-counts.txt),
                    its head this tree's inputs and each run that it names
                    an attempt of the bundle that passed; and where it has
                    remap (M16), its own image check (image-check-remap.txt),
                    its test images' check (image-check-remap-tests.txt),
                    and the counts from its runs (remap-counts.txt), its
                    head this tree's inputs and remap's expectation, and
                    its lines exactly those that the bundle derives again
                    from its runs: each of remap's own runs, and each test
                    and control of the list's pairs, by its attempt that
                    passed, with the SHA-256 of its judge's record as the
                    bundle holds it; where it has restart (M18), its own
                    image check (image-check-restart.txt), its test
                    images' check (image-check-restart-tests.txt), and the
                    counts of the design's 5.5 from its runs
                    (restart-counts.txt), its head this tree's inputs and
                    restart's expectation, and each run that a unit names
                    an attempt that passed; where it made anchor's test
                    rows (item 191), their images' check
                    (image-check-anchor-tests.txt); then the totals
  qemu/             every QEMU attempt's capture, checker output, checker
                    record, oracle record (a full read, or CHERI's fixed
                    NOT-ATTACHED record), and boundary record
                    (tests/check-boundary.py's, or its NOT-APPLICABLE line
                    for a boundary-off run), with the log's export
                    (STEM.log.json) where the rule below wants one, and,
                    for each breach image's attempt (M11-7, M11-8), the
                    hook's record (STEM.breach.txt), with each breach
                    image's plan (qemu/breach/TOOLCHAIN-NAME.plan.json),
                    and, for each attempt of a remap run (M16), its
                    judge's record (STEM.remap.txt, tests/check-remap.py's,
                    an UNMET one's too), and of a restart run (M18), its
                    judge's (STEM.restart.txt, tests/check-restart.py's,
                    a MARGIN one's too, M18-3c);
                    the attempts table, and the suite's summary; the
                    table's boundary, pmp_mode, dtb_sha256, and
                    control_hart columns say, for each attempt, whether
                    the boundary was on, its PMP mode and device tree
                    (each tree among the partition outputs of
                    images.sha256), and the tree's step that the run's
                    expectation declares, boot (M11-7's step 1) or
                    confined (M11-8's step 2), as its boundary record
                    names it, or -
  qemu/io-tests/    io-service's test runs (M15-3f; make io-test-check),
                    where the build has io-service, as qemu/ holds its
                    suite: the summary, the attempts table, and each
                    attempt's capture, checker output and record, oracle
                    record, boundary record, and judge's record
                    (tests/check-io.py's, an UNMET one's too), and a hooked
                    image's hook record, with its plan under breach/; no
                    disk image, and no log export
  qemu/remap-tests/ remap's test runs (M16; make remap-test-check), where
                    the build has remap, as qemu/io-tests/ holds
                    io-service's: each attempt's records and its judge's
                    (an UNMET one's too), and a hooked image's hook record,
                    with its plan under breach/; no disk image, and no log
                    export
  qemu/restart-tests/ restart's test runs (M18; make restart-test-check),
                    where the build has restart, as qemu/remap-tests/ holds
                    remap's: each attempt's records and its judge's; no
                    log export
  qemu/anchor-tests/ anchor's test rows' runs (item 191; make
                    anchor-test-check), where the build made the rows, as
                    qemu/restart-tests/ holds restart's: each attempt's
                    records and its judge's (STEM.mgmt.txt,
                    tests/check-mgmt.py's); no log export
  sessions/         M7-4's typed sessions (tests/session-typist.py,
                    planning/mvp-m7-plan.md, D-11): sessions.txt and
                    sessions.tsv, and each attempt's capture, checker
                    output, checker record, oracle record (a full read, or
                    CHERI's fixed NOT-ATTACHED record), keys (typed.txt),
                    nonce, session record (session.txt), waits
                    (steps.txt), and boundary record (as qemu/'s, with the
                    same four columns in sessions.tsv), and its export
                    (log.json) by the rule below, as
                    TOOLCHAIN/IMAGE/attempt-N/
  references/       M9's post-link reference manifests, every one, with
                    their pins (BUILD/references/TOOLCHAIN/IMAGE.json and
                    IMAGE.sha256; mvp/docs/log-profile.md, 5.3)
  restart-tests/    M18: references/gcc/NAME.json and NAME.sha256, the log
                    reference of each restart row that an n line of
                    records/restart-counts.txt names, with its pin, from
                    BUILD/restart-tests/references/gcc/: each the file
                    whose SHA-256 the line's reference_sha256= gives
  refusals.tsv      each QEMU run's, session's, and U-Boot rehearsal
                    case's attempts, refused attempts, and boot harts
  costs.tsv         the costs the capture checker derives from each passing
                    QEMU run's time fields (recorded only)
  rehearsal/        the U-Boot rehearsal (tests/uboot-rehearsal.sh, M5-3):
                    each case that ran on its current board image
                    (rehearsal/CASE: status.txt and each attempt's
                    console.log, check.txt, result.json, oracle.json,
                    session.txt, and typed.txt, and its export, log.json,
                    by the rule below), and summary.txt when every case did
                    (bundle.txt says which did not)
  MANIFEST.sha256   every other file's SHA-256

The log's export (M9; mvp/docs/log-profile.md, 5.2, 5.3): an attempt's
result.json names its toolchain and image, whose reference among
BUILD/references' files must exist and be the one the checker judged
against (another leaves a rehearsal case out as stale, and refuses any
other attempt). An image logs unless its reference's run class is
pre-measurement (3.2); where it logs, its export, log.json beside
result.json, is required for a PASS, STOP, or UNMET attempt (M16), kept
for a FAIL whose result names one, and must be the one the result names
(export_sha256), of schema be-mvp-log-v1 with a header object; a refused
attempt (never judged) and a pre-measurement image have none, and one
there refuses the bundle.

The board record (mvp/results/<session>, `make -C mvp board-evidence
K3_RUN_ROOT=<session>`) is B0's retention (bringup/k3-b0/tests/
retain-results.py, unchanged) of a board session (planning/mvp-m5-plan.md,
"The session protocol (M5-6)") and its preflight before, each run's
excerpt cut at U-Boot's `Autoboot in` (Q8), with an mvp/ directory holding
bundle.txt (launcher=uboot-autoboot-nvme, the staging and environment
verdicts, the unplanned boots, and the runs' verdicts, attributions, and
resets), the tool record and lock, the scenarios (te-poc's and anchor's
with their policy.te and authority-report.json), images.sha256, runs.tsv
(each run's image, expectation, verdict, stop, reset method, be_image,
and attribution; a REFUSED run is stop 6), policy/ (the policy check on
te-poc and on anchor and their reports, records/policy/te-poc.txt and
.json and anchor.txt and .json, each report byte for byte its
scenario's), resets/<run>.txt (each run's reset.txt, which B0's
retention, whose file list is fixed, does not keep; rewritten as B0
rewrites its copies, with each original's SHA-256, as the run's
SHA256SUMS lists it, in resets/originals.sha256), session/ (the session's
session.txt, keystroke log, resets.tsv, staging record with its SHA256SUMS,
MD5SUMS, and CRC32SUMS, and env/: the environment's verdict records, never
its texts, which stay in the private store), preflight-after.txt (the
preflight after the session), serial-log-note.txt (the session's
<session>/serial-log-note.txt, the platform record's Serial log
paragraph, written by hand from the operator's serial log;
planning/mvp-m1-plan.md, "Platform record"), and references/ (M9: the
reference manifest and pin of each image the runs ran, from
BUILD/references, since the board tools stage none; each run's must be
the one its checker judged against). The mvp/ files are written
first, so B0's MANIFEST.sha256 and its identifying-data scan cover them
too; B0's copies and excerpts, which it rewrites with the prefixes alone,
are then rewritten in place with the code names (below). Each run's whole
capture (its serial.log in the session, U-Boot's banners included, which
the excerpt leaves out) is then checked again with tests/check-capture.py
--mode uboot, with its image, its scenario's authority report for a v2 or
v3 expectation, a v3 one's measured inputs (BUILD/guest's kernel and
DTB its measurement names, each with the SHA-256 the expectation and the
run recorded), and, for an image with console input (M7-5), the run's keys
and nonce (typed.txt, nonce.txt) and the scenario's session file the
expectation names, with its SHA-256, and must give its run's recorded
verdict; its committed excerpt must be that capture's tail from `Autoboot
in`, as rewritten; a run's typing records (TYPING_FILES), where it has
them, are kept, as B0's copies are rewritten, and so is its export
(log.json), by the development bundle's rule.
Then tools/platform-record.py writes the platform
record (platform-record.md and .json) from the retained files, beside the
in-tree QEMU captures of the GCC probe images and the QEMU suite's Clang
probe records as emulation facts; every file of the record must then pass
identifying() (B0's identifying-data rule and the code names' patterns),
and MANIFEST.sha256 is written again, in B0's form, to cover the platform
record and the rewritten copies. An existing record is never overwritten,
and a tree that holds cached bytecode under mvp/ or bringup/ makes none
(bytecode_refusal(); mvp/README.md, item 141).

Trust: no path read from a record is ever run (S1 H30), and the only one
read at all is each QEMU attempt's boot ELF, which must have its run's form
(gcc/ or clang/, with te-poc/, anchor/, io-service/, remap/, restart/, or
neither, or
variants/ or probes/, a toolchain, and a name, then be-mvp-boot.elf) inside
BUILD, and
each U-Boot rehearsal case's board image (its status.txt's image=, of the
same form but be-mvp-boot.img); each is only hashed, and its SHA-256 must
equal the recorded one (a rehearsal case's that does not is stale). An
attempt of io-service's test suite (M15-3f) names a test image of its
run's row (gcc/io-tests/ and the row's name, then be-mvp-boot.elf), which
is not read: its SHA-256 must be images.sha256's at that path; its run is
a row of scenarios/io-service/tests.json, or that row's Smepmp run, and
the suite holds every such run; a hooked image's plan beside its ELF is
read for the boundary that its hook record must name. An attempt of
remap's test suite (M16) is held likewise: its image under
gcc/remap-tests/ and its row's name, its run a row of
scenarios/remap/tests.json on its first machine (NAME) or its second
(NAME-smepmp); and an attempt of restart's (M18): its image under
gcc/restart-tests/, its run a row of scenarios/restart/tests.json on its
first machine (NAME) or a further one (NAME-smepmp, NAME-rva23, or
NAME-plic); and an attempt of anchor's test rows (item 191): its image
under gcc/anchor-tests/, its run a row of scenarios/anchor/tests.json, on
k3-like (NAME). A board run's
expectation is looked up by its checked file name among the generated
scenarios' expectations (BUILD/gen/expect, BUILD/gen/te-poc/expect,
BUILD/gen/anchor/expect, and BUILD/gen/io-service/expect,
BUILD/gen/remap/expect, and BUILD/gen/restart/expect where the build made
them), and must have the
SHA-256 the run recorded, as
must a v2 or v3 run's authority report, and a v3 run's measured inputs,
looked up by their checked file names in BUILD/guest; its image is looked
up by its SHA-256 among BUILD's images. A reference is looked up by the
record's toolchain and image among BUILD/references' files, never by path;
a restart counts' n line's log reference (M18) is read at
BUILD/restart-tests/references/gcc/NAME.json alone, NAME the row of the
test attempt that the line names, by that attempt's image's checked form.
The tools the bundler runs are at fixed paths: the lock tool, B0's
retention tool, the capture checker, the platform record's generator, and
git (read-only, with GIT_OPTIONAL_LOCKS=0).
Determinism: for a fixed input set the bundle is byte-identical: sorted
files, no time stamps, and the repository root and HOME rewritten to
<repo> and <home>, then the code names. Missing or stale inputs refuse the
bundle: a missing record, an incomplete suite, a QEMU attempt whose image
or reference changed, a missing reference or export, a test suite whose
runs are not its declaration's, a log reference that restart's counts name
and BUILD does not hold as named.
Code names (Plan revision M4-A.1, planning/mvp-m4-plan.md): in the
development bundle and a board record, after the prefixes, an ssh target's
user@host becomes <board-ssh> and an IPv4 literal <ip>, which stand for the
one board, its Fedora host's account, and its address on the operator's
network; nothing of the value is kept. A MAC address becomes <mac> and a
serial# value <serial> (U-Boot's banners and environment;
planning/mvp-m5-plan.md, Q8). An ssh target is a user@host (a
user of letters, digits, and _ . + -; a host of a letter or a digit, then
letters, digits, and _ . -) where tools/claim-ledger.py's privacy
rule (pass criterion 1) finds one: the value of an ssh...= field
(k3_ssh=), the destination of ssh or scp after their options, after
ssh:// (which goes too), or before a colon (scp's user@host:path, ssh's
"user@host: Permission denied"); never an @sha256:, @sha384:, or @sha512:
image digest. Any other @ is kept: an e-mail address, a kernel banner's
(be@beryllium), a DT node (cpu@0), a deny specification (store@0x84000ff8).
An IPv4 literal is that rule's: four decimal octets, not after a word
character, a dot, or a hyphen (dnf5-5.4.2.1-1.fc44 is a package version),
and not before a word character or a dot and a digit, so 7.3.0-65.1 and
v7.2 are kept. identifying() refuses a board record any file of which
still holds what that rule finds (an ssh:// URL without a user, a host in
brackets). --verify reads the manifest alone, so the accepted records,
made before the code names, still verify; tools/rc-record.py keeps the
prefixes alone and refuses either.
"""

import argparse
import contextlib
import functools
import hashlib
import importlib.util
import io
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True

HERE = pathlib.Path(__file__).resolve()
MVP_DIR = HERE.parents[1]
REPO = MVP_DIR.parent
LOCK_TOOL = MVP_DIR / "tools" / "lock" / "tool-lock.py"
LOCK = MVP_DIR / "tools" / "lock" / "tool-lock.conf"
CLOSURE = MVP_DIR / "tools" / "lock" / "closure.txt"
CHECKER = MVP_DIR / "tests" / "check-capture.py"
RETAIN = REPO / "bringup" / "k3-b0" / "tests" / "retain-results.py"
PLATFORM = MVP_DIR / "tools" / "platform-record.py"
# B0's identifying-data rule (retain-results.py FORBIDDEN), for the files
# written after its scan.
FORBIDDEN = re.compile(r"/home/|machineid|3008;|UUID=[0-9a-fA-F]")
# What the code names stand for (Plan revision M4-A.1), as
# tools/claim-ledger.py's privacy rule writes it, which the self-test
# compares: an IPv4 literal, and an ssh user and host. A name@host: whose
# host is hexadecimal with a digit is a device-tree node and its unit
# address, which U-Boot's drivers print (pcie@80000000:), not a target.
OCTET = r"(?:25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)"
IPV4 = rf"(?<![\w.-]){OCTET}(?:\.{OCTET}){{3}}(?!\w|\.\d)"
UNIT_ADDRESS = r"(?![0-9a-fA-F]*\d[0-9a-fA-F]*:)"
SSH_FORMS = (rf"ssh://|[\w.+-]+@(?!sha(?:256|384|512):){UNIT_ADDRESS}"
             r"[A-Za-z0-9][\w.-]*:|(?i:\b(?:ssh|scp)\s+(?:-\S+\s+)*[\w.+-]+@"
             r"|ssh\w*\s*=\s*\S*@)")
# A MAC address, and a serial# value, which U-Boot's banners and
# environment may print (planning/mvp-m5-plan.md, Q8).
MAC = r"(?<![0-9A-Fa-f:])[0-9A-Fa-f]{2}(?::[0-9A-Fa-f]{2}){5}(?![0-9A-Fa-f:])"
SERIAL = r"(?i:serial#)\s*[=:]\s*(?!<serial>)\S"
PRIVATE = re.compile(f"{IPV4}|{SSH_FORMS}|{MAC}|{SERIAL}")
# The user@host of each of those ssh forms (group 1 the context kept, an
# ssh:// dropped), each IPv4 literal, each MAC address, and each serial#
# value, with its code name.
CODE_NAMES = (
    (re.compile(rb"(?:(?i:(ssh\w*\s*=\s*|\b(?:ssh|scp)\s+(?:-\S+\s+)*))"
                rb"(?:ssh://)?|ssh://|(?<![\w.+-])"
                rb"(?=[\w.+-]+@" + UNIT_ADDRESS.encode() +
                rb"[A-Za-z0-9][\w.-]*:))"
                rb"[\w.+-]+@(?!sha(?:256|384|512):)[A-Za-z0-9][\w.-]*"),
     rb"\1<board-ssh>"),
    (re.compile(IPV4.encode()), rb"<ip>"),
    (re.compile(MAC.encode()), rb"<mac>"),
    (re.compile(rb"((?i:serial#)\s*[=:]\s*)(?!<serial>)\S+"),
     rb"\1<serial>"))
GIT = "/usr/bin/git"
SCHEMA = "be-mvp-evidence-v1"
TOOLCHAINS = ("gcc", "clang")
# The checks' records (BUILD/records) and the capture checker's (BUILD/capture).
RECORDS = ("image-check", "variants", "probes", "budgets", "platform-probe",
           "partition-tool", "run-tool-check")
CAPTURE_RECORDS = ("self-test", "mutation-test")
# The policy check's records (BUILD/records/policy, the Makefile's lint and
# policy-negatives): these six, and the negatives' beside them.
POLICY_RECORDS = ("te-poc.txt", "te-poc.json", "anchor.txt", "anchor.json",
                  "self-test.txt", "mutation-test.txt")
# What a board record keeps of them: the policy check on te-poc and on
# anchor, and their reports (the Makefile's policy-negatives writes them).
BOARD_POLICY_RECORDS = POLICY_RECORDS[:4]
# The campaign's Serial log paragraph, written by hand (K3_RUN_ROOT/).
SERIAL_NOTE = "serial-log-note.txt"
# Each toolchain's images of another scenario, beside its own
# (BUILD/TOOLCHAIN/NAME): M1's te-poc and M2's anchor; and M15's io-service,
# M16's remap, and M18's restart, each where the build made it (its monitor
# is built only when the guest build lists its trees: the Makefile's
# MVP_SCENARIOS).
SCENARIO_IMAGES = ("te-poc", "anchor")
OPTIONAL_SCENARIO_IMAGES = ("io-service", "remap", "restart")
IMAGE_NAMES = ("be-mvp.elf", "be-mvp.bin", "be-mvp-boot.elf",
               "be-mvp-boot.img", "be-mvp-boot-pic.elf", "be-mvp-boot-pic.img",
               "be-mvp-boot-qemu.img")
# The guest inputs and userland outputs, M2's management module
# (be-mgmt.ko) and M7's BusyBox and musl archive among them.
GUEST_PATTERNS = ("Image", "init", "busybox", "musl-libc.a", "*.ko", "*.dtb")
# M11's firmware: the OpenSBI base with firmware/patches/series, built by
# Makefile's firmware target.
FIRMWARE_IMAGE = pathlib.Path(
    "firmware/platform/generic/firmware/fw_dynamic.bin")
# M11-7: the firmware without the boundary extension (D-10's negative 1),
# by its firmware-no-boundary target, wherever the build made it.
FIRMWARE_NB_IMAGE = pathlib.Path(
    "firmware-no-boundary/platform/generic/firmware/fw_dynamic.bin")
# A v3 expectation's measured input's file name in BUILD/guest.
GUEST_NAME_FORM = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")
RUN_COLUMNS = ("toolchain", "run", "attempt", "boot_hart", "qemu_exit",
               "verdict", "capture_sha256", "elf", "elf_sha256")
ATTEMPT_COLUMNS = RUN_COLUMNS + ("boundary", "pmp_mode", "dtb_sha256",
                                 "control_hart")
ATTEMPT_FILES = ("console.log", "check.txt", "result.json", "oracle.json",
                 "boundary.txt")
# M11-7: a boundary-off attempt's boundary record, and the form of a
# boundary-on one's last line, with the step its expectation declares
# (M11-8: boot, step 1, or confined, step 2).
NOT_APPLICABLE = "BE_MVP_BOUNDARY: NOT-APPLICABLE boundary=off\n"
CONTROL_STEPS = ("boot", "confined")
# M11-7: a breach image's plan beside its ELF (tools/gen-breach.py), and
# each of its attempts' hook record (tests/check-boundary.py breach): its
# verdict line, or the line of a run that could not be judged. The hooked
# hart is a VS-domain hart's, or since M11-8 the control hart's.
BREACH_PLAN = "breach-plan.json"
BREACH_LINE = re.compile(r"BE_MVP_BREACH: (?:PASS|FAIL) image=(\S+) "
                         r"boundary=(on|off) hart=[0-2] rows=\d+ .*")
BREACH_UNJUDGED = re.compile(r"BE_MVP_BREACH: FAIL .*")
# M15-3f: an io-service attempt's judge record (tests/check-io.py judge),
# last its verdict line, or the line of a run that could not be judged.
IO_LINE = re.compile(r"BE_MVP_IO: (?:PASS|FAIL) .*")
# M15-3f: io-service's test runs (tests/run-qemu.sh's io-test/gcc/NAME,
# make io-test-check) under BUILD/qemu/io-tests: their runs the rows of
# IO_TESTS, each hooked test's Smepmp run (NAME-smepmp, its row's image)
# among them; every attempt judged, and an UNMET one
# (planning/mvp-m15-design.md, 5.2 item 7) admitted in this suite alone;
# beside the checks' records, the test images' check and the twins'
# comparison.
IO_TESTS = MVP_DIR / "scenarios" / "io-service" / "tests.json"
# The list of the design's cases that every load of IO_TESTS is held to,
# by the judge's own loader (tests/check-io.py, load_tests()).
IO_CASES = MVP_DIR / "tests" / "io-cases.json"
IO_JUDGE = MVP_DIR / "tests" / "check-io.py"
TEST_ELF_FORM = re.compile(r"^gcc/io-tests/([a-z0-9][a-z0-9.-]{0,63})/"
                           r"be-mvp-boot\.elf$")
SMEPMP_RUN = "-smepmp"
IO_TEST_LINE = re.compile(r"BE_MVP_IO: (?:PASS|FAIL|UNMET) .*")
IO_TEST_RECORDS = ("image-check-io-tests", "io-test-twins", "io-counts")
# io-service's own image check (mvp/Makefile's io-service-image-check, a
# part of image-check), whose record a build with io-service has.
IO_SERVICE_RECORDS = ("image-check-io-service",)
# M16: remap's own image check (mvp/Makefile's remap-image-check), whose
# record a build with remap has; and a remap attempt's judge record
# (tests/check-remap.py judge), last its verdict line.
REMAP_RECORDS = ("image-check-remap",)
REMAP_LINE = re.compile(r"BE_MVP_REMAP: (?:PASS|FAIL|UNMET) .*")
# M16: remap's test runs (tests/run-qemu.sh's remap-test/gcc/NAME, make
# remap-test-check) under BUILD/qemu/remap-tests: their runs the rows of
# REMAP_TESTS on their machines (NAME, then NAME-smepmp), the declaration
# held by the judge's own loader to the list of 5.3's cases and the
# protocol header's maxima; every attempt judged; beside the checks'
# records, the test images' check and the counts from the runs (a record
# that the counter writes only where it passed).
REMAP_TESTS = MVP_DIR / "scenarios" / "remap" / "tests.json"
REMAP_CASES = MVP_DIR / "tests" / "remap-cases.json"
REMAP_HEADER = MVP_DIR / "src" / "mvp-remap.h"
REMAP_JUDGE = MVP_DIR / "tests" / "check-remap.py"
REMAP_TEST_ELF_FORM = re.compile(r"^gcc/remap-tests/([a-z0-9][a-z0-9.-]{0,63})"
                                 r"/be-mvp-boot\.elf$")
REMAP_TEST_RECORDS = ("image-check-remap-tests", "remap-counts")
# M18: restart's own image check (mvp/Makefile's restart-image-check), whose
# record a build with restart has; and a restart attempt's judge record
# (tests/check-restart.py judge), last its verdict line: MARGIN where its
# every finding is a path above half its window (M18-3c: the responsible
# human's `restart margin: retry`; tests/run-qemu.sh makes such an
# attempt again, written MARGIN in attempts.tsv).
RESTART_RECORDS = ("image-check-restart",)
RESTART_LINE = re.compile(r"BE_MVP_RESTART: (?:PASS|FAIL|MARGIN) "
                          r"findings=\d+")
# M18: restart's test runs (tests/run-qemu.sh's restart-test/gcc/NAME, make
# restart-test-check) under BUILD/qemu/restart-tests: their runs the rows
# of RESTART_TESTS on their machines (NAME on k3-like, then NAME-smepmp,
# NAME-rva23, or NAME-plic on each further one), the declaration held by
# the judge's own loader to the list of 5.3's cases; every attempt judged;
# beside the checks' records, the test images' check.
RESTART_TESTS = MVP_DIR / "scenarios" / "restart" / "tests.json"
RESTART_CASES = MVP_DIR / "tests" / "restart-cases.json"
RESTART_HEADER = MVP_DIR / "src" / "mvp-restart.h"
RESTART_JUDGE = MVP_DIR / "tests" / "check-restart.py"
RESTART_TEST_ELF_FORM = re.compile(r"^gcc/restart-tests/"
                                   r"([a-z0-9][a-z0-9.-]{0,63})"
                                   r"/be-mvp-boot\.elf$")
# M18-3f: and the counts of 5.5 from those runs and restart's own
# (tests/check-restart.py counts), held by restart_counts().
RESTART_TEST_RECORDS = ("image-check-restart-tests", "restart-counts")
# Item 191 (mvp/README.md): anchor's test rows (tests/run-qemu.sh's
# anchor-test/gcc/NAME, make anchor-test-check) under
# BUILD/qemu/anchor-tests: their runs the rows of ANCHOR_TESTS, each on
# k3-like (NAME), the declaration held by the rows' judge's own loader;
# every attempt judged, its judge's record (tests/check-mgmt.py judge)
# last its verdict line; beside the checks' records, the test images'
# check. The CHERI variant's build makes no rows; the development bundle
# of a build with restart must have them (development()).
ANCHOR_TESTS = MVP_DIR / "scenarios" / "anchor" / "tests.json"
ANCHOR_TEST_HEADER = MVP_DIR / "src" / "mvp-mgmt-test.h"
ANCHOR_JUDGE = MVP_DIR / "tests" / "check-mgmt.py"
ANCHOR_TEST_ELF_FORM = re.compile(r"^gcc/anchor-tests/"
                                  r"([a-z0-9][a-z0-9.-]{0,63})"
                                  r"/be-mvp-boot\.elf$")
ANCHOR_TEST_RECORDS = ("image-check-anchor-tests",)
ANCHOR_CHECKED = ("BE_MVP_IMAGE_CHECK: PASS t-a-gcc mutations=1\n"
                  "BE_MVP_IMAGE_CHECK: PASS c-a-gcc\n")
MGMT_LINE = re.compile(r"BE_MVP_MGMT: (?:PASS|FAIL) findings=\d+")
TWINS_LINE = re.compile(r"BE_MVP_IO_TWINS: (?:PASS|FAIL) rows=\d+ failed=\d+")
# The counts' record's last line (tests/check-io.py counts): PASS alone,
# with its six counts; the recipe stops at a FAIL (set -o pipefail).
COUNTS_END = re.compile(r"BE_MVP_IO_COUNTS: PASS requests=\d+ messages=\d+ "
                        r"boots=\d+ stops=\d+ attacks=\d+ apart=\d+")
BOUNDARY_ON = re.compile(r"BE_MVP_BOUNDARY: (?:PASS|FAIL) image=\S+ pair=\S+ "
                         r"pmp_mode=(plain|smepmp) "
                         r"control_hart=(boot|confined) .*")
# M7-4's sessions (tests/session-typist.py suite), under BUILD/qemu: the
# summary, the attempts table, and each attempt's records, in
# TOOLCHAIN/IMAGE/attempt-N/.
TYPED_COLUMNS = RUN_COLUMNS + ("keys", "steps", "seconds") + \
    ATTEMPT_COLUMNS[len(RUN_COLUMNS):]
TYPED_FILES = ("boundary.txt", "console.log", "check.txt", "result.json",
               "oracle.json",
               "typed.txt", "nonce.txt", "session.txt", "steps.txt")
TYPED_ELF = re.compile(r"^variants/(?:gcc|clang)/[a-z0-9][a-z0-9.-]{0,63}/"
                         r"be-mvp-boot\.elf$")
# The U-Boot rehearsal's records (planning/mvp-m5-plan.md, "The U-Boot
# rehearsal in QEMU (M5-3)"), which tests/uboot-rehearsal.sh writes under
# BUILD/uboot-rehearsal: summary.txt, last its BE_MVP_UBOOT_REHEARSAL: line;
# and per case, CASE/status.txt (label=, image= and image_sha256=, the board
# image the case's QEMU-only image derives from, one `attempt=N session=S
# check=C ... boot_hart=H ...` line per attempt, and last its
# BE_MVP_UBOOT_REHEARSAL[LABEL]: line) beside each attempt's
# REHEARSAL_FILES under attempt-N/. The default cases, by their board
# images: each toolchain's scenario images, and the fall-through.
REHEARSALS = "uboot-rehearsal"
REHEARSAL_FILES = ("boundary.txt", "console.log", "check.txt",
                   "result.json", "oracle.json", "session.txt", "typed.txt")
REHEARSAL_CASES = {
    **{f"{name}-{toolchain}": f"{toolchain}/"
       f"{'' if name == 'two-guests' else name + '/'}be-mvp-boot.img"
       for toolchain in ("gcc", "clang")
       for name in ("two-guests", "te-poc", "anchor")},
    "fallthrough": "gcc/be-mvp-boot.img"}
BOOT_IMAGE_FORM = re.compile(r"^(?:(?:gcc|clang)(?:/te-poc|/anchor)?|"
                             r"(?:variants|probes)/(?:gcc|clang)/"
                             r"[a-z0-9][a-z0-9.-]{0,63})/be-mvp-boot\.img$")
QEMU_IMAGE = "be-mvp-boot-qemu.img"
NAME_FORM = re.compile(r"^[a-z0-9][a-z0-9.-]{0,63}$")
ELF_FORM = re.compile(r"^(?:(?:gcc|clang)(?:/te-poc|/anchor|/io-service|"
                      r"/remap|/restart)?|"
                      r"(?:variants|probes|k3/check/[a-z0-9][a-z0-9-]{0,31})/"
                      r"(?:gcc|clang)/[a-z0-9][a-z0-9.-]{0,63})/"
                      r"be-mvp-boot\.elf$")
EXPECT_FORM = re.compile(r"^[a-z0-9][a-z0-9.-]{0,63}\.json$")
SHA_FORM = re.compile(r"^[0-9a-f]{64}$")
# The outputs of images.sha256 that name the commit they were built from
# (mvp/README.md, item 143): the reference manifests that check makes for
# the board, each with its source commit (tools/gen-reference.py), and
# their pins, each the manifest's SHA-256. The list keeps them, and
# --compare-bundles sets them aside between bundles of two commits.
COMMIT_NAMED = re.compile(r"^k3/check/references/(?:gcc|clang)/"
                          r"[a-z0-9][a-z0-9.-]{0,63}\.(?:json|sha256)$")
VERDICTS = {"0": "PASS", "1": "FAIL", "3": "REFUSED", "4": "STOP"}
# M9's log (planning/mvp-m9-plan.md, D-3, D-4; mvp/docs/log-profile.md, 3.2,
# 5.2, 5.3): the export's and the reference's schemas, and the run classes;
# every class but pre-measurement logs.
EXPORT_SCHEMA = "be-mvp-log-v1"
REFERENCE_SCHEMA = "be-mvp-log-reference-v1"
RUN_CLASSES = ("complete", "pre-measurement", "gate-fail",
               "self-report-flip", "post-launch-failure")


class Refused(Exception):
    """An input the bundle cannot be made from."""


class Stale(Refused):
    """An attempt judged against a reference BUILD no longer holds."""


def sha(data):
    return hashlib.sha256(data).hexdigest()


def file_sha(path):
    return sha(pathlib.Path(path).read_bytes())


def rewriter(home, code_names=False):
    """The repository root and HOME to <repo> and <home>; with CODE_NAMES
    (the development bundle and a board record), then each ssh target's
    user@host to <board-ssh> and each IPv4 literal to <ip> (Plan revision
    M4-A.1). tools/rc-record.py keeps the prefixes alone."""
    pairs = [(str(REPO).encode(), b"<repo>")]
    if home and home not in ("/", str(REPO)) and len(home) > 1:
        pairs.append((home.encode(), b"<home>"))
    # The longest prefix first, so the repository takes its own token.
    pairs.sort(key=lambda pair: len(pair[0]), reverse=True)
    names = CODE_NAMES if code_names else ()

    def rewrite(data):
        for prefix, token in pairs:
            data = data.replace(prefix, token)
        for pattern, token in names:
            data = pattern.sub(token, data)
        return data
    return rewrite


def rewrite_files(directory, rewrite):
    """Every file under DIRECTORY but its manifest through REWRITE, in place:
    B0's copies and excerpts, which its retention rewrites with the prefixes
    alone."""
    for path in bundle_files(directory):
        data = path.read_bytes()
        new = rewrite(data)
        if new != data:
            path.write_bytes(new)


class Writer:
    """Files under one directory, each rewritten as it is written."""

    def __init__(self, out, rewrite):
        self.out = out
        self.rewrite = rewrite

    def write(self, relative, data):
        path = self.out / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(self.rewrite(data))

    def text(self, relative, text):
        self.write(relative, text.encode("utf-8"))

    def copy(self, relative, source):
        self.write(relative, pathlib.Path(source).read_bytes())


def bundle_files(directory):
    """Every file but the top-level manifest, in B0's (path) order."""
    return sorted(path for path in directory.rglob("*")
                  if path.is_file() and path != directory / "MANIFEST.sha256")


def write_manifest(directory):
    files = bundle_files(directory)
    lines = [f"{file_sha(path)}  {path.relative_to(directory)}"
             for path in files]
    (directory / "MANIFEST.sha256").write_text("\n".join(lines) + "\n",
                                               encoding="ascii")
    return len(files)


def verify(directory):
    """Findings: listed files missing or changed, unlisted files."""
    manifest = directory / "MANIFEST.sha256"
    if not manifest.is_file():
        return [f"{manifest} is missing"]
    listed, findings = {}, []
    for number, line in enumerate(manifest.read_text(
            encoding="utf-8").splitlines(), 1):
        match = re.fullmatch(r"([0-9a-f]{64})  (\S.*)", line)
        if not match or match.group(2) in listed:
            findings.append(f"manifest line {number} is malformed")
            continue
        listed[match.group(2)] = match.group(1)
    actual = {str(path.relative_to(directory)): file_sha(path)
              for path in bundle_files(directory)}
    for name in sorted(set(listed) - set(actual)):
        findings.append(f"{name} is listed but missing")
    for name in sorted(set(actual) - set(listed)):
        findings.append(f"{name} is not listed")
    for name in sorted(set(listed) & set(actual)):
        if listed[name] != actual[name]:
            findings.append(f"{name} has changed")
    return findings


def run(command, environment=None):
    """A fixed tool's output and status, never raising on its status."""
    result = subprocess.run(command, capture_output=True, text=True,
                            env=environment, check=False)
    return result.returncode, result.stdout + result.stderr


def clean_environment(**extra):
    environment = {"PATH": "/usr/bin", "LC_ALL": "C", "LANG": "C",
                   "HOME": os.environ.get("HOME", "/")}
    environment.update(extra)
    return environment


def tool_record():
    status, output = run([sys.executable, "-B", str(LOCK_TOOL), "check"],
                         clean_environment())
    return status, f"{output.rstrip()}\nstatus={status}\n"


def source_state():
    """The source commit and how many paths differ from it."""
    environment = clean_environment(GIT_OPTIONAL_LOCKS="0")
    status, commit = run([GIT, "-C", str(REPO), "rev-parse", "HEAD"],
                         environment)
    commit = commit.strip() if status == 0 else "none"
    status, changes = run([GIT, "-C", str(REPO), "status", "--porcelain=v1"],
                          environment)
    if status != 0:
        return commit, "unknown"
    changed = len([line for line in changes.splitlines() if line])
    return commit, "clean" if changed == 0 else f"dirty changed={changed}"


def image_manifest(build, remap=(REMAP_TESTS, REMAP_CASES),
                   restart=(RESTART_TESTS, RESTART_CASES),
                   anchor=(ANCHOR_TESTS,)):
    """(SHA-256, path relative to BUILD) of every image, firmware binary,
    guest input, and deterministic partition output, and of every output
    that check makes for the board under k3/check/ (M11-B); io-service's
    test images among the images (M15-3f), and remap's (M16), restart's
    (M18), and anchor's test rows' (item 191): those of each row of its
    declaration REMAP, RESTART, or ANCHOR (tests, cases; tests), and no
    other. A build that made no rows of anchor's lists none of theirs,
    and is not refused for it here: a board record may be made before
    check makes them."""
    families = [(family, sorted(set((lister(build, *declared) or {})
                                    .values())))
                for family, lister, declared in (
                    ("remap-tests", remap_test_runs, remap),
                    ("restart-tests", restart_test_runs, restart),
                    ("anchor-tests", anchor_test_runs, anchor))]
    paths = []
    for toolchain in TOOLCHAINS:
        directories = [build / toolchain] + [build / toolchain / name
                                             for name in scenario_images(
                                                 build)]
        for kind in ("variants", "probes"):
            directories += sorted(path for path in (build / kind / toolchain).glob("*")
                                  if path.is_dir())
        # M15-3f: io-service's test images (make io-test-image-check).
        directories += sorted(path for path in
                              (build / toolchain / "io-tests").glob("*")
                              if path.is_dir())
        # M16: remap's (make remap-test-image-check), gcc's alone; M18:
        # restart's (make restart-test-image-check), likewise; item 191:
        # anchor's rows' (make anchor-test-image-check), likewise.
        for family, rows in families:
            own = rows * (toolchain == "gcc")
            stale = sorted({path.name for path in (
                build / toolchain / family).glob("*") if path.is_dir()}
                - set(own))
            if stale:
                raise Refused(f"BUILD's {toolchain}/{family} holds "
                              f"{stale[0]}, which is no row of tests.json (a "
                              "row removed since a build that was not "
                              "cleaned); remove it, or make -C mvp clean")
            directories += [build / toolchain / family / row for row in own]
        for directory in directories:
            paths += [directory / name for name in IMAGE_NAMES
                      if (directory / name).is_file()]
    for pattern in GUEST_PATTERNS:
        paths += sorted((build / "guest").glob(pattern))
    firmware = build / FIRMWARE_IMAGE
    if not firmware.is_file():
        raise Refused(f"{firmware} is missing; run make -C mvp firmware")
    paths.append(firmware)
    if (build / FIRMWARE_NB_IMAGE).is_file():
        paths.append(build / FIRMWARE_NB_IMAGE)
    # M11-5: descriptors and their detached authority sections, each
    # backend's source/tree/table, and the path-free GCC/Clang checker
    # records. The fresh QEMU base dumps are deliberately excluded: their
    # rng-seed differs, while partition-base-check compares their normalized
    # form with the committed base trees.
    required = [build / "gen" / "partition",
                build / "records" / "partition"] + [
                    build / "partition" / name for name in (
                        "two-guests", "te-poc", "anchor")]
    missing = [str(path) for path in required if not path.is_dir()]
    if missing:
        raise Refused("partition-check outputs are missing: " +
                      ", ".join(missing))
    for directory in required[:2]:
        paths += sorted(path for path in directory.rglob("*")
                        if path.is_file())
    for scenario_name in ("two-guests",) + scenario_images(build):
        directory = build / "partition" / scenario_name
        paths += sorted(path for path in directory.rglob("*")
                        if path.is_file())
    paths += sorted(path for path in (build / "k3" / "check").rglob("*")
                    if path.is_file())
    if not any(path.name == "be-mvp-boot.img" for path in paths):
        raise Refused(f"no boot image under {build}")
    return [(file_sha(path), str(path.relative_to(build))) for path in paths]


def scenario(build, generated="gen"):
    """A generated scenario (BUILD/GENERATED): its name, its source, its
    expectations, and, for a v2 scenario, {file name: (path, SHA-256)} of
    its policy and authority report, each bound to SCENARIO.txt."""
    expect_dir = build / generated / "expect"
    try:
        listing = (expect_dir / "SCENARIO.txt").read_text(
            encoding="ascii").splitlines()
    except OSError as error:
        raise Refused(f"no generated scenario ({error})") from error
    match = re.fullmatch(r"scenario ([a-z0-9][a-z0-9-]*) sha256=([0-9a-f]{64})",
                         listing[0] if listing else "")
    if not match:
        raise Refused(f"{expect_dir}/SCENARIO.txt starts {listing[:1]!r}")
    source = MVP_DIR / "scenarios" / match.group(1) / "scenario.json"
    if not source.is_file() or file_sha(source) != match.group(2):
        raise Refused(f"{source} is not the scenario the expectations came "
                      "from; run make -C mvp scenario")
    inputs = {}
    for line in listing[1:]:
        named = re.fullmatch(r"(policy|report) ([a-z0-9.-]+) "
                             r"sha256=([0-9a-f]{64})(?: config=[0-9a-f]{64})?",
                             line)
        if not named:
            continue
        path = source.parent / named.group(2) if named.group(1) == "policy" \
            else build / generated / named.group(2)
        if not path.is_file() or file_sha(path) != named.group(3):
            raise Refused(f"{path} is not the {named.group(1)} SCENARIO.txt "
                          "names; run make -C mvp check")
        inputs[named.group(2)] = (path, named.group(3))
    expectations = sorted(expect_dir.glob("*"))
    return match.group(1), source, expectations, inputs


def scenario_images(build):
    """SCENARIO_IMAGES, and each optional one whose expectations BUILD
    generated."""
    return SCENARIO_IMAGES + tuple(
        name for name in OPTIONAL_SCENARIO_IMAGES
        if (build / "gen" / name / "expect" / "SCENARIO.txt").is_file())


def scenarios(build):
    """M0's two-guests (BUILD/gen), M1's te-poc (BUILD/gen/te-poc), M2's
    anchor (BUILD/gen/anchor), M15's io-service (BUILD/gen/io-service),
    M16's remap (BUILD/gen/remap), and M18's restart (BUILD/gen/restart),
    each where BUILD generated it."""
    return [scenario(build)] + [scenario(build, f"gen/{name}")
                                for name in scenario_images(build)]


def write_scenario(writer, generated, base):
    """Each scenario under BASE/scenario/, two-guests at the top as in M0,
    every other in its own directory; its bundle.txt lines."""
    out = []
    for index, (name, source, expectations, inputs) in enumerate(generated):
        directory = f"{base}scenario/" + (f"{name}/" if index else "")
        writer.copy(f"{directory}scenario.json", source)
        for path in expectations:
            writer.copy(f"{directory}expect/{path.name}", path)
        for file_name, (path, _) in sorted(inputs.items()):
            writer.copy(f"{directory}{file_name}", path)
        out.append(f"scenario={name} scenario_sha256={file_sha(source)}" +
                   "".join(f" {file_name}={digest}" for file_name,
                           (_, digest) in sorted(inputs.items())))
    return out


def write_tools(writer, base):
    status, record = tool_record()
    writer.text(f"{base}tool-record.txt", record)
    writer.copy(f"{base}tool-lock.conf", LOCK)
    return status


def manifest_text(images):
    return "".join(f"{digest}  {path}\n" for digest, path in images)


def read_manifest(path):
    entries = {}
    for number, line in enumerate(pathlib.Path(path).read_text(
            encoding="utf-8").splitlines(), 1):
        match = re.fullmatch(r"([0-9a-f]{64})  (\S+)", line)
        if not match or match.group(2) in entries:
            raise Refused(f"{path} line {number} is malformed")
        entries[match.group(2)] = match.group(1)
    if not entries:
        raise Refused(f"{path} lists no image")
    return entries


def compare_images(host, other):
    """One line per image, and whether every image is byte-identical."""
    left, right = read_manifest(host), read_manifest(other)
    lines, same = [], 0
    for path in sorted(set(left) | set(right)):
        if path not in right:
            lines.append(f"missing-in-other {path} host={left[path]}")
        elif path not in left:
            lines.append(f"missing-on-host {path} other={right[path]}")
        elif left[path] != right[path]:
            lines.append(f"differs {path} host={left[path]} "
                         f"other={right[path]}")
        else:
            same += 1
            lines.append(f"same {path} {left[path]}")
    differing = len(lines) - same
    lines.append(f"BE_MVP_IMAGE_IDENTITY: {'FAIL' if differing else 'PASS'} "
                 f"images={len(lines)} same={same} differing={differing}")
    return differing == 0, lines


def bundle_commit(bundle):
    """The source commit of a development bundle that verifies."""
    findings = verify(bundle)
    if findings:
        raise Refused(f"{bundle} does not verify: {findings[0]}")
    fields = dict(line.split("=", 1) for line in (
        bundle / "bundle.txt").read_text(encoding="utf-8").splitlines()
                  if "=" in line)
    if fields.get("kind") != "development" or \
            not COMMIT_FORM.fullmatch(fields.get("source_commit", "")):
        raise Refused(f"{bundle} is not a development bundle with its "
                      "source commit")
    return fields["source_commit"]


def compare_bundles(first, second):
    """One line per output of two development bundles' lists, and whether
    none differs. Where the bundles' commits differ, an output in both
    lists that COMMIT_NAMED marks is set aside (`aside`), whatever its
    digests; anything else not the same differs. Two builds made at one
    path alone compare: an ELF file, and each table that binds one, names
    the build's directory (mvp/README.md, items 77 and 143)."""
    commits = [bundle_commit(bundle) for bundle in (first, second)]
    left, right = (read_manifest(bundle / "images.sha256")
                   for bundle in (first, second))
    lines, counts = [], {"same": 0, "aside": 0}
    for path in sorted(set(left) | set(right)):
        if path in left and path in right and \
                commits[0] != commits[1] and COMMIT_NAMED.match(path):
            kind = "aside"
        elif path not in right:
            kind = "missing-in-second"
        elif path not in left:
            kind = "missing-in-first"
        else:
            kind = "same" if left[path] == right[path] else "differs"
        counts[kind] = counts.get(kind, 0) + 1
        lines.append(f"{kind} {path} first={left.get(path, '-')} "
                     f"second={right.get(path, '-')}")
    differing = len(lines) - counts["same"] - counts["aside"]
    lines.append(f"BE_MVP_IMAGE_LISTS: {'FAIL' if differing else 'PASS'} "
                 f"outputs={len(lines)} same={counts['same']} "
                 f"aside={counts['aside']} differing={differing} "
                 f"first={commits[0][:12]} second={commits[1][:12]}")
    return differing == 0, lines


# ------------------------------------------------------- development bundle
@functools.cache
def io_judge():
    """The judge (IO_JUDGE, tests/check-io.py) as a module, loaded once."""
    spec = importlib.util.spec_from_file_location("mvp_check_io", IO_JUDGE)
    judge = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(judge)
    return judge


def test_runs(build, tests=IO_TESTS, cases=IO_CASES):
    """M15-3f: {run: its row} of io-service's test rows (TESTS), each
    hooked test's Smepmp run among them where its row declares one, the
    declaration loaded by the judge's own loader (load_tests()), which
    holds it to the list of the design's cases CASES; or None where BUILD
    has no io-service (the CHERI variant's), whose check makes no test
    runs."""
    if "io-service" not in scenario_images(build):
        return None
    judge, runs = io_judge(), {}
    try:
        for name, row in judge.load_tests(tests, cases)[1].items():
            for run in (name, name + SMEPMP_RUN)[
                    :1 + (row.get("smepmp") is True)]:
                if not NAME_FORM.match(run) or run in runs:
                    raise ValueError(f"the run {run!r}")
                runs[run] = name
    except (judge.Refused, OSError, ValueError, KeyError, TypeError,
            AttributeError) as error:
        raise Refused(f"{tests} is not a declaration that the judge loads "
                      f"({error})") from error
    return runs


@functools.cache
def remap_judge():
    """The judge (REMAP_JUDGE, tests/check-remap.py) as a module, loaded
    once."""
    spec = importlib.util.spec_from_file_location("mvp_check_remap",
                                                  REMAP_JUDGE)
    judge = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(judge)
    return judge


def remap_test_runs(build, tests=REMAP_TESTS, cases=REMAP_CASES):
    """M16: {run: its row} of remap's test rows (TESTS), each on its
    machines (NAME, then NAME-smepmp), the declaration loaded by the
    judge's own loader (load_tests()), which holds it to the list of 5.3's
    cases CASES; or None where BUILD has no remap (the CHERI variant's)."""
    if "remap" not in scenario_images(build):
        return None
    judge, runs = remap_judge(), {}
    try:
        for name, row in judge.load_tests(tests, REMAP_HEADER, cases).items():
            for run in (name, name + SMEPMP_RUN)[:len(row["machines"])]:
                if not NAME_FORM.match(run) or run in runs:
                    raise ValueError(f"the run {run!r}")
                runs[run] = name
    except (judge.Refused, OSError, ValueError, KeyError, TypeError,
            AttributeError) as error:
        raise Refused(f"{tests} is not a declaration that the judge loads "
                      f"({error})") from error
    return runs


@functools.cache
def restart_judge():
    """The judge (RESTART_JUDGE, tests/check-restart.py) as a module, loaded
    once."""
    spec = importlib.util.spec_from_file_location("mvp_check_restart",
                                                  RESTART_JUDGE)
    judge = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(judge)
    return judge


def restart_test_runs(build, tests=RESTART_TESTS, cases=RESTART_CASES):
    """M18: {run: its row} of restart's test rows (TESTS), each on its
    machines (NAME on k3-like, then NAME-smepmp, NAME-rva23, or NAME-plic),
    the declaration loaded by the judge's own loader (load_tests()), which
    holds it to the list of 5.3's cases CASES; or None where BUILD has no
    restart (the CHERI variant's)."""
    if "restart" not in scenario_images(build):
        return None
    judge, runs = restart_judge(), {}
    try:
        for name, row in judge.load_tests(tests, RESTART_HEADER,
                                          cases).items():
            for machine in row["machines"]:
                run = name if machine == "k3-like" else \
                    f"{name}-{machine.removeprefix('k3-like-')}"
                if not NAME_FORM.match(run) or run in runs:
                    raise ValueError(f"the run {run!r}")
                runs[run] = name
    except (judge.Refused, OSError, ValueError, KeyError, TypeError,
            AttributeError) as error:
        raise Refused(f"{tests} is not a declaration that the judge loads "
                      f"({error})") from error
    return runs


@functools.cache
def anchor_judge():
    """The rows' judge (ANCHOR_JUDGE, tests/check-mgmt.py) as a module,
    loaded once."""
    spec = importlib.util.spec_from_file_location("mvp_check_mgmt",
                                                  ANCHOR_JUDGE)
    judge = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(judge)
    return judge


def anchor_test_runs(build, tests=ANCHOR_TESTS):
    """Item 191: {run: its row} of anchor's test rows (TESTS), each on
    k3-like (NAME), the declaration loaded by the judge's own loader
    (load_tests(), which holds each name to its form); or None where
    BUILD made no rows (it has no gen/anchor/tests), as
    restart_test_runs() gives None where BUILD has no restart. That a
    build with restart may not lack the rows is development()'s rule,
    not this function's: image_manifest() calls this function for every
    record, and a board record may be made from a build in which check
    has not yet made the rows (the board tools' dry run, run-tool-check,
    comes before them)."""
    if not (build / "gen" / "anchor" / "tests").is_dir():
        return None
    judge = anchor_judge()
    try:
        return {name: name for name in judge.load_tests(
            tests, ANCHOR_TEST_HEADER)}
    except (judge.Refused, OSError, ValueError, KeyError, TypeError,
            AttributeError) as error:
        raise Refused(f"{tests} is not a declaration that the judge loads "
                      f"({error})") from error


def remap_counts(path, tests, cases, expect, own, test_suite, rewrite):
    """M16: the counts' record at PATH (tests/check-remap.py counts) held
    to this tree and to the bundle, read a second time apart from the
    judge's counts: its head the schema and the SHA-256 of TESTS, CASES,
    and remap's expectation EXPECT; then exactly the lines that this
    function derives itself, in order: a changes line for each of remap's
    own runs (the judge's OWN_RUNS), with the number of EXPECT's changes
    and that run's one attempt that passed in OWN (the ordinary suite: its
    directory and attempts); for each case of CASES in its order, for each
    of its pairs, a failure line for each test and a paired line for each
    of the pair's controls, each naming that row's one attempt that passed
    in TEST_SUITE (every attempt of a remap run is judged: remap_row());
    each attempt by the SHA-256 of its judge's record, which the bundle's
    REWRITE leaves as it is; and the last line, BE_MVP_REMAP_COUNTS: with
    both totals. Its last line."""
    judge = remap_judge()
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    if lines[:4] != [f"schema={judge.COUNTS_SCHEMA}"] + [
            f"{name}_sha256={file_sha(source)}" for name, source in (
                ("tests", tests), ("cases", cases), ("expect", expect))]:
        raise Refused(f"the remap counts' record is not this tree's: its "
                      f"head {lines[:4]!r}")

    def named(suite, toolchain, run):
        directory, attempts = suite
        passed = [item["stem"] for item in attempts if (
            item["toolchain"], item["run"], item["verdict"]) == (
                toolchain, run, "PASS")]
        if len(passed) != 1:
            raise Refused(f"the remap counts' run {toolchain}/{run} has "
                          f"{len(passed)} bundled attempts that passed, "
                          "where one is wanted")
        data = (directory / f"{passed[0]}.remap.txt").read_bytes()
        if rewrite(data) != data:
            raise Refused(f"the judge's record {passed[0]}.remap.txt is not "
                          "as the bundle holds it: its rewrite changes it")
        return f"{passed[0]} {sha(data)}"
    try:
        changes = len(judge.read_json(expect)["protocol"]["changes"])
        derived = [f"changes {changes} "
                   f"{named(own, toolchain, 'remap-' + machine)}"
                   for toolchain, machine in judge.OWN_RUNS]
        for case in judge.read_json(cases)["cases"]:
            for pair in case.get("pairs", []):
                for test in pair["tests"]:
                    derived += [f"failure {case['case']} {test} "
                                f"{named(test_suite, 'gcc', test)}"] + [
                        f"paired {case['case']} {test} "
                        f"{named(test_suite, 'gcc', control)}"
                        for control in pair["controls"]]
    except (judge.Refused, OSError, KeyError, TypeError, ValueError,
            AttributeError) as error:
        raise Refused(f"the remap counts cannot be derived from "
                      f"{expect.name} and {cases.name} ({error})") from error
    derived.append(f"BE_MVP_REMAP_COUNTS: changes="
                   f"{changes * len(judge.OWN_RUNS)} failures="
                   f"{sum(line.startswith('failure ') for line in derived)}")
    body = lines[4:]
    for number, (got, want) in enumerate(zip(
            body + [None] * (len(derived) - len(body)),
            derived + [None] * (len(body) - len(derived))), 5):
        if got != want:
            raise Refused(f"the remap counts' record's line {number} is "
                          f"{'no line' if got is None else repr(got)}, "
                          "where this tree and the bundle give "
                          f"{'no line' if want is None else repr(want)}")
    return derived[-1]


def io_counts(path, tests, cases, attempts):
    """M15-4: the counts' record at PATH (tests/check-io.py counts) held to
    this tree and to the bundle: its head the schema and the SHA-256 of
    TESTS, CASES, and the judge's description and test header; each run
    that a unit, apart, or none line names an attempt of ATTEMPTS that
    passed; its last line COUNTS_END. Its last line."""
    judge = io_judge()
    inputs = judge.repository_inputs()
    # A byte that is not UTF-8 is replaced, so that its line meets none of
    # the forms below.
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    if lines[:5] != [f"schema={judge.COUNTS_SCHEMA}"] + [
            f"{name}_sha256={file_sha(source)}" for name, source in (
                ("tests", tests), ("cases", cases), (
                    "description", inputs.description), (
                        "test_header", inputs.test_header))]:
        raise Refused(f"the counts' record is not this tree's: its head "
                      f"{lines[:5]!r}")
    passed = {attempt["stem"] for attempt in attempts
              if attempt["verdict"] == "PASS"}
    for words in map(str.split, lines):
        at = {"unit": 3, "apart": 3, "none": 2}.get("".join(words[:1]))
        if at and "".join(words[at:at + 1]) not in passed:
            raise Refused(f"the counts' record names "
                          f"{''.join(words[at:at + 1]) or 'no run'}, which "
                          f"is no bundled attempt that passed")
    last = lines[-1] if lines else ""
    if not COUNTS_END.fullmatch(last):
        raise Refused(f"the counts' record did not finish: {last!r}")
    return last


def restart_counts(path, tests, cases, expect, attempts):
    """M18-3f: the counts' record at PATH (tests/check-restart.py counts)
    held to this tree and to the bundle, as io_counts() holds io-service's:
    its head the schema and the SHA-256 of TESTS, CASES, and restart's
    expectation EXPECT, then the judge's rule; each line an apart line or
    a unit's (5.5's n, m, p, none, k, or j), each unit naming an attempt
    of ATTEMPTS (the ordinary suite's and restart's test suite's) that
    passed; its last line the judge's COUNTS_END. Its last line."""
    judge = restart_judge()
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    if lines[:5] != [f"schema={judge.COUNTS_SCHEMA}"] + [
            f"{name}_sha256={file_sha(source)}" for name, source in (
                ("tests", tests), ("cases", cases), ("expect", expect))] + [
                    judge.COUNTS_RULE]:
        raise Refused(f"the restart counts' record is not this tree's: its "
                      f"head {lines[:5]!r}")
    passed = {attempt["stem"] for attempt in attempts
              if attempt["verdict"] == "PASS"}
    for line in lines[5:-1]:
        words = line.split() or [""]
        if words[0] != "apart" and (words[0] not in (
                "n", "m", "p", "none", "k", "j") or len(words) < 2 or
                                    words[1] not in passed):
            raise Refused(f"the restart counts' record's line {line!r} is "
                          "no unit of a bundled attempt that passed")
    last = lines[-1] if lines else ""
    if not judge.COUNTS_END.fullmatch(last):
        raise Refused(f"the restart counts' record did not finish: "
                      f"{last!r}")
    return last


def restart_references(build, path, attempts, rewrite):
    """M18-4: the log references that the restart counts' record at PATH
    names, one for each n line (tests/check-restart.py's n_fields()): its
    row's BUILD/restart-tests/references/gcc/NAME.json, NAME the row whose
    test image the line's attempt ran among ATTEMPTS (restart's test
    suite's), held as references() holds a reference (its schema, its
    image NAME, its toolchain gcc, its run class), with its pin
    NAME.sha256, it and its pin as the bundle's REWRITE leaves them, and
    its SHA-256 the line's reference_sha256=, so that the bundle's copy is
    the file that the line names, and the one that judged the attempt (the
    log reference's SHA-256 in its capture check's record, STEM.result.json
    of restart's test suite, which the bundle holds). {NAME: its path}."""
    rows = {item["stem"]: RESTART_TEST_ELF_FORM.match(item["elf"]).group(1)
            for item in attempts}
    found = {}
    for words in map(str.split, path.read_text(
            encoding="utf-8", errors="replace").splitlines()):
        if words[:1] != ["n"]:
            continue
        stem = "".join(words[1:2])
        if stem not in rows:
            raise Refused(f"the restart counts' n line names "
                          f"{stem or 'no attempt'}, which is no attempt of "
                          "restart's test suite")
        name = rows[stem]
        reference = build / "restart-tests" / "references" / "gcc" / \
            f"{name}.json"
        if not reference.is_file():
            raise Refused(f"{stem}'s n line names {name}'s log reference, "
                          f"which BUILD lacks ({reference}); run make -C mvp "
                          "restart-test-check")
        data, pin = reference.read_bytes(), reference.with_suffix(".sha256")
        try:
            value = json.loads(data)
            form = (value["schema"], value["image"], value["toolchain"],
                    value["contract"]["run"] in RUN_CLASSES) == (
                        REFERENCE_SCHEMA, name, "gcc", True)
        except (ValueError, KeyError, TypeError):
            form = False
        if not form:
            raise Refused(f"{reference} is not gcc/{name}'s log reference "
                          f"({REFERENCE_SCHEMA})")
        if not pin.is_file() or pin.read_bytes() != \
                f"{sha(data)}  {reference.name}\n".encode("ascii"):
            raise Refused(f"{pin} is not the pin of {reference.name}; run "
                          "make -C mvp restart-test-check")
        if any(rewrite(item) != item for item in (data, pin.read_bytes())):
            raise Refused(f"the log reference {reference.name} is not as the "
                          "bundle holds it: its rewrite changes it")
        if f"reference_sha256={sha(data)}" not in words:
            raise Refused(f"BUILD's {reference.name} is not the log reference "
                          f"that {stem}'s n line names (reference_sha256=); "
                          "run make -C mvp restart-test-check")
        result = build / "qemu" / RESTART_TEST_SUITE[0] / f"{stem}.result.json"
        try:
            judged = json.loads(result.read_bytes())["log"]["reference"]
        except (OSError, ValueError, KeyError, TypeError):
            judged = None
        if judged != sha(data):
            raise Refused(f"BUILD's {reference.name} is not the log reference "
                          f"that judged {stem} ({result.name}: {judged}); run "
                          "make -C mvp restart-test-check")
        found[name] = reference
    return found


def qemu_attempts(build, runs=None, images=(), facts=None):
    """The suite's attempts, each bound to its image now; with RUNS
    (test_runs(), remap_test_runs(), restart_test_runs(),
    anchor_test_runs()) and FACTS (IO_TEST_SUITE, REMAP_TEST_SUITE,
    RESTART_TEST_SUITE, ANCHOR_TEST_SUITE), a test suite's (M15-3f, M16,
    M18, item 191): its runs exactly
    RUNS, each attempt's boot ELF its row's test image at its SHA-256 in
    IMAGES (image_manifest()), every attempt judged (FACTS' judge), and a
    hooked image's record its plan's (breach_row())."""
    tests = runs is not None
    name, form, target, judge = facts or ("suite", ELF_FORM, "qemu-test",
                                          None)
    suite = build / "qemu" / name
    try:
        summary = (suite / "summary.txt").read_text(encoding="utf-8")
        table = (suite / "attempts.tsv").read_text(encoding="utf-8")
    except OSError as error:
        raise Refused(f"no QEMU {'test ' * tests}suite ({error}); run make "
                      f"-C mvp {target}") from error
    last = summary.splitlines()[-1] if summary.strip() else ""
    if not re.fullmatch(r"BE_MVP_QEMU: (?:PASS|FAIL) runs=\d+ attempts=\d+ "
                        r"refused=\d+(?: failed=\d+)?", last):
        raise Refused(f"the QEMU suite did not finish: {last!r}")
    rows = [line.split("\t") for line in table.splitlines()]
    if not rows or tuple(rows[0]) != ATTEMPT_COLUMNS:
        raise Refused("attempts.tsv lacks the columns "
                      + " ".join(ATTEMPT_COLUMNS))
    attempts, digests, listed = [], {}, {path: digest
                                         for digest, path in images}
    for row in rows[1:]:
        if len(row) != len(ATTEMPT_COLUMNS):
            raise Refused(f"attempts.tsv row {row!r}")
        attempt = dict(zip(ATTEMPT_COLUMNS, row))
        if attempt["toolchain"] not in TOOLCHAINS or \
                not NAME_FORM.match(attempt["run"]) or \
                not attempt["attempt"].isdigit() or \
                not form.match(attempt["elf"]) or \
                not SHA_FORM.match(attempt["elf_sha256"]):
            raise Refused(f"attempts.tsv row {row!r} is not of its form")
        elf = attempt["elf"]
        if tests:
            # A declared run's, its ELF its row's test image as the
            # image manifest lists it.
            if attempt["run"] not in runs:
                raise Refused(f"the test run {attempt['run']} is not a run "
                              f"of {IO_TESTS.name}'s rows")
            if form.match(elf).group(1) != runs.get(attempt["run"]):
                raise Refused(f"the test run {attempt['run']} ran {elf}, "
                              f"not its row's image")
            digests[elf] = listed.get(elf, "missing")
        elif elf not in digests:
            path = build / elf
            digests[elf] = file_sha(path) if path.is_file() else "missing"
        if digests[elf] != attempt["elf_sha256"]:
            raise Refused(f"{attempt['toolchain']}/{attempt['run']} ran "
                          f"{elf} {attempt['elf_sha256'][:12]}, which is "
                          f"{digests[elf][:12]} now; run make -C mvp {target}")
        stem = f"{attempt['toolchain']}-{attempt['run']}.{attempt['attempt']}"
        for suffix in ATTEMPT_FILES:
            if not (suite / f"{stem}.{suffix}").is_file():
                raise Refused(f"{stem}.{suffix} is missing")
        boundary_row(attempt, row, suite / f"{stem}.boundary.txt")
        attempt["stem"] = stem
        attempt["breach"] = breach_row(build, attempt, row, suite, tests)
        attempt["halt"] = halt_row(build, attempt, row, suite)
        attempt["io"] = io_row(attempt, row, suite, judge is io_row)
        attempt["remap"] = remap_row(attempt, row, suite, judge is remap_row)
        attempt["restart"] = restart_row(attempt, row, suite,
                                         judge is restart_row)
        attempt["mgmt"] = mgmt_row(attempt, row, suite, judge is mgmt_row)
        attempts.append(attempt)
    if not attempts:
        raise Refused("attempts.tsv has no attempt")
    missing = sorted(set(runs or ()) - {item["run"] for item in attempts})
    if missing:
        raise Refused(f"the test suite has no run of {', '.join(missing)}; "
                      f"run make -C mvp {target}")
    return suite, summary, attempts


def breach_row(build, attempt, row, suite, planned=False):
    """M11-7: an attempt of a breach image (its plan beside its ELF) has its
    hook record, which names the image and the attempt's boundary, or says
    the run could not be judged; where PLANNED (a test suite, io-service's
    or remap's), the plan's own boundary, which is an OFF control's off under
    its run's on, its harts unconfined. Returns the plan, or None."""
    plan = (build / attempt["elf"]).parent / BREACH_PLAN
    if not plan.is_file():
        return None
    record = suite / f"{attempt['stem']}.breach.txt"
    if not record.is_file():
        raise Refused(f"{attempt['stem']}.breach.txt is missing")
    text = record.read_text(encoding="utf-8")
    last = text.splitlines()[-1] if text.strip() else ""
    boundary = attempt["boundary"]
    if planned:
        try:
            boundary = json.loads(plan.read_text(encoding="utf-8"))[
                "boundary"]
        except (ValueError, KeyError, TypeError) as error:
            raise Refused(f"{plan} names no boundary ({error})") from error
    match = BREACH_LINE.fullmatch(last)
    if match and match.groups() != (plan.parent.name, boundary) \
            or not match and not BREACH_UNJUDGED.fullmatch(last):
        raise Refused(f"attempts.tsv row {row!r} and its breach record "
                      f"{record.name} do not agree")
    return plan


def halt_row(build, attempt, row, suite):
    """M11-B: whether an attempt's run has the halt mark in its expectation
    under k3/check. If so, its halt record names that image or says that
    the run could not be judged; if not, it has none."""
    marked = [json.loads(path.read_text(encoding="utf-8")) for path in
              build.glob(f"k3/check/**/expect/{attempt['run']}.json")]
    marked = [value.get("image") for value in marked if "halt" in value]
    record = suite / f"{attempt['stem']}.halt.txt"
    text = record.read_text(encoding="utf-8") if record.is_file() else ""
    last = text.splitlines()[-1] if text.strip() else ""
    match = re.fullmatch(r"BE_MVP_HALT: (?:PASS|FAIL) image=(\S+) "
                         r"boundary=off .*", last)
    if marked and (match and [match.group(1)] != marked or not match and
                   not last.startswith("BE_MVP_HALT: FAIL ")) or \
            not marked and record.exists():
        raise Refused(f"attempts.tsv row {row!r} and its halt record "
                      f"{record.name} do not agree")
    return bool(marked)


def io_row(attempt, row, suite, tests=False):
    """M15-3f: an attempt of an io-service run has its judge's record,
    whose last line is BE_MVP_IO:'s; no other attempt has one. In
    io-service's test suite (TESTS) every attempt has one, and an UNMET
    verdict (planning/mvp-m15-design.md, 5.2 item 7) is admitted there
    alone."""
    record = suite / f"{attempt['stem']}.io.txt"
    judged = tests or attempt["run"].startswith("io-service")
    text = record.read_text(encoding="utf-8") if record.is_file() else ""
    last = text.splitlines()[-1] if text.strip() else ""
    if judged and not (IO_TEST_LINE if tests else IO_LINE).fullmatch(last) \
            or not judged and record.exists():
        raise Refused(f"attempts.tsv row {row!r} and its judge's record "
                      f"{record.name} do not agree")
    return judged


def remap_row(attempt, row, suite, tests=False):
    """M16: an attempt of a remap run, and in remap's test suite (TESTS)
    every attempt, has its judge's record, whose last line is
    BE_MVP_REMAP:'s: PASS where the attempt was written PASS, UNMET where
    it was written UNMET, and any of the three otherwise; no other attempt
    has one."""
    record = suite / f"{attempt['stem']}.remap.txt"
    judged = tests or attempt["run"].startswith("remap")
    text = record.read_text(encoding="utf-8") if record.is_file() else ""
    last = text.splitlines()[-1] if text.strip() else ""
    written = attempt["verdict"]
    if judged and not (REMAP_LINE.fullmatch(last) and (
            written not in ("PASS", "UNMET") or
            last.startswith(f"BE_MVP_REMAP: {written} "))) or \
            not judged and record.exists():
        raise Refused(f"attempts.tsv row {row!r} and its judge's record "
                      f"{record.name} do not agree")
    return judged


def restart_row(attempt, row, suite, tests=False):
    """M18: an attempt of a restart run, and in restart's test suite
    (TESTS) every attempt, has its judge's record, whose last line is
    BE_MVP_RESTART:'s: PASS where the attempt was written PASS, MARGIN
    where it was written MARGIN (M18-3c), and any of the three otherwise;
    no other attempt has one."""
    record = suite / f"{attempt['stem']}.restart.txt"
    judged = tests or attempt["run"].startswith("restart")
    text = record.read_text(encoding="utf-8") if record.is_file() else ""
    last = text.splitlines()[-1] if text.strip() else ""
    written = attempt["verdict"]
    if judged and not (RESTART_LINE.fullmatch(last) and (
            written not in ("PASS", "MARGIN") or
            last.startswith(f"BE_MVP_RESTART: {written} "))) or \
            not judged and record.exists():
        raise Refused(f"attempts.tsv row {row!r} and its judge's record "
                      f"{record.name} do not agree")
    return judged


def mgmt_row(attempt, row, suite, tests=False):
    """Item 191: in anchor's test suite (TESTS) every attempt has its
    judge's record (tests/check-mgmt.py judge), whose first line names the
    attempt's run and its kind (a t- run's test, a c- run's control) and
    whose last line is BE_MVP_MGMT:'s, PASS with no finding where the
    attempt was written PASS; no other attempt has one."""
    record = suite / f"{attempt['stem']}.mgmt.txt"
    text = record.read_text(encoding="utf-8") if record.is_file() else ""
    lines = text.splitlines() or [""]
    kind = "kind=test" if attempt["run"].startswith("t-") else "kind=control"
    if tests and not (MGMT_LINE.fullmatch(lines[-1]) and lines[0].split()[
            :3] == ["row", attempt["run"], kind] and (
                attempt["verdict"] != "PASS" or
                lines[-1] == "BE_MVP_MGMT: PASS findings=0")) or \
            not tests and record.exists():
        raise Refused(f"attempts.tsv row {row!r} and its judge's record "
                      f"{record.name} do not agree")
    return tests


# A test suite's facts for qemu_attempts(): its directory under BUILD/qemu,
# its images' ELF form, the make target that makes it, and its judge.
IO_TEST_SUITE = ("io-tests", TEST_ELF_FORM, "io-test-check", io_row)
REMAP_TEST_SUITE = ("remap-tests", REMAP_TEST_ELF_FORM, "remap-test-check",
                    remap_row)
RESTART_TEST_SUITE = ("restart-tests", RESTART_TEST_ELF_FORM,
                      "restart-test-check", restart_row)
ANCHOR_TEST_SUITE = ("anchor-tests", ANCHOR_TEST_ELF_FORM,
                     "anchor-test-check", mgmt_row)


def boundary_row(attempt, row, record, table="attempts.tsv"):
    """M11-7: an attempt's boundary columns (in TABLE) and record agree:
    on, with a PMP mode, a device tree, a step (M11-8), and check-boundary's
    line in that mode and naming that step, which it takes from the run's
    expectation; or off, with none, and the NOT-APPLICABLE line."""
    text = record.read_text(encoding="utf-8")
    last = text.splitlines()[-1] if text.strip() else ""
    on = attempt["boundary"] == "on" and \
        attempt["pmp_mode"] in ("plain", "smepmp") and \
        SHA_FORM.match(attempt["dtb_sha256"]) and \
        attempt["control_hart"] in CONTROL_STEPS
    off = (attempt["boundary"], attempt["pmp_mode"], attempt["dtb_sha256"],
           attempt["control_hart"]) == ("off", "-", "-", "-")
    match = BOUNDARY_ON.fullmatch(last)
    if not (on and match and match.groups() == (attempt["pmp_mode"],
                                                attempt["control_hart"])) \
            and not (off and text == NOT_APPLICABLE):
        raise Refused(f"{table} row {row!r} and its boundary record "
                      f"{last!r} do not agree")


def boundary_trees(attempts, images):
    """Each boundary-on attempt's device tree among the partition outputs,
    and the board's under k3/check/ (M11-B), that images.sha256 lists."""
    trees = {digest for digest, path in images
             if path.startswith(("partition/", "k3/check/")) and
             path.endswith(".dtb")}
    for attempt in attempts:
        if attempt["boundary"] == "on" and attempt["dtb_sha256"] not in trees:
            raise Refused(f"{attempt['stem']} ran a device tree "
                          f"{attempt['dtb_sha256'][:12]} that no partition "
                          f"output has")


def no_boundary_attempts(suite, attempts, generated):
    """M11-7 (D-10's negative 1): the stems of the attempts whose
    expectation's boundary section names the firmware without the boundary
    extension ("firmware": "no-boundary"), each expectation found by its
    capture checker record's image among the generated ones (an image with
    none declares no firmware). The records are log_export()'s, checked."""
    known = expectations(generated)
    stems = []
    for attempt in attempts:
        record = json.loads((suite / f"{attempt['stem']}.result.json")
                            .read_text(encoding="utf-8"))
        entry = known.get(f"{record['expect']['image']}.json")
        if entry is None:
            continue
        try:
            boundary = json.loads(entry[0].read_text(
                encoding="utf-8")).get("boundary") or {}
            firmware = boundary.get("firmware")
        except (ValueError, AttributeError) as error:
            raise Refused(f"{attempt['stem']}: expectation {entry[0].name} "
                          f"is malformed ({error})") from error
        if firmware == "no-boundary":
            stems.append(attempt["stem"])
    return stems


def session_attempts(build):
    """M7-4's typed sessions: (their directory, the summary, every attempt,
    each bound to its image now)."""
    root = build / "qemu"
    try:
        summary = (root / "sessions.txt").read_text(encoding="utf-8")
        table = (root / "sessions.tsv").read_text(encoding="utf-8")
    except OSError as error:
        raise Refused(f"no sessions ({error}); run make -C mvp sessions") \
            from error
    last = summary.splitlines()[-1] if summary.strip() else ""
    if not re.fullmatch(r"BE_MVP_SESSIONS: (?:PASS|FAIL) sessions=\d+ "
                        r"attempts=\d+ refused=\d+(?: failed=\d+)?", last):
        raise Refused(f"the sessions did not finish: {last!r}")
    rows = [line.split("\t") for line in table.splitlines()]
    if not rows or tuple(rows[0]) != TYPED_COLUMNS:
        raise Refused("sessions.tsv lacks the columns "
                      + " ".join(TYPED_COLUMNS))
    attempts, digests = [], {}
    for row in rows[1:]:
        if len(row) != len(TYPED_COLUMNS):
            raise Refused(f"sessions.tsv row {row!r}")
        attempt = dict(zip(TYPED_COLUMNS, row))
        if attempt["toolchain"] not in TOOLCHAINS or \
                not NAME_FORM.match(attempt["run"]) or \
                not attempt["attempt"].isdigit() or \
                not TYPED_ELF.match(attempt["elf"]) or \
                not SHA_FORM.match(attempt["elf_sha256"]):
            raise Refused(f"sessions.tsv row {row!r} is not of its form")
        elf = attempt["elf"]
        if elf not in digests:
            path = build / elf
            digests[elf] = file_sha(path) if path.is_file() else "missing"
        if digests[elf] != attempt["elf_sha256"]:
            raise Refused(f"session {attempt['toolchain']}/{attempt['run']} "
                          f"ran {elf} {attempt['elf_sha256'][:12]}, which is "
                          f"{digests[elf][:12]} now; run make -C mvp "
                          "sessions")
        stem = f"{attempt['toolchain']}/{attempt['run']}/attempt-" \
            f"{attempt['attempt']}"
        for name in TYPED_FILES:
            if not (root / stem / name).is_file():
                raise Refused(f"session {stem}/{name} is missing")
        boundary_row(attempt, row, root / stem / "boundary.txt",
                     "sessions.tsv")
        attempt["stem"] = stem
        attempts.append(attempt)
    if not attempts:
        raise Refused("sessions.tsv has no attempt")
    return root, summary, attempts


def qemu_runs(attempts):
    """Each run's attempts, in the suite's order."""
    runs = {}
    for attempt in attempts:
        runs.setdefault((attempt["toolchain"], attempt["run"]), []).append(
            attempt)
    return runs


def rehearsal_cases(build, images):
    """Each U-Boot rehearsal case that ran: {case: (state, its status.txt,
    its fields)}, state current when it ran on the build's board image,
    else stale. The image path a status names is only hashed, and must have
    a board image's form inside BUILD; a boundary-on case's tree is among
    IMAGES' partition outputs."""
    cases = {}
    for status in sorted((build / REHEARSALS).glob("*/status.txt")):
        text = status.read_text(encoding="utf-8")
        fields = dict(re.findall(r"^(label|image|image_sha256)=(\S+)$", text,
                                 re.M))
        if not NAME_FORM.match(status.parent.name) or \
                not BOOT_IMAGE_FORM.match(fields.get("image", "")):
            raise Refused(f"{status} names no board image of the build")
        image = build / fields["image"]
        current = image.is_file() and file_sha(image) == fields.get(
            "image_sha256")
        # M11-7: the case's boundary, its PMP mode, tree, and control hart,
        # agree with each attempt's boundary record (boundary_row()).
        declared = dict(re.findall(r"^(boundary|pmp_mode|dtb_sha256|"
                                   r"control_hart)=(\S+)$", text, re.M))
        if len(declared) != 4:
            raise Refused(f"{status} does not name its boundary")
        boundary_trees([dict(declared, stem=f"rehearsal "
                             f"{status.parent.name}")], images)
        for number in re.findall(r"^attempt=(\d+) ", text, re.M):
            for name in ("oracle.json", "boundary.txt"):
                if not (status.parent / f"attempt-{number}" / name).is_file():
                    raise Refused(f"rehearsal {status.parent.name}/attempt-"
                                  f"{number}/{name} is missing")
            boundary_row(declared, [status.parent.name, number],
                         status.parent / f"attempt-{number}" /
                         "boundary.txt", "status.txt")
        cases[status.parent.name] = ("current" if current else "stale", text,
                                     fields)
    return cases


def rehearsal_rows(name, text, fields):
    """A rehearsal case's refusals row: a refused attempt is one whose
    driver said REFUSED and whose checker said REFUSED or nothing
    (tests/uboot-rehearsal.sh)."""
    rows = re.findall(r"^attempt=\d+ session=(\S+) check=(\S+) .*"
                      r"boot_hart=(\S+) ", text, re.M)
    final = re.search(r"^BE_MVP_UBOOT_REHEARSAL\[[^]]*\]: (\S+)",
                      text, re.M)
    return ("rehearsal",
            re.search(r"(?:^|/)(gcc|clang)/", fields["image"]).group(1),
            fields.get("label", name).partition("/")[0], str(len(rows)),
            str(sum(session == "REFUSED" and check in ("REFUSED", "none")
                    for session, check, _ in rows)),
            ",".join(hart for _, _, hart in rows),
            final.group(1) if final else "none")


def costs_table(suite, runs):
    rows, keys = [], set()
    for (toolchain, name), attempts in runs.items():
        final = attempts[-1]
        if final["verdict"] != "PASS":
            continue
        record = json.loads((suite / f"{final['stem']}.result.json").read_text(
            encoding="utf-8"))
        costs = record.get("costs") or {}
        if costs:
            rows.append((toolchain, name, costs))
            keys.update(costs)
    keys = sorted(keys)
    lines = ["\t".join(("toolchain", "run", *keys))]
    lines += ["\t".join((toolchain, name,
                         *(str(costs.get(key, "")) for key in keys)))
              for toolchain, name, costs in rows]
    return "\n".join(lines) + "\n"


def references(build):
    """Every reference manifest under BUILD/references/TOOLCHAIN/, and the
    board's under BUILD/k3/check/references/TOOLCHAIN/ (M11-B; an image's
    name in both is refused), with its pin IMAGE.sha256 beside it:
    {(toolchain, image): (path, SHA-256, whether the image logs)}."""
    found = {}
    bases = (build / "references", build / "k3" / "check" / "references")
    for toolchain, base in [(toolchain, base) for toolchain in TOOLCHAINS
                            for base in bases]:
        for path in sorted((base / toolchain).glob("*.json")):
            pin, digest = path.with_suffix(".sha256"), file_sha(path)
            try:
                value = json.loads(path.read_text(encoding="utf-8"))
                run = value["contract"]["run"] if (
                    value["schema"], value["image"], value["toolchain"]) == (
                        REFERENCE_SCHEMA, path.stem, toolchain) else None
            except (ValueError, KeyError, TypeError):
                run = None
            if run not in RUN_CLASSES or not NAME_FORM.match(path.stem):
                raise Refused(f"{path} is not {toolchain}/{path.stem}'s "
                              f"reference ({REFERENCE_SCHEMA})")
            if not pin.is_file() or pin.read_bytes() != \
                    f"{digest}  {path.name}\n".encode("ascii"):
                raise Refused(f"{pin} is not the pin of {path.name}; run "
                              "make -C mvp references")
            if (toolchain, path.stem) in found:
                raise Refused(f"{path} is a second reference of "
                              f"{toolchain}/{path.stem}")
            found[(toolchain, path.stem)] = (path, digest,
                                             run != "pre-measurement")
    return found


def log_export(result, known, label):
    """The (toolchain, image) of the attempt whose capture checker record is
    RESULT, and its export beside it (log.json; STEM.log.json beside
    STEM.result.json) or None, by the rule of this file's docstring; KNOWN
    is references(), LABEL names the attempt."""
    try:
        record = json.loads(result.read_text(encoding="utf-8"))
        key = (str(record["toolchain"]), str(record["expect"]["image"]))
        log, verdict = record.get("log") or {}, record["result"]
        made, judged = log.get("export_sha256"), log.get("reference")
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        raise Refused(f"{label}: {result.name} is not the capture checker's "
                      f"record ({error})") from error
    if key not in known:
        raise Refused(f"{label}: no reference {key[0]}/{key[1]}.json under "
                      "BUILD/references; run make -C mvp references")
    _, digest, logs = known[key]
    if judged is not None and judged != digest:
        raise Stale(f"{label} was judged against reference {str(judged)[:12]}"
                    f", but BUILD's {key[0]}/{key[1]}.json is {digest[:12]}")
    export = result.with_name(result.name[:-len("result.json")] + "log.json")
    if not logs and (made is not None or export.exists()):
        raise Refused(f"{label}: its image {key[1]} logs nothing "
                      "(pre-measurement), but it has an export")
    if made is None:
        if logs and log and verdict in ("PASS", "STOP", "UNMET"):
            raise Refused(f"{label}: its image {key[1]} logs, but its "
                          f"{result.name} records no export")
        if export.exists():
            raise Refused(f"{label}: {export.name} is no export its "
                          f"{result.name} records")
        return key, None
    if not export.is_file():
        raise Refused(f"{label}: its export {export.name} is missing")
    try:
        value = json.loads(export.read_text(encoding="utf-8"))
        form = value["schema"] == EXPORT_SCHEMA and \
            isinstance(value["header"], dict)
    except (ValueError, KeyError, TypeError):
        form = False
    if not form:
        raise Refused(f"{label}: {export.name} is not a {EXPORT_SCHEMA} "
                      "export with a header object")
    if file_sha(export) != made:
        raise Refused(f"{label}: {export.name} is not the export its "
                      f"{result.name} records (export_sha256)")
    return key, export


def development(build, out, home, tests=IO_TESTS, cases=IO_CASES,
                remap_tests=REMAP_TESTS, remap_cases=REMAP_CASES,
                restart_tests=RESTART_TESTS, restart_cases=RESTART_CASES,
                anchor_tests=ANCHOR_TESTS):
    expect_dir = build / "gen" / "expect"
    # M15-3f: io-service's test runs (TESTS's rows) and their records,
    # where the build has io-service; M16: remap's (REMAP_TESTS's rows),
    # with its own image check's record, where the build has remap; M18:
    # restart's (RESTART_TESTS's rows) likewise; item 191: anchor's test
    # rows' (ANCHOR_TESTS's), where the build made them.
    declared = test_runs(build, tests, cases)
    remapped = remap_test_runs(build, remap_tests, remap_cases)
    restarted = restart_test_runs(build, restart_tests, restart_cases)
    anchored = anchor_test_runs(build, anchor_tests)
    # Item 191: mvp/Makefile makes anchor's test rows in every build but
    # the CHERI-aware monitor's, which has no restart, and check makes them
    # before this bundle; so a build with restart that lacks them is
    # refused. The rule is here, not in anchor_test_runs(), since a board
    # record (board_record()) may be made before check makes the rows.
    if restarted is not None and anchored is None:
        raise Refused("a build with restart has no anchor's test rows; "
                      "run make -C mvp anchor-tests")
    records = RECORDS + (IO_SERVICE_RECORDS + IO_TEST_RECORDS) * (
        declared is not None) + (REMAP_RECORDS + REMAP_TEST_RECORDS) * (
            remapped is not None) + (
                RESTART_RECORDS + RESTART_TEST_RECORDS) * (
                    restarted is not None) + ANCHOR_TEST_RECORDS * (
                        anchored is not None)
    missing = [name for name in records
               if not (build / "records" / f"{name}.txt").is_file()]
    missing += [f"capture/{name}" for name in CAPTURE_RECORDS
                if not (build / "capture" / f"{name}.txt").is_file()]
    missing += [f"policy/{name}" for name in POLICY_RECORDS
                if not (build / "records" / "policy" / name).is_file()]
    if missing:
        raise Refused("records missing: " + " ".join(missing)
                      + "; run make -C mvp check")
    if anchored is not None and sorted(re.findall(
            r"^BE_MVP_IMAGE_CHECK: (\S+) (\S+)-gcc\b", (
                build / "records" / "image-check-anchor-tests.txt").read_text(
                    encoding="utf-8"), re.M)) != sorted(
                        ("PASS", name) for name in anchored):
        raise Refused("the rows' images' check does not pass each of "
                      "anchor's test rows once; run make -C mvp "
                      "anchor-test-image-check")
    generated = scenarios(build)
    images = image_manifest(build, (remap_tests, remap_cases),
                            (restart_tests, restart_cases), (anchor_tests,))
    suite, summary, attempts = qemu_attempts(build)
    boundary_trees(attempts, images)
    runs = qemu_runs(attempts)
    test_suite, test_summary, test_attempts = qemu_attempts(
        build, declared, images, IO_TEST_SUITE) if declared is not None \
        else (None, "", [])
    boundary_trees(test_attempts, images)
    remap_suite, remap_summary, remap_attempts = qemu_attempts(
        build, remapped, images, REMAP_TEST_SUITE) if remapped is not None \
        else (None, "", [])
    boundary_trees(remap_attempts, images)
    restart_suite, restart_summary, restart_attempts = qemu_attempts(
        build, restarted, images, RESTART_TEST_SUITE) \
        if restarted is not None else (None, "", [])
    boundary_trees(restart_attempts, images)
    anchor_suite, anchor_summary, anchor_attempts = qemu_attempts(
        build, anchored, images, ANCHOR_TEST_SUITE) \
        if anchored is not None else (None, "", [])
    boundary_trees(anchor_attempts, images)
    twins = (build / "records" / "io-test-twins.txt").read_text(
        encoding="utf-8").rstrip().rpartition("\n")[2] \
        if declared is not None else ""
    if declared is not None and not TWINS_LINE.fullmatch(twins):
        raise Refused(f"the twins' comparison did not finish: {twins!r}; "
                      "run make -C mvp io-test-check")
    counted = io_counts(build / "records" / "io-counts.txt", tests, cases,
                        attempts + test_attempts) \
        if declared is not None else ""
    # M16: remap's counts, derived again from the bundle's runs, each by its
    # judge record as the bundle's rewrite leaves it (remap_counts()).
    rewrite = rewriter(home, code_names=True)
    remap_counted = remap_counts(
        build / "records" / "remap-counts.txt", remap_tests, remap_cases,
        build / "gen" / "remap" / "expect" / "remap.json", (suite, attempts),
        (remap_suite, remap_attempts), rewrite) if remapped is not None \
        else ""
    # M18-3f: restart's counts, held to this tree and to the bundle's
    # runs, restart's own and its rows' (restart_counts()).
    restart_counted = restart_counts(
        build / "records" / "restart-counts.txt", restart_tests,
        restart_cases, build / "gen" / "restart" / "expect" /
        "restart.json", attempts + restart_attempts) \
        if restarted is not None else ""
    # M18-4: the log references that its n lines name, bundled under
    # restart-tests/ (restart_references()).
    restart_named = restart_references(
        build, build / "records" / "restart-counts.txt", restart_attempts,
        rewrite) if restarted is not None else {}
    sessions_root, sessions_summary, sessions = session_attempts(build)
    boundary_trees(sessions, images)
    made = rehearsal_cases(build, images)
    # M9's exports and references (this file's docstring), all checked
    # before the bundle is written.
    known = references(build)
    exports = [(f"qemu/{attempt['stem']}.log.json", log_export(
        suite / f"{attempt['stem']}.result.json", known, attempt["stem"])[1])
               for attempt in attempts]
    exports += [(f"sessions/{attempt['stem']}/log.json", log_export(
        sessions_root / attempt["stem"] / "result.json", known,
        f"session {attempt['stem']}")[1]) for attempt in sessions]
    for name, (state, text, fields) in list(made.items()):
        results = [(f"attempt-{number}", build / REHEARSALS / name /
                    f"attempt-{number}" / "result.json")
                   for number in re.findall(r"^attempt=(\d+) ", text, re.M)]
        try:
            exports += [(f"rehearsal/{name}/{attempt}/log.json", log_export(
                result, known, f"rehearsal {name}/{attempt}")[1])
                for attempt, result in results
                if state == "current" and result.is_file()]
        except Stale:
            made[name] = ("stale", text, fields)
    # M11-7 (D-10's negative 1): a run that booted the firmware without the
    # boundary extension needs that image among the identity inputs; a
    # build with no such run needs none.
    needs = no_boundary_attempts(suite, attempts, generated)
    if needs and not (build / FIRMWARE_NB_IMAGE).is_file():
        raise Refused(f"{build / FIRMWARE_NB_IMAGE} is missing, and "
                      f"{', '.join(needs)} booted it (its expectation's "
                      f"boundary names \"firmware\": \"no-boundary\"); run "
                      f"make -C mvp firmware-no-boundary")
    commit, tree = source_state()

    prepare(out)
    writer = Writer(out, rewrite)
    lock_status = write_tools(writer, "")
    scenario_lines = write_scenario(writer, generated, "")
    writer.text("images.sha256", manifest_text(images))
    for record in records:
        writer.copy(f"records/{record}.txt", build / "records" / f"{record}.txt")
    for record in CAPTURE_RECORDS:
        writer.copy(f"records/capture-{record}.txt",
                    build / "capture" / f"{record}.txt")
    for record in sorted((build / "records" / "policy").glob("*")):
        writer.copy(f"records/policy/{record.name}", record)
    # M11-B's tier-1 records (mvp/k3/), where check made any.
    for record in sorted((build / "records" / "k3").rglob("*")):
        if record.is_file():
            writer.copy(f"records/{record.relative_to(build / 'records')}",
                        record)
    # M15-3a's records (records/platform/), where check made them: the
    # platform description's generator check, its check against the
    # running machine, and the check's mutation and machine tests.
    for record in sorted((build / "records" / "platform").glob("*.txt")):
        writer.copy(f"records/platform/{record.name}", record)
    plans = {}
    # The QEMU suite under qemu/, and io-service's test suite (M15-3f)
    # under qemu/io-tests/, remap's (M16) under qemu/remap-tests/,
    # restart's (M18) under qemu/restart-tests/, and anchor's test rows'
    # (item 191) under qemu/anchor-tests/, each attempt's records by one
    # rule.
    for base, directory, items in (("qemu", suite, attempts),
                                   ("qemu/io-tests", test_suite,
                                    test_attempts),
                                   ("qemu/remap-tests", remap_suite,
                                    remap_attempts),
                                   ("qemu/restart-tests", restart_suite,
                                    restart_attempts),
                                   ("qemu/anchor-tests", anchor_suite,
                                    anchor_attempts)):
        if directory:
            writer.copy(f"{base}/summary.txt", directory / "summary.txt")
            writer.copy(f"{base}/attempts.tsv", directory / "attempts.tsv")
        for attempt in items:
            for suffix in ATTEMPT_FILES + ("halt.txt",) * attempt["halt"] + \
                    ("io.txt",) * attempt["io"] + \
                    ("remap.txt",) * attempt["remap"] + \
                    ("restart.txt",) * attempt["restart"] + \
                    ("mgmt.txt",) * attempt["mgmt"]:
                writer.copy(f"{base}/{attempt['stem']}.{suffix}",
                            directory / f"{attempt['stem']}.{suffix}")
            if attempt["breach"]:
                writer.copy(f"{base}/{attempt['stem']}.breach.txt",
                            directory / f"{attempt['stem']}.breach.txt")
                plans[f"{base}/breach/{attempt['toolchain']}-"
                      f"{attempt['breach'].parent.name}.plan.json"] = \
                    attempt["breach"]
    for target, plan in sorted(plans.items()):
        writer.copy(target, plan)
    writer.copy("sessions/sessions.txt", sessions_root / "sessions.txt")
    writer.copy("sessions/sessions.tsv", sessions_root / "sessions.tsv")
    for attempt in sessions:
        for name in TYPED_FILES:
            writer.copy(f"sessions/{attempt['stem']}/{name}",
                        sessions_root / attempt["stem"] / name)
    exported = [(target, path) for target, path in exports if path]
    for target, path in exported:
        writer.copy(target, path)
    for (toolchain, image), (path, _, _) in sorted(known.items()):
        writer.copy(f"references/{toolchain}/{path.name}", path)
        writer.copy(f"references/{toolchain}/{image}.sha256",
                    path.with_suffix(".sha256"))
    for path in sorted(restart_named.values()):
        for item in (path, path.with_suffix(".sha256")):
            writer.copy(f"restart-tests/references/gcc/{item.name}", item)
    refusals = ["\t".join(("kind", "toolchain", "run", "attempts", "refused",
                           "boot_harts", "verdict"))]
    for kind, table in (("qemu", runs), ("session", qemu_runs(sessions))):
        for (toolchain, run_name), run_attempts in table.items():
            refusals.append("\t".join((
                kind, toolchain, run_name, str(len(run_attempts)),
                str(sum(attempt["verdict"] == "REFUSED"
                        for attempt in run_attempts)),
                ",".join(attempt["boot_hart"] for attempt in run_attempts),
                run_attempts[-1]["verdict"])))
    rehearsal_lines = []
    for name, (state, text, fields) in made.items():
        if state != "current":
            rehearsal_lines.append(f"rehearsal_{name}={state}")
            continue
        directory = build / REHEARSALS / name
        writer.text(f"rehearsal/{name}/status.txt", text)
        for number in re.findall(r"^attempt=(\d+) ", text, re.M):
            for suffix in REHEARSAL_FILES:
                source = directory / f"attempt-{number}" / suffix
                if source.is_file():
                    writer.copy(f"rehearsal/{name}/attempt-{number}/"
                                f"{suffix}", source)
        refusals.append("\t".join(rehearsal_rows(name, text, fields)))
        rehearsal_lines.append(
            f"rehearsal_{name}={text.rstrip().splitlines()[-1]}")
    summary_path = build / REHEARSALS / "summary.txt"
    if not made or not summary_path.is_file():
        rehearsal_lines.insert(0, "rehearsal=absent")
    elif any(state != "current" for state, _, _ in made.values()):
        rehearsal_lines.insert(0, "rehearsal=stale")
    else:
        writer.copy("rehearsal/summary.txt", summary_path)
        rehearsal_lines.insert(0, "rehearsal=" + summary_path.read_text(
            encoding="utf-8").rstrip().splitlines()[-1])
    writer.text("refusals.tsv", "\n".join(refusals) + "\n")
    writer.text("costs.tsv", costs_table(suite, runs))
    capture_lines = [
        f"capture_{record}="
        + (build / "capture" / f"{record}.txt").read_text(
            encoding="utf-8").rstrip().splitlines()[-1]
        for record in CAPTURE_RECORDS]
    policy_lines = [
        f"policy_{key}="
        + (build / "records" / "policy" / name).read_text(
            encoding="utf-8").rstrip().splitlines()[-1]
        for key, name in (("check", "te-poc.txt"),
                          ("check_anchor", "anchor.txt"),
                          ("self_test", "self-test.txt"),
                          ("mutations", "mutation-test.txt"))]
    totals = [line for line in summary.splitlines()
              if line.startswith((
                  "BE_MVP_QEMU_UNMET: ", "BE_MVP_QEMU_MARGIN: ",
                  "BE_MVP_QEMU_TOOLCHAIN[", "BE_MVP_QEMU: "))]
    # M15-3f: io-service's test suite's totals, and the twins' verdict.
    totals += [f"io_tests={line}" for line in test_summary.splitlines()
               if line.startswith(("BE_MVP_QEMU_UNMET: ",
                                   "BE_MVP_QEMU_TOOLCHAIN[", "BE_MVP_QEMU: "))]
    totals += [f"io_test_twins={twins}", f"io_counts={counted}"] * (
        declared is not None)
    # M16: remap's test suite's totals, and its counts' line.
    totals += [f"remap_tests={line}" for line in remap_summary.splitlines()
               if line.startswith(("BE_MVP_QEMU_UNMET: ",
                                   "BE_MVP_QEMU_TOOLCHAIN[", "BE_MVP_QEMU: "))]
    totals += [f"remap_counts={remap_counted}"] * (remapped is not None)
    # M18: restart's test suite's totals, its MARGIN total among them
    # (M18-3c).
    totals += [f"restart_tests={line}" for line in restart_summary
               .splitlines() if line.startswith((
                   "BE_MVP_QEMU_UNMET: ", "BE_MVP_QEMU_MARGIN: ",
                   "BE_MVP_QEMU_TOOLCHAIN[", "BE_MVP_QEMU: "))]
    totals += [f"restart_counts={restart_counted}"] * (
        restarted is not None)
    # Item 191: anchor's test rows' suite's totals.
    totals += [f"anchor_tests={line}" for line in anchor_summary
               .splitlines() if line.startswith((
                   "BE_MVP_QEMU_TOOLCHAIN[", "BE_MVP_QEMU: "))]
    totals.append("sessions=" + sessions_summary.rstrip().splitlines()[-1])
    bundle = [
        f"schema={SCHEMA}",
        "kind=development",
        f"source_commit={commit}",
        f"source_tree={tree}",
        f"lock_sha256={file_sha(LOCK)}",
        f"lock_check_status={lock_status}",
        f"closure_sha256={file_sha(CLOSURE)}",
        *scenario_lines,
        f"images={len(images)}",
        "images_commit_named=" + str(sum(
            bool(COMMIT_NAMED.match(path)) for _, path in images)),
        f"references={len(known)}",
        f"log_exports={len(exported)}",
        "records=" + ",".join(records),
        *capture_lines,
        *policy_lines,
        *totals,
        *rehearsal_lines,
    ]
    writer.text("bundle.txt", "\n".join(bundle) + "\n")
    files = write_manifest(out)
    print(f"BE_MVP_EVIDENCE: PASS development {out} files={files + 1} "
          f"images={len(images)} qemu_attempts={len(attempts)} "
          f"io_test_attempts={len(test_attempts)} "
          f"remap_test_attempts={len(remap_attempts)} "
          f"restart_test_attempts={len(restart_attempts)} "
          f"anchor_test_attempts={len(anchor_attempts)} "
          f"session_attempts={len(sessions)} "
          f"rehearsals={sum(state == 'current' for state, _, _ in made.values())} "
          f"log_exports={len(exported)} references={len(known)}")
    return 0


def prepare(out):
    """A fresh directory: a former bundle (it has a manifest) is replaced,
    anything else is refused."""
    if out.exists():
        if not (out / "MANIFEST.sha256").is_file():
            raise Refused(f"{out} exists and is not a bundle")
        shutil.rmtree(out)
    out.mkdir(parents=True)


# ------------------------------------------------------------- board record
def run_fields(path):
    """The first value of each key in a k3-run.sh run.txt."""
    fields = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        key, separator, value = line.partition("=")
        if separator and re.fullmatch(r"[a-z_0-9]+", key):
            fields.setdefault(key, value)
        elif line.startswith("BE_MVP_RESULT: "):
            fields.setdefault("result", line)
    return fields


def expectations(generated):
    """{file name: (path, its scenario's authority report or None)} of every
    generated expectation; a name in two scenarios refuses the record."""
    found = {}
    for _, _, paths, inputs in generated:
        report = inputs.get("authority-report.json", (None,))[0]
        for path in paths:
            if path.suffix != ".json":
                continue
            if path.name in found:
                raise Refused(f"expectation {path.name} is in two scenarios")
            found[path.name] = (path, report)
    return found


RESET_METHODS = ("human", "k3ctl")


def reset_method(directory):
    """A run's reset.txt method, the file byte for byte as the run's
    SHA256SUMS lists it (planning/mvp-m1-plan.md, "The remote reset")."""
    path = directory / "reset.txt"
    if not path.is_file():
        raise Refused(f"{directory.name}: no reset.txt")
    methods = re.findall(r"^method=(.*)$", path.read_text(encoding="utf-8"),
                         re.M)
    if len(methods) != 1 or methods[0] not in RESET_METHODS:
        raise Refused(f"{directory.name}: reset.txt method {methods!r}")
    try:
        sums = (directory / "SHA256SUMS").read_text(encoding="utf-8")
    except OSError as error:
        raise Refused(f"{directory.name}: no SHA256SUMS ({error})") from error
    if f"{file_sha(path)}  reset.txt" not in sums.splitlines():
        raise Refused(f"{directory.name}: reset.txt is not the one its "
                      "SHA256SUMS lists")
    return methods[0]


def measured_inputs(build, path, fields, name):
    """A v3 expectation's measured inputs (planning/mvp-m2-plan.md, Q7):
    the kernel and DTB its measurement names, looked up by their checked
    file names in BUILD/guest, each with the SHA-256 the expectation names
    and the run recorded (k3-run.sh's measured= line); None for an
    expectation that measures nothing."""
    try:
        expect = json.loads(path.read_text(encoding="utf-8"))
        inputs = expect["measurement"]["inputs"][:2] \
            if "measurement" in expect else None
    except (ValueError, KeyError, TypeError) as error:
        raise Refused(f"{name}: expectation {path.name} is malformed "
                      f"({error})") from error
    if inputs is None:
        return None
    files = []
    for entry in inputs:
        file_name = str(entry.get("file", ""))
        if not GUEST_NAME_FORM.match(file_name) or \
                not (build / "guest" / file_name).is_file() or \
                file_sha(build / "guest" / file_name) != entry.get("sha256"):
            raise Refused(f"{name}: the measured input {file_name!r} is not "
                          "the one BUILD/guest holds with its expectation's "
                          "SHA-256")
        files.append(build / "guest" / file_name)
    if fields.get("measured") != " ".join(
            f"{path.name} {kind}_sha256={file_sha(path)}"
            for kind, path in zip(("kernel", "dtb"), files)):
        raise Refused(f"{name}: the measured inputs are not the ones the run "
                      "recorded (measured=)")
    return files


def board_runs(campaign, build, digests, generated=None):
    runs = sorted(path for path in campaign.iterdir()
                  if (path / "run.txt").is_file())
    if not runs:
        raise Refused(f"no runs under {campaign}")
    known = expectations(generated or scenarios(build))
    rows = []
    for directory in runs:
        fields = run_fields(directory / "run.txt")
        expect, _, recorded = fields.get("expect", "").partition(" ")
        if fields.get("toolchain") not in TOOLCHAINS:
            raise Refused(f"{directory.name}: toolchain "
                          f"{fields.get('toolchain')!r}")
        if not EXPECT_FORM.match(expect) or expect not in known:
            raise Refused(f"{directory.name}: expectation {expect!r} is not "
                          "one of BUILD's")
        path, report = known[expect]
        if recorded != f"expect_sha256={file_sha(path)}":
            raise Refused(f"{directory.name}: expectation {expect} is not the "
                          "one the run recorded (expect_sha256)")
        if report is not None and fields.get("report") != \
                f"{report.name} report_sha256={file_sha(report)}":
            raise Refused(f"{directory.name}: the authority report is not "
                          "the one the run recorded (report_sha256)")
        image = fields.get("image_sha256", "")
        if image not in digests:
            raise Refused(f"{directory.name}: its image {image[:12]!r} is "
                          "not one of BUILD's images")
        verdict = VERDICTS.get(fields.get("check_status", ""))
        if verdict is None:
            raise Refused(f"{directory.name}: no check_status")
        variant = fields.get("variant", "none") or "none"
        if not NAME_FORM.match(variant):
            raise Refused(f"{directory.name}: variant {variant!r}")
        stop = fields.get("stop", "").split(" ")[0]
        if stop and not stop.isdigit():
            raise Refused(f"{directory.name}: stop {stop!r}")
        be_image = fields.get("be_image", "none") or "none"
        if not NAME_FORM.match(be_image):
            raise Refused(f"{directory.name}: be_image {be_image!r}")
        rows.append({"run": directory.name, "toolchain": fields["toolchain"],
                     "be_image": be_image, "attribution": fields.get(
                         "attribution", "none").split(" ")[0] or "none",
                     "image": digests[image], "image_sha256": image,
                     "expect": expect, "variant": variant,
                     "verdict": verdict,
                     "stop": stop or ("6" if verdict == "REFUSED" else "none"),
                     "reset": reset_method(directory),
                     "expect_path": path, "report_path": report,
                     "measured": measured_inputs(build, path, fields,
                                                 directory.name)})
    return rows


# A run's typing records (M7-5: tools/k3-console.sh guest-type and
# probe-type, tools/k3-input-characterize.sh), kept where it has them.
TYPING_FILES = ("typist.txt", "typed.txt", "steps.txt", "nonce.txt",
                "session.txt", "characterization.txt")
SESSION_FILE_FORM = re.compile(r"^sessions/[a-z][a-z0-9-]{0,31}\.json$")


def typing_options(campaign, row):
    """The checker's options for a run of an image with console input:
    the run's keys and nonce, and the scenario's session file its
    expectation names, which must have the SHA-256 it records."""
    expect = json.loads(row["expect_path"].read_text(encoding="utf-8"))
    console = expect.get("console_input")
    if not console:
        return []
    name, session = expect.get("scenario", ""), console["session"]
    path = MVP_DIR / "scenarios" / name / session["file"]
    if not NAME_FORM.match(name) or not SESSION_FILE_FORM.match(
            session["file"]) or not path.is_file() or \
            file_sha(path) != session["sha256"]:
        raise Refused(f"{row['run']}: the session file {session['file']!r} "
                      f"is not scenario {name}'s with its SHA-256")
    run = campaign / row["run"]
    return ["--typed", str(run / "typed.txt"), "--nonce",
            str(run / "nonce.txt"), "--session", str(path)]


# A board session's own files (tools/k3-console.sh, k3-env.sh, k3-stage.sh),
# which the record keeps under mvp/session/: the keystroke log, the resets,
# the environment's verdicts, and the staging record. The environment's
# full texts are private and never here (planning/mvp-m5-plan.md, Q8).
SESSION_FILES = ("session.txt", "keys.log", "resets.tsv", "stage/staging.txt",
                 "stage/SHA256SUMS", "stage/MD5SUMS", "stage/CRC32SUMS")
SESSION_REQUIRED = ("session.txt", "keys.log", "resets.tsv",
                    "stage/staging.txt", "env/records.txt", "env/install.txt",
                    "preflight-before/preflight.txt",
                    "preflight-after/preflight.txt")
# Where a committed capture excerpt starts (Q8): U-Boot's `Autoboot in`.
EXCERPT_START = "Autoboot in"


def identifying(path, home):
    """Whether PATH breaks B0's identifying-data rule: a home path, terminal
    metadata, an unredacted UUID, or the checkout's or HOME's prefix; or
    holds what a code name stands for, an IPv4 literal, an ssh user and
    host, a MAC address, or a serial# value (PRIVATE; Plan revision M4-A.1,
    planning/mvp-m5-plan.md, Q8)."""
    text = path.read_text(encoding="utf-8", errors="replace")
    prefixes = [str(REPO)] + ([home] if home and home not in
                              ("/", str(REPO)) else [])
    return bool(FORBIDDEN.search(text) or PRIVATE.search(text)) or any(
        prefix in text for prefix in prefixes)


def b0_sanitize(text, home):
    """B0's retention's rewriting of a copy (retain-results.py)."""
    pairs = [(str(REPO), "<repo>")] + ([(home, "<home>")] if home and
                                       home not in ("/", str(REPO)) else [])
    for prefix, token in sorted(pairs, key=lambda pair: -len(pair[0])):
        text = text.replace(prefix, token)
    return re.sub(r"root=UUID=[0-9a-fA-F-]+", "root=UUID=<redacted>",
                  text).replace("\r", "")


def excerpt_tail(capture, home, rewrite):
    """The committed excerpt of CAPTURE: its lines from the first that holds
    `Autoboot in`, as B0's retention and the code names rewrite them."""
    lines = b0_sanitize(capture.read_bytes().decode("utf-8", "replace"),
                        home).split("\n")
    first = next((index for index, line in enumerate(lines)
                  if EXCERPT_START in line), None)
    if first is None:
        raise Refused(f"{capture.parent.name}: no `{EXCERPT_START}` line")
    return rewrite(("\n".join(lines[first:]).rstrip("\n") + "\n")
                   .encode("utf-8"))


def board(campaign, build, out, title, home):
    if out.exists():
        raise Refused(f"{out} exists; a board record is never overwritten")
    bytecode_refusal(REPO)
    missing = [name for name in SESSION_REQUIRED
               if not (campaign / name).is_file()]
    if missing:
        raise Refused(f"{campaign} is not a board session: no "
                      f"{', '.join(missing)}")
    # The tree's state before the record exists under mvp/results/, which
    # git status would otherwise count as a change.
    return board_record(campaign, build, out, title, home, source_state())


def verdict_line(path):
    """A session record's verdict line, or none."""
    if not path.is_file():
        return "none"
    found = re.findall(r"^verdict=(.*)$", path.read_text(encoding="utf-8"),
                       re.M)
    return found[-1] if found else "none"


def board_logs(campaign, rows, known):
    """Each run's export by log_export()'s rule, [(run, export or None)],
    and the (toolchain, image) of each image the runs ran, sorted."""
    logs, ran = [], set()
    for row in rows:
        key, export = log_export(campaign / row["run"] / "result.json", known,
                                 row["run"])
        logs.append((row["run"], export))
        ran.add(key)
    return logs, sorted(ran)


def board_record(campaign, build, out, title, home, state):
    generated = scenarios(build)
    images = image_manifest(build)
    digests = {digest: path for digest, path in images}
    rows = board_runs(campaign, build, digests, generated)
    known = references(build)
    logs, ran = board_logs(campaign, rows, known)
    commit, tree = state
    # The campaign's own inputs: the Serial log paragraph, written by hand;
    # the policy checks on te-poc and anchor and their reports, each its
    # scenario's.
    note = campaign / SERIAL_NOTE
    if not note.is_file() or not note.read_text(encoding="utf-8").strip():
        raise Refused(f"no {note}: write the campaign's Serial log "
                      "paragraph there by hand, from the operator's serial "
                      "log (planning/mvp-m1-plan.md, \"Platform record\")")
    policy = build / "records" / "policy"
    missing = [name for name in BOARD_POLICY_RECORDS
               if not (policy / name).is_file()]
    if missing:
        raise Refused("records missing: " + " ".join(
            f"policy/{name}" for name in missing) +
            "; run make -C mvp policy-negatives")
    for name, _, _, inputs in generated:
        report = inputs.get("authority-report.json", (None,))[0]
        if report is not None and (policy / f"{name}.json").read_bytes() \
                != report.read_bytes():
            raise Refused(f"records/policy/{name}.json is not the scenario's "
                          "authority report; run make -C mvp "
                          "policy-negatives")
    resets = {row["run"]: campaign / row["run"] / "reset.txt" for row in rows}

    out.mkdir(parents=True)
    writer = Writer(out, rewriter(home, code_names=True))
    lock_status = write_tools(writer, "mvp/")
    scenario_lines = write_scenario(writer, generated, "mvp/")
    writer.text("mvp/images.sha256", manifest_text(images))
    writer.copy(f"mvp/{SERIAL_NOTE}", note)
    for name in BOARD_POLICY_RECORDS:
        writer.copy(f"mvp/policy/{name}", policy / name)
    for toolchain, image in ran:
        path = known[(toolchain, image)][0]
        writer.copy(f"mvp/references/{toolchain}/{path.name}", path)
        writer.copy(f"mvp/references/{toolchain}/{image}.sha256",
                    path.with_suffix(".sha256"))
    # Each run's reset.txt, rewritten as B0 rewrites its copies, with the
    # original's SHA-256, which the run's SHA256SUMS lists.
    for run_name, path in resets.items():
        writer.copy(f"mvp/resets/{run_name}.txt", path)
    writer.text("mvp/resets/originals.sha256", "".join(
        f"{file_sha(path)}  {run_name}/reset.txt\n"
        for run_name, path in resets.items()))
    # The session: the keystroke log, the resets, the environment's verdicts,
    # the staging record, and the preflight after the session (B0's
    # retention keeps the one before as preflight.txt, its root=UUID
    # redacted; the copy here gets the same rewriting).
    env = sorted((campaign / "env").glob("*.txt"))
    for name in SESSION_FILES:
        if (campaign / name).is_file():
            writer.copy(f"mvp/session/{name}", campaign / name)
    for path in env:
        writer.copy(f"mvp/session/env/{path.name}", path)
    after = campaign / "preflight-after" / "preflight.txt"
    writer.text("mvp/preflight-after.txt", b0_sanitize(
        after.read_bytes().decode("utf-8", "replace"), home))
    unplanned = campaign / "env" / "unplanned.txt"
    unplanned = len(unplanned.read_text(encoding="utf-8").splitlines()) \
        if unplanned.is_file() else 0
    columns = ("run", "toolchain", "image", "image_sha256", "expect",
               "variant", "verdict", "stop", "reset", "be_image",
               "attribution")
    writer.text("mvp/runs.tsv", "\n".join(
        ["\t".join(columns)] + ["\t".join(row[key] for key in columns)
                                for row in rows]) + "\n")
    counts = {verdict: sum(row["verdict"] == verdict for row in rows)
              for verdict in ("PASS", "FAIL", "REFUSED", "STOP")}
    writer.text("mvp/bundle.txt", "\n".join([
        f"schema={SCHEMA}",
        "kind=board",
        f"campaign={campaign.name}",
        "launcher=uboot-autoboot-nvme",
        f"source_commit={commit}",
        f"source_tree={tree}",
        f"lock_sha256={file_sha(LOCK)}",
        f"lock_check_status={lock_status}",
        f"closure_sha256={file_sha(CLOSURE)}",
        *scenario_lines,
        "policy_check=" + (policy / "te-poc.txt").read_text(
            encoding="utf-8").rstrip().splitlines()[-1],
        "policy_check_anchor=" + (policy / "anchor.txt").read_text(
            encoding="utf-8").rstrip().splitlines()[-1],
        f"images={len(images)}",
        f"references={len(ran)}",
        f"log_exports={sum(path is not None for _, path in logs)}",
        f"staging={verdict_line(campaign / 'stage' / 'staging.txt')}",
        *(f"env_{path.stem.replace('-', '_')}={verdict_line(path)}"
          for path in env if path.stem not in ("state", "unplanned")),
        f"unplanned_boots={unplanned}",
        f"runs={len(rows)} " + " ".join(f"{key.lower()}={value}"
                                        for key, value in counts.items()),
        "attribution=" + " ".join(
            f"{key}={sum(row['attribution'] == key for row in rows)}"
            for key in ("PASS", "FAIL")),
        "resets=" + " ".join(
            f"{method}={sum(row['reset'] == method for row in rows)}"
            for method in RESET_METHODS),
    ]) + "\n")

    command = [sys.executable, "-B", str(RETAIN), "--campaign", str(campaign),
               "--out", str(out), "--preflight",
               str(campaign / "preflight-before" / "preflight.txt"),
               "--handoff", EXCERPT_START,
               "--rewrite", f"{REPO}=<repo>", "--title", title]
    if home and home not in ("/", str(REPO)):
        command += ["--rewrite", f"{home}=<home>"]
    status, output = run(command, clean_environment())
    print(output.rstrip())
    if status != 0:
        print(f"BE_MVP_EVIDENCE: FAIL board B0's retention exited {status}")
        return 1
    # B0 cuts eight lines before `Autoboot in`; the record keeps the
    # excerpt from that line (Q8), which the code names then rewrite.
    for row in rows:
        (out / row["run"] / "handoff-excerpt.log").write_bytes(
            excerpt_tail(campaign / row["run"] / "serial.log", home,
                         writer.rewrite))
        for name in TYPING_FILES:
            if (campaign / row["run"] / name).is_file():
                (out / row["run"] / name).write_bytes(writer.rewrite(
                    b0_sanitize((campaign / row["run"] / name).read_text(
                        encoding="utf-8", errors="replace"), home).encode(
                            "utf-8")))
    # Each run's export, which B0's fixed file list does not keep.
    for run_name, path in logs:
        if path is not None:
            writer.copy(f"{run_name}/log.json", path)
    rewrite_files(out, writer.rewrite)
    # Each run's verdict again, from its whole capture: U-Boot's banners,
    # which the uboot mode requires, precede `Autoboot in`, so the
    # committed excerpt is checked to be that capture's tail instead.
    mismatches = 0
    for row in rows:
        capture = campaign / row["run"] / "serial.log"
        status, output = run(
            [sys.executable, "-B", str(CHECKER), str(capture), "--mode",
             "uboot", "--expect", str(row["expect_path"]), "--image",
             str(build / row["image"]), "--toolchain", row["toolchain"]] +
            (["--report", str(row["report_path"])] if row["report_path"]
             else []) +
            (["--kernel", str(row["measured"][0]), "--dtb",
              str(row["measured"][1])] if row["measured"] else []) +
            typing_options(campaign, row), clean_environment())
        again = VERDICTS.get(str(status), f"status {status}")
        tail = (out / row["run"] / "handoff-excerpt.log").read_bytes() == \
            excerpt_tail(capture, home, writer.rewrite)
        ok = again == row["verdict"] and tail
        mismatches += not ok
        print(f"{'ok  ' if ok else 'FAIL'} {row['run']} {row['toolchain']} "
              f"{row['expect']}: recorded {row['verdict']}, capture {again}, "
              f"excerpt {'its tail' if tail else 'not its tail'}")
    status, output = run([sys.executable, "-B", str(PLATFORM), "--record",
                          str(out), "--qemu-suite",
                          str(build / "qemu" / "suite")], clean_environment())
    print(output.rstrip())
    if status != 0:
        print(f"BE_MVP_EVIDENCE: FAIL board the platform record (status "
              f"{status})")
        return 1
    # Every file, the platform record's among them, against B0's rule and
    # what the code names stand for (Plan revision M4-A.1).
    leaked = [str(path.relative_to(out)) for path in bundle_files(out)
              if identifying(path, home)]
    if leaked:
        print(f"BE_MVP_EVIDENCE: FAIL board identifying data in "
              f"{' '.join(leaked)}")
        return 1
    write_manifest(out)
    findings = verify(out)
    for finding in findings:
        print(f"finding {finding}")
    if mismatches or findings:
        print(f"BE_MVP_EVIDENCE: FAIL board {out} mismatches={mismatches} "
              f"findings={len(findings)}")
        return 1
    print(f"BE_MVP_EVIDENCE: PASS board {out} runs={len(rows)} "
          + " ".join(f"{key.lower()}={value}" for key, value in counts.items()))
    return 0


# ------------------------------------------------------ a sitting's record
# M11-B1: tools/k3-sitting.py's run root, as sitting()'s docstring says.
SITTING_PLAN = "be-mvp-k3-sitting-plan-v1"
SITTING_STEP = "be-mvp-k3-sitting-step-v1"
SITTING_HEAD = (f"schema={SCHEMA}", "kind=board", "record=sitting")
# A sitting's name (tools/k3-sitting.py --sitting), and the forms of its
# images' board.json, which plan.txt's form= names: the earlier sittings'
# plans have no form=, and their names were their forms.
SITTING_NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
SITTING_FORMS = ("first", "second")
# tools/k3-env.sh's K3_ENV_STORE, by default under HOME.
SITTING_STORE = ".local/state/beryllium/k3-env"
SITTING_PINS = MVP_DIR / "k3" / "sitting-pins.txt"
GUEST_PINS = MVP_DIR / "guest" / "pins.txt"
BOOT_FILES = ("run.txt", "load.txt", "check.txt", "result.json", "reset.txt",
              "judge.txt", "judge.log", "typist.txt", "typed.txt",
              "nonce.txt", "session.txt", "steps.txt")
# A shell image's boot: what its typist typed, which the form judged with
# its session file (the plan's input IMAGE.session), as run.txt names each.
TYPED_OPTIONS = (("typed", "--typed"), ("nonce", "--nonce"))
BOOT_INPUTS = (("expect", "expectation"), ("report", "report"),
               ("kernel", "kernel"), ("dtb", "dtb"),
               ("reference", "reference"))
INPUT_LINE = re.compile(r"input (\S+) path=(/\S+) sha256=([0-9a-f]{64})")
NAMED = re.compile(r"(\S+) sha256=([0-9a-f]{64})")
# What a sitting's record may not hold: a USB vendor or product ID, in
# the forms in which the bus, lsusb, udev, and the kernel print one, and
# a card reader's stable link (K3_CARD_DEVICE).
USB_ID = re.compile(r"(?i:\bid_?(?:vendor|product|model)(?:_id)?|"
                    r"\b(?:vendor|product)_id)\W{0,4}[0-9a-fA-F]{4}\b|"
                    r"(?<![0-9A-Fa-f:])[0-9A-Fa-f]{4}:[0-9A-Fa-f]{4}"
                    r"(?![0-9A-Fa-f:])")
READER = re.compile(r"by-id/|\busb-[\w.#=+@:-]*-[0-9]+:[0-9]+")
CAPTURES_HEAD = ("# Raw serial captures (not in the repository; retained "
                 "privately).\n# run sha256 bytes lines\n")
# A record made at a commit later than the sitting's (sitting_commits()):
# under the trees that its making reads, RECORD_WATCHED, only the paths of
# RECORD_MAY_CHANGE may differ from the sitting's commit. Under mvp/ it
# reads the form and what the form loads, the tool lock, the scenarios,
# and the pins; under bringup/, the lock tool's check reads the three files
# that hold its OpenSBI and U-Boot pins; nothing else of the source is
# read. The record's tool, tools/evidence.py, is named by source_commit,
# and its dry run, tests/test-k3-session.sh, is read by no sitting or record.
RECORD_WATCHED = ("bringup/", "mvp/")
RECORD_MAY_CHANGE = ("mvp/tests/test-k3-session.sh", "mvp/tools/evidence.py")
# The bundle's commits= line: what the sitting's tools did, then what the
# tree that ran this tool did, and, by tool_tree (sitting_tool_tree()), what
# the record shows of that tree's form: unchanged since the sitting only
# where that tree is the source, whose watched trees the rule reads.
SITTING_COMMITS = (
    "commits=the boots were run and judged at the sitting with the tools of "
    "sitting_commit (the driver, the console tool, and the form), whose "
    "records this record copies as the sitting wrote them; this record was "
    "made with tools/evidence.py of the tree that ran it, which judged each "
    "boot's capture again with that tree's form; ")
SITTING_TOOL_TREE = {
    "source": "that tree is the source, where under the watched trees no "
              "tracked path differs from sitting_commit but those of "
              "changed_since_sitting, so that form is the sitting's, byte for "
              "byte",
    "other": "that tree is not the source, so the record shows nothing of "
             "that form beyond its results, which are the sitting's: each "
             "boot judged again gave the same exit status, output, "
             "result.json, and log.json"}
COMMIT_FORM = re.compile(r"[0-9a-f]{40}")


def bytecode(tree):
    """The __pycache__ directories and .pyc files under TREE's
    RECORD_WATCHED trees, by their paths from TREE, sorted. python3 -B
    stops a tool from writing them, not from reading them: a tool that
    loads another by spec_from_file_location takes that module's
    NAME.cpython-*.pyc from __pycache__ beside it when the file's recorded
    source time and size match (mvp/README.md, item 141)."""
    found = []
    for top in RECORD_WATCHED:
        for directory, names, files in os.walk(tree / top):
            here = pathlib.Path(directory).relative_to(tree)
            found += [(here / name).as_posix() for name in names
                      if name == "__pycache__"]
            found += [(here / name).as_posix() for name in files
                      if name.endswith(".pyc")]
            names[:] = [name for name in names if name != "__pycache__"]
    return sorted(found)


def bytecode_refusal(*trees):
    """Refused while one of TREES holds cached bytecode (bytecode()),
    which the rules on a tree's paths, git's tracked files, would not
    see."""
    for tree in dict.fromkeys(tree.resolve() for tree in trees):
        found = bytecode(tree)
        if found:
            more = f" and {len(found) - 1} more" if len(found) > 1 else ""
            raise Refused(
                f"{tree} holds cached bytecode, which a tool run as python3 "
                f"-B would read: {found[0]}{more} (mvp/README.md, item 141: "
                "remove each __pycache__ and .pyc under mvp/ and bringup/)")


def sitting_options(parser):
    parser.add_argument("--sitting", type=pathlib.Path, metavar="RUN_ROOT")
    parser.add_argument("--name")
    parser.add_argument("--gate", type=pathlib.Path)
    parser.add_argument("--source", type=pathlib.Path, default=REPO)
    parser.add_argument("--sitting-pins", type=pathlib.Path,
                        default=SITTING_PINS)
    parser.add_argument("--observed", type=pathlib.Path)
    parser.add_argument("--store", type=pathlib.Path)


def sitting_plan(root, name):
    """RUN_ROOT's sitting/plan.txt (tools/k3-sitting.py's begin): its path,
    its fields, and {NAME: (path, SHA-256)} of each input it names, the
    sitting pins among them; the fields' form= the sitting's form."""
    path = root / "sitting" / "plan.txt"
    if path.is_symlink() or not path.is_file():
        raise Refused(f"{root} is not a sitting's run root: no "
                      "sitting/plan.txt")
    fields, inputs = {}, {}
    for line in path.read_text(encoding="utf-8").splitlines():
        found = INPUT_LINE.fullmatch(line)
        if found:
            inputs[found.group(1)] = (pathlib.Path(found.group(2)),
                                      found.group(3))
        elif "=" in line and not line.startswith("pin "):
            fields.setdefault(*line.split("=", 1))
    pins = re.fullmatch(r"(/\S+) sha256=([0-9a-f]{64})",
                        fields.get("sitting_pins", ""))
    fields.setdefault("form", name if name in SITTING_FORMS else "none")
    if fields.get("schema") != SITTING_PLAN or \
            fields.get("sitting") != name or not pins or \
            fields["form"] not in SITTING_FORMS:
        raise Refused(f"{path} is not sitting {name}'s plan "
                      f"({SITTING_PLAN}, of a form first or second)")
    inputs["sitting-pins"] = (pathlib.Path(pins.group(1)), pins.group(2))
    return path, fields, inputs


def sitting_given(fields, given):
    """Refused unless each path GIVEN, {plan key: path or None}, is the one
    that the sitting ran with: a sitting on stand-ins is never
    recorded with the recipe's fixed paths, nor the reverse."""
    for key, path in given.items():
        recorded = fields.get(key, "").split(" sha256=")[0]
        same = recorded == "none" if path is None else \
            recorded not in ("", "none") and \
            pathlib.Path(recorded).resolve() == path.resolve()
        if not same:
            raise Refused(f"the sitting ran with {key}={recorded}, and this "
                          f"record is given {path or 'none'}")


def sitting_changed(inputs):
    """The names of INPUTS whose file is missing or has another SHA-256."""
    return sorted(name for name, (path, digest) in inputs.items()
                  if not path.is_file() or file_sha(path) != digest)


def sitting_source(source):
    """(HEAD, state) of the source repository SOURCE, read as
    source_state() reads the checkout."""
    environment = clean_environment(GIT_OPTIONAL_LOCKS="0")
    status, commit = run([GIT, "-C", str(source), "rev-parse", "HEAD"],
                         environment)
    if status != 0:
        raise Refused(f"{source} is not a git repository")
    status, changes = run([GIT, "-C", str(source), "status",
                           "--porcelain=v1"], environment)
    changed = len([line for line in changes.splitlines() if line])
    return commit.strip(), "unknown" if status else \
        "clean" if not changed else f"dirty changed={changed}"


def sitting_commits(source, head, sitting):
    """([path], count) of the source's working tree against SITTING, the
    commit that the sitting ran at: the paths under RECORD_WATCHED that
    differ from it, sorted, and how many differ elsewhere. Refused unless
    HEAD is SITTING or descends from it, and unless each of those paths is
    one of RECORD_MAY_CHANGE. The paths are git diff's against SITTING,
    tracked ones, with no rename detection, which would name a file moved
    out of the watched trees by its new name alone."""
    if not COMMIT_FORM.fullmatch(sitting):
        raise Refused(f"plan.txt's source_commit {sitting!r} is not a "
                      "commit")
    environment = clean_environment(GIT_OPTIONAL_LOCKS="0")

    def git(*words):
        return subprocess.run([GIT, "-C", str(source), *words],
                              env=environment, stdin=subprocess.DEVNULL,
                              capture_output=True, text=True, check=False)
    if git("merge-base", "--is-ancestor", sitting, head).returncode:
        raise Refused(f"the source's HEAD {head[:12]} is not the sitting's "
                      f"commit {sitting[:12]} and does not descend from it")
    changed = git("diff", "--name-only", "-z", "--no-renames", sitting)
    if changed.returncode:
        raise Refused("the source's changes since the sitting's commit "
                      "cannot be listed")
    paths = sorted(filter(None, changed.stdout.split("\0")))
    watched = [path for path in paths if path.startswith(RECORD_WATCHED)]
    for path in watched:
        if path not in RECORD_MAY_CHANGE:
            raise Refused(f"{path} differs from the sitting's commit "
                          f"{sitting[:12]} in the source, and is not a path "
                          "that a record may change (may_change)")
    return watched, len(paths) - len(watched)


def sitting_tool_tree(source):
    """(tool_tree, the bundle's commits= line) of a record whose source is
    SOURCE: source where SOURCE is the tree that runs this tool (REPO), by
    any path to it, else other."""
    tree = "source" if source.resolve() == REPO.resolve() else "other"
    return tree, SITTING_COMMITS + SITTING_TOOL_TREE[tree]


def sitting_steps(root, steps, name, plan, sessions=None):
    """[(path, fields)] of each step record in the plan's order, and the
    sitting's state, as the driver's order reads it: closed once end's
    last attempt passed; else stopped at the plan's first step whose last
    attempt stopped. Refused while it is under way (no step stands stopped,
    and end has not passed), for a record without a verdict or of no step,
    and if plan.txt is not begin's. An end that passed with steps before it
    that have no record (a spare boot that may not run passed over, by the
    driver's rule and SESSIONS, its parse_plan()'s) and no step stopped is
    his early end: `closed early=card-in-N`, where end's record names the
    first of them (early=); refused where it names none or another, where
    none is missing, or after a stop."""
    directory, records = root / "sitting" / "steps", []
    for index, step in enumerate(steps, 1):
        for attempt in (1, 2):
            path = directory / f"{index:02d}-{step}-a{attempt}.txt"
            if not path.is_file():
                break
            fields = run_fields(path)
            if (fields.get("schema"), fields.get("step"),
                    fields.get("sitting")) != (SITTING_STEP, step, name) or \
                    not fields.get("verdict"):
                raise Refused(f"sitting/steps/{path.name} is no finished "
                              f"record of {step}")
            records.append((path, fields))
    stray = sorted(set(os.listdir(directory)) -
                   {path.name for path, _ in records})
    if stray:
        raise Refused(f"sitting/steps/{stray[0]} is the record of no step")
    if not records or records[0][1].get("plan") != \
            f"sitting/plan.txt sha256={file_sha(plan)}":
        raise Refused("sitting/plan.txt is not the one that begin recorded")
    last = {fields["step"]: fields["verdict"] for _, fields in records}
    stopped = next((step for step in steps
                    if last.get(step, "").startswith("STOP ")), None)
    if last.get("end") == "PASS":
        end = [fields for _, fields in records if fields["step"] == "end"]
        early = (end[-1].get("early") or "").split(" ")[0] or None
        missing = sitting_missing(steps, last, sessions)
        if stopped or not missing:
            if early:
                raise Refused(f"end's record names early={early}, and " + (
                    f"the sitting stopped at {stopped}: its close-out is no "
                    "early end" if stopped else "no step before it is "
                    "missing"))
            return records, "closed"
        if early != missing[0]:
            raise Refused(f"end passed with {missing[0]} not run, and its "
                          "record names " + (f"early={early}" if early else
                                             "no early end") +
                          f": an early end names {missing[0]}")
        return records, f"closed early={early}"
    if stopped:
        return records, f"stopped step={stopped}"
    raise Refused("the sitting is under way: no step stands stopped, and "
                  "end has not passed")


def sitting_missing(steps, last, sessions=None, driver=None):
    """The steps of STEPS before end with no record in LAST ({step: its
    last verdict}), a spare boot that may not run (the driver's
    spare_problem() on SESSIONS) passed over."""
    driver = driver or sitting_driver()
    states = {step: driver.state_of([(1, None, f"verdict={last[step]}")])
              if step in last else "not-run" for step in steps}
    return [step for step in steps[:steps.index("end")]
            if step not in last and not (
                sessions and driver.spare_problem(step, states, sessions))]


def sitting_preflights(root, records):
    """[(when, path or None, bundle line)] of the preflights before and
    after the sitting: each file where it is; absent only where the step
    that makes it (preflight, end) did not pass, as in a sitting that
    stopped before that step; refused otherwise."""
    last = {fields["step"]: fields["verdict"] for _, fields in records}
    found = []
    for when, step in (("before", "preflight"), ("after", "end")):
        path = root / f"preflight-{when}" / "preflight.txt"
        if path.is_file():
            found.append((when, path, f"preflight_{when}=kept"))
        elif last.get(step) == "PASS":
            raise Refused(f"preflight-{when}/preflight.txt is missing, and "
                          f"{step} passed")
        else:
            found.append((when, None,
                          f"preflight_{when}=absent: {step} did not pass"))
    return found


def sitting_readings(root, store):
    """[path] of RUN_ROOT's readings' records, and every MD5 that the store
    holds of them (digests.tsv, empty for a reading that stopped before its
    first range): the NOR's ranges, which stay private."""
    paths, digests = sorted((root / "readings").glob("reading-*.txt")), set()
    for path in paths:
        table = store / root.name / "readings" / path.stem / "digests.tsv"
        if table.is_symlink() or not table.is_file():
            raise Refused(f"the store holds no digests of {path.stem} "
                          f"({table}): give the sitting's store "
                          "(K3_ENV_STORE), so that the record can show it "
                          "keeps none")
        digests.update(re.findall(r"\t([0-9a-f]{32})$", table.read_text(
            encoding="ascii"), re.M))
    return paths, digests


def sitting_readbacks(root, records, driver=None):
    """[(session, image, record, same or different)] of each session whose
    card went in (card-slot.txt), by the driver's closing evidence
    (closing(); the board plan's section 5): of the card that the
    session's card-in admitted (its record's admitted=, card_bytes=, and
    card_sha256=), after its card-out (his said= time), the last read-back
    that names the admitted record, or rewrite from the image, of that
    card's size and SHA-256: same where it was read back equal, different
    where it was found not its image; the record refused while a card is
    in, or unread."""
    driver = driver or sitting_driver()
    ledger = root / "card-slot.txt"
    if not ledger.is_file():
        raise Refused("no card-slot.txt in the run root: begin did not "
                      "finish")
    slot = [dict(word.split("=", 1) for word in line.split() if "=" in word)
            for line in ledger.read_text(encoding="ascii").splitlines()]
    admitted = {fields["step"]: fields for _, fields in records
                if fields.get("step", "").startswith("card-in-") and
                fields.get("verdict") == "PASS"}
    rows = []
    for entry in (entry for entry in slot if entry.get("card") == "in"):
        session, image = entry.get("session"), entry.get("image", "")
        out = next((later for later in slot if later.get("card") == "out"
                    and later.get("session") == session), None)
        if out is None:
            raise Refused(f"session {session}'s card is recorded in: "
                          f"card-out-{session}, then read the card back")
        state, name = driver.closing(
            root / "card", image, admitted.get(f"card-in-{session}", {}),
            out.get("said", ""))
        if state == "unread":
            raise Refused(f"session {session}'s card, of {image}, is unread "
                          f"since its card=out ({out.get('said')}): read it "
                          "back first (k3-card-readback), or rewrite it "
                          "from the image (k3-card-device.py rewrite)")
        rows.append((session, image, root / "card" / name,
                     "same" if state == "equal" else "different"))
    return rows


def optional_bytes(path):
    return path.read_bytes() if path.is_file() else None


def sitting_boot(directory, image, inputs, build, observed, scratch):
    """One boot's records, checked: its files its SHA256SUMS's, its inputs
    the plan's of IMAGE by path and SHA-256, and its capture judged again
    whole by the form as the driver judged it, into SCRATCH. Returns
    (run.txt's fields, its export or None, what differs). A form that ended
    before its verdict (exit 2 on an input that it could not read, or a
    crash) wrote no result.json: run.txt alone then names the inputs, and
    the judgement again must write none."""
    sums = directory / "SHA256SUMS"
    if not sums.is_file():
        raise Refused(f"{directory.name}: its run.txt has no SHA256SUMS: the "
                      "attempt did not finish")
    listed = {}
    for line in sums.read_text(encoding="ascii").splitlines():
        digest, _, file_name = line.partition("  ")
        listed[file_name] = digest
    if listed != {path.name: file_sha(path) for path in directory.iterdir()
                  if path.name != "SHA256SUMS"}:
        raise Refused(f"{directory.name}: its files are not its SHA256SUMS")
    fields, paths = run_fields(directory / "run.txt"), {}
    for key, planned in BOOT_INPUTS:
        found, planned = NAMED.fullmatch(fields.get(key, "")), \
            inputs.get(f"{image}.{planned}")
        if fields.get(key) == "none" and planned is None:
            continue
        if not found or planned is None or found.group(2) != planned[1] or \
                (build / found.group(1)).resolve() != planned[0].resolve():
            raise Refused(f"{directory.name}: its {key} is not the plan's")
        paths[key] = planned[0]
    result_file = directory / "result.json"
    result = json.loads(result_file.read_text(encoding="utf-8")) \
        if result_file.is_file() else None
    want = {"board": inputs[f"{image}.board"][1],
            "memory": fields.get("memory", ""),
            "observed": inputs["observed"][1] if observed else None,
            **{key: (inputs.get(f"{image}.{key}") or (None, None))[1]
               for key in ("tables", "partition_authority")}}
    capture = directory / "serial.log"
    if fields.get("image") != image or fields.get("image_sha256") != \
            inputs[f"{image}.board_image"][1] or \
            fields.get("board_json_sha256") != want["board"] or \
            fields.get("observed_sha256") != (want["observed"] or "none") or \
            result is not None and result.get("inputs") != want:
        raise Refused(f"{directory.name}: run.txt or result.json does not "
                      f"name the plan's inputs of {image}")
    argv = [sys.executable, "-I", "-B", str(CHECKER), str(capture),
            "--mode", "card", "--expect", str(paths["expect"]), "--board",
            str(inputs[f"{image}.board"][0]), "--memory", want["memory"],
            "--image", str(inputs[f"{image}.board_image"][0]), "--toolchain",
            fields.get("toolchain", ""), "--pins", str(GUEST_PINS)]
    argv += ["--observed", str(observed)] if observed else []
    for key in ("report", "kernel", "dtb", "reference"):
        argv += [f"--{key}", str(paths[key])] if key in paths else []
    argv += typed_arguments(directory, image, fields, inputs)
    judged = subprocess.run(argv + ["--build-root", str(build), "--json",
                                    str(scratch / "result.json")],
                            cwd="/", env=clean_environment(),
                            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, check=False)
    differs = [what for what, again, recorded in (
        ("its exit status", str(judged.returncode).encode(),
         fields.get("check_status", "").encode()),
        ("check.txt", judged.stdout, optional_bytes(directory / "check.txt")),
        ("result.json", optional_bytes(scratch / "result.json"),
         optional_bytes(directory / "result.json")),
        ("log.json", optional_bytes(scratch / "log.json"),
         optional_bytes(directory / "log.json"))) if again != recorded]
    if result is None or "reference" not in paths:
        if (directory / "log.json").exists():
            raise Refused(f"{directory.name}: an export, and no " + (
                "result.json" if result is None else "reference"))
        return fields, None, differs
    try:
        run_class = json.loads(paths["reference"].read_text(
            encoding="utf-8"))["contract"]["run"]
    except (OSError, ValueError, KeyError, TypeError):
        run_class = None
    key = (fields.get("toolchain"), (result.get("expect") or {}).get(
        "image"))
    return fields, log_export(directory / "result.json", {key: (
        paths["reference"], inputs[f"{image}.reference"][1],
        run_class != "pre-measurement")}, directory.name)[1], differs


def typed_arguments(directory, image, fields, inputs):
    """The form's arguments of a shell image's boot in DIRECTORY, as the
    driver gave them: its typed keys and nonce, each where run.txt names
    it with the SHA-256 of the file beside it, and the plan's session file
    of IMAGE, which run.txt must name by its path and SHA-256; none for an
    image without one. Refused where run.txt and the plan differ."""
    planned = inputs.get(f"{image}.session")
    named = NAMED.fullmatch(fields.get("session_file", "none"))
    if planned is None and fields.get("session_file", "none") == "none":
        return []
    if planned is None or not named or named.group(2) != planned[1] or \
            pathlib.Path(named.group(1)).resolve() != planned[0].resolve():
        raise Refused(f"{directory.name}: its session file is not the "
                      "plan's")
    argv = []
    for key, option in TYPED_OPTIONS:
        value = fields.get(key, "none")
        found = NAMED.fullmatch(value)
        path = directory / f"{key}.txt"
        if value != "none" and (not found or found.group(1) != path.name or
                                not path.is_file() or
                                file_sha(path) != found.group(2)):
            raise Refused(f"{directory.name}: its {key} is not the file "
                          "that run.txt names")
        argv += [option, str(directory / found.group(1))] if found else []
    return argv + ["--session", str(planned[0])]


def sitting_rewriter(roots, home):
    """A sitting's record's rewriting: each of ROOTS, (path, token), to its
    token where a path's part ends, the longest first; a preflight's
    hostname= to <host>; then rewriter()'s prefixes and code names."""
    pairs = [(re.compile(re.escape(str(path)).encode() + rb"(?![\w.-])"),
              token.encode()) for path, token in sorted(
                  roots, key=lambda pair: -len(str(pair[0])))]
    base = rewriter(home, code_names=True)

    def rewrite(data):
        for pattern, token in pairs:
            data = pattern.sub(token, data)
        return base(re.sub(rb"(?m)^hostname=.*$", b"hostname=<host>", data))
    return rewrite


def sitting_leaks(out, home, digests, names):
    """['FILE: what'] of OUT's files that hold what a sitting's record may
    not: what identifying() refuses; a path under the checkout or
    HOME that no root covered; a digest of DIGESTS; a run of 32 hexadecimal
    digits in a reading's record; a USB ID; a card reader's link; or one of
    NAMES, the workstation's host names."""
    hosts = [re.compile(rf"(?<![\w.-]){re.escape(name)}(?![\w-])")
             for name in names if name]
    found = []
    for path in bundle_files(out):
        text, relative = path.read_text(encoding="utf-8", errors="replace"), \
            str(path.relative_to(out))
        lower = text.lower()
        found += [f"{relative}: {what}" for what, hit in (
            ("identifying data (identifying())", identifying(path, home)),
            ("a path under the checkout or HOME outside the sitting's roots",
             "<repo>" in text or "<home>" in text),
            ("a digest of a range of the NOR",
             any(digest in lower for digest in digests)),
            ("a run of 32 hexadecimal digits in a reading's record",
             relative.startswith("mvp/sitting/readings/") and
             re.search(r"[0-9a-fA-F]{32}", text)),
            ("a USB vendor or product ID", USB_ID.search(text)),
            ("a card reader's stable link", READER.search(text)),
            ("the workstation's host name",
             any(host.search(text) for host in hosts))) if hit]
    return found


def sitting_cards(root, records, readbacks):
    """{name: path} of the card's records that card-in cited, each unchanged
    since, and of the read-backs after the sessions."""
    cards = {path.name: path for _, _, path, _ in readbacks}
    for path, _ in records:
        for name, digest in re.findall(
                r"^cited ((?:write|readback|rewrite)-\S+) "
                r"sha256=([0-9a-f]{64})$",
                path.read_text(encoding="utf-8"), re.M):
            cards[name] = root / "card" / name
            if not cards[name].is_file():
                raise Refused(f"card/{name}, which {path.name} cited, is "
                              "missing")
            if file_sha(cards[name]) != digest:
                raise Refused(f"card/{name} is not the one {path.name} cited")
    return cards


def sitting_boards(gate, inputs, images):
    """Each image's board.json line of the gate's images.sha256, with the
    SHA-256 that the sitting read."""
    lines, boards = (gate / "record" / "images.sha256").read_text(
        encoding="ascii").splitlines(), []
    for image in sorted(set(images)):
        found = [line for line in lines
                 if line.endswith(f"/images/{image}/board.json")]
        if len(found) != 1 or not found[0].startswith(
                inputs[f"{image}.board"][1] + "  "):
            raise Refused(f"the gate's images.sha256 does not list {image}'s "
                          "board.json as the sitting read it")
        boards += found
    return boards


def sitting_boots(root, records, images, inputs, build, observed):
    """[(directory, image, step's fields, run.txt's, export, differs)] of
    each boot attempt that a step recorded, each judged again (differs None
    for one that stopped before its capture). Refused for a directory of no
    attempt, for an attempt that passed or recorded an image's failure
    without its run.txt (only a stopped one may lack it), and if a
    judgement again differs."""
    boots, named = [], set()
    with tempfile.TemporaryDirectory(prefix=".sitting-", dir=build) as work:
        for _, step in records:
            if not step["step"].startswith("boot-"):
                continue
            image = images[int(step["step"][5:].split(".")[0]) - 1]
            directory = root / "boots" / f"{step['step']}-a{step['attempt']}"
            named.add(directory.name)
            if not (directory / "run.txt").is_file():
                if step["verdict"].split()[0] != "STOP":
                    raise Refused(f"boots/{directory.name} has no run.txt, "
                                  f"and its step recorded "
                                  f"{step['verdict'].split()[0]}: only a "
                                  "stopped boot may lack it")
                boots.append((directory, image, step, {}, None, None))
                continue
            scratch = pathlib.Path(work) / directory.name
            scratch.mkdir()
            boots.append((directory, image, step, *sitting_boot(
                directory, image, inputs, build, observed, scratch)))
    stray = set(os.listdir(root / "boots")) - named if (
        root / "boots").is_dir() else set()
    if stray:
        raise Refused(f"boots/{min(stray)} is no boot attempt of a step")
    for directory, image, step, fields, _, differs in boots:
        print(f"{'FAIL' if differs else 'ok  '} {directory.name} {image}: "
              f"recorded {step['verdict'].split()[0]}, " + (
                  "no capture to judge" if differs is None else
                  f"judged again, {', '.join(differs)} not the same"
                  if differs else f"judged again: exit "
                  f"{fields['check_status']}, the same output, result.json, "
                  "and log.json"))
    failed = sum(bool(boot[5]) for boot in boots)
    if failed:
        raise Refused(f"judged again, {failed} of the boots do not give "
                      "their records")
    return boots


def sitting_driver():
    """tools/k3-sitting.py, the sitting's driver, whose rule of each image's
    verdict (image_verdicts()) the record takes; loaded when a record is
    made, so that the two never differ."""
    spec = importlib.util.spec_from_file_location(
        "k3_sitting", MVP_DIR / "tools" / "k3-sitting.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def sitting_images(records, plan, readbacks, driver=None):
    """bundle.txt's line for each image of the plan PLAN, in its order:
    image=NAME result=PASS|FAIL|NOT-RUN boots=PASSED/PLANNED spares=USED,
    by the driver's image_verdicts() on the steps' last verdicts and the
    cards' closing evidence (READBACKS): a PASS only where the image's
    card, read after its session, was the same, else NOT-RUN, as a stop
    of the board leaves an image."""
    driver = driver or sitting_driver()
    sessions = driver.parse_plan(plan)
    last = {fields["step"]: f"verdict={fields['verdict']}"
            for _, fields in records}
    states = {step: driver.state_of([(1, None, last[step])] if step in last
                                    else []) for step in
              driver.plan_steps(sessions)}
    cards = {int(session): "equal" if verdict == "same" else "different"
             for session, _, _, verdict in readbacks}
    return [f"image={image} result={verdict} "
            f"boots={counts['passed']}/{counts['planned']} "
            f"spares={counts['spares']}" for image, verdict, counts in
            driver.image_verdicts(sessions, states, cards)]


def sitting_rom(boots):
    """The number of the boot ROM's lines beside the first sitting's, each a
    note of the form's (a card of another model may make the ROM print
    more), in the boots' result.json: read before the record is committed,
    since a card's serial number may be among them."""
    count = 0
    for directory, *_ in boots:
        try:
            result = json.loads((directory / "result.json").read_text(
                encoding="utf-8"))
        except (OSError, ValueError):
            result = None
        card = result.get("card") if isinstance(result, dict) else None
        count += sum(isinstance(note, str) and note.endswith(
            "a boot ROM line beside the first sitting's")
            for note in (card or {}).get("notes", []))
    return count


def sitting_lines(records, boots, readings, readbacks, root):
    """bundle.txt's lines of the steps, boots, readings, read-backs, resets,
    unplanned boots, and stops."""
    verdicts = [step["verdict"].split()[0] for _, step in records]
    stops = {word[5:] for _, step in records
             for word in step["verdict"].split()[1:2]
             if word.startswith("stop=")}
    if any(row[3] == "different" for row in readbacks):
        stops.add("B3")
    table = root / "resets.tsv"
    resets = [row.split("\t")[3:4] for row in table.read_text(
        encoding="ascii").splitlines()[1:]] if table.is_file() else []
    unplanned = root / "readings" / "unplanned.txt"
    lines = [f"steps={len(records)} pass={verdicts.count('PASS')} "
             f"stop={verdicts.count('STOP')} fail={verdicts.count('FAIL')}"]
    for directory, image, step, fields, _, differs in boots:
        lines.append(
            f"boot={directory.name} image={image} outcome="
            f"{fields.get('outcome', 'none')} check="
            f"{fields.get('check_status', 'none')} stops="
            f"{fields.get('stops', 'none')} usb="
            f"{fields.get('usb', 'none').split()[0]} verdict="
            f"{step['verdict'].split()[0]} judged="
            f"{'none' if differs is None else 'again'} excerpt="
            f"{fields.get('excerpt', 'none' if differs is None else 'kept')}")
    for path in readings:
        last = path.read_text(encoding="utf-8").rsplit("attempt_utc=", 1)[-1]
        equal = len(re.findall(r"^range=[a-z]+ equal$", last, re.M))
        lines.append(f"reading={path.stem} verdict={verdict_line(path)} "
                     f"equal={equal}")
    lines += [f"readback={session} image={image} record={path.name} "
              f"verdict={verdict}" for session, image, path, verdict in
              readbacks]
    return lines + [
        "resets=" + " ".join(f"{method}={resets.count([method])}"
                             for method in RESET_METHODS),
        "unplanned_boots=" + str(len(unplanned.read_text(
            encoding="utf-8").splitlines()) if unplanned.is_file() else 0),
        f"stops={' '.join(sorted(stops)) or 'none'}"]


def sitting(args, build, out, home):
    """The record of a sitting (M11-B1; planning/mvp-m11-board-addendum.md,
    "The sittings, and their sessions", B-11): a board record of the run
    root of tools/k3-sitting.py, made once the sitting has closed or
    stopped, before the next gate run, at the sitting's commit or at a
    later one in whose source no tracked path under RECORD_WATCHED differs
    from it but those of RECORD_MAY_CHANGE (sitting_commits()).

    Before it writes, it requires: no cached bytecode in the tree that
    runs it or in the source (bytecode_refusal()); plan.txt of the sitting
    --name; the build, the gate, the source, the sitting pins, and the
    observed facts given the ones that the sitting ran with; every input
    that plan.txt names, with its SHA-256; the source as sitting_commits()
    requires; each
    step's records, the sitting closed or stopped; each boot's files its
    SHA256SUMS's, its inputs the plan's, and its whole capture judged again
    by the form with them, with the same exit status, output, result.json,
    and log.json; the store's digests of each reading; the card's records
    that card-in cited, unchanged; and, for each session whose card went
    in, its card's closing evidence after its card=out, the driver's
    (sitting_readbacks(), closing()): same where it was read back equal,
    different where it was found not its image, which puts stop B3 in the
    bundle and leaves the image NOT-RUN; refused while a card is unread.

    It keeps, under OUT: each boot's run.txt, load.txt, check.txt,
    result.json, reset.txt, its scenario judge's record and output where
    it has one (judge.txt, judge.log), a shell image's typist's records
    (typist.txt, typed.txt, nonce.txt, session.txt, steps.txt), whose keys
    and nonce, with the plan's session file, its capture is judged again
    with (typed_arguments()), its excerpt from `Autoboot in`
    (none for a boot
    that the ROM or the SPL refused), and its export; captures.txt and
    originals.sha256; and mvp/: bundle.txt (kind=board, record=sitting),
    the tool record and lock, the scenarios, the boots' references, gate/
    (gate.txt, the gate's images.sha256 whole, for the candidate's
    comparison, and each board.json's line of it),
    sitting/ (plan.txt, steps/, refusals.txt, card-slot.txt, readings/),
    session/ (the console's and the staging's records, env/), the
    preflights that ran, and cards/ (the card's records). Never a serial
    log, the store, board.json, card.json, or a reading's digest.

    Each path under the build, the source, the run root, the store, or the
    serial log is written from its root (<build>, <source>, <run-root>,
    <store>, <serial-log>), and a preflight's hostname= is <host>. A record
    that would then hold what sitting_leaks() finds is removed and
    refused. A device node, the board's own paths, and what U-Boot and the
    guest print are kept, as MVP 1.0's board records keep them, and so are
    the boot ROM's lines, which are read before the record is committed:
    bundle.txt's rom_extra= counts those beside the first sitting's (a
    card of another model may make the ROM print more, a card's serial
    among them), and the tool prints a NOTE to read them where there are
    any. bundle.txt has a line for each image of the plan
    (sitting_images()): the driver's verdict of it (image_verdicts(), the
    same rule), a PASS only where its session closed and its card, read
    after the session, was the same, else NOT-RUN."""
    if out.exists():
        raise Refused(f"{out} exists; a record is never overwritten")
    if not SITTING_NAME.fullmatch(args.name or ""):
        raise Refused("--sitting needs --name, the sitting's name "
                      "(tools/k3-sitting.py --sitting)")
    bytecode_refusal(REPO, args.source)
    root = args.sitting.resolve()
    gate = (args.gate or build / "k3" / "gate").resolve()
    store = (args.store or pathlib.Path(os.environ.get("K3_ENV_STORE") or (
        home or "/nonexistent") + "/" + SITTING_STORE)).resolve()
    observed = args.observed.resolve() if args.observed else None
    plan, fields, inputs = sitting_plan(root, args.name)
    sitting_given(fields, {"build": build, "gate": gate,
                           "source": args.source.resolve(),
                           "sitting_pins": args.sitting_pins.resolve(),
                           "observed": observed})
    changed = sitting_changed(inputs)
    if changed:
        raise Refused("inputs changed since begin: " + " ".join(changed))
    commit, tree = sitting_source(args.source)
    since, elsewhere = sitting_commits(args.source, commit,
                                       fields.get("source_commit", ""))
    tool_tree, commits_line = sitting_tool_tree(args.source)
    records, state = sitting_steps(
        root, fields.get("steps", "").split(","), args.name, plan,
        sitting_driver().parse_plan(fields.get("plan", "")))
    preflights = sitting_preflights(root, records)
    readings, digests = sitting_readings(root, store)
    readbacks = sitting_readbacks(root, records)
    cards = sitting_cards(root, records, readbacks)
    images = [entry.split(":")[0] for entry in fields.get("plan", "").split()]
    boards = sitting_boards(gate, inputs, images)
    boots = sitting_boots(root, records, images, inputs, build, observed)
    copies = [(f"{directory.name}/{name}", directory / name)
              for directory, *_ in boots for name in BOOT_FILES]
    copies += [("mvp/sitting/plan.txt", plan)] + [
        (f"mvp/sitting/steps/{path.name}", path) for path, _ in records]
    copies += [(f"mvp/sitting/{path.name}", path) for path in (
        root / "sitting" / "refusals.txt", root / "card-slot.txt")]
    copies += [(f"mvp/sitting/readings/{path.name}", path)
               for path in sorted((root / "readings").glob("*.txt"))]
    copies += [(f"mvp/session/{name}", root / name) for name in SESSION_FILES]
    copies += [(f"mvp/session/env/{path.name}", path)
               for path in sorted((root / "env").glob("*.txt"))]
    copies += [(f"mvp/cards/{name}", path) for name, path in sorted(
        cards.items())]
    copies = [(relative, path) for relative, path in copies if path.is_file()]
    roots = [(build, "<build>"), (args.source.resolve(), "<source>"),
             (root, "<run-root>"), (store, "<store>")] + (
                 [(pathlib.Path(fields["serial_log"]), "<serial-log>")]
                 if fields.get("serial_log", "").startswith("/") else [])
    writer = Writer(out, sitting_rewriter(roots, home))
    out.mkdir(parents=True)
    try:
        for relative, path in copies:
            writer.copy(relative, path)
        for when, path, _ in preflights:
            if path is not None:
                writer.text(f"mvp/preflight-{when}.txt", b0_sanitize(
                    path.read_bytes().decode("utf-8", "replace"), home))
        captures, references, exports = [], {}, 0
        for directory, image, step, run_txt, export, differs in boots:
            if differs is None:
                continue
            capture = directory / "serial.log"
            raw = capture.read_bytes()
            captures.append((directory.name, capture, raw))
            try:
                writer.write(f"{directory.name}/handoff-excerpt.log",
                             excerpt_tail(capture, home, lambda data: data))
            except Refused:
                run_txt["excerpt"] = "none"
            if export:
                writer.copy(f"{directory.name}/log.json", export)
                exports += 1
            found = NAMED.fullmatch(run_txt.get("reference", ""))
            if found:
                references[(run_txt["toolchain"], image)] = build / \
                    found.group(1)
        writer.text("captures.txt", CAPTURES_HEAD + "".join(
            f"{name} {sha(raw)} {len(raw)} {raw.count(10)}\n"
            for name, _, raw in captures))
        writer.text("originals.sha256", "".join(
            f"{file_sha(path)}  {path.relative_to(root)}\n" for path in
            [path for _, path in copies] +
            [path for _, path, _ in preflights if path is not None] +
            [capture for _, capture, _ in captures]))
        lock_status = write_tools(writer, "mvp/")
        scenario_lines = write_scenario(writer, scenarios(build), "mvp/")
        for (toolchain, image), path in sorted(references.items()):
            writer.copy(f"mvp/references/{toolchain}/{image}.json", path)
            writer.text(f"mvp/references/{toolchain}/{image}.sha256",
                        f"{file_sha(path)}  {image}.json\n")
        writer.copy("mvp/gate/gate.txt", gate / "record" / "gate.txt")
        writer.copy("mvp/gate/images.sha256",
                    gate / "record" / "images.sha256")
        writer.text("mvp/gate/board-json.sha256", "\n".join(boards) + "\n")
        lines = sitting_lines(records, boots, readings, readbacks, root)
        verdicts = sitting_images(records, fields.get("plan", ""), readbacks)
        rom = sitting_rom(boots)
        writer.text("mvp/bundle.txt", "\n".join([
            *SITTING_HEAD, f"title={args.title}", commits_line,
            f"sitting={args.name}", f"form={fields['form']}",
            f"run_root={root.name}", "launcher=uboot-autoboot-card",
            f"result={state}", f"source_commit={commit}",
            f"source_tree={tree}", f"tool_tree={tool_tree}",
            f"sitting_commit={fields.get('source_commit')}",
            f"sitting_source_tree={fields.get('source_state')}",
            "changed_since_sitting=" + (",".join(since) or "none"),
            f"changed_elsewhere={elsewhere}",
            "watched=" + ",".join(RECORD_WATCHED),
            "may_change=" + ",".join(RECORD_MAY_CHANGE),
            f"gate_commit={fields.get('gate_commit')}",
            f"gate_sha256={inputs['gate.txt'][1]}",
            f"sitting_pins_sha256={inputs['sitting-pins'][1]}",
            "observed_sha256=" + (inputs["observed"][1] if observed
                                  else "none"),
            f"rehearsal={fields.get('rehearsal')}",
            f"lock_sha256={file_sha(LOCK)}",
            f"lock_check_status={lock_status}",
            f"closure_sha256={file_sha(CLOSURE)}", *scenario_lines,
            f"inputs={len(inputs)}", f"references={len(references)}",
            f"log_exports={exports}",
            *[line for _, _, line in preflights], *lines, *verdicts,
            f"rom_extra={rom}",
            "published=not-compared", "platform_record=none",
            "rom_lines=kept in each boot's check.txt and result.json as the "
            "form wrote them; they are read before this record is "
            "committed"]) + "\n")
        leaks = sitting_leaks(out, home, digests, {
            os.uname().nodename, os.uname().nodename.split(".")[0]})
        for leak in leaks:
            print(f"finding {leak}")
        if leaks:
            raise Refused(f"the record would hold what it may not "
                          f"(findings={len(leaks)}); it is not kept")
        write_manifest(out)
    except BaseException:
        shutil.rmtree(out)
        raise
    if rom:
        print(f"BE_MVP_EVIDENCE: NOTE rom_extra={rom}: the boots' result.json "
              "hold boot ROM lines beside the first sitting's; read each "
              "before the record is committed (a card's serial number may be "
              "among them)")
    print(f"BE_MVP_EVIDENCE: PASS sitting {out} result={state.split()[0]} "
          f"boots={len(boots)} readings={len(readings)} "
          f"readbacks={len(readbacks)} {lines[-1]}")
    return 0


# ---------------------------------------------------------------- self-test
def reference_file(build, toolchain, image, run, note=None,
                   base="references"):
    """A synthetic reference manifest of IMAGE in run class RUN, and its
    pin, under BUILD/BASE; NOTE makes another of the same image."""
    path = build / base / toolchain / f"{image}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({
        "contract": {"run": run}, "image": image, "note": note,
        "schema": REFERENCE_SCHEMA, "toolchain": toolchain}) + "\n",
        encoding="ascii")
    path.with_suffix(".sha256").write_text(f"{file_sha(path)}  {path.name}\n",
                                           encoding="ascii")


def judged(build, result, image, verdict, costs=None, export=None,
           toolchain="gcc"):
    """A synthetic capture checker record RESULT of an attempt (gcc's, or
    TOOLCHAIN's) on IMAGE: unless REFUSED, its log record, bound to IMAGE's
    reference, naming the export (EXPORT, else a minimal one) written
    beside it where the image logs."""
    reference = build / "references" / toolchain / f"{image}.json"
    record = {"costs": costs or {}, "expect": {"image": image},
              "result": verdict, "toolchain": toolchain}
    if verdict != "REFUSED":
        data = export or (json.dumps({
            "header": {"count": 9}, "records": [], "schema": EXPORT_SCHEMA},
            indent=1, sort_keys=True) + "\n").encode("ascii")
        made = None
        if json.loads(reference.read_text(encoding="ascii"))["contract"][
                "run"] != "pre-measurement":
            result.with_name(result.name[:-len("result.json")] +
                             "log.json").write_bytes(data)
            made = sha(data)
        record["log"] = {"export_sha256": made,
                         "reference": file_sha(reference)}
    result.write_text(json.dumps(record) + "\n", encoding="ascii")


def synthetic_build(root):
    """A small BUILD with every input the development bundle reads."""
    build = root / "build"
    for relative in ("gcc", "clang", "gcc/te-poc", "gcc/anchor",
                     "variants/gcc/payload", "variants/gcc/te-poc-shell",
                     "probes/clang/probe-platform"):
        for name in IMAGE_NAMES[:4]:
            path = build / relative / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(f"{relative}/{name}\n".encode("ascii"))
    for toolchain, image, run_class in (
            ("gcc", "two-guests", "complete"),
            ("gcc", "payload", "pre-measurement"),
            ("gcc", "te-poc", "complete"), ("gcc", "anchor", "complete"),
            ("gcc", "te-poc-shell", "complete"),
            ("clang", "probe-platform", "complete")):
        reference_file(build, toolchain, image, run_class)
    (build / "guest").mkdir()
    (build / "guest" / "Image").write_bytes(b"Image\n")
    (build / "guest" / "busybox").write_bytes(b"busybox\n")
    (build / "guest" / "musl-libc.a").write_bytes(b"musl\n")
    (build / "guest" / "be-mgmt.ko").write_bytes(b"module\n")
    (build / "guest" / "mvp-guest-g0.dtb").write_bytes(b"dtb\n")
    (build / "guest" / "mvp-guest-g1-anchor.dtb").write_bytes(b"g1\n")
    firmware = build / FIRMWARE_IMAGE
    firmware.parent.mkdir(parents=True)
    firmware.write_bytes(b"firmware\n")
    firmware = build / FIRMWARE_NB_IMAGE
    firmware.parent.mkdir(parents=True)
    firmware.write_bytes(b"firmware without the boundary extension\n")
    expect = build / "gen" / "expect"
    expect.mkdir(parents=True)
    source = MVP_DIR / "scenarios" / "two-guests" / "scenario.json"
    (expect / "SCENARIO.txt").write_text(
        f"scenario two-guests sha256={file_sha(source)}\n"
        "expect two-guests.json\n", encoding="ascii")
    (expect / "two-guests.json").write_text("{}\n", encoding="ascii")
    te_poc = build / "gen" / "te-poc"
    (te_poc / "expect").mkdir(parents=True)
    (te_poc / "authority-report.json").write_text('{"grants": 6}\n',
                                                  encoding="ascii")
    policy = MVP_DIR / "scenarios" / "te-poc"
    (te_poc / "expect" / "SCENARIO.txt").write_text(
        f"scenario te-poc sha256={file_sha(policy / 'scenario.json')}\n"
        f"policy policy.te sha256={file_sha(policy / 'policy.te')}\n"
        "report authority-report.json sha256="
        f"{file_sha(te_poc / 'authority-report.json')} config={'c' * 64}\n"
        "expect te-poc.json\n", encoding="ascii")
    (te_poc / "expect" / "te-poc.json").write_text("{}\n", encoding="ascii")
    anchor = build / "gen" / "anchor"
    (anchor / "expect").mkdir(parents=True)
    (anchor / "authority-report.json").write_text('{"grants": 12}\n',
                                                  encoding="ascii")
    policy = MVP_DIR / "scenarios" / "anchor"
    (anchor / "expect" / "SCENARIO.txt").write_text(
        f"scenario anchor sha256={file_sha(policy / 'scenario.json')}\n"
        f"policy policy.te sha256={file_sha(policy / 'policy.te')}\n"
        "report authority-report.json sha256="
        f"{file_sha(anchor / 'authority-report.json')} config={'c' * 64}\n"
        "expect anchor.json\n", encoding="ascii")
    (anchor / "expect" / "anchor.json").write_text(json.dumps(
        {"measurement": {"inputs": [
            {"name": name, "file": file,
             "sha256": file_sha(build / "guest" / file)}
            for name, file in (("kernel", "Image"),
                               ("dtb", "mvp-guest-g1-anchor.dtb"))] + [
            {"name": "secret_page", "sha256": "0" * 64}]}}) + "\n",
        encoding="ascii")
    (build / "records" / "policy").mkdir(parents=True)
    for name in RECORDS:
        (build / "records" / f"{name}.txt").write_text(
            f"{name}: PASS {REPO}/build/mvp/gcc/be-mvp.bin\n" +
            ("k3_ssh=user@fakehost at 192.0.2.7\n"
             if name == "run-tool-check" else ""), encoding="ascii")
    for name in POLICY_RECORDS + ("undeclared-flow.txt",):
        (build / "records" / "policy" / name).write_text(
            f"BE_MVP_POLICY: PASS {name}\n", encoding="ascii")
    (build / "capture").mkdir()
    for name in CAPTURE_RECORDS:
        (build / "capture" / f"{name}.txt").write_text(
            f"BE_MVP_CAPTURE_{name.upper()}: PASS\n", encoding="ascii")
    suite = build / "qemu" / "suite"
    suite.mkdir(parents=True)
    rows = ["\t".join(ATTEMPT_COLUMNS)]
    attempts = (("gcc", "k3-like", 1, "1", "REFUSED", "gcc"),
                ("gcc", "k3-like", 2, "4", "PASS", "gcc"),
                ("gcc", "payload", 1, "0", "PASS", "variants/gcc/payload"),
                ("gcc", "te-poc-k3-like", 1, "0", "PASS", "gcc/te-poc"),
                ("gcc", "anchor-k3-like", 1, "5", "PASS", "gcc/anchor"))
    tree = build / "partition" / "two-guests" / "payload" / "plain"
    tree.mkdir(parents=True)
    (tree / "payload.dtb").write_bytes(b"\xd0\x0d\xfe\xed tree\n")
    for toolchain, run_name, attempt, hart, verdict, directory in attempts:
        stem = f"{toolchain}-{run_name}.{attempt}"
        elf = f"{directory}/be-mvp-boot.elf"
        image = directory.split("/")[-1] if "/" in directory else "two-guests"
        (suite / f"{stem}.console.log").write_bytes(b"BE_MVP:01\r\n")
        (suite / f"{stem}.check.txt").write_text(
            f"capture {suite}/{stem}.console.log\n", encoding="ascii")
        (suite / f"{stem}.oracle.json").write_text("{}\n", encoding="ascii")
        judged(build, suite / f"{stem}.result.json", image, verdict,
               {"hart0_idle_ticks": 7} if verdict == "PASS" else {})
        columns = ("off", "-", "-", "-")
        record = NOT_APPLICABLE
        if run_name == "payload":
            columns = ("on", "plain", file_sha(tree / "payload.dtb"), "boot")
            record = ("BE_MVP_BOUNDARY: PASS image=payload pair=two-guests "
                      "pmp_mode=plain control_hart=boot harts=0:boot,"
                      "1:never-started,2:never-started,3-7:never-started "
                      "identity=0123456789ab\n")
        (suite / f"{stem}.boundary.txt").write_text(record, encoding="ascii")
        if run_name == "payload":
            # The payload stands in for a breach image (M11-7): a plan
            # beside its ELF, and its attempt's hook record.
            (build / directory / BREACH_PLAN).write_text("{}\n",
                                                         encoding="ascii")
            (suite / f"{stem}.breach.txt").write_text(
                "row A1 denied cause=0x5 stval=0x117e00000 ok\n"
                "BE_MVP_BREACH: PASS image=payload boundary=on hart=1 rows=1 "
                "denied=1 illegal=0 refused=0 allowed=0 words=0 devices=0\n",
                encoding="ascii")
        rows.append("\t".join((toolchain, run_name, str(attempt), hart, "0",
                               verdict, "0" * 64, elf,
                               file_sha(build / elf)) + columns))
    (suite / "attempts.tsv").write_text("\n".join(rows) + "\n",
                                        encoding="ascii")
    for relative in ("gen/partition", "records/partition",
                     "partition/two-guests", "partition/te-poc",
                     "partition/anchor"):
        directory = build / relative
        directory.mkdir(parents=True, exist_ok=True)
        (directory / "fixture.json").write_text("{}\n", encoding="ascii")
    (suite / "summary.txt").write_text(
        "BE_MVP_QEMU_TOOLCHAIN[gcc]: runs=1 attempts=2 refused=1\n"
        "BE_MVP_QEMU: PASS runs=2 attempts=3 refused=1\n", encoding="ascii")
    rows = ["\t".join(TYPED_COLUMNS)]
    elf = "variants/gcc/te-poc-shell/be-mvp-boot.elf"
    for attempt, hart, verdict in ((1, "1", "REFUSED"), (2, "6", "PASS")):
        directory = build / "qemu" / "gcc" / "te-poc-shell" / \
            f"attempt-{attempt}"
        directory.mkdir(parents=True)
        for name in TYPED_FILES:
            (directory / name).write_text(f"{name} {attempt} {directory}\n",
                                          encoding="ascii")
        (directory / "boundary.txt").write_text(NOT_APPLICABLE,
                                                encoding="ascii")
        judged(build, directory / "result.json", "te-poc-shell", verdict)
        rows.append("\t".join(("gcc", "te-poc-shell", str(attempt), hart, "0",
                               verdict, "0" * 64, elf, file_sha(build / elf),
                               "193", "22", "8.0", "off", "-", "-", "-")))
    (build / "qemu" / "sessions.tsv").write_text("\n".join(rows) + "\n",
                                                 encoding="ascii")
    (build / "qemu" / "sessions.txt").write_text(
        "BE_MVP_SESSION[gcc/te-poc-shell]: PASS attempts=2 refused=1\n"
        "BE_MVP_SESSIONS: PASS sessions=1 attempts=2 refused=1\n",
        encoding="ascii")
    for relative in ("gcc", "clang", "gcc/te-poc", "gcc/anchor"):
        (build / relative / QEMU_IMAGE).write_bytes(
            f"{relative}/{QEMU_IMAGE}\n".encode("ascii"))
    for name, image, digest, harts in (
            ("two-guests-gcc", "gcc", None, ("REFUSED none 1", "PASS PASS 3")),
            ("two-guests-clang", "clang", "f" * 64, ("PASS PASS 0",)),
            ("te-poc-gcc", "gcc/te-poc", None, ("PASS PASS 5",)),
            ("anchor-gcc", "gcc/anchor", None, ("PASS PASS 4",))):
        directory = build / REHEARSALS / name
        # te-poc's case under the boundary (the payload tree stands in for
        # its own), the others off.
        on = name == "te-poc-gcc"
        lines = [f"label={name.rsplit('-', 1)[0]}/{name.rsplit('-', 1)[1]}",
                 f"image={image}/be-mvp-boot.img", "image_sha256=" + (
                     digest or file_sha(build / image / "be-mvp-boot.img")),
                 "boundary=" + ("on" if on else "off"),
                 "pmp_mode=" + ("plain" if on else "-"),
                 "dtb_sha256=" + (file_sha(tree / "payload.dtb") if on
                                  else "-"),
                 "control_hart=" + ("boot" if on else "-")]
        for number, attempt in enumerate(harts, 1):
            session, check, hart = attempt.split()
            (directory / f"attempt-{number}").mkdir(parents=True)
            (directory / f"attempt-{number}" / "console.log").write_bytes(
                f"{name} {number}\n".encode("ascii"))
            (directory / f"attempt-{number}" / "oracle.json").write_text(
                "{}\n", encoding="ascii")
            (directory / f"attempt-{number}" / "boundary.txt").write_text(
                "BE_MVP_BOUNDARY: PASS image=te-poc pair=te-poc "
                "pmp_mode=plain control_hart=boot harts=0:boot,1:confined,"
                "2:confined,3-7:never-started identity=0123456789ab\n"
                if on else NOT_APPLICABLE, encoding="ascii")
            lines.append(f"attempt={number} session={session} check={check} "
                         f"check_exit=0 boot_hart={hart} qemu_exit=0 "
                         f"disk=same console_sha256={'0' * 64}")
        lines.append(f"BE_MVP_UBOOT_REHEARSAL[{lines[0][6:]}]: PASS "
                     f"attempts={len(harts)}")
        (directory / "status.txt").write_text("\n".join(lines) + "\n",
                                              encoding="ascii")
    (build / REHEARSALS / "summary.txt").write_text(
        "BE_MVP_UBOOT_REHEARSAL: PASS cases=4 attempts=5 refused=1\n",
        encoding="ascii")
    judged(build, build / REHEARSALS / "te-poc-gcc" / "attempt-1" /
           "result.json", "te-poc", "PASS")
    return build


def self_test(scratch):
    if scratch.exists():
        shutil.rmtree(scratch)
    scratch.mkdir(parents=True)
    results = []

    def case(name, condition):
        results.append(bool(condition))
        print(f"{'ok  ' if condition else 'FAIL'} {name}")

    def refused(function, *arguments):
        try:
            function(*arguments)
        except Refused as error:
            return str(error)
        return None

    build = synthetic_build(scratch / "one")
    first, second = scratch / "bundle-1", scratch / "bundle-2"
    home = str(scratch)
    quiet = open(os.devnull, "w", encoding="ascii")
    stdout, sys.stdout = sys.stdout, quiet
    try:
        development(build, first, home)
        development(build, second, home)
    finally:
        sys.stdout = stdout
    names = [str(path.relative_to(first)) for path in bundle_files(first)]
    case("two bundles of one input set are byte-identical",
         names == [str(path.relative_to(second))
                   for path in bundle_files(second)] and
         all((first / name).read_bytes() == (second / name).read_bytes()
             for name in names + ["MANIFEST.sha256"]))
    case("the bundle holds every part", all(
        (first / name).is_file() for name in (
            "bundle.txt", "tool-record.txt", "tool-lock.conf",
            "scenario/scenario.json", "scenario/expect/two-guests.json",
            "images.sha256", "records/budgets.txt",
            "records/capture-mutation-test.txt", "qemu/attempts.tsv",
            "qemu/gcc-k3-like.1.console.log", "refusals.tsv", "costs.tsv",
            "rehearsal/two-guests-gcc/status.txt",
            "rehearsal/two-guests-gcc/attempt-2/console.log")))
    case("the firmware base is an identity input",
         any(line.endswith(f"  {FIRMWARE_IMAGE}") for line in
             (first / "images.sha256").read_text(
                 encoding="ascii").splitlines()))
    case("the firmware without the boundary extension is an identity "
         "input", any(line.endswith(f"  {FIRMWARE_NB_IMAGE}") for line in
                      (first / "images.sha256").read_text(
                          encoding="ascii").splitlines()))
    case("te-poc's scenario, policy, report, records, run, and rehearsal",
         all((first / name).is_file() for name in (
             "scenario/te-poc/scenario.json", "scenario/te-poc/policy.te",
             "scenario/te-poc/authority-report.json",
             "scenario/te-poc/expect/te-poc.json",
             "records/policy/te-poc.txt", "records/policy/te-poc.json",
             "records/policy/mutation-test.txt",
             "records/policy/undeclared-flow.txt",
             "qemu/gcc-te-poc-k3-like.1.console.log",
             "rehearsal/te-poc-gcc/status.txt")) and
         " gcc/te-poc/be-mvp-boot.img\n" in
         (first / "images.sha256").read_text(encoding="ascii") and
         "rehearsal\tgcc\tte-poc\t1\t0\t5\tPASS" in
         (first / "refusals.tsv").read_text(encoding="ascii") and
         re.search(r"^scenario=te-poc scenario_sha256=[0-9a-f]{64} "
                   r"authority-report\.json=[0-9a-f]{64} "
                   r"policy\.te=[0-9a-f]{64}$",
                   (first / "bundle.txt").read_text(encoding="ascii"),
                   re.M))
    case("anchor's scenario, policy, report, records, run, rehearsal, and "
         "guest module",
         all((first / name).is_file() for name in (
             "scenario/anchor/scenario.json", "scenario/anchor/policy.te",
             "scenario/anchor/authority-report.json",
             "scenario/anchor/expect/anchor.json",
             "records/policy/anchor.txt", "records/policy/anchor.json",
             "qemu/gcc-anchor-k3-like.1.console.log",
             "rehearsal/anchor-gcc/status.txt")) and
         all(f" {name}\n" in (first / "images.sha256").read_text(
             encoding="ascii") for name in ("gcc/anchor/be-mvp-boot.img",
                                            "guest/be-mgmt.ko",
                                            "guest/busybox",
                                            "guest/musl-libc.a")) and
         "rehearsal\tgcc\tanchor\t1\t0\t4\tPASS" in
         (first / "refusals.tsv").read_text(encoding="ascii") and
         "policy_check_anchor=BE_MVP_POLICY: PASS anchor.txt" in
         (first / "bundle.txt").read_text(encoding="ascii"))
    check_text = (first / "qemu" / "gcc-k3-like.1.check.txt").read_bytes()
    case("recorded paths are rewritten to <repo> and <home>",
         b"<repo>/build/mvp/gcc/be-mvp.bin" in
         (first / "records" / "budgets.txt").read_bytes() and
         b"<home>/one/build/qemu/suite/" in check_text and
         str(REPO).encode() not in check_text)
    case("a record's ssh target and address are code names in the bundle",
         (first / "records" / "run-tool-check.txt").read_bytes().endswith(
             b"\nk3_ssh=<board-ssh> at <ip>\n"))
    case("refusals count the refused attempt and its boot hart",
         "qemu\tgcc\tk3-like\t2\t1\t1,4\tPASS" in
         (first / "refusals.tsv").read_text(encoding="ascii"))
    case("costs come from passing runs only",
         (first / "costs.tsv").read_text(encoding="ascii").splitlines() ==
         ["toolchain\trun\thart0_idle_ticks", "gcc\tk3-like\t7",
          "gcc\tpayload\t7", "gcc\tte-poc-k3-like\t7",
          "gcc\tanchor-k3-like\t7"])
    bundle_text = (first / "bundle.txt").read_text(encoding="ascii")
    case("a rehearsal case on another image is left out as stale, and so "
         "is the summary", "rehearsal_two-guests-clang=stale" in bundle_text
         and "\nrehearsal=stale\n" in bundle_text and
         not (first / "rehearsal" / "two-guests-clang").exists() and
         not (first / "rehearsal" / "summary.txt").exists())
    case("the sessions: each attempt's records, the table, the summary, "
         "and their refusals row",
         all((first / "sessions" / name).is_file() for name in (
             "sessions.txt", "sessions.tsv",
             "gcc/te-poc-shell/attempt-1/typed.txt",
             "gcc/te-poc-shell/attempt-2/nonce.txt",
             "gcc/te-poc-shell/attempt-2/session.txt")) and
         "session\tgcc\tte-poc-shell\t2\t1\t1,6\tPASS" in
         (first / "refusals.tsv").read_text(encoding="ascii") and
         "\nsessions=BE_MVP_SESSIONS: PASS sessions=1 attempts=2 refused=1\n"
         in bundle_text and b"<home>/one/build/qemu/gcc/te-poc-shell/" in
         (first / "sessions" / "gcc" / "te-poc-shell" / "attempt-2" /
          "typed.txt").read_bytes())
    case("a rehearsal case's refused attempt and boot harts",
         "rehearsal\tgcc\ttwo-guests\t2\t1\t1,3\tPASS" in
         (first / "refusals.tsv").read_text(encoding="ascii"))
    case("the bundle verifies", verify(first) == [])
    listed = dict(line.split("  ", 1)[::-1] for line in (
        first / "MANIFEST.sha256").read_text(encoding="ascii").splitlines())
    exported = ["qemu/gcc-anchor-k3-like.1.log.json",
                "qemu/gcc-k3-like.2.log.json",
                "qemu/gcc-te-poc-k3-like.1.log.json",
                "rehearsal/te-poc-gcc/attempt-1/log.json",
                "sessions/gcc/te-poc-shell/attempt-2/log.json"]
    case("each export where its image logs, beside its result.json, with the "
         "SHA-256 its result names, in the manifest; none for a refused "
         "attempt or a pre-measurement image (payload)",
         sorted(name for name in listed if name.endswith("log.json")) ==
         exported and all(listed[name] == json.loads((first / (
             name[:-8] + "result.json")).read_text(encoding="ascii"))[
                 "log"]["export_sha256"] for name in exported) and
         "\nlog_exports=5\n" in bundle_text)
    sources = sorted(path.relative_to(build).as_posix() for path in (
        build / "references").rglob("*") if path.is_file())
    case("every reference and its pin, byte for byte, in the manifest, an "
         "image no attempt ran (clang/probe-platform) among them",
         sorted(name for name in listed if name.startswith("references/"))
         == sources and "references/clang/probe-platform.json" in listed
         and all(listed[name] == file_sha(build / name) for name in sources)
         and "\nreferences=6\n" in bundle_text)
    result = build / REHEARSALS / "te-poc-gcc" / "attempt-1" / "result.json"
    original = result.read_bytes()
    result.write_bytes(original.replace(file_sha(
        build / "references" / "gcc" / "te-poc.json").encode(), b"0" * 64))
    stdout, sys.stdout = sys.stdout, quiet
    try:
        development(build, scratch / "bundle-4", home)
    finally:
        sys.stdout = stdout
    result.write_bytes(original)
    case("a rehearsal case judged against another reference is left out as "
         "stale", "\nrehearsal_te-poc-gcc=stale\n" in (
             scratch / "bundle-4" / "bundle.txt").read_text(encoding="ascii")
         and not (scratch / "bundle-4" / "rehearsal" / "te-poc-gcc").exists())
    shutil.rmtree(build / REHEARSALS / "two-guests-clang")
    third = scratch / "bundle-3"
    stdout, sys.stdout = sys.stdout, quiet
    try:
        development(build, third, home)
    finally:
        sys.stdout = stdout
    case("with every case current, the rehearsal's summary is kept",
         "\nrehearsal=BE_MVP_UBOOT_REHEARSAL: PASS cases=4 attempts=5 "
         "refused=1\n" in (third / "bundle.txt").read_text(encoding="ascii")
         and (third / "rehearsal" / "summary.txt").is_file())
    (third / "qemu" / "gcc-te-poc-k3-like.1.log.json").write_bytes(b"{}\n")
    (third / "references" / "gcc" / "te-poc.sha256").write_bytes(b"x\n")
    case("verification covers the exports and the references",
         verify(third) == ["qemu/gcc-te-poc-k3-like.1.log.json has changed",
                           "references/gcc/te-poc.sha256 has changed"])
    tampered = first / "qemu" / "gcc-k3-like.2.console.log"
    tampered.write_bytes(tampered.read_bytes() + b"x")
    (first / "extra.txt").write_text("x\n", encoding="ascii")
    (first / "costs.tsv").unlink()
    findings = verify(first)
    case("a changed, an unlisted, and a missing file fail verification",
         findings == ["costs.tsv is listed but missing",
                      "extra.txt is not listed",
                      "qemu/gcc-k3-like.2.console.log has changed"])

    stale = build / "variants" / "gcc" / "payload" / "be-mvp-boot.elf"
    original = stale.read_bytes()
    stale.write_bytes(original + b"changed")
    case("an attempt whose image changed refuses the bundle",
         "ran variants/gcc/payload/be-mvp-boot.elf" in
         (refused(development, build, scratch / "bundle-3", home) or ""))
    stale.write_bytes(original)
    stale = build / "variants" / "gcc" / "te-poc-shell" / "be-mvp-boot.elf"
    original = stale.read_bytes()
    stale.write_bytes(original + b"changed")
    case("a session whose image changed refuses the bundle",
         "ran variants/gcc/te-poc-shell/be-mvp-boot.elf" in
         (refused(development, build, scratch / "bundle-3", home) or ""))
    stale.write_bytes(original)
    record = build / "qemu" / "gcc" / "te-poc-shell" / "attempt-2" / \
        "typed.txt"
    record.unlink()
    case("a session attempt's missing keys refuse the bundle",
         "typed.txt is missing" in
         (refused(development, build, scratch / "bundle-3", home) or ""))
    record.write_text("typed\n", encoding="ascii")
    record = build / "qemu" / "suite" / "gcc-k3-like.2.oracle.json"
    record.unlink()
    case("a QEMU attempt's missing oracle refuses the bundle",
         "oracle.json is missing" in
         (refused(development, build, scratch / "bundle-3", home) or ""))
    record.write_text("{}\n", encoding="ascii")
    record = build / "qemu" / "gcc" / "te-poc-shell" / "attempt-2" / \
        "oracle.json"
    record.unlink()
    case("a session attempt's missing oracle refuses the bundle",
         "oracle.json is missing" in
         (refused(development, build, scratch / "bundle-3", home) or ""))
    record.write_text("{}\n", encoding="ascii")
    record = build / REHEARSALS / "te-poc-gcc" / "attempt-1" / "oracle.json"
    record.unlink()
    case("a rehearsal attempt's missing oracle refuses the bundle",
         "rehearsal te-poc-gcc/attempt-1/oracle.json is missing" in
         (refused(development, build, scratch / "bundle-3", home) or ""))
    record.write_text("{}\n", encoding="ascii")
    table = build / "qemu" / "suite" / "attempts.tsv"
    original = table.read_text(encoding="ascii")
    table.write_text(original.replace("variants/gcc/payload/be-mvp-boot.elf",
                                      "../../etc/be-mvp-boot.elf"),
                     encoding="ascii")
    case("a recorded image path outside its form refuses the bundle",
         "is not of its form" in
         (refused(development, build, scratch / "bundle-3", home) or ""))
    tree = build / "partition" / "two-guests" / "payload" / "plain" / \
        "payload.dtb"
    for name, old, new in (
            ("a boundary-on attempt without its step",
             "\tplain\t" + file_sha(tree) + "\tboot",
             "\tplain\t" + file_sha(tree) + "\t-"),
            ("a boundary-on attempt of another step than its record's",
             "\tplain\t" + file_sha(tree) + "\tboot",
             "\tplain\t" + file_sha(tree) + "\tconfined"),
            ("a boundary-on attempt in another PMP mode than its record's",
             "\tplain\t" + file_sha(tree), "\tsmepmp\t" + file_sha(tree)),
            ("a boundary-off attempt with a PMP mode",
             "\toff\t-\t-\t-\n", "\toff\tplain\t-\t-\n")):
        table.write_text(original.replace(old, new, 1), encoding="ascii")
        case(f"{name} refuses the bundle",
             "do not agree" in
             (refused(development, build, scratch / "bundle-3", home) or ""))
    # M11-8: a step-2 attempt, and its record naming step 2.
    second_step = scratch / "step-2.boundary.txt"
    second_step.write_text(
        "BE_MVP_BOUNDARY: PASS image=two-guests pair=two-guests "
        "pmp_mode=smepmp control_hart=confined harts=0:confined,1:confined,"
        "2:confined,3-7:never-started identity=0123456789ab\n",
        encoding="ascii")
    step_row = {"boundary": "on", "pmp_mode": "smepmp",
                "dtb_sha256": file_sha(tree), "control_hart": "confined"}
    case("a step-2 attempt whose record names step 2 agrees",
         refused(boundary_row, step_row, ["step 2"], second_step) is None)
    case("a step-1 attempt whose record names step 2 refuses",
         "do not agree" in (refused(boundary_row, dict(
             step_row, control_hart="boot"), ["step 1"], second_step) or ""))
    table.write_text(original.replace(file_sha(tree), "e" * 64),
                     encoding="ascii")
    case("a boundary-on attempt's tree that no partition output has "
         "refuses the bundle", "that no partition output has" in
         (refused(development, build, scratch / "bundle-3", home) or ""))
    table.write_text(original, encoding="ascii")
    record = build / "qemu" / "suite" / "gcc-payload.1.breach.txt"
    original = record.read_text(encoding="ascii")
    case("a breach image's attempt has its hook record and its plan in the "
         "bundle", (first / "qemu" / "gcc-payload.1.breach.txt").read_text(
             encoding="ascii") == original and
         (first / "qemu" / "breach" / "gcc-payload.plan.json").is_file() and
         not (first / "qemu" / "gcc-k3-like.2.breach.txt").exists())
    for name, text, reason in (
            ("whose hook record names another boundary",
             original.replace("boundary=on", "boundary=off"), "do not agree"),
            ("whose hook record names another image",
             original.replace("image=payload", "image=breach-g0"),
             "do not agree"),
            ("whose hook record has no verdict line",
             original.splitlines()[0] + "\n", "do not agree")):
        record.write_text(text, encoding="ascii")
        case(f"a breach image's attempt {name} refuses the bundle",
             reason in (refused(development, build, scratch / "bundle-3",
                                home) or ""))
    record.write_text("BE_MVP_BREACH: FAIL the oracle's read did not "
                      "complete\n", encoding="ascii")
    stdout, sys.stdout = sys.stdout, quiet
    try:
        unjudged = refused(development, build, scratch / "bundle-3", home)
    finally:
        sys.stdout = stdout
    case("a breach image's attempt that could not be judged has its record",
         unjudged is None)
    record.write_text(original.replace(" hart=1 ", " hart=0 "),
                      encoding="ascii")
    stdout, sys.stdout = sys.stdout, quiet
    try:
        control = refused(development, build, scratch / "bundle-3", home)
    finally:
        sys.stdout = stdout
    case("a breach image's attempt whose hook record names the control "
         "hart (M11-8) has its record", control is None)
    record.unlink()
    case("a breach image's attempt without its hook record refuses the "
         "bundle", "gcc-payload.1.breach.txt is missing" in
         (refused(development, build, scratch / "bundle-3", home) or ""))
    record.write_text(original, encoding="ascii")
    # M11-B: halt_row() and the bundle's copy; the last record a stray.
    mark = build / "k3" / "check" / "expect" / "te-poc-k3-like.json"
    mark.parent.mkdir(parents=True)
    record = build / "qemu" / "suite" / "gcc-te-poc-k3-like.1.halt.txt"
    ok, copy = ("BE_MVP_HALT: PASS image=te-poc-k3-like boundary=off x\n",
                scratch / "bundle-3" / "qemu" / record.name)
    for text, marked, want in (
            ("", 1, "agree"), (ok.replace("=te-poc-", "="), 1, "agree"),
            ("BE_MVP_HALT: FAIL x\n", 1, ""), (ok, 1, ""), (ok, 0, "agree")):
        mark.write_text("{" + '"halt": 1, ' * marked +
                        '"image": "te-poc-k3-like"}', encoding="ascii")
        if text:
            record.write_text(text, encoding="ascii")
        with contextlib.redirect_stdout(quiet):
            found = refused(development, build, scratch / "bundle-3", home)
        case(f"a halt record {text.split()[1:3]}, marked={marked}: " +
             (want and "refused" or "bundled"), want in (found or "") and (
                 want or copy.is_file() and copy.read_text() == text))
    mark.unlink(), record.unlink()
    # M15-3f: io_row(), each way.
    (scratch / "io").mkdir()
    for run_name, text, want in (
            ("io-service-k3-like", "rule stop ok\nBE_MVP_IO: PASS x\n", ""),
            ("io-service-k3-like", "BE_MVP_IO: FAIL no read\n", ""),
            ("io-service-k3-like", None, "agree"),
            ("io-service-k3-like", "rule stop ok\n", "agree"),
            ("anchor-k3-like", "BE_MVP_IO: PASS x\n", "agree")):
        record = scratch / "io" / f"gcc-{run_name}.1.io.txt"
        record.unlink(missing_ok=True)
        if text is not None:
            record.write_text(text, encoding="ascii")
        found = refused(io_row, {"run": run_name, "stem": record.name[:-7]},
                        [run_name], scratch / "io")
        case(f"a judge's record {text!r} of {run_name}: " +
             (want and "refused" or "kept"), want in (found or "") if want
             else found is None)
    record = build / "qemu" / "suite" / "gcc-k3-like.2.boundary.txt"
    record.write_text("BE_MVP_BOUNDARY: PASS image=two-guests\n",
                      encoding="ascii")
    case("a boundary-off attempt with a boundary verdict refuses the bundle",
         "do not agree" in
         (refused(development, build, scratch / "bundle-3", home) or ""))
    record.write_text(NOT_APPLICABLE, encoding="ascii")
    status = build / REHEARSALS / "te-poc-gcc" / "status.txt"
    original = status.read_text(encoding="ascii")
    status.write_text(original.replace("control_hart=boot\n",
                                       "control_hart=-\n"), encoding="ascii")
    case("a boundary-on rehearsal case without its step refuses the "
         "bundle", "status.txt row" in
         (refused(development, build, scratch / "bundle-3", home) or ""))
    status.write_text(original.replace("control_hart=boot\n",
                                       "control_hart=confined\n"),
                      encoding="ascii")
    case("a boundary-on rehearsal case of another step than its record's "
         "refuses the bundle", "status.txt row" in
         (refused(development, build, scratch / "bundle-3", home) or ""))
    status.write_text(original.replace("boundary=on\n", ""),
                      encoding="ascii")
    case("a rehearsal case that names no boundary refuses the bundle",
         "does not name its boundary" in
         (refused(development, build, scratch / "bundle-3", home) or ""))
    status.write_text(original, encoding="ascii")
    table = build / "qemu" / "sessions.tsv"
    original = table.read_text(encoding="ascii")
    table.write_text(original.replace("\toff\t-\t-\t-\n",
                                      "\ton\tplain\t" + file_sha(tree) +
                                      "\tboot\n", 1), encoding="ascii")
    case("a session's boundary-on row with a NOT-APPLICABLE record "
         "refuses the bundle", "sessions.tsv row" in
         (refused(development, build, scratch / "bundle-3", home) or "") and
         "do not agree" in
         (refused(development, build, scratch / "bundle-3", home) or ""))
    table.write_text(original, encoding="ascii")
    # M11-7 (D-10's negative 1): k3-like's attempts stand in for
    # boundary-absent's, their expectation naming the firmware without the
    # boundary extension.
    expectation = build / "gen" / "expect" / "two-guests.json"
    firmware = build / FIRMWARE_NB_IMAGE
    kept = firmware.read_bytes()
    firmware.unlink()
    expectation.write_text('{"boundary": {"firmware": "no-boundary"}}\n',
                           encoding="ascii")
    case("a run under the firmware without the boundary extension refuses "
         "the bundle when that image is missing, naming it",
         f"{firmware} is missing, and gcc-k3-like.1, gcc-k3-like.2 booted "
         f"it" in
         (refused(development, build, scratch / "bundle-3", home) or ""))
    expectation.write_text("{}\n", encoding="ascii")
    fifth = scratch / "bundle-5"
    stdout, sys.stdout = sys.stdout, quiet
    try:
        development(build, fifth, home)
    finally:
        sys.stdout = stdout
    case("a build with no such run needs no second firmware",
         not any(line.endswith(f"  {FIRMWARE_NB_IMAGE}") for line in
                 (fifth / "images.sha256").read_text(
                     encoding="ascii").splitlines()))
    firmware.write_bytes(kept)
    record = build / "records" / "budgets.txt"
    record.unlink()
    case("a missing record refuses the bundle",
         "records missing: budgets" in
         (refused(development, build, scratch / "bundle-3", home) or ""))
    record.write_text("budgets\n", encoding="ascii")
    record = build / "records" / "policy" / "te-poc.txt"
    record.unlink()
    case("a missing policy record refuses the bundle",
         "records missing: policy/te-poc.txt" in
         (refused(development, build, scratch / "bundle-3", home) or ""))
    record.write_text("BE_MVP_POLICY: PASS\n", encoding="ascii")
    record = build / "gen" / "te-poc" / "authority-report.json"
    original = record.read_bytes()
    record.write_bytes(original.replace(b"6", b"7"))
    case("a report that is not the one SCENARIO.txt names refuses the bundle",
         "is not the report SCENARIO.txt names" in
         (refused(development, build, scratch / "bundle-3", home) or ""))
    record.write_bytes(original)

    def refusal():
        return refused(development, build, scratch / "bundle-3", home) or ""
    suite = build / "qemu" / "suite"
    export = suite / "gcc-te-poc-k3-like.1.log.json"
    original = export.read_bytes()
    export.unlink()
    missing = refusal()
    export.write_bytes(original)
    record = build / "qemu" / "gcc" / "te-poc-shell" / "attempt-2" / \
        "result.json"
    data = json.loads(record.read_text(encoding="ascii"))
    data["log"]["export_sha256"] = None
    record.write_text(json.dumps(data) + "\n", encoding="ascii")
    unnamed = refusal()
    judged(build, record, "te-poc-shell", "PASS")
    case("an attempt whose image logs but whose export is missing, or whose "
         "result names none, refuses the bundle, naming its stem",
         "gcc-te-poc-k3-like.1: its export gcc-te-poc-k3-like.1.log.json is "
         "missing" in missing and "session gcc/te-poc-shell/attempt-2: its "
         "image te-poc-shell logs, but its result.json records no export"
         in unnamed)
    found, record = [], suite / "gcc-te-poc-k3-like.1.result.json"
    for value in ({"header": {}, "schema": "be-mvp-log-v0"},
                  {"header": [], "schema": EXPORT_SCHEMA}):
        judged(build, record, "te-poc", "PASS", {"hart0_idle_ticks": 7},
               json.dumps(value).encode("ascii"))
        found.append(refusal())
    judged(build, record, "te-poc", "PASS", {"hart0_idle_ticks": 7})
    export.write_bytes(f'{{"header": {{}}, "schema": "{EXPORT_SCHEMA}"}}\n'
                       .encode("ascii"))
    found.append(refusal())
    export.write_bytes(original)
    case("an export not of the be-mvp-log-v1 schema, or whose header is not "
         "an object, though its result names it, or not the one its result "
         "names, refuses the bundle",
         all("gcc-te-poc-k3-like.1.log.json is not a be-mvp-log-v1 export "
             "with a header object" in text for text in found[:2]) and
         "gcc-te-poc-k3-like.1.log.json is not the export its "
         "gcc-te-poc-k3-like.1.result.json records (export_sha256)" in
         found[2])
    found = []
    for stem in ("gcc-payload.1", "gcc-k3-like.1"):
        (suite / f"{stem}.log.json").write_bytes(original)
        found.append(refusal())
        (suite / f"{stem}.log.json").unlink()
    case("an export of a pre-measurement image, or of a refused attempt, "
         "refuses the bundle",
         "gcc-payload.1: its image payload logs nothing (pre-measurement), "
         "but it has an export" in found[0] and "gcc-k3-like.1: "
         "gcc-k3-like.1.log.json is no export its gcc-k3-like.1.result.json "
         "records" in found[1])
    record = build / "references" / "gcc" / "anchor.json"
    original = record.read_bytes()
    record.unlink()
    case("a reference missing for an image the attempts ran refuses the "
         "bundle", "gcc-anchor-k3-like.1: no reference gcc/anchor.json" in
         refusal())
    record.write_bytes(original)
    reference_file(build, "gcc", "te-poc", "complete", "another")
    found = [refusal()]
    record = build / "references" / "gcc" / "te-poc.json"
    reference_file(build, "gcc", "te-poc", "complete")
    record.write_bytes(record.read_bytes().replace(b"null", b"0"))
    found.append(refusal())
    reference_file(build, "gcc", "te-poc", "complete")
    case("a reference other than the one an attempt was judged against, or "
         "not its pin's, refuses the bundle",
         "gcc-te-poc-k3-like.1 was judged against reference " in found[0] and
         "te-poc.sha256 is not the pin of te-poc.json" in found[1])
    (scratch / "not-a-bundle").mkdir()
    case("an existing directory that is not a bundle is never replaced",
         "is not a bundle" in
         (refused(development, build, scratch / "not-a-bundle", home) or ""))

    # M11-B: what check makes for the board joins the bundle, and a build
    # without it bundles as before.
    case("a build without the board's outputs bundles none of them",
         "  k3/" not in (first / "images.sha256").read_text(encoding="ascii")
         and not (first / "records" / "k3").exists())
    before = image_manifest(build)
    board_tree = build / "k3" / "check" / "tree" / "board.dtb"
    board_tree.parent.mkdir(parents=True)
    board_tree.write_bytes(b"a board tree\n")
    reference_file(build, "gcc", "k3-board", "complete",
                   base="k3/check/references")
    (build / "records" / "k3").mkdir()
    (build / "records" / "k3" / "k3-frame-check.txt").write_text(
        "BE_MVP_K3_FRAME: PASS\n", encoding="ascii")
    stdout, sys.stdout = sys.stdout, quiet
    try:
        development(build, scratch / "bundle-k3", home)
    finally:
        sys.stdout = stdout
    board_bundle = scratch / "bundle-k3"
    after = image_manifest(build)
    case("the board's outputs, records, and references join the bundle, "
         "after every earlier line", after[:len(before)] == before and
         [path for _, path in after[len(before):]] == [
             "k3/check/references/gcc/k3-board.json",
             "k3/check/references/gcc/k3-board.sha256",
             "k3/check/tree/board.dtb"] and all(
             (board_bundle / name).is_file() for name in (
                 "records/k3/k3-frame-check.txt",
                 "references/gcc/k3-board.json",
                 "references/gcc/k3-board.sha256")))
    case("a boundary-on attempt may run a board tree that check made",
         refused(boundary_trees, [{"boundary": "on", "stem": "x",
                                   "dtb_sha256": file_sha(board_tree)}],
                 image_manifest(build)) is None)
    case("an attempt's image may lie under k3/check/, and nowhere else "
         "under k3/", ELF_FORM.match("k3/check/breach/gcc/k3-breach-g1/"
                                     "be-mvp-boot.elf") and not
         ELF_FORM.match("k3/work/breach/gcc/k3-breach-g1/be-mvp-boot.elf"))
    # M15-3f: io-service's test images join the manifest, the image names
    # of a test's directory and nothing else of it.
    test_dir = build / "gcc" / "io-tests" / "t-x"
    test_dir.mkdir(parents=True)
    for name in ("be-mvp-boot.elf", "be-mvp.bin", "be-mvp.map"):
        (test_dir / name).write_bytes(name.encode())
    listed = [path for _, path in image_manifest(build)]
    case("io-service's test images join the manifest, nothing else of "
         "their directories", "gcc/io-tests/t-x/be-mvp-boot.elf" in listed
         and "gcc/io-tests/t-x/be-mvp.bin" in listed
         and "gcc/io-tests/t-x/be-mvp.map" not in listed)
    shutil.rmtree(test_dir.parent)
    bundle_cases(scratch, board_bundle, first, case, refused)
    reference_file(build, "gcc", "two-guests", "complete",
                   base="k3/check/references")
    case("a board reference of an image that has one already is refused",
         "is a second reference of gcc/two-guests" in
         (refused(references, build) or ""))
    shutil.rmtree(build / "k3")
    shutil.rmtree(build / "records" / "k3")

    # M15-3a: the platform description's records join the bundle where
    # check made them, and a build without them bundles none.
    case("a build without the platform description's records bundles none",
         not (first / "records" / "platform").exists())
    (build / "records" / "platform").mkdir()
    (build / "records" / "platform" / "check-io-service.txt").write_text(
        "BE_MVP_PLATFORM_CHECK: PASS\n", encoding="ascii")
    stdout, sys.stdout = sys.stdout, quiet
    try:
        development(build, scratch / "bundle-platform", home)
    finally:
        sys.stdout = stdout
    joined = (scratch / "bundle-platform" / "records" / "platform" /
              "check-io-service.txt")
    case("the platform description's records join the bundle",
         joined.is_file() and
         joined.read_bytes() == b"BE_MVP_PLATFORM_CHECK: PASS\n")
    shutil.rmtree(build / "records" / "platform")
    io_test_cases(scratch / "io-tests", first, case, refused)
    remap_cases(scratch / "remap", first, case, refused)
    restart_bundle_cases(scratch / "restart", first, case, refused)
    anchor_bundle_cases(scratch / "anchor-tests", first, case, refused)

    campaign = scratch / "campaign" / "20261024T000000Z"
    campaign.mkdir(parents=True)
    image = file_sha(build / "gcc" / "be-mvp-boot.img")
    te_poc_image = file_sha(build / "gcc" / "te-poc" / "be-mvp-boot.img")
    te_poc_report = build / "gen" / "te-poc" / "authority-report.json"
    digests = {digest: path for digest, path in image_manifest(build)}

    def board_run(expect, image_sha, status="0", digest=None, report=None,
                  extra="", reset="method=human\n", listed=True):
        known = [path for path in (build / "gen" / "expect" / expect,
                                   build / "gen" / "te-poc" / "expect" /
                                   expect, build / "gen" / "anchor" /
                                   "expect" / expect) if path.is_file()]
        digest = digest or (file_sha(known[0]) if known else "0" * 64)
        (campaign / "run.txt").write_text(
            f"run={campaign.name}\nimage_sha256={image_sha}\n"
            f"toolchain=gcc\nexpect={expect} expect_sha256={digest}\n"
            + (f"report={report}\n" if report else "") +
            f"variant=none\ncheck_status={status}\n{extra}",
            encoding="ascii")
        (campaign / "reset.txt").unlink(missing_ok=True)
        if reset is not None:
            (campaign / "reset.txt").write_text(reset, encoding="ascii")
        (campaign / "SHA256SUMS").write_text(
            f"{file_sha(campaign / 'reset.txt')}  reset.txt\n"
            if listed and reset is not None else "", encoding="ascii")
        return board_runs(campaign.parent, build, digests)
    host = first.parent / "host.sha256"
    host.write_text(manifest_text(image_manifest(build)), encoding="ascii")
    other = first.parent / "other.sha256"
    other.write_text(host.read_text(encoding="ascii"), encoding="ascii")
    entries = host.read_text(encoding="ascii").splitlines()
    identical, lines = compare_images(host, other)
    case("identical image manifests compare equal",
         identical and lines[-1].endswith(f" same={len(entries)} differing=0"))
    other.write_text("\n".join(["f" * 64 + entries[0][64:]] + entries[2:])
                     + "\n", encoding="ascii")
    identical, lines = compare_images(host, other)
    case("a differing and a missing image fail the comparison",
         not identical and lines[-1].endswith(" differing=2") and
         sum(line.startswith(("differs gcc/be-mvp.elf ",
                              "missing-in-other gcc/be-mvp.bin "))
             for line in lines) == 2)

    rows = board_run("two-guests.json", image, "3")
    case("a board run is bound to its image, and a refused one is stop 6",
         rows[0]["image"] == "gcc/be-mvp-boot.img" and
         rows[0]["verdict"] == "REFUSED" and rows[0]["stop"] == "6" and
         rows[0]["reset"] == "human" and rows[0]["report_path"] is None)
    case("a board run's expectation path is never followed",
         "is not one of BUILD's" in
         (refused(board_run, "../../../etc/passwd", image) or ""))
    case("a board run on an image not built now is refused",
         "not one of BUILD's images" in
         (refused(board_run, "two-guests.json", "e" * 64) or ""))
    report_line = (f"authority-report.json report_sha256="
                   f"{file_sha(te_poc_report)}")
    rows = board_run("te-poc.json", te_poc_image, report=report_line,
                     reset="method=k3ctl\noutcome=reset\n")
    case("a te-poc run's expectation and report are te-poc's (gen/te-poc)",
         rows[0]["expect_path"] == build / "gen" / "te-poc" / "expect" /
         "te-poc.json" and rows[0]["report_path"] == te_poc_report and
         rows[0]["image"] == "gcc/te-poc/be-mvp-boot.img" and
         rows[0]["reset"] == "k3ctl" and rows[0]["stop"] == "none")
    case("an expectation that is not the one the run recorded is refused",
         "expect_sha256" in (refused(board_run, "two-guests.json", image,
                                     "0", "0" * 64) or ""))
    case("a te-poc run without its authority report's SHA-256 is refused",
         "report_sha256" in (refused(board_run, "te-poc.json",
                                     te_poc_image) or ""))
    case("a run without reset.txt, with another method, or with a reset.txt "
         "its SHA256SUMS does not list is refused",
         "no reset.txt" in (refused(lambda: board_run(
             "two-guests.json", image, reset=None)) or "") and
         "method" in (refused(lambda: board_run(
             "two-guests.json", image, reset="method=power\n")) or "") and
         "SHA256SUMS lists" in (refused(lambda: board_run(
             "two-guests.json", image, listed=False)) or ""))
    rows = board_run("te-poc.json", te_poc_image, report=report_line,
                     extra="stop=10 fedora-answered-with-the-run-boot-id\n",
                     reset="method=k3ctl\n")
    case("a passing run whose reset stopped is stop 10 in its row",
         rows[0]["verdict"] == "PASS" and rows[0]["stop"] == "10")
    anchor_report = build / "gen" / "anchor" / "authority-report.json"
    anchor_line = (f"authority-report.json report_sha256="
                   f"{file_sha(anchor_report)}")
    guest = build / "guest"
    measured_line = (f"measured=Image kernel_sha256="
                     f"{file_sha(guest / 'Image')} mvp-guest-g1-anchor.dtb "
                     f"dtb_sha256="
                     f"{file_sha(guest / 'mvp-guest-g1-anchor.dtb')}\n")
    anchor_image = file_sha(build / "gcc" / "anchor" / "be-mvp-boot.img")
    rows = board_run("anchor.json", anchor_image, report=anchor_line,
                     extra=measured_line)
    case("an anchor run's report and measured inputs are anchor's and "
         "BUILD/guest's, as its expectation and run name them",
         rows[0]["report_path"] == anchor_report and
         rows[0]["measured"] == [guest / "Image",
                                 guest / "mvp-guest-g1-anchor.dtb"] and
         rows[0]["image"] == "gcc/anchor/be-mvp-boot.img")
    original = (guest / "mvp-guest-g1-anchor.dtb").read_bytes()
    (guest / "mvp-guest-g1-anchor.dtb").write_bytes(original + b"x")
    other = refused(board_run, "anchor.json", anchor_image, "0", None,
                    anchor_line, measured_line)
    (guest / "mvp-guest-g1-anchor.dtb").write_bytes(original)
    case("an anchor run without its measured= line, or with a measured "
         "input that is not its expectation's, is refused",
         "(measured=)" in (refused(board_run, "anchor.json", anchor_image,
                                   "0", None, anchor_line) or "") and
         "with its expectation's SHA-256" in (other or ""))
    # M9: each board run's export and its image's reference, by the
    # development bundle's rule, on run directories with and without one.
    session, found = scratch / "logs", []
    runs = [{"run": f"20261103T00000{index}Z"} for index in (1, 2, 3)]
    for row, image, verdict in zip(runs, ("te-poc", "payload", "two-guests"),
                                   ("PASS", "PASS", "REFUSED")):
        (session / row["run"]).mkdir(parents=True)
        judged(build, session / row["run"] / "result.json", image, verdict)
    known = references(build)
    logs, ran = board_logs(session, runs, known)
    (session / runs[1]["run"] / "log.json").write_bytes(b"{}\n")
    found.append(refused(board_logs, session, runs, known) or "")
    (session / runs[1]["run"] / "log.json").unlink()
    (session / runs[0]["run"] / "log.json").unlink()
    found.append(refused(board_logs, session, runs, known) or "")
    found.append(refused(board_logs, session, runs, {}) or "")
    case("a board run's export is kept where its image logs, none where it "
         "logs nothing or the run was refused, and one missing, one where "
         "none belongs, or its image's reference missing is refused",
         logs == [(runs[0]["run"], session / runs[0]["run"] / "log.json"),
                  (runs[1]["run"], None), (runs[2]["run"], None)] and
         ran == [("gcc", "payload"), ("gcc", "te-poc"), ("gcc", "two-guests")]
         and "20261103T000002Z: its image payload logs nothing" in found[0]
         and "20261103T000001Z: its export log.json is missing" in found[1]
         and "20261103T000001Z: no reference gcc/te-poc.json" in found[2])

    # Plan revision M4-A.1: in a board record's copies, B0's (rewritten in
    # place) and the mvp/ files (the writer), a run record's ssh target and
    # a reset record's address are code names, and what the rewriting does
    # not cover is refused.
    names, rewrite = scratch / "code-names", rewriter(home, code_names=True)
    kept = ("board_kernel=7.3.0-65.1.riscv64.omni.fc45.riscv64 ver=1.0 v7.2 "
            "dnf5-5.4.2.1-1.fc44 kexec_ssh_status=0\nLinux version 7.2.0 "
            "(be@beryllium) node=cpu@0 be.deny=store@0x84000ff8 "
            "<jamorris@linux.microsoft.com>\nFROM "
            f"registry.fedoraproject.org/fedora@sha256:{'0' * 64}\n")
    (names / "run").mkdir(parents=True)
    (names / "run" / "run.txt").write_text(f"k3_ssh=user@fakehost\n{kept}",
                                           encoding="ascii")
    (names / "reset.txt").write_text(
        "probe_detail=ssh: connect to host 192.0.2.7 port 22: No route to "
        "host\nlast_probe_detail=status 255: user@fakehost: Permission "
        "denied (publickey).\n", encoding="ascii")
    Writer(names / "run", rewrite).copy("mvp/resets/run.txt",
                                        names / "reset.txt")
    rewrite_files(names / "run", rewrite)
    run_text, reset_text = ((names / "run" / name).read_text(encoding="ascii")
                            for name in ("run.txt", "mvp/resets/run.txt"))
    case("a run record's ssh target is k3_ssh=<board-ssh> in the record",
         run_text.startswith("k3_ssh=<board-ssh>\n"))
    case("a reset record's address and ssh target are <ip> and <board-ssh>",
         reset_text == "probe_detail=ssh: connect to host <ip> port 22: No "
         "route to host\nlast_probe_detail=status 255: <board-ssh>: "
         "Permission denied (publickey).\n")
    case("versions, an image digest, the guest's banner, a DT node, a deny "
         "specification, and an e-mail address are kept; nothing written is "
         "identifying", run_text == f"k3_ssh=<board-ssh>\n{kept}" and
         not any(identifying(path, home)
                 for path in bundle_files(names / "run")))
    # U-Boot's drivers print a node and its unit address before a colon.
    Writer(names / "nodes", rewrite).text(
        "boot.txt", "pcie_dw_spacemit pcie@80000000: Port0 has no device\n"
        "nvme@ca400000: ready\nuser@fakehost:/tmp x@db1:\nuser@abc:/tmp\n")
    case("a device-tree node with its unit address before a colon is kept; "
         "an ssh target before a colon is <board-ssh> unless its host is "
         "hexadecimal with a digit",
         (names / "nodes" / "boot.txt").read_text(encoding="ascii") ==
         "pcie_dw_spacemit pcie@80000000: Port0 has no device\n"
         "nvme@ca400000: ready\n<board-ssh>:/tmp x@db1:\n<board-ssh>:/tmp\n"
         and not identifying(names / "nodes" / "boot.txt", home))
    # planning/mvp-m5-plan.md, Q8: U-Boot's MAC addresses and serial#.
    Writer(names / "uboot", rewrite).text(
        "env.txt", "ethaddr=fe:fe:00:00:00:01\nserial#=FAKE0000SERIAL\n"
        "eth0: ethernet@cac80000 FE:FE:00:00:00:02\nserial#: FAKE1\n"
        "kept 12:34:56 fe:fe:00:00:00 be_part=6 cpu@0\n")
    case("U-Boot's MAC addresses and serial# values are <mac> and <serial>; "
         "a time, five octets, and the be_ lines are kept",
         (names / "uboot" / "env.txt").read_text(encoding="ascii") ==
         "ethaddr=<mac>\nserial#=<serial>\neth0: ethernet@cac80000 <mac>\n"
         "serial#: <serial>\nkept 12:34:56 fe:fe:00:00:00 be_part=6 cpu@0\n"
         and not identifying(names / "uboot" / "env.txt", home))
    held = Writer(names / "held", rewrite)
    held.text("bracketed.txt", "k3_ssh=user@[fe80::1]\n")
    held.text("url.txt", "ssh://fakehost/\n")
    Writer(names / "held", rewriter(home)).text("rc.txt", "PASS at 192.0.2.7\n")
    Writer(names / "held", rewriter(home)).text(
        "mac.txt", "ethaddr=fe:fe:00:00:00:01\n")
    Writer(names / "held", rewriter(home)).text("serial.txt", "serial#=X1\n")
    case("a host in brackets, a URL of the ssh scheme without a user, and an "
         "address, a MAC address, and a serial# under the prefixes alone "
         "(rc-record's rewriting) are refused",
         all(identifying(names / "held" / name, home)
             for name in ("bracketed.txt", "url.txt", "rc.txt", "mac.txt",
                          "serial.txt")))
    spec = importlib.util.spec_from_file_location(
        "claim_ledger", HERE.parent / "claim-ledger.py")
    ledger = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ledger)
    rules = {name: pattern.pattern for name, pattern in ledger.PRIVACY}
    case("PRIVATE is claim-ledger.py's privacy rule's IPv4, ssh, MAC, and "
         "serial# patterns",
         rules.get("IPv4 address") == IPV4 and
         rules.get("ssh user and host") == SSH_FORMS and
         rules.get("MAC address") == MAC and
         rules.get("serial number") == SERIAL)
    quiet.close()
    sitting_self_test(scratch / "sitting", case, refused)
    bytecode_self_test(scratch / "bytecode", case, refused)
    passed = sum(results)
    print(f"BE_MVP_EVIDENCE_SELF_TEST: {'PASS' if passed == len(results) else 'FAIL'} "
          f"cases={passed}/{len(results)}")
    return 0 if passed == len(results) else 1


def io_test_cases(scratch, plain, case, refused):
    """M15-3f: io-service's test suite in the development bundle, on a
    synthetic build that has io-service, and its declaration (tests.json):
    a hooked test (t-a), its Smepmp run, a hooked control whose plan is
    boundary-off under its boundary-on run (c-a, as an OFF control's), and
    a row whose first attempt was UNMET (t-b); each rule's misbehaving
    input refused. PLAIN, a bundle of a build without io-service, holds
    none of it."""
    text = (plain / "bundle.txt").read_text(encoding="ascii")
    case("a build without io-service bundles no test suite, and is asked for "
         "none of io-service's records", not (plain / "qemu" / "io-tests")
         .exists() and not any(word in text for word in (
             "io_test", "io_counts", "io-counts", *IO_SERVICE_RECORDS)))
    build, home = synthetic_build(scratch), str(scratch)
    expect = build / "gen" / "io-service" / "expect"
    expect.mkdir(parents=True)
    source = MVP_DIR / "scenarios" / "io-service" / "scenario.json"
    (expect / "SCENARIO.txt").write_text(
        f"scenario io-service sha256={file_sha(source)}\n"
        "expect io-service.json\n", encoding="ascii")
    (expect / "io-service.json").write_text("{}\n", encoding="ascii")
    tests, cases = scratch / "tests.json", scratch / "io-cases.json"
    hook, fill = {"domain": "1", "groups": ["25"]}, [{"rule": "fill"}]
    tests.write_text(json.dumps({
        "schema": "be-mvp-io-tests-v1", "scenario": "io-service",
        "widenings": [], "rows": [
            {"name": "t-a", "cases": ["NC-1"], "hook": hook,
             "smepmp": True, "witness": fill},
            {"name": "c-a", "cases": ["NC-1"], "control_of": "t-a",
             "switches": ["OFF"], "hook": hook, "lands": fill},
            {"name": "t-b", "cases": ["NC-2"], "witness": fill}]}) + "\n",
        encoding="ascii")
    cases.write_text(json.dumps(dict(json.loads(IO_CASES.read_text(
        encoding="utf-8")), apart=[], cases=[
            {"case": "NC-1", "tests": 1, "controls": 1},
            {"case": "NC-2", "tests": 0, "controls": 0,
             "offline": ["platform-check"]}])), encoding="utf-8")
    tree = build / "partition" / "two-guests" / "payload" / "plain" / \
        "payload.dtb"
    suite, rows = build / "qemu" / "io-tests", {}
    suite.mkdir()
    for run, image, attempt, verdict, mode, plan in (
            ("t-a", "t-a", 1, "PASS", "plain", "on"),
            ("t-a-smepmp", "t-a", 1, "PASS", "smepmp", "on"),
            ("c-a", "c-a", 1, "PASS", "plain", "off"),
            ("t-b", "t-b", 1, "UNMET", "plain", None),
            ("t-b", "t-b", 2, "PASS", "plain", None)):
        directory, stem = build / "gcc" / "io-tests" / image, \
            f"gcc-{run}.{attempt}"
        directory.mkdir(parents=True, exist_ok=True)
        for name in IMAGE_NAMES[:4]:
            (directory / name).write_bytes(f"{image}/{name}\n".encode())
        for suffix in ATTEMPT_FILES[:4] + ("log.json", "drive.img"):
            (suite / f"{stem}.{suffix}").write_text(f"{stem} {suffix}\n",
                                                    encoding="ascii")
        (suite / f"{stem}.boundary.txt").write_text(
            f"BE_MVP_BOUNDARY: PASS image={image} pair=io-service pmp_mode="
            f"{mode} control_hart=confined harts=x\n", encoding="ascii")
        (suite / f"{stem}.io.txt").write_text(
            f"rule stop ok\nBE_MVP_IO: {verdict} row={image}\n",
            encoding="ascii")
        if plan:
            (directory / BREACH_PLAN).write_text(
                f'{{"boundary": "{plan}"}}\n', encoding="ascii")
            (suite / f"{stem}.breach.txt").write_text(
                f"BE_MVP_BREACH: PASS image={image} boundary={plan} hart=2 "
                "rows=1 x\n", encoding="ascii")
        rows[stem] = "\t".join((
            "gcc", run, str(attempt), "0", "0", verdict, "0" * 64,
            f"gcc/io-tests/{image}/be-mvp-boot.elf",
            file_sha(directory / "be-mvp-boot.elf"), "on", mode,
            file_sha(tree), "confined"))
    table = suite / "attempts.tsv"
    table.write_text("\n".join(("\t".join(ATTEMPT_COLUMNS), *rows.values()))
                     + "\n", encoding="ascii")
    summary = suite / "summary.txt"
    summary.write_text(
        "BE_MVP_QEMU_UNMET[gcc/t-b]: unmet=1 attempts=2\n"
        "BE_MVP_QEMU_UNMET: unmet=1\n"
        "BE_MVP_QEMU_TOOLCHAIN[gcc]: runs=4 attempts=5 refused=0\n"
        "BE_MVP_QEMU: PASS runs=4 attempts=5 refused=0\n", encoding="ascii")
    twins = build / "records" / "io-test-twins.txt"
    twins.write_text("BE_MVP_IO_TWINS: PASS rows=0 failed=0\n",
                     encoding="ascii")
    counted, end = build / "records" / "io-counts.txt", (
        "BE_MVP_IO_COUNTS: PASS requests=0 messages=0 boots=3 stops=0 "
        "attacks=0 apart=1")
    inputs = io_judge().repository_inputs()
    given = (("tests", tests), ("cases", cases), ("description",
             inputs.description), ("test_header", inputs.test_header))
    # Each kind of line that names a run: a unit of the ordinary suite's
    # attempt (the synthetic suite has no io-service run of its own), and
    # a unit, an apart, and a none line of the test suite's.
    counted.write_text("\n".join(
        [f"schema={io_judge().COUNTS_SCHEMA}"] +
        [f"{name}_sha256={file_sha(path)}" for name, path in given] +
        ["unit boots anchor-k3-like gcc-anchor-k3-like.1 - order",
         "unit boots t-a gcc-t-a.1 NC-1 order", "apart requests t-a "
         "gcc-t-a-smepmp.1 NC-1 cause=23 address=0x24000000 file-h0-m",
         "unit boots t-b gcc-t-b.2 NC-2 order",
         "none t-b gcc-t-b.2 NC-2 its cases feed no count", end]) + "\n",
        encoding="ascii")
    for name, images in (("image-check-io-tests", 2),
                         ("image-check-io-service", 1)):
        (build / "records" / f"{name}.txt").write_text(
            f"BE_MVP_IMAGE_CHECK: PASS images={images}\n", encoding="ascii")
    out, printed = scratch / "bundle", io.StringIO()
    with contextlib.redirect_stdout(printed):
        failed = refused(development, build, out, home, tests, cases)
    held = sorted(path.relative_to(out / "qemu" / "io-tests").as_posix()
                  for path in (out / "qemu" / "io-tests").rglob("*")
                  if path.is_file()) if failed is None else [failed]
    case("io-service's test runs join the bundle under qemu/io-tests/: each "
         "attempt's records and its judge's, an UNMET one's too, and a "
         "hooked image's record with its plan; no disk image, no export",
         held == sorted(["summary.txt", "attempts.tsv",
                         "breach/gcc-t-a.plan.json",
                         "breach/gcc-c-a.plan.json"] + [
             f"{stem}.{suffix}" for stem in rows for suffix in (
                 *ATTEMPT_FILES, "io.txt", *("breach.txt",) * (
                     "t-b" not in stem))]))
    text = (out / "bundle.txt").read_text(encoding="ascii") \
        if failed is None else ""
    case("its records join the bundle, io-service's image check's among "
         "them, and bundle.txt names them; it has its totals, the twins' "
         "verdict, and the counts' line on lines of their own, and the last "
         "line counts its attempts", all((out / "records" / f"{name}.txt").is_file()
                         for name in IO_SERVICE_RECORDS + IO_TEST_RECORDS) and
         all(f"\n{line}\n" in text for line in (
             "records=" + ",".join(
                 RECORDS + IO_SERVICE_RECORDS + IO_TEST_RECORDS),
             "io_tests=BE_MVP_QEMU_UNMET: unmet=1",
             "io_tests=BE_MVP_QEMU_TOOLCHAIN[gcc]: runs=4 attempts=5 "
             "refused=0", "io_tests=BE_MVP_QEMU: PASS runs=4 attempts=5 "
             "refused=0", "io_test_twins=BE_MVP_IO_TWINS: PASS rows=0 "
             "failed=0", f"io_counts={end}")) and
         " io_test_attempts=5 " in printed.getvalue())

    def edited(path, old, new=""):
        """The bundle's refusal with OLD in PATH made NEW, or PATH gone
        where OLD is None; PATH restored after."""
        original = path.read_bytes()
        if old is None:
            path.unlink()
        else:
            path.write_bytes(original.replace(old.encode(), new.encode(), 1))
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                return refused(development, build, scratch / "bundle-2",
                               home, tests, cases) or ""
        finally:
            path.write_bytes(original)
    plan = build / "gcc" / "io-tests" / "c-a" / BREACH_PLAN
    elf = build / "gcc" / "io-tests" / "t-b" / "be-mvp-boot.elf"
    for name, path, old, new, wanted in (
            ("no test suite", summary, None, "", "no QEMU test suite"),
            ("a test suite that did not finish", summary,
             "BE_MVP_QEMU: PASS runs=4 attempts=5 refused=0\n", "",
             "did not finish"),
            ("a test attempt whose image is not a test image", table,
             "gcc/io-tests/c-a/", "gcc/", "is not of its form"),
            ("a Smepmp run of another row's image", table,
             rows["gcc-t-a-smepmp.1"], rows["gcc-t-a-smepmp.1"].replace(
                 "/t-a/", "/c-a/"), "not its row's image"),
            ("a test attempt whose image changed since", elf, "t-b", "t-x",
             "now; run make -C mvp io-test-check"),
            ("a test attempt without its judge's record",
             suite / "gcc-t-a.1.io.txt", None, "", "do not agree"),
            ("a hooked image's record of a boundary not its plan's",
             suite / "gcc-c-a.1.breach.txt", "boundary=off", "boundary=on",
             "do not agree"),
            ("a hooked image's plan that names no boundary", plan,
             '"boundary"', '"other"', "names no boundary"),
            ("a declared run that the suite lacks", tests, '{"name": "t-b", ',
             '{"name": "t-c", "cases": ["NC-2"], "witness": [{"rule": '
             '"fill"}]}, {"name": "t-b", ', "has no run of t-c"),
            ("a run that no row declares", tests,
             ', {"name": "t-b", "cases": ["NC-2"], "witness": [{"rule": '
             '"fill"}]}', "", "the test run t-b is not a run"),
            ("a declaration that the list of the design's cases refuses "
             "(NC-1 without its test row)", tests, '"t-a", "cases": ["NC-1"]',
             '"t-a", "cases": ["NC-2"]', "is not a declaration that the "
             "judge loads (NC-1: test rows 0, control rows 1"),
            ("a declaration with a key twice", tests, '"rows": ',
             '"rows": [], "rows": ', "is not a declaration that the judge "
             "loads (tests.json is not readable JSON: the key 'rows' twice "
             "in one object)"),
            ("a control whose test is not a row", tests,
             '"control_of": "t-a"', '"control_of": "t-z"',
             "loads (row c-a: its test is not a test row)"),
            ("a list whose unit apart is no unit of the declaration", cases,
             '"apart": []', '"apart": [{"row": "t-a", "kind": "requests", '
             '"cause": 23, "address": "0x102002000", "reason": "unread", '
             '"why": "-"}]', "loads (the list's unit apart t-a cause=23 "
             "address=0x102002000: no unit of a test row's records rule)"),
            ("a Smepmp run that its row does not declare", tests,
             '"smepmp": true', '"smepmp": false',
             "the test run t-a-smepmp is not a run"),
            ("no twins' record", twins, None, "",
             "records missing: io-test-twins"),
            ("no counts' record", counted, None, "",
             "records missing: io-counts"),
            ("a counts' record that did not finish", counted, end + "\n",
             "", "the counts' record did not finish: 'none t-b"),
            ("a counts' record whose digest is stale (the list's line)",
             counted, f"cases_sha256={file_sha(cases)}",
             f"cases_sha256={'0' * 64}", "the counts' record is not this "
             "tree's: its head"),
            ("a counts' record that names a run not bundled", counted,
             "gcc-t-a.1 ", "gcc-t-a.9 ", "the counts' record names "
             "gcc-t-a.9, which is no bundled attempt that passed"),
            ("a counts' record that names an attempt that did not pass",
             counted, "gcc-t-b.2", "gcc-t-b.1", "the counts' record names "
             "gcc-t-b.1, which is no bundled attempt that passed"),
            ("a counts' apart line that names a run not bundled", counted,
             "smepmp.1", "smepmp.9", "names gcc-t-a-smepmp.9, which is no"),
            ("a counts' none line that names a run not bundled", counted,
             "none t-b gcc-t-b.2", "none t-b gcc-t-b.9", "names gcc-t-b.9,"),
            ("a counts' unit line that names an ordinary run not bundled",
             counted, "like.1", "like.9", "names gcc-anchor-k3-like.9,"),
            ("a counts' record whose last line is not of its form", counted,
             end, "BE_MVP_IO_COUNTS: PASS boots=1", "did not finish: "
             "'BE_MVP_IO_COUNTS: PASS boots=1'"),
            ("a counts' record that ends FAIL", counted, ": PASS", ": FAIL",
             "did not finish: 'BE_MVP_IO_COUNTS: FAIL"),
            ("no test images' check record",
             build / "records" / "image-check-io-tests.txt", None, "",
             "records missing: image-check-io-tests"),
            ("no record of io-service's own image check",
             build / "records" / "image-check-io-service.txt", None, "",
             "records missing: image-check-io-service"),
            ("a twins' record that did not finish", twins,
             "BE_MVP_IO_TWINS: PASS rows=0 failed=0\n",
             "BE_MVP_IO_TWIN[t-x]: PASS\n", "the twins' comparison did not "
             "finish")):
        case(f"io-service's test suite: {name} refuses the bundle",
             wanted in edited(path, old, new))
    images = [(digest, path) for digest, path in image_manifest(build)
              if path != "gcc/io-tests/t-b/be-mvp-boot.elf"]
    case("io-service's test suite: an image that the manifest does not list "
         "refuses, though its file is there", "which is missing now" in (
             refused(qemu_attempts, build, test_runs(build, tests, cases),
                     images, IO_TEST_SUITE)
             or ""))
    record = scratch / "gcc-io-service-k3-like.1.io.txt"
    record.write_text("BE_MVP_IO: UNMET x\n", encoding="ascii")
    case("an UNMET judge's record outside the test suite refuses",
         "do not agree" in (refused(io_row, {
             "run": "io-service-k3-like", "stem": record.name[:-7]},
                                    ["io-service-k3-like"], scratch) or ""))


def remap_cases(scratch, plain, case, refused):
    """M16: a synthetic build with remap's expectation (two changes), its
    boot ELFs, its own attempts (Clang's and GCC's k3-like passing; GCC's
    k3-like-smepmp made again after an UNMET one), its declaration
    (tests.json: a test on both machines, t-a; its control, c-a, made
    again after an UNMET attempt; a hooked boundary-off copy, h-a-off),
    its test suite, and its test records: refused without remap's image
    check's record, and with it bundled, each of those among the bundle's
    files; each rule's misbehaving input refused; then remap_row() and
    log_export(), each way. PLAIN, a bundle of a build without remap,
    holds none of it."""
    text = (plain / "bundle.txt").read_text(encoding="ascii")
    case("a build without remap bundles no remap test suite, and is asked "
         "for none of its test records", not (
             plain / "qemu" / "remap-tests").exists() and not any(
                 word in text for word in (
                     "remap_test", "remap_counts", *REMAP_TEST_RECORDS)))
    build, home = synthetic_build(scratch), str(scratch)
    suite, stem = build / "qemu" / "suite", "gcc-remap-k3-like.1"
    expect, elf = build / "gen" / "remap" / "expect", \
        build / "gcc" / "remap" / "be-mvp-boot.elf"
    expect.mkdir(parents=True)
    elf.parent.mkdir()
    (build / "clang" / "remap").mkdir()
    source = MVP_DIR / "scenarios" / "remap" / "scenario.json"
    judge = "BE_MVP_REMAP: PASS found=- declared=-\n"
    for path, text in (
            (expect / "SCENARIO.txt", f"scenario remap sha256="
             f"{file_sha(source)}\nexpect remap.json\n"),
            (expect / "remap.json", '{"protocol": {"changes": [{}, {}]}}\n'),
            (elf, "remap\n"), (build / "clang" / "remap" / elf.name,
                               "remap clang\n")):
        path.write_text(text, encoding="ascii")
    own_rows = {}
    for chain in ("clang", "gcc"):
        reference_file(build, chain, "remap", "complete")
    for chain, run, number, verdict in (
            ("clang", "k3-like", 1, "PASS"), ("gcc", "k3-like", 1, "PASS"),
            ("gcc", "k3-like-smepmp", 1, "UNMET"),
            ("gcc", "k3-like-smepmp", 2, "PASS")):
        name = f"{chain}-remap-{run}.{number}"
        for suffix, text in (
                ("console.log", "x\n"), ("check.txt", "x\n"),
                ("oracle.json", "{}\n"), ("boundary.txt", NOT_APPLICABLE),
                ("remap.txt", judge if name == stem else
                 f"BE_MVP_REMAP: {verdict} {name}\n")):
            (suite / f"{name}.{suffix}").write_text(text, encoding="ascii")
        judged(build, suite / f"{name}.result.json", "remap", verdict,
               toolchain=chain)
        own_rows[name] = "\t".join((
            chain, f"remap-{run}", str(number), "0", "0", verdict, "0" * 64,
            f"{chain}/remap/be-mvp-boot.elf", file_sha(
                build / chain / "remap" / elf.name), "off", "-", "-", "-"))
        with (suite / "attempts.tsv").open("a", encoding="ascii") as table:
            table.write(own_rows[name] + "\n")
    (suite / "summary.txt").write_text("BE_MVP_QEMU_UNMET: unmet=1\n" + (
        suite / "summary.txt").read_text(encoding="ascii"), encoding="ascii")
    tests, cases = scratch / "tests.json", scratch / "remap-cases.json"

    def row(name, kind, *machines, **more):
        return dict(name=name, kind=kind, cases=["a"], machines=[
            "k3-like", *machines], guests={"0": {"limit": "0x8"}, "1": {
                "limit": "0x8"}}, ends=["changes"], **more)
    tests.write_text(json.dumps({
        "schema": "be-mvp-remap-tests-v1", "scenario": "remap", "rows": [
            row("t-a", "test", "k3-like-smepmp"), row("c-a", "control"),
            row("h-a-off", "off", switches=["OFF"], hook=1)]}) + "\n",
        encoding="ascii")
    cases.write_text(json.dumps(dict(json.loads(REMAP_CASES.read_text(
        encoding="utf-8")), cases=[{
            "case": "a", "property": "x", "f": 1, "rows": [
                "t-a", "c-a", "h-a-off"], "switches": {
                    "t-a": [], "c-a": [], "h-a-off": ["OFF"]}, "pairs": [
                    {"tests": ["t-a"], "controls": ["c-a"]}]}])),
        encoding="utf-8")
    tree = build / "partition" / "two-guests" / "payload" / "plain" / \
        "payload.dtb"
    runs, rows = build / "qemu" / "remap-tests", {}
    runs.mkdir()
    for run, image, number, verdict in (
            ("t-a", "t-a", 1, "PASS"), ("t-a-smepmp", "t-a", 1, "PASS"),
            ("c-a", "c-a", 1, "UNMET"), ("c-a", "c-a", 2, "PASS"),
            ("h-a-off", "h-a-off", 1, "PASS")):
        directory, name = build / "gcc" / "remap-tests" / image, \
            f"gcc-{run}.{number}"
        mode = "smepmp" if run.endswith(SMEPMP_RUN) else "plain"
        directory.mkdir(parents=True, exist_ok=True)
        for item in IMAGE_NAMES[:4]:
            (directory / item).write_bytes(f"{image}/{item}\n".encode())
        for suffix in ATTEMPT_FILES[:4] + ("log.json", "drive.img"):
            (runs / f"{name}.{suffix}").write_text(f"{name} {suffix}\n",
                                                   encoding="ascii")
        (runs / f"{name}.boundary.txt").write_text(
            f"BE_MVP_BOUNDARY: PASS image={image} pair=remap pmp_mode="
            f"{mode} control_hart=confined harts=x\n", encoding="ascii")
        (runs / f"{name}.remap.txt").write_text(
            f"rule x ok\nBE_MVP_REMAP: {verdict} {name}\n", encoding="ascii")
        if image == "h-a-off":
            (directory / BREACH_PLAN).write_text('{"boundary": "off"}\n',
                                                 encoding="ascii")
            (runs / f"{name}.breach.txt").write_text(
                f"BE_MVP_BREACH: PASS image={image} boundary=off hart=2 "
                "rows=1 x\n", encoding="ascii")
        rows[name] = "\t".join((
            "gcc", run, str(number), "0", "0", verdict, "0" * 64,
            f"gcc/remap-tests/{image}/be-mvp-boot.elf",
            file_sha(directory / "be-mvp-boot.elf"), "on", mode,
            file_sha(tree), "confined"))
    table = runs / "attempts.tsv"
    table.write_text("\n".join(("\t".join(ATTEMPT_COLUMNS), *rows.values()))
                     + "\n", encoding="ascii")
    summary = runs / "summary.txt"
    summary.write_text(
        "BE_MVP_QEMU_UNMET[gcc/c-a]: unmet=1 attempts=2\n"
        "BE_MVP_QEMU_UNMET: unmet=1\n"
        "BE_MVP_QEMU_TOOLCHAIN[gcc]: runs=4 attempts=5 refused=0\n"
        "BE_MVP_QEMU: PASS runs=4 attempts=5 refused=0\n", encoding="ascii")
    (build / "records" / "image-check-remap-tests.txt").write_text(
        "BE_MVP_IMAGE_CHECK: PASS images=3\n", encoding="ascii")

    def named(directory, name):
        return f"{name} {file_sha(directory / f'{name}.remap.txt')}"
    counted, end = build / "records" / "remap-counts.txt", \
        "BE_MVP_REMAP_COUNTS: changes=6 failures=1"
    own, t1, c1, c2 = named(suite, stem), named(runs, "gcc-t-a.1"), named(
        runs, "gcc-c-a.1"), named(runs, "gcc-c-a.2")
    clang, own_s = named(suite, "clang-remap-k3-like.1"), named(
        suite, "gcc-remap-k3-like-smepmp.2")
    # A changes line of each own run, in the judge's OWN_RUNS order, with
    # the expectation's two changes, and the failure and paired lines of
    # the list's one pair, as tests/check-remap.py counts writes them.
    head = [f"schema={remap_judge().COUNTS_SCHEMA}"] + [
        f"{word}_sha256={file_sha(path)}" for word, path in (
            ("tests", tests), ("cases", cases),
            ("expect", expect / "remap.json"))]
    body = [f"changes 2 {clang}", f"changes 2 {own}", f"changes 2 {own_s}",
            f"failure a t-a {t1}", f"paired a t-a {c2}", end]
    counted.write_text("\n".join(head + body) + "\n", encoding="ascii")
    out, printed = scratch / "bundle", io.StringIO()
    with contextlib.redirect_stdout(printed):
        missing = refused(development, build, out, home, IO_TESTS, IO_CASES,
                          tests, cases)
        (build / "records" / "image-check-remap.txt").write_text(
            "x\n", encoding="ascii")
        failed = refused(development, build, out, home, IO_TESTS, IO_CASES,
                         tests, cases)
    case("a build with remap is refused without its image check's record",
         "records missing: image-check-remap" in (missing or ""))
    case("remap's scenario, its boot ELF, its image check's record, and its "
         "attempt's judge record join the bundle", failed is None and all(
             (out / name).is_file() for name in (
                 "scenario/remap/scenario.json",
                 "records/image-check-remap.txt")) and
         (out / "qemu" / f"{stem}.remap.txt").read_text(
             encoding="ascii") == judge and
         "  gcc/remap/be-mvp-boot.elf\n" in (out / "images.sha256")
         .read_text(encoding="ascii"))
    copied = out / "qemu" / "remap-tests"
    held = sorted(path.relative_to(copied).as_posix() for path in
                  copied.rglob("*") if path.is_file()) \
        if failed is None else [failed]
    case("remap's test runs join the bundle under qemu/remap-tests/: each "
         "attempt's records and its judge's, an UNMET one's too, and a "
         "hooked image's record with its plan; no disk image, no export",
         held == sorted(["summary.txt", "attempts.tsv",
                         "breach/gcc-h-a-off.plan.json"] + [
             f"{name}.{suffix}" for name in rows for suffix in (
                 *ATTEMPT_FILES, "remap.txt", *("breach.txt",) * (
                     "h-a-off" in name))]))
    text, listed = ((out / name).read_text(encoding="ascii") if failed is None
                    else "" for name in ("bundle.txt", "images.sha256"))
    case("remap's test records join the bundle, and bundle.txt names them; "
         "it has the test suite's totals, the counts' line, and the QEMU "
         "suite's UNMET total, and the last line counts the test attempts",
         all((out / "records" / f"{name}.txt").is_file()
             for name in REMAP_TEST_RECORDS) and all(
                 f"\n{line}\n" in text for line in (
                     "records=" + ",".join(
                         RECORDS + REMAP_RECORDS + REMAP_TEST_RECORDS),
                     "BE_MVP_QEMU_UNMET: unmet=1",
                     "remap_tests=BE_MVP_QEMU_UNMET: unmet=1",
                     "remap_tests=BE_MVP_QEMU_TOOLCHAIN[gcc]: runs=4 "
                     "attempts=5 refused=0", "remap_tests=BE_MVP_QEMU: PASS "
                     "runs=4 attempts=5 refused=0", f"remap_counts={end}"))
         and " remap_test_attempts=5 " in printed.getvalue())
    case("images.sha256 lists each row's test images, and image_manifest() "
         "with the declaration gives that list", all(
             f"  gcc/remap-tests/{image}/{item}\n" in listed
             for image in ("t-a", "c-a", "h-a-off")
             for item in IMAGE_NAMES[:4]) and listed == manifest_text(
                 image_manifest(build, (tests, cases))))
    case("remap's own UNMET attempt joins the bundle with its judge's UNMET "
         "record and its export", failed is None and (
             out / "qemu" / "gcc-remap-k3-like-smepmp.1.remap.txt")
         .read_text(encoding="ascii").startswith("BE_MVP_REMAP: UNMET ") and
         (out / "qemu" / "gcc-remap-k3-like-smepmp.1.log.json").is_file())

    def bundled():
        with contextlib.redirect_stdout(io.StringIO()):
            return refused(development, build, scratch / "bundle-2", home,
                           IO_TESTS, IO_CASES, tests, cases) or ""

    def edited(path, old, new=""):
        """The bundle's refusal with OLD in PATH made NEW, or PATH gone
        where OLD is None; PATH restored after."""
        original = path.read_bytes()
        if old is None:
            path.unlink()
        else:
            path.write_bytes(original.replace(old.encode(), new.encode(), 1))
        try:
            return bundled()
        finally:
            path.write_bytes(original)
    smepmp = rows["gcc-t-a-smepmp.1"]

    def differs(number, got, want):
        """The refusal of a counts' record whose line NUMBER is GOT, where
        the bundle derives WANT (None: no line)."""
        return (f"the remap counts' record's line {number} is "
                f"{'no line' if got is None else repr(got)}, where this "
                "tree and the bundle give "
                f"{'no line' if want is None else repr(want)}")
    t9 = f"failure a t-a gcc-t-a.9 {t1.split()[1]}"
    t1x = t1[:-1] + "01"[t1[-1] == "0"]
    for name, path, old, new, wanted in (
            ("no test suite", summary, None, "", "no QEMU test suite"),
            ("an attempt whose image is remap's own", table,
             "gcc/remap-tests/c-a/", "gcc/remap/", "is not of its form"),
            ("a Smepmp run of another row's image", table, smepmp,
             smepmp.replace("/t-a/", "/c-a/"), "not its row's image"),
            ("a test image changed since", build / "gcc" / "remap-tests" /
             "c-a" / "be-mvp-boot.elf", "c-a", "c-x",
             "now; run make -C mvp remap-test-check"),
            ("an attempt without its judge's record",
             runs / "gcc-t-a.1.remap.txt", None, "", "do not agree"),
            ("a PASS attempt with an UNMET judge's record",
             runs / "gcc-c-a.2.remap.txt", "PASS", "UNMET", "do not agree"),
            ("an UNMET attempt with a PASS judge's record",
             runs / "gcc-c-a.1.remap.txt", "UNMET", "PASS", "do not agree"),
            ("an UNMET attempt with a FAIL judge's record",
             runs / "gcc-c-a.1.remap.txt", "UNMET", "FAIL", "do not agree"),
            ("a hooked image's record of a boundary not its plan's",
             runs / "gcc-h-a-off.1.breach.txt", "boundary=off",
             "boundary=on", "do not agree"),
            ("a declared run that the suite lacks", table,
             "\n" + rows["gcc-h-a-off.1"], "",
             "has no run of h-a-off; run make -C mvp remap-test-check"),
            ("a run that no row declares", table, "\tc-a\t", "\tc-z\t",
             "the test run c-z is not a run"),
            ("a Smepmp run that its row's machines lack", tests,
             '"k3-like", "k3-like-smepmp"', '"k3-like"',
             "the test run t-a-smepmp is not a run"),
            ("a row of a case that the list lacks", tests,
             '"control", "cases": ["a"]', '"control", "cases": ["b"]',
             "is not a declaration that the judge loads"),
            ("an attempt on a device tree that no partition output has",
             table, file_sha(tree), "0" * 64, "that no partition output has"),
            ("no test images' check record",
             build / "records" / "image-check-remap-tests.txt", None, "",
             "records missing: image-check-remap-tests"),
            ("no counts' record", counted, None, "",
             "records missing: remap-counts"),
            ("a counts' record of another expectation", counted,
             f"expect_sha256={file_sha(expect / 'remap.json')}",
             f"expect_sha256={'0' * 64}", "is not this tree's: its head"),
            ("a counts' record that names an UNMET attempt", counted, c2, c1,
             differs(9, f"paired a t-a {c1}", f"paired a t-a {c2}")),
            ("a counts' record that names a run not bundled", counted,
             "gcc-t-a.1 ", "gcc-t-a.9 ", differs(8, t9, f"failure a t-a {t1}")),
            ("a counts' changes line that names a test attempt", counted,
             f"changes 2 {own}", f"changes 2 {t1}",
             differs(6, f"changes 2 {t1}", f"changes 2 {own}")),
            ("a counts' changes line that names a run that is not judged "
             "(another scenario's), by an empty record's digest", counted,
             f"changes 2 {own}", f"changes 2 gcc-anchor-k3-like.1 {sha(b'')}",
             differs(6, f"changes 2 gcc-anchor-k3-like.1 {sha(b'')}",
                     f"changes 2 {own}")),
            ("a counts' digest that is not its judge record's", counted, t1,
             t1x, differs(8, f"failure a t-a {t1x}", f"failure a t-a {t1}")),
            ("a counts' line with a word too many", counted, "failure a t-a",
             "failure a a t-a", differs(8, f"failure a a t-a {t1}",
                                        f"failure a t-a {t1}")),
            ("a counts' record that did not finish", counted, end + "\n", "",
             differs(10, None, end)),
            ("a counts' record without a line (the paired one)", counted,
             f"paired a t-a {c2}\n", "", differs(9, end, f"paired a t-a {c2}")),
            ("a counts' record with a line twice (the failure line)", counted,
             f"failure a t-a {t1}\n", f"failure a t-a {t1}\n" * 2,
             differs(9, f"failure a t-a {t1}", f"paired a t-a {c2}")),
            ("a counts' line of another role (the paired line as a failure)",
             counted, f"paired a t-a {c2}", f"failure a t-a {c2}",
             differs(9, f"failure a t-a {c2}", f"paired a t-a {c2}")),
            ("a counts' changed total of changes", counted, " changes=6 ",
             " changes=4 ", differs(10, end.replace("=6", "=4"), end)),
            ("a counts' changed total of failures", counted, " failures=1",
             " failures=2", differs(10, end.replace("=1", "=2"), end)),
            ("a counts' changes line with another number of changes",
             counted, f"changes 2 {own}", f"changes 1 {own}",
             differs(6, f"changes 1 {own}", f"changes 2 {own}")),
            ("a counts' own runs in another order", counted,
             f"changes 2 {clang}\nchanges 2 {own}",
             f"changes 2 {own}\nchanges 2 {clang}",
             differs(5, f"changes 2 {own}", f"changes 2 {clang}")),
            ("a counts' failure line after its paired line", counted,
             f"failure a t-a {t1}\npaired a t-a {c2}",
             f"paired a t-a {c2}\nfailure a t-a {t1}",
             differs(8, f"paired a t-a {c2}", f"failure a t-a {t1}")),
            ("a counts' line after its last", counted, end + "\n",
             end + "\nx\n", differs(11, "x", None)),
            ("a counts' record of its head and its last line alone", counted,
             "\n".join(body[:-1]) + "\n", "", differs(5, end, body[0])),
            ("an own run without an attempt that passed (Clang's)",
             suite / "attempts.tsv", own_rows["clang-remap-k3-like.1"] + "\n",
             "", "the remap counts' run clang/remap-k3-like has 0 bundled "
             "attempts that passed, where one is wanted"),
            ("a test row with two attempts that passed (c-a's, its row "
             "twice)", table, rows["gcc-c-a.2"],
             rows["gcc-c-a.2"] + "\n" + rows["gcc-c-a.2"],
             "the remap counts' run gcc/c-a has 2 bundled attempts that "
             "passed, where one is wanted")):
        case(f"remap's test suite: {name} refuses the bundle",
             wanted in edited(path, old, new))
    for stale in ("gcc/remap-tests/old", "clang/remap-tests/t-a"):
        (build / stale).mkdir(parents=True)
        case(f"remap's test suite: a directory {stale}, no row's, refuses "
             "the bundle", "which is no row of tests.json" in bundled())
        (build / stale).rmdir()
    # A judge record that the bundle's rewrite changes, named by its own
    # SHA-256: the copy that the bundle holds is not the one named.
    record = runs / "gcc-t-a.1.remap.txt"
    kept, before = record.read_bytes(), counted.read_bytes()
    record.write_bytes(f"{home}\n".encode() + kept)
    counted.write_bytes(before.replace(t1.encode(), named(
        runs, "gcc-t-a.1").encode()))
    case("remap's test suite: a named judge record that the bundle's rewrite "
         "changes refuses the bundle", "the judge's record gcc-t-a.1.remap.txt"
         " is not as the bundle holds it: its rewrite changes it" in bundled())
    record.write_bytes(kept)
    # An expectation that the head names, from which no count is read.
    expected, empty = expect / "remap.json", b"{}\n"
    kept = expected.read_bytes()
    expected.write_bytes(empty)
    counted.write_bytes(before.replace(
        f"expect_sha256={sha(kept)}".encode(),
        f"expect_sha256={sha(empty)}".encode()))
    case("remap's test suite: a counts' record of an expectation with no "
         "protocol refuses the bundle", "the remap counts cannot be derived "
         "from remap.json and remap-cases.json ('protocol')" in bundled())
    expected.write_bytes(kept)
    counted.write_bytes(before)
    result = scratch / "unmet.result.json"
    result.write_text(json.dumps({
        "expect": {"image": "remap"}, "result": "UNMET", "toolchain": "gcc",
        "log": {"export_sha256": None, "reference": file_sha(
            build / "references" / "gcc" / "remap.json")}}), encoding="ascii")
    case("an UNMET attempt of an image that logs, with no export, refuses",
         "records no export" in (refused(log_export, result, references(
             build), "x") or ""))
    for run, verdict, text, want, *every in (
            ("remap-k3-like", "FAIL", "finding x\nBE_MVP_REMAP: FAIL x\n", ""),
            ("remap-k3-like", "PASS", "BE_MVP_REMAP: FAIL x\n", "agree"),
            ("remap-k3-like", "PASS", None, "agree"),
            ("remap-k3-like", "FAIL", "finding x\n", "agree"),
            ("anchor-k3-like", "PASS", "BE_MVP_REMAP: PASS x\n", "agree"),
            ("remap-k3-like", "UNMET", "BE_MVP_REMAP: UNMET x\n", ""),
            ("remap-k3-like", "FAIL", "BE_MVP_REMAP: UNMET x\n", ""),
            ("remap-k3-like", "FAIL", "BE_MVP_REMAP: PASS x\n", ""),
            ("remap-k3-like", "REFUSED", "BE_MVP_REMAP: UNMET x\n", ""),
            ("t-a", "PASS", None, "agree", True), ("t-a", "PASS", None, "")):
        record = scratch / f"gcc-{run}.1.remap.txt"
        record.unlink(missing_ok=True)
        if text is not None:
            record.write_text(text, encoding="ascii")
        found = refused(remap_row, dict(run=run, verdict=verdict, stem=
                                        record.name[:-len(".remap.txt")]),
                        [run], scratch, *every)
        case(f"a judge's record {text!r} of a {verdict} attempt of {run}"
             f"{' in a test suite' * bool(every)}: "
             + (want and "refused" or "kept"),
             want in (found or "") if want else found is None)


def restart_bundle_cases(scratch, plain, case, refused):
    """M18: a synthetic build with restart's expectation, its boot ELF, its
    own attempt (GCC's k3-like, passing), its declaration (tests.json: a
    test on k3-like and k3-like-smepmp, t-a; an off copy's control on
    k3-like, rva23, and plic, c-a-off), its test suite, its test images'
    check, and its rows' log references, t-a's named by the counts' n
    lines: refused without restart's image check's record, and with it
    bundled, each of those among the bundle's files; each rule's
    misbehaving input refused; then restart_row(), each way. PLAIN, a
    bundle of a build without restart, holds none of it."""
    text = (plain / "bundle.txt").read_text(encoding="ascii")
    case("a build without restart bundles no restart test suite and no log "
         "reference of its rows, and is asked for none of its records",
         not any((plain / name).exists() for name in (
             "qemu/restart-tests", "restart-tests")) and not any(
                 word in text for word in (
                     "restart_test", *RESTART_RECORDS,
                     *RESTART_TEST_RECORDS)))
    build, home = synthetic_build(scratch), str(scratch)
    anchors = anchor_rows(build, scratch, True)[0]
    suite, stem = build / "qemu" / "suite", "gcc-restart-k3-like.1"
    expect, elf = build / "gen" / "restart" / "expect", \
        build / "gcc" / "restart" / "be-mvp-boot.elf"
    expect.mkdir(parents=True)
    elf.parent.mkdir()
    source = MVP_DIR / "scenarios" / "restart" / "scenario.json"
    judge = "BE_MVP_RESTART: PASS findings=0\n"
    for path, body in (
            (expect / "SCENARIO.txt", f"scenario restart sha256="
             f"{file_sha(source)}\nexpect restart.json\n"),
            (expect / "restart.json", "{}\n"), (elf, "restart\n")):
        path.write_text(body, encoding="ascii")
    reference_file(build, "gcc", "restart", "complete")
    for name in ("t-a", "c-a-off"):
        reference_file(build, "gcc", name, "post-launch-failure",
                       base="restart-tests/references")
    logged = build / "restart-tests" / "references" / "gcc" / "t-a.json"
    for suffix, body in (("console.log", "x\n"), ("check.txt", "x\n"),
                         ("oracle.json", "{}\n"),
                         ("boundary.txt", NOT_APPLICABLE),
                         ("restart.txt", judge)):
        (suite / f"{stem}.{suffix}").write_text(body, encoding="ascii")
    judged(build, suite / f"{stem}.result.json", "restart", "PASS")
    with (suite / "attempts.tsv").open("a", encoding="ascii") as table:
        table.write("\t".join((
            "gcc", "restart-k3-like", "1", "0", "0", "PASS", "0" * 64,
            "gcc/restart/be-mvp-boot.elf", file_sha(elf), "off", "-", "-",
            "-")) + "\n")
    tests, cases = scratch / "tests.json", scratch / "restart-cases.json"

    def row(name, kind, machines, switches):
        return dict(name=name, kind=kind, cases=["a"], switches=switches,
                    machines=machines, steps={"0": "E", "1": "E"},
                    ends=["pass"])
    tests.write_text(json.dumps({
        "schema": "be-mvp-restart-tests-v1", "scenario": "restart", "rows": [
            row("t-a", "test", ["k3-like", "k3-like-smepmp"], ["STOP"]),
            row("c-a-off", "control", ["k3-like", "rva23", "plic"],
                ["EXTEND_LOG"])]}) + "\n", encoding="ascii")
    cases.write_text(json.dumps(dict(json.loads(RESTART_CASES.read_text(
        encoding="utf-8")), cases=[{
            "case": "a", "row": 1, "property": "x", "package": "3b",
            "rows": ["t-a", "c-a-off"], "switches": {
                "t-a": ["STOP"], "c-a-off": ["EXTEND_LOG"]}}])),
        encoding="utf-8")
    tree = build / "partition" / "two-guests" / "payload" / "plain" / \
        "payload.dtb"
    runs, rows = build / "qemu" / "restart-tests", {}
    runs.mkdir()
    for run, image in (("t-a", "t-a"), ("t-a-smepmp", "t-a"),
                       ("c-a-off", "c-a-off"), ("c-a-off-rva23", "c-a-off"),
                       ("c-a-off-plic", "c-a-off")):
        directory, name = build / "gcc" / "restart-tests" / image, \
            f"gcc-{run}.1"
        directory.mkdir(parents=True, exist_ok=True)
        for item in IMAGE_NAMES[:4]:
            (directory / item).write_bytes(f"{image}/{item}\n".encode())
        for suffix in ATTEMPT_FILES[:4] + ("log.json", "restart-words.json"):
            (runs / f"{name}.{suffix}").write_text(f"{name} {suffix}\n",
                                                   encoding="ascii")
        on, mode = image == "t-a", "smepmp" if run.endswith(SMEPMP_RUN) \
            else "plain"
        (runs / f"{name}.boundary.txt").write_text(
            f"BE_MVP_BOUNDARY: PASS image={image} pair=restart pmp_mode="
            f"{mode} control_hart=confined harts=x\n" if on else
            NOT_APPLICABLE, encoding="ascii")
        (runs / f"{name}.restart.txt").write_text(judge, encoding="ascii")
        rows[name] = "\t".join((
            "gcc", run, "1", "0", "0", "PASS", "0" * 64,
            f"gcc/restart-tests/{image}/be-mvp-boot.elf",
            file_sha(directory / "be-mvp-boot.elf"), *(
                ("on", mode, file_sha(tree), "confined") if on else
                ("off", "-", "-", "-"))))
    for run in ("t-a", "t-a-smepmp"):
        (runs / f"gcc-{run}.1.result.json").write_text(json.dumps({
            "log": {"reference": file_sha(logged)}}) + "\n", encoding="ascii")
    table = runs / "attempts.tsv"
    table.write_text("\n".join(("\t".join(ATTEMPT_COLUMNS), *rows.values()))
                     + "\n", encoding="ascii")
    summary = runs / "summary.txt"
    summary.write_text(
        "BE_MVP_QEMU_MARGIN: margin=0 restart_attempts=5\n"
        "BE_MVP_QEMU_TOOLCHAIN[gcc]: runs=5 attempts=5 refused=0\n"
        "BE_MVP_QEMU: PASS runs=5 attempts=5 refused=0\n", encoding="ascii")
    (build / "records" / "image-check-restart-tests.txt").write_text(
        "BE_MVP_IMAGE_CHECK: PASS images=2\n", encoding="ascii")
    counts, judge_module = build / "records" / "restart-counts.txt", \
        restart_judge()
    counted = "BE_MVP_RESTART_COUNTS: n=2 m=0 p=1 k=0 j=0 taken=0 apart=3"
    counts.write_text("\n".join([f"schema={judge_module.COUNTS_SCHEMA}"] + [
        f"{name}_sha256={file_sha(source)}" for name, source in (
            ("tests", tests), ("cases", cases),
            ("expect", expect / "restart.json"))] + [
                judge_module.COUNTS_RULE] + [
                    f"apart gcc/{run} reason=switch,boundary-off "
                    f"switches=EXTEND_LOG" for run in (
                        "c-a-off", "c-a-off-rva23", "c-a-off-plic")] + [
                    f"n gcc-{run}.1 {'0' * 64} domain=1 run=2 "
                    f"reference_sha256={file_sha(logged)}" for run in (
                        "t-a", "t-a-smepmp")] + [
                    f"p {stem} {'0' * 64} domain=1 run=2 restarted=1 "
                    f"entry=2", counted]) + "\n", encoding="utf-8")
    declared = (IO_TESTS, IO_CASES, REMAP_TESTS, REMAP_CASES, tests, cases,
                anchors)
    out, printed = scratch / "bundle", io.StringIO()
    with contextlib.redirect_stdout(printed):
        missing = refused(development, build, out, home, *declared)
        (build / "records" / "image-check-restart.txt").write_text(
            "x\n", encoding="ascii")
        failed = refused(development, build, out, home, *declared)
    case("a build with restart is refused without its image check's record",
         "records missing: image-check-restart;" in (missing or ""))
    case("restart's scenario, its boot ELF, its records, and its own "
         "attempt's judge record and export join the bundle",
         failed is None and all((out / name).is_file() for name in (
             "scenario/restart/scenario.json",
             "records/image-check-restart.txt",
             "records/image-check-restart-tests.txt",
             f"qemu/{stem}.log.json", f"qemu/{stem}.restart.txt")) and (
                 out / "qemu" / f"{stem}.restart.txt").read_text(
                     encoding="ascii") == judge and
         "  gcc/restart/be-mvp-boot.elf\n" in (out / "images.sha256")
         .read_text(encoding="ascii"))
    copied = out / "qemu" / "restart-tests"
    held = sorted(path.relative_to(copied).as_posix() for path in
                  copied.rglob("*") if path.is_file()) \
        if failed is None else [failed]
    case("restart's test runs join the bundle under qemu/restart-tests/: "
         "each attempt's records and its judge's; no export, no words",
         held == sorted(["summary.txt", "attempts.tsv"] + [
             f"{name}.{suffix}" for name in rows
             for suffix in (*ATTEMPT_FILES, "restart.txt")]))
    pinned = (logged, logged.with_suffix(".sha256"))
    placed = sorted(path.relative_to(out).as_posix() for path in (
        out / "restart-tests").rglob("*") if path.is_file())
    case("the log reference that the counts' n lines name joins the bundle "
         "with its pin, byte for byte, under restart-tests/references/gcc/, "
         "and no other row's", failed is None and placed == [
             f"restart-tests/references/gcc/{item.name}" for item in pinned]
         and all((out / name).read_bytes() == item.read_bytes()
                 for name, item in zip(placed, pinned)))
    text, listed = ((out / name).read_text(encoding="ascii") if failed is None
                    else "" for name in ("bundle.txt", "images.sha256"))
    case("bundle.txt names restart's records and has its test suite's "
         "totals, its MARGIN total among them, and the last line counts its "
         "test attempts; its counts' record joins it, its last line on "
         "restart_counts=", all(
             f"\n{line}\n" in text for line in (
                 "records=" + ",".join(
                     RECORDS + RESTART_RECORDS + RESTART_TEST_RECORDS +
                     ANCHOR_TEST_RECORDS),
                 "restart_tests=BE_MVP_QEMU_MARGIN: margin=0 "
                 "restart_attempts=5",
                 "restart_tests=BE_MVP_QEMU_TOOLCHAIN[gcc]: runs=5 "
                 "attempts=5 refused=0", "restart_tests=BE_MVP_QEMU: PASS "
                 "runs=5 attempts=5 refused=0",
                 f"restart_counts={counted}")) and (
                     out / "records" / "restart-counts.txt").is_file() and
         " restart_test_attempts=5 " in printed.getvalue())
    case("images.sha256 lists each restart row's test images, and "
         "image_manifest() with the declaration gives that list", all(
             f"  gcc/restart-tests/{image}/{item}\n" in listed
             for image in ("t-a", "c-a-off") for item in IMAGE_NAMES[:4])
         and listed == manifest_text(image_manifest(build, (
             REMAP_TESTS, REMAP_CASES), (tests, cases), (anchors,))))

    def bundled():
        with contextlib.redirect_stdout(io.StringIO()):
            return refused(development, build, scratch / "bundle-2", home,
                           *declared) or ""
    # A build with restart that has none of the rows' outputs: its
    # development bundle is refused, and its image manifest, which a board
    # record writes, is not, and lists none of theirs.
    rowed = [build / "gen" / "anchor" / "tests", build / "gcc" /
             "anchor-tests", build / "qemu" / "anchor-tests",
             build / "records" / "image-check-anchor-tests.txt"]
    aside = scratch / "rows-aside"
    aside.mkdir()
    for index, path in enumerate(rowed):
        path.rename(aside / str(index))
    case("a build with restart and without anchor's test rows is refused",
         "a build with restart has no anchor's test rows" in bundled())
    gone = refused(image_manifest, build, (REMAP_TESTS, REMAP_CASES),
                   (tests, cases), (anchors,))
    unrowed = "" if gone else manifest_text(image_manifest(build, (
        REMAP_TESTS, REMAP_CASES), (tests, cases), (anchors,)))
    case("a build with restart and without anchor's test rows has its "
         "image manifest, a board record's, listing none of theirs",
         gone is None and "anchor-tests/" not in unrowed and all(
             f"  gcc/restart-tests/{image}/{item}\n" in unrowed
             for image in ("t-a", "c-a-off") for item in IMAGE_NAMES[:4]))
    for index, path in enumerate(rowed):
        (aside / str(index)).rename(path)

    def edited(path, old, new=""):
        """The bundle's refusal with OLD in PATH made NEW, or PATH gone
        where OLD is None; PATH restored after."""
        original = path.read_bytes()
        if old is None:
            path.unlink()
        else:
            path.write_bytes(original.replace(old.encode(), new.encode(), 1))
        try:
            return bundled()
        finally:
            path.write_bytes(original)
    rva23 = rows["gcc-c-a-off-rva23.1"]
    for name, path, old, new, wanted in (
            ("no test suite", summary, None, "", "no QEMU test suite"),
            ("an attempt whose image is restart's own", table,
             "gcc/restart-tests/c-a-off/", "gcc/restart/",
             "is not of its form"),
            ("an rva23 run of another row's image", table, rva23,
             rva23.replace("/c-a-off/", "/t-a/"), "not its row's image"),
            ("a test image changed since", build / "gcc" / "restart-tests" /
             "t-a" / "be-mvp-boot.elf", "t-a", "t-x",
             "now; run make -C mvp restart-test-check"),
            ("an attempt without its judge's record",
             runs / "gcc-t-a.1.restart.txt", None, "", "do not agree"),
            ("a PASS attempt with a FAIL judge's record",
             runs / "gcc-t-a.1.restart.txt", "PASS findings=0",
             "FAIL findings=1", "do not agree"),
            ("an own attempt without its judge's record",
             suite / f"{stem}.restart.txt", None, "", "do not agree"),
            ("a declared run that the suite lacks", table,
             "\n" + rows["gcc-c-a-off-plic.1"], "", "has no run of "
             "c-a-off-plic; run make -C mvp restart-test-check"),
            ("a run that no row declares", table, "\tc-a-off\t",
             "\tc-z-off\t", "the test run c-z-off is not a run"),
            ("an rva23 run that its row's machines lack", tests,
             '"machines": ["k3-like", "rva23", "plic"]',
             '"machines": ["k3-like"]', "the test run c-a-off-rva23 is not "
             "a run"),
            ("a row of a case that the list lacks", tests,
             '"cases": ["a"]', '"cases": ["b"]',
             "is not a declaration that the judge loads"),
            ("an attempt on a device tree that no partition output has",
             table, file_sha(tree), "0" * 64, "that no partition output has"),
            ("no test images' check record",
             build / "records" / "image-check-restart-tests.txt", None, "",
             "records missing: image-check-restart-tests"),
            ("no counts' record", counts, None, "",
             "records missing: restart-counts"),
            ("a counts' record of another declaration", counts,
             "tests_sha256=", "tests_sha256=0", "is not this tree's"),
            ("a counts' unit of an attempt that the bundle lacks", counts,
             " gcc-t-a.1 ", " gcc-t-b.1 ", "no unit of a bundled attempt"),
            ("a counts' line of no unit's word", counts,
             "\nn gcc-t-a.1 ", "\nq gcc-t-a.1 ",
             "no unit of a bundled attempt"),
            ("an unfinished counts' record", counts,
             "BE_MVP_RESTART_COUNTS:", "BE_MVP_RESTART_COUNTZ:",
             "did not finish"),
            ("an n line of an attempt outside its test suite", counts,
             "\nn gcc-t-a.1 ", f"\nn {stem} ",
             f"names {stem}, which is no attempt of restart's test suite"),
            ("an n line whose log reference BUILD lacks", logged, None, "",
             "names t-a's log reference, which BUILD lacks"),
            ("an n line's log reference whose pin is not its digest",
             pinned[1], "  ", "0  ", "is not the pin of t-a.json"),
            ("an n line that names a log reference other than BUILD's",
             counts, "reference_sha256=", "reference_sha256=0",
             "BUILD's t-a.json is not the log reference that gcc-t-a.1's")):
        case(f"restart's test suite: {name} refuses the bundle",
             wanted in edited(path, old, new))

    def named(data, judged=True):
        """The bundle's refusal with t-a's log reference made DATA, its pin
        and the counts' n lines made to name it, and, where JUDGED, the
        capture checks' records of the attempts that the n lines name, so
        that only a rule on the file itself refuses it; all restored
        after."""
        results = tuple(runs / f"gcc-{run}.1.result.json"
                        for run in ("t-a", "t-a-smepmp"))
        files = (logged, pinned[1], counts, *results)
        originals = [path.read_bytes() for path in files]
        logged.write_bytes(data)
        pinned[1].write_text(f"{sha(data)}  {logged.name}\n",
                             encoding="ascii")
        counts.write_bytes(originals[2].replace(
            f"reference_sha256={sha(originals[0])}".encode("ascii"),
            f"reference_sha256={sha(data)}".encode("ascii")))
        for path in results if judged else ():
            path.write_text(json.dumps({"log": {"reference": sha(data)}}) +
                            "\n", encoding="ascii")
        try:
            return bundled()
        finally:
            for path, original in zip(files, originals):
                path.write_bytes(original)
    case("restart's test suite: a log reference made anew of its row and "
         "form, pinned and named, is bundled (the control of the five "
         "cases below and the rewrite's)", named(logged.read_bytes().replace(
             b'"note": null', b'"note": "x"')) == "")
    case("restart's test suite: an n line's log reference made anew, pinned "
         "and named, not the one that judged its attempt, refuses the "
         "bundle", "BUILD's t-a.json is not the log reference that judged "
         "gcc-t-a.1 (gcc-t-a.1.result.json: " in named(
             logged.read_bytes().replace(b'"note": null', b'"note": "x"'),
             judged=False))
    for what, old, new in (
            ("image", '"image": "t-a"', '"image": "t-b"'),
            ("schema", REFERENCE_SCHEMA, "x"),
            ("toolchain", '"toolchain": "gcc"', '"toolchain": "clang"'),
            ("run class", "post-launch-failure", "x")):
        case(f"restart's test suite: an n line's log reference of another "
             f"{what}, pinned and named, refuses the bundle",
             "is not gcc/t-a's log reference" in named(
                 logged.read_bytes().replace(old.encode(), new.encode(), 1)))
    # A log reference that the bundle's rewrite changes (HOME in it),
    # pinned and named: the copy that the bundle would hold is not the
    # file that the n lines name.
    case("restart's test suite: an n line's log reference that the bundle's "
         "rewrite changes, pinned and named, refuses the bundle",
         "the log reference t-a.json is not as the bundle holds it: its "
         "rewrite changes it" in named(logged.read_bytes().replace(
             b'"note": null', f'"note": {json.dumps(home)}'.encode())))
    for stale in ("gcc/restart-tests/old", "clang/restart-tests/t-a"):
        (build / stale).mkdir(parents=True)
        case(f"restart's test suite: a directory {stale}, no row's, refuses "
             "the bundle", "which is no row of tests.json" in bundled())
        (build / stale).rmdir()
    margin = ("finding path: VS domain 1's restart into run 2, 9 ticks, "
              "above half its window (16 ticks)\nBE_MVP_RESTART: MARGIN "
              "findings=1\n")
    for run, verdict, text, want, *every in (
            ("restart-k3-like", "PASS", judge, ""),
            ("restart-k3-like", "FAIL", "finding x\nBE_MVP_RESTART: FAIL "
             "findings=1\n", ""),
            ("restart-k3-like", "FAIL", judge, ""),
            ("restart-k3-like", "PASS", "finding x\nBE_MVP_RESTART: FAIL "
             "findings=1\n", "agree"),
            ("restart-k3-like", "PASS", "BE_MVP_RESTART: PASS findings=x\n",
             "agree"),
            ("restart-k3-like", "PASS", None, "agree"),
            ("restart-k3-like", "FAIL", "finding x\n", "agree"),
            ("anchor-k3-like", "PASS", judge, "agree"),
            ("t-a", "PASS", None, "agree", True), ("t-a", "PASS", None, ""),
            # M18-3c: a MARGIN attempt (restart margin: retry) and its
            # judge's MARGIN record, each without the other refused.
            ("restart-k3-like", "MARGIN", margin, ""),
            ("restart-k3-like", "FAIL", margin, ""),
            ("restart-k3-like", "REFUSED", margin, ""),
            ("restart-k3-like", "MARGIN", judge, "agree"),
            ("restart-k3-like", "MARGIN", "finding x\nBE_MVP_RESTART: FAIL "
             "findings=1\n", "agree"),
            ("restart-k3-like", "PASS", margin, "agree"),
            ("restart-k3-like", "MARGIN", None, "agree"),
            ("t-a", "MARGIN", margin, "", True)):
        record = scratch / f"gcc-{run}.1.restart.txt"
        record.unlink(missing_ok=True)
        if text is not None:
            record.write_text(text, encoding="ascii")
        found = refused(restart_row, dict(run=run, verdict=verdict, stem=
                                          record.name[:-len(".restart.txt")]),
                        [run], scratch, *every)
        case(f"restart's judge record {text!r} of a {verdict} attempt of "
             f"{run}{' in a test suite' * bool(every)}: "
             + (want and "refused" or "kept"),
             want in (found or "") if want else found is None)


def anchor_rows(build, scratch, checked=False):
    """Item 191: anchor's test rows in a synthetic BUILD (gen/anchor/tests;
    SCRATCH/anchor-tests.json, a declaration of a test and its control,
    t-a and c-a, of the real rows' lists), their test images, their test
    suite, each attempt's judge's record of its form, and, where CHECKED,
    their images' check's record; returns the declaration, the suite, its
    attempts.tsv rows, its summary, and the tree that the runs name."""
    (build / "gen" / "anchor" / "tests").mkdir()
    tests, declared = scratch / "anchor-tests.json", json.loads(
        ANCHOR_TESTS.read_text(encoding="utf-8"))
    tests.write_text(json.dumps(dict(declared, rows=[
        dict(row, name=row["name"][:2] + "a")
        for row in declared["rows"][:2]])) + "\n", encoding="ascii")
    tree = build / "partition" / "two-guests" / "payload" / "plain" / \
        "payload.dtb"
    runs, rows = build / "qemu" / "anchor-tests", {}
    runs.mkdir()
    for name in ("t-a", "c-a"):
        directory, stem = build / "gcc" / "anchor-tests" / name, \
            f"gcc-{name}.1"
        directory.mkdir(parents=True)
        for item in IMAGE_NAMES[:4]:
            (directory / item).write_bytes(f"{name}/{item}\n".encode())
        for suffix in ATTEMPT_FILES[:4] + ("log.json",):
            (runs / f"{stem}.{suffix}").write_text(f"{stem} {suffix}\n",
                                                   encoding="ascii")
        (runs / f"{stem}.boundary.txt").write_text(
            f"BE_MVP_BOUNDARY: PASS image={name} pair=anchor pmp_mode=plain "
            f"control_hart=confined harts=x\n", encoding="ascii")
        (runs / f"{stem}.mgmt.txt").write_text(
            f"row {name} kind={('control', 'test')[name[0] == 't']} crossing="
            f"pause declared_first=1\nBE_MVP_MGMT: PASS findings=0\n",
            encoding="ascii")
        rows[stem] = "\t".join((
            "gcc", name, "1", "0", "0", "PASS", "0" * 64,
            f"gcc/anchor-tests/{name}/be-mvp-boot.elf", file_sha(
                directory / "be-mvp-boot.elf"), "on", "plain",
            file_sha(tree), "confined"))
    (runs / "attempts.tsv").write_text("\n".join((
        "\t".join(ATTEMPT_COLUMNS), *rows.values())) + "\n", encoding="ascii")
    summary = runs / "summary.txt"
    summary.write_text(
        "BE_MVP_QEMU_TOOLCHAIN[gcc]: runs=2 attempts=2 refused=0\n"
        "BE_MVP_QEMU: PASS runs=2 attempts=2 refused=0\n", encoding="ascii")
    if checked:
        (build / "records" / "image-check-anchor-tests.txt").write_text(
            ANCHOR_CHECKED, encoding="ascii")
    return tests, runs, rows, summary, tree


def anchor_bundle_cases(scratch, plain, case, refused):
    """Item 191: a synthetic build with anchor's test rows (gen/anchor/tests;
    a declaration of a test and its control, t-a and c-a, of the real
    rows' lists), their test images, their test suite, and their images'
    check: refused without that check's record, and with it bundled, each
    among the bundle's files; each rule's misbehaving input refused; then
    mgmt_row(), each way. PLAIN, a bundle of a build without the rows,
    holds none of it. A case whose bundle raises fails as itself."""
    text = (plain / "bundle.txt").read_text(encoding="ascii")
    case("a build without anchor's test rows bundles no test suite of "
         "theirs and is asked for none of their records",
         not (plain / "qemu" / "anchor-tests").exists() and not any(
             word in text for word in ("anchor_test", *ANCHOR_TEST_RECORDS)))
    build, home = synthetic_build(scratch), str(scratch)
    tests, runs, rows, summary, tree = anchor_rows(build, scratch)
    table, judge = runs / "attempts.tsv", "row t-a kind=test crossing=" \
        "pause declared_first=1\nBE_MVP_MGMT: PASS findings=0\n"
    checked = build / "records" / "image-check-anchor-tests.txt"
    given = (IO_TESTS, IO_CASES, REMAP_TESTS, REMAP_CASES, RESTART_TESTS,
             RESTART_CASES, tests)
    out, printed = scratch / "bundle", io.StringIO()

    def bundled(target=scratch / "bundle-2"):
        """The bundle's refusal, or what it raised, as text; "" for a
        bundle made."""
        with contextlib.redirect_stdout(printed):
            try:
                return refused(development, build, target, home,
                               *given) or ""
            except Exception as error:  # a case that raises: a finding
                return f"raised {type(error).__name__}: {error}"
    missing = bundled(out)
    checked.write_text(ANCHOR_CHECKED, encoding="ascii")
    failed = bundled(out) or None
    case("a build with anchor's test rows is refused without their images' "
         "check's record", "records missing: image-check-anchor-tests;" in (
             missing or ""))
    copied = out / "qemu" / "anchor-tests"
    held = sorted(path.relative_to(copied).as_posix() for path in
                  copied.rglob("*") if path.is_file()) \
        if failed is None else [failed]
    case("anchor's test rows' runs join the bundle under qemu/anchor-tests/: "
         "each attempt's records and its judge's; no export",
         held == sorted(["summary.txt", "attempts.tsv"] + [
             f"{stem}.{suffix}" for stem in rows
             for suffix in (*ATTEMPT_FILES, "mgmt.txt")]))
    text, listed = ((out / name).read_text(encoding="ascii") if failed is None
                    else "" for name in ("bundle.txt", "images.sha256"))
    case("bundle.txt names the rows' records and has their test suite's "
         "totals, and the last line counts their test attempts; their "
         "images' check's record joins the bundle", all(
             f"\n{line}\n" in text for line in (
                 "records=" + ",".join(RECORDS + ANCHOR_TEST_RECORDS),
                 "anchor_tests=BE_MVP_QEMU_TOOLCHAIN[gcc]: runs=2 attempts=2 "
                 "refused=0", "anchor_tests=BE_MVP_QEMU: PASS runs=2 "
                 "attempts=2 refused=0")) and (
                     out / "records" / f"{checked.name}").is_file() and
         " anchor_test_attempts=2 " in printed.getvalue())
    case("images.sha256 lists each row's test images, and image_manifest() "
         "with the declaration gives that list", all(
             f"  gcc/anchor-tests/{name}/{item}\n" in listed
             for name in ("t-a", "c-a") for item in IMAGE_NAMES[:4]) and
         listed == manifest_text(image_manifest(build, (
             REMAP_TESTS, REMAP_CASES), (RESTART_TESTS, RESTART_CASES),
                                                 (tests,))))

    def edited(path, old, new=""):
        """The bundle's refusal with OLD in PATH made NEW, or PATH gone
        where OLD is None; PATH restored after."""
        original = path.read_bytes()
        if old is None:
            path.unlink()
        else:
            path.write_bytes(original.replace(old.encode(), new.encode(), 1))
        try:
            return bundled()
        finally:
            path.write_bytes(original)
    for name, path, old, new, wanted in (
            ("no test suite", summary, None, "", "no QEMU test suite"),
            ("an attempt whose image is anchor's own", table,
             "gcc/anchor-tests/c-a/", "gcc/anchor/", "is not of its form"),
            ("a run of another row's image", table, "gcc/anchor-tests/c-a/",
             "gcc/anchor-tests/t-a/", "not its row's image"),
            ("a test image changed since", build / "gcc" / "anchor-tests" /
             "t-a" / "be-mvp-boot.elf", "t-a", "t-x",
             "now; run make -C mvp anchor-test-check"),
            ("a PASS attempt with a FAIL judge's record",
             runs / "gcc-t-a.1.mgmt.txt", "PASS findings=0",
             "FAIL findings=1", "do not agree"),
            ("an attempt without its judge's record",
             runs / "gcc-t-a.1.mgmt.txt", None, "", "do not agree"),
            ("a declared run that the suite lacks", table,
             "\n" + rows["gcc-c-a.1"], "", "has no run of c-a; run make -C "
             "mvp anchor-test-check"),
            ("a run that no row declares", table, "\tc-a\t", "\tc-z\t",
             "the test run c-z is not a run"),
            ("a declaration that the judge refuses", tests,
             '"ORDER_QUEUE", "NOPARK"', '"ORDER_QUEUE", "X"',
             "is not a declaration that the judge loads"),
            ("an attempt on a device tree that no partition output has",
             table, file_sha(tree), "0" * 64, "that no partition output has"),
            ("no test images' check record", checked, None, "",
             "records missing: image-check-anchor-tests"),
            ("a test images' check without a row", checked,
             "BE_MVP_IMAGE_CHECK: PASS c-a-gcc\n", "",
             "does not pass each of anchor's test rows once"),
            ("two rows' judges' records swapped", runs / "gcc-t-a.1.mgmt.txt",
             "row t-a kind=test", "row c-a kind=control", "do not agree")):
        case(f"anchor's test rows' suite: {name} refuses the bundle",
             wanted in edited(path, old, new))
    for stale in ("gcc/anchor-tests/old", "clang/anchor-tests/t-a"):
        (build / stale).mkdir(parents=True)
        case(f"anchor's test rows' suite: a directory {stale}, no row's, "
             "refuses the bundle", "which is no row of tests.json" in
             bundled())
        (build / stale).rmdir()
    for run, verdict, text, want, *every in (
            ("t-a", "PASS", judge, "", True),
            ("t-a", "FAIL", judge.replace("BE_MVP_MGMT: PASS findings=0",
                                          "finding x\nBE_MVP_MGMT: FAIL "
                                          "findings=1"), "", True),
            ("t-a", "FAIL", judge, "", True), ("t-a", "REFUSED", judge.replace(
                "PASS findings=0", "FAIL findings=1"), "", True),
            ("t-a", "PASS", judge.replace("findings=0", "findings=1"),
             "agree", True),
            ("t-a", "PASS", "finding x\nBE_MVP_MGMT: FAIL findings=1\n",
             "agree", True),
            ("t-a", "PASS", "BE_MVP_MGMT: PASS findings=x\n", "agree", True),
            ("t-a", "PASS", "BE_MVP_MGMT: PASS findings=0\nx\n", "agree",
             True), ("t-a", "PASS", None, "agree", True),
            ("anchor-k3-like", "PASS", judge, "agree"),
            ("anchor-k3-like", "PASS", None, "")):
        record = scratch / f"gcc-{run}.1.mgmt.txt"
        record.unlink(missing_ok=True)
        if text is not None:
            record.write_text(text, encoding="ascii")
        found = refused(mgmt_row, dict(run=run, verdict=verdict, stem=
                                       record.name[:-len(".mgmt.txt")]),
                        [run], scratch, *every)
        case(f"the rows' judge record {text!r} of a {verdict} attempt of "
             f"{run}{' in their test suite' * bool(every)}: "
             + (want and "refused" or "kept"),
             want in (found or "") if want else found is None)


def bundle_cases(scratch, board, plain, case, refused):
    """COMMIT_NAMED and --compare-bundles (mvp/README.md, item 143) on
    copies of the self-test's bundle with the board's outputs (BOARD;
    PLAIN has none), each at a commit of its own and sealed again."""
    marked = [path for path in read_manifest(board / "images.sha256")
              if COMMIT_NAMED.match(path)]
    case("COMMIT_NAMED marks the board's reference manifest and its pin, "
         "and bundle.txt counts them", marked == [
             "k3/check/references/gcc/k3-board.json",
             "k3/check/references/gcc/k3-board.sha256"] and
         "\nimages_commit_named=2\n" in (board / "bundle.txt").read_text(
             encoding="ascii") and "\nimages_commit_named=0\n" in
         (plain / "bundle.txt").read_text(encoding="ascii"))

    def copy(name, commit, change=lambda lines: lines, kind="development"):
        out = scratch / f"lists-{name}"
        shutil.copytree(board, out)
        path = out / "bundle.txt"
        path.write_text(re.sub(r"(?m)^kind=development$", f"kind={kind}",
                               re.sub(r"(?m)^source_commit=.*$",
                                      f"source_commit={commit}",
                                      path.read_text(encoding="ascii"))),
                        encoding="ascii")
        path = out / "images.sha256"
        path.write_text("".join(change(path.read_text(
            encoding="ascii").splitlines(keepends=True))), encoding="ascii")
        write_manifest(out)
        return out

    def moved(*paths, digest="f" * 64):
        """The lines of PATHS with another digest."""
        return lambda lines: [f"{digest}  {line[66:]}"
                              if line[66:].rstrip("\n") in paths else line
                              for line in lines]

    def near(digest):
        """Two paths that resemble the rule's, listed with DIGEST."""
        return lambda lines: lines + [
            f"{digest}  k3/check/references/gcc/sub/x.json\n",
            f"{digest}  references/gcc/x.json\n"]

    first, second = "a" * 40, "b" * 40
    base = copy("base", first)
    for name, pair, verdict, counts in (
            ("two commits, the marked outputs moved: set aside",
             (base, copy("marked", second, moved(*marked))),
             "PASS", "aside=2 differing=0"),
            ("two commits, an output outside the rule moved too",
             (base, copy("tree", second, moved(*marked,
                                               "k3/check/tree/board.dtb"))),
             "FAIL", "aside=2 differing=1"),
            ("one commit, a marked output moved: not set aside",
             (base, copy("one", first, moved(marked[0]))),
             "FAIL", "aside=0 differing=1"),
            ("two commits, a marked output missing from one list",
             (base, copy("missing", second, lambda lines: [
                 line for line in lines if marked[0] not in line])),
             "FAIL", "aside=1 differing=1"),
            ("two commits, two paths that resemble the rule's, moved",
             (copy("near-first", first, near("e" * 64)),
              copy("near-second", second, near("f" * 64))),
             "FAIL", "aside=2 differing=2")):
        same, lines = compare_bundles(*pair)
        case(f"--compare-bundles: {name}", same == (verdict == "PASS")
             and lines[-1].startswith(f"BE_MVP_IMAGE_LISTS: {verdict} ")
             and f" {counts} " in lines[-1])
    unsealed = copy("unsealed", second)
    (unsealed / "images.sha256").write_text("", encoding="ascii")
    case("--compare-bundles: a list changed after its bundle was sealed is "
         "refused", "does not verify" in (
             refused(compare_bundles, base, unsealed) or ""))
    case("--compare-bundles: a bundle that is not a development bundle is "
         "refused", "is not a development bundle" in (refused(
             compare_bundles, base, copy("kind", second, kind="board"))
                                                      or ""))


def bytecode_self_test(scratch, case, refused):
    """bytecode() and its refusals (mvp/README.md, item 141): a sitting's
    record and MVP 1.0's board record, each refused before anything else
    that it reads, while the tree that runs this tool (REPO, which judged()
    rebinds for the one call) or the sitting's source holds any."""
    held, clean = scratch / "held", scratch / "clean"
    for path in (held / "mvp" / "tests" / "__pycache__" / "x.cpython-314.pyc",
                 held / "bringup" / "k3-b1" / "y.pyc",
                 held / "planning" / "__pycache__" / "z.cpython-314.pyc",
                 clean / "mvp" / "tools" / "x.py"):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"")
    case("bytecode(): each __pycache__ and .pyc under mvp/ and bringup/, "
         "none elsewhere", bytecode(held) == [
             "bringup/k3-b1/y.pyc", "mvp/tests/__pycache__"] and
         bytecode(clean) == [])

    def judged(repo, function, *arguments):
        global REPO
        saved, REPO = REPO, repo
        try:
            return refused(function, *arguments) or "not refused"
        finally:
            REPO = saved

    parser, out = argparse.ArgumentParser(), scratch / "no-record"
    sitting_options(parser)

    def given(source):
        return parser.parse_args([
            "--sitting", str(scratch / "no-run-root"), "--name", "first",
            "--source", str(source)])
    named = f"{held.resolve()} holds cached bytecode, which a tool run as " \
        "python3 -B would read: bringup/k3-b1/y.pyc and 1 more"
    got = [judged(repo, sitting, given(source), scratch / "build", out, "/h")
           for repo, source in ((clean, held), (held, clean), (clean, clean))]
    case("a sitting's record: refused while the source or the tree that "
         "runs the tool holds cached bytecode, before the run root is read",
         got[0].startswith(named) and got[1].startswith(named) and
         "is not a sitting's run root" in got[2] and not out.exists())
    got = [judged(repo, board, scratch / "no-campaign", scratch / "build",
                  out, "t", "/h") for repo in (held, clean)]
    case("MVP 1.0's board record: refused while the tree that runs the "
         "tool holds cached bytecode, before the campaign is read",
         got[0].startswith(named) and "is not a board session" in got[1]
         and not out.exists())


def sitting_self_test(scratch, case, refused):
    """A sitting's record's rules on synthetic inputs, each with the input
    that it refuses (the whole record is the sittings' dry run's,
    tests/test-k3-session.sh, cases 1, 28, and 29)."""
    root, store, out = scratch / "run", scratch / "store", scratch / "out"

    def write(path, text):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    pins, image, plan = scratch / "pins.txt", scratch / "image.img", \
        root / "sitting" / "plan.txt"
    write(pins, "pins\n")
    write(image, "image\n")
    write(plan, "\n".join([
        f"schema={SITTING_PLAN}", "sitting=first", "plan=a:1:be-mvp-a-gcc.img",
        "steps=begin,card-in-1,boot-1.1,card-out-1,end", "build=/b",
        "gate=/b/k3/gate", "observed=none",
        f"sitting_pins={pins} sha256={file_sha(pins)}",
        f"input a.board_image path={image} sha256={file_sha(image)}",
        f"pin a.firmware sha256={'0' * 64} bytes=1"]) + "\n")
    _, fields, inputs = sitting_plan(root, "first")
    case("a sitting's plan: its fields, and its inputs with the sitting pins",
         set(inputs) == {"a.board_image", "sitting-pins"} and
         fields["gate"] == "/b/k3/gate" and fields["form"] == "first" and
         refused(sitting_plan, root, "second"))
    earlier = plan.read_text(encoding="utf-8")
    named = scratch / "named"
    for form, name, passes in (("form=second\n", "mvp2-a", True),
                               ("", "mvp2-a", False),
                               ("form=third\n", "mvp2-a", False)):
        write(named / "sitting" / "plan.txt", earlier.replace(
            "sitting=first\n", f"sitting={name}\n{form}"))
        got = refused(sitting_plan, named, name)
        case(f"a named sitting's plan {form.strip() or 'without form='}: "
             + ("its form read" if passes else "refused"),
             got is None and sitting_plan(named, name)[1]["form"] == "second"
             if passes else bool(got))
    case("a record given the paths that the sitting ran with; refused with "
         "the recipe's for a sitting on stand-ins, or with observed facts "
         "that it had not", refused(sitting_given, fields, {
             "gate": pathlib.Path("/b/k3/gate"), "observed": None}) is None
         and all(refused(sitting_given, fields, given) for given in (
             {"gate": pathlib.Path("/b/stand/gate")},
             {"observed": pathlib.Path("/b/observed.json")})))
    write(image, "changed\n")
    case("an input changed since begin is named",
         sitting_changed(inputs) == ["a.board_image"])

    def step(index, name, verdict, attempt=1, **more):
        write(root / "sitting" / "steps" /
              f"{index:02d}-{name}-a{attempt}.txt",
              "".join(f"{key}={value}\n" for key, value in {
                  "schema": SITTING_STEP, "step": name, "attempt": attempt,
                  "sitting": "first", **more, "verdict": verdict}.items()))

    def state():
        try:
            return sitting_steps(root, steps, "first", plan)[1]
        except Refused as error:
            return str(error)

    steps = fields["steps"].split(",")
    step(1, "begin", "PASS", plan=f"sitting/plan.txt sha256={file_sha(plan)}")
    step(2, "card-in-1", "PASS")
    states = [state()]
    step(3, "boot-1.1", "STOP stop=tool the form cannot judge its inputs")
    states.append(state())
    step(4, "card-out-1", "PASS")
    states.append(state())
    step(5, "end", "STOP stop=tool k3-card-device.py printed no removal "
         "command")
    states.append(state())
    step(5, "end", "PASS", attempt=2)
    states.append(state())
    case("a sitting under way until a step stops; then stopped at the "
         "plan's first step that stopped, card-out-1 passed or a later step "
         "stopped; closed once end passed", "under way" in states[0] and
         states[1:4] == ["stopped step=boot-1.1"] * 3 and
         states[4] == "closed")
    for name in ("05-end-a1.txt", "05-end-a2.txt"):
        (root / "sitting" / "steps" / name).unlink()
    step(3, "boot-1.1", "PASS", attempt=2)
    case("a step that stopped and was taken up and passed stands stopped no "
         "longer: under way", "under way" in state())
    # His early end: end passed with steps before it that have no record,
    # its record naming the first of them (early=), the spare boot that
    # may not run passed over; refused where it names none or another,
    # where none is missing, or after a stop.
    early_root = scratch / "early"
    early_steps = ["begin", "card-in-1", "boot-1.1", "boot-1.2",
                   "card-out-1", "card-in-2", "boot-2.1", "card-out-2",
                   "end"]
    early_plan = early_root / "sitting" / "plan.txt"
    driver = sitting_driver()
    early_sessions = driver.parse_plan(
        "a:1+1:be-mvp-a-gcc.img b:1:be-mvp-b-gcc.img")

    def ended(given, end_fields, first_end=None):
        shutil.rmtree(early_root, ignore_errors=True)
        write(early_plan, "plan\n")
        for index, (name, verdict) in enumerate(given, 1):
            # FIRST_END: end's first attempt, (verdict, fields), before the
            # one that GIVEN names.
            attempts = [(1, first_end[0], first_end[1]),
                        (2, verdict, end_fields)] if name == "end" and \
                first_end else [(1, verdict, end_fields if name == "end"
                                 else {})]
            for attempt, said, fields in attempts:
                write(early_root / "sitting" / "steps" /
                      f"{early_steps.index(name) + 1:02d}-{name}-a"
                      f"{attempt}.txt",
                      "".join(f"{key}={value}\n" for key, value in {
                          "schema": SITTING_STEP, "step": name,
                          "attempt": attempt, "sitting": "first",
                          **({"plan": "sitting/plan.txt "
                              f"sha256={file_sha(early_plan)}"}
                             if name == "begin" else {}),
                          **fields, "verdict": said}.items()))
        try:
            return sitting_steps(early_root, early_steps, "first",
                                 early_plan, early_sessions)[1]
        except Refused as error:
            return str(error)

    first = [("begin", "PASS"), ("card-in-1", "PASS"), ("boot-1.1", "PASS"),
             ("card-out-1", "PASS")]
    early_at = {"early": "card-in-2 said=2027-01-03T10:00:00Z"}
    case("an early end: end passed with card-in-2 and after not run, its "
         "record naming card-in-2, the spare boot-1.2 passed over: closed "
         "early=card-in-2",
         ended(first + [("end", "PASS")], early_at) ==
         "closed early=card-in-2")
    case("an early end before any card: closed early=card-in-1",
         ended([("begin", "PASS"), ("end", "PASS")],
               {"early": "card-in-1 said=x"}) == "closed early=card-in-1")
    case("steps missing and end's record names no early end: refused",
         "names no early end: an early end names card-in-2" in ended(
             first + [("end", "PASS")], {}))
    case("an early end that names another step: refused",
         "names early=card-in-1: an early end names card-in-2" in ended(
             first + [("end", "PASS")], {"early": "card-in-1"}))
    case("an early end where no step is missing: refused",
         "no step before it is missing" in ended(
             first + [("card-in-2", "PASS"), ("boot-2.1", "PASS"),
                      ("card-out-2", "PASS"), ("end", "PASS")], early_at))
    stopped_end = ("STOP stop=tool Fedora did not come up", early_at)
    case("an early end taken up again: its first attempt stopped with "
         "early=card-in-2, its second passed without it: refused; with it: "
         "closed early=card-in-2",
         "names no early end" in ended(first + [("end", "PASS")], {},
                                       stopped_end) and
         ended(first + [("end", "PASS")], early_at, stopped_end) ==
         "closed early=card-in-2")
    case("an early end after a stop: refused, the close-out closed",
         "its close-out is no early end" in ended(
             first[:2] + [("boot-1.1", "STOP stop=B4 x"),
                          ("card-out-1", "PASS"), ("end", "PASS")],
             early_at) and ended(
                 first[:2] + [("boot-1.1", "STOP stop=B4 x"),
                              ("card-out-1", "PASS"), ("end", "PASS")], {})
             == "closed")
    write(root / "sitting" / "steps" / "06-x-a1.txt", "x\n")
    stray = refused(sitting_steps, root, steps, "first", plan)
    (root / "sitting" / "steps" / "06-x-a1.txt").unlink()
    text = plan.read_text(encoding="utf-8")
    write(plan, text + "# changed\n")
    case("a record of no step, and a plan.txt that is not begin's, refused",
         "of no step" in (stray or "") and "not the one that begin" in (
             refused(sitting_steps, root, steps, "first", plan) or ""))
    write(plan, text)
    boot = {"step": "boot-1.1", "attempt": "1", "verdict": "PASS"}
    (root / "boots" / "boot-1.1-a1").mkdir(parents=True)
    with contextlib.redirect_stdout(io.StringIO()):
        lacking = [refused(sitting_boots, root, [(None, dict(
            boot, verdict=verdict))], ["a"], {}, scratch, None)
            for verdict in ("PASS", "FAIL class=image a monitor line")]
        stopped = sitting_boots(root, [(None, dict(
            boot, verdict="STOP stop=B4 the NOR's"))], ["a"], {}, scratch,
            None)
    case("a boot that passed, or recorded an image's failure, without its "
         "run.txt refused; only a stopped one may lack it", all(
             "has no run.txt" in (why or "") for why in lacking) and
         stopped[0][5] is None)
    shutil.rmtree(root / "boots")

    def readback(number, started, verdict="PASS", named="write-a-1.txt",
                 **more):
        write(root / "card" / f"readback-a-{number}.txt", "".join(
            f"{key}={value}\n" for key, value in dict({
                "image": "a", "sitting": "first", "card_bytes": "20",
                "card_sha256": "2" * 64,
                "write_record": f"{named} sha256={'4' * 64}",
                "started": started}, **more).items()) + (
                    f"verdict={verdict}\n" if verdict else ""))

    # The card that card-in-1 admitted: its write record, size, and digest.
    admitted = [(None, {"step": "card-in-1", "verdict": "PASS",
                        "admitted": "write-a-1.txt", "card_bytes": "20",
                        "card_sha256": "2" * 64})]
    write(root / "card-slot.txt", "card=out step=begin\ncard=in session=1 "
          "image=a said=2026-01-01T10:00:00Z\ncard=out session=1 image=a "
          "said=2026-01-01T11:00:00Z\n")
    readback(1, "2026-01-01T09:00:00Z")
    readback(2, "2026-01-01T11:00:00Z")
    early = refused(sitting_readbacks, root, admitted)
    readback(3, "2026-01-01T11:05:00Z",
             "FAIL first_difference=0x10 region=fit",
             region="fit differ first=0x10")
    failed = sitting_readbacks(root, admitted)[0][2:]
    readback(4, "2026-01-01T11:10:00Z")
    same = sitting_readbacks(root, admitted)[0][2:]
    readback(5, "2026-01-01T11:20:00Z", named="write-a-2.txt")
    readback(6, "2026-01-01T11:25:00Z", card_bytes="30")
    other = sitting_readbacks(root, admitted)[0][2:]
    readback(7, "2026-01-01T11:30:00Z", None)
    going = refused(sitting_readbacks, root, admitted)
    case("the read-back after a session, of the card that its card-in "
         "admitted: none counted before or at his said= time; one that "
         "found a region different, different; one that passed, same; none "
         "of another record or size counted; the last unfinished, unread "
         "and refused",
         "is unread since its card=out" in (early or "") and failed == (
             root / "card" / "readback-a-3.txt", "different") and
         same == other == (root / "card" / "readback-a-4.txt", "same") and
         "is unread" in (going or ""))
    (root / "card" / "readback-a-7.txt").unlink()
    write(root / "card" / "rewrite-c-1.txt", "card_rewrite=passed\n"
          "image=c\nfrom=a\ncard_bytes=20\nfrom_sha256=" + "2" * 64 +
          "\nfrom_blocks=equal\nstarted=2026-01-01T11:40:00Z\n")
    rewritten = sitting_readbacks(root, admitted)[0][2:]
    write(root / "card" / "rewrite-c-2.txt", "card_rewrite=refused\n"
          "image=c\nfrom=a\ncard_bytes=20\nfrom_sha256=" + "2" * 64 +
          "\nfrom_blocks=differ first=0x400000\n"
          "started=2026-01-01T11:50:00Z\n")
    differs = sitting_readbacks(root, admitted)[0][2:]
    write(root / "card" / "rewrite-c-3.txt", "card_rewrite=passed\n"
          "image=c\nfrom=a\ncard_bytes=20\nfrom_sha256=" + "6" * 64 +
          "\nfrom_blocks=equal\nstarted=2026-01-01T11:55:00Z\n")
    case("the card after a session, by a rewrite from its image: same where "
         "it passed, different where its blocks were not the image's, one "
         "from another card image not counted",
         rewritten == (root / "card" / "rewrite-c-1.txt", "same") and
         differs == sitting_readbacks(root, admitted)[0][2:] == (
             root / "card" / "rewrite-c-2.txt", "different"))
    # Each image's line, by the driver's rule (image_verdicts()): a pass, a
    # pass with a spare, a failure, one whose card differed after its
    # session, and one not run.
    steps = [("boot-1.1", "PASS"), ("boot-1.2", "PASS"), ("reading-1", "PASS"),
             ("boot-2.1", "FAIL class=margin x"), ("boot-2.2", "PASS"),
             ("boot-2.3", "PASS"), ("boot-2.4", "PASS"),
             ("reading-2", "PASS"), ("boot-3.1", "FAIL class=image x"),
             ("reading-3", "PASS"), ("boot-4.1", "PASS"),
             ("reading-4", "PASS")]
    case("each image's line by the driver's rule", sitting_images(
        [(None, {"step": step, "verdict": verdict})
         for step, verdict in steps],
        "a:2:be-mvp-a-gcc.img restart:3+2:be-mvp-restart-gcc.img "
        "b:1:be-mvp-b-gcc.img c:1:be-mvp-c-gcc.img d:1:be-mvp-d-gcc.img",
        [("1", "a", None, "same"), ("2", "restart", None, "same"),
         ("3", "b", None, "same"), ("4", "c", None, "different")]) == [
            "image=a result=PASS boots=2/2 spares=0",
            "image=restart result=PASS boots=3/3 spares=1",
            "image=b result=FAIL boots=0/1 spares=0",
            "image=c result=NOT-RUN boots=1/1 spares=0",
            "image=d result=NOT-RUN boots=0/1 spares=0"])
    for name in ("rewrite-c-1.txt", "rewrite-c-2.txt", "rewrite-c-3.txt"):
        (root / "card" / name).unlink()
    write(root / "card-slot.txt", "card=in session=1 image=a said=x\n")
    case("a card recorded in when the record is made is refused",
         "recorded in" in (refused(sitting_readbacks, root, admitted) or ""))
    (root / "card-slot.txt").unlink()
    case("a run root without card-slot.txt is refused: begin did not finish",
         "begin did not finish" in (
             refused(sitting_readbacks, root, admitted) or ""))
    write(root / "readings" / "reading-0.txt", "verdict=PASS\n")
    missing = refused(sitting_readings, root, store)
    write(store / root.name / "readings" / "reading-0" / "digests.tsv",
          f"bootinfo\t{'ab' * 16}\nwhole\t{'cd' * 16}\n")
    case("a reading whose digests the store does not hold refuses the "
         "record; the store's digests are read",
         "store holds no digests" in (missing or "") and
         sitting_readings(root, store)[1] == {"ab" * 16, "cd" * 16})
    write(root / "readings" / "reading-1.txt", "attempt_utc=x\nverdict=STOP "
          "stop=1 no reset was made\n")
    write(store / root.name / "readings" / "reading-1" / "digests.tsv", "")
    readings, digests = sitting_readings(root, store)
    lines = sitting_lines([], [], readings, [], root)
    case("a reading that stopped before its first range: its record kept, "
         "its STOP in the lines, no digest; no resets.tsv, no reset",
         [path.name for path in readings] == ["reading-0.txt",
                                              "reading-1.txt"] and
         digests == {"ab" * 16, "cd" * 16} and "reading=reading-1 verdict="
         "STOP stop=1 no reset was made equal=0" in lines and
         "resets=human=0 k3ctl=0" in lines)
    write(root / "resets.tsv", "seq\toffset\tutc\tmethod\treason\n"
          "1\t0\tx\tk3ctl\tfedora-down\n")
    case("resets.tsv's resets are counted by method",
         "resets=human=0 k3ctl=1" in sitting_lines([], [], [], [], root))
    write(scratch / "cited.txt", f"cited write-a-1.txt sha256={'0' * 64}\n")
    case("a card record that card-in cited, missing, is refused",
         "card/write-a-1.txt, which cited.txt cited, is missing" in (
             refused(sitting_cards, root, [(scratch / "cited.txt", {})],
                     []) or ""))

    def preflights(*verdicts):
        return [line for _, _, line in sitting_preflights(
            root, [(None, {"step": step, "verdict": verdict})
                   for step, verdict in verdicts])]
    write(root / "preflight-before" / "preflight.txt", "hostname=k3e\n")
    write(root / "preflight-after" / "preflight.txt", "hostname=k3e\n")
    kept = preflights(("preflight", "PASS"), ("end", "PASS"))
    (root / "preflight-after" / "preflight.txt").unlink()
    stopped = preflights(("preflight", "PASS"), ("end", "STOP stop=2 x"))
    after = refused(preflights, ("preflight", "PASS"), ("end", "PASS"))
    (root / "preflight-before" / "preflight.txt").unlink()
    before = refused(preflights, ("preflight", "PASS"))
    case("each preflight kept where it ran; absent where its step did not "
         "pass, as the bundle says; refused where its step passed",
         kept == ["preflight_before=kept", "preflight_after=kept"] and
         stopped == ["preflight_before=kept",
                     "preflight_after=absent: end did not pass"] and
         preflights(("preflight", "STOP stop=3 x")) == [
             "preflight_before=absent: preflight did not pass",
             "preflight_after=absent: end did not pass"] and
         "preflight-after/preflight.txt is missing, and end passed" in (
             after or "") and "preflight-before/preflight.txt is missing, "
         "and preflight passed" in (before or ""))
    sitting_commits_self_test(scratch / "source", case, refused)
    (scratch / "tool-tree").symlink_to(REPO)
    trees = [sitting_tool_tree(path) for path in (
        REPO, scratch / "tool-tree", scratch / "source")]
    case("tool_tree: source for the tree that runs the tool, by any path to "
         "it, else other; only source's commits= line says that the form "
         "that judged again is the sitting's",
         [tree for tree, _ in trees] == ["source", "source", "other"] and
         [line.endswith("so that form is the sitting's, byte for byte")
          for _, line in trees] == [True, True, False])
    rewrite = sitting_rewriter([(pathlib.Path("/w/build"), "<build>"), (
        pathlib.Path("/w/build/stand/source"), "<source>")], "/h")
    case("each root to its token, the longest first, where a part of the "
         "path ends; a preflight's hostname= to <host>; HOME to <home>",
         rewrite(b"/w/build/x /w/build/stand/source/y /w/build/stand/"
                 b"source-c /w/buildx\nhostname=k3e\n/h/z\n") ==
         b"<build>/x <source>/y <build>/stand/source-c /w/buildx\n"
         b"hostname=<host>\n<home>/z\n")

    def leaks(relative, text):
        shutil.rmtree(out, ignore_errors=True)
        write(out / relative, text)
        return " ".join(sitting_leaks(out, "/h", {"ab" * 16},
                                      {"ws1.example", "ws1"}))

    case("a file of a board's and a boot's facts holds nothing that the "
         "record may not", leaks("mvp/x.txt", f"cpu@0 0x10010000 sha256="
                                 f"{'ef' * 32} at 2026-11-19T02:24:45Z "
                                 "ws10 usb=clean\n") == "")
    for name, relative, text, what in (
            ("another account's home path", "x", "/home/other/x\n",
             "identifying"),
            ("a path under HOME outside the roots", "x", "<home>/notes\n",
             "outside the sitting's roots"),
            ("a digest of a range of the NOR, in any case", "x",
             f"{'AB' * 16}\n", "a digest of a range"),
            ("32 hexadecimal digits in a reading's record",
             "mvp/sitting/readings/reading-0.txt", f"x={'12' * 16}\n",
             "a run of 32"),
            ("a USB ID by its attribute", "x", "idVendor=361c\n", "USB"),
            ("a USB ID pair", "x", "ID 361c:1001 x\n", "USB"),
            ("a card reader's stable link", "x",
             "/dev/disk/by-id/usb-X_Y_0-0:0\n", "stable link"),
            ("the workstation's host name", "x", "at ws1 then\n",
             "host name")):
        case(f"{name} refuses the record", what in leaks(relative, text))
    spec = importlib.util.spec_from_file_location(
        "claim_ledger_sitting", HERE.parent / "claim-ledger.py")
    ledger = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ledger)
    write(scratch / "rec" / "mvp" / "bundle.txt",
          "\n".join(SITTING_HEAD) + "\n")
    write_manifest(scratch / "rec")
    case("a sitting's record is a board record by the claim ledger's method",
         ledger.board_record(scratch.resolve(), "rec/MANIFEST.sha256"))


def sitting_commits_self_test(repo, case, refused):
    """sitting_commits() on a repository of its own at REPO: HEAD the
    sitting's commit, then each kind of later state, each put back."""
    environment = clean_environment(
        HOME=str(repo.parent), GIT_CONFIG_NOSYSTEM="1",
        GIT_OPTIONAL_LOCKS="0", GIT_AUTHOR_NAME="stand-in",
        GIT_AUTHOR_EMAIL="stand-in@invalid", GIT_COMMITTER_NAME="stand-in",
        GIT_COMMITTER_EMAIL="stand-in@invalid")

    def git(*words):
        return subprocess.run([GIT, "-C", str(repo), *words],
                              env=environment, stdin=subprocess.DEVNULL,
                              capture_output=True, text=True,
                              check=True).stdout.strip()

    def commit(message, files=None):
        for relative, text in (files or {}).items():
            (repo / relative).parent.mkdir(parents=True, exist_ok=True)
            (repo / relative).write_text(text, encoding="utf-8")
        git("add", "-A")
        git("commit", "-q", "--allow-empty", "-m", message)
        return git("rev-parse", "HEAD")

    def judged(sitting):
        head = git("rev-parse", "HEAD")
        return refused(sitting_commits, repo, head, sitting) or \
            sitting_commits(repo, head, sitting)

    repo.mkdir(parents=True)
    git("init", "-q", "-b", "main")
    first = commit("first", {"mvp/tests/check-capture.py": "form\n"})
    base = commit("the sitting's", {"mvp/tools/x.py": "x\n"})
    rows = [("HEAD the sitting's commit", ([], 0), judged(base))]
    later = commit("later", {"mvp/tools/evidence.py": "e\n",
                             "planning/page.md": "p\n", "NOTES.md": "n\n"})
    rows.append(("a later commit that changes the record's tool, a plan's "
                 "page, and a file at the root",
                 (["mvp/tools/evidence.py"], 2), judged(base)))
    for name, relative in (("the MVP's README", "mvp/README.md"),
                           ("a page of mvp/docs/", "mvp/docs/guide.md"),
                           ("the form", "mvp/tests/check-capture.py"),
                           ("the driver", "mvp/tools/k3-sitting.py"),
                           ("a monitor's header", "mvp/src/x.h"),
                           ("the oracle", "mvp/tests/qemu_oracle.py"),
                           ("a file of bringup/", "bringup/k3-b1/Makefile")):
        commit(name, {relative: "changed\n"})
        rows.append((f"a later commit that changes {name}",
                     f"{relative} differs from the sitting's commit",
                     judged(base)))
        git("reset", "-q", "--hard", later)
    git("mv", "mvp/tests/check-capture.py", "planning/check-capture.py")
    commit("moved")
    rows.append(("the form moved under planning/",
                 "mvp/tests/check-capture.py differs", judged(base)))
    git("reset", "-q", "--hard", later)
    (repo / "mvp" / "tests" / "check-capture.py").write_text(
        "edited\n", encoding="utf-8")
    rows.append(("the form changed and not committed",
                 "mvp/tests/check-capture.py differs", judged(base)))
    git("checkout", "-q", "--", "mvp/tests/check-capture.py")
    git("checkout", "-q", "-b", "side", first)
    commit("side", {"mvp/tools/y.py": "y\n"})
    rows.append(("a HEAD that does not descend from the sitting's commit",
                 "does not descend from it", judged(base)))
    rows.append(("a source_commit that is not a commit's name",
                 "is not a commit", judged("main")))
    case("the later-commit rule: " + "; ".join(name for name, _, _ in rows),
         [got for _, _, got in rows[:2]] == [want for _, want, _ in rows[:2]]
         and all(want in got for _, want, got in rows[2:]))


def main(argv):
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--build", type=pathlib.Path)
    parser.add_argument("--out", type=pathlib.Path)
    parser.add_argument("--board", type=pathlib.Path, metavar="CAMPAIGN")
    parser.add_argument("--title", default="MVP M0 COM260 campaign")
    parser.add_argument("--verify", type=pathlib.Path, metavar="DIR")
    parser.add_argument("--images", type=pathlib.Path, metavar="BUILD")
    parser.add_argument("--compare-images", type=pathlib.Path, nargs=2,
                        metavar=("HOST", "OTHER"))
    parser.add_argument("--compare-bundles", type=pathlib.Path, nargs=2,
                        metavar=("FIRST", "SECOND"))
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--scratch", type=pathlib.Path)
    sitting_options(parser)
    args = parser.parse_args(argv[1:])
    home = os.environ.get("HOME", "")
    try:
        if args.self_test:
            if not args.scratch:
                parser.error("--self-test needs --scratch")
            return self_test(args.scratch.resolve())
        if args.verify:
            findings = verify(args.verify)
            for finding in findings:
                print(f"finding {finding}")
            print(f"BE_MVP_EVIDENCE: {'FAIL' if findings else 'PASS'} verify "
                  f"{args.verify} files={len(bundle_files(args.verify)) + 1}")
            return 1 if findings else 0
        if args.images:
            sys.stdout.write(manifest_text(image_manifest(args.images.resolve())))
            return 0
        if args.compare_images:
            identical, lines = compare_images(*args.compare_images)
            print("\n".join(lines))
            return 0 if identical else 1
        if args.compare_bundles:
            same, lines = compare_bundles(*args.compare_bundles)
            print("\n".join(lines))
            return 0 if same else 1
        if not args.build or not args.out:
            parser.error("--build and --out are required")
        build, out = args.build.resolve(), args.out.resolve()
        if build == out or out in build.parents:
            raise Refused(f"{out} would replace {build}")
        if args.board:
            return board(args.board.resolve(), build, out, args.title, home)
        if args.sitting:
            return sitting(args, build, out, home)
        return development(build, out, home)
    except (Refused, OSError, ValueError) as error:
        print(f"BE_MVP_EVIDENCE: FAIL {error}")
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
