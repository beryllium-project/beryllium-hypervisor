<!-- SPDX-License-Identifier: GPL-3.0-only -->
<!-- Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com> -->

# Security policy

## What this repository is

Beryllium is a research security monitor for RISC-V. This repository is
MVP 1.0's clean repository: the selected tree of MVP 1.0 release candidate
4, with the adaptations and the fixes after two reviews that `RELEASE.md`
records, released as MVP 1.0 at the tag `mvp-1.0`. Its `main` is the
development line after that tag, and later releases are made on it. It is
research software, not a product. What the project claims is on five
pages, each about the exact artifacts and records that it names, and each
read with its required limit: [`mvp/docs/claim.md`](mvp/docs/claim.md),
MVP 1.0's claim, and, for the results accepted after it,
[`claim-boundary.md`](mvp/docs/claim-boundary.md),
[`claim-device.md`](mvp/docs/claim-device.md),
[`claim-mappings.md`](mvp/docs/claim-mappings.md), and
[`claim-restart.md`](mvp/docs/claim-restart.md). The
[claim ledger](mvp/docs/claim-ledger.md) has each claim's rows, and
those about the abstract models. Nothing else in this repository is a
security claim: every other property is unproved, untested, or out of
scope, as the ledger records. Do not run it to protect anything.

## Supported versions

"Supported" here means that a report against the version is received,
answered, and, where it shows a defect, fixed in a later commit of this
repository. It does not mean that the version is fit to protect anything.

| Version | Supported |
| --- | --- |
| MVP 1.0: the tag `mvp-1.0` | Yes |
| `main`, the development line after MVP 1.0, with the CHERI platform work, and each release made on it, by its tag (`mvp-2.0` and after) | Yes |
| MVP 1.0 release candidates 1 to 3, the earlier review snapshots, and anything older | No |

## Reporting a security issue

Report a security issue as an ordinary issue on this repository.
Beryllium is a research project: nothing in it is meant to be deployed,
and an open report lets others check the claims too, above all a report
that shows a claim of one of those five pages to be false. If you would
rather tell the responsible human first, write to James Morris
(`jmorris@namei.org`) with "Beryllium security" in the subject; that
e-mail is not encrypted, and the project publishes no key for it. This
repository's private vulnerability reporting on GitHub may also be used,
where the repository enables it.

Please include:

- the exact commit (`git rev-parse HEAD`), the files and lines, and how to
  reproduce (QEMU through `./mvp/mvp check` where possible; the board is
  not available to reporters);
- which claim or non-claim of the ledger the issue bears on, if any, and
  whether it is a defect of the monitor (`mvp/src/`), of a tool or checker,
  of a document, or of the evidence;
- whether the finding was made by a person, by a tool, or with AI
  assistance (the project discloses its own; see
  [`mvp/docs/ai-assistance.md`](mvp/docs/ai-assistance.md)).

## What to expect

Reports are read by the responsible human, who answers each one. For a
report sent to him privately, he agrees a disclosure date with its
reporter and publishes the report with its fix, normally together and
soon, since nothing should depend on this software. A fix lands as a new
commit of this repository, with its tests, and is published only once
the responsible human has reviewed and approved that exact commit
(`LLM_POLICY_ALIGNMENT.md`). There is no CVE assignment, advisory
service, or fixed schedule. A report that changes what the project may
claim is recorded against the claim ledger's rows.
