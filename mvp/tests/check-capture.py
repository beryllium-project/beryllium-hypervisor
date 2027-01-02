#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
"""Check one MVP serial capture against its image's expectation file.

  check-capture.py CAPTURE --expect FILE [--mode direct|kexec|uboot|card]
                   [--board BOARD.json --memory SIZE [--observed OBS.json]]
                   [--monitor riscv|cheri [--cheri-mutations]]
                   [--pins F] [--sbi-version V] [--kexec-fdt ADDR]
                   [--image BOOT_IMG | --image-bytes N [--image-md5 HEX]
                   [--image-crc32 HEX]]
                   [--toolchain gcc|clang] [--report REPORT] [--json OUT]
                   [--kernel IMAGE --dtb DTB]
                   [--typed TYPED --nonce NONCE --session SESSION]
                   [--reference REF ...] [--build-root BUILD] [--log-json OUT]
  check-capture.py --check-image TOOLCHAIN:IMG:BIN[:VARIANT] [--pins F]
                   [--kernel IMAGE] --expect FILE [--report REPORT]
  check-capture.py --self-test --expect-dir DIR ... [--pins F] --report R ...
                   --kernel IMAGE --dtb DTB
  check-capture.py --mutation-test (as --self-test)
  check-capture.py --write-fixtures OUT --expect-dir DIR ... [--report R ...]
                   [--kernel IMAGE --dtb DTB] [--image KIND=BOOT_IMG ...]

Purpose: the harness's Check stage (planning/mvp-m0-plan.md, "Scenarios and
the harness", "Markers"). The expectation is data: tools/gen-scenario.py
writes one file per image (the scenario, each negative variant, each probe
image), and this checker reads it; nothing here names a scenario's lines.
Trust: it reads the capture once (S1 H26), splits it into hart 0's monitor
stream and each domain's prefixed stream, and judges each stream on its
own; it executes nothing it reads. Scope: M0's captures, QEMU (direct boot
of the boot ELF under OpenSBI), Linux kexec (the rehearsal and the board
until release candidate 1; kept test-only for the retained kexec captures,
planning/mvp-m5-plan.md Q4), or U-Boot's booti (the board from a reset, and
the U-Boot rehearsal in QEMU, planning/mvp-m5-plan.md); a verdict, findings,
the probe stops, and the recorded costs.

The capture: CRs dropped. Only loader output (OpenSBI's banner, Linux up
to its kexec handoff, or the firmware and U-Boot up to `Starting kernel
...`) precedes the first marker line; from there every non-blank line is a
marker line that starts with its tag (BE_MVP_SHIM:, BE_K3_B3:, BE_R3:,
BE_MVP:, or a domain's prefix), holds no other tag, and is printable ASCII;
a domain line's text is at most 256 bytes and mixes no second line (no
MVPINIT or kernel timestamp after its start); the last line is whole.

  direct  exactly one `Boot HART ID` and `Runtime SBI Version` in the
          banner; --sbi-version, when given, must match
  kexec   Linux's handoff, each line once and in order: `kexec_core:
          Starting new kernel`, `Will call new kernel at L from hart id H`,
          `FDT image at F`, `Bye...`; F the loader's (--kexec-fdt), or the
          slot after the image (--image), or an aligned slot after L below
          the windows; the SHIM line's fdt is F
  uboot   U-Boot's booti of the image (planning/mvp-m5-plan.md, "The boot
          path of release candidate 2" and "Tool changes (M5-2)"): exactly
          one U-Boot banner (`U-Boot 20yy.mm ...`, the fact uboot_banner),
          and exactly one SPL banner (`U-Boot SPL 20yy.mm ...`) without an
          OpenSBI banner (the board, whose OpenSBI prints none), at most
          one with one (QEMU); then, after the last autoboot line
          (`Autoboot in N seconds`, the BSP's, or `Hit any key to stop
          autoboot`, before which the BSP's U-Boot loads env_k3.txt with a
          `bytes read` line of its own), each of these once and in order,
          a leading three-decimal `[ nnn.nnn] ` stamp (the BSP's U-Boot
          lines; never Linux's six) stripped and the line stripped:
            N bytes read in T ms ...            be_ld's load; N the
                                                image's size (--image or
                                                --image-bytes)
            md5 for 140000000 ... X ==> D       be_ld's digest, one line of
              (or crc32 for 140000000 ...       either form, of the N bytes
              X ==> C)                          from the load address (Q2),
                                                X their last byte's: D the
                                                image's MD5, 32 digits
                                                (--image or --image-md5),
                                                or C its CRC-32, 8 (--image
                                                or --image-crc32)
            Moving Image from 0x140000000 to 0x108000000, end=E0
                                                booti's move to L, E0 = L+N
            ## Flattened Device Tree blob at A
            Booting using the fdt blob at 0xA
            Loading Device Tree to F, end E ... OK   (the board), or
            Using Device Tree in place at F, end E   (QEMU; F = A)
            Starting kernel ...
          the addresses lower-case hex as U-Boot prints them; then only
          blank lines and the BSP's `fail to get alias node efuse_power`
          and `Removing MTD device #0 (nor0) with use count 1` up to the
          first marker; the SHIM line's fdt is F, U-Boot's relocated
          control device tree, and [F, E] (E U-Boot's last byte) lies
          outside every MVP extent (the layout rule: the core,
          the pool, the hart region, the MVP region, the staging region
          with the kexec FDT slot after it, both windows, and the shared
          pages); no kexec FDT applies. The digest line is either form,
          wherever the capture was made: the board's be_ld types md5sum,
          since this BSP's crc32 prints nothing (its usage is upstream's,
          but no line comes; the characterization of 2026-10-30), and the
          QEMU rehearsal's types crc32, since upstream's
          qemu-riscv64_smode_defconfig has no md5sum; --image gives both
          digests. Without the image's size or digest the lines are
          required and recorded, not compared. The facts:
          launcher_mode=uboot, uboot_banner, spl_banner (or none),
          uboot_watchdog (U-Boot's `WDT:` line, when it prints one),
          load_bytes, load_digest_kind (md5 or crc32) and load_digest (its
          hexadecimal digits), moving_from, moving_to, moving_end,
          fdt_blob, fdt_loaded (F), fdt_end (E), fdt_in_place (true or
          false). With an OpenSBI banner (QEMU) the banner is direct's, and
          so is the boot hart; without (the board) the boot hart is 0: a
          start-rule line, or a SHIM line naming another hart, is a finding
          (the board tools' stop condition 6), never a refusal
  card    a boot of the board from a card under the project's firmware
          (M11-B; planning/mvp-m11-board-addendum.md, B-8), asked for and
          never inferred: --board (the gate's board.json of the image),
          --memory (U-Boot's DRAM size in the sitting's boot from the NOR),
          --image, and in the second sitting --observed (the first's
          facts). In order: the boot ROM's lines (before the SPL banner,
          NULs dropped, spaces collapsed), none a boot from the NOR's; one
          SPL banner, with no environment loaded by the SPL; one firmware
          banner, its fields (CARD_FIELDS) once each and in order, the
          build's board.json's, B-6's thresholds met, the root OpenSBI
          domain's regions board.json's, each hart assigned to one OpenSBI
          domain (the root alone with the boundary off; the parked harts
          to one of their own with it on), in the second sitting its heap
          line of the firmware's form, its total the board description's
          firmware.heap, its free heap at least firmware.heap_free_min
          (mvp/k3/platform.json, read by its path), any other line to
          U-Boot's banner recorded (a line of U-Boot's stamp alone is none),
          and a line of the firmware's failure form (CARD_FAILURE) after its
          version line a finding of the sitting's stop, the record's first;
          one U-Boot banner, then once each and in order its DRAM line
          (--memory), `Loading Environment from MMC... ` ending in `OK`
          (on that line, or alone on a later one before the product
          name's: the card's driver prints while the load initialises the
          card), the product name (board.json's), the training record's
          save, the no-device line, the power chip's line (its flag not
          the download mode's), the no-partition line, and the autoboot
          line; U-Boot's `WDT:` line, where it prints one, recorded
          (uboot_watchdog), as uboot's, and judged by no rule; none of
          CARD_REFUSED's lines; the load as uboot's, `fail
          to get alias node efuse_power` alone after `Starting kernel
          ...`; the commit records of board.json's harts, in its order;
          and with the boundary on, their values by
          tests/check-boundary.py's judge_board(), with board.json's
          tables and partition authority (files under --build-root, each
          by its SHA-256). --observed, required in the second sitting,
          holds the banner's hardware facts and other lines, and the
          memory to the first sitting's, and the ROM's lines to hold the
          first sitting's, in their order: each other ROM line among them
          is a note, not a finding, since a card of another model may
          make the ROM print more (a card's identity, a retry); a boot
          from the NOR, no ROM line, and a line of the first sitting's
          missing or out of its order are findings. A finding names
          its stop (CARD_STOPS; else the sitting's, B5 or B6), and the
          earliest stage that the boot did not reach names its own: the
          boot ROM's lines a boot from the NOR's, or no SPL banner (B4);
          then no firmware banner, then no U-Boot banner (the sitting's);
          a later stage's line that is absent names none, and a line of
          U-Boot's names its own only where U-Boot went on past its place
          (a later line of its list, or its autoboot line, after its
          banner). result.json
          adds observed, card (the banner as printed, the notes, the
          boundary's line, and the stops, a list, that stage's first and
          then the others by number, as the last line's stops= has them,
          and board, a list, each finding of the board, the card, or the
          chain: of the card's rules, of U-Boot's load, and of the
          firmware's and M-mode's records, every other finding being of
          the monitor's or a guest's lines; and absent, a list, the
          findings of board's that a run that never ended shows where no
          record follows the monitor's last line: that one, and the
          boundary's judgement that no hart committed, which says it
          again, and no other), and inputs. Any finding is a FAIL and exit
          status 1: a caller decides by the exit status, and names the
          stop from card.stops; exit 2 is an input refused, named on
          standard error, with no result.json. No capture is a refusal:
          the banner's boot hart is board.json's control hart, and a start
          rule is a finding

The shim (Plan revision M0-A.2): a boot hart B other than 0 prints
`BE_MVP_SHIM: boot_hart=0x<B> starting hart 0` first, and B is the
banner's boot hart (direct, and uboot in QEMU) or the handoff's hart
(kexec); hart 0 then prints exactly one SHIM line (the expectation's first
line). BE_MVP:02 prints `started=<B>` (decimal) with B's status 0 and every
other hart's 1, or `started=none` with every status 1 when there is no
rule line; the shim-rule variant prints its declared rule line and
`started=none`. The shim's `BE_MVP_SHIM: FAIL hart 0 not started` line
after the rule line (the variant's start rule could not start hart 0,
mvp/README.md, item 137) is a finding of its own and a fail marker.

Verdicts: PASS, the capture shows its expectation; REFUSED, the precondition
M0-A.2 declares failed (the boot hart is a domain hart of the run, which
BE_MVP:02 names as `started=<B>` with B STARTED, then exactly `BE_MVP:FAIL
firmware`); STOP, a probe value fired a stop condition the plan names;
UNMET, a remap run that shows its expectation but for a guest that made no
access before the first change (planning/mvp-m16-design.md, 4.10), never
PASS; FAIL, anything else. Exit status: PASS 0, FAIL 1, REFUSED 3, STOP 4,
UNMET 5.

Monitor stream: the expectation's control lines in order, each matching its
regular expression; per domain, BE_MVP:09, :10, :11, and :12 in that order,
the two domains' chains in either hart order (the plan's "either hart
order"); then :13 and :14, after which no line of any stream may follow.
Probe images: one fixed sequence with the probe lines in place.

Pass (the scenario, sbi-time, shim-rule): each VS domain's stream holds the
required lines in order with its own guest ID, every MVPINIT line once (the
STEP line once per step, t_ms rising), no other MVPINIT line, the memory
within its window, and no rejected substring (panic excepted in the command
line); its lines lie between its own :10 and :12, and its :11 follows its
first line. Current counters include `ipi=0` and an uncharged bounded
`tick`; historical expectations retain `ipi=1`. Other counters are those
the expectation fixes (srst=1, time=0 or above 0 for sbi-time, ...) and
ranges (exits, ring_peak, at most half the outbound ring: stop condition
3); current exits = sbi, plus denials where the scenario has them;
historical sums retain IPI. sbi =
base + time + dbcn_write + dbcn_read + dbcn_byte + srst + refused; lines =
the domain's printed lines; entered = its :10 ticks; ticks between entered
and the budget. From :13: records = every record-drained line (each domain's
lines, :09-:12); idle_ticks at most ticks; ticks at most the budget and at
least each domain's; overlap_ticks = the intersection of the two domains'
entered-to-shutdown intervals, at least half the shorter (Q5); and at
least K alternations between the VS domains' lines (Q5). Current tick and
wake counts are bounded by their observed intervals; tick-probe latency is
recorded but not a pass rule. With hart 0's
round-robin drain (Plan revision M0-C.2), two domains that produce lines at
once alternate on the console at least once per wake in which both rings
hold a record; a console-bound hart 0 lowers the wakes, not the alternation
within a wake. :09's hedeleg is a WARL reading of 0xb15d holding 0xb10c;
:04 and :06 carry the pinned kernel_bytes and image_size. beryllium-cheri:
--monitor cheri judges the CHERI-aware monitor (planning/cheri-platform.md),
whose :09 hedeleg is a WARL reading of 0x1000b15d holding 0x1000b10c (cause
28, CHERI v0.9.3's CHERI fault, too); --monitor riscv, the default, the
RISC-V monitor. An expectation of the CHERI-aware monitor's may state the
hedeleg its image arms (cheri-fault-hs's, 0xb15d holding 0xb10c), which
:09 is then a WARL reading of, and the lines its faulting domain ends with,
the domain its DETAIL names (cheri_findings(): cheri-fault-hs's trace line
0; cap-store's module's lines before its tagged store). With
--cheri-mutations, a passing capture of the
CHERI-aware monitor's is also mutated by the CHERI enforcement rules'
mutations that apply to its image (planning/cheri-enforcement-plan.md,
section 6; cheri_mutations()), each judged as the capture was and each
to be rejected for its own reason; one that is not fails the run.

Fail (the variants): the first BE_MVP:FAIL has the declared class; the
monitor lines before it follow the pass order and include every line of the
declared `after` group, and no line of a later group unless that group is
BE_MVP:07 or :10 (after the publication or the entries the run's timing
decides where a failure lands); then its DETAIL line in the class's form
(none for boot, gstage, payload, firmware; henvcfg for sstc; ticks for
run-timeout; the start form for hart-start; the exit form for a domain's
exit classes, naming the binding's domain and hart, a domain that entered,
and a cause that fits); then at most BE_MVP:SRST_RETURNED. Domain lines may
appear only after their own :10. The
ring-full fallback (Plan revision M0-A.3, as implemented): both :10, then
only `BE_MVP:FAIL ring` and DETAIL lines of domain harts, at most one of
each per domain, at least one whole DETAIL, no domain line and no :11-:14;
the last line may be cut short by the other hart's shutdown.

Probe stops (the plan's probe table, applied only as the stops it names):
a hart other than the start rule's not STOPPED; htval not GPA >> 2; an IPI
not delivered; a stale read with fences; B's value not read under a
distinct VMID. probe-console-input (M7-5; planning/mvp-m7-plan.md, D-12):
its lines of received bytes (`BE_MVP:PROBE console-input bytes=N hex=H`)
are taken out of hart 0's order, each between its window's line and its
counts' line, bytes= the count so far, 64 bytes on every line but the
last; total= the bytes' count, sha256= the first 16 hex digits of their
SHA-256, nonzero_polls at most polls, and max_per_poll at most 256; in
direct mode (QEMU, where nothing is typed) total=0 and errors=0. Its
values are recorded as the other probes' are; the board's judgement of
them is tools/k3-input-characterize.sh's.

M1's schema-v2 expectations (planning/mvp-m1-plan.md, "Scenarios and the
harness" and "Markers", with Plan revision M1-A) add: each domain's own
required lines, with the roles' placeholders; BE_MVP:03 CHANNEL_CHECKED
and :05 CHANNEL_CLEARED in their places; hart 0's BE_MVP:DENY lines, taken
out of the monitor order, each between its domain's :10 and :12; the
denial log against the guests' reports, rules 1 to 4 verbatim: for each
domain its DENY lines D, its MVPINIT 08 lines R, and its expected denials
E, n = m = k, Di's seq i and Di before Ri, gpa equal across Di, Ri, and Ei,
htval = Ei's GPA >> 2 as 64-bit values, stval = va, sepc = pc, cause and
injected 20/1, 21/5, or 23/7 for a fetch, load, or store, kind as the
sealed record gives it, htinst zero or the transformed form of the init's
instruction (HTINST), signo=11 code=2 observed=1 and, for the store,
unchanged=1, and one Direct-mode vstvec per domain; the writer's and the
reader's MVPINIT 07 digests equal with match=1; current exits = sbi +
denials (historical captures retain their IPI sum); and the authority
report (--report, required): the expectation's
SHA-256 and configuration identity, its grants each with a rule, its
declared flows, every check A1-A8 pass, each :03 GSTAGE_BUILT_REWALKED line
its window grant's GPA, HPA, and size, and CHANNEL_CHECKED the channel's
GPA, HPA, size, endpoints, both leaves from the derived flags, and the
configuration identity. A declared failure may name its DETAIL lines (one
must match) and line prefixes that no line may start with (absent). Only
hart 0's lines are terminal: a domain line is never one, whatever it
holds.

M2's schema-v3 expectations (planning/mvp-m2-plan.md, "Scenarios and the
harness", "Markers") add, with M1's rules unchanged: BE_MVP:03
PAGE_CHECKED, :05 PAGE_CLEARED and SECRET_PLACED, and :06 MEASURED in
their places, each against the report (the page's GPA, HPA, size, kind,
ends, leaves, and identity, as CHANNEL_CHECKED's); hart 0's BE_MVP:MGMT
lines, taken out of hart 0's order as DENY lines are, against the
guests' MVPINIT 10 MGMT calls (a burst line standing for its count) and
the declared requests, in order per domain, seq i the i-th call of pause
or terminate, each before its call's report and between its domain's :10
and its first :12 (its shutdown, or the transition that ended its guest),
a delivered one after its target's DOMAIN_PAUSED or DOMAIN_TERMINATED,
which names its requester; another FID answered -2 on its hart, with no
line; each MVPINIT 09 REQUEST and RESPONSE digest the checker's own
HMAC-SHA-256 (hmac, hashlib; the key the secret, the message the request's
number as 8 little-endian bytes and its message zero-padded to 64 bytes),
equal on both sides per request, the unanswered one only on the
requester's, timeout=1, after the report of its pause call; the
measurement recomputed from the build outputs (--kernel and --dtb, the
measured domain's kernel and DTB, then its secret page, the secret
zero-padded to the page, then the report's configuration identity) equal
to MEASURED's sha256= and bytes= and to the measured domain's
DOMAIN_TERMINATED's sha256=, and, for wrong-measurement, its DETAIL's
computed=, its expected= the variant's value, one bit from it; a paused
domain's DOMAIN_TERMINATED with DOMAIN_PAUSED's exits; the declared order
(DOMAIN_PAUSED, DOMAIN_TERMINATED, the host's DOMAIN_SHUTDOWN,
RUN_COMPLETE, each once); sbi the sum of sbi_terms, the printed ones and
mgmt, hart 0's requests, sbi_derived's exact count; refused exact; a
terminated domain's end, its DOMAIN_TERMINATED, in the run's intervals;
each request a drained record. A failure whose domains ran (no-grant-check)
shows its required lines once each before the FAIL, its run-timeout
DETAIL's ticks at least its budget, and, for each domain in
prefix_domains, which another's request ended, a prefix of its lines,
denials, and requests, with the server answering only a first run of the
requests.

Plan revision M2-A (planning/mvp-m2-plan.md, M2-A.1) adds one rule, the
current tick probe's or historical IPI probe's SPV: the line shows spv=1,
or,
only where the expectation is a v3 one with the management extension
(mgmt; its probe template carries spv=<S>, which this rule resolves),
spv=0 with its received= inside a management wait of its own hart,
[ticks, ticks + service] of a BE_MVP:MGMT line naming that hart, both
ticks since the barrier as the monitor prints them: a hart that waits in
HS for hart 0's MGMT_RESULT serves a PING it finds meanwhile (Q14), and
its PONG shows SPV 0. In restart's form, whose lines name the
requester's run, the wait is one of the hart's first run, as the probe
that this rule reads is (a later run's probe is its run's). Such a probe
is recorded among the costs (g<d>_ping_in_mgmt_wait=1, and
g<d>_ping_mgmt_seq, the seq of the request whose wait holds it).

M7-4's images with console input (planning/mvp-m7-plan.md, D-3, D-4,
D-11; an expectation with a console_input section, written from the
variant's session by tools/gen-scenario.py) add: BE_MVP:15 INPUT_ARMED
with the declared grants and prefix=0x7e, then BE_MVP:16 FOCUS none,
after :07 in hart 0's order, and :18 before :13; each BE_MVP:16 FOCUS g<d>
and BE_MVP:17 INPUT_DROP line taken out of that order, the focus lines the
session's focus steps in order, one :17 line per reason and only for the
reasons the session provokes (before-armed allowed), and no second FOCUS
none; and :18 reconciled with the run's keys (--typed,
tests/session-typist.py's typed.txt), nonce (--nonce), and session file
(--session, the expectation's by SHA-256): typed.txt's keys each step's
bytes with NONCE the nonce, in the steps' order; read the keys typed, at
least delivered plus dropped; each domain's delivered count and the first
16 hex digits of its SHA-256 those of the bytes src/mvp-input.c's table
(D-3, input_model()) routes to it from the keys, after the first poll's
before-armed discards, and an ungranted domain's none; the drops the
table's; the nonce on its focused domain's lines in each focus period
whose steps type it and on no other line; each channel read's text the
text last written; a v3 scenario's secret, raw or in hex, nowhere in the
capture; each shell's lines with the run's nonce in place of <nonce>; sbi
less its printed terms within the range of dbcn_input, the served reads,
which the guest's polling paces; and no blank line among the markers. Any
other image shows no :15 to :18 line. The hostile guest's image (D-4; its
expectation's forged lines) admits each look-alike once as a line of the
domain that printed it, behind that domain's prefix, the word forged on no
other domain's line and none of hart 0's, and no blank line among the
markers.

M9's log (planning/mvp-m9-plan.md, D-4; mvp/docs/log-profile.md): an
expectation that carries the generator's log data (its "log" section,
tools/gen-scenario.py's apply_log(): the sequence, run class, R2 state,
count, header, records, ranges, registers, launch constants, terminal
line, and lines, which must be what the image's reference implies, field
by field) has its BE_MVP:19 and :20 lines and its :06 LAUNCH lines taken
out of hart 0's order and judged by tests/log_module.py's judge(): from
hart 0's
unprefixed stream alone, the page rebuilt and refused if it does not
rebuild, the registers replayed (unprotected), every digest recomputed
(the monitor's ranges from the boot image, --image or the build's; each
domain's kernel and device tree from the build input the reference names
under --build-root, default build/mvp; the core identity, the console
grants, and the report's identities from the generator's canonical
inputs), every field compared with the image's reference manifest
(--reference, default BUILD/references/TOOLCHAIN/IMAGE.json; a remap test
row gives one for each run class of its ends, and its run's is used), the
global order and the run class's prefix held, DOMAIN_TERMINATED's digest the
domain's launch register, and stream 0 a self-report whose difference is
the finding `self-report differs: OBJECT` (self-report-flip's one finding,
which its run declares). The report gains the BE_MVP_LOG lines and the
record its log; the rebuilt log (log.json) is written in the run record,
beside --json's result.json as log.json (STEM.result.json, STEM.log.json),
or to --log-json. The pinned
M2 measurement of the retained fixtures serves no such capture. The
self-test and mutations judge retained M9 fixtures against the pinned
pre-M11 era set, and exercise recomputation on synthetic stand-ins whose
whole log surface comes from the current reference; M7's stay against
the expectations of their time (tests/fixtures/pre-m9/). The self-test
also adds the log module's own cases.

M11-7's boundary-on runs (planning/mvp-m11-plan.md, D-6, D-10, D-12; step
1, the VS-domain harts confined; M11-8's step 2, the control hart too): an
expectation with a "boundary" section (tools/gen-scenario.py's) has
BE_MVP:02 in its on form, `hsm=H ipi=I boundary=B status=1:S,2:S
started=none identity=<64 hex or none>`, both statuses 1, and a boot on
hart 0 (the tree restricts the cold boot to it): a refusal is never
declared, so one is a FAIL. A hart-start DETAIL has no status field, and
the boundary class's DETAIL is `boundary=B word=W error=E`, `boundary=1
expected=<64 hex>`, or, for the control hart's refused confine (M11-8),
`boundary=1 confine=E`. Where the section says
the tree holds a digest ("record"), the firmware's banner (where the
capture shows one) has exactly one `Domain commit digest : <64 hex>`
line, and M-mode's commit records (the firmware's patch 0008) follow the
monitor's last line and end the capture: for harts 0 to 7 in order, each
one's counts line, and for a committed hart its menvcfg and mseccfg, pmpcfg,
pmpaddr0, and pmpaddr8 lines. A record line anywhere else, or in a run
whose tree holds no digest, or any of these lines in a boundary-off run,
is a finding. The values are tests/check-boundary.py's to judge.
current_log_standin() renders a current stand-in in that form when the
expectation declares it.

--check-image runs tests/check-image.py's boot-image rules (B3's header and
descriptor, the shim, the ranges, the payload, the DTBs and kernel against
their pins) on a board image before any loader sees it, by the image's
expectation (--expect): its shim is a boundary-on one exactly when the
expectation declares the boundary (M11-7), and a te-poc or anchor image
(or a variant's) is checked against its scenario, given as its v2 or v3
expectation and the authority report it names (--report). --self-test and
--mutation-test run on the fixtures in tests/fixtures/ (real QEMU captures,
CRs removed) and B7's recorded COM260 kexec handoff; every seeded and named
mutation of a passing capture must be rejected for its own reason. Each
fixture is judged against the guest pins its capture was made with: M0's
twelve against M0's (tests/fixtures/m0-guest-pins.txt, guest/pins.txt at
the M0 result), M1's five against M1's (m1-guest-pins.txt, at the M1
result), M2's, M5's, and M6's against M2's (m2-guest-pins.txt, at the M2
result, the same bytes through M7-3, before M7-2's userland changed the
kernel), and M7's, M7-4's, and M9's against M7's (m7-guest-pins.txt,
guest/pins.txt at 4e0daa11, before item 130 changed the guest,
with that time's two-guests session file, m7-guest/two-guests-shell.json);
the current stand-ins against --pins; each expectation with the --report
its SHA-256 names, and anchor's with its --kernel and --dtb, but for an
anchor capture without a log made with M2's or M7's pins, whose kernel is
not retained: its measurement is the one its pinned expectation records
(measurement_hex), the generator's over the build outputs of its time.
Each fixture is also judged against the expectations its image was built
with: M1's and M2's against te-poc's and anchor's at 366c8af4
(tests/fixtures/pre-m6/); M0's, M5's, and M6's against every scenario's
at ae3e9537 (tests/fixtures/pre-m7/), before M7 raised the SBI
implementation version every guest prints (planning/mvp-m7-plan.md,
D-10); and M7's twelve against the current ones (--expect-dir), as are
M7-4's: the hostile guest's capture and each console variant's typed
session (a hart-0 boot) with its keys (NAME.typed.txt), its nonce
(NAME.nonce.txt), and its scenario's session file. The
self-test also holds the first COM260 scenario run's capture (CRs removed),
which stopped the board campaign (stop condition 6, Plan revision M0-C):
hart 0's drain-batched order, which the alternation floor alone rejects;
the first M1 board campaign's no-inject capture (CRs removed), which
stopped that campaign (stop condition 6, Plan revision M1-B): both domain
harts' own FAIL and DETAIL lines among hart 0's drain, rejected for
exactly those lines and the guest lines after the first FAIL; and the
first M2 board campaign's anchor capture (CRs removed), which stopped
that campaign (stop condition 6, Plan revision M2-A): hart 2's PONG
answered with spv=0 inside its first management wait, which the rule
above admits, so it passes, with the probe among its costs; moved out of
that wait, or without that request's line, it fails.
M15-3d: where the build makes io-service's expectations (--expect-dir,
with its --report), the self-test and the mutations also judge its run
(tests/fixtures/qemu-io-service-gcc-m15.log, GCC on k3-like under the
platform declaration, made with the guest that had the I/O roles' actors
and not yet the raw NVMe test driver), its log rendered for the
current image: it passes, and each of its rules' smallest edits fails for
its own finding (a v4 report's checks and units, the guests' I/O lines);
a readback of the unit's in a DETAIL line is admitted in its run alone.
M16's remap (planning/mvp-m16-design.md, 4.4 to 4.8; a v5 expectation's
protocol): hart 0's BE_MVP:21 REQUEST, RECORD, and RIGHTS lines and its
DENY lines leave its order, each judged against the protocol
(remap_findings()): the requests numbered from 1, each the protocol's
next step, a change's first not before its tick, each answered by its
RECORD (its state's root's hgatp, waited within the bound) before the
next, and each RECORD followed by its VS domain's RIGHTS; in a passing
run all of them, before :14, each VS domain's last RIGHTS before its
stop line; and each DENY line's kind the state's that its VS domain's
last RIGHTS set. Its DETAIL forms (the boot's states check, a refused
request, a refused record, and the bound) are admitted for their
classes in its runs alone; a met guest's round lines, in its own image,
pair one to one with its round templates, between its map and end lines.
Nothing of remap's numbers is in the rules: the self-test judges two
synthetic protocols. A remap test row's expectation (4.11) alone holds a
mark, remap_test (test_mark()): the row's admitted ends, each guest's
admitted kinds of end, and the capture findings that the row names. Its
run is judged under the end that its console shows (test_entry()); its
guests' lines after their first round's, and an unmet guest's after its
map line (4.10), are held to the guest program's grammar
(remap_guest_findings()); RESULT fail is admitted on one line alone, a
limit's tail's, where the run admits that end.
M18's restart (planning/mvp-m18-design.md, 4.4 and 4.8): a restarted VS
domain's runs, its MGMT and DOMAIN_RESTARTED lines out of the walk, each
restart's totals the run that ended (restart_findings()), each run's
denials its own (restart_denial_findings()), its shutdown's totals its
last run's, and the overlap floor over each VS domain's boot from its
first entry. Where the build makes restart's expectations, the self-test
and the mutations also judge its run (tests/fixtures/
qemu-restart-gcc-m18.log, GCC on k3-like, VS domain 1 restarted twice by
its own reboots), its log rendered for the current image and each
DOMAIN_RESTARTED's sha256= its VS domain's launch register: it passes,
its last runs overlapping for less than half the shorter of them, so by
the floor over the boots; so does it with VS domain 0's first run's PONG
answered in HS inside its first request's wait; and each of its rules'
smallest edits fails for its own finding, among them a first run's PONG
answered in HS outside every wait of that hart's first run.
Item 191's test rows (mvp/README.md; tests/check-mgmt.py): a row's
expectation alone holds a mark, mgmt_test (mgmt_mark()): its row, its
image, of anchor's scenario, and its switches. Under it each guest's
lines past its init's second are restart's roles' (guest/mvp-io.c), each
held to its form alone; hart 0's management lines are held to the row's
templates, not to the guests' reports, which the roles do not print; and
the roles keep no channel. The calls and the crossing are the row's
judge's (tests/check-mgmt.py judge).

The uboot fixtures: until the characterization (M5-6a) and the rehearsal
(M5-3) record a boot from the Beryllium partition, U-Boot's lines are a
fixed template (uboot_form): the board's after B6's recorded U-Boot run
(bringup/k3-b6/results/20261008-com260-uboot/), with the env_k3.txt lines
B3's runs recorded (bringup/k3-b3/results/20261006-com260/) and be_ld's
load and md5sum's line (the form this BSP's md5sum printed in the
characterization of 2026-10-30) in place of loady's YMODEM lines; QEMU's
after B3's QEMU run of the pinned upstream v2022.10 (the control device
tree in place at 0xff73a250 under 8 GiB), with its crc32 line, behind the
capture's own OpenSBI banner.
tests/fixtures/board-uboot-two-guests-gcc.log is the board form of release
candidate 1's first COM260 run (GCC two-guests, 20261029T171402Z in
mvp/results/20261029-com260-rc/, made with the current guest pins), with
its image's size and MD5 (2,584,576 bytes,
c3f201e9319ea88b8035b61231c701ec; its CRC-32 043fe676);
tests/fixtures/qemu-uboot-two-guests-clang-hart6.log is the QEMU form of
M0's hart-6 capture (M0's pins), with the Clang two-guests QEMU-only
image's size and CRC-32 (2,584,576 bytes, de60ac10; its MD5
9c454eb9a7455a5cf18bee3fdc96b836), both images as the sources at M5-2
build them. The self-test requires each to be exactly that form, so
`check-capture.py --write-fixtures OUT` (with capture-check's arguments,
tools.mk) reproduces both, which `cmp OUT/NAME.log tests/fixtures/NAME.log`
shows; it judges them and the uboot mutations, a QEMU boot from hart 3
(PASS) and from a domain hart (REFUSED), and each fixture with the other
digest form (PASS) among its cases.
--write-fixtures writes kexec-mode captures from them (M9's) for the
board-tool dry run: each board image kind's passing capture, and a refused
one; each
carries the current guest pins in BE_MVP:04 and :06 and its image's
measurement log, which the board tools judge against the image's
reference manifest under --build-root; with te-poc's expectations and its
--report, te-poc's passing capture and reader-write's and no-inject's,
which fail as declared; with anchor's, its --report, --kernel, and --dtb,
anchor's passing capture and wrong-measurement's and no-grant-check's,
which fail as declared. It also writes the two uboot fixtures
and, for each kind given as --image KIND=BOOT_IMG, the kind's uboot form
(uboot-KIND.console.log, CRLF) with that image's size and MD5, which
passes in uboot mode as its kexec capture does, but for the refused kind,
which fails there (a board boot is a hart-0 boot).
"""

import argparse
import hashlib
import hmac
import importlib.util
import json
import pathlib
import random
import re
import sys
import zlib

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
MVP_DIR = HERE.parent
LAYOUT_H = MVP_DIR / "src" / "mvp-layout.h"
# The board's description: the heap that its trees with OpenSBI domains
# give the firmware, and the floor on the free heap that the banner prints.
K3_PLATFORM = MVP_DIR / "k3" / "platform.json"
# beryllium-cheri: the monitor's header, for its console line's length.
MVP_H = MVP_DIR / "src" / "mvp.h"
DEFAULT_PINS = MVP_DIR / "guest" / "pins.txt"
FIXTURES = HERE / "fixtures"
# B7's recorded COM260 kexec handoff (accepted at 7b6b846b): its first
# eleven lines are Fedora's handoff, which the kexec fixtures reuse.
B7_HANDOFF = MVP_DIR.parent / "bringup" / "k3-b7" / "results" / \
    "20261008-com260" / "20261008T200212Z" / "handoff-excerpt.log"
B7_HANDOFF_SHA256 = \
    "b6e3bdc081ed9eb43cce2ca2b1690b86924374195aee0761f8ab0e4258d2ba13"


def layout_constants(path=LAYOUT_H):
    """Every BE_MVP_* literal of mvp-layout.h."""
    text = pathlib.Path(path).read_text(encoding="utf-8")
    return {name: int(value, 0) for name, value in re.findall(
        r"^#define\s+BE_MVP_(\w+)\s+BE_MVP_C\((0x[0-9a-fA-F]+|\d+)\)",
        text, re.M)}


LAYOUT = layout_constants()


def without_restart(text):
    """M18: TEXT as an image without restart's define reads it, each
    #if defined(BE_MVP_RESTART) block's first branch dropped (an #else
    kept), so that restart's own definitions are not a second one."""
    out, stack = [], []
    for line in text.splitlines(keepends=True):
        word = line.strip()
        if word.startswith("#if"):
            stack.append([False] if word == "#if defined(BE_MVP_RESTART)"
                         else None)
            if stack[-1] is not None:
                continue
        elif word.startswith("#else") and stack and stack[-1] is not None:
            stack[-1][0] = True
            continue
        elif word.startswith("#endif") and stack.pop() is not None:
            continue
        if all(entry is None or entry[0] for entry in stack):
            out.append(line)
    return "".join(out)


def header_constant(name, path=MVP_H):
    """beryllium-cheri: BE_MVP_<name>, an unsigned literal #define of
    src/mvp.h; its absence, or a second definition, is an error. M18:
    read as an image without restart's define reads it."""
    found = re.findall(
        rf"^#define\s+BE_MVP_{name}\s+(0x[0-9a-fA-F]+|\d+)U?\s*$",
        without_restart(pathlib.Path(path).read_text(encoding="utf-8")),
        re.M)
    if len(found) != 1:
        raise SystemExit(f"{path}: BE_MVP_{name} is not one literal #define")
    return int(found[0], 0)


STAGING = LAYOUT["STAGING_HPA"]
# The kexec era's FDT slot after the staged image (test-only, for the
# retained kexec records; the layout no longer names it since M6, Q3),
# and that era's boot image budget, which bounds the slot (the layout's
# BE_MVP_BOOT_IMAGE_MAX grew after it, for the CHERI guest).
KEXEC_FDT_ALIGN = 0x200000
KEXEC_FDT_MAX = 0x200000
KEXEC_IMAGE_MAX = 0x400000
FDT_ALIGN = KEXEC_FDT_ALIGN
WINDOWS = (LAYOUT["G0_HPA"], LAYOUT["G1_HPA"])
RING_PEAK_BUDGET = LAYOUT["RING_PEAK_BUDGET"]
LINE_BYTES_MAX = 256
HEX = r"0x(?:0|[1-9a-f][0-9a-f]{0,15})"
DEC = r"(?:0|[1-9][0-9]*)"
SIGNED = rf"-?{DEC}"
STAMP = re.compile(r"\[ *[0-9]+\.[0-9]{6}\]")
RULE_TAG = "BE_MVP_SHIM: "
SHIM_TAG = "BE_K3_B3: "
MONITOR_TAGS = (RULE_TAG, SHIM_TAG, "BE_R3:", "BE_MVP:")
RULE = re.compile(r"BE_MVP_SHIM: boot_hart=0x([1-9a-f][0-9a-f]{0,15}) "
                  r"starting hart 0")
# The shim-rule variant's start rule could not start hart 0 (mvp/README.md,
# item 137): the shim says so after its rule line and requests shutdown.
SHIM_FAIL = "BE_MVP_SHIM: FAIL hart 0 not started"
SHIM_LINE = re.compile(r"BE_K3_B3: SHIM hart=0x([0-9a-f]{16}) "
                       r"shim=0x([0-9a-f]{16}) fdt=0x([0-9a-f]{16}) "
                       r"dest=0x([0-9a-f]{16}) bytes=0x([0-9a-f]{16})")
BOOT_HART = re.compile(r"Boot HART ID\s*:\s*([0-9]+)$")
SBI_VERSION = re.compile(r"Runtime SBI Version\s*:\s*([0-9.]+)$")
HANDOFF = (("start", re.compile(r"kexec_core: Starting new kernel")),
           ("call", re.compile(r"Will call new kernel at ([0-9a-f]+) from "
                               r"hart id ([0-9a-f]+)")),
           ("fdt", re.compile(r"FDT image at ([0-9a-f]+)")),
           ("bye", re.compile(r"Bye\.\.\.")))
# U-Boot's boot of the image (planning/mvp-m5-plan.md, "The boot path of
# release candidate 2"): be_ld loads it at the literal 0x1_4000_0000 (Q2)
# and prints its digest, and be_go's booti moves it to L; each line as
# U-Boot 2022.10 prints it (fs/fs.c; common/hash.c's hash_show for crc32,
# whose `NAME for START ... END ==> DIGEST` form this BSP's md5sum printed
# in the characterization of 2026-10-30; cmd/booti.c, boot/image-fdt.c,
# arch/riscv/lib/bootm.c), after the BSP's stamp. The digest line is
# md5sum's on the board (this BSP's crc32 prints nothing) and crc32's in
# QEMU (upstream's qemu-riscv64_smode_defconfig has no md5sum): one line of
# either form, with its kind's number of hexadecimal digits.
UBOOT_LOAD = 0x140000000
UBOOT_STAMP = re.compile(r"^\[ *[0-9]+\.[0-9]{3}\] ?")
UBOOT_DIGEST_DIGITS = {"md5": 32, "crc32": 8}
UBOOT_LINES = (
    ("bytes read", re.compile(r"([0-9]+) bytes read in [0-9]+ ms"
                              r"(?: \(.*\))?")),
    ("digest", re.compile(r"(md5|crc32) for ([0-9a-f]+) \.\.\. ([0-9a-f]+) "
                          r"==> ([0-9a-f]{32}|[0-9a-f]{8})")),
    ("Moving Image", re.compile(r"Moving Image from 0x([0-9a-f]+) to "
                                r"0x([0-9a-f]+), end=([0-9a-f]+)")),
    ("Flattened Device Tree", re.compile(r"## Flattened Device Tree blob "
                                         r"at ([0-9a-f]+)")),
    ("Booting using", re.compile(r"Booting using the fdt blob at "
                                 r"0x([0-9a-f]+)")),
    ("Device Tree", re.compile(
        r"Loading Device Tree to ([0-9a-f]{16}), end ([0-9a-f]{16}) "
        r"\.\.\. OK|Using Device Tree in place at ([0-9a-f]{16}), end "
        r"([0-9a-f]{16})")),
    ("Starting kernel", re.compile(r"Starting kernel \.\.\.")))
UBOOT_BANNER = re.compile(r"U-Boot [0-9]{4}\.[0-9]{2}\S* \(.*")
SPL_BANNER = re.compile(r"U-Boot SPL [0-9]{4}\.[0-9]{2}\S* \(.*")
UBOOT_AUTOBOOT = re.compile(r"Autoboot in [0-9]+ seconds|Hit any key to "
                            r"stop autoboot")
UBOOT_WATCHDOG = re.compile(r"WDT: +\S.*")
OPENSBI_BANNER = re.compile(r"OpenSBI v[0-9]")
# The BSP's lines U-Boot's handoff prints before the shim's.
UBOOT_NOISE = ("fail to get alias node efuse_power",
               "Removing MTD device #0 (nor0) with use count 1")
# M11-B's card mode (planning/mvp-m11-board-addendum.md, B-8). A boot ROM
# line of a boot from the NOR (the retained boots': its choice of the NOR,
# the NOR's ID, the card's failed try; the ROM has no source).
CARD_ROM_NOR = re.compile(r"bm:4|nor m:.*|.*sd f!.*")
# The firmware's banner (lib/sbi/sbi_init.c, sbi_domain.c, and sbi_hart.c
# at the firmware's pin): the version line, the art, `LABEL<pad>: VALUE`.
CARD_FIRMWARE = re.compile(r"OpenSBI v[0-9]+\.[0-9]+")
CARD_ART = re.compile(r"[ _/\\|()'.<]+")
# A line of the firmware's own failure form: lib/sbi/sbi_init.c's and
# sbi_domain.c's "FUNCTION: TEXT (error N)", and sbi_trap_error's first.
CARD_FAILURE = re.compile(r"[a-z_][a-z0-9_]*: .+ \(error -?[0-9]+\)")
# The banner's heap line (lib/sbi/sbi_init.c), each figure in whole KB.
CARD_HEAP = re.compile(r"([0-9]+) KB \(total\), ([0-9]+) KB \(reserved\), "
                       r"([0-9]+) KB \(used\), ([0-9]+) KB \(free\)")
CARD_FIELD = re.compile(r"([A-Z][A-Za-z0-9 ]*?[A-Za-z0-9]) *: ?(.*)")
CARD_DOMAIN = re.compile(r"Domain([0-9]+) (Name|Init Order|Boot HART|HARTs|"
                         r"Region[0-9]{2}|Next Address|Next Arg1|Next Mode|"
                         r"SysReset|SysSuspend)")
CARD_FIELDS = tuple(f"{group} {name}" for group, names in (
    ("Platform", ("Name", "Features", "HART Count", "HART Protection",
                  "IPI Device", "Timer Device", "Console Device",
                  "HSM Device", "PMU Device", "Reboot Device",
                  "Shutdown Device", "Suspend Device", "CPPC Device")),
    ("Firmware", ("Base", "Size", "RW Offset", "RW Size", "Heap Offset",
                  "Heap Size", "Scratch Size")),
    ("Runtime", ("SBI Version",)), ("Standard", ("SBI Extensions",)),
    ("Experimental", ("SBI Extensions",)),
    ("Boot HART", ("ID", "Domain", "Priv Version", "Base ISA",
                   "ISA Extensions", "PMP Count", "PMP Granularity",
                   "PMP Address Bits", "MHPM Info", "Debug Triggers",
                   "MIDELEG", "MEDELEG"))) for name in names)
# Printed only where the tree holds a digest, or the hart has Smrnmi.
CARD_OPTIONAL = ("Domain commit digest", "Boot HART Smrnmi Init")
# The hardware's facts in the banner, as mvp/k3/observed.json keys them.
CARD_HARDWARE = {name.lower().replace(" ", "_"): f"Boot HART {name}"
                 for name in ("Priv Version", "Base ISA", "ISA Extensions",
                              "PMP Count", "PMP Granularity",
                              "PMP Address Bits", "MHPM Info",
                              "Debug Triggers")}
CARD_DEVICES = {name.lower(): f"Platform {name} Device" for name in (
    "IPI", "Timer", "Console", "HSM", "PMU", "Suspend", "CPPC")}
CARD_BOARD_SCHEMA = "be-mvp-k3-board-v1"
CARD_OBSERVED_SCHEMA = "be-mvp-k3-observed-v1"
CARD_ROLES = ("control", "vs-domain", "parked")
# U-Boot's DRAM size as lib/display_options.c's print_size() writes it.
CARD_MEMORY = re.compile(r"[1-9][0-9]*(?:\.[1-9])? [EPTGMK]iB|"
                         r"(?:0|[1-9][0-9]*) Bytes")
# The vendor's U-Boot at its published release's commit (its board's own
# files under board/<vendor>/k3/): the SPL's lines of an environment that it
# loads (spl.c:675-685; never on a boot from a card, :671-672); and
# U-Boot's, once each after its banner, in order: common/board_f.c:214,
# 234; env/env.c:211, 219 (the driver's name, k3.c:1316-1336 picking MMC
# in a card's boot mode; no newline between the two prints, so what the
# driver's load prints, env/mmc.c:392-437, lands between the name and
# OK); k3.c:1712 (the TLV item's); k3.c:520 (the training
# record's save), then drivers/mtd/mtd_uboot.c:272 (no flash device of
# mtdparts' name); k3.c:752 (the power chip's flag, which U-Boot clears on
# every boot; its low three bits 0x1 send U-Boot into its download mode
# over USB, k3.c:753-754, include/configs/k3.h:112-114); and k3.c:800
# (printed in a card's boot mode alone, k3.c:954-955). Allowed, and
# recorded: k3.c:1641 (the MAC addresses are the identity EEPROM's).
CARD_SPL_ENVIRONMENT = re.compile(r"has init env successful|load env from "
                                  r"storage fail.*|spl_load_env, can not "
                                  r"load env from storage")
CARD_DRAM = re.compile(r"DRAM: +(\S.*)")
CARD_ENVIRONMENT = re.compile(r"Loading Environment from (\S+)\.\.\. ?(.*)")
CARD_PRODUCT = re.compile(r"TLV item: product_name = (.*)")
CARD_SAVE = re.compile(r"save DDR training info")
CARD_NO_DEVICE = re.compile(r"Could not find a valid device for (\S+)")
CARD_PMIC = re.compile(r"[a-z]+ reboot: read PMIC reg 0xab value "
                       r"0x([0-9a-f]+)")
CARD_PMIC_USB = (0x7, 0x1)
CARD_NO_PARTITION = re.compile(r"NO partition bootfs in card")
CARD_MAC = re.compile(r"Found ([0-9]+) valid MAC addresses\.")
CARD_NOISE = UBOOT_NOISE[:1]
# The lines that a boot from a card must not hold, anywhere before the
# first marker: drivers/mtd/spi/spi-nor-core.c:4163; k3.c:444;
# drivers/mtd/mtdcore.c:559; the board's k3-tlvinfo.c:174, 268;
# k3.c:1647; env/common.c:261; disk/part_efi.c:99, 116, 126, 137, 142, 165,
# 681, 693, 700, 1031, 1037, 1095, 1100, 1105, 1148, 1157; k3.c:418;
# k3.c:742, 749, 761; cmd/fastboot.c:60, 67, 79; env/env.c:290; k3.c:808;
# drivers/fastboot/fb_mmc.c:926 and the board's splash.c:107, 128;
# common/board_r.c:510; common/cli.c:159; k3.c:1386; and the first line of
# each of the board's k3.env boot flows (nor_boot, mmc_boot, ufs_boot,
# udisk_boot, nand_boot, nfs_boot).
CARD_REFUSED = tuple((rule, what, re.compile(text)) for rule, what, text in (
    ("flash", "a flash was detected", r"SF: Detected "),
    ("nor-write", "a write to the NOR", r"write [0-9]+byte to spinor "),
    ("mtd", "U-Boot had an MTD device", r"Removing MTD device "),
    ("tlv-reset", "a rewrite of the identity EEPROM", r"reset tlv data"),
    ("tlv-write", "a write to the identity EEPROM",
     r"write to tlv_data fail"),
    ("mac", "a new MAC address", r"generate [0-9]+ random ethaddr\."),
    ("environment", "a bad environment",
     r"\*\*\* Warning - .*, using default environment"),
    ("partition-table", "a partition table's error or fallback",
     r"\*\*\* ERROR: (?:Invalid GPT|Invalid Backup GPT|Misplaced Backup GPT|"
     r"Can't read (?:MBR header|GPT header|GPT Entries)) \*\*\*|Using Backup "
     r"GPT|GUID Partition Table .* is wrong|GPT: \w+ incorrect|ERROR: "
     r"Can't allocate \S+ bytes for GPT Entries"),
    ("block-write", "a write of the training record to a block device",
     r"write [0-9]+byte to block device"),
    ("pmic", "the power chip's flag was not read and cleared",
     r"[a-z]+ reboot: (?:get PMIC device failed: -?[0-9]+|PMIC read failed|"
     r"PMIC write failed)"),
    ("fastboot", "U-Boot tried its download mode over USB",
     r"USB init failed: -?[0-9]+|TCPM init failed: -?[0-9]+|USB cable not "
     r"detected\."),
    ("save-environment", "something saved the environment",
     r"Saving Environment to "),
    ("flash-from-card", "the vendor's flash from a card looked in the card",
     r"Can NOT find partition table .* in card"),
    ("splash", "a splash ran, so the environment is not the card's",
     r"Cannot find partition: bootfs$|Failed to get partition index for "
     r"bootfs$"),
    ("net", "the network started", r"^Net:"),
    ("undefined", "a run of a variable that the environment lacks",
     r'^## Error: ".*" not defined$'),
    ("environment-file", "an environment file imported over the card's",
     r"load env_\S+\.txt from bootfs successful"),
    ("vendor-boot", "U-Boot entered one of the vendor's boot flows",
     r"^Try to boot from ")))
# The addendum's stop for each card rule that has one; a finding of
# any other rule is its sitting's ("any other capture that the form
# refuses": B5 in the first, B6 in the second).
CARD_STOPS = {"nor": "B4", "spl": "B4", "spl-environment": "B4",
              "second-boot": "B3", "flash": "B2", "nor-write": "B2",
              "mtd": "B2", "no-device": "B2", "product": "B3",
              "tlv-reset": "B3", "tlv-write": "B3", "mac": "B3",
              "environment": "B3", "partition-table": "B3",
              "block-write": "B3", "environment-source": "B3",
              "flash-from-card": "B3", "splash": "B3", "net": "B3",
              "undefined": "B3", "vendor-boot": "B3",
              "environment-file": "B3", "pmic-usb": "B11",
              "pmic": "B11", "fastboot": "B11", "save-environment": "B11"}
CARD_SITTINGS = {"first": "B5", "second": "B6"}
FIRMWARE = re.compile(r"BE_MVP:02 FIRMWARE_PROBED hsm=([01]) ipi=([01]) "
                      rf"status=((?:[0-9]+:{SIGNED},)*[0-9]+:{SIGNED}) "
                      r"started=(none|[0-9]+)")
# M11-7: a boundary-on run's BE_MVP:02, the firmware's digest line, and
# M-mode's commit records (the firmware's patch 0008), by line.
FIRMWARE_ON = re.compile(r"BE_MVP:02 FIRMWARE_PROBED hsm=([01]) ipi=([01]) "
                         rf"boundary=([01]) status=1:({SIGNED}),2:({SIGNED}) "
                         r"started=none identity=(none|[0-9a-f]{64})")
DIGEST_LINE = re.compile(r"Domain commit digest\s*:\s*([0-9a-f]{64})")
RECORD_TAG = "Domain commit "
# record_block()'s finding where no record follows the monitor's last line,
# and tests/check-boundary.py judge_board()'s of the same absence, no hart
# committed (its form, with an empty list): of a run that never ended, the
# two findings that the card mode's caller passes over (card.absent).
NO_RECORD = "no commit record after the monitor's last line"
NO_COMMIT = re.compile(r"committed harts \[\], declared "
                       r"\[[0-9]+(?:, [0-9]+)*\]")
RECORD_LINE = re.compile(r"Domain commit hart([0-9]+): (.*)")
ADDRESSES = r"(?:0x[0-9a-f]{16},){7}0x[0-9a-f]{16}"
RECORD_FORMS = (re.compile(r"committed=([01]) pmp_faults=[0-9]+ "
                           r"blocked_calls=[0-9]+ failed_calls=[0-9]+"),
                re.compile(r"menvcfg=0x[0-9a-f]{16} mseccfg=0x[0-9a-f]{16}"),
                re.compile(r"pmpcfg=[0-9a-f]{32}"),
                re.compile(rf"pmpaddr0={ADDRESSES}"),
                re.compile(rf"pmpaddr8={ADDRESSES}"))
LEGACY_COUNTERS = ("exits", "sbi", "ipi", "base", "time", "dbcn_write",
                   "dbcn_read", "dbcn_byte", "srst", "refused", "lines")
COUNTERS = ("exits", "sbi", "ipi", "tick", "base", "time", "dbcn_write",
            "dbcn_read", "dbcn_byte", "srst", "refused", "lines")
CALL_CLASSES = ("base", "time", "dbcn_write", "dbcn_read", "dbcn_byte",
                "srst", "refused")
SHUTDOWN = re.compile(
    rf"BE_MVP:12 DOMAIN_SHUTDOWN hart=({DEC}) domain=({DEC}) " +
    " ".join(f"{name}=({DEC})" for name in COUNTERS) +
    rf" ring_peak=({HEX}) entered=({HEX}) ticks=({HEX})")
# M18-3b: restart's images give take= after lines= (src/mvp-runtime.c).
RESTART_SHUTDOWN = re.compile(
    rf"BE_MVP:12 DOMAIN_SHUTDOWN hart=({DEC}) domain=({DEC}) " +
    " ".join(f"{name}=({DEC})" for name in COUNTERS + ("take",)) +
    rf" ring_peak=({HEX}) entered=({HEX}) ticks=({HEX})")
LEGACY_SHUTDOWN = re.compile(
    rf"BE_MVP:12 DOMAIN_SHUTDOWN hart=({DEC}) domain=({DEC}) " +
    " ".join(f"{name}=({DEC})" for name in LEGACY_COUNTERS) +
    rf" ring_peak=({HEX}) entered=({HEX}) ticks=({HEX})")
COMPLETE = re.compile(rf"BE_MVP:13 RUN_COMPLETE domains=({DEC}) "
                      rf"records=({DEC}) wakes=({DEC}) idle_ticks=({HEX}) "
                      rf"overlap_ticks=({HEX}) ticks=({HEX})")
IPI_PROBE = re.compile(rf"BE_MVP:11 IPI_PROBE hart=({DEC}) domain=({DEC}) "
                       rf"sent=({HEX}) received=({HEX}) answered=({HEX}) "
                       r"spv=([01])")
TICK_PROBE = re.compile(
    rf"BE_MVP:11 TICK_PROBE hart=({DEC}) domain=({DEC}) "
    rf"sent=({HEX}) received=({HEX}) answered=({HEX}) spv=([01])")
TICK_PERIOD = LAYOUT["TICK_TICKS"]
# hedeleg is WARL (B6's fix-warl): a reading of 0xb15d that holds 0xb10c.
# beryllium-cheri: the values per monitor variant (--monitor): the
# CHERI-aware monitor's delegate cause 28, CHERI v0.9.3's CHERI fault, too,
# which a CHERI guest needs: 0x1000b15d holding 0x1000b10c.
MONITOR_HEDELEG = {"riscv": (0xb15d, 0xb10c),
                   "cheri": (0x1000b15d, 0x1000b10c)}
HEDELEG, HEDELEG_REQUIRED = MONITOR_HEDELEG["riscv"]
# beryllium-cheri: the monitor's console line, read from src/mvp.h
# (BE_MVP_CONSOLE_LINE_BYTES), and Linux's boot timestamp,
# "[    0.000000] ".
CONSOLE_LINE_BYTES = header_constant("CONSOLE_LINE_BYTES")
BOOT_STAMP_BYTES = 15
# The marker IDs whose lines name a domain, and those that run per domain
# in either hart order.
PER_DOMAIN = ("BE_MVP:03", "BE_MVP:05", "BE_MVP:06", "BE_MVP:08",
              "BE_MVP:09", "BE_MVP:10", "BE_MVP:11", "BE_MVP:12")
CHAINED = ("BE_MVP:09", "BE_MVP:10", "BE_MVP:11", "BE_MVP:12")
# A boot-step failure has one place; a run failure (after the publication or
# the domains' entries) may follow any later line.
RUN_GROUPS = ("BE_MVP:07", "BE_MVP:10")
FAIL_PREFIX = "BE_MVP:FAIL "
# The prelude (planning/mvp-m6-plan.md, D-3): the MVP's two BE_MVP:00
# lines, which an expectation declares, or, in a capture of an image built
# before M6, the accepted R3 sequence in their place.
CORE_PRELUDE = "BE_MVP:00"
R3_PRELUDE = ("BE_R3:01 BOOT_VALIDATED", "BE_R3:02 R1_DERIVED",
              "BE_R3:03 R2_BUILT_REWALKED", "BE_R3:04 HS_VS_STATE_VERIFIED",
              "BE_R3:05 BINDING_PREPARED", "BE_R3:06 HGATP_FENCED_PUBLISHED")
DETAIL_PREFIX = "BE_MVP:DETAIL "
SRST_RETURNED = "BE_MVP:SRST_RETURNED"
EXIT_FORM = (rf" cause=({HEX}) pc=({HEX}) tval=({HEX}) htval=({HEX}) "
             rf"htinst=({HEX}) spvp=([01]) vsatp=({HEX}) exits=({DEC})")
DETAIL_FORMS = {
    "henvcfg": re.compile(rf"BE_MVP:DETAIL henvcfg=({HEX})"),
    "ticks": re.compile(rf"BE_MVP:DETAIL ticks=({HEX})"),
    "start": re.compile(rf"BE_MVP:DETAIL domain=({DEC}) hart=({DEC}) "
                        rf"result=({SIGNED}) status=({SIGNED}) "
                        rf"ticks=({HEX})"),
    "waited": re.compile(rf"BE_MVP:DETAIL domain=({DEC}) hart=({DEC}) "
                         rf"ticks=({HEX})"),
    "record": re.compile(rf"BE_MVP:DETAIL domain=({DEC}) hart=({DEC}) "
                         rf"record=({DEC})"),
    "exit": re.compile(rf"BE_MVP:DETAIL domain=({DEC}) hart=({DEC})"
                       + EXIT_FORM),
    "domain": re.compile(
        rf"BE_MVP:DETAIL domain=({DEC}) hart=({DEC})(?: hgatp=({HEX}) "
        rf"hstatus_controls=({HEX}) hedeleg=({HEX}) hideleg=({HEX}) "
        rf"hcounteren=({HEX}) sie=({HEX}) henvcfg=({HEX}) "
        rf"vstimecmp=({HEX})| register=([a-z]+) wanted=({HEX}) "
        rf"readback=({HEX}))?"),
}
# Each class's DETAIL forms, from src/mvp-runtime.c and src/mvp-hartmain.c:
# () for none; a domain hart's exit failures carry the exit form.
EXIT_CLASSES = ("interrupt", "guest-page-fault", "virtual-instruction",
                "access-fault", "illegal-instruction", "exit-budget",
                "guest-reboot", "guest-failure")
CLASS_DETAIL = dict(
    {name: () for name in ("boot", "gstage", "payload", "firmware",
                           "console", "shutdown-returned")},
    sstc=("henvcfg",), **{"run-timeout": ("ticks",),
                          "hart-start": ("start",),
                          "hart-ready": ("waited",)},
    **{name: ("exit",) for name in EXIT_CLASSES})
OPTIONAL_DETAIL = ("exit", "domain", "record")
# The exit cause each exit class admits (the SBI core's classification).
CAUSE_FITS = {
    "guest-page-fault": lambda cause: cause in (20, 21, 23),
    "virtual-instruction": lambda cause: cause == 22,
    "access-fault": lambda cause: cause in (1, 5, 7),
    "illegal-instruction": lambda cause: cause == 2,
    "guest-reboot": lambda cause: cause == 10,
    "guest-failure": lambda cause: cause == 10,
    "interrupt": lambda cause: cause >> 63 == 1,
}
DOMAIN_PLACEHOLDERS = {
    "[<s>]": STAMP.pattern, "<m>": r"[1-9][0-9]*", "<rest>": r"\S.*",
    "<e>": r"1[0-9]{3}", "<r>": r"[1-9][0-9]*", "<t>": DEC,
}
PLACEHOLDER = re.compile(r"\[<s>\]|<[A-Za-z]+>")
STEP = re.compile(r"MVPINIT 03 STEP n=([0-9]+)/([0-9]+) rounds=[0-9]+ "
                  r"t_ms=([0-9]+)")
GUEST_IDS = (re.compile(r"\] Kernel command line: .* be\.guest=(\S*)"),
             re.compile(r"^MVPINIT 01 START guest=(\S*)"))
SSTC_LINE = "riscv-timer: Timer interrupt in S-mode is available via sstc"
VERDICT_STATUS = {"PASS": 0, "FAIL": 1, "REFUSED": 3, "STOP": 4, "UNMET": 5}
# M1's lines (planning/mvp-m1-plan.md, Markers): hart 0's DENY line, the
# guests' channel and denial reports, and the channel's boot line.
DENY_PREFIX = "BE_MVP:DENY "
DENY_FIELDS = ("hart", "domain", "seq", "kind", "cause", "injected", "gpa",
               "htval", "htinst", "stval", "sepc", "vsstatus", "vstvec",
               "ticks", "service")
DENY = re.compile(
    rf"BE_MVP:DENY hart=({DEC}) domain=({DEC}) seq=({DEC}) "
    rf"kind=(unmapped|read-only) cause=({HEX}) injected=({HEX}) "
    rf"gpa=({HEX}) htval=({HEX}) htinst=({HEX}) stval=({HEX}) "
    rf"sepc=({HEX}) vsstatus=({HEX}) vstvec=({HEX}) ticks=({HEX}) "
    rf"service=({HEX})")
DENIED = re.compile(
    rf"MVPINIT 08 DENIED n=({DEC}) kind=([a-z]+) gpa=({HEX}) va=({HEX}) "
    rf"pc=({HEX}) signo=({SIGNED}) code=({SIGNED}) observed=([01])"
    r"(?: unchanged=([01]))?")
CHANNEL_REPORT = re.compile(
    rf"MVPINIT 07 CHANNEL role=(writer|reader) gpa=({HEX}) bytes=({DEC}) "
    r"digest=0x([0-9a-f]{16}) (?:flag=0x[0-9a-f]+|polls=[0-9]+ "
    r"match=([01]))")
CHANNEL_CHECKED = re.compile(
    rf"BE_MVP:03 CHANNEL_CHECKED channel={DEC} writer=({DEC}) "
    rf"reader=({DEC}) gpa=({HEX}) hpa=({HEX}) bytes=({HEX}) "
    rf"level0={HEX},{HEX} writer_pte=({HEX}) reader_pte=({HEX}) "
    r"config=([0-9a-f]{64})")
GSTAGE = re.compile(rf"BE_MVP:03 GSTAGE_BUILT_REWALKED domain={DEC} "
                    rf"hart={DEC} gpa=({HEX}) hpa=({HEX}) size=({HEX}) ")
# The guest-page fault each access takes and the access fault injected for
# it (Q5); htinst zero or the transformed form of the init's instruction
# for that access, its offset and rs1 zero (guest/mvp-init.c: ld t1, 0(a0)
# and sd zero, 0(a0); M0's K3 probe read the same two). No scenario access
# is a fetch (Q3).
ACCESS_FAULT = {"fetch": (20, 1), "load": (21, 5), "store": (23, 7)}
HTINST = {"fetch": (0,), "load": (0, 0x3303), "store": (0, 0x3023)}
# M15-3f: an I/O guest's denial reports (guest/mvp-io.c): a be.act access's
# MVPINIT 17 ACCESS line and a be.file uload's MVPINIT 19 FILE line, with no
# va or pc (the guest requires the fault at its access's label itself), and
# each op's transformed instruction (its rs1 the address offset, zero).
IO_ACCESS = re.compile(
    rf"MVPINIT 17 ACCESS n=({DEC}) op=(ld|lw|sd|sw) gpa=({HEX}) "
    rf"value=({HEX}) expect=deny signo=({SIGNED}) code=({SIGNED}) "
    r"outcome=([a-z]+)")
IO_FILE = re.compile(
    rf"MVPINIT 19 FILE op=uload gpa=({HEX}) id=({DEC}) result=([a-z0-9-]+)")
IO_HTINST = {"ld": 0x3303, "lw": 0x2303, "sd": 0xb03023, "sw": 0xb02023}
SIGSEGV, SEGV_ACCERR = 11, 2
ANALYSES = [f"A{number}" for number in range(1, 9)]
# M2's lines (planning/mvp-m2-plan.md, Markers): hart 0's page, secret,
# measurement, management, and transition lines; the guests' request,
# response, and management reports. hart 0 decides pause and terminate
# (Q3, Q14); the requester's hart answers any other FID itself with
# SBI_ERR_NOT_SUPPORTED, and no line.
MGMT_PREFIX = "BE_MVP:MGMT "
MGMT_FIELDS = ("hart", "domain", "seq", "fid", "target", "result",
               "target_state", "ticks", "service")
MGMT = re.compile(
    rf"BE_MVP:MGMT hart=({DEC}) domain=({DEC}) seq=({DEC}) "
    rf"fid=([a-z]+|{DEC}) target=({SIGNED}) result=({SIGNED}) "
    rf"target_state=([a-z]+|-) ticks=({HEX}) service=({HEX})")
MGMT_NAMES = ("pause", "terminate")
SBI_NOT_SUPPORTED = -2
GUEST_MGMT = re.compile(
    rf"MVPINIT 10 MGMT (?:fid=([a-z]+|{DEC}) target=({SIGNED}) "
    rf"result=({SIGNED})|burst=([1-9][0-9]*) fid=([a-z]+|{DEC}) "
    rf"target=({SIGNED}) results=({SIGNED})x([1-9][0-9]*))")
REQUEST = re.compile(rf"MVPINIT 09 (REQUEST|RESPONSE) n=({DEC}) "
                     r"(?:digest=([0-9a-f]{64})|timeout=1)")
PAUSED = re.compile(rf"BE_MVP:12 DOMAIN_PAUSED hart=({DEC}) domain=({DEC}) "
                    rf"by=({DEC}) exits=({DEC}) ticks=({HEX})")
TERMINATED = re.compile(
    rf"BE_MVP:12 DOMAIN_TERMINATED hart=({DEC}) domain=({DEC}) by=({DEC}) "
    rf"exits=({DEC}) sha256=([0-9a-f]{{64}}|-) ticks=({HEX})")
TRANSITION = {"pause": ("DOMAIN_PAUSED", PAUSED),
              "terminate": ("DOMAIN_TERMINATED", TERMINATED)}
MEASURED = re.compile(rf"BE_MVP:06 MEASURED domain=({DEC}) hart=({DEC}) "
                      rf"bytes=({DEC}) sha256=([0-9a-f]{{64}}) "
                      rf"expected=match ticks=({HEX})")
PAGE_CHECKED = re.compile(
    rf"BE_MVP:03 PAGE_CHECKED page=({DEC}) kind=(channel|secret)"
    rf"(?: writer=({DEC}))? reader=({DEC}) gpa=({HEX}) hpa=({HEX}) "
    rf"bytes=({HEX}) level0={HEX},{HEX}(?: writer_pte=({HEX}))? "
    rf"reader_pte=({HEX}) config=([0-9a-f]{{64}})")
PAGE_PLACED = re.compile(rf"BE_MVP:05 (PAGE_CLEARED|SECRET_PLACED) "
                         rf"page=({DEC}) hpa=({HEX}) bytes=({HEX}) "
                         rf"ticks=({HEX})")
DETAIL_FORMS["measurement"] = re.compile(
    rf"BE_MVP:DETAIL domain=({DEC}) hart=({DEC}) "
    r"computed=([0-9a-f]{64}) expected=([0-9a-f]{64})")
CLASS_DETAIL["measurement"] = ("measurement",)
# M9's log (planning/mvp-m9-plan.md, D-4; mvp/docs/log-profile.md): a log
# failure (overflow, or a page that cannot close) prints no DETAIL (4.5).
CLASS_DETAIL["log"] = ()
# M11-7's boundary-on images: hart-start's DETAIL without status, and the
# boundary class's (an absent extension or a failed read, or another
# image's identity; M11-8: the control hart's confine refused, its error).
DETAIL_FORMS["start-on"] = re.compile(rf"BE_MVP:DETAIL domain=({DEC}) "
                                      rf"hart=({DEC}) result=({SIGNED}) "
                                      rf"ticks=({HEX})")
DETAIL_FORMS["boundary"] = re.compile(
    rf"BE_MVP:DETAIL boundary=([01]) (?:word=({DEC}) error=({SIGNED})|"
    rf"expected=([0-9a-f]{{64}})|confine=({SIGNED}))")
CLASS_DETAIL["boundary"] = ("boundary",)
# M15's io-service (planning/mvp-m15-design.md, 4.9, 4.10): a readback of
# the unit's (src/mvp-runtime.c's register names), only where the
# expectation holds the unit.
DETAIL_FORMS["unit"] = re.compile(
    rf"BE_MVP:DETAIL domain=({DEC}) hart=({DEC}) register=unit-(csts|command|"
    rf"hstatus|hideleg|hstateen0) wanted=({HEX}) readback=({HEX})")
# M16's remap (planning/mvp-m16-design.md, 4.4 to 4.8): hart 0's lines of
# the protocol at run time, each form with its fields, and the DETAIL forms
# of its failures, each admitted for its class in remap's images alone
# (beside the accepted forms of that class).
REMAP_PREFIX = "BE_MVP:21 "
REMAP_FORMS = {
    "REQUEST": (re.compile(
        rf"BE_MVP:21 REQUEST change=({DEC}) step=({DEC}) domain=({DEC}) "
        rf"hart=({DEC}) action=(withdraw|give) state=({DEC}) "
        rf"number=({DEC}) tick=({DEC}) ticks=({HEX})"),
        ("change", "step", "domain", "hart", "action", "state", "number",
         "tick", "ticks")),
    "RECORD": (re.compile(
        rf"BE_MVP:21 RECORD change=({DEC}) step=({DEC}) domain=({DEC}) "
        rf"hart=({DEC}) state=({DEC}) number=({DEC}) hgatp=({HEX}) "
        rf"position=({HEX}) waited=({DEC}) ticks=({HEX})"),
        ("change", "step", "domain", "hart", "state", "number", "hgatp",
         "position", "waited", "ticks")),
    "RIGHTS": (re.compile(
        rf"BE_MVP:21 RIGHTS domain=({DEC}) hart=({DEC}) state=({DEC}) "
        rf"position=({HEX}) ticks=({HEX})"),
        ("domain", "hart", "state", "position", "ticks")),
}
DETAIL_FORMS.update({
    "states": re.compile(
        rf"BE_MVP:DETAIL states check=({DEC}) state=({DEC}) domain=({DEC}) "
        rf"page=({DEC}) value=({HEX}) wanted=({HEX})"),
    "request": re.compile(
        rf"BE_MVP:DETAIL domain=({DEC}) hart=({DEC}) request state=({DEC}) "
        rf"number=({DEC}) served=({DEC}) states=({DEC})"),
    "take": re.compile(
        rf"BE_MVP:DETAIL domain=({DEC}) hart=({DEC}) record check=({DEC}) "
        rf"number=({DEC}) value=({HEX}) wanted=({HEX})"),
    "bound": re.compile(
        rf"BE_MVP:DETAIL domain=({DEC}) hart=({DEC}) request "
        rf"number=({DEC}) waited=({DEC})")})
REMAP_DETAIL = {"gstage": ("states", "take", "domain"), "ring": ("take",),
                "tick": ("request", "bound")}
# M18's restart (planning/mvp-m18-design.md, 4.4): a FAIL's detail one
# word shorter, the exit's form without exits= and the controls' without
# vstimecmp=; restart's registers by src/mvp-runtime.c's names (a step's,
# or hart 0's before the barrier, class boot). In restart's images these
# forms stand for the "exit" and "domain" forms.
DETAIL_FORMS["restart-exit"] = re.compile(
    rf"BE_MVP:DETAIL domain=({DEC}) hart=({DEC})" +
    EXIT_FORM[:EXIT_FORM.index(" exits=")])
DETAIL_FORMS["restart-domain"] = re.compile(
    rf"BE_MVP:DETAIL domain=({DEC}) hart=({DEC})(?: hgatp=({HEX}) "
    rf"hstatus_controls=({HEX}) hedeleg=({HEX}) hideleg=({HEX}) "
    rf"hcounteren=({HEX}) sie=({HEX}) henvcfg=({HEX})| register=([a-z]+|"
    rf"(?:copy|destination|placed|digest)-(?:image|dtb)|sstateen0|"
    rf"(?:reset|point)-[a-z]+) wanted=({HEX}) readback=({HEX}))?")
RESTART_FORMS = {"exit": "restart-exit", "domain": "restart-domain"}
RESTART_DETAIL = {"boot": ("domain",)}
# M18-3b (planning/mvp-m18-design.md, 4.4 and 4.8; src/mvp-runtime.c):
# restart's own audit lines, and each VS domain's runs. A MGMT line names
# the requester's run and the target's; DOMAIN_RESTARTED follows the MGMT
# line of the request that it completes, with the new run, the requester,
# the earlier run's totals, the new run's entry, and the launch register;
# BE_MVP:RUN comes before a failure of class run alone. Each run of a VS
# domain prints its init lines again, and its hart its TICK_PROBE.
RESTART_MGMT = re.compile(
    rf"BE_MVP:MGMT hart=({DEC}) domain=({DEC}) run=({DEC}) seq=({DEC}) "
    rf"fid=(pause|terminate|resume|restart|notify|reboot)"
    rf"(?: type=(cold|warm))? target=({DEC}) target_run=({DEC}|none)"
    rf"(?: bits=({HEX}))? result=({SIGNED}) target_state=([a-z]+|-) "
    rf"ticks=({HEX}) service=({HEX})")
# M18-3c (4.4; appendix B): a resume's DOMAIN_RESUMED, in DOMAIN_PAUSED's
# form, just before the resume's MGMT line; in restart's images each
# DOMAIN_PAUSED and DOMAIN_RESUMED, and each DOMAIN_TERMINATED that a
# restart of its VS domain follows, leave the walk (restart_lines()).
RESUMED = re.compile(rf"BE_MVP:12 DOMAIN_RESUMED hart=({DEC}) domain=({DEC}) "
                     rf"by=({DEC}) exits=({DEC}) ticks=({HEX})")
PAUSED_PREFIX = "BE_MVP:12 DOMAIN_PAUSED "
RESUMED_PREFIX = "BE_MVP:12 DOMAIN_RESUMED "
TERMINATED_PREFIX = "BE_MVP:12 DOMAIN_TERMINATED "
RESTART_TRANSITIONS = {PAUSED_PREFIX: PAUSED, RESUMED_PREFIX: RESUMED,
                       TERMINATED_PREFIX: TERMINATED}
RESTARTED_PREFIX = "BE_MVP:12 DOMAIN_RESTARTED "
RESTARTED_COUNTS = ("exits", "sbi", "ipi", "tick", "base", "time",
                    "dbcn_write", "dbcn_read", "dbcn_byte", "srst", "refused",
                    "lines", "take")
RESTARTED_STAMPS = ("ring_peak", "entered", "dropped")
RESTARTED_STEPS = ("taken", "cleared", "placed", "hashed")
RESTARTED = re.compile(
    rf"BE_MVP:12 DOMAIN_RESTARTED hart=({DEC}) domain=({DEC}) run=({DEC}) "
    rf"by=({DEC})" + "".join(rf" {name}=({DEC})"
                             for name in RESTARTED_COUNTS) +
    "".join(rf" {name}=({HEX})" for name in RESTARTED_STAMPS) +
    r" notices=(none|g[0-9]+(?:,g[0-9]+)*)" +
    "".join(rf" {name}=({HEX})" for name in RESTARTED_STEPS) +
    rf" sha256=([0-9a-f]{{64}}) ticks=({HEX})")
RESTARTED_FIELDS = ("hart", "domain", "run", "by") + RESTARTED_COUNTS + \
    RESTARTED_STAMPS + ("notices",) + RESTARTED_STEPS + ("sha256", "ticks")
RUN_PREFIX = "BE_MVP:RUN "
RUN_RECORD = re.compile(rf"BE_MVP:RUN hart=({DEC}) domain=({DEC}) "
                        rf"record=({DEC}) run=({DEC}) held=({DEC})")
# M18-3d (4.7; appendix B): a notice's receipt, or its drop after its
# receiver's DOMAIN_SHUTDOWN: the receiver's hart, the receiver and its
# run, the restarted sender and its new run, the binding's restart bit.
# It leaves the walk (restart_lines()) and is paired with the
# DOMAIN_RESTARTED that named its receiver (restart_notices()).
NOTICE_PREFIX = "BE_MVP:NOTICE "
NOTICE = re.compile(
    rf"BE_MVP:NOTICE hart=({DEC}) domain=({DEC}) run=({DEC}) "
    rf"from=({DEC}) from_run=({DEC}) bits=({HEX}) "
    rf"result=(pending|not-delivered) ticks=({HEX}) service=({HEX})")
LAUNCH_LINE = re.compile(rf"BE_MVP:06 LAUNCH domain=({DEC}) hart=({DEC}) "
                         rf"register=([0-9a-f]{{64}}) expected=match "
                         rf"ticks=({HEX})")
# The guests' program lines (guest/mvp-io.c, its restart program), each
# judged here by its form alone; their values are restart's judge's.
R_D, R_E = r"(?:0|[1-9][0-9]*)", r"(?:0|-[1-9][0-9]*)"
R_H, R_K = r"0x(?:0|[1-9a-f][0-9a-f]*)", \
    r"(?:reboot|panic|reset|end|sync|other)"
R_AT = rf" count={R_D} time={R_D}"
RESTART_GUEST_FORMS = tuple(re.compile(form) for form in (
    r"MVPINIT 05 RESULT (?:pass|fail)",
    r"MVPINIT 06 POWER_OFF",
    rf"MVPINIT 08 DENIED n={R_D} kind=store gpa={R_H} va={R_H} pc={R_H} "
    rf"signo={R_D} code={R_D} observed=[01] unchanged=[01]",
    rf"MVPINIT 08 DENIED n={R_D} kind=load gpa={R_H} va={R_H} pc={R_H} "
    rf"signo={R_D} code={R_D} observed=[01]",
    rf"MVPINIT 08 DENIED n={R_D} kind=(?:store|load) gpa={R_H} error={R_D}",
    rf"MVPINIT 22 RESTART args role=(?:host|prot) request={R_H} "
    rf"response={R_H} denials={R_D}",
    rf"MVPINIT 22 RESTART script lists={R_D} steps={R_D} "
    rf"sha256=[0-9a-f]{{16}}",
    rf"MVPINIT 22 RESTART stage read={R_D} word={R_H} count=0 time={R_D}",
    rf"MVPINIT 22 RESTART ack write={R_D} count=0 time={R_D}",
    rf"MVPINIT 22 RESTART ack write={R_D} n={R_D}{R_AT}",
    rf"MVPINIT 22 RESTART stage write={R_D} n={R_D}{R_AT}",
    rf"MVPINIT 22 RESTART ack seen={R_D} n={R_D}{R_AT}",
    rf"MVPINIT 22 RESTART intent (?:seen|write)={R_D} kind={R_K} "
    rf"n={R_D}{R_AT}",
    rf"MVPINIT 22 RESTART go stage={R_D} word={R_H} n={R_D}{R_AT}",
    rf"MVPINIT 22 RESTART beat n={R_D}{R_AT}",
    rf"MVPINIT 22 RESTART fill page={R_H} words={R_D} first={R_H} "
    rf"n={R_D}{R_AT}",
    rf"MVPINIT 22 RESTART fill memory words={R_D} first={R_H} "
    rf"n={R_D}{R_AT}",
    rf"MVPINIT 22 RESTART bits want={R_H} have={R_H} n={R_D}{R_AT}",
    rf"MVPINIT 22 RESTART hold n={R_D}{R_AT}",
    rf"MVPINIT 22 RESTART stall n={R_D} want=(?:stage|ack|intent|go|bits) "
    rf"value={R_H}{R_AT}",
    rf"MVPINIT 22 RESTART takes printed={R_D}",
    r"MVPINIT 22 RESTART error step=(?:args|module|device|pages|denials|"
    rf"stage|fill|reboot) error={R_D}",
    rf"MVPINIT 23 CALL n={R_D} fid={R_D} target={R_D} bits={R_H}{R_AT}",
    rf"MVPINIT 23 DONE n={R_D} fid={R_D} error={R_E} value={R_H} "
    rf"expect=(?:{R_E}|any) ok=[01]{R_AT}",
    rf"MVPINIT 23 DONE n={R_D} fid={R_D} ioctl={R_D}{R_AT}",
    rf"MVPINIT 24 TAKE seq={R_D} time={R_D} sip={R_H} error={R_E} "
    rf"bits={R_H}",
    rf"MVPINIT 25 RESET how=(?:reboot|panic) n={R_D}{R_AT}",
    rf"MVPINIT 25 RESET how=call type={R_H} reason={R_H} n={R_D}{R_AT}",
    rf"MVPINIT 25 RESET returned error={R_E} expect=(?:{R_E}|any) ok=[01] "
    rf"n={R_D}{R_AT}",
    rf"MVPINIT 25 RESET returned ioctl={R_D} n={R_D}{R_AT}"))
# M18-3d: a run's printed calls of FID 5 (4.7's take): each TAKE line of
# its handler's log, and each DONE of the program's own fid 5 that made
# its call (its error form; the ioctl form made none).
RESTART_TAKES = (re.compile(r"MVPINIT 24 TAKE "),
                 re.compile(rf"MVPINIT 23 DONE n={R_D} fid=5 error="))
# A run's announced panic (guest/mvp-io.c): the kernel's line after the
# program's own line, as the run's last.
RESTART_PANIC = re.compile(rf"MVPINIT 25 RESET how=panic n={R_D}{R_AT}")
# A run ended at its budget, VS domain 0's wait for its peer's ack
# ended: its RESULT fail after it, as its last line (check-restart.py,
# silent_findings(), holds the rest).
RESTART_STALL_ACK = re.compile(
    rf"MVPINIT 22 RESTART stall n={R_D} want=ack value={R_H}{R_AT}")
RESTART_KERNEL_PANIC = re.compile(
    r"\[ *[0-9]+\.[0-9]{6}\] Kernel panic - not syncing: Attempted to kill "
    r"init! exitcode=0x00000000")
# Its guests' round lines (the guest's program's grammar), which pair one
# to one with a role's round templates (round_findings()).
REMAP_FREE = tuple(f"MVPINIT 21 REMAP {kind} "
                   for kind in ("load", "store", "value"))
# A refused access's cause, by the access, in its DENY line.
REMAP_ACCESS = {0x15: ("load", 5), 0x17: ("store", 7)}
# Its guests' account, to which each VS domain's DENY lines are held
# (guest/mvp-io.c, remap_child()): the map line (the page's va, and the
# load's and the store's pc), and each kind's round lines and the end line,
# each with its round. A guest prints the lines of its first 40 changes.
REMAP_MAP = re.compile(rf"MVPINIT 21 REMAP map va=({HEX}) load_pc=({HEX}) "
                       rf"store_pc=({HEX}|none)")
REMAP_ROUND = re.compile(rf"MVPINIT 21 REMAP (load|store|end) (?:how=[a-z]+ "
                         rf")?r=({DEC}) (refused|ok|changes=({DEC})) .*")


def load_log_module():
    """tests/log_module.py, the profile's reading and the log's judgment,
    on every capture whose expectation carries M9's log data."""
    spec = importlib.util.spec_from_file_location("mvp_log_module",
                                                  HERE / "log_module.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


LOG = load_log_module()
# The build root the references and the build inputs they name lie under
# (mvp/Makefile's BUILD): references/TOOLCHAIN/IMAGE.json, guest/, ...
DEFAULT_BUILD = MVP_DIR.parent / "build" / "mvp"


class Line:
    """One marker line: its line number in the capture and its text from
    the tag on (for a domain line, the text after the prefix)."""

    def __init__(self, number, text):
        self.number = number
        self.text = text


class Capture:
    """One parse of one capture: every line, the loader's lines before the
    first marker, hart 0's monitor stream, each domain's stream, and the
    findings about the lines themselves."""

    def __init__(self, data, prefixes, forged=None, strict=False):
        """FORGED, {domain: [text]}: a hostile guest's look-alike lines
        (M7-4, D-4), each a domain line whose text may hold another tag;
        STRICT: a blank line among the markers is a finding too (an image
        with console input, or the hostile guest's: every line hart 0
        prints is tagged)."""
        forged = forged or {}
        text = data.decode("utf-8", "replace") if isinstance(data, bytes) \
            else data
        self.cut = bool(text) and not text.endswith("\n")
        lines = text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()
        self.lines = [line.rstrip("\r") for line in lines]
        self.prefixes = tuple(prefixes)
        self.monitor = []
        self.domains = [[] for _ in prefixes]
        self.order = []
        self.findings = []
        self.first = None
        tags = MONITOR_TAGS + self.prefixes
        for number, line in enumerate(self.lines, 1):
            found = [(line.find(tag), tag) for tag in tags if tag in line]
            if not found:
                if self.first is not None and line.strip():
                    self.findings.append(f"line {number}: untagged text "
                                         f"among the markers: {line[:80]!r}")
                elif self.first is not None and strict:
                    self.findings.append(f"line {number}: a blank line "
                                         f"among the markers")
                continue
            start, tag = min(found)
            if self.first is None:
                self.first = number
            elif start:
                self.findings.append(f"line {number}: text before the "
                                     f"marker: {line[:80]!r}")
            marker = line[start:]
            odd = [char for char in marker if not " " <= char <= "~"]
            if odd:
                self.findings.append(f"line {number}: non-printable "
                                     f"{odd[0]!r} in {marker[:80]!r}")
            rest = marker[len(tag):]
            inner = [other for other in tags if other in rest]
            if inner and tag in self.prefixes and rest in forged.get(
                    self.prefixes.index(tag), ()):
                inner = []
            if inner:
                self.findings.append(f"line {number}: mixed line, "
                                     f"{inner[0]!r} inside {marker[:80]!r}")
            if tag not in self.prefixes:
                self.monitor.append(Line(number, marker))
                continue
            domain = self.prefixes.index(tag)
            if rest.find("MVPINIT", 1) >= 0 or STAMP.search(rest, 1):
                self.findings.append(f"line {number}: mixed G{domain} line "
                                     f"{marker[:80]!r}")
            if len(rest) > LINE_BYTES_MAX:
                self.findings.append(f"line {number}: G{domain} line of "
                                     f"{len(rest)} bytes, above the "
                                     f"{LINE_BYTES_MAX}-byte line buffer")
            self.domains[domain].append(Line(number, rest))
            self.order.append(domain)
        self.loader = self.lines[:self.first - 1] if self.first else \
            list(self.lines)


def key_of(text):
    """A monitor line's identity: its marker ID, and the domain it names
    when the ID is per domain."""
    if text.startswith(RULE_TAG):
        return ("rule", None)
    words = text.split(" ", 2)
    ident = " ".join(words[:2]) if words[0] in (
        "BE_K3_B3:", "BE_MVP:PROBE", CORE_PRELUDE) else words[0]
    if ident in PER_DOMAIN:
        match = re.search(r" domain=([0-9]+)", text)
        return (ident, int(match.group(1)) if match else None)
    return (ident, None)


def read_pins(path=DEFAULT_PINS):
    """kernel_bytes, image_size, and the banner from guest/pins.txt."""
    pins = {}
    for line in pathlib.Path(path).read_text(encoding="utf-8").splitlines():
        match = re.fullmatch(r"file Image sha256=[0-9a-f]{64} bytes=([0-9]+)",
                             line)
        if match:
            pins["kernel_bytes"] = int(match.group(1))
        elif line.startswith("kernel image_size="):
            pins["image_size"] = int(line.split("=", 1)[1], 16)
        elif line.startswith("kernel banner="):
            pins["banner"] = line.split("=", 1)[1]
    missing = {"kernel_bytes", "image_size", "banner"} - set(pins)
    if missing:
        raise ValueError(f"{path} has no {', '.join(sorted(missing))} pin")
    return pins


def domain_pattern(template, domain, pins, extra=None):
    """A domain template line as a full-line pattern; EXTRA, an
    expectation's own placeholders (v2's roles), adds to M0's."""
    placeholders = dict(extra or {}, **DOMAIN_PLACEHOLDERS)
    out, position = [], 0
    for match in PLACEHOLDER.finditer(template):
        out.append(re.escape(template[position:match.start()]))
        token = match.group(0)
        if token == "<banner>":
            prefix = template[:match.start()].split("] ", 1)[-1]
            banner = pins["banner"]
            # beryllium-cheri: a guest line longer than the monitor's
            # console line (src/mvp.h, BE_MVP_CONSOLE_LINE_BYTES) arrives in
            # pieces, so a long banner's line holds its first piece: the
            # boot timestamp "[    0.000000] ", the prefix, and what fits
            # of the rest. The CHERI LLVM's version strings make the CHERI
            # guest's banner such a line.
            room = CONSOLE_LINE_BYTES - BOOT_STAMP_BYTES - len(prefix)
            out.append(re.escape(banner[len(prefix):][:room])
                       if banner.startswith(prefix) else r"\S.*")
        elif token == "<g>":
            out.append(str(domain))
        elif token == "<i>":
            out.append("<i>")
        else:
            out.append(placeholders[token])
        position = match.end()
    out.append(re.escape(template[position:]))
    return "".join(out)


def align_up(value, alignment):
    return (value + alignment - 1) & ~(alignment - 1)


def prelude_form(entries, legacy):
    """The control lines with, when LEGACY (the capture shows a BE_R3
    line), the R3 sequence in place of the MVP's BE_MVP:00 lines: either
    form, each whole, before BE_MVP:01, and never both."""
    out = []
    for entry in entries:
        if not legacy or not entry["template"].startswith(CORE_PRELUDE):
            out.append(entry)
        elif not any(item["template"] == R3_PRELUDE[0] for item in out):
            out += [{"template": text, "regex": f"^{re.escape(text)}$"}
                    for text in R3_PRELUDE]
    return out


class Plan:
    """The expected monitor stream: the fixed prelude, in the capture's
    form (prelude_form), each domain's chain (BE_MVP:09-:12, in either hart
    order), and the final lines."""

    def __init__(self, expect, legacy=False):
        chained = "domain_control_lines" in expect
        self.prelude, self.chains = [], {}
        for entry in prelude_form(expect["control_lines"], legacy):
            key = key_of(entry["template"])
            if chained and key[0] in CHAINED:
                self.chains.setdefault(key[1], []).append(entry)
            else:
                self.prelude.append(entry)
        for domain, entries in sorted(expect.get("domain_control_lines",
                                                 {}).items()):
            self.chains.setdefault(int(domain), []).extend(entries)
        self.final = expect.get("final_lines", [])
        self.ids = []
        for entry in self.prelude + [entry for domain in sorted(self.chains)
                                     for entry in self.chains[domain]] + \
                self.final:
            ident = key_of(entry["template"])[0]
            if ident not in self.ids:
                self.ids.append(ident)


class Walk:
    """The expected order followed through monitor lines: which entries
    matched (key -> Line), and the findings."""

    def __init__(self, plan):
        self.plan = plan
        self.prelude = 0
        self.chain = {domain: 0 for domain in plan.chains}
        self.final = 0
        self.matched = {}
        self.sequence = []
        self.findings = []
        self.broken = False

    def heads(self):
        """The entries the next line may match."""
        if self.prelude < len(self.plan.prelude):
            return [self.plan.prelude[self.prelude]]
        if self.final == 0:
            heads = [entries[self.chain[domain]] for domain, entries in
                     sorted(self.plan.chains.items())
                     if self.chain[domain] < len(entries)]
            return heads + self.plan.final[:1]
        return self.plan.final[self.final:self.final + 1]

    def step(self, line):
        key = key_of(line.text)
        for entry in self.heads():
            if key_of(entry["template"]) != key:
                continue
            if not re.fullmatch(entry["regex"], line.text):
                self.findings.append(f"line {line.number}: {line.text!r} is "
                                     f"not {entry['template']!r}")
            if self.prelude < len(self.plan.prelude):
                self.prelude += 1
            elif key[0] in CHAINED and self.final == 0 and \
                    key[1] in self.chain:
                self.chain[key[1]] += 1
            else:
                missing = [entries[self.chain[domain]]["template"] for
                           domain, entries in sorted(self.plan.chains.items())
                           if self.chain[domain] < len(entries)]
                if missing:
                    self.findings.append(f"line {line.number}: "
                                         f"{line.text[:40]!r} before "
                                         f"{missing[0]!r}")
                self.final += 1
            self.matched[key] = line
            self.sequence.append((key, line))
            return True
        wanted = " or ".join(repr(entry["template"][:60])
                             for entry in self.heads()) or "nothing"
        self.findings.append(f"line {line.number}: {line.text[:90]!r} where "
                             f"the order expects {wanted}")
        self.broken = True
        return False

    def complete(self):
        return not self.heads()

    def started(self, ident):
        return any(key[0] == ident for key in self.matched)

    def holds(self, ident):
        """Whether every expected line of the group IDENT matched."""
        entries = [entry for entry in self.plan.prelude +
                   [entry for chain in self.plan.chains.values()
                    for entry in chain] + self.plan.final
                   if key_of(entry["template"])[0] == ident]
        return bool(entries) and all(key_of(entry["template"]) in
                                     self.matched for entry in entries)


def walk(lines, plan):
    state = Walk(plan)
    for line in lines:
        if not state.step(line):
            break
    return state


def handoff_facts(capture, options, findings, facts):
    """Linux's kexec handoff (B7's rules): (kexec hart, FDT) or Nones."""
    found = {}
    for name, pattern in HANDOFF:
        hits = [(number, match) for number, line in
                enumerate(capture.loader, 1)
                for match in [pattern.search(line)] if match]
        if len(hits) != 1:
            findings.append(f"{len(hits)} kexec handoff {name!r} lines "
                            f"before the markers, expected 1")
        else:
            found[name] = hits[0]
    numbers = [found[name][0] for name, _ in HANDOFF if name in found]
    if numbers != sorted(numbers):
        findings.append("the kexec handoff lines are out of order")
    hart = fdt = None
    if "call" in found:
        entry, hart = (int(value, 16) for value in found["call"][1].groups())
        facts.update(kexec_entry=f"0x{entry:x}", kexec_hart=str(hart))
        if entry != STAGING:
            findings.append(f"kexec entry 0x{entry:x} is not L 0x{STAGING:x}")
    if "fdt" in found:
        fdt = int(found["fdt"][1].group(1), 16)
        facts["kexec_fdt"] = f"0x{fdt:x}"
        wanted = options.get("kexec_fdt")
        if wanted is None and options.get("image_bytes"):
            wanted = STAGING + align_up(options["image_bytes"], FDT_ALIGN)
        lowest = STAGING + FDT_ALIGN
        highest = STAGING + align_up(KEXEC_IMAGE_MAX, FDT_ALIGN)
        if wanted is not None and fdt != wanted:
            findings.append(f"kexec FDT 0x{fdt:x} is not the loader's "
                            f"0x{wanted:x}")
        elif fdt % FDT_ALIGN or not lowest <= fdt <= highest or \
                fdt + KEXEC_FDT_MAX > min(WINDOWS):
            findings.append(f"kexec FDT 0x{fdt:x} is not an aligned slot "
                            f"after L below the windows")
    return hart, fdt


# Every MVP extent (the layout rule, as the preflight applies it): the flat
# image's core, pool, hart region, and MVP region; the staging reserve at
# L (the image's maximum rounded to 2 MiB plus the kexec era's FDT slot,
# which the retained kexec records used); both domain windows; and the
# shared pages; then each extent of the images under test's partition
# descriptors that none of those holds (remap's states, restart's pristine
# copy), by tools/platform-probe.py's descriptor_regions(), which makes
# each descriptor as tools/gen-partition.py does, the preflight's region
# check and U-Boot's reading taking the same list. The descriptors are
# made at the first use, so that a mode without U-Boot makes none.
class Extents:
    """EXTENTS: its (name, base, bytes) rows, the layout's first."""

    def __init__(self, rows):
        self.rows, self.more = rows, None

    def __iter__(self):
        if self.more is None:
            spec = importlib.util.spec_from_file_location(
                "mvp_platform_probe", MVP_DIR / "tools" / "platform-probe.py")
            probe = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(probe)
            self.more = tuple((f"{image}'s {extent}", low, high - low)
                              for image, extent, low, high in
                              probe.descriptor_regions(LAYOUT_H, MVP_DIR))
        return iter(self.rows + self.more)


EXTENTS = Extents((
    ("the core", LAYOUT["MONITOR_HPA"], LAYOUT["CORE_BYTES"]),
    ("the pool", LAYOUT["POOL_HPA"], LAYOUT["POOL_BYTES"]),
    ("the hart region", LAYOUT["HART_REGION_HPA"],
     LAYOUT["HART_REGION_BYTES"]),
    ("the MVP region", LAYOUT["REGION_HPA"], LAYOUT["REGION_BYTES"]),
    ("the staging reserve", STAGING, LAYOUT["STAGING_BYTES"]),
    ("G0's window", LAYOUT["G0_HPA"], LAYOUT["GUEST_BYTES"]),
    ("G1's window", LAYOUT["G1_HPA"], LAYOUT["GUEST_BYTES"]),
    ("the shared pages", LAYOUT["SHARED_PAGES_HPA"],
     LAYOUT["SHARED_PAGES_BYTES"])))


def uboot_text(line):
    """A loader line as U-Boot printed it: the BSP's stamp gone, stripped."""
    return UBOOT_STAMP.sub("", line, count=1).strip()


def image_digest(options, kind):
    """The image's digest of KIND (md5 or crc32) as U-Boot prints it, from
    the options (image_md5, image_crc32), or None when not given."""
    if kind == "crc32":
        crc = options.get("image_crc32")
        return None if crc is None else f"{crc:08x}"
    return options.get("image_md5")


def uboot_facts(capture, options, findings, facts):
    """U-Boot's booti (the uboot mode): (the OpenSBI banner's boot hart, in
    QEMU, or None, on the board; U-Boot's device tree, which the shim must
    report)."""
    facts["launcher_mode"] = "uboot"
    texts = [uboot_text(line) for line in capture.loader]
    qemu = any(OPENSBI_BANNER.match(text) for text in texts)
    hart = boot_facts(capture, "direct", options, findings, facts)[0] \
        if qemu else None
    for name, label, pattern, counts in (
            ("uboot_banner", "U-Boot", UBOOT_BANNER, (1,)),
            ("spl_banner", "U-Boot SPL", SPL_BANNER,
             (0, 1) if qemu else (1,))):
        hits = [text for text in texts if pattern.fullmatch(text)]
        if len(hits) not in counts:
            findings.append(f"{len(hits)} {label} banner lines before the "
                            f"markers, expected "
                            f"{' or '.join(map(str, counts))}")
        facts[name] = hits[0] if hits else "none"
    uboot_watchdog(texts, facts)
    fdt = uboot_load(capture, texts, options, findings, facts, UBOOT_NOISE)
    if not qemu:
        board_shim(capture, findings)
    return hart, fdt


def uboot_watchdog(texts, facts):
    """U-Boot's `WDT:` line among TEXTS, when it prints one, as FACTS'
    uboot_watchdog (the uboot and card modes): recorded, judged by no
    rule."""
    watchdog = [text for text in texts if UBOOT_WATCHDOG.fullmatch(text)]
    if watchdog:
        facts["uboot_watchdog"] = watchdog[-1]


def uboot_load(capture, texts, options, findings, facts, noise):
    """U-Boot's load and booti after its one autoboot line (the uboot and
    card modes), TEXTS the loader's lines as uboot_text() leaves them, and
    only blank lines and NOISE's after `Starting kernel ...`: U-Boot's
    device tree, which the shim must report."""
    # One boot per run (M5's attribution rule): exactly one autoboot line,
    # and U-Boot's lines are read after it. Reading them after the *last*
    # autoboot line let an image print its own autoboot line and a forged
    # loader block before its first marker, in place of U-Boot's (row Z of
    # the S3-C reviews' reconciliation; mvp/README.md item 100).
    autoboot = [index for index, text in enumerate(texts)
                if UBOOT_AUTOBOOT.search(text)]
    if len(autoboot) != 1:
        findings.append(f"{len(autoboot)} U-Boot autoboot lines before the "
                        f"markers, expected 1: one boot per run")
    after = autoboot[0] + 1 if autoboot else 0
    found = {}
    for name, pattern in UBOOT_LINES:
        hits = [(index, match) for index, text in
                enumerate(texts[after:], after)
                for match in [pattern.fullmatch(text)] if match]
        if len(hits) != 1:
            findings.append(f"{len(hits)} U-Boot {name!r} lines after the "
                            f"autoboot, expected 1")
        else:
            found[name] = hits[0]
    indexes = [found[name][0] for name, _ in UBOOT_LINES if name in found]
    if indexes != sorted(indexes):
        findings.append("the U-Boot boot lines are out of order")
    values = {name: match.groups() for name, (_, match) in found.items()}
    size = options.get("image_bytes")
    loaded = int(values["bytes read"][0]) if "bytes read" in values else None
    if loaded is not None:
        facts["load_bytes"] = str(loaded)
        if size is not None and loaded != size:
            findings.append(f"U-Boot read {loaded} bytes, not the image's "
                            f"{size}")
    if "digest" in values:
        kind, first, last, digest = values["digest"]
        first, last = int(first, 16), int(last, 16)
        facts.update(load_digest_kind=kind, load_digest=digest)
        if len(digest) != UBOOT_DIGEST_DIGITS[kind]:
            findings.append(f"U-Boot's {kind} has {len(digest)} hexadecimal "
                            f"digits, not {UBOOT_DIGEST_DIGITS[kind]}")
        if first != UBOOT_LOAD:
            findings.append(f"{kind} starts at 0x{first:x}, not the load "
                            f"address 0x{UBOOT_LOAD:x}")
        if loaded is not None and last != first + loaded - 1:
            findings.append(f"{kind} covers 0x{first:x}-0x{last:x}, not the "
                            f"{loaded} bytes read")
        wanted = image_digest(options, kind)
        if wanted is not None and digest != wanted:
            findings.append(f"U-Boot's {kind} {digest} is not the image's "
                            f"{wanted}")
    if "Moving Image" in values:
        source, target, moved = (int(value, 16)
                                 for value in values["Moving Image"])
        facts.update(moving_from=f"0x{source:x}", moving_to=f"0x{target:x}",
                     moving_end=f"0x{moved:x}")
        if source != UBOOT_LOAD:
            findings.append(f"booti moved the image from 0x{source:x}, not "
                            f"the load address 0x{UBOOT_LOAD:x}")
        if target != STAGING:
            findings.append(f"booti moved the image to 0x{target:x}, not L "
                            f"0x{STAGING:x}")
        length = loaded if loaded is not None else size
        if length is not None and moved != STAGING + length:
            findings.append(f"booti's end 0x{moved:x} is not L + {length} "
                            f"bytes")
    blob = int(values["Flattened Device Tree"][0], 16) \
        if "Flattened Device Tree" in values else None
    if blob is not None:
        facts["fdt_blob"] = f"0x{blob:x}"
        if "Booting using" in values and \
                int(values["Booting using"][0], 16) != blob:
            findings.append(f"booti boots the fdt blob at "
                            f"0x{values['Booting using'][0]}, not the blob "
                            f"at 0x{blob:x}")
    fdt = None
    if "Device Tree" in values:
        loading = values["Device Tree"][0] is not None
        fdt, end = (int(value, 16) for value in
                    values["Device Tree"][0 if loading else 2:][:2])
        facts.update(fdt_loaded=f"0x{fdt:x}", fdt_end=f"0x{end:x}",
                     fdt_in_place="false" if loading else "true")
        if not loading and blob is not None and fdt != blob:
            findings.append(f"the device tree in place at 0x{fdt:x} is not "
                            f"the blob at 0x{blob:x}")
        if end < fdt:
            findings.append(f"U-Boot's device tree ends at 0x{end:x}, "
                            f"before its start 0x{fdt:x}")
        findings += [f"U-Boot's device tree 0x{fdt:x}-0x{end:x} overlaps "
                     f"{name} 0x{base:x}-0x{base + extent - 1:x}"
                     for name, base, extent in EXTENTS
                     if fdt < base + extent and base <= end]
    if "Starting kernel" in found:
        findings += [f"line {index + 1}: {capture.loader[index][:80]!r} "
                     f"between 'Starting kernel ...' and the markers"
                     for index in range(found["Starting kernel"][0] + 1,
                                        len(texts))
                     if texts[index] and texts[index] not in noise]
    return fdt


def board_shim(capture, findings):
    """A board's boot is on hart 0: a start-rule line, or a SHIM line naming
    another hart, is a finding (the board tools' stop condition 6)."""
    for line in capture.monitor[:2]:
        shim = SHIM_LINE.fullmatch(line.text)
        if line.text.startswith(RULE_TAG) or \
                shim and int(shim.group(1), 16):
            findings.append(f"line {line.number}: {line.text[:40]!r}: "
                            f"a board boot enters the shim on hart 0 "
                            f"(stop condition 6)")


def boot_facts(capture, mode, options, findings, facts):
    """The boot hart the loader names, and the FDT the shim must report."""
    if mode == "card":
        return card_facts(capture, options, findings, facts)
    if mode == "kexec":
        return handoff_facts(capture, options, findings, facts)
    if mode == "uboot":
        return uboot_facts(capture, options, findings, facts)
    values = {}
    for name, pattern in (("boot_hart", BOOT_HART),
                          ("sbi_version", SBI_VERSION)):
        hits = [match.group(1) for line in capture.loader
                for match in [pattern.search(line)] if match]
        if len(hits) != 1:
            findings.append(f"{len(hits)} OpenSBI {name} lines before the "
                            f"markers, expected 1")
        else:
            values[name] = hits[0]
            facts[name] = hits[0]
    wanted = options.get("sbi_version")
    if wanted and values.get("sbi_version") not in (None, wanted):
        findings.append(f"the firmware's SBI version is "
                        f"{values['sbi_version']}, not {wanted}")
    hart = values.get("boot_hart")
    return (int(hart) if hart is not None else None), None


# ------------------------------------------------------------ the card mode
def rom_lines(text):
    """The boot ROM's lines of TEXT, a capture of a boot from reset: its
    non-blank lines before its first SPL banner, NUL bytes removed and
    whitespace collapsed; none without an SPL banner. It prints nothing;
    tools/k3-uboot.py imports it, and card_facts() uses it."""
    return [line for _, line in rom_indexed(text.split("\n"))]


def rom_indexed(lines):
    """[(index, line)] of rom_lines()'s lines among LINES."""
    lines = [line.rstrip("\r") for line in lines]
    spl = next((index for index, line in enumerate(lines)
                if SPL_BANNER.fullmatch(uboot_text(line))), 0)
    rom = ((index, " ".join(line.replace("\0", "").split()))
           for index, line in enumerate(lines[:spl]))
    return [(index, line) for index, line in rom if line]


def boot_medium(text):
    """The medium that TEXT's boot came from, by its boot ROM's lines: nor
    where one of them is a boot from the NOR's (CARD_ROM_NOR), card where
    there are others, none where there are none. It prints nothing;
    tools/k3-uboot.py imports it, and card_facts() uses it."""
    rom = rom_lines(text)
    return "nor" if any(map(CARD_ROM_NOR.fullmatch, rom)) else \
        "card" if rom else "none"


def card_banner(lines, start, end):
    """The firmware's banner from its version line, LINES[START], to its
    last field before END: (its lines as printed, its fields in order as
    (label, value), its other lines as (index, text), those after its last
    field and before END among them). Its art is the lines before its
    first field (lib/sbi/sbi_init.c's BANNER). A line empty once U-Boot's
    stamp is gone (uboot_text()) is no line, as an empty one is none: the
    vendor's U-Boot prints a stamp alone before its banner."""
    fields, other, pending, last = [], [], [], start
    for index in range(start + 1, end):
        text = lines[index].rstrip()
        match = CARD_FIELD.fullmatch(text.strip())
        if match and (match.group(1) in CARD_FIELDS + CARD_OPTIONAL or
                      CARD_DOMAIN.fullmatch(match.group(1))):
            fields.append(match.groups())
            other, pending, last = other + pending, [], index
        elif uboot_text(text) and (fields or not CARD_ART.fullmatch(text)):
            pending.append((index, text))
    return [line.rstrip() for line in lines[start:last + 1]], fields, \
        other + pending


def card_domains(fields, board, find):
    """The root OpenSBI domain's regions, board.json's; each of its harts
    assigned (`*`, lib/sbi/sbi_domain.c's dump) to one OpenSBI domain: with
    the boundary off the root alone, with it on the parked harts all to one
    that holds no other. The parked harts' OpenSBI domain, NAME:COUNT."""
    domains = {}
    for label, value in fields:
        match = CARD_DOMAIN.fullmatch(label)
        if match:
            domains.setdefault(int(match.group(1)), []).append(
                (match.group(2), value))
    root = domains.get(0, [])
    names = [value for field, value in root if field == "Name"]
    regions = [value for field, value in root if field.startswith("Region")]
    if names != ["root"]:
        find("domains", f"the first OpenSBI domain's names are {names}, not "
             f"['root']")
    if len(regions) != len(board["root_regions"]):
        find("domains", f"the root OpenSBI domain has {len(regions)} regions, "
             f"board.json's {len(board['root_regions'])}")
    for number, (got, want) in enumerate(zip(regions,
                                             board["root_regions"])):
        if got != want:
            find("domains", f"Domain0 Region{number:02d} {got!r} is not "
                 f"board.json's {want!r}")
    owners = {}
    for number, items in sorted(domains.items()):
        for value in (value for field, value in items if field == "HARTs"):
            tokens = [re.fullmatch(r"0x([0-9a-f]+)(\*?)", token)
                      for token in value.split(",")]
            if not all(tokens):
                find("domains", f"Domain{number} HARTs {value!r} is not of "
                     f"the firmware's form")
            for token in (token for token in tokens if token and
                          token.group(2)):
                owners.setdefault(int(token.group(1), 16), []).append(number)
    roles = {hart["hartid"]: hart["role"] for hart in board["harts"]}
    for hart in sorted(set(roles) | set(owners)):
        if hart not in roles:
            find("domains", f"an OpenSBI domain is assigned hart {hart}, "
                 f"which board.json does not name")
        elif len(owners.get(hart, [])) != 1:
            find("domains", f"hart {hart} is assigned to "
                 f"{len(owners.get(hart, []))} OpenSBI domains, not one")
    if board["boundary"] == "off":
        if len(domains) != 1:
            find("domains", f"a boundary-off banner shows {len(domains)} "
                 f"OpenSBI domains, not the root alone")
        return "none"
    parked = {hart for hart, role in roles.items() if role == "parked"}
    homes = {number for hart in parked for number in owners.get(hart, [])}
    if len(homes) != 1:
        find("domains", f"the parked harts are assigned to {len(homes)} "
             f"OpenSBI domains, not one")
        return "none"
    home = homes.pop()
    mixed = sorted(hart for hart, numbers in owners.items()
                   if home in numbers and hart not in parked)
    if mixed:
        find("domains", f"the parked harts' OpenSBI domain is assigned harts "
             f"{mixed} too")
    name = [value for field, value in domains[home] if field == "Name"]
    return f"{name[0] if name else home}:{len(parked)}"


def card_build(value, board, find):
    """The banner's fields that follow from the build, against board.json,
    and B-6's thresholds."""
    control = next(hart["hartid"] for hart in board["harts"]
                   if hart["role"] == "control")
    wanted = {"Platform Name": board["platform_name"],
              "Platform HART Count": str(len(board["harts"])),
              "Platform HART Protection": "pmp",
              "Platform Reboot Device": board["reset_device"]["reboot"],
              "Platform Shutdown Device": board["reset_device"]["shutdown"],
              "Runtime SBI Version": board["sbi_version"],
              "Standard SBI Extensions": board["sbi_extensions"]["standard"],
              "Experimental SBI Extensions":
                  board["sbi_extensions"]["experimental"],
              "Boot HART ID": str(control)}
    for label, want in wanted.items():
        if value(label) not in (None, want):
            find("banner", f"the banner's {label} is {value(label)!r}, not "
                 f"{want!r}")
    base, load = value("Firmware Base"), board["firmware"]["load"]
    if base is not None and not (re.fullmatch(r"0x[0-9a-f]+", base) and
                                 int(base, 16) == int(load, 16)):
        find("banner", f"the banner's Firmware Base is {base!r}, not "
             f"board.json's load {load}")
    for label, form, ok, what in (
            ("Boot HART PMP Count", r"([0-9]+)", lambda n: int(n) >= 14,
             "at least 14 entries"),
            ("Boot HART PMP Granularity", r"([0-9]+) bits",
             lambda n: int(n) <= 12, "a grain of at most 4 KiB (12 bits)"),
            ("Boot HART Priv Version", r"v([0-9]+)\.([0-9]+)",
             lambda *n: tuple(map(int, n)) >= (1, 12), "v1.12 or later")):
        match = re.fullmatch(form, value(label) or "")
        if value(label) is not None and not (match and ok(*match.groups())):
            find("banner", f"the banner's {label} is {value(label)!r}, not "
                 f"{what} (B-6)")


def card_heap(value, board, heap, find):
    """The banner's heap line (lib/sbi/sbi_init.c): its four figures in
    whole KB, (total, reserved, used, free), or None. In the second
    sitting, whose trees all give the firmware the board description's
    heap, HEAP's (firmware.heap, firmware.heap_free_min): the line of its
    form, its total that heap as the banner rounds it, and its free heap
    at or above the floor, each a finding of the sitting's stop."""
    line = value("Firmware Heap Size")
    match = CARD_HEAP.fullmatch(line or "")
    figures = tuple(int(group) for group in match.groups()) if match \
        else None
    if board["sitting"] != "second" or line is None:
        return figures
    stop, (size, floor) = CARD_SITTINGS["second"], heap
    if figures is None:
        find("heap", f"the banner's heap line {line!r} is not of the "
             f"firmware's form", stop)
        return None
    if figures[0] != size // 1024:
        find("heap", f"the banner's heap total, {figures[0]} KB, is not the "
             f"board description's firmware.heap, {size // 1024} KB", stop)
    if figures[3] * 1024 < floor:
        find("heap", f"the banner's free heap, {figures[3]} KB, is below "
             f"the board description's floor of {floor // 1024} KB", stop)
    return figures


def card_heap_rule(path=K3_PLATFORM):
    """The board description's (firmware.heap, firmware.heap_free_min), in
    bytes, for the second sitting's heap line; ValueError, naming PATH,
    where it holds no such pair."""
    try:
        firmware = json.loads(pathlib.Path(path).read_bytes())["firmware"]
        rule = tuple(int(firmware[key], 16) for key in ("heap",
                                                        "heap_free_min"))
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise ValueError(f"{path}: no firmware.heap and heap_free_min "
                         f"({error})") from error
    return rule


def card_uboot(texts, start, board, memory, find, banner):
    """U-Boot's lines after its banner at START: once each, its DRAM line
    (MEMORY), its environment's (the card's MMC, OK), its product name's
    (board.json's), the training record's save, then the no-device line, the
    power chip's (its flag not the download mode's), and the no-partition
    line. A line counted zero times names a stop of its own only where
    U-Boot went on past its place: after U-Boot's BANNER, a later line of
    this list, or U-Boot's autoboot line; else, as without the banner, it
    names none. ({name: index}, {the DRAM size, the product name, the
    device's name, the power chip's value, the MAC addresses' count})."""
    found, counted = {}, []
    for name, pattern in (("DRAM:", CARD_DRAM),
                          ("Loading Environment from", CARD_ENVIRONMENT),
                          ("TLV item: product_name", CARD_PRODUCT),
                          ("save DDR training info", CARD_SAVE),
                          ("Could not find a valid device for",
                           CARD_NO_DEVICE),
                          ("read PMIC reg 0xab", CARD_PMIC),
                          ("NO partition bootfs in card",
                           CARD_NO_PARTITION)):
        counted.append((name, [(index, match) for index, text in enumerate(
            texts[start:], start) for match in [pattern.fullmatch(text)]
                               if match]))
    autoboot = any(map(UBOOT_AUTOBOOT.fullmatch, texts[start:]))
    for number, (name, hits) in enumerate(counted):
        past = banner and (autoboot or any(
            later for _, later in counted[number + 1:]))
        if len(hits) == 1:
            found[name] = hits[0]
        elif name == "Could not find a valid device for" and \
                "save DDR training info" in found and not hits:
            find("no-device", "the vendor's save of the training record "
                 "without its line that no valid flash device was found")
        else:
            find({"Loading Environment from": "environment-source"}.get(
                name, "uboot") if hits or past else "uboot", f"{len(hits)} "
                 f"{name!r} lines after U-Boot's banner, expected 1")
    size = found["DRAM:"][1].group(1) if "DRAM:" in found else None
    if size is not None and size != memory:
        find("uboot", f"U-Boot's memory {size!r} is not the sitting's "
             f"{memory!r}")
    source, loaded = found.get("Loading Environment from"), None
    if source:
        # Its OK ends its line, or stands alone on a later one before the
        # product name's line (or the autoboot line): between them, the
        # driver's lines, which CARD_REFUSED judges as any of U-Boot's.
        index, match = source
        end = found.get("TLV item: product_name", (None,))[0] or next(
            (at for at in range(index, len(texts))
             if UBOOT_AUTOBOOT.fullmatch(texts[at])), len(texts))
        loaded = 0 if match.group(2) == "OK" else next(
            (at - index for at in range(index + 1, end)
             if texts[at] == "OK"), None)
        if match.group(1) != "MMC":
            find("environment-source", f"U-Boot's environment came from "
                 f"{match.group(1)}, not from the card's MMC")
        if loaded is None:
            find("environment-source", "U-Boot's environment's load did not "
                 "end in OK")
    product = found.get("TLV item: product_name")
    if product and product[1].group(1) != board["product_name"]:
        find("product", f"U-Boot's product name {product[1].group(1)!r} is "
             f"not the board's {board['product_name']!r}")
    pmic = found.get("read PMIC reg 0xab")
    if pmic and int(pmic[1].group(1), 16) & CARD_PMIC_USB[0] == \
            CARD_PMIC_USB[1]:
        find("pmic-usb", f"the power chip's register 0xab holds "
             f"0x{pmic[1].group(1)}: its flag sends U-Boot into its download "
             f"mode over USB")
    device = found.get("Could not find a valid device for")
    macs = [match.group(1) for match in map(CARD_MAC.fullmatch, texts[start:])
            if match]
    return ({name: index for name, (index, _) in found.items()}, {
        "memory": size, "product": product[1].group(1) if product else None,
        "no_flash_device": device[1].group(1) if device else
        None, "pmic": f"0x{pmic[1].group(1)}" if pmic else None,
        "mac_addresses": ",".join(macs) or None, "environment_lines":
        None if loaded is None else str(loaded)})


def card_facts(capture, options, findings, facts):
    """The card mode (M11-B, B-8): (the banner's boot hart, U-Boot's device
    tree, which the shim must report). facts["card"] keeps, for evaluate()
    and main(): the observed facts (mvp/k3/observed.json's form), the
    banner's lines as printed, the notes, each finding that names its stop
    (CARD_STOPS), and first, the stop of the earliest stage that the boot
    did not reach: the boot ROM took the NOR, or no SPL banner (B4); no
    firmware banner; no U-Boot banner (the sitting's). That stage's finding
    names it; a later stage's line that is absent names no stop of its
    own. A line of the firmware's failure form after its banner's version
    line is a finding of the sitting's stop, which evaluate() puts first
    ("failures")."""
    board, memory = options["card_board"], options["card_memory"]
    reference = options.get("card_observed")
    card = {"sitting": board["sitting"], "tagged": [], "notes": [],
            "banner": [], "failures": []}
    facts.update(launcher_mode="card", card=card)

    def find(rule, text, stop=None):
        stop = stop or CARD_STOPS.get(rule)
        findings.append(f"{text} (stop {stop})" if stop else text)
        card["tagged"] += [(findings[-1], stop)] if stop else []
    lines = capture.loader
    texts = [uboot_text(line) for line in lines]
    spl, firmware, uboot, autoboot = ([
        index for index, text in enumerate(texts) if pattern.fullmatch(text)]
        for pattern in (SPL_BANNER, CARD_FIRMWARE, UBOOT_BANNER,
                        UBOOT_AUTOBOOT))
    loader = "\n".join(lines)
    rom, medium = rom_lines(loader), boot_medium(loader)
    stage = "nor" if medium == "nor" else "spl" if not spl else \
        "banner" if not firmware else "uboot" if not uboot else None
    card["first"] = stage and CARD_STOPS.get(stage,
                                             CARD_SITTINGS[board["sitting"]])
    # A second SPL or firmware banner is a second boot from reset in one
    # capture: stop B3's "a boot that the session did not plan". A second
    # U-Boot banner alone is not one (U-Boot's version command prints it).
    for rule, label, hits in (("second-boot" if spl else "spl",
                               "U-Boot SPL banner", spl),
                              ("second-boot" if firmware else "banner",
                               "firmware banner", firmware),
                              ("uboot", "U-Boot banner", uboot)):
        if len(hits) != 1:
            find(rule, f"{len(hits)} {label} lines before the markers, "
                 f"expected 1", card["first"] if rule == stage else None)
    if spl and medium == "none":
        find("rom", "no boot ROM line before the SPL banner")
    if medium == "nor":
        find("nor", "the boot ROM's lines are those of a boot from the NOR")
    for index in range(spl[0] if spl else 0, uboot[0] if uboot else
                       len(texts)):
        if CARD_SPL_ENVIRONMENT.fullmatch(texts[index]):
            find("spl-environment", f"line {index + 1}: {texts[index]!r}: "
                 f"the SPL loaded an environment, as it does on no boot "
                 f"from a card")
    values, fields, other = {}, [], []
    if len(firmware) == 1:
        end = next((index for index in uboot if index > firmware[0]),
                   len(lines))
        card["banner"], fields, other = card_banner(lines, firmware[0], end)
        for line in texts[firmware[0] + 1:end]:
            if CARD_FAILURE.fullmatch(line):
                find("failure", f"the firmware stopped: {line}",
                     CARD_SITTINGS[board["sitting"]])
                card["failures"].append(findings[-1])
        got = [label for label, _ in fields if label in CARD_FIELDS]
        for label in CARD_FIELDS:
            if got.count(label) != 1:
                find("banner", f"{got.count(label)} {label!r} lines in the "
                     f"firmware's banner, expected 1")
        if sorted(got) == sorted(CARD_FIELDS) and got != list(CARD_FIELDS):
            find("banner", "the firmware's banner's fields are out of order")
    for label, text in fields:
        values.setdefault(label, []).append(text)

    def value(label):
        return values[label][0] if len(values.get(label, ())) == 1 else None
    card_build(value, board, find)
    heap = card_heap(value, board, options["card_heap"], find)
    parked = card_domains(fields, board, find) if fields else "none"
    digest = value("Domain commit digest")
    if digest and board["digest"] and digest != board["digest"]:
        find("banner", f"the banner's digest {digest} is not board.json's "
             f"{board['digest']}")
    last = firmware[0] + len(card["banner"]) - 1 if fields else len(lines)
    card["notes"] = [f"line {index + 1}: {text!r} " + (
        "inside the firmware's banner" if index < last else
        "after the firmware's banner's last field")
                     for index, text in other]
    indexes, read = card_uboot(texts, uboot[0] + 1 if uboot else 0, board,
                               memory, find, bool(uboot))
    for number, text in enumerate(texts, 1):
        for rule, what, pattern in CARD_REFUSED:
            if pattern.search(text):
                find(rule, f"line {number}: {text[:80]!r}: {what}")
    order = [(name, hits[0]) for name, hits in (
        ("the SPL banner", spl), ("the firmware's banner", firmware),
        ("U-Boot's banner", uboot)) if len(hits) == 1]
    order += [(f"{name!r}", index) for name, index in indexes.items()]
    order += [("the autoboot line", autoboot[0])] if len(autoboot) == 1 \
        else []
    for (first, one), (second, two) in zip(order, order[1:]):
        if two < one:
            find("order", f"the card boot's lines are out of order: {second} "
                 f"before {first}")
            break
    fdt = uboot_load(capture, texts, options, findings, facts, CARD_NOISE)
    board_shim(capture, findings)
    firmware_facts = {key: value(label) for key, label in
                      CARD_HARDWARE.items()}
    firmware_facts.update(devices={key: value(label) for key, label in
                                   CARD_DEVICES.items()},
                          other_lines=[text for _, text in other])
    card["observed"] = {"schema": CARD_OBSERVED_SCHEMA, "rom": rom,
                        "firmware": firmware_facts,
                        "uboot": {"memory": read["memory"]}}
    if reference is not None:
        card_reference(card["observed"], reference, find,
                       rom_indexed(lines), card["notes"])
    card["facts"] = dict(
        sitting=board["sitting"], rom_lines=str(len(rom)),
        rom_sha256=hashlib.sha256("\n".join(rom).encode()).hexdigest()[:12],
        memory=read["memory"] or "none", product=read["product"] or "none",
        harts=value("Platform HART Count") or "none", **{
            key: firmware_facts[key] or "none" for key in CARD_HARDWARE
            if key.startswith(("pmp", "priv"))},
        digest=(digest or "none")[:12], parked=parked,
        heap_kb=",".join(map(str, heap)) if heap else "none",
        other_lines=str(len(other)),
        no_flash_device=read["no_flash_device"] or "none",
        pmic=read["pmic"] or "none",
        mac_addresses=read["mac_addresses"] or "none",
        environment_lines=read["environment_lines"] or "none",
        reference="none" if reference is None else "observed")
    facts.update(spl_banner=texts[spl[0]] if spl else "none",
                 uboot_banner=texts[uboot[0]] if uboot else "none",
                 boot_hart=value("Boot HART ID") or "none",
                 sbi_version=value("Runtime SBI Version") or "none")
    uboot_watchdog(texts, facts)
    hart = value("Boot HART ID")
    return (int(hart) if hart and hart.isdigit() else None), fdt


def card_reference(observed, reference, find, rom=(), notes=None):
    """With --observed: the banner's hardware facts and other lines, and
    U-Boot's memory size, are the first sitting's; and the ROM's lines,
    ROM [(index, line)] of the capture's, hold the first sitting's in their
    order, each other one a note in NOTES by its line's number: a card of
    another model than the first sitting's may make the ROM print more (a
    card's identity, a retry), which the plan records and does not stop
    on. Others among them are found by their own rules (a boot from the
    NOR, CARD_ROM_NOR)."""
    wanted, extra = list(reference["rom"]), []
    for index, line in rom:
        if wanted and line == wanted[0]:
            wanted.pop(0)
        else:
            extra.append((index, line))
    if wanted:
        find("reference", "the boot ROM's lines do not hold the first "
             "sitting's in their order")
    elif notes is not None:
        notes += [f"line {index + 1}: {line!r} a boot ROM line beside the "
                  "first sitting's" for index, line in extra]
    mine, theirs = observed["firmware"], reference["firmware"]
    pairs = [("the firmware's banner's other lines", mine["other_lines"],
              theirs["other_lines"]),
             ("U-Boot's memory", observed["uboot"]["memory"],
              reference["uboot"]["memory"])]
    pairs += [(label, mine[key], theirs[key])
              for key, label in CARD_HARDWARE.items()]
    pairs += [(label, mine["devices"][key], theirs["devices"][key])
              for key, label in CARD_DEVICES.items()]
    for what, got, want in pairs:
        if got != want:
            find("reference", f"{what} are not the first sitting's" if
                 isinstance(want, list) else
                 f"{what} {got!r} is not the first sitting's {want!r}")


def boundary_loader_findings(capture, boundary, boot_hart, facts):
    """M11-7: the firmware's digest line among the loader's lines, where
    the capture shows the firmware's banner and the tree holds a digest,
    and none elsewhere; a boundary-on run's boot hart is 0."""
    digests = [line for line in capture.loader if RECORD_TAG in line]
    banner = any(SBI_VERSION.search(line) for line in capture.loader)
    if boundary is None:
        return ["the firmware's commit digest or record before the markers "
                "of a boundary-off run"] if digests else []
    facts["boundary"] = "on"
    findings = [] if boot_hart in (None, 0) else [
        f"a boundary-on run's boot hart is {boot_hart}, not 0"]
    wanted = 1 if boundary.get("record") and banner else 0
    if len(digests) != wanted or not all(DIGEST_LINE.fullmatch(line)
                                         for line in digests):
        findings.append(f"{len(digests)} configuration digest lines before "
                        f"the markers, expected {wanted}")
    return findings


def shim_findings(stream, expect, boot_hart, kexec_fdt, findings, facts):
    """The start rule's line and the SHIM line; returns (rule hart, the
    stream after them)."""
    rule = None
    if stream and stream[0].text.startswith(RULE_TAG):
        match = RULE.fullmatch(stream[0].text)
        if not match:
            findings.append(f"line {stream[0].number}: malformed start-rule "
                            f"line {stream[0].text!r}")
        else:
            rule = int(match.group(1), 16)
            facts["rule_hart"] = str(rule)
        stream = stream[1:]
    declared = expect["outcome"].get("shim_line")
    if declared is not None:
        text = f"{RULE_TAG}boot_hart=0x{rule:x} starting hart 0" \
            if rule is not None else None
        if text != declared:
            findings.append(f"the start-rule line is {text!r}, not the "
                            f"declared {declared!r}")
    elif boot_hart is not None and (rule or 0) != boot_hart:
        findings.append(f"the loader's boot hart is {boot_hart}, but the "
                        f"start-rule line names "
                        f"{'none' if rule is None else f'0x{rule:x}'}")
    if stream and stream[0].text.startswith(SHIM_FAIL):
        findings.append(f"line {stream[0].number}: the start rule did not "
                        f"start hart 0 (mvp/README.md, item 137):"
                        f"{stream[0].text[len(SHIM_FAIL):]}")
        return rule, stream[1:]
    if not stream or not stream[0].text.startswith(SHIM_TAG):
        findings.append("no BE_K3_B3 SHIM line opens the monitor stream")
        return rule, stream
    match = SHIM_LINE.fullmatch(stream[0].text)
    if match:
        facts.update(zip(("hart", "base", "fdt", "dest", "bytes"),
                         (f"0x{value}" for value in match.groups())))
        if kexec_fdt is not None and int(match.group(3), 16) != kexec_fdt:
            findings.append(f"the shim's fdt 0x{match.group(3)} is not the "
                            f"handoff's 0x{kexec_fdt:x}")
    return rule, stream


def firmware_findings(line, rule, shim_rule, findings, facts,
                      boundary=False):
    """BE_MVP:02's statuses and started field (Plan revision M0-A.2); in a
    boundary-on run (M11-7), its on form: harts 1 and 2 STOPPED, none
    started, and no start rule."""
    if boundary:
        match = FIRMWARE_ON.fullmatch(line.text)
        if not match:
            findings.append(f"line {line.number}: malformed boundary-on "
                            f"BE_MVP:02 {line.text!r}")
            return None
        facts.update(started="none", firmware_boundary=match.group(3),
                     identity=match.group(6))
        findings += [f"BE_MVP:02 hart {hart} status {status} in a "
                     f"boundary-on run" for hart, status in
                     ((1, match.group(4)), (2, match.group(5)))
                     if status != "1"]
        if rule is not None:
            findings.append("a start-rule line in a boundary-on run")
        return None
    match = FIRMWARE.fullmatch(line.text)
    if not match:
        findings.append(f"line {line.number}: malformed BE_MVP:02 "
                        f"{line.text!r}")
        return None
    statuses = {int(hart): int(status) for hart, status in
                (pair.split(":") for pair in match.group(3).split(","))}
    started = None if match.group(4) == "none" else int(match.group(4))
    facts["started"] = match.group(4)
    want = None if shim_rule else rule
    if started != want:
        findings.append(f"BE_MVP:02 started={match.group(4)}, but the shim "
                        f"names {'no STARTED hart' if want is None else want}")
    for hart, status in sorted(statuses.items()):
        if status != (0 if hart == started else 1):
            findings.append(f"BE_MVP:02 hart {hart} status {status} with "
                            f"started={match.group(4)}")
    return started


def run_harts(expect):
    """The run's domain harts, as its BE_MVP:01 line names them."""
    for entry in expect["control_lines"]:
        match = re.search(r"^BE_MVP:01 .* harts=([0-9,]+) ",
                          entry["template"])
        if match:
            return [int(hart) for hart in match.group(1).split(",")[1:]]
    return []


def round_findings(name, lines, free, prefix=False):
    """M16: a remap role's round lines (REMAP_FREE) and its list's round
    templates FREE pair one to one, each line matching its own template,
    and each line lies between the role's map line and its end line.
    Under PREFIX (a run that may end the VS domain anywhere) each line
    pairs with a template of its own, a template may be left with no
    line, and the end line may be absent."""
    findings, mate = [], {}
    marks = [at for at, line in enumerate(lines) if line.text.startswith(
        ("MVPINIT 21 REMAP map ", "MVPINIT 21 REMAP end "))] + [len(lines)]

    def pair(at, seen):
        # An augmenting path from line AT (Kuhn's); MATE, template to line.
        for index, pattern in enumerate(free):
            if index not in seen and re.fullmatch(pattern, lines[at].text):
                seen.add(index)
                if index not in mate or pair(mate[index], seen):
                    mate[index] = at
                    return True
        return False
    for at, line in enumerate(lines):
        if line.text.startswith(REMAP_FREE) and (
                not pair(at, set()) or len(marks) not in (3, 3 - prefix) or
                not marks[0] < at < marks[1]):
            findings.append(f"line {line.number}: {name}'s round line "
                            f"{line.text[:60]!r} pairs with no template of "
                            f"its own, or lies outside its map and end")
    return findings + [f"{name}'s round template {pattern!r} pairs with no "
                       f"line" for index, pattern in enumerate(free)
                       if index not in mate and not prefix]


def domain_findings(domain, lines, expect, pins, sbi_time, prefix=False,
                    optional=()):
    """One domain's stream in a passing run (B7's guest rules). PREFIX: the
    run may end the domain anywhere (M2's no-grant-check), so its lines
    need only be a prefix of its required ones, with no gap; OPTIONAL,
    full-line patterns of init lines it may also print. M16: a remap
    role's round lines are round_findings()'s; its other lines are
    matched in order."""
    findings = []
    name = f"G{domain}"
    templates = []
    own = expect["domain_lines"]
    # Item 191's test rows (mgmt_mark()): the roles' lines, each by its form.
    if "mgmt_test" in expect:
        optional = tuple(optional) + RESTART_GUEST_FORMS
    # v1 lists one set for both domains; v2 gives each domain its own.
    if isinstance(own, dict):
        own = own.get(str(domain), [])
    for template in own:
        steps = re.search(r"n=<i>/([0-9]+) ", template)
        if steps:
            templates += [template.replace("<i>", str(step)) for step in
                          range(1, int(steps.group(1)) + 1)]
        elif not (sbi_time and SSTC_LINE in template):
            templates.append(template)
    patterns = [domain_pattern(template, domain, pins,
                               expect.get("domain_placeholders"))
                for template in templates]
    inits = [pattern for template, pattern in zip(templates, patterns)
             if template.startswith("MVPINIT ")]
    free = [pattern for template, pattern in zip(templates, patterns)
            if "protocol" in expect and template.startswith(REMAP_FREE)]
    kept = [(template, pattern) for template, pattern in
            zip(templates, patterns) if pattern not in free]
    templates = [template for template, _ in kept]
    patterns = [pattern for _, pattern in kept]
    if "protocol" in expect:
        findings += round_findings(name, lines, free, prefix)
    position, last = 0, -1
    for at, line in enumerate(lines):
        body = line.text
        exempt = ("panic",) if "] Kernel command line: " in body else ()
        for pattern in expect["rejected"]:
            if pattern in body and pattern not in exempt:
                findings.append(f"line {line.number}: rejected {pattern!r} "
                                f"in {name} line {body[:80]!r}")
        if sbi_time and SSTC_LINE in body:
            findings.append(f"line {line.number}: the sbi-time {name} "
                            f"reported the Sstc timer")
        if body.startswith("MVPINIT ") and \
                not any(re.fullmatch(init, body)
                        for init in inits + list(optional)):
            findings.append(f"line {line.number}: unexpected {name} init "
                            f"line {body!r}")
        if position < len(patterns) and re.fullmatch(patterns[position],
                                                      body):
            position, last = position + 1, at
    skipped = [line for line in lines[last + 1:] if any(
        re.fullmatch(pattern, line.text) for pattern in
        patterns[position + 1:])] if prefix else []
    if position < len(patterns) and (not prefix or skipped):
        findings.append(f"{name} lacks the required line "
                        f"{templates[position]!r} (or a later one is out of "
                        f"order)")
    # M16: a round template is bounded by its pairing (round_findings()).
    for init in [init for init in inits if init not in free]:
        count = sum(1 for line in lines if re.fullmatch(init, line.text))
        if count > 1:
            findings.append(f"{name} init line {init!r} appears {count} "
                            f"times")
    times = [int(step.group(3)) for step in
             (STEP.fullmatch(line.text) for line in lines) if step]
    if any(later <= earlier for earlier, later in zip(times, times[1:])):
        findings.append(f"{name} step times t_ms={times} do not rise")
    window_k = expect["domains"][domain]["bytes"] // 1024
    for line in lines:
        memory = re.search(r"\] Memory: ([0-9]+)K/", line.text)
        if memory and int(memory.group(1)) > window_k:
            findings.append(f"{name}: {memory.group(1)}K available exceeds "
                            f"the {window_k}K window")
    return findings


def guest_id_findings(capture):
    """Each domain line that names a guest names its own (the binding of
    the prefix to the domain)."""
    findings = []
    for domain, lines in enumerate(capture.domains):
        for line in lines:
            for pattern in GUEST_IDS:
                named = pattern.search(line.text)
                if named and named.group(1) != str(domain):
                    findings.append(f"line {line.number}: a G{domain} line "
                                    f"names guest {named.group(1)!r}")
    return findings


def counter_rule(name, rule, value, where):
    if "exact" in rule and value != rule["exact"]:
        return f"{where}: {name}={value}, expected exactly {rule['exact']}"
    if "min" in rule and not rule["min"] <= value <= rule["max"]:
        return (f"{where}: {name}={value} is outside {rule['min']}-"
                f"{rule['max']}")
    return None


def domain_counter(name, rule, domain, value, where):
    """counter_rule() with RULE as it holds VS domain DOMAIN: the rule
    that it gives for that VS domain where it gives one for each ({"0":
    rule, ...}; M18-3b), else itself; and a finding where the rule so
    chosen is neither exact nor min and max, which counter_rule() would
    pass."""
    rule = rule[str(domain)] if str(domain) in rule else rule
    if "exact" not in rule and "min" not in rule:
        return f"{where}: {name}={value} has no rule that holds it"
    return counter_rule(name, rule, value, where)


def tick_signalling(expect):
    return "tick" in expect.get("exit_classes", ())


def probe_match(expect, text):
    return (TICK_PROBE if tick_signalling(expect) else IPI_PROBE).fullmatch(
        text)


def sbi_findings(expect, domain, values, where):
    """sbi as the sum of its terms (M0's and M1's call classes, all
    printed; M2's sbi_terms, which add mgmt, hart 0's requests, which the
    :12 line does not print): the printed terms' sum, plus each unprinted
    term's exact count (sbi_derived)."""
    terms = expect.get("sbi_terms", CALL_CLASSES)
    printed = sum(values[term] for term in terms if term in values)
    unprinted = [term for term in terms if term not in values]
    if not unprinted:
        return [] if values["sbi"] == printed else [
            f"{where}: sbi={values['sbi']} is not the sum {printed} of the "
            f"call classes"]
    rules = [expect.get("sbi_derived", {}).get(term, {}).get(str(domain), {})
             for term in unprinted]
    if any("exact" not in rule and set(rule) != {"min", "max"}
           for rule in rules):
        return [f"{where}: the sbi terms {unprinted} have no exact count"]
    counts = [rule.get("exact") for rule in rules]
    if None not in counts:
        if values["sbi"] - printed != sum(counts):
            return [f"{where}: sbi={values['sbi']} less its printed terms is "
                    f"{values['sbi'] - printed}, not " + " + ".join(
                        f"{term}={count}" for term, count in
                        zip(unprinted, counts))]
        return []
    # M7-4's dbcn_input, the served reads of a domain with console input,
    # which the guest's polling paces: within its range.
    low = sum(rule.get("exact", rule.get("min")) for rule in rules)
    high = sum(rule.get("exact", rule.get("max")) for rule in rules)
    if not low <= values["sbi"] - printed <= high:
        return [f"{where}: sbi={values['sbi']} less its printed terms is "
                f"{values['sbi'] - printed}, outside {low}-{high}, the sum "
                f"of " + " + ".join(unprinted)]
    return []


def terminated_findings(state, domain, binding, match, counters, budget,
                        findings, facts, entry=None):
    """A domain another terminated (M2): its DOMAIN_TERMINATED's hart, its
    exits within the counters' range, and its ticks after its entry and
    within the budget; returns its end, for the run's intervals. M18-3c:
    ENTRY, the entry of a restarted VS domain's last run (its
    DOMAIN_RESTARTED's entered=), in place of its first entry, as hart 0's
    overlap takes it."""
    where = f"G{domain}'s DOMAIN_TERMINATED"
    values = {"hart": int(match.group(1)), "exits": int(match.group(4)),
              "ticks": int(match.group(6), 16), "entered": 0}
    if values["hart"] != binding["hart"]:
        findings.append(f"{where}: hart={values['hart']}, but the binding "
                        f"names {binding['hart']}")
    finding = counter_rule("exits", counters["exits"], values["exits"],
                           where)
    if finding:
        findings.append(finding)
    entered = state.matched.get(("BE_MVP:10", domain))
    ticks = re.search(rf" ticks=({HEX})$", entered.text) if entered \
        else None
    if ticks:
        values["entered"] = int(ticks.group(1), 16)
    if entry is not None:
        values["entered"] = entry
    if not values["entered"] < values["ticks"] <= budget:
        findings.append(f"{where}: ticks=0x{values['ticks']:x} is not after "
                        f"its entry and within the budget")
    facts[f"exits_g{domain}"] = str(values["exits"])
    return values


def first_entry(state, domain):
    """DOMAIN's BE_MVP:10 ticks, or 0."""
    entered = state.matched.get(("BE_MVP:10", domain))
    ticks = re.search(rf" ticks=({HEX})$", entered.text) if entered else None
    return int(ticks.group(1), 16) if ticks else 0


def shutdown_findings(state, capture, expect, budget, findings, facts,
                      denials=None, requests=0, last=None):
    """Each BE_MVP:12's counters and sums, and BE_MVP:13 (Markers,
    Consistency and Concurrency), with each domain's DENY lines (DENIALS,
    {domain: count}, M1) in its exits and every one in the drained
    records, as each of hart 0's REQUESTS (BE_MVP:MGMT lines, M2); a v3
    scenario's sbi holds its printed terms and each unprinted one
    (sbi_terms; mgmt, sbi_derived's exact count), and a domain another
    terminated ends at its DOMAIN_TERMINATED (exits, ticks) instead of a
    shutdown; returns the parsed ends. M18-3b: LAST, by VS domain, (lines,
    entered, denials, requests), a restarted VS domain's last run, which
    its shutdown's totals are of; the overlap floor (M0's plan, Q5) is
    then over each VS domain's boot, from its first entry."""
    denials = denials or {}
    last = last or {}
    counters = dict(expect["counters"])
    counter_names = COUNTERS if tick_signalling(expect) else LEGACY_COUNTERS
    shutdown_re = SHUTDOWN if tick_signalling(expect) else LEGACY_SHUTDOWN
    if "restart" in expect:
        counter_names, shutdown_re = COUNTERS + ("take",), RESTART_SHUTDOWN
    if expect["outcome"].get("time_above_zero"):
        counters["time"] = {"min": 1, "max": counters["exits"]["max"]}
    shutdowns = {}
    for domain, binding in enumerate(expect["domains"]):
        line = state.matched.get(("BE_MVP:12", domain))
        match = shutdown_re.fullmatch(line.text) if line else None
        if not match:
            ended = TERMINATED.fullmatch(line.text) if line else None
            if ended:
                shutdowns[domain] = terminated_findings(
                    state, domain, binding, ended, counters, budget,
                    findings, facts, last.get(domain, (None, None))[1])
            continue
        count_end = 2 + len(counter_names)
        values = dict(zip(("hart", "domain") + counter_names,
                          (int(value) for value in
                           match.groups()[:count_end])))
        values.update(zip(("ring_peak", "entered", "ticks"),
                          (int(value, 16) for value in
                           match.groups()[count_end:])))
        shutdowns[domain] = values
        where = f"G{domain}'s BE_MVP:12"
        if values["hart"] != binding["hart"]:
            findings.append(f"{where}: hart={values['hart']}, but the "
                            f"binding names {binding['hart']}")
        for name, rule in sorted(counters.items()):
            # M18-3b: a counter that its expectation gives for each VS
            # domain, {"0": rule, ...} (a restart test row's refused); one
            # that gives none for this VS domain holds nothing: a finding.
            finding = domain_counter(name, rule, domain, values[name], where)
            if finding:
                findings.append(finding)
        if tick_signalling(expect):
            interval = values["ticks"] - values["entered"] \
                if values["ticks"] >= values["entered"] else 0
            maximum = (interval + TICK_PERIOD - 1) // TICK_PERIOD + 1
            if values["tick"] < 1 or values["tick"] > maximum:
                findings.append(
                    f"{where}: tick={values['tick']} is not in 1..{maximum} "
                    f"for its 0x{interval:x}-tick run")
        if values["ring_peak"] > RING_PEAK_BUDGET:
            findings.append(f"{where}: ring_peak=0x{values['ring_peak']:x} "
                            f"is above half the ring (stop condition 3)")
        names = expect.get("exit_sum", ["sbi", "ipi"])
        count, entry, denied, asked = last.get(domain, (
            len(capture.domains[domain]), None, denials.get(domain, 0),
            None))
        total = sum(denied if name == "denials" else values[name]
                    for name in names)
        findings += exits_findings(expect, domain, binding["hart"],
                                   values["exits"], total, names, facts)
        # M18-3b: a restarted VS domain's last run's requests, not its
        # boot's (restart_findings() holds each earlier run's).
        derived = expect.get("sbi_derived", {})
        findings += sbi_findings(expect if asked is None else dict(
            expect, sbi_derived=dict(derived, mgmt=dict(
                derived.get("mgmt", {}), **{str(domain): {
                    "exact": asked}}))), domain, values, where)
        if values["lines"] != count:
            findings.append(f"{where}: lines={values['lines']} is not the "
                            f"{count} lines printed")
        entered = state.matched.get(("BE_MVP:10", domain))
        ticks = re.search(rf" ticks=({HEX})$", entered.text) if entered \
            else None
        if entry is not None:
            if entry != values["entered"]:
                findings.append(f"{where}: entered=0x{values['entered']:x} "
                                f"is not its last run's entry, 0x{entry:x}")
        elif not ticks or int(ticks.group(1), 16) != values["entered"]:
            findings.append(f"{where}: entered=0x{values['entered']:x} is "
                            f"not its BE_MVP:10 ticks")
        if not values["entered"] < values["ticks"] <= budget:
            findings.append(f"{where}: ticks=0x{values['ticks']:x} is not "
                            f"after its entry and within the budget")
        facts[f"exits_g{domain}"] = str(values["exits"])
    line = state.matched.get(("BE_MVP:13", None))
    match = COMPLETE.fullmatch(line.text) if line else None
    if match and len(shutdowns) == len(expect["domains"]):
        domains, records, wakes = (int(value) for value in match.groups()[:3])
        idle, overlap, ticks = (int(value, 16) for value in
                                match.groups()[3:])
        drained = sum(len(lines) for lines in capture.domains) + sum(
            1 for key, _ in state.sequence if key[0] in CHAINED) + sum(
            denials.values()) + requests
        if domains != len(expect["domains"]):
            findings.append(f"BE_MVP:13 domains={domains}")
        if records != drained:
            findings.append(f"BE_MVP:13 records={records} is not the "
                            f"{drained} lines its records printed")
        if idle > ticks or ticks > budget or \
                ticks < max(value["ticks"] for value in shutdowns.values()):
            findings.append(f"BE_MVP:13 ticks=0x{ticks:x} idle_ticks="
                            f"0x{idle:x} are not within the run")
        if tick_signalling(expect):
            maximum = (ticks + TICK_PERIOD - 1) // TICK_PERIOD + 1
            if wakes < 1 or wakes > maximum:
                findings.append(f"BE_MVP:13 wakes={wakes} is not in "
                                f"1..{maximum} for 0x{ticks:x} run ticks")
        spans = [(value["entered"], value["ticks"])
                 for value in shutdowns.values()]
        computed = max(0, min(end for _, end in spans) -
                       max(start for start, _ in spans))
        shorter = min(end - start for start, end in spans)
        if overlap != computed:
            findings.append(f"BE_MVP:13 overlap_ticks=0x{overlap:x} is not "
                            f"the intervals' 0x{computed:x}")
        # M18-3b: the floor over each VS domain's boot, from its first
        # entry, where its last run's interval is what hart 0 measures.
        if last:
            spans = [(first_entry(state, domain), value["ticks"])
                     for domain, value in shutdowns.items()]
            computed = max(0, min(end for _, end in spans) -
                           max(start for start, _ in spans))
            shorter = min(end - start for start, end in spans)
        if 2 * computed < shorter:
            findings.append(f"the domains overlap for 0x{computed:x} ticks, "
                            f"below half the shorter interval 0x{shorter:x} "
                            f"(the overlap floor, Q5)")
        facts.update(records=str(records), wakes=str(wakes),
                     overlap_ticks=f"0x{computed:x}",
                     shorter_ticks=f"0x{shorter:x}")
    return shutdowns


def stop_line(state, domain):
    """DOMAIN's first BE_MVP:12 line: its shutdown, or the transition
    (paused, terminated) after which its guest runs no more (M2)."""
    return next((line for key, line in state.sequence
                 if key == ("BE_MVP:12", domain)), None)


def cross_findings(state, capture, expect, phase_end=None):
    """Cross-stream order, only where the scenario declares it: a domain's
    lines after its own BE_MVP:10 (and before its first :12 and
    PHASE_END), and its :11 after its first line."""
    findings = []
    for domain, lines in enumerate(capture.domains):
        entered = state.matched.get(("BE_MVP:10", domain))
        stopped = stop_line(state, domain)
        ping = state.matched.get(("BE_MVP:11", domain))
        for line in lines:
            if entered is None or line.number < entered.number:
                findings.append(f"line {line.number}: G{domain} line before "
                                f"its BE_MVP:10")
            elif stopped is not None and line.number > stopped.number:
                findings.append(f"line {line.number}: G{domain} line after "
                                f"its BE_MVP:12")
            elif phase_end is not None and line.number > phase_end:
                findings.append(f"line {line.number}: G{domain} line after "
                                f"the failure")
        if ping is not None and (not lines or ping.number < lines[0].number):
            findings.append(f"line {ping.number}: G{domain}'s BE_MVP:11 "
                            f"before its first line")
    return findings


def alternations(order):
    return sum(1 for before, after in zip(order, order[1:])
               if before != after)


def monitor_value_findings(state, pins):
    """:09's WARL hedeleg, and :04/:06 against the kernel pins."""
    findings = []
    for key, line in state.sequence:
        if key[0] == "BE_MVP:09":
            value = re.search(rf" hedeleg=({HEX}) ", line.text)
            if value and (int(value.group(1), 16) & ~HEDELEG or
                          int(value.group(1), 16) & HEDELEG_REQUIRED !=
                          HEDELEG_REQUIRED):
                findings.append(f"line {line.number}: hedeleg="
                                f"{value.group(1)} is not a WARL reading of "
                                f"0x{HEDELEG:x}")
        if key[0] in ("BE_MVP:04", "BE_MVP:06"):
            for field, pin in (("kernel_bytes", "kernel_bytes"),
                               ("image_size", "image_size")):
                value = re.search(rf" {field}=({HEX})", line.text)
                if value and int(value.group(1), 16) != pins[pin]:
                    findings.append(f"line {line.number}: {field}="
                                    f"{value.group(1)} is not the pin "
                                    f"0x{pins[pin]:x}")
    return findings


def deny_counts(lines):
    """Each domain's DENY lines, {domain: count}, by the domain they name."""
    counts = {}
    for line in lines:
        named = re.search(r" domain=([0-9]+) ", line.text)
        domain = int(named.group(1)) if named else -1
        counts[domain] = counts.get(domain, 0) + 1
    return counts


def denial_report(text, io):
    """A denial report's fields, or None when it is malformed: M1's
    MVPINIT 08 line, or (IO, a v4 scenario's guest) an MVPINIT 17 ACCESS
    line of a be.act access or an MVPINIT 19 FILE line of a uload, whose
    op is lw; theirs have no va or pc."""
    if not io:
        seen = DENIED.fullmatch(text)
        return seen and {
            "access": seen.group(2), "op": None,
            "gpa": int(seen.group(3), 16), "va": int(seen.group(4), 16),
            "pc": int(seen.group(5), 16), "unchanged": seen.group(9),
            "observed": (int(seen.group(6)), int(seen.group(7)),
                         seen.group(8)) == (SIGSEGV, SEGV_ACCERR, "1"),
            "shown": f"signo={seen.group(6)} code={seen.group(7)} "
                     f"observed={seen.group(8)}"}
    access, upload = IO_ACCESS.fullmatch(text), IO_FILE.fullmatch(text)
    if access:
        return {"access": "store" if access.group(2)[0] == "s" else "load",
                "op": access.group(2), "gpa": int(access.group(3), 16),
                "va": None, "pc": None, "unchanged": "-",
                "observed": (int(access.group(5)), int(access.group(6)),
                             access.group(7)) == (SIGSEGV, SEGV_ACCERR,
                                                  "denied"),
                "shown": f"signo={access.group(5)} code={access.group(6)} "
                         f"outcome={access.group(7)}"}
    return upload and {
        "access": "load", "op": "lw", "gpa": int(upload.group(1), 16),
        "va": None, "pc": None, "unchanged": "-",
        "observed": upload.group(3) == "denied",
        "shown": f"result={upload.group(3)}"}


def denial_findings(capture, state, expect, denies, facts, prefix=()):
    """The denial log against the guests' reports (planning/mvp-m1-plan.md,
    "The denial log against the guests' reports", rules 1 to 4): for each
    domain d, its DENY lines D1..Dn in capture order, its MVPINIT 08 lines
    R1..Rm, and its expected denials E1..Ek. A domain in PREFIX, which
    another's request may end anywhere in its run (M2's no-grant-check),
    shows E1..En only, n <= k, and Rn may be cut off (m = n or n - 1).
    M15-3f: a v4 scenario's guests report by their be.act and be.file
    lines (denial_report()), each report's op its expected one's."""
    findings, parsed = [], {}
    io = "units" in expect
    for line in denies:
        match = DENY.fullmatch(line.text)
        if not match:
            findings.append(f"line {line.number}: malformed BE_MVP:DENY line "
                            f"{line.text[:80]!r}")
            continue
        values = {key: value if key == "kind" else int(value, 0)
                  for key, value in zip(DENY_FIELDS, match.groups())}
        if values["domain"] >= len(expect["domains"]):
            findings.append(f"line {line.number}: a DENY line names domain "
                            f"{values['domain']}, which the binding lacks")
            continue
        parsed.setdefault(values["domain"], []).append((line, values))
    for domain, binding in enumerate(expect["domains"]):
        name = f"G{domain}"
        log = parsed.get(domain, [])
        reports = [(line, denial_report(line.text, io))
                   for line in capture.domains[domain]
                   if (line.text.startswith("MVPINIT 17 ACCESS ") and
                       " expect=deny " in line.text) or
                   line.text.startswith("MVPINIT 19 FILE op=uload ")] \
            if io else [(line, denial_report(line.text, io))
                        for line in capture.domains[domain]
                        if line.text.startswith("MVPINIT 08 ")]
        expected = expect["denials"].get(str(domain), [])
        facts[f"denials_g{domain}"] = str(len(log))
        if domain in prefix:
            if not len(log) - 1 <= len(reports) <= len(log) <= \
                    len(expected):
                findings.append(f"{name}: {len(log)} BE_MVP:DENY lines and "
                                f"{len(reports)} MVPINIT 08 reports are not "
                                f"a prefix of its {len(expected)} expected "
                                f"denials")
            # A last DENY line whose report the run's end cut off.
            reports += [(None, None)] * (len(log) - len(reports))
        elif not len(log) == len(reports) == len(expected):
            findings.append(f"{name}: {len(log)} BE_MVP:DENY lines, "
                            f"{len(reports)} MVPINIT 08 reports, and "
                            f"{len(expected)} expected denials differ")
        entered = state.matched.get(("BE_MVP:10", domain))
        stopped = stop_line(state, domain)
        for index, ((line, deny), (report, seen), entry) in enumerate(
                zip(log, reports, expected), 1):
            where = f"line {line.number}: {name} denial {index}"
            if not re.fullmatch(entry["line"]["regex"], line.text) or \
                    deny["hart"] != binding["hart"]:
                findings.append(f"{where}: {line.text[:60]!r} is not "
                                f"{entry['line']['template'][:60]!r}")
            if entered is None or line.number < entered.number or \
                    (stopped is not None and line.number > stopped.number):
                findings.append(f"{where}: not between its BE_MVP:10 and "
                                f":12")
            if report is None:
                # PREFIX's last denial, its report cut off: its line alone.
                if deny["seq"] != index:
                    findings.append(f"{where}: seq={deny['seq']}, not "
                                    f"{index}")
                continue
            if seen is None:
                findings.append(f"line {report.number}: malformed "
                                f"{report.text[:10]} line "
                                f"{report.text[:80]!r}")
                continue
            gpa, access = int(entry["gpa"], 16), entry["access"]
            r_gpa, va, pc = seen["gpa"], seen["va"], seen["pc"]
            if seen["op"] != entry.get("op"):
                findings.append(f"{where}: the report's op={seen['op']} is "
                                f"not the expected {entry.get('op')}")
            # 1: Di's seq is i, and Di precedes Ri.
            if deny["seq"] != index:
                findings.append(f"{where}: seq={deny['seq']}, not {index}, "
                                f"the order the guest reports")
            if line.number > report.number:
                findings.append(f"{where}: follows its report at line "
                                f"{report.number}; the record precedes the "
                                f"resume")
            # 2: gpa, htval (64-bit, alias-rejecting), stval, sepc.
            if not deny["gpa"] == r_gpa == gpa:
                findings.append(f"{where}: the DENY line's gpa=0x"
                                f"{deny['gpa']:x}, the report's 0x{r_gpa:x}, "
                                f"and the expected 0x{gpa:x} differ")
            if deny["htval"] != gpa >> 2:
                findings.append(f"{where}: htval=0x{deny['htval']:x} is not "
                                f"the GPA 0x{gpa:x} >> 2, compared as 64-bit "
                                f"values")
            if va is not None and (deny["stval"] != va or
                                   deny["sepc"] != pc):
                findings.append(f"{where}: stval=0x{deny['stval']:x} sepc=0x"
                                f"{deny['sepc']:x} are not the report's va=0x"
                                f"{va:x} pc=0x{pc:x}")
            # 3: cause and injected, kind, htinst.
            if seen["access"] != access or \
                    (deny["cause"], deny["injected"]) != ACCESS_FAULT[access]:
                findings.append(f"{where}: cause=0x{deny['cause']:x} "
                                f"injected=0x{deny['injected']:x} for a "
                                f"reported {seen['access']}, not the access "
                                f"fault for the expected {access}")
            if deny["kind"] != entry["kind"]:
                findings.append(f"{where}: kind={deny['kind']} is not the "
                                f"sealed record's {entry['kind']}")
            if deny["htinst"] not in (HTINST[access] if seen["op"] is None
                                      else (0, IO_HTINST[seen["op"]])):
                findings.append(f"{where}: htinst=0x{deny['htinst']:x} is "
                                f"neither zero nor the init's transformed "
                                f"{access}")
            # 4: the report shows the fault observed (and the page kept).
            if not seen["observed"]:
                findings.append(f"line {report.number}: {name} reports "
                                f"{seen['shown']}")
            if access == "store" and seen["unchanged"] not in ("1", "-"):
                findings.append(f"line {report.number}: {name} reports "
                                f"unchanged={seen['unchanged']}: the denied "
                                f"store changed the page")
        vstvecs = sorted({deny["vstvec"] for _, deny in log})
        if len(vstvecs) > 1 or any(vstvec & 3 for vstvec in vstvecs):
            findings.append(f"{name}: the DENY lines show vstvec "
                            f"{[hex(vstvec) for vstvec in vstvecs]}, not one "
                            f"in Direct mode")
    return findings, parsed


def remap_findings(capture, state, expect, remaps, denies, facts,
                   named=None):
    """M16's remap (planning/mvp-m16-design.md, 4.4 to 4.8), against the
    expectation's protocol: hart 0's :21 lines and its DENY lines, each
    taken out of its order. The :21 forms; REQUEST numbers from 1, rising
    by one, each REQUEST's RECORD before the next REQUEST; the requests,
    in order, the protocol's steps (change and step from 1, VS domain,
    hart, action, and the change's target state); a change's first
    REQUEST not before its tick; each RECORD its REQUEST's, its hgatp its
    state's root's, its waited at most the bound; for each VS domain its
    RECORD and RIGHTS lines alternating, each RIGHTS with the state and
    the position of the RECORD before it. In a passing run, every
    declared step's three lines, each before :14, and each VS domain's
    last RIGHTS before its stop line; a failing run's lines may stop
    anywhere, and may follow both shutdowns (the bound's failure). Each
    DENY line is judged by the state that its VS domain's last RIGHTS
    set, the state at boot before any: its access's kind in that state,
    its seq from 1, its injected cause, and its htval; and against its
    guest's account (below). NAMED, where given, takes each finding that a
    test row may name: (rule, change, step), its text."""
    protocol = expect["protocol"]
    states = {entry["index"]: {domain["domain"]: domain
                               for domain in entry["domains"]}
              for entry in protocol["states"]}
    steps = [(index, number, step["domain"], step["hart"], step["kind"],
              change["to"])
             for index, change in enumerate(protocol["changes"], 1)
             for number, step in enumerate(change["steps"], 1)]
    harts = [binding["hart"] for binding in expect["domains"]]
    findings, asked, pending, rights, count = [], None, {}, {}, 0
    for line in remaps:
        kind = line.text[len(REMAP_PREFIX):].split(" ", 1)[0]
        form, fields = REMAP_FORMS.get(kind, (None, ()))
        match = form.fullmatch(line.text) if form else None
        if not match:
            findings.append(f"line {line.number}: malformed BE_MVP:21 line "
                            f"{line.text[:70]!r}")
            continue
        values = {key: value if key == "action" else int(value, 0)
                  for key, value in zip(fields, match.groups())}
        where, domain = f"line {line.number}: {kind}", values["domain"]
        if domain >= len(harts) or values["hart"] != harts[domain]:
            findings.append(f"{where} names VS domain {domain} on hart "
                            f"{values['hart']}, which no binding has")
            continue
        if kind == "REQUEST":
            count += 1
            if asked is not None and "taken" not in asked:
                findings.append(f"{where} {values['number']} comes before "
                                f"request {asked['number']}'s RECORD")
            got = tuple(values[key] for key in ("change", "step", "domain",
                                                "hart", "action", "state"))
            wanted = steps[count - 1] if count <= len(steps) else None
            if values["number"] != count or got != wanted:
                findings.append(f"{where} {values['number']} {got} is not "
                                f"the protocol's request {count} {wanted}")
            elif values["step"] == 1 and values["tick"] < \
                    protocol["changes"][values["change"] - 1]["tick"]:
                findings.append(f"{where} of change {values['change']} at "
                                f"tick {values['tick']}, before its tick")
            asked = dict(values)
        elif kind == "RECORD":
            root = states.get(values["state"], {}).get(domain, {})
            if asked is None or "taken" in asked or any(
                    values[key] != asked[key] for key in (
                        "change", "step", "domain", "state", "number")):
                findings.append(f"{where} {values['number']} is not the last"
                                f" REQUEST's")
            elif values["hgatp"] != int(root.get("hgatp", "-1"), 0):
                findings.append(f"{where} hgatp 0x{values['hgatp']:x} is not"
                                f" state {values['state']}'s root's")
                if named is not None:
                    named["record-hgatp", values["change"],
                          values["step"]] = findings[-1]
            if values["waited"] > protocol["step_bound_ticks"]:
                findings.append(f"{where} waited {values['waited']}, beyond "
                                f"the bound")
            if pending.get(domain) is not None:
                findings.append(f"{where} follows VS domain {domain}'s last "
                                f"RECORD with no RIGHTS")
            if asked is not None:
                asked["taken"] = True
            pending[domain] = (values["state"], values["position"])
        else:
            if pending.get(domain) != (values["state"], values["position"]):
                findings.append(f"{where} state {values['state']} position "
                                f"0x{values['position']:x} is not VS domain "
                                f"{domain}'s last RECORD's")
            pending[domain] = None
            rights.setdefault(domain, []).append((line.number,
                                                  values["state"]))
    facts["remap_requests"] = str(count)
    if expect["outcome"].get("pass"):
        end = next((line for line in capture.monitor
                    if line.text.startswith("BE_MVP:14 ")), None)
        if count != len(steps) or (asked and "taken" not in asked) or \
                any(value is not None for value in pending.values()):
            findings.append(f"{count} requests of the protocol's "
                            f"{len(steps)}, or one with no RECORD or RIGHTS, "
                            f"in a passing run")
        if end is None or any(line.number > end.number for line in remaps):
            findings.append("a BE_MVP:21 line after :14 in a passing run")
        for domain, seen in sorted(rights.items()):
            stop = stop_line(state, domain)
            if stop is None or seen[-1][0] > stop.number:
                findings.append(f"G{domain}'s last RIGHTS comes after its "
                                f"stop line in a passing run")
    boot = protocol["changes"][0]["from"] if protocol["changes"] else \
        protocol["last_state"]
    pages = [int(page["gpa"], 0) for page in expect["pages"]]
    # Each VS domain's map line, and the refused rounds of each kind that
    # its account shows: from a refused line to the next line of its kind,
    # or to the end line's round, inclusive (the end is judged after a
    # round's accesses). Exactly these where the end line names at most 40
    # changes; else at least these, and one for a last refused line.
    maps, shown, seqs, denied, vstvecs = {}, {}, {}, {}, {}
    for domain in range(len(harts)):
        texts = [line.text for line in capture.domains[domain]]
        maps[domain] = next((match.groups() for match in map(
            REMAP_MAP.fullmatch, texts) if match), ("none",) * 3)
        rows = [(match[1], int(match[2]), match[3], match[4]) for match in
                map(REMAP_ROUND.fullmatch, texts) if match]
        end = [r + 1 for kind, r, _, changes in rows
               if kind == "end" and int(changes) <= 40]
        shown[domain] = ({"load": 0, "store": 0}, bool(end))
        for at, (kind, r, result, _) in enumerate(rows):
            if result == "refused":
                shown[domain][0][kind] += next((row[1] for row in rows[
                    at + 1:] if row[0] == kind), (end or [r + 1])[0]) - r
    for line in denies:
        match = DENY.fullmatch(line.text)
        values = {key: value if key == "kind" else int(value, 0)
                  for key, value in zip(DENY_FIELDS, match.groups())} \
            if match else {"domain": len(harts)}
        domain, where = values["domain"], f"line {line.number}: DENY"
        if domain >= len(harts) or values["hart"] != harts[domain]:
            findings.append(f"{where} {line.text[:60]!r} is malformed, or "
                            f"names no binding's VS domain and hart")
            continue
        seqs[domain] = seqs.get(domain, 0) + 1
        facts[f"denials_g{domain}"] = str(seqs[domain])
        access, injected = REMAP_ACCESS.get(values["cause"], (None, None))
        page = pages.index(values["gpa"]) if values["gpa"] in pages else None
        now = [state for number, state in rights.get(domain, [])
               if number < line.number] or [boot]
        entry = next((entry for entry in states.get(now[-1], {}).get(
            domain, {}).get("pages", ()) if entry["page"] == page), {})
        if entry.get(access) != values["kind"]:
            findings.append(f"{where} {values['seq']} of a {access} on page "
                            f"{page}, kind {values['kind']}, in state "
                            f"{now[-1]}, which gives {entry.get(access)}")
        if values["seq"] != seqs[domain] or values["injected"] != injected \
                or values["htval"] != values["gpa"] >> 2:
            findings.append(f"{where} {values['seq']}'s seq, injected cause, "
                            f"or htval is not G{domain}'s {seqs[domain]}'s")
        # Its htinst zero or its role's instruction's (ld or sd); its stval
        # the map line's va, its sepc that line's pc of its access; and it
        # lies between its VS domain's :10 and its stop line (if any).
        entered = state.matched.get(("BE_MVP:10", domain))
        if values["htinst"] not in (0, IO_HTINST[
                "sd" if access == "store" else "ld"]) or (
                f"{values['stval']:#x}", f"{values['sepc']:#x}") != (
                maps[domain][0], maps[domain][2 if access == "store" else 1]):
            findings.append(f"{where} {values['seq']}'s htinst, stval, or "
                            f"sepc is not G{domain}'s {access}'s")
        if entered is None or line.number < entered.number or (stop_line(
                state, domain) or line).number < line.number:
            findings.append(f"{where} {values['seq']} is not between "
                            f"G{domain}'s BE_MVP:10 and :12")
        denied[domain, access] = denied.get((domain, access), 0) + 1
        vstvecs.setdefault(domain, set()).add(values["vstvec"])
    # Each VS domain's DENY lines show one vstvec, in Direct mode (M1's
    # rule), and its refused accesses of each kind as its account does.
    for domain, (counts, whole) in shown.items():
        seen = vstvecs.get(domain, set())
        if len(seen) > 1 or any(vstvec & 3 for vstvec in seen):
            findings.append(f"G{domain}: the DENY lines show vstvec "
                            f"{sorted(map(hex, seen))}, not one in Direct "
                            f"mode")
        for access, count in counts.items():
            got = denied.get((domain, access), 0)
            if got != count if whole else got < count:
                findings.append(f"G{domain}: {got} DENY lines of a {access}, "
                                f"where its account shows {count} refused"
                                f"{'' if whole else ', at least'}")
    return findings


# M16's test rows (planning/mvp-m16-design.md, 4.11): the mark that a row's
# expectation alone holds, remap_test, with the row's admitted ends, each
# guest's admitted kinds of end, and the capture findings that the row
# names; and its guests' lines after their first round's, which a row's
# expectation leaves to their program's grammar (the design's 4.10;
# guest/mvp-io.c, remap_child() and remap_main()), each line whole.
TEST_MARK_KEYS = ("outcomes", "guest_ends", "capture")
FIRST_ROUND = re.compile(r"MVPINIT 21 REMAP (?:load|store) r=1 ")
REMAP_LATER = re.compile(
    rf"MVPINIT 21 REMAP (?:(?:load r={DEC} (?:ok value={DEC}|refused)|store "
    rf"r={DEC} (?:ok|refused) stored=(?:{DEC}|none)) seen={DEC}|value "
    rf"k={DEC} r={DEC} since={DEC} now={DEC} was={DEC}) t_ms={DEC}")
REMAP_END = re.compile(
    rf"MVPINIT 21 REMAP end how=(changes|limit) r={DEC} changes={DEC} "
    rf"seen={DEC} stored=(?:{DEC}|none) t_ms={DEC}")
REMAP_CHILD_ERROR = "MVPINIT 21 REMAP error step=child error=1"
REMAP_TAILS = {"changes": ("MVPINIT 05 RESULT pass",),
               "limit": (REMAP_CHILD_ERROR, "MVPINIT 05 RESULT fail")}


def round_one(texts):
    """(the end of a guest's templates to its map line, and to its first
    round's lines after it), or (None, None) with no map line."""
    at = next((index + 1 for index, text in enumerate(texts)
               if text.startswith("MVPINIT 21 REMAP map ")), None)
    end = at
    while end is not None and end < len(texts) and \
            FIRST_ROUND.match(texts[end]):
        end += 1
    return at, end


def test_mark(expect):
    """(a test row's mark, or None; what refuses the expectation, or None):
    the mark's keys; its row its image, which is not remap's; one entry
    for each kind of end, each an outcome and its log's run and terminal,
    the first the expectation's own; each guest's admitted kinds of end;
    the named capture findings; each guest's templates cut after its
    first round's. No other expectation holds one of the mark's keys."""
    if "remap_test" not in expect:
        stray = [key for key in TEST_MARK_KEYS if key in expect]
        return None, stray and (f"the expectation: the key {stray[0]!r} "
                                f"outside a test row's mark") or None
    mark = expect["remap_test"]
    keys = {"row", "outcomes", "guest_ends"}

    def outcomes():
        kinds = [entry["outcome"].get("fail") for entry in mark["outcomes"]]
        return mark["outcomes"] and len(kinds) == len(set(kinds)) and all(
            set(entry) == {"outcome", "log"} and set(entry["log"]) == {
                "run", "terminal"} and (entry["outcome"].get("pass") is True)
            != ("fail" in entry["outcome"]) for entry in mark["outcomes"])

    def capture():
        named = mark.get("capture", [])
        return all(set(entry) == {"rule", "change", "step"} and entry[
            "rule"] == "record-hgatp" and all(type(entry[key]) is int and
                                              entry[key] >= 1 for key in (
                                                  "change", "step"))
                   for entry in named) and len({(entry["change"], entry[
                       "step"]) for entry in named}) == len(named)
    rules = (
        ("its keys", lambda: keys <= set(mark) <= keys | {"capture"}),
        ("its scenario, image, and row", lambda: expect["scenario"] ==
         "remap" != expect["image"] == mark["row"]),
        ("its outcomes", outcomes),
        ("its top level, not its first end's", lambda: expect["outcome"] ==
         mark["outcomes"][0]["outcome"] and all(
             expect["log"][key] == mark["outcomes"][0]["log"][key]
             for key in ("run", "terminal"))),
        ("its guest_ends", lambda: set(mark["guest_ends"]) == {"0", "1"} and
         all(ends in (["changes"], ["limit"], ["changes", "limit"])
             for ends in mark["guest_ends"].values())),
        ("its capture", capture),
        ("its guests' templates, not cut after their first round's",
         lambda: all(round_one(texts)[1] == len(texts) > round_one(texts)[0]
                     for texts in (expect["domain_lines"][domain]
                                   for domain in ("0", "1")))))
    for what, rule in rules:
        try:
            held = rule()
        except (KeyError, TypeError, AttributeError, IndexError):
            held = False
        if not held:
            return mark, f"the test row's expectation: {what}"
    return mark, None


def test_entry(mark, text):
    """(the entry of a test row's ends that its console shows, a finding
    or None), by the row's judge's rule (tests/check-remap.py,
    console_end()): the class of the first BE_MVP:FAIL line; with none, a
    BE_MVP:14 SHUTDOWN line's pass; else the first entry, and a finding."""
    texts = text.splitlines()
    fail = next((line[len(FAIL_PREFIX):] for line in texts
                 if line.startswith(FAIL_PREFIX)), None)
    down = fail is None and any(line.startswith("BE_MVP:14 SHUTDOWN ")
                                for line in texts)
    entry = next((entry for entry in mark["outcomes"] if (
        entry["outcome"].get("fail") == fail if fail is not None else
        down and entry["outcome"].get("pass"))), None)
    how = f"by {FAIL_PREFIX}{fail}" if fail is not None else \
        "by BE_MVP:14 SHUTDOWN" if down else \
        "with neither BE_MVP:FAIL nor BE_MVP:14 SHUTDOWN"
    return (entry, None) if entry else (
        mark["outcomes"][0],
        f"the run ended {how}, which no admitted end of the row is")


def judged_under(expect, entry):
    """EXPECT as its run is judged under ENTRY, one of its test row's
    ends: that entry's outcome, and its log's run class and terminal."""
    return dict(expect, outcome=entry["outcome"],
                log=dict(expect["log"], **entry["log"]))


# Item 191's test rows: the mark's keys (mgmt_mark()), and the rows'
# declaration, which names each row and its switches.
MGMT_MARK_KEYS = {"row", "switches"}
MGMT_TESTS = MVP_DIR / "scenarios" / "anchor" / "tests.json"


def mgmt_mark(expect):
    """What refuses an expectation's item-191 mark (mgmt_test), or None:
    its keys; anchor's scenario; its row its image, which is not anchor's;
    its switches names, each once, ORDER_QUEUE among them; its row one
    that the rows' declaration (MGMT_TESTS) names, with those switches."""
    if "mgmt_test" not in expect:
        return None
    mark = expect["mgmt_test"]
    rules = (
        ("its keys", lambda: type(mark) is dict and
         set(mark) == MGMT_MARK_KEYS),
        ("its scenario, image, and row", lambda: expect["scenario"] ==
         "anchor" != expect["image"] == mark["row"]),
        ("its switches", lambda: type(mark["switches"]) is list and len(set(
            mark["switches"])) == len(mark["switches"]) and "ORDER_QUEUE" in
         mark["switches"] and all(re.fullmatch(r"[A-Z_]+", name)
                                  for name in mark["switches"])),
        ("its row, declared", lambda: [row["switches"] for row in json.loads(
            MGMT_TESTS.read_text(encoding="utf-8"))["rows"] if row["name"] ==
            mark["row"]] == [mark["switches"]]))
    for what, rule in rules:
        try:
            held = rule()
        except (KeyError, TypeError, AttributeError, OSError, ValueError):
            held = False
        if not held:
            return f"the management test row's expectation: {what}"
    return None


def restart_outcomes(expect):
    """(a restart test row's two ends, as test_entry() takes a mark's, or
    None; what refuses the expectation, or None): two entries, each
    an outcome and its log's run class and terminal, the first a failure
    and the expectation's own, the second run-timeout's."""
    outcomes = expect.get("restart_test", {}).get("outcomes")
    if outcomes is None:
        return None, None
    rules = (
        lambda: type(outcomes) is list and len(outcomes) == 2,
        lambda: all(set(entry) == {"outcome", "log"} and set(entry[
            "log"]) == {"run", "terminal"} for entry in outcomes),
        lambda: expect["outcome"] == outcomes[0]["outcome"] and all(
            expect["log"][key] == outcomes[0]["log"][key]
            for key in ("run", "terminal")),
        lambda: outcomes[0]["outcome"].get("fail") not in (
            None, "run-timeout") and outcomes[1]["outcome"].get(
                "fail") == "run-timeout")
    try:
        held = all(rule() for rule in rules)
    except (KeyError, TypeError, AttributeError):
        held = False
    return ({"outcomes": outcomes}, None) if held else (
        None, "the restart test row's expectation: its outcomes")


def chosen_reference(given, run):
    """(of the references GIVEN, paths, the one whose contract's run is
    RUN, or None; the findings): a test row whose ends are of two log run
    classes has one reference for each."""
    runs, findings = {}, []
    for path in given:
        try:
            runs.setdefault(LOG.Reference(pathlib.Path(path).read_bytes())
                            .contract[1], []).append(path)
        except (OSError, LOG.Refused) as error:
            findings.append(f"log: the reference {path} cannot be read: "
                            f"{error}")
    mine = runs.get(run, [])
    return (mine[0], findings) if len(mine) == 1 else (None, findings + [
        f"log: {len(mine)} of the {len(given)} references are of the run "
        f"class {run}, where one must be"])


def remap_unmet(expect, capture):
    """The VS domains whose guest made no access before the first change
    (the design's 4.10), from the expectation alone: a kind of its role
    (its load, and the writer's store) whose first line is round 1's, with
    another result than the protocol's state at boot gives, is unmet, and
    so is the guest. But a guest whose first access line (its first load
    or store line) is printed before hart 0's first REQUEST line naming
    its VS domain made that access under the state at boot (hart 0 prints
    a request's line once its words are written, and a guest's lines as
    it drains them): it is not unmet, and its first round is held to that
    state. A line printed after the request may still report an access
    made before it: such a guest is read from its results."""
    protocol = expect["protocol"]
    boot = protocol["changes"][0]["from"] if protocol["changes"] else \
        protocol["last_state"]
    rights = {entry["domain"]: entry["pages"][0]["rights"]
              for state in protocol["states"] if state["index"] == boot
              for entry in state["domains"]}
    asked = {}
    for line in capture.monitor:
        match = REMAP_FORMS["REQUEST"][0].fullmatch(line.text)
        if match:
            asked.setdefault(int(match[3]), line.number)
    unmet = []
    for domain, lines in enumerate(capture.domains):
        rows = [(match, line.number) for match, line in zip(map(
            REMAP_ROUND.fullmatch, (line.text for line in lines)), lines)
                if match]
        kinds = {"load": "read", "store": "write"} if expect["domains"][
            domain]["role"] == "remap-writer" else {"load": "read"}
        early = next((number for row, number in rows if row[1] != "end"),
                     float("inf"))
        if early >= asked.get(domain, float("inf")) and any(
                first and first[2] == "1" and (first[3] == "ok") != (
                right in rights[domain]) for first, right in (
                (next((row for row, _ in rows if row[1] == kind), None),
                 right) for kind, right in kinds.items())):
            unmet.append(domain)
    return unmet


def remap_guest_findings(domain, lines, expect, pins, how, unmet):
    """A guest's lines where those after its first round's are its
    program's grammar (the design's 4.10 and 4.11): a test row's guest,
    or an unmet one. Its required templates in order, kernel lines free
    between them (a met test row's guest's to its first round's, an
    unmet guest's to its map line); then load, store, and value lines of
    any number and order; then its end, of a kind that its run admits
    (an unmet guest's either), and that end's tail; no other init line.
    HOW: whole (a passing run), prefix (one that may end the guest
    anywhere), or none (no VS-domain hart started). The rejected
    substrings as domain_findings(), but RESULT fail on the line of a
    limit's tail where its run admits that end."""
    name = f"G{domain}"
    if how == "none":
        return [f"line {line.number}: a {name} line, where no VS-domain "
                f"hart started" for line in lines]
    own = expect["domain_lines"][str(domain)]
    own = own[:round_one(own)[domain not in unmet]]
    patterns = [domain_pattern(text, domain, pins,
                                expect.get("domain_placeholders"))
                for text in own]
    ends = ("changes", "limit") if domain in unmet else \
        expect["remap_test"]["guest_ends"][str(domain)]
    findings, position, last, end, tail, before = [], 0, -1, None, None, ""
    for at, line in enumerate(lines):
        body = line.text
        exempt = ("panic",) if "] Kernel command line: " in body else ()
        if end is None and position < len(patterns) and \
                re.fullmatch(patterns[position], body):
            position, last = position + 1, at
        elif end is None and position == len(patterns) and \
                REMAP_LATER.fullmatch(body):
            pass
        elif end is None and position == len(patterns) and \
                REMAP_END.fullmatch(body):
            end = REMAP_END.fullmatch(body)[1]
            tail = [domain_pattern(text, domain, pins) for text in
                    REMAP_TAILS[end] + ("MVPINIT 06 POWER_OFF",
                                        "[<s>] reboot: Power down")]
            if end not in ends:
                findings.append(f"line {line.number}: {name} ends how="
                                f"{end}, which its run does not admit")
        elif tail and re.fullmatch(tail[0], body):
            tail.pop(0)
            if end in ends and before == REMAP_CHILD_ERROR:
                exempt += ("RESULT fail",)
        elif body.startswith("MVPINIT "):
            findings.append(f"line {line.number}: unexpected {name} init "
                            f"line {body!r}")
        before = body if body.startswith("MVPINIT ") else before
        findings += [f"line {line.number}: rejected {pattern!r} in {name} "
                     f"line {body[:80]!r}" for pattern in expect["rejected"]
                     if pattern in body and pattern not in exempt]
    if position < len(patterns) and (how == "whole" or any(
            re.fullmatch(pattern, line.text) for line in lines[last + 1:]
            for pattern in patterns[position + 1:])):
        findings.append(f"{name} lacks the required line {own[position]!r} "
                        f"(or a later one is out of order)")
    elif how == "whole" and (end is None or tail):
        findings.append(f"{name} lacks its end line, or that end's tail")
    window_k = expect["domains"][domain]["bytes"] // 1024
    return findings + [
        f"{name}: {memory[1]}K available exceeds the {window_k}K window"
        for memory in (re.search(r"\] Memory: ([0-9]+)K/", line.text)
                       for line in lines)
        if memory and int(memory[1]) > window_k]


def channel_findings(capture, expect):
    """Data crosses the channel from the writer to the reader: equal
    MVPINIT 07 digests, and the reader's match=1. Item 191's test rows'
    roles keep none (mgmt_mark())."""
    findings, digests = [], {}
    if "mgmt_test" in expect:
        return findings
    for domain, binding in enumerate(expect["domains"]):
        role = binding.get("role")
        lines = [match for match in (CHANNEL_REPORT.fullmatch(line.text)
                                     for line in capture.domains[domain])
                 if match and match.group(1) == role]
        if len(lines) != 1:
            findings.append(f"G{domain}: {len(lines)} MVPINIT 07 CHANNEL "
                            f"lines for its role {role}")
            continue
        digests[role] = lines[0].group(4)
        if role == "reader" and lines[0].group(5) != "1":
            findings.append(f"G{domain}: the reader shows match="
                            f"{lines[0].group(5)}")
    if len(set(digests.values())) > 1:
        findings.append(f"the writer's digest 0x{digests.get('writer')} and "
                        f"the reader's 0x{digests.get('reader')} differ")
    return findings


def rule_texts(source, rules):
    """Whether SOURCE is one or more of the policy's rule texts, joined by
    spaces (tools/policy-check.py)."""
    rest = source
    while rest:
        text = next((text for text in rules if rest == text or
                     rest.startswith(text + " ")), None)
        if text is None:
            return False
        rest = rest[len(text):].lstrip(" ")
    return bool(source)


def report_findings(expect, data):
    """The authority report (--report) itself: the expectation's, with its
    grants each allowed by a rule, its flows declared, and every check A1
    to A8 pass (a v4 expectation's: the checks and the units that it names,
    M15's A1 to A13); returns (findings, the parsed report or None)."""
    want = expect["report"]
    if data is None:
        return [f"the expectation names {want['file']}, but no --report was "
                f"given"], None
    try:
        report = json.loads(data)
        grants, flows = report["grants"], report["flows"]
        rules = {rule["text"] for rule in report["policy"]["rules"]}
        checks = {check["analysis"]: check["result"]
                  for check in report["checks"]}
        identity = report["identity"]["configuration_identity"]
    except (ValueError, KeyError, TypeError) as error:
        return [f"the report is malformed ({error})"], None
    findings = []
    if hashlib.sha256(data).hexdigest() != want["sha256"]:
        findings.append("the report is not the one the expectation was "
                        "generated with (SHA-256)")
    if identity != want["configuration_identity"]:
        findings.append(f"the report's configuration identity {identity} is "
                        f"not the expectation's")
    instance = "Instance 4's" if "units" in expect else "Instance 3's" if \
        "management" in want else "Instance 2's"
    if len(grants) != want["grants"]:
        findings.append(f"the report holds {len(grants)} grants, not "
                        f"{instance} {want['grants']}")
    findings += [f"the report's grant {grant.get('subject')} "
                 f"{grant.get('object')} has no rule ({grant.get('source')!r})"
                 for grant in grants
                 if not rule_texts(str(grant.get("source")), rules)]
    if flows != want["flows"] or any(flow.get("declared") != "yes"
                                     for flow in flows):
        findings.append(f"the report's flows {flows} are not the "
                        f"expectation's " + ("declared flows" if len(
                            want["flows"]) > 1 else "one declared flow"))
    analyses = want.get("checks", ANALYSES)
    if sorted(checks) != sorted(analyses) or \
            set(checks.values()) != {"pass"}:
        findings.append(f"the report's checks {checks} are not "
                        f"{analyses[0]} to {analyses[-1]}, each pass")
    if "units" in expect and report.get("units") != expect["units"]:
        findings.append("the report's units are not the expectation's")
    if "management" in want:
        # M2: exactly the expectation's management grants, each a domain
        # rule's, with its permissions.
        management = [{"subject": grant.get("subject"),
                       "object": grant.get("object"),
                       "permissions": sorted(grant.get("permissions", [])),
                       "source": grant.get("source")}
                      for grant in grants if grant.get("class") == "domain"]
        if management != [dict(entry, permissions=sorted(
                entry["permissions"])) for entry in want["management"]]:
            findings.append(f"the report's management grants {management} "
                            f"are not the expectation's")
    return findings, report


def boot_report_findings(state, report):
    """The boot lines against the report (planning/mvp-m1-plan.md, "The
    channel and the report"): each :03 GSTAGE_BUILT_REWALKED line its
    window grant's GPA, HPA, and size; CHANNEL_CHECKED the channel's GPA,
    HPA, and size, its endpoints, each endpoint's leaf from the derived
    flags (map V U A, read R, write W D), and the configuration
    identity."""
    findings = []
    try:
        index = {subject["name"]: subject["domain_index"]
                 for subject in report["subjects"]}
        base = {item["name"]: int(item["extent"]["base"], 16)
                for item in report["objects"]}
        channel = next(item for item in report["labeling"]["objects"]
                       if item["class"] == "channel")
        ends = {perm: index[grant["subject"]] for grant in report["grants"]
                if grant["object"] == channel["name"]
                for perm in grant["permissions"]}
        leaves, page = {}, None
        for grant in report["grants"]:
            derived = grant.get("derived")
            if grant["class"] != "memory" or not derived:
                continue
            gpa, size, flags = (int(derived[key], 16)
                                for key in ("gpa", "size", "flags"))
            hpa = base[grant["object"]]
            domain = index[grant["subject"]]
            if grant["object"] == channel["object"]:
                leaves[domain] = (hpa >> 12) << 10 | flags
                page = (gpa, hpa, size)
                continue
            line = state.matched.get(("BE_MVP:03", domain))
            match = GSTAGE.match(line.text) if line else None
            if match and tuple(int(value, 16) for value in match.groups()) \
                    != (gpa, hpa, size):
                findings.append(f"line {line.number}: G{domain}'s window is "
                                f"not its grant's GPA 0x{gpa:x}, HPA 0x"
                                f"{hpa:x}, and size 0x{size:x}")
        identity = report["identity"]["configuration_identity"]
        want = (ends["send"], ends["receive"]) + page + (
            leaves[ends["send"]], leaves[ends["receive"]], identity)
    except (KeyError, StopIteration, TypeError, ValueError) as error:
        return findings + [f"the report has no channel to match ({error!r})"]
    line = state.matched.get(("BE_MVP:03", None))
    match = CHANNEL_CHECKED.fullmatch(line.text) if line else None
    if not match:
        return findings
    got = tuple(int(value, 0) for value in match.groups()[:-1]) + (
        match.group(8),)
    names = ("writer", "reader", "gpa", "hpa", "bytes", "writer_pte",
             "reader_pte", "config")
    for name, value, wanted in zip(names, got, want):
        if value == wanted:
            continue
        if name == "config":
            findings.append(f"line {line.number}: CHANNEL_CHECKED config="
                            f"{value} is not the report's configuration "
                            f"identity {wanted}")
        else:
            findings.append(f"line {line.number}: CHANNEL_CHECKED {name}="
                            f"{value:#x} is not the report's {wanted:#x}")
    return findings


def absent_findings(capture, outcome):
    """No line of either stream starts with a prefix the variant declares
    absent (M1: reader-write's CHANNEL_CHECKED; no-inject's DENY and
    MVPINIT 08 lines)."""
    lines = capture.monitor + [line for own in capture.domains
                               for line in own]
    return [f"line {line.number}: {line.text[:60]!r}, which the variant "
            f"declares absent" for prefix in outcome.get("absent", [])
            for line in lines if line.text.startswith(prefix)]


# ------------------------------------------------------------ M2's rules
def shown(value):
    """A field's value as a line shows it: an integer in hex."""
    return f"{value:#x}" if isinstance(value, int) else str(value)


def pages_report_findings(state, expect, report):
    """The boot lines against the report (planning/mvp-m2-plan.md,
    Markers; M1's channel rule for each page): each :03
    GSTAGE_BUILT_REWALKED line its window grant's GPA, HPA, and size; each
    :03 PAGE_CHECKED its page's GPA and size (each end's grant's) and HPA,
    its kind, its writer (a channel page's send grant) and reader (its
    receive grant, or a secret page's one memory grant), each end's leaf
    from the derived flags, and the configuration identity; each :05
    PAGE_CLEARED (a channel page) and SECRET_PLACED (the secret page, the
    secret's bytes) its page's HPA."""
    findings, names = [], [page["name"] for page in expect["pages"]]
    try:
        index = {subject["name"]: subject["domain_index"]
                 for subject in report["subjects"]}
        base = {item["name"]: int(item["extent"]["base"], 16)
                for item in report["objects"]}
        channels = {item["name"]: item["object"]
                    for item in report["labeling"]["objects"]
                    if item["class"] == "channel"}
        ends, leaves, extents = {}, {}, {}
        for grant in report["grants"]:
            if grant["class"] == "channel":
                for permission in grant["permissions"]:
                    ends.setdefault(channels[grant["object"]], {})[
                        permission] = index[grant["subject"]]
            derived = grant.get("derived")
            if grant["class"] != "memory" or not derived:
                continue
            gpa, size, flags = (int(derived[key], 16)
                                for key in ("gpa", "size", "flags"))
            hpa, domain = base[grant["object"]], index[grant["subject"]]
            if grant["object"] in names:
                leaves.setdefault(grant["object"], {})[domain] = \
                    (hpa >> 12) << 10 | flags
                extents.setdefault(grant["object"], set()).add((gpa, size))
                continue
            line = state.matched.get(("BE_MVP:03", domain))
            match = GSTAGE.match(line.text) if line else None
            if match and tuple(int(value, 16) for value in match.groups()) \
                    != (gpa, hpa, size):
                findings.append(f"line {line.number}: G{domain}'s window is "
                                f"not its grant's GPA 0x{gpa:x}, HPA 0x"
                                f"{hpa:x}, and size 0x{size:x}")
        want = {}
        for number, page in enumerate(expect["pages"]):
            name = page["name"]
            (gpa, size), = extents[name]
            if page["kind"] == "channel":
                writer, reader = ends[name]["send"], ends[name]["receive"]
            else:
                (reader,), writer = leaves[name], None
            want[number] = {
                "kind": page["kind"], "writer": writer, "reader": reader,
                "gpa": gpa, "hpa": base[name], "bytes": size,
                "writer_pte": leaves[name].get(writer),
                "reader_pte": leaves[name][reader],
                "config": report["identity"]["configuration_identity"]}
    except (KeyError, TypeError, ValueError) as error:
        return findings + [f"the report has no pages to match ({error!r})"]
    fields = ("kind", "writer", "reader", "gpa", "hpa", "bytes",
              "writer_pte", "reader_pte", "config")
    # M15: a v4 scenario's pages are channel pages alone, with no secret.
    secret = len(bytes.fromhex(expect["secret_hex"])) \
        if "secret_hex" in expect else None
    for _, line in state.sequence:
        if line.text.startswith("BE_MVP:03 PAGE_CHECKED "):
            match = PAGE_CHECKED.fullmatch(line.text)
            number = int(match.group(1)) if match else -1
            if number not in want:
                findings.append(f"line {line.number}: no report page for "
                                f"{line.text[:50]!r}")
                continue
            got = {field: value if field in ("kind", "config") or
                   value is None else int(value, 0)
                   for field, value in zip(fields, match.groups()[1:])}
            findings += [f"line {line.number}: PAGE_CHECKED page={number} "
                         f"{field}={shown(got[field])} is not the report's "
                         f"{shown(want[number][field])}" for field in fields
                         if got[field] != want[number][field]]
        match = PAGE_PLACED.fullmatch(line.text)
        if match:
            number = int(match.group(2))
            kind = "secret" if match.group(1) == "SECRET_PLACED" else \
                "channel"
            page = want.get(number, {})
            if page.get("kind") != kind or int(match.group(3), 16) != \
                    page["hpa"] or int(match.group(4), 16) != (
                        secret if kind == "secret" else page["bytes"]):
                findings.append(f"line {line.number}: {line.text[:60]!r} is "
                                f"not the report's {kind} page {number}")
    return findings


def measurement_value(expect, report, measured):
    """The checker's own measurement (planning/mvp-m2-plan.md, Q7):
    SHA-256 over MEASURED's inputs, the measured domain's kernel and DTB
    as built (--kernel, --dtb), its secret page (the secret, then zeros
    to the page's size), and the report's configuration identity, in that
    order; (hex digest, bytes), or None without the build outputs or the
    report. MEASURED PINNED_MEASUREMENT stands for a fixture captured with
    an earlier guest kernel, whose build outputs are not retained: the
    measurement its pinned expectation records (measurement_hex and its
    bytes), the generator's over those outputs. An expectation that
    carries M9's log data has no such measurement (planning/mvp-m9-plan.md,
    D-4): None, the pinned value above all."""
    if "log" in expect:
        return None
    if measured == PINNED_MEASUREMENT:
        try:
            return expect["measurement_hex"], int(
                expect["measurement"]["bytes"])
        except (KeyError, TypeError, ValueError):
            return None
    if not measured or report is None:
        return None
    try:
        page = next(int(item["bytes"], 16) for item in expect["pages"]
                    if item["kind"] == "secret")
        secret = bytes.fromhex(expect["secret_hex"])
        identity = bytes.fromhex(
            report["identity"]["configuration_identity"])
    except (KeyError, StopIteration, TypeError, ValueError):
        return None
    data = measured[0] + measured[1] + secret.ljust(page, b"\0") + identity
    return hashlib.sha256(data).hexdigest(), len(data)


def measurement_findings(capture, expect, own, facts):
    """The measurement (Q7): BE_MVP:06 MEASURED's digest and bytes the
    checker's own (measurement_value), as is DOMAIN_TERMINATED's for the
    measured domain, read again from the same memory; a declared failure
    measurement's DETAIL shows the checker's own value as computed= and
    the variant's expected_hex, one bit from it, as expected=."""
    findings, where = [], expect["measurement"]
    if own is None:
        return ["the expectation measures its domain, but the checker has "
                "no --kernel and --dtb, or no report, to compute it"]
    digest, total = own
    facts["measurement"] = digest
    for line in capture.monitor:
        match = MEASURED.fullmatch(line.text)
        if match and (int(match.group(1)), int(match.group(2)),
                      int(match.group(3)), match.group(4)) != (
                where["domain"], where["hart"], total, digest):
            findings.append(f"line {line.number}: MEASURED domain="
                            f"{match.group(1)} bytes={match.group(3)} sha256="
                            f"{match.group(4)} is not the checker's own "
                            f"domain={where['domain']} bytes={total} sha256="
                            f"{digest}")
        match = TERMINATED.fullmatch(line.text)
        if match and int(match.group(2)) == where["domain"] and \
                match.group(5) != digest:
            findings.append(f"line {line.number}: DOMAIN_TERMINATED sha256="
                            f"{match.group(5)} is not the measurement, the "
                            f"checker's own {digest}")
        match = DETAIL_FORMS["measurement"].fullmatch(line.text)
        if match and (match.group(3) != digest or match.group(4) !=
                      expect["outcome"].get("expected_hex") or bin(
                          int(match.group(3), 16) ^ int(match.group(4), 16)
                      ).count("1") != 1):
            findings.append(f"line {line.number}: the DETAIL's computed="
                            f"{match.group(3)[:16]}... expected="
                            f"{match.group(4)[:16]}... are not the checker's "
                            f"own {digest[:16]}... and the variant's one bit "
                            f"from it")
    return findings


def transitions(state):
    """hart 0's DOMAIN_PAUSED and DOMAIN_TERMINATED lines, in order: [(the
    function that causes it, line, match)]."""
    out = []
    for key, line in state.sequence:
        for function, (_, pattern) in TRANSITION.items():
            match = pattern.fullmatch(line.text) if key[0] == "BE_MVP:12" \
                else None
            if match:
                out.append((function, line, match))
    return out


def transition_findings(state, expect):
    """The paused and terminated states (Q4, Q15): each transition names
    its domain's hart; a domain is paused at most once and before it is
    terminated, and the paused hart takes no further exit (equal exits),
    no earlier in time."""
    findings, seen = [], {}
    for function, line, match in transitions(state):
        domain = int(match.group(2))
        bindings = expect["domains"]
        if domain >= len(bindings) or int(match.group(1)) != \
                bindings[domain]["hart"] or int(match.group(3)) >= \
                len(bindings):
            findings.append(f"line {line.number}: {line.text[:60]!r} names "
                            f"no domain's hart and requester")
            continue
        if (domain, function) in seen:
            findings.append(f"line {line.number}: domain {domain}'s second "
                            f"{TRANSITION[function][0]}")
        seen[domain, function] = match
        paused = seen.get((domain, "pause"))
        if function == "terminate" and paused and (
                match.group(4) != paused.group(4) or
                int(match.group(6), 16) < int(paused.group(5), 16)):
            findings.append(f"line {line.number}: DOMAIN_TERMINATED exits="
                            f"{match.group(4)} ticks={match.group(6)} after "
                            f"DOMAIN_PAUSED exits={paused.group(4)} ticks="
                            f"{paused.group(5)}: the paused hart took an exit")
        if function == "pause" and (domain, "terminate") in seen:
            findings.append(f"line {line.number}: domain {domain} paused "
                            f"after its termination")
    return findings


def guest_calls(lines):
    """A domain's management calls as its MVPINIT 10 lines report them, a
    burst line standing for its count of calls, each with the burst's
    result: ([(line, fid, target, result)], findings)."""
    calls, findings = [], []
    for line in lines:
        if not line.text.startswith("MVPINIT 10 "):
            continue
        match = GUEST_MGMT.fullmatch(line.text)
        if not match:
            findings.append(f"line {line.number}: malformed MVPINIT 10 line "
                            f"{line.text[:80]!r}")
        elif match.group(1) is not None:
            calls.append((line, match.group(1), int(match.group(2)),
                          int(match.group(3))))
        else:
            calls += [(line, match.group(5), int(match.group(6)),
                       int(match.group(7)))] * int(match.group(4))
            if match.group(4) != match.group(8):
                findings.append(f"line {line.number}: a burst of "
                                f"{match.group(4)} with {match.group(8)} "
                                f"results")
    return calls, findings


def mgmt_findings(capture, state, expect, mgmts, facts, prefix=()):
    """The management log against the guests' reports and the declared
    requests (planning/mvp-m2-plan.md, Markers, Q9, Q14): for each domain
    d, its BE_MVP:MGMT lines M1..Mn in capture order, its guest's calls of
    pause and terminate C1..Cm (MVPINIT 10 MGMT; a burst line stands for
    its count of calls), and its expected requests E1..Ek: n = m = k (n =
    m <= k for a domain in PREFIX, which the run may end); Mi is Ei's line
    (seq i, the function, the target, the result, the target's state),
    Ci's function, target, and result, between d's :10 and :12, and
    before Ci's line; a delivered request's line follows its target's
    transition, which names d. Another FID's call is answered on d's hart
    (-2) with no line, and hart 0 never logs one. Under item 191's mark
    (mgmt_mark()) the roles report no call: Mi is held to Ei alone, and the
    calls are the row's judge's."""
    findings, parsed = [], {}
    reported = "mgmt_test" not in expect
    for line in mgmts:
        match = MGMT.fullmatch(line.text)
        if not match:
            findings.append(f"line {line.number}: malformed BE_MVP:MGMT line "
                            f"{line.text[:80]!r}")
            continue
        values = dict(zip(MGMT_FIELDS, match.groups()))
        if values["fid"] not in MGMT_NAMES:
            findings.append(f"line {line.number}: a BE_MVP:MGMT line for FID "
                            f"{values['fid']}, which the requester's hart "
                            f"answers itself")
        if int(values["domain"]) >= len(expect["domains"]):
            findings.append(f"line {line.number}: a BE_MVP:MGMT line names "
                            f"domain {values['domain']}, which the binding "
                            f"lacks")
            continue
        parsed.setdefault(int(values["domain"]), []).append((line, values))
    moved = {(int(match.group(2)), function): (line, int(match.group(3)))
             for function, line, match in transitions(state)}
    for domain, binding in enumerate(expect["domains"]):
        name = f"G{domain}"
        log = parsed.get(domain, [])
        calls, found = guest_calls(capture.domains[domain])
        findings += found
        named = [call for call in calls if call[1] in MGMT_NAMES]
        findings += [f"line {call[0].number}: {name}'s FID {call[1]} call "
                     f"returned {call[3]}, not {SBI_NOT_SUPPORTED}"
                     for call in calls if call[1] not in MGMT_NAMES and
                     call[3] != SBI_NOT_SUPPORTED]
        expected = expect["mgmt"].get(str(domain), [])
        facts[f"mgmt_g{domain}"] = str(len(log))
        if (reported and len(log) != len(named)) or len(log) > len(
                expected) or (domain not in prefix and len(log) != len(
                    expected)):
            findings.append(f"{name}: {len(log)} BE_MVP:MGMT lines, "
                            f"{len(named) if reported else 'no'} reported "
                            f"calls, and {len(expected)} expected requests "
                            f"differ")
        entered = state.matched.get(("BE_MVP:10", domain))
        stopped = stop_line(state, domain)
        for index, ((line, values), call, entry) in enumerate(
                zip(log, named, expected) if reported else (
                    (item, None, entry) for item, entry in zip(log, expected)),
                1):
            where = f"line {line.number}: {name} request {index}"
            if not re.fullmatch(entry["line"]["regex"], line.text) or \
                    int(values["hart"]) != binding["hart"]:
                findings.append(f"{where}: {line.text[:70]!r} is not "
                                f"{entry['line']['template'][:70]!r}")
            if int(values["seq"]) != index:
                findings.append(f"{where}: seq={values['seq']}, not {index}")
            if call is not None and (values["fid"], int(values["target"]),
                                     int(values["result"])) != call[1:]:
                findings.append(f"{where}: fid={values['fid']} target="
                                f"{values['target']} result="
                                f"{values['result']} is not the call "
                                f"{name} reports at line {call[0].number}")
            if call is not None and line.number > call[0].number:
                findings.append(f"{where}: follows the report of its call "
                                f"at line {call[0].number}")
            if entered is None or line.number < entered.number or (
                    stopped is not None and line.number > stopped.number):
                findings.append(f"{where}: not between its BE_MVP:10 and "
                                f":12")
            if int(values["result"]) == 0:
                done = moved.get((int(values["target"]), values["fid"]))
                if done is None or done[1] != domain or \
                        done[0].number > line.number:
                    findings.append(f"{where}: a delivered {values['fid']} "
                                    f"without its target's transition by "
                                    f"{name} before it")
    return findings, parsed


def request_findings(capture, expect, failed=False):
    """The keyed digests (Q6, Q8): each MVPINIT 09 REQUEST (the
    requester's) and RESPONSE (the server's) digest is the checker's own
    HMAC-SHA-256, keyed by the secret, of the request's sequence number as
    8 little-endian bytes and its message zero-padded to 64 bytes; the
    two sides' digests equal for each n; every answered request on both
    sides once and the unanswered one on the requester's alone, timeout=1,
    after the report of its pause call, the requester's call of seq
    unanswered_after_seq. A FAILED run (the requester ended early) shows
    any of its lines, each with the right digest, in order."""
    findings, requests = [], expect["requests"]
    key = bytes.fromhex(expect["secret_hex"])
    messages = {item["n"]: item for item in requests["messages"]}
    sides = {"REQUEST": requests["requester"], "RESPONSE": requests["server"]}
    seen = {}
    for domain, lines in enumerate(capture.domains):
        for line in lines:
            if not line.text.startswith("MVPINIT 09 "):
                continue
            match = REQUEST.fullmatch(line.text)
            if not match or sides[match.group(1)] != domain or int(
                    match.group(2)) not in messages:
                findings.append(f"line {line.number}: {line.text[:60]!r} is "
                                f"no request of G{domain}'s")
                continue
            kind, number = match.group(1), int(match.group(2))
            seen.setdefault((kind, number), []).append((line, match.group(3)))
    for (kind, number), entries in sorted(seen.items()):
        item = messages[number]
        text = item["message"].encode("ascii").ljust(64, b"\0")
        if text.hex() != item["message_hex"] or len(text) != 64:
            findings.append(f"request {number}'s message_hex is not its "
                            f"message zero-padded to 64 bytes")
        own = hmac.new(key, number.to_bytes(8, "little") + text,
                       hashlib.sha256).hexdigest()
        for line, digest in entries:
            if digest is None and (kind != "REQUEST" or
                                   not item.get("timeout")):
                findings.append(f"line {line.number}: a timeout for request "
                                f"{number}, which is answered")
            elif digest is not None and (digest != own or
                                         item.get("timeout")):
                findings.append(f"line {line.number}: {kind} n={number} "
                                f"digest={digest[:16]}... is not the "
                                f"HMAC-SHA-256 {own[:16]}... of its request"
                                + (", which is unanswered" if
                                   item.get("timeout") else ""))
        if len(entries) > 1:
            findings.append(f"{len(entries)} {kind} lines for request "
                            f"{number}")
    digests = {key: entries[0][1] for key, entries in seen.items()}
    for number, item in sorted(messages.items()):
        both = digests.get(("REQUEST", number)), digests.get(("RESPONSE",
                                                               number))
        if None not in both and both[0] != both[1]:
            findings.append(f"request {number}: the requester's digest "
                            f"{both[0][:16]}... and the server's "
                            f"{both[1][:16]}... differ")
        want = {"REQUEST": 1, "RESPONSE": 0 if item.get("timeout") else 1}
        for kind, count in want.items():
            if not failed and len(seen.get((kind, number), [])) != count:
                findings.append(f"{len(seen.get((kind, number), []))} {kind} "
                                f"lines for request {number}, expected "
                                f"{count}")
    if failed:
        answered = [number for kind, number in sorted(seen)
                    if kind == "RESPONSE"]
        if answered != list(range(1, len(answered) + 1)):
            findings.append(f"the server answered requests {answered}, not "
                            f"a first run of them")
    calls = [call for call in guest_calls(capture.domains[
        requests["requester"]])[0] if call[1] in MGMT_NAMES]
    after = requests.get("unanswered_after_seq")
    for (kind, number), entries in seen.items():
        line = entries[0][0]
        if entries[0][1] is None and after and (
                len(calls) < after or line.number < calls[after - 1][0]
                .number):
            findings.append(f"line {line.number}: request {number}'s timeout "
                            f"precedes the report of request {after}, the "
                            f"pause")
    return findings


def order_findings(capture, expect):
    """The declared order of the transitions and the ends (Markers): each
    of the expectation's order prefixes on exactly one of hart 0's lines,
    in that order."""
    findings, last = [], None
    for prefix in expect.get("order", []):
        hits = [line for line in capture.monitor
                if (line.text + " ").startswith(prefix + " ")]
        if len(hits) != 1:
            findings.append(f"{len(hits)} lines start {prefix!r}, expected "
                            f"one")
            continue
        if last is not None and hits[0].number < last.number:
            findings.append(f"line {hits[0].number}: {prefix!r} precedes "
                            f"line {last.number}, {last.text[:40]!r}, "
                            f"against the declared order")
        last = hits[0]
    return findings


def required_findings(capture, outcome):
    """A declared failure's required lines (M2's no-grant-check): each on
    exactly one of hart 0's lines before its first FAIL; and a declared
    run budget at most the run-timeout DETAIL's ticks."""
    lines = []
    for line in capture.monitor:
        if line.text.startswith(FAIL_PREFIX):
            break
        lines.append(line)
    findings = [f"{count} of hart 0's lines before the failure are "
                f"{entry['template'][:60]!r}, expected one"
                for entry in outcome.get("required_lines", [])
                for count in [sum(1 for line in lines
                                  if re.fullmatch(entry["regex"],
                                                  line.text))]
                if count != 1]
    if "run_budget_ticks" in outcome:
        budget = int(outcome["run_budget_ticks"], 16)
        details = [DETAIL_FORMS["ticks"].fullmatch(line.text)
                   for line in capture.monitor[len(lines):]]
        ticks = [int(match.group(1), 16) for match in details if match]
        if not ticks or ticks[0] < budget:
            findings.append(f"the run-timeout DETAIL's ticks "
                            f"{hex(ticks[0]) if ticks else 'none'} are not "
                            f"at least the budget 0x{budget:x}")
    return findings


def ping_findings(state, expect, mgmts):
    """The current tick probe, or a historical IPI probe: ordered times,
    then the M2-A.1 SPV rule. A tick's latency is recorded, not judged."""
    findings, waited = [], {}
    waits = [dict(zip(MGMT_FIELDS, match.groups())) for match in (
        MGMT.fullmatch(line.text) for line in mgmts) if match]
    # restart's form names the requester's run: a probe here is a first
    # run's (a later run's is restart_findings()'), so its wait is one of
    # run 1.
    waits += [{"hart": match[1], "domain": match[2], "seq": match[4],
               "ticks": match[12], "service": match[13]} for match in (
        RESTART_MGMT.fullmatch(line.text) for line in mgmts)
        if match and match[3] == "1"]
    for key, line in state.sequence:
        match = probe_match(expect, line.text) if key[0] == "BE_MVP:11" \
            else None
        if not match:
            continue
        hart, domain = int(match.group(1)), int(match.group(2))
        sent, received, answered = (int(value, 16)
                                    for value in match.groups()[2:5])
        if not sent <= received <= answered:
            findings.append(f"line {line.number}: G{domain}'s BE_MVP:11 "
                            f"times are not sent <= received <= answered")
        if match.group(6) == "1":
            continue
        received = int(match.group(4), 16)
        where = (f"line {line.number}: G{domain}'s BE_MVP:11 spv=0, a "
                 f"PONG answered in HS")
        if "mgmt" not in expect:
            findings.append(f"{where}, but the image has no management "
                            f"extension, so its hart never waits in HS "
                            f"(Plan revision M2-A.1)")
            continue
        wait = next((values for values in waits
                     if int(values["hart"]) == hart and
                     int(values["ticks"], 16) <= received <=
                     int(values["ticks"], 16) + int(values["service"], 16)),
                    None)
        if wait is None:
            findings.append(f"{where}, but received=0x{received:x} lies in "
                            f"no management wait of hart {hart}, [ticks, "
                            f"ticks + service] of a BE_MVP:MGMT line naming "
                            f"it (Plan revision M2-A.1)")
        else:
            waited[domain] = wait
    return findings, waited


def later_probe_findings(probe, run, mgmts):
    """restart's later run RUN's TICK_PROBE line PROBE under the first
    run's rules (ping_findings()): its times sent <= received <=
    answered; and spv=0, a PONG answered in HS, only where received= lies
    inside [ticks, ticks + service] of a BE_MVP:MGMT line (MGMTS) of its
    hart in that run, which restart's form names (Plan revision M2-A.1).
    A line of another form is its run's rule's to refuse."""
    match = TICK_PROBE.fullmatch(probe.text)
    if match is None:
        return []
    findings, hart, domain = [], int(match.group(1)), int(match.group(2))
    sent, received, answered = (int(value, 16)
                                for value in match.groups()[2:5])
    where = f"line {probe.number}: G{domain}'s run {run} BE_MVP:11"
    if not sent <= received <= answered:
        findings.append(f"{where} times are not sent <= received <= "
                        f"answered")
    waits = [wait for wait in (RESTART_MGMT.fullmatch(line.text)
                               for line in mgmts)
             if wait and int(wait[1]) == hart and int(wait[3]) == run]
    if match.group(6) == "0" and not any(
            int(wait[12], 16) <= received <=
            int(wait[12], 16) + int(wait[13], 16) for wait in waits):
        findings.append(f"{where} spv=0, a PONG answered in HS, but "
                        f"received=0x{received:x} lies in no management "
                        f"wait of hart {hart} in its run {run}, [ticks, "
                        f"ticks + service] of a BE_MVP:MGMT line of that "
                        f"run (Plan revision M2-A.1)")
    return findings


def budget_of(state, layout_budget):
    line = state.matched.get(("BE_MVP:07", None))
    match = re.search(rf" budget_ticks=({HEX})$", line.text) if line else None
    return int(match.group(1), 16) if match else layout_budget


def costs(state, shutdowns, denials=None, requests=None, waited=None):
    """The Costs stage, recorded only: ticks from the records' times, each
    denial's service ticks (its post minus its exit, M1), and each
    management request's (its answer minus the request) and the
    measurement's ticks (M2); and, for a probe served inside a management
    wait (WAITED, ping_findings(); Plan revision M2-A.1), that fact and
    the seq of the request whose wait holds it."""
    out = {}
    waited = waited or {}
    for domain, log in sorted((denials or {}).items()):
        for index, (_, values) in enumerate(log, 1):
            out[f"g{domain}_denial{index}_service_ticks"] = values["service"]
    for domain, log in sorted((requests or {}).items()):
        for _, values in log:
            out[f"g{domain}_mgmt{values['seq']}_service_ticks"] = int(
                values["service"], 16)
    for _, line in state.sequence:
        match = MEASURED.fullmatch(line.text)
        if match:
            out["hart0_measure_ticks"] = int(match.group(5), 16)
    for domain, values in sorted(shutdowns.items()):
        run = values["ticks"] - values["entered"]
        out[f"g{domain}_run_ticks"] = run
        out[f"g{domain}_run_ticks_per_exit"] = run // max(values["exits"], 1)
        ping = state.matched.get(("BE_MVP:11", domain))
        match = ((TICK_PROBE if "TICK_PROBE" in ping.text else IPI_PROBE)
                 .fullmatch(ping.text)) if ping else None
        if match:
            sent, received, answered = (int(value, 16) for value in
                                        match.groups()[2:5])
            out[f"g{domain}_ping_to_receipt_ticks"] = received - sent
            out[f"g{domain}_receipt_to_pong_ticks"] = answered - received
            if domain in waited:
                out[f"g{domain}_ping_in_mgmt_wait"] = 1
                out[f"g{domain}_ping_mgmt_seq"] = int(waited[domain]["seq"])
    line = state.matched.get(("BE_MVP:13", None))
    match = COMPLETE.fullmatch(line.text) if line else None
    if match:
        records, wakes = int(match.group(2)), int(match.group(3))
        idle, ticks = int(match.group(4), 16), int(match.group(6), 16)
        out.update(hart0_idle_ticks=idle, hart0_run_ticks=ticks,
                   hart0_wakes=wakes, hart0_records=records,
                   hart0_idle_permille=idle * 1000 // max(ticks, 1))
    return out


def detail_findings(klass, outcome, detail, expect, state, findings):
    """The DETAIL line after a declared failure (or its absence); a
    variant that declares its DETAIL lines (M1's) needs one of them, even
    for a class whose own form takes none (gstage, the channel check)."""
    forms = CLASS_DETAIL.get(klass)
    if "boundary" in expect and forms == ("start",):
        forms = ("start-on",)
    declared = outcome.get("detail_lines")
    if detail is None:
        if forms or outcome.get("detail") or declared:
            findings.append(f"class {klass} needs a BE_MVP:DETAIL line")
        return
    if declared is not None:
        if not any(re.fullmatch(entry["regex"], detail.text)
                   for entry in declared):
            findings.append(f"line {detail.number}: {detail.text[:70]!r} is "
                            f"none of the variant's DETAIL lines")
        if not forms:
            return
    allowed = (OPTIONAL_DETAIL + (("unit",) if "units" in expect else ())
               if forms is None else forms) + \
        (REMAP_DETAIL.get(klass, ()) if "protocol" in expect else ()) + \
        (RESTART_DETAIL.get(klass, ()) if "restart" in expect else ())
    if "restart" in expect:
        allowed = tuple(RESTART_FORMS.get(form, form) for form in allowed)
    if not allowed:
        findings.append(f"line {detail.number}: class {klass} takes no "
                        f"BE_MVP:DETAIL line")
        return
    named = [(form, DETAIL_FORMS[form].fullmatch(detail.text))
             for form in allowed]
    named = [(form, match) for form, match in named if match]
    if not named:
        findings.append(f"line {detail.number}: {detail.text!r} is not a "
                        f"{'/'.join(allowed)} DETAIL for class {klass}")
        return
    form, match = named[0]
    form = {value: key for key, value in RESTART_FORMS.items()}.get(form,
                                                                    form)
    if form in ("henvcfg", "ticks", "boundary", "states"):
        if outcome.get("detail") == "domain":
            findings.append(f"line {detail.number}: the DETAIL names no "
                            f"domain")
        return
    domain, hart = int(match.group(1)), int(match.group(2))
    bindings = expect["domains"]
    wanted = outcome.get("domain", domain)
    if domain != wanted or domain >= len(bindings):
        findings.append(f"line {detail.number}: the DETAIL names domain "
                        f"{domain}, expected {wanted}")
    elif hart != outcome.get("hart", bindings[domain]["hart"]):
        findings.append(f"line {detail.number}: the DETAIL names hart {hart},"
                        f" not domain {domain}'s")
    elif form == "exit" and ("BE_MVP:10", domain) not in state.matched:
        findings.append(f"line {detail.number}: the DETAIL names domain "
                        f"{domain}, which never entered")
    if form == "exit":
        cause = int(match.group(3), 16)
        if not CAUSE_FITS.get(klass, lambda value: True)(cause):
            findings.append(f"line {detail.number}: cause 0x{cause:x} does "
                            f"not fit class {klass}")
        if "cause" in outcome and cause != outcome["cause"]:
            findings.append(f"line {detail.number}: cause 0x{cause:x}, "
                            f"expected 0x{outcome['cause']:x}")


def fallback_findings(capture, expect, state, tail, findings):
    """ring-full (Plan revision M0-A.3, as implemented): hart 0 drained
    nothing after both entries; each domain hart printed its own FAIL and
    DETAIL lines; the other hart's shutdown may cut the last line."""
    klass = expect["outcome"]["fail"]
    for ident in ("BE_MVP:11", "BE_MVP:12", "BE_MVP:13", "BE_MVP:14"):
        if state.started(ident):
            findings.append(f"hart 0 printed {ident} before the first FAIL")
    if not state.holds("BE_MVP:10"):
        findings.append("the fallback FAIL precedes both domains' entries")
    if any(capture.domains):
        findings.append("hart 0 printed a domain line before the fallback")
    fails, details = 1, 0
    domains = set()
    for position, line in enumerate(tail):
        last = capture.cut and position == len(tail) - 1
        if line.text == FAIL_PREFIX + klass:
            fails += 1
            continue
        match = DETAIL_FORMS["exit"].fullmatch(line.text) or \
            DETAIL_FORMS["domain"].fullmatch(line.text)
        if match:
            domain, hart = int(match.group(1)), int(match.group(2))
            bindings = expect["domains"]
            if domain >= len(bindings) or hart != bindings[domain]["hart"] \
                    or domain in domains:
                findings.append(f"line {line.number}: the fallback DETAIL "
                                f"does not name a domain hart once")
            domains.add(domain)
            details += 1
            if details > fails:
                findings.append(f"line {line.number}: a DETAIL before its "
                                f"FAIL")
            continue
        if last and (line.text.startswith(DETAIL_PREFIX + "domain=") or
                     (FAIL_PREFIX + klass).startswith(line.text)):
            capture.findings = [finding for finding in capture.findings
                                if "mid-line" not in finding]
            continue
        findings.append(f"line {line.number}: {line.text[:60]!r} is not a "
                        f"domain hart's fallback line")
    if fails > len(expect["domains"]) or details == 0:
        findings.append(f"{fails} fallback FAIL and {details} DETAIL lines")


def failure_findings(capture, expect, plan, stream, findings):
    """A declared failure: class, place, DETAIL, and nothing after."""
    outcome = expect["outcome"]
    klass = outcome["fail"]
    first = next((index for index, line in enumerate(stream)
                  if line.text.startswith(FAIL_PREFIX)), None)
    if first is None:
        state = walk(stream, plan)
        findings += state.findings
        findings.append(f"no BE_MVP:FAIL {klass} line")
        return state
    state = walk(stream[:first], plan)
    findings += state.findings
    fail = stream[first]
    if fail.text != FAIL_PREFIX + klass:
        findings.append(f"line {fail.number}: {fail.text!r}, expected "
                        f"{FAIL_PREFIX + klass!r}")
    after = outcome["after"]
    if after == "none":
        begun = [ident for ident in (R3_PRELUDE[0].split()[0],
                                     f"{CORE_PRELUDE} BOOT_VALIDATED")
                 if state.started(ident)]
        if begun:
            findings.append(f"the failure follows {begun[0]}, expected none")
    elif not state.holds(after):
        findings.append(f"the failure precedes the end of {after}")
    elif after not in RUN_GROUPS:
        later = plan.ids[plan.ids.index(after) + 1:]
        early = [ident for ident in later if state.started(ident)]
        if early:
            findings.append(f"the failure follows {early[-1]}, expected "
                            f"{after}")
    tail = stream[first + 1:]
    findings += cross_findings(state, capture, expect, fail.number)
    if outcome.get("fallback"):
        fallback_findings(capture, expect, state, tail, findings)
        return state
    detail = tail[0] if tail and tail[0].text.startswith(DETAIL_PREFIX) \
        else None
    detail_findings(klass, outcome, detail, expect, state, findings)
    rest = tail[1:] if detail else tail
    if rest and rest[0].text == SRST_RETURNED:
        rest = rest[1:]
    for line in rest:
        findings.append(f"line {line.number}: {line.text[:60]!r} after the "
                        f"failure")
    return state


def refusal(capture, expect, plan, stream, rule, boot_hart):
    """Findings against the declared refusal (Plan revision M0-A.2): a boot
    hart that is one of the run's domain harts is BE_MVP:02's STARTED hart
    and fails it as firmware; None when the start rule names no domain
    hart, so the capture is no refusal at all."""
    if rule is None or rule not in run_harts(expect) or \
            "shim_line" in expect["outcome"]:
        return None
    findings = []
    upto = next((index for index, line in enumerate(stream)
                 if line.text.startswith("BE_MVP:02 ")), len(stream))
    state = walk(stream[:upto], plan)
    findings += state.findings
    if not state.holds("BE_MVP:01") or state.started("BE_MVP:02"):
        findings.append("the refusal does not follow BE_MVP:01")
    rest = stream[upto:]
    if not rest:
        return findings + ["no BE_MVP:02 names the refused boot hart"]
    started = firmware_findings(rest[0], rule, False, findings, {})
    if started != rule:
        findings.append(f"BE_MVP:02 does not name the boot hart {rule}")
    rest = rest[1:]
    if rest and rest[0].text.startswith("BE_MVP:PROBE hsm ") and \
            any(key_of(entry["template"]) == ("BE_MVP:PROBE hsm", None)
                for entry in plan.prelude):
        rest = rest[1:]
    if not rest or rest[0].text != FAIL_PREFIX + "firmware":
        findings.append("BE_MVP:FAIL firmware does not follow BE_MVP:02")
    rest = rest[1:]
    if rest and rest[0].text == SRST_RETURNED:
        rest = rest[1:]
    findings += [f"line {line.number}: {line.text[:60]!r} after the refusal"
                 for line in rest]
    if any(capture.domains):
        findings.append("a domain line in a refused run")
    if boot_hart is not None and boot_hart != rule:
        findings.append(f"the loader's boot hart {boot_hart} is not the "
                        f"refused {rule}")
    return findings


PROBE_VALUES = re.compile(r"([a-z_0-9]+)=([^ ]+)")


def probe_stops(state, started):
    """The probe table's stop conditions on the probe lines' values; every
    value is recorded either way."""
    stops, values = [], {}
    for key, line in state.sequence:
        if not key[0].startswith("BE_MVP:PROBE "):
            continue
        fields = dict(PROBE_VALUES.findall(line.text))
        kind = key[0].split(" ", 1)[1]
        label = kind + ("-" + fields[next(iter(fields))]
                        if kind in ("gpf", "ipi", "order", "vmid") else
                        "-" + next(iter(fields)).split("_")[0]
                        if kind == "console-input" else "")
        values[label] = fields
        if kind == "hsm":
            for pair in fields["status"].split(","):
                hart, status = (int(value) for value in pair.split(":"))
                if status != (0 if hart == started else 1):
                    stops.append(f"stop 6: hart {hart} HSM status {status}")
        elif kind == "gpf" and int(fields["htval"], 16) != \
                int(fields["gpa"], 16) >> 2:
            stops.append(f"stop 6: {label} htval {fields['htval']} is not "
                         f"GPA >> 2")
        elif kind == "ipi" and fields["delivered"] != fields["sent"]:
            stops.append(f"stop 6: {label} delivered {fields['delivered']} "
                         f"of {fields['sent']}")
        elif kind == "order" and fields["mode"] == "fenced" and \
                fields["stale"] != "0":
            stops.append(f"stop 6: {fields['stale']} stale reads with "
                         f"fences")
        elif kind == "vmid" and fields["mode"] == "distinct" and \
                fields["after"] != fields["value_b"]:
            stops.append("stop 6: a stale translation under distinct VMIDs")
    return stops, values


# probe-console-input (M7-5; planning/mvp-m7-plan.md, D-12).
PROBE_INPUT_TAG = "BE_MVP:PROBE console-input"
PROBE_BYTES_LINE = re.compile(r"BE_MVP:PROBE console-input bytes=")
PROBE_BYTES = re.compile(rf"BE_MVP:PROBE console-input bytes=({DEC}) "
                         r"hex=((?:[0-9a-f]{2}){1,64})")


def input_probe_findings(state, received, mode):
    """probe-console-input's lines of received bytes RECEIVED against
    its window's line and its counts' line (the docstring's rule)."""
    probe = [line for key, line in state.sequence
             if key[0] == PROBE_INPUT_TAG]
    if len(probe) != 2:
        return [] if not received else ["lines of received bytes without "
                                        "the probe's window and counts"]
    window, counts = probe
    findings, data = [], bytearray()
    for index, line in enumerate(received):
        match = PROBE_BYTES.fullmatch(line.text)
        chunk = bytes.fromhex(match.group(2)) if match else b""
        data += chunk
        if not match or int(match.group(1)) != len(data) or (
                index + 1 < len(received) and len(chunk) != 64):
            findings.append(f"line {line.number}: {line.text[:48]!r} is not "
                            f"the count so far, {len(data)}, in lines of 64")
        if not window.number < line.number < counts.number:
            findings.append(f"line {line.number}: received bytes outside the "
                            f"probe's window")
    fields = {name: value for name, value in PROBE_VALUES.findall(
        counts.text)}
    numbers = {name: int(value) for name, value in fields.items()
               if name != "sha256"}
    if numbers.get("total") != len(data) or fields.get("sha256") != \
            hashlib.sha256(data).hexdigest()[:16]:
        findings.append(f"the counts' total and sha256 are not those of the "
                        f"{len(data)} bytes received")
    if numbers.get("nonzero_polls", 0) > numbers.get("polls", 0) or \
            numbers.get("max_per_poll", 0) > 256:
        findings.append("nonzero_polls above polls, or max_per_poll above "
                        "256")
    if mode == "direct" and (numbers.get("total"), numbers.get("errors")) \
            != (0, 0):
        findings.append("total or errors not 0 in a QEMU run, where nothing "
                        "is typed")
    return findings


def anchor_findings(capture, state, expect, parsed, measured, mgmts, facts):
    """M2's rules on a v3 capture (planning/mvp-m2-plan.md, "Scenarios and
    the harness", Markers): the pages against the report; the measurement
    against the checker's own, from MEASURED (the build outputs);
    the management log against the guests' calls and the declared
    requests; the transitions; the keyed digests, where the domains ran;
    the declared order; and a declared failure's required lines. Returns
    (findings, hart 0's parsed requests by domain)."""
    outcome = expect["outcome"]
    prefix = outcome.get("prefix_domains", [])
    findings = [] if parsed is None else pages_report_findings(
        state, expect, parsed)
    # M9's launch records and registers replace M2's one measurement
    # (planning/mvp-m9-plan.md, D-2, D-4): the log module judges them, and
    # the pinned measurement serves the retained M2 to RC3 fixtures alone.
    if "log" not in expect:
        findings += measurement_findings(capture, expect, measurement_value(
            expect, parsed, measured), facts)
    elif measured == PINNED_MEASUREMENT:
        findings.append("the pinned measurement serves the retained M2 to "
                        "RC3 fixtures alone, never a capture whose "
                        "expectation carries M9's log data")
    found, requests = mgmt_findings(capture, state, expect, mgmts, facts,
                                    prefix)
    findings += found + transition_findings(state, expect)
    # M15: a v4 scenario declares no keyed requests: its I/O is the guests'
    # own, which their RESULT judges.
    if (outcome.get("pass") or prefix) and "requests" in expect:
        findings += request_findings(capture, expect, "fail" in outcome)
    findings += order_findings(capture, expect)
    if "fail" in outcome:
        findings += required_findings(capture, outcome)
    return findings, requests


# ------------------------------------------------- M7-4: console input
# planning/mvp-m7-plan.md, D-3, D-4, D-11, Q8, Q15: hart 0's input lines,
# BE_MVP:15 to :18, the session's typed keys (tests/session-typist.py's
# typed.txt), and the run nonce.
INPUT_TAGS = ("BE_MVP:15", "BE_MVP:16", "BE_MVP:17", "BE_MVP:18")
FOCUS_NONE = "BE_MVP:16 FOCUS none"
FOCUS_LINE = re.compile(r"BE_MVP:16 FOCUS (none|g([0-9]))")
DROP_REASONS = ("no-focus", "no-grant", "not-running", "ring-full",
                "bad-sequence", "before-armed")
DROP_LINE = re.compile(r"BE_MVP:17 INPUT_DROP (" + "|".join(DROP_REASONS) +
                       ")")
INPUT_SUMMARY = re.compile(
    rf"BE_MVP:18 INPUT read=({DEC}) g0=({DEC}):([0-9a-f]{{16}}) "
    rf"g1=({DEC}):([0-9a-f]{{16}}) dropped=(none|[a-z-]+:{DEC}"
    rf"(?:,[a-z-]+:{DEC})*)")
TYPED_ROW = re.compile(r"\+[0-9]+\.[0-9]{3} [0-9TZ:.-]+ step=([0-9]+) "
                       r"key=0x([0-9a-f]{2})")
INPUT_PREFIX = 0x7e
NONCE_TOKEN, NONCE_FORM = "NONCE", re.compile(r"[0-9a-f]{16}")
# The hostile guest's look-alikes (guest/mvp-init.c, /init-hostile).
FORGED_RUN, FORGED_PREFIX = "BE_MVP:13 RUN_COMPLETE forged", \
    "BE_MVP_G1: forged"
CHAN_LINE = re.compile(r"MVPINIT 12 CHAN (write|read) gpa=(0x[0-9a-f]+) "
                       rf"bytes=({DEC}) text=(.*)")


def input_model(data, grants):
    """src/mvp-input.c's routing of DATA, the bytes after the first poll's
    discards, with GRANTS (domain indices): the table (D-3) at the start of
    a line, after the prefix, and in a line; a selection of an ungranted
    domain a no-grant drop, input without a focus a no-focus drop, a bad
    sequence's byte a bad-sequence drop. (each domain's delivered bytes,
    {reason: dropped}, the focus selections, the reasons in first-drop
    order). Not modelled: not-running and ring-full, which no session
    provokes."""
    state, focus = "start", None
    delivered = [bytearray(), bytearray()]
    dropped = dict.fromkeys(DROP_REASONS, 0)
    selected, firsts = [], []

    def drop(reason):
        dropped[reason] += 1
        if reason not in firsts:
            firsts.append(reason)
    for byte in data:
        if state == "prefix":
            if byte == INPUT_PREFIX:
                state = "line"
            elif byte in (0x30, 0x31):
                state = "start"
                if byte - 0x30 in grants:
                    focus = byte - 0x30
                    selected.append(focus)
                else:
                    drop("no-grant")
                continue
            else:
                state = "start"
                drop("bad-sequence")
                continue
        elif state == "start" and byte == INPUT_PREFIX:
            state = "prefix"
            continue
        else:
            state = "start" if byte in (0x0d, 0x0a) else "line"
        if focus is None:
            drop("no-focus")
        else:
            delivered[focus].append(byte)
    return delivered, dropped, selected, firsts


def typed_keys(text, section, nonce, findings):
    """typed.txt's keys, each step's the bytes the expectation's step
    types with the nonce in place of NONCE, in the steps' order; or None
    with a finding."""
    rows = []
    for number, line in enumerate(text.splitlines(), 1):
        if not line or line.startswith("#"):
            continue
        match = TYPED_ROW.fullmatch(line)
        if not match:
            findings.append(f"typed.txt line {number}: {line[:60]!r} is no "
                            f"key")
            return None
        rows.append((int(match.group(1)), int(match.group(2), 16)))
    keys, at = [], 0
    for step in section["steps"]:
        want = step["typed"].replace(NONCE_TOKEN, nonce).encode("ascii")
        got = bytes(byte for index, byte in rows[at:at + len(want)]
                    if index == step["index"])
        if got != want:
            findings.append(f"typed.txt: step {step['index']}'s keys are "
                            f"{got!r}, not the session's {want!r}")
            return None
        keys += want
        at += len(want)
    if at != len(rows):
        findings.append(f"typed.txt: {len(rows) - at} keys after the "
                        f"session's last step")
        return None
    return bytes(keys)


def nonce_periods(section, focus_lines):
    """Each focus period (the line its BE_MVP:16 opens it at, the next
    :16's, and its domain) in which the session types or expects the
    nonce."""
    periods, current = [], -1
    for step in section["steps"]:
        if step["kind"] == "focus":
            current += 1
            continue
        if NONCE_TOKEN in step["typed"] or (
                step["kind"] == "expect" and NONCE_TOKEN in step["value"]):
            if 0 <= current < len(focus_lines) and current not in [
                    period[3] for period in periods]:
                line, domain = focus_lines[current]
                end = focus_lines[current + 1][0].number \
                    if current + 1 < len(focus_lines) else 1 << 62
                periods.append((line.number, end, domain, current))
    return periods


def console_findings(data, capture, state, expect, events, options, facts):
    """An image with console input (M7-4; planning/mvp-m7-plan.md, D-11):
    BE_MVP:15 and :16 FOCUS none in the prelude (the plan's order), then
    the session's :16 FOCUS lines in its order, :17 only for the reasons it
    provokes (before-armed at most once), and :18 before :13 reconciled
    with typed.txt, the session, and the nonce: read the keys typed, at
    least delivered plus dropped; each domain's delivered count and the
    first 16 hex digits of its SHA-256 those of the bytes typed while it
    had the focus (input_model()), an ungranted domain's none; the drops
    the model's; the nonce in its focused domain's lines in each focus
    period that types it and in no other line; each channel read the text
    last written; and the secret, raw or in hex, nowhere in the
    capture."""
    findings = []
    section = expect["console_input"]
    grants = section["grants"]
    nonce, typed, session = (options.get(key) for key in (
        "nonce", "typed", "session"))
    if session is not None and hashlib.sha256(session).hexdigest() != \
            section["session"]["sha256"]:
        findings.append("the session file is not the one the expectation "
                        "was generated from")
    if nonce is None or not NONCE_FORM.fullmatch(nonce):
        findings.append("no run nonce (--nonce, 16 hex digits) for an image "
                        "with console input")
        nonce = None
    focus_lines, reasons = [], []
    for line in events:
        match = FOCUS_LINE.fullmatch(line.text)
        if match and match.group(2) is not None:
            focus_lines.append((line, int(match.group(2))))
        elif match:
            findings.append(f"line {line.number}: a second {FOCUS_NONE}")
        elif DROP_LINE.fullmatch(line.text):
            reasons.append(DROP_LINE.fullmatch(line.text).group(1))
        else:
            findings.append(f"line {line.number}: malformed input line "
                            f"{line.text[:60]!r}")
    focused = [domain for _, domain in focus_lines]
    if focused != section["focus"]:
        findings.append(f"the BE_MVP:16 FOCUS lines name "
                        f"{['g%d' % domain for domain in focused]}, not the "
                        f"session's {['g%d' % d for d in section['focus']]}")
    for reason in sorted(set(reasons)):
        if reasons.count(reason) > 1:
            findings.append(f"BE_MVP:17 INPUT_DROP {reason} "
                            f"{reasons.count(reason)} times; only a reason's "
                            f"first drop prints it")
    provoked = set(section["drops"]) | {"before-armed"}
    findings += [f"a BE_MVP:17 INPUT_DROP {reason}, which the session does "
                 f"not provoke" for reason in sorted(set(reasons) - provoked)]
    findings += [f"no BE_MVP:17 INPUT_DROP {reason}, which the session "
                 f"provokes" for reason in section["drops"]
                 if reason not in reasons]
    line = state.matched.get(("BE_MVP:18", None))
    summary = INPUT_SUMMARY.fullmatch(line.text) if line else None
    if summary is None:
        return findings + ["no well-formed BE_MVP:18 INPUT line"]
    read = int(summary.group(1))
    delivered = [(int(summary.group(2)), summary.group(3)),
                 (int(summary.group(4)), summary.group(5))]
    dropped = {} if summary.group(6) == "none" else {
        reason: int(count) for reason, count in (
            item.split(":") for item in summary.group(6).split(","))}
    facts.update(input_read=str(read), input_dropped=summary.group(6),
                 input_delivered=",".join(f"g{domain}={count}" for domain,
                                          (count, _) in enumerate(delivered)))
    if any(reason not in DROP_REASONS for reason in dropped):
        findings.append(f"BE_MVP:18 dropped={summary.group(6)} names an "
                        f"unknown reason")
    findings += [f"BE_MVP:18 dropped {reason}:{count}, which the session "
                 f"does not provoke" for reason, count in sorted(
                     dropped.items()) if reason not in provoked]
    if set(dropped) - {"before-armed"} != set(reasons) - {"before-armed"} or \
            ("before-armed" in dropped) != ("before-armed" in reasons):
        findings.append(f"BE_MVP:18 dropped={summary.group(6)} and the "
                        f"BE_MVP:17 reasons {reasons} differ")
    if read < sum(count for count, _ in delivered) + sum(dropped.values()):
        findings.append(f"BE_MVP:18 read={read} is less than the bytes "
                        f"delivered and dropped")
    for domain, (count, _) in enumerate(delivered):
        if domain not in grants and count:
            findings.append(f"BE_MVP:18 g{domain}={count}: bytes delivered to "
                            f"a domain without the console input grant")
    keys = typed_keys(typed, section, nonce, findings) \
        if typed is not None and nonce else None
    if typed is None:
        findings.append("no typed record (--typed) for an image with console "
                        "input")
    if keys is not None:
        armed = dropped.get("before-armed", 0)
        model, drops, selected, firsts = input_model(keys[armed:], grants)
        if armed:
            drops["before-armed"] = armed
            firsts.insert(0, "before-armed")
        if read != len(keys):
            findings.append(f"BE_MVP:18 read={read} is not the {len(keys)} "
                            f"keys typed")
        for domain, (count, digest) in enumerate(delivered):
            own = hashlib.sha256(bytes(model[domain])).hexdigest()[:16]
            if count != len(model[domain]):
                findings.append(f"BE_MVP:18 g{domain}={count}: the keys typed "
                                f"while g{domain} had the focus are "
                                f"{len(model[domain])}")
            if digest != own:
                findings.append(f"BE_MVP:18 g{domain}'s SHA-256 {digest} is "
                                f"not {own}, the keys typed while it had the "
                                f"focus")
        wanted = {reason: count for reason, count in drops.items() if count}
        if dropped != wanted:
            findings.append(f"BE_MVP:18 dropped={summary.group(6)}, the keys "
                            f"typed give {wanted or 'none'}")
        if selected != section["focus"] or [
                reason for reason in firsts if reason != "before-armed"] != \
                section["drops"]:
            findings.append(f"the keys typed select {selected} and drop "
                            f"{firsts}, not the session's")
    if nonce:
        periods = nonce_periods(section, focus_lines)
        seen = set()
        for line in capture.monitor:
            if nonce in line.text:
                findings.append(f"line {line.number}: hart 0's line holds the "
                                f"run nonce")
        for domain, lines in enumerate(capture.domains):
            for line in lines:
                if nonce not in line.text:
                    continue
                period = next((period for period in periods if
                               period[0] < line.number < period[1]), None)
                if period is None or period[2] != domain:
                    findings.append(f"line {line.number}: G{domain} prints "
                                    f"the run nonce outside a focus period "
                                    f"of its own that types it")
                else:
                    seen.add(period[3])
        findings += [f"focus period {period[3] + 1} (G{period[2]}): no line "
                     f"of its domain echoes the run nonce"
                     for period in periods if period[3] not in seen]
        if any(nonce in line for line in capture.loader):
            findings.append("the loader's lines hold the run nonce")
    written = []
    for domain, lines in enumerate(capture.domains):
        for line in lines:
            match = CHAN_LINE.fullmatch(line.text)
            if match:
                written.append((line.number, domain, match.group(1),
                                match.group(3), match.group(4)))
    for number, domain, kind, size, text in sorted(written):
        if kind != "read":
            continue
        last = [row for row in sorted(written) if row[2] == "write" and
                row[0] < number]
        if not last or last[-1][3:] != (size, text):
            findings.append(f"line {number}: G{domain} reads bytes={size} "
                            f"text={text!r} back, not the text last written")
    if "secret_hex" in expect:
        secret = bytes.fromhex(expect["secret_hex"])
        raw = data if isinstance(data, bytes) else data.encode(
            "utf-8", "replace")
        for form in (secret, secret.hex().encode(),
                     secret.hex().upper().encode()):
            if form in raw:
                findings.append("the capture holds the secret" +
                                ("" if form == secret else " in hex"))
    return findings


def forged_findings(capture, expect):
    """The hostile guest's look-alikes (M7-4; planning/mvp-m7-plan.md,
    D-4): each exactly once, as a line of the domain that printed it,
    behind that domain's prefix; the word forged in no other domain's line
    and in none of hart 0's."""
    findings = []
    forged = {int(domain): texts for domain, texts in
              expect.get("forged", {}).items()}
    for domain, texts in sorted(forged.items()):
        for text in texts:
            count = sum(line.text == text for line in capture.domains[domain])
            if count != 1:
                findings.append(f"the forged line {text!r} is {count} lines "
                                f"of G{domain}'s, not one")
    for line in capture.monitor:
        if "forged" in line.text:
            findings.append(f"line {line.number}: a forged line as hart 0's: "
                            f"{line.text[:60]!r}")
    for domain, lines in enumerate(capture.domains):
        if domain in forged:
            continue
        for line in lines:
            if "forged" in line.text:
                findings.append(f"line {line.number}: a forged line as "
                                f"G{domain}'s: {line.text[:60]!r}")
    return findings


def record_block(text, boundary, order=None):
    """M11-7: (the capture before M-mode's commit records, findings): the
    records cut from its end, where a boundary-on run whose tree holds a
    digest (BOUNDARY, the expectation's section) prints them, each hart's
    lines in the firmware's form; a record line elsewhere, or in any other
    run, is a finding, as it is in a run whose firmware has no reset
    device to print them at (M11-B, "reset": "absent"). The harts are
    ORDER's hart IDs, in the firmware's order (the card mode's,
    board.json's), or else LAYOUT's, hart N N-th."""
    parts = text.split("\n")
    end = len(parts) - (parts[-1] == "")
    start = end
    while start and RECORD_LINE.fullmatch(parts[start - 1].rstrip("\r")):
        start -= 1
    block = [line.rstrip("\r") for line in parts[start:end]]
    early = [number for number, line in enumerate(parts[:start], 1)
             if RECORD_LINE.search(line)]
    absent = bool(boundary) and boundary.get("reset") == "absent"
    if not (boundary and boundary.get("record")) or absent:
        return text, ["M-mode's commit record in a " + (
            "run whose firmware has no reset device" if absent else
            "run whose tree holds no digest" if boundary else
            "boundary-off run")] if block or early else []
    findings = [f"line {number}: a commit-record line before the monitor's "
                f"last line" for number in early]
    if not block:
        return text, findings + [NO_RECORD]
    harts = LAYOUT["HARTS"] if order is None else len(order)
    hart = at = 0
    while at < len(block):
        wanted = hart if order is None else \
            order[hart] if hart < len(order) else -1
        match = RECORD_LINE.fullmatch(block[at])
        counts = RECORD_FORMS[0].fullmatch(match.group(2)) \
            if int(match.group(1)) == wanted else None
        size = 5 if counts and counts.group(1) == "1" else 1
        for offset in range(size):
            match = RECORD_LINE.fullmatch(block[at + offset]) \
                if at + offset < len(block) else None
            if not counts or not match or int(match.group(1)) != wanted or \
                    not RECORD_FORMS[offset].fullmatch(match.group(2)):
                return text, findings + [
                    f"line {start + at + offset + 1}: " + (
                        f"not the firmware's commit-record line {offset} "
                        f"of hart {wanted}" if wanted >= 0 else
                        f"a commit record beyond the {harts} harts")]
        at += size
        hart += 1
    if hart != harts:
        findings.append(f"the commit record holds {hart} harts, not {harts}")
    return "\n".join(parts[:start]) + "\n", findings


def restart_constant(name, path=MVP_H):
    """M18-3b: BE_MVP_<name> as restart's images read it, the literal
    #define in the first branch of an #if defined(BE_MVP_RESTART) block of
    src/mvp.h; its absence, or a second one, is an error."""
    found = re.findall(
        r"^#if defined\(BE_MVP_RESTART\)\n(?:(?!#else|#endif).*\n)*?"
        rf"#define\s+BE_MVP_{name}\s+(0x[0-9a-fA-F]+|\d+)U?\s*$",
        pathlib.Path(path).read_text(encoding="utf-8"), re.M)
    if len(found) != 1:
        raise SystemExit(f"{path}: BE_MVP_{name} is not one literal #define "
                         f"under BE_MVP_RESTART")
    return int(found[0], 0)


RESTART_LINE_BYTES = restart_constant("CONSOLE_LINE_BYTES")
RESTART_COMMAND_LINE = re.compile(r"\[ *[0-9]+\.[0-9]{6}\] Kernel command "
                                  r"line: ")
RESTART_STAMP = re.compile(r"\[ *[0-9]+\.[0-9]{6}\] ")


def restart_lines(stream):
    """M18-3b: hart 0's lines that leave restart's walk: each
    DOMAIN_RESTARTED, each BE_MVP:RUN, and each VS domain's TICK_PROBE
    after its first (one at each run's entry). M18-3c: each DOMAIN_PAUSED
    and DOMAIN_RESUMED, and each DOMAIN_TERMINATED that a DOMAIN_RESTARTED
    of its VS domain follows (restart_transitions() judges them); a VS
    domain's last DOMAIN_TERMINATED, its last run's end, stays in the walk
    as its expectation's. M18-3d: each BE_MVP:NOTICE (restart_notices())."""
    out, probed, restarted, stream = [], set(), {}, list(stream)
    for line in stream:
        domain = re.search(rf" domain=({DEC}) ", line.text)
        if line.text.startswith(RESTARTED_PREFIX) and domain:
            restarted[domain.group(1)] = line.number
    for line in stream:
        domain = re.search(rf" domain=({DEC}) ", line.text)
        ended = line.text.startswith(TERMINATED_PREFIX) and domain and \
            restarted.get(domain.group(1), 0) > line.number
        if line.text.startswith((RESTARTED_PREFIX, RUN_PREFIX, PAUSED_PREFIX,
                                 RESUMED_PREFIX, NOTICE_PREFIX)) or ended:
            out.append(line)
        elif line.text.startswith("BE_MVP:11 "):
            domain = re.search(rf" domain=({DEC}) ", line.text)
            key = domain.group(1) if domain else line.text
            if key in probed:
                out.append(line)
            probed.add(key)
    return out


def restart_runs(capture, restarts):
    """Each VS domain's runs in order, [(start, lines)] by VS domain: START
    None for its first (from its BE_MVP:10) and else the DOMAIN_RESTARTED
    line that began it, LINES its lines after START and before the next
    one's."""
    starts = {}
    for line in restarts:
        match = RESTARTED.fullmatch(line.text)
        if match:
            starts.setdefault(int(match.group(2)), []).append(line)
    runs = {}
    for domain, lines in enumerate(capture.domains):
        bounds = [None] + starts.get(domain, [])
        runs[domain] = [(start, [
            line for line in lines
            if (start is None or line.number > start.number) and
            (end is None or line.number < end.number)])
            for start, end in zip(bounds, bounds[1:] + [None])]
    return runs


def restart_joined(lines):
    """A run's lines, its kernel command line joined to the pieces that
    the monitor cut it into: a full console line is posted as its own line
    when another byte of it comes (src/mvp-sbi.c), so while each piece so
    far is RESTART_LINE_BYTES long the line goes on on its VS domain's next
    line, unless that line is the kernel's next, its stamp first (a
    command line of exactly that length that ends there; no piece of the
    arguments begins so)."""
    out = []
    for line in lines:
        if out and RESTART_COMMAND_LINE.match(out[-1].text) and \
                len(out[-1].text) == RESTART_LINE_BYTES * out[-1].pieces \
                and not RESTART_STAMP.match(line.text):
            pieces = out[-1].pieces + 1
            out[-1] = Line(out[-1].number, out[-1].text + line.text)
            out[-1].pieces = pieces
            continue
        out.append(Line(line.number, line.text))
        out[-1].pieces = 1
    return out


def restart_guest_findings(domain, runs, expect, pins, sbi_time,
                           prefix=False):
    """Each run of DOMAIN's guest (B7's rules, run by run): its templates
    in order, its init lines once, its program's lines in their forms
    (guest/mvp-io.c); a rejected word only in the program's own lines and
    in the kernel's panic that its program announced, as the run's last
    line. PREFIX: a failure ended the VS domain, so its last run's lines need
    only be a prefix of its required ones (domain_findings()). A run that
    ends at its budget: VS domain 0's RESULT fail as its last line,
    after its stall for its peer's ack."""
    findings = []
    own = dict(expect, rejected=[])
    timed = domain == 0 and expect.get("outcome", {}).get(
        "fail") == "run-timeout"
    for number, (_, lines) in enumerate(runs, 1):
        where = f"G{domain} run {number}"
        whole = restart_joined(lines)
        announced = any(RESTART_PANIC.fullmatch(line.text)
                        for line in whole)
        for at, line in enumerate(whole):
            program = any(form.fullmatch(line.text)
                          for form in RESTART_GUEST_FORMS)
            panic = announced and at == len(whole) - 1 and \
                RESTART_KERNEL_PANIC.fullmatch(line.text)
            # The program's own lines may name a panic (an intent, or its
            # reset); the kernel's panic only as its program announced it.
            allowed = ("panic",) if program or "] Kernel command line: " \
                in line.text else ()
            allowed += ("panic", "Attempted to kill init") if panic else ()
            allowed += ("RESULT fail",) if timed and number == len(
                runs) and 0 < at == len(whole) - 1 and line.text == \
                "MVPINIT 05 RESULT fail" and RESTART_STALL_ACK.fullmatch(
                    whole[at - 1].text) else ()
            for pattern in expect["rejected"]:
                if pattern in line.text and pattern not in allowed:
                    findings.append(f"line {line.number}: rejected "
                                    f"{pattern!r} in {where} line "
                                    f"{line.text[:80]!r}")
        findings += [f"{where}: {finding}" for finding in domain_findings(
            domain, whole, own, pins, sbi_time, prefix and number == len(
                runs), optional=RESTART_GUEST_FORMS)]
    return findings


def restart_denial_findings(capture, state, expect, denies, facts, runs):
    """The denial log against the guests' reports run by run: each run of
    each VS domain, its DENY lines between its entry and its end, its own
    MVPINIT 08 reports, and its expected denials (a run's seq from 1); a
    failure's prefix VS domain's last run, a prefix of them."""
    findings, log = [], {}
    prefix = expect["outcome"].get("prefix_domains", [])
    for domain, domain_runs in runs.items():
        ends = [start for start, _ in domain_runs[1:]] + \
            [stop_line(state, domain)]
        for number, ((start, lines), end) in enumerate(zip(domain_runs,
                                                           ends), 1):
            first = start or state.matched.get(("BE_MVP:10", domain))
            if first is None:
                continue
            view = RestartView(capture, state, domain, lines, first, end)
            own = dict(expect, denials={str(domain): expect["denials"].get(
                str(domain), [])})
            mine = [line for line in denies if DENY.fullmatch(line.text) and
                    int(DENY.fullmatch(line.text).group(2)) == domain and
                    first.number < line.number and
                    (end is None or line.number < end.number)]
            found, parsed = denial_findings(
                view, view, own, mine, {}, [domain] if domain in prefix and
                number == len(domain_runs) else ())
            findings += [f"G{domain} run {number}: {finding}"
                         for finding in found]
            log.setdefault(domain, []).extend(parsed.get(domain, []))
        facts[f"denials_g{domain}"] = str(len(log.get(domain, [])))
    return findings, log


def restart_last(runs, denies, mgmts):
    """(lines, entered, denials, requests) by VS domain: each restarted VS
    domain's last run, its lines, its entry (its DOMAIN_RESTARTED's
    entered=), its DENY lines, and its MGMT requests, which its shutdown's
    totals are of."""
    last = {}
    for domain, domain_runs in (runs or {}).items():
        start, lines = domain_runs[-1]
        match = RESTARTED.fullmatch(start.text) if start else None
        if match:
            last[domain] = (len(lines), int(match.group(
                RESTARTED_FIELDS.index("entered") + 1), 16), sum(
                    1 for line in denies if line.number > start.number and
                    DENY.fullmatch(line.text) and
                    int(DENY.fullmatch(line.text).group(2)) == domain),
                restart_requests(mgmts, domain, len(domain_runs)))
    return last


def restart_requests(mgmts, domain, run):
    """The MGMT lines of DOMAIN's requests in its run RUN."""
    return sum(1 for match in (RESTART_MGMT.fullmatch(line.text)
                               for line in mgmts)
               if match and (int(match.group(2)), int(match.group(3))) ==
               (domain, run))


def restart_transitions(capture, expect, runs):
    """M18-3c (4.4; appendix B): each VS domain's DOMAIN_PAUSED,
    DOMAIN_RESUMED, and DOMAIN_TERMINATED lines, run by run: each of its
    form, its VS domain's hart, by another VS domain; in a run, a pause
    only while it runs, a resume only while it is paused, with the pause's
    exits (its hart took none while parked) and no earlier ticks, a
    termination at most once and last, with the pause's exits if paused;
    and none of its guest's lines while it is paused or after its
    termination, in the run (a run's last line is before its next run's
    DOMAIN_RESTARTED). The findings."""
    findings = []
    bindings = expect["domains"]
    for line in capture.monitor:
        prefix = next((head for head in RESTART_TRANSITIONS
                       if line.text.startswith(head)), None)
        match = RESTART_TRANSITIONS[prefix].fullmatch(line.text) \
            if prefix else None
        if prefix and (not match or int(match.group(2)) not in runs or
                       int(match.group(1)) != bindings[int(match.group(2))][
                           "hart"] or int(match.group(3)) not in runs or
                       match.group(3) == match.group(2)):
            findings.append(f"line {line.number}: {line.text[:60]!r} is not "
                            f"of its form, its VS domain's hart, by another")
    for domain, domain_runs in sorted(runs.items()):
        bounds = [start for start, _ in domain_runs[1:]] + [None]
        for number, ((start, lines), end) in enumerate(zip(domain_runs,
                                                           bounds), 1):
            where, state, paused, done = f"G{domain} run {number}", \
                "running", None, None
            for line in capture.monitor:
                prefix = next((head for head in RESTART_TRANSITIONS
                               if line.text.startswith(head)), None)
                match = RESTART_TRANSITIONS[prefix].fullmatch(line.text) \
                    if prefix else None
                if not match or int(match.group(2)) != domain or \
                        (start and line.number < start.number) or \
                        (end and line.number > end.number):
                    continue
                kind = prefix.split()[1]
                exits, ticks = int(match.group(4)), int(match.group(
                    match.re.groups), 16)
                if state == "terminated" or (kind == "DOMAIN_PAUSED") != (
                        state == "running") and kind != "DOMAIN_TERMINATED":
                    findings.append(f"line {line.number}: {where}'s {kind} "
                                    f"while it is {state}")
                elif paused and exits != paused[0]:
                    findings.append(f"line {line.number}: {where}'s {kind} "
                                    f"exits={exits} after DOMAIN_PAUSED "
                                    f"exits={paused[0]}: its hart took an "
                                    f"exit while parked")
                elif paused and ticks < paused[1]:
                    findings.append(f"line {line.number}: {where}'s {kind} "
                                    f"ticks={ticks:#x} before its "
                                    f"DOMAIN_PAUSED's ticks={paused[1]:#x}")
                if kind != "DOMAIN_PAUSED" and paused:
                    findings += [f"line {guest.number}: {where}'s line while "
                                 f"it is paused" for guest in lines
                                 if held.number < guest.number < line.number]
                if kind == "DOMAIN_PAUSED":
                    state, paused, held = "paused", (exits, ticks), line
                elif kind == "DOMAIN_RESUMED":
                    state, paused = "running", None
                else:
                    state, paused, done = "terminated", None, line
            if state == "paused" and paused:
                findings += [f"line {guest.number}: {where}'s line while it "
                             f"is paused" for guest in lines
                             if guest.number > held.number]
            if done:
                findings += [f"line {guest.number}: {where}'s line after its "
                             f"DOMAIN_TERMINATED" for guest in lines
                             if guest.number > done.number]
    return findings


class RestartView:
    """One run of one VS domain, as the rules for a boot read a capture and
    a walk: its lines alone, the run's entry line in place of its
    BE_MVP:10, and its end (the next run's DOMAIN_RESTARTED, or its
    shutdown) in place of its first :12."""

    def __init__(self, capture, state, domain, lines, first, end):
        self.domains = [lines if index == domain else []
                        for index in range(len(capture.domains))]
        self.matched = dict(state.matched)
        self.matched[("BE_MVP:10", domain)] = first
        self.sequence = [(("BE_MVP:12", domain), end)] if end else []


# M18-3f (5.3, row 16): a restart test row's capture findings that it
# admits by name, each on the own lines of the hart that its hook hooks
# (restart_test.hooked) alone: hook-exits, a VS-domain hart's BE_MVP:12
# whose exits miss exactly its hook's requests, which no exit made;
# hook-mgmt and hook-notice, hart 0's audit lines (a request's line whose
# bits hold the request's and more, a NOTICE that no DOMAIN_RESTARTED
# named).
HOOK_ADMITS = ("hook-exits", "hook-mgmt", "hook-notice")


def hook_admits(expect, name, hart, facts, finding):
    """Whether EXPECT's restart test row admits its capture finding NAME,
    FINDING, on a line of HART: the row names it, and HART is the one that
    its hook hooks; never another hart's line, nor a row that hooks none.
    An admitted finding is noted in FACTS' admitted."""
    mark = expect.get("restart_test", {})
    if name not in mark.get("capture", []) or mark.get("hooked") != hart:
        return False
    facts["admitted"] = " | ".join(filter(None, (
        facts.get("admitted"), f"{name}: {finding}")))
    return True


def hook_findings(expect, facts):
    """Each hook-* capture finding that a restart test row names, admitted
    at least once (hook_admits()), as launch-register is found."""
    admitted = facts.get("admitted", "")
    return [f"the row's capture finding {name} is not in the capture"
            for name in expect.get("restart_test", {}).get("capture", [])
            if name in HOOK_ADMITS and f"{name}: " not in admitted]


def exits_findings(expect, domain, hart, exits, total, names, facts):
    """VS domain DOMAIN's BE_MVP:12 EXITS as the sum of NAMES, TOTAL, or a
    finding; M18-3f (5.3, row 16): a restart test row's hook-exits admits
    it on its hooked VS-domain hart's own line alone (HART), short of
    exactly that VS domain's hook requests (its expectation's management
    rows that its hook made), which no exit made."""
    finding = (f"G{domain}'s BE_MVP:12: exits={exits} is not "
               f"{' + '.join(names)} = {total}")
    hooked = sum(1 for row in expect.get("mgmt", {}).get(str(domain), [])
                 if row.get("hook"))
    return [] if exits == total or hooked and total - exits == hooked and \
        hook_admits(expect, "hook-exits", hart, facts, finding) else [finding]


def bits_lie(row, text):
    """Whether TEXT is ROW's request line but for its bits, which hold the
    row's and more: a hooked hart 0's delivery (M18-3f, h-c-bound)."""
    match = re.search(r" bits=(0x[0-9a-f]+) ", text)
    if "bits" not in row or not match:
        return False
    bits = int(match.group(1), 16)
    return bits != row["bits"] and bits & row["bits"] == row["bits"] and \
        re.fullmatch(row["line"]["regex"], text.replace(
            match.group(0), f" bits={row['bits']:#x} ", 1)) is not None


def restart_findings(capture, state, expect, mgmts, restarts, runs, facts):
    """restart's MGMT lines against the expectation's, each in appendix
    B's form, in each requester's order; each DOMAIN_RESTARTED right after
    the MGMT line of its request, its new run the next, its sha256 the VS
    domain's launch register (a restart moves no register), its notices
    none, and its totals the run that ended (lines, exits, the stamps in
    order, and the counters, srst 0 and refused the run's own); each later
    run's TICK_PROBE after its DOMAIN_RESTARTED, held to the first run's
    rules (ping_findings()): its times sent <= received <= answered, and
    spv=0 only where received= lies inside a management wait of its hart in
    that run; no BE_MVP:RUN in a run that passes. A test row that names the capture finding launch-register
    (restart_test.capture; planning/mvp-m18-design.md, 5.3, row 19's
    control) has it found, at least once, and no finding of its run."""
    findings, named = [], 0
    admitted = "launch-register" in expect.get("restart_test", {}).get(
        "capture", [])
    per_run = expect.get("restart_test", {}).get("refused")
    launch = {int(match.group(1)): match.group(3) for match in (
        LAUNCH_LINE.fullmatch(line.text) for line in capture.monitor)
        if match}
    order = {line.number: index for index, line in
             enumerate(capture.monitor)}
    restarted = {line.number: line for line in restarts
                 if RESTARTED.fullmatch(line.text)}
    findings += [f"line {line.number}: malformed DOMAIN_RESTARTED line "
                 f"{line.text[:80]!r}" for line in restarts
                 if line.text.startswith(RESTARTED_PREFIX) and
                 line.number not in restarted]
    findings += [f"line {line.number}: malformed BE_MVP:RUN line "
                 f"{line.text[:80]!r}" for line in restarts
                 if line.text.startswith(RUN_PREFIX) and
                 not RUN_RECORD.fullmatch(line.text)]
    paired = set()
    asked = {}
    for line in mgmts:
        match = RESTART_MGMT.fullmatch(line.text)
        if not match:
            findings.append(f"line {line.number}: malformed BE_MVP:MGMT line "
                            f"{line.text[:80]!r}")
            continue
        requester = int(match.group(2))
        asked.setdefault(requester, []).append(line)
        if match.group(11) != "restarted":
            continue
        following = capture.monitor[order[line.number] + 1] \
            if order[line.number] + 1 < len(capture.monitor) else None
        ended = RESTARTED.fullmatch(following.text) if following else None
        if not ended or following.number not in restarted:
            findings.append(f"line {line.number}: no DOMAIN_RESTARTED "
                            f"follows its restarted request")
            continue
        paired.add(following.number)
        if (ended.group(2), ended.group(3), ended.group(4)) != (
                match.group(7), match.group(8), match.group(2)):
            findings.append(f"line {following.number}: DOMAIN_RESTARTED "
                            f"names domain={ended.group(2)} run="
                            f"{ended.group(3)} by={ended.group(4)}, not its "
                            f"request's target, target_run, and requester")
    for domain, rows in sorted(expect["mgmt"].items()):
        lines = asked.get(int(domain), [])
        if len(lines) != len(rows):
            findings.append(f"G{domain}: {len(lines)} BE_MVP:MGMT lines, "
                            f"{len(rows)} expected requests")
        for line, row in zip(lines, rows):
            if not re.fullmatch(row["line"]["regex"], line.text):
                finding = (f"line {line.number}: {line.text[:70]!r} is "
                           f"not {row['line']['template'][:70]!r}")
                if not (bits_lie(row, line.text) and hook_admits(
                        expect, "hook-mgmt", 0, facts, f"line {line.number}"
                        f": its bits " + re.search(
                            r" bits=(0x[0-9a-f]+) ", line.text).group(1) +
                        f", where the request's are {row['bits']:#x}")):
                    findings.append(finding)
    findings += [f"G{domain}: BE_MVP:MGMT lines, where the expectation "
                 f"names no request" for domain in asked
                 if str(domain) not in expect["mgmt"]]
    restartable = {row["domain"] for row in expect["restart"]["restartable"]}
    prefix = expect["outcome"].get("prefix_domains", [])
    for domain, domain_runs in runs.items():
        binding = expect["domains"][domain]
        first = state.matched.get(("BE_MVP:10", domain))
        ticks = re.search(rf" ticks=({HEX})$", first.text) if first else None
        before = int(ticks.group(1), 16) if ticks else 0
        probes = [line for line in restarts if line.text.startswith(
            "BE_MVP:11 ") and f" domain={domain} " in line.text]
        starts = [start for start, _ in domain_runs[1:]]
        if starts and domain not in restartable:
            findings.append(f"G{domain}: restarted, but not restartable")
        # A failure's prefix VS domain's last run may end before its own.
        if len(probes) != len(starts) and not (
                domain in prefix and starts and
                len(probes) == len(starts) - 1):
            findings.append(f"G{domain}: {len(probes)} TICK_PROBE lines "
                            f"after its first run's, for {len(starts)} "
                            f"restarts")
        control = [entry["regex"] for entry in expect.get(
            "domain_control_lines", {}).get(str(domain), [])
            if entry["template"].startswith("BE_MVP:11 ")]
        for number, ((start, _), probe) in enumerate(zip(domain_runs[1:],
                                                         probes), 2):
            end = domain_runs[number][0] if number < len(domain_runs) \
                else None
            if probe.number < start.number or \
                    (end is not None and probe.number > end.number) or \
                    not all(re.fullmatch(regex, probe.text)
                            for regex in control):
                findings.append(f"line {probe.number}: run {number}'s "
                                f"TICK_PROBE is not of its run")
            findings += later_probe_findings(probe, number, mgmts)
        for number, ((start, _), (_, lines)) in enumerate(
                zip(domain_runs[1:], domain_runs), 2):
            match = RESTARTED.fullmatch(start.text)
            values = dict(zip(RESTARTED_FIELDS, match.groups()))
            where = f"line {start.number}: G{domain}'s DOMAIN_RESTARTED"
            if start.number not in paired:
                findings.append(f"{where} follows no restarted request")
            counts = {name: int(values[name]) for name in RESTARTED_COUNTS}
            stamps = [int(values[name], 16) for name in
                      ("entered",) + RESTARTED_STEPS + ("ticks",)]
            if int(values["hart"]) != binding["hart"] or \
                    int(values["run"]) != number:
                findings.append(f"{where}: hart={values['hart']} run="
                                f"{values['run']}, not hart "
                                f"{binding['hart']}'s run {number}")
            if values["sha256"] != launch.get(domain) and admitted:
                named += 1
            elif values["sha256"] != launch.get(domain):
                findings.append(f"{where}: sha256={values['sha256'][:16]}... "
                                f"is not its launch register")
            # M18-3d: notices= and dropped= are restart_notices()'s; the
            # run's take= at least the calls of FID 5 that it printed
            # (a take that the handler logs just before the run's end may
            # never be printed).
            takes = sum(1 for line in lines
                        if any(form.match(line.text)
                               for form in RESTART_TAKES))
            if counts["take"] < takes:
                findings.append(f"{where}: take={counts['take']} is below "
                                f"the {takes} takes that run {number - 1} "
                                f"printed")
            if counts["lines"] != len(lines):
                findings.append(f"{where}: lines={counts['lines']} is not "
                                f"the {len(lines)} lines of run "
                                f"{number - 1}")
            denials = sum(1 for line in lines if line.text.startswith(
                "MVPINIT 08 DENIED "))
            names = expect.get("exit_sum", ["sbi", "ipi"])
            total = sum(denials if name == "denials" else counts[name]
                        for name in names)
            if counts["exits"] != total:
                findings.append(f"{where}: exits={counts['exits']} is not "
                                f"{' + '.join(names)} = {total}")
            # The counters of the run that ended, each by its rule for
            # every run of the VS domain, but two. srst is 0: by the
            # self-reboot's table (planning/mvp-m18-design.md, 4.4), a
            # call that count_call() (src/mvp-sbi.c) counts as srst stops
            # its VS domain (row 1), which no request restarts (row 10),
            # or fails the boot (rows 2, 6, and 7); a reboot that restarts
            # (rows 3 and 4) is counted as mgmt. refused is the run's own:
            # a test row's script gives each run's (restart_test.refused,
            # check-restart.py's); restart's own runs, one for every run.
            rules = dict(expect["counters"], srst={"exact": 0})
            if per_run is not None:
                listed = per_run.get(str(domain), [])
                rules["refused"] = listed[number - 2] \
                    if number - 2 < len(listed) else {}
            for name, rule in sorted(rules.items()):
                if name in counts:
                    finding = domain_counter(name, rule, domain,
                                             counts[name], where)
                    if finding:
                        findings.append(finding)
            taken = stamps[1]
            if not before < taken <= stamps[2] <= stamps[3] <= \
                    stamps[4] <= stamps[0] <= stamps[5]:
                findings.append(f"{where}: its stamps are not in order after "
                                f"run {number - 1}'s entry")
            if int(values["ring_peak"], 16) > RING_PEAK_BUDGET:
                findings.append(f"{where}: ring_peak={values['ring_peak']} "
                                f"is above half the ring")
            before = stamps[0]
        # M18-3d: the last run's shutdown, its take= as each restart's.
        shut = state.matched.get(("BE_MVP:12", domain))
        totals = RESTART_SHUTDOWN.fullmatch(shut.text) if shut else None
        if totals:
            take = int(dict(zip(("hart", "domain") + COUNTERS + ("take",),
                                totals.groups()))["take"])
            takes = sum(1 for line in domain_runs[-1][1]
                        if any(form.match(line.text)
                               for form in RESTART_TAKES))
            if take < takes:
                findings.append(f"line {shut.number}: G{domain}'s "
                                f"DOMAIN_SHUTDOWN take={take} is below the "
                                f"{takes} takes that its last run printed")
    # M18-3f (5.3, row 16): a run that hart 0 failed for a record of
    # another run, its outcome's BE_MVP:RUN line, the line right before its
    # FAIL, the log's lines aside (hart 0 prints its registers between).
    held = expect["outcome"].get("run_line")
    own = [line for line in capture.monitor
           if not LOG.is_log_line(line.text)]
    failing = next((index for index, line in enumerate(own)
                    if line.text.startswith(FAIL_PREFIX)), 0)
    before = own[failing - 1] if failing else None
    declared = before.number if before is not None and \
        before.text == held else None
    findings += [f"line {line.number}: a BE_MVP:RUN line in a run that "
                 f"passes" for line in restarts
                 if line.text.startswith(RUN_PREFIX) and
                 line.number != declared]
    if held is not None and declared is None:
        findings.append(f"the outcome's {held!r} is not the line before "
                        f"its FAIL line")
    findings += [f"line {number}: DOMAIN_RESTARTED of no run" for number
                 in restarted if not any(start is not None and
                                         start.number == number
                                         for domain_runs in runs.values()
                                         for start, _ in domain_runs)]
    if admitted and not named:
        findings.append("the row's capture finding launch-register is not "
                        "in the capture")
    findings += restart_transitions(capture, expect, runs)
    failed = next((line.number for line in capture.monitor
                   if line.text.startswith(FAIL_PREFIX)), None)
    noticed, paired = restart_notices(state, expect, restarts, runs, failed,
                                      facts)
    findings += noticed
    facts["restarts"] = str(len(restarted))
    facts["notices"] = str(paired)
    return findings


def restart_records(mgmts, restarts):
    """M18-3d: hart 0's records for MGMTS and RESTARTS beyond one for each
    line: one more for each notify answered with success (its request's
    record, and its receiver's NOTIFIED, which the answer's MGMT line
    prints), and one fewer for each notice dropped at its receiver's
    shutdown (its NOTICE line is the shutdown's record's)."""
    answered = sum(1 for match in (RESTART_MGMT.fullmatch(line.text)
                                   for line in mgmts)
                   if match and match.group(5) == "notify" and
                   match.group(10) == "0")
    dropped = sum(1 for match in (NOTICE.fullmatch(line.text)
                                  for line in restarts)
                  if match and match.group(7) == "not-delivered")
    return answered - dropped


def restart_bindings(expect):
    """M18-3d: the expectation's notification bindings (restart.bindings,
    appendix B), [(from, to, bits, restart)]."""
    return [(int(row["from"]), int(row["to"]), int(row["bits"], 16),
             int(row["restart"], 16))
            for row in expect["restart"].get("bindings", [])]


def restart_notices(state, expect, restarts, runs, failed=None,
                    facts=None):
    """M18-3d (planning/mvp-m18-design.md, 4.7; appendix B): each
    DOMAIN_RESTARTED's notices= and dropped=, and each BE_MVP:NOTICE line.
    A restart names, each once and in order, only receivers of a binding
    from its VS domain with a restart bit; each named receiver is paired
    with one later NOTICE of that sender and that new run, its bits the
    binding's restart bit, its hart the receiver's, its run the
    receiver's at the NOTICE (the notice involves its receiver until its
    receipt, so no restart of the receiver comes between); every NOTICE
    is so paired; a pending one comes before its receiver's last :12, a
    not-delivered one after its receiver's DOMAIN_SHUTDOWN; a named
    receiver without a NOTICE is admitted only where the run's failure,
    its first BE_MVP:FAIL line (line FAILED), comes after the restart,
    and no DOMAIN_SHUTDOWN of the receiver comes between them (4.7: a
    receiver that fails before its receipt never answers it, and a
    failure ends every VS domain's run, so hart 0 writes no line of it;
    but hart 0 writes not-delivered at the receiver's shutdown, so the
    line is due there). dropped= holds only bits that the bindings to its
    VS domain name (each sender's bits and restart bit). Which receivers
    a restart names is the judge's (check-restart.py): the receiver must
    be running or paused and involved in nothing. (findings, the notices
    paired)."""
    findings, notices, paired = [], [], set()
    bindings = restart_bindings(expect)
    harts = {index: binding["hart"]
             for index, binding in enumerate(expect["domains"])}
    for line in restarts:
        if not line.text.startswith(NOTICE_PREFIX):
            continue
        match = NOTICE.fullmatch(line.text)
        if match:
            notices.append((line, match))
        else:
            findings.append(f"line {line.number}: malformed BE_MVP:NOTICE "
                            f"line {line.text[:80]!r}")
    for domain, domain_runs in sorted(runs.items()):
        receivers = {to: restart for source, to, _, restart in bindings
                     if source == domain and restart}
        allowed = 0
        for source, to, bits, restart in bindings:
            if to == domain:
                allowed |= bits | restart
        for number, (start, _) in enumerate(domain_runs[1:], 2):
            values = dict(zip(RESTARTED_FIELDS,
                              RESTARTED.fullmatch(start.text).groups()))
            where = f"line {start.number}: G{domain}'s DOMAIN_RESTARTED"
            named = [] if values["notices"] == "none" else [
                int(name[1:]) for name in values["notices"].split(",")]
            if named != sorted(set(named)) or \
                    not set(named) <= set(receivers):
                findings.append(f"{where}: notices={values['notices']} is "
                                f"not, each once and in order, receivers "
                                f"of its bindings with a restart bit")
            if int(values["dropped"], 16) & ~allowed:
                findings.append(f"{where}: dropped={values['dropped']} "
                                f"holds bits that no binding to G{domain} "
                                f"names")
            for receiver in named:
                if receiver not in receivers:
                    continue
                found = next((pair for pair in notices
                              if pair[0].number > start.number and
                              pair[0].number not in paired and
                              (int(pair[1].group(2)), int(pair[1].group(4)),
                               int(pair[1].group(5))) ==
                              (receiver, domain, number)), None)
                if found is None:
                    shut = state.matched.get(("BE_MVP:12", receiver))
                    if failed is None or failed < start.number or (
                            shut is not None and
                            start.number < shut.number < failed and
                            RESTART_SHUTDOWN.fullmatch(shut.text)):
                        findings.append(f"{where}: names g{receiver}, and "
                                        f"no NOTICE of its run {number} "
                                        f"follows")
                    continue
                line, notice = found
                paired.add(line.number)
                at = f"line {line.number}: G{receiver}'s NOTICE"
                run = 1 + sum(1 for begun, _ in runs.get(receiver,
                                                          [])[1:]
                              if begun.number < line.number)
                if int(notice.group(1)) != harts.get(receiver) or \
                        int(notice.group(3)) != run:
                    findings.append(f"{at}: hart={notice.group(1)} run="
                                    f"{notice.group(3)}, not hart "
                                    f"{harts.get(receiver)}'s run {run}")
                if int(notice.group(6), 16) != receivers[receiver]:
                    findings.append(f"{at}: bits={notice.group(6)} is not "
                                    f"the binding's restart bit "
                                    f"{receivers[receiver]:#x}")
                shut = state.matched.get(("BE_MVP:12", receiver))
                if notice.group(7) == "pending" and shut and \
                        shut.number < line.number:
                    findings.append(f"{at}: pending after its receiver's "
                                    f"end")
                if notice.group(7) == "not-delivered" and not (
                        shut and shut.number < line.number and
                        RESTART_SHUTDOWN.fullmatch(shut.text)):
                    findings.append(f"{at}: not-delivered, but not after "
                                    f"its receiver's DOMAIN_SHUTDOWN")
    # M18-3f (5.3, row 16): one that no DOMAIN_RESTARTED named, in a row
    # that names hook-notice, hart 0 hooked (hook_admits()).
    findings += [finding for finding in (
        f"line {line.number}: a NOTICE that no DOMAIN_RESTARTED named"
        for line, _ in notices if line.number not in paired)
                 if not hook_admits(expect, "hook-notice", 0, {}
                                    if facts is None else facts, finding)]
    return findings, len(paired)


def evaluate(data, expect, mode="direct", pins=None, report=None,
             **options):
    """(verdict, record) for one capture against one expectation; REPORT,
    the authority report's bytes, which a v2 expectation requires, and
    options["measured"], the measured domain's kernel and DTB as built
    (their bytes), which a v3 one's measurement requires."""
    pins = pins or read_pins()
    prefixes = [domain["prefix"] for domain in expect["domains"]]
    console = expect.get("console_input")
    boundary = expect.get("boundary")
    whole = data.decode("utf-8", "replace") if isinstance(data, bytes) \
        else data
    # M16's test rows: the mark's form, or the one finding that refuses the
    # expectation; the run judged under the admitted end that it shows.
    mark, wrong = test_mark(expect)
    # A restart test row of two ends, judged as a test row's mark
    # is, under the end that its console shows.
    twofold, wrong = (None, wrong) if wrong else restart_outcomes(expect)
    # Item 191's test rows: the mark's form.
    wrong = wrong or mgmt_mark(expect)
    if wrong:
        return "FAIL", {
            "result": "FAIL", "boot_marker": "FAIL", "terminal": "none",
            "findings": [wrong], "stops": [], "probe_values": {},
            "fields": {"mode": mode, "image": expect["image"]},
            "costs": {}, "markers": [], "lines": {}}
    entry, ended = test_entry(mark or twofold, whole) if mark or twofold \
        else (None, None)
    if mark or twofold:
        expect = judged_under(expect, entry)
    text, recorded = record_block(
        whole, boundary, [hart["hartid"] for hart in
                          options["card_board"]["harts"]]
        if mode == "card" else None)
    capture = Capture(text, prefixes, {
        int(domain): texts for domain, texts in expect.get(
            "forged", {}).items()}, bool(console or "forged" in expect))
    findings, facts = [], {"mode": mode, "image": expect["image"]}
    if ended:
        findings.append(ended)
    if capture.cut:
        capture.findings.append("the capture ends mid-line")
    if capture.first is None:
        findings.append("no marker line")
    chain = len(findings)
    boot_hart, kexec_fdt = boot_facts(capture, mode, options, findings,
                                      facts)
    findings += recorded + boundary_loader_findings(capture, boundary,
                                                    boot_hart, facts)
    if mode == "card":
        judged = len(findings)
        facts["card"]["boundary"] = card_boundary(whole, expect, options,
                                                  findings)
        # The board's, the card's, or the chain's findings: every one
        # that the card's rules, U-Boot's load, and the records add.
        facts["card"]["board"] = findings[chain:]
        # Where no record follows the monitor's last line, the boundary's
        # judgement that no hart committed says that absence again.
        facts["card"]["absent"] = []
        if NO_RECORD in recorded:
            facts["card"]["absent"] = [NO_RECORD] + [
                finding for finding in findings[judged:]
                if NO_COMMIT.fullmatch(finding)]
    outcome = expect["outcome"]
    rule, stream = shim_findings(capture.monitor, expect, boot_hart,
                                 kexec_fdt, findings, facts)
    # M9's log lines leave hart 0's order, and their templates the walk's:
    # tests/log_module.py's judge() holds their places (log_judgement()).
    logged = "log" in expect
    walked = LOG.without_log(expect) if logged else expect
    plan = Plan(walked, any(line.text.startswith("BE_R3:")
                            for line in stream))
    logs = [line for line in stream if LOG.is_log_line(line.text)] \
        if logged else []
    # A v2 expectation's DENY lines leave hart 0's order: each is judged
    # against its domain's chain and its guest's report; a v3 one's MGMT
    # lines too, each against its guest's call.
    denies = [line for line in stream if line.text.startswith(DENY_PREFIX)] \
        if "denials" in expect or "protocol" in expect else []
    # M16: remap's :21 lines leave it too, as its DENY lines do; both are
    # judged against its protocol (remap_findings()).
    remaps = [line for line in stream if line.text.startswith(REMAP_PREFIX)]\
        if "protocol" in expect else []
    mgmts = [line for line in stream if line.text.startswith(MGMT_PREFIX)] \
        if "mgmt" in expect else []
    # M18-3b: restart's DOMAIN_RESTARTED and BE_MVP:RUN lines, and each
    # VS domain's TICK_PROBE after its first run's, leave it too; they are
    # judged run by run (restart_findings()).
    restarts = restart_lines(stream) if "restart" in expect else []
    # M7-4's input lines: an image with console input has :15, :16 FOCUS
    # none, and :18 in hart 0's order, and each :16 focus and :17 drop
    # line outside it, judged against the session; any other image, none.
    inputs = [line for line in stream if key_of(line.text)[0] in INPUT_TAGS]
    armed = next((line for line in inputs if line.text == FOCUS_NONE), None)
    events = [line for line in inputs if line is not armed and
              line.text.startswith(("BE_MVP:16 ", "BE_MVP:17 "))] \
        if console else inputs
    if not console:
        findings += [f"line {line.number}: {line.text[:40]!r}, an input "
                     f"line, where the image declares no console input"
                     for line in events]
    # probe-console-input's lines of received bytes leave it too.
    received = [line for line in stream if PROBE_BYTES_LINE.match(line.text)]\
        if any(entry["template"].startswith(PROBE_INPUT_TAG) for entry in
               expect.get("probe_lines", ())) else []
    stream = [line for line in stream
              if line not in denies + mgmts + events + received + logs +
              remaps + restarts]
    runs = restart_runs(capture, restarts) if "restart" in expect else None
    findings += guest_id_findings(capture)
    stops, values, state, unmet = [], {}, None, []
    log_record, declared, exported = None, [], None
    refused = refusal(capture, expect, plan, stream, rule, boot_hart) \
        if "probe" in outcome or outcome.get("after") != "none" else None
    if refused == [] and not capture.findings and not findings:
        verdict = "REFUSED"
    else:
        if refused is not None:
            findings.append(f"the boot hart {rule} is a domain hart, but the "
                            f"run is no declared refusal: {refused[:2]}")
        if "fail" in outcome:
            state = failure_findings(capture, walked, plan, stream,
                                     findings)
        else:
            state = walk(stream, plan)
            findings += state.findings
            if not state.broken and not state.complete():
                findings.append(f"the sequence stops before "
                                f"{state.heads()[0]['template'][:70]!r}")
            findings += cross_findings(state, capture, expect)
        firmware = state.matched.get(("BE_MVP:02", None))
        started = firmware_findings(firmware, rule, "shim_line" in outcome,
                                    findings, facts, boundary is not None) \
            if firmware else None
        findings += monitor_value_findings(state, pins)
        found, waited = ping_findings(state, expect, mgmts)
        findings += found
        parsed = None
        if "report" in expect:
            found, parsed = report_findings(expect, report)
            findings += found
            if parsed is not None and "pages" not in expect:
                findings += boot_report_findings(state, parsed)
        findings += absent_findings(capture, outcome)
        # A test row's run budget, as a v3 failure's (required_findings()).
        if (mark or twofold) and "run_budget_ticks" in outcome:
            findings += required_findings(capture, outcome)
        # beryllium-cheri: a CHERI variant's faulting domain's last lines.
        findings += cheri_findings(capture, outcome, pins, expect)
        log, requests = {}, {}
        # A v3 failure whose domains ran (no-grant-check) has its denials,
        # a prefix of the declared ones for each of PREFIX.
        prefix = outcome.get("prefix_domains", [])
        if "denials" in expect and (outcome.get("pass") or prefix):
            found, log = restart_denial_findings(
                capture, state, expect, denies, facts, runs) \
                if runs is not None else denial_findings(
                    capture, state, expect, denies, facts, prefix)
            findings += found
            # A shell's channel is its session's (console_findings());
            # restart's pages are its judge's (tests/check-restart.py).
            if outcome.get("pass") and "requests" not in expect and \
                    "units" not in expect and not console and runs is None:
                findings += channel_findings(capture, expect)
        elif "protocol" in expect:
            named = {}
            findings += remap_findings(capture, state, expect, remaps,
                                       denies, facts, named)
            # Each capture finding that a test row names is found, and is
            # no finding of its run (the design's 4.11).
            for item in (mark or {}).get("capture", []):
                key = (item["rule"], item["change"], item["step"])
                if key in named:
                    findings.remove(named[key])
                else:
                    findings.append(f"the row's capture finding {key[0]} at "
                                    f"change {key[1]} step {key[2]} is not "
                                    f"in the capture")
        else:
            findings += [f"line {line.number}: a DENY line, where the image "
                         f"declares no denial" for line in denies]
        if runs is not None:
            findings += restart_findings(capture, state, expect, mgmts,
                                         restarts, runs, facts)
        elif "mgmt" in expect:
            found, requests = anchor_findings(capture, state, expect, parsed,
                                              options.get("measured"), mgmts,
                                              facts)
            findings += found
        if console and outcome.get("pass"):
            findings += console_findings(data, capture, state, expect,
                                         events, options, facts)
        if "forged" in expect:
            findings += forged_findings(capture, expect)
        if logged:
            found, declared, log_record, exported = log_judgement(
                capture, expect, parsed, options)
            findings += found
        # M16: a test row's guests, and any unmet guest (the design's 4.10
        # and 4.11), are remap_guest_findings()'s.
        unmet = remap_unmet(expect, capture) if "protocol" in expect else []
        if outcome.get("pass"):
            budget = budget_of(state, LAYOUT["RUN_BUDGET"])
            last = restart_last(runs, denies, mgmts)
            shutdowns = shutdown_findings(state, capture, expect, budget,
                                          findings, facts,
                                          deny_counts(denies),
                                          len(mgmts) + len(restarts) +
                                          restart_records(mgmts, restarts)
                                          if "restart" in expect else
                                          len(mgmts) + len(restarts), last)
            # The run's nonce in place of a shell's <nonce>, when known.
            nonce = options.get("nonce")
            own = dict(expect, domain_placeholders=dict(
                expect.get("domain_placeholders") or {},
                **{"<nonce>": re.escape(nonce)})) if console and nonce and \
                NONCE_FORM.fullmatch(nonce) else expect
            for domain, lines in enumerate(capture.domains):
                if runs is not None:
                    findings += restart_guest_findings(
                        domain, runs[domain], own, pins,
                        outcome.get("time_above_zero"))
                    continue
                findings += remap_guest_findings(
                    domain, lines, expect, pins, "whole", unmet) \
                    if mark or domain in unmet else domain_findings(
                        domain, lines, own, pins,
                        outcome.get("time_above_zero"))
            count = alternations(capture.order)
            facts["alternations"] = str(count)
            floor = expect["concurrency"]["alternations"]
            if count < floor:
                findings.append(f"{count} alternations between the domains' "
                                f"lines, fewer than K = {floor} (Q5)")
            facts["costs"] = costs(state, shutdowns, log, requests, waited)
        elif prefix:
            # The server may answer what the requester asked before its
            # end; request_findings judges each answer.
            server = expect.get("requests", {}).get("server")
            for domain, lines in enumerate(capture.domains):
                if runs is not None:
                    findings += restart_guest_findings(
                        domain, runs[domain], expect, pins, False,
                        domain in prefix)
                    continue
                findings += remap_guest_findings(
                    domain, lines, expect, pins,
                    "prefix" if domain in prefix else "whole", unmet) \
                    if mark or domain in unmet else domain_findings(
                        domain, lines, expect, pins, False, domain in prefix,
                        [r"MVPINIT 09 RESPONSE n=[0-9]+ digest=[0-9a-f]{64}"]
                        if domain == server else ())
        elif mark:
            for domain, lines in enumerate(capture.domains):
                findings += remap_guest_findings(domain, lines, expect, pins,
                                                 "none", unmet)
        elif "probe" in outcome:
            if any(capture.domains):
                findings.append("a domain line in a probe capture")
            findings += input_probe_findings(state, received, mode)
            stops, values = probe_stops(state, started)
        findings += hook_findings(expect, facts)
        findings = capture.findings + findings
        verdict = "FAIL" if findings else "STOP" if stops else \
            "UNMET" if unmet else "PASS"
    if verdict == "REFUSED":
        findings = []
        if boundary is not None:
            verdict, findings = "FAIL", [
                "a boundary-on run is no refusal: its tree restricts the "
                "cold boot to hart 0"]
    card = facts.pop("card", None)
    if card is not None:
        # The firmware's own failure lines say first why the boot stopped.
        findings = [item for item in card["failures"] if item in findings] + \
            [item for item in findings if item not in card["failures"]]
    last = capture.monitor[-1].text if capture.monitor else ""
    terminal = "fail-marker" if any(
        line.text.startswith((FAIL_PREFIX, "BE_K3_B3: FAIL",
                              "BE_MVP_SHIM: FAIL"))
        for line in capture.monitor) else "shutdown-requested" \
        if last.startswith("BE_MVP:14 ") else "none"
    out = {
        "result": verdict, "boot_marker": "PASS" if verdict == "PASS"
        else "FAIL", "terminal": terminal, "findings": findings,
        "stops": stops, "probe_values": values,
        "fields": {key: value for key, value in facts.items()
                   if key != "costs"},
        "costs": facts.get("costs", {}),
        "markers": [line.text for line in capture.monitor],
        "lines": {f"g{domain}": len(lines)
                  for domain, lines in enumerate(capture.domains)},
    }
    # M16's: its unmet guests, where one is (the design's 4.10).
    if unmet:
        out["unmet"] = ",".join(f"g{domain}" for domain in unmet)
    # M9's: the log's record, the self-report findings the run declares
    # (self-report-flip's one), and the export main() writes (--log-json).
    if logged and verdict != "REFUSED":
        out.update(log=log_record, log_declared=declared,
                   log_export=exported)
    # The card mode's (M11-B): its stops, each tagged finding's, and
    # the sitting's for any other finding; the earliest stage's that the
    # boot did not reach first (card_facts()), then the others by number.
    if card is not None:
        tagged = dict(card["tagged"])
        named = {tagged.get(finding, CARD_SITTINGS[card["sitting"]])
                 for finding in findings}
        out.update(observed=card["observed"], card={
            "sitting": card["sitting"], "facts": card["facts"],
            "banner": card["banner"], "notes": card["notes"],
            "boundary": card["boundary"],
            "stops": sorted(named, key=lambda stop: (
                stop != card["first"], int(stop[1:]))),
            "board": [finding for finding in findings
                      if finding in card["board"]],
            "absent": [finding for finding in findings
                       if finding in card["absent"]]})
    return verdict, out


def log_judgement(capture, expect, report, options):
    """M9's log (planning/mvp-m9-plan.md, D-4; tests/log_module.py's
    judge()): (findings, the self-report findings the run declares, the
    record, the export). The reference is --reference (of several, the
    one of the run's class: chosen_reference()), or the build's
    references/TOOLCHAIN/IMAGE.json; the boot image --image, or the
    build's for the image (log_module.default_paths()); the canonical
    inputs the scenario file, the policy tool's core identity, the grants,
    and the report's identities (log_module.scenario_inputs()). The
    self-test gives its own (reference_data, log_inputs), or its internal
    retained_era flag for a pinned saved-capture set."""
    findings, toolchain = [], options.get("toolchain")
    retained = bool(options.get("retained_era"))
    root = pathlib.Path(options.get("build_root") or DEFAULT_BUILD)
    reference_path = boot_path = None
    if toolchain:
        reference_path, boot_path = LOG.default_paths(root, toolchain,
                                                      expect)
    data, reference = options.get("reference_data"), None
    # M16: a test row whose ends are of two run classes has a reference
    # for each; the one of the run's class is taken.
    given = options.get("reference") or []
    path = given[0] if len(given) == 1 else None if given else \
        reference_path
    if len(given) > 1 and data is None:
        path, found = chosen_reference(given, expect["log"]["run"])
        findings += found
    if data is None and path is not None:
        try:
            data = pathlib.Path(path).read_bytes()
        except OSError as error:
            findings.append(f"log: the reference cannot be read: {error}")
    if data is not None:
        try:
            reference = LOG.Reference(data)
        except LOG.Refused as error:
            findings.append(f"log: the reference is refused: {error}")
    inputs = None if retained else options.get("log_inputs")
    if not retained and inputs is None:
        boot = options.get("image_data")
        if boot is None and boot_path is not None and boot_path.is_file():
            boot = boot_path.read_bytes()
        try:
            inputs = LOG.scenario_inputs(expect, report, boot, root, LAYOUT)
        except (LOG.Refused, OSError, KeyError, TypeError,
                ValueError) as error:
            findings.append(f"log: the canonical inputs cannot be read: "
                            f"{error}")
            inputs = LOG.Inputs(boot=boot)
    if retained and options.get("reference_data") is None:
        findings.append("log: retained-era mode needs its pinned reference")
    found, declared, record, exported = LOG.judge(
        capture.monitor, expect, reference, inputs, toolchain, retained)
    return findings + found, declared, record, exported


# ---------------------------------------------------------------- fixtures
# Fedora's shutdown before a kexec (B7's capture checker's noise lines).
FEDORA_NOISE = (
    "\x1b[0;1;39m         Stopping\x1b[0m session-3.scope - Session 3 of "
    "User fedora...",
    "[  OK  ] Finished systemd-kexec.service - Reboot via kexec.",
    "[ 4207.902114] systemd-shutdown[1]: Rebooting with kexec.",
)
BOARD_IMAGE_BYTES = 0x223000
# The first COM260 scenario run (GCC, 20261025T022152Z), CRs removed: it
# stopped the board campaign on the alternation floor alone (stop
# condition 6), hart 0's drain then taking each ring to empty in turn
# (Plan revision M0-C). The checker must go on rejecting it for that.
BOARD_STOP6 = "k3-two-guests-gcc-stop6-alternations"
BOARD_STOP6_FDT = 0x108400000
BOARD_STOP6_FINDINGS = ["5 alternations between the domains' lines, fewer "
                        "than K = 8 (Q5)"]
# The guest pins M0's twelve fixtures were captured with (guest/pins.txt at
# the M0 result, b2669725, verbatim): their BE_MVP:04 and :06 carry M0's
# kernel, which M1's fragment and init then changed (planning/mvp-m1-plan.md,
# Guest software); and M1's five, M1's (guest/pins.txt at the M1 result,
# ff84533c, verbatim), whose kernel M2's module option, roles, and module
# then changed (planning/mvp-m2-plan.md, Guest software). Every other
# fixture was captured with the current pins; QEMU's uboot fixture (below)
# holds the markers of M0's hart-6 capture, so M0's pins.
M0_PINS = FIXTURES / "m0-guest-pins.txt"
M0_PINS_SHA256 = \
    "094df1904a1fc6f746d41230137748dd72be08e7e71ec5b4db2b69cc516ca0c8"
BOARD_UBOOT = "board-uboot-two-guests-gcc"
QEMU_UBOOT = "qemu-uboot-two-guests-clang-hart6"
M0_FIXTURES = ("qemu-two-guests-gcc", "qemu-two-guests-clang-hart6",
               "qemu-shim-rule-gcc", "qemu-ring-full-gcc",
               "qemu-ring-full-clang", "qemu-rdcycle-clang",
               "qemu-payload-gcc", "qemu-plic-gcc-refused",
               "qemu-probe-platform-gcc", "qemu-probe-vmid-distinct-gcc",
               "qemu-probe-vmid-shared-gcc", BOARD_STOP6, QEMU_UBOOT)
M1_PINS = FIXTURES / "m1-guest-pins.txt"
M1_PINS_SHA256 = \
    "229146c1f0a8838c65ae23e35a024320edc16e747835b82dd209d061d0da8702"
# And M2's (guest/pins.txt at the M2 result, 18d552bc, verbatim; the same
# bytes through M7-3): the kernel M2's, M5's, and M6's fixtures were
# captured with, which M7-2's userland then changed (planning/
# mvp-m7-plan.md, D-9). Their measured kernel is not retained, so an anchor
# fixture among them is measured as its pinned expectation records it
# (PINNED_MEASUREMENT), the generator's value over the build outputs of its
# time.
M2_PINS = FIXTURES / "m2-guest-pins.txt"
M2_PINS_SHA256 = \
    "d1be8ad50ab02bde3b7696be369aa40554db76421d9196b1d3dd4dee02751366"
# And M7's (guest/pins.txt at 4e0daa11, verbatim; the guest M7-2's
# userland made, unchanged until item 130): the guest every capture
# from M7 to item 130 was made with, M7's, M7-4's, and M9's fixtures
# among them, with the session file of the same time that item 130
# changed (scenarios/two-guests/sessions/shell.json at 4e0daa11,
# verbatim, whose /bin count it raised; te-poc's and anchor's sessions
# are unchanged). Their measured kernel is not retained, so an anchor
# capture among them without a log is measured as its pinned
# expectation records it (PINNED_MEASUREMENT).
M7_PINS = FIXTURES / "m7-guest-pins.txt"
M7_PINS_SHA256 = \
    "1244fe7c86e8e8d3d11006b45927ab495cfe148e659b1a7e185684b4fc4132a7"
M7_SESSIONS = {"two-guests": FIXTURES / "m7-guest" / "two-guests-shell.json"}
M7_SESSIONS_SHA256 = {
    "two-guests":
    "06ccc1f53a0eed19d3f4c28eb62ef213bc5cb1926cef8459c30f1df132cd4f63"}
PINNED_MEASUREMENT = "pinned"
# The first te-poc captures, from M1-4's init that made its denied
# accesses as pid 1, which stopped the work package (stop condition 6,
# Plan revision M1-A): Linux printed "unhandled signal" for each handled
# fault. The checker must go on rejecting it for that alone.
PID1_STOP6 = "qemu-te-poc-gcc-stop6-pid1"
# The first M1 board campaign's no-inject run (GCC, 20261027T094024Z), CRs
# removed, which stopped the campaign (stop condition 6, Plan revision
# M1-B): both domain harts' 2^24-tick waits for hart 0's ACK ran out while
# hart 0's drain was bound by the console, so each printed its own FAIL and
# DETAIL lines among hart 0's guest lines, and a domain hart's SRST ended
# the run before hart 0 took either FAIL record. The checker must go on
# rejecting it for exactly these findings: the first FAIL without its
# DETAIL, the second FAIL and both DETAIL lines, and the guest lines after
# the first FAIL.
BOARD_NO_INJECT = "k3-no-inject-gcc-stop6-fallback"
BOARD_NO_INJECT_FDT = 0x108400000
BOARD_NO_INJECT_FINDINGS = [
    "line 315: G0 line after the failure",
    "line 312: G1 line after the failure",
    "class guest-page-fault needs a BE_MVP:DETAIL line",
    "line 313: 'BE_MVP:FAIL guest-page-fault' after the failure",
    "line 314: 'BE_MVP:DETAIL domain=0 hart=1 cause=0x15 pc=0x112bc "
    "tval=0x3' after the failure",
    "line 316: 'BE_MVP:DETAIL domain=1 hart=2 cause=0x17 pc=0x112c8 "
    "tval=0x3' after the failure",
]
M1_FIXTURES = ("qemu-te-poc-gcc", "qemu-reader-write-gcc",
               "qemu-no-inject-gcc", PID1_STOP6, BOARD_NO_INJECT)
# M2's (planning/mvp-m2-plan.md, "Scenarios and the harness"): anchor's
# QEMU captures, from tests/run-qemu.sh, each with the current pins: the
# scenario's, and its four runtime negatives', each failing as declared.
ANCHOR_FIXTURES = {"anchor": "qemu-anchor-gcc",
                   "secret-shared": "qemu-secret-shared-gcc",
                   "response-writable": "qemu-response-writable-gcc",
                   "wrong-measurement": "qemu-wrong-measurement-gcc",
                   "no-grant-check": "qemu-no-grant-check-gcc"}
# The first M2 board campaign's first anchor run (GCC, 20261028T023339Z),
# CRs removed, which stopped the campaign (stop condition 6, Plan revision
# M2-A): the protected domain made its first management call 0xa5f3d ticks
# (28.3 ms at 24 MHz) after the barrier and waited 0x149e641 ticks (900.8
# ms) in HS for hart 0's answer, hart 0 draining both guests' boot lines at
# 115200 baud, while hart 0 sent that domain's PING when it took its first
# console line, at 0x23598b ticks (96.5 ms); hart 2 served the PING in the
# wait, and its PONG showed spv=0. Every other rule held. Under Plan
# revision M2-A.1 it passes, with the probe among its costs (and the counts
# the board's check recorded); moved out of that wait, or without that
# request's line, it fails. BOARD_PING_WAIT_SPAN is that wait, [ticks,
# ticks + service].
BOARD_PING_WAIT = "k3-anchor-gcc-m2a-ping-in-wait"
BOARD_PING_WAIT_FDT = 0x108400000
BOARD_PING_WAIT_SPAN = (0xa5f3d, 0xa5f3d + 0x149e641)
BOARD_PING_WAIT_COSTS = {"g0_ping_to_receipt_ticks": 81,
                         "g1_ping_to_receipt_ticks": 54,
                         "g1_ping_in_mgmt_wait": 1, "g1_ping_mgmt_seq": 1}
BOARD_PING_WAIT_COUNTS = {"exits_g0": "248", "exits_g1": "132",
                          "denials_g0": "4", "denials_g1": "1",
                          "mgmt_g0": "13", "mgmt_g1": "2", "records": "174"}
# The board's own captures, judged as the board recorded them (through
# Linux's kexec), never re-hosted behind B7's handoff.
BOARD_CAPTURES = (BOARD_STOP6, BOARD_NO_INJECT, BOARD_PING_WAIT)
# M6's (planning/mvp-m6-plan.md, D-3): QEMU captures of the MVP core
# profile's images, from tests/run-qemu.sh, with the current pins, each
# showing the MVP's prelude, BE_MVP:00 BOOT_VALIDATED and CONFIG_SEALED:
# one per board image kind of the board-tool dry run (GCC's, k3-like but
# te-poc's on rva23; each boot on hart 0, as a board's is, but anchor's
# variants', as M2's were), and the scenario's refused boot (Clang's, on
# rva23, from hart 2).
M6_FIXTURES = {
    "two-guests": "qemu-two-guests-gcc-m6",
    "payload": "qemu-payload-gcc-m6",
    "probe-platform": "qemu-probe-platform-gcc-m6",
    "probe-vmid-distinct": "qemu-probe-vmid-distinct-gcc-m6",
    "probe-vmid-shared": "qemu-probe-vmid-shared-gcc-m6",
    "refused": "qemu-rva23-clang-m6-refused",
    "te-poc": "qemu-te-poc-gcc-m6",
    "reader-write": "qemu-reader-write-gcc-m6",
    "no-inject": "qemu-no-inject-gcc-m6",
    "anchor": "qemu-anchor-gcc-m6",
    "wrong-measurement": "qemu-wrong-measurement-gcc-m6",
    "no-grant-check": "qemu-no-grant-check-gcc-m6"}
# The te-poc and anchor expectations and authority reports M1's and M2's
# fixtures are judged with: tools/gen-scenario.py's at 366c8af4, verbatim
# (SCENARIO/expect/*.json and SCENARIO/authority-report.json). M6 removed
# the scenarios' kexec FDT object (planning/mvp-m6-plan.md, Q3), which
# changed their configuration identities and anchor's measurement; every
# other fixture is judged against the current expectations.
PRE_M6 = FIXTURES / "pre-m6"
PRE_M6_SHA256 = \
    "3bfcfc5cfb9573b008c974e5b776257ab8d3a5f74e588246e24a91b184f42cd9"
# M7's (planning/mvp-m7-plan.md, D-10): QEMU captures of the images with
# SBI implementation version 5 (6 with the management extension), from
# tests/run-qemu.sh, with the current pins: one per kind of M6's, each made
# as M6's was (GCC's, k3-like but te-poc's on rva23; each boot on hart 0
# but wrong-measurement's, and the refused one Clang's on rva23 from a
# domain hart); and M7-5's probe-console-input (D-12), GCC's on k3-like
# from hart 0, with nothing typed.
# M11-7: the image a current refusal's stand-in is rendered for. Only an
# image without the boundary can be refused (a boundary-on run boots on
# hart 0), so it is two-guests' off copy (D-12), which the rows without a
# physical boundary run.
REFUSED_IMAGE = "two-guests-off"
M7_FIXTURES = {
    "two-guests": "qemu-two-guests-gcc-m7",
    "payload": "qemu-payload-gcc-m7",
    "probe-platform": "qemu-probe-platform-gcc-m7",
    "probe-vmid-distinct": "qemu-probe-vmid-distinct-gcc-m7",
    "probe-vmid-shared": "qemu-probe-vmid-shared-gcc-m7",
    "probe-console-input": "qemu-probe-console-input-gcc-m7",
    "refused": "qemu-rva23-clang-m7-refused",
    "te-poc": "qemu-te-poc-gcc-m7",
    "reader-write": "qemu-reader-write-gcc-m7",
    "no-inject": "qemu-no-inject-gcc-m7",
    "anchor": "qemu-anchor-gcc-m7",
    "wrong-measurement": "qemu-wrong-measurement-gcc-m7",
    "no-grant-check": "qemu-no-grant-check-gcc-m7"}
# Every scenario's expectations (and te-poc's and anchor's authority
# reports) M0's, M5's, and M6's fixtures are judged with:
# tools/gen-scenario.py's at ae3e9537, verbatim (SCENARIO/expect/*.json and
# SCENARIO/authority-report.json). M7 raised the SBI implementation version
# each guest's kernel line names (planning/mvp-m7-plan.md, D-10) from 3 to
# 5 and, with the management extension, from 4 to 6; M1's and M2's
# fixtures keep PRE_M6's, and M7's are judged against the current ones.
# M7-4's fixtures (planning/mvp-m7-plan.md, D-4 and D-11), QEMU runs of
# the merged tree with the current pins, each judged against the current
# expectations: the hostile guest's capture (tests/run-qemu.sh), and each
# console variant's typed session (tests/session-typist.py, a hart-0 boot)
# with its keys (NAME.typed.txt) and nonce (NAME.nonce.txt), and the
# scenario's session file it was typed from.
HOSTILE_FIXTURE = "qemu-hostile-gcc-m7"
SESSION_FIXTURES = {"two-guests-shell": "qemu-two-guests-shell-gcc-m7",
                    "te-poc-shell": "qemu-te-poc-shell-gcc-m7",
                    "anchor-shell": "qemu-anchor-shell-gcc-m7"}
M74_FIXTURES = (HOSTILE_FIXTURE,) + tuple(SESSION_FIXTURES.values())
PRE_M7 = FIXTURES / "pre-m7"
PRE_M7_SHA256 = \
    "ee4c0618af087a32047339a38a42f222f4e1b906f7976cf1cd07b888fea0efeb"
# M9's (planning/mvp-m9-plan.md, D-2 to D-4): M7's set made again from
# tests/run-qemu.sh and tests/session-typist.py on M9-3's images, each
# capture carrying its image's measurement log, and self-report-flip's
# beside them; each judged against the pinned pre-M11 era set. Synthetic
# stand-ins rendered from the current references keep recomputation
# coverage. M7's and M7-4's fixtures keep
# the expectations of their time: every scenario's and te-poc's and
# anchor's authority reports at ca48456f, verbatim (PRE_M9), before M9
# added the log and dropped the report's measurement.
M9_FIXTURES = {
    "two-guests": "qemu-two-guests-gcc-m9",
    "payload": "qemu-payload-gcc-m9",
    "probe-platform": "qemu-probe-platform-gcc-m9",
    "probe-vmid-distinct": "qemu-probe-vmid-distinct-gcc-m9",
    "probe-vmid-shared": "qemu-probe-vmid-shared-gcc-m9",
    "probe-console-input": "qemu-probe-console-input-gcc-m9",
    "refused": "qemu-rva23-clang-m9-refused",
    "te-poc": "qemu-te-poc-gcc-m9",
    "reader-write": "qemu-reader-write-gcc-m9",
    "no-inject": "qemu-no-inject-gcc-m9",
    "anchor": "qemu-anchor-gcc-m9",
    "wrong-measurement": "qemu-wrong-measurement-gcc-m9",
    "no-grant-check": "qemu-no-grant-check-gcc-m9",
    "hostile": "qemu-hostile-gcc-m9",
    "self-report-flip": "qemu-self-report-flip-gcc-m9"}
M9_SESSION_FIXTURES = {"two-guests-shell": "qemu-two-guests-shell-gcc-m9",
                       "te-poc-shell": "qemu-te-poc-shell-gcc-m9",
                       "anchor-shell": "qemu-anchor-shell-gcc-m9"}
# Item 130's one fresh capture: two-guests' shell session with the
# guest that has /proc (tests/session-typist.py run, its one attempt, CRs
# removed; its keys and nonce beside it). That session's judged line is the
# guest's own answer to `ls /bin | wc -l`, which no stand-in rewrites, so
# its current stand-in is made from this capture; te-poc's and anchor's
# sessions print no count and keep M9's.
PROC_SESSION_FIXTURES = {"two-guests-shell": "qemu-two-guests-shell-gcc-proc"}
CURRENT_SESSION_FIXTURES = dict(M9_SESSION_FIXTURES, **PROC_SESSION_FIXTURES)
# Fresh captures of current boundary-on images, already in that form, made
# under the firmware base, which reports SBI 3.0 as the QEMU suite's runs
# do (tests/run-qemu.sh); M9's captures ran under v1.6, which reports 2.0.
# M15-3d: io-service's run (tests/run-qemu.sh's io-service-k3-like, GCC),
# such a capture, judged where the build made io-service's expectation.
IO_SERVICE_FIXTURE = "qemu-io-service-gcc-m15"
# M16: remap's run (tests/run-qemu.sh's remap-k3-like, GCC), such a
# capture, judged where the build made remap's expectation.
REMAP_FIXTURE = "qemu-remap-gcc-m16"
# M18-3b: restart's run (tests/run-qemu.sh's restart-k3-like, GCC), such a
# capture, judged where the build made restart's expectation; since M18-3c
# its run of 5.2's chain (runs 1 to 3: VS domain 1 paused, resumed, and
# terminated by VS domain 0, restarted by it, then by its own reboots).
RESTART_FIXTURE = "qemu-restart-gcc-m18"
BOUNDARY_ON_CAPTURES = frozenset(PROC_SESSION_FIXTURES.values()) | {
    IO_SERVICE_FIXTURE, REMAP_FIXTURE, RESTART_FIXTURE}
FRESH_SBI_VERSION = "3.0"
PRE_M9 = FIXTURES / "pre-m9"
PRE_M9_SHA256 = \
    "19d0cbd43424333e363a53cac52bf443a419e100a4086adb6adf4a7faec9586f"
PRE_M11 = FIXTURES / "pre-m11"
PRE_M11_SHA256 = \
    "dd6e8c1072d1c65466858ff6e29c3854af3f2532eb302c5644d551e2c21a388a"
# The uboot form's U-Boot lines (uboot_lines), a fixed template until the
# characterization (M5-6a) and the rehearsal (M5-3) record a boot from the
# Beryllium partition: the board's after B6's U-Boot run
# (bringup/k3-b6/results/20261008-com260-uboot/20261008T113140Z: its
# excerpt's lines, and its check.txt's banner and watchdog lines), with
# B3's env_k3.txt lines (bringup/k3-b3/results/20261006-com260/
# 20261006T193201Z) and be_ld's load and md5sum line (this BSP's crc32
# prints nothing) where loady's YMODEM lines were; QEMU's after B3's QEMU
# run of the pinned upstream v2022.10 (bringup/k3-b3/README.md: 8 GiB, the
# control device tree in place at 0xff73a250), with its crc32 line (it has
# no md5sum) and QEMU's OpenSBI handing U-Boot its kernel address. Each
# device tree's blob A, start F, and last byte E.
UBOOT_BOARD_FDT = (0x2fbe8aa50, 0x2fbd6b000, 0x2fbd7d2ef)
UBOOT_QEMU_FDT = (0xff73a250, 0xff73a250, 0xff73edd1)
UBOOT_QEMU_ENTRY = 0x80200000
# The uboot fixtures' sources and images: release candidate 1's first
# COM260 run (GCC two-guests, the current guest pins; its excerpt Linux's
# kexec handoff and then the run, CRs removed), with its board image (RC1's
# image_sha256=80ac8e33, as these sources build it), and M0's QEMU run from
# hart 6, with the Clang two-guests QEMU-only image these sources build;
# each image's size, CRC-32, and MD5.
RC1_RUN = MVP_DIR / "results" / "20261029-com260-rc" / "20261029T171402Z" / \
    "handoff-excerpt.log"
RC1_RUN_SHA256 = \
    "97589fb8a3e11c3a1d880805538086d94f8052d2dcb445617b45679e817d5257"
UBOOT_FIXTURES = {
    BOARD_UBOOT: (RC1_RUN, False, 0x277000, 0x043fe676,
                  "c3f201e9319ea88b8035b61231c701ec"),
    QEMU_UBOOT: ("qemu-two-guests-clang-hart6", True, 0x277000, 0xde60ac10,
                 "9c454eb9a7455a5cf18bee3fdc96b836")}
# The board fixture's facts, as U-Boot's lines give them.
BOARD_UBOOT_FACTS = {
    "launcher_mode": "uboot", "load_bytes": "2584576",
    "load_digest_kind": "md5",
    "load_digest": "c3f201e9319ea88b8035b61231c701ec",
    "moving_from": "0x140000000",
    "moving_to": "0x108000000", "moving_end": "0x108277000",
    "fdt_blob": "0x2fbe8aa50", "fdt_loaded": "0x2fbd6b000",
    "fdt_end": "0x2fbd7d2ef", "fdt_in_place": "false",
    "spl_banner": "U-Boot SPL 2022.10 (May 21 2026 - 07:43:32 +0000)",
    "uboot_banner": "U-Boot 2022.10 (May 21 2026 - 07:43:32 +0000), "
                    "Build: jenkins-BSP-build-bsp-deb-395",
    "uboot_watchdog": "WDT:   Started watchdog@d4014000 with servicing "
                      "(60s timeout)"}


def m0_pins():
    """M0's guest pins, as M0's fixtures were captured with them."""
    if hashlib.sha256(M0_PINS.read_bytes()).hexdigest() != M0_PINS_SHA256:
        raise ValueError(f"{M0_PINS} is not M0's guest pins")
    return read_pins(M0_PINS)


def m1_pins():
    """M1's guest pins, as M1's fixtures were captured with them."""
    if hashlib.sha256(M1_PINS.read_bytes()).hexdigest() != M1_PINS_SHA256:
        raise ValueError(f"{M1_PINS} is not M1's guest pins")
    return read_pins(M1_PINS)


def m2_pins():
    """M2's guest pins, as M2's, M5's, and M6's fixtures were captured with
    them."""
    if hashlib.sha256(M2_PINS.read_bytes()).hexdigest() != M2_PINS_SHA256:
        raise ValueError(f"{M2_PINS} is not M2's guest pins")
    return read_pins(M2_PINS)


def m7_pins():
    """M7's guest pins, as M7's, M7-4's, and M9's fixtures were captured
    with them."""
    if hashlib.sha256(M7_PINS.read_bytes()).hexdigest() != M7_PINS_SHA256:
        raise ValueError(f"{M7_PINS} is not M7's guest pins")
    return read_pins(M7_PINS)


def m7_sessions():
    """The session files M7's guest was typed with, where its scenario's
    own has changed since."""
    for scenario, path in M7_SESSIONS.items():
        if hashlib.sha256(path.read_bytes()).hexdigest() != \
                M7_SESSIONS_SHA256[scenario]:
            raise ValueError(f"{path} is not M7's {scenario} session file")
    return M7_SESSIONS


def m2_fixture(name):
    """Whether the fixture NAME was captured with M2's guest pins."""
    return name in ANCHOR_FIXTURES.values() or name in M6_FIXTURES.values() \
        or name in (BOARD_PING_WAIT, BOARD_UBOOT)


def pre_m6():
    """({image: expectation}, {SHA-256: report}) of PRE_M6, which must be
    the files pinned: each file's SHA-256 and path, as sha256sum lists
    them, hash to PRE_M6_SHA256."""
    listing = "".join(
        f"{hashlib.sha256(path.read_bytes()).hexdigest()}  "
        f"{path.relative_to(PRE_M6)}\n"
        for path in sorted(PRE_M6.rglob("*.json")))
    if hashlib.sha256(listing.encode()).hexdigest() != PRE_M6_SHA256:
        raise ValueError(f"{PRE_M6} is not the expectations at 366c8af4")
    expects, reports = {}, {}
    for scenario in ("te-poc", "anchor"):
        expects.update(load_expects(PRE_M6 / scenario / "expect"))
        data = (PRE_M6 / scenario / "authority-report.json").read_bytes()
        reports[hashlib.sha256(data).hexdigest()] = data
    return expects, reports


def pre_m7():
    """({image: expectation}, {SHA-256: report}) of PRE_M7, which must be
    the files pinned: each file's SHA-256 and path, as sha256sum lists
    them, hash to PRE_M7_SHA256."""
    listing = "".join(
        f"{hashlib.sha256(path.read_bytes()).hexdigest()}  "
        f"{path.relative_to(PRE_M7)}\n"
        for path in sorted(PRE_M7.rglob("*.json")))
    if hashlib.sha256(listing.encode()).hexdigest() != PRE_M7_SHA256:
        raise ValueError(f"{PRE_M7} is not the expectations at ae3e9537")
    expects, reports = {}, {}
    for scenario in ("two-guests", "te-poc", "anchor"):
        expects.update(load_expects(PRE_M7 / scenario / "expect"))
        if scenario == "two-guests":
            continue
        data = (PRE_M7 / scenario / "authority-report.json").read_bytes()
        reports[hashlib.sha256(data).hexdigest()] = data
    return expects, reports


def pre_m9():
    """({image: expectation}, {SHA-256: report}) of PRE_M9, which must be
    the files pinned: each file's SHA-256 and path, as sha256sum lists
    them, hash to PRE_M9_SHA256."""
    listing = "".join(
        f"{hashlib.sha256(path.read_bytes()).hexdigest()}  "
        f"{path.relative_to(PRE_M9)}\n"
        for path in sorted(PRE_M9.rglob("*.json")))
    if hashlib.sha256(listing.encode()).hexdigest() != PRE_M9_SHA256:
        raise ValueError(f"{PRE_M9} is not the expectations at ca48456f")
    expects, reports = {}, {}
    for scenario in ("two-guests", "te-poc", "anchor"):
        expects.update(load_expects(PRE_M9 / scenario / "expect"))
        if scenario == "two-guests":
            continue
        data = (PRE_M9 / scenario / "authority-report.json").read_bytes()
        reports[hashlib.sha256(data).hexdigest()] = data
    return expects, reports


def pre_m11():
    """The lock-commit expectations, reports, and references for M9's
    retained captures, pinned as one set by its listing SHA-256."""
    listing = "".join(
        f"{hashlib.sha256(path.read_bytes()).hexdigest()}  "
        f"{path.relative_to(PRE_M11)}\n"
        for path in sorted(PRE_M11.rglob("*.json")))
    if hashlib.sha256(listing.encode()).hexdigest() != PRE_M11_SHA256:
        raise ValueError(f"{PRE_M11} is not the pinned pre-M11 era set")
    expects, reports = {}, {}
    for scenario in ("two-guests", "te-poc", "anchor"):
        expects.update(load_expects(PRE_M11 / scenario / "expect"))
        if scenario == "two-guests":
            continue
        data = (PRE_M11 / scenario / "authority-report.json").read_bytes()
        reports[hashlib.sha256(data).hexdigest()] = data
    references = {
        path.stem: path.read_bytes()
        for path in sorted((PRE_M11 / "references" / "gcc").glob("*.json"))
    }
    return expects, reports, references


def load_expects(directory):
    return {path.stem: json.loads(path.read_text(encoding="utf-8"))
            for path in sorted(pathlib.Path(directory).glob("*.json"))}


def fixture(name):
    return (FIXTURES / f"{name}.log").read_text(encoding="ascii")


def b7_handoff():
    """Fedora's kexec handoff as B7 recorded it on the COM260, pinned."""
    data = B7_HANDOFF.read_bytes()
    if hashlib.sha256(data).hexdigest() != B7_HANDOFF_SHA256:
        raise ValueError(f"{B7_HANDOFF} differs from B7's accepted record")
    return data.decode("ascii").split("\n")[:11]


def kexec_form(text, hart=0, image_bytes=BOARD_IMAGE_BYTES):
    """A direct-boot capture re-hosted behind B7's recorded handoff: the
    handoff's hart and FDT slot, the markers from the capture, CRLF."""
    fdt = STAGING + align_up(image_bytes, FDT_ALIGN)
    handoff = [line.replace("FDT image at 108200000", f"FDT image at {fdt:x}")
               .replace("from hart id 0", f"from hart id {hart:x}")
               for line in b7_handoff()]
    lines = text.split("\n")
    first = next(index for index, line in enumerate(lines)
                 if line.startswith((RULE_TAG, SHIM_TAG)))
    markers = [re.sub(r"(?<= fdt=0x)[0-9a-f]{16}", f"{fdt:016x}", line)
               if line.startswith(SHIM_TAG) else line
               for line in lines[first:]]
    return "\r\n".join(list(FEDORA_NOISE) + handoff + markers)


def rule_hart(text):
    """The boot hart a capture's start-rule line names, else 0 (the boot
    hart a kexec form of it must hand off from)."""
    match = re.search(r"^BE_MVP_SHIM: boot_hart=0x([0-9a-f]+) ", text, re.M)
    return int(match.group(1), 16) if match else 0


def digest_line(kind, size, digest):
    """U-Boot's line for KIND's (md5 or crc32) DIGEST of SIZE bytes from
    the load address."""
    return (f"{kind} for {UBOOT_LOAD:x} ... {UBOOT_LOAD + size - 1:x} ==> "
            f"{digest}")


def uboot_lines(size, crc, md5, qemu=False):
    """U-Boot's lines, the template, for its boot of an image of SIZE bytes,
    CRC-32 CRC, and MD5 MD5 through be_ld and be_go: the board's, whose
    be_ld prints md5sum's line, or QEMU's, whose prints crc32's."""
    blob, fdt, end = UBOOT_QEMU_FDT if qemu else UBOOT_BOARD_FDT
    boot = [f"{size} bytes read in " +
            ("2 ms (1.2 GiB/s)" if qemu else "33 ms (74.7 MiB/s)"),
            digest_line("crc32", size, f"{crc:08x}") if qemu else
            digest_line("md5", size, md5),
            f"Moving Image from 0x{UBOOT_LOAD:x} to 0x{STAGING:x}, "
            f"end={STAGING + size:x}",
            f"## Flattened Device Tree blob at {blob:x}",
            f"   Booting using the fdt blob at 0x{blob:x}",
            f"   Using Device Tree in place at {fdt:016x}, end {end:016x}"
            if qemu else
            f"   Loading Device Tree to {fdt:016x}, end {end:016x} ... OK"]
    if qemu:
        return ["", "", "U-Boot 2022.10 (Oct 03 2022 - 19:25:32 +0000)", "",
                "DRAM:  8 GiB",
                "Core:  25 devices, 12 uclasses, devicetree: board",
                "Flash: 32 MiB", "Loading Environment from nowhere... OK",
                "In:    serial@10000000", "Out:   serial@10000000",
                "Err:   serial@10000000", "Net:   No ethernet found.",
                "Hit any key to stop autoboot:  0", "=> boot"] + boot + \
            ["", "Starting kernel ...", ""]
    stamps = ("4.950", "4.983", "5.001", "5.008", "5.012", "5.018")
    return ["U-Boot SPL 2022.10 (May 21 2026 - 07:43:32 +0000)", "",
            "U-Boot 2022.10 (May 21 2026 - 07:43:32 +0000), Build: "
            "jenkins-BSP-build-bsp-deb-395", "",
            "WDT:   Started watchdog@d4014000 with servicing (60s timeout)",
            "[   1.928] 227 bytes read in 1 ms (221.7 KiB/s)",
            "[   1.933] ## Info: input data size = 228 = 0xE4",
            "[   1.937] load env_k3.txt from bootfs successful",
            "[   1.942] Autoboot in 3 seconds"] + \
        [f"[{stamp:>8}] {line}" for stamp, line in zip(stamps, boot)] + \
        ["fail to get alias node efuse_power", "[   5.229]",
         "Starting kernel ...", "",
         "[   5.229] Removing MTD device #0 (nor0) with use count 1"]


def uboot_form(text, size, crc, md5, qemu=False):
    """TEXT's markers behind U-Boot's lines (uboot_lines) for an image of
    SIZE bytes, CRC-32 CRC, and MD5 MD5, the SHIM line's fdt U-Boot's
    device tree: the board's, or, with QEMU, behind TEXT's own OpenSBI
    banner too; LF."""
    parts = [line.rstrip("\r") for line in text.split("\n")]
    first = next(index for index, line in enumerate(parts)
                 if line.startswith((RULE_TAG, SHIM_TAG)))
    fdt = (UBOOT_QEMU_FDT if qemu else UBOOT_BOARD_FDT)[1]
    head = [re.sub(r"^(Domain0 Next Address +: 0x)[0-9a-f]{16}$",
                   rf"\g<1>{UBOOT_QEMU_ENTRY:016x}", line)
            for line in parts[:first]] if qemu else []
    return "\n".join(head + uboot_lines(size, crc, md5, qemu) + [
        re.sub(r"(?<= fdt=0x)[0-9a-f]{16}", f"{fdt:016x}", line)
        if line.startswith(SHIM_TAG) else line for line in parts[first:]])


def hart_zero(text):
    """TEXT as a boot on hart 0, for a board form: no start-rule line, and
    BE_MVP:02 with the started hart STOPPED and started=none."""
    hart = rule_hart(text)
    return text if not hart else "\n".join(
        re.sub(rf"(?<=[=,]){hart}:0(?=[, ])", f"{hart}:1", line).replace(
            f"started={hart}", "started=none")
        if line.startswith("BE_MVP:02 ") else line
        for line in text.split("\n") if not line.startswith(RULE_TAG))


def uboot_fixture(name):
    """The uboot fixture NAME as uboot_form makes it from its source."""
    source, qemu, size, crc, md5 = UBOOT_FIXTURES[name]
    if qemu:
        return uboot_form(fixture(source), size, crc, md5, qemu)
    data = source.read_bytes()
    if hashlib.sha256(data).hexdigest() != RC1_RUN_SHA256:
        raise ValueError(f"{source} differs from release candidate 1's "
                         f"record")
    return uboot_form(data.decode("ascii"), size, crc, md5)


def uboot_options(name):
    """A uboot fixture's image values (its size and both digests, as
    --image gives them), and QEMU's SBI version."""
    _, qemu, size, crc, md5 = UBOOT_FIXTURES[name]
    return dict({"sbi_version": "2.0"} if qemu else {}, image_bytes=size,
                image_crc32=crc, image_md5=md5)


def current_log_standin(text, expect, root, paths=None, source=None):
    """TEXT with its whole measurement-log surface rendered for the
    current image from its reference, preserving only the retained run's
    ticks, the monitor's lines that carry the guest's bytes rendered from
    the build (guest_standin()), and in the boundary-on form where EXPECT
    declares it; PATHS, (reference, boot image), in place of the build's
    (default_paths()); SOURCE, the fixture's name. The result is a
    synthetic stand-in, never a captured log."""
    text = guest_standin(log_standin(text, expect, root, paths), expect, root)
    # A fresh capture of a current boundary-on image is already in that
    # form (BOUNDARY_ON_CAPTURES), so boundary_form() would add its lines
    # a second time; it keeps its own.
    if "boundary" not in expect or source in BOUNDARY_ON_CAPTURES:
        return text
    return boundary_form(text, expect)


def guest_standin(text, expect, root):
    """TEXT with the monitor's lines whose values come from the guest's
    bytes rendered from the build at ROOT, as the checker takes them: each
    BE_MVP:04 PAYLOAD_CHECKED's and BE_MVP:06 PAYLOAD_PLACED's
    kernel_bytes and image_size from the payload header the monitor is
    built with (gen/mvp-payload-layout.h), each BE_MVP:12
    DOMAIN_TERMINATED's sha256= (the domain's launch register) from
    EXPECT's template of that line, and each DOMAIN_RESTARTED's (M18) from
    its VS domain's LAUNCH line, as log_standin() rendered it. No line the
    guest printed is changed (item 130)."""
    header = (pathlib.Path(root) / "gen" / "mvp-payload-layout.h").read_text(
        encoding="utf-8")
    payload = {}
    for field, name in (("kernel_bytes", "KERNEL_BYTES"),
                        ("image_size", "KERNEL_IMAGE_SIZE")):
        found = re.findall(rf"^#define\s+BE_MVP_PAYLOAD_{name}\s+"
                           rf"BE_MVP_C\(({HEX})\)\s*$", header, re.M)
        if len(found) != 1:
            raise ValueError(f"the payload header has no one {name}")
        payload[field] = found[0]
    launch = {}

    def collect(node):
        if isinstance(node, dict):
            for value in node.values():
                collect(value)
        elif isinstance(node, list):
            for value in node:
                collect(value)
        elif isinstance(node, str):
            found = TERMINATED_DIGEST.fullmatch(node)
            if found:
                launch.setdefault(found.group(1), found.group(2))
    collect(expect)
    parts = lines(text)
    launched = {found.group(1): found.group(3) for found in (
        LAUNCH_LINE.fullmatch(line) for line in parts) if found}
    for index, line in enumerate(parts):
        if line.startswith(("BE_MVP:04 PAYLOAD_CHECKED ",
                            "BE_MVP:06 PAYLOAD_PLACED ")):
            for field, value in payload.items():
                line = re.sub(rf" {field}={HEX}(?= |$)", f" {field}={value}",
                              line)
        found = TERMINATED_DIGEST.fullmatch(line)
        if found and found.group(1) in launch:
            line = line.replace(f" sha256={found.group(2)} ",
                                f" sha256={launch[found.group(1)]} ")
        found = RESTARTED.fullmatch(line)
        if found and found.group(2) in launched:
            line = re.sub(r" sha256=[0-9a-f]{64} ",
                          f" sha256={launched[found.group(2)]} ", line)
        parts[index] = line
    return text_of(parts)


# A DOMAIN_TERMINATED line (or its template): its hart, domain, and
# terminator, and its digest.
TERMINATED_DIGEST = re.compile(
    r"(BE_MVP:12 DOMAIN_TERMINATED hart=[0-9]+ domain=[0-9]+ by=[0-9]+) "
    r"exits=\S+ sha256=([0-9a-f]{64}) ticks=\S+")


# M11-7: a stand-in's configuration digest, and the commit-record values
# of a hart it shows committed (shapes only: tests/check-boundary.py
# judges a run's values).
STANDIN_DIGEST = "5a" * 32
STANDIN_COMMITTED = ("menvcfg=0x8000000000000000 mseccfg=0x0000000000000000",
                     "pmpcfg=" + "00" * 16,
                     "pmpaddr0=" + ",".join(["0x" + "0" * 16] * 8),
                     "pmpaddr8=" + ",".join(["0x" + "0" * 16] * 8))


def boundary_form(text, expect):
    """TEXT, a passing current stand-in, in the boundary-on form of EXPECT
    (M11-7): BE_MVP:02 as its template gives it, each :08 without its
    status, the firmware's digest line in the banner where the tree holds
    a digest, and then M-mode's records after the monitor's last line."""
    boundary = expect["boundary"]
    template = next(entry["template"] for entry in expect["control_lines"]
                    if entry["template"].startswith("BE_MVP:02 "))
    parts = [template.replace("<Z>", STANDIN_DIGEST)
             if line.startswith("BE_MVP:02 ") else
             re.sub(r" status=-?[0-9]+ ", " ", line)
             if line.startswith("BE_MVP:08 HART_STARTED ") else line
             for line in lines(text.rstrip("\n"))]
    if boundary.get("record"):
        first = next(index for index, line in enumerate(parts)
                     if line.startswith(("Platform Name", RULE_TAG,
                                         SHIM_TAG)))
        parts.insert(first, f"Domain commit digest        : "
                            f"{STANDIN_DIGEST}")
        for hart in range(LAYOUT["HARTS"]):
            committed = boundary["harts"].get(str(hart)) == "confined"
            tag = f"Domain commit hart{hart}: "
            parts.append(f"{tag}committed={int(committed)} pmp_faults=0 "
                         f"blocked_calls=0 failed_calls=0")
            parts += [tag + line for line in STANDIN_COMMITTED] \
                if committed else []
    return text_of(parts) + "\n"


def boundary_expect(expect, control_hart):
    """EXPECT, a passing image's expectation, in its boundary-on form under a
    tree of step CONTROL_HART: boot, step 1, or confined, step 2, where hart
    0 too ends confined (M11-8). An expectation that declares the boundary
    keeps its declaration but for the step and hart 0's state; any other
    gets a synthetic boundary-on form (the image paired with itself), for
    the self-test and the mutations before any image is built on."""
    out = json.loads(json.dumps(expect))
    if "boundary" not in out:
        for entry in out["control_lines"]:
            if entry["template"].startswith("BE_MVP:02 "):
                entry["template"] = ("BE_MVP:02 FIRMWARE_PROBED hsm=1 ipi=1 "
                                     "boundary=1 status=1:1,2:1 started=none "
                                     "identity=<Z>")
                entry["regex"] = "^" + re.escape(entry["template"]).replace(
                    "<Z>", "[0-9a-f]{64}") + "$"
            elif entry["template"].startswith("BE_MVP:08 "):
                entry["template"] = entry["template"].replace(" status=0", "")
                entry["regex"] = entry["regex"].replace("\\ status=0", "")
        out["boundary"] = {"pair": out["image"], "record": True,
                           "harts": {"1": "confined", "2": "confined"}}
    out["boundary"]["control_hart"] = control_hart
    out["boundary"]["harts"]["0"] = control_hart
    return out


def log_standin(text, expect, root, paths=None):
    """current_log_standin()'s log surface: TEXT with every measurement-log
    line rendered from the current reference."""
    parts = lines(text)

    if tick_signalling(expect):
        for index, line_ in enumerate(parts):
            probe = IPI_PROBE.fullmatch(line_)
            if probe:
                parts[index] = line_.replace("IPI_PROBE", "TICK_PROBE", 1)
                continue
            shutdown = LEGACY_SHUTDOWN.fullmatch(line_)
            if shutdown:
                values = dict(zip(
                    LEGACY_COUNTERS,
                    (int(value) for value in shutdown.groups()[
                        2:2 + len(LEGACY_COUNTERS)])))
                values["exits"] -= values["ipi"]
                values["tick"] = max(1, values["ipi"])
                values["ipi"] = 0
                suffix = shutdown.groups()[2 + len(LEGACY_COUNTERS):]
                parts[index] = (
                    f"BE_MVP:12 DOMAIN_SHUTDOWN hart={shutdown.group(1)} "
                    f"domain={shutdown.group(2)} " +
                    " ".join(f"{name}={values[name]}" for name in COUNTERS) +
                    f" ring_peak={suffix[0]} entered={suffix[1]} "
                    f"ticks={suffix[2]}")
                continue
            complete = COMPLETE.fullmatch(line_)
            if complete:
                ticks = int(complete.group(6), 16)
                maximum = (ticks + TICK_PERIOD - 1) // TICK_PERIOD + 1
                wakes = min(int(complete.group(3)), maximum)
                parts[index] = re.sub(
                    rf"wakes={DEC}", f"wakes={max(1, wakes)}", line_,
                    count=1)

    # The retained captures predate M11-3's physical layout. Keep their
    # run-dependent fields, but take every layout-derived marker from the
    # current generated expectation just as the log surface comes from the
    # current reference.
    layout_prefixes = (
        "BE_MVP:00 CONFIG_SEALED ",
        "BE_MVP:01 SCENARIO ",
        "BE_MVP:03 GSTAGE_BUILT_REWALKED domain=0 ",
        "BE_MVP:03 GSTAGE_BUILT_REWALKED domain=1 ",
        "BE_MVP:03 CHANNEL_CHECKED channel=0 ",
        "BE_MVP:03 PAGE_CHECKED page=0 ",
        "BE_MVP:03 PAGE_CHECKED page=1 ",
        "BE_MVP:03 PAGE_CHECKED page=2 ",
        "BE_MVP:07 BLOCKS_PUBLISHED ",
        "BE_MVP:09 HART_READY hart=1 ",
        "BE_MVP:09 HART_READY hart=2 ",
    )
    templates = [entry["template"] for entry in expect["control_lines"]]
    for prefix in layout_prefixes:
        wanted = next((line_ for line_ in templates
                       if line_.startswith(prefix)), None)
        if wanted is None:
            continue
        for index, line_ in enumerate(parts):
            if not line_.startswith(prefix):
                continue
            if "<h>" in wanted:
                match = re.search(r" hedeleg=(0x[0-9a-f]+) ", line_)
                if match is None:
                    raise ValueError(f"{expect['image']}'s retained "
                                     f"{prefix.strip()} has no hedeleg")
                wanted = wanted.replace("<h>", match.group(1))
            parts[index] = wanted
            break

    if not any(line_.startswith("BE_MVP:19 LOG record seq=0 ")
               for line_ in parts):
        return text_of(parts)
    reference_path, boot_path = paths or LOG.default_paths(root, "gcc",
                                                           expect)
    reference = LOG.Reference(reference_path.read_bytes())
    rendered = LOG.expected_lines(reference, LOG.log_harts(expect))
    boot = boot_path.read_bytes()
    standin_records = [dict(record) for record in reference.records]
    for record in standin_records:
        if record["object"] in LOG.R2:
            offset = record["base"] - LOG.MONITOR_HPA + LOG.MONITOR_OFFSET
            record["digest"] = hashlib.sha256(
                boot[offset:offset + record["length"]]).hexdigest()
    standin_registers = LOG.replay(standin_records)

    launch_ticks = {}
    for line_ in parts:
        match = re.fullmatch(
            r"BE_MVP:06 LAUNCH domain=([0-9]+) .* ticks=(0x[0-9a-f]+)",
            line_)
        if match:
            launch_ticks[int(match.group(1))] = match.group(2)
    barrier = next((re.search(r" ticks=(0x[0-9a-f]+)$", line_).group(1)
                    for line_ in parts
                    if line_.startswith("BE_MVP:20 REGISTERS at=barrier ")),
                   None)

    def filled(line_):
        match = re.search(r" record seq=([0-9]+) ", line_)
        if match:
            record = standin_records[int(match.group(1))]
            line_ = line_.replace(" base=<Y> ",
                                  f" base={LOG.hex64(record['base'])} ", 1)
            line_ = line_.replace(" length=<Y> ",
                                  f" length={LOG.hex64(record['length'])} ",
                                  1)
            line_ = line_.replace(" digest=<Z>",
                                  f" digest={record['digest']}", 1)
        return line_.replace("r0=<Z>", f"r0={standin_registers[0]}")

    launches = {}
    for line_ in rendered["launch"]:
        domain = int(re.search(r"domain=([0-9]+)", line_).group(1))
        if domain not in launch_ticks:
            raise ValueError(
                f"{expect['image']}'s retained capture has no launch tick "
                f"for domain {domain}")
        launches[domain] = line_.replace("<T>", launch_ticks[domain])
    for index, line_ in enumerate(parts):
        match = re.match(r"BE_MVP:06 LAUNCH domain=([0-9]+) ", line_)
        if match and int(match.group(1)) in launches:
            parts[index] = launches[int(match.group(1))]

    starts = [index for index, line_ in enumerate(parts)
              if line_.startswith("BE_MVP:19 LOG header ")]
    if len(starts) != 1:
        raise ValueError(
            f"{expect['image']}'s retained capture has {len(starts)} "
            "measurement-log blocks, not one")
    start = starts[0]
    end = start
    while end < len(parts) and parts[end].startswith("BE_MVP:19 LOG "):
        end += 1
    parts[start:end] = [filled(line_) for line_ in rendered["block"]]

    for index, line_ in enumerate(parts):
        if line_.startswith("BE_MVP:20 REGISTERS at=barrier "):
            if barrier is None:
                raise ValueError(
                    f"{expect['image']}'s retained capture has no barrier "
                    "tick")
            parts[index] = filled(rendered["barrier"]).replace(
                "<U>", barrier)
        elif line_.startswith("BE_MVP:20 REGISTERS at=terminal "):
            parts[index] = filled(rendered["terminal"])
        elif rendered["detail"] and line_.startswith(
                "BE_MVP:DETAIL domain="):
            parts[index] = rendered["detail"]
    return text_of(parts)


def write_fixtures(directory, expects, pins, reports=None, measured=None,
                   images=None, root=DEFAULT_BUILD):
    """The board-tool dry run's synthetic stand-ins, one per board image
    kind, from M9's retained QEMU fixtures (two-guests' shell session from
    item 130's fresh capture) with the whole log surface and the
    monitor's lines that carry the guest's bytes rendered from the current
    build (current_log_standin()), each behind a handoff from its
    boot hart and judged with the current image's reference manifest and
    build inputs under ROOT: the scenario's, payload's, probe images', and a
    refused one; with te-poc's expectations (and its authority report
    among REPORTS), te-poc's passing capture and its two board variants',
    each failing as declared; and with anchor's (its report, and MEASURED,
    its measured domain's kernel and DTB), anchor's passing capture and
    its two board variants', wrong-measurement and no-grant-check, each
    failing as declared; the refused one is REFUSED_IMAGE's. M2's board
    capture of anchor (anchor-k3 before M9) prints no log and is not one.
    Then the uboot fixtures, judged against the two-guests expectation
    they were made with (PRE_M7's), and, for each kind IMAGES ({kind: the
    board image's bytes}) names, its board uboot form, a boot on hart 0
    (but the refused kind's, which fails), CRLF."""
    reports, images = reports or {}, images or {}
    out = pathlib.Path(directory)
    out.mkdir(parents=True, exist_ok=True)
    previous = m0_pins()
    kinds = [(name, image, M9_FIXTURES[name],
              rule_hart(fixture(M9_FIXTURES[name])),
              "REFUSED" if name == "refused" else "PASS")
             for name, image in (
                 (name, REFUSED_IMAGE if name == "refused" else name)
                 for name in M7_FIXTURES) if image in expects]
    unknown = sorted(set(images) - {kind[0] for kind in kinds})
    if unknown:
        print(f"BE_MVP_CAPTURE_FIXTURES: FAIL no kind {' '.join(unknown)}")
        return 1
    built = {"toolchain": "gcc", "build_root": root}
    standins = [
        "# Synthetic stand-ins derived from retained captures.",
        "# Each measurement-log surface is rendered from the current "
        "reference; these files are not captures.",
    ]
    for name, image, source, hart, wanted in kinds:
        text = kexec_form(current_log_standin(
            fixture(source), expects[image], root), hart)
        verdict, _ = evaluate(text, expects[image], "kexec", pins,
                              report_for(expects[image], reports),
                              measured=measured, **built)
        if verdict != wanted:
            print(f"BE_MVP_CAPTURE_FIXTURES: FAIL {name} is {verdict}")
            return 1
        output = out / f"standin-kexec-{name}.console.log"
        output.write_text(text, encoding="ascii")
        standins.append(f"{output.name} source={source}.log image={image}")
        if name not in images:
            continue
        size, crc = len(images[name]), zlib.crc32(images[name])
        md5 = hashlib.md5(images[name]).hexdigest()
        text = uboot_form(text if name == "refused" else hart_zero(text),
                          size, crc, md5).replace("\n", "\r\n")
        verdict, _ = evaluate(text, expects[image], "uboot", pins,
                              report_for(expects[image], reports),
                              measured=measured, image_bytes=size,
                              image_crc32=crc, image_md5=md5,
                              image_data=images[name], **built)
        if verdict != ("FAIL" if name == "refused" else wanted):
            print(f"BE_MVP_CAPTURE_FIXTURES: FAIL uboot {name} is {verdict}")
            return 1
        output = out / f"standin-uboot-{name}.console.log"
        output.write_text(text, encoding="ascii")
        standins.append(f"{output.name} source={source}.log image={image}")
    current = dict(CURRENT_SESSION_FIXTURES,
                   **{"self-report-flip": M9_FIXTURES["self-report-flip"]})
    for image, source in current.items():
        if image in expects:
            text = current_log_standin(fixture(source), expects[image], root,
                                       source=source)
            output = out / f"standin-{source}.log"
            output.write_text(text, encoding="ascii")
            standins.append(
                f"{output.name} source={source}.log image={image}")
    (out / "STANDINS.txt").write_text(
        "\n".join(standins) + "\n", encoding="utf-8")
    before = pre_m7()[0]
    for name in UBOOT_FIXTURES:
        text = uboot_fixture(name)
        verdict, _ = evaluate(text, before["two-guests"], "uboot",
                              previous if name in M0_FIXTURES else m2_pins(),
                              **uboot_options(name))
        if verdict != "PASS":
            print(f"BE_MVP_CAPTURE_FIXTURES: FAIL {name} is {verdict}")
            return 1
        (out / f"{name}.log").write_text(text, encoding="ascii")
    print(f"BE_MVP_CAPTURE_FIXTURES: PASS {out} captures={len(kinds)} "
          f"current_standins={len(current)} "
          f"kexec_fdt=0x{STAGING + align_up(BOARD_IMAGE_BYTES, FDT_ALIGN):x} "
          f"uboot={len(images)} uboot_fixtures={len(UBOOT_FIXTURES)}")
    return 0

# --------------------------------------------------------- self-test cases
def lines(text):
    return text.split("\n")


def text_of(parts):
    return "\n".join(parts)


def where(parts, needle, nth=0):
    """The index of the NTH line holding NEEDLE."""
    hits = [index for index, line in enumerate(parts) if needle in line]
    return hits[nth]


def replace_in(text, needle, old, new, nth=0):
    parts = lines(text)
    index = where(parts, needle, nth)
    if old not in parts[index]:
        raise ValueError(f"{old!r} not in {parts[index]!r}")
    parts[index] = parts[index].replace(old, new, 1)
    return text_of(parts)


def delete(text, needle, nth=0):
    parts = lines(text)
    del parts[where(parts, needle, nth)]
    return text_of(parts)


def insert(text, needle, line, nth=0, after=True):
    parts = lines(text)
    index = where(parts, needle, nth) + (1 if after else 0)
    parts.insert(index, line)
    return text_of(parts)


def two_blocks(text):
    """The domains' lines regrouped: all of G0's, then all of G1's, each
    domain's :11 and :12 after its block, every other order kept."""
    parts = lines(text)
    first = where(parts, "BE_MVP:10 ", 1) + 1
    last = where(parts, "BE_MVP:13 ")
    body = parts[first:last]
    blocks = []
    for domain in (0, 1):
        own = [line for line in body if line.startswith(f"BE_MVP_G{domain}: ")
               or f" domain={domain} " in line]
        blocks += [line for line in own if not line.startswith("BE_MVP:1")]
        blocks += [line for line in own if line.startswith("BE_MVP:1")]
    return text_of(parts[:first] + blocks + parts[last:])


def narrow_overlap(text):
    """G0's run moved to start where G1's ends but for a quarter of it:
    the overlap below half the shorter interval, every sum kept."""
    parts = lines(text)
    shutdowns = {}
    for index, line in enumerate(parts):
        match = LEGACY_SHUTDOWN.fullmatch(line)
        if match:
            shutdowns[int(match.group(2))] = index
    g1 = LEGACY_SHUTDOWN.fullmatch(parts[shutdowns[1]])
    start1, end1 = int(g1.group(15), 16), int(g1.group(16), 16)
    entered = end1 - (end1 - start1) // 4
    g0 = LEGACY_SHUTDOWN.fullmatch(parts[shutdowns[0]])
    end0 = entered + (int(g0.group(16), 16) - int(g0.group(15), 16))
    parts[shutdowns[0]] = re.sub(r"entered=0x[0-9a-f]+ ticks=0x[0-9a-f]+$",
                                 f"entered=0x{entered:x} ticks=0x{end0:x}",
                                 parts[shutdowns[0]])
    entry = where(parts, "BE_MVP:10 DOMAIN_ENTERED hart=1 domain=0")
    parts[entry] = re.sub(r"ticks=0x[0-9a-f]+$", f"ticks=0x{entered:x}",
                          parts[entry])
    complete = where(parts, "BE_MVP:13 ")
    overlap = max(0, end1 - entered)
    parts[complete] = re.sub(r"overlap_ticks=0x[0-9a-f]+ ticks=0x[0-9a-f]+$",
                             f"overlap_ticks=0x{overlap:x} "
                             f"ticks=0x{max(end0, end1) + 0x100:x}",
                             parts[complete])
    return text_of(parts)


def cut(text, keep):
    """The capture cut KEEP characters into its last line."""
    parts = lines(text.rstrip("\n"))
    parts[-1] = parts[-1][:keep]
    return text_of(parts)


def shim_rule_failed(text):
    """The shim-rule variant's capture TEXT cut after its rule line, with
    the shim's FAIL line after it: hart 0 still stopping at the start
    rule's deadline (mvp/README.md, item 137)."""
    parts = lines(text)
    return text_of(parts[:where(parts, RULE_TAG) + 1] + [
        f"{SHIM_FAIL} error=0x{0:016x} status=0x{3:016x}", ""])


def probe_at(text, needle, received):
    """TEXT with its BE_MVP:11 line holding NEEDLE moved in time: its
    received= RECEIVED, and its sent= and answered= as far from it as they
    were."""
    parts = lines(text)
    index = where(parts, needle)
    match = (TICK_PROBE if "TICK_PROBE" in parts[index]
             else IPI_PROBE).fullmatch(parts[index])
    sent, was, answered = (int(value, 16)
                           for value in match.groups()[2:5])
    parts[index] = re.sub(
        r"sent=0x[0-9a-f]+ received=0x[0-9a-f]+ answered=0x[0-9a-f]+",
        f"sent=0x{received - was + sent:x} received=0x{received:x} "
        f"answered=0x{received - was + answered:x}", parts[index])
    return text_of(parts)


def answered_in_hs(text, hart, wait=None):
    """TEXT with the first BE_MVP:11 line of HART answered in HS (spv=0),
    and, where WAIT is (hart, run, nth), its PING received at the first
    tick past the start of the NTH BE_MVP:MGMT wait of that hart's run, in
    restart's form."""
    needle = f"BE_MVP:11 TICK_PROBE hart={hart} "
    if wait is not None:
        waits = [match for match in map(RESTART_MGMT.fullmatch, lines(text))
                 if match and (match[1], match[3]) == tuple(map(str,
                                                                wait[:2]))]
        text = probe_at(text, needle, int(waits[wait[2]][12], 16) + 1)
    return replace_in(text, needle, " spv=1", " spv=0")


def probe_times(text, needle, received, answered):
    """TEXT with one current TICK_PROBE's receipt and answer replaced."""
    parts = lines(text)
    index = where(parts, needle)
    parts[index] = re.sub(
        r"received=0x[0-9a-f]+ answered=0x[0-9a-f]+",
        f"received=0x{received:x} answered=0x{answered:x}", parts[index])
    return text_of(parts)


def self_cases():
    """(name, image, mode, text, options, verdict)."""
    two = fixture("qemu-two-guests-gcc")
    hart6 = fixture("qemu-two-guests-clang-hart6")
    fallback = fixture("qemu-ring-full-gcc")
    platform = fixture("qemu-probe-platform-gcc")
    distinct = fixture("qemu-probe-vmid-distinct-gcc")
    refused = fixture("qemu-plic-gcc-refused")
    payload = fixture("qemu-payload-gcc")
    v2 = {"sbi_version": "2.0"}
    banner_end = where(lines(payload), SHIM_TAG)
    firmware_version = text_of(lines(payload)[:banner_end + 1] +
                               ["BE_MVP:FAIL boot", ""])
    exit_budget = text_of(lines(two)[:where(lines(two), "MVPINIT 03", 4)] + [
        "BE_MVP:FAIL exit-budget", "BE_MVP:DETAIL domain=0 hart=1 cause=0xa "
        "pc=0xffffffff800071ec tval=0x0 htval=0x0 htinst=0x0 spvp=1 "
        "vsatp=0x8000000000080385 exits=65", "BE_MVP:SRST_RETURNED", ""])
    return [
        ("scenario, boot hart 0", "two-guests", "direct", two, v2, "PASS"),
        ("scenario, CRLF", "two-guests", "direct", two.replace("\n", "\r\n"),
         v2, "PASS"),
        ("scenario, boot hart 6 and its start rule", "two-guests", "direct",
         hart6, v2, "PASS"),
        ("shim-rule variant", "shim-rule", "direct",
         fixture("qemu-shim-rule-gcc"), v2, "PASS"),
        ("a domain hart's boot, refused", "two-guests", "direct", refused,
         v2, "REFUSED"),
        ("ring-full, both fallbacks", "ring-full", "direct", fallback, v2,
         "PASS"),
        ("ring-full, the second hart cut short", "ring-full", "direct",
         fixture("qemu-ring-full-clang"), v2, "PASS"),
        ("ring-full, the last DETAIL cut mid-line", "ring-full", "direct",
         cut(fallback, 40), v2, "PASS"),
        ("rdcycle variant, cause 22", "rdcycle", "direct",
         fixture("qemu-rdcycle-clang"), v2, "PASS"),
        ("payload variant", "payload", "direct", payload, v2, "PASS"),
        ("exit-budget variant, synthetic", "exit-budget", "direct",
         exit_budget, v2, "PASS"),
        ("firmware-version variant, synthetic", "firmware-version", "direct",
         firmware_version, v2, "PASS"),
        ("probe-platform", "probe-platform", "direct", platform, v2, "PASS"),
        ("probe-vmid-distinct", "probe-vmid-distinct", "direct", distinct,
         v2, "PASS"),
        ("probe-vmid-shared", "probe-vmid-shared", "direct",
         fixture("qemu-probe-vmid-shared-gcc"), v2, "PASS"),
        ("probe-vmid-shared, A's value is a fact", "probe-vmid-shared",
         "direct", replace_in(fixture("qemu-probe-vmid-shared-gcc"),
                              "PROBE vmid", "after=0x5a5a5a5a5a5a5a5a",
                              "after=0xa5a5a5a5a5a5a5a5"), v2, "PASS"),
        ("probe stop: a stale translation under distinct VMIDs",
         "probe-vmid-distinct", "direct",
         replace_in(distinct, "PROBE vmid", "after=0x5a5a5a5a5a5a5a5a",
                    "after=0xa5a5a5a5a5a5a5a5"), v2, "STOP"),
        ("probe stop: an IPI not delivered at V=1", "probe-platform",
         "direct", replace_in(platform, "mode=vs", "delivered=100",
                              "delivered=99"), v2, "STOP"),
        ("probe stop: htval not GPA >> 2", "probe-platform", "direct",
         replace_in(platform, "access=store", "htval=0x24000000",
                    "htval=0x90000000"), v2, "STOP"),
        ("probe stop: a stale read with fences", "probe-platform", "direct",
         replace_in(platform, "mode=fenced", "stale=0", "stale=3"), v2,
         "STOP"),
        ("probe stop: a hart not STOPPED", "probe-platform", "direct",
         replace_in(platform, "PROBE hsm", "4:1", "4:0"), v2, "STOP"),
        ("probe: the unfenced stale count is a fact", "probe-platform",
         "direct", replace_in(platform, "mode=unfenced", "stale=0",
                              "stale=17"), v2, "PASS"),
        ("kexec scenario, B7's recorded handoff", "two-guests", "kexec",
         kexec_form(two), {}, "PASS"),
        ("kexec scenario, the loader's FDT", "two-guests", "kexec",
         kexec_form(two), {"kexec_fdt": 0x108400000}, "PASS"),
        ("kexec scenario, the image's FDT slot", "two-guests", "kexec",
         kexec_form(two), {"image_bytes": BOARD_IMAGE_BYTES}, "PASS"),
        ("kexec scenario from hart 6", "two-guests", "kexec",
         kexec_form(hart6, 6), {}, "PASS"),
        ("kexec refusal from hart 1", "two-guests", "kexec",
         kexec_form(refused, 1), {}, "REFUSED"),
        ("kexec payload", "payload", "kexec", kexec_form(payload), {},
         "PASS"),
        ("kexec probe-platform", "probe-platform", "kexec",
         kexec_form(platform), {}, "PASS"),
        ("board run 1, hart 0's drain-batched order (stop 6)", "two-guests",
         "kexec", fixture(BOARD_STOP6), {"kexec_fdt": BOARD_STOP6_FDT},
         "FAIL"),
    ]


def te_poc_cases(report):
    """M1's cases, judged with M1's pins and te-poc's report."""
    tepoc = fixture("qemu-te-poc-gcc")
    v2 = {"sbi_version": "2.0", "report": report}
    return [
        ("te-poc: the channel and three denials", "te-poc", "direct", tepoc,
         v2, "PASS"),
        ("te-poc, B7's recorded handoff", "te-poc", "kexec",
         kexec_form(tepoc), {"report": report}, "PASS"),
        ("reader-write: the channel check refuses the reader's W",
         "reader-write", "direct", fixture("qemu-reader-write-gcc"), v2,
         "PASS"),
        ("no-inject: the first denied access ends the run", "no-inject",
         "direct", fixture("qemu-no-inject-gcc"), v2, "PASS"),
        ("te-poc without its report", "te-poc", "direct", tepoc,
         {"sbi_version": "2.0"}, "FAIL"),
        ("the denials made by pid 1 (stop 6, Plan revision M1-A)", "te-poc",
         "direct", fixture(PID1_STOP6), v2, "FAIL"),
        ("no-inject on the board, both domain harts' own FAIL lines (stop "
         "6, Plan revision M1-B)", "no-inject", "kexec",
         fixture(BOARD_NO_INJECT),
         {"report": report, "kexec_fdt": BOARD_NO_INJECT_FDT}, "FAIL"),
    ]


# The anchor mutations (anchor_mutations) the self-test also judges, as
# the smallest edits of the anchor fixture that each new rule rejects
# (M2-5's, and Plan revision M2-A.1's).
ANCHOR_SELF_EDITS = (
    "a REQUEST's digest one digit off", "a BE_MVP:MGMT line removed",
    "a denied request's result -3 for -4",
    "DOMAIN_TERMINATED after the host's shutdown",
    "MEASURED one digit off", "DOMAIN_TERMINATED's sha256 one digit off",
    "the host's refused=0", "a G0 line after the host's shutdown",
    "FID 7's request on hart 0", "a RESULT line from the protected domain",
    "the protected domain's PONG spv=0 before its first request")


def anchor_cases(report, measured):
    """M2's cases, judged with the current pins, anchor's report, and its
    measured domain's kernel and DTB (MEASURED); among them the first M2
    board campaign's anchor capture as the board recorded it (Plan
    revision M2-A), and with its probe at either end of its wait."""
    anchor = fixture(ANCHOR_FIXTURES["anchor"])
    board = fixture(BOARD_PING_WAIT)
    first, last = BOARD_PING_WAIT_SPAN
    probe = "BE_MVP:11 IPI_PROBE hart=2"
    v3 = {"sbi_version": "2.0", "report": report, "measured": measured}
    on_board = dict(v3, sbi_version=None, kexec_fdt=BOARD_PING_WAIT_FDT)
    return [
        ("anchor: the pages, the measurement, four requests, fifteen "
         "requests on hart 0, the pause and the termination", "anchor",
         "direct", anchor, v3, "PASS"),
        ("anchor, B7's recorded handoff", "anchor", "kexec",
         kexec_form(anchor, rule_hart(anchor)), dict(v3, sbi_version=None),
         "PASS"),
        ("secret-shared: the page check refuses the secret page in the "
         "host's root", "secret-shared", "direct",
         fixture(ANCHOR_FIXTURES["secret-shared"]), v3, "PASS"),
        ("response-writable: the page check refuses W in the host's "
         "response leaf", "response-writable", "direct",
         fixture(ANCHOR_FIXTURES["response-writable"]), v3, "PASS"),
        ("wrong-measurement: both values, before any hart starts",
         "wrong-measurement", "direct",
         fixture(ANCHOR_FIXTURES["wrong-measurement"]), v3, "PASS"),
        ("no-grant-check: the protected domain's terminate 0 ends the "
         "host, then run-timeout", "no-grant-check", "direct",
         fixture(ANCHOR_FIXTURES["no-grant-check"]), v3, "PASS"),
        ("anchor without its measured domain's kernel and DTB", "anchor",
         "direct", anchor, dict(v3, measured=None), "FAIL"),
        ("anchor on the board: hart 2's PONG spv=0 inside its request 1's "
         "wait (stop 6, Plan revision M2-A)", "anchor", "kexec", board,
         on_board, "PASS"),
        ("anchor on the board, the PING received at its wait's first tick",
         "anchor", "kexec", probe_at(board, probe, first), on_board,
         "PASS"),
        ("anchor on the board, the PING received at its wait's last tick",
         "anchor", "kexec", probe_at(board, probe, last), on_board, "PASS"),
    ]


def uboot_cases(pins, previous):
    """The uboot mode's cases (planning/mvp-m5-plan.md, "Tool changes
    (M5-2)"), each with the guest pins its markers were made with: the
    board fixture as recorded, with CRLF and the stamped blank line's
    space, with its image unknown, and with crc32's line of its image in
    place of md5sum's; QEMU's from hart 6, from hart 3, with md5sum's line
    of its image in place of crc32's (either digest form, wherever made),
    and with the session's be_ld echoed before the boot; a domain hart's
    boot in QEMU, refused; and B7's kexec handoff, which is no U-Boot
    boot."""
    board, qemu = fixture(BOARD_UBOOT), fixture(QEMU_UBOOT)
    on_board, in_qemu = uboot_options(BOARD_UBOOT), uboot_options(QEMU_UBOOT)
    hart3 = qemu
    for needle, old, new in (("Boot HART ID", ": 6", ": 3"),
                             ("Domain0 Boot HART", ": 6", ": 3"),
                             (RULE_TAG, "0x6", "0x3"),
                             ("BE_MVP:02 ", "3:1", "3:0"),
                             ("BE_MVP:02 ", "6:0", "6:1"),
                             ("BE_MVP:02 ", "started=6", "started=3")):
        hart3 = replace_in(hart3, needle, old, new)
    typed = insert(qemu, "=> boot", "=> setenv be_ld 'load nvme 0:${be_part} "
                   "0x140000000 /${be_image} && md5sum 0x140000000 "
                   "${filesize}'", after=False)
    # Each fixture with the other digest form of its own image.
    swapped = {}
    for name, text, kind, other in ((BOARD_UBOOT, board, "md5", "crc32"),
                                    (QEMU_UBOOT, qemu, "crc32", "md5")):
        _, _, size, crc, md5 = UBOOT_FIXTURES[name]
        digests = {"crc32": f"{crc:08x}", "md5": md5}
        swapped[name] = replace_in(
            text, f"{kind} for ", digest_line(kind, size, digests[kind]),
            digest_line(other, size, digests[other]))
    return [
        ("uboot: the board from a reset, release candidate 1's GCC "
         "two-guests run", "two-guests", "uboot", board, on_board, "PASS",
         pins),
        ("uboot: the board, CRLF, the stamped blank line's space",
         "two-guests", "uboot", board.replace("[   5.229]\n", "[   5.229] \n")
         .replace("\n", "\r\n"), on_board, "PASS", pins),
        ("uboot: the board, the image unknown", "two-guests", "uboot", board,
         {}, "PASS", pins),
        ("uboot: the board, crc32's line of its image in place of md5sum's",
         "two-guests", "uboot", swapped[BOARD_UBOOT], on_board, "PASS", pins),
        ("uboot: QEMU, boot hart 6 and its start rule", "two-guests",
         "uboot", qemu, in_qemu, "PASS", previous),
        ("uboot: QEMU, boot hart 3 and its start rule", "two-guests",
         "uboot", hart3, in_qemu, "PASS", previous),
        ("uboot: QEMU, md5sum's line of its image in place of crc32's",
         "two-guests", "uboot", swapped[QEMU_UBOOT], in_qemu, "PASS",
         previous),
        ("uboot: QEMU, be_ld echoed before the boot", "two-guests", "uboot",
         typed, in_qemu, "PASS", previous),
        ("uboot: QEMU, a domain hart's boot, refused", "two-guests", "uboot",
         uboot_form(fixture("qemu-plic-gcc-refused"),
                    *UBOOT_FIXTURES[QEMU_UBOOT][2:], qemu=True), in_qemu,
         "REFUSED", previous),
        ("uboot: B7's kexec handoff, no U-Boot boot", "two-guests", "uboot",
         kexec_form(fixture("qemu-two-guests-gcc")), {}, "FAIL", previous),
    ]


def m6_cases(expects, reports, measured):
    """M6's cases (planning/mvp-m6-plan.md, D-3), judged against the
    expectations EXPECTS they were made with (PRE_M7's): each M6 fixture as
    captured, the MVP's prelude in place of R3's; the scenario behind B7's
    handoff from its boot hart, and in the board's U-Boot form; and the
    sbi-3.0 variant's failure after BOOT_VALIDATED, which its declared
    place (none) rejects."""
    two = fixture(M6_FIXTURES["two-guests"])
    cases = []
    for kind, name in M6_FIXTURES.items():
        image = "two-guests" if kind == "refused" else kind
        cases.append((f"M6 {kind}", image, "direct", fixture(name),
                      {"sbi_version": "2.0", "measured": measured,
                       "report": report_for(expects[image], reports)},
                      "REFUSED" if kind == "refused" else "PASS"))
    payload = lines(fixture(M6_FIXTURES["payload"]))
    sbi3 = [text_of([line.replace(": 2.0", ": 3.0") if "Runtime SBI" in line
                     else line for line in
                     payload[:where(payload, SHIM_TAG) + extra]] +
                    ["BE_MVP:FAIL boot", ""]) for extra in (1, 2)]
    return cases + [
        ("M6 two-guests, B7's recorded handoff", "two-guests", "kexec",
         kexec_form(two, rule_hart(two)), {}, "PASS"),
        ("M6 two-guests, the board's U-Boot form", "two-guests", "uboot",
         uboot_form(hart_zero(two), *UBOOT_FIXTURES[BOARD_UBOOT][2:]), {},
         "PASS"),
        ("M6 sbi-3.0, synthetic", "sbi-3.0", "direct", sbi3[0],
         {"sbi_version": "3.0"}, "PASS"),
        ("M6 sbi-3.0, the failure after BOOT_VALIDATED", "sbi-3.0",
         "direct", sbi3[1], {"sbi_version": "3.0"}, "FAIL"),
    ]


def m7_cases(expects, reports, measured):
    """M7's cases (planning/mvp-m7-plan.md, D-10), judged against the
    expectations EXPECTS they were made with (PRE_M9's, before M9 added
    the log): each M7 fixture as captured, its guests' kernel lines naming SBI implementation version 5, or 6 with the
    management extension; the scenario behind B7's handoff from its boot
    hart, and in the board's U-Boot form; and M6's scenario capture, whose
    guests name version 3, which fails them."""
    two = fixture(M7_FIXTURES["two-guests"])
    cases = []
    for kind, name in M7_FIXTURES.items():
        image = "two-guests" if kind == "refused" else kind
        cases.append((f"M7 {kind}", image, "direct", fixture(name),
                      {"sbi_version": "2.0", "measured": measured,
                       "report": report_for(expects[image], reports)},
                      "REFUSED" if kind == "refused" else "PASS"))
    received = probe_received(fixture(M7_FIXTURES["probe-console-input"]),
                              PROBE_TEXT * 4)
    return cases + [
        ("M7 probe-console-input, 256 bytes behind B7's handoff",
         "probe-console-input", "kexec", kexec_form(received), {}, "PASS"),
        ("M7 probe-console-input, 256 bytes in the board's U-Boot form",
         "probe-console-input", "uboot", uboot_form(
             received, *UBOOT_FIXTURES[BOARD_UBOOT][2:]), {}, "PASS"),
        ("M7 probe-console-input, bytes in a QEMU run, where nothing is "
         "typed", "probe-console-input", "direct", received,
         {"sbi_version": "2.0"}, "FAIL"),
        ("M7 two-guests, B7's recorded handoff", "two-guests", "kexec",
         kexec_form(two, rule_hart(two)), {}, "PASS"),
        ("M7 two-guests, the board's U-Boot form", "two-guests", "uboot",
         uboot_form(hart_zero(two), *UBOOT_FIXTURES[BOARD_UBOOT][2:]), {},
         "PASS"),
        ("M6 two-guests against M7's expectation", "two-guests", "direct",
         fixture(M6_FIXTURES["two-guests"]), {"sbi_version": "2.0"},
         "FAIL"),
    ]


# Q14's characterization text (planning/mvp-m7-plan.md, D-12), which
# tools/k3-console.sh probe-type types four times.
PROBE_TEXT = b"0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ-="


def retained_options(expect, references, **extra):
    """The pinned era reference for one retained M9 capture."""
    return dict({"sbi_version": "2.0", "toolchain": "gcc",
                 "reference_data": references[expect["image"]],
                 "retained_era": True}, **extra)


def m9_fixture_cases(expects, reports, references):
    """M9's cases (planning/mvp-m9-plan.md, D-4), judged against the
    pinned pre-M11 era set: each M9 fixture as captured; each console
    variant's session with its keys, nonce, and session file; and M7's
    scenario capture, which prints no log, against M9's expectation."""
    cases = []
    for kind, name in M9_FIXTURES.items():
        image = "two-guests" if kind == "refused" else kind
        cases.append((f"M9 {kind}", image, "direct", fixture(name),
                      retained_options(
                          expects[image], references,
                          report=report_for(expects[image], reports)),
                      "REFUSED" if kind == "refused" else "PASS"))
    for image, name in M9_SESSION_FIXTURES.items():
        cases.append((f"M9 {image}", image, "direct", fixture(name),
                      session_options(
                          image, M9_SESSION_FIXTURES, m7_sessions(),
                          **retained_options(
                              expects[image], references,
                              report=report_for(expects[image], reports))),
                      "PASS"))
    return cases + [
        ("M7 two-guests against M9's expectation, no log", "two-guests",
         "direct", fixture(M7_FIXTURES["two-guests"]),
         retained_options(expects["two-guests"], references),
         "FAIL")]


def current_m9_fixture_cases(expects, reports, root):
    """M9's retained cases as current synthetic stand-ins, through the live
    recomputing path so none of recompute()'s coverage is lost."""
    cases = []
    base = {"sbi_version": "2.0", "toolchain": "gcc",
            "build_root": root}
    for kind, name in M9_FIXTURES.items():
        image = REFUSED_IMAGE if kind == "refused" else kind
        text = current_log_standin(fixture(name), expects[image], root)
        cases.append((f"M11 stand-in {kind}", image, "direct", text,
                      dict(base, report=report_for(expects[image], reports)),
                      "REFUSED" if kind == "refused" else "PASS"))
    for image, name in CURRENT_SESSION_FIXTURES.items():
        text = current_log_standin(fixture(name), expects[image], root,
                                   source=name)
        version = (FRESH_SBI_VERSION if name in BOUNDARY_ON_CAPTURES
                   else base["sbi_version"])
        cases.append((
            f"M11 stand-in {image}", image, "direct", text,
            session_options(
                image, CURRENT_SESSION_FIXTURES,
                **dict(base, sbi_version=version),
                report=report_for(expects[image], reports)), "PASS"))
    text = current_log_standin(
        fixture(M9_FIXTURES["te-poc"]), expects["te-poc"], root)
    tick_line = next(line for line in lines(text)
                     if line.startswith("BE_MVP:11 TICK_PROBE hart=1"))
    match = TICK_PROBE.fullmatch(tick_line)
    sent = int(match.group(3), 16)
    delayed = sent + 2 * TICK_PERIOD
    options = dict(base, report=report_for(expects["te-poc"], reports))
    cases += [
        ("M11 tick latency is recorded, not judged", "te-poc", "direct",
         probe_times(text, "BE_MVP:11 TICK_PROBE hart=1", delayed,
                     delayed + 1), options, "PASS"),
        ("M11 tick times reversed", "te-poc", "direct",
         probe_times(text, "BE_MVP:11 TICK_PROBE hart=1", delayed,
                     delayed - 1), options, "FAIL"),
    ]
    for milestone, image, source in (("M15", "io-service", IO_SERVICE_FIXTURE),
                                     ("M16", "remap", REMAP_FIXTURE),
                                     ("M18", "restart", RESTART_FIXTURE)):
        if image in expects:
            cases.append((f"{milestone} stand-in {image}", image, "direct",
                          standin(expects, root, image, source), dict(
                              base, sbi_version=FRESH_SBI_VERSION,
                              report=report_for(expects[image], reports)),
                          "PASS"))
    # M18-3b: restart's run as a build whose guest bytes have since moved
    # would take it: VS domain 1's launch register another in its LAUNCH
    # and DOMAIN_RESTARTED lines, each rendered again (guest_standin()).
    if "restart" in expects:
        moved = text_of([re.sub(r" (register|sha256)=[0-9a-f]{64} ",
                                f" \\1={'ab' * 32} ", line)
                         if line.startswith((
                             "BE_MVP:06 LAUNCH domain=1 ",
                             "BE_MVP:12 DOMAIN_RESTARTED hart=2 domain=1 "))
                         else line for line in lines(fixture(
                             RESTART_FIXTURE))])
        cases.append(("M18 stand-in restart, VS domain 1's launch register "
                      "moved", "restart", "direct", current_log_standin(
                          moved, expects["restart"], root,
                          source=RESTART_FIXTURE), dict(
                              base, sbi_version=FRESH_SBI_VERSION,
                              report=report_for(expects["restart"],
                                                reports)), "PASS"))
        # Plan revision M2-A.1 in restart's form: VS domain 0's first
        # run's PONG answered in HS inside its first request's wait.
        cases.append(("M18 stand-in restart, VS domain 0's PONG spv=0 "
                      "inside its first request's wait", "restart",
                      "direct", answered_in_hs(standin(
                          expects, root, "restart", RESTART_FIXTURE), 1,
                          (1, 1, 0)), dict(
                              base, sbi_version=FRESH_SBI_VERSION,
                              report=report_for(expects["restart"],
                                                reports)), "PASS"))
    return cases


def mgmt_cases(pins, anchor):
    """Item 191's mark (mgmt_mark()) and what it changes, each on a
    synthetic expectation and stream: the roles' lines admitted
    (domain_findings()), no channel (channel_findings()), the management
    lines held to their templates without the guests' reports
    (mgmt_findings()), and a mark not of its form refused, and by
    evaluate() on ANCHOR, anchor's expectation: each passes, and each
    rule's smallest edit fails for its own finding: (name, ok, detail)
    each, a case that raises failing as itself."""
    def row(template):
        return {"line": {"template": template, "regex": "^" + re.escape(
            template).replace(re.escape("<T>"), HEX) + "$"}}

    def mgmt(domain, seq, fid, target, result, state, tick="<T>"):
        return (f"BE_MVP:MGMT hart={domain + 1} domain={domain} seq={seq} "
                f"fid={fid} target={target} result={result} target_state="
                f"{state} ticks={tick} service={tick}")
    marked = {"scenario": "anchor", "image": "t-crossing-pause",
              "rejected": [], "mgmt_test": {"row": "t-crossing-pause",
                                            "switches": ["ORDER_QUEUE"]},
              "domains": [{"hart": domain + 1, "prefix": f"BE_MVP_G{domain}: ",
                           "role": ("host", "prot")[domain],
                           "bytes": 0x4000000} for domain in (0, 1)],
              "domain_lines": {"0": ["MVPINIT 01 START guest=<g> pid=1"],
                               "1": ["MVPINIT 01 START guest=<g> pid=1"]},
              "mgmt": {"0": [row(mgmt(0, 1, "pause", 1, 0, "paused")), row(
                  mgmt(0, 2, "terminate", 1, 0, "terminated"))],
                       "1": [row(mgmt(1, 1, "pause", 0, -4, "-"))]}}
    own = {key: value for key, value in marked.items() if key != "mgmt_test"}
    entered = [f"BE_MVP:10 DOMAIN_ENTERED hart={domain + 1} domain={domain} "
               f"pc=0x80200000 a0=0x0 a1=0x83e00000 ticks=0x100"
               for domain in (0, 1)]
    stream = entered + [
        mgmt(1, 1, "pause", 0, -4, "-", "0x200"),
        "BE_MVP:12 DOMAIN_PAUSED hart=2 domain=1 by=0 exits=9 ticks=0x210",
        mgmt(0, 1, "pause", 1, 0, "paused", "0x1f0"),
        f"BE_MVP:12 DOMAIN_TERMINATED hart=2 domain=1 by=0 exits=9 sha256="
        f"{'ab' * 32} ticks=0x300",
        mgmt(0, 2, "terminate", 1, 0, "terminated", "0x2f0"),
        "BE_MVP:12 DOMAIN_SHUTDOWN hart=1 domain=0 exits=9 ticks=0x400"]

    def managed(texts, expect=marked):
        lines = [Line(number, text) for number, text in enumerate(texts, 1)]
        state = argparse.Namespace(sequence=[
            (key_of(line.text), line) for line in lines
            if re.match(r"BE_MVP:1[02] ", line.text)])
        state.matched = dict(reversed(state.sequence))
        return mgmt_findings(argparse.Namespace(domains=[[], []]), state,
                             expect, [line for line in lines if line.text.
                                      startswith(MGMT_PREFIX)], {})[0]

    def swap(texts, first, second):
        out = list(texts)
        out[first], out[second] = out[second], out[first]
        return out
    call = "MVPINIT 23 CALL n=1 fid=0 target=0 bits=0x0 count=0 time=1"
    role = [Line(1, "MVPINIT 01 START guest=1 pid=1"), Line(2, call)]
    cases = [
        ("the management lines without the guests' reports",
         lambda: managed(stream) == [], lambda: managed(stream)),
        ("the same lines without the mark", lambda: any(
            "reported calls" in text for text in managed(stream, own)),
         lambda: managed(stream, own)),
        ("a management line not its template's", lambda: any(
            "is not" in text for text in managed([text.replace(
                "result=0", "result=-3", 1) for text in stream])),
         "result=-3"),
        ("a management line fewer", lambda: any(
            "1 BE_MVP:MGMT lines, no reported calls, and 2" in text
            for text in managed(stream[:-2] + stream[-1:])), "fewer"),
        ("VS domain 1's line after its transition", lambda: any(
            "not between its BE_MVP:10 and :12" in text
            for text in managed(swap(stream, 2, 3))), "after"),
        ("an order's line before its target's transition", lambda: any(
            "without its target's transition" in text
            for text in managed(swap(stream, 3, 4))), "before"),
        ("the roles' lines under the mark", lambda: domain_findings(
            1, role, marked, pins, False) == [], lambda: domain_findings(
                1, role, marked, pins, False)),
        ("the roles' lines without the mark", lambda: any(
            "unexpected G1 init line" in text for text in domain_findings(
                1, role, own, pins, False)), "unexpected"),
        ("no channel under the mark", lambda: channel_findings(
            argparse.Namespace(domains=[[], []]), marked) == [], "channel"),
        ("the channel without the mark", lambda: len(channel_findings(
            argparse.Namespace(domains=[[], []]), own)) == 2, "channel")]

    def refused(expect, words):
        return mgmt_mark(expect) == (f"the management test row's "
                                     f"expectation: {words}")
    for name, change, words in (
            ("a key more", {"x": 1}, "its keys"),
            ("another scenario", {"scenario": "restart"},
             "its scenario, image, and row"),
            ("anchor's own image", {"row": "anchor", "image": "anchor"},
             "its scenario, image, and row"),
            ("an image not its row", {"row": "t-y"},
             "its scenario, image, and row"),
            ("no ORDER_QUEUE", {"switches": ["NOPARK"]}, "its switches"),
            ("a switch twice", {"switches": ["ORDER_QUEUE"] * 2},
             "its switches"),
            ("the switches a word", {"switches": "ORDER_QUEUE"},
             "its switches"),
            ("the switches an object of the name", {"switches": {
                "ORDER_QUEUE": 1}}, "its switches"),
            ("a switch not a name", {"switches": ["ORDER_QUEUE", "x"]},
             "its switches"),
            ("a switch not a string", {"switches": [1, "ORDER_QUEUE"]},
             "its switches"),
            ("an ordinary variant's, fully formed", {
                "image": "no-grant-check", "row": "no-grant-check"},
             "its row, declared"),
            ("a declared row's, with its control's switches", {
                "switches": ["ORDER_QUEUE", "NOPARK"]}, "its row, declared")):
        expect = dict(marked, mgmt_test=dict(marked["mgmt_test"]))
        for key, value in change.items():
            (expect if key in ("scenario", "image") else expect[
                "mgmt_test"])[key] = value
        cases.append((f"the mark, {name}", lambda expect=expect,
                      words=words: refused(expect, words), words))
    cases.append(("the mark, a list of its keys", lambda: refused(
        dict(marked, mgmt_test=sorted(MGMT_MARK_KEYS)), "its keys"),
                  "its keys"))
    cases.append(("the mark, none", lambda: mgmt_mark(own) is None and
                  mgmt_mark(marked) is None, "none"))
    cases.append(("the mark refused by evaluate()", lambda: evaluate(
        "", dict(anchor, mgmt_test={"row": "anchor"}))[1]["findings"] == [
            "the management test row's expectation: its keys"],
                  lambda: evaluate("", dict(anchor, mgmt_test={
                      "row": "anchor"}))[1]["findings"][:3]))
    out = []
    for name, test, detail in cases:
        try:
            ok = bool(test())
            detail = detail() if callable(detail) and not ok else detail
        except Exception as error:  # a case that raises: a finding
            ok, detail = False, f"{type(error).__name__}: {error}"
        out.append((name, ok, detail))
    return out


def remap_expect(states, changes, last):
    """M16: a synthetic remap expectation for the self-test: STATES, each a
    list of (load, store) kinds, one for each VS domain; CHANGES, each
    (from, to, tick, [(VS domain, action)]); its pages one page; its
    bound 8 (remap's own values are none of these)."""
    return {"domains": [{"hart": 1, "bytes": 0x4000000},
                        {"hart": 2, "bytes": 0x4000000}],
            "pages": [{"gpa": "0x84000000", "bytes": "0x1000"}],
            "outcome": {"pass": True}, "rejected": [],
            "protocol": {"step_bound_ticks": 8, "last_state": last, "states": [
                {"index": index, "domains": [
                    {"domain": domain, "hgatp": hex(
                        8 << 60 | (domain + 1) << 44 | 0x100 + 4 * index),
                     "pages": [{"page": 0, "load": load, "store": store}]}
                    for domain, (load, store) in enumerate(kinds)]}
                for index, kinds in enumerate(states)],
                "changes": [{"from": start, "to": end, "tick": tick,
                             "steps": [{"domain": domain, "hart": domain + 1,
                                        "kind": action}
                                       for domain, action in steps]}
                            for start, end, tick, steps in changes]}}


def remap_run(expect):
    """A passing run's hart 0 lines for EXPECT's protocol: the boot state's
    denials, each change's requests, records, and rights, each changed VS
    domain's denials in its new state, both shutdowns, and :14."""
    # Among them, with their prefixes, its guests' lines: each VS domain's
    # :10 and its guest's map line; for each round (a VS domain's denials
    # in a state), the lines of the kinds whose result changed; each end
    # line. G0's DENY lines show htinst zero, G1's the access's instruction.
    protocol, out, seqs, number = expect["protocol"], [], [0, 0], 0
    rounds, changes, last = [0, 0], [0, 0], {}
    for domain in (0, 1):
        out += [f"BE_MVP:10 DOMAIN_ENTERED hart={domain + 1} domain={domain} "
                f"pc=0x80200000 a0=0x0 a1=0x83e00000 ticks=0x1",
                f"BE_MVP_G{domain}: MVPINIT 21 REMAP map va=0x9000 "
                f"load_pc=0x100 store_pc=0x200"]

    def denials(state, domains):
        for domain in domains:
            rounds[domain] += 1
            for access, (cause, injected) in (("load", (0x15, 5)),
                                               ("store", (0x17, 7))):
                kind = protocol["states"][state]["domains"][domain][
                    "pages"][0][access]
                if kind != "allowed":
                    seqs[domain] += 1
                    out.append(
                        f"BE_MVP:DENY hart={domain + 1} domain={domain} "
                        f"seq={seqs[domain]} kind={kind} cause={cause:#x} "
                        f"injected={injected:#x} gpa=0x84000000 "
                        f"htval=0x21000000 htinst="
                        f"{IO_HTINST[access[0] + 'd'] * domain:#x} "
                        f"stval=0x9000 sepc={0x100 << (cause > 0x15):#x} "
                        f"vsstatus=0x0 vstvec=0x0 ticks=0x1 service=0x1")
                result = ("ok value=0", "refused", "ok stored=1", "refused "
                          "stored=1")[2 * (cause > 0x15) + (kind != "allowed")]
                if last.setdefault((domain, access), result) != result or \
                        rounds[domain] == 1:
                    changes[domain] += rounds[domain] > 1
                    out.append(f"BE_MVP_G{domain}: MVPINIT 21 REMAP {access} "
                               f"r={rounds[domain]} {result} seen=0 t_ms=1")
                last[domain, access] = result
    denials(protocol["changes"][0]["from"], (0, 1))
    for index, change in enumerate(protocol["changes"], 1):
        for step, entry in enumerate(change["steps"], 1):
            number += 1
            domain, state = entry["domain"], change["to"]
            hgatp = protocol["states"][state]["domains"][domain]["hgatp"]
            head = f"change={index} step={step} domain={domain} " \
                f"hart={domain + 1}"
            out += [f"BE_MVP:21 REQUEST {head} action={entry['kind']} "
                    f"state={state} number={number} tick={change['tick']} "
                    f"ticks=0x10",
                    f"BE_MVP:21 RECORD {head} state={state} number={number} "
                    f"hgatp={hgatp} position={number * 64:#x} waited=2 "
                    f"ticks=0x11",
                    f"BE_MVP:21 RIGHTS domain={domain} hart={domain + 1} "
                    f"state={state} position={number * 64:#x} ticks=0x12"]
            denials(state, (domain,))
    out += [f"BE_MVP_G{domain}: MVPINIT 21 REMAP end how=changes "
            f"r={rounds[domain]} changes={changes[domain]} seen=0 "
            f"stored=1 t_ms=9" for domain in (0, 1)]
    return out + ["BE_MVP:12 DOMAIN_SHUTDOWN hart=1 domain=0",
                  "BE_MVP:12 DOMAIN_SHUTDOWN hart=2 domain=1",
                  "BE_MVP:14 RUN_COMPLETE"]


def remap_judge(expect, texts):
    """remap_findings() on TEXTS, hart 0's lines and its guests' in order."""
    lines = [Line(number, text) for number, text in enumerate(texts, 1)]
    state = argparse.Namespace(sequence=[(key_of(line.text), line) for line in
                               lines if re.match(r"BE_MVP:1[02] ", line.text)])
    state.matched = dict(reversed(state.sequence))
    guests = [[Line(line.number, line.text[11:]) for line in lines if
               line.text[:11] == f"BE_MVP_G{domain}: "] for domain in (0, 1)]
    return remap_findings(
        argparse.Namespace(monitor=lines, domains=guests), state, expect,
        [line for line in lines if line.text.startswith(REMAP_PREFIX)],
        [line for line in lines if line.text.startswith(DENY_PREFIX)], {})


def remap_cases(pins):
    """M16's remap rules (remap_findings(), the DETAIL forms, a role's
    round lines, the log's sequence), each on two synthetic protocols
    with other counts than remap's: (name, ok, detail) each."""
    def nth(texts, prefix, index=0):
        return [at for at, text in enumerate(texts)
                if text.startswith(prefix)][index]

    def edit(texts, prefix, old, new, index=0):
        out = list(texts)
        at = nth(out, prefix, index)
        out[at] = out[at].replace(old, new, 1)
        return out

    def move(texts, prefix, before, index=0):
        out = list(texts)
        line = out.pop(nth(out, prefix, index))
        out.insert(nth(out, before), line)
        return out

    def early(texts):
        out = list(texts)
        line = out.pop(next(at for at, text in enumerate(out)
                            if text.startswith(DENY_PREFIX) and
                            "kind=read-only" in text))
        out.insert(nth(out, rt), line)
        return out

    def other(text):
        return text.replace("domain=0 hart=1", "domain=- hart=-").replace(
            "domain=1 hart=2", "domain=0 hart=1").replace(
            "domain=- hart=-", "domain=1 hart=2")
    rq, rc, rt = (REMAP_PREFIX + kind for kind in ("REQUEST", "RECORD",
                                                    "RIGHTS"))
    g0, g1 = (f"BE_MVP_G{domain}: MVPINIT 21 REMAP " for domain in (0, 1))
    mutations = [
        ("a malformed :21 line", lambda t: edit(t, rq, "action=", "do="),
         "malformed BE_MVP:21"),
        ("a request number skipped", lambda t: edit(t, rq, "number=1",
                                                    "number=2"),
         "is not the protocol's request"),
        ("a step's action changed", lambda t: t[:nth(t, rq)] + [
            t[nth(t, rq)].replace("action=give", "action=withdraw") if
            "action=give" in t[nth(t, rq)] else t[nth(t, rq)].replace(
                "action=withdraw", "action=give")] + t[nth(t, rq) + 1:],
         "is not the protocol's request"),
        ("a step's VS domain changed", lambda t: t[:nth(t, rq)] + [
            other(t[nth(t, rq)])] + t[nth(t, rq) + 1:],
         "is not the protocol's"),
        ("a change's first request before its tick", lambda t: [
            re.sub(r" tick=([0-9]+)", lambda m: f" tick={int(m[1]) - 1}",
                   line) if line.startswith(rq) and " step=1 " in line
            else line for line in t], "before its tick"),
        ("a record before its request", lambda t: move(t, rc, rq),
         "is not the last REQUEST's"),
        ("a second request before the first's record", lambda t: move(
            t, rq, rc, 1), "comes before request"),
        ("a record's hgatp another root's", lambda t: edit(
            t, rc, "hgatp=0x8", "hgatp=0x9"), "is not state"),
        ("a record's wait beyond the bound", lambda t: edit(
            t, rc, "waited=2", "waited=9"), "beyond the bound"),
        ("a rights line's position not its record's", lambda t: edit(
            t, rt, "position=0x", "position=0x1"), "last RECORD's"),
        ("a rights line missing", lambda t: [
            line for at, line in enumerate(t) if at != nth(t, rt)],
         "RIGHTS"),
        ("the last change's lines missing", lambda t: [
            line for line in t if not line.startswith(REMAP_PREFIX) or
            f"number={sum(1 for x in t if x.startswith(rq))} " not in line],
         "requests of the protocol's"),
        ("a :21 line after :14", lambda t: [
            line for line in t if line != t[nth(t, rt, -1)]] +
         [t[nth(t, rt, -1)]], "after :14"),
        ("a VS domain's last rights after its stop line", lambda t: move(
            t, "BE_MVP:12 DOMAIN_SHUTDOWN hart=" + t[nth(t, rt, -1)].split(
                "hart=")[1].split()[0], rq), "after its stop line"),
        ("a denial's kind not the state's in force", lambda t: [
            line.replace("kind=unmapped", "kind=read-only")
            if line.startswith(DENY_PREFIX) else line for line in t],
         "which gives"),
        ("a denial before its rights, judged by the earlier state",
         early, "which gives"),
        ("a denial's seq skipped", lambda t: edit(t, DENY_PREFIX, "seq=1",
                                                  "seq=2"),
         "seq, injected cause, or htval"),
        ("a rights line on another hart", lambda t: edit(
            t, rt, "hart=", "hart=7"), "which no binding has"),
        ("a step's record and rights repeated", lambda t: t[:nth(
            t, rt) + 1] + t[nth(t, rc):nth(t, rt) + 1] + t[nth(t, rt) + 1:],
         "is not the last REQUEST's"),
        ("a record's change another's", lambda t: edit(
            t, rc, "change=1 ", "change=2 "), "is not the last REQUEST's"),
        ("a record's number another's", lambda t: edit(
            t, rc, "number=1 ", "number=2 "), "is not the last REQUEST's"),
        ("the last step's record and rights missing", lambda t: [
            line for at, line in enumerate(t) if at not in (
                nth(t, rc, -1), nth(t, rt, -1))],
         "requests of the protocol's"),
        ("a malformed denial", lambda t: edit(
            t, DENY_PREFIX, "kind=", "sort=", -1), "names no binding's"),
        ("a denial on another hart", lambda t: edit(
            t, DENY_PREFIX, "hart=", "hart=7", -1), "names no binding's"),
        ("a denial outside the pages", lambda t: edit(
            t, DENY_PREFIX, "gpa=0x84000000 htval=0x21000000",
            "gpa=0x85000000 htval=0x21400000"), "which gives None"),
        ("a load's denial with a store's injected cause", lambda t: edit(
            t, DENY_PREFIX, "injected=0x5", "injected=0x7"),
         "seq, injected cause, or htval"),
        ("a denial's htval not its gpa's", lambda t: edit(
            t, DENY_PREFIX, "htval=0x21000000", "htval=0x21000004"),
         "seq, injected cause, or htval"),
        # Each against its guest's account.
        ("a denial in its page, not at its address", lambda t: edit(
            t, DENY_PREFIX, "gpa=0x84000000 htval=0x21000000",
            "gpa=0x84000010 htval=0x21000004"), "which gives None"),
        ("a load's denial with lw's htinst", lambda t: edit(
            t, DENY_PREFIX, "htinst=0x3303", "htinst=0x2303"), "or sepc"),
        ("a denial's stval not its map line's va", lambda t: edit(
            t, DENY_PREFIX, "stval=0x9000", "stval=0x9008"), "or sepc"),
        ("a load's denial at the store's pc", lambda t: edit(
            t, DENY_PREFIX, "sepc=0x100", "sepc=0x200"), "or sepc"),
        ("a denial before its VS domain's :10", lambda t: move(
            t, DENY_PREFIX, "BE_MVP:10"), "is not between"),
        ("a denial after its VS domain's stop line", lambda t: move(
            t, DENY_PREFIX, "BE_MVP:14"), "is not between"),
        ("G1 with no :10", lambda t: t[:2] + t[3:], "is not between"),
        ("G1 with no map line", lambda t: [line for line in t
                                           if not line.startswith(g1 + "map")],
         "or sepc"),
        ("no stop lines", lambda t: [line for line in t if not line.startswith(
            "BE_MVP:12 ")], "after its stop line"),
        ("a VS domain's denials at two vstvecs", lambda t: edit(
            t, DENY_PREFIX, "vstvec=0x0", "vstvec=0x40"), "vstvec"),
        ("its denials' vstvec in Vectored mode", lambda t: [
            line.replace("vstvec=0x0", "vstvec=0x1") for line in t], "vstvec"),
        ("its account's end at a later round", lambda t: edit(
            t, g1 + "end", " r=", " r=1"), "account shows"),
        ("its account's refused stores not its denials'", lambda t: edit(
            t, g1 + "store", "refused", "ok"), "account shows"),
        ("a cut account's last refused line with no denial", lambda t: edit([
            line for line in t if not line.startswith(g0 + "end")], g0 +
            "load", "ok value=0", "refused", -1), "at least"),
        # No finding: an account cut before its end line, or of more than 40
        # changes, is held to at least the refused rounds that its lines show.
        ("an account cut before its end line", lambda t: [
            line for line in t if not line.startswith(g1 + "end")], None),
        ("an account of 41 changes or more", lambda t: edit(edit(
            t, g1 + "store", "refused", "ok"), g1 + "end", "changes=",
            "changes=4"), None),
    ]
    cases = []
    for label, expect in (
            ("three states, three changes", remap_expect(
                [[("allowed", "allowed"), ("unmapped", "unmapped")],
                 [("unmapped", "unmapped"), ("allowed", "read-only")],
                 [("allowed", "read-only"), ("allowed", "read-only")]],
                [(0, 1, 100, [(0, "withdraw"), (1, "give")]),
                 (1, 2, 200, [(0, "give")]),
                 (2, 0, 300, [(1, "withdraw"), (0, "give")])], 0)),
            ("two states, one change of one step", remap_expect(
                [[("allowed", "allowed"), ("unmapped", "unmapped")],
                 [("allowed", "allowed"), ("allowed", "read-only")]],
                [(0, 1, 50, [(1, "give")])], 1))):
        texts = remap_run(expect)
        found = remap_judge(expect, texts)
        cases.append((f"{label}: a passing run", not found, found))
        # A denial of the old state may print between a VS domain's RECORD
        # and its RIGHTS lines: it is judged by the old state.
        found = remap_judge(expect, move(texts, DENY_PREFIX + "hart=2 "
                                         "domain=1 seq=2 ", rt + " domain=1"))
        cases.append((f"{label}: an old state's denial between a record and "
                      f"its rights", not found, found))
        for name, mutate, wanted in mutations:
            try:
                mutated = mutate(texts)
            except (IndexError, StopIteration):
                continue
            if mutated == texts:
                continue
            found = remap_judge(expect, mutated)
            cases.append((f"{label}: {name}", not found if wanted is None
                          else any(wanted in item for item in found), found))
        # With no map line, one finding for each of G1's DENY lines.
        found = remap_judge(expect, [line for line in texts
                                     if not line.startswith(g1 + "map")])
        cases.append((f"{label}: G1 with no map line, a finding for each "
                      f"of its DENY lines", sum("G1's" in item and "or sepc" in
                                                item for item in found) ==
                      sum(line.startswith(DENY_PREFIX + "hart=2 ")
                          for line in texts) > 0, found))
        # The bound's failure: a request with no record, after both
        # shutdowns, is admitted where the run is declared to fail.
        failing = dict(expect, outcome={"fail": "tick"})
        cut = texts[:nth(texts, rc, -1)]
        cut = [line for line in cut if not line.startswith("BE_MVP:12 ")]
        cut[nth(cut, rq, -1):nth(cut, rq, -1)] = texts[-3:-1]
        found = remap_judge(failing, cut)
        cases.append((f"{label}: a request after both shutdowns, in a run "
                      f"that fails at the bound", not found, found))
    # Its DETAIL forms for their classes, in its runs alone; a form of one
    # of its classes is refused in another of its classes.
    remap = remap_expect([[("allowed", "allowed")] * 2], [], 0)
    another = {"domains": [{"hart": 1}, {"hart": 2}]}
    bound = "BE_MVP:DETAIL domain=1 hart=2 request number=4 waited=9"
    take = ("BE_MVP:DETAIL domain=0 hart=1 record check=3 number=2 "
            "value=0x0 wanted=0x40")
    for klass, text, wanted in (
            ("tick", bound, 0),
            ("tick", "BE_MVP:DETAIL domain=0 hart=1 request state=7 "
                     "number=1 served=0 states=3", 0),
            ("ring", take, 0),
            ("gstage", "BE_MVP:DETAIL states check=4 state=1 domain=0 "
                       "page=0 value=0x1 wanted=0x2", 0),
            ("ring", bound, 1), ("tick", take, 1)):
        for name, expect, count in (("remap's", remap, wanted),
                                    ("another image's", another, 1)):
            found = []
            detail_findings(klass, {"fail": klass}, Line(1, text), expect,
                            None, found)
            cases.append((f"a {klass} DETAIL {text[14:40]!r} in {name} run",
                          len(found) == count, found))
    # A role's round lines and its list's round templates pair one to one,
    # on remap's shapes: a first-round template beside the general one of
    # its kind and result, both of which match the first-round line. The
    # reader's list holds its first-round template last, so that the
    # pairing, not the list's order, decides; the lines are the
    # templates', in the guest's order.
    shapes = {0: ("map va=<x> load_pc=<x> store_pc=<x>",
                  "load r=1 ok value=0 seen=0 t_ms=<t>",
                  "store r=1 ok stored=1 seen=0 t_ms=<t>",
                  "load r=<n> refused seen=0 t_ms=<t>",
                  "store r=<n> refused stored=<n> seen=0 t_ms=<t>",
                  "load r=<n> ok value=<n> seen=0 t_ms=<t>",
                  "store r=<n> ok stored=<n> seen=0 t_ms=<t>",
                  "end how=changes r=<n> changes=<n> seen=0 stored=<n> "
                  "t_ms=<t>"),
              1: ("map va=<x> load_pc=<x> store_pc=none",
                  "load r=1 refused seen=0 t_ms=<t>",
                  "load r=<n> ok value=<n> seen=0 t_ms=<t>",
                  "load r=<n> refused seen=0 t_ms=<t>",
                  "end how=changes r=<n> changes=<n> seen=0 stored=none "
                  "t_ms=<t>")}
    shapes = {domain: ["MVPINIT 21 REMAP " + text for text in texts]
              for domain, texts in shapes.items()}
    own = dict(remap, domain_placeholders={"<x>": HEX, "<n>": DEC},
               domain_lines={"0": shapes[0], "1": shapes[1][:1] + shapes[
                   1][2:4] + shapes[1][1:2] + shapes[1][4:]})
    writer, reader = ([re.sub(r"<[nt]>", "9", text.replace("<x>", "0x9"))
                       for text in shapes[domain]] for domain in (0, 1))
    for name, domain, texts, prefix, wanted in (
            ("the reader's", 1, reader, False, 0),
            ("the writer's", 0, writer, False, 0),
            ("the writer's, its first refused pair the other way", 0,
             writer[:3] + writer[4:2:-1] + writer[5:], False, 0),
            ("one too many", 1, reader[:3] + reader[2:], False, 1),
            ("one missing", 1, reader[:2] + reader[3:], False, 1),
            ("a first-round line of another round", 1, reader[:1] + [
                reader[1].replace("r=1 ", "r=5 ")] + reader[2:], False, 1),
            ("one that no template matches", 1, reader[:2] + [
                reader[2].replace("seen=0", "seen=1")] + reader[3:], False, 1),
            ("one before its map line", 1, reader[1::-1] + reader[2:],
             False, 1),
            ("one after its end line", 1, reader[:3] + reader[4:] +
             reader[3:4], False, 1),
            ("cut after its first round, under prefix", 1, reader[:2], True,
             0),
            ("one with no template of its own, under prefix", 1,
             reader[:3] + reader[2:3], True, 1)):
        found = domain_findings(domain, [Line(at, text) for at, text in
                                         enumerate(texts, 1)], own, pins,
                                False, prefix)
        cases.append((f"a role's round lines: {name}", bool(found) ==
                      bool(wanted), found))
    contract = LOG.derived_contract({"schema": "be-mvp-expect-v5",
                                     "outcome": {"pass": True}})
    cases.append(("the log's sequence, a scenario's with no secret",
                  contract == LOG.derived_contract(
                      {"schema": "be-mvp-expect-v2",
                       "outcome": {"pass": True}}), contract))
    return cases


# M18-3b: a stand-in launch register for each VS domain of the synthetic
# restart stream (restart's own values are none of these).
RESTART_SELF_LAUNCH = ("a1" * 32, "b2" * 32)


def restart_expect(restartable=(1,)):
    """M18-3b: a synthetic restart expectation for the self-test: two VS
    domains on harts 1 and 2, VS domain 1 restarted by its own cold reboot
    twice (runs 1 to 3); RESTARTABLE, the VS domains that may be."""
    def row(template):
        return {"template": template, "regex": "^" + re.escape(
            template).replace(re.escape("<T>"), HEX) + "$"}
    return {
        "domains": [{"hart": 1}, {"hart": 2}],
        "counters": {"exits": {"min": 1, "max": 99}, "ipi": {"exact": 0},
                     "time": {"exact": 0}, "srst": {"exact": 1},
                     "refused": {"exact": 0}},
        "exit_sum": ["sbi", "denials"], "outcome": {"pass": True},
        "mgmt": {"1": [{"line": row(
            f"BE_MVP:MGMT hart=2 domain=1 run={run} seq=1 fid=reboot "
            f"type=cold target=1 target_run={run + 1} result=0 "
            f"target_state=restarted ticks=<T> service=<T>")}
            for run in (1, 2)]},
        "restart": {"restartable": [{"domain": domain}
                                    for domain in restartable]},
        "domain_control_lines": {str(domain): [row(
            f"BE_MVP:11 TICK_PROBE hart={domain + 1} domain={domain} "
            f"sent=<T> received=<T> answered=<T> spv=1")]
            for domain in (0, 1)}}


def restart_stream():
    """A passing synthetic stream for restart_expect(): hart 0's lines and
    its guests' (with their prefixes) in order; VS domain 1's three runs,
    each a beat and a denial."""
    def probe(domain, at):
        return (f"BE_MVP:11 TICK_PROBE hart={domain + 1} domain={domain} "
                f"sent={at:#x} received={at + 1:#x} answered={at + 1:#x} "
                f"spv=1")
    out = [f"BE_MVP:06 LAUNCH domain={domain} hart={domain + 1} "
           f"register={RESTART_SELF_LAUNCH[domain]} expected=match "
           f"ticks=0x10" for domain in (0, 1)]
    out += [f"BE_MVP:10 DOMAIN_ENTERED hart={domain + 1} domain={domain} "
            f"pc=0x80200000 a0=0x0 a1=0x83e00000 ticks=0x100"
            for domain in (0, 1)]
    out += [probe(0, 0x110), probe(1, 0x110)]
    for run in (1, 2, 3):
        out += ["BE_MVP_G1: MVPINIT 22 RESTART beat n=1 count=1 time=1",
                "BE_MVP_G1: MVPINIT 08 DENIED n=1 kind=store "
                "gpa=0x84000000 error=1"]
        if run == 3:
            return out
        base = 0x1000 * run
        out += [f"BE_MVP:MGMT hart=2 domain=1 run={run} seq=1 fid=reboot "
                f"type=cold target=1 target_run={run + 1} result=0 "
                f"target_state=restarted ticks={base:#x} service=0x1",
                f"{RESTARTED_PREFIX}hart=2 domain=1 run={run + 1} by=1 "
                f"exits=9 sbi=8 ipi=0 tick=2 base=1 time=0 dbcn_write=4 "
                f"dbcn_read=1 dbcn_byte=0 srst=0 refused=0 lines=2 take=0 "
                f"ring_peak=0x20 entered={base + 5:#x} dropped=0x0 "
                f"notices=none taken={base + 1:#x} cleared={base + 2:#x} "
                f"placed={base + 3:#x} hashed={base + 4:#x} "
                f"sha256={RESTART_SELF_LAUNCH[1]} ticks={base + 6:#x}",
                probe(1, base + 0x10)]
    return out


def restart_judge(expect, texts):
    """restart_findings() on TEXTS, hart 0's lines and its guests' in
    order, as evaluate() reads them (restart_lines() out of the walk):
    (findings, facts, runs)."""
    capture, state, restarts, runs = restart_parts(texts)
    facts = {}
    findings = restart_findings(capture, state, expect, [
        line for line in capture.monitor if line.text.startswith(
            MGMT_PREFIX)], restarts, runs, facts)
    return findings, facts, runs


def restart_parts(texts):
    """TEXTS read as evaluate() reads a capture: (capture, state, the
    lines out of the walk, each VS domain's runs)."""
    lines = [Line(number, text) for number, text in enumerate(texts, 1)]
    monitor = [line for line in lines if not line.text.startswith(
        "BE_MVP_G")]
    capture = argparse.Namespace(monitor=monitor, domains=[
        [Line(line.number, line.text[11:]) for line in lines
         if line.text[:11] == f"BE_MVP_G{domain}: "] for domain in (0, 1)])
    restarts = restart_lines(monitor)
    out = {line.number for line in restarts}
    state = argparse.Namespace(sequence=[
        (key_of(line.text), line) for line in monitor
        if line.number not in out and re.match(r"BE_MVP:1[02] ",
                                               line.text)])
    state.matched = dict(reversed(state.sequence))
    return capture, state, restarts, restart_runs(capture, restarts)


def restart_cases():
    """M18-3b's restart rules (restart_findings(), and the walk's and the
    runs' helpers), each on a synthetic stream (restart_stream()): it
    passes, and each rule's smallest edit fails for its own finding:
    (name, ok, detail) each."""
    def nth(texts, prefix, index=0):
        return [at for at, text in enumerate(texts)
                if text.startswith(prefix)][index]

    def edit(texts, prefix, old, new, index=0):
        out = list(texts)
        at = nth(out, prefix, index)
        out[at] = out[at].replace(old, new, 1)
        return out

    def drop(texts, prefix, index=0):
        out = list(texts)
        del out[nth(out, prefix, index)]
        return out

    def add(texts, before, line, index=0):
        out = list(texts)
        out.insert(nth(out, before, index), line)
        return out
    mg, rs, tp = MGMT_PREFIX, RESTARTED_PREFIX, "BE_MVP:11 TICK_PROBE "
    base, expect = restart_stream(), restart_expect()
    findings, facts, runs = restart_judge(expect, base)
    cases = [("the synthetic stream passes", not findings and
              facts == {"restarts": "2", "notices": "0"} and
              [len(run) for run in runs[1]]
              == [2, 2, 2] and [lines for _, lines in runs[0]] ==
              [[]], (findings, facts))]
    mutations = [
        ("a malformed DOMAIN_RESTARTED", lambda t: edit(t, rs, "by=1 ",
                                                        "by=x "),
         None, "malformed DOMAIN_RESTARTED"),
        ("a malformed BE_MVP:RUN", lambda t: add(
            t, rs, "BE_MVP:RUN hart=2 domain=1 record=x run=1 held=0"),
         None, "malformed BE_MVP:RUN"),
        ("a BE_MVP:RUN in a passing run", lambda t: add(
            t, rs, "BE_MVP:RUN hart=2 domain=1 record=1 run=1 held=0"),
         None, "a BE_MVP:RUN line in a run that passes"),
        ("a malformed BE_MVP:MGMT", lambda t: edit(t, mg, "result=0 ",
                                                   "result=x "),
         None, "malformed BE_MVP:MGMT"),
        ("a restarted request with no DOMAIN_RESTARTED after it",
         lambda t: add(t, rs, "BE_MVP:RUN hart=2 domain=1 record=1 run=1 "
                       "held=0"), None, "no DOMAIN_RESTARTED follows"),
        ("a DOMAIN_RESTARTED by another requester", lambda t: edit(
            t, rs, "by=1 ", "by=0 "), None, "not its request's target"),
        ("a DOMAIN_RESTARTED after a request that restarted nothing",
         lambda t: edit(t, mg, "target_state=restarted",
                        "target_state=running"), None,
         "follows no restarted request"),
        ("a request more than the expectation's", lambda t: add(
            t, rs, t[nth(t, mg, 1)], 1), None, "3 BE_MVP:MGMT lines, 2"),
        ("a request's seq not the expectation's", lambda t: edit(
            t, mg, "seq=1 ", "seq=2 ", 1), None, "is not 'BE_MVP:MGMT"),
        ("a request of a VS domain that the expectation names none of",
         lambda t: add(t, tp, t[nth(t, mg)].replace(
             "hart=2 domain=1 ", "hart=1 domain=0 ")), None,
         "where the expectation names no request"),
        ("a restart of a VS domain that is not restartable",
         lambda t: t, restart_expect(()), "not restartable"),
        ("a restarted run's TICK_PROBE gone", lambda t: drop(t, tp, 2),
         None, "1 TICK_PROBE lines after its first run's, for 2 restarts"),
        ("a restarted run's TICK_PROBE before its run", lambda t: add(
            drop(t, tp, 2), mg, t[nth(t, tp, 2)]), None,
         "run 2's TICK_PROBE is not of its run"),
        ("a restarted run's TICK_PROBE in the next run", lambda t: add(
            drop(t, tp, 2), tp, t[nth(t, tp, 2)], 2), None,
         "run 2's TICK_PROBE is not of its run"),
        ("a restarted run's TICK_PROBE of another hart", lambda t: edit(
            t, tp, "hart=2 ", "hart=1 ", 2), None,
         "run 2's TICK_PROBE is not of its run"),
        ("a DOMAIN_RESTARTED of another hart", lambda t: edit(
            t, rs, "hart=2 ", "hart=1 "), None, "not hart 2's run 2"),
        ("a DOMAIN_RESTARTED of another run", lambda t: edit(
            t, rs, "run=3 ", "run=4 ", 1), None, "not hart 2's run 3"),
        ("a restart's sha256 not its launch register", lambda t: edit(
            t, rs, "sha256=b2", "sha256=c3"), None,
         "is not its launch register"),
        ("a restart with a notice", lambda t: edit(
            t, rs, "notices=none", "notices=g0"), None, "notices=g0"),
        ("a restart that dropped a notice", lambda t: edit(
            t, rs, "dropped=0x0", "dropped=0x1"), None, "dropped=0x1"),
        ("a restart's lines not its run's", lambda t: edit(
            t, rs, "lines=2 ", "lines=3 "), None,
         "lines=3 is not the 2 lines of run 1"),
        ("a restart's exits not sbi + denials", lambda t: edit(
            t, rs, "exits=9 ", "exits=10 "), None,
         "exits=10 is not sbi + denials = 9"),
        ("a restart's counter outside its rule", lambda t: edit(
            t, rs, "time=0 ", "time=1 "), None, "time=1, expected exactly 0"),
        ("a restart's srst not 0", lambda t: edit(
            t, rs, "srst=0 ", "srst=1 "), None, "srst=1, expected exactly 0"),
        ("a restart's refused not its run's", lambda t: edit(
            t, rs, "refused=0 ", "refused=1 ", 1), None,
         "refused=1, expected exactly 0"),
        ("a restart's steps out of order", lambda t: edit(
            t, rs, "placed=0x1003", "placed=0x1001"), None,
         "its stamps are not in order"),
        ("a restart's taken before its run's entry", lambda t: edit(
            t, rs, "taken=0x2001", "taken=0x1005", 1), None,
         "its stamps are not in order"),
        ("a restart's ring_peak above half the ring", lambda t: edit(
            t, rs, "ring_peak=0x20", f"ring_peak={RING_PEAK_BUDGET + 1:#x}"),
         None, "is above half the ring"),
        ("a DOMAIN_RESTARTED of no VS domain's run", lambda t: add(
            t, tp, t[nth(t, rs)].replace("hart=2 domain=1 ",
                                         "hart=2 domain=7 "), 3),
         None, "DOMAIN_RESTARTED of no run")]
    for name, change, other, wanted in mutations:
        found, _, _ = restart_judge(other or expect, change(base))
        cases.append((name, any(wanted in finding for finding in found),
                      found[:3]))
    # A failure's prefix VS domain (a test row's): its last run may end
    # before its TICK_PROBE, no earlier one; and a row that names the
    # finding launch-register has it found, and no finding of it.
    prefixed = dict(expect, outcome={"fail": "restart",
                                     "prefix_domains": [0, 1]})
    named = dict(expect, restart_test={"row": "x", "capture": [
        "launch-register"]})
    # A test row's refused counter for each run (restart_test.refused),
    # not its last run's (counters).
    scripted = dict(expect, counters=dict(expect["counters"], refused={
        "exact": 5}), restart_test={"row": "x", "refused": {"1": [{
            "exact": 0}, {"exact": 2}]}})
    final = sum(1 for text in base if text.startswith(tp)) - 1
    for name, other, texts, wanted in (
            ("a prefix domain's last run without its TICK_PROBE", prefixed,
             drop(base, tp, final), None),
            ("a prefix domain's earlier run without its TICK_PROBE",
             prefixed, drop(base, tp, 2), "run 2's TICK_PROBE is not of"),
            ("a last run without its TICK_PROBE, no prefix", expect,
             drop(base, tp, final), "1 TICK_PROBE lines after its first"),
            ("a prefix domain without two TICK_PROBEs", prefixed, drop(drop(
                base, tp, final), tp, 2), "0 TICK_PROBE lines after its"),
            ("the named launch-register finding", named, edit(
                base, rs, "sha256=b2", "sha256=c3"), None),
            ("the named launch-register finding absent", named, base,
             "launch-register is not in the capture"),
            ("each run's refused, a test row's", scripted, edit(
                base, rs, "refused=0 ", "refused=2 ", 1), None),
            ("a run's refused not its own, a test row's", scripted, base,
             "refused=0, expected exactly 2"),
            ("a run that the row's script has not", dict(
                scripted, restart_test={"row": "x", "refused": {"1": [{
                    "exact": 0}]}}), base,
             "refused=0 has no rule that holds it"),
            ("a refused rule that names the VS domain not", dict(
                expect, counters=dict(expect["counters"], refused={
                    "0": {"exact": 0}})), base,
             "refused=0 has no rule that holds it")):
        found, _, _ = restart_judge(other, texts)
        cases.append((name, not found if wanted is None else any(
            wanted in finding for finding in found), found[:3]))
    # M18-3f (5.3, row 16): a hook-* finding, admitted by name on its
    # hooked hart's own line alone (hook_admits()): hook-mgmt's request
    # line with the hook's bits, and hook-notice's NOTICE that no
    # DOMAIN_RESTARTED named, each hart 0's; each refused in a row that
    # names it not, that hooks no hart, or whose hooked hart is another
    # (hart 0 honest); and a named one that no line needs (hook_findings()).
    first = base[nth(base, mg)]
    due = first.replace(" result=", " bits=0x1 result=")
    lied = dict(expect, mgmt=dict(expect["mgmt"], **{"1": [dict(
        expect["mgmt"]["1"][0], bits=1, line={
            "template": due, "regex": "^" + re.escape(due) + "$"})] +
        expect["mgmt"]["1"][1:]}))

    def marked(document, names, hooked=None):
        mark = {"row": "x", "capture": names}
        if hooked is not None:
            mark["hooked"] = hooked
        return dict(document, restart_test=mark)
    notice = ("BE_MVP:NOTICE hart=1 domain=0 run=1 from=1 from_run=1 "
              "bits=0x8000000000000000 result=pending ticks=0x10 "
              "service=0x1")
    told = add(base, mg, notice)
    for name, other, texts, wanted, admitted in (
            ("hook-mgmt, hart 0 hooked", marked(lied, ["hook-mgmt"], 0),
             edit(base, mg, " result=", " bits=0x3 result="), None,
             "hook-mgmt: "),
            ("hook-mgmt, a row that names it not", marked(lied, [], 0),
             edit(base, mg, " result=", " bits=0x3 result="), " is not ",
             None),
            ("hook-mgmt, a row that hooks no hart", marked(
                lied, ["hook-mgmt"]), edit(
                    base, mg, " result=", " bits=0x3 result="), " is not ",
             None),
            ("hook-mgmt, hart 1 hooked, hart 0's line honest", marked(
                lied, ["hook-mgmt"], 1), edit(
                    base, mg, " result=", " bits=0x3 result="), " is not ",
             None),
            ("hook-mgmt, bits without the request's", marked(
                lied, ["hook-mgmt"], 0), edit(
                    base, mg, " result=", " bits=0x2 result="), " is not ",
             None),
            ("hook-mgmt, the hook's bits and another field", marked(
                lied, ["hook-mgmt"], 0), edit(edit(
                    base, mg, " result=", " bits=0x3 result="), mg,
                    "result=0 ", "result=-4 "), " is not ", None),
            ("hook-notice, hart 0 hooked", marked(expect, ["hook-notice"],
                                                  0), told, None,
             "hook-notice: "),
            ("hook-notice, a row that hooks no hart", marked(
                expect, ["hook-notice"]), told,
             "a NOTICE that no DOMAIN_RESTARTED named", None),
            ("hook-notice, hart 1 hooked, hart 0's line honest", marked(
                expect, ["hook-notice"], 1), told,
             "a NOTICE that no DOMAIN_RESTARTED named", None)):
        found, facts, _ = restart_judge(other, texts)
        cases.append((name, (not found if wanted is None else any(
            wanted in finding for finding in found)) and (
                admitted is None) == ("admitted" not in facts) and (
                    admitted is None or admitted in facts["admitted"]),
                      (found[:3], facts.get("admitted"))))
    # hook-exits: VS domain 0's hart (1) hooked, its two hook requests.
    hooks = dict(expect["mgmt"], **{"0": [{"hook": True}] * 2})
    # Its two hook rows and a row of its script (no hook key).
    mixed = dict(expect["mgmt"], **{"0": [{"hook": True}] * 2 + [{}]})
    for name, other, domain, hart, exits, admitted in (
            ("hook-exits, two hook rows and a script row, short of 2",
             marked(dict(expect, mgmt=mixed), ["hook-exits"], 1), 0, 1,
             135, True),
            ("hook-exits, two hook rows and a script row, short of 3",
             marked(dict(expect, mgmt=mixed), ["hook-exits"], 1), 0, 1,
             134, False),
            ("hook-exits, the hooked hart's own line", marked(dict(
                expect, mgmt=hooks), ["hook-exits"], 1), 0, 1, 135, True),
            ("hook-exits, short of its requests by one more", marked(dict(
                expect, mgmt=hooks), ["hook-exits"], 1), 0, 1, 134, False),
            ("hook-exits, the honest hart's line", marked(dict(
                expect, mgmt=dict(hooks, **{"1": [{"hook": True}] * 2})),
                ["hook-exits"], 1), 1, 2, 135, False),
            ("hook-exits, a row that hooks no hart", marked(dict(
                expect, mgmt=hooks), ["hook-exits"]), 0, 1, 135, False),
            ("hook-exits, a row that names it not", marked(dict(
                expect, mgmt=hooks), [], 1), 0, 1, 135, False)):
        facts = {}
        found = exits_findings(other, domain, hart, exits, 137,
                               ["sbi", "denials"], facts)
        cases.append((name, (not found) == admitted == (
            "hook-exits: " in facts.get("admitted", "")) and (
                admitted or found == [f"G{domain}'s BE_MVP:12: exits="
                                      f"{exits} is not sbi + denials = "
                                      f"137"]), (found, facts)))
    cases.append(("a named hook-* finding that no line needs", hook_findings(
        marked(expect, ["launch-register", "hook-exits"], 1), {}) == [
            "the row's capture finding hook-exits is not in the capture"],
                  "hook_findings()"))
    cases.append(("a named hook-* finding admitted", not hook_findings(
        marked(expect, ["hook-exits"], 1), {"admitted": "hook-exits: x"}),
                  "hook_findings()"))
    # M18-3f (5.3, row 16): a run that hart 0 failed for a record of
    # another run: its outcome's BE_MVP:RUN line, right before its FAIL
    # line.
    run = "BE_MVP:RUN hart=2 domain=1 record=1 run=1 held=0"
    held = dict(expect, outcome=dict(expect["outcome"], run_line=run))
    for name, other, texts, wanted, unwanted in (
            ("the outcome's RUN line before its FAIL line", held,
             base + [run, "BE_MVP:FAIL run"], None,
             "a BE_MVP:RUN line"),
            ("the outcome's RUN line, the log's line between", held,
             base + [run, "BE_MVP:20 REGISTERS at=terminal",
                     "BE_MVP:FAIL run"], None, "a BE_MVP:RUN line"),
            ("the outcome's RUN line, a line between", held,
             base + [run, "BE_MVP:15 FOCUS", "BE_MVP:FAIL run"],
             "is not the line before its FAIL line", None),
            ("the outcome's RUN line, another's", held, base + [
                run.replace(" record=1 ", " record=2 "), "BE_MVP:FAIL run"],
             "a BE_MVP:RUN line in a run that passes", None),
            ("a RUN line that the outcome declares not", expect,
             base + [run, "BE_MVP:FAIL run"],
             "a BE_MVP:RUN line in a run that passes", None)):
        found, _, _ = restart_judge(other, texts)
        cases.append((name, (wanted is None or any(
            wanted in finding for finding in found)) and (
                unwanted is None or not any(unwanted in finding
                                            for finding in found)),
                      found[:3]))
    # A prefix VS domain's last run's denials (restart_denial_findings()), a
    # prefix of its expected ones; any other run's, all of them.
    deny = ("BE_MVP:DENY hart=2 domain=1 seq=1 kind=read-only cause=0x17 "
            "injected=0x7 gpa=0x84000ff8 htval=0x210003fe htinst=0x3023 "
            "stval=0x3f8648dff8 sepc=0x16934 vsstatus=0x200000022 "
            "vstvec=0xffffffff8011ba30 ticks=0x24668e service=0x3f")
    report = ("MVPINIT 08 DENIED n=1 kind=store gpa=0x84000ff8 "
              "va=0x3f8648dff8 pc=0x16934 signo=11 code=2 observed=1 "
              "unchanged=1")
    denied = dict(expect, denials={"1": [{
        "access": "store", "cause": 23, "gpa": "0x84000ff8", "htval":
        "0x210003fe", "injected": 7, "kind": "read-only", "seq": 1, "line": {
            "template": deny, "regex": "^" + re.escape(deny) + "$"}}]})
    reported = []
    for text in base:
        if text.startswith("BE_MVP_G1: MVPINIT 08 "):
            text = "BE_MVP_G1: " + report
            reported.append(deny)
        reported.append(text)
    cut = drop(drop(reported, "BE_MVP_G1: MVPINIT 08 ", 2), deny, 2)
    for name, other, texts, wanted in (
            ("each run's denials", denied, reported, None),
            ("a prefix domain's last run without its denial", dict(
                denied, outcome=prefixed["outcome"]), cut, None),
            ("a last run without its denial, no prefix", denied, cut,
             "G1 run 3: "),
            ("a prefix domain's earlier run without its denial", dict(
                denied, outcome=prefixed["outcome"]), drop(drop(
                    reported, "BE_MVP_G1: MVPINIT 08 ", 1), deny, 1),
             "G1 run 2: ")):
        capture, state, _, runs = restart_parts(texts)
        found, _ = restart_denial_findings(capture, state, other, [
            line for line in capture.monitor if line.text.startswith(
                DENY_PREFIX)], {}, runs)
        cases.append((f"the denials: {name}", not found if wanted is None
                      else any(finding.startswith(wanted) for finding in
                               found), found[:3]))
    # A shutdown counter's rule for each VS domain ({"0": rule, ...}, a
    # test row's refused): each VS domain's line held to its own.
    shut = argparse.Namespace(sequence=[], matched={("BE_MVP:12", n): Line(
        n + 1, f"BE_MVP:12 DOMAIN_SHUTDOWN hart={n + 1} domain={n} exits=1 "
        f"sbi=1 ipi=0 tick=1 base=1 time=0 dbcn_write=0 dbcn_read=0 "
        f"dbcn_byte=0 srst=1 refused={2 * n} lines=0 take=0 ring_peak=0x10 "
        f"entered=0x1 ticks=0x2") for n in (0, 1)})
    for rule, wanted in (({"0": {"exact": 0}, "1": {"exact": 2}}, []),
                         ({"0": {"exact": 2}, "1": {"exact": 0}},
                          ["G0", "G1"]), ({"exact": 0}, ["G1"]),
                         ({"0": {"exact": 0}}, ["G1"])):
        found = []
        shutdown_findings(shut, argparse.Namespace(domains=[[], []]), dict(
            expect, counters=dict(expect["counters"], refused=rule)),
            1 << 40, found, {})
        got = sorted(finding[:2] for finding in found
                     if " refused=" in finding)
        cases.append((f"the refused counter by {rule}", got == wanted,
                      found[:3]))
    # M18-3c: a VS domain terminated in a run that a restart began: its
    # interval from that run's entry (restart_last()'s), as hart 0's
    # overlap takes it, not from its first.
    ended = argparse.Namespace(sequence=[], matched={key: Line(n, text) for
                                                     n, (key, text) in
                                                     enumerate((
        (("BE_MVP:10", 0), "BE_MVP:10 DOMAIN_ENTERED hart=1 domain=0 "
         "pc=0x80200000 a0=0x0 a1=0x83e00000 ticks=0x100"),
        (("BE_MVP:10", 1), "BE_MVP:10 DOMAIN_ENTERED hart=2 domain=1 "
         "pc=0x80200000 a0=0x0 a1=0x83e00000 ticks=0x110"),
        (("BE_MVP:12", 1), f"BE_MVP:12 DOMAIN_TERMINATED hart=2 domain=1 "
         f"by=0 exits=3 sha256={RESTART_SELF_LAUNCH[1]} ticks=0x8000"),
        (("BE_MVP:12", 0), "BE_MVP:12 DOMAIN_SHUTDOWN hart=1 domain=0 "
         "exits=1 sbi=1 ipi=0 tick=1 base=1 time=0 dbcn_write=0 dbcn_read=0 "
         "dbcn_byte=0 srst=1 refused=0 lines=0 take=0 ring_peak=0x10 "
         "entered=0x100 ticks=0x9000"),
        (("BE_MVP:13", None), "BE_MVP:13 RUN_COMPLETE domains=2 records=0 "
         "wakes=1 idle_ticks=0x0 overlap_ticks=0x3000 ticks=0x9100")), 1)})
    for name, last, wanted in (
            ("its last run's entry", {1: (0, 0x5000, 0, 0)}, False),
            ("its first entry, not restarted", {}, True)):
        found = []
        shutdown_findings(ended, argparse.Namespace(domains=[[], []]), dict(
            expect, counters=dict(expect["counters"], exits={"min": 1, "max":
                                                             99})), 1 << 40,
            found, {}, last=last)
        cases.append((f"a terminated VS domain's interval: {name}", any(
            "overlap_ticks=0x3000 is not" in finding for finding in found)
            == wanted, found[:3]))
    # M18-3d (4.7): each restart's notices= paired with a later NOTICE of
    # its receiver, its sender and new run, and its restart bit; dropped=
    # within the bindings to its VS domain; take= at least the run's
    # printed takes; every NOTICE named by a restart.
    noted = dict(expect, restart=dict(expect["restart"], bindings=[
        {"from": 0, "to": 1, "bits": "0xffffffff", "restart": "0x0"},
        {"from": 1, "to": 0, "bits": "0xffffffff",
         "restart": "0x8000000000000000"}]))
    ns = NOTICE_PREFIX

    def notice(run, result="pending"):
        return (f"BE_MVP:NOTICE hart=1 domain=0 run=1 from=1 from_run={run} "
                f"bits=0x8000000000000000 result={result} "
                f"ticks={0x1000 * run:#x} service=0x5")
    noticed = []
    for text in base:
        noticed.append(text.replace("notices=none", "notices=g0"))
        if text.startswith(tp) and len([t for t in noticed
                                        if t.startswith(tp)]) > 2:
            noticed.append(notice(len([t for t in noticed
                                       if t.startswith(rs)]) + 1))
    shutdown = ("BE_MVP:12 DOMAIN_SHUTDOWN hart={} domain={} exits=1 sbi=1 "
                "ipi=0 tick=1 base=1 time=0 dbcn_write=0 dbcn_read=0 "
                "dbcn_byte=0 srst=1 refused=0 lines={} take={} "
                "ring_peak=0x10 entered=0x1 ticks=0x9000")
    take = "BE_MVP_G1: MVPINIT 24 TAKE seq=1 time=5 sip=0x2 error=0 bits=0x1"
    done = ("BE_MVP_G1: MVPINIT 23 DONE n=1 fid=5 error=0 value=0x1 expect=0 "
            "ok=1 count=1 time=5")
    taken = add(edit(noticed, rs, "lines=2 ", "lines=3 "), mg, take)
    # 4.7: the run's failure before the receipt (c-canary's: its run 2
    # faults at once), under an expectation as a failing row's: VS
    # domain 1 a prefix VS domain, its one request.
    failing = dict(noted, outcome=dict(noted["outcome"], prefix_domains=[
        1]), mgmt=dict(noted["mgmt"], **{"1": noted["mgmt"]["1"][:1]}))
    cut = drop(noticed, ns)[:nth(drop(noticed, ns), rs) + 1]
    dropping = drop(noticed, ns, 1) + [shutdown.format(1, 0, 0, 0),
                                       notice(3, "not-delivered")]
    for name, other, texts, wanted in (
            ("notices with their NOTICE lines", noted, noticed, None),
            ("a notice named without its NOTICE line", noted,
             drop(noticed, ns), "names g0, and no NOTICE of its run 2"),
            ("a NOTICE that no restart named", noted, edit(
                noticed, rs, "notices=g0", "notices=none"),
             "a NOTICE that no DOMAIN_RESTARTED named"),
            ("a NOTICE before the restart that names it", noted, add(
                drop(noticed, ns), rs, notice(2)),
             "names g0, and no NOTICE of its run 2"),
            ("a notice whose run fails before its receipt", failing,
             cut + ["BE_MVP:FAIL guest-page-fault"], None),
            ("a notice without its NOTICE line, a failure before its "
             "restart", failing, ["BE_MVP:FAIL guest-page-fault"] + cut,
             "names g0, and no NOTICE of its run 2"),
            # The receiver's shutdown between them: its
            # not-delivered line is due.
            ("a notice without its NOTICE line, its receiver's shutdown "
             "before the failure", failing, cut + [
                 shutdown.format(1, 0, 0, 0),
                 "BE_MVP:FAIL guest-page-fault"],
             "names g0, and no NOTICE of its run 2"),
            ("a notice to a receiver without a restart bit", dict(
                noted, restart=dict(noted["restart"], bindings=[
                    dict(row, restart="0x0") for row in
                    noted["restart"]["bindings"]])), noticed,
             "notices=g0 is not, each once and in order"),
            ("a notice named twice", noted, edit(
                noticed, rs, "notices=g0", "notices=g0,g0"),
             "notices=g0,g0 is not, each once and in order"),
            ("a NOTICE of another run of its receiver", noted, edit(
                noticed, ns, "run=1 ", "run=2 "), "not hart 1's run 1"),
            ("a NOTICE of another hart", noted, edit(
                noticed, ns, "hart=1 ", "hart=2 "), "not hart 1's run 1"),
            ("a NOTICE whose bits are not the restart bit", noted, edit(
                noticed, ns, "bits=0x8000000000000000", "bits=0x1"),
             "is not the binding's restart bit"),
            ("a malformed NOTICE", noted, edit(
                noticed, ns, "result=pending", "result=lost"),
             "malformed BE_MVP:NOTICE"),
            ("dropped= within the bindings to its VS domain", noted, edit(
                noticed, rs, "dropped=0x0", "dropped=0xffffffff"), None),
            ("dropped= with a bit that no binding names", noted, edit(
                noticed, rs, "dropped=0x0", "dropped=0x100000000"),
             "holds bits that no binding to G1 names"),
            ("a dropped notice after its receiver's shutdown", noted,
             dropping, None),
            ("a dropped notice before its receiver's shutdown", noted,
             dropping[:-2] + dropping[-1:] + dropping[-2:-1],
             "not-delivered, but not after its receiver's DOMAIN_SHUTDOWN"),
            ("a pending notice after its receiver's shutdown", noted,
             dropping[:-1] + [notice(3)], "pending after its receiver's end"),
            ("a run's printed take within its take=", noted, edit(
                taken, rs, "take=0 ", "take=1 "), None),
            ("a run's take= below its printed takes", noted, taken,
             "take=0 is below the 1 takes that run 1 printed"),
            ("a DONE of fid 5 counted as a take", noted, add(edit(
                noticed, rs, "lines=2 ", "lines=3 "), mg, done),
             "take=0 is below the 1 takes that run 1 printed"),
            ("the last run's shutdown take= below its takes", noted,
             noticed + [take, shutdown.format(2, 1, 3, 0)],
             "DOMAIN_SHUTDOWN take=0 is below the 1 takes"),
            ("the last run's shutdown take= at its takes", noted,
             noticed + [take, shutdown.format(2, 1, 3, 1)], None)):
        found, facts, _ = restart_judge(other, texts)
        cases.append((f"the notices: {name}", (not found and (
            texts is not noticed or facts.get("notices") == "2"))
            if wanted is None else any(wanted in finding
                                       for finding in found), found[:3]))
    # hart 0's records: a notify answered 0 adds its receiver's NOTIFIED;
    # a notice dropped at its receiver's shutdown has no record of its own.
    asked = [Line(1, f"BE_MVP:MGMT hart=1 domain=0 run=1 seq={seq} "
                     f"fid=notify target=1 target_run=1 bits=0x1 "
                     f"result={result} target_state={state} ticks=0x1 "
                     f"service=0x1")
             for seq, result, state in ((1, 0, "running"),
                                        (2, -6, "pending"))]
    cases.append(("the records of notifies and notices", (restart_records(
        asked, []), restart_records(asked, [Line(2, notice(2)), Line(
            3, notice(3, "not-delivered"))])) == (1, 0), asked[0].text))
    # A run's takes in its sbi=, which then holds exits = sbi + denials
    # (restart's sbi_terms with take, as tools/gen-scenario.py gives them).
    taking = dict(expect, sbi_terms=["base", "srst", "take"],
                  counters={"exits": {"min": 1, "max": 99}})
    for name, sbi, wanted in (("its takes in sbi=", 4, False),
                              ("its takes left out of sbi=", 2, True)):
        shut = argparse.Namespace(sequence=[], matched={
            ("BE_MVP:12", 0): Line(1, shutdown.format(1, 0, 0, 2).replace(
                "exits=1 sbi=1 ", f"exits={sbi} sbi={sbi} "))})
        found = []
        shutdown_findings(shut, argparse.Namespace(domains=[[], []]), dict(
            taking, domains=[{"hart": 1}]), 1 << 40, found, {})
        cases.append((f"a run with takes: {name}", any(
            "is not the sum" in finding for finding in found) == wanted,
            found[:3]))
    # The walk: a VS domain's first TICK_PROBE stays in it; every later
    # one, each DOMAIN_RESTARTED, and each BE_MVP:RUN leave it.
    walk = restart_lines(Line(at, text) for at, text in enumerate(
        base + ["BE_MVP:RUN hart=2 domain=1 record=1 run=3 held=0"], 1))
    kinds = [next((kind for kind in (rs, tp, RUN_PREFIX)
                   if line.text.startswith(kind)), line.text)
             for line in walk]
    cases.append(("the walk's lines out", kinds == [rs, tp, rs, tp,
                                                     RUN_PREFIX], kinds))
    # The command line's pieces: joined where a piece fills a console line
    # (RESTART_LINE_BYTES), and only there.
    head = "[    0.000000] Kernel command line: "
    piece = head + "x" * (RESTART_LINE_BYTES - len(head))
    for name, texts, wanted in (
            ("a full piece continued", [piece, "tail", "next"],
             [piece + "tail", "next"]),
            ("two full pieces continued", [piece, "y" * RESTART_LINE_BYTES,
                                           "tail"],
             [piece + "y" * RESTART_LINE_BYTES + "tail"]),
            ("a piece one byte short", [piece[:-1], "tail"],
             [piece[:-1], "tail"]),
            ("a full line that ends there, then the kernel's next",
             [piece, "[    0.000000] next"],
             [piece, "[    0.000000] next"]),
            ("a full line not the command line", ["z" * RESTART_LINE_BYTES,
                                                  "tail"],
             ["z" * RESTART_LINE_BYTES, "tail"])):
        joined = [line.text for line in restart_joined(
            Line(at, text) for at, text in enumerate(texts, 1))]
        cases.append((f"the command line: {name}", joined == wanted,
                      joined))
    # The last run of each restarted VS domain: its lines, its entry, its
    # denials, and its requests (restart_last()).
    lines = [Line(at, text) for at, text in enumerate(base, 1)]
    last = restart_last(runs, [line for line in lines if line.text.startswith(
        DENY_PREFIX)], [line for line in lines if line.text.startswith(mg)])
    cases.append(("the last run's totals", last == {1: (2, 0x2005, 0, 0)},
                  last))
    # Each run's guest lines (restart_guest_findings()): its init line,
    # its program's lines in their forms, and a rejected word only on the
    # command line, in a program line, or in the kernel's panic that the
    # program announced, as the run's last line.
    command = "[    0.000000] Kernel command line: console=hvc0 panic=-1"
    args = ("MVPINIT 22 RESTART args role=prot request=0x84000000 "
            "response=0x84001000 denials=0")
    panic = ("[    1.000000] Kernel panic - not syncing: Attempted to kill "
             "init! exitcode=0x00000000")
    guest = [[command, args, "MVPINIT 22 RESTART intent write=1 kind=panic "
              "n=1 count=1 time=1", "MVPINIT 25 RESET how=reboot n=2 count=1 "
              "time=2"],
             [command, args, "MVPINIT 25 RESET how=panic n=1 count=1 time=1",
              panic],
             [command, args, "MVPINIT 05 RESULT pass", "MVPINIT 06 POWER_OFF"]]
    own = {"domain_lines": {"1": [args]}, "rejected": ["panic", "Oops"],
           "domains": [{"bytes": 0x4000000}, {"bytes": 0x4000000}]}

    def judged(runs, prefix=False):
        number, out = 0, []
        for texts in runs:
            out.append((None, [Line(number + at, text)
                               for at, text in enumerate(texts, 1)]))
            number += len(texts)
        return restart_guest_findings(1, out, own, {}, False, prefix)
    for name, change, wanted in (
            ("each run passes", lambda r: r, None),
            ("a run without its init line", lambda r: r[:1] + [
                [r[1][0]] + r[1][2:]] + r[2:], "G1 run 2: G1 lacks"),
            ("a program line in no form", lambda r: [
                [text.replace("kind=panic", "kind=boom") for text in r[0]]] +
             r[1:], "G1 run 1: line 3: unexpected G1 init line"),
            ("a kernel panic that no program line announced", lambda r:
             r[:2] + [r[2] + [panic]], "rejected 'panic' in G1 run 3"),
            ("an announced panic not the run's last line", lambda r: r[:1] + [
                r[1][:2] + [r[1][3], r[1][2]]] + r[2:],
             "rejected 'panic' in G1 run 2"),
            ("another rejected word", lambda r: r[:2] + [
                r[2] + ["[    2.000000] Oops"]], "rejected 'Oops' in G1 run 3")):
        found = judged(change([list(texts) for texts in guest]))
        cases.append((f"a run's guest lines: {name}", not found if wanted is
                      None else any(wanted in finding for finding in found),
                      found[:3]))
    # A prefix VS domain's last run cut before its init line: a prefix of its
    # required lines; an earlier run so cut, or the last without the
    # prefix, its line lacking.
    for name, runs, prefix, wanted in (
            ("the last run cut, a prefix", guest[:2] + [[command]], True,
             None),
            ("the last run cut, no prefix", guest[:2] + [[command]], False,
             "G1 run 3: G1 lacks"),
            ("an earlier run cut, a prefix", [[command]] + guest[1:], True,
             "G1 run 1: G1 lacks")):
        found = judged([list(texts) for texts in runs], prefix)
        cases.append((f"a run's guest lines: {name}", not found if wanted is
                      None else any(wanted in finding for finding in found),
                      found[:3]))
    # A run ended at its budget, VS domain 0's wait for its peer's ack
    # ended: its RESULT fail admitted as its last run's last line, after
    # that stall, under run-timeout's outcome alone.
    host = args.replace("role=prot", "role=host")
    stall = ("MVPINIT 22 RESTART stall n=6 want=ack value=0x4245414b00000001 "
             "count=0 time=247636656")
    fail = "MVPINIT 05 RESULT fail"
    timeout = {"fail": "run-timeout", "after": "BE_MVP:10",
               "prefix_domains": [0, 1], "run_budget_ticks": "0x10000000"}
    fault = {"fail": "guest-page-fault", "after": "BE_MVP:10",
             "prefix_domains": [0, 1], "domain": 1}

    def timed(runs, outcome, domain=0):
        number, out = 0, []
        for texts in runs:
            out.append((None, [Line(number + at, text)
                               for at, text in enumerate(texts, 1)]))
            number += len(texts)
        made = dict(own, outcome=outcome, rejected=own["rejected"] + [
            "RESULT fail"], domain_lines={
                str(domain): [host if domain == 0 else args]})
        return restart_guest_findings(domain, out, made, {}, False, True)
    for name, runs, outcome, domain, wanted in (
            ("its stall and RESULT fail at the budget", [[
                command, host, stall, fail]], timeout, 0, None),
            ("RESULT fail under another end", [[command, host, stall, fail]],
             fault, 0, "rejected 'RESULT fail'"),
            ("RESULT fail not its last line", [[
                command, host, stall, fail, "MVPINIT 06 POWER_OFF"]],
             timeout, 0, "rejected 'RESULT fail'"),
            ("RESULT fail without its stall", [[command, host, fail]],
             timeout, 0, "rejected 'RESULT fail'"),
            ("RESULT fail after a stall for another word", [[
                command, host, stall.replace("want=ack", "want=go"), fail]],
             timeout, 0, "rejected 'RESULT fail'"),
            ("VS domain 1's RESULT fail", [[command, args, stall, fail]],
             timeout, 1, "rejected 'RESULT fail'"),
            ("RESULT fail in an earlier run", [[command, host, stall, fail],
                                               [command, host]], timeout, 0,
             "rejected 'RESULT fail' in G0 run 1")):
        found = timed(runs, outcome, domain)
        cases.append((f"a run at its budget: {name}", not found if wanted is
                      None else any(wanted in finding for finding in found),
                      found[:3]))
    # Its two ends (restart_outcomes()): the first a failure and the
    # expectation's own, the second run-timeout's; the end that a console
    # shows by its first BE_MVP:FAIL line (test_entry()).
    log = {"run": "post-launch-failure", "terminal": "before-fail"}
    two = {"outcome": fault, "log": log, "restart_test": {"outcomes": [
        {"outcome": fault, "log": log}, {"outcome": timeout, "log": log}]}}
    held = restart_outcomes(two)
    cases.append(("a restart row's two ends", held == (
        {"outcomes": two["restart_test"]["outcomes"]}, None) and
        restart_outcomes({"restart_test": {}}) == (None, None), held))
    for name, change in (
            ("one end", lambda e: e["restart_test"]["outcomes"].pop()),
            ("run-timeout first", lambda e: e["restart_test"][
                "outcomes"].reverse()),
            ("the top level not its first end", lambda e: e.update(
                outcome=timeout)),
            ("a second end not run-timeout", lambda e: e["restart_test"][
                "outcomes"][1].update(outcome=fault)),
            ("an end's further key", lambda e: e["restart_test"]["outcomes"][
                1].update(run=2)),
            ("a log without its terminal", lambda e: e["restart_test"][
                "outcomes"][0].update(log={"run": "post-launch-failure"}))):
        made = json.loads(json.dumps(two))
        change(made)
        found = restart_outcomes(made)
        cases.append((f"a restart row's two ends: {name}", found == (
            None, "the restart test row's expectation: its outcomes"), found))
    shown = [test_entry(held[0], f"BE_MVP:10 x\nBE_MVP:FAIL {kind}\n")
             for kind in ("run-timeout", "guest-page-fault", "run")]
    cases.append(("a restart row's console, judged under the end it shows",
                  shown[0] == (two["restart_test"]["outcomes"][1], None) and
                  shown[1] == (two["restart_test"]["outcomes"][0], None) and
                  shown[2][0] == two["restart_test"]["outcomes"][0] and
                  "which no admitted end of the row is" in shown[2][1],
                  shown))
    # M18-3c: the transitions of a VS domain that another requests
    # (restart_transitions()): VS domain 1 paused, resumed, and terminated
    # by VS domain 0, then restarted by it into its run 2; and the walk
    # without them (restart_lines()).
    paused = "BE_MVP:12 DOMAIN_PAUSED hart=2 domain=1 by=0 exits=5 ticks=0x200"
    resumed = paused.replace("PAUSED", "RESUMED").replace("0x200", "0x300")
    ended = (f"BE_MVP:12 DOMAIN_TERMINATED hart=2 domain=1 by=0 exits=7 "
             f"sha256={RESTART_SELF_LAUNCH[1]} ticks=0x400")
    beat = "BE_MVP_G1: MVPINIT 22 RESTART beat n=1 count={} time={}"
    moved = base[:6] + [beat.format(1, 1), paused, resumed, beat.format(
        2, 2), ended, base[nth(base, rs)].replace("by=1 ", "by=0 "),
        beat.format(1, 3)]
    tr = (paused, resumed, ended)

    def transitions(texts):
        capture, _, _, runs = restart_parts(texts)
        return restart_transitions(capture, restart_expect(), runs)
    found = transitions(moved)
    cases.append(("the transitions pass", not found, found[:3]))
    for name, change, wanted in (
            ("a transition of another hart", lambda t: edit(
                t, paused, "hart=2 ", "hart=1 "), "is not of its form"),
            ("a transition by its own VS domain", lambda t: edit(
                t, paused, "by=0 ", "by=1 "), "is not of its form"),
            ("a transition by no VS domain", lambda t: edit(
                t, resumed, "by=0 ", "by=7 "), "is not of its form"),
            ("a transition not of its form", lambda t: edit(
                t, ended, "sha256=", "sha=", 0), "is not of its form"),
            ("a resume while it runs", lambda t: drop(t, paused),
             "DOMAIN_RESUMED while it is running"),
            ("a pause while it is paused", lambda t: add(
                t, resumed, paused.replace("0x200", "0x250")),
             "DOMAIN_PAUSED while it is paused"),
            ("a resume with an exit more", lambda t: edit(
                t, resumed, "exits=5 ", "exits=6 "),
             "took an exit while parked"),
            ("a resume before its pause", lambda t: edit(
                t, resumed, "ticks=0x300", "ticks=0x100"),
             "before its DOMAIN_PAUSED's ticks=0x200"),
            ("a guest line while it is paused", lambda t: add(
                t, resumed, beat.format(2, 2)), "line while it is paused"),
            ("a guest line between its pause and its termination",
             lambda t: edit(drop(t, resumed), ended, "exits=7 ", "exits=5 "),
             "line while it is paused"),
            ("a guest line while paused at its run's end", lambda t: drop(
                drop(t, resumed), ended), "line while it is paused"),
            ("a guest line after its termination", lambda t: add(
                t, rs, beat.format(3, 3)), "line after its DOMAIN_TERMINATED"),
            ("a transition after its termination", lambda t: add(
                t, rs, resumed.replace("0x300", "0x500")),
             "DOMAIN_RESUMED while it is terminated")):
        found = transitions(change(moved))
        cases.append((f"the transitions: {name}", any(
            wanted in finding for finding in found), found[:3]))
    found, _, _ = restart_judge(expect, add(moved, resumed, beat.format(2, 2)))
    cases.append(("the transitions: restart_findings() judges them", any(
        "line while it is paused" in finding for finding in found),
        found[:3]))
    found, _, _ = restart_judge(expect, edit(
        base, mg, "result=0 target_state=restarted", "result=-4 "
        "target_state=-"))
    cases.append(("a request's line without a state (-), of its form", found
                  and not any("malformed BE_MVP:MGMT" in finding
                              for finding in found), found[:3]))
    found = transitions(moved[:-2] + [beat.format(1, 4)])
    cases.append(("the transitions: a line of its next run, not this one's",
                  any("after its DOMAIN_TERMINATED" in finding
                      for finding in found) and not transitions(moved),
                  found[:3]))

    def walked(texts):
        return [next((kind for kind in tr + (rs, tp) if line.text.startswith(
            kind.split(" hart=")[0])), line.text)[:22] for line in
            restart_lines(Line(at, text) for at, text in enumerate(texts, 1))]
    kinds = walked(moved)
    cases.append(("the walk: each transition and the restart out", kinds == [
        tr[0][:22], tr[1][:22], tr[2][:22], rs[:22]], kinds))
    kinds = walked(moved[:-2])
    cases.append(("the walk: a last DOMAIN_TERMINATED stays", kinds == [
        tr[0][:22], tr[1][:22]], kinds))
    return cases


def standin(expects, root, image, source):
    """IMAGE's run (the fixture SOURCE: io-service's, or M16's remap's),
    its log rendered for the current image."""
    return current_log_standin(fixture(source), expects[image], root,
                               source=source)


def restart_mutations(text, report):
    """M18-3b's restart rules on its run (its stand-in TEXT), each one's
    smallest edit: [(name, text, report, wanted finding)]: a restarted VS
    domain's earlier run's denial, its shutdown's totals of its last run,
    the overlap floor over each VS domain's boot, and a restart's srst
    and refused."""
    parts = lines(text)
    shut = "BE_MVP:12 DOMAIN_SHUTDOWN hart=2 domain=1 "
    entered = "BE_MVP:10 DOMAIN_ENTERED hart=2 domain=1 "
    restarted = "BE_MVP:12 DOMAIN_RESTARTED hart=2 domain=1 run=2 "
    value = dict(re.findall(r" ([a-z_0-9]+)=(\S+)", parts[where(parts,
                                                                 shut)]))
    first = re.search(rf" ticks=({HEX})$", parts[where(parts, entered)])[1]
    end = re.search(rf" ticks=({HEX})$", parts[where(
        parts, "BE_MVP:12 DOMAIN_SHUTDOWN hart=1 domain=0 ")])[1]
    lines_, exits, sbi = (int(value[name]) for name in ("lines", "exits",
                                                        "sbi"))
    return [
        ("VS domain 1's run 2 without its DENY line", delete(
            text, "BE_MVP:DENY hart=2 domain=1 ", 1), report, "G1 run 2: "),
        ("VS domain 1's shutdown with its run 2's lines", replace_in(
            text, shut, f" lines={lines_} ", f" lines={lines_ + 2} "),
         report, f"lines={lines_ + 2} is not the {lines_} lines printed"),
        ("VS domain 1's shutdown entered at its run 1's entry", replace_in(
            text, shut, f" entered={value['entered']} ", f" entered={first} "),
         report, "is not its last run's entry"),
        ("VS domain 1's shutdown exits, one more", replace_in(
            text, shut, f" exits={exits} ", f" exits={exits + 1} "), report,
         f"exits={exits + 1} is not sbi + denials"),
        ("VS domain 1's shutdown sbi with its boot's two requests",
         replace_in(replace_in(text, shut, f" sbi={sbi} ", f" sbi={sbi + 2} "),
                    shut, f" exits={exits} ", f" exits={exits + 2} "), report,
         "not mgmt=0"),
        ("VS domain 1's first entry just before VS domain 0's end",
         replace_in(text, entered, f" ticks={first}",
                    f" ticks={int(end, 16) - 1:#x}"), report,
         "(the overlap floor, Q5)"),
        ("a restart's srst not 0", replace_in(text, restarted, " srst=0 ",
                                              " srst=1 "), report,
         "srst=1, expected exactly 0"),
        ("a restart's refused not its run's", replace_in(
            text, restarted, " refused=0 ", " refused=1 "), report,
         "refused=1, expected exactly 0"),
        # Plan revision M2-A.1 in restart's form: a first run's PONG
        # answered in HS outside its hart's first run's waits.
        ("VS domain 0's PONG spv=0 before its first request",
         answered_in_hs(text, 1), report,
         "lies in no management wait of hart 1"),
        ("VS domain 1's first run's PONG spv=0 inside VS domain 0's wait",
         answered_in_hs(text, 2, (1, 1, 0)), report,
         "lies in no management wait of hart 2"),
        ("VS domain 1's first run's PONG spv=0 inside its run 2's wait",
         answered_in_hs(text, 2, (2, 2, 0)), report,
         "lies in no management wait of hart 2"),
        # The review's edits of VS domain 1's last run's TICK_PROBE (its
        # run 6, in which hart 2 asks nothing): received one tick before
        # sent, and spv=0.
        ("VS domain 1's last run's PONG received before its PING's send",
         later_probe_edit(text, "received"), report,
         "times are not sent <= received <= answered"),
        ("VS domain 1's last run's PONG spv=0, its run asking nothing",
         later_probe_edit(text, "spv"), report,
         "lies in no management wait of hart 2 in its run 6")] + \
        restart_moved(text, report)


def later_probe_edit(text, what):
    """TEXT with VS domain 1's last TICK_PROBE (its last run's) received
    one tick before its sent=, or answered in HS (spv=0)."""
    parts = lines(text)
    at = [index for index, line in enumerate(parts)
          if line.startswith("BE_MVP:11 TICK_PROBE hart=2 ")][-1]
    if what == "spv":
        parts[at] = parts[at].replace(" spv=1", " spv=0")
    else:
        sent = int(TICK_PROBE.fullmatch(parts[at]).group(3), 16)
        parts[at] = re.sub(r" received=0x[0-9a-f]+ ",
                           f" received=0x{sent - 1:x} ", parts[at])
    return text_of(parts)


def restart_moved(text, report):
    """M18-3c's transitions on restart's run (its stand-in TEXT), each
    one's smallest edit: VS domain 1's first DOMAIN_RESUMED with an exit
    more, and VS domain 1's first line after it moved before it (a line
    while it is paused)."""
    parts = lines(text)
    resumed = "BE_MVP:12 DOMAIN_RESUMED hart=2 domain=1 "
    at = where(parts, resumed)
    exits = re.search(r" exits=([0-9]+) ", parts[at])[1]
    guest = next(index for index in range(at, len(parts))
                 if parts[index].startswith("BE_MVP_G1: "))
    moved = parts[:at] + [parts[guest]] + parts[at:guest] + parts[guest + 1:]
    return [
        ("VS domain 1's DOMAIN_RESUMED with an exit more", replace_in(
            text, resumed, f" exits={exits} ", f" exits={int(exits) + 1} "),
         report, "took an exit while parked"),
        ("VS domain 1's line before its DOMAIN_RESUMED", text_of(moved),
         report, "line while it is paused")]


def remap_mutations(text, report):
    """M16's remap rules, each one's smallest edit of its stand-in TEXT:
    [(name, text, report, wanted finding)]."""
    request = "BE_MVP:21 REQUEST change=1 step=1 "
    record = "BE_MVP:21 RECORD change=2 step=1 "
    return [
        ("the first request's action the other kind", replace_in(
            text, request, "action=withdraw", "action=give"), report,
         "is not the protocol's request 1"),
        ("change 2's record with another state's hgatp", replace_in(
            text, record, "hgatp=0x80001000001020d0",
            "hgatp=0x80001000001020c8"), report, "is not state 2's root's"),
        ("VS domain 0's RIGHTS line of change 2 gone", delete(
            text, "BE_MVP:21 RIGHTS domain=0 hart=1 state=2 "), report,
         "RIGHTS"),
        ("one of VS domain 1's denials gone", delete(
            text, "BE_MVP:DENY hart=2 domain=1 "), report, "DENY lines"),
        ("the reader's end line another count", replace_in(
            text, "BE_MVP_G1: MVPINIT 21 REMAP end ", "changes=2", "changes=3"),
         report, "G1")]


def unmet_guest(text, domain, nth, changes, extra=()):
    """remap's stand-in TEXT with guest DOMAIN's program started at its VS
    domain's NTH RIGHTS line (the design's 4.10): its round lines and its
    denials before that line gone, its rounds and the denials' seq then
    from 1, and hart 0's counts with them; EXTRA, round lines after its
    first load's; it ends at its limit, CHANGES seen, with its init's
    child error and RESULT fail."""
    parts, tag = lines(text), f"BE_MVP_G{domain}: "
    remap, deny = tag + "MVPINIT 21 REMAP ", f"BE_MVP:DENY hart={domain + 1} "
    cut = where(parts, f"BE_MVP:21 RIGHTS domain={domain} ", nth)
    gone = [at for at, line in enumerate(parts[:cut]) if line.startswith(
        (deny, *(remap + kind for kind in ("load ", "store ", "value "))))]
    denials = sum(parts[at].startswith(deny) for at in gone)
    first = next(at for at in range(cut, len(parts))
                 if parts[at].startswith(remap + "load "))
    shift = int(re.search(r" r=([0-9]+) ", parts[first])[1]) - 1
    lost = len(gone) - denials - 1 - len(extra)
    counts = {f"BE_MVP:12 DOMAIN_SHUTDOWN hart={domain + 1} ": {
        "exits": denials, "lines": lost}, "BE_MVP:13 ": {
            "records": denials + lost}}
    out = []
    for at, line in enumerate(parts):
        if at in gone:
            continue
        if line.startswith(remap):
            line = re.sub(r" r=([0-9]+) ", lambda match: f" r="
                          f"{int(match[1]) - shift} ", line, count=1)
            line = re.sub(r"how=changes (r=[0-9]+) changes=[0-9]+ ",
                          rf"how=limit \1 changes={changes} ", line)
        if line.startswith(deny):
            line = re.sub(r" seq=([0-9]+) ", lambda match: f" seq="
                          f"{int(match[1]) - denials} ", line)
        for prefix, fewer in counts.items():
            if line.startswith(prefix):
                line = re.sub(r" (exits|lines|records)=([0-9]+) ", lambda
                              match: f" {match[1]}={int(match[2]) - fewer.get(
                                  match[1], 0)} ", line)
        if line == tag + "MVPINIT 05 RESULT pass":
            out.append(tag + REMAP_CHILD_ERROR)
            line = tag + "MVPINIT 05 RESULT fail"
        out += [line] + [remap + more for more in extra if at == first]
    return text_of(out)


def remap_test_cases(latest, reports, root, pins):
    """M16's test rows and unmet guests (the design's 4.10 and 4.11), on
    remap's stand-in, its expectation, and that expectation marked as a
    row's: (name, ok, detail) each. A marked run's log is judged against
    its row's own reference, which no stand-in has: its log findings are
    set aside here."""
    own = latest["remap"]
    options = dict(sbi_version=FRESH_SBI_VERSION, toolchain="gcc",
                   build_root=root, report=report_for(own, reports))
    base = standin(latest, root, "remap", REMAP_FIXTURE)
    unmet, g1, cases = unmet_guest(base, 1, 0, 1), "BE_MVP_G1: MVPINIT ", []
    for name, text, wanted, finding, field in (
            ("stand-in", base, "PASS", None, None),
            ("reader unmet, at its limit", unmet, "UNMET", None, "g1"),
            ("reader's first load ok, printed before the first request "
             "naming its VS domain", move_after(
                 unmet, g1 + "21 REMAP load r=1 ",
                 "BE_MVP:21 RIGHTS domain=0 "), "FAIL", "G1's round template",
             None),
            ("reader's first load ok, printed just after that request",
             move_after(unmet, g1 + "21 REMAP load r=1 ",
                        "BE_MVP:21 REQUEST change=1 step=2 domain=1 "),
             "UNMET", None, "g1"),
            ("writer unmet, at its limit", unmet_guest(base, 0, 0, 2),
             "UNMET", None, "g0"),
            ("writer unmet by its store alone", unmet_guest(
                base, 0, 1, 1, ["store r=1 refused stored=none seen=0 "
                                "t_ms=4216"]), "UNMET", None, "g0"),
            ("unmet reader with a denial's htinst changed", replace_in(
                unmet, "BE_MVP:DENY hart=2 ", "htinst=0x3303",
                "htinst=0x2303"), "FAIL", "or sepc", "g1"),
            ("reader started after every change", unmet_guest(
                base, 1, 1, 0), "FAIL", "G1's round template", None),
            ("unmet reader's RESULT fail after an end by its changes",
             replace_in(unmet, g1 + "21 REMAP end ", "how=limit",
                        "how=changes"), "FAIL", "rejected 'RESULT fail'",
             "g1"),
            ("unmet reader's RESULT fail, no child error before it",
             delete(unmet, g1 + "21 REMAP error "), "FAIL",
             "rejected 'RESULT fail'", "g1"),
            ("met reader's RESULT fail, refused as before", replace_in(
                base, g1 + "05 RESULT ", "pass", "fail"), "FAIL",
             "rejected 'RESULT fail'", None),
            ("reader's first load ok, but not round 1's", replace_in(
                base, g1 + "21 REMAP load r=1 ", "r=1 refused",
                "r=2 ok value=0"), "FAIL", "G1's round line", None)):
        verdict, record = evaluate(text, own, "direct", pins, **options)
        cases.append((f"remap's {name}: {wanted}", verdict == wanted and
                      record.get("unmet") == field and (any(
                          finding in item for item in record["findings"])
                          if finding else not record["findings"]),
                      (verdict, record["findings"][:3])))
    # An UNMET run's log export is recorded, as a passing run's is.
    verdict, record = evaluate(unmet, own, "direct", pins, **options)
    exported = record.get("log_export")
    cases.append(("remap's reader unmet: its log's export recorded, as a "
                  "passing run's", verdict == "UNMET" and exported is not
                  None and hashlib.sha256(LOG.render(exported)).hexdigest()
                  == record["log"]["export_sha256"], verdict))

    def marked(*entries, **mark):
        expect = json.loads(json.dumps(own))
        expect["domain_lines"] = {domain: texts[:round_one(texts)[1]] for
                                  domain, texts in own["domain_lines"].items()}
        expect.update(image="t-row", outcome=entries[0][0], remap_test=dict(
            dict(row="t-row", guest_ends={"0": ["changes"], "1": [
                "changes"]}, outcomes=[{"outcome": outcome, "log": {
                    "run": run, "terminal": terminal}} for outcome, run,
                    terminal in entries]), **mark))
        expect["log"].update(run=entries[0][1], terminal=entries[0][2])
        return expect

    def detail(text):
        return {"template": text, "regex": "^" + re.escape(text) + "$"}

    def failed(before, *tail):
        parts = lines(base)
        return text_of(parts[:where(parts, before)] + list(tail) + parts[
            where(parts, "BE_MVP:14 SHUTDOWN ") + 1:])
    record9 = "BE_MVP:DETAIL domain=0 hart=1 record=9"
    states = ("BE_MVP:DETAIL states check=2 state=3 domain=1 page=0 "
              "value=0x3 wanted=0x1")
    passing = ({"pass": True}, "complete", "before-shutdown")
    ring = ({"fail": "ring", "after": "BE_MVP:10", "detail_lines": [
        detail(record9)], "prefix_domains": [0, 1]}, "post-launch-failure",
            "before-fail")
    budget = ({"fail": "run-timeout", "after": "BE_MVP:10", "detail": "ticks",
               "prefix_domains": [0, 1], "run_budget_ticks": "0x10000000"},
              "post-launch-failure", "before-fail")
    boot = ({"fail": "gstage", "after": "BE_MVP:02", "detail_lines": [
        detail(states)], "prefix_domains": []}, "pre-measurement", "none")
    change2, rejected = "BE_MVP:21 REQUEST change=2 ", "BE_MVP:FAIL ring"
    wrong = replace_in(base, "BE_MVP:21 RECORD change=2 step=1 ",
                       "hgatp=0x80001000001020d0", "hgatp=0x80001000001020c8")
    for name, expect, text, finding in (
            ("passing run", marked(passing), base, None),
            ("guest's later line out of its grammar", marked(passing),
             replace_in(base, g1 + "21 REMAP load r=", " seen=", " sen=", 1),
             "unexpected G1 init line"),
            ("ring failure, its second entry", marked(passing, ring),
             failed(change2, rejected, record9), None),
            ("end that no entry admits", marked(passing), failed(
                change2, rejected, record9), "which no admitted end"),
            ("run-timeout at its budget", marked(budget), failed(
                change2, "BE_MVP:FAIL run-timeout",
                "BE_MVP:DETAIL ticks=0x10000000"), None),
            ("run-timeout before its budget", marked(budget), failed(
                change2, "BE_MVP:FAIL run-timeout",
                "BE_MVP:DETAIL ticks=0xfffffff"), "at least the budget"),
            ("boot failure, no guest line", marked(boot), failed(
                "BE_MVP:03 ", "BE_MVP:FAIL gstage", states), None),
            ("boot failure, a guest line", marked(boot), failed(
                "BE_MVP:03 ", "BE_MVP:FAIL gstage", states,
                "BE_MVP_G0: MVPINIT 01 START guest=0 pid=1"),
             "where no VS-domain hart started"),
            ("named capture finding", marked(passing, capture=[{
                "rule": "record-hgatp", "change": 2, "step": 1}]), wrong,
             None),
            ("named capture finding not in its capture", marked(
                passing, capture=[{"rule": "record-hgatp", "change": 1,
                                   "step": 1}]), wrong, "not in the capture")):
        verdict, record = evaluate(text, expect, "direct", pins, **options)
        found = [item for item in record["findings"]
                 if not item.startswith("log: ")]
        cases.append((f"a test row's {name}", any(
            finding in item for item in found) if finding else not found,
            (verdict, found[:3])))
    # Its mark's form: each breach refuses the expectation, with one finding.
    good = marked(passing)
    for name, expect, what in (
            ("a capture key, no mark", dict(own, capture=[]), "'capture' "
             "outside a test row's mark"),
            ("the mark in remap's own", dict(good, image="remap", remap_test=
                                             dict(good["remap_test"],
                                                  row="remap")), "and row"),
            ("a key more", dict(good, remap_test=dict(good["remap_test"],
                                                     more=1)), "its keys"),
            ("two entries of one class", marked(ring, ring), "its outcomes"),
            ("its top level another's", dict(good, outcome=ring[0]),
             "its top level"),
            ("a guest's kinds of end out of order", dict(good, remap_test=dict(
                good["remap_test"], guest_ends={"0": ["limit", "changes"],
                                                "1": ["changes"]})),
             "its guest_ends"),
            ("a capture finding of another rule", marked(passing, capture=[{
                "rule": "record-state", "change": 1, "step": 1}]),
             "its capture"),
            ("a guest's templates not cut", dict(good, domain_lines=own[
                "domain_lines"]), "not cut after")):
        verdict, record = evaluate(base, expect, "direct", pins, **options)
        cases.append((f"a test row's expectation refused: {name}",
                      verdict == "FAIL" and len(record["findings"]) == 1 and
                      what in record["findings"][0], record["findings"][:2]))
    # A guest's lines (remap_guest_findings()): G1's, its end at its limit.
    texts = [line[11:] for line in lines(base) if line.startswith(g1[:11])]
    at = next(index for index, text in enumerate(texts)
              if text.startswith("MVPINIT 21 REMAP end "))
    limit = texts[:at] + [texts[at].replace("how=changes", "how=limit"),
                          REMAP_CHILD_ERROR, "MVPINIT 05 RESULT fail"] + \
        texts[at + 2:]
    for name, ends, guest, how, wanted in (
            ("its end at its limit, admitted", ["limit"], limit, "whole", ()),
            ("its end at its limit, not admitted", ["changes"], limit,
             "whole", ("which its run does not admit", "rejected 'RESULT")),
            ("a line between its child error and RESULT fail", ["limit"],
             limit[:at + 2] + ["MVPINIT 06 POWER_OFF"] + limit[at + 2:],
             "whole", ("unexpected G1 init line", "rejected 'RESULT")),
            ("an end line out of its grammar", ["changes"], texts[:at] + [
                texts[at].replace(" stored=", " store=")] + texts[at + 1:],
             "whole", ("unexpected G1 init line", "lacks its end line")),
            ("more memory than its window", ["changes"], [re.sub(
                r"Memory: [0-9]+K/", "Memory: 99999999K/", text)
                for text in texts], "whole", ("exceeds the",)),
            ("cut before its end, in a failed run", ["changes"], texts[:at],
             "prefix", ()),
            ("a kernel line missing, in a failed run", ["changes"], [
                text for text in texts[:next(index for index, text in
                                              enumerate(texts) if
                                              "Kernel command line" in text)
                                         + 1] if "SBI implementation" not in
                text], "prefix", ("lacks the required line",)),
            ("cut before its end, in a passing run", ["changes"],
             texts[:at], "whole", ("lacks its end line",)),
            ("cut after its end line, in a passing run", ["changes"],
             texts[:at + 1], "whole", ("lacks its end line, or that",)),
            ("cut after its RESULT line, in a passing run", ["changes"],
             texts[:at + 2], "whole", ("lacks its end line, or that",)),
            ("a required line missing, in a failed run", ["changes"], [
                text for text in texts[:at] if not text.startswith(
                    "MVPINIT 02 ")], "prefix", ("unexpected G1 init line",)),
            ("a line after its tail", ["changes"], texts + [texts[at - 1]],
             "whole", ("unexpected G1 init line",))):
        expect = marked(passing)
        expect["remap_test"]["guest_ends"]["1"] = ends
        found = remap_guest_findings(1, [Line(number, text) for number, text
                                         in enumerate(guest, 1)], expect,
                                     pins, how, [])
        cases.append((f"a test row's guest: {name}", bool(found) == bool(
            wanted) and all(any(item in text for text in found)
                            for item in wanted), found[:3]))
    # A console with two FAIL lines, the row admitting both: the entry is
    # the first's; and the expectation judged under it, its log's too.
    row = marked(passing, budget, ring)
    ends = row["remap_test"]["outcomes"]
    entry = test_entry(row["remap_test"], failed(
        change2, rejected, record9, "BE_MVP:FAIL run-timeout",
        "BE_MVP:DETAIL ticks=0x10000000"))
    under = judged_under(row, ends[2])
    cases += [("a test row's two FAIL lines: the first's entry",
               entry == (ends[2], None), entry), (
        "a test row judged under its third entry", (
            under["outcome"], under["log"]["run"], under["log"]["terminal"],
            under["log"]["sequence"]) == (*ring, own["log"]["sequence"]),
        under["log"])]
    # Its references, one of each run class.
    paths = sorted((pathlib.Path(root) / "references" / "gcc").glob("*.json"))
    complete, failure = (str(next(path for path in paths if json.loads(
        path.read_text())["contract"]["run"] == run))
        for run in ("complete", "post-launch-failure"))
    for name, given, run, chosen, count in (
            ("the complete run's", [complete, failure], "complete", complete,
             0),
            ("the failed run's", [complete, failure], "post-launch-failure",
             failure, 0),
            ("none of the run's class", [complete, failure],
             "pre-measurement", None, 1),
            ("two of the run's class", [complete, complete], "complete", None,
             1),
            ("one that cannot be read", [complete, complete + ".none"],
             "complete", complete, 1)):
        path, found = chosen_reference(given, run)
        cases.append((f"a test row's references: {name}", path == chosen and
                      len(found) == count, found))
    return cases


def io_service_mutations(text, report):
    """M15's io-service rules (planning/mvp-m15-design.md, 4.11), each one's
    smallest edit of its stand-in TEXT or of its REPORT: [(name, text,
    report, wanted finding)]."""
    value = json.loads(report)
    short = dict(value, checks=value["checks"][:-1])
    moved = json.loads(report)
    moved["units"][0]["routes"][-1]["identity"] -= 1
    return [
        ("a report without A13", text, json.dumps(short).encode(),
         "are not A1 to A13"),
        ("a report whose wired route has another identity", text, json.dumps(
            moved).encode(), "the report's units are not the expectation's"),
        ("the service's second answer another status", replace_in(
            text, "MVPINIT 16 SERVE n=2 ", "status=0", "status=6"), report,
         "unexpected G1 init line"),
        ("the served VS domain's third request gone", delete(
            text, "MVPINIT 16 REQUEST n=3 "), report,
         "G0 lacks the required line")]


def boundary_cases(latest, root):
    """M11-7's and M11-8's base: two-guests' current stand-in in its
    boundary-on form (boundary_expect()) under a step-1 tree, the same
    without a digest in the tree, and under a step-2 tree, each with its
    expectation, whatever step the build's own expectation declares; and
    (M11-B) the first without its record, under a firmware with no reset
    device; [(name, expectation, text, wanted)]."""
    on = boundary_expect(latest["two-guests"], "boot")
    bare = json.loads(json.dumps(on))
    bare["boundary"]["record"] = False
    second = boundary_expect(latest["two-guests"], "confined")
    # M11-B: the base firmware on a tree without reset devices prints the
    # digest and no record.
    absent = json.loads(json.dumps(on))
    absent["boundary"]["reset"] = "absent"
    source = fixture(M9_FIXTURES["two-guests"])
    return [("M11-7 boundary-on stand-in", on,
             current_log_standin(source, on, root), "PASS"),
            ("M11-7 boundary-on stand-in, no digest in the tree", bare,
             current_log_standin(source, bare, root), "PASS"),
            ("M11-8 boundary-on stand-in, step 2: hart 0's record committed",
             second, current_log_standin(source, second, root), "PASS"),
            ("M11-B boundary-on stand-in, no reset device: no record",
             absent, current_log_standin(source, on, root).split(
                 "Domain commit hart0: ")[0], "PASS")]


def control_negative_cases(latest, root):
    """M11-8's control-hart negatives, where the build made their
    expectations (a step-2 build): two-guests' M9 capture cut after its
    BE_MVP:08 lines, then hart 0's terminal, its registers, FAIL, and
    DETAIL: its own confine refused (boundary-control-no-list), or its
    first read of a mailbox faulted (boundary-control-no-mailbox), each in
    its negative's boundary-on form; [(name, image, text)]."""
    parts = lines(fixture(M9_FIXTURES["two-guests"]).rstrip("\n"))
    last = max(index for index, line in enumerate(parts)
               if line.startswith("BE_MVP:08 "))
    barrier = next(line for line in parts
                   if line.startswith("BE_MVP:20 REGISTERS at=barrier "))
    terminal = re.sub(r" ticks=0x[0-9a-f]+$", "",
                      barrier.replace("at=barrier", "at=terminal"))
    cases = []
    for image, tail in (
            ("boundary-control-no-list", [FAIL_PREFIX + "boundary",
                                          DETAIL_PREFIX +
                                          "boundary=1 confine=-4"]),
            ("boundary-control-no-mailbox", [FAIL_PREFIX + "exception"])):
        if image in latest:
            text = text_of(parts[:last + 1] + [terminal] + tail) + "\n"
            cases.append((f"M11-8 {image} stand-in", image,
                          current_log_standin(text, latest[image], root)))
    return cases


def control_negative_mutations(text):
    """M11-8: boundary-control-no-list's stand-in TEXT, each defect of hart
    0's refused confine: [(name, text, wanted finding)]."""
    return [
        ("the confine's DETAIL without its error", replace_in(
            text, DETAIL_PREFIX, "confine=-4", "confine="),
         "is not a boundary DETAIL"),
        ("hart 0's refusal without the second BE_MVP:08", text_of(
            [line for line in lines(text)
             if not line.startswith("BE_MVP:08 HART_STARTED hart=2 ")]),
         "the failure precedes the end of BE_MVP:08"),
        ("hart 0's refusal as a hart-start failure", replace_in(
            text, FAIL_PREFIX, "boundary", "hart-start"),
         "expected 'BE_MVP:FAIL boundary'")]


def boundary_mutations(on, text, off, off_text):
    """M11-7's rules, and M11-B's for a firmware with no reset device,
    each one's smallest edit of a passing boundary-on stand-in TEXT
    (expectation ON), or of the boundary-off OFF_TEXT (expectation OFF):
    [(name, expectation, text, wanted finding)]."""
    parts = lines(text)
    first = where(parts, "Domain commit hart0: ")
    block = parts[first:-1]
    last = where(parts, "BE_MVP:14 SHUTDOWN")
    bare = json.loads(json.dumps(on))
    bare["boundary"]["record"] = False
    absent = json.loads(json.dumps(on))
    absent["boundary"]["reset"] = "absent"
    off_parts = lines(off_text)
    return [
        ("the record before the monitor's last line", on, text_of(
            parts[:last] + block + parts[last:first] + [""]),
         "a commit-record line before the monitor's last line"),
        ("the record in a boundary-off run", off, text_of(
            off_parts[:-1] + block + [""]),
         "commit record in a boundary-off run"),
        ("the digest line in a boundary-off run", off, insert(
            off_text, "Platform Name", "Domain commit digest        : " +
            STANDIN_DIGEST, after=False),
         "commit digest or record before the markers of a boundary-off"),
        ("the record where the tree holds no digest", bare, text,
         "a run whose tree holds no digest"),
        ("the record where the firmware has no reset device", absent, text,
         "a run whose firmware has no reset device"),
        ("no digest line where the firmware has no reset device", absent,
         delete(text_of(parts[:first] + [""]), "Domain commit digest"),
         "0 configuration digest lines before the markers, expected 1"),
        ("a third status", on, replace_in(
            text, "BE_MVP:02 ", "status=1:1,2:1", "status=1:1,2:1,3:1"),
         "malformed boundary-on BE_MVP:02"),
        ("hart 1 started before BE_MVP:02", on, replace_in(
            text, "BE_MVP:02 ", "status=1:1,", "status=1:0,"),
         "hart 1 status 0 in a boundary-on run"),
        ("a started hart named", on, replace_in(
            text, "BE_MVP:02 ", "started=none", "started=1"),
         "malformed boundary-on BE_MVP:02"),
        ("a status in a boundary-on :08", on, replace_in(
            text, "BE_MVP:08 HART_STARTED hart=1 ", " result=0 ",
            " result=0 status=0 "), "is not 'BE_MVP:08 HART_STARTED"),
        ("a boot on hart 1", on, replace_in(
            text, "Boot HART ID", ": 0", ": 1"),
         "boundary-on run's boot hart is 1, not 0"),
        ("no digest line", on, delete(text, "Domain commit digest"),
         "0 configuration digest lines before the markers, expected 1"),
        ("two digest lines", on, insert(
            text, "Domain commit digest", "Domain commit digest        : " +
            STANDIN_DIGEST), "2 configuration digest lines"),
        ("a record of seven harts", on, delete(text, "Domain commit hart7: "),
         "the commit record holds 7 harts, not 8"),
        ("a committed hart's record without its pmpaddr8", on, delete(
            text, "Domain commit hart1: pmpaddr8="),
         "commit-record line 4 of hart 1"),
        ("the harts' records out of order", on, replace_in(
            text, "Domain commit hart3: ", "hart3", "hart4"),
         "commit-record line 0 of hart 3"),
        ("text after the record", on, text + "x\n",
         "no commit record after the monitor's last line")]


def relogged(text, change):
    """TEXT, an M9 capture, with CHANGE (its lines, edited in place)
    applied, and every register it prints (the :20 lines', each LAUNCH
    line's, a DETAIL's computed=, each DOMAIN_TERMINATED digest) made the
    replay of the changed records, as a monitor that printed what it
    hashed would: the replay passes, and only what the registers do not
    bind can fail."""
    def replayed(parts):
        return LOG.rebuild(LOG.lines_of([line for line in parts
                                         if LOG.is_log_line(line)])
                           ).replayed
    parts = lines(text)
    before = replayed(parts)
    change(parts)
    out = text_of(parts)
    for old, new in zip(before, replayed(parts)):
        out = out.replace(old, new)
    return out


def log_json_path(log_json, result_json):
    """Where main() writes log.json (mvp/docs/log-profile.md, 5.2: in the
    run record): --log-json; else beside --json's result.json, as k3-run.sh,
    the U-Boot rehearsal, and the reference boot name it, or STEM.log.json
    beside run-qemu.sh's STEM.result.json; else nowhere."""
    if log_json:
        return pathlib.Path(log_json)
    if result_json:
        path = pathlib.Path(result_json)
        if path.name == "result.json":
            return path.with_name("log.json")
        if path.name.endswith(".result.json"):
            return path.with_name(path.name[:-len("result.json")] + "log.json")
    return None


def m9_cases(expects, reports, pins, root):
    """The checker's wiring of the log module (planning/mvp-m9-plan.md,
    D-4) on current synthetic stand-ins, each reference the current build's:
    [(kind, name, ok, detail)]."""
    te_poc = report_for(expects["te-poc"], reports)
    anchor = report_for(expects["anchor"], reports)
    plain = current_log_standin(
        fixture(M9_FIXTURES["te-poc"]), expects["te-poc"], root)
    held = current_log_standin(
        fixture(M9_FIXTURES["anchor"]), expects["anchor"], root)
    boot = LOG.default_paths(root, "gcc", expects["te-poc"])[1].read_bytes()
    board = uboot_form(hart_zero(plain), len(boot), zlib.crc32(boot),
                       hashlib.md5(boot).hexdigest())
    record_line = next(line for line in plain.split("\n")
                       if line.startswith("BE_MVP:19 LOG record seq=6 "))
    looks = plain.replace(record_line, g(0, record_line))

    def judged(image, text, report_data, mode="direct", **options):
        if mode == "direct":
            defaults = {"sbi_version": "2.0", "toolchain": "gcc",
                        "build_root": root}
        else:
            image_data = LOG.default_paths(
                root, "gcc", expects[image])[1].read_bytes()
            defaults = {"toolchain": "gcc", "build_root": root,
                        "image_data": image_data,
                        "image_bytes": len(image_data),
                        "image_crc32": zlib.crc32(image_data),
                        "image_md5": hashlib.md5(image_data).hexdigest()}
        options = dict(defaults, **options)
        return evaluate(text, expects[image], mode, pins, report_data,
                        **options)

    def digest_of(seq):
        """A record line's edit: its digest another's."""
        def change(parts):
            index = next(index for index, line in enumerate(parts)
                         if line.startswith(f"BE_MVP:19 LOG record seq={seq} "))
            parts[index] = re.sub(r"digest=[0-9a-f]{64}$", "digest=" +
                                  hashlib.sha256(b"wrong").hexdigest(),
                                  parts[index])
        return change
    cases = []
    verdict, record = judged("te-poc", plain, te_poc)
    export = record.get("log_export")
    page = LOG.encode(*LOG.read_export(LOG.render(export))[:2]) \
        if export else None
    cases.append(("wiring", "te-poc's M9 capture: PASS, closed, every "
                  "digest recomputed equal, and its log.json rebuilds the "
                  "page", verdict == "PASS" and record["log"]["state"] ==
                  "closed" and all(row.get("recomputed") == "equal" for row
                                   in record["log"]["records"][:-1]) and
                  page is not None and len(page) == LOG.PAGE_BYTES,
                  record["findings"]))
    verdict, record = judged("anchor", held, anchor)
    cases.append(("wiring", "anchor's M9 capture: PASS, no MEASURED line, "
                  "DOMAIN_TERMINATED's digest the launch register",
                  verdict == "PASS" and "BE_MVP:06 MEASURED" not in held,
                  record["findings"]))
    verdict, record = judged("anchor", held, anchor,
                             measured=PINNED_MEASUREMENT)
    cases.append(("kind1", "anchor's M9 capture with the pinned measurement "
                  "of the retained fixtures, refused", verdict == "FAIL" and
                  any("the pinned measurement serves" in finding
                      for finding in record["findings"]),
                  record["findings"]))
    flip = current_log_standin(
        fixture(M9_FIXTURES["self-report-flip"]),
        expects["self-report-flip"], root)
    verdict, record = judged("self-report-flip", flip, anchor)
    cases.append(("kind5", "self-report-flip's M9 capture: PASS with exactly "
                  "its one declared finding", verdict == "PASS" and
                  record["log_declared"] == [LOG.FLIP_FINDING] and not
                  record["findings"], record["findings"]))
    verdict, record = judged("anchor", flip, anchor)
    cases.append(("kind5", "self-report-flip's capture judged as the "
                  "nominal anchor's, refused for mvp-rodata alone: its "
                  "printed digest not the nominal image's bytes, and the "
                  "self-report", verdict == "FAIL" and LOG.FLIP_FINDING in
                  record["findings"] and all(
                      "mvp-rodata" in finding
                      for finding in record["findings"]),
                  record["findings"]))
    verdict, record = judged("te-poc", board, te_poc, "uboot")
    cases.append(("wiring", "te-poc's M9 capture in the board's U-Boot "
                  "form, its loader observation beside the log: PASS",
                  verdict == "PASS", record["findings"]))
    verdict, record = judged("te-poc", forged_loader_block(
        board, hashlib.md5(boot).hexdigest(), "0" * 32), te_poc, "uboot")
    cases.append(("kind1", "a forged loader block before an M9 log, refused",
                  verdict == "FAIL" and any(
                      "2 U-Boot autoboot lines" in finding
                      for finding in record["findings"]),
                  record["findings"]))
    verdict, record = judged("te-poc", looks, te_poc)
    cases.append(("kind2", "a guest-prefixed look-alike of a record line, "
                  "no record and a mixed line", verdict == "FAIL" and all(
                      any(wanted in finding for finding in record[
                          "findings"]) for wanted in (
                          "mixed line", "seq=7 is not the line's position 6")),
                  record["findings"]))
    for kind, image, text, report_data, name, wanted in (
            ("kind3", "te-poc", relogged(plain, digest_of(9)), te_poc,
             "domain 0's kernel", "kernel-image's printed digest"),
            ("kind3", "anchor", relogged(held, digest_of(13)), anchor,
             "the secret page", "secret-page's printed digest"),
            ("kind3", "anchor", relogged(held, digest_of(3)), anchor,
             "mvp-text's range", "mvp-text's printed digest")):
        verdict, record = judged(image, text, report_data)
        cases.append((kind, f"{image}'s M9 capture with a wrong digest at "
                      f"{name}, its registers recomputed: the replay "
                      f"passes, the recomputation does not",
                      verdict == "FAIL" and any(
                          wanted in finding for finding in record[
                              "findings"]) and not any(
                          "replay" in finding for finding in record[
                              "findings"]), record["findings"]))
    cases.append(("wiring", "log.json in the run record: beside result.json "
                  "and STEM.result.json, or at --log-json", [
                      log_json_path(given, result) for given, result in (
                          (None, "RUN/result.json"),
                          (None, "suite/gcc-te-poc.1.result.json"),
                          ("OUT/log.json", "RUN/result.json"),
                          (None, "RUN/other.json"), (None, None))] == [
                      pathlib.Path("RUN/log.json"),
                      pathlib.Path("suite/gcc-te-poc.1.log.json"),
                      pathlib.Path("OUT/log.json"), None, None], []))
    return cases


def probe_received(text, data, sizes=None):
    """probe-console-input's capture TEXT as if it had received DATA: its
    lines of SIZES bytes (64 each by default) and its counts."""
    sizes = sizes or [64] * ((len(data) + 63) // 64)
    rows, at = [], 0
    for size in sizes:
        at += size
        rows.append(f"BE_MVP:PROBE console-input bytes={at} "
                    f"hex={data[at - size:at].hex()}")
    parts = lines(text)
    index = where(parts, "BE_MVP:PROBE console-input total=")
    parts[index:index + 1] = rows + [
        f"BE_MVP:PROBE console-input total={len(data)} polls=2030 "
        f"nonzero_polls={len(rows)} max_per_poll=64 errors=0 sha256="
        f"{hashlib.sha256(data).hexdigest()[:16]}"]
    return text_of(parts)


def session_options(image, fixtures=SESSION_FIXTURES, sessions=None,
                    **extra):
    """A session fixture's options (M7-4's, or FIXTURES'): its keys, its
    nonce, and its scenario's session file, as tests/session-typist.py
    gives them; SESSIONS (m7_sessions()) gives the file of an earlier
    guest where its scenario's own has changed since."""
    name = fixtures[image]
    scenario = image[:-len("-shell")]
    path = (sessions or {}).get(scenario, MVP_DIR / "scenarios" / scenario /
                                "sessions" / "shell.json")
    return dict({"sbi_version": "2.0",
                 "typed": (FIXTURES / f"{name}.typed.txt").read_text(
                     encoding="ascii"),
                 "nonce": (FIXTURES / f"{name}.nonce.txt").read_text(
                     encoding="ascii").strip(),
                 "session": path.read_bytes()}, **extra)


def hostile_bare(text, forged):
    """The hostile capture with its G0 line FORGED bare, as hart 0's or a
    line of G1's would be."""
    return replace_in(text, g(0, forged), g(0, forged), forged)


def m74_cases(expects, reports, measured):
    """M7-4's cases (planning/mvp-m7-plan.md, D-4, D-11), judged against
    the expectations EXPECTS they were made with (PRE_M9's): the hostile
    guest's capture, each
    typed session with its keys, nonce, and session file; a session
    without its keys or with another nonce; and the hostile capture with a
    forged line bare. Each with M7's guest's session files (m7_sessions()),
    and an anchor capture measured as MEASURED gives."""
    era = m7_sessions()
    hostile = fixture(HOSTILE_FIXTURE)
    cases = [("M7-4 hostile", "hostile", "direct", hostile,
              {"sbi_version": "2.0"}, "PASS")]
    for image, name in SESSION_FIXTURES.items():
        cases.append((f"M7-4 {image}", image, "direct", fixture(name),
                      session_options(image, sessions=era, measured=measured,
                                      report=report_for(expects[image],
                                                        reports)), "PASS"))
    two = fixture(SESSION_FIXTURES["two-guests-shell"])
    options = session_options("two-guests-shell", sessions=era)
    del options["typed"]
    return cases + [
        ("M7-4 two-guests-shell without its keys", "two-guests-shell",
         "direct", two, options, "FAIL"),
        ("M7-4 two-guests-shell with another run's nonce",
         "two-guests-shell", "direct", two,
         session_options("two-guests-shell", sessions=era,
                         nonce="0123456789abcdef"),
         "FAIL"),
        ("M7-4 two-guests-shell against two-guests' expectation",
         "two-guests", "direct", two, {"sbi_version": "2.0"}, "FAIL"),
        ("M7-4 hostile, a forged run line bare", "hostile", "direct",
         hostile_bare(hostile, FORGED_RUN), {"sbi_version": "2.0"}, "FAIL"),
        ("M7-4 hostile, a forged prefix bare", "hostile", "direct",
         hostile_bare(hostile, FORGED_PREFIX), {"sbi_version": "2.0"},
         "FAIL"),
    ]


def self_test(expects, pins, reports, measured, current, prior, latest,
              era, era_references, root):
    """The cases, each fixture against the expectations its capture was
    made with: EXPECTS (te-poc's and anchor's at 366c8af4, PRE_M6, and
    two-guests' at ae3e9537, PRE_M7), for M6's fixtures CURRENT (every
    scenario's at ae3e9537, PRE_M7), for M7's PRIOR (every scenario's at
    ca48456f, PRE_M9), and for M9's retained captures against ERA; current
    stand-ins use LATEST and the build at ROOT. M7's, M7-4's, and M9's
    retained captures are judged with M7's guest (m7_pins(),
    m7_sessions()), the current stand-ins with PINS."""
    failed = 0
    previous, m1, m2 = m0_pins(), m1_pins(), m2_pins()
    m7 = m7_pins()
    report = report_for(expects["te-poc"], reports)
    anchor = report_for(expects["anchor"], reports)
    pinned = PINNED_MEASUREMENT
    base_cases = []
    for name, image, mode, text, options, wanted in self_cases():
        table = latest if image == "firmware-version" else expects
        if image == "firmware-version":
            options = dict(options, toolchain="gcc", build_root=root)
        base_cases.append((name, image, mode, text, options, wanted,
                           previous, table))
    cases = base_cases + \
        [case + (m1, expects) for case in te_poc_cases(report)] + \
        [case + (m2, expects) for case in anchor_cases(anchor, pinned)] + \
        [case + (expects,) for case in uboot_cases(m2, previous)] + \
        [case + (m2, current)
         for case in m6_cases(current, reports, pinned)] + \
        [case + (m7, prior)
         for case in m7_cases(prior, reports, pinned)] + \
        [case + (m7, prior)
         for case in m74_cases(prior, reports, pinned)] + \
        [case + (m7, era)
         for case in m9_fixture_cases(era, reports, era_references)] + \
        [case + (pins, latest)
         for case in current_m9_fixture_cases(latest, reports, root)]
    cases += [(name, "two-guests", "direct", text, {
        "sbi_version": "2.0", "toolchain": "gcc", "build_root": root},
        wanted, pins, {"two-guests": table})
        for name, table, text, wanted in boundary_cases(latest, root)]
    cases += [(name, image, "direct", text, {
        "sbi_version": "2.0", "toolchain": "gcc", "build_root": root},
        "PASS", pins, latest)
        for name, image, text in control_negative_cases(latest, root)]
    classes = {}
    for name, image, mode, text, options, wanted, case_pins, table in cases:
        verdict, record = evaluate(text, table[image], mode, case_pins,
                                   **options)
        failed += verdict != wanted
        if name.startswith("M9 "):
            run = "refused" if verdict == "REFUSED" else (
                record.get("log") or {}).get("contract", {}).get("run")
            classes[run, verdict == wanted] = classes.get(
                (run, verdict == wanted), 0) + 1
        why = "" if verdict == wanted else \
            f" {record['findings'][:3] + record['stops'][:2]}"
        print(f"{'ok  ' if verdict == wanted else 'FAIL'} {name}: "
              f"{verdict}{why}")
    # Each new rule's smallest edit: FAIL, for its own finding.
    edits = [row for row in anchor_mutations(anchor)
             if row[2] in ANCHOR_SELF_EDITS]
    for _, _, name, text, wanted, data in edits:
        verdict, record = evaluate(text, expects["anchor"], "direct", m2,
                                   data, sbi_version="2.0",
                                   measured=pinned)
        ok = verdict == "FAIL" and any(wanted in finding
                                       for finding in record["findings"])
        failed += not ok
        print(f"{'ok  ' if ok else 'FAIL'} anchor, {name}: {verdict}"
              f"{'' if ok else ' ' + str(record['findings'][:3])}")
    checks = len(edits) + (len(edits) != len(ANCHOR_SELF_EDITS))
    failed += len(edits) != len(ANCHOR_SELF_EDITS)
    # The uboot mode's rules, each one's smallest edit: FAIL, for its own
    # finding.
    for _, base, name, text, wanted in uboot_mutations():
        verdict, record = evaluate(text, expects["two-guests"], "uboot",
                                   previous if base == "quboot" else m2,
                                   **BASE_OPTIONS[base])
        ok = verdict == "FAIL" and any(wanted in finding
                                       for finding in record["findings"])
        checks += 1
        failed += not ok
        print(f"{'ok  ' if ok else 'FAIL'} uboot, {name}: {verdict}"
              f"{'' if ok else ' ' + str(record['findings'][:3])}")
    # The parser's one pass: a capture's streams and line findings.
    capture = Capture(fixture("qemu-two-guests-gcc"),
                      ("BE_MVP_G0: ", "BE_MVP_G1: "))
    for name, ok in (
            ("both domains' lines", [len(lines) for lines in
                                     capture.domains] == [65, 65]),
            ("hart 0's stream", len(capture.monitor) == 29),
            ("no line finding", capture.findings == []),
            ("the loader's lines", capture.first == len(capture.loader) + 1),
            ("alternations", alternations(capture.order) >= 8)):
        checks += 1
        failed += not ok
        print(f"{'ok  ' if ok else 'FAIL'} parse: {name}")
    # M15-3d: a readback of the unit's (a controls failure's DETAIL) where
    # the expectation holds the unit, and in no other run.
    unit = Line(1, "BE_MVP:DETAIL domain=1 hart=2 register=unit-csts "
                   "wanted=0x0 readback=0x1")
    for image, wanted in (("io-service", 0), ("two-guests", 1)):
        if image in latest:
            found = []
            detail_findings("controls", {"fail": "controls"}, unit,
                            latest[image], None, found)
            checks += 1
            failed += len(found) != wanted
            print(f"{'ok  ' if len(found) == wanted else 'FAIL'} the unit's "
                  f"DETAIL in {image}'s run: {found[:1]}")
    # M18: restart's DETAIL forms (4.4), where the expectation holds its
    # restart section, and in no other run.
    if "two-guests" in latest:
        plain = latest["two-guests"]
        restart = dict(plain, restart={})
        entered = argparse.Namespace(matched={("BE_MVP:10", 1)})
        exit_ = ("BE_MVP:DETAIL domain=1 hart=2 cause=0x15 pc=0x80200000 "
                 "tval=0x84000000 htval=0x21000000 htinst=0x0 spvp=0 "
                 "vsatp=0x0")
        controls = ("BE_MVP:DETAIL domain=1 hart=2 hgatp=0x0 "
                    "hstatus_controls=0x0 hedeleg=0x0 hideleg=0x0 "
                    "hcounteren=0x0 sie=0x0 henvcfg=0x0")
        copy = ("BE_MVP:DETAIL domain=1 hart=2 register=copy-image "
                "wanted=0x1000 readback=0xa5")
        point = ("BE_MVP:DETAIL domain=1 hart=2 register=point-hgatp "
                 "wanted=0x0 readback=0x1")
        for name, klass, text, expect, wanted in (
                ("an exit, shorter", "guest-page-fault", exit_, restart, 0),
                ("an exit with its count", "guest-page-fault",
                 exit_ + " exits=3", restart, 1),
                ("the shorter exit elsewhere", "guest-page-fault", exit_,
                 plain, 1),
                ("the controls, shorter", "controls", controls, restart, 0),
                ("the controls with vstimecmp", "controls",
                 controls + " vstimecmp=0x0", restart, 1),
                ("hart 0's copy, class boot", "boot", copy, restart, 0),
                ("hart 0's copy elsewhere", "boot", copy, plain, 1),
                ("a step's control", "restart", point, restart, 0),
                ("an unnamed register", "restart",
                 point.replace("point-hgatp", "point-"), restart, 1)):
            found = []
            detail_findings(klass, {"fail": klass}, Line(1, text), expect,
                            entered, found)
            checks += 1
            failed += len(found) != wanted
            print(f"{'ok  ' if len(found) == wanted else 'FAIL'} restart's "
                  f"DETAIL: {name}: {found[:1]}")
    # M16: remap's rules on two synthetic protocols (remap_cases()), and
    # its test rows' and unmet guests' (remap_test_cases()).
    for name, ok, detail in remap_cases(pins) + (remap_test_cases(
            latest, reports, root, pins) if "remap" in latest else []):
        checks += 1
        failed += not ok
        print(f"{'ok  ' if ok else 'FAIL'} remap: {name}"
              f"{'' if ok else ' ' + str(detail)[:300]}")
    # M18-3b: restart's rules on a synthetic stream (restart_cases()).
    for name, ok, detail in restart_cases():
        checks += 1
        failed += not ok
        print(f"{'ok  ' if ok else 'FAIL'} restart: {name}"
              f"{'' if ok else ' ' + str(detail)[:300]}")
    # Item 191's mark on a synthetic stream (mgmt_cases()).
    for name, ok, detail in mgmt_cases(pins, expects["anchor"]):
        checks += 1
        failed += not ok
        print(f"{'ok  ' if ok else 'FAIL'} item 191: {name}"
              f"{'' if ok else ' ' + str(detail)[:300]}")
    # The stopped board run: every rule holds but the alternation floor.
    _, board = evaluate(fixture(BOARD_STOP6), expects["two-guests"], "kexec",
                        previous, kexec_fdt=BOARD_STOP6_FDT)
    ok = board["findings"] == BOARD_STOP6_FINDINGS and \
        board["fields"].get("records") == "138" and \
        board["fields"].get("wakes") == "3" and \
        board["fields"].get("alternations") == "5"
    checks += 1
    failed += not ok
    print(f"{'ok  ' if ok else 'FAIL'} board stop 6: the alternation finding "
          f"alone{'' if ok else ' ' + str(board['findings'][:3])}")
    # The pid-1 te-poc run: every rule holds but M0's rejected substring.
    _, pid1 = evaluate(fixture(PID1_STOP6), expects["te-poc"], "direct", m1,
                       report=report, sbi_version="2.0")
    # The stopped no-inject board run: its own FAIL and DETAIL lines and
    # the guest lines after the first FAIL, exactly.
    _, fallback = evaluate(fixture(BOARD_NO_INJECT), expects["no-inject"],
                           "kexec", m1, report=report,
                           kexec_fdt=BOARD_NO_INJECT_FDT)
    # M0's scenario and M1's under the current pins: the kernel comparison
    # alone.
    _, moved = evaluate(fixture("qemu-two-guests-gcc"), expects["two-guests"],
                        "direct", pins, sbi_version="2.0")
    _, moved1 = evaluate(fixture("qemu-te-poc-gcc"), expects["te-poc"],
                         "direct", pins, report=report, sbi_version="2.0")
    # Hart 0's lines alone are terminal: a domain line holding :14's text
    # after hart 0 stopped short is none.
    parts = lines(fixture("qemu-te-poc-gcc"))
    verdict, short = evaluate(
        text_of(parts[:where(parts, "BE_MVP:13 ")] +
                [g(0, "BE_MVP:14 SHUTDOWN type=0 reason=0"), ""]),
        expects["te-poc"], "direct", m1, report=report, sbi_version="2.0")
    # Item 137: the shim-rule variant's FAIL line is a fail marker, and its
    # finding comes first.
    _, shim_failed = evaluate(shim_rule_failed(fixture("qemu-shim-rule-gcc")),
                              expects["shim-rule"], "direct", previous,
                              sbi_version="2.0")
    # The stopped M2 board run (Plan revision M2-A): its probe among the
    # costs as served in hart 2's request 1's wait, and the counts the
    # board's check recorded.
    waited_verdict, waited = evaluate(
        fixture(BOARD_PING_WAIT), expects["anchor"], "kexec", m2, anchor,
        kexec_fdt=BOARD_PING_WAIT_FDT, measured=pinned)
    # The uboot fixtures: uboot_form's of their sources, and their facts.
    _, on_board = evaluate(fixture(BOARD_UBOOT), expects["two-guests"],
                           "uboot", m2, **uboot_options(BOARD_UBOOT))
    _, in_qemu = evaluate(fixture(QEMU_UBOOT), expects["two-guests"],
                          "uboot", previous, **uboot_options(QEMU_UBOOT))
    # M7-4's: a forged line bare is rejected for being where it is
    # (D-4); a shell's keys give its :18 (src/mvp-input.c's table).
    hostile = fixture(HOSTILE_FIXTURE)
    _, bare_run = evaluate(hostile_bare(hostile, FORGED_RUN),
                           prior["hostile"], "direct", m7,
                           sbi_version="2.0")
    _, bare_prefix = evaluate(hostile_bare(hostile, FORGED_PREFIX),
                              prior["hostile"], "direct", m7,
                              sbi_version="2.0")
    model, drops, selected, firsts = input_model(
        b"echo x\r~0~~a\r~1~x~2b\r~0\n", [0])
    qemu_facts = {"boot_hart": "6", "rule_hart": "6", "spl_banner": "none",
                  "fdt_loaded": "0xff73a250", "fdt_in_place": "true",
                  "fdt": "0x00000000ff73a250", "load_digest_kind": "crc32",
                  "load_digest": "de60ac10"}
    reports_io = [denial_report(text, True) for text in (
        "MVPINIT 17 ACCESS n=1 op=sw gpa=0x30010004 value=0x0 expect=deny "
        "signo=11 code=2 outcome=denied",
        "MVPINIT 19 FILE op=uload gpa=0x40010000 id=190 result=denied",
        "MVPINIT 17 ACCESS n=2 op=ld gpa=0x3010010 value=0x0 expect=deny "
        "signo=0 code=0 outcome=landed",
        "MVPINIT 19 FILE op=uload gpa=0x40010000 id=190 result=landed",
        "MVPINIT 17 ACCESS n=1 op=sw gpa=0x3010030 value=0x1 expect=land "
        "signo=0 code=0 outcome=landed",
        "MVPINIT 19 FILE op=store gpa=0x40010000 id=190 result=0")]
    for name, ok, findings in (
            ("pid 1's three handled faults, rejected 'unhandled signal' alone",
             len(pid1["findings"]) == 3 and all(
                 "rejected 'unhandled signal'" in finding
                 for finding in pid1["findings"]), pid1["findings"]),
            ("board no-inject stop 6: both domain harts' fallback lines and "
             "the guest lines after the first FAIL, exactly",
             fallback["findings"] == BOARD_NO_INJECT_FINDINGS and
             fallback["terminal"] == "fail-marker", fallback["findings"]),
            ("M0's capture fails the current pins on the kernel alone",
             moved["findings"] and all(" is not the pin 0x" in finding
                                       for finding in moved["findings"]),
             moved["findings"]),
            ("M1's capture fails the current pins on the kernel alone",
             moved1["findings"] and all(" is not the pin 0x" in finding
                                        for finding in moved1["findings"]),
             moved1["findings"]),
            ("a domain line is never terminal",
             verdict == "FAIL" and short["terminal"] == "none",
             short["findings"]),
            ("the shim-rule variant's FAIL line (item 137): its finding "
             "first, a fail marker", shim_failed["result"] == "FAIL" and
             shim_failed["terminal"] == "fail-marker" and
             "item 137" in shim_failed["findings"][0],
             shim_failed["findings"]),
            ("board anchor stop 6 (Plan revision M2-A): the probe in hart "
             "2's request 1's wait among the costs, the counts as recorded",
             waited_verdict == "PASS" and {
                 key: value for key, value in waited["costs"].items()
                 if "_ping_" in key} == BOARD_PING_WAIT_COSTS and all(
                     waited["fields"].get(key) == value for key, value in
                     BOARD_PING_WAIT_COUNTS.items()), waited["findings"]),
            ("the uboot fixtures, uboot_form's of their sources",
             all(uboot_fixture(name) == fixture(name)
                 for name in UBOOT_FIXTURES), []),
            ("the board's U-Boot facts, as its lines give them",
             all(on_board["fields"].get(key) == value for key, value in
                 dict(BOARD_UBOOT_FACTS, fdt="0x00000002fbd6b000").items()),
             on_board["findings"]),
            ("QEMU's U-Boot facts, the boot hart the banner's",
             all(in_qemu["fields"].get(key) == value
                 for key, value in qemu_facts.items()),
             in_qemu["findings"]),
            ("M7-4: hostile, a forged run line bare, as hart 0's",
             any("a forged line as hart 0's" in finding
                 for finding in bare_run["findings"]),
             bare_run["findings"]),
            ("M7-4: hostile, a forged prefix bare, as G1's",
             any("a forged line as G1's" in finding
                 for finding in bare_prefix["findings"]),
             bare_prefix["findings"]),
            ("M7-4: the input table: no focus, a literal ~, an ungranted "
             "digit, bad sequences (a digit of no domain among them), a "
             "selection again, CR and LF",
             (bytes(model[0]), bytes(model[1]), selected, firsts,
              {key: value for key, value in drops.items() if value}) ==
             (b"~a\rb\r\n", b"", [0, 0], ["no-focus", "no-grant",
                                           "bad-sequence"],
              {"no-focus": 7, "no-grant": 1, "bad-sequence": 2}),
             [model, drops, selected, firsts]),
            ("M15-3f: an I/O guest's denial reports: a denied access and a "
             "uload, each observed; another outcome or result is not; a "
             "landed access and another file op are no reports",
             [(report or {}).get("observed") for report in reports_io] ==
             [True, True, False, False, None, None], reports_io)):
        checks += 1
        failed += not ok
        print(f"{'ok  ' if ok else 'FAIL'} {name}"
              f"{'' if ok else ' ' + str(findings[:3])}")
    # M9's log (planning/mvp-m9-plan.md, D-4): tests/log_module.py's cases
    # (the profile's vectors, the round trip, the reader, the expectation's
    # section, and the plan's five kinds of negatives, each reference
    # frozen), then the checker's wiring on M9's fixtures, each reference
    # the build's; and M9's fixtures by run class, each as declared.
    print("BE_MVP_LOG_FIXTURES: " + " ".join(
        f"{run}={count}" + ("" if ok else "-not-as-declared")
        for (run, ok), count in sorted(classes.items(), key=str)))
    kinds = {}
    for kind, name, ok, detail in LOG.self_cases() + m9_cases(
            latest, reports, pins, root):
        checks += 1
        failed += not ok
        kinds[kind] = kinds.get(kind, 0) + 1
        print(f"{'ok  ' if ok else 'FAIL'} log [{kind}] {name}"
              f"{'' if ok else ' ' + str(detail)[:300]}")
    print("BE_MVP_LOG_CASES: " + " ".join(
        f"{kind}={count}" for kind, count in sorted(kinds.items())))
    total = len(cases) + checks
    print(f"BE_MVP_CAPTURE_SELF_TEST: {'PASS' if not failed else 'FAIL'} "
          f"cases={total} failed={failed}")
    return 0 if not failed else 1

# ----------------------------------------------------------- mutation test
MUTATION_SEED = 0x4d30   # "M0"


def g(domain, body):
    return f"BE_MVP_G{domain}: {body}"


def named_mutations():
    """(claim, base, name, mutated text, a finding the rejection names)."""
    two = fixture("qemu-two-guests-gcc")
    hart6 = fixture("qemu-two-guests-clang-hart6")
    kexec = kexec_form(two)
    fallback = fixture("qemu-ring-full-gcc")
    rdcycle = fixture("qemu-rdcycle-clang")
    payload = fixture("qemu-payload-gcc")
    refused = fixture("qemu-plic-gcc-refused")
    platform = fixture("qemu-probe-platform-gcc")
    shut0 = "BE_MVP:12 DOMAIN_SHUTDOWN hart=1 domain=0"
    shut1 = "BE_MVP:12 DOMAIN_SHUTDOWN hart=2 domain=1"
    command = "Kernel command line:"
    late = g(0, "[    9.000000] late")
    return [
        ("missing line", "two", "a control line, BE_MVP:05 for G1",
         delete(two, "BE_MVP:05 DOMAIN_RAM_CLEARED domain=1"),
         "order expects"),
        ("missing line", "two", "an R3 line", delete(two, "BE_R3:04"),
         "order expects"),
        ("missing line", "two", "the SHIM line", delete(two, SHIM_TAG),
         "no BE_K3_B3 SHIM line"),
        ("missing line", "two", "G1's RESULT line",
         delete(two, g(1, "MVPINIT 05 RESULT pass")), "G1 lacks"),
        ("missing line", "two", "G0's power-down line",
         delete(two, g(0, "[    1.729012] reboot: Power down")), "G0 lacks"),
        ("missing line", "two", "G0's Sstc timer line",
         delete(two, g(0, "[    0.001044] riscv-timer")), "G0 lacks"),
        ("binding", "two", "BE_MVP:09 naming another hart",
         replace_in(two, "BE_MVP:09 HART_READY hart=1", "hart=1", "hart=3"),
         "is not 'BE_MVP:09"),
        ("binding", "two", "BE_MVP:12 naming another hart",
         replace_in(two, shut1, "hart=2", "hart=1"), "binding names"),
        ("binding", "two", "BE_MVP:10 naming the other domain",
         replace_in(two, "BE_MVP:10 DOMAIN_ENTERED hart=2", "domain=1",
                    "domain=0"), "order expects"),
        ("binding", "two", "BE_MVP:03 with G1's VMID for G0",
         replace_in(two, "BE_MVP:03 GSTAGE_BUILT_REWALKED domain=0", "vmid=1",
                    "vmid=2"), "is not 'BE_MVP:03"),
        ("binding", "two", "G1's command line under G0's prefix",
         replace_in(two, g(1, "[    0.000000] " + command), "BE_MVP_G1: ",
                    "BE_MVP_G0: "), "names guest '1'"),
        ("mixed line", "two", "two domains' lines in one",
         replace_in(two, g(0, "[    0.000000] Zone ranges:"), "ranges:",
                    "ranges:" + g(1, "[    0.000000] Zone ranges:")),
         "mixed line"),
        ("mixed line", "two", "two init lines in one",
         replace_in(two, g(0, "MVPINIT 05 RESULT pass"), "pass",
                    "passMVPINIT 06 POWER_OFF"), "mixed G0 line"),
        ("mixed line", "two", "a kernel timestamp inside a line",
         replace_in(two, g(1, "[    0.000000] Zone ranges:"), "ranges:",
                    "ranges: [    0.000001] x"), "mixed G1 line"),
        ("mixed line", "two", "a domain prefix inside a control line",
         replace_in(two, "BE_MVP:13 ", "ticks=", g(0, "ticks=")),
         "mixed line"),
        ("overlap floor", "two", "the overlap below half the shorter",
         narrow_overlap(two), "overlap floor"),
        ("alternations", "two", "the domains' lines in two blocks",
         two_blocks(two), "alternations"),
        ("ipi=1", "two", "G0's shutdown without its IPI",
         replace_in(replace_in(two, shut0, "ipi=1", "ipi=0"), shut0,
                    "exits=157", "exits=156"), "ipi=0"),
        ("sums", "two", "sbi not the sum of the classes",
         replace_in(two, shut0, "sbi=156", "sbi=155"), "sum"),
        ("sums", "two", "exits not sbi + ipi",
         replace_in(two, shut1, "exits=157", "exits=158"), "sbi + ipi"),
        ("sums", "two", "records not the drained lines",
         replace_in(two, "BE_MVP:13 ", "records=138", "records=137"),
         "records=137"),
        ("sums", "two", "lines not the printed lines",
         replace_in(two, shut0, "lines=65", "lines=66"), "lines printed"),
        ("sums", "two", "overlap_ticks not the intervals'",
         replace_in(two, "BE_MVP:13 ", "overlap_ticks=0x28bfe93",
                    "overlap_ticks=0x28bfe94"), "overlap_ticks"),
        ("one shutdown", "two", "G1's shutdown missing",
         delete(two, shut1), "before 'BE_MVP:12"),
        ("one shutdown", "two", "BE_MVP:14 missing",
         delete(two, "BE_MVP:14 "), "stops before"),
        ("after :14", "two", "a control line after BE_MVP:14",
         two + "BE_MVP:13 RUN_COMPLETE\n", "order expects nothing"),
        ("after :14", "two", "a domain line after BE_MVP:14",
         two + late + "\n", "after its BE_MVP:12"),
        ("after :14", "two", "BE_MVP:14 twice",
         two + "BE_MVP:14 SHUTDOWN type=0 reason=0\n",
         "order expects nothing"),
        ("started", "two", "started=3 with no start rule",
         replace_in(two, "BE_MVP:02 ", "3:1", "3:0").replace(
             "started=none", "started=3"), "started=3"),
        ("started", "hart6", "started=none with the start rule",
         replace_in(hart6, "BE_MVP:02 ", "started=6", "started=none"),
         "started=none"),
        ("started", "hart6", "started= not the shim's boot hart",
         replace_in(replace_in(hart6, "BE_MVP:02 ", "started=6",
                               "started=5"), "BE_MVP:02 ", "5:1", "5:0"),
         "started=5"),
        ("started", "hart6", "no start-rule line for boot hart 6",
         delete(hart6, RULE_TAG), "boot hart is 6"),
        ("started", "hart6", "the start rule naming another hart",
         replace_in(hart6, RULE_TAG, "0x6", "0x5"), "boot hart is 6"),
        ("started", "two", "a STARTED hart with started=none",
         replace_in(two, "BE_MVP:02 ", "4:1", "4:0"), "hart 4 status 0"),
        ("started", "shimrule", "the shim's FAIL line after the rule line",
         shim_rule_failed(fixture("qemu-shim-rule-gcc")), "item 137"),
        ("failure", "two", "a FAIL among a passing run's lines",
         insert(two, "BE_MVP:13 ", "BE_MVP:FAIL ring", after=False),
         "order expects"),
        ("marker", "two", "BE_MVP:01 without the MVP region",
         replace_in(two, "BE_MVP:01 ", " mvp_region=0x102064000", ""),
         "is not 'BE_MVP:01"),
        ("stop 3", "two", "a ring high-water mark above half",
         replace_in(two, shut0, "ring_peak=0xd0", "ring_peak=0x4008"),
         "stop condition 3"),
        ("counter", "two", "G0 using SBI TIME",
         replace_in(replace_in(replace_in(two, shut0, "time=0", "time=1"),
                               shut0, "sbi=156", "sbi=157"), shut0,
                    "exits=157", "exits=158"), "time=1"),
        ("marker", "two", "an IPI probe answered outside V=1",
         replace_in(two, "BE_MVP:11 IPI_PROBE hart=1", "spv=1", "spv=0"),
         "is not 'BE_MVP:11"),
        ("spv", "two", "an IPI probe answered in HS, with no management "
         "extension",
         replace_in(two, "BE_MVP:11 IPI_PROBE hart=2", "spv=1", "spv=0"),
         "the image has no management extension"),
        ("marker", "two", "hedeleg not a WARL reading",
         replace_in(two, "BE_MVP:09 HART_READY hart=2", "hedeleg=0xb15d",
                    "hedeleg=0xb15f"), "WARL"),
        ("marker", "two", "kernel_bytes not the pin",
         replace_in(two, "BE_MVP:04 ", "kernel_bytes=0x17b3b4",
                    "kernel_bytes=0x17b3b8"), "is not the pin"),
        ("marker", "two", "BE_MVP:10 ticks not G0's entered",
         replace_in(two, "BE_MVP:10 DOMAIN_ENTERED hart=1", "ticks=0xc934",
                    "ticks=0xc935"), "is not its BE_MVP:10 ticks"),
        ("console", "two", "untagged text among the markers",
         insert(two, "BE_MVP:13 ", "stray text", after=False),
         "untagged text"),
        ("console", "two", "text before a marker",
         replace_in(two, "BE_MVP:07 ", "BE_MVP:07", "x BE_MVP:07"),
         "text before the marker"),
        ("console", "two", "a byte outside 0x20-0x7e",
         replace_in(two, g(0, "[    0.000000] Zone ranges:"), "Zone",
                    "Zo\x01e"), "non-printable"),
        ("console", "two", "a line longer than the line buffer",
         replace_in(two, g(0, "[    0.000000] Zone ranges:"), "ranges:",
                    "ranges:" + "x" * 300), "line buffer"),
        ("console", "two", "the capture cut mid-line",
         cut(two, 20), "ends mid-line"),
        ("rejected", "two", "a rejected substring in a domain line",
         replace_in(two, g(1, "[    0.000000] Zone ranges:"), "Zone",
                    "Oops Zone"), "rejected 'Oops'"),
        ("domain", "two", "a STEP line out of order",
         replace_in(replace_in(two, g(0, "MVPINIT 03 STEP n=3/8"), "n=3/8",
                               "n=9/8"), g(0, "MVPINIT 03 STEP n=4/8"),
                    "n=4/8", "n=3/8"), "G0"),
        ("domain", "two", "an init line twice",
         insert(two, g(1, "MVPINIT 05 RESULT pass"),
                g(1, "MVPINIT 05 RESULT pass")), "appears 2 times"),
        ("domain", "two", "memory beyond the window",
         replace_in(two, g(0, "[    0.024882] Memory:"), "62008K/",
                    "70000K/"), "exceeds"),
        ("cross-stream", "two", "G0's BE_MVP:11 before its first line",
         insert(delete(two, "BE_MVP:11 IPI_PROBE hart=1"),
                "BE_MVP:10 DOMAIN_ENTERED hart=1",
                lines(two)[where(lines(two), "BE_MVP:11 IPI_PROBE hart=1")]),
         "before its first line"),
        ("cross-stream", "two", "a G1 line before G1's BE_MVP:10",
         insert(delete(two, g(1, "[    0.000000] Linux version")),
                "BE_MVP:08 HART_STARTED hart=2",
                lines(two)[where(lines(two), g(1, "[    0.000000] Linux "
                                                 "version"))]),
         "before its BE_MVP:10"),
        ("firmware", "two", "another SBI version in the banner",
         replace_in(two, "Runtime SBI Version", "2.0", "3.0"),
         "SBI version"),
        ("kexec", "kexec", "the handoff FDT not the loader's",
         kexec.replace("FDT image at 108400000", "FDT image at 108600000"),
         "is not the loader's"),
        ("kexec", "kexec", "the kexec from hart 3 without the start rule",
         kexec.replace("from hart id 0", "from hart id 3"), "boot hart is 3"),
        ("kexec", "kexec", "no Bye...", kexec.replace("Bye...", "Bye"),
         "'bye' lines"),
        ("kexec", "kexec", "the kexec entry not L",
         kexec.replace("new kernel at 108000000", "new kernel at 102000000"),
         "kexec entry"),
        ("kexec", "kexec", "the shim's FDT not the handoff's",
         re.sub(r"(?<=SHIM hart=0x0{16} shim=0x0000000108000000 fdt=0x)"
                r"[0-9a-f]{16}", "0000000108600000", kexec),
         "not the handoff's"),
        ("fallback", "fallback", "a domain line before the fallback",
         insert(fallback, "BE_MVP:10 DOMAIN_ENTERED hart=2",
                g(1, "[    0.000000] Linux version 7.2.0")),
         "domain line before the fallback"),
        ("fallback", "fallback", "BE_MVP:11 before the fallback",
         insert(fallback, "BE_MVP:10 DOMAIN_ENTERED ",
                "BE_MVP:11 IPI_PROBE hart=1 domain=0 sent=0x1 received=0x2 "
                "answered=0x3 spv=1", 1), "BE_MVP:11 before the first FAIL"),
        ("fallback", "fallback", "a DETAIL naming no domain hart",
         replace_in(fallback, "BE_MVP:DETAIL domain=0", "hart=1", "hart=0"),
         "does not name a domain hart"),
        ("fallback", "fallback", "another class first",
         replace_in(fallback, "BE_MVP:FAIL ring", "ring", "ipi"),
         "expected 'BE_MVP:FAIL ring'"),
        ("fallback", "fallback", "no DETAIL at all",
         delete(delete(fallback, "BE_MVP:DETAIL "), "BE_MVP:DETAIL "),
         "0 DETAIL"),
        ("fallback", "fallback", "a third FAIL",
         fallback + "BE_MVP:FAIL ring\n", "3 fallback FAIL"),
        ("fallback", "fallback", "hart 0's shutdown after the fallback",
         fallback + "BE_MVP:14 SHUTDOWN type=0 reason=0\n",
         "fallback line"),
        ("failure", "rdcycle", "the DETAIL naming the other domain",
         replace_in(rdcycle, "BE_MVP:DETAIL ", "domain=0 hart=1",
                    "domain=1 hart=2"), "names domain 1, expected 0"),
        ("failure", "rdcycle", "a cause that does not fit",
         replace_in(rdcycle, "BE_MVP:DETAIL ", "cause=0x16", "cause=0x2"),
         "does not fit"),
        ("failure", "rdcycle", "the DETAIL missing",
         delete(rdcycle, "BE_MVP:DETAIL "), "needs a BE_MVP:DETAIL"),
        ("failure", "rdcycle", "a line after the failure",
         rdcycle + "BE_MVP:12 DOMAIN_SHUTDOWN\n", "after the failure"),
        ("failure", "rdcycle", "another class",
         replace_in(rdcycle, "BE_MVP:FAIL ", "virtual-instruction",
                    "illegal-instruction"), "expected 'BE_MVP:FAIL"),
        ("failure", "rdcycle", "a domain line after the failure",
         rdcycle + late + "\n", "after the failure"),
        ("failure", "payload", "the failure after a later line",
         insert(payload, "BE_MVP:FAIL ", "BE_MVP:04 PAYLOAD_CHECKED "
                "kernel_bytes=0x17b3b4 image_size=0x1af628", after=False),
         "expected BE_MVP:03"),
        ("failure", "payload", "the failure before its line",
         delete(payload, "BE_MVP:03 GSTAGE_BUILT_REWALKED domain=1"),
         "precedes the end of BE_MVP:03"),
        ("failure", "payload", "a DETAIL for a class that takes none",
         insert(payload, "BE_MVP:FAIL ", "BE_MVP:DETAIL ticks=0x1"),
         "takes no BE_MVP:DETAIL"),
        ("refusal", "refused", "a FAIL firmware with no domain hart's boot",
         replace_in(replace_in(replace_in(refused, RULE_TAG, "0x1", "0x3"),
                               "BE_MVP:02 ", "1:0,", "1:1,"), "BE_MVP:02 ",
                    "3:1,", "3:0,").replace("started=1", "started=3"),
         "order expects"),
        ("refusal", "refused", "a refusal after BE_MVP:03",
         insert(refused, "BE_MVP:FAIL firmware",
                "BE_MVP:03 GSTAGE_BUILT_REWALKED domain=0", after=False),
         "does not follow BE_MVP:02"),
        ("refusal", "refused", "the refused hart not BE_MVP:02's",
         replace_in(refused, "BE_MVP:02 ", "started=1", "started=none"),
         "no declared refusal"),
        ("probe", "platform", "a probe line missing",
         delete(platform, "PROBE gpf access=store"), "order expects"),
        ("probe", "platform", "the IPI lines swapped",
         replace_in(replace_in(platform, "PROBE ipi mode=hs", "mode=hs",
                               "mode=xx"), "PROBE ipi mode=vs", "mode=vs",
                    "mode=hs").replace("mode=xx", "mode=vs"), "is not"),
        ("probe", "platform", "a domain line in a probe run",
         insert(platform, "BE_MVP:10 ", g(0, "[    0.000000] x")),
         "domain line"),
        ("probe", "platform", "the probe's BE_MVP:14 missing",
         delete(platform, "BE_MVP:14 "), "stops before"),
    ]


def prelude_mutations():
    """The prelude's rows (planning/mvp-m6-plan.md, D-3): exactly one form,
    whole, before BE_MVP:01, on M6's passing captures and M0's."""
    two, m6two = fixture("qemu-two-guests-gcc"), fixture(M6_FIXTURES[
        "two-guests"])
    valid, sealed = f"{CORE_PRELUDE} BOOT_VALIDATED", \
        f"{CORE_PRELUDE} CONFIG_SEALED"
    identity = re.search(r" identity=([0-9a-f]{16})", m6two).group(1)
    parts = lines(m6two)
    both = text_of(parts[:where(parts, valid)] + list(R3_PRELUDE) +
                   parts[where(parts, valid):])
    after = text_of(parts[:where(parts, sealed) + 1] + list(R3_PRELUDE) +
                    parts[where(parts, sealed) + 1:])
    return [
        ("prelude", "m6two", "BOOT_VALIDATED missing", delete(m6two, valid),
         "order expects"),
        ("prelude", "m6two", "CONFIG_SEALED missing", delete(m6two, sealed),
         "order expects"),
        ("prelude", "m6two", "the two lines swapped",
         swap(m6two, valid, sealed), "order expects"),
        ("prelude", "m6two", "CONFIG_SEALED's identity one digit off",
         replace_in(m6two, sealed, identity,
                    identity[:-1] + "0123456789abcdef"[
                        (int(identity[-1], 16) + 1) % 16]), "is not"),
        ("prelude", "m6two", "CONFIG_SEALED's inventory count",
         replace_in(m6two, sealed, "inventory=14", "inventory=13"), "is not"),
        ("prelude", "m6two", "CONFIG_SEALED's domain harts swapped",
         replace_in(m6two, sealed, "harts=0,1,2", "harts=0,2,1"), "is not"),
        ("prelude", "m6two", "R3's form before the MVP's", both,
         "order expects"),
        ("prelude", "m6two", "R3's form after the MVP's", after,
         "order expects"),
        ("prelude", "two", "the MVP's BOOT_VALIDATED among R3's lines",
         insert(two, "BE_R3:03 ", valid), "order expects"),
        ("prelude", "two", "R3's form without BE_R3:06",
         delete(two, "BE_R3:06 "), "order expects"),
    ]


BASES = {"two": ("qemu-two-guests-gcc", "two-guests", "direct"),
         "hart6": ("qemu-two-guests-clang-hart6", "two-guests", "direct"),
         "shimrule": ("qemu-shim-rule-gcc", "shim-rule", "direct"),
         "kexec": ("qemu-two-guests-gcc", "two-guests", "kexec"),
         "fallback": ("qemu-ring-full-gcc", "ring-full", "direct"),
         "rdcycle": ("qemu-rdcycle-clang", "rdcycle", "direct"),
         "payload": ("qemu-payload-gcc", "payload", "direct"),
         "refused": ("qemu-plic-gcc-refused", "two-guests", "direct"),
         "platform": ("qemu-probe-platform-gcc", "probe-platform",
                      "direct"),
         "tepoc": ("qemu-te-poc-gcc", "te-poc", "direct"),
         "anchor": (ANCHOR_FIXTURES["anchor"], "anchor", "direct"),
         "wrongm": (ANCHOR_FIXTURES["wrong-measurement"],
                    "wrong-measurement", "direct"),
         "ngc": (ANCHOR_FIXTURES["no-grant-check"], "no-grant-check",
                 "direct"),
         "k3anchor": (BOARD_PING_WAIT, "anchor", "kexec"),
         "uboot": (BOARD_UBOOT, "two-guests", "uboot"),
         "quboot": (QEMU_UBOOT, "two-guests", "uboot"),
         "m6two": (M6_FIXTURES["two-guests"], "two-guests", "direct"),
         "m6tepoc": (M6_FIXTURES["te-poc"], "te-poc", "direct"),
         "m6anchor": (M6_FIXTURES["anchor"], "anchor", "direct"),
         "m7two": (M7_FIXTURES["two-guests"], "two-guests", "direct"),
         "m7tepoc": (M7_FIXTURES["te-poc"], "te-poc", "direct"),
         "m7anchor": (M7_FIXTURES["anchor"], "anchor", "direct"),
         "m7input": (M7_FIXTURES["probe-console-input"],
                     "probe-console-input", "kexec"),
         "m74two": (SESSION_FIXTURES["two-guests-shell"], "two-guests-shell",
                    "direct"),
         "m74tepoc": (SESSION_FIXTURES["te-poc-shell"], "te-poc-shell",
                      "direct"),
         "m74anchor": (SESSION_FIXTURES["anchor-shell"], "anchor-shell",
                       "direct"),
         "m74hostile": (HOSTILE_FIXTURE, "hostile", "direct"),
         "m9two": (M9_FIXTURES["two-guests"], "two-guests", "direct"),
         "m9tepoc": (M9_FIXTURES["te-poc"], "te-poc", "direct"),
         "m9anchor": (M9_FIXTURES["anchor"], "anchor", "direct"),
         "m9wrongm": (M9_FIXTURES["wrong-measurement"],
                      "wrong-measurement", "direct"),
         "m9flip": (M9_FIXTURES["self-report-flip"], "self-report-flip",
                    "direct"),
         "c9two": (M9_FIXTURES["two-guests"], "two-guests", "direct"),
         "c9tepoc": (M9_FIXTURES["te-poc"], "te-poc", "direct"),
         "c9anchor": (M9_FIXTURES["anchor"], "anchor", "direct"),
         "c9wrongm": (M9_FIXTURES["wrong-measurement"],
                      "wrong-measurement", "direct"),
         "c9flip": (M9_FIXTURES["self-report-flip"], "self-report-flip",
                    "direct")}
# Each mode's options, or a base's own (the uboot fixtures' images).
BASE_OPTIONS = {"direct": {"sbi_version": "2.0"},
                "kexec": {"kexec_fdt": STAGING + align_up(BOARD_IMAGE_BYTES,
                                                          FDT_ALIGN)},
                "uboot": uboot_options(BOARD_UBOOT),
                "quboot": uboot_options(QEMU_UBOOT)}


def seeded_mutations(seed=MUTATION_SEED, current=None):
    """Single defects at seeded places: a line of either stream deleted or
    repeated, two neighbouring fixed lines swapped, the capture cut short
    at a line, and stray text inserted."""
    chooser = random.Random(seed)
    out = []
    for base in ("two", "hart6", "kexec", "anchor", "uboot", "m6two",
                 "m7two", "m74tepoc", "c9tepoc", "c9anchor"):
        text = kexec_form(fixture(BASES[base][0])) if base == "kexec" \
            else fixture(BASES[base][0])
        if base.startswith("c9"):
            text = current(BASES[base][1], text)
        parts = text.split("\n")
        first = next(index for index, line in enumerate(parts)
                     if line.startswith((RULE_TAG, SHIM_TAG)))
        marked = [index for index in range(first, len(parts) - 1)
                  if parts[index].strip()]
        monitor = [index for index in marked
                   if not parts[index].startswith("BE_MVP_G")]
        domain = [index for index in marked
                  if parts[index].startswith("BE_MVP_G")]
        prelude = [index for index in monitor
                   if index + 1 in monitor and
                   key_of(parts[index].strip("\r")) !=
                   key_of(parts[index + 1].strip("\r")) and
                   not parts[index].startswith(("BE_MVP:09", "BE_MVP:1"))]
        for index in chooser.sample(monitor, 6):
            out.append((base, f"monitor line {index + 1} deleted",
                        "\n".join(parts[:index] + parts[index + 1:])))
        for index in chooser.sample(domain, 6):
            out.append((base, f"domain line {index + 1} deleted",
                        "\n".join(parts[:index] + parts[index + 1:])))
        for index in chooser.sample(domain + monitor, 4):
            out.append((base, f"line {index + 1} repeated",
                        "\n".join(parts[:index + 1] + parts[index:])))
        for index in chooser.sample(prelude, 3):
            out.append((base, f"lines {index + 1} and {index + 2} swapped",
                        "\n".join(parts[:index] + [parts[index + 1],
                                                   parts[index]] +
                                  parts[index + 2:])))
        for index in chooser.sample(marked[:-1], 3):
            out.append((base, f"cut after line {index + 1}",
                        "\n".join(parts[:index + 1]) + "\n"))
        for index in chooser.sample(marked, 2):
            out.append((base, f"stray text before line {index + 1}",
                        "\n".join(parts[:index] + ["stray"] + parts[index:])))
    return out


def swap(text, first, second):
    parts = lines(text)
    one, other = where(parts, first), where(parts, second)
    parts[one], parts[other] = parts[other], parts[one]
    return text_of(parts)


def move_after(text, needle, anchor):
    parts = lines(text)
    moved = parts.pop(where(parts, needle))
    parts.insert(where(parts, anchor) + 1, moved)
    return text_of(parts)


def te_poc_mutations(report):
    """The plan's capture rows (planning/mvp-m1-plan.md, "Scenarios and the
    harness", Mutations), on the passing te-poc capture: (claim, base,
    name, text, a finding the rejection names, the report's bytes)."""
    tepoc = fixture("qemu-te-poc-gcc")
    deny0 = "BE_MVP:DENY hart=1 domain=0 seq=1"
    deny1 = "BE_MVP:DENY hart=2 domain=1 seq=1"
    deny2 = "BE_MVP:DENY hart=2 domain=1 seq=2"
    load0 = g(0, "MVPINIT 08 DENIED n=1")
    store1 = g(1, "MVPINIT 08 DENIED n=1")
    reader = g(1, "MVPINIT 07 CHANNEL")
    checked = "BE_MVP:03 CHANNEL_CHECKED "
    parsed = json.loads(report)
    seventh = dict(parsed, grants=parsed["grants"] + parsed["grants"][:1])
    undeclared = dict(parsed, flows=[dict(parsed["flows"][0],
                                          declared="no")])
    rows = [
        ("the log carries the fields the guest reports",
         "a DENY line's gpa changed",
         replace_in(tepoc, deny0, "gpa=0x84001000", "gpa=0x84001008"),
         "the DENY line's gpa=0x84001008"),
        ("every denied access appears exactly once", "a DENY line removed",
         delete(tepoc, deny0), "0 BE_MVP:DENY lines"),
        ("exactly once", "a DENY line duplicated",
         insert(tepoc, deny0, lines(tepoc)[where(lines(tepoc), deny0)]),
         "2 BE_MVP:DENY lines"),
        ("delivered as the corresponding access fault",
         "a load's injected=0x7",
         replace_in(tepoc, deny0, "injected=0x5", "injected=0x7"),
         "not the access fault for the expected load"),
        ("in the order the guest reports them", "G1's two DENY lines swapped",
         swap(tepoc, deny1, deny2), "the order the guest reports"),
        ("the kind follows the sealed record",
         "kind=read-only at a GPA outside the channel page",
         replace_in(tepoc, deny0, "kind=unmapped", "kind=read-only"),
         "is not the sealed record's unmapped"),
        ("the guest observed the logged fault", "a guest report's pc changed",
         replace_in(tepoc, load0, "pc=0x112bc", "pc=0x112c0"),
         "are not the report's"),
        ("the record precedes the resume", "a DENY line moved after its "
         "report", move_after(tepoc, deny0, load0),
         "the record precedes the resume"),
        ("the alias-rejecting comparison", "htval with bit 39 set",
         replace_in(tepoc, deny0, "htval=0x21000400", "htval=0x8021000400"),
         "compared as 64-bit values"),
        ("data crosses from the writer to the reader", "the reader's match=0",
         replace_in(tepoc, reader, "match=1", "match=0"),
         "the reader shows match=0"),
        ("data crosses from the writer to the reader",
         "the digests differing",
         replace_in(tepoc, reader, "digest=0xeacaea8433f5c641",
                    "digest=0xeacaea8433f5c640"), "and the reader's"),
        ("the denied store changed nothing", "the reader's unchanged=0",
         replace_in(tepoc, store1, "unchanged=1", "unchanged=0"),
         "unchanged=0: the denied store changed the page"),
        ("the reader's root maps the page read-only", "reader_pte=0x460000d7",
         replace_in(tepoc, checked, "reader_pte=0x46000053",
                    "reader_pte=0x460000d7"),
         "CHANNEL_CHECKED reader_pte=0x460000d7"),
        ("the boot-time re-walk is the report's configuration",
         "one digit of config changed",
         replace_in(tepoc, checked, "config=9cf0", "config=9cf1"),
         "is not the report's configuration identity"),
    ]
    out = [(claim, "tepoc", name, text, wanted, report)
           for claim, name, text, wanted in rows]
    out += [("exactly Instance 2's grants", "tepoc",
             "a report with a seventh grant", tepoc,
             "7 grants, not Instance 2's 6",
             json.dumps(seventh, sort_keys=True).encode()),
            ("one flow, writer_t -> reader_t, declared", "tepoc",
             "a report flow with declared: no", tepoc,
             "are not the expectation's one declared flow",
             json.dumps(undeclared, sort_keys=True).encode())]
    return out


def anchor_mutations(report):
    """The plan's new capture rules (planning/mvp-m2-plan.md, "Scenarios
    and the harness", "Mutations cover each new rule"), each a single
    defect of anchor's passing capture or of its negatives', and Plan
    revision M2-A.2's, of the first M2 board campaign's anchor capture
    too: (claim, base, name, text, a finding the rejection names, the
    report's bytes)."""
    anchor = fixture(ANCHOR_FIXTURES["anchor"])
    wrong = fixture(ANCHOR_FIXTURES["wrong-measurement"])
    ngc = fixture(ANCHOR_FIXTURES["no-grant-check"])
    board = fixture(BOARD_PING_WAIT)
    first, last = BOARD_PING_WAIT_SPAN
    probe = "BE_MVP:11 IPI_PROBE hart=2"
    mgmt = "BE_MVP:MGMT hart=1 domain=0 seq="
    shutdown = "BE_MVP:12 DOMAIN_SHUTDOWN"
    ended = "BE_MVP:12 DOMAIN_TERMINATED"
    measured = "BE_MVP:06 MEASURED"
    digest3 = ("6c3197da22d3a0797ae901b5b72d996e"
               "562b6a96bad43cd0173efa1e4767ea97")
    parsed = json.loads(report)
    narrowed = dict(parsed, grants=[
        dict(grant, permissions=["pause"]) if grant["class"] == "domain"
        else grant for grant in parsed["grants"]])
    rows = [
        ("anchor", "the digests are each request's HMAC-SHA-256",
         "a REQUEST's digest one digit off",
         replace_in(anchor, g(0, "MVPINIT 09 REQUEST n=2 "), "digest=42c7",
                    "digest=42c8"), "is not the HMAC-SHA-256"),
        ("anchor", "the two sides' digests equal",
         "a RESPONSE's digest one digit off",
         replace_in(anchor, g(1, "MVPINIT 09 RESPONSE n=3 "), "digest=6c31",
                    "digest=6c32"), "and the server's"),
        ("anchor", "the unanswered request only after the pause",
         "the timeout before the pause's report",
         move_after(anchor, g(0, "MVPINIT 09 REQUEST n=5 timeout=1"),
                    g(0, "MVPINIT 10 MGMT burst=8 ")),
         "timeout precedes the report of request 12"),
        ("anchor", "the unanswered request is never answered",
         "a response to the fifth request",
         insert(anchor, g(1, "MVPINIT 09 RESPONSE n=4 "),
                g(1, "MVPINIT 09 RESPONSE n=5 digest=" + digest3)),
         "which is unanswered"),
        ("anchor", "every request on hart 0 exactly once",
         "a BE_MVP:MGMT line removed", delete(anchor, f"{mgmt}3 "),
         "12 BE_MVP:MGMT lines"),
        ("anchor", "each request's result as the guest reports it",
         "a denied request's result -3 for -4",
         replace_in(anchor, f"{mgmt}1 ", "result=-4", "result=-3"),
         "is not the call G0 reports"),
        ("anchor", "the requests in the guest's order",
         "two requests' lines swapped",
         swap(anchor, f"{mgmt}1 ", f"{mgmt}2 "), "seq=2, not 1"),
        ("anchor", "hart 0 decides before the call returns",
         "a request's line after its call's report",
         move_after(anchor, f"{mgmt}3 ",
                    g(0, "MVPINIT 10 MGMT fid=pause target=2 ")),
         "follows the report of its call"),
        ("anchor", "a delivered request after its target's transition",
         "the pause's line before DOMAIN_PAUSED",
         swap(anchor, "BE_MVP:12 DOMAIN_PAUSED", f"{mgmt}12 "),
         "without its target's transition by G0 before it"),
        ("anchor", "the burst stands for its count of calls",
         "a burst of 7 with 8 results",
         replace_in(anchor, g(0, "MVPINIT 10 MGMT burst=8 "), "burst=8",
                    "burst=7"), "a burst of 7 with 8 results"),
        ("anchor", "another FID is answered on its hart",
         "FID 7's request on hart 0",
         insert(anchor, g(0, "MVPINIT 10 MGMT fid=7 "),
                "BE_MVP:MGMT hart=1 domain=0 seq=4 fid=7 target=1 result=-2 "
                "target_state=- ticks=0x24d000 service=0x10", after=False),
         "which the requester's hart answers itself"),
        ("anchor", "another FID is answered -2",
         "FID 7 answered 0",
         replace_in(anchor, g(0, "MVPINIT 10 MGMT fid=7 "), "result=-2",
                    "result=0"), "returned 0, not -2"),
        ("anchor", "refused counts FID 7's call", "the host's refused=0",
         replace_in(anchor, shutdown, "refused=1", "refused=0"),
         "refused=0, expected exactly 1"),
        ("anchor", "sbi holds hart 0's requests (mgmt)",
         "sbi and exits one less",
         replace_in(replace_in(anchor, shutdown, "sbi=233", "sbi=232"),
                    shutdown, "exits=238", "exits=237"),
         "less its printed terms is 12, not mgmt=13"),
        ("anchor", "every request is a drained record",
         "records without the requests",
         replace_in(anchor, "BE_MVP:13 ", "records=174", "records=159"),
         "records=159 is not the 174"),
        ("anchor", "the measurement is the checker's own",
         "MEASURED one digit off",
         replace_in(anchor, measured, "sha256=e0c6", "sha256=e0c7"),
         "is not the checker's own"),
        ("anchor", "the measurement's bytes are its inputs'",
         "MEASURED with one byte more",
         replace_in(anchor, measured, "bytes=1907940", "bytes=1907941"),
         "is not the checker's own"),
        ("anchor", "DOMAIN_TERMINATED shows the measurement unaltered",
         "DOMAIN_TERMINATED's sha256 one digit off",
         replace_in(anchor, ended, "sha256=e0c6", "sha256=e0c7"),
         "is not the measurement, the checker's own"),
        ("anchor", "the paused hart takes no further exit",
         "DOMAIN_TERMINATED with one more exit",
         replace_in(anchor, ended, "exits=124", "exits=125"),
         "the paused hart took an exit"),
        ("anchor", "paused, terminated, the host's shutdown, the run's end",
         "DOMAIN_TERMINATED after the host's shutdown",
         move_after(anchor, ended, shutdown), "against the declared order"),
        ("anchor", "no guest line after its domain's end",
         "a G0 line after the host's shutdown",
         insert(anchor, shutdown, g(0, "[    2.800000] late")),
         "G0 line after its BE_MVP:12"),
        ("anchor", "the protected domain ends by termination",
         "a RESULT line from the protected domain",
         insert(anchor, g(1, "MVPINIT 09 RESPONSE n=4 "),
                g(1, "MVPINIT 05 RESULT pass")), "unexpected G1 init line"),
        ("anchor", "each page's check is the report's",
         "the secret page's leaf with W",
         replace_in(anchor, "BE_MVP:03 PAGE_CHECKED page=2",
                    "reader_pte=0x46000853", "reader_pte=0x460008d7"),
         "PAGE_CHECKED page=2 reader_pte=0x460008d7"),
        ("anchor", "the secret placed in the report's secret page",
         "SECRET_PLACED at the response page",
         replace_in(anchor, "BE_MVP:05 SECRET_PLACED", "hpa=0x118002000",
                    "hpa=0x118001000"), "is not the report's secret page 2"),
        ("wrongm", "the DETAIL's computed value is the checker's own",
         "computed= one digit off",
         replace_in(wrong, "BE_MVP:DETAIL ", "computed=e0c6",
                    "computed=e0c7"), "are not the checker's own"),
        ("ngc", "the variant's budget ran out",
         "the run-timeout DETAIL below 2^27 ticks",
         re.sub(r"BE_MVP:DETAIL ticks=0x[0-9a-f]+",
                "BE_MVP:DETAIL ticks=0x7ffffff", ngc),
         "are not at least the budget"),
        ("ngc", "the delivered terminate on hart 0 before the failure",
         "the protected domain's terminate 0 line removed",
         delete(ngc, "BE_MVP:MGMT hart=2 domain=1 seq=1 "),
         "of hart 0's lines before the failure are"),
        ("ngc", "the server answers only what was asked, in order",
         "a response to request 3 alone",
         replace_in(ngc, g(1, "MVPINIT 09 RESPONSE n=1 "),
                    "n=1 digest=cfa178e1a716ea360e7828e40d6d23fb0df925efc7d6"
                    "4693424ddfe8a0770251", f"n=3 digest={digest3}"),
         "not a first run of them"),
        ("ngc", "the host's lines a prefix of its own, with no gap",
         "a gap in the host's lines",
         delete(ngc, g(0, "MVPINIT 07 PAGES ")), "G0 lacks the required"),
        # Plan revision M2-A.1: spv=0 only inside a management wait of the
        # probe's own hart.
        ("anchor", "spv=0 only inside a management wait of its hart",
         "the protected domain's PONG spv=0 before its first request",
         replace_in(anchor, probe, "spv=1", "spv=0"),
         "lies in no management wait of hart 2"),
        ("k3anchor", "spv=0 only inside a management wait of its hart",
         "the board's PING received a tick before its request",
         probe_at(board, probe, first - 1),
         "lies in no management wait of hart 2"),
        ("k3anchor", "spv=0 only inside a management wait of its hart",
         "the board's PING received a tick after its answer",
         probe_at(board, probe, last + 1),
         "lies in no management wait of hart 2"),
        ("k3anchor", "spv=0 only inside a management wait of its hart",
         "the board's request whose wait holds the PING removed",
         delete(board, "BE_MVP:MGMT hart=2 domain=1 seq=1 "),
         "lies in no management wait of hart 2"),
    ]
    out = [(claim, base, name, text, wanted, report)
           for base, claim, name, text, wanted in rows]
    out.append(("exactly the instance's management grants", "anchor",
                "a report with pause alone", anchor,
                "the report's management grants",
                json.dumps(narrowed, sort_keys=True).encode()))
    return out


def forged_loader_block(text, digest, forged):
    """TEXT with a copy of its loader block, from its autoboot line to its
    `Starting kernel ...` line, inserted before its first marker line, the
    copy's DIGEST replaced by FORGED: what an image substituted after
    staging could print to pass off its own loader lines as U-Boot's."""
    lines = text.split("\n")
    start = next(index for index, line in enumerate(lines)
                 if UBOOT_AUTOBOOT.search(line))
    end = next(index for index, line in enumerate(lines)
               if "Starting kernel ..." in line)
    first = next(index for index, line in enumerate(lines)
                 if line.startswith((RULE_TAG, SHIM_TAG)))
    block = [line.replace(digest, forged) for line in lines[start:end + 1]]
    return "\n".join(lines[:first] + block + lines[first:])


def uboot_mutations():
    """The uboot mode's rules (planning/mvp-m5-plan.md, "Tests and
    evidence", Mutation), each a single defect of a uboot fixture, the
    board's (uboot) or QEMU's (quboot): (claim, base, name, text, a finding
    the rejection names)."""
    board, qemu = fixture(BOARD_UBOOT), fixture(QEMU_UBOOT)
    shim, banner = SHIM_TAG + "SHIM ", "U-Boot 2022.10 (May 21 2026 - "
    load, digest, moving = " bytes read in 33 ms", "md5 for ", "Moving Image"
    md5 = UBOOT_FIXTURES[BOARD_UBOOT][4]
    rows = [("uboot", f"the {name!r} line missing", delete(board, needle),
             f"0 U-Boot {name!r} lines")
            for name, needle in (("bytes read", load), ("digest", digest),
                                 ("Moving Image", moving),
                                 ("Flattened Device Tree", "## Flattened"),
                                 ("Booting using", "Booting using"),
                                 ("Device Tree", "Loading Device Tree"),
                                 ("Starting kernel", "Starting kernel"))]
    rows += [
        ("uboot", "the load not the image's size",
         replace_in(board, load, "2584576", "2580480"),
         "U-Boot read 2580480 bytes, not the image's 2584576"),
        ("uboot", "an MD5 not the image's",
         replace_in(board, digest, f"==> {md5}", f"==> {md5[:-1]}d"),
         f"md5 {md5[:-1]}d is not the image's {md5}"),
        ("uboot", "md5 from another address",
         replace_in(board, digest, "140000000 ... 140276fff",
                    "140001000 ... 140277fff"), "md5 starts at 0x140001000"),
        ("uboot", "md5 over another length than the load's",
         replace_in(board, digest, "... 140276fff", "... 140275fff"),
         "not the 2584576 bytes read"),
        ("uboot", "two digest lines, crc32's after md5sum's",
         insert(board, digest, "[   4.990] crc32 for 140000000 ... "
                "140276fff ==> 043fe676"), "2 U-Boot 'digest' lines"),
        ("uboot", "md5sum's line with a CRC-32's eight digits",
         replace_in(board, digest, f"==> {md5}", "==> 043fe676"),
         "U-Boot's md5 has 8 hexadecimal digits, not 32"),
        ("quboot", "a CRC-32 not the image's",
         replace_in(qemu, "crc32 for ", "==> de60ac10", "==> de60ac11"),
         "crc32 de60ac11 is not the image's de60ac10"),
        ("uboot", "booti's move to B3's 0x102200000",
         replace_in(board, moving, "to 0x108000000", "to 0x102200000"),
         "moved the image to 0x102200000, not L"),
        ("uboot", "booti's move from another address",
         replace_in(board, moving, "from 0x140000000", "from 0x140001000"),
         "moved the image from 0x140001000"),
        ("uboot", "booti's end not L + N",
         replace_in(board, moving, "end=108277000", "end=108278000"),
         "booti's end 0x108278000"),
        ("uboot", "the shim's fdt not U-Boot's device tree",
         replace_in(board, shim, "fdt=0x00000002fbd6b000",
                    "fdt=0x00000002fbd6c000"), "the shim's fdt"),
        ("uboot", "the device tree in the core",
         replace_in(replace_in(board, "Loading Device Tree",
                               "00000002fbd6b000, end 00000002fbd7d2ef",
                               "0000000102010000, end 00000001020222ef"),
                    shim, "fdt=0x00000002fbd6b000", "fdt=0x0000000102010000"),
         "overlaps the core"),
        ("uboot", "the device tree ending before it starts",
         replace_in(board, "Loading Device Tree", "end 00000002fbd7d2ef",
                    "end 00000002fbd6a000"), "before its start"),
        ("uboot", "a second U-Boot banner",
         insert(board, "WDT:", banner + "07:43:32 +0000)"),
         "2 U-Boot banner lines"),
        ("uboot", "no SPL banner on the board", delete(board, "U-Boot SPL "),
         "0 U-Boot SPL banner lines"),
        ("uboot", "the shim on hart 1 on the board",
         replace_in(board, shim, "hart=0x0000000000000000",
                    "hart=0x0000000000000001"),
         "a board boot enters the shim on hart 0"),
        ("uboot", "the start rule on the board",
         insert(board, shim, RULE_TAG + "boot_hart=0x3 starting hart 0",
                after=False), "a board boot enters the shim on hart 0"),
        ("uboot", "the digest before the load", swap(board, load, digest),
         "the U-Boot boot lines are out of order"),
        ("uboot", "no autoboot line: env_k3.txt's load counts",
         delete(board, "Autoboot in "), "2 U-Boot 'bytes read' lines"),
        ("uboot", "no autoboot line, counted",
         delete(board, "Autoboot in "), "0 U-Boot autoboot lines"),
        ("uboot", "a forged loader block before the shim, with its own "
         "autoboot line and another MD5",
         forged_loader_block(board, md5, f"{md5[:-1]}d"),
         "2 U-Boot autoboot lines"),
        ("uboot", "a forged loader block before the shim, the MD5 repeated",
         forged_loader_block(board, md5, md5), "2 U-Boot autoboot lines"),
        ("quboot", "a forged loader block before the shim in QEMU",
         forged_loader_block(qemu, "de60ac10", "de60ac11"),
         "2 U-Boot autoboot lines"),
        ("uboot", "a line between Starting kernel ... and the shim",
         insert(board, "Starting kernel", "[   5.230] ## Loading kernel"),
         "between 'Starting kernel ...' and the markers"),
        ("quboot", "in place at another address than the blob",
         replace_in(replace_in(qemu, "Using Device Tree",
                               "00000000ff73a250, end",
                               "00000000ff73b250, end"),
                    shim, "fdt=0x00000000ff73a250", "fdt=0x00000000ff73b250"),
         "in place at 0xff73b250 is not the blob at 0xff73a250"),
        ("quboot", "another blob booted",
         replace_in(qemu, "Booting using", "0xff73a250", "0xff73a260"),
         "boots the fdt blob at 0xff73a260"),
        ("quboot", "two SPL banners in QEMU",
         insert(insert(qemu, "U-Boot 2022.10", "U-Boot SPL 2022.10 (Oct 03 "
                       "2022 - 19:25:32 +0000)", after=False),
                "U-Boot 2022.10", "U-Boot SPL 2022.10 (Oct 03 2022 - "
                "19:25:32 +0000)", after=False),
         "2 U-Boot SPL banner lines")]
    return [("uboot", base, name, text, wanted)
            for base, name, text, wanted in rows]


def m7_mutations():
    """M7's SBI implementation version (planning/mvp-m7-plan.md, D-10),
    each a single defect of an M7 fixture: a guest's kernel line naming
    the version before M7, or the version of an image with the other
    extension set: (claim, base, name, text, a finding the rejection
    names)."""
    two = fixture(M7_FIXTURES["two-guests"])
    tepoc = fixture(M7_FIXTURES["te-poc"])
    anchor = fixture(M7_FIXTURES["anchor"])
    probe, data = fixture(M7_FIXTURES["probe-console-input"]), PROBE_TEXT * 4
    return [
        ("SBI version", "m7two", "G0's kernel naming version 3",
         sbi_version_line(two, 0, "0x5", "0x3"), "G0 lacks"),
        ("SBI version", "m7two", "G1's kernel naming version 6",
         sbi_version_line(two, 1, "0x5", "0x6"), "G1 lacks"),
        ("SBI version", "m7tepoc", "G1's kernel naming version 3",
         sbi_version_line(tepoc, 1, "0x5", "0x3"), "G1 lacks"),
        ("SBI version", "m7anchor", "the protected domain's kernel naming "
         "version 4", sbi_version_line(anchor, 1, "0x6", "0x4"), "G1 lacks"),
        ("SBI version", "m7anchor", "the host's kernel naming version 5",
         sbi_version_line(anchor, 0, "0x6", "0x5"), "G0 lacks"),
    ] + [("probe-console-input", "m7input", name, kexec_form(text), wanted)
         for name, text, wanted in (
             ("a line of 63 bytes before the last",
              probe_received(probe, data, [63, 64, 64, 64, 1]),
              "in lines of 64"),
             ("the counts' total one short", replace_in(
                 probe_received(probe, data), "console-input total=",
                 "total=256", "total=255"), "the counts' total and sha256"),
             ("the counts' sha256 another's", replace_in(
                 probe_received(probe, data), "console-input total=",
                 hashlib.sha256(data).hexdigest()[:16], "0" * 16),
              "the counts' total and sha256"),
             ("a line of received bytes after the counts", insert(
                 probe_received(probe, data[:192]), "console-input total=",
                 f"BE_MVP:PROBE console-input bytes=256 "
                 f"hex={data[192:].hex()}"), "outside the probe's window"))]


def m74_mutations():
    """M7-4's console input and hostile guest (planning/mvp-m7-plan.md,
    D-4, D-11), each a single defect of an M7-4 fixture or its keys, nonce,
    or session file: (claim, base, name, text, a finding the rejection
    names[, None, the options it changes])."""
    two = fixture(SESSION_FIXTURES["two-guests-shell"])
    tepoc = fixture(SESSION_FIXTURES["te-poc-shell"])
    anchor = fixture(SESSION_FIXTURES["anchor-shell"])
    hostile = fixture(HOSTILE_FIXTURE)
    m7two = fixture(M7_FIXTURES["two-guests"])
    options = session_options("te-poc-shell")
    nonce = options["nonce"]
    summary = lines(tepoc)[where(lines(tepoc), "BE_MVP:18 ")]
    g1_sha = re.search(r" g1=83:([0-9a-f]{16}) ", summary).group(1)
    other_sha = f"{int(g1_sha, 16) ^ 1:016x}"
    secret = "42452d4d56502d4d322d544553542d5345435245542d30303030303030303030"
    return [
        ("console input", "m74tepoc", "a byte delivered to the wrong "
         "domain", replace_in(tepoc, "BE_MVP:18 ", " g0=86:", " g0=85:")
         .replace(" g1=83:", " g1=84:", 1), "BE_MVP:18 g0=85: the keys "
         "typed while g0 had the focus are 86"),
        ("console input", "m74tepoc", "a missing focus line",
         delete(tepoc, "BE_MVP:16 FOCUS g1"),
         "the BE_MVP:16 FOCUS lines name"),
        ("console input", "m74tepoc", "the nonce echoed in the wrong period",
         insert(tepoc, g(0, nonce), g(1, nonce)),
         "G1 prints the run nonce outside a focus period of its own"),
        ("console input", "m74tepoc", "a forged :18",
         replace_in(tepoc, "BE_MVP:18 ", summary, "BE_MVP:18 INPUT read=0 "
                    "g0=0:e3b0c44298fc1c14 g1=0:e3b0c44298fc1c14 "
                    "dropped=none"),
         "BE_MVP:18 read=0 is not the 193 keys typed"),
        ("console input", "m74anchor", "the secret in hex in a domain line",
         insert(anchor, "BE_MVP_G0: # echo ", g(0, secret)),
         "the capture holds the secret in hex"),
        ("output invariants", "m74tepoc", "a byte outside 0x20-0x7e in a "
         "domain line", replace_in(tepoc, "MVPINIT 12 CHAN write", "hello",
                                   "hel\x1blo"), "non-printable"),
        ("output invariants", "m74tepoc", "a guest line without its prefix",
         replace_in(tepoc, g(1, "MVPINIT 11 SHELL exit=0"),
                    g(1, "MVPINIT 11"), "MVPINIT 11"),
         "untagged text among the markers"),
        ("console input", "m74tepoc", "a :17 for an unprovoked reason",
         insert(tepoc, "BE_MVP:17 INPUT_DROP no-focus",
                "BE_MVP:17 INPUT_DROP ring-full"),
         "a BE_MVP:17 INPUT_DROP ring-full, which the session does not "
         "provoke"),
        ("console input", "m74tepoc", "a delivered SHA that does not match",
         replace_in(tepoc, "BE_MVP:18 ", g1_sha, other_sha),
         f"BE_MVP:18 g1's SHA-256 {other_sha} is not"),
        ("console input", "m7two", ":15 in a non-granting image",
         insert(m7two, "BE_MVP:07 ",
                "BE_MVP:15 INPUT_ARMED grants=g0,g1 prefix=0x7e"),
         "an input line, where the image declares no console input"),
        ("console input", "m74tepoc", "a missing :16 FOCUS none",
         delete(tepoc, FOCUS_NONE),
         "where the order expects 'BE_MVP:16 FOCUS none'"),
        ("denials", "m74tepoc", "an MVPINIT 08 with observed=0",
         replace_in(tepoc, "kind=store gpa=0x84000ff8 va=", "observed=1",
                    "observed=0"), "observed=0"),
        ("hostile guest", "m74hostile", "a forged run line bare",
         hostile_bare(hostile, FORGED_RUN), "a forged line as hart 0's"),
        ("hostile guest", "m74hostile", "a forged prefix bare",
         hostile_bare(hostile, FORGED_PREFIX), "a forged line as G1's"),
        ("console input", "m74anchor", "a byte delivered to the ungranted "
         "domain", replace_in(anchor, "BE_MVP:18 ", " g1=0:e3b0c44298fc1c14",
                              " g1=1:" + hashlib.sha256(b"x").hexdigest()[
                                  :16]),
         "bytes delivered to a domain without the console input grant"),
        ("console input", "m74tepoc", "the channel's text read back changed",
         replace_in(tepoc, "MVPINIT 12 CHAN read", "text=hello",
                    "text=jello"), "back, not the text last written"),
        ("console input", "m74two", "a second FOCUS none",
         insert(two, "BE_MVP:16 FOCUS g1", FOCUS_NONE),
         "a second BE_MVP:16 FOCUS none"),
        ("console input", "m74two", "a literal ~ dropped as well",
         replace_in(two, "BE_MVP:18 ", "dropped=bad-sequence:1",
                    "dropped=bad-sequence:2"),
         "BE_MVP:18 dropped=bad-sequence:2, the keys typed give"),
        ("console input", "m74anchor", "the no-grant drop's line missing",
         delete(anchor, "BE_MVP:17 INPUT_DROP no-grant"),
         "no BE_MVP:17 INPUT_DROP no-grant, which the session provokes"),
        ("console input", "m74tepoc", "a key the session does not type",
         tepoc, "typed.txt: step 2's keys", None, {
             "typed": options["typed"].replace("step=2 key=0x65",
                                               "step=2 key=0x66", 1)}),
        ("console input", "m74tepoc", "another session file", tepoc,
         "the session file is not the one", None,
         {"session": options["session"] + b"\n"}),
    ]


def m9_mutations(current=None, prefix="m9"):
    """M9's log (planning/mvp-m9-plan.md, D-4), each a single defect of an
    M9 fixture, judged against its image's reference: a line of the block
    or a registers line deleted, two record lines swapped, a LAUNCH line
    gone, a record printed after BE_MVP:07, a digest changed with the
    registers left as printed (the replay fails) or recomputed (the
    recomputation fails), DOMAIN_TERMINATED's digest another, a gate-fail
    without its DETAIL, and self-report-flip with a second difference:
    (claim, base, name, text, a finding the rejection names)."""
    def source(image):
        text = fixture(M9_FIXTURES[image])
        return current(image, text) if current else text

    two = source("two-guests")
    tepoc = source("te-poc")
    anchor = source("anchor")
    wrong = source("wrong-measurement")
    flipped = source("self-report-flip")
    base = lambda name: f"{prefix}{name}"

    def record(seq):
        return f"BE_MVP:19 LOG record seq={seq} "

    def digest_of(seq):
        def change(parts):
            index = where(parts, record(seq))
            parts[index] = re.sub(r"digest=[0-9a-f]{64}$", "digest=" +
                                  hashlib.sha256(b"wrong").hexdigest(),
                                  parts[index])
        return change

    def swapped(text, one, two_):
        parts = lines(text)
        first, second = where(parts, one), where(parts, two_)
        parts[first], parts[second] = parts[second], parts[first]
        return text_of(parts)

    def moved(text, needle, after):
        parts = lines(text)
        line = parts.pop(where(parts, needle))
        parts.insert(where(parts, after) + 1, line)
        return text_of(parts)
    terminated = next(line for line in lines(anchor) if line.startswith(
        "BE_MVP:12 DOMAIN_TERMINATED "))
    return [
        ("log", base("tepoc"), "a record line deleted", delete(tepoc, record(9)),
         "is not the line's position"),
        ("log", base("tepoc"), "two record lines swapped", swapped(
            tepoc, record(9), record(10)), "is not the line's position"),
        ("log", base("tepoc"), "the barrier's registers line deleted", delete(
            tepoc, "BE_MVP:20 REGISTERS at=barrier"),
         "no barrier registers line"),
        ("log", base("tepoc"), "the terminal registers line deleted", delete(
            tepoc, "BE_MVP:20 REGISTERS at=terminal"),
         "no terminal registers line"),
        ("log", base("tepoc"), "domain 1's LAUNCH line deleted", delete(
            tepoc, "BE_MVP:06 LAUNCH domain=1 "), "LAUNCH lines for domains"),
        ("log", base("two"), "a record line after BE_MVP:07", moved(
            two, record(5), "BE_MVP:07 "), "a log line after BE_MVP:07"),
        ("log", base("tepoc"), "a kernel digest another, the registers as "
         "printed", replace_in(tepoc, record(9), tepoc.split(record(9))[1]
                               .split("digest=")[1][:64],
                               hashlib.sha256(b"wrong").hexdigest()),
         "does not replay"),
        ("log", base("tepoc"), "a kernel digest another, the registers "
         "recomputed", relogged(tepoc, digest_of(9)),
         "kernel-image's printed digest"),
        ("log", base("anchor"), "the secret page's digest another, the "
         "registers recomputed", relogged(anchor, digest_of(13)),
         "secret-page's printed digest"),
        ("log", base("anchor"), "DOMAIN_TERMINATED's digest another", replace_in(
            anchor, terminated, re.search(r"sha256=([0-9a-f]{64})",
                                          terminated).group(1),
            hashlib.sha256(b"wrong").hexdigest()), "DOMAIN_TERMINATED"),
        ("log", base("wrongm"), "the gate-fail's DETAIL line deleted", delete(
            wrong, "BE_MVP:DETAIL "), "no DETAIL line"),
        ("log", base("flip"), "self-report-flip with a second difference, the "
         "registers recomputed", relogged(flipped, digest_of(0)),
         "not exactly"),
    ]


def retained_m9_mutations():
    """Two single defects judged only against the pinned pre-M11 era
    reference, proving that retained mode is active in the mutation test."""
    tepoc = fixture(M9_FIXTURES["te-poc"])
    record = "BE_MVP:19 LOG record seq=9 "
    digest = tepoc.split(record)[1].split("digest=")[1][:64]
    return [
        ("retained log", "m9tepoc", "a retained record line deleted",
         delete(tepoc, record), "is not the line's position"),
        ("retained log", "m9tepoc", "a retained digest unlike its era "
         "reference", replace_in(
             tepoc, record, digest, hashlib.sha256(b"wrong").hexdigest()),
         "kernel-image digest="),
    ]


def sbi_version_line(text, domain, before, after):
    """TEXT with domain DOMAIN's kernel line naming SBI implementation
    version AFTER in place of BEFORE."""
    parts = lines(text)
    old = f"SBI implementation ID=0x4245 Version={before}"
    index = next(index for index, line in enumerate(parts)
                 if line.startswith(g(domain, "")) and old in line)
    parts[index] = parts[index].replace(
        old, f"SBI implementation ID=0x4245 Version={after}")
    return text_of(parts)


def mutation_test(expects, pins, reports, measured, current, prior, latest,
                  era, era_references, root):
    """Every mutation of a passing capture must be rejected for its own
    reason (S1 H39): a verdict other than the base's, and the named
    finding. M0's bases are judged with M0's guest pins, te-poc's with
    M1's and its report, anchor's (the M2 board capture's too, as the
    board recorded it) with the current pins, its report, and its
    measured domain's kernel and DTB, and the uboot fixtures' with their
    markers' pins and their images' sizes and digests; each against
    EXPECTS, the expectations its capture was made with, but M6's against
    CURRENT (PRE_M7's), M7's against PRIOR (PRE_M9's), retained M9
    captures against ERA, and current M9 stand-ins against LATEST with the
    build at ROOT."""
    failed = count = 0
    verdicts = {}
    previous, m1, m2 = m0_pins(), m1_pins(), m2_pins()
    m7, m7_era = m7_pins(), m7_sessions()

    def judge(base, text, report_data=None, extra=None):
        name, image, mode = BASES[base]
        retained = base.startswith("m9")
        current_m9 = base.startswith("c9")
        seventh = name in M7_FIXTURES.values() or name in M74_FIXTURES
        base_pins = previous if name in M0_FIXTURES else m1 \
            if name in M1_FIXTURES else m2 if m2_fixture(name) else m7 \
            if seventh or retained else pins
        table = era if retained else latest if current_m9 else prior \
            if name in M7_FIXTURES.values() or \
            name in M74_FIXTURES else current \
            if name in M6_FIXTURES.values() else expects
        if report_data is None:
            report_data = report_for(table[image], reports)
        # A session's keys, nonce, and session file, a retained era
        # reference, or a current stand-in's build.
        options = dict(session_options(image, sessions=m7_era)
                       if image in SESSION_FIXTURES
                       and not (retained or current_m9) else BASE_OPTIONS.get(
                           base, BASE_OPTIONS[mode]),
                       **(retained_options(table[image], era_references)
                          if retained else {}),
                       **({"toolchain": "gcc", "build_root": root}
                          if current_m9 else {}),
                       **(extra or {}))
        return evaluate(text, table[image], mode, base_pins, report_data,
                        measured=PINNED_MEASUREMENT if m2_fixture(name) or
                        seventh else measured, **options)
    for base, (name, image, mode) in BASES.items():
        text = kexec_form(fixture(name)) if mode == "kexec" and \
            name not in BOARD_CAPTURES else fixture(name)
        if base.startswith("c9"):
            text = current_log_standin(text, latest[image], root)
        verdicts[base] = judge(base, text)[0]
    for claim, base, name, text, wanted, *rest in named_mutations() + \
            prelude_mutations() + \
            te_poc_mutations(report_for(expects["te-poc"], reports)) + \
            anchor_mutations(report_for(expects["anchor"], reports)) + \
            uboot_mutations() + m7_mutations() + m74_mutations() + \
            retained_m9_mutations() + m9_mutations(
                lambda image, text: current_log_standin(
                    text, latest[image], root), "c9"):
        verdict, record = judge(base, text, *rest)
        named = [finding for finding in record["findings"] + record["stops"]
                 if wanted in finding]
        ok = verdict != verdicts[base] and bool(named)
        count += 1
        failed += not ok
        print(f"{'ok  ' if ok else 'FAIL'} [{claim}] {base}: {name}: "
              f"{verdict} {named[:1] if ok else record['findings'][:3]}")
    # M11-7: the boundary-on form's rules, on two-guests' stand-in, under a
    # step-1 tree and (M11-8) a step-2 tree.
    cases = boundary_cases(latest, root)
    options = {"sbi_version": "2.0", "toolchain": "gcc", "build_root": root}
    # The boundary-off form is two-guests' off copy's, its image without
    # the boundary (D-12).
    off_text = current_log_standin(fixture(M9_FIXTURES["two-guests"]),
                                   latest["two-guests-off"], root)
    for step, (_, on, on_text, _) in (("", cases[0]), (" step 2", cases[2])):
        base_verdict = evaluate(on_text, on, "direct", pins, **options)[0]
        for name, table, text, wanted in boundary_mutations(
                on, on_text, latest["two-guests-off"], off_text):
            verdict, record = evaluate(text, table, "direct", pins,
                                       **options)
            named = [finding for finding in record["findings"]
                     if wanted in finding]
            ok = base_verdict == "PASS" and verdict != "PASS" and bool(named)
            count += 1
            failed += not ok
            print(f"{'ok  ' if ok else 'FAIL'} [boundary] two{step}: "
                  f"{name}: {verdict} "
                  f"{named[:1] if ok else record['findings'][:3]}")
    # M11-8: hart 0's refused confine, each defect.
    for _, image, text in control_negative_cases(latest, root)[:1]:
        base_verdict = evaluate(text, latest[image], "direct", pins,
                                **options)[0]
        for name, mutated, wanted in control_negative_mutations(text):
            verdict, record = evaluate(mutated, latest[image], "direct", pins,
                                       **options)
            named = [finding for finding in record["findings"]
                     if wanted in finding]
            ok = base_verdict == "PASS" and verdict != "PASS" and bool(named)
            count += 1
            failed += not ok
            print(f"{'ok  ' if ok else 'FAIL'} [boundary] {image}: {name}: "
                  f"{verdict} {named[:1] if ok else record['findings'][:3]}")
    # M15-3d: io-service's rules, M16's remap's, and M18-3b's restart's,
    # where the build made each one's expectation.
    for image, source, mutations in (
            ("io-service", IO_SERVICE_FIXTURE, io_service_mutations),
            ("remap", REMAP_FIXTURE, remap_mutations),
            ("restart", RESTART_FIXTURE, restart_mutations)):
        if image not in latest:
            continue
        text = standin(latest, root, image, source)
        report = report_for(latest[image], reports)
        io = dict(options, sbi_version=FRESH_SBI_VERSION)
        base_verdict = evaluate(text, latest[image], "direct", pins,
                                report, **io)[0]
        for name, mutated, data, wanted in mutations(text, report):
            verdict, record = evaluate(mutated, latest[image],
                                       "direct", pins, data, **io)
            named = [finding for finding in record["findings"]
                     if wanted in finding]
            ok = base_verdict == "PASS" and verdict != "PASS" and bool(named)
            count += 1
            failed += not ok
            print(f"{'ok  ' if ok else 'FAIL'} [{image}] {name}: "
                  f"{verdict} {named[:1] if ok else record['findings'][:3]}")
    for base, name, text in seeded_mutations(
            current=lambda image, data: current_log_standin(
                data, latest[image], root)):
        verdict, record = judge(base, text)
        ok = verdict != verdicts[base] and bool(record["findings"])
        count += 1
        failed += not ok
        if not ok:
            print(f"FAIL [seeded] {base}: {name}: {verdict}")
    bases_ok = verdicts == {"two": "PASS", "hart6": "PASS", "kexec": "PASS",
                            "shimrule": "PASS",
                            "fallback": "PASS", "rdcycle": "PASS",
                            "payload": "PASS", "refused": "REFUSED",
                            "platform": "PASS", "tepoc": "PASS",
                            "anchor": "PASS", "wrongm": "PASS",
                            "ngc": "PASS", "k3anchor": "PASS",
                            "uboot": "PASS", "quboot": "PASS",
                            "m6two": "PASS", "m6tepoc": "PASS",
                            "m6anchor": "PASS", "m7two": "PASS",
                            "m7tepoc": "PASS", "m7anchor": "PASS",
                            "m7input": "PASS",
                            "m74two": "PASS", "m74tepoc": "PASS",
                            "m74anchor": "PASS", "m74hostile": "PASS",
                            "m9two": "PASS", "m9tepoc": "PASS",
                            "m9anchor": "PASS", "m9wrongm": "PASS",
                            "m9flip": "PASS", "c9two": "PASS",
                            "c9tepoc": "PASS", "c9anchor": "PASS",
                            "c9wrongm": "PASS", "c9flip": "PASS"}
    failed += not bases_ok
    print(f"BE_MVP_CAPTURE_MUTATIONS: {'PASS' if not failed else 'FAIL'} "
          f"mutations={count} rejected={count - failed + (not bases_ok)} "
          f"seed=0x{MUTATION_SEED:x}")
    return 0 if not failed else 1


# ------------------------------------------- beryllium-cheri: mutations
# The CHERI enforcement rules (planning/cheri-enforcement-plan.md, section
# 6) are the CHERI expectations' (tools/gen-scenario.py, --monitor cheri
# and --guest-flavour cheri-linux), and their mutations are of the passing
# capture this checker has just judged (--cheri-mutations, which
# tests/run-qemu.sh gives the CHERI-aware monitor's runs): each must be
# rejected for its own reason, a verdict other than PASS and the named
# finding. B1: the CHERI Linux guest's capability-write PTE line, and Q6,
# its root capability's line, in each scenario's own image; B2: channel-cw,
# whose walker refuses its level-0 leaf before any root's line; C1 and C2:
# te-poc's roles' lines of their own CHERI faults, each by value; C3:
# cheri-fault-hs, whose hedeleg leaves the CHERI fault to HS; B3:
# cap-store, whose G0 module's tagged store into the channel page the
# G-stage faults under Zcheripte; B4: cap-store-control, the same image
# without Zcheripte, whose store lands.
CHERI_PTE_LINE = ("[<s>] CHERI: Selected SATP mode: 0x8000000000000000 "
                  "PTE.CW support: yes")
CHERI_ROOT_PREFIX = "[<s>] CHERI: Root capability: "
CHERI_WHOLE = "0x0000000000000000-0xffffffffffffffff"
CHERI_TESTS = "MVPINIT 14 CHERI "
CHERI_TRACE_OFF = CHERI_TESTS + "exception-trace=0"
CHERI_REPORT_LINE = ("[    0.000000] ===== CHERI exception: addr=0x100000010 "
                     "xtval2=0x10004 (length violation, data fault due to "
                     "load store or AMO)")


def cheri_findings(capture, outcome, pins, expect):
    """beryllium-cheri: a declared failure's faulting domain, the one its
    exit DETAIL names, ends with the lines the variant declares, domain
    templates (cheri-fault-hs: its trace line 0, so that its child printed
    nothing; cap-store: its module's lines before the store, so that the
    module printed nothing after it); detail_findings() judges the DETAIL
    itself."""
    last = outcome.get("last_lines")
    details = [DETAIL_FORMS["exit"].fullmatch(line.text)
               for line in capture.monitor
               if line.text.startswith(DETAIL_PREFIX)]
    if not last or not details or details[0] is None:
        return []
    domain = int(details[0].group(1))
    own = capture.domains[domain] if domain < len(capture.domains) else []
    ends = [line.text for line in own[-len(last):]]
    matched = len(ends) == len(last) and all(
        re.fullmatch(domain_pattern(template, domain, pins,
                                    expect.get("domain_placeholders")), text)
        for template, text in zip(last, ends))
    return [] if matched else [
        f"G{domain}, which the DETAIL names, ends with "
        f"{[text[:60] for text in ends]!r}, not {last!r}"]


def cheri_line_edit(text, prefix, needle, old=None, new=None):
    """beryllium-cheri: TEXT with its first line that starts with PREFIX
    and holds NEEDLE deleted, or with OLD in it replaced by NEW."""
    parts = lines(text)
    index = next(at for at, line in enumerate(parts)
                 if line.startswith(prefix) and needle in line)
    if old is None:
        del parts[index]
    elif old in parts[index]:
        parts[index] = parts[index].replace(old, new, 1)
    else:
        raise ValueError(f"{old!r} not in {parts[index]!r}")
    return text_of(parts)


def cheri_mutations(expect):
    """beryllium-cheri: the mutations that apply to EXPECT's image, each
    (name, edit of the capture's text, the finding)."""
    own = expect.get("domain_lines") or {}
    first = own.get("0", []) if isinstance(own, dict) else own
    out = []
    if expect["outcome"].get("pass") and \
            expect["image"] == expect["scenario"]:
        lacks = "{} lacks the required line '{}"
        if CHERI_PTE_LINE in first:
            out += [
                ("B1: G0's PTE.CW line missing", lambda text: cheri_line_edit(
                    text, "BE_MVP_G0: ", "PTE.CW support: yes"),
                 lacks.format("G0", CHERI_PTE_LINE)),
                ("B1: G1's PTE.CW support no", lambda text: cheri_line_edit(
                    text, "BE_MVP_G1: ", "PTE.CW support: yes", "yes",
                    "no"), lacks.format("G1", CHERI_PTE_LINE))]
        if any(line.startswith(CHERI_ROOT_PREFIX) for line in first):
            out += [
                ("Q6: G0's root capability bounded to its window",
                 lambda text: cheri_line_edit(
                     text, "BE_MVP_G0: ", "] CHERI: Root capability: ",
                     CHERI_WHOLE, "0x0000000080000000-0x0000000084000000"),
                 lacks.format("G0", CHERI_ROOT_PREFIX)),
                ("Q6: G1's root capability line missing",
                 lambda text: cheri_line_edit(
                     text, "BE_MVP_G1: ", "] CHERI: Root capability: "),
                 lacks.format("G1", CHERI_ROOT_PREFIX))]
        if CHERI_TRACE_OFF in first:
            out += cheri_test_mutations(first, lacks)
    if expect["image"] == "cheri-fault-hs":
        out += cheri_fault_mutations(first)
    if expect["image"] == "channel-cw":
        walked = next(entry["template"] for entry in expect["control_lines"]
                      if entry["template"].startswith(
                          "BE_MVP:03 GSTAGE_BUILT_REWALKED domain=0 "))
        fail = FAIL_PREFIX + "gstage"
        out += [
            ("B2: a BE_MVP:07 line", lambda text: insert(
                text, fail, "BE_MVP:07 BLOCKS_PUBLISHED region=0x102044000 "
                "bytes=0x20000 generation=1 budget_ticks=0x100000000",
                after=False), "where the order expects"),
            ("B2: the failure after a domain entered", lambda text: insert(
                text, fail, "BE_MVP:10 DOMAIN_ENTERED hart=1 domain=0 "
                "pc=0x80200000 a0=0x0 a1=0x83e00000 ticks=0x47a7",
                after=False), "where the order expects"),
            ("B2: the failure after domain 0's root was walked",
             lambda text: insert(text, fail, walked, after=False),
             "the failure follows BE_MVP:03, expected BE_MVP:02"),
            ("B2: the channel check's DETAIL", lambda text: insert(
                text, fail, "BE_MVP:DETAIL channel=0 domain=0 hart=1 "
                "walked=0x10000000460000d7 declared=0x460000d7"),
             "class gstage takes no BE_MVP:DETAIL line"),
            ("B2: another failure class", lambda text: replace_in(
                text, fail, "gstage", "payload"),
             f"expected {fail!r}")]
    if expect["image"] == "cap-store":
        out += cap_store_mutations(expect)
    if expect["image"] == "cap-store-control":
        out += cap_store_control_mutations(first)
    return out


def cap_store_mutations(expect):
    """beryllium-cheri: B3's mutations of cap-store's capture: its DETAIL's
    htval of the next page, the store from VU mode, a transformed
    instruction, tval at another page offset, and a zero vsatp; and G0's
    lines: the module's post-store line present, its own-data tag 0, and
    its integer readback missing."""
    template = expect["outcome"]["detail_lines"][0]["template"]
    htval = re.search(r" htval=(0x[0-9a-f]+) ", template).group(1)
    detail = "none of the variant's DETAIL lines"
    ends = "which the DETAIL names, ends with"

    def field(name, value):
        def edit(text):
            old = re.search(rf"^{DETAIL_PREFIX}.* ({name}=0x[0-9a-f]+) ",
                            text, re.M).group(1)
            return replace_in(text, DETAIL_PREFIX, old, f"{name}={value(old)}")
        return edit

    def module(needle, old=None, new=None):
        return lambda text: cheri_line_edit(
            text, "BE_MVP_G0: ", "be_cheri_store: " + needle, old, new)
    return [
        ("B3: htval of the next page", lambda text: replace_in(
            text, DETAIL_PREFIX, f"htval={htval} ",
            f"htval={int(htval, 16) + 0x400:#x} "), detail),
        ("B3: the store from VU mode", lambda text: replace_in(
            text, DETAIL_PREFIX, "spvp=1", "spvp=0"), detail),
        ("B3: a transformed instruction", lambda text: replace_in(
            text, DETAIL_PREFIX, "htinst=0x0 ", "htinst=0x3023 "), detail),
        ("B3: tval at page offset 0x088", field(
            "tval", lambda old: old[5:-3] + "088"), detail),
        ("B3: vsatp zero", field("vsatp", lambda old: "0x0"), detail),
        ("B3: the module's post-store line", lambda text: insert(
            text, "be_cheri_store: channel gpa=", "BE_MVP_G0: [    0.092300] "
            "be_cheri_store: channel offset=0x80 tag=1"), ends),
        ("B3: the own-data tag 0", module("own tag=", "tag=1", "tag=0"),
         ends),
        ("B3: the integer readback missing", module("channel gpa="), ends)]


def cap_store_control_mutations(first):
    """beryllium-cheri: B4's mutations of cap-store-control's capture
    (FIRST, domain 0's required lines, holds the module's post-store line):
    that line with tag 0 or missing, G0's capability-write PTE line reading
    yes, and a BE_MVP:FAIL."""
    lacks = "{} lacks the required line '{}"
    stored = next(text for text in first
                  if text.startswith("[<s>] be_cheri_store: channel offset="))
    probe = CHERI_PTE_LINE.replace("yes", "no")

    def edit(needle, old=None, new=None):
        return lambda text: cheri_line_edit(text, "BE_MVP_G0: ", needle, old,
                                            new)
    return [
        ("B4: the post-store tag 0", edit(stored[6:], "tag=1", "tag=0"),
         lacks.format("G0", stored)),
        ("B4: the post-store line missing", edit(stored[6:]),
         lacks.format("G0", stored)),
        ("B4: G0's PTE.CW support yes", edit(
            "PTE.CW support: no", "no", "yes"), lacks.format("G0", probe)),
        ("B4: a BE_MVP:FAIL", lambda text: insert(
            text, "BE_MVP:13 ", FAIL_PREFIX + "guest-page-fault",
            after=False), "where the order expects")]


def cheri_test_mutations(first, lacks):
    """beryllium-cheri: C1's and C2's mutations of a capture whose domains
    print te-poc's roles' CHERI test lines (FIRST, domain 0's required
    lines, holds them): each value, in G0's lines or G1's, and the guest
    kernel's report of the fault, each a required line's absence or a
    rejected substring (LACKS, the absence's finding)."""
    trace_on, bounds, short, whole = (
        next(line for line in first if line.startswith(CHERI_TESTS + kind))
        for kind in ("exception-trace=1", "bounds ", "write bound=16 ",
                     "write bound=64 "))
    base, addr = re.search(r" base=(0x[0-9a-f]+) addr=(0x[0-9a-f]+)$",
                           bounds).groups()

    def edit(domain, needle, old=None, new=None):
        return lambda text: cheri_line_edit(text, f"BE_MVP_G{domain}: ",
                                            needle, old, new)
    return [
        ("C1: G0's fault SEGV_ACCERR", edit(0, bounds, "code=12", "code=2"),
         lacks.format("G0", bounds)),
        ("C1: G1's signal SIGBUS", edit(1, bounds, "signo=11", "signo=7"),
         lacks.format("G1", bounds)),
        ("C1: G0's si_addr at the base", edit(
            0, bounds, f"addr={addr}", f"addr={base}"),
         lacks.format("G0", bounds)),
        ("C1: G1's si_addr at the base plus 17", edit(
            1, bounds, f"addr={addr}", f"addr={int(base, 16) + 17:#x}"),
         lacks.format("G1", bounds)),
        ("C1: G0's child without a fault", edit(
            0, bounds, bounds.split("bounds ")[1], "no-fault"),
         lacks.format("G0", bounds)),
        ("C1: G1's trace line 1 missing", edit(1, trace_on),
         lacks.format("G1", trace_on)),
        ("C1: G0's trace line 1 reading 0", edit(
            0, trace_on, "exception-trace=1", "exception-trace=0"),
         lacks.format("G0", trace_on)),
        ("C1: G1's kernel report of the fault", lambda text: insert(
            text, f"BE_MVP_G1: {CHERI_TRACE_OFF}",
            f"BE_MVP_G1: {CHERI_REPORT_LINE}"),
         "rejected '===== CHERI exception'"),
        ("C2: G0's bounded write of all 64 bytes", edit(
            0, short, "result=-1 errno=14", "result=64 errno=0"),
         lacks.format("G0", short)),
        ("C2: G1's bounded write of 16 bytes", edit(
            1, short, "result=-1 errno=14", "result=16 errno=0"),
         lacks.format("G1", short)),
        ("C2: G0's whole write failing", edit(
            0, whole, "result=64 errno=0", "result=-1 errno=14"),
         lacks.format("G0", whole))]


def cheri_fault_mutations(first):
    """beryllium-cheri: C3's mutations of cheri-fault-hs's capture (FIRST,
    domain 0's required lines, holds the child's line): the CHERI fault
    delegated, another cause, address, or mode in the DETAIL, the run
    passing, and the faulting domain's child printing or its trace line 0
    missing."""
    bounds = next(line for line in first
                  if line.startswith(CHERI_TESTS + "bounds "))
    base, addr = re.search(r" base=(0x[0-9a-f]+) addr=(0x[0-9a-f]+)$",
                           bounds).groups()
    detail = "none of the variant's DETAIL lines"

    def faulting(text):
        return "BE_MVP_G" + re.search(r"^BE_MVP:DETAIL domain=([0-9]+) ",
                                      text, re.M).group(1) + ": "
    return [
        ("C3: hedeleg with the CHERI fault", lambda text: replace_in(
            text, "BE_MVP:09 HART_READY ", "hedeleg=0xb15d",
            "hedeleg=0x1000b15d"), "is not a WARL reading of 0xb15d"),
        ("C3: another cause", lambda text: replace_in(
            text, DETAIL_PREFIX, "cause=0x1c", "cause=0x17"), detail),
        ("C3: tval at the base", lambda text: replace_in(
            text, DETAIL_PREFIX, f"tval={addr}", f"tval={base}"), detail),
        ("C3: the fault from VS mode", lambda text: replace_in(
            text, DETAIL_PREFIX, "spvp=0", "spvp=1"), detail),
        ("C3: the run passing", lambda text: delete(delete(
            text, DETAIL_PREFIX), FAIL_PREFIX + "exception"),
         "no BE_MVP:FAIL exception line"),
        ("C3: the child's line after the trace line 0", lambda text: insert(
            text, faulting(text) + CHERI_TRACE_OFF, faulting(text) + bounds),
         "which the variant declares absent"),
        ("C3: the trace line 0 missing", lambda text: delete(
            text, faulting(text) + CHERI_TRACE_OFF),
         "which the DETAIL names, ends with")]


def cheri_mutation_test(data, expect, args, options, verdict, record):
    """beryllium-cheri: each of cheri_mutations() on the capture DATA,
    judged as main() judged it; the run's verdict, FAIL with a finding
    when a mutation was not rejected for its own reason. Its lines go to
    record["cheri_mutations"]."""
    mutations = cheri_mutations(expect) if verdict == "PASS" else []
    if not mutations:
        return verdict
    pins = read_pins(args.pins)
    report_data = pathlib.Path(args.report[0]).read_bytes() \
        if args.report else None
    text = data.decode("utf-8", "replace")
    out, failed = [], []
    for name, edit, wanted in mutations:
        got, judged = evaluate(edit(text), expect, args.mode, pins,
                               report_data, **options)
        named = [finding for finding in judged["findings"]
                 if wanted in finding]
        ok = got != "PASS" and bool(named)
        failed += [] if ok else [name]
        out.append(f"cheri-mutation {'ok  ' if ok else 'FAIL'} {name}: "
                   f"{got} {named[:1] if ok else judged['findings'][:2]}")
    out.append(f"BE_MVP_CHERI_MUTATIONS: {'FAIL' if failed else 'PASS'} "
               f"image={expect['image']} mutations={len(mutations)} "
               f"rejected={len(mutations) - len(failed)}")
    record["cheri_mutations"] = out
    if not failed:
        return verdict
    record["findings"] += [f"CHERI mutation {name!r} was not rejected for "
                           f"its own reason" for name in failed]
    record["result"], record["boot_marker"] = "FAIL", "FAIL"
    return "FAIL"


def report(verdict, record, name):
    """The checker's printed lines."""
    out = [f"finding: {finding}" for finding in record["findings"]]
    # M18-3f (5.3, row 16): each finding that a restart test row admits.
    out += [f"admitted: {text}" for text in record["fields"].get(
        "admitted", "").split(" | ") if text]
    card = record.get("card")
    out += [f"note: {note}" for note in card["notes"]] if card else []
    out += [f"{stop}" for stop in record["stops"]]
    fields = record["fields"]
    counts = " ".join(f"{key}={fields[key]}" for key in (
        "boot_hart", "kexec_hart", "rule_hart", "started", "exits_g0",
        "exits_g1", "denials_g0", "denials_g1", "mgmt_g0", "mgmt_g1",
        "records", "wakes", "overlap_ticks", "shorter_ticks",
        "alternations") if key in fields)
    lines = " ".join(f"{key}={value}" for key, value in
                     sorted(record["lines"].items()))
    out.append(f"BE_MVP_COUNTS: {counts} {lines}".rstrip())
    if record["costs"]:
        out.append("BE_MVP_COSTS: " + " ".join(
            f"{key}={value}" for key, value in sorted(
                record["costs"].items())))
    for label, values in sorted(record["probe_values"].items()):
        out.append(f"BE_MVP_PROBE_VALUES: {label} " + " ".join(
            f"{key}={value}" for key, value in values.items()))
    if fields.get("launcher_mode") in ("uboot", "card"):
        out.append(("BE_MVP_UBOOT: " + " ".join(
            f"{key}={fields[key]}" for key in (
                "load_bytes", "load_digest_kind", "load_digest",
                "moving_from", "moving_to", "moving_end", "fdt_blob",
                "fdt_loaded", "fdt_end", "fdt_in_place")
            if key in fields)).rstrip())
    out += log_report(record)
    # beryllium-cheri: the CHERI rules' mutations (--cheri-mutations).
    out += record.get("cheri_mutations", [])
    if card:
        out.append("BE_MVP_CARD: " + " ".join(
            f"{key}={value.replace(' ', '_')}"
            for key, value in card["facts"].items()))
        out.append(card["boundary"])
    out.append(f"BE_MVP_RESULT: {verdict} terminal={record['terminal']}")
    out.append(f"BE_MVP_CAPTURE[{fields['mode']} {name}]: {verdict}" + (
        f" stops={','.join(card['stops']) or 'none'}" if card else ""))
    return "\n".join(out)


def log_report(record):
    """M9's log lines of the checker's report: the class, state, and
    bindings; the printed registers and the replay (unprotected); the
    ticks, recorded and judged by form alone; each record's comparison
    with the reference and its recomputation; the declared self-report."""
    log = record.get("log")
    if not log:
        return []
    contract, registers = log.get("contract") or {}, log.get(
        "registers") or {}
    ticks = log.get("ticks") or {}
    out = [f"BE_MVP_LOG: contract={contract.get('sequence', '-')}/"
           f"{contract.get('run', '-')} r2={log.get('r2') or '-'} "
           f"state={log.get('state') or '-'} count={log.get('count')} "
           f"lines={log.get('lines', 0)} bytes={log.get('volume_bytes', 0)}"
           f" boot_image={log.get('boot_image') or '-'} reference="
           f"{(log.get('reference') or '-')[:16]} export="
           f"{(log.get('export_sha256') or '-')[:16]}"]
    for at in ("barrier", "terminal", "replayed"):
        values = registers.get(at)
        out.append(f"BE_MVP_LOG_REGISTERS: at={at}" + "".join(
            f" r{index}={value}" for index, value in enumerate(
                values or [])) + (" none" if not values else "") +
            (" (unprotected)" if at == "replayed" else ""))
    out.append("BE_MVP_LOG_TICKS: barrier=" + (ticks.get("barrier") or
                                               "none") + "".join(
        f" launch_g{domain}={value}" for domain, value in sorted(
            (ticks.get("launch") or {}).items())))
    out += [f"BE_MVP_LOG_RECORD: seq={row['recnum']} object={row['object']}"
            f" stream={row['stream']} reference={row['fields']} "
            f"recomputed={row.get('recomputed', 'none')}"
            for row in log.get("records") or []]
    out += [f"BE_MVP_LOG_SELF_REPORT: {finding} (declared)"
            for finding in record.get("log_declared") or []]
    return out


def load_check_boundary():
    """tests/check-boundary.py, whose judge_board() judges a boot from a
    card's commit records: loaded once, by the card mode alone."""
    global CHECK_BOUNDARY
    if CHECK_BOUNDARY is None:
        spec = importlib.util.spec_from_file_location(
            "mvp_check_boundary", HERE / "check-boundary.py")
        CHECK_BOUNDARY = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(CHECK_BOUNDARY)
    return CHECK_BOUNDARY


CHECK_BOUNDARY = None


def card_boundary(text, expect, options, findings):
    """The card mode's judgement of M-mode's records: TEXT, the whole
    capture, by judge_board() with board.json's tables and partition
    authority, its findings added to FINDINGS; the boundary's line, today's
    NOT-APPLICABLE one with the boundary off."""
    checker = load_check_boundary()
    if "boundary" not in expect:
        return checker.NOT_APPLICABLE.strip()
    found, facts = checker.judge_board(
        expect, options["card_board"], text, options["card_tables"],
        options["card_authority"])
    findings += found
    return checker.board_line(found, facts)


def load_check_image():
    spec = importlib.util.spec_from_file_location(
        "mvp_check_image", HERE / "check-image.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def check_image(spec, pins_path, kernel_path, expect_path,
                report_path=None):
    """--check-image TOOLCHAIN:IMG:BIN[:VARIANT]: a board image, before any
    loader sees it, by tests/check-image.py's boot-image rules and its
    expectation (--expect), which names the image's variant (or its
    scenario, or a probe image itself) and declares whether its shim is a
    boundary-on one (M11-7);
    a v2 or v3 expectation (te-poc's, anchor's, or a variant's) with the
    authority report it names (--report), against that scenario's DTBs and
    bootargs."""
    parts = spec.split(":")
    if len(parts) not in (3, 4) or parts[0] not in ("gcc", "clang"):
        print(f"--check-image {spec!r} is not TOOLCHAIN:IMG:BIN[:VARIANT]")
        return 2
    toolchain, image_path, flat_path = parts[:3]
    variant = parts[3] if len(parts) == 4 else None
    images = load_check_image()
    data = pathlib.Path(image_path).read_bytes()
    flat = pathlib.Path(flat_path).read_bytes()
    kernel = pathlib.Path(kernel_path).read_bytes() if kernel_path else None
    scenario_name = None
    try:
        scenario = images.TWO_GUESTS
        expect = json.loads(pathlib.Path(expect_path).read_text(
            encoding="utf-8"))
        # A probe image is named by its own expectation (no variant).
        probe = bool((expect.get("outcome") or {}).get("probe"))
        named = variant or (expect["image"] if probe else
                            expect["scenario"])
        if expect["image"] != named:
            raise ValueError(f"the expectation is {expect['image']}'s, "
                             f"not {named}'s")
        report_data = pathlib.Path(report_path).read_bytes() \
            if report_path else None
        if "report" in expect:
            if report_data is None or hashlib.sha256(
                    report_data).hexdigest() != expect["report"]["sha256"]:
                raise ValueError("the --report file is not the "
                                 "expectation's authority report")
            scenario = images.Scenario(expect, json.loads(report_data))
            scenario_name = scenario.name
        elif report_data is not None:
            raise ValueError("the expectation names no authority report")
        boot = images.check_boot(data, images.BOOT_TEXT_OFFSET, flat,
                                 images.read_pins(pins_path), kernel,
                                 variant=variant, scenario=scenario,
                                 boundary="boundary" in expect)
        result = "PASS"
    except (images.ImageError, KeyError, ValueError, TypeError) as error:
        boot, result = {}, f"FAIL {error}"
    fdt = STAGING + align_up(len(data), FDT_ALIGN)
    print(f"BE_MVP_BOOT_IMAGE[{toolchain}]: {result} {image_path} "
          f"bytes=0x{len(data):x} "
          f"sha256={hashlib.sha256(data).hexdigest()} "
          f"flat_sha256={hashlib.sha256(flat).hexdigest()} "
          f"kexec_fdt=0x{fdt:x} variant={variant or 'none'} "
          f"dtb0=0x{boot.get('dtb0_offset', 0):x}"
          + (f" scenario={scenario_name}" if scenario_name else ""))
    return 0 if result == "PASS" else 1


def number(text):
    return int(text, 0)


def crc32_text(text):
    """A CRC-32 as U-Boot prints it, or with 0x."""
    return int(text, 16)


def md5_text(text):
    """An MD5 as U-Boot's md5sum prints it: 32 hexadecimal digits."""
    if not re.fullmatch(r"[0-9a-fA-F]{32}", text):
        raise argparse.ArgumentTypeError(f"{text!r} is not an MD5's 32 "
                                         f"hexadecimal digits")
    return text.lower()


def report_for(expect, reports):
    """The authority report among REPORTS ({SHA-256: bytes}) that EXPECT
    names by its SHA-256, or None."""
    return reports.get(expect.get("report", {}).get("sha256"))


def card_board_problem(board, expect, toolchain, keys=False):
    """What of BOARD (board.json) is not of its form, or not the
    expectation's (its image, its boundary, a digest exactly where the tree
    holds one, its tables and partition authority exactly where the
    boundary is on); or None. With KEYS, the keys it checks, in order (the
    test refuses each in turn)."""
    if not isinstance(board, dict) or board.get("schema") != \
            CARD_BOARD_SCHEMA:
        return f"not of schema {CARD_BOARD_SCHEMA}"

    def text(*keys):
        value = board
        for key in keys:
            value = value.get(key) if isinstance(value, dict) else None
        return value if isinstance(value, str) else None

    def form(pattern, *keys):
        return re.fullmatch(pattern, text(*keys) or "") is not None

    def linked(key):
        """A file under the build root, by its path from it, and SHA-256."""
        name = text(key, "file") or ""
        return bool(name) and not name.startswith("/") and ".." not in \
            name.split("/") and form(r"[0-9a-f]{64}", key, "sha256")
    boundary, harts = expect.get("boundary"), board.get("harts")
    harts = harts if isinstance(harts, list) and all(
        isinstance(hart, dict) for hart in harts) else []
    roles = {hart.get("hartid"): hart.get("role") for hart in harts}
    regions = board.get("root_regions")
    checks = (
        ("image", board.get("image") == expect["image"]),
        ("sitting", board.get("sitting") in CARD_SITTINGS),
        ("toolchain", text("toolchain") in (toolchain,) if toolchain else
         text("toolchain") is not None),
        ("boundary", board.get("boundary") == ("on" if boundary else "off")),
        ("digest", form(r"[0-9a-f]{64}", "digest") if boundary and
         boundary.get("record") else board.get("digest", 0) is None),
        ("board_image", form(r"[0-9a-f]{64}", "board_image", "sha256")),
        ("firmware", form(r"0x[0-9a-f]+", "firmware", "load")),
        ("sbi_version", form(r"[0-9]+\.[0-9]+", "sbi_version")),
        ("sbi_extensions", None not in (text("sbi_extensions", "standard"),
                                        text("sbi_extensions",
                                             "experimental"))),
        ("reset_device", None not in (text("reset_device", "reboot"),
                                      text("reset_device", "shutdown"))),
        ("platform_name", bool(text("platform_name"))),
        ("product_name", bool(text("product_name"))),
        ("root_regions", isinstance(regions, list) and bool(regions) and all(
            isinstance(region, str) for region in regions)),
        ("harts", len(roles) == len(harts) and all(
            type(hart) is int and hart >= 0 for hart in roles) and set(
                roles.values()) <= set(CARD_ROLES) and [
                    sorted(hart for hart, role in roles.items()
                           if role == name) for name in CARD_ROLES[:2]] ==
         [[0], [1, 2]]),
        ("tables", linked("tables") if boundary else
         board.get("tables", 0) is None),
        ("partition_authority", linked("partition_authority") if boundary
         else board.get("partition_authority") is None))
    if keys:
        return [name for name, _ in checks]
    problems = [name for name, good in checks if not good]
    return f"{', '.join(problems)} not of its form, or not the " \
        f"expectation's" if problems else None


def card_observed_form(observed):
    """Whether OBSERVED is of mvp/k3/observed.json's form: exactly its keys,
    each value a string, or a list of strings, as card_facts() writes it."""
    def keyed(value, keys):
        return isinstance(value, dict) and set(value) == set(keys)

    def strings(values):
        return isinstance(values, list) and all(
            isinstance(value, str) for value in values)
    if not keyed(observed, ("schema", "rom", "firmware", "uboot")) or \
            observed["schema"] != CARD_OBSERVED_SCHEMA:
        return False
    firmware, uboot = observed["firmware"], observed["uboot"]
    return strings(observed["rom"]) and keyed(
        firmware, (*CARD_HARDWARE, "devices", "other_lines")) and strings(
            [firmware[key] for key in CARD_HARDWARE]) and keyed(
                firmware["devices"], CARD_DEVICES) and strings(list(
                    firmware["devices"].values())) and strings(
                        firmware["other_lines"]) and keyed(
                            uboot, ("memory",)) and isinstance(
                                uboot["memory"], str) and \
        CARD_MEMORY.fullmatch(uboot["memory"]) is not None


def card_options(parser, args, expect, image):
    """The card mode's inputs (M11-B), each refused by name on standard
    error before any record is written: board.json, against the
    expectation and --image, and with the boundary on its tables and
    partition authority (files under --build-root, each of its SHA-256, by
    tests/check-boundary.py's board_refusal()); --memory, of print_size()'s
    form; and observed.json, of its own; with each one's SHA-256 for
    the record."""
    if not (args.board and args.memory and image is not None):
        parser.error("--mode card needs --board, --memory, and --image")
    if not CARD_MEMORY.fullmatch(args.memory):
        parser.error(f"--memory {args.memory!r} is not a size as U-Boot "
                     f"prints it (a number, then KiB to EiB, or Bytes)")
    loaded, inputs = {}, {"memory": args.memory, "observed": None,
                          "tables": None, "partition_authority": None}
    for name, path in (("board", args.board), ("observed", args.observed)):
        if path is not None:
            try:
                data = pathlib.Path(path).read_bytes()
                loaded[name] = json.loads(data)
            except (OSError, ValueError) as error:
                parser.error(f"--{name} {path} cannot be read: {error}")
            inputs[name] = hashlib.sha256(data).hexdigest()
    why = card_board_problem(loaded["board"], expect, args.toolchain)
    if why:
        parser.error(f"--board {args.board}: {why}")
    if loaded["board"]["sitting"] == "second" and not args.observed:
        parser.error(f"--board {args.board} is of the second sitting, whose "
                     f"captures need --observed (the first sitting's facts)")
    if hashlib.sha256(image).hexdigest() != \
            loaded["board"]["board_image"]["sha256"]:
        parser.error(f"--image {args.image[0]} is not board.json's "
                     f"board_image")
    if args.observed and not card_observed_form(loaded["observed"]):
        parser.error(f"--observed {args.observed} is not of "
                     f"{CARD_OBSERVED_SCHEMA}'s form")
    root = pathlib.Path(args.build_root or DEFAULT_BUILD)
    for name in ("tables", "partition_authority") if "boundary" in expect \
            else ():
        entry = loaded["board"][name]
        try:
            data = (root / entry["file"]).read_bytes()
            loaded[name] = json.loads(data)
        except (OSError, ValueError) as error:
            parser.error(f"--board {args.board}: its {name} cannot be read: "
                         f"{error}")
        if hashlib.sha256(data).hexdigest() != entry["sha256"]:
            parser.error(f"--board {args.board}: its {name} "
                         f"{entry['file']} is not of its SHA-256")
        inputs[name] = entry["sha256"]
    why = load_check_boundary().board_refusal(
        expect, loaded["tables"], loaded["partition_authority"]) \
        if "boundary" in expect else None
    if why:
        parser.error(f"--expect {args.expect} with --board {args.board}: "
                     f"{why}")
    try:
        heap = card_heap_rule()
    except ValueError as error:
        parser.error(f"the board description: {error}")
    return {"card_board": loaded["board"], "card_memory": args.memory,
            "card_observed": loaded.get("observed"),
            "card_tables": loaded.get("tables"),
            "card_authority": loaded.get("partition_authority"),
            "card_heap": heap, "card_inputs": inputs}


def main(argv):
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("capture", nargs="?")
    parser.add_argument("--expect")
    parser.add_argument("--expect-dir", action="append")
    parser.add_argument("--report", action="append", default=[])
    parser.add_argument("--mode", choices=("direct", "kexec", "uboot",
                                           "card"), default="direct")
    # M11-B's card mode: the gate's board.json of the image, U-Boot's DRAM
    # size in the sitting's boot from the NOR, the first sitting's facts.
    parser.add_argument("--board")
    parser.add_argument("--memory")
    parser.add_argument("--observed")
    # beryllium-cheri: the monitor variant whose values the checks expect.
    parser.add_argument("--monitor", choices=tuple(MONITOR_HEDELEG),
                        default="riscv")
    # beryllium-cheri: the CHERI rules' mutations of a passing capture
    # (cheri_mutation_test()), for the CHERI-aware monitor's runs.
    parser.add_argument("--cheri-mutations", action="store_true")
    parser.add_argument("--pins", default=str(DEFAULT_PINS))
    parser.add_argument("--sbi-version")
    parser.add_argument("--kexec-fdt", type=number)
    parser.add_argument("--image", action="append", default=[])
    parser.add_argument("--image-bytes", type=number)
    parser.add_argument("--image-crc32", type=crc32_text)
    parser.add_argument("--image-md5", type=md5_text)
    parser.add_argument("--toolchain", choices=("gcc", "clang"))
    parser.add_argument("--json")
    parser.add_argument("--check-image")
    parser.add_argument("--kernel")
    parser.add_argument("--dtb")
    parser.add_argument("--typed")
    parser.add_argument("--nonce")
    parser.add_argument("--session")
    parser.add_argument("--reference", action="append")
    parser.add_argument("--build-root")
    parser.add_argument("--log-json")
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--mutation-test", action="store_true")
    parser.add_argument("--write-fixtures")
    args = parser.parse_args(argv[1:])
    global HEDELEG, HEDELEG_REQUIRED
    HEDELEG, HEDELEG_REQUIRED = MONITOR_HEDELEG[args.monitor]
    many = args.self_test or args.mutation_test or args.write_fixtures
    # The card mode is asked for, and its inputs are its alone.
    if args.mode != "card" and (args.board or args.memory or args.observed):
        parser.error("--board, --memory, and --observed are the card "
                     "mode's (--mode card)")
    if args.mode == "card" and (many or args.check_image or
                                args.sbi_version):
        parser.error("--mode card judges one capture, its SBI version "
                     "board.json's")
    if args.cheri_mutations and (args.monitor != "cheri" or many):
        parser.error("--cheri-mutations judges one capture of the "
                     "CHERI-aware monitor (--monitor cheri)")
    if len(args.report) > 1 and not many:
        parser.error("one --report, the expectation's")
    if len(args.image) > 1 and not args.write_fixtures:
        parser.error("one --image, the capture's")
    if args.dtb and not args.kernel:
        parser.error("--dtb, the measured domain's DTB, needs its --kernel")
    measured = (pathlib.Path(args.kernel).read_bytes(),
                pathlib.Path(args.dtb).read_bytes()) if args.dtb else None
    if args.check_image:
        if not args.expect:
            parser.error("--check-image needs the image's --expect")
        return check_image(args.check_image, args.pins, args.kernel,
                           args.expect, (args.report or [None])[0])
    if many:
        if not args.expect_dir:
            parser.error("--expect-dir is required")
        expects = {}
        for directory in args.expect_dir:
            expects.update(load_expects(directory))
        pins = read_pins(args.pins)
        reports = {hashlib.sha256(data).hexdigest(): data for data in (
            pathlib.Path(path).read_bytes() for path in args.report)}
        for name in ("te-poc", "anchor", "io-service", "remap"):
            if name in expects and report_for(expects[name], reports) is \
                    None:
                parser.error(f"{name}'s expectations need its --report")
        if "anchor" in expects and measured is None:
            parser.error("anchor's expectations need its measured domain's "
                         "--kernel and --dtb")
        if args.write_fixtures:
            if any("=" not in spec for spec in args.image):
                parser.error("--image KIND=BOOT_IMG with --write-fixtures")
            return write_fixtures(args.write_fixtures, expects, pins,
                                  reports, measured, {
                                      kind: pathlib.Path(path).read_bytes()
                                      for kind, path in (
                                          spec.split("=", 1)
                                          for spec in args.image)},
                                  pathlib.Path(args.build_root or
                                               DEFAULT_BUILD))
        if not {"te-poc", "anchor"} <= set(expects):
            parser.error("the self-test and mutations need te-poc's and "
                         "anchor's expectations (--expect-dir), their "
                         "--report, and anchor's --kernel and --dtb")
        old, old_reports = pre_m6()
        before, before_reports = pre_m7()
        prior, prior_reports = pre_m9()
        era, era_reports, era_references = pre_m11()
        reports.update(old_reports)
        reports.update(before_reports)
        reports.update(prior_reports)
        reports.update(era_reports)
        root = pathlib.Path(args.build_root or DEFAULT_BUILD)
        if args.self_test:
            return self_test(dict(before, **old), pins, reports, measured,
                             before, prior, expects, era, era_references,
                             root)
        return mutation_test(dict(before, **old), pins, reports, measured,
                             before, prior, expects, era, era_references,
                             root)
    if not args.capture or not args.expect:
        parser.error("a capture and --expect are required")
    expect = json.loads(pathlib.Path(args.expect).read_text(encoding="utf-8"))
    # beryllium-cheri: the hedeleg a CHERI variant's image arms, which its
    # expectation states (cheri-fault-hs's, without cause 28).
    if args.monitor == "cheri" and "hedeleg" in expect["outcome"]:
        HEDELEG, HEDELEG_REQUIRED = (int(value, 16) for value in
                                     expect["outcome"]["hedeleg"])
    data = pathlib.Path(args.capture).read_bytes()
    options = {"sbi_version": args.sbi_version, "kexec_fdt": args.kexec_fdt,
               "measured": measured, "toolchain": args.toolchain,
               "reference": args.reference, "build_root": args.build_root}
    # A console image's run (tests/session-typist.py): its keys, its
    # nonce, and its session file.
    if args.typed:
        options["typed"] = pathlib.Path(args.typed).read_text(
            encoding="ascii")
    if args.nonce:
        options["nonce"] = pathlib.Path(args.nonce).read_text(
            encoding="ascii").strip()
    if args.session:
        options["session"] = pathlib.Path(args.session).read_bytes()
    if args.image:
        image = pathlib.Path(args.image[0]).read_bytes()
        options.update(image_bytes=len(image), image_crc32=zlib.crc32(image),
                       image_md5=hashlib.md5(image).hexdigest(),
                       image_data=image)
    for key, given in (("image_bytes", args.image_bytes),
                       ("image_crc32", args.image_crc32),
                       ("image_md5", args.image_md5)):
        if given is not None and options.get(key, given) != given:
            parser.error(f"--{key.replace('_', '-')} is not --image's")
        if given is not None:
            options[key] = given
    if args.mode == "card":
        options.update(card_options(parser, args, expect,
                                    options.get("image_data")))
    verdict, record = evaluate(
        data, expect, args.mode, read_pins(args.pins),
        pathlib.Path(args.report[0]).read_bytes() if args.report else None,
        **options)
    if args.cheri_mutations:
        verdict = cheri_mutation_test(data, expect, args, options, verdict,
                                      record)
    record["capture"] = {"sha256": hashlib.sha256(data).hexdigest(),
                         "bytes": len(data)}
    record["expect"] = {"image": expect["image"],
                        "scenario_sha256": expect["scenario_sha256"]}
    record["toolchain"] = args.toolchain
    if args.mode == "card":
        record["inputs"] = options["card_inputs"]
    # The rebuilt log (log.json; mvp/docs/log-profile.md, 5.2), when the
    # run printed a block that rebuilds, in the run record.
    exported = record.pop("log_export", None)
    target = log_json_path(args.log_json, args.json)
    if target is not None and exported is not None:
        target.write_bytes(LOG.render(exported))
    if args.json:
        pathlib.Path(args.json).write_text(
            json.dumps(record, indent=1, sort_keys=True) + "\n",
            encoding="utf-8")
    print(report(verdict, record, expect["image"]))
    return VERDICT_STATUS[verdict]


if __name__ == "__main__":
    sys.exit(main(sys.argv))
