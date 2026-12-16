<!-- SPDX-License-Identifier: GPL-3.0-only -->
<!-- Copyright (C) 2026 James Morris <jmorris@namei.org> -->

# MVP 2.0 milestone M21 design: a signed report of the launch, from a simulated root

This page is M21-2's design, the second work package of the
[M21 plan](mvp-m21-plan.md). It decides the fourteen items of the plan's
section 7, within the design that the plan's section 5 sets, and it
gives the build's work packages, gates, and soft limits. Its companion
is [Revision 8 of the security model](security-model-v1.md#revision-8-2026-12-16-a-signed-report-of-the-launch-from-a-simulated-root),
the commit before it, which states the invariants that this page meets.

It rests on a trial under emulation, in scratch outside the project's
repositories, which this page holds as a record (section 2.2). The
trial is evidence for no claim (the plan's rule 5), and the build is
written afresh from this page (its rule 6): nothing of the trial's code
is committed.

Two words, as the plan uses them. **The root** is the lab root, the
program on the workstation that launches and reports; a G-stage root is
always named in full. **The verifier** is M21's role in the RATS
architecture (RFC 9334), which appraises the root's reports; it is not
M8's verifier image (`./mvp/mvp verify`).

## Status

**Proposed by the commit that adds this page**, on the public
development line, where each commit is prepared unsigned and the
responsible human signs it off and pushes it. If that commit is on the
public `main` with the responsible human's `Signed-off-by`, this design
is accepted as written, with D-Q1 to D-Q8 at their defaults (section 9),
and with the decisions and readings that section 8 names. Any other
answer needs a revised commit before the sign-off. The project's
internal records keep the commit IDs and the instruction.

**What its sign-off authorizes:** M21-3, the build, and M21-4, the words
and the gates, as section 7 lists them, under emulation alone. Nothing
else.

**What it does not authorize:** any step on a board, any command to the
reset dongle, any eFuse or other one-time-programmable bit; any change
under the paths of the plan's M21-R1 (`mvp/src`, `mvp/firmware`,
`mvp/guest`, `mvp/scenarios`, `model/`, `bringup/`); a change of the
tool lock or the evaluator's closure beyond section 6's; a claim before
the result; a release, which S3-F.4 governs; a push. The range lands on
`main` by S3-F.3's order (7.3).

**The commits before it.** Two, in the plan's order (its M21-2 row):
the AI-assistance disclosure's section, which covers the plan, the
trial, and this page; and Revision 8, with the claim ledger's pin of
the security model's file. A whole `./mvp/mvp check` must pass from a
clean clone at each (the plan's M21-2 exit). The commit that adds this
page changes nothing outside `planning/`, and the text of no accepted
document.

## 1. In short

**The use.** A verifier on the workstation draws a nonce and gives a
challenge, which names an enrolled build, to the root. The root
reserves its next launch-attempt count, makes it durable, and launches
that build itself under emulation, from copies of the artifacts enrolled
for it, reading the console from the first byte. When the run has ended
as its run class declares, the root appraises it as the harness does,
with the accepted capture checker; replays the monitor's launch log into
registers of its own; reads stream 0's ranges from the stopped machine;
and only if every step passed signs one report. The verifier appraises
the report in the plan's order and, only if every step passes, accepts
it and advances its mark. After its own appraisal of a launch has
passed, the root may release a canary blob to the caller of that
launch. Nothing enters the machine, and no target image changes.

**The shape.** Two programs and a module that they share, in Python 3.14
with its standard library alone: `mvp/tools/lab-root.py`,
`mvp/tools/report-verifier.py`, and `mvp/tools/launch_report.py`. Each
keeps a store in a directory that its caller names explicitly. The
report is an EAT in CBOR, signed as COSE_Sign1 with ESP256 by Fedora
44's `openssl` command, which joins the tool lock. The checks run in
`./mvp/mvp check`.

| # | The item (plan, section 7) | The design | Where |
| --- | --- | --- | --- |
| 1 | The programs | The three files above; stores checked by their resolved paths, a live store outside every repository; the root a launcher of its own over the harness's six commands for its row, run unchanged, with an inventory of what each program runs and reads; a private run directory; the console as the emulator's serial file, created empty before the launch; the accepted tools run isolated, with a row that holds their verdicts equal to the harness's | 4.1 |
| 2 | The messages and records | A challenge in JSON (the root's key identifier; the build's name, version, and descriptor; a 32-byte nonce), and nothing else; one outstanding for each root; a limit of 600 s by the boot's identifier and its boot-time clock; expiry, and cancellation by the nonce; one lock for each whole command of the verifier; a preflight, then the plan's order, on private copies; the root's public records a projection; replay refused by the nonce and the count alone | 4.2 |
| 3 | The report's encoding | Profile `urn:uuid:45689f53-eb2e-4101-bc32-fcd3a5d3b8b5`, version 1, a closed schema; RFC 8949's core deterministic encoding, at most 16 KiB, 8 levels, 64 items; COSE_Sign1 with the protected header `{1: -9, 4: kid}` alone; the key identifier the SHA-256 of the public key's checked SubjectPublicKeyInfo; claims 10, 263, 265, and two of the profile's own | 4.3 |
| 4 | The signing implementation | `/usr/bin/openssl` 3.5.9, by its `dgst` command; the public key checked as P-256's; the fixed-width form by the project's conversion | 4.4, 6 |
| 5 | The root's appraisal | `complete` runs alone, R2 kept, of a table of rows; one ordered rule: the oracle's record, the run's end, the checker, the boundary judge, the root's own replay, and the read; the log profile's 4.6, rule by rule | 4.5 |
| 6 | The emulator's read | The enrolled reference's stream-0 ranges, saved by the oracle from the stopped machine, each save bound to its range and compared with the record rebuilt from the console log and with the build's | 4.6 |
| 7 | Enrolment, the counters, and sealed storage | A build's descriptor; two records of the count, bound to its context, in the trial's order, and M21-R9's rule; authorization by key; a floor for each name; a blob under a policy, released by its caller's command alone, after the root's appraisal, inside the launch's transaction | 4.7 |
| 8 | The checks | Self-tests in `tools-check`; the emulator rows after every other emulator suite; 183 rows of negative cases, each with its passing pair; test-only paths by a test store's settings alone; the verdicts' projection; a record mode for recorded reports | 4.8, 5 |
| 9 | Revision 8 | I54 to I65, one attacker added, seven rows of the trusted computing base | 4.9 |
| 10 | Enrolment's commands, retirement, the evidence context | Explicit commands at each program; the tool's identification and its update, which keeps a key's replay state; the evidence context the responsible human's; the launch's record a gates' record of the candidate's tree | 4.10 |
| 11 | The claim's words | One clause and its limit, on `mvp/docs/claim-launch-report.md` | 5.5 |
| 12 | The sentences made untrue | None; each candidate named and classed | 4.12 |
| 13 | What is left | Named, each with its reason | 4.13 |
| 14 | The build | Four packages, the tool lock's first; the soft limits by kind; the plan's gates | 7 |

**What is new since the plan.** The trial set five details that the
plan leaves to this page: the accepted checker is run isolated, where
the harness runs it with `-B` alone (4.1); challenges are kept for each
root, as M21-R6 says, where the trial kept one for its store (4.2); the
count has two records, and a crash between their writes is a fault of
M21-R9's (4.7); the tool's identification covers the accepted tools that
the root runs (4.10); and the published COSE vector is checked in a
mode that only the self-test reaches (4.3). The review of this page's
first draft set more, each in its place: the verifier's one lock for
each whole command, and a preflight that changes no state (4.2); a
build's descriptor and authorization by key (4.7); a key's update that
keeps its replay state (4.10); the public key's check (4.4); the root's
public records as a projection, and the signed bytes kept byte for byte
in the bundle (4.2, 4.8); and the launch's record as a gates' record
(4.10).

## 2. The facts that the design rests on

Each fact is a premise of the design, not evidence for M21's claim (the
plan's rules 5 and 11). Every statement about the tree is of the plan's
commit, `04c263d3`, and is read again at each move of the build's base,
the cut that M21 lands over among them; a fact that moves is the plan's
stop 14.

### 2.1 The monitor's log, and the files that the root runs

- **The log** (`mvp/docs/log-profile.md`, version 1). In a launch with
  Linux guests, hart 0 writes, before any VS-domain hart starts, a 4 KiB
  page (a 128-byte header, and at most 41 records of 96 bytes, the close
  included) and four SHA-256 registers. In a run of the `complete` run
  class it prints the page and the registers as `BE_MVP:19 LOG` lines
  and a `BE_MVP:20 REGISTERS at=barrier` line before `BE_MVP:07`, and a
  `BE_MVP:20 REGISTERS at=terminal` line immediately before
  `BE_MVP:14`; that class shows the whole sequence closed and each VS
  domain's `BE_MVP:06 LAUNCH` (the log profile, 3.2 and 4.5). The other
  run classes print less: none of these lines when a run fails before
  the measurement; the block and no registers line on a failed gate or
  a log failure; and, when a run fails after the launch, a terminal
  registers line before hart 0's first `BE_MVP:FAIL` line, or none.
  `self-report-flip` prints the whole sequence, with a self-report
  unlike the reference. The root admits `complete` alone (4.5).
- **The checker** (`mvp/tests/check-capture.py`, with its log module
  `mvp/tests/log_module.py`) takes lines from hart 0's unprefixed stream
  alone, rebuilds the canonical page, replays the registers, which it
  labels `unprotected`, recomputes every digest from the build's inputs,
  and compares every field with the image's post-link reference
  manifest; an R2 record unlike the reference is the finding
  `self-report differs` (the log profile, 4.6 and 4.7).
- **Launch events only.** The page is zero at each boot and has no time
  field; a restart, a resume, and a notification add no record (I53).
- **The log does not name what was launched.** Two images' reference
  manifests may expect one log, header, records, and registers, and
  differ in their boot images alone. `anchor`'s and `self-report-flip`'s
  references expect the same four registers (the plan's 3.1, item 6).
  That holds of the two references' expected registers; a run of
  `self-report-flip` differs from `anchor`'s in `r0` and in the page,
  since its changed self-report is extended into `r0`. This page reads
  item 6 so, where it uses it (5.3), and the plan's text stands.
- **No path in before the measurement.** Nothing carries a challenge
  into the monitor before its log is closed (the plan's 3.1, item 7).
- **The oracle** (`mvp/tests/qemu_oracle.py`) reads named words of the
  stopped machine through the emulator's private control channel. Its
  input is a words file (schema `be-mvp-oracle-words-v3`), which may name
  saves: longer ranges, which it writes by the emulator's `pmemsave`
  command into files beside its record. Its output is a record of its
  own (schema `be-mvp-qemu-oracle-v1`): its verdict, the run's end, the
  machine's status before and after the reads, the emulator's exit,
  and, for a v3 words file, each save's name, address, length, file,
  and SHA-256; it holds no host path or time (its lines 28 to 32, 110,
  149 to 154, 1041 to 1069, and 1155 to 1183). The end that it passes
  is the monitor's SBI shutdown, which it classes `guest-shutdown`, with
  the status the same before and after the reads and the emulator's exit
  0 after its quit (1219 to 1225).
  `mvp/tests/check-boundary.py words --extra` merges such saves into a
  row's words file.
- **The files that the root runs are pinned.** The claim ledger pins
  `mvp/tests/run-qemu.sh` in five rows (M11-C01, M11-C07, M15-C01,
  M16-C02, M18-C02), `check-capture.py` in five (C-10, C-48, M11-C08,
  M16-C01, M18-C02), `qemu_oracle.py` in five (M15-C01, M15-C06,
  M16-C02, M16-C04, M18-C01), `check-boundary.py` in eight (M11-C02 to
  M11-C07, M11-C09, M11-C10), and `log_module.py` in two (C-51, C-53).
  A change of any of them refreshes those pins and reads those rows'
  claims again. **The build changes none of them**, and runs each as it
  is.
- **The bound inputs.** The litmus record's inputs are `mvp/src`,
  `mvp/Makefile`, `mvp/scenarios`, four tools, `mvp/tools/lock`,
  `mvp/guest`, and `bringup/k3-b2` (`mvp/verify/tools/litmus.py`, its
  `INPUTS`). The ledger pins the lock in C-20, M11-C01, and M15-C01, and
  the security model in C-52. `mvp/tools.mk`, which `mvp/Makefile`
  includes, binds nothing.
- **The tool lock.** Its closure holds `openssl-libs`
  `1:3.5.9-1.fc44` (`mvp/tools/lock/closure.txt`, line 227), and no
  `openssl` command and no Python package that signs (the plan's 3.1,
  item 11). Its roles are the table `ROLES` of
  `mvp/tools/lock/tool-lock.py`.

### 2.2 The trial's record

The trial ran on 2026-12-15, the first of its three active days, under
the plan's rule 5, in a clone of the public line at `04c263d3` that it
left unchanged. It built every image of both toolchains once (2 minutes
4 seconds), made five emulator runs, and took about 32 minutes from its
start to its record. Every key and store that it made was deleted at
its end, and a listing shows the store's directory empty
(`logs/t8-destruction-listing.txt`): the files were deleted, and no
secure erasure is claimed. Its outcomes are facts
about the trial under its conditions. Its row was `anchor`, GCC, on the
k3-like machine under plain PMP, boundary-on: run class `complete`,
sequence `v3`, its log the fullest (15 records, R2 kept).

**The plan's rule 5: each of its four items shown.**

- **A signature by the chosen implementation.** `/usr/bin/openssl`,
  package `openssl-1:3.5.9-1.fc44`, the version of the closure's
  `openssl-libs` (its SHA-256 `b96850e2…`). Signing by `openssl dgst
  -sha256 -sign KEY -out SIG TBS`; verifying by `openssl dgst -sha256
  -verify PUB -keyform DER -signature SIG TBS`, accepted on its exact
  success line alone. TBS is COSE's `Sig_structure`. The trial's code
  converted `openssl`'s DER signatures into RFC 9053's fixed-width form
  and back, for 2,000 signatures and the crafted cases (leading zeros,
  the high bit, r or s zero or not below the order, lengths of 63 and 65
  bytes, DER integers not minimal, negative, of a long length form, or
  with trailing bytes), and never read a private key: `openssl` read it
  by its path. About 1.7 ms a signature and 1.5 ms a verification. The
  tool accepted (r, n - s) over the same bytes, a second valid signature
  that the key never made.
- **A published COSE vector, both ways.** RFC 9052's Appendix C.2.1, a
  COSE_Sign1 with ES256 and key "11" on P-256. Its bytes decoded to its
  parts, whose `Sig_structure` equals the published one, and its
  signature checked; its parts encoded to its 98 bytes exactly;
  `openssl` signed it again with the published key, and the result
  differed in the signature alone and checked; the working group's six
  published negative vectors were each refused. RFC 9864 gives no
  COSE_Sign1 vector with ESP256 (-9), and none of the working group's
  examples that the trial examined uses it. The vector was checked in a
  mode that admits -7 with a P-256 key, and the same bytes given as a
  report were refused.
- **The count across a root killed between its reservation and its
  launch.** After the reservation was durable, the root, given a hold,
  printed the count and stopped itself, and the driver killed it there.
  The killed root had started no child and made no run directory; a
  second root started while it held the lock was refused at once; the
  same challenge delivered again was refused by the journal; after its
  cancellation, the next challenge reserved count 2, which was signed,
  and the verifier moved its mark from 0 to 2. A trace of the launch
  showed the journal's `fsync`, the count record's `fsync` and `rename`,
  and the directory's `fsync` before the first child's `execve`.
- **The emulator's read.** At the run's end, after the monitor's SBI
  shutdown had stopped the machine, the unchanged oracle saved the five
  ranges that the enrolled reference names for stream 0. Each save's
  SHA-256 equalled the record of its range rebuilt from the console log,
  whose page digest the report binds, and the build's:

| Object | Base | Length | SHA-256 |
| --- | --- | --- | --- |
| `monitor-text` | `0x102000000` | `0xc000` | `4fbc2fdc0bccc472…` |
| `monitor-rodata` | `0x10200c000` | `0x3000` | `7fb859a45d2fa2c7…` |
| `monitor-input` | `0x10200f000` | `0x1000` | `c5b3210b3cb4551a…` |
| `mvp-text` | `0x102068000` | `0x18000` | `358a98ffe802f1dc…` |
| `mvp-rodata` | `0x102080000` | `0x2000` | `08fb797aebbc2490…` |

**The end to end.** One launch took 8.29 to 9.47 s from the
reservation to the signature: the reservation 18.5 ms with its `fsync`s,
the copies and their checks 0.02 s, the emulator 7.49 to 8.99 s, the
checker 0.165 s, the root's replay and the read's comparison 1 to 3 ms,
the signature 4.8 to 28.7 ms. The root's six commands equalled the
harness's in interpreter, flags, and arguments, the copies' paths and
the read's saves aside: the boundary gate, the words file, the oracle
around the emulator, the checker (`python3 -B`, as `run-qemu.sh` runs
it), the oracle's result, and the boundary judge. It did not run the
harness's suite machinery: the firmware's pin check (enrolment checked
the firmware against the lock's pin instead), the attempts and their
retries, and the summary. The report was 1,340 bytes (its SHA-256
`44db2e08…`): the protected header `{1: -9, 4: kid}`, the claims 10,
263, 265, and two of its own, for the reporter and the target. The
verifier passed it in 24 recorded steps, 0.2 s in all, 9.6 s after its
challenge. A second launch gave a report that differed from the first
only in the nonce, the count, the capture's digest, and the signature.

**The negative cases.** The case driver gave 41 passing lines on copies
of the runs' records, with no emulator run, in 8 s: two of them its
passing controls and one the appraisal-only launch's
(`logs/t7c-cases.txt`). It gave 17 of the store, in 2 s, its controls and
its observations of the recovery among them (`logs/t4-store.txt`). The
run of `self-report-flip` was launched by the root in an appraisal-only
mode with no signing path. The table is an inventory of what the cases
broke, by component, not a sum of the driver's lines; each was refused
as declared, beside its passing pair:

| Component | Cases | What they broke |
| --- | --- | --- |
| The verifier, signed reports | 13 | another nonce; a report given again, with and without a new challenge; a count equal to the mark; a key not enrolled; the algorithm -7; another build's artifact; a capture unlike its digest; a register that the capture does not give; `self-report-flip`'s run, under its own name and under `anchor`'s; a late report; a build below its floor |
| The verifier, envelopes | 10 | a bit flipped in the signature, a claim, and the protected header; a duplicate label; an oversized envelope; a head not the shortest; an indefinite length; an unknown critical header; the six published negative vectors; the published vector as a report |
| The root | 8 | a truncated run; a terminal line unlike the barrier's; a second block; a record's digest changed; a look-alike line in a VS domain's stream; a range missing from the read; a range read short; `self-report-flip`'s read |
| The store | 7 | the kill; two at once; a challenge twice; the count record missing, partial, out of step, and exhausted |
| The release | 3 | outside a launch's transaction; a blob of minimum version 2; `self-report-flip`'s values |

The look-alike line in VS domain 1's stream was refused by the checker:
by its rule against a marker inside a VS domain's line, by its 256-byte
limit on such a line, and by `BE_MVP:13`'s count. The root's own replay
never saw it: it reads hart 0's unprefixed lines alone.

**Costs.** The trial's programs came to 1,567 lines of code (the CBOR
subset 131, COSE and the `openssl` calls 179, the replay 153, the store
110, the root 472, the verifier 301, the rows and durable writes 117,
its key guard 104) and its drivers and cases to 1,364. The codec and
the replay needed the standard library of the lock's Python 3.14.10
alone.

**What bears on a decision.** The checker as the harness runs it
(`python3 -B`) opens the account's user site directory before it runs
(4.1). The trial kept one challenge for its whole verifier store (4.2).
A change of the root's code moved its identification, and the verifier
refused until the root was enrolled again (4.10). A crash between the
journal's append and the count record's rename would leave them out of
step; the trial showed the refusal of that state, not the crash (4.7).
The accepted log module's rebuild of the log profile's example lines
alone gives one finding, the terminal line's place, since those lines
hold no `BE_MVP:14`; its page's bytes equal the root's.

### 2.3 What the emulator shows, and what no run shows

- The emulator runs without `-icount`, and its oracle reads the machine
  only once it has stopped, with its status the same before and after
  the reads. What it reads is the emulator's view, trusted with the
  workstation.
- The read shows the monitor's text and read-only data equal to the
  build's at the stopped moment alone: not that they were the same
  throughout the run, nor which instructions ran.
- A process killed at a point shows what was durable at that point. The
  checks do not test durability against a loss of power, which the
  `fsync`s address.
- No line shows the register memory after the barrier: the report says
  what the log said at the barrier, in a run that then ended as
  declared.
- Nothing runs on a board.

## 3. The requirements, and where each is met

None is named as one that the design cannot meet.

| Requirement | Where it is met |
| --- | --- |
| M21-R1, no monitor change | 4.1 (the harness's files run unchanged), 7.2 (the changes by file), 6 (the tool lock's one change) |
| M21-R2, one challenge, one launch | 4.2 (the challenge), 4.7 (the reservation), 4.1 (the launch and the console) |
| M21-R3, when the root signs | 4.5 (eligibility, the run's end, the checker, the whole pass rule) |
| M21-R4, its own registers | 4.5 (the replay against both registers lines) |
| M21-R5, the report's binding | 4.3 (the claims) |
| M21-R6, freshness and replay | 4.2 (one challenge for each root, the clock, the mark) |
| M21-R7, the appraisal | 4.2 and 4.3 (the order of the verifier's steps, and its verdicts) |
| M21-R8, key custody | 4.4 (the key's making), 4.7 (the store), 4.10 (the evidence context), 4.8 (the scan) |
| M21-R9, the counters | 4.7 |
| M21-R10, sealed storage | 4.7 (the blob and its release) |
| M21-R11, the checks | 4.8 and 5.3 |
| M21-R12, the claim | 5.5 |

## 4. The decisions, item by item

Each subsection takes one of the plan's fourteen items (its section 7),
in order, with its decision and its reason. Items 11 and 14 are given in
full in sections 5 and 7.

### 4.1 The programs (item 1)

**The decision.**

- **Language and place.** Python 3.14, the tool lock's `python3`, with
  its standard library alone; each program runs as `python3 -I -B`.
  Three new files under `mvp/tools/`: `lab-root.py`, the root;
  `report-verifier.py`, the verifier; and `launch_report.py`, the module
  that both load by its path, as `check-capture.py` loads its log
  module: the CBOR subset, COSE_Sign1 and the calls of `openssl`, the
  conversion of signatures, the claims' schema, the stores' locks and
  durable writes, and the replay. Each program has `--self-test
  --scratch DIR`, as the project's tools do.
- **Commands.** `./mvp/mvp lab-root COMMAND` and `./mvp/mvp
  report-verifier COMMAND` run the programs, and pass them only
  `VAR=VALUE` settings that they name, as the board tools' commands do.
  The commands are 4.10's.
- **Stores.** Each program's store is the directory that its caller
  names in `BE_LAB_ROOT_STORE` or `BE_REPORT_VERIFIER_STORE`. There is
  no default. Each program's `provision` makes its store, live or, with
  its test option, a test store, and records which in the store's
  `context.json`; every other command refuses a directory that
  `provision` did not make. Before any use, each command checks:
  - the path: absolute, with no link in it, the directory the caller's
    own and of mode 0700, and neither program's store inside the
    other's; and, for a live store, outside every repository: no
    directory from the store up holds a `.git` entry or is a bare
    repository (`HEAD`, `objects`, and `refs` together);
  - each file of the store: a regular file, the caller's own, of the
    mode that its role sets (0600 for the key and each state file),
    opened with no link followed; the lock's file made once, by
    `provision`, and never replaced, so that every command takes the
    lock on one file while the state files beside it are renamed;
  - the kind: a live store holds no test settings (below), and a test
    store is what the checks make in their build directory (the plan's
    5.6). Only a test store admits a test-only path.
- **Test settings.** A test store may hold one file,
  `test-settings.json`, which alone turns on each test-only behaviour of
  4.8: the holds, the appraisal-only launch, a stand-in emulator, an
  offset of the verifier's clock, a small maximum of the count, and a
  repeated draw of a nonce. Each program reads it from its own store
  alone, and refuses a live store that holds it.
- **A launcher of its own.** The root makes, for its row, exactly the
  six commands that `mvp/tests/run-qemu.sh` makes for that row: the
  boundary gate and the words file (`check-boundary.py gate` and
  `words`, the words file with 4.6's saves as an extra), the oracle
  around the emulator (`qemu_oracle.py run`), the capture checker
  (`check-capture.py`), the oracle's result, and the boundary judge
  (`check-boundary.py check`). Each tool runs from the tree, unchanged,
  checked by its SHA-256 against the root's identification (4.10) before
  each launch. The emulator's command line is the harness's for the row:
  the `virt` machine with its interrupt controller, eight harts, 8 GiB,
  the firmware by `-bios`, the boot ELF by `-kernel`, the firmware's
  device tree by `-dtb`, and the serial console into a file; the oracle
  adds its control channel and `-no-shutdown`.
- **The run directory.** For each launch the root makes a directory of
  mode 0700 in its store, `runs/<count>`, and copies into it each
  enrolled artifact and appraisal input at its path relative to the
  build root, reading each source once and checking the copy's SHA-256
  against its enrolment; the harness's argument lists then hold with the
  build root alone changed. What is read from elsewhere is the
  inventory's, below.
- **The inventory, by role.** What the programs run and read, how each
  is checked before its use, and where it is read from (`run-qemu.sh`,
  lines 755 to 791, 1442 to 1447, 1494 to 1520, and 1697 to 1740;
  `log_module.py`, 1306 and 1368 to 1388):

| Role | Run or read by | Checked before use | Read from |
| --- | --- | --- | --- |
| The interpreter, `python3` | each accepted tool, at both programs | the tool lock's role: its path and SHA-256 | the lock's path |
| `openssl` | both programs | the lock's role (section 6) | the lock's path |
| The emulator | the oracle, at the root | the lock's `qemu` role | the lock's path |
| The lock's `nm` | the boundary gate and judge, on the firmware's ELF | the lock's role | the lock's path |
| The tool lock's file | both programs, for the roles above | its SHA-256 in the build's descriptor (4.7) | the tree |
| The checker and its log module | both programs | each file's SHA-256 against the tool's identification (4.10) | the tree, unchanged |
| The oracle and the boundary judge | the root | as the checker | the tree, unchanged |
| The scenario's `scenario.json`, `mvp/tools/policy-check.py`, and `mvp/src/mvp-layout.h` | the checker, by its own paths | each SHA-256 in the descriptor; the scenario's also against the expectation, by the checker | the tree |
| `mvp/src/mvp-boundary.h` and the layout header | the boundary gate and judge | each SHA-256 in the descriptor | the tree |
| The boot ELF, the firmware's binary, ELF, and device tree | the emulator, the gate, and the judge | each copy against the enrolment | the private copy |
| The expectation and the reference manifest | the checker, the gate, the judge, and the root's replay and read | each copy against the enrolment | the private copy |
| The measured inputs, the guest's Image and device tree | the checker | each copy against the enrolment | the private copy |
| The PMP tables and the authority report | the boundary judge | each copy against the enrolment | the private copy |

  The tree's files are read where the accepted tools read them by their
  own paths, which the build does not change; each is held to its digest
  before the tool runs. The verifier reads the checker's inputs alone,
  from its own private copy (4.2).
- **The console.** The emulator's serial output goes into a file that
  the root creates empty (`O_EXCL`) in the run directory before the
  emulator starts; the root reads it whole after the run.
- **One attempt.** A challenge drives one launch, never a retry: the
  harness's attempts, retries, and margins do not apply (M21-R2).
- **The environment.** Every child runs with the wrapper's clean
  environment (`PATH=/usr/bin`, `LC_ALL=C`, `LANG=C`, `SHELL=/bin/bash`,
  `HOME`) and stdin from `/dev/null`. The private key's bytes never
  enter the root's own process: `openssl` reads the key by its path.
- **The accepted tools, run isolated.** The root and the verifier run
  every accepted tool as `python3 -I -B`, the checker among them, where
  the harness runs the checker with `-B` alone (`run-qemu.sh`, the
  checker's call). A row of the checks judges the same captures both
  ways, the end to end's and each mutated one, and requires the two
  results equal byte for byte.
- **The drift check.** For each row of the root's table (4.5), a row of
  the checks runs `run-qemu.sh` on that row alone, by the harness's own
  selector for it (`anchor/gcc/k3-like` and its kin; its `wanted()`),
  with its defaults but `BE_MVP_QEMU_ATTEMPTS=1`, one attempt, and with
  two recording stand-ins, which the harness's own `QEMU` and `PYTHON`
  settings name (`run-qemu.sh`, its `qemu=` and `python=`): each
  appends its argument list to a file and runs the real program. From
  those lists it takes the six calls of the roles above and the
  emulator's final argument list, and requires each equal to the root's
  for the row, but for the private copy's paths, the words file's
  extra, and the checker's `-I`. The harness's other calls (its inline
  read of a result's field, and the pin check of its firmware) are not
  compared.

**Why.** The five files that the root runs are pinned 25 times, in 21
rows of the claim ledger (2.1). A mode of the harness would change
`run-qemu.sh`, pinned in five of them, and would still have to pass the
read's saves for a row that passes none today. The trial's launcher was
150 lines, and its commands equalled the harness's. What a launcher of
its own risks is drift from the harness, which the drift check catches
at every `check`. Isolation removes the account's user site directory
and the `PYTHON*` variables from the process on whose verdict the root
signs; it does not stop the system site's `.pth` files, which come with
the operating system's packages, trusted with the workstation. The
plan's 5.2 fixes the emulator's command line, not the interpreter's
flags that the root uses: section 8 names this reading. A store's
checks are a path's, not a name's: a link, a bare repository, or the
other program's store would pass a lexical test of `.git` alone.

### 4.2 The protocol's messages and records (item 2)

**The decision.**

- **The challenge.** The verifier's `challenge` writes a JSON file that
  the root reads. Its frame is its format (`be-launch-challenge-1`) and
  the root's key identifier; it carries the build and the nonce, and
  nothing else: the build's name, its version, and the SHA-256 of its
  descriptor (4.7); and 32 bytes from the kernel's random source
  (`os.urandom`), drawn for that challenge alone, under the store's
  lock, and drawn again if their SHA-256 is one that the store holds as
  consumed or outstanding. The root refuses a challenge with any other
  field, before its reservation: a challenge asks for no release and
  names no file. The verifier's store records the challenge with the
  boot's identifier (`/proc/sys/kernel/random/boot_id`), the boot-time
  clock (`CLOCK_BOOTTIME`, in nanoseconds), and the wall time in UTC,
  which is for the reader alone. The challenge is not signed: a forged
  one can make the root launch and use up a count, and its report is
  refused (Revision 8, R8.4).
- **One challenge outstanding for each enrolled root,** as M21-R6 has
  it: `challenge` refuses while one is outstanding for that root. The
  trial kept one for its whole store, a simplification of its own.
- **The time limit.** 600 s by default, set for each root at its
  enrolment: a policy of its own. The run's own limits, the oracle's 300
  s with 10 s of grace (`run-qemu.sh`, 796 and 797), are headroom within
  it, not a bound on the whole transaction, which also copies, checks,
  and signs; a launch took 8.3 to 9.5 s in the trial. Each command reads
  the verifier's clock once, under the lock, as it begins: the boot's
  identifier and the boot-time clock. A challenge has expired when it is
  of another boot, or when its age, that reading less the challenge's,
  is below 0 or above the limit. A test store's settings may add an
  offset to the reading, so that the cases at the boundary wait for
  nothing (5.3).
- **Expiry and cancellation.** Each command that locks the verifier's
  store first ends each expired challenge. A launch that ends without a
  report (a refusal, a refused boot, a process ended by a signal) leaves
  its challenge outstanding until it expires, or until the trusted local
  caller that ran the launch runs `cancel`, which names the root's key
  identifier and the nonce: it ends that root's outstanding challenge
  only if its nonce is the one named, so that a stale cancellation
  cannot end a newer challenge. Each ending consumes the nonce, leaves
  the mark, and is recorded.
- **The verifier's state, one rule.** Each command that reads or writes
  the verifier's state (`provision`, `enrol-root`, `update-root`,
  `retire-root`, `enrol-build`, `retire-build`, `challenge`, `cancel`,
  `appraise`, and `status`) holds the store's lock, exclusive and
  non-blocking, for the whole command; a second command meanwhile is
  refused, the store being busy, and changes nothing. A new state is
  durable before anything of it leaves the program: no challenge file,
  verdict, or exit status before the state is written as a new file,
  `fsync`ed, renamed over the old one, and the directory `fsync`ed. The
  state records each appraisal's number and verdict, so that a crash
  between the durable step and the verdict's file leaves the verdict in
  the state, which `status` shows. A test store's settings may hold the
  verifier at three points: once its private copies are made and before
  its first step (below), and just before and just after its durable
  step, so that a check's change or signal lands at each with
  certainty.
- **The root's records.** In the run directory, private: `report.cose`;
  the capture, `console.log`; the oracle's record and its saves; each
  command's raw arguments; and `appraisal.json`, each check as it is
  made, with its result and its reason, whatever the verdict. `export`
  writes a run's public records to a directory that its caller names,
  outside the store, and nothing else: the report; the capture; the
  oracle's record, which holds no host path or time (2.1);
  `commands.json`, a projection of the commands, each with its role,
  its arguments with every path written as its role's token
  (`<run>/console.log`, `<copy>/be-mvp-boot.elf`), its exit status,
  and its time; and `appraisal.json`, whose reasons give each path as
  its token too. Before it writes, `export` scans every byte that it
  would write for the store's path, as given and as resolved, and for
  each blob's bytes, and refuses on a match; a refusal's detail names a
  role, never a path. The saves and the raw arguments stay in the store.
- **The verifier's appraisal.** `appraise` takes a report, the capture,
  the run's exported records, and a build directory that its caller
  names. It first copies each of them, and each appraisal input that
  the build directory gives for the build's roles (4.1's inventory),
  into a private work directory in its store, `work/<n>/`, reading each
  source once, as a regular file within a size limit, and checks each
  copy at its step: the capture against the report's digest of it (step
  6), and each input against the enrolment before the checker runs
  (step 7). Every later step reads the copies alone, and
  the checker runs on them, its build root the copy's. Then, in order,
  each step with a reason of its own:
  1. **The preflight**, which changes no state: the envelope's size,
     its strict decoding and the exact shape of its headers (4.3), the
     key identifier naming an enrolled key that is not retired, and a
     challenge outstanding for that key.
  2. **The signature**, by `openssl` under that key's checked public
     key (4.4).
  3. **The policy:** the claims of the profile's closed schema, each
     that it requires and no other (4.3); the profile's identifier; the
     algorithm, ESP256; the origin; `dbgstat` 0; the reporter's key
     identifier equal to the protected header's; and a tool's
     identification that the key's enrolment accepts.
  4. **Freshness:** the nonce the outstanding challenge's; the time
     (above); and the count above the mark.
  5. **The build:** the report's name, version, and descriptor the
     challenge's; the build authorized for that key, not retired, and at
     or above its floor (4.7); and the report's artifacts and machine's
     options equal to its enrolment's.
  6. **The capture:** its SHA-256 the report's.
  7. **The log against the report:** the checker, run once and isolated
     (4.1), writes the log's export (`log.json`) only when the log
     rebuilds with no finding (`log_module.py`, 1550 to 1556), so a log
     that does not rebuild fails here. The page that the accepted log
     module's `encode()` makes from the export, and the registers that
     its `replay()` gives, must each equal the report's, the module
     imported from the tree unchanged.
  8. **Each record against the reference:** the same run's findings,
     `self-report differs` among them, each a refusal; the checker's
     verdict passes with no finding.
  9. **The read** (4.6).
- **What a refusal changes.** A message refused at the preflight or at
  the signature is no report of that root, and changes no state: a
  holder of records cannot end a root's challenge with a forgery
  (Revision 8, R8.4, and its reading of I59 (c)); section 8 names this
  reading. A refusal at a later step is the refusal of a report whose
  signature verified under the enrolled key: it ends the challenge,
  consumes its nonce, and leaves the mark. A report that passes every
  step is accepted: its nonce consumed and the mark advanced to its
  count, in one durable step.
- **The verifier's verdicts.** `verdicts/<n>.json` for each appraisal:
  each step, in order, with its result and its reason, and the verdict;
  written once the state that records the verdict is durable.
- **The durable step.** The verifier keeps one state file for each
  enrolled key: its mark, its outstanding challenge, the SHA-256 of each
  nonce that it has consumed, its appraisals' numbers and verdicts, and
  whether it is retired. So an acceptance consumes the nonce and
  advances the mark in one rename.
- **Replay** is refused by the nonce and the count alone, never by a
  digest of a report: the signing tool accepted (r, n - s) beside (r, s)
  in the trial (2.2), and whether a signer draws a new random value for
  each signature is its implementation's (RFC 9053, 2.1.1).

**Why.** The plan fixes the roles and the rules (M21-R2, M21-R6, M21-R7,
its 5.2). The preflight reads what must be read before any state can be
found (the key identifier lies inside the envelope), and the plan's
order follows it. A clock that a message cannot set, and that a
wall-clock change cannot move, is the boot-time clock within one boot;
a reboot ends every outstanding challenge, which costs a challenge and
nothing else. A lock held for each whole command makes the command's
reads and writes one transaction, which a rename alone does not: two
appraisals of one report could each find its challenge outstanding.
Copies read once make the bytes appraised the bytes checked, whatever
happens at the given paths. JSON keeps the unsigned records readable by
people and by the evidence tools, as the project's other records are;
the report alone is CBOR.

### 4.3 The report's encoding (item 3)

**The decision.**

- **The profile.** A profile of the project's own, version 1, named by
  the URI `urn:uuid:45689f53-eb2e-4101-bc32-fcd3a5d3b8b5` in the claim
  `eat_profile` (265; RFC 9711, 4.3.2), minted once for this version.
  Its page, `mvp/docs/launch-report-profile.md` (M21-3), holds the table
  of versions and the claims' definitions; a later version takes a new
  UUID. It is a full profile in RFC 9711's sense (6.2): one algorithm,
  the key named by its identifier, freshness by the nonce. It does not
  claim the constrained-device standard profile (RFC 9711, 6.4), whose
  claims it exceeds and whose algorithms it narrows to one.
- **The CBOR subset.** RFC 8949's core deterministic encoding (its
  4.2.1): the shortest heads, definite lengths, and each map's keys in
  the bytewise order of their encodings; and RFC 9052's restrictions
  (its section 9), no label twice in a map. Integers, byte strings,
  text strings, arrays, and maps alone; the tag 18 at the top alone.
  The decoder refuses a float, a simple value, another tag, an
  indefinite length, a head not the shortest, a key twice or out of
  order, text that is not UTF-8, trailing bytes, more than 16 KiB, more
  than 8 levels, and more than 64 items in one array or map.
- **The envelope.** COSE_Sign1, tag 18 (RFC 9052): the protected header
  exactly `{1: -9, 4: kid}`, ESP256 (RFC 9864) and the key identifier;
  the unprotected header empty; the payload embedded; the signature over
  `Sig_structure`, `["Signature1", protected, h'', payload]`, in RFC
  9053's fixed-width form, r then s, 32 bytes each (its 2.1). Any other
  header, `crit` among them, is refused.
- **The key identifier.** The SHA-256 of the root's public key, its
  SubjectPublicKeyInfo in DER as 4.4 checks it: 32 bytes.
- **The schema.** The claims are a closed, typed map, which the
  profile's page, `mvp/docs/launch-report-profile.md`, gives field by
  field (M21-3b; the build's review reads it): every key that the page
  names and no other; every digest a byte string of 32 bytes; every
  count, version, and length an unsigned integer within the page's
  bound; every name a text within the page's alphabet and length; the
  registers an array of four digests, `r0` to `r3`; the read an array
  of maps in the reference's order of its ranges; and the reporter's
  key identifier equal to the protected header's. Each rule has one
  refusal of its own. The root signs, and the verifier reads, by that
  one schema, in the shared module (4.1). What is enrolled and never
  carried: the public key, the accepted tool identifications, each
  build's descriptor with its reference manifest and appraisal inputs,
  the floors, and the blobs' policies.
- **The claims.**

| Key | The claim | Its value |
| --- | --- | --- |
| 10 | `nonce` (RFC 9711, 4.1) | the challenge's 32 bytes |
| 263 | `dbgstat` (4.2.9) | 0 (enabled): under emulation the workstation can read and alter the machine at will |
| 265 | `eat_profile` (4.3.2) | the profile's URI |
| -65537 | the reporter (a key for private use, RFC 8392, 9.1.1) | a map: 1, the key identifier; 2, the tool's name, `be-lab-root`; 3, its version; 4, its identification of itself (4.10), which its place in the reporter's claim marks as its own report; 5, the origin, `emulation` |
| -65538 | the target | a map, below |

The target's map, each key at its own level:

| Key | Its value |
| --- | --- |
| 1 | the launch-attempt count |
| 2 | the build: an array of its name, its version, and its descriptor's SHA-256 (4.7) |
| 3 | the artifacts: a map of SHA-256s, whose keys are the boot ELF (1), the firmware (2), the firmware's device tree (3), and the emulator (4) |
| 4 | the machine's options: the emulator's arguments, each path given as its role's token |
| 5 | the page's SHA-256 |
| 6 | the four registers |
| 7 | the capture's SHA-256 |
| 8 | the read: an array, for each range its object, base, length, and SHA-256 |

- **Not `bootcount`.** The count is the profile's own (the target's
  1), since `bootcount` (267) would count the target's boots, and the
  root counts its launch attempts.
- **Not RFC 10013's measured components.** The target's values are
  claims of the profile's own: the design declines RFC 10013's
  measured-component form (its 4.3 and 4.4) for them. The report's
  subject is a launch that the root observed, the log's records are
  bound by the page's digest, and no reader of the standard form exists
  in the project. The form is left (4.13).
- **The published vector.** The COSE layer's self-test checks RFC 9052's
  Appendix C.2.1 both ways (2.2) in a vector mode, which admits ES256
  (-7) with a P-256 key and which only the self-test reaches, by an
  argument that the report's path never passes; it checks the published
  key by 4.4's rule for a P-256 key, and admits no envelope as a report.
  The report's path admits -9 alone, and the vector given as a report is
  refused. Section 8 names this reading of the plan's 5.3 ("accepts one
  algorithm alone") beside its 5.6 ("a published COSE vector, which it
  must verify").

**Why.** The plan's 5.3 fixes the envelope, the algorithm, the claims'
kinds, and the profile of the project's own. A full profile must let a
complying receiver decode, verify, and check the freshness of every
complying report (RFC 9711, 6.2): the closed schema is what makes it
full, and the profile's page what states it. A UUID needs no authority
to mint, and the profile's page maps it to its version; a URI naming
the public repository would put its locator in pages that the
documentation check guards, and the examples' namespace is kept for
documentation. The trial carried its report in this form, 1,340 bytes.

### 4.4 The signing implementation (item 4)

**The decision.** Fedora 44's `openssl` command, `/usr/bin/openssl`, at
the version of the closure's `openssl-libs`, `1:3.5.9-1.fc44` (the
plan's Q4). It joins the tool lock as one role (section 6).

- **The key.** `provision` makes it under umask 077 by `openssl genpkey
  -algorithm EC -pkeyopt ec_paramgen_curve:P-256 -pkeyopt
  ec_param_enc:named_curve -out key.pem`, which prints nothing, and its
  public key by `openssl pkey -in key.pem -pubout -outform DER -out
  pub.der`.
- **The public key's check.** At each enrolment and at each use, each
  program checks the public key's bytes: a SubjectPublicKeyInfo in DER
  of exactly 91 bytes, the fixed 26-byte prefix of an EC key on P-256
  (`id-ecPublicKey`, `prime256v1`) and an uncompressed point of 65
  bytes; and the locked `openssl` accepting it (`openssl pkey -pubin
  -inform DER -pubcheck -noout`, which checks the point against its
  curve). Any other bytes are refused: a key of another curve or type,
  bytes after the key, a compressed point, explicit parameters. The key
  identifier is the SHA-256 of the checked bytes, and `openssl` verifies
  under that same file. The project does no curve arithmetic of its own
  (RFC 9053, 2.1, and RFC 9864, 2.1: ESP256 is P-256's).
- **Signing and checking.** `openssl dgst -sha256 -sign key.pem -out
  SIG TBS`, and `openssl dgst -sha256 -verify pub.der -keyform DER
  -signature SIG TBS`, taken as success only on its exit status 0 and
  its exact one line of success; TBS is the `Sig_structure`.
- **The conversion.** The project's code turns `openssl`'s DER signature
  into the fixed-width form and back. It refuses r or s zero or not
  below the curve's order, an integer that is not minimal or is
  negative, a long length form, a sequence whose length is not its
  contents', trailing bytes, and a fixed-width form of any length but
  64.

**Why.** The plan's rule 9 asks for a mature, maintained signer and
never the project's own; the closure already holds the library. The
trial signed and checked with it about 2 ms a call. Q4's alternative,
`python3-cryptography`, would add a package and a closure larger than
the one command.

### 4.5 The root's appraisal (item 5)

**The decision.**

- **What may be enrolled.** A build whose enrolled reference declares
  the run class `complete` with the sequence `v1`, `v2`, or `v3` (a
  scenario with Linux guests; the log profile, 3.1 and 3.2), plain, on a
  row of the root's table, with the firmware at the lock's
  `MVP_PIN_FIRMWARE_BIN_SHA256` and the emulator at the lock's
  `qemu` role. The table's rows are those of `two-guests`, `te-poc`, and
  `anchor`, each with GCC and with Clang, on the `k3-like` machine under
  plain PMP, boundary-on, so that the root gives every artifact of
  M21-R5, the firmware's device tree among them. The reference must keep
  R2 and name a nonempty set of stream-0 ranges: with R2 dropped it
  names none (`mvp/tools/gen-reference.py`, 404), and enrolment refuses
  it, as the appraisal refuses a reference that names none. A shell
  image waits for typing, which M21 never does, and is on no row; a
  later scenario joins the table by a change of the root, with its drift
  check.
- **The steps, in one order.** After the run the root takes each step
  in turn; the first that fails ends the challenge with no report, and
  `appraisal.json` records it:
  1. **The oracle's record,** which the root reads itself, fresh from
     its own run directory, never from a published record: its schema,
     its verdict PASS, its end `guest-shutdown` (the monitor's SBI
     shutdown), the machine's status the same before and after the reads
     and stopped, and the emulator's exit `0x00000000` (2.1).
  2. **The run's end,** as the run class declares it: hart 0's terminal
     line `BE_MVP:14`, with the terminal `:20` line immediately before
     it (the log profile, 3.2 and 4.5).
  3. **The checker,** with the harness's arguments for the row, on the
     run directory's copies, with the enrolled expectation and
     reference, isolated (4.1). It must pass with no finding, so
     `self-report differs` refuses; it requires the whole sequence
     closed and each VS domain's `BE_MVP:06 LAUNCH`.
  4. **The boundary judge,** as the harness requires of a boundary-on
     row.
  5. **The root's own replay.** It takes hart 0's unprefixed
     `BE_MVP:19` and `BE_MVP:20` lines by the log profile's forms (4.2
     to 4.4), rebuilds the page by 2.2 and 2.3, and replays the
     registers by 2.6; they must equal the barrier's line and the
     terminal one. Its self-test rebuilds the profile's test vector
     (2.10).
  6. **The read** (4.6).

  A case's first stop is the first step that it fails (5.3). The
  replay's own refusal is shown apart, by a case that holds the
  checker's passing verdict fixed (4.8).
- **The log profile's 4.6, rule by rule.**

| The rule of 4.6 | Refused by |
| --- | --- |
| Lines from hart 0's unprefixed stream alone; a `:19` or `:20` text in a VS domain's stream is that VS domain's line | the checker, by its acceptance; the root filters, reading no other line, which refuses nothing |
| A line with text before its tag | the checker; the root reads a line only when its tag opens it, and so filters such a line |
| A line that does not match its form exactly, or a decimal wider than its field | both |
| More than one block; a block not contiguous; a header line that does not open it; a record line outside it | both |
| A `seq` not the line's place; a number of record lines other than `count` | both |
| A `magic`, `version`, `hlen`, `rlen`, `capacity`, `alg`, `dlen`, or `producer` other than the profile's | both |
| A name or a number outside its enumeration; a record outside its object's row; a nonzero `expected` but in the close | the checker; the root's rebuild refuses an unknown name |
| An `srec` other than the number of earlier records of its stream | the checker |
| A state at odds with the records (`closed` without the close last, a close whose `expected` is not `count`, `overflow` with another count) | both: the root requires `closed`, the close last, and its `expected` equal to `count` |
| A header `config` unlike the `configuration-identity` record's digest, or nonzero beside `policy-absent`, or both or neither of those records | the checker |
| A barrier's `:20` where the log is not closed or not right after the block; a terminal `:20` without the barrier's or not right before hart 0's terminal line; more than one of either; `ticks` misplaced | both |
| A printed `:20` value unlike the replay | both: the checker labels its replay `unprotected`; the root's replay decides I57 |

The root's replay checks again each rule marked "both"; the rest are
the checker's alone, and the root signs only after the checker's pass
(step 3).

- **The look-alike line.** A `BE_MVP:19` text in a VS domain's stream is
  that VS domain's line by 4.6's first rule; the checker refuses the run
  by its rule against a marker inside a VS domain's line, its 256-byte
  limit on such a line, and `BE_MVP:13`'s count (2.2). The root's
  replay never reads it.
- **Any failure** ends the root's part with no report, after
  `appraisal.json` records it; the caller then cancels the challenge at
  the verifier by its nonce, or it expires (4.2).
- **`self-report-flip`.** Its run class is `self-report-flip`, which
  the root's ordinary enrolment refuses, before any reservation. The
  checks still need its run (5.3): a test store alone admits it, for an
  appraisal-only launch that runs every step above, records the
  checker's declared finding and the read's difference, and has no call
  of the signing function or of the release in its path (4.8).

**Why.** M21-R3 and M21-R4 fix what the root requires; the harness's
own pass rule for the row adds the oracle's result and the boundary
judge, which cost about 0.4 s and depart from nothing. The root's replay
is its own reading of the profile, apart from the checker's, so that a
fault in one is not hidden by the other; the trial's replay refused the
same mutated runs as the checker did, but the look-alike line, which it
never reads.

### 4.6 The emulator's read (item 6)

**The decision.**

- **The ranges.** The enrolled reference manifest's `ranges` entries
  whose source is the boot image and which name no VS domain: five today
  (2.2), fixed by the monitor's link script, `mvp/src/mvp-monitor.lds`,
  each 4 KiB aligned. Never an address that the log gives. A reference
  that names none is refused at enrolment and at the appraisal (4.5).
- **When.** The root's words file carries one save for each range, as
  an extra that `check-boundary.py words --extra` merges. The oracle
  makes the saves by its `pmemsave` command after its own reads, while
  the machine is stopped after the monitor's SBI shutdown, and its
  record lists each save (2.1). Neither tool changes.
- **The comparison,** by the root's own code, on the oracle's fresh
  record in its run directory: the record's saves are exactly one entry
  for each range and no other, each matched by its name, with its
  address the range's base, its length the range's, and its file the
  name that the oracle gives that save beside the record; the file
  itself, read once by the root, has the range's length; and the root's
  own SHA-256 of it equals the record of that range rebuilt from the
  console log, whose page digest the report binds (its base, length,
  and digest, from the root's replay), and the reference's digest, the
  build's. The digest that the oracle's record states is not taken for
  the file's. The report binds each range's object, base, length, and
  digest (4.3).
- **Refused:** a range with no save; an entry that names no range, or a
  second for one; an address or a length unlike the range's; a file
  absent, short, or long; and a digest unlike the log's or the build's.
- **At the verifier:** the report's read names each of the reference's
  stream-0 ranges, in its order, at its base and length, with the
  build's digest; a read absent, empty, or unlike is a refusal.

**Why.** The plan's 5.7. The saves need no tool change, and the trial's
read equalled the log and the build in both signed runs (2.2). Streams
1 to 3 stay the monitor's digests, which the checker compares with the
build.

### 4.7 Enrolment, the counters, and sealed storage (item 7)

**The decision.**

- **A build's descriptor.** Each enrolment names a build by its
  scenario's name, its version, and its descriptor: a canonical JSON
  text (sorted keys, no spaces) that lists the SHA-256 of the reference
  manifest and of the expectation; each appraisal input's and each
  launched artifact's SHA-256, by its role (4.1's inventory); and the
  machine's options, the emulator's arguments with each path given as
  its role's token. Its SHA-256 is the descriptor's identity, which the
  challenge carries and the report binds (4.2, 4.3). A store holds one
  descriptor for each name and version: an enrolment of a version that
  it holds, under another descriptor, is refused.
- **The root's store, file by file.** `context.json`: the store's kind,
  live or test, its key identifier, and the count's maximum, 2^63 - 1
  (a test store's settings may set a smaller one). `key.pem` (mode
  0600) and `pub.der`. `count`: one line, its format, the context's key
  identifier, the count, and a check, the SHA-256 of the fields before
  it. `journal`: one line for each reservation, its format, the
  context's key identifier, the count, the SHA-256 of the challenge's
  nonce, the build (name, version, and descriptor's SHA-256), and a
  check. `lock`, which `flock` takes, exclusive and non-blocking, made
  once (4.1). `enrolment.json`, `blobs/`, and `runs/`.
- **The reservation**, in the trial's order: the lock, or a refusal
  (the store is busy) with nothing reserved; both records read and
  checked whole: every line of the journal well formed, of this
  context, with its check, its counts rising by one from 1, and its last
  count the count record's (or both empty at count 0); the challenge's
  frame and fields (4.2), its build enrolled at the root under the same
  descriptor, not retired, and at or above the floor; the challenge's
  nonce absent from the journal, or a refusal (a challenge delivered
  twice); the journal's new line appended and `fsync`ed; the new count
  record written as a new file, `fsync`ed, renamed over the old one,
  and the directory `fsync`ed; then, and only then, anything of the
  launch.
- **The faults.** A record missing, partial, or malformed (its check
  fails), of another context, or out of step with the other; or the
  count at its maximum. At any of them the root refuses to launch,
  writes nothing, and stays so until it is provisioned again (M21-R9).
  It never starts again from zero on its own, and never repairs a
  journal or a count under the old key. A crash between the journal's
  append and the count record's rename leaves the two out of step, and
  is such a fault: it fails closed, at the cost of a new key and its
  enrolment at the verifier. The checks hold the root between the two
  writes and end it there by a signal (4.8).
- **Provisioning.** `provision` makes a store in a directory that does
  not exist or is empty, and refuses any other. `provision --again` is
  the one explicit way out of a fault: it admits a store whose count or
  journal has one of the faults above, or whose count is exhausted, and
  refuses an intact one; it deletes the old private key, keeps the old
  count and journal under `retired/<key identifier>/` as a record, and
  makes a new key and a new counter context, count 0 with an empty
  journal. The store's enrolment (its builds, floors, and retired
  versions) and its blobs are kept; nothing is lowered.
- **The verifier's store.** `provision` makes it, as the root's
  (4.1). For each enrolled key: its public key, its key identifier, the
  identifications of the root's tool that it accepts, its time limit,
  whether it is retired, the builds that it is authorized to report,
  each by name, version, and descriptor, and its state file (4.2). For
  each scenario's name, the store's own: each enrolled version's
  descriptor, the floor, and the retired versions. One lock for the
  whole store (4.2).
- **Authorization is by key.** A build's enrolment at the verifier
  names the key that may report it: a report under a key is of a build
  only if that build is authorized for that key. A new key, after a
  rollover, starts with no build authorized, and each is enrolled again
  for it; an old key's authorizations are never carried over. The
  floors and the retired versions are the store's, not a key's: kept
  across a key's update (4.10) and its rollover, and never lowered.
- **The floor.** Each store keeps one for each scenario's name.
  Enrolment may raise it and never lowers it, by writing the store's
  enrolment anew (a new file, `fsync`, `rename`, the directory's
  `fsync`). A new version must be above every version that the store
  holds for its name, and an enrolment below the floor, or of a retired
  version, is refused. Each store refuses a build below its floor, or
  retired.
- **A blob.** `seal` puts a blob in the root's `blobs/` with its policy:
  a scenario's name, a minimum version, and the measured values that a
  launch must give, the page's SHA-256 and `r0` to `r3`, which the root
  computes from the enrolled reference manifest's expected log by the
  profile's encoding and replay. A blob is a file of the private store:
  sealed means held under its policy, and nothing more.
- **The release.** Only by the command line of the root's own caller,
  `launch --release NAME --out FILE`; never by a challenge (which names
  none, 4.2) or by anything of the verifier's. In the same process,
  under the store's lock, and only after the root's appraisal has passed
  and the report is written and made durable:
  1. the policy, before any byte is written: the build enrolled, not
     retired, and at or above both the blob's minimum and the floor; and
     the launch's page digest and registers equal to the policy's;
  2. the bytes written into a new file beside FILE, under a name of the
     root's own, created with `O_EXCL` and mode 0600, and `fsync`ed;
  3. that file published as FILE by a link that refuses an existing
     name, an exclusive rename, its first name removed, and the
     directory `fsync`ed.

  A refusal of the policy writes no byte. An error of the output (FILE
  existing, its directory not writable, a failed write) removes the
  staged file and leaves no FILE. Either is recorded apart, and leaves
  the signed report as it is: the command's result says that the report
  was signed and the release refused or failed, never that the launch
  failed. The launch's transaction ends when the command has finished
  its release, if one was asked, and dropped the lock (Revision 8's
  reading of I63 (a)). A rebuild that moves the values needs the blob
  sealed again.

**Why.** The plan's 5.4, 5.5, M21-R9, and M21-R10. Two records of the
count let the root catch one of them lowered beside the other (the
plan's 5.6, "lowered"); a single record rolled back would look like a
rollback of the whole store, which the root cannot detect. Binding the
journal to its context, and checking it whole, catches a journal of
another context or cut short, as the count's check catches the count.
The window between the two writes costs a reprovisioning after a crash
there, availability alone, and M21-R9's rule holds as written. A build's
descriptor makes "one to one" (the plan's 5.5; I64) a comparison of one
digest, at each store and in each message. Authorizations by key keep
the plan's 5.4: a build enrolled for a retired key is accepted for a new
one only once it is enrolled again.

### 4.8 The checks (item 8)

**The decision.**

- **Stores and keys.** Each check makes its own test stores and keys,
  under the build directory, `build/mvp/launch-report/`, on the host and
  in the evaluator alike: in the evaluator that is its own build
  directory (`mvp/tools/evaluator/evaluate.sh`, 355 to 365), its scratch
  and never its retained record. Each case that needs a key has its own,
  made by `openssl` for that case alone; no live key is ever imported,
  and nothing of a live store is in a checkout, a fixture, a mount, or an
  image (the plan's 5.6). The rows' driver removes each test store and
  key on every exit, a passing one, a failing one, and one by a signal
  that it can catch, and its next run removes what an earlier one left;
  the records that it keeps are scanned before they leave its private
  work directory (below).
- **The test-only paths,** each turned on by a test store's settings
  alone (4.1), which the wrapper never writes:
  - two holds of the root, one after the durable reservation and one
    between the journal's append and the count record's rename, and
    three of the verifier, one after its private copies are made and
    before its first step, and two just before and just after its
    durable step (4.2): at each the program prints where it is and
    stops itself, so that the driver's change or signal lands there
    with certainty, not by timing;
  - the appraisal-only launch (4.5);
  - a stand-in emulator, a script that the driver names, which writes a
    capture that the checker refuses as a boot that did not start, so
    that a refused boot goes through the root's one attempt;
  - an offset of the verifier's clock (4.2), a smaller maximum of the
    count (4.7), and a repeated first draw of a nonce (4.2).
- **The signing function's count.** In a test store, the root records
  in `appraisal.json` how many times it called its signing function in
  that launch. "Unsigned" in 5.3 is that count 0 and no report file,
  beside a passing control whose count is 1; the appraisal-only launch
  has no call of the signing function in its path.
- **Two targets in `mvp/tools.mk`**, which binds nothing; `mvp/Makefile`
  does not change.
  - `launch-report-check`: the three programs' self-tests and every case
    that needs no emulator run, joined to `tools-check`; about 10 s.
  - `launch-report-rows`: the emulator rows of 5.2 and the cases on
    their records, joined to `EVIDENCE_STAGES`, the list of `evidence`'s
    stages in `check` (`mvp/tools.mk`). `check`'s own prerequisites
    (`mvp/Makefile`, its `check` rule) make `tools-check`, `qemu-test`,
    and `sessions`, then the io, remap, and restart test checks, then
    `budgets` and `evidence`. So in `check` the rows run after every
    other emulator suite and before the bundle, and the wrapper runs
    Make serially: never beside another emulator run. Its time is
    5.2's.
- **The equality row** and **the drift check** of 4.1 are in the second
  target.
- **The verdicts' projection.** The rows' driver writes
  `verdicts.tsv`: for each case, its identifier, its component, its
  first reason, and its forbidden effects as witnessed (the mark, the
  signing function's count, the store's files, the release's output),
  sorted, with no nonce, signature, time, context, or path. `evaluate`
  compares the host's with the evaluator's, where it compares their
  images (`evaluate.sh`, 371 to 376): the plan's "Two evaluators", which
  compare the verdicts and never the reports.
- **The bundle.** `evidence.py`'s development bundle gains the rows'
  records: each test context's public key and identifier, the reports,
  the captures that they bind, the root's public records, the
  verifier's verdicts, the projection, and the canary; never a private
  key or a store. The report and the capture that it binds are copied
  byte for byte, by a path of their own that rewrites nothing: the
  bundle's rewriter (`evidence.py`'s `rewriter()`, 585 to 633), which
  replaces paths and names in the bytes of the files that it writes,
  never touches them. Before it copies them, the driver scans them for
  what the rewriter would replace, and refuses the bundle on a match
  rather than change a signed byte. Once the bundle is written, it
  checks each report's signature and its capture's digest again on the
  bundle's own bytes, and scans every file of the whole export (the
  rows' records, the negative cases' inputs, and their errors) for
  each of its test keys' private scalar (raw, hexadecimal, base64, and
  base64url) and for PEM armour, failing closed; a seeded leak is the
  scan's control. The other files keep the ordinary rewrite.
  `evidence.py` gains no kind: the result's record (4.10) is checked by
  its `--verify`, which checks any directory against its
  `MANIFEST.sha256` (651 to 673).
- **A recorded report is checked as a record, never as fresh.** The
  verifier's `check-record RECORD BUILD` takes the result's record
  (4.10) and a build directory made from the result's tree. It first
  checks each appraisal input that the record pins by its SHA-256 (the
  reference manifest and the expectation, which the record holds, and
  every other input of the build's descriptor, which the build
  directory gives), and refuses on the first that differs. It then
  computes again what the record's bytes allow: each report's signature
  under the record's public key, each capture against its digest, the
  log's rebuild and replay by the checker against the page and the
  registers, each record against the reference, and the read against
  the build. The recorded verdicts and times it reports as recorded:
  history, which it does not appraise again. It consumes no nonce,
  advances no mark, claims no freshness, and says that it checked a
  record; a recorded verdict unlike what the recomputed steps give is a
  refusal. Once the result's record exists, `launch-report-rows` runs it
  over that record, as the accepted captures are judged again.

**Why.** The plan's 5.6 and M21-R11. The self-tests need no build and
run early; the rows need every image, and run where no other emulator
run can slow them. A signed report and its capture are evidence only
as signed, so no tool may rewrite them; a path in them is a finding, not
a thing to mend.

### 4.9 Revision 8 (item 9)

**The decision.** Revision 8 is appended to
`planning/security-model-v1.md` at its own commit, the one before this
page's, with the claim ledger's pin of that file (C-52) and the pin's
note; the row's claim, methods, and non-claim do not change. Its
sections:

- **R8.1**, the classes: the lab root and the report, new, and the
  measurement's instances for a reported launch.
- **R8.2**, I54 to I65, after Revision 7's I53: the machine and the log
  stand (I54); one challenge, one launch (I55); the root signs only
  after its appraisal (I56); its own registers (I57); the report's
  binding (I58); freshness and replay (I59); the verifier's appraisal
  (I60); key custody (I61); the counters and the floor (I62); the
  release of a blob (I63); enrolment (I64); and the emulator's read
  (I65). R8.3 says what would show each.
- **R8.4**, the threat model: one attacker added, a holder of records;
  the accepted attackers read against the protocol; the workstation's
  account trusted whole. **R8.5**, seven rows of the trusted computing
  base. **R8.6**, Parts 2 to 7, to which nothing is added. **R8.7**, the
  readings, and nothing made untrue. **R8.8**, what it does not change.

It selects no design: section 5 of this page names, for each invariant,
the checks that would show it.

### 4.10 Enrolment's commands, a key's retirement, and the evidence context (item 10)

**The decision.**

- **The root's commands.** `provision` (a new store, live or with its
  test option a test store; with `--again`, a new key and counter
  context for a store at fault, 4.7); `enrol` (a build: its scenario's
  name, its version, its reference manifest and expectation, each
  artifact and appraisal input by its role, from which the root makes
  its descriptor; optionally the floor raised to its version); `retire`
  (a build); `seal` (a blob and its policy); `launch` (a challenge;
  optionally a release); `export` (a run's public records, 4.2); and
  `status` (the key identifier, the count, the builds, nothing
  private).
- **The verifier's commands.** `provision` (its store, live or test);
  `enrol-root` (a public key, checked as 4.4 says, the identifications
  of the root's tool that it accepts, and the time limit), which refuses
  a key that the store has ever held, retired or not, so that a key
  starts at mark 0 once; `update-root` (an enrolled key's accepted
  identifications or time limit), which keeps the key's mark, its
  consumed nonces, its outstanding challenge, its authorizations, and
  its retirement, and refuses a retired key; `retire-root`;
  `enrol-build` (a key identifier and a build, with its descriptor,
  4.7) and `retire-build`; `challenge`; `cancel` (a key identifier and a
  nonce, 4.2); `appraise` (a report, its capture, the run's exported
  records, and a build directory); `check-record`; `status`; and
  `record` (the result's record, below).
- **The tool's identification.** The tool's name, `be-lab-root`, its
  version, and a digest: the SHA-256 of the sorted list of the path and
  the SHA-256 of each of the root's sources, of the shared module, and
  of every accepted tool that its appraisal runs (`check-capture.py`,
  `log_module.py`, `qemu_oracle.py`, and `check-boundary.py`). The
  interpreter and `openssl` are checked against the tool lock at each
  launch. The report carries the identification in the reporter's
  claim, as the root's own report (4.3). Any change of those files
  moves it, and the verifier then refuses until the key's accepted
  identifications are updated by `update-root`: an administrative act.
  Test contexts enrol their own, so the move touches only a live
  context.
- **A key's retirement.** At the verifier, by `retire-root`: its reports
  are refused from then on, and its outstanding challenge ends. A
  retired key is never enrolled again. A new key is a new root, with
  its own counter context, enrolled anew at mark 0; a build enrolled for
  the old key is accepted for the new one only once it is enrolled again
  for it (the plan's 5.4), and the floors and retired versions stand
  (4.7).
- **The evidence context**, made for the result alone (the plan's 5.8).
  At M21-4, after a whole `./mvp/mvp check` passes at the candidate's
  tree in a clean clone, the responsible human runs, by exact commands
  that the result's packet gives him: `provision` of a live store at
  each program; `enrol` of `anchor`'s GCC build as version 1 and its
  Clang build as version 2, at both stores, the floor left at 1, so that
  neither enrolment refuses the other build; `seal` of the canary, a
  text that is not a secret; and, at the verifier, `enrol-root` and
  `enrol-build` of the two builds for the context's key. The
  challenges, the launches, the appraisals, and the canary's release
  then run on the host, none of them an enrolment.
- **The result's record.** The verifier's `record` writes it under
  `mvp/results/`, as a gates' record in the claim ledger's sense: its
  `MANIFEST.sha256`, and an `rc.txt` whose one `candidate_tree=` line
  names the candidate's tree, so that the ledger holds each file that a
  row cites to that manifest and that tree (`mvp/tools/claim-ledger.py`,
  `gates_record()` and `check_candidate_evidence()`, 937 to 985). It
  holds: the context's public key and identifier; each report with the
  capture that it binds, the root's public records, and the verifier's
  verdicts; the measured fields and every verdict; the canary; the two
  builds' descriptors, reference manifests, and expectations, and the
  SHA-256 of each of their other appraisal inputs and artifacts, by
  role; and the enrolment's public facts, among them the tool's
  identification, the root's commit, the date, and the workstation, as
  "the project's workstation of record". Never a private key, a blob but
  the canary, the store, or a path of it (the plan's 5.8): the record is
  written from the public projection (4.2) and scanned as `export`
  scans, and `record` writes nowhere but the directory that its caller
  names under `mvp/results/`.
- **Its tie to the candidate.** Each artifact's and input's SHA-256 in
  the record equals that of the candidate's own build, of the same tree:
  M21-4's evidence record states it, and `check-record` checks it on a
  build of that tree (4.8). The claim rows cite the record's
  `MANIFEST.sha256` beside the candidate's gates' record (5.5).
- **After the result.** Once the responsible human has signed the
  result, the evidence context's key is retired at the verifier and its
  stores deleted; the record says that the files were deleted, and
  claims no secure erasure. The public key stays in the record.

**Why.** The plan's 5.4, 5.5, and 5.8. A live context's enrolment is the
responsible human's; everything that follows it is not. An update apart
from an enrolment keeps a key's replay state, so that a tool's change
can never hand a key a mark of 0 again; a gates' record is the form
that the ledger already binds to one tree.

### 4.11 The claim's words (item 11)

Section 5.5.

### 4.12 The accepted sentences that M21 makes untrue (item 12)

**The decision.** None. Each candidate is named here with its class,
and stays as it is.

- **True of the log, and kept word for word:** the claim's limit, "The
  log is a local identity, not attestation" (`mvp/docs/claim.md`); the
  log profile's section 8; the guide's paragraph on the replay labelled
  `(unprotected)` (`mvp/docs/guide.md`); C-51's and C-52's non-claims;
  and Revision 3's R3.1 and R3.2, which Revision 8 reads (its R8.7). M21
  adds a key, a nonce, freshness, and a simulated root outside the
  machine; the log still has none of them.
- **True of MVP 1.0, or of an earlier milestone:** the root README's "it
  has no devices, no dynamic management, and no attestation", of MVP
  1.0; and the MVP README's non-claim on M2's measurement, among its
  "Non-claims".
- **Maintained pages,** brought up to date in planning commits: the
  glossary's M21 row, the roadmap's lines, and the index.
- **A code comment:** the wrapper's "nothing here writes on this host"
  (`mvp/mvp`, its Scope, line 18), which goes on to name the build
  directory and the commands that write outside it. The two programs
  would make it untrue: the two stores, and the places that their
  callers name for the exported records, the challenges, the verdicts,
  a release's output, and the result's record. The build's commit that
  lets the wrapper run them adds each of those to the comment's list.
- **The security model's deferred list** (R3.3), which Revision 8 reads.

**Why.** Each sentence above speaks of the log, of a release, or of
code; none speaks of a report, which M21 adds beside them. Every claim
of a release stays its own (S3-F.3).

### 4.13 What is left (item 13)

**The decision.** The plan's 5.9, by name: the dongle form of S3-C.5's
default (its wiring, its firmware, a board-policy amendment); JTAG; the
carrier's management chip; an emulated TPM; a report signed in M-mode;
a nonce or a report path into the monitor; any session on a board, which
would need a board addendum of its own (Q2); the per-VS-domain
measurement-register extension and the crosswalk's adapters (Q9); the
mappings in force, and a VS domain's runs after a restart; and the
CHERI variant's images (the plan's rule 16). Beside them, from this
page:

- RFC 10013's measured components (4.3);
- durability against a loss of power, which the checks do not test
  (2.3);
- a rollback of the root's whole store, against the root (M21-R9);
- a transport between machines: the two programs pass files on one
  workstation;
- a time claim from the root's own clock: the verifier's clock decides
  (4.2);
- a root with hardware behind it, and a root of trust for measurement.

**Why.** Each item of the plan's list needs a plan of its own, a board,
or a monitor change (its 5.9 and Q9). Of this page's: RFC 10013's form
has no reader in the project (4.3); the checks do not test durability
against a loss of power (2.3); the verifier's outstanding nonce, its
time limit, and its mark, and not the root, answer a rollback of the
root's store with an old report (M21-R9; Revision 8, I62 (d)); the two
programs share one workstation, whose clock the verifier reads; and
hardware behind the root is for the MVP plan's other candidates (the
plan's 3.3).

### 4.14 The build (item 14)

Section 7: the work packages, the changes by file, how the range lands,
the gates, and the soft limits by kind.

## 5. The evidence, and the claim's words

The witnesses are outside the monitor and the root: the verifier's own
verdicts and state, the oracle's reads of the stopped machine, the
capture checker and the boundary judge, the signing function's count,
and a test store's files compared before and after a case. What the root
or a breached hart records shows nothing beyond what the verifier's
appraisal accepts. Every row runs in `./mvp/mvp check` (4.8).

### 5.1 For each invariant of Revision 8

| Invariant | Shown by |
| --- | --- |
| I54, the machine and the log stand | every target image equal to the base's, byte for byte, and no path of M21-R1 changed (7.2), deterministic report; the checker's verdict on every capture of 5.2, as the build expects, semantic checker; runs 1 to 4 of 5.2, emulation; the no-input witness (5.2, run 7), emulation |
| I55, one challenge, one launch | 5.3, rows 1, 92, 112, and 127 to 130, adversarial test |
| I56, the root signs only after its appraisal | 5.3, rows 92 to 112, adversarial test; 5.2, runs 1 to 4, emulation, and run 5 for the run class that is never signed |
| I57, its own registers | 5.3, rows 99 to 105, adversarial test; the replay on the log profile's test vector, host unit test |
| I58, the report's binding | 5.2, run 2, emulation; 5.3, rows 26, 35 to 41, 45, and 46, adversarial test |
| I59, freshness and replay | 5.3, rows 1 to 11 and 15 to 20, adversarial test |
| I60, the verifier's appraisal | 5.3, rows 15 to 91, adversarial test; the published vectors in the vector mode, host unit test |
| I61, key custody | 5.3, rows 57 to 60, 160 to 162, and 172 to 176, adversarial test |
| I62, the counters and the floor | 5.3, rows 33, 114, 118 to 132, and 179, adversarial test |
| I63, the release of a blob | 5.2, run 1, emulation; 5.3, rows 133 to 147, adversarial test |
| I64, enrolment | 5.3, rows 12, 13, 31 to 34, 113 to 116, 165 to 171, and 178 to 180, adversarial test |
| I65, the emulator's read | 5.2, runs 1 to 4, emulation; 5.3, rows 50 to 52 and 106 to 111, adversarial test; run 5 for a read unlike the build |

Each method is one of the claim ledger's (`mvp/docs/claim-ledger.json`,
its `method_vocabulary`). What no run shows is 5.4's.

### 5.2 The runs of the passing path

Runs 1 to 5 are real launches by the root under emulation, on rows of
its table (4.5), each report appraised by a test verifier; runs 6 to 10
are the checks beside them. Runs 1, 2, and 6 share one test context,
deliberately and in that order (run 6 first), so that run 2's report
differs from run 1's as M21-R11 asks; runs 3 to 5 each have a context of
their own. All are in `launch-report-rows` (4.8), but run 9's
self-tests, which are in `launch-report-check`.

1. **`anchor` with GCC, end to end:** a challenge, the launch, its
   report, and its appraisal, accepted, with the mark advanced; and the
   canary released to the caller, the signing function's count 1.
2. **`anchor` with GCC again,** under the next challenge in the same
   context: its report differs from run 1's only in the nonce, the
   count, the capture's digest, and the signature, and the two reads
   are equal (M21-R11).
3. **`anchor` with Clang,** end to end, once: the evidence's second
   build (D-Q4).
4. **`te-poc` and `two-guests` with GCC,** two launches, one each, so
   that each sequence that the root's table admits, `v1`, `v2`, and
   `v3`, is launched and signed.
5. **`self-report-flip` with GCC,** by the appraisal-only launch (4.5),
   on its row, which is `anchor`'s under its pair's descriptor
   (`mvp/scenarios/pairing.txt`). It shows what an unsigned run class
   shows, no more: the checker's declared finding, the read of
   `mvp-rodata` unlike the build's, no report, no release, and the
   signing function's count 0. Its records make rows 48, 49, and 117
   of 5.3.
6. **The signal at the first hold** (5.3, row 127), before run 1's
   challenge in their context: run 1's count is the one after the
   ended count, an unused number being allowed (M21-R9).
7. **The drift check** (4.1): `run-qemu.sh` on each of the six rows of
   the root's table, one attempt each, under recording stand-ins; for
   each row, the root's six calls and the emulator's final arguments
   equal to the harness's, but for the private copy's paths, the read's
   extra, and the checker's `-I`. With it, **the no-input witness**:
   for runs 1 to 4, the emulator's final arguments, which the root's
   own records keep, hold no byte of the challenge, the nonce, or a
   key; its serial output goes to the run directory's file; and its
   standard input is `/dev/null` (I54 (b)).
8. **The equality row** (4.1): the checker run as the harness runs it
   and isolated, on each capture above and on each copy of 5.3's rows
   92 to 111; the two results equal, byte for
   byte.
9. **The self-tests:** the published positives and negatives in the
   vector mode, which only the COSE layer's self-test reaches (4.3),
   each with its own first refusal (the trial's: a negative's tag, its
   signature, its algorithm, or its protected header); the root's replay
   on the log profile's test vector (its 2.10); and the module's cases
   of 5.3 that need no run.
10. **`check-record`,** once the result's record exists, over that
    record (4.8).

**Its cost.** Runs 1 to 5 hold six launches, and the drift check six
harness runs: twelve emulator runs of about 9 s each, about 2 minutes.
Apart from them, each launch's copies and their checks took 0.02 s and
its checker 0.165 s in the trial (2.2), and the rows' driver runs the
checker again on each copy of the root's cases (run 8): about 60 more
checker runs of about 0.2 s.
The signal cases end before any emulator starts.

### 5.3 The negative cases

Each row changes one thing of a passing input, or, where it says so, is
a scenario regression or a sequence. It names where the case ends, with
the component and the step (4.2, 4.5) that gives its reason; the side
effects witnessed as absent; and its passing pair, which is the same
input with the one change undone where its column has a dash. In the
column of what is absent:

- **unchanged:** the verifier's state, byte for byte, its mark and its
  outstanding challenge among it: a message refused at the preflight or
  at the signature is no report of that root;
- **mark:** the verifier's mark unchanged, the challenge ended and its
  nonce consumed: a report that the enrolled key signed, refused;
- **unsigned:** the signing function's count 0 and no report, the
  root's record ending at the refusal;
- **untouched:** the store's files equal, byte for byte, to a copy taken
  before the case, at the same hold where it has one, and no emulator
  process started;
- **no byte:** the release's output absent.

The rows' driver makes each case in a test context of its own, unless
the row names a sequence in one context. The verifier's cases on signed
reports are reports that the driver composes from a real run's records
and signs with a test key enrolled at a test verifier, each breaking one
rule; the envelopes' are reports broken after signing, or signed with
one rule of the encoding broken. The root's cases run its appraisal on a
copy of a real run's directory with one thing changed, but where a row
says that it is a real launch. A row of alternatives is one row for each
alternative, each with its own reason and control.

**The challenge, its time, and its end**

| # | The one change | Ends at | Absent | Passing pair |
| --- | --- | --- | --- | --- |
| 1 | A second challenge to a root that has one outstanding | The verifier's `challenge`: one is outstanding for that root | a second challenge | A challenge to a second root at the same time, issued |
| 2 | A report with no challenge outstanding | The verifier, at the preflight: no challenge | unchanged | The report under its challenge |
| 3 | A report after its challenge's cancellation | The verifier, at the preflight: no challenge | unchanged | The report before the cancellation |
| 4 | A report whose age, by the test clock, is the limit and 1 ns | The command's start: the challenge expired; then the preflight | unchanged but for the expiry | Its age the limit exactly, accepted |
| 5 | A report whose age, by the test clock, is below 0 | The command's start: the challenge expired | unchanged but for the expiry | Its age 0, accepted |
| 6 | A challenge recorded under another boot's identifier, in the test store's state | The command's start: another boot | unchanged but for the expiry | The same boot |
| 7 | A `cancel` naming another nonce than the outstanding one | The verifier's `cancel`: not that nonce | unchanged | The outstanding nonce, cancelled |
| 8 | A sequence: the root refuses a launch (a truncated run) and writes no report; its caller cancels by the nonce | The challenge ended, its nonce consumed, the mark unchanged; the next challenge issued | a report; a reuse of the nonce | - |
| 9 | A sequence: the root ended by a signal mid-launch; its caller cancels by the nonce | As the row above | a report; a reuse of the nonce | - |
| 10 | A sequence: no report delivered before the limit, by the test clock | The next command: the challenge expired; a new one issued | the old nonce accepted | A report within the limit |
| 11 | A first draw that repeats a consumed nonce's bytes (the test settings) | The verifier's `challenge`: drawn again | a repeated nonce | The ordinary draw |
| 12 | A challenge for a build that the verifier does not hold and the root does | The verifier's `challenge`: the build | a challenge | A build that both hold |
| 13 | A challenge whose descriptor is not the root's for that name and version | The root, at the challenge's build, before the reservation | untouched | One descriptor at both stores |
| 14 | A challenge with a field beyond the build and the nonce (a release asked for) | The root, at the challenge's form, before the reservation | untouched; no byte | The challenge as the verifier writes it |

**The verifier, on reports that the enrolled key signed**

| # | The one change | Ends at | Absent | Passing pair |
| --- | --- | --- | --- | --- |
| 15 | Another nonce | The verifier, at freshness: the nonce | mark | - |
| 16 | The accepted report again, under a new challenge | The verifier, at the nonce | mark | Its first appraisal, accepted |
| 17 | A sequence: the report accepted; then its twin, (r, n - s), under the next challenge | The verifier, at the nonce | mark | The report's first appraisal, accepted |
| 18 | A sequence in a fresh context: the twin accepted first; then the report itself, under the next challenge | The verifier, at the nonce | mark | The twin's first appraisal, accepted |
| 19 | A count equal to the mark | The verifier, at the count | mark | - |
| 20 | A count below the mark | The verifier, at the count | mark | - |
| 21 | Another profile's identifier | The verifier, at the policy: the profile | mark | - |
| 22 | The algorithm ES256 (-7) in the protected header, validly signed | The verifier, at the policy: the algorithm | mark | ESP256 |
| 23 | An origin other than `emulation` | The verifier, at the policy: the origin | mark | - |
| 24 | `dbgstat` other than 0 | The verifier, at the policy: the debug state | mark | - |
| 25 | A tool's identification that the key's enrolment does not accept | The verifier, at the policy: the identification | mark | An accepted one |
| 26 | The reporter's key identifier unlike the protected header's | The verifier, at the policy: the reporter | mark | The two equal |
| 27 | A claim missing (the nonce) | The verifier, at the policy: the schema | mark | - |
| 28 | A claim that the profile does not define | The verifier, at the policy: the schema | mark | - |
| 29 | A digest given as text, not bytes | The verifier, at the policy: the schema's type | mark | - |
| 30 | A count above the schema's bound | The verifier, at the policy: the schema's bound | mark | - |
| 31 | A build other than the one that the challenge named | The verifier, at the build | mark | - |
| 32 | A build authorized for another key alone | The verifier, at the build: not authorized for this key | mark | The build authorized for this key |
| 33 | A build below its floor, raised after the challenge | The verifier, at the build: its floor | mark | At its floor |
| 34 | A build retired after the challenge | The verifier, at the build: retired | mark | - |
| 35 | Another build's boot ELF (`self-report-flip`'s) | The verifier, at the build: the boot ELF | mark | - |
| 36 | The firmware's digest changed | The verifier, at the build: the firmware | mark | - |
| 37 | The firmware's device tree's digest changed | The verifier, at the build: the device tree | mark | - |
| 38 | The emulator's digest changed | The verifier, at the build: the emulator | mark | - |
| 39 | The machine's options with one argument changed | The verifier, at the build: the options | mark | - |
| 40 | The descriptor's digest changed | The verifier, at the build: the descriptor | mark | - |
| 41 | A capture whose SHA-256 differs from the report's | The verifier, at the capture | mark | - |
| 42 | The capture replaced at its given path while the verifier stands at its hold after its copies | Accepted: the copy is appraised, and the verdict records its digest | the replaced file's bytes in the appraisal | The capture unchanged |
| 43 | An appraisal input in the build directory unlike the enrolment | The verifier, before the checker runs: the input | mark | The enrolled input |
| 44 | A capture whose log does not rebuild (a second block), bound by the report | The verifier, at the log: no export | mark | - |
| 45 | A page digest that the capture does not give | The verifier, at the log: the page | mark | - |
| 46 | A register that the capture does not give | The verifier, at the log: the registers | mark | - |
| 47 | A page digest unlike, and a record unlike the reference, at once | The verifier, at the log: the page, the earlier step | mark | Each alone (rows 45 and 48) |
| 48 | A scenario regression: `self-report-flip`'s capture, its own page and registers, with `anchor`'s build and artifacts claimed | The verifier, at the reference: `self-report differs` | mark | `anchor`'s run (5.2, run 1) |
| 49 | A scenario regression: `self-report-flip`'s run, with its own artifacts, named as `anchor` | The verifier, at the build: the artifacts | mark | `anchor`'s run |
| 50 | An empty read, well typed | The verifier, at the read | mark | - |
| 51 | A range's digest unlike the build's | The verifier, at the read | mark | - |
| 52 | A read without one of the reference's ranges | The verifier, at the read | mark | - |
| 53 | The verifier ended by a signal at its hold before its durable step | Nothing durable: the challenge still outstanding; the same report then accepted | an acceptance | The appraisal run through |
| 54 | The verifier ended by a signal at its hold after its durable step, before its verdict's file | The state's verdict: accepted, the mark advanced; the report again then refused at the preflight | a second acceptance | The appraisal run through |
| 55 | Two appraisals at once, the first at its hold | The second, at the lock: the store is busy | unchanged by the second | One appraisal |
| 56 | A `cancel` while an appraisal holds the lock | The `cancel`, at the lock: busy; the appraisal's verdict stands | the cancellation's effect | A `cancel` alone |

**The verifier, on messages that are no report of the root's**

| # | The one change | Ends at | Absent | Passing pair |
| --- | --- | --- | --- | --- |
| 57 | A key that is not enrolled | The verifier, at the preflight: the key | unchanged | - |
| 58 | A retired key | The verifier, at the preflight: the key | unchanged | The key before its retirement |
| 59 | A second enrolled root's key, while the challenge is the first root's | The verifier, at the preflight: no challenge for that key | unchanged, the first root's challenge and mark among it | The challenge's root |
| 60 | A report under the first root's key identifier, signed by another key | The verifier, at the signature | unchanged: the challenge still outstanding, and the genuine report then accepted | The genuine report |
| 61 | A bit flipped in the signature | The verifier, at the signature | unchanged | The report as signed |
| 62 | A bit flipped in a claim (the nonce) | The verifier, at the signature | unchanged | The report as signed |
| 63 | A bit flipped in the protected header (`alg` -9 to -10) | The verifier, at the signature | unchanged | The report as signed |
| 64 | A label twice in a map, validly signed | The verifier, at the preflight: the decoding | unchanged | - |
| 65 | A map's keys out of order, validly signed | The decoding | unchanged | - |
| 66 | A head not the shortest | The decoding | unchanged | - |
| 67 | An indefinite length | The decoding | unchanged | - |
| 68 | A float | The decoding | unchanged | - |
| 69 | A simple value | The decoding | unchanged | - |
| 70 | A tag other than 18 | The decoding | unchanged | - |
| 71 | The tag 18 below the top | The decoding | unchanged | - |
| 72 | Text that is not UTF-8 | The decoding | unchanged | - |
| 73 | More than 8 levels | The decoding, at its depth | unchanged | - |
| 74 | More than 64 items in one array or map | The decoding, at its count of items | unchanged | - |
| 75 | Bytes after the envelope | The decoding | unchanged | - |
| 76 | An envelope of more than 16 KiB | The verifier, at the preflight: the size | unchanged | - |
| 77 | An unknown critical header (`crit`), validly signed | The preflight: the headers' shape | unchanged | - |
| 78 | An unprotected header that is not empty, validly signed | The preflight: the headers' shape | unchanged | - |
| 79 | A signature of 63 bytes | The preflight: the signature's form | unchanged | - |
| 80 | A signature of 65 bytes | The preflight: the signature's form | unchanged | - |
| 81 | r zero | The preflight: the signature's form | unchanged | - |
| 82 | s zero | The preflight: the signature's form | unchanged | - |
| 83 | r equal to the curve's order | The preflight: the signature's form | unchanged | - |
| 84 | s equal to the curve's order | The preflight: the signature's form | unchanged | - |
| 85 | The published negative `sign-fail-01`, as a report | The decoding: its tag | unchanged | - |
| 86 | `sign-fail-02`, as a report | The preflight: the headers' shape | unchanged | - |
| 87 | `sign-fail-03`, as a report | The preflight: the headers' shape | unchanged | - |
| 88 | `sign-fail-04`, as a report | The preflight: the headers' shape | unchanged | - |
| 89 | `sign-fail-06`, as a report | The preflight: the headers' shape | unchanged | - |
| 90 | `sign-fail-07`, as a report | The preflight: the headers' shape | unchanged | - |
| 91 | RFC 9052's C.2.1, as a report | The preflight: the headers' shape (its key identifier unprotected) | unchanged | The same bytes in the vector mode, checked (5.2, run 9) |

The published negatives' first refusals as reports are the trial's
(`logs/t7c-cases.txt`, lines 26 to 32): each is refused by the report's
form before its own fault is reached, so these rows show the live
decoder's refusals, and the vector mode's cases (run 9) show each
negative's own. Row 22 is the report-shaped control that differs
from a passing report in its algorithm alone.

**The root's runs** (each a copy of a real run's directory, but rows
92 and 112, which are real launches)

| # | The one change | Ends at | Absent | Passing pair |
| --- | --- | --- | --- | --- |
| 92 | A refused boot: the stand-in emulator's capture, in the checker's REFUSED form, by the root's one attempt | The root, at the checker; one launch, and no second | unsigned; a second emulator start | The real emulator (5.2, run 1) |
| 93 | A truncated run, cut before `BE_MVP:14` | The root, at the run's end | unsigned | - |
| 94 | An unexpected end: hart 0's terminal line a `BE_MVP:FAIL` line | The root, at the run's end | unsigned | - |
| 95 | No guest shutdown in the oracle's record | The root, at the oracle's record | unsigned | - |
| 96 | The machine's status unlike before and after the reads | The root, at the oracle's record | unsigned | - |
| 97 | The emulator's exit not 0 | The root, at the oracle's record | unsigned | - |
| 98 | One PMP entry in the oracle's record unlike the expected table | The root, at the boundary judge | unsigned | - |
| 99 | A second block | The root, at the checker | unsigned | - |
| 100 | A record line after the close | The root, at the checker | unsigned | - |
| 101 | A block that the profile refuses: the header's `version` 2 | The root, at the checker | unsigned | - |
| 102 | A `BE_MVP:19` look-alike in VS domain 1's stream | The root, at the checker: a marker inside a VS domain's line, its 256-byte limit, and `BE_MVP:13`'s count (4.5) | unsigned | - |
| 103 | VS domain 0's `kernel-image` record's digest changed, the `:20` lines kept | The root, at the checker: the record unlike the reference, and the registers that do not replay | unsigned | - |
| 104 | A terminal `:20` unlike the barrier's | The root, at the checker | unsigned | - |
| 105 | The barrier's `:20` changed, the checker's passing verdict held fixed (the root's own decision, in its self-test) | The root, at its replay | unsigned | The same with the line as printed: signed, its count 1 |
| 106 | A range with no save | The root, at the read | unsigned | - |
| 107 | A range's file short | The root, at the read | unsigned | - |
| 108 | A range's file long | The root, at the read | unsigned | - |
| 109 | A save entry that names no range | The root, at the read | unsigned | - |
| 110 | A save at an address unlike the range's | The root, at the read | unsigned | - |
| 111 | A save whose bytes differ, so its digest is unlike the log's and the build's | The root, at the read | unsigned | - |
| 112 | An artifact's source changed after its enrolment, in a real launch | The root, at the copy's check, before the emulator starts | unsigned; no emulator process | The source as enrolled |
| 113 | A challenge for a build that the root does not hold | The root, at the challenge's build, before the reservation | untouched | An enrolled build |
| 114 | A build that the root holds below its floor | The root, at the challenge's build | untouched | At its floor |
| 115 | A build that the root holds as retired | The root, at the challenge's build | untouched | - |
| 116 | `self-report-flip`'s reference, by the ordinary enrolment | The root, at enrolment: its run class | an enrolment | `anchor`'s reference |
| 117 | `self-report-flip`'s run, by the appraisal-only launch (5.2, run 5) | The root, recording the checker's declared finding and the read of `mvp-rodata` | unsigned; no byte | `anchor`'s launch (5.2, run 1) |

**The store**

| # | The one change | Ends at | Absent | Passing pair |
| --- | --- | --- | --- | --- |
| 118 | The count record missing | The root, at the store's check | untouched | An intact store |
| 119 | The journal missing | The root, at the store's check | untouched | An intact store |
| 120 | The count record cut short | The root, at its check | untouched | An intact store |
| 121 | The count record's check changed | The root, at its check | untouched | An intact store |
| 122 | A count record of another context | The root, at the context | untouched | An intact store |
| 123 | A journal line of another context, its check made good | The root, at the journal's context | untouched | An intact store |
| 124 | The journal's last line cut short | The root, at the journal's check | untouched | An intact store |
| 125 | The count one below the journal's last line | The root: out of step | untouched | An intact store |
| 126 | A count at a small test maximum, in a coherent store | The root: exhausted | untouched | The reservation below it |
| 127 | A root ended by a signal at the first hold, after its durable reservation | The signal, before anything of the launch | a child process; a run directory | The next challenge, at the count above the ended one, signed and accepted (5.2, run 6) |
| 128 | A root ended by a signal at the second hold, between the journal's line and the count record's rename | The signal; then the next launch: out of step | untouched, at the next launch | After `provision --again`, count 1 of the new context reserved |
| 129 | A challenge delivered twice | The root, at the journal: the nonce's digest | untouched | The first delivery |
| 130 | Two roots at once, the first at its first hold | The second, at the lock: the store is busy | untouched by the second | One root |
| 131 | The old key's challenge to a store provisioned again | The root, at the challenge: another key | untouched | The new key's challenge |
| 132 | `provision --again` on an intact store | The root's `provision`: no fault | untouched | A store at fault |

Rows 127, 128, and 130 compare the store with its copy
taken at the same hold before the change. The sequences that end and
then recover are their own rows (127, 128); the uninterrupted
pairs are the rest.

**The release**

| # | The one change | Ends at | Absent | Passing pair |
| --- | --- | --- | --- | --- |
| 133 | The release's function called with no transaction held (the module's self-test; no command reaches it so) | The module: no transaction | no byte | Within a launch (5.2, run 1) |
| 134 | A policy under another scenario's name, its values otherwise matching | The root, at the policy: the name | no byte | The canary |
| 135 | A policy whose page digest alone differs | The root, at the policy: the page | no byte | The canary |
| 136 | A policy whose `r0` alone differs | The root, at the policy: `r0` | no byte | The canary |
| 137 | A policy whose `r1` alone differs | The root, at the policy: `r1` | no byte | The canary |
| 138 | A policy whose `r2` alone differs | The root, at the policy: `r2` | no byte | The canary |
| 139 | A policy whose `r3` alone differs | The root, at the policy: `r3` | no byte | The canary |
| 140 | A minimum version above the build's | The root, at the policy: the minimum | no byte | The canary |
| 141 | The build retired after the blob was sealed | The root, at the challenge's build: retired | no byte; untouched | The canary |
| 142 | The floor raised above the build | The root, at the challenge's build: the floor | no byte; untouched | The canary |
| 143 | A blob that the store does not hold | The root, at the name | no byte | The canary |
| 144 | `self-report-flip`'s page and registers against `anchor`'s canary policy, given to the policy's check directly (the module's self-test) | The module, at the page and `r0` | no byte | `anchor`'s values |
| 145 | A launch refused before its release (a truncated run, with `--release`) | The root, at the run's end; no release tried | unsigned; no byte | - |
| 146 | An output error: FILE's directory not writable | The root, at the output: the staged file removed | FILE; the report unchanged, as signed | A writable directory |
| 147 | FILE already existing | The root, at the exclusive rename | a change to FILE; the report unchanged | A new name |

**Keys, stores, enrolment, and the records**

| # | The one change | Ends at | Absent | Passing pair |
| --- | --- | --- | --- | --- |
| 148 | A root's store path that is not absolute | The root, at the store's check | a store | An absolute path |
| 149 | A verifier's store path that is not absolute | The verifier, at the store's check | a store | An absolute path |
| 150 | A root's store directory of mode 0755 | The root, at the store's check | untouched | 0700 |
| 151 | A verifier's store directory of mode 0755 | The verifier, at the store's check | untouched | 0700 |
| 152 | A store directory that another user owns (`/`) | Either program, at the store's owner | untouched | The caller's own |
| 153 | A store path through a link | Either program, at the path: a link | untouched | The path itself |
| 154 | A live store inside a bare repository | Either program, at the store's place | a store | Outside it |
| 155 | A live root's store inside a git work tree | The root, at the store's place | a store | A test store at the same path |
| 156 | A live verifier's store inside a git work tree | The verifier, at the store's place | a store | A test store at the same path |
| 157 | The verifier's store inside the root's | The verifier, at the stores apart | a store | The two apart |
| 158 | A root's live store that holds test settings | The root, at the store's kind | untouched | A test store |
| 159 | A verifier's live store that holds test settings | The verifier, at the store's kind | untouched | A test store |
| 160 | The key file of another mode | The root, at the key's check | untouched; unsigned | 0600 |
| 161 | A test key's private scalar seeded into a record handed to the bundle | The rows' driver, at the scan, failing closed | a bundle | The records as made |
| 162 | The store's path spelled into a public record (the test settings) | The root's `export`, at its scan | an export | The record as made |
| 163 | The canary's bytes in a public record | The root's `export`, at its scan | an export | The record as made |
| 164 | A capture holding a path that the bundle's rewriter would replace | The rows' driver: the bundle refused | a rewritten byte; a bundle | The capture as made |
| 165 | An enrolment of a reference whose run class is not `complete` | The root, at enrolment | an enrolment | `anchor`'s reference |
| 166 | An enrolment of a reference with R2 dropped, which names no stream-0 range | The root, at enrolment | an enrolment | `anchor`'s reference |
| 167 | An enrolment with a firmware unlike the lock's pin | The root, at enrolment | an enrolment | The lock's |
| 168 | An enrolment with an emulator unlike the lock's role | The root, at enrolment | an enrolment | The lock's |
| 169 | A root's enrolment of a new version not above the last | The root, at enrolment | an enrolment | A version above the last |
| 170 | A verifier's enrolment of a new version not above the last | The verifier, at enrolment | an enrolment | A version above the last |
| 171 | An enrolment of a held version under another descriptor | Either store, at enrolment: one descriptor | an enrolment | The held descriptor |
| 172 | `enrol-root` of a valid key of another curve (P-384) | The verifier, at the key's check | an enrolment | A P-256 key |
| 173 | `enrol-root` of a key with bytes after it | The verifier, at the key's check | an enrolment | The key alone |
| 174 | `enrol-root` of a key with a compressed point | The verifier, at the key's check | an enrolment | The uncompressed point |
| 175 | `enrol-root` of a key that the store holds | The verifier, at enrolment: held | a second mark | `update-root` of it, its mark and nonces kept |
| 176 | `enrol-root` of a retired key | The verifier, at enrolment: retired | a mark of 0 | - |
| 177 | A sequence: `update-root` of a key's identifications; a report of the old identification, then of the new | The old refused at the policy; the new accepted | a mark or nonce reset | - |
| 178 | A rollover: under the new key, a report of a build authorized for the old key alone | The verifier, at the build: not authorized | mark | The build enrolled for the new key |
| 179 | A floor raised before the rollover, then the new key's enrolment of a version below it | The verifier, at enrolment: the floor | an enrolment | At the floor |
| 180 | A version retired before the rollover, then its enrolment for the new key | The verifier, at enrolment: retired | an enrolment | - |
| 181 | `check-record` with a build directory whose input differs from the record's pin | `check-record`, at the input | a check passed | The result's build |
| 182 | `check-record` on a record with a manifest entry changed | `check-record`, at the manifest (`--verify`) | a check passed | The record as written |
| 183 | `check-record` on a record with a recorded verdict changed | `check-record`: the verdict unlike the recomputed steps | a check passed | The record as written |

Rows 15 to 91 hold the plan's 5.6 for the verifier, rows 92 to 117 its
cases of the root, rows 118 to 132 the store's, and rows 133 to 147 the
release's. A disagreement between the root's enrolment and the
verifier's can only refuse (rows 12, 13, and 113).

### 5.4 What no run shows

- **Durability against a loss of power.** A signal at a hold shows what
  was durable at that point; the `fsync`s address a loss of power,
  which the checks do not test (2.3).
- **The register memory after the barrier.** A report says what the log
  said at the barrier, in a run that then ended as declared.
- **The text throughout a run.** The read shows stream 0 equal to the
  build's at the stopped moment alone, and not which instructions ran.
- **That the log is true.** Code able to alter the monitor can still
  fabricate its records; streams 1 to 3 stay the monitor's own digests.
- **The workstation.** Whoever holds its account holds the root's key,
  the stores, the blobs, the emulator, and the verifier; no run shows
  anything against it (Revision 8, R8.4).
- **A board.** Nothing runs on one.

These are the scope's; the no-input rule is not among them, for run 7
of 5.2 witnesses it.

### 5.5 The claim's words, for the result

Decided at the result, under S3-C's stop (d), on a page of its own,
`mvp/docs/claim-launch-report.md` (the plan's Q11). This page fixes the
words; the result may narrow them, and never widen them. The clause:

> In the tested runs under emulation, of the `anchor` scenario's images
> built with GCC and with Clang, a program on the workstation holding a
> key, a count, and an enrolment, a simulated root with no hardware
> behind it, took a verifier's challenge, launched the enrolled build's
> artifacts itself, appraised the whole run with the accepted capture
> checker, replayed the monitor's launch log into registers of its own,
> and only then signed one report of it. The verifier accepted each such
> report against the build's enrolment and references, and refused each
> tested report that was stale, replayed, altered, signed by a key that
> it had not enrolled, of another build, or of a build below its floor
> or retired. The root released a sealed blob only within a launch's
> transaction, after its own appraisal of that launch had passed and the
> launch met the blob's policy.

Its limit, from the plan's section 10, with the durability of the
count, which the checks do not test (5.4):

> The workstation, the emulator, the root, and the verifier are trusted
> whole, and anyone with the workstation's account holds the root's
> key, store, and blobs. A signed report is the root's evidence of what
> it launched and observed, and only the verifier's acceptance is a
> positive appraisal. The root reports what the monitor's log says, so
> code able to alter the monitor can still fabricate its records, and
> stream 0 is a self-report but where the emulator's read compares it
> with the build, at the stopped moment alone. The root is not a root of
> trust for measurement, and has no hardware behind it and no resistance
> to physical access. A rollback of the root's whole store is beyond
> what the root detects, and the durability of its count against a loss
> of power is not shown. The mappings in force and a VS domain's runs
> after a restart are not covered. The earlier limits of the log stand.
> Nothing is said of the launch of any image but those tested, and
> nothing ran on a board.

**No count.** The clause states none (D-Q5); the evidence record gives
the cases' numbers. From M18's set on, the ledger tool requires its
restart form's counts of every later set (`mvp/tools/claim-ledger.py`,
`counts_form()`). So M21's set takes a form that requires none: the one
that the cut's tool holds, if it holds one, or one that the range adds
at M21-4. M18's set keeps its counts form. The tool's self-test gains
two cases: every earlier set's check unchanged, M18's among them; and an
M18 set without its counts still refused, so that the new form loosens
no earlier set.

**The page and its set.** The ledger's set `M21 candidate`, with claim
rows `M21-C01` on, non-claim rows `M21-N01` on, and its rendering
`mvp/docs/claim-ledger-launch-report.md`; its methods are the ledger's,
by its rule for a further set, and it has no board row. The evidence
record is `planning/mvp-m21-evidence.md`. Two records under
`mvp/results/` hold what the rows cite: the candidate's gates' record,
as each release's is, and the launch's record (4.10), each a gates'
record in the ledger's sense whose `rc.txt` names the candidate's tree.
Each claim row cites the launch record's `MANIFEST.sha256` and the files
in it that it rests on (the reports, the verdicts, the projection), and
the gates' record's `MANIFEST.sha256`; the ledger then holds each cited
file to its manifest and to the set's tree (`check_candidate_evidence()`),
and its self-test gains a case that refuses a launch record of another
tree. As S3-F.3 has each release do, M21's adds its own page and set,
and changes no earlier claim page, the measurement's rows C-51 to C-53
among them.

## 6. The tool lock's change and its point of re-proof

**The role.** One role joins the MVP's tool lock: `openssl`, the command
`/usr/bin/openssl`, with the version argument `version`, recorded as
every role is (its command, resolved path, version line, SHA-256, and
package). Its package, `openssl-1:3.5.9-1.fc44.x86_64`, joins the
evaluator's closure beside `openssl-libs` (`mvp/tools/lock/closure.txt`,
line 227), pinned by its SHA-256, as the closure's packages are. That
one role and that one package are the whole change. If the package
needs another that the closure lacks, M21-3a stops there: the plan's
stop 7, the package named for the responsible human's decision, never
taken in by class. It is no host-only role: the rows run in the
evaluator too. When Fedora's updates move past the pinned version, the
closure's fetch takes it from Fedora's updates archive, as it takes the
closure's other packages.

**The lock tool.** The table `ROLES` of `mvp/tools/lock/tool-lock.py`
gains the role, and its self-test a case that holds the role in the
table, as its case for `cross_ar` does. The lock and the closure are
then refreshed on the responsible human's direction (`tool-lock.py
refresh`, and `fetch-closure.py --record` for the new packages'
digests), which this page's sign-off gives, for this change and for its
repeat at the rebase (below). The refresh rediscovers every role and the
whole closure (`tool-lock.py`, `refresh()`, 664 to 712), so its diff is
checked before it is kept: in the lock, the role's own lines, the role
list, and the closure's digest alone; in the closure, the one package's
line alone. Any other change, a role's line or a package added or
removed, is the plan's stop 7. The evaluator's `Containerfile` does not
change (C-21 pins it); the image's name moves with the closure's
digest.

**The pins.** The claim ledger pins the lock in C-20, M11-C01, and
M15-C01. Each pin is refreshed in the commit that changes the lock, and
each note gains a sentence.

**The point of re-proof.** The lock is among the inputs of M8's litmus
record (`mvp/verify/tools/litmus.py`, its `INPUTS`), so its change is a
point of re-proof, as the M20 design's 7.3 has it for each refresh of
the lock:

1. At M21-3a's end, at a scratch commit of its content: M8's target
   digests and litmus record derived in place, as scratch, then `./be
   model-check` and `./mvp/mvp verify` with every suite. Each verdict is
   compared with the last accepted ones; a changed verdict is the plan's
   stop 7.
2. Again before each range is staged, on its last integration tree,
   after its rebase on the base that it lands over: the whole set of
   inputs that the records bind (`mvp/verify/tools/litmus.py`, its
   `INPUTS`) is compared between the tree at which point 1 last ran and
   the integration tree, and any difference runs point 1 again there
   (S3-C's stop (i); the M20 design's 7.3 has the same points). Where
   the cut's lock differs from M21-3a's base (M20's roles, if M20's
   ranges land first), the role is first added over the cut's lock, by
   the same rule of the diff. A premise of section 2 that has moved is
   the plan's stop 14, whatever the comparison shows. Each run of point
   1 costs one `verify` with every suite, which took 20,853 s at M18's
   point of re-proof (`planning/mvp-m18-evidence.md`).
3. At the result's candidate: M8's target digests and litmus record
   derived from the responsible human's signed tree whose bound inputs
   equal the candidate's, never from an unsigned one, with their ledger
   pins refreshed (C-54, C-56, and M16-C06, as at M18's candidate); then
   the gates (7.4).

No target image changes with the lock: `openssl` builds nothing. A
later move of the host's `openssl`, or any other change of the lock or
the closure, is the plan's stop 7, for the responsible human.

## 7. The build

### 7.1 Work packages

| WP | Needs | Delivers | Exit |
| --- | --- | --- | --- |
| M21-3a | - | The tool lock's change (section 6): the role and its self-test case; the lock and the closure refreshed; the three pins, with their notes | The lock's check passes on the host and in the evaluator; a whole `./mvp/mvp check` from a clean clone, with every target image equal, byte for byte; the point of re-proof (section 6, point 1) |
| M21-3b | 3a | The shared module, `launch_report.py` (4.1): the CBOR subset, COSE_Sign1 with its vector mode, the calls of `openssl` and the conversion, the claims' schema, the stores' locks and durable writes, and the replay; the profile's page, `mvp/docs/launch-report-profile.md` (4.3); the module's self-test, in `launch-report-check` (4.8) | The self-test passes on the host and in the evaluator: the vector both ways and the published negatives, the conversion's cases, the decoder's refusals, and the replay on the log profile's test vector |
| M21-3c | 3b | The root, `lab-root.py`: its commands, its store's checks and test settings, the reservation with its two holds, the launcher with its inventory, the appraisal, the read, the report, the release, and `export`; the rows' driver, `mvp/tests/check-launch-report.py`, with the root's runs and cases; `launch-report-rows` in `mvp/tools.mk`, with the drift check, the no-input witness, and the equality row | On challenges that the driver writes itself, with no verifier: 5.2's runs 1 to 5 and 7 and 8, the reports of runs 1 to 4 signed and run 6's count the one after the ended one; 5.3's rows of the root: 13 and 14, 92 to 147, and those of 148 to 180 that the root's store, enrolment, and `export` give |
| M21-3d | 3c | The verifier, `report-verifier.py`, with its state's rule, its holds, `update-root`, and its record mode (4.2, 4.10); the driver's cases of the verifier; the bundle's additions, its byte-for-byte path, the scans, and the verdicts' projection (4.8); the wrapper's two commands, and its comment (4.12) | The reports of 5.2's runs 1 to 4 appraised and accepted, run 6's accepted, and the record mode run on them; the rest of 5.3 (rows 1 to 12, 15 to 91, and the verifier's, the bundle's, and `check-record`'s of 148 to 183); every row of 5.2 and 5.3 in `./mvp/mvp check`; a whole check from a clean clone, and `evaluate`, with the projection compared |
| M21-4 | M21-3, signed | The words and the gates: the claim's page and the ledger's set, with the ledger tool's form for M21's set (5.5); the guide's and the MVP README's lines; the disclosure's section; the glossary's and the roadmap's lines; the evidence context and the result's record (4.10); the evidence record; M8's target digests and litmus record derived for the candidate (section 6, point 3); the gates at one exact commit | The gates pass (7.4), and a whole `./mvp/mvp check` passes at the result's tree once the ledger names its evidence; the result's review round is answered |

A checkpoint report goes to the responsible human after each package;
none needs a decision. M21-3's packages are scratch commits of one
range, in a clone of its own, until that range, the build's, is
reviewed, checked, and staged; the responsible human signs it before
M21-4's range, the result's, is staged over it, so that the
candidate's records are derived from signed inputs (section 6, point
3).

### 7.2 The changes, by file, and what stays byte for byte

**New:**

- `mvp/tools/lab-root.py`, `mvp/tools/report-verifier.py`, and
  `mvp/tools/launch_report.py` (4.1);
- `mvp/tests/check-launch-report.py`, the rows' driver: it runs the root
  and the verifier on the rows of 5.2, makes the verifier's cases by
  signing reports with test keys from the real runs' records, makes the
  root's cases on copies of a real run's directory, and runs the drift
  check, the equality row, and the scan (4.8, 5.3). A test signer has no
  place in the root's own code;
- `mvp/docs/launch-report-profile.md`, the profile's page (4.3);
- at M21-4: `mvp/docs/claim-launch-report.md` and its rendering,
  `mvp/docs/claim-ledger-launch-report.md`;
  `planning/mvp-m21-evidence.md`; the launch's record under
  `mvp/results/` (4.10); and the candidate's gates' record.

**Changed:**

- `mvp/tools.mk`: the two targets and their joins (4.8);
- `mvp/mvp`: the two commands, and its comment's list of what it writes
  outside `build/` (4.12);
- `mvp/tools/lock/tool-lock.py`, `tool-lock.conf`, and `closure.txt`
  (section 6);
- `mvp/tools/evidence.py`: the bundle's additions (4.8);
- `mvp/docs/claim-ledger.json` and `claim-ledger.md`: the lock's three
  pins (C-20, M11-C01, M15-C01) and their notes at M21-3a, again at a
  repeat of the lock's change (section 6, point 2), and the set at
  M21-4;
- the records derived at the candidate (section 6, point 3):
  `mvp/verify/target-digests.txt` and `mvp/verify/litmus/sequences.txt`,
  with any litmus excerpt that the derivation writes again, and their
  pins and notes, C-54, C-56, and M16-C06, metadata alone;
- at M21-4: `mvp/tools/claim-ledger.py`, the form for M21's set and the
  cases of 5.5;
  `mvp/docs/guide.md`; `mvp/README.md`; `mvp/docs/ai-assistance.md`, the
  disclosure; and the planning pages' entries (`planning/glossary.md`,
  `planning/roadmap.md`, `planning/README.md`, and the navigation).

**Unchanged, byte for byte:** every path of M21-R1 (`mvp/src`,
`mvp/firmware`, `mvp/guest`, `mvp/scenarios`, `model/`, and
`bringup/`); `mvp/Makefile`; the five accepted files that the root and
the verifier run (2.1); `mvp/tools/gen-reference.py`;
`mvp/tools/make-control.py`, since the wrapper runs the two programs
directly, as it runs `tool-lock refresh`, and `mvp/tools.mk` gains no
fragment; the log profile and the reference manifest's format; every
target image (the boot images, the monitors, the guests, and the
firmware); the evaluator's `Containerfile`; and every claim page, and
every earlier set's claims, methods, and non-claims (S3-F.3): the pins
and notes named above change, and nothing else of those sets.

### 7.3 How the range lands

- **Two ranges**, developed on the branch `m21` (the plan's section 8):
  the build's, M21-3, and the result's, M21-4, each staged for the
  responsible human's sign-off, the build's first.
- **They land on `main` only after the release before M21's own is
  cut** (S3-F.3; stop (t)), rebased on that cut, with their own checks
  again (the plan's rule 13); before each is staged, the bound inputs
  are compared and the point of re-proof run again on any difference,
  the lock's change made again over a cut whose lock differs (section 6,
  point 2).
- **At that move, the premises of section 2 are read again**, a moved
  one being the plan's stop 14: the harness's six commands for each row
  of the root's table (the drift check runs them); the checker's
  interface, its verdicts, and its export; the oracle's saves and their
  schema; `check-boundary.py words --extra`; the reference manifest's
  `ranges` and run classes; the log module's `read_export()`,
  `encode()`, and `replay()`, which the verifier imports; the lock's
  state; and the ledger tool's rules for a further set.
- **Reviews:** three rounds, as the plan's rule 15 fixes them: one for
  this page with Revision 8, one for the build's range, and one for the
  result, each by an independent reviewer of another model family.

### 7.4 The gates

At the result's candidate, from clean checkouts: the plan's list, which
is the M18 plan's (the MVP's tool lock; `./mvp/mvp check`; `evaluate`;
the U-Boot rehearsal; `kernel-repro`; `./be model-check`; the model's
evaluator; `verify`, with every suite; the CHERI check, which runs at
the result with its record (the plan's rule 16); and the board's build
gate, which runs nothing on the board). No gate is added: the rows run
inside `check`, and so inside `evaluate`, whose existing comparison of
the host's outputs with the evaluator's takes the verdicts' projection
too (4.8). Beside them, as the plan has it:

- a whole `./mvp/mvp check`, which must pass from a clean clone at each
  commit of the design's range that changes `mvp/`: the disclosure's,
  and Revision 8's with the claim ledger's pin;
- at M21-3's end, the build's range's own checks (each label's whole
  check and `./be model-check` from a clean clone), before it is staged
  for the responsible human's sign-off (7.1);
- at M21-4, a whole `./mvp/mvp check` at the result's tree, once the
  ledger names its evidence.

After the result, its minor release follows by S3-F.4, with every gate
again; it is not one of M21's work packages.

### 7.5 Soft limits, by kind

Counted as the M18 design counts: added lines that are neither blank
nor comment alone, of each kind M21's own, from the commit before
M21-3's first, over the range as one diff. Data that a tool writes or
refreshes (the lock, the closure, the ledger's rendering) is not
counted. A soft limit is a point for re-evaluation, and never a cut to
the work: each is a stop when it is reached (the plan's stop 10), and
only the responsible human re-sets one. The basis is the trial's lines
of code, without blank, comment, or docstring lines (2.2), and the
estimates allow for the usual shortfall: M16's test tools came to 6,983
counted lines against their design's limit of 2,200 (the M18 design,
7.4). They were made again against the cases that the review's answers
add (5.3's rows from 93 to 183, the verifier's state rule and holds,
the key's check, the descriptor, the projection, and the bundle's
byte-for-byte path); they stay limits, never quotas.

| Kind | What it counts | Basis | Estimate | Soft limit |
| --- | --- | --- | --- | --- |
| The programs | `lab-root.py`, `report-verifier.py`, and `launch_report.py` | 1,463 | 2,300 to 3,600 | 4,000 |
| Their self-tests and the rows' driver | the programs' self-tests and `check-launch-report.py`, with every case | 1,364 | 3,500 to 7,500 | 8,500 |
| The rows, the wrapper, and the evaluator's comparison | `mvp/tools.mk`, `mvp/mvp`, and `evaluate.sh`'s comparison of the projection | none | 150 to 350 | 450 |
| The bundle's and the ledger's tools | `evidence.py` and `claim-ledger.py`, with their cases | M20's ledger change, about 40 | 300 to 1,300 | 1,500 |
| The lock tool | `tool-lock.py`'s role and its case | M11's `cross_ar` | 5 to 20 | 50 |
| Everything else | the monitor, the firmware, the guest, the scenarios, the model, the litmus tests, M-mode, and the five accepted files of 2.1 | none | 0 | 0 |

**This page** is held to 3,000 lines by the responsible human's `m21
design: 3000` of 2026-12-15. He re-set it from the plan's 900, to
1,400, to 1,600, and to 3,000: twice when the page had stopped at its
limit, and once when the review's answers were estimated to pass 1,600;
each time before any line past the limit was written. **Revision 8** is
held to 560 lines, by his `m21 revision 8: 560`; it has 473.

## 8. What the sign-off decides

The sign-off of this page's commit decides each of these by name, and
no more:

1. **The role that joins the tool lock, and its package** (section 6;
   the plan's section 13, "Named now"): `openssl`, `/usr/bin/openssl`,
   with Fedora 44's `openssl` `1:3.5.9-1.fc44` in the evaluator's
   closure, that role and that package alone; the lock tool's change
   that admits it; the refresh of the lock and the closure on this
   direction, at M21-3a and again over a cut whose lock differs, its
   diff changing nothing else; any further package the plan's stop 7,
   for his decision, never approved by this sign-off; and its point of
   re-proof, run again on any difference of the bound inputs.
2. **The names** (D-Q1, D-Q2): the three programs and the rows' driver,
   their commands (`update-root` and the verifier's `provision` among
   them), the stores' two settings, and the test store's settings file;
   the profile's identifier and its page; the claim's page (the plan's
   Q11), and the ledger's set `M21 candidate`.
3. **The builds:** what the root may enrol (4.5), and the evidence's
   two, `anchor` with GCC and with Clang (D-Q4).
4. **The readings:**
   - the plan's 5.2, step 3, read as fixing the emulator's command line:
     the root runs the accepted tools isolated, with the equality row
     that holds their results to the harness's (4.1);
   - its 5.3 ("accepts one algorithm alone") beside its 5.6 ("a
     published COSE vector, which it must verify"): the vector checked
     in a mode that only the COSE layer's self-test reaches (4.3);
   - M21-R9's "out of step", which takes a crash between the count's two
     writes, failing closed (4.7);
   - M21-R6's one challenge for each root, where the trial kept one for
     its store (4.2);
   - the stores' two kinds: a live store refused inside any repository,
     a work tree or a bare one, by its resolved path; and a test store,
     made in the build directory, alone admitting the test-only paths
     (4.1, D-Q8);
   - the plan's 3.1, item 6, of the two references' expected registers,
     where the runs differ in `r0` and the page (2.1);
   - the test-only paths of 4.8, each turned on by a test store's
     settings alone, the appraisal-only launch with no call of the
     signing function (4.8);
   - the verifier's own clock: the boot's identifier and its boot-time
     clock (4.2, D-Q3);
   - M21-R6's and M21-R7's "refusal", read as the refusal of a report
     whose signature verified under the enrolled key: a message that
     fails the preflight or the signature is no report of that root,
     and changes no state, so that a holder of records cannot end a
     root's challenge with a forgery (Revision 8, R8.4). The plan's 5.2,
     step 6, reads the same way, and the challenge still ends by expiry
     (4.2);
   - the MVP plan's stop condition 3, "a lock held across guest
     execution": the stores' lock is a workstation file lock, which the
     root holds while the emulator runs and which neither the guest nor
     the monitor sees or takes; no rule of the monitor is lifted (4.7).
5. **The sentences of 4.12,** each with its class: none made untrue,
   and the wrapper's comment brought up to date in the build.
6. **The soft limits** of each kind (7.5, D-Q7), and this page's own and
   Revision 8's: 3,000 and 560 lines, re-set by the responsible human
   from the plan's 900 and 500 before the text passed them (7.5), the
   page's last from 1,600 to 3,000 by his answer of 2026-12-15, which
   this sign-off names. The page has 2,092 lines; Revision 8 has 473.
7. **The evidence context** (4.10): the responsible human's commands,
   and its end (D-Q6).
8. **The claim's words** of 5.5, proposed now and decided at the
   result, with no count (D-Q5), and the ledger tool's form for M21's
   set that requires none.
9. **The trial's record**, held in this page, condensed (2.2), as the
   facts that the design rests on; the trial is evidence for no claim.

## 9. Questions, and their defaults

This page's own questions. Each default stands unless the responsible
human answers otherwise before the sign-off. The plan's Q1 to Q11 stand
at their defaults.

| # | Question | Default | The alternative |
| --- | --- | --- | --- |
| D-Q1 | The names | `mvp/tools/lab-root.py`, `mvp/tools/report-verifier.py`, and `mvp/tools/launch_report.py`, and the rows' driver `mvp/tests/check-launch-report.py`; the commands `./mvp/mvp lab-root` and `./mvp/mvp report-verifier`; the settings `BE_LAB_ROOT_STORE` and `BE_REPORT_VERIFIER_STORE` | Other names, given in the reply |
| D-Q2 | The profile's identifier | `urn:uuid:45689f53-eb2e-4101-bc32-fcd3a5d3b8b5`, minted once for version 1, its page holding the table of versions (4.3) | A `tag:` URI under a name that the responsible human holds and is content to see in every report, given in the reply |
| D-Q3 | The verifier's time limit, and its clock | 600 s for each root, by the boot's identifier and its boot-time clock (4.2) | Another limit; or the wall clock, which a change of the time moves |
| D-Q4 | The builds of the result's evidence | `anchor` with GCC and with Clang | `anchor` with GCC alone; or the three scenarios of the root's table with both compilers, six reports |
| D-Q5 | Counts in the claim's clause | None: the evidence record gives the cases' numbers, and the ledger's set takes a form that requires none (5.5) | Counts of tested reports, runs, and releases, from a counts' record of the check, as M18's set has its counts: a larger change of the ledger tool |
| D-Q6 | The evidence context's end | Once the result is signed, its key retired at the verifier and its store deleted; its public key kept in the record (4.10) | Its key kept, for reports after the result, under its own counter context |
| D-Q7 | The soft limits | 7.5's | Others, by kind |
| D-Q8 | The stores' kinds | Two: a live store, refused inside any repository; a test store, made by the checks in their build directory, which alone admits the test-only paths (4.1) | One kind, every store refused inside a repository: the checks' stores then outside the checkout, where the plan's 5.6 has them in the check's build directory |

## Review record

One independent, read-only, automated review round reads this page with
Revision 8 before they are staged (the plan's rule 15), by a reviewer of
another model family: [[REVIEW]]. The findings and their disposition are
in the design's review packet, in the project's internal records.

## Status record

```text
mvp_m21_design=accepted-if-its-proposing-commit-is-on-the-public-main-with-the-responsible-human's-sign-off;otherwise-proposed
mvp_m21_design_rests_on=the-M21-plan;the-trial's-record;Revision-8
mvp_m21_design_root=a-launcher-of-its-own-over-the-harness's-six-commands;one-attempt;the-accepted-tools-run-isolated;the-emulator's-read-of-stream-0
mvp_m21_design_report=an-EAT-in-CBOR;COSE_Sign1;ESP256;Fedora-44's-openssl-3.5.9;a-profile-of-the-project's-own;urn:uuid:45689f53-eb2e-4101-bc32-fcd3a5d3b8b5
mvp_m21_design_programs=mvp/tools/lab-root.py;mvp/tools/report-verifier.py;mvp/tools/launch_report.py;mvp/tests/check-launch-report.py
mvp_m21_design_stores=named-explicitly;absolute;no-link;0700;the-caller's-own;a-live-store-refused-inside-any-repository;the-two-apart;one-lock-file;test-settings-in-a-test-store-alone;test-stores-in-the-build-directory-removed-on-every-exit
mvp_m21_design_counters=two-records-bound-to-the-context;checked-whole;a-crash-between-them-fails-closed;provision-again-on-a-fault-alone;a-floor-for-each-scenario's-name-kept-across-rollover
mvp_m21_design_verifier=one-lock-for-each-whole-command;durable-before-it-speaks;a-preflight-then-the-plan's-order;a-refusal-before-the-signature-changes-no-state;private-copies-read-once;authorization-by-key;update-root-keeps-the-replay-state
mvp_m21_design_records=a-projection-with-path-tokens;the-report-and-its-capture-byte-for-byte-in-the-bundle;a-verdicts'-projection-compared-by-evaluate;the-launch-record-a-gates'-record-of-the-candidate's-tree
mvp_m21_design_tool_lock=one-role-openssl;one-package;the-refresh's-diff-nothing-else;a-point-of-re-proof;again-on-any-difference-of-the-bound-inputs
mvp_m21_design_work_packages=M21-3a-the-tool-lock;M21-3b-the-shared-module;M21-3c-the-root-and-the-rows'-driver;M21-3d-the-verifier-and-the-bundle;M21-4-the-words-and-the-gates;the-build's-range-signed-before-the-result's
mvp_m21_design_authorizes=M21-3-and-M21-4;under-emulation
mvp_m21_design_decides=the-openssl-role-and-its-package;the-names;the-builds;the-readings;the-sentences-of-4.12;the-soft-limits;the-evidence-context;the-claim's-words;the-trial's-record
mvp_m21_design_questions=D-Q1-to-D-Q8-at-their-defaults
mvp_m21_design_limit=3000-lines;the-responsible-human's-answers-of-2026-12-15
mvp_m21_design_claim=none-before-the-result;mvp/docs/claim-launch-report.md;no-count
mvp_m21_design_board=nothing
mvp_m21_design_sent=nothing
```
