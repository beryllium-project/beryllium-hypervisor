<!-- SPDX-License-Identifier: GPL-3.0-only -->
<!-- Copyright (C) 2026 James Morris <jmorris@namei.org> -->

# The scaling risks (H57): an analysis for MVP 2.0

The [synthesis](he-to-be-synthesis.md) of the Helium pathfinder's
lessons has a row, H57, for the risks that the pathfinder saw in
growing beyond its fixed setting. It names ten, defers them, and hands
them to two later steps: "S2: threat-model scope. S3: MVP non-goals".
The [MVP plan](mvp-plan.md) lists, among the contents of MVP 2.0, "the
H57 scaling and H58 residual-risk analyses" (S3-C.2). This page is the
first of the two. For each of the ten risks it says where the project
stands, on what evidence, and which planned step owns what remains.

It is written on the responsible human's direction of 2026-12-01. It
is an analysis. It selects nothing, builds nothing, changes no
accepted text, and makes no claim.

## Status

**Proposed by the commit that adds this page**, on the public
development line, where each commit is prepared unsigned and the
responsible human signs it off and pushes it. If that commit is on the
public `main` with the responsible human's `Signed-off-by`, the
analysis is accepted as MVP 2.0's scaling analysis, as of the tree
that it reads, with the two readings of section 1. Accepting it
decides none of the findings of section 5: each is a proposal, and
each needs a decision of its own.

## 1. What this page is, and how to read it

- **The statement of each risk is the synthesis's.** Row H57 reads:
  "more subjects and roots, dynamic policy, general scheduling,
  multiple harts, interrupts, devices and DMA, general guests", an
  eighth that this page calls *the flow property*, "evidence growth,
  and specification drift". The pathfinder's own page is not on this
  line, and was not used.
- **The eighth risk's name.** The synthesis names it by a word that
  the claim's page (`mvp/docs/claim.md`) forbids as the statement of
  a result, and keeps out of every release surface. Here *the flow
  property* means that nothing one VS domain does can be observed by
  another, but through a channel that was declared. The accepted
  texts keep two forms of it apart, and so does this page (3.8): the
  architectural form, in which what can be observed is the
  architecture's state; and the microarchitectural form, which adds
  caches, predictors, and time. Neither is the policy's flow
  analysis, which is narrower.
- **The tree that it reads** is the public line at commit
  `c1107fed1d1b50dddbb2f28491828c08af240171`, which ends M15's first
  range. M15's negative cases, its result, and everything after them
  are not in it. Two plans were proposed on the same day as this
  page: M16's, for step (4), and M17's, for Model 0.3. They are not
  part of that tree. Where this page mentions either, it calls it
  proposed, and no statement here rests on one.
- **Evidence is named by its class**, in the claim ledger's words: by
  construction, host unit test, adversarial test, deterministic
  report, semantic checker, emulation, diagnostic board run, proof
  about the abstract model, differential agreement, not run. A
  bounded model check is named as such. A diagnostic board run is a
  run on one K3 COM260 board, and is not a validation of hardware.
- **Reading 1.** The MVP plan's D19 has each rung of the ladder
  "planned by its own later revision or plan". This page is not a
  plan. It is one of MVP 2.0's listed contents, text only, and it is
  proposed directly.
- **Reading 2.** The analysis is dated. MVP 2.0's later steps will
  change some of its answers; section 3 says which.

## 2. The ten risks, at a glance

The last column begins with who owns what remains: **Owned**, a
planned step owns all of it; **In part**, a planned step owns part;
**Decided**, a decision stands; **None**, no planned step.

| # | The risk | Where it stands | What remains, and whose it is |
| --- | --- | --- | --- |
| 1 | More subjects and G-stage roots | Every scenario has two VS domains and two G-stage roots, and the code fixes both numbers. One scenario adds a device's assignment unit as a subject of the policy | **In part.** Step (3) sets one device path. No text sets a larger number of VS domains. The abstract model's general form is Model 0.3's, for which a plan is proposed |
| 2 | Dynamic policy | None. The one change of authority while the system runs is a pause or a termination, decided against grants that are sealed at boot | **Owned.** Step (4), the mapping and invalidation protocol, for which a plan is proposed; then step (5), dynamic management |
| 3 | General scheduling | None, by decision: one VS domain on each hart | **Decided.** Nothing in MVP 2.0. MVP 4.0's guest profile names a scheduler |
| 4 | Multiple harts | The static part is built: three harts under static ownership, each confined in the images that are built with M11's boundary | **In part.** Step (4) owns the mapping and invalidation protocol alone. The rest of the dynamic part is a non-goal with no step. The board's other harts are parked or unused |
| 5 | Interrupts | A guest sees its own timer. In one scenario, under emulation, one VS domain also receives its device's interrupts | **In part.** The tests of that delivery are M15's, not yet in. Any other delivery has no plan |
| 6 | Devices and DMA | The board's facts (M13), the model (M14), and one static device path under emulation (M15, whose negative cases are next) | **In part.** M15's negative cases and result; then a restart (step (5)). A device path on the board needs a plan of its own |
| 7 | General guests | One pinned Linux kernel, one virtual CPU, no floating point or vector state, with small programs and a shell | **Owned.** Step (6), the first non-Linux VS domain; then MVP 4.0's guest profile |
| 8 | The flow property | Not shown, and not claimed, in either form. The policy's flow analysis covers declared memory channels | **None.** No planned step owns it |
| 9 | Evidence growth | The gates, which are the checks that a result passes from a clean checkout, grew from seven to nine and from 17 minutes to about seven hours. Soft limits were re-set often, and no work was cut | **None.** Each plan's soft limits, and the MVP plan's stop condition 6, which names no number. No plan in force limits the gates' total time or a record's size |
| 10 | Specification drift | About a dozen mechanisms bind a text or a model to the code. The records hold cases of drift, each found by a gate, a review, or a reading (4.2) | **In part.** MVP 2.0's "formalize". Binary correspondence stays with the assurance release, which has no place in the ladder |

## 3. Each risk

### 3.1 More subjects and G-stage roots

- **Today.** Each of the four scenarios (`two-guests`, `te-poc`,
  `anchor`, `io-service`) has two VS domains, on harts 1 and 2, each
  with one G-stage root and one VMID. The code fixes those numbers.
  The sealed configuration's declarations allow two VS domains and
  two G-stage roots (`BE_MAX_DOMAINS` and `BE_MAX_ROOTS` in
  `include/be/manifest.h`; the MVP's port keeps both). The layout
  header has two (`BE_MVP_DOMAINS` in `mvp/src/mvp-layout.h`), each
  G-stage root at a fixed address with a fixed VMID, on a platform
  that it counts as eight harts. A third VS domain is a change to
  those declarations and to that header, which is a pinned input of
  M8's pilot. The rest of the sealed configuration is bounded: at
  most 24 resources, 12 authorities, 8 mappings, and 3 channels
  (`mvp/tools/port.py`). `io-service`'s policy is the first with a
  subject that is no VS domain: its device's assignment unit, the
  smallest set of devices that can be given to one owner
  ([Revision 5](security-model-v1.md) of the security model).
- **Evidence.** By construction, for the scenarios' numbers. Host
  unit test, for the sealed configuration's validation. For the
  policy's analyses on the instances and on seeded defects:
  adversarial test, deterministic report, and differential agreement
  (the ledger's C-13); and, for the manifest's conformance to the
  policy, proof about the abstract model too (C-02).
- **Two ceilings already met.** Both were met under M11, and M11's
  texts name both as limits. No text carries either forward as a
  constraint on a step that adds a VS domain, a unit, or a hart.
  - *PMP entries.* A hart has sixteen. A profile may have ten, which
    is what the firmware leaves under Smepmp, the extension under
    which PMP rules bind M-mode too. Under emulation, a device tree
    with an OpenSBI domain one region over the budget did not reach
    S-mode, and the [M11 plan](mvp-m11-plan.md) made a profile over
    the budget a stop (its F13 and its stop 3). The
    [M15 design](mvp-m15-design.md) counts the entries with a device
    in the path (its F-11): the hart of `anchor`'s second VS domain
    "needs 10 (11 with that page in, as prototype B had it), or 9
    with two declared pages". The page is the owner's interrupt
    file's, and `io-service` declares two pages.
  - *The firmware's heap.* The project's firmware allocates one
    context for each pair of an OpenSBI domain and a hart. On the
    board, with sixteen harts and a vector length that the records
    infer as 256 bits (open item 148 of `mvp/README.md`), `anchor`'s
    35 contexts did not fit the default heap, and the cold boot
    stopped. No gate had shown it, because the emulated machine has
    eight harts, no vector extension, and smaller interrupt
    controllers. The heap had been named as a risk before that
    sitting, and not followed up (the
    [M11 evidence record](mvp-m11-evidence.md)). The cold boot's heap
    is now sized in the firmware's device tree, with a floor on the
    free heap that the banner must show. The firmware still
    allocates at each hart's first warm start: a shortfall there
    stops that hart in M-mode without a line, and one row of the
    firmware's own tests ends with 1,344 bytes free (open item 149).
- **What remains.** Step (3) sets one device path, with its I/O
  service VS domain, and M15 builds "no second assigned unit". No
  accepted text sets a number of VS domains, units, or G-stage roots
  for MVP 2.0 as a whole, or later. The abstract model still
  enumerates the old fixed profile (the claim ledger's row U-13,
  which says what is not claimed); its general form is Model 0.3's,
  for which a plan is proposed.

### 3.2 Dynamic policy

- **Today.** Nothing that bounds memory, and no grant, changes after
  boot. The one change of authority is M2's `pause` and `terminate`,
  which the control hart decides against the sealed grants. The
  security model's Part 6 states a ceiling for the dynamic case and
  says what it does not define: the form of a management request, the
  delegation envelope, "generations and their freshness", and the
  record of each request.
- **Evidence.** For `pause` and `terminate`: host unit test,
  adversarial test, semantic checker, emulation, and diagnostic board
  run (the ledger's C-07); and, about the abstract model, proof
  (stage 1, which is M8's model of the three harts). For the two
  triggers that would bring in capabilities or a check at run time:
  each configuration that was evaluated has the result "does not
  fire"; the security model's third use case, dynamic management
  (U3), is "undecidable without a later input".
- **What remains.** Step (4), the protocol that changes a mapping
  while the system runs; and step (5), dynamic management, which the
  MVP plan places "after H08 and H09 are evaluated for it". H08 and
  H09 are the two triggers.

### 3.3 General scheduling

- **Today.** None. "No scheduler" is the MVP plan's scope: each VS
  domain has a hart of its own, and a guest's wait for an interrupt
  completes on that hart. M11 added a timer tick on each hart, at
  which a hart reads its records; a tick switches no guest. The
  scheduler of the bring-up series (B7) stays history.
- **Evidence.** Emulation and diagnostic board run, for the static
  layout; host unit test and proof about the abstract model, for the
  control hart's round-robin drain of the harts' rings.
- **What remains.** Nothing in MVP 2.0, whose row says "Not a general
  VMM". MVP 4.0's guest profile lists "a scheduler" and "resource and
  availability limits". Availability is outside every claim so far.

### 3.4 Multiple harts

- **Today.** Three harts under static ownership: a control hart and
  two VS-domain harts. Each VS-domain hart exchanges records with the
  control hart alone, and since M11 each record is read at its
  reader's own tick; the two VS-domain harts exchange nothing
  directly. In the images that are built with M11's boundary, each of
  the three is confined to a physical access profile of its own:
  under emulation, and in two sittings on one board. The images of
  the MVP 1.0 release have no boundary.
- **Evidence.**
  - Diagnostic board run: MVP 1.0's campaigns and M11's two sittings,
    on one board.
  - Emulation: machines of eight harts, with both compilers.
  - Proof about the abstract model: stage 1's 26 theorems over the
    interleavings of the three harts, under five ordering premises.
  - Semantic checker: the five litmus tests that discharge those
    premises for the compiled sequences of `two-guests`' monitors,
    at the commit that the litmus record names, and for nothing
    else. At the tree that this page reads, that record is stale for
    one symbol (4.2).
  - Adversarial test: M11's hostile-monitor images.
- **What the evidence does not reach.** The hardware's fences,
  caches, and timing are exercised only as they behave (the ledger's
  row U-11). The MVP plan's own risk row says that an ordering
  between harts that holds under the emulator may pass on the board
  by luck.
- **The other harts.** MVP 1.0's texts count the K3's eight X100
  harts, three of them used. The vendor's device tree has sixteen
  harts, eight of them without the hypervisor extension (M13's
  record). The limit of the boundary's claim
  (`mvp/docs/claim-boundary.md`) says of "The thirteen harts that the
  monitor does not use" that "Nothing shows their state".
- **What remains.** Step (4) owns the serialized mapping and
  invalidation protocol: a change that one hart makes and another
  must take up. The rest of the dynamic part stays a non-goal of the
  MVP plan, with no step: the global control lock, migration,
  overcommit, a hart that is started or stopped after the boot
  barrier, and multicore hardware validation. MVP 2.0's row excludes
  "multicore beyond static ownership unless its plan says so". What
  the emulator can show of step (4) is limited. In M0's probes, after
  a switch with no fence under a shared VMID, the board showed a
  translation that had stayed cached, and the emulator showed the new
  mapping.

### 3.5 Interrupts

- **Today.** In MVP 1.0, "No guest sees an injected interrupt": a
  guest has its own timer, and no more. M15's design gives one VS
  domain, in `io-service` alone, the interrupts of its device's unit,
  under emulation, and its sign-off decided the accepted stops for
  that scenario by name.
- **Evidence.** Emulation and semantic checker, for `io-service`'s
  runs in M15's first range. The negative cases for interrupts are
  not run yet.
- **On the board.** M13's record gives seven guest interrupt files on
  each of harts 0, 1, and 2, where the documents give eight, and
  leaves the count on the other harts not established.
- **What remains.** Delivery to any other VS domain, a second unit's
  routes, and a route that changes have no plan. By Revision 5's
  I36 (a), within one boot a unit's "recorded reach, and its routes
  do not change". MVP 4.0's profile lists "interrupt virtualization".

### 3.6 Devices and DMA

- **Today.** Three of MVP 2.0's steps: the board's device facts
  (M13); the device and DMA object model, Revision 5 (M14); and one
  static device path under emulation (M15), whose first range is
  accepted and whose negative cases are next.
- **Evidence.** For M13: its record's own classes (document, source,
  files, board-Linux, and probe), of which the probes are diagnostic
  board runs; it is evidence for no claim. For M14: none; its
  invariants are specification. For M15 so far: semantic checker,
  adversarial test, and emulation.
- **On the board.** [M14's result](mvp-m14-result.md): "On the board,
  no unit could be assigned to a VS domain on the record alone."
- **What remains.** M15's negative cases and its result; a restart of
  a device's owner (step (5)); a second unit; a device path on the
  board, which needs a plan of its own; and the abstract model's
  units, which by the M15 plan's Q16 "wait for a plan of their own".

### 3.7 General guests

- **Today.** One guest kernel for every scenario: the pinned upstream
  Linux, with one virtual CPU and no floating point or vector state,
  running small programs and, since M7, a shell. M15 adds the options
  that its device needs. The claim says that the guests' software "is
  a test input".
- **Evidence.** Deterministic report, for the guest's rebuild;
  emulation and diagnostic board run, for the sessions.
- **What remains.** Step (6), the first non-Linux VS domain. Guests
  with floating point or vector state, or with more than one virtual
  CPU, have no plan before MVP 4.0, whose plan fixes a guest profile.
  Its row says that general guests are "not an exit criterion; the
  profile is".

### 3.8 The flow property

- **Today.** No theorem states it in either form, for one hart or
  for several, and the claim's page bars its name as the statement
  of a result. What exists is narrower. The policy's flow analysis
  (A6, one of the security model's offline analyses) shows that the
  flows between subject types are those of the declared memory
  channels. It reads the policy's rules, and says nothing of what
  running code can observe. Every claim leaves out channels through
  caches and timing, and no test looks for one.
- **Evidence.** Proof about the abstract model and differential
  agreement, for A6 on the instances. For the property itself: not
  run. The required limits of Model 0.1 and of Model 0.2 each say
  that the model does not prove the full property.
- **What remains.**
  - *The architectural form.* The implementation plan names it as a
    proof target "for selected single-hart static configurations".
    No plan schedules it.
  - *The microarchitectural form.* Part 1 of the security model
    defers it, and the implementation plan's first milestone does
    not claim it. The MVP ladder lists "side-channel research and
    stronger profiles" as unplaced. The second analysis, of the
    residual risks, takes up the channels themselves.

### 3.9 Evidence growth

Section 4.1 has the numbers. In short: the gates and their records
grew several times over between the first release candidate and M11's
candidate; most plans' soft limits were re-set, always upwards, and no
work was cut for one; and since M10 no page reports the ratio of
checking code to monitor code, which M1 and M2 limited. The MVP
plan's stop condition 6 stands: "Checking machinery that grows beyond
what the milestone's plan justifies (S1 H43)". It names no number.
M8's plan limited the model's proof time, and the verifier's own
limits bound each run; no plan in force limits the gates' total time
or a record's size.

### 3.10 Specification drift

Section 4.2 has the mechanisms and the cases. In short: a text or a
model is bound to the code by generated files, by pins, and by gates
that compare them. Each case in 4.2's table was found by one of
those, by a review, or by a reading, and none by a running guest. The
open items of `mvp/README.md` and the plans' errata hold further
cases, which this page does not count. The gaps that the texts
themselves name are in finding 6.

## 4. Two risks in numbers

### 4.1 Evidence growth

| Point | Gates | Time for all gates | `verify` | The gates' record |
| --- | --- | --- | --- | --- |
| Release candidate 1 (M4, 2026-10-29) | 7 | 17 minutes | not yet a gate | 422 files, 2.4 MB |
| Release candidate 4 (M10, 2026-11-05) | 8 | 4 hours 10 minutes | 13,254 s | 641 files, 5.6 MB |
| M11's candidate (2026-11-18) | 9 | 6 hours 45 minutes | 19,847 s | 1,209 files, 16.1 MB |

- The gates' times are from each evidence record's own table. The
  records' sizes were counted in the tree. The first and the third
  record name the host, the workstation `l1`; the second says "the
  development workstation". None says what else ran beside the
  gates.
- One whole `./mvp/mvp check`, by the same records: about 6 minutes
  at release candidate 1, with 76 attempts under the emulator; 11
  minutes at release candidate 4; 21 minutes at M11's candidate. At
  M15's first range it took about 33 minutes, with 118 to 121 runs,
  on eight of the host's CPUs by that range's record; so that time
  is not strictly comparable with the others.
- `verify` grew when its time limits were doubled during M11, so that
  every run would finish in one round (the M11 plan's decision
  record).
- **Soft limits.** Three examples. M5's code: planned at 5,000 lines,
  re-set to 10,000, and measured at 7,439. M8's lane "Bridge and
  contracts": planned at 3,000, re-set three times to 13,000, the
  third time by the M10 plan's erratum 2, and measured at 12,248.
  M11's harness: planned at 3,500, re-set three times to 15,000, and
  measured at 12,365. Each plan says in its own words that a limit
  which is passed is a point for re-evaluation, and never a cut to
  the work; the M8 plan's words are "a stop for re-evaluation of the
  limit, never a cut to the work".
- **The ratio of checking code to monitor code.** M0 reported 1.80.
  M1 limited it to 2.2 and M2 to 2.3. M7, M9, and M10 reported it and
  did not limit it: 2.083, 2.294, and 2.349. No page reports it for
  M11 or M15.

### 4.2 Specification drift

**What binds a text, a model, or a record to the code today:**

| Mechanism | What it binds |
| --- | --- |
| The generated layout (`model/tools/gen-concrete-layout.py`) | The model's constants to the monitor's layout header, byte for byte |
| The readings gate (`model/tests/check-concrete-readings.sh`) | Each of stage 1's 100 citations to a symbol that exists in the monitor's source |
| The layout-source check (`mvp/tests/check-layout-source.py`) | The link script's bounds to the layout header |
| The claim ledger's check (`mvp/tools/claim-ledger.py`) | Each claim row's evidence, by SHA-256 and commit; the claim pages' words |
| The target digests (`mvp/verify/target-digests.txt`) | The two leaves of M8's pilot (`mvp-sbi.c` and `mvp-ring.c`), their headers, flags, and tools, to the verifier's records. M8's outcome is inconclusive: no monitor function has a C-level contract proof |
| The token-stream gate (`mvp/verify/tools/token-equal.py`) | An annotated copy of a leaf of that pilot to its source, token for token |
| The litmus record (`mvp/verify/litmus/sequences.txt`) | The five litmus tests to the compiled sequences of 55 symbols, at the commit that the record names. `verify` runs its check; `./mvp/mvp check` does not |
| The reference manifests (`mvp/tools/gen-reference.py`) | Each image's expected measurements to what the monitor logs |
| The platform description's check (`mvp/tests/check-platform.py`) | `io-service`'s description to the emulated machine as it runs |
| The pins of the guest and of the tools, and the evaluator | Every built output to its inputs |
| The documentation's source checks | Links, references, and navigation of the planning pages |

**At the tree that this page reads, the litmus record is stale, by
design.** M15's guest changed the size of the plain guest's Image,
which GCC folds into one recorded symbol (`be_mvp_runtime_main`). So
the check of the sequences fails from M15's first range until the
record is derived again at M15's candidate, though no ordering
premise's instructions change (open item 153 of `mvp/README.md`; the
[M15 evidence record](mvp-m15-evidence.md)).

**Cases of drift in the records.** One example of each way of finding
one, with what drifted from what:

| Case | Kind | Found by |
| --- | --- | --- |
| The policy layer's hand-copied citations of the monitor's source had gone stale | A model against the code | A design review. Stage 1 has cited by symbol since, under a gate; the older lines stay as they were read |
| A function that stage 1 cites was renamed | A model against the code | The readings gate, as designed |
| The litmus record went stale when the layout changed | A record against the code | `verify`'s check of the sequences, as designed |
| The litmus record is stale at this tree (above) | A record against the code | Known by design, and written down. `./mvp/mvp check` does not run that check |
| The boot link script kept an old bound as a literal | Code against code | The link, which refused a larger guest; a check now ties the two |
| A later record's commit broke a pin of the claim ledger | A text against its pin | The ledger's check |
| The implementation plan gave the documents' number of guest interrupt files, eight, where harts 0 to 2 of one board have seven | A text against the board's facts | M13's record; the line was corrected by a commit of its own |
| Open items of `mvp/README.md` whose state disagrees with a later evidence record | A list's states against the records | This analysis (finding 7) |

## 5. What the analysis finds

Each is a proposal for a later decision. None is made here.

1. **No step of the ladder owns the analysis, or what stays
   deferred.** The synthesis's "Defer" means that "a named later step
   decides, at a stated trigger", and its row hands H57 to S2 and S3.
   Both took it up. S3, the MVP plan, decided multiple harts: three
   under static ownership in MVP 1.0, with the dynamic part a
   non-goal that cites H57. S2, the security model, deferred
   availability and the microarchitectural form of the eighth risk.
   The MVP plan then names this analysis among MVP 2.0's contents,
   with no position and no gate. Of the ten risks, two have a named
   step for all that remains (rows 2 and 7 of section 2); five have
   one for part of it (rows 1, 4, 5, 6, and 10); one is a decision
   that stands (row 3); and two have none: the flow property (row 8),
   and the growth of the evidence (row 9), which has a stop and no
   measure.
2. **Two ceilings were met under M11, and no text carries them
   forward** (3.1): the PMP entries of a profile; and the firmware's
   heap, at the cold boot, for each pair of an OpenSBI domain and a
   hart, and at each hart's first warm start. M11's texts name both
   as limits. A plan that adds a VS domain, a unit, or a hart could
   state both numbers at its start.
3. **No number is planned, and the code fixes two.** Every scenario
   has two VS domains, and the sealed configuration's declarations
   and the layout fix that number (3.1). No accepted text says
   whether MVP 2.0 ends with two.
4. **What the emulator cannot show is on the record, in three
   places.** M0's probes, for a translation that stays cached (3.4).
   M11's evidence, for the heap (3.1). And the limit in the M15
   design, which lists for its machine: an IOPMP; a request that
   calls itself translated; a fetch by a device; a device that picks
   its own identity, or one whose identity a register field sets,
   since the machine has no bridge; caches; a clock or transceiver
   control of one device; and a system reset. M15 rests on emulation
   alone, and each later step under emulation inherits that list. A
   step's plan could say which of its results the list bears on.
5. **The evidence's cost has no measure.** At M11's candidate the
   gates took six and three quarter hours, `verify` five and a half
   of them. Stop condition 6 names no number, and the one ratio that
   earlier plans limited is no longer reported (4.1). A result could
   report the gates' time, the records' size, and that ratio, each
   beside the last result's.
6. **The gaps in what binds text to code**, each named by an accepted
   text: the litmus record "covers the two-guests monitors only"; its
   check runs in `verify` alone, so a stale record passes
   `./mvp/mvp check` (open item 153); the readings gate checks that a
   cited symbol exists, and not what it means; stage 1's theorems
   "are not asserted of `io-service`'s images"; and the abstract
   model has no unit.
7. **Texts that disagree**, for errata:
   - MVP 1.0's texts count eight harts on the board, its X100 harts;
     M13's record and the boundary's limit count sixteen (3.4).
   - The implementation plan and the open-tooling page put binary
     correspondence at milestone 8 in one place each, where the
     assurance release is milestone 9; the synthesis noted it, and
     the lines stand.
   - A dated page, the project snapshot at release candidate 2, says
     that the upstream Sail model lacks the hypervisor extension, and
     the synthesis's row H37 speaks of "where mainline Sail lacks H".
     The M12 plan's first revision records the pull request that
     added it (1769, 2026-08-20), and a maintained page
     (`cheri-alignment.md`) the release that carries it (0.14). A
     plan that uses that model takes the later fact.
   - Open items 104, 127, and 139 of `mvp/README.md` read as open.
     The M9 and M10 evidence records say what closed the first two,
     and the sitting that the third waits for has run. Nothing checks
     that list's states.
8. **This page will age.** Steps (4) to (7) change rows 1, 2, 4, 5,
   6, 7, and 10. A later plan could carry a short revision of it;
   this page names none.

## 6. What this page does not do

- It changes no accepted text. A finding that an accepted page
  should change is a proposal for an erratum or a revision, at its
  own commit.
- It makes no claim, and adds no evidence. Each statement of evidence
  here is an accepted record's, named by its class.
- It says nothing of the board beyond what the public records say.
- It rests no statement on the two plans that were proposed on the
  same day.
- It does not rank the risks, and it plans no work.

## Review record

An independent, read-only, automated review read this page's draft
before it was presented. Its findings and their disposition are in the
project's internal records.

## Status record

```text
h57_analysis=accepted-if-its-proposing-commit-is-on-the-public-main-with-the-responsible-human's-sign-off;otherwise-proposed
h57_analysis_scope=the-synthesis's-row-H57;ten-risks;MVP-2.0's-listed-content
h57_analysis_tree=c1107fed1d1b50dddbb2f28491828c08af240171;the-public-line-at-the-end-of-M15's-first-range
h57_analysis_ownership=owned-2;in-part-5;decided-1;none-2
h57_analysis_findings=8;each-a-proposal;none-decided-here
h57_analysis_changes=no-accepted-text;no-claim;no-code
```
