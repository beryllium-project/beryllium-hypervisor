<!-- SPDX-License-Identifier: GPL-3.0-only -->
<!-- Copyright (C) 2026 James Morris <jmorris@namei.org> -->

# MVP 2.0 milestone M17 plan: Model 0.3, the generalized model

This plan bounds milestone M17. The [MVP plan](mvp-plan.md) lists it
among the contents of MVP 2.0, apart from that rung's seven ordered
steps: "also Model 0.3, the generalized model (U-13 moved here,
S3-C.4)" (S3-C.2). The claim ledger's row U-13
(`mvp/docs/claim-ledger.md`) says what is missing today, and ends:
"Model 0.3 is 2.0's, under its own plan." This is that plan.

It is written on the responsible human's direction of 2026-12-01,
given while [M15](mvp-m15-plan.md), the first device path, was under
way. M17 is a milestone of the abstract model and of its checks. It
builds nothing that runs on a hart, plans nothing on the board, and
sends nothing to anyone.

## Status

**Proposed by the commit that adds this page**, on the public
development line, where each commit is prepared unsigned and the
responsible human signs it off and pushes it. If that commit is on the
public `main` with the responsible human's `Signed-off-by`, this plan
is accepted as written, with Q1 to Q15 at their defaults, and with the
readings of section 12. Any other answer needs a revised commit before
the sign-off. The signed commit differs from the one reviewed only by
that line and its committer date; if it must be rebased first, the
internal record says so. The project's internal records keep both
commit IDs and the instruction.

The commit that adds this page changes the text of no accepted
document, and no file under `model/` or `mvp/`. Accepting the plan
decides no accepted stop. The one that M17's build needs decided,
S3-C's stop (e), is left to the sign-off of the model's page (section
12).

## 1. What M17 is

- **The gap.** Model 0.2, the accepted abstract model
  ([its page](architecture-model-0.2.md)), is a model of one fixed
  profile: a single hart that switches between two VS domains. Its
  frames and its guest-physical addresses are closed enumerations,
  its sealed state is a type with one value, and its validation is a
  test of recorded yes-or-no answers. The MVP runs another
  configuration:
  three harts under static ownership, each VS domain on a hart of its
  own, with windows of 64 MiB and declared pages. Since M6 the
  monitor's boot validates, seals, and derives that configuration
  through code ported from the accepted mechanism. U-13 says of it:
  "the MVP's inventory and proposal are not an instance of the model,
  and the model's validation, sealing, and derivation proofs do not
  speak about them".
- **What M17 makes.** Model 0.3: a model of validation, sealing, and
  derivation that is general in what it is given. An inventory and a
  proposal are data. The validator inspects them. The sealed state is
  what the validator accepted, in a normal form. It keeps Model 0.2's
  phases, but for the one that belongs to the switch, and its access
  check; and it has each hart's one entry into its VS domain where
  Model 0.2 has a switch. The obligations are Model 0.2's, restated
  as M17-R5 has them.
  The core inventory and proposal of each of the MVP's four scenarios
  are then instances: generated from the sources from which the MVP's
  own generator computes them, and shown to be accepted by
  computation.
- **Beside Model 0.2, not in its place.** Model 0.2 stays as accepted,
  and so do the modules that M3, M7, and M8 added, as each of those
  milestones left what it found (S3-C.4: "Model 0.2's `Model.v` stays
  as accepted"). Model 0.3 is a new family of modules that imports
  what it needs of them.
- **Two classes of result, and no third.** Proof about the abstract
  model, for the obligations. Differential agreement, for the model's
  validator against the validator that the monitor runs, on the
  instances and on seeded defects. M17 proves nothing about the C
  code, and its result is not a refinement of the monitor.
- **Static.** Model 0.3 is of the configuration that is sealed at
  boot, and of each hart's one entry into its VS domain. It has no
  switch between VS domains on a hart, and no step that changes a
  mapping after sealing; mappings that change are the subject of MVP
  2.0's step (4), under a plan of its own. The model's page says what
  it leaves for that step to build on (section 5, row 12).
- **No device in it, at its default.** A unit, its masters, and the
  platform description (Revision 5's R5.8) are left to a plan of
  their own, written after M15's result. This is a reading of the M15
  plan's Q16, which can also be read as sending them to this plan
  (Q6, and section 12).
- **CHERI alignment** (the MVP plan's D12). Model 0.3 uses no CHERI
  mechanism, and changes nothing of the CHERI variant, whose port has
  no rule of its own and which builds no `io-service`. What Model 0.3
  states of each authority, its extent and its rights, is what a
  capability could carry; whether one should is for the CHERI
  platform line.
- **Three decisions for the responsible human, in order:** this plan;
  the model's page, which is text, written after a characterization in
  scratch; and the result. Only the plan's acceptance is asked now.

## 2. Inputs

| Input | What M17 takes from it |
| --- | --- |
| The [MVP plan](mvp-plan.md) | S3-C.2's row for MVP 2.0; S3-C.4, with its line on `Model.v` and on the lineage table; Q35; S3-C.8's stops (d), (e), and (i); the lines that S3-C supersedes on U-13; D12; stop conditions 1, 4, and 6; and what it says of I5 and I7 for harts that each run one VS domain |
| The claim ledger, `mvp/docs/claim-ledger.md` | U-13; the non-claims of C-05, C-06, C-17, C-40, and C-55 |
| [Model 0.2](architecture-model-0.2.md) and [its evidence](architecture-model-0.2-evidence.md) | Its scope, its obligations, and its own statement that it "does not prove arbitrary domain or resource counts" |
| The [security model](security-model-v1.md) | Part 1's invariants I1 to I9, with the "fixed-instance obligation" that its table names for each of I1 to I8; Revision 1's R1.2, on each hart's one entry; Part 7 and its extensions in Revisions 1 and 5, which say where each change to the model "would land" |
| The [M3](mvp-m3-plan.md), [M6](mvp-m6-plan.md), and [M8](mvp-m8-plan.md) plans and their evidence records | How the policy layer, the MVP core profile, and stage 1 were each added beside what was accepted; why M6 deferred the model's instance |
| The [M11 proof-impact review](mvp-m11-proof-impact.md) | What went stale in `Binding.v` when the layout changed, and why that file was not edited |
| The [M15 plan](mvp-m15-plan.md), Q16, and the [M15 design](mvp-m15-design.md), 4.21 | That the model's units "wait for a plan of their own", and the reason that Q16 gives |
| The tree at this plan's commit | `model/` (the proofs, the executable model, the gate) and `mvp/` (the ported mechanism, the generators, the scenarios) |

## 3. What is known at the start

Read from the tree at this plan's commit. Nothing was compiled or run
for this plan; the counts of proofs are from a reading of the proof
scripts.

1. **Model 0.2's types are the fixed profile's.** In
   `model/proof/Model.v`: `frame` has eleven values and `gpa` two;
   `domain`, `root`, `vcpu`, the trusted stack, and the saved state
   have two each; `vmid` has one; `canonical_state` and
   `enforcement_state` have one each.
2. **Its validation inspects nothing.** `proposal_valid` tests an
   identity, a record order, and four recorded answers (the inventory
   closed, the bindings complete, the rights valid, no direct
   authority). The inventory is two recorded answers
   (`Initialization.v`). `canonicalize` returns one constant. That
   extents do not overlap is a theorem about a fixed table of page
   numbers.
3. **Its obligations.** Twenty-three, bundled in one record
   (`Claims.v`). With the bundle's own, that is 24 theorems, and the
   gate requires 24 closed assumption reports
   (`model/tests/run-proofs.sh`). Of its 33 proofs, about half proceed
   by case analysis over the closed types, or rest on the one-valued
   states.
4. **The policy layer is general already, but for where it reads
   Model 0.2's sealed state.** `Policy.v` is stated over lists indexed
   by naturals, for any number of subjects, objects, and harts. Its
   sealing theorem is stated over Model 0.2's one-valued sealed state,
   and its six projection theorems are about Model 0.2's fixed
   profile. It knows the four classes of security model v1, and
   refuses any other.
5. **The hart binding is general in form, and proved for one
   instance whose numbers are old.** `Binding.v` states H0 to H3 for
   any binding and proves them for `mvp_binding`, whose extents are
   literals copied when M3 was built. The layout has changed since:
   the two blocks' addresses there are `0x102044000` and
   `0x102054000`; in `ConcreteLayout.v`, which is generated from
   today's `mvp/src/mvp-layout.h`, they are `0x102060000` and
   `0x102064000`. The M11 proof-impact review foresaw this, and the
   file was not edited, being accepted.
6. **Stage 1 stands on its own objects.** Its lineage table marks
   nine of Model 0.2's 24 theorems as proved again over the concrete
   model and fifteen as inapplicable, "about the fixed single-hart
   profile's objects". It abstracts validation, sealing, and
   derivation as one `prepare` step (U-13). It starts from generated
   instances for `te-poc` and `anchor` alone. It models no CSR and no
   fence. That each hart writes `hgatp` once, fences, and reads it
   back before its VS domain runs is stated by Revision 1's R1.2 from
   the M0 plan's design. The ledger's C-05 holds it by a host unit
   test, an adversarial test, a semantic checker, emulation, and a
   diagnostic board run, and names "any proof of the MVP boot barrier
   or entry path" among its non-claims.
7. **The mechanism that runs.** `mvp/tools/port.py` ports the accepted
   mechanism's manifest code by counted rules into the MVP core
   profile: at most 24 resources, 12 authorities, 8 mappings, and 3
   channels, with "counts bounded rather than fixed"; each VS domain
   has a hart and a VMID, and, since M7, a console input grant of 0 or
   1. The monitor's boot runs it (`mvp/src/mvp-runtime.c`,
   `seal_config`). A host unit test exercises it
   (`mvp/tests/config-test.c`) for `two-guests`, `te-poc`, and
   `anchor`; no host test runs it on `io-service`'s configuration.
   The ledger's C-40 names its class of evidence, and says that the
   model's proofs "take no instance of this profile".
8. **The four scenarios.** Each has two VS domains, on harts 1 and 2,
   with VMIDs 1 and 2. The sealed configuration's line gives, for
   `two-guests`, `te-poc`, `anchor`, and `io-service`: 18, 19, 21, and
   20 resources, and 2, 4, 7, and 6 authorities.
9. **The policy layer's instances are four.** Instance 1, its
   projection, `te-poc`, and `anchor`. `two-guests` has no policy, and
   `io-service`'s policy has the `device` class, which the model's
   policy layer refuses; neither is an instance there.
10. **`io-service`'s unit is outside the core profile.** The
    inventory and the proposal that the monitor seals hold no unit.
    Its owner's G-stage root also holds leaves for the unit's
    registers, which the unit's code adds after the core derivation.
    The unit's records are checked by the scenario's generator and by
    the partition descriptor's; the `device` class and the analyses A9
    to A13 are in the MVP's policy checker alone (the M15 design,
    4.21).
11. **No accepted text defines Model 0.3** beyond four things: that
    it is "the generalized model"; that `Model.v` stays as accepted;
    row by row in the security model's inventories, that a change to
    the abstract model lands in "a new module", with "the accepted
    modules unchanged"; and the M15 plan's Q16, which gives the
    model's units a plan of their own and names Model 0.3 in its
    reason (section 12).
12. **The model's gate is short.** `./be model-check` took between
    two and four minutes in the four runs that M15's evidence record
    gives.
13. **A policy instance holds more than the sealed core state.** It
    names the policy's objects, and one object covers several of the
    core inventory's resources; the MVP's generator checks that each
    object is tiled by the resources inside it. `anchor`'s instance
    also holds its management grant (from one VS domain to the other,
    with the permissions `pause` and `terminate`), which the
    monitor's configuration carries apart from the core proposal.
14. **Stage 1's readings gate reads stage 1 alone.**
    `model/tests/check-concrete-readings.sh` checks the citations in
    stage 1's modules, and accepts only paths under `mvp/src/`. The
    monitor's validator is not there: it is the accepted mechanism's
    source (`virt/be/manifest.c`, `virt/be/state.c`), widened by
    `mvp/tools/port.py`'s counted rules into a port that the build
    generates.
15. **Where the gate names Model 0.2.** The model's evidence script
    lists `te-poc`'s and `anchor`'s files as the MVP's inputs. Its
    claim-status lines and its PASS line, the wrapper's label, and
    the patterns of the candidate's record (`mvp/tools/rc-record.py`)
    name Model 0.2.

## 4. Requirements

The model's page meets each of these, or says which it cannot meet and
why, as a stop (section 11).

- **M17-R1, beside.** No accepted file under `model/` changes, but
  for the gate's lines that the page enumerates (section 5, rows 1
  and 9): those that compile and audit the new modules, run the
  generator and the differential check, and record their inputs and
  outputs in the evidence. New modules import the accepted ones.
- **M17-R2, the input is data.** An inventory and a proposal are
  lists of records, with addresses and sizes as binary numbers. No
  type of Model 0.3 enumerates a profile's objects.
- **M17-R3, the validator inspects its input.** Each rule that Model
  0.2 holds as a recorded answer, as a fixed table, or by its closed
  types is a check that Model 0.3's validator computes from the
  input. Among them: the inventory closed and its extents disjoint;
  each private region owned once; each VS domain's bindings complete,
  each naming a resource of the right kind, and none shared with
  another VS domain; rights valid; no authority over a resource that
  the monitor owns; no authority published by the proposal's
  producer; each channel's shape; guest-physical ranges disjoint
  within each VS domain; each VS domain's hart, VMID, and console
  input grant; and the bounds on the counts.
- **M17-R4, the sealed state is data.** It is determined by the
  accepted input, and two proposals that differ only in the order of
  their records seal to the same state. (Model 0.2 states this for
  its two source vocabularies, which the MVP's proposals do not have;
  the page says what of that it keeps.) The sealed state carries one
  identity of the configuration, and proposals that seal to the same
  state get the same identity. The derivation is a function of the
  sealed state alone. Only a state that validation produced can be
  sealed, derived from, or entered: an obligation here, where Model
  0.2 has it by its types.
- **M17-R5, the obligations.** Model 0.3 has Model 0.2's phases, from
  an empty state to an active one, but for the phase of a switch
  under way. Each hart's VS domain is active on its own hart, and a
  failed state is terminal. After sealing it has two operations: the
  access check, and each hart's one entry into its VS domain. Model
  0.2's obligations are restated over it:
  - the seventeen of its initialization and isolation families: each
    for every input that the validator accepts, or, for a failed
    validation, for every input that it refuses; the three of source
    independence in M17-R4's form; and activation and the access
    check stated for each hart's VS domain;
  - the immutability of the sealed state, over every state and every
    operation of Model 0.3;
  - fail-closed behaviour: for a refused access, for a refused entry,
    and for a failed state, which stays failed.

  The page may merge or split them. An obligation that it drops or
  narrows is named, with its reason, and is for the responsible
  human's decision at the page's sign-off. Three narrowings are known
  now:
  - the part of fail-closed behaviour that is about a refused switch
    has no counterpart, since Model 0.3 has no switch;
  - for the same reason, the immutability is over fewer operations
    than Model 0.2's;
  - source independence becomes independence of the records' order
    (M17-R4). Model 0.2 states that any two accepted proposals seal
    and derive alike, which holds there because it has one
    configuration, and it compares two fixed proposals in two
    vocabularies, which the MVP's proposals do not have.

  The four obligations of the single-hart switch are not restated as
  they stand. Each has a counterpart:
  - `root_domain_binding`: the binding of M17-R6; and, for each
    hart's entry, that it makes active its own VS domain's root,
    VMID, and saved state.
  - `saved_state_separation`: Model 0.3 states that each VS domain's
    saved state is its own, which its validator checks. That each
    hart's saved frame is written by that hart alone is stage 1's
    theorem, for stage 1's instances.
  - `pre_fence_target_entry_denied` and `switch_freshness`: each
    hart's one entry. Its VS domain does not run before its root is
    installed, fenced, and read back: I7, as Revision 1's R1.2 reads
    it for "the one switch each hart makes". No theorem covers this
    today (fact 6). The page restates it for the entry, or names it
    as a gap that the result's words keep. Either way C-05's
    non-claim stands: an obligation about the abstract model is not a
    proof of the monitor's entry path.
- **M17-R6, the binding.** Each VS domain is bound to one hart, which
  is not the control hart and not another VS domain's, and VMIDs are
  distinct. These are checks of Model 0.3's validator, and facts of
  every sealed state. The binding's extents are those of the
  generated layout, not literals copied by hand.
- **M17-R7, the instances.** The core inventory and proposal of each
  of the four scenarios are generated by a tool, from the scenario's
  file and the layout header: the inputs from which the MVP's own
  generator computes them. (The rest of the monitor's configuration
  takes more inputs, which Model 0.3 does not read.) Each is shown to
  be accepted by computation in the proof assistant. The mappings
  that the model derives from it are compared with those that the
  monitor's derivation gives on the host (M17-R10).
- **M17-R8, the policy layer.** For `te-poc` and `anchor`:
  - Under the scenario's labeling and objects, which group the sealed
    state's resources into the policy's objects and name them, the
    memory and channel part of the policy-level view of the Model 0.3
    sealed state (its ownerships, channels, memory grants, bindings,
    harts, and control hart) is the generated policy instance's.
  - `anchor`'s management grant is not in the core proposal. The page
    either takes it as a further input of Model 0.3, compared
    likewise, or names it as outside Model 0.3.
  - The rule that sealing requires conformance to the policy, with
    its binding of the configuration's identity, is restated over
    Model 0.3's sealed state, by new definitions over `Policy.v`'s
    terms. `Policy.v` and its theorem stay as they are.
- **M17-R9, stage 1.** For `te-poc` and `anchor`, the instances that
  stage 1 starts from, the roots and the leaf rights that it takes
  are the derivation of the Model 0.3 sealed state. Stage 1's
  `prepare` step stays one abstract step; what this adds is that, for
  those two, what it yields is what Model 0.3 derives. If the page
  shows that this cannot be stated without editing stage 1's modules,
  it says so, and the result's words say that nothing ties stage 1's
  start to Model 0.3.
- **M17-R10, agreement with the code that runs.** The monitor's
  validator and derivation, compiled for the host from their ported
  source, and the model's, computed in the proof assistant, are
  compared on the four instances and on a seeded set of single
  defects: verdict by verdict, and, for an accepted input, mapping by
  mapping. A disagreement that the page does not name as a difference
  by design is a finding, and a stop.
- **M17-R11, no escape.** No axiom, and no proof left open. Each
  theorem has a closed assumption report, and the gate counts them.
  Each definition that models a rule of the monitor's validator cites
  what it reads: the accepted mechanism's source, and the port rule
  where one rewrites it. A check of the model's gate, new, and
  enumerated by the page, reads those citations. Stage 1's readings
  gate is not changed.
- **M17-R12, words.** Each result is named by its class. Nothing is
  said of the C code beyond agreement on the cases that were compared.
  The ledger's rows change only in the words that the page fixes, and
  the claims' texts (`mvp/docs/claim.md`, and
  `mvp/docs/claim-boundary.md` for the boundary) do not change.

## 5. What the model's page decides

Within this plan's bounds, `planning/architecture-model-0.3.md`
decides, each with its reason:

| # | Decision |
| --- | --- |
| 1 | The new modules and their imports; each new file; and each line that the gate gains, by name, with the accepted file that gains it |
| 2 | How an inventory, a proposal, and a sealed state are represented, and in which number type |
| 3 | The validator's rules: each with the rule of the monitor's validator that it models; what a citation of that rule names, and the new check that reads the citations; and each place where the two differ by design |
| 4 | The states and the operations of Model 0.3. The obligations: each in words and in the form of its statement; which of Model 0.2's 23, and which of I1 to I9, it restates; which hold for every accepted input, and which are facts of an instance, by computation; each narrowing, by name; and whether each hart's entry is restated or kept as a gap |
| 5 | The binding: how it is represented. From `Binding.v`, unedited, it may take the types and the predicates H0 to H2, over a binding built from the generated layout. H2 adds `Binding.v`'s own block offsets, which were copied by hand, to the binding's addresses: either the model's gate checks by computation that they equal the generated layout's, or Model 0.3 states H2 over the generated offsets. H3 stays stage 1's: the M11 proof-impact review records that some of `Binding.v`'s footprints no longer match the sources |
| 6 | The instances: the generator, its inputs, whether its output is generated at each build or committed with a drift check, and what a reader must trust of it |
| 7 | The two bridges, M17-R8 and M17-R9: their statements; the view's inputs (the labeling, and the grouping of resources into the policy's objects); and where `anchor`'s management grants stand |
| 8 | The differential check: its sides; the host harness for the ported validator, which the model's gate builds from the port and gives each scenario's core inventory and proposal as M17-R7's generator computes them, `io-service`'s among them (the MVP's own configuration test and its pinned counts stay as they are: rule 9); its set of seeded defects (the seed, the count, the kinds); and what agreement means where one side has finer verdicts |
| 9 | The gate: its targets; the count of closed assumption reports; the evidence's lines, and which names and PASS lines stay Model 0.2's; what the model's gate and its evaluator newly depend on (the MVP's port); and the time that it may take |
| 10 | What the result may say: the words of the ledger's rows; and a lineage table of Model 0.3's own, in its evidence record, with each of Model 0.2's 24 theorems against its restatement. M8's table, and its index in `ConcreteClaims.v`, stay as they are |
| 11 | The soft limits, confirmed, or put to the responsible human to re-set |
| 12 | What is left to later plans, each by name: the units and the `device` class; the management operations; Revision 4's objects (the profile, the shared region, the descriptor, and the firmware call); and what step (4) may build on |

## 6. Method and rules

1. **Nothing on a hart, and nothing on the board.** M17 changes no
   image. It issues no command to the board.
2. **The accepted modules are not edited.** Model 0.2's six, M3's
   four with its checked-in sample of instances, M7's, and stage 1's
   stay byte for byte. The gate's files gain only the lines that the
   page enumerates (M17-R1). A need to change more is stop 1.
3. **General statements are general.** A theorem that is said to hold
   for every accepted input is proved without case analysis over a
   scenario's objects. A fact of one instance is proved by
   computation, and is labelled as such wherever it is cited.
4. **The validator is the model's.** It is written from the rules
   that it must state, and each rule is then read against the
   monitor's validator: the accepted mechanism's source under
   `virt/be/`, as `mvp/tools/port.py`'s counted rules widen it. It is
   not a transcription of the C code, and where it differs the page
   says so (section 5, row 3).
5. **Instances are generated.** No number of a scenario is copied by
   hand into a proof. The generator reads the files that the monitor's
   build reads.
6. **The characterization is scratch.** After this plan's acceptance,
   and before the page: a trial in files that no repository tracks,
   with the proof assistant that the model's tool profile pins. It
   tries
   the representation, the validator, the obligations that look
   hardest (disjoint extents over a list; the soundness of the
   derivation), and one instance by computation, and it measures the
   time. Nothing of it is committed, and it is evidence for no
   claim. The build may take text from it; that text is then read
   line by line, as any other.
7. **Facts before the page.** The page lists each fact that it rests
   on, with its source: a file and a symbol at a commit, or a
   measurement of the characterization.
8. **No escape hatch** (M17-R11). The gate's search for one covers
   every module under `model/proof/`. A generated file outside that
   directory gets the same search, as M3's generated instances have.
9. **The paths that the proofs' records bind do not change.**
   `mvp/src`, `mvp/Makefile`, `mvp/scenarios`, the four tools that
   the litmus record (`mvp/verify/litmus/`) names, the MVP's tool
   lock, the guest, and `bringup/k3-b2`. The instances' generator
   reads those files, and may import one of those tools unedited. A
   need to change one is stop 5.
10. **Agreement is not proof.** The differential check's result is
    reported as agreement on the cases compared, with their count.
11. **Who writes what.** The page is written by the session that
    plans M17. Proofs and tools are written by AI tools that can be
    named, and every line is read before it lands. The disclosure
    (`mvp/docs/ai-assistance.md`) says who made what.
12. **Review.** An independent, read-only, automated review reads the
    page's drafts and the result before each is presented (Q11).
13. **The build is presented after M15's result**, unless the
    responsible human says otherwise (Q12). After the page's
    sign-off, M17-3's commits may be made on the working branch; no
    range of them is put to the responsible human before M15's result
    is accepted. The model's gate is one of M15's gates, and M15's
    candidate is not to move under it.
14. **The tool locks stay:** the MVP's, and the model's tool profile
    (`model/toolchain.conf`). A need for another version of the proof
    assistant, or for a tool or a library that they lack, is stop 10.
15. **Nothing is sent**, and the results that are held under the M13
    plan's rule 10 are not used.

## 7. Where the work lives

On the public development line: this plan, the model's page, and the
build, on a working branch `m17`, each range signed off and pushed by
the responsible human. The characterization's files, the drafts, and
the reviews are scratch that no repository tracks. The internal
records hold each decision, with the commit IDs and the instruction.

## 8. Work packages

| WP | Delivers | Exit |
| --- | --- | --- |
| M17-1 | This plan | The plan accepted |
| M17-2 | **The characterization, and the model's page.** The characterization, under rule 6. Then `planning/architecture-model-0.3.md`: the facts; section 5's twelve decisions; the requirements, each met or named; the claim's words; and the build's work packages, gate, and soft limits. With it, the disclosure's section, which covers this plan too, and the page's entries in the planning index and the navigation | The page accepted, by the sign-off of its commit. That sign-off authorizes M17-3 and M17-4, as the page lists them |
| M17-3 | **The model.** The new modules and their proofs; the instances' generator; the gate's lines; the differential check | Each package's exit, as the page states it. A checkpoint report goes to the responsible human after each; none needs a decision |
| M17-4 | **The words and the gates.** The ledger's rows; the guide's and the README's lines; the disclosure; the glossary's and the roadmap's lines; the evidence record, `planning/architecture-model-0.3-evidence.md`, with its entries in the planning index and the navigation; the gates from a clean checkout at one exact commit | The gates pass. M17's result is accepted, by the sign-off of its range |

**The gates** are those that M17's files reach: the MVP's tool lock;
`./be model-check`, which runs the documentation source check and
then the model's check, beginning with its tool profile; the model's
evaluator; and one whole `./mvp/mvp check`, since the ledger's rows
and the disclosure change. `verify` and the CHERI check are not
run again for M17, at this plan's default: M17 changes no path that
the proofs' records bind (rule 9), nothing under `mvp/verify/`, and
nothing that the CHERI variant builds. Of what those two gates read,
only the licence check sees M17's new files, and `./mvp/mvp check`
runs that check too. The page confirms this, or names the gate that
it adds.

## 9. What may be said, and when

- **Before the result, nothing.** No page says that the MVP's
  configuration is an instance of a model.
- **At the result,** in the words that the page fixes: that the four
  scenarios' core inventories and proposals are instances of Model
  0.3, by computation on generated terms; that Model 0.3's
  obligations are proved about the abstract model, as the page states
  them; and that its validator and the monitor's agree on the cases
  compared.
- **Never:** that the monitor's validator is proved; that the monitor
  refines the model; or that anything is shown of a unit, of a
  master, or of a device's registers in any configuration, of a
  mapping that changes, or of the board. `io-service` is an instance
  by its core inventory and proposal alone, and the leaves that its
  owner's root holds for the unit's registers are outside Model 0.3.
- U-13 is then replaced by a narrower row, which says what is still
  not shown: the ported mechanism's conformance to the model is by
  agreement on tested cases, and not by proof. The result also
  rewords C-40's non-claim, which says that the model's proofs "take
  no instance of this profile". And it names each thing that M17
  leaves: the units' model (Q6); the management grants and
  operations, where the page leaves them out (M17-R8); stage 1's
  `prepare` step (M17-R9); and whatever of M17-R5 the page names as
  not restated.

## 10. Soft limits

A soft limit is a point for re-evaluation, and never a cut to the
work. Only the responsible human re-sets one.

| Lane | Limit |
| --- | --- |
| The model's page | 1,000 lines |
| New proof text (`model/proof/`) | 6,000 lines |
| New tools and tests (`model/tools/`, `model/tests/`, and any host harness) | 4,000 lines |
| The time that the new modules add to `./be model-check` | 3 minutes |

The limits follow what earlier lanes took. For proof text: M3's
policy layer came to about 3,000 lines, and stage 1 to about 7,500 at
M8's result. For tools and tests: M3's generator, its differential
check, its policy tests, and its two report tools came to about 2,500
lines, and M17 adds a host harness and a check of citations to that
kind of work. For the
page: Model 0.2's page has about 400 lines and M8's specification
about 500, and this page also holds each rule of the validator and
each obligation.

## 11. Stop conditions

Each returns M17 to the responsible human.

1. An accepted file under `model/`, or an accepted gate script, would
   have to change beyond the lines that the page enumerates.
2. A proof needs an axiom, or cannot be closed.
3. An obligation, as the page states it, is false for an input that
   the validator accepts, or can be proved only in a weaker form. The
   counterexample is recorded.
4. The model's validator and the monitor's disagree on an instance or
   on a seeded defect, other than by a difference that the page names
   as designed (M17-R10). Neither is changed to match the other
   before the responsible human has seen the case.
5. A path that the proofs' records bind would have to change (rule
   9).
6. A change to the claim's text, or to a ledger row beyond the words
   that the page fixes.
7. The security model's text would have to change. An additive
   revision is then proposed, as a decision of its own.
8. An obligation cannot be stated without a unit, a master, or the
   `device` class (Q6).
9. A soft limit.
10. A tool lock would have to change (rule 14).
11. Anything committed under `model/` or `mvp/`, but the disclosure's
    section, before the page's sign-off.
12. A defect found in the monitor's validator, or in an accepted
    proof. It is recorded with a failing case in scratch, and the
    responsible human routes the fix (S3-C's stop (e), its protocol
    for a defect found by a proof).

## 12. Accepted rules: none decided now, and those read

**Left to the page's sign-off.** S3-C's stop (e) bars "any change to
monitor source beyond comments, or to an accepted model file or gate
(Model 0.2's modules; M3's `Policy.v`, `Binding.v`, `PolicyClaims.v`,
`PolicyAssumptions.v`; `run-proofs.sh`) other than the new importing
modules and gate extensions the M7 and M8 plans enumerate; a global
axiom in any model module". M17's modules are new importing modules,
and its gate lines are gate extensions, but neither of those plans
enumerates them. The model's page enumerates them, and its sign-off
decides the stop for exactly that list: as the M15 plan left the stop
to its design's sign-off, and as the [M11 plan](mvp-m11-plan.md)'s
acceptance decided it for its own list. Every other part of the stop
stands.

**Read, and not changed:**

| Rule | How this plan reads it |
| --- | --- |
| S3-C.2: MVP 2.0's steps are "In this order, each step a precondition of the next" | Model 0.3 is listed after the seven steps, with "also". It is not one of them, and no step is its precondition. Rule 13 still holds its build until M15's result |
| The MVP plan's D19: each rung is "planned by its own later revision or plan" | This plan, for one item of MVP 2.0 |
| S3-C.4: "Model 0.2's `Model.v` stays as accepted"; Q35 | M17-R1 |
| S3-C's stop (d), a change to the claim's text | None is planned (M17-R12). The ledger's rows are the page's to word, and the result's sign-off accepts them |
| S3-C's stop (i), an accepted M8 proof's translation unit, flags, or pins | Not met: rule 9 |
| The MVP plan's stop condition 1, on an accepted document's text | This plan's commit changes no accepted text, and its acceptance admits nothing to the stop's exception. No revision of the security model is planned (Q14). M17's later commits change maintained pages and the ledger's rows, each for the responsible human's decision with its commit, as in M14 and M15 |
| The MVP plan's stop condition 4, on the triggers | Model 0.3 is static. M17 adds no scenario and changes none, and it evaluates no trigger |
| The MVP plan's stop condition 6: "Checking machinery that grows beyond what the milestone's plan justifies" | M17 adds a generator, a differential check, and a check of citations. Section 10's limits are what this plan justifies, and a limit that is passed is stop 9 |
| The MVP plan's D12: "Each milestone plan states its CHERI alignment in one paragraph; no CHERI mechanism" | Section 1's paragraph |
| The MVP plan, on harts that each run one VS domain: "I5 and I7 apply to each hart's single entry and to M2's `pause` and `terminate`" | M17-R5: each hart's one entry is in Model 0.3. `pause` and `terminate` are not; stage 1 models them (section 5, row 12) |
| The security model, Part 7: a plan for its changes "needs its own authorization"; and the inventories of R1.5 and R5.8 | None of their rows is the generalization. Part 7's rows are the policy's, which M3 made. R1.5's are the binding's and the harts', which M3 and stage 1 made. R5.8's are the units' (Q6). Model 0.3 rests on S3-C.2 and on Q35, and it is authorized by the sign-offs of this plan and of the page |
| The M15 plan, Q16: "The abstract model's and the executable model's units (R5.8, Part 7) wait for a plan of their own: the MVP plan lists Model 0.3, the generalized model, among MVP 2.0's contents, apart from its seven steps." | Q16 gives the units a plan of their own, and names MVP 2.0's item for Model 0.3 in its reason. The sentence can also be read as sending the units to this plan. At its default (Q6), this plan is of the generalization, which U-13 names, and the units keep a plan of their own, written after M15's result, which may change what a unit's records hold. Q6's alternative has them here, as a second part of the page. At Q6's default, whichever reading is taken, M17's result says that the units' model is not made |

## 13. Questions and defaults

| ID | Question | Default | Alternative |
| --- | --- | --- | --- |
| Q1 | Names | M17, and M17-1 to M17-4 (M16 is kept for the plan of MVP 2.0's step (4)); "Model 0.3" for the model, as the MVP plan has it | The responsible human's |
| Q2 | Beside Model 0.2, or in its place | Beside: new modules, the accepted ones unedited (M17-R1) | Model 0.2's six modules made general in place. That changes the types of 23 accepted statements, the policy layer's reading of the sealed state, the executable model, and the pinned reports, and needs stop (e) decided for all of them |
| Q3 | The class of configurations | Every inventory and proposal that the model's validator accepts, as lists of any length. The bounds of the MVP core profile are parameters, which an instance fixes | The MVP core profile's bounds built into the model |
| Q4 | Which obligations | M17-R5, with the three narrowings that it names and with each hart's entry, and M17-R6 | Fewer, named by the responsible human: for one, no phases and no entry, so that only the obligations of validation, sealing, and derivation are restated (the order of those steps then held by the functions' types), and the rest stay stage 1's for its instances. Or the switch's four restated too, for a profile that the MVP does not run |
| Q5 | Which scenarios are instances | All four, each by its core inventory and proposal; `io-service` without its unit | Only those with a policy (`te-poc`, `anchor`) |
| Q6 | Units, masters, the platform description, and the `device` class in the abstract and the executable model (R5.8) | Not in M17: a plan of their own, written after M15's result, which may change what they must hold. This reads the M15 plan's Q16 as giving them that plan. Q16 can also be read as sending them here, which is the alternative (section 12) | In M17, as a second part of the page, written after M15's result |
| Q7 | The bridge to stage 1 (M17-R9) | In, for `te-poc` and `anchor`, with stage 1's modules unedited | Out, with U-13's replacement saying so |
| Q8 | The executable side (M17-R10) | A differential check against the validator that the monitor runs. The older executable model under `model/src/` (Model 0.2's, with M3's policy checker) is left as it is | That executable model made general too |
| Q9 | How M17 is put to the responsible human | Three sign-offs: this plan, the model's page, the result | The page folded into the result, with the characterization's findings reported instead |
| Q10 | Model 0.3 and step (4) | Model 0.3 is static. The page names what step (4)'s plan may build on, and decides nothing for it | A model of mappings that change, here. That would make M17 depend on step (4)'s design |
| Q11 | Review | An independent, read-only, automated review of the page's drafts and of the result, with its findings and their disposition in the internal records | None |
| Q12 | When the build is presented | After M15's result is accepted. The characterization and the page may be made before; and, after the page's sign-off, M17-3's commits on the working branch (rule 13) | Presented beside M15, on the responsible human's word |
| Q13 | The soft limits | Section 10's | The responsible human's |
| Q14 | The security model | No revision. Its invariants table names, for each of I1 to I8, the obligation that covers its fixed-instance form (for I9, none by name); the result's page and the ledger say what Model 0.3 adds, and a later revision may take it up | An additive revision in the result's range, which this plan's acceptance would then admit to stop condition 1's exception by name |
| Q15 | How this plan's decision is recorded | As its status says | A second commit that sets a decision record here |

## What acceptance would authorize

- **M17-2, and no more:** the characterization, in scratch (rule 6);
  and the writing of the model's page, with the disclosure's section,
  as a proposal at its own exact commits on the public line.

It would not authorize:

- any committed proof, tool, or test, or any change under `model/` or
  `mvp/` but the disclosure. The build and the words, M17-3 and
  M17-4, are authorized by the sign-off of the page;
- a change to an accepted text, to the claim, or to a ledger row;
- any step on the board, or any use of the held results;
- anything sent to another project;
- a push: each commit on the public line stays the responsible human's
  to sign off and push.

## Review record

An independent, read-only, automated review read this plan's drafts
before it was presented. Its findings and their disposition are in the
project's internal records.

## Status record

```text
mvp_m17_plan=accepted-if-its-proposing-commit-is-on-the-public-main-with-the-responsible-human's-sign-off;otherwise-proposed
mvp_m17=MVP-2.0;Model-0.3-the-generalized-model;apart-from-the-seven-steps;the-claim-ledger's-U-13
mvp_m17_decisions=three-in-order;this-plan;the-model's-page;the-result
mvp_m17_work_packages=M17-1-the-plan;M17-2-the-characterization-and-the-model's-page;M17-3-the-model;M17-4-the-words-and-the-gates
mvp_m17_authorizes=M17-2-only;M17-3-and-M17-4-by-the-sign-off-of-the-model's-page
mvp_m17_requirements=M17-R1-to-M17-R12
mvp_m17_page_decisions=12
mvp_m17_plan_rules=15
mvp_m17_plan_stops=12
mvp_m17_questions=Q1-to-Q15-at-their-defaults
mvp_m17_plan_decides=no-accepted-stop;S3-C's-stop-(e)-left-to-the-page's-sign-off
mvp_m17_plan_reads=12-rows-of-section-12;the-text-of-none-changed
mvp_m17_accepted_model_files=not-edited-but-for-the-gate's-lines-that-the-model's-page-enumerates
mvp_m17_results=proof-about-the-abstract-model;differential-agreement;no-statement-about-the-C-code
mvp_m17_claim=none-before-the-result;the-claim's-text-unchanged
mvp_m17_board=nothing
mvp_m17_sent=nothing
```
