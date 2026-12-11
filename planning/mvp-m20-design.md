<!-- SPDX-License-Identifier: GPL-3.0-only -->
<!-- Copyright (C) 2026 James Morris <jmorris@namei.org> -->

# MVP 2.0 milestone M20 design: the first non-Linux VS domain

This page is M20-2's design, the second work package of the
[M20 plan](mvp-m20-plan.md). It decides the fourteen items of the
plan's section 7 within the plan's bounds and the responsible human's
decisions since the plan: one VS domain of `anchor`'s shape runs a
runtime that is not Linux, in two workstreams, one with Hermit and one
with the purpose-built runtime, and each gives its own result.

It rests on the bake-off of the plan's section 5, which ran in scratch
under emulation, and which this page holds as a record (section 2). The
bake-off is evidence for no claim (the plan's rule 5). The build is
written afresh from this page, and nothing of the trials' code, the
common adapter's among it, is committed (the plan's rule 6).

## Status

**Proposed by the commit that adds this page**, on the public
development line, where each commit is prepared unsigned and the
responsible human signs it off and pushes it. If that commit is on the
public `main` with the responsible human's `Signed-off-by`, this design
is accepted as written, with D-Q1 to D-Q10 at their defaults (section
9), and with the decisions and readings that section 8 names. Any other
answer needs a revised commit before the sign-off. The project's
internal records keep the commit IDs and the instruction.

**What its sign-off authorizes:** M20-3, the build, and M20-4, the
words and the gates, as section 7 lists them: the shared part, Hermit's
workstream, and the purpose-built runtime's workstream; and, for each
workstream, its result's words and gates. Under emulation only. Nothing
else.

**What it does not authorize:** anything on the board; a change to an
accepted model file, a model instance, the policy, the policy checker,
the layout's header, the measurement log's format, or M8's leaves; a
claim before a result; a release, which S3-F.4 governs; a push. Each
range lands on `main` by S3-F.3's order, on its own (7.2).

**The commit before it.** One, in the plan's order (its M20-2 row): the
AI-assistance disclosure's section, which covers the plan, the
bake-off, and this page. It takes the next free number at its commit.
A whole `./mvp/mvp check` passes from a clean clone at that commit. The
commit that adds this page changes nothing outside `planning/`, and the
text of no accepted document.

**Two results.** M20 gives two results, one for each workstream, each
accepted by the sign-off of its own range and followed by its own minor
release, and one evidence record, `planning/mvp-m20-evidence.md`, with
a section for each. By the responsible human's `m20: two releases`,
this is an exception, for M20 alone, to S3-F.3's one result for each
milestone and to the M20 plan's one choice and one result; the sign-off
of this page decides it by name (section 8, item 5). No range lands
before the release before its own is cut (S3-F.3; 7.2).

## 1. In short

**The use.** One VS domain of `anchor`'s shape runs a runtime that is
not Linux in Linux's place, and takes the protected VS domain's whole
part (the plan's Q3 and M20-R5): the secret page, the HMAC service over
the request and response pages, the refused management calls, its
denied store from VU mode, and the host's pause and termination. VS
domain 0 keeps the plain Linux guest. No hart is started or stopped
after the barrier, no M-mode code is added, the guest-visible SBI
surface does not change, and nothing runs on the board.

**Two workstreams.** The bake-off found all three trials eligible
(2.4), and the plan's rule, applied, puts Hermit first (4.1). The
responsible human then took Hermit and the purpose-built runtime as
two workstreams in parallel, set seL4 with Microkit aside for the
supervisor-domain work, and made each workstream its own result and
minor release (his decisions of 2026-12-11, 4.1). The purpose-built
runtime is taken by his decision, not by the rule: section 8 names that
departure.

**What the two share, and what each adds.** The shared part is the
boot image's second kernel file, the scenario machinery, the
measurement of each VS domain's own file, the checks' new rules, and
Fedora 44's Rust toolchain in the tool lock. Hermit's workstream adds
Hermit's pinned sources, four patches, a target spec, its vendored
crates, `llvm`'s tools, and a role crate. The purpose-built runtime's
workstream adds the project's own runtime crate, `be-vs-rt`, and its
role crate.

| # | The item (plan, section 7) | The design | Where |
| --- | --- | --- | --- |
| 1 | The choice, with the bake-off's record | All three trials eligible; the rule gives Hermit; by his decisions, Hermit and the purpose-built runtime go on as two workstreams, and seL4 with Microkit is set aside | 2.4, 4.1 |
| 2 | The runtime's image | **Hermit:** the loader with the kernel-and-role ELF embedded, behind an Image header; four patches over a pinned commit; its crates pinned by five locks, read from a cache that every build root checks against a committed list, each git source by its commit and tree and each archive by its digest. **Runtime:** one flat file behind an Image header, from the project's own crate. **Both:** Fedora 44's Rust 1.100.0, offline; two clean builds equal | 4.2 |
| 3 | The boot image and the payload | **Shared:** a second kernel file at the first's end, rounded up to 4 KiB, bounded by the kernel file's maximum; a define keeps every other image's bytes; no restart, so no pristine copy | 4.3 |
| 4 | The runtime's program | **Hermit:** Hermit's kernel as patched, and the role's own step into VU mode. **Runtime:** its own entry, traps, and step into VU mode. **Both:** the HMAC service, the management calls, the console lines, and the ends of the protected VS domain's part | 4.4 |
| 5 | The scenario | **Shared:** `anchor-hermit` and `anchor-vsrt`, each `anchor` but for its name, its purpose, its variants, and VS domain 1's kernel file; checks pin every other input equal to `anchor`'s | 4.5 |
| 6 | The measurement | **Shared:** each VS domain's kernel record tied to its own file on both paths; the launch registers, the secret page's gate, and the reference as in `anchor`; the log's format unchanged | 4.6 |
| 7 | The checks | **Shared:** the generator's, the capture checker's, the image checker's, and the reference's rules; the judge's window; the boot's three negatives. **Each workstream:** its runtime's two negatives and its rows | 4.7 |
| 8 | The tool lock, the closure, and the licence manifest | **Shared:** Rust 1.100.0's roles and packages; the licence manifest's page. **Hermit:** `llvm`'s three tools. **Each workstream:** its packages' rows, and the new licence texts that they name (seven in all) | 4.8 |
| 9 | The inventory | Every change to the monitor, the boot image, the measurement, and the tool lock; M8's records and stage 1's readings unmoved | 4.9, 6 |
| 10 | The sentences made untrue, and the clauses that name Linux | Named by file and line, each classed | 4.10 |
| 11 | The claim's words | One clause and limit for each result | 5.5 |
| 12 | The CHERI variant | Plain only; the CHERI check's reference gains nothing | 4.12 |
| 13 | What is left | Named, each with its reason | 4.13 |
| 14 | The work packages, the soft limits, and the gates | Five packages; limits for each kind; the plan's gates with the second clean build | 7 |

**What is new since the plan.** Two workstreams and two results, where
the plan has one choice and one result: an exception for M20 alone,
which section 8 names (item 5). seL4 with Microkit set aside.
Hermit built with Fedora 44's own Rust and `llvm` (2.5), where its
trial used a nightly toolchain.

## 2. The facts that the design rests on

This section holds the facts at the plan's base, M18-3's changes where
they touch a path that M20 reads, the common adapter, the bake-off's
record, the toolchain, and what the emulator shows. The record is held
here, condensed, as the plan's item 1 asks. A trial's outcome is a fact
about the trial under its conditions, and never an assessment of the
candidate's project (the plan's section 10). Times are UTC, and
milliseconds are of `time`, which the emulator counts at 10 MHz. Code
lines are neither blank nor comments, by each trial's own counter.

### 2.1 The base, and what M18 changes that M20 reads

The facts are stated at the plan's base, the public `main` `1f80b32e`.
M18-3's range, as signed (`09ff2432`), changes some of the paths that
M20 reads. Read path by path:

- **Unchanged by M18-3:** the payload's own files (`mvp-payload.c`,
  `mvp-payload.h`, `mvp-guest-payload.S`, `mvp-boot.lds`, and
  `mvp-layout.h`), `gen-payload.py`, `tests/payload-test.c`, and
  `guest-pins.py`.
- **Changed by M18-3:** the payload's consumers (`mvp-runtime.c`,
  `check-capture.py`, `check-image.py`, `gen-scenario.py`,
  `gen-reference.py`, `log_module.py`, `run-qemu.sh`, `evidence.py`,
  `mvp/Makefile`, and `mvp/tools.mk`); the plain guest, whose Image
  grows from 2,495,396 to 2,511,780 bytes (`image_size` from
  `0x296ca0` to `0x29aca0`), with its init and `be-mgmt.ko`; restart's
  trees, and the licence manifest's rows for them; and
  `BE_MVP_RESTART` with its pristine copy, under that define alone.
- **What follows for M20:** the room for a second kernel file shrinks
  by `0x4000` with the larger Image, from `0x19e000` to `0x19a000`
  bytes (by arithmetic; M20-3 measures it). With the plain guest at its
  3 MiB budget the room is 1 MiB, the figure that the plan's 5.3 names.
  Both runtimes fit: Hermit's file is at most 556,976 bytes (2.5), and
  the purpose-built runtime's 24,000. With the CHERI guest's pinned
  Image the room is `0x97000`; 4.12 holds what follows from it.
- **The base is checked again at each move:** a script compares the
  inventory's paths with the base's at each move of the base (6.4). A
  premise that changes is the plan's stop 14.

### 2.2 The offer, and what assumes Linux

The plan's 3.1 lists what the monitor offers a VS domain, and its 3.2
what assumes Linux. Each eligible trial's scored runs took that offer
as it is, but for the second kernel file (Q2) and the Image header on
its own file: no SBI call beyond the offer's (each run's count of
refused calls is zero), no interrupt beyond the VS timer, no FP or
vector instruction, and no device. Every change that a trial needed was
a change to the candidate, to the role, or to the judge, as each need
in 2.4 says. The claim ledger's rows that name Linux (C-08, C-11, C-16,
C-22, and C-51) stay true of their own evidence; 4.10 classes each.

### 2.3 The common adapter

The four trials ran on one common adapter, written in scratch under
the plan's exception for M20-2, read line by line, and accepted before
any trial used it. It is the record's frame of reference, not the
build: M20-3 writes its own parts afresh (the plan's rule 6).

- **Its identity:** a patch over the base (SHA-256 `1d6ac01e…`; 21
  files, 3,049 lines added and 58 removed), which gives the tree
  `cf060a83`; 2,189 counted lines, against the plan's estimate of about
  1,270.
- **What it holds:** the define `BE_MVP_DOMAIN_KERNELS`, which only its
  two scenarios' images compile; a payload layout of 88 bytes (64
  elsewhere), with `BE_MVP_PAYLOAD_KERNEL1_FILE_MAX`; `BE_MVP:04` once
  for each VS domain; a copy of the boot link script, made at build
  time; VS domain 1's launch register, from its own file; the judge's
  new rules; a reader of the rings; and the kit, which runs a candidate
  in the evaluator's image.
- **Its two scenarios:** one shaped as `anchor`, in which VS domain 1
  takes the candidate's file, and a smoke scenario shaped as
  `two-guests`. The policy is byte for byte `anchor`'s, and `anchor` is
  unchanged. All 236 flat and boot images are the base's, and its
  fourteen departures from its own design change none of them.
- **Its fourteen departures from its own design**, each standing, and
  none a rule for M20-3: every M20 rule in a Make file of its own,
  included at the end of `mvp/Makefile`; its two scenarios admitted by
  name in the generator, whose self-test does not run on them; the
  judge's relaxed rules for the smoke scenario alone; the Make controls
  admitting its settings, the ledger's pins left stale in scratch, so
  no whole `check` is claimed; an image check of its own partition
  report; the boot link script a copy; the tick probe kept in the smoke
  scenario; the image ID from the caller; the kit's tree a repository
  of its own; a diagnostic patch applied by `git apply`; VS domain 1's
  launch register from its own file; `log_module.py` unchanged;
  `.tar.xz` archives; and `/proc/loadavg` for `uptime` in the
  container.
- **Its sixteen mutants:** twelve caught and one equivalent; each of
  the other three owes a case at M20-3 (4.7).
- **Two rules that every trial met:** the smoke run keeps running at
  least 1 s of guest time after its first line, since the monitor
  refuses a shutdown before the tick probe's PONG; and a run's ring
  records stay at or under `0x8000` bytes, or the time to the first
  line is not measured.

### 2.4 The bake-off's record

#### What the four trials share

Each trial had at most 72 hours of active work, on the same base and
adapter. Each scored invocation ran with the kit at the tree `cf060a83`
(its `SHA256SUMS` `4c522908…`), with no diagnostic and no patch. Every
candidate was built and run in a container of the evaluator's image, on
a second host. Every role was written to one text of the role's lines
(final SHA-256 `cdac569d…`). The rulings R-1 to R-4 apply to every trial
alike; the responsible human decides them at the design's sign-off
(section 8):

- R-1: the scored runs that count are the file of record's. Every
  earlier scored run stays in the record with the need that answered
  it, and those needs count in 5.3's preference, but for the judge's.
- R-2: memory by reading is taken, for every candidate alike, and a
  bound as a bound.
- R-3: a change made so that the tick probe is answered in VS or VU
  mode before the first management call is the judge's need, not the
  offer's or the candidate's.
- R-4: the slow terminate in one seL4 run (below).

#### The comparison at a glance

The files of record, with the Linux control beside them (a dash where
nothing applies). The rows from the error answers on are not the files
of record's scored runs: unscored images, made to fail; the runs that
R-1 keeps with their needs; and how each trial was made. Two of Hermit's
scored runs, both passing and both counted, carry the host's load mark
(`load>6`): the first run of each scenario's first invocation, the
role's (entry 7.945 ms, first line 55.890 ms, readiness 333.913 ms) and
the smoke one's (first line 63.711 ms). The three trials' toolchains
were outside the tool lock, the control's the lock's own. Hermit's
rebuild with Fedora's 1.100.0 (2.5) is not in this table.

| Measure | The purpose-built runtime | Hermit | seL4 with Microkit | The Linux control |
| --- | --- | --- | --- | --- |
| File of record | `be-prot-role.bin`, `19913a35…e9e1` | `m20-hermit.bin`, `f3cfbe48…` | `role.img`, `4c9adfab…`; smoke `smoke.img`, `5d57dc19…` | the plain guest's `Image` |
| Pins | its own code, at the trial's `2593e565` | `hermit@2d4d271d`; Rust `nightly-2026-12-01`; the trial's `r6` | `microkit-manifest` `c0304dc7`: Microkit `eb16d479` (`2.4.0-dev`), seL4 `62e345c2` (17.0.0), rust-sel4 `c819c27b` (6.0.0); 66 crates by `Cargo.lock` | Linux `v7.2`, the base's pinned guest |
| Scored runs that count (R-1) | 6 of 6 PASS | 8 of 8 PASS | 4 of 4 PASS; smoke 2 of 2 | two invocations in each scenario, each run PASS |
| Outcome | `eligible` | `eligible` | `eligible`, on three readings that R-1 to R-3 rule | measured, never eligible |
| File (bytes) | 24,000 | 487,264 | 377,744 (smoke 362,504) | 2,495,396 |
| Compressed (`.xz`) | 11,896 | 173,388 | 88,240 (smoke 85,060) | 956,844 |
| Loaded (`image_size`) | 167,936 (`0x29000`) | 520,232 (`0x7f028`) | 377,744 (`0x5c390`) | 2,714,784 (`0x296ca0`) |
| Entry (ms) | 6.6 to 9.0 | 5.7 to 8.3 | 6.0 to 8.2 | 5.8 to 8.1 |
| First line (ms) | 4.8 to 7.1; smoke 4.6 to 6.8 | 41.5 to 69.2; smoke 54.2 to 85.2 | 44.2 to 56.7; smoke 54.0 to 58.0 | 15.2 to 25.2; smoke 14.9 to 24.4 |
| Readiness (ms) | 275.8 to 363.4 | 316.0 to 371.4 | 327.1 to 342.8 | 347.0 to 502.0 |
| The judge's wait, within readiness | 240 ms (100 ms of the tree's timebase) | about 240 ms | 240 ms (without it, readiness 115.9 to 133.0 ms) | — |
| Resident memory (by reading, R-2) | the span, 167,936 bytes, and the three pages; exact | at least 520,232 and 422,586 bytes, at most the 64 MiB window; a bound | 4,789,376 bytes; exact | the 64 MiB window |
| Writable memory (by reading, R-2) | 143,360 bytes of the span (BSS, stacks, table pool) and the response page; mapped writable in VS mode, the window but 24,576 bytes; exact | at most the whole window, through its 1 GiB map; a bound | 14 pages in VU mode and the response page; in VS mode the kernel's window maps all of RAM writable; exact | the whole window at G-stage, and the response page |
| Memory in use at run time | no figure (R-2) | no figure (R-2) | no figure (R-2) | not measured (a departure) |
| Reachable from outside (step 3, by reading) | the entry (`a0`, `a1`, the tree, `bootargs`); the three pages; the SBI answers; the fault injected in its one VU step; no input, no interrupt taken | its SBI calls and the three pages; no device; no interrupt but the timer | the three pages, through `serve`; outbound, its SBI calls and the console; no device, no interrupt source | the request and response pages, console output, its SBI calls; no device, network, or input; no interrupt but its timer |
| Error answers (step 2) | the unscored `f521cfd9…`: 25 answers, equal in both runs | the unscored `50b1a8a1…`, twice in each scenario: each refusal as the monitor's source has it | the unscored `d536b220…` and `2d18988b…`, twice in each scenario: 40 answer lines, equal across runs and images | the probe, twice in each scenario |
| Earlier scored invocations (R-1) | `d236bb61…`: one stopped at the kit's lock check (the container's), one failed by the judge's window, two passed | `r5`'s `2caa948c…`: one failed by the judge's window, two passed | `a8ab59a3…`: one failed by the judge's window, one by a store denied twice, one passed; `2dabc390…`, 4 of 4 PASS; two debug roles, supplementary, 2 of 2 each | — |
| Toolchain in the trial | Fedora 44's `rust` `1.99.1-2.fc44` | Rust `nightly-2026-12-01` | Rust 1.95.0, GCC 13.2.0, CPython 3.12.16, CMake 4.5.1, Ninja 1.13.2 | the tool lock's |
| Two clean builds equal | yes | yes | yes, the release images | the base's pins |
| Active; elapsed (of 72 h active) | 1 h 46 min 6 s; 4 h 9 min 12 s | 2 h 38 min 9 s; 4 h 22 min 6 s | 3 h 02 min 48 s; 4 h 45 min 9 s | — |

#### The purpose-built runtime, the calibration control: `eligible`

The plan's calibration control: a Rust `no_std` runtime written to the
offer, which measures what the offer alone requires. Its file of record
is `be-prot-role.bin` (SHA-256 `19913a35…e9e1`, 24,000 bytes,
`image_size` `0x29000`). Six scored runs of six PASS, each at its first
attempt.

- **Its contract:** it takes the offer as it is, and no patch file
  exists. It is entered at `0x80200000` (`a0` 0, `a1` `0x83e00000`) in
  VS mode with `vsatp` Bare; its own assembly holds its Image header;
  it builds its own Sv39 tables from a 16-page pool (no heap), with its
  VU text at `0x10000000`; it reads the tree by a bounded walk, with its
  `bootargs`. Its SBI calls are Base, DBCN (one whole line a call), the
  management extension, and SRST; no TIME call, and no interrupt taken.
  A panic prints a line, then asks SRST for a system failure.
- **Its eight steps:** boot (smoke), 2 of 2 PASS; SBI, `base=2`,
  `dbcn_write=11` (3 in the smoke scenario), `mgmt=2` (each answered
  `SBI_ERR_DENIED`), `refused=0`, with an unscored test image's 25
  error answers equal in both of its runs; memory by reading, exact;
  the channel and a denial, 4 of 4 PASS, its four digests equal VS
  domain 0's, the store denied with `cause=0x17`, `gpa=0x84000ff8`,
  `htval=0x210003fe`, `htinst=0x3023`, injected `0x7`, and
  `sepc=0x10000000`; restart, by reading alone (not run: a departure);
  proofs, none (the project's own code; a host test of 143 cases and an
  image check of 16); maintenance, six commits, written in the trial.
- **Its earlier scored runs (R-1):** one smoke invocation stopped at
  the kit's check of the tool lock, since the trial's container held a
  tools layer outside the evaluator's list (answered in the container,
  not in the candidate); one run failed by the judge's window (4.7).
- **Its needs:** the smoke wait (4 lines of code added and 1 changed),
  recorded as not the offer's, which R-3 does not name; the judge's
  wait (2 lines of code), the judge's under R-3.
- **Its code in the VS domain:** the runtime, `be-vs-rt`, 1,228 lines
  of Rust (875 code), a link script of 98 (60), 204 lines of
  `global_asm!` (196 code), 9 inline `asm!` sites, and 17 `unsafe`
  blocks; the role, 513 lines (379 code) and 7 `unsafe` blocks. `core`
  and `compiler_builtins` are linked with fat LTO, and not counted. No
  crate from crates.io.
- **Its licences:** the runtime and the role `GPL-3.0-only`; `core`
  `MIT OR Apache-2.0`; `compiler_builtins`
  `MIT AND Apache-2.0 WITH LLVM-exception AND (MIT OR Apache-2.0)`. None
  is left open.
- **Its route:** Fedora 44's `rust`, `cargo`, `rust-std-static`, and
  `rust-src` `1.99.1-2.fc44`, each RPM checked by SHA-256 and `rpm -K`;
  `RUSTC_BOOTSTRAP=1` in the sysroot step alone; two clean builds equal
  at each of five commits. The package's changelog holds 32 entries in
  the year, none naming a CVE.
- **Its time and departures:** 1 h 46 min 6 s active; no restart run,
  and upstream Rust's advisories not read.

#### Hermit: `eligible`

Hermit is a Rust unikernel, as the plan's 3.3 has it: a kernel linked
with one application, and a loader. Its kernel and its application run
at one privilege level, here VS mode under the monitor. Its file of
record is `m20-hermit.bin` (SHA-256 `f3cfbe48…`, 487,264 bytes,
`image_size` `0x7f028`): Hermit's loader (`hermit-loader` 0.5.9) with
the kernel-and-role ELF embedded, built over `hermit@2d4d271d`, whose
kernel is 0.14.0, not yet released. Eight scored runs of eight PASS,
each at its first attempt.

- **Its contract:** the loader is entered at `0x80200000` in VS mode
  with `vsatp` Bare, and places the kernel's ELF at `0x80400000`. The
  kernel enables Sv39 itself and maps RAM one to one, readable,
  writable, and executable, in 1 GiB pages. It reads the tree; the
  three pages come from `bootargs` words, not from the tree. Neither
  ELF holds an FP or vector instruction (2.6). Its SBI calls are DBCN
  `write_byte`, one call for each byte, TIME `set_timer`, the
  management extension, and SRST; no Base call, and no IPI.
- **The denied store:** Hermit has no user mode. The role makes its own
  step into VU mode (`m20_vu_store`): it writes `satp`, `stvec`, `sie`,
  and `sstatus`, then enters VU mode by `sret`. The same store made from
  VS mode ended the run, twice, in unscored runs: as the offer has it,
  a failure, and never a passing row.
- **Its eight steps:** boot (smoke), 4 of 4 PASS, the tick probe
  answered from VS mode, the role waiting 1 s by Hermit's clock; SBI,
  `write_byte` 714, `set_timer` 2, MGMT 2 (each `SBI_ERR_DENIED`),
  `refused=0`, `exits=719`; memory by reading, a bound; the channel and
  a denial, 4 of 4 PASS, the store's cause, address, `htval`, `htinst`,
  and injected fault the purpose-built runtime's, with
  `sepc=0x80410040`; restart, by reading alone (not run); proofs, none
  in its tree; inventory and maintenance, below.
- **Its earlier scored runs (R-1):** one run of an earlier file failed
  by the judge's window (4.7).
- **Its needs:** four patches over `hermit@2d4d271d`, 60 lines added
  and 7 removed in 6 files (lines of the diff, with comments): 0001,
  soft-float; 0002, the Image header at the loader's first byte; 0003,
  the kernel's ELF embedded in the loader's image; 0004, a CPU without
  `status` taken as `okay`. A target spec of 26 lines (Rust ships no
  `riscv64imac` Hermit target), a packing script of 75, and the role's
  step into VU mode: each the offer's. The smoke wait, a fix to the role
  not listed as a need, which R-3 does not name; the judge's wait (16
  lines added, 1 removed), the judge's under R-3.
- **Its code in the VS domain** (whole files, `cfg` parts included: an
  upper bound of the code compiled): all target code, 130 packages,
  1,843 files, 783,104 lines, 5,929 `unsafe` blocks, and 203 assembly
  sites (`asm!`, `global_asm!`, `naked_asm!`); of it the kernel 0.14.0
  14,077 lines and 143 `unsafe` blocks, the loader 956 and 18, and the
  role 524 and 5.
- **Its maintenance:** 97 first-parent commits on `main` in the 90 days
  before the trial (338 in all); releases in the year `v0.13.0` to
  `v0.13.2` and `loader-0.5.9` (`v0.13.1` and `v0.13.2` are not
  ancestors of the pin); 27 authors in the year; no security advisory
  names a Hermit crate.
- **Its licences:** Hermit's own `MIT OR Apache-2.0`; `fdt` `MPL-2.0`;
  `sbi-rt` and `sbi-spec` `MulanPSL-2.0 OR MIT`; `compiler_builtins` as
  above; the role `GPL-3.0-only`. Three packages declare no licence,
  and each is closed by reading: `hermit-builtins` (its repository's
  `README.md`: Apache-2.0 or MIT), `proc_macro` (the toolchain's
  `COPYRIGHT-library.html`: `Apache-2.0 OR MIT`), and `std_float`
  (`portable-simd`'s own licence files). 4.8 holds every package's.
- **Its route, time, and departures:** Rust `nightly-2026-12-01` from
  the Rust project's server, checked by SHA-256 and signature, two
  clean builds equal (M20 takes Fedora's route, a distinct rebuild,
  2.5); 2 h 38 min 9 s
  active; a container's volume label that cut the trial's own
  container off, relabelled and the pair of builds made again; four
  scratch files written outside the trial's directory, removed; and a
  first inventory taken of an earlier build, made again.
- **Three facts for the design:** inside the VS domain nothing
  separates Hermit's kernel from its application; every byte of the
  window is writable through its 1 GiB map; and the plan's 3.3 and 5.3
  expected that Hermit could not make the store from VU mode, which the
  trial shows that it can, by the application's own code.

#### seL4 with Microkit: `eligible`, set aside

The trial ran seL4 17.0.0 with Microkit and rust-sel4's capDL
initialiser, and was accepted with the outcome `eligible`, on three
readings that R-1 to R-3 rule. The responsible human set it aside by
his judgement of its value against its work: it is to be considered
with the supervisor-domain work (his decision of 2026-12-11, 4.1). It
stays in the record as the other trials do. Its file of record is
`role.img` (SHA-256 `4c9adfab…`, 377,744 bytes), with `smoke.img`
(`5d57dc19…`). Four scored runs of four PASS, and two of two in the
smoke scenario.

- **Its contract:** one file, Microkit's loader image, with an Image
  header. The loader and the kernel run in VS mode; the initialiser,
  Microkit's monitor, and the role's two Microkit programs (`prot` and
  `serve`) in VU mode. Its SBI calls: Base (once, by the loader), TIME,
  DBCN `write_byte` one call for each byte, the management extension,
  and SRST. It reads no tree at run time, and no ELF holds an FP
  instruction.
- **Its eight steps:** boot (smoke), 2 of 2 PASS, after its kernel's
  1 s wait; SBI, `write_byte` 728, MGMT 2 (each `SBI_ERR_DENIED`),
  `refused=0`; memory by reading, exact; the channel and a denial, 4 of
  4 PASS, seL4 sending the fault to `prot`, which restarts `serve`
  after the store; restart, by reading alone (not run); proofs, none of
  seL4's applies to this configuration (a new platform, 8 options other
  than `RISCV64_MCS_verified`'s, and kernel code changed).
- **Its earlier scored runs (R-1):** one run failed by the judge's
  window (finding A, answered by J1); one failed when one store was
  denied twice under the kernel's MCS scheduler (finding B, answered by
  R1).
- **Its needs:** S1 to S3 over seL4 (a platform, `mvp-vs`; the offer's
  SBI calls in place of the legacy ones; three system calls, among them
  `MvpShutdown`, which holds the smoke wait) and M1 to M4 over Microkit
  (a board, `mvp_vs`; the soft-float build; the Image header; remapped
  paths): 271 lines added and 2 removed in 12 files, each the offer's.
  R1, `serve` yielding before its denied store, 12 lines (1 of code),
  the role's own. J1, a fourth system call and the role's call to it,
  the judge's.
- **Its code in the VS domain:** 509 files, 128,948 lines (84,444 of
  code): seL4's kernel 27,819 (19,482); Microkit's loader, monitor, and
  library 3,544; `libsel4`'s headers 9,455; the capDL initialiser
  87,306 (56,156), with 1,243 `unsafe` blocks; the role, the smoke
  image, and the base's HMAC 824. The prebuilt `core`, `alloc`, and
  `compiler_builtins` are not counted.
- **Its maintenance:** 120 commits on seL4's `master` in the 90 days,
  24 on Microkit's, 70 on rust-sel4's; three seL4 releases in the year
  (to 17.0.0, the pin, 40 commits before `master`'s head).
- **Its licences:** the kernel `GPL-2.0-only`; `libsel4`, Microkit, and
  most rust-sel4 crates `BSD-2-Clause`; crates.io crates under `MIT`,
  `Apache-2.0`, `Zlib`, or `0BSD`; `serve` `GPL-3.0-only`, since it
  links the base's HMAC. Stop 8, on the trial's inventory: the two
  `Cargo.toml` files with no `license` field (Microkit's tool and
  initialiser) have a `BSD-2-Clause` header in each file; the parts
  with no licence line are generated headers and GCC's freestanding
  headers, under the GCC Runtime Library Exception; and the kernel and
  `serve` are separate programs packed in one file, linked with nothing
  of each other's, so a distribution offers each one's source. No
  question is left open.
- **Its route, time, and departures:** Rust 1.95.0, a cross GCC 13.2.0
  and binutils 2.42, CPython 3.12.16 with 37 packages from PyPI, CMake,
  and Ninja, each checked, and builds without the network; not put to
  the responsible human, since he set seL4 aside first (4.1); 3 h 02 min
  48 s active; no restart run, and upstream's tests and the advisory
  databases not read.
- **Its facts for the design:** finding B is the candidate's; seL4
  writes no `scounteren`, so the role's Microkit programs cannot read
  `time`; every wait is a system call of the trial's own.

#### The Linux control: measured, never eligible

"Minimal Linux, the control, is measured, and is never eligible" (the
plan's 5.3). The control is the plain guest: Linux `v7.2`, 2,495,396
bytes at the base (`image_size` `0x296ca0`), laid out once for both VS
domains. As a second file it would fit neither 1,048,576 nor 1,695,744
bytes. Two invocations in each scenario, each run PASS; its times
and memory are in the table above (its smoke entry 5.3 to 8.2 ms).

- **SBI**, in its runs, not the unscored step-2 probe's: the role's,
  Base 14, DBCN writes 94, DBCN reads 15 or 16 and MGMT twice, each
  answered `SBI_ERR_DENIED`; the smoke run's, Base 14, writes 98, reads
  43 or 44, each answered `SBI_ERR_DENIED`, SRST once, and no
  management call.
- **Code:** Linux's 541 C files (497,884 lines) and 24 assembly files;
  the init, the module, nolibc, BusyBox, musl, and 24 members of the GCC
  runtime.
- **A finding for the licence manifest:** it has no row for the GCC
  runtime's members (`crtbeginS.o`, `crtendS.o`, and 22 of `libgcc.a`)
  that BusyBox's static link carries, which GCC licenses under its
  runtime library exception. The MVP README's open item 198 owes the
  rows, in a range of their own (4.9).
- **Maintenance:** 23,008 commits on `master` in the 90 days; releases
  `v6.19` to `v7.3` in the year.
- **Its departures:** memory at steady state, a restart run, and
  security fixes not measured; the GCC runtime's members not counted;
  the host's load recorded around each pair of runs.

#### R-4: the slow terminate

In one seL4 run, VS domain 0's request to terminate VS domain 1 took
2.217 s of hart 0's service; in the 37 other runs of the four trials
that reached that call, it took 27.9 to 72.6 ms. The run passed. Hart 0
woke 271 times against 270, and was idle 7.003 s against 6.971 to
7.001 s. The same host then carried another emulated system, which was
waiting for its file system to remove three snapshots. The cause is not
established, and nothing of it bears on the candidate. M20-3's build
records the host's `/proc/pressure/io` before and after each run (4.7).

### 2.5 The toolchain

The plan's Q9 default is Fedora 44's `rust`, `rust-src`, and `cargo`,
"pinned by version in the tool lock and in the evaluator's closure; the
crates vendored, and checked by digest; `core` and `compiler_builtins`
built from `rust-src` for the bare-metal target, with
`RUSTC_BOOTSTRAP=1` confined to that one step, and paths remapped".
Fedora's `1.99.1-2.fc44` does not build Hermit: its kernel stops with
31 errors, at features that are stable from 1.100.0. Fedora 44's
updates hold `1.100.0-1.fc44`, and that route builds it:

- **What was shown:** `rust`, `cargo`, `rust-std-static`, and `rust-src`
  `1.100.0-1.fc44`, with Fedora 44's `llvm` `22.1.8-4.fc44`, build
  Hermit's file of record end to end. Two clean builds in separate
  roots, each without the network, gave equal outputs: 556,976 bytes,
  SHA-256 `e4adeb33…`, `image_size` `0x90028`; not the trial's bytes
  (another compiler and library). One unscored invocation of that file,
  the role's, passed its two runs, with the counts of the trial's scored
  runs; Hermit's scored results stay those of the trial's file (2.4).
  Each package was fetched over `https` by its repository's SHA-256 and
  checked by `rpm -K` and `rpm -V`.
- **Its seven departures from the default:** the version, from the
  updates repository, with `rust-std-static` beside the three;
  `RUSTC_BOOTSTRAP=1` in two steps, the sysroot step and the whole role
  step with its nested kernel build (each fails without it); `alloc`,
  `std`, and `panic_abort` built from `rust-src` beside `core` and
  `compiler_builtins`; the sysroot built with `-Cembed-bitcode=yes`,
  which the loader's LTO needs; `llvm` added, with `lld` behind a
  `rust-lld` shim and a `rustup` shim; the sysroot copied from cargo
  1.100.0's directory of library files; the fetch in an image build
  step, and every build without the network.
- **A fix kept as a tool:** Fedora's `rust-src` lists, in each vendored
  package's checksums, a `Cargo.toml.orig` that it does not ship. At
  1.100.0 the route takes none of those packages, so the fix ran on
  nothing; a later package may need it.
- **The purpose-built runtime** was built in its trial with
  `1.99.1-2.fc44`. That it builds with `1.100.0-1.fc44`, two clean
  builds equal, is a fact for M20-3 to show. The tool lock holds no
  Rust role today (4.8).

### 2.6 What the emulator shows, and what no run can show

The gates' emulator is QEMU 10.2.2 at its pin, and every trial's runs
ran on it.

- **Time:** the emulator counts `time` at 10 MHz, while the trees
  declare 24 MHz. A wait by the tree's timebase is 2.4 times as long in
  the emulator's time: Hermit's 1 s wait is 2.4 s, and each 100 ms wait
  240 ms. Each hart is a host thread, so every time here follows the
  host's load (R-4).
- **FP:** the monitor holds the HS-level `sstatus.FS` at 0 whenever a
  VS domain runs, and checks it before every entry. Hermit's start-up
  writes `sstatus.FS` = 1 (Initial), and each task switch writes 2
  (Clean); with V=1 these writes reach `vsstatus`. The HS-level field
  stays 0, so an FP instruction in VS mode still raises an
  illegal-instruction exception, which the firmware sends to the VS
  domain's own trap handler. The write enables no FP instruction, and
  neither runtime's file holds one (Q4's reading; section 8).
- **Memory:** by reading (R-2). The adapter gives no run-time figure of
  a VS domain's memory; R-2 owes one at M20-3's build: the pages
  differing from the placed baseline, a lower bound (4.7).
- **The judge's window:** M2-A.1's rule admits VS domain 1's PONG at
  `spv=0` only until hart 0's answer to a management call, while the
  hart waits in HS mode until its next own tick, up to `0x40000` ticks
  (about 26 ms) later. Latent since M2, since Linux's management calls
  come late; each trial's role waited 100 ms; 4.7 fixes the rule.
- **No run here shows** a hart's FP unit, another implementation's
  timing, caches, or TLB, a reordering that RVWMO allows and the host
  does not make, or the board.

## 3. The requirements, and where each is met

Each of the plan's requirements is met by each workstream; none is
named as one that the design cannot meet. Where a cell says "as
Hermit's", the purpose-built runtime meets the requirement by the same
section and the same rule.

| Requirement | Hermit | The purpose-built runtime (`be-vs-rt`) |
| --- | --- | --- |
| M20-R1, one VS domain, beside Linux | 4.4 and 4.5: `anchor-hermit`'s VS domain 1 on its own hart, the plain guest unchanged in VS domain 0, under static ownership; the boot barrier, the rings, and the console as today (4.3) | As Hermit's, in `anchor-vsrt` |
| M20-R2, a scenario of its own | 4.5: `anchor-hermit`, plain only; its policy, sealed configuration, grants, pages, maps, and profiles `anchor`'s, by the checks that 4.5 names; the identities that differ listed; `anchor` and the model's instances unchanged | As Hermit's, in `anchor-vsrt` |
| M20-R3, the offer | 4.3: the second kernel file, with the Image header on its own file (patch 0002) and its own place in the boot image, `mvp-layout.h` unchanged; 4.4: soft-float (patch 0001), the image check's rule against any FP or vector instruction and its naming of the start-up's `sstatus.FS` writes (Q4's reading), no SBI call beyond the offer, the VS timer alone, no device | 4.3, as Hermit's, with its own Image header in its own assembly; 4.4: soft-float, the same rule, no SBI TIME call |
| M20-R4, its denials | 4.4: from VU mode, by the role's own step; leaf A unchanged; a store from VS mode ends the run (a negative, 4.7); the limit's words (5.5) | 4.4: from VU mode, by its own page tables; leaf A unchanged; the same negative |
| M20-R5, the protocol | 4.4: the protected VS domain's whole part, over the scenario's pages; 4.7: VS domain 0's lines as in `anchor` | As Hermit's |
| M20-R6, its image | 4.2: Fedora 44's `1.100.0-1.fc44` route, pinned in the tool lock (4.8); 7.4: `runtime-repro`, two clean builds without the network, byte for byte | 4.2, the same toolchain, which M20-3 shows; 7.4, as Hermit's |
| M20-R7, its code | 4.2, 4.8, 4.9: each build's inventory (host, unused, linked, generated); every package listed with its licence, by the manifest's tool; its `unsafe` blocks and its assembly listed by component; the patches and the role written and reviewed with AI tools that can be named | 4.2, 4.8, 4.9: two crates, with `core` and `compiler_builtins`; written afresh at M20-3 (the plan's rule 6), with AI tools that can be named |
| M20-R8, the checks | 4.7: expectations of its own, as strict as a Linux VS domain's, each digest computed by the checker; the image check of the header and the placement; the generator, the reference, and the log's checker; the five negative cases (the runtime's two by a `bootargs` word, the boot's three) | As Hermit's |
| M20-R9, every other image unchanged | 4.3 and 6.2: the shared part changes no other image's bytes, `anchor`'s, its CHERI rows, and its board record among them | As Hermit's |
| M20-R10, the claim | 5.5: at its own result, on a page of its own, `mvp/docs/claim-runtime-hermit.md` | 5.5: `mvp/docs/claim-runtime-vsrt.md` |

## 4. The decisions, item by item

Each subsection takes one of the plan's fourteen items (its section 7),
in order, with its decision and its reason. Where the two workstreams
differ, the decision is given under **Shared** (the part that both
use, written once), **Hermit**, and **The purpose-built runtime**.
Every statement about the tree is of the plan's base, `1f80b32e`, read
with M18-3's changes (2.1), and is checked again at each move of the
build's base (4.9). Items 9 and 14 are given here in short, and in
full in sections 6 and 7.

### 4.1 The choice (item 1)

**The decision.** Hermit and the purpose-built runtime, as two
workstreams, each with its own result. seL4 with Microkit is set
aside, and its trial stays in the record (2.4).

**The rule, applied.** The plan's 5.3, to the record of section 2.4:

- **Eligible:** all three trials. Each passed steps 1 to 4 with the
  file of record, under the common adapter, with no diagnostic
  accommodation, within M20-R3 to M20-R5 (R-1 names the runs that
  count; R-3 gives the judge's needs to the judge). Each changed the
  candidate alone. Each file fits the 1 MiB that the plain guest at its
  budget of 3 MiB leaves (2.1; 4.3). No licence question is left
  open (stop 8): for Hermit, the three packages without a licence field
  were closed by reading; for seL4, by its trial's inventory (2.4). Each
  had an offline route, two builds equal, outside the tool lock (the
  plan's Q9). Two routes were put to the responsible human before his
  choice: Hermit's on Fedora 44's Rust 1.100.0 (2.5), and the
  purpose-built runtime's on Q9's default; his decision takes 1.100.0
  for both. seL4's was not put, since he set it aside first: its
  eligibility is the trial's, and no part of its toolchain is approved.
- **First preference, maintenance:** Hermit (97 first-parent commits
  in the 90 days; releases in the year) and seL4 with Microkit (120,
  24, and 70 commits in its three repositories; three releases) are
  maintained; the purpose-built runtime was written in its trial (six
  commits, no release). So Hermit and seL4 come before it.
- **Second preference, the changes:** Hermit's are 161 lines added
  (its four patches, 60 added and 7 removed in 6 files; a target spec
  of 26; a packing script of 75). seL4's are 283 (271 added and 2
  removed in 12 files, with a new platform and a new board; and 12 of
  its role's own need). Lines added to the diff, as the record counts
  them: comments and blank lines in, removals out.
- **What the rule gives:** Hermit. One count could have reversed it:
  Hermit's role makes its own step into VU mode, which the offer asks
  of the candidate. It is 73 lines, so counted as a change Hermit's are
  234 against seL4's 283 (reversed only above 122). The later
  preferences were not needed.

**His decisions since the plan** (all of 2026-12-11; the plan's
packet records each):

- seL4 with Microkit is set aside, by his judgement of its value
  against its work under the plan's 5.3: it is to be considered with
  the supervisor-domain work. Its trial stays in M20's record.
- The supervisor-domain question, and a partition of the board under
  KVM on bare metal, come back at MVP 2.0's revisit, after M12's tasks.
  Neither is planned in M20.
- `m20: hermit and rust in parallel workstreams`: both go on, each
  built with Fedora 44's Rust 1.100.0 (Hermit with its `llvm` too, the
  route of 2.5).
- `m20: two releases`: each workstream ships as its own minor release
  when it is ready, the releases numbered in the order of release
  (S3-F's Q70); section 8 names this exception (item 5).

**The purpose-built runtime, by name.** It is taken by his decision
beside the rule's result, and not by the rule. The rule takes a
purpose-built runtime only where no existing candidate is eligible, or
where the design shows, by steps 3, 6, and 8 side by side, that each
eligible one imposes the excess complexity that the sidebar names, which
is his judgement on that record. Neither is the case here: every trial
is eligible, and his decision keeps Hermit, the rule's result, beside
it. Section 8 names this departure. It is, in the sidebar's words,
"acceptable only as a bounded interface probe", and this page and its
claim say so (5.5). What maintaining it costs, from its record:

- **Boot:** its own entry in assembly; it takes the offer's reset
  state, and zeroes its own memory, page tables, and stacks.
- **Traps:** its own vector and trap stack; a trap taken in VS mode
  prints one line and ends the run.
- **Memory:** its own Sv39 tables, in a pool of 16 pages; no allocator.
- **Timers:** Sstc's timer, armed for each wait and disarmed after.
- **Interrupts:** none taken; the timer's enable is set only inside a
  wait.
- **Panic:** one line, then SRST's system failure.
- **Update:** every line is the project's own; each move of the Rust
  toolchain rebuilds it, and its checks run again. No upstream fixes
  reach it.
- **Debugging:** its console lines alone; no debug interface.

Steps 3, 6, and 8 side by side, from section 2.4:

| Step | Measure | Hermit | The purpose-built runtime |
| --- | --- | --- | --- |
| 3 | File; loaded | 487,264 bytes; `0x7f028` (with Fedora's 1.100.0: 556,976; `0x90028`) | 24,000 bytes; `0x29000` |
| 3 | Time to the first line | 41.5 to 69.2 ms | 4.8 to 7.1 ms |
| 3 | Writable memory (R-2) | at most the window, through its 1 GiB map: a bound | 143,360 bytes of its span, and the response page; mapped writable in VS mode, the window but 24,576 bytes: exact |
| 6 | Changes to the candidate | 161 lines added, 7 removed; the role's own step into VU mode | written whole, in the trial |
| 6 | Code in the VS domain | 130 packages; at most 783,104 lines; 5,929 `unsafe` blocks; 203 assembly sites | 1,131 code lines (Rust, assembly, link script); the role 379; 24 `unsafe` blocks; 9 assembly sites |
| 8 | Maintenance | 97 commits in the 90 days; releases `v0.13.0` to `v0.13.2` and `loader-0.5.9`; 27 authors | six commits, in the trial; no release |

**The rulings on the record**, which this page uses as section
2.4 does: R-1, the scored runs that count are those of the file of
record; R-2, resident and writable memory by reading, a bound where a
figure is not exact; R-3, a wait that the judge needs is the judge's
need, not the candidate's; R-4, seL4's one slow terminate is recorded,
its cause not established. Section 8 names each as a reading.

### 4.2 The runtime's image (item 2)

**Shared.** The format is the one that the offer reads: one flat file
with the RISC-V Image header, whose `text_offset` and `image_size` the
monitor and the checkers read. The toolchain is Fedora 44's `rust`,
`cargo`, `rust-std-static`, and `rust-src` `1.100.0-1.fc44`, in the
tool lock and the evaluator's closure (4.8). Each runtime's file is
built twice, in two roots, without the network, and the two files are
equal byte for byte (M20-R6), by one target of the build (7.4). Paths
are remapped, and the time stamps are fixed. Each file's size is
measured at M20-3, and bounded by the kernel file's maximum and by the
room in the boot image (4.3).

**Hermit.**

- **The sources and their locks:** Hermit's kernel repository, which
  also holds the loader, pinned at the trial's commit
  `2d4d271db7eb1785efae6ee656f0c947ebf29916`; and the crates that five
  locks name: the repository's `Cargo.lock`, `loader/Cargo.lock`, and
  `crates/hermit-builtins/Cargo.lock` at the pin, which are Hermit's;
  the `library/Cargo.lock` of Fedora's `rust-src`, which is the
  toolchain's; and the role's `Cargo.lock`, the project's own, made once
  offline against the cache, so that each version in it is one that
  Hermit's locks pin, and committed with the role (the trial's held
  eight packages). Each crate from crates.io is identified by its lock's
  checksum, the SHA-256 of its archive; each git source by its locked
  commit. Fedora's `rust-src`, whose library the sysroot and role steps
  build, is the closure's package, pinned by its SHA-256 (4.8). The
  trial vendored 553 packages for its locks, 548 crates from crates.io
  and four git sources: that is the trial's total, not the final set,
  which M20-3H records from its own locks and build (4.8).
- **The cache**, one mechanism in the shape of the Linux mirror: the
  fetch tool, run once on the host with the network (the target
  `hermit-fetch`), fills a cache with the repository and the git
  sources, each checked against its pinned commit and its tree, as
  `mvp/firmware/` checks OpenSBI's source, and each crate's archive,
  checked against its lock's checksum. A committed list,
  `mvp/runtime/hermit/cache.sha256`, names each git source by its
  commit and tree, and each archive by its SHA-256: a git repository's
  own files are the bytes of one fetch, which another fetch at the same
  commits may write otherwise. The caller's setting `MVP_HERMIT_CACHE`,
  an absolute path, names the cache (by default the build directory's
  `hermit-cache`), as `MVP_RPM_CACHE` and `MVP_SRC_CACHE` name theirs.
  Every build root reads the cache read-only, checks each git source's
  commit, tree, and clean state, and each archive's digest, against the
  list before use, and makes its own copy: a missing, extra, or changed
  source or archive is refused, by its name. Every step after the fetch
  is offline. Nothing of Hermit's is committed but the list and the
  project's own files below.
- **The cache in each build root:** the host's builds and
  `runtime-repro`'s second root take `MVP_HERMIT_CACHE`; `evaluate.sh`
  mounts the host's cache read-only, named by its own setting
  `MVP_HERMIT_MIRROR` (from the environment alone, as
  `MVP_LINUX_MIRROR` is), refuses a missing one, and passes
  `MVP_HERMIT_CACHE` at the mount, as it passes `LINUX_GIT`; the CHERI
  check gives the host's cache to its plain build and to its
  reference's clean clone, as it gives `LINUX_GIT` today, the latter
  only where the reference's tree holds Hermit's range, since an older
  tree's Make refuses a setting that it does not know. The setting
  crosses the wrapper and Make by the existing checks: `mvp/mvp`'s
  caller and evaluator lists and `make-control.py`'s caller variables,
  as an absolute path, with self-test cases for a relative path, a
  missing cache, and a changed file. No ledger row pins `evaluate.sh`,
  `cheri-check.sh`, `mvp/mvp`, or `make-control.py`.
- **The project's own files** (the plan's Q10), under
  `mvp/runtime/hermit/`: the four patches over the pin, under Hermit's
  `MIT OR Apache-2.0`: 0001, soft-float; 0002, the Image header at the
  loader's first byte; 0003, the kernel's ELF embedded in the loader's
  image; 0004, a CPU without `status` taken as `okay`. A target spec
  (Rust ships no Hermit target for `riscv64imac`). A packing script,
  which lays the loader and the header into one file. The role crate,
  `GPL-3.0-only` (the plan's Q8), which holds the protected VS domain's
  part and its step into VU mode (4.4). These are written afresh.
- **The steps:** a sysroot step builds `core`, `alloc`, and
  `compiler_builtins` from `rust-src` for the bare-metal target, for the
  loader; the role step builds the role, with `std` and `panic_abort`
  from `rust-src` for its target, and with Hermit's kernel and its
  `hermit-builtins` nested in it; the loader is built against the
  sysroot; the packing script makes the file. `RUSTC_BOOTSTRAP=1` is set
  in two steps, the sysroot step and the role step, as section 2.5
  shows; the loader's step runs without it.
- **Three build tools of the workstream's own**, each with a
  self-test, as the route of 2.5 needed: a `rust-lld` that runs
  `ld.lld`; a `rustup` that accepts `target add` for a target whose
  library is in the sysroot; and a checksum tool for packages of
  Fedora's `rust-src` alone, whose checksum lists name files that they
  do not ship (a `Cargo.toml.orig` in each): in a copy of such a
  package it removes the entries of the files that the copy does not
  hold, and keeps every other entry and the package's checksum, so that
  cargo still checks every file that remains. At 1.100.0 the route took
  no package from Fedora's `rust-src`, and the tool changed nothing.
- **The seven departures from the plan's Q9 default** are the route's,
  as section 2.5 lists them. Section 8 names them for the sign-off.
- **Its size:** at 1.100.0, 556,976 bytes, `image_size` `0x90028`,
  against the trial's 487,264 and `0x7f028`. The role is 73,136 bytes
  larger than the trial's, a difference not yet analysed: M20-3 reads
  it before its limit is set.

**The purpose-built runtime.**

- **Two crates**, as the plan's 3.3 has it: the runtime,
  `be-vs-rt`, which holds the entry, traps, page tables, timer, and
  console; and the role, `be-prot-role`, which holds the protected VS
  domain's part. Both `GPL-3.0-only` (the plan's Q8). This page calls
  the runtime the purpose-built runtime, and `be-vs-rt` where it needs
  its name.
- **The steps:** a sysroot step builds `core` and `compiler_builtins`
  from `rust-src` for the bare-metal target, with `RUSTC_BOOTSTRAP=1`
  in that step alone; the two crates build with the stable compiler,
  with no crate from crates.io; a link script of the project's own
  places the image at the window's start plus `text_offset`.
- **Its size:** the trial's file, built with Fedora's 1.99.1, is
  24,000 bytes, `image_size` `0x29000`. Its build with 1.100.0 is a
  fact that M20-3 shows, not one that the bake-off showed.

**Where the files live.** The sources are in `mvp/runtime/hermit/` and
`mvp/runtime/vsrt/`, and their rules in `mvp/runtime.mk`, which
`mvp/Makefile` includes after the line that includes `mvp/tools.mk`.
The shared part changes `mvp/Makefile` anyway (its scenarios join the
scenario lists), so the include moves no further input of the proofs'
records; the rule that `mvp/tools.mk` holds one include directive stays
as it is; and the names that `mvp/runtime.mk` sets join those that the
caller's environment may not set.

**Each Rust step's environment.** Every `cargo` and `rustc` run, the
nested ones and `runtime-repro`'s second root among them, starts from
`env -i` with the recipe's names alone: `PATH` (the lock's tools and the
workstream's shims), a private `CARGO_HOME` whose configuration the
recipe writes (offline; the vendored source; the shims, the target spec,
and the linker), `SOURCE_DATE_EPOCH`, and `TZ=UTC`, as the builds of 2.5
ran. A self-test sets `RUSTFLAGS`, `RUSTC_WRAPPER`, other `CARGO_`
names, and `RUSTC_BOOTSTRAP` outside Hermit's two steps in the caller's
environment, and shows a record build unchanged.

### 4.3 The boot image and the payload (item 3; Shared)

**The decision.** The boot image holds a second kernel file, for VS
domain 1, under a define of the scenarios that have two kernel files,
`BE_MVP_DOMAIN_KERNELS`. Every other image is unchanged, byte for byte.

**The second kernel file.**

- **Its place:** at the first kernel file's end, rounded up to 4 KiB;
  the device trees follow the last kernel file. The payload's record
  gains three fields for it (its offset, its bytes, and its header's
  `image_size`), so that the payload's record is 88 bytes in these
  scenarios and 64 in every other.
- **Its check:** its own Image header, checked as the first file's is,
  and its own bound. The payload check's line,
  `BE_MVP:04 PAYLOAD_CHECKED`, is printed once for each VS domain.
- **Its bound:** `BE_MVP_PAYLOAD_KERNEL1_FILE_MAX`, in the payload's
  own files and equal to `BE_MVP_KERNEL_FILE_MAX`; and the boot image's
  bound, `BE_MVP_BOOT_IMAGE_MAX`: 1 MiB beside the plain guest at its
  budget; with the plain Image itself, `0x19e000` at the base and
  `0x19a000` with M18-3's guest (the plan's stop 15). The layout's
  header does not change.

**The guard.** The monitor's files change only under
`BE_MVP_DOMAIN_KERNELS`. Without it, each file's tokens are as they are
at the base, and every flat and boot image of every other scenario is
compared byte for byte with the base's (M20-R9; 6.3). In the
bake-off, the common adapter's form of this change left 236 flat and
boot images equal to the base's.

**The link script.** The scenarios with two kernel files link their
boot images by a second link script of the project's own, committed
beside the first. The shared script is unchanged: edited, it put
undefined symbols into Clang's boot images of other scenarios.

**The monitor's files that change** (6.1 has each change): the payload
check (`mvp/src/mvp-payload.c` and its header), the payload's place in
the boot image (`mvp/src/mvp-guest-payload.S`), and the copy of each VS
domain's kernel file at boot (`mvp/src/mvp-runtime.c`). `BE_MVP:06` and
the measurement's records do not change (4.6).

**M18's pristine copy.** M20's scenarios have no restartable VS domain
(the plan's Q7), so no pristine copy is made. A static assertion
refuses `BE_MVP_DOMAIN_KERNELS` beside `BE_MVP_RESTART`,
`BE_MVP_REMAP`, or the I/O service's define.

**Which workstream lands it.** The shared part, M20-3S, is written
first, and lands at the start of whichever workstream's range lands
first (7.2).

### 4.4 The runtime's program (item 4)

**Shared.** Both runtimes take the same part, the protected VS domain's
in `anchor` (the plan's Q3): they read the secret page once, answer each
request with HMAC-SHA-256 over the request page into the response page,
make the two management calls that the protected part makes and print
their refusals, make the denied store from VU mode, and are paused and
terminated by the host. Their lines are those that `anchor`'s protected
program prints, from its first `MVPINIT` line to its last, so that the
checker's expectations of the part are `anchor`'s (4.7). VS domain 0's
program does not change (M20-R5). Neither role waits before its
management calls: the judge's window is fixed instead (4.7), and the
waits that the trials needed for the judge (R-3) are dropped.

**Hermit.**

- **Entry:** the loader, in VS mode with `vsatp` Bare, takes the hart in
  `a0` and the device tree's address in `a1`, finds the kernel's ELF in
  its own image, and enters it. The kernel enables Sv39 itself, and maps
  RAM one to one in 1 GiB pages, read, write, and execute.
- **The device tree:** the memory node, `/cpus`'s
  `timebase-frequency`, each CPU's `reg` (`status` optional, by patch
  0004), and `/chosen`'s `bootargs`, whose words after `--` reach the
  role as its arguments. The pages are not in the tree: the role takes
  their addresses from its arguments, and reaches them through the
  1 GiB map.
- **Traps:** the kernel's own; an exception in the kernel shuts the VS
  domain down by SRST. Interrupts: the timer's alone under the offer;
  the kernel's write of the external interrupt's enable has no effect,
  since `hideleg` delegates the VS timer alone.
- **The step into VU mode:** Hermit has no user mode. The role makes
  the denied store itself, in the role crate, with Hermit unchanged for
  it: with `vsatp` Bare and a vector of its own, it takes the hart into
  VU mode for the one store, takes the injected access fault, and
  returns to Hermit's state. Under Bare the store's address is the GPA
  itself, `0x84000ff8`. This is the offer's step, made by the
  application's own code.
- **Calls:** DBCN `write_byte` for each byte of a line; SBI TIME for
  its timer; SRST for its end; M2's management extension. No other.
- **FP state (the plan's Q4):** patch 0001 builds the kernel and the
  role soft-float, and the image check finds no FP or vector
  instruction and no FP or vector CSR access (4.7). The kernel's
  start-up writes `sstatus.FS` = 1 (Initial), and each task switch
  writes 2 (Clean); at V=1 these reach `vsstatus`. The monitor holds
  the HS-level field at 0 (Off) and checks it before every entry, so no
  FP instruction can run. Section 8 names this reading of Q4.
- **Its ends:** the host's termination; a panic, which prints Hermit's
  panic line and shuts the VS domain down by SRST.

**The purpose-built runtime.**

- **Entry:** its own, in assembly: it takes the offer's reset state,
  writes `sie` 0, `sscratch` 0, and `stvec`, zeroes its BSS, stacks,
  and page-table pool, and sets its stack. It relies on nothing that
  the window held.
- **The device tree:** a bounded walk of at most 2 MiB: the memory
  node, `/cpus`'s `timebase-frequency` and each CPU's `mmu-type` and
  ISA extensions, and `/chosen`'s `bootargs`, whose words after `--` it
  parses by `mvp-guest-id.h`'s rules for the protected role.
- **Memory:** its own Sv39 tables in a pool of 16 pages of its image:
  the window, its image's text read and execute, the rest of the window
  read and write; the three pages at their addresses (request read,
  response read and write, secret read); its VU text page at
  `0x10000000` (U, execute), and the denied store's target page at
  `0x20000000`, the request page's GPA mapped U, read, and write, so
  that G-stage alone refuses the store at `0x20000ff8`.
- **Traps:** its own vector and trap stack. A trap taken in VS mode
  prints `MVPRT TRAP` with its cause and ends the run by SRST's system
  failure. Interrupts: none taken; the timer's enable is set only
  inside a wait, to end its `wfi`.
- **The step into VU mode:** the runtime's own, for the role's one
  denied store; the injected fault returns to the runtime.
- **Calls:** DBCN `write`, one whole line for each call; Sstc's timer,
  with no SBI TIME call; SRST; M2's management extension. A probe of
  DBCN or SRST that answers 0 stops it at boot.
- **FP state:** none: the crates are built soft-float for
  `riscv64imac`, and the image check shows it (4.7).
- **Its ends:** the host's termination; a panic, which prints
  `MVPRT PANIC` with its file and line, then SRST's system failure.

### 4.5 The scenario (item 5; Shared)

**The decision.** One scenario for each workstream, `anchor-hermit`
and `anchor-vsrt`, each plain only. Each is `anchor` but for its name,
its purpose, its variants, and VS domain 1's kernel file, which is its
runtime's. Its policy is `anchor`'s, byte for byte.

- **The files that name the runtime's image:** the scenario file's
  `/domains/1/kernel`, and the build's rows that make each runtime's
  file (4.2) and each scenario's boot image (4.3).
- **The checks that pin it to `anchor`**, run by `check`, each reading
  both sides with the existing readers and refusing any difference that
  it does not list, never taking two PASS lines for equality: the
  scenario file, but for the four keys; the sealed manifest that
  `policy-check.py`'s `manifest()` reads (`domains`, `objects`, `pages`,
  `channels`), with no difference; the authority report that it writes
  (grants, policy, subjects, objects, flows, configuration facts), but
  for its `scenario` and the identities below; each partition descriptor
  against `anchor`'s image's, but for its `scenario` and `image`; and
  each expected PMP table, but for the descriptor identity that it
  names. So the sealed configuration, the grants, the pages, the maps,
  and the physical access profiles are `anchor`'s (M20-R2).
- **The identities**, each against `anchor`'s:

| Identity | Against `anchor`'s | Why |
| --- | --- | --- |
| The scenario file's SHA-256, the log header's scenario digest | Differs | The file differs in the four keys |
| The manifest identity | Differs | It hashes the scenario's VS domains, VS domain 1's kernel among them |
| The policy and labeling identities | Equal | The policy and the labeling are `anchor`'s |
| The configuration identity | Differs | It hashes the three above. The scenario's `measurement` field names it among the protected VS domain's inputs, as `anchor`'s has since M2 (the plan's 3.4); since M9 the log records it as an informational record of stream 1, which extends no register, and in the header |
| The core identity, and `r1` | Equal | Over the inventory and the proposal alone (the extents, the bindings, each authority's GPA and rights), which hold no name and no kernel; `r1` extends it and the console grants |
| The partition descriptor's identity | Differs | The descriptor names the scenario and the image; its extents, profiles, shared rows, lifecycle, calls, and interrupts are `anchor`'s |
| `r0`, the monitor's self-report | Differs | The monitor's code under the define (4.3), and its constants: the scenario's digests and the expected launch registers |
| `r2`, VS domain 0's launch register | Equal | Linux's Image and `anchor`'s G0 tree, as placed |
| `r3`, VS domain 1's launch register, and its expected value | Differs | The runtime's file; its tree and the secret page are `anchor`'s |

- **The names:** no tool, Make rule, or file pattern matches a scenario
  by a prefix of `anchor`. The shared part extends each list of
  scenarios by its whole names (6.1). No policy negative of `anchor` is
  named `hermit` or `vsrt`, and the inventory keeps it so.
- **The device trees:** the positive rows take `anchor`'s pinned trees,
  `mvp-guest-g0-anchor.dtb` and `mvp-guest-g1-anchor.dtb`, as the
  bake-off's scored scenario did. Each runtime reads VS domain 1's tree
  as it is, and its role takes its arguments from the words after `--`
  in `bootargs`, as both trials' roles did. Each runtime's two negatives
  (4.7) take trees of their own, made for the scenario by its rows in
  `mvp/runtime.mk`: `anchor`'s G1 tree with one word more after `--`,
  rendered by `gen-dts.py`, which checks that the tree differs from
  `anchor`'s in that word alone, and compiled by the pinned tree's
  `dtc`, as the guest's trees are. They are outside the guest's list of
  trees, so no guest file, pin, or guest check changes, and the CHERI
  flavour's list stays as it is.
- `anchor` and the model's instances do not change.
- **The smoke scenario** that the bake-off used is not carried into the
  build. The rows that the smoke scenario served run on the project's
  stub, in a test scenario (4.7). Each trial's role waited before its
  smoke run's shutdown, as the bake-off's smoke rule asked (2.3): a
  need of that rule, not of the offer, so neither role makes it.

### 4.6 The measurement (item 6; Shared)

**The decision.** Each VS domain's kernel record is tied to its own
file, on both paths: the boot's, which measures the file as placed,
and the reference's, which computes the record from the build's
inputs. The launch registers, the secret page's gate, and the
reference are as in `anchor`, with no new record and no new field. The
log's format does not change: the profile admits a range whose
`source` names a kernel Image, and each runtime's file is one, so no
new version of the profile is needed.

**Why.** The plan's item 6 asks the kernel record of each VS domain to
be its own file's. In `anchor` both VS domains' records are of the one
Image; here VS domain 1's record is of its runtime's file, and the
launch register of VS domain 1, and the secret page's gate on it, follow
from that record as in `anchor`. Its value differs from `anchor`'s,
and the reference computes it from the runtime's two equal builds
(M20-R6).

### 4.7 The checks (item 7)

**Shared.**

- **The generator, the reference, and the log's checker** compute each
  record of the second kernel file, from the build's inputs.
- **The image checker** checks the Image header on VS domain 1's file
  and its place in the boot image, and refuses, in each runtime's ELF,
  any instruction of the F, D, Q, or V extensions and any access to an
  FP or vector CSR. It names each write of `sstatus`'s FS field, with
  its value: for Hermit, the start-up's 1 and the task switch's 2
  (4.4).
- **The capture checker** judges VS domain 1 by expectations of its
  own, as strictly as a Linux VS domain's (M20-R8): every declared line,
  in the declared order, no line after the last declared line, and the
  counters of each VS domain. The lines, each as written, are the
  protected part's ten: `MVPINIT 01 START guest=1 pid=1`; `MVPINIT 02
  UNAME release=<rel> machine=riscv64` (`hermit-0.14.0`,
  `be-vs-rt-0.1.0`); `MVPINIT 07 PAGES role=prot count=3`; `MVPINIT 08
  DENIED n=1 kind=store gpa=0x84000ff8 va=<v> pc=<p> signo=11 code=2
  observed=1 unchanged=1`, after the monitor's `BE_MVP:DENY hart=2`
  `domain=1 seq=1 kind=read-only cause=0x17 injected=0x7`
  `gpa=0x84000ff8 htval=0x210003fe`, its `va` the `stval` there
  (`0x84000ff8` under Hermit, `0x20000ff8` under the runtime), its `pc`
  the `sepc`;
  `MVPINIT 10 MGMT fid=terminate target=0 result=-4`, then `fid=pause`,
  each after its `BE_MVP:MGMT` line; and `MVPINIT 09 RESPONSE n=N
  digest=<digest>` for N from 1 to 4. Before the first, Hermit prints
  nothing of its own, and the purpose-built runtime one line, `MVPRT 00
  BOOT release=be-vs-rt-0.1.0 entry=<v> ticks=<v>`. Each digest is the
  checker's own HMAC-SHA-256 under the scenario's test secret, equal to
  VS domain 0's `MVPINIT 09 REQUEST n=N digest=`, which the unchanged
  Linux peer prints from what it read in the response page: the page's
  witness. Then the pause, request 5 unanswered, and the termination,
  whose `sha256=` is `r3`, as in `anchor`.
- **The judge's window.** M2-A.1 admits a `PONG` with `spv=0` whose
  `received` time lies in `[ticks, ticks + service]` of a `BE_MVP:MGMT`
  line of the same hart: the wait ends at hart 0's answer. The hart
  looks for the answer only at its own ticks, so a `PING` that it reads
  at its first tick after the answer is answered in HS mode up to one
  tick period later: a defect of the judge that the bake-off found,
  latent since M2 (MVP README open item 197). The window ends one tick
  period after the answer, `[ticks, ticks + service + TICK_PERIOD]`,
  of the same hart alone. Every accepted capture is judged again,
  unchanged, the board's capture that M2-A accepted among them. The
  self-test's case after the window moves to one tick past the new end;
  new cases: `received` at the new end, passing; another hart's wait,
  failing; and the Rust trial's first run without the role's wait, its
  `PING` sent inside the window and read `0x2dca2` ticks after the
  answer, failing today and passing then. The ledger's pins of the
  checker are refreshed. Section 8 names the change to M2-A.1's rule.
- **Three gaps that the adapter's review found**, four cases at least,
  in the judge's and the ring reader's self-tests: a line after the
  last declared line (one); an overlap below the floor, passing under
  `overlap: none` and failing under `half-of-shorter` (one, or a pair);
  and a malformed ring record, one of type 0 below the head and one
  whose length runs past the head, each not measured (two).
- **Owed by the record** (R-2 and R-4), in the shared part: the pages
  differing from the placed baseline, and the host's
  `/proc/pressure/io`, read before and after each run. The figure
  counts the 4 KiB pages of VS domain 1's window whose bytes at the
  run's end, saved by the oracle from the stopped machine (its v3
  `saves`), differ from the window as the monitor placed it: zeros,
  with the staged kernel file at its address and the device tree at
  its own, from the build's files. The three pages lie outside the
  window. It is a lower bound on the pages that the run wrote: never
  residency, every page written, or what is mapped writable.
- **The smoke rows:** a shutdown before the tick probe's `PONG` is
  refused. They run on the project's stub, in a test scenario that is
  never a claim's evidence.

**The negative images** (M20-R8), each paired with its scenario's own
image, which passes, and each judged by its run class (the log
profile's 3.2):

| Negative | How it is made | Its expected end |
| --- | --- | --- |
| A wrong Image header on VS domain 1's file | `gen-payload.py`'s `alter-magic2` on the runtime's file, as the `payload` negative's kernel; the scenario's layout and constants | `pre-measurement`: `BE_MVP:FAIL payload`, from the second file's check, before either window is touched; no `:19`, no `:20`, no `:06 LAUNCH`; no VS-domain hart starts |
| A swapped pair of kernel files | The runtime's file first and Linux's second, with the payload layout written from the swapped files, so that each file passes its Image header, place, and bound; the expected launch registers the scenario's own | `gate-fail` of VS domain 0: the log open, its records through VS domain 0's `device-tree`, `gated-fail`; no close, no `:20`, no `:06 LAUNCH`; `BE_MVP:FAIL measurement` and `BE_MVP:DETAIL domain=0 hart=1 computed=<v> expected=<v>`, `computed` the `r2` of the files as carried, which the reference computes, and `expected` the scenario's own; no VS-domain hart starts |
| A wrong launch record for one VS domain | The generator, as `wrong-measurement`'s: VS domain 1's expected launch register with bit 0 of its first byte flipped, under the variant's macro; the files the scenario's own | `gate-fail` of VS domain 1: VS domain 0's `:06 LAUNCH`; the log open, through VS domain 1's `secret-page`, `gated-fail`; no close, no `:20`; `BE_MVP:FAIL measurement` and `BE_MVP:DETAIL domain=1 hart=2 computed=<r3> expected=<the flipped value>`; no VS-domain hart starts |
| A call outside the set | The runtime, chosen by a word after `--` in the negative's own measured tree (4.5): after line `fid=pause`, the management extension's FID 7 on VS domain 0, as `anchor`'s VS domain 0 makes FID 7 on 1 | `complete`, as its control, but for the line `MVPINIT 10 MGMT fid=7 target=0 result=-2` after `fid=pause`'s; no `BE_MVP:MGMT` line for it (no request); VS domain 1's `refused`, read by the oracle from its state page at the run's end, as the adapter read them, 1 where its control's is 0 |
| A denied access from VS mode | The runtime, chosen in the same way: the store made from VS mode, through a mapping writable at VS stage in VS mode (Hermit's 1 GiB map; the purpose-built runtime's second mapping of the target page, without U) | `post-launch-failure`: the closed log and both `:06 LAUNCH` lines; VS domain 1's lines to `PAGES`, and no `DENIED`; no `BE_MVP:DENY`; the terminal `:20`, `BE_MVP:FAIL guest-page-fault`, and `BE_MVP:DETAIL` of VS domain 1, hart 2, cause `0x17`, `htval` `0x210003fe`, as `te-poc`'s `no-inject` declares its first fault |

Each runtime is built once: both pass `bootargs` to their role, so a
word there chooses a negative's path. The boot's three negatives are
monitor and boot images of each scenario's `variants`.

**Hermit.** Its expectations: Hermit prints no line of its own in the
part, so VS domain 1's lines are the role's. Its negative images, as
above.

**The purpose-built runtime.** Its expectations: the runtime's own
first line, then the role's. Its negative images, as above. Its host
test, of the runtime's device-tree and argument parsers and of the
role's protocol, built with the host's Rust, runs in `check` (143 cases
in the trial).

### 4.8 The tool lock, the closure, and the licence manifest (item 8)

**Shared.** Fedora 44's `rust`, `cargo`, `rust-std-static`, and
`rust-src` `1.100.0-1.fc44` join the tool lock and the evaluator's
closure, with `libgit2` and `llhttp`, which `cargo` needs. The lock's
data alone would be refused: `mvp/tools/lock/tool-lock.py` holds the
role table, `ROLES`, its `load()` requires the lock's keys and its
role order to be exactly the table's, and both `tool-lock-check` and
the closure's fetch read the lock through it. So the shared part
changes the lock tool: `ROLES` gains the roles `rustc` and `cargo`,
each recorded as every role is (command, resolved path, version,
SHA-256, and package); `SUPPORT` gains `rust-std-static` and
`rust-src`, to which no role's executable belongs; and the self-test
gains a case that holds the two roles in the table, as its case for
`cross_ar` does. The lock and the closure are then refreshed on the
responsible human's direction (`tool-lock.py refresh`, and
`fetch-closure.py --record` for the new packages' digests). Each
package is pinned by its SHA-256, as the closure's packages are today.
The host of record holds `1.99.1-2.fc44` today; its move to `1.100.0`
is asked of the responsible human as one command at M20-3S. When
Fedora's updates move past `1.100.0`, the build fetches the pinned
package from Fedora's updates archive, as the closure's other packages
are fetched, and M20-3S shows that path.

**Hermit.** `llvm` `22.1.8-4.fc44` joins the closure, and the lock
tool's table gains, in Hermit's range alone, three roles: `llvm_nm`,
`llvm_objcopy`, and `llvm_ar`, for `llvm-nm`, `llvm-objcopy`, and
`llvm-ar` in `/usr/bin` (the lock's keys take no hyphen, so the roles'
names take underscores, as `cross_nm`'s does), with a self-test case
for them. So no release without Hermit carries them. The route's
`rust-lld` shim runs `ld.lld`, the lock's existing role `lld`. The host
of record holds `llvm`'s version today; if it moves before M20-3H, the
pinned package is asked of the responsible human as one command then.
The fetch tool, the two shims, and the checksum tool are the
workstream's build tools (4.2), each run from the tree.

**Each state passes the lock's check.** The shared part with whichever
range lands first, and the state with both, each pass
`tool-lock.py check` on the host and in the evaluator. The ledger pins
the lock in C-20, M11-C01, and M15-C01: each pin is refreshed, and each
note gains a sentence, in each commit that changes the lock, as M11 did
when it added `cross_ar`. No row pins `tool-lock.py`, the closure's
list, or `fetch-closure.py`; C-21 pins the evaluator's `Containerfile`,
which does not change.

**The inventory of each build.** Each workstream's exit (M20-3H,
M20-3R) writes its own build's inventory, from the compiler's dependency
files, as the trial's step 6 did: host code (build scripts, procedural
macros, tools), packages vendored and not used, the code linked into
the target, and generated files, each under the package whose build
script writes it; each component's lines, `unsafe` blocks, and assembly
sites; and how the linked components are packed into the one file. The
bake-off's figures are the trial's: 130 target packages and at most
783,104 lines, in Hermit's nightly build of record (five packages'
build scripts write 302 lines of them), not counts of the code that
the Fedora build links; M20-3H's replace them.

**The licence manifest.** One row in `mvp/docs/licence-manifest.md` for
each group of packages that share a licence expression, with its count
of packages and, as every row there, its notice texts and its
corresponding source. The list of every package (name, version, its
lock's checksum, its source, and its part of the inventory) is written
by `licence-manifest.py` into a page beside the manifest,
`mvp/docs/licence-manifest-runtime.md`, and its `--check` requires the
page fresh; no line of it is written by hand. The linked and packed
outputs are reconciled to the manifest at each exit. Each package's
declared licence comes from a committed list, which the fetch tool
writes and checks against each crate when it fetches it, so that
`--check` needs no cache; the list keeps each declaration as recorded
upstream, beside the expression that the checks read. A legacy `/`
between two licences (`MIT/Apache-2.0`, in five of the trial's target
packages) is read as `OR`, Cargo's documented meaning; any other
expression that is not SPDX is refused, never guessed. Three packages
declare none, and each takes the expression of the pinned evidence
read for it (2.5), read again at M20-3H in the pinned packages:
`hermit-builtins`, Hermit's `README.md` lines 134 to 141 at the pin,
with the root's `LICENSE-APACHE` and `LICENSE-MIT`; `proc_macro`, the
toolchain's `COPYRIGHT-library.html` (`Apache-2.0 OR MIT`); and
`std_float`, `portable-simd`'s own `LICENSE-MIT` and `LICENSE-APACHE`.
The tool's self-test gains a case for the legacy spelling, whose texts
and `COPYING` the licence check then checks, and one for an
unrecognized expression, refused. The accepted manifest's form does
not change. **The purpose-built runtime:** its two crates, with `core`
and `compiler_builtins`.

**The licences.** Every licence that a package's expression names has
its text under `LICENSES/`, and `COPYING` names it. Seven are new:
`Apache-2.0`, `MPL-2.0`, `MulanPSL-2.0`, `Unlicense`, `Zlib`,
`BSD-3-Clause`, and `0BSD`. For a distribution of a boot image, each
sits beside the role's `GPL-3.0-only` as follows: the permissive
licences (`MIT`, `Apache-2.0`, `BSD-3-Clause`, `Zlib`, `0BSD`,
`Unlicense`) allow the combination with their notices kept; `MPL-2.0`,
one package's (`fdt` 0.1.5), keeps its own files under `MPL-2.0`, and
allows the combination as a larger work, since no file of the crate is
marked as incompatible with secondary licences: each of its source
files bears MPL-2.0's own notice alone, as read in the crate that the
bake-off's Hermit build vendored (SHA-256 `784a4df7…`), which M20-3H
fetches by that digest; and each expression that offers a choice
(`MulanPSL-2.0 OR MIT`, among others) offers a permissive licence among
its choices. `compiler_builtins`' expression names the LLVM exception to
`Apache-2.0`: as for Linux's syscall note, the exception's text is the
one in the pinned source (Fedora's `rust-src`), and the licence check,
which reads the exception after `WITH` as no licence, needs no text of
it under `LICENSES/`. So no licence question is left open (the plan's
stop 8). Each text lands with the
first rows that name it, since the licence check refuses a text that no
file or row names: `Apache-2.0` with the rows of the first workstream to
land (the expressions of `core` and `compiler_builtins` name it), the
other six with Hermit's. The manifest records each expression whole, and
elects no licence. Electing `MIT` where an expression offers it is a
choice for the responsible human: section 9 puts it, with its cost.

**Not M20's.** The manifest lacks rows for the GCC runtime members that
BusyBox's static link carries. The MVP README's open item 198 owes them
in a range of its own; no line of M20's touches them, and each result's
inventory names them as owed.

### 4.9 The inventory, completed (item 9)

Section 6 holds it: every change to the monitor, the boot image, the
measurement, and the tool lock, by file, and what M8's records, the
litmus record, and stage 1's readings bind of them (6.2 to 6.4). Also:

- **The names:** each list of scenarios that the shared part extends,
  by file and line (6.1); no policy negative of `anchor` is named
  `hermit` or `vsrt`.
- **The open items:** the shared part closes the MVP README's item 197
  (the judge's window, 4.7); item 198 stays open (4.8).
- **The points of re-proof:** 7.3.

### 4.10 The accepted sentences that M20's images make untrue (item 10)

Each sentence that names a Linux guest, or a clause that M20's images
touch, by file and line at the base, each classed: every line of the
security model that names Linux; the MVP plan's D10; the claim and its
ledger; the root README's and the guide's statements of the whole; and
the general sentences of the guest's pins and the log profile.
**Unchanged:** true as scoped, of its own release, scenarios, or
evidence. **Read for M20:** its text stays, and is read for M20's
images, named here for the sign-off (the plan's rule 2). **Updated:**
a live statement, which each result's words bring up to date, as
named here.

| File | Lines | What they say | Class |
| --- | --- | --- | --- |
| `planning/security-model-v1.md` | 879 to 880 | Instance 3, `anchor`: "an untrusted Linux domain" and "a protected Linux domain" | Unchanged: it is `anchor`'s, which M20 leaves as it is; M20's scenarios are not Instance 3 |
| `planning/security-model-v1.md` | 127, 135, 157, 362, 390, 726 | Instances 1 and 2, their channels, and why their guests' memory is read, write, and execute | Unchanged |
| `planning/security-model-v1.md` | 171, 180, 185, 712, 1160 | What is claimed of Linux guests, and Linux's role in the fixed profile and with a shell | Unchanged |
| `planning/security-model-v1.md` | 225, 1193, 1452 | The trusted computing base holds no guest code; the log measures a guest's kernel Image | Unchanged, and read for M20: the runtime is guest code outside the trusted computing base, and its file is VS domain 1's kernel Image |
| `planning/security-model-v1.md` | 236 | The policy notation's likeness to SELinux's | Not applicable |
| `planning/security-model-v1.md` | 2239, 2241, 2391, 2402, 2404, 2569, 2942, 2954, 2957, 2958 | Revision 5's sources and the board's facts, which cite Linux's code | Not applicable |
| `planning/security-model-v1.md` | 3691, 3693, 4234 | Revision 7's reboot and restart, by the guests' Linux | Not applicable: M20 has no restart |
| `planning/mvp-plan.md` | 638 | D10: "M2's protected research domain, holding a secret and an integrity-sensitive computation; no service runtime" | Read for M20: that VS domain runs a runtime. Named in section 8, as the plan names it |
| `mvp/docs/claim.md` | 29, 35, 44, 70, 72, 75 | MVP 1.0's claim: Linux guests, `anchor`'s Linux VS domains, the Linux-guest runs | Unchanged: each M20 result's claim is a page of its own (5.5) |
| `mvp/docs/claim-ledger.json` | C-11 | "The Beryllium MVP runs Linux guests, one per hart, in separate G-stage domains." | Unchanged, and not applicable to M20's images |
| `mvp/docs/claim-ledger.json` | C-08, C-16, C-22, C-51 | `anchor`'s untrusted Linux VS domain; the guest inputs; the Linux-guest runs' measurement | Unchanged |
| `README.md` | 116 to 134 | What MVP 1.0 is: harts 1 and 2 each run one Linux guest; its three scenarios | Unchanged: MVP 1.0's own. Each release's note, at the README's top, is scoped to that release (S3-F.4) |
| `mvp/docs/guide.md` | 28 to 43 | The opening: harts 1 and 2 each run one Linux guest; the scenarios, with those that M15, M16, and M18 add | Updated: each result's scenario joins that list, as M15's did, with its runtime in VS domain 1 |
| `mvp/docs/guide.md` | 1845 to 1849 | The licence manifest names every component of the guest software (Linux, nolibc, BusyBox, musl, ...) | Updated: each result's runtime and its packages (4.8) |
| `mvp/guest/pins.txt` | 45 to 50 | Every plain scenario's guests boot this one Image | Read for M20: true of its Linux VS domain; VS domain 1 boots its runtime's file. No guest file changes (4.5) |
| `mvp/docs/log-profile.md` | 368, 387 | The `v3` sequence: `anchor` and its variants | Read for M20: its scenarios take `v3`, each VS domain's own file recorded; no new version (6.2) |

Revision 7's I47 (c), the hart's state at a restart, is not applicable:
M20 has no restart. Hermit's writes of `sstatus.FS` are read under the
plan's Q4 instead (4.4). The MVP README's and the guide's other Linux
sentences (the README's history of each milestone, its guest's inputs,
each scenario's own sections, the board's records) are true as scoped,
and unchanged: each result's words add sections of their own. A
sentence found later that M20's images make untrue goes to the
responsible human before its range lands (the plan's rule 2).

### 4.11 The claim's words and its limit (item 11)

Section 5.5 holds both results' words.

### 4.12 The CHERI variant (item 12; Shared)

M20's scenarios are plain only, a decision of scope (the plan's rule
15): the CHERI variant's guest leaves `0x97000` in the boot image today,
and none at its budget of 4 MiB. Each joins `MVP_SCENARIOS` where the
monitor is not CHERI's, as `remap` does. So the CHERI check's parts:

- **Parts 1 and 3** (the CHERI-aware monitor, with the CHERI Linux
  guests and with the Linux guests) build nothing of M20's; their runs
  do not change.
- **Part 2** (the plain variant's identity): its build,
  `image variants probes qemu-images`, makes each M20 scenario's
  monitor and boot images and its five negative images, built by
  `variants` under `variants/TOOLCHAIN/`, as the `payload` negative and
  `anchor`'s are, in the checkout and in the reference's clean clone,
  and it compares its four names, byte for byte. A runtime's file and
  the negatives' trees are inside the boot images, so they are compared
  as placed; as files, `evaluate` compares every listed output, and
  `runtime-repro` the runtime's two builds (7.4). The rule that sets
  aside the test rows' images (`gcc/io-tests/`, `gcc/remap-tests/`)
  does not change, so none of M20's images is set aside.
- **The reference at a gate:** the gates' clean clone has a local
  `main` at the candidate, so the reference is the candidate itself,
  built in its own clean clone with the Hermit cache (4.2). At each
  result's records commit the check runs again, and compares the
  result's own record, whose candidate has the reference's inputs.

So the check runs with the first workstream alone at the first result,
and with both at the second, each time with its record. Neither
runtime's Rust code gives CHERI execution evidence.

### 4.13 What is left (item 13)

By name, each with its reason:

- **The restart** of either runtime (the plan's Q7): no restart is run
  in M20, and a static assertion refuses `BE_MVP_DOMAIN_KERNELS` beside
  `BE_MVP_RESTART` (4.3).
- **FP state** for a VS domain (the plan's Q4).
- **seL4 with Microkit**, set aside for the supervisor-domain work;
  **the candidates not tried** stay closed unless a later plan reopens
  one; **LiteBox's port** (the plan's Q12).
- **M15's protocol** served or used by a VS domain that is not Linux
  (the plan's Q3).
- **The purpose-built runtime's later uses** (tests, probes,
  demonstrations), each under a plan of its own (the plan's 5.1).
- **The board**; **a runtime in both VS domains**, or in a scenario of
  another shape.
- **The supervisor-domain question, and the partition under KVM on bare
  metal**, at MVP 2.0's revisit (4.1).

### 4.14 The build (item 14)

Section 7 holds the work packages, the order of landing, the points of
re-proof, the gates, and the soft limits.

## 5. The evidence, and the claim's words

Each result's evidence is its scenario's runs, judged whole, with the
negative images and their controls, under emulation. This section says
what each run shows, and what no run shows, and fixes the words that
each result may propose.

### 5.1 The runs of the passing path

For each scenario, `anchor-hermit` and `anchor-vsrt`: its runs with the
monitor built by GCC and by Clang, on the machine rows that `anchor`'s
own runs use, each run judged whole by the capture checker, the log's
checker, the reference, and the oracle's reads. Each run shows, of VS
domain 1: its lines, in the declared order and no other; requests 1 to
4 answered over the declared pages, each digest equal to the one that
the checker computed from the scenario's test secret; the fifth
request, made while VS domain 1 is paused, not answered; its two
management calls refused; its denied store from VU mode, taken by M1's
denial path, with the injected fault and its cause, address, `htval`,
and `htinst`; and the host's pause and termination. Of VS domain 0: the
lines that it prints in `anchor`. Of the monitor: the measurement's
records, each VS domain's launch register, the counts of each VS
domain, and no M-mode fault.

### 5.2 The negative cases

The five negative images of M20-R8 for each scenario, each with how it
is made, its run class, and its expected end, as 4.7's table gives
them. Each runs under GCC's and Clang's monitors on the plain machine
row, and is judged by its own expectation: its end, its failure line
where it has one, and every line before it.

### 5.3 The controls, and the witnesses

Each negative image has a control: the same scenario's image without
its defect, which passes. The two that the runtime makes have the
control's file byte for byte, and differ by one boot-argument word in
a device tree that the measurement covers. The witnesses are outside
the runtime: the console capture, the log's export with its replay,
and the oracle's reads of the stopped machine, VS domain 1's counts
among them. A line that the runtime prints is judged against what the
checker computes itself, or against the monitor's own lines and the
oracle's reads: the runtime's word alone is never a witness.

### 5.4 What no run shows

- No proof covers either runtime, its code in the VS domain, or either
  M20 monitor; the monitor's implementation stays unproved (the
  claim's limit). Stage 1's theorems are of the abstract operational
  model, with readings of the cited source; the litmus checks are
  bounded, of the `two-guests` and `remap` monitors' sequences; M8's C
  pilot is inconclusive. Run again at each point of re-proof (6.4),
  they check that evidence in its own scope, nothing of M20's images.
- The emulator's limits, as section 2.6 gives them: no run shows a
  hart's FP unit, another implementation's timing, caches, or TLB, or a
  reordering that RVWMO allows and the host does not make.
- Nothing runs on the board.
- The host's load during a run is recorded (R-4), and is not a cause
  that a run shows.
- Neither runtime is restarted.

### 5.5 The claim's words, for each result

Each result proposes a page of its own, in the plan's section 10 form,
decided at that result under S3-C's stop (d). This page fixes the
words; a result may narrow them, and never widen them. As S3-F.3 has
each release do, each result adds its own claim page and set, and
changes no earlier claim page.

**Hermit's result.** The clause:

> In one scenario, `anchor-hermit`, in the tested runs under emulation
> and with honest HS code, one VS domain ran Hermit, a Rust unikernel,
> in place of Linux. Requests 1 to 4 were each answered over the
> declared pages with the digest that the checker computed itself, and
> the fifth, made while that VS domain was paused, was not. Each tested
> access that the declared rights do not authorize was denied.

Its limit: no proof covers Hermit or the role; the runtime is in its own
VS domain's trust alone, and the monitor trusts nothing of it; Hermit's
kernel and its application run at one privilege level, VS mode, and the
role makes its one step into VU mode by its own code; it was not
restarted; the emulator's limits (5.4); nothing ran on the board; the
build uses four patches of the project's own over Hermit's pinned
commit.

**The purpose-built runtime's result.** The clause:

> In one scenario, `anchor-vsrt`, in the tested runs under emulation
> and with honest HS code, one VS domain ran the purpose-built runtime
> (`be-vs-rt`) in place of Linux. Requests 1 to 4 were each answered
> over the declared pages with the digest that the checker computed
> itself, and the fifth, made while that VS domain was paused, was not.
> Each tested access that the declared rights do not authorize was
> denied.

Its limit: the purpose-built runtime is the project's own, and is a
bounded interface probe; no proof covers it or the role; it is in its
own VS domain's trust alone, and the monitor trusts nothing of it; it
was not restarted; the emulator's limits (5.4); nothing ran on the
board.

**No number in either clause.** Each says "each tested access", and
states no count, so the ledger owes no form for counts. A count in a
clause would owe one, and would be a change to this page.

**Where each page lives, and its set in the ledger.** Hermit's:
`mvp/docs/claim-runtime-hermit.md`, with the ledger's set
`M20H candidate` (claim rows `M20H-C01` on, non-claim rows `M20H-N01`
on) and its rendering `mvp/docs/claim-ledger-runtime-hermit.md`. The
purpose-built runtime's: `mvp/docs/claim-runtime-vsrt.md`, with the set
`M20R candidate` and its rendering
`mvp/docs/claim-ledger-runtime-vsrt.md`. The ledger tool changes in the
shared part, so that a set's name may carry one capital letter after its
number: its two patterns and its test of a milestone's number change,
with six cases, and every existing set's check gives its output
unchanged, byte for byte. Each result's evidence is a section of
`planning/mvp-m20-evidence.md`.

## 6. The changes, by file, and what the proofs bind

This section is the inventory of the plan's 3.4, completed (item 9).
Line numbers are of the reference tree: the base, `1f80b32e`, with
M18-3's range. Counted lines are neither blank nor comments.

### 6.1 The changes, by file

The monitor's files change in the shared part alone, each under
`BE_MVP_DOMAIN_KERNELS` (S3-C's stop (e), lifted by name for these files
by the sign-off: section 8). The bake-off's adapter changed them by 155
counted lines.

| File | Change |
| --- | --- |
| `mvp/src/mvp-payload.h` | The payload's record gains the second file's offset, bytes, and `image_size` (88 bytes; 64 in every other scenario); `BE_MVP_PAYLOAD_KERNEL1_FILE_MAX`, defined as `BE_MVP_KERNEL_FILE_MAX`, so that the bound lives in the payload's own files |
| `mvp/src/mvp-payload.c` | The second file's check: its place at the first file's end rounded up to 4 KiB, its bound, and its Image header, by the first file's code; VS domain 1's plan takes its own file. A wrong header on either file ends the run with `BE_MVP:FAIL payload`, before any VS-domain hart starts |
| `mvp/src/mvp-guest-payload.S` | The second file, between two labels, at the next 4 KiB boundary |
| `mvp/src/mvp-runtime.c` | The layout's instance gains the three words; static assertions hold the generated layout to the payload check's rules, and refuse the define beside `BE_MVP_RESTART`, `BE_MVP_REMAP`, or the I/O service's define; `BE_MVP:04` once for each VS domain; static assertions tie the offsets of VS domain 1's counts in its state page, which the oracle reads, to `mvp-unit-layout.h`'s, as the adapter's did (4.7) |
| `mvp/src/mvp-boot-kernels.lds` | New: the boot image's link script for the scenarios with two kernel files, with an assertion on the second file's place and size. `mvp/src/mvp-boot.lds` does not change |
| `mvp/tests/payload-kernels-test.c`, `mvp/tests/kernels-stub.S` | New: the payload's second host test, compiled with the define (`payload-test.c` unchanged); the stub's kernel file, for its test scenario's smoke rows (4.7) |
| `mvp/tools/gen-payload.py` | The second file in the payload; the wrong header's file, and the swapped pair's layout (4.7) |
| `mvp/tools/gen-scenario.py`, `gen-reference.py` | Each VS domain's kernel file as its own; the checks that hold each M20 scenario to `anchor` (4.5); the wrong launch record's value, and the swapped pair's reference (4.7) |
| `mvp/tools/gen-dts.py` | A runtime negative's tree, rendered outside the guest's list of trees, with its check (4.5); its lists unchanged |
| `mvp/tests/check-image.py`, `check-capture.py` | The Image header on the second file and its place; no F, D, Q, or V instruction and no FP or vector CSR access in a runtime's ELF; VS domain 1's expectations; the judge's window (4.7) |
| `mvp/tools/evidence.py`, `mvp/tests/run-qemu.sh` | M20's rows, each runtime's file in the image list (7.4), the oracle's reads of VS domain 1's counts, the reader of its outbound ring (the time to the first line) with its self-test, the pages differing from the placed baseline, and the host's pressure records (4.7) |
| `mvp/tools/rc-record.py` | `runtime-repro` in its list of gate logs, with its self-test's cases (7.4) |
| `mvp/tools/claim-ledger.py` | A set's name with one capital letter after its number (5.5) |
| `mvp/tools/licence-manifest.py` | The page of every package, its `--check`, the legacy `/` read as `OR`, and its two cases (4.8) |
| `mvp/docs/licence-manifest.md`, `licence-manifest-runtime.md`, `LICENSES/`, `COPYING` | The manifest's rows; the page of every package, written by the tool (new); the seven new licence texts, and `COPYING`'s names of them (4.8) |
| `mvp/tools/make-control.py`, `mvp/mvp` | `mvp/runtime.mk` among the files whose names the caller may not set; `MVP_HERMIT_CACHE` a caller variable, `MVP_HERMIT_MIRROR` the evaluator's, with their cases (4.2) |
| `mvp/tools/evaluator/evaluate.sh`, `mvp/tools/cheri-check.sh` | The Hermit cache in each build root (4.2); the CHERI check's sets of compared images (4.12) |
| `mvp/Makefile`, `mvp/runtime.mk` | The include after line 138; the runtimes' rules; each scenario's negative images among `variants`' outputs (4.12); `runtime-repro` (7.4) |
| `mvp/tools/lock/tool-lock.py`, `tool-lock.conf`, `closure.txt` | The role table, `SUPPORT`, and the self-test's cases; the lock and the closure refreshed (4.8) |
| `mvp/scenarios/anchor-hermit/`, `anchor-vsrt/`, `kernels-stub/` | New: each scenario's file and policy, and its negatives; the stub's test scenario, never a claim's evidence |
| `mvp/runtime/hermit/`, `mvp/runtime/vsrt/` | New: each workstream's sources, Hermit's committed lists (the cache's, and its packages' declared licences), and the purpose-built runtime's host test (4.2, 4.7, 4.8) |
| `mvp/verify/target-digests.txt`, `mvp/verify/litmus/` | Derived at each result's candidate (7.3): the target line, and the record's sequences and ELF digests; a litmus test only where a cited address or digest moves |

**The lists of scenarios by whole name**, each extended by the two
names: `mvp/Makefile` 225 (`MVP_SCENARIOS`) and 1323
(`PARTITION_SCENARIOS`); `mvp/tests/check-image.py` 1585, 6006 to 6011,
and 8308; `mvp/tests/check-capture.py` 11667 to 11673;
`mvp/tools/evidence.py` 379 to 391, 525 to 540, and 758;
`mvp/tools/gen-scenario.py` 5789. Not extended: `model/Makefile` 144
and 145, and `model/tests/run-model03.sh` 968, since no model instance
changes; and `mvp/tools/gen-dts.py`'s list of trees (172 to 191) and
its check of their variants (1027), since the positive rows take
`anchor`'s trees (4.5).

**The ledger's pins** of a changed file are refreshed, each with its
note, in the commit that changes the file. At the reference tree they
are: `mvp-runtime.c` (C-51, C-52, M11-C03, M15-C05, M16-C01, M16-C05),
`gen-scenario.py` (C-40, C-52, M15-C02, M16-C01, M16-C04),
`gen-reference.py` (C-51), `check-image.py` (C-41, C-52, M11-C02,
M11-C03, M15-C05, M16-C01, M16-C05), `check-capture.py` (C-10, C-48,
M11-C08, M16-C01), `run-qemu.sh` (M11-C01, M11-C07, M15-C01, M16-C02),
and the tool lock (C-20, M11-C01, M15-C01); at each candidate, the
litmus record's `sequences.txt` (C-56, M16-C06), and a test that moves
(`L1` C-54, `L3` C-56, `L4` C-57, `L5` C-58, `M1` to `M5` M16-C06). No
row pins the other files of 6.1. At each package's end its diff is
compared with this table and the ledger: a file changed and not here
joins the table, with its rows refreshed, before the package's exit.

### 6.2 What stays byte for byte

- Every flat and boot image of every other scenario, `anchor`'s, its
  CHERI rows, and its board record's among them (M20-R9).
- M8's leaves, and the thirteen files of the target digests.
- The layout's header, `mvp/src/mvp-layout.h`.
- The measurement log's format and its profile's version.
- The policy, the policy checker, `anchor`'s scenario, and every model
  file and instance.
- The shared boot link script, and `tests/check-layout-source.py`.
- `mvp/tests/log_module.py`, as the adapter left it: the reference
  records each VS domain's source, which the log profile's section 7
  admits. `mvp/tests/qemu_oracle.py`: its v3 words file saves the
  window (4.7). Either, if changed, moves its rows (C-51, C-53; M15-C01,
  M15-C06, M16-C02, M16-C04), refreshed in that commit.

### 6.3 Conditions

1. Without `BE_MVP_DOMAIN_KERNELS`, each changed monitor file's tokens
   are the base's: each is preprocessed with and without the define,
   and compared.
2. Every flat and boot image of every other scenario equals the base's,
   byte for byte, by a comparison of each, at each package's end.
3. No other image gains a symbol: the second link script links M20's
   boot images alone, since a shared script that named the second file
   put undefined symbols into Clang's boot images of other scenarios.
4. The static assertions hold the generated layout to the payload
   check's rules, and refuse the define beside a restartable, remapped,
   or I/O-service scenario's define.
5. M8's leaves are not compiled with the define.
6. None of the fourteen symbols of `mvp-runtime.c` that stage 1 cites
   changes its text without the define. Under it, three read what
   changes: `be_mvp_runtime_main` calls the payload check, whose body
   changes; `place_payload` and `log_launch` read VS domain 1's plan,
   which the payload check fills from the second file. Each of the three
   readings is read again at M20-3S; one that no longer holds is the
   plan's stop 4.

### 6.4 What the proofs bind, and the base's moves

| Bound input | Changes | Re-proof, and what moves |
| --- | --- | --- |
| M8's target digests (13 files) | None; the file's target line is re-derived with the litmus record | The baseline's verdict at each point of re-proof (7.3) |
| M8's leaves | None; not compiled with the define | None |
| Stage 1's readings | No cited symbol's text, without the define | `./be model-check` at each point of re-proof; each changed function's reading read again (7.3) |
| The litmus record's inputs | `mvp/src`, `mvp/Makefile`, `mvp/scenarios`, `gen-scenario.py`, `gen-dts.py`, the tool lock | Derived in place as scratch at each point of re-proof; committed at each result's candidate, from a signed tree whose bound inputs equal the candidate's, with its pins refreshed (7.3) |
| The claim ledger's pins | The files of 6.1 that a row pins | Refreshed with their notes, commit by commit |
| The model | None | None |

**The base's moves.** The facts of this section are of the reference
tree. Before each package starts, and at each move of the build's base
(the plan's rule 12), a script compares the inventory's paths at the
new base with these: each list of scenarios, each pinned file, the
payload's consumers, the plain guest's size, and the proofs' inputs.
A premise that has changed is the plan's stop 14, and goes to the
responsible human before the work goes on.

## 7. The build

### 7.1 Work packages

| WP | Delivers | Exit |
| --- | --- | --- |
| M20-3S | **The shared part**, written first. The second kernel file, `BE_MVP_DOMAIN_KERNELS` with its static assertions, and the second link script; the scenario machinery and the lists of scenarios (6.1); the check that holds each scenario to `anchor`; the measurement's records; the checks' shared rules, with the image check's FP rule, the judge's window, the cases of the three gaps, the pages differing from the placed baseline, and the host's pressure records (4.7); the ledger tool's change (5.5); the licence manifest's page (4.8); `mvp/runtime.mk`'s include and `make-control.py`'s list (4.2); `rustc` and `cargo` in the lock tool's role table, the lock, and the closure (4.8); a stub image of the project's own, with a host test, in a test scenario that is never a claim's evidence, which tests the shared part and runs the smoke rows. Not in it: either runtime's sources, scenario, expectations, or rows, and `llvm`'s roles | A whole `./mvp/mvp check` passes from a clean clone; every other image equal, byte for byte (6.3); every accepted capture judged again, unchanged; every existing set of the ledger checked with its output unchanged; the stub's rows pass; the point of re-proof of 7.3 |
| M20-3H | **Hermit's workstream.** The fetch of Hermit's pinned sources and crates, the cache's committed list, and the cache's setting in each build root (4.2); its patches, target spec, packing script, and role; its build tools; its rules in `mvp/runtime.mk`; `llvm`'s three roles in the lock tool's table, the lock, and its package in the closure (4.8); `anchor-hermit` with its expectations, negative images, and rows; its build's inventory and its licence rows, with the texts that they name and the tree lacks (4.8) | Two clean builds equal; the scenario's runs and negative images as declared (5.1, 5.2); the inventory reconciled to the linked and packed outputs (4.8); a whole `./mvp/mvp check` from a clean clone; the point of re-proof |
| M20-3R | **The purpose-built runtime's workstream.** The runtime crate and the role crate; the host test; its rules in `mvp/runtime.mk`; `anchor-vsrt` with its expectations, negative images, and rows; its build's inventory and its licence rows, with the text that they name if the tree lacks it (4.8); its build with Rust 1.100.0 | As M20-3H's |
| M20-4H, M20-4R | **The words and the gates, for each result.** The claim's page and the ledger's set; the guide's and the README's lines; the disclosure's section; the glossary's and the roadmap's lines; the evidence record's section; the gates at one exact commit | The gates pass, and a whole `./mvp/mvp check` passes at the result's tree once the ledger names its evidence; the result's review round is answered. The result is accepted, by the sign-off of its range |

A checkpoint report goes to the responsible human after each package;
none needs a decision.

### 7.2 How each range lands

- **Two workstreams, in parallel.** Each is developed on its own branch
  over the shared part, and each lands as its own range.
- **Readiness, landing, and numbering, apart.** Either workstream may
  be ready first, and its result is accepted by the sign-off of its own
  range. A range lands on `main` only after the release before its own
  is cut (S3-F.3), rebased on that cut, with its own checks again
  (7.3). So the first range to land does so after the release before
  M20's (MVP 2.0's, unless another comes first), and the second only
  after the first's minor release is cut. The minor releases are
  numbered in the order of release (S3-F's Q70).
- **The shared part lands with the first range to land**, at its
  start; the second range is rebased over it.
- **Reviews:** five rounds, as the plan's rule 14 fixes them: one for
  this page, one for each workstream's build range, and one for each
  result, each by an independent reviewer of another model family.
- **One evidence record,** `planning/mvp-m20-evidence.md`, with a
  section for each result.
- **Each change to an accepted case** is named in its range's message:
  in the shared part, the capture checker's case moved past the judge's
  new window, and its new cases at that window.

### 7.3 The points of re-proof

Three sets of the proofs' records are kept apart. **The baseline** is
the target digests and the litmus record that M18's result derives
from its own signed commit, with their ledger pins: at the reference
tree both name `5416822e` and fail their checks until then (the MVP
README's open item 194). **M20's scratch records** are derived in
place, at a scratch commit, for a point below, and never committed.
**Each candidate's committed records** are derived from a signed tree
whose bound inputs equal the candidate's.

1. **At each package's end** (M20-3S, M20-3H, M20-3R), at a scratch
   commit of its content, as its exit (7.1): the records derived in
   place as scratch, then `./be model-check` and `./mvp/mvp verify`
   with every suite.
2. **Before each range is staged**, on its last integration tree,
   after its rebase on the base that it lands over: the same. Each
   verdict is compared with the last accepted verdicts, the baseline's;
   a changed verdict is the plan's stop 7. Each of stage 1's readings
   of a changed function is read again against its new text (6.3); one
   that no longer holds is the plan's stop 4.
3. **Again, if a bound input moves after that:** each refresh of the
   tool lock (the Rust roles in the shared part; `llvm`'s in Hermit's
   range); the second range's rebase over the first release's cut; and
   any other move of the base that changes a path that the records
   bind (6.4).
4. **At each result's candidate:** the target digests and the litmus
   record derived from the responsible human's signed tree whose bound
   inputs equal the candidate's, never from an unsigned one; their
   ledger pins refreshed (C-54, C-56, and M16-C06 at the reference
   tree); then the gates (7.4).

### 7.4 The gates

For each result, at its candidate, from clean checkouts: the plan's
list, which is the M18 plan's (the MVP's tool lock; `./mvp/mvp check`;
`evaluate`; the U-Boot rehearsal; `kernel-repro`; `./be model-check`;
the model's evaluator; `verify`, with every suite; the CHERI check; and
the board's build gate, which runs nothing on the board), and the
runtime's second clean build, compared byte for byte with the first
(M20-R6). That comparison is one target, `runtime-repro`, in
`kernel-repro`'s form: after the checkout's build of each runtime's
file, a second build in a fresh work root of its own, offline, from the
same pinned inputs (for Hermit, the cache, checked again against its
list); the two files compared byte for byte, and the first with the
file staged in the candidate's boot images; then one line for each
runtime, `BE_MVP_RUNTIME_REPRO: PASS runtime=<name> sha256=<digest>`,
or its first difference and a non-zero exit. At the second result's
candidate, and at each release after it, it builds both runtimes. Each
runtime's file is listed in the bundle's image list, which `evaluate`
compares, and named as VS domain 1's source in its scenario's
reference manifest. `rc-record.py`'s fixed list of gate logs gains
`runtime-repro` with its PASS line, and its self-test the cases of
that log missing and of a log without its line, so that each result's
record and each release's hold it. After each result, its minor
release follows by S3-F.4, with every gate again; it is not one of
M20's work packages.

### 7.5 Soft limits, by kind

Counted lines are neither blank nor comments, counted over the range
from its base, as one diff. A soft limit is a point for re-evaluation,
and never a cut to the work: each is a stop when it is reached (the
plan's stop 11), and only the responsible human re-sets one. Each limit
is set from its basis in the record, with room for the work that the
record did not do.

| Part | Kind | Basis in the record | Soft limit |
| --- | --- | --- | --- |
| Shared | The monitor | The adapter's 155 | 300 |
| Shared | The generators and checkers | The adapter's 178 (the payload's generator 50; the readers 128) | 450 |
| Shared | The test tools | About 1,550: the adapter's harness tool 777, its host test and stub 482, and its judge 57; with the ledger tool's change about 40, the licence manifest's 150 to 200, and the judge's window about 20 | 2,400 |
| Shared | The build's rules and rows | The adapter's 269 | 350 |
| Hermit | Its patches | 60 added and 7 removed | 200 |
| Hermit | The target spec and the packing script | 26 and 75 | 200 |
| Hermit | The role | The trial's role, 524 lines with comments | 900 |
| Hermit | Its build tools | The route's fetch, shims, and checksum tool | 500 |
| Hermit | Its checks and rows | None in the record | 500 |
| The runtime | The runtime | 1,131 (Rust 875, assembly 196, the link script 60) | 2,000 |
| The runtime | The role | 379 | 700 |
| The runtime | The host test | 143 cases | 1,200 |
| The runtime | Its build rules, checks, and rows | None in the record | 800 |
| Every part | The guest, the model, the litmus tests, M-mode | None | 0 |

**This page** is held to 1,900 lines, by the responsible human's
`m20 design: 1900`, set before it was written (section 8).

## 8. What the sign-off decides

The sign-off of this page decides each of these by name, for M20's
scenarios alone, and no more:

1. **S3-C's stop (e)**, lifted for the monitor's files that 6.1
   enumerates, each changed under `BE_MVP_DOMAIN_KERNELS` alone, and for
   the second link script.
2. **D10, for M20's images.** "M2's protected research domain, holding
   a secret and an integrity-sensitive computation; no service runtime"
   is MVP 1.0's decision, and M20 gives that VS domain a runtime.
3. **The accepted sentences that 4.10 names:** those read for M20's
   images, the live statements that each result's words update, and
   the classes of the others.
4. **The roles that join the tool lock, and their closure** (4.8), with
   the lock tool's change that admits them: in the shared part, `rustc`
   and `cargo`, with Fedora 44's `rust`, `cargo`, `rust-std-static`, and
   `rust-src` `1.100.0-1.fc44`, `libgit2`, and `llhttp`; in Hermit's
   range alone, `llvm_nm`, `llvm_objcopy`, and `llvm_ar`, with `llvm`
   `22.1.8-4.fc44`.
5. **Two results: an exception, for M20 alone.** By the responsible
   human's `m20: two releases`, M20 has one plan, one design, and two
   results, one for each workstream, each accepted by the sign-off of
   its own range and each followed by its own minor release, with one
   evidence record that holds a section for each. This departs, for M20
   alone, from S3-F.3's rule "One milestone, one plan, one result, one
   release" (D30); and from the M20 plan's one choice ("A design then
   chooses one", its section 1 and 5.3), its "One result, one release"
   (its section 1), and its M20-4 row's single result. Nothing else of
   S3-F moves: no release holds both results (S3-F's Q78, at its
   default: one result for each minor release); no range lands before
   the release before its own is cut (S3-F.3; 7.2); the releases are
   numbered in the order of release (S3-F's Q70); and each adds its own
   claim page and changes no earlier one (5.5).
6. **The purpose-built runtime, taken by his decision**
   (`m20: hermit and rust in parallel workstreams`) beside the rule's
   result: a departure from the plan's 5.3, whose two conditions for a
   purpose-built runtime do not hold here, with what maintaining it
   costs, item by item, and steps 3, 6, and 8 of both runtimes side by
   side (4.1). It is a bounded interface probe, and its claim says so.
7. **seL4 with Microkit**, accepted as `eligible` at its trial's level
   and set aside by his judgement under the plan's 5.3, its route not
   put and its toolchain not approved, its trial kept in this record;
   and his other decisions of 2026-12-11, as 4.1 records them.
8. **The toolchain's route** (2.5): Fedora 44's Rust `1.100.0-1.fc44`
   for both workstreams, and `llvm` for Hermit's, with the route's seven
   departures from the plan's Q9 default, each by name in 2.5.
9. **A change to an accepted rule: M2-A.1's window.** M2-A was the
   responsible human's decision. Its window, which admits a `PONG` with
   `spv=0` received in a management wait of the same hart, ends today
   at hart 0's answer, while the hart waits in HS mode for its next
   tick. The window now ends one tick period after the answer (4.7).
   Every accepted capture is judged again, unchanged, and the MVP
   README's open item 197 is closed.
10. **The licences new to the project:** the seven texts under
    `LICENSES/`, each named by `COPYING`, and how each sits beside the
    role's `GPL-3.0-only` for a distribution of a boot image (4.8). No
    licence is elected where an expression offers a choice (D-Q2).
11. **The readings:** R-1 to R-4 (4.1); the plan's Q4, read for Hermit,
    whose start-up writes `sstatus.FS` = 1 and whose task switch writes
    2, which reach `vsstatus` and enable no FP instruction (4.4); the
    smoke scenario's wait before a shutdown, which each trial's role
    made, read as a need of the bake-off's smoke rule and not of the
    offer, with no smoke scenario in the build (4.5); and a wait that
    only the judge needs, read as the judge's need (R-3), which the
    judge's window now meets.
12. **The soft limits** of each kind (7.5), and this page's own: 1,900
    lines, re-set from the plan's 1,100 by the responsible human's
    `m20 design: 1900` before the page was written. The page has
    1,854 lines.
13. **The bake-off's record**, held in this page, condensed (section 2),
    as the plan's item 1 asks.
14. **The names:** the scenarios `anchor-hermit` and `anchor-vsrt`; the
    purpose-built runtime's `be-vs-rt` and its role's `be-prot-role`;
    each result's claim page and set in the ledger (5.5).

## 9. Questions, and their defaults

This page's own questions. Each default stands unless the responsible
human answers otherwise before the sign-off. The plan's Q1 to Q12 stand
at their defaults, but Q9, answered by the route of 2.5, and Q12,
answered on 2026-12-10.

| # | Question | Default | The alternative |
| --- | --- | --- | --- |
| D-Q1 | The scenarios' names | `anchor-hermit` and `anchor-vsrt` | Other names; each list of scenarios takes the whole names (6.1) |
| D-Q2 | Electing `MIT` where a licence expression offers it | None elected: the manifest records each expression whole, and each licence named has its text (seven new texts) | `MIT` elected wherever it is offered: two new texts (`Apache-2.0` and `MPL-2.0`), and the manifest names the elected licence alone |
| D-Q3 | The smoke rows | On the project's stub, in a test scenario | A smoke scenario of each runtime's own |
| D-Q4 | How a runtime's negative image is chosen | A boot-argument word in the negative's own measured device tree: one build of each runtime | A build of each runtime for each negative |
| D-Q5 | The judge's window | Fixed in the shared part; the roles make no wait for it | The roles keep their waits, and the window stays an open item |
| D-Q6 | Where the runtimes' rules live | `mvp/runtime.mk`, included by `mvp/Makefile` | In `mvp/Makefile` itself |
| D-Q7 | The host's Rust toolchain | The host of record moves to `1.100.0-1.fc44`, by one command of the responsible human's at M20-3S | The runtimes build in the evaluator alone, by a new kind of lock role |
| D-Q8 | The purpose-built runtime's names | `be-vs-rt`, and its role `be-prot-role` | Other names, fixed at M20-3R |
| D-Q9 | The figure of memory that R-2 owes | The pages differing from the placed baseline (4.7), a lower bound on the pages that a run wrote | By reading alone, a bound, as in the bake-off |
| D-Q10 | The evidence record | One page, `planning/mvp-m20-evidence.md`, with a section for each result | A page for each result |

## Review record

One independent, read-only, automated review read the first candidate
of this page (the plan's rule 14), by `gpt-6.2-sol` at `max` with
`long_context`: five blockers, fifteen major findings, and five minor
ones. All twenty-five were taken in this candidate, two of them in a
narrower form than the review proposed, each with its reason. The
findings and their disposition are in the design's review packet, in
the project's internal records.

## Status record

```text
mvp_m20_design=accepted-if-its-proposing-commit-is-on-the-public-main-with-the-responsible-human's-sign-off;otherwise-proposed
mvp_m20_design_rests_on=the-M20-plan;the-bake-off's-record;the-responsible-human's-decisions-of-2026-12-11
mvp_m20_design_choice=Hermit-by-the-rule;Hermit-and-the-purpose-built-runtime-as-two-workstreams-by-his-decision;seL4-with-Microkit-eligible-and-set-aside
mvp_m20_design_results=two;an-exception-for-M20-alone;one-for-each-workstream;each-with-its-own-minor-release;numbered-in-the-order-of-release
mvp_m20_design_scenarios=anchor-hermit;anchor-vsrt;plain-only
mvp_m20_design_toolchain=Fedora-44-rust-1.100.0-1.fc44;llvm-22.1.8-4.fc44-for-Hermit
mvp_m20_design_work_packages=M20-3S-the-shared-part;M20-3H-Hermit;M20-3R-the-purpose-built-runtime;M20-4H-and-M20-4R-the-words-and-the-gates
mvp_m20_design_authorizes=M20-3-and-M20-4;under-emulation
mvp_m20_design_decides=S3-C-stop-(e)-for-the-enumerated-monitor-files;D10-for-M20's-images;the-named-sentences;the-lock's-roles;two-results-as-a-named-exception;the-purpose-built-runtime-by-his-decision;M2-A.1's-window
mvp_m20_design_questions=D-Q1-to-D-Q10-at-their-defaults
mvp_m20_design_limit=1900-lines;the-responsible-human's-answer-of-2026-12-11
mvp_m20_design_boundary=kept;no-M-mode-code;no-physical-access-profile-change
mvp_m20_design_claim=none-before-each-result;a-page-for-each-result
mvp_m20_design_board=nothing
mvp_m20_design_sent=nothing
```
