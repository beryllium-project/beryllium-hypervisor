<!-- SPDX-License-Identifier: GPL-3.0-only -->
<!-- Copyright (C) 2026 James Morris <jmorris@namei.org> -->

# MVP 2.0 milestone M22 plan: formalization, for the decision functions, the trap vector, and the resume tail

This plan bounds milestone M22, the formalization that S3-C.2 of the
[MVP plan](mvp-plan.md) names in MVP 2.0's row:

> "Formalize" means: the project snapshot's stage 2 for the
> proof-bearing subset's decision functions and stage 3's cut-point
> contracts for the trap vector and the resume tail; stages 4 and 5
> stay with implementation-plan milestone 9

Plan revision S3-F, accepted on 2026-12-10 (`fee63d03`), says that
"Formalization, as S3-C.2 defines it, is not in MVP 2.0: it is a minor
release of its own (Q74)" (S3-F.2), and authorizes this plan (S3-F.3,
its row "Formalization"): S3-C.2's work, "with the proof targets that
M16's and M18's designs carry", against "A signed baseline that its
plan names (M18's result, or a later release); run again before any
landing that changes what it reads".

This plan chooses the targets, the bar, and the baseline: contract
proofs in Rocq of the two pure decision functions in M8's Leaf A unit,
`be_mvp_denial_decide` and `be_mvp_mgmt_decide` (in its plain form and
in its `restart` form), each related to a model where one has it; and
cut-point contracts for the trap vector, `be_mvp_trap_vector`, and the
resume tail, `be_mvp_arch_resume`, over the exact bytes of the plain
RISC-V monitor's images that the verifier's litmus record pins. It
changes no monitor source, no target image, and no accepted model
file; it runs nothing on a board, and sends nothing to anyone.

"Stage 2" and "stage 3" here are the project snapshot's verification
stages ([project snapshot](project-snapshot-mvp-1.0-rc2.md), section
8), not the stages of the implementation plan's "Selected concurrency
model".

The working name M22 is this plan's proposal, and the responsible
human's sign-off fixes it. "M22" is also a row's label in the
hostile-monitor tables of M11, which name no milestone.

## Status

**Proposed by the commit that adds this page**, on the public
development line, where each commit is prepared unsigned and the
responsible human signs it off and pushes it. If that commit is on the
public `main` with the responsible human's `Signed-off-by`, this plan
is accepted as written, with Q1 to Q13 at their defaults, with the
decisions that section 12 makes by name, and with its readings. Any
other answer needs a revised commit before the sign-off. The signed
commit differs from the one reviewed only by that line and its
committer date; if it must be rebased first, the internal record says
so. The project's internal records keep both commit IDs and the
instruction.

The commit that adds this page follows M18's result, which the
responsible human accepted on 2026-12-13 (`55edb503`). It changes the
text of no accepted document, and no file under `model/` or `mvp/`.

## 1. What M22 is

- **Stage 2, for two decision functions (Q2, Q3).** The denial
  decision, with its four static helpers, and the management decision,
  in its plain form and, as a target of its own, in `restart`'s. For
  each, a per-call contract (preconditions, result, memory footprint,
  rejection behaviour, and no undefined behaviour), closed in Rocq for
  the exact source text bound at the baseline; for the first two, the
  relation to stage 1's function, as a theorem, with a corollary that
  states S3-C.4's relational target; for `restart`'s, a relation to the
  lifecycle model's decision, never to stage 1.
- **Stage 3, for the vector and the tail (Q4).** For each symbol, in
  each of four monitor ELFs (the `two-guests` and `remap` scenarios',
  each built by GCC and by Clang), a cut-point contract over its bytes
  as linked, closed as a theorem in the semantics of a pinned
  `sail-riscv` release that models the H extension, qualified on the
  project's locked Rocq.
- **Specifications first, and qualification before any tool is chosen
  (Q5, Q6).** Each contract is drafted by a drafter that has not read
  the source that it is a contract of, frozen by hash, with the
  responsible human its reviewer of record, as D22 had it for M8; every
  candidate route first passes M8's controls and the open-tooling
  scorecard in scratch, and the design chooses among those that pass.
- **What M22 shows, if its result is accepted:** that, for the source
  text and the bytes that its results bind, each target meets its
  contract in the named semantics for every input that meets the
  contract's precondition; for the denial decision and the plain
  management decision, where the corollary closes, S3-C.4's relational
  target for that function (from every state related to stage 1's, the
  frame kept, the model's result returned, and the next states
  related), which S3-C.4 lets M22 call refinement, of that function
  alone; and for each stage-3 instance, that its bytes meet their
  contract in the pinned ISA model.
- **What it does not show:** what the compilers, the assembler, and
  the linker make of the C (stage 4, milestone 9's: compiled execution
  stays assumed); the concurrent protocol, which stays stage 1's under
  its premises, nor that the arguments that the monitor passes are the
  state that they stand for (S1 H22: "Captured inputs carry a separate
  correspondence obligation"); the C between the vector's call and the
  tail (the dispatch and the exit handler); any other function; for
  stage 2, any compile context of the unit that the inventory does not
  list as covered, the CHERI-aware monitor's among them; for stage 3,
  any other form of the vector or the tail, or any image but those
  four; the hardware, since the ISA model is a model and not the K3;
  and anything of a board, the firmware, or a guest.
- **What it does not change:** the monitor's source, every target
  image, the accepted model files, M8's verdicts, and every earlier
  claim page, `mvp/docs/claim.md`'s required limit among them (section
  12). It is planned to change no input that the verifier's records
  bind (section 8).

## 2. Inputs

- The MVP plan: S3-C.2; S3-C.4 (M8: the four layers, "refinement",
  the tools, the re-proof rule); S3-C.7; S3-C.8 (D22, and stops (d),
  (e), and (i)); its stop conditions 1 to 7; S3-D's stops; and S3-F
  (its row "Formalization", S3-F.4, and stops (r) to (t)).
- The [project snapshot](project-snapshot-mvp-1.0-rc2.md)'s section 8;
  the [implementation plan](implementation-plan.md)'s proof ecosystem,
  Cerberus/CN role, and binary-assurance staging; [open
  tooling](open-tooling.md); [CHERI alignment](cheri-alignment.md);
  [Architecture Model 0.1](architecture-model-0.1.md)'s cut points.
- M8's [plan](mvp-m8-plan.md), [specifications](mvp-m8-specifications.md),
  and [evidence](mvp-m8-evidence.md); the verifier,
  `mvp/tools/verifier/`, and its records, `mvp/verify/`; the model,
  `model/`.
- The [M16 design](mvp-m16-design.md)'s 4.14 and the [M18
  design](mvp-m18-design.md)'s 4.6 and 4.12; security model v1's
  Revision 7 (R7.6); S1's row H22 ([synthesis](he-to-be-synthesis.md)).
- The targets' sources, `mvp/src/mvp-sbi.c`, `mvp/src/mvp.h`, and
  `mvp/src/mvp-trap.S`, with `mvp/Makefile` and the image checker; the
  MVP README's layer table and its items 117, 125, 191, 194, 207, and
  208; the claim, `mvp/docs/claim.md`, and the claim ledger's tool.
- Three read-only readers' notes, made in scratch for this plan, which
  it does not cite.

## 3. What is known at the start

### 3.1 What "formalize" asks

1. **The stages.** The snapshot's section 8 defines the stages 0 to 5
   (S3-C.1's naming table). Stage 2, "C refinement": "Prove the
   proof-bearing C functions refine the stage-1 functions.", with
   Cerberus as the semantics reference. Stage 3, "Assembly": "Cut-point
   contracts for the trap vector, the resume tail, hart entry, the
   `hgatp` write, fence, and readback, and the shim; R7-style exact-byte
   proofs.", in "Rocq, with the project's own H-extension subset
   semantics (upstream Sail lacks H)". S3-C.2 takes the vector and the
   tail alone. The dated snapshot calls stages 2 and 4 "each
   multi-milestone efforts".
2. **The four layers.** S3-C.4 names what a C result can be:

   > a **per-call contract** (preconditions, result, memory footprint,
   > rejection behaviour, and runtime-error obligations in the tool's C
   > semantics); the **C-to-model relation** (the contract's
   > correspondence to the stage-1 definition); the **concurrent
   > protocol** (interleavings, ordering, and ownership per word and
   > phase, which sequential tools cannot see); and **compiled
   > execution** (what the locked compilers and the executor preserve,
   > assumed where no binary correspondence exists).

   "A result may be called **refinement** only if" it establishes, for
   every concrete state related by `R` to a model state, that
   terminating defined execution of the exact function in the tree
   preserves the stated frame, returns the model's result, and leaves a
   state related by `R` to the model's next state. What CN and WP give,
   a contract proof with a link to stage 1 by a realization or a
   transcription, "is recorded as a **contract proof**, with the
   remaining relation an assumption, never relabelled refinement".
   S3-C.2 binds every later C result to it: "M8's relational target for
   "refinement" (every later C result is stated against it)".
3. **Two corrections since the snapshot.** S3-C.4 states the ordering
   premises "as theorem premises, never axioms, checked as litmus tests
   on the compiled sequences", where the snapshot's stage 1 had axioms.
   And CHERI alignment's "Formal ISA and test oracle" now says of
   `riscv/sail-riscv`: "It has modelled the H extension since release
   0.14 (2026-09-05), and release 0.14.1 (2026-09-16) fixed
   page-straddling HLV/HSV accesses; pin the release used. Whether it
   replaces or cross-checks the bounded Rocq H model is a separate
   decision."

### 3.2 M8's pilot, and what it left

1. **Inconclusive.** M8's evidence: "no arm met items 1 to 7 on Leaf A
   within its time box, so no monitor function has a C-level contract
   proof". WP closed 130 of its 134 goals and CN 5 of its 55, the rest
   open on tool limits; CBMC's run on Leaf A is a bounded model check
   at unwind 4; the ring's is open at its bound. The verifier's record
   at M18's candidate gives the same verdicts. The recommendation for
   class (a), non-load-bearing: "CN remains the vehicle that can give a
   proof, with WP under Alt-Ergo as the specification-debugging arm (it
   found two of the nine errata) and CBMC's bounded check beside them".
2. **No route to Rocq is open.** "Q17: WP's Rocq export is not
   qualified (why3 1.8.2 knows `coqtop` 8.16 to 8.20; the image has
   `rocq` 9.3.0)." Of CN, S3-C.4: "its results are solver checks, not
   independent certificate replay, until that is re-checked at the
   pinned commit". Items 117 (WP with Z3 unsound on WP's prelude) and
   125 (the pilot's tool limits) are "Open as the human's".
3. **Leaf A's contract exists.** M8's specifications state it in their
   section 4; Revision 1 (`93a8d136`, SHA-256 `aeb75682…`) is frozen as
   `mvp/verify/specification-93a8d136.md`, which the target digests pin.
   Its drafter did not read the source: "the drafter does not open
   `mvp-sbi.c` or `mvp-ring.c`; the fact sheet's type readings are the
   one exception, recorded" (M8's D-6).
4. **The claim stands unnarrowed.** The required limit: "The monitor's
   implementation is unproved: the boot barrier, the rings, the IPI
   protocol, the control loop, the G-stage builder, the denial path,
   the management decision, and the measurement are covered by host
   tests, image and capture checks, emulation, and the board runs, and
   by nothing else; R7's bounded proof covers the accepted R5
   single-hart bytes only." Its third review item records M8's outcome.
   S3-C.7's narrowing, with the method terms "C-level contract proof"
   and "bounded model check", was M8's, "only on a positive result".
5. **Size.** "the plan's estimate for the harnesses and runners
   undershot by about four times" (M8's plan, erratum 3).

### 3.3 The model

1. **The gate.** `./be model-check` and the model's evaluator compile
   the modules of `model/proof/` (47 tracked files; the gate compiles
   the generator's `Instances.v` in place of `InstancesSample.v`) under
   `rocq-9.3` (`model/toolchain.conf`), with a script for each family;
   each script reports the assumptions of the statements that it
   designates (every statement in some families, each `Theorem` in
   others, stage 1's among them), and every report must read "Closed
   under the global context"; an escape-pattern check runs.
2. **Stage 1** (`Concrete*.v`, M8) models harts 0 to 2 under
   sequentially consistent interleaving, with the ordering premises L1
   to L5 discharged by litmus tests. It states the two decisions as
   functions read from the C by symbol: "[denial_decide] is
   be_mvp_denial_decide" and "[mgmt_decide] is be_mvp_mgmt_decide", the
   latter for pause and terminate alone. U-18: "the model is an
   abstraction read from the sources by symbol, not a refinement". It
   is not asserted of `restart`'s images (the M18 design's 4.12), nor
   of `remap`'s (M16's evidence). It abstracts the launch gate as a
   predicate of its configuration (`gate_verdict`), and takes the
   G-stage roots as built (`prepare_mem`).
3. **Item 208** of the MVP README: stage 1 reads `anchor`'s dispatch
   after a management call's wait inexactly since item 191's range. "No
   theorem of `model/proof/ConcreteClaims.v` states that path, and P6
   (`parked_never_resumes`) still holds of the images". Open.
4. **The lifecycle model** (`Lifecycle*.v`, M18) imports the standard
   library alone and reads no C symbol ("Bound: an abstract model.").
   Its `decide` makes "Checks 3 and 4, in that order, over the sealed
   records and the tracked states alone". Of its tie to the C, R7.6:
   "the tie to the concrete state is a candidate for stage 2, with the
   decision function's contract".
5. **Nothing gives the vector or the tail a semantics.** Stage 1's
   modules (`Concrete*.v`) read no symbol of `mvp/src/mvp-trap.S`;
   `Binding.v` cites the vector's lines for the saved frame that an
   exit writes, and `MappingClaims.v` relates the tail's `hgatp` value
   to the root in force, but no module states what the instructions do.
   U-18 lists "the C and the trap assembly" among what stage 1 does not
   model. R7's bounded instruction model (`tests/r7/proof/ISA.v`) is,
   by its own header, "deliberately not a complete RISC-V ISA model,
   not an H-extension semantics, and not a refinement of any C source",
   and U-01 bounds R7: "R7's bounded exact-byte proof, with its fifteen
   cut points, stands for the accepted R5 single-hart bytes only;
   nothing of it transfers to the MVP."

### 3.4 The targets in the tree

1. **The denial decision.** `be_mvp_denial_decide`, in
   `mvp/src/mvp-sbi.c`, with its static helpers `access_fault`,
   `htinst_accepted`, `inside`, and `leaf_at`; its contract comment, in
   `mvp/src/mvp.h`, calls it "A pure function of the record and the
   hart's private state". "Every parameter is a `const` pointer but
   `out`" (M8's plan). Its host test is `mvp/tests/deny-test.c`; its
   rows are U-08 and, in stage 1, C-57.
2. **The management decision.** `be_mvp_mgmt_decide`, in the same unit,
   has two signatures. The plain one takes the grants, their count, the
   requester, the function, the target, and the target's state; under
   `BE_MVP_RESTART` it also takes the mask of restartable VS domains
   (bit d for each restartable VS domain d), which admits a VS domain's
   own reboot without a grant and bounds a restart's target, the sealed
   bindings and their count, and the bits. "A pure function: it reads
   only its arguments." (`mvp/src/mvp.h`); it decides in the order not
   supported, invalid parameter, denied, invalid state, then delivery.
   Among the monitor's images the `restart` form is compiled in
   `restart`'s alone (`mvp/Makefile`'s `RESTART_FLAGS`), and two host
   tests build it too; "The run numbers are checked before it, by
   `domain_request`" (the M18 design's 4.6). Its rows are U-09 and, in
   stage 1, C-58.
3. **Their unit is bound for the plain form only.** `mvp/src/mvp-sbi.c`
   and its headers are the target digests' Leaf A files, with `flag
   defines=none`; `verify` "says nothing of `restart`'s images, whose
   guarded code no accepted proof covers" (the M18 design's 7.2).
4. **The vector and the tail.** `be_mvp_trap_vector` and
   `be_mvp_arch_resume`, in `mvp/src/mvp-trap.S`, whose statement of
   trust reads, in part: "The resume tail checks every guest control,
   this hart's sscratch and hgatp, sets SPP from the record's saved
   SPVP, and writes no vs* CSR, hgatp, or fence." The vector has two
   forms, under `BE_MVP_CHERI` or not. The tail has blocks under
   `BE_MVP_IO_SERVICE`, `BE_MVP_IO_TEST_MONFILE`, `BE_MVP_RESTART`, and
   `BE_MVP_CHERI`, and a value of its own in the probe images
   (`BE_MVP_PROBE_IMAGE`); it serves "every first entry" as well as
   every resume. The image checker states rules for both in every image
   that it checks; U-02 covers "the runtime's entry and trap paths" by
   host unit test and semantic checker, with "no proof".
5. **The images that the verifier's records pin.** The litmus record
   compares four monitor ELFs without their debug sections, the
   `two-guests` and `remap` scenarios', each built by GCC and by Clang:
   "this record covers the two-guests monitors and, for M1 to M5,
   remap's, only". It has no row for the vector or the tail, whose
   bytes it binds only as part of each whole ELF.
6. **Unchanged since M18's result, to the signed `main` of
   2026-12-18.** No commit from `55edb503` to `bb9137b3` changes
   `mvp/src/mvp-sbi.c`, `mvp/src/mvp.h`, `mvp/src/mvp-trap.S`, or any
   file under `model/` or `mvp/verify/`. Item 191's range changed paths
   that the verifier's records bind, and left the `two-guests` and
   `remap` monitors' images equal; "the records are derived again at
   MVP 2.0's candidate, as item 194 binds them". The records' target
   lines (`28cada46`) hold at M18's result, and not at that `main`. A
   later change to those files, or to the inputs that the records bind,
   moves what a result binds: a fix of `RELEASE.md`'s "A finding not
   fixed in this release", for one, would change the unit's digest if
   it changed `mvp/src/mvp-sbi.c` or `mvp/src/mvp.h` before the
   baseline, and a refresh of a tool lock changes `mvp/tools/lock`, one
   of those inputs. Q1's default takes such changes in; its alternative
   runs every result again over them.

### 3.5 The other candidates

| Candidate | Named by | What the tree has | This plan |
| --- | --- | --- | --- |
| The G-stage derivation | The snapshot's stage 0; M8's class (a) | No single function: builders that write their pool argument, walkers, checks, `be_mvp_core_gstage`, and R1's derivation (`virt/be/state.c`); stage 1 takes the G-stage roots as built | Named in the layer table, left (Q3) |
| The launch gate | M8's class (a), "the measurement gate" | `be_mvp_log_gate` reads and writes its log page; stage 1 abstracts it as `gate_verdict` | Named, left (Q3) |
| The barrier, and the ring protocol | The snapshot's stage 0 | The block descriptor's fill and check; the ring is M8's class (b), with shared volatile indices, its protocol stage 1's | Named, left |
| A VS-domain hart's check of a request | The M16 design's 4.14 | Inline in `be_mvp_remap_serve`, around a fence, with a helper (`be_mvp_remap_slot`): not a function of its own | Left: a contract on it needs a monitor change (S3-C's stop (e)) |
| The control hart's check of a record that it takes | The M16 design's 4.14 | `remap_take` reads module state and the time, writes the run's state, emits a record, and can fail the run: not pure | Left, as above |
| The function that holds the install's second call site; the restart's function from its record to the tail | The M16 design's 4.14; the M18 design's 4.12 (cut-point candidates) | C functions, not the trap vector or the resume tail | Left |
| The decision under `restart`'s define | The M18 design's 4.12 (its contract-proof candidate) | The `restart` form of `be_mvp_mgmt_decide` | **Taken** (target T3) |
| The focus parser | The M7 plan's D-3 ("a pure function over bytes") | `be_mvp_focus_step`, in `mvp/src/mvp-input.c`: pure; `model/proof/InputRing.v`'s `focus_step` is stated to be it, cell by cell, and stage 1 inherits P9 from that model | Named, left (section 12; Q3) |
| The acknowledgement window's step | Its contract in `mvp/src/mvp.h` ("A pure function: it reads only its arguments and writes only @wait.") | `be_mvp_ack_wait_step`, in M8's Leaf A unit; no model function | Named, left (section 12; Q3) |
| Hart entry, the `hgatp` write, fence, and readback, and the shim | The snapshot's stage 3 row | Beyond S3-C.2's narrowing | Left |

M8's class (a) is "`const` inputs, one output object, no volatile,
bounded loops" (M8's specifications, section 7). The default takes the
two decisions that the claim's required limit names among what nothing
else covers ("the denial path, the management decision"), each of which
stage 1 states by symbol (T1, T2), and the `restart` form that the M18
design names (T3). It leaves the others by this plan's scope decision
(section 12), not because class (a) excludes each: some because stage
1 has no function of the C's for them, some because a contract on them
would need a monitor change, and the focus parser, which has a model
function, for a later plan. The layer table (M22-R2) names every other
pure function that it finds, with what this plan does with it.

### 3.6 The tools

1. **Open tooling alone.** "The normative project workflow and every
   release/assurance claim use only fully open tooling." Where an open
   tool is missing: "Do not make the blocked security, proof, coverage,
   or certification claim." ([open tooling](open-tooling.md)).
2. **Rocq is the proof environment**, locked at 9.3 for the model
   (`model/toolchain.conf`); the verifier's closure holds `rocq` 9.3.0
   with `rocq-stdlib` 9.2.0.
3. **Cerberus is the C semantics reference.** "Cerberus defines the
   restricted C semantics." and "CN is a non-load-bearing pilot for
   sequential ownership-heavy modules." (the implementation plan,
   "Selected proof ecosystem"), with CN's conditions and promotion gates
   in its "Selected Cerberus/CN role".
4. **The load-bearing C route is open.** VST is excluded for the
   project's own C (S3-C.4; the MVP README's item 103). "RefinedC is
   deferred until a release is pinned to the project's Rocq; direct
   Rocq proofs stay the recorded open load-bearing candidate" (S3-C.4),
   and open tooling admits "RefinedC only after confirming the exact
   upstream license, release process, and maintenance status". WP's
   promotion needs the responsible human's explicit direction (S3-C.4's
   outcome rule).
5. **Sail.** A `sail-riscv` release models H since 0.14 (section 3.1).
   The tree does not say whether a release's Rocq output, and the
   support library that it needs, build and check on Rocq 9.3, nor
   whether Fedora 44 packages Sail, which the MVP README's dated list
   of unpackaged tools does not name. Outside the tree, Rocq's package
   archive lists the support library's release 0.20.3,
   `rocq-sail-stdpp`, as depending on `"rocq-core" {>= "9.0" & <
   "9.3~"}`
   ([its entry](https://raw.githubusercontent.com/rocq-prover/opam/HEAD/released/packages/rocq-sail-stdpp/rocq-sail-stdpp.0.20.3/opam),
   read on 2026-12-18). If M22-2 finds no release of it that checks on
   the locked Rocq, Q4's default meets stop 5 there, and the choice
   goes to the responsible human early.
6. **The verifier's discipline.** M8's verifier is "A **separate**
   evaluator image" (D-10): Fedora packages by NEVRA and SHA-256, and
   tools built from sources pinned by SHA-256, with no network. Its
   closure and source lists are pins of the target digests, so a change
   of either is a change of M8's pins (S3-C's stop (i)). And "Fedora
   packaging is provenance, not qualification" (S3-C.4).

### 3.7 The claim and the ledger

1. **No method term fits yet.** The ledger tool's vocabulary
   (`mvp/tools/claim-ledger.py`) has no term for a C-level contract or
   a cut-point contract, and the tool refuses a row's method that holds
   "verified", "hardware validation", or "formal verification" (its
   `OVERCLAIM`, applied to methods); a candidate set's page and texts
   are checked apart, for three words of their own
   (`check_candidate_words`). Of a set's counts: "A later set that
   counts other things fails until its form is added." (its
   `counts_form()`). The M21 design named a form for M21's set, which
   M21-4 adds.
2. **No earlier claim page changes** (S3-F.3; S3-F.4's Q72; section
   12).

### 3.8 The layer table is stale

The only file-by-file reading of the proof-bearing subset is the MVP
README's "The monitor's layers (M6-3)", which the README itself calls
"a reading at the M6-3 content and `src/mvp-input.c` is absent from
it". It counts 13,484 lines of C and assembly under `src/` and
`shim/`; `wc -l` of the same globs gives 30,273 at the reference
commit, and the files of twelve names in `mvp/src/` have no row (the
boundary's, the hostile-monitor tests', the input path's, the log's,
the device path's, the management tests', the mapping protocol's, and
the restart's).

## 4. What M22 delivers, and to what bar

### 4.1 Requirements

- **M22-R1, no monitor change.** No file under `mvp/src`,
  `mvp/firmware`, `mvp/guest`, `mvp/scenarios`, or `bringup/` changes,
  nor any accepted model file (Q10); every target image stays byte for
  byte.
- **M22-R2, the layer table** (Q8), at the baseline, file by file, and
  function by function where a file mixes layers, with its counts.
- **M22-R3, the inventory:** for T1 to T3, every image of the plain
  RISC-V monitor that links M8's Leaf A unit, and each distinct compile
  context of the unit in them (its flags, its defines, and its headers'
  digests: the scenarios', `remap`'s, `restart`'s, the probe images',
  and the test variants'), each collected from a build of an image that
  has it, or shown equal to one collected; the C constructs that each
  target uses; and for T4 and T5, the four ELFs' bytes for each symbol,
  their digests, and which of them are equal. A context that no result
  covers is named among what M22 leaves (section 4.7).
- **M22-R4, the specifications** (section 4.5), frozen before any
  proof is drafted; **M22-R5, the qualification** (Q6), whose controls
  pass before a route touches a target.
- **M22-R6, stage 2's results** (section 4.3), each closed in Rocq.
- **M22-R7, the word "refinement"** only where section 4.3's corollary,
  S3-C.4's relational target, closes for that function; elsewhere
  "contract proof", the relation named as an assumption.
- **M22-R8, stage 3's results** (section 4.4), each a theorem closed in
  Rocq over named bytes.
- **M22-R9, closed assumptions:** every statement's assumptions
  "Closed under the global context"; no axiom, parameter, or admitted
  term; every premise named, with what discharges it, or that nothing
  does.
- **M22-R10, binding and re-proof** (section 4.6).
- **M22-R11, the checks:** each target's seeded mutants, chosen in
  advance, and its vacuity cases; every result checked offline in its
  pinned image. A mutant is caught only when the target's own obligation
  fails with the mutant in place (the mutated source in stage 2's
  semantics, the mutated bytes decoded in stage 3's) against the frozen
  contract; a digest's or a binding's failure, and the image checker's
  refusals, are integrity checks, recorded apart and never counted as
  catches. A mutant that no obligation catches is shown unobservable by
  the oracle that the design names for its target (the host test for
  stage 2), or, where it is observable only on inputs outside the
  contract's precondition, recorded as a contract finding for the
  responsible human.
- **M22-R12, the claim:** only at the result (section 9).
- **M22-R13, the result's minimum** (section 4.8).

### 4.2 The targets

| # | Target | Code | Stage | Related to | Images |
| --- | --- | --- | --- | --- | --- |
| T1 | The denial decision | `be_mvp_denial_decide` and its four static helpers | 2 | Stage 1's `denial_decide` | The plain RISC-V monitor's images that link it, in each compile context that the inventory lists |
| T2 | The management decision, plain | `be_mvp_mgmt_decide`, without `BE_MVP_RESTART` | 2 | Stage 1's `mgmt_decide` | As T1, but `restart`'s |
| T3 | The management decision, `restart`'s | `be_mvp_mgmt_decide`, under `BE_MVP_RESTART` | 2 | The lifecycle model's `decide`, by a relation of its own | `restart`'s |
| T4 | The trap vector, plain | `be_mvp_trap_vector`, without `BE_MVP_CHERI` | 3 | (a cut-point contract) | `two-guests` and `remap`, GCC and Clang: four ELFs |
| T5 | The resume tail, plain | `be_mvp_arch_resume`, the scenario form | 3 | (a cut-point contract) | As T4 |

The inventory (M22-R3) fixes each target's compile contexts and images;
the four ELFs are stage 3's alone.

### 4.3 Stage 2's bar (Q2)

- **Each target's contract proof.** A per-call contract, S3-C.4's first
  layer, stated in Rocq over the semantics of restricted C that the
  design names (rule 7), and closed there for the exact source text that
  the result binds: for every input that meets the precondition, the
  function's execution is defined, terminates, writes only its footprint,
  and gives the result that the contract states, its rejections among
  them.
- **T1 and T2: the relation, as a theorem.** A relation `R` between the
  C's state (the function's arguments and the objects that they point
  to) and stage 1's, in a new module beside stage 1, with a theorem
  that for every input related to a stage-1 input, the C's result is
  related to stage 1's function's result.
- **"Refinement" needs a corollary of its own.** The two theorems
  above do not compose into S3-C.4's relational target by themselves.
  For the word, a corollary for the exact function states the target
  itself: every concrete state related by `R` to a model state meets
  the contract's precondition, and the function's terminating, defined
  execution from it preserves the stated frame, returns the model's
  result, and leaves a state related by `R` to the model's next state,
  its output object among it (T1 writes `*out` when it refuses, where
  stage 1's function returns `None`). Where the corollary closes, the
  result is refinement under S3-C.4's relational target, of that
  function alone; where the contract and the relation close and the
  corollary does not, the result is a contract proof, and what the
  corollary lacks is named as an assumption.
- **T3: a target of its own.** Stage 1 is not asserted of `restart`'s
  images, so T3 is related to the lifecycle model's decision, as R7.6
  names the tie, by one of two forms that the design chooses before the
  build (section 6, decision 5): (a) a relation to `decide` that
  accounts for every difference between the C's checks and `decide`'s
  checks 3 and 4, those that `domain_request` makes before the call
  among them, closed as a theorem; or (b), where (a) cannot be stated, a
  function of its own beside the lifecycle model, T3 related to it by a
  theorem, and that function's tie to `decide` closed as a theorem
  where it can be stated and named as an assumption where not. The
  result says which form it took, and under (b) that the tie to
  `decide` is not shown where it is an assumption. Never stage 1's
  `mgmt_decide`, and never T2's result reused under the define.
- **T3's relation is specified apart from the header.** It is stated
  from the M18 design's 4.4 to 4.8 and security model v1's Revision 7,
  as section 4.5 has it, never from `mvp/src/mvp.h`; a second reader,
  who did not draft it, then compares the frozen statement with
  `mvp.h`'s contract of the `restart` form and with `domain_request`'s
  checks before the call, and a disagreement is stop 4.
- **Beside them, in their recorded roles alone:** CN as a
  non-load-bearing cross-check, WP for specification debugging, and
  CBMC's bounded model checks, each called one (Q6).

### 4.4 Stage 3's bar (Q4)

- **One contract for each symbol and image.** For T4 and T5, in each of
  the four ELFs, a cut-point contract over the symbol's bytes as
  linked, decoded and executed in the semantics of the pinned
  `sail-riscv` release with H, in its Rocq form, under the configuration
  that the design names. Where two images' bytes for a symbol differ
  only in their calls' offsets, the design may state one contract with
  an instance for each image.
- **What each contract records,** as Model 0.1's "Future C refinement
  boundary" lists it for each cut point: the precondition, and the
  postcondition at each exit (the vector's call of `be_mvp_dispatch`
  and each of its terminal transfers; the tail's `sret` and its
  terminal transfer); the memory and authority footprint, every CSR and
  memory word that the code reads or writes, and nothing else; the
  failure result; the architecture assumptions (the CSRs' legal values
  that the code meets, `hedeleg`'s among them); the obligation and its
  status; and the rule that invalidates the evidence.
- **The bytes are the object.** A contract binds the linked bytes, not
  the assembly source. The C between the vector's call and the tail's
  entry, and the C's own correspondence to the record's words, are not
  in a stage-3 contract; the design states how the record's words meet
  the C contracts' structures.
- **A theorem for each instance, and nothing less.** Stage 3's result
  for a symbol in an ELF is a theorem closed in Rocq: for every machine
  state that meets the contract's precondition, execution of the bytes
  in the pinned semantics reaches one of the contract's exits, with
  that exit's postcondition, reading and writing within the footprint.
  It has no relation to C. A contract stated without its theorem, or a
  decoded example run, is no result.

### 4.5 The specifications (Q5)

- A page of their own, `planning/mvp-m22-specifications.md`: the
  contracts of T1 to T5 and the relations' statements, each in prose
  with a formal reading. T1's contract is M8's Revision 1, as frozen;
  a change to it is a revision of M22's page, and re-freezes it.
- Drafted from the plans (M0's, M1's, and M2's among them), the M16 and
  M18 designs, security model v1, and the claim, by a drafter that does
  not open `mvp/src/mvp-sbi.c`, `mvp/src/mvp.h`, or
  `mvp/src/mvp-trap.S`; a fact sheet's type and layout readings are the
  one exception, recorded, as in M8's D-6, and it holds no behavioural
  clause. A property that cannot be stated without reading the source
  is a stop (stop 4).
- Once frozen, each statement is compared by a second reader, who did
  not draft it, with the target's contract comment and its callers'
  checks (for T3, `mvp.h`'s contract of the `restart` form and
  `domain_request`); a disagreement is stop 4, never a silent edit.
- Committed at its own exact commit, its SHA-256 recorded in the design
  and in every result's header; the responsible human is its reviewer
  of record. Proof drafting starts against the frozen hash; a change
  re-freezes it, and runs again every result that cites it.

### 4.6 What binds a result, and when it runs again (Q1)

- **The binding.** Every result binds the digests of what it reads:
  for stage 2, the translation unit, every header that it includes, and
  the flags and defines of each compile context that it covers (T3's
  define among them), the model's modules that it imports, the
  specifications' hash, the C semantics' configuration, and the tool
  pins; for stage 3, each ELF's digest without debug sections, the
  symbol's bytes, the ISA model's pins and configuration, and the
  specifications' hash. This is S3-C.4's re-proof rule: "Every proof
  binds the digests of its translation unit, flags, and tool pins", and
  "a failure is a stop and a stale run downgrades the row".
- **The baseline.** Q1's commit is the one that the result's evidence
  names. Until it is signed, the work runs as scratch against the
  signed `main` of the day; at the baseline, the layer table, the
  inventory, and every result are run again, and that run is the
  result's evidence (a changed verdict is stop 7).
- **After it.** Before M22's range lands, on its last integration tree,
  after its rebase on the cut that it lands over (S3-F.3): the
  inventory is found again; its members, and each result's whole set of
  bound inputs, are compared with the baseline's; and the whole set of
  inputs that the verifier's records bind (`mvp/verify/tools/litmus.py`,
  its `INPUTS`) is compared apart, as the M21 design's section 6 does.
  Every result whose inputs differ, and every new member, is run again
  before the landing (S3-F.1; S3-C's stop (i)), and the evidence names
  both trees. The gates of record run at M22's release candidate
  (S3-F.4).

### 4.7 What M22 leaves

Each is named for a later plan: the other candidates of section 3.5;
every compile context of the unit that no result covers (M22-R3); the
probe images', `io-service`'s, its MONFILE test's, and `restart`'s
forms of the tail, and the CHERI-aware monitor's vector, tail, and
compiled C; the C between the vector and the tail; the path that item
208 names, and item 207's park (Q9); a frozen coding profile for the
restricted C, which the snapshot's stage 0 asks ("Freeze the
restricted-C rules") and which M22's inventory informs and does not
fix; and stages 4 and 5, which stay with milestone 9.

### 4.8 What M22's result requires

| Target | Required | Not obtained at the bound that the design sets for it |
| --- | --- | --- |
| T1 | The contract proof; the relation's theorem; the refinement corollary (section 4.3) | Stop 5 if no open, qualified route closes the contract; stop 17 otherwise |
| T2 | As T1 | Stop 17 |
| T3 | The contract proof; the relation in the form that the design chose (section 4.3) | Stop 17 |
| T4, T5 | The theorem for each symbol in each of the four ELFs (section 4.4) | Stop 5 if the ISA model cannot be qualified; stop 17 otherwise |

A required result that is not obtained is never counted as one: a
contract whose relation or corollary is open is a contract proof with
that part named as an assumption, and M22's result is narrowed to what
closed only on the responsible human's word at stop 17, which names
what the result then claims.

## 5. Method and rules

1. **Off the board.** M22 issues no command to a board or to the reset
   dongle. Its results are about models and bytes; no run of an image
   under emulation is evidence for them.
2. **The security model binds in full.** Every clause of Parts 1 to 7
   and of Revisions 1 to 8 binds as written, and none is read away. A
   contract states what an accepted clause asks of a target; M22
   proposes no revision, and a need for one returns to the responsible
   human (stop 1).
3. **No monitor change** (M22-R1). A defect that a result finds
   follows S3-C's stop (e)'s protocol: "record the counterexample and a
   failing host test in a scratch copy, freeze the specification, and
   stop" (stop 2).
4. **Specifications first** (section 4.5; Q5).
5. **Qualification first** (Q6). Each route's controls, per tool and
   per solver where it has one: a known-pass case; a known-fail case; a
   contradictory precondition, which must be detected; an impossible
   postcondition, which must not close; a wrong implementation, which
   must fail; seeded single-defect mutants, chosen in advance; and
   vacuity checks. Each is recorded, and a timeout or an open goal is a
   non-result, as M8's D-7 has it. Before any route is chosen, each
   mandatory tool of it is scored on open tooling's "Tool selection
   scorecard" (the implementation plan: "Require every mandatory proof
   and analysis dependency to pass the open-tooling scorecard"), and
   meets the conditions that open tooling sets for its kind: for a
   specialized research tool, a narrow and replaceable role, its output
   checked by a more mature open tool or a small trusted checker, and
   its community, maintenance, licensing, and succession risk recorded;
   for Cerberus, "pinned and mirrored with a documented succession
   plan"; for any stage-2 use of CN, single-hart execution or the
   ownership precondition that open tooling names. A route that fails
   any of them is not qualified.
6. **Open tools, pinned and offline.** Each tool is an open one, by
   Fedora NEVRA and SHA-256, or by release or commit with its source's
   SHA-256, built inside its image with no network (M8's D-7, item 1,
   and D-10); its licence is checked at that exact version, and listed
   in the licence manifest. Nothing is installed on the workstation's
   host, whose packages are the responsible human's.
7. **Cerberus stays the reference.** The design names the semantics of
   each stage-2 result, its trusted parts (a parser, a translation, a
   library), and its relation to Cerberus's semantics, with what that
   relation rests on; a semantics with none stated is not used.
8. **Symbols, assumptions, and binding.** Each module cites the C and
   the assembly by symbol and never by line (M8's D-2); each stage-3
   result names its bytes by symbol, image, toolchain, and digest;
   every new module meets M22-R9 and the model's escape-pattern check;
   and every result is bound, and run again, as section 4.6 says.
9. **The qualification is scratch**, in files that no repository of
   the project's tracks, and nothing of it is evidence. The build is
   written afresh from the design and the frozen specifications.
10. **Words.** Quotations are character-exact. The claim's forbidden
    phrasings (`mvp/docs/claim.md`) bind every text of M22, comments and
    commit messages among them, even where the text would deny them.
    "Refinement" is used only as S3-C.4 allows; a bounded model check
    is called one; M8's pilot is inconclusive, and its leaves are "the
    two leaves of M8's pilot". The terminology rule holds: VS domain,
    OpenSBI domain, G-stage root, physical access profile.
11. **Nothing is sent** to another project (S3-D's stop (o)). A defect
    found in a tool is listed for the responsible human, as items 117
    and 125 are, and reporting it is his. The results held under the
    M13 plan's rule 10 are not used.
12. **Order.** M22-2 starts on this plan's sign-off, as light work
    beside the other lanes, never beside a check of record; a build of
    an image or of a tool image is a heavy step, run alone. The build is
    developed on its own branch, and lands on `main` only after the
    release before M22's own is cut (S3-F.3; stop (t)), rebased on that
    cut, its results run again where a bound input changed.
13. **Hosts.** The gates of record run on the workstation; a cloud
    virtual machine, if used, holds the public line's material alone,
    for development checks and isolated trials, and no run there is of
    record (S3-F.5).
14. **Review.** One review round by an independent reviewer of another
    model family reads the specifications, the design, the build's
    range, and the result, before each is staged. Each finding is
    answered once.
15. **CHERI (D12).** M22 uses no CHERI mechanism, and its targets are
    the plain RISC-V monitor's; the CHERI-aware monitor's vector, tail,
    and compiled C are left, since a cut-point contract for them would
    need an ISA model with both CHERI and H: "The RVY Sail model and
    the RISC-V H model are not yet a single composed CHERI+H oracle;
    this is a research gap, not an existing dependency." (CHERI
    alignment). Cerberus, rule 7's reference, is also the project's for
    "CHERI-aligned C semantics" (the implementation plan), which keeps
    that path open for stage 2. The CHERI check stays a gate.

## 6. What the design decides

Within this plan's bounds, `planning/mvp-m22-design.md` decides, each
with its reason:

| # | Decision |
| --- | --- |
| 1 | The layer table (Q8) and the inventory (M22-R3), as M22-2 found them, with their counts |
| 2 | The qualification's report: each route's controls and verdicts, each mandatory tool's scorecard and the conditions of rule 5, its pins, its licence, and its measured rates (Q4, Q6) |
| 3 | The route for each target, from those that passed, and the roles of CN, WP, and CBMC beside it |
| 4 | The C semantics of stage 2: its name, its pins, its trusted parts, and its relation to Cerberus's (rule 7) |
| 5 | The relations: T1's and T2's to stage 1's functions, with each refinement corollary's statement, and T3's form, (a) or (b) (section 4.3); each statement, and what it does with what the C has and the model has not (a null pointer, a bound, a check made before the call) |
| 6 | The ISA model of stage 3: the `sail-riscv` release, its configuration, the Sail compiler, the Rocq output and its support library, their pins, and how a contract's bytes are decoded and bound to each ELF (Q4) |
| 7 | Each cut point's precondition, exits, and record (section 4.4), and how the record's words meet the C contracts' structures |
| 8 | The tool image: where the results are checked (a suite of `./mvp/mvp verify`, a gate of `./be model-check`, or a check of its own), its closure and sources, and any change to an existing closure, lock, or image, each with its point of re-proof (section 8) |
| 9 | The new model modules and the gate's extension, each by file, for S3-C's stop (e) (section 12) |
| 10 | The checks: the qualification's controls kept as tests, each target's mutants and vacuity cases, the oracle for each target's mutants that no obligation catches (M22-R11), the assumption reports, the escape check, the rows that run them, and the gates' list confirmed or added to |
| 11 | What each result binds (section 4.6), the result's record under `mvp/results/`, and the evidence page, `planning/mvp-m22-evidence.md` |
| 12 | The claim ledger: the method terms, the set's form, and the tool's change, with cases that leave every earlier set's check unchanged (Q7) |
| 13 | The claim's proposed words and its limit (section 9); and each accepted sentence that M22's result makes untrue of the release that holds it, named, with how a reader is pointed to M22's page, the required limit's sentence on the implementation and the third review item of `mvp/docs/claim.md` expected among them |
| 14 | What is left, by name (section 4.7) |
| 15 | The build's work packages, the soft limits for each kind of proof, code, test, and tool, set from the qualification's measured rates, the bound for each result that section 4.8 requires, the points of re-proof, and the gates |

## 7. Where the work lives

On the public development line: this plan, the specifications, the
design, and the build, on a working branch `m22`, each range signed off
and pushed by the responsible human. The qualification's files, the
scratch builds, the drafts, and the reviews are scratch that no
repository of the project's tracks. The internal records hold each
decision, with the commit IDs and the instruction.

## 8. Work packages and schedule

| WP | Delivers | Exit |
| --- | --- | --- |
| M22-1 | This plan | The plan accepted |
| M22-2 | **The characterization, the qualification, and the specifications.** At the signed `main` of the day, as scratch: the layer table (Q8); the inventory (M22-R3), from builds of the images that it lists, each a heavy step run alone; the qualification of each candidate route for stage 2 and of the pinned `sail-riscv` release's Rocq output on the locked Rocq for stage 3 (Q4, Q6), with their measured rates. Apart from these, by a drafter that does not open the targets' source: the specifications (section 4.5). Within Q12's bound | Each delivered, the qualification's verdicts recorded; no route chosen |
| M22-3 | **The pages.** Three commits, in this order: the AI-assistance disclosure's section, which covers this plan and M22-2; the specifications, frozen by hash; and `planning/mvp-m22-design.md`, with section 6's fifteen decisions | A whole `./mvp/mvp check` passes from a clean clone at each commit. The specifications accepted by the sign-off of their commit, the responsible human their reviewer of record; the design by the sign-off of its own, which authorizes M22-4 and M22-5, as the design lists them |
| M22-4 | **The build.** First, as a package of its own, the tool image, with its point of re-proof where it changes an existing closure or lock. Then T1, the first target, closed by its route; then T2, T3, T4, and T5, in the design's order | Each package's exit, as the design states it. A checkpoint report goes to the responsible human after each; none needs a decision |
| M22-5 | **The words and the gates.** Every result run again at the baseline (section 4.6); the claim's page and the ledger's rows; the guide's and the README's lines; the disclosure; the glossary's and the roadmap's lines; the evidence page; the verifier's records derived for the candidate; the gates from a clean checkout at one exact commit | The gates pass, and a whole `./mvp/mvp check` passes at the result's tree once the ledger names its evidence; the result's review round is answered. M22's result is accepted by the sign-off of its range |

**The gates** are those that S3-F.4's step 3 sets at M22's release
candidate: the M18 design's 7.3 list (the MVP's tool lock;
`./mvp/mvp check`; `evaluate`; the U-Boot rehearsal; `kernel-repro`;
`./be model-check`; the model's evaluator; `verify`, with every suite;
the CHERI check; and the board's build gate, which runs nothing on the
board), with "any gate that a later result's design adds": each that a
result landed before M22's cut has added (the M20 design's
`runtime-repro`, among them, if its results have landed), and M22's
own check if the design adds it as a gate. The list is derived at
that cut, and M22 waits on no other result for it. M22 is planned to
change no input that the verifier's records bind. A change that the
design makes to the verifier's closure or source list, or to a tool
lock, is a point of re-proof, as the M20 design's 7.3 sets them: the
records derived in place as scratch, then `./be model-check` and
`verify` with every suite, each verdict compared with the last accepted
ones; at the result's candidate, the records derived from the
responsible human's signed tree whose bound inputs equal the
candidate's.

**The release.** After M22's result, its minor release follows by
S3-F.4: a candidate commit with its release page, every gate run at
that candidate, the records, and the responsible human's sign-off and
tag. It is not one of M22's work packages.

**The order of work,** which binds nothing and waives no check: M22-2,
then M22-3 with its review rounds and sign-offs; the build after the
design's sign-off; every result run again at the baseline once it is
signed; the landing after the release before M22's own is cut; then
the gates, the result's review round, and his sign-off; then the minor
release. S3-F.6 sets "formalization and the compatibility analysis
when their plans and baselines let them"; this plan names no date.

## 9. What may be said, and when

- **Before the result, nothing.** The qualification is scratch; the
  design reports it. No claim's text changes.
- **At the result,** on a page of its own (Q7), in the words that the
  design fixes, decided at the result under S3-C's stop (d): for each
  stage-2 target, the kind of result (refinement under S3-C.4's
  relational target, where section 4.3's corollary closed, or a
  contract proof with its relation an assumption); for each stage-3
  instance, a cut-point theorem in the pinned ISA model, with no
  relation to C; each of which exact source text or bytes, in which
  semantics, at which commit, by which tools, and under which named
  assumptions; and any required result not obtained, as stop 17's
  decision names it.
- **With it, the limit,** which names what was not shown. Among it:
  that compiled execution is assumed for stage 2 (the locked compilers,
  the linker, and the executor), and that stage 3 holds in the pinned
  ISA model, not of any hardware; the C semantics' trusted parts; stage
  1's interleaving semantics and premises, where a relation uses them;
  that every other function, form, and image is covered as the earlier
  claims say, and by nothing of M22's; that nothing ran on a board; and
  the required limit's closing sentence, "It is not formal
  verification, hardware validation, or certification."
- **Never:** a phrasing of the claim's forbidden list, even in a
  denial; "verified" or "proved" of the project's artifacts in the
  claim's sense, each result being named by the method term that the
  design gives it; "refinement" outside S3-C.4's target; a bounded
  model check called anything but one; M8's pilot as anything but
  inconclusive; or an assurance beyond an accepted claim page and its
  required limit (stop (r)).

## 10. Soft limits

A soft limit is a point for re-evaluation, and never a cut to the work.
Each is a stop when it is reached, and only the responsible human
re-sets one.

| Lane | Limit |
| --- | --- |
| This plan | 950 lines (Q13) |
| The specifications | 700 lines |
| The design | 1,500 lines |
| Each kind of proof, code, test, and tool | Set by the design from the qualification's measured rates, as the M16, M18, M20, and M21 designs set theirs, and confirmed by its sign-off. M8's estimate for its harnesses and runners "undershot by about four times" |

## 11. Stop conditions

Each returns M22 to the responsible human. The MVP plan's stops stand
beside them, as section 12 reads them.

1. Any change under M22-R1's paths, to an accepted model file (Q10),
   or to an accepted document's text; or a need for a revision of the
   security model (rule 2).
2. A defect that a result finds in a target, after rule 3's protocol.
3. A relation that cannot close because stage 1's function and the C
   differ: recorded with its counterexample. A change of stage 1 is
   his decision by name (Q9, Q10).
4. A property that cannot be stated from the specifications' sources
   without reading the target's source (section 4.5); or a frozen
   statement that its second reader finds to disagree with the target's
   contract comment or its callers' checks.
5. No open, qualified route closes T1 (Q6); or the pinned `sail-riscv`
   release's Rocq output cannot be qualified on the locked Rocq (Q4).
6. A global axiom, a parameter, an admitted term, an assumption not
   "Closed under the global context", or an escape, in any module of
   M22's (S3-C's stop (e)).
7. A changed verdict of M8's suites or of the model's check at a point
   of re-proof; a result that fails when it is run again; or a landing
   that changes what a result binds before it is run again (S3-C's stop
   (i)).
8. A change to a tool lock, the verifier's closure or source list, the
   model's lock, or an evaluator's closure, beyond what the design
   names; or any package change on the workstation's host.
9. A claim or a word beyond section 9, or a phrasing of the claim's
   forbidden list, in any text of M22 (S3-C's stop (d); S3-F's stop
   (r)).
10. A soft limit is reached (section 10), or checking machinery grows
    beyond what this plan justifies (the MVP plan's stop condition 6).
11. Q12's bound is reached without what M22-2 must deliver.
12. Anything sent to another project (S3-D's stop (o)).
13. A finding that bears on another project's security: recorded
    privately, and told to the responsible human first, as the M13
    plan's rule 10 has it.
14. A landing out of release order (S3-F's stop (t)).
15. A move of the baseline, or of the cut that M22 lands over, that
    changes a premise of the design or of the frozen specifications.
16. Any step on a board, or any command to the reset dongle.
17. A result that section 4.8 requires, not closed at the bound that the
    design sets for it: its state, its open goals, and the choices (go
    on, under a new bound; narrow M22's result, naming what is not
    obtained and what is then claimed; or end) go to the responsible
    human, and his word decides.

## 12. Accepted rules: three decided by name, three named, and the rest read

**Accepting this plan decides three things by name, and no more.**

- **S3-C.2's "the proof-bearing subset's decision functions", and
  S3-F.3's row, "with the proof targets that M16's and M18's designs
  carry", are read narrowly.** M22's stage-2 targets are the denial
  decision and the management decision, the two decisions that the
  claim's required limit names among what nothing else covers, with the
  latter's `restart` form, the M18 design's candidate for a contract
  proof (T3). The other pure functions are named for a later plan,
  each in the layer table: the focus parser, which has a model function
  of its own, and the acknowledgement window's step, among them. So are
  the M16 design's two checks, which are not functions of their own, or
  not pure, so that a contract on them would need a monitor change; and
  the cut-point candidates of both designs, which are neither the trap
  vector nor the resume tail of S3-C.2. The five targets of the M16
  design's 4.14 and the obligations of the M18 design's 4.12 stay as
  those designs establish them, about their abstract models.
- **D22's specification clause binds M22.** Written for S3-C's
  revision and its milestones, "M8's specifications are drafted from
  the plans and the claim, not from the C, frozen by hash before proof
  drafting, and the human is their reviewer of record" is taken for
  M22's specifications by this plan (section 4.5; Q5).
- **The ISA model of M22's stage 3.** CHERI alignment's "Whether it
  replaces or cross-checks the bounded Rocq H model is a separate
  decision." is decided for M22's stage-3 contracts alone: the pinned
  `sail-riscv` release is their semantics (Q4). No other use of an ISA
  model changes, R7's among them.

**Named now, for the design's sign-off.** S3-C's stop (e) is not lifted
by this plan for the monitor's source (M22-R1). The design names, and
its sign-off decides, these three, each by name and with its point of
re-proof: the new model modules and the gate's extension, for which
alone it lifts stop (e), as the M16 plan read that stop; the tool
image, with any change to a tool lock, the verifier's closure, the
model's lock, or an evaluator's closure; and the claim ledger's tool's
form for M22's set.

**Read.** The other rules are read, and the text of none is changed.
The responsible human's sign-off of this plan accepts these readings.

| Rule | M22's reading |
| --- | --- |
| S3-C.2's "Formalize" | Sections 1 and 4: stage 2 for T1 to T3, stage 3 for T4 and T5 |
| S3-C.2's "M8's relational target for "refinement" (every later C result is stated against it)" | M22-R7 |
| S3-C.4's four layers | Stage 2's results are per-call contracts, with the C-to-model relation where it closes, and refinement only where section 4.3's corollary closes; the concurrent protocol stays stage 1's; compiled execution stays assumed |
| S3-C.4's tools: VST excluded; "RefinedC is deferred until a release is pinned to the project's Rocq; direct Rocq proofs stay the recorded open load-bearing candidate"; "Fedora packaging is provenance, not qualification" | Q6, and rules 5 and 6 |
| S3-C.4's re-proof rule; S3-C's stop (i) | M22-R10; section 4.6 |
| S3-C.7's claim change for M8, "only on a positive result" | M8's alone, and not added; M22's words are decided at its result, on a page of its own (section 9) |
| S3-C's stop (e), and its protocol for a defect found by a proof | Not lifted for the monitor's source; for the model, as named above; the protocol is rule 3 |
| S3-F.1's "its evidence is closed against a named, signed commit, and is run again before any landing that changes what it reads" | Q1; section 4.6 |
| S3-F.3's "Standalone", and S3-F.4's Q72 | `mvp/docs/claim.md` stays word for word, its required limit's sentence "The monitor's implementation is unproved" and its third review item among it; M22's page says what M22 adds, beside it (section 6, decision 13) |
| S3-F.4's "A tool or gate change that a release would need is not authorized here: it is a proposal of its own, under stop (e) where that applies." | The design's commit is that proposal, for M22's tool image, any gate that it adds, and the ledger's form, as the M21 design's was for its ledger form |
| S3-F.5's lanes and hosts | Rules 12 and 13 |
| The snapshot's stage 2, "Prove the proof-bearing C functions refine the stage-1 functions." | Read with S3-C.4's layers (Q2) |
| The snapshot's stage-3 tooling, "(upstream Sail lacks H)" | Superseded in fact by CHERI alignment's line (section 3.1); Q4 |
| The implementation plan's "Cerberus defines the restricted C semantics." | Rule 7 |
| The implementation plan's CN role and promotion gates; M8's recommendation per claim class | Kept: CN, WP, and CBMC in their recorded roles alone (section 4.3); no tool role changes |
| The implementation plan's proof-management rule, "Require every mandatory proof and analysis dependency to pass the open-tooling scorecard", and open tooling's conditions for specialized tools, Cerberus, and CN | Rule 5: a route that fails them is not qualified |
| Open tooling's "Do not make the blocked security, proof, coverage, or certification claim." | Stop 5: no claim of a target that no open route closes |
| S1's H22, "Captured inputs carry a separate correspondence obligation" | Not shown by M22 (section 1) |
| The M18 design's "Stage 1 is not asserted of M18's images (Q14)."; Revision 7's R7.6 | T3 is related to the lifecycle model's decision, in the form that the design chooses, never to stage 1 (section 4.3) |
| The MVP README's items 207 and 208 | Q9 |
| The MVP plan's stop condition 6 | Section 10 |
| D12 | Stated (rule 15) |

## 13. Questions and defaults

| ID | Question | Default | Alternative |
| --- | --- | --- | --- |
| Q1 | The baseline | MVP 2.0's release commit, at whose candidate the verifier's records are derived again (the MVP README's items 191 and 194). Before it, the work runs as scratch against the signed `main` of the day, and every result is run again at the baseline (section 4.6) | M18's result (`55edb503`), at which the records' target lines hold exactly, every result then run again before M22's range lands, where a bound input has changed since |
| Q2 | Stage 2's bar | For each function, a contract proof in Rocq against a C semantics that the design names; for T1 and T2, the relation to stage 1's function closed as a theorem, and "refinement" only where section 4.3's corollary closes; T3 a target of its own, related to the lifecycle model's decision in the form that the design chooses, never to stage 1 (section 4.3); what M22's result requires, and stop 17 where a required result is not obtained (section 4.8) | A contract proof alone for every target, each relation named as an assumption, as S3-C.4 records CN's and WP's; or refinement required of every target, a corollary that does not close being a stop |
| Q3 | Which functions | The denial decision with its four static helpers (T1), and the management decision in both forms (T2, T3); the focus parser, the acknowledgement window's step, the launch gate, the G-stage functions, the barrier's block functions, and M16's two checks named in the layer table and left to a later plan; no monitor source changes (sections 3.5 and 12) | Also the focus parser, related to `InputRing.v`'s `focus_step`; or also the launch gate and the G-stage functions that the design names, each with a model function of its own beside stage 1, which abstracts both; or also M16's checks, which need a monitor change, and his word under S3-C's stop (e) |
| Q4 | Stage 3 | T4 and T5, plain, in the `two-guests` and `remap` monitors' ELFs, GCC's and Clang's, against a pinned `sail-riscv` release that models H (0.14.1 or later), its Rocq output qualified on the locked Rocq; if it cannot be qualified there, stop 5, and the choice goes to him | R7's bounded instruction model, extended for the targets' instructions and for the H extension's state and transitions that they use, and qualified as any route is; or a change of the model's Rocq lock, a tool change of its own, with the whole model checked again; or more forms of the tail (the probe images', `io-service`'s, its MONFILE test's, `restart`'s, the CHERI-aware monitor's) |
| Q5 | The specifications | D22's discipline (section 4.5): drafted from the plans, the designs, the security model, and the claim, apart from the targets' source; frozen by hash; the responsible human their reviewer of record; T1's contract M8's Revision 1, as frozen | Drafted with the design, from the source, and read by the review round alone |
| Q6 | The tools | Open tools alone; the qualification first, with M8's controls, the open-tooling scorecard, and its conditions (rule 5); VST excluded; RefinedC only if its gates hold; CN and WP in their recorded roles; no route chosen before its qualification; T1 closed first, in M22-4; if no open, qualified route closes it, stop 5 | A pilot of two qualified routes on T1, under a decision rule that the design registers before either starts, as M8's D-7 did |
| Q7 | The claim and the ledger | At the result, a claim page of its own, `mvp/docs/claim-contracts.md`, and a set in the claim ledger, the method terms, the set's form, and the tool's change named by the design, as the M21 design named its own; no earlier claim page changes | A record alone, with no claim page (S3-F.3: "its own claim page or record"); or another name for the page |
| Q8 | The layer table | The first deliverable of M22-2, at the signed `main` of the day, file by file and, where a file mixes layers, function by function; derived again at the baseline; in the design | None: the targets named by function alone, and the M6-3 table left as the only reading |
| Q9 | Items 207 and 208 | Both stay open. No target reads stage 1's step after a management call's wait (item 208) or `restart`'s park (item 207): the relations are per call, and the path that item 208 names is outside them (section 4.7) | Item 208 closed in M22 by a change of `model/proof/Concrete.v` (the phase test that the item names), an accepted model file, on his word by name |
| Q10 | Accepted model files | None changes; M22's modules are new, beside them, with the gate's extension that the design enumerates | The design names accepted files to change, each by file, for his sign-off |
| Q11 | The name | M22 | Another name, given in the reply |
| Q12 | M22-2's bound | Ten active days on its own clock, for the characterization and the qualification together: an estimate, with no measured rate behind it. At it, if M22-2 has not delivered what section 8 asks of it, stop 11: its state and a projected end go to him | His number of days; or no bound but the soft limits |
| Q13 | The page's own length | 1,050 lines: the first draft's 880 proposed 950, and the answers to its review round brought it to about 1,030 | His number |

## What acceptance would authorize

- **M22-2, and the preparation of M22-3's three proposals:** the
  characterization, the qualification, and the drafting of the
  specifications, in scratch, as light work beside the other lanes and
  never beside a check of record, each build in it a heavy step run
  alone (rule 12); and the writing, review, and checking of M22-3's
  three commits, the disclosure's section, the specifications, and the
  design, as proposals at their own exact commits on the public line,
  in that order, each accepted only by the sign-off of its own commit.
- The decisions that section 12 makes by name.

It would not authorize:

- any committed proof, code, tool, test, or image; any change under
  `mvp/` but the disclosure's section, or under `model/`. The build and
  the words, M22-4 and M22-5, are authorized by the sign-off of the
  design;
- a change to a tool lock, the verifier's closure, the model's lock,
  or an evaluator's closure, which the design's sign-off decides;
- a change to an accepted text, or a claim;
- any step on a board, or any command to the dongle;
- anything sent to another project;
- a release, which S3-F.4 governs;
- a push: each commit on the public line stays the responsible human's
  to sign off and push.

## Review record

One independent, read-only, automated review round reads this plan
before it is staged. Its findings and their disposition are in the
plan's review packet, in the project's internal records.

## Status record

```text
mvp_m22_plan=accepted-if-its-proposing-commit-is-on-the-public-main-with-the-responsible-human's-sign-off;otherwise-proposed
mvp_m22=formalization;S3-C.2's-stage-2-and-stage-3;a-minor-release-under-S3-F;Q74
mvp_m22_rests_on=Plan-revision-S3-F;accepted-2026-12-10;fee63d03;M18's-result;accepted-2026-12-13;55edb503
mvp_m22_decisions=four-in-order;this-plan;the-specifications;the-design;the-result
mvp_m22_work_packages=M22-1-the-plan;M22-2-the-characterization-the-qualification-and-the-specifications;M22-3-the-pages;M22-4-the-build;M22-5-the-words-and-the-gates
mvp_m22_authorizes=M22-2-and-the-preparation-of-M22-3's-three-proposals;each-proposal-by-the-sign-off-of-its-own-commit;M22-4-and-M22-5-by-the-sign-off-of-the-design
mvp_m22_targets=T1-be_mvp_denial_decide;T2-be_mvp_mgmt_decide-plain;T3-be_mvp_mgmt_decide-restart;T4-be_mvp_trap_vector;T5-be_mvp_arch_resume
mvp_m22_stage_2=a-contract-proof-in-Rocq;the-relation-to-stage-1-a-theorem-for-T1-and-T2;refinement-only-where-its-corollary-closes;T3-related-to-the-lifecycle-model-in-the-design's-form
mvp_m22_stage_3=cut-point-theorems-for-each-symbol-and-ELF;two-guests-and-remap;GCC-and-Clang;a-pinned-sail-riscv-release-with-H;qualified-on-the-locked-Rocq
mvp_m22_specifications=D22's-discipline;frozen-by-hash-at-their-own-commit;the-responsible-human-their-reviewer-of-record
mvp_m22_baseline=MVP-2.0's-release-commit;scratch-before-it;run-again-at-it
mvp_m22_requirements=M22-R1-to-M22-R13
mvp_m22_design_decisions=15
mvp_m22_plan_rules=15
mvp_m22_plan_stops=17
mvp_m22_questions=Q1-to-Q13-at-their-defaults
mvp_m22_plan_decides=S3-C.2's-decision-functions-and-S3-F.3's-row-read-narrowly;D22's-specification-clause-for-M22;the-ISA-model-of-stage-3
mvp_m22_monitor=unchanged;no-accepted-model-file-changed;every-target-image-unchanged
mvp_m22_claim=none-before-the-result;a-page-of-its-own
mvp_m22_board=none
mvp_m22_sent=nothing
```
