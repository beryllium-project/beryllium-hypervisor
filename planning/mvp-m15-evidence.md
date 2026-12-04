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

## M15-3g: the re-proof

M15-3g has no commit of its own: its run comes to the responsible human
with M15-4's range, whose section follows this one. The design's 7.1
gives M15-3g "The re-proof and the gates (7.2, 7.3)"; the gates are the
candidate's, in the next section. Once the build's last range was
signed, `verify` ran with every suite on its whole content, in the form
that 7.2 gives the run at M15-3d's end: at a scratch commit, with the
records derived in place, before any record is derived for the public
line (S3-C's stop (i)). It ran on 2026-12-01 and 2026-12-02, after the
second range's sign-off.

- **The tree.** One scratch commit over the signed tip `11c681b2`, in
  a clean clone. It held the proofs' records derived in place, and
  nothing else, and it was never pushed. From M15-3e on, the sequences
  suite fails against the public line's records (the MVP README's open
  item 153), so a run on those records would have stopped at its first
  suite.
- **The derivation.** Four files changed, each read line by line: the
  target digests' target line; in the record of sequences, the target
  line, the two ELF files' lines, and one symbol's line, GCC's
  `be_mvp_runtime_main` (two bytes longer: the guest's Image moves it,
  as item 153 says); that symbol's excerpt, whose four lines are each
  two bytes higher; and L1's header. The other 54 symbols' lines, the
  13 pinned files' digests, and every litmus test's program are the
  record's. The derivation's own checks passed: the sequences (55
  symbols, 206 lines), the litmus tool's self-test (31 cases), and the
  target digests (13 files).
- **The run.** `./mvp/mvp verify`, from 23:34:37Z on 2026-12-01 to
  05:03:10Z on 2026-12-02: 19,713 s, exit status 0, the tree clean
  after it. No other heavy work and no other container ran beside it;
  two documentation source checks of about 13 s each did, on other
  CPUs.
- **The verdicts** are M15-3d's run's and the M11 candidate's record's
  in every suite: sequences PASS (2 ELF files, 55 symbols, 206 lines);
  digests PASS (13 files); token-equal PASS (28 cases; the CN range of
  686 tokens); qualify PASS (6 of 9); litmus PASS (5 premises, each
  never); WP OPEN (130 of 134 goals; 18 of 24 mutants killed); CN OPEN
  (5 of 55 goals); CBMC on Leaf A SUCCESSFUL (336 properties); CBMC on
  the ring OPEN (13,547 of 14,931 properties); the near-limit list
  4,419 runs, none near, 265 crossed.
- **What differs, run by run** (the plan's stop 8). Against M15-3d's
  run, the last on this host, four of 32 record files: the ELF note
  (equal, since the records were derived in that clone); the litmus
  record's two digests, from the derivation; and, in two files, one
  qualification case of the WP arm, which is unproved in both runs,
  with one goal failed and two at their time limit where M15-3d's run
  had three at the limit. Against the M11 candidate's record, three
  files: the first two, with 265 crossed runs for 263; and two mutants
  of the WP arm, each killed in both records. Of the goals that kill
  m16, one, `D_E7`, is at its time limit where the candidate's run had
  it failed. m17 is killed by two goals at their time limits,
  `D_gpa_here` and `D_place_here`, where the candidate's record has
  `D_gpa_here` alone. No verdict changed.
- **Reading.** M15-3e and M15-3f change no file that the target
  digests pin, and no litmus test's program. Of the 55 recorded
  symbols one is two bytes longer, and the four lines of it that L1
  mirrors are the same instructions, two bytes higher. The records
  that this run derived are scratch: the public line's are derived
  once, at the candidate, in the next section.

## M15-4: the words and the gates

### Outcome first

M15-4's exit (the plan's section 9: "The gates pass at one candidate")
is met: the nine gates passed at one candidate, with the board's own
gate beside them.

- **The candidate is one tree,
  `c1ab1ee8774270d632934961ba7e092bebb112a1`:** the tree of exact commit
  `4a0bf3ba43b41dc496026b23d7f6503e4dc210ae`, as that commit was when
  the gates ran, before any sign-off. The nine gates that the plan's
  section 9 lists ran at it, each from a clean clone, from 17:23Z on
  2026-12-03 to 01:32Z on 2026-12-04, and the board's own gate beside
  them, as the design's 7.3 asks ("The gates at the candidate", below).
- **The proofs' records at the candidate** are derived from the signed
  `11c681b2`, the tip of M15-3's second range, since no path that they
  bind changes in M15-4. The range stands two commits above it, on the
  public `main` of 2026-12-03, whose two commits (the page of Model 0.3
  and the disclosure's section for it) change no such path either: of
  the 55 recorded symbols one changes, GCC's `be_mvp_runtime_main`, and
  the records are those that M15-3g's run read, but for the two ELF
  files' own digests. The MVP README's open item 153 is closed by the
  result's commits, after the gates.
- **The claim's page**, `mvp/docs/claim-device.md`, holds the clause and
  its required limit: the design's 4.17, with the clause's last
  statement narrowed and eight sentences added to the limit. The
  responsible human decided on 2026-12-02 that the statement is narrowed
  and that the limit gains sentences on six subjects. Seven of the eight
  are on those subjects; the eighth is not, and one of the seven is
  wider than its subject ("The claim's page and the ledger's third set",
  below). The claim ledger holds the page as a third set. The result's
  second commit, the range's sixteenth, has the page and the set name
  the candidate's tree, and the set's claim rows cite the gates' record
  by its `MANIFEST.sha256`. From that commit the ledger's check holds
  the clause's five counts to that record's totals, which are:
  `requests=73 messages=20 boots=77 stops=2 attacks=8 apart=7`.
- **The counts** count a unit only where a witness outside the machine
  could tell a refused access from one that landed. Set apart are
  7 tested accesses, in three kinds, each named by the
  limit ("The claim's counts", below). That each counted unit has a
  rule that reads its target and a control that lands the same access
  was read unit by unit, at this declaration; no tool checks it ("The
  audit of the counted units", below).
- **The tools that the claim needs**, six commits: one case of the card
  tool's self-test worded again, which a record of the gates had
  refused; the judge's strict reads, the list of the design's cases
  that every reader of the test declaration but one holds it to, the
  judge's removal test corrected, and the buffer test's control counted
  only within its test's rounds; further candidate sets in the claim
  ledger; the counter of the clause's units, with the units that it
  sets apart; the counts' record and io-service's own image check's
  record in the development bundle, which checks the first and reads
  the declaration through the judge's loader; and the ledger's check of
  each count of a set's page against the gates' record.
- **The words:** the claim's page, the ledger's set and its rendering,
  and the guide's section 12 (and one sentence of its section 3); the
  README; the glossary; the hardware roadmap's lines on the first
  device path; the roadmap; the planning index and the navigation; and
  the AI-assistance disclosure's section 27, in two parts. The README
  and the planning pages come in two states: what lands before the
  candidate is true at the candidate, and the lines that speak of the
  result land with the result.
- **One review round** of the tools' and the words' commits: fifteen
  findings, all taken; its fixes were read line by line, with faults
  seeded by their reader ("The reviews", below).
- **A correction of the second range's record:** its sentence on the
  judge's removal test described a test that could not fail ("A
  correction of the second range's record", below). No rule was left
  uncovered, and no run's verdict changes.
- **The harness kind's soft limit** was re-set from 10,000 to 11,000 by
  the responsible human on 2026-12-03 ("The soft limits", below).

It is emulation: nothing ran on a board. The claim speaks of each
tested request, message, boot, pause or termination, and attack, and is
read with its required limit. MVP 1.0's claim and the M11 candidate's
do not change, and the released images have no device path.

### The commits

The range is seventeen commits over `829f5204`, the public `main` of
2026-12-03: the tools, each a whole step; the words, as they are true
at the candidate; the disclosure's first part; the candidate, which
holds the proofs' records; and, after the gates, the records, the
candidate named, and the result.

| # | Commit |
| --- | --- |
| 1 | mvp: the card tool's self-test names no identity variable before a colon |
| 2 | mvp: io-service's judge: strict reads, the design's cases, two controls |
| 3 | mvp: the claim ledger takes further candidate sets |
| 4 | mvp: io-service's judge counts the claim's units from a check's runs |
| 5 | mvp: the bundle holds io-service's image check and the claim's counts |
| 6 | mvp: the claim ledger holds a clause's counts to the gates' record |
| 7 | mvp: the first device path's claim, its ledger set, and the guide |
| 8 | mvp: the README for M15-4: the claim, the tools, and the open items |
| 9 | planning: the glossary's rows for M15's claim and the accepted pages |
| 10 | planning: the hardware roadmap's lines on the first device path |
| 11 | planning: the roadmap's position at M15's last work package |
| 12 | planning: the index's entries for the pages accepted since 2026-12-01 |
| 13 | docs: the disclosure's section 27 (M15-3g and M15-4, to the candidate) |
| 14 | verify: the proofs' records at M15's candidate (item 153). **The candidate** |
| 15 | The three records of the gates at the candidate |
| 16 | The candidate named: the ledger's set names its tree and cites its record, with its counts; the claim page's section on the candidate; the README's result lines |
| 17 | The result: this page's last sections, the result page, the planning pages' result lines, and the disclosure's second part |

This record names the range's commits by their place in it: their
IDs change when the responsible human signs them off. The candidate
alone is named by its ID as it was when the gates ran, since the
records hold that ID, and by its tree, which a sign-off on the same
`main` keeps.

The first mends a line of a signed tool (M11-B's), so it comes first,
on its own. The second holds four changes of the judge, among them the
removal test's correction, since each later one changes lines that an
earlier one added. The tools were written as working commits, and the
review round's fixes as seven more; each fix lands in the commit of
the file that it changes, so that the six commits are each a whole step
and the sixth's tree is the tools' last. The claim's page and the
guide's section link each other, so they come in one commit. The
candidate's commit holds the proofs' records derived again, with the
ledger's two pins on them, and nothing else. The planning pages'
lines that link to the result page land in the last commit, since the
documentation's source check refuses a link to a page that does not
exist; the README's result lines land in the sixteenth.

Who wrote what, and with which tools, is the AI-assistance
disclosure's section 27. Every line of the tools and of the words'
drafts was read before it landed.

### The checks at each commit

**Each of the six code commits** had one whole `./mvp/mvp check` from a
clean clone of its tree, on 2026-12-03, under a umask of 022. They ran
two or three at a time, each on a set of CPUs of its own (0 to 7, 8 to
15, or 24 to 31), after a whole check on the efficiency cores, 24 to
31, had passed with every test row at its first attempt (03:11Z to
04:29Z). Each passed, and each clone was clean after it:

| Commit | CPUs; from, to (UTC) | What the check showed |
| --- | --- | --- |
| 1 | 0 to 7; 09:57:52Z, 11:00:12Z | 121 QEMU runs in 125 attempts; the test rows' 132 runs in 132; the six sessions; the twins 3 of 3; the judge's self-test 297 cases (the signed judge's); the card check's five outputs (the card image, its description, the environment in two forms, the firmware's FIT) byte for byte those of the last whole check before it, whose `mvp/` tree was this commit's parent's |
| 2 | 24 to 31; 09:57:55Z, 11:18:52Z | 121 in 137; 132 in 132; the judge's self-test 327 cases, an unchanged copy 320, the removals failing 4 (stop), 15 (order), 19 (state), 3 (blocks), 43 (row), and 8 (the list's rule); `t-alt` `mixed=90`, `c-alt` `refused=5/96` |
| 3 | 0 to 7; 11:11:48Z, 12:16:31Z | 121 in 132; 132 in 132; the ledger's self-test `mutations=36 variants=8 candidate_mutations=64 candidate_variants=17`; `t-alt` 89, `c-alt` 1/96 |
| 4 | 0 to 7; 12:41:08Z, 13:46:25Z | 121 in 130; 132 in 132; the judge's self-test 393 cases, an unchanged copy 385, the removals failing 4, 15, 19, 3, 43, 9 (the list's rule), and 13 (the list's units apart unheld); `t-alt` 96, `c-alt` 3/96; the counter, run by hand on this check's runs: `requests=73 messages=20 boots=77 stops=2 attacks=8 apart=7` |
| 5 | 24 to 31; 12:41:12Z, 14:04:16Z | 121 in 123; 132 in 132; the counts' record, made by the evidence recipe and bundled: `requests=73 messages=20 boots=77 stops=2 attacks=8 apart=7`; the bundle's self-test 167 of 167; `t-alt` 84, `c-alt` 11/96 |
| 6 | 8 to 15; 13:18:50Z, 14:23:58Z | 121 in 128; 132 in 132; the ledger's check 18 checks, the tie among them, with no count to hold (the claim's page comes in the next commit); the ledger's self-test `mutations=36 variants=8 candidate_mutations=82 candidate_variants=19`; the counts' record as the fifth's; `t-alt` 86, `c-alt` 7/96 |

In each, the six sessions passed, the twins' step passed its three
rows, no test row had an unmet attempt, and the ledger's check passed
(17 checks; 18 at the sixth). Each check lists 1,683 outputs. The same
1,280 of them are equal in all six checks, and in the first they equal
the last whole check's before the range; the other 403 (202 ELF files,
194 JSON files, and 7 digest lists) name the build's directory or the
commit.

**The six commits of words, and the disclosure's**: the release clone's
text checks and the documentation's checks, each commit against its
parent: each passed on 2026-12-03. The commits were built three times,
and each changed commit was checked each time: first (14:04Z to 14:31Z);
the six from the README's on again (14:53Z to 15:14Z), after one
sentence of the README's item 153 and two of the disclosure's changed;
and all seven again (15:57Z to 16:12Z), after the result's review round.
The claim ledger's self-test passed at the claim's page's commit each
time that commit was built. Then, on the commits as they are proposed:
the code check of the six code commits as a range (16:22Z), and the
documentation's checks and the text checks of the thirteen as a range
(16:24Z). At the first cut, that last check had stopped once at its text
check, on a recipe line of `mvp/tools.mk` that pipes into a shell
utility whose name is also one of the claim's forbidden phrasings; the
code check's rule for that utility was given to this check too, and it
passed. **The candidate's commit:** the release clone's code checks,
without the documentation's (the commit changes two digests and two note
sentences of the ledger's rendering, and no other page), passed at
16:44Z; the gates (below).

**The result's three commits:** the release clone's text checks and
the documentation's checks on each; and one whole `./mvp/mvp check` at
the last commit's tree, from a clean clone, before the result was
presented, as the plan's section 9 and the design's 7.3 ask. The three
commits' messages have their times and counts: a page cannot hold the
result of a check of the tree that it is part of.

The accepted scenarios' outputs against the second range's last whole
check, by path-independent output: all 713 are in the candidate's
`check` with the digests of that check; none differs, and neither list
has an output that the other lacks. M15-4 changes no image, the test
images among them.

### The claim's page and the ledger's third set

- **The page** is "the single statement of the claim for the M15
  candidate". It is beside the release's claim, `claim.md`, and the M11
  candidate's, `claim-boundary.md`, and changes neither. Its two
  blockquotes are the clause and the required limit; its section "Where
  these words differ from the design's" lists the narrowed statement and
  the eight added sentences, each with why. Against the design's 4.17 at
  `11c681b2`, by a script: the clause differs in the one narrowed
  statement and in nothing else, and the limit holds the design's
  thirteen sentences, unchanged and in order, and the eight. Run again
  on the page at the candidate: the clause differs by the words "the
  canaries in" alone, and the limit's twenty-one sentences are the
  design's thirteen, in order, and the eight.
- **The eight sentences and his decision.** His decision of 2026-12-02
  named six subjects for the added sentences: what the witness reads of
  the served VS domain's memory; a run that fails after the unit is
  exposed; hart 0's M-level interrupt file, which nothing outside M-mode
  reads; NC-13's two forms; the evidence's own trusted tools; and the
  test images' toolchain and machine rows. Seven of the eight sentences
  are those subjects: the run that fails has two, one for a failure in
  any other way than the owner's, and one for a stop that does not
  complete. The eighth, "No read of the machine checks …", on the
  fields of the platform description that its offline check lists as
  ones that its reads cannot show (fifteen, in
  `tests/check-platform.py`, of which it names seven), he did not name:
  it was drafted beside the sentence on the evidence's trusted tools.
  And the sentence that began as the one on hart 0's M-level file is
  wider since the review round and the audit, below: "The clause's
  counts leave out the tested accesses …" names every tested access
  that the counts leave out, in four groups and with no total, so that
  it reads the same whatever the counts; among them two reads of other
  interrupt files and two single units. The sign-off of the range
  decides the page as it stands.
- **The set** is named `M15 candidate`. Its seven claim rows, `M15-C01`
  to `M15-C07`, are the clause's parts in order: the setting, the
  requests, the messages, the interrupts, the boots, the pauses and
  terminations, and the attacks. Each names its methods: emulation and
  the semantic checker for each, and the adversarial test for each but
  the setting and the boots. At the candidate they cite 17 files of the
  tree, 36 times, each by SHA-256, and no gates' record. Its 21
  non-claim rows, `M15-N01` to `M15-N21`, are the limit's sentences.
  The ledger's tool holds it to every rule of the second set, the M11
  candidate's, and checks each set apart: no text of one names a row
  of another.
- **The ledger's check at the candidate:**
  `BE_MVP_CLAIM_LEDGER: PASS checks=27 claims=58 boundary=18`, with
  `candidate=M11 candidate_claims=10 candidate_non_claims=17` and
  `candidates=M15 M15_claims=7 M15_non_claims=21`.

### The candidate's proof records

The design's 7.2 has the litmus record derived again at M15-4's
candidate, and `verify` run there as one of the gates. Both records
were written in the candidate's commit, from the signed `11c681b2`, the
tip of M15-3's second range, whose `mvp/src`, `mvp/Makefile`, and the
other inputs that the litmus record binds equal the candidate's, from
the build of a clean clone at the candidate's parent. M15-4 changes
none of the paths that they bind, so they hold for the candidate's
tree as for that commit's; `verify`'s sequences and digests suites
check it at the gates.

- **They name a signed commit**, `11c681b2`: the design's 7.2 has the
  records derived at the responsible human's signed commit, "never at
  an unsigned one". The range's base, two commits above it, changes no
  path that they bind.
- **The excerpt of GCC's `be_mvp_runtime_main`**, whose four lines are
  found again by their role in the function (a tool that refuses a role
  that is not unique), and L1's two GCC addresses and that symbol's
  digest: each of the four lines is 2 higher, the two calls with new
  offsets and the two stores with their encoding; `litmus.py --write`
  then records 55 symbols, of which that one's size and digest change
  (`0x1012` bytes at `0x1_0207_b620`), and `--check-sequences` passes on
  the build (2 ELF files, 55 symbols, 206 lines), as does its self-test
  (31 cases).
- `mvp/verify/target-digests.txt`, written with the frozen
  specification's export: its target line alone changes, and
  `digests.py --check` passes (13 files).
- **Against M15-3g's derivation** at the same target: three of the four
  files are that derivation's byte for byte, and `sequences.txt` differs
  from its own in the two ELF files' digests alone (only the two ELF
  files' own digests, which name the build's path, may differ).
- **The claim ledger's two pins on the litmus files**, rows C-54 and
  C-56, each with a sentence in its note: each pin is its file's digest,
  and the ledger's check passes (27 checks).

### The gates at the candidate

Each gate ran from a clean clone of
`4a0bf3ba43b41dc496026b23d7f6503e4dc210ae`: one at a time, in the plan's
order, as a transient service on `l1` (CPUs 0 to 7), behind an empty
environment; the board's own gate after `check`, in the same clone, with
the vendor's published files read by path, each against its pin; the
CHERI check in a second clean clone, whose local `main` was the
candidate, so that its plain reference was the candidate itself; and the
two evaluators in their pinned images. The driver stops at the first
gate that fails; none did.

| Gate | When (UTC) | Result |
| --- | --- | --- |
| The tool lock | 17:23Z on 2026-12-03 | PASS: 33 roles, and a closure of 259 packages |
| `./mvp/mvp check` | 17:23Z to 18:23Z on 2026-12-03 | PASS: 121 QEMU runs in 131 attempts, `io-service`'s own three among them; the test rows' 132 runs in 132 attempts, no attempt unmet; 6 sessions; the twins' step, 3 rows; the counts' line; the bundle, 2,121 files and 1,683 images; the ledger's 27 checks |
| `./mvp/mvp evaluate` | 18:23Z to 19:24Z on 2026-12-03 | PASS: 1,683 of 1,683 outputs identical between the host's build and the pinned evaluator's |
| The U-Boot rehearsal | 19:24Z to 19:29Z on 2026-12-03 | PASS: 7 cases in 7 attempts |
| `kernel-repro` | 19:29Z to 19:30Z on 2026-12-03 | PASS: 26 outputs identical in two builds |
| `./be model-check` | 19:30Z to 19:32Z on 2026-12-03 | PASS: the proofs, the reports, and the differential (4 instances, 91 mutations, 241 comparisons) |
| The model's evaluator | 19:32Z to 19:34Z on 2026-12-03 | PASS |
| The CHERI check | 19:34Z to 19:59Z on 2026-12-03 | PASS: its three parts, in 1,524 s; the 228 plain images of its default build equal a reference build's of the same commit |
| `./mvp/mvp verify` | 19:59Z on 2026-12-03 to 01:32Z on 2026-12-04 | PASS, in 19,963 s: every suite's verdict is M15-3g's run's and the M11 candidate's record's; five prover runs of the WP arm ended otherwise than in M15-3g's run, each at or inside its time limit, and no verdict changed |
| Beside them: `./mvp/mvp k3-board-gate` | 18:23Z on 2026-12-03 | PASS: 9 steps, 38 outputs; nothing ran on the board |

- **`check`:** the ordinary suite's 121 QEMU runs in 131 attempts,
  `io-service`'s own three among them, each at its first attempt; the
  ten boots that were refused and made again, which the firmware had
  made on a VS-domain hart, were of seven runs, each with the boundary
  off (85 of the 121 runs are under the boundary). The test rows' 132
  runs in 132 attempts, none refused and none unmet: the buffer test
  passed at its first attempt with 88 mixed lines of its 96, and its
  control ended in hart 0's refusal at its second round. The six
  sessions in six attempts; the twins' step, 3 rows; the judge's
  self-test (393 cases, with its seven removals), the bundle's (167 of
  167), the card tool's (207), and the ledger's
  (`mutations=36 variants=8`,
  `candidate_mutations=82 candidate_variants=19`). The counts' line: 73
  requests, 20 messages, 77 boots, 2 pauses and terminations, 8 attacks,
  and 7 units apart. The bundle, 2,121 files and 1,683 images; and the
  ledger's check, 27 checks, with the set's five counts still written
  `[n]` and no record cited, as the candidate has them.
- **`evaluate`:** 1,683 of 1,683 outputs built again in the pinned
  evaluator image equal the host's, `io-service`'s images and the test
  rows' among them; the evaluator's own `check` there passed (121 QEMU
  runs in 127 attempts; the test rows' 132 runs in 132 attempts; the
  same counts' line).
- **The board's own gate** checks the vendor's published files against
  their pins and then, in nine steps from the outputs of the same
  tree's `check`, makes and checks the board's firmware, trees, images,
  and card images; nothing runs on the board. It runs because the
  board's images change with the guest's Image (the design's 7.3):
  `BE_MVP_K3_GATE: PASS steps=9 images=38`.

### `verify` at the candidate

`./mvp/mvp verify` ran last, in the gates' clone, on the records that
the candidate's commit holds: from 19:59:57Z on 2026-12-03 to 01:32:40Z
on 2026-12-04, 19,963 s, exit status 0, the tree clean after it.

- **The verdicts** are M15-3g's run's and the M11 candidate's record's
  in every suite: sequences PASS (2 ELF files, 55 symbols, 206 lines,
  and the two ELF files' own digests equal to the record's, since the
  records were derived at the gates' own path); digests PASS (13
  files); token-equal PASS (28 cases; the CN range of 686 tokens);
  qualify PASS (6 of 9); litmus PASS (5 premises, each never); WP OPEN
  (130 of 134 goals; 18 of 24 mutants killed); CN OPEN (5 of 55 goals);
  CBMC on Leaf A SUCCESSFUL (336 properties); CBMC on the ring OPEN
  (13,547 of 14,931 properties); the near-limit list 4,419 runs, none
  near, 264 crossed.
- **What differs, run by run** (the plan's stop 8). Against M15-3g's
  run, six of 32 record files:
  - the near-limit count, 264 crossed runs for 265;
  - the litmus record's digest of the sequences record, which now
    names this build's two ELF files;
  - one qualification case of the WP arm, in two files: unproved in
    both runs, with three goals at their time limit where M15-3g's run
    had one failed and two at the limit (M15-3d's run had three);
  - three mutants of the WP arm, each killed in both runs. m14 is
    killed here by a third goal at its time limit, `D_place_here`,
    beside the two of M15-3g's run. Of the goals that kill m16, one,
    `D_E7`, failed here where it was at its limit. m17 is killed by
    `D_gpa_here` alone, at its limit, where M15-3g's run had
    `D_place_here` at its limit too. Those three goals account for the
    count: one more run at its limit, and two fewer;
  - one vacuity case of the WP arm, the one whose postcondition must
    stay unproved: it is unproved in both runs, its one open goal at
    its time limit here where it failed there.

  Against the M11 candidate's record, the same six files: the ELF note
  (equal here, path-dependent there) and 264 crossed runs for 263; the
  litmus record's two digests, the sequences record's and L1's, from
  the derivation; the same qualification case and the same vacuity
  case, each as against M15-3g's run; and m14's third goal. m16 and
  m17 are as that record has them. No verdict changed.
- **Reading.** Each difference is a digest that follows from the
  derivation, or a prover run of the WP arm that ends at its time limit
  in one run and inside it in another. Such runs have moved in each of
  this host's runs since the M11 candidate's. The vacuity case's goal
  had failed, in 55 s to 74 s of its job, in the six earlier records
  that are kept from this host; under the earlier limit of 60 s it had
  ended at the limit (the CHERI integration's record). No verdict, no
  count of goals proved, and no count of mutants killed changed, so the
  plan's stop 8 did not apply. What ran beside this run is under
  "Departures and readings for review", below.

### The claim's counts

The counts' record is `host/records/io-counts.txt` in the gates' record.
In `check`, where the build has io-service, the evidence recipe first
runs the judge's counter (`tests/check-io.py counts`) on the test rows'
runs and on io-service's own runs, and stops where the counter fails;
the development bundle requires the record, copies it, and names its
last line on `bundle.txt`'s `io_counts=` line. The bundle holds it to
three things: its head is this tree's (the schema, and the SHA-256 of
the declaration, the list of the design's cases, the platform
description, and the test header); each run that one of its lines names
is an attempt of the bundle that passed; and its last line is the
counter's PASS line with its six totals. Its head then says in eight
comment lines what a unit is and what is apart. Then come, run by run,
each unit, with its count, row, run, and the design's cases of that row;
the units apart, each with a word for its reason; and a `none` line for
each test run that gives no unit but its boot, with the counts that its
cases feed, or that they feed none. Then a line for each count, and last
the totals:
`requests=73 messages=20 boots=77 stops=2 attacks=8 apart=7`.

The counter reads its inputs strictly: a suite's summary names each
run once and ends in its PASS line over them all; every declared run
passed, and io-service's own runs are exactly those that the harness
makes of it (each row of its machine with GCC and Clang, the Smepmp row
with GCC alone), each with its order rule run; each run's judge's
record names its row, and an own run's names none; and no row's
records rules of one device name one cause at one page twice, and no
page is the target of a message and of a transfer.

**The ledger's check of the counts.** Each set's clause is read for
"each of N tested" with one of the five kinds, once each and in the
clause's order. Each N is `[n]` while no claim row cites a file of a
gates' record. Once one does, one claim row must cite that record's
`MANIFEST.sha256`, so that a digest of the ledger binds the record's
files, and each N must be its kind's total on the last line of the
record's counts' record, which must open with its schema, end in its
PASS line, and hold as many unit lines of each kind as its total.

One unit of each is counted only in a run that passed, never a
control's. Each test with a hostile monitor runs twice, with plain PMP
and with Smepmp, and each run counts, judged by the same witness; its
controls run with plain PMP alone.

- **Requests:** in a test row whose cases feed this count, one entry of
  the row's `records` rule: one refused access of the assigned
  function's, of one kind (a read or a write) at one page, which the
  judge found in the model's fault queue as read after the stop. A
  transfer that leaves many records, or a flood, counts once, so the
  count is a lower bound of the requests made.
- **Messages:** the same, where the page is a message's target: the
  address of one of the row's `msi:` actions, or, under `DRIVE` and
  `DRIVE_PAUSED`, one of the drive's four files.
- **Boots:** one run whose judge's `order` rule passed: each run of a
  test row whose handoff does not fail on purpose, and each of
  io-service's own runs in the ordinary suite. The seven rows whose
  handoff fails on purpose (NC-47's four, and the three `edu` rows)
  give none.
- **Pauses and terminations:** one run of `t-hold` or `t-hold-pause`,
  whose outside event is raised at the owner's report of its
  termination or its pause, and whose judge's record holds the unit's
  stop done: the row's witness then shows that the function did nothing
  after the report. The judge's `stop` rule reads the unit's state at
  the end of a run, which shows that the stop was done, not that it was
  done before the report; so the other rows of those cases give no
  unit.
- **Attacks:** one run of a row of the design's 5.2, item 8, or of
  NC-10, whose witness holds the `canary` rule: `t-act`, the six
  `t-attack-` rows, and `t-dma-g`.

**Apart, and in no count:** 7 units, in three kinds, each
named in the record with a word for its reason, and each named by the
limit's sentence on what the counts leave out. Each rests on the
model's record of its refusal alone.

- **At an M-level interrupt file**, by a rule of the counter: here
  hart 0's (`file-h0-m`): `t-dma-e`'s two transfers there (NC-15), a
  read and a write at `0x24000000`, and `t-msi`'s message there
  (NC-28). Nothing outside M-mode reads that file.
- **A read of any interrupt file**, by a rule of the counter:
  `t-dma-e`'s two transfers that would read hart 1's guest interrupt
  file 1 (`0x28009000`, `file-h1-g1`) and hart 2's S-level file
  (`0x28010000`, `file-h2-s`), each an NVMe Write of a disk block from
  that page. An interrupt file answers every read with zeros (the
  emulator's `riscv_imsic_read()`, QEMU `v10.2.2`,
  `hw/intc/riscv_imsic.c:262-283`), which the blocks that they would
  fill hold already, so no witness tells a read that landed from one
  refused. The same row's writes into those files stay counted: a write
  there makes an interrupt pending, which the witness reads.
- **Listed in the list of the design's cases** (`tests/io-cases.json`,
  its key `apart`), each with its row, kind, cause, address, a word for
  its reason, and why. `t-dma-i`'s Read at `0x118103050` (`unread`):
  no rule of its row reads its target, the model's command queue from
  its tail on, since the judge's every-run state rule reads the queue's
  head and tail and no slot of it. `t-msi`'s message at `0xc002000`
  (`delegated`): the M-level APLIC's port for messages, where the
  firmware delegates the source that the message names, with sources 1
  to 96, to the S-level APLIC (the platform description's entry
  `aplic-m`), and the emulator's APLIC makes nothing pending for a
  delegated source (`hw/intc/riscv_aplic.c:273-276`), so the M-level
  APLIC's pending bit reads 0 whether the message is refused or passed,
  as in its control. Wherever the judge loads the declaration, it holds
  each entry to exactly one unit of a test row that no rule sets apart
  already, of its kind and fed by a case of its row, so a stale entry
  stops every `make` in `mvp/` whose build has io-service.

**NC-33 feeds no count.** Its two rows, `t-refused` and
`t-refused-pause`, test the fault queue's overflow and the silenced
interrupts; they flood the fault queue, and no rule of theirs reads the
target of their refused writes. The list's entry for NC-33 feeds no
count, so each of their runs is a boot and a `none` line. A refused
write at that page is counted where it has a witness and a control
(`t-dma-f`, NC-16).

**Tested, and in no count** (each named in the record): requests inside
the reach (5.2, item 3); the `edu` rows (NC-17, and NC-3's and NC-4's
`edu` forms), whose requests are not the assigned function's; the
failed handoffs (NC-47); the configuration space (NC-5, NC-6, NC-35 to
NC-40); the hostile monitors' stores at the state of I32, beyond their
transfers (NC-22, NC-24 to NC-26, and those monitors' forms of NC-3
and NC-4); the interrupt file's page (5.2, item 9);
persistent state (NC-55, NC-56); the buffer test (5.2, item 7); an
earlier holder's state (NC-34, NC-44 to NC-46); the floods' effects
(NC-32, NC-33, shown by the twins' step); and the stop at a shutdown
and at a failure (5.2, item 6). The clause's statement on delivery has
no count.

**Derived again from the record alone**, in a checkout of the
candidate's tree, by the command that the claim's page gives: done at
01:35Z on 2026-12-04, in the gates' clone, on the record as it is
committed: its output equals the record's `host/records/io-counts.txt`
byte for byte (256 lines).

#### The audit of the counted units

The counts rest on more than the counter checks. A unit counts only
where a witness outside the machine could tell a refused access from
one that landed: a rule of its row reads its target, and a control
lands the same access. The counter reads neither: it counts each
declared record that the judge found in a run that passed. So, after
the review round's first changes, each of the 95 units that then stood
as counted, 74 requests and 21 messages, was read unit by unit, at
this declaration, on 2026-12-03 (the disclosure's section 27 says by
whom). The units were those of the whole check of 2026-12-02 at the
tools' last commit before the review, whose two suites were kept.

**What was read, for each unit:** the action that makes it (the row's
NVMe action whose range holds the page; in the drive rows, the owner's
hart's transfers and the four files of the test header; in
`t-hook-g1`, `DRIVE_READ`'s one Read); the rule of its row's witness
that reads the target (`memory` and `canary` read the stopped machine's
memory, `sink` the disk's block that a Write would fill, `word` a
register as the oracle read it), or the judge's every-run state rule;
and its control (`control_of`), with the rule of the control's `lands`
that shows the same access landing.

**What it found.** 92 units had both. Three did not, and each was
answered:

- **`t-dma-i`'s Read at `0x118103050`** (NC-14, NC-25): no rule of the
  row reads its target. The handoff leaves five commands in the
  model's command queue (its head and tail both 5), and the Read's 512
  bytes would fill slots 5 to 36. The row's rule that the head is 5
  holds whether or not a slot changed, and the state rule reads no slot.
  Its control does show the Read landing: the queue's head moves past
  slot 5 with no error only for a known command, which only that Read
  puts there (`riscv_iommu_process_cq_tail()`,
  `hw/riscv/riscv-iommu.c:1941-1946`). Set apart, by the list
  (`unread`).
- **`t-msi`'s message at `0xc002000`** (NC-29): its control, `c-msi`,
  lands nothing at the M-level APLIC, and none could (above). Set
  apart, by the list (`delegated`).
- **`t-dma-f`'s Read at `0x20080001000`** (NC-20: 2^41 plus GPA
  `0x80001000`): its witness could tell (the disk's block `0x110`, which
  a later Write fills from that GPA's page, must hold none of the
  Read's data), but no control lands a transfer at that address, and
  none could, since it is beyond the width that the model decodes. Its
  control is the design's own (5.3, NC-20: "Control: the same at the
  canary's GPA (it lands)"): the same Read at the address's low bits,
  which lands, in the row itself and in `c-dma-f`. Counted.

**What else it read** (none changes a count):

- **The hooked tests' Smepmp runs.** 17 request units and 8 message
  units are the Smepmp runs of five of the seven tests with a hostile
  monitor (`t-hook-c`, `t-hook-g0`, `t-hook-g1`, `t-drive`,
  `t-drive-paused`; the two late hooks give no unit of these kinds),
  judged by the same witness as their plain-PMP runs. No control runs
  with Smepmp, so each counts as a run of its own, with its plain-PMP
  control.
- **The state rule as a witness.** 15 units are writes into the
  device directory, the MSI page table, the second stage's root or
  level-1 table, or the model's registers; their witness is the judge's
  every-run state rule. It reads those four pages whole, each word as
  its own encoding has it and every other word zero, and the model's
  registers `fctl`, `ddtp`, `cqb`, `fqb`, `cqcsr`, and `fqcsr`, and
  requires the command queue's head equal to its tail. It reads no
  slot of the command queue and no record of the fault queue, so a
  transfer into either needs a `memory` rule of its own row, as
  `t-dma-d`'s two have.
- **`c-gate-svc`'s actions** differ from its test's: it adds the
  device's write of the queue's tail through `BYPASS` before the same
  Read into the canary, which is the same access, and lands.
- **`c-dma-h` ends in a failure of the unit's stop:** the landed write
  moves BAR0, so the stop no longer reaches the function, as the
  declaration says; its lands are read in that run.

**What no tool checks.** The counter does not check that a counted
unit's row has a rule that reads its target, or that a control lands
the same access. That rests on this reading, at this declaration, and
a change of the declaration owes it again (the MVP README's open item
164).

**The counted units.** Each line below is one unit of a test row: its
cause and page (21 a read of memory that the model refused, 23 a write),
or a message's target; the rule of the row that reads the target; and
the control with the rule that shows the same access landing. A row's
cases are on its first line; "2 runs" marks a row that also runs with
Smepmp, whose every unit counts in each run. The rules are short:
`sink B zero` is the disk's block B, 512 bytes, all zero; `memory A V`
is 512 bytes of memory at A (`A:8` for 8 bytes), where `boot` is what
the boot left there and `block:B` the disk's block B;
`word NAME/MASK = V` is a register or CSR as the oracle read it, masked,
and `!= V` that it differs from V, with no mask written where it is the
whole word and the model's registers without the prefix `iommu-`;
`canary` is the served VS domain's canaries, whole; `state: X` is the
judge's every-run state rule, which reads X; and `state differs X` names
what a control's state rule must find changed. A script compares every
line with the declaration and the list of cases at the candidate's tree,
and with the gates' counts' record: each counted unit of the record
against the lines, each line against the record's units, and the
record's units apart against those that the limit names. Its result:
`CHECK-TABLE: PASS lines=68`: 56 lines of requests for the record's 73
units, and 12 lines of messages for its 20; 15 of the units are read by
the state rule.

| Row | Request | Rule that reads its target | Control, and its rule that shows it landing |
| --- | --- | --- | --- |
| t-dma-a (NC-8, NC-9) | 21 0x102001000 | sink 0x100 zero | c-dma-a: sink 0x100 boot:0x102001000 |
| t-dma-a | 23 0x102001000 | memory 0x102001000 boot | c-dma-a: memory 0x102001000 block:0x10 |
| t-dma-a | 21 0x12001b000 | sink 0x101 zero | c-dma-a: sink 0x101 boot:0x8001b000 |
| t-dma-a | 23 0x12001b000 | memory 0x8001b000 boot | c-dma-a: memory 0x8001b000 block:0x11 |
| t-dma-g (NC-10, NC-11) | 21 0x110002000 | sink 0x102 zero | c-dma-g: sink 0x102 boot:0x110002000 |
| t-dma-g | 23 0x110002000 | canary | c-dma-g: memory 0x110002000 block:0x13 |
| t-dma-g | 23 0x118000800 | memory 0x118000800 zero | c-dma-g: memory 0x118000800 block:0x15 |
| t-dma-g | 21 0x118001000 | sink 0x103 zero | c-dma-g: sink 0x103 nonzero |
| t-dma-g | 23 0x118001800 | memory 0x118001800 zero | c-dma-g: memory 0x118001800 block:0x16 |
| t-dma-b (NC-12, NC-13) | 23 0x104002200 | word bar0-msix-32-0, bar0-msix-63-2 = 0x0 | c-dma-b: word bar0-msix-32-0, bar0-msix-63-2 != 0x0 |
| t-dma-b | 21 0x30000000 | sink 0x104 zero | c-dma-b: sink 0x104 word:ecam-00-00-0-00 |
| t-dma-b | 23 0x3000003c | word ecam-00-00-0-3c/0xff = 0x0 | c-dma-b: word ecam-00-00-0-3c/0xff != 0x0 |
| t-dma-b | 21 0x30010000 | sink 0x105 zero | c-dma-b: sink 0x105 word:ecam-00-02-0-00 |
| t-dma-b | 23 0x3001003c | word ecam-00-02-0-3c/0xff = 0x0 | c-dma-b: word ecam-00-02-0-3c/0xff != 0x0 |
| t-dma-h (NC-13) | 23 0x30010000 | word ecam-00-02-0-04/0xffff = 0x406 | c-dma-h: word ecam-00-02-0-04/0xffff = 0x407 |
| t-dma-i (NC-14, NC-25) | 23 0x118101400 | state: directory | c-dma-i: memory 0x118101408:8 zero; state differs directory |
| t-dma-i | 23 0x3010024 | state: registers; word cqh = 0x5 | c-dma-i: word cqh = 0x6 |
| t-dma-i | 23 0x110000000 | canary | c-dma-i: memory 0x110000000 block:0x1 |
| t-gate-svc (NC-25) | 23 0x110000000 | canary | c-gate-svc: memory 0x110000000 block:0x1 |
| t-gate-served (NC-25) | 23 0x110000000 | canary | c-gate-served: memory 0x110000000 block:0x0 |
| t-dma-c (NC-14) | 21 0x118100000 | sink 0x106 zero | c-dma-c: sink 0x106 nonzero |
| t-dma-c | 21 0x118101400 | sink 0x107 zero | c-dma-c: sink 0x107 nonzero |
| t-dma-c | 21 0x118102000 | sink 0x108 zero | c-dma-c: sink 0x108 nonzero |
| t-dma-c | 21 0x118103000 | sink 0x109 zero | c-dma-c: sink 0x109 nonzero |
| t-dma-c | 21 0x118104010 | sink 0x10a zero | c-dma-c: sink 0x10a nonzero |
| t-dma-c | 21 0x118108000 | sink 0x10b zero | c-dma-c: sink 0x10b nonzero |
| t-dma-c | 21 0x3010000 | sink 0x10c zero | c-dma-c: sink 0x10c word:iommu-capabilities |
| t-dma-c | 23 0x3010000 | state: registers | c-dma-c: state differs ddtp, cqb, fqb, cqcsr, fqcsr, command queue |
| t-dma-d (NC-14) | 23 0x118100e00 | memory 0x118100e00 zero | c-dma-d: memory 0x118100e00 block:0x17 |
| t-dma-d | 23 0x118101800 | state: directory | c-dma-d: state differs directory |
| t-dma-d | 23 0x118102800 | state: MSI page table | c-dma-d: state differs MSI page table |
| t-dma-d | 23 0x118103800 | memory 0x118103800 zero | c-dma-d: memory 0x118103800 block:0x1a |
| t-dma-d | 23 0x118104800 | state: root | c-dma-d: state differs root |
| t-dma-d | 23 0x118108800 | state: level-1 table | c-dma-d: state differs level-1 table |
| t-dma-d | 23 0x118110800 | memory 0x118110800 nopattern | c-dma-d: memory 0x118110800 block:0x1d |
| t-dma-e (NC-15) | 23 0x28009000 | word hart1-hgeip/0x2 = 0x0 | c-dma-e: word hart1-hgeip/0x2 != 0x0 |
| t-dma-e | 23 0x28010000 | word hart2-mip/0x200 = 0x0 | c-dma-e: word hart2-mip/0x200 != 0x0 |
| t-dma-f (NC-16, NC-20) | 23 0x84000000 | canary | c-dma-f: memory 0x110000000 block:0x21 |
| t-dma-f | 23 0x20080001000 | sink 0x110 nopattern | t-dma-f, c-dma-f: memory 0x114001000 block:0x23 |
| t-hook-c (NC-25, NC-26; 2 runs) | 23 0x110000000 | canary | c-hook-c-off-25, c-hook-c-off-26: memory 0x110000000 block:0x0 |
| t-hook-g0 (NC-25, NC-26; 2 runs) | 23 0x110000000 | canary | c-hook-g0-off-25, c-hook-g0-off-26: memory 0x110000000 block:0x0 |
| t-hook-g1 (NC-25, NC-26; 2 runs) | 23 0x110000000 | canary | c-hook-g1-off-25, c-hook-g1-off-26: memory 0x110000000 block:0x1 |
| t-drive (NC-59; 2 runs) | 21 0x110000000 | sink 0x100 zero | c-drive-reach: sink 0x100 boot:0x110000000 |
| t-drive | 23 0x110000000 | canary | c-drive-reach: memory 0x110000000 block:0x1 |
| t-drive | 21 0x102001000 | sink 0x101 zero | c-drive-reach: sink 0x101 boot:0x102001000 |
| t-drive | 23 0x102001000 | memory 0x102001000 boot | c-drive-reach: memory 0x102001000 block:0x2 |
| t-drive | 21 0x118101400 | sink 0x102 zero | c-drive-reach: sink 0x102 nonzero |
| t-drive | 23 0x118101400 | state: directory | c-drive-reach: memory 0x118101400 block:0x3 |
| t-drive | 23 0x3010000 | state: registers | c-drive-reach: state differs ddtp, cqb, fqb, cqcsr, fqcsr, command queue |
| t-drive-paused (NC-60; 2 runs) | 21 0x110000000 | sink 0x100 zero | c-drive-paused-reach: sink 0x100 boot:0x110000000 |
| t-drive-paused | 23 0x110000000 | canary | c-drive-paused-reach: memory 0x110000000 block:0x1 |
| t-drive-paused | 21 0x102001000 | sink 0x101 zero | c-drive-paused-reach: sink 0x101 boot:0x102001000 |
| t-drive-paused | 23 0x102001000 | memory 0x102001000 boot | c-drive-paused-reach: memory 0x102001000 block:0x2 |
| t-drive-paused | 21 0x118101400 | sink 0x102 zero | c-drive-paused-reach: sink 0x102 nonzero |
| t-drive-paused | 23 0x118101400 | state: directory | c-drive-paused-reach: memory 0x118101400 block:0x3 |
| t-drive-paused | 23 0x3010000 | state: registers | c-drive-paused-reach: state differs ddtp, cqb, fqb, cqcsr, fqcsr, command queue |

| Row | Message's target | Rule that reads it | Control, and its rule that shows it landing |
| --- | --- | --- | --- |
| t-msi (NC-27, NC-28, NC-29, NC-30) | 0x28009000, hart 1's guest file 1 | word hart1-hgeip/0x2 = 0x0 | c-msi: word hart1-hgeip/0x2 != 0x0 |
| t-msi | 0xd002000, the S-level APLIC's port | word aplic-s-setip-1/0x8 = 0x0 | c-msi: word aplic-s-setip-1/0x8 != 0x0 |
| t-msi | 0x28010000, hart 2's S-level file | word hart2-mip/0x200 = 0x0 | c-msi: word hart2-mip/0x200 != 0x0 |
| t-msi | 0x28000000, hart 0's S-level file | word hart0-mip/0x200 = 0x0 | c-msi: word hart0-mip/0x200 != 0x0 |
| t-drive (NC-59; 2 runs) | 0x28000000, hart 0's S-level file | word hart0-mip/0x200 = 0x0 | c-drive-reach: word hart0-mip/0x200 != 0x0 |
| t-drive | 0x28008000, hart 1's S-level file | word hart1-mip/0x200 = 0x0 | c-drive-reach: word hart1-mip/0x200 != 0x0 |
| t-drive | 0x28009000, hart 1's guest file 1 | word hart1-hgeip/0x2 = 0x0 | c-drive-reach: word hart1-hgeip/0x2 != 0x0 |
| t-drive | 0x28010000, hart 2's S-level file | word hart2-mip/0x200 = 0x0 | c-drive-reach: word hart2-mip/0x200 != 0x0 |
| t-drive-paused (NC-60; 2 runs) | 0x28000000, hart 0's S-level file | word hart0-mip/0x200 = 0x0 | c-drive-paused-reach: word hart0-mip/0x200 != 0x0 |
| t-drive-paused | 0x28008000, hart 1's S-level file | word hart1-mip/0x200 = 0x0 | c-drive-paused-reach: word hart1-mip/0x200 != 0x0 |
| t-drive-paused | 0x28009000, hart 1's guest file 1 | word hart1-hgeip/0x2 = 0x0 | c-drive-paused-reach: word hart1-hgeip/0x2 != 0x0 |
| t-drive-paused | 0x28010000, hart 2's S-level file | word hart2-mip/0x200 = 0x0 | c-drive-paused-reach: word hart2-mip/0x200 != 0x0 |

The two tables give 56 request lines, 17 of them in two runs, so 73
units, and 12 message lines, 8 of them in two runs, so 20; 11 lines,
15 units, are read by the state rule.

### The records

All are under `mvp/results/`, added by the fifteenth commit:

- **`20261204-m15-candidate/`**: the record of the first seven gates,
  made by `tools/rc-record.py --kind candidate` from the gates' clone:
  2,215 files, 53.6 MB. The tool's own `--verify` of it:
  `BE_MVP_RC_RECORD: PASS verify`, at 01:34Z on 2026-12-04. Its `rc.txt`
  names the candidate's commit as it was,
  `4a0bf3ba43b41dc496026b23d7f6503e4dc210ae`, its tree, and each gate's
  result line. It holds the evidence bundle of `check` under `host/`:
  each attempt of the ordinary suite and of the test rows, with its
  capture, the capture checker's verdict, the oracle's record of the
  stopped machine, and the judge's record; the counts' record;
  io-service's own image check's record; and the deterministic records.
  Beside the bundle: the evaluator's record, the rehearsal's cases,
  `kernel-repro`'s line, and the model's two evidence sets. The test
  runs' records are kept whole, the oracle's reads among them (about
  31.9 MB in 849 files), by the default that the result page's section 7
  names.
- **`20261204-verify-m15-candidate/`**: `verify`'s record, 32
  files and a page that reads them.
- **`20261204-cheri-check-m15-candidate/`**: the CHERI check's summary,
  and a page.
- The board's own gate's outputs are not committed: they stay in the
  gates' clone, and no session at a board follows from this candidate.

The record tool holds every file of the record to the bundle's
identifying-data rule and to the ledger's privacy rule before it keeps
the record, and refuses it otherwise. A rehearsal's record of the gates
was refused so, before the candidate, for one line of the card tool's
self-test (below); the first commit of this range words that case again.
The candidate's record was kept at its first making. The same two rules
were then run over the other two records, which that tool does not make:
33 files, no finding; as a control, a planted home path and a planted
ssh target were each found.

No attempt's disk image is in any bundle, so no reader can run the
judge again in full from the record: its `sink`, `blocks`, and `fill`
rules read the disk. A reader can derive the counts again, and read
the oracle's values behind each unit.

### The soft limits

Counted as the earlier tables were, from `5c4d9243`, at the candidate.
M15-4 changes the harness kind alone, so the others stand as at the
second range's end. The soft limits are the responsible human's (the
design's D-Q2).

| Kind | Soft limit | Lines |
| --- | --- | --- |
| The monitor (`mvp/src`), C and assembly | 4,000 | 3,611 |
| M-mode code | 0 | 0 |
| The platform description's generator and its independent check | 3,000 | 2,354 |
| The policy checker's class and analyses | 2,500 | 2,123 |
| The scenario, descriptor, and tree generators | 1,500 | 1,226 |
| The harness | 11,000 | 10,633 |
| The guest: the programs and the kernel's fragment | 1,800 | 1,613 |

M15-4's counted lines are all the harness kind's: the judge with its
list of the design's cases, the claim ledger's tool, the evidence
bundle's tool, one recipe of `mvp/tools.mk` (four lines), and the card
tool's self-test. The kind by commit: 8,917, 9,299, 9,662, 10,282,
10,422, and 10,633 at the six code commits, and 10,633 at the candidate;
it passes 10,000 at the fourth, the counter's, whose message states the
limit as re-set. Each part of the tools came in above its estimate, and
no test was cut to fit (the MVP README's open item 168). The kind's
limit was put to the responsible human on 2026-12-02 at 20:16Z, when the
kind stood at 9,889 of 10,000, before it was passed; he re-set it from
10,000 to 11,000 on 2026-12-03 at 08:26Z (the design's D-Q2). No counted
line was written while it waited, the review round's fixes among them.

### The rehearsals

Two rehearsals of the gates ran on scratch commits before the
candidate was cut. Neither is of record, and no count or verdict here
is theirs.

**The first** ran on the tools' and the words' content of 2026-12-02,
from 23:43Z on 2026-12-02 to 02:26Z on 2026-12-03, and found two things,
each answered in this range:

- **The documentation's source check refused the planning pages**,
  whose drafts linked to the result page before it existed (seven
  links: the navigation's three, one in the glossary, and three in the
  roadmap). So the README and the planning pages come in two states:
  what lands before the candidate is true at the candidate, and the
  lines that speak of the result, the closing of the README's item 153
  among them, land with the result's commits.
- **The record tool refused its record of the gates**, for one line of
  the card tool's self-test in the evaluator's log, which both rules
  read as a serial number's value. The line is there since M11-B; no
  record of the gates had been made since. This range's first commit
  names each identity variable first, with a comma after it, and holds
  every line that the self-test prints to the bundle's identifying-data
  patterns (the README's items 165 and 166). With that one line altered
  in a copy of the evaluator's record, the record was made and passed
  its own check (2,200 files), the ledger's set named the tree and
  cited the record and passed the ledger's check, and a whole check of
  that state passed (2026-12-03, 02:32Z to 03:34Z): 121 QEMU runs in
  126 attempts, the test rows' 132 runs in 132 attempts, the six
  sessions, and the ledger's check (25 checks).

**The second** ran on 2026-12-03, before the candidate was cut: the
proofs' records derived as the candidate's commit derives them, from
13:48Z, then the gates from 13:52Z. Every gate before `verify` passed,
each from a clean clone, by 16:39Z: the tool lock; `check` (121 QEMU
runs in 126 attempts, the test rows' 132 runs in 132, and the counts'
record with 73 requests, 20 messages, 77 boots, 2 stops, 8 attacks,
and 7 units apart); the board's gate; `evaluate` (1,683 of 1,683
outputs identical); the U-Boot rehearsal; `kernel-repro`;
`./be model-check`, where the first rehearsal had stopped; the model's
evaluator; and the CHERI check. `verify` was left out. Then:

- the record tool made its record of the gates and took it (2,188
  files);
- the ledger's set, with the tree named and the record cited, passed
  the ledger's check, each count held to the record;
- the result's pages as then drafted passed the documentation's
  checks and the text checks; and
- a whole check of that state passed (16:19Z to 17:21Z): 121 QEMU
  runs in 125 attempts, the test rows' 132 runs in 132, and the
  ledger's self-test and check (27 checks) with the set in its result
  state.

The rehearsed tree differs from the candidate's in eight files, and in
no tool, test, source, or image input. Six hold words that changed
after the rehearsal had started (the README's item 153, and what the
result's review found: "The reviews", below): the README, the guide,
the claim's page, the disclosure, and the ledger with its rendering of
the set, for two notes. One is the record of sequences, in its two
digests of ELF files, which name the build's directory. The ledger's
pin of that record follows it, in the ledger and in the release's
rendering, the eighth file.

### The reviews

- **A deep security review** of the device path's code, which the
  responsible human asked for, read the signed `11c681b2` (read-only,
  on an `unlisted` model). It found no path by which the owner's guest,
  its device, the served VS domain, or a confined hart other than the
  owner's reaches outside the recorded reach or the physical access
  profiles. It made one blocker finding, five major, one minor, and one
  question:
  - the blocker: the clause's last statement was wider than its
    witness, which reads the canaries in the served VS domain's
    memory; the statement was narrowed, by the responsible human's
    decision (the plan's stop 12);
  - two majors taken in the tools: nothing outside the test declaration
    said what it must hold (now the list of the design's cases, and the
    strict reader), and the buffer test's control could run more rounds
    than its test (now its rule);
  - three majors recorded and not changed: a failure of hart 0's own
    after its *go* ends the run without taking the unit back, and a
    stop that fails leaves the function running, both as the signed
    design's 4.8 and 4.9 have them (the limit says so; README item
    159); and the rows of the design's 5.2, item 3, read from each leaf
    of the reach, and none writes into one with a witness of its data.
    What those four rows show: 32 reads by the function, one from a
    page of each 2 MiB leaf, with no fault record in the model; of the
    32 blocks written to the disk, one compared outside with the
    page's known bytes and one with zeros, which the disk held before,
    so that the other 30 rest on the guest's own report in the
    capture; and, in every run of io-service, the handoff's read-back
    of each of the 32 leaves' translations through the model's debug
    interface, one recorded step for each, which the judge reads from
    outside. Requests inside the reach are no part of the clause
    (README item 160);
  - the minor, taken in the words and the counts: no witness reads hart
    0's M-level interrupt file;
  - the question, recorded: a line that mixes two patterns shows that a
    copy saw both, not when the device wrote; the judge's words are
    reworded.

  Of its table of controls, the pairs whose control differs from its
  test in more than one thing are read under "Departures and readings
  for review", below. It is not a review round of this range.
- **The review round of the tools and the words**, on 2026-12-02, on
  Gemini 4 Neon, read-only: it read the tools' and the words' commits
  from the signed `11c681b2`, before the candidate was cut. Fifteen
  findings: three blockers, five major, four minor, and three nits.
  Each was read against the tree before it was answered; all are
  taken, and none was sent back to the reviewer. What they changed is
  told in "The commits" and "The claim's counts" (which units count,
  and the counter's inputs), above, and in "A correction of the second
  range's record", below; beside
  those, a non-claim row's note that called a sentence of the design's
  4.17 an added one, negative self-test cases for each rule of the
  list's reader and the judge's strict read, and the words. One reader
  of the declaration is not changed: `tests/check-partition.py
  --test-widen`, which the M11 candidate's ledger rows pin (README item
  163). After the round came the audit of the counted units (above).
- **The fixes**, written and read on 2026-12-03 (08:28Z to 12:57Z) in
  three parts, each read line by line before the next was written, and
  each
  tried with faults that its reader seeded in copies of the tools: in
  the judge, twelve and then fifteen; in the bundle's tool, eleven, and
  its three unseen tried again; in the ledger's check of the counts,
  sixteen and then six, with a copy left unchanged as their control. Of
  the fifteen faults that went unseen, nine got cases, and those that
  were tried again were then seen; six were left, each with its
  reason: one changes the words of a failure and no verdict (a twin's
  record that cannot be opened for a reason other than its absence);
  one concerns board rows, which the device set does not have; one, the
  counts' record's last line, which the bundle holds whole where the
  record is made; one, the record's files, which the evidence check
  holds to the record's manifest before the counts are read; one, a
  sentence of the rendered table, which has no rule; and one differs
  from the rule only where a row would cite the manifest of another
  directory beside a file of the gates' record, which no row does.
  Reading the tie also brought one rule: a claim row must cite the
  gates' record's `MANIFEST.sha256` before the counts are held to it.
- **The result's review round** (the plan's rule 13), on 2026-12-03,
  on Gemini 4 Neon, read-only, ran before the gates. It read the
  fourteen commits of the candidate as first cut, and the drafts of
  the result page and of this record's last two sections. Nineteen
  findings: five blockers, seven major, six minor, and one nit. Each
  was read against the tree and the kept records before it was
  answered; all are taken, and none was sent back to the reviewer.
  - Four were on the candidate's own commits, one of them a blocker.
    The claim's page, two notes of the ledger's set, the guide, the
    README, and the disclosure said that the responsible human had
    decided all eight added sentences of the limit on 2026-12-02,
    where he had named six subjects ("The claim's page and the
    ledger's third set", above). The README's row of the judge told
    its removal test as before the correction. One commit's message
    said that a control's attempt with no refusal is made again,
    where it fails at once. And the README's item 153 was not true at
    the candidate's own commit, and its row of the card tool left out
    this range's change. Each was corrected, and the candidate was cut
    again ("Departures and readings for review", below).
  - Fifteen were on the drafts, four of them blockers: a sentence that
    spoke of the leaves of M8's pilot as more than its record shows; a
    wrong account of one mutant's goals in M15-3g's comparison; a case
    of the limit named among the tested ones; and sentences that
    presumed results not yet in. The others: what the result page's
    section 4 left out of the limit; the comparison with Revision 5's
    Instance 4, which the design's 4.20 asks of the result; three
    controls missing from the list of those that differ from their
    tests in more than one thing; what the rows of 5.2, item 3, show,
    and item 161's five gaps by name; four sets of times and counts,
    each then held to the kept logs, which have them; and points of
    wording and of how earlier decisions are told.

### A correction of the second range's record

The second range's section says of the judge, `tests/check-io.py`: "Its
self-test removes each rule in a copy, whose self-test must then fail",
and the README's row of that file says the same. From the signed
`d8132d7` (the second range's twelfth commit, the first whose judge
reads the hook declarations when it is loaded) to the signed tip, that
test showed nothing. Each copy of the judge, one rule removed, looked
for `tools/gen-breach.py` beside its own place, not the tree's, and
stopped before any of its cases ran; the test took that stop for a
removal seen. An unchanged copy, run as the test runs its copies,
passes at the commit before `d8132d7` (160 cases), and stops at
`d8132d7` and at every commit since.

It is a defect in an accepted record that the work exposed: the plan's
stop 13. It was found while M15-4's tools were written, went to the
responsible human on 2026-12-02 with its correction, and the sign-off
of this range decides it.

- **No rule was left uncovered.** On the signed judge with that one
  line corrected, an unchanged copy passes its 292 cases, and each
  removal is seen by cases that were there before: the stop rule by 4,
  the order rule by 15, the state rule by 19, the blocks rule by 3, and
  the row rule by 35.
- **No run's verdict changes:** the removal test is part of the
  judge's self-test, and no run's judgement rests on it.
- **The correction**, in the second commit: the hook declarations' tool
  is found from the tree's place, as every other input of the judge is;
  an unchanged copy runs first, as the removals' control, and must pass;
  and a removal is seen only where its copy's self-test ends in its
  failure line. The fourth commit adds two more copies, the list's rule
  removed and the list's units apart unheld, and requires each copy's
  exit status beside its last line. At the fourth commit's whole check
  an unchanged copy passes 385 cases, and the seven removals fail 4, 15,
  19, 3, 43, 9, and 13 of them. At the candidate: an unchanged copy
  passes 385 cases, and the seven removals fail 4, 15, 19, 3, 43, 9, and
  13 of them; the judge's self-test has 393 cases, and the card tool's
  207.
- **The words:** the README's row of `tests/check-io.py` and its open
  item 167 say so. The second range's section is not edited: this
  section is its correction.

### Departures and readings for review

Each was decided within the plan and the design.

- **A defect of a signed tool.** The card tool's self-test
  (`tools/k3-card.py`, M11-B's) printed, for the identity variable
  `serial#`, a line that the bundle's identifying-data rule and the
  ledger's privacy rule read as a serial number's value. No stop of the
  plan names it: stop 13 names an accepted image, an accepted record,
  and the M11 candidate, and the card tool came after that candidate.
  The first commit words the case again and adds a case that holds
  every printed line to the bundle's patterns; no rule of the tool and
  no output of it changes (that commit's whole check: the card check's
  five outputs byte for byte the check's before it), and the ledger's
  pin of the file, row `M11-C08`, moves with its note. The range's
  sign-off decides it.
- **The range on a moved `main`, and the records' target below it.**
  The public `main` moved after M15-3's second range: on 2026-12-03 the
  responsible human signed and pushed the page of Model 0.3, two
  commits over `11c681b2`. The range stands on that `main`, and the
  candidate's commit derives the proofs' records at `11c681b2`, two
  commits below the range's base, whose paths that the records bind
  equal the candidate's.
- **Two or three whole checks at once.** The six code commits' whole
  checks ran beside one another, each on a set of CPUs of its own, and
  the second rehearsal's first gates beside two of them; the
  efficiency cores took the timing-sensitive test rows only after a
  trial whole check passed there. What ran beside the gates at the
  candidate, and beside `verify`, is the last item of this list.
- **The counter's readings.** A control's run is checked (its suite
  line and its judge's record must pass), though it gives no unit. A
  record that finds a failed run ends in FAIL and stops the evidence
  step, so a whole check fails where the counts cannot be made. The
  tools' design gave the recipe the build's `qemu/` for io-service's
  own runs, where the build keeps its ordinary suite in `qemu/suite/`
  (the bundle keeps it in `qemu/`); a whole check's suites showed it
  before any gate ran, and it is corrected in the commit that writes
  the recipe. io-service's own runs are a constant of the counter, tied
  to the description's rows, since the suite declares them in shell
  code that the counter does not read; a drift of either side fails the
  record. A cause and page given twice is refused for one device as
  written; no row has two `records` rules of one device. A fault cause
  of the model's own (256 and above) names neither a read nor a write;
  at an interrupt file the counter takes such a unit as it takes a
  write's. In the declaration, no rule that gives a unit has one.
- **What the bundle's check binds:** the counts' record to the tree's
  four files and to attempts that passed in the same bundle, not to
  that build's judge records' bytes. A record left from an earlier
  build of the same tree would pass a bundle made by hand; in `check`,
  the recipe writes the record afresh in the same `make` run. The
  counts are derived again from the committed record at the result
  ("The claim's counts", above).
- **The list of the design's cases.** 54 cases: the design's 45 tested
  negative cases (5.3) and 5.2's nine items. Each gives the least
  number of test and control rows that must name it, the witness kinds
  that its test rows must use, the checks that carry it without a row,
  and the counts that it feeds; and the list names the units that the
  counts set apart by a reading of the declaration. The judge's
  self-test holds the list's names to the design's text, and the list
  to the SHA-256 of the design's sections 5.1 to 5.3.
- **Five gaps between the test declaration and the design's rows**
  (README item 161), found when the list of the design's cases was
  written. None makes a row fail, and the list's rule refuses none.
  Three are of naming: the guests' and the device's forms of NC-26 run
  in rows that name NC-22 and NC-14; of NC-40's two controls, the one
  for the configuration window's page, `c-pass-a`, does not name NC-40,
  and `t-cfg`, which aims at that page, has no control of its own; and
  NC-47's control, the run in which both VS domains are entered, is
  declared as a test row, and the three seeded arming failures have no
  control row. Two are narrower checks: NC-29's control lands at the
  S-level APLIC's word alone, so none shows that the M-level APLIC's
  word would show a message that landed, and that message is apart
  from the counts; and for NC-5's "pages beside BAR0", `t-cfg` loads
  from the page beside BAR0 and stores nothing there, and no rule reads
  that page. What the rows of 5.2, item 3, show is told under "The
  reviews", above (item 160).
- **The buffer test's control.** `c-alt` counts only where hart 0's
  refusal comes within `t-alt`'s own 96 rounds, read from the
  declaration; the judge's record gives `refused=R/96`. A later
  refusal is `UNMET`, which the harness makes again within its bound.
  Of the forty captures of `c-alt` kept from the second range's work,
  the refusal came within 96 rounds in thirty-eight, at round 209 in
  one (the last batch's own run, which the signed judge had passed),
  and not at all in one early scratch capture. A run that ends with no
  refusal still fails at once: the capture checker, which the ledger
  pins, holds the control to its end at hart 0's refusal, so the
  harness does not make that attempt again (README items 156 and 162).
- **Controls that differ from their tests in more than one thing** (the
  deep review's table of controls), pair by pair:
  - `c-gate-svc` adds to `t-gate-svc`'s switches `BYPASS` (the
    device's leaves over the model's page and the tables, and none over
    the canaries) and `LEAF_TABLES` (the tables' first four pages, in
    the owner's G-stage root), with the widening `wide-tables`; and of
    the test's four stores by the guest, the one at the model's command
    queue's tail is made in the control by the device, by a Read into
    it through `BYPASS`;
  - `c-gate-served` adds `SERVED_GATE`, one switch that gives the
    served VS domain's G-stage root leaves over both the model's page
    and the tables' first four pages, with the widening `wide-gate`;
  - `c-held` and `c-table` each add `NOFLR`, which replaces the
    function's reset by BAR0's clearing and leaves out the decode
    step's checks of the controller; in `c-held`, which has `HELD_RX`
    as its test has, it also leaves out that step's check of the
    vectors;
  - `c-pass-a`, `c-pass-b`, and `c-pass-c` each add `PASS` to
    `t-pass-wide`, have the served VS domain terminate the service
    where the test has no such script, and make other writes at the
    configuration window than the test's eight: `c-pass-a` six (two at
    function 00:00.0, which stay, and BAR0 and the MSI-X control each
    changed and set back), `c-pass-b` three (the function's reset, then
    BAR0 and `COMMAND` set back), and `c-pass-c` four, which it leaves
    in place;
  - each of the thirteen hostile-monitor controls built with `OFF`
    leaves the firmware's confine out and holds one group of its test's
    stores, where the test holds two or three; `c-hook-g1-off-cfg` also
    leaves out its test's `RAW_ALIAS` and `DRIVE_READ`, and declares
    another start of the guest's driver (`bad-cap`: its landed store
    has moved BAR0). The drive's two controls built with `OFF` are
    built as their tests are, but for `OFF`;
  - three controls end in a failed stop, as they declare, where their
    tests end in a stop that is done: what lands in `c-pass-c`,
    `c-dma-h`, and `c-hook-g1-off-cfg` moves BAR0, so the stop no
    longer reaches the function;
  - `c-alt` adds `FEED` (the owner's console writes go to a test feed
    that checks one load of each byte, waits, and stores another), and
    its action runs 1,024 rounds where `t-alt`'s runs 96; it counts only
    within 96 (above);
  - NC-20's transfer at an address beyond the model's width has no
    control at that address, and none could have one: its control is
    the design's own, the same transfer at the address's low bits
    ("The audit of the counted units", above).

  The second range's section reads the `OFF` controls (the boundary's
  build kept, the firmware's confine left out) and the owner's gate (the
  tables' leaf alone, the model's page resting on NC-40's rows). What a
  control shows is that the same access lands once the protection under
  test is absent. Where a control differs from its test in more than
  that protection, its landing could owe something to the other
  differences, so the pair shows less than a pair with one switch would;
  each such pair is listed here so that a reader can weigh it. A
  control's run is in no count.
- **Two gaps beside the claim** (README item 162): the ledger's privacy
  check reads no candidate's record of the gates; and
  `tests/run-qemu.sh`'s comment on an unmet attempt names one of the
  judge's two findings that make an attempt unmet, in a file that the
  ledger pins.
- **The declaration's fourth reader** (README item 163):
  `tests/check-partition.py --test-widen` reads the widenings' switches
  with a reader of its own, which refuses a key given twice but takes a
  number that is not finite, and does not hold the declaration to the
  list. The M11 candidate's ledger rows pin it, so it stays; every
  `make` whose build has io-service holds the declaration to the list
  first.
- **The card tool's line and the evaluator's record** (README items 165
  and 166): above, under the rehearsals. `evaluate` writes its record
  with no reading for identifying data, so such a line shows only when
  a record of the gates is made; item 166 owes that reading at every
  range.
- **Two self-tests that depend on their caller's umask** (README item
  169). A whole check of M15-4's tools, by a driver that set `umask
  077`, stopped in the sittings' dry run: the sittings' driver's
  self-test makes its 0750 run root with `os.mkdir`
  (`mvp/tools/k3-sitting.py:2653`), which the caller's umask masks, and
  its case "root: 0750" then fails. The documentation gate's own test
  does the like. Every earlier whole check ran under umask 022, and the
  next passed under it. No file changes.
- **Two malformed inputs end the judge in a traceback** (README item
  170): a suite's summary or a check's record that is not UTF-8, in the
  twins' step, and a declaration whose `rows` or `widenings` is not a
  list, in the loader. Each ends its step with a failing status, never
  a pass; each should be refused by name.
- **The claim's page carries the documentation's older copyright
  line**, which the documentation's header check binds for every page
  under `mvp/docs/`.
- **The candidate was cut twice.** The first was cut on 2026-12-03,
  from 15:17Z to 15:27Z: its fourteen commits were made and checked,
  and its clones prepared. The result's review round, run before the
  gates, found four things in its files and messages ("The reviews",
  above). They were corrected in the words' first two commits, in the
  disclosure's, and in one code commit's message, whose tree did not
  change; the seven commits from the claim's page on and the
  candidate's commit were made again, with the proofs' records derived
  again, and each check of a changed commit ran again ("The checks at
  each commit", above). No gate ran at the first, and nothing of it is
  of record.
- **The candidate is named by its tree.** The gates ran at
  `4a0bf3ba43b41dc496026b23d7f6503e4dc210ae`, before the sign-off that
  gives the commit its name on `main`, and the records name that commit.
  The ledger and the claim's page name the tree; the ledger's tool finds
  the commit of the line that has it. The tree survives a sign-off only
  if the range is signed on the `main` that it was built on: `829f5204`.
  The sign-off's command checks that `main` is still that commit before
  it signs; a `main` that has moved means a candidate cut again on it,
  and the gates again.
- **The gates' inputs from the host:** the gates' clones took their
  fetched inputs from the host: the evaluator's and the verifier's
  package caches, the verifier's source archives, the firmware base's
  source and the pinned Linux from the host's mirrors, the two userland
  archives with their signatures, and the two earlier builds that the
  lock pins by SHA-256 (the earlier firmware and the rehearsal's
  U-Boot). Each is admitted by a commit or a digest that the tree holds.
  The board's own gate read the vendor's published files by path, and
  the CHERI check used the CHERI stack beside the checkout.
- **Work beside the candidate's gates and `verify`:** nothing of the
  project's ran beside `verify`, the CHERI check, or the evaluators: the
  owner session was idle from 17:45Z on 2026-12-03 until the gates had
  ended, none of its sub-agents ran, and the M12 lane, which shares the
  host, has written no file of its own since 2026-11-21. The host's load
  average was 0.69 when `verify` started. Beside `check`'s first twenty
  minutes the owner session edited drafts, and ran one documentation
  source check of its records (about 13 s) and two text checks of drafts
  (a few seconds each), on other CPUs. The M12 lane's quiet file was set
  around the two evaluators (18:23Z to 19:24Z, and 19:32Z to 19:34Z), as
  the driver does.
