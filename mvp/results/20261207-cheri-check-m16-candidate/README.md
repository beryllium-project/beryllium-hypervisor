<!-- SPDX-License-Identifier: GPL-3.0-only -->
<!-- Copyright (C) 2026 James Morris <jmorris@namei.org> -->

# The CHERI check at the M16 candidate's gates

[`summary.txt`](summary.txt) is the summary that
`mvp/tools/cheri-check.sh` wrote when it ran among the M16 candidate's
ten gates, from 11:31:03Z to 11:56:47Z on 2026-12-07: after the eight
whose record is
[`../20261207-m16-candidate/`](../20261207-m16-candidate/), and before
`verify`
([`../20261207-verify-m16-candidate/`](../20261207-verify-m16-candidate/README.md)).
The M16 design's 7.3 keeps the check among the candidate's gates,
unchanged.
- **Where it ran.** A clean local clone, of its own, at commit
  `d1ad6791fd3fb180d22cb7414c05fd194c458488`, before that commit was
  signed off. Its tree is `c1807c6801ce1fb66ee7d523e47e2e7934cf9481`,
  the candidate's tree, which a sign-off on the same `main` keeps.
- **The CHERI stack.** It is outside the MVP's tool lock. The check used
  the stack built in the CHERI research repository, by path, with
  `cheri/pins.txt` as its lock. The stack root's absolute path is
  written `<stack-root>`; nothing else in the summary is changed.

The check passed all three parts (`BE_MVP_CHERI_CHECK: PASS`,
1544 s):
1. **The CHERI-aware monitor with the CHERI Linux guests.**
   - The 24 checks of `make check` that the variant runs.
   - The guests' build against `mvp/guest/cheri-pins.txt`, and the
     firmware's pin.
   - 56 QEMU runs in 68 attempts, the CHERI rules' 94 capture
     mutations, and six sessions.
2. **The plain variant.** Its 234 boot images equal, byte for byte, a
   second build of the same commit in another directory, which is the
   check's reference on the development line. No earlier record of the
   gates has the candidate's build inputs, so the check compared none
   (`records=none`). The 234 digests are also those of the same images
   in the gates' record beside this one (`host/images.sha256` there),
   which a separate build made.
3. **The CHERI-aware monitor with the Linux guests.** The image check,
   50 QEMU runs in 57 attempts, ten capture mutations, and six sessions.

Every refused attempt is a run that the emulator's firmware booted on a
VS-domain hart, repeated as since M0.

The mapping protocol is off for the CHERI variant, and `remap` is not
among its scenarios (the M16 design's 4.19); its guest is byte for
byte the one that the M15 candidate's check built (the design's 4.10).
The CHERI variant is built without M11's boundary, since its emulated
platform has another firmware. The CHERI work runs on CHERI v0.9.3
under emulation. None of it is evidence for MVP 1.0's claim
([`mvp/docs/claim.md`](../../docs/claim.md)), for the M11 candidate's
([`mvp/docs/claim-boundary.md`](../../docs/claim-boundary.md)), for the
M15 candidate's
([`mvp/docs/claim-device.md`](../../docs/claim-device.md)), or for the
M16 candidate's
([`mvp/docs/claim-mappings.md`](../../docs/claim-mappings.md)).
