<!-- SPDX-License-Identifier: GPL-3.0-only -->
<!-- Copyright (C) 2026 James Morris <jmorris@namei.org> -->

# MVP 2.0 milestone M22 design: qualifying a proof method for the C decision functions

This page is M22-3's design, the third of the three commits that the
[M22 plan](mvp-m22-plan.md) sets for M22-3 (its section 8). It makes
the fifteen decisions of the plan's section 6, each with its reason, and
it gives the build's work packages, gates, soft limits, and bounds. Bare
section numbers are this page's; the plan's are written "the plan's
4.3", and those of the [specifications](mvp-m22-specifications.md), the
commit before this one, §1 to §11.

Stage 3 is left. On the responsible human's decision of 2026-12-22 at
the plan's stop 5, `m22 isa: no stage 3`, T4 and T5 (the trap vector
and the resume tail) are among what M22 leaves, and M22's result is
stage 2's, T1 to T3: the narrowing that the plan's 4.8 and stop 17
provide. Decisions 6 and 7 record it (4.6).

No route is chosen here. On the responsible human's answer of
2026-12-22, `m22 route: complete in 4a`, this page fixes the pass rule
in advance (4.3). After sign-off, M22-4a, the tooling package, must
complete qualification on controls. Only a recorded pass allows the
direct route to be chosen for T1 to T3.

The page rests on M22-2's deliverables: the specifications, frozen by
hash (2.2); and the layer table, the inventory, and the qualification's
report, which are scratch, evidence for nothing (the plan's section 8
and rule 9), and which it holds, condensed, as the facts that its
decisions rest on. The build is written afresh from this page and the
frozen specifications (rule 9).

Four words, as this page uses them. **The direct route** is the
qualification's route D: proofs in Rocq, checked by its kernel, over a
restricted-C semantics of the project's own, which reads the C through
Cerberus. **The front end** is Cerberus's preprocessing, parser,
desugaring, and typing at M8's pin, which read the C; **the reference**
is Cerberus's executable semantics, which runs it. **A class** is the
inventory's: the compile contexts with the same tokens for a target's
definitions or their closure, named by the first hex digits of the
corresponding digest. A token match alone does not establish that two
implementations give the same meaning to those tokens (4.10).

## Status

**Proposed by the commit that adds this page**, on the public
development line, where each commit is prepared unsigned and the
responsible human signs it off and pushes it. If that commit is on the
public `main` with the responsible human's `Signed-off-by`, this design
is accepted as written, with D-Q1 as he answered it (2.1), D-Q2 to D-Q6
at their defaults (section 7), and the decisions, readings, proposals,
and departures that section 6 names.
Any other answer needs a revised commit before the sign-off. The
project's internal records keep the commit IDs and the instruction.

**What its sign-off authorizes:** M22-4, the build, and M22-5, the words
and the gates, as 5.1 lists them: "the design by the sign-off of its
own, which authorizes M22-4 and M22-5, as the design lists them" (the
plan's section 8). Nothing else. M22-4 begins with M22-4a's tooling,
whose first part completes the direct route's qualification on controls
alone (4.3): no work on T1, T2, or T3 begins before the route has passed
the rule that 4.3 registers, and a failure is stop 5.

**What it does not authorize:** any change under the paths of the plan's
M22-R1 (`mvp/src`, `mvp/firmware`, `mvp/guest`, `mvp/scenarios`,
`bringup/`), or to an accepted model file but the one line of
`model/Makefile` that section 6 puts to him by name (4.8); a change of a
tool lock, the verifier's recipe, closure, or source list, the model's
lock, or an evaluator's closure; any step on a board, or any command to
the reset dongle; anything sent to another project; a claim before the
result; a release, which S3-F.4 governs; a push. The ranges land on
`main` in S3-F.3's order (5.3).

**The commits before it**, staged as a range of their own for the
responsible human's sign-off ahead of this page's: the AI-assistance
disclosure's section 42, which covers the plan and M22-2; and the
specifications' commit, frozen by hash, which adds
`planning/mvp-m22-specifications.md`, SHA-256
`bcac1bb2fea1ba94ba42f3eb5c8790ada274a421b1bfc09d447d173593b17ee4`
(743 lines). A whole `./mvp/mvp check` must pass from a clean clone at
each of M22-3's three commits, this page's among them (the plan's M22-3
exit). The commit that adds this page changes
nothing outside `planning/`, and the text of no accepted document.

## 1. In short

| # | The decision (the plan's section 6) | The design | Where |
| --- | --- | --- | --- |
| 1 | The layer table and the inventory | As M22-2 found them, condensed: the table at `c9042f84`, file by file; the inventory at `a7882634`, its classes, images, host tests, and constructs; both derived again at the baseline | 4.1 |
| 2 | The qualification's report | Its verdicts, pins, licences, scorecards, and rates, condensed; Cerberus's succession plan, as adopted; the rest of its custody, and the restore check with its tests | 4.2 |
| 3 | The routes, and the tools beside them | None qualified now. On his answer to D-Q1, the rule by which the direct route is qualified on controls in M22-4a's first part, and only then chosen for T1, T2, and T3; CBMC's bounded model checks of C2 and C3 in the targets' packages; WP in scratch alone; M8's arms unchanged; CN no use of M22's | 4.3 |
| 4 | The C semantics of stage 2 | The project's restricted-C semantics in Rocq, written afresh to the prototype's shape, each access traced; read through the front end from an extract held to the unit's tokens, its terms held to Clang's typed tree by a correspondence check; its relation to Cerberus by differential tests; a compositional method | 4.4 |
| 5 | The relations | R1 and R2, each with its theorem and its refinement corollary; R3 in form (a), with R3-P; as frozen | 4.5 |
| 6, 7 | The ISA model; the cut points | None: stage 3 is left, on his word | 4.6 |
| 8 | The tool image | The verifier's pinned image unchanged; the translator and Cerberus's executable built by the suite at each run; a suite `contracts` of `verify`; the same modules in `./be model-check`; a host row under the tool lock, in `./mvp/mvp check` and within `verify`; a tool manifest | 4.7 |
| 9 | The model's modules, and the gate | New `Contract*.v` modules under `model/proof/`, and `model/tests/run-contracts.sh`; of the accepted model files, `model/Makefile`'s one line alone, put to him by name | 4.8 |
| 10 | The checks | The controls kept as tests, by group; the front end's checks' own controls; each target's mutants, chosen in advance by form, with the host tests as their oracle; the witnesses; the obligation list and the reports | 4.9 |
| 11 | The binding, and the record | Each result's bound inputs, context by context; its records under `mvp/results/`; `planning/mvp-m22-evidence.md` | 4.10 |
| 12 | The claim ledger | Three method terms; the set `M22 candidate`, with no counts; the tool's change, with its cases and the records' link | 4.11 |
| 13 | The claim's words | Proposed, and decided at the result; the required limit's sentence on the implementation, the third review item, and the earlier sentences and rows named, kept word for word | 4.12 |
| 14 | What is left | By name, the two comments of `mvp/src/mvp.h` on a stale request among them, each an open item | 4.13 |
| 15 | The build | Five packages, M22-4a's tooling first, then T1; the soft limits and the bounds, proposed; the points of re-proof; the gates | 5 |

**What is new since the plan:** stage 3 is left (2.1); a succession plan
for Cerberus is adopted (4.2); the specifications follow the C where
the M18 design's 4.4 says otherwise (2.2); and no route is chosen here:
on his answer to D-Q1 (2.1), the direct route's qualification completes
in M22-4a, on controls, by a rule that this page registers, in place of
the plan's choice in the design among routes qualified in scratch (4.3).

## 2. What the design rests on

### 2.1 The responsible human's decisions since the plan

Each is recorded, with his words, in the plan's decision record in the
project's internal records. None changes a rule of the plan but as
stated.

| When (UTC) | His words | What they decide |
| --- | --- | --- |
| 2026-12-19, 18:20 | `m22 isa: premises` | At stop 5, put to him from the qualification: `sail-riscv` 0.14.1 kept as stage 3's model, its undefined functions made named premises by a project tool, qualified first. Overtaken by his answer of 2026-12-22 |
| 2026-12-21, 20:19 | `q12: 13 days` | Q12, M22-2's bound, re-set from ten active days to 13 |
| 2026-12-22, 03:55 | `m22 isa: no stage 3`, and "revisit later & determine what went wrong" | At stop 5, put to him a second time: stage 3 leaves M22, T4 and T5 are left, and what M22-2 owed for stage 3 alone ends; the revisit is later work, not started (4.6) |
| 2026-12-22, by 03:58 | On where the proofs run, paraphrased | M22's proof runs may run on the workstation where that helps; the cloud virtual machines stay the first choice, so that the workstation stays free for checks of record and gates; a run there keeps the workstation's rules, and never runs beside a check of record |
| 2026-12-22, 07:03 | `cerberus plan: adopt revised` | The succession plan for Cerberus that rule 5 asks before the direct route or CN can be qualified, in the text of the review that he asked for (4.2); adoption selects no route |
| 2026-12-22, by 07:03:53 | `stop 4: follow the code` | At stop 4: the specifications cover what the monitor passes to T2 and T3, check 2 made inside T3 (2.2) |
| 2026-12-22, 08:08 | `m22 spec limit: 800` | The specifications' soft limit re-set from 700 lines to 800 |
| 2026-12-22, 10:10 | `m22 route: complete in 4a` | D-Q1, at the review of this page: no stage-2 route is qualified or chosen now, which is no failed proof of T1. The plan's order in its section 1 and section 6, decision 3, changes: this page fixes the pass rule in advance, and after its sign-off the first part of M22-4a completes the qualification on controls, not on the targets; only then may the direct route be chosen for T1 to T3; a failure is stop 5; the answer authorizes no build or target proof (4.3) |
| 2026-12-22, 10:10 | `m22 design limit: 2100` | This page's soft limit, the plan's section 10, re-set from 1,500 lines to 2,100 (5.5) |

### 2.2 The specifications

The specifications' commit, frozen by hash (`bcac1bb2…`, 743 lines),
states the per-call contracts of T1 to T3 and their relations to the
models, each in prose with a formal reading, under D22's discipline, as
the plan's 4.5 takes it:

- **C1**, T1's contract, is section 4 of M8's specifications in Revision
  1, as frozen (SHA-256 `aeb75682…`, kept as
  `mvp/verify/specification-93a8d136.md`); **C2** and **C3** are drafted
  there from the plans, the M16 and M18 designs, security model v1, and
  the claim, by a drafter who did not open the targets' source;
- **R1** and **R2** relate T1 and T2 to stage 1's `denial_decide` and
  `mgmt_decide`, each with the relation's theorem (R1-T, R2-T) and the
  refinement corollary (R1-C, R2-C), S3-C.4's relational target stated
  for the exact function (the plan's 4.3);
- **R3** relates T3 to the lifecycle model's `decide`, in form (a),
  under the hypotheses H: H.1, `wf c`, a premise on the sealed
  configuration, and H.2 and H.3, the requester's check and check 2,
  which `on_request` makes before it calls `decide`; with R3-P for the
  calls that check 2 refuses; no corollary for T3, which the plan's 4.8
  does not ask;
- §10 gives a witness for each precondition and each relation's
  antecedent.

**The departure.** On `stop 4: follow the code`, the specifications
follow the C where the M18 design's 4.4 sentence, "`domain_request`
makes check 2 and the staleness of check 4 before it", does not: T3
makes check 2 itself, before it reads any grant, binding, attribute, or
state, and a stale notification with no bits reaches it as `STALE`. The
departure is recorded on the specifications' page (its §6), and the
design's text is not edited. Two exceptions to the drafter's rule are
recorded there: the fact sheet, which holds types and layouts alone; and
the owner's account of the C at `a7882634` in eight facts, F1 to F8,
given without the C's text on that answer.

**The second reader**, who did not draft them, compared each marked
clause, SR-1 to SR-20, with the targets' contract comments and their
callers' checks, and F1 to F8 with the C: in its third pass, 20 marks
agree and none disagrees. The freeze that it read differs from the one
committed in two citations of the owner's account alone, reworded by
role; no clause moved.

### 2.3 M22-2's scratch, by role

No repository of the project tracks these, and nothing of them is
evidence (the plan's section 8 and rule 9); each is named by its role
and, where a statement here rests on it, by its SHA-256:

- **the layer table** (M22-R2), at `c9042f84`, the plan's own commit,
  SHA-256 `cbc74e4e…`, with the owner's answers to its six questions;
- **the inventory** (M22-R3), at `a7882634`, SHA-256 `eb7f9303…`, from
  builds of every image of the plain RISC-V monitor that links M8's Leaf
  A unit, on a cloud virtual machine, in the evaluator's image;
- **the qualification's report**, SHA-256 `b205fa8b…`, with its design,
  its probes' reports, and the owner's reviews as its record;
- **the review of the succession plan** that the responsible human
  asked for, SHA-256 `5cb898a8…`, whose "Exact changes proposed" he
  adopted (4.2).

M22-2 delivered these and the specifications on 2026-12-22, before
Q12's deadline of 12:34:50Z on 2026-12-23 counting the whole interval.

## 3. The requirements, and where each is met

| Requirement (the plan's 4.1) | Where |
| --- | --- |
| M22-R1, no monitor change | 5.2: no file under its paths and no target image changes, and of the accepted model files `model/Makefile`'s one line alone, put to him by name (4.8); a defect that a result finds follows rule 3 (stop 2) |
| M22-R2, the layer table | 4.1, at `c9042f84`; again at the baseline, function by function, into the evidence page |
| M22-R3, the inventory | 4.1, for T1 to T3; its part for T4 and T5 ended with stage 3; found again at the baseline and before the landing (4.10) |
| M22-R4, the specifications | 2.2: frozen before any proof is drafted |
| M22-R5, the qualification | 4.2 and 4.3: no stage-2 route qualified now; the rule of 4.3 must pass on controls in M22-4a's first part before selection and any target work |
| M22-R6, stage 2's results | 4.3 to 4.5: each must close in Rocq, using the direct route only if it qualifies (M22-4b to M22-4d, 5.1) |
| M22-R7, the word "refinement" | Only where R1-C or R2-C closes (4.5, 4.11) |
| M22-R8, stage 3's results | Ended with stage 3 (4.6) |
| M22-R9, closed assumptions | 4.8 and 4.9: each statement's and supporting lemma's report "Closed under the global context", the escape pattern with `native_compute` refused, the obligation list, every premise named |
| M22-R10, binding and re-proof | 4.10, and 5.3 |
| M22-R11, the checks | 4.9 |
| M22-R12, the claim | At the result alone (4.12) |
| M22-R13, the result's minimum | 5.5: a bound for each of T1 to T3; at it, for T1, stop 5 if C1 has not closed and stop 17 for a missing relation or corollary; for T2 and T3, stop 17 |

## 4. The decisions, item by item

### 4.1 The layer table and the inventory (decision 1)

**The decision.** Both as M22-2 found them, held here condensed: the
layer table at `c9042f84`, the plan's commit, and the inventory at
`a7882634`. Each is derived again at the baseline, and the inventory is
found again before the landing (the plan's 4.6); at the baseline the
layer table is taken function by function, into the evidence page
(D-Q4).

**The layer table** (M22-R2; Q8), file by file. It keeps the four
layers of the MVP README's "The monitor's layers (M6-3)" and their
counting rule, and adds two labels that M6-3 lacks, each a row of its
own on the owner's answers: **test code** (T), compiled only into
images or host tests that a test switch selects, counted beside support;
and **device access** (D), C outside the executor that reads or writes
a device register through a `volatile` pointer. Lines are `wc -l`; code
lines are those with text left once comments are removed. A mixed
file's split is by function (P, proof-bearing; S, support). "Pure"
counts the functions that pass the table's rule: no read of a mutable
object of static storage, no `volatile` access, no call of the executor,
of assembly, or of a ported function, and calls of passing functions
alone, except for `be_mvp_vs_sha256`, the VS-domain copy of
`be_mvp_sha256`. The scan found 272 in all. "Pure" is a reading of
the text, not a contract. The scan reaches a fixed point over the call
graph; it does not rule out writes through pointers, follow pointers
formed from integers or settle aliasing between outputs. Paths are
under `mvp/`.

| File | Lines | Code | Layer | Pure |
| --- | ---: | ---: | --- | ---: |
| `shim/mvp-shim.S` | 451 | 326 | platform and assembly |  |
| `src/mvp-boot.lds` | 103 | 72 | linker script, uncounted |  |
| `src/mvp-boundary.h` | 102 | 21 | proof-bearing |  |
| `src/mvp-breach-arch.S` | 261 | 208 | platform and assembly |  |
| `src/mvp-breach.c` | 283 | 205 | test code | 2 |
| `src/mvp-breach.h` | 315 | 196 | test code |  |
| `src/mvp-core.c` | 254 | 215 | proof-bearing | 8 |
| `src/mvp-core.h` | 107 | 18 | proof-bearing |  |
| `src/mvp-executor.c` | 448 | 350 | executor |  |
| `src/mvp-executor.h` | 559 | 109 | executor |  |
| `src/mvp-gstage.c` | 1,381 | 1,117 | proof-bearing | 39 |
| `src/mvp-gstage.h` | 568 | 155 | proof-bearing |  |
| `src/mvp-guest-payload.S` | 55 | 33 | platform and assembly |  |
| `src/mvp-hart.c` | 1,586 | 1,310 | mixed (P 1,563, S 23) | 57 |
| `src/mvp-hart.h` | 945 | 280 | proof-bearing |  |
| `src/mvp-hartentry.S` | 192 | 105 | platform and assembly |  |
| `src/mvp-hartmain.c` | 2,209 | 1,613 | mixed (P 1,647, S 129, T 370, D 63) | 9 |
| `src/mvp-input.c` | 363 | 313 | mixed (P 349, S 14) | 13 |
| `src/mvp-input.h` | 351 | 88 | proof-bearing |  |
| `src/mvp-io-test.c` | 568 | 455 | test code | 4 |
| `src/mvp-io-test.h` | 742 | 425 | test code |  |
| `src/mvp-layout.h` | 572 | 436 | proof-bearing |  |
| `src/mvp-log.c` | 394 | 331 | mixed (P 233, S 161) | 21 |
| `src/mvp-log.h` | 361 | 142 | proof-bearing |  |
| `src/mvp-mgmt-test.h` | 62 | 29 | test code |  |
| `src/mvp-monitor.lds` | 701 | 610 | linker script, uncounted |  |
| `src/mvp-payload.c` | 211 | 172 | proof-bearing | 9 |
| `src/mvp-payload.h` | 165 | 63 | proof-bearing |  |
| `src/mvp-platform.h` | 392 | 106 | platform and assembly |  |
| `src/mvp-probe-arch.S` | 56 | 31 | platform and assembly |  |
| `src/mvp-probe.c` | 648 | 502 | support |  |
| `src/mvp-probe.h` | 149 | 56 | support |  |
| `src/mvp-remap.h` | 378 | 202 | proof-bearing | 1 |
| `src/mvp-restart.h` | 619 | 375 | proof-bearing | 4 |
| `src/mvp-ring.c` | 374 | 318 | proof-bearing | 10 |
| `src/mvp-ring.h` | 315 | 67 | proof-bearing |  |
| `src/mvp-runtime.c` | 5,866 | 4,271 | mixed (P 4,268, S 1,160, T 388, D 50) | 15 |
| `src/mvp-sbi.c` | 1,832 | 1,559 | mixed (P 1,702, S 130) | 51 |
| `src/mvp-sbi.h` | 121 | 31 | proof-bearing |  |
| `src/mvp-sha256.c` | 249 | 199 | proof-bearing | 15 |
| `src/mvp-sha256.h` | 87 | 19 | proof-bearing |  |
| `src/mvp-trap.S` | 1,747 | 1,280 | platform and assembly |  |
| `src/mvp-unit-exit.c` | 234 | 193 | proof-bearing | 6 |
| `src/mvp-unit-layout.h` | 270 | 167 | proof-bearing |  |
| `src/mvp-unit.c` | 1,137 | 848 | mixed (P 1,091, T 30, D 16) | 8 |
| `src/mvp-unit.h` | 426 | 106 | proof-bearing |  |
| `src/mvp.h` | 1,868 | 712 | proof-bearing |  |

| Label | Lines | Code | M6-3's figure, lines / code |
| --- | ---: | ---: | --- |
| proof-bearing | 20,811 | 13,305 | 10,112 / 6,285 |
| support | 2,414 | 1,886 | 1,400 / 1,105 |
| test code | 2,758 | 1,918 | none |
| device access | 129 | 100 | none |
| executor | 1,007 | 459 | 426 / 177 |
| platform and assembly | 3,154 | 2,089 | 1,546 / 930 |
| **C and assembly** | **30,273** | **19,757** | **13,484 / 8,497** |
| linker scripts, uncounted | 804 | 682 | 364 lines |

- **Since `c9042f84`**, to `a7882634`: the fix of the management
  request's race added `serve_held`, and blocks of `serve_record`, under
  `BE_MVP_MGMT_HOLD` in `mvp/src/mvp-sbi.c`, and changed two comments of
  `mvp/src/mvp.h`. The linker script `mvp/src/mvp-monitor.lds` gained
  `serve_held`'s section; `mvp/k3/breach.mk` took the variant's objects.
  The range also changed `mvp/Makefile`, `mvp/src/mvp-mgmt-test.h`,
  `mvp/src/mvp-restart.h` and `mvp/src/mvp-runtime.c`. The table is
  dated accordingly: the files' counts can move even though the target
  definitions themselves are byte for byte the same at both commits.
- **The candidates** of the plan's 3.5: T1 to T3 are the targets; every
  other pure function is named and left, the focus parser and the
  acknowledgement window's step among them, as are the G-stage
  derivation's functions, the launch gate, the barrier's and the ring's,
  and M16's two checks (4.13).
- **Two statements that no longer hold**, on the owner's answers, left
  for a later change (M22-R1): the MVP README's sentence that the
  executor is the only C that performs a privileged effect, which the
  device access (D) above makes untrue; and `mvp/src/mvp-restart.h`'s
  statement that it holds one pure function, written for
  `be_mvp_restart_pair_valid` before three more inline functions came.
- `mvp/src/mvp-hart.h` is outside the unit's contexts: a context is the
  unit's own words, its flags and defines, and its files' digests: the
  unit and the eleven headers that the target digests name, twelve files,
  and in ten compiles (the host tests built by GCC, and the verifier's
  oracle) `/usr/include/stdc-predef.h` too.

**The inventory** (M22-R3), for T1 to T3, from builds of every image of
the plain RISC-V monitor that links M8's Leaf A unit, each of the 271
compiles for images replayed to an object byte-equal to the build's:

- 352 images link M8's Leaf A unit, `mvp/src/mvp-sbi.c`, from 271
  compiles; 18 host tests and the verifier's oracle add 19: 290
  compiles, 276 distinct contexts, 145 preprocessed texts, and five token
  texts of the unit, a function of three defines alone:

| `BE_MVP_RESTART` | `BE_MVP_MGMT_HOLD` | `BE_MVP_PROBE_IMAGE` | Compiles | Unit's class |
| --- | --- | --- | ---: | --- |
| no | no | no | 15 | `d9fd6c` |
| no | yes | no | 163 | `b781c8` |
| no | no | 1 to 4 | 8 | `2cdf99` |
| yes | yes | no | 103 | `0dab2b` |
| yes | no | no | 1 | `9f7da9` |

- the targets' classes, every compile of each in its form's class:

| Target | Text | Class | Compiles | Images |
| --- | --- | --- | ---: | ---: |
| T1 | its five definitions | `5f22e2e13138` | 290 | 352 |
| T1 | its closure, without `BE_MVP_RESTART` | `c76116092300` | 186 | 252 |
| T1 | its closure, with it | `8095e08ee464` | 104 | 100 |
| T2 | definition; closure | `2a645e1e5ac0`; `053894c898ce` | 186 | 252 |
| T3 | definition; closure | `9245a89c949f`; `497fa11fd81a` | 104 | 100 |

- no captured compile lies outside its target's class, and every image's
  context is one of the 290; `BE_MVP_MGMT_HOLD` and
  `BE_MVP_PROBE_IMAGE` change nothing of T1's, T2's, or T3's text or
  closure, and T1's two closures differ in five of their 13
  declarations, the state's structure among them, and not in the member
  that T1 reads (`accept_denial`, at offset 8 in both);
- after `--gc-sections`, T1's bytes are in 344 images (the eight probe
  images collect it away), T2's in 252, and T3's in 100; the helpers are
  no symbols, but `htinst_accepted` in the 35 Clang images that keep T1;
- the constructs, from Clang's typed tree of each text: T1's five
  functions use `if`, `return`, one bounded `for`, members through
  pointers, array subscripts, `?:`, a compound literal of `struct
  be_mvp_denial`, null-pointer constants cast to pointer types, and calls
  of the four helpers, and the decision takes one address, of a member of
  structure type (`&record->frame`), and loads through it later (the
  owner's reading of the C at `a7882634`); T2 and T3 add `enum` and
  `long`; no target uses `switch`, `while`, `do`, `goto`, `break`,
  `continue`, `sizeof`, `volatile`, `union`, a floating type, inline
  assembly, or a call through a pointer; and T1's closure declares a plain
  `char` array, the `text` of `struct be_mvp_console` within `struct
  be_mvp_state`, in both forms, which no target reads;
- the layouts, from the debug information of one image for each of the
  137 preprocessed texts with an image, equal every size and offset that
  the specifications' fact sheet states. Plain `char` is unsigned in
  all 137. The host tests' and oracle's layouts were not taken, and
  plain `char`'s signedness there is an inference, not a measurement;
- the host tests fall in three groups, the oracles of 4.9: **H0**
  (`deny`, `hart`, `input`, `log`, `probe`, and `sbi`; no define), **H1**
  (`sbi-hold`, with `BE_MVP_MGMT_HOLD`), and **H2** (`restart` and
  `restart-involved`, with `BE_MVP_RESTART`), each built by GCC and by
  Clang;
- `mvp/src/mvp-sbi.c` and `mvp/src/mvp.h` differ from their pins in
  `mvp/verify/target-digests.txt`, the expected state between
  candidates: the records are derived again at the candidate (the MVP
  README's item 194).

Not captured, and so covered by no class: the CHERI-aware monitor's
compiles of the unit (24 and 26 for images in its two trees, and 14
host tests in each), listed alone, on the owner's default; they are left
(4.13).

**Why.** The plan's Q8 places the table "in the design"; its function
by function reading, about a thousand lines in scratch, at the plan's own
commit, is taken again at the baseline, where Q8 has it derived again,
and kept in the evidence page (D-Q4). The inventory settles by
preprocessing what the table could only read: which contexts give one
text of each target. Both are scratch, and each
result's evidence is their run again at the baseline (the plan's 4.6).

### 4.2 The qualification's report, and Cerberus's succession plan (decision 2)

**The decision.** The report as accepted, condensed below by route; the
succession plan for Cerberus that the responsible human adopted,
recorded verbatim; and the rest of its custody, with the restore check
and its tests. The report numbers its probes: 1, the Sail model's Rocq
output on the locked Rocq; 2, CN, WP, and CBMC, and RefinedC's gate; 3T,
the premises tool; 3, the method over the premises form; 4a and 4b, the
direct route on M8's fixtures and nine groups of constructs. Two further
constructs need controls (4.4). Each verdict uses the terms fixed
before the control's first run: closed, refuted, detected, equivalent,
or a non-result, open or error; for CN, WP, and CBMC, M8's.

| Route | Its controls | Rule 5's conditions |
| --- | --- | --- |
| S: `sail-riscv` 0.14.1's Rocq output, for stage 3 | Probe 1: the output builds and checks on Rocq 9.3.0 with 89 axioms, 77 under the step function; probe 3T: the premises tool qualified, the rewritten model closed; probe 3: the known-pass contracts of its two programs, and one mutant, open, one contract by an error of its script, the other at its boxes of 7,200 s and 86,400 s, every other control as frozen | Its known-pass controls not met before stage 3 left M22 |
| D: the direct route, for stage 2 | Probe 4a, M8's five fixtures: 18 of 18 theorems closed, 13 of 13 attempts failing, 8 mutants refuted; probe 4b, nine constructs: 159 of 159 closed, 102 of 102 attempts failing, 61 mutants refuted and 2 equivalent, as read before the run; against the reference, 356 of 356 runs and 734 of 734 alike, 20 undefined in both | The controls met; Cerberus's succession plan adopted since (below); the check of its front end's output not built, and its tools' scorecards not complete: not qualified now (4.3) |
| R: RefinedC | None run | "not qualified: no release pinned to the project's Rocq", with no build |
| CN, WP, and CBMC, beside | M8's matrix exactly, 40 cases; every mutant caught by each qualified pair (17 of M8's fixtures, 26 runs; 8 of a fixture with a loop, 16 runs); each vacuity check right | CN's as the direct route's; CN's own condition in 4.3, with no use of M22's |

**Pins and licences**, as the report records them; the licence of each
of M22's tools is listed by identifier, at its exact version, in the tool
manifest of 4.7:

- Rocq 9.3.0 (`rocq`, `rocq-core`, and `rocq-runtime` `9.3.0-1.fc44`)
  and `rocq-stdlib-9.2.0-1.fc44`, by NEVRA and SHA-256 in the verifier's
  closure: LGPL-2.1-only, with the OCaml linking exception, MIT, and
  BSD-3-Clause, by their RPM headers; the standard library LGPL-2.1-only;
- Cerberus at `68bdc84b`, with `monomorphic` 2.1.0, and CN at `cbe879c7`,
  by `mvp/tools/verifier/sources.txt`: BSD-2-Clause, with the exceptions
  that Cerberus lists, and MIT for `monomorphic`;
- Frama-C 33.0 and Why3 1.8.2, recorded as open at their versions by
  their RPM headers, for WP's role in scratch alone; Alt-Ergo 2.4.3
  (CECILL-C), CBMC 6.8.0 (BSD-4-Clause), Z3 4.16.0 (MIT), and cvc5 1.3.4
  (BSD-3-Clause and MIT), as M8 pinned them, with CBMC's SAT solver,
  MiniSAT 2.2.1, in the verifier's closure;
- Python 3.14.8 in the verifier's image (`python3-3.14.8-1.fc44`,
  Python-2.0.1), and the tool lock's 3.14.11 on the host: two pins, in
  which the drivers judge verdicts (4.3);
- for stage 3, now with no target: `sail-riscv` 0.14.1, Sail 0.20.3 with
  `z3` 4.13.0 built from its pinned source, stdpp 1.13.0, and
  `rocq-sail-stdpp` 0.20.3, under BSD licences, `z3` under MIT.

**The scorecards** (open tooling's ten criteria; criterion 4, use in
high-assurance work and in deployments, is paraphrased, since its own
words hold a phrasing of the claim's forbidden list). The report records
the licence checks of the tools it tried; criterion 5 for the prototype
by its first translator built twice to one executable in probe 4a, the
grown translator built in 4b, and the offline builds of Cerberus giving
one executable; and criterion 6 by its definition trusted and its
relation to Cerberus tested. Criterion 4 stays unsettled for Cerberus,
for the prototype, and for stage 3's libraries. The earlier controls of
CBMC and its solvers do not assess the new harnesses or the translation.
The report does not complete the cards for the work in 4.3, including
the correspondence checker, Clang and the Python verdicts. M22-4a's
first part must do that, by the rule of 4.3.

**The measured rates**, on a cloud virtual machine, in containers capped
at 5 CPUs and 20 GB; lines are lines neither blank nor comment:

- the direct route grew by 772 lines in probe 4b, 1.5 times its point
  estimate, and its contract forms and tactics by 4.7 times theirs (304
  against 65), to a semantics of 676 lines, forms and tactics of 475, a
  translator of 498, and drivers of the differential runs of 352;
- a control's contracts 49 to 79 lines, its proofs' file 69 to 87, and
  its known-pass script 14 to 45, for a C file of 9 to 16 lines of code;
- each control's proofs checked in 2.65 s to 1:04.27, but one: two
  contracts of 18 paths each, 27:59.74 at 14.77 GB, one path of a loop of
  two iterations taking about 40 s;
- the differential corpus 734 runs of 120 programs, Cerberus 70.75 s of
  wall; Cerberus built offline in 1:03.32, CN in 1:25.07;
- an arm's five cases seconds with CBMC and CN, and about 16 minutes
  with WP, each goal that a solver cannot close running to its limit of
  120 s;
- probe 3's controls, 7.1 times the high end of their estimate in
  machine time.

**The findings for the responsible human**, none sent (rule 11), each
his to act on or not: in Sail's Rocq back-end, in `sail-riscv`'s newer
release, in `z3` and Alt-Ergo as Sail uses them, in the Rocq archive's
bounds, and in one Fedora package's dependencies; Why3's reading of its
solvers' versions; two facts of CN's at its pin for any specification
written in it; Cerberus's executable semantics stopping on an
initializer list of a structure that has an array member; the cost of
the direct route's symbolic method; and RefinedC's development snapshot,
which declares Rocq 9.3.0, whose taking would depart from S3-C.4's
words.

**The succession plan**, adopted on `cerberus plan: adopt revised`,
in the words of the review that he asked for:

> - **Custody.** The Beryllium owner keeps the exact archives of Cerberus
>   `68bdc84b`, `monomorphic` 2.1.0 and CN `cbe879c7` by the full revisions,
>   licences and SHA-256 values in `mvp/tools/verifier/sources.txt`. Keep
>   the licence exceptions, image base, package closure including Lem and
>   OCaml, build recipes, runtime files, preprocessing and semantics options
>   with them. Record the mirror and its backup outside disposable builds,
>   who can restore them, and the last restore check for each supported pin.
> - **If upstream disappears or maintenance ends**, the owner checks the
>   mirror and repeats the offline checks below. The unchanged pin may
>   continue only while open, reproducible and fit for its recorded uses.
>   Loss of upstream alone changes no past verdict. For maintenance first
>   consider an open continuation of Cerberus at that pin; failing that,
>   propose Beryllium maintenance of the required library, runtime and
>   driver from the mirror. The responsible human decides whether to take
>   that on, with a named maintainer and scope, before any change. If the
>   design cannot show a viable maintenance path, the role does not meet
>   the replaceability condition.
> - **Source reader.** If the library interface cannot be kept, the
>   candidate is hand transcription with a printer comparing the terms'
>   C tokens to the source's in each compile context. Check types and
>   implicit conversions separately. Qualify this path from scratch;
>   it does not replace the executable reference.
> - **Executable reference.** No second implementation is qualified.
>   The continuation must preserve the named Cerberus semantics and
>   support the same comparisons of returns, object contents and undefined
>   behaviour. Compare it against retained cases and expected outcomes;
>   account for every difference. If it cannot serve, stop the dependent
>   route. Record an open replacement as a possible separate project and
>   return the reference decision to the responsible human. No other
>   semantics takes its place under rule 7.
> - **CN.** Keep its matching library and solver pins. If CN and its
>   library cannot be sustained, record the non-load-bearing cross-check as
>   unavailable. A compatible continuation needs fresh qualification;
>   changing or retiring the role needs a separate decision. No other
>   arm inherits it; no required verifier suite may be skipped.
> - **Checks.** Before relying on a result, on any succession trigger and
>   at each change of pins or build inputs, restore into a clean environment
>   from retained bytes alone. Check digests and licences. Build offline
>   without reusing a built image: install the libraries and runtime before
>   building the executable driver. Exercise the source reader, run the
>   frozen differential cases and the rule 5 controls for each affected
>   route and solver. Use the tests specified by the design, not scratch
>   runs as evidence. Record inputs, translations, commands, outcomes and
>   differences. No crash, omission or timeout counts as agreement.
> - **Failure and change.** A missing or mismatched input, licence problem,
>   failed check, unsupported required construct or suspected error affecting
>   a result stops the affected use. The owner lists dependent results by
>   their bindings, preserves earlier records, flags suspect results and
>   downgrades failed, stale or missing runs. Make no dependent claim.
>   Return the impact and choices to the responsible human. On his decision
>   restore and check the pin, or qualify an approved change under rules
>   5–7. In either case run every affected result again before relying on it.
>   Section 4.6 and section 8's points of re-proof apply; stops 7 and 8
>   stand. This plan changes no pin, gate, tool role or accepted text.

It meets open tooling's condition for Cerberus, "Must be pinned and
mirrored with a documented succession plan because its community is
specialized." It selects no route, and changes no pin, gate, tool role,
or accepted text.

**The custody.** Begun on 2026-12-22 with the three archives that the
succession plan names, each checked against `sources.txt`, kept in a
named mirror outside every build cache, which no cleanup removes, with a
backup on a second host. This page adds the fourth that `sources.txt`
pins, herdtools7's, which the image checks and builds too, and names the
rest, which the custodian keeps beside them:

- the image base, the Fedora image that the verifier's `Containerfile`
  names by digest;
- the package closure, `mvp/tools/verifier/closure.txt`, Lem and OCaml
  among it, with its RPMs, each by SHA-256;
- the recipes: the verifier's `Containerfile`; and the suite's builds of
  Cerberus's executable and of the translator (4.7), with the order that
  an offline build of the executable needs (the runtime and the
  libraries installed first, their search path set, then the driver),
  their commands, and their tools;
- the runtime files that the driver installs, the preprocessing command
  and the options of the reference that the direct route uses (4.4), and
  the licence exceptions.

The custodian is the project's owner, for the responsible human, and
either can restore them. The places, by path, and the date and outcome
of the last restore check for each pin are kept in the project's
internal records; the evidence page states the last check before a
result relies on it.

**The restore check**, `mvp/tools/verifier/restore-check.sh`, a tool of
the tree that the owner runs, with the mirror's place as its argument:

1. each of the four archives' SHA-256 checked against `sources.txt`,
   each RPM's against `closure.txt`, and each licence against the tool
   manifest;
2. the verifier's image built afresh under a name of its own, an
   existing image or tag refused and no cached layer used, with no
   network and the mirror as the only source, so that neither the
   fetch's fall-back to the upstream URL nor the reuse of a built image
   or layer can serve it;
3. the suite's builds made from the retained bytes alone, into fresh
   output roots: the runtime and the libraries first, then Cerberus's
   executable, and the translator;
4. each role run on every frozen case: M8's suites; the front end, the
   translator, and the correspondence check on the controls of 4.9,
   their output compared with the committed translations; the reference
   on the controls' differential cases, each outcome compared with the
   expected one; CN's cases and the direct route's controls, with each
   qualified solver; and, once they exist, the targets' translations and
   differential cases;
5. the inputs, commands, outcomes, and differences recorded; a crash, an
   omission, or a timeout fails it, and is never counted as agreement.

It runs at the end of M22-4a's first part, on the controls, before the
route is chosen and before any result rests on Cerberus; at M22-5, at
the baseline, before the result relies on it; at each trigger of the
succession plan; and at each change of the pins or the build's inputs.
That the unchanged image suffices for the suite's builds is a check at
their first build in M22-4a, not shown by the qualification, whose
probes ran in another image; a missing dependency is stop 8, never a
silent change of the recipe, the closure, the source list, or a lock.

**Why.** The plan's section 6 asks the report's verdicts, scorecards,
pins, licences, and rates, and its section 9 has the design report the
qualification, which stays scratch. The succession plan is recorded in
the words that he adopted, since its custody and its checks bind the
build. The restore check makes those checks a test of the tree, as the
succession plan asks ("Use the tests specified by the design, not
scratch runs as evidence"), and closes the two ways around the mirror
that the review found: the fetch's fall-back to the URL, and the reuse
of a built image.

### 4.3 The routes, and the tools beside them (decision 3)

**The decision.** No stage-2 route is qualified or chosen now. Route R
stays not qualified, and route S has no target. The direct route met its
controls in the qualification, but one of rule 5's conditions, the check
of its front end's output, is not built, and its mandatory tools'
scorecards are not complete (below). Rule 5 asks every condition "Before
any route is chosen", and Q6 has "no route chosen before its
qualification". This is the order of selection, not a failed proof: no
proof of T1 has run.

**His answer, `m22 route: complete in 4a`** (2026-12-22, 10:10Z; D-Q1),
changes the plan's order in its section 1, where each route passes its
controls and the scorecard in scratch "and the design chooses among those
that pass", and in its section 6, decision 3, "from those that passed".
In place of a choice here, this page fixes the pass rule in advance, and
after its sign-off the first part of M22-4a, the tooling package,
completes the qualification on controls, not on the targets. Rule 5
still requires qualification before selection; the answer authorizes no
build or target proof by itself.

**The registered rule.** The direct route is qualified, and then chosen
for T1, T2, and T3, only when each of these has passed, as recorded, in
M22-4a's first part:

1. every mandatory tool's scorecard, and rule 5's conditions for its
   kind (below): a card with a missing condition does not pass by
   recording its gap;
2. the checks of the front end's output (the third condition below),
   each on independent fixtures alone, each passing its own controls,
   deliberately wrong translations of every kind among them, refused;
3. the controls of 4.9, as frozen, their new groups among them, and the
   differential comparison of 4.4;
4. the restore check of 4.2, on the controls.

Before then, no work on T1, T2, or T3 is done: no extract, translation,
statement, proof, corpus, or bounded model check of a target. M8's
suites run unchanged, as regressions. A failure of any part stops the
route and returns it to him at stop 5. CBMC's checks of the real C2 and
C3 come later, in M22-4c and M22-4d (5.1).

**Beside the route**, in their recorded roles alone, each called by its
method term: CBMC's bounded model checks of C2 and C3, through CBMC's own
front end, with M8's run on Leaf A as it stands (4.9); WP, for
specification debugging, in scratch alone; and M8's arms unchanged, CN's
among them, no use of M22's (below).

**The direct route's conditions**, as rule 5 asks, and as the
recommendation that he adopted with the succession plan has it (the
plan's decision record, 2026-12-22, 07:03Z), for Cerberus, its
specialized tool:

1. **No broadly adopted open tool gives the capability.** None gives a C
   semantics in Rocq for the locked Rocq: VST is excluded for the
   project's own C (S3-C.4), CompCert is not open (open tooling's
   "Excluded normative tooling"), RefinedC has no release pinned to
   the project's Rocq, and Cerberus's
   archive holds none (its Rocq files are a CHERI memory object model for
   Coq 8.18.0, and Ott's output for Ail's static semantics). And none
   but Cerberus reads the C as the project's semantics reference does,
   which rule 7 asks: "Cerberus defines the restricted C semantics." (the
   implementation plan).
2. **Narrow and replaceable.** Two roles: the front end, replaceable by
   the hand transcription with its printer that the succession plan
   names, qualified from scratch if it is needed; and the reference,
   which the succession plan carries on a continuation, or on the
   project's own maintenance by the responsible human's decision, and
   whose loss stops the route.
3. **Each specialized output checked by a more mature open tool or a
   small trusted checker**, built in M22-4a's first part:
   - the proofs, by Rocq's kernel and its checker, `rocq check`, each
     statement's and supporting lemma's assumptions "Closed under the
     global context";
   - the front end's reading, by a correspondence check of the project's
     own, which does not share it: from the source's nodes, Clang's typed
     tree of the extract in the class's context, from a broadly adopted
     open front end, to the translation's actual terms, the generated
     module that the proofs import, parsed by the checker, not a
     description beside it. The map is total: a node to one term or
     more, and no term unexplained. It checks operands and their order,
     grouping, constants' values, bindings, types, each implicit
     conversion, and the lowering of calls out of expressions and of
     `&&`, `||`, and `?:`, with the temporary bindings and the order that
     the lowering makes (the prototype translator lowers calls, expands
     aggregates, and resolves enumerated types); a node with no term, or
     a term with no node, is refused;
   - CBMC's bounded model checks through its own front end, first on
     controls and later on C2 and C3. They check C properties, not the
     translation. M8's checks of Leaf A remain separate;
   - each translation's regeneration from the source, compared byte for
     byte with the committed one: an integrity check, recorded apart,
     since it repeats the same translation;
   - the semantics' dynamics, by the differential runs against the
     reference: a test, not a proof.

   Each check's own controls seed faults of every kind that it is to
   catch: same-typed operands swapped, a conversion dropped with the
   tokens kept, a constant changed, a binding moved, a grouping changed,
   a short-circuit order changed, a term changed with its metadata kept;
   each is caught by a check that can see it, named for its kind (4.9).
4. **Community, maintenance, licensing, and succession risk**, recorded:
   Cerberus is Cambridge REMS's, with no releases and a pinned commit,
   BSD-2-Clause with listed exceptions, and its succession is the
   adopted plan's (4.2).

**What stays trusted:** the semantics' definition and its contract
forms; the front end, where the checks above do not reach it, in a
meaning that the translation and Clang's tree both give a construct; the
translator; the extractor, beyond its check against the unit's tokens;
the correspondence checker, its parser, and the comparisons' code;
Clang's typing, as the checker's source side; Python, in which the
drivers judge verdicts, not only schedule runs; Rocq's kernel, its
checker, and its standard library; and, for every result, what 4.12's
limit names.

**The scorecards**, to complete in M22-4a's first part: every mandatory
tool and checker, each of open tooling's ten criteria with its reason,
or its gap and what depends on it. A card passes only on its recorded
evidence, criterion by criterion; a gap recorded is no pass, and a card
that does not pass leaves the route unqualified (stop 5). What the
record holds now:

- **Rocq 9.3.0** and its standard library: criteria 1 to 3, 5, 6, 9, and
  10 addressed in the qualification; 7 and 8 with nothing recorded.
  Open tooling's "SeKVM and pKVM formal work use ordinary GNU C with focused
  Coq/CN-style verification of security-critical modules" informs
  criterion 4, but does not by itself establish use of this release;
- **Cerberus at its pin**, with `monomorphic` 2.1.0 and the OCaml chain
  that builds it and the translator (OCaml, dune, findlib, menhir, and
  Lem, under criterion 1's closure): criteria 1 to 3, 5, 7, 9, and 10
  addressed, 10 by the adopted plan; 8 with nothing recorded; 6, its front
  end still to be checked as above and its reference tested; 4 unsettled,
  to be settled with evidence or the route is not qualified;
- **the project's semantics, translator, extractor, and correspondence
  checker**: criteria 1, 5, 6, 7, 9, and 10 to record (4.4, 4.7);
  for 2 to 4 and 8 assess the project's own governance, maintenance,
  use and familiarity, not an assumed third party (section 6, item 3);
- **Clang 22.1.8**, in both roles that the tool lock pins; **CBMC 6.8.0**
  with MiniSAT 2.2.1 and with cvc5 1.3.4, the pairs that M8's matrix
  qualified; and **GCC 16.2.1**, host, cross, and the image's, as
  preprocessors and the oracle's compilers: check the licences and
  dependency closure in the tool manifest (4.7), and score each role;
- **Python**, 3.14.11 on the host and 3.14.8 in the image: the report
  records the latter's licence. Check both versions and score their
  roles, since the drivers judge verdicts.

**CN** runs unchanged as M8's regression in `verify`, its arm on Leaf
A, whose record holds the ownership of the five objects as a premise,
not checked at any caller: no use of M22's, and no result of M22's. Its
single-call ownership premise stays a premise; that the monitor's caller
holds the objects so is the arguments' correspondence, which M22 does
not show (S1's H22). A use of CN in M22 would first establish the
ownership that the implementation plan asks ("Stage-2 CN use requires
single-hart execution or a proved precondition that the caller owns the
global control lock or exclusive per-core state."), or it is a stop.

**Why.** The direct route is the one stage-2 route whose controls were
met (4.2). Its qualification left one gap that the review of the
succession plan named: the differential runs and the mutants read the C
through the same front end, so that "a shared front-end error could
survive both runs". The correspondence check uses a different reader
and must reject the seeded faults. It cannot exclude an error that
both readers make. The plan has a route pass before the
design chooses (its section 1); his answer keeps that order for the
choice, and moves the completion of the qualification into M22-4a's
first part, on controls, before any target. CBMC's checks cost seconds a
case and read the C through a front end of their own. WP's export to
Rocq is not qualified, so its role stays specification debugging. CN at
its pin types an iterated resource's field as an integer and needs CN's
own instantiation in a loop, so a new use costs much for a cross-check
that the gate already runs on T1.

### 4.4 The C semantics of stage 2 (decision 4)

**The decision.** Rule 7's statement, for every stage-2 result:

- **Its definition:** the project's restricted-C semantics in Rocq, an
  evaluator with fuel over a memory of objects addressed by paths, which
  records for each execution a trace of every read and every write of an
  object that exists before the call, by object and path, through the
  calls and into subobjects, a write of an unchanged value too, and the
  forming of an address apart from the reading of a value; and the
  contract forms by which a contract is stated over that trace: the
  footprint, every read in `R_C` and every write in `W_C` "throughout each
  execution"; the frame, over the final state; the dependence of the
  result and of every value written on the arguments and `R_C`'s values
  alone, a relational statement over two executions; separation; a
  field's value; and totality, apart. For each permitted input an
  execution must exist and every execution must be defined and return.
  Running out of fuel establishes none of these. The semantics is
  written afresh in the modules of 4.8 to the shape that the prototype
  had after probe 4b, and the controls of 4.9 hold it to that
  prototype's verdicts. Where the prototype compared final memory and
  asked each object to hold a value of its type, the forms admit `out`
  as M8's 4.3 does, a complete, writable object whose contents need not
  be initialized ("valid, non-null, non-aliasing pointers to complete
  objects of their types"), and strengthen no precondition.
- **Its pins:** Rocq 9.3.0 and its standard library 9.2.0, by NEVRA;
  the front end at Cerberus `68bdc84b`, with `monomorphic` 2.1.0, by
  `sources.txt`; the translator and Cerberus's executable, built by the
  suite in the verifier's image at each run, from the source in the tree
  and the pinned archive (4.7).
- **Its trusted parts:** the definition and the contract forms; the
  front end, that is, the preprocessor command that Cerberus's driver
  makes, with each class's defines, then the parser, the desugaring to
  Ail, and the typing, with the integer implementation that they give
  (`int` and `unsigned int` of 32 bits, `long` and `unsigned long` of
  64, an enumerated type as its implementation's integer type, and plain
  `char` storage held opaque, below); the translator, which reads the
  typed Ail through `cerberus-lib`'s own types, makes each implicit
  conversion explicit, and refuses every other construct; and Rocq's
  kernel, its checker, and its standard library. The checks of 4.3
  narrow what the front end is trusted for.
- **Its relation to Cerberus's semantics:** under the front end, one
  reading of the C; for the dynamics, differential runs on corpora frozen
  before any run, class by class, each case with its expected outcome:
  successes and refusals, the bounds, the masks, empty and maximal
  records, both of T1's closures, and the helpers' results. In each run
  the return, a returned pointer by its object and path, every
  observable object's contents, member by member, and an undefined
  outcome are compared between the reference and the semantics'
  evaluator, run by `vm_compute`, and against the frozen expectation.
  Each side's kind of undefined behaviour is recorded. Such an outcome
  under a target's precondition is never a pass, even if both agree.
  Missing data, fuel exhausted, a crash, a timeout, or a tool's
  error is no agreement; a member changed with the return unchanged is a
  difference; a comparison on inputs outside a precondition is labelled
  apart. It rests on those tests, not on a proof.
- **Its known differences from C**, carried from the qualification: a
  store to a member of a local structure never written whole is
  undefined in it, where C defines it; qualifiers are not modelled, and a
  write through a `const` lvalue is the front end's to refuse; four
  integer types alone, and a cast of an integer to a pointer only of 0;
  termination by fuel, whose running out is never an outcome; and the
  order of a call within its expression. Two constructs of T1's lie
  beyond the prototype, and the semantics must cover them under the
  controls of 4.9 before any target work. One is plain `char`
  storage, which T1's closure declares in both forms (`struct
  be_mvp_console`'s `text`, inside `struct be_mvp_state`) and which no
  target reads: it is held opaque, arbitrary at the call and kept by the
  frame, its signedness never assumed (unsigned in the sampled images, an
  inference alone for the host tests), and the translator refuses a read
  or a write of it as an unsupported input, which is a stop. The other
  is the decision's one unary `&`, `frame = &record->frame;`, the
  address of a member of structure type, loaded through later, where the
  prototype took an array element's alone. The inventory's census (4.1)
  settles three of the differences: no target writes through a `const`
  lvalue, uses an integer type but the four (an enumerated type taken as
  its implementation's), casts a nonzero integer to a pointer, or calls a
  function that writes what another operand reads, the four helpers, the
  targets' only callees, writing nothing by their contracts in M8's
  section 4.5, as frozen (`mvp/verify/specification-93a8d136.md`):
  `access_fault` "Pure; no memory access.", `htinst_accepted` and
  `inside` "Pure.", and `leaf_at` "reads `leaves` only; writes nothing".
  Termination by fuel is the contracts' own form: each asks a return
  within some fuel. The first difference is settled too. No target has a
  named local of structure type: T1's locals are `be_u64` words and two
  pointers to `const` structures, T2's and T3's two `be_u64` and an
  `int`. T1's one object of structure type with
  automatic storage is its compound literal of `struct be_mvp_denial`,
  written whole by its initializer list, 14 of its 15 members by
  implicit value initialization; and `be_mvp_denial_decide` names
  members through pointers alone (`->`, 44 times). By the owner's
  reading of the C at `a7882634`, the decision writes `*out` whole with
  that literal first (`*out = (struct be_mvp_denial){ 0 };`) and then
  stores its fields through `out->`, so that no member of the compound
  literal is stored after its initializer. A target that met another
  difference would be a stop for the owner, never a widening of the
  semantics without its controls.
- **The source reader:** for each class of 4.1, an extract of the
  target's definitions and their closure, cut by the host row of 4.7 from
  the unit preprocessed in the class's contexts, each by its own
  compiler, and held to every member's tokens, as M8's `token-equal.py`
  holds CN's copy of Leaf A; the front end reads the extract, with the
  class's defines. The extract is generated, never edited by hand, and
  bound to the run that made it (4.7, 4.10).
- **The method:** compositional. Each helper's contract, M8's 4.5, is
  closed alone and used at its call in T1's proofs; each block of
  statements has a lemma of its own; the evaluator runs by `vm_compute`,
  never `native_compute`, which would add the native compiler to what is
  trusted, and which the family's gate refuses (4.8). The kernel checks
  every proof, so the method changes nothing that is trusted, and the
  qualification of the route, once complete, stands under it.

**Why.** The prototype is the one C semantics in Rocq for the locked
Rocq whose controls were met (4.2). Writing it afresh keeps the scratch
out of the build (rule 9), and the controls hold the new text to the
frozen expectations. The trace: the frozen footprint holds "throughout
each execution", and final memory cannot show it, since a read of `*out`
whose value is dropped, or a write undone before the return, leaves
memory as it was. The extract, and not the whole unit: the unit is GNU
C beyond the targets' text, which M8's CN arm reads through a copy with
shims for attributes and built-in offsets, and the token check makes the
extract the unit's own text. The compositional method: the
qualification's symbolic run took 27:59.74 and 14.77 GB for two
contracts of 18 paths each, and "this method, as written, is not shown
to scale to them", of the targets (its probe 4b); a contract for each
helper and a lemma for each block keep each goal small.

### 4.5 The relations (decision 5)

**The decision.** As the specifications state them, each a theorem to
close in Rocq over the semantics of 4.4:

- **R1**, T1 to stage 1's `denial_decide` (`model/proof/Concrete.v`):
  R1-T, the relation's theorem, and R1-C, the refinement corollary, whose
  closure makes T1's result refinement under S3-C.4's relational target,
  of that function alone (M22-R7);
- **R2**, T2 to stage 1's `mgmt_decide`: R2-T and R2-C, in the same way;
- **R3**, T3 to the lifecycle model's `decide`
  (`model/proof/LifecycleModel.v`), in form (a) of the plan's 4.3: R3-T,
  under the hypotheses H on the tracks k0 at `on_request`'s entry: H.1,
  `wf c`, a premise on the sealed configuration, under which the
  lifecycle model's claims are stated and which `on_request` does not
  check; and H.2, `requester_ok`, and H.3, check 2, which `on_request`
  checks before it calls `decide` on the tracks k1 after its update.
  R3-T assumes H on k0 and R3 on k1, with α, the target's state read
  from the tracks; and R3-P, for the calls that check 2 refuses, assumes
  H.2, H.3's failure, and R3 on k1, where `on_request` answers `AParam`
  and T3 `SBI_ERR_INVALID_PARAM`. Neither shows that the monitor's caller
  corresponds to the model. No corollary is stated for T3, since the
  plan's 4.8 asks none, and nothing of T3 is called refinement. Form (b)
  is not taken, since (a) is stated.

**What each does with what one side has and the other has not**, as the
specifications have it: a null or aliasing pointer, a map of size 0, and
a wrapping range lie outside R1, as outside C1's precondition; the
counts' bounds (`count` at most 4, `binding_count` at most 2) are the
specifications' choice, stage 1's `granted` reading `count ≤ 4` and
`requester < 2`; check 1, and the staleness of every request but a
notification with no bits, are made before the call, and check 2 inside
T3 (2.2); R3.4's two exceptions take a request that names its maker and
one that check 2 refuses; and D1 to D8 are the differences that form (a)
accounts for. One call is outside R3 by design: under the test switch
`BE_MVP_RESTART_TEST_SKIP_INVOLVED`, in one test row's image and the
`restart-involved` host tests, the caller passes `RUNNING` for one own
reboot of an involved VS domain, and C3's statement covers it (§8).

**Why.** The specifications fix the statements, frozen by hash; the
design chooses the form of T3's relation (the plan's 4.3), and (a) could
be stated, with the departure that `stop 4: follow the code` decided.
The modules that hold each statement are 4.8's.

### 4.6 The ISA model and the cut points (decisions 6 and 7)

**The decision.** Both are left, on the responsible human's `m22 isa: no
stage 3` (2.1). No ISA model is chosen for M22, and no cut point of the
trap vector or the resume tail is stated; T4 and T5 are among what M22
leaves (4.13), and so is a statement of how the saved record's words
meet the C contracts' structures. The plan's section 12 decision, that
the pinned `sail-riscv` release is the semantics of M22's stage-3
contracts, has no object in M22 now. The qualification's result for
stage 3 stands as its own (4.2): the release's output checks on the
locked Rocq with 89 axioms; the premises tool is qualified, and the
rewritten model closes; with the method of record, probe 3's known-pass
contracts and its mutant P3m04 stay open, its other controls as frozen;
and its larger set of programs is not run. His "revisit later &
determine what went wrong" is later work, not started: to find why the
method of record did not close the known-pass contracts over the Sail
model's Rocq output, on his word on when, and on its plan.

**Why.** His answer at stop 5, by the plan's own provision for a
required result not obtained (its 4.8 and stop 17). What the
qualification decided for stage 3 alone (the model's departure from the
release as pinned, the integer division helpers tied to Rocq's `Z.quot`
and `Z.rem`, and one `Context` line in a closed section) binds no result
and stays recorded where it was made.

### 4.7 The tool image, and where the results are checked (decision 8)

**The decision** (D-Q2). The verifier's image unchanged: its recipe,
its closure, its source list, and so its tag:

- **The suite's builds**, at each run of the suite, offline, inside the
  image, each into fresh output roots of that run: the translator, from
  its source under `mvp/verify/contracts/`, against the image's
  `cerberus-lib` and `monomorphic`; and, apart, Cerberus's executable
  (the package `cerberus`: the front end's command, and the reference's
  executable semantics). The recipe's CN step installs `monomorphic`,
  `cerberus-lib` and CN, not Cerberus's executable. The
  exact pinned archive is staged into the run from the admitted source
  cache and its SHA-256 checked again inside, since `verify.sh` mounts
  the tree and no other source; the runtime is installed before the
  driver, as the qualification's probe 4a needed, with `OCAMLPATH`
  set to find the libraries. The runtime, the search path, the commands and
  the tools used are bound (4.10). Each executable's SHA-256 is compared
  with the one that M22-4a records from two builds at fixed inputs.
  A control changes the translator's behaviour with the image and
  caches present: the suite must build the changed source and refuse
  the stale executable. Failure to build in the unchanged image is stop 8,
  never a silent change of the recipe, the closure, the source list, or
  a lock; that the image suffices is a check at that first build. The
  alternative, a step of the recipe, would change the image's tag and
  keep its own point of re-proof (D-Q2).
- **A new suite of `./mvp/mvp verify`, `contracts`**, in that pinned
  image, offline: the host row's manifest checked first; the suite's
  builds; each translation made again from its extract and compared byte
  for byte with the committed one; the correspondence check; the
  differential runs; the controls and the mutants of 4.9; CBMC's bounded
  model checks of C2 and C3, once their packages have made them; the
  tool manifest's check; and the modules of 4.8, compiled, checked by
  `rocq check`, with their assumption reports and the obligation list.
  Its run is each result's check of record: "every result checked
  offline in its pinned image" (M22-R11).
- **The host row, `contracts-host`**, in `mvp/tools.mk`, under the tool
  lock, on the host and in the evaluator: a row of `tools-check`, and run
  again within each `verify` invocation, before the suite, never taken
  from an earlier `check`, from a Git checkout inside the image, or from
  the output that `verify.sh` recreates; the restart tests' generated
  header is among its prerequisites, which `verify`'s rule does not ask
  today. In M22-4a this row exercises the new tools on independent
  controls only. Target work enters with each target's package, after
  the recorded pass. For each class, in each captured context, the
  unit is preprocessed by that context's own compiler: cross GCC or
  Clang for images, host GCC and Clang for host tests, and host GCC for
  the inventory's replay of the verifier oracle from the tree's top
  directory, without defines. Record the dependencies and macros, plain
  `char`'s signedness among them. Cut the extract and compare it to every
  member's tokens. Record Clang's typed tree for each target platform
  and run the host oracle with both compilers (4.9). The host row
  writes a fresh manifest under `build/mvp/contracts/` with the
  invocation's identity and the SHA-256 of each input and output.
  The suite checks identity, membership and digests, refusing omissions,
  substitutions and reuse. The inventory at `a7882634` has 290 compiles:
  271 for images, 18 for host tests and one oracle replay. Reconcile the
  replay with the GCC, headers and flags the verifier actually uses in
  its image. Bind both and account for a difference as a separate
  context (4.10).
- **The tool manifest**, `mvp/verify/contracts/tools-manifest.txt`, with
  its check, `mvp/verify/tools/contracts-licences.py`, run in the suite
  over the image's packages and in the host row over the tool lock's:
  each dependency of the route and of the checks beside it, by exact pin
  and licence identifier at that version, with its exceptions, the
  solvers, the preprocessors, and the build tools among them, as rule 6
  asks of each tool ("listed in the licence manifest"); a missing entry,
  a pin that differs, or a licence that differs from its package's
  header is refused. Python 3.14.11 on the host and 3.14.8 in the image
  are two entries. `mvp/tools/licence-manifest.py`, of the guest's
  software and the firmware, is unchanged.
- **The same modules in `./be model-check`**, and so in the model's
  evaluator, by the gate's extension (4.8).
- **No point of re-proof of the image falls due:** no input that the
  verifier's records bind changes, nor the image (the plan's section 8).
  The comparisons stay: at M22-4a's exit and before each range is staged,
  `./be model-check` and `./mvp/mvp verify` with every suite, M8's
  verdicts compared with the last accepted ones (a changed verdict is
  stop 7), and at the result's candidate the records derived from the
  responsible human's signed tree (5.3). The gate's line has its own
  point of re-proof (4.8).

**Why.** M8's verifier is "A **separate** evaluator image" (its D-10),
whose closure and sources the target digests pin, and which the gates
run with every suite: M22's results are C-level, as M8's arms are, and
belong in it. Built by the suite, the translator and the executable
change neither the image nor its tag, and each run builds what the tree
and the pins hold, so that no stale executable serves. The verifier
has native GCC but neither Clang nor the RISC-V cross GCC. The host
work therefore runs under the lock and hands the suite a manifest of that
invocation alone. The gate's extension keeps every module under
`model/proof/` in the model's gate. A check of its own, in an image of
its own, would add a gate and an image to keep (D-Q2's alternative).

### 4.8 The new model modules, and the gate's extension (decision 9)

**The decision.** New modules, a new gate script and one existing
file's change, each named here for the sign-off
under S3-C's stop (e), as the plan's section 12 has it: "the new model
modules and the gate's extension, for which alone it lifts stop (e)".
The gate's extension is one line of `model/Makefile`, an accepted model
file, since the M16 evidence counts it among them. Q10's default does
not grant that line by itself, so section 6 puts it to the responsible
human by name, with its point of re-proof: at M22-4a's exit,
`./be model-check` and the model's evaluator, every earlier family's
verdicts compared with the last accepted ones. If the sign-off does not
cover it, stop 1.

| File | What it holds |
| --- | --- |
| `model/proof/ContractSem.v` | The semantics of 4.4: its syntax, values, memory, traces, and evaluator with fuel |
| `model/proof/ContractSemFacts.v` | Its lemmas: the frame, the trace, determinism, and fuel's monotonicity |
| `model/proof/ContractForms.v` | The contract forms over the trace (the footprint, the frame, the two-run dependence, separation, a field's value, totality), and the tactics of the compositional method |
| `model/proof/ContractTextT1.v`, `ContractTextT1Restart.v`, `ContractTextT2.v`, `ContractTextT3.v` | The translations, generated by the suite's translator, one for each class: T1's definitions with each of its two closures, T2's, and T3's; never edited by hand |
| `model/proof/ContractSpecs.v` | C1 with the helpers' contracts, C2, and C3, clause by clause from the specifications, with the witnesses of their §10 |
| `model/proof/ContractRelations.v` | R1, R2, and R3, with H and α; it imports `Concrete.v` and `LifecycleModel.v` |
| `model/proof/ContractT1.v`, `ContractT2.v`, `ContractT3.v` | Each target's proofs: its contract; R1-T and R1-C, R2-T and R2-C, R3-T and R3-P |
| `model/proof/ContractAssumptions.v` | One assumption report for each statement and supporting lemma of the obligation list (4.9) |
| `model/tests/run-contracts.sh` | The family's gate, as `run-lifecycle.sh` is M18's: the modules' list, a text check, the escape pattern with `native_compute` refused beside it, compilation against the standard library and the modules imported, `rocq check`, the reports, each "Closed under the global context", and the obligation list checked against the statements and the reports |
| `model/Makefile` | One line: the family's script among the gate's scripts; the one accepted model file that changes, put to him by name |

No accepted proof module or existing model gate script changes: the relations
import stage 1's and the lifecycle model's modules and change neither.
No new module holds an `Admitted`, an axiom, or a parameter, and each
cites the C by symbol, never by line (rule 8). T1's proofs are made over
each of its two closures' translations, the second by the same scripts.
The gate's list of modules and the obligation list grow by package.
M22-4a checks `ContractSem`, `ContractSemFacts`, `ContractForms` and
their reports; the suite also checks the controls' obligations.
M22-4b adds both T1 texts, `ContractT1` and T1's statements, relations
and witnesses; M22-4c adds T2's, and M22-4d T3's. Each includes the
corresponding assumption reports. At M22-5 the list is whole, less
only what a decision at stop 17 names. A missing target fails the gate.

**Why.** Under the plan's section 12, design sign-off would lift
stop (e) for these alone. The family follows M18's lifecycle family
and adds the obligation list and the check for `native_compute`.
The prefix `Contract` keeps the family apart
from `Concrete*.v` and the other families of `model/proof/`.

### 4.9 The checks (decision 10)

**The decision.** Each expectation is frozen with its statements before
any run; the proof scripts may change, never an obligation or the
semantics. A mismatch fails the check. A timeout, an open goal or a
tool error is a non-result, never agreement. The numbered controls
below are distinct from the contracts C1, C2 and C3.

- **The controls, kept as tests**, written again from this list, not
  copied from the scratch (rule 9):
  - M8's five fixtures, `mvp/verify/qualify/wp/` (`known-pass.c`,
    `known-fail.c`, `vacuity-requires.c`, `vacuity-ensures.c`, and
    `wrong-implementation.c`), restated for the direct route as the
    qualification's probe 4a restated them;
  - one control for each of the nine groups of the qualification's probe
    4b: group 1, typed inputs and output (pointers to `const` structures and
    an array of them, one structure written, scalars of an unsigned
    64-bit `typedef` and of an `enum`); group 2, null-pointer constants
    and comparisons; group 3, nested members through pointers, an array
    member indexed by a loop variable, an element's address returned;
    group 4, a compound literal stored whole through a pointer, then a
    member store; group 5, 64-bit `&`, `|`, `~`, `<<`, `>>`, a wrapping
    `-`, constants from macros, `0U` and `1U`; group 6, a `long`
    result, negative constants, an `enum` compared; group 7, `if` and
    `else if`, a bounded `for`, an early `return`, `?:`, `&&`, `||`,
    and `!`; group 8, calls of
    `static` functions, in a short-circuit operand and in a `?:`
    condition, and a function-like macro; group 9, two parameter lists
    chosen by `#if`, in two contexts;
  - four new groups: group 10, an unread plain `char` array in a
    structure, kept by the frame, in each signedness; group 11, the address
    of a member of structure type, taken, loaded through later, and
    compared; group 12, the footprint: a forbidden read (`*out` read and its
    value dropped), an unchanged write, a write undone before the
    return, an access through a call and into a subobject, an address
    formed and never read, an `out` not initialized, and arrays of count
    0; group 13, the correspondence check's seeded faults (4.3);
  - each with rule 5's cases as the qualification froze them: a
    known-pass case, closed; a known-fail case, refuted by a concrete
    counterexample; a contradictory precondition, detected, its
    emptiness closed and its witness's attempt failing (a vacuous
    closure is recorded, never credited); an impossible
    postcondition, refuted; a wrong implementation, refuted;
    single-defect mutants by M8's generator, with the qualification's
    seed `0x4d3232`, the lesser of 8 and the candidates, each refuted or
    recorded as equivalent; and the vacuity checks: a witness of the
    known-pass precondition, each return reached, a write outside the
    frame refuted where a pointer may not be written, the wrong
    implementation's run outcome, every report closed with `rocq check`
    of every module, and no hit of the escape pattern or of
    `native_compute`; with the attempts that must fail, the relation to
    Cerberus on each control's corpus (the same result and every
    object's members, or both undefined), probe 4a's controls on the
    grown route, and the import beside stage 1's modules.
- **The front end's checks' own controls**, on independent fixtures
  before any target: the correspondence check refuses each of group 13's
  seeded faults, each caught by the check named for its kind; the
  regeneration's comparison refuses a translation edited by hand; and
  CBMC keeps M8's matrix with each qualified solver, its harness forms
  for C2 and C3 tried on controls of their shapes before the targets'
  packages.
- **The bounded model checks of C2 and C3**, in M22-4c and M22-4d, by
  CBMC 6.8.0 in the verifier's image, offline, with MiniSAT 2.2.1 and
  with cvc5 1.3.4, the qualified pairs, never Z3. Per form: T2's harness
  preprocessed without `BE_MVP_RESTART`, T3's with
  `-DBE_MVP_RESTART -DBE_MVP_MGMT_HOLD`; `--arch riscv64` with M8's checks
  of bounds, pointers, and both overflows; each precondition clause an
  assumption, never weakened to reach a case; each clause that an
  assertion can state, a property by name; `--unwinding-assertions` with
  `--unwind 5`, the four records and the loop's exit, not Leaf A's bound
  for three entries. A deliberately false assertion after a reachable
  return must fail; after contradictory assumptions it must be
  unreachable. Check case coverage separately, without unwinding
  assertions in the coverage run, as M8 does. Witnesses must be within
  the precondition: up to four records
  for the plain form (the specifications' §4.2), and two for the
  `restart` form, whose P3.7 (§6.2) admits only distinct ordered pairs of
  the two VS domains, so that counts of three and four are no positive
  witness there. A run killed at 600 s is no verdict. Each positive
  property requires SUCCESS from both pairs; a FAILURE from either
  fails it. Each negative control requires its own expected verdict.
  A non-result earns no credit. The
  suite's pass is its verdicts', not a runner's ("PASS means the
  qualification ran and is recorded, whatever its outcome", M8's
  qualification runner). Leaf A's arm stays as it is: with no restart
  define, it checks neither T1's second closure nor the translator.
- **Each target's mutants, chosen in advance:** M8's generator,
  `mvp/verify/tools/mutate.py`, unchanged, for its candidates; for each
  function and each active form (T1's five functions, one text; T2's
  function without `BE_MVP_RESTART`; T3's with it), the candidates whose
  edit changes that form's active target tokens, not its line markers
  (the generator skips directive lines, not inactive blocks, and T2 and
  T3 share one body). Sort the active candidates in the generator's
  order and take `random.Random(0x4d3232).sample(active, min(24, n))`
  for each function and form, `n` the length of `active`. Sort each
  sample in that same order. Each is
  listed with its digests and frozen before any run, a whole copy of the
  unit with its one edit, carried through the extract, the translation,
  and the host oracle, and T1's are run over both closures. An edit that
  changes no active text is refused for that form, never counted as
  equivalent.
- **A catch, a non-result, and a survivor:** a mutant is caught only by a
  closed refutation of the frozen obligation on its semantics, from a
  concrete input that meets the precondition (M22-R11); a failed proof
  attempt is recorded apart, never a catch. A mutant not refuted is
  unobservable by the oracle only when every host test that compiles the
  target (H0 to H2 for T1, H0 and H1 for T2, H2 for T3; 4.1), built by
  both compilers with it, completed and matched the original's passing
  run; a build error, a crash, or a timeout is a non-result, not that
  verdict. A difference within the precondition, or a mutant left
  unclassified, blocks the package's exit; one observable only outside
  the precondition is shown so, and is a contract finding for the
  responsible human (the host tests pass null inputs to the decision,
  outside C1's precondition).
- **The vacuity witnesses** of the specifications' §10, each a theorem: a
  call that meets each precondition, the helpers' among them, and the
  antecedent of each relation, R3-P's among them; a contradictory
  relation is detected as a contradictory precondition is, and an
  impossible postcondition is refuted on the actual forms.
- **The obligation list**, `mvp/verify/contracts/obligations.txt`, frozen
  with the statements: C1 over each of T1's closures with each helper's
  contract, R1-T and R1-C, C2, R2-T and R2-C, C3, R3-T and R3-P, each
  witness, every control statement, each supporting lemma, and each
  premise with its discharge or its named gap. The suite checks the
  full list for the current package. The family's gate checks the
  model modules' part of it against their statements and reports.
  Both refuse any missing or extra obligation, statement or report.
- **The integrity checks**, recorded apart and never counted as catches:
  the extract's, the regeneration's, and the manifest's comparisons, and
  a digest's or a binding's failure (4.10).
- **The reports:** an assumption report for each statement and supporting
  lemma, which must read "Closed under the global context", and the
  escape-pattern check over each module, `native_compute` refused beside
  it.
- **Where each runs:** the controls, the mutants, the witnesses, the
  differential runs, CBMC's checks, the obligation list, and the reports
  in the suite `contracts`; the modules and their reports again in
  `./be model-check`; the host row in `./mvp/mvp check` and within
  `verify`. Each control passes in the row assigned to it, not in every
  gate. M22 adds no gate: these run inside gates (5.4).

**Why.** M22-R11 and rule 5 ask each of these. The controls hold the
semantics written afresh to the verdicts that the qualification froze,
and the new groups hold it to the constructs and the footprint that the
qualification did not try. The host tests are the oracle that the plan
names for stage 2 (M22-R11), and the inventory finds which compile each
target (4.1). M8's generator and the qualification's seed fix the
mutants before any run, and a form's active text decides which of them
it can see.

### 4.10 What each result binds, and its record (decision 11)

**The decision.** Each of T1 to T3's results binds, and its header
names:

- for each context that it covers: the dependency list that its
  compiler wrote, each file with its SHA-256 (the unit, the eleven
  headers that the target digests name, and, in the ten compiles that
  include it, `/usr/include/stdc-predef.h`); the flags, the defines
  (T3's `BE_MVP_RESTART` among them), and the predefined macros; the
  compiler, by its role in the tool lock; and the inventory's identifier;
- each class's digests, of the definitions and of the closure, and the
  images' mapping to the contexts;
- the specifications' SHA-256, `bcac1bb2…`, and C1's, M8's Revision 1,
  `aeb75682…`;
- the model's modules that it imports, `Concrete.v` and
  `LifecycleModel.v` with their own imports, by SHA-256;
- the semantics' modules, the statements, the proofs, and the obligation
  list; the translator's and Cerberus's executable's sources and
  executables, the runtime, and the search path; the extract and the
  translation; the front end's command and options; the extractor, the
  correspondence checker, the controls, the corpora, the oracle's
  inputs, and CBMC's harnesses;
- the tools' pins: Rocq's NEVRAs, the verifier's recipe, base image,
  `closure.txt` and `sources.txt`, the built image's identity and tag,
  the host and evaluator pins, the tool manifest and the invocation's
  input and output manifest, with their SHA-256 digests.

Identities are compared normalized, the clone's path written as a fixed
word, as the inventory's identifiers are, and the raw ones are kept
beside them, since the texts' line markers hold the path. Equal tokens
are not taken for equal choices of the implementation: compare the
predefined macros, layouts, signedness and expression types too. A
single translation may serve multiple contexts only when the comparison
shows the same semantics for the operations and objects it uses.

S3-C.4's rule holds: "a failure is a stop and a stale run downgrades the
row".

**The records.** The run at the baseline is kept under
`mvp/results/<date>-m22-contracts/`, with its `MANIFEST.sha256` and a
file that names the signed baseline commit and, apart, the tool and
proof revision overlaid on it: the suite's log, each report, the bound
inputs' digests, the mutants' lists and verdicts, the differential runs,
and the restore check's outcome. Each run again before a landing keeps a
record of its own, naming its tree. Neither names a candidate's tree:
the candidate's gates' record, a `MANIFEST.sha256` beside an `rc.txt`
with one `candidate_tree=` line, lists the contract records' manifests
by SHA-256, so that the ledger holds each row to both (4.11). The
evidence page, `planning/mvp-m22-evidence.md`, gives the runs, the
layer table function by function at the baseline, and the departures and
readings, as the earlier evidence pages give theirs.

**When they run again** (the plan's 4.6), in the order of 5.3: before the
first baseline run, and at each move of the base, the premises of both
pages read again; at the baseline, every result, the layer table, and
the inventory, and that run is the result's evidence (a changed verdict
is stop 7); before each range lands, on its last integration tree after
its rebase, the inventory found again, each result's bound inputs
compared with the baseline's, the inputs that the verifier's records
bind (`mvp/verify/tools/litmus.py`'s `INPUTS`) compared apart, and every
result whose inputs differ, every new member of a class, and every new
class run again; and at any change of the specifications, which
re-freezes them.

**Why.** The plan's 4.6 asks this binding, S3-C.4's re-proof rule. The
classes let one run cover every context that gives the same text, so
that a context that the inventory finds later is covered only once it is
shown to be of a class. A record's digests hold its files, not the tree
that it ran on, so the contract records and the candidate's gates'
record are kept apart and linked (4.11).

### 4.11 The claim ledger (decision 12)

**The decision.**

- **Three method terms**, allowed in a set's rows from M22's set on, as
  the proof about the abstract model is from M16's
  (`candidate_methods()` in `mvp/tools/claim-ledger.py`): "C-level
  contract proof", S3-C.7's term, for a contract closed; *C-to-model
  relation proof*, for a relation's theorem closed without its
  corollary; and "refinement under S3-C.4's relational target", for
  R1-C or R2-C closed. None holds a word that the tool's `OVERCLAIM`
  refuses. CBMC's checks are named in a row's evidence, never as its
  method.
- **The set `M22 candidate`**, its page `mvp/docs/claim-contracts.md`
  (the plan's Q7), with no counts: the M21 design's form that requires
  none, if M21's result has landed by M22's cut, else a form of the same
  shape for M22's set; `counts_form()` keeps every earlier set's.
- **The tool's change**, with cases that fail without it: the three
  terms refused in every set before M22's and admitted in M22's; the
  form that requires no counts taken by M22's set; for M22's set, each
  claim row citing both its contract record and the candidate's gates'
  record, which must list the contract records that the row cites and
  name the set's tree on its one `candidate_tree=` line, required once
  the set names its tree, at the result, with no future tree asked
  before the gates; cases for a record of another tree and for a missing
  link, each run apart from the counts' check, which a set with no
  counts passes without a slot; and every earlier set's check run on the
  tree's ledger, its output unchanged.

**Why.** The ledger tool's vocabulary has no term for a C-level contract
(the plan's 3.7), and its form of counts fails a later set that counts
other things; M22's result counts nothing, as M21's does not. A digest
holds a record's files and not its tree, and the counts' check asks
nothing of a set with no counts: the link to the candidate's gates'
record is what binds each row to the result's tree, as the M21 design's
two records are bound.

### 4.12 The claim's words, and the sentences that the result makes untrue (decision 13)

**The proposed words**, on the claim page of 4.11, decided at the result
under S3-C's stop (d), for each of T1 to T3 that closes: of T1, a
C-level contract proof of M8's contract in Revision 1, and refinement
under S3-C.4's relational target of stage 1's `denial_decide`, of that
function alone; of T2, the same of C2 and stage 1's `mgmt_decide`; of
T3, a C-level contract proof of C3, and its relation to the lifecycle
model's `decide` closed as a theorem in form (a), for the calls that the
hypotheses H admit, with R3-P for those that check 2 refuses. Each
contract is stated for the calls that meet its precondition, and each
relation for its related inputs under its named hypotheses. Each names
its source text at the baseline commit, the compile contexts of its
classes, the semantics of 4.4, Rocq 9.3.0, and its assumptions. A
required result not obtained is said as stop 17's decision names it.

**The limit**, with them: each contract applies only to calls that meet
its precondition, and each relation only to its related inputs under its
named hypotheses (for R3, H, whose H.1 is a premise); compiled execution
is assumed, what the locked compilers, the assembler, the linker, and
the executor make of the C; the semantics' trusted parts (4.4) and the
trusted checking steps (4.3), its relation to Cerberus's semantics
resting on differential tests; stage 1's interleaving semantics and
premises, and the lifecycle model's hypotheses, where a relation uses
them; the arguments that the monitor passes are not shown to be the
state that they stand for (S1's H22: "Captured inputs carry a separate
correspondence obligation"), and no concurrent protocol, image
behaviour, or hardware follows; R3's one exception, the test call under
`BE_MVP_RESTART_TEST_SKIP_INVOLVED`, outside R3 and covered by C3's
statement; where a result narrows, each missing link named as an
assumption, and "refinement" said only of a closed corollary; every
other function, form, and image covered as the earlier claims say, and
by nothing of M22's, the CHERI-aware monitor's compiled C among them;
nothing ran on a board; and the required limit's closing sentence, "It
is not formal verification, hardware validation, or certification."

**The accepted sentences that the result would make untrue, or that it
bears on**, of the release that holds it, each accepted one kept word
for word (S3-F.3; S3-F.4's Q72), and named on the claim page's prose,
which says what M22 adds; the rows' names stay outside the clause and
the limit that the ledger matches, since a set's text may not name
another set's row:

- the required limit's sentence on the implementation, in
  `mvp/docs/claim.md`, which says that "the denial path, the management
  decision" are covered "by host tests, image and capture checks,
  emulation, and the board runs, and by nothing else": untrue of T1 to
  T3's source text once their results close;
- its third review item, "so no monitor function has a C-level contract
  proof and the required limit's sentence on the implementation stands
  unnarrowed": untrue once one closes;
- the MVP README's item "No formal result:", whose exclusion would no
  longer describe the functions with results, to that extent alone;
- the claim ledger's rows C-57 and C-58, stage 1's claims of the denial
  and of a management request, whose evidence is the model's. C-57's
  note on the denial decision's C describes M8's outcome, not a later
  result. C-58's whole handler stays outside. U-08 and U-09, the unproved boundary of
  the denial decision and of the management decision (the plan's 3.4),
  describe broader paths than M22's three functions and are not
  overturned whole. U-18's exclusion of C from stage 1 stays true
  ("the model is an abstraction read from the sources by symbol, not a
  refinement"). Its separate statement that what stage 1 leaves out
  is covered by the listed methods "and by nothing else" would need
  the new page beside it for the functions with results;
- the guide's account of `verify`, that it "proves no monitor function's
  C-level contract, and the claim says so": a maintained page's account,
  which M22-5 brings up to date when `verify` gains the suite.

The guide's and the MVP README's lines that M22-5 writes point a reader
to the claim page. M8's pilot stays inconclusive, and the two leaves of
M8's pilot keep their verdicts.

**Why.** The plan's section 9 sets what may be said, and when; its
section 12 keeps `mvp/docs/claim.md` word for word, its required limit's
sentence on the implementation and its third review item among it, and
has M22's page say what M22 adds beside it.

### 4.13 What is left (decision 14)

**The decision.** Each is named for a later plan, or for a change that
M22 does not make:

- the plan's 4.7: the other candidates of its 3.5, the focus parser and
  the acknowledgement window's step among them; every compile context of
  the unit that no result covers; the other forms of the tail, and the
  CHERI-aware monitor's vector, tail, and compiled C; the C between the
  vector and the tail; the path that item 208 names, and item 207's park
  (Q9); a frozen coding profile for the restricted C, which the
  inventory's constructs inform; and stages 4 and 5, milestone 9's;
- T4 and T5, with stage 3's model, its cut points, and the four ELFs'
  bytes (4.6), and the revisit of stage 3's method, not started;
- the CHERI-aware monitor's compiles of the unit, listed and not
  captured (4.1);
- the comment of `enum be_mvp_target_state` in `mvp/src/mvp.h` (lines
  1131 to 1135 at `a7882634`), which says that `STALE` "is refused
  before the decision (4.4)": the C passes a stale notification with no
  bits to T3, which answers `SBI_ERR_INVALID_PARAM` at check 2; an open
  item that M22-5 proposes in the MVP README, since M22 changes no
  monitor source (M22-R1);
- the `restart` form's contract comment (lines 1474 to 1484), which says
  "a target RESTARTING, or a request STALE, is
  %BE_MVP_SBI_ERR_INVALID_STATE, whatever the function", and, apart,
  "zero @bits are %BE_MVP_SBI_ERR_INVALID_PARAM": the one stale request
  that the caller passes, a notification with no bits, T3 answers at
  check 2; a second open item, in the same way;
- the two statements of 4.1 that no longer hold, the README's on the
  executor and `mvp/src/mvp-restart.h`'s on its pure function, open items
  in the same way;
- RefinedC's development snapshot that declares Rocq 9.3.0, the
  responsible human's to take up or not (S3-C.4's words);
- the findings of 4.2 that concern other projects' tools, his to report
  or not (rule 11).

**Why.** M22-R1 keeps the monitor's source unchanged, so the comments
wait for a change of their own; stage 3 left with its part of M22-2
(2.1); and the rest is the plan's 4.7, by its own reasons.

## 5. The build (decision 15)

### 5.1 Work packages

| WP | Needs | Delivers | Exit |
| --- | --- | --- | --- |
| M22-4a | This page, signed | First, and before any work on a target, the qualification's completion on controls (4.3): the semantics, its facts, forms, and tactics; the extractor and the translator; the host row; the correspondence check; the differential runner; the suite `contracts` with its builds; the tool manifest with its check; the controls kept as tests, with the front end's checks' own controls (4.9); the scorecards; the gate's extension (4.8); the restore check (4.2) | The recorded pass of 4.3 before qualification and selection for T1 to T3, else stop 5; every control as frozen, in its assigned row; the restore check passing on the mirror; `./be model-check`, the model's evaluator and `./mvp/mvp verify` with every suite, earlier verdicts unchanged; a whole `./mvp/mvp check` from a clean clone, every target image equal byte for byte; the partial lists of 4.8 |
| M22-4b | 4a, its route chosen | T1: its extracts and translations for its classes; C1 with the helpers' contracts, R1, R1-T, and R1-C, over both closures; its witnesses, its corpus, and its mutants with their oracle | C1, R1-T, and R1-C closed, each report closed under the global context; every mutant caught, or shown unobservable by the oracle, or a contract finding, none unclassified; T1's modules and obligations in the lists; at the bound of 5.5, stop 5 if C1 has not closed, else stop 17 |
| M22-4c | 4b | T2: as T1's, for C2, R2, R2-T, and R2-C; CBMC's bounded model checks of C2 | As 4b's, with T2's; stop 17 at its bound |
| M22-4d | 4c | T3: as T1's, for C3, R3 with H and α, R3-T, and R3-P; CBMC's bounded model checks of C3 | As 4c's, with T3's |
| M22-5 | M22-4, signed | The words and the gates: every result, the layer table, and the inventory run again at the baseline (4.10), and the restore check; the claim's page and the ledger's set, with the tool's change (4.11); the guide's and the MVP README's lines and open items (4.13); the disclosure; the glossary's and the roadmap's lines; the evidence page and the result's record; M8's target digests and litmus record derived for the candidate; the gates at the result's candidate, one exact commit | The gates pass (5.4), with the lists of 4.8 and 4.9 whole but for what a decision at stop 17 names; a whole `./mvp/mvp check` passes at the result's tree once the ledger names its evidence; the result's review round is answered |

M22-4a's tooling comes first, and no work on a target before its rule
has passed; then T1, as the plan's section 8 has it, then T2 and T3, the
smaller first. A checkpoint report goes to the responsible human after
each package; none needs a decision but at a stop. M22-4's packages are
scratch commits of one range, in a clone of its own, until that range,
the build's, is reviewed, checked, and staged; he signs it before
M22-5's range, the result's, is staged over it, so that the candidate's
records are derived from signed inputs.

### 5.2 The changes, by file, and what stays byte for byte

**New:** the modules and the script of 4.8; under `mvp/verify/`, the
suite's driver `tools/contracts-arm.py`, the source reader
`tools/contract-extract.py`, the host row's tool
`tools/contracts-host.py`, the correspondence checker
`tools/contract-correspond.py`, the tool manifest's check
`tools/contracts-licences.py`, and `contracts/`, which holds the
translator's source, the controls, the corpora with their expected
outcomes, the mutants' lists, the obligation list, the tool manifest,
and CBMC's harnesses of C2 and C3; `mvp/tools/verifier/restore-check.sh`;
and at M22-5, `mvp/docs/claim-contracts.md` with its rendering
`mvp/docs/claim-ledger-contracts.md`, `planning/mvp-m22-evidence.md`,
and the result's records under `mvp/results/`.

**Changed:** `mvp/tools/verifier/verify.sh` (the suite's invocation
and its inputs, including the staged archive and host manifest);
`model/Makefile` (the gate's line, put to him by name, 4.8);
`mvp/tools.mk` (the host row, in `tools-check` and before the suite in
`verify`); and at M22-5, `mvp/tools/claim-ledger.py` (4.11),
`mvp/docs/claim-ledger.json` and `claim-ledger.md`, `mvp/docs/guide.md`,
`mvp/README.md`, `mvp/docs/ai-assistance.md`, the planning pages'
entries, and the records derived at the candidate
(`mvp/verify/target-digests.txt` and `mvp/verify/litmus/sequences.txt`,
with their ledger pins and notes).

**Unchanged, byte for byte:** every path of M22-R1, every accepted proof
module and existing model gate script, and every target image; `mvp/Makefile`;
the verifier's `Containerfile`, `closure.txt`, and `sources.txt`, and so
its image; `mvp/tools/licence-manifest.py`; the MVP's tool lock, the
model's lock, and the evaluator's closure; M8's suites, their tools, their
expectations, and its verdicts; and every claim page and every earlier
set of the ledger, but the pins and notes named above.

### 5.3 How the ranges land

- **Two ranges** on the branch `m22` (the plan's section 7): the
  build's, M22-4, and the result's, M22-5, each staged for the
  responsible human's sign-off, the build's first.
- **The baseline** is MVP 2.0's release commit (Q1). Until it is
  signed, M22-4 runs as scratch against the signed `main` of the day.
- **The order**, proposed for the sign-off (the plan's 4.6): before the
  first baseline run, and at every later move of the base, the premises
  of both pages are read again (below); then, before the build's range
  lands, every result, the layer table, and the inventory run at the
  baseline, the signed baseline's inputs named apart from the tool and
  proof revision overlaid on them (4.10); before each range is staged,
  on its last integration tree, the comparisons of 4.10, every changed
  result and every new member or class run again, and `./be model-check`
  and `./mvp/mvp verify` with every suite, M8's verdicts compared with
  the last accepted ones; and the same again at each later change. Both
  trees, the inputs, the comparisons, and the runs are kept; scratch
  records stay apart from signed ones, and the committed records are
  derived only from signed inputs equal to the candidate's.
- **They land on `main` only after the release before M22's own is
  cut** (S3-F.3; stop (t)), rebased on that cut, with their checks and
  the comparisons of 4.7 and 4.10 again.
- **At each move of the base**, the baseline and the cut among them, and
  before the first baseline run, the premises of this page and of the
  specifications are read again, and one that has moved is stop
  15: the targets' classes and their members; F1 to F8, the callers'
  facts; the fact sheet's declarations and layouts; stage 1's
  `denial_decide`, `mgmt_decide`, and `granted`, and the lifecycle
  model's `decide`, `on_request`, `requester_ok`, and `wf`; M8's Revision
  1's SHA-256; and the verifier's pins.
- **Hosts** (rules 12 and 13): development on the cloud virtual machines
  first, the public line's material alone; proof runs on the workstation
  where that helps, on the responsible human's word, never beside a
  check of record; every run of record on the workstation.
- **Reviews:** three rounds, as the plan's rule 14 sets them: this page,
  the build's range, and the result, each by an independent reviewer of
  another model family.

### 5.4 The gates

At the result's candidate, one exact commit of M22-5, from clean
checkouts, the gates that the plan lists, those that S3-F.4's step 3
sets at M22's release candidate: the M18 design's 7.3 (the MVP's tool
lock; `./mvp/mvp check`; `evaluate`; the U-Boot rehearsal;
`kernel-repro`; `./be model-check`; the model's evaluator; `verify`,
with every suite; the CHERI check; and the board's build gate, which
runs nothing on the board), with each gate that a result landed before
M22's cut has added, the M20 design's `runtime-repro` if its results
have landed. The list is derived at that cut. M22 adds no gate: its
checks run inside `verify`, `./be model-check`, and `check`. Then a
whole `./mvp/mvp check` at the result's tree once the ledger names its
evidence. The minor release that follows by S3-F.4 has a candidate of
its own, at which every gate runs again, none reused. Beside them: a
whole `./mvp/mvp check` from a clean clone at each of M22-3's three
commits, this page's among them (the plan's M22-3 exit); and the build's
range's own checks before it is staged.

### 5.5 Soft limits and bounds

**Soft limits, by kind**, counted as the M18 design counts: added lines
neither blank nor comment alone, each kind M22's own, from the commit
before M22-4's first, over the range as one diff; generated files and
data that a tool writes (the extracts, the translations, the mutants'
lists, the ledger's rendering) are not counted, and lists written by
hand (the obligation list, the tool manifest) are. Each estimate starts
from its basis in the record and allows for the growth that the record
shows: probe 4b's 1.5 times its estimate overall, and 4.7 times in its
forms and tactics; M18's model 1.7 to 3.4 times its design's estimate
(5,137 counted lines against 1,500 to 3,000); M16's test tools 3.2 times
their design's limit (6,983 against 2,200); and M8's plan, whose
estimate "undershot by about four times". Each limit is about 1.3 times
its estimate's high end, a choice of this page, not a measured rate.
They stay limits, never quotas, each a stop when it is reached (stop
10), and only the responsible human re-sets one; each stands alone, and
their sum is no budget that one kind may borrow from. Proposed for the
sign-off (D-Q3):

| Kind | What it counts, and the obligation that it serves | Basis in the record | Estimate | Soft limit |
| --- | --- | --- | --- | ---: |
| The semantics | Its definition, traces, facts, contract forms, and tactics (rule 7; the specifications' §1) | Probe 4b: 676 and 475, the forms 4.7 times their estimate | 1,700 to 3,000 | 3,900 |
| The source reader and the translator | The extract tool and the translator, the opaque `char` storage and a member's address among its constructs (rule 7; M22-R3) | The translator, 498; M8's `token-equal.py`, 464 lines in all | 900 to 1,600 | 2,100 |
| The front end's checks and the differential runs | The correspondence checker, with its parser and its seeded faults, and the differential runner (rule 5's third condition; rule 7) | The differential drivers, 352; M8's `wp-arm.py`, 1,056 lines in all | 1,600 to 2,900 | 3,800 |
| The statements | C1 to C3, the helpers' contracts, R1 to R3, H, α, the witnesses, and the obligation list (M22-R4, M22-R9) | A control's contracts, 49 to 79 lines for 4 to 10 lines of ACSL; C1 is M8's section 4 | 1,100 to 2,100 | 2,800 |
| The proofs | Each target's proofs, over both of T1's closures, the footprints over traces and the two-run dependences among them, and their library (M22-R6) | A control's proofs, 69 to 87 lines, and its script, 14 to 45, for 9 to 16 lines of C; T1's five definitions span 113 source lines, the decision's 71, T2's 85, and T3's 91 (the inventory) | 3,200 to 6,000 | 8,000 |
| The checks | The controls kept as tests, groups 10 to 13 among them; the mutants' driver by form, with its classes of outcome; and CBMC's harnesses of C2 and C3 (rule 5; M22-R11) | The qualification's controls, about 1,900, and its generators, 230; M8's Leaf A harness, 427 lines in all, and its driver, `cbmc-leaf-a.py`, 457 | 3,800 to 6,200 | 8,100 |
| The suite, the gate, the suite's builds, the restore check | The suite's driver and line, its builds and the manifest's refusal; `run-contracts.sh` and its line, with the obligation list's check; and `restore-check.sh` (M22-R9, M22-R11; the succession plan's checks) | M18's `run-lifecycle.sh`, 853 lines in all; M8's arms' drivers, `cbmc-leaf-a.py` 457, `cn-arm.py` 564, and `wp-arm.py` 1,056 | 1,200 to 2,100 | 2,800 |
| The host row | `contracts-host.py` and its rule: the contexts, their dependency lists and macros, the extracts, Clang's trees, the host oracle, and the manifest (M22-R10, M22-R11) | M8's arms' drivers, as above | 700 to 1,300 | 1,700 |
| The tool manifest and its check | The manifest written by hand, and `contracts-licences.py` (rule 6) | `mvp/tools/licence-manifest.py`, 493 lines in all | 200 to 450 | 600 |
| The ledger tool | `claim-ledger.py`'s terms, form, link, and cases (Q7; 4.11) | M20's change, about 40; M21's estimate for its bundle's tool and the ledger's together, 300 to 1,300 | 150 to 600 | 800 |
| Everything else | The monitor, the firmware, the guest, the scenarios, the accepted model files but `model/Makefile`'s line, the litmus tests, M-mode | None | 0 | 0 |

The estimates sum to 14,550 to 26,250 lines and the limits to 34,600,
where the draft that the review read had 10,580 to 17,800 and 25,000:
its fixes added the traces and the dependences to the semantics and
the proofs, a correspondence check in place of a printer, the host row,
the tool manifest, the obligation list, and the controls' new groups,
each for the obligation that its row names.

**The bounds of the plan's 4.8**, proposed for the sign-off (D-Q3), in
active days counted as the qualification counted its days (the clock
between the records' times, the waits included, eight hours a day),
from each package's start; and a box of four hours for each check of a
module, under its host's container cap, a check past it being a
non-result: a box proposed here, after the qualification's design,
which set four hours a step, and neither a result of the qualification
nor a change of its clock (its probe 4b's step 20 had a box of
5,400 s):

| Result | Bound, proposed | The draft's estimate | At the bound, not closed |
| --- | --- | --- | --- |
| T1: C1, R1-T, R1-C | 12 days | 10 days | Stop 5 if C1 has not closed; stop 17 otherwise |
| T2: C2, R2-T, R2-C | 5 days | 4 days | Stop 17 |
| T3: C3, R3-T, R3-P | 10 days | 8 days | Stop 17 |

The basis: the qualification counted 8.88 days on its clock, of which
probe 3 took 6.73; the rest, about 2.2 days, held probes 1, 2, 4a, and
4b, the premises tool's design and qualification, and the report. A
target's text is about five to ten times a control's, and the
compositional method is new (4.4). The traces and the two-run
dependences, and T1's two closures, raise the proofs' high end from
4,500 lines to 6,000; the 20 to 25 percent more time is a judgement,
not a measured rate. T1 comes first and carries the method's risk; T2
is one function with one loop; T3 has eighteen `if` statements, two
loops, and R3's hypotheses. The longest control's proofs took 28
minutes, inside the box. M22-4a has no bound of the plan's 4.8, which
bounds results: its first part ends at the rule's pass, or at stop 5.

**This page** is held to 2,100 lines. The responsible human re-set
section 10's limit of 1,500 (`m22 design limit: 2100`, 2026-12-22,
10:10Z) before the revision began. This page has 1,808 lines.

## 6. What the sign-off decides

The sign-off of this page's commit decides each of these by name, and
no more:

1. **The route** (D-Q1, answered `m22 route: complete in 4a`, on
   2026-12-22 at 10:10Z): no stage-2 route is qualified or chosen by
   this page. His answer changes the plan's order in its section 1 and
   section 6, decision 3; this page registers the rule of 4.3, by which
   the direct route is qualified, and then chosen for T1 to T3, only once
   M22-4a's first part has passed it on controls; no target work before;
   a failure, stop 5. The sign-off decides the rule's text, not its
   outcome. Its conditions follow the recommendation that he adopted
   with the succession plan (the plan's decision record, 2026-12-22,
   07:03Z): "Before choosing a route, document", in its words, "which
   mature open tool or small trusted checker checks each specialized
   output".
2. **The tool image** (D-Q2; the plan's section 12, "Named now"): the
   verifier's image unchanged, with the suite's builds of the translator
   and of Cerberus's executable, the suite `contracts`, the host row in
   `check` and within `verify`, and the tool manifest with its check
   (4.7); the new modules and the gate's extension of 4.8, for which
   alone S3-C's stop (e) is lifted, the extension being one line of
   `model/Makefile`, an accepted model file, put to him by name with its
   point of re-proof (4.8), stop 1 if this sign-off does not cover it;
   and the ledger tool's change for M22's set (4.11). Any other change of
   a lock, a closure, a source list, or the recipe is stop 8.
3. **The readings:**
   - open tooling's scorecard as each mandatory tool's card passing on
     its recorded evidence alone, criterion by criterion, a gap recorded
     being no pass (4.3); this page decides no pass for a cell that the
     record leaves open, Cerberus's criterion 4 and the criteria that
     have no third party to score for the project's own tools among
     them: the completion settles each with evidence, or the route is
     not qualified;
   - rule 9's "written afresh" beside decision 10's controls "kept as
     tests": the controls written again from 4.9's list;
   - Q8's "in the design" as 4.1 holds the table, function by function
     at the baseline in the evidence page (D-Q4);
   - M22-R11's "its pinned image" as the verifier's image (4.7);
   - the compositional method within the route's qualification, since
     the kernel checks every proof (4.4);
   - the succession plan's "Before relying on a result" as the restore
     check's runs of 4.2.
4. **The departures**, recorded where they were made: the plan's order
   in its section 1 and section 6, decision 3, changed on his answer to
   D-Q1 (4.3); the M18 design's 4.4 sentence on check 2 and the
   staleness, which the specifications depart from on `stop 4: follow
   the code`; and the specifications' two exceptions to their drafter's
   rule, the fact sheet and F1 to F8 (2.2).
5. **The names** (D-Q5), each a proposal that this sign-off decides: the
   files of 4.8 and 5.2, with the family's prefix `Contract`; the suite
   `contracts` and the host row `contracts-host`; the three method terms
   of 4.11; the set `M22 candidate` and its page
   `mvp/docs/claim-contracts.md`; and the records under `mvp/results/`.
6. **The soft limits and the bounds** of 5.5 (D-Q3), each proposed; this
   page's own limit is his, re-set to 2,100 (`m22 design limit: 2100`).
7. **The claim's words** of 4.12, proposed now and decided at the
   result; and the accepted sentences that it names, kept word for word.
8. **M22-2's records**, held here condensed (4.1, 4.2) as the facts
   that the design rests on, evidence for nothing; and what is left
   (4.13), the two comments of `mvp/src/mvp.h` two open items at M22-5.

## 7. Questions, and their defaults

This page's own questions. D-Q1 is answered; each other default stands
unless the responsible human answers otherwise before the sign-off. The
plan's defaults stand subject to the decisions in 2.1, including the
change of order for Q6, the new bound for Q12 and the removal of
stage 3 under Q4.

| # | Question | Default | The alternative |
| --- | --- | --- | --- |
| D-Q1 | When the direct route's qualification completes, and its selection | Answered, `m22 route: complete in 4a` (2026-12-22, 10:10Z): in M22-4a's first part, on controls, by the rule of 4.3, before its selection and any target work; a failure, stop 5 | Put to him beside it: the qualification completed in scratch before this page is staged; or stage 2 with no route, stop 5 at once |
| D-Q2 | Where the results are checked | The suite `contracts` in the verifier's pinned image, unchanged, the check of record, which builds the translator and Cerberus's executable at each run; the same modules in `./be model-check`; the host row under the tool lock (4.7) | A step of the recipe for the executable, with its point of re-proof; or a check of its own, in an image of its own, added as a gate |
| D-Q3 | The soft limits, and the bounds of the plan's 4.8 | 5.5's, proposed: the kinds' limits, the bounds of 12, 5, and 10 days, and the box of four hours | Others, given in the reply |
| D-Q4 | The layer table's extent | The file table, the totals, the mixed files' splits, the counts of pure functions, and the candidates, at `c9042f84`; function by function at the baseline, in the evidence page (4.1) | The whole table here, about a thousand lines more, with this page's limit re-set |
| D-Q5 | The names | Those of section 6, item 5 | Others, given in the reply |
| D-Q6 | The tools beside the direct route | CBMC's bounded model checks of C2 and C3 in the suite, in their packages; WP in scratch alone; M8's arms unchanged; CN no use of M22's (4.3) | CN's arms for T2 and T3 too, each with its ownership precondition established first; or nothing but M8's arms |

## Review record

One independent, read-only, automated review round of the first draft
by a reviewer of another model family (the plan's rule 14) reported
26 findings: four blockers, eighteen major and four minor. All were
taken. The blockers concerned selection before qualification, the
denial decision's types and member address, the footprint throughout
execution, and the translator's build context. The owner checked the
revision; the page did not go back to the reviewer. The project's
internal records hold the findings and their disposition.

## Status record

```text
mvp_m22_design=accepted-if-its-proposing-commit-is-on-the-public-main-with-the-responsible-human's-sign-off;otherwise-proposed
mvp_m22_design_rests_on=the-M22-plan;c9042f84;the-specifications-frozen-by-hash;bcac1bb2;M22-2's-records-held-condensed
mvp_m22_design_stage_3=left-on-the-responsible-human's-m22-isa-no-stage-3;T4-and-T5-left;the-revisit-later-work-not-started
mvp_m22_design_route=no-route-qualified-now;on-m22-route-complete-in-4a-the-direct-route-qualified-in-M22-4a's-first-part-on-controls-by-the-registered-rule-then-chosen-for-T1-to-T3;else-stop-5
mvp_m22_design_semantics=the-project's-restricted-C-semantics-in-Rocq;written-afresh;each-access-traced;Cerberus's-front-end-at-68bdc84b-held-to-Clang's-typed-tree;differential-tests-against-its-executable-semantics
mvp_m22_design_succession=Cerberus's-succession-plan-as-adopted;its-custody;a-restore-check-before-any-result-rests-on-Cerberus
mvp_m22_design_relations=R1-and-R2-with-their-theorems-and-refinement-corollaries;R3-in-form-(a)-with-R3-P;as-frozen
mvp_m22_design_tool_image=the-verifier's-pinned-image-unchanged;the-suite-builds-the-translator-and-Cerberus's-executable;a-suite-contracts;a-host-row-under-the-tool-lock;a-tool-manifest
mvp_m22_design_model=new-Contract-modules-under-model/proof;run-contracts.sh;model/Makefile's-one-line-put-to-him-by-name
mvp_m22_design_beside=CBMC's-bounded-model-checks-of-C2-and-C3-in-their-packages;WP-in-scratch;M8's-arms-unchanged;CN-no-use-of-M22's
mvp_m22_design_work_packages=M22-4a-the-tooling-and-the-route's-qualification-on-controls;M22-4b-T1;M22-4c-T2;M22-4d-T3;M22-5-the-words-and-the-gates
mvp_m22_design_bounds=proposed;T1-12-days;T2-5-days;T3-10-days;four-hours-a-check
mvp_m22_design_authorizes=M22-4-and-M22-5
mvp_m22_design_questions=D-Q1-answered-m22-route-complete-in-4a;D-Q2-to-D-Q6-at-their-defaults
mvp_m22_design_limit=2100-lines-on-m22-design-limit-2100
mvp_m22_design_claim=none-before-the-result;mvp/docs/claim-contracts.md;no-count
mvp_m22_design_board=nothing
mvp_m22_design_sent=nothing
```
