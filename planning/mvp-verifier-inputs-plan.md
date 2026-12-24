<!-- SPDX-License-Identifier: GPL-3.0-only -->
<!-- Copyright (C) 2026 James Morris <jmorris@namei.org> -->

# Verifier maintenance: building without C draft text

Keep the C checker and the C semantics reference. Change how we obtain
and build their common library so that it needs **no text of the C
draft**, including for diagnostics. Show the clause number rather than
the quotation. Check the changed tools afresh. Do not change the C being
checked, what a test asks, or what any result means.

## Status and decision

**Proposed, 2026-12-24.** This is the separate tool proposal required by
the [MVP plan](mvp-plan.md), S3-F.4. Only the responsible human's
sign-off of the proposing commit on the public `main` accepts it.
No tool or pin changes in the proposal. **Do not run the verifier
with the full Cerberus archive or use its image.** That hold also
applies after sign-off: the repair must exclude that input.

The decision covers two distinct uses:

1. **The existing verifier, before MVP 2.0.** CN is a required regression
   in `./mvp/mvp verify`. Repair that input independently of the later
   formalization work. Keep every suite. The release cannot rely on a
   run with CN missing, nor wait for code that can land only *after*
   the release.
2. **M22, formalization, on independent examples first.** Its proposed
   method uses the same library to read C and an executable built from
   the same source to compare behaviours. Rebuild both and repeat the
   qualification. No method is selected by this proposal.

Sign-off would authorize the work and limits in sections 2 to 6 only:
first a feasibility trial, then the common repair. After the repair is
signed, the release's records at their appointed time and M22's
qualification on examples need not wait for one another.
It would not accept any resulting bytes. Each range that lands needs
its own checks and sign-off. The alternative is to leave the hold in
place. Evidence of permission covering the precise material could be
assessed separately. Neither access to a file nor a matching digest
establishes that permission.

## 1. Why the input matters

At `9810c2f8`, `mvp/tools/verifier/sources.txt` selects Cerberus
`68bdc84bfadba203ecd465a09d5e9fced46b7ac0`, also the revision named by
CN `cbe879c74190b7e09323527b55abf7248f81c033`. Cerberus's `LICENSE`
refers exceptions to `THIRD_PARTY_FILES.md`. Its entry for three files
generated from WG14 N1570 gives their origin, but not the permissions
for commercial and government use, modification and redistribution
required by [open tooling](open-tooling.md). This is a gap in the
project's evidence, not a conclusion about anyone else's rights.

In that revision `util/dune` turns `tools/n1570.json` into an OCaml
module. `util/cerb_diagnostic.ml` loads its table in `QuoteStd` mode.
The printer, `ocaml_frontend/pprinters/pp_errors.ml`, also supports
`RefStd`, with references instead of quotations. The verifier's
`Containerfile` builds the library with CN. An offline comparison found
the entire 1,434,275-byte member (SHA-256
`277168bfb9d5bd96d741d1094fdac98a8a39d6f8057ab0d9d07040f289a18748`)
in the installed CN and in both the reader and the reference tried for
M22. This says nothing about which run printed a quotation. Merely
changing a command option, removing a file from the last image layer,
or omitting it from the report would leave the input in use. Replacing
the C semantics, or dropping the CN arm, would answer a different
question.

The [M8 pilot](mvp-m8-evidence.md) remains inconclusive. At this base
all ten retained CN records for Leaf A have open goals. Rows C-54 to
C-58 of the claim ledger cite a combined verifier record, not proofs
by CN. M16-C06, the ordering premises for mapping changes, cites
`litmus.txt` from a run in the same image, not a use of CN to check
ordering. Flag the affected results by their bindings; keep them as
historical observations, not evidence for the new inputs. Do not run
the old programs for a comparison. No earlier outcome supplies a new one.

## 2. A reproducible source subset

1. **Select before fetching.** From the upstream revision above, tree
   `64c17fe01e8c47e863d2cf61cce9e6aee1f79376`, name individual files
   needed for `prelude-src`, `cerberus-lib`, CN and the driver. Include
   build metadata, `tools/gen_version.ml`, runtime sources and all
   applicable notices, including the exception list. Review each file's
   origin and terms. No recursive import of a directory. Exclude the
   three files `tools/n1570.html`, `tools/n1570_2.html` and
   `tools/n1570.json`, other copies and extracts, the web interface,
   document generation, tests and unrelated material. A reference to a
   clause or a filename is not the text. An uncertain file stops the
   selection; do not strip a notice or assign a licence by default.
   The buildability and terms of the subset are **not established**.
   Check the combination too, including the linked libraries, generated
   sources and the terms on the build and runtime dependencies.
   Before any build, inspect **all three other archives** at their
   pins, including CN's own exception list, for the same material and
   check their terms. Record the checks by archive and member in the
   inventory. A hit or unclear rights stop the work; this proposal
   allows no change to those three inputs.
2. **Bind the selection.** Record the upstream revision and tree,
   each path, mode, Git blob, size, SHA-256, purpose and licence or
   notice reference. Check the commit and path down to each blob against
   Git's commit and tree objects, including the mode at each step.
   Retain the commit and path trees in the mirror's metadata area,
   by object ID, with the hashes of their contents in the inventory.
   Check them offline without fetching unselected blobs. Check each
   selected regular file against both the blob identifier and SHA-256.
   Obtain it by immutable path from a public source or from a checked
   copy of that file. No whole Cerberus checkout, unfiltered tarball,
   old mirror, old image, or fall-back to any of them. Freeze the
   inventory and exact edits before a build. The recipe and inventory
   must suffice for an independent person to assemble the input.
3. **Two upstream files, diagnostics alone.** In `util/dune` remove the
   rule generating `n1570.ml`. In `util/cerb_diagnostic.ml` map requests
   for `QuoteStd` to `RefStd` in `init`, set the initial state to
   `RefStd` and remove the table load. This also covers the explicit
   request in `backend/driver/main.ml`. Keep `Basic` and `RefStd` as
   they are. Keep the interface, refuse a supplied quotation table and
   suppress no warning or error. No generated table module, empty
   substitute document or dependency on an excluded path.
   Keep all parsing, typing, elaboration, execution, memory models,
   preprocessing and runtime code unchanged. If these edits do not
   suffice, stop. Do not change CN's source or its solver choices.
4. **Construct locally.** Bind both edited files before and after by
   SHA-256 and require each edit exactly once. For every other selected
   file require the upstream bytes. The recipe specifies byte ranges,
   hashes and original replacement code, not a copy of upstream lines.
   The recipe and new code are `GPL-3.0-only`. Retain upstream terms
   and notices; do not relicense existing work. Stop if the combination
   cannot be distributed on those terms.
   Produce a single-directory tar.gz using the pinned host Python.
   Specify the ustar headers, ordering, modes, owner, times and padding
   byte for byte. Use one gzip member with fixed header, stored
   DEFLATE blocks of 65,535 bytes except for the last, and the required
   checksum and length. No compressor-dependent choice of encoding.
   No extensions, links, special files, absolute or ambiguous paths,
   duplicate members or trailing payload. Bound input and output sizes.
   Two independent preparations in empty directories must give the
   same members and archive bytes. Check with a second reader against
   the frozen list.
   Only then set the new archive name and SHA-256. Describe it as a
   project derivative, not the upstream commit archive.

**First exit, before writing the machinery of section 3.** Keep the
selection, terms assessment and exact edits. In disposable scratch
only, twice from fresh inputs, build the subset, CN and the reference
driver offline at the pinned base and package closure, libraries and
runtime before the driver. Use deterministic archives as in section 4.
Exercise acceptance and a diagnostic with a clause number, without a
quotation, on independent inputs fixed before the runs. Check the
dependency lists and outputs for excluded material. Record both trials
and differences. Missing dependencies, unclear terms, a different
diagnosis, non-repeatable programs or further edits needed: stop. A
pass permits section 3, not reliance on these trials. Neither a trial
tool nor a trial build enters the implementation or supplies a verdict.

No external source or executable is committed. The Beryllium owner
maintains these two edits only. The owner retains the admitted sources,
edits, notices, recipe, archive, base, RPMs and configuration, with
an independently checked backup and restore record. Record both
locations, the custodians and the last restore for each pin privately.
The old holdings stay separate, unused and out of further transfers.
An upstream release can replace the subset only by a new decision.

## 3. Admission and tests

Keep four six-field rows in `sources.txt`. Give only the Cerberus row
a distinct version suffix and a fixed local recipe identifier instead
of a download URL. Bind the inventory and assembly tool by SHA-256 in
required metadata lines starting with `#`. The host and image check
these lines and the exact four rows, not just every row they happen
to parse. The other three rows stay byte for byte. Check all four
licences, exceptions and dependencies again. Only ordinary acquisition
may use the network. No URL fall-back for the derivative. Assemble
from the selected files or accept a seed only after the same checks
of provenance, members and archive digest as for a fresh preparation.
No network in the image build, suite or restore, including the host
side of the restore.

Use a new source cache keyed by the full list digest. Keep provenance
and receipts apart from the four archives. Stage only checked inputs
read-only; build from a clean context containing only the recipe and
its declared inputs. Give each **invocation of `verify`** a fresh
checkout and output directories. The host uses Git to check the
records and export the specification. The suites share that run's
port and generated headers, built monitors, export and outputs:
`near-limit` reads the preceding suites' records. Do not expose Git
history, developer caches or earlier runs to the containers. Bind the
base, closure, recipe, source list and built image by full digests.
Record the package inventory, build commands, installed file hashes,
notices and CN executable hash. Check against the host record inside
the image too. All entry points, including both single-command helpers,
must run by checked image ID, never trust a tag or labels alone.

For normal builds keep an owner-only, atomically written receipt
under `.local/state/beryllium/verifier/` in the caller's home directory,
keyed by the full input digests and image ID. A clean checkout may
reuse an image only with that receipt and matching installed contents.
An absent image can be built. An existing tag with no matching record
is refused, not overwritten or deleted. Use a fresh store for recovery.
The local account, store and build tools remain trusted. A restore
never uses this cache or these receipts.

Use synthetic data for refusals, never the draft. Each negative has a
passing unchanged control and must fail for the intended reason. Also
test that a valid input passes and that the comparison accepts exactly
the variations allowed in section 4.

| Boundary | Cases that must be refused |
| --- | --- |
| Selection | Wrong tree, file, mode or size; an unlisted, duplicate, missing, renamed, linked or escaping path; a missing notice; a second occurrence of an edit |
| Acquisition | Old URL, redirected or undeclared subset source, wrong recipe or digest, changed seed, old archive form under the new name, unlisted cache member, attempted network access during restore |
| Build | Changed or stale library, a planted data module or table under another name, an extra layer or prior image in a restore, stale executable despite a matching label |
| Diagnostics | Missing or changed error category, location, clause or exit, unexpected text, a quotation or a silent success |
| Records | Missing or repeated case, changed tool identity, different verdict, unaccounted log, wrong invocation, or a timed-out required check |

Inspect the staged files, generated sources, objects and archives,
all image layers, installed programs, diagnostics, logs and retained
material. Check the build's actual dependency graph against the list.
The positive selection and review of the inputs are primary. Checks
for the old member's digest, known paths and module names, and tests
with a unique synthetic marker are additional controls, not a test
that can exclude every possible excerpt.

## 4. Recheck the common verifier first

1. **Freeze the comparison.** Fix the test inventory, expected
   decisions and comparison rules from the signed tree before the
   new run. The last accepted full
   comparison is `mvp/results/20261213-verify-m18-candidate/`. Record
   the old and new identities separately. Keep the
   [M8 plan](mvp-m8-plan.md)'s D-7 cases **as currently run**:
   `qualify.py` and `expectations.json` set 120 seconds, not D-7's
   original 60. Keep every arm's own settings and limits.
2. **The restore used in item 3.** `restore-verifier.sh` takes the
   mirror's absolute path. It creates a private home and an empty
   rootless container store, denies network access for the entire
   restore and calls `./mvp/mvp verify` with one new, explicit
   argument `MVP_VERIFY_RESTORE=DIR` naming that mirror. Require a
   canonical, owner-controlled directory and no competing seed or
   cache settings. The wrapper must pass this only for `verify`.
   Check that it reached the recipe. Use explicit storage and run
   roots under the private home on every container invocation and
   check the actual storage paths; do not infer them from `HOME`.
   A dropped argument, access to a shared store or inability to
   enforce isolation fails the restore.

   In that mode `verify.sh` checks the mirror before use: the base
   by digest, 481 RPMs by name and digest, the four source inputs,
   their provenance, licences and notices. Check the closure with
   `closure.py check`; use **neither** `closure.py fetch` nor the
   normal source fetch. Load only the retained base. Refuse an
   existing verifier image or tag, a cached layer or a fetch. Build
   with no pull and no cache. Use deterministic creation of the
   static libraries and their symbol indexes in the CN build (`ar`
   and `ranlib` in deterministic mode, checked on the raw archives).
   Require identical CN and library files in an independent fresh
   build; no filtering or rewriting dates. Record both image identities
   and explain every difference. Check diagnostics on frozen independent
   examples apart from the suites. These are not new M8 cases.
3. **Point of re-proof before landing.** The source list is a pin in
   `mvp/verify/target-digests.txt`. The current target and litmus
   records name `28cada46` and are already stale (MVP README items
   194 and 212). As in the [M20 design](mvp-m20-design.md), 7.3, derive
   both in place as scratch on the exact integration tree, with the
   frozen specification export, never from the current planning text.
   Record the tree before derivation and all differences. Run
   `./be model-check` and `./mvp/mvp verify` with every suite, the
   latter by the restore in item 2, **after** the scratch derivation.
   Use fresh clones. Repeat on a move of a bound input. Run a whole
   `./mvp/mvp check` and `./be model-check` from a separate clean
   clone at each maintenance commit. Compare the boot images, flat binaries and
   device trees to the signed parent by path and digest. None may move.
   On the last integration tree also run `./mvp/mvp evaluate` and
   the CHERI check, which exercise the verifier tools' self-tests.
4. **Judge the results, not the exit code.** Require the same suite
   list and order; all 45 qualification cases, the same six qualified
   pairs of nine, both of CN's with all five cases right (Z3 and cvc5);
   the 22 litmus outcomes; each retained goal and property decision;
   and the same mutant classifications, witness checks and vacuity
   outcomes. Reread every relevant stage 1 reading and check the earlier
   model families too. Compare the retained records row by row, not
   just totals. Preserve the raw runs. Apply only these distinctions,
   recording each difference:

   - Separate times, checkout paths, checked source locations and
     declared changes of identity and diagnostic format from verdicts.
     For CN require exact agreement otherwise, including the ownership
     premise, tokens, solver decisions and reasons for each goal,
     mutants and vacuity checks. CN and WP must remain open, as must
     the ring's bounded model check.
   - For WP only, a goal still unproved can have a different number
     of parts closed, or a prover failure instead of a timeout or the
     converse. The set of goals accounting for a still caught mutant
     can differ for that reason alone. Require the same case judgement,
     proved or open state of each goal and mutant classification.
     No new error is excused.
   - As in the retained comparisons, different valid witness values,
     the ring mutant runner's choice of the faster solver, internal
     solver timings and counts in `near-limit` are not verdicts.
     Check the witness, choice and completeness of the run list.
     Inspect every limit hit individually. A recorded non-result,
     such as CBMC with Z3 timing out on the impossible postcondition,
     earns no credit. No relaxation for a missing run, a different
     reason for a non-result outside the WP rule, or an open goal
     counted as success.

   A missing result, a changed verdict in either direction or any
   unexplained difference stops the work. A crashed, incomplete or
   timed-out suite or restore fails. This distinction between internal
   limits and a failed run applies also to the earlier suites during
   M22's restore, never to excuse a timeout in a new control.
5. Only after review and these checks does the maintenance range go
   for the responsible human's sign-off, apart from M22. Committed
   records are derived **only from signed inputs**, after the last
   change to a bound input and M12's end, in a separate range for
   sign-off before the release candidate, at the gates' path. This
   plan would give the direction to derive them, not to put them in
   the candidate's text-only commit (S3-F.4). Check equality of
   every bound path, including both verifier pins and
   `litmus.py`'s `INPUTS`, not just the target line. Refresh each
   affected ledger pin and its note in the same commit, render and
   check the ledger. No scratch record is promoted. Until the refresh,
   keep the stale-record failure visible in the MVP README. If a bound
   input moves, repeat the re-proof and derivation before relying on it.

## 5. Requalify M22 separately

After the common change is signed, work in a fresh clone on M22's
own branch from that signed tree. Section numbers here refer to the
[M22 design](mvp-m22-design.md). Recheck all the premises of 5.3.
Do not import the earlier branch or its history. Compare each retained
project input with its freeze; exclude old builds, caches, logs and
quotations, including the excerpt in a diagnostic expectation. Screen
the new files **before** staging, transferring or running them. These
are M22-4a's unsigned development files, not files of this proposal's
parent. Their names below describe the proposed work. M22's build
range has its own review and sign-off.

Keep the refusal of a store through a pointer to `const` data. Freeze
the new `RefStd` form from the printer before execution: same source,
position, constraint, clause 6.5.16 paragraph 2, cause and refusal,
no translation and no quotation. Test a wrong clause with the same
position and a wrong position with the same clause. Do not accept
the old format. Keep every other refusal unchanged.

Recompute only the context identifiers that incorporate the recipe
and source list, the digest of the generated `contexts.tsv` table
in `controls/cases.sha256` and the extractor's pin of that inventory.
The prior inventory's SHA-256 is
`caf577b9f19ea883a1c240c9ee8456f7dd1993e5acd4e7d34f2b4a003719a34a`.
Compare both sets of identifiers field by field against the input
change before any case runs. The host's separate `contexts.tsv` is a
fresh output of each invocation. Neither table is a hand-edited input.
The compiler profiles, programs, calls, statements, mutants, expected
outcomes and every other inventory row must match the freeze.

Build the reader against the image's new library, and separately build
the runtime and libraries before the reference driver. Bind the
selected inputs, edits, recipe, both programs and runtime to each
invocation. Keep the reference options and search paths fixed.
Establish new executable digests from two fresh builds of the same
inputs. Require identical complete inventories. Check each runtime
file, the search paths, deterministic archives and stale-source controls.
Regenerate every translation and compare its bytes with the frozen
translation; a change is a stop, not a new baseline.

Repeat **all** of 4.3 on independent controls: every tool's ten
assessments and special conditions, both compiler profiles per platform
and the image replay, the mapping to the terms and their compiled
constants, the seeded faults, differential runs, proof obligations and
negative attempts, and the two bounded solver pairs. Repeat 4.2's full
clean restore with both the earlier suites and the new controls. For
scratch runs before the signed refresh, derive the two stale records
in place as in this proposal's section 4, item 3; never commit them.
Complete 5.1's package checks, including the model evaluator and image
comparison. The earlier use of the executable reference counts for
use history alone, not as a check of this build. Assess the front end
and the reference separately. No earlier result transfers. No target
work before the recorded pass and selection. The baseline and later
repeats of 4.10 and the [M22 plan](mvp-m22-plan.md), 4.6, stand.

## 6. Exact scope of the decision

- This is maintenance of the verifier already required for MVP 2.0,
  not an early landing of a later release. S3-F.3 and stop (t) keep
  M22's code out of it. The common range can precede the end of M12,
  the supervisor-domain work. The candidate still waits for that end,
  its last record and the signed refresh. Every release gate runs
  again at the candidate. This decides the timing in the M22 plan's
  Q1: the release commit remains the baseline; the signed refresh is
  **before** the candidate. No release text or gate is advanced here.
- For both uses, this decides the custody and limited maintenance
  under the succession plan in M22 design 4.2: the Beryllium owner
  maintains only the two diagnostic edits. Keep the old archive on
  hold, separately. Use only the new subset for the supported pin.
  All other succession and failure rules stand.
- For the common change only, amend M8 D-7 item 1 and D-10 to accept
  the pinned derivative in place of the full Cerberus archive. Under
  S3-C's stop (e), only these verifier changes are proposed:
  - Under `mvp/tools/verifier/`: `sources.txt`, `fetch-sources.py`,
    `Containerfile`, `build-image.sh`, `verify.sh`; new
    `cerberus-files.tsv` for the inventory and metadata digests,
    `cerberus-source.py` for assembly and admission,
    `restore-verifier.sh` for the isolated restore, and
    `verifier-record.py` for receipts and the comparison in section 4.
    The Git objects stay in the mirror. Keep the synthetic tests and
    diagnostic examples with their expected forms in a separate new
    `test-verifier-inputs.py`, not in the pinned assembly tool.
  - `mvp/verify/tools/in-image.sh` and `in-image-ring.sh` for the same
    admission, `cn-arm.py` for the tool attribution alone; `mvp/mvp`
    and `mvp/tools/make-control.py` only for the restore argument,
    with refusals in the latter and `mvp/tests/run-tool-dry-run.sh`;
    `mvp/tools.mk` for self-tests. Test the normal entry with and
    without seed caches, and that a restore cannot fall back to it.
  - The first maintenance commit notes the hold on the old build in
    `mvp/README.md` and `mvp/docs/guide.md`. Document the new procedure
    and correct the timing in the README's items 191 and 212 in that
    range. Record the assistance in `mvp/docs/ai-assistance.md`.

  The separate refresh is limited to
  `mvp/verify/target-digests.txt`, `mvp/verify/litmus/sequences.txt`,
  and the ledger's JSON, notes and renderings. If an excerpt or
  another file must change, stop. S3-C's stop (i) stands.
- For M22 plan rule 6 and design 4.2 to 4.4, 4.7, 5.2, 5.3 and
  section 6 decision 2 (D-Q2), replace the archive and image identity,
  split the restore by use as in sections 4 and 5 above, and repeat the
  checks. This answers stop 5, the missing qualification, with a new
  attempt only. It authorizes the pin change under stops 8 and 15
  for this list and recipe alone. Any other changed premise stops.
  In the later M22 range update `mvp/verify/contracts/`'s
  `translator/contract_read.ml`, `tools-manifest.txt` and its pin,
  `controls/cases.sha256` and the generated context identities as
  above, `mvp/verify/tools/`'s `contract-extract.py` (inventory pin
  only), `contracts-arm.py`, `contracts-licences.py`, `contracts-host.py`,
  `mvp/tools/verifier/verify.sh` and `restore-check.sh` for the new
  inputs, receipts, diagnostics and tests. The full scope and limits
  of M22 otherwise stand. Regenerate and compare `tools-packages.tsv`;
  no package may move. No accepted plan or design is edited.
- **Proposed limits for the common range**, added lines excluding
  blanks and comments, counted over one diff. The basis is
  `fetch-sources.py` (365 lines in all), `closure.py` (628) and
  `near-limit.py` (1,472): existing tools for source admission, package
  closure and accounting for solver runs. All three include tests.
  Estimates, not measurements, including likely review fixes:

  | Work | Programs | Tests |
  | --- | ---: | ---: |
  | Inventory, selection, archive and checks | 500 to 850 | 600 to 1,000 |
  | Restore, entry points, cache and image identity | 500 to 800 | 650 to 1,000 |
  | Record comparison and diagnostics | 300 to 500 | 450 to 800 |
  | Soft limit, about 30 percent above each total's high end | 2,800 | 3,600 |

  Include hand-written inventory rules, comparison and restore code
  with programs; fixtures and refusal cases with tests. Check generated
  data by regeneration. No borrowing from M22 or between kinds. At
  a projected excess stop before writing it. Only the responsible
  human may reset a limit.
- One independent review of this plan, one of the common implementation
  before its final checks, and M22's existing reviews. Account for each
  finding. Keep inputs, commands, results and differences per run. The
  workstation remains the host of record. This proposal authorizes no
  package, lock, closure, model, specification, solver, claim or target
  image change. No board step, external submission or publication.
  A missing permission,
  changed premise, unexpected dependency, failed control, change of
  meaning or need to widen this list returns to the responsible human.
  No work continues past such a stop on a dependent path.

## Review record

One independent automated reading of the proposal, by a different
model family, raised six material points and eleven suggestions. The
revision addresses all seventeen, including the restore entry point,
the distinction between internal limits and verdicts, the files a
single run shares, the archive encoding, coverage of the other source
archives and the scope of the new context identifiers. The owner
checked the answers. This was a reading of the proposal and public
sources, not an assessment of permission or a trial of the repair.

## Revision 1: selecting both source inputs

**Proposed, 2026-12-24.** The responsible human accepted the plan
above at `908c8a90`. Section 2 stopped before the trial. This revision
is appended to that text. It takes effect only if the commit adding
it is on the public `main` with his `Signed-off-by`.

**Decision.** Keep both upstream revisions. Make a separate, smaller
source archive for **each** of Cerberus and CN. Omit unneeded files.
In required files allow removal of draft prose from ordinary comments
and replacement of diagnostic quotations by clause references, under
the rules below. Keep the interfaces, the C semantics and the checks.
Do not treat a count of matching words as a licence test.

Sign-off would reopen **selection**, not clear any file. The owner
can decide every occurrence within these rules, in one inventory.
Only after selection and the terms pass may the two scratch trials
run. Only a recorded pass of both opens section 3. The alternative is
to leave the stop in force. Neither choice permits use of the old
verifier, its image or the two full upstream archives.

Two choices go with this sign-off. **Optional names and order need
independent evidence** (R1.2), even if that stops selection again.
**Uncleared text stays out of model sessions** (R1.4); the later
review cannot repeat the reading of removed text. Counting optional
names and order as functional notation, or granting wider access,
would require a different proposal before sign-off.

### R1.1 Why both inputs

In the first selection a passage in comments in both of these files
matched 427 characters of the working paper, including prose and
punctuation, after folding whitespace alone:

| At the revision in section 1 | Why the old rule stops |
| --- | --- |
| Cerberus, `frontend/model/undefined.lem` | The top-level `Makefile` names it in `LEM_CABS`, an input to the generation for `prelude-src`, which the verifier's `Containerfile` runs before building CN. It is outside the two files of section 2 item 3. |
| CN, `coq/Cerberus/Undefined.v` | Section 2 item 1 covers the whole archive, whether or not this file is compiled. The plan allows no change to that archive. |

The paper is WG14 N1570, PDF page 586 counted from the start of
the file, PDF SHA-256
`208969fec021e4f4ce87a1873765298c73e7bbb5209b1c5868967c7adfc8492e`.
The comparison used two layouts. The passage in the second, with
whitespace runs replaced by single spaces, has SHA-256
`2042e4d94882cd6a4ef94b39b8eca367ccc99b99d8b17937b65ca967b2f4e23d`.
No use of a passage in an executable is inferred.

There is more to check than comments. In Cerberus the first search
also found matching text inside a string in `quote` in
`ocaml_frontend/pprinters/pp_std.ml`, and matches in runs of C
declarations. It flagged 28 of 367 provisional Cerberus files, three
files in CN, two in `herdtools7` and none in `monomorphic`. These are
leads, not decisions on 33 files. A match alone establishes neither
origin nor rights. No match does not establish absence.

### R1.2 What counts as an extract

For this project an extract is wording or editorial material taken
from the draft, including a copied sentence or fragment, a quotation
split across literals, a note, example, caption, or a table or list
reproducing the draft's presentation. A different encoding, spelling
of whitespace, container, file type or intended use makes no exception.
Treat matching substantive prose as an extract unless the review
establishes an independent origin. Do not paraphrase it to pass a
search. This is an input rule, not a ruling on copyright.

For **every** candidate file and notice, record the origin, purpose,
evidence and outcome. For every input proposed for use, record the
exact terms. Leave unaffected bytes unchanged. For each flagged
span in a required file name the file and its digest, byte range,
reference, reason and disposition. Decide omissions first, then
each match:

1. **Omit** a file not needed by the build, installation, use or
   notices. Record the path and reason, and bind earlier leads on
   omitted files to this exclusion. Do not fetch an omitted file to
   repeat a match. Do not omit the evidence of a licence or exception.
2. **Keep unchanged** a bare identifier, filename, clause or paragraph
   number, or incidental common words shown not to be a quotation.
   For an interface, account for the sequence as well as each
   declaration. Keep matching notation only where the interface
   requires it or its independent origin is established. Text in
   or beside a declaration still needs a decision. Never change a
   declaration to clear a match.
3. **Remove or replace** an extract only as R1.3 permits, keeping
   the evidence of its location and the disposition, not its text.
4. **Stop** for anything else: an unresolved attribution, unclear
   rights, necessary draft wording, a notice that would have to change,
   or an edit not shown to preserve the operation of the tool.

**Required by the interface** means a specific rule or dependency
forces that spelling or relative order. Cite the rule or the use
that would break, such as a public name, a type needed before use
or the layout of a structure. If a parameter could be renamed or
neighbouring declarations exchanged without changing the interface,
that choice is not forced. For matching optional names, ordering or
grouping, require evidence of a separate source for that choice and
the sequence, with its terms, or stop. A package licence or another
copy of the same sequence is not evidence of independent origin.
This test is by inspection, not permission to try different source.

Every retained input must separately meet [open tooling](open-tooling.md),
including the required uses, modification and redistribution. Check
the authority to make the proposed edits **before making them**.
Before building, check component exceptions and the terms for
generation, linking, installation and the combination. Check the
actual outputs as they become available. A file's main licence,
public availability or the decision to omit a passage does not
supply missing permission.

### R1.3 Permitted changes to the two upstream inputs

The scope is the two commits in section 1 only. In each, use a
positive list of individual regular files, including the applicable
notices and the package, generation and installation metadata.
Keep the reference implementation and runtime, CN's library and
solver choices and CN's declared dependency on the Cerberus revision.
No package-manager resolution. Document the dependency of each file
and check the build's actual reads and installed outputs against the
selection. A file needed only for a notice still belongs.

- **Cerberus.** The three `tools/` files excluded by section 2 stay
  excluded. Keep both changes to `util/dune` and
  `util/cerb_diagnostic.ml` specified there. Include
  `frontend/model/undefined.lem` only after removing the draft
  passage and dealing with every other extract. Treat the printer
  separately from the table loader.
- **CN.** Propose to omit the Coq tree and test inputs, including
  `coq/Cerberus/Undefined.v` and `coq/Cerberus/Implementation.v`.
  Establish from the pinned rules that the exclusions are possible;
  stop if a required input would be lost. Keep the exception list,
  the applicable notices and the original rules for all required
  targets. Neither its verification logic nor its tests may be
  rewritten. The project's CN fixtures all stay.

The only additional edits in a required file are these two classes.
Each must be authorized by its **use**, not a filename match:

| Kind | Permitted operation | Required check before building |
| --- | --- | --- |
| Ordinary prose comments in the selected sources of either project | Blank just the recorded prose bytes. Keep the comment delimiters, nesting, byte positions, tabs and line endings. | Establish comment boundaries under the actual language and preprocessing rules. Compare tokens and locations outside the prose. Exclude annotations, contracts, directives, line continuations, generator instructions, notices and comments interpreted as data. |
| Quotation strings used only for diagnostics in the Cerberus front end, its printers and reference driver, or CN's diagnostics | Change only the payload to its clause and paragraph reference, with the same association to the error. Keep the keys, delimiters, control flow, interface and format arguments. | Trace each source use and each generation rule. Check literal boundaries and escapes. Require a known reference and display-only use. No change to lookup, comparison, control, parsing, reporting of a cause or machine-readable results. |

Merely copying a comment into another ordinary comment is not
interpreting it. Check that property in the rule first and again
in the generated file. If a role cannot be established from the
source and rules before building, stop. A build is not permission
to find out by running uncertain input.

For example, the match in `pp_std.ml` requires checking the callers
of `quote`, not just reading its definition. A quoted string that is
also a key, a constraint, a return value used in a decision or a
protocol field cannot be treated as display text. A match in a
runtime description, a model or a header that is not removable under
the table and cannot be kept under R1.2 stops the work. No other
source, build rule, generated file, binary or test expectation may
be edited to make the selection work.

### R1.4 How the owner checks a selection

1. **Name before reading.** Verify each pinned commit object and its
   tree, including the Cerberus tree in section 2. Derive and bind
   CN's tree from its full commit, not from an archive name. Check the
   modes and object IDs down each path. Inspect only named candidates,
   never the three draft files, omitted files or a whole checkout.
   Check every member and link target in the original `herdtools7`
   and `monomorphic` inputs. Resolve both earlier `herdtools7` flags.
   Neither of these two archives may be edited or reduced.
2. **Find and account.** In the owner's source assessment alone,
   compare with the paper identified in R1.1, in memory. Check the
   document digest before use. Repeat the first search: consecutive
   runs of at least twelve case-sensitive ASCII letter, digit or
   underscore tokens on a page after Unicode NFKC normalization.
   A token is a maximal run of those characters. Check candidate
   matches independently against the page layout. Also inspect across
   page and line breaks, hyphenation, comment markup, escapes and
   adjacent strings. Account for shorter or interrupted passages in
   all prose, quotations, examples and tables. Check generator inputs
   and rules now, generated output only when it exists. Account for
   every prior lead by a decision or documented omission, and every
   new lead. A missed known match in a selected file or incomplete
   inspection fails. Twelve is a search aid, never a minimum length
   for exclusion.
3. **Separate inspection from admission.** Only local, non-logging
   programs on the owner's workstation may handle the paper and raw
   candidate text, transiently in memory, for comparison, checks and
   permitted transformations. Obtain a named file requiring edits
   directly from its immutable public source. Never execute uncleared
   input. Neither an owner nor a reviewer may put uncleared text in
   a model session, prompt, tool output, log, worktree, cache, mirror,
   patch, test or onward transfer. This includes errors and traces.
   Retain no paper text or index of its contents. Neither the paper
   nor a document reader becomes a build, suite or restore dependency.

   The owner judges from cleared material and non-text evidence:
   locations, token kinds, delimiters, dependencies, identities,
   comparison results and reasons, not the removed words. Record
   the local procedure, tools, coverage and limitations. A negative
   search alone cannot clear prose. If these facts cannot decide a
   case, stop; do not assume access by another reader or a manual
   step by the responsible human.
4. **Fix the exact changes.** Before either preparation, freeze the
   inventory and the comparisons to perform. For every edit record
   project, pin, path, original blob and SHA-256, byte range and its
   digest, class, replacement operation, reason, check and expected
   whole output SHA-256, calculated separately in memory from those
   ranges. Bind all edits to the original offsets, disjoint and ordered.
   Check the resulting file independently: every byte outside those
   spans identical, the exact replacement at each span and all
   notices intact. Refuse a missing, extra, repeated or ambiguous
   operation. Do not run a general text stripper.
5. **Before either build**, check the complete proposed files again,
   not just changed spans. Check every source, metadata object,
   inventory, edit and classification. Freeze the exact checks,
   including the diagnostic expectations, before the trials.
6. **During each trial and later build**, compare generated material
   with the rules already read. Check each generated use, actual
   dependency, installed file, receipt, layer, log and program. Apply
   R1.2 to the four sources and what comes from them. Retain section
   3's inspection of **all** layers: check the pinned base and RPMs
   by their own digests, licences and inventories, and check for
   unexpected content, including the excluded table. This is not a
   new source assessment of every base package. An unexpected read,
   unresolved use, remaining extract or licence gap stops the run.
   Do not promote the trial's code or products.

**Trust and review.** The independent implementation review checks
the permitted retained material, coverage of the inventory, spans,
digests, checks and reasons for each decision. It cannot independently
read what was removed or establish that no passage was missed. Those
judgements rely on the owner's local assessment and its bound evidence.
Neither reviewer nor owner can grant missing rights.

Check the original against the upstream object in each of the two
independent preparations. Keep the clean member bytes, original and
resulting identities, path trees, exact recipe, notices and checked
change record. Bind the record and every resulting member digest to
the inventory pinned in `sources.txt`. At a cache hit, on a seed
and in an offline restore, check those bindings, reconstruct both
archives from the clean members and check each archive against its
pin. Never obtain an original excerpt to complete a restore. The
initial binding of original to edited bytes remains trusted; a
restore cannot recover the removed material.

### R1.5 What must pass

The two independent preparations and the second archive reader in
section 2 item 4 apply to **both** subsets. Require identical members
and identical archive bytes per project. Both complete trial builds
must use those inputs and pass the first exit of section 2. No old
binary serves as an oracle. At fixed inputs compare the actual
programs, installed libraries, runtime and dependency lists, and
account for every difference. Test a valid input and each changed
diagnostic path against expectations fixed in advance, exercising
the library, the driver and CN. Check each changed printer mapping
directly, even where a driver does not reach it. Require the same
source location, category, clause, cause and status, with the
reference instead of quoted text. A missing warning, an extra line,
a wrong clause or a different outcome is a failure.

Use synthetic data only, with the expected outcome and reason fixed
before each exercise. Keep two records:

- **Assessment, before selecting.** Exercise the search and the
  owner's decisions on a short passage, a page break, a quotation
  split across strings, a notice, an annotation, a copied comment,
  a string used for a decision, a bare reference and a declaration
  sequence. Require the distinctions in R1.2 and R1.3.
- **Automated refusals, section 3.** Check the handling of the
  recorded dispositions, byte ranges, hashes and synthetic markers,
  not the truth of a licence or a judgement about language. Refuse
  crossed project identities, an unlisted member, stale input or
  output, an overlapping edit, an edit of a protected range, a
  changed declaration or token, a retained marker, either old
  archive form under a new name or a seed or restore missing its
  provenance. Require the intended reason and a passing unchanged
  control for each. Passing is not evidence that the owner identified
  every extract.

### R1.6 Decisions that replace earlier ones

All provisions in the 477 lines accepted at `908c8a90` stand **except
for these specific changes**. Apply the same rules to both derivatives
where the original speaks of one. In particular, the original ban on
committing external source or executables, the fixed tar and gzip
encoding, the second reader, the checked backup, the first exit and
every requirement to repeat checks stand.

| Provision above | Only change if signed |
| --- | --- |
| Section 2 item 1, the whole-archive check, the stop on a hit and the three unchanged inputs | Select CN by file like Cerberus. Inspect `monomorphic` and `herdtools7` whole and keep them byte for byte. R1.2 decides what is an extract. An extract must be excluded before admission. A lead can be resolved under R1.2 to R1.4; an unremovable extract or uncertainty still stops. |
| Section 2 item 2, acquisition from a checked copy | A checked copy may supply an unchanged, cleared file. For material needing removal use R1.4's transient inspection only. Neither full archive may serve. |
| Section 2 item 3, two files only and no change to CN's source | Add only R1.3's omissions and two classes of edits. The two original diagnostic changes remain mandatory, including refusal of supplied tables and no substitute document. Outside these operations require unchanged bytes, including in runtime and model files. No change of semantics or solver choices. |
| Section 2 item 4, the two edited files and the upstream bytes of all others | Bind **every** changed file before and after and check every edit exactly once. Require upstream bytes for each other selected file. |
| Section 2 custody and section 6's maintenance decision | The Beryllium owner maintains both selections, the original edits and only the added operations above. Keep both full archives held separately. |
| Section 3, the single changed row and the three unchanged rows | Four six-field rows. Give `cerberus` and `cn` distinct derivative identities, each with its full upstream commit and version suffix, fixed local recipe identifier, archive name and SHA-256. The other two rows stay unchanged. No URL fall-back for either derivative. Bind both inventories and the assembler by digest; check both on fresh preparation, cache hit, seed and restore. |
| Sections 4 and 6, the common repair and M8's D-7 item 1 and D-10 | Substitute the two derivatives in the one image. Use the files already named in section 6: `cerberus-files.tsv` and `cerberus-source.py` cover both projects, with the project in each key. `verifier-record.py` checks both receipts. `test-verifier-inputs.py` holds the new cases. No additional project file or tool role. |
| Section 5, keeping every other refusal unchanged | For any refusal whose **display** R1.3 changes, freeze its exact reference-only form before execution, with the same checks as for the store through a pointer to `const` data. All other forms and every required outcome, cause and location stay fixed. |
| Sections 5 and 6, the limited change of M22's tool inputs | Apply the same amendment to both source identities and the new image in the named provisions of M22's plan and design, including succession, custody and the baseline comparison. Bind both in the manifest, host record and restore. The suite builds the translator against the image's libraries and stages the Cerberus derivative for the reference driver. CN runs as the earlier regression, not a new proof method. |

**Limits and order.** Keep section 6's separate limits of 2,800
program lines and 3,600 test lines and the same unit of count. Each
hand-written inventory or edit rule counts as program text. A row
generated from those rules is data only if regenerated and checked,
not if a hand-written choice is merely reformatted. Per-file assessment
records outside the change are evidence, not a source of hidden rules.
The two sources share one recipe format and one checker. Section 6's
high estimates leave 650 program and 800 test lines to the limits.
Those margins may not suffice. Project the count, including tests
and likely review fixes, from the actual inventory before writing
the counted changes. Stop before a projected excess.
No change to the reviews of the common repair and M22, to section 4's
comparison and re-proof, or to the separate sign-offs.
The full verifier remains required for MVP 2.0. The release still
waits for the end of M12, the supervisor-domain work, and the signed
refresh. M22's qualification and selection remain separate. No result
transfers.

### R1.7 Review record

One independent automated reading of this revision raised four
material points and three minor ones. All seven were addressed.
The changes define the rule for optional names and order, restrict
access to uncleared material, specify which earlier requirements
change, separate the checks before and during each build, distinguish
judgements from automated tests, correct the description of the
suite and authorization, and retain the original counting rule.
The owner checked the changes without a second round. The reading
covered the plan, not the external inputs or their terms.

## Revision 2: independent inputs

**Proposed, 2026-12-24.** The responsible human accepted Revision 1
at `be1123f9`. This proposal leaves the signed text above intact.
It takes effect only on his sign-off of the commit adding it on the
public `main`. Until then selection stays stopped.

**Decision in brief.** When a required file cannot be cleared, keep
it out. Try to replace **the whole file** from an independent, open
source. Do not edit the disputed declaration, drop the check that
needs it or infer permission from similarity. Keep both tools at
their named revisions. There are two narrow ways to supply a file:
a traced original with the same operative bytes, or a new
declaration-only header made from an independent interface. Neither
allows a different implementation. **A list of blocked paths is a
likely result**, particularly for files containing active code.

Signing would authorize **one assessment across both selections**
under these rules, bounded at 80 elapsed hours from its start.
Report the obstacles together. If every input, use, term and cost
check passes, proceed to both offline trials without another decision.
This keeps the **shared trial**: a file needed only by the reference
driver can still stop the repair needed for MVP 2.0. Both trials
must pass before section 3. No source is approved by the signature.
The common repair still needs its own review, checks and sign-off.
The alternative is to keep the hold. No working replacement has
been established.

### R2.1 Why a whole file

The verifier's `Containerfile` builds the install target including
`cerberus-lib`, then installs that package. The second install rule
in `runtime/dune` at the Cerberus commit in section 1 requires
`runtime/libc/include/ctype.h`. The header is 326 bytes, SHA-256
`d6cb7480fc8903910c119f878766cc128b365b5d83f2e22545d12d71a68938ed`.
It has an include guard and 14 function declarations. No ordinary
comment or diagnostic string can be changed to resolve the issue.

Two groups of complete declarations, four and two, match the paper
in R1.1 on PDF page 495, including punctuation, in both layouts
after folding whitespace alone. The groups occupy bytes 37 to 116
and 257 to 297, from zero with the end excluded. The parameter
names and the order of the independent declarations are optional.
An alphabetical order is not evidence of origin. The notices and
the history examined did not establish a separate source with terms
for those choices. Selection stopped under R1.2. Neither trial ran.
This says nothing about infringement.

The earlier search still has 394 ranges in 27 other Cerberus files
not decided under Revision 1. They are not 394 extracts. Nor have
the three proposed CN omissions been established. Solving one header
does not clear a package.

### R2.2 One inventory before a build

1. **Start again with the assessment exercises** in R1.5 and R2.6.
   Then make a single inventory keyed by project, full commit and
   path. Start from the four pins in `mvp/tools/verifier/sources.txt`
   at `be1123f9`. Check their identities again. For CN the tree at
   the full commit is `6a280271b89631433c028ca3e6df95ed7975619b`.
   The short reference to **Cerberus** in `cn.opam` must agree with
   the full Cerberus pin in section 1, which governs. Neither full
   archive of Cerberus or CN is a source. Keep the three excluded
   files out.
2. **Account for all uses**, not just compilation: generation,
   installation, both tools' runtime searches, preprocessing,
   checks, diagnostics, licences and notices. Trace from the pinned
   rules for the common image and the separate driver. Mark each
   path as image only, driver only, or both. Take the items with no
   replacement route first. Record the reason for each omission;
   do not read omitted files. Keep the two mandatory diagnostic
   changes. Apply R1.2 to R1.4 to each file, including notices,
   and account for every previous lead and new one. Repeat the
   whole checks of `monomorphic` and `herdtools7`.
3. **Separate a refusal from the end of the inventory.** For a file
   with unresolved origin or unclear terms, refuse that input and
   every use that depends on it. Record the exact obstacle, affected
   paths and roles. Only independent, non-executing assessment of
   other items and the alternatives below may continue. Where a
   missing rule obscures its dependencies, mark the entire affected
   part unknown. A failure of the comparison, confidentiality,
   identity or coverage controls themselves stops the assessment
   immediately. Return the failure and what was reached. No repair,
   repeat or inference from the missing results under this decision.
4. **Make one return.** For each required path record exactly one
   outcome: original, edit under section 2 or Revision 1, independent
   file, new header or blocked. A replacement resolves a path, never
   the refusal of the old file. Record omissions separately. List
   every alternative considered and the reason for its outcome.
   Include the counts and projection in R2.7 even on a stop, with
   unmeasurable work identified rather than counted as zero. One
   unresolved path, notice, use, term or inventory gap blocks **both**
   trials. Return the whole list and impact to the responsible human,
   not a request to decide each match. A changed dependency or role
   outside these rules needs a new decision. Do not build a partial
   selection to see whether the missing part matters.

The scope of substitution is a required regular file of Cerberus or
CN whose original cannot be used under R1.2 and R1.3. No substitution
for licences, notices, build rules, package metadata, the two files
of section 2 item 3, test inputs, approved project sources or
expectations, or anything in the two unchanged archives, the base or
the package closure. A blocked item of any of these kinds goes on
the same list. No move of an upstream commit or of CN's library or
solver choices. No new executable dependency.

**Bound.** Start the clock at the first work on the new exercises
after sign-off. Record UTC start and finish. Allow ten eight-hour
days, counting elapsed time including waits, overlapping work once,
with no reset on resumption. The bound ends at the recorded freeze
of the complete selection, terms, comparisons, cases and projection,
before the two preparations. It is a point for reconsideration, not
a measured rate: the first inspection did not cover all the paths.
At 80 hours without that exit, stop and return the incomplete list,
costs and projected finish. No abridgement or automatic extension.

**Why one set.** Section 2's first exit already requires the library,
CN and the reference driver. Keep one Cerberus derivative and one
trial of all three in each preparation. The driver is built apart,
not installed in the common verifier image. The common repair does
not wait for M22's qualification, proof code or release. Splitting
the inputs so a driver-only failure could be set aside would need
another decision on the pins, custody and re-proof.

### R2.3 Where a replacement may come from

**Identify before reading.** Use only individually named regular
files from an open, independently maintained public Git source at
an immutable commit. The same rule applies to the interface source
for a new header. Record the project, public locator, release if
any, full commit, tree, path, mode, blob, length, SHA-256, purpose,
history of the relevant choices and exact terms. Check the Git
objects down the path as in section 2 item 2. Include the sources
of generated material and every applicable licence and exception.
No checkout, floating reference, package resolution or search using
the original text. Ordinary acquisition only; no contact with
authors or submission to another project.

**Inspect without disclosure.** R1.4 applies to **both** sides. Only
the owner's non-logging processes on the workstation see uncleared
bytes. Assess each notice and item of history separately first,
using public identities, non-text facts, exact comparisons to already
cleared notices and the inspections of R1.4. Release only what that
evidence positively clears for the intended use; a search miss never
suffices. Use cleared records and non-text evidence for the file
assessment. If the origin or terms cannot be decided that way, refuse
the source. Never execute an uncleared input, including its compiler
directives, build rules, generator or tests. Compare the original
as data only. No old image or program as an oracle.

**Rights before use.** Establish the authority for each operation
before it, including inspection, copying, modification, generation,
linking and redistribution. Apply [open tooling](open-tooling.md)
to the source, the supplied file and the combination, with commercial
and government use. Preserve every required notice, including those
of the surrounding package and the new input. Record where each
notice travels in the archive, installation and retained materials.
If a notice cannot be kept in the permitted form or the combined
terms do not work, refuse the input. No licence is assigned to
someone else's work by the recipe.

**Fix the need.** For B below, before ranking suppliers, make an
unordered set of required public names and their complete function
types and linkage. For each fact cite the independently cleared rule
or use that forces it, by source identity and byte range. Include
an externally required guard on the same terms. The assessor may
pass **only** these forced facts, with their citations, the public
path and the role. No facts derived solely from the refused file,
no prototype parameter names or original sequence. The set must
cover the entire public interface, not just current calls. An
unexplained entry or incomplete coverage blocks B.

**Bound the search.** From documented origins, coverage of the
required facts or role, maintenance and terms, rank at most two
sources per path, breaking ties by public locator in byte order.
Record the ranking before comparison with the refused file. Freeze
the two candidates independently before either comparison, if there
are two. Take the first that meets all requirements. No source found,
or neither usable, leaves the path blocked. No repeated search or
change of a candidate driven by the comparison.

**Establish independence, not just difference.** Following a
specified interface is distinct from taking the paper's expression
of it. Apply R1.2 to each supplier and its inputs. For each
non-forced choice record the introducing commit, author, source
and terms. Follow imports to their sources. If a choice matches the
paper or the refused file, also require a supplier record showing
who made that choice and from what independent material. This
includes a single optional name in the same role, any pair of
corresponding declarations in the same relative order, even with
intervening entries, and any shared grouping of two or more.
One record can cover a complete sequence if it explains the
sequence and all those choices. No word-count threshold.

An earlier date, different repository, fork, permissive label or
matching digest alone does not suffice. Refuse an untraced common
copy and any derivation from the refused material or the paper's
expression. For A a documented source **from which** the upstream
project imported its file may qualify; the reverse does not.

**Keep the two sides apart.** The preparer is an isolated local
program with an input list and no network. Give it the applicable
construction rule, the cleared independent inputs, and the limited
facts above, not this page with R2.1, earlier outputs, patches or
session history. No human or model supplies a missing token or
reconstructs a declaration from memory. Record the program, inputs,
separation, method and dates. Freeze each replacement, its contract
and independent test oracles before comparing with the original.
Only the assessor performs that comparison and checks for matching
choices against the refused material. Do not feed the differences
back to the preparer. If separation cannot be shown, refuse it.

### R2.4 Two tests for a whole file

Keep the exact destination, mode, installation path and consumers.
Do not overlay files on an extracted tree. The refused member has
no place in either archive. Supply the selected member once at its
original path. There is no partial replacement or second source
for the same path.

**A. An independent file.** This is deliberately narrow. For
example, a supplier's traced original might predate a same-length
change of ordinary prose in a copy we lack permission to edit. Use that
original only if the differences fit the following rule; no general
alternative for active code is offered. Take the complete file
unchanged from its independent pin. Establish that every byte and
position is the same except for ordinary comment prose, assessed on
both sides under R1.3. Require the same comment boundaries, nesting,
line endings, tabs, lengths, tokens and token locations. Every
notice and interpreted comment must agree and remain lawful. No
changed literal, directive, annotation, declaration, operation, data
table, model choice or control flow. Check each generator and use.
The file must pass in its own right, not as another copy. Do not
apply a second edit to it. If even identical operative text lacks
evidence of independent origin where required, this route fails.

**B. A new interface header.** For a header under Cerberus's
`runtime/libc/include/` or CN's `runtime/libcn/include/` only, make
the whole file afresh from a separately sourced interface. The
original and the generated header, not the supplying document,
must each contain only an ordinary include guard, blank lines,
ordinary comments, the notices of R2.5 and independent, fully typed,
non-variadic external function prototypes using built-in scalar
types. Apart from the guard reject definitions, directives, macros,
annotations, attributes, conditional contents, type and object
declarations, and any unrecognized construct. Do not edit names
or reorder lines in a vendor file.

- From the cleared source alone derive a positive table of public
  names, linkage, result types and ordered parameter types. Require
  one explicit entry per required name and no implicit type or
  conversion. Select by equality to the forced facts. Extract each
  row by program from named byte ranges of the cleared supplier;
  resolve neither ambiguity nor a missing fact by hand. Use the
  supplier's independently documented order restricted to that set.
  Generate no optional parameter names. Bind the table, its
  derivation, rendering rules, provenance, notices and
  full output. Generate from an empty output, never from old tokens.
  A separately written checker reads the generated file back
  against the independent source, not just the table. It shares
  no parser, table construction or rendering code with the generator.
  A reviewer must be able to repeat both steps on cleared inputs.
- Preserve an externally required guard exactly from the forced facts.
  Otherwise derive a private name from the project and path by one
  frozen rule. For a different name, check **both** names in every
  context, including generated uses, token construction and macro
  inventories. Refuse a collision, a predefined name, a test,
  definition, removal or expansion outside the guard, or any other
  observation by a consumer. Require identical protection against
  repeated inclusion. No other macro change.
- Compare the complete original and supplied interfaces locally
  before either preparation. Require the same public names, types,
  linkage, arity, parameter order, calling convention and
  visible preprocessor effects. Account for every token. The only
  permitted differences are the private guard above, optional
  prototype parameter names, order of independent declarations,
  non-operative spacing, ordinary prose and notices under R2.5.
  Establish the absence of an ordering dependency by inspection;
  no changed name binding, scope or lookup outside the prototypes.
  For a choice that matches the paper, including order, require the
  independent evidence of R1.2. A sorting rule alone does not
  supply it. Never permute until a search passes.
- Check every use, including indirect and repeated inclusion and
  use as generator data. Account for predefined and caller macros,
  substitutions in names and types, includes, source positions and
  any observable order or spelling, including in diagnostics. A
  consumer that depends on a permitted difference, an unknown
  context, or a case that cannot be checked statically without
  running the original blocks replacement. The comparison is for
  these tools and uses, not general interchangeability of C headers.

Dependence includes any change to acceptance, type, value, generated
translation, error category, clause, cause, status, or a reported
location. Preserve **all** existing diagnostic checks, even inside
the header. A position change that would move any such report is
a refusal. For the new header probes alone, fix positions inside
the new header from its frozen bytes before execution; compare them
exactly. No exemption for a location outside it. R1.6's allowance
for the display of a quotation remains confined to R1.3.

For the required file of R2.1, B is a candidate rule only. Its
shape alone establishes neither a supply of the necessary facts nor
agreement in every use. A file mixing declarations with active code
cannot take B. For a blocked runtime, generator input, diagnostic,
model or implementation that cannot take A or B, record the exact
operation, the independent source if one exists, what must be
compared, and why the present rule fails. No rewriting a library,
replacing the C semantics or retiring CN by this decision.

### R2.5 Bind the independent inputs

Keep R1.6's four rows. The two derivatives are identified as
project derivatives, **not** the originals. In `cerberus-files.tsv`
bind for each replacement:

1. the original project, full pin, path, mode, blob, length and
   digest, the refused ranges with their digests and reasons, and
   the rule requiring this member;
2. a distinct source identity for every supplier, its Git and
   notice records under R2.3, the relationship to the destination,
   A or B, and the evidence of origin, separation and rights;
3. the frozen comparison, all roles and contexts, expected interface
   and behaviour, method, tools, outputs and recorded decision;
4. the construction, all of its cleared inputs and the expected
   mode, length and SHA-256 of the final member. Bind every record
   by digest, not a reference to a mutable assessment directory.

**Terms and notices.** The project's new header text is
`GPL-3.0-only`, subject to the rights check above. Keep separately
the terms on everything used to generate it. In B allow required,
cleared notices as intact, non-interpreted comments, not ordinary
editable prose. Never edit or discard an existing notice. For A
and B allow additional required notices as regular members only,
one per distinct notice in that derivative, under `BE-NOTICES/`
inside the single archive root, named by the SHA-256 of their
unaltered bytes. Bind their sources and each association. Refuse
collisions, links, missing or extra notices, and any use as code
or generator input. Install them with the package under its prefix
in `share/doc/beryllium-verifier/` by project and digest. Check them
in both trials, the image and driver installations and every restore.
If the terms require another form not provided here, refuse the file.

For the two derivative rows the single licence field in `sources.txt`
is an inventory key, `LicenseRef-Be-Cerberus` or `LicenseRef-Be-CN`,
not an assertion of one licence. Require the corresponding complete
terms, exceptions, component mapping and notice digests in the bound
inventory. Check that resolution on the host, in the image and in
M22's manifest. Do not change the two other rows.

The working paper and raw inspection data never become build inputs.
Only cleared material, non-text decisions and public identities may
be required for reproduction. Store no external source in the
project. Use `cerberus-source.py` for both selections, the independent
read-back and assembly, `verifier-record.py` for the receipt and
comparisons and `test-verifier-inputs.py` for tests. Keep the two
derivatives' full identities and bind their inventories and assembler
in `sources.txt`. A supplier's change is a pin change even if its
output bytes do not change. No implicit updates or network fall-back.

For the assessment and trials use disposable comparison programs
only; retain their source and synthetic cases as evidence. In the
repair write the original-side structural comparison afresh in
`cerberus-source.py`, for local preparation only, with its synthetic
cases in `test-verifier-inputs.py`. Never pass the original to the
builder, a cache, the image, a test or a restore. The comparison
returns non-text facts only. The owner's separate assessment of
provenance, prose and terms is not a feature of the build tool.

In each independent preparation check the original binding as in
R1.4 and separately check the entire independent source chain and
recreate each member. Retain only cleared source bytes, the approved
construction, path objects, notices, evidence and resulting files
in the new holdings. Include every supplier in the separate backup,
restore and succession rules. On a seed, cache hit or offline restore,
verify the records and independently recreate every replacement from
the cleared sources, not from a previously generated header. Compare
with the pinned product, rebuild both archives, check them with the
second reader and verify both complete digests. Never retrieve or
reconstruct the refused bytes to restore. As in R1.4, the original
inspection and origin judgements remain trusted. A missing source,
notice, origin record or ability to reproduce stops the affected use.

### R2.6 What must pass

**Assessment exercises before selection.** In addition to R1.5, fix
the expected decisions and reasons on synthetic inputs: a genuine
independent supply, a common ancestor behind a renamed copy, missing
terms, a preparer given an old spelling, an interpreted comment, a
matched optional sequence without evidence, an independent header
with the same complete interface, a changed guard, a parameter
macro, a use sensitive to order or position and a mixed header.
Include a traced original, a fact without a source range, one name
too many and one too few, a private guard and an externally tested
one, a required supplier notice and a notice used as data.
Include two blocked files in different packages. Both must be
reported and neither may reach a build. These exercise judgement;
no program establishes legal rights.

**Before both trials.** Complete R1.4's pre-build steps and freeze
one set, including all new cases and exact expectations, before
building anything. Fix positive uses and refusals for each from the
independent contract, and check coverage against the real consumers.
No unknown or implicit dependency. For B specify cases for every
declaration and type, repeated inclusion, macro interactions and the
expected refusal of incompatible calls. Distinguish a C constraint
violation from a permitted conversion. Run the cases in each trial.

**In each trial**, on fresh inputs in isolation, keep section 2's
first exit and R1.5. Trace actual reads through generation, build,
installation and execution to the new inventory. Verify actual
search paths, include resolution, macro effects, typed signatures,
and every affected call and diagnostic against the freeze. Exercise
the installed library, CN and the separate reference driver, not a
system header or a stand-in. Where a tool does not use a member,
show that from its rules and observed reads and test the member in
its declared role. For A check generated uses again. No changed
meaning, location, category, clause, cause, result or status. Two
matching builds alone give no evidence of correct behaviour. Failure
of a trial or a required control returns to the responsible human,
with the evidence; no repeat or switch to another supplier.

**Section 3, after both trials pass.** Also test rejection of a
supplier swap, a false path or mode, an unbound source or notice,
an old member or a second provider, a stale table, a missed or
extra declaration, a different type or parameter order, a changed
macro outside the guard rule, a changed operative byte, a forged
disposition, reuse of a receipt across inventories, and a restore
with just the output.
Include the two name-count errors, missing source range, guard
collision, changed diagnostic position, invalid licence key and
missing notice at installation and restore.
Use synthetic inputs, each with a passing unchanged control and
the intended refusal reason. Test every approved difference too.
For a replacement the baseline for R1.5's tampering cases is the
frozen **new** member. Test the enforcement of recorded decisions,
not claims of origin.
Repeat the interface and behaviour checks on the actual repair and
its fresh restore, never borrowing evidence from the trials.

### R2.7 Exact changes to the earlier decisions

Everything in the signed 807 lines above stands except as follows.
In particular **uncleared text stays out of model sessions**, the
old holdings stay out of use, and the accepted tests and limits do
not move.

| Earlier provision | Only change on sign-off |
| --- | --- |
| Section 2 items 1 to 4, section 6's stop on missing permission, R1.2 to R1.4 and the corresponding rows of R1.6 | A refused required input still stops its use. Permit one inventory across independent items and the two whole-file routes of R2.4. No in-place change to any declaration. A replacement has its own identity, not an edit of the original. For it check the full file against R2.4 and R2.5 instead of applying byte-range edits. Keep every check on unchanged and edited members. |
| Section 2 custody, section 3, R1.4's preparations, R1.5 and R1.6's admission and maintenance | The Beryllium owner maintains the selections, supplier pins, generic construction of B and checks in the same named files. Add R2.5's notice members, their installation, the two licence keys, supplier and construction bindings and R2.6's checks. No further upstream maintenance. Retain both independent preparations and both trials. |
| Sections 4 to 6, R1.6's provisions for the [M8 pilot](mvp-m8-plan.md) and [M22 formalization](mvp-m22-design.md) | Include the independently supplied members in the relevant derivatives, manifests, comparisons, custody and restores. For M8 D-7 item 1 and D-10 and M22 rule 6, design 4.2 to 4.4, 4.7, 4.10, 5.2, 5.3 and section 6 decision 2, this is the limited additional source authority under the same upstream pins and named project paths. No other change of premise under stops 8 and 15. |

Project the combined cost from the inventory **before the trials**
and again before writing counted changes. Count each hand-written
selection, declaration, derivation, notice and comparison rule with
programs and the added fixtures and cases with tests, under R1.6.
Include the independent reader and likely review fixes. The old
margins of 650 and 800 lines have not been shown sufficient. At a
projected excess stop and return the figures and remaining work
together. Only the responsible human may change the 2,800 program
or 3,600 test line limit. No new project path, package, tool
lock, closure, model, solver, target, image of the monitor or claim.

Keep the full comparison and point of re-proof in section 4, every
suite and both CN solver choices. No earlier result transfers. After
the common repair is signed, M22 needs its own fresh qualification
and restore on controls before a method or target can be selected.
The release still waits for the end of M12, the supervisor-domain
work, the signed refresh and every gate at the candidate. No release
step, board work or publication by this decision.

### R2.8 Review record

One independent automated reading raised two blockers, six other
material points and three suggestions. The owner checked and
addressed all eleven. The blockers were the source of required names
and the guard, and the absence of a place for supplier notices.
The changes also bound the assessment, separate the preparer from
the comparison, define the evidence of independent origin, retain
the shared trial and distinguish the new header probes from existing
diagnostics. This was a review of the proposal alone. No input or
licence was assessed in the review.
