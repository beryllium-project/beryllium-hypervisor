<!-- SPDX-License-Identifier: GPL-3.0-only -->
<!-- Copyright (C) 2026 James Morris <jmorris@namei.org> -->

# The verifier at the M15 candidate's gates

The records of `./mvp/mvp verify`, the last of the M15 candidate's nine
gates to run. The M15 design's 7.2 has it run there with every suite,
on the litmus record and the target digests as the candidate's commit
derives them.
- **Where it ran.** On the workstation `l1`, in a clean local clone at
  commit `4a0bf3ba43b41dc496026b23d7f6503e4dc210ae`, before that commit
  was signed off. Its tree is
  `c1ab1ee8774270d632934961ba7e092bebb112a1`, the candidate's tree,
  which a sign-off on the same `main` keeps.
- **When.** From 19:59:57Z on 2026-12-03 to 01:32:40Z on 2026-12-04
  (`wall_seconds=19963`).
- **The image.** The verifier image
  `localhost/beryllium-mvp-verifier:ce7ca11cb755-b71721530f48-36eaf6d2362b`,
  which the host held. The clone's package and source caches were copies
  of the host's earlier ones, and each file in them was admitted by its
  SHA-256 in the closure.
- **The specification.** Revision 1, whose frozen copy is
  `mvp/verify/specification-93a8d136.md` (SHA-256 `aeb75682…`).
- **The target digests and the litmus record.** The candidate's commit
  wrote both at `11c681b2`, the signed tip of M15-3's second range,
  whose monitor sources, build rules, and guest are the candidate's
  (`mvp/README.md`, item 153). The litmus record was written from the
  build of a clone at this run's own path, so the summary's `elf_files`
  field reads `equal`.

A verifier run is evidence of these tools on these bytes, never a proof
of the whole monitor. WP and CN remain OPEN, and CBMC's results are
bounded model checks. None of it is about the device path: stage 1's
theorems are not asserted of `io-service`'s images, and no arm runs on
the unit's handoff, route, or stop (the M15 design's 6.5, condition 3,
and the limit of `mvp/docs/claim-device.md`).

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
| sequences | PASS `elfs=2 symbols=55 lines=206 elf_files=equal` |
| digests | PASS `files=13` |
| token-equal | PASS `tokens=686`, range `204-327` |
| qualify | PASS `arms=9 qualified=6` |
| litmus | PASS `premises=5 never=5` |
| WP | OPEN `goals=134 proved=130 rounds=1 killed=18` |
| CN | OPEN `goals=55 proved=5 killed=1 unobservable=1` |
| CBMC Leaf A | SUCCESSFUL `properties=336 killed=22 unobservable=1 contract-findings=1 unwind=4` |
| The ring | OPEN `properties=14931 checked=13547 open=1384 killed=22 unobservable=1 harness-findings=1` |

The list of solver runs at or near their time limit:
`runs=4419 near=0 crossed=264`.

**Comparison with the last record in this tree**,
[`20261118-verify-m11-candidate/`](../20261118-verify-m11-candidate/README.md),
with the same run metadata set aside as the release's README sets aside:
Every suite's verdict and count equals that record's. Once the metadata
are set aside, 26 of the 32 files equal that record's, 12 of them byte
for byte, and six differ:
- **`verify.txt`:** the `elf_files` field (`equal` here, path-dependent
  there), and the list of runs at their limit, 264 where it had 263.
- **`litmus.txt`:** the digests of the litmus record and of L1, which
  the candidate's commit wrote again. Each test's result and its states
  are that record's.
- **`qualification.txt` and `.json`:** one goal of the WP
  qualification's `wrong-implementation` case is recorded as a timeout,
  at the 120 s limit, where it was recorded as failed. The case is
  unproved either way, as it must be.
- **Leaf A's `wp/vacuity.txt`:** the one open goal of the case
  `vacuity-ensures` is recorded as a timeout, where it was recorded as
  failed. The case is unproved either way, as it must be.
- **Leaf A's `wp/mutants.txt`:** mutant m14 is killed by the same two
  goals and by a third, `D_place_here`, at its limit; that is the one
  run more in the list.

No verdict and no suite's count changes. Each difference but the digests
is a prover run that ends at its time limit in one record and inside it
in the other.

**Comparison with M15-3g's run**, the last on this host before this one
(2026-12-01 to 2026-12-02), at a scratch commit over the signed
`11c681b2` with the same records derived in place. Its record is not in
this tree; the evidence record, `planning/mvp-m15-evidence.md`,
describes it. Against it, with the same metadata set aside, 26 of the 32
files are equal, 12 of them byte for byte, and six differ, the same six
files:
- **`verify.txt`:** the list of runs at their limit, 264 where it had
  265.
- **`litmus.txt`:** the digest of the litmus record, which names this
  build's two ELF files.
- **`qualification.txt` and `.json`, and Leaf A's `wp/vacuity.txt`:**
  the same two goals as above, each a timeout here and failed there.
- **Leaf A's `wp/mutants.txt`:** three mutants, each killed in both
  runs. m14 gains its third goal at the limit. One goal of m16, `D_E7`,
  is recorded as failed, where it was a timeout. m17 is killed by
  `D_gpa_here` alone, at its limit, where `D_place_here` was at its
  limit too. Those three account for the list: one run more at its
  limit, and two fewer.

No verdict and no suite's count changes.
