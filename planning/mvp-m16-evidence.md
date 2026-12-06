<!-- SPDX-License-Identifier: GPL-3.0-only -->
<!-- Copyright (C) 2026 James Morris <jmorris@namei.org> -->

# MVP M16 evidence record

This record holds the evidence of M16's build, M16-3, made under the
accepted [M16 plan](mvp-m16-plan.md) (accepted 2026-12-01, `dd7eb991` on
`main`),
[Revision 6 of the security model](security-model-v1.md#revision-6-2026-12-04-mappings-that-change-among-declared-states)
(accepted 2026-12-04, `f4b93ba0`), and [design](mvp-m16-design.md)
(accepted 2026-12-04, `d7531c0b`). It grows with the build: one section
for each range of commits that comes to the responsible human. It
records what was run, when, on which content, and what it printed; it
makes no claim beyond those lines. Every run of record here is under
emulation, on the workstation `l1` (an Intel i9-14900K, 24 cores and 32
threads, 62 GB, Fedora 44). Development checks, on the workstation and
on a second host, are told as such, and no record rests on them. Nothing
here ran on a board.

## M16-3a to M16-3c, with the first parts of M16-3d and M16-3e: the first range

### Outcome first

Each package's exit (the design's 7.1), and what of it this range
holds at its last code commit:

- **M16-3a, the scenario and its tools.** Exit: "The records generated
  and checked; each declaration of 5.3's list refused; every accepted
  scenario's outputs byte for byte". The range holds `remap`'s scenario
  file (schema v5) and its policy, which is te-poc's byte for byte; the
  policy checker's v5 report and its identity's keys; the generator's
  checks of the states and the changes, and its v5 records (the
  header's states part and the expectation, `be-mvp-expect-v5`); the
  partition tool's states extents and its check's rules for them; and
  `remap`'s two guest device trees. From the 7th commit, `check`
  generates `remap`'s records, runs its two build-time negatives, and
  generates and checks its descriptor.
  - The generator's self-test of a v5 scenario has a case for each
    declaration that 5.3 has the generator refuse: a state outside the
    union; a right of the union that no state gives; a change from a
    state that is not the one in force; a change in which a VS domain
    both loses and gains; two changes closer than the bound; a fifth
    state; a ninth change; an extent that is too small, off its
    alignment, or over another extent or an object.
  - `remap`'s two negatives each declare the one analysis that fails:
    two writers of the union's page, A8; a private frame that both VS
    domains map, A3.
  - The partition tool's self-test refuses a profile of eleven entries,
    and the partition checker's an extent in another hart's profile, or
    writable.
  - What the runs show: from the 7th commit, where `remap` joins
    `check`, each whole check generates and checks `remap`'s records
    (`BE_MVP_SCENARIO: PASS name=remap harts=0,1,2 images=1` and
    `BE_MVP_POLICY: PASS scenario=remap grants=6 flows=1 checks=8`),
    fails its two negatives as each declares (`two-writers fails=A8`,
    `private-shared fails=A3`; 28 negatives in all), generates its
    descriptor (`BE_MVP_PARTITION_GEN: PASS scenario=remap images=1
    max_entries=8`), and passes the generator's, the policy checker's,
    the partition tool's, and the partition checker's self-tests; the
    partition checker's own check of the descriptor
    (`BE_MVP_PARTITION_CHECK: PASS image=remap`, with `profiles=8,8,8`)
    runs from the 14th commit, where the monitors are built. So at the
    7th commit and at the 8th, the last of M16-3a, with the review's
    fixes. Every output of an accepted scenario is byte for byte the
    same from the 1st commit's whole check to the 8th's ("The outputs
    compared", below).
- **M16-3b, the guest.** Exit: "The plain guest builds twice alike; the
  CHERI guest byte for byte; the guest's pins and the kernel's
  reproducibility record derived again". The 1st commit adds the role
  program to the plain guest's init, and derives the guest's pins again:
  the init's pin moves (33,928 bytes; 31,016 before), and so does the
  Image's digest; the Image's size (2,495,396 bytes, `image_size`
  0x296ca0) and every other pin do not. The argument rule's host test
  has 248 cases (204 before). The CHERI guest's three source files and
  its pins do not change. What the runs show: the guest's pin check
  passes in the whole check at the 1st commit, and at each later one
  (`BE_MVP_GUEST_PINS: PASS files=26 image_bytes=2495396 ... init_bytes=33928`
  through the 5th commit, and `files=28` from the 6th, which pins
  `remap`'s two device trees; no other field of the line changes); at
  the 23rd commit `kernel-repro` passes (28 outputs identical: the plain
  guest built twice alike, its outputs equal to their pins), and so does
  the CHERI check, which builds the CHERI guest from its unchanged
  sources and pins (its 234 plain images equal to a reference build's of
  the same commit).
- **M16-3c, the monitor.** Exit: "`remap` runs its three changes to its
  end under QEMU, with the boundary on, on both machine rows; the report
  lists each reader with the copy that covers it". The range holds:
  - the protocol's header, `mvp/src/mvp-remap.h`, and its host test (84
    scenarios and 1,871 assertions, GCC's output equal to Clang's, as
    `mvp/Makefile` pins them);
  - hart 0's part and the VS-domain harts' part of the protocol,
    compiled only with `BE_MVP_REMAP`;
  - the image checker's rules for `remap`'s monitors, with their
    mutations, and the capture checker's and the log module's rules for
    `remap`'s runs;
  - from the 14th commit, `remap`'s monitors for both toolchains, their
    image check, and three QEMU rows (`k3-like` with GCC and with Clang,
    `k3-like-smepmp` with GCC), each under the boundary, judged by the
    capture checker, the boundary's checker, and `remap`'s judge;
  - the list of readers, under "The readers of a VS domain's mappings",
    below.

  The image checker has no rule yet for a control's form of the install
  (the last of the image checker's refusals in 5.3), which only test
  images hold. What the runs show: in each whole check from the 14th
  commit on (the 14th to the 17th, the 21st, the 22nd, and the 23rd's
  among the gates), `remap`'s image check passes for both toolchains,
  and its three rows each pass at the first attempt, judged by the
  capture checker, the boundary's checker, and the judge. In the check
  at the 23rd commit, whose runs' records were read, each row's console
  has the five requests of the three changes and their five records;
  the boundary's checker finds harts 0 to 2
  confined and harts 3 to 7 never started (`pmp_mode=plain` on
  `k3-like`, `pmp_mode=smepmp` on `k3-like-smepmp`); and the judge's
  verdict is `BE_MVP_REMAP: PASS found=- declared=-`.
- **M16-3d, the tests: in part.** Exit: "Each test passes; each control
  that can fail fails; each that cannot is run and recorded as such":
  not in this range. The range holds the 27 test switches, compiled
  into `remap`'s test images alone; the judge, `tests/check-remap.py`,
  with its self-test; the oracle's read of each hart's `hgatp` and of
  the protocol's words; and the rows' declaration,
  `mvp/scenarios/remap/tests.json` (39 rows: 14 tests, 18 controls, four
  hostile-monitor rows, and three boundary-off copies of those), with
  the judge's strict reader of it. No test image is built and no test
  row runs; no hostile-monitor image of `remap` is generated; and the
  counter of 4.18 is not written.
- **M16-3e, the model and the litmus tests: in part.** Exit: "The proofs
  close with no axiom and no admitted goal; M1 to M5 are each `Never` on
  the compiled sequences of GCC's and Clang's `remap` monitors, and each
  control of 4.14's table is `Sometimes`". The range holds the
  protocol's model, nine modules beside the accepted ones (163
  statements: 36 theorems and 127 lemmas), with its gate, which
  `./be model-check` runs; and the litmus tool's change for M1 to M5,
  with `remap`'s monitors as a second set of sequences. M1 to M5, their
  twelve controls, and `remap`'s excerpts are not in the tree (reading
  49, below). The protocol's gate passes in `./be model-check` at each
  commit from the 18th on:
  `modules=5 statements=33 lemmas=24 theorems=9 assumptions_closed=9 constants_checked=33`
  at the 18th,
  `modules=7 statements=121 lemmas=104 theorems=17 assumptions_closed=17 constants_checked=121`
  at the 19th, and
  `modules=9 statements=163 lemmas=127 theorems=36 assumptions_closed=36 constants_checked=163`
  from the 20th to the 23rd.
- **M16-3f, the re-proof and the gates,** is not begun as a package.
  The points of 7.2 that fall inside this range are told under "The
  re-proof points".

### The commits

The range is 24 commits over `61102bdb`, the public `main` of
2026-12-05: 22 that change code, the words, and this record. The 22
are M16-3b's one; M16-3c's five, its header first; M16-3a's five;
M16-3d's four (the switches, the judge, and two later commits of the
judge's); M16-3e's four; and the fixes of the range's two review
rounds, in three commits. The order differs from the packages'
letters, so that each commit builds and each fix is made once:

- The guest's roles come first: the scenario's guest arguments (the
  3rd commit), its expected lines (the 4th), and its device trees (the
  6th) are the roles'.
- The protocol's header comes before the scenario's tools, which read
  its limits, its bound, and its places by name.
- The reviews' fixes land right after the package that each corrects:
  the tools' in the 8th commit; the judge's, the rows', the harness's,
  and the switches' guards' in the 17th, which holds both rounds'
  fixes in the judge; and the litmus tool's and `verify`'s rule's in
  the 22nd.
- M16-3d's switches and judge land among M16-3c's commits: the switches
  change functions of the protocol that the 9th writes, and the judge,
  with the oracle's read, comes before the 14th, whose runs it judges.
- The judge's two later commits, which are M16-3d's, are taken into
  this range so that the reviews' fixes are made once, on the judge as
  it is to stay. They build no test image and run no test row.
- M16-3e comes last: its model touches no file of the other packages,
  and its litmus tool's commit names `remap`'s monitors, which the 14th
  builds.

| # | Package | Commit |
| --- | --- | --- |
| 1 | M16-3b | mvp: the plain guest's remap roles (remap-writer, remap-reader) |
| 2 | M16-3c (the header) | mvp: the mapping protocol's header (mvp-remap.h) and its host test |
| 3 | M16-3a | mvp: the scenario remap, schema v5, and the generator's checks of it |
| 4 | M16-3a | mvp: remap's generated header and expectation (be-mvp-expect-v5) |
| 5 | M16-3a | mvp: remap's extents in the partition descriptor and its check |
| 6 | M16-3a | mvp: remap's two guest device trees, built and pinned |
| 7 | M16-3a | mvp: remap joins check: its records, its negatives, its descriptor |
| 8 | M16-3a (the review's fixes) | mvp: three fixes to remap's scenario tools from the review round |
| 9 | M16-3c | mvp: the mapping and invalidation protocol in remap's monitor |
| 10 | M16-3d (the switches) | mvp: remap's test switches, compiled only into its test images |
| 11 | M16-3d (the judge) | mvp: remap's judge (tests/check-remap.py), and the oracle's hgatp |
| 12 | M16-3c | mvp: the image checker's rules for remap's monitors |
| 13 | M16-3c | mvp: the capture checker's rules for remap's runs |
| 14 | M16-3c | mvp: remap's monitors, image check, QEMU rows, and bundled runs |
| 15 | M16-3d | mvp: remap's judge: unmet guests, W1 by a guest's count, alternatives |
| 16 | M16-3d | mvp: remap's test rows (tests.json) and the judge's strict reader |
| 17 | M16-3c and M16-3d (the reviews' fixes) | mvp: the reviews' fixes: remap's judge, rows, harness, switch guards |
| 18 | M16-3e | model: the mapping protocol's abstract model, its gate, nine claims |
| 19 | M16-3e | model: the protocol invariant, the runs, and eight more claims |
| 20 | M16-3e | model: the atomic model's claims, and remap with its controls |
| 21 | M16-3e | mvp: the litmus tool takes M1 to M5 and remap's set of sequences |
| 22 | M16-3e (the review's fixes) | mvp: the litmus suite's line for an unexpected verdict; verify's ELFs |
| 23 | words | mvp: the words of M16's first range: README, guide, and disclosure |
| 24 | evidence | planning: M16's evidence record, its first range |

The 22 code commits fold 70 working commits, and one patch of comment
lines of the owner session's own; the working commits that moved the
claim ledger's pins alone, and those that handed one coding sub-agent's
work to another, are not landed (reading 64). Each commit
refreshes the ledger's pins of the files that it changes: at each of the
range's commits, each of the ledger's 277 pins is its file's SHA-256,
and 34 of them, of 15 files, move 64 times in all, each move's commit
appending to that pin's note and keeping its earlier text.

### The re-proof points

The design's 7.2 asks for `./be model-check`, with stage 1's readings
gate, at the ends of M16-3a, M16-3c, and M16-3e, with the citations of
6.3, condition 2, read again by hand at each; and for `./mvp/mvp
verify` with every suite at the end of M16-3c, at a scratch commit of
the range's content, with the records derived in place on that commit.

- **`./be model-check`.** It passed at each of the 22 code commits,
  after that commit's whole check, and at the 23rd among the gates ("The
  checks at this range", below, has each run's times): so at the 8th
  (the end of M16-3a, with its fixes), at the 14th and the 17th (the end
  of M16-3c, and its fixes), and at the 22nd (the end of M16-3e, with
  its fixes). Each took between 301 and 513 seconds. At each, the lines
  of the accepted gates are those of the same gate at the range's base,
  run for M17's result on 2026-12-04: stage 1's
  (`theorems=26 assumptions_closed=26 citations=100`, and the same
  digest of the generated layout), the policy layer's differential
  check's
  (`BE_MODEL_DIFFERENTIAL: PASS instances=4 mutations=91 three_way=73 two_way=22 comparisons=241`),
  and Model 0.3's (`statements=220 assumptions_closed=220`; its
  citations' `reads=83 port_rules=52`; its differential's
  `cases=395 agree=395`). From the 18th commit the protocol's gate runs
  after them. Development runs came before, in the clones where the work
  was done: at the last working commit of the scenario's tools, on
  2026-12-04; at M16-3c's end, on the verifier's scratch commit, from
  22:44:55Z to 22:47:10Z on 2026-12-04; and at M16-3e's end
  ("Development checks", below).
- **Stage 1's citations.** Stage 1 cites 100 places in the monitor's
  sources. Six of the cited functions change in text in the range, where
  6.3's condition 2 names four: `build_gstage`, `log_launch`, `step`,
  and `control_loop` in `mvp-runtime.c`, and `be_mvp_dispatch` and
  `be_mvp_hart_main` in `mvp-hartmain.c`. Each changed line is inside a
  block that `BE_MVP_REMAP` guards; or is a preprocessor condition that
  holds as before without it (in `log_launch`, the secret page's record
  gains `&& !defined(BE_MVP_REMAP)`; in `build_gstage`,
  `#if BE_MVP_RUN_PAGES` becomes `#if defined(BE_MVP_REMAP)` before
  `#elif BE_MVP_RUN_PAGES`); or is a comment. The owner session read
  each hunk's guard at the end of M16-3c (2026-12-04) and again at the
  range's last code commit (2026-12-05), and at both compared the files
  by a scratch tool of its own, which is not in the tree: with every
  `BE_MVP_REMAP` name taken as undefined and the comments removed, each
  of the seven files under `mvp/src` that the range changes is line for
  line the base's, but for the linker script's one new line, which names
  a section that only `remap`'s executor object has; the eighth file
  there, `mvp-remap.h`, is new. So each reading stands for every image
  built without the define, and stage 1 is not asserted of `remap`'s
  images (6.3, condition 2). Model 0.3's citations name no file that the
  range changes. Stage 1's gate passes in each model check of record,
  with `theorems=26 assumptions_closed=26 citations=100`.
- **`./mvp/mvp verify`** ran with every suite at the end of M16-3c, on
  a scratch commit of the content of the range's first fourteen commits
  but the 8th, as they stood before the review round's fixes, with the
  records derived in place on that commit. It started on 2026-12-04 at
  22:47:10Z. It ended on 2026-12-05 at 04:22:06Z, after 20,094 s, with
  exit status 0, and its tree was clean afterwards. Before the
  derivation the committed record's sequences check failed on its two
  ELF lines alone; the derivation printed `symbols=55
  changed_digests=0`. Each suite:
  - the sequences check: PASS, `elfs=2 symbols=55 lines=206`;
  - the target digests: PASS, `files=13`;
  - token-equal: PASS, 28 cases, and the CN copy's range, 686 tokens;
  - the qualification: PASS, `arms=9 qualified=6`;
  - the litmus suite: PASS, `premises=5 never=5`;
  - WP: OPEN, 130 of 134 goals proved, and 18 of 24 mutants killed;
  - CN: OPEN, 5 of 55 goals proved;
  - CBMC, Leaf A: SUCCESSFUL, 336 properties, at unwind 4;
  - CBMC, the ring: OPEN, 13,547 of 14,931 properties checked;
  - the near-limit list: 4,419 runs, none near its limit, 265 crossed.

  Each verdict, and each count but the last, is that of the M15
  candidate's record (`mvp/results/20261204-verify-m15-candidate/`),
  which is also the last run on the workstation. Of that record's 32
  files, 28 are equal once run metadata is set aside, and four differ:
  - `verify.txt`, by the near-limit list's 265 crossed runs for 264;
  - `litmus.txt`, by the sequences record's SHA-256, which the
    derivation in place gives;
  - `leaf-a/wp/mutants.txt`, in three mutants, each killed in both
    runs: m14 by two goals at their time limit where it was three, m16
    with its goal `D_E7` at its time limit where the prover had given
    up inside it, and m17 by two goals at their limit where it was
    one;
  - `leaf-a/wp/vacuity.txt`, where one goal of the qualification case
    `vacuity-ensures` failed where it had reached its time limit,
    unproved either way.

  Each of the first, the third, and the fourth is a prover's run at or
  near its time limit, which follows the host's load. No verdict
  changed, so this is not the plan's stop 11. Beside the run, on the
  workstation: no whole check, no gate, and no container of the
  build's; light work on eight other CPUs (the owner session's probes
  of the judge and its text checks of the range, the series' rebuilds,
  the judge's sub-agent's self-tests, and the words' drafting).

  What landed after its tree, and why each leaves the proofs' inputs
  as they were or is shown otherwise:
  - the 8th commit, the review's fixes in the scenario's tools:
    `tools/policy-check.py`, `tools/gen-scenario.py`,
    `tools/gen-partition.py`, `tests/check-partition.py`, and one
    prerequisite and a comment of `mvp/Makefile`. No monitor source
    changes, and each new check acts on a v5 scenario alone, but the
    policy checker's refusal of a scenario that lacks one of its
    schema's keys, which no accepted scenario lacks (every output that
    the whole checks at the 1st and the 8th commits both list is equal);
  - the 15th and the 16th, the judge's and the rows' declaration: tests
    alone, which no suite of `verify` reads;
  - the 17th: preprocessor lines and comments under `mvp/src` (in
    `mvp-executor.c`, `mvp-executor.h`, `mvp-hartentry.S`,
    `mvp-remap.h`, and `mvp-runtime.c`, none of which M8's target
    digests pin); the harness and the judge; and comments of
    `mvp/tools.mk`, of the bundle's tool, and of the protocol's host
    test (no image changes: every output that the whole checks at
    the 14th and the 17th commits both list is equal, `remap`'s among
    them);
  - the 18th to the 20th, the model: files under `model/` alone, which
    `verify` does not read;
  - the 21st and the 22nd: the litmus tool
    (`mvp/verify/tools/litmus.py`), `verify`'s rule in `mvp/tools.mk`,
    and the text of `mvp/tools/verifier/verify.sh`. So `verify`'s
    litmus suite ran with the tool as it was before the 21st commit,
    and the tree holds none of M16's litmus tests for it to run;
  - in the 1st commit, the owner session's correction of the guest
    program's opening comment (reading 10): the init is built stripped
    and holds no line number, so its pin does not move: the guest's pin
    check passes in the whole check at the 1st commit.

  Across the whole range, none of the 13 files that M8's target digests
  pin changes, nor the specification page, nor any file under
  `mvp/verify/` but the litmus tool, nor stage 1's modules; of the
  accepted model files only `model/Makefile` changes, its proof target
  gaining one line.
- **The records.** The litmus record and the target digests are derived
  again once, at M16-4's candidate, from the responsible human's last
  signed commit (7.2). From the 1st commit the guest's Image keeps its
  size and changes its digest, which each monitor's data holds. A
  rehearsal of the derivation at a scratch commit of the monitor's
  content (2026-12-04, 21:08Z to 21:11Z) printed `symbols=55
  changed_digests=0`: none of the record's 55 symbols moves, and only
  its two ELF lines and its target line would change (a scratch run of
  the owner session's, whose output is not in the tree). So the signed
  record's sequences check fails at the range's
  commits on its two ELF lines alone, and the MVP README says that the
  record is stale until the candidate (its open item 173).

### The soft limits

The design's 7.4 sets the limits by kind, each counted from the commit
before M16-3's first: added lines that are neither blank nor comment
alone, as the M15 design counts. The responsible human re-set three of
them on 2026-12-04, the generators' from 800 to 1,200, the monitor's
from 1,300 to 1,500, and the harness's from 2,200 to 3,000; and the
harness's again on 2026-12-05, to 6,000. At this range's last code
commit, counted by one diff from the range's base:

| Kind | Soft limit | Lines |
| --- | --- | --- |
| The monitor (`mvp/src`), with the test images' switches | 1,500 (the design's 1,300) | 1,166 |
| M-mode code | 0 | 0 |
| The generators: the scenario generator's schema and checks, the identity's keys, the partition tool's extents, the device trees | 1,200 (the design's 800) | 1,059 |
| The harness: the judge, the oracle's reads, the checkers' rules, the counter, and the rows (their declaration counted apart, below) | 6,000 (the design's 2,200; 3,000 from 2026-12-04) | 3,544 |
| The guest: the role program | 400 | 368 |
| The model: the protocol's modules and their gate script | 5,000 | 3,165 |
| The litmus tests and the tool's change | 1,200 | 507 |

Each commit that passes a limit set before it says so in its message,
with the limit as re-set: the 4th (the generators at 969, past 800),
the 13th (the harness at 2,300, past 2,200), and the 17th (the harness
at 3,541, past 3,000). The monitor's kind did not pass 1,300 in this
range, so no message states the 1,500; this record does. The counts at
the commits where they were taken:

- the monitor: 159 at the 2nd commit, 944 at the 9th, 1,145 at the
  10th, and 1,166 at the 17th;
- the generators: 694 at the 3rd, 969 at the 4th, 1,041 at the 6th,
  and 1,059 at the 8th;
- the harness: 233 at the 2nd, 435 at the 8th, 1,429 at the 11th, 1,673
  at the 12th, 2,300 at the 13th, 2,537 at the 14th, 2,799 at the 15th,
  2,942 at the 16th, 3,541 at the 17th, and 3,544 at the 22nd;
- the litmus kind: 504 at the 21st and 507 at the 22nd.

Scenario data, pins, fixtures, and the claim ledger are counted apart,
as M15's were. Among them is the rows' declaration,
`mvp/scenarios/remap/tests.json`, 1,871 lines of JSON at the 16th
commit and 2,083 from the 17th (reading 52): with it the harness would
stand at 4,813 at the 16th commit and at 5,627 at the 22nd, under the
6,000 in force.

### The checks at this range

All on the workstation, on 2026-12-05, each from a clean clone of the
commit's tree, under a umask of 022 and with no compiler cache, by the
checks' drivers: each check alone on a set of eight CPUs, up to three
sets at once (CPUs 0 to 7 and 8 to 15, on the performance cores, and 24
to 31, efficiency cores). The commits checked are the range's as
composed, before their final messages: each final commit keeps its tree.
The efficiency cores took the checks of the 2nd to the 7th commits, each
of which comes before the 14th and so runs none of `remap`'s rows: whole
checks of record ran on those cores in M15-4, and `remap`'s rows have
not been tried there.

- **At each of the 22 code commits**: one whole `./mvp/mvp check`, and
  then `./be model-check`; but at the 18th to the 20th, which change
  files under `model/` alone, `./be model-check` and the claim ledger's
  check, with no whole check. Each passed at its first run, and each
  clone was clean after it:

  | Commit | CPUs; from, to (UTC) | QEMU runs in attempts | The device path's test runs in attempts | `remap`'s three rows | `./be model-check` |
  | --- | --- | --- | --- | --- | --- |
  | 1st | 0 to 7; 07:26Z, 08:36Z | 121 in 128 | 132 in 132 | not built yet | passed (315 s) |
  | 2nd | 24 to 31; 09:00Z, 10:34Z | 121 in 129 | 132 in 132 | not built yet | passed (503 s) |
  | 3rd | 24 to 31; 07:27Z, 09:00Z | 121 in 134 | 132 in 132 | not built yet | passed (513 s) |
  | 4th | 24 to 31; 10:34Z, 12:08Z | 121 in 132 | 132 in 132 | not built yet | passed (512 s) |
  | 5th | 24 to 31; 05:55Z, 07:27Z | 121 in 125 | 132 in 132 | not built yet | passed (497 s) |
  | 6th | 24 to 31; 04:22Z, 05:55Z | 121 in 127 | 132 in 132 | not built yet | passed (505 s) |
  | 7th | 24 to 31; 12:08Z, 13:42Z | 121 in 132 | 132 in 132 | not built yet | passed (509 s) |
  | 8th | 8 to 15; 04:22Z, 05:33Z | 121 in 125 | 132 in 132 | not built yet | passed (317 s) |
  | 9th | 0 to 7; 08:36Z, 09:46Z | 121 in 130 | 132 in 132 | not built yet | passed (317 s) |
  | 10th | 8 to 15; 07:56Z, 09:06Z | 121 in 128 | 132 in 132 | not built yet | passed (316 s) |
  | 11th | 8 to 15; 05:33Z, 06:44Z | 121 in 130 | 132 in 132 | not built yet | passed (317 s) |
  | 12th | 8 to 15; 09:06Z, 10:17Z | 121 in 125 | 132 in 132 | not built yet | passed (310 s) |
  | 13th | 8 to 15; 10:17Z, 11:27Z | 121 in 130 | 132 in 132 | not built yet | passed (306 s) |
  | 14th | 0 to 7; 09:46Z, 10:59Z | 124 in 133 | 132 in 132 | each passed at its first attempt | passed (319 s) |
  | 15th | 8 to 15; 11:27Z, 12:40Z | 124 in 129 | 132 in 132 | each passed at its first attempt | passed (307 s) |
  | 16th | 8 to 15; 06:44Z, 07:56Z | 124 in 130 | 132 in 132 | each passed at its first attempt | passed (310 s) |
  | 17th | 0 to 7; 10:59Z, 12:10Z | 124 in 129 | 132 in 132 | each passed at its first attempt | passed (317 s) |
  | 18th | 0 to 7; 13:34Z, 13:40Z | no whole check: the claim ledger's check | | | passed (332 s) |
  | 19th | 0 to 7; 13:28Z, 13:34Z | no whole check: the claim ledger's check | | | passed (332 s) |
  | 20th | 0 to 7; 13:23Z, 13:28Z | no whole check: the claim ledger's check | | | passed (335 s) |
  | 21st | 8 to 15; 12:40Z, 13:51Z | 124 in 133 | 132 in 132 | each passed at its first attempt | passed (301 s) |
  | 22nd | 0 to 7; 12:10Z, 13:23Z | 124 in 134 | 132 in 132 | each passed at its first attempt | passed (336 s) |

  In each whole check: the tool lock, to which nothing is added, passes
  inside it (`roles=33 host_only_skipped=0 closure=259`); the six
  sessions pass; the twins' step passes its three rows; no test row has
  an unmet attempt; the attempts beyond the runs are refused
  boundary-off boots, which began on a VS-domain hart and which the
  harness makes again (between 4 and 13 in a check); the image checkers
  reject 161, 165, 176, and 208 mutations (two-guests, te-poc, anchor,
  and io-service's own images) for each toolchain, as at M15's end, and
  180 of `remap`'s images from the 14th commit; and the claim ledger's
  check passes (27 checks, 61 claims).

  In each model check, as at the range's base: stage 1's gate, with its
  readings gate (`theorems=26 assumptions_closed=26 citations=100`); the
  policy layer's differential check (`instances=4 mutations=91
  three_way=73 two_way=22 comparisons=241`); and Model 0.3's gate
  (`statements=220 assumptions_closed=220`, and its differential check's
  `cases=395 agree=395`). From the 18th commit the protocol's gate runs
  too: `modules=5 statements=33 lemmas=24 theorems=9
  assumptions_closed=9 constants_checked=33` at the 18th, `modules=7
  statements=121 lemmas=104 theorems=17 assumptions_closed=17
  constants_checked=121` at the 19th, and `modules=9 statements=163
  lemmas=127 theorems=36 assumptions_closed=36 constants_checked=163`
  from the 20th.
- **At the 23rd commit**, the words', whose tree differs from the 22nd's
  in three pages alone (the MVP README, the guide, and the disclosure),
  the gates of the design's 7.3 but `verify`, which ran at its own point
  (above): in one clean clone, on CPUs 0 to 7, in this order, beside the
  code commits' checks on the other two sets, and with the CHERI check
  after them in a clone of its own:
  - one whole check (04:22Z to 05:30Z: 124 QEMU runs in 130 attempts,
    `remap`'s three rows each at its first attempt; the six sessions;
    the device path's 132 test runs in 132 attempts; the tool lock
    inside it; the bundle's 2,137 files and 1,710 images);
  - the board's build gate, which runs nothing on a board, since the
    range changes the partition tools that it uses (05:30Z to 05:30Z: 9
    steps, 38 images; each image's firmware binary, FIT, card
    environment, and tree, 19 outputs, equal those of the same gate's
    record at `11c681b2`, the tip of M15's second range, and the other
    19 are ELF files and tables that name the clone's directory);
  - the U-Boot rehearsal in QEMU, to which no case is added (05:30Z to
    05:36Z: 7 cases);
  - `kernel-repro`, the guest's Image built twice with the role programs
    (05:36Z to 05:37Z: 28 outputs identical);
  - `./be model-check` (05:37Z to 05:43Z: the lines above, and the
    protocol's gate, `modules=9 statements=163 lemmas=127 theorems=36
    assumptions_closed=36 constants_checked=163`);
  - `./mvp/mvp evaluate`, with `remap`'s images in its comparison
    (05:43Z to 06:52Z: 1,710 of 1,710 images built again in the pinned
    evaluator image equal the host's);
  - the model's evaluator, `./be evaluate` (06:52Z to 06:57Z);
  - the CHERI check, for which the protocol is off (06:58Z to 07:25Z:
    whole, with its 234 plain images equal to those of a reference build
    of the same commit, made apart).

  The evaluator's containers are bound to no CPU set; they ran while
  code commits' checks ran on the other two sets.
- **The outputs compared.** Each whole check's bundle lists its outputs
  with their SHA-256. From each whole check to the next along the range
  (the code commits', but the three of the model's, and then the
  23rd's), each path-independent output that both list (the flat and
  boot images, the device trees, and the guest's files: 713 at the 1st
  commit, 723 from the 14th) is equal byte for byte, with these
  exceptions, each as designed:
  - at the 1st commit, 601 of the 713 differ from the last record before
    the range, the M15 candidate's gates'
    (`mvp/results/20261204-m15-candidate/host/images.sha256`; no input
    of an image changes between that candidate and the range's base):
    the guest's Image and init, the 224 flat and boot images of the
    scenarios, their variants, the probes, and the board's check that
    embed the Image or values taken from it, and the device path's 375
    test images, which embed it too. The other 112 are equal: the device
    trees, the firmware binaries, the probes' flat images, the guest's
    module, BusyBox, and C library, and the board check's card image and
    environment;
  - the 6th commit lists two more, `remap`'s two guest device trees;
  - the 14th lists eight more: `remap`'s flat image and two boot images
    for each toolchain, and its two partition trees.

  So every output of an accepted scenario that the 1st commit's check
  lists is byte for byte the same in each later check, to the 23rd's:
  the commits that change the monitor's sources (the 2nd, the 9th, the
  10th, and the 17th) do so under the define, and in preprocessor lines
  and comments, alone, and the scenario's tools change no accepted
  scenario's output. The ELF files, and the tables and records that bind
  their digests, name each clone's directory, and are not compared.
- **The text checks**: the release clone's code check (the claim
  ledger's check, lint, the tool lock, the release scan, the text check
  of the lines that the commit adds and of its message, and the
  publication gate's audit) at each of the 23 commits that change code
  or words, each against its own parent; and its plan check of this
  record's commit (the documentation's source and site checks, the
  ledger's check, lint, the release scan, the text check, and the gate's
  audit). Each passed on the commits as composed, and again on the final
  commits before the range was proposed.
- **Development checks**, before the checks of record; no record rests
  on them, and their logs are not in the tree:
  - an early CHERI check of a scratch commit of the monitor's content,
    on 2026-12-04 from 21:19:59Z to 21:47:53Z (1,674 s), beside other
    whole checks: `BE_MVP_CHERI_CHECK: PASS`. Its first part: the 24
    make checks, 56 runs in 61 attempts, 94 capture mutations, and 6
    sessions; its second, 234 plain images equal to a reference build's
    of the same commit (228 before `remap`'s six); its third, 50 runs
    in 57 attempts and 6 sessions;
  - `./be model-check` at the model's last working commit, over the
    monitor's content (M16-3e's point of 7.2, in scratch), on
    2026-12-04 from 21:48Z to 21:51Z: PASS; the protocol's gate
    `modules=9 statements=163 lemmas=127 theorems=36
    assumptions_closed=36` in 20 s, and stage 1 `theorems=26
    citations=100`. Again from 21:51Z to 21:56Z with the model's
    commits over Model 0.3's result, then staged: PASS, Model 0.3's
    gate and the protocol's in one run;
  - three whole checks at once on a second host, from 2026-12-04
    23:03Z to 2026-12-05 00:44Z, at earlier forms of the 3rd, the 7th,
    and the 14th commits (the 14th before the review's fixes, and
    before the bundle's taking of `remap`'s runs was folded into it).
    The first two passed, each with 121 QEMU runs, six sessions, and
    M15's test rows' 132 runs in 132 attempts. The third's QEMU rows
    passed, 124 runs with `remap`'s three among them, and its sessions;
    it then failed in M15's test rows, at `gcc/t-drive`: "2 alternations
    between the domains' lines, fewer than K = 8 (Q5)", the capture
    checker's floor of concurrency. The same row passed at its first
    attempt in the other two checks of that hour, and in every whole
    check on the workstation. The range changes nothing of that row's
    image, and no hunk of the range touches the capture checker's
    order of the VS domains' lines or its floor. Read as load: three
    checks' test rows ran at once on eight virtual CPUs. That check did
    not reach the bundle's step, which the fold is for; the whole
    check of record at the 14th commit reaches it, and its bundle
    takes `remap`'s three runs (`files=2154
    images=1710 qemu_attempts=133`).

### The review rounds

- **The range's independent review round**, on 2026-12-04 from 23:05Z
  to 23:31Z, read-only, on a model of another family than the code's
  writers', read the range as it then stood: the content of all its
  commits but the 8th, the 15th to the 17th, and the 22nd, which came
  after it. Twelve findings: two blockers, three major, six minor, and
  one nit. The owner session read each against the code, and the first
  three also by runs of the judge on the records of a real scratch run,
  before it answered. It was one round, and nothing was sent back to
  the reviewer. The findings, and how each was answered:
  - (blocker) The judge failed open: on a real passing run's records, a
    console with no guest line, a reader that started late and ended at
    its limit, a console cut after seven guest lines or without its
    `end` lines, and a silent guest each gave PASS. `remap`'s own rows
    were held by the capture checker, which requires each guest's whole
    account, so no row of the range passed by it. Taken: a row that
    declares neither `fails` nor `ends` holds each VS domain's account
    to its `args`, `map`, and `end` lines, and to an end by its changes
    unless the guest is unmet, with a case for each input (the 17th
    commit; the judge's own round, below, then widened which runs are
    held so).
  - (blocker) The judge's rule `given` looked at one result alone, and
    missed a give of a later change after a withdrawal that was done.
    Taken: it judges every result after the last step done before the
    failing one (the 17th). Another input, a late reader whose only
    load succeeds in a row that fails at the first change's first step,
    gave UNMET; after the answers it gives FAIL, since an unmet attempt
    is to be made again, and a defect that shows only sometimes could
    be made again until it did not show.
  - (major) An attempt whose guest made no access before the first
    change is not made again end to end. The harness's repeat of it,
    the capture checker's rule for it, and the bundle's are recorded and
    not built in this range: they are pieces of the tests' package, with
    counts of their own, which would have passed the harness limit then
    with the responsible human. Until they land, such an attempt fails
    its row (reading 40). The finding's last item, W3's reading of a
    late writer's `stored=none`, is fixed in the 15th commit.
  - (major) The litmus suite's last line said PASS with an unexpected
    verdict, while the tool ended with status 1. Taken: the line says
    FAIL, and a passing run's line keeps its bytes (the 22nd).
  - (major) Comments that cited working documents of the build, in the
    judge and in `mvp/tools.mk`. Taken, with every other such citation
    that a search of the range's files found (the 17th).
  - (minor) A build with a test switch and without `BE_MVP_REMAP`
    compiled in the three files that do not include the protocol's
    header. Taken: an `#error` there, and the switches of each group
    that exclude each other refused together: preprocessor lines alone,
    so that no image's tokens change (the 17th): every output that the
    whole checks at the 14th and the 17th commits both list is equal.
  - (minor) The policy checker ended in an error, not a refusal, on a
    v5 scenario that lacked one of its keys. Taken, with a case (the
    8th).
  - (minor) A JSON `true` passed for VS domain 1 in three places, and
    the partition checker took the extents' VS domains and sizes from
    the scenario's own extents. Taken: an integer is required in each
    place, and the checker refuses a VS domain named twice and derives
    the VS domains and the sizes from the states (the 8th).
  - (minor) An empty record of the judge left a `remap` attempt's
    verdict PASS, and a word that the oracle's record lacked was read
    as zero. Taken, both (the 17th). The I/O judge's line of the same
    shape in the harness is M15's, and is left: the MVP README's open
    item 182.
  - (minor) `verify`'s rule named `remap`'s monitors in every build:
    taken, they are named only where `remap` is built (the 22nd). Its
    other item, a check of the extents' alignment and overlap in the
    monitor's boot, is not taken: the design gives the extents'
    placement to the generator (4.3); the generated header's static
    assertion and the partition checker hold that bound; and a change
    of the monitor there would move `remap`'s compiled sequences after
    the point of re-proof, for no property that the design names.
  - (minor) Words of comments: three section numbers; "the VS-domain
    hart role's"; and "VS domain" in full in a v5 header's comment, a v4
    header's bytes kept: taken (the 8th and the 17th). "G-stage root"
    in full: taken where the same comment names a physical access
    profile, PMP, M-mode, or an OpenSBI domain; elsewhere the files
    follow the design's own usage, "a further root" once "G-stage root"
    is named.
  - (nit) A second `end` line, and a line after `end`, are findings of
    the judge now (the 17th). Two items are not taken: the line shows
    what was asked for, and the rows declare the words that a switch
    seeds; and the take refuses at run time a position that is
    unaligned or out of its window, and the judge reads the final
    record's.

  After the answers, the owner session's reading of the fixes added
  two things that were not findings of the round: every row is held to
  its declared end, where a row without alternatives had passed
  whatever its end (the 17th); and comments made true for the range,
  found by the landing's fact checks of the messages (the 1st, the
  17th, and the 22nd; reading 67). The round's table gave the changes'
  ticks as 48, 144, and 240; the scenario has 256, 384, and 512, and
  nothing rests on the round's numbers. The fixes were written by
  coding sub-agents, read line by line by the owner session, and tried
  by its own runs and edits.
- **The judge's own round.** The judge's two later commits and the
  first round's fixes in the judge were not read by the range's round.
  They had one round of their own, on `tests/check-remap.py`,
  `mvp/scenarios/remap/tests.json`, and the harness's lines that run
  the judge, as the range's content then had them, on 2026-12-05 from
  01:03Z to 01:34Z, read-only, on a model of another family than the
  code's writers'. Eighteen findings: five blockers, seven major, five
  minor, and one nit. Before it answered, the owner session checked each
  finding against the code, and made the inputs of the four blockers in
  the judge on the records of a real passing scratch run: each behaved
  as the round said. It was one round, and nothing was sent back to the
  reviewer. Seventeen are taken, in the 17th commit; one is answered
  with no change. No run of record rested on a rule that the round
  found too weak: this range's runs are `remap`'s own three rows,
  whose guests print whole accounts, and the capture checker holds
  each of those runs to its guests' whole accounts too. The findings,
  and how each was answered:
  - (blocker) The judge took a guest's count of changes from the
    guest's own `args` line, so a reader that echoed one change, and
    ended after one, passed. Taken: the count is the row's, else the
    build's (the expectation's `guest_changes`), and the `args` line
    is compared with it, with its role, with the page, and with each
    pace and limit that the row declares.
  - (blocker) The end line's `stored` was compared with nothing, and a
    writer's end that said `stored=none` left W3 without its check of
    the page. Taken: the end's `stored` is the guest's last successful
    store's round, and where the writer has ended the page's frame is
    held whole through the oracle's read, its first word the value
    stored and every other word zero.
  - (blocker) A row that declared `ends` was never held whole: with
    `ends` of `changes`, or of `shutdown`, a console without a guest's
    `args` and `map` lines passed, and so did a met guest that ended at
    its limit short of the last withdrawal. Taken: a run is to end
    whole where its row declares no failed step and no end but
    `changes`; there, and in any run that shut down with no FAIL line,
    each guest's `args`, `map`, and `end` lines are required, `args`
    and then `map` before every other line; and where every step was
    done a met guest is held to its whole sequence, still running or
    ended at its limit.
  - (blocker) An unmet guest was held to nothing after its first
    result, so an unmet reader that never lost the page again gave
    UNMET, an attempt that is to be made again. Taken: where every
    step was done, an unmet kind is held to the rest of its sequence,
    and a regime that never came is a failure of W1 (reading 41).
  - (blocker) The control of a state outside the derived mappings
    could not pass as declared: its extents hold a fourth state, whose
    words the row did not declare. The build's notes had it as owed.
    Taken, by reading (reading 42).
  - (major) The order's control declared W2 with W3, where a run may
    show W2 alone. Taken, by reading: two alternatives (reading 42).
  - (major) Two controls' rows named the fault of one access where
    either may come first, and one landing of the step that hart 0
    asks before it takes the failure, where the hart may also serve
    it. Taken, by reading (reading 42).
  - (major) The position's control lacked two landings at hart 0's
    check of a denial record. Taken, by reading (reading 42).
  - (major) `given` judged each kind of the writer's first round
    alone, so a first round that no state gives (a load that succeeds
    beside a store that is refused, before any step) was UNMET. Taken:
    the round's pair is a state's that the steps done give.
  - (major) A declared `child` error exempted the init's line whatever
    the child's status. Taken: the status of an end at its limit
    alone.
  - (major) The harness took the verdict from the capitals after the
    judge's prefix in the record's last such line, whatever followed
    them, and did not read the judge's exit status. Taken: the verdict
    is the record's last line's word, ended by a space or the line's
    end, and a PASS record with a status that is not 0 fails the
    attempt.
  - (major) The rows' reader admitted forms that the judge then
    mishandled: a seed past its extent, an end or a fault twice, a
    boot end beside another end (which turned off the extents' rule of
    a run that ended by its changes), a failed step that the protocol
    lacks, a state's index out of range. Taken: the forms are closed
    in the reader, by the protocol header's maxima, and in the judge
    itself, by the scenario's own numbers.
  - (minor) An oracle record or a row that is valid JSON and not an
    object, and a value past 64 bits, stopped the judge with no
    record; the harness failed such an attempt on "no remap record".
    Taken: the judge writes its one FAIL line.
  - (minor) The account admitted `map` before `args`, either after
    another line, two lines of one kind in one round, and a round 0.
    Taken.
  - (minor) A record whose own reading had failed was judged; a VS
    domain that no step changes had no expected words; and a row's
    word was matched by a loose pattern. Taken.
  - (minor) Two rows declare an end, or a landing, that the design's
    row does not name: a record for another request ends its run at
    hart 0's check of the ring's records, before the bound, with
    nothing given; and the step after a failed one may be asked or
    served, which gives nothing that the failed change would. Not
    changed: each is as the code is, and the range that runs the rows
    records them.
  - (minor) The self-test did not check the oracle's words file
    against the two headers, and an attempt in which no alternative
    held printed no finding. Taken, both; and an unmet attempt that
    several alternatives hold is UNMET, where it was a failure.
  - (nit) Words of comments, a usage error, and two patterns. Taken.

  The fixes were written by the monitor's coding sub-agent, one commit
  for each, and read line by line by the owner session, which then ran
  each of the round's inputs again (each now fails, or is refused by
  name), tried the mended rows on records made from the real passing
  run, and made 29 changes of its own to the mended rules, each of
  which the judge's self-test caught. They join the 17th commit, whose
  message has each rule as it stands, and they bring the harness's
  count there from 3,135 to 3,541.

### The readers of a VS domain's mappings

The design's 4.7 asks, at M16-3c, for every reader of a VS domain's
sealed mappings and of its published map, leaves, and `hgatp`, in the
monitor's source at the package's base, with the row of 4.7's table of
the monitor's own copies that covers it; 7.1 makes the list a part of
M16-3c's exit. No report of the build held it (reading 69). A
read-only reading of the source made it on 2026-12-05, at the base and
at the content of the range's commits but the 17th, whose changes under
`mvp/src` are preprocessor lines and comments alone; it names
functions, not lines. The owner session read it whole on 2026-12-05,
from 01:05Z to 01:35Z, and checked a sample of its rows against the
source at the range's tip: the callers of the G-stage translation, the
dispatch's two places, the three calls of `remap_rights`, and the
denial decision's test of the window.

4.7's rows: 1, the changed hart's leaves, which the denial decision
reads; 2, the `hgatp` that the resume tail compares with the register;
3, hart 0's rights in force, which it reads in its drain; 4, the
published map and leaves, of the state at boot, which nothing reads
after a hart's first step; and 5, the console path's window.

- **At the base, 87 readers.** 73 read before any step can exist: at
  boot on hart 0, or at a VS-domain hart's entry before its READY (the
  sealing and the core's derivation, each G-stage root's build and
  walk, the payload's checks, the publication of each hart's block,
  and the hart's own checks at its entry). 10 read after a step, each
  covered by a row: row 1, the dispatch, the exit's handler, the denial
  decision, and its lookup of a leaf; row 2, the dispatch, the
  executor's resume, and the resume tail; row 3, hart 0's lookup of a
  page's rights and its judging of a DENIAL record; row 4, none; row 5,
  the dispatch, the exit's handler, the console call, and the G-stage
  translation that it uses. 4 are covered by no row, each in images
  that are never `remap`'s: the probe images' three readers of their
  own copy of a G-stage root's `hgatp`, and the hostile-monitor hook's
  translation (the second finding, below).
- **At the tip.** In a `remap` image the dispatch gives the denial
  decision the leaves of the state in force (row 1), and the resume
  tail that state's `hgatp` (row 2), each from the states page's slot
  of the hart's private word, which the hart's own step sets after the
  install's readback. Hart 0's rights change when its reader position
  in the hart's ring reaches the position that the hart recorded (row
  3). The published map and leaves stay the state at boot's (row 4),
  and the window is every state's (row 5). Every other image keeps the
  base's lines, under `#else`. 16 readers are new, each in `remap`'s
  images alone: 7 at boot, before the barrier (`remap_same`,
  `remap_kind`, `remap_apart`, `remap_tables`, `remap_build`,
  `remap_pte`, and `remap_states`: hart 0's checks of the tables, the
  build and walk of each further G-stage root, and the writing of the
  states pages); 3 of row 3 (`remap_look`, `remap_take`, and
  `remap_rights`); and 6 of rows 1 and 2 (`be_mvp_remap_serve`, the
  hart's step; `be_mvp_remap_slot`, the states page's one reader;
  `remap_slot`, `remap_leaves`, and `remap_hgatp`; and, in one test
  image alone, `remap_form_gpa`). In a `remap` image no reader is left
  uncovered.
- **What the reading found**, none of which leaves a reader uncovered
  in a `remap` image:
  1. a copy that 4.7's table does not have: the I/O unit's second-stage
     leaves, which hart 0 writes into the unit's tables at boot and the
     IOMMU's walk reads. It is io-service's alone. An image that both
     assigns a unit and changes a VS domain's mappings would need a row
     for it;
  2. a copy that `remap`'s hostile-monitor images, a later range's,
     would hold: the hook's table of modes, which names each VS domain's
     G-stage root in its pool as an `hgatp` value. After a change it
     would name the state at boot's G-stage root, not the one in force.
     The hook puts the saved `hgatp` back before it leaves, so no stale
     register is left. No `remap` image holds the hook in this range;
  3. readers that the table does not name, of a copy that does not
     change: after a hart's first step, the denial decision's check of
     the published map's window, and hart 0's judging of a DENIAL record
     by its own copy of each window. Row 4's "nothing" holds of the
     published leaves and `hgatp` of a changed VS domain, not of the
     published map's window. Row 5's "no change alters a window" covers
     them in substance, and hart 0 refuses at boot a further G-stage
     root whose window differs from the one in its VS domain's pool;
  4. three copies that the range adds, each indexed by state and
     written before the barrier alone, which no change makes stale:
     hart 0's sealed record of each state's pages and `hgatp` values,
     each changed VS domain's states page, and the boot's walks.
- **What reading could not decide:** how many copies of each inlined
  helper a binary holds, and in which role's text (the image checker's
  to show); whether a linked image keeps two functions that nothing in
  `mvp/src` calls; the states page's place in the hart's physical
  access profile, which is the partition descriptor's and the
  firmware's (the partition checker's rules hold it); when a
  hostile-monitor hook would run against a change (a later range's);
  the order between the harts, which is premise O5 (its litmus test is
  committed at the candidate); and the code outside `mvp/src`: the
  ported R1 mechanism, the accepted install, the firmware, the
  hardware's walks, and the files that the build generates.

### Departures and readings for review

Each is told here; the two marked **for his decision** are put to the
responsible human with this range.

#### The scenario and its tools

1. The configuration identity's keys also cover the extents, which the
   design gives to the partition descriptor's identity; the design names
   the states and the changes.
2. `remap`'s policy file is te-poc's byte for byte, so its policy
   identity is te-poc's, and so is its core identity, which covers the
   union.
3. The checks that a v5 scenario shares with v4 moved into one function,
   which v4's check now calls, so a v4 scenario with two defects may now
   be refused for the other one first. No accepted output changes
   ("The outputs compared", above).
4. The generated header's part for a v5 scenario holds, for each extent,
   two names and a static assertion that the extent is aligned and lies
   in the free memory after the image and before the host kernel's load
   address, and the generator's self-test pins the part's whole text by
   its SHA-256. The part's row `{ 0, 0 }`, for a VS domain with one
   G-stage root, has no case and cannot occur today: such a VS domain's
   guest would see no change of regime, and the generator refuses a
   guest's arguments with none.
5. The partition checker's rules for a states extent (it meets no other
   extent, lies in the free memory, and is in its own VS domain's hart's
   physical access profile, read alone, and in no other) are stated
   apart from the profiles' equality, and from the 8th commit the
   checker derives the extents' VS domains and sizes from the states. It
   does not check an extent's natural alignment, which is the
   generator's and the generated header's static assertion.
6. The generator's self-test runs the measurement log's checks on
   `remap`'s image, but were that call removed only the self-test's
   count of cases would differ, and nothing pins that count, as nothing
   pins the other scenarios' counts.
7. `remap-records`, a target of `mvp/tools.mk` that `check` does not
   use, names `remap`'s expectation in every build, though a build
   without `remap`, the CHERI variant's, has no rule to make it (the
   MVP README's open item 181).

#### The guest

8. "at a fixed pace" (4.10) is read as a pace fixed by the arguments for
   each result of a round: no wait after a round whose accesses all
   succeeded, and `be.pace` milliseconds after a round with a refused
   access.
9. "It ends after the last change that the scenario declares" (4.10):
   the guest ends 100 ms after the round of its `be.changes`-th change
   of regime, a count that the generator derives from the states and the
   changes (the writer's 4, the reader's 2) and checks against the
   trees' arguments.
10. The guest program's opening comment said that a fault that is not
    one refused access "ends it with line fault (status 2)", where by
    the code only a fault that the handler stepped over, of another code
    or address, does, and any other ends the child by its signal; the
    owner session corrected the comment in the 1st commit. The init is
    built stripped and holds no line number, so its pin does not move:
    the guest's pin check passes in the whole check at the 1st commit.

#### The monitor

11. Hart 0's new run-time functions are `noinline`, each in a section
    `.text.control_loop.<name>` that the control block's existing
    pattern places; the linker script gains only the one line that the
    design's section 8, item 2 names, for a section that only `remap`'s
    executor object has.
12. Stage 1's readings: six of the cited functions change in text under
    the define, where 6.3's condition 2 names four ("The re-proof
    points", above).
13. Hart 0's rights change at the take of a record as well as in the
    drain's visit, and hart 0 writes them directly at run time.
14. The states page's count is read by the serve's own check (4.5, step
    2), and every slot through the one function: a reading of 4.4's
    "through one function".
15. Hart 0 and the generator each refuse a change with no step, one
    whose two states give each VS domain the same rights; the model's
    well-formed scenario has that one condition beyond 4.3's list, and
    the model has no step of the control hart that the monitor lacks.
16. `mvp/src/mvp-remap.h` holds more than the four limits: the places
    and forms of the extent, the states page, and the words, each a
    literal that the tools read by name.
17. The request's and the record's lines are held before a
    hostile-monitor image's fill block and record by a static assertion
    in the host test, since the header cannot include `mvp-breach.h`.
18. Hart 0's boot DETAIL for a refused table names its check and holds,
    in each field that the check does not name, that field's bound; the
    check of the changes puts the change in the state's field, counted
    from 1, and the check of the counts, a static assertion, has no boot
    line.
19. A VS-domain hart fails (class `gstage`) if its own private word
    names no declared slot of its states page, the one new failure path
    of that kind. Only a defect reaches it: the hart stores only an
    index that it installed, and its profile holds the states page
    read-only.
20. Hart 0 changes its copy of a VS domain's rights when its reader
    position in that VS domain's ring reaches the position that the
    hart's record names (at the take, or in the visit that reaches it),
    so a `RIGHTS` line follows its `RECORD` at a distance that varies
    from run to run. The capture checker, which sees no ring position,
    holds each VS domain's `RECORD` and `RIGHTS` lines to alternate,
    each `RIGHTS` with the state and the position of the `RECORD` before
    it, its last `RIGHTS` to come before its shutdown line in a passing
    run, and each denial line to the state that its last `RIGHTS` set
    (the state at boot before any).
21. Hart 0 checks at boot more than the three things that 4.3 lists
    (also that the union gives nothing that no state gives, the states'
    G-stage roots, the extents' sizes, alignment, and places, and the
    changes, as the generator did before the build), and derives each
    change's steps itself. A failure of any is a failed validation, as
    4.3 has it.
22. A tick is one pass of hart 0's control loop, the first pass 1: a
    record must be taken by the 32nd pass after its request's, and the
    33rd fails the run, with `waited=33` in its DETAIL. A change that
    falls due in the pass that takes the last record of the change
    before it is asked in the next pass.
23. Clang marks a static constant of 4, 8, 16, or 32 bytes whose address
    nothing compares as mergeable, whatever its section attribute, and
    the linker joins such sections whatever their names: in a first
    scratch build two of the protocol's tables landed in another role's
    constants, and the code now has neither. The image checker's role
    rules read symbols, which a merged constant lacks, so from the 12th
    commit it refuses an allocated mergeable section in the two objects
    of `remap`'s monitor that hold the protocol, but for a short list
    for each compiler (the MVP README's open item 179).
24. 5.3's control "The same images with the boundary off" is made as
    M15's, the executor's confine left out with its stand-in in
    `mvp-hartentry.S` (a file that 6.1's table does not list), since
    anchor's form, a build without the boundary, is one that `remap`'s
    monitor refuses. From the 17th commit the switch stops any build
    that is not one of `remap`'s test images.
25. 4.6 has "the record carries that returned value": Clang's code
    stores the install's return, and GCC's the states page's value for
    the state, loaded again on the path where its comparison has just
    shown it equal to the return. It is the same value there, and the
    states page is read-only to the hart and written by no confined
    hart.
26. A control's form of the install (5.3, rows 2 to 4) has an executor
    entry of its own, placed by the linker script's existing pattern for
    the install, with its arch function in the VS-domain hart role's
    text and no line of the linker script added. It is compiled into
    three test images alone, none of which this range builds.
27. The test image's marker, `be_mvp_remap_test`, holds the image's
    switches as a mask in the control role's read-only data, and the
    preprocessor checks it against the switches in every `remap` image.
    No code and no checker reads it in this range; two comments that
    said that a checker reads it, or reads each switch's bit, are
    corrected in the 17th commit.
28. The control that leaves out the states page's refusals computes its
    slot at the call, so `mvp-remap.h` keeps one form of the states
    page's function.
29. As first written, hart 0 ended a `remap` run as complete at the
    second guest's shutdown whatever the protocol's state, so a run in
    which both guests ended while a step was awaited, or before a
    change's tick, did not fail (4.8's last row); this was found by
    reading, before any boot. Hart 0 now goes on while a declared change
    is left, so that the bound fails the run, and clears there the
    control core's mark of a completed run (the core, `mvp-hart.c`, is
    not among the files that 6.1 lets the build change); the rows'
    declaration has one row for it beyond 5.3's list.
30. Of the switches: a test image has io-service's test images' run
    budget, 2^28 ticks (`remap`'s own images keep 2^32), and the control
    of a record for another request takes the awaited record by its
    state in place of its number. 5.3's rows of a breached VS-domain
    hart that records without installing, and of a breached control hart
    that asks for the give first, are images of the protocol's code with
    one switch each (`RECORD_NO_INSTALL`; `GIVE_FIRST`, also the order's
    control), not images with M11's hook, and 4.18's "the
    hostile-monitor images on both rows" is read to cover them.
31. **For his decision.** Section 8, item 2 lifts S3-C's stop (e) for
    "test code that is compiled into `remap`'s test images alone, each
    named in section 5", and the list after its colon does not name the
    switch by which a VS-domain hart records without installing, a test
    image's run budget, or the word that says which switches an image
    holds. They are read as covered by the opening words, as M15's lift
    was read, a reading accepted with M15's second range.

#### The checkers and the judge

32. The capture checker pairs a role's round lines (`load`, `store`,
    `value`) one to one with their templates, each line with its own,
    between its `map` and `end` lines and whatever their order, since
    the writer's two lines at its first change of regime may come in
    either order; the accepted rule that an init template matches at
    most one line is not applied to them. As first specified, each
    template was to match exactly one line, which would have refused
    every passing run (a first-round template and a general one of the
    same kind both match the first round's line); a probe of the
    scenario file's own templates found it before any boot.
33. In a row whose step fails, the judge's rule `given` finds a
    VS-domain hart's `hgatp` equal to a give's target only where that
    target is not the G-stage root that the row declares for the hart at
    its end. As first written it found one in every such row, since a
    hart whose give was never asked still holds a root that may be a
    later give's target's value (VS domain 1's states B and C share
    one); a case of the judge's self-test found it.
34. The image checker's placement rule for `remap`'s functions has no
    failing case of its own, since an image in which one of them lies
    elsewhere is refused before it by the function table's rules or the
    roles' reach rules (the owner session tried both on scratch
    monitors). The rule is kept, the checker's opening text says its
    limit, and the extents' table, a data symbol, has its case.
35. The image checker's rule for hart 0's state holds an object that
    boot code hands to hart 0 to at least the rights that hart 0 uses,
    so hart 0's sealed record of the states, linked in writable control
    data, would pass it, as each accepted sealed object would. No rule
    is added: a breached control hart that alters that copy gains
    nothing beyond 4.13's third case, since it can already ask any
    declared state of any VS-domain hart, and each hart refuses an
    undeclared one by its own states page.
36. Eight keys of the expectation's `protocol` are read by no checker:
    `regimes`, each state's `name`, the `root` that each state gives
    each VS domain, each page's `leaf`, each change's `bound_ticks`,
    and each extent's `hart`, `states_page`, and `roots`. The judge
    derives the regimes and the slots itself, from the states' rights,
    the roots' addresses, and the `hgatp` values, and the capture
    checker holds each step to `step_bound_ticks`. A ninth,
    `guest_changes`, is read by the judge from the 17th commit on. The
    protocol has three readers, the judge, the capture checker's rule
    for `remap`'s lines, and the image checker's lines for the extents,
    and by reading none of them takes any of the eight. Each of the
    eight, changed and then removed in a copy of the generated
    expectation, passes the judge on a real scratch run's records at
    the range's last code commit, and each key that the judge does
    read fails it when removed. So the eight are data for a reader, and
    no witness rests on them (the MVP README's open item 177).
37. The judge's first form took a kind's first line, whatever its round,
    for the first round (so that a malformed account could count as an
    unmet guest), and found a broken W3 on every unmet writer. Both were
    found before any row was built on it, and are corrected in the 15th
    commit, each with a failing case.
38. In the 15th commit an account that ends by its own count of changes
    is compared with the protocol cut at that count, and an account
    still running at the end, where every step was done, with the whole
    sequence. The first form found a broken W1 for a guest told fewer
    changes than the protocol has, and missed one where a VS domain kept
    a right through a state that withdraws it; scratch runs found both,
    and neither changes a passing run's verdict.
39. The judge writes no record on an oracle record that is a JSON array
    or `null`, and the harness, which removes the record's file before
    the judge runs, fails such an attempt on "no remap record".
    io-service's wiring has the same shape without the removal, its
    output directory being made afresh for each invocation; it is left
    as it is.
40. **A departure.** By 4.10 a run in which a program made no access
    before the first change "is not judged, and it is made again within
    the harness's bound", and section 8, item 4 reads M11's rule of one
    attempt so; in this range such an attempt of `remap`'s rows fails
    its row, since the harness makes again only a refused attempt (its
    repeat of an unmet attempt reads io-service's verdict alone) and the
    bundle's tool refuses a judge's record that ends `UNMET`. The error
    is on the safe side; the pieces that make the attempt again are a
    later range's, from the review round's finding, and the judge's
    opening text gives 4.10's rule rather than this range's (the MVP
    README's open item 175).
41. By 4.10 such a run "shows nothing of it", which is read as nothing
    of the first change: with the fixes of the judge's own round, the
    judge holds an unmet guest to its later regimes where every step was
    done and the guest still ran at the end or ended at its limit, so
    that a regime that never came is a failure of W1, and the attempt is
    not made again (the 17th commit). In this range the reading changes
    no verdict of a gate, since an unmet attempt fails its row either
    way.
42. **A departure.** Five rows' declarations are mended in the 17th
    commit by reading the code alone, since this range builds no test
    image and runs no test row: the control of a state outside the
    derived mappings (the fourteen words of its two extents that a
    fourth state adds); the order's control (two alternatives, W2 with
    W3 and W2 alone); the leaves' and the rights' controls (the fault
    of either access; the step after the failing one asked, or
    served); and the position's control (two further landings at hart
    0's check of a denial record). As first declared each was too
    narrow, so that a correct run could fail it and no wrong run could
    pass it. A sixth row, of a hart that records without installing,
    declares W1 beside W2, which the judge finds there from the 17th
    commit on. **One of the five stays uncertain:** by the guests' pace
    and the length of a give's overlap with the withdrawal after it, a
    run of the order's control may show W2 with W3, W2 alone, or
    neither, and the last, which no alternative admits, fails the row,
    as a control that did not show its defect should. The owner
    session's answer to the round had W2 as sure; the coding
    sub-agent's reading of the pace corrected it. The range that
    builds and runs the rows measures the three outcomes first, and
    shows the five rows or corrects them (the MVP README's open item
    184, which counts all six).

#### The model

43. A fill's label names the page and the right that it adds, and every
    word of a statement, the atomic model, and the one fixed function
    are in the model's first module. The gate's text checker has a rule
    beyond the design's eighteen (no name declared twice), and its PASS
    line gives its counts in stage 1's form.
44. `no_guest_step_during_a_step` holds by the model's own rule for an
    access, which needs the guest's hart in its guest: the design fixed
    that restatement of Model 0.2's `pre_fence_target_entry_denied`. In
    the monitor, the fact is that a step runs in HS mode.
45. The premises are dropped where the proofs did not need them: four
    claims hold without a well-formed scenario, and six without the
    fence half of the honest model. `step_progress` names the two causes
    of the failure that 4.14 allows (a write of `hgatp` that did not
    take; a request for a state that the states page refuses, which no
    well-formed scenario has), and `changes_complete` names the state
    reached.
46. The design's second target is two theorems, `atomic_accesses` and
    `each_change_at_one_step`. The second is stronger than first
    planned: a step moves what the fixed function reads if and only if
    it is the control hart's step at a change's point, and then by that
    one change; the control hart's own word for the state reached moves
    only at the taking of a change's last record; and this holds whether
    or not a hart may skip its fence.
47. Two premises that the claims keep, that the control hart writes only
    the requests that 4.5 asks for and that a hart makes its fence, are
    each shown needed by controls on `remap` in the variant that drops
    it: nine controls for the first and five for the second, which with
    the 19 claims and `remap`'s three statements make 36 theorems. The
    third, a well-formed scenario, cannot be so shown on `remap`, which
    is one; the design's fact F-32 counts the trial's model's failing
    statements in each variant (three, and two), and the build's
    controls add to it.
48. Model 0.3's gate does not take `remap`: its instances are fixed as
    two-guests, te-poc, anchor, and io-service, and the model of the
    protocol is the new modules, as the design has it.

#### The litmus tool

49. **For his decision.** M1 to M5 and their twelve controls are written
    and run in M16-3e in scratch, with the record derived in place, and
    committed with their excerpts and the record's rows at M16-4's
    candidate, from his signed commit: a departure from 7.1's letter.
    The tool's self-test, which `check` runs, requires each test's cited
    digest in the record, which is derived only there.
50. The suite's last line gains a field, `controls=`, so the verifier's
    litmus line will differ in form from the M15 candidate's record,
    with no verdict changed; a tree that holds L1 to L5 alone prints
    `BE_MVP_LITMUS: PASS premises=5 controls=0 never=5 sometimes=0
    not_run=0`. On the M15 candidate's monitors the old and the new tool
    print the same `--check-sequences` line, and the new tool's
    `--write` gives the committed record again in every row, three
    header comment lines apart (a scratch check of the owner
    session's).
51. Three tracked inputs reach the monitors' bytes with no pin among the
    litmus tool's inputs (`bringup/k3-b1/src/b1-handoff.S`, compiled in;
    `mvp/tools/gen-partition.py`, by the partition identity header; and
    `mvp/tools/gen-payload.py`, by the payload header), which is older
    than `remap` and true of the accepted two-guests set: the tool's
    guard at `--write` does not see a change of them, and
    `--check-sequences` does, since the record holds each ELF's digest.
    This range changes `gen-partition.py`, for a v5 scenario alone:
    every other scenario's partition trees are equal in each whole
    check ("The outputs compared", above). It is the MVP README's open
    item 174.

#### The limits

52. The design's 7.4 names "the rows" among what the harness counts, and
    counts "as the M15 design counts", which put scenario data,
    io-service's declaration among it, apart; so `remap`'s declaration
    is counted apart too. The harness stands at 2,942 at the 16th commit
    and passes 3,000 at the 17th (3,541); with the declaration it would
    stand at 4,813 at the 16th and at 5,627 at the 22nd, under the
    6,000 in force.
53. The review round's fixes brought the harness past the 3,000 then in
    force before the responsible human re-set it, because the owner
    session's bound for one coding sub-agent's fixes did not count the
    others' fixes, an error of its own bookkeeping. The fixes are
    corrections that the round found, two of them its blockers, and a
    limit is never a cut to the work; the range was not proposed before
    he re-set the limit to 6,000 on 2026-12-05. The judge's own round's
    fixes, made after that, bring the harness to 3,541 at the 17th
    commit.
54. The counts here are one diff from the range's base, as 7.4 counts,
    where the build kept its own stops, 100 lines under each limit, by
    running sums that count twice the lines that a later commit rewrote,
    and so were the stricter. While the harness's limit was with the
    responsible human, the owner session let the judge's commits pass
    its own stop by a few lines, under the limit itself.
55. The monitor's kind did not pass the design's 1,300 (1,166 at the
    tip), so no commit message states the 1,500 that the responsible
    human set on 2026-12-04; this record does.

#### The checks

56. On 2026-12-04 at 11:31Z a host test of the owner session's, run in a
    fresh clone with no local copy of the pinned sources, had the
    build's fetcher fetch the pinned Linux `v7.2` and the guest's
    userland sources from their public sites. It was stopped after about
    four minutes, and nothing of it was used.
57. A mutation of C that a host test must catch is built with GCC and
    with Clang alike, since a reader with its limit off by one failed
    its test under GCC and passed under Clang.
58. `./be model-check` runs its gates in a clean environment of its own,
    so a caller's setting that keeps npm offline does not reach the
    gate's `npm ci`, which with a cold cache fetches the lockfile's
    packages, each checked by its integrity, from the registry. For a
    later sweep, not M16's: `be` and the root Makefile are accepted
    files with acceptance pins, which M16 does not touch.
59. A slip: four development model checks on 2026-12-04 ran the npm step
    without the offline setting; each filled from the local cache in
    seconds, and whether npm asked its registry anything is not
    recorded. The model checks of record ran the step the same way,
    since the gate drops the caller's setting: at each, `npm ci` added
    its 128 packages in two seconds or less, by its own line (`652ms` at
    the least, `2s` at the most), and whether it asked its registry
    anything is not recorded there either.
60. The scratch monitors built before the first scratch boot were linked
    with io-service's configuration as a stand-in, so each would have
    failed closed at sealing if booted; no result rests on a boot of
    them, since the comparisons of their code, the image checker's cases
    on them, and the fitting of the litmus tests read their code alone.
    The scratch boot of 2026-12-04 (a boundary-off test image, te-poc's
    firmware tree as a stand-in; two runs) is scratch, and no evidence.
61. On the consoles of a scratch boot with the boundary on (GCC twice,
    Smepmp, Clang), the capture checker with the generated expectation
    passed every control line, the states' `:03` lines, each guest's
    lines, the round lines, the `:21` and DENY rules, the counters, and
    the exits, leaving three findings, each of an input of the
    measurement log that the probe did not give; the judge passed with
    the same expectation. It is scratch, and no evidence: the runs of
    record are the build's rows'.
62. A timing-sensitive row of M15 failed once under load on a
    development host ("The checks at this range", above).

#### The landing

63. **The order** ("The commits", above): the guest's roles first, the
    protocol's header before the scenario's tools, the review's fixes
    right after each package, and M16-3d's switches and judge among
    M16-3c's commits, with two later commits of M16-3d's judge in this
    range.
64. **Steps folded.** 70 working commits, and one patch of comment lines
    of the owner session's, land as the 22 code commits (the 17th alone
    holds twenty: the first round's fixes, and then the judge's own
    round's), without the working commits that moved the ledger's pins
    alone or that handed one coding sub-agent's work to another. A
    comparison of each landed commit's tree with the working commits'
    final files, and of the claim ledger with its pins and notes, passed
    on 2026-12-05 (the owner session's comparison; the working commits
    are not on the public line).
65. **The claim ledger's notes** gain a sentence for each pin that a
    commit moves, in that commit, and keep their earlier text: 34 pins,
    of 15 files, move 64 times.
66. **The review's fixes are not folded back** into the commits that
    they correct, so the trees of the 11th to the 16th commits hold
    comments of the judge that cite working documents of the build,
    which are not in the repository. The 17th replaces each with a
    citation of the design or of the file that defines the thing, and no
    rule of the text checks reads such a citation.
67. **Comments made true at the landing**, found by the landing's fact
    checks of the messages and not by the review round: two comments
    that said that a checker reads the test images' mask or each
    switch's bit, and the bundle's tool's list of scenarios (the 17th
    commit); a comment of `mvp/tools.mk` on what the litmus runner's
    self-test reads (the 22nd); and the guest program's opening comment
    (the 1st; reading 10).
68. Some scratch commits were made with the responsible human as their
    committer, by the environment's settings; none was pushed, each was
    made again with the scratch identity, and the landed commits are
    composed afresh.
69. The design's 7.1 exit for M16-3c asks for a report that lists each
    reader of a VS domain's mappings with the copy that covers it; no
    report of the build held it, the owner session's reviews had not
    asked for it, and the landing's reading found the gap. The list is
    above.
70. **Open items of the MVP README** that this range adds, 173 to 185:
    the litmus record, stale until M16-4's candidate (173); three
    inputs of the monitors' bytes outside the litmus tool's (174;
    reading 51); an unmet attempt, which fails its run and is not made
    again (175; reading 40); M15's boundary-off switch, which no object
    refuses outside its test images (176); the eight keys that no
    checker reads (177; reading 36); the image checker's placement
    rule, which has no failing case of its own (178); a merged
    constant under Clang (179; reading 23); the log's self-test on
    `remap` (180); `remap-records` in a build without `remap` (181;
    reading 7); an empty record of four older judges (182); `budgets`,
    which measures neither io-service's images nor `remap`'s (183);
    six test rows last changed by reading the code alone (184; reading
    42); and what the rest of M16-3d and M16-3e owe (185).

### What this range does not show

- Of the design's section 5, only `remap`'s own runs, judged by its
  witnesses (5.2), run in this range: no test image is built, no test
  row runs, no hostile-monitor image of `remap` is generated, and the
  counter of 4.18 is not written. The rows' declaration is read by the
  judge's self-test alone.
- Nothing ran on a board.
- What no run under the pinned emulator can show (the design's 5.4, and
  its facts F-1 and F-2): that the fence is needed, that its operands
  are wide enough, that an absence is not cached, or that the readback
  of a write that takes matters.
- The orders that no accepted premise states (the design's O1, O2, O3,
  and O5): their litmus tests, M1 to M5 and their controls, are not in
  the tree (reading 49), so no record here shows them on the compiled
  sequences.
- The model's 36 theorems are statements about the abstract model
  alone, not about the monitor's code or a compiled image; `remap`'s
  are about the scenario's declaration, not about its images.
- Stage 1 is not asserted of `remap`'s images (6.3, condition 2).
- The litmus record is stale until M16-4's candidate: its sequences
  check fails at the range's commits on its two ELF lines.
- An attempt of `remap`'s rows whose guest made no access before the
  first change fails its row, and is not made again (reading 40).
- The device side is specified and not built; a change while a VS
  domain is paused or terminated is not tested, since `remap` grants no
  management request; and an access to a withdrawn page from VS mode,
  by a guest's kernel, is shown by reading alone (the design's fact
  F-20).

## The rest of M16-3d: the second range

### Outcome first

The package's exit (the design's 7.1), and what of it this range holds
at its last code commit:

- **M16-3d, the tests.** Exit: "Each test passes; each control that can
  fail fails; each that cannot is run and recorded as such". The first
  range holds the test switches, the judge with the oracle's reads, and
  the rows' declaration, `mvp/scenarios/remap/tests.json` (39 rows: 14
  tests, 18 controls, four hostile-monitor rows, and three
  boundary-off copies of those). This range holds the rest:
  - the test images: for each row, GCC alone, the device trees of the
    VS domains whose guests the row gives arguments, its header, its
    monitor with `BE_MVP_REMAP_TEST`, a define for each of its
    switches, and their bits as its mask, a hooked row's hook, its boot
    image, and an expectation and a reference for each log run class
    that its ends admit (the 7th commit);
  - their check: the image checker on each test image, with its
    objects, and its mutation test on six rows (the 5th, the 7th, and
    the 12th commits);
  - the hostile-monitor images: `h-extent-c`, `h-extent-g0`, and
    `h-extent-g1` each hook one hart's HS-mode code to make four 8-byte
    stores into the two changed VS domains' extents (into each states
    page, past its slots, and into each further root 1's entry for a
    GiB that no window uses), each to be denied under the boundary;
    each has a boundary-off copy, built with the confine's stand-in,
    where each store must land (the 1st and the 7th);
  - their runs: `check` runs every row under QEMU, 44 runs (each row on
    `k3-like`, and five also on `k3-like-smepmp`), each judged by the
    capture checker under the end that its console shows and by the
    judge with its row; an attempt that both call `UNMET`, every other
    record of it passing, is made again within the harness's bound, as
    the design's 4.10 has it (the 4th, the 7th, and the 12th);
  - the counter of 4.18, which writes, from a check's passing runs of
    every row and of `remap`'s own three,
    `BE_MVP_REMAP_COUNTS: changes=9 failures=9`: three changes in each
    of `remap`'s own runs, and one failure for each test of the nine
    pairs of tests and controls that the list of 5.3's cases gives (the
    3rd, and the 12th);
  - that list, `mvp/tests/remap-cases.json`, one entry for each row of
    5.3's table, to which every read of the declaration is held: each
    row's cases and, from the 12th commit, each row's switches (the
    2nd, and the 12th);
  - the evidence bundle's part: the test images in its manifest, the
    test rows' runs under `qemu/remap-tests/`, the test images' check,
    and the counts' record, whose lines the bundle derives again from
    its own runs (the 11th, and the 12th).

  The three controls that this emulator cannot make fail (the design's
  5.4: the fence, its operands, and the readback) are built, checked,
  and run with the rest, each declared to end by its changes with no
  finding (reading 4, below).

  What the runs show: in each whole check from the 7th commit on, the
  7th to the 12th and the one among the 13th commit's gates, the image
  checker passed each of the 39 rows' images, one line for each, and
  rejected every mutation of each mutated row (four rows to the 11th
  commit: `c-order` 186, `c-fence` 189, `c-bound` 186, and
  `h-extent-c-off` 5; six from the 12th, with `c-fence` 190, and
  `c-fence-addr` 190 and `c-readback` 189); the test rows ran 44 runs in
  44 attempts, none unmet; and the counts' line was
  `changes=9 failures=11` to the 11th commit and `changes=9 failures=9`
  from the 12th (reading 6). At the 13th commit, whose runs' records the
  owner session read, each run's pair of verdicts, the judge's and the
  capture checker's, was PASS, PASS; the alternatives held as readings 7
  and 8 tell; each hooked run's M-mode counts for its hooked hart were
  the declarations' sums (`pmp_faults` 4, `blocked_calls` 0,
  `failed_calls` 0, on both machine rows); and in each boundary-off copy
  each of its four stores landed.
- **M16-3e, the model and the litmus tests.** Nothing of it changes in
  this range: no file under `model/` changes, and the litmus tests M1
  to M5, with their controls and `remap`'s excerpts, come with M16-4's
  candidate (the first range's reading 49).
- **M16-3f, the re-proof and the gates,** is not begun as a package. No
  point of 7.2 falls in this range ("The re-proof points", below).

Beyond M16-3d's own work, the range mends two things of the build: the
scenario generator's self-test of a v5 scenario now fails unless the
measurement log's checks ran on its image (the 8th commit; the MVP
README's open item 180); and the CHERI check sets aside the test rows'
images of a committed record before it compares the record with its
plain reference build (the 9th; reading 23, below).

### The commits

The range is 14 commits over `bbafea38`, the public `main` of
2026-12-06 (the M18 plan's commit): twelve that change code, the
words, and this record. It was composed and checked over `43a41906`,
the `main` before it; `bbafea38` changes five planning pages and
nothing that the range changes, so the tree of each of the first 13
commits is the one checked, with those five pages ("The checks at
this range", below).
The twelve are M16-3d's, but for the two mends above. Their order:

- The tools come before the build's rows, which call each of them: the
  hostile-monitor tables' generator (the 1st); the judge's commands
  that take a test row by its name and make each row's inputs, with the
  list of 5.3's cases (the 2nd); the counter (the 3rd); the capture
  checker's rules for a test row and for an unmet guest (the 4th); and
  the image checker's rules for a test image (the 5th). The 7th makes
  the build's rows, and from it `check` builds, checks, runs, and
  counts every row.
- The order's control is held (the 6th) before the build's rows, so
  that `c-order`'s test image is built held from the first.
- The fix of the first runs' finding in the image checker (a test image
  without `remap_bound`) is folded into the 5th commit, the image
  checker's, since the 7th commit's `check` checks every row's image.
- The correction of one word of the rows' declaration, which
  development checks found after the review round, is folded into the
  7th commit, the first whose `check` runs the rows (reading 29), and so
  is the mend of one control's test code, which a check of the 8th
  commit then found (reading 30).
- The generator's self-test (the 8th), the CHERI check's comparison
  (the 9th), a case of the capture checker (the 10th), and the bundle
  (the 11th) follow the rows.
- The review round's fixes come last, in one commit (the 12th), but for
  those two folds.

| # | Commit |
| --- | --- |
| 1 | mvp: remap's hostile-monitor tables in gen-breach.py (M16-3d) |
| 2 | mvp: remap's judge takes its test rows and makes their inputs (M16-3d) |
| 3 | mvp: the counts of remap's tested changes and failures (M16-3d) |
| 4 | mvp: the capture checker's test rows and unmet guests (M16-3d) |
| 5 | mvp: the image checker's remap test images (M16-3d) |
| 6 | mvp: c-order's held step, under GIVE_FIRST alone (M16-3d) |
| 7 | mvp: build, check, run, and count remap's test rows (M16-3d) |
| 8 | mvp: remap's scenario self-test requires its log's checks (M16-3d) |
| 9 | mvp: the CHERI check sets a record's test-row images aside (M16-3d) |
| 10 | mvp: the capture checker's case of an UNMET run's log export (M16-3d) |
| 11 | mvp: remap's test suite, its counts, and UNMET in the bundle (M16-3d) |
| 12 | mvp: the fixes of the second range's review (M16-3d) |
| 13 | mvp: the words of M16's second range: README, guide, and disclosure |
| 14 | planning: M16's evidence record, its second range |

The twelve code commits fold 39 working commits, three of them the
owner session's own (the bundle's self-test list, given each row's
switches; the correction of `c-position-unaligned`'s declaration; and
the mend of `c-record`'s test code); the working commits that moved the
claim ledger's pins alone, and three scratch commits of the pins (at
the join of two coding sub-agents' work, after the review's fixes, and
after the mend), are not landed (reading 26). Each commit refreshes the
ledger's pins of the pinned files that it changes: at each of the
range's commits, each of the ledger's 277 pins is its file's SHA-256,
and 23 of them, of seven files, move 38 times in all, each move's
commit appending a sentence to that pin's note and keeping its earlier
text.

### The re-proof points

The design's 7.2 places none in this range. It asks for `./be
model-check`, with stage 1's readings gate, "at the ends of M16-3a,
M16-3c, and M16-3e, and at the candidate"; for `verify` with every
suite "At the end of M16-3c"; and for the target digests and the
litmus record to be "derived again once, at M16-4's candidate, from the
responsible human's last signed commit", where "`verify` then runs as
one of the gates". So `verify` is not run in this range. `./be
model-check` runs at each code commit all the same, after its whole
check ("The checks at this range", below).

- **The paths that the proofs' records bind** (the litmus tool's
  inputs: `mvp/src`, `mvp/Makefile`, `mvp/scenarios`, the scenario
  generator, the device-tree generator, the policy checker, the port
  tool, the tool lock, `mvp/guest`, and `bringup/k3-b2`) change at
  seven of the twelve commits:
  - the 1st: `mvp/scenarios/remap/breach.json` and
    `breach-control.json`, new;
  - the 2nd: `mvp/scenarios/remap/tests.json` (two controls name a
    capture finding that their runs must show), and one comment of
    `mvp/src/mvp-remap.h`;
  - the 5th: comments of `mvp/src/mvp-remap.h` and
    `mvp/src/mvp-runtime.c`;
  - the 6th: `mvp/src/mvp-runtime.c`, where each added line is inside
    a block of `#if defined(BE_MVP_REMAP_TEST_GIVE_FIRST)` or is one of
    that block's own directives, and the one changed line is a comment
    inside such a block;
  - the 7th: `mvp/Makefile` (the test rows' rules, a comment, and
    `check`'s prerequisites), one word of
    `mvp/scenarios/remap/tests.json` (reading 29), and
    `mvp/src/mvp-hartmain.c`, where the one moved store is inside a
    block of `#if defined(BE_MVP_REMAP_TEST_NO_TAKE_NUMBER_CHECK)` or
    of its negation, and the serve's opening comment gains a clause
    (reading 30);
  - the 8th: `mvp/tools/gen-scenario.py`'s self-test;
  - the 12th: `mvp/Makefile` (two rows more in the image checker's
    mutation test, and its comment).

  None of the 13 files that M8's target digests pin changes, nor the
  flags that they record, nor any file under `mvp/verify/`, `model/`,
  `mvp/guest/`, or `bringup/`.
- **Stage 1's citations.** Of the functions that stage 1 cites, one
  changes in text in this range: `control_loop` in `mvp-runtime.c`, at
  the 6th commit, each added line inside a block of
  `#if defined(BE_MVP_REMAP_TEST_GIVE_FIRST)`, or one of its directives,
  within `#if defined(BE_MVP_REMAP)`. The 5th commit's change of that
  file is a comment beside `be_mvp_remap_test`, which stage 1 does not
  cite, and keeps the file's line count. So each reading stands for
  every image built without the define, as in the first range, and stage
  1 is not asserted of `remap`'s images (6.3, condition 2). Model 0.3's
  citations, and the protocol's modules', name no file that the range
  changes. Stage 1's gate in each model check of record:
  `theorems=26 assumptions_closed=26 citations=100` in each, as at the
  range's base.
- **The records.** The litmus record and the target digests are derived
  again once, at M16-4's candidate (7.2). The range changes the litmus
  tool's inputs again, in `remap`'s test images and in comments, so the
  MVP README's open item 173 still says that the record is stale until
  the candidate.

### The soft limits

The responsible human re-set the harness's limit a third time on
2026-12-06, to 9,000 (6,000 before), before the range passed 6,000. The
other limits stand as the first range's record gives them. At this
range's last code commit, counted by one diff from the build's base, as
the design's 7.4 counts:

| Kind | Soft limit | Lines |
| --- | --- | --- |
| The monitor (`mvp/src`), with the test images' switches | 1,500 (the design's 1,300) | 1,194 |
| M-mode code | 0 | 0 |
| The generators: the scenario generator's schema and checks, the identity's keys, the partition tool's extents, the device trees | 1,200 (the design's 800) | 1,061 |
| The harness: the judge, the oracle's reads, the checkers' rules, the counter, and the rows (their declaration counted apart, below) | 9,000 (the design's 2,200; 3,000 from 2026-12-04; 6,000 from 2026-12-05) | 6,983 |
| The guest: the role program | 400 | 368 |
| The model: the protocol's modules and their gate script | 5,000 | 3,165 |
| The litmus tests and the tool's change | 1,200 | 507 |

The 7th commit passes the 6,000 that was in force before 2026-12-06
(the harness at 6,185), and its message says so, with the limit as
re-set. No other kind passed a limit in this range (reading 25). The
counts at each commit:

- the harness: 3,664 at the 1st, 4,814 at the 2nd, 5,004 at the 3rd,
  5,544 at the 4th, 5,831 at the 5th and the 6th, 6,185 at the 7th and
  the 8th, 6,286 at the 9th, 6,292 at the 10th, 6,699 at the 11th, and
  6,983 at the 12th (3,544 at the range's base);
- the monitor: 1,166 to the 5th, 1,189 at the 6th (the hold), and
  1,194 from the 7th (reading 30);
- the generators: 1,059 to the 7th, and 1,061 from the 8th;
- the guest, 368, and the litmus kind, 507, throughout.

The range's pieces came in at about twice their estimates: each rule of
a test tool has a case of its self-test that fails without it, and those
cases are most of the lines. No case or check was cut to fit a limit.
Scenario data, pins, fixtures, and the claim ledger are counted apart,
as in the first range: among them the rows' declaration (2,083 lines of
JSON at the range's base, 2,097 from the 2nd commit) and `remap`'s two
hostile-monitor declarations (29 and 30 lines, from the 1st). With the
rows' declaration, as the first range's record also gave it, the harness
would stand at 8,796 at the 11th commit and at 9,080 at the 12th, past
the 9,000 in force. By the first range's reading 52, which counts the
declaration apart, that passes no limit; this range keeps that reading,
and its packet tells the responsible human of both figures. The list of
5.3's cases, under `mvp/tests/`, is counted in the harness.

### The checks at this range

On the workstation, on 2026-12-06, from 03:54Z to 20:27Z: each check
from a clean clone of its commit as composed, under a umask of 022 and
with no compiler cache, up to three at a time, each on a set of eight
CPUs of its own (0 to 7, 8 to 15, or 24 to 31). The range was composed
and checked over `43a41906`, and its final commits are made over
`bbafea38`, the M18 plan's commit, which the public `main` gained while
the range was checked: each of the first 13 final commits has the tree
of the commit checked, with the five planning pages that `bbafea38`
changes, which the claim ledger does not pin; only its message, its
author, and its committer differ besides. Two changes moved into the 7th
commit, the first whose check runs the test rows, after checks had
begun: reading 29's correction, which changed the trees of the 7th to
the 11th commits, and reading 30's mend, which changed those of the 7th
to the 12th. Each commit whose tree changed was checked again, and its
earlier checks are kept and are no record: of the 7th to the 11th as
first composed, four passed and the 8th's failed in reading 29's run;
with the correction in the 7th, the 7th's, 9th's, and 11th's passed, the
8th's failed in reading 30's run, and the 10th's was stopped when the
mend was made; and the 12th's two (as first composed, without the
correction, from 03:54Z to 05:18Z, and with it) passed. The gates ran
four times: at the 13th commit as first composed, stopped 37 minutes in,
before any of them had ended; with reading 29's correction in the 12th
commit, in full, each passing, and no record; with it in the 7th, in
full, each passing, and no record; and at the 13th commit as it stands,
the record.

- **At each of the twelve code commits**: one whole `./mvp/mvp check`,
  and then `./be model-check`. Each changes files under `mvp/`, so each
  has a whole check:

  | Commit | CPUs; from, to (UTC) | QEMU runs in attempts | The device path's test runs in attempts | `remap`'s test rows: runs in attempts; the counts' line | `./be model-check` |
  | --- | --- | --- | --- | --- | --- |
  | 1st | 24 to 31; 03:54Z, 05:29Z | 124 in 132 | 132 in 132 | not built yet | passed (544 s) |
  | 2nd | 24 to 31; 05:30Z, 07:05Z | 124 in 127 | 132 in 132 | not built yet | passed (511 s) |
  | 3rd | 24 to 31; 07:05Z, 08:39Z | 124 in 128 | 132 in 132 | not built yet | passed (525 s) |
  | 4th | 24 to 31; 08:39Z, 10:14Z | 124 in 130 | 132 in 132 | not built yet | passed (519 s) |
  | 5th | 24 to 31; 10:14Z, 11:50Z | 124 in 130 | 132 in 132 | not built yet | passed (549 s) |
  | 6th | 0 to 7; 10:27Z, 11:39Z | 124 in 135 | 132 in 132 | not built yet | passed (323 s) |
  | 7th | 8 to 15; 15:38Z, 17:02Z | 124 in 133 | 132 in 132 | 44 in 44; `changes=9 failures=11` | passed (330 s) |
  | 8th | 24 to 31; 15:38Z, 17:27Z | 124 in 129 | 132 in 132 | 44 in 44; `changes=9 failures=11` | passed (525 s) |
  | 9th | 8 to 15; 17:02Z, 18:26Z | 124 in 134 | 132 in 132 | 44 in 44; `changes=9 failures=11` | passed (327 s) |
  | 10th | 24 to 31; 17:27Z, 19:16Z | 124 in 136 | 132 in 132 | 44 in 44; `changes=9 failures=11` | passed (535 s) |
  | 11th | 8 to 15; 18:26Z, 19:49Z | 124 in 131 | 132 in 132 | 44 in 44; `changes=9 failures=11` | passed (324 s) |
  | 12th | 0 to 7; 19:05Z, 20:27Z | 124 in 136 | 132 in 132 | 44 in 44; `changes=9 failures=9` | passed (288 s) |

  In each whole check the tool lock passed inside it
  (`roles=33 closure=259`); the six sessions passed, each at its first
  attempt; the twins' step passed its three rows; `remap`'s own three
  rows each passed at its first attempt; no attempt of a test row was
  unmet; each refused attempt (the table's attempts beyond its runs) was
  the firmware's boot on a domain hart in a run without the boundary,
  made again within the harness's bound, since a run under the boundary
  has one attempt; the image checkers rejected every mutation, 161, 165,
  176, and 208 on the accepted images, as at the range's base, 180 on
  `remap`'s own to the 4th commit and 184 from the 5th, whose four
  further cases reading 17 tells, and, from the 7th commit, each mutated
  test row's (above); the counts' line was `changes=9 failures=11` from
  the 7th commit to the 11th and `changes=9 failures=9` from the 12th
  (reading 6); the claim ledger's check passed with 27 checks and 61
  claims; and each model check gave stage 1's, the policy layer's, Model
  0.3's, and the protocol's gates' lines as at the range's base.
- **At the 13th commit**, the words', whose tree differs from the 12th's
  in `mvp/README.md`, `mvp/docs/guide.md`, and
  `mvp/docs/ai-assistance.md` alone, the gates of the design's 7.3 but
  `verify` (above): on 2026-12-06, one after another on CPUs 0 to 7,
  from 15:38Z to 19:04Z, each passed. The whole check (15:38Z to 16:57Z,
  4,724 s): 124 QEMU runs in 138 attempts (the 14 refused were boots on
  a domain hart in runs without the boundary), the device path's 132
  test runs in 132 attempts, the test rows' 44 runs in 44 attempts with
  no unmet attempt, `BE_MVP_REMAP_COUNTS: changes=9 failures=9`, and the
  bundle with `files=2468 images=1944`. The board's build gate (27 s;
  `BE_MVP_K3_GATE: PASS steps=9 images=38`); the U-Boot rehearsal (316
  s; 7 cases in 7 attempts); `kernel-repro` (80 s; 28 outputs
  identical); `./be model-check` (335 s; the protocol's gate
  `modules=9 statements=163 lemmas=127 theorems=36
  assumptions_closed=36`, and stage 1's, the policy layer's, and Model
  0.3's lines as at the range's base); `./mvp/mvp evaluate` (4,886 s;
  `images=1944 same=1944 differing=0`, the test images among them); the
  model's evaluator (331 s); and the CHERI check, in a clone of its own
  (1,642 s; its 234 plain images each equal to the reference build's,
  and `records=none`).
- **The outputs compared.** Each whole check's bundle lists its outputs
  with their SHA-256. From the first range's last whole check (the one
  among its gates, at its words' commit) to this range's 1st commit's,
  from each commit's whole check to the next one's, and from the 12th's
  to the whole check among the 13th commit's gates, each
  path-independent output that both list (the flat and boot images, the
  device trees, and the guest's files: 723, and 840 from the 11th
  commit) is equal byte for byte. The one exception is as designed: the
  11th commit's check lists 117 more than the 10th's, the test images'
  flat images and their two boot images each, which its bundle joins. So
  every output of an accepted scenario, and `remap`'s own, is byte for
  byte the same from the first range's last check to this range's last:
  the commits that change the monitor's sources do so in comments (the
  2nd and the 5th) and under `GIVE_FIRST` alone (the 6th), and the
  scenario's tools change no accepted scenario's output; from the 11th
  commit each check lists the test images' outputs besides. The ELF
  files, and the tables and records that bind their digests, name each
  clone's directory, and are not compared.
- **The text checks**: the release clone's code check (the claim
  ledger's check, lint, the tool lock, the release scan, the text check
  of the lines that the commit adds and of its message, and the
  publication gate's audit) at each of the 13 commits that change code
  or words, each against its own parent; and its plan check of this
  record's commit (the documentation's source and site checks, the
  ledger's check, lint, the release scan, the text check, and the gate's
  audit). Each passed on the commits as composed (the 7th to the 13th
  again after each of the two changes moved into the 7th), and again on
  the final commits before the range was proposed.
- **Development checks**, before the checks of record; no record rests
  on them, and their logs are not in the tree. Each ran on the
  workstation, but for the last:
  - **The first batch**, on 2026-12-06, at the range's content as the
    review round read it (the content of the 1st to the 5th commits,
    without the 5th's fix of the first runs' finding, and of the 7th
    to the 11th), from the review round's end, each step alone on CPUs
    0 to 7:
    - every test image built and each budget passed (41 images: the 39
      rows' and `remap`'s own two); the image check failed at
      `c-bound`, the first runs' finding (reading 16), so the rows
      after it were not checked (02:16:00Z to 02:18:54Z);
    - `c-order`, 30 single attempts, 20 on `k3-like` and 10 on
      `k3-like-smepmp`: 17 showed the findings `w2` and `w3`, 8 `w2`
      alone, and 5 neither, which its judge failed and the capture
      checker passed (02:20:44Z to 02:28:24Z; reading 2);
    - `c-position-below`, `c-leaves`, `c-rights`, `c-outside`, and
      `h-record`, 22 runs, each passed by both checkers:
      `c-position-below` ended by its changes in six, and in two at
      hart 0's refusal of a DENIAL record of VS domain 1 (its
      alternative `ring-c1`), each judged against its run class's
      reference; in each of `c-leaves`'s four the first change's
      second step was asked and not served, and each ended at the
      load's guest-page fault (cause `0x15`); `c-rights`'s was asked in
      three and served in one; and each of `h-record`'s four, on both
      machines, showed the findings `w1` and `w2` (02:30:24Z to
      02:35:14Z);
    - `c-fence`, `c-fence-addr`, `c-readback`, and `c-record`, two runs
      each on `k3-like`: each passed by both checkers, and each ended by
      its changes (02:38:39Z to 02:40:41Z);
    - every other row once on each of its machines, 32 runs, each
      passed by both checkers, `t-record` among them (reading 1): the
      three rows whose runs go on to the run's own budget
      (`c-hgatp-take`, `c-bound`, and `c-ended`) ended at ticks
      `0x1000005d`, `0x1000013e`, and `0x1000083e`, past the test
      images' budget of `0x10000000`; in `c-hgatp-install` and
      `c-hgatp-take` the capture checker found the finding that each
      row names (change 1's first record holds the state at boot's
      G-stage root); each hooked run's M-mode counts equal the
      generator's sums (`pmp_faults` 4, on both machines), and in each
      boundary-off copy the four stores landed; and `t-outside`
      started no VS-domain hart, printed no guest line, and ended with
      hart 0's DETAIL `states check=2 state=3 domain=1 page=0
      value=0x3 wanted=0x1`, as its row declares, in the log run class
      `pre-measurement` (02:40:44Z to 02:47:42Z);
    - one attempt of `c-order`, and on its files a rehearsal of the
      batch's own reader of the records, held to a second reading
      written apart from it (02:47:49Z to 02:48:05Z).

    A coding sub-agent judged the batch's 93 attempts again with the
    judge as the review round's fixes left it: each verdict was the
    one recorded.
  - **Four runs of the held `c-order`**, two on each machine, one at a
    time on CPUs 24 to 27, at the first batch's content with the hold
    alone, by the coding sub-agent that wrote the hold (03:02:04Z to
    03:03:12Z): each passed by both checkers, with the findings `w2`
    and `w3` (its alternative `reader-within`). In each, hart 0 asked
    each withdrawal eight passes after the give's record, and the
    reader's eight value lines, which the finding `w2` counts, were all
    printed between change 1's give and its withdrawal's request.
  - **The joined tree**, the range's content with the review round's
    fixes and the hold, on 2026-12-06, each step alone on CPUs 0 to 7:
    every row's image passed its image check, `c-bound`'s among them,
    with 186, 190, 190, 189, 186, and 5 mutations rejected on `c-order`,
    `c-fence`, `c-fence-addr`, `c-readback`, `c-bound`, and
    `h-extent-c-off`, and each budget passed (03:11:44Z to 03:13:52Z);
    and `c-order`, 30 single attempts, each passed by both checkers,
    each with the findings `w2` and `w3` (03:14:10Z to 03:21:56Z). The
    batch's scratch run of the unmet attempt's path (`c-readback`, with
    change 1 at tick 2 in place of 256, in a copy of the tree) then
    failed at its first run, before any boot: the scenario generator's
    self-test, which is held to `remap`'s committed scenario, refused
    the copy's changed tick. The step's script now sets that one recipe
    line aside in the copy alone; its second run, on 2026-12-06 from
    04:45:20Z to 04:46:31Z, on the joined tree, built `c-readback`'s
    image with change 1 at tick 2, and ran it with three attempts
    allowed. The judge and the capture checker each called every attempt
    `UNMET`, each naming the guests of both VS domains, whose first
    rounds showed the first change's results; and the run failed, "every
    attempt unmet", as 4.10 requires. The script then stopped on a fault
    of its own in its last checks (its `awk` lines took `--` for a
    file); the owner session made those checks by hand on the run's
    files, and each held; the script is mended. The batch's last step,
    the test rows and the counts alone, would now refuse the ordinary
    suite of the first steps: every monitor's ELF changed with the hold,
    whose lines move `mvp-runtime.c`'s line numbers in the debug
    sections, and the counter binds each counted attempt to its image as
    it now is (reading 14). In its place the joined tree had one whole
    check and `./be model-check` from a clean clone: on 2026-12-06, from
    03:22:40Z to 04:44:58Z on CPUs 0 to 7, the whole check passed in
    4,605 s and `./be model-check` in 325 s, the tree clean after;
    `remap`'s three rows each passed at its first attempt; the test rows
    `runs=44 attempts=44 refused=0`, with no unmet attempt;
    `BE_MVP_REMAP_COUNTS: changes=9 failures=9`; and the bundle with
    `files=2417 images=1944`, `io_test_attempts=132`, and
    `remap_test_attempts=44`.
  - **On a second host**, on eight virtual CPUs, in the evaluator's
    image: whole checks of earlier builds of the 5th and the 7th
    commits, side by side, on 2026-12-06 from 03:17Z, whose trees differ
    from those commits' in the claim ledger's notes alone, and the 7th's
    in reading 29's word and in reading 30's mend, with its two pins.
    The 5th's passed (to 04:57Z; 1,710 outputs listed). The 7th's failed
    in one run of the 44, `c-position-unaligned`'s, the finding of
    reading 29 (to 05:08Z); in the same check `c-hgatp-install`,
    `c-leaves`, `c-position-beyond`, `c-rights`, and `t-ring` ended in
    their alternative `served`, and `c-position-below` in `changes`,
    each passed by both checkers. Then, with reading 29's correction in
    the 12th commit, a whole check of the 13th commit as then composed,
    whose tree differs from the 13th's in reading 30's mend (with the
    claim ledger's two pins of `mvp/src/mvp-hartmain.c`), the MVP
    README's open item 184, and the disclosure's section 31: from 07:03Z
    to 08:54Z, it passed: 124 QEMU runs in 135 attempts (the 11 refused
    were boundary-off boots), the device path's 132 test runs in 132
    attempts, and the test rows' 44 runs in 44 attempts, with no unmet
    attempt; `BE_MVP_REMAP_COUNTS: changes=9 failures=9`; and 1,944
    outputs listed, of which the 840 compared ("The outputs compared",
    above) each equal the outputs of the whole check among the 13th
    commit's gates. In it `c-position-unaligned` ended in its
    alternative `served`, and both checkers passed it (the judge's line
    `BE_MVP_REMAP: PASS found=given declared=given`); `c-hgatp-install`,
    `c-rights`, and `t-ring` also ended in `served`, `c-leaves` and
    `c-position-beyond` in `asked`, `c-position-below` in `changes`, and
    `c-order` in `reader-within` on both machine rows. With the
    correction in the 7th commit, a whole check of that commit as then
    composed, whose tree differs from the 7th's in reading 30's mend
    alone: from 10:53Z to 12:43Z, it passed: 124 QEMU runs in 128
    attempts (the 4 refused were boundary-off boots), the device path's
    132 test runs in 132 attempts, and the test rows' 44 runs in 44
    attempts, with no unmet attempt;
    `BE_MVP_REMAP_COUNTS: changes=9 failures=11`; and 1,710 outputs
    listed, of which the 723 compared each equal the outputs of the
    workstation's check of that commit. In it `c-position-unaligned`
    ended in its alternative `served`, and both checkers passed it (the
    judge's line `BE_MVP_REMAP: PASS found=given declared=given`);
    `c-hgatp-install`, `c-leaves`, `c-position-beyond`, `c-rights`, and
    `t-ring` also ended in `served`, `c-position-below` in `changes`,
    and `c-order` in `reader-within` on both machine rows. And, with
    reading 30's mend, a whole check of the 13th commit as it stands:
    from 15:39Z to 17:32Z, it passed: 124 QEMU runs in 130 attempts (the
    6 refused were boundary-off boots), the device path's 132 test runs
    in 132 attempts, and the test rows' 44 runs in 44 attempts, with no
    unmet attempt; `BE_MVP_REMAP_COUNTS: changes=9 failures=9`; and
    1,944 outputs listed, of which the 840 compared each equal the
    outputs of the whole check among the gates of record. In it
    `c-record` passed at its first attempt; `c-hgatp-install`,
    `c-leaves`, `c-position-beyond`, `c-rights`, and `t-ring` ended in
    `served`, `c-position-unaligned` in `asked`, `c-position-below` in
    `ring` (reading 8), and `c-order` in `reader-within` on both machine
    rows; and each of the 44 runs passed both checkers.

### The review round

- **The range's independent review round**, on 2026-12-06,
  from 02:04Z to 02:16Z, read-only, on an unlisted model,
  read the range as it then stood: the content of the 1st to the 5th
  commits, without the 5th's fix of the first runs' finding, and of the
  7th to the 11th. It read no capture of a test row: it was a reading,
  and the first batch began as it ended. Seven findings: six marked
  blockers and one major. The owner session checked each against the
  tree before it answered, and also answered the first batch's own
  finding. It was one round, and nothing was sent back to the
  reviewer. The findings, and how each was answered:
  - (blocker) A guest's early access could be made again as `UNMET`:
    both checkers called a guest unmet from its first round's results
    alone, and neither looked at when the access was made, where the
    design's 4.10 defines the case by time ("a program made no access
    before the first change"). Taken: in both checkers, a guest whose
    first load or store line comes before hart 0's first `BE_MVP:21
    REQUEST` line naming its VS domain is never unmet, and its first
    round is judged against the state at boot. Each checker has the
    reviewer's input as a case (FAIL), and the same line printed after
    the request as another (`UNMET`). What stays is reading 10.
  - (blocker) `t-record` counts an end that is not the bound. Not taken
    as a defect; a reading, put to the responsible human (reading 1).
  - (blocker) The list of 5.3's cases did not bind a control to its
    defect: a row's switches could be edited in the declaration alone.
    Taken, as major (no committed row is wrong; the rule guards a later
    edit): the list holds each row's exact switches, and every read of
    the declaration requires them (reading 12).
  - (blocker) The counter, run alone, could count an ordinary suite of
    another image. Taken, as major (under `check` the suite is that
    check's own): each counted attempt is bound to its image as it now
    is (reading 14).
  - (blocker) The bundle took a counts' record that was not whole or
    not true: it checked each present line, and not that every line
    was there, once, in its role, nor the totals. Taken: the bundle
    derives the record's lines itself and requires them in order
    (reading 15).
  - (blocker) Two indexed tests were counted without a control of their
    own. Taken: they run, and are not counted (reading 6).
  - (major) Two of the install's forms had no failing case of their own
    in the image checker's mutation test. Taken: each form's own word
    changed, on every form's row (reading 17).
  - The first batch's own finding: `c-bound`'s test image failed the
    image check (reading 16). Taken.

  The fixes were written by coding sub-agents, one commit for each
  finding but the first, which has one in each checker; the owner
  session added one of its own, which gives the bundle's self-test the
  list's switches for each of its rows. It read every line, and also
  tried four edits of its own on the judge's mended rules and five on
  the bundle's, in scratch copies, each caught by the tool's self-test.
  They join the 12th commit, but the fix of the first batch's finding,
  which joins the 5th.

### Departures and readings for review

Each is told here; the two marked **for his decision** are put to the
responsible human with this range.

#### The rows and their runs

1. **For his decision.** The design's 5.3 has, for a record for another
   request: "hart 0 does not take it, the run fails at the bound, and
   nothing is given". `t-record` ends earlier, closed: hart 0 does not
   take the record, so its copy of VS domain 1's rights stays the
   earlier state's while hart 2 has installed the new one, and hart 0
   refuses VS domain 1's next denial, which those rights do not
   explain (4.7's check). The run ends `ring`, with the DETAIL
   `domain=1 hart=2 record=9`, long before the bound, and nothing is
   given. The counter counts it as a tested failure, with its control,
   `c-record`, which ends by its changes: by 4.18, "the run ended, and
   no VS domain reached what the failed change would have given it".
   A ring that a guest fills ends with another DETAIL, which names the
   exit's cause, its registers, and the count of exits, so the row's
   declaration tells the two apart. The range's review round
   asked for the bound's end; this is not taken as a defect. The
   control `c-stale` ends the same way, for the same reason, where 5.3's
   row states no end for it. Scratch boots of the row showed this end
   twice on 2026-12-04, and the first range declared the row so; in the
   first batch the row's one run ended so, and passed. The MVP README's
   open item 187.
2. **For his decision.** `c-order`'s control is held. The first range's
   record left `c-order`'s outcomes to be measured before a remedy was
   chosen for a run that shows neither of its two alternatives (its
   reading 42). In the first batch, 5 of 30 attempts showed neither, and
   failed. The remedy taken is a hold in the control's switch: under
   `GIVE_FIRST` alone, hart 0 asks each later step of a change
   `REMAP_TEST_HOLD` (8) of its passes after the pass in which it took
   the record of the step before, so that both VS domains hold the page
   together for at least that long; the bound runs from the held step's
   request. No checker changed, and no attempt is made again for it. In
   the four runs of the held image, by the captures' times, the two VS
   domains held the page together for between 211 and 263 ms of the
   emulator's timer, where it had been between 1 and 71 ms without the
   hold; and 30 of 30 attempts of the joined tree showed the findings
   `w2` and `w3`. It is test code, compiled into `c-order`'s image
   alone: the preprocessed `mvp-runtime.c` of 110 of 111 monitors is
   unchanged, all but `c-order`'s, and of the 123 flat and boot images
   of the test rows and of `remap`'s own, only `c-order`'s three differ
   (a development check of the coding sub-agent's, read by the owner
   session). Section 8, item 2 lifts S3-C's stop (e) for "test code that
   is compiled into `remap`'s test images alone, each named in section
   5". The hold is such code, in `c-order`'s image alone, and it is not
   the control's seeded defect: it changes no check, and only delays the
   request of a later step. It is read as covered by those opening
   words, as the first range's reading 31 read the code that the list
   after the colon does not name.
3. Under `GIVE_FIRST`, a change of two steps may last up to 72 of hart
   0's passes from its first request to its last record (32, then 8,
   then 32), where hart 0's boot check and the generator require 64
   passes between the tick of such a change and the next. `c-order`'s
   changes are 128 passes apart, so nothing of its runs depends on it;
   in a scenario with closer changes under the switch, the next change
   would be asked late, and not refused.
4. The three controls that no run under this emulator can make fail
   (5.4: the fence, its operands, and the readback; `c-fence`,
   `c-fence-addr`, and `c-readback`) each declare an end by their
   changes and no finding. Each is built, its image checked with its
   install form's rules and mutations, run, and judged, and the bundle
   keeps its runs: this range reads 7.1's "each that cannot is run and
   recorded as such" so. Each such run shows nothing of the defect that
   it seeds.
5. The first control of a refused `hgatp`, `c-hgatp-install`, leaves
   hart 0's comparison of the record out too, where 5.3's control has
   "the install's readback left out" alone: the changed hart writes its
   record before its resume tail runs, and hart 0 looks at a record
   before it drains a failure, so with the readback alone left out,
   hart 0's comparison would end the run first. With both out, the
   resume tail's comparison fails the hart (the end `resume`). So each
   of the three checks is shown as the one that ends a run when the
   checks before it are out: the install's readback in `t-hgatp`, the
   resume tail's in `c-hgatp-install`, and hart 0's comparison of the
   record in `c-hgatp-resume`; with all three out, `c-hgatp-take` goes
   on to the run's own budget, with the findings `w1`, `w2`, and `w3`.
6. `t-index-four` and `t-index-ones` run and must pass, but are not
   counted: 5.3's control is "For the index that is the number of
   states" alone, and 4.18 counts a tested failure only "whose control
   shows otherwise". `t-ended-both`, which has no control, is not
   counted either. So the counter's last line is
   `BE_MVP_REMAP_COUNTS: changes=9 failures=9`; before the review
   round's answer the list's pairs gave eleven failures.
7. Five controls declare both outcomes of the first change's second
   step, hart 2's give, served or only asked (`c-hgatp-install`,
   `c-position-beyond`, `c-position-unaligned`, `c-leaves`, and
   `c-rights`): whether hart 2 serves it before hart 1's failure ends
   the run is a race between two harts. Each row declares both whole,
   and the judge names the one that held. In the first three the give is
   asked in either (the finding `given`), which is what the control of a
   tested failure has to show. The test `t-ring` declares three outcomes
   of that give, for the moment at which VS domain 0's ring fills and
   ends the run: not yet asked, asked, or served. Before the 7th commit,
   the first whose `check` runs the rows, `c-position-unaligned`'s
   `served` was declared wrong (reading 29). In the whole check among
   the gates of record, whose runs' records the owner session read,
   `c-hgatp-install` and `c-leaves` held `served`, the other three
   `asked`, and `t-ring` `served`. With the development checks, each of
   the five has shown both of its outcomes, and `c-position-unaligned`'s
   `served` passed under the corrected word on the second host, at the
   13th commit's and the 7th commit's earlier forms; `t-ring` has shown
   `served` alone, and its two other outcomes stay unshown (reading 9).
8. `c-position-below` holds four alternatives: an end by its changes
   (`changes`), and three ends at hart 0's refusal of a DENIAL record
   (`ring-c1`, `ring`, and `ring-c3`). Its runs end in two log run
   classes, so its image has a reference for each, and the capture
   checker judges each run against the reference of the class that its
   console shows. The first batch showed two of the four, `changes`
   and `ring-c1`; the whole checks among the gates' two earlier full
   runs, at the 13th commit's earlier forms (readings 29 and 30; no
   record), each showed a third, `ring-c3`, and the one among the gates
   of record `ring-c1`; and the second host's whole check of the 13th
   commit as it stands, a development check, showed the fourth,
   `ring`. Each passed both checkers.
9. An alternative that no run shows stays unshown, since a row passes
   when one holds: with the hold, `c-order`'s runs have shown its
   alternative `reader-within` (the findings `w2` and `w3`), and not
   `reader-after` (`w2` alone) (the MVP README's open item 184). One
   such alternative was wrong, `c-position-unaligned`'s `served`
   (reading 29).

#### The checkers and the judge

10. **A reading.** A guest whose first load or store line comes before
    hart 0's first `BE_MVP:21 REQUEST` line naming its VS domain is
    never unmet: hart 0 prints that line only once it has written the
    request, and it prints a guest's lines as it drains them, so the
    access was made under the state at boot. But a line printed after
    the request may report an access made before it, and such a guest
    is still read from its results: an access before the first change
    whose result is a later state's can make its attempt `UNMET`, made
    again within the harness's bound, and not failed (the MVP README's
    open item 186).
11. The design's 4.10 has a run in which a program made no access
    before the first change "not judged", and "made again within the
    harness's bound", and section 8, item 4 reads M11's rule of one
    attempt so. From this range it is so: the harness makes such an
    attempt again only where the judge and the capture checker both
    call it `UNMET`, every other record of it passing; any other
    `UNMET` of the capture checker fails the attempt; and a run whose
    every attempt is refused or unmet fails. The first range's reading
    40 and the MVP README's open item 175 are closed.
12. Every read of the declaration is held to the list of 5.3's cases:
    each row's cases, each case's rows, and, from the 12th commit, each
    row's switches as a set, so that a row's defect cannot be taken
    away by an edit of the declaration alone. A row's ends and findings
    stay in the declaration alone: they are what the runs measure, and
    the declaration is read whole at each review.
13. The capture checker keeps an `UNMET` run's log export, as a passing
    run's; the rule was so before the range, and the 10th commit gives
    it a case.
14. The counter binds each counted attempt to its image as it now is:
    its suite's row of the attempt must name the run's own boot ELF and
    that file's SHA-256. So `make -C mvp remap-test-check` alone refuses
    an ordinary suite that ran another image, and asks for it to be
    run again; under `check` the suite is that check's own.
15. The bundle derives the counts' record's lines itself, apart from
    the judge's command, from its own runs, the expectation's changes,
    and the list's pairs, and requires the record's lines to equal them,
    in order, with the totals.

#### The image checker

16. The first batch found that `c-bound`'s test image failed the case
    "the test image checked as remap's own": under its switch the
    function table refuses the missing `remap_bound` first. For a row
    whose switches take `remap_bound` away, the case now expects that
    refusal, and the marker's own rule is shown by the mutation of the
    marker's word on every mutated row. The fix is folded into the 5th
    commit.
17. The mutation test changes each install form's own word, refused by
    that form's rule, and runs on six rows (`c-order`, `c-fence`,
    `c-fence-addr`, `c-readback`, `c-bound`, and `h-extent-c-off`),
    where `c-fence`'s row alone had stood for the three forms. And the
    placement rule for `remap`'s functions has failing cases of its
    own, in the mutation test of `remap`'s images: the fence pair moved
    into the boot text, the serve into the control text, and hart 0's
    look into the VS-domain harts' text, each in the image's own
    symbols, are each refused by that rule's own text; so is a layout
    in which `remap`'s record line in a VS-domain hart's mailbox would
    end past a hostile-monitor hook's record there (the 5th commit; the
    MVP README's open item 178, closed).
18. `remap`'s test images' objects are held to the rule on merged
    sections too; other images' objects are not (the MVP README's open
    item 179).

#### The build and the bundle

19. The test images are GCC's, on `k3-like`; five rows also run on
    `k3-like-smepmp`, and Clang builds no test image (the MVP README's
    open item 188).
20. `budgets` measures `remap`'s own images and each test image; it
    still measures no image of `io-service`'s (the MVP README's open
    item 183).
21. The bundle holds the test rows' runs as it holds `io-service`'s:
    each attempt's records with its judge's, and a hooked attempt's
    hook record with its plan; no disk image and no log export. A
    `remap` judge record may end `UNMET` where its attempt is written
    so. The record tool takes the bundle unchanged but for a sentence
    of its text.
22. The scenario generator's self-test of a v5 scenario, `remap`'s,
    fails unless the measurement log's checks ran on its image; the
    other scenarios' self-tests are held by their cases' counts alone,
    as before (the MVP README's open item 180).

#### The CHERI check

23. The CHERI check compares its plain reference build with a committed
    record's images wherever the tree holds that record's candidate and
    the candidate has the reference's build inputs. Since M15's second
    range such a record lists the test rows' images, which the
    reference's build does not make, so the comparison would fail for
    such a record: a defect told to the responsible human with the first
    range's sign-off. The 9th commit sets aside a record's images under
    `gcc/io-tests/NAME/` and `gcc/remap-tests/NAME/`, and nothing wider;
    for each record that it takes, the summary says how many, and the
    self-test has cases on made-up lists. At the 13th commit the
    summary's line says `records=none`, as expected: no committed
    record's candidate has this range's build inputs. The first run in
    which the check takes a record is planned at M16-4's rehearsal, with
    its record committed.

#### The limits

24. The harness's limit was re-set to 9,000 on 2026-12-06, when the
    kind stood at 5,830 against the build's own stop of 5,900: the
    first range's 3,544, and 2,286 of this range's first pieces (the
    judge's build commands and counts, the capture checker's rules for
    a test row, and the image checker's rules for a test image). The
    range passes 6,000 at its 7th commit.
25. The monitor's kind moved twice in this range, by the hold (1,166 to
    1,189, at the 6th commit) and by reading 30's mend (to 1,194, at the
    7th), and did not pass the design's 1,300; no commit message
    states the 1,500 that the responsible human set on 2026-12-04, and
    this record does.

#### The landing

26. **Steps folded.** 39 working commits, three of them the owner
    session's own, land as the twelve code commits, without the working
    commits that moved the ledger's pins alone and without three scratch
    commits of the pins (at the join, after the review's fixes, and
    after reading 30's mend). On 2026-12-06 at 05:04Z, at 07:04Z over
    the joined branch with reading 29's correction, at 10:55Z with that
    correction in the 7th commit, and at 15:35Z with reading 30's mend
    there too, an owner's scratch tool matched each of the working
    commits (37 at first, then 38, then 39), by its change outside the
    claim ledger, with a commit of the joined branch (the one that the
    first batch checked, with the correction and then the mend added to
    it; the seven commits of it that the range does not land change the
    ledger's files alone); rebuilt
    each landed commit's tree outside the ledger by applying those
    commits in the landing's order, and found each equal; found the
    12th commit's tree equal to the joined tree outside the ledger, with
    the same pins; and found the ledger at each commit the base's but
    for its pins, each its file's SHA-256, and its notes, each the
    base's with text appended where a pin moved. Two edits of its inputs
    (the fold-back given to the 11th commit; the joined tree taken
    before the review's fixes) were each caught.
27. **The review's fixes are not folded back** into the commits that
    they correct; the fix of the first batch's finding is (the 5th
    commit), and so are reading 29's correction and reading 30's mend
    (the 7th). So the trees
    of the 2nd to the 11th commits hold the judge's, the counter's, the
    list's, and the bundle's rules as the review round found them, and
    the 12th mends them. `check` passes at each commit
    (each of the twelve whole checks in the table above passed).
28. **Open items of the MVP README** that this range adds, 186 to 188:
    an early access printed after the first request (186; reading 10);
    `t-record`'s end (187; reading 1); and the test images' toolchain
    and machines (188; reading 19). It closes 175 (reading 11) and 178
    (reading 17), and changes 173 (the record stays stale), 179
    (reading 18), 180 (reading 22), 183 (reading 20), 184 (reading 9),
    and 185 (what M16-3e owes).
29. **A row corrected after the review round.** A whole check of an
    earlier build of the 7th commit (its tree differed from the 7th
    commit's in the claim ledger's notes and in this reading's one
    word), run on a second host as a development check from 03:17Z to
    05:08Z, failed in one run, that of `c-position-unaligned`, whose
    judge found `served: g1-record-position: 0x45a1`. The row's switch,
    `POSITION_UNALIGNED`, gives each VS-domain hart's record a position
    one past its ring's published end (`src/mvp-hartmain.c`), so where
    hart 2 serves change 1's second step before hart 1's ring failure
    ends the run, VS domain 1's record position is unaligned too; the
    alternative `served` declared it `nonzero-aligned`, so every run
    that ended in it failed its row. The declaration came with M16-3's
    first range, whose `check` runs no test row; the rows join `check`
    at the 7th commit. On the second host, the same check's runs of
    `c-hgatp-install`, `c-leaves`, `c-position-beyond`, `c-rights`, and
    `t-ring` ended in `served`, and passed. The owner session read each
    switch of the eight rows that hold alternatives for the words that
    it changes, and found no other alternative that contradicts it; a
    row without alternatives is held by every run of it. It corrected
    the one word (the joined branch's `7c49aea5`) and judged that run's
    records again: with the old declaration the judge's record is the
    second host's, byte for byte; with the new it passes, in `served`;
    and the workstation's kept run of the first batch passes, in
    `asked`, with either. No case is added to the judge's self-test: one
    would need such a run's records as a fixture. The correction went to
    no second review round.

    It was first folded into the 12th commit, which was checked again
    (its earlier form's check passed, and is kept and no record); the
    gates' first run, at the earlier words' commit, was stopped 37
    minutes in, during its whole check. The 7th to the 11th commits
    then still held the old word, and their checks could pass only where
    that run ended in `asked`: the 7th's, the 9th's, the 10th's, and the
    11th's did, but at 10:44Z the 8th's failed in it, with a judge's
    record that is what the old declaration gives, byte for byte, and
    that passes, in `served`, with the new. So the correction was moved
    into the 7th commit, the first whose `check` runs the row: the 7th
    to the 11th commits were composed again, each differing from its
    earlier form in that one word alone, and checked again; the 12th's
    tree did not change, and its second check stands. The earlier forms'
    checks are kept and are no record. The gates had run in full at the
    words' commit as then composed (from 07:01Z to 10:27Z, each
    passing), and are no record either: its MVP README's open item 184
    said that no run on the workstation had ended so, which the 8th
    commit's check made untrue. The words' commit was composed again
    with that sentence corrected, and the gates ran again at it. The
    words' commit gives the case in the MVP README's open item 184 and
    in the disclosure's section 31.
30. **A control mended after the review round.** The 8th commit's second
    check, after the correction of reading 29, failed in another
    control's run, that of `c-record` (a record for another request; its
    switches `RECORD_EARLIER` and `NO_TAKE_NUMBER_CHECK`), which ended
    `ring` with the DETAIL
    `domain=0 hart=1 record check=4 number=1 value=0x0 wanted=0x1478`:
    hart 0 refused VS domain 0's first record, whose position it read as
    0, below its reader's position in that VS domain's ring. In that
    control's image hart 0 takes a record once its state is the one
    asked, without comparing its number (the seeded defect, in
    `remap_look()`), and the serve wrote the record's state first, then
    its root, its position, a fence rw, rw, and its number: so hart 0
    could read a record still being written, and here read the state and
    the root new and the position not yet written. In each of the
    eighteen other whole checks that had run the row, fifteen on the
    workstation (two of them `./mvp/mvp evaluate`'s, in its pinned
    image) and three on a second host, it had passed at its first
    attempt. In the owner session's own runs, on that check's clone,
    with a spin of 50 ms put between the stores of the root and the
    position, the row failed in each of three runs with that DETAIL,
    word for word. The mend, in that control's test code alone
    (`src/mvp-hartmain.c`, under
    `BE_MVP_REMAP_TEST_NO_TAKE_NUMBER_CHECK`): the serve writes the
    state after its fence, as the word by which hart 0 takes the record;
    the protocol's order holds in every other image. With the same spin
    the row passed in each of three runs, and without it in each of
    sixteen, eight at once. Of that build's outputs, the control's flat
    and boot images alone changed, and the test images' image check
    passed for all 39. The design's section 8, item 9, calls a control
    that does not fail where the page says that it does a stop of its
    package; the owner session read this one as a defect of the
    control's seeding, as reading 2's hold and reading 29's word are,
    and mended it: the control still leaves hart 0's comparison of the
    number out, and still has hart 0 take a record that holds an earlier
    request's number and ask for the give (5.3's row F); `t-record`, its
    test, does not change. One further reviewer, on an unlisted model,
    which had written none of it, read the mend read-only, once: one
    finding, a nit in the serve's opening comment, taken. The mend is
    folded into the 7th commit, the first whose `check` runs the row;
    the 7th to the 12th commits were composed again, each differing from
    its earlier form in that file and in the claim ledger's two pins of
    it with their notes, and checked again, and so were the words'
    commit (its disclosure's section 31) and the gates. The earlier
    forms' checks, and the gates' second run at the earlier words'
    commit (from 11:39Z to 15:08Z, each gate passing), are kept and are
    no record.

### What this range does not show

- Nothing ran on a board.
- What no run under the pinned emulator can show (the design's 5.4,
  and its facts F-1 and F-2): that the fence is needed, that its
  operands are wide enough, that an absence is not cached, or that the
  readback of a write that takes matters. The three controls of those
  defects run, and show nothing of them (reading 4).
- An alternative of a row that no run shows (reading 9).
- `t-record`'s end at the bound, which 5.3's row names: the row ends
  earlier, at hart 0's refusal of a ring record (reading 1).
- That an access made before the first change, whose line is printed
  after hart 0's first request, is not made again (reading 10).
- The orders that no accepted premise states (the design's O1, O2, O3,
  and O5): their litmus tests, M1 to M5 and their controls, are not in
  the tree, and `verify` is not run in this range; the litmus record
  is stale until M16-4's candidate.
- The model's theorems are statements about the abstract model alone,
  not about the monitor's code or a compiled image; no file of the
  model changes in this range.
- Stage 1 is not asserted of `remap`'s images (6.3, condition 2).
- The test images are GCC's, on `k3-like` and, for five rows,
  `k3-like-smepmp`; Clang builds none.
- A CHERI check that takes a committed record (reading 23).
- The device side is specified and not built; a change while a VS
  domain is paused or terminated is not tested, since `remap` grants
  no management request; and an access to a withdrawn page from VS
  mode, by a guest's kernel, is shown by reading alone (the design's
  fact F-20).
