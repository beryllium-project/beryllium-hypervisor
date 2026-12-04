<!-- SPDX-License-Identifier: GPL-3.0-only -->
<!-- Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com> -->

# The first device path: the M15 candidate's claim

This page is the single statement of the claim for the M15 candidate,
the first device path, under emulation. It is not part of MVP 1.0: the
release's claim is [claim.md](claim.md), and the M11 candidate's, the
physical boundary's, is [claim-boundary.md](claim-boundary.md); this page
changes neither, and the released images have no device path. The words
below are those that the [M15 design](../../planning/mvp-m15-design.md)
fixes (its 4.17, "The claim's words"), with one statement of the clause
narrowed and eight sentences added to the limit. The responsible human
decided on 2026-12-02 that the statement is narrowed and that the limit
gains sentences on six subjects; seven of the eight are on those
subjects, one of them wider than its subject, and the eighth is on a
subject that he did not name. The section
[Where these words differ from the design's](#where-these-words-differ-from-the-designs)
lists each, and the sign-off of M15's result decides them as they
stand. Each count in the clause is the candidate's gates' record's
([Where the evidence is](#where-the-evidence-is)); until the gates have
run, it is written `[n]`. In the two blockquotes, 4.7 is a section of
the design, R5.5 a section of Revision 5 of the
[security model](../../planning/security-model-v1.md), and I32, I36,
and I37 are three of that revision's invariants.

> Under emulation, in one fixed scenario (`io-service`) on QEMU's `virt`
> machine at the pinned build, with its system IOMMU model, the pinned
> firmware, and the pinned Linux guests, by a witness outside the
> machine (its memory, its devices' and harts' registers, and the disk's
> image file, read after it had stopped): each of 73 tested requests of
> the assigned NVMe function that was aimed outside its recorded reach
> read nothing and changed nothing; each of 20 tested messages of the
> function that was aimed anywhere but its route's delivery point made
> nothing pending and changed nothing; its tested interrupts were
> delivered to its owner's guest interrupt file and nowhere else; in
> each of 77 tested boots its first handoff passed through quiesced,
> cleared, confined and routed, and exposed, in that order, once, by the
> boot code's own record, checked offline; in each of 2 tested pauses
> and terminations of its owner it was stopped before the pause or the
> termination was reported done; and each of 8 tested attacks of the
> I/O service VS domain on the VS domain that it serves left the
> canaries in that VS domain's private memory unchanged.

## Required limit

> Nothing is claimed of hardware, of the K3, or of a board, and nothing
> of every request, message, or attack: the claim speaks of each tested
> one. Of the private memory of the VS domain that is served, the
> witness reads the canaries, eight pages at the base of that VS
> domain's window, below the memory that its tree gives its guest, and
> no more: the copies that its own program makes of the service's
> answers are not read. The clause's counts leave out the tested
> accesses for which no witness could tell the test from its control,
> or none reads the target, so that what the clause would say of each
> rests on the model's record of its refusal alone: the two transfers
> and the message aimed at hart 0's M-level interrupt file, which no
> witness reads, in a test or in its control; the two transfers that
> would read hart 1's guest interrupt file 1 and hart 2's S-level
> interrupt file, one each, since an interrupt file answers every read
> with zeros, which the disk's blocks that they would fill hold
> already; the transfer that would write the model's command queue from
> its tail on, slots that no rule of its test reads; and the message
> aimed at the M-level interrupt controller's port for messages, since
> the firmware delegates the source that the message names to the
> S-level controller, and a controller makes nothing pending for a
> source that it has delegated. The emulator's IOMMU model is trusted,
> and its correctness is not shown. So are Revision 5's other new
> trusted rows on which `io-service` rests (R5.5): the boot code of
> hart 0 and of the owner's hart, which writes the state of I32 before
> its own hart's activation, and the confinement of every hart, which
> keeps that state from every hart after it; the interrupt controllers,
> and whatever writes the routes, the firmware among them, which writes
> the controllers' delegation and message addresses without their lock;
> the platform description, its generator, and its offline check, and
> the offline check of the state read back; the boot chain, for the
> state in which it leaves every device, the function's own reset, for
> what it clears, and the path between the function and what it
> addresses, through the model, for bringing to an end every request
> that was issued before, whether or not the model has passed it; the
> devices, and the holders of devices, that no configuration of the
> project's controls; and the platform's reset. R5.5's row on whatever
> performs control operations, and accesses made for an owner, is not
> engaged here: none is made for the owner (4.7). The witness's reads
> of the stopped machine are made by a tool of the project's through
> the emulator's own monitor interface; that tool, the harness that
> runs each row, the checker of each run's console capture, the judge
> that compares what was read, that capture, and the disk's image file
> with each row, and the tests' declaration, with the list of the
> design's cases that it must meet, are trusted for the evidence. No
> read of the machine checks the fields of the platform description
> that its offline check lists as ones that its reads cannot show,
> among them what the description says of a master's requests, of
> whether it picks its identity, of its coherence, reach, and reset, of
> what an element applies to, and of a device's persistent state: those
> rest on the description's table of the emulator's machine, which
> cites the emulator's source at its pin. The masters that pass no
> enforcing element are named, with what they can reach: both interrupt
> controllers, whose messages can reach every interrupt file, at
> addresses that only M-mode and the boot code write; the
> firmware-configuration device, whose DMA can reach, untranslated, all
> of memory and every device's registers and controls, the monitor's
> memory and M-mode's, the state of I32, and every interrupt file among
> them, though nothing drives it after the boot chain; and the IOMMU
> model itself, whose own reads and writes go where its state directs,
> in the tables' extent alone. Every statement of the clause holds only
> while they leave those alone. The unit's owner is named as able to
> change what a later boot runs (I37 (c)). Revision 4's attacker on the
> owner's hart keeps that VS domain's unit (I36 (b)). After the unit is
> exposed, only its owner's hart stops it, at the owner's pause,
> termination, shutdown, or failure; a run that fails in any other way
> ends by hart 0's request for shutdown, and nothing is done to the
> unit first, as when hart 0 fails in a later step of its own boot
> work, which no test seeds. A stop of the unit that does not complete
> fails the run, with the function still running, as its test finds it.
> This machine cannot show, and the claim does not speak of: an IOPMP,
> which it does not model; a request that calls itself translated; a
> fetch by a device; a device that picks its own identity; an identity
> that a register field sets, since the machine has no bridge; caches,
> so neither a master that is not coherent with the harts nor an
> owner's cache-block operations; a clock or transceiver control of one
> device; and a system reset, since none executes in a run: not in the
> middle of a handoff or of a transfer, with an interrupt pending or a
> route installed, or with a master that issues requests from the reset
> on. Two forms of the function's requests at its own registers have no
> test: a transfer aimed at its own BAR0's address, which the
> emulator's NVMe model refuses before any translation, and a read of
> its own BAR0 through another address, which the emulator answers with
> zeros; neither could tell a test from its control. M15 builds no
> restart of an owner with its unit kept, and no second assigned unit.
> The design's own choices leave out, as the sign-off of the design
> accepted: a table in an owner's memory that an element reads for the
> master, since the model reads only tables of its own; and the state
> in force after a reset that an owner asked for, since no owner is
> granted one. Stage 1's theorems are not asserted of `io-service`'s
> images: their hart 0 starts the I/O service VS domain's hart first
> and waits for its arming, and their owner's monitor serves two kinds
> of fault that those theorems do not describe. The test images are
> built with GCC alone and run with plain PMP, and the images of the
> seven tests with a hostile monitor run with Smepmp too;
> `io-service`'s own runs use both toolchains. Availability is outside
> the claim.

## Where these words differ from the design's

The design's 4.17 fixed the clause and the limit before the build, and
the design's page is not edited. On 2026-12-02 the responsible human
decided that this page narrows the clause's last statement, and that
its limit gains sentences on six subjects (the
[M15 plan](../../planning/mvp-m15-plan.md)'s stop 12: a claim text that
changes before the result): what the witness reads of the served VS
domain's memory; a run that fails after the unit is exposed; hart 0's
M-level interrupt file, which nothing outside M-mode reads; the two
forms of NC-13 that have no test; the evidence's own trusted tools; and
the test images' toolchain and machine rows. The sentences' words are
this page's. Seven of the eight are on those subjects, a run that fails
taking two. One of the seven is wider than its subject, and the eighth
is on a subject that he did not name; each says so below. The sign-off
of M15's result decides the eight as they stand.

The design's blockquotes open with the labels "Clause." and "Limit.";
here the first blockquote is the clause, and the second follows the
heading "Required limit". Each difference, in the order in which it
appears:

- **The clause's last statement.** The design: "left that VS domain's
  private memory unchanged". Here: "left the canaries in that VS
  domain's private memory unchanged". The tests' witness reads the
  canaries of that memory, and no more of it (the design's 5.2, item 8:
  "Witness: the canaries of the served VS domain, unchanged").
- **"Of the private memory of the VS domain that is served, …"**
  Added: what the witness reads of that memory, and what it does not.
- **"The clause's counts leave out the tested accesses …"** Added:
  the tested accesses that the clause's counts leave out, and why. The
  design's NC-15 and NC-28 aim at hart 0's M-level file, which nothing
  outside the machine can read; NC-15 also has the function read two
  other interrupt files, whose zeros no witness can tell from a refusal;
  a row of NC-14 and NC-25 has it write the model's command queue from
  its tail on, which no rule of that row reads; and NC-29 has it send a
  message to the M-level controller's port, which makes nothing pending
  for the delegated source that the message names. The refusal of each
  is shown by the model's records alone. The subject that he named was
  hart 0's M-level interrupt file: the sentence is wider since the
  review of the tools and the words and the reading of each counted
  unit, which set the other four accesses apart.
- **"The witness's reads of the stopped machine …"** Added: the
  evidence's own trusted tools.
- **"No read of the machine checks …"** Added: the fields of the
  platform description that its offline check lists as ones that its
  reads of the machine cannot show, with seven of them named. It is on
  none of the six subjects: this page adds it, beside the sentence on
  the evidence's own tools.
- **"After the unit is exposed, …"** Added: what happens to the unit
  when a run fails after the unit is exposed. The design's 4.9 gives
  the stop to the owner's hart, and its 4.8 has hart 0 write none of
  the unit's state once the owner's hart has started; what follows a
  failure of hart 0's own after *go* is read from them (the MVP
  README's open item 159).
- **"A stop of the unit that does not complete …"** Added: the design's
  4.9, "A stop that fails fails the run", with what its test finds.
- **"Two forms of the function's requests at its own registers …"**
  Added: two forms of the design's NC-13 that the emulator cannot show,
  which the MVP README's open item 155 left to these words.
- **"The test images are built with GCC alone …"** Added: the tests'
  toolchain and PMP modes (the MVP README's open item 157).

Each added sentence follows the design's sentence that it adds to; no
other sentence of the design's is changed or moved.

## The candidate

The candidate is one tree of this repository:
`c1ab1ee8774270d632934961ba7e092bebb112a1`, the tree at which the nine
gates passed on 2026-12-03 and 2026-12-04. The ledger names it.
It is named by its tree because the responsible human's sign-off gives
a commit another name and keeps its tree: `git log --format='%H %T'`
finds the commit of this line that has it.

The gates' records are under `mvp/results/`:

- `20261204-m15-candidate/`
  ([rc.txt](../results/20261204-m15-candidate/rc.txt)): the tool lock,
  `check`, `evaluate`, the U-Boot rehearsal, `kernel-repro`,
  `model-check`, and the model's evaluator. Each claim row of the
  ledger's third set cites its `MANIFEST.sha256`;
- `20261204-cheri-check-m15-candidate/`
  ([README](../results/20261204-cheri-check-m15-candidate/README.md)):
  the CHERI check;
- `20261204-verify-m15-candidate/`
  ([README](../results/20261204-verify-m15-candidate/README.md)):
  `verify`.

The records name the candidate's commit as it was when the gates ran,
before its sign-off, and the same tree.

## Where the evidence is

The claim ledger holds this claim's rows as a set of their own, its
third, apart from the release's and from the M11 candidate's:
[claim-ledger-device.md](claim-ledger-device.md), rendered from
[`claim-ledger.json`](claim-ledger.json). Each part of the clause has a
row with its methods and its evidence, each artifact with its SHA-256;
each sentence of the limit has a row with a note.
`tools/claim-ledger.py check` checks that set, and that its parts are
this page's clause and its sentences this page's limit, word for word;
and, until the set cites the gates' record, that each count in the
clause is written `[n]`; then, that one of the clause's rows cites the
record's `MANIFEST.sha256`, so that the ledger binds it, and that each
count is its kind's total in that record's `host/records/io-counts.txt`.

That record, which `tests/check-io.py counts` writes in `check` from the
test rows' runs and `io-service`'s own runs, opens with its schema, the
SHA-256 of the test declaration, of the list of the design's cases, of
the platform description, and of the test header, and what one unit is.
It then gives each unit of each count, with its row, its run, and the
design's cases of that row for which it counts; the units that the
counts leave out, those that the limit names, apart, each with a word
for its reason; each test run that gives no unit other than a boot, with
the counts that its cases feed, or that they feed none; and each count's
units, runs, and cases. Its last line gives the five totals and the
units apart. A reader derives it again from the gates' record alone,
with the candidate's tree checked out and RECORD the record's directory:

```sh
python3 -I -B mvp/tests/check-io.py counts \
  --tests mvp/scenarios/io-service/tests.json \
  --runs RECORD/host/qemu/io-tests --own RECORD/host/qemu
```

The evidence record is
[`planning/mvp-m15-evidence.md`](../../planning/mvp-m15-evidence.md).
The [guide](guide.md)'s section 12 says how the device path's runs are
made and read. Every part of the claim is read with the
[required limit](#required-limit).
