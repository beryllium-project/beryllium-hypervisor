<!-- SPDX-License-Identifier: GPL-3.0-only -->
<!-- Copyright (C) 2026 James Morris <jmorris@namei.org> -->

# MVP M18 evidence record

This record holds the evidence of M18's build, M18-3, and of M18-4, the
words and the gates, made under the accepted
[M18 plan](mvp-m18-plan.md) (accepted 2026-12-06, `bbafea38` on
`main`),
[Revision 7 of the security model](security-model-v1.md#revision-7-2026-12-07-restart-resume-and-notifications-under-static-management)
(accepted 2026-12-07, `688121de`), and [design](mvp-m18-design.md)
(accepted 2026-12-07, `0c445a97`). It grew with the work: one section
for each range of commits that came to the responsible human. Its last
section, M18-4's, also holds M18's result, which has no page of its
own. It records what was run, when, on which content, and what it
printed; it makes no claim beyond those lines. Every run of record here
is under emulation, on the workstation `l1` (an Intel i9-14900K, 24
cores and 32 threads, 62 GB, Fedora 44). Development checks, on the
workstation and on a second host, are told as such, and no record rests
on them. Nothing here ran on a board.

## M18-3: the build

### Outcome first

Each package's exit (the design's 7.1), and what of it this range holds
at its last code commit. Two sets of checks show each exit. The first is
the chain of checks that a coding sub-agent ran at the package's last
tree, on the workstation, one check at a time, each from a clean clone
(the whole `./mvp/mvp check`, the U-Boot rehearsal, `./be model-check`,
the CHERI check, and the comparison of every accepted image with the
base's, the design's 6.3, condition 1 (c)), with the owner session's own
runs. Each such tree equals the commit's tree that is named with it,
outside the claim ledger's files and seven planning pages that the
range's base holds and the trees of the work did not; where a tree
differs from its commit's in more, that is said. The second is the
checks of record, one at each of the range's commits ("The checks at
this range", below).

- **M18-3a, the scenario `restart` and its tools.** Exit: "Static: the
  policy checker passes `restart` and refuses each negative of 5.3,
  row 20; the partition and boundary checkers pass its tables; every
  other scenario's generated files unchanged". The range holds
  `restart`'s scenario file (schema v6), its policy, its nine negative
  scenarios, its seven test scenarios, and its two guest device trees,
  with the chain of its runs as data
  (`mvp/scenarios/restart/steps.json`) (the 1st commit); the
  generator's v6 checks, its management calls, its header, and its v6
  expectation, the pristine copy of each restartable VS domain, and the
  partition tools' rows for the copy and for the doorbell's route (the
  2nd); and the Make rows that put `restart` among the scenarios that
  `check` generates, checks, and runs (the head of the 5th).
  - The policy checker's self-test passes `restart` and refuses each of
    its nine negatives as the negative declares; the partition tool
    places each restartable VS domain's 4 MiB copy, read by its own
    hart alone, between the staging reserve and the first window, and
    the partition checker refuses a copy in any other hart's physical
    access profile. The owner session ran both tools' self-tests over
    every accepted scenario, and found each accepted scenario's
    descriptor byte for byte the base's.
  - What the runs show: from the 5th commit, each whole check generates
    and checks `restart`'s records, runs its negatives as each declares,
    and generates and checks its partition descriptor. The 5th commit's
    check of record printed, for `restart`, each line here without its
    digests: `BE_MVP_SCENARIO: PASS name=restart harts=0,1,2 images=2`,
    with one such line for each of its seven test scenarios;
    `BE_MVP_POLICY: PASS scenario=restart grants=13 flows=2 checks=8`,
    likewise; the refusal of each of its nine negatives as it declares,
    with `BE_MVP_POLICY_NEGATIVES: PASS negatives=37`, where the 4th
    commit's check had 28; `BE_MVP_PARTITION_GEN: PASS scenario=restart
    images=1 max_entries=9`; and `BE_MVP_PARTITION_CHECK: PASS
    image=restart identity=c0c185cb24a0 profiles=8,8,9`. Each later
    check of record printed the same lines. The chain at the 5th
    commit's tree passed: its whole check from 2026-12-08 22:43:35Z to
    2026-12-09 00:01:11Z (124 QEMU runs in 130 attempts; the device
    path's test rows 132 in 132; `remap`'s 44 in 44; no row of
    `restart`'s yet). At every chain's end, from the 5th commit's on,
    the comparison of the accepted images with the base's found 750 of
    them equal by path (246 flat images and 504 boot images, the CHERI
    monitor's 18 and the board's hostile-monitor images' 6 among them),
    none differing, none on one side alone, and `restart`'s 12 at the
    head alone: `C1C PASS equal=750 flat=246 boot=504 cheri_monitor=18
    k3=6 differ=0 only_base=0 only_head=0 restart_new=12`. At the 5th
    commit's tree that step passed on its second run: its first stopped
    in the base's build, before any comparison, by a defect of the
    work's own driver of the step, not of a commit. The base was the
    design's signed tip, `0c445a97`; from M18-3b's last chain on, with
    the guest's change applied to it, since the head held that change.
- **M18-3b, a VS domain's own restart.** Exit: "Run 4 of 5.2; rows 1 to
  5 and 19 of 5.3, and row 15 for the table's rows 1 to 4 and 6 to 8;
  the own restart's path measured (4.10)". The range holds hart 0's fill
  of the copies, its comparison, and their publication; the restart's
  steps at the VS-domain hart, made through the executor, and the
  record's handoff; the resume tail's branch; and the doorbell's route,
  delegated and not yet raised (the 3rd commit); `restart`'s monitor,
  its boot image, and its boundary-off copy in the build (the 4th);
  `restart` in `check` (the 5th); the guests' role programs (the 6th);
  and `restart`'s test rows for rows 1 to 5, 15, and 19 of 5.3, their
  judge (`mvp/tests/check-restart.py`), the evidence bundle's rules for
  them, and `restart`'s own seven runs in the ordinary suite, with the
  start state held whole (the 7th, which holds M18-3c too: "The
  commits", below). Run 4 of 5.2 is `restart`'s own runs: VS domain 1's
  own reboot, and its panic under `panic=-1`, each restart it.
  - The chain at M18-3b's last tree, an earlier tree of the 7th commit's
    work, passed: its whole check from 2026-12-09 05:45:16Z to 07:08:22Z
    (131 QEMU runs in 144 attempts; each of the 13 refused attempts a
    boundary-off, `rva23`, or `plic` run whose firmware booted on a hart
    other than hart 0, made again; `restart`'s seven own runs each at
    its first attempt; its test rows 44 runs in 44 attempts; its image
    check's mutation test 213 for each toolchain; the evidence bundle's
    self-test 257 of 257); then the U-Boot rehearsal (7 cases), `./be
    model-check` (07:19:32Z to 07:24:17Z), the CHERI check (246 plain
    images equal to a reference build), and condition 1 (c), each PASS.
  - The own restart's path: "The restart's paths measured, and the
    margin", below.
- **M18-3c, the vocabulary.** Exit: "Runs 1 to 3 of 5.2; rows 6, 7, 8
  (the RESUME and the answer), 9 (the pause), 10, 13, 14 (its second
  case), and 15 (the table's rows 9 to 11) of 5.3; a peer's path
  measured (4.10)". The 7th commit holds, beside M18-3b's last two parts
  (above), FIDs 2 and 3 (resume, and a peer's restart), rows 9 to 11 of
  4.4's table, and the answers in their order; `restart`'s chain for
  runs 1 to 4, its trees, their bootargs, and the calls of its
  expectation; the vocabulary's test switches and rows, and the
  checkers' rules for them; and the retry of a run over the margin ("The
  restart's paths measured, and the margin", below). The guest's calls
  of FIDs 0 to 3 are in the 6th.
  - The chain at the 7th commit's tree passed: its whole check from
    2026-12-09 20:54:52Z to 22:23:29Z (131 QEMU runs in 141 attempts;
    `restart`'s test rows 67 runs in 72 attempts, 2 refused and 3 over
    the margin, each made again and passing at its second attempt);
    the U-Boot rehearsal (22:24:32Z to 22:33:40Z), `./be model-check`
    (22:34:40Z to 22:40:15Z), the CHERI check (22:41:15Z to
    23:07:54Z), and condition 1 (c) (23:08:54Z to 23:16:36Z), each
    PASS.
- **M18-3d, the notifications.** Exit: "Runs 5 and 6 of 5.2; rows 8
  (the NOTIFY), 9 (the notification), 11, 12, 14 (its first case), 15
  (the table's row 5), 17, 18, and 21 of 5.3; the notices measured
  (4.10)". The 8th commit holds FIDs 4 and 5 (notify, and take),
  NOTIFY and the notice, the doorbell's raise and its arming, row 5 of
  4.4's table, and a restart's notices; `restart`'s chain for runs 5
  and 6; the notifications' test switches and rows, and the checkers'
  rules for them; and the guest module's opening comment. The module's
  doorbell handler and its log of takes are in the 6th.
  - The first chain at the 8th commit's tree stopped in its first
    step, in M11's test of the firmware's own additions: the row
    `d6-vs-first`, under plain PMP, found hart 5 still at QEMU's reset
    ROM (`0x1000`) when the payload shut the machine down, about a
    second after its start; the same row passed under Smepmp in the
    same step. The owner session read it as a start-up race of that
    test under the check's own parallel build, not of this range's
    code, which changes nothing under `mvp/firmware/` or `bringup/`;
    the chain ran again from its first step, with a second such failure
    a stop.
  - The second chain passed: its whole check from 2026-12-10 02:25:32Z
    to 03:57:39Z (131 QEMU runs in 140 attempts; the firmware's test
    44 of 44; `restart`'s test rows 87 runs in 94 attempts, 6 refused
    and 1 over the margin, made again and passing); the U-Boot
    rehearsal (03:58:42Z to 04:07:47Z), `./be model-check` (04:08:49Z
    to 04:13:54Z), the CHERI check (04:14:54Z to 04:41:30Z), and
    condition 1 (c) (04:42:33Z to 04:50:09Z), each PASS. Its tree is
    the commit's but for the guest module's opening comment ("The
    points of re-proof", below).
  - The notices: "The restart's paths measured, and the margin",
    below.
- **M18-3e, the model.** Exit: "The gate passes in `./be
  model-check`". The 13th to the 19th commits hold the lifecycle
  model's seven modules under `model/proof/` (`LifecycleModel.v`,
  `LifecycleFacts.v`, `LifecycleRestart.v`, `LifecycleInvariant.v`,
  `LifecycleClaims.v`, `LifecycleAssumptions.v`, and
  `LifecycleProgress.v`), and its gate, `model/tests/run-lifecycle.sh`,
  with its self-test, run by one line of `model/Makefile`.
  - `./be model-check` at the 19th commit's `model/`, on the design's
    signed tip, passed on 2026-12-08 from 17:15:13Z to 17:25:28Z, the
    lifecycle gate's line among it: `PASS modules=7 statements=222
    theorems=44 lemmas=178 reports=44 closed=44 obligations=6
    self_test=54`. The seven commits, as they land (the 13th and the
    15th each a fold of two of the work's commits), each compiled from a
    clean archive of its `model/` on 2026-12-08, from 17:56:47Z to
    18:04:58Z: each clean, each report closed, no axiom. The chains of
    the other packages ran no lifecycle gate: their trees did not hold
    the model's commits. Since those runs the 18th commit has gained one
    comment, at the theorem that the review round's third finding names
    ("The review round", below); no statement or proof changes. The
    model mode's checks of record passed at each of the 13th to the 19th
    commits ("The checks at this range", below), and the lifecycle
    gate's line at the 19th was the one above.
- **M18-3f, the hostile-monitor rows, and every row in `check`.** Exit:
  "Row 16 of 5.3; every row of 5.2 and 5.3 in `./mvp/mvp check`; then
  the re-proof of 7.2, point 2, at this tree". The 9th commit holds
  row 16's rows (M11's hook with a table of `restart`'s for the stores
  of hart 2, and the protocol's hooks as test switches at the honest
  sites on harts 0 and 1), every row of 5.2 and 5.3 in `./mvp/mvp
  check`, and the counts of 5.5 (the judge's `counts` command, and its
  record in the bundle). The 10th puts the restart checkers' comments
  in plain words, and names `restart`'s pair of guest trees in a
  comment of `mvp/guest.mk`; the 11th and the 12th hold the fixes of
  the range's review round, with what the owner session's reviews of
  them asked ("The review round", below).
  - The first chain, at an earlier tree of the 9th commit's work,
    stopped in its whole check at 11:49:22Z on 2026-12-10: the test row
    `t-notify-restarting`, on GCC, ended `BE_MVP:FAIL tick` at VS
    domain 1's second run's shutdown, with no tick probe for that run
    (the landing's first decision, below, has the cause). The fix is
    data alone: a step `W1000` before the last step of VS domain 1's
    later lists, in 51 rows. The chain ran again from its first step.
  - The second chain passed, on 2026-12-10 from 12:58:03Z to 15:24:46Z:
    its whole check from 12:59:03Z to 14:32:10Z (131 QEMU runs in 136
    attempts, 4 refused and 1 over the margin, made again and passing;
    the device path's test rows 132 in 132; `remap`'s 44 in 44;
    `restart`'s test rows 100 runs in 100 attempts, none over the
    margin; the counts `BE_MVP_RESTART_COUNTS: n=2 m=13108220 p=15
    k=18 j=53 taken=36 apart=62`); the U-Boot rehearsal (14:33:13Z to
    14:42:18Z, 7 cases), `./be model-check` (14:43:20Z to 14:48:25Z),
    the CHERI check (14:49:25Z to 15:16:01Z, 246 plain images), and
    condition 1 (c) (15:17:04Z to 15:24:39Z), each PASS. Its tree is
    the commit's but for the guest module's opening comment.
  - Every row of 5.2 and 5.3 is in `check`: 5.2's runs 1 to 6 are
    `restart`'s own runs, the stages of one boot, run on each of its
    machine rows; 5.3's rows are `restart`'s test rows, each case of
    5.3 mapped to its rows in `mvp/tests/restart-cases.json`.
  - Point 2 of 7.2: `verify`, every suite, at the content of the last
    commit of M18-3f's work; its second run ended on 2026-12-11 with
    status 0 and no verdict changed ("The points of re-proof", below).
- **M18-4, the words and the gates**, has not begun.

### The commits

The range is 21 commits over `1f80b32e`, the public `main` of
2026-12-10: 19 that change code, the words, and this record. The 19 are
M18-3a's two; M18-3b's three, the last of them M18-3a's last Make rows
too; the guests' one, which holds their parts of M18-3b to M18-3d;
M18-3c's one, which holds M18-3b's last two parts too, and M18-3d's one,
each with the tools' chain of its runs; M18-3f's two; the review round's
two fixes; and M18-3e's seven. The order differs from the packages'
letters, so that each commit builds, each package's last commit but
M18-3b's equals a tree at which a whole check ran, and each fix is made
once:

- The tools come first: the generator's v6 header (the 2nd commit) is
  what the monitor's restart code compiles against.
- `restart` joins the build where its monitor first exists. The tools'
  Make rows put `restart` among the scenarios that `check` generates
  and among the partition scenarios, and their partition rule needs
  the monitor's block, which defines `restart`'s partition ELF. So
  those rows head the 5th commit, with the monitor's first checks of
  `restart`'s images.
- The guest comes after the 5th commit, so that the 5th commit's tree
  equals, outside the ledger, a tree at which a whole check and its
  chain ran before the guest changed.
- Each package's commits end where a whole check ran: the 5th, the 7th,
  the 8th, and the 9th each equal a tree at which a coding sub-agent's
  chain passed ("Outcome first", above); M18-3b's last tree has no
  commit of its own (below). Three of the work's later changes are
  folded back into the commit that first needs them: each branch of
  `post_line` (`mvp/src/mvp-sbi.c`) made a whole statement, into the 3rd
  (the M8 verifier's token tool reads that file raw, every branch
  together); M18-3c's end, the margin's retry among it, into the 7th;
  and a self-test case of the notices' paths, into the 8th. The guest's
  two commits of comments alone, in its module's opening text, land in
  the 8th.
- The judge's rules for M18-3c and the tools' chain of runs 1 to 4 are
  one commit, the 7th: between them, `check` fails.
- M18-3b's last two parts (its test rows, their judge, and the bundle's
  rules for them; then its own runs in the ordinary suite) are folded
  into the 7th commit, M18-3c's. At their trees the row that hung
  (`c-canary`) declares one end, the fault; its second end,
  `run-timeout` with VS domain 1 silent in its run 2, needs the 7th
  commit's protocol of stages, so a whole check at either tree could
  fail by chance, as a second host's checks showed ("The checks at this
  range", below); and the second end does not apply to them without
  conflicts (two blocks of the capture checker, seven of the judge). So
  M18-3b's last tree, at which its chain ran, is an earlier tree of the
  7th commit's work, and no commit of the range has it (the landing's
  second decision, below).
- The plain words (the 10th commit) follow the last package's code: 77
  lines of comments, docstrings, and two self-test case names in
  `mvp/tests/check-capture.py` and `mvp/tests/check-restart.py` that
  named review items or the sections of working documents. Each
  file's syntax tree equals its parent's but for docstrings and the two
  case names, and each checker's self-test prints at the commit what it
  prints at its parent. The same commit holds two lines of comment in
  `mvp/guest.mk`, which name `restart`'s pair of guest trees beside the
  others and cite the design's 4.13; every line of that file that is
  not a comment is as before, and no row of the ledger names it.
- The review round's two fixes (the 11th and the 12th) come after the
  plain words. The 11th also makes the judge's comments say what its
  code does (the `rows` token's eight fields; what each of the restart
  path's seven intervals measures), with its syntax tree outside
  docstrings unchanged; the 12th also holds the store-conditional's
  place (item 50 of "Departures and readings for review", below) and
  the two mutations that the owner session's reviews asked.
- M18-3e comes last: its commits change nothing outside `model/`. Two
  of them are folds of two of the work's commits each (the 13th and the
  15th), each applied with no conflict. The 18th holds one comment of
  the owner session's beside its own change, at the theorem that the
  review round's third finding names, since it is the commit that last
  changes `model/proof/LifecycleClaims.v`.

| # | Package | Commit |
| --- | --- | --- |
| 1 | M18-3a | mvp: the scenario restart, schema v6, its policy and its trees (M18-3a) |
| 2 | M18-3a | mvp: the generator's schema v6, its expectation, and the copies (M18-3a) |
| 3 | M18-3b | mvp: a VS domain's own restart, at its hart and at hart 0 (M18-3b) |
| 4 | M18-3b | mvp: restart's monitor in the build, its restart on its hart (M18-3b) |
| 5 | M18-3b (and M18-3a's Make rows) | mvp: restart joins check: its records, negatives, images, runs (M18-3b) |
| 6 | the guests' parts of M18-3b to M18-3d | mvp: the plain guest's restart roles, calls, and doorbell |
| 7 | M18-3b's last two parts (and the tools' fixes), and M18-3c (and the tools' chain) | mvp: restart's tests and own runs, and the vocabulary (M18-3b, M18-3c) |
| 8 | M18-3d (and the tools' chain, the guest's comments) | mvp: the notifications: notify, take, and a restart's notices (M18-3d) |
| 9 | M18-3f | mvp: restart's hostile-monitor rows, and the counts of 5.5 (M18-3f) |
| 10 | M18-3f (plain words) | mvp: plain words in the restart checkers' comments (M18-3f) |
| 11 | M18-3f (the review's fix) | mvp: the restart judge binds each save to its place and size (M18-3f) |
| 12 | M18-3f (the review's fixes) | mvp: the image checker holds the restart's orders in place (M18-3f) |
| 13 | M18-3e | model: the lifecycle model, its facts, and restart's runs |
| 14 | M18-3e | model: the lifecycle model's invariant |
| 15 | M18-3e | model: the lifecycle model's obligations |
| 16 | M18-3e | model: a run of three VS domains |
| 17 | M18-3e | model: the harts' own steps reach a quiet state |
| 18 | M18-3e | model: no wait on a guest |
| 19 | M18-3e | model: the lifecycle model's gate |
| 20 | words | mvp: the words of M18-3: README, guide, and disclosure |
| 21 | evidence | planning: M18's evidence record, its build |

The 19 code commits fold 98 of the work's commits, with the owner
session's one comment: 94 whole, one of them (`post_line`'s, above)
split by file between the 3rd and the 5th; and one file alone of each of
four more: the guest's pins file from three of the commits that handed
one coding sub-agent's tree to another, at the 6th, the 7th, and the
8th, and the judge's file from a fourth, a self-test case of the
notices' paths, at the 8th (above). The working commits that moved the
claim ledger's pins alone, and the rest of those that handed one coding
sub-agent's tree to another for a check, are not landed. The 6th, the
7th, and the 8th commits each meet another package's lines in
`mvp/guest/pins.txt`; each such meeting keeps both packages' lines. Each
commit refreshes the ledger's pins of the files that it changes, each
moved pin's note keeping its earlier text and gaining one sentence on
what that commit changes in that file; the 7th commit, which folds three
steps of the work, gains one for each step that changed a file, 17 for
its 12 files: 53 sentences in all, drafted by a coding sub-agent at the
owner session's ask and read by the owner session. The 11th commit moves
no pin, since no row pins the judge, and the 13th to the 19th move none.
Of the ledger's 318 pins, of 151 files, 60 pins of 17 files move along
the range, 191 times in all; at each of the range's commits each pin is
its file's SHA-256, by the ledger's check at each commit as built and in
each check of record.

### The points of re-proof

The design's 7.2 has four points; this range has run the first two.

**Point 1, at each package's end: `./be model-check`, stage 1's
readings gate among it.** Each ran on the workstation, from a clean
clone, at the tree that its package ended on:

| Package's end | The tree | Ran (UTC) | Result |
| --- | --- | --- | --- |
| M18-3a, and M18-3b's first part | the 5th commit's | 2026-12-09, 00:12:20Z to 00:17:55Z | PASS |
| M18-3b | M18-3b's last tree, an earlier tree of the 7th commit's work | 2026-12-09, 07:19:32Z to 07:24:17Z | PASS: stage 1 `theorems=26 assumptions_closed=26 citations=100`; the input ring's proofs; M16's protocol model `modules=9 statements=163 theorems=36`; Model 0.3 `statements=220`, its differential `cases=395 agree=395`; the policy differential `comparisons=241` |
| M18-3c | the 7th commit's | 2026-12-09, 22:34:40Z to 22:40:15Z | PASS |
| M18-3d | the 8th commit's, but for the guest module's opening comment | 2026-12-10, 04:08:49Z to 04:13:54Z | PASS |
| M18-3e | the 19th commit's `model/`, on the design's signed tip | 2026-12-08, 17:15:13Z to 17:25:28Z | PASS, the lifecycle gate's line among it |
| M18-3f | the 9th commit's, but for the same comment | 2026-12-10, 14:43:20Z to 14:48:25Z | PASS: stage 1 `theorems=26 citations=100 layout_sha256=954585062acd`; M16's protocol model `modules=9 statements=163`; `BE_MODEL03: PASS statements=220`; the policy differential `instances=4 mutations=91` |

At each of the range's commits its check of record ran `./be
model-check` too ("The checks at this range", below, gives each one's
time), and each printed the same lines of the gates that the range's
base holds: stage 1 `theorems=26 assumptions_closed=26 citations=100
layout_sha256=954585062acd`; M16's protocol model `modules=9
statements=163`; Model 0.3 `statements=220`, its differential `cases=395
agree=395`; and the policy differential `comparisons=241`; from the
19th, the lifecycle gate's line too. The 8th's second check printed the
same lines, and so did the gates' `./be model-check` at the 20th, the
lifecycle gate's among them. The 12th's two checks failed before they
reached it; its `model/` is the 11th commit's.

Stage 1's readings gate passed at each end
(`BE_MODEL_CONCRETE_READINGS: PASS files=6 citations=100`): the range
adds and removes no symbol that stage 1 cites. Its readings list gives
each cited symbol's text at the head against the base's. Of the 99
cited symbols, from M18-3b's first commit on, the text of 25 changes,
each inside a `BE_MVP_RESTART` conditional alone: with the define
undefined, each one's text is the base's, line for line and token for
token (the design's 6.3, conditions 1 (a) and 2, checked at each
package's end over every file under `mvp/src`). The list at that point
was `READINGS-LIST cited=99 same=74 restart=25 changed=0 missing=0`;
the 25 are:

- `mvp/src/mvp-hart.c`: `apply`, `be_mvp_control_record`, `complete`,
  `domain_request`, `domain_transition`, `settle`, `target_state`;
- `mvp/src/mvp-hart.h`: `be_mvp_control`, `be_mvp_mgmt_state`;
- `mvp/src/mvp-hartmain.c`: `be_mvp_hart_main`;
- `mvp/src/mvp.h`: `be_mvp_phase`, `be_mvp_record_type`,
  `be_mvp_target_state`;
- `mvp/src/mvp-runtime.c`: `answer`, `be_mvp_runtime_main`, `deliver`,
  `log_launch`, `publish_blocks`;
- `mvp/src/mvp-sbi.c`: `be_mvp_mgmt_decide`, `be_mvp_post_denial`,
  `be_mvp_post_fail`, `be_mvp_post_mgmt_request`,
  `be_mvp_post_shutdown`, `sbi_srst`, `serve_record`.

At M18-3c's end the list was `cited=99 same=73 restart=26 changed=0
missing=0`, and at M18-3d's and at M18-3f's ends `cited=99 same=71
restart=28 changed=0 missing=0`: `sbi_mgmt` in `mvp/src/mvp-sbi.c`
joins the 25 at M18-3c's end, and `domain_shutdown` in
`mvp/src/mvp-hart.c` and `be_mvp_handle_exit` in `mvp/src/mvp-sbi.c`
at M18-3d's; M18-3f adds none. No cited
symbol's text changes with the define undefined (`changed=0`), and
none is missing. Stage 1's statements are about the plain monitors,
whose sources compile none of the conditionals' text; stage 1 is not
asserted of `restart`'s images (6.4).

**Point 2, before any of M18-3 is integrated: `verify`, every suite.**
It ran at the content of the last commit of M18-3f's work, which is
the 9th commit's content but for the guest module's opening comment,
with the proofs' records derived there in place on a scratch commit
(tree `fc1104b4`), on the plain monitors that the tree builds, GCC's
and Clang's:

- The sequences check on the records as committed failed there, as
  it must once the plain guest's Image size changes (the mechanism of
  the MVP README's items 151 and 173): `BE_MVP_LITMUS_SEQUENCES: FAIL
  be_mvp_runtime_main@gcc differs from sequences.txt`. The guest's
  Image grows by 16 KiB in the range (to 2,511,780 bytes, its
  `image_size` `0x29aca0`). The derivation in place gave `symbols=55
  changed_digests=1`, the one changed digest GCC's
  `be_mvp_runtime_main`, into which GCC folds the plain guest's size;
  then `BE_MVP_TARGET_DIGESTS: PASS files=13`,
  `BE_MVP_LITMUS_SEQUENCES: PASS elfs=4 symbols=89 lines=308
  elf_files=equal`, and the litmus tool's self-test `cases=75`. `./be
  model-check` at the scratch commit passed.
- **The first run** began `verify` at 15:35:22Z on 2026-12-10, and was
  ended at about 18:31Z, in its tenth and last suite (the ring's
  bounded model check), when the workstation lost power. Each of its
  nine ended suites printed the line of the M16 candidate's verifier
  record
  (`mvp/results/20261207-verify-m16-candidate/`), but for one field:
  the token-equality suite's range, `mvp/src/mvp-sbi.c:264-387` where
  the record has `204-327`, with each of its five functions 60 lines
  later, and the same 686 tokens and 3 directives. The lines are:
  the sequences `PASS elfs=4 symbols=89 lines=308 elf_files=equal`;
  the target digests `PASS files=13`; the token tool's self-test `PASS
  cases=28`; the token equality `PASS tokens=686`; the qualification
  `PASS arms=9 qualified=6 not_run=0`; the litmus suite `PASS
  premises=9 controls=12 never=10 sometimes=12 not_run=0`; the WP arm
  `OPEN goals=134 proved=130 ... mutants=24 killed=18`; the CN arm
  `OPEN goals=55 proved=5 ... mutants=24 killed=1`; and the bounded
  model check of Leaf A `SUCCESSFUL properties=336 failed=0 ...
  mutants=24 killed=22 ... unwind=4`. The ring's bounded model check
  and the near-limit list did not end; the record has them `OPEN
  ... properties=14931 checked=13547` and `LISTED ... crossed=265`.
- **The second run** derived the same tree again in a fresh clone,
  passed `./be model-check` at its scratch commit, and began `verify` at
  21:03:36Z; it ended at 02:51:09Z on 2026-12-11 (20,853 s), with status
  0 and the clone clean after it. Each suite's verdict is the M16
  candidate's record's: each of the nine that the first run ended
  printed the line that it printed there, the ring's bounded model check
  `OPEN functions=14 ... properties=14931 checked=13547`, and the
  near-limit list `LISTED kinds=12 runs=4436 untimed=1 near=0
  crossed=265`. No verdict changed: not the plan's stop 9. Against the
  candidate's record, 11 of the verifier's 32 record files differ once
  each run's metadata is set aside, each read file by file: the line
  numbers that the range's 60 added lines of `mvp/src/mvp-sbi.c`, above
  the leaf and under `BE_MVP_RESTART`, move, in the token gate's range
  and in the mutants' sites (with the numbers set aside, the CN and CBMC
  mutants' files are equal); the digests of the records derived in
  place, in `litmus.txt`, L1's program being the same; runs at their
  time limits, unproved either way (the qualification's
  `wrong-implementation` case, `timeout=3` for `failed=1 timeout=2`, and
  the WP vacuity check's `vacuity-ensures`, `timeout=1` for `failed=1`)
  or killed either way (mutants m14 and m17, by other goals at their
  limits); CBMC's counterexample of the recorded `room` defect (erratum
  S-5), with another buffer and `n` and the same verdict; and times.

`verify` covers the plain monitors' leaves, as recorded; it says nothing
of `restart`'s images, whose guarded code no accepted proof covers
(7.2). Among the bound inputs of 6.4, the range's commits change one
thing after the content at which `verify` ran: the guest management
module's opening comment (`mvp/guest/mgmt/be-mgmt.c`), from the guest's
two commits of comments alone, which land in the 8th commit. Those
commits move no byte: the guest built again with every pin matching, and
the module's tokens equal with the CHERI option and without it. The 10th
to the 19th commits change no bound input: the 10th to the 12th change
test tools and one comment of `mvp/guest.mk` (the bound inputs name
`mvp/guest/`, a directory), and the model's seven `model/` alone. At
each check of record the guest's pins match: `BE_MVP_GUEST_PINS: PASS
files=30 image_bytes=2511780` from the 6th commit on, and
`image_bytes=2495396` before it; the 8th's and the 12th's second checks
printed the first.

Point 3, the target digests and the litmus record derived from his
signed commit, comes after his sign-off of this range, at M18-4. Until
then the committed records do not hold at the range's commits: the
target digests' check fails from the 3rd commit, the first that changes
two of the files that they pin, `mvp/src/mvp-sbi.c` and `mvp/src/mvp.h`
(whose tokens, with the define undefined, are the base's); and the
litmus record's sequences check fails from the 6th, on GCC's
`be_mvp_runtime_main` alone, which the guest's size moves (the mechanism
of the MVP README's item 151), as the MVP README's open item 194 says.
The verifier's records above are scratch. Point 4 is the candidate's.

### The soft limits

The design's 7.4 sets the limits by kind, each counted from the commit
before M18-3's first, the design's signed tip `0c445a97`: added lines
that are neither blank nor a comment alone, the comments' state
followed through each whole file, each line in the kind that its path
gives. The responsible human re-set five of them: on 2026-12-08 the
monitor's from 1,500 to 4,000, the guest's from 600 to 1,400, the
generators' from 1,200 to 2,400, and the model's from 4,000 to 6,000,
with his choice of the executor form for the restart's privileged
steps; and on 2026-12-09 the test tools' from 7,000 to 12,000, and
later that day to 14,000, each with one of his two decisions on the
restart's margin ("The restart's paths measured, and the margin",
below). At this range's last code commits:

| Kind | Soft limit | Lines |
| --- | --- | --- |
| The monitor (`mvp/src`), with the test images' switches | 4,000 (the design's 1,500) | 3,178 |
| M-mode code | 0 | 0 |
| The generators and the policy checker: schema v6, the copy's row and its checks, the management calls, the trees, and their negatives' checks | 2,400 (the design's 1,200) | 1,930 |
| The test tools and checkers: the judge, the oracle's reads, the checkers' rules, the counter of 5.5, and the bundle (the rows' data counted apart, below) | 14,000 (the design's 7,000; 12,000 from 2026-12-09, 04:00Z) | 12,574 |
| The guest: the management module's calls and doorbell handler, and the role programs | 1,400 (the design's 600) | 1,224 |
| The model: the lifecycle's modules and their gate script | 6,000 (the design's 4,000) | 5,137 |
| The litmus tests | 0 | 0 |

No kind passes a limit in force. Five pass the design's own limit, each
first at one commit: the generators at the 2nd (1,801, past 1,200), the
monitor at the 4th (2,064, past 1,500), the guest at the 6th (1,224,
past 600), the test tools at the 7th (9,137, past 7,000), and the model
at the 17th (4,330, past 4,000). Each limit was re-set before any commit
of the work passed it. The message of each commit at which a kind first
passes a limit says so, with the limit as he re-set it: the 2nd, the
4th, the 6th, the 7th, the 9th (the test tools at 12,212, past 12,000),
and the 17th. The counts at the commits where they were taken:

- the monitor: 1,233 at the 3rd commit, 2,064 at the 4th, 2,068 at the
  5th, 2,479 at the 7th, 2,971 at the 8th, and 3,178 at the 9th;
- the generators: 732 at the 1st, 1,801 at the 2nd, 1,802 at the 6th,
  1,898 at the 7th, and 1,930 at the 8th;
- the test tools: 1 at the 2nd, 1,850 at the 3rd, 2,905 at the 4th,
  3,931 at the 5th, 9,137 at the 7th, 10,862 at the 8th, 12,212 at the
  9th, 12,211 at the 10th, 12,346 at the 11th, and 12,574 at the 12th;
- the guest: 1,224 at the 6th;
- the model: 1,094 at the 13th, 3,142 at the 14th, 3,751 at the 15th,
  3,801 at the 16th, 4,330 at the 17th, 4,457 at the 18th, and 5,137 at
  the 19th.

Scenario data, pins, fixtures, generated files, and the claim ledger are
counted apart, as M16's were: 5,193 lines at the range's last code
commit, as at its tip before the review round's fixes, among them
`restart`'s scenario, its negatives and test scenarios, its chain of
runs, its rows' declaration (`mvp/scenarios/restart/tests.json`), and
its tables for M11's hook.

### The checks at this range

All on the workstation, on 2026-12-11, after the verifier's second run
had ended, each from a clean clone of the commit's tree, under a umask
of 022 and with no compiler cache, by the checks' drivers: each check on
a set of eight CPUs, up to three sets at once (CPUs 0 to 7 and 8 to 15,
on the performance cores, and 24 to 31, efficiency cores), but the
second checks of the 8th and the 12th commits, each of which ran alone
of the range's checks: the 12th's on CPUs 0 to 7, and the 8th's on 0 to
5 and 12 to 15, where the owner session moved it before its first run of
the emulator (item 67, below). The efficiency cores took the checks of
the 1st, the 2nd, and the 3rd commits, which run none of `restart`'s
rows, and of the 14th, the 16th, and the 19th, which run no whole check.
The commits checked are the range's as composed, before their final
messages; the first checks of the 7th and later commits ran at commits
composed before the landing's second decision (below) moved M18-3b's
last two parts into the 7th. Each commit checked has the tree that its
commit has here, each compared, and each final commit keeps its tree.

- **At each of the 1st to the 12th commits**: one whole `./mvp/mvp
  check`, and then `./be model-check`; at the 13th to the 19th, which
  change files under `model/` alone, the model's mode: `./be
  model-check`, the claim ledger's check, a compile of the lifecycle
  modules present at that commit with their closure reports (the gate
  compiles them only from the 19th), and the licence check, which reads
  `model/`, with no whole check. Each passed at its first run but the
  8th's, which passed at its second, and the 12th's, whose second failed
  too, and for whose code the gates' whole check at the 20th stands, by
  the responsible human's answer (below); and each clone was clean after
  it:

  | Commit | CPUs; from, to (UTC) | QEMU runs in attempts | `restart`'s test rows: runs in attempts | `./be model-check` |
  | --- | --- | --- | --- | --- |
  | 1st | 24 to 31; 02:55Z, 05:08Z | 124 in 130 | not built yet | passed (549 s) |
  | 2nd | 24 to 31; 05:09Z, 07:03Z | 124 in 134 | not built yet | passed (545 s) |
  | 3rd | 24 to 31; 07:03Z, 08:57Z | 124 in 138 | not built yet | passed (550 s) |
  | 4th | 0 to 7; 08:49Z, 10:14Z | 124 in 134 | not built yet | passed (291 s) |
  | 5th | 0 to 7; 07:22Z, 08:49Z | 124 in 129 | not run yet | passed (335 s) |
  | 6th | 8 to 15; 07:30Z, 08:57Z | 124 in 130 | not run yet | passed (339 s) |
  | 7th | 0 to 7; 03:49Z, 05:40Z | 131 in 138: 5 refused; 2 of `restart`'s 9 judged attempts over the margin | 67 in 70: 2 refused; 1 of 68 judged attempts over the margin | passed (333 s) |
  | 8th | 0 to 5 and 12 to 15, begun on 0 to 7 (item 67); 11:45Z, 13:20Z | 131 in 135: 4 refused; none of 7 over the margin | 87 in 88: 1 refused; none of 87 over the margin | passed (285 s) |
  | 9th | 0 to 7; 05:40Z, 07:22Z | 131 in 144: 12 refused; 1 of 8 over the margin | 100 in 102: 1 refused; 1 of 101 over the margin | passed (334 s) |
  | 10th | 8 to 15; 05:46Z, 07:30Z | 131 in 139: 5 refused; 3 of 10 over the margin | 100 in 103: 3 refused; none of 100 over the margin | passed (331 s) |
  | 11th | 8 to 15; 03:52Z, 05:46Z | 131 in 142: 7 refused; 4 of 11 over the margin | 100 in 105: 4 refused; 1 of 101 over the margin | passed (337 s) |
  | 12th | 0 to 7, its second check; 10:14Z, 11:45Z | 131 in 145: 14 refused; none of 7 over the margin | failed: `gcc/c-stale-resume`, each of its 3 attempts over the margin (item 66); the gates' whole check at the 20th stands for its code (decision 8) | not reached |
  | 13th | 8 to 15; 08:57Z, 09:03Z | no whole check: the model's mode | | passed (329 s) |
  | 14th | 24 to 31; 08:57Z, 09:07Z | no whole check: the model's mode | | passed (535 s) |
  | 15th | 8 to 15; 09:03Z, 09:09Z | no whole check: the model's mode | | passed (324 s) |
  | 16th | 24 to 31; 09:07Z, 09:17Z | no whole check: the model's mode | | passed (543 s) |
  | 17th | 8 to 15; 09:09Z, 09:15Z | no whole check: the model's mode | | passed (333 s) |
  | 18th | 8 to 15; 09:15Z, 09:22Z | no whole check: the model's mode | | passed (323 s) |
  | 19th | 24 to 31; 09:17Z, 09:30Z | no whole check: the model's mode | | passed (615 s) |

  In each whole check: the tool lock passes inside it (`roles=33
  host_only_skipped=0 closure=259`); the six sessions pass; the twins'
  step passes its three rows; the device path's test rows run 132 in 132
  attempts and `remap`'s 44 in 44, none unmet; the attempts beyond the
  runs are refused boundary-off boots, which began on a VS-domain hart
  and which the harness makes again, and, from the 7th commit, attempts
  over the margin, each made again and passing at its next attempt ("The
  restart's paths measured, and the margin", below); the image checkers
  reject 161, 165, 176, 184, and 208 mutations (two-guests, te-poc,
  anchor, `remap`, and io-service's own images) for each toolchain, as
  at the range's base, and of `restart`'s own image 210 at the 5th and
  the 6th, 213 at the 7th, 217 at the 8th to the 11th, and 236 at the
  12th; the capture checker's self-test passes 506 cases at the 1st and
  the 2nd, 515 at the 3rd and the 4th, 555 at the 5th and the 6th, 617
  at the 7th, 643 at the 8th, and 666 from the 9th, and its mutation
  test 508 mutations to the 6th and 518 from the 7th; the judge's
  self-test passes 363 cases at the 7th, 428 at the 8th, 513 at the 9th
  and the 10th, and 523 at the 11th and the 12th; the evidence bundle's
  self-test passes 226 cases to the 6th, 265 at the 7th and the 8th, and
  270 from the 9th; the guest's pins match (30 files); and the claim
  ledger's check passes (36 checks, 61 claims).

  In each model check, the gates of the range's base print the same
  lines ("The points of re-proof", above). In the model's mode, at the
  13th to the 19th: the claim ledger's check passes; the lifecycle
  modules present compile, each closure report closed, 3 modules with 45
  statements and 8 reports at the 13th, 4 with 137 and 8 at the 14th, 5
  with 171 and 36 at the 15th, 5 with 174 and 39 at the 16th, 6 with 214
  and 39 at the 17th, and 6 with 222 and 44 at the 18th and the 19th (at
  the 13th and the 14th, which hold no module of reports, with one that
  the owner session made for the check alone); and the licence check
  passes, over 1,319 files at the 13th to 1,324 at the 19th. At the 19th
  the lifecycle gate runs in `./be model-check`: `PASS modules=7
  statements=222 theorems=44 lemmas=178 reports=44 closed=44
  obligations=6 self_test=54`.
- **The first checks of the 8th and the 12th commits** ran with three
  whole checks at once (the 8th's on CPUs 8 to 15 from 02:53Z, the
  12th's on 0 to 7 from 02:51Z, the 1st's on 24 to 31 from 02:55Z), and
  each failed at the end of its QEMU suite, by the margin (item 64,
  below), and the 12th's by one boundary-off run's capture too (item
  65). Each clone was kept. Each commit was checked again alone (the
  landing's seventh decision, below): the 8th's second check passed,
  none of its 94 judged restart attempts over the margin; the 12th's
  second check failed by the margin in one row, a stop for the
  responsible human (item 66, below). By his answer (decision 8, below),
  the gates' whole check at the 20th commit, whose tree differs from the
  12th's only under `model/` and in three pages of words, stands for the
  12th's code.
- **At the 20th commit**, the words', the gates of the design's 7.3 but
  `verify`, which ran at its own point (above), one after another in one
  clean clone on CPUs 0 to 5 and 12 to 15, with the CHERI check in a
  clone of its own, from 13:23:28Z to 17:14:40Z; each passed at its
  first run, and each clone was clean after it:
  - the tool lock, which the whole check runs first: `roles=33
    host_only_skipped=0 closure=259 lock_sha256=7fba0ae202de`;
  - one whole check, from 13:23:28Z to 14:56:11Z (5,563 s): 131 QEMU
    runs in 138 attempts, 7 refused, none of `restart`'s 7 judged
    attempts over the margin; the device path's test rows 132 in 132 and
    `remap`'s 44 in 44; `restart`'s test rows 100 in 102 attempts, 2
    refused, none of the 100 judged attempts over the margin; the counts
    of 5.5, `n=2 m=13108220 p=15 k=18 j=53 taken=36 apart=62`; the
    judge's self-test 523 cases, the capture checker's 666, and
    `restart`'s image 236 mutations; the bundle `files=3169
    images=2547`;
  - the board's build gate, which runs nothing on a board, to 14:56:34Z
    (23 s): `steps=9 images=38`;
  - the U-Boot rehearsal, to 15:02:47Z (373 s): `cases=7 attempts=7
    refused=0`;
  - `kernel-repro`, the guest's Image built twice, to 15:03:48Z (61 s):
    `outputs=30 identical`, the guest's pins matching;
  - `./be model-check`, to 15:09:19Z (331 s): the lines of the range's
    base ("The points of re-proof", above), and the lifecycle gate's
    `PASS modules=7 statements=222 theorems=44 lemmas=178 reports=44
    closed=44 obligations=6 self_test=54`;
  - `./mvp/mvp evaluate`, from 15:09:19Z to 16:43:30Z (5,651 s):
    `images=2547 same=2547 differing=0`, `restart`'s images and test
    images among them. Its own whole check, in the evaluator's
    container, which no set of CPUs binds, ran `restart`'s test rows 100
    in 101 attempts, one over the margin: the first attempt of
    `gcc/t-stale-notify`, whose restart took 9,439,716 ticks: its
    handoff and its clear as usual (266,061 and 1,684,209 ticks), and
    the steps after them slower, the copy 4,048,497 and the hash
    3,344,793 ticks, about six and seven times what that row's five
    other whole checks measured (0.66 to 0.72 million and 0.45 to 0.50
    million: the gates' own, and those of the 8th, the 9th, the 10th,
    and the 11th). It was made again, and passed at its second attempt.
    Its other suites ran as the whole check's did (131 runs in 145
    attempts, 14 refused; 132 in 132; 44 in 44), with the same counts'
    line;
  - the model's evaluator, to 16:48:52Z (322 s): `Model 0.2 rootless
    evidence PASS`, with the model check's lines;
  - the CHERI check, for which `restart`'s define is off, from 16:49:00Z
    to 17:14:37Z (1,537 s): its own QEMU runs 56 in 68 attempts, 12
    refused, its sessions 6 in 8, its capture mutations 94 of 94
    rejected, and its plain images equal to a reference build's,
    `images=246 records=none`.
- **The outputs compared.** Each whole check's bundle lists its outputs
  with their SHA-256. From each whole check to the next along the range,
  the outputs that do not name the clone's directory (the flat and boot
  images, the device trees, the guest's files, and the generated
  headers; the ELF files, and the tables and records that bind their
  digests, name it, and are not compared):
  - at the 1st, the 2nd, the 3rd, and the 4th commits, the same 948,
    each equal, `restart`'s two guest device trees, which the 1st commit
    adds, among them: the monitor's changes are under the define alone;
  - the 5th adds 7, `restart`'s boundary-off copy's six images (GCC's
    and Clang's) and its partition's identity header, and changes none;
  - the 6th changes 733 of the 955 and leaves 222 equal: the guest's
    Image, init, and module, every flat and boot image that embeds the
    Image or values taken from it (234 flat images and 494 boot images,
    `restart`'s boundary-off copy's six among them), and two generated
    headers of the board's build gate's checks; no device tree changes;
  - the 7th changes 8 (that copy's six images, and the two device trees
    of `restart`'s guests) and adds 196 (`restart`'s test images: 128
    boot images, 64 flat images, and 4 device trees);
  - the 8th changes 200 (`restart`'s 198 images: 132 boot images and 66
    flat images; and the same two device trees) and adds 60 (`restart`'s
    test images: 40 boot images and 20 flat images);
  - the 9th changes 153 (`restart`'s images: 102 boot images and 51 flat
    images) and adds 36 (`restart`'s test images: 24 boot images and 12
    flat images);
  - at the 10th and the 11th, all 1,247 equal to the 9th's; and at the
    20th, in the gates' whole check, all 1,247 equal to the 11th's (the
    12th's two checks, which failed, wrote no list).
- **The text checks**: the release clone's code check at each of the 20
  commits that change code or words, each against its own parent, and
  its plan check of this record's commit, on the final commits; this
  commit's message reports them. Before them, at the 20th commit as
  composed, the release clone's check of a result passed on 2026-12-11
  (the documentation's source check and site build, the claim ledger's
  check, lint, the tool lock, the release's scan, its text check, and
  the publication gate's audit).
- **Development checks**, before the checks of record; no record rests
  on them, and their logs are not in the tree:
  - the chains at M18-3b's last tree and at the 5th, the 7th, the 8th,
    and the 9th commits' trees, and `./be model-check` at the 19th's
    `model/` ("Outcome first", above);
  - whole checks of some commits on a second host, from the work's trees
    equal to them: the 3rd and the 6th passed; the trees of M18-3b's
    last two parts, now in the 7th commit, each failed in one row alone,
    `gcc/c-canary`, which ended `BE_MVP:FAIL run-timeout`: the second
    end that the row declares only from the 7th commit (decisions 2 and
    6, below); the 7th, the 8th, and the 11th (that check's tree
    differed from the 11th commit's in two files' comments and
    docstrings alone, the review's R-4 being later) failed in the margin
    alone, every attempt of `gcc/r15-10-restarting`, and from the 8th of
    `gcc/t-notify-restarting` too, over half its window (VS domain 1's
    path into run 2, 9.6M to 10.4M ticks of 16,777,216, where the
    workstation's performance cores take about 5.0M), every other suite
    passing; so the whole checks of record of the 7th commit and after
    ran on the workstation's performance cores alone.

### The restart's paths measured, and the margin

The design's 4.10 has each package measure its path: a VS domain's own
restart, from its request to hart 0's taking of its report (M18-3b); a
peer's request, from its call to its answer (M18-3c); and the notices
(M18-3d). "If the window does not hold a path with the margin that its
package states, that is a stop of the package for the responsible
human: no run of record leans on the run budget for it." The margin is
half the requester's window: 8,388,608 of its 16,777,216 ticks, about
0.84 s of the emulator's 10 MHz timer. The judge measures every restart
and every request of a run from the run's own lines, and a path above
half its window is a finding. A notice is measured from its post to its
receipt and held to its run's budget instead (2^32 ticks in `restart`'s
own images, 2^28 in its test images), as 4.10's table of waits has it;
it is never held to the margin.

- **The phases.** The judge splits a restart's path into seven phases:
  hart 0's decision, the hand-off to the restarting hart, the clear of
  its window, the copy of the Image and the tree into it, the hash of
  the placed ranges, the new entry, and the report. In the passing
  restarts' records the clear takes about 1.8 million ticks, the copy
  about 0.69 million, the hash about 0.47 million, the hand-off about
  0.26 million, and the entry and the report a few thousand each; the
  decision depends on the row.
- **M18-3b, a VS domain's own restart.** At M18-3b's last tree,
  `restart`'s seven own runs (two restarts in each) took 3.11 to 3.43
  million ticks for each restart but one, 5,789,665, whose hash took
  2,970,317 ticks against 0.45 to 0.48 million in each of the other 27
  restarts of those runs and of an earlier set of the same runs. Its
  cause is not established (the host's load averages then: 1.13, 1.40,
  and 1.33). In the chain at that tree, the whole check made 22 restarts
  (14 of `restart`'s own runs and 8 of its test rows), from 386,942
  ticks (`c-canary`, whose control leaves the clear out) to 3,410,027;
  none above half its window.
- **M18-3c, a peer's request.** A development check at an earlier tree
  of the 7th commit's work measured 28 calls, from 527,397 to 3,689,557
  ticks. The chain at the 7th commit's tree had three attempts over the
  margin, each made again and passing (below).
- **M18-3d, the notices.** In the second chain at the 8th commit's
  tree, from the records, each counted once: 67 restarts, from 504,471
  to 13,612,398 ticks, 1 above half its window (below); 110 calls, the
  longest 7,151,688 ticks, none above half; 37 notices, the longest from
  post to receipt 509,858 ticks, none above its run's budget. In a
  scratch run of `restart`'s chain at an earlier tree of that work, a
  notify's call took 529,192 ticks, and five notices 257,505 to 261,246
  from post to receipt.
- **M18-3f.** The second chain at the 9th commit's tree had one attempt
  over the margin (below).
- **The checks of record**, from each whole check's own records of every
  judged attempt, each restart, call, and notice counted once; every
  attempt over the margin was made again, and passed at its next. Before
  the 7th commit no check runs a restart.

  | Commit | Restarts: how many; least, most (ticks); above half the window | Requests' calls: how many; longest (ticks); above half | Notices: how many; least, most (ticks), from post to receipt |
  | --- | --- | --- | --- |
  | 7th | 49; 276,021, 11,094,801; 3 | 96; 10,810,596; 1 | none yet |
  | 8th, its second check | 66; 373,236, 4,903,700; 0 | 109; 3,968,272; 0 | 35; 7,222, 266,523 |
  | 9th | 72; 525,108, 12,033,647; 3 | 117; 12,131,273; 1 | 39; 9,069, 498,716 |
  | 10th | 81; 386,339, 10,139,885; 4 | 127; 10,067,486; 1 | 39; 8,545, 513,039 |
  | 11th | 88; 534,808, 12,167,488; 6 | 135; 12,440,398; 2 | 41; 19,952, 507,049 |
  | 12th | no passing check: the 20th's row stands for its code (item 66) | | |
  | 20th, the gates' whole check | 66; 516,489, 4,910,692; 0 | 112; 3,700,701; 0 | 37; 11,922, 267,164 |


**Breaches before any retry.** Four development runs, before the retry
below existed, each had one restart above half its window. Each was
made beside other heavy work (a build, or another check) or in a
chain under the whole check's load; none was a check of record.

| Run, attempt | Where | Path (ticks) | The slow phases |
| --- | --- | --- | --- |
| `t-store-peer-smepmp`, 1 | a single run beside the CHERI check, at an earlier tree of M18-3b's work | 12,142,517 | the clear, 10,422,043, against about 1.79 million in its two runs again |
| `clang/restart-plic`, 2 | the whole check of a chain at an earlier tree of the 7th commit's work | 12,026,635 (VS domain 0's request's call path 12,169,743) | the clear, about 10.4 million, against 1.6 to 1.8 million elsewhere |
| `clang/restart-plic`, 1 | the same chain's whole check, run again | 10,017,673 | the copy, 4,853,220, and the hash, 3,221,659; the clear 1,586,513 |
| `gcc/r15-10-restarting` | a diagnostic whole check at that tree | 13,411,629, 80% of the window | the copy, the hash, and the entry, 2.8, 7.5, and 8.7 times their medians |

**The owner session's measurement** (2026-12-09; not of record):
`restart`'s 67 test rows four times, at that tree, with a counter of
each QEMU thread's cycles and instructions and a sampler of the host's
clocks, power limits, temperatures, and throttle counts, ten times a
second. Three restarts passed half the window in the four passes. In
each slow phase that the counter caught, the restarting hart's thread
was on its CPU throughout, with no context switch and a normal number of
instructions for each cycle, but ran at 0.8 to 1.2 GHz, where about 330
normal phases had a median of 5.7 GHz. Every CPU that held a busy QEMU
thread read the processor's lowest clock, 800 MHz, for about a second;
the package was at 87 °C and cooling; the power limits that it read and
the frequency driver's limits did not change; no thermal throttle event
was counted. Its reading then: the processor itself held its busy cores
at its lowest clock, by a reason of its own, which a register gives that
needs root to read, and which was not read; not heat, the scheduler, the
emulator, or the monitor; and a phase six to seven times slower is the
ratio of 5.7 GHz to 0.8.

**A second measurement** (2026-12-11; not of record). The package's
power limits can be set through two interfaces, the processor's
model-specific registers (Linux's `intel-rapl`) and memory-mapped
registers (Linux's `intel-rapl-mmio`), and the 2026-12-09 sampler read
the first alone. A recorder of both, from 11:57Z on 2026-12-11, found
the second's long-term limit, whose window Linux reads as 976 µs where
the first's is 56 s, falling from 180 W to 125 W for about one second at
a time, 507 times by 13:24Z (352 an hour), while the first stayed at 180
W; in those seconds, the performance cores that held the emulator's busy
threads read 1 GHz or less in 314 of the sampler's 630 readings, against
4 of 1,640 in all other seconds. The platform firmware's power tables,
which the host's thermal daemon applies in its adaptive mode, hold these
two values as one configuration's bounds (`TWR_125W`: `PL1MAX` 180,000
mW and `PL1MIN` 125,000 mW), with a passive trip at 76 °C of the
processor's temperature; and 446 of the 507 drops came at most three
seconds after a second in which the package's temperature was above 76
°C, which 60% of all seconds did. The daemon is the likely writer,
though it was not traced, which needs root; and the clamp that the
2026-12-09 measurement read as the processor's own may be this limit,
which a program sets through Linux. But the drops alone do not make a
restart slow: the 8th's second check ran the emulator through 415 of
them, a drop in 22% of its seconds, with none of its 94 judged restart
attempts over the margin, and a drop came during each of item 67's 20
diagnostic runs, none of whose restarts was slow. What slowed the 12th's
three attempts, which came before the recorder had started, is not
established.

**The responsible human's two decisions on the margin:**

- On 2026-12-09 at 04:00Z, `restart margin: keep` (with the test
  tools' limit, 12,000): the margin stays at half the window on every
  run; a breach in a development run made beside other heavy work goes
  into this evidence with the spread; a breach in a check of record is
  a stop; heavy work runs alone. The two breaches of
  `clang/restart-plic` came after it: the owner session read the first
  as a development run's, and had the chain run again from its first
  step, with another breach a stop; the second stopped it, and both
  went to him, with the diagnostic check's.
- On 2026-12-09 at 20:17Z, `restart margin: retry` (with the test
  tools' limit, 14,000), which the 7th commit holds: an attempt whose
  only finding is a path above half its window (the judge's word
  `MARGIN`), with every other record passing (the capture checker's,
  the oracle's, and every other judge's), is kept in the record and made
  again, within the harness's bound on attempts, a boundary-on run's
  too; a third such attempt in one run fails the run, as does a run
  whose every attempt was refused, unmet, or over the margin. A
  notice's path above its run's budget is never `MARGIN`. The summary
  prints each `MARGIN` attempt's paths, and the number of `MARGIN`
  attempts among all the judged attempts of the restart runs.

**Every attempt over the margin in the chains**, each passing at its
next attempt; no run of any chain had more than one:

| Chain | `MARGIN` attempts of judged restart attempts | Row, attempt | The restart | Path (ticks) | The slow phases (ticks) |
| --- | --- | --- | --- | --- | --- |
| at the 7th commit's tree | 3 of 77 | `c-log-off`, 1 | VS domain 1's | 10,050,197 | copy 4,554,758, hash 3,353,277 |
| | | `c-grant-all`, 1 | VS domain 1's, at VS domain 0's request | 10,821,954 (the call's path 11,102,739) | copy 4,216,343, hash 4,226,069 |
| | | `r15-10-restarting`, 1 | VS domain 1's | 13,892,747 | copy 4,944,106, hash 4,192,107; its decision, which its switch holds, 2,690,097 |
| at the 8th commit's tree | 1 of 95 | `gcc/t-notify-restarting`, 1 | VS domain 1's, into its run 2 | 13,612,398 | decision 4,559,571, copy 3,663,986, hash 3,358,480 |
| at the 9th commit's tree | 1 of 108 | `clang/restart-k3-like`, 1 | VS domain 1's, into its run 5 | 9,362,681 | clear 7,722,329 |

- At the 7th commit's tree, in each of the three, the copy, the hash,
  the entry, and the report took 5.8 to 7.4 times their own attempt
  again's, and the clear the same in all six attempts. The three came
  within 66 seconds, with 27 other restart attempts between them, each
  passing at its first. In their seconds no compiler, assembler, or
  linker ran, and no throttle counter moved. The owner session's
  measurement was not running then, and their cause is not placed.
- At the 8th commit's tree, the attempt again took 5,136,077 ticks,
  with the copy, the hash, the entry, and the report 5 to 7 times
  faster, and the clear and the hand-off the same. Around it no
  throttle counter moved, no compiler ran, and at most two QEMU threads
  were running.
- In the first chain at the 9th commit's work, stopped for another
  cause ("Outcome first", above), `clang/restart-plic`'s first attempt
  took 9,741,096 ticks, and passed at its second.
- In development passes of the rows at earlier trees of the 8th and
  the 9th commits' work, the rate was much the same: 4 of 193 restart
  attempts at the 8th's work, and 3 of 118 and 4 of 111 at the 9th's,
  each slow in its clear, its copy, or its hash, each passing when made
  again; one run, `gcc/restart-k3-like-smepmp`, had two `MARGIN`
  attempts, and passed at its third.

### The counts of 5.5

The design's 5.5 fixes the clause's words for the result, "with each
count from the result's runs"; the words and the counts are M18-4's.
From the 9th commit, the judge's command `counts`
(`mvp/tests/check-restart.py counts`) derives them from a whole check's
own runs, `restart`'s and its test rows', each attempt bound to its
image as it now is; and the bundle holds its record,
`records/restart-counts.txt`, as it holds the device path's counts:
the bundle's check requires its head to name this tree's declaration
of the rows, its list of cases, and `restart`'s expectation by SHA-256,
each unit to name an attempt in the bundle that passed, and its last
line to be the judge's. The claim
ledger does not tie the claim's page to that record yet: the tie comes
with the claim's words, at M18-4, as M16's did at M16-4.

In the chain at the 9th commit's tree, the whole check printed
`BE_MVP_RESTART_COUNTS: n=2 m=13108220 p=15 k=18 j=53 taken=36
apart=62`; the checks of record at the 9th, the 10th, and the 11th
commits printed the same line, and so did the gates' whole check at the
20th and the evaluator's own whole check there (the 12th's two checks
failed before the line). In the clause's words:

- **[n] = 2**: `t-canary` on `k3-like` and on `k3-like-smepmp`, each
  boot stopped at its completion point, with its image and VS domain
  1's as-placed ranges (the kernel Image at `0x114200000`, `0x2653a4`
  bytes; the device tree at `0x117e00000`, 4,096 bytes).
- **[m] = 13,108,220**: in each of those boots' earlier run, 6,553,600
  words in its window and 510 in its response page.
- **[p] = 15**: `restart`'s own runs on `k3-like` (GCC and Clang) and on
  `k3-like-smepmp`, 5 each: VS domain 1's runs 2 to 6.
- **[k] = 18**: `t-nogrant` 3, `t-grant-pause` 3, `t-grant-terminate`
  3, `t-grant-enter` 2, `t-grant-restart` 2, `t-bits` 2, `t-unbound` 1,
  `r15-11` 1, and `c-stale-result` 1.
- **[j] = 53**, of which 36 taken by FID 5: `restart`'s own three
  counted runs, 10 each, 9 of them taken (VS domain 0's notify of
  `0x80` to VS domain 1's run 5, in 5.2's run 6, is not taken in that
  run before its restart); and the rows' 23, 9 of them taken (the 14
  not taken are each a restart's notice to VS domain 0, bit 63, that
  its run does not take).
- **Set apart, 62 units**: 13 of 5.3's row 16, the hostile-monitor rows
  (10 of them with a switch, and 1 boundary-off); 43 others by a switch
  (4 of them boundary-off too); and 6 boundary-off alone (`restart`'s
  own runs on `rva23` and `plic`, both toolchains; `c-store-own-off`;
  `c-store-peer-off`).

The counts' readings of 5.5, each **a reading for the result**:

1. "with honest HS code" is read as: no row of 5.3's row 16, no
   boundary-off copy, and no test switch but `STOP`. So the rows with
   no switch are counted, controls among them (a control's refused
   request is a tested refusal), and so are the rows on the test
   scenarios.
2. [n] is the `STOP` row's runs alone: of the fifteen rows with
   `STOP`, the one whose only switch is `STOP`. [m] counts the words of
   the restarting VS domain's fill lines in its earlier run, its
   window's and its response page's; the acknowledgement and the intent
   words that it also writes in that page are not fill words, and are
   not counted.
3. [p] counts the restarts of `restart`'s own runs alone (5.5: "the
   restarts in boots without the stop (5.2, runs 3, 4, and 6)"). A row's
   restarts are judged by its judge, and add to no count. A restart is
   credited by the new run's first line of its guest's init after hart
   0's `DOMAIN_RESTARTED` line for that run; a restart without such a
   line would be counted as `none`, and there was none. The command
   first counted the rows' restarts too (32); that was found against
   5.5's words before its commit, and mended.
4. [k]: "outside its grant" is read as the answer `SBI_ERR_DENIED`, the
   design's 4.4, check 3 (no grant, no binding, a bit that the binding
   does not name, or the caller itself); a request refused with
   `SBI_ERR_INVALID_PARAM` or `SBI_ERR_INVALID_STATE` is not counted.
5. [j]: a notify that succeeded, and a notice received
   (`result=pending`); a notice `not-delivered` is not made pending, and
   is not counted. One counted is taken when each of its bits is
   returned to its receiver's run by a FID 5 after its line, in the
   console's order; two notifications of one bit before a take are each
   counted taken by it. A second delivery of a bit between a take and
   its line could be counted taken when it was not: the console cannot
   tell that order, so the counts are not claimed free of it; no row
   delivers one bit twice to one run before its restart.

### The review round

- **The range's independent review round**, on 2026-12-10 from 16:41Z to
  16:49Z, read-only, on an unlisted model, read the range as it then
  stood against the signed design, in a clean clone: 19 commits over
  `1f80b32e`, as the series then stood (the landing's second decision
  later folded two of them into the 7th commit), the content of the 1st
  to the 10th commits and of the 13th to the 19th, with the ledger's
  notes, before the review's fixes and the owner session's comment in
  the 18th. It traced the restart's sequence at the VS-domain hart, hart
  0's fill and publication of the copies, the request and notice paths,
  and the checks of authority and of runs, and read parts of the
  partition, policy, and guest paths; it ran the judge's self-test (513
  cases) and probes of its own in memory; it built nothing, and ran no
  emulator. By its reading, it found no unauthorized transition in the
  monitor as it stands, with two VS domains. Three findings, each major,
  none a blocker, each in the checks or the model. The owner session
  checked each against the code at the tip, and took all three. It was
  one round, and nothing was sent back to the reviewer.
  - (major) The judge held each of the oracle's saves only to its own
    record's digest and length, and not to the address and the size
    that the row declares. A record whose window save was shorter, or
    whose page save was empty, with its own digest, would have passed
    the witnesses that read them. The honest oracle writes what it is
    asked; the judge must not rely on it. Taken, in the 11th commit:
    before any witness reads a save, the judge holds the record's saves
    to exactly those that the row's witnesses read, each named once, at
    its declared address, of its declared size, in the file that the
    oracle writes for it, of that size and the record's digest; each
    failure is a refusal by name. Ten self-test cases, the review's five
    among them (a window save cut short, with its own digest; an empty
    response page; a save at another address; a save that the row does
    not name; a missing save), with a save named twice and a save whose
    file is not the oracle's for it. The judge's self-test passes 523
    cases, where it passed 513, and each new case fails with its rule
    taken out. No row of the ledger pins the judge, so the commit moves
    no pin.
  - (major) The image checker required one call of each of the
    restart's steps, and bound the completion point, the report, and the
    tail, but not the place of the `fence.i` call after the Image and
    the tree are placed, which the design's 4.2, the table "The orders,
    their sites, and what shows them", row 1, names as "the image
    checker's rule for the call's place". The source's order was right.
    Taken, in the 12th: a rule of the image checker, in every restart
    image (its own and its test rows'), on the restart's paths to its
    completion point. The restart calls the completion point,
    `fence.i`'s entry, the install, and the `hfence.vvma`'s entry once
    each; the functions of steps 5 and 6 (the placement, and the
    digests' comparison) are linked exactly where the image's row keeps
    those steps, and each is called by the restart alone, twice (the
    Image, then the tree); every path from the restart's entry to the
    completion point, and from each call of those functions, passes the
    call of `fence.i`, whose helper its entry alone reaches, once.
    - Of the table's other rows that name the image checker's rule, row
      2 (`hfence.vvma`, scoped by the VMID, step 12) was held less than
      the row says: the checker held the one `hfence.vvma` word in its
      helper, and nothing else. The same rule now holds its entry,
      called by the restart alone, once, and reaching the helper alone,
      once; the word's operands (`hfence.vvma zero, zero`); and its call
      on every path to the completion point, from the restart's entry
      and from the install's call. Row 3 (`hfence.gvma` with the install
      and the reset) holds by the checker's rule for the install's
      callers. Row 4, which names "a static rule", is item 50 of
      "Departures and readings for review", below.
    - Twelve mutations in `restart`'s mutation test for this part (nine
      in the images whose row leaves out step 5), each refused by its
      part of the rule, the review's two among them (the call moved
      before the placement; the call on one path alone). With the
      owner session's asks (below), the 12th commit has nineteen (ten
      in the image whose row leaves out steps 3 to 8): `restart`'s own
      image has 236 mutations for each toolchain, where it had 217.
      With the rule taken out, each of them is accepted.
    - The commit's pins: `mvp/tests/check-image.py`'s, in the seven rows
      of the ledger that pin it.
  - (major) The model's obligation that at most one request involves a
    VS domain at a time is stated for runs of two VS domains (the
    definition `one_involves`, which the theorem
    `one_request_involves` proves, takes `c_n c = 2`), and the model
    computes a run of three VS domains in which two requests involve
    one (`three_domains_two_requests`), where the design's 4.12 table
    states the obligation with no count of VS domains. Taken by the
    decision that the owner session made at the model's design review:
    the MVP admits exactly two VS domains (`BE_MVP_DOMAINS` in
    `mvp/src/mvp-layout.h`, and the rule `len(domains) == DOMAINS` of
    `mvp/tools/gen-scenario.py`), and the theorem is stated for two. The
    18th commit gains a comment at the definition that names both, and
    says that the obligation is stated for two VS domains alone; no
    statement or proof changes. A departure from the design's table
    (item 59 of "Departures and readings for review", below).
- **The fixes' development checks**, not of record, made by the work
  against the images of the last whole check of the 9th commit's work.
  With the 12th commit's checker, each of `restart`'s 99 image checks
  passes, and each output is the earlier checker's but for nine, which
  differ in their mutation counts alone; every other image check of
  that whole check gives the same output and exit status under both
  checkers (62 of them ran and passed; 126 could not run in that tree,
  which held no partition files of `io-service`'s test images, under
  either checker). The work ran that comparison at each of its three
  rounds of the checker (the review's fix, the store-conditional's
  place, the moved call), each against the round before, with the same
  result: no output changed but the mutation counts of those nine
  images (eight of them at the last round). With the 11th
  commit's judge, `mvp/tools/evidence.py`'s self-test passes, 270 cases
  of 270.
- **The owner session's review of the two fixes**, 2026-12-10, from
  22:20Z, every changed line read:
  - The 11th commit's judge requires the oracle's own form of a save:
    its address as `mvp/tests/qemu_oracle.py` writes it, and its file
    beside the record, which that tool names after the record and the
    save. `mvp/tests/run-qemu.sh` gives the oracle and the judge the
    same record's name, and no other tool runs the judge. The owner
    session's run of the judge's self-test there: 523 cases, PASS. No
    real record had been judged with it before the checks of record:
    the whole checks of the work kept none.
  - In a scratch clone at the 12th commit's checker, from the images of
    the last whole check: `restart`'s image check, its mutation tests
    under GCC and Clang, and the mutation test of a test image whose
    row leaves out step 5 each gave output byte for byte the work's
    (229, 229, and 224 mutations). Six mutations of the owner session's
    own, on those images (the last two only where the row keeps step
    5): the `fence.i`'s call after the completion point's; the
    `hfence.vvma` for one address space; that call made a second call
    of `fence.i`'s entry; the install's call made a call of the
    `hfence.vvma`'s entry; and the tree's placement call, then the
    Image's, made a call of the digests' comparison. Each was refused,
    each by the words of its own part of the rule.
  - Four weakenings of the rule, each run on GCC's mutation test and
    the test image's: each was accepted by the mutation test. Two are
    equivalent under the checker's other rules (one `hfence.vvma` word
    in the helper; the steps' calls, each once). One, a helper's
    entry found by any reference and not only by a call, admits no
    shape that the mutations make, and is noted. The fourth was a gap:
    a placement's call moved from the restart into another function
    keeps two calls, and no mutation moved one.
  - Asked of the work, and taken in the 12th commit: a mutation for
    that gap, and the design's 4.2 table's row 4 (item 50 of
    "Departures and readings for review", below). The owner session
    read that part line by line and ran its mutation jobs from a clone
    of its own: each output equal to the work's, byte for byte. Of five
    weakenings of the new part, four were refused by its mutations; the
    fifth, the entry's callers held by their count alone, by none.
  - Asked of the work after that: a mutation that moves the restart's
    call of that entry into the dispatch, taken in the 12th commit; the
    judge's comments made true, taken in the 11th; and the comment of
    `mvp/guest.mk`, taken in the 10th. The owner session read each
    line, and ran the work's ten mutation jobs again at the 12th
    commit's checker from its own clone: each output equal to the
    work's, byte for byte (`restart`'s 236 mutations for each
    toolchain; 225 where the row leaves out steps 3 to 8). That fifth
    weakening now fails `restart`'s mutation tests under GCC and Clang,
    by the new mutation.

### Departures and readings for review

Each is told here. Those that the owner session's reviews call **a
reading for the result** are marked so; the one that they put to the
responsible human after M18's result is marked **tell him**. None asks
for his decision with this range.

#### The scenario and its tools

1. Each restartable VS domain's pristine copy (4 MiB: its Image and its
   device tree as staged) is a record of the scenario's configuration,
   not an object of the policy. The partition tool places it between
   the staging reserve and the first window, read by its own hart alone,
   and the partition checker refuses it in any other hart's physical
   access profile.
2. **A reading for the result.** Schema v6 refuses a secret page, an
   assignment unit, and M16's changes in every v6 scenario, where
   Revision 7's Part 4 refuses them for a restartable VS domain alone.
   It is stricter, and refuses nothing that M18 needs.
3. A management row's `seq` counts from 1 in each run of its caller, as
   the design's 4.8 has it.
4. **A reading for the result.** The counters' `refused` is one value in
   every run of each VS domain, as the monitor counts it, and the
   generator refuses a scenario that would need two; no scenario does.
5. **A reading for the result.** The generator's rule for a call
   refused on the caller's own hart has an `SBI_ERR_INVALID_PARAM` half
   that no case reaches: no call is answered so on the caller's own hart
   (those answers are hart 0's, each with a management row), and the
   half's removal changes nothing today.
6. **A reading for the result.** No run of `restart` has a refused
   call: the count of each run rests on the generator's own cases, and
   on run 4's count of exits in each run.
7. **A reading for the result.** A request refused for its state
   (`SBI_ERR_INVALID_STATE`) names that state in `restart`'s `MGMT`
   line, and in the expectation's management row.
8. The audit line's `sbi=` total counts the takes of FID 5, as it took
   M2's management calls and M7's console input: the monitor's line
   gains the take's word, and the generator's terms for `restart` gain
   it.
9. The partition tools give each VS-domain hart the doorbell's route
   `own-software`, and refuse a unit's route that names a hart's own
   interrupt.
10. **A reading for the result.** `restart`'s test scenarios declare no
    management rows in their expectations: each row's management lines
    are declared in the declaration of the rows, and the judge holds
    them to 4.4's checks for each function. They are declared, not
    modelled.

#### The guest

11. The chains of runs are data: each VS domain's script for each run is
    in `mvp/scenarios/restart/steps.json`, rendered into its tree's
    boot arguments, and read by the guest's init.
12. Three ioctls of the management module where the design's 6.1 names
    one: the call (`BE_MGMT_IOC_FUNCTION`, `0xc0284244`), the take log
    (`BE_MGMT_IOC_TAKEN`, `0x80284246`), and a test reset of the
    module's state (`BE_MGMT_IOC_RESET`, `0xc0184245`), in the plain
    guest alone.
13. A step `T` with an expected answer fails the run on any other error,
    and so does a refused ioctl; the guide's line for `T` says so.
14. A line of the guest's account with its `time` within a boot's
    2^32-tick budget is at most 121 bytes, and a line cut short is
    refused.
15. A step `D` that is met clears its own bits alone, so that a
    script's `D` steps hold whether or not two notices coalesce.
16. A run that fails holds, with no line more.
17. The module's opening comment says that hart 0 decides every call
    that crosses to it against the sealed records, and that the take
    and a system reset's refusals are answered on the caller's own
    hart. A comment alone, in the 8th commit: the module's bytes do
    not change.
18. The CHERI guest's module compiles the same tokens with and without
    the changes, and the CHERI guest's init and pins do not change.

#### The monitor

19. The restart's privileged steps at the VS-domain hart are made
    through the executor (`mvp/src/mvp-executor.c` and `.h`), under the
    define alone: the responsible human's `executor: yes` of 2026-12-08,
    since the design's 6.1 did not list those files. The target digests
    pin neither file and stage 1 cites neither, so no point of re-proof
    is added.
20. The VS domain's own copy of SHA-256, for the restart's hash, is made
    by `objcopy`: its allocated sections take the prefix `.mvp.vs`, and
    its five globals the prefix `be_mvp_vs_`, since the core's catch-all
    section would otherwise take its constants first.
21. `mvp/src/mvp-input.c` and `mvp/src/mvp-log.c` are among the shared
    objects that `restart`'s build compiles again under its define: the
    rule is every shared object whose preprocessed text the define
    changes.
22. **A reading for the result.** Six blank lines between blocks are
    kept where `io-service`'s and `remap`'s blocks stand at the base:
    the design's 6.3, condition 1, speaks of code, and condition 2 shows
    the tokens equal.
23. **A reading for the result.** The restart reads and writes the
    guest interrupt files' registers `eip0` to `eip6` alone, those that
    the emulator has; a board whose files have another number is one
    constant to change.
24. **A reading for the result.** The restart's step 7 compares `hvip`
    in its VS bits alone (`0x444`), as the first entry's validator masks
    it, and the resume tail tests bits 6 and 10 in `restart`'s images.
25. **A departure: stricter than the design.** The restart's checks of
    its destinations refuse what hart 0's own placement never publishes,
    and keep the copy's reads in its bounds.
26. **A reading for the result.** A restart that fails prints no `MGMT`
    line.
27. The restart's step 2 disarms the doorbell, since the 8th commit
    adds its armed word.
28. **A reading for the result.** The design's 6.3, condition 4 ("calls
    no firmware function that the first entry does not"), is read as a
    monitor function that makes a firmware call. The image checker
    compares two sets for `restart`'s images: the functions reached from
    the restart, and from the first entry (at M18-3b's last tree, an
    earlier tree of the 7th commit's work, 89 and 70 for GCC's image, 86
    and 64 for Clang's); neither set has a function that calls the
    firmware, and the confine is reached by neither.
29. **A reading for the result.** One line of `mvp/src/mvp-monitor.lds`
    places constants that no other object has, in the control role's
    constants, which hart 0's physical access profile reads.
30. **A reading for the result.** The guarded request's answer is held
    in the RESTART step's own result, not in the guard: the accepted
    header's types keep their order.
31. **Readings for the result**, of the vocabulary's rows: row 14's
    second case of 5.3 is reached by a switch with which hart 0 answers
    a pause at its post (`EARLY_ANSWER`), since a second request meets
    4.8's check at its consumption; the controls hold a request by
    switches (`ORDER_QUEUE`, `ORDER_HOLD`), and a run row by
    `ORDER_RESTARTING`; path 5 of 4.4's table is shown in M18-3c by
    `c-involved`; `g0-pause` ends by `guest-failure`; and row 8's
    resume is witnessed with no audit line of its own.
32. **A reading for the result.** For `t-stale-resume`, the judge holds
    `FAIL run` on VS domain 1's hart in its run 2, with no
    `DOMAIN_RESUMED` and no `MGMT … fid=resume` line before it.
33. **Tell him.** A latent defect of the accepted pause and terminate
    path, found in the work on M18-3c and confirmed in the base's
    source: if a VS domain's own management call is answered, and a
    peer's pause or terminate of it is posted before its hart's next
    serve, the hart takes both in one pass, and returns to its guest in
    phase PAUSED or TERMINATED; the guest runs until its next exit, at
    most one HS tick, and the hart then fails the run. It never happens
    in a passing run, and no tested claim rests on its absence. This
    range fixes it in `restart`'s images alone, under the define, with
    `c-involved` as its test. For `anchor` and `io-service` the MVP
    README gains an open item, 191, and a range that fixes it there is
    to be put to the responsible human after M18's result, a choice with
    that default.
34. The test images of the switches that hold a request
    (`STALE_RESUME`, `STALE_RESULT`, `EARLY_RESTART`, and the order
    switches) gain four bytes of the control's BSS from the 8th commit,
    zero, and unread under those switches, as the 7th commit's fields
    were; every row runs, so those images are run and judged.

#### The checkers and the judge

35. **A reading for the result.** The start rows hold every CSR of the
    dump to its value at the first entry (`stimecmp` and `sip` apart),
    and the oracle reads those CSRs by name.
36. **A reading for the result.** The judge compares `hvip` in its own
    bits alone, on both sides: QEMU 10.2.2 reads back all of `mip`
    through `hvip` while `hvien` is zero (`target/riscv/csr.c`,
    `rmw_hvip64`), so an M-level interrupt pending at the oracle's stop
    showed in three runs.
37. **A reading for the result.** The row `c-canary` declares two ends
    from the 7th commit, each exact: the fault, or `run-timeout` with VS
    domain 1 silent in its run 2. Under `SKIP_CLEAR` the new run runs
    the earlier run's leftovers: hart 2 was found at guest address
    `0x802000ac`, Linux's loop that parks a secondary hart, which
    `_start_kernel` sets as its trap vector before it calls `setup_vm`,
    in the `.init.text` that run 1 freed and reused. Both ends lie
    within 5.3's row 1, "the new run fails".
38. **A reading for the result.** The capture checker holds a restarted
    VS domain's overlap with its peer to the last runs' intervals, as
    hart 0 measures them, and applies M0's floor (half the shorter
    interval) over each VS domain's boot from its first entry.
39. **A reading for the result.** `restart`'s request and response pages
    are its judge's: the capture checker leaves its channel rules out
    for `restart`'s runs, and the judge reads the pages through the
    oracle's saves.
40. A refused or failed attempt may carry any verdict of the judge,
    since another check may fail it; a passing attempt carries the
    judge's PASS, as `remap`'s do.
41. **A reading for the result.** Row 5's controls are named
    `c-store-own-off` and `c-store-peer-off`: 5.3 names the boundary-off
    copy.
42. **A reading for the result.** A failed run whose every end is a
    failure has no management line, and the capture checker counts
    exactly.
43. The row `h-c-restart-g0`, a breached hart 0 that posts a RESTART
    to VS domain 0, was dropped: in it, hart 0's own refusal of an
    unawaited PAUSED and VS domain 0's refusal of the RESTART race for
    the first FAIL line. That refusal of 4.4 is shown by the host test
    of the monitor's code alone, not by an emulated hostile hart 0.
44. `h-c-bound`'s third false record was dropped: hart 0 would answer VS
    domain 1, which awaits nothing. The two kept cover a named bit
    tagged with its sender, and a notice of a named restart bit.
45. A `-off` table is read two ways: the image checker's rule takes the
    rows that have a witness, and the `-off` rule every row. They agree
    only while every row has a witness; where they differ, the image
    checker refuses the image, so it fails closed. The MVP README's open
    item 193.
46. The hostile-monitor rows (5.3's row 16): M11's hook, with a table of
    `restart`'s for hart 2's stores, and the protocol's hooks as test
    switches at the honest sites on harts 0 and 1.
47. The counts' five readings ("The counts of 5.5", above), each **a
    reading for the result**.
48. The judge holds a notice's path to its run's budget and never to
    the margin; a notify's call is held to the margin as every request
    is.
49. The 12th commit's rule reads the design's 4.2 table, rows 1 and 2,
    so: row 1's `fence.i` comes after the calls of step 5, which write
    the Image and the tree into the window, and of step 6, which read
    them to compare their digests, as the owner session's answer to the
    review named both and the steps' order puts `fence.i` after both;
    row 2's site, "one inline site in the restart's own function", is
    under the executor form one word in its own helper, which the
    restart reaches through its executor entry, and the rule holds that
    form; "scoped by the VMID" is read as `hfence.vvma zero, zero`,
    every address and address space for the VMID in `hgatp`, any other
    operand refused; and row 2, which names step 12 alone, is held to
    the steps' order (after the install's step 11) and to the
    completion point, as row 1 is. The owner session accepted these
    readings at its review of the fix.
50. The design's 4.2 table, row 4, the store-conditional before the new
    entry (step 8): "Its result in every boot (C-14); a static rule".
    The image checker holds the one `sc.d` word in its helper, which
    every restart image links, but neither the restart's call of that
    helper's executor entry nor the call's place among the steps. The
    review round did not ask for it; the owner session asked for it at
    its review of the fix, and the 12th commit holds it: where the
    image's row keeps step 8, the store-conditional's executor entry
    is called by the restart alone, once, and every path from the
    restart's entry to the completion point's call passes that call;
    the entry's helper is reached from that entry alone, once, or,
    where the entry is not linked, named by nothing. The step's result
    is checked by the restart itself (a value above 1 fails it, its
    `DETAIL` naming `sc`) and is recorded by no line of a passing run:
    "its result in every boot" is the characterization's fact (C-14:
    its dummy store-conditional returned 1, failed, in every boot), not
    a line of the build's runs. **A reading for the result.**

#### The model

51. **A reading for the result.** The six claims about one state that
    rest on the invariant (`target_exclusive`,
    `one_outstanding_request`, `one_request_involves`,
    `records_name_runs`, `word_bounded`, `restart_bit_by_notice`) take
    as a hypothesis that the boot has not failed: a failure changes
    nothing but that flag, and a failed boot takes no step. The claims
    module says so in its opening comment, and the claim's words for
    the result are to say that each holds at every reachable state
    where the boot has not failed.
52. **A reading for the result.** In each statement of progress, "or a
    failed boot" is an end, and the model has no clock.
53. **A reading for the result.** "none is taken by another" is
    `records_name_runs` of a ring's head; no theorem of its own.
54. The model's statement that no hart waits on a guest
    (`no_wait_on_guest`) is the conjunction of its four statements of
    completion.
55. The signed obligation's "on a target in a phase that the action
    allows" is stated of the target's hart at its take, as a sixth part
    of `request_safety` (`every_action_admitted`), beside hart 0's
    decision.
56. **A reading for the result.** A request both stale and without
    authority is refused `SBI_ERR_INVALID_STATE`: the design's 4.4
    sentence that "makes check 2 and the staleness of check 4 before
    it" governs over its list's order for that case, and the monitor
    agrees.
57. The model's well-formedness does not require a restart bit on every
    binding from a restartable sender, since 5.3's row 21 seals and runs
    a configuration without one.
58. **A finding for the result.** M16's accepted mapping gate
    (`model/tests/check-mapping.py`) passes its own self-test with three
    narrowings: a string left open inside a comment, an attribute inside
    a proof, and only the claim modules' statements checked. Its rules
    are right; its cases are owed at its next change, and the MVP README
    gains an open item, 199.
59. **A departure from the design's 4.12 table.** The obligation that at
    most one request involves a VS domain at a time is stated and proved
    for two VS domains, which the MVP admits; for three it fails, and
    the model computes a run that shows it
    (`three_domains_two_requests`). The owner session decided it at the
    model's design review; the range's review round found it again ("The
    review round", above).

#### The limits

60. The responsible human re-set the soft limits of five kinds of the
    design's 7.4, six times in all, each before any commit of the work
    passed the limit then in force ("The soft limits", above); no kind
    passes a limit in force at the range's last code commit.

#### The checks

61. **For the evidence**, with decision 1, below: the race of the MVP
    README's open item 190. A row's switch holds VS domain 1's ring
    until VS domain 0's notify is stepped, so the PING of a later run
    could be posted after that run had nearly ended, and its shutdown
    failed for want of its PONG (`BE_MVP:FAIL tick`); the design's
    restart table has a new run's shutdown need that run's PONG, as at
    boot. Nothing kept shows a PING not posted. The fix is data alone: a
    step `W1000` (a second of the guest's clock) before the last step of
    VS domain 1's later lists in 51 rows, and four literals of the
    judge's self-test. Each of the 22 later runs that reach their
    `W1000` takes about 2.4 s more of the emulator's time; the least
    margin from a PING to its run's end became 92.13 tick periods,
    against a largest round trip of 1.58.
62. M11's test of the firmware's own additions failed once in the 8th
    commit's first chain (`d6-vs-first`, under plain PMP: hart 5 at
    QEMU's reset ROM when the payload shut down), read as a start-up
    race of that test under the check's parallel build; the chain ran
    again, and it passed under both PMP modes (the MVP README's open
    item 192).
63. The judge measures every path from the run's own lines, and the
    retry of a run over the margin is the 7th commit's ("The restart's
    paths measured, and the margin", above).
64. **For the evidence.** The first checks of record of the 8th and the
    12th commits, two of three whole checks that ran at once, failed by
    the margin: at the 8th, 6 of `restart`'s 12 judged attempts were
    over the margin, Clang's `restart-rva23` in each of its three; at
    the 12th, 10 of 14, GCC's `restart-k3-like` and `restart-plic` and
    Clang's `restart-rva23` in each of their attempts (`restart-plic`'s
    three others refused). The paths over half the window, restarts' and
    requests' calls, were 8.8 to 14.4 million ticks. The checks of
    record of the 7th, the 9th, the 10th, and the 11th commits, each
    also one of three at once, had attempts over the margin too, each
    made again and passing ("The restart's paths measured, and the
    margin", above). The MVP README's open item 200 says why the paths
    grow: the emulator's timer follows the host's clock, so the paths
    grow as the host slows; what slowed the host most in the first
    checks' hour is not established. Each commit was checked again alone
    (the landing's seventh decision, below).
65. In the first check of the 12th commit, Clang's `ring-full-off` run,
    M11's boundary-off copy, which M18 does not change, failed at its
    one attempt: after both VS-domain harts' own `BE_MVP:FAIL ring` and
    `BE_MVP:DETAIL` lines, as the run declares, its capture held the
    firmware's `sbi_hsm_hart_stop: ERR:`, with no tag, and ended in the
    middle of a line, both of which the capture checker refuses. With
    both harts failing at once, their two requests to the firmware for a
    system reset race, and the firmware prints that error for a hart
    halted while it is already stopping. It was seen in that check
    alone; the run passed in every other check kept. The MVP README's
    open item 201.
66. **For the evidence.** The second check of the 12th commit, on CPUs 0
    to 7 from 10:14Z to 11:45Z on 2026-12-11, passed the ordinary suite
    (131 runs in 145 attempts: 14 refused; none of `restart`'s 7 judged
    attempts over the margin), the device path's 132 test rows in 132
    attempts, `remap`'s 44 in 44, and 99 of `restart`'s 100 test rows.
    It failed in `gcc/c-stale-resume`, whose three attempts, run back to
    back from 11:43:13Z to 11:43:28Z, were each over the margin: VS
    domain 1's restart into its run 2 took 11,889,696, 12,022,200, and
    10,090,576 ticks, where that row's restart took 3.28 to 3.59 million
    in each of the four earlier whole checks of record that ran it. In
    the three, the clear took about 2.3 to 5.8 times that row's earlier
    values, and in the first the copy about 7.2 times and the hash about
    5 times. Its records hold 68 restarts, from 790,793 to 12,022,200
    ticks, those three above half the window; 116 requests' calls, the
    longest 6,654,583 ticks, none above half; and 39 notices, from 7,039
    to 509,347 ticks. By the responsible human's decision of 2026-12-09,
    a check of record in which a run's every attempt is over the margin
    is a stop for him; he answered `r2: by W` (decision 8, below).
67. **What the owner session did after it**, none of it of record. It
    moved the 8th's second check, which had begun at 11:45Z, to CPUs 0
    to 5 and 12 to 15 at 11:51Z, before its first run of the emulator:
    away from core 12 (CPUs 6 and 7), which had 33.7 minutes of thermal
    throttle since the host's boot, against seconds on each other
    performance core but core 20 (CPUs 10 and 11, outside both sets).
    Other work, outside this range's checks, had begun on the
    workstation on no fixed CPUs in the minutes before the three
    attempts. It started the recorder of "A second measurement" ("The
    restart's paths measured, and the margin", above), and ran
    `gcc/c-stale-resume` alone 20 times in the 12th's kept clone, after
    the 8th's second check, on the same CPUs, from 13:21:51Z to
    13:23:28Z. Each passed at its first attempt, its restart's path from
    3,068,157 to 3,425,474 ticks (the clear 1.65 to 1.88 million, the
    copy 0.66 to 0.70 million, the hash 0.45 to 0.46 million), where the
    four earlier checks' took 3.28 to 3.59 million. A drop of the power
    limit came during each of the 20 runs, though when in each run its
    restart came is not recorded; and the 8th's second check's runs of
    the emulator, from 12:09:47Z to 13:12:05Z, met 415 drops, with none
    of its restarts over the margin ("A second measurement", above). Its
    records are kept, and are not of record.

#### The words

68. The words commit's sub-agent, which had drafted none of the words,
    checked each of their statements against the tree, and marked 17
    that the tree does not show: counts that a run prints, the guest's
    pins by package, and statements of runs kept outside the tree. The
    owner session read each against its records of the runs: it dropped
    the mark where the range's checks of record print the count
    (`restart`'s 236 image mutations, the judge's 523 cases, the capture
    checker's 666 cases and 518 mutations, and the policy checker's 373
    cases); it wrote the guest's pins as moving once, in the range's one
    commit of the guest; and it kept each statement of a run kept
    outside the tree with words that say so.
69. Two docstrings of the checkers, which that sub-agent found, are left
    inexact, since the words commit changes no code:
    `mvp/tests/check-capture.py` says that its fixture's VS domain 1 is
    restarted twice by its own reboots, where the fixture holds five
    restarts of it, four by its own reboots and one by VS domain 0; and
    `mvp/tests/check-restart.py`'s module docstring says that, in
    `restart`'s own runs, the expectation's management rows are the
    calls of VS domain 1's script, where its check of the chain compares
    each VS domain's rows with its own script's calls.

#### The landing

70. **Decision 1.** The second of the guest's time (`W1000`) stays in
    the 9th commit: folding it back would rewrite rows that later
    commits change again. A whole check at the 7th or the 8th commit
    that fails with exactly the race of the MVP README's item 190 is run
    again once, and this record says so; any other failure is a stop.
    None failed so; the first check of the 8th failed otherwise, by the
    margin (decision 7).
71. **Decision 2.** M18-3b's last two parts, its test rows with their
    judge and the bundle's rules, and its own runs in the ordinary
    suite, are folded into the 7th commit, M18-3c's. At their trees the
    row `c-canary` declares one end, the fault; its second end,
    `run-timeout` with VS domain 1 silent in its run 2, needs the 7th
    commit's protocol of stages, so a whole check at either tree could
    fail by chance (decision 6); and the second end does not apply to
    them without conflicts, two blocks of the capture checker and seven
    of the judge. The range has 19 commits of code, not 21; every commit
    from the 7th on keeps the tree at which its check of record ran, and
    the 7th commit's message holds the three parts' words.
72. **Decision 3.** The guest comes after the 5th commit, so that the
    5th keeps its equal tree.
73. **Decision 4.** The 13th to the 19th commits are checked in the
    model's mode, as M16's first range was; the whole check comes at the
    words' commit, with the gates.
74. **Decision 5.** The grouping, and the plain words: the working names
    of 77 lines of comments and case names in the two restart checkers
    are put in plain words in a commit of their own, the 10th; the
    ledger's note sentences are the owner session's, each read against
    the code; the words are a separate commit.
75. **Decision 6.** On a second host, a development check at the tree of
    M18-3b's test rows failed in one row alone: `gcc/c-canary` ended
    `BE_MVP:FAIL run-timeout`, with the capture checker's three findings
    of that end and the judge passing; 6 of the 20 kept attempts of that
    row in the build's records ended so, and a check at the tree of
    M18-3b's own runs failed the same way. Folding the row's second end
    back into those trees was tried, and does not apply: it was written
    on the checkers as the 7th commit has them, about 2,100 lines of the
    judge and 580 of the capture checker later. So decision 2 folds the
    two parts instead.
76. **Decision 7.** The first checks of the 8th and the 12th commits
    failed by the margin (item 64), and the 12th's by one run of item 65
    too; by decision 1, the 8th's was a stop. The owner session decided
    to check each commit again, alone on the performance cores, with no
    other check running, both attempts kept and told here, and another
    failure a stop for the responsible human: the margin's breaches came
    with three whole checks at once, as other checks of record's did,
    and item 65's race is in M11's boundary-off run, which M18 does not
    change.
77. **Decision 8.** The responsible human's answer to item 66 was `r2:
    by W`: the gates' whole check at the 20th commit, whose tree differs
    from the 12th's only under `model/` and in three pages of words,
    stands for the 12th's code. The host's power limits and its thermal
    daemon were left as they were.

### What this range does not show

- Nothing ran on a board: no `restart` image has run outside the
  emulator. The board's clock, its PMP count, a restart's timing there,
  and what a board keeps of a guest interrupt file's state are not
  shown (the design's 5.4); "On the board none of it is known" (4.10).
- What no run under the pinned emulator can show (the design's 5.4):
  that the orders of 4.2 are needed, the `fence.i`, the `hfence.vvma`,
  the `hfence.gvma` and `sfence.vma` of steps 9 and 11, and the
  store-conditional. The emulator flushes its whole TLB at each
  translation fence, at every change of V, and at a write of `hgatp` or
  `vsatp` that changes it to a valid mode; it treats `fence.i` as a
  no-op, and drops translated code that a store changes; and it drops a
  reservation at every change of mode. A run shows the state at the cut
  point, never a missing fence: the orders rest on the image checker's
  rules, the 12th commit's among them, and on reading.
- `scontext` and `hcontext`: `scontext` reads absent on every machine
  row, and `hcontext` is absent by the pinned emulator's source alone;
  on a board, neither is established.
- Hostile code within its own hart: a hart that can fake its own
  restart can keep anything of its own state, and nothing is promised
  of it. VS domain 0's refusal of a RESTART that a breached hart 0
  posts to it is shown by the host test of the monitor's code alone
  (item 43).
- What a restart keeps by design (the design's 4.9): the FP and vector
  state, which the guest cannot reach at an entry; `hstateen0`; a
  peer's bits that an earlier run set, and a page that a peer wrote
  for it.
- The restarts' paths were measured under the emulator alone, on one
  workstation whose processor slowed some of them ("The restart's paths
  measured, and the margin", above); the margin holds in the chains and
  in the checks of record only with the retry, and two checks of record
  failed by it with three whole checks running at once (item 64); a
  path's time on a board is not known.
- The lifecycle model's 44 theorems are statements about the abstract
  model alone, not about the monitor's code or a compiled image; its
  obligation on requests is stated for two VS domains (item 59).
- Stage 1 is not asserted of `restart`'s images (the design's 6.3,
  condition 2), and no record of the verifier reads them.
- The target digests and the litmus record are stale until M18-4's
  derivation: the digests' check fails from the 3rd commit, which
  changes two files that they pin, and the sequences check from the 6th,
  on GCC's `be_mvp_runtime_main`, whose instructions hold the guest
  Image's size ("The points of re-proof", above; the MVP README's open
  item 194).
- The latent defect of the accepted pause and terminate path stays in
  `anchor`'s and `io-service`'s images (item 33).
- The counts of 5.5 are in no claim yet: the claim's page and the
  ledger take them at M18-4. A take of a notification is credited in
  the console's order, which cannot show a second delivery of a bit
  between a take and its line (item 47).

## M18-4: the words, the gates, and the result

This section is M18-4's, the plan's last work package, "The words and
the gates" (the plan's section 8): the tools that the claim needs, the
claim's words, the candidate with the verifier's records, the gates,
and the result, given here, as M16-4's was, with no page of its own
(item 4, below).

### Outcome first

M18-4's exit (the design's 7.1: "The gates of 7.3 at one exact commit; a
whole `./mvp/mvp check` at the result's tree, with the ledger naming its
evidence; the result's review round answered") is met in its first and
third parts; its second, the whole check at the result's tree, runs at
the 11th commit's tree, which holds this page, and that commit's message
reports it. The ten gates of the design's 7.3 are run at one candidate,
one at a time, each from a clean clone, by a driver that stops at the
first that fails: each passed (the driver's last line, `ALL GATES DONE`,
at 09:46:03Z on 2026-12-13). The whole check at the result's tree, once
the ledger names its evidence, is told with the result's commits ("The
checks at each commit", below), and the review round with its answers
under "The review round", below. The rest is the responsible human's
sign-off of this range: the plan's section 8, "M18's result is accepted,
by the sign-off of its range".

- **The candidate is one tree,
  `8a3e3456153eef81ed03a1d1db1a5aa0e7cd749d`:** the tree of exact commit
  `2b39617e9c9356b78dc08e6081b19872b37393a8`, as that commit is when the
  gates run, before any sign-off. The gates are run at it one at a time,
  from 00:15:30Z to 09:46:03Z on 2026-12-13 ("The gates", below),
  `verify` with every suite among them; the board's build gate runs
  nothing on the board.
- **The points of re-proof** (the design's 7.2). Points 1 and 2 are in
  M18-3's section: `./be model-check` at each package's end, and
  `verify` with every suite at M18-3f's tree, with each verdict of the
  M16 candidate's record. Point 3 is carried out in the candidate's
  commit, which holds the verifier's records derived from the
  responsible human's signed commit; point 4 is the candidate's gates.
  At the candidate, `./be model-check`: the five accepted gates' lines
  of M18-3's gates, each line for line; and `verify`: every suite's
  verdict of M18-3f's run of record ("`verify` at the candidate",
  below).
- **The verifier's records** are derived at the candidate from the
  signed `28cada462b4dcda1005dd5822298bb4efbfaf7a1`, the public `main`
  over which the range was cut: the target digests, and the litmus
  record. The candidate's commit holds them and the three ledger pins
  that they move (C-54, C-56, and M16-C06), and nothing else. The
  derivation: `symbols=55 changed_digests=1` and
  `BE_MVP_LITMUS_SEQUENCES: RECORDED symbols=89 lines=308`. The MVP
  README's open item 194 closes with the result's second commit.
- **The claim's page,** `mvp/docs/claim-restart.md`, holds the clause
  and its required limit in the design's words (its 5.5), unchanged:
  four parts and fourteen sentences. The ledger holds it as its fifth
  set, `M18 candidate`, with four claim rows and fourteen non-claim
  rows. From the 10th commit the set names the candidate's tree and
  cites the gates' record, and the ledger's check derives that record's
  counts' record again, requires the clause's five counts, and holds
  each to its total ("The claim's counts", below). At the candidate they
  are 2 tested restarts stopped at their completion point, 13,108,220
  canary words, 15 other tested restarts, 18 tested requests outside a
  grant, and 53 tested notifications.
- **The tools that the claim needs,** four commits: the judge's
  counter, `mvp/tests/check-restart.py counts`, made to hold each
  counted attempt to its row in `attempts.tsv`, its capture, its
  judge's exact passing line, its image, and the log reference that
  judged it, and each run, counted or set apart, to its boundary record
  and its declared boundary; the ledger tool's restart form of the
  counts, with its reader of the counts' record, in every state of its
  self-test; the CHERI check's guard for `restart`'s test images; and
  the counted log references in the evidence bundle.
- **The words:** the claim's page, the ledger's set and its rendering,
  `mvp/docs/claim-ledger-restart.md`; the guide's section 15; the
  README; the glossary; the roadmap; the planning index; and the
  AI-assistance disclosure's section 37, in two parts. As in M16-4, the
  README and the planning pages come in two states: what lands before
  the candidate is true at the candidate, and the lines that speak of
  the result land with the result.
- **One review round,** before the candidate was cut, read-only, on
  `gpt-6.2-sol`, at `max`, with its long-context tier: 19 findings (12
  blockers, 1 major, 5 minor, 1 nit), all taken, and the candidate cut
  after their fixes ("The review round", below).
- **Three checks of record failed:** the 1st commit's, by the restart
  rule's margin alone, beside the 4th's; the 2nd's, by the margin,
  beside the 1st's run again; and the 1st's run again, by a race in one
  test row's own script, which the row fix ends ("Three checks of record
  failed" and "The row fix, signed apart", below). Every check of record
  then ran alone. By the responsible human's decision of 2026-12-09 the
  two margin failures are a stop for him, and they go to him with this
  result (item 26).
- **The soft limits:** the responsible human re-set one for M18-4, the
  test tools' and checkers', to 15,000, on 2026-12-11. The 2nd commit
  takes that kind past the earlier 14,000, to 14,135 counted lines, and
  the 4th ends it at 14,359; no other kind moves ("The soft limits",
  below).

It is emulation: nothing ran on a board. The claim speaks of the tested
restarts, the tested requests outside a grant, and the tested
notifications in the `restart` scenario, and is read with its required
limit. MVP 1.0's claim and the M11, M15, and M16 candidates' claims do
not change, and no image of the release is a `restart` image.

### The commits

The range is eleven commits over
`28cada462b4dcda1005dd5822298bb4efbfaf7a1`, the public `main` when the
candidate was cut: the tools, each a whole step; the words, as they are
true at the candidate; the disclosure's first part; the candidate,
which holds the verifier's records; and, after the gates, the records,
the candidate named, and the result. The review round's fixes are
folded into the commits that they correct, but for the counter's: the
counter is M18-3's code, and its fixes are a commit of their own, the
1st ("The review round", below). The range's base, `28cada46`, is the
row fix over `d3e774c5`: one line of one test row's data, which the
responsible human signed apart, before the range ("The row fix, signed
apart", below).

| # | Commit |
| --- | --- |
| 1 | The judge's counter, `mvp/tests/check-restart.py counts`, holds each counted attempt to its row in `attempts.tsv`, its capture, its judge's exact passing line, its image, and the log reference that judged it, and each run to its boundary record and its declared boundary |
| 2 | The claim ledger's restart form of the counts, which requires the clause's five counts, its record derived again from the candidate's tree and the gates' record |
| 3 | The restart form in every state of the claim ledger's self-test, and the CHERI check's guard for `restart`'s test images |
| 4 | The evidence bundle holds the log references that `restart`'s counted restarts name, each the one that judged its attempt |
| 5 | M18's claim page, the ledger's fifth set and its rendering, the guide's section 15, and the README |
| 6 | The glossary's M18 rows, the roadmap's M18 lines, and the planning index's M18 evidence entry, with M19's lines brought to its result's acceptance |
| 7 | The disclosure's section 37 (M18-4, to the candidate) |
| 8 | The verifier's records at M18's candidate (the MVP README's item 194). **The candidate** |
| 9 | The three records of the gates at the candidate |
| 10 | The candidate named: the ledger's set names its tree and cites its record, with its counts; the claim page's section on the candidate; the README's result lines, item 194 closed |
| 11 | The result: this record's M18-4 section, the planning pages' result lines, the disclosure's second part, and the root README's note |

This record names the range's commits by their place in it: their IDs
change when the responsible human signs them off. The candidate alone
is named by its ID as it is when the gates run, since the records hold
that ID, and by its tree, which a sign-off on the same `main` keeps. So
the range is signed on the `main` over which it was cut, before any
other push to it (item 1, below).

The 5th commit holds the words under `mvp/`, which land together: the
page links the guide's section and the ledger's rendering, the set
cites the page, and the ledger's check holds each to the other. The 6th
holds the words under `planning/`: the glossary, the roadmap, and the
planning index; it also brings M19's lines to its result's acceptance
on 2026-12-12 (item 31, below). The candidate's commit holds the
verifier's records and the ledger's pins on them, and nothing else
(item 21, below). The lines that speak of the result land in the 10th
and the 11th commits.

**The tools' sizes.** The tools' design estimated 780 to 1,260 counted
lines (its rows' tops sum to 1,240), for the three commits under
`mvp/tools/`; the review round's fixes, and the counter's, came after
it. Before the review round, those three commits added 1,245, 54, and
131 lines, 1,430 in all, of the test tools' and checkers' kind: 1,290
in `mvp/tools/claim-ledger.py`, 9 in `mvp/tools/cheri-check.sh`, and
131 in `mvp/tools/evidence.py`, 1.13 times the estimate's top and 1.40
times its middle. Five pieces came in over their estimates: the direct
cases of the self-test, 482 lines for 105 cases (estimated 200 to 320,
for about 55); the reader of the counts' record, 418 (250 to 360); the
form's table and its paragraph, 52 (22 to 35); the check of the counts
by the form's keys, 28 (15 to 25); and the bundle's change, 131 (45 to
85). No case or check was cut to fit. As landed, with the fixes, the
four commits add 155, 1,406, 66, and 158 lines, 1,785 in all, of that
kind: 155 in `mvp/tests/check-restart.py`, 1,463 in
`mvp/tools/claim-ledger.py`, 9 in `mvp/tools/cheri-check.sh`, and 158
in `mvp/tools/evidence.py`. The fixes' share of it, 355 lines (the
counter's 155, the ledger tool's 173, and the bundle's 27), was
estimated at 250 to 420. The kind, 12,574 at M18-3's last code commit,
stands at 12,729 after the 1st, 14,135 after the 2nd, 14,201 after the
3rd, and 14,359 after the 4th.

Each new rule was removed alone in a copy of its file, and the
self-test run there. Before the review round's fixes, there were 71
removals in all, 50 in the ledger tool's restart form, 9 in its
self-test's states and the CHERI check's guard, and 12 in the bundle's
change, each caught by a case: in the first, three survived the first
run, and were caught once the cases changed; in the last, three make
the tool raise rather than refuse (item 24, below). The review round's
fixes have 30 more, 13 in the counter, 16 in the ledger tool, and 1 in
the bundle, each caught by a case named for it: at a first build of
the fixes, two of them, the rule that an `on` run's boundary record
ends in a line of the boundary's judge, in the counter and in the
ledger tool, were caught only by an error, and each gained a case of
its own before the four commits were built again. These are the
tools' sub-agent's runs, and their outputs are not in the tree. The
owner session read each line against the code. Before the review round
its reviews were by reading and by the lanes' own removal tables and
cases; for the review round's fixes it also made weakenings of its
own: ten of the counter's new rules, each refused by its named case;
one of the bundle's judged reference, refused by its case; and eight of
the ledger tool's (seven of the counter's rules as its copy holds them,
and its own requirement of the clause's counts), each refused by its
self-test. They ran at the first build of the fixes, whose tools differ
from those that the first four commits land by three added cases
alone, so each result stands; their outputs are not in the tree
either. Who wrote what, and with which tools, is the AI-assistance
disclosure's section 37.

### The claim's page and the ledger's set

**The page.** `mvp/docs/claim-restart.md`, "Restart, notifications,
and a management vocabulary: the M18 candidate's claim", opens: "This
page is the single statement of the claim for the M18 candidate:
restart, notifications, and a management vocabulary, under emulation."
It is not part of MVP 1.0, and changes none of the release's claim, or
the M11, M15, and M16 candidates'. It holds 5.5's clause in its first
blockquote, and the limit's fourteen sentences, in 5.5's order, in a
second, after the heading "Required limit": word for word, checked by
hand against the design's lines when the words were drafted, and by
the owner session's own comparison on 2026-12-12: with whitespace
joined, and the design's blockquote marks and its limit's list marks
set aside, the page's first blockquote is the design's lines 1758 to
1767 at `d3e774c5` (the clause, 614 characters), and its second the
design's lines 1784 to 1810 (the limit's fourteen sentences, 1,528
characters), each equal. Its opening says that they are read beside
MVP 1.0's required limit, the earlier candidates' pages and limits
standing as they are (item 12, below). Until the 10th commit each count
in the clause is its own letter, `[n]`, `[m]`, `[p]`, `[k]`, and `[j]`,
and the page has no section on the candidate. Its section "Where the
evidence is" says what one unit of each count is, what the counts'
record holds, and how the ledger's check holds the counts to it.

**The set.** The ledger's fifth set, after the release's and the M11,
M15, and M16 candidates': name `M18 candidate`; page
`claim-restart.md`; rendering `claim-ledger-restart.md`; firmware
commit `ed70256dd22c09962d146e433834239825ef0616`, as the other further
sets have it; and scope: "M18: restart, notifications, and a management
vocabulary, under emulation, in restart's own images and its test
images, on QEMU's virt machine. No row here is part of MVP 1.0's claim,
of the M11 candidate's, of the M15 candidate's, or of the M16
candidate's, and none is about a released image." Its claim rows, each
a part of the clause:

| Row | The clause's part | Methods | Evidence at the 5th commit |
| --- | --- | --- | --- |
| M18-C01 | Each tested restart stopped at its completion point had placed its VS domain's kernel Image and device tree again as measured at launch, with none of the earlier run's canary words left | adversarial test, semantic checker, emulation | 6: the rows' declaration, the monitor's hart code, the image checker, the oracle, the judge, the measurement log's profile |
| M18-C02 | Each other tested restart reached its new run's init | semantic checker, emulation | 5: the scenario, its chain of runs, the run harness, the judge, the capture checker |
| M18-C03 | Each tested request outside its grant was refused | adversarial test, semantic checker, emulation, host unit test | 6: the SBI core, its host test, the rows' declaration, the policy checker, the guest's management module, the judge |
| M18-C04 | Each tested notification was made pending only at the receiver that the sealed configuration binds | adversarial test, semantic checker, emulation | 6: the SBI core, the hart code, the runtime, the scenario, the rows' declaration, the judge |

That is 23 evidence entries, of 16 files, each with its SHA-256. No row
names a proof as its method (item 9, below). The fourteen non-claim
rows, M18-N01 to M18-N14, each hold one sentence of the limit and a
note that says what it rests on: the design's 5.4 (N01, and N02 with
the pinned emulator's source, QEMU `v10.2.2`'s `target/riscv/`, which
the owner session read for it); its 4.2 (N03); its 4.4 (N04); its 4.7
(N05, N06, and N11); the counts' rule (N07); its 4.9 (N08 to N10); the
sentence before it, for N12, whose note says that the word that FID 5
returns is the evidence of a notification (item 13, below); its 4.11
(N13); and its 6.4 (N14). The notes of C01, C03, and C04 name the
readings of the counts (items 6 to 8, below). The rendering's words on
the counts are the ledger tool's own, from its restart form
(`RESTART_FORM`), not the page's: they do not say that the clause must
have its five counts, once each and in that order, and they do not
name the summaries, the `attempts.tsv` rows, the boundary records, or
the capture checks' records, which the check reads too. Nothing in them
is untrue, and the page says both; they are owed at the tool's next
change (the MVP README's open item 205).

**At the 5th commit** the set names no tree (`candidate_tree` is null),
no claim row cites a gates' record, and each count is its letter. The
ledger's check there: `BE_MVP_CLAIM_LEDGER: PASS checks=45 claims=61
boundary=18 candidate=M11 candidate_claims=10 candidate_non_claims=17
candidates=M15,M16,M18 M15_claims=7 M15_non_claims=21 M16_claims=6
M16_non_claims=15 M18_claims=4 M18_non_claims=14`. The set's states were
tried before the words were committed, by the tools' sub-agent at the
tools' second working commit. In that commit's own state, the ledger as
it was, with no set from M18's on, the check passed, `checks=36`, its
output the same, byte for byte, as at the tools' base. Each further
state was tried in a scratch clone, never on the branch: a stand-in set
on `claim-restart.md`, 5.5's words in its rows, its counts as letters
and no tree named, `checks=45`; that set with a tree named, `checks=45`;
and the state that names a candidate tree and cites a gates' record,
`checks=45`, both with a small stand-in record cited (its counts 2,
9,216, 3, 4, and 7) and on the bundle of a real whole check (its counts
2, 13,108,220, 15, 18, and 53). The self-test passed in each. Without
git, the two trials of that last state each passed with `checks=41` and
the detail `inputs=unchecked (no git)`. With the review round's fixes,
the last state was tried again, on the bundle of the whole check of the
fixes' last working commit, whose tools are the 4th commit's, in a
stand-in gates' record that names that commit: the reader made 160
lines, each the record's own, with git and without; with git it held
each attempt's boundary to its row, its boundary record, and its run's
declared boundary, the judge's exact passing line, each image as the
record's `host/images.sha256` lists it, and the reference that judged
each `n` attempt, and without git each of these but a row's declared
boundary. The check passed, `checks=45`, its counts' line `slots=5`; the
self-test passed; and without git the check passed with `checks=41` and
the same detail. Neither the evidence tool's privacy rules nor the
ledger tool's found anything in the record's 3,229 bundled files, as
bundled and as `rc-record.py` writes them.

**At the 10th commit** the set names
`8a3e3456153eef81ed03a1d1db1a5aa0e7cd749d`; each of its claim rows cites
the gates' record's `MANIFEST.sha256`, last among its evidence, so that
the rows hold 27 evidence entries, of 17 files in all; and its five
counts are written, in groups of three digits (item 11, below): 2,
13,108,220, 15, 18, and 53. The ledger's check there:
`M18 tree: PASS tree=8a3e3456 commit=2b39617e`,
`M18 counts: PASS slots=5 record=mvp/results/20261213-m18-candidate`,
and the last line `BE_MVP_CLAIM_LEDGER: PASS checks=45 claims=61
boundary=18 candidate=M11 candidate_claims=10 candidate_non_claims=17
candidates=M15,M16,M18 M15_claims=7 M15_non_claims=21 M16_claims=6
M16_non_claims=15 M18_claims=4 M18_non_claims=14`. The page's section
"The candidate" names the tree, the three records, and the dates of the
gates, as M16's page does.

### The verifier's records at the candidate

The design's 7.2, point 3: "After the responsible human signs the
range: the target digests and the litmus record derived from his signed
commit, the records' target, with the ledger's pins (C-54, C-56) and
their notes." His signed commit is
`28cada462b4dcda1005dd5822298bb4efbfaf7a1`, the public `main` over
which the range was cut. After the tree at which M18-3f's `verify`
ran, M18-3's range changed one path that the records bind, the guest
management module's opening comment, which moves no byte (M18-3's
section); and the four commits from `09ff2432` to `d3e774c5` change
none: they change `mvp/README.md`, `mvp/docs/ai-assistance.md`, six
planning pages and the planning site's navigation, and add a board
record under `mvp/results/`. The row fix, `28cada46` over `d3e774c5`,
changes one path that the records bind: one line of
`mvp/scenarios/restart/tests.json`. Only that test row's images are
built from it, and none of them is an image that the records read.

- **Where.** In a clean clone at the 7th commit, at the gates' own path,
  so that each ELF file's whole digest that the record reports is the
  gates' build's (2026-12-12, 23:39:30Z to 23:41:36Z; CPUs 0 to 7). The
  paths that the records bind (the litmus tool's inputs: `mvp/src`,
  `mvp/Makefile`, `mvp/scenarios`, the scenario generator, the
  device-tree generator, the policy checker, the port tool, the tool
  lock, `mvp/guest`, and `bringup/k3-b2`) are required equal to the
  signed commit's first: no difference.
- **What.** The committed record's sequences check first, as the MVP
  README's open item 194 says it fails:
  `BE_MVP_LITMUS_SEQUENCES: FAIL be_mvp_runtime_main@gcc`. The excerpt
  of GCC's `be_mvp_runtime_main` is matched again to the build's
  instructions; the target digests are written with the target
  `28cada462b4dcda1005dd5822298bb4efbfaf7a1` and checked,
  `BE_MVP_TARGET_DIGESTS: PASS files=13`; the litmus record is written
  with that target and checked, `symbols=55 changed_digests=1` and
  `BE_MVP_LITMUS_SEQUENCES: RECORDED symbols=89 lines=308`; and the
  tool's self-test runs, `BE_MVP_LITMUS_SELF_TEST: PASS cases=75`. No
  litmus test's program changes: no cited instruction moves, and L1's
  comment alone, which carries the digest of the excerpt that it cites,
  is written again ("The rehearsals", below).
- **Compared** with the owner session's derivation at the signed tip
  before the row fix ("The rehearsals", below): the rehearsal's, but for
  the target line and the ELF lines' whole-file digests.
- **The ledger's pins.** Three rows cite the two files that move: C-54,
  whose entry pins `mvp/verify/litmus/L1.litmus` (`14e42de4d47f` at the
  signed tip), and C-56 and M16-C06, whose entries pin
  `mvp/verify/litmus/sequences.txt` (`cc0e2fd1a2ca`). C-54's pin moves
  to `864fed979e1f`, and C-56's and M16-C06's to `7a8ead3b5a05` (item
  21, below). The entries of `L3.litmus`, `L4.litmus`, `L5.litmus`, and
  M1 to M5 do not move. Each moved pin's note gains a sentence of the
  owner session's. The target digests' file,
  `mvp/verify/target-digests.txt`, is pinned by no row.

**What moves.** By the rehearsal, three files and ten lines: in
`target-digests.txt` its target line and the digests of
`mvp/src/mvp-sbi.c` and `mvp/src/mvp.h`, the two pinned files that M18-3
changed (each with its added lines under `BE_MVP_RESTART`, whose tokens
with the define undefined are the base's); in `sequences.txt` its target
line, one symbol row (GCC's `be_mvp_runtime_main`, into which GCC folds
the plain guest's Image size: the mechanism of the README's item 151),
and the four `elf` lines' whole-file and no-debug digests; and in
`L1.litmus` one comment line. No cited instruction moves: the symbol
keeps its address, `0x10207b620`, and size, `0x1012`, and L1's two cited
addresses, `0x10207c4fa` and `0x10207c504`, are unchanged. At the
candidate the files that move are the same three files and ten lines,
and, for the three pins, the ledger's JSON and its two renderings,
`claim-ledger.json`, `claim-ledger.md`, and `claim-ledger-mappings.md`.

### The checks at each commit

Each of the first five commits, the counter's fix, the tools, and the
words under `mvp/`, gets a whole check of record of its own on the
workstation, at its tree after the review round's fixes and over the row
fix: its `./mvp/mvp check`, then `./be model-check`, from a clean clone,
alone, on CPUs 0 to 5, 8, 9, 12, and 13, with the guest's outputs and
the two earlier firmware and U-Boot builds seeded from M18-3's build, so
that no build reaches the network; the ledger's check and its self-test
are in it. No commit's check stands for another's code. The checks of
record begun before the review round, at the labels that it read, were
superseded ("The review round", below). So was the 4th's check of record
at its tree before the row fix, which passed (10:39:23Z to 12:26:07Z);
no record rests on it.

| Commit | CPUs; from, to (UTC) | What the check showed |
| --- | --- | --- |
| 1 | CPUs 0 to 5, 8, 9, 12, and 13; 15:14:46Z to 16:52:36Z on 2026-12-12 | PASS: 131 QEMU runs in 136 attempts, 5 refused; none of `restart`'s 7 judged attempts over the margin; `restart`'s test rows 100 in 103, 3 refused, none of their 100 judged attempts over the margin; the device path's test rows 132 in 133, 1 unmet attempt, of `gcc/c-alt`, made again; the mapping protocol's 44 in 44; `BE_MVP_RESTART_COUNTS: n=2 m=13108220 p=15 k=18 j=53 taken=36 apart=62`; the bundle, `files=3167 images=2547`; the ledger's check `checks=36`; `./be model-check` PASS, in 321 s |
| 2 | CPUs 0 to 5, 8, 9, 12, and 13; 16:52:39Z to 18:29:11Z | PASS: 131 QEMU runs in 143 attempts, 12 refused; none of `restart`'s 7 judged attempts over the margin; `restart`'s test rows 100 in 101, 1 refused, none of their 100 judged attempts over the margin; the device path's test rows 132 in 132; the mapping protocol's 44 in 44; `BE_MVP_RESTART_COUNTS: n=2 m=13108220 p=15 k=18 j=53 taken=36 apart=62`; the bundle, `files=3184 images=2547`; the ledger's check `checks=36`; `./be model-check` PASS, in 322 s |
| 3 | CPUs 0 to 5, 8, 9, 12, and 13; 18:29:14Z to 20:06:48Z | PASS: 131 QEMU runs in 141 attempts, 10 refused; none of `restart`'s 7 judged attempts over the margin; `restart`'s test rows 100 in 101, 1 refused, none of their 100 judged attempts over the margin; the device path's test rows 132 in 132; the mapping protocol's 44 in 44; `BE_MVP_RESTART_COUNTS: n=2 m=13108220 p=15 k=18 j=53 taken=36 apart=62`; the bundle, `files=3179 images=2547`; the ledger's check `checks=36`; `./be model-check` PASS, in 318 s |
| 4 | CPUs 0 to 5, 8, 9, 12, and 13; 20:06:52Z to 21:49:52Z | PASS: 131 QEMU runs in 146 attempts, 11 refused; 4 of `restart`'s 11 judged attempts over the margin (`gcc/restart-rva23` 1, passing at attempt 2; `gcc/restart-k3-like-smepmp` 1, passing at attempt 2; `clang/restart-plic` 2, passing at attempt 3); `restart`'s test rows 100 in 105, 4 refused, 1 of their 101 judged attempts over the margin (`gcc/r15-9` 1, passing at attempt 2); the device path's test rows 132 in 133, 1 unmet attempt, of `gcc/c-alt`, made again; the mapping protocol's 44 in 44; `BE_MVP_RESTART_COUNTS: n=2 m=13108220 p=15 k=18 j=53 taken=36 apart=62`; the bundle, `files=3245 images=2547`; the ledger's check `checks=36`; `./be model-check` PASS, in 375 s |
| 5 | CPUs 0 to 5, 8, 9, 12, and 13; 21:50:05Z to 23:35:54Z | PASS: 131 QEMU runs in 144 attempts, 11 refused; 2 of `restart`'s 9 judged attempts over the margin (`clang/restart-plic` 2, passing at attempt 3); `restart`'s test rows 100 in 105, 4 refused, 1 of their 101 judged attempts over the margin (`gcc/t-notify-restarting` 1, passing at attempt 2); the device path's test rows 132 in 132; the mapping protocol's 44 in 44; `BE_MVP_RESTART_COUNTS: n=2 m=13108220 p=15 k=18 j=53 taken=36 apart=62`; the bundle, `files=3223 images=2547`; the ledger's check `checks=45`; `./be model-check` PASS, in 354 s |

**Three checks of record failed.** The 1st commit's check of record, on
CPUs 0 to 7 from 10:39:23Z to 11:22:14Z, failed in its ordinary suite on
the restart margin alone, in two of `restart`'s own runs:
`gcc/restart-plic`, five attempts, two of them refused and three over
the margin, and `clang/restart-k3-like`, over it in each of its three.
The suite ran 131 runs in 149 attempts, 13 refused, and 7 of `restart`'s
12 judged attempts were over the margin: three in each of those two
runs, and one in a run that passed at a later attempt. In each path over
the margin the clear of the window took 6.9 to 10.8 million ticks, where
a passing restart's takes about 1.8 million (M18-3's section). Two
checks of record ran at once, the 1st's on CPUs 0 to 7 and the 4th's on
CPUs 8 to 13, and each set held one of the host's two most thermally
throttled cores, core 12 (CPUs 6 and 7) and core 20 (CPUs 10 and 11),
throttled for 2,962 s and 9,577 s since the host's boot; the 4th's
ordinary suite, beside it, passed, with 4 attempts over the margin, each
of whose runs passed at a later attempt. The owner session read the
failure as the host's, not the commit's: the 1st commit changes no byte
of any image, and the MVP README's open item 200 says that `restart`'s
runs go over the margin on a slow or a loaded host. So the 1st commit's
check ran again from 11:51:11Z, on CPUs 0 to 5 from 11:53:15Z (it began
on CPUs 0 to 5, 24, and 25, and was moved in its build), and the 4th's
was moved from CPUs 8 to 13 to CPUs 8, 9, and 12 to 15 at about 11:50Z,
so that neither held either of those cores; the 2nd's ran beside the
1st's run again (below). By the responsible human's decision of
2026-12-09 (M18-3's section, its item 66), a check of record in which a
run's every attempt is over the margin is a stop for him: the owner
session ran this one again first, as M18-3's decision 7 did, but beside
another check of record on other CPUs, not alone. That failure goes to
him with the result, and his sign-off of the range decides it. The
failed check's clone and records are kept, and no record rests on it
(item 26, below).

The 2nd commit's check of record, at its tree after the review round's
fixes, ran from 12:26:10Z to 13:09:48Z, beside the 1st commit's run
again, which was on CPUs 0 to 5. It began on CPUs 8 to 13, and was moved
to CPUs 8, 9, and 12 to 15 one second after it began; those CPUs hold
neither of the two most throttled cores. It failed in its ordinary
suite, by the margin: 131 runs in 146 attempts, 8 refused and 1 failed;
`clang/restart-k3-like` was over the margin in each of its three
attempts, and 8 of the suite's 14 judged `restart` attempts were over
it. The check stops at the ordinary suite's failure, so its other suites
and `restart`'s test rows did not run. Its clone and records are kept,
and no record rests on them. After it, the owner session read the
processor package's throttle counter at 13:11Z: it had not grown while
the 1st commit's check ran alone, from 13:09:48Z. At 13:13Z it decided,
as M18-3's decision 7 did, that every check of record that remained
would run alone, with nothing beside it, on CPUs 0 to 5, 8, 9, 12, and
13, and put that to the responsible human as a default that stands if he
says nothing; its alternative was `t0: alone`, the 1st commit's run
again, from its start, alone. He did not take the alternative, and the
default stood. Light work beside the checks, the release clone's text
checks and M20's light steps, ran on CPUs 24 to 31. The 3rd commit's
check, which was to follow the 1st's run again, was stopped before it
began; its check of record is at its tree over the row fix.

The 1st commit's check, run again from 11:51:11Z to 13:24:31Z on CPUs 0
to 5, ran beside the 2nd's until 13:09:48Z, then alone. Its ordinary
suite passed: 131 runs in 139 attempts, 6 refused; 2 of its 9 judged
`restart` attempts were over the margin, each in a run that passed at a
later attempt. The device path's test rows passed, 132 in 132, as did
their twins' step, its three rows, and the mapping protocol's rows, 44
in 44. `restart`'s test rows ran from 13:20Z to 13:24Z, with nothing
beside them: 100 runs in 101 attempts, 1 refused and 1 failed. The
failed row was `r15-10-restarting`, at its first attempt, by one
finding, not the margin: "notices: VS domain 1's restart into run 2: its
notice to VS domain 0 not received". Hart 0's `NOTICE` line for that
notice reads `result=not-delivered`, and the run's capture check passed.
No attempt was called `MARGIN`, so the harness did not make it again.
Its clone and records are kept, and no record rests on them. Its cause
is a race in the row's own script, and the row fix ends it ("The row
fix, signed apart", below).

The 5th, the 6th, and the 7th commits change no code: the 5th changes
the words under `mvp/` and the ledger's set, which `./mvp/mvp check`
reads, the 6th `planning/` alone, and the 7th the disclosure. So the 5th
gets a whole check of record of its own, in the table above, as M16-4's
5th did, beside the release clone's text checks; its first, at the label
that the review round read, passed (06:15:20Z to 08:04:23Z), and was
superseded like the others ("The review round", below). The 6th and the
7th get the text checks alone, the ledger's check among them, and no
whole check of their own (item 27, below). The text checks are the 5th's
`check-code.sh`, the 6th's `check-plan.sh`, and the 7th's
`check-result.sh`, the code checks and the documentation's: each PASS,
on 2026-12-12, at commits of the same trees over the signed `28cada46`:
the 5th's from 21:16:12Z to 21:21:23Z, the 6th's from 21:21:23Z to
21:27:40Z, and the 7th's from 21:27:40Z to 21:34:28Z. M16-4's 6th and
7th had the same. The 8th is the candidate, whose checks are the gates:
the gates' `check`, from a clean clone, holds the 7th's tree with the
verifier's records. The 9th, the 10th, and the 11th report their own
checks in their messages, as M16-4's result did: a page cannot hold the
result of a check of the tree that it is part of. Among them is the
design's 7.3: "at M18-4, a whole `./mvp/mvp check` at the result's tree,
once the ledger names its evidence", at the 11th commit's tree.

The release clone's text checks on the first eight final commits: each
PASS, in two chains run at once from 23:53:54Z on 2026-12-12: the 1st to
the 4th commits' `check-code.sh`, to 00:11:10Z on 2026-12-13, and the
5th's `check-code.sh`, the 6th's `check-plan.sh`, the 7th's
`check-result.sh`, and the 8th's `check-code.sh`, to 00:14:29Z on
2026-12-13.

Development checks came first, in the clone where the tools were
written, from 2026-12-12, 00:15Z, to 04:46Z, before the review round; no
record rests on them. The tools' self-tests passed at each working
commit (the ledger's with
`candidate_mutations=249 candidate_variants=36` at the first, against
150 and 30 at the base, and 275 and 39 at the second; the CHERI check's
own 18 cases; the bundle tool's 281 cases, against 270, at the third).
At the third the tools' sub-agent ran one whole check from a clean
clone, on CPUs 0 to 7 of the workstation, from 02:28:32Z to 04:03:09Z
(5,677 s): `BE_MVP_CHECK: PASS`; the ordinary suite 131 runs in 138
attempts, 7 refused; `restart`'s test rows 100 in 101, 1 refused; the
device path's rows 132 in 132; the mapping protocol's rows 44 in 44; the
six sessions; no MARGIN attempt; `BE_MVP_RESTART_COUNTS: n=2 m=13108220
p=15 k=18 j=53 taken=36 apart=62`; and the bundle,
`files=3163 images=2547`, with `t-canary.json` and its pin under
`restart-tests/`, byte for byte the build's. Nothing was fetched. Whole
checks of the tools' first two commits as they stood before the review
round, the 2nd and the 3rd here without their fixes, also ran on a
second host, as development checks: both from 05:09Z to 07:29Z on
2026-12-12, on a host of 8 virtual CPUs that is never a host of record;
each failed in `restart`'s test rows alone, where the same two rows,
`r15-10-restarting` and `t-notify-restarting`, took longer than the
restart rule's margin, half of a 16,777,216-tick window, in all three of
their attempts (paths of 9,290,663 to 9,825,516 ticks), and every other
row passed; no record rests on them. After the review round, the tools'
sub-agent ran the light checks at each of its four working commits with
their fixes, all four at once on CPUs 24 to 27, from 08:38:24Z to
08:47:24Z, each passing: the judge's self-test 539 cases at each; the
bundle tool's 270, 270, 270, and 282; the CHERI check's 15, 15, 18, and
18; the ledger's check `checks=36`; and the ledger's self-test
`candidate_mutations` and `candidate_variants` 150 and 30, 263 and 37,
290 and 42, and 290 and 42. It then ran one whole check, from a clean
clone of the last of them, whose tools are the 4th commit's, on CPUs 0
to 7, from 08:49:39Z to 10:25:18Z (5,739 s): `BE_MVP_CHECK: PASS`; the
ordinary suite 131 runs in 147 attempts, 16 refused; `restart`'s test
rows 100 in 103, 3 refused (each of the 19 refused attempts a
boundary-off run whose firmware booted on hart 1 or 2, and each of their
runs passing at a later attempt); the device path's rows 132 in 132; the
mapping protocol's rows 44 in 44; the six sessions; no MARGIN attempt;
the same `BE_MVP_RESTART_COUNTS` line; and the bundle,
`files=3227 images=2547`, with `t-canary.json` and its pin, the
reference that judged both counted `n` attempts, and a `result.json` for
each of `restart`'s 103 test attempts. Against the whole check before
the review round, no image's bytes changed: the same 2,547 paths, 1,993
equal and 554 differing by the build's directory or its commit. The
counts' record has 160 lines, naming the same 31 attempts, with the same
totals and the same 62 `apart` lines; 90 lines differ, each only in a
judge's record's SHA-256, a console's line numbers, or the reference's
SHA-256. Nothing was fetched. A whole check of a first build of the
fixes was stopped 2 min 22 s after it began, before any QEMU run, and
gave no result. No record rests on any of these checks.

### The row fix, signed apart

**The cause** is the row's own script. In `r15-10-restarting`, VS domain
0 asks hart 0 to restart VS domain 1 while VS domain 1 is restarting,
and hart 0 refuses the call `SBI_ERR_INVALID_STATE`, as the row asks; VS
domain 0's list, `S1,A1,I1,S2,A2,C3:1=-10,E`, then ends. The row's
switch, `ORDER_RESTARTING`, holds hart 0's take of VS domain 1's restart
report until hart 0 has answered that call, and hart 0 posts the notice
to VS domain 0 when it takes the report. VS domain 0's hart, waiting in
HS for the answer, reads its inbound ring once a tick, the first time
one tick period after the call (262,144 ticks of the time counter, 26.2
ms at the emulator's 10 MHz). In the ten passing runs of the row kept
since M18-3d, hart 0 answered 0.9 to 25.5 ms after the call; VS domain
0's hart took the notice at its first read, 26.2 to 26.4 ms after the
call, and VS domain 0 powered off 1.1 to 5.4 ms after taking it. In the
failed run hart 0 answered 26.1 ms after the call, 0.1 ms before that
read: VS domain 0's hart took the answer without the notice, and VS
domain 0 powered off 1.5 ms after the answer, before its next read. Hart
0 then dropped the notice at VS domain 0's shutdown. The monitor did
what the design says (its 4.7): a receiver that shuts down before a
notice's receipt never answers it, and hart 0 drops the notice at the
receiver's `SHUTDOWN`, with an audit line that says not delivered. The
row's judge requires each notice that the row declares to be delivered,
and an attempt is made again only when the judge calls it `MARGIN` (the
guide's section 3), so the run failed at its first attempt, and with it
the check. It is not the margin, and not a defect of the monitor.

**The fix** is data alone, one line of
`mvp/scenarios/restart/tests.json`, in the form of the MVP README's item
190: VS domain 0's list waits a second of the guest's own time (`W1000`)
before its `E`, as `S1,A1,I1,S2,A2,C3:1=-10,W1000,E`, about 2.4 s of the
time counter, while a notice that misses a read is taken one tick period
later. It is a wait, not a synchronization: a notice posted more than
about 2.4 s of the time counter after hart 0's answer would still be
lost. The longer run stays far inside a test image's budget
(`0x10000000` ticks, 26.8 s), and the row's calls, management lines, and
declared ends are unchanged. A list that waited for the notice itself, a
take call and then `D` with bit 63, as in `t-notify-restarting`, would
exclude the race by construction; that is a later change of the rows,
and the MVP README's open item 206, in the 5th commit, says so. Every
other row that declares a notice is unchanged: the receiver of
`t-notify-restarting` waits for the notice itself, and in the kept
passing runs of the others, each receiver whose run ended did so at
least 125 ms after it took its notice. The fix changes that row's VS
domain 0 tree, whose kernel command line holds the list, and what is
made from it: VS domain 0's expected launch register, the row's
expectation and reference, and its monitor's flat and boot images. No
other row's files change. In the 5th commit, the three rows of the set
that pin `tests.json`, M18-C01, M18-C03, and M18-C04, pin the fixed
file, and each note says so in a sentence.

**Why apart.** `mvp/scenarios` is among the paths that the litmus record
names (`mvp/verify/tools/litmus.py`'s `INPUTS`), and `litmus.py` refuses
to write that record unless those paths in the tree equal the commit
that it names; the candidate's records are derived from a signed commit
(the design's 7.2, point 3). So the fix came first, as a commit of its
own, and the range follows it.

**The sign-off.** The fix was one commit over
`d3e774c562d8c083024ac0be896ce861994b9f81`, reviewed as `ebae4f83`. The
responsible human signed it off and pushed it on 2026-12-12 as
`28cada462b4dcda1005dd5822298bb4efbfaf7a1` (its committer date
20:35:18Z), the public `main`; his sign-off accepts that one change, and
nothing more. The range's eleven commits are over it, and the
candidate's derivation names it (item 33, below).

**Its checks and its review.** A whole check of record, at a scratch
commit of the same tree (`9a7c2e8e`), alone, ran from 13:35:51Z to
15:14:43Z, and passed: the ordinary suite, 131 runs in 137 attempts, 6
refused; the device path's rows, 132 in 132, and their twins' step, its
three rows; the mapping protocol's rows, 44 in 44; `restart`'s test
rows, 100 in 103 attempts, 3 refused, with `r15-10-restarting` passing
at its first attempt and its notice received; no attempt was called
`MARGIN`; and `./be model-check` passed. Before it, five single runs of
the changed row passed, 5 of 5; in one of them hart 0 answered as late
as in the failed run, and the notice was taken at the next read. Against
a check without the fix, only that row's five listed outputs change, and
only its unlisted generated files. One review round, on another model
family, `gpt-6.2-sol`, at `max`, with its long-context tier: five
findings, all taken. The release clone's code checks passed at that
scratch commit and at the commit put to him.

### The rehearsals

- **The derivation, at the signed tip before the row fix** (2026-12-12,
  05:01:44Z to 05:04:54Z; the owner session's, on CPUs 28 to 31, in a
  fresh clone of `d3e774c562d8c083024ac0be896ce861994b9f81`, tree
  `9923ec7ab4c53807dbd79f9ef5515efb050c16be`, its guest's outputs and
  the two earlier firmware and U-Boot builds seeded from another
  checkout, with no fetch and no kernel build). The monitors were built
  by `./mvp/mvp image`. The committed record's sequences check failed,
  as the MVP README's open item 194 says: its first finding was GCC's
  `be_mvp_runtime_main` (`sha256 1a36c543...` where the build's is
  `6f36a38a...`), the one symbol that changed, and its line ends "and
  4 more lines": the record's four `elf` lines, one for each monitor
  that it reads, differed too. The excerpt matched again: the symbol at
  `0x10207b620`, size `0x1012`, as recorded, and each of its four cited
  instructions at the same offset (`+0`), L1's two addresses unchanged.
  Then `symbols=55 changed_digests=1`; the target digests written and
  checked, `BE_MVP_TARGET_DIGESTS: PASS files=13`, with the export of
  the specification's Revision 1 (`93a8d136`); the litmus record
  written and checked, `BE_MVP_LITMUS_SEQUENCES: PASS elfs=4
  symbols=89 lines=308 elf_files=equal`; the tool's self-test
  `cases=75`. The records' difference from the committed ones: three
  files, ten lines added and ten removed ("What moves", above). The
  rehearsal ran no `herd7`: L1's program does not change, and the
  litmus suite runs in `verify`. The target then moved to the row fix's
  signed commit, `28cada46`, which changes none of the bytes that the
  records describe; the candidate's derivation is compared with the
  rehearsal but for the target line and the ELF lines' whole-file
  digests, as the derivation's driver does.
- **A stand-in gates' record, and the set that cites it** (the tools'
  sub-agent's, at its third working commit, before the review round,
  from 04:05:14Z to 04:46Z). The bundle of its whole check (above) was
  made a stand-in gates' record (3,166 files in its manifest, its
  `rc.txt` naming that working commit and its tree), and a stand-in set
  named that tree, with each count its total: the state that names a
  candidate tree and cites a gates' record. The ledger's reader made
  each of the counts' record's 160 lines again, with git and without;
  the ledger's check passed, `checks=45`, with `counts: PASS slots=5`,
  and without git `checks=41`; the self-test passed, in 318 s; the
  record tool's privacy rules found nothing in the bundle's 3,165
  files. The CHERI check then ran from a clean clone of that state,
  with a local `main` at it (04:12:56Z to 04:40:45Z, 1,669 s):
  `BE_MVP_CHERI_CHECK: PASS`; its first part's 24 make checks and 56
  QEMU runs in 66 attempts; its second part found the stand-in record's
  246 plain images, the reference build's, and its own plain build's
  one list, digest for digest, and set 774 aside, the test rows' images
  (375 of the device path's, 117 of the mapping protocol's, and 282 of
  `restart`'s); its third part's 50 runs in 60 attempts.
- **No separate rehearsal of the gates** (item 28, below). The gates of
  record run at the candidate. Their driver was to stop before
  `verify`, so that the records step and the set's second state were
  tried on their record first; it was started without that stop, and
  ran straight through: `verify` began at 04:10:48Z on 2026-12-13, as
  the CHERI check ended, in the gates' clone ("The gates", below). No
  trial is made: one in that clone while `verify` runs would change the
  clone's tree, which the driver reads when `verify` ends ("`verify` at
  the candidate", below), and after `ALL GATES DONE` the records step
  runs once, as the real one ("The records", below). The set's second
  state, the ledger's set naming the candidate's tree, citing that
  record, and with its counts written, is checked by the ledger's check
  at the 10th commit ("The claim's page and the ledger's set", above)
  and by the whole check at the 11th commit's tree ("The checks at each
  commit", above).

### The gates

The design's 7.3 confirms the M16 plan's list: "the MVP's tool lock;
`./mvp/mvp check`; `evaluate`; the U-Boot rehearsal; `kernel-repro`;
`./be model-check`, with the new gate in it; the model's evaluator;
`verify`, with every suite; the CHERI check; and the board's build gate,
which runs nothing on the board. No gate is added." Each gate runs from
a clean clone of `2b39617e9c9356b78dc08e6081b19872b37393a8`: one at a
time, in the order below, as a transient service on `l1` (CPUs 0 to 5,
8, 9, 12, and 13), behind an empty environment; the board's build gate
after `check`, in the same clone, with the vendor's published files read
by path, each against its pin; the CHERI check in a second clean clone,
whose local `main` is the candidate, so that its plain reference is the
candidate itself; and the two evaluators in their pinned images, with
the quiet file of M12's work, which shares the host, set around each,
since their containers cannot be pinned to CPUs. Each clone took its
fetched inputs from the host, as M16's candidate's clones did: the
evaluator's package cache (265 RPMs) and the verifier's (482 RPMs, with
its five source archives), the firmware base's source and the pinned
Linux from the host's mirrors, the two userland archives with their
signatures (`busybox-1.36.1.tar.bz2` and `musl-1.2.6.tar.gz`), and the
two earlier builds that the lock pins by SHA-256 (the earlier firmware,
`fw_dynamic.bin`, and the rehearsal's U-Boot, `u-boot.bin`). The driver
stops at the first gate that fails: none did. It was to stop before
`verify` too, so that the records step and the set's second state were
tried on the gates' record first ("The rehearsals", above); it was
started without that stop, and ran straight through: the CHERI check
ended at 04:10:48Z on 2026-12-13, and `verify` began then, in the first
clone. No trial is made in that clone: the records step runs once, after
`ALL GATES DONE`, as the real one ("The records", below).

| Gate | When (UTC) | Result |
| --- | --- | --- |
| The tool lock | 00:15Z on 2026-12-13 | PASS, in 4 s: `BE_MVP_LOCK: PASS roles=33 host_only_skipped=0 closure=259 lock_sha256=7fba0ae202de` |
| `./mvp/mvp check` | 00:15Z to 01:49Z on 2026-12-13 | PASS, in 5,616 s: 131 QEMU runs in 143 attempts, 12 refused, none of `restart`'s 7 judged attempts over the margin; the device rows' 132 runs in 132 attempts; the mapping protocol's 44 runs in 44 attempts; `restart`'s test rows 100 runs in 107 attempts, 5 refused, 2 of their 102 judged attempts over the margin (`gcc/c-grant-all` 1, passing at attempt 2; `gcc/t-stale-notify` 1, passing at attempt 2); six sessions; the twins' step, three rows; `BE_MVP_REMAP_COUNTS: changes=9 failures=9`; `BE_MVP_RESTART_COUNTS: n=2 m=13108220 p=15 k=18 j=53 taken=36 apart=62`; the bundle, `files=3225 images=2547`; the ledger's 45 checks, with `M18 counts: PASS slots=5 record=none` |
| The board's build gate, `./mvp/mvp k3-board-gate` | 01:49Z on 2026-12-13 | PASS, in 23 s: `BE_MVP_K3_GATE: PASS steps=9 images=38`; nothing runs on the board |
| `./mvp/mvp evaluate` | 01:49Z to 03:26Z on 2026-12-13 | PASS, in 5,820 s: `images=2547 same=2547 differing=0` |
| The U-Boot rehearsal | 03:26Z to 03:32Z on 2026-12-13 | PASS, in 373 s: 7 cases in 7 attempts |
| `kernel-repro` | 03:32Z to 03:33Z on 2026-12-13 | PASS, in 64 s: 30 outputs identical in two builds |
| `./be model-check` | 03:33Z to 03:39Z on 2026-12-13 | PASS, in 329 s: stage 1, the differential, Model 0.3, the protocol's gate, and the lifecycle gate |
| The model's evaluator | 03:39Z to 03:44Z on 2026-12-13 | PASS, in 322 s |
| The CHERI check | 03:44Z to 04:10Z on 2026-12-13 | PASS, in 1,566 s: its three parts; the 246 plain images of its default build each equal a reference build's of the same commit, `records=none` |
| `./mvp/mvp verify` | 04:10Z to 09:46Z on 2026-12-13 | PASS, in 20,114 s: every suite's verdict is M18-3f's run's |

**What each gate gains** (the design's 7.3). From M18-3: `check` runs
`restart`'s own runs and its test rows, with the judge, the counts'
record, and the image checker's restart rules; `evaluate` compares
`restart`'s images with the rest; `kernel-repro` builds M18's guest;
`./be model-check` and the model's evaluator check the lifecycle
model's seven modules and stage 1's readings; the U-Boot rehearsal and
the board's build gate gain no case; and the CHERI check builds no
`restart` image (the design's 4.18). From M18-4: `check` runs the
judge's counter as the 1st commit has it, the ledger's checks of its
fifth set, and the tools' new cases, and its bundle holds the counted
`n` lines' log references, each the one that judged its attempt; the
CHERI check sets aside `restart`'s test images in a gates' record; and
`verify` reads the records derived from his signed commit, and nothing
of `restart`'s images (the design's 6.4).

**The outputs compared.** `check`'s list of its outputs against M18-3's
gates' list (at its 20th commit, 2026-12-11): of the 2,547 outputs that
both lists hold, 1,988 are equal byte for byte and 559 differ:
`r15-10-restarting`'s flat image and its two boot images, which the row
fix changes, and 343 ELF files, 206 JSON files, and 7 SHA-256 lists;
none is in one list alone.

**The accepted gates' lines in `./be model-check`:** the same, line for
line. At M18-3's gates they were: stage 1's `theorems=26
assumptions_closed=26 citations=100 layout_sha256=954585062acd` (its
readings list, at M18-3f's end,
`cited=99 same=71 restart=28 changed=0 missing=0`); the policy layer's
differential `comparisons=241`; Model 0.3's `statements=220` and
`cases=395 agree=395`; the mapping protocol's gate
`modules=9 statements=163`; and the lifecycle gate `PASS modules=7
statements=222 theorems=44 lemmas=178 reports=44 closed=44 obligations=6
self_test=54`. M18-4 changes nothing under `mvp/src`, `mvp/guest`, or
`model/`, so no reading's cited text moves.

**Beside the gates** ran light work alone, on CPUs 14, 15, and 24 to 31,
which none of the gates' pinned steps used (the containers of
`evaluate`, the model's evaluator, and `verify` cannot be pinned): the
owner session's reading of records and of the lanes' work, its reviews,
and its runs of tools' self-tests, each under a memory cap; and the
light steps of the sub-agents of M20's build and of this record's
drafter, each on CPUs of its own: reading, writing, and their tools'
self-tests. No other whole check, gate, or container ran on the
workstation: every container started there from 00:15Z was one of the
gates' own, the evaluator's, the model's evaluator's, and the
verifier's. M20's build ran its heavy steps on a second host, among them
two whole checks of its own range, from 00:14Z to 02:13Z and from
07:37Z; no record here rests on them.

### `verify` at the candidate

The design's 7.2, point 4: "At the candidate: the gates of 7.3, from a
clean checkout"; `verify` with every suite is one of them, and the
verifier's records that it reads are the ones derived from his signed
commit, now committed. As at M18-3f, it covers the plain monitors'
leaves, as recorded, and says nothing of `restart`'s images, whose
guarded code no accepted proof covers. A changed verdict would be the
plan's stop 9.

`./mvp/mvp verify` runs with every suite at
`2b39617e9c9356b78dc08e6081b19872b37393a8`, from 04:10:48Z on 2026-12-13
to 09:46:02Z on 2026-12-13: 20,114 seconds, exit status 0, and its tree
afterwards clean. Each suite:

- the sequences check:
  `PASS elfs=4 symbols=89 lines=308 elf_files=equal`;
- the target digests: `PASS files=13`;
- token-equal: the self-test `PASS cases=28` and the equality
  `PASS tokens=686`, over `mvp/src/mvp-sbi.c:264-387`;
- the qualification: `PASS arms=9 qualified=6 not_run=0`;
- the litmus suite:
  `PASS premises=9 controls=12 never=10 sometimes=12 not_run=0`;
- WP: `OPEN goals=134 proved=130`, with 18 of 24 mutants killed;
- CN: `OPEN goals=55 proved=5`, with 1 killed;
- CBMC, Leaf A: `SUCCESSFUL properties=336`, with 22 killed, at unwind
  4;
- CBMC, the ring: `OPEN properties=14931 checked=13547`;
- the near-limit list:
  `LISTED kinds=12 runs=4436 untimed=1 near=0 crossed=264`.

**Against M18-3f's run of record**, the second run at M18-3f's tree
(2026-12-10, 21:03:36Z, to 2026-12-11, 02:51:09Z, 20,853 s), whose
suites printed: the sequences
`PASS elfs=4 symbols=89 lines=308 elf_files=equal`; the target digests
`PASS files=13`; the token tool's self-test `PASS cases=28` and the
token equality `PASS tokens=686`, over `mvp/src/mvp-sbi.c:264-387`; the
qualification `PASS arms=9 qualified=6 not_run=0`; the litmus suite
`PASS premises=9 controls=12 never=10 sometimes=12 not_run=0`; WP
`OPEN goals=134 proved=130`, with 18 of 24 mutants killed; CN
`OPEN goals=55 proved=5`, with 1 killed; the bounded model check of Leaf
A `SUCCESSFUL properties=336`, with 22 killed, at unwind 4; the ring's
`OPEN properties=14931 checked=13547`; and the near-limit list
`LISTED kinds=12 runs=4436 untimed=1 near=0 crossed=265`: 7 of the
record's 32 files differ once each run's metadata is set aside
(`verify.txt`, `qualification.txt`, `qualification.json`, `litmus.txt`,
`leaf-a/wp/mutants.txt`, `leaf-a/wp/rounds.txt`, and
`leaf-a/wp/vacuity.txt`), and no suite's verdict differs. Its records
were derived in place at a scratch commit of M18-3f's tree, and are
scratch (M18-3's section).

**Against the M16 candidate's record,**
`mvp/results/20261207-verify-m16-candidate/`, against which M18-3f's run
differed in 11 of its 32 files once each run's metadata was set aside: 8
of the record's 32 files differ once each run's metadata is set aside
(`verify.txt`, `litmus.txt`, `leaf-a/wp/mutants.txt`,
`leaf-a/wp/vacuity.txt`, `leaf-a/cn/mutants.txt`,
`leaf-a/cn/transcription.txt`, `leaf-a/cbmc/mutants.txt`, and
`leaf-b/defect-room.txt`), and no suite's verdict differs.

The owner session read each file that differs, run by run. Against the
M16 candidate's record: the token gate finds the same 686 tokens at
`mvp/src/mvp-sbi.c:264-387`, where it had `204-327`, since the range
adds 60 lines to that file above the leaf, each under `BE_MVP_RESTART`;
Leaf A's five files of mutants, vacuity, and transcription differ in the
leaf's line numbers alone, each 60 higher; `litmus.txt` differs in the
digests of the records that the candidate's commit derived again (L1's
program is the same, and every test's verdict is that record's); Leaf
B's `defect-room.txt` differs in the bounded model checker's
counterexample of the recorded `room` defect (erratum S-5), its nine
verdict lines equal; and two runs of the bounded model check of Leaf A's
mutants with the `sat` solver, m17's and m18's, which ended at their 600
s limit there, end inside it here, while m15's ends at it here, each of
the three mutants killed by the same properties in both records. Against
M18-3f's run, on this host: runs at their time limits that are unproved
either way (the WP qualification's `wrong-implementation` case,
`failed=1 timeout=2` for `timeout=3`; the one open goal of the WP
vacuity cases `vacuity-ensures` and `vacuity-ensures+lemma-options`,
failed for a timeout), killed either way (m14, with a third goal,
`D_place_here`, at its limit, and m17, by `D_gpa_here` alone, where
`D_place_here` was at its limit too), or open either way (round 0's
`D_inject_vsstatus_rest`, its part 13 ending inside its limit here,
1,088 obligations proved for 1,087; round 1 proves 130 of 134 goals in
both); and the digests in `litmus.txt`. So the near-limit list is one
lower than each, 264 where both had 265: by the bounded model checker's
runs against the M16 candidate's record, and by those three prover runs
against M18-3f's. No verdict changed: not the plan's stop 9.

### The claim's counts

The design's 5.5 says what one unit of each count is, and the page's
section "Where the evidence is" says it again; M18-3's section gives
the counter, its units, and its five readings of 5.5 ("The counts of
5.5"), which the result takes as they were signed (items 6, 7, and 10,
below). In short: `[n]`, a passing boot of `t-canary`, the one test
row whose only switch is `STOP`, on each machine row on which it runs;
`[m]`, the words of the restarting VS domain's fill lines in each such
boot's earlier run, in its window and its response page; `[p]`, the
restarts of `restart`'s own runs (5.2's runs 3, 4, and 6), each
credited by its new run's first init line after hart 0's
`DOMAIN_RESTARTED`; `[k]`, each request answered `SBI_ERR_DENIED` (the
design's 4.4, check 3); and `[j]`, each notify that succeeded and each
notice received (`result=pending`), `taken` counting those whose bits a
FID 5 returned to the receiver's run, in the console's order. One take
may credit several notifications: where a bit was made pending more
than once before a FID 5 returned it, each of those notifications is
counted once, as taken by that one FID 5, by the console's order
(M18-3's reading 5; item 8, below). Set apart are 5.3's row 16 (the
hostile-monitor rows), every boundary-off copy, and every row with a
test switch but `STOP`.

**The counts' record**, `records/restart-counts.txt`, written by
`tests/check-restart.py counts` in `check` from `restart`'s own runs and
the test rows' runs: its head names its schema,
`be-mvp-restart-counts-v1`, and the SHA-256 of the rows' declaration, of
the list of 5.3's cases, and of `restart`'s expectation, and a line
states the rule by which runs are set apart; then one line for each run
set apart, naming its toolchain and run, its reasons (`case-16`,
`switch`, or `boundary-off`), and its switches, with no attempt and no
digest; then one line for each counted unit, `n`, `m`, `p`, `k`, or `j`,
and a `none` line for each restart that no init line of its new run
followed, each naming its attempt and its judge's record's SHA-256, each
`n` line also the SHA-256 of the image that its attempt ran and of the
log reference that judged that attempt, and the address, size, and
SHA-256 of its VS domain's kernel Image and device tree; and a last line
with the totals and no `PASS`. The counter writes it only where three
things hold. Each run's attempt, the last that its suite's summary
names, has a boundary on which its row in `attempts.tsv`, its boundary
record, and the run's declared boundary agree: a row's runs are off
where the row's name ends `-off`, and `restart`'s own runs on its `plic`
and `rva23` machines; a declared run that its suite lacks is a finding,
though its row would set it apart, and so is a test run that no row
declares. Each counted attempt passed in its summary, in its row, and in
its judge's record, whose last line is exactly `BE_MVP_RESTART: PASS
findings=0`, and its console is its row's capture (`capture_sha256`).
And each counted attempt's image, as the build holds it, has the SHA-256
that its row names, and each `n` line's log reference is the one that
judged the attempt (its capture check's record, `result.json`), made of
that image's build. Otherwise it writes nothing. The bundle holds the
record's head to the tree, each unit line to an attempt in the bundle
that passed, and its last line to the totals' form; it does not derive
the record's lines again, nor check the SHA-256 of the judge's record
that a unit line names (the MVP README's open item 202). From the 4th
commit it also holds each `n` line to the log reference that the line
names and to the one that judged its attempt, by that attempt's
`result.json`, and copies that reference and its pin into the bundle,
under `restart-tests/references/gcc/` (item 18, below).

**At the candidate,** in the gates' `check`: `BE_MVP_RESTART_COUNTS: n=2
m=13108220 p=15 k=18 j=53 taken=36 apart=62`. In the clause's words:

- **[n] = 2**: `t-canary` on `k3-like` and on `k3-like-smepmp`, each
  boot stopped at its completion point, with its image and VS domain 1's
  as-placed ranges (the kernel Image at `0x114200000`, `0x2653a4` bytes;
  the device tree at `0x117e00000`, 4,096 bytes);
- **[m] = 13,108,220**: in each of those boots' earlier run, 6,553,600
  words in its window and 510 in its response page;
- **[p] = 15**: `restart`'s own runs on `k3-like` (GCC and Clang) and on
  `k3-like-smepmp`, 5 each: VS domain 1's runs 2 to 6;
- **[k] = 18**: `t-nogrant` 3, `t-grant-pause` 3, `t-grant-terminate` 3,
  `t-grant-enter` 2, `t-grant-restart` 2, `t-bits` 2, `t-unbound` 1,
  `r15-11` 1, and `c-stale-result` 1;
- **[j] = 53**, of which 36 taken by FID 5, by 27 takes: `restart`'s own
  three counted runs, 10 each, 9 of them taken (VS domain 0's notify of
  `0x80` to VS domain 1's run 5, in 5.2's run 6, is not taken in that
  run before its restart); and the rows' 23, 9 of them taken (the 14 not
  taken are each a restart's notice to VS domain 0, bit 63, that its run
  does not take);
- **set apart, 62 runs**: 13 of 5.3's row 16, the hostile-monitor rows
  (10 of them with a switch, and 1 boundary-off); 43 others by a switch
  (4 of them boundary-off too); and 6 boundary-off alone (`restart`'s
  own runs on `rva23` and `plic`, both toolchains; `c-store-own-off`;
  `c-store-peer-off`).

At M18-3's gates the line was `BE_MVP_RESTART_COUNTS: n=2 m=13108220
p=15 k=18 j=53 taken=36 apart=62`, and so it was in the whole check at
the tools' third working commit. At the candidate the line is the same,
and so is each unit, once each attempt's number, each judge's record's
digest, each log reference's digest (a reference names the commit that
it was made at), and the console line numbers in the record's lines are
set aside.

The gates' record holds the counts' record as
`host/records/restart-counts.txt`, with each judge's record that it
names, under `host/qemu/` and `host/qemu/restart-tests/`, each attempt's
capture check's record (`result.json`) and boundary record beside it,
and each named log reference under `host/restart-tests/references/gcc/`.
The counter binds each counted attempt to its boot ELF as the build
holds it, which a gates' record does not hold, so it cannot be run on
the record (the README's item 202). The owner session runs it again in
the gates' clone, which keeps its build, and compares its output with
the record's (item 22, below): byte for byte the same (its run at
09:51:52Z on 2026-12-13, after the gates had ended, its output written
outside the clone, which stayed clean).

From the 10th commit the ledger's check derives the record again, as the
judge's counter does, by the counter's line forms and rules, which the
tool mirrors and its self-test holds to the judge's at the tree: its
head from the rows' declaration and the list of cases as the candidate's
tree holds them (by git), and from the expectation that the gates'
record holds; its lines from `restart`'s consoles, judges' records,
boundary records, and capture checks' records, both suites'
`summary.txt` and `attempts.tsv`, `images.sha256`, and the log
references with their pins, as the gates' record holds them. Frozen with
the form are the counter's rule, `restart`'s seven own runs and the two
machines on which they boot the off copy, the judge's passing line, and
the off copy's boundary record. Before a run is counted or set apart,
its attempt's row in `attempts.tsv`, its boundary record, and its
declared boundary must agree. Each counted attempt's judge's record is
listed with its SHA-256 in the record's `MANIFEST.sha256` and ends in
exactly the passing line, its console is its row's capture, and its
image is the one that `images.sha256` lists, with the SHA-256 that its
row names; each `n` line's log reference is the one that judged the
attempt, made of the images listed beside that image. The check requires
the record to be those lines, line by line, the clause to hold its five
counts, once each and in order, and each count of the page to be its
kind's total there, written in groups of three digits where it has more
than three:
`M18 counts: PASS slots=5 record=mvp/results/20261213-m18-candidate`.

**What it does not hold.** `m`'s number of words is taken from the
fill lines that the restarting VS domain's earlier run printed on its
console, and `n`'s witness from the judge's verdict on the attempt: the
judge's record, whose last line the counter and the ledger both hold
to be exactly the judge's passing line, and which the ledger also
holds to its digest in the manifest; the counter hashes that record as
it finds it, and the check against the manifest is the ledger's alone.
No oracle record is read. The judge holds the dump at the cut point to
the first entry's values but for `stimecmp` and `sip`, which it sets
apart, and `hvip`, of which it compares only its own bits (VSSIP,
VSTIP, and VSEIP, and bits 13 to 63 but in a boundary-off copy, whose
machines have no AIA): the judge's rule for a start row's dump. `n`'s
image and its reference are held to the record's `images.sha256` and
to the attempt's capture check's record, not to a build; of the rows'
declaration the ledger's reader holds what its plan of runs needs, the
judge's loader the rest. Where git cannot run, the reader takes from
the counts' record itself which runs are apart by a switch or by 5.3's
row 16, and their switches, from its `apart` lines; the runs' order
from its lines; which counted runs are `STOP` runs from each console's
stop line; and a run's row by the log reference that the gates' record
holds for that row's name. Each run that it plans must still have an
attempt whose row in `attempts.tsv` and boundary record agree, and an
own run's declared boundary is still held, but a row's is not. The
declaration's and the list's digests are then held to their form alone,
a line that is the reader's own words in angle brackets for one that it
cannot derive passing too (no counter writes such a line), and the
window rule is not held (items 16 and 19, below; the README's items 202
and 204).

### The records

The three records of the gates, under `mvp/results/`, are the 9th
commit:

- `20261213-m18-candidate/`: the tool lock, `check`, `evaluate`, the
  U-Boot rehearsal, `kernel-repro`, `./be model-check`, and the model's
  evaluator, made by `./mvp/mvp rc-record --kind candidate` from the
  gates' clone and its logs, and checked by its own `--verify`
  (`BE_MVP_RC_RECORD: PASS verify mvp/results/20261213-m18-candidate`):
  3,325 files, 77.3 MB. Its `rc.txt` names
  `2b39617e9c9356b78dc08e6081b19872b37393a8` and its tree. It holds the
  development bundle of the gates' `check` under `host/`, the counts'
  record and the named log references among it;
- `20261213-verify-m18-candidate/`: `verify`'s record, in the form of
  the earlier candidates' (32 files), with a README;
- `20261213-cheri-check-m18-candidate/`: the CHERI check's summary, with
  the stack's root written `<stack-root>`, and a README.

The board's build gate leaves its own record in the gates' clone; it is
not committed, as in M16-4. The record tool's two privacy rules, the
ledger's privacy check, and the release's scan look in the records for a
home path or an identifier of the host: no hit (the record tool's two
rules as it wrote the gates' record; the same two rules over the
verifier's record and the CHERI check's summary, run by the owner
session, `PRIVACY-TWO: PASS files=33 findings=0`; the ledger's privacy
check at the 10th commit, `claim ledger privacy: PASS files=559`; and
the release's scan of the 9th commit, PASS).

At the 9th commit, the CHERI check runs again (2026-12-13, 09:53:24Z to
10:21:25Z), in a clean clone that holds the candidate's commit, so that
its guard takes the committed record's images and sets aside its test
rows (item 23, below): `BE_MVP_CHERI_PLAIN: PASS images=246
(be-mvp-boot-pic.img=80 be-mvp-boot-qemu.img=6 be-mvp-boot.img=82
be-mvp.bin=78) reference=98bf0834524b
records=20261213-m18-candidate:246`, with 774 images set aside, as with
the stand-in record. Beside it runs only light work, on other CPUs: the
release clone's text checks of the 9th commit, the 10th commit's making
with the ledger's checks, and the owner session's reviews, counts, and
tools' self-tests, each under a memory cap, on CPUs 24, 25, 30, and 31;
and the light steps of the sub-agents of M20's build, on CPUs of their
own.

### The soft limits

The design's 7.4 sets the limits by kind, counted from the design's
signed tip `0c445a97` as M18-3's section counts them. The responsible
human re-set the test tools' and checkers' limit for M18-4, from 14,000
to 15,000, on 2026-12-11, before any of M18-4's commits passed 14,000;
the 2nd commit, the first that passes it, at 14,135, says so in its
message (item 3, below). At the range's tip:

| Kind | Soft limit | Lines |
| --- | --- | --- |
| The monitor (`mvp/src`), with the test images' switches | 4,000 (the design's 1,500) | 3,178 |
| M-mode code | 0 | 0 |
| The generators and the policy checker | 2,400 (the design's 1,200) | 1,930 |
| The test tools and checkers: the judge, the oracle's reads, the checkers' rules, the counter of 5.5, the bundle, the claim ledger's tool, and the CHERI check's script (the rows' data counted apart, below) | 15,000 (the design's 7,000; 12,000 and 14,000 from 2026-12-09; 15,000 from 2026-12-11) | 14,359 |
| The guest: the management module's calls and doorbell handler, and the role programs | 1,400 (the design's 600) | 1,224 |
| The model: the lifecycle's modules and their gate script | 6,000 (the design's 4,000) | 5,137 |
| The litmus tests | 0 | 0 |

M18-4 changes nothing under `mvp/src`, `mvp/guest`, or `model/`, and
none of the generators, so their counts are M18-3's; the test tools'
kind gains the four tools' commits' 1,785 lines ("The commits", above).
At the 4th commit the kind is 14,359, under its 15,000. No later commit
adds to it. No kind passes its limit in force.

Counted apart, by M18-3's rule, are the lines of scenario data, pins,
fixtures, generated files, the claim ledger, and now the derived records
that M18's own commits add, and nothing that the range's base brings
from other work: 5,193 lines at M18-3's last code commit, and 5,588 at
the range's tip, those and M18-4's lines of those kinds (the row fix's
one line of `restart`'s test rows' data, the ledger's JSON and its
renderings, and the three derived records' changed lines). The
candidate's records, `sequences.txt`, `target-digests.txt`, and
`L1.litmus`, are among them: they are derived, not written.

### The review round

One round, before the candidate was cut, read-only, on `gpt-6.2-sol`,
at `max`, with its long-context tier (2026-12-12, about 07:00Z to
07:09Z). It read the tools' three commits and the words' two as they
stood, over `d3e774c5`, then his last signed commit, with a scratch
commit after them that stood in for the candidate's, holding the
verifier's records derived and the ledger's three pins on them; the
drafts of this section and of the disclosure's section 37, with a slot
for each fact of the gates; and the drafts of the commits' messages. Its
verdict was not to cut the candidate from that scratch commit as it
stood. It found 19 things, which it marked 12 blockers, 1 major, 5
minor, and 1 nit, none of them in the monitor, the lifecycle model, or a
test row. Five are in the tools:

- the log reference that a counted `n` line names was not tied to the
  one that judged its attempt: the counter checked the image digests
  that the reference declares, and the bundle and the ledger the
  reference as it then stood, never the digest of the reference that
  the attempt's capture check had recorded;
- the counter did not hold the attempt that it counted to its row's
  verdict in `attempts.tsv`, nor its console to the row's
  `capture_sha256`;
- two absent digests compared equal; an attempt whose image digest was
  the word `missing` matched an image that could not be found, for
  which the counter and the ledger put that word; and both took any
  last line of the judge's that began `BE_MVP_RESTART: PASS `;
- with all five of the clause's counts gone from the page and the rows,
  the restart form's tie found no count and stopped before it required
  the five kinds or read the record (the major);
- a run was taken for a boundary-off copy by the attempt table's word
  alone, never reconciled with the attempt's boundary record or the
  run's declared mode.

The other fourteen are in the words, in this section's draft, in the
disclosure's draft, and in the messages' drafts: sentences that said
more than their sources, or other than them, three references that
cited the source next to the one meant, a working label left
undefined, and a private locator in a message.

Each finding was checked against the tree and the drafts by the owner
session and answered once, and all 19 were taken. The five in the
tools were answered by the tools' sub-agent's fix commits, each read
line by line by the owner session: the counter's as a commit of its
own, the 1st, and the others folded into the 2nd to the 4th ("The
commits" and "The claim's counts", above). What the tools hold after
them, in the order of the five above:

- each `n` line's log reference is held to the one that judged its
  attempt, by the SHA-256 that the attempt's capture check's record
  (`result.json`) names: in the counter, in the ledger, and in the
  bundle, which already held each attempt's `result.json`;
- the counter holds each counted attempt to its row's verdict in
  `attempts.tsv`, and its console to the row's `capture_sha256`, as the
  ledger's reader already did;
- a digest is compared only where it is a SHA-256: the counter's image
  digest as the build holds it, and in the ledger the image's and the
  reference's images' as `host/images.sha256` lists them, an image that
  it does not list being a finding; and the counter and the ledger both
  require the judge's record's last line to be exactly
  `BE_MVP_RESTART: PASS findings=0`;
- the restart form requires the clause's five counts, once each and in
  order, where the M15 and M16 forms still pass a clause with no count;
- before a run is counted or set apart, the counter and the ledger
  require its attempt's row in `attempts.tsv`, its boundary record, and
  its declared boundary to agree, a declared run that its suite lacks
  being a finding; without git the ledger holds an own run's declared
  boundary, not a row's.

The counter's self-test gains 16 cases (523 become 539), and its case of
a run attempted again is widened: an own run's `MARGIN` attempt, whose
console holds its units twice, then a passing attempt that the summary
names, from which alone the units are counted. The ledger's restart
cases go from 105 to 120 (its `candidate_mutations` from 275 to 290),
with a case of a clause whose counts are all gone in each further set
(its `candidate_variants` from 39 to 42), and the bundle's self-test
from 281 cases to 282. The words' findings are answered by the 5th and
the 6th commits; this section's in its text; the disclosure's and the
messages' by the owner session. The checks begun before the round, at
the labels that it read, are superseded, since the fixes change those
labels' trees, and no record rests on them: the 4th's whole check of
record, at the commit as it stood, passed (05:10:10Z to 06:56:26Z); the
2nd's, begun at 06:57:06Z, was stopped at 07:12:36Z; the 5th's, begun at
06:15:20Z, ran on for information and passed at 08:04:23Z; the gates'
rehearsal, then waiting, was stopped at 07:12Z, and none ran after the
round (item 28, below); and the release clone's text checks of the 2nd
to the 6th, each of which passed, ran from 06:15:54Z to 07:15:08Z.
Nothing was sent back to the reviewer. The candidate was cut after the
fixes, and the gates' facts were filled from the gates' own logs after
the round.

### What this result does not show

- Nothing ran on a board: no `restart` image has run outside the
  emulator, and the board's build gate runs nothing on the board. The
  board's clock, its PMP count, a restart's timing there, and what it
  keeps of a guest interrupt file's state are not shown (the design's
  5.4).
- What no run under the pinned emulator can show (the design's 5.4;
  M18-3's section): that the orders of 4.2 are needed, the `fence.i`,
  the `hfence.vvma`, the `hfence.gvma` and `sfence.vma` of steps 9 and
  11, and the store-conditional. A run shows the state at the cut
  point, never a missing fence: the orders rest on the image checker's
  rules and on reading.
- `scontext` and `hcontext`: `scontext` reads absent on every machine
  row, and `hcontext` is absent by the pinned emulator's source alone;
  on the board, neither is established (the design's 5.4).
- Hostile code within its own hart: a hart that can fake its own
  restart can keep anything of its own state, and nothing is promised
  of it (the limit's sentences on HS-mode code).
- What a restart keeps by design (M18-N03): the FP and vector state,
  which the guest cannot reach at an entry, and `hstateen0`, which no
  code of `restart`'s images writes (the design's 4.2); a peer's bits
  that an earlier run set, and a page that a peer wrote for it (its
  4.9). What a peer is told of a restart, and what it can observe of
  one without a binding, are M18-N08 to M18-N10 (the design's 4.9).
- A restart is not measured: the log and its registers are those of the
  launch.
- The restarts' paths were measured under the emulator alone, on one
  workstation; the margin holds in the checks only with the retry, and
  not always with it on a loaded host: two checks of record failed by
  it, the 1st commit's and the 2nd's, each beside another check of
  record ("Three checks of record failed", above; the MVP README's open
  item 200). A path's time on a board is not known. In the gates'
  `check`, 2 restart attempts breached the margin, each row passing at a
  later attempt (`gcc/c-grant-all` 1, passing at attempt 2;
  `gcc/t-stale-notify` 1, passing at attempt 2).
- The lifecycle model's 44 theorems are statements about the abstract
  model alone, not about the monitor's code or a compiled image; its
  obligation on requests is stated for two VS domains. No row of the
  ledger names a proof as its method, by choice (item 9, below).
- Stage 1 is not asserted of `restart`'s images (the design's 4.12, and
  the limit's last sentence, M18-N14), and no record of the verifier
  applies to them (the design's 6.4): `verify` at the candidate reads
  the plain monitors and the two leaves of M8's pilot. Of the leaves'
  bound inputs, M18-3 changed two, `mvp/src/mvp-sbi.c` and
  `mvp/src/mvp.h`, each by lines under `BE_MVP_RESTART`; the target
  digests derived at the candidate cover them as they now are, and with
  that define undefined their tokens are the base's (the design's 6.3,
  condition 2; M18-3's section).
- The counts count only the units that 5.5 names, in the counted runs:
  every run that the counts' record puts apart is left out (5.3's row
  16, the boundary-off copies, and every row with a test switch but
  `STOP`). A take of a notification is credited in the console's order,
  and one take may credit several notifications of one bit, each
  counted once. A notification counted taken is one whose bit the
  console shows returned by a take after its line, not one shown taken,
  since the console cannot show a second delivery of a bit between a
  take and its line; M18-3's reading 5 adds that no row delivers one
  bit twice to one run before its restart, which is untrue of
  `restart`'s own runs (item 8, below). That a notice was made pending
  only at the receiver that the sealed configuration binds is held by
  neither the counter nor any reader of its record, and the ledger's
  check holds the record as item 16 says (items 8 and 16, below).
- `restart`'s test rows run GCC's images alone
  (`restart-test/gcc/NAME`), on the machine rows that each row names.

### What M18 leaves to later plans

From the design's 4.16 and 4.18, and three more; none is decided here.

- **The plan's section 1 list:** U3 proper (creating a VS domain,
  assigning a region, creating a channel, or revoking a grant while the
  system runs; a delegation envelope that is not empty; relabeling; a
  policy update); a hart started, stopped, or suspended after the
  barrier; a profile changed within a boot; M-mode code, or any change
  of the firmware; the restart or the resume of a VS domain that owns a
  unit, and the M15 plan's Q8; a change of mappings that a request
  chooses; a measured restart; the restart of a VS domain that holds a
  secret page.
- **A restart on a guest's failure** (the design's Q6): a system reset
  with reason failure, and a fault, end the boot as today; a panic
  under `panic=-1` asks for a restart, as a clean reboot does (4.4).
- **The restart of a unit's owner** (Q12), and a restart in a
  configuration that declares M16's changes (Q11): each in a plan of
  its own.
- **Doorbells (b) and (c):** a guest interrupt file's identity, and a
  local interrupt 13 to 63; each needs a plan of its own.
- **The M16 design's 4.20,** the rest of it, as the M18 plan's section
  12 lists it; M18 takes only "the restart of a VS domain".
- **The board.** Nothing of M18 runs there.
- **The CHERI platform line** (4.18): the restart and the notification
  stay off in the CHERI variant, whose monitor's `check` builds no
  `restart` image.
- **A fix range for `anchor` and `io-service`,** whose images keep the
  latent defect of the accepted pause and terminate path, if the
  responsible human decides that they take the park (the MVP README's
  item 191; item 2, below).
- **What follows M18** (the MVP plan's Plan revision S3-F, its Q69):
  MVP 2.0 is declared once M18's result is accepted and M12 has ended
  with its last record, by his sign-off of the release commit and his
  signed tag.
- **The MVP README's open items that M18's ranges added and that stay
  open:** 190 to 193, and 195 to 206.

### Departures and readings for review

The result's sign-off decides each item marked so, and accepts the
others or sends them back. It accepts M18's result as this section
gives it, with the claim's page and the ledger's fifth set as they
stand at the 10th commit: the design left the claim's words to the
result (its section 8, item 10), and C-05's and C-07's (its section 8,
item 8). Items 4 to 33 are the owner session's decisions of 2026-12-11
and 2026-12-12, item 33's change one that he signed on its own; items 6,
7, and 10 rest on M18-3's readings of 5.5, which his sign-off of M18-3's
range accepted; item 3 is the responsible human's own; items 1, 2, and
26 go to him with the result.

#### The sign-off

1. **For him, with the result. His sign-off before any other push to
   the public `main`.** The set and the page name the candidate by its
   tree, which a sign-off keeps only on the `main` over which the range
   was cut; the verifier's records name
   `28cada462b4dcda1005dd5822298bb4efbfaf7a1`, his last signed commit,
   which is the range's base. So his command carries a guard on `main`;
   a moved `main` would mean a new candidate and the gates again.
2. **For him, with the result. The MVP README's item 191:** the latent
   defect of the accepted pause and terminate path in `anchor`'s and
   `io-service`'s images, and whether they take the park that
   `restart`'s images have; a fix range for them comes after M18's
   result, as a decision of his.
3. **His decision, recorded. The test tools' and checkers' soft limit
   is 15,000** (his `harness: 15000`, 2026-12-11; 14,000 before). The
   2nd commit passes 14,000, at 14,135, and its message says so; the
   4th ends the kind at 14,359. Not a reading.
4. **For his decision. No result page.** The result is given in this
   section, as M16-4's was in its evidence record; the plan says "M18's
   result is accepted, by the sign-off of its range", and names no
   result page.
5. **For his decision. `mvp/docs/claim.md`'s sentence on dynamic
   operation, and the release's rows C-05 and C-07, stand as they are.**
   The sentence: "nothing is claimed about migration, overcommit, or
   dynamic multicore operation". C-05's "no hart writes hgatp again"
   and C-07's non-claim "a paused domain does not resume." are of MVP
   1.0's images, and stay true of each of them; the design's section 8,
   item 8, left them to the result. M18's claim is on a page of its
   own, as M16-4's was.

#### The claim and the ledger

6. **"In the `restart` scenario"** counts the rows on `restart`'s seven
   test scenarios too (M18-3's reading 1). At M18-3's gates they moved
   `[k]` from 6, on `restart`'s own configuration alone, to 18, and
   `[j]` from 52 to 53; at the candidate's gates, `[k]` 6 and `[j]` 52
   on `restart`'s own configuration. C01's and C03's notes say so.
7. **`[k]`'s "outside its grant"** counts the refusals by a binding:
   `SBI_ERR_DENIED` for a bit that the binding does not name, or for no
   binding (M18-3's reading 4). At M18-3's gates there were three of
   them, `t-bits` 2 and `t-unbound` 1; at the candidate's, three of
   them, `t-bits` 2 and `t-unbound` 1. C03's note says so.
8. **`[j]`'s witness, and M18-3's reading 5.** The reading's last
   clause, "no row delivers one bit twice to one run before its
   restart", is untrue of the records, M18-3's as this one's: VS domain
   0 is never restarted, and each restart of VS domain 1 sends it the
   restart's bit. In `restart`'s own run `clang/restart-k3-like`, VS
   domain 1's runs 2, 3, and 4 each sent VS domain 0's run 1 a notice of
   bit 63, and all three are counted taken by one take of that run; so
   in `gcc/restart-k3-like`. What carries is the reading's own caveat: a
   notification counted taken is one whose bit the console shows
   returned by a take after its line, not one shown taken, since the
   console cannot show a second delivery of a bit between a take and its
   line; the taken counts are not claimed free of it. `[j]` does not
   rest on a take: each counted notification rests on hart 0's line, its
   audit line of the notify or its line of the notice, printed only
   after the receiver's hart reported its bits pending, and held by the
   judge to the run's expectation; the taken count is evidence beside
   it, not a count of the clause. M18-3's accepted section is not
   edited: this item says what is untrue in it. In the counts' record of
   a whole check before the review round, 36 of the 53 were taken, by 27
   takes; at the candidate, 17 not taken, and 36 taken by 27 takes. No
   counted unit has a read of the pending words by a witness outside the
   monitor, and that a notice was made pending "only at the receiver
   that the sealed configuration binds" is held by neither the counter
   nor any reader of its record. The limit's M18-N11 and M18-N12 say
   that the word that FID 5 returns is the evidence of a notification.
   The clause's words stand; C04's notes say so.
9. **No row names a proof as its method, by choice.** The ledger tool
   admits the method "proof about the abstract model" from M16's set on
   (the M16 design's 4.18), and its self-test's made-up set uses it
   (item 24, below); M18's rows do not: the clause speaks of tested
   runs, and the lifecycle model's proofs are evidence named in this
   record, of the abstract model, not proofs of the compiled monitor.
10. **The controls among the counted runs are counted,** as 5.5's rule
    and the counter's have it (M18-3's reading 1: "a control's refused
    request is a tested refusal"). The claim's page says so, in its
    section "Where the evidence is".
11. **Every count is written in groups of three digits where it has
    more than three,** as M18-3's `[m]` was, `13,108,220`, and the
    ledger's check compares it as digits with its kind's total in the
    counts' record. The page's opening says so, and the ledger tool's
    restart form holds it.
12. **The design's "beside the accepted limit".** The page's limit
    blockquote holds the fourteen sentences alone, as the ledger's
    check requires: the page's limit is the non-claim rows' sentences,
    joined. The page's opening says that the design's list is one
    blockquote there, the same sentences in the same order, read beside
    MVP 1.0's required limit, the earlier candidates' pages and limits
    standing as they are.
13. **M18-N12 stands as the design has it:** "The word that FID 5
    returns is.", the sentence after M18-N11's "A doorbell interrupt is
    no evidence of a notification: a guest can raise its own." Alone in
    the rendering it reads oddly; its note says "(the evidence of a
    notification)".

#### The tools

14. **For his decision. The judge's counter changes in M18-4**
    (`mvp/tests/check-restart.py counts`, the 1st commit): it holds
    each counted attempt to its row's verdict in `attempts.tsv`, its
    capture, the judge's exact passing line, its image, and the log
    reference that judged it, and each run, counted or set apart, to
    its boundary record and its declared boundary. The design's 6.1
    lists the file as the tests' judge, which M18-3 wrote, and its
    7.1's row for M18-4 names no tool's change. The review round found
    that the counter held neither the attempt that it counted to its
    row's verdict in `attempts.tsv`, nor its console to the row's
    `capture_sha256`; that it held a counted `n`'s log reference by the
    reference's own image digests, not to the reference that judged the
    attempt; that, for an absent boot image, a field that is no digest
    could compare equal; that it took any last line of the judge's that
    began `BE_MVP_RESTART: PASS ` for the judge's passing footer; and
    that it took a run's boundary from the attempt table's word alone
    ("The review round", above). The 1st commit changes the counter
    alone, its code and its self-test, and none of the judge's parts
    that make the rows' trees, headers, and expectations: the
    self-test gains 16 cases (523 become 539), its case of a run
    attempted again is widened, and each of the 13 rules that the fix
    adds, removed in a copy, fails a case named for it. The record that
    the counter writes keeps its form: on the kept build of a whole
    check before the round, the fixed counter writes the same 160
    lines, byte for byte. Where it binds no image, in its own self-test
    and on a stand-in record, it still writes `elf_sha256=missing` for
    an absent ELF and compares nothing; `counts` always binds. The 1st
    commit's message says so.
15. **For his decision. The ledger tool gains a fourth form of a set's
    counts,** the restart form, from M18's set on
    (`mvp/tools/claim-ledger.py`). No line of the design names the
    tool, and its 6.1 lists no tool change for M18-4. M16-4's tie was
    the same departure (its reading 6). The 2nd commit's message says
    so.
16. **For his decision. The tie derives the counts' record again,**
    from the candidate's tree and the gates' record, by the judge's
    counter's forms and rules, which the tool mirrors, holds the record
    line for line, and requires the clause's five counts, once each and
    in order. The owner session's first plan of the tie held each unit
    line to the gates' record without deriving the record again; the
    tie meets it and holds more, the lines' order among it. What it does
    not hold is in "The claim's counts", above; the guide's section on
    the claim's counts says what the check derives, and the MVP
    README's items 202 and 204 what it does not hold.
17. **For his decision. The CHERI check's script sets aside
    `gcc/restart-tests/NAME/`** (`mvp/tools/cheri-check.sh`), where a
    committed gates' record lists `restart`'s test images, which the
    CHERI variant does not build; the design's 6.1 does not list the
    file. The 3rd commit's message says so.
18. **For his decision. The evidence bundle holds the log references
    that the counted `n` lines name,** each the one that judged its
    attempt, with their pins, under `restart-tests/references/gcc/`
    (`mvp/tools/evidence.py`), so that a gates' record holds them; the
    design's 6.1 does not list it. The 4th commit's message says so,
    and the guide says what the bundle holds, in its table of the
    bundle and in its section on the claim's counts.
19. **The ledger's reader holds the rows' declaration less strictly
    than the judge's loader.** It takes `tests.json` by strict JSON,
    each row named once, with lists of names for its switches, its
    machines, and its cases, its machines the form's; the judge's
    loader holds the declaration's whole form. With git, the reader
    holds the record's head's SHA-256 of the declaration and of the
    list of cases to the candidate's tree, and the candidate's own
    build loads the declaration through the judge's loader
    (`check-restart.py rows`). Where git cannot run, the reader takes
    from the counts' record alone what "The claim's counts", above,
    lists; each run that it plans must still have an attempt whose row
    in `attempts.tsv` and boundary record agree, but a row's declared
    boundary is not held. M16's reader has a limit of the same kind, not
    the same one: without git, it holds the tree's two digests to their
    form alone, and takes its failure and paired lines from its record,
    each held to its own run's attempt; and either reader then passes a
    line that is its own words in angle brackets for one that it cannot
    derive, which no counter writes. The MVP README's item 204 lists
    what the reader does not hold where git cannot run.
20. **M16's reader of a counts' record follows a linked directory out
    of the gates' record.** The restart reader reads a file only where
    it is a regular file, its own name is not a link, and its resolved
    path lies inside the gates' record's resolved root, the boundary
    records and the capture checks' records among them: a file reached
    through a linked directory is read where its resolved path lies
    inside the record, and refused where it lies outside. M16's reader
    holds the first two alone, so that a linked directory leads it out.
    It is not changed, so that the check of M16's set does not change,
    and no gates' record in `mvp/results/` holds a link. The MVP
    README's item 203 says so.

#### The candidate and its records

21. **For his decision. The candidate's records move three pins of the
    ledger,** C-54, C-56, and M16-C06, where the design's 7.2, point 3,
    names C-54 and C-56: M16-C06 pins the litmus record too, for the
    M16 candidate's set. The candidate's commit message says so.
22. **The counter and the gates' record.** The counter cannot run on a
    gates' record (the MVP README's item 202): the owner session runs
    it again in the kept gates' clone, and compares ("The claim's
    counts", above).
23. **The CHERI check's guard and a committed record.** At the 9th
    commit, in a clone that holds the candidate's commit, it runs with
    the gates' record committed, so that its guard sets aside the test
    rows' images of `remap`, the device path, and `restart`, and
    compares the other plain images, each with the reference build's
    ("The records", above). A clone of the public line holds the
    candidate under another ID after the sign-off, and there the guard
    compares no record (the MVP README's item 134).

#### The tools' departures and readings

24. **The tools' departures and readings, accepted with the tools.** The
    tools' design's estimate, its top 1,260 lines, is passed ("The
    commits", above). The ledger's reader holds more than the judge's
    counter: the held files' guards (item 20); each counted attempt's
    judge's record as the record's `MANIFEST.sha256` lists it; each
    counted attempt's image as `host/images.sha256` lists it, where the
    counter holds it to the build's file; the log reference's pin; and
    `restart`'s seven own runs, with the two machines on which they boot
    the off copy, frozen with the form, where the counter takes its own
    runs from its suite's summary. The stand-in gates' record of the
    tools' check named the tree of their last working commit, where
    their design had a scratch commit's. The reader reads the
    expectation before the record's digests, so another form's gates'
    record is refused for its missing expectation. The self-test's
    made-up set, `M99 candidate`, is in the restart form, and its row 3
    holds a proof, as the tools' design has it; M18's own rows hold none
    (item 9). It comes with the 3rd commit, is built only where the
    ledger has no set from M18's on, and makes the self-test about a
    quarter longer: on the four efficiency cores where the review
    round's fixes were checked, all four at once, the self-test took 400
    and 404 s at the working commits of the 1st and the 2nd, before it,
    and 493 s at those of the 3rd and the 4th, and 511 s in the state
    that names a candidate tree and cites a whole check's gates' record.
    Those cores take about 1.6 to 1.7 times as long as two performance
    cores' threads; measured alone there, back to back, the fixes add
    about 1 per cent to the self-test. A copy of the tree without its
    `.git`, inside another repository's work tree, is checked against
    that repository, and fails closed. The CHERI check's summary line is
    reworded; no tool reads it. The bundle bundles only the references
    that an `n` line names (`t-canary.json` and its pin alone, at this
    declaration); its rewrite of a reference replaces substrings, and
    refuses a reference that it would change; and three of its new
    rules, if removed, make the tool raise rather than refuse: they stay
    refusals, each naming its remedy. Asked beyond the design, and done
    with the 4th commit's tools: the reader on a stand-in gates' record
    over a real whole check's bundle, 160 lines of 160, with git and
    without; the privacy rules over each of its 3,229 files, as bundled
    and as `rc-record.py`'s rewrite writes it, no hit; and the
    self-test's seconds. The review round's fixes bring these readings:
    a declared run that its suite lacks is a finding in the counter and
    in the ledger, though its row would set it apart, and a boundary-off
    copy that is present and agrees stays apart; without git the ledger
    does not hold a row's declared boundary, which it cannot read then,
    while an own run's, the form's, it holds; the reader reads the
    record's files as the record holds them, inside it and not through a
    link, and holds only the judges' records to `MANIFEST.sha256`, whose
    digest the set's rows cite and to which `rc-record.py --verify`
    holds every file; the clause's counts are required by the restart
    form alone, the M15 and M16 forms still passing a clause with no
    count; the judge writes its passing line only with no finding, so
    that the exact line is its footer, and the ledger's self-test holds
    its copy to the judge's; and the whole check of a first build of the
    fixes was stopped before any QEMU run ("The checks at each commit",
    above).

#### The landing

25. **The working commits as landed.** The counter's fix is the 1st
    commit, a commit of its own. The tools' three working commits land
    as the 2nd to the 4th, each with the review round's fixes to it
    folded in. The words' four working commits were made over the tools'
    third, and land as two, with the review round's fixes to them: the
    5th, and the 6th, the three under `planning/` folded into one (each
    changes one planning page, and they land together). The 7th is the
    owner session's. Each commit has the public identity and the owner
    session's message. The 1st to the 4th were built over `28cada46`
    from the tools' working commits with their fixes, which were made
    over `09ff2432`: each differs from its working commit as `28cada46`
    differs from `09ff2432`, and in nothing else, so that its files
    under `mvp/tests/` and `mvp/tools/` are the working commit's, byte
    for byte. The 5th holds every change of the words lane's commits
    outside `planning/`, and the 6th every change under `planning/`; the
    6th's tree is the words lane's last commit's, byte for byte.
26. **For him, with the result. The checks.** Each of the first five
    commits gets a whole check of record of its own on the workstation,
    at its tree after the review round's fixes and over the row fix
    ("The checks at each commit", above). The checks of record begun
    before the round, at the labels that it read, are superseded, and no
    record rests on them ("The review round", above), nor on the second
    host's whole checks, which are development checks. Three checks of
    record failed ("Three checks of record failed", above). The 1st
    commit's failed by the restart margin alone, beside the 4th's, on
    CPUs that held one of the host's two most thermally throttled cores;
    the owner session read that failure as the host's, not the commit's,
    since the 1st commit changes no byte of any image (the MVP README's
    open item 200), and had the check run again on CPUs that held
    neither core. The 2nd's failed by the margin too, beside the 1st's
    run again, on CPUs that held neither core. By the responsible
    human's decision of 2026-12-09 (M18-3's section, its item 66), a
    check of record in which a run's every attempt is over the margin is
    a stop for him: these two go to him with the result, and his
    sign-off of the range decides them. The third, the 1st commit's run
    again, failed by one row's finding, not by the margin, and the row
    fix, which he signed, ends its cause, a race in that row's own
    script ("The row fix, signed apart", above). M18-3's landing checked
    its two commits whose first checks failed by the margin again alone,
    with no other check running, and another failure a stop for the
    responsible human (M18-3's section, its decision 7). The owner
    session ran the 1st's again first, as decision 7 did, but beside
    another check of record on other CPUs, not alone; after the 2nd's
    failure it decided, at 13:13Z, as decision 7 did, that every check
    of record that remained would run alone, and every check of record
    after 13:13Z ran alone, with nothing beside it. The failed checks'
    clones and records are kept, and no record rests on them. What runs
    beside the gates at the candidate, and beside `verify`, is under
    "The gates", above.
27. **The 5th commit gets a whole check of its own; the 6th and the 7th
    get the release clone's text checks alone.** None of the three
    changes code ("The checks at each commit", above). `./mvp/mvp check`
    reads the 5th's words under `mvp/` and the ledger's set, so the 5th
    gets a whole check of record of its own, as M16-4's 5th did, beside
    the release clone's text checks; its first, at the label that the
    review round read, passed (06:15:20Z to 08:04:23Z), and was
    superseded like the others ("The review round", above). The 6th and
    the 7th get the text checks alone, and no whole check of their own:
    the design's 7.3 asks for whole checks at the candidate's gates and
    at the result's tree, and those hold the two commits' trees: the
    gates' `check` holds the 7th's tree with the verifier's records, and
    the whole check at the 11th commit's tree holds the 7th's with the
    result's words.
28. **No separate rehearsal of the gates.** M16-4 ran its gates but
    `verify` at a scratch commit of its range's content before its
    candidate was cut, and tried its records step and its set's second
    state on that rehearsal's record. Here the gates of record run at
    the candidate itself, and nothing is tried apart. The gates were to
    stop before `verify`, so that the records step and the set's second
    state were tried on their record; their driver was started without
    that stop, and ran straight through, so `verify` began at 04:10:48Z
    on 2026-12-13, as the CHERI check ended ("The rehearsals" and "The
    gates", above). No trial is made while `verify` runs: one in the
    gates' clone would change the clone's tree, which the driver reads
    when `verify` ends. After `ALL GATES DONE` the records step runs
    once, as the real one, and the set's second state is checked by the
    ledger's check at the 10th commit and by the whole check at the 11th
    commit's tree.
29. **Open items of the MVP README.** The 5th commit adds items 202 (the
    counts' record has no `PASS` line, and its counter cannot run on a
    gates' record), 203 (M16's reader of the counts' record follows a
    linked directory out of the gates' record; the restart reader
    refuses it), 204 (what the ledger's check does not hold of
    `restart`'s counts' record), 205 (the ledger's rendered words on
    `restart`'s counts say less than the claim's page), and 206 (a
    notice to a VS domain that ends first is lost; the wait in
    `r15-10-restarting`'s list is not a synchronization, and the
    stronger form, a take call and then `D` with bit 63, as in
    `t-notify-restarting`, is a later change of the rows), and rewords
    item 194, which the 10th commit closes. Items 202 to 206 stay open
    after the result.
30. **This record's opening paragraph,** which says that it holds the
    evidence of M18's build, M18-3, is brought to M18-4 in the 11th
    commit; no other line of M18-3's section changes.
31. **M19's lines** in the glossary, the roadmap, and the planning index
    are brought to its result's acceptance on 2026-12-12 (`d3e774c5`) in
    the 6th commit, where they still said that the result waited for
    his decision.
32. **For his decision. The page and the set land before the
    candidate,** in the 5th commit, each count its letter and no tree
    named; the candidate's commit holds only the verifier's records
    derived there and the ledger's pins that they move. The plan's
    section 9 says "Before the result, nothing. The claim's text does
    not change." The page is in the same range as the result, and
    nothing of it reaches the public line before his sign-off of the
    whole range: read so, as M16-4's item 3 was.
33. **The row fix was signed apart, before the range.** The fix is one
    commit, outside the range, that the responsible human signed on its
    own (`28cada46`), so that the records' target holds it. The range's
    trees each hold it, and the candidate's derivation names it.
