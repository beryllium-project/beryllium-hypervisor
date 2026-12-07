<!-- SPDX-License-Identifier: GPL-3.0-only -->
<!-- Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com> -->

# The mapping and invalidation protocol: the M16 candidate's claim

This page is the single statement of the claim for the M16 candidate,
the mapping and invalidation protocol, under emulation. It is not part
of MVP 1.0: the release's claim is [claim.md](claim.md), the M11
candidate's, the physical boundary's, is
[claim-boundary.md](claim-boundary.md), and the M15 candidate's, the
first device path's, is [claim-device.md](claim-device.md). This page
changes none of them, and no image of the release is a `remap` image.
The words below are those that the
[M16 design](../../planning/mvp-m16-design.md) fixes (its 4.18, "The
words"), unchanged. The design opens their two paragraphs with the
labels "Clause." and "Limit."; here the first blockquote is the clause,
and the second follows the heading "Required limit". Each count in the
clause is the candidate's gates' record's
([Where the evidence is](#where-the-evidence-is)); until the gates have
run, it is written `[n]`. The litmus tests of which the limit speaks,
M1 to M5 with their controls, come with the candidate's commit
([Where the evidence is](#where-the-evidence-is)).

> Under emulation, in one fixed scenario (`remap`), with the pinned
> emulator, firmware, and guest, the monitor changed the G-stage
> mappings in force for a VS domain while the system ran, among states
> that were declared with the configuration and checked and sealed
> before any hart started, one change at a time. In each of 9 tested
> changes, by the guests' own accounts and by a witness that read the
> machine after it had stopped: after a guest's first refused access to
> a page that the change withdrew from its VS domain, no access of that
> guest to the page succeeded until a later change gave it again; no
> guest that held a page saw its contents change in a state that gave no
> VS domain the right to write it; and at the end the page held the last
> value that its one writer had stored, and each changed hart's G-stage
> root was the root of the state in force. In each of 9 tested
> failures of a step, by the same witnesses, the run ended, and no VS
> domain reached what the failed change would have given it. That no
> guest can use a right to a page that a change withdraws, once any
> guest can use a right to that page that the change gives, is proved
> about an abstract model of the protocol, under premises that are
> named.

## Required limit

> The pinned emulator empties a hart's translation cache at every fence,
> at every write that changes `hgatp`, and at every passage between a
> guest and HS mode, where a real hart need not. So no run shows that a
> fence is needed, or that its operands are wide enough: that the fence
> is made, and covers a change of root, rests on a rule of the image
> checker and on the proof about the abstract model. Nothing is shown of
> a real translation cache, or of the tagging of translations by VMID. A
> change binds a guest. It does not bind HS-mode code on a breached
> VS-domain hart, whose reach is its hart's physical access profile,
> built for the union of the declared states and the same before a
> change and after it; such a hart can record a fence that it did not
> make. A breached control hart can ask for any declared state at any
> time, so against it the guests are bounded by the union, and not by
> the state in force. The proof is about an abstract model, and not
> about the monitor's code: its interleaving of the harts' steps is
> sequentially consistent, its ordering premises are discharged by
> litmus tests on the compiled sequences, and its other premises, the
> hart's translation hardware and the firmware's configuration among
> them, are named and not proved. The changes start at ticks that the
> scenario fixes; no guest asks for one, and no vocabulary for asking
> exists. Declared pages alone change, and only pages that user programs
> map. Every failure of a step ends the run; a change that names a VS
> domain that no longer runs fails. A page that passes between VS
> domains keeps its contents, along a declared flow. The measurement log
> names the configuration, its declared states and changes among it, and
> never the state in force. The device side is specified and not built:
> no unit's reach changes, and no enforcing element is directed. The
> negative cases' images are built with one toolchain and run on one
> machine row, the hostile-monitor images on both rows. Nothing ran on
> the board.

## The candidate

The candidate is one tree of this repository:
`c1807c6801ce1fb66ee7d523e47e2e7934cf9481`, the tree at which the gates
passed on 2026-12-07. The ledger names it. It is named by its tree
because the responsible human's sign-off gives a commit another name and
keeps its tree: `git log --format='%H %T'` finds the commit of this line
that has it.

The gates' records are under `mvp/results/`:

- `20261207-m16-candidate/`
  ([rc.txt](../results/20261207-m16-candidate/rc.txt)): the tool lock,
  `check`, `evaluate`, the U-Boot rehearsal, `kernel-repro`,
  `model-check`, and the model's evaluator. Each claim row of the
  ledger's fourth set cites its `MANIFEST.sha256`;
- `20261207-cheri-check-m16-candidate/`
  ([README](../results/20261207-cheri-check-m16-candidate/README.md)):
  the CHERI check;
- `20261207-verify-m16-candidate/`
  ([README](../results/20261207-verify-m16-candidate/README.md)):
  `verify`, with every suite, the litmus suite's verdicts on M1 to M5
  and their controls among them.

The records name the candidate's commit as it was when the gates ran,
before its sign-off, and the same tree.

## Where the evidence is

The claim ledger holds this claim's rows as a set of their own, its
fourth, apart from the release's, from the M11 candidate's, and from the
M15 candidate's: [claim-ledger-mappings.md](claim-ledger-mappings.md),
rendered from [`claim-ledger.json`](claim-ledger.json). Each part of the
clause has a row with its methods and its evidence, each artifact with
its SHA-256; each sentence of the limit has a row with a note.
`tools/claim-ledger.py check` checks that set, and that its parts are
this page's clause and its sentences this page's limit, word for word.
It also checks that each count in the clause is written `[n]` until
the set cites the gates' record; then that one of the clause's rows
cites the record's `MANIFEST.sha256`, so that the ledger binds it; that
the record's `host/records/remap-counts.txt` is, line for line, the
record that the check derives again, from the candidate's tree and from
the runs and judge's records that the gates' record holds; and that
each count is its kind's total there.

The design's 4.18 says what one unit of each count is. A tested change
is one change of one passing run of `remap`'s own rows; those are three
runs, on `k3-like` with GCC and with Clang and on `k3-like-smepmp` with
GCC, and each makes the scenario's three changes. A tested failure is
one passing run of a test of the design's 5.3 in which a step of a
change fails, the run ends, and nothing is given, and whose control
shows otherwise. The list of 5.3's cases,
[`tests/remap-cases.json`](../tests/remap-cases.json), names the pairs
of tests and controls that are counted; a run that ends for another
reason while a change is under way, as when a guest fills its ring, is
not counted, and neither is a test that has no control of its own. The
[guide](guide.md)'s section 14 names each counted pair.

The counts' record, which `tests/check-remap.py counts` writes in
`check` from `remap`'s own runs and the test rows' runs, opens with its
schema and the SHA-256 of the test rows' declaration, of the list of
5.3's cases, and of `remap`'s expectation. It then has a `changes` line
for each of `remap`'s own runs, with the number of the scenario's
changes; a `failure` line for each counted test, and a `paired` line for
each of that test's controls, each with its case; each line names the
attempt that passed and the SHA-256 of that attempt's judge's record.
Its last line gives the two totals. The evidence bundle derives the same
lines again from the runs that it holds, and refuses a record that
differs. A gates' record holds the counts' record,
`host/records/remap-counts.txt`, and each judge's record that its lines
name, under `host/qemu/` and `host/qemu/remap-tests/`, as the build
wrote it, so that each line's SHA-256 can be checked there.

The litmus tests M1 to M5, with their twelve controls, come with the
candidate's commit, which derives the litmus record with its `remap`
set. From that commit on, they are under `mvp/verify/litmus/`, and
`./mvp/mvp verify` runs them, each test expected `Never` and each
control `Sometimes`.

The evidence record is
[`planning/mvp-m16-evidence.md`](../../planning/mvp-m16-evidence.md).
The [guide](guide.md)'s section 14 says how `remap`'s runs and its test
rows are made and read. Every part of the claim is read with the
[required limit](#required-limit).
