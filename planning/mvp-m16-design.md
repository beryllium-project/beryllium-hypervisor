<!-- SPDX-License-Identifier: GPL-3.0-only -->
<!-- Copyright (C) 2026 James Morris <jmorris@namei.org> -->

# MVP 2.0 milestone M16 design: the mapping and invalidation protocol

This page is M16-2's design (the [M16 plan](mvp-m16-plan.md), section 5
and work package M16-2). It answers the plan's twenty questions within
the bounds that the plan sets. It lists the facts that it rests on, says
where each requirement is met, names the evidence that the build will
give for each invariant of
[Revision 6 of the security model](security-model-v1.md#revision-6-2026-12-04-mappings-that-change-among-declared-states),
states the protocol's model and its five proof targets, and gives the
build's work packages, gates, and soft limits.

It rests on three pieces of work in scratch, outside the project's
repositories, none of which is evidence for a claim (the plan's rule 5):
a characterization under emulation, in which each run that a fact rests
on was made twice, with the witness outside the monitor; a prototype of
the protocol in that scratch, kept as local commits of a scratch clone
that was never pushed; and a trial of the protocol's model and its
proofs. The build is written afresh from this page.

## Status

**Proposed by the commit that adds this page**, on the public
development line, where each commit is prepared unsigned and the
responsible human signs it off and pushes it. If that commit is on the
public `main` with the responsible human's `Signed-off-by`, this design
is accepted as written, with its questions at their defaults (section
9), and with the decisions that section 8 lists. That sign-off
authorizes M16-3, the build, and M16-4, the words and the gates, as
section 7 lists them, and nothing else. Any other answer needs a revised
commit before the sign-off. The project's internal records keep the
commit IDs and the instruction.

The commit that adds this page changes no accepted text, and nothing
outside `planning/`. Two commits come before it, in the plan's order,
and the responsible human signs off all three: the AI-assistance
disclosure's section, and Revision 6 of the security model with the
claim ledger's pin of that file. This design is not accepted without
that revision.

## 1. In short

One scenario, `remap`, has two Linux VS domains and one declared page.
It declares three states, which differ in which VS domain's guest holds
the page and with what rights, and three changes among them. The union
of the states is analysed, sealed, and bounded by each hart's physical
access profile, as a static configuration is today. Before the boot
barrier the control hart builds a G-stage root for each set of mappings
that a state gives a VS domain, in memory that no confined hart can
write. A change is then made by each changed hart itself, at its own
tick: it writes `hgatp` with a root that it takes from its own
read-only table, fences, reads back, and records. The control hart
orders the steps: every withdrawal, and its record, before any give. No
G-stage table is written after the barrier, no profile changes, no
M-mode code is added, and no guest can ask for a change. Everything
runs under emulation; nothing runs on the board.

| Row | The question (plan, section 5) | The design |
| --- | --- | --- |
| 1 | What a change may alter, and its unit | Declared pages alone. A change may alter both VS domains' mappings, as one step for each changed VS domain; in one change a VS domain only loses or only gains |
| 2 | How the state in force changes | Candidate (a): roots built before the barrier, one for each distinct set of mappings; a changed hart installs one |
| 3 | The states | Declared in the scenario file. The union passes A1 to A8 and is sealed through the ported mechanism; each state is checked against it before boot and at boot. The configuration identity covers the states and the changes |
| 4 | What names a change, and the words | The control hart's change number. A request, a record, a read-only states page for each VS domain, and two private words of each changed hart: each word has one writer |
| 5 | The request and the record | Words in the two mailboxes, outside the rings, each read whole. Three wide fences carry the order of the guests' own accesses across a handoff. A step whose record is not taken within 32 of the control hart's ticks fails the run |
| 6 | The fence | The accepted install: `csrw hgatp`; `hfence.gvma zero, zero`; a readback. One more call site, admitted by name, in `remap`'s images alone. Svinval is not used |
| 7 | The fence set, and the monitor's copies | A VS domain's own hart, and no other hart or element. Three copies, each changed at a named point |
| 8 | Each failure's result | The run fails. In none is anything given that was withdrawn |
| 9 | Giving a frame again | A declared page moves with its contents, along a declared flow of the union. Nothing is cleared |
| 10 | The scenario | `remap`: te-poc's shape, three states, three changes, each at a tick of the control hart that the scenario fixes |
| 11 | The tests | Section 5: each negative case with its attack, witness, and control, and whether the control fails under the emulator |
| 12 | The device side | Specified in 4.12; not built |
| 13 | The security model | Section 8 names each accepted sentence that is untrue of `remap`'s images alone. Revision 6 adds the rest |
| 14 | The proof | A model of the protocol's steps and an atomic model, in new modules; the five targets, and each premise with what discharges it, in 4.14 |
| 15 | The triggers | Neither fires |
| 16 | The monitor's changes, and the points of re-proof | Sections 6 and 7 |
| 17 | The gates, the soft limits, the work packages | Section 7 |
| 18 | The words | 4.18 |
| 19 | CHERI | The protocol is off for the CHERI variant |
| 20 | What is left to step (5) | 4.20 |

## 2. The facts that the design rests on

Each fact is a premise of the design, not evidence for M16's claim (the
plan's rules 5 and 7), and each is about one version of the machine.
Facts 1 to 19 are the plan's own (its section 3), read again; F-1 to
F-35 are the characterization's.

**Pins.** The project's tree (*tree*) at `11c681b2`; QEMU 10.2.2, its
source at `v10.2.2` (`f8ed8165`), cited by path in its tree; OpenSBI
`ed70256d` with the project's series (`mvp/firmware/patches`) and its
configuration (`mvp/firmware/config`); the guests' Linux `v7.2`
(`8d3ae592`); the RISC-V ISA manual `20250508` (*isa*), the SBI
specification `v3.0` (*sbi*), the RVA23 profile, the IOMMU specification
at `054005f4` (*iommu*); Linux `v7.3` and seL4 `17.0.0` for fact 16.

**Evidence.** *src*: a source at its pin. *run*: a run of the
characterization under emulation, made twice, on the gates' `k3-like`
row unless a row is named. A run's label (R1, P1, T3-1) is the
characterization's own name for it, in scratch, and names nothing on
this page; section 5 gives, for each property, the test and the control
that the build commits. Two runs have no row there: one of a candidate
that the design does not take (hart 0 unmapping without the changed
hart's fence), and one of an order of hart 0's loop that it does not
take (a quiet guest under the drain's look alone). *tool*: a project
tool run without the
emulator. *source alone*: read, not run. The characterization's notes,
runs, and records are scratch, outside the project's repositories.
**Rows** are the plan's section 5.

| # | Fact | Evidence | Rows |
| --- | --- | --- | --- |
| **The plan's facts, confirmed** | | | |
| 1 | Holds, with precisions. Each VS-domain hart writes `hgatp` twice at its entry, Bare in its reset and then its root, each write followed by `hfence.gvma zero, zero`; "installs once" is about its root. The install (`csrw hgatp`; `hfence.gvma zero, zero`; `csrr hgatp`) has one call site, `be_mvp_hart_main`. Hart 0 writes its own `hgatp`, Bare, in its reset, and in a boundary-on image once more, in `be_mvp_control_confined`, after it has started the VS-domain harts; hart 0 never runs at V=1. | src `mvp/src/mvp-hartmain.c:1278-1290`, `arch/riscv/be/privileged.S:83-121`, `:205-218`, `mvp/src/mvp-runtime.c:3406`, `:3538`, `mvp/tests/check-image.py:1088-1105`, `:1198-1199` | 2, 6 |
| 2 | Holds. Each VS-domain hart's profile holds its own G-stage pool, read-only, and no other; hart 0's holds no pool; in `io-service` no profile holds the IOMMU model's page or the unit's tables. | src `planning/security-model-v1.md:1724`; tool `gen-partition.py` descriptors at the tree | 2, 7 |
| 3 | Holds. `hgatp` is an HS-level CSR; nothing in PMP refuses its write. | src `planning/mvp-plan.md:2343`, `planning/mvp-m11-plan.md:100` | 2, 13 |
| 4 | Holds. `gen-partition.py` builds each VS-domain hart's profile from the scenario's declared pages and each VS domain's rights for them; a descriptor built for the union configuration holds the union's rights for the whole boot. | src `mvp/tools/gen-partition.py:437-472`; `security-model-v1.md:1695`, `:1703` | 3, 13 |
| 5 | Holds. The firmware's build leaves the remote-fence family out; a VS-domain hart reads its inbound ring at each tick; one tick period, `0x40000` ticks, is 26.2 ms at the emulator's 10 MHz timebase. | src `mvp/firmware/config:20`; `mvp/src/mvp-layout.h:277`; `mvp/src/mvp-hartmain.c:762-800`; QEMU `include/hw/intc/riscv_aclint.h:78` | 5 |
| 6 | Holds, with a precision. The kept room (`BE_MVP_FAILURE_ROOM_BYTES`, 360) is enforced by `failure_room()` for posts that the SBI core makes; a record posted by a new path outside it needs the same rule written again. | src `mvp/src/mvp.h:675`; `mvp/src/mvp-sbi.c:344-380`; `mvp/src/mvp-runtime.c:3257-3274` | 5, 8 |
| 7 | Holds. A fence orders only the executing hart's own implicit references; `hgatp`'s write orders nothing; any translation valid since the last subsuming fence may be used; RVA23 makes H, Svinval, and Svade mandatory for its supervisor level. | src *isa* `supervisor.adoc:1062-1072`, `:1132-1154`, `hypervisor.adoc:961-966`, `:1366-1393`; `rva23-profile.adoc:250`, `:272`, `:295` | 6, 7 |
| 8 | Holds. Every remote-fence function takes a hart mask; the success text is "IPI was sent to all the targeted harts successfully."; nothing says that the call returns after the targets have fenced. | src *sbi* `ext-rfence.adoc:18-225` | 7 |
| 9 | Holds, as quoted. | src *iommu* `iommu_data_structures.adoc:1584`, `iommu_in_memory_queues.adoc:344-345` | 12 |
| 10 | Holds, with precisions (F-1 to F-3). | as F-1 to F-3 | 6, 11, 18 |
| 11 | Holds. The model keeps a device context and an IOTLB keyed by `GSCID`, does not cache identity or MSI translations, and carries each command out in queue order before the next, `IOFENCE.C` included. | src QEMU `hw/riscv/riscv-iommu.c:1285-1331`, `:1396-1523`, `:1604-1615`, `:1778-1814` | 12 |
| 12 | Holds. | src `security-model-v1.md:161`, `:645-663` | 13 |
| 13 | Holds: every quoted span is in its source. A precision on C-05's words: they name the install's "two call sites (hart 0's R3 prelude and the hart entry)"; at the tree the install has one call site, the hart entry, the R3 reset also writes `hgatp` (Bare), and under the boundary hart 0 writes its own `hgatp`, Bare, after the starts (fact 1). No code is wrong; the row's words lag the code. | src `security-model-v1.md:134`, `:155`, `:470`, `:816-817`, `:840`, `:1125`, `:1354`, `:1693-1724`, `:1939-1942`, `:2362`; `mvp-m11-plan.md:112-113`, `:540`; `mvp-plan.md:210-314`, `:642`; `mvp-m0-plan.md:568`; `mvp/docs/claim.md:110`; `mvp/docs/claim-ledger.json`; `model/proof/ConcreteClaims.v:64-66` | 13 |
| 14 | Holds, as quoted. | src `planning/implementation-plan.md:1222-1235` | 14 |
| 15 | Holds, with a precision. Stage 1 models the descriptor's `hgatp` word as a published word, among the block's immutable published words of `barrier_publication_block`: writing that word after the barrier would touch the statement; writing the CSR, or a word outside the published objects, would not. | src `model/proof/Transition.v:247`, `:293`; `ConcreteClaims.v:61-63`, `:289-300`; `Concrete.v:384`, `:1639-1655`, `:1720-1726`; *isa* `rvwmo.adoc:34-37` | 4, 14 |
| 16 | Holds where checked: Linux's KVM for RISC-V leaves the fence to each virtual CPU before its next guest entry; seL4's multicore RISC-V fences locally and then calls the firmware's remote fence for every other hart. The papers' statements, and the extent of seL4's proofs, were not read again. | src Linux `arch/riscv/kvm/tlb.c:398-435`, `vcpu.c:747-748`, `:998`; seL4 `include/arch/riscv/arch/machine.h:112-118` | 6, 14 |
| 17 | Holds, and its status has moved: the M17 plan is accepted at the tree (static: "no step that changes a mapping after sealing"); nothing of Model 0.3 is in the tree. | src `planning/mvp-m17-plan.md:76-81`, `:590` | 14 |
| 18 | Holds, with two precisions. The console path reads the window alone (`be_mvp_gstage_translate` admits a range inside it), so a change of declared pages does not touch what it reads. Hart 0 holds a third copy: the sealed pages' rights (`be_mvp_control_pages`), by which `domain_denial` judges every DENIAL record and refuses one that does not fit (class `RING`); te-poc's channel record is of the same kind. | src `mvp/src/mvp-gstage.h:133`, `:219-221`, `:554-566`; `mvp/src/mvp-hart.c:333-352`, `:532-597`; `mvp/src/mvp-hart.h:136-142` | 7 |
| 19 | Holds, with precisions. 20 KiB of each 64 KiB read cluster are unused (the pool's spare 8 KiB and 12 KiB of padding), but no 16 KiB-aligned 16 KiB slot is free; `io-service`'s owner uses the pool's spare pages for BAR0's tables; `gen-partition.py` refuses a profile over ten entries; the ported mechanism holds two G-stage roots (`BE_MAX_ROOTS 2U`). | src `mvp-layout.h:73-101`, `mvp/src/mvp-monitor.lds:233-271`, `mvp/src/mvp-unit-layout.h:174-180`, `gen-partition.py:606`, `mvp/tools/port.py:241`; *isa* `hypervisor.adoc:937` | 2, 3 |
| **The emulator** | | | |
| F-1 | QEMU empties the executing hart's whole translation cache at every `sfence.vma`, `hfence.vvma`, `hfence.gvma`, and Svinval instruction, whatever the operands; at a write of `satp`, `vsatp`, or `hgatp` that changes MODE, ASID or VMID, or PPN; at any change of PMP; and at every change of V. Its cache holds no VMID. A trap from VU to VS mode changes no V and flushes nothing. A failed walk inserts no entry. | src QEMU `target/riscv/op_helper.c:572-618`, `csr.c:1931-1955`, `:4960-4965`, `pmp.c:530`, `:592`, `:674`, `cpu_helper.c:1030-1060`, `:1875-1878` (a walk that fails sets no entry), `:2325-2335` (a trap to VS mode), `trans_svinval.c.inc:32-74` | 6, 11, 18 |
| F-2 | Under the gates' CPU (`sv48=off`) a write of `hgatp` with MODE Sv48x4 leaves the old value and flushes nothing: the one way on this row to make a write of `hgatp` not take effect. | src QEMU `csr.c:1931-1955`; run R4b | 4, 8, 11 |
| F-3 | The harts run as parallel host threads (the gates set no `icount`), so an error of order between two harts can show in a run; a store to a table reaches another hart's cached translation only when that hart flushes. | src QEMU `accel/tcg/tcg-all.c:127-131`, `target/riscv/tcg/tcg-cpu.c:267`; runs R5, V3 | 7, 11 |
| F-4 | The gates' CPU has no Svinval; the image checker refuses every SYSTEM word that it does not know, Svinval's among them. | src QEMU `target/riscv/cpu.c:1287`; tree `check-image.py:1679-1704`, `:2589-2591` | 6 |
| **What a switch of roots needs** | | | |
| F-5 | Two roots of one VS domain differ in every non-leaf entry on the path to a changed page, so the fence after a write of `hgatp` needs `rs1` = `x0` (`rs2` the VMID, or `x0`). The accepted install's `hfence.gvma zero, zero` is that fence and more; a fence by address alone covers leaf entries alone. | src *isa* `supervisor.adoc:1095-1108`, `:1205-1207`, `hypervisor.adoc:1318-1325`, `:1417-1420` | 6 |
| F-6 | The resume tail compares `hgatp` with the value that its caller gives it, at every resume; given the state in force's value, it is a second readback of every switch, at the hart's next resume. | src `mvp/src/mvp-trap.S:975-976`; `check-image.py:3648-3672`; run R4c | 4, 6, 8 |
| F-7 | The accepted builder and walker build and walk a further state's tables unchanged, at any 16 KiB-aligned address outside the pool: three table pages in a 32 KiB extent. The builder scrubs all 32 KiB and the walker requires every other byte of it zero, so the extent holds the tables alone; the state's walked leaves and `hgatp` are kept elsewhere. All three levels differ between two states of one VS domain. | src `mvp/src/mvp-gstage.c:164-169`; runs R1, R1s | 2, 3 |
| **Words, records, and copies** | | | |
| F-8 | A new ring record type changes pinned files (`mvp.h`'s types, the SBI core's serving of inbound records). Words outside the rings change none: the control mailbox (hart 0 writes, the VS-domain hart reads) uses `0x20c0` of its 16 KiB and the hart mailbox (the reverse) `0x80c0` of its 64 KiB, both already in the profiles. | src `mvp/src/mvp.h:547-608`; `mvp-sbi.c:696`, `:799`; `mvp/src/mvp-hart.h:156-169` | 4, 5, 16 |
| F-9 | Records in one ring are taken in order, but a word outside the rings is not ordered with them: a denial that a hart posts under the earlier state can reach hart 0 after that hart's record word. Hart 0's copy of a VS domain's rights must change at the ring position that the hart recorded at its switch. | source alone (`mvp-hart.c:552-597`); runs R1, R6b | 4, 5, 7 |
| F-10 | A stale copy of the monitor's own fails closed in both places: the changed hart's leaves (its next refused access is no denial: `FAIL guest-page-fault`) and hart 0's copy of the rights (its next DENIAL record is refused: `FAIL ring`). | runs R6a, R6b | 7, 8 |
| F-11 | No hart but a VS domain's own holds a G-stage translation of its memory: hart 0's `hgatp` is Bare and it never runs at V=1; no image holds an H load or store; M-mode reads or writes a guest's memory through that guest's translations only on the trapping hart, in its own trap. | src `check-image.py:1094-1105`; OpenSBI `lib/sbi/sbi_unpriv.c:33-250`, `sbi_trap_ldst.c:82-585`, `sbi_illegal_insn.c:148-175` | 7 |
| F-12 | The firmware clears `menvcfg.ADUE` on every hart and sets it again only where the hart lists Svadu and not Svade; the call that could set it (FWFT) is not built. Under the gates' CPU (`svadu=false`, `svade=true`) no walker writes a table; the monitor's leaves preset A and D. | src OpenSBI `lib/sbi/sbi_hart.c:132-171`, `sbi_fwft.c:178-194`, `lib/sbi/objects.mk:49-50` | 7, 13 |
| **Room and entries** | | | |
| F-13 | A further state of a VS domain costs one more physical access profile entry on its hart: te-poc 7 → 8 on each VS-domain hart; anchor's and `io-service`'s hart 2, 9 → 10, the tool's limit. Two further states of one VS domain in one naturally aligned extent count one entry; two separate extents on those harts are refused (11). These counts were taken before the states page: with it at the extent's head, the extent is 64 KiB for one further root and 128 KiB for two (F-23). | tool `gen-partition.py` (`combined_count`, `:475-498`) | 2, 3, 17 |
| F-14 | The boundary's own check passes with the further extents on plain PMP and Smepmp, and nothing in a run differs between the two rows. | runs R1 and R1s, R2s, R3s, R5s | 2, 11 |
| **The control hart's time** | | | |
| F-15 | Hart 0's iteration lasts the longer of one period and its work: its wake, its schedule, and its drain. One drain makes at most `rings × (capacity / 16 + 1)` visits (4,098 for two rings of `0x8000` bytes), each at most one record and its line. Everything that hart 0 prints, its records' lines among it, is written synchronously through the firmware's console: about 4 ms a `DENY` line under this emulator and host. | src `mvp-runtime.c:3257-3274`, `:3346-3360`; `mvp-hart.h` (`be_mvp_drain_begin`); runs R1 (64 lines in 250 ms in one of its runs) | 5, 8, 17 |
| F-16 | Guests that fault once a millisecond on both VS-domain harts fill a ring faster than hart 0 prints its lines, and the run fails closed (`FAIL ring`), when the give waits for hart 0's next tick behind its drain. When a record that hart 0 finds in its drain advances the schedule there, every change completes, the fuller ring at most `0x7e00` of `0x8000` bytes. | runs of the three orders of hart 0's schedule under three paces of faults (P1) | 5, 8 |
| **The code** | | | |
| F-17 | GCC and Clang both inline a `static` protocol function, and `tick()`, into `be_mvp_dispatch`; an external, `noinline` function with a prototype keeps its own call site under both. | tool: the images' disassembly, GCC and Clang | 6, 16 |
| F-18 | The accepted image checker refuses the protocol's build at one rule, the install's call sites; with that list given one named site more and the channel check's identity kept, it passes the image under both toolchains. | tool: the image checker on the prototype's images, GCC and Clang (R7, R7b) | 6, 16 |
| **The guests** | | | |
| F-19 | te-poc's Linux guests run on across a withdrawal and a later give of a page that a user program maps through `/dev/mem`: each access that the state in force refuses comes back as an access fault, delivered as `SIGSEGV` to the process; Linux's own page tables are not touched. | runs with te-poc's Linux guests and a program in their init (P5) | 10, 11 |
| F-20 | The denial decision accepts a fault from VU mode alone (`hstatus.SPVP` 0): an access in VS mode, the guest's kernel's, to a withdrawn page is refused as no denial and ends the run. | src `mvp/src/mvp-sbi.c:257-326`; source alone (not run) | 1, 8 |
| **The configuration** | | | |
| F-21 | A1 to A8 pass on te-poc's configuration, which is the prototype's union: eight checks, one declared flow. No state was analysed (not run): the prototype declares the page as te-poc's channel, with one writer and one reader, which is the union, and no state is a scenario of its own. | tool `policy-check.py` on `te-poc` (configuration identity `0627b241…`) | 3 |
| F-22 | The prototype's sealed configuration, and its identity, are te-poc's: its states and its list of changes are compile-time constants of the image, which the identity does not cover. | tool `gen-scenario.py` in the prototype's build (`config=0627b241…`, as te-poc's) | 3, 4 |
| **The design's form, as tried** | | | |
| F-23 | With each VS domain's states page at the head of its extent (128 KiB for VS domain 0's two further roots, 64 KiB for VS domain 1's one), a request of a state's index and a change number alone, and steps asked for as every withdrawal and then every give, `remap`'s three changes complete on both machine rows, each within 53 ms, with every witness holding and the boundary's own check passing. Each of harts 0 to 2 has eight profile entries, and hart 0's profile covers no extent; anchor's and `io-service`'s hart 2 would have ten with one such extent. | runs T3-1, T3-2; tool `gen-partition.py` | 2, 4, 5, 10 |
| F-24 | A request for a state that is not declared, and one whose change number is below the last served, each fails the VS-domain hart before any install: no record is written, the hart's `hgatp` stays its earlier state's, and nothing is given. | runs T3-bad, T3-low | 5, 8, 11 |
| F-25 | A changed hart that serves no request ends the run at the bound, 207 ms to 210 ms after the request at eight ticks, and 841 ms at 32; nothing is given. | runs T3-noserve, T3-noserve32 | 5, 8, 11 |
| F-26 | A VS-domain hart whose guest has powered off is parked, and takes no further tick. A change that names its VS domain is asked for and never served, and the run fails at the bound; a change that names only a VS domain that still runs completes. | src `mvp/src/mvp-hartmain.c:804-826`, `mvp/src/mvp-trap.S:656-666`; runs T3-ended-a, T3-ended-b | 8, 20 |
| F-27 | In the compiled sequences, GCC's and Clang's, the two words of a request and the words of a record are each written as: the other words, `fence w,w`, the change number, `fence w,w`; and read as: the change number, `fence r,r`, the others. Under RVWMO a reader that sees the new change number with an old other word is forbidden (`herd7`: Never, for each exchange), and is allowed when either the writer's or the reader's fence is left out (Sometimes, four controls). No later load depends on the change number by address or data, so both fences are needed. | tool: `herd7` 7.58 with its RVWMO model, in the verifier image, twice, on drafts made from the prototype's images | 5, 14 |
| F-28 | With hart 0 looking for an awaited record in its drain alone, the record of a hart whose guest posts nothing is never taken, and the run fails at the bound although the hart served its request. | runs T3-quiet | 5 |
| **The trial of the proofs** | | | |
| F-29 | An abstract model of the protocol, as 4.14 describes it, was written in Rocq 9.3.0: seven modules that import the standard library alone, about 3,400 lines that are neither blank nor comment, and 40 theorems, each closed under the global context. The standalone checker passes, and a clean build with it takes about 30 s on four CPUs. | tool: Rocq 9.3.0, in scratch; built again by the owner session | 14, 17 |
| F-30 | Proved of every reachable state of that model, for a well-formed scenario: 4.14's statements under its second to fifth targets. The union bound is proved for every scenario, with no well-formedness. | the same | 14 |
| F-31 | Two statements were false as first written, each with a proved counterexample. A hart's root at the end of a change is the reached state's root only where two states that give a VS domain the same mappings share its root: a VS domain that a change does not alter has no step, and keeps its root and its own word. And a hart whose write of `hgatp` did not take, and has not yet failed, can make no record. | the same | 2, 5, 14 |
| F-32 | In a variant whose hart may skip its fence, three statements fail on `remap`'s three states (no translation outside the root in force; no withdrawn right to a page in use beside a given one; the atomic model's accesses), and the record that the hart writes is the same, so the take passes. In a variant whose control hart may write any request at any time, the second of those fails, and so does the statement that at most one request is outstanding. The union bound holds in both. Under the model's premises, a hart's check of its request and the control hart's comparison at a take never fail. | the same | 6, 8, 13, 14 |
| **The handoff's fences, as tried** | | | |
| F-33 | The accepted `fence rw,rw` and its executor lie in MVP boot text, which no confined hart's profile holds: with the three fences of 4.5 made through them there, the image checker refuses the build, for each confined role (its code reaches the fence outside its executable extents). Placed in the monitor's shared text, in the prototype's images alone, each of the three profiles lets its hart execute them, and the checker's rules for a role's reach and for shared text pass with no change; with the pair there and no confined caller, the checker refuses the build. `remap`'s three changes then complete on both machine rows, each within 53 ms, with every witness holding and the boundary's own check passing; the runs show nothing of what the fences order. | tool: the image checker (a scratch copy that admits the install's second call site) and the partition's rows on the prototype's images, GCC and Clang; runs T4-1, T4-2 | 5, 16 |
| F-34 | With those three fences, a request and a record are still read whole in the compiled sequences (M1, M2: Never; each control Sometimes). The handoff's chain, in three threads that keep each hart's fences and none of a VS-domain hart's branches, is Never in both directions, with the control hart's branches and without them: M3, where a writer loses and a reader gains, and M4, where a reader loses and a writer gains. With the blocks' fences in the three places M3 stays Never and M4 is Sometimes: the reader's last load may return what the next writer stored. The prototype's earlier step as compiled, whole, is Never there too, by dependencies that no text fixed: the losing hart's branches on words that it loads after its fence, and the gaining hart's branch on the request's change number, which it loads before its fence. One wide fence in a VS-domain hart's step, between its guest's access and the step's other exchange, orders that hart's link. The control hart's link holds by its wide fence or by its branch on the record's change number, and fails with neither. Every Never is reached with the new change numbers read. | tool: `herd7` 7.58 with its RVWMO model, in the verifier image, twice, on 29 drafts made from the prototype's images | 5, 14 |
| F-35 | A ring record that a changed hart publishes after its step is written as: its bytes, `fence w,w`, the head; its step's record ends with the change number and a `fence w,w`. Hart 0's visit of a ring is compiled, by GCC and by Clang, as: the acquire's load of the head, `fence r,r`, the look's load of the record's change number, and then the take. Under RVWMO hart 0 cannot then read a head that covers such a ring record and, after it, an earlier change number (M5: Never). Either of the hart's two fences is enough on its side. With neither, or without hart 0's `fence r,r`, or with the look made before the acquire, it can (three controls: Sometimes). The two fences that suffice are the accepted ring code's, which every publication in both images passes; the protocol adds the look and its place. | tool: `herd7` 7.58 with its RVWMO model, in the verifier image, twice, on six drafts made from the prototype's images; the calls of the ring's publication in both images, read | 5, 7, 14 |

## 3. The requirements, and where each is met

Each of the plan's requirements is met; none is named as one that the
design cannot meet.

| Requirement | Where |
| --- | --- |
| M16-R1, one at a time | 4.1, 4.4, 4.5: the control hart alone writes a request, and writes the next only when it has taken the record of the one before. No word has two writers. Target 4 of 4.14 |
| M16-R2, declared and checked first | 4.3: the states and the changes are in the scenario file; the generator checks them before the build, and the control hart checks them at boot, before any hart starts (I6) |
| M16-R3, withdraw, invalidate, record, and only then give | 4.1, the order of a change's steps; 4.5, what taking a record requires; target 5 of 4.14; the order's test, whose control fails (section 5) |
| M16-R4, I7 for every change | 4.6: the accepted install, on the changed hart, in HS mode from the write of `hgatp` to its readback; a give is fenced as a withdrawal is |
| M16-R5, the fence set is named and closed | 4.7 |
| M16-R6, what a hart's record is | 4.4, 4.5 |
| M16-R7, every wait has a bound, and every failure a result | 4.5, the bound; 4.8, each failure, the full ring among them |
| M16-R8, against whom | 4.13 |
| M16-R9, the boundary stands | 4.2: no profile changes within a boot; each changed hart's profile has one more read-only entry, fixed before boot; no M-mode code; no call added |
| M16-R10, static ownership stands | 4.2, 4.7: each VS domain keeps its hart and its VMID; no hart is started or stopped; the fence names no VMID |
| M16-R11, no walker writes a table | Fact F-12; every leaf of every state presets A and D, as the accepted builder writes them. The premise on `menvcfg`'s ADUE bit is named in 4.14 |
| M16-R12, the device side | 4.12 |
| M16-R13, the proof targets | 4.14 |
| M16-R14, the evidence is named for what it is | Section 5 |
| M16-R15, the accepted proofs stay true where they are asserted | Section 6 |
| M16-R16, the triggers | 4.15 |
| M16-R17, the other images | Section 6. Every image that holds the plain guest's Image changes with the guest's program (section 8, item 6); no other image changes |
| M16-R18, words | 4.18 |

## 4. The decisions, row by row

Words used below, beside Revision 6's. A change is carried out as one
**step** for each changed VS domain, on that VS domain's hart: a
**withdrawal step**, after which the VS domain holds part of what it
held, or a **give step**, after which it holds what it held and more.
The control hart's **tick** is one pass of its loop: its wake, the
schedule of changes, its drain of the rings, and its console poll.
Hart 0 is the control hart; VS domain 0 runs on hart 1 and VS domain 1
on hart 2.

### 4.1 What a change may alter, and its unit (row 1)

- **Declared pages alone** (Q17): which VS domains map a declared page,
  and with which rights. No window changes, so I17's range, the denial
  decision, and that decision's pinned inputs stay as they are.
- **A change may alter both VS domains' mappings.** It is then two
  steps. The control hart asks for every withdrawal step first, in the
  VS domains' order, and then for every give step, and it asks for a
  step only when it has taken the record of the step before it (4.5).
- **In one change a VS domain only loses or only gains.** A change in
  which one VS domain would lose one right and gain another is refused
  before boot; the scenario declares the state between, and two
  changes. A page whose rights go from read and write to read is lost
  in part.
- **Why.** A step is then one install on one hart (4.6), and M16-R3
  follows from the order of the steps alone. While the withdrawal steps
  are made, each VS domain holds no more than the state that the change
  leaves gives it; from the last withdrawal's record on, no more than
  the state that it reaches gives it. So at every moment the guests
  together hold no more than one declared state gives them.

### 4.2 How the state in force changes (row 2)

**Candidate (a).** For each VS domain, the control hart builds, before
the barrier, one G-stage root for each distinct set of mappings that a
declared state gives that VS domain. A changed hart then writes `hgatp`
with the root of the state that it is asked for, through the accepted
install, which fences and reads back (4.6). After the barrier no table
is written, no physical access profile changes, and M-mode is asked for
nothing. I22 (d) and I25 stay as written.

- **Room.** The root of the state at boot is in the VS domain's pool,
  as today. Each further root needs a whole 32 KiB pool of its own
  (fact F-7), and no such slot is free in the read cluster (fact 19).
  So each changed VS domain has one **extent** of the scenario's own:
  a naturally aligned region of 64 KiB (one further root) or 128 KiB
  (two or three), which holds that VS domain's states page (4.4) and
  then one pool for each further root. `mvp-layout.h` does not change.
- **The boundary.** The extent is one more entry, read-only, in its own
  hart's profile, and is in no other profile, the control hart's among
  them. `remap`'s harts have eight entries each, where te-poc's
  VS-domain harts have seven (fact F-13). The profile is fixed before
  boot, as every profile is.
- **Static ownership.** Each VS domain keeps its hart and its VMID: the
  `hgatp` values of one VS domain differ in their root's address alone.
- **The others.** (b), a hart that edits its own tables, needs a
  profile that lets a confined hart write a G-stage table, against
  I22 (d). (c), the control hart editing a VS domain's tables, needs
  the same of the control hart's profile, against the M11 plan's D-5
  and F16, and the change would still wait for the changed hart's own
  fence: with the boundary off, a page that hart 0 unmapped stayed in
  use on the other hart for 27.8 ms and 16.2 ms, until that hart's next
  trap. (d) needs M-mode code and a call for it, against M16-R9. None
  was built.

| | Written after the barrier | Costs |
| --- | --- | --- |
| (a) | `hgatp` on a changed hart; that hart's two private words; the request and the record | 32 KiB for each further root; one profile entry for each changed hart; one rule of the image checker; the sentences of section 8, item 5 |
| (b) | The hart's own pool | I22 (d); F15; stage 1's statement on published objects; a rule for a store to a table |
| (c) | VS domains' pools, from hart 0 | I22 (d); D-5; F16; a breached control hart could then change a VS domain's mappings |
| (d) | The firmware's memory, or PMP | New M-mode code and a call; if a profile is chosen at run time, I24, I25, and S3-D's stop (n) |

### 4.3 The states (row 3)

**Declared in the scenario file,** under a schema of its own, the next
after `io-service`'s:

- `pages`, as `anchor` declares its pages: each declared page with each
  VS domain's rights. This is the union configuration;
- `states`: each with a name and, for each page, each VS domain's
  rights in that state. The first is the state at boot. At most four;
- `changes`: each with the state that it leaves, the state that it
  reaches, and the control hart's tick at which it starts (Q5). At most
  eight;
- for each changed VS domain, its extent's address and size.

**Before the build, by the scenario generator.** A failure writes no
header.

- A1 to A8 run on the union, by the policy checker as it runs today on
  a scenario's `pages` (M16-R2). No state is a scenario of its own.
- Each state lies within the union: for each VS domain and page, the
  state's rights are a subset of the union's. And the union gives
  nothing that no state gives.
- That suffices for a state. A1 to A4, A6, and A7 read the policy, the
  labeling, and the need sets, which a state does not change. A5
  reports. A8 requires a rule for every right in the manifest, which
  stays true when a right is left out.
- Two states that give a VS domain the same mappings name one root
  for it (4.2), and two that differ name two.
- Each change leaves the state that the change before it reached, and
  the first leaves the state at boot. Each changed VS domain only loses
  or only gains (4.1). The ticks rise, and two changes are at least
  their steps' bound apart (4.5), so that a change has ended, or the
  run has, before the next starts.
- Each extent is naturally aligned, holds its states page and one pool
  for each further root of its VS domain, and overlaps nothing else.

**At boot, by the control hart, before the barrier.** A failure is a
failed validation, and no hart starts (I6).

- The union is validated, sealed, and derived through the ported
  mechanism, unchanged: two derived roots' mappings, the union's.
- Each state, as the generator wrote it into the image, is compared
  with the derived mappings: the same frames, and rights that are a
  subset.
- Each distinct root is built by the accepted builder and walked by the
  accepted walker, and the walk is compared with the state: a leaf for
  a declared page exactly where the state gives the page, with exactly
  its rights, and the VMID and the window as in the state at boot.

**What is sealed.** Through the ported mechanism: the union. Beside it,
written by the control hart before the barrier into extents that no
confined hart can write: each further root, and each VS domain's states
page.

**The identities.** The core identity, which the ported mechanism
computes and the measurement log records, covers the union, as today.
The configuration identity, which the build records and the checker
computes again from the scenario file, covers `states` and `changes`
too: the policy checker's list of the keys that it hashes
names them for this schema. So the log names the configuration, its
declared states and changes among it, and never the state in force
(I19; the plan's section 9). The log gains no record, and its profile
does not change. The partition descriptor's identity covers the
extents.

**The policy's report.** For this schema the checker's authority
report gains each state's rights, by VS domain and page, each change
with the states that it leaves and reaches and its tick, the union's
rights, and both identities. A report of an accepted scenario keeps
its bytes (6.3, condition 5).

### 4.4 What names a change, and the words (row 4)

**The change number** is the control hart's one counter of requests. It
is never 0, and it rises by one with each request. A record carries the
number of the request that it answers. It is Part 6's "generation", for
mappings.

| Word | Place | Writer | Reader | Written |
| --- | --- | --- | --- | --- |
| A further root's tables | the VS domain's extent | hart 0 | the hart's own table walks | before the barrier |
| The **states page**: the number of states, and four slots, one for each state that a scenario may declare, each with the `hgatp` value and the walked leaves of this VS domain's root for that state; a slot past the number of states is zero | the first page of the VS domain's extent | hart 0 | the VS-domain hart | before the barrier |
| The **request**: the state's index, then the change number | the VS domain's control mailbox | hart 0 | the VS-domain hart, at its tick | at each step |
| The **record**: the state's index, the value of `hgatp` that the install read back, the hart's ring position, then the change number | the hart mailbox | the VS-domain hart | hart 0 | after the hart's install |
| The hart's **private words**: the index of the state that it last installed; the last change number served | the hart's state page | the VS-domain hart | that hart alone | at its entry; at each step |
| Hart 0's own: its place in the list of changes; the change number; the step awaited and the ticks since its request; for each state and VS domain the `hgatp` value and the pages' rights; the rights in force that it judges by | hart 0's data | hart 0 | hart 0 | before the barrier; at each step |

- **A request carries no address and no right.** The VS-domain hart
  takes the value that it installs from its own states page, which the
  control hart cannot write once it is confined. (The prototype kept
  those values in the control mailbox, which a confined control hart
  can write; a breached control hart could then have had a VS-domain
  hart install a root of its choosing. The design departs from it
  here.)
- **Each word of a request or a record is loaded once**, into the
  reader's own registers or stack, and checked there. A hart on the
  other side can rewrite the word at any time. The litmus record's
  excerpts show each load, and are read again at each point of 7.2.
- **A hart reads its states page through one function,** which takes
  an index, refuses one that is not below four, and refuses a slot
  whose `hgatp` value is zero. So whatever index reaches the install,
  the value installed is a declared state's root for that VS domain.
- **The record's `hgatp` value** is the one that the install returned
  (4.6). The prototype read the register a second time for it, through
  a helper of its own; the design does not, so that the executor's set
  of register accesses, and the image checker's list of them, stay as
  they are.
- **A VS domain that a change does not touch** takes no step. Its
  hart's private word keeps the index of the state at its last step,
  while the state in force has another index; its `hgatp` is still the
  root of the state in force, since two states that give a VS domain
  the same mappings share its root (4.2). The witness compares a
  hart's `hgatp` with the last state's root, and no index (5.2).
- I15's list of a hart's private words gains two, and I16's "two kinds"
  of shared words a third, the request and the record (section 8, item
  5). Revision 6's I40 covers them.

### 4.5 The request and the record (row 5)

**The path** is the two mailboxes, outside the rings: a new kind of
ring record would change files that the proofs pin (fact F-8). A
request or a record is written as the blocks are published: its other
words, a fence, the change number, `fence w,w`. It is read as: the
change number, a fence, the other words.

**Three of those fences are `fence rw,rw`,** where the blocks' are
`fence w,w` and `fence r,r`: a changed hart's after it loads a
request's change number, and before it stores its record's; and the
control hart's after it loads a record's. They carry the handoff's
order (4.14, O3). All that a guest did before its hart's step precedes
that hart's record; the record precedes the next request; and that
request precedes all that the next guest does. With the blocks' fences
in those places, the protocol's own text orders that chain only where
a writer loses and a reader gains. Where a reader loses and a writer
gains, the order would rest on where a step's checks load their words
and branch, which a compiler arranges; the prototype's earlier code
held it so, and a reader that had lost the page could otherwise see
what the next writer stores (fact F-34). One wide fence in a changed
hart's step is enough for that hart's link, and the control hart's
link holds by its branch on the record's change number alone. The
design keeps all three wide, so that each link rests on a fence that
the protocol names.

The fence is the accepted `fence rw,rw` with its executor. Today both
lie in boot text, which no confined hart can reach: only boot code
calls them. In `remap`'s images alone they lie in the
monitor's shared text, which each confined hart's profile lets it
execute; every other image keeps them where they are. The image
checker needs no new rule: it refuses a build whose confined code
reaches the pair in boot text, and one that has the pair in shared
text with no confined caller (fact F-33). The litmus record's
sequences bind the three fences in a build, as they bind the blocks'
(4.14).

**The VS-domain hart serves at its own tick,** in HS mode, after it has
served its inbound ring:

1. it loads the request's change number; if that is the last one
   served, there is nothing to do;
2. a change number below the last served, or a state's index that is
   not below the states page's count, fails the hart, with no install;
3. the install (4.6), with that state's `hgatp`, taken from the states
   page through the one function of 4.4. A readback that differs fails
   the hart, and no record is written;
4. its private words: the state's index, and the number served. From
   here on its dispatch gives the denial decision that state's leaves,
   and each resume gives the resume tail that state's `hgatp`;
5. the record.

The tick is the hart's own timer interrupt, which is taken in HS mode
whatever its guest does. So no step waits on code in VS or VU mode
(M16-R7).

**The control hart,** at each tick, runs the schedule and then its
drain:

- the schedule first looks for the awaited record, and takes it if it
  is there. When no step is awaited it asks for the next: the first
  step of a change at the change's tick, each later step when the
  record before it has been taken;
- in the drain, each visit of a ring that holds a record goes in one
  order: the ring's acquire, which loads the head; the acquire's
  `fence r,r`; the look for the awaited record, whichever VS domain's
  it is; the change of hart 0's rights for the visited ring, where one
  is due (4.7); and then the take. A record that the look finds
  advances the schedule at once, so that the next step's request is
  written in that visit. Where the awaited record is the visited
  ring's own hart's, the look's place, after the acquire and its fence
  and before the take, is what 4.7 and premise O5 rest on.

Both looks are needed. With the drain's alone, the record of a hart
whose guest posts nothing is never taken (fact F-28). With the
schedule's alone, a give waits for the next tick behind the drain, and
a guest that faults fast fills its ring first (fact F-16).

**Taking a record.** The control hart loads the record's change number,
which must be the awaited one, and then its other words. The state's
index must be the one asked for, and the `hgatp` value the one that
hart 0 holds for that VS domain and state. The ring position must be
aligned as a ring record is, not below hart 0's own position in that
ring, and not beyond it by more than the ring's capacity; and no
earlier change of rights for that VS domain may still be due. A
difference in any of these fails the run before anything further is
asked for. Then hart 0 notes the record's ring position (4.7).

**The bound.** A record that is not taken within 32 of the control
hart's ticks after its request fails the run. A change of *n* steps
ends, or fails, within 32 *n* ticks, and the generator keeps two
changes at least that far apart. A tick lasts the longer of one period
(`0x40000` units of the timer) and hart 0's work, and its drain is
bounded by the rings' capacity, as today (fact F-15). The prototype's
bound was eight ticks, and its slowest step was taken within three. The
design takes more room, since the bound limits a wait and measures
nothing, and a run should not fail because the emulator's host was
busy. A hart that never answers then fails the run about 0.84 s after
its request, where eight ticks gave 0.21 s (fact F-25).

### 4.6 The fence (row 6)

- **The instruction and its operands.** The accepted install,
  `be_mvp_exec_install_hgatp`: `csrw hgatp`; `hfence.gvma zero, zero`;
  `csrr hgatp`, and the value returned to its caller, which compares
  it. It is unchanged, and the protocol reads `hgatp` through nothing
  else: the record carries that returned value.
  Two roots of one VS domain differ in every table on the way to a
  changed page, so the fence has to cover non-leaf entries, which a
  fence by address does not (fact F-5). This fence covers every G-stage
  translation of the hart, for every VMID.
- **Its site.** The install gains a second call site, in one function
  of the protocol's own on the VS-domain hart. That function is
  external and not inlined, so that it is a function of its own under
  GCC and Clang (fact F-17).
- **The image checker's rule,** for `remap`'s images alone: the
  install's callers are exactly the hart's entry and that function,
  with one call site each. Every other image keeps one caller and one
  site. The rules for the writers of `hgatp` and for the sites of
  `hfence.gvma` stay as they are, and refuse a build that writes
  `hgatp` without the fence, or with a narrower one (fact F-18).
- **No store to a table** is made, so no rule for one is needed.
- **The controls' forms.** Three controls of 5.3 need an install with
  a defect: one without the fence, one with a fence by address and
  VMID, and one without the readback. Each is a function of its own
  beside the install, behind the executor, compiled into its one test
  image under that image's switch. The image checker's rule for a test
  image names the one form that the image may hold and its one call
  site, in place of the install's second site, and refuses the form in
  every other image (section 8, item 2).
- **Svinval is not used.** The gates' CPU lacks it, and the image
  checker refuses its instructions (fact F-4).

### 4.7 The fence set, and the monitor's own copies (row 7)

**Harts.** A VS domain's own hart alone holds translations of its
memory (fact F-11). The control hart's `hgatp` is Bare, and it enters
no guest. No image holds a hypervisor load or store instruction, by a
rule of the image checker, which stays. The firmware reads a guest's
memory through that guest's translations only on the trapping hart, in
that hart's own trap: by the firmware's source at its pin, which is a
premise (4.14). **Elements:** none in `remap` (Q6). So a
change's fence set is its changed harts, and each fences in its own
step.

**The monitor's own copies** of a VS domain's mappings, each changed at
a point that M16-R4 orders:

| Copy | Read by | Changes |
| --- | --- | --- |
| The changed hart's leaves, for the denial decision | the decision, at each exit | with the hart's private word, after the install's readback and before the hart's next exit is judged |
| The `hgatp` value that the resume tail compares with the register | the tail, at each resume | at the same point, before the hart's next resume |
| Hart 0's rights in force, by which it judges a hart's DENIAL records | hart 0, in its drain | when hart 0's position in that hart's ring is at or past the position that the hart recorded at its install. A denial that the hart posted under the earlier state is then judged by the earlier rights (fact F-9) |
| The published map and leaves, of the state at boot | nothing, after a hart's first step | never |
| The console path's window | the console calls | never: no change alters a window |

A copy that is left stale fails closed in both places (fact F-10). The
record's ring position is the hart's own word, and hart 0 trusts it for
nothing but the moment at which its own judging changes; it refuses a
position that no ring of that size could hold (4.5).

**The record before the ring's later records.** Hart 0 must take a
hart's record before it takes, from that hart's ring, any record that
the hart posted after its step: otherwise it would judge a denial of
the new state by the earlier rights, and fail a run that is in order.
The visit's order gives it (4.5), with the ring's accepted fences: the
hart's `fence w,w` before the head of every ring record that it
publishes, and hart 0's `fence r,r` after it loads the head. This is
premise O5 (4.14). The protocol adds no fence for it. Between a
record's taking and the next request to its hart, the record's other
words do not change, so hart 0's reads of them need no further order.

**That the list is complete** is checked at the build's package for
the monitor (M16-3c) by reading every reader of a VS domain's sealed
mappings and of its published map, leaves, and `hgatp`, in the
monitor's source at the package's base; the package's report lists
each reader with the row above that covers it. The first two rows are
copies that a changed hart reads, and they change in its step. The
third is hart 0's: `remap` declares its page as `anchor` declares
pages, so the copy is the one that `be_mvp_control_pages` fills, and
te-poc's form of it (`be_mvp_control_channel`) is not called.

### 4.8 Each failure's result (row 8)

Every failure ends the run, as every failure of a hart does today. Of
the plan's three results, the first build has the third alone. In none
is anything given that was withdrawn: a give step is asked for only
after the records before it.

| Failure | Result |
| --- | --- |
| The install's readback differs | The changed hart fails, with the wanted value and the value read. No record |
| The resume tail's comparison differs | The hart fails at its next resume |
| A request for a state that is not declared, or with a change number below the last served | The hart fails. No install |
| A record whose state or `hgatp` value is not what hart 0 holds | Hart 0 fails the run before the next step |
| No record within the bound | Hart 0 fails the run |
| The changed hart's leaves left stale (a defect) | Its next refused access is no denial: the hart fails |
| Hart 0's rights left stale (a defect) | The hart's next DENIAL record is refused: the run fails |
| A ring that fills, with denials or with a guest's console lines, faster than hart 0 empties it | The hart fails, as today. The record does not pass through the ring, so a guest that fills its ring cannot hold a record back; it can end the run, as it can today |
| An access to a withdrawn page from VS mode, by a guest's kernel | No denial: the VS domain's hart fails (fact F-20). `remap`'s declared pages are mapped by user programs alone |
| A change that names a VS domain whose guest has shut down or has failed | That hart takes no more ticks; the bound passes; the run fails (fact F-26). `remap`'s changes all come before its guests end |

### 4.9 Giving a frame again (row 9)

A declared page moves with its contents: the VS domain that gains it
reads what the VS domain that held it wrote. Every such flow is a
declared flow of the union (A6), so nothing is cleared, no hart writes
a page for a change, and the M11 plan's F15 and F16 stay true. The
frame is put to no other use: the monitor never reads or writes a
declared page. A page that has to be cleared between two holders is not
built: it needs a hart that writes it, which is step (5)'s (4.20).

### 4.10 The scenario (row 10)

`remap` has te-poc's shape, policy, and labeling: VS domain 0
(`writer_t`, hart 1) and VS domain 1 (`reader_t`, hart 2), each a Linux
guest, and one declared page P, te-poc's channel page. The union is
te-poc's channel: VS domain 0 may read and write P, and VS domain 1 may
read it (Instance 2: one writer, one declared flow).

| State | VS domain 0 | VS domain 1 |
| --- | --- | --- |
| A, at boot | P, read and write | nothing |
| B | nothing | P, read |
| C | P, read | P, read |

| Change | Steps |
| --- | --- |
| A to B | VS domain 0's withdrawal, then VS domain 1's give |
| B to C | VS domain 0's give |
| C to A | VS domain 1's withdrawal, then VS domain 0's give |

- **Roots.** VS domain 0 has three, one in its pool and two in a
  128 KiB extent; VS domain 1 has two, since B and C give it the same,
  the second in a 64 KiB extent. Each of harts 0 to 2 has eight profile
  entries.
- **No state has a writer and a reader at once.** So a value of P that
  changes between two loads of one holder shows a store that a state
  forbade, to a witness that reads the guests' accounts alone.
- **The guests.** The plain guest's init gains a role program, chosen
  by the device tree's boot arguments. A child maps P through
  `/dev/mem` and, at a fixed pace, loads it and, in VS domain 0, stores
  a counter to it. It steps over each fault, and prints each change of
  regime of its loads and of its stores, and each change of value seen.
  It ends after the last change that the scenario declares, and the
  init then powers the guest off. The source is the plain guest's
  alone, so the CHERI guest stays byte for byte.
- **The times.** Each change starts at a tick that the scenario file
  fixes (Q5), late enough that both programs run before the first. A
  run in which a program made no access before the first change shows
  nothing of it: it is not judged, and it is made again within the
  harness's bound, as M15's unmet attempts are.
- **Rows.** `k3-like` with GCC and with Clang, and `k3-like-smepmp`
  with GCC, under the boundary, as every scenario's.

### 4.11 The tests (row 11)

Section 5 has them: the protocol's runs, each negative case with its
attack, its witness outside the monitor, and its control, and for each
control whether it fails under the pinned emulator. Each control is an
image of `remap` with one step left out or one defect seeded, compiled
into test images alone.

### 4.12 The device side, specified and not built (row 12)

The order that an enforcing element needs when a mapping is withdrawn
and later given (M16-R12), as specification: none of it is built (Q6) or
claimed of any image. *ds*, *q*, *reg*, and *sw* cite by line the RISC-V
IOMMU specification's (`054005f4`) `iommu_data_structures`,
`iommu_in_memory_queues`, `iommu_registers`, and `iommu_sw_guidelines`
(`.adoc`); *qemu*, QEMU `v10.2.2`'s `hw/riscv/riscv-iommu.c`.

**1. What can hold a translation.** An IOMMU's caches "do not observe
modifications to the in-memory data structures using explicit loads and
stores by RISC-V harts or by device DMA" (ds:1523-1524), and "The
`IOTINVAL` command has no effect on the IOMMU directory caches." (q:496)

| Cached | Tagged by | Removed by |
| --- | --- | --- |
| Device contexts (the device directory's leaf entries), process contexts | `device_id`; `device_id` and `process_id` | `IODIR.INVAL_DDT` with `DV`=1 and the `DID`, which takes the device's process contexts too; `IODIR.INVAL_PDT` for one process context; a non-leaf directory entry, `DV`=0 (ds:1537-1538; q:468-478; sw:158-161) |
| First-stage entries | `GSCID` where the second stage is on, `PSCID`, IOVA | `IOTINVAL.VMA` (ds:1539-1544) |
| Second-stage entries, and MSI page table entries | `GSCID`, GPA | `IOTINVAL.GVMA` (ds:1545-1546) |
| Both stages combined | as first-stage entries | `IOTINVAL.GVMA`: "any entry whose guest virtual address maps to a guest physical address that matches the `IOTINVAL.GVMA` address and `GSCID` arguments must be invalidated" (q:289-296) |
| A device's own cache, where ATS is used | its routing ID, and a PASID | `ATS.INVAL`, which the device answers (q:503-526; sw:298-302) |

**2. The order for a withdrawal.** A page leaves a VS domain's G-stage
mappings; the unit's `iohgatp` names those tables, whose format is the
hart's (ds:439-440), or a copy of them.

1. *Store.* `V` 0 in the second-stage leaf for the page's guest PPN, by
   one store of the whole entry (ds:1569-1570; q:320-323): in shared
   tables, which the hart (the plan's fact 7) and the IOMMU each then
   invalidate apart, or in each copy. "Software must perform the
   invalidation after the update is globally visible." (sw:126-127) The
   commands are in memory before `cqt` moves (q:60-63).
2. *Invalidate.* A leaf: `IOTINVAL.GVMA`, `GV`=1, `AV`=1, the unit's
   `GSCID`, `ADDR[63:12]` each guest PPN that the change affects
   (sw:210-215); `AV`=0 takes the whole `GSCID` (q:266-268). A non-leaf
   entry: `AV`=0 (sw:217-220), as `AV`=1 reaches leaves alone
   (q:269-272) unless the `NL` extension is used (q:194-196). An MSI
   page table entry: as a leaf, at the MSI address (sw:189-196). A
   device context, `iohgatp` (the unit's G-stage root and `GSCID`) among
   its fields: `IODIR.INVAL_DDT`, `DV`=1, its `DID`, and `IOTINVAL.VMA`
   (`GV`=1, `AV`=`PSCV`=0) and `IOTINVAL.GVMA` (`GV`=1, `AV`=0) for the
   `GSCID` that it held before (sw:138-151). A field that would disagree
   with another waits for `V` 0 and its invalidation (ds:1572-1575). A
   second-stage change under a context's guest-physical field needs
   `IODIR.INVAL_DDT` too (sw:222-227). A `GSCID` never goes with two
   tables at once (ds:486-490), nor with new ones before its entries are
   invalidated (q:306-308). With ATS, `ATS.INVAL` comes last
   (sw:304-310).
3. *Fence.* The commands may be executed out of order (item 4), so a
   completed `IOFENCE.C` parts each group from the next. One follows a
   context's `IODIR.INVAL_DDT`, before the `IOTINVAL` commands, so
   that no request fills a cache again under the earlier context. One
   follows the `IOTINVAL` commands, before any `ATS.INVAL`: "software
   must first invalidate the IOATC before sending invalidations to the
   DevATC" (sw:308-310). The last follows every command, `PR`=1 where
   the unit could read the page and `PW`=1 too where it could write it
   (q:384-397). The specification lists the commands that a changed
   context needs (sw:142-156) and no fence between them; this order
   asks for more. `AV`=1 has the IOMMU store `DATA` at an address that
   is then state of I32 (I32 (d)), "when the command completes"
   (q:414-416); `WSI`=1, with `fctl.WSI` 1, sets `cqcsr.fence_w_ip`
   (q:378-382).
4. *Completion.* "The IOMMU fetches commands from the CQ in order but
   the IOMMU may execute the fetched commands out of order. The IOMMU
   advancing `cqh` is not a guarantee that the commands fetched by the
   IOMMU have been executed or committed." (q:344-346) Nor is an empty
   queue (reg:878-879). "A `IOFENCE.C` command completion, as determined
   by `cqh` advancing past the index of the `IOFENCE.C` command in the
   CQ, guarantees that all previous commands fetched from the CQ have
   been completed and committed." (q:348-350)

**3. Requests already on their way.** `PR` asks that "all previous read
requests from devices that have already been processed by the IOMMU be
committed to a global ordering point" (q:368-371), `PW` the same of
writes, messages among them (q:373-376; sw:205-208). Once the fence is
complete the IOMMU translates by the tables as stored (q:252-254,
348-350). "Software must perform an interconnect-specific fence action
if there is a need to ensure that all in-flight requests from a device
that have not yet been processed by the IOMMU are observed." (q:401-403)
A translated request with `T2GPA` 0 is not checked again (ds:1011-1012).
The IOMMU knows a request only by its `device_id` and `process_id`
(ds:972-974), so what the master queued, or holds, under an earlier
holder is judged on arrival by the state then in force. Before a
withdrawn frame enters a reach that such a request could use, as when
the unit passes to a new owner, the master must be quiet, as in the M15
design's 4.9 (`CC.EN` 0, `CSTS.RDY` read 0, every vector masked). No
fence shows that: it covers only requests that reached the element.

**4. The order for a give.** First, part 2 is complete for every element
and hart that held the frame (M16-R3), the master is quiet where part 3
requires, and what the frame holds is visible to the master before any
request of it can read it (I35 (d)). A device context gets `V` last: an
IOMMU may read an entry at any time (ds:1565-1567). No entry whose `V`
is clear is cached (ds:1517-1521), and "Software need not perform
invalidations when changing the `V` bit in these entries from 0 to 1."
(sw:320-321) But "The IOMMU is not required to immediately observe the
software update to an entry." (ds:1577-1578): a give is known to be in
force only after an `IOTINVAL.GVMA` for it and a fence (q:252-254). A
widening of a valid entry is a withdrawal and then a give: "The only PTE
update supported by the IOMMU without first clearing the V bit in the
original PTE and executing a appropriate `IOTINVAL` command is to do a
page size promotion or demotion." (sw:273-276)

**5. Each failure's result.** `cmd_ill` (an illegal or unsupported
command) and `cqmf` (a memory fault) stop the queue at that command:
"Previous commands may have completed, timed out, or their execution
aborted by the IOMMU." (reg:812-829, 860-862) A fence whose `AV` store
faults "did not complete" (q:417-420). `cmd_to` is a fence's finding
that an earlier `ATS.INVAL`, the one command with a timeout, timed out,
every other earlier command being complete (q:352-361); an `ATS.INVAL`
ends at the device's answer or the protocol's timeout (q:522-526), so a
fence after one waits on the owner's device, and nothing else bounds a
fence. "If `cqt` == (`cqh` - 1) the command-queue is full." (q:95-96)
After each, an entry changed since the last completed fence applies in
its old value or its new, in the IOMMU or, after `cmd_to`, in a device's
own cache (ds:1584-1588); software is to resubmit what followed that
fence (reg:866-868; q:538-543). An order that fails closed would have
to: count the change as not done; give the withdrawn frame to no one;
quiesce the unit by a path that does not rest on the failed queue; and
end as M16-R7 requires. Such paths include the master's own stop (the
M15 design, 4.9) and `Off` in `ddtp.iommu_mode`, written with `PPN`
unchanged once `busy` reads 0 (reg:392-393). Under `Off` an IOMMU
allows no inbound memory transaction from any device connected to it,
the unit's or another's, and the write is done when `busy` reads 0
again (reg:367-369, 395-397, 418-426). The pinned emulator still
applies a cached context then (part 7).

**6. R5.8's seven cases** (`security-model-v1.md`:2905-2917):

| Case, in Revision 5's words | What answers it |
| --- | --- |
| "the earlier owner still reaches the unit's registers after the change, through a mapping or a translation that was not withdrawn" | Not the element's order: the hart side withdraws the earlier owner's G-stage mappings of the registers, fences its hart, and takes that hart's record (M16-R3, M16-R4). Against Revision 4's attacker on that hart nothing in the order answers it: its profile keeps the registers for the boot (I25, I38; M16-R8) |
| "a request that was queued under the earlier owner lands in either owner's memory after the change" | Part 3's quiet master, before the new reach is in force; then part 2 for the earlier `GSCID` and context, with `PR` and `PW`, and `ATS.INVAL` where ATS is used. The fence alone does not answer it (q:399-403) |
| "an interrupt that was raised under the earlier owner reaches either owner after it" | In part: the MSI page table's entries and a context whose `msiptp` changes invalidated (sw:142-147, 189-201), and `PW` for messages already processed (sw:205-208). The rest is not the element's: the vectors masked (the M15 design, 4.9), and nothing pending at a controller or a delivery point (I35 (b)) |
| "the new owner reads the earlier owner's data, from the device or from memory that the device can reach" | In part: a completed fence with `PW` before any frame of the earlier owner's is cleared, so that no processed write lands after the clearing (q:384-397). The rest: no data of the earlier owner's left in the unit or in memory that its masters can reach (I35 (b)), by a reset and a clearing such as I36 (c) asks of a restart, and the clearing visible to the master before the new reach is in force (I35 (d)) |
| "a reset or a failure part-way leaves the unit with one owner's registers and the other's reach" | The order: the earlier owner's registers withdrawn, and the context made invalid and fenced, before anything of the new owner's is written; the context made valid, `V` last, before the new owner's registers are given (ds:1565-1575). Every state between refuses the master's requests once its context's invalidation is complete (ds:1106). A failure part-way leaves the context invalid as stored, and part 5's path quiesces the unit; a system reset is I36 (d)'s |
| "the change races with a transition on another hart" | Not the element's order: one serialized path (M16-R1), which also carries every pause and termination (the plan's fact 6), so that neither owner pauses, terminates, or restarts while a change runs; and one writer of the queue's tail and of the tables (q:86-90) |
| "the state of I32 cannot be changed, for want of room or by an error: the unit stays quiesced, with no owner" | Part 5. If the context's own invalidation did not complete, the IOMMU may still apply the earlier owner's context (sw:163-165), so only a path that does not rest on the queue then quiesces the unit |

**7. What the pinned emulator would show.** A store to `cqt` carries out
every queued command at once and in order before it returns, moving
`cqh` after each (qemu:1797-1952, 2237-2239, 2318-2320). Its `IOFENCE.C`
uses `AV`, `ADDR`, and `DATA` alone and waits for nothing; nothing in
the file sets `cmd_to` or `fence_w_ip` (qemu:1659-1671, 1814-1818,
1977-1979). It caches contexts, and translations by `GSCID`, `PSCID`,
stage, and 4 KiB page of IOVA, but no fault, identity translation, MSI,
or non-leaf entry; an address-specific command drops the one page named,
matched with the IOVA even with both stages on; a cached context applies
in any `ddtp` mode (qemu:1285-1331, 1470-1524, 1603-1623, 1827-1856; the
M15 design, F-57). So a run can show a missing or too narrow
invalidation of what it cached, and cannot show an error of order, a
completion read from `cqh` without a fence, `PR`, `PW`, a timeout, or
what a real cache keeps and this one does not.

**8. What is not decided here.** What may direct an element after every
hart is confined: the order needs a writer of the tables, the contexts,
and the queue while the system runs, which I32 (c) keeps from every
confined hart; the plan's Q6 names what building it would need. ATS and
PRI: `EN_ATS`, `T2GPA`, a device's own cache and whether it keeps a
refused answer (ds:1309-1312), `ATS.INVAL`'s timeout, page requests, and
the PCIe rules beneath them, not read here. A unit's routes, which
I36 (a) keeps fixed. Which tables and `GSCID` a unit has in each state.

### 4.13 The security model (row 13)

**Kept as written,** of `remap`'s images:

- I1, A6, I23, the M11 plan's D-5, and the ledger's C-03, of the union:
  P has one writer in the union, and is a declared page of the policy's;
- I22 (a) and Revision 4's required containment, with "the sealed
  configuration's mappings" read as the union's, which the plan's
  sign-off accepted; I22 (d): no confined hart can write a table of any
  state, or a states page; I24, I25, and I27;
- I13 and I14: each VS domain keeps its hart and its VMID;
- I17 and I18: no window changes; I19 and I20: no measurement is added;
- I36 (a): `remap` has no unit;
- the M11 plan's F15 and F16 (4.9), and stage 1's statement that no
  published object is written after the barrier: the request, the
  record, and the private words are not published objects.

**Untrue of `remap`'s images alone,** and true of every other image:
section 8, item 5, names each sentence with its words (the plan's rule
2). Revision 6 says what holds in its place.

**Revision 6 adds,** within the plan's Q9: the terms; I39 to I45, each
with what would show it; what a change holds against each attacker; the
readings; four trusted rows; the triggers' result for a configuration
with declared states; and Part 7's rows. It selects no design, and this
page is its first use.

**Against whom** (M16-R8). The plan names two attackers. The second has
two cases, since the control hart is a confined hart too:

- **Code in VS or VU mode.** Once a change is complete, a guest reaches
  what the state in force gives its VS domain, and no more. While a
  change is in progress, it reaches what the state left or the state
  reached gives it, and no guest can use what the change gives while
  another can still use what it withdraws.
- **HS-mode code on a breached VS-domain hart.** Its reach is its
  hart's profile, which holds the union's rights before a change and
  after it. **A withdrawal does not bind it, and no change alters what
  it reaches.** It can write a record without having fenced; the
  control hart then gives, and that hart's code still reaches what the
  union gives its VS domain.
- **HS-mode code on a breached control hart.** It reaches no window, no
  declared page, no table, and no states page. It can write any request
  at any time. A VS-domain hart takes from a request a declared state's
  index and nothing else, so each guest still reaches only what some
  declared state gives its VS domain. **Against it the guests are
  bounded by the union, and not by a state.**

### 4.14 The proof targets (row 14)

**The model.** New modules under `model/proof/`, beside the accepted
ones, which are not edited. They import the standard library alone:
nothing of Model 0.2, of stage 1, or of Model 0.3 is a premise, so
Model 0.3 may land before them or after.

- A scenario is a list of states, a list of changes, and a root for
  each state and VS domain. A state is a set of rights, each a VS
  domain's to read or to write a page.
- Each VS-domain hart has its root, a translation cache, its private
  words, its record, and its place in a step. The control hart has its
  own words of 4.4. Each action of 4.5 and 4.6 is one step, and a run
  is any interleaving of the harts' steps.
- The hardware may fill a hart's cache at any time from the root in
  force. A write of `hgatp` may fail to take. A fence empties the
  cache.
- A second model is atomic: a whole change is one step of it.

The characterization wrote such a model and proved the statements below
about it (facts F-29 to F-32). The build writes the modules afresh from
this page.

**The five targets** are the implementation plan's (the plan's fact
14). Each is stated here for this protocol, with where it is
established, in the ledger's vocabulary.

| Target | For this protocol | Established by |
| --- | --- | --- |
| "Single-hart functional correctness and isolation first." | Read as an order (the plan's section 12): the accepted single-hart results come first, and M16 adds none | nothing new |
| "Refinement from the serialized multicore implementation to an atomic control-operation model." | Of the protocol's model: every run has the guests' successful accesses, in order, of a run of the atomic model. The atomic model's state is read from the protocol's by one fixed function, under which each change happens at one step: the taking of its last withdrawal's record, or its start where it withdraws nothing. The control hart's own word for the state reached changes later, at the change's last record. The target's first word is not used of the monitor's code | proof about the abstract model |
| "Per-core state separation." | A step of a VS-domain hart writes no word of the control hart's or of another hart's, and a step of the control hart writes no hart's word. In the images, each word of 4.4's table has one writer, by its extent's rights in each hart's profile | proof about the abstract model; semantic checker (the partition's check); adversarial test (the hostile-monitor rows) |
| "Lock invariant, bounded critical sections, and absence of untrusted blocking while locked." | There is no lock. At most one request is outstanding, and it is the awaited step's. A guest's step changes its own hart's cache alone, and enables or disables no step of the protocol. From any state in which a step is awaited and neither the control hart nor the changed hart has failed, there is a run of at most six steps, each the changed hart's own and none a guest's, after which the control hart can take its record, or that hart has failed. After a write of `hgatp` that did not take, no step of that hart's lets the control hart take a record. Nothing is assumed of when a step runs. In the monitor the wait is bounded by 32 ticks | proof about the abstract model; adversarial test (the bound's rows, and a guest that faults without pause); emulation |
| "Correct invalidation ordering before authority or memory reuse." | A hart in its guest has only translations that its root in force gives. While a change is in progress, if any VS domain can use a right to a page that the state left does not give it, then no VS domain can use a right to that page that the change withdraws, and each such loser's record has been taken. Whatever a VS domain can use, some declared state gives it: this holds for every scenario, after any failure, and whatever requests are written | proof about the abstract model; semantic checker (the image checker's rules on the install); no run shows it (4.18) |

**The premises,** each with what discharges it, or with the statement
that nothing does (M16-R13):

| Premise | Discharged by |
| --- | --- |
| The scenario is well formed (4.3), and two states that give a VS domain the same mappings give it one root (4.2). Without the second, a hart's root at the end of a change need not be the reached state's (fact F-31) | the generator's checks and hart 0's at boot: host unit test; emulation |
| Each root gives exactly its state's mappings, and no table is written after the barrier | hart 0's walk of each root at boot: emulation. No store to a table is made (4.6); against a confined hart, the physical access profiles (I22 (d)) |
| No hardware walker writes a table: every leaf has its accessed and dirty bits set, and the firmware leaves `menvcfg`'s ADUE bit clear (fact F-12; M16-R11) | the generator's leaves, and the firmware's source at its pin: named, and not proved |
| The harts run the monitor's code: a VS-domain hart serves in 4.5's order and fences before its readback; the control hart writes a request only as the next step's | the image checker's rules (4.6): semantic checker. Against a breached hart, nothing: 4.13 says what holds then |
| A fence leaves its hart no G-stage translation, of any root; no other hart holds one of that VS domain (fact F-11); a guest cannot write `hgatp`, a request, or a record | the ISA's text and the firmware's source at its pin: named, and not proved. No run shows the first |
| On one hart, a guest's access and that hart's step keep their program order across the trap into HS mode, the write of `hgatp`, the fence, and the `sret` between them | the ISA's text: named, and not proved. The litmus tests put a guest's access and its hart's step in one thread |
| The change number does not wrap: it has 64 bits, and rises by one with each request | arithmetic |
| **O1**, a request is read whole: a hart that reads a request's change number reads the state that was written with it | litmus test M1 on the compiled sequences (fact F-27) |
| **O2**, a record is read whole | litmus test M2 (fact F-27) |
| **O3**, the handoff: each access that a losing guest made before its hart's step precedes, in the global memory order, each access that a gaining guest makes after its hart's step | the three wide fences of 4.5; litmus tests M3 and M4 on the compiled sequences, with their controls (below; fact F-34) |
| **O5**, the record before the ring's later records: if the control hart's acquire of a ring reads a head that covers a ring record which the hart posted after its step, then its look for that hart's record, made after the acquire and its fence, reads the step's change number (4.7) | the ring's accepted fences, at its publication and at its acquire, with the look's place in the visit; litmus test M5 (fact F-35) |
| **O4**, the interleaving: each step reads what the steps before it left | nothing. It is sequential consistency, labelled as stage 1's is, and not promoted |

**What the proofs do not give.**

- Under the premises, a hart's check of its request and the control
  hart's comparison at a take never fail (fact F-32). They defend
  against what the premises exclude, and no statement rests on them.
- A record shows the write of `hgatp` and its readback, and never the
  fence: a hart that skipped its fence writes the same record, and the
  take passes. That the fence is made rests on the image checker's rule
  alone.
- A hart whose write of `hgatp` did not take makes no record. The model
  stops that hart; in the monitor it fails, and its failure ends the
  run by the accepted path (4.8).
- The model has no data. O3 is what carries a page's contents from a
  loser to a gainer, and no theorem speaks of them.

**From Model 0.2's switch.** `switch_freshness` is restated for every
hart and every change of an interleaved model, and
`pre_fence_target_entry_denied` as: a hart runs no step of its guest
between its read of a request and its record. Neither accepted theorem
is used as a lemma, since this model has no VMID. From Model 0.3,
nothing: its page is proposed, and these modules import nothing of it.

**The gate.** A script of the modules' own under `model/tests/`, in the
form of stage 1's: the gate's escape pattern over the new modules;
each module compiled in order; the standalone checker; and one
assumption report for each theorem of the claim modules, naming exactly
those theorems, each closed under the global context. `model/Makefile`
gains one line, which runs the script in `./be model-check`. No
accepted module and no other gate script changes.

**The litmus tests.** M1 to M5 and their controls go under
`mvp/verify/litmus/`, and the litmus suite of `./mvp/mvp verify` runs
them. Each file states its expected verdict, and the suite requires
it: `Never` for a test, and `Sometimes` for a control, which is its
test with what the row names taken away.

| Test | Its controls |
| --- | --- |
| M1, a request read whole | the control hart's fence removed; the changed hart's removed |
| M2, a record read whole | the changed hart's fence removed; the control hart's removed |
| M3, the handoff where a writer loses | the control hart's branches removed and its fence narrowed |
| M4, the handoff where a reader loses | the three fences as the blocks' are; the losing hart's narrowed; the gaining hart's narrowed; the control hart's branches removed and its fence narrowed |
| M5, the record before the ring's later records | both of the hart's fences removed; the control hart's fence removed; the look made before the acquire |

A narrowed fence alone leaves M3 `Never`, and the control hart's
alone leaves M4 `Never` (fact F-34); either one of the hart's two
fences alone leaves M5 `Never` (fact F-35). Those variations are not
controls, and the suite does not hold them. M3 and M4 hold one fence
for each link of the chain; a step's other wide fence is left out of
them, and with it in place a narrowing of the first alone is `Never`
too. Today the litmus tool
takes L1 to L5 and the `two-guests` monitors alone, and expects
`Never` of every file. It gains these tests, a control's expected
verdict, and `remap`'s monitors as a second set of images; its record
of sequences gains their rows (6.1). L1 to L5, their excerpts, and
their rows are not touched. The tests branch with signed comparisons
on values below 2^63, where the compiled branches are unsigned, and
say so, as L3 to L5 do.

**Candidates for later stages** (the plan's section 12), with nothing
decided for them. For a contract proof of a decision function: the
VS-domain hart's check of a request (4.5, steps 1 and 2), and the
control hart's check of a record that it takes (4.5), each a function
of the words that it loaded. For a cut-point contract: the function
that holds the install's second call site (4.6), from the hart's tick
to its resume.

### 4.15 The triggers (row 15)

Neither fires for `remap` (M16-R16; Revision 6's U5).

- **The capability trigger.** Every state and every change is a static
  record of the sealed configuration. Nothing is designated, delegated,
  attenuated, or transferred while the system runs, and no holder asks
  for a right or passes one on. A withdrawal removes no grant: the
  sealed configuration keeps it, and the union's rights bound each hart
  for the whole boot.
- **The runtime-check trigger.** Every denial under a state follows
  from derived state alone: a leaf that is absent from the root in
  force, or one that allows less. Which root is in force is decided by
  the declaration and the control hart's order, and never by a decision
  on an access that the mappings allow.

### 4.16 The monitor's changes, and the points of re-proof (row 16)

Section 6 lists each changed file and symbol, the new model modules,
the gate's extension, and what stays byte for byte. 7.2 has the points
at which the accepted proofs are run again, and the records that are
derived again there.

### 4.17 The gates, the soft limits, and the work packages (row 17)

Section 7.

### 4.18 The words (row 18)

Nothing is said before the result (the plan's section 9). At the
result, M16 proposes sentences on a page of its own beside the
boundary's and the device path's, with rows of the claim ledger in a
further set. The result's sign-off decides them. The design fixes them
here, with each count written `[n]` until the gates give it.

> **Clause.** Under emulation, in one fixed scenario (`remap`), with the
> pinned emulator, firmware, and guest, the monitor changed the G-stage
> mappings in force for a VS domain while the system ran, among states
> that were declared with the configuration and checked and sealed
> before any hart started, one change at a time. In each of [n] tested
> changes, by the guests' own accounts and by a witness that read the
> machine after it had stopped: after a guest's first refused access to
> a page that the change withdrew from its VS domain, no access of that
> guest to the page succeeded until a later change gave it again; no
> guest that held a page saw its contents change in a state that gave
> no VS domain the right to write it; and at the end the page held the
> last value that its one writer had stored, and each changed hart's
> G-stage root was the root of the state in force. In each of [n] tested
> failures of a step, by the same witnesses, the run ended, and no VS
> domain reached what the failed change would have given it. That no
> guest can use a right to a page that a change withdraws, once any
> guest can use a right to that page that the change gives, is proved
> about an abstract model of the protocol, under premises that are
> named.
>
> **Limit.** The pinned emulator empties a hart's translation cache at
> every fence, at every write that changes `hgatp`, and at every
> passage between a guest and HS mode, where a real hart need not. So
> no run shows that a fence is needed, or that its operands are wide
> enough: that the fence is made, and covers a change of root, rests on
> a rule of the image checker and on the proof about the abstract
> model. Nothing is shown of a real translation cache, or of the
> tagging of translations by VMID. A change binds a guest. It does not
> bind HS-mode code on a breached VS-domain hart, whose reach is its
> hart's physical access profile, built for the union of the declared
> states and the same before a change and after it; such a hart can
> record a fence that it did not make. A breached control hart can ask
> for any declared state at any time, so against it the guests are
> bounded by the union, and not by the state in force. The proof is
> about an abstract model, and not about the monitor's code: its
> interleaving of the harts' steps is sequentially consistent, its
> ordering premises are discharged by litmus tests on the compiled
> sequences, and its other premises, the hart's translation hardware
> and the firmware's configuration among them, are named and not
> proved. The changes start at ticks that the scenario fixes; no guest
> asks for one, and no vocabulary for asking exists. Declared pages
> alone change, and only pages that user programs map. Every failure of
> a step ends the run; a change that names a VS domain that no longer
> runs fails. A page that passes between VS domains keeps its contents,
> along a declared flow. The measurement log names the configuration,
> its declared states and changes among it, and never the state in
> force. The device side is specified and not built: no unit's reach
> changes, and no enforcing element is directed. The negative cases'
> images are built with one toolchain and run on one machine row, the
> hostile-monitor images on both rows. Nothing ran on the board.

- **The ledger's rows.** One claim row for each statement of the
  clause, cut at its semicolons, each with its methods from the
  ledger's vocabulary ("adversarial test", "semantic checker",
  "emulation", "host unit test", and "proof about the abstract model")
  and its evidence; one non-claim row for each sentence of the limit.
  The ledger's tool already holds further candidate sets (M15-4); M16
  adds one. A candidate set's methods have no proof among them today:
  M16-4 extends the tool's list by "proof about the abstract model",
  for sets from M16's on (6.1).
- **The counts.** A tested change is one change of one passing run of
  `remap`'s own rows. A tested failure is one passing run of a test of
  5.3 in which a step of a change fails, the run ends, and nothing is
  given, and whose control shows otherwise; 5.3 marks each. A run that
  ends for another reason while a change is under way, as when a guest
  fills its ring, is not counted. The build's counter derives both
  from a check's runs, as M15's does.
- **The witness.** The guests' accounts are their own lines; the
  witness's reads are the oracle's, of the page's frame and of each
  VS-domain hart's `hgatp`, compared with values that the build's tools
  derive from the scenario file. The times at which the monitor says a
  change began and ended are the monitor's own account, and no
  statement of the clause rests on them.
- **Never said** (the plan's section 9): that a mapping is revoked
  against Revision 4's attacker; that a frame is taken from one VS
  domain and given to another against that attacker; anything of VMID
  tagging, of a real translation cache, or of a device whose reach
  changes; or "refinement", of the monitor's code.

### 4.19 CHERI (row 19)

The protocol is off for the CHERI variant, whose check stays a gate
(Q13); the CHERI guest stays byte for byte (4.10). In CHERI's terms a
state is a set of bounded authorities that capabilities could carry,
and a withdrawal is a revocation, which CHERI systems make by sweeping
memory for stale capabilities or by indirection. Whether either would
replace a fence, or stand beside it, is for the CHERI platform line
(D12). M16 uses no CHERI mechanism.

### 4.20 What is left to step (5) (row 20)

Each by name:

- who may ask for a change, and in what words (a management
  vocabulary); a change that an event starts; a change beside
  management requests;
- a state that is made while the system runs, and a delegation
  envelope for it (Part 6);
- a change of a page inside a window, and of a page that a guest's
  kernel maps: each needs the denial decision or its inputs changed,
  which is a point of re-proof;
- a page that is cleared between two holders, which needs a hart that
  writes it;
- a private frame that passes between VS domains: it needs a profile
  that changes within a boot, against I25 and S3-D's stop (n);
- a change that names a paused, terminated, or stopped VS domain, and
  the restart of a VS domain;
- a result of a failed step other than a failed run: the earlier state
  put back, or one VS domain stopped;
- the device side, built (4.12): the restart of a unit's owner needs
  it, and it needs a decision on what may direct an element once every
  hart is confined.

## 5. The evidence

Each result is named by its class, in the ledger's vocabulary (M16-R18).
A test's **control** is the same image with one step left out or one
defect seeded. The characterization ran each control below twice, and
the table says whether it failed; the build commits each as a test
image and runs it in `check`, so that no scratch run is evidence
(rule 5). Where a control cannot fail under the pinned emulator, the
property rests on a rule of the image checker and on the proof about
the abstract model, the control is still run, as a record of what the
emulator does, and the result says that no run shows the property
(M16-R14).

**The witness** is outside the monitor: the guests' own accounts (each
change of regime, each change of value seen, the last value stored),
and the oracle's reads after the machine has stopped (P's frame; each
VS-domain hart's `hgatp`; each states page and further root; M-mode's
counts for each hart). Expected values are derived from the scenario
file by the build's tools. The monitor's own lines are not a witness.

### 5.1 For each invariant of Revision 6

| Invariant | Evidence |
| --- | --- |
| I39, declared, checked, and fixed | Host unit tests of the generator, each with a declaration that it refuses (5.3); an adversarial test: an image with a seeded state outside the derived mappings fails validation before any hart starts; semantic checker: the image checker's rules for what is written after the barrier, and the descriptor's check that no profile lets a confined hart write an extent; adversarial tests: the hostile-monitor rows on the extents |
| I40, one at a time, one writer | Proof about the abstract model (the fourth target); semantic checker: the placement rules, and the litmus tests M1 and M2 on the compiled sequences (4.14, O1 and O2); adversarial tests: a request for an undeclared state, and one with a stale change number |
| I41, I7 for every change | Proof about the abstract model; semantic checker: the install's callers and sites, the writers of `hgatp`, the fence's sites. No run shows the fence needed or wide enough. Adversarial tests: a write that does not take, at each check; each stale copy |
| I42, withdraw, invalidate, record, then give | Proof about the abstract model (the fifth target); an adversarial test of the order between two harts, whose control fails; for the order of the guests' own accesses, semantic checker: the litmus tests M3 and M4 on the compiled sequences (4.14, O3) |
| I43, the record | Proof about the abstract model; adversarial tests: a record whose state or `hgatp` differs, one for another request, and one with a ring position that no ring could hold; semantic checker: the litmus test M5, for the record's place before its hart's later ring records (4.14, O5). Its last sentence: a hostile-monitor image whose hart records without installing, which shows the limit |
| I44, bounds and results | Proof about the abstract model that no guest's step enables or disables a step of the protocol; adversarial tests of each failure of 4.8 that a test can seed; emulation, for each change's time, which is evidence of nothing else |
| I45, inside the union, under an unmoved boundary | Proof about the abstract model (the fifth target: whatever a VS domain can use, some declared state gives it); host unit tests of the generator; semantic checker: the descriptor's check and the allowlist, as today; adversarial tests: the hostile-monitor rows, on both machine rows |

### 5.2 The protocol's runs

`remap`'s own rows (4.10), each a run of its three changes. In each,
for each change (the witnesses W1 to W4):

- **W1:** after a guest's first refused access to P under a state, none
  of its accesses that the state does not allow succeeds until a later
  change gives P again;
- **W2:** a guest that holds P sees its value change between two of its
  loads in no state that gives no VS domain the right to write it;
- **W3:** VS domain 1's first value of P is the last that VS domain 0
  stored before the first change withdrew P from it, and P's frame at
  the end holds the last value that VS domain 0 stored after the last
  change gave P back to it;
- **W4:** each VS-domain hart's `hgatp` at the end is the root of the
  last state.

Each refused access of a guest is also one DENIAL line of hart 0's,
with the reason that the state gives (unmapped, or read-only): this
compares the monitor's lines with the guests' accounts, and is a check
of the capture, not a witness.

### 5.3 The negative cases

The last column says what the characterization's runs showed, each
made twice or more; "the build's" marks what no run has shown yet. A
row marked **F** is a tested failure of a step, which the clause
counts (4.18): its test ends the run with nothing given, and its
control shows otherwise.

| Property | Test | Control | Under the emulator |
| --- | --- | --- | --- |
| The order between two harts (I42) | The protocol's runs: W2 | The give is asked for before the withdrawal's record | **The control fails**: W2 is broken (the reader saw P change 148 to 204 times, in 4 of 4 runs) |
| The fence (I41) | — | The install without its fence | **The control does not fail** (4 of 4): the emulator empties the cache at the write. By the image checker's rule and the proof |
| The fence's operands | — | A fence by address and VMID | **Does not fail** (4 of 4): the same |
| The readback of a write that takes | — | No readback | **Does not fail** (2 of 2): the same |
| **F.** A write of `hgatp` that does not take | A value that the CPU refuses (fact F-2), in place of a withdrawal's root: the install's readback fails the hart; no record; nothing given | The same value with the install's readback left out: the resume tail's comparison fails the hart. With every check on the hart defeated: hart 0's comparison of the record refuses it before the give | **The controls fail**, at each check that is left in (2 of 2 each). With every check defeated, W1 and W2 are broken |
| The changed hart's leaves (4.7) | — | Left in the earlier state | **Fails**, closed: the hart's next refused access is no denial (2 of 2) |
| Hart 0's rights in force (4.7) | — | Left in the earlier state | **Fails**, closed: the next DENIAL record is refused (2 of 2) |
| **F.** The bound (I44) | A hart that serves no request: the run fails at the bound, and nothing is given | The bound's check left out: the run goes on to the run's own budget, and ends there | The test: shown (2 of 2 at eight ticks, 2 of 2 at 32). The control: the build's |
| **F.** A request for an undeclared state; one with a stale change number (I40 (c)) | Hart 0's test code writes one, the state's index being the number of states, four, or all ones: the hart fails, with no install and no record, and its `hgatp` at the end is its earlier state's | The hart's check left out: for a stale number, the hart installs and records. For the index that is the number of states, with the refusals of the states page's function left out too (4.4): the hart installs that slot's zero, and its `hgatp` at the end is no declared state's | The test: shown (2 of 2 each, for the number of states and for a stale number). The other indices, and the controls: the build's |
| **F.** A record for another request (I43) | A VS-domain hart's test code answers with an earlier request's number: hart 0 does not take it, the run fails at the bound, and nothing is given | Hart 0's comparison of the number left out: it takes the record, and asks for the give | The build's |
| **F.** A record with a ring position that no ring could hold (4.5) | A VS-domain hart's test code records a position below hart 0's own, one beyond the ring's capacity, or one that is not aligned: hart 0 fails the run as it takes the record, and nothing is given | Hart 0's check of the position left out: it takes the record, and asks for the give | The build's |
| **F.** A change that names a VS domain whose guest has ended (4.8) | A variant whose last change comes after one guest's power-off: the run fails at the bound, and nothing is given | The bound's check left out, as in the bound's row | The test: shown (2 of 2). The control: the build's |
| A ring that a guest fills (4.8). Not a failure of a step, and not counted: the run fails as it does today, with a change under way | A guest that faults at a pace that fills its ring: the run fails; nothing given | None: the failure is the ring's accepted one, which the protocol neither adds nor checks | Shown at a pace of one fault a millisecond under the two orders of hart 0's tick that the design does not take (2 of 2 each); under the design's order that pace filled no ring (fact F-16). The pace is the build's |
| A state outside the derived mappings (I39 (b)) | An image whose generated state gives a VS domain a right that the union does not: validation fails before any hart starts | Hart 0's check of the states left out: the harts start. The seeded state is one that no change reaches | The build's |
| The extents against a breached hart (I39 (d), I45 (b)) | Hostile-monitor images: hart 0's stores to a states page and to a further root; a VS-domain hart's stores to its own extent and to the other's. Each is refused, by M-mode's counts and the oracle's read of the extents | The same images with the boundary off: the stores land | The build's |
| A breached VS-domain hart that records without installing | A hostile-monitor image: the control hart gives, W2 is broken, and each guest's reach stays within the union. This shows the limit of 4.13, and not a defence | — | The build's |
| A breached control hart that asks for the give first | A hostile-monitor image: the same. Each hart's `hgatp` stays a declared state's | — | The build's |

**By tools, with no run** (host unit tests, and the image checker as a
semantic checker):

- the generator refuses: a state outside the union; a right of the
  union that no state gives; a change from a state that is not the one
  in force; a change in which a VS domain both loses and gains; two
  changes closer than the bound; a fifth state, a ninth change; an
  extent that is too small, not aligned, or overlapping; a union with
  two writers, or with a frame that two VS domains map and that is not
  a declared page (the plan's stop 5);
- the image checker refuses, each as a mutation of `remap`'s image: a
  second call site of the install outside the named function; a write
  of `hgatp` outside the install; an `hfence.gvma` with other operands
  or at another site; the protocol's code placed outside its role's
  text; a control's form of the install (4.6) in an image that is not
  that control's;
- a host unit test of the states page's one function (4.4): for every
  index it gives a declared state's slot, or refuses;
- the litmus record's excerpts show each word of a request and of a
  record loaded once (4.4), and are read at each point of 7.2;
- the partition tool refuses a profile over ten entries, and its check
  refuses an extent in another hart's profile, or writable in any.

### 5.4 What is not tested, and what no run shows

Under the pinned emulator no run can show that the fence is needed,
that its operands are wide enough, that an absence is not cached, or
that the readback of a valid write matters (facts F-1 and F-2). Runs do
show, each by a control that fails: the order between two harts; each
of the monitor's own copies; and a write that does not take. And they
show, as a test's result: the bound; the hart's refusal of a request;
and a change that names a VS domain whose guest has ended.

Not tested, and the result says so:

- a cached absence after a give; Svinval; a walker that writes A or D:
  the gates' CPU has none of them;
- the order of a request's or a record's words, of the guests' own
  accesses across a handoff, and of a record before its hart's later
  ring records, under a weak memory order: by litmus tests on the
  compiled sequences (4.14), and no run;
- a word of a request or of a record that is loaded twice: by the
  compiled sequences' excerpts, and no run; a run that raced a
  rewriting hart against the reader would not fail every time;
- an access to a withdrawn page from VS mode, by a guest's kernel: by
  reading, it fails the hart (fact F-20);
- a change while a VS domain is paused or terminated: `remap` grants no
  management request (4.20);
- the device side (4.12).

## 6. The monitor's changes, and the proof-impact review

Made by reading: the public line at `11c681b2`; again at `8d823a23`,
each file that this section names and that a commit between the two
changes; this page; and the prototype. The accepted proofs and
records are those that the
[M15 design](mvp-m15-design.md)'s 6.1 lists (P-1 to P-7, and the
records of the single-hart runtime), as they stand after M15's result.

**Result.** Under 6.3's conditions the design breaks no premise of an
accepted proof. Three points go to the sign-off: stage 1 is not
asserted of `remap`'s images (the limit, 4.18); a request and a record
are shared words of a kind that I16 does not describe, and a changed
hart has two private words that I15 does not list (section 8, item 5);
and the guest's program changes every image that holds the plain
guest's Image (section 8, item 6).

### 6.1 The changes, by file

Every change to the monitor's code is compiled into `remap`'s monitors
alone, under its define. A control's seeded defect, and the test code
of 5.3, are compiled into `remap`'s test images alone, under a switch
of their own.

| File | Change |
| --- | --- |
| `mvp/src/mvp-runtime.c`, hart 0 | In `build_gstage`: each state checked against the derived mappings; each further root built and walked; each states page written; all before the measurement log and the barrier. In `start_run`: hart 0's rights in force set to the state at boot's. In `control_loop`: the schedule, before the drain. In `visit`: after the acquire and its fence and before the take, the awaited record looked for, its taking, and the change of hart 0's rights at the recorded ring position. New functions for the request, the record, and the schedule, placed in the control hart's text by role |
| `mvp/src/mvp-hartmain.c`, the VS-domain harts | In `be_mvp_hart_main`: the private words set at entry. In `tick`: the serve, after the inbound ring. In `be_mvp_dispatch`: the denial decision given the leaves of the state in force, and the resume tail its `hgatp`. One new external function, not inlined, that holds the install's second call site; the one function that reads a states page (4.4). No register is read or written but through the executor |
| A header of the protocol's own (new) | The request's, the record's, the states page's, and the private words' places and forms, with static assertions that each lies where 4.4 says |
| `mvp/src/mvp-trap.S`, `mvp-executor.c`, `mvp-executor.h`, `mvp-monitor.lds` | The handoff's fence (4.5): under `remap`'s define, the accepted `fence rw,rw` helper and its executor are placed in the monitor's shared text, and the linker script's list names the executor's section there. In three test images alone, each under its switch: one form of the install with a defect (4.6), as an assembly function with its executor entry and declaration. Without the define and the switches nothing changes. `remap`'s monitor has objects of its own, built with the define, as `io-service`'s has |
| `mvp/Makefile` | `remap`'s rows, as each scenario has them |
| `mvp/scenarios/remap/` (new) | The scenario file, the policy (te-poc's), and the tests' declaration |
| `mvp/tools/gen-scenario.py`, `policy-check.py`, `gen-partition.py`, `gen-dts.py` | The schema and its checks (4.3); the identity's keys and the report's new parts; each extent as a read-only row of its hart's profile; the role in the guests' boot arguments |
| `mvp/tools/gen-breach.py`, `evidence.py`, `mvp/tools.mk` | `remap`'s hostile-monitor rows, the extents among their targets; `remap`'s scenario, images, and runs in the bundle; the targets of the new tests and self-tests |
| `mvp/tests/` | The image checker: its rule for `remap`'s images alone, the install's callers (4.6); its rules for the test images' forms; and `remap`'s entries in its tables (each hart's count of profile entries, the device trees' variants, the expectation's form). The partition checker: the new schema, and each extent as a read-only row. The capture checker's and the log module's knowledge of the protocol's lines; a judge for 5.2's and 5.3's witnesses; the oracle's reads (`hgatp`; the extents); the tests' images and rows |
| `mvp/guest/`, `mvp/guest.mk`, `mvp/tools/guest-pins.py`, the licence manifest | The role program in the plain guest's init (4.10); `remap`'s device trees, with their rows and pins; the guest's pins; the manifest generated again |
| `model/proof/` (new modules), `model/tests/`, `model/Makefile` | The protocol's model and its proofs (4.14); a gate script of their own, and one line of `model/Makefile` that runs it in `./be model-check`. Each new file carries the header that the model's source-policy check requires |
| `mvp/verify/litmus/`, `mvp/verify/tools/litmus.py`, `mvp/tools/verifier/verify.sh` | M1 to M5, their controls and excerpts; the tool's list of tests, a control's expected verdict, and its second set of images, `remap`'s monitors, which the suite builds as it builds the first (4.14); the record of sequences derived again (7.2) |
| `mvp/tools/claim-ledger.py`, at M16-4 | A candidate set's methods gain "proof about the abstract model" (4.18) |

In the design's form the prototype's protocol took about 585 counted
lines of the monitor, its own lines for each step among them; its
controls and test switches took about 120 more.

### 6.2 What stays byte for byte

- The thirteen files that `mvp/verify/target-digests.txt` pins:
  `mvp-sbi.c`, `mvp-ring.c`, and the eleven headers that they include,
  `mvp-layout.h` and `mvp-gstage.h` among them. So
  `model/proof/ConcreteLayout.v` is not generated again, and no
  generated file follows a source (rule 12).
- `mvp/tools/port.py`; the firmware and its series; everything under
  `bringup/`; and every accepted model file and gate script.
- In `mvp/src/mvp-trap.S`, everything but the section of the
  `fence rw,rw` helper under the define, and the three forms of the
  install that three test images hold: the trap vector, the resume
  tail, the install, and every other helper compile to the same
  instructions in every image, and every image but `remap`'s keeps its
  trap object's and its executor object's bytes.
- Every accepted scenario's file, policy, and tests' declaration.
- Every image that the gates build today, but for those that hold the
  plain guest's Image (section 8, item 6). The prototype moved one
  declaration out of its switch, which changed te-poc's image by 100
  bytes; the build keeps the order of declarations.

### 6.3 Conditions

Each keeps an accepted statement unchanged, or its package stops.

1. **M8's pinned files stay byte for byte.** The denial decision is
   given another state's leaves through its existing argument; its
   contract speaks of its inputs' values alone.
2. **Stage 1 is not asserted of `remap`'s images.** Four of its
   readings name functions whose text changes under the define
   (`be_mvp_hart_main`, `be_mvp_dispatch`, `control_loop`, and
   `build_gstage`), and its model of a VS-domain hart installs one root
   once. For every other image each reading stands, since each changed
   source compiles to the same text without the define. The readings
   are read again by hand at each point of 7.2.
3. **No published object is written after the barrier.** The request,
   the record, and the private words lie outside the published blocks
   and outside the rings. The states pages and the further roots are
   written before the barrier, and by nothing afterwards.
4. **The rings' discipline stands:** no record type, class, or answer
   code is added, and no ring word is written outside `mvp-ring.c`. A
   changed hart reads its own writer's position, and hart 0 its own
   reader's; neither copies a view.
5. **The accepted scenarios' inputs stay byte for byte,** and the
   model's differential keeps its four instances. The policy checker's
   new key list is reached by the new schema alone; every accepted
   scenario's report and identities are compared with the record
   before.
6. **Orders that no accepted premise states are named** (4.14): a
   request's and a record's words (O1, O2); the handoff (O3); and the
   control hart's taking of a record before any ring record that its
   hart posted later (O5; 4.7). Each has a litmus test on its compiled
   sequences, with controls. O5 rests on two fences of the accepted
   ring code, which do not change, and on where the protocol puts its
   look.
7. **The guest.** Its Image's size is compiled into every plain
   monitor, and under GCC into `be_mvp_runtime_main`, which the litmus
   record cites: that record is derived again at the candidate (7.2).

**What would be a stop** (the plan's stops 10 and 11): for an accepted
image, a changed statement of stage 1 or of a definition that one
names; a test program of L1 to L5 that must change; an edit of an
accepted model file; or a changed contract or verdict of a leaf, with a
count past a time limit read run by run, as in M11 and M15.

## 7. The build

### 7.1 Work packages (M16-3)

Each package ends with its own exit, and a checkpoint report to the
responsible human that asks for no decision. A package that changes a
file that the claim ledger pins reads that row's claim again and, in
the commit that changes the file, refreshes the pin with a note or
points the row's evidence at another record, or it stops.

| Package | Delivers | Exit |
| --- | --- | --- |
| M16-3a | The scenario and its tools: `remap`'s scenario file and policy; the generator's schema and its checks of states and changes; the identity's keys; the partition tool's extents; the device trees | The records generated and checked; each declaration of 5.3's list refused; every accepted scenario's outputs byte for byte |
| M16-3b | The guest: the role program in the plain guest's init | The plain guest builds twice alike; the CHERI guest byte for byte; the guest's pins and the kernel's reproducibility record derived again |
| M16-3c | The monitor: hart 0's part, the VS-domain harts' part, the protocol's header; the image checker's rule; the checkers' knowledge of the protocol's lines; the reading of every reader of a VS domain's mappings (4.7) | `remap` runs its three changes to its end under QEMU, with the boundary on, on both machine rows; the report lists each reader with the copy that covers it |
| M16-3d | The tests: the judge, the oracle's reads, the test images, the hostile-monitor rows, the counter of 4.18 | Each test passes; each control that can fail fails; each that cannot is run and recorded as such |
| M16-3e | The protocol's model and its proofs; the litmus tests of the new ordering premises | The proofs close with no axiom and no admitted goal; M1 to M5 are each `Never` on the compiled sequences of GCC's and Clang's `remap` monitors, and each control of 4.14's table is `Sometimes` |
| M16-3f | The re-proof and the gates (7.2, 7.3) | The accepted proofs' verdicts unchanged at each point |

M16-3e touches no file of the others, and may run beside them. M16-4,
the words and the gates, is the plan's.

### 7.2 The points at which accepted proofs are re-run

The build changes paths that the proofs' records bind (rule 11): the
monitor's sources that 6.1 names and a new header, `mvp/Makefile`, the
scenarios, the scenario generator, the device-tree generator, the
policy checker, and the guest. So:

- `./be model-check`, with stage 1's readings gate, runs at the ends
  of M16-3a, M16-3c, and M16-3e, and at the candidate. Its four
  citations of 6.3, condition 2, are read again by hand at each.
- At the end of M16-3c, `verify` runs with every suite at a scratch
  commit of the range's content, with the records derived in place on
  that commit, before any pin is derived again (S3-C's stop (i)). A
  changed verdict is stop 11.
- The target digests and the litmus record are derived again once, at
  M16-4's candidate, from the responsible human's last signed commit,
  and never from an unsigned one; `verify` then runs as one of the
  gates. Until then the MVP README says that the litmus record is
  stale, as it did during M15.

This page's sign-off is the responsible human's direction to derive
those records at that point (rule 11).

### 7.3 The gates

The M15 design's (its 7.3), which the plan lists: the tool lock;
`check`; `evaluate`; the U-Boot rehearsal; `kernel-repro`;
`./be model-check`; the model's evaluator; `verify`, with every suite;
the CHERI check; and the board's build gate, which runs nothing on the
board. What each gains:

- **The tool lock:** nothing (rule 18).
- **`check`:** `remap`'s rows (4.10); section 5's tests and controls;
  the generator's host tests; the image checker's mutations.
- **`evaluate`:** `remap`'s images join its byte-for-byte comparison.
- **The U-Boot rehearsal, and the board's build gate:** no case is
  added; their images change with the guest's Image, and nothing runs
  on the board.
- **`kernel-repro`:** the guest's Image is built twice with the role
  program.
- **`model-check`:** the protocol's modules and their gate script. The
  differential's four instances and their verdicts stay.
- **The model's evaluator:** the same, in its pinned image.
- **`verify`:** at 7.2's points; the litmus suite gains the new tests.
- **The CHERI check:** unchanged. The protocol is off for its variant,
  and the plain images that it compares change with the guest's Image.

M16-4 runs a whole `./mvp/mvp check` on the result's whole content
before it is presented.

### 7.4 Soft limits, by kind

Proposed here, and set by the sign-off (the plan's section 10). Counted
as the M15 design counts: added lines that are neither blank nor
comment alone.

| Kind | What it counts | The characterization's estimate | Soft limit |
| --- | --- | --- | --- |
| Monitor | The protocol in `mvp/src/`, with the test images' switches | 700 to 1,050 | 1,300 |
| Generators | The scenario generator's schema and checks, the identity's keys, the partition tool's extents, the device trees | 300 to 600 | 800 |
| Harness | The judge, the oracle's reads, the checkers' rules, the counter, and the rows | 850 to 1,800 | 2,200 |
| Guest | The role program | 170 to 300 | 400 |
| Model | The protocol's modules and their gate script | 3,400 (the trial's) | 5,000 |
| Litmus | M1 to M5, their controls and excerpts, and the tool's change. A test's comment is not counted | 490 (the characterization's seventeen tests, their excerpts and rows), and the tool's | 1,200 |
| M-mode | Nothing | 0 | 0 |

Each limit is M16's own, counted from the commit before M16-3's first;
M15's limits and counts are not carried on. The protocol's modules
build and check within three minutes in the gate (the trial: 30 s). A
limit that is reached is a stop for re-evaluation, and never a cut to
the work.

## 8. What the sign-off decides

The sign-off of this page's commit decides each of these by name, for
M16 alone:

1. **The MVP plan's stop condition 4**, for `remap`: "A scenario that
   fires the capability trigger or the runtime-check trigger, or that
   needs dynamic management beyond M2's management calls." The plan's
   acceptance decided it for the characterization's scratch alone.
   `remap`'s committed images change a VS domain's mappings after the
   boot barrier, among declared states, by 4.1 to 4.8; neither trigger
   fires (4.15).
2. **S3-C's stop (e)**, for these and no others:
   - the monitor's changes of 6.1, each compiled into `remap`'s
     monitors alone, under its define; the linker script's one new
     line names a section that `remap`'s executor object alone has;
   - the three forms of the install with a defect (4.6), each an
     assembly function with its executor entry, compiled into its one
     test image under that image's switch;
   - test code that is compiled into `remap`'s test images alone, each
     named in section 5: each control's seeded defect; hart 0's test
     code that writes a request for an undeclared state and one with a
     stale change number; a VS-domain hart's test code that answers
     with an earlier request's number, that records a ring position
     that no ring could hold, and that serves no request; a value of
     `hgatp` that the CPU refuses; a generated state outside the
     union; and the hostile-monitor hook and its tables on harts 0 to
     2, as M11's and M15's hostile-monitor images have them;
   - the image checker's rule of 4.6, for `remap`'s images alone, and
     its rules for `remap`'s test images, each of which names the one
     defect that the image is allowed; the image checker's and the
     partition checker's entries for the new scenario and its schema
     (6.1);
   - the new model modules, their gate script, and the one line of
     `model/Makefile` that runs it. No accepted model file is edited,
     and no generated file follows a source;
   - the litmus tool's change (4.14): five tests and their controls,
     a control's expected verdict, and `remap`'s monitors as a second
     set of images. No accepted test, excerpt, or row of its record
     changes;
   - at M16-4, the ledger tool's list of a candidate set's methods
     (4.18).
3. **S3-C's stop (i):** the points of 7.2, with the records that are
   derived again there.
4. **Readings of accepted texts**, for `remap` alone:
   - **The plan's Q5,** "counted in the control hart's own ticks". A
     tick is read as one pass of the control hart's loop, which lasts
     at least one period of its timer and longer when its work does.
     So a change starts at a fixed place in the control hart's own
     sequence of work, and not at a fixed time.
   - **The M11 plan's rule that a run under the boundary has one
     attempt,** as M15's second range read it: an attempt that is not
     judged, because a guest's program made no access before the first
     change, is made again within the harness's bound (4.10). A refused
     or a failed attempt is not.
   - **Revision 6's I44,** which names three results of a failed step.
     The first build has one of them: the run fails (4.8).
   - **The plan's M16-R8,** which names two attackers. The design
     states a third case, the second attacker on the control hart
     (4.13), and the limit says what follows from it.
5. **Statements that are untrue of `remap`'s images**, and stay true of
   every other image (the plan's rule 2). Revision 6's I39 to I45 say
   what holds in their place.
   - Revision 1's R1.2: "each hart writes `hgatp` once, fences, and
     reads it back before its domain runs". A changed hart writes it
     again, at each step.
   - The MVP plan's scope: the control hart "binds it to one domain,
     one root, and one VMID before the boot barrier", and "no `hgatp`
     write after the boot barrier". A changed VS domain has one root
     for each distinct set of mappings; it keeps its hart and its VMID.
   - The MVP plan's M0 text, and the M0 plan's like sentence: "After
     the barrier no hart is started or stopped, no root is written, and
     no frame changes owner". No hart is started or stopped, and no
     table is written; `hgatp` is written, and a declared page passes
     between the VS domains that the union names for it.
   - The MVP plan's M1 text and its method row, and the M0 plan: "after
     the barrier no hart writes `hgatp`, which the image checker
     enforces as a single-writer rule"; "no hart writes `hgatp` after
     the boot barrier"; and the M0 plan's table row for `hgatp`, "This
     hart's domain's, once". The image checker's rule for `remap`
     admits one named site more (4.6).
   - The MVP plan's D14, "no global control lock, dynamic mapping
     protocol, or fine-grained locking", and its non-goals, "the global
     control lock and dynamic mapping protocol" and "generations".
     `remap` has a mapping protocol and a change number. It has no lock
     word and no fine-grained locking: the control hart's one path is
     the order (the plan's section 12).
   - The claim ledger's C-05: "no hart writes hgatp again". The row is
     of MVP 1.0's images; its words are decided by the result's
     sign-off (the plan's section 12).
   - I15's list of a hart's private words, "(`controls`, `state`,
     `entered`)": a changed hart has two more (4.4), which that hart
     alone writes and no other hart reads.
   - I16's "after the barrier the shared words are of two kinds": a
     request and a record are a third kind, outside the published data
     and the rings. Each has one writer, which is what I16 intends.
   - Part 1's row for a root: "one G-stage root per domain, each in a
     monitor-owned pool". A changed VS domain has one root for each
     distinct set of mappings, each in a pool that the monitor owns.
   - The M0 plan's table row for a root: "Two roots, VMIDs 1 and 2,
     each installed once on its hart". A changed hart installs a root
     at each step.
   - The M0 plan: "Nothing in the fast path reads or writes another
     hart's block, a shared word, or anything hart 0 writes after the
     barrier except the inbound ring." A changed hart reads its
     request at its tick, and writes its record.
   - The M0 plan: "nothing a domain hart reads after the barrier
     grants more. The only shared monitor memory is the rings, each
     with one writer and one reader". A request names a state that may
     give a VS domain more than the state before it, within the union;
     and a request and a record are shared words outside the rings,
     each with one writer and one reader.
6. **Every image that holds the plain guest's Image changes** with the
   guest's role program (4.10), the board's among them; nothing runs on
   the board, and no pin of a sitting moves. D16 stands: one Image for
   every plain scenario. No other image changes (M16-R17).
7. **The claim's words** (4.18), for the result's sign-off to decide:
   its limit names what no run under the emulator shows, what a change
   does not bind, what the proof is about, and what is not built.
8. **The soft limits** of 7.4, and this page's own. The plan set it
   at 1,500 lines; the page has 1,615, after its one review, and
   this sign-off re-sets its limit to 1,650.
9. **The tests that 5.3 leaves to the build.** These rest on this page
   and on reading, and no run of the characterization showed them: a
   record for another request; a record with a ring position that no
   ring could hold; a state outside the derived mappings; the three
   rows of hostile-monitor images; the controls of the hart's check of
   a request, of the bound, and of hart 0's check of the states; and
   the pace at which a guest fills its ring under the design's order
   of hart 0's tick. A test that fails in the build, or a control that
   does not fail there where this page says that it does, is a stop of
   its package.

## 9. Questions and defaults

| ID | Question | Default | Alternative |
| --- | --- | --- | --- |
| D-Q1 | The scenario's name | `remap` | The responsible human's |
| D-Q2 | The soft limits | 7.4's | The responsible human's |
| D-Q3 | The bound of a step | 32 of the control hart's ticks (4.5) | Another number; the prototype's eight |
| D-Q4 | The controls that cannot fail under the emulator | Committed, and run in `check`, each expected to keep its witnesses: a record of what the emulator does, which fails if a later emulator behaves otherwise | Left in the characterization's scratch; the limit then rests on the emulator's source alone |
| D-Q5 | What follows M16 | Not decided here. Step (5)'s plan is the next of S3-C.2's order | Decided now |
