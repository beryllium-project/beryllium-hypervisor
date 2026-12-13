<!-- SPDX-License-Identifier: GPL-3.0-only -->
<!-- Copyright (C) 2026 James Morris <jmorris@namei.org> -->

# The CHERI check at the M18 candidate's gates

[`summary.txt`](summary.txt) is the summary that
`mvp/tools/cheri-check.sh` wrote when it ran among the M18 candidate's
ten gates, from 03:44:42Z to 04:10:48Z on 2026-12-13: after the eight
whose record is
[`../20261213-m18-candidate/`](../20261213-m18-candidate/), and before
`verify`
([`../20261213-verify-m18-candidate/`](../20261213-verify-m18-candidate/README.md)).
The M18 design's 7.3 keeps the check among the candidate's gates,
unchanged.
- **Where it ran.** A clean local clone, of its own, at commit
  `2b39617e9c9356b78dc08e6081b19872b37393a8`, before that commit was
  signed off. Its tree is `8a3e3456153eef81ed03a1d1db1a5aa0e7cd749d`,
  the candidate's tree, which a sign-off on the same `main` keeps.
- **The CHERI stack.** It is outside the MVP's tool lock. The check used
  the stack built in the CHERI research repository, by path, with
  `cheri/pins.txt` as its lock. The stack root's absolute path is
  written `<stack-root>`; nothing else in the summary is changed.

The check passed all three parts (`BE_MVP_CHERI_CHECK: PASS`,
1566 s):
1. **The CHERI-aware monitor with the CHERI Linux guests.**
   - The 24 checks of `make check` that the variant runs.
   - The guests' build against `mvp/guest/cheri-pins.txt`, and the
     firmware's pin.
   - 56 QEMU runs in 61 attempts, the CHERI rules' 94 capture
     mutations, and six sessions.
2. **The plain variant.** Its 246 boot images equal, byte for byte, a
   second build of the same commit in another directory, which is the
   check's reference on the development line. No earlier record of the
   gates has the candidate's build inputs, so the check compared none
   (`records=none`). The 246 digests are also those of the same images
   in the gates' record beside this one (`host/images.sha256` there),
   which a separate build made.
3. **The CHERI-aware monitor with the Linux guests.** The image check,
   50 QEMU runs in 58 attempts, ten capture mutations, and six sessions.

Every refused attempt is a run that the emulator's firmware booted on a
VS-domain hart, repeated as since M0.

The restart and the notification are off for the CHERI variant, and
`restart` is not among its scenarios (the M18 design's 4.18): its
`check` builds no `restart` image, and the CHERI guest's build compiles
none of the management module's new calls. The CHERI variant is built
without M11's boundary, since its emulated platform has another
firmware. The CHERI work runs on CHERI v0.9.3 under emulation. None of
it is evidence for MVP 1.0's claim
([`mvp/docs/claim.md`](../../docs/claim.md)), for the M11 candidate's
([`mvp/docs/claim-boundary.md`](../../docs/claim-boundary.md)), for the
M15 candidate's
([`mvp/docs/claim-device.md`](../../docs/claim-device.md)), for the
M16 candidate's
([`mvp/docs/claim-mappings.md`](../../docs/claim-mappings.md)), or for
the M18 candidate's
([`mvp/docs/claim-restart.md`](../../docs/claim-restart.md)).
