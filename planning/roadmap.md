<!-- SPDX-License-Identifier: GPL-3.0-only -->
<!-- Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com> -->

# Beryllium roadmap

**Status date:** 2027-01-01. This is the maintained one-page placemat
for the public development line: where the project stands, what comes
next, and the gates. The linked plans, evidence records, and decision
records are authoritative, with the signed commits of this repository's
`main`. Updating this page accepts and authorizes nothing.

> **Reading note.** From MVP 1.0's release (2026-11-08) to 2026-11-23
> this page stood as it was at the release's source commit
> (2026-11-05). It is maintained on the development line from
> 2026-11-23. The release itself is described by `README.md` and
> `RELEASE.md` at the repository's root. The page as it stood at the
> source commit, with its full account of the K3 bring-up and of MVP
> 1.0's milestones, is in Git history: `git show
> mvp-1.0:planning/roadmap.md`.

> **Current position (2027-01-01):**
>
> - **MVP 1.0 is published** (2026-11-08): the tag `mvp-1.0`, on the
>   release commit `0b2a4367`. Its milestones M0 to M10 are complete,
>   and its release candidate 4 is the release. It is a
>   security-research demonstrator: Linux guests, each on its own hart
>   beside a control hart, under static hart ownership, in QEMU and on
>   one K3 COM260 board. Its claim, with its required limit, is
>   `mvp/docs/claim.md`.
> - **Since 2026-11-10 this repository's `main` is the development
>   line.** Each commit is prepared unsigned, and joins `main` only when
>   the responsible human signs it off and pushes it; his sign-off of a
>   plan's proposing commit is that plan's acceptance. The CHERI
>   platform work joined `main` that day (`a0d0b78b`).
> - **MVP 2.0 has begun**, in the order that Plan revision S3-D of the
>   [MVP plan](mvp-plan.md) set (2026-11-10, `b332f658`): first M11, a
>   physical boundary under the monitor, with M12, the supervisor-domain
>   lane, beside it; then the seven steps that Plan revision S3-C named
>   for MVP 2.0.
> - **MVP 2.0 is re-cut** (Plan revision S3-F of the
>   [MVP plan](mvp-plan.md#plan-revision-s3-f-mvp-2-0-at-step-5-minor-releases-after-it-and-the-release-process),
>   accepted on 2026-12-10, `fee63d03`), on the responsible human's
>   direction of that day. MVP 2.0 ends at step (5), M18; it is declared
>   by his sign-off of a release commit and his signed tag `mvp-2.0`.
>   Each later item, steps (6) and (7), formalization, and the
>   compatibility analysis, is a minor release of its own, but step (6),
>   whose design gives two (M20, below): 2.1, 2.2, and so on, in the
>   order of release, developed in parallel and landed on `main` one
>   release at a time. It places the release process for MVP 2.0 and its
>   minor releases, with MVP 1.0's release record unchanged, and sets
>   the rules of a public demonstration at the end of January 2027. It
>   builds nothing.
> - **The plan of step (6), the first non-Linux VS domain, is accepted**
>   (M20, 2026-12-10, `1f80b32e`), and its design is accepted
>   (2026-12-11, `cf202895`), after its bake-off in scratch. It rests
>   on Plan revision S3-F. Its
>   [plan](mvp-m20-plan.md) has the runtime chosen by a bake-off in
>   scratch, under one common adapter of the MVP's monitor and under
>   emulation: Hermit and seL4 with Microkit tried, a purpose-built Rust
>   runtime as the calibration control, minimal Linux as the control,
>   and the sidebar's other candidates not tried, each for its reason,
>   LiteBox among them (a port of it is not in M20, by the responsible
>   human's answer of 2026-12-10). A design then chooses one by a rule
>   fixed in advance, or the work stops. By the plan's defaults, the
>   runtime takes `anchor`'s protected VS domain's part in a scenario of
>   its own, beside Linux in the other VS domain, with `anchor`'s policy
>   and sealed configuration and the layout's header unchanged, no FP,
>   the SBI calls of today, and its denied accesses made from VU mode.
>   The [design](mvp-m20-design.md) holds the bake-off's record: all
>   three tried runtimes were eligible, and the rule gives Hermit. By
>   the responsible human's decisions of 2026-12-11, Hermit and the
>   purpose-built runtime go on as two workstreams, each with its own
>   result and minor release, and seL4 with Microkit is set aside for
>   the supervisor-domain work. It plans nothing on the board.
> - **The plan of step (7), attestation over the measurement log, is
>   accepted** (M21, 2026-12-15, `04c263d3`). It rests on Plan revision
>   S3-F, which makes the step a minor release and lets its plan choose
>   the simulated root of trust. Its [plan](mvp-m21-plan.md) chooses a
>   program on the workstation, the lab root, over S3-C.5's default, the
>   reset dongle: the root takes a verifier's challenge, launches the
>   enrolled emulated build itself, appraises the whole run as the
>   accepted capture checker does, replays the monitor's launch log into
>   registers of its own, and only then signs at most one report of the
>   launch; a verifier appraises it against the build's enrolment and
>   references. It changes no monitor source, firmware, or target image;
>   its one change to an input of the proofs' records, the tool lock's,
>   is a point of re-proof. It writes no eFuse, and runs under emulation
>   alone, with nothing on a board. Its trial ran in scratch the same
>   day. Revision 8 of the security model and the
>   [design](mvp-m21-design.md) are accepted (2026-12-17, `1ad56514` and
>   `25f453bb`): the root and the verifier as two Python programs with a
>   shared module, each store in a private directory named explicitly;
>   the report an EAT in CBOR, signed as COSE_Sign1 with ESP256 by
>   Fedora 44's `openssl` command, which joins the tool lock with its
>   point of re-proof. They authorize M21-3, the build, and M21-4, the
>   words and the gates, under emulation; nothing of the build lands on
>   this `main` before the release before M21's own is cut.
> - **The plan of the public demonstration is accepted** (2026-12-17,
>   `5869c255`), under Plan revision S3-F, which sets the
>   demonstration's rules (S3-F.6). Its
>   [plan](mvp-demonstration-plan.md) fixes thirteen
>   scenes of accepted results, each live, a record, or a recording,
>   with each one's claim page and required limit; the demonstrated
>   build, the newest candidate whose gates' record is on this `main` at
>   the freeze date, 2027-01-20; and a sealed kit, with a few scripts,
>   outside the project's repositories. Board results come from their
>   records alone, and it names no venue.
> - **The plan of M22, formalization, is accepted** (2026-12-19,
>   `c9042f84`), under
>   Plan revision S3-F, which makes it a minor release of its own. Its
>   [plan](mvp-m22-plan.md) takes stage 2 for the denial decision and
>   the management decision, contract proofs in Rocq related to the
>   models, and stage 3 for the trap vector and the resume tail, a
>   cut-point theorem for each in four monitor ELFs, in a pinned
>   `sail-riscv` release's semantics; its baseline is MVP 2.0's release
>   commit. It changes no monitor source, and runs nothing on a board.
>   Its acceptance authorizes M22-2, the characterization, the
>   qualification, and the drafting of the specifications, in scratch.
>   M22-2 is delivered (2026-12-22), with no route chosen. On the
>   responsible human's decision at the plan's stop 5, stage 3 left
>   M22 (2026-12-22): the method that the qualification froze did not
>   close its known-pass cases over the instruction-set model, so the
>   trap vector and the resume tail are among what M22 leaves. He
>   adopted a succession plan for Cerberus, which the routes that use
>   it need; and, at the plan's stop 4, the specifications follow the
>   code where a sentence of the M18 design does not. The
>   [specifications](mvp-m22-specifications.md) (`82de7cf5`) and the
>   [design](mvp-m22-design.md) (`d45966bf`) were accepted on 2026-12-23.
>   The design authorizes the build, then the work on the result. It
>   sets the rule for choosing a proof method, not the choice itself.
>   In M22-4a, the tooling package, the tool assessments, independent
>   translation checks, controls and clean offline restore must all
>   pass before selection or work on a target.
> - **`./mvp/mvp verify` runs without CN** (2026-12-30, `32bfe459`). CN
>   and M22's tools are built with the Cerberus library, which holds
>   text of a C standard draft for which the project found no open
>   licence. `verify` was on hold for it from 2026-12-24. The
>   [maintenance plan](mvp-verifier-inputs-plan.md) and its Revisions 1
>   and 2 (accepted 2026-12-24: `908c8a90`, `be1123f9`, `d4ba2623`)
>   looked for inputs without that text, and found no usable selection.
>   [Revision 3](mvp-verifier-inputs-plan.md#revision-3-a-verifier-without-cn-for-one-release)
>   (accepted 2026-12-25, `cdd7fb4d`) permitted one attempt without CN,
>   for MVP 2.0 alone, once the origin and terms of every remaining file
>   were shown. The inputs matched their pins, but that evidence was not
>   to be had, and the assessment ended on 2026-12-26 with nothing built.
>   [Revision 4](mvp-verifier-inputs-plan.md#revision-4-the-remaining-tools-on-their-declared-licences)
>   (accepted 2026-12-30, `79c254f7`), on the responsible human's
>   decision of 2026-12-28, accepts the remaining tools on their declared
>   open-source licences, for use on his own machines and with nothing
>   redistributed, for MVP 2.0 and for the results and releases of M20
>   and M21. CN is recorded as unavailable, and every other suite stays.
>   That holds only while the code that CN checked and the pinned inputs
>   stay as they are. The MVP README's item 213 says what is lost. M22
>   stays stopped, since its own tools include that library.
> - **The MVP README's item 191 is closed** (2026-12-17, `00eb0f20`):
>   the park after a management call, which `restart`'s images had,
>   given to `anchor`'s and `io-service`'s images, with test rows that
>   make its crossing certain, under emulation. No claim changes.
> - **M11 is complete.** Each hart that the monitor uses is confined by
>   a physical access profile that M-mode programs, under a firmware
>   build of the project's own. Under emulation the M11 candidate passed
>   its nine gates, and that result was accepted on 2026-11-18
>   (`cf79de89`). On one K3 COM260 board, booted from a microSD card
>   with the board's NOR untouched, the monitor's images then ran with
>   the boundary built off and with it on, and that result was accepted
>   on 2026-11-23 (`489efd38`). The claim for the boundary, with its
>   required limit, is `mvp/docs/claim-boundary.md`. The board's runs
>   are diagnostic evidence from one board, and are not hardware
>   validation.
> - **MVP 2.0 needs runs on a K3 board, and the responsible human's full
>   review** ([Plan revision S3-G](mvp-plan.md#plan-revision-s3-g-mvp-2-0-on-hardware-its-release-candidate-and-the-supervisor-domains-workstream),
>   on his directions of 2027-01-01). Its images are to run on one K3
>   COM260, with the boundary on, before its release candidate is cut.
>   They run under a board plan of their own (below). The signed release
>   commit is then to be tagged `mvp-2.0-rc1` for his review, and
>   `mvp-2.0` after it. MVP 2.0 no longer waits for M12.
> - **M12 goes on as a workstream of its own, Supervisor Domains**
>   (Plan revision S3-G, above), beside the releases as the CHERI work
>   is, toward a minor release of its own: a demonstration, under
>   emulation in QEMU, of the monitor with supervisor domains. Its plan
>   is its next step, once MVP 2.0 is released. Each step that its
>   [plan](mvp-m12-plan.md) (accepted 2026-11-15, `5ea5243a`) and its
>   revision 1 set has ended; the steps of its revision 2 (2026-11-21,
>   `87f13d56`) wait for others, most of them for answers from the
>   people whose work it builds on. Nothing goes to another project but
>   through the responsible human.
> - **M13, the first of those seven steps, is complete**: the
>   board's device facts (its IOMMU and IOPMPs, its interrupts, its reset
>   paths, and which device belongs to whom), found before any device is
>   given to a VS domain. Its [plan](mvp-m13-plan.md) was accepted on
>   2026-11-23 (`ac3bd40f`). Its [record](k3-com260-devices.md) holds
>   the facts, each with its source: the vendor's documents and sources,
>   the published images, the board's own Linux, and one probe session
>   on the board. It is diagnostic, and it is evidence for no claim. Its
>   [result](mvp-m13-result.md) was accepted on 2026-11-25
>   (`d6d5492c`). The record shows no mechanism on this board that
>   bounds a device's memory accesses; it does not say what the
>   hardware can do, and the results of two of its probes are held.
> - **M14, the second step, is complete**: the device and DMA object
>   model. Its [plan](mvp-m14-plan.md) was accepted on 2026-11-25
>   (`d0ec2aee`). The model is
>   [Revision 5 of the security model](security-model-v1.md#revision-5-2026-11-25-the-device-and-dma-object-model),
>   accepted on 2026-11-26 (`5206c07a`). It says what a device is to
>   the security model: the objects, who has authority over each, what
>   a device's own memory accesses may reach, how its interrupts reach
>   its owner, and what any device path has to keep. It is
>   specification, asserted of no image. It chooses no device and no
>   mechanism, builds nothing, and had no session on the board. Its
>   [result](mvp-m14-result.md), accepted on 2026-11-26 (`15f884f7`),
>   reads the model against M13's record and against the emulated
>   machine that the project's gates run on.
> - **M15, the third step, is complete**: the first device
>   path, under emulation. One assignment unit is given to one VS
>   domain, the I/O service VS domain, which serves one other VS domain,
>   on the emulated machine that the gates run on, with an IOMMU model
>   of the emulator's in the path of the devices' requests, built
>   against Revision 5. It plans nothing on the board: by M14's result,
>   M13's record alone leaves no unit with a bus master there that could
>   be given to a VS domain. Its [plan](mvp-m15-plan.md) (accepted
>   2026-11-27, `4e0daa11`) asks for three decisions: the plan, a
>   design, and the result. Its [design](mvp-m15-design.md) (accepted
>   2026-11-27, `5c4d9243`) chooses one NVMe function behind the
>   emulator's system IOMMU model, in a scenario of its own,
>   `io-service`, with no M-mode code. The build, M15-3, came in two
>   ranges: the first, M15-3a to M15-3e (the platform description, the
>   policy checker's `device` class, io-service's records, the monitor's
>   path, and the guest), accepted on 2026-11-30 (`c1107fed`); and the
>   second, M15-3f, the negative cases, accepted on 2026-12-01
>   (`11c681b2`): 125 rows of `io-service`, 74 tests and 51 controls,
>   each a test image and a run that a witness outside the machine
>   judges; each control lets the change that its test forbids happen,
>   and must show that change. In M15-3g, the proofs ran again with
>   every suite, and each suite's verdict was the M11 candidate's
>   record's. M15-4 states the device path's claim on a page of its own,
>   `mvp/docs/claim-device.md`, read with its required limit, and ran
>   the gates at one candidate (2026-12-03 and 2026-12-04). Its
>   [result](mvp-m15-result.md) was accepted on 2026-12-04
>   (`8d823a23`). The [evidence record](mvp-m15-evidence.md) has what
>   was run.
> - **MVP 2.0's board plan is proposed** (2027-01-02): its
>   [page](mvp-2.0-board-plan.md) has ten images run on one K3 COM260 on
>   two days, after fixes for what emulation hides, with the builds and
>   tools that they need. The commits that follow it on this `main` make
>   those changes.
> - **Next:** the changes that the board plan names, and their checks;
>   the cards; and then the visit to the K3 COM260, on the responsible
>   human's word. After it, the verifier's two records,
>   derived again at a signed commit, as the MVP README's item 194 binds
>   them; and then MVP 2.0's release candidate with its gates of record
>   (S3-G.3, S3-F.4). Beside it, the demonstration's preparation, outside
>   the repositories: if it shows a candidate that was checked without
>   CN, scene 11's words return to the responsible human before the
>   freeze of 2027-01-20 (the verifier's maintenance plan, R4.6). M20-3
>   and M21-3, the builds of M20's and M21's designs, land after MVP
>   2.0's tag. Apart from these: the Supervisor Domains workstream's
>   plan, and a decision on M22's tools.
> - **Step (4), the serialized mapping and invalidation protocol, is
>   complete** (M16). Every scenario but `remap` keeps its boot
>   mappings; `remap`'s own runs and its test rows, under emulation, are
>   in M16's build. M16 specifies one control operation at a time,
>   which takes the mappings in force from one declared state to
>   another, and which gives nothing before every hart that may hold a
>   translation of what was withdrawn has recorded that it discarded
>   it; states its proof targets; and builds it for a VS domain's
>   declared pages in one scenario, under emulation. The
>   declared states are sealed, and every hart's physical access profile
>   is built for their union: a change binds a guest, and not HS-mode
>   code on a breached hart. Its [plan](mvp-m16-plan.md) was accepted on
>   2026-12-01 (`dd7eb991`). It asks for three decisions, in order: the
>   plan; an additive revision of the security model and a design; and
>   the result.
>   [Revision 6](security-model-v1.md#revision-6-2026-12-04-mappings-that-change-among-declared-states)
>   was accepted on 2026-12-04 (`f4b93ba0`), and the
>   [design](mvp-m16-design.md) on 2026-12-04 (`d7531c0b`). The design
>   has one scenario, `remap`: two Linux VS domains, one declared page,
>   three declared states, and three changes among them. Each state's
>   G-stage tables are built before the boot barrier; each changed hart
>   makes its own step of a change; and the control hart orders the
>   steps, every withdrawal and its record before any give. Its build,
>   M16-3, under emulation, came in two ranges: the first (the scenario
>   and its tools, the guest's role program, the monitor's part, the
>   first part of the tests, and the protocol's model), accepted on
>   2026-12-06 (`43a41906`); and the second (the rest of the tests: 39
>   rows, 14 tests, 18 controls, four hostile-monitor rows, and three of
>   those again with the boundary off, each a test image and its runs,
>   and the counter of the claim's counts), accepted on 2026-12-06
>   (`5416822e`). M16-4 states the protocol's claim on a page of its
>   own, `mvp/docs/claim-mappings.md`, read with its required limit, and
>   ran the gates at one candidate, whose commit adds the litmus tests
>   M1 to M5 and the litmus record derived again (2026-12-07). M16's
>   result was accepted on 2026-12-07 (`767251e3`). Its
>   [evidence record](mvp-m16-evidence.md) has what was run, and the
>   result.
> - **M18's result is accepted, and satisfies MVP 2.0's step (5),
>   restart, notifications, and a management vocabulary** (M18). In
>   every scenario but `restart`, a VS
>   domain runs once in a boot: a paused VS domain never resumes, a
>   guest's reboot request ends the boot, and in M2's management
>   protocol and its shared pages no VS domain notifies another;
>   `restart`'s own runs and its test rows, under emulation, are in
>   M18's build. M18 named one use case, U6, static management, in
>   which every right to ask for an action on a VS domain, every
>   notification binding, and every restart attribute and start state is
>   a record of the sealed configuration, and hart 0 decides every
>   action from them alone; defined its vocabulary and evaluated both
>   policy triggers for it; and built, in one device-free scenario under
>   emulation, a VS domain restarted on its own hart, with its kernel
>   Image and device tree as measured at launch placed again from a
>   pristine copy, resumed after a pause, and notified by another.
>   What the tested runs under emulation show holds of honest HS code.
>   No hart is started or stopped after the boot barrier, and no
>   physical access profile changes within a boot. M18 is a bounded
>   piece of step (5), not its completion: the items that it leaves
>   await decisions of their own, and none is named a precondition of
>   step (6). Its [plan](mvp-m18-plan.md) was accepted on 2026-12-06
>   (`bbafea38`). It asks for three decisions, in order: the plan; an
>   additive revision of the security model and a design; and the
>   result.
>   [Revision 7](security-model-v1.md#revision-7-2026-12-07-restart-resume-and-notifications-under-static-management)
>   and the [design](mvp-m18-design.md) were accepted on 2026-12-07
>   (`688121de`, `0c445a97`). The design has one scenario, `restart`:
>   two Linux VS domains, VS domain 1 restartable, and five actions,
>   each by its own sealed grant (pause, terminate, resume, restart, and
>   notify). A restart places the measured kernel Image and device tree
>   again from a pristine copy, on the VS domain's own hart, and is not
>   measured again; a notification is a set of bits that the receiver's
>   own hart makes pending. Its build, M18-3, under emulation, was
>   accepted on 2026-12-11 as one range (`09ff2432`): the scenario
>   `restart` and its tools, a VS domain's own restart, the vocabulary,
>   the notifications, the lifecycle model, and the hostile-monitor
>   rows, with every run and test row of the design in
>   `./mvp/mvp check`. M18-4 states M18's claim on a page of its own,
>   `mvp/docs/claim-restart.md`, read with its required limit, and ran
>   the gates at one candidate, whose commit holds the target digests
>   and the litmus record derived again (2026-12-13). M18's result was
>   accepted on 2026-12-13 (`55edb503`). Its
>   [evidence record](mvp-m18-evidence.md) has what was run, and the
>   result.
> - **The second board's platform record is complete** (M19).
>   MVP 2.0 holds it apart from the seven steps: "the K3 Mini-ITX as a
>   second platform record" (S3-C.2). The project's second K3 board is
>   a K3 Pico-ITX, which the [plan](mvp-m19-plan.md) takes in the
>   Mini-ITX's place. Since M11 the MVP's boot prelude needs SBI 3.0,
>   and this board's resident firmware reports SBI 2.0; so the plan
>   chooses the MVP 1.0 release's images, as tagged, whose prelude asks
>   for SBI 2.0, and asks whether they pass there, from system reset
>   under the board's resident firmware, as release candidate 4's
>   campaign ran them on the COM260; and it records the board's facts
>   beside the COM260's. Every reset of that board is the responsible
>   human's: it has no reset dongle. It changes no claim. Its plan was
>   accepted on 2026-12-09 (`9eb466fe`). M19-2, the tools' changes for
>   the board, was accepted on 2026-12-10 (`80c94205`), and the
>   partition tool's online form on 2026-12-11 (`02bc0eed`), each on
>   the public branch `mvp-1.0-k3-pico-itx`, which starts at the
>   release's tag and is never merged. On 2026-12-11 the release's
>   images were staged on that board, characterized there, and run in
>   one campaign from system reset: 13 runs, each as declared, with 31
>   resets, each the responsible human's. M19's result, the
>   [board's page](k3-pico-itx-board.md) with the campaign's record, was
>   accepted on 2026-12-12 (`d3e774c5`).
> - **Model 0.3, the generalized model, is complete** (M17). MVP 2.0
>   holds it apart from the seven steps. Model 0.2, the
>   accepted abstract model, is of one fixed profile, so the MVP's
>   configurations are not its instances. Model 0.3 is an abstract
>   model beside it, in new modules that edit none of the accepted ones:
>   it takes an inventory and a proposal as data, restates Model 0.2's
>   obligations for every input that its validator accepts, five of them
>   in a narrower form, and has each of the four scenarios' core
>   configurations as an instance, generated at each build and accepted
>   by computation. Its validator and derivation agree with the
>   monitor's ported ones on 395 cases compared on the host. It proves
>   nothing about the C code, and the monitor does not refine it (the
>   claim ledger's rows C-59 to C-61, and U-13). Its
>   [plan](mvp-m17-plan.md) was accepted on 2026-12-01 (`9048d061`), its
>   [page](architecture-model-0.3.md) on 2026-12-03 (`829f5204`), and
>   its build, M17-3, on 2026-12-04 (`24afdea4`). Its result,
>   M17-4, was accepted on 2026-12-05 (`61102bdb`). Its
>   [evidence record](architecture-model-0.3-evidence.md) has the build
>   and the gates.
> - **The scaling and residual-risk analyses are written** (the
>   synthesis's rows H57 and H58). MVP 2.0 holds them apart from its
>   steps. The [first](h57-scaling-analysis.md) takes the ten risks of
>   growing beyond the pathfinder's fixed setting; the
>   [second](h58-residual-risk-analysis.md) takes what the project's
>   results rest on and do not show. Each says where the project
>   stands, on what evidence, and which planned step owns what
>   remains, and each ends in findings that are proposals for later
>   decisions. They were accepted on 2026-12-01 (`a7025418`), as
>   analyses and as of the tree that they read; their findings wait
>   for decisions of their own.

## At a glance

```text
Helium pathfinders; Models 0.1 and 0.2 .............. accepted (2026-07)
R0-R7: the single-hart runtime in QEMU .............. accepted (2026-07-27 to 2026-08-05)
B0-B7: K3 bring-up .................................. accepted (2026-10-06 to 2026-10-09)
S1 synthesis; S2 security model v1; S3 MVP plan ..... accepted (2026-10-18 to 2026-10-23)
MVP 1.0: M0 to M10 .................................. accepted (2026-10-26 to 2026-11-05)
MVP 1.0 release ..................................... published 2026-11-08 (tag mvp-1.0, 0b2a4367)
The CHERI platform, into main ....................... merged 2026-11-10 (a0d0b78b)
MVP plan revision S3-D: MVP 2.0's order ............. accepted 2026-11-10 (b332f658)
Security model v1, Part 1 Revision 4 ................ accepted 2026-11-11 (0b14b3b6)
MVP plan revision S3-E: the board's firmware ........ accepted 2026-11-16 (8f07d612)
MVP plan revision S3-F: MVP 2.0 re-cut .............. accepted 2026-12-10 (fee63d03)
MVP plan revision S3-G: MVP 2.0 on hardware ......... 2027-01-01, by the sign-off of the commit that adds it
M11: the physical boundary under the monitor ........ complete: emulation 2026-11-18 (cf79de89); one board 2026-11-23 (489efd38)
M12: the Supervisor Domains workstream .............. no part of MVP 2.0 (S3-G); its steps so far ended; a release of its own, its plan next
M13: the board's device facts ....................... complete: plan 2026-11-23 (ac3bd40f); result 2026-11-25 (d6d5492c)
M14: the device and DMA object model ................ complete: plan 2026-11-25 (d0ec2aee); model 2026-11-26 (5206c07a); result 2026-11-26 (15f884f7)
M15: the first device path, under emulation ......... complete: plan 2026-11-27; design 2026-11-27 (5c4d9243); build 2026-11-30 (c1107fed) and 2026-12-01 (11c681b2); result 2026-12-04 (8d823a23)
M16: the mapping and invalidation protocol .......... complete: plan 2026-12-01 (dd7eb991); Revision 6 2026-12-04 (f4b93ba0); design 2026-12-04 (d7531c0b); build 2026-12-06 (43a41906, 5416822e); result 2026-12-07 (767251e3)
M17: Model 0.3, the generalized model ............... complete: plan 2026-12-01 (9048d061); the model's page 2026-12-03 (829f5204); build 2026-12-04 (24afdea4); result 2026-12-05 (61102bdb)
M18: restart, notifications, and a vocabulary ....... complete: plan 2026-12-06 (bbafea38); Revision 7 and the design 2026-12-07 (0c445a97); build 2026-12-11 (09ff2432); result 2026-12-13 (55edb503)
M19: the second board's platform record ............. complete: plan 2026-12-09 (9eb466fe); the tools' changes 2026-12-10 (80c94205) and the online form 2026-12-11 (02bc0eed), on the branch mvp-1.0-k3-pico-itx; the campaign 2026-12-11; result 2026-12-12 (d3e774c5)
M20: the first non-Linux VS domain .................. plan 2026-12-10 (1f80b32e); the design 2026-12-11 (cf202895); its build, under emulation, under way
The H57 and H58 analyses ............................ accepted 2026-12-01 (a7025418)
M21: attestation over the measurement log ........... plan 2026-12-15 (04c263d3); the trial 2026-12-15; Revision 8 and the design 2026-12-17 (25f453bb); its build, under emulation, under way
M22: formalization .................................. plan 2026-12-19 (c9042f84); M22-2 delivered 2026-12-22; stage 3 left 2026-12-22; specifications and design accepted 2026-12-23 (82de7cf5, d45966bf); qualification on hold; a minor release of its own (S3-F)
Verifier maintenance ................................ plan and Revisions 1 and 2 accepted 2026-12-24 (908c8a90, be1123f9, d4ba2623); Revision 3 accepted 2026-12-25 (cdd7fb4d), its assessment ended 2026-12-26; Revision 4 accepted 2026-12-30 (79c254f7), and verify without CN with it (32bfe459)
The compatibility analysis .......................... planned; after the end of M12's revision 2; its own plan, and a minor release (S3-F, S3-G)
MVP 2.0's release ................................... waits for its runs on the K3 COM260 (the board plan, 2027-01-02), the verifier's two records, its candidate's gates, and the full review of mvp-2.0-rc1 (S3-F, S3-G)  <- YOU ARE HERE
The public demonstration (S3-F.6) ................... plan 2026-12-17 (5869c255); the build fixed 2027-01-20; at the end of January 2027
MVP 3.0 and MVP 4.0 ................................. named in the MVP plan; not planned
```

## Executive position

Beryllium is a small RISC-V HS-mode isolation engine for security
research, with rich services outside its core. Its authority model is
immutable ownership with explicit channels. Security model v1 states
the system's security properties as a central, declarative,
default-deny policy in the Type Enforcement family, with enforcement
derived from it; software capabilities and a runtime TE check stay
trigger-gated. The direction is C-first, Rocq-primary, RISC-V-first,
and open tooling only.

MVP 1.0, published on 2026-11-08, is a security-research demonstrator
on three of the COM260's eight X100 harts, under static ownership.
MVP 2.0 began with the responsible human's direction to assume a breach
inside the monitor: M11 put a physical boundary, enforced by M-mode,
under the monitor's own code. M13 then found the board's device facts,
before the device and DMA object model and the first device path are
planned; its result says what those steps can rely on, and what they
cannot. M14 then wrote that object model, as Revision 5 of the
security model, before any device path is planned; its result reads
the model against M13's record and against the emulated machine. M15
built the first device path against that model, under emulation
alone, and states its claim, with its required limit, on a page of its
own: on the board, M13's record alone leaves no unit with a bus master
that could be given to a VS domain.

## Milestone status

Short IDs name exact accepted commits. Up to MVP 1.0's release they are
commits of the project's private development history, which each linked
record names in full; from the release on, they are commits of this
repository's `main`.

| Phase | Milestone | Status | Record |
| --- | --- | --- | --- |
| Foundations | Helium pathfinders: five variants, including the fixed TE PoC | Complete. The comparison selected ownership plus explicit channels, with capabilities and TE trigger-gated. Current Helium source is `../helium-te-poc`. | [Comparison](pathfinder-comparison.md) |
| Foundations | Architecture Model 0.1 | Accepted 2026-07-22 | [Model 0.1](architecture-model-0.1.md) |
| Foundations | Architecture Model 0.2 | Accepted 2026-07-24, `e58adc3e` | [Model 0.2](architecture-model-0.2.md) |
| Foundations | Bounded single-hart runtime plan | Accepted 2026-07-25, `a81edbc3` | [Plan](single-hart-runtime-plan.md) |
| QEMU runtime | R0 fixed-profile freeze | Accepted 2026-07-27, `64a88b15` | [Freeze](single-hart-runtime-r0-freeze.md) |
| QEMU runtime | R1 pure-C mechanism | Accepted 2026-07-28, `a6e0bb17` | [Record](single-hart-runtime-r1-review-summary.md) |
| QEMU runtime | R2 Sv39x4 G-stage backend | Accepted 2026-07-28, `6e1cb579` | [Record](single-hart-runtime-r2-review-summary.md) |
| QEMU runtime | R3 boot and first VS entry | Accepted 2026-07-29, `6fb65b28` | [Record](single-hart-runtime-r3-review-summary.md) |
| QEMU runtime | R4 traps and context | Accepted 2026-07-29, `0783dfc6` | [Record](single-hart-runtime-r4-review-summary.md) |
| QEMU runtime | R5 checked domain switch | Accepted 2026-07-30, `165f4d00` | [Record](single-hart-runtime-r5-review-summary.md) |
| QEMU runtime | R6 adversarial images | Accepted 2026-08-05, `7ba3649f`: 47 entries, 64 QEMU runs | [Record](single-hart-runtime-r6-review-summary.md) |
| QEMU runtime | R7 bounded exact-byte proof | Accepted 2026-08-05, `9bf22913`: bounded, not whole-system | [Record](single-hart-runtime-r7-review-summary.md) |
| K3 bring-up | B0 boot marker | Accepted 2026-10-06, `bb8fd210`: 3 of 3 kexec runs | [Record](k3-b0-result-review-summary.md) |
| K3 bring-up | B1 R3/R4 first VS entry and exits | Accepted 2026-10-06, `b44c3c6b`: 3 of 3 | [Record](k3-b1-result-review-summary.md) |
| K3 bring-up | B2 R5 checked switch | Accepted 2026-10-06, `898af4e0`: 4 of 4 | [Record](k3-b2-result-review-summary.md) |
| K3 bring-up | B3 U-Boot `booti` shim | Accepted 2026-10-06, `9b4860a0`: 4 of 4 | [Record](k3-b3-result-review-summary.md) |
| K3 bring-up | B4 R6 and R7 re-derived for the K3 images | Accepted 2026-10-07, `135b1d3a`: host, QEMU, and Rocq only | [Record](k3-b4-result-review-summary.md) |
| K3 bring-up | Accepted-tool fixes | Accepted 2026-10-07, `c60896e3` | [Record](accepted-tool-fixes-review-summary.md) |
| K3 bring-up | B5 first real guest: bare-metal, guest SBI subset, Sstc timer | Accepted 2026-10-07, `82956239`: 4 of 4 | [Plan](k3-b5-plan.md), [record](k3-b5-result-review-summary.md) |
| K3 bring-up | B6 uniprocessor Linux `v7.2` guest | Accepted 2026-10-08, `e20c55df`: 5 of 5 (4 kexec, 1 U-Boot) | [Plan](k3-b6-plan.md), [record](k3-b6-result-review-summary.md) |
| K3 bring-up | B7 two Linux guests on one hart | Accepted 2026-10-09, `7b6b846b`: 4 of 4 kexec runs | [Plan](k3-b7-plan.md), [record](k3-b7-result-review-summary.md) |
| Dropped | R8 formal K3 core validation | Dropped 2026-10-08; see [dropped workstreams](#dropped-workstreams) | [Plan](single-hart-runtime-r8-plan.md), [H0 record](single-hart-runtime-r8-h0-review-summary.md) |
| Dropped | KVM0 Linux/KVM-on-K3 qualification | Dropped 2026-10-08; see [dropped workstreams](#dropped-workstreams) | [Plan](k3-kvm0-plan.md), [K0-S record](k3-kvm0-k0s-review-summary.md) |
| Re-baseline | Step 3 roadmap re-baseline | Accepted 2026-10-08, `ecad45d8` | This page's Git history |
| Synthesis and model | S1: the Helium-to-Beryllium synthesis | Accepted 2026-10-18, `fd670dcd` | [Synthesis](he-to-be-synthesis.md), [record](s1-te-trigger-revision-review-summary.md) |
| Synthesis and model | S2: security model v1 | Accepted 2026-10-22, `0e3eec8b` | [Model](security-model-v1.md), [record](security-model-v1-review-summary.md) |
| Synthesis and model | S3: the MVP plan | Revision 1 accepted 2026-10-23, `93967fba`; Plan revisions S3-A to S3-C, 2026-10-29 to 2026-11-01 | [Plan](mvp-plan.md), [record](mvp-plan-review-summary.md) |
| MVP 1.0 | M0: the MVP line, the multi-hart substrate, and the harness | Accepted 2026-10-26, `b2669725` | [Plan](mvp-m0-plan.md), [record](mvp-m0-result-review-summary.md) |
| MVP 1.0 | M1: the TE scenario on two Linux guests, each on its own hart | Accepted 2026-10-27, `ff84533c` | [Plan](mvp-m1-plan.md), [record](mvp-m1-result-review-summary.md) |
| MVP 1.0 | M2: a static protected VS domain beside an untrusted Linux | Accepted 2026-10-28, `18d552bc` | [Plan](mvp-m2-plan.md), [record](mvp-m2-result-review-summary.md) |
| MVP 1.0 | M3: the policy layer and the hart binding in the model | Accepted 2026-10-28, `b0a0f352` | [Plan](mvp-m3-plan.md), [record](mvp-m3-result-review-summary.md) |
| MVP 1.0 | M4: release candidate 1 | Accepted 2026-10-29, `c5df0cfa` | [Plan](mvp-m4-plan.md), [record](mvp-m4-result-review-summary.md) |
| MVP 1.0 | M5: release candidate 2, booted from system reset | Accepted 2026-10-30, `3867c66c` | [Plan](mvp-m5-plan.md), [record](mvp-m5-result-review-summary.md) |
| MVP 1.0 | M6: release candidate 3, the MVP core profile | Accepted 2026-10-31, `89ef04e9` | [Plan](mvp-m6-plan.md), [record](mvp-m6-result-review-summary.md) |
| MVP 1.0 | M7: interactive guests | Accepted 2026-11-02, `e1a6395e` | [Plan](mvp-m7-plan.md), [record](mvp-m7-result-review-summary.md) |
| MVP 1.0 | M8: the first verification plan | Accepted 2026-11-04, `12b0e71b`: inconclusive under its decision rule; no C-level contract proof, and the claim unchanged | [Plan](mvp-m8-plan.md), [record](mvp-m8-result-review-summary.md) |
| MVP 1.0 | M9: measurement | Accepted 2026-11-03, `892b68c8` | [Plan](mvp-m9-plan.md), [record](mvp-m9-result-review-summary.md) |
| MVP 1.0 | M10: release candidate 4 | Accepted 2026-11-05, `d70a8535` | [Plan](mvp-m10-plan.md), [record](mvp-m10-result-review-summary.md) |
| Release | MVP 1.0 | Published 2026-11-08: the tag `mvp-1.0`, on `0b2a4367` | `RELEASE.md` at the repository's root |
| CHERI | The CHERI platform, a build variant of the monitor for CHERI v0.9.3 under emulation | Merged into `main` 2026-11-10, `a0d0b78b` | [CHERI platform](cheri-platform.md) |
| MVP 2.0 | Plan revision S3-D: M11 first, M12 beside it, and the terminology rule | Accepted 2026-11-10, `b332f658` | [MVP plan](mvp-plan.md) |
| MVP 2.0 | Security model v1, Part 1 Revision 4: the attacker after a hart's activation | Accepted 2026-11-11, `0b14b3b6` | [Security model](security-model-v1.md) |
| MVP 2.0 | M11: the physical boundary under the monitor | Plan accepted 2026-11-11, `77eabce5`; result under emulation accepted 2026-11-18, `cf79de89`; result on one board accepted 2026-11-23, `489efd38`: complete | [Plan](mvp-m11-plan.md), [board addendum](mvp-m11-board-addendum.md), [evidence](mvp-m11-evidence.md) |
| MVP 2.0 | Plan revision S3-E: the board-firmware amendment | Accepted 2026-11-16, `8f07d612` | [MVP plan](mvp-plan.md) |
| MVP 2.x | M12: the Supervisor Domains workstream | No part of MVP 2.0 since Plan revision S3-G; a minor release of its own, its plan next. Its first plan accepted 2026-11-15, `5ea5243a`; M12-1 to M12-4, M12-7.1 to M12-7.6, and M12-5 (narrowed to its firmware half) ended by 2026-11-21; revision 2 accepted 2026-11-21, `87f13d56`: its steps wait on answers | [Plan](mvp-m12-plan.md), [revision 1](mvp-m12-plan-revision-1.md), [revision 2](mvp-m12-plan-revision-2.md) |
| MVP 2.0 | M13: the board's device facts | Plan accepted 2026-11-23, `ac3bd40f`; result accepted 2026-11-25, `d6d5492c`: complete | [Plan](mvp-m13-plan.md), [record](k3-com260-devices.md), [result](mvp-m13-result.md) |
| MVP 2.0 | M14: the device and DMA object model | Plan accepted 2026-11-25, `d0ec2aee`; the model, security model v1 Revision 5, accepted 2026-11-26, `5206c07a`; result accepted 2026-11-26, `15f884f7`: complete | [Plan](mvp-m14-plan.md), [model](security-model-v1.md#revision-5-2026-11-25-the-device-and-dma-object-model), [result](mvp-m14-result.md) |
| MVP 2.0 | M15: the first device path, under emulation | Plan accepted 2026-11-27 (`4e0daa11`); design accepted 2026-11-27 (`5c4d9243`); the build's first range (M15-3a to M15-3e) accepted 2026-11-30 (`c1107fed`); its second range (M15-3f) accepted 2026-12-01 (`11c681b2`); its result accepted 2026-12-04 (`8d823a23`) | [Plan](mvp-m15-plan.md), [design](mvp-m15-design.md), [evidence](mvp-m15-evidence.md), [result](mvp-m15-result.md); the claim, `mvp/docs/claim-device.md` |
| MVP 2.0 | M16: the serialized mapping and invalidation protocol | Plan accepted 2026-12-01 (`dd7eb991`); Revision 6 of the security model accepted 2026-12-04 (`f4b93ba0`); the design accepted 2026-12-04 (`d7531c0b`); the build's first range (M16-3a to M16-3c, with the first parts of M16-3d and M16-3e) accepted 2026-12-06 (`43a41906`); its second range (the rest of M16-3d) accepted 2026-12-06 (`5416822e`); its result accepted 2026-12-07 (`767251e3`) | [Plan](mvp-m16-plan.md), [Revision 6](security-model-v1.md#revision-6-2026-12-04-mappings-that-change-among-declared-states), [design](mvp-m16-design.md), [evidence](mvp-m16-evidence.md); the claim, `mvp/docs/claim-mappings.md` |
| MVP 2.0 | M17: Model 0.3, the generalized model | Plan accepted 2026-12-01 (`9048d061`); the model's page accepted 2026-12-03 (`829f5204`); the build accepted 2026-12-04 (`24afdea4`); its result accepted 2026-12-05 (`61102bdb`) | [Plan](mvp-m17-plan.md), [page](architecture-model-0.3.md), [evidence](architecture-model-0.3-evidence.md) |
| MVP 2.0 | M18: restart, notifications, and a management vocabulary | Plan accepted 2026-12-06 (`bbafea38`); Revision 7 of the security model and the design accepted 2026-12-07 (`688121de`, `0c445a97`); the build (M18-3) accepted 2026-12-11 (`09ff2432`) as one range; its result accepted 2026-12-13 (`55edb503`) | [Plan](mvp-m18-plan.md), [design](mvp-m18-design.md), [evidence](mvp-m18-evidence.md); the claim, `mvp/docs/claim-restart.md` |
| MVP 2.0 | M19: the second board's platform record | Plan accepted 2026-12-09 (`9eb466fe`); M19-2, the tools' changes, accepted 2026-12-10 (`80c94205`), and the partition tool's online form 2026-12-11 (`02bc0eed`), on the branch `mvp-1.0-k3-pico-itx`; the campaign run 2026-12-11; the result, the board's page with the campaign's record, accepted 2026-12-12 (`d3e774c5`) | [Plan](mvp-m19-plan.md), [board's page](k3-pico-itx-board.md) |
| MVP 2.0 | Plan revision S3-F: MVP 2.0 at step (5), minor releases after it, and the release process | Accepted 2026-12-10, `fee63d03` | [MVP plan](mvp-plan.md) |
| MVP 2.0 | Plan revision S3-G: MVP 2.0 on hardware, its release candidate, and the Supervisor Domains workstream | 2027-01-01, accepted by the sign-off of the commit that adds it | [MVP plan](mvp-plan.md#plan-revision-s3-g-mvp-2-0-on-hardware-its-release-candidate-and-the-supervisor-domains-workstream) |
| MVP 2.0 | M20: the first non-Linux VS domain | Plan accepted 2026-12-10 (`1f80b32e`); the design, with the bake-off's record, accepted 2026-12-11 (`cf202895`) | [Plan](mvp-m20-plan.md), [design](mvp-m20-design.md) |
| MVP 2.0 | M21: attestation over the measurement log, with a simulated root of trust | Plan accepted 2026-12-15 (`04c263d3`); Revision 8 of the security model and the design accepted 2026-12-17 (`1ad56514`, `25f453bb`) | [Plan](mvp-m21-plan.md), [design](mvp-m21-design.md) |
| MVP 2.0 | The runs on the K3 COM260, before the release candidate (S3-G.2) | Plan 2027-01-02, accepted by the sign-off of the commit that adds it | [Board plan](mvp-2.0-board-plan.md) |
| MVP 2.0 | The public demonstration (S3-F.6) | Plan accepted 2026-12-17 (`5869c255`) | [Plan](mvp-demonstration-plan.md) |
| MVP 2.0 | M22: formalization, stage 2 for the decision functions (stage 3, for the trap vector and the resume tail, left on 2026-12-22) | Plan accepted 2026-12-19 (`c9042f84`); specifications and design accepted 2026-12-23 (`82de7cf5`, `d45966bf`) | [Plan](mvp-m22-plan.md), [specifications](mvp-m22-specifications.md), [design](mvp-m22-design.md) |
| MVP 2.0 | The scaling and residual-risk analyses (H57, H58) | Accepted 2026-12-01 (`a7025418`), as analyses and as of the tree that they read | [Scaling](h57-scaling-analysis.md), [residual risk](h58-residual-risk-analysis.md) |

## Planned sequence

MVP 2.0's focus is "finalize core architecture and formalize" (Plan
revision S3-C). Plan revision S3-D put M11 first, with M12 beside it;
the seven steps that S3-C named for MVP 2.0 then follow in their order,
each a precondition of the next. Each step needs its own plan, accepted
at its own commit, and none is authorized until then. The table has that
order; Plan revisions S3-F and S3-G changed it, as the last paragraph of
this section says.

| Order | Step | Scope | State |
| --- | --- | --- | --- |
| First | M11: the physical boundary | Each hart that the monitor uses confined by a physical access profile that M-mode programs from a description built offline; the other harts parked | Complete (2026-11-23) |
| Beside M11 | M12: the supervisor-domain lane | The memory protection tables of the RISC-V Supervisor Domains Access Protection specification, under emulation and outside the claim: questions for its authors, directed tests, its model in the Sail RISC-V model, and review of others' series | No part of MVP 2.0 since Plan revision S3-G. It goes on as the Supervisor Domains workstream, with a minor release of its own; its plan is next |
| (1) | M13: the board's device facts | The IOMMU and the IOPMPs, interrupts, reset, and device ownership of the K3 COM260 board, from documents, sources, the board's own Linux, and probe images | Complete (2026-11-25) |
| (2) | M14: the device and DMA object model | What a device is to the security model, as an additive revision of it, with the synthesis's policy questions H06 ("authority without a mapping") and H07 (when a finer type has security meaning) answered where devices and the service VS domain make them concrete. It chooses no device and no mechanism | Complete (2026-11-26): its [result](mvp-m14-result.md) |
| (3) | M15: one static pass-through device path and the I/O service VS domain | The implementation plan's milestone 5, under emulation first, and without the restart, which is step (5)'s. One assignment unit is to be given to one VS domain for a whole boot, with an IOMMU model in the path of its bus masters' requests; each invariant of Revision 5 is to be shown, or what cannot be shown named in the limit. A device path on the board needs a plan of its own afterwards | [Plan](mvp-m15-plan.md) accepted 2026-11-27 (`4e0daa11`); [design](mvp-m15-design.md) accepted 2026-11-27 (`5c4d9243`); the build's first range accepted 2026-11-30 (`c1107fed`), and its negative cases, M15-3f, 2026-12-01 (`11c681b2`); its [result](mvp-m15-result.md) accepted 2026-12-04 (`8d823a23`) |
| (4) | M16: the serialized mapping and invalidation protocol | The implementation plan's milestone 4, which the device path and dynamic management both need, with its proof targets. One control operation at a time is to take the G-stage mappings in force for a VS domain from one declared state to another, under emulation, with the device side specified and not built | Its [plan](mvp-m16-plan.md) was accepted on 2026-12-01 (`dd7eb991`), and Revision 6 of the security model and its [design](mvp-m16-design.md) on 2026-12-04 (`f4b93ba0`, `d7531c0b`); its build, M16-3, under emulation, was accepted in two ranges on 2026-12-06 (`43a41906`, `5416822e`); its result was accepted on 2026-12-07 (`767251e3`), in its [evidence record](mvp-m16-evidence.md) |
| (5) | M18: dynamic management | Restart, notifications, and a management vocabulary, after the runtime-check (H08) and capability (H09) triggers are evaluated for it. For one named use case, U6, static management, whose rights, notification bindings, and restart attributes are all sealed before boot: in one device-free scenario under emulation, a VS domain restarted on its own hart, with its kernel Image and device tree as measured at launch placed again from a pristine copy, resumed after a pause, and notified by another. M18 is a bounded piece of step (5), not its completion | Its [plan](mvp-m18-plan.md) was accepted on 2026-12-06 (`bbafea38`); Revision 7 of the security model and its [design](mvp-m18-design.md) were accepted on 2026-12-07 (`688121de`, `0c445a97`); its build, M18-3, under emulation, was accepted on 2026-12-11 (`09ff2432`); its result was accepted on 2026-12-13 (`55edb503`), in its [evidence record](mvp-m18-evidence.md) |
| (6) | M20: the first non-Linux VS domain | Chosen by a bake-off of runtimes, after the service ABI is demonstrated: four tried, Hermit and seL4 with Microkit among them, and LiteBox not tried; by its plan's defaults, a runtime taking `anchor`'s protected VS domain's part in a scenario of its own, beside Linux, under emulation | Its [plan](mvp-m20-plan.md) was accepted on 2026-12-10 (`1f80b32e`); its [design](mvp-m20-design.md), accepted on 2026-12-11 (`cf202895`), takes Hermit and the purpose-built runtime as two workstreams, each its own minor release |
| (7) | M21: attestation over MVP 1.0's measurement log | A simulated root of trust, after the log's event semantics, the verifier's trust boundary, key custody, freshness, and replay rules are fixed; by its plan's defaults, a program on the workstation that launches the enrolled emulated build itself, appraises the run, replays the log, and only then signs at most one report of the launch, under emulation alone | Its [plan](mvp-m21-plan.md) was accepted on 2026-12-15 (`04c263d3`); Revision 8 of the security model and its [design](mvp-m21-design.md) were accepted on 2026-12-17 (`1ad56514`, `25f453bb`); a minor release (S3-F) |
| Last | The compatibility analysis | The identity, ownership, measurement, and ABI boundaries of memory protection tables and of CoVE, against MVP 2.0's architecture; it builds on M12 | Planned |

MVP 2.0 also holds, apart from its steps, Model 0.3, the generalized model
([M17's plan](mvp-m17-plan.md), accepted 2026-12-01, its
[page](architecture-model-0.3.md), accepted 2026-12-03, and its
[evidence record](architecture-model-0.3-evidence.md), with its result
accepted on 2026-12-05); the synthesis's
scaling and residual-risk analyses (H57, H58: the
[first](h57-scaling-analysis.md) and the
[second](h58-residual-risk-analysis.md), accepted 2026-12-01); and a
second board's platform record (M19, on a K3 Pico-ITX in the Mini-ITX's
place). S3-C named two more things that Plan revision S3-F places
elsewhere: sealed storage and anti-rollback, features of the simulated
root of trust, are with step (7); and new object classes, additive
revisions of the security model, wait for plans of their own. S3-C's
"formalize" means stage 2 of
the [project snapshot](project-snapshot-mvp-1.0-rc2.md)'s verification
stages for the proof-bearing subset's decision functions, and stage 3's
cut-point contracts for the trap vector and the resume tail.

Plan revision S3-F, accepted on 2026-12-10 (`fee63d03`), changes this
sequence: steps (1) to (5) keep their order, and MVP 2.0 ends at step
(5), M18. S3-F had it wait for M12's end too, which Plan revision S3-G
takes back; S3-G has it wait for runs on a board instead. Steps (6) and
(7), formalization, and the compatibility analysis each become a minor
release of MVP 2.0's line (2.1, 2.2, and so on, in the order of
release), developed in parallel, each after its own dependencies, and
landed on `main` one release at a time. The plan of step (6), M20, was
proposed on 2026-12-10, on the
responsible human's word of that day, and accepted the same day
(`1f80b32e`). Its design, accepted on 2026-12-11 (`cf202895`), takes
Hermit and the purpose-built runtime as two workstreams, each its own
result and minor release. The plan of step (7), M21, was proposed on
2026-12-14, and accepted on 2026-12-15 (`04c263d3`). Its design, with
Revision 8 of the security model, was accepted on 2026-12-17
(`25f453bb`). The plan of the public demonstration, which S3-F.6 sets
out, was proposed and accepted on 2026-12-17 (`5869c255`). The plan
of formalization, M22, was proposed and accepted on 2026-12-19
(`c9042f84`). Stage 3 left it on 2026-12-22, on the responsible
human's decision at its stop 5, and its specifications and its design
were proposed on 2026-12-22 and accepted on 2026-12-23 (`82de7cf5`,
`d45966bf`).

## Dropped workstreams

On 2026-10-08 the responsible human dropped two workstreams. Their records
stay as history, exactly as recorded, and a new plan may recreate either.
The B-series results do not stand in for the evidence these workstreams
planned; they are diagnostic bring-up evidence.

- **KVM0**, native Linux/KVM qualification on K3 (packages K0-P to K0-R).
  It was parked on 2026-10-06, when B0 was decoupled from it, and dropped
  on 2026-10-08 by the instruction `we will also drop the kvm0 workstream,
  we can create again if needed`. Accepted at their own boundaries: Plan
  revision K0-A `5227266c` (2026-09-25), the K0-I offline tooling
  `abd092a1` (2026-09-26), the K0-S preparation/status target `c6570558`
  (2026-09-29), and the K0-SC, K0-SC1, and K0-SC1-A plan texts. The
  corrected K0-SC1-B target `13463e4f` and its packet `f2135556` remain
  unaccepted. K0-X and K0-R never ran.
- **R8**, formal K3 core validation (stages H0-H4). It was dropped on
  2026-10-08 by the form answer `r8=drop`. Accepted history: plan
  `7d0f0cbf`, Plan revisions R8-A `8fa9d672` and R8-C `f47ae602`, the
  H0/R8-C target `1999ee70` (2026-09-17, `BLOCKED-NOT-READY`,
  `r8_h0_exit=not-met`), and the R8-ALM1-A plan text (2026-09-29). H1-H4
  were never authorized or run. The accepted MVP plan does not recreate a
  formal K3 evidence package (D4); M0's platform record takes its place
  as diagnostic evidence.

## Other workstreams

- **The CHERI platform:** a build variant of the MVP's monitor for
  CHERI v0.9.3, with CHERI Linux guests, run under emulation and
  checked beside the plain variant, whose images it leaves unchanged.
  It joined `main` on 2026-11-10 (`a0d0b78b`), and its check is one of
  M11's gates. It is outside MVP 1.0's claim. Its page is
  [the CHERI platform](cheri-platform.md); CHERI on hardware stays an
  MVP 3.0 track.
- **As they stood at the release's source commit (2026-11-05), and not
  maintained here:** documentation reproducibility (the exact 24-path
  target `7cf4c4a1`, accepted on 2026-09-30 for one environment only)
  and evidence retention (its first phase's read-only inventory complete;
  its second phase blocked). Both belonged to the private development
  line.

## Gates and boundaries

- **The development line:** this repository's `main`. Each commit is
  prepared unsigned and joins `main` only when the responsible human
  signs it off and pushes it; his sign-off of a plan's proposing commit
  is that plan's acceptance. Automation pushes nothing, tags nothing,
  and publishes nothing, and a publication gate checks every push to a
  public remote.
- **Each step's authority:** a milestone plan, accepted at its own
  commit, authorizes its own work packages, or those of them that it
  names, and nothing else. Its stop conditions return the work to the
  responsible human. Its soft limits stop the work for re-evaluation,
  and never cut it.
- **The board:** the MVP plan's board policy: Plan revision S3-A's
  items 1 to 7, S3-C's item 8, and S3-E's items 9 to 13. Boots are from
  system reset; kexec is not used; U-Boot's saved environment changes
  only within a recorded session, and is restored at its end; no step of
  the project's own writes the NOR beyond that session's recorded
  `saveenv`; and a microSD card session runs only under a milestone
  plan, on the responsible human's word, with him present. Every board
  session waits for his word that the board is free.
- **Claims:** MVP 1.0's claim and its required limit are
  `mvp/docs/claim.md`, the boundary's are
  `mvp/docs/claim-boundary.md`, the first device path's are
  `mvp/docs/claim-device.md`, the mapping and invalidation
  protocol's are `mvp/docs/claim-mappings.md`, and those of restart,
  notifications, and a management vocabulary are
  `mvp/docs/claim-restart.md`; the claim ledger beside them maps each
  claim to its method and its evidence. Board results are diagnostic
  evidence from one board, never hardware validation.
- **Work bound for another project** (M12): written only with AI tools
  that can be disclosed by name, under the destination's licence and
  contribution policy. Every offer is the responsible human's, in his
  own name.
- **Development kernel and BSP:** not selected, and not needed so far:
  the guests use the pinned upstream Linux as a test input. The first
  device path (M15), one emulated NVMe function given to one VS domain,
  uses that Linux too, with the options that the device needs. A device
  path on the board would reopen the question.
- **Root integration:** `bringup/` and `tests/unit` stay outside the
  root `Makefile`, `be`, and `scripts/check-be.sh`, which carry
  predecessor acceptance pins.

## Open engineering risks

| Risk | Current evidence | Required response |
| --- | --- | --- |
| Board results read as hardware validation | B0-B7, MVP 1.0's campaigns, and M11's two sittings ran on one COM260, under the vendor's firmware or a firmware build of the project's own. | Call them diagnostic evidence from one board, and scope every claim to the exact board, firmware, tools, and procedure, as the claim pages' required limits do. |
| Devices' memory accesses | The K3's documents describe nine IOPMPs and an IOMMU; no device tree that this board boots with declares either. M13's record shows no mechanism on this board that bounds a device's memory accesses: as booted the IOMMU is in `Off` mode and three PCIe ports bypass it, and no IOPMP's state is established (the results of two probes are held). | Revision 5 of the security model (M14) says what has to bound them, without naming a mechanism, and gives no VS domain a device whose memory accesses nothing confines (I30 (d)). The [M15 plan](mvp-m15-plan.md), step (3)'s, starts the first device path under emulation, where an IOMMU model can be put in the path of a device's requests, and plans nothing on this board: by [M14's result](mvp-m14-result.md), M13's record alone leaves no unit with a bus master there that could be given to a VS domain ([M13's result](mvp-m13-result.md), section 3, has what the record shows). A device path on the board needs a plan of its own. |
| The firmware below the boundary | The boundary rests on M-mode code: OpenSBI at a pinned commit, with a small series of the project's own additions. | Keep the firmware pinned and its additions small and reviewed, and name it in every board result (the M11 plan and its board addendum). |
| Open audit findings | Low-severity findings S5-S8 and S10 remain open; R4's 3 s QEMU budget fails on slow hosts. | Fix under separate direction (the MVP plan's D11). |
| The verifier's inputs | The package closure's fetch was fixed in debt sweep 6 (`291f7e94`, MVP README item 133). The [assessment of the remaining inputs](mvp-verifier-inputs-plan.md#revision-3-a-verifier-without-cn-for-one-release) could not show the origin and terms of every file. | [Revision 4](mvp-verifier-inputs-plan.md#revision-4-the-remaining-tools-on-their-declared-licences), accepted on 2026-12-30 (`79c254f7`), takes them on their declared licences, for local use only. Keep the closure's sources and self-test current, the excluded archives and the old image out of use, and the code that CN checked as it was. |
| Generated-asset reproducibility | Browser, link, and static gates work; independent byte identity remains open. | Pin and compare generator inputs, or define a bounded semantic reproducibility claim. |
| Publication and provenance | The development line is public, and every commit on it carries the responsible human's sign-off. | Keep the publication gate on every push, and the AI-assistance disclosure (`mvp/docs/ai-assistance.md`) current. |

## Later phases

The project's longer-range milestones are the
[implementation plan](implementation-plan.md)'s milestones 3 to 10. The
MVP ladder (Plan revision S3-C, re-cut by S3-D) places them. MVP 1.0
took the static part of milestone 4 and measurement. MVP 2.0 takes the
device path (milestone 5), the serialized protocol (milestone 4),
dynamic management (milestone 3's dynamic part), and attestation; Plan
revision S3-F releases attestation, like the rest of MVP 2.0's row
after step (5), as a minor release after MVP 2.0. MVP 3.0 is a set of
research tracks, each with its own trigger and hardware precondition:
memory protection tables and CoVE on hardware, CHERI, and policy
composition. MVP 4.0 is general guests, defined by a guest profile that
its plan fixes. Each rung, and each step in it, needs its own plan.

| Phase | Goal | Key non-goal | Rung |
| --- | --- | --- | --- |
| One protected VS domain and OS boundary | A Linux management VS domain plus a protected VS domain; guest SBI, hypercall, notification, lifecycle, restart, failure, and measurement boundaries. | No general cloud/VMM product, broad guest SBI, or accidental stable UAPI. | MVP 1.0 took a static protected VS domain (M2); the dynamic part is MVP 2.0's step (5) |
| Serialized multicore | Static CPU ownership, per-core fast paths, and one bounded serialized lifecycle, ownership, and invalidation path. | No fine-grained locking, work stealing, or shared run queue. | MVP 1.0 took the static part; the protocol is MVP 2.0's step (4) |
| I/O service and DMA containment | One restartable service/device class with interrupt, reset, IOMMU/IOPMP, cache, and DMA ownership. | No generic device framework or whole-platform DMA claim. | MVP 2.0's steps (1) to (3); M13 is step (1), M14 is step (2), and M15 is step (3), which starts under emulation and builds no restart |
| Policy triggers | Capabilities only for delegation, attenuation, transfer, or revocation needs; a runtime TE check only for an independent mandatory denial. Under M01-A, the TE-family policy specification comes from S2 and is not trigger-gated. | No policy framework in the core or selection by preference. | Evaluated for dynamic management in MVP 2.0's step (5); policy composition is an MVP 3.0 track |
| Measured launch and attestation | Bind exact core, configuration, and VS-domain artifacts to explicit roots of trust and update/replay rules. | Measurement is not attestation. | Measurement in MVP 1.0 (M9); attestation is MVP 2.0's step (7), M21, a minor release |
| Assurance and source-to-binary | Selected refinement, binary correspondence, coverage, traceability, and deployment crosswalks using open normative tools. | No claim of whole-system proof or certification without an evaluator. | MVP 1.0's first verification plan (M8); MVP 2.0's "formalize"; the rest with milestone 9 |
| Clean public migration | A new clean Beryllium repository with selected reviewed source and artifacts, then upstream or foundation disposition. | No direct publication of internal history or automated release approval. | Done for MVP 1.0 (published 2026-11-08, with fresh history); upstream or foundation disposition remains (milestone 10) |
| MVP core profile | Replace the fixed-profile prelude with the MVP's own configuration, validated, sealed, and derived at boot. | — | Retired by M6 (release candidate 3, 2026-10-31) |

Arm portability remains conditional.

## Status legend

| Mark | Meaning |
| --- | --- |
| **ACCEPTED** | Responsible-human decision applies to the cited exact boundary only. |
| **PLANNED** | In the sequence; not authorized until its own plan or decision is accepted. |
| **DROPPED** | Stopped by responsible-human direction; records stay as history; a new plan may recreate it. |
| **BLOCKED** | A required fact, gate, plan, or authorization is missing. |
| **NOT RUN** | The named execution or evidence does not exist. |
| **TRIGGER-GATED** | Consider only after a documented concrete need fires the stated trigger. |

**State discipline:** `accepted` means a human decision on one exact target;
`ready` means the named gate prerequisites are met; `authorized` means bounded
work may proceed; and `run` means execution evidence exists. These states are
independent, and none implies another.

```text
roadmap_status_date=2027-01-01
roadmap_maintained_on=the-public-development-line-from-2026-11-23
roadmap_earlier_version=git-show-mvp-1.0:planning/roadmap.md
mvp_1_0=published-2026-11-08;tag-mvp-1.0;release-commit-0b2a4367;milestones-M0-M10-accepted
development_line=main;each-commit-signed-off-and-pushed-by-the-responsible-human
cheri_platform=merged-into-main-2026-11-10-a0d0b78b;emulation-only;outside-the-claim
mvp_2_0_order=M11-first;then-S3-C-steps-1-to-5;2.0-ends-at-step-5-by-S3-F;with-board-runs-and-without-M12-by-S3-G;then-steps-6-and-7-formalization-the-compatibility-analysis-and-the-Supervisor-Domains-workstream-as-minor-releases
s3d=accepted-2026-11-10-b332f658
security_model_v1_revision_4=accepted-2026-11-11-0b14b3b6
s3e=accepted-2026-11-16-8f07d612
s3f=accepted-2026-12-10-fee63d03;MVP-2.0-at-step-5-M18;its-wait-for-M12's-end-taken-back-by-s3g;the-rest-minor-releases-2.x-in-parallel;the-release-process-for-2.0-and-2.x;a-public-demonstration-at-the-end-of-January-2027
s3g=2027-01-01;accepted-by-the-sign-off-of-the-commit-that-adds-it;MVP-2.0-needs-runs-on-one-K3-COM260-before-its-candidate;its-tag-after-his-full-review-of-mvp-2.0-rc1;M12-no-part-of-MVP-2.0;M12-the-Supervisor-Domains-workstream-with-a-minor-release-of-its-own
security_model_v1_revision_5=accepted-2026-11-26-5206c07a
security_model_v1_revision_6=accepted-2026-12-04-f4b93ba0
security_model_v1_revision_7=accepted-2026-12-07-688121de
m11=complete;plan-77eabce5;emulation-result-cf79de89-2026-11-18;board-result-489efd38-2026-11-23
m12=the-Supervisor-Domains-workstream;no-part-of-MVP-2.0-by-S3-G;a-minor-release-of-its-own;its-plan-next;plan-5ea5243a-2026-11-15;steps-M12-1-to-M12-5-and-M12-7.1-to-M12-7.6-ended;revision-2-87f13d56-2026-11-21-waits-on-others
m13=complete;plan-ac3bd40f-2026-11-23;result-d6d5492c-2026-11-25
m14=complete;plan-d0ec2aee-2026-11-25;model-security-model-v1-Revision-5-5206c07a-2026-11-26;result-15f884f7-2026-11-26;no-device-and-no-mechanism-chosen
m15=complete;MVP-2.0-step-3;the-first-device-path;under-emulation;nothing-on-the-board;plan-4e0daa11-2026-11-27;design-5c4d9243-2026-11-27;build-first-range-M15-3a-to-M15-3e-c1107fed-2026-11-30;build-second-range-M15-3f-11c681b2-2026-12-01;claim-mvp/docs/claim-device.md;result-8d823a23-2026-12-04
m16=complete;MVP-2.0-step-4;the-serialized-mapping-and-invalidation-protocol;under-emulation;plan-dd7eb991-2026-12-01;revision-6-f4b93ba0-2026-12-04;design-d7531c0b-2026-12-04;build-first-range-43a41906-2026-12-06;build-second-range-5416822e-2026-12-06;claim-mvp/docs/claim-mappings.md;result-767251e3-2026-12-07
m17=complete;MVP-2.0;Model-0.3-the-generalized-model;apart-from-the-seven-steps;an-abstract-model;no-claim-about-the-C;plan-9048d061-2026-12-01;page-829f5204-2026-12-03;build-24afdea4-2026-12-04;result-61102bdb-2026-12-05
m18=complete;MVP-2.0-step-5;restart-notifications-and-a-management-vocabulary;under-emulation;plan-bbafea38-2026-12-06;revision-7-688121de-and-design-0c445a97-2026-12-07;build-M18-3-09ff2432-2026-12-11;claim-mvp/docs/claim-restart.md;result-55edb503-2026-12-13
m19=complete;MVP-2.0;the-second-board's-platform-record;apart-from-the-seven-steps;one-K3-Pico-ITX;the-MVP-1.0-release's-images;plan-9eb466fe-2026-12-09;M19-2-the-tools-80c94205-2026-12-10;the-online-form-02bc0eed-2026-12-11;on-the-branch-mvp-1.0-k3-pico-itx;campaign-2026-12-11-13-runs-each-as-declared-31-resets;result-d3e774c5-2026-12-12
m20=MVP-2.0-step-6;the-first-non-Linux-VS-domain;under-emulation;a-bake-off-then-a-design;plan-1f80b32e-2026-12-10;design-cf202895-2026-12-11;two-workstreams-Hermit-and-the-purpose-built-runtime;two-results;seL4-with-Microkit-set-aside;rests-on-S3-F;LiteBox's-port-not-in-M20
m21=MVP-2.0-step-7;attestation-over-the-measurement-log;a-simulated-root-of-trust-the-lab-root;under-emulation;a-minor-release-under-S3-F;plan-04c263d3-2026-12-15;trial-in-scratch-2026-12-15;revision-8-1ad56514-and-design-25f453bb-accepted-2026-12-17;its-build-under-way;no-monitor-change;no-eFuse
m22=formalization;S3-C.2's-stage-2;stage-3-left-2026-12-22-at-the-plan's-stop-5;a-minor-release-under-S3-F;plan-c9042f84-accepted-2026-12-19;M22-2-delivered-2026-12-22;specifications-82de7cf5-and-design-d45966bf-accepted-2026-12-23;qualification-to-complete-in-M22-4a;no-route-selected;no-monitor-change;nothing-on-a-board
verifier_inputs=without-CN;plan-accepted-908c8a90-2026-12-24;revision-1-accepted-be1123f9-2026-12-24;revision-2-accepted-d4ba2623-2026-12-24;no-usable-selection;revision-3-accepted-cdd7fb4d-2026-12-25;its-assessment-ended-2026-12-26;revision-4-accepted-79c254f7-2026-12-30-declared-licences-local-use-MVP-2.0-M20-M21;verify-without-CN-accepted-32bfe459-2026-12-30;M22-qualification-on-hold
demonstration=plan-accepted-2026-12-17-5869c255;the-build-fixed-2027-01-20;names-no-venue
h57_h58_analyses=MVP-2.0;apart-from-the-seven-steps;accepted-2026-12-01-a7025418;no-finding-decided
next=the-board-plan's-changes-and-checks;the-cards;the-visit-to-the-K3-COM260;the-verifier's-two-records-derived-again-and-signed;MVP-2.0's-candidate-and-its-gates;the-full-review-of-mvp-2.0-rc1;the-demonstration's-preparation;M20-3-and-M21-3;the-Supervisor-Domains-workstream's-plan;M22's-tools-a-separate-decision
board_results=diagnostic-evidence-from-one-board;not-hardware-validation
kvm0=dropped-2026-10-08-records-retained
r8_h1_h4=dropped-2026-10-08-never-authorized
```

## Authoritative records

- Returning after time away: the root `README.md`, with its note on
  `main`; the [project orientation guide](project-orientation.md) and
  the dated [project snapshot](project-snapshot-mvp-1.0-rc2.md), both
  as they stood at the release's source commit
- Maintained definitions and disambiguations: [glossary](glossary.md)
- The MVP ladder, its milestones, and the board policy: the
  [MVP plan](mvp-plan.md), with its Plan revisions S3-A to S3-G
- The Supervisor Domains workstream, M12, no part of MVP 2.0: the
  [M12 plan](mvp-m12-plan.md), with its revisions and its steps' records
- MVP 2.0's plans and records: the [M11 plan](mvp-m11-plan.md), its
  [board addendum](mvp-m11-board-addendum.md), and its
  [evidence record](mvp-m11-evidence.md); the
  [M13 plan](mvp-m13-plan.md), its [record](k3-com260-devices.md), and
  its [result](mvp-m13-result.md); the [M14 plan](mvp-m14-plan.md)
  and its [result](mvp-m14-result.md); and the
  [M15 plan](mvp-m15-plan.md), [design](mvp-m15-design.md),
  [evidence record](mvp-m15-evidence.md), and
  [result](mvp-m15-result.md); the [M16 plan](mvp-m16-plan.md),
  [design](mvp-m16-design.md), and
  [evidence record](mvp-m16-evidence.md), with its claim,
  `mvp/docs/claim-mappings.md`; the
  [M17 plan](mvp-m17-plan.md), the page of
  [Model 0.3](architecture-model-0.3.md), and its
  [evidence record](architecture-model-0.3-evidence.md); and the
  [M18 plan](mvp-m18-plan.md), [design](mvp-m18-design.md), and
  [evidence record](mvp-m18-evidence.md), with its claim,
  `mvp/docs/claim-restart.md`; the
  [M19 plan](mvp-m19-plan.md) and the
  [board's page](k3-pico-itx-board.md); and the
  [M20 plan](mvp-m20-plan.md) and [design](mvp-m20-design.md)
- MVP 1.0's plans, records, and evidence: the MVP 1.0 rows of
  [milestone status](#milestone-status); its release record,
  `RELEASE.md`
- The security model: [security model v1](security-model-v1.md), with
  its Revisions 1 to 7
- The claims: `mvp/docs/claim.md`, `mvp/docs/claim-boundary.md`,
  `mvp/docs/claim-device.md`, `mvp/docs/claim-mappings.md`,
  `mvp/docs/claim-restart.md`, and the claim ledger beside them
- Longer-range sequencing and gates:
  [implementation plan](implementation-plan.md)
- Hardware feature inventory and dispositions:
  [RISC-V and K3 security hardware](riscv-security-hardware.md)
- The CHERI line: [the CHERI platform](cheri-platform.md) and
  [CHERI alignment](cheri-alignment.md)
- K3 bring-up plans and records: the B-series rows in
  [milestone status](#milestone-status). Each milestone's directory under
  `bringup/` holds its README, tools, and retained board records.
- Runtime R0-R7 scope:
  [bounded single-hart runtime plan](single-hart-runtime-plan.md)
- Pathfinder evidence and the selected authority baseline:
  [post-pathfinder comparison](pathfinder-comparison.md)
- Policy research inputs:
  [capability policy architecture](capability-policy-architecture.md),
  [supervisory security policy](supervisory-security-policy.md), and
  [isolation-engine policy research](isolation-engine-policy-research.md)
- Dropped workstreams, as history: [R8 plan](single-hart-runtime-r8-plan.md),
  [R8-H0 record](single-hart-runtime-r8-h0-review-summary.md),
  [KVM0 plan](k3-kvm0-plan.md), and
  [K0-S record](k3-kvm0-k0s-review-summary.md)
- Release, licence, and AI-assistance boundary:
  `LLM_POLICY_ALIGNMENT.md` and `mvp/docs/ai-assistance.md`
- The working sessions' handoff is not part of this repository
  ([note](HANDOFF.md)).

Markdown under `planning/` is authoritative. DOT is authoritative diagram
source. Generated HTML is a milestone and release artifact.
