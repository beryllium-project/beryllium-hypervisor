<!-- SPDX-License-Identifier: GPL-3.0-only -->
<!-- Copyright (C) 2026 James Morris <jmorris@namei.org> -->

# MVP 2.0 milestone M18 plan: restart, notifications, and a management vocabulary

This plan bounds milestone M18. It is step (5) of MVP 2.0 in the
[MVP plan](mvp-plan.md) (S3-C.2): "dynamic management (milestone 3's
dynamic part: restart, notifications, a management vocabulary), after
H08 and H09 are evaluated for it".

It is the next plan in S3-C.2's order, as the
[M16 design](mvp-m16-design.md)'s D-Q5 leaves it: "Step (5)'s plan is
the next of S3-C.2's order". The working name M18 follows M16, which is
step (4), and M17, which is Model 0.3; this plan proposes it, and the
responsible human's sign-off fixes it. "M18" is also a row's label in
the hostile-monitor tables of M11, which name no milestone. M18 runs
under emulation. It plans nothing on the board, and sends nothing to
anyone.

## Status

**Proposed by the commit that adds this page**, on the public
development line, where each commit is prepared unsigned and the
responsible human signs it off and pushes it. If that commit is on the
public `main` with the responsible human's `Signed-off-by`, this plan
is accepted as written, with Q1 to Q18 at their defaults, with the three
decisions that section 12 names, and with its readings. Any other
answer needs a revised commit before the sign-off. The signed commit
differs from the one reviewed only by that line and its committer
date; if it must be rebased first, the internal record says so. The
project's internal records keep both commit IDs and the instruction.

The commit that adds this page changes the text of no accepted
document, and no file under `model/` or `mvp/`.

## 1. What M18 is

- **Words.** A **boot** lasts from a reset of the machine to its end,
  which the monitor reports as passed or failed; a **test attempt** is
  one boot of one image, judged by the test harness. Where a source
  quoted here says the run, it means the boot. A VS domain's **run**
  lasts from an entry from its start state to its stop, a pause
  included. The two **triggers** are the runtime-check trigger (the
  synthesis's H08) and the capability trigger (H09).
- **The gap.** A VS domain runs once in a boot. Its hart enters it
  once: "After this step no hart is started or stopped, no root is
  written, and no frame changes owner" (the [M0 plan](mvp-m0-plan.md)),
  and the control hart "never migrates, overcommits, or restarts a
  domain" (the MVP plan's scope). A guest's reboot request ends the
  boot (section 3, F12). A paused VS domain never resumes: "resuming
  would be `enter`, a third grant" (the [M2 plan](mvp-m2-plan.md)'s
  Q4; F4, F32). The management vocabulary is M2's two verbs, `pause`
  and `terminate`, and both policy checkers refuse, under A7, any
  other `domain` permission that a VS domain's type holds, since no
  request vocabulary exists (F33). In M2's management protocol and its
  shared pages, no VS domain notifies another: they poll, and there is
  "no notification" (F3); a device's interrupts (M15) and each guest's
  own timer are another matter. The
  [security model](security-model-v1.md) leaves the form of a
  management request, the delegation envelope, generations and their
  freshness, and the audit record of each request undefined (Part 6);
  finds both triggers undecidable for the dynamic case until that
  vocabulary exists (Part 5); and Revisions 5 and 6 leave "Restart,
  notifications, and a management vocabulary" to this step, with both
  triggers evaluated again by the plan that builds them (F5, F6).
- **What M18 makes.**
  1. **A named use case, U6, static management**, as Revision 5 named
     U4 and Revision 6 named U5. Every right to ask for an action on a
     VS domain, every binding of a notification, and every VS domain's
     restart attribute and start state are records of the sealed
     configuration, fixed before boot; hart 0 decides every action from
     them alone. Both triggers are evaluated for U6.
  2. **The vocabulary for U6**, defined in full: the request forms
     (`pause` and `terminate`, kept; `resume`; `restart`; `notify`),
     each answer, each audit record, the freshness of a request, and
     the delegation envelope, which in U6 is strict and empty. A
     request is made fresh by a **run number** for each VS domain: one
     instance of Part 6's generations, apart from the boot's
     publication generation and from M16's change numbers.
  3. **Security model v1 Revision 7**, additive, at its own exact
     commit: U6, the triggers' answers, the invariants of a restart, a
     resume, and a notification, and the accepted sentences that M18's
     images make untrue of themselves alone, each named.
  4. **A first build, under emulation.** In one device-free scenario, a
     VS domain restarted on its own hart, with its kernel Image and
     device tree as measured at launch placed again from a pristine
     copy; resumed after a pause; and notified by another. With the
     vocabulary, its tests (negative cases with witnesses outside the
     monitor, and controls), and a model of the new transitions beside
     the accepted models. What the tested runs under emulation show
     holds of honest HS code (section 9).
- **What M18 is not**, each by name. U3 proper, the security model's
  dynamic management case, stays open.
  - Creating a VS domain, assigning a region, creating a channel, or
    revoking a grant while the system runs; a delegation envelope that
    is not empty; relabeling; a policy update.
  - A hart started, stopped, or suspended after the boot barrier; a
    physical access profile changed within a boot (I25; S3-D's stop
    (n)); M-mode code, or any change of the firmware or its call lists.
  - The restart or the resume of a VS domain that owns an assignment
    unit (I36 (b), (c)); a change of a unit's owner; a unit taken back;
    hot-plug (R5.8's items). The first scenario is device-free. The
    [M15 plan](mvp-m15-plan.md)'s Q8, "A restart of the I/O service VS
    domain", which it calls "step (5)'s, with both triggers evaluated
    for it", is deferred, not answered: its two triggers and the
    restart's order are still owed, with the device side (the M16
    design's 4.12 and 4.20), in a plan of its own.
  - A change of mappings that a request chooses (the
    [M16 plan](mvp-m16-plan.md)'s Q5 alternative); a restart in a
    scenario that declares M16's changes.
  - A measured restart: I19 and I20, the measurement log's
    invariants, stand (Q9). The restart of a VS domain that holds a
    secret page.
  - The board.
- **Three decisions for the responsible human, in order:** this plan;
  Revision 7 and a design, which are text, written after a
  characterization in scratch; and the result. Only the plan's
  acceptance is asked now.

## 2. Inputs

| Input | What M18 takes from it |
| --- | --- |
| The [MVP plan](mvp-plan.md) | S3-C.2's order and its step (5), and its "Formalize"; its scope, its non-goals, D8, D12, D14, D15, Q4, and Q11; stop conditions 1 to 7; S3-C's stops (d), (e), and (i), with S3-C.4's re-proof rule; S3-D's M11-R1 and M11-R2, and its stops (m), (n), and (o) |
| The [implementation plan](implementation-plan.md) | Milestone 3, whose dynamic part is this step; milestone 5's restartable service; milestone 6, the policy substrate that a trigger would call for |
| The [synthesis](he-to-be-synthesis.md) | H08 and H09, the two triggers; H10, policy lookup and dynamic update; H17, a defined entry state for every subject; H22, pure decision functions and one executor; H59, the policy as the specification |
| The [security model](security-model-v1.md) | Parts 1 to 7; Revision 1's R1.2; Revision 3's I19 and I20; Revision 4's I21 to I28 and R4.3; Revision 5's I36 and R5.8; Revision 6's I39 to I45 and its Part 5 for U5 |
| [Model 0.1](architecture-model-0.1.md) with M01-A, [Model 0.2](architecture-model-0.2.md), [Model 0.3](architecture-model-0.3.md), and stage 1 | The triggers' words; the operations after the seal; the statements that a restart or a resume contradicts (F32) |
| The [M2 plan](mvp-m2-plan.md) and its [result](mvp-m2-result-review-summary.md) | The management extension; Q4, Q8, Q14, and Q15 |
| The [M11](mvp-m11-plan.md), [M14](mvp-m14-plan.md), [M15](mvp-m15-plan.md), and [M16](mvp-m16-plan.md) plans, and the [M15](mvp-m15-design.md) and [M16](mvp-m16-design.md) designs | M11's D-5 to D-8, F15, and M11-R2; M14's Revision 5; M15's unit stop, its Q8, and its design's lift of D15; M16's protocol, its design's 4.12, 4.19, 4.20, 6.3, 7.2 to 7.4, and D-Q5, and its plan's form |
| The log profile (`mvp/docs/log-profile.md`), the claim (`mvp/docs/claim.md`), and its ledger | Version 1 of the log; the claim's limit; the rows C-05, C-07, C-58, and C-59 |
| The RISC-V privileged architecture (version 20250508), the SBI specification (v3.0), the AIA (1.0, at commit `f24dd483`), and the supervisor-domain specification (v0.9) | A hart's reset and the VS-level state; Smstateen; HSM, SRST, SSE, and the experimental extensions' space; injection into a guest interrupt file and through `hvip`; the supervisor-domain specification's virtual interrupt |
| The pinned emulator's source (QEMU v10.2.2) | What its resets write, `hvip`'s writable bits, its translation fences, and its load reservation |
| Other systems, as background that decides nothing | seL4 17.0.0 and its proofs at `e99044f5`; Hafnium v2.16.0; Linux v7.3's KVM for RISC-V and pKVM; Xen 4.22.1's documentation and public headers; the CoVE specification v0.7. The FF-A specification was not read: its site needs an account |
| The tree at this plan's commit | `mvp/` (the monitor, the firmware's configuration, the tools, the scenarios) and `model/` |

## 3. What is known at the start

Read from the tree at this plan's commit, from the specifications, and
from the other systems' sources at their pins; nothing was built or run
for this plan. As in the M16 plan, **the boot barrier** is "the end of
the control hart's boot work, the hart starts included".

**(a) What the accepted texts say.**

- **F1. One run in a boot.** The MVP plan's control hart "never
  migrates, overcommits, or restarts a domain"; its stop condition 3
  returns "a hart started or stopped after the boot barrier"; and by
  its Q11 a terminated VS domain's hart "parks in HS, in `wfi`, for the
  rest of the run".
- **F2. Dynamic management is this step's.** The MVP plan leaves it
  out of MVP 1.0 (its non-goals), and its stop condition 4 returns a
  scenario "that needs dynamic management beyond M2's management
  calls". The implementation plan's milestone 3 keeps "the dynamic
  management vocabulary, notifications, and lifecycle"; its milestone 5
  has "one restartable service".
- **F3. No notification between VS domains.** The MVP plan, of M2's
  pages: "there is no notification". Its Q4 has M2's pages "polled; no
  notification", since a notification "needs interrupt injection (stop
  condition 3)", and its D15 has "AIA IMSIC deferred"; the M2 plan's Q8
  keeps the pages so. The security model's Part 1 has the class
  `notification`, with "none; named for the first protected-domain
  milestone".
- **F4. A paused VS domain does not resume.** The M2 plan's Q4:
  "resuming would be `enter`, a third grant". Revision 1's `pause` and
  `terminate` "save the paused domain's exit into its own hart's saved
  frame and never restore it", and the ledger's C-07 has the non-claim
  "a paused domain does not resume".
- **F5. The vocabulary is undefined.** Part 6 leaves undefined "the
  form of a management request (create domain, assign region, create
  channel, revoke), the delegation envelope's representation,
  generations and their freshness, and the audit record of each
  request"; "a strict profile has an empty envelope", and "a stale
  generation" fails closed. Part 5 finds both triggers "undecidable
  without a later input" for U3, "the dynamic management case".
- **F6. Revisions 5 and 6 leave it here.** R5.8: for a restart, "the
  plan that builds it evaluates both triggers", and "who may ask for a
  restart" is step (5)'s. Revision 6: "Restart, notifications, and a
  management vocabulary are step (5)'s."; and a hart whose VS domain no
  longer runs "may still hold translations, and a later entry would use
  them". I36 (c) has "A restart of an owner with its unit kept, where a
  plan builds one"; the M16 design's 4.20 leaves "the restart of a VS
  domain".
- **F7. The boundary.** I25: "Within one boot, nothing gives a
  confined hart its boot access back, or any other profile". M11-R2:
  "Suspend, stop, and start paths that would reprogram PMP are closed".
  The M11 plan's D-8: "A confined hart can start, stop, or suspend no
  hart, itself included"; its D-6: "The only way to a new boot access
  is a system reset". S3-D's stop (n) returns a design "in which M-mode
  takes a physical range, a profile, or a hart from HS-mode code after
  activation".
- **F8. The breached control hart.** By Revision 4's R4.3, "A breached
  control hart may also:" "pause or terminate a VS domain".

**(b) What the monitor does today.**

- **F9. The management extension** (`mvp/src/mvp.h`): EID
  `0x08004245`, "an EID in the SBI 2.0 experimental range"; function 0
  pauses and function 1 terminates the VS domain that `a0` names, any
  other is `SBI_ERR_NOT_SUPPORTED` (`sbi_mgmt`, `mvp/src/mvp-sbi.c`),
  and a grant's permissions are those two bits. An image with it
  reports SBI implementation version 6, and 5 without it, under the
  provisional, unregistered implementation ID `0x4245`.
- **F10. Hart 0 decides; the target's hart acts.**
  `be_mvp_mgmt_decide` (`mvp/src/mvp-sbi.c`) is a pure function of the
  sealed grants, the requester, the function, the target, and its
  state: `SBI_ERR_DENIED` without a grant; `SBI_ERR_INVALID_STATE` for
  a target that is not running (but a terminate of a paused one), and
  so for "a second request to a domain with one pending" (the M2 plan's
  Q14). A granted request is a record "in the target's inbound ring for
  its next tick" (`deliver`, `mvp/src/mvp-runtime.c`); its answer waits
  for the target's own record; and "A pause or a terminate takes up to
  four hops" (the M11 plan's D-7).
- **F11. A VS domain's phase is one-way** (`enum be_mvp_phase`):
  running, stopped, failed, paused, or terminated; a paused hart has
  parked, and "only a TERMINATE moves it on".
- **F12. A guest's shutdown and reboot** (`sbi_srst`): "A reboot
  request (panic=-1 included) ends the run."; a shutdown with no reason
  stops the caller alone ("Only the calling domain stops; the run goes
  on."); a shutdown for a failure fails the boot.
- **F13. Before the barrier** (`mvp/src/mvp-runtime.c`), hart 0 clears
  each VS domain's window, places its declared pages, copies its kernel
  and device tree from the staged boot image and compares the copy
  (`place_payload`), measures them as placed (`measure_log`), and then
  starts the harts. The claim's limit: "a record does not show the
  bytes unchanged after the point of measurement".
- **F14. A VS-domain hart's one entry** (`mvp/src/mvp-hartmain.c`):
  the entry reset (F25, F26); its controls and VS-level registers set
  by the arm helper; its G-stage root installed once by the accepted
  install (the write, an `hfence.gvma`, a readback); every control read
  back. The resume tail writes no VS-level CSR, no `hgatp`, and no
  fence, and nothing injects through `hvip`; of `hstateen0`, `hvictl`,
  `hvien`, and the `hviprio` registers, only `hstateen0` is accessed,
  by io-service's route and resume tail (`mvp/src/mvp-trap.S`).
- **F15. M16's protocol** (its design, accepted on 2026-12-04; its
  build's first range, accepted on 2026-12-06): in `remap`'s images
  alone, a changed hart writes `hgatp` after the barrier with a root
  from its own read-only table, fences, reads back, and records, as the
  control hart orders; "A step whose record is not taken within 32 of
  the control hart's ticks fails the run". No G-stage table is written
  after the barrier, no guest can ask for a change, and "Stage 1 is not
  asserted of `remap`'s images." (its 6.3).
- **F16. The unit's stop** (io-service; the M15 design's 4.9): at its
  owner's pause, termination, shutdown, or failure, the owner's hart
  stops the unit before it reports its owner stopped; "A stop that
  fails fails the run."
- **F17. The firmware** (`mvp/firmware/config`): "Families kept: Base
  (always built), HSM, DBCN, SRST and IPI.", with the boundary's own
  extension (`CONFIG_SBI_ECALL_DCOMMIT`); SUSP, SSE, and MPXY are left
  out. As the M11 plan sets out the profiles (its D-6 and D-8), a
  confined VS-domain hart's call list is empty, and its OpenSBI domain
  allows no system reset.

**(c) Who can write what after a hart's activation**, in the ordinary
device-free memory shape (F18):

| What | Written after activation by | Where |
| --- | --- | --- |
| The staged boot image, and any other copy that a loader left | No hart: no physical access profile holds it | The M11 plan's D-5; I22 (e) |
| The monitor's code and constants, the sealed configuration, the G-stage tables, the log page and its registers | No hart | I22 (d) |
| A VS domain's window | Its own hart: "Read, write, and execute" | D-5 |
| A VS domain's declared pages | Its own hart, with the rights that the sealed configuration's mappings give its VS domain; the control hart's profile allows none of them | D-5; I22 (a) |
| A hart's physical access profile | Nothing, within a boot | I25 |
| A hart's boot access | A reset alone: the partition descriptor's lifecycle record sets `reentry` to `reset-only` for each hart that the monitor uses | `mvp/tools/gen-partition.py` |

- **F19.** The M11 plan's F15, from a static analysis of the built
  images: "After its first guest entry, a VS-domain hart's HS-mode code
  writes nothing but its own block and its VS domain's window". By the
  placement and the descriptor (D-5; F18), no copy of a VS domain's
  kernel and device tree is readable by its hart after its activation
  and written by none: the staged image is in no profile, and the
  window is the guest's.

**(d) The architecture.**

- **F20. No reset of the VS level alone.** The privileged architecture
  (version 20250508, "Reset") resets a whole hart, after which, but for
  the fields that it names, "All other hart state is UNSPECIFIED."; its
  hypervisor chapter defines no reset. When V=0, the VS CSRs "do not
  ordinarily affect the behavior of the machine other than being
  readable and writable by CSR instructions". `senvcfg`, `scounteren`,
  and `scontext` have no VS-level copy: "Hypervisor software is
  expected to manually swap the contents of these registers as
  needed." Trap handlers should clear a load reservation, if required,
  by a dummy `sc` before an `sret` ("Trap-Return Instructions").
- **F21. Smstateen.** Of the `sstateen` CSRs that a guest may use:
  "When it starts a new guest OS, it must ensure the writable bits of
  those `sstateen` CSRs are initialized to zeros".
- **F22. The firmware interface** (SBI v3.0). HSM's `hart_stop` is to
  "stop executing the calling hart in supervisor-mode"; SRST's `system`
  "refers to the world-view of supervisor software"; SSE, which the
  firmware leaves out (F17), is to "inject software events from an SBI
  implementation to supervisor software"; "The SBI specification
  doesn't define any rules for the EID management for experimental SBI
  extensions."; and an unsupported function "must return the error
  code `SBI_ERR_NOT_SUPPORTED`".
- **F23. Interrupts at the VS level** (the AIA 1.0). Where a guest
  interrupt file is assigned to the virtual hart, a hypervisor injects
  an emulated external interrupt into the file that `hstatus`.VGEIN
  selects by setting a bit of its interrupt-pending array, through
  `vsiselect` and `vsireg` (its 6.1). `hvip`'s bits 2, 6, and 10 are
  the VS software, timer, and external interrupts. For interrupts 13
  to 63, a bit of `vsip` is an alias of `sip`'s where `hideleg`
  delegates it, else of `hvip`'s where `hvien` enables it, and is
  otherwise read-only zero (its 6.3.2). The supervisor-domain
  specification (v0.9) has M-mode firmware, its RDSM, assert a virtual
  interrupt (its chapter 7).

**(e) The emulator** (QEMU v10.2.2).

- **F24.** Its IMSIC and APLIC models have no reset handler
  (`hw/intc/`); its CPU reset handler under TCG writes neither `hgatp`
  nor `vsatp` (`target/riscv/cpu.c`); `hvip`'s writable bits are
  VSSIP, VSTIP, VSEIP, and bits 13 to 63 (`target/riscv/csr.c`). Its
  translation cache is emptied whole by every translation fence that
  executes (`sfence.vma`, `hfence.vvma`, `hfence.gvma`) and at every
  passage between a guest and HS mode, and a hart's load reservation is
  cleared at every trap and every return from one
  (`target/riscv/op_helper.c`, `cpu_helper.c`). Nothing here says what
  a hardware reset leaves.

**(f) The entry reset.**

- **F25.** It is the accepted R3 function `be_r3_arch_reset_state`
  (`arch/riscv/be/privileged.S`), which the entry calls through the
  executor. It writes 30 CSRs: `satp`, `sstatus`, `stvec`, `sscratch`,
  `sepc`, `scause`, `stval`, `sie`, `senvcfg`, `scounteren`, `hstatus`,
  `hedeleg`, `hideleg`, `hie`, `hvip`, `hcounteren`, `htimedelta`,
  `henvcfg`, `hgeie`, `htval`, `hgatp` (with an `hfence.gvma`),
  `vsstatus`, `vsie`, `vstvec`, `vsscratch`, `vsepc`, `vscause`,
  `vstval`, `vsip`, and `vsatp`.
- **F26.** It does not write `vstimecmp` (the arm helper disarms it),
  `hstateen0`, `sstateen0`, `htinst`, `scontext`, `hvien`, `hvictl`,
  `hviprio1`, `hviprio2`, or a guest interrupt file. No
  store-conditional is on the entry or trap paths. `sstatus`'s FS and
  VS fields are checked Off at the entry and at each resume
  (`be_mvp_controls_valid`; the resume tail), so no guest uses the FP or
  vector registers today.

**(g) Other systems**, as background that decides nothing.

| # | Fact | Where |
| --- | --- | --- |
| F27 | **A restart makes the same guest again from a fixed description.** Hafnium v2.16.0 re-initializes a partition from its manifest, which is not parsed again, in the same memory; Xen 4.22.1's `restart` destroys a guest and at once creates a new one with the same configuration | Hafnium's `src/load.c`; Xen's `docs/man/xl.cfg.5.pod.in` |
| F28 | **Who may ask.** In Hafnium a partition's own abort starts the action that its manifest fixes, a restart among them. In seL4's proofs at `e99044f5`, a thread's suspend or resume is authorized only where the thread has the caller's own label | Hafnium's `src/api.c` and `inc/hf/ffa_partition_manifest.h`; seL4's `proof/access-control/Tcb_AC.thy` |
| F29 | **Notifications are bits.** seL4 17.0.0's notification is one word, which a signal ORs with the badge of the sender's capability; a badged capability's badge cannot be changed. A Xen event channel stores one bit. A Hafnium endpoint has bitmaps of 64 notification IDs, or up to 384, sized in its manifest, and the receiver binds each sender that may signal it | seL4's manual, its chapter on notifications; Xen's `xen/include/public/event_channel.h`; Hafnium's SPM documentation and `src/ffa/spmc/notifications.c` |
| F30 | **Stale translations.** Linux v7.3's KVM for RISC-V tags each virtual machine's VMID with a version. When the VMIDs run out it raises the version and fences every hart's G-stage translations, and a virtual machine whose VMID is of an earlier version takes a new one before its virtual CPUs next enter it. The CoVE specification v0.7 has its security manager fence a hart for a guest whose TLB version on that hart is behind, before the guest enters | Linux's `arch/riscv/kvm/vmid.c`; the CoVE specification v0.7, its software lifecycle chapter |
| F31 | **Dynamic management under a mandatory policy.** With FLASK, Xen checks at run time, against a mandatory access-control policy, what one of its guests may do to another and to the hypervisor, the operations of its privileged management guests among them: the shape that the runtime-check trigger names | Xen's `docs/misc/xsm-flask.txt` |

**(h) The models.**

- **F32. No earlier model has U6's restart, notification, or extended
  management vocabulary.** No module under `model/proof/`, where the
  files below lie, names a restart or a notification; M3's hart binding
  and stage 1 have M2's two verbs alone (`Binding.v`; `Concrete.v`,
  `mgmt_decide`). Model 0.2's `operation` is "the complete post-seal
  operation vocabulary": an access, a switch, a fence, and an entry
  (`Transition.v`); M3's hart binding resumes no VS domain
  (`Binding.v`); M16's model has declared states and changes alone
  (`MappingModel.v`). A restart or a resume contradicts stage 1's P6,
  `parked_never_resumes` ("no exit and no entry again";
  `ConcreteClaims.v`; the ledger's C-58), Model 0.3's
  `refused_entry_fails` (an entry where the hart "has entered already";
  `Model03Machine.v`), and Revision 1's "never restore it" (F4).
- **F33. A7 is read two ways.** Both policy checkers refuse, under A7,
  any `domain` permission other than `pause` and `terminate` that a VS
  domain's type holds, since no request vocabulary exists
  (`mvp/tools/policy-check.py`; `model/src/policy.c`). The seal of
  `Policy.v` leaves A7 out: "A7 is not a condition"
  (`model/proof/Policy.v`, `seal_with_policy`).
- **F34. The decision lies in Leaf A's unit.** `be_mvp_mgmt_decide`,
  which stage 1 reads (`model/proof/Concrete.v`, `mgmt_decide`), is in
  `mvp/src/mvp-sbi.c`, Leaf A's unit in the proofs' target digests
  (`mvp/verify/target-digests.txt`); a change to that unit, or to a
  header that it includes, is S3-C's stop (i) unless the proofs run
  again first.

## 4. Requirements

The design meets each of these, or says which it cannot meet and why,
as a stop (section 11). A **run** is as section 1 has it. In them:

- a **restart** ends a run and begins the next on the same hart;
- the **start state** is what the sealed configuration fixes for the
  first instruction of every run;
- a **resume** continues a paused run from its saved frame;
- a **notification** is a set of bits from a sender to a receiver.

The requirements:

- **M18-R1, static authority (U6).** Every right to ask for an action
  on a VS domain, every notification binding, every restart attribute
  and start state is a record of the sealed configuration, covered by
  its identity, and checked by the analyses before sealing. Each
  management function has its own sealed grant and its own allowed
  target phases; one requested action is never read as another because
  the target's state changed. In M18's scenario a termination ends the
  target's run, and a later restart needs its own grant; a scenario
  without a restart grant keeps M2's meaning. Nothing while the system
  runs creates, delegates, attenuates, transfers, or revokes a right. A
  configuration that names anything else fails validation before any
  hart starts.
- **M18-R2, hart 0 decides.** Hart 0 alone decides every action, a VS
  domain's own reboot request included, by a pure decision function
  over the sealed configuration and the VS domains' tracked states
  (H22); the target's own hart carries it out. No word that a guest
  writes decides an outcome beyond naming the request.
- **M18-R3, the hart and its profile are kept.** A restart and a
  resume take place on the VS domain's own hart, which stays confined,
  keeps its physical access profile, and is not stopped, started, or
  suspended (I25; M11-R2; stop condition 3's first part kept, read in
  section 12): it handles them in HS-mode, then enters VS-mode again.
  No firmware call, call list, or M-mode code changes.
- **M18-R4, a restart starts clean.** Before a restarted VS domain's
  first instruction, everything of its earlier runs that its hart can
  reach and that the start state does not keep is cleared or set to
  the start state's value: its window, its saved frame, its requests
  and notifications in flight, and its hart's VS-level state. For that
  state the design gives a matrix for each selected CPU row, firmware,
  and guest profile: each class is reachable and cleared (with its
  readback), retained on purpose, absent, or inaccessible to the guest
  throughout the run. It covers at least what the entry reset writes
  today, `vstimecmp`, `hstateen0` and `sstateen0`, the AIA's VS-level
  state and any guest interrupt file with the optional AIA and
  Smstateen gating, the FP and vector state, `htinst`, `scontext`, and
  the reservation set, which QEMU clears by itself (F24): for that the
  design gives a static check or a limit. The witness is the state
  before the first new guest instruction. A reachable class that
  HS-mode cannot clear is a stop, not a firmware change. The re-entry
  is a confined path with its cut point just before that instruction,
  which the image checker binds to the linked code, admitting no
  return to the boot path or to `confine`. The G-stage root is the one
  sealed for the VS domain, installed by the accepted install (fence,
  read back), with the fences that its VMID needs (H12, on roots that
  share a VMID; I7, no entry before the fence completes and the root
  is read back).
- **M18-R5, the measured bytes.** The ranges placed again at a restart
  are those that hart 0 measures at the VS domain's launch: the kernel
  Image, to its file's length, and the device tree, as placed
  (`measure_log()`). They come from a pristine copy that hart 0 fills,
  and compares with the bytes it measured, before any VS-domain hart
  starts. The copy is monitor data under I22 (b), which Revision 7
  names among what the control hart publishes (I16): read-only in the
  restarting hart's profile, in no other profile and no G-stage
  mapping, with no writable alias, overlapping neither the staging nor
  a secret (I22 (e)), and needing no later profile change. So the bytes
  that a restart places are, byte for byte, those measured at launch.
  An outside witness reads the restored ranges at the new entry, before
  the guest changes them, and checks them against the build's and the
  launch's inputs; canaries count only as sampled residues. A test that
  corrupts the copy says when the corruption is seeded, or names a
  distinct control; it does not assume that a confined hart can write
  it.
- **M18-R6, runs told apart.** Each VS domain's run number starts at 1
  at boot and rises by one at each restart; hart 0 keeps it, and
  advances it at its decision, before the new entry; every answer,
  record, and audit line about a VS domain carries it. A request, an
  answer, or a pending notification that names an earlier run of
  either party is a stale generation and fails closed (Part 6, item
  6): it is refused, never retagged. Nothing queued before a restart
  lands after it (Revision 5's evidence row for I36). No counter wraps
  (Q16).
- **M18-R7, the peers.** What a restart and a resume do to the VS
  domain's declared pages and channels, to its peers' view of them, and
  to records in its peers' rings, is defined; a peer may be told of a
  restart only by a notification that the sealed configuration binds.
  The sealed first-entry frame and the published generation stay
  immutable; a new shared word is named with its writer and its order,
  or the work stays in today's one-writer records. A retention that a
  peer can see goes into the limit (section 9).
- **M18-R8, notifications.** A notification carries at most one word
  of bits from a sender to a receiver that the sealed configuration
  binds; repeated ones coalesce; hart 0 checks the binding; the
  receiver's own hart delivers it; no hart's profile holds another
  hart's guest interrupt file for it. Delivery to a paused, stopped,
  terminated, or restarting VS domain is defined. If it is
  guest-visible as an interrupt, it is one interrupt that the design
  names, and stop condition 3's last part is decided by name for it at
  the design's sign-off; the design then gives one usable route on the
  machine rows of the scenario's plain images: the source, its checked
  arming, its pending and enable rules across a restart, the refusal of
  every other source, and the exact exception to the resume tail's
  checks and the image check (today the tail compares `hideleg` with
  the timer's bit alone, and fails on a non-zero masked `hvip`). A
  guest interrupt file needs D15 named too; M15's lift for `io-service`
  is not carried over. The polled word stays the fallback where a route
  would need another hart's file or a change outside the admitted
  boundary.
- **M18-R9, bounded and fail-closed.** Every wait is bounded, and no
  step waits on anything that code in VS or VU mode controls (I44); a
  failed restart leaves the VS domain stopped, or fails the boot; no VS
  domain runs from a partly cleared or partly placed state.
- **M18-R10, the log stands.** I19 and I20 stand: a restart, a resume,
  and a notification add no record to the log, and no register is
  extended (Q9); a re-placement is not another measurement. What the
  claim may say of a restarted VS domain's image rests on M18-R5.
- **M18-R11, the vocabulary's interface.** The new calls are functions
  of the existing management extension (EID `0x08004245`) unless the
  design shows a reason; the SBI implementation version moves (D8); an
  unknown function is `SBI_ERR_NOT_SUPPORTED`; every request gets an
  answer and one audit line; the guest's interface is documented. The
  SRST reboot of a VS domain whose configuration declares a restart
  becomes a request for its own restart (SRST's `system` is the
  caller's world-view, F22), and ends the boot as today otherwise. A
  self-reboot that succeeds does not return to the old run; a refusal
  returns while the caller can still run; a failure reason keeps
  today's terminal path, on a restartable caller too (Q6).
- **M18-R12, the triggers.** Revision 7 evaluates both triggers for U6
  on the design's vocabulary, as Revisions 5 and 6 did for U4 and U5,
  in the same table form; each answer states what would make it fire. A
  firing answer is a stop. Revision 7 says what is a restriction of the
  supported vocabulary and what establishes A7 for U6; the accepted
  seal and instances stay as they are. The design gives the analyses
  and negative cases that show each sealed U6 action and notification
  has exactly its intended right, with no extension of authority, none
  through the envelope.
- **M18-R13, the attackers.** Revision 7 states what Revision 4's
  attackers can do with the new vocabulary: HS-mode code on a
  VS-domain hart after its activation (it can fake its own restart, and
  gains no reach); HS-mode code on the control hart (R4.3: today it may
  pause or terminate a VS domain; with M18 it may also resume, restart,
  and notify, and set any sender's bits); each stays within its
  profile. It names and resolves Part 1's required containment, "no
  flow exists between domains except declared channels in their
  declared direction", and R4.3's sentence "What it sends reaches
  another VS domain only as that VS domain's console input, under its
  grant, or through a further breach". The design says who can cause
  each delivery, and which bits and effects each attacker can cause;
  whether the receiver checks a sealed sender, bit, and target, or
  delivery and origin are untrusted once the control hart is breached;
  that a bit that a restart raises is a named, authorized effect, not a
  guest's request; and that the honest path and the containment tests
  use independent witnesses. Nothing is promised of state on a hart
  that can fake its own restart.
- **M18-R14, every other image unchanged.** The images of every
  accepted scenario compile the tokens that they did, unless the design
  enumerates a change; stage 1 and the proofs' records are asserted of
  them as before. M18's own images are named; stage 1 is not asserted of
  them (as M16 did for `remap`); the new transitions get a model of
  their own.
- **M18-R15, the model.** The new transitions are modelled in new
  modules beside the accepted ones, none edited (S3-C's stop (e)), with
  new abstract obligations: an entry after each named lifecycle event,
  authority immutable, request safety kept, and first-entry freshness
  for each run, with the changed antecedents explicit. Model 0.2's,
  Model 0.3's, and stage 1's theorems and evidence stay as they are
  (section 12), and are kept for every other image. A gate of their own
  checks them, or an additive integration with the accepted gate that
  the design enumerates under stop (e), keeping the no-axiom and
  correspondence boundaries; no accepted differential or proof takes a
  new instance by implication. The decision function's contract and the
  restarted hart's re-entry are named as candidates for stages 2 and 3.
  Before any affected code is integrated, the design gives an inventory
  of inputs and changes; a change to a bound input (a translation unit,
  its flags, its tool pins; Leaf A, Leaf B, their headers; the litmus
  inputs; stage 1's readings) is re-proved, by `verify` with every
  suite, before it is integrated, as M16's was, saying which build and
  guards, which earlier results still apply, and which records and
  ledger rows move. Scratch records stay apart from the records derived
  at the signed input commit and from the candidate's gates. A replay
  is not called a proof of new C.
- **M18-R16, the tests.** Each negative case with its attack, its
  witness outside the monitor, and its control, as M15's and M16's: at
  least a restart that leaves a byte of the run before (sampled canaries
  in the window, the VS-level state read through the oracle); a restart
  whose pristine copy is changed; a request without its grant, and a
  grant of each action alone; a request to an earlier run; a request
  queued before a restart; a notification from an unbound sender; a
  notification to a stopped or restarting VS domain; a resume of a
  terminated VS domain; a restart while a request is pending; each path
  of the self-reboot's table (section 5); and each attacker of M18-R13
  (hostile-monitor images).

## 5. What the design decides

Within this plan's bounds, `planning/mvp-m18-design.md` decides, each
with its reason:

| # | Decision |
| --- | --- |
| 1 | U6's exact bounds: the actions; who may ask for each (a VS domain with a sealed grant; a VS domain for its own reboot; nobody else); which VS domains may be restarted |
| 2 | The start state, and what a restart clears, sets, and keeps (M18-R4): the window, the image, the declared pages and channels, the hart's state matrix, the G-stage root and VMID, the run number; the confined re-entry path and its cut point, with the order from the copy to instruction fetch (`FENCE.I` after the Image is written), the VS-stage order (`HFENCE.VVMA`, scoped by the VMID) and the G-stage order (`HFENCE.GVMA`) and their scopes, the trusted stack and the entry frame, and the image checker's rules for them; and which of those orders a re-entry test shows, apart from what only reading, a semantic check, or a proof can show |
| 3 | The pristine copy (M18-R5): its place, and whether it lies outside the flat image; its bytes (the plain Image is 2,495,396 bytes; the flat image's limit is `0xa4000`) and alignment; who writes it and when; the comparison; each hart's PMP entries with it in each firmware mode (plain PMP; Smepmp, with its reserved entry), against the platform's count and the partition tool's limit of ten entries for a profile; the pinned layout inputs that change; and the image, partition, and boundary checkers' rules for it |
| 4 | The vocabulary: the functions, their arguments, the answers, the error codes, the SBI implementation version, the guest's interface (the management module's calls), and the audit line's forms; and the self-reboot's transition table (M18-R11) for each origin (a VS domain's own SRST, a peer's call), target phase, SRST type and reason, decision, and completion, with the audit line apart from the SBI return, and when a pending or failed restart holds back the boot's end or fails the boot |
| 5 | The policy notation: the permission that grants each new action (Q4); how a notification binding is written (Q8); how A3, A5, A7, and A8 read them; and which gate governs A7: the checkers refuse on it, and `Policy.v`'s seal leaves it out (F33); each stays as it is (M18-R12, M18-R15) |
| 6 | The decision function: its inputs and outputs; its place, an extension of `be_mvp_mgmt_decide` or a function beside it; and whether the change is guarded so that every other image is unchanged |
| 7 | Notifications: the path (a ring record, then the receiver's own hart), the receiver's view (a word, in which page), the doorbell (Q7), the guest's side, coalescing, and delivery when the receiver is not running; the route, if one is guest-visible (M18-R8); the order of the bits, the doorbell, and the clearing of a pending bit against a restart and a resume; what success means (queued, made pending, or consumed); how a full queue or a coalesced bit is judged without waiting on guest progress; and who can cause each delivery, with the bits and effects that each attacker can cause (M18-R13) |
| 8 | Freshness (M18-R6): where the run number lives and where it is carried; the point at which the old run stops taking work; how both the issue and the consumption of a request, an answer, and a notification check its identity and both parties' run numbers; and what becomes of the work outstanding at that point (refused or cancelled, with its answer or its audit line, before the new entry) |
| 9 | The peers (M18-R7), and whether a peer is told of a restart (Q10): each saved frame, ring word, notification word, and declared page, by its writer, its readers, and what it keeps across runs |
| 10 | Each failure's result (M18-R9) |
| 11 | The measurement and the claim (M18-R10; Q9) |
| 12 | The model (M18-R15): its modules and transitions, the new obligations and their gate, the candidates for stages 2 and 3, and litmus tests if a new ordering premise appears |
| 13 | The scenario (Q13) |
| 14 | The tests (M18-R16), and the outside witness at the re-entry (for example a test switch that stops the machine at the cut point, so that the oracle of the test harness reads it) |
| 15 | Revision 7's content, and each accepted sentence that M18's images make untrue of themselves alone, named |
| 16 | What is left, by name: section 1's list, kept or extended |
| 17 | The build's work packages, the inventory of inputs and changes before integration (M18-R15), the soft limits for each kind of code, the points of re-proof, and the gates |

## 6. Method and rules

1. **Under emulation.** M18 issues no command to the board, and runs
   nothing there.
2. **The security model binds in full.** Every clause of Parts 1 to 7
   and of Revisions 1 to 6 binds as written, and none is read away. An
   invariant's requirement that the design cannot keep is a stop. A
   sentence that M18's images make untrue of themselves alone is named,
   with its words, for the design's sign-off, and Revision 7 says what
   holds in its place.
3. **The boundary is not moved** (M18-R3).
4. **Static ownership.** One VS domain on one hart, as today.
5. **The characterization is scratch.** After this plan's acceptance,
   and before the design: under emulation only, in files that no
   repository of the project's tracks. Each boot that a fact rests on
   is made twice. Its prototypes may try candidates that the build could
   take only after a further decision. Nothing of it is evidence for a
   claim.
6. **The build is written afresh from the design.** Nothing of the
   characterization's prototypes is committed.
7. **U6 alone.** No request form, right, or object beyond section 1's.
8. **No accepted model file is edited.** The new transitions are new
   modules beside them.
9. **Every other image is unchanged** (M18-R14).
10. **Claims only at the result,** in the design's words (section 9).
11. **Nothing is sent**, and the results that are held under the M13
    plan's rule 10 are not used, as in the M15 and M16 plans.
12. **Order with M16.** Before M16's result is accepted, M18 does only
    bounded, uncommitted preparation (the characterization), after this
    plan's sign-off, as light work, and never beside a check of record.
    The revision and the design are presented after M16's result is
    accepted. M18-3's build waits for both M16's accepted result and
    the signed design.
13. **Words.** Quotations are character-exact. The terminology rule
    holds: VS domain, OpenSBI domain, G-stage root, physical access
    profile.
14. **Review.** One review round by an independent reviewer reads the
    revision, one the design, and one the result, before each is
    staged. Each finding is answered once.
15. **CHERI (D12).** The design aligns with CHERI's bounded role
    authority, and gives the reset or retention of architectural state
    by M18-R4's matrix. The restart and the notification stay off in
    the CHERI variant unless a plan says otherwise, and its check stays
    a gate (as the M16 design's 4.19). M18 uses no CHERI mechanism, and
    implies no clearing of capability registers and no CHERI execution
    evidence.

## 7. Where the work lives

On the public development line: this plan, the revision, the design,
and the build, on a working branch `m18`, each range signed off and
pushed by the responsible human. The characterization's files, the
drafts, and the reviews are scratch that no repository of the
project's tracks. The internal records hold each decision, with the
commit IDs and the instruction.

## 8. Work packages

| WP | Delivers | Exit |
| --- | --- | --- |
| M18-1 | This plan | The plan accepted |
| M18-2 | **The characterization, the revision, and the design.** The characterization, under rules 5 and 6. Then three commits, in this order: the disclosure's section, which covers this plan too; security model v1 Revision 7, with the claim ledger's pin of the security model's file; and `planning/mvp-m18-design.md`, with the facts, section 5's seventeen decisions, the requirements, each met or named, and the build's work packages | A whole `./mvp/mvp check` passes from a clean clone at each commit that changes `mvp/`: the disclosure's, and Revision 7's with the ledger's pin. The revision and the design accepted, by the sign-off of their commits. The design's commit follows the revision's, so that it is not accepted without it. Both are presented after M16's result is accepted. The design's sign-off authorizes M18-3 and M18-4, as the design lists them |
| M18-3 | **The build.** The vocabulary, the restart, the resume, and the notifications, in one scenario; its tools and tests; the model of the new transitions | Each package's exit, as the design states it. A checkpoint report goes to the responsible human after each; none needs a decision |
| M18-4 | **The words and the gates.** The claim's sentences and the ledger's rows; the guide's and the README's lines; the disclosure; the glossary's and the roadmap's lines; the evidence record, `planning/mvp-m18-evidence.md`; the gates from a clean checkout at one exact commit | The gates pass, and a whole `./mvp/mvp check` passes at the result's tree once the ledger names its evidence; the result's one review round is answered. M18's result is accepted, by the sign-off of its range |

**The gates** are the M16 plan's list: the MVP's tool lock;
`./mvp/mvp check`; `evaluate`; the U-Boot rehearsal; `kernel-repro`;
`./be model-check`; the model's evaluator; `verify`, with every suite;
the CHERI check; and the board's build gate, which runs nothing on the
board. The design confirms the list, or names what it adds.

**The characterization's questions.** What it establishes, under
emulation, before the design:

- the PMP entries that each hart needs with a pristine extent, for
  each shape of scenario;
- the time to clear a window and to place an image;
- what a Linux guest's reboot leaves in each VS-level CSR and in a
  guest interrupt file under QEMU; and whether a second boot of the same
  image succeeds after the entry reset alone, and after the full list;
- whether a stale `vstimecmp`, `hvip`, `eip`, or `eie` reaches a
  restarted guest;
- a doorbell for a notification that a Linux guest takes (a VS
  software interrupt by `hvip`, a guest interrupt file's identity, or a
  local interrupt 13 to 63), with the guest's handler;
- the latency of a request and of a notification, hop by hop;
- what of this the emulator cannot show, such as a missing
  `hfence.vvma`, or a message-signalled interrupt that arrives late.

## 9. What may be said, and when

- **Before the result, nothing.** The claim's text does not change.
- **At the result,** in the words that the design fixes, decided at
  the result under S3-C's stop (d): that in one scenario, in the tested
  runs under emulation and with honest HS code, each of N tested
  restarts placed again its VS domain's kernel Image and device tree as
  measured at launch, read by a witness outside the monitor at the new
  entry, with none of M sampled canaries of its earlier run left; that
  each tested request outside its grant was refused; and that each
  tested notification reached only the receiver that the sealed
  configuration binds. A proposal at an exact commit is not an accepted
  claim, and nothing of an earlier result changes by implication.
- **With it, the limit,** which names what was not shown. Among it:
  that the log holds what was measured at each VS domain's launch, and
  nothing of a restart (M18-R10); that HS-mode code on a breached hart
  can fake its own VS domain's restart (M18-R13); a retention that a
  peer can see (M18-R7); what the emulator cannot show (section 8); and
  that nothing ran on the board.
- **Never:** a word for a result beyond its class in the ledger's
  vocabulary; that a restart or a notification is shown on a real hart,
  or on the board; or that a restarted VS domain's bytes are measured
  again.

## 10. Soft limits

A soft limit is a point for re-evaluation, and never a cut to the work.
Each is a stop when it is reached, and only the responsible human
re-sets one.

| Lane | Limit |
| --- | --- |
| This plan | 900 lines (Q18) |
| The design | 1,500 lines |
| Revision 7, added to the security model | 900 lines |
| Each kind of code, test, tool, and proof text | Set by the design, as the M16 design's 7.4 set them, and confirmed by its sign-off |

The characterization estimates the lengths of the design and of
Revision 7. Any excess goes to the responsible human before the text
is written; nothing is cut to fit.

## 11. Stop conditions

Each returns M18 to the responsible human.

1. A trigger fires for U6 as designed (M18-R12).
2. Any part needs a hart started, stopped, or suspended after the boot
   barrier; a physical access profile changed within a boot; a firmware
   call or a call list changed; or M-mode code (M18-R3).
3. A reachable class of a hart's state that HS-mode cannot clear or
   set to the start state's value (M18-R4).
4. The pristine copy does not fit its bounds in a firmware mode, would
   hold a secret, or would have to be writable after any hart's
   activation (M18-R5).
5. An accepted invariant that the design cannot keep (rule 2).
6. An edit of an accepted model file, or a changed statement of stage 1
   for an accepted image.
7. A notification that needs another hart's guest interrupt file in a
   profile, or more than the one named interrupt (M18-R8).
8. A change to an accepted image that the design does not enumerate
   (M18-R14).
9. A verdict of `verify` that changes at a point of re-proof.
10. Anything that needs a right created, delegated, attenuated,
    transferred, or revoked while the system runs (U3).
11. A soft limit is reached (section 10).
12. Anything that needs the board.
13. When M16's result is accepted, every material input of this plan,
    the install, the record, and the fences among them, is checked
    again; one that the result changes is a stop.
14. Work bound for another project (S3-D's stop (o)).

## 12. Accepted rules: three decided by name, others named, and the rest read

**Accepting this plan decides three things by name, and no more.**

- **For the characterization alone:** the MVP plan's stop condition 4,
  in its second half, returns a scenario "that needs dynamic management
  beyond M2's management calls". The characterization's prototypes may
  restart, resume, and notify a VS domain, in scratch, under emulation
  (rule 5). Nothing that is committed may, until the design's sign-off
  decides the same for M18's scenario. Its first half, a scenario that
  "fires the capability trigger or the runtime-check trigger", stays in
  force here and at the design.
- **For the characterization alone,** as the M15 plan decided for its
  own: stop condition 3's last part, "guest-visible interrupt injection
  beyond each domain's own timer", for one guest-visible notification
  interrupt that the receiving VS domain's own hart raises; in scratch,
  under emulation, with the receiver confined, at most one interrupt
  source in each prototype, no M-mode code, and nothing committed.
- **Security model v1 Revision 7 is admitted, by name, to the exception
  of the MVP plan's stop condition 1,** as the
  [M14 plan](mvp-m14-plan.md)'s acceptance admitted Revision 5, and the
  M16 plan's Revision 6. It is additive, it is proposed at its own exact
  commit, and its content is accepted only by the sign-off of that
  commit. One change rides with it, for the responsible human's
  decision with that commit, as with Revisions 4 to 6: the claim
  ledger's pin of the security model's file, and that pin's note. The
  row's claim, methods, and non-claim do not change.

**Named now, for the design's sign-off.** That sign-off decides each of
these by name, for M18's scenario alone, where the design takes it:

- the MVP plan's stop condition 4, in its second half;
- stop condition 3's last part, "guest-visible interrupt injection
  beyond each domain's own timer", for the notification's one
  interrupt, if the design takes one (Q7), and D15, if that interrupt
  uses a guest interrupt file;
- the M2 plan's Q4, "Can a paused domain resume?", whose answer is
  "No"; and the MVP plan's Q4, "no notification", and its Q11, by which
  a terminated VS domain's hart "parks in HS, in `wfi`, for the rest of
  the run";
- D8's step of the SBI implementation version;
- S3-C's stop (e), lifted for the monitor's files, the new model
  modules, and any additive integration with the accepted gate, that
  the design enumerates.

**Read.** The other rules are read, and the text of none is changed.
The responsible human's sign-off of this plan accepts these readings.

| Rule | M18's reading |
| --- | --- |
| The MVP plan's stop condition 3, its first part: "a hart started or stopped after the boot barrier" | Kept. A restart is not a hart's stop or start: the hart stays confined, handles it in HS-mode, then enters VS-mode again, and the firmware sees no call (M18-R3) |
| I25 | Kept (M18-R3) |
| I19 and I20 | Kept: a restart, a resume, and a notification add no record and extend no register (M18-R10; Q9) |
| R1.2's "never restore it" and "each hart writes `hgatp` once"; the ledger's C-05 ("no hart writes hgatp again") and C-07's non-claim; stage 1's P6, `parked_never_resumes`; and Model 0.3's "each hart's one entry into its VS domain" (C-59) | Kept for every accepted image and scope. Untrue of M18's images alone, and named for the design's sign-off (rule 2; M18-R15). Model 0.2's, Model 0.3's, and stage 1's theorems and evidence stay as they are |
| The MVP plan's scope, "never migrates, overcommits, or restarts a domain", and its non-goals; the M0 plan's "no root is written" | Kept for every accepted image; named where M18's images differ |
| S3-C's stop (d): "a claim-text change other than those S3-C.7 pre-authorizes" | Stands. The design fixes the proposed words; the result puts the exact scoped clause, the limit's sentences, and the ledger's additions or enumerated edits to the responsible human. Nothing of an earlier result, of C-07, or of the release claim changes by implication |
| S3-C.2: "In this order, each step a precondition of the next" | Read narrowly: before M16's result, only bounded, uncommitted preparation (rule 12) |
| Part 6 | Its vocabulary is defined for U6 only; the rest is left (section 1) |
| R5.8's "who may ask for a restart" | Answered for U6 (M18-R2; Q3) |
| The M16 design's 4.20 | Taken: "the restart of a VS domain". Left, by name: who may ask for a change of mappings, and in what words; a change that an event starts, or beside management requests; a state made while the system runs, and its envelope; a change of a page inside a window, or that a guest's kernel maps; a page cleared between two holders; a private frame passed between VS domains; a change that names a paused, terminated, or stopped VS domain; a failed step's other results; and the device side, built |
| The M15 plan's Q8 | Deferred, not answered: its two triggers and the restart's order are still owed (section 1) |

## 13. Questions and defaults

| ID | Question | Default | Alternative |
| --- | --- | --- | --- |
| Q1 | Scope | U6, static management | U3 proper: creation, assignment, channels, revocation, envelopes. It needs a revised plan, outside M18-R1 |
| Q2 | Where a restart's image comes from | A pristine copy for each restartable VS domain, placed by hart 0 before any VS-domain hart starts, read-only to its hart, in no other profile | No re-placement: a warm restart from the window as left. It is weaker: a Linux kernel rewrites its own image while it runs. It needs a revised plan, outside M18-R4 and M18-R5 |
| Q3 | Who may ask for a restart | The VS domain itself, by its SRST reboot, where its sealed configuration declares a restart; and a VS domain that holds a sealed grant | The VS domain itself alone |
| Q4 | The permission for a resume and a restart | `enter`, Part 2's existing `domain` permission, for a resume alone (the M2 plan's Q4: "resuming would be `enter`, a third grant"); a new `domain` permission `restart`, in Revision 7, for a new run. Each management function has its own sealed grant and its own allowed target phases | `enter` for both, with distinct sealed action selectors, and tests of a grant of one alone |
| Q5 | The resume of a paused VS domain | In M18 | Left: a pause without a resume stays as M2 built it |
| Q6 | A restart on a guest's failure (SRST with reason failure, or a fault) | Not: the boot fails, as today | Declared for each VS domain in the sealed configuration; it cannot turn a terminal monitor failure into a guest restart |
| Q7 | A notification's doorbell | A guest-visible interrupt that the receiver's own hart raises (a VS software interrupt, a guest interrupt file's identity, or a local interrupt; the characterization chooses), with stop condition 3's last part decided by name for it at the design | A word that the guest polls, and no interrupt |
| Q8 | The notation for a notification binding | A new class `notification` with one permission, `signal`: Part 1 already names the object class | A stated reading of `channel` |
| Q9 | Is a restart measured | No: I19 and I20 stand, and the claim rests on M18-R5 | A record in the log at run time: I19 and I22 (d) revised, the log profile's version 2, and a dependency of step (7) |
| Q10 | Is a peer told of a restart | Yes, by a notification bit that the sealed configuration binds | No |
| Q11 | A restart in a scenario that declares M16's changes | Refused at validation | A design that defines the state in force after a restart |
| Q12 | The restart of a unit's owner (I36 (c)) | Not in M18; a plan of its own | In M18, with the device side |
| Q13 | The scenario | A new one, with the working name `restart`, and device-free: `anchor`'s shape with Linux guests, VS domain 1 restartable and holding no secret page | `anchor`, extended |
| Q14 | Stage 1 and M18's images | Not asserted of them; the new transitions in a model of their own | Stage 1 extended by new modules for them |
| Q15 | Leaf A's unit (`mvp/src/mvp-sbi.c`) | Changed under a guard, after the inventory of inputs and changes, and re-proved before it is integrated (M18-R15) | The decision in a new file, with every bound input shown untouched, by source and by the design's checks |
| Q16 | The run number's width, and its wrap | 32 bits; a restart that would wrap it fails the boot, and the same for any second counter | 64 bits |
| Q17 | A request to a VS domain that is restarting | `SBI_ERR_INVALID_STATE`, as for M2's second pending request | None is offered: no request crosses from one run to another |
| Q18 | The page's own length | 900 lines | None is offered |

## What acceptance would authorize

- **M18-2, and no more:** the characterization, in scratch, under
  emulation, beside M16's remaining work as light work and never beside
  a check of record (rules 5 and 12); and the writing of the
  disclosure's section, of Revision 7 with the claim ledger's pin, and
  of the design, as proposals at their own exact commits on the public
  line, in that order, presented after M16's result is accepted.
- The three decisions that section 12 makes by name.

It would not authorize:

- any committed code, tool, test, proof, or image; any change under
  `mvp/` but the disclosure's section and, with Revision 7, the claim
  ledger's pin and its note; any change under `model/`, `bringup/`, or
  the firmware's directory. The build and the words, M18-3 and M18-4,
  are authorized by the sign-off of the design;
- a change to an accepted text, or a claim. Revision 7's content is
  accepted only by the sign-off of its own commit;
- any step on the board, or any use of the held results;
- anything sent to another project;
- a push: each commit on the public line stays the responsible human's
  to sign off and push.

## Review record

One review round by an independent reviewer read this plan's draft
before it was presented. It made 27 findings (2 blockers, 14 major, 9
minor, and 2 nits), and each was answered once: all 27 were taken. The
project's internal records hold each finding and its answer.

## Status record

```text
mvp_m18_plan=accepted-if-its-proposing-commit-is-on-the-public-main-with-the-responsible-human's-sign-off;otherwise-proposed
mvp_m18=MVP-2.0-step-5;restart-notifications-and-a-management-vocabulary;under-emulation
mvp_m18_decisions=three-in-order;this-plan;Revision-7-and-the-design;the-result
mvp_m18_work_packages=M18-1-the-plan;M18-2-the-characterization-the-revision-and-the-design;M18-3-the-build;M18-4-the-words-and-the-gates
mvp_m18_authorizes=M18-2-only;M18-3-and-M18-4-by-the-sign-off-of-the-design
mvp_m18_use_case=U6-static-management;U3-proper-left-open
mvp_m18_requirements=M18-R1-to-M18-R16
mvp_m18_design_decisions=17
mvp_m18_plan_rules=15
mvp_m18_plan_stops=14
mvp_m18_questions=Q1-to-Q18-at-their-defaults
mvp_m18_plan_decides=stop-condition-4's-second-half-for-the-characterization-alone;stop-condition-3's-last-part-for-one-notification-interrupt-in-the-characterization-alone;Revision-7-admitted-by-name-to-stop-condition-1's-exception-with-the-claim-ledger's-pin
mvp_m18_plan_reads=11-rows-of-section-12;the-text-of-none-changed
mvp_m18_restart=on-its-own-hart;the-kernel-Image-and-device-tree-as-measured-at-launch-placed-again-from-a-pristine-copy;not-measured-again
mvp_m18_boundary=kept;no-hart-started-or-stopped-after-the-barrier;no-profile-changes-within-a-boot;no-M-mode-code
mvp_m18_device_side=not-in-M18;the-scenario-device-free;the-M15-plan's-Q8-deferred-not-answered;the-restart-of-a-unit's-owner-needs-a-plan-of-its-own
mvp_m18_order=before-M16's-result-only-bounded-uncommitted-preparation;the-revision-and-the-design-after-M16's-result;the-build-after-M16's-result-and-the-design's-sign-off
mvp_m18_claim=none-before-the-result
mvp_m18_board=nothing
mvp_m18_sent=nothing
```
