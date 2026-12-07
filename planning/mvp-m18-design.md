<!-- SPDX-License-Identifier: GPL-3.0-only -->
<!-- Copyright (C) 2026 James Morris <jmorris@namei.org> -->

# MVP 2.0 milestone M18 design: restart, notifications, and a management vocabulary

This page is M18-2's design (the [M18 plan](mvp-m18-plan.md), section 5
and work package M18-2). It decides the seventeen rows of the plan's
section 5, within the bounds that the plan sets. It lists the facts that
it rests on, says where each requirement is met, names the evidence that
the build will give for each invariant of [Revision 7 of the security
model](security-model-v1.md#revision-7-2026-12-07-restart-resume-and-notifications-under-static-management),
and gives the build's work packages, gates, and soft limits.

It rests on a characterization under emulation, in scratch outside the
project's repositories, which is not evidence for a claim (the plan's
rule 5): each boot that a fact rests on was made twice, with the
witness outside the monitor, and its prototypes were kept as local
commits of a scratch clone that was never pushed. The build is written
afresh from this page (the plan's rule 6).

## Status

**Proposed by the commit that adds this page**, on the public
development line, where each commit is prepared unsigned and the
responsible human signs it off and pushes it. If that commit is on the
public `main` with the responsible human's `Signed-off-by`, this design
is accepted as written, with its questions at their defaults (section
9), and with the decisions that section 8 lists. That sign-off
authorizes M18-3, the build, and M18-4, the words and the gates, as
section 7 lists them, and nothing else. Any other answer needs a revised
commit before the sign-off. The project's internal records keep the
commit IDs and the instruction.

The commit that adds this page changes no accepted text, and nothing
outside `planning/`. Two commits come before it, in the plan's order,
and the responsible human signs off all three: the AI-assistance
disclosure's section, and Revision 7 of the security model with the
claim ledger's pin of that file. This design is not accepted without
that revision.

## 1. In short

The use case is U6, static management (the plan's Q1): every right to
ask for an action, every binding, and every restart attribute is a
record of the sealed configuration, fixed before boot, and hart 0
decides every action from them alone. One scenario, `restart`, has
`anchor`'s shape without its secret page: two Linux VS domains, a
request page and a response page, and VS domain 1 restartable. Five
actions on a VS domain are defined, each by its own sealed grant: M2's
pause and terminate, a resume, a restart, and a notification. A restart
is asked for by a VS domain that holds the grant, or by the restartable
VS domain itself, by its system-reset call. Hart 0 decides every action,
from the sealed configuration and the VS domains' tracked phases and run
numbers. The restarted VS domain's own hart carries a restart out, in HS
mode: it clears its window, places the kernel Image and the device tree
again from a pristine copy that hart 0 filled before the barrier,
compares them with the digests that the log measured at launch, clears
or sets each class of its own state, fences, runs the accepted entry
steps, and enters the guest again. A notification is a set of bits,
which hart 0 checks against a sealed binding and the receiver's own hart
makes pending, with one doorbell, the VS software interrupt. No hart is
started or stopped, no profile changes within the boot, no M-mode code
is added, and nothing is measured again. Everything runs under
emulation; nothing runs on the board.

| Row | The question (plan, section 5) | The design |
| --- | --- | --- |
| 1 | U6's bounds | Five actions, each with its own sealed grant and target phases. A restart by a grant holder, or by the restartable VS domain's own reboot; nobody else (4.1) |
| 2 | The start state | Candidate B: the window cleared and read back; the measured ranges placed from the copy and compared with the launch's digests; the hart's state cleared or set; a dummy `sc.d`; `hfence.vvma` for the VMID; the accepted entry steps; the frame from the sealed first-entry frame (4.2) |
| 3 | The pristine copy | One 4 MiB extent for each restartable VS domain, declared in the scenario, outside the flat image and the staging; read-only to its own hart alone; one PMP entry (4.3) |
| 4 | The vocabulary | FIDs 2 to 5 of the existing extension; the self-reboot's table; the SBI implementation version 7 (4.4) |
| 5 | The policy notation | `enter` for a resume, `restart`, and a class `notification` with `signal`; A2, A3, A5, A6, A7, and A8 read for them; a VS domain's own restart by its attribute, and by no rule (4.5) |
| 6 | The decision function | Leaf A's unit, under the scenario's define; re-proved before integration (4.6) |
| 7 | Notifications | A ring record to the receiver's own hart; a word in its private state; the doorbell `hvip`.VSSIP; success means made pending (4.7) |
| 8 | Freshness | A 32-bit run number for each VS domain, hart 0's, carried in every record (4.8) |
| 9 | The peers | The first-entry frame and the generation immutable; the rings kept; a page that the restarted VS domain writes cleared; the peer told by a bound bit (4.9) |
| 10 | Each failure's result | The boot fails (4.10) |
| 11 | The measurement and the claim | No record, no register; the claim rests on M18-R5 (4.11) |
| 12 | The model | New modules for the lifecycle and the notification, with the run number; no litmus test (4.12) |
| 13 | The scenario | `restart` (4.13) |
| 14 | The tests | Section 5, with a test switch that stops the machine at the cut point (4.14) |
| 15 | Revision 7 | 4.15 |
| 16 | What is left | 4.16 |
| 17 | The build | Section 7 |

## 2. The facts that the design rests on

Each fact is a premise of the design, not evidence for M18's claim (the
plan's rules 5 and 10), and each is about one version of the machine.
F1 to F34 are the plan's own (its section 3), read again; C-1 to C-27
are the characterization's. It made 133 boot attempts under emulation:
123 that completed, and 10 that the firmware refused (C-24), counted
apart. A fact from a run rests on at least two completed boots of each
image and machine row that it names; a fact from a tool's output or
from a source rests on none. The prototype's cut point, in C-13 to
C-21, was at the tail's entry, after the frame: where the design's
completion point stands, without its checks (4.2, step 17).

**Pins.** The project's tree (*tree*) at `5416822e`; QEMU 10.2.2, its
source at `v10.2.2` (`f8ed8165`), cited as `qemu/` with its path in that
tree; OpenSBI `ed70256d` with the project's series and configuration;
the guests' Linux `v7.2`; Linux `v7.3`, read for the guests' behaviour
(`linux/`); the RISC-V ISA manual `20250508` (`isa/`), the SBI
specification `v3.0` (`sbi/`), the AIA 1.0 at `f24dd483` (`aia/`), the
supervisor-domain specification `v0.9` (`sd/`); as background that
decides nothing, Hafnium `v2.16.0` (`hf/`), Xen 4.22.1 (`xen/`), seL4
17.0.0 (`sel4/`) and its proofs at `e99044f5` (`l4v/`), and the CoVE
specification `v0.7` (`cove/`).

**Evidence.** *src*: a source at its pin. *run*: boots of the
characterization under emulation, each image booted twice on each row
that the fact names (`k3-like` unless another is named), its records
read after the boot; a run is named by what it did. *tool*: a project
tool run without the emulator. *source alone*: read, not run. The
characterization built its images from the tree at `bbafea38`, the
plan's own commit, with its prototypes added; every file below is cited
at `5416822e`, and where a line moved between the two, the line given
is the later one. Its prototypes, builds, and records are scratch,
outside the project's repositories, and nothing of them is committed
(the plan's rules 5 and 6). Times are QEMU's `time` at its 10 MHz
timebase: emulated time, which varies from boot to boot. **Rows** are
the plan's section 5.

| # | Fact | Evidence | Rows |
| --- | --- | --- | --- |
| **The plan's facts** | | | |
| F1 | Holds. The MVP plan's scope: "the boot barrier, and never migrates, overcommits, or restarts a domain."; its stop condition 3, "a hart started or stopped after the boot barrier"; its Q11, "It parks in HS, in `wfi`, for the rest of the run", where "run" is the boot | src `planning/mvp-plan.md:211`, `:703-707`, `:748` | 1, 2, 15 |
| F2 | Holds. The MVP plan's non-goals and its stop condition 4 leave dynamic management out of MVP 1.0; the implementation plan keeps "the dynamic management vocabulary, notifications, and lifecycle" for milestone 3, and "one restartable service" for milestone 5 | src `planning/mvp-plan.md:248`, `:708-709`; `planning/implementation-plan.md:2048-2050`, `:2074` | 1, 4, 16 |
| F3 | Holds. "The domains poll the pages; there is no notification."; Q4's "two static single-writer pages, polled; no notification"; D15's "AIA IMSIC deferred"; the M2 plan's Q8; the security model's `notification` row, "none; named for the first protected-domain milestone" | src `planning/mvp-plan.md:424-425`, `:741`, `:643`; `planning/mvp-m2-plan.md:180`; `planning/security-model-v1.md:136` | 7, 15 |
| F4 | Holds. The M2 plan's Q4: "resuming would be `enter`, a third grant"; Revision 1: pause and terminate save the paused VS domain's exit "and never restore it"; C-07's non-claim, "a paused domain does not resume." | src `planning/mvp-m2-plan.md:176`; `planning/security-model-v1.md:836-839`; `mvp/docs/claim-ledger.json:230` | 1, 4, 5, 15 |
| F5 | Holds. Part 6 leaves undefined "the form of a management request", "generations and their freshness, and the audit record of each request"; its item 6: "Policy-domain failure, a malformed request, a stale generation, or an unverifiable ancestry fails closed."; Part 5: U3, "the dynamic management case", is undecidable for both triggers | src `planning/security-model-v1.md:659-662`, `:655-656`, `:588-590`, `:604`, `:619` | 4, 8, 15 |
| F6 | Holds. R5.8 leaves "who may ask for a restart" to step (5), and has its plan evaluate both triggers; Revision 6: "Restart, notifications, and a management vocabulary are step (5)'s."; its sentence that a hart whose VS domain has ended "may still hold translations, and a later entry would use them" | src `planning/security-model-v1.md:2886-2894`, `:3522-3524`, `:3338`; `planning/mvp-m16-design.md:1131-1132` | 2, 15 |
| F7 | Holds. I25: "Within one boot, nothing gives a confined hart its boot access back"; M11-R2's closed paths; the M11 plan's D-8 (no confined hart starts, stops, or suspends a hart) and D-6 ("The only way to a new boot access is a system reset"); S3-D's stop (n). D-6 also has every register "unknown" at each confined entry, which "sets up what its role needs"; D-7 has a VS-domain hart fail on any interrupt but its timer | src `planning/security-model-v1.md:1695`; `planning/mvp-plan.md:2309`, `:2596-2598`; `planning/mvp-m11-plan.md:738-739`, `:644`, `:622-630`, `:683` | 2, 3, 15 |
| F8 | Holds. R4.3: "A breached control hart may also:", first, "pause or terminate a VS domain" | src `planning/security-model-v1.md:1923-1926` | 7, 15 |
| F9 | Holds. The management extension is EID `0x08004245`, FID 0 pause and FID 1 terminate; any other function is `SBI_ERR_NOT_SUPPORTED`; two grant bits; implementation version 6 with the extension and 5 without; identity `0x4245`, "provisional, unregistered" | src `mvp/src/mvp.h:66-74`, `:77-78`, `:85-86`, `:101-107`; `mvp/src/mvp-sbi.c:546-557`; `mvp/src/mvp-layout.h:290` | 4, 6 |
| F10 | Holds. `be_mvp_mgmt_decide` reads only its arguments; `target_state` makes a second request to a VS domain with one pending `SBI_ERR_INVALID_STATE`; `deliver` posts to the target's inbound ring "for its next tick"; the M11 plan: "A pause or a terminate takes up to four hops" | src `mvp/src/mvp-sbi.c:867-898`; `mvp/src/mvp-hart.c:603-618`; `mvp/src/mvp-runtime.c:3599-3611`; `planning/mvp-m11-plan.md:685` | 6, 7, 8 |
| F11 | Holds. `enum be_mvp_phase` has running, stopped, failed, paused, and terminated, a paused VS domain's "only a TERMINATE moves it on"; a paused hart loops in `parked()`, which it leaves only for a terminate | src `mvp/src/mvp.h:474-493`, `:483`; `mvp/src/mvp-hartmain.c:747-757` | 1, 4, 9 |
| F12 | Holds, with a precision. `sbi_srst`: "A reboot request (panic=-1 included) ends the run."; a shutdown with reason none: "Only the calling domain stops; the run goes on."; a shutdown with reason failure fails the run; both failures reach `exit_fail`, "fail and shut down". The precision: a reboot with reason failure is classed a reboot, so the self-reboot's table chooses for that pair | src `mvp/src/mvp-sbi.c:509-537`, `:524`, `:529`; `mvp/src/mvp-hartmain.c:1436-1441`; `mvp/src/mvp.h:522-523` | 4, 10 |
| F13 | Holds. Before the barrier, `be_mvp_runtime_main` clears each window (`clear_guest_ram`), places the declared pages, places each payload (`place_payload`: copied from the staging by `place`, then compared), measures the log (`measure_log`), fences, and publishes the blocks (`publish_blocks`); then the starts (`start_run`). The claim's limit: "a record does not show the bytes unchanged after the point of measurement" | src `mvp/src/mvp-runtime.c:4491-4578`, `:2618-2660`; `mvp/docs/claim.md:99-100` | 2, 3, 11 |
| F14 | Holds, with a precision. `be_mvp_hart_main` makes the entry once: the barrier's word, the block checks, the entry reset, STCE, the one install (`hgatp`, `hfence.gvma zero, zero`, readback), the VS-level values, the arm helper and its readbacks, `fence.i`, the tick, READY, the frame, the resume. The tail writes `sstatus`.SPP and `sepc` alone, then `sret`. The precision: `hvip` is written by the entry reset, the unexpected-trap path, and the halt path (`csrw hvip, zero`), as the image checker's `CSR_WRITERS` has it, and read by the arm helper; the vector "writes neither hie nor hvip"; `hvictl`, `hvien`, and `hviprio*` "are never accessed", in the base's words, whose own exception is `io-service`'s route and resume tail (`hstateen0`) | src `mvp/src/mvp-hartmain.c:1493-1622`; `mvp/src/mvp-trap.S:276-429`, `:880-1077`, `:15-35`, `:383`; `arch/riscv/be/privileged.S:114`, `:283`, `:298`; `mvp/tests/check-image.py:1144`; `mvp/src/mvp-sbi.c:154-178` | 2 |
| F15 | Holds. The M16 design's bound: "A step whose record is not taken within 32 of the control hart's ticks fails the run"; its 6.3: "Stage 1 is not asserted of `remap`'s images." | src `planning/mvp-m16-design.md:66`, `:1343` | 10, 12 |
| F16 | Holds. The M15 design's 4.9: "A stop that fails fails the run." | src `planning/mvp-m15-design.md:549` | 10 |
| F17 | Holds. "Families kept: Base (always built), HSM, DBCN, SRST and IPI."; every other family "is not set"; a confined VS-domain hart's call list is "Empty" (D-6), and "the filter refuses the family" of hart management (D-8) | src `mvp/firmware/config:17`, `:19-30`; `planning/mvp-m11-plan.md:564`, `:738-739` | 2, 7 |
| F18 | Holds, each row. D-5: the staged boot image is in no profile; a VS-domain hart's window is read, write, and execute; a declared page has its sealed rights; `lifecycle()` writes `"reentry": "reset-only"` for each hart. A precision: in io-service the VS domain that drives the device also holds BAR0, and each changed VS domain of `remap` its read-only extent | src `planning/mvp-m11-plan.md:519-536`; `planning/security-model-v1.md:1702-1706`, `:1724-1730`; `mvp/tools/gen-partition.py:659-671` | 3, 13 |
| F19 | Holds, with a precision. The M11 plan's F15 leaves out the mailbox extent that a VS-domain hart writes, which holds its outbound ring; the reading holds: after its activation, the only copy of a VS domain's kernel and device tree is in its window, and the staging is in no profile | src `planning/mvp-m11-plan.md:112`; `mvp/src/mvp-layout.h:130-132` | 3, 9 |
| F20 | Holds. The ISA's reset names few fields, then "All other hart state is UNSPECIFIED."; "Some standard supervisor CSRs (`senvcfg`, `scounteren`, and `scontext`, possibly others) have no matching VS CSR."; "the __x__RET instruction is allowed to clear any outstanding LR address reservation but is not required to." | src `isa/machine.adoc:2516-2534`, `:2415-2418`; `isa/hypervisor.adoc:140-145` | 2 |
| F21 | Holds, with its condition. "For the `sstateen` CSRs whose access by a guest OS is permitted by bit 63 of the corresponding `hstateen` CSRs, a hypervisor must include the `sstateen` CSRs in the context it swaps for a guest OS. When it starts a new guest OS, it must ensure the writable bits of those `sstateen` CSRs are initialized to zeros". In `restart`'s images no code sets `hstateen0` bit 63 (4.2) | src `isa/smstateen.adoc:322-326` | 2 |
| F22 | Holds. HSM's `hart_stop` returns the calling hart "to the SBI implementation"; SRST's "system" is supervisor software's view; SSE preempts all other traps; experimental EIDs have no rules; an unsupported function "must return the error code `SBI_ERR_NOT_SUPPORTED`". SRST's reasons above 1 are reserved or implementation specific, which `sbi_srst` refuses | src `sbi/ext-hsm.adoc:155-156`; `sbi/ext-sys-reset.adoc:4-6`, `:37-47`; `sbi/ext-sse.adoc:3-5`; `sbi/ext-experimental.adoc:3-4`; `sbi/binary-encoding.adoc:65-66` | 4, 7 |
| F23 | Holds. Injection into a guest interrupt file is by its pending array, and "a hypervisor is not normally expected to set bit VSEIP in CSR \z{hvip}."; `hvip` bits 10, 6, and 2 are writable; for 13 to 63, `hvien` makes `vsip`'s bit an alias of `hvip`'s; the supervisor-domain specification's "_virtual interrupt_" | src `aia/VSLevel.tex:80-88`, `:346-389`; `sd/chapter7.adoc:15` | 7 |
| F24 | Holds, with two additions. Its IMSIC and APLIC have no reset; its CPU reset writes, of the H and VS level, only `vsstatus`'s SXL and UXL, `henvcfg`, `hviprio`, and `load_res`; `hvip`'s writable bits; every fence flushes the whole TLB, and every change of mode sets `load_res` to -1. The additions: a write of `hgatp` or `satp` that changes it flushes the TLB too (`legalize_xatp`); each guest interrupt file's state (`eidelivery`, `eithreshold`, `eistate`, allocated once by `riscv_imsic_realize`) lasts for the QEMU process | src `qemu/target/riscv/cpu.c:683-799`; `qemu/target/riscv/csr.c:1771`, `:1831-1833`; `qemu/target/riscv/op_helper.c:572-617`; `qemu/target/riscv/cpu_helper.c:1055-1061`; `qemu/hw/intc/riscv_imsic.c:425-432`, `:345-382` | 2, 14 |
| F25 | Holds. The entry reset is the accepted R3 function `be_r3_arch_reset_state`: thirty CSRs, `satp` with `sfence.vma`, `hgatp` with `hfence.gvma`, all zero but `stvec` and `hstatus` (a read-modify-write); then 33 read back | src `mvp/src/mvp-executor.c:154-158`; `arch/riscv/be/privileged.S:83-200`, `:104-110` | 2 |
| F26 | Holds, with a precision. The reset writes no `vstimecmp`, `hstateen0`, `sstateen0`, `htinst`, `scontext`, `hvien`, `hvictl`, or `hviprio*`; no SC, LR, or AMO is in the monitor's assembly but the hostile-monitor hook's. The precision: `sstatus`.FS and VS read 0 at every entry (`MVP_SSTATUS_CONTROL_MASK`), so a guest's FP or vector instruction traps to the guest, and the guests' kernel is built without them ("# CONFIG_FPU is not set") | src `arch/riscv/be/privileged.S:83-200`; `mvp/src/mvp-breach-arch.S:166-170`; `mvp/src/mvp-trap.S:89`; `bringup/k3-b6/guest/b6-kernel.config:16-20` | 2 |
| F27 | Holds, with an addition. Hafnium restarts a partition over the same range; a comment of its loader has "Across reboot, the partition manifest does not change." Xen's `restart` creates "a new domain with the same configuration". The addition: Hafnium copies no image at a restart. Its live activation, a separate path, has "the staged package overwrites the existing package". Xen tells a reboot from a crash by the guest's reason | src `hf/src/load.c:1183-1225`, the comment at `:1196-1198`, and `:730-868`; for the live activation, `hf/docs/secure-partition-manager/secure-partition-manager.rst:2230-2231`; `xen/docs/man/xl.cfg.5.pod.in:358-361`, `:390-404` | 2, 3, 4 |
| F28 | Holds. Hafnium's abort actions, the partition's own `FFA_ABORT` among their causes; seL4's suspend and resume are the subject's own | src `hf/inc/hf/ffa_partition_manifest.h:59-75`; `hf/src/api.c:369-373`; `l4v/proof/access-control/Tcb_AC.thy:12-16` | 1, 4 |
| F29 | Holds. seL4: "A \obj{Notification} object contains a single data word", OR-ed with the badge; Xen's event channels "essentially store one bit of information"; Hafnium binds a notification by its receiver | src `sel4/manual/parts/notifications.tex:14-35`; `xen/xen/include/public/event_channel.h:20`; `hf/src/ffa/spmc/notifications.c:48-54` | 7 |
| F30 | Holds. Linux's KVM for RISC-V renews VMIDs by a version, fencing every online hart's G-stage; CoVE fences before `sret` "if global or per-TVM TLB version on hart is behind current tlb_version" | src `linux/arch/riscv/kvm/vmid.c:72-125`; `cove/src/swlifecycle.adoc:376-382` | 2, 8 |
| F31 | Holds. Xen's FLASK: "FLASK defines a mandatory access control policy providing fine-grained controls over Xen domains"; "the domain build process requires the ability to write to the new domain's memory" | src `xen/docs/misc/xsm-flask.txt:7-9`, `:17-18` | 5 |
| F32 | Holds. No model file contains "restart" or "notif"; `Binding.v`'s transitions have no resume; `parked_never_resumes`; Model 0.3's `refused_entry_fails` fails a second entry | src `model/proof/Binding.v:270-285`; `model/proof/ConcreteClaims.v:960-970`; `model/proof/Model03Machine.v:816-827` | 12 |
| F33 | Holds. `a7` fails a rule that gives a VS domain's type a `domain` permission other than pause and terminate; `Policy.v`: "A7 is not a condition: it is vacuous without a request vocabulary" | src `mvp/tools/policy-check.py:1011-1021`; `model/src/policy.c:793-814`; `model/proof/Policy.v:1558-1563` | 5 |
| F34 | Holds, with a precision. The target digests pin `mvp-sbi.c` and the leaves' headers; S3-C's stop (i). The precision: a new function, grant bit, phase, or implementation version is a change to `mvp/src/mvp.h`, a pinned header, so it meets stop (i) even with `mvp-sbi.c` unchanged | src `mvp/verify/target-digests.txt:12-24`; `planning/mvp-plan.md:1968-1970` | 6, 17 |
| **What the characterization adds** | | | |
| C-1 | The characterization's driver boots today's `anchor` image as the gates do: today's capture checker (`BE_MVP_RESULT: PASS`) and boundary judge (`BE_MVP_BOUNDARY: PASS`) pass both boots. Hart 0's service of a management call, from its `BE_MVP:MGMT` records: VS domain 0's pause of VS domain 1, 304,106 and 377,843 ticks; its terminate, 289,562 and 499,974; VS domain 0's eleven refused requests, 40,669 to 142,766; VS domain 1's two, 149,359 to 199,165 | run (today's `anchor`) | 4, 7, 14 |
| C-2 | The partition tool's own count of profile entries (hart 0, VS domain 0's hart, VS domain 1's hart) with one pristine extent for VS domain 1, against none: `two-guests` 8, 6, 7 (8, 6, 6); `te-poc` 8, 7, 8 (8, 7, 7); `anchor` 8, 8, 10 (8, 8, 9); `remap` 8, 8, 9 (8, 8, 8); `io-service` 8, 8, 10 (8, 8, 9); `anchor` without VS domain 1's secret page 8, 8, 9 (8, 8, 8). A second extent on `anchor`'s VS domain 1 is refused by `descriptor`'s check, its counts being 8, 8, and 11 against the limit of ten | tool `combined_count`, `mvp/tools/gen-partition.py:494-516`, `:626` | 3, 13 |
| C-3 | With the copy, `anchor`'s PMP as read at the end of the boot: harts 0, 1, 2 hold 13, 13, 15 active entries (13, 13, 14 without it); the copy's entry is NAPOT, read alone (`pmpcfg` `0x19`), 4 MiB at `0x108c00000`. Plain PMP: hart 2's entry 15 is free. Smepmp: entry 0 is reserved and reads off, so hart 2 holds all sixteen. Today's boundary judge passes all four boots | run (`anchor` with VS domain 1's copy; `k3-like`, `k3-like-smepmp`) | 3, 13 |
| C-4 | A store by hart 2 into its own copy, and one by hart 1, each take cause 7 at the copy's address; M-mode's commit record counts one PMP fault for that hart, which is the boundary judge's one finding | run (one store, made at the first entry) | 3, 10, 14 |
| C-5 | Hart 0's fill of the copy, with its comparison, by the accepted `place()`: 22,716 to 24,828 ticks, beside 449,528 to 501,875 for its clear of a 64 MiB window and 18,628 to 20,215 for its placement | run (`anchor` with the copy) | 3 |
| C-6 | The restart works under emulation: at VS domain 1's reboot, its hart clears the window, copies the Image and the device tree from the copy, runs today's entry steps, and the second run reaches its init and powers off; the boot ends `BE_MVP:14 SHUTDOWN`, and the oracle's verdict is PASS. So under candidates A and B, on four rows, GCC's image on each and Clang's on `k3-like`. No check that the restart makes (the clear's readback, the copy's comparison) found a difference in any boot | run (`two-guests` with the copy; `k3-like`, `k3-like-smepmp`, and, with the boundary off as the gates run them, `rva23` and `plic`) | 2, 14 |
| C-7 | In `anchor`, VS domain 0's script ends `RESULT pass` across VS domain 1's restart; its pause and its terminate of the restarted VS domain are answered 0; VS domain 1's launch register at the barrier equals the digest in `DOMAIN_TERMINATED` and the register at the terminal line: the restart adds no record and moves no register | run (`anchor`, A and B) | 9, 11 |
| C-8 | Today's boundary judge passes the six restarted boots on which it was run: A on `k3-like` (both boots) and on `k3-like-smepmp`, B on both rows, and A in `anchor`. Each hart's PMP as read at the end is its expected table, and M-mode's commit records are as declared | run (one boot of each, but A on `k3-like`) | 2, 14 |
| C-9 | The restart's steps on hart 2, in ticks: the clear and its readback 3,055,698 to 3,123,383; the copy of the Image and the device tree with its comparison 1,922,000 to 1,978,016 (a byte loop; hart 0's word copy of the same bytes, C-5, takes about 24,000); B's further steps 256 to 1,910 (A's 104 to 127, its stamps alone); the entry reset 511 to 1,801; STCE 199 to 298; the install 241 to 327; the arm 466 to 740; `fence.i` 90 to 135; to the tail 192 to 248. In all 5,002,682 to 5,079,331, about 0.5 s | run (24 boots of C-6 and C-7) | 2, 10 |
| C-10 | The restarted guest reaches its init at 1.688 to 1.693 s of its own uptime, against 1.700 to 1.714 s in its first run | run (`two-guests`, C-6) | 2 |
| C-11 | The guests' Linux makes the same call for a clean reboot and for a panic: SRST's `system_reset` with type 1, a cold reboot, in both (run); with reason none, since `sbi_srst_reboot` passes `SBI_SRST_RESET_REASON_NONE` whatever the reboot, and a panic under the guests' `panic=-1` calls `emergency_restart()` (source alone, Linux `v7.3`) | run (a reboot and a panic, `k3-like`, `plic`, `rva23`); src `linux/arch/riscv/kernel/sbi.c:519-527`; `linux/kernel/panic.c:735-743` | 4 |
| C-12 | At VS domain 1's reboot, hart 2 holds the guest's VS-level state (`vsatp` `0x8000100000080912`, `...913` in two boots of 24; `vstvec` `0xffffffff8011ba30`; `vscause` 8, `0x8000000000000005` in one boot; `vsie` `0x20`; `vsstatus` `0x200000022`, or `0x200000020` after a panic), `hie` `0x40`, `scounteren` `0x2`, and `sstatus`.SPP; a guest that used its guest interrupt file also leaves `hideleg` `0x440`, `hstateen0` `0x1c00000000000000`, and `hstatus`.VGEIN 1. The window holds 337,112 to 337,671 non-zero 64-bit words outside the Image and the device tree, of 8,388,608 | run (a reboot and a panic stopped at the reboot's exit, four rows) | 2 |
| C-13 | At the restart's cut point, under A and under B, on four rows: every CSR that the hart's dump holds (35 on `k3-like`, 30 on `rva23` and `plic`) equals the first entry's but for `stimecmp` and `vstimecmp`; the window's Image and device tree equal the build's files (0 differing bytes), and no other word of the window is non-zero | run (the restart stopped at its cut point, four rows) | 2, 14 |
| C-14 | B's dummy SC to a scratch word returns 1 (it fails) in every boot | run (C-13, B) | 2 |
| C-15 | With no clear and no copy (the entry steps alone), the restarted kernel stores to GPA `0x1c` at `pc` `0x80320154` with `vsatp` 0: a store guest-page fault (cause 23) outside the G-stage root's map; the boot ends `BE_MVP:FAIL guest-page-fault`. At the cut point the window keeps 337,114 to 337,573 non-zero words | run (the entry steps alone) | 2, 3 |
| C-16 | A copy changed in one byte after hart 0's comparison is restored as changed: at the cut point the Image differs from the build's in exactly one byte, at offset `0x1000`, and the restart's own comparison, of the window against the copy, does not see it | run (one byte of the copy changed before the barrier) | 3, 10, 11 |
| C-17 | One interrupt source seeded at the reboot, before the restart, each in its own image. Under A: `hvip`.VSSIP, and a local interrupt 13 by `hvien` and `hvip`, are not pending at the restarted guest's init and are not taken, since the entry reset that A runs writes `hvip` zero (source alone: `csrw hvip, zero`); `hvien` is written by neither (source alone). Guest interrupt file 1's identity 5 is pending at the restarted guest's init (`ip=200`), and the second run takes it once. Under B, `hvip`, `vsip`, and `hgeip` read zero at the cut point | run (three sources); src `arch/riscv/be/privileged.S:114` | 2, 7 |
| C-18 | Doorbells raised by the receiver's own hart, sixteen each: (a) `hvip`.VSSIP, (b) guest interrupt file 1's identity 5, (c) local interrupt 13 by `hvien` and `hvip`: sixteen taken of sixteen in both boots, nothing pending at the end. Raise to handler, by the one clock: 299 to 3,444 ticks, most below 800 | run ((a) on `k3-like`, `rva23`, and `plic`; (b) on `k3-like`; (c) on `k3-like` and `rva23`) | 7 |
| C-19 | With no module mapped (the doorbells raised from the first entry), sixteen raises leave one pending bit at the end (`hvip` `0x4`; `hgeip` `0x2` with `vsip` `0x220`; `hvip` `0x2000`), and the guest does not fail | run (one image for each candidate) | 7, 10 |
| C-20 | On `k3-like`, doorbell (c)'s handler reads `sip` without bit 13 while taking it; on `rva23` it reads `0x2000`. Both take all sixteen. Why is not established | run (C-18, (c)) | 7 |
| C-21 | A doorbell (a) made pending at the restart's cut point, after the entry reset and before the restarted guest's first instruction, is not pending at the guest's init and is never taken: the guest's start writes it away (`csrw CSR_IP, zero` in `_start_kernel`, source alone, Linux `v7.3`). Raised after the restarted guest's module has armed, sixteen of sixteen are taken | run (the bit raised at the cut point; raised later); src `linux/arch/riscv/kernel/head.S:211-213` | 7, 8 |
| C-22 | Today's capture checker, on a restarted boot: each of VS domain 1's eleven init lines appears twice, and its step times do not rise. This is the checker at the characterization's base; it has since gained M16's test rows and unmet guests, and the build's rules are written for today's | run (a restarted boot, with a reference made for its image) | 14, 17 |
| C-23 | Today's image checker refuses each of the five prototype images that it was run on (B, the copy in `anchor`, and the three doorbells) at its first finding, the prototype's own instrument: its dump's read of guest interrupt file 1, in the prototype's function `char_file_read`, accesses `vsiselect` (at `0x102070054`). The checker stops at its first finding, so no run reached its later rules. This is the checker at the characterization's base; it has since gained M16's test images, and the build's rules are written for today's | run (five images) | 14, 17 |
| C-24 | Ten boots were refused at `BE_MVP:02`, the firmware having booted on hart 1 or 2, all on `rva23` or `plic`, as `tests/run-qemu.sh` refuses and repeats them; each was made again and completed | run | 14 |
| C-25 | `scontext` reads absent on every row | run (the oracle's read) | 2 |
| C-26 | The partition tool can read a pristine extent from the scenario's data, as `states_rows` reads `remap`'s `extents`: a row `g<d>-pristine` read by its own hart alone, with no line of `mvp/src/mvp-layout.h` changed (the prototype's row did so) | tool; src `mvp/tools/gen-partition.py:347-363` | 3, 13 |
| C-27 | Doorbell (b) needs no change of the measured device tree: the guest's module maps the CPU interrupt controller's hwirq 9 and claims through `stopei` (in VS mode, `vstopei`); the guests' tree has no IMSIC node, only `riscv,cpu-intc` | run (C-18, (b)); src `mvp/guest/mvp-guest.dts.in:37-39` | 7 |

### 2.1 What the emulator shows, and what no run can show

The gates' emulator is QEMU 10.2.2 at its pin. On the restart's path a
VS-domain hart re-enters its guest from HS mode, through no reset of
the emulator's: every CSR and every guest interrupt file keeps what the
earlier run and the monitor left, but that each trap and each `sret`
changes the hart's mode, which drops its load reservation and, where V
changes, flushes its whole TLB (`qemu/target/riscv/cpu_helper.c:1055`,
`:1057-1061`). So some protections of a restart can be shown needed by
a control that leaves them out and fails under the emulator, and some
cannot be shown by any run here.

| Property | A control that leaves the protection out | Under the emulator |
| --- | --- | --- |
| `fence.i` after the copy of the Image | none was run | No run can show it. "FENCE_I is a no-op in QEMU," (`qemu/target/riscv/insn_trans/trans_rvi.c.inc:961`), and a store to a page that holds translated code invalidates that code (`notdirty_write`, `qemu/accel/tcg/cputlb.c:1335-1344`), so stale code is never run here. The order rests on reading and on the image checker's rule for the call site |
| `hfence.vvma` at the restart, missing or narrow | restart A makes none | Does not fail under the emulator: A's second run reaches its init and ends as the first did, on four rows (fact C-6), and at A's cut point every CSR of the dump equals the first entry's (C-13). No run can show it: the emulator flushes its whole TLB at each translation fence (`sfence.vma`, `hfence.vvma`, and `hfence.gvma`: `helper_tlb_flush`, `helper_hyp_tlb_flush`, `qemu/target/riscv/op_helper.c:572-617`), at every change of V (`riscv_cpu_set_mode`), and at a write of `satp`, `vsatp`, or `hgatp` whose new mode is valid and that changes its mode, its address-space or VM identifier, or its root (`if (vm && mask)` in `legalize_xatp`, `qemu/target/riscv/csr.c:1931-1955`). B's `hfence.vvma` changes nothing that a run here can see |
| `hfence.gvma` at the restart | none was run: A and B both re-install the G-stage root through the accepted install, which makes `hfence.gvma zero, zero` | No run can show it, for the same flushes: the entry reset writes `hgatp` zero and the install writes it again, each a change that flushes, and every `sret` into the guest changes V |
| A VS-level CSR of the old run reaching the restarted guest | none that leaves the entry reset out | The control is the reboot's own stop: there the hart holds the guest's VS-level state (C-12). At the restart's cut point, under A and under B, the entry reset and the arm helper have set every CSR of the dump to the first entry's value (C-13). The emulator keeps every CSR across this path (`riscv_cpu_reset_hold`, `qemu/target/riscv/cpu.c:683-799`, runs only at a system reset), so a control that left the entry reset out would carry the old values. No run left the entry reset out: what this guest would do with each value is not established |
| A past `vstimecmp` | none was run | Seeded at the reboot (with `hvip`.VSSIP), it reads all ones at B's cut point, written by the accepted arm helper, which A runs too. The emulator raises VSTIP at once for a `vstimecmp` in the past while `henvcfg`.STCE is set (`riscv_timer_write_timecmp`, `qemu/target/riscv/time_helper.c:43-88`), and setting STCE again looks at the old value (`riscv_timer_stce_changed`, `:171`): a control that left the disarm out would raise VSTIP at the re-entry. Not run: whether the restarted guest would notice a pending VSTIP before it sets its own timer is not established |
| `hvip`.VSSIP, or a local interrupt 13 to 63 by `hvien` and `hvip` | the bit made pending after the entry reset, at the cut point (VSSIP alone) | Does not fail under the emulator with this guest: a VSSIP made pending at the cut point is not pending at the restarted guest's init and is never taken, since the guest's start writes `sip` zero (C-21). Under A the entry reset writes `hvip` zero (`csrw hvip, zero`, `arch/riscv/be/privileged.S:114`), and the seeded bits are not taken (C-17). A local interrupt 13 left pending after the reset was not run. `hvien` itself is kept: neither A nor the entry reset writes it (source alone) |
| A guest interrupt file's `eip` or `eie` | restart A, which leaves the file as the old run left it | **Fails under the emulator**: identity 5, made pending and enabled at the reboot, is pending at the restarted guest's init and is taken once by the second run (C-17). It reached that guest because the prototype's doorbell (b) arms the same file again at the re-entry (VGEIN 1); with VGEIN 0 a file's identity reaches no guest (source alone). Under B the file's `eip0` reads zero at the cut point. The emulator keeps each file's state for the whole QEMU process (`riscv_imsic_realize`, `qemu/hw/intc/riscv_imsic.c:345-382`) |
| A load reservation kept across the re-entry | restart A, which makes no SC | Does not fail under the emulator, and no run can show it: the emulator drops the reservation at every change of mode (`qemu/target/riscv/cpu_helper.c:1055`). B's dummy SC to a scratch word returned 1 (failed) in every boot (C-14), as it would if no reservation were held. The architecture allows a kept one: "the __x__RET instruction is allowed to clear any outstanding LR address reservation but is not required to." (`isa/machine.adoc:2415-2416`) |
| A doorbell raised against a restart, or against the receiver's clearing | (a) raised at the restart's cut point, before the guest's first instruction | The bit is lost: the guest's start writes it away, and sixteen raised after the guest's module had armed were all taken (C-21). The prototype's doorbells are raised by the receiving VS domain's own hart, in HS, between two of its guest's instructions, so they cannot race that hart's clearing; a sender on another hart, its notification word, and the order of the two were not built (no run). Sixteen raises with no handler leave one pending bit, and the guest does not fail (C-19) |
| A message-signalled interrupt that arrives after a restart's clearing | none was run | No run can show it: the emulator's IMSIC takes a write at once, in the writer's thread (`riscv_imsic_write`, `qemu/hw/intc/riscv_imsic.c:285-323`, through `riscv_imsic_update`, `:67-85`), so no message is ever in flight. In the vehicle scenario no device writes a file, and no physical access profile holds another hart's file |

Beyond the table, no run here shows:

- what the harts of another implementation hold across an HS-mode
  re-entry: which `hvien` bits are writable, whether Smstateen,
  `sstateen0`, `scontext`, and `hcontext` exist, their WARL values, and
  the firmware's `mstateen0`. Here `scontext` reads absent on every row
  (C-25); `hcontext` was not read, and is absent by the pinned
  emulator's source alone: its CSR table holds neither, and `mcontext`
  is its one context register (`qemu/target/riscv/csr.c:5809-6671`,
  `:6316`). The emulator's CPU is the only one that M18 runs on (the
  plan's section 6, rule 1);
- another implementation's PMP entry count, its grain, or Smepmp with
  the copy: the counts here are the emulator's (C-3), and `mseccfg`
  reads `absent` on `k3-like`;
- times outside the emulator: QEMU's `time` counts at 10 MHz while the
  guests' device trees declare 24 MHz (`BE_MVP_TIMEBASE_HZ`,
  `mvp/src/mvp-layout.h:247`), and each hart is a host thread, so every
  time here is the emulator's and every latency between harts follows
  the host's load;
- the residue of a run in caches, predictors, or the TLB's timing: the
  emulator models none;
- a reordering that RVWMO allows and the host does not make: each hart
  runs as a host thread on an x86 host, whose order lets no store pass a
  store and no load pass a load, so a run can miss a reordering that
  another implementation makes. An ordering premise takes a litmus
  test, as M16's did, not a run.

## 3. The requirements, and where each is met

Each of the plan's requirements is met; none is named as one that the
design cannot meet.

| Requirement | Where |
| --- | --- |
| M18-R1, static authority (U6) | 4.1: five actions, each with its own sealed grant and target phases; a restart's own request by a sealed attribute; nothing made while the system runs. 4.5: each record checked by the analyses before sealing; validation refuses anything else |
| M18-R2, hart 0 decides | 4.6: one pure decision function, over the sealed records and the tracked phases and run numbers; the target's own hart carries each action out. A VS domain's own reboot is a request to hart 0 (4.4) |
| M18-R3, the hart and its profile are kept | 4.2: on the VS domain's own hart, in HS mode, which enters VS mode again; 4.3: the copy's row is in the profile from boot; no firmware call changes (6.1) |
| M18-R4, a restart starts clean | 4.2: the steps, the state matrix for each row run, the orders and their sites, the cut point; the image checker's rules (6.1) |
| M18-R5, the measured bytes | 4.3, the copy; 4.2, the comparison with the launch's digests; 5.3, the tests of the copy |
| M18-R6, runs told apart | 4.8 |
| M18-R7, the peers | 4.9 |
| M18-R8, notifications | 4.7: one interrupt, `hvip`.VSSIP; its arming, its pending and enable rules across a restart and a resume, the refusal of every other source, and the exceptions of the resume tail and the image check |
| M18-R9, bounded and fail-closed | 4.10; the waits of 4.4 and 4.7 |
| M18-R10, the log stands | 4.11 |
| M18-R11, the vocabulary's interface | 4.4 |
| M18-R12, the triggers | Revision 7's R7.6; 4.5 and 5.3, the analyses and their negative cases |
| M18-R13, the attackers | Revision 7's R7.4; 4.7, who can cause each delivery; 5.3, the hostile-monitor images |
| M18-R14, every other image unchanged | Section 6. Every image that holds the plain guest's Image changes with the guest's module (section 8, item 9); no other image changes |
| M18-R15, the model | 4.12; 6.4, the inventory; 7.2, the points of re-proof |
| M18-R16, the tests | Section 5 |

## 4. The decisions, row by row

Words used below, beside Revision 7's. Hart 0 is the control hart; VS
domain 0 runs on hart 1 and VS domain 1 on hart 2. A **request** is
what a VS domain's hart posts to hart 0 for its guest's call; a
**record** is any entry of a ring; an **answer** is hart 0's record
back to the requester. The **target's hart** is the hart of the VS
domain that an action names. The **cut point** is where a test image
stops a restart: its completion point (4.2, step 17), after its last
check and before its report. Between it and the restarted guest's first
instruction only the accepted resume tail runs, whose `sret` is the
last step that I46 (d) names.

### 4.1 U6's bounds (row 1)

**The decision.** Five actions on a VS domain: pause and terminate
(M2's), resume (Q5), restart, and notify. One sealed grant for each
action on each target (Q4). A restart is asked for by a VS domain that
holds the grant, or by the VS domain itself, through its system-reset
reboot with reason none, where its sealed configuration declares it
restartable (Q3); nobody else. A restartable VS domain holds no secret
page, owns no assignment unit (Q12), declares no change of M16's (Q11:
refused at validation), and has a pristine copy.

| Action | Function | Asked by | Allowed by | Target phases | Then |
| --- | --- | --- | --- | --- | --- |
| Pause | FID 0 | a VS domain with the grant | `pause` | running | as today |
| Terminate | FID 1 | the same | `terminate` | running, paused | as today: the run ends, and the hart waits in HS mode |
| Resume | FID 2 | the same | `enter` | paused | the run goes on from its saved frame (4.4) |
| Restart | FID 3 | the same | `restart` | paused, terminated | 4.2 |
| Restart | its own system-reset reboot, reason none | the restartable VS domain itself | its restart attribute | running | 4.2 |
| Notify | FID 4 | a VS domain with a binding | `signal`, and the binding's bits | running, paused | 4.7 |

- `terminated` is a target phase of a restart by a peer's grant: a
  terminate ends the target's run and keeps every grant, and a later
  restart needs its own (M18-R1). A notification reaches a running or
  a paused receiver alone (4.7): the bits of a terminated one would be
  dropped at its restart (D-Q8).
- A VS domain that is **restarting**, from hart 0's decision until hart
  0 takes its report that the restart is complete (4.2, the completion
  point), is a target phase of no action: a request to it is answered
  `SBI_ERR_INVALID_STATE` (Q17).
- A request whose target is its requester is answered `SBI_ERR_DENIED`,
  as today: the decision checks the grant before the phase
  (`mvp/src/mvp-sbi.c`, `be_mvp_mgmt_decide`), and no grant or binding
  can name a VS domain's own type (A3). A VS domain asks for its own
  restart by its system-reset call alone.
- **Why.** The plan's Q3 to Q5 at their defaults. The phases keep one
  requested action from being read as another when the target's state
  changes (M18-R1): a resume reaches a paused run alone, and a restart
  by a peer reaches a run that has stopped taking work, paused or
  terminated; a running VS domain is restarted only when it asks
  itself, at an exit of its own. A restartable VS domain holds no
  secret (a restart would place the secret's page again or leave it to
  the next run, and the plan keeps both out), owns no unit (I36 (c)),
  and declares no change of M16's (the state in force after a restart
  is not defined). Hafnium has a partition's own abort start the
  action that its manifest fixes, and seL4's proofs authorize a
  thread's suspend and resume where it has the caller's own label
  (F28): background that decides nothing.

### 4.2 The start state, and the restart's steps (row 2)

**The decision.** Candidate B. The window is cleared word by word and
read back; the Image, to its length, and the device tree are copied from
the copy to the destinations that hart 0 published (4.3); `hvip` is
written zero, and, in the image whose rows have them, `hvien`,
`sstateen0`, and the hart's guest interrupt files are set to the start
state's values (the table by row, below, says what each image writes and
why the rest needs no write); a dummy `sc.d` is made (a static rule,
which no run here can show is needed); `hfence.vvma` is made, scoped by
the VMID; then the accepted entry sequence runs unchanged (the install
with its fence and readback, the controls with their readbacks and the
validator, `fence.i`, the tick), with the doorbell's route after the
validator (4.7); the frame comes from the sealed first-entry frame; the
restart checks every control that the tail checks (its completion
point), reports, and enters the accepted tail. The restored ranges are
compared with the digests that the log recorded at launch, and not with
the copy alone. `scontext` and `hcontext` are written by no code: they
are absent on every row run (`scontext` by the oracle's read, C-25;
`hcontext` by the emulator's source alone, 2.1), and not established on
the board (the limit). The FP and vector state is inaccessible to the
guest at every entry (the tail's `sstatus` mask), so it is retained by
design, and named.

**The candidates** (built in scratch and run under emulation, each boot
twice; facts C-6 to C-17).

- **A**: the clear and its readback, the copy and its comparison with
  the copy, then today's entry steps, the frame, and the tail. **B**: A,
  and before the entry reset `hvip`, `hvien`, `sstateen0`, and guest
  interrupt file 1's registers written zero, and a dummy `sc.d`; after
  the install, an `hfence.vvma` of every address for the VMID. **N**,
  the control: today's entry steps alone.
- **N does not boot** (C-15): the restarted kernel takes a store
  guest-page fault at GPA `0x1c`, and the window keeps about 337,000
  non-zero words. **A is not enough** (C-17): a guest interrupt file's
  pending identity survives A and is taken by the second run where the
  file is routed to the guest again. **Under B**, the state that the
  oracle samples at the cut point equals the first entry's, the time
  fields (`stimecmp`, `vstimecmp`) set apart (C-13, C-17). That is the
  sampled state, not the whole architectural state.
- **Read, and not built:** the control hart places the bytes again (its
  profile allows no write to a window, I22 (a)); the hart stopped and
  started by SBI HSM (stop condition 3; the firmware's filter refuses
  the family, D-8); a restart over the window as left (this is N).

**The steps**, on the restarting hart, in HS mode, in this order. Each
check that fails fails the boot (4.10).

| # | Step | Written | Read, and checked |
| --- | --- | --- | --- |
| 1 | Take the restart's record from the inbound ring (4.4), and retire it, as any record (below) | the hart's phase, restarting; the inbound ring's tail, released | the record: the new run's number, one more than the hart's own; the hart's VS domain restartable; its phase paused or terminated, or running and waiting for the answer to its own restart's request; no record after it in the inbound ring |
| 2 | The earlier run's notifications | the word of bits, zero; the doorbell, disarmed | the word, whose bits the record of step 18 reports |
| 3 | The window cleared | every 64-bit word of the window, in order | each word again, ORed into one residue, which must be zero |
| 4 | Each declared page that the VS domain may write, cleared (4.9) | every word of the page | its residue |
| 5 | The measured ranges placed | first, the published destination pair checked against the hart's own window (4.3); then the Image, to its file's length, its last bytes by a byte loop as the accepted `place()` copies them, and the device tree, from the copy to that pair | each range again, against the copy, byte for byte to its length |
| 6 | The measured ranges compared with the launch | none | the SHA-256 of each placed range, at the destination pair and to its length, against the digest that `log_launch` recorded for that range and hart 0 published before the barrier (4.3) |
| 7 | The hart's interrupt state, by the row's image (the table by row, below) | `hvip` zero; in the boundary-on image, `hvien` and `sstateen0` zero, and, for files 1 to 7, each file's `eidelivery`, `eithreshold`, and even-numbered `eip0` to `eip62` and `eie0` to `eie62` zero, through `vsiselect` and `vsireg` with `hstatus`.VGEIN set to the file's number; `vsiselect` and `hstatus` saved before and restored after | each read back |
| 8 | A dummy `sc.d` to a word of the hart's own block | that word, if the store-conditional succeeds | its result |
| 9 | The entry reset, `be_mvp_exec_reset_hs_state` | thirty CSRs, `satp` with `sfence.vma`, `hgatp` zero with `hfence.gvma` | 33 CSRs, as at the first entry |
| 10 | `be_mvp_exec_arm_stce` | `henvcfg`.STCE | `henvcfg` |
| 11 | The install, `be_mvp_exec_install_hgatp` | `hgatp` the sealed root and VMID, then `hfence.gvma zero, zero` | `hgatp`, against the published value |
| 12 | `hfence.vvma zero, zero` | (every address and address space, for the VMID in `hgatp`) | |
| 13 | `be_mvp_vcsr_initial`, `be_mvp_exec_arm_controls`, and the validator `be_mvp_controls_valid`, unchanged; then the doorbell's route (4.7) | the VS-level values (`vstimecmp` all ones among them), the delegations (`hideleg` `0x40`, as in every image), the counters, `sscratch`; then `hideleg` bit 2 | each, read back; the validator on the arm helper's readbacks; the route's readback, `hideleg` exactly `0x44` |
| 14 | `be_mvp_exec_fence_i` | | |
| 15 | `be_mvp_exec_rearm_tick` | `stimecmp` | `time` |
| 16 | The saved frame | the published first-entry frame, whole | the published page |
| 17 | The completion point: every control that the tail checks, checked | none | `sscratch` against the record, `satp`, `stvec`, `sie`, `hstatus`, `hedeleg`, `hideleg`, `hie`, `hvip`, `hcounteren`, `htimedelta`, `henvcfg`, `hgeie`, and `hgatp`, and `sstatus`'s control bits but SPP, which the tail sets from the frame, by the tail's rules for `restart`'s images (4.7) |
| 18 | The restart's report to hart 0, RESTARTED (4.4) | the outbound ring: the new run's number and the earlier run's dropped bits | |
| 19 | `be_mvp_exec_resume`, the accepted tail, to its `sret`, the last step that I46 (d) names | `sstatus`.SPP, `sepc`, the general registers, then `sret` | every guest control, as after any exit |

Steps 9 to 11, 13 to 16, and 19 are today's first entry's own, in its
order, by the executor's functions (`mvp/src/mvp-hartmain.c`,
`be_mvp_hart_main`; `mvp/src/mvp-executor.c`), the validator among
step 13's; the doorbell's route follows the validator, as `io-service`'s
route follows it today (`unit_route`). The restart does not repeat the
first entry's barrier word, block checks, copy of the state's
configuration, or READY and ENTERED records; what stands in for them at
a run's start is 4.8's.

**The record's handoff** (step 1). The record is taken by the code that
takes inbound records today: `be_mvp_wait_serve`, called from the
management wait or from the parked loop. It checks the RESTART record
and marks the hart restarting, and returns to its caller, which
executes `fence r, w`, releases the inbound tail, and publishes any
record that it posted, as for any record (`mvp/src/mvp-hartmain.c`,
`wait_serve`). Only then does the caller, finding the hart restarting,
call the restart's function, which never returns. The ring's own
rules are unchanged. Hart 0 posts nothing to a restarting VS domain
(4.8), so no record follows RESTART; one that does is out of phase,
and fails the boot. The trusted stack: the restart's function runs on
the hart's own stack, nested in the call that found the hart
restarting, and never returns; the arm helper writes `sscratch`, the
stack's top, which the tail checks against its record, as at the first
entry.

**The state matrix**, for the classes of M18-R4, on the rows run
(`k3-like`, `k3-like-smepmp`, `rva23`, `plic`), with today's firmware
and the guests' Linux. The column at the cut point is the
characterization's, under B (C-13, C-14, C-17, C-25); the design adds
steps 4 and 6.

| Class | At the reboot (C-12, C-17) | Start value | Set by step | Read back | At the cut point | Kind |
| --- | --- | --- | --- | --- | --- | --- |
| The window, 64 MiB | about 337,000 non-zero words outside the measured ranges | zero, but the measured ranges | 3, 5 | 3's residue; 5's comparison | the start value | reachable; cleared, with its readback |
| The Image and the device tree | as the earlier run left them | the build's, as measured | 5 | 5's comparison; 6's digests | the build's files, 0 bytes differing | reachable; set, and compared with the launch |
| The thirty CSRs of the entry reset (F25), the VS-level CSRs, `hie`, `hgeie`, and `hgatp` among them | the guest's VS-level state, `hie` `0x40`, `scounteren` `0x2` | zero, but `stvec`, `hstatus`, and what the arm helper sets | 9, 13 | 33 reads; the arm helper's | equal to the first entry's on every row | reachable; cleared, with its readback |
| `vstimecmp` | the guest's, a past value where seeded | all ones | 13 | the arm helper's | all ones | reachable; set, with its readback |
| `scounteren`, `senvcfg` | the guest's | the arm helper's | 9, 13 | the arm helper's | equal | reachable; set |
| `hvip` | a seeded bit (VSSIP, or local 13) | zero | 7, 9 | the arm helper reads it; step 17 and the tail test bits 6 and 10 zero, bit 2 being the doorbell's (4.7) | zero | reachable; cleared. Bits 13 to 63 reach no guest while `hideleg` and `hvien` hold none of them (`aia/VSLevel.tex:368-378`) |
| `hvien` | bit 13 where seeded | zero | 7, in the boundary-on image | step 7's | zero | an HS CSR; set in the boundary-on image; in the off copy written by no code (the table by row) |
| `hideleg`, `hstatus`.VGEIN | `0x440` and 1, after a guest that used its file | `0x44` (4.7) and 0 | 9, 13: the arm helper writes `0x40`, the doorbell's route sets bit 2 | the arm helper's, the validator's, and the route's (`0x44` exactly) | the start value | reachable; set, with its readbacks |
| `hstateen0` | `0x1c00000000000000`, after a guest whose file a doorbell (b) armed | the first entry's | none: no code of `restart`'s images writes it | none | as at the reboot | inaccessible to the guest, an HS CSR; the same in every run |
| `sstateen0` | zero | zero | 7, in the boundary-on image | step 7's | zero | inaccessible to the guest while `hstateen0` bit 63 is clear, which no code of `restart`'s images sets; set in the boundary-on image, and in the off copy written by no code (the table by row) |
| `vsiselect` | the guest cannot write it | the first entry's | saved and restored around step 7 | | the first entry's | inaccessible to the guest while `hstateen0`'s CSRIND bit is clear (`isa/smstateen.adoc:266-268`), which no code of `restart`'s images sets; kept |
| `hvictl`, `hviprio1`, `hviprio2` | zero | zero | none | none | zero | inaccessible to the guest; never written |
| The hart's guest interrupt files | a pending, enabled identity where seeded | delivery off, nothing pending | 7, files 1 to 7 in the boundary-on image | step 7's | file 1's `eip0` zero (C-17) | inaccessible to the guest in every run: no code of `restart`'s images sets `hstatus`.VGEIN, `hgeie`, or `hstateen0`'s IMSIC bit, and the tail checks VGEIN and `hgeie` zero; cleared all the same, as B did |
| `htinst` | zero | zero | none | none | zero | inaccessible to the guest, an HS CSR |
| `scontext`, `hcontext` | absent | none | none: no code writes them | | `scontext` read absent (C-25); `hcontext` not read | absent on every row: `scontext` by the oracle's read, `hcontext` by the pinned emulator's source alone (2.1); on the board not established (the limit) |
| The FP and vector state | `sstatus`.FS and VS off | off | 13 | the tail's `sstatus` mask | off | inaccessible to the guest at every entry; retained by design, and named |
| The reservation set | not read | none held | 8 | its result | 1, failed (C-14) | dropped by the emulator at every change of mode; elsewhere by step 8, a static rule |
| The saved frame | the reboot's exit | the first-entry frame | 16 | | the first-entry frame | reachable; set |
| The G-stage root and the VMID | the sealed ones | the sealed ones | 9, 11, 12 | against the published value | the sealed ones | set, with its readback |
| The VS domain's state in the monitor (its phase, its counts against the exit ceiling, its console's line, its management words) | as the earlier run left them | the first entry's | 1, 2, and the steps of 4.8 | | the start value | reachable to the monitor alone; set. Hart 0's counts for the boot go on (4.8) |
| Its requests and notifications in flight | none in these scenarios | none | 4.8 | | none | answered or dropped at the decision (4.8) |

The `hstateen0` row is read so: under the doorbell that 4.7 takes, no
code of `restart`'s images writes `hstateen0`, and the entry reset does
not write it (F26), so every run has the first entry's value; the
characterization's value is of doorbell (b)'s arming, which is not
taken. `hideleg`'s start value is `0x44` in `restart`'s images, set at
every entry, the first included: the arm helper writes `0x40`, the
guest's timer interrupt, as in every image, and the doorbell's route
then sets bit 2, the doorbell's (4.7). Every other image keeps today's
`0x40`.

**The optional state, by row and image.** `restart`'s boundary-on image
runs on the `k3-like` rows; its boundary-off copy, built with its own
flags as every scenario's off copy is (`mvp/Makefile`, `OFF_FLAGS_*`),
runs on `rva23` and `plic`, as `anchor`'s does (4.13). The CSRs'
presence and the firmware's `mstateen0` are the cut point's records
(`char-report/runs/r3c/r3c-tg-cut-b-*.summary.json`, `csrs`).

| Row | Ssaia, Smstateen; `mstateen0` | Guest interrupt files | Step 7 writes | Written by no code, and why that needs no write |
| --- | --- | --- | --- | --- |
| `k3-like`, `k3-like-smepmp` (boundary on) | present; `0xdc00000000000000`: SE0, ENVCFG, CSRIND, AIA, IMSIC | 1 to 7 (`aia-guests=7`) | `hvip`, `hvien`, `sstateen0`; files 1 to 7 | `hvictl`, `hviprio1`, `hviprio2`: HS CSRs, inaccessible to the guest, the same in every run |
| `rva23` (off copy) | present; the same `mstateen0` | none (no `aia-guests`) | `hvip` | `hvien`: an HS CSR, whose bits 13 to 63 reach the guest only through `hvip`'s, which the entry reset writes zero at every entry; `sstateen0`: inaccessible to the guest while `hstateen0` bit 63 is clear. Neither is written in any run, so each holds the same value in every run |
| `plic` (off copy) | absent | none | `hvip` | none of them exists |

The access contract of step 7, in the boundary-on image: file n is
reached through `vsiselect` and `vsireg` with `hstatus`.VGEIN = n, which
the architecture requires to be the valid number of a guest interrupt
file (`aia/IMSIC.tex:482-488`); on RV64 the odd-numbered `eip` and
`eie` registers do not exist (`aia/IMSIC.tex:581-586`), so the even
ones alone are written; HS mode reaches them by the firmware's
`mstateen0` CSRIND and IMSIC bits, and `hvien` by its AIA bit
(`isa/smstateen.adoc:264-286`; `qemu/target/riscv/csr.c:692-710`). The
image takes the number of files, 7, from its machine rows as a build
constant; on a row with fewer, the access traps and fails the boot. A
class that is reachable on a row and that step 7 cannot set there (a
write that does not stick, or a register that HS mode cannot reach) is
the plan's stop 3: it is not met by a firmware change or by leaving a
readback out.

**The orders, their sites, and what shows them.**

| Order | Site | What shows it |
| --- | --- | --- |
| `fence.i` after the Image is written (step 14 after step 5) | `be_mvp_arch_fence_i`, its one site, as today; the restart is a second caller | Reading, and the image checker's rule for the call's place. No run shows it needed: the emulator treats `fence.i` as a no-op and drops translated code that a store changes (2.1) |
| `hfence.vvma`, scoped by the VMID (step 12) | one inline site in the restart's own function | The image checker's rule for its one site. No run shows it needed: the emulator flushes its whole TLB at each translation fence, at every change of V, and at a write of `hgatp` or `vsatp` that changes it to a valid mode (2.1) |
| `hfence.gvma` with the install (step 11), and with the reset (step 9) | the install's and the reset's own sites, as today; the restart is a second caller of each | The image checker's rule for the install's callers. No run shows it needed, for the same flushes |
| The store-conditional before the new entry (step 8) | one inline site in the restart's own function | Its result in every boot (C-14); a static rule. No run shows it needed: the emulator drops the reservation at every change of mode |
| No guest instruction before the readback of `hgatp` (I46 (c)) | the install's readback, then the tail | The tail's check of `hgatp`; proof about the abstract model (4.12) |

A re-entry test (5.3) shows the state at the cut point, the restored
bytes, and the start of the new run. It shows none of this table's
orders needed: the `fence.i`, the `hfence.vvma`, the `hfence.gvma` and
`sfence.vma` of steps 9 and 11, or the store-conditional.

**The completion point, and the cut point.** Step 17 is the restart's
completion point: every check that the restart makes has passed, and
what remains is its report and the accepted tail, which writes
`sstatus`.SPP, `sepc`, and the general registers from the published
frame, and checks again the controls that step 17 checked. The report,
the answer to the requester, hart 0's change of the VS domain's phase,
and the restart's notices are defined against this point (4.8).
RESTARTED says that the new run is committed to the checked re-entry;
it is not evidence of the new run's first instruction, and nothing
waits on the guest. The tail's refusal path stays: no code of the
monitor changes a control between step 17 and the tail, so it is
reached only by a defect, and then fails the boot after RESTARTED
(4.10).

In a test image a switch stops the machine at the completion point,
before step 18 (4.14): the hart writes a dump of its CSRs and its guest
interrupt files' registers into its block, and ends the boot by the
monitor's failure path with a register word that names the stop. Such
a boot posts no RESTARTED: it gives no completed restart, no answer, no
notice, and no count. What each witness shows: the dump is the hart's
own snapshot at the completion point; the oracle reads directly, after
the failure path, the window, the declared pages, the copy, and the
CSRs by name, as the failure path left them (it writes `hvip`, F14);
the image checker binds the stop, step 17, and the tail to the linked
code: the restart's function ends in its one call of the tail, and
reaches neither the boot path nor `confine` (6.1). The new run's start
is shown by the same image without the switch, in a boot of its own
(5.3).

**The times** (C-9: 24 boots of the characterization, its scratch
`two-guests` shape on `k3-like` under GCC and Clang, on
`k3-like-smepmp`, on `rva23`, and on `plic`, and its scratch `anchor` on
`k3-like` under GCC; each with the scratch guest, whose Image is
2,511,780 bytes in the cut point's records, where the pinned plain Image
that 4.3 sizes for is 2,495,396; the emulator's 10 MHz `time`): the
clear and its readback about 3.1 million ticks; a byte copy of the
measured ranges about 1.9 million, where hart 0's word copy of the same
bytes took about 24,000 (C-5); B's further steps 256 to 1,910; the
entry steps a few thousand; in all about 5.0 million, 0.5 s. These are
observations, not bounds. Not measured: the word copy at the restart,
step 6's hash of about 2.5 MB, the peers' notices, and the whole path
from a request to its answer. M18-3b, M18-3c, and M18-3d measure those
paths on each row before any margin is claimed (4.10).

### 4.3 The pristine copy (row 3)

**The decision.** One 4 MiB naturally aligned extent for each
restartable VS domain, declared in the scenario (as `remap`'s
`extents`), outside the flat image and the staging, in the free range
`0x108600000` to `0x110000000`: the Image at its start, the device tree
at `0x3ff000`. The generator refuses an Image longer than `0x3ff000`.
Hart 0 fills it from the staging after it has placed the payloads and
before `measure_log()`, compares it, byte for byte to each range's
length, with the window's bytes as placed, which `log_launch` then
measures, and no hart writes it again. It is read-only in the restarting
hart's profile alone (a row `g<d>-pristine`), and in no G-stage mapping;
it takes one PMP entry. The partition checker refuses an overlap with
any other extent, the staging, or a secret page, a size other than its
declaration, and a second reader.

- **Its place in `restart`:** `0x108c00000`, as the characterization's
  prototype had it (C-3). The free range holds thirty such extents from
  `0x108800000`, its first 4 MiB boundary. The flat image ends far
  below (its limit is `0xa4000`), and the staging reserve ends at
  `0x108600000`.
- **Its bytes:** today's plain Image is 2,495,396 bytes, and the CHERI
  guest's 3,575,808, both below `0x3ff000` (4,190,208); the device tree
  takes the extent's last 4 KiB. An Image at the layout's limit for a
  kernel file (`BE_MVP_KERNEL_FILE_MAX`, 4 MiB) would need 8 MiB: the
  generator refuses it, and a larger copy is a later plan's.
- **The fill:** hart 0 copies each range from the staging, by words and
  its last bytes by bytes, as the accepted `place()` does, and compares
  the copy with the window's bytes as placed (C-5: about 24,000 ticks
  for the copy). The chain is exact: `place_payload` compares the
  window with the staging, the fill compares the copy with the window,
  and `log_launch` measures the window, each range by the plan's
  destination (`kernel_target`, `dtb_target`) and length
  (`kernel_bytes`, `dtb_bytes`), all before any VS-domain hart starts
  (`mvp/src/mvp-runtime.c`). The Image's length is not a multiple of
  eight (2,495,396 bytes), so each copy and comparison takes its last
  bytes by a byte loop.
- **The publication:** before the barrier, in the restartable VS
  domain's published data, hart 0 publishes the copy's place; the
  destination pair, the two physical addresses at which `log_launch`
  measured the ranges; the two lengths; and the two digests that
  `log_launch` recorded (4.2, steps 5 and 6). It checks first that each
  destination range lies inside the VS domain's window, and that its
  offset there equals its guest address's offset in the guest's space:
  the first-entry frame's `sepc` for the Image, its `a1` for the device
  tree. The restarting hart checks the same of the published pair,
  against its own published map, before its first store (step 5). These
  words lie in its hart's published page (`BE_MVP_G1_PUBLISHED_HPA` for
  VS domain 1), after the struct that hart 0 publishes there today
  (`struct be_mvp_published_page`, unchanged), in a checked part of the
  same 4 KiB (6.1), which hart 0 writes before the barrier and no
  confined hart writes. They are immutable published data (I16; Revision
  7's I48 (b)). The prototype kept them in the hart's state page, which
  its own hart writes; the design does not.
- **The profile:** a row `g<d>-pristine`, read-only, in the restarting
  hart's own profile alone, read by the partition tool from the
  scenario's data as `states_rows` reads `remap`'s `extents`, with no
  line of `mvp/src/mvp-layout.h` changed (C-26). Hart 0 writes the copy
  before its own confinement, so its profile needs no entry for it.

| Hart | Own rows, no copy | Own rows, the copy | Plain PMP, of 16 | Smepmp, of 16 (entry 0 reserved) |
| --- | --- | --- | --- | --- |
| 0 | 8 | 8 | 13 | 14 |
| 1 (VS domain 0) | 8 | 8 | 13 | 14 |
| 2 (VS domain 1) | 8 | 9 | 14 | 15 |

These are the partition tool's counts on `anchor`'s file with the
secret page left out (C-2); no `restart` image was built. The tool's
limit is ten own rows on a hart, so one more extent on hart 2 fits. In
`anchor` itself, with its secret page, the copy takes hart 2 to the
tool's ten, to 15 of 16 entries under plain PMP and to all sixteen
under Smepmp (C-3): `anchor` is not made restartable.

- **The checkers:** the partition checker's rules above; the boundary
  judge's expected tables, which follow the descriptor (C-8); the image
  checker's rule that no code of the image writes the copy's range. A
  store into the copy by its own hart, or by the other VS-domain hart,
  takes an access fault (C-4), which a test keeps (5.3).
- **Why.** The copy is the only place from which a restart can take
  the measured bytes: after its activation a VS domain's kernel and
  device tree exist only in its window, which its guest writes (F19),
  and the staging is in no profile. A comparison with the copy alone
  does not see a copy that changed after hart 0's comparison (C-16);
  the comparison with the launch's digests does.

### 4.4 The vocabulary (row 4)

**The decision.** FIDs 2 (resume), 3 (restart), 4 (notify, with `a1`
the bits), and 5 (the receiver's take, which returns its word and
clears it) of the extension `0x08004245`. The answers: success,
`SBI_ERR_DENIED`, `SBI_ERR_INVALID_STATE` (the target's phase, a
pending request, a restarting target: Q17), `SBI_ERR_INVALID_PARAM`,
and `SBI_ERR_NOT_SUPPORTED`. The SBI implementation version moves by
one. A system reset of type cold reboot with reason none, from a
restartable VS domain, is its own restart request, and does not return
on success; reason failure, and any reboot of a VS domain that is not
restartable, keep today's terminal path (Q6). The audit line is hart
0's, apart from the SBI return. **A reading for his decision:** the
guests' Linux `v7.3` reports a panic as that same call, so a
restartable VS domain that panics is restarted; the alternative is a
restartable VS domain booted with a panic timeout of zero, whose panic
ends its run at the budget (the panic reading, below).

| FID | Function | `a0` | `a1` | Allowed by | Success, and when |
| --- | --- | --- | --- | --- | --- |
| 0 | pause | the target | | `pause` | as today: after the target's hart has paused |
| 1 | terminate | the target | | `terminate` | as today: after the target's hart has ended the run |
| 2 | resume | the target | | `enter` | once hart 0 has taken the target's report that its phase is running again; its guest may have run on by then |
| 3 | restart | the target | | `restart` | once hart 0 has taken the target's report that its restart reached its completion point (4.2, steps 17 and 18); the new run may have begun by then |
| 4 | notify | the receiver | the bits | a binding from the requester to the receiver that names every bit | once hart 0 has taken the receiver's report that the bits are pending (4.7) |
| 5 | take | | | the caller's own word | at once, on the caller's own hart: the word in the return's value, and the word cleared |

- **The answers, in the order of their checks** (M18-R11). Each call
  meets the first that applies.
  1. A function of the extension other than 0 to 5:
     `SBI_ERR_NOT_SUPPORTED`, on the caller's own hart, with no audit
     line, as today. FID 5 is local (below).
  2. FIDs 0 to 4, a target that is no VS domain, or a notification with
     no bits: `SBI_ERR_INVALID_PARAM`, with hart 0's audit line, whose
     target run reads `none`.
  3. No grant, no binding, a bit that the binding does not name, or a
     target that is the caller itself: `SBI_ERR_DENIED`, as today. No
     grant or binding can name its holder's own type (A3), and a grant
     of `restart` can name a restartable VS domain alone (validation,
     4.5), so a call that names a VS domain that is not restartable, or
     the caller, ends here.
  4. A target in a phase that the function does not allow (4.1),
     involved in another request or in a notice (4.7), restarting, or a
     request that is stale (4.8): `SBI_ERR_INVALID_STATE`.
  5. Else the decision delivers, and the answer comes with the target's
     report (the table above): success.

  The decision function makes checks 3 and 4 in that order, as
  `be_mvp_mgmt_decide` does today; `domain_request` makes check 2 and
  the staleness of check 4 before it. A system reset takes its own
  table (below): an unknown function of SRST is
  `SBI_ERR_NOT_SUPPORTED`, and a type or a reason out of range
  `SBI_ERR_INVALID_PARAM`, each on the caller's hart with no audit
  line, as today. An audit field that does not apply (a run of no VS
  domain) reads `none`.
- **FID 5 is no request.** It reads and clears the caller's own word on
  its own hart, crosses to no other hart, and gets no audit line; its
  first call in a run arms the doorbell (4.7). So M18-R11's "every
  request gets an answer and one audit line" is read of every request
  that crosses to hart 0 (section 8, item 7).
- **The SBI implementation version** is 7 in `restart`'s images, with
  the extension; every other image keeps its version (6 with the
  extension, 5 without), so that its tokens do not change (D8).
- **The records.** In the rings, each under the scenario's define:
  the requester's MGMT_REQUEST gains the requester's run number and, for
  a notification, the bits; inbound to the target's hart, RESUME,
  RESTART (with the new run's number), and NOTIFY (the sender, its run,
  the bits, and the receiver's run number, or the notice's tag); the
  answer, MGMT_RESULT, gains both runs; outbound to hart 0, RESUMED,
  RESTARTED (the new run's number, its stamp, the earlier run's totals,
  and its dropped bits), and NOTIFIED. Each names the run of the VS
  domain that it is about (4.8).
- **The run word's encoding, by record class** (M18-R6). A management
  record carries its runs as words of its payload, beside today's
  words: each fits the ring's 256 bytes. Every other record about a VS
  domain (LINE, DENIAL, PONG, SHUTDOWN, FAIL, and the input ring's
  records) carries one 64-bit run word first, in `restart`'s images: a
  LINE then holds at most 248 printable bytes, and the hart ends a
  console line at 248; a FAIL's detail is one word shorter; hart 0
  checks the run word, then judges the rest as today (`apply`,
  `line_printable`). The ring's header and its unit do not change, and
  its reserved word stays zero (`mvp/src/mvp-ring.c`). The alternative,
  a run inferred from a record's place before or after RESTARTED in its
  one-writer ring, departs from "every record" and is D-Q9.
- **The audit line** is hart 0's `BE_MVP:MGMT` line, as today, with the
  function's name (`resume`, `restart`, `notify`), the requester's run
  and the target's (` run=` and ` target_run=`), and, for a
  notification, ` bits=`. Each transition has its `BE_MVP:12` line:
  `DOMAIN_RESUMED`, and `DOMAIN_RESTARTED` with the new run's number,
  the bits that the earlier run's word dropped, and the VS domain's
  launch register, which a restart does not move (C-7). A guest's own
  restart is logged as a request of its own, by itself. The capture
  checker learns each form (6.1).
- **The guest's interface.** The plain guest's management module
  (`mvp/guest/mgmt/be-mgmt.c`) gains one ioctl, beside today's, whose
  argument is five 64-bit words: the function, the target, the bits, the
  SBI error code, and the returned value; it makes any call of FIDs 0 to
  5, and refuses one whose unused target or bits word is not zero
  (`-EINVAL`), before any call. It takes the doorbell (4.7). Its pinned
  number is written in the module and in the init, as today's are, and
  the CHERI guest's build compiles none of it, as M15's test write is
  built in the plain guest alone. The guide documents the calls, their
  answers, and the doorbell.

**The resume.** Hart 0 checks the `enter` grant and a paused target
that no other request involves, and posts RESUME. The paused hart, in
its loop in HS mode (`parked()`), takes it, makes its phase running,
raises its doorbell if its word holds bits and the doorbell is armed
(4.7), answers RESUMED, and leaves the loop: its dispatch resumes the
guest from its saved frame through the resume tail, as after any exit.
Nothing is cleared, and no fence is needed: the hart's `hgatp`, its
VMID, and its translations do not change. A `vstimecmp` that passed
during the pause has the guest's timer interrupt pending at the resume,
and the guest counts the pause as time that passed (by reading; no
resume was built).

**The self-reboot's table** (M18-R11). "Own" is the VS domain's own
system-reset call; "peer" a call of FID 3.

| # | Origin | The call | The VS domain | Decision | Completion | The SBI return | Audit |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | own | shutdown, reason none | any | the VS domain stops; the boot goes on (today) | the hart parks | none | `DOMAIN_SHUTDOWN` |
| 2 | own | shutdown, reason failure | any | the boot fails (today) | | none | the failure's line |
| 3 | own | cold reboot, reason none | restartable; no request involves it | its own restart (4.2) | the restart's completion point, which completes the request (4.8) | none: it does not return to the earlier run | `MGMT` by itself; `DOMAIN_RESTARTED` |
| 4 | own | warm reboot, reason none | restartable; no request involves it | as row 3 | as row 3 | none | as row 3 |
| 5 | own | cold or warm reboot, reason none | restartable; a request involves it | refused | the guest runs on | `SBI_ERR_INVALID_STATE` | `MGMT`, refused |
| 6 | own | cold or warm reboot, reason failure | any | the boot fails (today; Q6) | | none | the failure's line |
| 7 | own | cold or warm reboot | not restartable | the boot fails (today) | | none | the failure's line |
| 8 | own | a type or a reason out of range | any | refused (today) | | `SBI_ERR_INVALID_PARAM` | none (today) |
| 9 | peer | FID 3 | restartable; paused or terminated; the grant held; no request involves it | its restart (4.2) | the target's completion point (4.2, step 17), then its new run | success, at the target's report | `MGMT`; `DOMAIN_RESTARTED` |
| 10 | peer | FID 3 | running, stopped, restarting, or involved in a request | refused | | `SBI_ERR_INVALID_STATE` | `MGMT`, refused |
| 11 | peer | FID 3 | no grant | refused | | `SBI_ERR_DENIED` | `MGMT`, refused |

- Row 4 treats a warm reboot as a cold one: a restart keeps nothing in
  either case, and the start state is the only reset that the monitor
  offers (D-Q5).
- For a VS domain's own reboot, hart 0 reads the requester's state
  without the request that it has just made, since that request is the
  restart; it checks the restart attribute in place of a grant. A call
  of FIDs 0 to 4 that names its maker is refused `SBI_ERR_DENIED`, as
  today (check 3).
- At its system-reset exit, a restartable VS domain's hart posts its
  request as it posts any management call, and waits for the answer in
  HS mode. A notification delivered to it meanwhile is taken in the wait
  (4.7). A pause or a terminate that hart 0 delivered before it took the
  request is a record that the hart cannot take while it waits, and the
  boot fails, as it does today for any request that crosses one
  delivered to its maker (`serve_record()`, by reading). So row 5 is
  reached when a notification to the VS domain is pending at hart 0's
  decision. The crossing is kept as today's failure (section 8,
  item 7).
- **The boot's end.** Today the boot ends when every VS domain has shut
  down or been terminated (`complete()`). A restarting VS domain is
  neither, so a decided restart holds back the end until its target
  reports it done, or the boot fails (4.10). A terminated VS domain
  that a peer may still restart does not hold back the end once every
  other VS domain has ended.
- **The panic reading.** The guests' kernel arguments keep
  `panic=-1 oops=panic panic_on_warn=1`, so a panic, an oops, or a
  warning in the restartable VS domain's guest becomes the call of row
  3, which the monitor cannot tell from a clean reboot (C-11). Booted
  with `panic=0` in place of `panic=-1`, its panic timeout is zero: the
  argument sets the kernel's `panic_timeout`
  (`linux/kernel/panic.c:1216`), and a panic with a timeout of zero
  makes no `emergency_restart()` (`:735-743`), so the guest loops, makes
  no call, and its run ends at hart 0's run budget. This page takes the
  first, for the responsible human's decision (section 8, item 7; D-Q6).

### 4.5 The policy notation (row 5)

**The decision.** Q4's and Q8's defaults: `enter` for a resume; a new
`domain` permission, `restart`; and a class `notification` with one
permission, `signal`, whose object names the receiver. A7 stays a
refusing check of the policy checkers, and `Policy.v`'s seal leaves A7
out (F33); in `restart`'s schema alone, A7's rule admits the new
permissions (below). How A2, A3, A5, A6, and A8 read a `signal`
binding is a reading, in Revision 7, each with a negative case of the
policy checker. A VS domain's own restart is allowed by its restart
attribute, and by no rule.

`restart`'s policy, with `anchor`'s types:

```
class domain       { enter switch_to terminate pause restart }
class notification { signal }

allow host_t prot_t : domain { pause terminate enter restart };
allow host_t prot_t : notification { signal };
allow prot_t host_t : notification { signal };
```

- **The grants and bindings**, in the scenario file of schema v6. One
  grant record for each ordered pair of VS domains, as `anchor`'s:
  `{"from": 0, "to": 1, "permissions": [...]}`, the two ends distinct
  VS domains, its permissions a non-empty list without repeats in the
  vocabulary's order (`pause`, `terminate`, `enter`, `restart`); a pair
  named twice is refused, as the v3 parser refuses it today
  (`mvp/tools/policy-check.py`). One binding for each ordered pair of
  sender and receiver: the bits that the sender may set, a 64-bit mask,
  not zero; and, on a binding from a restartable VS domain, one restart
  bit outside that mask, which tells the receiver of its restart and
  which no guest sets (4.7). And the restartable VS domain's attribute,
  which names its copy (4.3). A grant of `restart` whose target is not
  restartable fails validation. The configuration identity covers the
  grants, the bindings, and the attribute. Schema v6 alone selects
  these records and the readings below; the v1 to v5 parsers, analyses,
  and results, and both mutation suites, do not change.
- **A4, unchanged.** `restart`'s scenario gives the need set of each
  of its rules: `domain` {`pause` `terminate` `enter` `restart`} from
  `host_t` to `prot_t`, `notification` {`signal`} each way, beside
  `anchor`'s other needs. A v6 negative scenario whose need set leaves
  out `restart` fails A4 alone (5.3, row 20).
- **A VS domain's own restart** is allowed by its restart attribute, a
  record of the sealed configuration, and by no rule of the policy, as
  a VS domain's own shutdown is allowed by none today. A3 refuses a
  `domain` rule on its source's own type, in each of the three
  checkers (`policy-check.py`, `model/src/policy.c`, and `Policy.v`),
  and stays so. The policy bounds every action of one VS domain on
  another and every binding; the attribute is checked before sealing
  (Revision 7, Part 4), and the configuration identity covers it. A
  self-rule, `allow prot_t prot_t : domain { restart }`, with A3 read
  to admit it, is D-Q4's alternative.
- **A7, read so:** in the policy checkers A7 stays a refusing check,
  and in `Policy.v` it stays out of the seal, each as it is. In a
  scenario of schema v6, whose configuration declares the vocabulary,
  its rule admits the `domain` permissions that name a function of it
  (`pause`, `terminate`, `enter`, `restart`), none of which makes a
  grant, and refuses any other (`switch_to`). In every other scenario
  it refuses any but `pause` and `terminate`, as today, so that its
  verdicts do not change: the policy checker's mutation test and the
  model's differential each add `enter` to `anchor`'s policy and
  expect A7 to fail (section 8, item 7).
- **A2, A3, A5, A6, and A8**, as Revision 7's R7.6 reads them: A2 reads
  a VS domain as the object of class `notification` that its own type
  labels, as it reads it for class `domain` today; A3 refuses a
  `notification` rule whose target is not another VS domain's type; A5
  refuses two bindings to one receiver that share a bit, and a restart's
  bit that a sender may also set; A6 keeps its memory and channel
  comparison as it is, and adds one of its own for notifications: the
  signal relation of the policy's `signal` rules, over the VS domains'
  types, against the relation of the sealed bindings, reporting by name
  a binding with no rule (A8 reports it too) and a rule with no binding,
  apart from the memory and channel findings, which it neither merges
  with nor erases; A8 requires a rule for each grant and each binding.
  Both relations are of the configuration: they show what it declares
  and binds, not what runs, which 5.3's rows 11, 12, 17, and 18 show.
  Each has a negative scenario of the policy checker (5.3). The model's
  executable checker and the differential do not change, and take no
  instance of `restart` (M18-R15).
- **Why.** The plan's defaults. A grant for each function keeps each
  action's authority apart (M18-R1); the binding's object names its
  receiver, so the policy bounds who may signal whom, and the
  configuration's bits stay a mechanism, as the hart binding is.

### 4.6 The decision function (row 6)

**The decision.** Q15's default: the new functions lie in Leaf A's
unit (`mvp/src/mvp-sbi.c`), under the scenario's define, so that every
other image compiles the same tokens; the target digests and the litmus
record are derived again at M18's candidate, and `verify` runs with
every suite before integration.

- **Its inputs and outputs.** `be_mvp_mgmt_decide` today takes the
  sealed grants, the requester, the function, the target, and the
  target's state, and returns a decision: deliver, or an SBI error
  (F10). Under `restart`'s define it gains the requester's restart
  attribute (for its own reboot), the sealed bindings and the bits (for
  a notification), and the target states `restarting` and, for a
  restart, `terminated`; it stays pure, and reads only its arguments.
  The run numbers are checked before it, by `domain_request`, which
  refuses a record of an earlier run (4.8).
- **What else changes in Leaf A's unit**, under the define:
  `serve_record` (RESUME, RESTART, and NOTIFY, each in the phases that
  admit it), `be_mvp_wait_serve` (the paused and terminated phases'
  records), `sbi_srst` (rows 3 to 5 of the table), `sbi_mgmt` (FIDs 2 to
  5), and, for the run word of each record (4.4, D-Q9's default),
  `sbi_dbcn`, the posts of the records, and `count_call` (FID 5's
  class). And in `mvp/src/mvp.h`, a header of both leaves: the
  functions, the permission bits, the record types and their words, the
  target state `restarting`, and the hart's state and counts (6.1). Both
  files are pinned by the target digests (F34), so the change is S3-C's
  stop (i): `verify` with every suite runs before it is integrated
  (7.2).
- **Why.** The decision stays one pure function beside the accepted
  one, in the unit where stage 1 reads it (H22), and its contract is
  the candidate for stage 2 (4.12). The guard keeps every other image's
  tokens, and the re-proof shows that the accepted leaves' verdicts do
  not change.

### 4.7 Notifications (row 7)

**The decision.** As proposed: the sender's call; a record to hart 0;
hart 0's check of the sealed binding; a NOTIFY record to the receiver's
inbound ring, taken at its hart's next tick or exit; the bits ORed into
a word in its private state; and the doorbell `hvip`.VSSIP raised by
its own hart (Q7's stop-3 part named for that one bit). Success means
made pending. A paused receiver keeps its word, and is raised at its
resume; a stopped or a terminated one, `SBI_ERR_INVALID_STATE`; a
restarting one, the earlier run's word is dropped with an audit line,
and a later bit is raised once the new run's module has asked.

**The path, hop by hop.**

1. The sender's guest calls FID 4. Its hart posts the request, with its
   run's number and the bits, and waits in HS mode, as for a pause.
2. Hart 0 takes it from the sender's outbound ring, which names the
   sender (I23), checks the sender's run, and decides (4.6): a binding
   from the sender to the receiver names every bit; the receiver is
   running or paused, involved in no other request, and not
   restarting.
3. Hart 0 posts NOTIFY to the receiver's inbound ring: the sender, its
   run, the bits, and the receiver's run.
4. The receiver's hart takes it at its next tick or exit, or in its
   loop if paused. It checks that the record names its own run, and
   that a binding to its VS domain, in its own published copy of the
   bindings, lets that sender set those bits; else it fails, as for any
   record out of its phase. It ORs the bits into its word, raises its
   doorbell if its VS domain runs and the doorbell is armed, and answers
   NOTIFIED.
5. Hart 0 answers the sender: success. The guest's call returns.
6. The receiver's guest takes the interrupt, clears `sip`.SSIP, and
   calls FID 5, which returns the word and clears it.

Each hop from one hart to another takes up to one period of the taking
hart's tick, as a pause's hops do: "A pause or a terminate takes up to
four hops" (the M11 plan's D-7). Hart 0's service of a pause took
304,106 and 377,843 ticks (C-1), and the last hop, from the raise to the
guest's handler, 299 to 3,444 ticks, most below 800 (C-18). The hops
before the raise were not built.

**The receiver's view.** One 64-bit word, in its hart's private state:
written by that hart alone after the barrier, read by no other hart
(I15 as Revision 7 reads it), and read by its guest only through FID 5.
Repeated notifications coalesce in the word; the doorbell is one bit,
and a raise while it is pending changes nothing (C-19).

**The doorbell** is candidate (a), `hvip`.VSSIP, the VS software
interrupt, raised by the receiver's own hart.

- **Its delegation**, on each VS-domain hart of `restart`'s images, at
  every entry (4.2, step 13): the arm helper writes `hideleg` `0x40` and
  reads it back, and the validator `be_mvp_controls_valid` checks the
  readbacks against `0x40`, each as in every image; then the doorbell's
  route, a helper of `restart`'s alone modelled on `io-service`'s
  (`be_mvp_arch_unit_route`, `mvp/src/mvp-trap.S`), sets `hideleg` bit 2
  and reads it back. Anything but `0x44` fails the boot before READY,
  or before the restart's report, with a register DETAIL, as a failed
  readback does today. The architecture makes bit 2 writable
  (`isa/hypervisor.adoc:352-354`), so a row where it does not stick is
  not a usable row. READY's readback stays the arm helper's `0x40`, as
  `io-service`'s does.
- **Its arming.** The hart raises the bit only once its guest has called
  FID 5 in the current run (its module has asked), so that the guest's
  start, which writes `sip` zero, cannot write a raise away (C-21). The
  word is what counts: the first FID 5 returns every bit that waits,
  armed or not. Arming shows only that the guest asked; it is no proof
  that the guest took a doorbell. A guest may mask or clear its own
  doorbell, and may set it: with `hideleg` bit 2 set, `vsip`.SSIP is an
  alias of `hip`.VSSIP (`isa/hypervisor.adoc:1137-1139`), so a doorbell
  interrupt is not evidence of a notification; the word that FID 5
  returns is.
- **Its pending and enable rules across a restart and a resume.** At a
  restart the word is cleared and the arming withdrawn (4.2, step 2),
  and the entry reset writes `hvip` zero (step 9); bits that arrive in
  the new run before its module asks wait in the word, and the first
  FID 5 returns them. At a pause the bit stays as it was; bits that
  arrive while paused wait in the word, and the resume raises the bit
  if any wait.
- **Every other source is refused.** No other bit of `hvip` is raised,
  `hvien` stays zero, and no guest interrupt file is armed: no
  `hstatus`.VGEIN, no `hideleg` bit 10, and no `hstateen0` bit.
  Doorbells (b) and (c) are left (4.16).
- **The resume tail's exception**, in `restart`'s images alone, as a
  branch of its own beside `io-service`'s owner's branch
  (`mvp/src/mvp-trap.S`, `be_mvp_arch_resume`): `hideleg` exactly
  `0x44` (in place of `0x40`); `hie` within VSTIE and VSSIE; and
  `hvip` with bits 6 and 10 zero (VSTIP and VSEIP), bit 2 (VSSIP)
  admitted. Bits 13 to 63 of `hvip` stay untested, as today; they reach
  no guest while `hideleg` and `hvien` hold none of them
  (`aia/VSLevel.tex:368-378`), and the entry reset writes them zero.
  Every other check of the tail is today's. Step 17 checks the same
  values (4.2).
- **The image check's exception**, in `restart`'s images alone: `hvip`'s
  writers gain the restart's function (step 7) and the receiver's
  raise; `hideleg`'s writers gain the doorbell's route, beside the
  reset and the arm helper, whose write of `0x40` stays as today; the
  tail's `hideleg` rule takes `restart`'s branch (`0x44`) beside today's
  `0x40`; `hvien`, `sstateen0`, `vsiselect`, and `vsireg` are admitted
  in the restart's function alone. Every other image's rules do not
  change (`mvp/tests/check-image.py`).
- **The descriptor and its check.** In `restart`'s partition
  descriptor each VS-domain hart's `interrupts` list gains
  `own-software` beside `own-timer` (`mvp/tools/gen-partition.py`), and
  the independent check requires it there and nowhere else
  (`mvp/tests/check-partition.py`). No physical access profile, no
  firmware call, and no call list changes: this lifts enumerated checks
  of the monitor, not the physical boundary.
- **The guest's side**, as the characterization's module was (C-18):
  the module maps the CPU interrupt controller's hwirq 1 as a per-CPU
  interrupt; its handler clears `sip`.SSIP and calls FID 5. No device
  tree changes.
- **Stop condition 3's last part**, "guest-visible interrupt injection
  beyond each domain's own timer", is decided by name for this one bit,
  in `restart`'s images (section 8, item 2). No guest interrupt file
  carries a notification, so D15's "AIA IMSIC deferred" is not lifted;
  the restart's clearing of the files (4.2, step 7) reads them to their
  start values and routes nothing (section 8, item 6).

**Delivery, for each phase of the receiver.**

| The receiver | Answer to the sender | The word | The doorbell |
| --- | --- | --- | --- |
| Running, armed | success | ORed | raised |
| Running, not yet armed in this run | success | ORed | raised by no one; the first FID 5 returns the bits |
| Paused | success | ORed | raised at the resume |
| Involved in another request | `SBI_ERR_INVALID_STATE` | unchanged | unchanged |
| Restarting | `SBI_ERR_INVALID_STATE` | unchanged | unchanged |
| Stopped, or terminated | `SBI_ERR_INVALID_STATE` | unchanged | unchanged |
| At its restart | (no request) | the earlier run's bits dropped, with the audit line of `DOMAIN_RESTARTED` | withdrawn; armed again by the new run's first FID 5 |

A full ring is judged as today: a hart that cannot post its record
fails the boot, and no wait is on a guest. A coalesced bit is the
design's, not a loss: the word keeps every bit that was set.

**The restart's bit** (Q10): when hart 0 takes a restarted VS domain's
RESTARTED record, it first completes the request that the restart
answers, if there is one (4.8), and then posts, as its own effect, a
**notice**: a NOTIFY tagged as hart 0's, with the restarted VS domain as
its sender, the new run's number, and the restart bit of each binding
from that VS domain, to the binding's receiver where it is running or
paused and involved in nothing else. A receiver that is involved is not
told, nor one that is stopped, terminated, or restarting.

- **It involves its receiver** until its receipt: hart 0 keeps it
  beside the pending request, as one more record of the receiver's
  state, so that any request to that receiver meanwhile is answered
  `SBI_ERR_INVALID_STATE` (4.4, check 4). It awaits no requester, and
  its answer goes to no guest.
- **Its check, at the receiver**: the tag admits exactly one bit, the
  restart bit of a binding from the named sender in its own copy of the
  bindings, and nothing else; an untagged NOTIFY may not carry a
  restart bit. A notice is taken in the receiver's current run, as any
  NOTIFY.
- **Its receipt**: the receiver's NOTIFIED, tagged as the notice's
  answer and naming the sender's new run, ends it, and hart 0 writes an
  audit line: the receiver, its run, and `pending`. A receiver that
  shuts down or fails before its receipt never answers it: hart 0
  drops it at the receiver's SHUTDOWN, with an audit line that says
  `not delivered`. `DOMAIN_RESTARTED` names the receivers to which a
  notice was posted.
- **Its origin**: a notice's form shows nothing of where it came from
  once hart 0 is breached (the table below). No guest can set the bit
  (A5's reading). The peer is told after the restart is complete, at
  RESTARTED, and not at the decision (D-Q7).

**Who can cause each delivery** (M18-R13; Revision 7's R7.4).

| Who | Which bits, to whom | What else |
| --- | --- | --- |
| A sender's guest, through its own hart | the bits that its bindings name, to their receivers, when the receiver can take them | nothing |
| The receiver's own guest | no bit in its word | its own doorbell interrupt, through `vsip`.SSIP: a doorbell is not evidence of a notification |
| HS-mode code on the receiver's own hart, breached | its own doorbell, at any time; any bits in its own word | it can fake its own restart; it reaches no other hart's `hvip` or files (each hart's own CSRs), and no profile holds an interrupt file's page |
| HS-mode code on a sender's hart, breached | a request in its own VS domain's name alone, which hart 0 decides by the bindings | it reaches no receiver's CSRs |
| HS-mode code on hart 0, breached | any bits that some binding to a receiver names, the restart's bit among them, at any time; the receiver's check of step 4 bounds the bits, not their origin or time | it can also resume, restart, pause, or terminate any VS domain in a phase that allows it (R7.4) |

The honest path's tests and the containment tests use witnesses that
are independent of the monitor: the guests' own accounts and the
oracle's reads (section 5).

**Why.** The ring and the receiver's own hart keep every word with one
writer (M18-R7, M18-R8). Candidate (a) needs no PMP entry, no device
tree change, and no guest interrupt file; it runs on every row with the
H extension (C-18). The receiver's own check of each record against
its sealed bindings bounds what a breached hart 0 can set, which R4.3's
sentence no longer covers of M18's images.

### 4.8 Runs told apart (row 8)

**The decision.** As proposed: a 32-bit run number for each VS domain,
in hart 0's data, 1 at boot, advanced by hart 0 at its decision to
restart, before the new entry; carried in every record, answer, and
audit line about a VS domain; the target's hart learns it from the
restart's record; a record that names an earlier run is refused; at
the decision the earlier run takes no new work, and the requests of
its run outstanding, those that hart 0 has taken and those still
queued in a ring, are answered `SBI_ERR_INVALID_STATE`, each with its
audit line, before the restart is posted, but the VS domain's own
request for the restart, which the restart completes (below); a run
number that would wrap fails the boot.

- **Where it lives.** Hart 0 keeps each VS domain's run number with its
  tracked state of that VS domain (`mvp/src/mvp-hart.c`), in its own
  data, which no VS-domain hart's profile reaches (I22 (b)). Each
  VS-domain hart keeps its own run's number in its private state: 1 at
  the first entry, then the number that the restart's record names
  (4.2, step 1). No guest reads or writes either.
- **The point at which the earlier run stops taking work** is hart 0's
  decision. From it until hart 0 takes RESTARTED, hart 0 holds the VS
  domain restarting: a request to it is answered
  `SBI_ERR_INVALID_STATE` (Q17), and hart 0 posts nothing to it. Its
  records in its outbound ring before RESTARTED are its earlier run's,
  taken in that run's name and in order: console lines, denials, a
  pause's answer.
- **Each party's run, and when it is bound** (M18-R6; the plan's
  section 5, row 8).
  - *The requester's* is bound at issue: its hart writes its own run in
    the request, and hart 0 checks it against the run that it holds for
    the requester. A requester's run cannot end while its request is
    queued or outstanding: its guest does not run while its hart waits
    for the answer, a peer may restart it only paused or terminated, and
    a pause delivered to a hart that waits for its own answer fails the
    boot, as today. The check is a guard against a breached hart.
  - *The target's* is bound at issue too, by the request's place in its
    requester's outbound ring. At each decision to restart a VS domain
    T, hart 0 acquires the head of each other VS domain's outbound ring,
    as it acquires heads today, and keeps it as T's mark for that ring:
    a position in the ring's free-running count of bytes, the reader
    view's `limit` after `be_mvp_ring_acquire` (`mvp/src/mvp-ring.h`). A
    record's place is the view's `cursor` before its `be_mvp_ring_take`;
    neither needs a change of Leaf B. A request that names T, and that
    hart 0 takes from that ring at a position below the mark, was
    published before T's latest restart was decided: it was issued
    against an earlier run of T, and is stale. It is refused
    `SBI_ERR_INVALID_STATE`, with an audit line that names T's current
    run and says `stale`, and is never retagged. Hart 0 posts RESTART
    only once it has taken each such ring up to T's mark for it, so that
    every stale request is refused, with its answer and its audit line,
    before the new entry (the plan's section 5, row 8). The records
    below a mark were published before the decision: hart 0 takes them
    by its own drain, in its usual order, and waits on no guest, and
    they are at most one ring's capacity for each other VS domain
    (4.10). The mark is checked at every take all the same: a request
    below it, taken after RESTARTED, is refused as stale too (5.3, row
    9). A request published after the mark is decided against T's phase
    when hart 0 takes it: restarting, it is refused (Q17); after
    RESTARTED, it is of the new run. The marks are one position for each
    ordered pair of VS domains, in hart 0's data.
  - Hart 0 keeps the target's run, so bound, with the pending request;
    the order carries it; the target's report must name it; and the
    answer carries both runs to the requester and to the audit line.
  - A notification names both parties' runs: NOTIFY carries the sender,
    its run, the bits, and the receiver's run. The receiver checks its
    own run and its copy of the bindings; the sender's run is checked by
    hart 0 at issue and carried to the audit line.
- **The work in flight at the decision, case by case** (I47 (e)).
  - *A pending transaction that involves the target* (a request that
    hart 0 has taken, whose order or answer is outstanding): none, since
    a restart is decided only when no request involves its target (4.4).
    Hart 0 still checks: one found is answered `SBI_ERR_INVALID_STATE`,
    with its audit line, before RESTART is posted. The test of this
    guard seeds the state that the rule keeps out: a switch that skips
    the involvement check at one decision (5.3, row 10).
  - *A request queued and not yet taken* that names the target: stale by
    the mark, and refused when taken, which is before RESTART is posted
    (above).
  - *The VS domain's own restart request*: hart 0 takes it as any
    request, holds the requester awaiting its answer, decides, and posts
    RESTART. It posts no answer to the earlier run: the requester's hart
    takes RESTART in its management wait, which ends the wait, and the
    request is completed by the restart. At RESTARTED hart 0 clears the
    awaiting state and the pending record without `settle`, and its
    audit line says that the restart completed the request.
  - *A record of the earlier run that is neither*: a request from a
    paused or a terminated VS domain's ring, or a report or an answer
    that names a run other than the one bound. Hart 0 writes an audit
    line that names the record and its run, then fails the boot as for
    any malformed record; a VS-domain hart that finds one fails the boot
    likewise (4.10).
- **The checks, at each record's issue and at its consumption.**

| Record | At its issue | At its consumption |
| --- | --- | --- |
| A request (MGMT_REQUEST) | the requester's hart writes its own run, its next sequence number, the function, the target, and, for FID 4, the bits | hart 0: the ring names the requester (I23); the run is the one that hart 0 holds for it, and the sequence the next; the requester runs and has no other request outstanding; the request's place is at or above the target's mark (above). Then the decision (4.6), which reads the target's run and phase |
| An order (PAUSE, TERMINATE, RESUME, RESTART, NOTIFY) | hart 0 writes the requester, the target's run as bound (for RESTART, the new one), and, for NOTIFY, the sender, its run, and the bits, or the notice's tag (4.7) | the target's hart: its phase admits the record; the run is its own (for RESTART, its own plus one); for NOTIFY, its copy of the sealed bindings lets that sender set those bits |
| A report (PAUSED, TERMINATED, RESUMED, RESTARTED, NOTIFIED) | the target's hart writes its run (for RESTARTED, the new one), the requester, and its counts | hart 0: the ring names the target; a request of that function from that requester is pending on it, or the record answers hart 0's own notice (4.7); the run is the one bound (for RESTARTED, the one that it decided) |
| An answer (MGMT_RESULT) | hart 0 writes the requester's run, the sequence, the target's run as bound, and the SBI error code | the requester's hart: it awaits that sequence; the run is its own; the code is one of the answers |

  A check that fails, on either side, is a record out of its phase or
  malformed, and fails the boot after its audit line, as such a record
  does today: nothing is retagged, and nothing of one run is taken as
  another's (I49 (d)). The one exception is a stale request, which is
  refused, as above.
- **What starts again with a run, and what goes on** (a pause
  interrupts a run, and does not end it: a resume goes on with the same
  run and its counts).

| State | At a restart | Kept for the boot |
| --- | --- | --- |
| The run number | the new one: on the target's hart at step 1, in hart 0's tracked state at its decision | |
| The VS domain's exits against the exit ceiling; its counts of lines, denials, and management requests; its request sequence (`counts.mgmt`) | zero, on its hart at step 2 and in hart 0's tracked state at RESTARTED; the earlier run's totals are in RESTARTED and `DOMAIN_RESTARTED` | |
| The entry's stamp (`entered`) | the hart writes it before step 18, and RESTARTED carries it, in place of the first entry's ENTERED; hart 0 keeps it for the run | |
| READY | not posted again: the restart is the hart's own, and no barrier waits on it | |
| PING and PONG | hart 0's record of the PONG is cleared at RESTARTED; the new run's first line brings a PING, and its shutdown needs that run's PONG, as at boot | |
| The console | the earlier run's partial line is flushed before the restart, as before any transition (`serve_record`), so its lines are all the earlier run's; the capture checker judges each run's lines in turn | |
| Console input not yet read | the bytes in the input ring are the earlier run's, and are dropped and counted in RESTARTED, where the VS domain has console input | |
| FID 5 | a count of its own in the hart's counts, reported in RESTARTED and SHUTDOWN; it advances no request sequence | |
| Hart 0's counts for the boot, the run budget, the rings' positions, and the marks | | kept |

- **No wrap** (Q16). A decision that would carry a run number past
  2^32 − 1 fails the boot. The check is made at every decision, whatever
  the timing. The sampled cost of a restart (about 5.0 million ticks,
  C-9, an observation and not a bound) suggests that hart 0's run
  budget of 2^32 ticks holds fewer than a thousand restarts; the guard
  does not rest on that.
- **Why.** The run number is the generation of Part 6's item 6, kept
  where only hart 0 writes it, and checked at both ends of every hop
  (M18-R6). Today's sequence numbers tell a VS domain's requests apart;
  they cannot tell its runs apart, since a restarted hart starts its own
  again.

### 4.9 The peers (row 9)

**The decision.** As proposed: the first-entry frame and the published
generation immutable, the restart copying from them; the rings not
reset, the earlier run's records drained and answered at the decision;
a declared page that the restarted VS domain writes cleared, one that a
peer writes kept; the peer told by a notification bit that the sealed
configuration binds (Q10). Retentions that a peer can see go into the
limit.

| What | Its writer | Its readers | Across a restart | Across a resume |
| --- | --- | --- | --- | --- |
| The published first-entry frame and generation (the hart's block) | hart 0, before the barrier | the VS domain's hart | immutable; the restart copies from them (4.2, step 16) | unchanged |
| The saved frame | the VS domain's hart | that hart | set from the first-entry frame | kept: the resume goes on from it |
| The hart's private words (phase, run, word of bits, counts) | that hart | that hart | the first entry's, with the new run (steps 1, 2) | the phase made running; the rest kept |
| The pristine copy, the launch's digests, the bindings' copy | hart 0, before the barrier | the VS domain's hart | immutable | unchanged |
| Its outbound ring | its hart (head), hart 0 (tail) | hart 0 | not reset; hart 0 takes the earlier run's records, in order, before RESTARTED | unchanged |
| Its inbound ring | hart 0 (head), its hart (tail) | its hart | not reset; the earlier run takes the records that were posted before RESTART, in order | unchanged |
| Its word of bits | its hart | its guest, by FID 5 | cleared; the bits dropped are in `DOMAIN_RESTARTED` | kept; raised at the resume |
| A peer's word of bits | the peer's hart | the peer's guest | kept: bits that the earlier run set stay, with nothing that says which run set them | kept |
| `restart`'s response page (VS domain 1 writes it, VS domain 0 reads it) | VS domain 1's guest | VS domain 0's guest | cleared by step 4; after the clear, zero until the new run writes it; during it, any mix (below) | kept |
| `restart`'s request page (VS domain 0 writes it, VS domain 1 reads it) | VS domain 0's guest | VS domain 1's guest | kept: the new run may read what VS domain 0 wrote for the earlier one | kept |
| Hart 0's tracked state of the VS domain | hart 0 | hart 0 | the run advanced; restarting until RESTARTED | paused, then running at RESUMED |

- **What tells a peer of a restart, and what else it can observe.**
  The notice is the one message about a restart, and it reaches only a
  receiver that a binding names (4.7). Other effects of an authorized
  lifecycle action can be observed without a binding, and are named,
  not claimed absent: the answers to the peer's own requests (one to a
  restarting VS domain is refused, Q17, as one to a paused VS domain is
  today), the clearing of a page that the restarted VS domain wrote,
  and the time. The answers and the page are effects of grants and of
  a declared page that the sealed configuration gives; what a peer
  learns from the time is deferred (Revision 7's R7.4).
- **What order a peer may rely on: none.** No order is promised between
  the restart's stores and a peer's guest's loads: a peer that reads
  the response page while it is cleared may see any mix of the earlier
  run's words and zero, and nothing that the monitor tells the peer
  (the notice, an answer) is ordered by this design before or after
  those loads. No guest-visible order is claimed, so no ordering
  premise and no litmus test is added. The page's state at the cut
  point is shown by the oracle's read of the stopped machine (5.3, row
  17), apart from any guest's view.
- **The retentions**, for the limit (5.5): bits that an earlier run set
  in a peer's word, taken after the restart with no mark of the run;
  and a page that a peer wrote for the earlier run, which the new run
  may read. Under the run budget, a peer also learns how long the
  restart took.
- **Why.** No shared word is added: the work is carried in today's
  one-writer records, and every published word stays immutable
  (M18-R7, I50 (b)). A restart clears what its VS domain wrote, which is
  of its earlier run (M18-R4); it keeps what a peer wrote, so that no VS
  domain can erase a peer's output by restarting itself. The peer is
  told by a binding alone (Q10's default), so the sealed configuration
  bounds who is told of a restart; what else a peer can observe is
  named above.

### 4.10 Each failure's result (row 10)

**The decision.** M18-R9: a residue after the clear or the copy, a
restored range unequal to its launch digest, a failed install
readback, or a failed control readback fails the boot; no VS domain runs
from a partly cleared or placed state; every wait is bounded, none on VS
or VU mode.

| Failure | Found by | Result |
| --- | --- | --- |
| The copy unequal to the staged bytes, at hart 0's fill | hart 0, before the barrier | the boot fails; no VS-domain hart starts |
| The restart's record out of phase, of another run, or for a VS domain that is not restartable | the target's hart, step 1 | the boot fails |
| A non-zero residue after the window's or a declared page's clear | the target's hart, steps 3 and 4 | the boot fails, with a register DETAIL |
| A placed range unequal to the copy | step 5 | the boot fails |
| A placed range whose digest is not the launch's | step 6 | the boot fails |
| A readback of the interrupt state, the entry reset, the install, or the controls | steps 7, 9, 11, and 13 | the boot fails, as at the first entry |
| A full ring, at a record of the restart, the resume, or a notification | the posting hart | the boot fails, as today |
| A record of an earlier run, or out of its phase | either end of the hop (4.8) | the boot fails |
| A run number that would wrap | hart 0, at the decision | the boot fails |
| The requester's wait passes its window | the requester's hart | the boot fails, as today |
| A report or a notice's receipt not taken within the run budget | hart 0's run budget | the boot fails, `run-timeout` |
| The tail refuses a control after the report (a defect: no code changes a control between step 17 and the tail) | the tail | the boot fails, after RESTARTED; the capture shows the report, then the failure |
| A copy that overlaps, is not 4 MiB, or is read by a second hart; an Image longer than `0x3ff000` | the partition checker, the generator | the build fails |

- **How a hart fails the boot.** As any hart's failure does today: its
  FAIL record, hart 0's acknowledgement within its window, and
  `BE_MVP:FAIL`. A failure of the restart path leaves no VS domain
  running from it: each of its checks comes before its completion point
  (step 17), which comes before its report and the tail; the tail
  checks again what step 17 checked (4.2).
- **The waits, each with its bound and its owner.** Nothing waits on a
  guest (I44): a notification is answered once it is made pending,
  whatever the receiver's guest does.

| Wait | Who waits | Bound | When it passes |
| --- | --- | --- | --- |
| The answer to a request of FIDs 0 to 4 | the requester's hart, in its management wait | `BE_MVP_FAIL_ACK_TICKS`, 2^24 ticks, restarted only when hart 0 takes a record from the requester's own outbound ring (`be_mvp_ack_wait_step`): once the request is taken, the target's work extends nothing | the requester's hart fails the boot (class MGMT), as today |
| Hart 0's drain to the marks, before it posts RESTART (4.8) | hart 0, which never blocks: the restart is state in its control loop | the records below the marks, published before the decision: at most one ring's capacity for each other VS domain, taken by hart 0's own steps | its requester's window, above, while the requester waits; for a VS domain's own restart, that is the restarting hart's management wait. M18-3b measures it with the path |
| A VS domain's own restart, once RESTART is taken | none: the restarting hart does the work itself, in HS mode, and waits on no other hart | | |
| A target's report, and a notice's receipt | hart 0, which never blocks: each is state in its control loop | the run budget, 2^32 ticks (`be_mvp_control_wake`) | the boot fails, `run-timeout` |
| A FAIL record's acknowledgement | the failing hart | its window, as today | its terminal path; where no FAIL record fits its ring, the run budget ends the boot |

  **The margin is not established.** The window is 16,777,216 ticks.
  The restart's steps took about 5.0 million under emulation before
  step 6's hash (C-9, observations, not bounds), and the hash, the
  notices, and the last hops are not measured. On each row of 4.13,
  M18-3b measures a VS domain's own restart, from its request to hart
  0's taking of RESTARTED, the hash included; M18-3c a peer's request,
  from its call to its answer; and M18-3d the notices. If the window
  does not hold a path with the margin that its package states, that
  is a stop of the package for the responsible human: no run of record
  leans on the run budget for it. On the board none of it is known.
- **A failed restart** fails the boot. It never leaves the VS domain
  stopped, since a stopped VS domain's hart parks in a loop that reads
  no ring (`mvp/src/mvp-trap.S`), and a restart that half ran would
  leave a peer's requests unanswered.
- **The boot's end** waits for each decided restart to report, or fails
  (4.4).
- **Why.** M18-R9 and I52: every failure that could leave a partly
  cleared or placed state comes before the new entry, and fails closed.
  Failing the boot rather than stopping the VS domain keeps the
  accepted end of a run, whose capture and boundary judges are today's.

### 4.11 The measurement and the claim (row 11)

**The decision.** Q9's default: no record and no register; the claim
rests on M18-R5, its witness the restored ranges read by the oracle at
the cut point against the build's Image and device tree.

- I19 and I20 stand. The log closes before `BE_MVP:07`; a restart adds
  no record and extends no register. A restart's run keeps the launch
  register: the register at the barrier equals the digest in
  `DOMAIN_TERMINATED` and the register at the terminal line, across a
  restart (C-7).
- A re-placement is not another measurement. What the restored bytes
  are rests on three things: hart 0's fill and comparison of the copy
  before the barrier (I48 (b)); the copy's row, read-only and in one
  profile (4.3); and the restart's comparison with the digests that hart
  0 measured at launch (I48 (d)). The witness outside the monitor is the
  oracle's read of the restored ranges at the cut point, against the
  build's Image and device tree (5.3).
- The `DOMAIN_RESTARTED` line says that a restart placed the bytes
  again, and gives the launch register, which it does not move.
- The claim's words, and its limit: 5.5.

### 4.12 The model (row 12)

**The decision.** New modules beside the accepted ones: the lifecycle
(pause, resume, terminate, restart) and the notification as transitions
with the run number, M18-R15's obligations, the three orders of row 2
as named premises; no litmus test unless a shared word is added (none
is). Stage 1 is not asserted of M18's images (Q14).

**The model.** New modules under `model/proof/` (`Lifecycle*.v`),
beside the accepted ones, which are not edited. They import the
standard library alone, as M16's do.

- A configuration is a set of VS domains, each with its phase, its run
  number, its grants, its bindings, its restart attribute, and its
  word of bits. The control hart's state holds each VS domain's run and
  phase, and the requests in flight.
- Each action of 4.4 is a transition: a request, the decision, the order
  to the target's hart, its report, and the answer. A restart is a
  decision, then one step of the target's hart from its decided run to
  the start state, which ends at its completion point (4.2), then its
  report. A run is any interleaving of the harts' steps.
- A notification is a request, a decision against the bindings, the
  receiver's step that ORs the bits into its word, and the answer.

**The obligations** (M18-R15), each a statement about the model:

| Obligation | Stated for this model | Changed antecedent, named |
| --- | --- | --- |
| An entry after each named lifecycle event | After a resume, the VS domain's next entry is from its saved frame; after a restart, from the start state and the first-entry frame, with the run advanced; after a pause, a terminate, or a shutdown, no entry until a resume or a restart | Stage 1's P6, by which a parked hart takes "no exit and no entry again", replaced in this model |
| Authority immutable | No transition changes a grant, a binding, a restart attribute, a copy, or a profile | none |
| Request safety kept | Every action that takes place was decided by the control hart, for a requester that holds its grant or binding (or, for its own restart, its attribute), on a target in a phase that the action allows; at most one request involves a VS domain at a time | the phases and the functions of U6 |
| First-entry freshness for each run | Each run's first entry finds the start state of 4.2's matrix in the model's state: nothing of an earlier run but what the start state keeps; each record, answer, and notification names one run, and none is taken by another | "first entry" read of each run, not of the boot |
| An install before each entry | A hart's state holds an explicit predicate, `installed`, set by the install of its sealed root and its readback; an entry, the first or one after a restart or a resume, is enabled only where `installed` holds of the hart's sealed root, and no transition between that install and the entry clears it | a model assumption: the restart is one step whose post-state has `installed`. The compiled order (install, fence, readback, then the tail) rests on the image checker's rules and 4.2's orders, not on the proof |
| No wait on a guest | No transition of a restart, a resume, or a notification has a guest's step among its antecedents: each is enabled by the harts' own steps alone | the model has no clock: the waits' bounds rest on 4.10 and M18-3b's measurements, and are not proved |

**The premises,** each with what discharges it:

| Premise | Discharged by |
| --- | --- |
| The three orders of row 2: `fence.i` after the Image is written; `hfence.vvma` for the VMID before the new entry; `hfence.gvma` with the install | the image checker's rules on their sites (6.1): named, and not proved. No run shows them (4.2) |
| The harts run the monitor's code, in 4.2's order and 4.7's hops | the image checker's rules: semantic checker. Against a breached hart, Revision 7's R7.4 |
| The rings carry each record whole, in order | Leaf B and the accepted ring's litmus tests, unchanged |
| A run number does not wrap | the guard of 4.8 |
| The interleaving: each step reads what the steps before it left | nothing: sequential consistency, labelled as stage 1's is |

No new shared word is added (4.9), so no new ordering premise appears,
and no litmus test is added.

**The gate.** A script of their own (`model/tests/run-lifecycle.sh`), as
M16's (`model/tests/run-mapping.sh`). It compiles the modules, and
refuses: a statement that is not closed under the global context, by its
report of assumptions; a named obligation of the table above without its
statement, or a statement without its report; and an escape, by the
accepted escape pattern, read from `model/tests/run-proofs.sh` and shown
to catch its own case first, as M16's gate reads it. One line of
`model/Makefile` runs it in `./be model-check`. It keeps the no-axiom
boundary (M18-R15). No accepted module, no accepted gate script, and no
differential changes, and no accepted proof takes a new instance by
implication.

**Candidates for later stages** (the plan's section 12), with nothing
decided for them: for a contract proof, the decision function under
`restart`'s define (4.6); for a cut-point contract, the restart's
function on the target's hart, from the restart's record to its call of
the tail.

**What the proofs do not give.** They are about the abstract model. No
replay of a monitor run is called a proof of new C. Stage 1's model,
Model 0.2, and Model 0.3 are of the configuration sealed at boot and of
the accepted images; their statements are not asserted of M18's images
(the plan's section 12), and stay as they are for every other image.

### 4.13 The scenario (row 13)

**The decision.** Q13's default, `restart`: `anchor`'s shape without
the secret page, VS domain 1 restartable; its hart 2 holds nine own PMP
entries with the copy.

| | VS domain 0 | VS domain 1 |
| --- | --- | --- |
| Type | `host_t` | `prot_t` |
| Hart, VMID | 1, 1 | 2, 2 |
| Window | GPA `0x80000000`, HPA `0x110000000`, 64 MiB | GPA `0x80000000`, HPA `0x114000000`, 64 MiB |
| Request page, GPA `0x84000000`, HPA `0x118000000` | writer | reader |
| Response page, GPA `0x84001000`, HPA `0x118001000` | reader | writer |
| Grants | pause, terminate, resume (`enter`), restart, on VS domain 1 | none |
| Restartable | no | yes; its copy at HPA `0x108c00000`, 4 MiB |
| Bindings it sends | to VS domain 1, bits 0 to 31 | to VS domain 0, bits 0 to 31, and bit 63 as its restart's bit |

- **What is left out** with the secret page (`0x84002000`): the secret,
  the `secret_t` type and its rule, and the `measurement` block's
  secret-page input. The guests' arguments name the request and the
  response pages alone (`be.pages`), and VS domain 0's denied accesses
  no longer include a load of the secret.
- **The schema.** `gen-scenario.py` holds an `anchor`-shaped file
  (`be-mvp-scenario-v3`) to exactly three pages, a secret, and a
  measurement block that holds the secret page; v4 and v5 drop the
  secret and the measurement but add units or states. So the shape
  takes a schema of its own, `be-mvp-scenario-v6`: `anchor`'s, without
  the secret, with the measurement block's inputs the Image and the
  device tree, and with the restart attribute, the copy's extent, the
  grants of a resume and a restart, and the bindings (D-Q1). VS domain
  1 keeps its `measurement` block, which names its Image, its device
  tree, and the configuration identity, without the secret page.
- **The policy** is 4.5's. **The PMP entries**, by the partition tool
  on `anchor`'s file with the secret left out (no `restart` file was
  written): hart 2 holds nine own rows with the copy, so 14 of 16
  entries under plain PMP and 15 under Smepmp; harts 0 and 1 hold eight,
  13 and 14 (4.3).
- **The arguments.** VS domain 1 keeps `panic=-1 oops=panic
  panic_on_warn=1` (4.4, the panic reading). The guests' role programs
  make the scenario's calls, as `anchor`'s do: VS domain 0 notifies,
  pauses, resumes, terminates, and restarts VS domain 1; VS domain 1
  notifies VS domain 0, takes its own notifications, and reboots
  itself (6.1).
- **The script across runs.** Each run of VS domain 1 starts from the
  same Image, device tree, and arguments, so nothing of its own tells it
  which run it is, and no new call or argument tells it. Its role
  program reads a stage word in the request page, which VS domain 0's
  guest writes, VS domain 1's reads, and a restart keeps (4.9). VS
  domain 0 writes the next stage before each action that ends VS domain
  1's run. Before a reboot of its own, VS domain 1 writes its intent in
  the response page and waits until VS domain 0 has written the next
  stage; it then reboots, and its new run takes that stage's script
  (5.2, run 4: a reboot in the first stage, none in the second). This
  uses the two declared pages, each in its declared direction, and no
  new right or call; the run number is not told to a guest. The monitor
  waits on none of it: each transition completes whatever the scripts
  do, and a script that stalls ends at the run budget.
- **The machine rows** are `anchor`'s: `k3-like`, and `rva23` and `plic`
  with the boundary off, as the gates run them; and `k3-like-smepmp`,
  for the copy's entry under Smepmp. The characterization ran the
  restart on all four (C-6), and doorbell (a) on all but
  `k3-like-smepmp` (C-18). GCC's and Clang's images, as `anchor`'s. The
  CHERI variant does not build `restart` (4.18).
- **Why.** The plan's default. `anchor`'s shape has a grant holder and
  a target on harts of their own, and the characterization ran its
  restart there (C-7); the secret page is left out because a restart of
  a VS domain that holds one is out of U6 (4.1). Today's scenarios do
  not change.

### 4.14 The tests (row 14)

**The decision.** A test switch that stops the machine at the cut
point for the oracle; M18-R16's list, each with its control; a guest
interrupt file read at the cut point by the hart's own CSR accesses.

- **The switches** are monitor code under `BE_MVP_RESTART_TEST_<NAME>`,
  each in a test image of `restart`'s alone, as M16's are under
  `BE_MVP_REMAP_TEST_<NAME>`: the stop at the cut point; the seeds of
  the hart's state before a restart, and a step or a step's write left
  out (5.3, rows 1, 2, 4, and 17); a check's expected value changed
  (row 3); a corruption of the copy, with when it is seeded (row 4); a
  record of an earlier run (row 8); RESTART posted before the drain to
  the marks, with a ring held across it (row 9); the involvement check
  skipped at one decision (row 10); the doorbell raised at the cut point
  (row 18); the launch register extended once (row 19); and the
  hostile-monitor hooks (row 16). No image of record holds a switch,
  and the image checker refuses a switch outside a test image.
- **The stop.** At the completion point, after step 17 and before the
  report, the hart writes a dump into its block: its CSRs, and, for each
  of its guest interrupt files (1 to 7 in the boundary-on image, none in
  the off copy), its `eidelivery` and `eithreshold` and the OR of its
  `eip` and of its `eie` registers, read by its own `vsiselect` and
  `vsireg` with `hstatus`.VGEIN set to the file's number and then
  restored. It then ends the boot by the monitor's failure path with a
  register word that names the stop, and posts no report. The oracle
  reads the stopped machine: the dump, the CSRs by name as the failure
  path left them, the window by `pmemsave`, the copy, and the declared
  pages, as it read the characterization's stops (C-13).
- **The cases** are section 5's; each has its attack, a witness outside
  the monitor, and its control.

### 4.15 Revision 7 (row 15)

**The decision.** Revision 7 holds the object classes (the run, the
notification) and the restart attribute; I-numbered invariants for
M18-R3 to M18-R10; the triggers for U6, evaluated with a checklist
from the project's own analysis notes, which are not public; the
attackers of M18-R13; and the accepted sentences that M18's images make
untrue of themselves alone, each named with its words.

Revision 7 is appended to `planning/security-model-v1.md` at its own
commit, with the claim ledger's pin of that file and the pin's note;
the row's claim, methods, and non-claim do not change. Its sections:

- **R7.1**, the classes: the run, new; the notification's, the VS
  domain's, the memory's, and the interrupt's instances for U6.
- **R7.2**, I46 to I53: the hart and its profile kept (I46), the start
  state (I47), the measured bytes (I48), runs told apart (I49), the
  peers (I50), notifications (I51), bounded and fail-closed (I52), and
  the log standing (I53). R7.3 says what would show each.
- **R7.4**, the threat model: what each of Revision 4's attackers can do
  with U6. It resolves Part 1's required containment by A6's reading,
  and says what R4.3's sentence becomes of M18's images.
- **R7.5**, five rows of the trusted computing base; **R7.6**, Parts 2
  to 7 for U6, with the triggers' table, what would make each fire, and
  the checklist's evaluation; **R7.7**, the readings, and the sentences
  that M18's images make untrue of themselves alone; **R7.8**, what it
  does not change.

Neither trigger fires for U6: nothing is created, delegated, or taken
back while the system runs, and every right is a sealed record (R7.6,
Part 5). The sentences that it names are listed in section 8, item 8.

### 4.16 What is left (row 16)

**The decision.** The plan's section 1 list, kept; and, by name: a
restart on a guest's failure (Q6) and the panic reading of 4.4; a
unit's owner (Q12); M16's changes (Q11); doorbells (b) and (c); the
board.

- **From the plan's section 1:** U3 proper (creating a VS domain,
  assigning a region, creating a channel, or revoking a grant while the
  system runs; a delegation envelope that is not empty; relabeling; a
  policy update); a hart started, stopped, or suspended after the
  barrier; a profile changed within a boot; M-mode code, or any change
  of the firmware; the restart or the resume of a VS domain that owns
  a unit, and the M15 plan's Q8, with its two triggers and the
  restart's order; a change of mappings that a request chooses; a
  measured restart; the restart of a VS domain that holds a secret
  page.
- **A restart on a guest's failure** (Q6): a system reset with reason
  failure, and a fault, end the boot as today. Under `panic=-1` a
  panic asks for a restart, by the same call as a clean reboot (4.4).
- **The restart of a unit's owner** (Q12), and a restart in a
  configuration that declares M16's changes (Q11): each in a plan of
  its own.
- **Doorbells (b) and (c).** A guest interrupt file's identity needs
  D15 named and `hstateen0` armed; a local interrupt 13 to 63 needs
  `hvien`, and the CPU interrupt controller's view of it differed by
  machine row (C-20). Each needs a plan of its own.
- **The M16 design's 4.20**, the rest of it, as the plan's section 12
  lists it: who may ask for a change of mappings, and in what words; a
  change that an event starts, or beside management requests; a state
  made while the system runs, and its envelope; a change of a page
  inside a window, or that a guest's kernel maps; a page cleared
  between two holders; a private frame passed between VS domains; a
  change that names a paused, terminated, or stopped VS domain; a
  failed step's other results; and the device side, built. M18 takes
  only "the restart of a VS domain".
- **The board.** Nothing of M18 runs there.

### 4.17 The build (row 17)

Section 7: the work packages, the inventory, the soft limits, the
points of re-proof, and the gates.

### 4.18 CHERI (the plan's rule 15)

**The decision.** The restart and the notification stay off in the
CHERI variant: its monitor's `check` builds no `restart` image, and the
CHERI guest's build compiles none of the module's new calls, as M15's
test write is built in the plain guest alone (4.4). The CHERI check
stays a gate (7.3). M18 uses no CHERI mechanism. A restart resets or
keeps each class of a hart's state by 4.2's matrix; it clears no
capability register, and implies nothing of a capability machine. The
design's authority, one sealed grant for each action on each target,
held by the requester's own type, is bounded as CHERI's role authority
is (D12).

## 5. The evidence

The witnesses are independent of the monitor: the guests' own accounts
on their consoles, the oracle's reads of the stopped machine, the
capture checker on the console, and the boundary judge on each hart's
PMP and M-mode's commit records. A record that a breached hart writes
shows nothing. A test image's run is judged by `restart`'s own judge,
`mvp/tests/check-restart.py`, as M16's are by `check-remap.py`; every
run of record is judged by the capture checker with `restart`'s rules
and by the boundary judge. Each row runs in `./mvp/mvp check`.

### 5.1 For each invariant of Revision 7

| Invariant | Shown by |
| --- | --- |
| I46, the hart and its profile kept | the boundary judge on every restarted and resumed boot (each hart's PMP at the end against its expected table; M-mode's commit records), adversarial test; the image checker's rules on the restart's function, semantic checker (6.1) |
| I47, the start state | 5.3, rows 1 to 3, the dump and the oracle at the cut point, adversarial test; the matrix's static rules, semantic checker; the orders of 4.2, by reading alone (5.4) |
| I48, the measured bytes | 5.3, rows 4 and 5; the oracle's read of the restored ranges against the build's files at every cut point, emulation |
| I49, runs told apart | 5.3, rows 8 to 10, adversarial test; proof about the abstract model (4.12) |
| I50, the peers | 5.3, rows 17 and 21; the published words immutable, semantic checker (the partition checker's rows) |
| I51, notifications | 5.3, rows 11 to 14 and 18, adversarial test; the hostile-monitor images (row 16) |
| I52, bounded and fail-closed | 5.3, row 3, and the other seeded failures, each ending the boot with its named failure; the waits, by reading and by the measurements of M18-3b to M18-3d (4.10) |
| I53, the log stands | 5.3, row 19 |

### 5.2 The runs of the honest path

Each run of record is `restart`'s image on the rows of 4.13. Its
witnesses are the guests' own accounts (each guest prints its count and
its `time` before and after each action, and each notification that it
takes, with its bits), hart 0's audit lines, and the capture checker's
rules for them.

1. VS domain 0 pauses VS domain 1 and resumes it: the guest goes on from
   its saved frame and reaches its own end.
2. A pause longer than the paused guest's next timer: its timer
   interrupt is pending at the resume, and is taken.
3. A second pause after a resume, then a terminate of the paused VS
   domain (today's path), then VS domain 0's restart of it: the new run
   reaches its init and its end.
4. VS domain 1's own reboot, and its panic under `panic=-1`: each
   restarts it.
5. Notifications both ways, some coalesced; one to a paused receiver,
   raised at its resume; the restart's notice, made pending at VS
   domain 0 and taken once by its FID 5.
6. Successive transitions, with records in both rings across each: a
   restart of VS domain 1, a pause and a resume of its new run, a
   notification to it, and a second restart; each run's lines judged in
   turn.

Each guest's script is chosen by 4.13's stage word, and each run's
witness says which run it is by the stage that it read.

### 5.3 The negative cases

| # | Case (M18-R16) | The attack or the seeded defect | Witness outside the monitor | Control |
| --- | --- | --- | --- | --- |
| 1 | A restart that leaves a byte of the run before | A first run whose guest fills its window and its response page with canaries; then a restart | The oracle at the cut point: the window by `pmemsave`, the Image and the device tree against the build's files, every other word zero, no canary left; the hart's CSRs and its dump | N, steps 3 to 8 left out by a switch: the canaries are found, and the new run fails (C-15) |
| 2 | Each class of the hart's state, seeded | One image for each seed, at the reboot: `hvip`.VSSIP with a past `vstimecmp`; in the boundary-on image, local interrupt 13 by `hvien` and `hvip`, each of files 1 to 7's identity, pending and enabled, and `sstateen0` | The dump and the oracle at the cut point: each class at its start value | The same seed with step 7's write of that class left out: the dump shows the seeded value at the cut point. A state read: nothing is routed to the guest, as 4.7 keeps it |
| 3 | A failed check | One image for each check that a test can make fail: a residue (steps 3 and 4), a placed range (5), a digest (6), a readback (7, 9, 11, 13), the doorbell's route, and step 17, each by a switch that changes, in the test image, the value that the check expects | The boot's end with that check's DETAIL, and no RESTARTED in the capture; the oracle: no VS domain ran after it | The same image without the switch: the restart completes |
| 4 | The copy changed | One byte of the copy changed by hart 0's test code after its comparison, before the barrier (the seed's time named) | The boot ends at step 6; the oracle's read of the window at the stop | Step 6 left out: the restored Image differs from the build's in one byte, and the run goes on (C-16) |
| 5 | A store into the copy | By its own hart, and by the other VS-domain hart | The trap's cause (7), and M-mode's commit record, by the boundary judge (C-4) | The boundary-off copy of the image: the store lands, and the oracle reads the changed byte |
| 6 | A request without its grant | VS domain 1, which holds no grant, asks to pause, resume, and terminate VS domain 0, each with VS domain 0 in the phase that the action needs | Hart 0's audit lines; the requester's own account of each answer (`SBI_ERR_DENIED`); the target's account: it ran on | A test scenario that grants the three to VS domain 1 on VS domain 0: each takes place. A restart of VS domain 0 needs a restartable target, so its refusal is row 7's and row 15's |
| 7 | A grant of each action alone | Four test scenarios, each granting VS domain 0 one of pause, terminate, resume, and restart on VS domain 1; the resume's and the restart's grant `pause` too, so that VS domain 1 can be brought to the phase that the action needs; in each, VS domain 0 asks for all four | The audit lines and the guests' accounts: each action that the scenario does not grant is `SBI_ERR_DENIED`, and the granted ones take place | `restart` itself, which grants all four |
| 8 | A record to an earlier run | Three images, each with one record from hart 0's test code, after a restart: a NOTIFY to the running receiver; a RESUME to the target, paused in its new run; an answer to a requester that awaits an answer in its new run; each naming the earlier run | The target's or the requester's hart fails the boot at the record, after hart 0's audit line; the new run's guest took no bit | The same record naming the current run, in the same phase: the bits taken, the target resumed, the call returned |
| 9 | A request queued before a restart | VS domain 0's request to VS domain 1, published before VS domain 1's restart is decided: a pause, and, in a second image, a notification. A switch lets hart 0 post RESTART before it has taken VS domain 0's ring to its mark, and holds that ring until hart 0 has taken RESTARTED, the state that the drain keeps out (4.8) | The answer, `SBI_ERR_INVALID_STATE`, and the audit line's `stale`, after `DOMAIN_RESTARTED`; the new run is not paused, and its word holds none of the notification's bits | Without the switch: the same answer and `stale`, before `DOMAIN_RESTARTED`. The same request published after the new entry: carried out |
| 10 | A pending transaction at a restart's decision | A switch that skips the involvement check at one decision (4.8): a request of VS domain 0 on VS domain 1 is outstanding when VS domain 1's restart is decided | The request's answer, `SBI_ERR_INVALID_STATE`, and its audit line, before `DOMAIN_RESTARTED` | Without the switch: the restart is refused while the request is outstanding (row 14) |
| 11 | A notification from an unbound sender, or of bits that its binding does not name | A test scenario with no binding from VS domain 0; and VS domain 1 setting bit 40, and bit 63, its own restart's bit | The answers (`SBI_ERR_DENIED`); the receiver's account: its FID 5 returns no such bit | Bits that the binding names: taken |
| 12 | A notification to a stopped, a terminated, a restarting, and a paused VS domain | VS domain 0 notifies VS domain 1 in each phase | The answers (`SBI_ERR_INVALID_STATE`; success for the paused one) and the receiver's account (the paused one's bits taken after its resume) | A running receiver: taken at once |
| 13 | A resume of a terminated VS domain | Also of a running one, and of one that has shut down | The answers (`SBI_ERR_INVALID_STATE`); the target as it was | A resume of a paused one (5.2, run 1) |
| 14 | A restart while a request is pending | VS domain 1's own reboot while VS domain 0's notification to it is pending (4.4's row 5); and VS domain 0's restart of VS domain 1 while VS domain 0's pause of it is unanswered | The answers (`SBI_ERR_INVALID_STATE`); the guest's reboot call returns; the target as it was | The same requests with nothing pending: decided |
| 15 | Each path of the self-reboot's table | Rows 1 to 11 of 4.4's table, each in a run of its own: row 4 by a warm reboot, row 7 by VS domain 0's reboot | The console's end, the audit lines, and the guests' accounts, each as the row says | Each row's neighbour that differs in one field: the type, the reason, the attribute, or a pending request |
| 16 | Each attacker of M18-R13 | Hostile-monitor images, as M11's, with a hook in HS mode: on hart 2 (it fakes its own restart; stores into its copy, its published words, and VS domain 0's pages); on hart 1 (records that name an earlier run, bits outside its binding); on hart 0 (any bits that a binding names, resumes and restarts out of order, records of an earlier run) | Witnesses on honest harts and outside the monitor alone, never the hooked hart's console: the boundary judge (each store a PMP fault); the honest receivers' accounts (no bit that a binding does not name); hart 0's audit lines where hart 0 is honest; the oracle's reads (the copy unchanged; a restarted window against the measured bytes) | The boundary-off copies, in which the stores land |
| 17 | A peer's view across a restart | VS domain 0 writes the request page, VS domain 1 the response page, before VS domain 1's restart | The oracle at the cut point: the response page zero, the request page kept; VS domain 0's account: the notice taken once | Step 4 left out: the response page keeps the earlier run's words |
| 18 | The doorbell's timing | Raised after the guest's module has asked, and, by a switch, at the cut point | The guest's own lines (each taken, with `time` and `sip`) and its FID 5's word | At the cut point the raise is written away by the guest's start (C-21), and the word still holds the bits |
| 19 | The log stands | Every restarted run | At the terminal line, the checker's replay of the log against the image's reference, which binds the image and its ranges (`mvp/docs/log-profile.md`): the records and registers are the launch's; the launch register in `DOMAIN_RESTARTED` (C-7) | A test image whose restart extends its VS domain's launch register once, by a switch: the replay finds the extension, and the run fails |
| 20 | The analyses (M18-R12) | Negative scenarios of the policy checker, each in schema v6: a `signal` rule to `monitor_mem_t` (A2 and A3); a need set without `restart` (A4); two bindings that share a bit, and a restart's bit that a sender may set (A5); a `signal` rule with no binding (A6); a VS domain's type with `switch_to` (A7); a `domain` rule of `restart` on a restartable VS domain's own type (A3); a binding with no rule, and a grant of `restart` with no rule (A8); a grant of `restart` on a VS domain that is not restartable; a restartable VS domain with a secret page, a unit, or a change of M16's | The policy checker's verdict, by name | `restart`'s own policy: every analysis passes |
| 21 | No notice without a binding | A test scenario whose binding from VS domain 1 has no restart bit; VS domain 1 restarted | VS domain 0's account: its FID 5 returns no bit; hart 0's audit lines: no notice | `restart` itself: the notice taken once |

Rows 6, 7, 11, and 20 show that each sealed action and notification has
exactly its intended right, with no extension of authority and none
through the envelope, which is empty in U6 (M18-R12).

### 5.4 What no run shows

- **The orders of 4.2 needed**: the `fence.i`, the `hfence.vvma`, the
  `hfence.gvma` and `sfence.vma` of steps 9 and 11, and the
  store-conditional. The emulator flushes its whole TLB at each
  translation fence, at every change of V, and at a write of `hgatp` or
  `vsatp` that changes it to a valid mode; it treats `fence.i` as a
  no-op and drops translated code that a store changes; and it drops a
  reservation at every change of mode (2.1). A run shows the state at
  the cut point, never a missing fence. They rest on the image
  checker's rules and on reading.
- **A guest interrupt file's state on another machine.** The emulator
  keeps each file's state for the whole process; what a board keeps is
  not established.
- **`scontext` and `hcontext`**: `scontext` read absent on every row
  (C-25), `hcontext` absent by the pinned emulator's source alone (2.1);
  on the board not established.
- **Hostile code within its own hart.** A hart that can fake its own
  restart can keep anything of its own state; nothing is promised of it
  (M18-R13).
- **The board.** Nothing runs there; its clock, its PMP count, and its
  timing are not shown.

### 5.5 The claim's words, for the result

Decided at the result, under S3-C's stop (d), in these words, with each
count from the result's runs. The clause:

> In the `restart` scenario, in the tested runs under emulation and
> with honest HS code, each of [n] tested restarts, stopped at its
> completion point, had placed again its VS domain's kernel Image and
> device tree as measured at launch, read there by a witness outside
> the monitor, with none of the [m] canary words that its earlier run
> wrote in its window and its response page left; each of [p] other
> tested restarts reached its new run's init; each of [k] tested
> requests outside its grant was refused; and each of [j] tested
> notifications was made pending only at the receiver that the sealed
> configuration binds.

**The counts' units.** [n] counts the boots stopped at their completion
point (5.3, rows 1 and 17), each paired with its image and with the
as-placed ranges of that image's log reference
(`mvp/docs/log-profile.md`); [m] counts the canary words that those
boots' earlier runs wrote; [p] counts the restarts in boots without the
stop (5.2, runs 3, 4, and 6), each credited with its entry by its
guest's own line, and never with a stopped boot's reads; [k] and [j]
count requests and notifications by their audit lines and the guests'
accounts. A notification counts as made pending; one that a guest took
is counted apart, by its FID 5. The boundary-off copies' results and the
hostile-monitor images' are stated in the limit, each in its own scope,
and add to no count.

The limit's sentences, beside the accepted limit:

- The restarts were tested under emulation alone; the board is not
  established. The emulator does not show that a fence of 4.2 is
  needed.
- What a restart keeps by design: the FP and vector state, which the
  guest cannot reach at an entry; `hstateen0`; a peer's bits that an
  earlier run set, and a page that a peer wrote for it (4.9).
- A panic of a restartable VS domain's guest restarts it, since its
  kernel makes the same call as for a clean reboot.
- HS-mode code on a breached control hart can pause, resume, or
  terminate any VS domain, and restart a restartable one, in a phase
  that allows it, and set any bit that a binding names, the restart's
  among them, at any time. HS-mode code on a breached VS-domain hart
  can fake its own restart, run any bytes in its own window, and raise
  its own doorbell; nothing is said of its VS domain's state. The
  statements of the measured bytes and of the bound bits are of an
  honest restarting or receiving hart.
- A peer is told of a restart only by its notice, where a binding names
  one. Other effects of an authorized lifecycle action can be observed
  without a binding: the answers to the peer's own requests, the
  clearing of a page that the restarted VS domain wrote, and the time
  (4.9). No order is promised between a restart's stores and a peer's
  loads.
- A doorbell interrupt is no evidence of a notification: a guest can
  raise its own. The word that FID 5 returns is.
- A restart is not measured: the log and its registers are those of the
  launch.
- Stage 1 is not asserted of `restart`'s images.

## 6. The monitor's changes, and the proof-impact review

Each change below is compiled into `restart`'s monitors alone, under
the scenario's define (`BE_MVP_RESTART`), but for the guest's module
and init, which every image that holds the plain guest's Image carries.

### 6.1 The changes, by file

| File | Change |
| --- | --- |
| `mvp/src/mvp.h` | The functions FID 2 to 5, the permission bits, the record types and their words, the run words and their encoding (4.4), and the target state `restarting`; the hart's state (`struct be_mvp_state`) gains its run, its word of bits, and its notice's state, and its counts (`struct be_mvp_counts`) a class for FID 5, so that its exits stay the sum of its classes; the console's line ends at 248 bytes in `restart`'s images (`BE_MVP_CONSOLE_LINE_BYTES`); each under the define (the file is pinned by the target digests) |
| `mvp/src/mvp-sbi.c` | Leaf A's unit: `be_mvp_mgmt_decide`'s extension, `serve_record`, `be_mvp_wait_serve`, `sbi_srst`, `sbi_mgmt`, `sbi_dbcn` and the posts of its records (the run word, D-Q9's default), its two static assertions of a console line's size (that a line fills a record's payload, in `restart`'s images a line and its run word; and the printed line's length), and `count_call` (FID 5's count) (4.4, 4.6); under the define |
| `mvp/src/mvp-hart.c` | Hart 0: `domain_request` (the runs, the marks), `domain_transition`, `target_state`, `complete`, `apply` (the run words, RESTARTED), `domain_shutdown` and `settle` (the run's state, 4.8); the restart's decision and the notices (4.7, 4.8) |
| `mvp/src/mvp-hart.h` | The tracked state of a VS domain gains, under the define, its run, its marks, and its notice. `struct be_mvp_published_page` does not change: the restart's published words lie after it in the same page, in `mvp-restart.h`'s struct, with a static assertion that both fit in `BE_MVP_PUBLISHED_BYTES` (4 KiB) without overlap |
| `mvp/src/mvp-hartmain.c` | The VS-domain hart: the restart's function and its step 17 (4.2); the record's handoff from `wait_serve` and `parked()` (4.2); the doorbell's route after the validator, at the first entry and at each restart (4.7); the doorbell's raise at a tick; the resume's leaving of `parked()`; the test switches (4.14) |
| `mvp/src/mvp-runtime.c` | Hart 0's fill of the copy and its comparison with the window as placed, and the publication of the destination pair, the launch's digests, and the bindings' copy before the barrier (4.3); the audit lines' new forms (4.4); and the secret page's guards, which name `io-service` and `remap` today (the secret's source and its marker, the log's sequence, the pages' placement, and `log_launch`'s secret record), each gaining `BE_MVP_RESTART` beside them, so that `restart`'s pages hold no secret and every other image's tokens stay |
| `mvp/src/mvp-restart.h` (new) | The published words' layout: the copy's place, the destination pair, the ranges' lengths, the digests, and the bindings |
| `mvp/src/mvp-trap.S` | The resume tail's branch for `restart` and the doorbell's route, `be_mvp_arch_doorbell_route`, modelled on `be_mvp_arch_unit_route` (4.7); each under the define |
| `mvp/src/mvp-monitor.lds` | The SHA-256 code and its constants placed in the VS-domain role's extents, where the restarting hart can run and read them, for step 6, in `restart`'s images alone; every other image's placement unchanged |
| `mvp/Makefile` | `restart` in `MVP_SCENARIOS` for the plain monitor alone, once the guest build lists its device trees, as `io-service` and `remap` join; a block of its own, as `remap`'s: its monitors with `-DBE_MVP_RESTART`, its trap assembly rebuilt with the define, its objects depending on `mvp/src/mvp-restart.h` (as `MVP_SCENARIO_LAYOUT_remap` names `remap`'s header), its boot image with its VS domains' trees; its name in `PARTITION_SCENARIOS`; its off copy's define. The CHERI monitor's list does not name it. The lines that the target digests pin (`WARNINGS`, `MARCH`, `TARGET_FLAGS`, `MVP_OPT`, `HOST_FLAGS`, and the compile's recipe) do not change |
| `mvp/guest/guest.mk`, `mvp/tools/gen-dts.py` | `restart`'s guests' device trees (their arguments, the two pages), their rows and their pins |
| `mvp/tools/gen-scenario.py`, `gen-partition.py`, `partition-backend.py`, `check-partition.py`, `policy-check.py`, `gen-reference.py` | The schema v6; the copy's row as a kind of its own, with its checks; `own-software` in the descriptor and its check (4.7); the policy's new permissions and the readings of A2 to A8 (in schema v6 alone); the reference and the expected log of `restart`'s images, whose pages hold no secret |
| `mvp/tests/check-image.py` | `restart`'s rules: the install's and the reset's second callers; the `hfence.vvma` and `sc.d` sites; `hvip`'s writers; `hideleg`'s writers and the tail's `restart` branch (4.7); `hvien`, `sstateen0`, `vsiselect`, and `vsireg` in the restart's function; step 17 and the cut point bound to the linked code; no write to the copy's range |
| `mvp/tests/check-capture.py`, `evidence.py`, `qemu_oracle.py`, `run-qemu.sh`, `check-restart.py` (new) | A restarted VS domain's lines, run by run, its step times, the audit lines; the new records; the oracle's reads at the cut point; the new rows; the tests' judge |
| `mvp/guest/mgmt/be-mgmt.c`, `mvp/guest/mvp-init.c`, the guest's pins | The new ioctl and the doorbell's handler; the role programs and their stage word (4.13) |
| `model/proof/Lifecycle*.v` (new), `model/tests/run-lifecycle.sh` (new), `model/Makefile` | The model, its gate, and one line that runs it (4.12) |

Each test of 5.3 and each tool's self-test stay as today for every
other scenario: the image checker's, the partition checker's, the
capture checker's, and the policy checker's results on them do not
change.

### 6.2 What stays byte for byte

- The monitors of every other scenario compile the tokens that they did
  (M18-R14). The SBI implementation version, the records, and the
  functions change under the define alone.
- Leaf B's unit (`mvp/src/mvp-ring.c`), `mvp-ring.h`, `mvp-sbi.h`,
  `mvp-gstage.h`, `mvp-layout.h`, the six port headers, and the
  compile's flags. The rings are not changed: their header, their unit,
  and their reserved word stay; their records gain types and words,
  which `mvp.h` declares.
- `struct be_mvp_published_page`; the arm helper and its write of
  `hideleg`; the validator `be_mvp_controls_valid`; READY's readbacks;
  the tail's checks for every other image.
- The firmware, its patch series, its call lists, and every
  profile but the restartable VS domain's hart's, which gains the
  copy's row in `restart`'s images alone.
- Every accepted model module, gate, and differential.
- Every image that holds the plain guest's Image changes with the
  guest's module and init (section 8, item 9); the CHERI guest's does
  not.

### 6.3 Conditions

1. Every change of the monitor's code is under the define, or in a file
   that only `restart`'s images compile.
2. In `mvp-sbi.c` and `mvp.h`, every token outside the define is
   today's, so that every other image's leaves are what the target
   digests and the proofs' records name.
3. No word that two harts share is added: every new word is ring state,
   immutable published data, or a hart's private word (I15, I16).
4. The restart reaches neither the boot path nor `confine`, and calls
   no firmware function that the first entry does not (I27).
5. The image checker's rules for every other image do not change.

### 6.4 The inventory before integration (M18-R15)

| Bound input | Changes | Re-proof, and what moves |
| --- | --- | --- |
| Leaf A's unit, `mvp-sbi.c`, and `mvp.h` | yes, under the define | `verify` with every suite at the last tree of M18-3's scratch range that changes a bound input, before any of it is integrated (7.2); the target digests derived again from the responsible human's signed commit |
| Leaf B, `mvp-ring.c`, `mvp-ring.h` | no; the `mvp.h` that Leaf B includes changes, as in the first row | the first row's `verify`, which runs every suite for both leaves |
| The compile's flags, the tool pins | no | none |
| The litmus record's inputs (`mvp/src`, `mvp/Makefile`, `mvp/scenarios`, the tools that `litmus.py` names, `mvp/guest`) | yes | the record derived again from the signed commit, with the ledger's pin of it (C-56) and its note |
| Stage 1's readings that cite a function or a declaration whose source text changes (`model/proof/Concrete*.v`, their `reads` lines) | likely, by 6.1: in `mvp-sbi.c`, `be_mvp_mgmt_decide`, `serve_record`, `sbi_srst`, `sbi_mgmt`, `sbi_dbcn`, `be_mvp_handle_exit`, and the posts of the management request, the shutdown, the failure, and the denial; in `mvp-hart.c`, `apply`, `complete`, `domain_request`, `domain_shutdown`, `domain_transition`, `settle`, and `target_state`; in `mvp-hart.h`, `be_mvp_control`, `be_mvp_mgmt_state`, and `be_mvp_domain_phase`; in `mvp-hartmain.c`, `be_mvp_dispatch` and `be_mvp_hart_main`; in `mvp-runtime.c`, `be_mvp_runtime_main`, `publish_blocks`, `log_launch`, `step`, `control_loop`, `deliver`, and `answer`; in `mvp.h`, `be_mvp_record_type`, `be_mvp_target_state`, `be_mvp_phase`, and the rings' record sets | the readings gate at each package's end and at the re-proof's tree, whose report gives the exact list; stage 1 is not asserted of `restart`'s images, and each moved pin goes with its record |
| Model 0.3's reading of `be_mvp_mgmt_grant` | no | none |

Which earlier results still apply: for every other image, the
accepted proofs, the target digests, the litmus record, and stage 1,
as recorded; for `restart`'s images, none of them. Scratch records stay
apart from the records derived at the signed input commit and from the
candidate's gates. The ledger's pins of the files that change move with
the commits that change them.

## 7. The build

### 7.1 Work packages (M18-3, then M18-4)

| WP | Needs | Delivers | Exit |
| --- | --- | --- | --- |
| M18-3a | — | The scenario `restart` and its tools: the schema v6, the copy's row, `own-software`, the policy checker's rules and its negative scenarios, the generated files | Static: the policy checker passes `restart` and refuses each negative of 5.3, row 20; the partition and boundary checkers pass its tables; every other scenario's generated files unchanged |
| M18-3b | 3a | A VS domain's own restart: hart 0's fill, its comparison, and the publication; the restart's steps 1 to 19 and the record's handoff; the tail's branch and the doorbell's route (the delegation alone: nothing raises it yet); rows 1 to 4 and 6 to 8 of 4.4's table; the cut point's switch, the seeds, and the checks' switches; the image checker's rules; the guests' role programs for run 4, with 4.13's stage word | Run 4 of 5.2; rows 1 to 5 and 19 of 5.3, and row 15 for the table's rows 1 to 4 and 6 to 8; the own restart's path measured (4.10) |
| M18-3c | 3b | The vocabulary: FIDs 2 and 3, the records' run words, the marks, the answers in their order, rows 9 to 11 of 4.4's table, and the guest module's ioctl for FIDs 0 to 3 | Runs 1 to 3 of 5.2; rows 6, 7, 8 (the RESUME and the answer), 9 (the pause), 10, 13, 14 (its second case), and 15 (the table's rows 9 to 11) of 5.3; a peer's path measured (4.10) |
| M18-3d | 3c | The notifications: FIDs 4 and 5, NOTIFY and the notice, the doorbell's raise and arming, the module's handler, row 5 of 4.4's table | Runs 5 and 6 of 5.2; rows 8 (the NOTIFY), 9 (the notification), 11, 12, 14 (its first case), 15 (the table's row 5), 17, 18, and 21 of 5.3; the notices measured (4.10) |
| M18-3e | 3a | The model: the modules, the obligations, the gate | The gate passes in `./be model-check` |
| M18-3f | 3d | The hostile-monitor images; every row in `./mvp/mvp check` | Row 16 of 5.3; every row of 5.2 and 5.3 in `./mvp/mvp check`; then the re-proof of 7.2, point 2, at this tree |
| M18-4 | M18-3, signed | The words and the gates: the claim's sentences and the ledger's rows; the guide's and the README's lines; the disclosure; the glossary's and the roadmap's lines; the evidence record | The gates of 7.3 at one exact commit; a whole `./mvp/mvp check` at the result's tree, with the ledger naming its evidence; the result's review round answered |

No package's exit gives a whole path a verdict that its inputs cannot
reach: each row and run sits in the package that owns all of its
inputs.

A checkpoint report goes to the responsible human after each package;
none needs a decision.

### 7.2 The points of re-proof

M18-3's packages stay scratch commits of one range, in a clone of its
own, until the range is presented; none is integrated before point 2.

1. **At each package's end:** `./be model-check` (stage 1's readings
   gate among it), at the package's last commit. Its report lists each
   reading whose cited text changed.
2. **Before any of M18-3 is integrated:** `verify` with every suite, at
   the last tree of the range that changes a bound input (6.4), which is
   M18-3f's, since its hostile-monitor images change `mvp/Makefile` and
   the hooks' tables under `mvp/scenarios`, as M11's did. It runs at a
   scratch commit of that tree, with the proofs' records derived there
   in place, on the plain monitors that the tree builds, GCC's and
   Clang's (S3-C's stop (i)). It covers every other image's leaves, as
   recorded; it says nothing of `restart`'s images, whose guarded code
   no accepted proof covers. A changed verdict is the plan's stop 9. A
   later change of a bound input runs it again before integration. Its
   records are scratch: they are not the records of point 3.
3. **After the responsible human signs the range:** the target digests
   and the litmus record derived from his signed commit, the records'
   target, with the ledger's pins (C-54, C-56) and their notes.
4. **At the candidate:** the gates of 7.3, from a clean checkout.

### 7.3 The gates

The M16 plan's list, confirmed: the MVP's tool lock; `./mvp/mvp
check`; `evaluate`; the U-Boot rehearsal; `kernel-repro`; `./be
model-check`, with the new gate in it; the model's evaluator; `verify`,
with every suite; the CHERI check; and the board's build gate, which
runs nothing on the board. No gate is added. Beside them, as the plan
has it:

- a whole `./mvp/mvp check` from a clean clone at each commit of the
  design's range that changes `mvp/`: the disclosure's, and Revision
  7's with the ledger's pin;
- when M16's result is accepted, every material input of the plan
  (the install, the record, and the fences among them) checked again;
  one that the result changes is a stop (the plan's stop 13);
- at M18-4, a whole `./mvp/mvp check` at the result's tree, once the
  ledger names its evidence.

### 7.4 Soft limits, by kind

The estimates start from the prototype's counted lines (a restart near
130, a doorbell near 50, hart 0's fill near 30, the partition's row
near 30, the guest's module 125). The parts that the prototype did not
build (the vocabulary, the resume, the notification's path, the
checkers, the tests, and the model) are estimated by M16's kinds as
M16 built them, and not as its design estimated them: at its second
range's end M16's test tools came to 6,983 counted lines against their
design's limit of 2,200, and its generators to 1,061 against 800 (the
M16 evidence record), each rule of a test tool with a self-test case
that fails without it. Counted as the M16 design counts: added
lines that are neither blank nor comment alone, each kind M18's own,
from the commit before M18-3's first. A limit reached is a stop for
the responsible human, never a cut (D-Q2).

| Kind | What it counts | Estimate | Soft limit |
| --- | --- | --- | --- |
| The monitor | The restart path, the vocabulary, the resume, the notification's path, the run numbers, and the test images' switches and hooks, in `mvp/src/` | 700 to 1,200 | 1,500 |
| The generators and the policy checker | The schema v6, the copy's row and its checks, and the policy checker's readings, with their negative scenarios | 500 to 1,000 | 1,200 |
| The test tools and checkers | The judge; the capture, image, and boundary checkers' rules; the oracle's reads; the rows; and the bundle | 2,500 to 6,000 | 7,000 |
| The guest | The management module's call and handler, and the role programs | 200 to 400 | 600 |
| The model | The lifecycle's modules and their gate script | 1,500 to 3,000 | 4,000 |
| Litmus tests | Nothing | 0 | 0 |
| M-mode | Nothing | 0 | 0 |

## 8. What the sign-off decides

The sign-off of this page's commit decides each of these by name, for
M18's scenario alone:

1. **The MVP plan's stop condition 4, in its second half**, for
   `restart`: a scenario "that needs dynamic management beyond M2's
   management calls". `restart`'s images resume, restart, and notify a
   VS domain, by 4.1 to 4.10. The first half stays in force: neither
   trigger fires (Revision 7, R7.6).
2. **Stop condition 3's last part**, "guest-visible interrupt injection
   beyond each domain's own timer", for one interrupt, `hvip`.VSSIP,
   raised by the receiving VS domain's own hart, in `restart`'s images
   (4.7). Its first part is kept. D15 is not named: no guest interrupt
   file carries a notification.
3. **The M2 plan's Q4**, "Can a paused domain resume?": yes, in
   `restart`'s images, by `enter` and FID 2. **The MVP plan's Q4**, "no
   notification": a binding's bits and one doorbell, in `restart`'s
   images. **The MVP plan's Q11**: a terminated VS domain's hart waits
   in HS until a restart that a peer's grant asks for, or to the end of
   the boot.
4. **D8's step**: the SBI implementation version 7, in `restart`'s
   images.
5. **S3-C's stop (e)**, for these and no others: the monitor's changes
   of 6.1, each under the define; the test switches of 4.14, compiled
   into `restart`'s test images alone; the hostile-monitor hooks of 5.3,
   row 16; the checkers' rules of 6.1; the new model modules, their gate
   script, and the one line of `model/Makefile`.
6. **S3-C's stop (i):** the points of 7.2, with the records derived
   again there.
7. **Readings**, for `restart` alone:
   - **The panic** (Q6): a restartable VS domain whose guest panics
     under `panic=-1` is restarted (4.4).
   - **A notification's phases:** a terminated receiver is refused, as
     a stopped one is; a paused one keeps its bits until its resume
     (4.1, 4.7).
   - **M18-R11's "every request gets an answer and one audit line"**:
     of every request that crosses to hart 0; FID 5 is none (4.4).
   - **Success of a notification** means made pending (4.7).
   - **A warm reboot** is a restart's request, as a cold one (4.4).
   - **A crossing of a delivered pause and a VS domain's own request**
     fails the boot, as it does today (4.4).
   - **I49 (c)**: at the decision, no request that involves the target
     is outstanding under 4.4's rules, and hart 0's check of it stays as
     a guard; a request queued before the decision is stale by its
     place in its ring, and is refused when hart 0 takes it (4.8).
   - **A7**: in a scenario of schema v6 alone, its rule admits `enter`
     and `restart`, which name functions of the vocabulary and make no
     grant; every other scenario's A7 is today's (4.5). **A6**: its
     memory and channel comparison is kept as it is; beside it, the
     policy's `signal` rules and the sealed bindings are compared, each
     way, and each finding is reported apart; both relations are of the
     configuration, and say nothing of what runs (4.5). **A2**: a VS
     domain is the object of class `notification` that its own type
     labels (4.5).
   - **D15**: the restart's clearing of the guest interrupt files sets
     them to their start values and routes nothing (4.2, 4.7).
   - **The doorbell's delegation**: the route, a helper of the monitor
     that sets `hideleg` bit 2 after the validator, at the first entry
     and at each restart, in `restart`'s images alone; every other
     image's `hideleg` is `0x40`, as the arm helper writes it (4.7).
   - **Who learns of a restart**: the restart's notice is the only
     explicit word of it; a peer may also see its effects, which 4.9
     names, and which no binding bounds (4.9; Revision 7's I51 (e)).
8. **The accepted sentences that M18's images make untrue of themselves
   alone**, each as true as before of every other image (Revision 7's
   R7.7, which gives the words): Revision 1's two sentences of R1.2, on
   a paused VS domain's saved frame ("never restore it") and on `hgatp`
   ("each hart writes `hgatp` once"), the second already read by
   Revision 6 as of images without declared states, so that of
   `remap`'s images I41 holds in its place; Part 1's `notification` row;
   the MVP plan's scope ("never migrates, overcommits, or restarts a
   domain."), its Q11, and M2's deliverable 2 ("The domains poll the
   pages; there is no notification."); the M2 plan's Q15 and its
   section on the two calls ("terminated, it parks for the run", and a
   guest's state "never restored"); the M0 plan's "no root is written";
   stage 1's P6, `parked_never_resumes`; and Model 0.3's "each hart's
   one entry into its VS domain". Two more are read, not made untrue:
   Revision 6's "Restart, notifications, and a management vocabulary
   are step (5)'s.", which this work fulfils for U6; and the MVP plan's
   claim table, "no hart writes `hgatp` after the boot barrier", a
   judgment of MVP 1.0's images on the evidence that its row names, and
   no rule of later images. The ledger's C-05 ("no hart writes hgatp
   again") and C-07's non-claim ("a paused domain does not resume.")
   are decided at the result, and nothing of them changes by
   implication. M16's deferrals stay where the M18 plan leaves them
   (4.16).
9. **Every image that holds the plain guest's Image** changes with the
   guest's module and init: an enumerated change under M18-R14.
10. **The claim's words** of 5.5, proposed now and decided at the
    result.
11. **The soft limits** of 7.4, and this page's limit. The responsible
    human re-set it to 1,800 lines before the page was written; the
    answers to its review brought it to 2,093 lines, so his sign-off
    re-sets it to 2,200.

## 9. Questions and defaults

| # | Question | Default | The alternative |
| --- | --- | --- | --- |
| D-Q1 | The scenario's name and schema | `restart`, schema v6 | another name |
| D-Q2 | The soft limits | 7.4's | others, by kind |
| D-Q3 | The doorbell | (a), `hvip`.VSSIP | (b), a guest interrupt file's identity, with D15 named and M15's lift not carried over; (c), a local interrupt 13 to 63, with its route through `hvien` and its own exception to the tail's checks and the image check; each with the plan's M18-R8 conditions met in a revised 4.7 (its source, its checked arming, its rules across a restart, the refusal of every other source). Or (d), the plan's fallback (its Q7's alternative): the word, which the guest polls, and no interrupt, with stop condition 3's last part not named |
| D-Q4 | A VS domain's right to its own restart | its restart attribute alone, as its own shutdown is today, with A3 unchanged (4.5) | a self-rule, `allow t t : domain { restart }`, with A3 read to admit a `domain` rule on its own type for `restart`, in schema v6 and in the MVP's checker alone. It cannot be chosen at this sign-off: Revision 7's R7.6 (A3, and Part 4's reading) and this page's 4.5 keep A3 as it is, and would be revised first, with the model's checker and `Policy.v`'s A3 named |
| D-Q5 | A warm reboot | as a cold one (4.4, row 4) | today's terminal path |
| D-Q6 | A panic under `panic=-1` | restarted (4.4) | the restartable VS domain booted with `panic=0` in place of `panic=-1`, a panic timeout of zero, its panic ending its run at the budget (4.4, the panic reading) |
| D-Q7 | When a peer is told of a restart | at the restart's end, at RESTARTED (4.7) | at the decision |
| D-Q8 | A notification's phases | a running or a paused receiver (4.7) | a terminated one too, its bits kept until a restart drops them |
| D-Q9 | How a record that is not a management record names its run | a 64-bit run word first in its payload, in `restart`'s images: a console line of at most 248 bytes, a FAIL's detail one word shorter (4.4), so that every record carries the run, as M18-R6 has it | the run inferred from the record's place before or after RESTARTED in its one-writer ring: no change of the line's length, but a departure from M18-R6's "every answer, record, and audit line about a VS domain carries it" |
