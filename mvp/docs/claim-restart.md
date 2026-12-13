<!-- SPDX-License-Identifier: GPL-3.0-only -->
<!-- Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com> -->

# Restart, notifications, and a management vocabulary: the M18 candidate's claim

This page is the single statement of the claim for the M18 candidate:
restart, notifications, and a management vocabulary, under emulation.
It is not part of MVP 1.0: the release's claim is [claim.md](claim.md),
the M11 candidate's, the physical boundary's, is
[claim-boundary.md](claim-boundary.md), the M15 candidate's, the first
device path's, is [claim-device.md](claim-device.md), and the M16
candidate's, the mapping and invalidation protocol's, is
[claim-mappings.md](claim-mappings.md). This page changes none of them,
and no image of the release is a `restart` image. The words below are
those that the [M18 design](../../planning/mvp-m18-design.md) fixes (its
5.5, "The claim's words, for the result"), unchanged. The design gives
the limit as a list of sentences; here they are one blockquote, after
the heading "Required limit", the same sentences in the same order. They
are read beside MVP 1.0's required limit
([claim.md](claim.md#required-limit)), and the earlier candidates' pages
and limits stand as they are. A section number inside the two
blockquotes, "4.2" or "4.9", names a section of that design. Each count
in the clause is the candidate's gates' record's
([Where the evidence is](#where-the-evidence-is)); until the gates have
run, each is written with its own letter: `[n]`, `[m]`, `[p]`, `[k]`,
and `[j]`; then each is that record's total, in groups of three digits
where it has more than three.

> In the `restart` scenario, in the tested runs under emulation and with
> honest HS code, each of 2 tested restarts, stopped at its completion
> point, had placed again its VS domain's kernel Image and device tree
> as measured at launch, read there by a witness outside the monitor,
> with none of the 13,108,220 canary words that its earlier run wrote in
> its window and its response page left; each of 15 other tested
> restarts reached its new run's init; each of 18 tested requests
> outside its grant was refused; and each of 53 tested notifications was
> made pending only at the receiver that the sealed configuration binds.

## Required limit

> The restarts were tested under emulation alone; the board is not
> established. The emulator does not show that a fence of 4.2 is needed.
> What a restart keeps by design: the FP and vector state, which the
> guest cannot reach at an entry; `hstateen0`; a peer's bits that an
> earlier run set, and a page that a peer wrote for it (4.9). A panic of
> a restartable VS domain's guest restarts it, since its kernel makes
> the same call as for a clean reboot. HS-mode code on a breached
> control hart can pause, resume, or terminate any VS domain, and
> restart a restartable one, in a phase that allows it, and set any bit
> that a binding names, the restart's among them, at any time. HS-mode
> code on a breached VS-domain hart can fake its own restart, run any
> bytes in its own window, and raise its own doorbell; nothing is said
> of its VS domain's state. The statements of the measured bytes and of
> the bound bits are of an honest restarting or receiving hart. A peer
> is told of a restart only by its notice, where a binding names one.
> Other effects of an authorized lifecycle action can be observed
> without a binding: the answers to the peer's own requests, the
> clearing of a page that the restarted VS domain wrote, and the time
> (4.9). No order is promised between a restart's stores and a peer's
> loads. A doorbell interrupt is no evidence of a notification: a guest
> can raise its own. The word that FID 5 returns is. A restart is not
> measured: the log and its registers are those of the launch. Stage 1
> is not asserted of `restart`'s images.

## The candidate

The candidate is one tree of this repository:
`8a3e3456153eef81ed03a1d1db1a5aa0e7cd749d`, the tree at which the gates
passed on 2026-12-13. The ledger names it. It is named by its tree
because the responsible human's sign-off gives a commit another name and
keeps its tree: `git log --format='%H %T'` finds the commit of this line
that has it.

The gates' records are under `mvp/results/`:

- `20261213-m18-candidate/`
  ([rc.txt](../results/20261213-m18-candidate/rc.txt)): the tool lock,
  `check`, `evaluate`, the U-Boot rehearsal, `kernel-repro`,
  `model-check`, and the model's evaluator. Each claim row of the
  ledger's fifth set cites its `MANIFEST.sha256`;
- `20261213-cheri-check-m18-candidate/`
  ([README](../results/20261213-cheri-check-m18-candidate/README.md)):
  the CHERI check;
- `20261213-verify-m18-candidate/`
  ([README](../results/20261213-verify-m18-candidate/README.md)):
  `verify`, with every suite.

The records name the candidate's commit as it was when the gates ran,
before its sign-off, and the same tree.

## Where the evidence is

The claim ledger holds this claim's rows as a set of their own, its
fifth, apart from the release's and from the M11, M15, and M16
candidates': [claim-ledger-restart.md](claim-ledger-restart.md),
rendered from [`claim-ledger.json`](claim-ledger.json). Each part of the
clause has a row with its methods and its evidence, each artifact with
its SHA-256; each sentence of the limit has a row with a note. No row's
method is a proof: the clause states tested runs alone, and nothing of
the model of the lifecycle that `./be model-check` checks.
`tools/claim-ledger.py check` checks that set, and that its parts are
this page's clause and its sentences this page's limit, word for word.
It also checks that the clause has its five counts, once each and in
that order, each written with its letter until the set cites the gates'
record; then that one of the clause's rows cites the record's
`MANIFEST.sha256`, so that the ledger binds it; that the record's
`host/records/restart-counts.txt` is, line for line, the record that the
check derives again, from the candidate's tree and from what the gates'
record holds of the runs (each suite's summary, and each attempt's row
in `attempts.tsv`, console, boundary record, capture check's record, and
judge's record) and of the log references; and that each count is its
kind's total there, in groups of three digits where it has more than
three.

The design's 5.5 says what one unit of each count is:

- **A tested restart of `[n]`** is one passing run of the test row
  `t-canary` (the design's 5.3, rows 1 and 17), on `k3-like` or on
  `k3-like-smepmp`. Its one test switch, `STOP`, cuts VS domain 1's
  restart at its completion point, when every check that the restart
  makes has passed and before its report: the hart ends the boot by the
  monitor's failure path, with a register word that names the stop. A
  witness outside the monitor, `tests/qemu_oracle.py`, then reads the
  stopped machine. The judge, `tests/check-restart.py`, requires VS
  domain 1's window to hold the build's kernel Image and device tree,
  each at its place, and every other word of the window to be zero, and
  its response page to be zero. Each unit is paired with its image and
  with the as-placed ranges of that image's log reference, the one that
  judged the run ([log-profile.md](log-profile.md)).
- **A canary word of `[m]`** is one word that VS domain 1's guest wrote,
  in its run before that restart, in its response page (`0x84001000`)
  or in memory that its kernel reported free, which lies in its window,
  as the guest's own lines report. The judge's rule above leaves none of
  them.
- **A tested restart of `[p]`** is one restart of VS domain 1 in one of
  `restart`'s own runs under the boundary: three runs, on `k3-like`
  with GCC and with Clang and on `k3-like-smepmp` with GCC, each the
  chain of [`scenarios/restart/steps.json`](../scenarios/restart/steps.json),
  in which VS domain 1 is restarted by VS domain 0's request, by its own
  reboot, and by its kernel's panic (the design's 5.2, runs 3, 4, and
  6). Each is counted where hart 0's line that the restart completed
  (`DOMAIN_RESTARTED`) is followed by the first line of the new run's
  init. No restart of a test row is among them.
- **A tested request of `[k]`** is one that hart 0 refused with
  `SBI_ERR_DENIED`, by the design's 4.4, check 3 (no grant, no binding,
  a bit that the binding does not name, or the caller itself), as its
  audit line shows, paired with its requester's own account of that
  answer. A request refused for its target's state, or for a parameter,
  is not among them.
- **A tested notification of `[j]`** is a notify that hart 0 answered
  with success, once the receiver's own hart had made its bits pending,
  or a restart's notice that its receiver's hart made pending, each by
  hart 0's line. Each one all of whose bits the receiver's guest then
  took, by FID 5, is also counted apart, as taken. One take can credit
  several notifications whose bits coalesced in the receiver's word,
  each counted once as taken, by the console's order of their lines and
  the take's.

The runs that the counts read are `restart`'s own runs and the runs of
its rows, but those that the record's rule leaves out (below): tests,
controls, and paths of the design's 5.3, row 15, among them. Some of
those rows are built on seven test scenarios
(`scenarios/restart/test-scenarios/`), each `restart` with its grants or
its bindings changed: a configuration of its own, with an image of its
own; some of the tested requests and notifications are theirs. That the
clause's "In the `restart` scenario" counts the runs of those rows is a
reading, which the responsible human's sign-off of the result decides.

The counts' record, which `tests/check-restart.py counts` writes in
`check` from `restart`'s own runs and its rows' runs, opens with its
schema and the SHA-256 of the rows' declaration
([`scenarios/restart/tests.json`](../scenarios/restart/tests.json)), of
the list of the design's cases
([`tests/restart-cases.json`](../tests/restart-cases.json)), and of
`restart`'s expectation; then the rule by which it reads "with honest HS
code": no run of a hostile-monitor row (the design's 5.3, row 16), no
boundary-off copy, and no test switch but `STOP`, which changes nothing
before the completion point. Each run that the rule leaves out is an
`apart` line, with its reasons and its switches. A run is a boundary-off
copy only where three things say so: its attempt's row in
`attempts.tsv`, its boundary record, and the run's declared boundary (a
row's run is declared off where the row's name ends `-off`, and one of
`restart`'s own runs where its machine is `rva23` or `plic`). Each unit
is a line, its word first (`n`, `m`, `p`, `k`, or `j`), that names the
attempt that passed and the SHA-256 of that attempt's judge's record,
the VS domain and its run, and the unit's own fields; a line `none`, a
restart of `restart`'s own runs whose new run printed no line of its
init before its boot ended, is a line that no count takes. The last line
gives the five totals, the taken notifications, and the runs put apart.
Each total is the number of its word's lines, but `[m]`, which is the
sum of the `m` lines' `words=`. The counter writes the record only where
each run that it counts has an attempt that passed, by its suite's
summary, by its row in `attempts.tsv`, and by its judge's record (its
last line exactly `BE_MVP_RESTART: PASS findings=0`), and that attempt's
console is the capture that its row names. It writes nothing otherwise,
and nothing where a row's run is missing from its suite or where, for
any run, its attempt's row, its boundary record, and its declared
boundary disagree. The evidence bundle holds the record's head to the
tree, each unit line to an attempt that it holds and that passed, and
its last line to its form; it does not count again. It holds the log
reference that each `n` line names to the line's SHA-256 and to the one
that judged the line's attempt (by that attempt's `result.json`), and
bundles it with its pin. A gates' record holds the counts' record,
`host/records/restart-counts.txt`, and each judge's record that its
lines name, with each attempt's capture check's record and boundary
record beside it, under `host/qemu/` and `host/qemu/restart-tests/`, as
the build wrote them, so that each line's SHA-256 can be checked there,
and the log references that its `n` lines name, with their pins, under
`host/restart-tests/references/gcc/`.

The evidence record is
[`planning/mvp-m18-evidence.md`](../../planning/mvp-m18-evidence.md).
The [guide](guide.md)'s section 15 says how `restart`'s runs and its
rows are made and read. Every part of the claim is read with the
[required limit](#required-limit).
