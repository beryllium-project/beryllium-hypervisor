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
