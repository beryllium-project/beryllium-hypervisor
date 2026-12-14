<!-- SPDX-License-Identifier: GPL-3.0-only -->
<!-- Copyright (C) 2026 James Morris <jmorris@namei.org> -->

# MVP 2.0 milestone M21 plan: a signed report of the launch, from a simulated root

This plan bounds milestone M21. It is step (7) of MVP 2.0's line in
the [MVP plan](mvp-plan.md) (S3-C.2): "(7) attestation over M9's log
with a simulated root of trust (D20), after M9's event semantics, the
verifier's trust boundary, key custody, freshness, and replay rules are
fixed", with "sealed storage and anti-rollback as features of the
simulated root (an eFuse-backed counter is stop (a))".

Plan revision S3-F, accepted on 2026-12-10 (`fee63d03`), makes this
step a minor release of MVP 2.0's line, and authorizes this plan
(S3-F.3, its row for step (7)), which "chooses the simulated root:
S3-C.5's default (the reset dongle holding the registers, fed by a
passive console tap) or another".

This plan chooses another: a program on the workstation, which takes a
verifier's nonce, launches the enrolled emulated boot itself, appraises
the monitor's launch log and the run as the accepted checker does,
replays the log into registers of its own, and signs a report of that
launch, which a verifier appraises against the build's references. It
changes no monitor source, no firmware, and no target image. It runs
under emulation alone; it sends no command to a board or to the reset
dongle, writes no eFuse, and sends nothing to anyone.

The working name M21 is S3-F's; this plan proposes it, and the
responsible human's sign-off fixes it. "M21" is also a row's label in
the hostile-monitor tables of M11, which name no milestone.

## Status

**Proposed by the commit that adds this page**, on the public
development line, where each commit is prepared unsigned and the
responsible human signs it off and pushes it. If that commit is on the
public `main` with the responsible human's `Signed-off-by`, this plan
is accepted as written, with Q1 to Q11 at their defaults, with the
decisions that section 13 makes by name, and with its readings. Any
other answer needs a revised commit before the sign-off. The signed
commit differs from the one reviewed only by that line and its
committer date; if it must be rebased first, the internal record says
so. The project's internal records keep both commit IDs and the
instruction.

The commit that adds this page follows M18's result, which the
responsible human accepted on 2026-12-13 (`55edb503`). It changes the
text of no accepted document, and no file under `model/` or `mvp/`.

## 1. What M21 is

- **A signed report of one launch, made outside the monitor.** Since M9
  the monitor records each launch in a log with four registers, and an
  offline checker compares it with the build. The claim says what that
  log lacks: "The log is a local identity, not attestation: it has no
  key, nonce, freshness, or root of trust, so code able to alter the
  monitor can fabricate its records" (`mvp/docs/claim.md`). M21 adds a
  key, a verifier's nonce, freshness, a counter, and a simulated root
  that holds them, all outside the monitor.
- **The simulated root, as S3-C.5 scoped it:**

  > No lab option is a root of trust for measurement; 2.0's "simulated"
  > root is scoped to storage and reporting (a key, a monotonic counter,
  > registers) and claims the protocol, freshness, and the verifier's
  > decisions, never hardware trust or resistance to physical access.

- **A program on the workstation (Q1).** The **lab root** holds a key,
  a launch-attempt counter, an enrolment, and sealed blobs, in a store
  of its own. For one report it takes a verifier's challenge, which
  names an enrolled build and carries a nonce; it reserves the next
  count, durably, and only then launches that build itself under
  emulation, from the artifacts enrolled for it, and reads the console
  from the first byte. When the run has ended as its kind of run
  declares, it signs only if the accepted capture checker passes the
  whole capture against the enrolled references, and the four
  registers that it replays itself from the log equal the log's
  barrier line. Its report binds the nonce, the count, what it
  launched, the log page that it rebuilt, its registers, and the
  capture that it appraised. The **verifier**, a second program, holds
  the root's key by an enrolment of its own, keeps one challenge
  outstanding at a time, and accepts a report only if every step of
  its appraisal passes, among them the log against the build's
  per-image reference manifest, by the checker's own comparison.
- **What M21 shows:** in the tested runs under emulation, the protocol:
  at most one signed report of each launch, bound to a fresh nonce
  taken before the launch, to a count that the root never lowers, and
  to the enrolled build that it launched; the verifier's decisions,
  each tested report that is late, replayed, altered, signed by another
  key, of another launch or build, or of a retired build refused; and a
  test blob released only after the root's own appraisal of the launch
  passed. With Q5, a read of the monitor's text and read-only data from
  the stopped emulated machine, equal to the build's at that moment.
- **What it does not show:** any property of a board; hardware trust,
  resistance to physical access, or independence from the workstation,
  which runs the emulator, the root, and the verifier; that the
  monitor's log is true, since code able to alter the monitor can still
  fabricate its records; and anything of the mappings in force, or of a
  VS domain's runs after a restart, which stay non-claims (S3-F.3).
- **What it does not change:** the monitor, the firmware, every target
  image, the log and its profile (version 1), and every earlier claim,
  the measurement's rows C-51 to C-53 among them. One input that the
  proofs' records bind changes, the tool lock (Q4, section 9).

## 2. Inputs

- The MVP plan: S3-C.2 (the ladder), S3-C.5 (M9, and "Toward
  attestation"), S3-D's stops, S3-E (the board policy), and S3-F (the
  minor releases, S3-F.3's row for step (7), S3-F.4's release process,
  and stops (r) to (t)).
- Security model v1: Revision 3 (the measurement log, I19 and I20), and
  Revision 7's I53 ("The log stands").
- M9's result: `mvp/docs/log-profile.md` (version 1); `measure_log()`
  in `mvp/src/mvp-runtime.c`, and `mvp/src/mvp-log.c`; the checker's
  log module, `mvp/tests/log_module.py`; the reference generator,
  `mvp/tools/gen-reference.py`; the crosswalk,
  [`planning/mvp-m9-crosswalk.md`](mvp-m9-crosswalk.md).
- The harness: `mvp/tests/run-qemu.sh`, and its oracle,
  `mvp/tests/qemu_oracle.py`.
- Standards, read at their published versions: RFC 9334 (the RATS
  architecture); RFC 9711 (the Entity Attestation Token, EAT); RFC 9052
  and RFC 9053 (COSE); RFC 9864 (fully specified algorithms); RFC 9683
  (remote integrity verification of network devices); RFC 10013
  (measured components); the drafts `draft-ietf-rats-epoch-markers-09`
  and `draft-ietf-rats-reference-interaction-models-20`; the TCG's TPM
  2.0 Library, Part 1, version 185; its Canonical Event Log 1.1; and its
  DICE Attestation Architecture 1.2.
- The reset dongle, read for the candidates alone (section 3.3): its
  documented firmware, protocol version 1.1.1, in `k3-tools`, a public
  repository of the responsible human's, at `e424b25f`; its wiring, in
  `k3-com260-info`, at `6b58ec0b`.
- Three read-only readers' notes, made in scratch for this plan, which
  it does not cite.

## 3. What is known at the start

### 3.1 What the monitor records, and what it does not give

1. **The log.** In a launch with Linux guests, hart 0 writes, once in
   each boot and before any VS-domain hart starts, a 4 KiB page (a
   128-byte header, and at most 41 records of 96 bytes, the close
   included) and four SHA-256 registers. It gates each VS domain's
   start on that VS domain's launch register, and prints the page and
   the registers as `BE_MVP:19 LOG` lines and a `BE_MVP:20 REGISTERS
   at=barrier` line before `BE_MVP:07`; a `BE_MVP:20 REGISTERS
   at=terminal` line comes before the run's terminal line
   (`mvp/docs/log-profile.md`, sections 2 and 4; `measure_log()` in
   `mvp/src/mvp-runtime.c`). Not every image gives all of it: a
   `pre-measurement` run prints no `:19` and no `:20` line, a probe has
   no launch record and no launch gate, and the `ring-full` fallback
   has no terminal `:20` line (log-profile.md, 3.1 and 3.2, which name
   five run classes: `complete`, `pre-measurement`, `gate-fail`,
   `self-report-flip`, and `post-launch-failure`).
2. **The registers.** `r0` is stream 0, the monitor's own text and
   read-only data as loaded, a self-report; `r1` the configuration (the
   core identity and the console grants); `r2` and `r3` each VS
   domain's launch (its kernel Image and device tree as placed, and in
   `anchor` VS domain 1's secret page). Each is an extend over its
   stream's measured records' digests, from zero; informational records
   and the close extend nothing (log-profile.md, 2.6 and 2.7).
3. **The checker.** It rebuilds the canonical page from the lines,
   replays the registers, which it labels `unprotected`, recomputes each
   digest from the build's inputs, and compares every field with the
   image's post-link reference manifest (log-profile.md, 4.6 and 4.7;
   `mvp/tests/log_module.py`; `mvp/tools/gen-reference.py`). Its
   acceptance rule takes lines from hart 0's unprefixed stream alone,
   and refuses more than one block, a `:20` line out of its place, and
   more than one of either `:20` line (4.6). An R2 record whose digest
   differs from the reference's is the finding `self-report differs`:
   it gates no launch, and the checker counts it as a finding, which
   only the `self-report-flip` image, declaring exactly that one,
   passes with (4.7; `mvp/tests/log_module.py`).
4. **Launch events only.** The page is zero at each boot and has no
   timing field (log-profile.md, 2.1); "a restart, a resume, and a
   notification add no record to the log and extend no register"
   (Revision 7, I53).
5. **What the log does not give.** Besides the claim's sentence
   (section 1), Revision 3 of security model v1:

   > What the registers bind is stated exactly: each stream's register
   > commits to the ordered sequence of the measured records'
   > **digest values** under the hash assumption, and to nothing else

   and "Quoting the four registers therefore does not authenticate the
   log; the plan's D-9 says so, and no later milestone may assume
   otherwise without a key and a root of trust (2.0's attestation
   line)".
6. **The log does not name what was launched.** The release
   candidate's reference manifests for `shim-rule` and
   `two-guests-off` expect the same log, header, records, and
   registers, and the same monitor ELF, and differ in their boot
   images (the record `mvp/results/20261213-m18-candidate/`). It is
   the harness that checks the firmware against its pin before a
   suite, and records with each attempt the digests of the ELF that
   the emulator booted and of the firmware's device tree, apart from
   the log (`mvp/tests/run-qemu.sh`). Nor do the registers tell
   appraisals apart: `anchor` and `self-report-flip` expect the same
   four registers, and differ in the self-report alone.
7. **No path in before the measurement.** Nothing today carries a
   challenge from the workstation to the monitor before its log is
   closed. Hart 0 reads console input after the barrier, for VS
   domains (`poll_input()`), and M7's run nonce is typed into a VS
   domain's shell and binds that session's transcript, after the log
   ([M7 plan](mvp-m7-plan.md)). Each route of a nonce into the monitor
   meets an accepted rule: a typed challenge to hart 0 (S3-A.1 item 8,
   and a monitor change, S3-C's stop (e)); an SBI call (M8's leaf A,
   `be_mvp_denial_decide` with its helpers, is in `mvp-sbi.c`, whose
   translation unit the target digests pin, and stage 1 cites the
   dispatch); a channel page (a monitor change, and the log is closed
   before any VS domain runs); a link from the monitor to the root (a
   device, the MVP plan's stop condition 3).
8. **Freshness of the launch.** The log is written once, before any VS
   domain runs, so a nonce given after it binds only the report's time,
   unless the root itself starts the machine after it takes the nonce.
   RFC 9334 (10.4) puts this on the signer: "it is the signer's
   responsibility to ensure that the values are still fresh when they
   are signed".
9. **The oracle.** Under emulation, after the machine stops, the
   harness's oracle reads named words through the emulator's private
   QMP channel, and since M18-3b saves longer ranges by QMP's
   `pmemsave` (`mvp/tests/qemu_oracle.py`). It reads after the stop
   alone; it is the emulator's view, and is trusted with the
   workstation. Each reference manifest lists stream 0's ranges, each
   with its base, its length, and the build's digest (its `ranges`).
10. **What a monitor change would cost.** Every file under `mvp/src` is
    an input of the litmus record; `mvp-sbi.c` and the headers that it
    includes are M8's target-digest files; stage 1 cites the log's
    symbols and `measure_log`; the claim ledger pins `mvp-runtime.c` in
    seven rows.
11. **The tool lock.** Its closure holds `openssl-libs`, `openssh`, and
    `openssh-clients`, but not the `openssl` command, and no Python
    package with a signature algorithm (`mvp/tools/lock/closure.txt`).
    OpenSSH signs in a format of its own, not COSE: no tool of the lock
    signs with ECDSA on P-256 into a COSE structure. `mvp/tools/lock`
    is an input of the litmus record (`mvp/verify/tools/litmus.py`'s
    `INPUTS`), and the ledger pins the lock in C-20, M11-C01, and
    M15-C01.

### 3.2 What the standards ask, for each of S3-C.2's conditions

| Condition | What the standards ask | M21's rule |
| --- | --- | --- |
| Event semantics | Extend is a hash of the old value and the new digest (TPM Part 1, 8.4.8 and 14.2); a log may be kept where it is not protected, and is authenticated by a signed report over registers that replay it (CEL; RFC 9683, step 5); a replay checks the extended values, not every field of each event (CEL) | M9's, unchanged: log profile version 1, its streams, its extend over digest values, and its close (section 3.1). The root replays by that rule, and its report binds the canonical page's digest beside the registers, so that the log's other fields are bound as reported |
| The verifier's trust boundary | The RATS roles (RFC 9334, 4.1). Direct trust: the verifier holds the attester's key "by conducting a security analysis of the specific device" (7.4). The appraisal's order: the signature, the nonce, the log against the reported registers, then each record against reference values (RFC 9683, step 5) | Section 5.4: the verifier holds the lab root's key by direct trust, through an enrolment recorded with the check that set it up, and appraises in that order, the launched build against its enrolment among the steps |
| Key custody | The signing key's confidentiality; the public key's chain of custody from where the key is made (RFC 9334, 12.1); the key identified to the verifier (RFC 9711, 6.4) | The key is made once by the root in its private store on the workstation; its identifier is the SHA-256 of its public key's encoding, which the design fixes; a public key carried with evidence is data, never a trust anchor |
| Freshness | A verifier's unpredictable nonce (RFC 9334, 10.2), with at least 64 bits of entropy (RFC 9711, 4.1); a new one for each request (RFC 9711, 6.4, its Table 2: "A new single unique nonce MUST be used"); evidence is stale when the time since the nonce passes the appraisal policy's threshold (RFC 9683, step 5); a boot-time value's freshness is the signer's (RFC 9334, 10.4) | A 32-byte nonce from the verifier's random source, given with the challenge before the launch; one challenge outstanding for each root; a report past the verifier's own time limit since the challenge, by its own clock, refused; one challenge, at most one launch, and at most one report |
| Replay | Messages protected against replay (RFC 9334, 12.2); a nonce that does not match "may be a replay" (RFC 9683, step 5) | The verifier refuses a report without its outstanding nonce, and one whose count is not above the last that it accepted under the same enrolled key; a nonce is consumed when its challenge ends, and is never used again |
| Sealed storage | Data sealed to register values, released only under a policy on them, and brittle across a change of the measured software (TPM Part 1, its Sealed Data Object) | Section 5.5 (Q6): a blob is released only after the root's own appraisal of the launch has passed, against the blob's policy |
| Anti-rollback | A counter that never emits a value at or below one already emitted within its context, "including after a crash or restart"; persisted, or resumed with a margin; else a new counter context, such as a new key; never wrapped (epoch markers, 4.1.6.1) | Section 5.5 (Q7): the launch-attempt count, and a version floor for each enrolled scenario |

What a lab root may not claim: to be a root of trust for measurement,
which RFC 9683 (appendix A.2) keeps apart from the roots for storage
and for reporting, as S3-C.5 does; or hardware or ROM behind it, or
resistance to physical access (RFC 9334, 7.4 and 12.1). A debug
facility that can alter the measured software may be reported by
RFC 9711's `dbgstat` claim (4.2.9), whose absence means "not
reported"; M21's report gives it (section 5.3).

### 3.3 The candidates for the simulated root

| Candidate | What it needs | What it would show | This plan |
| --- | --- | --- | --- |
| S3-C.5's default: the reset dongle holding the registers, fed by a passive console tap, with JTAG for text checks | A wire from the board's console transmit pin to a free input of the dongle's chip, and an electrical check: the documented setup has no such tap, and keeps the board's console on a separate USB-to-serial adapter. Firmware that receives the console, parses the log, holds registers, a key, and a counter, and signs: the documented firmware (protocol version 1.1.1) answers `ping`, `status`, `reset`, `recovery`, and `power`, and its build's core and library versions are not pinned. New dongle commands, which S3-E.3's item 13 forbids ("any dongle command other than the client's `ping` handshake, `status`, `reset`, and item 10's `recovery`"). The Pico-ITX has no dongle. JTAG "needing open debug (an isolation bypass the hardware roadmap names)" (S3-C.5). This plan establishes no security property of the dongle, its chip, its firmware, or its wiring as they are, and M21 provisions no protection on it and changes none of its firmware | The protocol on one board; with JTAG, a read of the monitor's text by a reader independent of it | Not in M21; named for a later plan (Q1) |
| JTAG alone, through the Debug Module | Open debug; the board's debug state "not determined" (`mvp/docs/claim.md`) | A read of memory; not a report | Not chosen |
| The carrier's management chip | "characterized nowhere in the tree" (S3-C.5) | Unknown | Not chosen |
| An emulated TPM on the workstation | A driver in the monitor or the firmware to extend it (a monitor change), or a host program to replay the log into it, which is the lab root with a larger dependency | A TPM's commands under emulation, with no board form | Not chosen |
| A report signed in M-mode | An addition to the firmware under the M11 plan's D-2, a key in the firmware's memory, and stop (m)'s rules | A signer below the monitor, which still reads the monitor's digests | Not chosen |
| **A program on the workstation (the lab root)** | The launch made by the root itself, and the console read from its first byte; a key, a counter, and an enrolment in a store of its own; the accepted capture checker and the log profile's rule, which the checker already implements; a signature by a mature implementation (Q4) | The protocol under emulation; with Q5, a read of the monitor's text from the stopped machine at the run's end | **Chosen (Q1)** |

## 4. Requirements

- **M21-R1, no monitor change.** No file under `mvp/src`,
  `mvp/firmware`, `mvp/guest`, `mvp/scenarios`, `model/`, or `bringup/`
  changes, and nothing enters the monitor (section 3.1, item 7). Every
  target image (the boot images, the monitors, the guests, and the
  firmware) stays byte for byte, and stage 1's readings and the log
  profile's version stay as accepted. The tool lock's one change (Q4)
  is the only change to an input that the proofs' records bind
  (section 9).
- **M21-R2, one challenge, one launch.** The verifier's challenge names
  an enrolled build and carries a 32-byte nonce from its random source.
  The root takes it, reserves the next launch-attempt count and makes
  it durable, and only then launches that build itself, under
  emulation, from the artifacts enrolled for it, reading the console
  from the launch's first byte. A challenge drives at most one launch;
  a launch that ends without a report ends the challenge, whose nonce
  is never used again.
- **M21-R3, when the root signs.** Only after the launch has ended as
  its run class declares, and only if the accepted capture checker
  passes the whole capture, with the log profile's acceptance rule,
  against the enrolled expectation and reference, and the root's own
  replay agrees (M21-R4). Only the `complete` run class of a scenario
  with Linux guests is eligible: a refused boot, a truncated or
  unexpected end, a second block, a block that the rule refuses, or a
  terminal `:20` line unlike the barrier's, ends the challenge with no
  report. The root signs at most one report of each launch.
- **M21-R4, its own registers.** The root computes the four registers
  itself, by the profile's replay of the block, and compares them with
  the barrier `:20` line; a difference ends the challenge with no
  report.
- **M21-R5, the report's binding.** The report, under a profile of the
  project's own (Q3), binds the challenge's nonce and the enrolled
  build that it named; the launch-attempt count; the identity of each
  artifact that the root gave the emulator (the boot ELF, the firmware,
  the firmware's device tree, the machine's options, and the emulator
  itself); the four registers; the SHA-256 of the canonical page; the
  SHA-256 of the capture that the root appraised; the evidence's
  origin, emulation; the root's key identifier and its tool's
  identification of itself, marked as such; and, with Q5, the
  emulator's read. The reporter's fields are kept apart from the
  target's.
- **M21-R6, freshness and replay.** The verifier keeps one challenge
  outstanding for each enrolled root. It refuses a report whose nonce
  is not the outstanding challenge's; one that arrives after its
  policy's time limit since the challenge, by its own clock; and one
  whose count is not above the last that it accepted under the same
  enrolled key. A challenge ends by acceptance, refusal, expiry, or
  cancellation, and its nonce is then consumed; only an accepted report
  advances the count's mark, in the same durable step that consumes
  its nonce.
- **M21-R7, the appraisal.** The verifier checks, in order: the
  signature, under the enrolled key that the key identifier names; the
  profile, the algorithm, the origin, the debug state, and the root
  tool's identification, against its policy; the nonce, the time limit, and
  the count (M21-R6); the launched artifacts against the build that the
  challenge named, and that build's enrolment, floor, and retirement;
  the capture against the report's digest of it, then the log that the
  checker rebuilds from that capture against the root's page digest
  and registers; each record against the build's reference manifest,
  by the checker's comparison, where `self-report differs` is a
  refusal; and, with Q5, the emulator's read, whose absence is a
  refusal. Each step's result is
  recorded; any failure is a refusal, and only a report that passes
  every step is accepted.
- **M21-R8, key custody, and what is published.** The private key is
  made by the root in its private store on the workstation (mode 0700,
  outside every repository), and is never printed, copied into a
  record, a log, a mount, an image, a fixture, or an agent's output, or
  committed. Tests use stores and keys made for each run alone
  (section 5.6). A record holds only what section 5.8 lists.
- **M21-R9, the counters, and what the root can detect.** The count is
  reserved and made durable before each launch, under an exclusive lock
  on the store; it never decreases and never wraps, and unused numbers
  are allowed. On a fault that it can detect (a record missing,
  partial, malformed, or out of step, or the count exhausted) the root
  refuses to launch until it is provisioned again, explicitly, with a
  new key and counter context; it never starts again from zero on its
  own. A rollback of its whole store is beyond what the root can
  detect: against an old report, the verifier's mark (M21-R6) decides.
- **M21-R10, sealed storage.** As section 5.5 has it (Q6): a blob is
  released only after the root's own appraisal of the current launch
  has passed, as for a report, against the blob's policy.
- **M21-R11, the checks.** Each case of section 5.6 ends as declared,
  with its component, its reason, and its forbidden side effects (no
  signature, no advance of a mark, no byte released) witnessed, and a
  passing case beside it; the tools' self-tests run in
  `./mvp/mvp check`; two reports of one build differ only in their
  nonce, count, capture digest, and signature, their measured fields
  being equal.
- **M21-R12, the claim.** Only at the result, on a page of its own
  (section 10).

## 5. The design that this plan sets

The design (`planning/mvp-m21-design.md`) fixes each detail within
this section; a departure from it is a stop.

### 5.1 The roles

The emulated machine is the target, and the monitor is the measuring
part of it, as M9 made it: its log is a self-report. The lab root is a
launcher and a reporter, not the target: it holds the key, the count,
its enrolment, and the registers that it replays, and signs. The
verifier appraises, with the checker's rebuild and comparison. The
build's per-image reference manifests are the reference values. The
relying party is the person, or the demonstration, that reads the
verifier's result. **Enrolment** is an administrative act, apart from
every report: it tells the root and the verifier, each in a store of
its own, which key, and which builds, each may accept.

### 5.2 One run

1. The verifier, with no challenge outstanding for that root, draws a
   32-byte nonce, records it with the time by its own clock and the
   enrolled build that it names, and gives both to the root.
2. The root takes an exclusive lock on its store, reserves the next
   count, and makes it durable before it goes on.
3. The root copies the build's enrolled artifacts into a private run
   directory, checks each against its enrolment, and starts the
   emulator with those copies alone, by the harness's command line for
   that build (`mvp/tests/run-qemu.sh`), reading the console from the
   first byte. The design decides whether the root is a launcher of its
   own over that command line or a mode of the harness. A refused boot
   ends the challenge: the root never launches twice for one challenge.
4. The run goes to its end. The root checks that it ended as its run
   class declares; runs the accepted capture checker on the whole
   capture with the enrolled expectation and reference; replays the
   registers itself from the block; and compares them with the barrier
   `:20` line, and with the terminal one (M21-R3, M21-R4). With Q5, it
   reads stream 0's ranges from the stopped machine (section 5.7).
5. If, and only if, every step passed, the root signs one report, and
   keeps the capture for the verifier; otherwise it ends the challenge
   with no report.
6. The verifier appraises the report and the capture (M21-R7), records
   each step, and ends the challenge; on acceptance, it consumes the
   nonce and advances the count's mark in one durable step.

The page that the root reports is the one printed at the barrier; the
run's end, the checker's whole-capture rules, and the terminal line
decide whether it reports at all. The report says what the log said at
the barrier, in a run that then ended as declared: it does not say that
the register memory stayed unchanged to the end, which no line shows.

### 5.3 The report (Q3)

- **A profile of the project's own**, with a distinct, versioned
  identifier in EAT's `eat_profile` claim (RFC 9711), which the design
  fixes. RFC 9711's constrained-device standard profile (6.4) is not
  claimed: this profile requires claims that 6.4 does not, and accepts
  one algorithm alone.
- **The envelope.** An EAT in CBOR, signed as COSE_Sign1 with ESP256,
  ECDSA on P-256 with SHA-256 (COSE value -9, RFC 9864), on both sides;
  the signature over COSE's `Sig_structure` (RFC 9052), in the
  fixed-width form of RFC 9053, not the DER form of the signing tool;
  the key identifier in the protected header; a deterministic encoding;
  a duplicate label, an unknown critical header, and a size or a depth
  past the design's limits refused.
- **The claims.** The nonce (10); the profile (265); the launch-attempt
  count, in a claim of the profile's own, not `bootcount` (267), whose
  subject would be the target's boots; the target's debug state,
  `dbgstat` (263), as the integer 0, enabled, under emulation, since the
  workstation can read and alter the emulated machine at will; and
  M21-R5's other fields, the reporter's (its key, its tool's
  identification of itself, the origin) apart from the target's (the
  artifacts, the page, the registers, the capture, the read). Whether
  the target's measurements take RFC 10013's measured components or a
  claim of the profile's own, the design decides and explains.
- **The code.** The CBOR encoder and decoder are the project's own,
  small, with their tests; the signature is a mature implementation's
  (Q4).

### 5.4 Key custody and the verifier's trust

- The root makes its key once, as ECDSA on P-256, in its private store.
  The verifier holds the root's public key by direct trust (RFC 9334,
  7.4), through an administrative enrolment made after a check of that
  root, which the result's record states (the workstation, the root's
  commit, the date). The verifier keeps its replay state for each
  enrolled key, and checks the key identifier against the enrolled key.
- Retiring a key, or making a new one, is an explicit administrative
  act: a new key is a new root, with its own counter context, enrolled
  anew; a build enrolled under a retired key is accepted under the new
  one only if it is enrolled again.
- The signing implementation is Q4's.

### 5.5 Enrolment, anti-rollback, and sealed storage (Q6, Q7)

- **Enrolment.** By an explicit command, apart from every report: the
  responsible human's for the result's evidence, and each test's own in
  its disposable stores. For a scenario's stable name (its name, not
  the digest of its mutable file), it records each build's version
  number, rising within that name, the SHA-256 of its reference
  manifest, and its launched artifacts' identities, one to one. The
  root and the verifier each keep their own; each refuses a build that
  it does not hold, holds below its floor, or holds as retired, so that
  a disagreement between them can only refuse.
- **Anti-rollback (Q7).** The launch-attempt count (M21-R9); and, in
  each store, a version floor for each scenario's name, raised only by
  enrolment, atomically and durably, and never lowered. The verifier
  refuses a report of a build below its floor; the root launches no
  such build and releases nothing to one.
- **Sealed storage (Q6).** The root holds blobs, each sealed to a
  policy: a scenario's name, a minimum version, and the measured values
  that the launch must give (the page's digest and the four registers,
  from the enrolled reference). On a request inside the transaction of
  a launch, from that transaction's own caller, the root releases a
  blob only if its own appraisal of the launch passed, as it must before
  it signs (M21-R3), the launch's build is enrolled, not retired, and at
  or above both the blob's minimum and the floor, and its measured
  values equal the blob's. A refusal releases no byte. The blobs are in
  the root's private store, protected against a launch that does not
  meet the policy, and against nothing that holds the workstation's
  account; a release goes to the caller on the workstation, never into
  the machine (M21-R1). A change of the policy's values, such as a
  rebuild, may need a blob sealed again.

### 5.6 The checks

Each case names the component that refuses (the root, the verifier, or
the store), the reason that it gives, and the side effects that it must
not have, and has a passing case beside it. Among them:

- **End to end:** one accepted report of an enrolled build, and one
  release of a canary blob, which is not a secret.
- **The verifier, given validly signed reports** (made with a test key)
  that each break one rule: another nonce; a nonce used twice; a report
  after the time limit; a count equal to, or below, the mark; a key
  that is not enrolled; a profile, an algorithm, an origin, or a tool's
  identification outside its policy; a launched artifact of another
  build; a build below the floor, or retired; a capture whose digest
  differs; a page digest or a register that the capture does not give;
  the `self-report-flip` build; with Q5, a read unlike the build. Each
  is refused, with no advance of the mark.
- **The verifier, given broken envelopes:** a bit flipped in the
  signature, in a claim, and in the protected header; a duplicate
  label; a malformed or oversized envelope; and a published COSE
  vector, which it must verify. Each is refused, but the vector.
- **The root, given runs that it must not sign:** a refused boot; a
  truncated run; an unexpected end; a second block; a `:19` line after
  the close; a block that the profile refuses; a `:19` look-alike in a
  VS domain's stream, which is that VS domain's line and never a record
  (log-profile.md, 4.6), the design naming the rule that decides it;
  registers that do not replay; a terminal `:20` unlike the barrier's.
  Each ends with no signature.
- **The store:** a count's record missing, partial, lowered, or
  exhausted, at which the root refuses to launch; a root killed between
  its reservation and its launch; a challenge delivered twice, and two
  delivered at once.
- **The release:** a blob asked for under another build, below its
  minimum, under a retired build, outside its transaction, and for
  `self-report-flip`, whose registers equal `anchor`'s (section 3.1,
  item 6). Each releases no byte.

**Stores and keys in the checks.** Every check makes its own stores and
keys, in its build directory, disposable, on the host and in the
evaluator alike; nothing of a live store is in a checkout, a fixture, a
mount, or an image. The result's evidence uses a context made for it
alone (section 5.8). A recorded report is verified later as a record,
never accepted as fresh. Two evaluators compare the stable build
outputs and the verdicts, never the reports, which differ by design.

### 5.7 The emulator's read (Q5)

Under emulation alone, after the run ends, the root reads each of
stream 0's ranges, at the base and length that the enrolled reference
manifest names, never at an address that the measured party gives,
from the stopped machine through the oracle's reader (section 3.1,
item 9). It binds each digest to its range, and compares it with the
signed log's record and with the build's; a missing or partial read is
a refusal. It shows equality at that stopped moment alone: not that the
text was the same throughout the run, nor which instructions ran. It
is S3-C.5's "independent text checks" in the one form that an emulator
gives: the emulator is trusted with the workstation, it is not JTAG,
and nothing of it applies to a board. Streams 1 to 3 stay the monitor's
digests, checked against the build.

### 5.8 What a record holds

The result's record holds: the evidence context's public key and its
identifier; the reports and the captures that they bind; the measured
fields and every verdict; and the release test's canary. Never: a
private key; a blob's contents but the canary's; the root's store, or
its path; or anything that the board policy keeps private. Publication
stays the responsible human's (`LLM_POLICY_ALIGNMENT.md`).

### 5.9 What M21 leaves

The dongle form of S3-C.5's default (wiring, firmware, a board-policy
amendment); JTAG; the carrier's management chip; an emulated TPM; a
report signed in M-mode; a nonce or a report path into the monitor;
any session on a board, which would need a board addendum of its own
(Q2); the per-VS-domain measurement-register extension and the
crosswalk's adapters (Q9); the mappings in force, and a VS domain's
runs after a restart; the CHERI variant's images (rule 16).

## 6. Method and rules

1. **Under emulation alone.** M21 issues no command to a board or to
   the reset dongle (Q2).
2. **The security model binds in full.** Every clause of Parts 1 to 7
   and of Revisions 1 to 7 binds as written, and none is read away.
   Revision 8 is additive (section 13).
3. **The boundary is not moved.** No M-mode code, no firmware change,
   no change to a physical access profile.
4. **No monitor change** (M21-R1). A need for one is stop 1.
5. **The trial is scratch**, in files that no repository of the
   project's tracks, and nothing of it is evidence for a claim; its
   keys and stores are made for it alone, and destroyed after it. It
   has three active days on its own clock; if it cannot show, within
   them, a signature by the chosen implementation (Q4), a published COSE
   vector checked both ways, a count that holds across a root killed
   between its reservation and its launch, and Q5's read, that is
   stop 15.
6. **The build is written afresh from the design.**
7. **Key material is private** (M21-R8); a record holds only what
   section 5.8 lists.
8. **No eFuse or other one-time-programmable bit, no dongle command,
   no dongle firmware, and no wiring** (stop (a); S3-E.3's item 13).
9. **Upstream code**, if the design takes any, only at a pinned
   version, checked by digest, with its licence in the licence
   manifest; a role that joins the tool lock is named (Q4). The
   signature is a mature, maintained implementation's, never code of
   the project's own.
10. **Every target image unchanged**, byte for byte: the boot images,
    the monitors, the guests, and the firmware. The evaluator's
    container image changes with its closure (Q4).
11. **Claims only at the result**, in the design's words (section 10).
12. **Nothing is sent** to another project (S3-D's stop (o)). The
    results held under the M13 plan's rule 10 are not used.
13. **Order.** The trial starts on this plan's sign-off, as light work
    beside the other lanes, and never beside a check of record. The
    design is presented when it is written. The build is developed on
    its own branch, and lands on `main` only after the release before
    M21's own is cut (S3-F.3; stop (t)), rebased on that cut, with its
    own checks again.
14. **Words.** Quotations are character-exact. The claim's forbidden
    phrasings (`mvp/docs/claim.md`) bind every text of M21, this plan
    and the design among them, even where the text would deny them.
    The terminology rule holds: VS domain, OpenSBI domain, G-stage
    root, physical access profile.
15. **Review.** One review round by an independent reviewer of another
    model family reads the design, one the build's range, and one the
    result, before each is staged. Each finding is answered once.
16. **CHERI (D12).** M21 uses no CHERI mechanism, and its tools run on
    the workstation. The root reports plain images alone; the CHERI
    variant's images keep their log, unreported. The CHERI check stays a
    gate, and runs at the result with its record.

## 7. What the design decides

Within this plan's bounds, `planning/mvp-m21-design.md` decides, each
with its reason:

| # | Decision |
| --- | --- |
| 1 | The root's program and the verifier's: their language, place, commands, and stores; whether the root is a launcher of its own or a mode of the harness; its private run directory, and how it reads the console (section 5.2, step 3) |
| 2 | The protocol's messages and records: the challenge, its time limit, and its cancellation; the report; the release of a blob; and each step's record |
| 3 | The report's encoding: the profile's identifier, the CBOR subset and its limits, the COSE_Sign1 headers, the key identifier's form, the claims and their keys, and the measured components' form (Q3) |
| 4 | The signing implementation, and the tool lock's change with its point of re-proof (Q4; section 9) |
| 5 | The root's appraisal: each run class's end, the capture checker's call, and the replay, with the log profile's rule cited line by line |
| 6 | The emulator's read (Q5): the ranges from the enrolled reference, when they are read, and how they are compared |
| 7 | Enrolment, the counters, and sealed storage (Q6, Q7): their stores, locks, persistence, and failures; reprovisioning; a blob's policy |
| 8 | The checks: each case's component, reason, witnesses, and passing pair; their stores and keys; the rows in `./mvp/mvp check`; the evidence bundle's additions |
| 9 | Revision 8's content, written beside the design at its own commit |
| 10 | Enrolment's commands, a key's retirement, and the evidence context (sections 5.4, 5.5, 5.8) |
| 11 | The claim's proposed words, and its limit (section 10) |
| 12 | Each accepted sentence that M21 makes untrue, named; none is expected |
| 13 | What is left, by name (section 5.9) |
| 14 | The build's work packages, the soft limits for each kind of code and test, and the gates |

## 8. Where the work lives

On the public development line: this plan, the design, Revision 8, and
the build, on a working branch `m21`, each range signed off and pushed
by the responsible human. The trial's files, keys, drafts, and reviews
are scratch that no repository of the project's tracks. The lab root's
store is a private directory of the workstation's, outside every
repository. The internal records hold each decision, with the commit
IDs and the instruction.

## 9. Work packages

| WP | Delivers | Exit |
| --- | --- | --- |
| M21-1 | This plan | The plan accepted |
| M21-2 | **The trial and the design.** A trial in scratch, of three active days at most (rule 5): the root over one enrolled build's run under emulation; the report's encoding, with a published COSE vector checked both ways; the signature by the chosen implementation; the root's appraisal; the count across a root killed between its reservation and its launch; the emulator's read; and their cost. Then three commits, in this order: the disclosure's section, which covers this plan too; security model v1 Revision 8; and `planning/mvp-m21-design.md`, with section 7's fourteen decisions | A whole `./mvp/mvp check` passes from a clean clone at the disclosure's commit, and again at Revision 8's, whose commit refreshes the claim ledger's pin of the security model's file. Revision 8 and the design accepted, by the sign-off of their commits; the design's sign-off authorizes M21-3 and M21-4, as the design lists them |
| M21-3 | **The build.** First, as a package of its own, the tool lock's change (Q4), with its point of re-proof. Then the root, the verifier, the encoding, the stores and the enrolment, the rows and the negative cases, and the evidence bundle's records, under emulation | Each package's exit, as the design states it. A checkpoint report goes to the responsible human after each; none needs a decision |
| M21-4 | **The words and the gates.** The claim's page and the ledger's rows; the guide's and the README's lines; the disclosure; the glossary's and the roadmap's lines; the evidence record, `planning/mvp-m21-evidence.md`; the proofs' records derived for the candidate; the gates from a clean checkout at one exact commit | The gates pass, and a whole `./mvp/mvp check` passes at the result's tree once the ledger names its evidence; the result's one review round is answered. M21's result is accepted, by the sign-off of its range |

**The gates** are the M18 plan's list: the MVP's tool lock;
`./mvp/mvp check`; `evaluate`; the U-Boot rehearsal; `kernel-repro`;
`./be model-check`; the model's evaluator; `verify`, with every suite;
the CHERI check; and the board's build gate, which runs nothing on the
board. **M21's one change to an input that the proofs' records bind is
the tool lock's** (Q4): `mvp/tools/lock` is among the litmus record's
inputs, and the claim ledger pins the lock in C-20, M11-C01, and
M15-C01. So, as the [M20 design](mvp-m20-design.md)'s 7.3 has it for
each refresh of the lock, the change is a point of re-proof: at its
package's end, at a scratch commit, the proofs' records derived in
place as scratch, then `./be model-check` and `verify` with every
suite, each verdict compared with the last accepted ones; the three
pins refreshed in its commit, each note gaining a sentence; and at the
result's candidate, the records derived from the responsible human's
signed tree whose bound inputs equal the candidate's. No target image
changes. The design confirms the list, or names what it adds.

**The release.** After M21's result, its minor release follows by
S3-F.4: a candidate commit with its release page, every gate run at that
candidate, the records, and the responsible human's sign-off and tag.
It is not one of M21's work packages.

**The order of work,** which binds nothing and waives no check. The
trial follows this plan's sign-off; the design, Revision 8, their
review round, and their sign-off follow the trial; the build follows
the design's sign-off, and lands on `main` only after the release
before M21's own is cut, which is MVP 2.0's unless another comes first;
the gates, the result's review round, and the responsible human's
sign-off follow the landing, and the minor release follows the result.
S3-F.6 aims at the minor releases of steps (6) and (7) in January 2027,
before the public demonstration at the end of January 2027 where their
results allow. If M21's result is not accepted by then, the
demonstration could show the design, said to be of work whose result
is not yet accepted, and claiming nothing.

## 10. What may be said, and when

- **Before the result, nothing.** The trial is scratch; the design
  reports it. No claim's text changes.
- **At the result,** on a page of its own, in the words that the design
  fixes, decided at the result under S3-C's stop (d): that in the
  tested runs under emulation, a program on the workstation holding a
  key, a count, and an enrolment, a simulated root with no hardware
  behind it, took a verifier's challenge, launched the enrolled build's
  artifacts itself, appraised the whole run with the accepted capture
  checker, replayed the monitor's launch log into registers of its own,
  and only then signed one report of it; that the verifier accepted
  each such report against the build's enrolment and references; that
  it refused each tested report that was stale, replayed, altered,
  signed by a key that it had not enrolled, of another build, or of a
  build below its floor or retired; and, with Q6, that the root
  released a sealed blob only within a launch that met its policy.
- **With it, the limit,** which names what was not shown. Among it:
  that the workstation, the emulator, the root, and the verifier are
  trusted whole, and that anyone with the workstation's account holds
  the root's key, store, and blobs; that a signed report is the root's
  evidence of what it launched and observed, and that only the
  verifier's acceptance is a positive appraisal; that the root reports
  what the monitor's log says, so that code able to alter the monitor
  can still fabricate its records, and stream 0 is a self-report but
  where the emulator's read compares it, at the stopped moment alone
  (Q5); that the root is not a root of trust for measurement, and has
  no hardware behind it and no resistance to physical access; that a
  rollback of the root's whole store is beyond what the root detects;
  that the mappings in force and a VS domain's runs after a restart are
  not covered; that the earlier limits of the log stand; and that
  nothing ran on a board.
- **Never:** a phrasing of the claim's forbidden list; a TPM, or any
  property of hardware; or that the report shows the launch of any
  monitor, board, or image but those tested.

## 11. Soft limits

A soft limit is a point for re-evaluation, and never a cut to the work.
Each is a stop when it is reached, and only the responsible human
re-sets one.

| Lane | Limit |
| --- | --- |
| This plan | 950 lines (Q10) |
| Revision 8, added to the security model | 500 lines |
| The design | 900 lines |
| Each kind of code, test, and tool | Set by the design, as the M16, M18, and M20 designs set them, and confirmed by its sign-off |

## 12. Stop conditions

Each returns M21 to the responsible human. The MVP plan's stops stand
beside them, as section 13 reads them.

1. Any change under M21-R1's paths, or any route of a nonce, a report,
   or a blob into the monitor or a VS domain.
2. Any need to write an eFuse or other one-time-programmable bit
   (stop (a)).
3. Any dongle command, dongle firmware change, or wiring (S3-E.3's
   item 13).
4. Any step on a board (Q2).
5. Private key material, a blob's contents but the canary's, or the
   root's store, in a record, a log, a commit, a review, or an agent's
   output.
6. A claim or a word beyond section 10, or a phrasing of the claim's
   forbidden list in any text of M21.
7. A change to the tool lock or the evaluator's closure beyond the one
   that Q4 names, or a changed verdict at its point of re-proof
   (section 9).
8. A change to a target image, to the log's format or profile, or to
   the reference manifest's format.
9. An accepted invariant that the design cannot keep, or an edit of an
   accepted model file.
10. A soft limit is reached (section 11).
11. A finding that bears on another project's security: recorded
    privately, and told to the responsible human first, as the M13
    plan's rule 10 has it.
12. Work bound for another project (S3-D's stop (o)).
13. A landing out of release order (stop (t)).
14. A move of the base, the cut that M21 lands over among them, that
    changes a premise of the design.
15. The trial's bound is reached without what rule 5 requires it to
    show.

## 13. Accepted rules: two decided by name, one named, and the rest read

**Accepting this plan decides two things by name, and no more.**

- **Security model v1 Revision 8 is admitted, by name, to the exception
  of the MVP plan's stop condition 1,** as the
  [M14 plan](mvp-m14-plan.md)'s acceptance admitted Revision 5, the
  M16 plan's Revision 6, and the M18 plan's Revision 7. It is additive,
  it is proposed at its own exact commit, and its content is accepted
  only by the sign-off of that commit: the lab root and its report as
  objects; invariants for the report's binding, the root's appraisal
  before it signs, freshness, replay, enrolment, the counters, and the
  release of a blob; the threat model's additions; and the trusted
  computing base's rows. One change rides with it, for the responsible
  human's decision with that commit, as with Revisions 4 to 7: the
  claim ledger's pin of the security model's file, and that pin's note.
  The row's claim, methods, and non-claim do not change.
- **Q39 of the MVP plan, and D20's "implemented, if at all, from 2.0",**
  which S3-F reads as step (7)'s plan's to decide: the per-VS-domain
  measurement-register extension, and systemd's measurement tools and
  their adapters from M9's crosswalk, are not implemented in M21
  (Q9). The extension is a monitor change; each is named for a later
  plan.

**Named now, for the design's sign-off.** Any role that joins the
MVP's tool lock and the evaluator's closure, by name (Q4), with its
point of re-proof (section 9).

**Read.** The other rules are read, and the text of none is changed.
The responsible human's sign-off of this plan accepts these readings.

| Rule | M21's reading |
| --- | --- |
| S3-C.2's "after M9's event semantics, the verifier's trust boundary, key custody, freshness, and replay rules are fixed" | Section 3.2 fixes each, and the design carries them. M9's event semantics are the log profile's version 1, unchanged |
| S3-C.2's "sealed storage and anti-rollback as features of the simulated root (an eFuse-backed counter is stop (a))" | Section 5.5: features of the lab root, in its files; no eFuse |
| S3-C.5's "The 2.0 default: the dongle holds the registers and produces the nonce-bound quote, fed by a passive console tap, with JTAG for independent text checks" | Not taken in M21 (section 3.3, Q1); S3-F.3 lets this plan choose another. The dongle form is named for a later plan |
| S3-C.5's question, whether "a simulated hardware root of trust for the proof of concept" meant 2.0 | Q8 |
| S3-C.5's scope: "claims the protocol, freshness, and the verifier's decisions, never hardware trust or resistance to physical access" | Kept, as the claim's scope (section 10) |
| S3-C.5's "A signer of monitor-supplied digests notarizes a self-report" | Kept, and stated in the limit; the emulator's read answers it for stream 0 under emulation alone (section 5.7) |
| S3-F.3's row: "the mappings in force and a VS domain's runs after a restart stay non-claims, unless its plan designs more" | This plan designs no more |
| S3-F.3's row: "A route through a device, a board, or a new measurement hook is designed in its plan, with the dependencies that it adds" | No device, no board, and no new hook (section 5.9; Q2) |
| Revision 3's "no later milestone may assume otherwise without a key and a root of trust (2.0's attestation line)" | M21 supplies a key and a simulated root. The registers alone still do not authenticate the log: the root replays the log itself, and binds the page's digest; the verifier compares the log with the reference |
| The claim's "The log is a local identity, not attestation" | Stays word for word, with C-51 to C-53 (S3-F.3: a minor release changes no earlier claim); M21's page says what M21 adds, beside it |
| S3-A.1's item 8, the typing into a running MVP | Not used: M21 types nothing |
| S3-E.3's item 13, the dongle's commands | Kept: M21 issues no dongle command (rule 8; Q2) |
| S3-F.5's "a change to what a proof reads is run again before it lands (S3-C.4's re-proof rule; stop (i))" | The tool lock's change is a point of re-proof (section 9) |
| The MVP plan's stop condition 3: a device, and guest-visible interrupt injection beyond each VS domain's own timer | Kept: no device, and no link from the monitor to the root |
| The MVP plan's stop condition 6: "Checking machinery that grows beyond what the milestone's plan justifies" | The design sets a soft limit for each kind of code and test (section 11) |
| D12 | Stated (rule 16) |

## 14. Questions and defaults

| ID | Question | Default | Alternative |
| --- | --- | --- | --- |
| Q1 | The simulated root | A program on the workstation, the lab root, under emulation alone (section 3.3) | S3-C.5's default, the dongle with a console tap: the responsible human's wiring and electrical check, a firmware change in his repository by a tool that can be named, the firmware pinned in the tool lock, a board-policy amendment for new dongle commands, a key and counter in the chip's plain flash, and no emulator; or both, the dongle as a later stage |
| Q2 | A session on a board | None: M21's result is under emulation alone, and M21 issues no command to a board or to the dongle | One session after the result, under a board addendum of its own, under S3-A.1 and S3-E, on the responsible human's word and with him present |
| Q3 | The report's format | An EAT in CBOR, signed as COSE_Sign1 with ESP256 (RFC 9864), under a profile of the project's own with its own identifier (section 5.3) | The same claims in JSON, signed by JWS (RFC 7515) |
| Q4 | The signing implementation | Fedora 44's `openssl` command, at the version of the closure's `openssl-libs`: a role in the MVP's tool lock and its package in the evaluator's closure, as one named change with its point of re-proof (section 9) | `python3-cryptography` from the distribution, added to the closure, with the same point of re-proof |
| Q5 | The emulator's read of the monitor's text and read-only data | In, under emulation alone (section 5.7) | Out: the report carries the monitor's digests alone |
| Q6 | Sealed storage | In: blobs sealed to a scenario's name, a minimum version, and the measured values, released within a launch to its caller on the workstation, after the root's appraisal (section 5.5) | Out: no sealed storage. A change of S3-C.2's scope, which lists it, and which needs the responsible human's word by name |
| Q7 | What anti-rollback covers | The launch-attempt count, and a version floor for each enrolled scenario's name (section 5.5) | The count alone. A change of S3-C.2's scope, which needs the responsible human's word by name |
| Q8 | S3-C.5's open question, whether "a simulated hardware root of trust for the proof of concept" meant MVP 2.0 | Yes: MVP 2.0's line, in M21's minor release, as S3-F places step (7), with the root simulated in software (Q1) and no hardware behind it | Another milestone, or a root with hardware behind it, which a later plan would bound |
| Q9 | The per-VS-domain measurement-register extension, and the crosswalk's adapters | Not in M21 (section 13) | The crosswalk's offline adapter from the log profile to the TCG's event log, as a tool beside `gen-reference.py`, in M21 |
| Q10 | The page's own length | 950 lines: the first candidate's 800, raised once, for the answers to its review round | None is offered |
| Q11 | The name of the claim's page | `mvp/docs/claim-launch-report.md` | Another name, given in the reply |

## What acceptance would authorize

- **M21-2, and no more:** the trial, in scratch, under emulation, as
  light work beside the other lanes and never beside a check of record
  (rule 13); and the writing of the disclosure's section, of Revision 8,
  and of the design, as proposals at their own exact commits on the
  public line, in that order.
- The decisions that section 13 makes by name.

It would not authorize:

- any committed code, tool, test, or image; any change under `mvp/` but
  the disclosure's section, and the claim ledger's pin that rides with
  Revision 8; any change under `model/`, `bringup/`, or the firmware's
  directory. The build and the words, M21-3 and M21-4, are authorized
  by the sign-off of the design;
- a change to the tool lock, which the design's sign-off decides;
- a change to an accepted text, or a claim;
- any step on a board, or any command to the dongle (Q2);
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
mvp_m21_plan=accepted-if-its-proposing-commit-is-on-the-public-main-with-the-responsible-human's-sign-off;otherwise-proposed
mvp_m21=MVP-2.0-step-7;a-signed-report-of-the-launch-from-a-simulated-root;under-emulation;a-minor-release-under-S3-F
mvp_m21_rests_on=Plan-revision-S3-F;accepted-2026-12-10;fee63d03;M18's-result;accepted-2026-12-13;55edb503
mvp_m21_decisions=three-in-order;this-plan;the-design-with-Revision-8;the-result
mvp_m21_work_packages=M21-1-the-plan;M21-2-the-trial-and-the-design;M21-3-the-build;M21-4-the-words-and-the-gates
mvp_m21_authorizes=M21-2-only;M21-3-and-M21-4-by-the-sign-off-of-the-design
mvp_m21_root=a-program-on-the-workstation;the-lab-root;S3-C.5's-dongle-default-not-taken;named-for-a-later-plan
mvp_m21_default_shape=one-challenge-one-launch;the-root-launches-the-enrolled-build;appraisal-before-signing;its-own-replay;EAT-CBOR-COSE_Sign1-ESP256-a-project-profile;direct-trust-and-enrolment;launch-attempt-count-and-version-floor;sealed-blobs-released-after-appraisal;the-emulator's-read-of-stream-0
mvp_m21_requirements=M21-R1-to-M21-R12
mvp_m21_design_decisions=14
mvp_m21_plan_rules=16
mvp_m21_plan_stops=15
mvp_m21_questions=Q1-to-Q11-at-their-defaults
mvp_m21_plan_decides=Revision-8-admitted-to-stop-condition-1's-exception;Q39's-extension-not-in-M21
mvp_m21_monitor=unchanged;no-route-in;every-target-image-unchanged;the-tool-lock's-change-a-point-of-re-proof
mvp_m21_claim=none-before-the-result;a-page-of-its-own
mvp_m21_board=none;no-dongle-command;no-wiring;no-eFuse
mvp_m21_sent=nothing
```
