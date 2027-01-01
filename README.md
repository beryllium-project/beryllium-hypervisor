<!-- SPDX-License-Identifier: GPL-3.0-only -->
<!-- Copyright (C) 2026 James Morris <jmorris@namei.org> -->

# Beryllium

Beryllium is an open-source defensive security project for Linux-oriented
systems: a small RISC-V monitor that runs in HS mode and keeps each domain
in its own G-stage (second-stage) address space. Its security properties
are stated as a declarative, default-deny policy in the Type Enforcement
family, checked offline against each scenario's configuration; the monitor
enforces the configuration that check accepted, through the G-stage page
tables, and holds no policy engine. Rich services belong outside the core.

It is a demonstrator for security research, not a workload platform. You
can run it under QEMU, below; "The releases" says what each release adds,
where it ran, and what it does not claim. Each claim is a statement about
the exact artifacts and records that it names, read with its required
limit.

Beryllium is maintained by James Morris, its responsible human: the
person who reviews and decides every plan, result, and release of the
project, and who alone approves what is published. AI systems assist with
the work under that review, as the [AI-assistance disclosure](mvp/docs/ai-assistance.md)
describes. Security reports go to him as [`SECURITY.md`](SECURITY.md)
says, and contributions as [`CONTRIBUTING.md`](CONTRIBUTING.md) says.

## See it run

In a clone of this repository, on an x86_64 Linux host with git, rootless
podman 4 or later, and at least 8 GiB of memory and swap together (tried
on Fedora 44 and 45, Ubuntu 24.04 and 26.04, and Debian 13):

```sh
mvp/tools/try-it.sh
```

The first run builds the monitor, its firmware, and a Linux guest from
pinned public sources: about 7 minutes on eight CPUs, and 6 GB of disk
while it works. It builds them in a container: a Fedora base named by its
digest, with the packages of the project's tool lock, each checked against
its SHA-256. Then it boots two Linux guests under QEMU, each in a VS
domain of its own, over one console. Wait for both shells (`MVPINIT 11
SHELL`). At the start of a line, `~0` or `~1` chooses the guest that you
type to; `exit` in each guest ends the run.

That first scenario, `two-guests`, has no policy. The other two have one,
and show a few accesses that it does not allow:

| Command | What to try in it |
| --- | --- |
| `mvp/tools/try-it.sh te-poc` | Two guests share one page, which one of them may only read. `~0`, then `be-chan write hello`; `~1`, then `be-chan read`. The reader's own write, `be-deny store-shared`, is denied, logged, and delivered to it as a fault. |
| `mvp/tools/try-it.sh anchor` | A Linux host that is not trusted, and a protected guest that has no shell. `~0`, then `be-anchor request 7`, which the protected guest answers; `be-deny load-unmapped`, a read of its secret page, is denied; `be-anchor terminate` ends it, and `exit` ends the run. |

A session is a demonstration, never evidence. The script says at its head
what it needs, fetches, checks, and leaves behind; `--build` stops before
the boot. It also says whether each image and its device tree are, byte
for byte, those of the newest gates' record in the clone.

## The releases

> **This is `main`, the development line after MVP 1.0.** MVP 1.0 is
> the tag `mvp-1.0`, which this README describes. Since then, `main`
> has gained the work below. None of it is evidence for MVP 1.0's
> claim.
>
> **M11, the physical boundary under the monitor**, is the first
> milestone after the release
> ([its plan](planning/mvp-m11-plan.md)). Its candidate is the monitor
> with each of its three harts confined to a physical access profile,
> under a firmware build of the project's own, under emulation. What
> is claimed of it, with the limit that the claim is read with, is
> [`mvp/docs/claim-boundary.md`](mvp/docs/claim-boundary.md); its
> evidence record is
> [`planning/mvp-m11-evidence.md`](planning/mvp-m11-evidence.md); and
> the records of its gates are
> [`mvp/results/20261118-m11-candidate/`](mvp/results/20261118-m11-candidate/rc.txt)
> and, beside it, `20261118-verify-m11-candidate/` and
> `20261118-cheri-check-m11-candidate/`. Under
> [the plan's board addendum](planning/mvp-m11-board-addendum.md),
> the monitor's images then ran on one K3 COM260 board, booted from a
> microSD card: first with the boundary built off, then with it on.
> That is diagnostic evidence from one board, and it is not hardware
> validation: with the boundary on, what M-mode printed is the only
> witness. The claim page has the words for it, with their limit, and
> the records are
> [`mvp/results/20261121-com260-m11b-first/`](mvp/results/20261121-com260-m11b-first/)
> and
> [`mvp/results/20261122-com260-m11b-second/`](mvp/results/20261122-com260-m11b-second/).
> MVP 1.0's images are the tag's: since M11, the MVP's boot prelude
> needs SBI 3.0, where MVP 1.0's asks for SBI 2.0.
>
> **M15, the first device path**, is the third of MVP 2.0's seven
> steps ([its plan](planning/mvp-m15-plan.md)). In one fixed scenario
> under emulation, with the boundary on, one NVMe function is given to
> one VS domain for a whole boot, behind the emulator's IOMMU model.
> What is claimed of it, with the limit that the claim is read with, is
> [`mvp/docs/claim-device.md`](mvp/docs/claim-device.md); its result is
> [`planning/mvp-m15-result.md`](planning/mvp-m15-result.md); its
> evidence record is
> [`planning/mvp-m15-evidence.md`](planning/mvp-m15-evidence.md); and
> the records of its gates are
> [`mvp/results/20261204-m15-candidate/`](mvp/results/20261204-m15-candidate/rc.txt)
> and, beside it, `20261204-verify-m15-candidate/` and
> `20261204-cheri-check-m15-candidate/`. Nothing of it ran on a board,
> and the released images have no device path.
>
> **M16, the mapping and invalidation protocol**, is the fourth of MVP
> 2.0's seven steps ([its plan](planning/mvp-m16-plan.md)). In one
> fixed scenario under emulation, `remap`, with the boundary on, the
> monitor changes the G-stage mappings in force for a VS domain while
> the system runs, one change at a time, among states that are
> declared and sealed with the configuration. What is claimed of it,
> with the limit that the claim is read with, is
> [`mvp/docs/claim-mappings.md`](mvp/docs/claim-mappings.md); its
> evidence record, which holds its result, is
> [`planning/mvp-m16-evidence.md`](planning/mvp-m16-evidence.md); and
> the records of its gates are
> [`mvp/results/20261207-m16-candidate/`](mvp/results/20261207-m16-candidate/rc.txt)
> and, beside it, `20261207-verify-m16-candidate/` and
> `20261207-cheri-check-m16-candidate/`. Nothing of it ran on a board,
> and the released images change no mapping while they run.
>
> **M18, restart, notifications, and a management vocabulary**, is the
> fifth of MVP 2.0's seven steps ([its plan](planning/mvp-m18-plan.md)).
> In one fixed scenario under emulation, `restart`, a VS domain is
> restarted on its own hart, with its kernel Image and device tree as
> measured at launch placed again from a pristine copy, resumed after a
> pause, and notified by another VS domain, each action by a grant or a
> binding sealed with the configuration. What is claimed of it, with the
> limit that the claim is read with, is
> [`mvp/docs/claim-restart.md`](mvp/docs/claim-restart.md); its
> evidence record, which holds its result, is
> [`planning/mvp-m18-evidence.md`](planning/mvp-m18-evidence.md); and
> the records of its gates are
> [`mvp/results/20261213-m18-candidate/`](mvp/results/20261213-m18-candidate/rc.txt)
> and, beside it, `20261213-verify-m18-candidate/` and
> `20261213-cheri-check-m18-candidate/`. Nothing of it ran on a board,
> and the released images restart no VS domain.
>
> **The project's CHERI platform work** came first, from the research
> branch `cheri-platform`: a CHERI-aware variant of the monitor and
> CHERI Linux guests, run on RISC-V CHERI v0.9.3 under emulation, as
> [`planning/cheri-platform.md`](planning/cheri-platform.md) describes.
> When it joined `main`, before M11:
>
> - the plain variant's boot images were MVP 1.0's, byte for byte, and
>   `./mvp/mvp check` passed. The claim ledger pins by SHA-256 seven
>   files that the CHERI variant changes. Its 11 pins of them were
>   refreshed, each with its reason in the ledger, after checks that the
>   plain variant's images, the checkers' judgements of the retained
>   captures, and the generators' outputs were unchanged;
> - the first verification plan's target digests,
>   `mvp/verify/target-digests.txt`, were re-written against the
>   research branch's commit `5980edff`, since the CHERI variant changes
>   two of the files that they cover;
> - release candidate 4's eight gates and the CHERI check passed on the
>   research branch, and `verify`'s verdicts equal those of release
>   candidate 4's record. The records are
>   [`mvp/results/20261109-cheri-integration/`](mvp/results/20261109-cheri-integration/)
>   and, beside it, `20261109-verify-cheri-integration/` and
>   `20261109-cheri-check/`;
> - the CHERI variant's check, `mvp/tools/cheri-check.sh`, needs a
>   CHERI toolchain, a CHERI QEMU with two local changes, and CHERI
>   firmware, which the tools in [`cheri/`](cheri/README.md) build from
>   the pins there. It is one of the M11 candidate's gates.

## MVP 1.0

This repository holds **MVP 1.0 release candidate 4**: the source,
results, and planning record of the project's first minimum viable
product. It was copied byte for byte from the selected tree of the
project's private internal repository and adapted by eight commits so that
its gates run here; `RELEASE.md` records how.

### What MVP 1.0 is

MVP 1.0 runs on three harts of an eight-hart RISC-V platform, assigned
statically before any domain runs. Hart 0 is the control hart: it
validates, seals, and derives the scenario's configuration, builds each
domain's G-stage root, measures what it places, starts the two domain
harts, and alone writes the console. Harts 1 and 2 each run one Linux guest
in its own 64 MiB window. Three scenarios ship, under `mvp/scenarios/`:

| Scenario | What it runs |
| --- | --- |
| `two-guests` | The substrate: two Linux domains, the boot barrier, the rings, and the console; no policy. |
| `te-poc` | A writer and a reader that share one declared channel page, which the reader may only read, and three declared denied accesses, each logged by hart 0 and delivered to its guest as an access fault. |
| `anchor` | An untrusted Linux host beside a protected Linux domain that holds a secret page, measured by hart 0 before any domain hart starts, which the host may pause or terminate under one static grant. |

Each scenario also has a shell image, in which a researcher types into a
guest's BusyBox shell through hart 0's console. MVP 1.0 is a demonstrator
for security research, not a workload platform: it has no devices, no
dynamic management, and no attestation.

## The claim

The release candidate's one claim, its required limit, and its forbidden
phrasings are stated once, in [`mvp/docs/claim.md`](mvp/docs/claim.md).
Read the claim and its [required limit](mvp/docs/claim.md#required-limit)
first; this page links to them and does not restate them. The
[claim ledger](mvp/docs/claim-ledger.md) maps each part of the claim to its
method, its evidence, and its non-claim.

## Where to start

- [`mvp/docs/guide.md`](mvp/docs/guide.md), the researcher guide: how to
  build, run in QEMU, read a run line by line, write a scenario, read the
  authority report, and read an evidence bundle and a board record.
- [`planning/mvp-rc-walkthrough.md`](planning/mvp-rc-walkthrough.md), the
  operator's walkthrough of a release candidate's evidence.
- [`planning/security-model-v1.md`](planning/security-model-v1.md), the
  security model the policy layer and the scenarios instantiate.
- [`mvp/README.md`](mvp/README.md), the MVP line's development log as it
  stood at the source commit: the design, the plan revisions, every
  milestone's results, and the open items.
- [`planning/README.md`](planning/README.md), the index of the planning
  record (below).

## How to read this repository

The records use the project's short names, which
[`planning/glossary.md`](planning/glossary.md) defines as of 2026-10-08:

- **R0 to R7**: the single-hart runtime stages, in QEMU, from the frozen
  fixed profile (R0) to the bounded exact-byte proof (R7);
- **B0 to B7**: the bring-up on the K3 board, from a first boot
  marker (B0) to two Linux guests on one hart (B7);
- **S1 to S3**: the synthesis of the Helium pathfinder into Beryllium, the
  security model, and the MVP plan;
- **M0 to M10**: MVP 1.0's milestones, from the multi-hart substrate (M0)
  to release candidate 4 (M10);
- **accepted**: decided by the responsible human for one exact commit, by
  an instruction quoted in the review and acceptance record that the plan
  or result names;
- **exact commit**: the one commit a decision covers; a later change
  needs a decision of its own;
- **stop condition**: an event a plan lists that returns the work to the
  responsible human, rather than being worked around;
- **Q12 at its default**, and the like: a plan's open question, answered
  with the default the plan proposed;
- **plan revision** (S3-A, M0-B, and the like): a change to an accepted
  plan, decided in its own right.

## Running the gates

Release candidate 4 passed eight gates from a clean checkout on the
project's development host. `./be help` lists them, with their commands:

| Gate | Command | What it runs |
| --- | --- | --- |
| Tool lock | `./mvp/mvp tool-lock check` | Every locked tool, pin, and the evaluator's package closure, against the host |
| Check | `./mvp/mvp check` | The host suites, the image checker, every QEMU scenario, variant, and probe, the tools' dry runs, and the claim ledger |
| Evaluator | `./mvp/mvp evaluate` | `check` again in a container built from the locked package closure alone; every image compared byte for byte with the host's |
| U-Boot rehearsal | `make -C mvp uboot-build`, then `./mvp/mvp uboot-rehearsal` | The board's boot path from system reset, rehearsed in QEMU, with U-Boot built from its pinned source first |
| Kernel reproduction | `make -C mvp kernel-repro` | The guest kernel, BusyBox, and musl rebuilt and compared |
| Model check | `./be model-check` | `npm ci` from `package-lock.json`, the documentation source check, then the abstract model's tests, proofs, and differential check |
| Model evaluator | `./be evaluate` | The model's gates in its rootless evaluator |
| Verifier | `./mvp/mvp verify` | The first verification plan's arms in the verifier image (hours, not minutes) |

Their results at the candidate are in
[`mvp/results/20261105-rc4/`](mvp/results/20261105-rc4/) and
[`mvp/results/20261105-verify-rc4/`](mvp/results/20261105-verify-rc4/).

**The tool lock binds the gates to the development host.** The lock,
[`mvp/tools/lock/tool-lock.conf`](mvp/tools/lock/tool-lock.conf), records
each tool by its command, executable, version, SHA-256, and owning package,
and `./mvp/mvp check` runs the lock check first. On a host whose tools
differ, the check fails and no gate runs; that is by design (the guide,
section 2). The evaluator then shows, on the development host, that the
images depend on nothing of that host's beyond the locked package closure
and the pinned inputs (the guide, section 8); it runs the host's lock check
first, so it is not a way to run the gates on another host.

**External inputs.** The gates build from pinned public sources, never
committed here:

- Linux `v7.2`, OpenSBI `v1.6`, and, for the U-Boot rehearsal, U-Boot
  v2022.10, each at the commit the lock pins; `LINUX_GIT=<mirror>` names a
  local Linux mirror. The OpenSBI firmware that QEMU runs, and U-Boot's
  binary, are pinned by SHA-256 as well: each run checks those bytes
  against the pin before it starts and refuses others;
- BusyBox 1.36.1 and musl 1.2.6, each a release tarball checked against its
  maintainer's signature with the keys under
  [`mvp/guest/keys/`](mvp/guest/keys/);
- the evaluator's package closure,
  [`mvp/tools/lock/closure.txt`](mvp/tools/lock/closure.txt), fetched from
  Fedora 44's public repositories and admitted by each package's SHA-256;
- the verifier's pinned sources, and the npm packages that
  `package-lock.json` pins for the documentation checks.

Fedora's retention is the lasting dependency: when Fedora 44 reaches its
end of life, its repositories move to Fedora's archive host, which the
closure's fetch does not yet try (item 106 of
[`mvp/README.md`](mvp/README.md)).

## What you can run

The three scenarios' shell images can be built and booted on another
x86_64 Linux host, with rootless podman ("See it run", above): a
demonstration, never evidence. The gates, and every build and QEMU run
behind them, run only on a host that satisfies the tool lock: Fedora 44 on
x86_64, with the exact packages and executables that
[`mvp/tools/lock/tool-lock.conf`](mvp/tools/lock/tool-lock.conf) and
[`mvp/tools/lock/closure.txt`](mvp/tools/lock/closure.txt) name; the
abstract model's gates have their own lock,
[`model/toolchain.conf`](model/toolchain.conf). On a host that does not
satisfy the lock, `./mvp/mvp check` stops at its first step, the lock
check, by design, and the evaluator runs the same check first. Results
from a host whose lock was refreshed to its own tools are that host's, not
the project's evidence. A way to run the gates on other hosts is future
work.

On any host you can:

- read the claim, the ledger, the guide, the records, and the planning
  record;
- check each release-candidate and board record under `mvp/results/`
  against the manifest in its directory, with `sha256sum -c MANIFEST.sha256`
  run there (the verifier records and the U-Boot `help` record have no
  manifest);
- read the source of the monitor, `mvp/src/`, and of every tool and
  checker.

The R-series and B-series trees (below, "Records, not gates") are records
of earlier work and are not expected to run in this repository, and the
board procedures need the one board that the records name.

## Known limitations of this release

MVP 1.0 is the project's first public release, and the next priority is
its thorough review, both external and internal. It is still
developmental and research-oriented, and it is expected to have issues
that require remediation before the project proceeds to its more complex
phases. The limitations known at the release:

- The gates run only on the development host (above).
- `npm ci`, which gate 6 and the documentation source check run first,
  reports advisories in the documentation site's development
  dependencies. They reach no build output, and `package-lock.json` is
  kept as release candidate 4's.
- Fedora 44's retention (above, "External inputs").
- The model evaluator (`./be evaluate`) installs the model's tools from
  Fedora's repositories by package name when it builds its image, not from
  an exact package closure as the MVP evaluator does, so a later run may
  use later builds of those packages. `RELEASE.md` records the packages
  its image held when the release's gates ran.
- The claim's [required limit](mvp/docs/claim.md#required-limit), and the
  non-claims and open rows of the [claim ledger](mvp/docs/claim-ledger.md),
  state what the evidence does not show.

Reviews, bug reports, and other feedback can be posted freely as issues
on this repository, or sent privately by e-mail to James Morris
(`jmorris@namei.org`). Collaboration and contributions are very welcome,
as [`CONTRIBUTING.md`](CONTRIBUTING.md) describes.

## Provenance

This repository's history begins at its copy commit; the private
internal repository's history is not part of it.

- The source: internal commit `9d06b0245c39a34a0b2c8cbd45d40db07cdebb68`,
  the internal record of the acceptance of release candidate 4.
- Release candidate 4: internal commit `d70a8535474a690920ff152e7b38a25c589adba9`,
  accepted 2026-11-05, over the internal candidate tree commit
  `a6eaa88501b1d08b9e83c734d692c82376117e77` (internal).
- The responsible human's selection of what migrated: internal commit
  `38fa3a0803fc898ac357078e5ea95768581a271f` (internal), accepted
  2026-11-06: every file of the source byte for byte but 101, excluded
  with their reasons in `RELEASE.md`, and fresh history.

The planning record, the claim ledger, and the results cite commit IDs
from before this repository existed. Those are the private internal
repository's, and they do not resolve here; later ones are this
repository's own. `RELEASE.txt` is the machine-readable marker of this
provenance, which the claim ledger's commit check reads; `RELEASE.md` is
the release record: the copy commit, each adaptation with its reason, the
exclusions, the scans and their classification, the fixes made after
two reviews before release, and the gates' results.

## AI assistance

This project is developed with AI assistance under the responsible
human's review and decisions. The disclosure is
[`mvp/docs/ai-assistance.md`](mvp/docs/ai-assistance.md), and the policy,
including the Linux kernel's rules the project aligns with, is
[`LLM_POLICY_ALIGNMENT.md`](LLM_POLICY_ALIGNMENT.md). An AI system is an
assisting tool here, not an author, copyright holder, sign-off signatory,
reviewer, or release approver; the commits' `Co-authored-by` trailer
discloses that assistance.

## Licences

Beryllium is `GPL-3.0-only` ([`COPYING`](COPYING)), but for two guest
kernel modules, the management module
[`mvp/guest/mgmt/be-mgmt.c`](mvp/guest/mgmt/be-mgmt.c) and the CHERI
guests' module
[`mvp/guest/cheri/be-cheri-store.c`](mvp/guest/cheri/be-cheri-store.c),
which are `GPL-2.0-only` because they are linked into the guest's Linux
kernel.
The licence texts are under [`LICENSES/`](LICENSES/), and the third-party
sources the build uses, with their licences and pins, are listed in
[`mvp/docs/licence-manifest.md`](mvp/docs/licence-manifest.md). Security
reports: [`SECURITY.md`](SECURITY.md).

## Records, not gates

These directories are kept as records of earlier work; none of them is
among the gates above, and the root wrapper does not run them:

- `tests/r0/` to `tests/r7/`: the R-series suites of the single-hart
  runtime (R0 to R7, in QEMU), each accepted at its own commit;
- `bringup/k3-b0/` to `bringup/k3-b7/`: the K3 bring-up milestones B0 to
  B7, among them `bringup/k3-b4/`, B4's re-derivation of R6's catalogue and
  R7's bounded proof for B2's images;
- the kexec launch tools those milestones and the first release
  candidate used, retained with their records; the project stopped using
  kexec on 2026-10-29, and the board now boots the MVP from system reset;
- `tests/kvm0/`: the tools of the dropped KVM0 workstream.

## The planning record

At the tag `mvp-1.0`, `planning/` is the project's planning record as it
stood at the source commit: the plans, the decisions with their exact
commits, the review and acceptance records, the evidence records, and the
roadmap. Its status pages describe there the private internal repository
and the public review snapshot as they were then: in particular
[`planning/README.md`](planning/README.md) and
[`planning/roadmap.md`](planning/roadmap.md) give, at the tag, the
position at the source commit, before this repository existed, and
[`planning/project-orientation.md`](planning/project-orientation.md) the
position of 2026-10-17. On `main`, after the tag, the index and the
roadmap are kept up to date, and the record goes on with the later plans,
designs, evidence records, and results. This page and `RELEASE.md`
describe the release. The internal session handoff is not part of this
repository; a stub stands at its path.

## Identifying strings

The copied files keep the identifying strings that the records hold as
evidence of their time. This table counts them over the copy commit's
files, the material that migrated byte for byte; `RELEASE.md` counts them
again over the final tree.

<!-- release.py:begin strings-copy -->
| String | Distinct values | Occurrences | Files |
| --- | --- | --- | --- |
| private IPv4 address (RFC 1918) | 3 | 50 | 19 |
| board host name on the development LAN | 2 | 153 | 96 |
| home path | 9 | 34 | 17 |
| former repository identity | 1 | 30 | 20 |
<!-- release.py:end strings-copy -->
