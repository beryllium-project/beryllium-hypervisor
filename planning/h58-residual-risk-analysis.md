<!-- SPDX-License-Identifier: GPL-3.0-only -->
<!-- Copyright (C) 2026 James Morris <jmorris@namei.org> -->

# The residual risks (H58): an analysis for MVP 2.0

The [synthesis](he-to-be-synthesis.md) of the Helium pathfinder's
lessons has a row, H58, for the risks that the pathfinder left
standing: "optional CSRs and microarchitectural state, side channels
(its shared page is an intended channel), and the trusted toolchain,
emulator, firmware, and container engine". The row defers them, hands
them to "S2: threat model", and adds that on the K3 "the board
firmware joins the trusted list". The [MVP plan](mvp-plan.md) lists,
among the contents of MVP 2.0, "the H57 scaling and H58 residual-risk
analyses" (S3-C.2). This page is the second of the two; the first is
the [scaling analysis](h57-scaling-analysis.md).

For each risk it says what the project relies on today, on what
evidence, and which planned step owns what remains. It is written on
the responsible human's direction of 2026-12-01. It is an analysis.
It selects nothing, builds nothing, changes no accepted text, and
makes no claim.

## Status

**Proposed by the commit that adds this page**, on the public
development line, where each commit is prepared unsigned and the
responsible human signs it off and pushes it. If that commit is on the
public `main` with the responsible human's `Signed-off-by`, the
analysis is accepted as MVP 2.0's residual-risk analysis, as of the
tree that it reads, with the two readings of section 1. Accepting it
decides none of the findings of section 5: each is a proposal, and
each needs a decision of its own.

## 1. What this page is, and how to read it

- **The statement of each risk is the synthesis's** (above). The
  pathfinder's own page is not on this line, and was not used.
- **The tree that it reads** is the public line at commit
  `c1107fed1d1b50dddbb2f28491828c08af240171`, which ends M15's first
  range. Two plans were proposed on the same day as this page: M16's,
  for step (4), and M17's, for Model 0.3. They are not part of that
  tree, and no statement here rests on one.
- **A residual risk** is here something that the project's results
  rest on and do not show. The page asks three things of each: where
  an accepted text names it; what evidence bears on it, by its class;
  and whether a planned step owns it.
- **Evidence is named by its class**, in the claim ledger's words,
  and in the words of the security model's tables of the trusted
  computing base: "none", "assumed", "board observation". A
  diagnostic board run is a run on one K3 COM260 board, and is not a
  validation of hardware.
- **Of the board, this page says what the public records say**, and
  no more.
- **Reading 1.** As for the scaling analysis: this page is one of MVP
  2.0's listed contents, text only, and it is proposed directly, where
  the MVP plan's D19 has each rung "planned by its own later revision
  or plan".
- **Reading 2.** The analysis is dated, and later steps will change
  some of its answers (finding 9).

## 2. The risks, at a glance

| # | The risk | What the project relies on today | Does a planned step own what remains? |
| --- | --- | --- | --- |
| 1 | Optional CSRs, and processor state that the monitor does not save | One CSR boundary, read back when a hart is armed and checked at every resume; floating point and vector state off; a guest's counters limited to the time | No. Three pieces of state are set by nothing in the monitor (3.1) |
| 2 | Microarchitectural state: caches, translation caches, predictors | A fence at each installation of a G-stage root. Since M11, on a confined hart, the cache-block invalidate instruction is disabled below M-mode; its trap is not shown on the board. Nothing else: "Isolation is architectural only" | Translation caches: step (4). Caches and predictors: no |
| 3 | Side channels | Declared memory channels, analysed as flows. Every claim leaves the rest out, and no test looks for a channel | No. "side-channel research and stronger profiles" is unplaced in the ladder |
| 4 | The toolchain | Pinned tools; every image rebuilt byte for byte in a pinned container on the same host | Source-to-binary correspondence is the assurance release's, which is unplaced |
| 5 | The emulator | A pinned QEMU, for every emulated result of the MVP's claim. Since M11 more of the evidence rests on it alone | No |
| 6 | The firmware | For MVP 1.0, the board's resident firmware, unmeasured. Since M11, a firmware build of the project's own, with M-mode code of the project's | Step (7) attests the monitor's log under a simulated root of trust. Nothing measures the firmware |
| 7 | The container engine | A pinned podman on the host | No |

## 3. Each risk

### 3.1 Optional CSRs, and processor state that the monitor does not save

- **Today.** The monitor has one place that writes control registers
  after the accepted reset (`mvp/src/mvp-trap.S`). When it arms a
  hart, it writes a fixed set and reads each back; it checks them
  again at every resume. Counter gating is among them: since the
  bring-up series (B5), `hcounteren` lets a guest read the time and
  no other counter. Floating point and vector state are off, for the
  monitor and for its guests, which are built without either. The
  image checker refuses a floating-point or vector instruction in the
  monitor, and any access to the state-enable and interrupt-file
  registers outside `io-service`. The project's firmware keeps the
  SBI families that the monitor calls, and none for performance
  counters or debug triggers (`mvp/firmware/config`).
- **Evidence.** Semantic checker, for the image's rules. Host unit
  test, for the function that judges the controls. Emulation. On one
  board, diagnostic board run: the controls as read back, and M0's
  probes.
- **What nothing in the monitor sets or clears.**
  - *The state-enable register.* The [M15 design](mvp-m15-design.md)
    records that the accepted monitor "never writes `hstateen0`".
    Outside `io-service` its value is what the firmware left.
  - *The floating-point and vector registers.* Their contents are
    never cleared. A guest cannot reach them while the state is off.
    What an earlier boot stage left in them is not examined.
  - *The performance counters' and the debug triggers' own state.*
    The monitor writes none of it. The firmware's warm start
    initializes both on each hart that is started
    (`mvp/firmware/README.md`), and no text records the state that
    it leaves.
- **A row that has aged.** The security model's first table of the
  trusted computing base says, of the K3's hypervisor extension:
  "board observation; VMID tagging trusted, not tested (B7)", and
  that `htval` and `htinst` were never recorded. M0's probes on one
  board have recorded each since: VMID tagging and `htval` are in the
  ledger's C-18, and `htinst` in M0's platform record.
- **What remains.** No plan takes up guests with floating point or
  vector state before MVP 4.0's guest profile. The hardware roadmap
  lists "State-enable and counter gating" among inputs that MVP 1.0
  might have taken. Counter gating was taken, as above. State-enable
  was not: the monitor never writes that register.

### 3.2 Microarchitectural state

- **Today.** The claim says: "Isolation is architectural only". Each
  hart fences its translations when it installs its G-stage root, and
  since M11 the firmware makes the cache-block invalidate instruction
  illegal below M-mode on a confined hart, because that instruction
  "may discard stores that a cache still holds" (the
  [M11 plan](mvp-m11-plan.md), F22).
- **Evidence.** The ledger's U-11: the hardware's fences, caches, and
  timing are exercised only as they behave. The emulator "has no
  cache" (the boundary's limit), so emulation shows the cache-block
  control by its value and by the instruction's trap, never by an
  effect on memory; and the boundary's limit says that the trap is
  not shown on the board. On one board, M0's probes showed a
  translation that stayed cached under a shared VMID when no fence
  was made.
- **What remains.**
  - *Translation caches.* The order in which translations are
    invalidated when a mapping changes is step (4)'s. What the
    emulator can show of it is limited: in M0's probes it showed the
    new mapping where the board kept the cached one (3.5).
  - *Caches and devices.* Revision 5 states what a cache that is not
    coherent with a device would take (I34 (c), I35 (d)). The limit
    that the M15 design fixes for M15's result (its 4.17) says that
    the emulated machine cannot show it.
  - *Predictors, and the mitigations at a transition.* The
    implementation plan says that cache, predictor, timing, and other
    channels through shared resources "must be listed in the threat
    model rather than silently ignored", and that the mitigations
    which the architecture recommends at a transition "should be
    applied where they do not undermine minimality or portability".
    The security model allows such leakage in general words (3.3),
    and names no predictor; the page of Model 0.1 lists predictor
    channels among what that model excludes. No text takes up those
    mitigations.

### 3.3 Side channels

- **Today.** The threat model allows them: "Architectural timing
  differences and documented microarchitectural leakage remain
  possible." A page that is shared on purpose is a declared channel,
  and the policy's flow analysis (A6) covers the flows of the
  `memory` class. Every claim leaves the rest out. The boundary's
  limit: "Nothing here protects against cache or timing channels
  between harts", and its ledger adds that no test looks for one.
- **What changed since the pathfinder.** The pathfinder, and the
  bring-up series, ran one hart. MVP 1.0 runs two VS domains at once,
  each on a hart of its own, beside a control hart. Channels between
  harts through shared caches and through time exist now; Revision 4
  names them, and defers them.
- **Paths that exist by design, and are not analysed as channels.**
  - *The control hart as a hub.* It drains both VS domains' rings in
    turn and prints through one console, so one VS domain's output
    can delay the other's. The MVP plan says that the control hart
    "stays a hub". Plan revision M1-B measured one case on the board,
    about 0.66 s of queued guest output ahead of the failure records,
    and changed the protocol for it (the [M1 plan](mvp-m1-plan.md)).
    No text analyses the hub as a channel, and the README records
    that the time from a record's posting to its draining is not
    measured.
  - *The answer to a management request.* A VS domain that is granted
    `pause` or `terminate` of another learns from the answer something
    of the other's state: a request for a VS domain that is not
    running is answered differently. The grant is declared; the flow
    analysis reads the `memory` class alone.
  - *The typing of console input.* Revision 2 leaves "any timing
    channel through the operator's typing cadence or the control
    hart's poll" outside the model.
- **Evidence.** For the declared channels: proof about the abstract
  model and differential agreement, for A6. For every other path: not
  run. No measurement of leakage, or of a covert channel's rate,
  exists.
- **What remains.** No step owns it. The implementation plan asks for
  representative measurement, and keeps research into covert channels
  as an optional track; neither has a milestone.

### 3.4 The toolchain

- **Today.** A tool lock pins 33 roles on the development host: the
  compilers and linkers of two toolchains, for the target and for the
  host; the emulator; and the rest. A pinned container rebuilds every
  image, and each is byte for byte the host's. The guest's build is
  repeated and compared. The host tests give the same output under
  both compilers. The proofs' tools have an image of their own, with
  each prover and solver pair qualified first; one pair was found
  unsound there, and is not used.
- **Evidence.** Deterministic report, for the lock and for the
  rebuilds. Semantic checker, for the memory ordering of 55 compiled
  symbols under the litmus tests, at the commit that the litmus
  record names, "and for nothing else". At the tree that this page
  reads, that record is stale for one symbol, by design (open item
  153 of `mvp/README.md`). For what the compilers preserve: "assumed,
  the locked compilers and the executor, no binary correspondence"
  ([M8's evidence](mvp-m8-evidence.md)).
- **What the rebuild does not show.** It runs on the same host's
  kernel and container engine. The root README says: "A way to
  reproduce the QEMU evidence on other hosts is future work."
- **What remains.** Open source-to-binary correspondence is a
  condition of the assurance release, the implementation plan's
  milestone 9, which the ladder lists as unplaced. MVP 2.0's
  "formalize" stops before it.

### 3.5 The emulator

- **Today.** One pinned QEMU runs every emulated result of the MVP's
  claim. In MVP 1.0 each scenario also ran on one board. Since M11
  that is no longer so: seven of the boundary's ten claim rows rest
  on emulated runs, with none on the board, and so does all of M15.
  The limit that the M15 design fixes for M15's result says that the
  emulator's IOMMU model "is trusted, and its correctness is not
  shown".
- **Where it is known to differ from the board**, by the records: it
  has no cache; after a switch with no fence under a shared VMID it
  showed the new mapping, where the board showed a translation that
  had stayed cached (M0's probes); its machine has eight harts where
  the board has sixteen, and smaller interrupt controllers. M15's
  design lists the emulator's own defects that it met, and relies on
  none.
- **A path that the emulated runs do not exercise.** Under the
  emulator no misaligned access traps, so M-mode's emulation of one
  is exercised only by the firmware's own test. On the board, by the
  [M11 board addendum](mvp-m11-board-addendum.md), "these cores make
  misaligned accesses themselves", by Linux's measurement, and
  "whether every form avoids the trap is not established".
- **What the model does not express**, in Revision 5's words: "an
  emulator's own paths into memory, its loader and its monitor among
  them, which are the host's".
- **Evidence.** For the emulator itself: none. No table of the
  trusted computing base has a row for it as the platform beneath the
  emulated results; the ledger names it in its non-claims ("QEMU's
  harts, IPIs, memory ordering, translation caching, console, and
  timing are not K3's"). Its IOMMU model is the one part that a table
  reaches (section 4).
- **A second emulator.** The CHERI variant runs on another QEMU,
  outside the tool lock; the CHERI platform page says that none of
  what it shows "is evidence for the MVP's claim".
- **What remains.** No plan qualifies the emulator, or runs the
  emulated evidence on a second host. A device path on the board
  needs a plan of its own.

### 3.6 The firmware

- **MVP 1.0.** The monitor boots under the board's resident firmware
  and U-Boot. The claim identifies that firmware by its SBI identity
  and version, and says: "SPL, OpenSBI, and U-Boot are unmeasured."
  The probe of the board's lifecycle and debug state was "Not
  performed as of 2026-11-05".
- **Since M11.** The boundary rests on a firmware build of the
  project's own: a pinned upstream commit with a short series of
  additions. The guide: "The series is the project's M-mode code and
  is in the running trusted base of every profile." A profile is a
  physical access profile, which is what confines a hart. Revision 4
  says of a defective or hostile M-mode firmware that it "is not
  defended". Under Smepmp the firmware keeps a setting by which "no
  rule is fixed against M-mode" (the M11 plan, F14).
- **Evidence for the series.** Host unit test and emulation: its own
  tests, and the boundary's emulated rows. Diagnostic board run: two
  sittings on one board. One defect was found under load, and fixed.
  Each patch names the AI tool that assisted in writing it. Revision
  4's row for this firmware reads "none for this role"; it was
  written before the series existed.
- **The boot chain on the board.** Revision 4: "assumed. No stage of
  it is measured". The MVP plan's record of the board (S3-E.1) says:
  - that the SPL "checks no CRC, hash, or signature" of what it
    loads, and that what the boot ROM checks is not established;
  - that the vendor's own boot writes as well as reads: the NOR
    flash's status register at every probe, and a memory-training
    record after every full training of the memory; three bits of a
    register of the power-management chip at every boot; and the
    identity EEPROM, when what it holds is not valid;
  - and that the SPL starts two real-time cores at every boot, through
    which the resident firmware's system reset goes.

  The boundary's limit: "The vendor's boot chain and its two
  real-time cores with their image are outside the boundary and
  trusted".
- **What remains.** Step (7) attests the monitor's log under a
  simulated root of trust, which by the MVP plan is no root of trust
  in hardware. No plan measures the firmware, or establishes what the
  boot ROM checks. A hardware root of trust is unplaced in the ladder.

### 3.7 The container engine

- **Today.** podman is pinned on the host, as a role of the tool
  lock. Three gates run in containers. `evaluate` runs with no
  network and with the tree read-only. `verify` runs with no network
  and with a tree that it may write. The model's evaluator mounts the
  tree for writing and installs its packages by name.
- **Evidence.** Deterministic report, for the lock's check of the
  binary. The ledger's non-claim: "The evaluator runs on the host's
  kernel and podman", and "is not a second machine or toolchain".
- **Against the synthesis.** Its row H31 ("The evaluator is an attack
  surface") asks for six things: "read-only source, hidden build
  trees, a pinned image ID, no network, an ordinary checkout, and
  `GIT_OPTIONAL_LOCKS=0`". `evaluate` runs with the tree read-only,
  with hidden build trees, from a pinned image, and with no network.
  `verify` and the model's evaluator each mount the tree for writing.
- **What remains.** No plan. The container engine is a row of no
  table of the trusted computing base.

## 4. What is trusted, and on what evidence

The last column names a class of evidence where one applies, and says
so in words where none does.

| Trusted | Where an accepted text names it | Evidence |
| --- | --- | --- |
| The hardware and its microcode | The security model's first table: "assumed" | None, but diagnostic board runs of particular facts on one board |
| The hypervisor extension, Sv39x4, Sstc, and VMID tagging on the K3 | The same table | Diagnostic board run (M0's probes). Emulation shows the emulator's model of them, and not the K3's |
| PMP as the board implements it | Revision 4's table | Diagnostic board run (M11's sittings), with plain PMP. Emulation shows the emulator's PMP |
| The resident firmware, for MVP 1.0 | The first table; the claim | Board observation, in that table's words; diagnostic board run. It is unmeasured |
| The project's M-mode series | Revision 4's table; the boundary's limit; the guide | Host unit test; emulation; diagnostic board run |
| The monitor's boot code on each hart, before its activation | Revision 4's table | Semantic checker; host unit test; emulation |
| The partition descriptor's generator, and its offline check | Revision 4's table | Host unit test; semantic checker |
| The boot chain on the board | Revisions 3 and 4; the boundary's limit | None: "assumed" |
| The board's two real-time cores, with their image | Revision 4; the boundary's limit | None: "nothing in M11 confines those cores" |
| The thirteen harts that the monitor does not use | Revision 4, for the eight without the hypervisor extension; the boundary's limit | Diagnostic board run and emulation: with the boundary on, the firmware's banner shows them parked. "Nothing shows their state" |
| The enforcing element of `io-service`'s device path under emulation, which is the emulator's IOMMU model | Revision 5's table, in its first row, as the M15 design's limit reads it | None for its correctness. M15's emulated runs exercise it |
| Revision 5's other new rows on which `io-service` rests | Revision 5's table; the M15 design's limit | For M15: emulation alone |
| The compilers and the linkers | The first table; the implementation plan | Deterministic report; host unit test; semantic checker, for 55 symbols at the litmus record's commit. No binary correspondence |
| The emulator, as the platform beneath every emulated result | No table. The ledger's non-claims | None |
| The container engine | No table. The ledger's non-claims | Deterministic report, for the lock's check of its binary |
| The proofs' tools | No table. The ledger's U-01 names the proof assistant, among R7's cut points only | Adversarial test, for the verifier's arms and solvers: their qualification, pair by pair. The proof assistant of stage 1 has no such evidence |
| The operator, and the tool that types for him | Revision 2, as trusted inputs, and not as rows of its table | Diagnostic board run; emulation, for the scripted sessions |
| The reset dongle and its firmware; the board's tools | The MVP plan (S3-C.5), whose default for step (7) has the dongle hold the registers | None for the dongle's firmware, which is outside the tool lock. Its client is pinned by SHA-256 |

## 5. What the analysis finds

Each is a proposal for a later decision. None is made here.

1. **No step of the ladder owns what the security model left
   deferred.** The synthesis's "Defer" means that "a named later step
   decides, at a stated trigger", and its row hands H58 to S2's
   threat model. The security model took parts of H58 into its threat
   model and its tables, without naming it. Side channels, the
   processor state of 3.1, the emulator, and the container engine
   have no planned step.
2. **At least four rows of the security model's first table have
   aged.**
   - The K3's row (3.1).
   - The toolchains' row, "pinned for R3-R7, unpinned for the
     B-series": the MVP has had a lock of its own since M0.
   - The loader's row, "Fedora `kexec_load` or U-Boot `booti`,
     RAM-only". The MVP no longer uses kexec. Since its second
     release candidate it boots from system reset, with U-Boot's
     saved environment changed within a recorded session, so
     "RAM-only" no longer describes the path. U-Boot's `booti` is
     still what enters the image.
   - The row "The sealed manifest's protection inside HS". Revision
     4 reads its open obligation, for an image with the boundary, as
     I22 (d) for a confined hart, and says that its evidence class
     stays at none "until M11's result is accepted". That result is
     accepted, and no text has restated the row. What the boundary's
     ledger holds for a profile's contents is in its rows M11-C04
     and M11-C06; whether that meets the row is for a restatement to
     say.

   An additive revision could restate them, as Revision 4 read rows
   without editing them.
3. **The evidence's own trusted base has gaps.** The container engine
   and the proofs' tools fit Revision 3's definition of the trusted
   base of the offline evidence, tools "which execute nothing in HS",
   and its table could gain them. The emulators, the pinned one and
   the CHERI variant's, are the platform beneath the emulated results,
   as the hardware's row is beneath the board's; no table has a row
   for them. The emulator's IOMMU model is reached by Revision 5's
   first row, as the M15 design's limit reads it.
4. **Three pieces of processor state have no keeper** (3.1): the
   state-enable register outside `io-service`; the contents of the
   floating-point and vector registers; and the performance counters'
   and the debug triggers' own state, which the firmware's warm start
   initializes. A plan could say, for each, who sets it and to what,
   or that it is left to the firmware and named so.
5. **Three paths that exist by design are not analysed as channels**
   (3.3): the control hart as a hub; the answer to a management
   request; and the typing of console input, which Revision 2 leaves
   outside the model by name. The first two could be stated in the
   security model as allowed effects, or analysed. Channels between
   harts through caches and time are another matter: Revision 4 names
   them, and defers them.
6. **The M-mode series' row is out of date** (3.6). The series is in
   the running trusted base of every physical access profile, an AI
   tool assisted in writing it, and its evidence is tests and runs.
   Its row could say so.
7. **Texts that disagree**, for errata:
   - The guide says that identical images show that "the build
     depended on nothing of the host's beyond those", and the
     README's non-claims say the like; the ledger's C-23 says that
     the identity "does not show that the builds depend on nothing of
     the host's beyond the locked closure and the read-only inputs".
   - Binary correspondence is at milestone 8 in two lines, and at
     milestone 9 where the assurance release is described (the
     scaling analysis, finding 7).
   - The roadmap page still lists the proofs' tools' package closure
     as a risk that open item 133 of `mvp/README.md` records as
     closed.
8. **The account that a design review asked for.** A design review of
   Plan revision S3-C said that this analysis "needs a 1.0 delta for
   the new console, proof, measurement, firmware, and evidence
   boundaries", among four obligations that it wanted resolved in
   MVP 1.0. The reconciliation of that review did not take it up, so
   it comes here, after the release. Section 3 holds it: the
   console's typing (3.3), the proofs' tools (3.4), the unmeasured
   chain under the log (3.6), the firmware (3.6), and the evidence's
   own base (3.5, 3.7).
9. **This page will age.** Step (4) bears on 3.2, the board's device
   path on 3.5 and 3.6, and step (7) on 3.6. A later plan could carry
   a short revision of it; this page names none.

## 6. What this page does not do

- It changes no accepted text. A finding that the threat model or a
  table of the trusted computing base should change is a proposal for
  an additive revision of the security model, at its own commit.
- It makes no claim, and adds no evidence. Each statement of evidence
  here is an accepted record's, named by its class.
- It measures nothing, and it says of no channel how much it could
  carry.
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
h58_analysis=accepted-if-its-proposing-commit-is-on-the-public-main-with-the-responsible-human's-sign-off;otherwise-proposed
h58_analysis_scope=the-synthesis's-row-H58;seven-risks-in-three-groups;MVP-2.0's-listed-content
h58_analysis_tree=c1107fed1d1b50dddbb2f28491828c08af240171;the-public-line-at-the-end-of-M15's-first-range
h58_analysis_findings=9;each-a-proposal;none-decided-here
h58_analysis_changes=no-accepted-text;no-claim;no-code
```
