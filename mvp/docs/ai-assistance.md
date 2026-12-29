<!-- SPDX-License-Identifier: GPL-3.0-only -->
<!-- Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com> -->

# AI assistance in the Beryllium MVP 1.0 release candidates

This document discloses the AI assistance in developing MVP 1.0 release
candidate 4, exact commit `d70a8535` (`RC4`, responsible-human
accepted 2026-11-05), over candidate tree `X4`, exact commit `a6eaa885`;
the [claim ledger](claim-ledger.md#release)'s release table names both, and its accepted predecessors, release candidate 1, exact
commit `c5df0cfa`, accepted on 2026-10-29, release candidate 2, exact
commit `3867c66c`, accepted on 2026-10-30, and release candidate 3, exact
commit `89ef04e9`, accepted on 2026-10-31 (the MVP plan, "Release path": "Every
release surface discloses AI assistance"). It follows
[`LLM_POLICY_ALIGNMENT.md`](../../LLM_POLICY_ALIGNMENT.md), the
[M4 plan](../../planning/mvp-m4-plan.md)'s Q7 and "The AI-assistance
disclosure (M4-3)", the [M5 plan](../../planning/mvp-m5-plan.md)'s
"Documents and the claim (M5-4)", and the
[M6 plan](../../planning/mvp-m6-plan.md)'s M6-5. Each statement cites its source in
parentheses: a file with its section or field, or a Git command, run at
`30800dd3` (M4-1's commit) unless the text says otherwise; the statements
about M5 were checked at `154dc810`, the commit M5-4's revision of this
document starts from, and the statements about M6 at `f1bce832`, the
M6-3 merge. Paths are relative to the repository root. Where
this document and a record differ, the record holds. It describes how the
work was done and adds no evidence to the [claim](claim.md).

**In this repository.** This document is published in MVP 1.0's clean
repository, whose history begins at its copy commit (`RELEASE.md` at the
repository's root). The Git commands it cites ran on the private internal
repository's history, which this repository does not hold, and the commit
IDs it names are that repository's. The files it cites under `.github/`,
and the internal session handoff, are that repository's too and are not
part of this one. Section 8 discloses the assistance in the release path's
steps 2 and 3, which made this repository, section 9 the assistance
in M11, the first milestone made after the release, and sections 10
to 15 the assistance in M11's work for the board.

## 1. The responsible human

James Morris is the responsible human for Beryllium, the decision-maker on
every plan, revision, and result (section 5), and the sole approver. An AI
system is "an assisting tool, not the author, copyright holder, DCO
signatory, reviewer, or public-release approver" (`LLM_POLICY_ALIGNMENT.md`,
"Purpose").

- **Author and committer.** Each of the 135 commits from the MVP plan's
  base `0096de3e` to `30800dd3`, the MVP range below, names `James Morris
  <jmorris@namei.org>` as both author and committer (`git log
  --format='%an <%ae> | %cn <%ce>' 0096de3e..30800dd3 | sort | uniq -c`).
  These fields record the identity a commit was made under, not who ran
  the command: the assisting session `bd7da407…` (section 2), which made
  the commits from M0-5's completion on, ran `git commit` itself with that
  identity set for the command (that session's command log, outside the
  repository). The 41 commits after `30800dd3` up to `154dc810` (the rest
  of M4, Plan revision S3-A, the M5 plan, and M5-1 to M5-3) name the same
  identity as both (the same command over `30800dd3..154dc810`).
- **Two addresses.** Source files added to the internal repository, this
  document among them, carry `James Morris <jamorris@linux.microsoft.com>`
  in their copyright line, as the accepted runtime plan and the
  source-policy checkers require; `James Morris <jmorris@namei.org>` is the
  preferred identity for Git authorship and DCO sign-offs, and for new
  source in a future clean repository unless its reviewed policy requires
  another. Both identify the same responsible human
  (`LLM_POLICY_ALIGNMENT.md`, "Local authorship rules"). In the clean
  repository, files copied from the internal repository keep their bytes,
  their copyright lines among them; files new there name `James Morris
  <jmorris@namei.org>`, except where a checker binds the old line; and
  every commit is authored and committed as `James Morris
  <jmorris@namei.org>` (the release path's step 2, Q13).
- **Earlier history.** Of the 457 commits reachable from `30800dd3`, 347
  name `jmorris@namei.org`; the other 110, all dated 2026-07-14 to
  2026-08-09, name two other addresses under the same name (108) or a
  synthetic test identity (2) (`git log --format='%ad %an <%ae>'
  --date=short 30800dd3`).

## 2. The assisting system

GitHub Copilot CLI is the assisting system. M4-1's commit ends with its two
trailers (`git log -1 --format=%B 30800dd3`), and the M3 result's commit
with the same two (`git log -1 --format=%B b0a0f352`):

```text
Co-authored-by: Copilot <223556219+Copilot@users.noreply.github.com>
Copilot-Session: bd7da407-7682-492f-afbd-5e610657b601
```

Every one of the 135 commits of the MVP range carries both trailers
(`git log --format=%B 0096de3e..30800dd3 | grep -c '^Co-authored-by:
Copilot'`, and the same with `'^Copilot-Session: '`, each give 135), from
three sessions: `2d1ff5d6…` (2 commits, 2026-10-22: the MVP plan's first
candidate and its packet), `2b567477…` (58, 2026-10-23 and 24: the MVP
plan's revision 1 through part of M0-5), and `bd7da407…` (75, 2026-10-26
to 28: the rest of M0-5 through M4-1)
(`git log --format='%(trailers:key=Copilot-Session,valueonly)'
0096de3e..30800dd3 | sort | uniq -c`). All 457 commits reachable from
`30800dd3` name the assisting system the same way (`git log --format=%B
30800dd3 | grep -c 'Co-authored-by: Copilot'` gives 457). Through
`154dc810` the MVP range holds 176 commits, every one with both trailers,
from the same three sessions, `bd7da407…` now with 116 of them
(`git log --format='%(trailers:key=Copilot-Session,valueonly)'
0096de3e..154dc810 | sort | uniq -c`). The trailer
acknowledges the assisting system in the commit metadata; it does not make
it an author, copyright holder, or signatory (`LLM_POLICY_ALIGNMENT.md`,
"Purpose" and "Local authorship rules").

The models, as the records name them by role:

| Model | Setting | Role | Source |
| --- | --- | --- | --- |
| `claude-opus-5.5` | `max` effort, `long_context` tier | Implementation in M0 to M10: every package that wrote or changed source, tests, tools, proofs, or generated expectations (in M6, the core profile M6-2 and the executor M6-3, each on its own branch, `mvp/README.md`'s "M6-2" and "M6-3" entries; in M7, the guest userland, the input path, the harness, and the model's input-ring module; in M8, the concrete model's tools, stage 1's proofs, the litmus tests, the verifier, and the pilot's arms and their re-run; in M9, the log, the references, and the checker's log module; in M10, the re-proof at the base tree and the tools of the campaign's sessions, the debts, and the licence manifest); in M4 also the drafts of the release surfaces, this document among them, and in M5 their revision for release candidate 2 (M5-4); and, read-only, the steering review of the M5 plan's draft on 2026-10-29, at the responsible human's request | M0 plan, decision record (`accept 4d129808, proceed with implementation using opus-5.5 model`) and status record (`mvp_m0_implementation_model=claude-opus-5.5`); M0 to M3 result records, "Not run by SOP"; M4 plan, Q11; M5 plan, Q13 and "Decision requested"; the M5 plan packet, introduction (`then have opus 5.5 review the plan for steering input`) and section 5; `.github/copilot-instructions.md`, "Model (pinned split, 2026-10-27)" |
| `claude-fable-5.1` | `max` effort | Planning and orchestration: the plans and plan revisions, Revision 1 of security model v1, the review packets and status documents, and the review of the implementation agents' output, line by line where the records say so; in M4 also the line-by-line review of the release surfaces; in M6 also the small follow-ups after each merge (the layout's names, the ledger's pins) and the release surfaces' revision for release candidate 3 (M6-5); in M7 to M9 the plans, the security model's Revisions 2 and 3, the M8 specification (drafted from the plans and the claim, frozen by hash, the human its reviewer of record), the crosswalk, and the packets; in M10 the plan, the release surfaces' revision for release candidate 4 (M10-4), and the integration of the M8 and M9 lines. In the sessions the records name: the MVP plan's revision 1, its acceptance, and the M0 plan; M0's last session; M1, M2, M3, and M4; and M5, whose plan, Plan revision S3-A, and packet were written by the orchestrating session under the same split | MVP plan, revision record (2026-10-23); `.github/copilot-instructions.md`, "Next sequence" (the M0 text) and "Model (pinned split, 2026-10-27)"; M0 to M3 result records, "Not run by SOP"; M3 plan, Q10; M4 plan, Q5 and Q11; M5 plan, Q13; the M5 plan packet, introduction |
| `gpt-5.6-sol` | `max` effort, `long_context` tier; read-only | Automated critique, three times: the M3 plan's first draft; the accepted M3 plan with security model v1 Revision 1's first candidate `32298add`; and the M4 plan's first candidate `91f4a820` | The M3 plan packet, the Revision 1 packet, and the M4 plan packet, section 5 of each |
| `gpt-6-astra` | `max` effort, `long_context` tier; read-only | Automated critique, once: the M9 plan's first candidate `86f1c68b`, at the responsible human's request; its five blockers shaped the accepted second candidate | The M9 plan packet, section 5, and `planning/mvp-m9-plan-review-gpt-6-astra.md` (the review's text, unedited) |

Plan revision S3-C's first candidate was also read by three independent
design reviews the human directed (2026-10-31 to 2026-11-01): this
project's own session, a Codex CLI session, and a Claude Code session,
each kept unedited under `planning/` (`mvp-plan-s3c-review-copilot-cli.md`,
`mvp-plan-s3c-independent-design-review.md`,
`mvp-plan-s3c-review-claude-code.md`) and reconciled into 43 rows
(`mvp-plan-s3c-review-reconciliation.md`); they are steering input, not
decisions, and the records name their tools rather than their models.
The records name no other model. They do not name the orchestrating model
of the sessions between the M0 plan's acceptance and M0's last session,
which this document therefore does not attribute; the repository's earlier
pin, `claude-opus-5.5` for all work, "stands as history for the sessions
that ran under it" (`.github/copilot-instructions.md`, "Model (pinned
split, 2026-10-27)"). The log of session `bd7da407…` also shows a
command-running helper on `gpt-5.6-luna`, used three times on 2026-10-27,
which ran the MVP's `make` checks and one QEMU run, reported their output,
and wrote only build outputs, and the CLI's own utility calls to smaller
models, which wrote nothing (that session's log, outside the repository).

Each `gpt-5.6-sol` critique was the human's call: the first on `have it
reviewed by gpt-5.6-sol for potential steering (you decide what to
incorporate)` with `I will authorize gpt-5.6-sol for this session as a
reviewer` (M3 plan, "Decision requested"), the second on `have the updated
plan reviewed by gpt-5.6-sol` (`planning/HANDOFF.md`, the M3-1 entry), and
the third under the session SOP `ok, SOP for this session is to have
gpt-5.6-sol max long review planning steps` (M4 plan packet, introduction).
Each ran through a one-launch edit of the user-level governance hook's
required model, restored with its SHA-256 unchanged (`4f4c2c87…`; section 5
of each packet). The orchestrating session judged each finding, and the
revised text was the human's to accept (section 5 below).

## 3. What the assistance did

- **Drafting.** Under the accepted plans, the assistance drafted the plans,
  their revisions, the review packets, the acceptance records that quote
  the human's instructions, and the status documents; the `mvp/` source,
  tests, tools, scenarios, and generated expectations; M3's additions under
  `model/`; M4's release surfaces, this document among them; and in M5,
  Plan revision S3-A, the M5 plan, the partition tool, the board tools for
  a boot from reset, the U-Boot rehearsal, and this revision of the
  release surfaces (section 2's sources; `git log --oneline
  6a5f6fed..154dc810`). The plans and results went to the responsible
  human as exact commits to accept, revise, or defer (section 5).
- **Gates.** Within the authorized work packages it ran the host and QEMU
  checks, the evaluators, the kexec rehearsal in QEMU (M0 to M4), the
  U-Boot rehearsal in QEMU that replaced it (M5), and `kernel-repro` (each
  result record, section 6; for M5, `git log -1 3512c280`).
- **Board campaigns, M0 to M4.** It ran the board tools (`k3-preflight`,
  `k3-load-check`, `k3-campaign`, and `board-evidence`) from a development
  machine through the board's Fedora host, which launched every run by
  Linux kexec, reading the operator's serial log output-only and never
  typing at U-Boot (`mvp/README.md`, the sections on M0-5's, M1-5's, M2-6's,
  and M4-5's campaigns; the M1, M2, and release candidate 1 board records'
  `mvp/serial-log-note.txt`). From 2026-10-27 each campaign began only after
  the human confirmed the shared board free (`mvp/README.md`, "M1-5's first
  board campaign and its stop"; for M2, `conform k3 is free, proceed`, and
  for release candidate 1, `k3 is available for you now, proceed`,
  `.github/copilot-instructions.md`, "Next sequence").
- **Board sessions from system reset, M5.** On the responsible human's
  direction of 2026-10-29 (`modify the plan so that the mvp candidate boots
  from system reset. I don't know where those safety rules came from.`,
  with the answers Plan revision S3-A records: automation types at U-Boot
  through the operator's picocom session, every keystroke recorded), the
  board tools type fixed line templates at the board's U-Boot prompt
  through the operator's picocom session in tmux, and run `saveenv` to
  install a `be_`-prefixed boot command for the session, to select each
  image group, and to restore the human's environment at its end; the
  human is present at the install, the restore, and any recovery
  (`planning/mvp-plan.md`, "Plan revision S3-A", S3-A.1 items 3 and 6; the
  M5 plan, "Typing at U-Boot: the console tool (M5-2)", "The session
  protocol (M5-6)", and Q15). The attended characterization (M5-6a) types
  its own templates the same way and runs no `saveenv`. A session's every
  key, prompt, and reset is in its keystroke log and reset table, which its
  board record keeps under `mvp/session/` (`mvp/tools/k3-console.sh`;
  `mvp/tools/evidence.py`), and release candidate 2's evidence record
  states what was typed (the M5 plan, M5-7).
- **The partition.** The responsible human ran the partition tool,
  `mvp/tools/k3-make-partition.sh`, with `--apply` on the board on
  2026-10-30, which made the ext4 partition labelled `beryllium` from which
  U-Boot loads the images; automation does not run it (the M5 plan,
  decision record and "The partition tool (M5-1)": "no automation runs
  it"; `git log -1 f3a04a86`, whose message records that run's result).
- **kexec.** The responsible human's standing rule of 2026-10-29, `no more
  kexec unless I approve it`, clarified `no more kexec means don't use
  this from here, unless it is truly needed for something`, holds from M5
  on: M5-2 removed the kexec loader and the kexec rehearsal from the MVP
  line's tools, and release candidate 1's board records, made by Linux
  kexec, are history (`planning/mvp-plan.md`, S3-A.1 item 2; `git log -1
  6252e51b`).
- **Resets.** In M0's campaigns the human made every reset (`mvp/README.md`,
  the M0-5 entry). The M1 plan made the `k3ctl` remote reset an opt-in of
  the board tools, `K3_RESET=k3ctl`, accepted with the plan (the M1 plan,
  "The remote reset" and decision record). In M5 every reset is the
  opted-in client's or the human's, and the tools open the dongle's port
  only under the M5 plan's port-open rule (the M5 plan, "Resets and the
  dongle" and Q14). Every `k3ctl` reset of M1 to M4:

| Date (UTC) | Resets | How | On | Source |
| --- | --- | --- | --- | --- |
| 2026-10-26 | 1, the reset's first use | by hand | the human's request to run it | M1 plan, "Base and inputs" |
| 2026-10-27 | 5, M1's first campaign | the tools | the human's confirmation that the board was free | `mvp/README.md`, "M1-5's first board campaign and its stop" |
| 2026-10-27, 17:45 | 1, the board halted by that campaign's stop | by hand | `accept B, proceed` | the same section |
| 2026-10-27 | 3, after three unplanned `two-guests` runs | the tools | within the confirmed board access, by an invocation without `SCENARIO=te-poc`, outside the plan's procedure; the runs are set aside, not evidence | `mvp/README.md`, open item 45 |
| 2026-10-27 | 6, M1's second campaign | the tools | `accept B, proceed` | `mvp/results/20261027-com260-m1b/mvp/resets/` |
| 2026-10-28, 02:44:32 | 1, after M2's first campaign stopped | by hand | `remedy=A, reset_board=true` | `mvp/README.md`, "M2-6's first board campaign and its stop" |
| 2026-10-28 | 6, M2's second campaign | the tools | `conform k3 is free, proceed` | `mvp/results/20261028-com260-m2a/mvp/resets/` |
| 2026-10-28, 06:05:31 | 1, after a boot without network | by hand | `action=reset-resume, extra_reset_rule=true` | `mvp/README.md`, open item 60; the M2 record, decision record |
| 2026-10-29, 17:06:55 | 1, before release candidate 1's campaign, the board on another project's one-shot kernel | by the assisting session, the human asked and unavailable | `k3 is available for you now, proceed` | `planning/mvp-m4-result-review-summary.md`, section 3, departure 1; `mvp/README.md`, "M4-5's board campaign" |
| 2026-10-29 | 11, release candidate 1's campaign | the tools | the same instruction | `mvp/results/20261029-com260-rc/mvp/resets/` |

The three retained board records with the tools' resets hold 23 reset
records, six, six, and eleven, each beside `originals.sha256` (`ls` of the
three `mvp/resets/` directories). The records state the resets made by
hand in the passive voice ("made by hand … on the responsible human's
direction", `mvp/README.md`, open item 60); the command log of session
`bd7da407…` shows that it issued each of those four `k3ctl reset`
commands itself, the first at the human's request to run the client. M5's
resets are in its sessions' records (above).

- **Pushes and fast-forwards,** each on an instruction
  (`planning/HANDOFF.md` and `.github/copilot-instructions.md`, the entry
  of each date):

| Date | Instruction | Effect |
| --- | --- | --- |
| 2026-10-22 | `merge & push, start S3` | the development branch fast-forwarded to `0096de3e` and pushed |
| 2026-10-23 | `sure. update that, then proceed with (a) and continue development` | the development branch fast-forwarded to `1fb46419` and pushed with `beryllium/s3-mvp-plan` |
| 2026-10-24 | `push, I will work on this later when k3 is available` | `beryllium/mvp-m0` and `beryllium/mvp-m0-plan` pushed as a backup |
| 2026-10-26 | `proceed` (form answers `ff-dev`, `push`, `m1-plan`, `k3ctl`) | the development branch fast-forwarded to `6f7b6e7c` and pushed with `beryllium/mvp-m0` |
| 2026-10-27 | `push current work` | `beryllium/mvp-m1` and `beryllium/mvp-m1-plan` pushed as a backup |
| 2026-10-27 | `approve ff84533c and revisions, accept your recommendations, authorize proceeding per those` | the development branch fast-forwarded to `ccf70a3d` and pushed with `beryllium/mvp-m1` |
| 2026-10-28 | `approve 1 & 2. proceed` | the development branch fast-forwarded to `50b77c00` and pushed with `beryllium/mvp-m2` and `beryllium/mvp-m2-plan` |
| 2026-10-28 | `push all work`; `then proceed with (1) and (2)` | `beryllium/mvp-m3` and `beryllium/mvp-m3-plan` pushed; the development branch fast-forwarded to `fb8accc9` and pushed |
| 2026-10-29 | `no worries on the other project, correct decision. accept c5df0cfa, commit & push, I will review in detail.` | `beryllium/mvp-m4`, through release candidate 1's acceptance record and the operator's walkthrough, and `beryllium/mvp-m4-plan` pushed as a backup; the development branch unchanged |

The records state each push and its instruction
(`planning/mvp-m4-result-review-summary.md`, decision record, for the last
row). The command log of session `bd7da407…` shows that it issued the
`git push` commands of the last six rows itself; the earlier sessions'
logs were not consulted. No M5 branch has been pushed (`git for-each-ref
refs/remotes/origin`, 2026-10-30): the M5 plan authorizes no push, merge,
or tag (the M5 plan, decision record).

## 4. What the assistance never did

- **Sign.** No commit message carries `Signed-off-by`: `git log --all
  --format=%B | grep -c Signed-off-by` gives 0 over every ref (522 commits
  on 2026-10-28, and 570 on 2026-10-30), and `git log --format=%B
  fb8accc9~200..30800dd3 | grep -c Signed-off-by` gives 0 over 231
  commits. Only James Morris may add one, after his own review and DCO
  assessment (`LLM_POLICY_ALIGNMENT.md`, "Binding upstream requirements").
- **Accept or approve.** Every acceptance in section 5 is the human's
  instruction, given in reply to a packet's request to accept, revise, or
  defer an exact commit (each record's decision record). A packet must not
  infer acceptance, sign for a human, push, tag, publish, or start
  dependent work (`.github/copilot-instructions.md`, the
  `human-review-summary` SOP).
- **Publish.** It created no public repository, selected nothing to
  migrate, and made no tag or release; the repository is private, its
  public release is blocked, and automation may not create or populate a
  public repository, select what migrates, or archive this one
  (`LLM_POLICY_ALIGNMENT.md`, "Purpose" and "Future clean public
  repository"; the MVP plan, "Release path"; the M4 plan, decision record).
- **Touch the board or push without direction.** Each reset and push in
  section 3 follows the direction named there. From 2026-10-27 the board
  was reserved: "Do not touch the K3 without the responsible human's
  confirmation" (`planning/HANDOFF.md`, the direction of 2026-10-27),
  renewed on 2026-10-28 as "no board access without the human's
  confirmation" (`.github/copilot-instructions.md`, "Next sequence"); M4's
  campaign waited on that confirmation (the M4 plan, Q2 and stop condition
  7), and M5 issues no board command before the human has created the
  partition and confirmed the board free (the M5 plan, decision record).
  The departures from a plan's board procedure are the three unplanned
  runs of section 3 and the reset before release candidate 1's campaign
  (`planning/mvp-m4-result-review-summary.md`, section 3, departure 1).
- **Act as the reviewer of record.** The `gpt-5.6-sol` critiques, the
  `claude-opus-5.5` steering review of the M5 plan's draft, and the
  orchestrating model's reviews are automated analysis for steering: the
  first critique was asked for "for potential steering (you decide what to
  incorporate)" (M3 plan, "Decision requested"), the M5 review "for
  steering input" (the M5 plan packet, introduction), and the M4 plan calls
  model critiques "automated analysis for steering" (M4 plan, "The
  AI-assistance disclosure (M4-3)"). The review of record is the responsible
  human's review and decision on each exact commit (section 5). No result
  was reviewed by another model (the result records, "Not run by SOP"; the
  M4 plan, Q5).

## 5. The milestones and their acceptances

Each instruction is verbatim from the record's decision record, which also
checks that the abbreviation resolves to the exact commit:

| Decision | Exact commit | Date | Instruction | Record |
| --- | --- | --- | --- | --- |
| The MVP plan (S3), revision 1 | `93967fbac926b4fdfdfe636df4d07e8926b625b7` | 2026-10-23 | `accept 93967fba` | `planning/mvp-plan-review-summary.md` |
| The M0 plan | `4d129808979cb54b7e0a7cc0b3e79d39533e0b9c` | 2026-10-23 | `accept 4d129808, proceed with implementation using opus-5.5 model` | `planning/mvp-m0-plan-review-summary.md` |
| The M0 result, with Plan revisions M0-A, M0-B, and M0-C | `b266972563a39b0687ba2ac8c5b4cb943f3c766a` | 2026-10-26 | `accept b26697` | `planning/mvp-m0-result-review-summary.md` |
| The M1 plan | `7b2c055c1587f9582812a575b296cd625746662b` | 2026-10-26 | `accept 7b2c055c` | `planning/mvp-m1-plan-review-summary.md` |
| The M1 result, with Plan revisions M1-A and M1-B | `ff84533cb3c13d89063be77652575347c2a82757` | 2026-10-27 | `approve ff84533c and revisions, accept your recommendations, authorize proceeding per those` | `planning/mvp-m1-result-review-summary.md` |
| The M2 plan | `854a54152502c4c9a14fe2d1897d907a358a8251` | 2026-10-27 | `accept 854a5415 , gpl 2.0 only ok` | `planning/mvp-m2-plan-review-summary.md` |
| The M2 result, with Plan revision M2-A | `18d552bc4cf3a463bc4dc491e5e346989e5a521c` | 2026-10-28 | `accept 18d552bc` | `planning/mvp-m2-result-review-summary.md` |
| The M3 plan | `c2c249f4c3d364590d2e505a4f6fb5e65456ff81` | 2026-10-28 | `accept c2c249f4` | `planning/mvp-m3-plan-review-summary.md` |
| Security model v1, Revision 1 (M3-1) | `019cca64971d2399faba3d768d6f5b1fc9145198` | 2026-10-28 | `accept 019cca64` | `planning/security-model-v1-revision-1-review-summary.md` |
| The M3 result | `b0a0f352d7969a8f8cf28cf0d25b89fc372e70f2` | 2026-10-28 | `6000 per lane, so 12,000 combined soft limit. accept b0a0f352` | `planning/mvp-m3-result-review-summary.md` |
| The M4 plan, with M4 authorized | `0d02df725541e4e8f93b3fc3de002358827aa1da` | 2026-10-28 | `accept 0d02df27, authorize M4`, read as `accept 0d02df72`: `0d02df27` matches no object, and its prefix `0d02df` resolves only to this commit | `planning/mvp-m4-plan-review-summary.md` |
| The M4 result, MVP 1.0 release candidate 1, with Plan revision M4-A | `c5df0cfae26ce5529cd1ef112911063fcf5b56d8` | 2026-10-29 | `no worries on the other project, correct decision. accept c5df0cfa, commit & push, I will review in detail.` | `planning/mvp-m4-result-review-summary.md` |
| Plan revision S3-A of the MVP plan, then the M5 plan, with M5 authorized | `0d134bbc49377576b961989831a02c068b479355`, then `0066794dbec22807d46cc274f2ad00fb79b555ae` | 2026-10-29 | `accept 0d134bbc and 066794d, authorize m5`, read as `0066794d`: `066794d` matches no object, and `0066794d` resolves uniquely to the M5 plan | `planning/mvp-m5-plan-review-summary.md` |

Release candidate 2's commit is the responsible human's to accept, revise,
or defer at M5's end, and this document is part of what that review covers
(the M5 plan, "Work packages", M5-7); release candidate 1's acceptance
stands as history and is not reopened (the M5 plan, Q16).

## 6. For a Linux submission

Linux's `coding-assistants.rst`, at the revision `LLM_POLICY_ALIGNMENT.md`
checked on 2026-10-31 (`36aad21d50d1`), requires the responsible human's
review of AI-generated code, a human `Signed-off-by` for the Developer
Certificate of Origin, and full human responsibility, and AI agents must
not add `Signed-off-by` tags; its `generated-content.rst` asks that the
cover letter and changelog say what tools were used, their inputs or a
summary of the prompts and the assistance, which portions they affected,
and how the submission was tested (`LLM_POLICY_ALIGNMENT.md`, "Binding
upstream requirements"). The `Assisted-by` tag that the revision first
checked (2026-07-16) required was reduced to `Assisted-by: LLM` upstream on
2026-08-03 and removed on 2026-10-14; the policy document's "History of the
attribution rule" records it. That is the destination's rule, and it is not
applied here: the MVP range's commits carry the trailers of section 2, no
`Assisted-by` tag, and no `Signed-off-by` (`git log --format=%B
0096de3e..30800dd3 | grep -c '^Assisted-by:'` gives 0, as it does over
`0096de3e..154dc810`; section 4). Eight earlier commits, of 2026-07-16 to
18, carry `Assisted-by: GitHub-Copilot-CLI:gpt-5.6-sol` tags (`git log
--format=%B 30800dd3 | grep '^Assisted-by:'`), the rule of their day. A
patch derived from this work would carry the disclosure in its cover letter
and changelog in the form above, this document being its source, with James
Morris's own `Signed-off-by` and no `Assisted-by` tag unless the
destination's policy at that time asks for one (`LLM_POLICY_ALIGNMENT.md`,
"Binding upstream requirements").

Every file under `mvp/` with a license line is `GPL-3.0-only` but the guest
module `mvp/guest/mgmt/be-mgmt.c`, a `GPL-2.0-only` test input built
against the guest kernel (`git ls-files mvp | xargs grep -h -o
'SPDX-License-Identifier: [A-Za-z0-9.-]*' | sort | uniq -c`; the M2 plan,
decision record). Linux is `GPL-2.0-only`, so current Beryllium
implementation text must not be submitted directly for inclusion, and any
in-tree work needs a separate licensing and provenance decision
(`LLM_POLICY_ALIGNMENT.md`, "License boundary").

## 7. Scope of this disclosure

This document covers the MVP 1.0 release candidates' development history
in the private internal repository, as their plans and records state it, from the MVP
plan's first candidate (2026-10-22) to M4-3, the commit that added this
document, and, as M5-4 revised it for release candidate 2, through
`154dc810`; the plans and records are the source of truth (the M4 plan,
"The AI-assistance disclosure (M4-3)"; the M5 plan, "Documents and the
claim (M5-4)"). M4-4 to M4-6 ran under the same model split (the M4 plan,
Q11), and the M4 evidence record and packet, written at M4-6, record them;
M5-5 to M5-7, release candidate 2's characterization, board session,
gates, and packet, run under it too (the M5 plan, Q13), and its evidence
record and packet record them. The accepted work the MVP builds on, the
R-series core whose bytes it keeps, the B-series bring-up it was ported
from, the S1 synthesis, and security model v1, carries the same trailer
(section 2) and is not itemized here. What source, artifacts, and history
migrate to a clean public repository, and in what form, is the
responsible human's decision at the release path's step 2; nothing here
selects or publishes anything (the MVP plan, "Release path";
`LLM_POLICY_ALIGNMENT.md`, "Future clean public repository").

## 8. The release path's steps 2 and 3

This repository was made under the release path's steps 2 and 3 (the MVP
plan, "Release path"; the step 2 selection,
`planning/mvp-release-step-2.md`; the step 3 plan,
`planning/mvp-release-step-3-plan.md`), in one Copilot CLI session,
`c9f9a152-50f1-4e28-a3c6-6b0865b78703`. Every commit of this repository
carries that session's `Copilot-Session` trailer beside the
`Co-authored-by: Copilot` one (`git log
--format='%(trailers:key=Copilot-Session,valueonly)'`). The owner session
and its sub-agents ran Claude Opus 5.5 (`claude-opus-5.5`), the
sub-agents at `max` effort with the `long_context` tier (the step 3 plan,
section 5), but for the two reviews before release (below). The
responsible human selected that model for the session;
in the milestones' sessions, as section 2 records, planning,
orchestration, and review ran on `claude-fable-5.1`.

| Work | Made by | Under |
| --- | --- | --- |
| Step 2's proposal of what migrates, and its review packet | A sub-agent of the owner session; reviewed by the owner session | The form answer `run=both_lanes` (2026-11-05) |
| The selection | The responsible human | `accept 38fa3a08` (2026-11-06) |
| Step 3's plan and its review packet | A sub-agent of the owner session; reviewed by the owner session, whose review notes are part of the record | `ff + push, write the step 3 plan, create the clean repo` (2026-11-06) |
| The plan's acceptance | The responsible human | `accept 6944d7b4` (2026-11-06) |
| The internal tools that copy, scan, and record this repository (in the internal repository) | A sub-agent; reviewed by the owner session | The plan's acceptance |
| The copy commit | The owner session, running the tools' `copy` command | The plan's acceptance |
| The scans, gitleaks among them, and the proposed classification rules | The owner session | The plan's acceptance |
| The classification of every finding | The responsible human | `classify as proposed` (2026-11-06) |
| The adaptations' texts: A6, A1, A7, and A8 | The owner session | The plan's acceptance |
| The adaptations' code: A2, A3, A4, and A5 | A sub-agent; each commit reviewed by the owner session | The plan's acceptance |
| The recheck of the Linux kernel's AI and patch-process documents (the plan's Q10) | The owner session | The plan's acceptance |
| A security review of the signed exit commit, read-only | A sub-agent on an unlisted model | The responsible human's direction of 2026-11-06 for two reviews before release |
| A review of the project's state before release, read-only | A sub-agent on `claude-fable-5.1` | The same direction |
| The proposed category of each review finding: before MVP 1.0, after it, or deferred for more analysis | The owner session | The same direction |
| The fixes F1 to F4, in the tools and gates, and D3, in the planning site's configuration | A sub-agent; each commit reviewed by the owner session | The same direction |
| The fixes D1 and D2, in the documentation | The owner session | The same direction |
| Accepting the fixes and the categories | The responsible human | Its own instruction |
| Approving the exit commit, signing off, approving the public commit and its tag, and publishing | The responsible human alone | Each its own instruction |

The project review ran on `claude-fable-5.1` and the security review
on an unlisted model, each chosen by the responsible human for that
session. Their reports, unedited, are kept in the private internal
repository's planning record; `RELEASE.md` lists each fix with the
findings it answers.

No AI system selected what migrated, classified a scan finding, accepted
a review finding's category, approved a commit, added a `Signed-off-by`,
or published anything (`LLM_POLICY_ALIGNMENT.md`, "Beryllium public
GitHub release boundary").

## 9. After the release: M11, the physical boundary

This section covers M11 alone ([its plan](../../planning/mvp-m11-plan.md)).
M11 was made after MVP 1.0, on this repository's own history, in two
Copilot CLI sessions: `53108cb4-3892-4b32-8676-b84a1e373797`, on the
development laptop, from the plan's acceptance on 2026-11-11 to
2026-11-15; and `3c4fb211-3c09-44ad-aa0c-03005b177919`, on the
workstation, from 2026-11-15. Every commit of M11 carries its session's
`Copilot-Session` trailer beside the `Co-authored-by: Copilot` one, and
the responsible human's `Signed-off-by`, which he alone adds (`git log
--format='%(trailers:key=Copilot-Session,valueonly)'`). The commits that
this section's sources name are this repository's.

The practice is the one that sections 3 and 4 describe, as the plan's
"Order" requires. An owner session plans, writes the documents and the
claim's words, and reviews. Sub-agents write the code, the tests, and
the tools. The owner session reads every change line by line before it
lands, and runs the checks and the gates on the landed tree. The
responsible human selected each session's model.

- The second session's owner ran on `claude-fable-5.2`. Its coding
  sub-agents and its reviewing sub-agents ran on Claude Opus 5.5
  (`claude-opus-5.5`, `max` effort, `long_context` tier).
- In the first session the coding sub-agent ran on an unlisted model,
  but for the three pieces that the table names, and the reviewing
  sub-agents ran on `claude-opus-5.5`.
- In both sessions some mechanical work (searches and command runs) ran
  on `gpt-5.6-luna`.

| Work | Made by | Under |
| --- | --- | --- |
| The M11 plan, the entries of its decision record, the proof-impact review, the evidence record, and the words of the README, the guide, the claim's page, and the ledger's rows | The owner session; reviewing sub-agents read the plan's drafts | Plan revision S3-D's acceptance, then the plan's |
| The plan's acceptance, and each decision that a stop or an open question of the plan returned to him | The responsible human | His replies, which the plan's decision record quotes |
| M11-2's tools (the list of runs near a time limit, the firmware base's fetch and build, the end-of-run oracle, the switch of every run to the firmware base, the proof arm's count of provers), M11-3 (the layout), M11-4 (signalling by timer ticks), and M11-5 (the descriptor's generator, backend, and checker) | A coding sub-agent on an unlisted model; each change read line by line by the owner session | The plan's acceptance |
| M11-6, the firmware additions, with their configuration and their tests; and the tenth patch, in M11-7 | A coding sub-agent on `claude-opus-5.5`, afresh from the plan, with no access to the characterization's scratch; each patch names the tool in an `AI-assisted-by` line. The owner session's review went back to the writer as comments | The plan's D-2 and Q9 |
| The litmus record's excerpts, found again in the compiled monitors at each re-proof point; and the verifier's time limits, doubled | Sub-agents on `claude-opus-5.5`; read by the owner session | The plan's D-11; the responsible human's reply of 2026-11-13 |
| The tool lock's move to the workstation; M11-7 (step 1 of the boundary, the hostile-monitor images, the negatives); M11-8 (step 2); M11-9's tools (the ledger's second set, the record tool's kind); and the board tools' changes of those days | Coding sub-agents on `claude-opus-5.5`; each change read line by line by the owner session | The plan's acceptance; the responsible human's directions |
| Every sign-off, and every push to the public repository | The responsible human alone | Each his own act |

No AI system accepted the plan or a result, decided a stop, re-set a
limit, added a `Signed-off-by`, or pushed. Nothing of M11 has been sent
to another project by automation; whether to offer the firmware
additions is the responsible human's decision (the plan's D-2).

The M12 lane's commits, made in the same weeks, carry another session's
trailer; that lane's own pages describe it.

## 10. After the release: M11-B, the board's tools

This section covers M11-B1 and M11-B2 alone: the tools for the M11
candidate's runs on the board, and the one M-mode addition
([the board addendum](../../planning/mvp-m11-board-addendum.md)). They
were made in section 9's second session,
`3c4fb211-3c09-44ad-aa0c-03005b177919`, on the workstation, on
2026-11-18 and 19, by the practice that section 9 describes. No board
step is part of them.

- The owner session ran on `claude-fable-5.2`. It wrote the addendum,
  the entries of the decision record, each lane's brief and reviews,
  the commit messages, the ledger's notes, and the words of the README
  and the guide. It read every change line by line, changed the tools
  one rule at a time to see that their tests fail, and ran the checks
  on the stacked and the landed tree.
- Five coding sub-agents on Claude Opus 5.5 (`claude-opus-5.5`, `max`
  effort, `long_context` tier) wrote the code, the tests, and the
  tools, each in a lane of its own, from the addendum and its brief.
- Two more sub-agents on the same model worked on the addendum itself:
  one read the vendor's published sources and files for its facts, and
  one reviewed its drafts.

| Work | Made by | Under |
| --- | --- | --- |
| The board addendum, the entries of the decision record, and the words of the README, the guide, the commit messages, and the ledger's notes | The owner session; a reviewing sub-agent read the addendum's drafts | Plan revision S3-E's acceptance, then the addendum's |
| The addendum's acceptance, and each decision that a stop returned to him: the soft limits re-set twice, and one erratum of the addendum | The responsible human | His replies, which the plan's decision record quotes |
| The eleventh patch of the firmware's series (a reset device that only halts), the firmware build's settings for the board, the end of a run whose machine halts, and their rows under QEMU | A coding sub-agent on `claude-opus-5.5`, the patch written afresh from the addendum under BSD-2-Clause, with an `AI-assisted-by` line and no access to the characterization's scratch | The addendum's B-1 and B-2; the plan's D-2 and Q9 |
| The frame, the recipe for the firmware's tree, the board's description, the backend's and the checker's board platform, the generator's board rules, the board's hostile-monitor images, the board gate's steps, and the evaluator's side | A coding sub-agent on `claude-opus-5.5` | The addendum's B-1, B-3, and B-10 |
| The capture checker's form for a boot from a card, and the ledger tool's method for a board run | A coding sub-agent on `claude-opus-5.5` | The addendum's B-8 and B-11 |
| The card's makers and the card reader's tool | A coding sub-agent on `claude-opus-5.5` | The addendum's B-4 |
| The sittings' driver, the console tool's rule for a card, the readings, and the sitting's record | A coding sub-agent on `claude-opus-5.5` | The addendum's "The sittings, and their sessions" |
| Every sign-off, and every push to the public repository | The responsible human alone | Each his own act |

No AI system accepted the addendum or a result, decided a stop, re-set
a limit, added a `Signed-off-by`, or pushed, and none contacted the
board for these two packages. In the packages after them the session
writes each card, on the workstation, through the one card reader
whose access rule the responsible human installs (the addendum's QB4),
and each sitting at the board needs his word and his presence.

## 11. After the release: M11-B3 and M11-B4, the card, the first sitting, and its corrections

This section covers M11-B3 (the gates, and the first sitting's card)
and M11-B4 as far as the first sitting and the corrections that
followed it. They were made in the same session as section 10, on the
workstation, from 2026-11-19 to 2026-11-20, by the same practice. This
is the first part of M11 in which an AI system acted on the board.
Before it, the owner session had read the board's NOR on the
responsible human's word (2026-11-16), with a reader made for that
from the board tools, and had run the one rehearsal of the MVP plan's
revision S3-E with him present (2026-11-17).

- **The card.** The owner session, on `claude-fable-5.2`, made the
  card's image and wrote it to the card with the card reader's tool,
  through the one reader whose access rule the responsible human had
  installed, and read the card back.
- **The first sitting** (2026-11-20). The responsible human gave his
  word for it and was at the board; he put the card in the slot and
  took it out. The owner session ran the sitting's steps, each through
  the tools: the preflight and the staging over SSH, the resets by the
  dongle, and the typed lines of the reading of the NOR. Nothing was
  typed while the card was in. When the first boot from the card
  stopped and the tools could not close the sitting, the owner session
  closed it by hand, on his word: one reset by the dongle through the
  pinned client, and a reading of the NOR by the reader that the
  rehearsal had used. Those steps are outside the sitting's record,
  and the plan's decision record tells them.
- **The cause.** The owner session found it in the vendor's published
  sources and the firmware base's source, and then in a post of the
  firmware project's own mailing list that says the same. One
  sub-agent on Claude Opus 5.5 (`claude-opus-5.5`) then read the boot
  chain through in those sources, from the SPL to the firmware's
  console, and reported what else could stop a boot. The owner session
  wrote the decision record's entry. The cause is established from
  sources, and is not shown on the board.
- **The corrections.** Four coding sub-agents on `claude-opus-5.5`
  (`max` effort, `long_context` tier) wrote them, each from a brief
  and a design that the owner session had accepted. The owner session
  read every change line by line, changed the tools one rule at a time
  to see that their tests fail, and ran the checks.

| Work | Made by | Under |
| --- | --- | --- |
| The gates at M11-B3's commit, the firmware's and the card image's pins, and the card written and read back | The owner session | The addendum's M11-B3 and QB4 |
| The first sitting's steps on the board, and its close by hand | The owner session, through the tools, with the responsible human at the board | His word for the sitting, and his word for the close |
| The decision that followed the first sitting: the erratum to the addendum's B-3, and three soft limits re-set | The responsible human | His reply, which the plan's decision record quotes |
| The entries of the decision record, the briefs and reviews, the commit messages, the ledger's notes, and the words of the README and the guide | The owner session | The addendum, and that decision |
| The sweep of working names out of the tools' comments and messages | A coding sub-agent on `claude-opus-5.5` | The README's open item 140 |
| The recipe's console step, its rule in the recipe's check and in the independent checker, and QEMU's tree at tier 1 | A coding sub-agent on `claude-opus-5.5` | The erratum to B-3 |
| The record of a sitting that stopped, made at a later commit | A coding sub-agent on `claude-opus-5.5`, which stopped on a network failure after this part | The addendum's "The sittings, and their sessions" |
| The console tool's reset after a boot from a card that stopped, the driver's flag, the stop's name, the form's facts, and the ledger's rule for a cited sitting's record | A second coding sub-agent on `claude-opus-5.5`, from the first one's design | The same |
| Every sign-off, and every push to the public repository | The responsible human alone | Each his own act |

No AI system accepted a result, decided a stop, re-set a limit, added
a `Signed-off-by`, or pushed. No AI system wrote to the board's NOR
flash, changed its saved environment, or typed while a card was in
the slot.

## 12. After the release: M11-B4, the first sitting's second run

This section covers M11-B4 from the corrections of section 11 to the
first sitting's second run and its record. It was made in the same
session as sections 10 and 11, on the workstation, on 2026-11-20 and
2026-11-21, by the same practice. No sub-agent took part in it, and
none had access to the board.

- **Before the run.** The owner session, on `claude-fable-5.2`, ran
  the gates again at the commit that holds the corrections, pinned
  the firmware build and the card's image, and wrote the card and read
  it back, as in section 11. After the responsible human's sign-off of
  that range, a script of the owner session's made the first run's
  record with the corrected record tool, and then a clean clone at the
  signed commit with a whole check, the board gate, and the card's
  image again. The script ran unattended, behind `verify`.
- **The second run** (2026-11-21). The responsible human gave his
  word for it and was at the board; he put the card in the slot, took
  it out, and put it back in the reader. The owner session ran the
  sitting's eleven steps, each through the tools: the preflight and
  the staging over SSH, six resets by the dongle, and the typed lines
  of the two readings of the NOR. Nothing was typed while the card was
  in. The tools judged each boot from the card before the next reset;
  the owner session judged none by hand.
- **The records and the facts.** The record tool made both runs'
  records. The owner session read each record before it was
  committed, wrote `mvp/k3/observed.json` from the three boots of the
  second run, and wrote the decision record's entry, the evidence
  sections, and the words of the README and the guide.

| Work | Made by | Under |
| --- | --- | --- |
| The gates again, the pins, and the card written and read back again | The owner session | The decision record's entry of the responsible human's `fix: go` |
| The second run's steps on the board | The owner session, through the tools, with the responsible human at the board | His word for the sitting |
| The two runs' records | The record tool, run by the owner session, the first run's by its script | The addendum's "The sittings, and their sessions" |
| `mvp/k3/observed.json`, the decision record's entry, the evidence sections, and the words of the README and the guide | The owner session | The addendum's B-6 and B-8 |
| Every sign-off, and every push to the public repository | The responsible human alone | Each his own act |

No AI system accepted a result, decided a stop, re-set a limit, added
a `Signed-off-by`, or pushed. No AI system wrote to the board's NOR
flash, changed its saved environment, or typed while a card was in
the slot.

## 13. After the release: M11-B4, the second sitting's preparation

This section covers M11-B4 from the first sitting's record to the
second sitting's pins: its three firmware builds, their card images,
and two corrections of tools that the work brought out. It was made
in the same session as sections 10 to 12, on the workstation, on
2026-11-21, by the same practice. Nothing in it touched the board.

- **The builds and the card images.** The owner session, on
  `claude-fable-5.2`, ran the board gate on the host and `evaluate`
  with the gate inside the evaluator, so that each of the three
  firmware builds was made twice and compared. It made the card
  images, wrote the decision record's two entries and the pins, and
  wrote `anchor`'s image to the first sitting's card and read it
  back, through the card reader's tool.
- **The frame tool's self-test.** A whole check at the first form of
  the pins' commits failed in that self-test (the README's open item
  144), and the owner session found the cause. One sub-agent on
  Claude Opus 5.5 (`claude-opus-5.5`) wrote the correction, in a clone
  of its own; it used no board, device, or network. The change is
  nine lines added and six removed, inside the self-test alone. The
  owner session read each line, ran the self-test with and without
  the change in the states of the pins file, and tried two changed
  rules of the tool against it.
- **The console tool's helper.** Two whole checks then stopped at one
  case of the board tools' dry run (the README's open item 142). The
  owner session read the cause from the two runs' records, a stale
  read of the log in the helper, and reproduced it in scratch without
  timing. A second sub-agent on `claude-opus-5.5`, in a clone of its
  own, with no board, device, or network, wrote the correction and a
  case for the dry run, and read every wait of the board tools for
  the same pattern. It stopped at one verdict that the small
  correction did not fit, the reason for an MVP that hangs, and put
  it to the owner session, which chose the form that it proposed.
  The change is 122 lines added and 16 removed, in the helper and the
  dry run. The owner session read each line, ran the new case against
  the helper before and after, and changed six of its guards one at a
  time to see the case fail.

| Work | Made by | Under |
| --- | --- | --- |
| The three firmware builds, their comparison, the card images, the two entries, and the pins | The owner session | The addendum's B-1 and B-4 |
| `anchor`'s image written to the card and read back | The owner session, through the card reader's tool | The addendum's QB4 |
| The correction of the frame tool's self-test | A sub-agent on Claude Opus 5.5; each line read by the owner session | The README's open item 144 |
| The correction of the console tool's helper, its case in the dry run, and the reading of the board tools' waits | A second sub-agent on Claude Opus 5.5; each line read by the owner session | The README's open item 142 |
| The README's words and open items, and the evidence section | The owner session | The addendum |
| Every sign-off, and every push to the public repository | The responsible human alone | Each his own act |

No AI system accepted a result, decided a stop, re-set a limit, added
a `Signed-off-by`, or pushed.

## 14. After the release: M11-B5, the second sitting's first run and its correction

This section covers M11-B5 from the second sitting's first run, which
stopped, to the correction of the firmware's heap on the board and
the second sitting's builds and card images made again. It was made
in the same session as sections 10 to 13, on the workstation, on
2026-11-21, by the same practice.

- **The session at the board.** The responsible human was at the
  board, moved the card, and gave his word for the sitting and for
  the card's insertion and removal. The owner session, on
  `claude-fable-5.2`, ran the sitting's steps through the driver.
  Each reset was the dongle's, and nothing was typed while the card
  was in. The first boot from the card stopped in the firmware's cold
  boot, and the sitting was closed by its own steps.
- **The owner session's first account of the stop was wrong.** It
  told the responsible human that the firmware had gone silent after
  its digest line. The capture holds two lines of the firmware's own
  that say why it stopped. The form of that time quoted neither, and
  the owner session had read the form's findings and not the
  capture's end. It found the lines within the hour, corrected what
  it had said, and established the cause from them, the series'
  source, and the build's sizes.
- **The correction.** One sub-agent on Claude Opus 5.5
  (`claude-opus-5.5`), in a clone of its own, with no board, device,
  or network, measured the firmware's heap under QEMU for each part
  of the board's load, and wrote the change: the heap's size in the
  board's trees, the three rows that size it, the form's rules for
  the firmware's failure lines and its heap line, and the firmware
  page's words. It found that sixteen harts and the vector length do
  not reproduce the board's stop without the board's APLIC sources,
  stopped, and put the choice of the size to the owner session, which
  chose 256 KiB and a floor of 64 KiB. The change is 698 lines added
  and 121 removed, in thirteen files, the claim ledger's apart.
- **What the owner session did with it.** It read each line. It
  judged the first sitting's three captures and the stopped capture
  with the changed form, privately. That showed that the form's
  first version counted a stamped empty line of the vendor's U-Boot,
  with which every boot of the second sitting would have stopped;
  the sub-agent corrected it. The owner session ran the form's rules
  for the OpenSBI domains on a real banner of the firmware under
  QEMU, and changed eight rules of the backend, the checker, and the
  form one at a time to see their tests fail. One of those changes
  failed no row, and the sub-agent added a row for it.
- **The builds and the card images.** The owner session made the
  second sitting's three firmware builds again on the host and inside
  the evaluator, compared them, made their card images, and wrote
  the decision record's entries and the pins, as in section 13.

| Work | Made by | Under |
| --- | --- | --- |
| The sitting's steps, its close, and its record | The owner session, through the sittings' driver, with the responsible human at the board | The addendum's sittings; each session on his word |
| The cause of the stop | The owner session, from the capture, the series' source, and the build's sizes | The addendum's stop B6 |
| The heap's size in the board's trees, the three rows, the form's rules, and the firmware page's words | A sub-agent on Claude Opus 5.5; each line read by the owner session | An erratum to the addendum's B-3, decided by the responsible human's sign-off |
| The choice of 256 KiB and of the floor | The owner session, from the sub-agent's measurements | The same |
| The three firmware builds, their comparison, the card images, the entries, and the pins | The owner session | The addendum's B-1 and B-4 |
| The README's and the guide's words, one sentence of the firmware page, the open items, and the evidence section | The owner session | The addendum |
| Every sign-off, and every push to the public repository | The responsible human alone | Each his own act |

No AI system accepted a result, decided a stop, re-set a limit, added
a `Signed-off-by`, or pushed.

## 15. After the release: M11-B5 and M11-B6, the second sitting's second run and the board's result

This section covers the second sitting as it was run again, and the
words for the board's result. It was made in the same session as
sections 10 to 14, on the workstation, on 2026-11-22, by the same
practice.

- **The session at the board.** The responsible human was at the
  board, moved the one card between the board and the reader six
  times, and gave his word for the sitting and for each of its three
  sessions. The owner session, on `claude-fable-5.2`, ran the
  sitting's steps through the driver. Each of the ten resets was the
  dongle's, and nothing was typed while the card was in. The form
  judged each of the five boots before the next reset, and found no
  stop.
- **One step was taken up again.** The first preflight stopped,
  because the board had been reset a little before, not by the
  session, and was still booting. The owner session read the end of
  that boot in the serial log by the form of its lines, made one TCP
  connection to the board's SSH port to see that it answered, and
  ran the step once more, as the driver allows.
- **The card between the sessions.** The owner session ran the card
  tool's read-back, dry run, write, and read-back for the next image
  from a script of its own, which gave the dry run's confirmation to
  the write. The owner session did not read the dry run's output
  between the two.
- **The record.** The sittings' record tool made it at the sitting's
  commit. The owner session read it before it was committed: the
  boot ROM's lines, and a search of every file for an identifier of
  the board, the workstation, or the account, and for a digest of
  the flash. It printed M-mode's count lines from the private
  captures while the sitting ran, to see them; the record's excerpts
  hold the same lines.
- **The words.** The claim page's paragraph about the board and the
  limit's new sentences are the plan's, fixed before the sitting
  (the board addendum's B-11 and the decision record of
  2026-11-18); the owner session copied them and compared them with
  the plan by script. The ledger's board rows, their notes, the
  README's and the guide's words, the root README's note on M11,
  three planning pages' statements of what ran on the board, the
  decision record's entry, and the evidence section are the owner
  session's. No code was written or changed for this part, and no
  sub-agent took part in it.

| Work | Made by | Under |
| --- | --- | --- |
| The sitting's steps, its close, and its record | The owner session, through the sittings' driver, with the responsible human at the board | The addendum's sittings; each session on his word |
| The card's three writes and six read-backs | The owner session, through the card's tools | The addendum's B-4; the reader that the responsible human approved |
| The claim page's words for the board, and the limit's | The plan's, copied by the owner session | The addendum's B-11, used only if the responsible human accepts the result |
| The ledger's board rows and their notes, the README's and the guide's words, the root README's note, three planning pages' statements, the decision record's entry, and the evidence section | The owner session | The addendum's M11-B6 |
| Every sign-off, and every push to the public repository | The responsible human alone | Each his own act |

No AI system accepted a result, decided a stop, re-set a limit, added
a `Signed-off-by`, or pushed.

## 16. After the release: M13, the board's device facts

This section covers M13 from its plan to the record's first two parts,
and the public roadmap written again. They were made in one session on
the workstation, on 2026-11-23, whose owner session ran on
`claude-opus-5.5`.

- **The plan.** The owner session wrote the M13 plan from the MVP
  plan's Plan revisions S3-C to S3-E, the board's inventory of
  2026-11-16, the project's notes on the board's firmware, and the
  vendor's published documents and sources at pinned commits. A
  sub-agent on `claude-opus-5.5`, which could only read, reviewed three
  of its candidates in turn; the owner session answered each finding in
  the next candidate. The responsible human signed off the fourth.
- **The roadmap.** The owner session wrote the public roadmap again,
  and checked every short commit ID in it by script against the
  repositories; one wrong ID was found and corrected before the
  sign-off.
- **The reading (M13-1).** A sub-agent on `claude-opus-5.5` read the
  vendor's documents and sources, the published images, the RISC-V
  specifications, and the private records of the board's inventory of
  2026-11-16, and drafted the record. The owner session read every
  line, checked twelve rows' citations against their sources, and
  changed one phrase.
- **The read tool (M13-2).** A sub-agent on `claude-opus-5.5` designed
  the tool, its fixed list, and its self-test, and then wrote them in
  parts. The owner session reviewed the design and every line of each
  part, and asked for changes: no superuser command that rule 5 does
  not name, rule 5's words refused in any command, five small fixes,
  and four reads that the reading had shown to be needed. When the tool
  passed its soft limit, the sub-agent stopped, and the responsible
  human re-set the limit. The owner session wrote the README's rows
  from the sub-agent's draft, and made the README's paragraph on what
  writes outside `build/` agree with the wrapper's.
- **The read session.** On the responsible human's word that the board was free, the owner session ran the tool once, by a script of its own, from a clean clone of the tool's commit after one whole `./mvp/mvp check` had passed there. The session read the board's own Linux over SSH for sixteen seconds; it made no reset, typed nothing at the console, and sent nothing to the reset dongle. Its outputs stay in a private store on the workstation.
- **The session's facts.** The sub-agent that drafted the record read the session's private outputs and added their facts to it, keeping out every identifier. The owner session read every line, checked six of the facts against the private outputs, and changed one row so that it names the tool by its SHA-256.

| Work | Made by | Under |
| --- | --- | --- |
| The M13 plan | The owner session, with three review passes by a sub-agent | The responsible human's direction of 2026-11-23 |
| The public roadmap | The owner session | His direction of 2026-11-23 |
| The record's first draft | A sub-agent, reviewed by the owner session | M13-1 |
| The read tool, its list, and its self-test | A sub-agent, reviewed by the owner session | M13-2; the soft limit as he re-set it |
| The README's rows and paragraph | The owner session | M13-2 |
| The read session | The owner session, through the read tool | His word that the board was free |
| The session's facts in the record | A sub-agent, reviewed by the owner session | M13-2 |
| Every sign-off, and every push to the public repository | The responsible human alone | Each his own act |

No AI system accepted a result, re-set a limit, added a
`Signed-off-by`, or pushed.

## 17. After the release: M13-3 and M13-4, the review point and the probes

This section covers M13's review point, and its probes up to the board
session. They were made in the same session on the workstation, on
2026-11-23 and 2026-11-24, whose owner session ran on `claude-opus-5.5`.

- **The review point (M13-3).** A sub-agent on `claude-opus-5.5`, which
  could only read, gathered facts for it from the project's tree and the
  pinned inputs. The owner session wrote the page, and made the private
  checks behind its sentences on what stays held. A sub-agent on
  `claude-opus-5.5`, which could only read, reviewed two of its
  candidates in turn (25 findings; then one major and five minor); the
  owner session answered each finding in the next candidate. The
  responsible human signed off the third, and replied `probes: go`.
- **The probes (M13-4).** Two sub-agents on `claude-opus-5.5`, each in a
  clone of its own: one wrote the probe images, their image and capture
  checks, their host test, and their QEMU runs; the other wrote the run
  tool, its records, its dry run, and the fake U-Boot's changes. Each
  designed first; the owner session reviewed each design and answered
  its questions, then read every line of each part and asked for
  changes. Twice the probes passed the plan's soft limit for them; each
  time the sub-agents stopped, and the responsible human re-set the limit
  (`probes: go`, 2,000 to 3,500 lines; then `probes: limit 6500`).
- **The third image.** Its table and expected list are held under the
  plan's rule 10. The images' sub-agent wrote them in a private
  directory, from the review point's section 2; the owner session read
  them there against that section, ran the held target there, and keeps
  them in the project's internal records. No public file holds them.
- **The landing.** The owner session put the two lanes' work on the
  working branch as commits of its own, wrote the MVP README's rows, and
  ran the whole checks from clean clones. The first whole check stopped
  in an earlier self-test, M11-B's frame tool's, one of whose mutations
  had rested on the order of `mvp/tools.mk`; the images' sub-agent wrote
  the fix, on the owner session's reading of the failure, and it lands
  first.

| Work | Made by | Under |
| --- | --- | --- |
| The review point | The owner session, with facts gathered by a sub-agent and two review passes by another | M13-3 |
| The probe images, their checks, their host test, and their QEMU runs | A sub-agent, reviewed by the owner session | M13-4; `probes: go`; the soft limit as he re-set it |
| The third image's table and list, held | The same sub-agent, read by the owner session | M13-4; the plan's rule 10 |
| The run tool, its records, its dry run, and the fake U-Boot's changes | A sub-agent, reviewed by the owner session | M13-4; the soft limit as he re-set it |
| The frame tool's self-test, made to edit the include directive itself | The images' sub-agent, reviewed by the owner session | M13-4's landing |
| The README's rows, and the landing | The owner session | M13-4 |
| Every sign-off, and every push to the public repository | The responsible human alone | Each his own act |

No AI system accepted a result, re-set a limit, added a
`Signed-off-by`, or pushed.

## 18. After the release: M13-4, the probe session and its facts

This section covers the probe session on the board and what followed
it, on 2026-11-24, in the same session on the workstation. Its owner
session ran on `claude-opus-5.5` until 21:31Z that day, and on
`claude-fable-5.2` from then: the responsible human switched it.

- **The first session, and the run tool's fix.** On the responsible
  human's word (`session: go`), with him present, the owner session ran
  the run tool's steps. The session stopped at its stage step, before
  any probe ran: the files that the stage copied to the board were
  readable by root alone, and the stage's own check could not read
  them. The owner session read the stop in the session's records and
  found the cause; the run tool's sub-agent, on `claude-opus-5.5`, wrote
  the fix, and found its second half; the owner session read every
  line, and ran its test with the fix and without it. The responsible
  human had the stopped session closed out and allowed a second
  (`close out, run again`), and signed the fix off.
- **The second session.** On his word, with him present, the owner
  session, on `claude-opus-5.5`, ran each step of the run tool, and
  every step passed. The tool wrote the session's public record; the
  owner session, on `claude-fable-5.2`, read every file of it and
  committed it as the tool wrote it.
- **The third image.** It ran last. The run tool printed its verdict
  alone, and the owner session read its capture after the session's
  closing steps, in the session's private records. Its results are held
  under the plan's rule 10, whatever they show; no public file holds
  them.
- **The record's facts.** The sub-agent that drafted M13's record, on
  `claude-opus-5.5`, drafted the probe session's rows from the public
  record alone. The owner session, on `claude-fable-5.2`, read every
  line, decoded the registers again, checked citations against the
  pinned inputs, and added two rows and one sentence.

| Work | Made by | Under |
| --- | --- | --- |
| The run tool's fix and its test | The run tool's sub-agent, reviewed by the owner session | M13-4; `close out, run again` |
| The two probe sessions' steps | The owner session, by the run tool, with the responsible human present | M13-4; `session: go`, each time |
| The session's public record | Written by the run tool; read by the owner session, and committed unchanged | M13-4 |
| The probe session's rows in M13's record | A sub-agent, reviewed by the owner session, which added two rows and one sentence | M13-4 |
| Every sign-off, and every push to the public repository | The responsible human alone | Each his own act |

No AI system accepted a result, re-set a limit, added a
`Signed-off-by`, or pushed.

## 19. After the release: M13-5, the result

This section covers M13-5, the M13 plan's last work package, on
2026-11-25, in the same session on the workstation as sections 17 and
18. Its owner session ran on `claude-fable-5.2`.

- **The record, read once more.** The sub-agent that drafted M13's
  record, on `claude-opus-5.5`, read the page from top to bottom as a
  finished page, from the public pages alone. It made each question's
  status final, said for each open part what would settle it where the
  page can say so, brought the lists of what is not established and of
  the disagreements into line with the rows, and corrected one row's
  wording. From the record's rows, and for one open question from the
  MVP plan's S3-E.1, it drafted the updates of the hardware roadmap and
  of the glossary. The owner session read every line, read each cited
  row against the sentence that cites it, and changed two sentences of
  the record, six lines of the hardware roadmap, and two rows of the
  glossary.
- **The result page.** The owner session wrote
  `planning/mvp-m13-result.md`, with its account of what MVP 2.0's
  steps (2) and (3) can rely on, from the record's rows; and the
  roadmap page's position, the planning index, the site's navigation,
  and the two links to the page.
- **The check.** The same sub-agent then read the result page and the
  owner session's changes, and changed nothing. It checked each commit
  ID, time, and count against the history and the probe session's
  public record; each sentence of the account, and each cell of its
  table, against the row that it cites; and, from the public pages
  alone, whether any added line lets a reader infer what the two held
  probes showed. It reported one sentence that said more than the
  record's rows show, which the record had carried since its first
  draft and the account repeated; eleven statements that were inexact
  or overstated; and smaller points, among them five facts that the
  account left out. The owner session reworded each sentence that the
  report asked to change, and added the five facts. The sub-agent then
  read those changes, this section, and the commit messages, and again
  changed nothing; it asked for a scope on one of the added facts and
  for three wordings in the messages, which the owner session made.
- **The held results.** Nothing of them is in these pages. The
  sub-agent did not have them.

| Work | Made by | Under |
| --- | --- | --- |
| The record's last reading, and the updates of the hardware roadmap and the glossary | A sub-agent, reviewed by the owner session, which changed two sentences, six lines, and two rows | M13-5 |
| The result page with its account, the roadmap page's position, and the planning index | The owner session; checked by the sub-agent, which changed nothing | M13-5 |
| Every sign-off, and every push to the public repository | The responsible human alone | Each his own act |

No AI system accepted a result, re-set a limit, added a
`Signed-off-by`, or pushed.

## 20. After the release: M14, the device and DMA object model

This section covers M14, from its plan to its result, on 2026-11-25 and
2026-11-26, in the same session on the workstation as sections 17 to
19. Its owner session ran on `claude-fable-5.2`, and every sub-agent on
`claude-opus-5.5`. Each sub-agent worked under a brief that let it
read, and write only its own notes or its own review, in scratch that
no repository tracks. In the reading, a brief also let a sub-agent
fetch the public specifications and sources that it named, read-only.
None ran a build, an emulator, or a test, and none had the board.

- **The plan.** The owner session wrote the M14 plan from the MVP
  plan's Plan revisions S3-C and S3-D, M13's result, the security
  model, and the implementation plan. A sub-agent that had seen none of
  that work reviewed the first candidate as a whole, and each of the
  next three in what had changed. Its first review had six major
  findings and seventeen minor ones, its second nine minor ones, and
  its third five small points; the owner session took each in the next
  candidate. Its fourth found those five closed, and nothing new. The
  responsible human signed off the fourth candidate.
- **The reading (M14-1).** Six sub-agents each read one kind of input,
  at its pin, and wrote notes: the RISC-V IOMMU and IOPMP
  specifications; the AIA, the cache-block chapter, and the two
  chapters of the supervisor-domain specification on devices and
  interrupts; seL4 and capDL, with the synthesis's precedent lessons;
  QEMU's `virt` and its device models, from the source; upstream
  Linux's code for PCI devices and for the RISC-V IOMMU; and M13's
  public record. The notes stay in scratch: the model cites the
  sources, never the notes.
- **The model (M14-2).** The owner session wrote Revision 5 of the
  security model from the sources and the notes, in six candidates.
  The six sub-agents checked each statement of fact in the first three
  candidates against its source; for the fourth and the fifth, those
  whose inputs the changes touched did. A further sub-agent, which had
  seen none of that work, reviewed the first candidate as a whole, and
  each of the other five in what had changed. The first candidate drew
  107 findings from the six and 40 from the review, two of which were
  blockers: the draft said two things about the next boot, and three
  of its analyses passed configurations that broke the invariants that
  they were said to check. The owner session answered each finding,
  and took all but two: one that the sub-agent that raised it calls
  safe as it stands, and a bar that the review had proposed and then
  withdrew. The last review found nothing wrong. In review the model
  grew from 847 lines to 1,061, past its soft limit, which the
  responsible human re-set with his sign-off.
- **The result (M14-3).** The sub-agents that had read M13's record and
  QEMU's source each drafted the tables of the model read against its
  subject. The owner session condensed the tables into the page,
  reading most of the record's cited rows and a part of the cited
  source for itself, and wrote the rest of the page, the glossary's and
  the hardware roadmap's lines, the roadmap page's position, the
  planning index, and this section. Each of the two then checked its
  part of the page against its sources, and the sub-agent that had
  reviewed the model reviewed the page and those lines as a whole.
  - *The first draft.* The check against the record reported 33
    findings and the check against QEMU's source 18, one in each of
    them a statement that was wrong: the page had a PHY that serves two
    devices in turn join them, where the model says that it joins none;
    and it had QEMU's PCI bridges issue no request of their own, where
    they send messages of their own. The second check also found a fact
    that Revision 5 does not have, which the page records. The review
    reported 18 findings, one of them a blocker: a new line of the
    hardware roadmap took for granted that something on the K3 can
    confine a bus master. The owner session took every finding but one
    part of one, which it answered otherwise.
  - *The second draft.* The three read it again. The check against the
    record reported eleven more findings and the check against QEMU's
    source eight, none of them a statement that was wrong; the second
    corrected its own count of the device models that have the new
    fact. The review reported seventeen, two of them major: this
    section had said that each of the model's six candidates was
    reviewed as a whole; and the page had named one of the two
    sentences of Revision 5 that miss the new fact. The owner session
    took them all.
  - *The third draft.* The three read its changes alone. The review
    found nothing wrong. The check against the record confirmed its
    part but for two lists that each left out a class of evidence. The
    check against QEMU's source confirmed its part but for one more
    device model that has the new fact, and two points of wording. The
    owner session took those five points in the words that the checks
    gave, and no sub-agent read the page again after that.
- **The held results.** Nothing of them is in these pages. No
  sub-agent had them: the one that read M13's record read its public
  pages alone.

| Work | Made by | Under |
| --- | --- | --- |
| The M14 plan | The owner session, with four review passes by a sub-agent | The responsible human's direction of 2026-11-25 |
| The reading's notes | Six sub-agents | M14-1 |
| Security model v1 Revision 5 | The owner session; its facts checked by the six sub-agents, and its six candidates reviewed by a further one, the first as a whole and the others in what had changed | M14-2; the soft limit as he re-set it |
| The result's tables | Two sub-agents' drafts, checked and condensed by the owner session | M14-3 |
| The result page, the glossary's and the hardware roadmap's lines, the roadmap page's position, and the planning index | The owner session; each part checked by the sub-agent that drafted its tables, and the whole reviewed by the one that reviewed the model | M14-3 |
| Every sign-off, and every push to the public repository | The responsible human alone | Each his own act |

No AI system accepted a result, re-set a limit, added a
`Signed-off-by`, or pushed.

## 21. After the release: debt sweep 6, the MVP README's open items

This section covers debt sweep 6, on 2026-11-27, at the responsible
human's direction: the MVP README's open items 133, 137, 141, and 143 to
150. Its owner session ran on `claude-opus-5.5` on the workstation, and so
did the one sub-agent that did its work, in a clone of its own with push
disabled. That sub-agent had no board, and sent nothing to another
project.

- **The design and the fixes.** The sub-agent proposed which items to
  fix and how, and the owner session decided each. Then the sub-agent
  wrote each fix with tests that fail without it, in three parts, and the
  owner session read every line of each part before the next began. It
  read the six published files that item 148 names, each checked first
  by its size and SHA-256.
- **The checks.** On the owner session's word for each heavy step, the
  sub-agent ran:
  - two whole checks, before the sweep and with it;
  - the comparison of their bundles;
  - the CHERI check;
  - six hundred runs of the `shim-rule` variant under QEMU;
  - one real fetch of the verifier's codec package.

  The first real fetch found a defect in item 133's change and failed
  closed. The sub-agent proposed the fix; the owner session folded it
  into that item's commit, and the fetch was made again.
- **The words.** The sub-agent drafted the README's items, the file
  table's rows, the guide's text, the ledger's notes, and the commit
  messages. The owner session read each, checked them against the code
  and the records, and changed some. It wrote this section.
- **The network.** The builds fetched public sources at their pins
  through the build's own fetchers: BusyBox, musl, OpenSBI's tag, and
  U-Boot's tag. The real fetch asked Fedora's repositories, its updates
  archive, and its codec repository.

| Work | Made by | Under |
| --- | --- | --- |
| The fixes of items 133, 137, 141, and 143 to 147, with their tests | A sub-agent; every line read by the owner session | The responsible human's direction of 2026-11-27 |
| The checks, the campaign, and the real fetch | The sub-agent | The owner session's word for each heavy step |
| The README's eleven items, the file table, the guide, the ledger's notes, and the messages | The sub-agent's drafts, read and changed by the owner session | Debt sweep 6 |
| This section | The owner session | Debt sweep 6 |
| Every sign-off, and every push to the public repository | The responsible human alone | Each his own act |

No AI system accepted a result, re-set a limit, added a
`Signed-off-by`, or pushed.

## 22. After the release: the guest's `/proc` on this line

This section covers the guest's `/proc` and seven BusyBox applets, which
came onto this line on 2026-11-27 at the responsible human's direction
(the README's item 130), with the CHERI guest in the same change and the
boot image's budget raised for it. Its owner session ran on
`claude-opus-5.5` on the workstation, and so did the one sub-agent that
did its work, in a clone of its own with push disabled. That sub-agent
had no board, and sent nothing to another project.

- **The design and the change.** The sub-agent mapped the change that
  was accepted on 2026-11-06 onto this line's files, and proposed how
  the CHERI guest takes it and how the boot image's budget is raised;
  the owner session decided each. Then the sub-agent wrote the change in
  parts, and the owner session read every line of each part before the
  next began. When the CHERI check refused the larger boot image at its
  link, the sub-agent found where else the budget was stated, and the
  owner session decided that each such statement be raised and checked
  against the header.
- **The checks.** On the owner session's word for each heavy step, the
  sub-agent ran:
  - whole checks at the change's commits;
  - the CHERI check: its first run met the `shim-rule` variant's known
    hang (item 137), and its second passed;
  - the U-Boot rehearsal, `kernel-repro`, the model check, and
    `evaluate`;
  - `verify`, once, at a scratch commit of the change with the proofs'
    records derived in place. Every suite gave the verdicts of the M11
    candidate's record (`mvp/results/20261118-verify-m11-candidate/`);
    its counts differ from that record only as M11-B's later runs' did,
    in three prover runs at their time limits, and its litmus record's
    digests are those derived for this change.
- **The words.** The sub-agent drafted the README's items, the file
  table's rows, the guide's sentences, the ledger's notes, and the
  commit messages, and built the range on debt sweep 6's. The owner
  session read each, checked them against the code and the records, and
  wrote this section.
- **The network.** The builds fetched public sources at their pins
  through the build's own fetchers: BusyBox, musl, OpenSBI's tag, and
  U-Boot's tag. `evaluate` and `verify` fetched nothing.

| Work | Made by | Under |
| --- | --- | --- |
| The change, with its tests | A sub-agent; every line read by the owner session | The responsible human's directions of 2026-11-27 |
| The checks, `verify` among them | The sub-agent | The owner session's word for each heavy step |
| The README's items, the file table, the guide, the ledger's notes, and the messages | The sub-agent's drafts, read by the owner session | The same directions |
| This section | The owner session | The same directions |
| Every sign-off, and every push to the public repository | The responsible human alone | Each his own act |

No AI system accepted a result, re-set a limit, added a
`Signed-off-by`, or pushed.

## 23. After the release: M15's plan and design, the first device path

This section covers M15's plan and its design, on 2026-11-26 and
2026-11-27, in two sessions on the workstation. The plan's owner session
was the one of section 20, on `claude-fable-5.2`; the design's ran on
`claude-opus-5.5`. Every sub-agent ran on `claude-opus-5.5`. Each worked
under a brief that let it read the public tree and the sources that it
named, and write only in scratch, outside the project's repositories.
None had the board.

- **The plan.** The owner session wrote the M15 plan from the MVP plan,
  Revision 5 of the security model, and M14's result, with two queries
  of the locked emulator's help, which started no machine. A sub-agent
  that had seen none of that work reviewed the first candidate as a
  whole, and each of the next three in what had changed: thirty findings
  in the first, one of them a blocker and eight major; eight in the
  second; three small points in the third; none in the fourth. The owner
  session took each in the next candidate. The responsible human signed
  off the fourth.
- **The characterization (M15-2).** A sub-agent read QEMU's source at
  its tag, with Linux's and the firmware's at their pins, and ran the
  locked emulator with its witness outside the machine, making twice
  each run that a fact rests on. The first such sub-agent stopped on a
  network error, after it had queried the emulator's help and written
  source notes, a bare-metal test payload, and two scratch tools; a
  second resumed from those files, checked every fact in them again
  against the source, and replaced the payload and one tool. It then
  built prototypes of the path in four checkpoints, on scratch copies of
  the monitor, the guest, and the scenario tools, with no change to the
  firmware. The owner session read each checkpoint's report, accepted
  it, and decided each question that it raised. The characterization's
  records and its prototypes are scratch, outside the project's
  repositories (the prototypes were local commits of a scratch clone,
  never pushed), and none of it is evidence for a claim: the build
  writes its code afresh, and its tests establish each fact again.
- **The reading of the model.** A further sub-agent read Revision 5
  against the plan, and wrote a checklist of its clauses, its negative
  cases, and its inventory, with the points where the path met them
  uneasily. The owner session decided each point; three of them led to
  the fourth checkpoint (the handoff's order, the interrupt file's page,
  and the legacy interrupt's route).
- **The design.** The owner session wrote the design's decisions, its
  rows, the build, what the sign-off decides, and its questions. Two
  sub-agents drafted sections from the records: one the facts and the
  table of Revision 5's negative cases, the other the review of the
  proofs' inputs. The owner session decided every row of both, and
  condensed them. The characterization's second sub-agent then checked
  the page's facts against its records, read-only, and a sub-agent that
  had seen none of that work reviewed the page: as a whole, and then in
  what changed after its findings.
- **QEMU's defects.** The characterization found 19 defects and
  oddities in the emulator's own code. Nothing was sent to QEMU or to
  anyone else.
- **The held results.** Nothing of them is in these pages, and no
  sub-agent had them (the plan's rule 16).

| Work | Made by | Under |
| --- | --- | --- |
| The M15 plan | The owner session, with four review passes by a sub-agent | The responsible human's direction of 2026-11-26 |
| The characterization and the prototypes | Two sub-agents in turn, in scratch; each checkpoint accepted by the owner session | M15-2 |
| The checklist of Revision 5 | A sub-agent | M15-2 |
| The design | The owner session; two sections drafted by sub-agents and decided by the owner session; its facts checked by the characterization's sub-agent, and the whole reviewed by a further one | M15-2 |
| Every sign-off, and every push to the public repository | The responsible human alone | Each his own act |

No AI system accepted a result, re-set a limit, added a
`Signed-off-by`, or pushed.

## 24. After the release: M15-3, the build's first range

This section covers the first range of M15-3, the build of the first
device path (M15-3a to M15-3e), on 2026-11-27 and 2026-11-28, in the
owner session that wrote M15's design (section 23), on
`claude-opus-5.5`, on the workstation.
Every sub-agent ran on `claude-opus-5.5`, each in a clone of its own
whose pushes were disabled, under a brief that let it read the public
tree and the sources that it named. None had the board.

- **The four packages' code.** Four sub-agents wrote it, one for each
  kind: the platform description and its check (M15-3a); the policy
  checker's `device` class and its analyses (M15-3b); io-service's
  records and the monitor's handoff, route, exits, and stop (M15-3c
  and M15-3d); and the guest's fragment and programs (M15-3e). Each
  wrote a design first, which the owner session answered, then parts.
  The owner session read every line of each part, accepted it or asked
  for changes, and only then let it run its heavy checks, one at a
  time. Where one package needed another's work before it landed, the
  owner session passed it over as a diff, which the landing drops.
- **A host's memory.** Once, on 2026-11-28, a scratch tool of a
  sub-agent ran out of the host's memory, and the session restarted;
  from then on every command of the work ran under a memory cap.
- **The re-proof points.** The owner session ran `./be model-check` at
  the ends of M15-3b, M15-3c, and M15-3d, and `./mvp/mvp verify` with
  every suite at M15-3d's end, and read their records.
- **The landing.** The owner session composed this range from the
  sub-agents' commits: it folded the steps that finished one another,
  ordered the commits so that each builds, wrote the claim ledger's
  notes and the commit messages, from the sub-agents' own where they
  had written them, and the open items and the evidence page. A
  further sub-agent drafted the README's and the guide's words, which
  the owner session read and edited.
- **The held results.** Nothing of them is in this range, and no
  sub-agent had them (the M15 plan's rule 16).

| Work | Made by | Under |
| --- | --- | --- |
| The platform description and its check | A sub-agent; every part read by the owner session | M15-3a |
| The policy checker's class and analyses | A sub-agent; every part read by the owner session | M15-3b |
| io-service's records and the monitor's path | A sub-agent; every part read by the owner session | M15-3c and M15-3d |
| The guest's fragment and programs | A sub-agent; every part read by the owner session | M15-3e |
| The range's composition, the ledger's notes, the messages, the open items, the evidence page, and this section | The owner session | M15-3 |
| The README's and the guide's words | A sub-agent's draft, read and edited by the owner session | M15-3 |
| Three soft limits re-set | The responsible human | His word of 2026-11-28 |
| Every sign-off, and every push to the public repository | The responsible human alone | Each his own act |

No AI system accepted a result, re-set a limit, added a
`Signed-off-by`, or pushed.

## 25. After the release: M15-3f, the build's second range

This section covers the second range of M15-3, the negative cases of
the first device path (M15-3f), from 2026-11-28 to 2026-12-01, on the
workstation. Two owner sessions made it in turn: the session of section
24, on `claude-opus-5.5`, on 2026-11-28; and, after the workstation was
restarted on 2026-11-29, which ended that session and its sub-agents,
a new session on `claude-fable-5.2`, from 2026-11-30, which took the
work up from the first's files and from the commits in its sub-agents'
clones. Every sub-agent of both sessions ran on `claude-opus-5.5`, each
in a clone of its own whose pushes were disabled, under a brief that
named what it might read. None had the board.

- **The test code.** Three sub-agents wrote it in turn, each briefed
  from the files of the one before when that one's context was used
  up: a design first (the rows, the test switches, the oracle's reads,
  and the judge), which the owner session answered; then parts. The
  owner session read every line of each part, accepted it or asked for
  changes, and let its heavy checks run one at a time. Of the
  65 working commits, 15 were made in the first
  session and 50 in the second. The guest's test actions were
  written by the first range's guest sub-agent, and the change that
  makes `alt` one process by the second of the three.
- **The review.** One further sub-agent, which had written none of the
  code, read the range's test code read-only and made six findings.
  The owner session answered each, and the third of the three
  sub-agents made the changes, which the owner session read.
- **The landing.** The owner session composed the range from the
  working commits: it squashed them into 18, moved three corrections
  back into the commits that they correct, and left out the working
  commits that only refreshed the claim ledger's pins. A further
  sub-agent drafted the commit messages, the ledger's sentences, and
  the README's and the guide's words; it found one commit of the first
  composition that did not pass `check`, which was then composed
  again, and the stale words that the range's 18th commit corrects.
  The owner session read each drafted statement against the code and
  edited it, wrote the last three code commits' messages, the open
  items, the evidence section, and this section, and ran the whole
  check of each commit and the gates at the last.
- **The held results.** Nothing of them is in this range, and no
  sub-agent had them (the M15 plan's rule 16).

| Work | Made by | Under |
| --- | --- | --- |
| The negative cases' design, test code, rows, judge, and harness | Three sub-agents in turn; every part read by the owner session | M15-3f |
| The guest's test actions | Two sub-agents; read by the owner session | M15-3f |
| The review of the test code | A further sub-agent, read-only | M15-3f |
| The changes for its six findings | The third of the three sub-agents; read by the owner session | M15-3f |
| The range's composition, the open items, the evidence section, and this section | The owner session | M15-3f |
| The commit messages and the ledger's notes | A sub-agent's drafts, read against the code and edited by the owner session; three messages and three notes the owner session's own | M15-3f |
| The README's and the guide's words | A sub-agent's draft, read and edited by the owner session | M15-3f |
| Two soft limits re-set | The responsible human | His words of 2026-11-30 and 2026-12-01 |
| Every sign-off, and every push to the public repository | The responsible human alone | Each his own act |

No AI system accepted a result, re-set a limit, added a
`Signed-off-by`, or pushed.

## 26. After the release: M17's plan and Model 0.3's page

This section covers the plan of M17, the generalized model (Model 0.3),
of 2026-12-01, and the model's page, of 2026-12-02, on the workstation.
Two owner sessions made them, both on `claude-fable-5.2`: the second
session of section 25, which wrote the plan beside M15-3f; and a new
session, from 2026-12-02, which made the page. Every sub-agent ran on
`claude-opus-5.5`, but for the page's reviewer, which ran on
`gemini-4-neon`. Each worked under a brief that named what it might
read, and wrote only in scratch, outside the project's repositories.
None had the board.

- **The plan.** A read-only sub-agent read the accepted model, the
  modules added beside it since, and what the accepted texts say of
  Model 0.3, and wrote notes. The owner session wrote the plan, and
  checked in the tree each citation that the plan rests on. A sub-agent that had seen none of that work
  reviewed the first candidate (35 findings, none a blocker and eight
  major) and then the second, in what had changed (twelve small
  points). The owner session took each in the next candidate. The
  responsible human signed off the third.
- **The characterization (M17-2).** A sub-agent tried the generalized
  model in scratch: Rocq modules beside the accepted ones, which it
  did not edit; generators of the four scenarios' instances and of the
  differential check's cases; and a harness around the validator that
  the monitor runs. The first such sub-agent stopped on a network
  error, with three of thirteen trial files compiled; a second
  continued from those files. The owner session accepted the trial's
  plan, read its records, and decided each question that it raised.
  The trial is scratch, outside the project's repositories, and is
  evidence for no claim: the build writes its modules and tools
  afresh, and its gate establishes each result again.
- **The page.** The trial's second sub-agent drafted the page's
  factual parts from its records (the facts, the validator's rules,
  the table of obligations, the instances and the two bridges, the
  differential check, the gate's lines, and what is left), with a list
  of each statement's source. The owner session wrote the decisions,
  the representation, the words of the ledger's rows, the limits, the
  requirements' table, the build, what the sign-off decides, and the
  questions; read every drafted part against the records and the tree,
  and edited it; and tried the gate's design in scratch itself (the
  gate's own copy of the port, the harness under the model's compiler
  flags, and the lines that the evidence gains).
- **The review.** One further sub-agent, on another model family,
  which had written none of the page, read it read-only against the
  plan, the accepted tree, and the trial's records, in one round:
  sixteen findings, three of them blockers and three major. The owner
  session checked each against the tree, the port, or the trial's
  files; took fifteen in the page, and gave its reason for the
  sixteenth; and checked its own answers. The page did not go back to
  the reviewer.
- **The two analyses.** The scaling and residual-risk analyses of
  2026-12-01 were made in the plan's session, in the same way, and no
  section of their own covers them: two read-only sub-agents read for
  them, the owner session wrote the pages, and a sub-agent that had
  seen none of that work reviewed both once (61 findings, one a
  blocker and twelve major). The owner session took every finding, and
  wrote both pages again whole.
- **The held results.** Nothing of them is in these pages, and no
  sub-agent had them.

| Work | Made by | Under |
| --- | --- | --- |
| The M17 plan | The owner session, with one reader's notes and two review passes by a sub-agent | The responsible human's word of 2026-12-01 |
| The characterization | Two sub-agents in turn, in scratch; its plan and its report accepted by the owner session | M17-2 |
| The page's factual parts | A sub-agent's drafts, read against the records and the tree and edited by the owner session | M17-2 |
| The page's decisions, its other parts, the gate's trial, and this section | The owner session | M17-2 |
| The review of the page | A further sub-agent, read-only, in one round | M17-2 |
| The two analyses | The owner session, with two readers' notes and one review by a sub-agent | The responsible human's word of 2026-12-01 |
| Every sign-off, and every push to the public repository | The responsible human alone | Each his own act |

No AI system accepted a result, re-set a limit, added a
`Signed-off-by`, or pushed.

## 27. After the release: M15-3g and M15-4, the re-proof, the words, and the gates

This section covers the end of M15, the first device path under
emulation: M15-3g, the re-proof (2026-12-01 and 2026-12-02), and M15-4,
the claim's words, the gates, and the result (from 2026-12-02), on the
workstation. Two owner sessions made it, both on `claude-fable-5.2`:
one ran the re-proof, and the next did the rest. Every sub-agent that
wrote code or drafted words ran on `claude-opus-5.5`, each in a clone of
its own whose pushes were disabled, under a brief that named what it
might read. None had the board, and nothing ran on one. This section is
written in two parts: what stands at the candidate, below; and the
gates, the result page, and its review, which are added with the
result.

- **The re-proof (M15-3g).** The owner session derived the proofs'
  records in a scratch clone at the signed tip of M15-3's second range
  (`11c681b2`), ran `./mvp/mvp verify` there, and compared its records
  with the earlier ones. No sub-agent took part.
- **A security review.** At the responsible human's request, one
  sub-agent on an `unlisted` model read the device path's code
  read-only, and wrote a report with eight findings. It changed
  nothing. The owner session checked each finding against the code and
  the signed design, and answered it. One finding was on the claim's
  words; the responsible human then decided that one statement of the
  clause is narrowed, and that the limit gains sentences on six
  subjects. The sentences' words are the owner session's. Seven of the
  eight are on those subjects, one of them wider than its subject
  since the review below; the eighth is on a subject that he did not
  name. The sign-off of M15's result decides them.
- **The tools.** One sub-agent wrote M15-4's tools: a design first,
  which the owner session answered; then parts (the claim ledger's
  further sets; the judge's strict reader and its list of the design's
  cases; the rule for the buffer test's control; the record of
  `io-service`'s own image check in the bundle; the counter of the
  clause's five counts, its record, and the ledger's check of the
  claim page's numbers against it). The owner session read every line
  of each part, ran checks of its own, among them seeded defects, and
  accepted the part or asked for changes. The sub-agent found that the
  judge's removal test had shown nothing since M15-3's second range;
  the owner session confirmed it and placed the commit at which it
  began.
- **The words.** A second sub-agent drafted the claim's page, the
  ledger's set with its notes, the guide's section, the README's rows
  and open items, and the glossary's and the roadmaps' lines, and
  listed the place in the tree behind each statement. The owner session
  wrote the limit's added sentences and four of the README's open
  items, read each drafted statement against the code, and had each
  one that it found inexact changed.
- **The review.** One sub-agent on `gemini-4-neon` read the tools'
  commits and the words' drafts, read-only, before the candidate was
  cut, and reported fifteen findings. The owner session checked each
  against the tree and took all fifteen. The fixes are the tools'
  sub-agent's code and the words' sub-agent's drafts, each read by the
  owner session; the work did not go back to the reviewer. At the owner
  session's word, the words' sub-agent then read each counted unit of
  the clause against the test declaration, for a rule that reads its
  target and a control that lands the same access, and reported three
  findings. The owner session checked each against the declaration, the
  judge, and the emulator's source, set two units apart, and kept one.
- **The landing and the candidate.** The owner session composed the
  range from the working commits, wrote each commit's message and the
  ledger's notes, ran each code commit's whole check, and derived the
  proofs' records at that same signed commit, `11c681b2`. Before the
  candidate it rehearsed the gates and their record twice on scratch
  commits.
- **The held results.** Nothing of them is in this range, and no
  sub-agent had them (the M15 plan's rule 16).

| Work | Made by | Under |
| --- | --- | --- |
| The re-proof's run and its comparison | The owner session | M15-3g |
| The security review of the device path's code | A sub-agent on an `unlisted` model, read-only; each finding answered by the owner session | His request of 2026-12-02 |
| M15-4's tools and their self-tests | One sub-agent; every part read by the owner session | M15-4 |
| The claim's page, the ledger's set, the guide's section, the README's rows and items, the smaller pages | A sub-agent's drafts, read against the code by the owner session; the limit's added sentences and four of the README's items the owner session's | M15-4 |
| The review of the tools and the words | A sub-agent on `gemini-4-neon`, read-only; each finding answered by the owner session | The one review round, before the candidate |
| The fixes that the review asked for | The tools' and the words' sub-agents; every line read by the owner session | M15-4 |
| The reading of each counted unit against the declaration | The words' sub-agent; each finding decided by the owner session | The owner session's word, after the review |
| The range's composition, the commit messages, the ledger's notes, the candidate, and this section | The owner session | M15-4 |
| One statement of the claim narrowed, and six subjects for the limit's added sentences | The responsible human | His words of 2026-12-02 |
| The words of the limit's eight added sentences, one of them wider than its subject and one on a subject that he did not name | The owner session, for the responsible human's decision at the result's sign-off | M15-4 |
| The reviewers' model | The responsible human | His words of 2026-12-02 |
| The harness's soft limit, re-set from 10,000 to 11,000 lines | The responsible human | His words of 2026-12-03 |
| Every sign-off, and every push to the public repository | The responsible human alone | Each his own act |

No AI system accepted a result, re-set a limit, changed the claim's
words, added a `Signed-off-by`, or pushed.


**Added with the result.** The second part: the gates, the result
page, and its review.

- **The gates and their records.** The owner session ran the nine
  gates and the board's own gate at the candidate, each from a clean
  clone, made the three records with the record tool, read the
  verifier's record against the two earlier ones, and derived the
  clause's counts again from the committed record. No sub-agent took
  part.
- **The candidate named.** A scratch tool of the owner session's read
  the gates' record, named the candidate's tree in the ledger's set,
  wrote each count and each note's numbers from the record, and wrote
  the claim page's section on the candidate; the owner session read
  each note against the record.
- **The result page and the evidence record's last two sections.** A
  third sub-agent on `claude-opus-5.5` drafted them, in three turns,
  from the lanes' reports, the commits' messages, and the checks' kept
  logs, and listed the place behind each statement. The owner session
  read each draft against its sources, wrote the final texts from them,
  and filled each fact of the gates from the gates' own logs.
- **The result's review.** One sub-agent on `gemini-4-neon` read the
  candidate's commits and the drafts of the result page and of the
  evidence record's last two sections, read-only, before the gates
  ran, as the M15 plan's rule 13 asks: nineteen findings, each
  answered by the owner session, and none sent back. Four were on the
  candidate's own commits: the owner session corrected the words of
  the claim's page, of two notes of the ledger, of the guide, of the
  README, and of the first part of this section, and one commit's
  message, and cut the candidate again before any gate ran.

| Work | Made by | Under |
| --- | --- | --- |
| The gates' runs, their records, and the counts derived again | The owner session | M15-4 |
| The ledger's set in its result state, and the claim page's section on the candidate | A scratch tool of the owner session's, from the gates' record; each note read by the owner session | M15-4 |
| The result page and the evidence record's last two sections | A sub-agent's drafts, read against their sources by the owner session, which wrote the final texts | M15-4 |
| The review of the candidate's commits, of the result page, and of those sections | A sub-agent on `gemini-4-neon`, read-only; each finding answered by the owner session | The M15 plan's rule 13 |
| The corrections to the candidate's words after that review | The owner session | M15-4 |
| The second part of this section | The owner session | M15-4 |

## 28. After the release: M16's plan, Revision 6, and M16's design

This section covers the plan of M16, the mapping and invalidation
protocol, of 2026-12-01, and the work that followed it from
2026-12-02, on the workstation: a characterization under emulation,
Revision 6 of the security model, and M16's design. Two owner sessions
made them, both on `claude-fable-5.2`: the second session of section
25, which wrote the plan beside M15-3f; and a new session, from
2026-12-02, which made the rest. That session also made Model 0.3's
page (section 26) and the end of M15 (section 27). Every sub-agent ran
on `claude-opus-5.5`, but for the reviewer of the revision and the
design, which ran on `gemini-4-neon`. Each worked under a brief that
named what it might read, and wrote only in scratch, outside the
project's repositories. None had the board.

- **The plan.** Three read-only sub-agents read for it: the accepted
  texts and the code on mappings and invalidation; the privileged
  architecture, the SBI and IOMMU specifications, and the emulator's
  source; and two other systems' ways of invalidating. The owner
  session wrote the plan, and checked in the tree and in the fetched
  sources each citation that it rests on. A sub-agent that had seen
  none of that work reviewed the first candidate once (36 findings,
  none a blocker and six major); the owner session took each, and
  wrote the plan again whole. The responsible human signed it off.
- **The characterization (M16-2).** Sub-agents, one at a time, read
  the plan's facts again in the tree and in the pinned sources,
  measured what the pinned emulator shows of a fence, and built a
  prototype of the protocol in a scratch clone, with its controls,
  each run made twice. Three of them ended on a network error, and the
  next went on from the files that the one before had left. The owner
  session accepted the plan of runs, read the records and the
  prototype's changes, and decided each question that they raised.
  Where a decision departs from the prototype, the design says so (its
  4.4, 4.5, and 6.2). The characterization is scratch, and is evidence
  for no claim.
- **Revision 6.** The owner session wrote it, from the plan and from
  the characterization's facts.
- **The design.** The characterization's sub-agent drafted parts of it
  from its records (the facts, what the emulator shows, the candidates,
  the prototype's changes by file), with a list of each statement's
  source. A second sub-agent drafted the device side's order from the
  IOMMU specification, with each quotation's place. A third tried the
  protocol's model and its proofs in scratch. The owner session wrote
  the decisions, the scenario, the protocol's words and steps, the
  tests, the claim's words, the build, and what the sign-off decides;
  read every drafted part against the records and the sources; and
  edited it.
- **The review.** One further sub-agent, on another model family,
  which had written none of these texts, read the revision, the
  design, and this section, read-only, against the plan, the accepted
  tree, the pinned sources, and the characterization's records, in one
  round: 26 findings, five of them blockers and eight major. The owner
  session checked each against the sources, and took every one, one of
  them in part, with its reason. For an order that a finding named and
  no premise had, the characterization's sub-agent wrote one more
  litmus test with its controls, and ran them. The owner session
  checked its own answers. The texts did not go back to the reviewer.
- **The held results.** Nothing of them is in these pages, and no
  sub-agent had them.

| Work | Made by | Under |
| --- | --- | --- |
| The M16 plan | The owner session, with three readers' notes and one review by a sub-agent | The responsible human's word of 2026-12-01 |
| The characterization and its prototype | Sub-agents, one at a time, in scratch; the plan of runs and the records accepted by the owner session | M16-2 |
| Revision 6 of the security model | The owner session | M16-2 |
| The design's drafted parts | Three sub-agents' drafts, read against the records and the sources and edited by the owner session | M16-2 |
| The design's decisions and its other parts, and this section | The owner session | M16-2 |
| The review of the revision and the design | A further sub-agent, read-only, in one round | M16-2 |
| Every sign-off, and every push to the public repository | The responsible human alone | Each his own act |

No AI system accepted a result, re-set a limit, added a
`Signed-off-by`, or pushed.

## 29. After the release: M17-3 and M17-4, Model 0.3's build and its result

This section covers the build of Model 0.3, the generalized model
(M17-3, 2026-12-03 and 2026-12-04), and its words and gates (M17-4,
from 2026-12-04), on the workstation. One owner session made them, on
`claude-fable-5.2`: the session from 2026-12-02 that sections 26 to 28
name. Every sub-agent that wrote a module, a tool, a test, or a draft
ran on `claude-opus-5.5`, in a clone of its own whose pushes were
disabled, under a brief that named what it might read; the two
reviewers ran on `gemini-4-neon`, read-only. None had the board, and
nothing ran on one.

- **The build (M17-3).** Six coding sub-agents, one after another, one
  for each package of the page's section 6.1, wrote the modules, the
  generators, and the tests in the repository, under the page. Most
  of the modules, the generators, and the differential check's tools
  began as the characterization's counterpart files (section 26),
  which the plan's rule 6 and the page's section 6.1 allow: each
  sub-agent kept what agreed with the page, and changed or wrote anew
  what the page, its brief, or a review asked. Five of the six
  packages' reports list what was taken and what was written anew. The
  last package's report calls its three files new: the bundle and the
  gate's script have no counterpart in the characterization, and the
  reports' module shares no line with its counterpart, by the owner
  session's comparison. Section 26 says that the build writes its
  modules and tools afresh; that is so of the files in the repository,
  and not of all their text. The gate establishes each result again,
  and nothing of the characterization is evidence.
  The owner session wrote each brief; read every line of each part,
  taken text as the rest; made its own runs of each package's checks,
  and its own changes of the tools, and of the inputs that the tools
  and the modules read, to see that the checks fail, and the model
  refuses, when they should; and wrote the commit messages. Two
  sub-agents stopped, as their briefs required: one where the page's
  exit for its package could not hold at that package alone, which the
  owner session decided as a reading and told with the range; and one
  at the margin that the owner session keeps below a soft limit, which
  the owner session released for that one commit. The last package
  would pass two soft limits; the owner session put them to the
  responsible human, who re-set both.
- **The build's review.** One further sub-agent, on another model
  family, which had written none of it, read all twenty new files,
  read-only, against the page and the accepted tree, in one round:
  nine findings, two of them blockers and two major. Both blockers
  were ways in which the gate could pass when it should not, and
  neither was in a proof. The owner session checked each against the
  tree and took all nine. Two coding sub-agents made the fixes, one of
  them the last package's writer; the owner session read each line,
  joined the two, ran `./be model-check` and the gate's self-test on
  the result, and checked its own answers. The build did not go back
  to the reviewer.
- **The landing.** The owner session put the work on the public line's
  working branch as seventeen commits in the page's order, the
  statements' check that the review's fixes brought as a commit of its
  own and each other fix folded into the commit that it corrects, and
  checked each commit from a clean clone. The responsible human signed
  them off.
- **The words (M17-4).** A sub-agent applied the page's five changes
  to the claim ledger in a scratch clone, word for word, and drafted
  the evidence record and the lines that the smaller pages gain, with
  a list of each statement's source. The owner session read each
  against the page, the modules, and the gate's outputs, and wrote the
  final texts, the result's commit messages, and this section.
- **The gates.** The owner session ran them at one exact commit from
  clean clones: the tool lock, `./be model-check`, the model's
  evaluator, and one whole `./mvp/mvp check`. No sub-agent took part.
- **The result's review.** One further sub-agent, on `gemini-4-neon`,
  another model family than the words' writers', read the result's texts
  in one round, read-only, before the build's sign-off: a trial of the
  result's two commits over the build's last commit, with each fact that
  did not yet exist left open (the build's signed commit, the gates, the
  time), against the page, the build's files, and a copy of the gate's
  outputs. It reported eleven findings, none a blocker: three major (a
  count of citations given to the validator's rules alone; the gate
  placed last in `./be model-check`; one module missing from a ledger
  row's evidence), five minor, and three nits. The owner session checked
  each against the tree and took all eleven; the sub-agent that drafted
  the words applied those in its lines, and the owner session those in
  this section. The texts did not go back to the reviewer.
- **The held results.** Nothing of them is in these files, and no
  sub-agent had them.

| Work | Made by | Under |
| --- | --- | --- |
| Model 0.3's modules, generators, and tests | Six sub-agents in turn, each part read line by line and checked by the owner session | M17-3 |
| The review of the build | A further sub-agent, read-only, in one round | M17-3 |
| The fixes that the review asked for | Two sub-agents, read and joined by the owner session | M17-3 |
| The commit messages, the landing, and each commit's checks | The owner session | M17-3 |
| The ledger's changes as applied, and the drafts of the evidence record and the smaller pages' lines | A sub-agent, read against the page and the gate's outputs by the owner session | M17-4 |
| The final texts, the gates, and this section | The owner session | M17-4 |
| The review of the result | A further sub-agent, read-only, in one round | M17-4 |
| Every sign-off, every re-set limit, and every push to the public repository | The responsible human alone | Each his own act |

No AI system accepted a result, re-set a limit, added a
`Signed-off-by`, or pushed.

## 30. After the release: M16-3, the build's first range

This section covers the first range of M16's build (M16-3, from
2026-12-04), on the workstation: the scenario `remap` and its tools,
the guest's role program, the monitor's part of the protocol with the
checkers' rules, the first part of the tests (the switches, the judge,
and the rows' declaration), and the protocol's model with the litmus
tool's change. One owner session made it, on `claude-fable-5.2`: the
session from 2026-12-02 that sections 26 to 29 name. Every sub-agent
that wrote code, a test, a tool, a proof, or a draft ran on
`claude-opus-5.5`, in a clone of its own whose pushes were disabled,
under a brief that named what it might read; the two reviewers ran on
`gemini-4-neon`, read-only. None had the board, and nothing ran on
one.

- **The build.** Four lanes of coding sub-agents worked beside each
  other, each design first and then in parts: the scenario and its
  tools (M16-3a); the guest (M16-3b); the monitor, its checkers, and
  the tests' first part (M16-3c and M16-3d), by three sub-agents in
  turn, each of the later two starting from the files that the one
  before had left; and the model and the litmus tool (M16-3e). The
  lanes' interfaces (the header's names, the expectation's protocol,
  the guests' lines, the words that the oracle reads) were fixed by
  the owner session in one page, which each lane was held to. The
  build was written afresh from the design: the characterization's
  records, its prototype, and the trial of the model (section 28)
  were closed to every lane. The owner session wrote each brief; read
  every line of each part; made its own runs of each part's checks;
  made its own changes of the tools and of the inputs that they read,
  to see that each check fails when it should; and decided each
  question that a lane raised. The counted lines of the generators
  and of the test tools came to their soft limits, and the monitor's
  were projected to; each sub-agent stopped before its limit, as its
  brief required, and the owner session put each limit to the
  responsible human, who re-set them.
- **The range's review.** One further sub-agent, on another model
  family, which had written none of it, read the range read-only against
  the design and the accepted tree, in one round: twelve findings, two
  of them blockers and three major. Both blockers were ways in which the
  judge of a `remap` run could pass a run that it should fail; neither
  was in the monitor or in a proof. The owner session checked each
  finding against the code, the first three by runs of the judge on real
  records, and took all but three items, each with its reason; one
  finding's pieces, which belong to the tests' later package, are
  recorded for that range. Three lanes' sub-agents made the fixes; the
  owner session read each line, made its own edits and probes of the
  fixed judge, and from them asked for two fixes more (an unmet guest's
  first result where no step done gives it; every row held to its
  declared end). The range did not go back to the reviewer.
- **The judge's review.** The first range takes six commits of the
  judge and the rows' declaration from the tests' package, which the
  first round had not read, so that the round's fixes are made once,
  on the judge as it is to stay. Those commits and the fixes then had
  one round of their own, by a further sub-agent on the same other
  model family: eighteen findings, five of them blockers and seven
  major. Four blockers were again ways in which the judge could pass a
  run that it should fail, and the fifth a test row that could not
  pass as declared; none was in the monitor, the model, or a run of
  this range, whose own three rows a second checker holds too. The
  owner session checked each finding against the code, the four
  blockers in the judge by inputs made from the records of a real
  scratch run, and took seventeen; the last it answered with no
  change. The monitor's sub-agent made the fixes, one commit for each;
  the owner session read each line, ran those inputs again, tried the
  mended rows on records made from a real run, and made its own
  changes of each mended rule to see its test fail.
  Five test rows' declarations are corrected by reading alone, since
  this range runs no test row. This round did not go back to the
  reviewer either.
- **The landing.** The owner session put the work on the public line's
  working branch as 22 commits in the packages' order, each package's
  review fixes as a commit right after it, and checked each of them from
  a clean clone. One sub-agent drafted the commit messages, the
  sentences of the claim ledger's notes, and the README's and the
  guide's words, each with a list of the places that show it; a second,
  which had written none of them, checked each statement of the messages
  against the tree; a third listed each reader of a VS domain's
  mappings, for the evidence record; a fourth drafted that record from
  the tree and from the owner session's records of what it had run, with
  the source of each statement; and a fifth brought the README's and the
  guide's words to the judge's last fixes. The owner session read each
  against the code, corrected them, wrote the message of the reviews'
  fixes and this section, and completed the evidence record from the
  checks' own outputs. One comment of the guest's program, which the
  messages' check had found inexact, the owner session corrected itself:
  the sub-agent that wrote the program had ended.
- **The checks.** The owner session ran them: the verifier with every
  suite on the content of M16-3c's end; from clean clones, the model's
  check at each of the range's code commits, with a whole check at
  each but the three that change the model's files alone; and the
  gates at the words' commit. Whole checks of some commits also ran on
  a second host, as development checks before those; no record rests
  on them.
- **The held results.** Nothing of them is in this range, and no
  sub-agent had them.

| Work | Made by | Under |
| --- | --- | --- |
| The scenario, the generators' and the partition tools' changes | A coding sub-agent, in parts; read and checked by the owner session | M16-3a |
| The guest's role program | A coding sub-agent; read and checked by the owner session; one comment corrected by the owner session | M16-3b |
| The monitor's part, the checkers' rules, the runs, the switches, the judge, and the rows' declaration | Three coding sub-agents in turn; read and checked by the owner session | M16-3c, M16-3d |
| The protocol's model, its gate, and the litmus tool's change | A coding sub-agent; read and checked by the owner session | M16-3e |
| The two review rounds | Two further sub-agents, read-only, one round each | The project's rule of one review round |
| The reviews' fixes | The lanes' sub-agents; read and checked by the owner session | M16-3 |
| The commit messages, the ledger's notes, the README's and the guide's words | Drafted by a sub-agent, the messages checked by a second, the words brought to the last fixes by a third; read against the code and corrected by the owner session | M16-3 |
| The evidence record | Drafted by a sub-agent from the tree and the owner session's records, with another's list of readers; read, corrected, and completed by the owner session | M16-3 |
| This section | The owner session | M16-3 |
| Every sign-off, and every push to the public repository | The responsible human alone | Each his own act |

No AI system accepted a result, re-set a limit, added a
`Signed-off-by`, or pushed.

## 31. After the release: M16-3, the build's second range

This section covers the second range of M16's build (M16-3, from
2026-12-05), on the workstation: the rest of the tests of the design's
section 5 (M16-3d): the test images of its 39 rows and their image
check, the hostile-monitor images and their declarations, the rows'
runs in `check`, the harness's repeat of an unmet attempt, the counter
of the design's 4.18, and the evidence bundle's part of them. Two owner
sessions made it: the session that sections 26 to 30 name, on
`claude-fable-5.2`, until it ended on 2026-12-05; then another, on
`claude-opus-5.5`, from that day. Every sub-agent that wrote code, a
test, a tool, or a draft ran on `claude-opus-5.5`, in a clone of its
own whose pushes were disabled, under a brief that named what it might
read; the two reviewers, the range's and one that read a later mend,
each ran on an unlisted model, read-only. None had the board, and
nothing ran on one.

- **The build.** Two lanes of coding sub-agents worked beside each
  other, each design first and then in parts: the judge's commands and
  the build's rows for the test images, with the list of the design's
  cases; and the capture checker's and the image checker's rules for a
  test image, the hostile-monitor tables, the CHERI check's correction,
  and the bundle. In each lane a later sub-agent started from the files
  that the one before had left; the last of each lane worked in the
  second owner session. The owner session wrote each brief; read every
  line of each part; joined the two lanes and checked that each one's
  expectations were the other's; made its own runs of each part's checks
  and its own changes of the tools, to see that each check fails when it
  should; and decided each question that a lane raised. The test tools'
  counted lines came to their soft limit; the sub-agents stopped before
  it, and the owner session put the limit to the responsible human, who
  re-set it.
- **The first batch of runs.** The owner session ran the test rows under
  QEMU in steps, before the review's fixes and again after them. The
  runs of one control, `c-order`, showed what the design asks of it in
  some runs only, since the two VS domains held the changed page
  together for too short a time; a further coding sub-agent wrote the
  mend, a hold of that control's later steps under that control's switch
  alone, which the owner session read line by line and ran again.
- **The range's review.** One further sub-agent, on an unlisted model,
  which had written none of it, read the range read-only against the
  design and the tree, in one round: seven findings, which it marked six
  blockers and one major. None was in the monitor's protocol or in a
  proof: each was a way in which a checker, the counter, or the bundle
  could take a run or a record that it should refuse, or a rule with no
  failing case of its own. The owner session checked each finding
  against the code and took six, two of them as major; the seventh, a
  test row's declared end, it answered as a reading for the responsible
  human. The two lanes' sub-agents made the fixes; the owner session
  read each line, made its own changes of each mended rule to see its
  test fail, and joined them, with one change of its own: the bundle's
  self-test gives its made-up list of the design's cases each row's
  switches, as the third finding's fix requires. The range did not go
  back to the reviewer.
- **The landing.** The owner session put the work on the public line's
  working branch as twelve commits, each a step of the build, with the
  review's fixes as the last, and checked each of them from a clean
  clone; then the words and the evidence record, a commit each. A whole
  check on a second host, a development check, failed in one control's
  run, whose declared alternative could not hold; the owner session
  corrected that row's declaration, one word, at first in the last of
  the twelve commits. When the workstation's check of the 8th then
  failed in the same way, it moved the correction into the 7th, the
  first commit whose check runs the test rows. A later check of the 8th
  failed in another control's run, `c-record`'s: hart 0, which in that
  control takes a record by its state alone, read one that its hart was
  still writing. The owner session wrote the mend itself, in that
  control's test code alone (the hart writes the record's state last),
  showed the failure and the mend in its own runs, had one further
  reviewer read it once (one nit, taken), and put it in the 7th too.
  It checked that commit and each after it again from clean clones,
  after each change. One sub-agent drafted the commit messages, the
  sentences of the claim ledger's notes, the README's and the guide's
  words, and the evidence record, each with a list of the places that
  show it. The owner session read each against the code, corrected
  them, wrote this section, and completed the evidence record from the
  checks' own outputs.
- **The checks.** The owner session ran them: from clean clones, a whole
  check and the model's check at each of the range's commits, and the
  gates at the words' commit. Whole checks of some commits also ran on a
  second host, as development checks: one of them found the row above.
  No record rests on them.
- **The held results.** Nothing of them is in this range, and no
  sub-agent had them.

| Work | Made by | Under |
| --- | --- | --- |
| The judge's commands, the build's rows for the test images, and the list of the design's cases | Coding sub-agents in turn, in parts; read and checked by the owner session | M16-3d |
| The checkers' rules for a test image, the hostile-monitor tables, the CHERI check's correction, and the bundle's part | Coding sub-agents in turn, in parts; read and checked by the owner session | M16-3d |
| The hold of `c-order`'s later steps | A coding sub-agent; read and checked by the owner session | M16-3d |
| The review round | A further sub-agent, read-only, one round | The project's rule of one review round |
| The review's fixes | The lanes' sub-agents, and one change of the bundle's self-test by the owner session; read and checked by the owner session | M16-3d |
| The correction of `c-position-unaligned`'s declaration, which a development check found | The owner session | M16-3d |
| The mend of the order of `c-record`'s record writes, which a check found | The owner session; read once by a further reviewer, read-only | M16-3d |
| The commit messages, the ledger's notes, the README's and the guide's words, the evidence record's draft | Drafted by a sub-agent; read against the code and corrected by the owner session | M16-3 |
| The evidence record | Completed by the owner session from the checks' outputs | M16-3 |
| This section | The owner session | M16-3 |
| Every sign-off, and every push to the public repository | The responsible human alone | Each his own act |

No AI system accepted a result, re-set a limit, added a
`Signed-off-by`, or pushed.

## 32. After the release: M16-4, the words and the gates

This section covers M16-4, the claim's words and the gates (from
2026-12-07), on the workstation: the claim ledger tool's changes for
M16's set, the claim's page and the ledger's set, the guide's and the
README's words, the smaller pages, and the proofs' records derived at
the candidate with the litmus tests that M16-3e wrote. One owner session
made it, on `claude-opus-5.5`: the second session that section 31 names.
Every sub-agent that wrote code, a test, a tool, or a draft ran on
`claude-opus-5.5`, in a clone of its own whose pushes were disabled,
under a brief that named what it might read; the reviewer, which read
the range before the candidate was cut, ran on an unlisted model,
read-only. None had the board, and nothing ran on one. This section is
written in two parts: what stands at the candidate, below; and the
gates, their records, and the evidence, which are added with the result.

- **The inventory.** One sub-agent read the tree, the design, and the
  plan read-only, and listed every place that M16-4 changes and every
  step that M16-4 must take, with two drafted briefs. The owner session
  read it, decided each question that it raised, and wrote the briefs'
  final texts.
- **The tools.** One sub-agent wrote the claim ledger tool's changes: a
  design first, which the owner session answered; then three parts (a
  proof about the abstract model among the methods of a set from M16's
  on; the clause's counts in M16's form, held whole to the record that
  the counter of the design's 4.18 writes; the self-test's made-up set
  in M16's form). The owner session read every line of each part, ran
  its checks again, tried the record's form on a record that the counter
  had written, and accepted the part. The sub-agent reported one slip of
  its own: looking for such a record, it listed and read a few lines of
  one file outside its clone, in another lane's scratch build; nothing
  of it was used.
- **The words.** A second sub-agent drafted the claim's page, the
  ledger's set with its notes, the guide's subsection, the README's rows
  and open items, the glossary's, the roadmap's, and the planning
  index's lines, and listed the place in the tree behind each statement.
  The owner session compared the page's clause and limit with the
  design's 4.18 word for word, read each note against the code, answered
  each of the drafter's questions, and changed one note's sentence; the
  drafter then made the words' commits, which the owner session read
  line by line. After the review round, the owner session changed five
  of the set's notes, the guide's account of the ledger's check of the
  counts and one row of its table, two of the README's lines, and one
  sentence of the claim's page, as its answers to the round required
  (below).
- **The litmus tests and the records.** The seventeen litmus tests and
  their excerpts are M16-3e's, written by that lane's sub-agent and
  fitted in scratch (section 30). The owner session derived the litmus
  record and the target digests at the candidate, from the responsible
  human's last signed commit, after a rehearsal of that derivation at
  the same commit. In the rehearsal, no symbol row of the earlier sets
  moved; the two ELF files of the two-guests monitors did, since each
  monitor holds the expected measurement of the guest's Image, and the
  target digests moved in their target line alone.
- **The review.** One further sub-agent, on an unlisted model, which had
  written none of it, read the range read-only against the design and
  the tree, with the proofs' records as derived and the drafts of the
  evidence and of this section, in one round, before the candidate was
  cut: six findings, which it marked five blockers and one major. None
  was in the monitor, a proof, or a test row. The first was in the
  ledger's tool: its check of M16's counts held the counter's record to
  its shape alone, so that a record that the counter could not have
  written passed, the self-test's own among them. Four were notes of the
  ledger's set that said more than the code does, or other. The sixth
  was that the litmus record does not hold the compiled stores that one
  store of the test M5 stands for. The owner session checked each
  finding against the tree and took all six. The tools' sub-agent made
  the tool's fix, a commit of its own: the ledger derives the record's
  lines again from the candidate's tree and the gates' record, and
  requires the record to be those lines; the owner session read each
  line, and tried it on the counts' record of one whole check, which it
  takes, and on a copy with one failure line left out, which it refuses
  at that line. Finding eight of the fix's smaller rules held by no case
  of the self-test, the owner session asked for cases, which the
  sub-agent added in a second working commit, folded into the fix's. The
  owner session rewrote the four notes, with the guide's and the
  README's words on that check, and one row of the guide's table that
  said what one of the notes had. The sixth it answered in words, in a
  note and in the evidence: M5's forbidden outcome reads neither those
  stores nor their place, so its verdict does not rest on them. The
  range did not go back to the reviewer.
- **The landing and the candidate.** The owner session put the work on
  the public line's working branch as eight commits, each a step: the
  tools' three, the tool's fix that the review asked for, the words
  under `mvp/`, the words under `planning/`, this section, and the
  candidate, which adds the proofs' records alone. It wrote each
  commit's message, and the ledger's note on each pin that a commit
  moves.
- **The held results.** Nothing of them is in this range, and no
  sub-agent had them.

| Work | Made by | Under |
| --- | --- | --- |
| The inventory of M16-4's places and steps | A sub-agent, read-only; read by the owner session | M16-4 |
| The claim ledger tool's changes and their self-test | One sub-agent, design first and then in parts; every part read by the owner session | M16-4 |
| The claim's page, the ledger's set, the guide's subsection, the README's rows and items, the smaller pages | A sub-agent's drafts and commits, read against the code by the owner session | M16-4 |
| The litmus tests and their excerpts | M16-3e's sub-agent (section 30) | M16-3e |
| The proofs' records derived at the candidate, and their rehearsal | The owner session | M16-4 |
| The review round | A further sub-agent on an unlisted model, read-only, one round | The project's rule of one review round |
| The review's fix of the ledger's tool | The tools' sub-agent; read line by line and tried by the owner session | M16-4 |
| The review's answers in the set's notes, the guide, the README, and the claim's page | The owner session | M16-4 |
| The range's composition, the commit messages, the ledger's notes, the candidate, and this section | The owner session | M16-4 |
| Every sign-off, and every push to the public repository | The responsible human alone | Each his own act |

No AI system accepted a result, re-set a limit, changed the claim's
words, added a `Signed-off-by`, or pushed.

**Added with the result.** The second part: the gates, their records,
the candidate named, and the evidence record's last section, which
holds the result.

- **The gates and their records.** The owner session ran the ten gates
  at the candidate, each from a clean clone, made the three records
  with the record tool, read the verifier's record against the two
  earlier ones, and derived the clause's counts again from the gates'
  own runs. No sub-agent took part.
- **The candidate named.** A scratch tool, which one sub-agent on
  `claude-opus-5.5` wrote from the owner session's brief and tried on a
  record of its own making, read the gates' record, named the
  candidate's tree in the ledger's set, wrote each count and each
  note's numbers from the record, wrote the claim page's section on the
  candidate, and closed two of the README's open items. The owner
  session read the tool line by line, changed its words for one of
  those items and, after the review's fix of the ledger's tool, its
  reading of the counts' record, read each note against the record, and
  wrote the closing words of a third item and the README's and the
  guide's sentences on the gates.
- **The evidence record's last section.** A further sub-agent on
  `claude-opus-5.5` drafted it, with a slot for each fact of the gates,
  from the lanes' reports, the commits' messages, and the checks' kept
  logs, and listed the place behind each statement; the review round
  read that draft (the first part, above). A second sub-agent wrote a
  scratch tool that fills the slots from the gates' own logs and
  records, and tried it on the rehearsal's. The owner session read
  each line of both against their sources, decided each question that
  they raised, wrote the readings that the tool leaves to it, and wrote
  the final text.
- **The planning pages' result lines, and the root README's note.** The
  owner session's.

| Work | Made by | Under |
| --- | --- | --- |
| The gates' runs, their records, and the counts derived again | The owner session | M16-4 |
| The ledger's set in its result state, the claim page's section on the candidate, and two of the README's items closed | A scratch tool that a sub-agent wrote, read line by line by the owner session; each note read against the record | M16-4 |
| The evidence record's last section | A sub-agent's draft and a second sub-agent's tool to fill it, each read against its sources by the owner session, which wrote the final text | M16-4 |
| The planning pages' result lines, the root README's note, and the second part of this section | The owner session | M16-4 |

## 33. After the release: M18's plan, Revision 7, and M18's design

This section covers the plan of M18, restart, notifications, and a
management vocabulary, of 2026-12-06, and the work that followed it,
on the workstation: a characterization under emulation, Revision 7 of
the security model, and M18's design. The owner session ran on
`claude-opus-5.5`. Every sub-agent that read for the plan, drafted a
text, or wrote a prototype ran on `claude-opus-5.5`. The plan's
reviewer ran on `gpt-6.2-sol`, and the reviewer of the revision and
the design on `gpt-6.2-sol`. Each sub-agent worked under a brief that
named what it might read, and wrote only in scratch, outside the
project's repositories. None had the board, and nothing ran on one.

- **The plan.** Four read-only sub-agents read for it: the project's
  own texts and code; what the architecture and the SBI specification
  require and offer; how other separation kernels and hypervisors do
  dynamic management; and the models, the proofs, and the two
  triggers. The owner session decided the plan's content. A drafting
  sub-agent wrote the page and its entries from those decisions, which
  bound it. The owner session read the page, and committed it. A
  further sub-agent, which had written none of it, reviewed it once,
  read-only: 27 findings, two of them blockers and fourteen major. The
  owner session answered each once, and took all 27. The page did not
  go back to the reviewer. The responsible human signed it off.
- **The characterization (M18-2).** Two sub-agents worked on it, one
  after the other. The first ended on a network error after it had read
  its brief and before it had written any of the work, and the second
  started afresh. It read the plan's facts again in the tree and in the
  pinned sources, and planned its runs. On the owner session's word, it
  wrote prototypes of the restart and of three doorbells in a scratch
  clone whose pushes were disabled, and made 133 boot attempts under
  emulation: 123 boots that completed, and 10 that the firmware refused,
  counted apart. A fact that rests on boots rests on at least two
  completed boots of each image and machine row that it names; a fact
  from a tool's output or from a source rests on none. The owner session
  accepted the plan of runs, read the report, the candidates, and the
  proposals whole, checked them against the raw records and the scratch
  clone, and set down its working choices. The characterization is
  scratch, and is evidence for no claim.
- **The design's factual parts.** The characterization's sub-agent
  drafted them from its records: the facts, what the emulator shows,
  the candidates, the restart, the notification, the resume, the tests
  as tried, the scenario, and the prototypes' changes by file. It
  listed each statement's source, what had moved in the tree since the
  characterization's base, and its corrections of its own earlier
  texts.
- **Revision 7, the design, and this section.** The owner session
  decided each of the design's seventeen rows. A drafting sub-agent
  wrote Revision 7, the design, and this section from those decisions,
  the factual parts, and the sources, and marked each question that
  the decisions did not answer. The owner session read every line
  against the plan, the records, and the sources, decided each marked
  question, and edited the texts.
- **The checklist.** On the responsible human's choice, Revision 7
  checks its evaluation of the capability trigger against a checklist
  from the project's own analysis notes, which are not public. Revision
  7's words are its own.
- **The limit.** The characterization's estimates put the design at
  the plan's limit for its length. The owner session put the limit to
  the responsible human, who re-set it to 1,800 lines before the
  design was written. The answers to the review brought the design to
  2,093 lines; its section 8, item 11, has his sign-off re-set the
  limit to 2,200.
- **The review.** One further sub-agent, on `gpt-6.2-sol`, which had
  written none of these texts, read the revision, the design, and this
  section, read-only, against the plan, the accepted tree, the pinned
  sources, and the characterization's records, in one round: 30
  findings, of which 7 were blockers, 17 major, 5 minor, and 1 a nit,
  and all 30 were taken. A second drafting sub-agent, on
  `claude-opus-5.5`, which had written none of the review, checked each
  finding against its sources and drafted the answers and the fixes,
  which the owner session read and decided. The owner session answered
  each finding once. The texts did not go back to the reviewer.
- **The held results.** Nothing of them is in these pages, and no
  sub-agent had them.

| Work | Made by | Under |
| --- | --- | --- |
| The M18 plan | A drafting sub-agent, from the owner session's decisions, with four readers' notes; read by the owner session; one review by a further sub-agent | The M16 design's D-Q5 |
| The characterization and its prototypes | Sub-agents, one after the other, in scratch; the plan of runs and the records accepted by the owner session | M18-2 |
| The design's factual parts | The characterization's sub-agent, with each statement's source; read against the records by the owner session | M18-2 |
| The design's decisions | The owner session | M18-2 |
| Revision 7, the design's other parts, and this section | Drafted by a sub-agent; read against the sources and edited by the owner session | M18-2 |
| The review of the revision and the design | A further sub-agent, read-only, in one round | The project's rule of one review round |
| The answers to the review, and the fixes | Drafted by a second drafting sub-agent, with each finding checked against its sources; read and decided by the owner session | The project's rule of one review round |
| Every sign-off, every re-set limit, and every push to the public repository | The responsible human alone | Each his own act |

No AI system accepted a result, re-set a limit, added a
`Signed-off-by`, or pushed.

## 34. After the release: M18-3, the build

This section covers M18's build (M18-3, from 2026-12-07), on the
workstation: the scenario `restart` and its tools, a VS domain's own
restart, the management vocabulary, the notifications, the lifecycle's
model, and the hostile-monitor images with every row in `./mvp/mvp
check`. Two owner sessions made it, one after the other, both on
`claude-opus-5.5`: the session that section 33 names, until 2026-12-10
at 17:12Z, when the model service refused its next request and it
stopped; then a new session, which took the work up from the files on
2026-12-10 at about 20:51Z, after the workstation had lost power at
about 18:31Z. Every sub-agent that wrote code, a test, a tool, a proof,
or a draft ran on `claude-opus-5.5`, in a clone of its own whose
pushes were disabled, under a brief that named what it might read; the
range's reviewer ran on an unlisted model, read-only. None had the
board, and nothing ran on one.

- **The build.** Four lanes of coding sub-agents worked beside each
  other, each design first and then in parts: the scenario and its
  tools (M18-3a), which then wrote the restart runs' chains for
  M18-3c and M18-3d; the guests' part of M18-3b to M18-3d (the role
  programs and the management module's calls and doorbell); the
  monitor, its checkers, the restart judge, and the rows (M18-3b,
  M18-3c, M18-3d, and M18-3f); and the lifecycle's model (M18-3e).
  The lanes' interfaces (the header's names, the scenario's records,
  the expectation's form, the runs' chains) were fixed by the owner
  session in one page, which each lane was held to. The build was
  written afresh from the design: the characterization's records and
  prototypes (section 33) were closed to every lane. The owner session
  wrote each brief; read every line of each part; made its own runs of
  each part's checks; made its own changes of the code and of the
  tools, to see that each check fails when it should; and decided each
  question that a lane raised. The counted lines of the monitor, the
  generators, the guest, the model, and the test tools came to their
  soft limits; each sub-agent stopped before its limit, as its brief
  required, and the owner session put each limit to the responsible
  human, who re-set them.
- **The slow restarts.** In development runs a restart's path took
  more than half its window several times. The owner session placed
  the slow phases by its own runs on the processor's clock, and put
  the margin to the responsible human, who chose to keep it, and later
  to have a run whose only finding is a slow restart made again, every
  attempt kept and reported.
- **The range's review.** One further sub-agent, on an unlisted model,
  which had written none of it, read the range read-only against the
  design and the accepted tree, in one round: three major findings, none
  a blocker. The owner session checked each against the code and took
  all three. The monitor's sub-agent fixed two of them; the owner
  session read each line of the fixes, ran their checks itself, and
  changed copies of the code to see that the checks fail when they
  should; it then asked for one more part of the image checker's rule
  and, reading that, for one more failing case and for comments of the
  judge and of the guests' build rules that said less than the code;
  the same sub-agent wrote each, and the owner session read and ran
  each again. The third finding was answered by a comment
  that states, in the model's text, a narrowing that the owner session
  had decided at the model's design review. The range did not go back to
  the reviewer.
- **The interruption.** When the first owner session stopped, the
  owner's run of the verifier at M18-3f's end was under way, and the
  monitor's sub-agent was idle; the workstation's power loss then
  ended the run, in its last suite. The new owner session read the
  state from the files and the build's records, ran the verifier again
  from the start, and started a fresh sub-agent for the monitor's
  lane, which read its lane's files and went on.
- **The landing.** The owner session put the work on the public line's
  working branch as 19 commits, built by its own tool from the lanes'
  commits in the packages' order (the tools' first, the guest's after
  the monitor's first part, the model's last), with the claim ledger's
  pins set at each commit and a note sentence for each pin that moved;
  the words' commit and the evidence record's follow them. The monitor's
  sub-agent proposed the series, drafted the commit messages and the
  ledger's sentences, fixed the working names left in the restart
  checkers' comments and case names, and drafted its part of the
  README's and the guide's words; the other lanes' sub-agents drafted
  theirs; a further sub-agent, which had drafted none of them, applied
  the words to the two pages as one scratch commit and checked each
  statement against the tree, marking those that the tree does not show,
  and the owner session showed each of those from its records of the
  runs, or rewrote it; another sub-agent drafted the evidence record
  from the tree and from the owner session's records of what it had run,
  with the source of each statement. The owner session read each against
  the code, corrected them, wrote this section, and completed the
  evidence record from the checks' own outputs.
- **The checks.** The owner session ran them: the verifier with every
  suite on the content of M18-3f's end; from clean clones, a whole check
  and the model's check at each of the range's code commits but the
  seven that change the model's files alone, and the model's checks at
  those seven, two of the whole checks twice (the evidence record says
  why); and the gates at the words' commit. Whole checks of some commits
  also ran on a second host, as development checks before those; no
  record rests on them.
- **The held results.** Nothing of them is in this range, and no
  sub-agent had them.

| Work | Made by | Under |
| --- | --- | --- |
| The scenario, the generators', the policy checker's, and the partition tools' changes, and the runs' chains | A coding sub-agent, in parts; read and checked by the owner session | M18-3a, M18-3c, M18-3d |
| The guests' role programs and the management module's calls and doorbell | A coding sub-agent, in parts; read and checked by the owner session | M18-3b to M18-3d |
| The monitor's restart, vocabulary, notifications, and test switches; the checkers' rules; the restart judge; the rows; the hostile-monitor images | A coding sub-agent, in parts, and after the interruption a second, from the first's files; read and checked by the owner session | M18-3b to M18-3d, M18-3f |
| The lifecycle's model and its gate | A coding sub-agent, in parts; read and checked by the owner session | M18-3e |
| The range's review round | A further sub-agent, read-only, one round | The project's rule of one review round |
| The review's fixes | The monitor's sub-agent; read and checked by the owner session | M18-3 |
| The landing's proposal, the commit messages, the ledger's notes, and the README's and the guide's words | Drafted by the lanes' sub-agents; the words applied to the pages and checked against the tree by a further sub-agent; read against the code and corrected by the owner session | M18-3 |
| The landing's series | The owner session's own tool | M18-3 |
| The evidence record | Drafted by a sub-agent from the tree and the owner session's records; read, corrected, and completed by the owner session | M18-3 |
| This section | The owner session | M18-3 |
| Every sign-off, every re-set limit, and every push to the public repository | The responsible human alone | Each his own act |

No AI system accepted a result, re-set a limit, added a
`Signed-off-by`, or pushed.

## 35. After the release: M20's plan, the bake-off, and M20's design

This section covers the plan of M20, the first non-Linux VS domain, of
2026-12-10, and the work that followed it: the bake-off of four
candidates under emulation, and M20's design. Two owner sessions made
it, one after the other, both on `claude-opus-5.5`: the two that
section 34 names. Every sub-agent that read for the plan, drafted a
text, wrote the common adapter, or ran a trial ran on `claude-opus-5.5`.
The plan's first reviewer ran on `gpt-6.2-sol`, its second, at the
responsible human's direction, on `claude-fable-5.2`, and the design's
reviewer on `gpt-6.2-sol`. Each sub-agent worked under a brief that
named what it might read, and wrote only in scratch, outside the
project's repositories, or in a clone of its own whose pushes were
disabled. The trials, and the reading of the toolchain, built their
candidates in containers of the evaluator's image on a second host,
from public sources fetched at pinned versions. None had the board,
nothing ran on one, and nothing was sent to another project.

- **The plan.** Two sub-agents read for it, read-only: one the
  project's own texts and code, the other the candidate runtimes
  upstream. The owner session wrote the plan's first three candidates.
  A further sub-agent, which had written none of it, reviewed the first
  candidate once, read-only: 42 findings, three of them blockers and
  eighteen major. The owner session answered each once, and took all
  42, three in a narrower form. At the responsible human's direction,
  which let the review go on past one round for this page, a second
  reviewer read the third candidate: 46 findings, none a blocker and
  four major; 43 were taken, and 3 were moot after his answer to Q12.
  A drafting sub-agent wrote the fourth candidate from the owner
  session's answers, which bound it, and corrected those answers in
  four places; the owner session read it whole, checked its facts in
  the tree, and made four edits of its own. The second reviewer then
  read the fourth candidate against its findings: 42 closed, one
  partly closed, and three moot, with nine points more, two minor
  findings and seven nits, all taken in the fifth candidate; it read
  the fifth once more, and found nothing.
  Nothing was compiled or run for the plan. The responsible human
  signed off the fifth candidate.
- **The bake-off (M20-2).** Four sub-agents worked beside each other.
  One wrote the common adapter, a change of the monitor in scratch that
  gives each VS domain its own kernel file, with the judge of the
  bake-off's runs, and then ran the Linux control. Three each tried one
  candidate, for at most three days of active work: the purpose-built
  Rust runtime, Hermit, and seL4 with Microkit. The owner session read
  every line of the adapter, tried sixteen mutations, eleven of its
  judge and five of its ring reader, of which twelve were caught, and
  accepted it before any trial used it. It read each trial's record
  against its runs and files, accepted each as the record of its trial,
  and ruled on four questions that the records left open; the rulings
  apply to every trial alike, and the responsible human decides them at
  the design's sign-off. Nothing of the trials' code enters the build,
  which writes its parts afresh.
- **The toolchain's facts.** A sub-agent read, on the second host,
  whether the distribution's Rust builds Hermit, what Hermit's start-up
  does to the floating-point state, and the licence texts of three of
  Hermit's packages. It stopped when the model service refused its
  next request, and a second sub-agent finished its last question from
  its files: the distribution's newer Rust, with the distribution's
  LLVM, builds Hermit end to end, offline, and two builds are equal.
  The owner session read both reports, and accepted them.
- **The design.** A drafting sub-agent drafted the bake-off's record,
  the decision rule applied to it, and the inventory, from the trials'
  records; the owner session read them whole. A second drafting
  sub-agent wrote an outline of the page and marked 32 questions that
  the plan and the record did not answer; the owner session answered
  each, and that sub-agent revised the outline and drafted two of its
  sections. A third, which started afresh from the second's handover,
  wrote the page from the outline, the answers, the record, and the
  sources, and marked two questions more. The owner session read every
  line of the page against the plan, the tree, the record, and the
  sources, decided the two questions, and edited the page. The design's
  decisions are the owner session's, but for the choice beyond the
  decision rule, which is the responsible human's: on 2026-12-11 he set
  seL4 with Microkit aside, and chose Hermit and the purpose-built
  runtime as two workstreams, each with its own result and release.
- **The limit.** The plan had 853 lines against its limit of 800; its
  commit message had the responsible human's sign-off re-set that limit
  to 900. The plan set the design's limit at 1,100 lines. The outline's
  estimate, about 1,740 lines, was put to the responsible human before
  the page was written, and he re-set the limit to 1,900. The page has
  1,854 lines.
- **The review.** A further sub-agent, which had written none of it,
  reviewed the page's first candidate and this section once, read-only:
  25 findings, five of them blockers and fifteen major. The owner
  session checked each against the sources and decided its fix, and
  took all 25, two in a narrower form. A fourth drafting sub-agent
  applied the fixes to the page and this section from those decisions,
  and put five questions, which the owner session decided; the owner
  session read every changed line against the sources, and edited the
  page. The fixed page was not reviewed again.
- **The held results.** Nothing of them is in these pages, and no
  sub-agent had them.

| Work | Made by | Under |
| --- | --- | --- |
| The M20 plan | The owner session, with two readers' notes, for its first three candidates; the fourth drafted by a sub-agent from the owner session's answers; read by two reviewers in turn, read-only | Plan revision S3-F, and the responsible human's word for the step's plan |
| The common adapter, its judge, and the Linux control | A sub-agent, in scratch; read line by line and accepted by the owner session | M20-2 |
| The trials of the purpose-built Rust runtime, Hermit, and seL4 with Microkit | Three sub-agents, one for each, in scratch and on a second host; each record read and accepted by the owner session | M20-2 |
| The toolchain's facts | A sub-agent, then a second from its files, on a second host; read and accepted by the owner session | M20-2 |
| The bake-off's record, the decision rule applied, and the inventory | Drafted by a sub-agent from the trials' records; read whole by the owner session | M20-2 |
| The design's decisions | The owner session; the choice beyond the rule and the design's limit, the responsible human's | M20-2, and his decisions of 2026-12-11 |
| The design's text | Drafted by two sub-agents in turn, from an outline and the owner session's answers; read against the sources and edited by the owner session | M20-2 |
| The review of the design and this section | A further sub-agent, read-only, in one round | The plan's rule 14 |
| The answers to the review, and the fixes | The owner session's decisions, each finding checked against the sources; the fixes drafted from them by a fourth drafting sub-agent, read line by line and edited by the owner session | The plan's rule 14 |
| This section | The owner session | M20-2 |
| Every sign-off, every re-set limit, and every push to the public repository | The responsible human alone | Each his own act |

No AI system accepted a result, re-set a limit, added a
`Signed-off-by`, or pushed.

## 36. After the release: M19, the second board's platform record

This section covers M19, the platform record of the project's second
K3 board, a K3 Pico-ITX, from its plan of 2026-12-09 to its result: the
plan, the reading, the board tools' changes for that board and the
partition tool's online form, the characterization and the campaign on
the board, and the board's page. Two owner sessions made it, one after
the other, both on `claude-opus-5.5`: the two that section 34 names.
Every sub-agent that read for it, drafted a text, or wrote code, a
test, or a tool ran on `claude-opus-5.5`, under a brief that named what
it might read, in scratch outside the project's repositories or in a
clone of its own whose pushes were disabled. The plan's and the page's
reviewers ran on `gpt-6.2-sol`; the tools' changes' and the online
form's reviewers on an unlisted model. No sub-agent had the board; what
the owner session did there is told below. Nothing was sent to another
project.

- **The plan.** Before it, the owner session looked at the board once,
  read-only, from its own Linux over SSH, and wrote nothing there. It
  wrote the plan's first candidate. A sub-agent, which had written none
  of it, reviewed that candidate once, read-only: 22 findings, four of
  them blockers and thirteen major. The owner session checked each
  against its source, took 21, and wrote the second candidate itself;
  the one not taken was a minor finding on the roadmap's words for
  M18's build, the owner session's statement of status. The
  responsible human signed off the second candidate.
- **The reading (M19-1).** The owner session read the board from its
  own Linux with M13's read tool. A sub-agent
  read the vendor's published sources and documents for the board,
  read-only, wrote the facts that the tools' changes would need, and
  drafted the board's page; the owner session read both whole and
  accepted them as drafts.
- **The tools' changes (M19-2).** A coding sub-agent designed the
  changes of the release's board tools for this board and wrote them in
  three parts, on a branch from the release's tag. The owner session
  read every line of each part, ran its own checks, and asked for
  changes before the next. A further sub-agent, which had written none
  of it, reviewed the range once, read-only: 15 findings, three of them
  blockers. The owner session checked each and took all 15, three in a
  smaller form; the coding sub-agent made the fixes, which the owner
  session read line by line. The coding sub-agent drafted the commits'
  messages, which the owner session checked and edited; the owner
  session folded one commit into the three before it, and changed one
  word of a comment in the twenty commits that held it. The responsible
  human signed off the 21 commits.
- **The partition tool's online form.** On the responsible human's
  choice that the board's root be shrunk while its own system runs, a
  coding sub-agent designed the partition tool's online form and wrote
  it, with its cases, on the same branch; the owner session read every
  line. A further sub-agent reviewed it once, read-only: 8 findings,
  all taken, fixed by the coding sub-agent and read by the owner
  session. The coding sub-agent rehearsed the form, with the guide's
  commands as written, in an emulated machine shaped like the board on
  a second host; the rehearsal of record ran at the final bytes. The
  owner session made one sentence of the words exact. The responsible
  human signed off the four commits.
- **The partition.** On the responsible human's word, and with the
  superuser access on the board that he gave it, the owner session made
  the Beryllium partition by the signed guide's steps, through a script
  of its own that ran the guide's commands in order: the root's backup
  to the workstation, the tool's dry run, compared with the rehearsal's,
  and the run. It made the check after the board's next boot with him
  at the board. His own U-Boot boot command, saved before the first
  session at U-Boot, was his.
- **The board (M19-3 and M19-5).** The owner session staged the
  release's images on the board's Beryllium partition from its Linux,
  and ran the characterization at U-Boot with the responsible human at
  the board, its one typed test boot included; on his `campaign: go` it
  ran the campaign, 13 runs in one session. The tools typed only the
  accepted U-Boot templates, and the shell run's accepted session file.
  Every reset of the board was his: it has no reset dongle. The tools
  prompted for each, five in the characterization and 31 in the
  campaign. The board record is the tools' own output; the owner session
  read it, and changed none of it.
- **The page (M19-6).** A sub-agent drafted the page from the first
  draft, the records, and the sources, with the hardware roadmap's and
  the glossary's lines, and put fifteen questions. The owner session
  decided them, took the alternative of two, read every line of the
  page against its sources, and edited it.
- **The limits.** The plan set the tools' changes' limit at 600 lines
  and the page's at 500. Before the range was written, the responsible
  human re-set the tools' limit to 1,200 and then to 1,600, and, for
  the online form, to 2,400; each landing commit that passed a limit
  stated it in its message. The page has 383 lines.
- **The review.** A further sub-agent, which had written none of it,
  reviewed the page once, read-only: 14 findings, one of them a blocker
  and five major. The owner session checked each against the sources
  and decided its fix, and took all 14; for one it compared, by a
  script of its own, the monitor's markers of each of the 13 runs with
  release candidate 4's runs of the same image. The drafting sub-agent
  applied the fixes from those decisions; the owner session read every
  changed line against the sources. The fixed page was not reviewed
  again.
- **The held results.** Nothing of them is in these pages, and no
  sub-agent was given them.

| Work | Made by | Under |
| --- | --- | --- |
| The M19 plan | The owner session, after one read-only look at the board; reviewed once by a sub-agent, read-only; the second candidate written by the owner session from its answers | S3-C.2, and the responsible human's word for the plan |
| The reading | The owner session's read session on the board's Linux; the sources read, and the page's first draft written, by a sub-agent; read by the owner session | M19-1 |
| The board tools' changes for this board | A coding sub-agent, design first and then in parts, each read line by line by the owner session; reviewed once by a further sub-agent, read-only | M19-2 |
| The partition tool's online form | The same coding sub-agent, design first; read line by line by the owner session; reviewed once by a further sub-agent; rehearsed by the coding sub-agent on a second host | M19-2, and the responsible human's choice of the online form |
| The partition | The owner session, by the signed guide's steps through a script of its own, on the responsible human's word and with the access that he gave it | M19-3 |
| The saved boot command | The responsible human, on the board | M19-3 |
| The staging, the characterization, and the campaign | The owner session, through the tools; every reset the responsible human's | M19-3 and M19-5 |
| The board's page, and the lines of two pages | Drafted by a sub-agent; its questions decided by the owner session, which read every line against the sources and edited it | M19-6 |
| The review of the page | A further sub-agent, read-only, in one round | M19-6 |
| The answers to the review, and the fixes | The owner session's decisions, each finding checked against the sources; applied by the drafting sub-agent; read line by line by the owner session | M19-6 |
| This section | The owner session | M19-6 |
| Every sign-off, every re-set limit, every reset of the board, and every push to the public repository | The responsible human alone | Each his own act |

No AI system accepted a result, re-set a limit, added a
`Signed-off-by`, reset the board, or pushed.

## 37. After the release: M18-4, the words and the gates

This section covers M18-4, the claim's words and the gates (from
2026-12-11), on the workstation: the claim ledger tool's restart form
for M18's set, the CHERI check's guard for restart's test rows, the
restart runs' log references in the evidence bundle, the claim's page
and the ledger's set, the guide's and the README's words, the smaller
pages, and the verifier's records derived at the candidate. One owner
session made it, on `claude-opus-5.5`: the second session that section
34 names. Every sub-agent that read for it, wrote code, a test, a tool,
or a draft ran on `claude-opus-5.5`, in scratch outside the project's
repositories or in a clone of its own whose pushes were disabled, under
a brief that named what it might read; the reviewer, which read the
range before the candidate was cut, ran on `gpt-6.2-sol` at `max`, with
its long-context tier, read-only. None had the board, and nothing ran
on one. This section is written in two parts: what stands at the
candidate, below; and the gates, their records, and the evidence, which
are added with the result.

- **The inventory.** One sub-agent read the tree, the design, and the
  plan read-only, and listed every place that M18-4 changes and every
  step that it must take, with what each statement rests on, and two
  drafted briefs. The owner session read it, decided each question that
  it raised (among them how strictly the ledger holds the restart
  counts' record, that the bundle carries the log references that the
  counted `n` lines of stopped test attempts name, and the page's
  name), and wrote the briefs' final texts.
- **The tools.** One sub-agent wrote the claim ledger tool's changes and
  the two others: a design first, which the owner session answered with
  thirteen choices; then three parts (the restart form of the ledger's
  check, whose reader derives the restart counts' record again from the
  gates' record line for line; that form in every state of the
  self-test, with the CHERI check's guard for restart's test rows; the
  log references that restart's counted lines name, in the evidence
  bundle); then a fourth, its heavy checks: one whole `./mvp/mvp check`,
  the self-test's last state on that check's own bundle, and a CHERI
  check of a scratch commit holding that bundle as a stand-in gates'
  record. The owner session read every line of each part against the
  restart judge's code, decided each reading that the sub-agent put,
  and accepted the part; it asked for nothing to be changed.
- **The words.** A second sub-agent drafted the claim's page, the
  ledger's set with its notes, the guide's section, the README's lines
  and open items, and the glossary's, the roadmap's, and the planning
  index's lines, in the two states that the plan names, and listed the
  place in the tree behind each statement, with nineteen questions. The
  owner session compared the page's clause and limit with the design's
  5.5 word for word, read each note against the code and the design,
  and answered each question. Once the tools were accepted, the drafter
  brought the words over the responsible human's signed tip, wrote the
  sentences that rested on the tools' final code, and made the words'
  commits, which the owner session read line by line. On that reading
  it corrected one phrase of the page, which named one row of the
  design's 5.3 where two apply, and made the commits again.
- **The evidence record's section.** A third sub-agent drafted this
  range's section of M18's evidence record, with a slot for each fact
  of the gates, listed the source behind each statement, and put
  twenty-five questions. The owner session read the draft whole,
  answered each question, and fills the slots from the gates' own
  logs. The drafter read some files outside its brief's list and ran
  some commands outside its resource cap, as its own record lists
  them; no statement of the draft rests on them but one, on how the
  checks' clones are seeded, which the owner session checked in its
  own script.
- **The result's tool.** A fourth sub-agent wrote the owner's scratch
  tool that brings the ledger's set, the page, the guide, and the
  README to the result once the gates have run, from the tool that
  did so for M16's set, and tried it on a made-up gates' record. The
  owner session read it line by line before its use.
- **The records.** The owner session derived the litmus record and the
  target digests at the candidate, from the responsible human's last
  signed commit, after a rehearsal of that derivation at the same
  commit. In the rehearsal one function's compiled sequence moved, as
  the inventory had predicted: GCC folds the guest Image's size into
  it, and M18-3 changed the guest. The target digests moved in their
  target line and in two files' digests, leaf A's `mvp-sbi.c` and the
  header `mvp.h` that both leaves include, which M18-3 changed.
- **The review.** Before the candidate was cut, one review round read
  the range: a further sub-agent on `gpt-6.2-sol` at `max`, with its
  long-context tier, read-only, given the range's last commit and the
  evidence record's draft, and none of the owner session's reviews or
  the writers' reports. It reported nineteen findings, twelve of them
  blockers, and advised that the candidate not be cut from the commit
  that it read. The owner session checked each against the code or the
  text, and took all nineteen. Five were in the tools: the reader of
  restart's counted lines tied no line's log reference to the one that
  judged its attempt, nor an attempt's boundary to that attempt's own
  record; an absent field compared equal to another; any line that began
  with the judge's passing word passed; a set with no slot was not held
  to its five counts; and the restart judge's counter took an attempt's
  verdict from its suite's summary alone. The tools' sub-agent fixed
  them. The others were sentences, of the words, of the evidence
  record's draft, of two commit messages, and of this section's draft,
  that said more than the code or the records, or named a place
  inexactly; the words' sub-agent, the drafter, and the owner session
  made them. With the fixes, the counter's self-test has sixteen more
  cases, the ledger tool's fifteen more restart cases and three more
  variants, and the bundle's one more; a whole check at the fixes' last
  commit gave the same restart counts as the checks before them.
- **The landing and the candidate.** The owner session put the work on
  the public line's working branch as eleven commits, each a step: the
  restart judge's counter, which the review changed; the tools' three,
  with the review's fixes folded into the commits that they correct; the
  words in two, those under `mvp/` and the three planning pages folded
  into one; this section's first part; the candidate; and, after the
  gates, the records, the candidate named, and the result. It wrote each
  commit's message, and the ledger's note on each pin that a commit
  moves.
- **The checks.** The owner session ran them, from clean clones at
  scratch commits of the same trees: a whole check and the model's check
  at each of the range's first five commits. Two of them failed on the
  restart rule's time margin, each while another commit's check ran
  beside it; from then on every check ran alone. A third failed by a
  race in one test row's own script, whose fix is below; that commit's
  check, and each after it, ran on the series moved onto the fix. Whole
  checks of earlier forms of the second and third commits, before the
  review round, also ran on a second host, as development checks: each
  failed on the restart rule's time margin alone, read as that host's
  speed, and no record rests on them.
- **The row fix.** When a check of record failed by a race in one test
  row's own script, the owner session read the failed run's lines and
  the passing runs kept since M18-3d, measured the race in them, wrote
  the one-line fix of the row's data and its message, and ran five
  single runs of the changed row and the whole check of record at the
  fix. One review round, by a further sub-agent on `gpt-6.2-sol` at
  `max`, with its long-context tier, read-only, read the fix and its
  message: five findings, all taken; for the first, the owner session
  measured the race's times again, and for the third it scanned the
  kept runs again. The fix is not in this range: the responsible human
  signed it apart, before the range, so that the verifier's records
  name it. The words' sub-agent added the README's item on the fix's
  residual and the ledger set's pins of the test rows' file; the owner
  session made one of the item's sentences exact.
- **The limit.** The test tools' limit was 14,000 counted lines when
  M18-4 began. Before the tools were written, their sub-agent's estimate
  was put to the responsible human, who re-set the limit to 15,000. The
  kind passes 14,000 at the range's second commit, whose message states
  the limit.
- **The held results.** Nothing of them is in this range, and no
  sub-agent had them.

| Work | Made by | Under |
| --- | --- | --- |
| The inventory of M18-4's places and steps | A sub-agent, read-only; read by the owner session | M18-4 |
| The claim ledger tool's restart form, the CHERI check's guard, and the bundle's log references | One sub-agent, design first and then in parts; every part read by the owner session | M18-4 |
| The claim's page, the ledger's set, the guide's section, the README's lines and items, the smaller pages | A sub-agent's drafts and commits, read against the code by the owner session | M18-4 |
| This range's section of M18's evidence record, in draft | A sub-agent, with a slot for each fact of the gates; read whole by the owner session, which answered its questions and fills the slots | M18-4 |
| The owner's scratch tool that brings the set, the page, the guide, and the README to the result | A sub-agent, from M16's; read line by line by the owner session | M18-4 |
| The verifier's records derived at the candidate, and their rehearsal | The owner session | M18-4 |
| The review round | A further sub-agent on `gpt-6.2-sol` at `max`, with its long-context tier, read-only, one round | The project's rule of one review round |
| The review's fixes to the tools, the restart judge's counter among them | The tools' sub-agent; every line read by the owner session | The review round's answers |
| The review's fixes to the words and to the evidence record's draft | The words' sub-agent and the drafter; read by the owner session | The review round's answers |
| The fix of one test row's script, signed apart before the range, and its measurements | The owner session; its one review round by a further sub-agent on `gpt-6.2-sol`, read-only | M18-4 |
| The range's composition, the commit messages, the ledger's notes, the candidate, and this section | The owner session | M18-4 |
| Every sign-off, every re-set limit, and every push to the public repository | The responsible human alone | Each his own act |

No AI system accepted a result, re-set a limit, changed the claim's
words, added a `Signed-off-by`, or pushed.

**Added with the result.** The second part: the gates, their records,
the candidate named, and the evidence record's section filled, which
holds the result.

- **The gates and their records.** The owner session ran the ten gates
  at the candidate, each from a clean clone, with no other heavy step on
  the workstation. It made the three records with the record tool, read
  the verifier's record against two before it, M16's candidate's and
  the run at M18-3f's point, and ran the checks at the result's commits.
  No sub-agent took part.
- **The candidate named.** The result's scratch tool is the first
  part's fourth sub-agent's. It read the gates' record and the restart
  counts' record in it, and named the candidate's tree in the ledger's
  set. From that record it wrote each count and each note's numbers.
  It also wrote the page's section on the candidate, and the guide's
  and the README's result sentences. Before its use, the owner session
  did three things:
  - set the tool to the candidate;
  - moved one of its pins, which the words' last changes had left
    behind;
  - tried it again on a made-up gates' record over the candidate's own
    tree.
- **The evidence record's section filled.** The first part's drafter
  wrote a scratch tool that fills the draft's slots from the gates' own
  logs and records, each slot from its listed source. The owner session
  read the tool line by line, changed two of its rules (the record's
  count of files and its size), and ran it. It then wrote the readings
  that the tool leaves to it, and the final text.
- **The records' two pages, the planning pages' result lines, and the
  root README's note.** The owner session's.

| Work | Made by | Under |
| --- | --- | --- |
| The gates' runs and their records | The owner session | M18-4 |
| The ledger's set in its result state, the page's section on the candidate, and the guide's and the README's result sentences | The result's scratch tool, a sub-agent's, read line by line by the owner session, which set it to the candidate | M18-4 |
| The evidence record's section filled | A scratch tool by the drafter, read line by line by the owner session, which changed two of its rules and wrote the readings and the final text | M18-4 |
| The records' pages, the planning pages' result lines, the root README's note, and this second part | The owner session | M18-4 |

## 38. After the release: the MVP README's item 191, the management call's park

This section covers the range that closes the MVP README's open item 191
(from 2026-12-14), on the workstation: the dispatch's park after a
management call, which `restart`'s images have had since M18-3c, in
every image whose run accepts a management call; the image checker's
rules for that park; two test switches, and four test rows in `anchor`'s
images that make the item's crossing certain, with their judge, the
capture checker's reading of them, and their runs in the evidence
bundle; and the planning lines that M18's result and M21's plan had left
stale. Two owner sessions made it, one after the other, each on
`claude-opus-5.5`; between them a third session, on the same model,
recorded the responsible human's limit for the test tools, and wrote the
first session's decisions for the next part into a file for the
sub-agent that took it up. Every sub-agent that wrote a design, code, a
test, a tool, or a draft ran on `claude-opus-5.5`, in a clone of its own
whose pushes were disabled, under a brief that named what it might read;
the reviewer ran on `gpt-6.2-sol` at `max`, with its long-context tier,
read-only. None had the board, and nothing ran on one.

- **The design.** One sub-agent read the item, M18's design, and the
  tree, read-only, and wrote the range's design before any code: where
  the park is compiled; the image checker's rules for it, and their
  limits; two test switches, one that makes the crossing happen in every
  run and one that leaves the park out, for the controls; four rows that
  run `restart`'s scripted roles in `anchor`'s images, since `anchor`'s
  own programs cannot make the crossing; and their judge. The owner
  session read it whole against the code, and decided each of its
  choices in writing.
- **The code, the tests, and the tools.** The same sub-agent wrote the
  park's change with the image checker's rules, then the test switches,
  each a part that the owner session read line by line, against the
  dispatch's source and the images' instructions, before it said to go
  on. When the first owner session was shut down, its sub-agents ended
  with it. The second owner session started a fresh sub-agent from the
  design, the owner's reviews and decisions, and its predecessor's
  progress file; it wrote the rows and their images, their judge, the
  capture checker's reading of a row's expectation, and the run tool's
  and the bundle's parts, in three parts. The owner session read each
  line by line, checked the premises that the rules rest on in the
  monitor's source (among them the rows' floor of alternations, and the
  one count of exits that a pause test's two transitions show), and
  asked for one addition, that check of exits in the judge.
- **The review.** Before the range was put together, one review round
  read it: a sub-agent on `gpt-6.2-sol` at `max`, with its long-context
  tier, read-only, given the range's last commit and copies of its
  generated outputs, and none of the owner session's reviews or the
  writers' reports. The first such sub-agent ended after ten minutes,
  when the model service could not be reached, before it wrote anything;
  a fresh one, on the same brief, read the range from the start. It
  reported twelve findings: no blocker, six major, five minor, and one
  nit. The owner session checked each against the tree before it
  answered. It took four: the park's rules close `parked` and the
  functions that the park and the dispatch trust not to return; the mark
  of a row's expectation is held to a declared row; the development
  bundle of a build that has the `restart` scenario must have the rows;
  and the rows' reader takes the guests' canonical numbers alone. It
  took three in part: the phase read is
  bound to the page whose request is posted, by the saved register that
  formed the post's ring, and a returning function that reaches the
  resume is refused, each rule's remaining limits stated in its words;
  and the bundle holds each judge's record to its attempt, and the rows'
  image check to the rows. It answered four in words, among them that a
  test's passing run alone does not show where its hart took the order,
  which the tests and their controls together show. One, on the bundle's
  reader of every QEMU suite, it left to the MVP README's open item 210.
  The writing sub-agent made the fixes, as a part of their own; the
  owner session read every line and asked for two changes of words. The
  fixes are in the commits that they correct.
- **`restart`'s row.** The range also closes the MVP README's open item
  206: one of `restart`'s test rows, `r15-10-restarting`, whose VS
  domain 0 could end before its hart took a restart's notice, now waits
  for the notice itself. The design's sub-agent proposed the change in
  the design; the second sub-agent wrote it, as a part of its own after
  the rows, and ran the row alone five times and in a run of `restart`'s
  test rows; the owner session read it and the runs' lines before it
  accepted it. It is the range's last commit, so that the responsible
  human may leave it out.
- **The checks.** The parts' checks ran in the sub-agents' clones, one
  QEMU run at a time, among them five runs of each row alone and runs of
  the four rows together. The range's commits are checked from clean
  clones at scratch commits of the same trees, each check alone on the
  workstation; each commit's message gives them.
- **The planning lines.** The owner session brought up to date the lines
  that M18's accepted result and M21's accepted plan had left saying
  "proposed", and two more lines of the roadmap that a sub-agent on
  `claude-opus-5.5`, reading the planning pages read-only for MVP 2.0's
  release, had found stale: the status line of Revision 7 of the
  security model, and the risk row on the verifier's inputs, which still
  called the MVP README's open item 133 open.
- **The limit.** Before the work began, the owner session set the
  sub-agents' stops, among them 600 counted lines of test tools. When
  the estimates passed it, the number went to the responsible human
  before the excess was written; he set the limit at 3,200 counted lines
  on 2026-12-14. The range's first code commit passes 600, and its
  message states the limit.
- **The held results.** Nothing of them is in this range, and no
  sub-agent had them.

| Work | Made by | Under |
| --- | --- | --- |
| The range's design | A sub-agent, reading the tree read-only; read whole by the owner session, which decided its choices | The MVP README's item 191, on the responsible human's decision (2026-12-14) |
| The park, the image checker's rules for it, and the test switches | The design's sub-agent, in two parts; every line read by the owner session | The design |
| The rows, their judge, the capture checker's reading of them, and the run tool's and the bundle's parts | A second sub-agent, started from the design and the owner's files, in three parts; every line read by the owner session | The design |
| The review round | A further sub-agent on `gpt-6.2-sol` at `max`, with its long-context tier, read-only, one round | The project's rule of one review round |
| The review's fixes | The second sub-agent; every line read by the owner session | The review round's answers |
| The change of `r15-10-restarting`'s list, and its runs | The second sub-agent, a part of its own; read by the owner session | The MVP README's item 206 |
| The README's and the guide's words | The owner session, from the coding sub-agents' drafts | The design |
| The planning lines, the range's composition, the commit messages, the ledger's notes, and this section | The owner session | The MVP README's item 191 |
| Every sign-off, every re-set limit, and every push to the public repository | The responsible human alone | Each his own act |

No AI system accepted a result, re-set a limit, changed the claim's
words, added a `Signed-off-by`, or pushed.

## 39. After the release: M21's plan, the trial, Revision 8, and M21's design

This section covers the plan of M21, a signed report of the launch from
a simulated root, of 2026-12-14, and the work that followed it on the
workstation: a trial under emulation, Revision 8 of the security model,
and M21's design. The owner sessions ran on `claude-opus-5.5`. Every
sub-agent that read for the plan, ran the trial, or drafted a text ran
on `claude-opus-5.5`. The plan's reviewer ran on `gpt-6.2-astra`, and
the reviewer of the revision and the design on `gpt-6.2-sol`. Each
sub-agent worked under a brief that named what it might read, and wrote
only in scratch, outside the project's repositories. None had the board,
and nothing ran on one.

- **The plan.** Three read-only sub-agents read for it: the project's
  own texts and code; the standards and practice of attestation; and
  the reset dongle's public repositories and its chip. The owner session
  decided the plan's content, and wrote the page and its entries itself.
  A further sub-agent, which had written none of it, reviewed it once,
  read-only: 33 findings, five of them blockers and fifteen major. The
  owner session answered each once, and took all 33. Another read-only
  sub-agent checked the facts that the answers cited, and found each to
  hold, two of them in part; no answer changed. The page did not go
  back to the reviewer. The responsible human signed it off.
- **The trial (M21-2).** One sub-agent wrote a plan of its runs, which
  the owner session accepted with two changes. It then ran the trial in
  a clone of the public line whose pushes were disabled, under
  emulation: a lab root and a verifier of its own, with keys and stores
  made for the trial alone, read by `openssl` by their paths and never
  printed, and deleted at its end. The owner session read its record
  whole and checked a sample of it against the raw logs. The trial is
  scratch, and is evidence for no claim.
- **Revision 8, the design, and this section.** A drafting sub-agent
  outlined Revision 8 and the design, and set out the questions that the
  plan leaves open; the owner session answered each. The drafting
  sub-agent then wrote Revision 8 and the design from those answers, the
  plan, the trial's record, and the sources. The owner session read
  every line against the plan, the trial's record, and the sources, and
  wrote this section.
- **The limit.** The plan set soft limits of 900 lines for the design
  and 500 for Revision 8. Each time a page's count showed that it would
  pass its limit, the drafting sub-agent stopped before writing past it,
  and the number went to the responsible human; on 2026-12-15 he re-set
  the design's limit to 1,400, then 1,600, and, once the review's
  answers were estimated to pass that, to 3,000, and Revision 8's to
  560. The design has 2,092 lines, and Revision 8 473; the commits'
  messages state the limits.
- **The review.** Before the three commits were put together, one review
  round read Revision 8, the design, and this section's draft: a further
  sub-agent on `gpt-6.2-sol` at `max`, with its long-context tier,
  read-only, given scratch commits of the drafts and a read-only copy of
  the trial's record, and none of the owner session's reviews or the
  drafting sub-agent's notes. It reported 55 findings: six blockers,
  thirty-two major, fifteen minor, and two nits. The blockers concerned
  the verifier's state (one serialized, durable state for each whole
  command; a key's update that kept its replay state), the builds that a
  key may report, the verifier's own copies of what it appraises, the
  root's public records, and the signed report's bytes in the evidence
  bundle. The owner session checked the blockers' premises in the
  trial's code and logs and in the tree, and answered each finding once:
  52 taken, three in part, none refused. The pages did not go back to
  the reviewer.
- **The held results.** Nothing of them is in these pages, and no
  sub-agent had them.

| Work | Made by | Under |
| --- | --- | --- |
| The M21 plan | The owner session, from its own decisions, with three readers' notes; one review by a further sub-agent; the answers' cited facts checked by another | S3-F, as the project snapshot's default |
| The trial | A sub-agent, in scratch; its plan of runs and its record accepted by the owner session | M21-2 |
| Revision 8 and the design | Drafted by a sub-agent from the owner session's answers; read against the sources by the owner session | M21-2 |
| This section | The owner session | M21-2 |
| The review of the revision and the design | A further sub-agent, read-only, in one round | The project's rule of one review round |
| The answers to the review, and the fixes | The owner session's answers; the fixes written by the drafting sub-agent and read line by line by the owner session, which asked for two more and a nit | The project's rule of one review round |
| Every sign-off, every re-set limit, and every push to the public repository | The responsible human alone | Each his own act |

No AI system accepted a result, re-set a limit, added a
`Signed-off-by`, or pushed.

## 40. After the release: the demonstration's plan, and corrections

This section covers the plan of the public demonstration, of
2026-12-17; the commit of planning lines that recorded its acceptance,
with M21-2's and that of the range that closed the MVP README's item
191; and this commit, which corrects sentences that had become inexact
and adds this section. Two owner sessions made them, one after the
other, each on `claude-opus-5.5`: the first the plan and the planning
lines, the second this commit. The three sub-agents that read for the
plan ran on `claude-opus-5.5`; the two reviewers, the plan's and this
commit's, ran on `gpt-6.2-sol` at `max`, with its long-context tier.
Each sub-agent was read-only, under a brief that named what it might
read, and wrote only its notes or its report, outside the project's
repositories. None had the board, and nothing ran on one.

- **The plan.** Three read-only sub-agents read for it: the project's
  accepted results and their records; public practice for live
  demonstrations, with the terminal tools that Fedora 44 packages; and
  the accepted board results with the board policy. The owner session
  checked a sample of each reading's citations against the tree,
  decided the plan's content, and wrote the page and its planning lines
  itself. It checked each of the page's 38 quotations against the public
  `main`, character for character. Nothing was built or run for the
  plan.
- **The plan's review.** One review round read the first candidate: a
  sub-agent on `gpt-6.2-sol` at `max`, with its long-context tier,
  read-only, given a clean clone of the candidate and none of the
  readers' notes or the owner session's. It reported 22 findings: five
  blockers, eleven major, six minor, and no nits. The owner session
  checked each finding's premise against the tree, and answered each
  once: 21 taken, and one in part. The largest change answers five of
  them: the demonstrated build became one gated candidate, and each
  scene of a record shows that build's gates' record or the one that its
  caption names, so that nothing is run again. The page did not go back
  to the reviewer. The responsible human signed it off.
- **The limit.** The plan sets soft limits of its own: 700 lines for
  the page, and 200 counted lines for the scene scripts, which are kept
  outside the project's repositories. The page has 579 lines.
- **The planning lines.** Once the responsible human had signed off the
  range of item 191, M21-2, and the plan, the owner session brought the
  planning index, the glossary, and the roadmap up to date, in a commit
  of its own: a routine record of the sign-offs, with no review round.
- **This commit.** Earlier readings had found three sentences inexact:
  an owner session's, when it staged item 191's range; a reader's, for
  the plan; and an owner session's review of MVP 2.0's draft release
  texts. Section 38 said that a plain monitor's build must have item
  191's rows, where that rule is the development bundle's, for a build
  that has the `restart` scenario; the guide's section 10 said that no
  hart had run under the boundary on a board, where M11-B's second
  sitting had; and the root README dated the difference of `main`'s
  images from MVP 1.0's from M11's first commits, where the first commit
  that changed them is `39ea4bd8`, in M11-2. The second owner session
  corrected them, and wrote this section from the first session's notes
  and its log of events, the plan's records, and the commits' trailers.
- **This commit's review.** One review round read its first candidate:
  a sub-agent on `gpt-6.2-sol` at `max`, with its long-context tier,
  read-only, given a clean clone of the candidate and none of the owner
  session's notes. It reported five findings: one major and four minor.
  The owner session checked each against the tree, and took all five.
  This section had repeated the plan's commit message in saying that
  every scene but the live ones shows the candidate's own records, as
  the planning index's entry for the plan did; the first correction
  named the rule's trigger as `restart`'s runs, where it is the
  `restart` scenario, and the guide and the MVP README's table said what
  section 38 had; the guide's new sentence said that every run of its
  section 10 was under emulation, where that section's firmware tests
  also run on the host; and M11's evidence record still said that
  nothing in it ran on a board, where its later sections record the
  board's sittings. The fixes are in this commit. It did not go back to
  the reviewer.
- **The held results.** Nothing of them is in these pages, and no
  sub-agent that worked on them had them.

| Work | Made by | Under |
| --- | --- | --- |
| The plan's readings | Three sub-agents, read-only; a sample of each one's citations checked by the owner session | Plan revision S3-F, section S3-F.6 |
| The plan, its planning lines, and its commit message | The owner session, from its own decisions | Plan revision S3-F, section S3-F.6 |
| The plan's review | A further sub-agent on `gpt-6.2-sol` at `max`, with its long-context tier, read-only, one round | The project's rule of one review round |
| The answers to the plan's review, and the fixes | The owner session | The project's rule of one review round |
| The planning lines that recorded the sign-offs | The owner session | The sign-offs |
| The corrections, this section, and this commit's message | A second owner session | The reading of the public pages before MVP 2.0's release candidate |
| This commit's review | A further sub-agent on `gpt-6.2-sol` at `max`, with its long-context tier, read-only, one round | The project's rule of one review round |
| The answers to this commit's review, and the fixes | The second owner session | The project's rule of one review round |
| Every sign-off and every push to the public repository | The responsible human alone | Each his own act |

No AI system accepted a result, re-set a limit, changed the claim's
words, added a `Signed-off-by`, or pushed.

## 41. After the release: the fix of `RELEASE.md`'s S-06

This section covers the range that fixes the finding that `RELEASE.md`
names S-06, on the responsible human's direction of 2026-12-18. It
holds:

- the hold: a VS-domain hart that waits for the answer to its own
  management call holds a pause or a terminate that reaches it in that
  wait, and carries it out once the answer is taken, in every image
  whose run accepts a management call;
- the image checker's rule for the function that carries it out;
- test switches and rows in `anchor`'s and `restart`'s images that make
  that order certain, with their controls built without the hold, and
  their judges' rules;
- the README's and the guide's words, with the MVP README's open item
  212, which records the range's departures from signed texts.

One owner session made it, on `claude-opus-5.5`. The sub-agent that
wrote its design, code, tests, tools, and the drafts of its words ran on
`claude-opus-5.5`, in a clone of its own whose pushes were disabled,
under a brief that named what it might read. The reviewer ran on
`gpt-6.2-sol` at `max`, with its long-context tier, read-only. None had
the board, and nothing ran on one.

- **The design.** The sub-agent read the finding, the M2 plan's
  management extension, M18's design, and the tree, read-only. It wrote
  the range's design before any code:
  - the race's interleavings, traced in the code;
  - eight ways to remove the failure, from hart 0's side and from the
    target's;
  - the one chosen, the order held behind its answer, with its reason:
    a published order cannot be withdrawn from a ring with one writer,
    and the guest's call can follow the delivery before its hart's next
    tick, so the target must take the order;
  - where the hold is compiled, the image checker's rule, the switches
    and rows that make the order certain, and the signed texts that the
    hold departs from.

  The owner session read it whole against the code, and decided each of
  its choices in writing.
- **The code, the tests, and the tools.** The same sub-agent wrote four
  parts, in order: the hold with its host test; the image checker's
  rule; `anchor`'s switches and rows with their judge's rules; and
  `restart`'s. The owner session read each part line by line, against
  the monitor's source and the signed texts, before it said to go on.
  The sub-agent then set the claim ledger's pins in the commits that
  change their files, each with a sentence on the change, which the
  owner session read. The parts' runs were made one QEMU run at a time,
  in its clone.
- **The review.** Before the range was put together, one review round
  read it: a sub-agent on `gpt-6.2-sol` at `max`, with its long-context
  tier, read-only. It was given a clean clone of the range's last
  commit, and none of the owner session's reviews or the writer's
  reports. It reported six findings: no blocker, three major, three
  minor, and no nits. The owner session checked each against the code
  before it answered.
  - It took four:
    - the split rows' hold, which a record of another kind could end
      early, now ends only once VS domain 1's inbound tail has passed
      the order in a test, and only at VS domain 1's FAIL record in a
      control, with the ring's head read before the order is published;
    - the rule of the function's one call counts every reference into
      its extent, not those to its entry alone;
    - the function's presence is counted by symbol-table entries;
    - a `restart` test image's switches are bound to its expectation's.
  - It took one in part: that a passing row does not show which crossing
    happened. The split rows now fix that by their construction, and the
    guide and the MVP README state it as the other rows' limit.
  - The last, that the guide and the README described the old rows, it
    answered in the words.

  The sub-agent made the fixes, and the owner session read every line.
  The fixes are in the commits that they correct. The range did not go
  back to the reviewer.
- **The owner's mutations.** The owner session changes a sub-agent's new
  rules and code in copies, to find what its tests miss. For this range
  it did so after the parts were accepted, and before the landing:
  23 changes of the hold's code, each built with GCC and with Clang
  and run by the host tests; and 15 changes of the judges' and the
  image checker's new rules, each run by their self-tests and
  mutation tests. Ten were not caught: three of the code, four of the
  judges' rules, and three of the image checker's. Each of those
  became a case that the sub-agent wrote and the owner session read,
  and each case fails under its change.
- **The checks.** The parts' checks ran in the sub-agent's clone, one
  QEMU run at a time, among them five runs of each new row alone. The
  range's commits are checked from clean clones, at scratch commits of
  the same trees, each check alone on the workstation. Each commit's
  message gives them.
- **The limit.** Before the work began, the owner session set the
  sub-agent's stops, among them 150 counted lines of the monitor and 600
  of test tools. The design's estimates passed them, and the numbers
  went to the responsible human before any line past them was written.
  He set the limits at 180 and 1,600 counted lines on 2026-12-18. The
  commits that first pass the old limits state the new ones in their
  messages.
- **The held results.** Nothing of them is in this range, and no
  sub-agent that worked on it had them.

| Work | Made by | Under |
| --- | --- | --- |
| The range's design | A sub-agent, reading the tree read-only; read whole by the owner session, which decided its choices | The responsible human's direction to fix S-06 (2026-12-18) |
| The hold, its host test, the image checker's rule, the switches, the rows, and their judges' rules | The design's sub-agent, in four parts; every line read by the owner session | The design |
| The claim ledger's pins, and their notes' sentences | The design's sub-agent, from its drafts; every sentence read by the owner session | The claim ledger's rule for a pinned file |
| The review round | A further sub-agent on `gpt-6.2-sol` at `max`, with its long-context tier, read-only, one round | The project's rule of one review round |
| The review's fixes | The design's sub-agent; every line read by the owner session | The review round's answers |
| The owner's mutations, and the cases for what they found | The owner session; the cases by the design's sub-agent, every line read by the owner session | The project's rule that the owner session mutates a sub-agent's new rules |
| The README's and the guide's words, and item 212 | The owner session, from the sub-agent's drafts | The design |
| The commit messages | The sub-agent's drafts, corrected by the owner session | The design |
| The range's composition, and this section | The owner session | The responsible human's direction to fix S-06 |
| Every sign-off, every re-set limit, and every push to the public repository | The responsible human alone | Each his own act |

No AI system accepted a result, re-set a limit, changed the claim's
words, added a `Signed-off-by`, or pushed.

## 42. After the release: M22's plan, the characterization, the qualification, and the specifications

This section covers the plan of M22, the formalization, of 2026-12-19,
with the commit of planning lines that recorded its acceptance, and the
work that followed it, M22-2: the characterization (the layer table and
the inventory), the qualification of the candidate routes and tools, and
the drafting of the specifications. The qualification is scratch,
outside the project's repositories, and evidence for no claim (the
plan's rule 9); the characterization is scratch until it runs again at
the baseline (its section 4.6); and the specifications are proposed at a
commit of their own, frozen by hash, with the responsible human their
reviewer of record. Two owner sessions made them, one after the other,
each on `claude-opus-5.5`: the first the plan, its commits, the layer
table, and the qualification until its third probe had run as frozen;
the second the rest of M22-2 and this section. The sub-agents that
drafted, designed, ran probes, or wrote tools and scripts ran on
`claude-opus-5.5`, and so did the plan's readers but one, which ran on
`gpt-6.3-astra`; the reviewers and the specifications' second reader are
named below. Each sub-agent worked under a brief that named what it
might read, and wrote only in scratch. None had the board, and nothing
ran on one.

- **The plan.** Three read-only sub-agents read for it, each into one
  notes file, on a detached copy of the public line: the work's
  definition in the accepted pages, and the targets in the tree (each on
  `claude-opus-5.5`); and the tools, with their projects' public pages
  (on `gpt-6.3-astra`). A drafting sub-agent on `claude-opus-5.5` wrote
  the page from the notes and the owner session's ten defaults for the
  draft; the owner session read it whole, and revised it in three places.
  The owner session checked each of the page's 100 quotations, character
  for character, against the public `main` and one fetched opam entry,
  and wrote the plan's index and navigation entries, its glossary row,
  and its roadmap lines. Nothing was built or run for the plan.
- **The plan's review.** One review round read the draft: a further
  sub-agent on `gpt-6.3-astra` at `max`, with its long-context tier,
  read-only. It reported 18 findings: two blockers, nine major, six minor,
  and one nit. The owner session checked each premise in the tree, and
  took all 18. The blockers: the contract and relation theorems alone did
  not establish S3-C.4's relational target, so the word "refinement" now
  applies only where a corollary that states that target closes for the
  function; and builds of four images could not give the inventory of
  the C, which now lists every compile context of the unit. The page did
  not go back to the reviewer. Its first draft proposed a soft limit of
  950 lines; the answers brought the page to 1,028, and its Q13 to 1,050,
  which the responsible human's sign-off set. He signed off the plan, and
  later the commit of planning lines that recorded its acceptance, which
  the first owner session made.
- **The layer table.** A read-only sub-agent classified 47 files, 30,273
  lines of C and assembly, by layer: each file, and each file that mixes
  layers by its functions (M22-R2, Q8). The owner session answered it.
- **The qualification.** Four sub-agents, one after the other, each
  from the files of the one before, designed it, ran its probes, and
  wrote their reports and its report. They tried each candidate route
  for stage 2 on its controls and the open-tooling scorecard, under the
  plan's rule 5, and the pinned `sail-riscv` release's Rocq output on the
  project's locked Rocq for stage 3; and they recorded each route's
  verdicts, each tool's pins and licence, and the measured rates. On the
  workstation they did text work alone. The builds and probes ran in
  containers of their own on two other hosts, from sources that the owner
  session fetched and pinned by digest, with no network while anything
  built or ran. The owner session accepted the design with its choices,
  read each probe's report against its records, and, on the responsible
  human's word, ran one probe's case again on the faster of the two
  hosts, in a longer time box. Two questions went to him as the plan's
  stop 5, and he answered both: the instruction-set model's undefined
  functions became named premises, by a tool that the qualification's
  sub-agents wrote and qualified first; and, when the method that the
  qualification froze did not close its known-pass cases over that
  model, stage 3 left M22. He re-set M22-2's time bound, Q12, from ten
  active days to thirteen. No route was chosen.
- **The succession plan for Cerberus.** The qualification found that no
  route that uses Cerberus could be qualified until a succession plan for
  it was adopted, and the owner session drafted one. On the responsible
  human's request, one read-only review of the question and its draft
  ran: a further sub-agent on `gpt-6.3-astra` at `max`, with its
  long-context tier. It reported eight findings: one blocker, five major,
  and two minor. The owner session checked each against the tree, took
  all eight, and withdrew its first recommendation. He adopted the
  revised plan.
- **The inventory.** A sub-agent designed it, wrote its scripts, and,
  for the specifications' drafter, a fact sheet of the targets'
  declarations, types, and layouts. The owner session read every line,
  and ran the scripts on one of the two hosts, in the evaluator's image,
  by a driver of its own. Three runs: the first stopped in its build on
  a defect of the inventory's own build step; the second left out six
  host tests, and gave each compile an identity that followed the run's
  directory. The sub-agent fixed both and a third defect, with a case for
  each; the owner session tried twelve changes of its own to the fixes,
  and the two that the cases did not catch became cases too. The third
  run was complete for what stage 2 needs: the 352 images of the plain
  monitor that link the decision functions' unit, its 290 compiles for
  them, for the host tests, and for the verifier, with their distinct
  contexts, and the C constructs of the three stage-2 targets. The
  CHERI-aware monitor's compiles were listed and not captured, and the
  inventory of the four ELFs for stage 3 ended uncollected when stage 3
  left M22. The owner session checked the inventory's findings on the raw
  files.
- **The specifications.** A drafting sub-agent that never opened the
  targets' source wrote them under the plan's D22, from the plans, the
  M16 and M18 designs, security model v1, M8's specifications, and the
  claim. It read the models for the relations' targets, and no clause of
  a contract rests on them. Two exceptions are recorded: the fact sheet;
  and eight facts about the C, which the owner session gave it without
  the C's text after stop 4, below, and which the project's internal
  records keep. One review round read the frozen draft against its
  sources alone, never the C: a further sub-agent on `gpt-6.3-astra` at
  `max`, with its long-context tier, read-only. It reported 16 findings:
  three blockers, nine major, and four minor. The owner session checked
  each, and took all 16. A second reader, a sub-agent on
  `claude-opus-5.5` that had drafted none of the page, compared each
  marked statement with the C's contract comments and callers, in three
  passes. Its first found four disagreements, and its second a further
  case of one; the owner session confirmed them in the tree, and put them
  to the responsible human as the plan's stop 4. On his answer, the
  specifications follow the C on check 2 and on the staleness, where it
  departs from a sentence of the M18 design's 4.4, whose text is
  unchanged. The drafter revised the page, and the second reader's third
  pass found each of its twenty marks to agree, and each of the eight
  facts to hold, at the tree that it read. The page's soft limit was 700
  lines; when the revision's projection passed it, the number went to him
  before any line past it was written, and he re-set it to 800. The page
  has 743 lines.
- **This section.** The owner session wrote it from the two sessions'
  logs of events and usage, the plan's records, and the commits'
  trailers. One review round reviewed its draft, with the
  specifications' index and navigation entries, but not the
  specifications page, which it read for the index alone: a further
  sub-agent on `gpt-6.2-sol` at `max`, with its long-context tier,
  read-only, given a clean clone of the scratch commits and none of the
  owner session's notes. It reported 11 findings: three major and eight
  minor. The owner session checked each against the tree and the
  records, took all 11, and made the fixes. It did not go back to the
  reviewer.
- **The held results.** Nothing of them is in these pages, and no
  sub-agent that worked on them had them.

| Work | Made by | Under |
| --- | --- | --- |
| The plan's readings | Three sub-agents, read-only, two on `claude-opus-5.5` and one on `gpt-6.3-astra` | Plan revision S3-F |
| The plan | Drafted by a sub-agent from the readings and the owner session's defaults; read and revised by the owner session, which checked its quotations | Plan revision S3-F |
| The plan's planning lines, and those that recorded its acceptance | The owner session | Plan revision S3-F, and the sign-off |
| The plan's review | A further sub-agent on `gpt-6.3-astra` at `max`, with its long-context tier, read-only, one round | The project's rule of one review round |
| The answers to the plan's review, and the fixes | The owner session | The project's rule of one review round |
| The layer table | A sub-agent, read-only; answered by the owner session | M22-2, Q8 |
| The qualification's design, probes, tool, and reports | Four sub-agents in turn; their builds and probes on two other hosts; each report read by the owner session against its records | M22-2: Q4, Q6, and rule 5 |
| The succession plan for Cerberus, and its review | Drafted by the owner session; reviewed once by a further sub-agent on `gpt-6.3-astra`, read-only; revised by the owner session | M22-2, and the responsible human's request for the review |
| The inventory, its scripts, and the fact sheet | A sub-agent; every line read by the owner session, which ran the scripts on another host and tried changes of its own to their fixes | M22-2, M22-R3 |
| The specifications | A drafting sub-agent that never opened the targets' source; two recorded exceptions, the fact sheet and the owner session's eight facts after stop 4 | M22-2, under D22 |
| The specifications' review | A further sub-agent on `gpt-6.3-astra` at `max`, with its long-context tier, read-only, one round | The project's rule of one review round |
| The second reading | A sub-agent on `claude-opus-5.5` that drafted none of the page, in three passes | The plan's section 4.5 |
| This section, the specifications' index and navigation entries, and the answers to their review | The owner session | M22-3 |
| Their review | A further sub-agent on `gpt-6.2-sol` at `max`, with its long-context tier, read-only, one round | The project's rule of one review round |
| Every sign-off, every answer at a stop, every re-set limit, and every push to the public repository | The responsible human alone | Each his own act |

No AI system accepted a result, chose a route, re-set a limit, changed
the claim's words, added a `Signed-off-by`, or pushed.

## 43. After the release: M22's design, the verifier's plans, and `verify` without CN

This section covers M22's design (`d45966bf`), which was signed after
section 42's commit; the maintenance plan for the verifier's inputs and
its four revisions, with the commits of planning lines between them; the
tool lock's refresh of 2026-12-28; and the change that takes CN out of
`./mvp/mvp verify`. Three owner sessions made them, one after the other.
The first began on `claude-opus-5.5` and went on, from the design's
revision, on `gpt-6.3-astra`. The second ran on `gpt-6.3-astra`, and the
third on `claude-opus-5.6`, each as the responsible human selected.
Every reviewer below was a separate sub-agent, read-only, in one round.
Nothing here ran on a board.

- **M22's design.** A sub-agent on `claude-opus-5.5` drafted it. Its
  reviewer, on `gpt-6.3-astra`, reported 26 findings: four blockers, 18
  major, and four minor. The owner session took all 26 and finished the
  page.
- **The verifier's plan and Revisions 1 to 3.** The second owner session
  drafted all four pages itself, on `gpt-6.3-astra`. Each had its own
  reviewer on `claude-opus-5.6`, who reported 17, 7, 11, and 13 points.
  The owner session answered each. A further sub-agent, on
  `claude-fable-5.2`, gave advice at the assessments' stops. It reviewed
  nothing and decided nothing.
- **The assessments under them** were scratch, by programs that the
  owner session wrote and ran on the workstation. Where the terms of a
  text were in doubt, those programs alone read it, and no model was
  given it.
- **Revision 4.** The responsible human chose, among three courses that
  the third owner session put to him, to take the remaining tools on
  their declared licences. That session then drafted the revision. Its
  reviewer, on `gpt-6.3-astra`, reported 12 findings: two blockers,
  seven major, and three minor. The owner session took all 12, and wrote
  the page again.
- **The tool lock's refresh.** Mechanical work by the lock's own tools,
  with the lines that record it, on his direction. It had no reviewer.
- **`verify` without CN.** The third owner session wrote the change, its
  test cases, and the pages' words. The reviewer, on `gpt-6.2-sol`,
  reported 11 findings: one blocker, seven major, and three minor. The
  owner session took all 11, two of them in part, and wrote the fixes.
  It then changed the rules of the Python tools and of `verify.sh` one at
  a time in a copy, 59 changes, to see that a self-test notices each. One
  was not noticed at first, and got a case. The refusals of the image's
  recipe and of the image lookup were tried in containers, beside the
  trial builds.
- **This section.** The third owner session wrote it from the sessions'
  logs of events, the plans' records, and the commits' trailers. The
  change's reviewer read an earlier version of it, with the change.

| Work | Made by | Under |
| --- | --- | --- |
| M22's design | Drafted by a sub-agent on `claude-opus-5.5`; revised by the owner session on `gpt-6.3-astra` | The M22 plan |
| Its review | A sub-agent on `gpt-6.3-astra` | The project's rule of one review round |
| The verifier's plan, Revisions 1 to 3, and the planning lines | The owner session, on `gpt-6.3-astra` | Plan revision S3-F, and the responsible human's directions |
| Their four reviews | Four sub-agents on `claude-opus-5.6` | The project's rule of one review round |
| Revision 4, the lock's refresh, and `verify` without CN | The owner session, on `claude-opus-5.6` | The responsible human's decision and direction of 2026-12-28 |
| The reviews of Revision 4 and of the change | Two sub-agents, on `gpt-6.3-astra` and `gpt-6.2-sol` | The project's rule of one review round |
| The choice among the three courses, every sign-off, every answer at a stop, and every push to the public repository | The responsible human alone | Each his own act |

No AI system accepted a result or a licence, re-set a limit, changed the
claim's words, added a `Signed-off-by`, or pushed.
