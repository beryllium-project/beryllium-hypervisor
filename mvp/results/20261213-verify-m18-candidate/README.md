<!-- SPDX-License-Identifier: GPL-3.0-only -->
<!-- Copyright (C) 2026 James Morris <jmorris@namei.org> -->

# The verifier at the M18 candidate's gates

The records of `./mvp/mvp verify`, the last of the M18 candidate's ten
gates to run. The M18 design's 7.2 (point 4) and 7.3 have it run there
with every suite, on the target digests and the litmus record as the
candidate's commit derives them.
- **Where it ran.** On the workstation `l1`, in a clean local clone at
  commit `2b39617e9c9356b78dc08e6081b19872b37393a8`, before that commit
  was signed off. Its tree is
  `8a3e3456153eef81ed03a1d1db1a5aa0e7cd749d`, the candidate's tree,
  which a sign-off on the same `main` keeps.
- **When.** From 04:10:48Z to 09:46:02Z on 2026-12-13
  (`wall_seconds=20114`).
- **The image.** The verifier image
  `localhost/beryllium-mvp-verifier:ce7ca11cb755-b71721530f48-36eaf6d2362b`,
  which the host held. The clone's package and source caches were copies
  of the host's earlier ones, and each file in them was admitted by its
  SHA-256 in the closure.
- **The specification.** Revision 1, whose frozen copy is
  `mvp/verify/specification-93a8d136.md` (SHA-256 `aeb75682…`).
- **The target digests and the litmus record.** The candidate's commit
  wrote both at `28cada46`, the signed tip of the line before M18-4
  (one test row's fix, signed apart so that it could be this target),
  whose monitor sources, build rules, scenarios, and guest are the
  candidate's (`mvp/README.md`, item 194). Of the litmus record's 89
  symbols, one changed its bytes: GCC's `be_mvp_runtime_main`, which
  holds the plain guest's Image size, with its excerpt's lines
  unchanged; and the four ELF files' digests changed, since each
  monitor holds the guest's measurements. Of the thirteen files that
  the target digests pin, `mvp/src/mvp-sbi.c` and `mvp/src/mvp.h`
  changed, under `BE_MVP_RESTART` (M18-3). The record was written from
  the build of a clone at this run's own path, so the summary's
  `elf_files` field reads `equal`.

A verifier run is evidence of these tools on these bytes, never a proof
of the whole monitor. WP and CN remain OPEN, and CBMC's results are
bounded model checks. It covers the plain monitors' leaves, as
recorded, and says nothing of `restart`'s images, whose guarded code
no accepted proof covers (the M18 design's 7.2): stage 1 is not
asserted of them (the limit of `mvp/docs/claim-restart.md`). The model
of the lifecycle is a proof about an abstract model, which `./be
model-check` checks; no arm of WP, CN, or CBMC runs on the restart's or
the notification's code.

The 32 files have the shape of the release's record,
[`20261108-verify-release/`](../20261108-verify-release/README.md):
- `verify.txt`;
- `qualification.txt` and `.json`;
- `litmus.txt`;
- the six retained records of each Leaf A arm;
- the ring's ten text and JSON records. These hold no raw logs or mutant
  sources, and `defect-room.txt` carries its bounded excerpt.

The two cache paths in `verify.txt` are relative to the checkout, and
nothing else is rewritten. No file holds a home path, IP address, ssh
target, or serial number.

**The suites:**

| Suite | Verdict and counts |
| --- | --- |
| sequences | PASS `elfs=4 symbols=89 lines=308 elf_files=equal` |
| digests | PASS `files=13` |
| token-equal | PASS `tokens=686`, range `264-387` |
| qualify | PASS `arms=9 qualified=6` |
| litmus | PASS `premises=9 controls=12 never=10 sometimes=12` |
| WP | OPEN `goals=134 proved=130 rounds=1 killed=18` |
| CN | OPEN `goals=55 proved=5 killed=1 unobservable=1` |
| CBMC Leaf A | SUCCESSFUL `properties=336 killed=22 unobservable=1 contract-findings=1 unwind=4` |
| The ring | OPEN `properties=14931 checked=13547 open=1384 killed=22 unobservable=1 harness-findings=1` |

The list of solver runs at or near their time limit:
`runs=4436 near=0 crossed=264`.

**Comparison with the last record in this tree**,
[`20261207-verify-m16-candidate/`](../20261207-verify-m16-candidate/README.md),
with the same run metadata set aside as the release's README sets aside:
every suite's verdict equals that record's. Once the metadata are set
aside, 24 of the 32 files equal that record's, 10 of them byte for byte,
and eight differ:
- **`verify.txt`:** the token gate's line, which finds the same 686
  tokens at `mvp/src/mvp-sbi.c:264-387`, where it had `204-327`: M18
  added 60 lines above the leaf in that file, each in a block under
  `BE_MVP_RESTART`. And the list's runs past their limit: 264, where it
  had 265.
- **`litmus.txt`:** the digest of the litmus record, which the
  candidate's commit wrote again, and the digest of L1's test, whose
  cited addresses that commit wrote again. Every test's verdict is that
  record's.
- **Leaf A's `wp/mutants.txt`, `wp/vacuity.txt`, `cn/mutants.txt`,
  `cn/transcription.txt`, and `cbmc/mutants.txt`:** the leaf's line
  numbers in `mvp-sbi.c`, each 60 higher. With those set aside, each
  file equals that record's.
- **Leaf B's `defect-room.txt`:** its nine verdict lines equal that
  record's; the bounded model checker's counterexample, which it
  records as the witness, holds other values.

No verdict changes, and no count but the list's. Two runs of the
bounded model checker on Leaf A's mutants end at their 600 s limit with
one solver, m15's, where that record had two, m17's and m18's; each of
the three mutants is killed by the same properties in both records.

**Comparison with M18-3f's run**, the last on this host before this
one (2026-12-10 to 2026-12-11), at the end of M18-3f, on a scratch
commit with the records derived in place. Its record is not in this
tree; the evidence record, `planning/mvp-m18-evidence.md`, describes
it. Against it, with the same metadata set aside, 25 of the 32 files
are equal, 13 of them byte for byte, and seven differ:
- **`verify.txt`:** the list's runs past their limit, 264 where it had
  265.
- **`litmus.txt`:** the digest of the litmus record, which that run
  derived in place and the candidate's commit wrote again.
- **`qualification.txt` and `.json`:** one goal of the WP
  qualification's `wrong-implementation` case is recorded as failed,
  where it was recorded as a timeout, at the 120 s limit. The case is
  unproved either way, as it must be.
- **Leaf A's `wp/rounds.txt`:** round 0's goal
  `D_inject_vsstatus_rest` has one more part proved (1,088 obligations
  where it had 1,087), its part 13 ending inside its limit here and at
  it there; the goal is open in both, and round 1 proves 130 of 134
  goals in both.
- **Leaf A's `wp/vacuity.txt`:** the one open goal of the cases
  `vacuity-ensures` and `vacuity-ensures+lemma-options` is recorded as
  failed, where it was recorded as a timeout. Each case is unproved
  either way, as it must be.
- **Leaf A's `wp/mutants.txt`:** two mutants, each killed in both
  runs. m14 gains a third goal at its limit, `D_place_here`, and m17 is
  killed by `D_gpa_here` alone, where `D_place_here` was at its limit
  too.

No verdict changes. Those three prover runs (m14's, m17's, and round
0's part 13) leave the list one lower.
