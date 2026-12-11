<!-- SPDX-License-Identifier: GPL-3.0-only -->
<!-- Copyright (C) 2026 James Morris <jmorris@namei.org> -->

# MVP M18 evidence record

This record holds the evidence of M18's build, M18-3, made under the
accepted [M18 plan](mvp-m18-plan.md) (accepted 2026-12-06, `bbafea38`
on `main`),
[Revision 7 of the security model](security-model-v1.md#revision-7-2026-12-07-restart-resume-and-notifications-under-static-management)
(accepted 2026-12-07, `688121de`), and [design](mvp-m18-design.md)
(accepted 2026-12-07, `0c445a97`). It grows with the work: one section
for each range of commits that comes to the responsible human; M18-4,
the words and the gates, adds its own. It records what was run, when,
on which content, and what it printed; it makes no claim beyond those
lines. Every run of record here is under emulation, on the workstation
`l1` (an Intel i9-14900K, 24 cores and 32 threads, 62 GB, Fedora 44).
Development checks, on the workstation and on a second host, are told
as such, and no record rests on them. Nothing here ran on a board.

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
