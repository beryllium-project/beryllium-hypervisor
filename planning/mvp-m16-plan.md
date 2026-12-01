<!-- SPDX-License-Identifier: GPL-3.0-only -->
<!-- Copyright (C) 2026 James Morris <jmorris@namei.org> -->

# MVP 2.0 milestone M16 plan: the serialized mapping and invalidation protocol

This plan bounds milestone M16. It is step (4) of MVP 2.0 in the
[MVP plan](mvp-plan.md) (S3-C.2): "implementation-plan milestone 4's
serialized mapping and invalidation protocol, which dynamic management
and the device path both need, with its proof targets in 2.0's
formalization".

It is written on the responsible human's direction of 2026-12-01,
given while [M15](mvp-m15-plan.md), the first device path, was under
way. M16 follows M15 in the MVP plan's order, and its build does not
begin before M15's result is accepted (rule 14). M16 runs under
emulation. It plans nothing on the board, and sends nothing to anyone.

## Status

**Proposed by the commit that adds this page**, on the public
development line, where each commit is prepared unsigned and the
responsible human signs it off and pushes it. If that commit is on the
public `main` with the responsible human's `Signed-off-by`, this plan
is accepted as written, with Q1 to Q17 at their defaults, with the two
decisions that section 12 names, and with its readings. Any other
answer needs a revised commit before the sign-off. The signed commit
differs from the one reviewed only by that line and its committer
date; if it must be rebased first, the internal record says so. The
project's internal records keep both commit IDs and the instruction.

The commit that adds this page changes the text of no accepted
document, and no file under `model/` or `mvp/`.

## 1. What M16 is

- **The gap.** Today no G-stage mapping changes after boot. The
  control hart builds every VS domain's G-stage tables before it
  publishes the blocks (`BE_MVP:07`). Each VS-domain hart installs its
  G-stage root once, and never writes `hgatp` again. What confines
  M15's device is installed once, before its owner runs. The
  [M0 plan](mvp-m0-plan.md) says of its step of hart starts: "After
  this step no hart is started or stopped, no root is written, and no
  frame changes owner". A VS domain that is restarted, a page that one
  VS domain's guest loses and another's then gets, and a device path
  whose mappings change, each need the opposite: a way to change what
  a guest can reach while the others run, which leaves no translation
  of what was taken away in use anywhere.
- **What M16 makes.**
  1. The protocol, as a specification: one control operation at a
     time, which takes the mappings in force from one declared state
     to another. It withdraws. It has every hart, and every enforcing
     element, that may hold a translation of what was withdrawn
     discard it, and it takes each hart's own record that it did.
     Only then does it give anything, or count the change as done.
     Each step has a defined result when it fails.
  2. Its proof targets, as the implementation plan names them: each
     stated in a form that can be proved or checked, with the class of
     evidence that it gets.
  3. A first build, under emulation: the protocol for a VS domain's
     declared pages, in one scenario, with tests in which a step is
     left out (Q17).
  4. An account of what the emulator can show of it, and what it
     cannot.
- **A mechanism, and no vocabulary.** Who may ask for a change, and in
  what words, is step (5)'s: "restart, notifications, a management
  vocabulary". In M16 the changes are a list that the scenario
  declares and that is sealed with the configuration. The control hart
  carries them out, each at a time that the scenario declares (Q5).
- **Inside what was declared.** At its default, every state that M16
  can put in force lies inside one configuration, the union of the
  declared states, which is analysed before boot as a static
  configuration is today, and sealed. In it each private frame has
  one VS domain, and a frame that two VS domains map is a declared
  page of the policy's. Every hart's physical access profile is built
  for that union, and a state gives a VS domain no more than the union
  does (Q7, Q8). So a frame passes from one VS domain's guest to
  another's only as a declared page that the policy lets both VS
  domains hold.
- **Static ownership stays.** Each VS domain stays on its hart for the
  whole boot. No hart is started or stopped, no VS domain moves, and
  no VMID changes.
- **The boundary stays.** M11's physical boundary is kept as accepted:
  no physical access profile changes within a boot, and M-mode takes
  nothing from HS-mode code (M16-R9). So a change binds a guest, which
  is code in VS or VU mode. It does not bind HS-mode code on a
  breached hart, whose reach is its hart's profile, the same before a
  change and after it. This plan says so now (section 3, fact 4;
  M16-R8).
- **The device side is specified, and not built, at its default.** An
  enforcing element is what stands between a device's requests and
  memory, such as an IOMMU; the glossary has Revision 5's terms. The
  protocol's part for an element, an IOMMU's commands and how their
  completion is known, is written down. Nothing that M16 builds
  changes a unit's reach, or directs an element after its unit's
  handoff (Q6).
- **Its results.** Proof about the abstract model, for the protocol's
  order. For the build: emulation, with adversarial tests, and the
  image checker's rules. None of them shows anything of a real hart's
  translation cache (section 9).
- **Three decisions for the responsible human, in order:** this plan;
  a design, which is text, written after a characterization in
  scratch, with an additive revision of the security model before it
  (Q9); and the result. Only the plan's acceptance is asked now.

## 2. Inputs

| Input | What M16 takes from it |
| --- | --- |
| The [MVP plan](mvp-plan.md) | S3-C.2's row for MVP 2.0; the hart model, with D14 and D15; its scope, its M0 text, its method table, and its non-goals; stop conditions 1, 3, 4, and 6; S3-C.4, with its re-proof rule; S3-C's stops (c), (d), (e), and (i); S3-D's M11-R1 and M11-R2, and its stops (m), (n), and (o) |
| The [implementation plan](implementation-plan.md) | "Selected concurrency model": Stage 2, with its proof targets and what it defers; milestone 4 |
| The [security model](security-model-v1.md) | I1 and I7; Part 3's A6; Part 5's result for the dynamic case; Part 6, the dynamic authority ceiling; Revision 1's I13 to I16 and R1.2; Revision 2's I17; Revision 3's I19; Revision 4's I21 to I28 and R4.3; Revision 5's I32, I35, and I36, and R5.8 |
| The claim (`mvp/docs/claim.md`) and its ledger | The limit's sentence on dynamic operation; the rows C-03, C-05, C-18, and C-41 |
| The [M0 plan](mvp-m0-plan.md) and its board record | The boot barrier; the two probes of VMID tagging, and what one board showed (`mvp/results/20261025-com260/platform-record.md`) |
| The [M11 plan](mvp-m11-plan.md) and its [proof-impact review](mvp-m11-proof-impact.md) | F3, F4, F5, F13, F15, and F16; D-2's six rules; D-5's profiles; D-7, signalling at each hart's tick; D-8, the calls of a confined hart and the room that it keeps in its ring; the conditions that kept stage 1's statements |
| The [M15 plan](mvp-m15-plan.md) and the [M15 design](mvp-m15-design.md) | Rule 8, stop 3, and Q15 (M15 is static); the facts about the IOMMU model's caches and commands; the design's 4.4, 4.8, and 4.9; the sentences that it named as untrue of its scenario |
| The [M8 plan](mvp-m8-plan.md), its [specifications](mvp-m8-specifications.md), and its [evidence](mvp-m8-evidence.md) | Stage 1's scope and its ordering premises L1 to L5; the relational target for the word "refinement"; the recommendation for each class of claim; what the target digests and the litmus record bind |
| [Model 0.2](architecture-model-0.2.md) | The switch between two G-stage roots on one hart, with its translation cache, its fence, and its two obligations |
| The [isolation-engine research page](isolation-engine-policy-research.md) | The one written shape of the protocol. That page selects nothing |
| The RISC-V privileged architecture (version 20250508), the SBI specification (v3.0), the RVA23 profile, and the RISC-V IOMMU specification (20260222) | What may be cached, what a fence covers, and what completion means |
| The pinned emulator's source (QEMU v10.2.2) | What it models of a hart's translation cache and of an IOMMU's |
| Other systems, as background that decides nothing | seL4 17.0.0 and its proofs' repository; Linux v7.3's KVM for RISC-V and its RISC-V IOMMU driver; four published proofs about cached translation: Syeda and Klein (Journal of Automated Reasoning, 2020); Li, Li, Gu, Nieh, and Hui (USENIX Security, 2021); Tao, Yao, Li, Li, Nieh, and Gu (SOSP, 2021); and Simner, Armstrong, Pichon-Pharabod, Pulte, Grisenthwaite, and Sewell (2022) |
| The tree at this plan's commit | `mvp/` (the monitor, the firmware's configuration, the tools, the scenarios) and `model/` |

## 3. What is known at the start

Read from the tree at this plan's commit and from the specifications.
Nothing was built or run for this plan.

In this plan **the boot barrier** is the plans' barrier as Revision 4
reads it: "the end of the control hart's boot work, the hart starts
included". The publication of the blocks, which the source marks
`BE_MVP:07`, comes before it.

1. **No G-stage mapping changes after boot today.** The control hart
   builds and walks every VS domain's G-stage tables before it
   publishes the blocks (`mvp/src/mvp-runtime.c`, `build_gstage`).
   Each VS-domain hart installs its `hgatp` once, at its entry,
   through the accepted install: the write, an `hfence.gvma` for every
   address and every VMID, and a readback
   (`arch/riscv/be/privileged.S`). The image checker admits a write of
   `hgatp`, and that fence, in the accepted functions alone, and one
   call of the install, the VS-domain hart's. It admits no hypervisor
   load or store instruction, so no hart translates another VS
   domain's address through hardware. (The probe images and the
   hostile-monitor images are test images, under rules of their own.)
   VMIDs 1 and 2 are fixed.
2. **No confined hart can write a table.** I22 (d): no profile allows
   "a write to the monitor's code or constants, to the sealed
   configuration, to a G-stage table, or to the log page or its
   registers". By the M11 plan's D-5, a VS-domain hart reads its own
   G-stage pool and no other, and the control hart's profile holds no
   pool. In `io-service`, no profile holds the IOMMU's registers, its
   tables, or its command queue (the M15 design, 4.4).
3. **A VS-domain hart's HS-mode code can still write its own
   `hgatp`.** "PMP cannot stop a write to `hgatp`, so a forged `hgatp`
   is tested by the access that follows it" (S3-D). Each access is
   then checked at every table page and at its final address (the M11
   plan, F3).
4. **So two things bound two attackers.** The G-stage mapping in force
   bounds a guest: code in VS or VU mode. The physical access profile
   bounds Revision 4's attacker, HS-mode code on a confined hart. A
   VS-domain hart's profile is built to allow what its VS domain's
   mappings give (D-5), and I22 (a) lets it allow "no frame and no
   right beyond what the sealed configuration's mappings give the VS
   domain bound to that hart". I25 keeps it fixed: "Within one boot,
   nothing gives a confined hart its boot access back, or any other
   profile". A page that is withdrawn from a VS domain while it runs
   is therefore still inside its hart's profile, if that profile was
   built for a state that held the page.
5. **Harts signal by records, read at each hart's own timer tick.**
   Across OpenSBI domains the firmware delivers no interrupt (the M11
   plan, F5), so M11 replaced MVP 1.0's interrupts between harts by
   ticks: "One tick period at most for each hop. A pause or a
   terminate takes up to four hops" (D-7). The firmware's build leaves
   the remote-fence calls out (`mvp/firmware/config`), and a confined
   VS-domain hart may make no firmware call (D-8).
6. **The control hart serializes already.** It drains the harts' rings
   in turn, one record for each ring in each pass. A requester has at
   most one management request outstanding. A pause or a terminate is
   complete when the target's own record says so
   (`mvp/src/mvp-runtime.c`, `mvp/src/mvp-hart.c`). A VS-domain hart's
   records to the control hart share one ring with its guest's console
   lines, and the hart fails at once if a post would leave less than
   the room that it keeps for its last records (D-8).
7. **What the architecture requires of a hart.** A store to a page
   table, and a write of `hgatp`, invalidate nothing. Until a hart
   executes a fence that covers it, the hart may use any translation
   that was valid at some time since its last such fence.
   `SFENCE.VMA`, `HFENCE.VVMA`, and `HFENCE.GVMA` act on the hart that
   executes them, and on no other. `HFENCE.GVMA` covers what the hart
   derived from G-stage tables; by a note of the specification's, a
   hart that caches both stages combined must discard such entries
   too. After a write of `hgatp`, where the tables changed "or if a
   VMID is reused, it may be necessary to execute an HFENCE.GVMA
   instruction". The RVA23 profile requires, of its supervisor level,
   the hypervisor extension, Svinval, and Svade.
8. **What the firmware interface offers.** An SBI remote-fence call
   takes a mask of harts from its caller and, but for the call that
   fences instruction caches, a range of addresses. Its success means
   "IPI was sent to all the targeted harts successfully."; the
   specification does not say that the call returns only after those
   harts have fenced.
9. **What an IOMMU requires.** It may cache a device context and the
   translations of both stages. Until software invalidates what it
   cached, it "may use the old value of the entry or the new value of
   the entry". By its specification it "may execute the fetched
   commands out of order", and its taking a command from the queue "is
   not a guarantee that the commands fetched by the IOMMU have been
   executed or committed". Only the completion of its fence command
   shows that the commands before it were carried out.
10. **What the pinned emulator models of a hart.** Its translation
    cache holds no VMID. It is emptied whole by every fence, whatever
    the operands; by every write that changes `hgatp`, `satp`, or
    `vsatp`; by every change of PMP; and at every passage between a
    guest and HS mode (`target/riscv` in its source). So a run under
    it cannot tell a narrow fence from a wide one, cannot show a fence
    that is missing from a trap's path, and can show a stale
    translation only on a hart that stays in its guest. One board
    showed the other side in M0, in a diagnostic board run (the
    ledger's C-18): after a switch with no fence under a shared VMID,
    a translation stayed in use there, and the emulator showed none.
11. **What it models of an IOMMU.** It keeps a device context and a
    translation until the command that invalidates it, or a reset;
    identity translations and MSIs are not cached, and two contexts
    with one `GSCID` share translations (the M15 design, F-19). By its
    source it carries each command out at once, in order
    (`hw/riscv/riscv-iommu.c`). So a run can show an invalidation that
    is missing or too narrow, and cannot show an error of order or of
    completion.
12. **The security model binds the order already.** I7: "After a root
    switch, the target does not execute until the required translation
    invalidation completes and the new root is read back". Part 6:
    "Every dynamic grant management requests is checked by A7 before
    any mapping changes"; "Revocation is a manifest transition that
    removes a grant and triggers the translation invalidation of I7";
    and "a stale generation" is among what "fails closed". Part 6 also
    names what it does not define, "generations and their freshness"
    among it.
13. **Accepted sentences that a change after boot meets.** Section 12
    reads each.
    - *The security model's invariants and analyses.* I1: "Every
      private memory region has exactly one owning domain, and no
      other domain's root maps it". A6: "every flow, direct or
      transitive, is a declared channel". Revision 4's required
      containment: "A breached, confined hart does not read or write"
      "another VS domain's memory", or "a declared page beyond its own
      VS domain's rights". I22 (a) and (d), and I25 (facts 2 and 4).
      I23, which has every shared region listed with "its one writer,
      if any". I36 (a): "Within one boot, a unit's assignment, its
      registers' extents, its recorded reach, and its routes do not
      change".
    - *What it says of each hart's words.* I15 lists the words of a
      hart's state page that are private to it: "the words of its
      state page it alone writes and no other hart reads (`controls`,
      `state`, `entered`)". I16: "after the barrier the shared words
      are of two kinds", immutable published data and ring state;
      the walked map and leaves are among the published data.
    - *What it says of the console and of the log.* Revision 2's I17:
      console input is copied "only into a range inside the domain's
      own window". Revision 3's I19: "after the close no record is
      appended and no register is extended".
    - *What it says of MVP 1.0's static design.* Revision 1's R1.2:
      "each hart writes `hgatp` once, fences, and reads it back before
      its domain runs". Part 1's `root` class: "one G-stage root per
      domain, each in a monitor-owned pool".
    - *The M11 plan.* F15: "After its first guest entry, a VS-domain
      hart's HS-mode code writes nothing but its own block and its VS
      domain's window". F16: "After it has started the VS-domain
      harts, the control hart needs no window, no G-stage pool, and no
      declared page". D-5: "the two VS-domain harts share only the
      declared pages that the policy gives both of their VS domains".
    - *MVP 1.0's plans.* D14 ("no global control lock, dynamic mapping
      protocol, or fine-grained locking"). The scope: the control hart
      "binds it to one domain, one root, and one VMID before the boot
      barrier", and "no `hgatp` write after the boot barrier". The M0
      text: "After the barrier no hart is started or stopped, no root
      is written, and no frame changes owner". The M0 plan: "after the
      barrier no hart writes `hgatp`, which the image checker enforces
      as a single-writer rule, and the tail checks it at every
      resume". The non-goals: "the global control lock and dynamic
      mapping protocol", and "revocation other than terminating a
      domain, delegation envelopes, and generations".
    - *The claim and its ledger.* The limit: "nothing is claimed about
      migration, overcommit, or dynamic multicore operation". C-03:
      "roots share only declared channels". C-05: "no hart writes
      hgatp again".
    - *Stage 1.* Its statement that no published object is written
      after the barrier.
14. **The proof targets that are named.** The implementation plan's,
    for its Stage 2, are five: "Single-hart functional correctness and
    isolation first."; "Refinement from the serialized multicore
    implementation to an atomic control-operation model."; "Per-core
    state separation."; "Lock invariant, bounded critical sections,
    and absence of untrusted blocking while locked."; "Correct
    invalidation ordering before authority or memory reuse."
15. **The formal side today.** Model 0.2 has a switch between two
    G-stage roots on one hart, with a translation cache, a fence, and
    two obligations about them (`switch_freshness`,
    `pre_fence_target_entry_denied`). Stage 1's lineage table marks
    both as inapplicable to the MVP, which makes no switch. Stage 1
    models no table, no VMID, no translation cache, and no fence: the
    "roots are one word per domain, written by prepare"
    (`model/proof/Concrete.v`). The architecture's memory model, which
    the litmus tests use, is stated for ordinary loads and stores; its
    interaction with page-table walks and with a fence of translations
    "is not (yet) formalized".
16. **What others do**, as background. No proof was found, in what was
    read, of a change of translation on several harts for RISC-V. The
    four published proofs that were read (section 2), all for another
    architecture, withdraw, invalidate, and only then use again, and
    they add a mapping only where none is. Linux's KVM for RISC-V
    leaves the fence to each virtual CPU, which makes it before it
    next enters its guest. seL4's RISC-V configuration for several
    harts, which its proofs do not cover, asks the firmware to fence
    every other hart.
17. **Model 0.3 may be static.** A plan for it, M17's, was proposed on
    the same day as this one; its own status says whether it is
    accepted. As proposed, that model is of the configuration that is
    sealed at boot, and leaves a mapping that changes to this step.
    Nothing in this plan depends on it (Q10).
18. **What the monitor itself reads of a VS domain's mappings.**
    Beside the hart's own translations, the monitor uses a walked
    copy: each VS domain's window, as one range, and at most three
    page leaves (`mvp/src/mvp-gstage.h`, `mvp/src/mvp-layout.h`). The
    denial decision reads that copy, and so does the console path,
    which translates a guest's buffer by it and then copies by host
    address (`mvp/src/mvp-sbi.c`). The decision refuses a fault inside
    the window, and a refused fault ends the VS domain. A fault from
    VU mode on an address outside the window that no leaf maps, or a
    store from VU mode to a page whose leaf lacks the right, is a
    denial, which the guest takes as an access fault. The decision's
    unit and both headers are among the proofs' pinned inputs.
19. **Room, the entry budget, and the seal.** A G-stage root "is 16
    KiB and must be aligned to a 16-KiB boundary". Each VS domain's
    pool is 32 KiB: its root, one level-1 page, one level-0 page, and
    two spare pages, which `io-service`'s owner already uses. So a
    second root for a VS domain needs a larger pool or another extent.
    `mvp/src/mvp-layout.h` is one of the proofs' pinned inputs, and
    the source from which the accepted `model/proof/ConcreteLayout.v`
    is generated; the M15 design left both as they were, by a header
    of its scenario's own. An extent costs a PMP entry on each hart
    that reaches it. Of a hart's sixteen entries, ten are left for a
    profile under Smepmp (the M11 plan, F13), and `io-service`'s owner
    needs nine. The ported mechanism that seals the configuration
    holds two G-stage roots, one for each VS domain
    (`mvp/tools/port.py`).

## 4. Requirements

The design meets each of these, or says which it cannot meet and why,
as a stop (section 11). In them:

- a **state** is one complete set of G-stage mappings for the VS
  domains;
- the **union configuration** gives each VS domain every mapping, and
  every right, that some declared state gives it;
- a **change** takes the system from one state to another;
- a VS domain whose mappings a change alters is **changed** by it, and
  its hart is a **changed hart**.

The requirements:

- **M16-R1, one at a time.** At most one change is in progress in the
  system. The control hart alone starts a change, orders its steps,
  and counts it as done. No word that two harts write decides the
  order.
- **M16-R2, declared and checked first.** Every state that can come
  into force, and every change, is fixed before boot. The union
  configuration passes the analyses that a static configuration passes
  today, and each state gives each VS domain no more than the union
  does (Q7, Q8). A scenario whose list names another state, or a
  change that those checks refuse, fails validation before any hart
  starts (I6). At Q5's default nothing can ask for a change while the
  system runs.
- **M16-R3, withdraw, invalidate, record, and only then give.** No
  frame that a change withdraws from a VS domain, and no right to it,
  is given to anyone, or put to another use, before every hart and
  every enforcing element that may hold a translation of it has
  discarded what it holds, and the control hart has each such hart's
  own record of that (M16-R6).
- **M16-R4, I7 for every change.** On a changed hart, no guest
  instruction executes from the first write that alters its VS
  domain's mappings there, a write of `hgatp` or a store to a table,
  until that hart's invalidation is complete and, where `hgatp` was
  written, read back. That holds for a giving as for a withdrawal: a
  hart may have cached that an address had no mapping.
- **M16-R5, the fence set is named and closed.** The design names
  every hart and every element that can hold a translation of a VS
  domain's memory, and the monitor's own copies of a VS domain's
  mappings (fact 18). It shows the list complete from the structure of
  the code, by rules that the image checker applies. The copy that the
  monitor uses changes with the state, at a point that M16-R4 orders.
- **M16-R6, what a hart's record is.** What the control hart takes as
  a hart's record is written by the changed hart, after its fence, in
  a place that this hart alone writes. It names the change, so that a
  record of another change, or one that is replayed, is refused.
  Against code in VS or VU mode, it shows that the fence ran. Against
  HS-mode code on a breached hart it shows nothing: such a hart may
  "falsify what it reports" (Revision 4), and M16-R8 says what bounds
  it.
- **M16-R7, every wait has a bound, and every failure a result.** No
  step waits on anything that code in VS or VU mode controls. For each
  step the design says what a failure, or a bound that passes, leaves:
  the earlier state in force everywhere, or the VS domain stopped, or
  the run failed. In none of them is a withdrawn frame, or a right to
  it, given to another VS domain or put to another use. The design
  treats one failure by name: a changed hart's record shares its ring
  with its guest's console lines, and a guest that fills the ring
  makes its own hart fail (fact 6).
- **M16-R8, against whom.** The design states what a completed change
  holds against each of two attackers, apart.
  - Against code in VS or VU mode: after a change is complete, a guest
    reaches what the state in force gives its VS domain, and no more.
  - Against Revision 4's attacker, HS-mode code on a confined hart:
    what that hart's profile allows. The profile is built for the
    union configuration, and is the same before a change and after it.
    The design says in so many words that a withdrawal does not bind
    that attacker, and that no change alters what it reaches.
- **M16-R9, the boundary stands.** No physical access profile changes
  within a boot (I25). M-mode takes no range, no profile, and no hart
  from HS-mode code (M11-R1; S3-D's stop (n)). No call is added to a
  confined hart's list (M11-R2). Every hart that the monitor uses is
  confined, as in M11's candidate.
- **M16-R10, static ownership stands.** Each VS domain keeps its hart
  and its VMID for the boot. No hart is started or stopped after the
  boot barrier. The protocol's safety does not rest on VMID tagging.
- **M16-R11, no walker writes a table.** The accessed and dirty bits
  are preset in every table of every state, as M11's F4 has it. That
  hardware does not update them is a premise on the firmware's
  configuration (`menvcfg`'s ADUE bit), which the design names.
- **M16-R12, the device side.** The design writes down the enforcing
  element's part of the order, as specification for the plan that
  first needs it: which commands, in which order with the stores to
  the tables, what shows that they were carried out, and what shows
  that no request under the earlier state is still on its way. It
  takes up the negative cases that R5.8 lists for a change of a unit's
  owner, the first of them "the earlier owner still reaches the unit's
  registers after the change, through a mapping or a translation that
  was not withdrawn". M16 builds none of it (Q6).
- **M16-R13, the proof targets.** Each of the implementation plan's
  five targets (section 3, fact 14) is stated for this protocol in a
  form that can be proved or checked, with where it is established, in
  the ledger's vocabulary: proof about the abstract model, host unit
  test, adversarial test, semantic checker, emulation, or left open,
  by name. The word "refinement" is used only as M8's relational
  target allows. Each ordering premise beyond L1 to L5 is named, with
  what discharges it, or with the statement that nothing does.
- **M16-R14, the evidence is named for what it is.** For each
  property that a test is to show, the design gives the test's
  control, the same image with the step left out, and whether that
  control fails under the emulator. Where it cannot fail (fact 10),
  the property rests on a rule of the image checker, which is a
  semantic checker, and on proof about the abstract model, and the
  result says that no run shows it.
- **M16-R15, the accepted proofs stay true where they are asserted.**
  No accepted model file is edited by hand (rule 12). For an image
  with the protocol, the design says which of stage 1's statements are
  asserted of it, names each word that is written after the barrier
  with its one writer, and says what stage 1 is not asserted of.
- **M16-R16, the triggers.** The design evaluates the capability
  trigger and the runtime-check trigger for its protocol, as Part 5
  left them for the dynamic case.
- **M16-R17, the other images.** Every image that the gates build
  today stays as it is, byte for byte, unless the design enumerates
  the change.
- **M16-R18, words.** Each result is named by its class, in the
  ledger's vocabulary; a term outside it enters only by the result's
  sign-off. Nothing is said of a real translation cache, of the board,
  or of a device whose reach changes.

## 5. What the design decides

Within this plan's bounds, `planning/mvp-m16-design.md` decides, each
with its reason:

| # | Decision |
| --- | --- |
| 1 | What a change may alter (Q17), and the unit of a change: among other things, whether one change may alter two VS domains' mappings |
| 2 | How the state in force changes, among the candidates below (Q4) |
| 3 | The states: how the scenario declares them; the union configuration, and which of A1 to A8 analyse it and each state before boot; what is sealed through the ported mechanism and what beside it; and what the sealed configuration's identity then covers |
| 4 | What names a change (Part 6's "generation", for mappings), where it is recorded, and who writes each word (M16-R6); and the word that says which state is in force on a hart |
| 5 | The request and the record: their forms, their path, and the bound in ticks (M16-R7) |
| 6 | The fence: the instruction, its operands, its site, and the image checker's rule for it; the rule for a store to a table, if the candidate makes one; whether Svinval is used |
| 7 | The fence set, with the monitor's own copies, and why it is complete (M16-R5): whether any hart but a changed hart ever holds a translation of a VS domain's memory |
| 8 | Each failure's result (M16-R7) |
| 9 | What it means to give a frame again, and what is done to its contents first |
| 10 | The scenario: its VS domains, its declared pages, its list of changes, and the time at which each starts (Q5) |
| 11 | The tests: each negative case with its attack, its witness outside the monitor, its control, and whether the control fails under the emulator (M16-R14) |
| 12 | The device side's specification (M16-R12) |
| 13 | The security model: each accepted sentence of fact 13, kept as written, read, or named as untrue of M16's scenario alone (rule 2); and what Revision 6 adds (Q9) |
| 14 | The proof: the protocol's model, its premises, the five targets, and the tools (M16-R13); what it takes from Model 0.2's switch, and from Model 0.3 if that has landed |
| 15 | The triggers (M16-R16) |
| 16 | The monitor's changes, each file and symbol; the new model modules and the gate's extension; and any generated file that follows its source (rule 12): all for S3-C's stop (e). The points of re-proof, with the records that are derived again there, for stop (i) |
| 17 | The gates, the soft limits for each kind of code, and the build's work packages |
| 18 | The words: the claim's sentences for the result, the ledger's rows, and the limit |
| 19 | CHERI, in one paragraph (D12), and the CHERI variant (Q13) |
| 20 | What is left to step (5), each by name; among it the device side, which the restart of a unit's owner needs built |

**The candidates for row 2**, with what each would need. The design
chooses; this plan does not.

| Candidate | What is written after the barrier | What it needs, and what it costs |
| --- | --- | --- |
| (a) G-stage roots built before the barrier, one for each declared state; a changed hart writes `hgatp`, fences, and reads back | `hgatp`, on a changed hart; and a word of that hart's own that says which state is in force. No table | **Room** (fact 19): a root for each further state, with the table pages that differ. Either a larger pool, which changes the layout, the proofs' pins, and the generated layout constants; or an extent of the scenario's own, which costs a PMP entry on the changed hart. **Code:** for this scenario, the image checker's rules for `hgatp` and for the install's one call, and the resume tail's comparison of `hgatp` with a published value. **Sentences untrue of this scenario's images** (fact 13): R1.2's; the MVP plan's scope, M0 text, and method row; the M0 plan's two; C-05's; and I15's list, by one word. I22 (d) and I25 stay as written. **Under the emulator:** no control that leaves out a changed hart's fence can fail (fact 10); a control of the order between two harts can |
| (b) A changed hart edits its own tables | Its own G-stage pool | A profile that allows that write, against I22 (d); F15; stage 1's statement on published objects. The hart stays out of its guest from its first store to its fence (M16-R4). Under the emulator a stale translation lasts at most until that hart's next trap |
| (c) The control hart edits a VS domain's tables | That pool, from the control hart | I22 (d); D-5's "None" for the control hart's access to a pool; F16. A breached control hart could then change a VS domain's mappings, inside that hart's profile. The changed hart must be out of its guest from the first store to its own fence, so the change waits on that hart |
| (d) An element below HS mode edits a table, or installs another profile | The firmware's own memory, or PMP | New M-mode code under the M11 plan's D-2, and a call for it, against M16-R9. If a profile is chosen while the system runs: I24, I25, and S3-D's stop (n) |

## 6. Method and rules

1. **Under emulation.** M16 issues no command to the board, and runs
   nothing there. An image that is built for the board changes only
   where the design enumerates it (M16-R17).
2. **The security model binds in full.** Every clause of Parts 1 to 7
   and of Revisions 1 to 5 binds as written, and none is read away. An
   invariant's requirement that the design cannot keep is a stop. A
   sentence that describes what MVP 1.0's images do, and that M16's
   scenario makes untrue of its own images alone, is named with its
   words for the design's sign-off, as the M15 design named its own;
   Revision 6 then says what holds in its place. Fact 13 has those
   that are known now.
3. **The boundary is not moved** (M16-R9).
4. **Static ownership** (M16-R10).
5. **The characterization is scratch.** After this plan's acceptance,
   and before the design: under emulation only, in files that no
   repository of the project's tracks. A scratch clone's local
   commits, never pushed, are such files, as the M15 design read the
   same words. Each run that a fact rests on is made twice. Its
   prototypes may try a candidate that the build could take only after
   a further decision, and may hold M-mode code for that, as the M15
   plan's could. Nothing of it is evidence for a claim. The build is
   written afresh from the design, and takes no M-mode code from a
   prototype.
6. **The characterization measures what the emulator shows.** For each
   property that the design means to test, it runs the control, and
   records whether the control fails (M16-R14).
7. **Facts before the design.** The design lists each fact that it
   rests on, with its source: a file and a symbol at a commit, a
   specification's section, the emulator's source, or a run of the
   characterization.
8. **One executor.** Every write of `hgatp`, every fence, and every
   store to a table that the protocol makes after the barrier goes
   through the monitor's one executor of privileged effects, at sites
   that the image checker admits by name and by role. No executor
   function stores to memory today (the ledger's C-41 lists what they
   do), and the image checker cannot tell a store's target from its
   instruction: a candidate that stores to a table needs a rule that
   the design states (section 5, row 6).
9. **No vocabulary.** No call is added to a guest's interface, and no
   event that a guest causes starts a change (Q5).
10. **No element's state changes.** No command is given to an
    enforcing element after its unit's handoff, beyond what M15's
    accepted design gives. No frame in a unit's recorded reach is the
    subject of a change (Q6).
11. **The proofs' records.** M16's build changes files under
    `mvp/src`. The target digests bind the two units that M8's proofs
    cite, every header that each includes, the compile's flags, and
    the pins. The litmus record binds the monitor's sources, the
    scenarios, four tools, the MVP's tool lock, the guest, and the
    pinned port. The design names the points at which those records
    are derived again, at signed commits, and at which `verify` and
    the model's gate run again (S3-C.4's re-proof rule). Its sign-off
    is the responsible human's direction to derive them there. The two
    units stay byte for byte, unless the design enumerates a change.
12. **The accepted model files are not edited by hand.** The
    protocol's model is new modules beside them, with an extension of
    the gate that the design enumerates. One generated file may follow
    its source: if the design changes `mvp/src/mvp-layout.h`,
    `model/proof/ConcreteLayout.v` is generated again, and the design
    enumerates that for its sign-off, as the M11 plan did for its own
    layout.
13. **Who writes what.** The design is written by the session that
    plans M16. Code, tests, and proofs are written by AI tools that
    can be named, and every line is read before it lands. An M-mode
    addition, of which the default has none, is written under the M11
    plan's D-2, by a tool that can be named, afresh from the design.
    The disclosure (`mvp/docs/ai-assistance.md`) says who made what.
14. **Order.** The characterization and the writing of the design may
    run beside M15's remaining work: they touch no file of M15's, and
    no heavy job of theirs runs beside M15's gates. The design is
    presented after M15's result is accepted. The build begins after
    the design's sign-off (Q12). If the responsible human's answer to
    the M15 plan's Q15 puts a device path on the board before step
    (4), the design waits with it.
15. **Review.** An independent, read-only, automated review reads the
    design, the revision, and the result before each is presented
    (Q11).
16. **Agreement and emulation are not proof.** Each is reported as
    what it is, with its count of cases.
17. **Nothing is sent**, and the results that are held under the M13
    plan's rule 10 are not used.
18. **The tool locks stay.** A need for another version of a pinned
    tool, or for a tool, an option, or a model that the pinned builds
    lack, is a stop.
19. **A whole check where `mvp/` changes.** Each commit of M16-2 that
    changes a file under `mvp/` is checked by one whole
    `./mvp/mvp check`: the disclosure's, and Revision 6's, which
    changes the claim ledger by one pin (section 12). The build's
    commits are checked as the design says.

## 7. Where the work lives

On the public development line: this plan, the revision, the design,
and the build, on a working branch `m16`, each range signed off and
pushed by the responsible human. The characterization's files, the
drafts, and the reviews are scratch that no repository of the
project's tracks. The internal records hold each decision, with the
commit IDs and the instruction.

## 8. Work packages

| WP | Delivers | Exit |
| --- | --- | --- |
| M16-1 | This plan | The plan accepted |
| M16-2 | **The characterization, the revision, and the design.** The characterization, under rules 5 and 6. Then three commits, in this order: the disclosure's section, which covers this plan too; security model v1 Revision 6, with the claim ledger's pin of the security model's file (Q9); and `planning/mvp-m16-design.md`, with the facts, section 5's twenty decisions, the requirements, each met or named, and the build's work packages | The revision and the design accepted, by the sign-off of their commits. The design's commit follows the revision's, so that it is not accepted without it. The design's sign-off authorizes M16-3 and M16-4, as the design lists them |
| M16-3 | **The build.** The protocol in the monitor, for one scenario; its tools and tests; the protocol's model and its proofs | Each package's exit, as the design states it. A checkpoint report goes to the responsible human after each; none needs a decision |
| M16-4 | **The words and the gates.** The claim's sentences and the ledger's rows; the guide's and the README's lines; the disclosure; the glossary's and the roadmap's lines; the evidence record, `planning/mvp-m16-evidence.md`, with its entries in the planning index and the navigation; the gates from a clean checkout at one exact commit | The gates pass. M16's result is accepted, by the sign-off of its range |

**The gates** are those of the M15 design (its 7.3): the MVP's tool
lock; `./mvp/mvp check`; `evaluate`; the U-Boot rehearsal;
`kernel-repro`; `./be model-check`; the model's evaluator; `verify`,
with every suite; the CHERI check; and the board's build gate, which
runs nothing on the board. The design confirms the list, or names what
it adds.

## 9. What may be said, and when

- **Before the result, nothing.** The claim's text does not change.
- **At the result,** in the words that the design fixes and that the
  result's sign-off decides: that in one scenario, under emulation,
  the monitor changes the G-stage mappings in force for a VS domain
  while the system runs, among states that were declared and sealed,
  one change at a time; that in the tested cases a guest reached
  nothing that had been withdrawn once the change was complete, and
  nothing was given before each changed hart's record of its fence had
  been taken; and that the protocol's order is proved about an
  abstract model, under premises that are named.
- **With it, the limit:** that the emulator empties its translation
  cache where a real hart need not (fact 10), so that no run shows a
  fence to be needed or to be enough; that a change does not bind
  HS-mode code on a breached hart, whose reach is its hart's profile,
  built for the union of the declared states; that the measurement log
  names the configuration, and never the state in force (I19); that
  the device side is specified and not built; and that nothing ran on
  the board.
- **Never:** that a mapping is revoked against Revision 4's attacker;
  that a frame is taken from one VS domain and given to another
  against that attacker; that anything is shown of VMID tagging, of a
  real translation cache, or of a device whose reach changes; or
  "refinement", of the monitor's code.

## 10. Soft limits

A soft limit is a point for re-evaluation, and never a cut to the
work. Only the responsible human re-sets one.

| Lane | Limit |
| --- | --- |
| The design | 1,500 lines |
| Revision 6, added to the security model | 900 lines |
| Each kind of code, test, tool, and proof text | Set by the design, and confirmed by its sign-off |

The two limits follow what the like texts took: the M15 design came to
about 1,470 lines, Revision 4 to about 580, and Revision 5 to about
1,060.

## 11. Stop conditions

Each returns M16 to the responsible human.

1. An accepted sentence would have to be edited, or an invariant's
   requirement could not be kept (rule 2). An additive revision beyond
   Q9's bounds is such a case.
2. A physical access profile would have to change within a boot;
   M-mode would have to take a range, a profile, or a hart from
   HS-mode code; a call would have to be added to a confined hart's
   list; or a hart that the monitor uses would be left unconfined
   (M16-R9).
3. A hart started or stopped after the boot barrier, a VS domain on
   another hart, or a VMID that changes or that another VS domain uses
   (M16-R10).
4. A unit's reach or route would have to change, or an enforcing
   element be directed after its unit's handoff beyond what M15's
   accepted design gives (rule 10).
5. A union configuration that today's analyses refuse: among such
   cases, a frame that two VS domains may write, and a frame that two
   VS domains map and that is not a declared page (Q7, Q8).
6. A call added to a guest's interface, or a change that an event of a
   guest's starts (Q5).
7. A trigger fires (M16-R16).
8. A state that the analyses refuse; or a change for which M16-R3 or
   M16-R4 can be established neither by proof about the abstract model
   nor by a rule of the image checker. The case is recorded.
9. A requirement of section 4 for which the design can name no class
   of evidence at all.
10. An accepted model file, or a statement of stage 1, would have to
    change, beyond a generated file that the design enumerates (rule
    12); or a proof needs an axiom, or cannot be closed.
11. A run of `verify` at a point of re-proof gives a verdict that
    differs from the record before it.
12. Anything committed under `mvp/`, `model/`, `bringup/`, or the
    firmware's directory before the design's sign-off, but the
    disclosure's section and, with Revision 6, the claim ledger's pin
    and its note.
13. A change to the claim's text before the result, or a claim that
    section 9 does not allow.
14. A soft limit.
15. A tool lock would have to change, or the pinned builds lack what
    is needed (rule 18).
16. A defect found in accepted code or in an accepted proof. It is
    recorded with a failing case in scratch, and the responsible human
    routes the fix.
17. Any step on the board, or any use of the held results.
18. In the first build: a change to a page inside a VS domain's
    window, or to the denial decision or its pinned inputs (Q17).

## 12. Accepted rules: two decided by name, and the others read

**Accepting this plan decides two things by name, and no more.**

- **For the characterization alone:** the MVP plan's stop condition 4
  returns to the responsible human "A scenario that fires the
  capability trigger or the runtime-check trigger, or that needs
  dynamic management beyond M2's management calls." The
  characterization's prototypes may change a VS domain's mappings
  after the boot barrier, in scratch, under emulation (rule 5).
  Nothing that is committed may, until the design's sign-off decides
  the same for M16's scenario.
- **Security model v1 Revision 6, on mappings that change among
  declared states, is admitted, by name, to the exception of the MVP
  plan's stop condition 1,** as the [M14 plan](mvp-m14-plan.md)'s
  acceptance admitted Revision 5. It is additive, it is bounded as Q9
  says, it is proposed at its own exact commit, and its content is
  accepted only by the sign-off of that commit. Its status record
  names this plan as what admits it. One change rides with it, for the
  responsible human's decision with that commit, as with Revisions 4
  and 5: the claim ledger's pin of the security model's file, and that
  pin's note. The ledger's check compares the pin, so the revision's
  commit has to refresh it. The row's claim, methods, and non-claim do
  not change.

The other rules are read, and the text of none is changed. The
responsible human's sign-off of this plan accepts these readings.

| Rule | M16's reading |
| --- | --- |
| S3-C.2: MVP 2.0's steps are "In this order, each step a precondition of the next" | M16 is step (4). Its build waits for M15's result (rule 14). The M15 plan's Q15, whether a device path on the board comes before step (4), is the responsible human's at M15's result; this plan does not answer it, and the design waits if the answer puts such a path first |
| S3-C.2: step (4)'s "proof targets in 2.0's formalization", where "Formalize" means "the project snapshot's stage 2 for the proof-bearing subset's decision functions and stage 3's cut-point contracts for the trap vector and the resume tail" | M16-R13 states the protocol's targets and where each is established. It plans no contract proof of a decision function and no cut-point contract; the design says which of the protocol's functions would be candidates for either, and decides nothing for them |
| S3-C.2, step (7): attestation over M9's log; and I19 | No change is measured, and the log does not say which state is in force: section 9's limit says so. If the design has the log record anything new of the declared states, S3-C's stop (c) applies to it |
| The implementation plan, Stage 2: "Shared mutable state is limited to lifecycle, capability, grant/revoke, policy-generation, ownership-transfer, and global invalidation operations." | M16 adds shared state for invalidation alone: the request and each hart's record, each word with one writer (M16-R1, M16-R15) |
| The same: "One global control lock establishes a total order for those rare operations." | The control hart's one path is that order (M16-R1), as D14 has it: "one bounded serialized control path, which is the control hart". No lock word is shared between harts |
| The same: "No lock is held across guest execution or an untrusted-domain call."; "Critical sections are bounded and do not wait on host-controlled resources." | M16-R7. While a change is in progress the other VS domains run; the change waits on monitor code at a hart's tick, never on a guest |
| The same: "Cross-core TLB/IOMMU invalidation and interrupt-routing updates occur through the serialized protocol." | The hart side is built. The element's side is specified (M16-R12). No interrupt route changes in M16: a unit's routes "do not change" (I36 (a)) |
| The same, its five proof targets | M16-R13. The first, "Single-hart functional correctness and isolation first.", is read as an order: the single-hart results that are accepted come before, and M16 adds none |
| The implementation plan's milestone 4: "Deliver the serialized multicore model, its refinement to atomic control operations, K3 hardware validation, and RISC-V common conformance tests."; its gate, "re-establish the selected isolation properties for serialized multicore operation and identify which interfaces are truly portable" | M16 takes the protocol and its proof targets, under emulation. The validation on hardware, the conformance tests, and the gate's question of portable interfaces are not M16's, and nothing here plans them. Migration and overcommit, which that milestone also names, are not taken up |
| The MVP plan's D14, its scope, its M0 text, its method row, and its non-goals; the M0 plan's sentences on the barrier and on `hgatp` | Each is of MVP 1.0, and stays true of every image but M16's scenario's. The design names each for its sign-off (rule 2) |
| The MVP plan's D15, as the M11 plan changed it | Records that are read at each hart's tick. No interrupt between harts |
| The MVP plan's stop condition 1 | This plan's commit changes no accepted text. It admits Revision 6, as above, and nothing else. M16's later commits change maintained pages and the claim ledger's pins, each for the responsible human's decision with its commit, as in M14 and M15 |
| The MVP plan's stop condition 3 | It stands whole for M16 at the defaults. The M15 design decided its parts on a device "for M15 alone"; Q6's alternative would need them decided again |
| The MVP plan's stop condition 4 | Decided above for the characterization. Its first half is M16-R16's, and a trigger that fires is stop 7 |
| The MVP plan's stop condition 6, on checking machinery | The design sets a soft limit for each kind of code, the tests and the tools among them |
| S3-C's stop (d), a change to the claim's text | None before the result. The result's sentences, the limit's sentence on dynamic operation, and C-05's words are decided by the result's sign-off |
| S3-C's stop (e), the monitor's source and the accepted model files and gates | Not lifted by this plan. The design enumerates the monitor's changes, the new model modules, the gate's extension, and any generated file that follows its source (rule 12); its sign-off lifts the stop for those and for no others |
| S3-C's stop (i), and S3-C.4's re-proof rule | Rule 11 |
| S3-D's stops (m), (n), and (o) | Rules 13, 3, and 17 |
| The security model, Part 6: the vocabulary that it does not define belongs "to S3 and to the first protected-domain milestone" | M16 defines what its protocol needs and no more: a state, what names a change and makes it fresh, and a hart's record of a change. The form of a management request, and the delegation envelope, stay step (5)'s |
| I7; Revision 1's R1.2, on the one switch that each hart makes | I7 applies to each change (M16-R4). R1.2's sentence describes MVP 1.0's images, and is named under rule 2 if the design has a hart write `hgatp` again |
| I22 (a), I23, I24, I25, and Revision 4's required containment | Kept as written, with one reading that this sign-off accepts: for a scenario with declared states, "the sealed configuration's mappings" are the union configuration's (Q7). The design shows each, sentence by sentence |
| I1; A6; the M11 plan's D-5, on what two VS-domain harts share; the ledger's C-03 | Kept as written, of the union configuration: a private frame has one VS domain in every state, and a frame that two VS domains ever map is a declared page with one writer (Q8) |
| I15's list of a hart's private words, and I16's "two kinds" | If the design adds a word that says which state is in force on a hart, or a shared word of another kind, it names it for its sign-off, and Revision 6 says which invariant covers it: one writer in each phase, as I16 intends |
| I17, and what the monitor reads of a VS domain's mappings (fact 18) | M16-R5. At Q17's default no window changes, so I17's range is the same in every state |
| I36 (a), and R5.8: "A design in which an owner changes its device's reach while it runs is not U4" | Kept. M16 builds no such design (Q6). R5.8 says of the dynamic operations on a unit: "They are step (5)'s"; M16-R12 specifies the order that they will need |
| The M11 plan's F15 and F16 | Under candidate (a) each stays true, unless a hart is to clear a declared page before it is given (section 5, row 9). The design names each that its choices make untrue |
| Stage 1's statement that no published object is written after the barrier | M16-R15 |
| Part 1's `root` class, whose instances today are "one G-stage root per domain" | A description of today's instances. Revision 6 adds what a scenario with declared states has |
| The M15 plan, on D14: "a device path whose mappings change needs it, and M15's do not change" | M16 builds the protocol. It builds no device path whose mappings change |
| The MVP plan's D8, the SBI implementation version | No change to a guest's interface at the default (Q5). If the design adds one, the version increases |
| The MVP plan's D12, CHERI | Section 5, row 19. M16 uses no CHERI mechanism |
| The board policy (S3-A.1, S3-E), and the M13 plan's rule 10 | Not touched: M16 has no step on the board, and uses nothing that is held |

## 13. Questions and defaults

| ID | Question | Default | Alternative |
| --- | --- | --- | --- |
| Q1 | Names | M16, and M16-1 to M16-4. "M16" is also a row's label in the hostile-monitor tables of M11, which name no milestone | The responsible human's |
| Q2 | Where | Under emulation | None is offered for the board: a run there needs a plan of its own under the board policy, after M16's result (Q15) |
| Q3 | How M16 is put to the responsible human | Three points of decision: this plan; the revision and the design, as commits in section 8's order that are signed together or in that order; the result | The revision first, by itself, as Revision 5 came before M15's plan |
| Q4 | How the state in force changes | Chosen by the design, among section 5's candidates. The characterization tries first the one that writes no G-stage table after the barrier: candidate (a), with the costs that its row names | The responsible human names one |
| Q5 | What starts a change | A list that the scenario declares and that is sealed. Each change starts at a time that the scenario declares, counted in the control hart's own ticks. No call is added to a guest's interface, and no event that a guest causes starts a change | An event that a guest causes, or one management call that asks for a change. Either begins step (5)'s vocabulary, and needs stop condition 4 and, for a call, D8 decided at the design |
| Q6 | The device side | Specified, and not built. A unit's reach and routes stay fixed (I36 (a)), and nothing directs an element after its unit's handoff | Built in M16. That needs a revision of I36 (a); stop condition 3's parts on a device decided again; and a decision on what may direct an element after every hart is confined (I32), which is likely to be M-mode code |
| Q7 | What a state may hold | The states are declared in the scenario. Their union is analysed before boot as a static configuration is today, and sealed. Each state gives each VS domain no more than the union does, and each hart's profile is built for the union, at the cost in PMP entries of a static configuration with the union's pages (fact 19). So I22 (a) holds as written when "the sealed configuration's mappings" is read as the union's | A state that is made while the system runs, inside a delegation envelope, which Part 6 leaves undefined |
| Q8 | A frame that two VS domains hold in different states | In the union it is a declared page of the policy's that both VS domains map, with at most one VS domain that may write it, so that I1, I23, and A6 hold of the union as written. HS-mode code on either hart then reaches it for the whole boot, with the union's rights; only the guests are bound by the state in force | A private frame that passes from one VS domain to another, or a frame that two VS domains may write. With profiles fixed, the first leaves the frame in the earlier hart's reach, against Revision 4's required containment; either needs I23 revised, or a profile that changes, which needs I25 and stop (n) revised |
| Q9 | The security model | An additive Revision 6, at its own exact commit before the design's. It may add: the terms of a mapping that changes among declared states; the invariants of such a change, each with what would show it; what a change holds against each of the two attackers; the readings of accepted clauses that a scenario with declared states needs, each named; the rows of the trusted computing base; the triggers' result; and the rows of Part 7's inventory. It edits no accepted sentence, and changes nothing of Revision 5's invariants for a unit. Its soft limit is 900 lines | No revision: the design holds the definitions, and this plan's acceptance admits nothing to stop condition 1's exception |
| Q10 | The protocol's model | New modules beside stage 1 and Model 0.2, with its premises named. It does not wait for Model 0.3 | Built on Model 0.3, after that model's result |
| Q11 | Review | An independent, read-only, automated review of the design, of the revision, and of the result, with its findings and their disposition in the internal records | None |
| Q12 | When | Rule 14: the characterization and the design beside M15's remaining work; the design presented after M15's result; the build after the design's sign-off | Nothing of M16 before M15's result |
| Q13 | The CHERI variant | The protocol is off for it, and its check stays a gate | Built for it too, under a plan of the CHERI platform line |
| Q14 | The soft limits | Section 10's | The responsible human's |
| Q15 | The board, afterwards | Not planned here. M16's result names what a run on the board would add: the behaviour of real translation caches, and VMID tagging | A plan for the board beside M16 |
| Q16 | How this plan's decision is recorded | As its status says | A second commit that sets a decision record here |
| Q17 | What the first build changes | A VS domain's declared pages alone, which lie outside its window. The window, the proved denial decision, and that decision's pinned inputs stay as they are (fact 18) | Pages inside a window too. A guest's fault there ends its VS domain today, so the denial decision or its inputs change: a point of re-proof, which the design then names |

## What acceptance would authorize

- **M16-2, and no more:** the characterization, under emulation, in
  scratch (rules 5 and 6); and the writing of the disclosure's
  section, of Revision 6, and of the design, as proposals at their own
  exact commits on the public line, in that order.

It would not authorize:

- any committed code, tool, test, proof, or image; any change under
  `mvp/` but the disclosure's section and, with Revision 6, the claim
  ledger's pin and its note; any change under `model/`, `bringup/`, or
  the firmware's directory. The build and the words, M16-3 and M16-4,
  are authorized by the sign-off of the design;
- a change to an accepted text, or a claim. Revision 6's content is
  accepted only by the sign-off of its own commit;
- any step on the board, or any use of the held results;
- anything sent to another project;
- a push: each commit on the public line stays the responsible human's
  to sign off and push.

## Review record

An independent, read-only, automated review read this plan's draft
before it was presented. Its findings and their disposition are in the
project's internal records.

## Status record

```text
mvp_m16_plan=accepted-if-its-proposing-commit-is-on-the-public-main-with-the-responsible-human's-sign-off;otherwise-proposed
mvp_m16=MVP-2.0-step-4;the-serialized-mapping-and-invalidation-protocol;under-emulation
mvp_m16_decisions=three-in-order;this-plan;Revision-6-and-the-design;the-result
mvp_m16_work_packages=M16-1-the-plan;M16-2-the-characterization-the-revision-and-the-design;M16-3-the-build;M16-4-the-words-and-the-gates
mvp_m16_authorizes=M16-2-only;M16-3-and-M16-4-by-the-sign-off-of-the-design
mvp_m16_requirements=M16-R1-to-M16-R18
mvp_m16_design_decisions=20
mvp_m16_plan_rules=19
mvp_m16_plan_stops=18
mvp_m16_questions=Q1-to-Q17-at-their-defaults
mvp_m16_plan_decides=stop-condition-4-for-the-characterization-alone;Revision-6-admitted-by-name-to-stop-condition-1's-exception-with-the-claim-ledger's-pin
mvp_m16_plan_reads=33-rows-of-section-12;the-text-of-none-changed
mvp_m16_states=declared-and-sealed;their-union-analysed-as-a-static-configuration;profiles-built-for-the-union
mvp_m16_first_build=declared-pages-alone;no-window-changes
mvp_m16_boundary=kept;no-profile-changes-within-a-boot;no-M-mode-code-at-the-default
mvp_m16_device_side=specified;not-built-at-the-default
mvp_m16_results=proof-about-the-abstract-model;emulation-with-adversarial-tests;the-image-checker's-rules;nothing-of-a-real-translation-cache
mvp_m16_claim=none-before-the-result
mvp_m16_board=nothing
mvp_m16_sent=nothing
```
