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
