<!-- SPDX-License-Identifier: GPL-3.0-only -->
<!-- Copyright (C) 2026 James Morris <jmorris@namei.org> -->

# The verifier at the M16 candidate's gates

The records of `./mvp/mvp verify`, the last of the M16 candidate's ten
gates to run. The M16 design's 7.2 has it run there with every suite,
on the litmus record and the target digests as the candidate's commit
derives them, and its 7.3 has the litmus suite gain the tests that
M16-3e wrote.
- **Where it ran.** On the workstation `l1`, in a clean local clone at
  commit `d1ad6791fd3fb180d22cb7414c05fd194c458488`, before that commit
  was signed off. Its tree is
  `c1807c6801ce1fb66ee7d523e47e2e7934cf9481`, the candidate's tree,
  which a sign-off on the same `main` keeps.
- **When.** From 11:56:47Z to 17:27:54Z on 2026-12-07
  (`wall_seconds=19867`).
- **The image.** The verifier image
  `localhost/beryllium-mvp-verifier:ce7ca11cb755-b71721530f48-36eaf6d2362b`,
  which the host held. The clone's package and source caches were copies
  of the host's earlier ones, and each file in them was admitted by its
  SHA-256 in the closure.
- **The specification.** Revision 1, whose frozen copy is
  `mvp/verify/specification-93a8d136.md` (SHA-256 `aeb75682…`).
- **The target digests and the litmus record.** The candidate's commit
  wrote both at `5416822e`, the signed tip of M16-3's second range,
  whose monitor sources, build rules, and guest are the candidate's
  (`mvp/README.md`, item 173). The litmus record gains `remap`'s set:
  its two monitors' ELF files and 34 symbols, each with its excerpt; no
  symbol of the earlier set moved. The record was written from the
  build of a clone at this run's own path, so the summary's `elf_files`
  field reads `equal`.

A verifier run is evidence of these tools on these bytes, never a proof
of the whole monitor. WP and CN remain OPEN, and CBMC's results are
bounded model checks. Of the mapping protocol, the verifier checks
`remap`'s compiled sequences against the litmus record, and runs the
litmus tests on them: M1 to M5, each expected `Never`, with their
twelve controls, each expected `Sometimes`. The protocol's proof is
about an abstract model, which `./be model-check` checks, and no arm of
WP, CN, or CBMC runs on its code (the limit of
`mvp/docs/claim-mappings.md`).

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
| token-equal | PASS `tokens=686`, range `204-327` |
| qualify | PASS `arms=9 qualified=6` |
| litmus | PASS `premises=9 controls=12 never=10 sometimes=12` |
| WP | OPEN `goals=134 proved=130 rounds=1 killed=18` |
| CN | OPEN `goals=55 proved=5 killed=1 unobservable=1` |
| CBMC Leaf A | SUCCESSFUL `properties=336 killed=22 unobservable=1 contract-findings=1 unwind=4` |
| The ring | OPEN `properties=14931 checked=13547 open=1384 killed=22 unobservable=1 harness-findings=1` |

The list of solver runs at or near their time limit:
`runs=4436 near=0 crossed=265`.

**Comparison with the last record in this tree**,
[`20261204-verify-m15-candidate/`](../20261204-verify-m15-candidate/README.md),
with the same run metadata set aside as the release's README sets aside:
every suite's verdict equals that record's. Once the metadata are set
aside, 26 of the 32 files equal that record's, 12 of them byte for
byte, and six differ:
- **`verify.txt`:** the sequences suite's line, `elfs=4 symbols=89
  lines=308`, where it had `elfs=2 symbols=55 lines=206`: the record
  gains `remap`'s two ELF files and their 34 symbols. The litmus
  suite's line, `premises=9 controls=12 never=10 sometimes=12`, where
  it had `premises=5 never=5`. And the list of runs at their limit:
  4,436 runs where it had 4,419 (the 17 new tests, each one run of
  `herd7`), and 265 past it where it had 264.
- **`litmus.txt`:** its first line, which names M16's tests beside
  M8's; the digest of the litmus record, which the candidate's commit
  wrote again; and the 17 new tests' lines. The lines of L1 to L5 are
  that record's.
- **`qualification.txt` and `.json`:** one goal of the WP
  qualification's `wrong-implementation` case is recorded as failed,
  where it was recorded as a timeout, at the 120 s limit. The case is
  unproved either way, as it must be.
- **Leaf A's `wp/vacuity.txt`:** the one open goal of the case
  `vacuity-ensures` is recorded as failed, where it was recorded as a
  timeout. The case is unproved either way, as it must be.
- **Leaf A's `wp/mutants.txt`:** one goal of mutant m16, `D_E7`, is
  recorded as a timeout, where it was recorded as failed. m16 is killed
  either way. That is the one run more past its limit.

No verdict changes. The counts that change are the sequences check's
and the litmus suite's, by `remap`'s symbols and tests, and the list's.
Each other difference but the digests is a prover run that ends at its
time limit in one record and inside it in the other.

**Comparison with M16-3c's run**, the last on this host before this
one (2026-12-04 to 2026-12-05), at the end of M16-3c, on a scratch
commit with the records derived in place. Its record is not in this
tree; the evidence record, `planning/mvp-m16-evidence.md`, describes
it. Against it, with the same metadata set aside, 27 of the 32 files
are equal, 12 of them byte for byte, and five differ:
- **`verify.txt`:** the sequences check's line and the litmus suite's,
  as above, since that run's records held neither `remap`'s symbols nor
  its tests; and the list's runs, 4,436 where it had 4,419. The list
  holds 265 runs past their limit in both.
- **`litmus.txt`:** as above.
- **`qualification.txt` and `.json`:** the same goal as above, failed
  here and a timeout there.
- **Leaf A's `wp/mutants.txt`:** two mutants, each killed in both
  runs. m14 gains a third goal at its limit, `D_place_here`, and m17 is
  killed by `D_gpa_here` alone, where `D_place_here` was at its limit
  too. Those two leave the list's count as it was.

No verdict changes.
