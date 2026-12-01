<!-- SPDX-License-Identifier: GPL-3.0-only -->
<!-- Copyright (C) 2026 James Morris <jmorris@namei.org> -->

# MVP M15 evidence record

This record holds the evidence of M15's build, M15-3, made under the
accepted [M15 plan](mvp-m15-plan.md) (accepted 2026-11-27, `4e0daa11`
on `main`) and [design](mvp-m15-design.md) (accepted 2026-11-27,
`5c4d9243`). It grows with the build: one section for each range of
commits that comes to the responsible human. It records what was run,
when, on which content, and what it printed; it makes no claim beyond
those lines. Every run here is under emulation, on the workstation `l1`
(an Intel i9-14900K, 24 cores and 32 threads, 62 GB, Fedora 44); nothing
here ran on a board.

## M15-3a to M15-3e: the first range

### Outcome first

Each package's exit (the design's 7.1) holds at this range's last code
commit:

- **M15-3a, the platform description.** The description of io-service's
  machine is generated from its declaration and a table of QEMU's
  `virt` at its pinned tag, committed, and checked against the running
  machine, paused at reset, by a check that uses neither the generator
  nor the table; its mutation test (90 cases) and its machine test (six
  machines, each with one way past the IOMMU model) refuse each seeded
  defect. NC-17's machine (`io-service-edu`) is described and checked
  the same way.
- **M15-3b, the policy checker.** Instance 4 passes A1 to A13; its ten
  failing variants and io-service's 22 seeded defects each fail exactly
  the analyses that they declare; te-poc's and anchor's checks, reports,
  and mutation test, and the model's 73 MVP-shaped inputs, are unchanged
  byte for byte.
- **M15-3c, io-service's records.** The scenario's records, its
  descriptor (nine entries for hart 2), and the derived state of I32
  are generated and checked; every output of two-guests, te-poc, and
  anchor is unchanged byte for byte.
- **M15-3d, the monitor.** io-service runs to its end under QEMU with
  the boundary on, on `k3-like` with both toolchains and on
  `k3-like-smepmp` with GCC: each row passes the capture checker, with
  the served VS domain's four requests and the I/O service VS domain's
  four answers among its lines, its pause and its termination of the
  service among them, and the log judged whole, and the boundary
  checker. In the sub-agent's runs, the handoff's record, read after
  the run, showed hart 0's 15 steps and the owner's 43 passed, each
  read back. The unit's stop is shown by runs in M15-3f. No object or
  image of an accepted scenario changes in the monitor's commits.
- **M15-3e, the guest.** The plain guest builds with its device
  fragment and its I/O roles, and `kernel-repro` gives the same bytes
  twice; its 26 outputs equal their pins.

### The commits

The range is 25 commits over `42356c0a`: M15-3a's four, M15-3b's
three, M15-3e's five programs, M15-3c's five, M15-3d's six with the
trees between them, the words, and this record. The order differs from
the packages' letters in two places, each so that every commit builds:

- M15-3e's programs land before M15-3c, since they touch no file of
  the monitor's, and the trees that pair the guest with the monitor
  (the I/O service template, its three DTB rows, and their pins) land
  inside M15-3d.
- The trees land after the owner's part of the handoff: hart 0's part
  names the owner's entry, which the owner's part defines, and the
  build makes io-service's images from the commit that lists its
  trees.

| # | Package | Commit |
| --- | --- | --- |
| 1 | M15-3a | mvp: the platform description of io-service's machine |
| 2 | M15-3a | mvp: the platform description's check against the running machine |
| 3 | M15-3a | mvp: the platform targets in check, and their records in the bundle |
| 4 | M15-3a | mvp: NC-17's machine, io-service-edu, described and checked |
| 5 | M15-3b | mvp: the policy check's device class, v4 records, and Instance 4 |
| 6 | M15-3b | mvp: the policy check reads the platform description as built |
| 7 | M15-3b | mvp: the policy checker's A9 to A13 |
| 8 | M15-3e | mvp: the plain guest's device fragment (PCI, ECAM host, block, NVMe) |
| 9 | M15-3e | mvp: the plain guest's I/O roles (served VS domain, I/O service) |
| 10 | M15-3e | mvp: the I/O roles judge the head and a write answer's data |
| 11 | M15-3e | mvp: the I/O roles' actors (accesses, configuration writes, file page) |
| 12 | M15-3e | mvp: the I/O service's raw NVMe test driver (be.raw, be.nvme) |
| 13 | M15-3c | mvp: io-service's layout, BAR0's leaves, and the unit's exits |
| 14 | M15-3c | mvp: io-service's trees and descriptor entries |
| 15 | M15-3c | mvp: io-service's scenario and policy |
| 16 | M15-3c | mvp: io-service's policy check and its seeded defects |
| 17 | M15-3c | mvp: io-service's generation and the state of I32 derived |
| 18 | M15-3d | mvp: io-service's handoff, hart 0's part |
| 19 | M15-3d | mvp: io-service's handoff, the owner's part |
| 20 | M15-3d (the trees, with M15-3e's) | mvp: io-service's trees: the I/O service template and three DTB rows |
| 21 | M15-3d | mvp: io-service's route, exits, and stop |
| 22 | M15-3d | mvp: io-service's runs, their expected lines, and their capture rules |
| 23 | M15-3d | mvp: io-service's runs in the development bundle |
| 24 | words | mvp: the words of M15's first range: README, guide, and disclosure |
| 25 | evidence | planning: M15's evidence record, its first range |

### The re-proof points

The design's 7.2 asks for `./be model-check` at the ends of M15-3b,
M15-3c, and M15-3d, with stage 1's citations read again, and for
`./mvp/mvp verify` with every suite at M15-3d's end, before any record
is derived again.

- **`./be model-check`** passed at each end, in the clone where the
  package's work was done: M15-3b's on 2026-11-27 (22:31:58Z to
  22:34:05Z), M15-3c's the same evening (22:44:32Z to 22:46:36Z), and
  M15-3d's on 2026-11-28 (04:50Z to 04:54Z). Against the same gate at
  the base, only the changed policy checker's SHA-256 in the MVP
  inputs' record differs, and the differential's counts are M3's. Of
  the monitor's symbols that stage 1 cites, three change in text
  (`be_mvp_runtime_main`, `build_gstage`, `log_launch`), each inside
  `BE_MVP_IO_SERVICE` alone, which no accepted scenario's monitor
  compiles; the readings stand.
- **`./mvp/mvp verify`** ran with every suite on 2026-11-28, 08:51:23Z
  to 14:25:32Z (19,742 s, exit 0), on a scratch commit of M15-3a to
  M15-3d's content over `42356c0a` (tree `5ae91278`), with io-service's
  trees over the base's guest, against the records as they stood at
  `42356c0a`. Every suite's verdict is the M11 candidate's and the last
  run's: the sequences (55 symbols, 206 lines) and the target digests
  (13 files) pass against the records unchanged; WP 130 of 134 goals,
  18 of 24 mutants killed; CN 5 of 55; CBMC's Leaf A 336 properties, 22
  mutants killed; the ring 13,547 of 14,931; the near-limit list 4,419
  runs, 0 near, 265 crossed. Against the last run, two counts move at
  their time limits (one more near-limit run crossed; mutant m17 killed
  by two goals that reach their limit, where one did), as in earlier
  runs; no verdict changes (the plan's stop 8 does not apply).
- **The records.** Since M15-3a to M15-3d move neither record, the
  derivation at the signed commit that the design's 7.2 places after
  M15-3d would change only the commit that the litmus record names.
  M15-3e's guest moves one recorded symbol (`be_mvp_runtime_main`,
  GCC), as item 151 explains, and the guest changes again in M15-3f; so
  the record is derived once, at M15-4's candidate, from the last
  signed commit, before `verify` runs there (the design's third point),
  and until then the sequences check fails, as the README's open item
  153 says.

### The soft limits

The design's 7.4 sets the limits by kind; the responsible human re-set
three of them on 2026-11-28 (the design's D-Q2): the platform
description's generator and check from 2,000 to 3,000, the monitor from
2,500 to 3,000, and the guest from 1,200 to 1,800. At this range's end,
counted as the design counts from `5c4d9243`:

| Kind | Soft limit | Lines |
| --- | --- | --- |
| The monitor (`mvp/src`), C and assembly | 3,000 | 2,012 |
| M-mode code | 0 | 0 |
| The platform description's generator and its independent check | 3,000 | 2,354 |
| The policy checker's class and analyses | 2,500 | 2,123 |
| The scenario, descriptor, and tree generators | 1,500 | 1,102 |
| The harness | 8,000 | 3,416 |
| The guest: the programs and the kernel's fragment | 1,800 | 1,483 |

### The checks at this range

All on `l1` on 2026-11-28, each from a clean clone of the commit's tree,
by the checks' driver, one at a time, on CPUs 0 to 7:

- **`./mvp/mvp check`**, whole, at four commits:
  - the 7th, the last of M15-3b (15:55Z to 16:28Z, 118 QEMU runs in 122
    attempts);
  - the 12th, the last of M15-3e's programs (16:29Z to 17:02Z, 118 QEMU
    runs in 135 attempts);
  - the 20th, the first that builds io-service (17:02Z to 17:36Z, 118
    QEMU runs in 124 attempts);
  - the 24th, the last that changes code (17:36Z to 18:10Z, 121 QEMU
    runs in 126 attempts).
- **At the 24th commit**, beside its whole check:
  - the U-Boot rehearsal in QEMU (18:15Z to 18:20Z, 7 cases). Its first
    run (18:10Z to 18:14Z) stopped before its first case: the checks'
    driver had seeded U-Boot's binary and not its ELF, which the
    rehearsal reads beside it; with the ELF of the same build seeded, it
    ran again in the same clone;
  - `kernel-repro` (18:21Z to 18:22Z, 26 outputs identical). Its first
    start (18:20Z) ran nothing: the checks' driver had called it as a
    command of `./mvp/mvp`, which has none of that name; it is `make -C
    mvp kernel-repro`, as M11's gates ran it;
  - `./be model-check` (18:22Z to 18:25Z; its differential's line
    `BE_MODEL_DIFFERENTIAL: PASS instances=4 mutations=91 three_way=73
    two_way=22 comparisons=241`);
  - `./mvp/mvp evaluate` (18:25Z to 18:59Z: 893 of 893 images built
    again in the pinned evaluator image equal the host's). Its first
    start (18:25Z) stopped at once: the checks' driver had passed a
    firmware source on the host, which the evaluator's container does
    not see; with no variables, as M11's gates ran it, the evaluator
    takes the clone's own fetched source;
  - the CHERI check (18:59Z to 19:25Z: whole, with the 228 plain images
    of its default build equal to those of a reference build of the same
    commit, made apart);
  - the model's evaluator, `./be evaluate` (19:29Z to 19:31Z: the
    model's check in its pinned image, whose evidence records this
    commit's policy checker among its MVP inputs).
- **The accepted scenarios' outputs**: between the whole checks at the
  12th and the 24th commits, each of the 322 path-independent outputs
  that both list (the flat and boot images, the device trees, and the
  guest's files) is equal byte for byte. The 24th lists 11 more, all
  io-service's: its three guest device trees, new at the 20th, and its
  flat and boot images for each toolchain and its two partition trees,
  which the 20th builds and checks but does not yet list. Between the
  7th and the 12th, the 220 that differ are the guest's Image and init
  and the images that embed the Image. The ELF files, and the tables and
  records that bind their digests, name each clone's directory, and are
  not compared.
- **The text checks**: the release clone's code check of the range's
  code commits (the claim ledger's check, lint, the tool lock, the
  release scan, the text check, and the publication gate's audit), and
  its plan check of this record's commit, each passed on the final
  commits before the range was proposed.

### Departures and readings for review

- **The order** (above): M15-3e's programs before M15-3c, and the trees
  inside M15-3d.
- **No derivation after M15-3d** (the re-proof points, above): the
  records stand as signed until M15-4's candidate, and the sequences
  check fails from this range until then (item 153).
- **Steps folded.** The landed commits fold the steps that finished one
  another: the platform description's first four steps, and its check's
  two; the owner's entry's exact block test into the owner's part; the
  route's commit with the owner's unit state cleared before the
  handoff's first step, the owner's hart's Trust words, and the
  forbidden registers' comment. Each fold was checked against the
  steps' own final files.
- **NC-17's machine lands here**, with the rest of the platform
  description, though its test is M15-3f's.
- **The claim ledger's notes** gain one sentence for each pin that a
  commit moves, in that commit, and keep their earlier text.
- **Found on the way, and owed** (open item 154): M11's block rule in
  the image checker checks neither the test's sense nor its other
  register; M15's own rule for the owner's entry does.

## M15-3f: the second range

### Outcome first

M15-3f's exit (the design's 7.1) is "Each test passes, each control
fails, by the witness". At this range's last code commit:

- **The rows.** `mvp/scenarios/io-service/tests.json` declares 125 rows,
  74 tests and 51 controls. Each row is a test image of io-service,
  built with GCC, and one QEMU run of it under the boundary on
  `k3-like`; the seven tests whose image is a hostile monitor run on
  `k3-like-smepmp` too: 132 runs. A test's run passes when its witness
  holds: the changes that its attack must not make are absent. A control
  is its test with one protection left out, and its run passes when the
  change that the test forbids is there (its `lands`), or when the run
  ends as the row declares; that is how a control "fails by the
  witness". In the whole check at that commit (2026-12-01, 19:17Z to
  20:19Z) all 132 runs passed, in 132 attempts, and the three rows with
  a twin equalled their twins' counts.
- **The cases.** Of the design's 45 tested cases (5.1), 43 have rows.
  NC-1 and NC-2 are offline, and the first range's checks hold them:
  the platform check's mutation test, and the policy checker's seeded
  defects. Of 5.2's nine items, the judge applies items 1 and 4 (the
  handoff's order, and the state of I32 in force) to every io-service
  run whose handoff completes, io-service's own three rows among them;
  item 2 is offline (the platform check, A11's closure, and a seeded
  defect); items 3 and 5 to 9 have rows.
- **The witness.** After each io-service run, with the machine
  stopped, an oracle outside it reads the owner's unit state, the
  tables' extent, the IOMMU model's registers, both APLICs' words, the
  functions' configuration space, BAR0's registers, and each hart's
  `hgeip` and `mip`. `mvp/tests/check-io.py` judges the run from that
  record, the console, and the disk file: the unit's stop, the
  handoff's order, the state of I32 in force by an encoding of its
  own, the served blocks, and the row's witness or lands. Its self-test
  removes each rule in a copy, whose self-test must then fail.
- **What no row shows.** NC-13's read half and its own-address form
  (below). The cases that the design gives to the limit, drops, or
  calls not M15's have no row, as the design has it.
- **Nothing else changes.** The test code is compiled into the test
  images alone (`BE_MVP_IO_TEST`, and a define for each switch). Across
  the range's whole checks, the path-independent outputs of the images
  that are not test images (the flat and boot images, the device trees,
  and the guest's files, 333 of them) are equal byte for byte from each
  commit to the next, but at the two that change the guest. No M-mode
  code is added; no file of the firmware, the board's fragments, the
  wrapper, the Make controls, the tool lock, or the model changes; M8's
  pinned files and `mvp-layout.h` are byte for byte.

### The commits

The range is 20 commits, over the planning commits of the M17 plan, the
M16 plan, and the two analyses (H57 and H58), which change no file
outside `planning/`: the guest's test actions; the witness (the oracle's
reads and the judge); thirteen commits of rows, each with the test
switches that its rows need; the join to `check`, with the bundle; the
review's findings; the tools' own words; the words; and this record. The
work was written as 65 working commits; they land as 18, each a whole
step, and three corrections are moved back to the commit that they
correct (below).

| # | Commit |
| --- | --- |
| 1 | mvp: the I/O service's power-off, hold's events, a test write, vecs |
| 2 | mvp: io-service's witness: the oracle's v2 reads and the judge |
| 3 | mvp: io-service's test rows, their images, and their checks |
| 4 | mvp: io-service's test rows: the device's transfers and messages |
| 5 | mvp: io-service's test rows: the unit's stop, floods, a stale identity |
| 6 | mvp: io-service's test rows: a failed handoff and seeded device state |
| 7 | mvp: io-service's NC-17 rows, and two corrections of the judge |
| 8 | mvp: io-service's edu rows for NC-3 and NC-4, and further witnesses |
| 9 | mvp: io-service's hold rows at each way that the owner ends |
| 10 | mvp: io-service's unit bypassed by a transfer, and the owner gate |
| 11 | mvp: io-service's held request's receiver: NC-44's hgeip |
| 12 | mvp: io-service's hostile-monitor hooks at M11's sites, and OFF |
| 13 | mvp: io-service's hooks after the owner's stop (HOOK_LATE) |
| 14 | mvp: the owner's hart drives the function (DRIVE, DRIVE_PAUSED) |
| 15 | mvp: the buffer test: alt in one process, t-alt, c-alt, and UNMET |
| 16 | mvp: io-service's test rows join check, and the bundle holds their runs |
| 17 | mvp: io-service's judge and rows after the range's review |
| 18 | mvp: io-service's test tools' words say what the code does |
| 19 | mvp: the words of M15's second range: README, guide, and disclosure |
| 20 | planning: M15's evidence record, its second range |

### The re-proof points

The design's 7.2 names no point inside M15-3f; M15-3g re-runs the
proofs at 7.2's points, and the gates.

- **`./be model-check`** passed at the words commit, whose code is the
  last code commit's (2026-12-01, 17:47Z to 17:49Z; its differential's
  line `BE_MODEL_DIFFERENTIAL: PASS instances=4 mutations=91
  three_way=73 two_way=22 comparisons=241`). Of the monitor's symbols
  that stage 1 cites, four change in text (`be_mvp_dispatch`,
  `be_mvp_hart_main`, `be_mvp_runtime_main`, and `step`), each inside
  `BE_MVP_IO_TEST` or one of its switches alone, which no image but a
  test image compiles; the readings stand.
- **M8's pinned files** (the target digests' 13) and
  `mvp/src/mvp-layout.h` do not change in this range, nor does a file
  under `mvp/verify/`. `./mvp/mvp verify` was not run: no input of a
  proved leaf changes, and its sequences suite fails from the first
  range until M15-4's candidate (the README's open item 153), since
  the guest's Image moves the recorded `be_mvp_runtime_main` of GCC.
  This range changes the guest twice more (its first and its 15th
  commits), as item 153 foresaw; the litmus record is derived once, at
  M15-4's candidate.

### The soft limits

The responsible human re-set two more limits (the design's D-Q2): the
monitor's from 3,000 to 4,000 on 2026-11-30, and the harness's from
8,000 to 10,000 on 2026-12-01. At this range's end, counted as the
first range's table was, from `5c4d9243`:

| Kind | Soft limit | Lines |
| --- | --- | --- |
| The monitor (`mvp/src`), C and assembly | 4,000 | 3,611 |
| M-mode code | 0 | 0 |
| The platform description's generator and its independent check | 3,000 | 2,354 |
| The policy checker's class and analyses | 2,500 | 2,123 |
| The scenario, descriptor, and tree generators | 1,500 | 1,226 |
| The harness | 10,000 | 8,904 |
| The guest: the programs and the kernel's fragment | 1,800 | 1,613 |

Of the monitor's 3,611 lines, 1,599 are this range's, all of them test
code but five (an offset's name and the static assertion that binds it,
which add no byte to an image). The monitor passes 3,000 at the range's
eighth commit, and the harness 8,000 at its 13th; each message says so.
While the work was written, a counter that read only the added lines,
and so took 47 lines of comments for code, gave the monitor 3,658; the
stops were kept by that higher count.

### The checks at this range

All on `l1` on 2026-12-01, each from a clean clone of the commit's
tree, by the checks' drivers: each check alone on a set of eight CPUs,
up to three sets at once (CPUs 0 to 7, 8 to 15, and 24 to 31; a check
that runs the test rows never on the last, the slower cores, where the
rows' timing was never tried). The evaluator's container is bound to
no CPU set; it ran while other commits' checks ran on the other two
sets.

- **`./mvp/mvp check`**, whole, at each of the 18 code commits:
  - the 1st, the guest's test actions (18:12Z to 18:59Z, CPUs 24 to 31:
    121 QEMU runs in 126 attempts);
  - the 2nd (17:24Z to 18:11Z, CPUs 24 to 31: 121 QEMU runs in 131
    attempts);
  - the 3rd (18:59Z to 19:46Z, CPUs 24 to 31: 121 QEMU runs in 134
    attempts);
  - the 4th (15:49Z to 16:37Z, CPUs 24 to 31: 121 QEMU runs in 129
    attempts);
  - the 5th (20:19Z to 20:55Z, CPUs 8 to 15: 121 QEMU runs in 126
    attempts);
  - the 6th (15:02Z to 15:38Z, CPUs 0 to 7: 121 QEMU runs in 124
    attempts);
  - the 7th (15:02Z to 15:49Z, CPUs 24 to 31: 121 QEMU runs in 129
    attempts);
  - the 8th (16:37Z to 17:24Z, CPUs 24 to 31: 121 QEMU runs in 124
    attempts);
  - the 9th (19:46Z to 20:34Z, CPUs 24 to 31: 121 QEMU runs in 128
    attempts);
  - the 10th (16:28Z to 17:03Z, CPUs 8 to 15: 121 QEMU runs in 126
    attempts);
  - the 11th (20:24Z to 20:59Z, CPUs 0 to 7: 121 QEMU runs in 132
    attempts);
  - the 12th (15:51Z to 16:28Z, CPUs 8 to 15: 121 QEMU runs in 132
    attempts);
  - the 13th (17:40Z to 18:15Z, CPUs 8 to 15: 121 QEMU runs in 123
    attempts);
  - the 14th (15:15Z to 15:51Z, CPUs 8 to 15: 121 QEMU runs in 129
    attempts);
  - the 15th (17:03Z to 17:39Z, CPUs 8 to 15: 121 QEMU runs in 130
    attempts);
  - the 16th, the first whose `check` builds and runs the test rows
    (18:16Z to 19:17Z, CPUs 8 to 15: 121 QEMU runs in 126 attempts, and
    the test rows' 130 runs in 130 attempts);
  - the 17th (19:23Z to 20:24Z, CPUs 0 to 7: 121 QEMU runs in 128
    attempts, and the test rows' 132 runs in 132 attempts);
  - the 18th, the last code commit (19:17Z to 20:19Z, CPUs 8 to 15: 121
    QEMU runs in 128 attempts, and the test rows' 132 runs in 132
    attempts).

  At each, the image checker's mutation counts are 161, 165, 176, and
  208 (two-guests, te-poc, anchor, and io-service's own images), for
  each toolchain, as at the first range's end.
- **At the 19th commit**, the words, the last that changes a file under
  `mvp/`, in one clean clone, in this order, with the CHERI check in a
  clone of its own:
  - one whole check (16:39Z to 17:41Z: 121 QEMU runs in 126 attempts,
    and the test rows' 132 runs in 132 attempts);
  - the U-Boot rehearsal in QEMU (17:41Z to 17:45Z, 7 cases);
  - `kernel-repro` (17:45Z to 17:47Z, 26 outputs identical);
  - `./be model-check` (17:47Z to 17:49Z);
  - `./mvp/mvp evaluate` (17:49Z to 18:53Z: 1,683 of 1,683 images built
    again in the pinned evaluator image equal the host's, the test
    images among them);
  - the model's evaluator, `./be evaluate` (18:53Z to 18:55Z);
  - the CHERI check (18:55Z to 19:23Z: whole, with the 228 plain images
    of its default build equal to those of a reference build of the same
    commit, made apart).
- **The outputs across the range**: from each code commit's whole check
  to the next's, each path-independent output that both list (the flat
  and boot images, the device trees, and the guest's files; 333 before
  the 16th commit) is equal byte for byte, with these exceptions, each
  as designed:
  - at the 1st commit, against the first range's last whole check, 227
    differ: the guest's Image, init, and module, and the 224 flat and
    boot images that embed the Image or values taken from it;
  - at the 15th, 226 differ: the guest's Image and init, and the same
    224 images;
  - the 16th lists 374 more: the flat and boot images of the 123 test
    rows (369) and the five widenings' partition trees;
  - at the 17th, each of those 369 test images differs (the snapshot's
    mark is in every test image), six are new (the two rows that it
    adds), and no other output differs.

  The 18th commit's outputs and the words commit's equal the 17th's,
  all 713. The ELF files, and the tables and records that bind their
  digests, name each clone's directory, and are not compared.
- **The text checks**: the release clone's code check of the range's
  code commits (the claim ledger's check, lint, the tool lock, the
  release scan, the text check, and the publication gate's audit), and
  its plan check of this record's commit, each passed on the final
  commits before the range was proposed.

### The review

One independent review read the range's test code before it was
proposed: `check-io.py` whole, every other changed file by its diff
(the ledger's apart), and every row of the declaration. It found no
blocker and no major finding; in its words, no row, as declared, can
pass on today's images when it should fail. It made six findings,
three minor and three smaller, each a place where the judge or the
declaration's reader admitted more than it should: the state rule did
not compare the model's own fault interrupt, which the design's 4.6
has off; NC-32's and NC-33's rows served a termination where the
design names a pause; the reader admitted a control that lands
nothing, a test that witnesses nothing, and a snapshot rule with no
identity; a snapshot rule could hold on a snapshot that was never
taken; `DC` with a second stop point was not refused; and a register
that a run did not read counted as differing. All six are fixed in the
range's 17th commit; each changed rule has a case of the self-test that
fails without it.

### Departures and readings for review

- **The lift's list of test code** (the design's section 8, item 3) is
  read by its opening words, "each named in section 5". The 42
  switches are the kinds of test code that the list gives; where a
  row of section 5 needs one that the list does not name one by one
  (the canaries, receivers, and snapshots; the hooks on harts 0 and 1,
  and `OFF`; the seeded failures of the handoff and of the owner), it
  is read as covered. Each is compiled into test images alone.
- **A leaf control needs a widening.** The design has a control "give
  a guest a leaf"; under the boundary, that hart's profile refuses the
  access before the leaf can matter. So each of the five leaf switches
  has a widening: a test-only input of `tools/gen-partition.py` that
  widens that one hart's profile over exactly the leaf's extents,
  recorded in the descriptor's identity, and refused by any check that
  is not given it. Each of the four combinations is a row: neither
  (the test), the leaf alone (PMP refuses), the widening alone (the
  G-stage root refuses), and both (the control, where the access
  lands).
- **NC-13's read half, and its own-address form, have no row.** QEMU's
  NVMe model refuses a transfer whose address is its own BAR0, before
  any translation. The rows have the device write and read its
  configuration page and write its BAR0 through an alias; none has it
  read its BAR0, or aim a transfer at BAR0's own address. The design's
  limit (4.17) does not name this; M15-4's words must (open item
  155).
- **NC-47, and the log profile.** A handoff that fails after the
  barrier ends the run with the barrier's `:20` line, the terminal one
  at once after it, hart 0's `BE_MVP:FAIL boot`, and the unit's DETAIL
  line, and no `BE_MVP:07`. The log module admits that form for an
  image with an assignment unit, and `mvp/docs/log-profile.md` (4.5)
  gains a sentence for it. "Both rings empty" and "hart 1 in the
  firmware's wait loop" are not read as words: the expectation (no VS
  domain's line, no management call, the served VS domain's hart never
  started by M-mode's records) stands for them.
- **Counts, not times** (NC-31, NC-32; 5.2 item 5). "No hart's trap
  count changed" is shown by twins: a row and the same row with one
  message are compared on each VS domain's exits less its console read
  calls (the guest's console poll follows its own clock), with
  tolerance 0.
- **The pause under each flood** (NC-32, NC-33). The counts are
  compared at a termination, since a paused VS domain has no counts
  line; the pause is shown by two rows of its own.
- **Smaller readings of the rows.** NC-5's "pages beside BAR0" are
  loaded, not stored to, and the only other function present is
  00:00.0. NC-8's "canary page of the monitor's" is its boot-text page,
  whose canary is the flat image's own bytes. NC-44's outside event is
  raised at hart 2's READY line. NC-49's window is the admin completion
  queue's third entry. The owner's control of NC-25 gives it the
  tables' leaf alone, since the model's page and the tables together
  would be an eleventh PMP entry on hart 2; the model's page rests on
  NC-40's rows. The disk words of NC-3's rows are a "nothing landed"
  witness.
- **The hostile monitors.** A hook after the owner's stop (NC-3, NC-4)
  is refused as before it: PMP does not change; what the late rows add
  is the time of the attempt and the witness read after it. A control
  built with `OFF` keeps the boundary's build and io-service's tree
  and leaves the firmware's confine out, and the boundary judge calls
  its harts `unconfined`. NC-26's rows carry NC-25's invalidation,
  since the emulator's context cache would otherwise serve the old
  context whatever `ddtp` says.
- **The M-level halves** (NC-15, NC-28). A transfer or a message at
  hart 0's M-level interrupt file has no state witness, in the test or
  in its control: the file's pending bits cannot be read from outside
  M-mode. Those halves rest on the fault record alone.
- **A refusal's evidence** is the fault queue's records and the
  targets' contents, never the NVMe status: under this IOMMU model a
  refused transfer ends with status 0.
- **The drive** (NC-59, NC-60). The owner's hart drives the function
  from BAR0, before its stop and after it; the counts of fault records
  that its tests require (907) follow from the queue's size and from
  what each refused transfer leaves.
- **The buffer test** (5.2 item 7). The design had a parent's test
  writes beside a child's Reads; on the owner's one hart they never
  met, so the guest's `alt` is one process, each round one Read in
  flight while one test write is made. Whether a copy falls inside the
  device's writes is settled by when the emulator's threads run, so an
  attempt whose only finding is that no line mixed the two blocks is
  `UNMET`, which shows nothing either way, and is made again within
  the harness's bound. M11-7's "one attempt" for a run under the
  boundary so reads "one attempt, but for an unmet one"; a refused
  attempt under the boundary is still not made again. In the runs
  made while the test was written, no attempt in 131 was unmet, and
  none in this range's five runs of the rows (the whole checks of the
  16th to the 19th commits, and the evaluator's). A limit of the test
  under this emulator (open item 156).
- **Facts of the emulator that rows rest on.** Three controls work as
  they do because of QEMU v10.2.2's models (its NVMe model marks a
  vector used only once a queue is made with it; its IOMMU model takes
  a register write at the word's address and keeps a cached context);
  each is an order of that model, not a property of a device, and each
  is told where the row is declared.
- **The test images are GCC's, on `k3-like`**, with the seven Smepmp
  runs; no test image is built with Clang (open item 157).
- **The guest changes** in the first commit (the service's own
  power-off, `hold`'s event set-up, `vecs`, and the module's test
  write) and in the 15th (`alt`), so every plain image changes there,
  as at the first range's guest commits.
- **Whole checks before the join run no test row.** Until the 16th
  commit `check` neither builds nor runs the rows. Each row was run
  alone when it was written, and all of them together from the join
  on. Each landed commit's tree is that of the last working commit
  that it holds, the claim ledger apart, but for the files of a
  correction moved back (below).
- **Corrections moved back.** Three of the working commits corrected
  an earlier one and land inside it: the oracle words reader's three
  callers (with the reader's change, in the second commit); the words
  file of io-service's own rows (in the sixth, without which those
  rows cannot run there); and `io-test-check`'s prerequisite (in the
  16th). The working commits that only refreshed the claim ledger's
  pins are not landed: each pin moves in the commit that changes its
  file, with a sentence in its note.
- **The bundle grows.** With the test runs, the development bundle holds
  2,094 files in about 47 MB at the words commit, of which the test
  runs' records under `qemu/io-tests/` are 849 files in about 32 MB,
  most of that the oracle's reads of each stopped machine; M15-4's
  record of the gates will hold them too.
- **Found, and left.** The bundle does not hold the record of
  io-service's own image check, which the first range's rule writes
  (the README's open item 158); the check itself runs in `check`. Owed
  before M15-4's record of the gates.
