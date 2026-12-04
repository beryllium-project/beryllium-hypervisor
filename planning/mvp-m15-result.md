<!-- SPDX-License-Identifier: GPL-3.0-only -->
<!-- Copyright (C) 2026 James Morris <jmorris@namei.org> -->

# MVP milestone M15: the result

M15 is the third of MVP 2.0's seven steps: the first device path, under
emulation (the [MVP plan](mvp-plan.md)'s S3-C.2, step (3), and S3-D.3).
The [M15 plan](mvp-m15-plan.md) bounds it, and its
[design](mvp-m15-design.md) fixed the path, the evidence, and the
claim's words before the build. This page is its result, the end of the
plan's work package M15-4.

In one fixed scenario, `io-service`, on QEMU's `virt` machine, one NVMe
function is given for a whole boot to the I/O service VS domain, which
serves one other VS domain through two declared pages. By the
emulator's source, every request and every message of the function
passes QEMU's system IOMMU model, whose state the monitor's boot code
installs before the function is exposed; no M-mode code is added (the
design's section 1). Everything here is emulation. Nothing ran on a
board, and nothing is claimed of hardware. The
[evidence record](mvp-m15-evidence.md) has what was run.

## Status

**Proposed by the commits of this range**, on the public development
line, where each commit is prepared unsigned and the responsible human
signs it off and pushes it. If they are on the public `main` with the
responsible human's `Signed-off-by`, M15's result is accepted: the
claim's page and the claim ledger's third set, the gates' records, the
evidence record's last two sections, this page, and the lines of the
other pages that come with it, with the decisions of section 7. M15 is
then complete. Each signed commit differs from the one reviewed only by
that line and its committer date. The project's internal records keep
both commit IDs and the instruction. The acceptance authorizes no
further step: section 6 says what follows.

## 1. What was done

| Work package | What | On the public `main`; where it is told |
| --- | --- | --- |
| The plan | Seventeen rules, four work packages, fourteen stops, Q1 to Q16 | `4e0daa11`, 2026-11-27 |
| M15-2, the characterization and the design | The characterization under emulation, in scratch, each run that a fact rests on made twice, nothing of it committed; the design: its facts, its twenty-one decisions, R5.3's sixty negative cases (45 tested, 11 to the limit, 2 not M15's, 2 left out by its choices), the proof-impact review, the claim's words, and the build; the disclosure's section | `5c4d9243`, 2026-11-27 |
| M15-3a to M15-3e, the first range | The platform description, its generator, and its check against the running machine; the policy checker's `device` class and A9 to A13; `io-service`'s scenario, policy, records, and descriptor entries; the monitor's handoff, route, exits, and stop; the guest's device fragment and I/O roles | 25 commits, `c1107fed`, 2026-11-30; the evidence record's first section |
| M15-3f, the second range | The negative cases: 125 rows of `io-service` (74 tests, 51 controls), 132 runs, each judged by a witness outside the machine; hostile monitors on each of the three harts, the owner's among them | 20 commits, `11c681b2`, 2026-12-01; its second section |
| M15-3g, the re-proof | `verify` with every suite on the build's whole content, at a scratch commit (section 3) | No commit of its own; its third section |
| M15-4, the words and the gates | The tools that the claim needs: the judge's strict reads, its list of the design's cases, its removal test corrected, and its rule for the buffer test's control; the ledger's further sets; the counter of the clause's units, which sets apart those that no witness tells; the bundle's records of the counts and of `io-service`'s own image check; the ledger's check of the page's counts against the gates' record; and one case of the card tool's self-test worded again. The claim's page and the ledger's set; the guide's section 12, the README, the glossary, the hardware roadmap, the roadmap, and the index; the disclosure's section 27; the candidate, its gates, and their records; this page | This range, seventeen commits; its fourth section |

**No session on the board**, of any kind. **Nothing was sent** to
another project (the plan's rule 15). The emulator's defects and
oddities that the characterization found stay in the design's section
2 (F-55 to F-68; its D-Q4); those that the build met are told with the
rows that rest on them, in the evidence record's second section; and
none was reported.

**The soft limits** (the design's 7.4), counted as the M11 plan counts,
from `5c4d9243` to the candidate. The responsible human re-set four of
them, two of those twice, each time by a reply of his own:

| Kind | The design's limit | Re-set to | Counted lines |
| --- | --- | --- | --- |
| The monitor (`mvp/src`), C and assembly | 2,500 | 3,000 on 2026-11-28; 4,000 on 2026-11-30 | 3,611 |
| M-mode code | 0 | | 0 |
| The platform description's generator and its independent check | 2,000 | 3,000 on 2026-11-28 | 2,354 |
| The policy checker's class and analyses | 2,500 | | 2,123 |
| The scenario, descriptor, and tree generators | 1,500 | | 1,226 |
| The harness: checkers, oracle, tests, negative images, and tools | 8,000 | 10,000 on 2026-12-01; 11,000 on 2026-12-03 | 10,633 |
| The guest: the programs and the kernel's fragment | 1,200 | 1,800 on 2026-11-28 | 1,613 |

M15-4's code is all of the harness kind (the judge with its list of the
design's cases, the ledger's tool, the bundle's tool, one recipe of
`mvp/tools.mk`, and the card tool's self-test), so the other kinds'
counts are the second range's. The harness passed 10,000 with the
counter, after its limit had been re-set.

**How it was made.** The final texts of the claim, of the evidence, and
of this page were written in a session on Claude Fable 5.2, which also
read every line of its sub-agents' work; code, tests, tools, and drafts
were written by sub-agents on Claude Opus 5.5. One review round, on
Gemini 4 Neon and read-only, read the tools' and the words' commits
before the candidate was cut (section 5); and, as the plan's rule 13
asks, one read this page and the evidence record's last sections before
they were presented: nineteen findings, five of them blockers, all taken
and none sent back; four were on the candidate's own commits, which were
corrected before any gate ran (section 5). The disclosure's section 27
says who made what.

**A deep security review** of the device path's code, which the
responsible human asked for, read the signed `11c681b2` (read-only, on
an `unlisted` model). It found no path by which the owner's guest, its
device, the served VS domain, or a confined hart other than the
owner's reaches outside the recorded reach or the physical access
profiles. Its one blocker was on the claim's words (section 2); its
other findings are answered in sections 2 and 5, and in full in the
evidence record's fourth section. It is not a review round of this
range.

## 2. The claim

The claim is on a page of its own, `mvp/docs/claim-device.md`, beside
MVP 1.0's (`mvp/docs/claim.md`) and the M11 candidate's
(`mvp/docs/claim-boundary.md`), which do not change. Its words are the
design's 4.17 with one statement of the clause narrowed and eight
sentences added to the limit. The responsible human decided on
2026-12-02 (`claim words: narrow`; the plan's stop 12) that the
statement is narrowed, and that the limit gains sentences. Why: the
deep security review found the clause's last statement wider than its
witness. The tests read the canaries of the served VS domain's memory,
eight pages at the base of its window, and no more of it (the design's
5.2, item 8). So that statement now reads "left the canaries in that VS
domain's private memory unchanged". The page lists each difference, and
the design's page is not edited.

His decision named six subjects for the added sentences: what the
witness reads of the served VS domain's memory; a run that fails after
the unit is exposed; hart 0's M-level interrupt file, which nothing
outside M-mode reads; NC-13's two forms that have no test; the
evidence's own trusted tools; and the test images' toolchain and
machine rows. Seven of the eight sentences are those subjects, the run
that fails taking two. The eighth, on the platform description's
fields that no read of the machine checks, he did not name: it was
drafted beside the sentence on the trusted tools. And the sentence
that began as the one on hart 0's M-level file is wider since the
review round and the reading of each counted unit: it names every
tested access that the counts leave out (section 7, item 2).

The claim ledger holds the page's rows as a third set, beside the M11
candidate's: seven claim rows, the clause's parts (`M15-C01` to
`M15-C07`), and twenty-one non-claim rows, the limit's sentences
(`M15-N01` to `M15-N21`), rendered as `mvp/docs/claim-ledger-device.md`.
Its tool keeps the sets apart and holds each to the M11 set's rules.
Each count of the clause is `[n]` until the claim rows cite the gates'
record; then one row must cite its `MANIFEST.sha256`, which a digest of
the ledger binds, and each count must be its kind's total in it.

**The five counts.** Five statements of the clause say "each of [n]
tested ...". Each number is the gates' record's, from
`host/records/io-counts.txt` in it, which the judge's counter writes in
`check` from the runs that passed, and which names each unit by row,
run, and the design's cases. A control's run is never counted. Each
test with a hostile monitor runs twice, with plain PMP and with Smepmp,
and each run counts; its controls run with plain PMP.

| Statement | One unit | Count |
| --- | --- | --- |
| Requests aimed outside the recorded reach | In a test row whose cases feed this count, one refused access of one kind (a read or a write) at one page: a fault record of the function's that the row declares, and that the judge found in the IOMMU model's fault queue, read after the machine stopped | 73 |
| Messages aimed anywhere but the route's delivery point | The same, where the page is a message's target | 20 |
| Boots whose first handoff passed through its four states in order, once | One run whose judge found the boot code's own record in that order: each run of a test row whose handoff does not fail on purpose, and `io-service`'s own three runs | 77 |
| Pauses and terminations of the owner, each stopped before it was reported done | One run of a row whose outside event is raised at the owner's report of its pause or termination, and whose judge found the unit's stop done: its witness shows that the function, raised at that moment, did nothing | 2 |
| Attacks of the I/O service VS domain on the VS domain that it serves | One run of a row of the design's 5.2, item 8, or of NC-10, whose judge found the served VS domain's canaries unchanged | 8 |

A refused access counts once however many records it leaves, so the
counts of requests and messages are lower bounds of what the runs did;
no count is more than was tested.

**Set apart, and in no count:** 7 tested accesses, each
named by the limit and, in the record, with a word for its reason; the
refusal of each rests on the model's record alone. By two rules of the
counter: the units at an M-level interrupt file, here hart 0's, which
nothing outside M-mode reads; and a read of any interrupt file, which
answers every read with zeros. By the list of the design's cases, each
with its reason: a transfer that would write the model's command queue
from its tail on, slots that no rule of its test reads; and a message
aimed at the M-level interrupt controller's port, which makes nothing
pending for a source that the firmware delegates to the S-level
controller. The two rows of NC-33, which flood the fault queue, give
no unit but their boots: no rule of theirs reads the target of their
refused requests.

**Tested, and in no count**, each judged in `check`: requests inside
the reach; those of the emulator's test device `edu`, which is not the
assigned function; the handoffs made to fail; the configuration space;
the hostile monitors' stores beyond their transfers; the interrupt
file's page; persistent state; the buffer test; what an earlier holder
left; the floods' effects; and the stop at a shutdown and at a failure.
The clause's statement on delivery has no count.

**What each counted unit rests on.** A unit counts only where a witness
outside the machine could tell a refused access from one that landed: a
rule of its row reads its target, and a control lands the same access
(for NC-20's transfer beyond the model's width, the same transfer at
the address's low bits, as the design's row has it). After the review
round, each of the 95 units that then stood as counted was read for
both; 92 had both, two more were set apart, and NC-20's stays counted.
No tool checks this, so a change of the test declaration owes the
reading again (the MVP README's open item 164). The evidence record's
fourth section has it, with a table of every counted unit.

The record can be derived again from the gates' record alone, with one
command that the claim's page gives: done at 01:35Z on 2026-12-04, in
the gates' clone, on the record as it is committed: its output equals
the record's `host/records/io-counts.txt` byte for byte (256 lines).

## 3. The gates at the candidate

**The candidate** is one tree,
`c1ab1ee8774270d632934961ba7e092bebb112a1`, the tree of exact commit
`4a0bf3ba43b41dc496026b23d7f6503e4dc210ae` as it was when the gates ran,
before any sign-off. The ledger and the claim's page name the tree,
since a sign-off gives a commit another name and keeps its tree. The
range stands on the public `main` of 2026-12-03, two commits over
`11c681b2` (the page of Model 0.3 and the disclosure's section for it,
which change no path that the proofs' records bind). M15-4 changes none
either, so the candidate's commit derives the proofs' records from the
signed `11c681b2`, the tip of M15-3's second range: of the 55 recorded
symbols one changes, GCC's `be_mvp_runtime_main`, and the records are
those that M15-3g's run read, but for the two ELF files' own digests.
That is the derivation that the design's 7.2 placed at the candidate;
the one that it placed after M15-3d was not made (section 5).

**M15-3g** first ran `verify` with every suite on the build's whole
content, on 2026-12-01 and 2026-12-02, at a scratch commit over the
signed `11c681b2` with the proofs' records derived in place. Every
verdict was M15-3d's run's and the M11 candidate's record's; a few
counts moved at their time limits, and no verdict changed, so the
plan's stop 8 did not apply.

The gates ran from clean clones of the candidate, one at a time on `l1`,
from 17:23Z on 2026-12-03 to 01:32Z on 2026-12-04:

| Gate | What it gains for M15 (the design's 7.3) | What it showed |
| --- | --- | --- |
| The tool lock | Nothing | PASS: 33 roles, and a closure of 259 packages |
| `./mvp/mvp check` | `io-service`'s own runs; the test rows' runs; the platform description and the policy checker; the counts, the list of cases, and the ledger's third set | PASS: 121 QEMU runs in 131 attempts, `io-service`'s own three among them; the test rows' 132 runs in 132 attempts, no attempt unmet; 6 sessions; the twins' step, 3 rows; the counts' line; the bundle, 2,121 files and 1,683 images; the ledger's 27 checks |
| `./mvp/mvp evaluate` | `io-service`'s images and the test images in its comparison | PASS: 1,683 of 1,683 outputs identical between the host's build and the pinned evaluator's |
| The U-Boot rehearsal | Its cases unchanged; their images change with the guest | PASS: 7 cases in 7 attempts |
| `kernel-repro` | The guest's Image with its device fragment | PASS: 26 outputs identical in two builds |
| `./be model-check` | No model file changes; the changed policy checker in the differential | PASS: the proofs, the reports, and the differential (4 instances, 91 mutations, 241 comparisons) |
| The model's evaluator | The same, in its pinned image | PASS |
| `./mvp/mvp verify` | Every suite, on the records derived at the candidate | PASS, in 19,963 s: every suite's verdict is M15-3g's run's and the M11 candidate's record's; five prover runs of the WP arm ended otherwise than in M15-3g's run, each at or inside its time limit, and no verdict changed |
| The CHERI check | Nothing: the device path is off for its variant | PASS: its three parts, in 1,524 s; the 228 plain images of its default build equal a reference build's of the same commit |
| Beside them: `./mvp/mvp k3-board-gate` | The board's images change with the guest; the vendor's published files are read by path, and nothing runs on the board | PASS: 9 steps, 38 outputs; nothing ran on the board |

**`verify` against the earlier records:** against M15-3g's run, six of
32 record files differ: the near-limit count (264 runs crossed their
limit, for 265); the litmus record's digest of the sequences record,
from the derivation; one qualification case and one vacuity case of the
WP arm, each unproved in both runs, as it must be, with a goal at its
time limit here that failed there; and three mutants of the WP arm, each
killed in both runs, by one goal more or fewer at its time limit;
against the M11 candidate's record, the same six files: the ELF note and
the near-limit count (264 for 263); the litmus record's two digests; the
same two cases; and one mutant, killed in both, by one more goal at its
limit. No verdict differs in either comparison.

**The records** are under `mvp/results/`: `20261204-m15-candidate/`, the
first seven gates' (53.6 MB in 2,215 files), which each of the set's
claim rows cites by its `MANIFEST.sha256`;
`20261204-verify-m15-candidate/`; and
`20261204-cheri-check-m15-candidate/`. As section 7, item 8, has it, the
first keeps all that the development bundle holds of the test runs, the
oracle's reads of each stopped machine among them, so that every count
can be derived again from it. The board's own gate's outputs are not
committed: they stay in the gates' clone, and no session at a board
follows from this candidate. Before this page was presented, a whole
`./mvp/mvp check` ran on the range's whole content, at its last commit's
tree. That commit's message has its times and counts: a page cannot hold
the result of a check of the tree that it is part of.

## 4. What the result does not show

The claim's required limit says it, sentence by sentence. In short:

- **Nothing of hardware.** It is emulation, of one fixed scenario on
  one emulated machine. The board has no device path, and the CHERI
  variant none.
- **The emulator's IOMMU model is trusted**, and its correctness is not
  shown; so are Revision 5's other new trusted rows on which
  `io-service` rests, and the evidence's own tools.
- **Each count is of tested things**, a lower bound of those, and of
  those alone that a witness could tell from a landing, by a reading at
  this declaration that no tool repeats. Of the served VS domain's
  memory the witness reads the canaries alone.
- **What no test shows:** what this machine cannot show (an IOPMP,
  caches, a system reset, and the limit's other items); NC-13's two
  forms; and the two cases that the design's choices left out.
- **Masters that nothing confines.** Both interrupt controllers, the
  firmware-configuration device, whose DMA can reach all of memory
  untranslated, and the IOMMU model itself pass no enforcing element.
  The limit names each with what it can reach (I29), and every
  statement of the clause holds only while they leave that alone.
- **The unit's owner** can change what a later boot runs (I37 (c)), and
  Revision 4's attacker on the owner's hart keeps that VS domain's unit
  (I36 (b)). M15 builds no restart of an owner with its unit kept, and
  no second assigned unit.
- **After the unit is exposed**, only its owner's hart stops it; a run
  that fails in another way ends with nothing done to the unit first,
  and a stop that does not complete leaves the function running.
- **The tests' scope.** The test images are built with GCC alone and
  run with plain PMP, the seven tests with a hostile monitor with
  Smepmp too; `io-service`'s own runs use both toolchains (item 157).
  Availability is outside the claim.
- **Stage 1's theorems** are not asserted of `io-service`'s images, and
  M15 adds no proof: no model file changes (the design's 7.3).

## 5. Departures, readings, and corrections since the design

Each item is told in full in the evidence record, in the section
named.

**Decided by the responsible human**, each by a reply of his own: the
soft limits of section 1 (2026-11-28, 2026-11-30, 2026-12-01, and, for
the harness, 2026-12-03 at 08:26Z); the claim's words (section 2), on
2026-12-02; and, as a default that stands unless he says otherwise,
the gates' record kept whole, about 53.6 MB (section 3).

**A defect of a signed tool.** Since M11-B, one case of the card tool's
self-test (`mvp/tools/k3-card.py`) printed a line that both readers of
identifying data take for a serial number's value, so the record tool
refused a rehearsal's record of the gates. No stop of the plan names it
(stop 13 names an accepted image, an accepted record, and the M11
candidate, which the card tool came after). This range's first commit
words the case again, and holds every line of the self-test to the
bundle's rule; the tool's rules and outputs are unchanged, and its pin,
`M11-C08`, moves (section 7, item 5).

**The review round of the tools and the words** (2026-12-02, on Gemini
4 Neon, read-only): fifteen findings, three blockers, five major, four
minor, and three nits, all taken and none sent back to the reviewer.
The blockers: four counted units had no witness of their target or no
control that lands them; the counter took its inputs too loosely; and
a non-claim row's note called a sentence of the design an added one.
What changed: which units count, and the reading of every counted unit
(section 2); the counter's and the bundle's checks; the set's notes;
and the guide's section 12. The fixes were written in three parts on
2026-12-03, each read line by line and tried with seeded faults (the
evidence record's fourth section).

**A correction of the second range's record**, under the plan's stop
13 (a defect in an accepted record that the work exposed). Its sentence
on the judge ("Its self-test removes each rule in a copy, whose
self-test must then fail"), and the README's row for
`tests/check-io.py`, described a test that could not fail: from the
signed `d8132d7`, the first commit whose judge reads the hook
declarations when it is loaded, each copy with a rule removed stopped
before any of its cases, and the test took that stop for the removal
seen. No rule was left uncovered: on the signed judge with that one
line corrected, an unchanged copy passes its 292 cases, and each
removal fails cases that were there before (stop 4, order 15, state
19, blocks 3, row 35). No run's verdict changes. It went to the
responsible human on 2026-12-02; this range's second commit corrects
the test, and its sign-off decides it (item 167).

**Two rehearsals of the gates** ran on scratch commits before the
candidate was cut; neither is of record, and neither decides anything.
The first (2026-12-02 and 2026-12-03) showed that the README and the
planning pages must land in two states (section 6), and its record of
the gates was refused for the card tool's line (above; item 165),
which was met only then: the evaluator's record is read for
identifying data only when a record of the gates is made (item 166).
The second ran on 2026-12-03, with the proofs' records derived as the
candidate's commit derives them: every gate before `verify` passed,
the record tool took its record of the gates, and a whole check of
this result's whole content on that record passed. Its tree differs
from the candidate's in the words of four pages and of two notes of
the ledger, which changed after it had started, and in two digests of
the record of sequences that name the build's directory.

**`io-service` and Revision 5's Instance 4** (the design's 4.20; the
plan's Q13). No revision of the security model is proposed: the
claim's page, the ledger's set, and this result are the record of the
first configuration with a device. Instance 4, worked by hand in
Revision 5, has its shape. They differ in six things:

- the function's recorded reach is its owner's whole window, 64 MiB of
  private memory, where Instance 4's device reaches one pool page
  apart from the owner's private memory;
- the owner is granted `drive` and `interrupt` on its unit and no
  `reset`, where Instance 4 grants all three with a reset control; so
  the unit is quiesced by the function's own reset and its controller's
  enable, cleared by that reset, and never restarted;
- the two VS domains share two declared pages, one for each direction,
  where Instance 4 has one;
- the served VS domain may ask the monitor to pause or terminate the
  owner, where Instance 4 has no rule of class `domain`;
- two interrupt sources are routed, the function's messages and its
  wired interrupt, where Instance 4 has one; and
- the platform description does not establish that the platform's
  reset bounds the function, so the limit names its owner (I37 (c)),
  where Instance 4's device is bounded.

**Readings and departures of M15-3g and M15-4** (the evidence record's
third and fourth sections):

- One sign-off for M15-4, and one derivation of the proofs' records, at
  the candidate (section 3). The one that the design's 7.2 placed after
  M15-3d was not made: M15-3a to M15-3d moved neither record, and the
  guest moved a recorded symbol in M15-3e and changed again in M15-3f.
- The candidate was cut twice. The result's review round, run before
  the gates, found four things in the first one's files and messages:
  above all, they said that the responsible human had decided all
  eight added sentences of the limit, where he had named six subjects
  (section 2). They were corrected, and the candidate was cut again.
  No gate ran at the first.
- Each of the six code commits had a whole check from a clean clone,
  two or three at once on separate sets of CPUs, after a trial showed
  the timing-sensitive test rows passing on the efficiency cores.
- The test declaration is read strictly, and held to a committed list
  of the design's 54 cases wherever it is read; one reader of its
  widenings, in a file that the ledger pins, is not, and every `make`
  whose build has `io-service` holds it to the list first (item 163).
- The buffer test's control counts only where hart 0 refuses within the
  test's own 96 rounds; a later refusal is `UNMET`, and the attempt is
  made again. Of forty kept captures of that control, thirty-eight
  refuse within 96 rounds, one at round 209, and one not at all. A run
  with no refusal fails at once (item 156).
- Two findings of the deep security review are recorded and not
  changed, since the signed design has them: a failure of hart 0's own
  after its *go* ends the run with nothing done to the unit (item 159),
  and a stop that fails leaves the function running. A third: the rows
  of 5.2, item 3, have the function read from a page of each of the
  reach's 32 leaves, with no fault record, and none writes into a leaf;
  of the 32 blocks so written to the disk, a witness compares one with
  known bytes (item 160).
- Open items found on the way: five gaps between the test declaration
  and the design's rows, three of naming and two narrower checks of a
  test or a control (item 161); two small gaps in tools beside the
  claim (162); two self-tests that depend on their caller's umask
  (169); and two malformed inputs that end the judge in a traceback,
  not a refusal (170). The controls that differ from their tests in
  more than one thing are told pair by pair in the fourth section.

**Told in the evidence record's first two sections, and not repeated
here:** the first range's six departures and readings; the second
range's nineteen; and the second range's review.

## 6. What this result changes, and what follows

- **The MVP README's open items.** Closed: 153 (the proofs' records at
  the candidate), 155 (NC-13's two forms, now in the limit), 158
  (`io-service`'s own image check's record, now in the bundle), 165
  (the card tool's line), 167 (the removal test), and 168 (the
  harness kind's limit). Brought up to date: 156 (the buffer test) and
  157 (the test images' toolchain). New and open: 159 to 164, 166, 169,
  and 170, each told in section 2 or 5. Item 154, on a rule of M11's
  image checker, stays open.
- **Maintained pages.** The README's design bullet, file rows, and
  commands; the guide's section 12; the [glossary](glossary.md); the
  [hardware roadmap](riscv-security-hardware.md)'s lines on the first
  device path; the [roadmap](roadmap.md); the planning index and
  navigation; and the disclosure's section 27. Each lands in two
  states: what lands before the candidate is true there, and the lines
  that speak of this result land with it. With them, the root README's
  note on `main` gains a paragraph on M15.
- **No accepted text is edited**: not the plan, the design, the
  security model, MVP 1.0's and the M11 candidate's claims, or the
  evidence record's first two sections, whose one wrong sentence is
  corrected in its fourth (section 5).
- **No path that the proofs' records bind** changes; the records
  themselves, under `mvp/verify/`, are derived again at the candidate.
  No file under `model/` or `mvp/firmware/` changes, and nothing of the
  tool lock. No image changes: all 713 path-independent outputs of the
  candidate's `check` (the flat and boot images, the device trees, the
  guest's files, and the test images among them) are byte for byte those
  of the second range's last whole check.
- **Nothing on the board.**

**What follows M15, by the accepted plans.** MVP 2.0's step (4), the
serialized mapping and invalidation protocol, is M16: its
[plan](mvp-m16-plan.md) is accepted (2026-12-01, `dd7eb991`); its
design is presented after this result is accepted, and its build
begins after the design's sign-off (its rule 14). Model 0.3, M17, not
one of the seven steps, has its [plan](mvp-m17-plan.md) and its
[page](architecture-model-0.3.md) accepted (2026-12-01, 2026-12-03); no
range of its build comes before this result is accepted (its plan's
rule 13). The M15 plan's Q15 is answered at this result (section 7,
item 10). S3-C.2's later steps (dynamic management, the first VS
domain that is not Linux, attestation) follow in their order, each
under a plan of its own and the responsible human's word.

## 7. What the sign-off of this range decides

1. **M15's result is accepted**, and M15 is complete.
2. **The claim**: the page `mvp/docs/claim-device.md` as it stands in
   this range (S3-C's stop (d) leaves the claim's page to this
   sign-off): the design's 4.17 with the one statement narrowed and
   the eight sentences added. Of the eight, he named the subjects of
   seven; the eighth, on the platform description's fields, he did not
   name; and the sentence on hart 0's M-level interrupt file is wider
   than his subject, naming every access that the counts leave out
   (section 2). With it, the ledger's third set, which names the
   candidate's tree and cites its gates' record.
3. **The reading of `verify`**: of M15-3g's counts that moved at their
   time limits, and of the candidate's run against the earlier records
   (section 3): in each, the differences are digests that follow from
   the derivation, and prover runs of the WP arm that end at their time
   limit in one run and inside it in another; no verdict, no count of
   goals proved, and no count of mutants killed changed, so the plan's
   stop 8 did not apply.
4. **The correction** of the second range's record (section 5), under
   the plan's stop 13.
5. **The change to a signed tool's self-test**: the card tool's case
   (section 5), which no stop of the plan names.
6. **The harness kind's limit**, 11,000: the responsible human re-set
   it on 2026-12-03, and this range records it on the public line.
7. **The units set apart, and the reading that the counts rest on**:
   7 tested accesses in no count (section 2), and the
   reading of every counted unit for a witness and a control, at this
   declaration, which no tool repeats (item 164).
8. **The gates' record kept whole**, about 53.6 MB, unless he
   says otherwise.
9. **The proofs' records derived at the candidate from the signed
   `11c681b2`**, two commits below the range's base, with the ledger's
   two pins of them moved (rows C-54 and C-56; section 3). That none
   was derived after M15-3d was accepted with the first range.
10. **The plan's Q15**, which left to this result whether a device
    path on the board comes before step (4). This result proposes the
    answer that stands unless he says otherwise: none does; M16 goes on
    as its plan has it, and a device path on the board waits for a plan
    of its own, at his direction (the plan's Q3). His other answer, a
    device path on the board first, has M16's design wait with it
    (M16's rule 14).
11. **The departures and readings** of the evidence record's third and
    fourth sections.
12. **This page's length**: 536 lines against the plan's
    soft limit of 450 for it (the plan's stop 10). The sign-off re-sets
    that limit to 550.

## Status record

```text
mvp_m15_result=accepted-if-its-range-is-on-the-public-main-with-the-responsible-human's-sign-off;otherwise-proposed
mvp_m15_result_plan=mvp-m15-plan.md;accepted-2026-11-27-4e0daa11
mvp_m15_result_design=mvp-m15-design.md;accepted-2026-11-27-5c4d9243
mvp_m15_result_build=first-range-c1107fed-2026-11-30;second-range-11c681b2-2026-12-01
mvp_m15_result_candidate=tree-c1ab1ee8774270d632934961ba7e092bebb112a1;commit-4a0bf3ba43b41dc496026b23d7f6503e4dc210ae-before-its-sign-off;records-derived-from-11c681b2
mvp_m15_result_gates=nine-and-the-board's-tier-2-gate;all-passed-2026-12-03-to-2026-12-04
mvp_m15_result_claim=mvp/docs/claim-device.md;4.17-with-one-statement-narrowed-and-eight-sentences-added;six-subjects-decided-2026-12-02;the-page-as-it-stands-decided-by-this-sign-off
mvp_m15_result_counts=requests-73;messages-20;boots-77;pauses-and-terminations-2;attacks-8;apart-7
mvp_m15_result_units=each-counted-unit-read-for-a-witness-and-a-control-at-this-declaration;no-tool-repeats-it
mvp_m15_result_ledger=third-set;M15-C01-to-M15-C07;M15-N01-to-M15-N21;counts-held-to-the-gates'-record
mvp_m15_result_review=the-tools-and-the-words-one-round-fifteen-findings-all-taken;the-result-one-round-nineteen-findings-all-taken
mvp_m15_result_board=nothing-run-on-a-board
mvp_m15_result_correction=the-second-range's-removal-test;stop-13;no-verdict-changed
mvp_m15_result_sent=nothing
mvp_m15_result_next=MVP-2.0-step-4-M16-under-its-accepted-plan;Q15-at-this-result
```
