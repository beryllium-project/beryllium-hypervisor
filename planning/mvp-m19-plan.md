<!-- SPDX-License-Identifier: GPL-3.0-only -->
<!-- Copyright (C) 2026 James Morris <jmorris@namei.org> -->

# MVP 2.0 milestone M19 plan: the second board's platform record

This plan bounds milestone M19. The [MVP plan](mvp-plan.md) lists among
MVP 2.0's contents, apart from its seven steps, "the K3 Mini-ITX as a
second platform record" (S3-C.2), and its Q32 has that board join "as a
second platform record in 2.0". The project's second K3 board is a K3
Pico-ITX board, not a Mini-ITX one. This plan asks for the record on
that board in the Mini-ITX's place, a substitution that the responsible
human's sign-off decides (section 11).

It is written on the responsible human's direction of 2026-12-09,
given once the board had been set up, with Fedora Linux on an NVMe
drive of its own. One read-only look at the board's Linux, and the
board's console log from its setup, informed it (section 3). It runs
beside M18, which is under emulation, and takes nothing from it. It
sends nothing to anyone.

## Status

**Proposed by the commit that adds this page**, on the public
development line, where each commit is prepared unsigned and the
responsible human signs it off and pushes it. If that commit is on the
public `main` with the responsible human's `Signed-off-by`, this plan
is accepted as written, with Q1 to Q15 at their defaults, with the
readings of section 11, and with its amendment of stops (j) and (q)
for this board alone, which section 11 states by name. Any other answer
needs a revised commit before the sign-off. The signed commit differs
from the one reviewed only by that line and its committer date; if it
must be rebased first, the internal record says so. The project's
internal records keep both commit IDs and the instruction. This plan
edits no accepted text.

## 1. What M19 is

- **A platform record of a second board.** The MVP's platform record is
  what `mvp/tools/platform-record.py` writes from a board campaign's
  files: each run and its verdict; the preflight and the firmware's
  identity; the harts and their topology; the hart starts and the IPIs;
  the ordering probe; the VMID width; `htval` and `htinst` at a G-stage
  fault; and the measurement log where an image has one. The COM260's
  last one is release candidate 4's, in
  `mvp/results/20261105-com260-rc4/`.
- **The images that it chooses.** Since M11, the MVP's boot prelude
  requires version 3.0 of the Supervisor Binary Interface (SBI) and,
  with the boundary on, the project's own firmware extension (the
  [M13 plan](mvp-m13-plan.md), rule 6). This board's resident firmware
  is the vendor's OpenSBI 1.6, which reports SBI 2.0, as the COM260's
  does (section 3). The project's firmware reaches the COM260 on a
  microSD card alone (the [M11 plan's board
  addendum](mvp-m11-board-addendum.md)); this board has no microSD
  slot, by the responsible human's description; and the board policy
  writes nothing to the NOR but U-Boot's saved environment (S3-A.1, item
  3) and stages nothing over USB (S3-E.3, item 13). So M19 chooses the
  images of MVP 1.0, the release tagged `mvp-1.0`, which are release
  candidate 4's, and whose boot prelude asks for SBI 2.0: the resident
  firmware's version admits them, and whether they pass on this board
  is what the campaign asks. Another boot prelude or image for this
  board is outside M19: a later plan's to propose, not ruled out.
- **The board's facts**: what its Linux, its console, its published
  sources, and its U-Boot show, and how each differs from the COM260's,
  in a page of their own.
- **As little as possible on the board.** Reads from its own Linux; the
  responsible human's own preparation (his U-Boot environment, and the
  Beryllium partition); one session at U-Boot for the characterization,
  with one typed test boot; then one campaign session (section 7). The
  project writes on the board only what S3-A.1 allows: images on the
  Beryllium partition, and U-Boot's environment, installed for the
  campaign and restored at its end. The vendor's boot has effects of
  its own, which are not the project's writes, and which every session
  watches for (rule 1). The board has no reset dongle: every reset is
  the responsible human's, and he is present for every session at
  U-Boot.
- **It chooses nothing else and claims nothing.** No claim text
  changes: the MVP claim's board clause names one K3 COM260, and stays
  as it is. A later decision may cite the record; this plan makes none.

What it produces:

| Product | What | Where |
| --- | --- | --- |
| The board's page | The board's facts, each with its source: its processors, firmware, boot chain, memory, device tree, storage, and Linux; how each differs from the COM260's; what U-Boot does on it; what is not established | A planning page, `planning/k3-pico-itx-board.md` |
| The board record | The campaign's record, with its platform record, made by the release's tools as M19-2 leaves them | `mvp/results/`, as release candidate 4's board record is, with what is private kept out (rule 7) |
| The tools' changes | The smallest changes of the release's board tools that this board needs, each with a dry-run case that fails without it, written and signed before their first use on the board | Where Q8 says |
| Two maintained pages brought up to date | The [hardware roadmap](riscv-security-hardware.md)'s lines on the boards, and the [glossary](glossary.md)'s | Those pages |

What it is not: hardware validation; evidence for the MVP claim or for
any milestone's claim; MVP 2.0's line on this board, which needs the
project's firmware or another boot prelude; M11's physical boundary on
this board; M13's probes on it; or a change to the release, its tag, or
any image.

## 2. Inputs

As read on 2026-12-09. M19-1 pins each again when it reads it, and the
board's page names the commit that it read.

| Input | Identity |
| --- | --- |
| The board | One K3 Pico-ITX board, by the responsible human's description: its resident boot chain in its NOR, as it came; Fedora Linux 45 on an NVMe drive of its own; the vendor's factory system on its onboard UFS (Universal Flash Storage); no microSD slot; a reset button, and no reset dongle. Each session records the board's kernel; on 2026-12-09 it was `7.3.8-300.0.riscv64.omni.fc45.riscv64` |
| The board's console log | The board's serial console's log on the workstation, which the responsible human kept through the board's setup, as it stood on 2026-12-09 (six boots, two of them after a reboot from Fedora), read for its non-identifying lines alone (rule 7) |
| The release | MVP 1.0, the signed tag `mvp-1.0`, commit `0b2a4367`; release candidate 4's gates' record, `mvp/results/20261105-rc4/`, and the release's own, `mvp/results/20261108-release/`, whose image digests are the reference for every image that M19 stages (rule 2); and release candidate 4's board record, `mvp/results/20261105-com260-rc4/` |
| The vendor's Linux | `spacemit-com/linux-6.18`, branch `k3-br-v1.0.y`, which listed `k3-pico-itx.dts` and `k3-pico.dtsi` beside `k3.dtsi` and the COM260's trees at `010bb57f` on 2026-12-09; [M13's record](k3-com260-devices.md) read the COM260's at `7d17e358` |
| The vendor's U-Boot | `spacemit-com`'s U-Boot at `k3-br-v1.0.2` (`6747f87a`), which S3-E.1 tied the COM260's NOR images to, for its table of product names and device trees; and the commit that this board's U-Boot was built from, if M19-1 can tie it to a published release, as S3-E.1 did for the COM260's; otherwise "not established" |
| The vendor's documents | `spacemit-com/docs-chip`, as M13's record read it (`4879ed5d`), for what is common to the two boards; the board's own published documents, which M19-1 finds and pins |
| Fedora's page for the board | The Fedora project's wiki page for the K3 Pico-ITX, as M19-1 reads it |
| The COM260's records | M13's record; the platform records of M0 to release candidate 4; M13's read session of 2026-11-23 |
| This project's rules | The MVP plan's board policy (S3-A.1, items 1 to 8; S3-E.3, items 9 to 13), its stops (section 11 names those that M19 reads, and the two that it amends for this board), and the terminology rule (S3-D.2) |

## 3. What is known at the start

As read on 2026-12-09, from 08:44Z to 08:46Z, from the board's own
Linux, over SSH, as its account and, for the reads that need it, as the
superuser; and from the board's console log (section 2). Nothing was
written on the board, and nothing was read from its NOR, its MTD
(Memory Technology Device) devices, or its EFI variables. The raw
outputs are kept privately, since they hold identifiers (rule 7).
M19-1 reads each line again and cites it.

| Subject | This board | The COM260 | From |
| --- | --- | --- | --- |
| Processors | Eight harts, all online, compatible `spacemit,x100`; the machine vendor, architecture, and implementation IDs and the ISA string as the COM260's; the device tree's list of ISA extensions as the COM260's tree's, Smepmp not among them; a 24 MHz timebase | The same | `/proc/cpuinfo`; the device tree; for the COM260, release candidate 4's preflight and its tree of 2026-11-16 |
| Firmware | SBI v2.0; OpenSBI, version `0x10006` (1.6); extensions TIME, IPI, RFENCE, SRST, DBCN, HSM, SUSP, and PMU | SBI v2.0; the same identity, `ID=0x1 Version=0x10006` (release candidate 4's preflight) | The kernel's log |
| Boot | The boot ROM tries an SD card, then the NOR; the SPL and U-Boot 2022.10, both built 2026-07-15; the product name that U-Boot reads from the board's identity data, `k3-pico-itx`, and its model line, `spacemit k3 pico itx board`; autoboot after 2 seconds. Fedora boots through U-Boot's EFI support and shim (the kernel's log), and GRUB (the responsible human's description); boot hart 0 | U-Boot 2022.10; the product name `k3_com260_ifx` (S3-E.1); autoboot after 3 seconds (release candidate 4's board record) | The console log; the kernel's log; `/chosen` |
| Product name and tree | In the vendor's U-Boot at `k3-br-v1.0.2`, the SPL takes the configuration whose name equals the product name, and `k3-pico-itx`'s holds the tree `k3-pico-itx.dtb`; whether this board's U-Boot holds the same is M19-1's and the characterization's to show | `k3_com260_ifx`'s holds `k3_com260_ifx.dtb` (S3-E) | `board/spacemit/k3/spl.c`; `board/spacemit/k3/configs/uboot_fdt.its` |
| The environment | Loaded from the NOR's `env` partition; the vendor's boot then imports `env_k3.txt` from a partition labelled `bootfs`, of the factory layout on the UFS. Fedora on this board lists no UFS device, so the release's preflight cannot read that file from Fedora (rule 6) | Release candidate 4's preflight read it from Fedora | The console log; `lsblk`; release candidate 4's preflight |
| Reboot | Fedora's reboot restarts the board at once: the boot ROM, the SPL, and U-Boot run, and U-Boot autoboots | Fedora's reboot halts the board at `reboot: Restarting system` until the reset line is pulsed (the release's `mvp/tools/k3-env.sh`) | The console log, two reboots |
| Memory training | Every boot in the log used the saved training record (`DDR quick boot`) | A full training writes its record into the NOR (S3-E.1) | The console log |
| Memory | 32 GiB, by the kernel's count of its memory. Linux's memory node: from `0x1_0200_0000`, 32 GiB less 32 MiB | 8 GiB. The node: from the same base, 8 GiB less 32 MiB | The kernel's log; `/memory` |
| Reserved memory | Linux's reservations at its boot, kept private (rule 7), meet none of the release's extents: the monitor's and the guests' within 384 MiB above `0x1_0200_0000`, and U-Boot's load buffer at `0x1_4000_0000`. U-Boot's own map is the characterization's to check before any load (rule 4) | — | The device tree, compared privately |
| Interrupt controllers | The S-level IMSIC at `0xe0400000` and the S-level APLIC at `0xe0804000`, with the M-level controllers, at the COM260's addresses | As [M13's record](k3-com260-devices.md) has them | The device tree |
| The device tree's devices | 88 nodes under `/soc`, the COM260's 88. Fourteen differ in status: this board enables the NOR's SPI controller, the eSPI controller, one PCIe controller and two PHYs, two USB controllers, one Ethernet controller, and a PWM controller, all of which the COM260's tree disables; and disables one MMC controller, two I2C buses, one PCIe controller, and one Ethernet controller, which the COM260's enables | — | Both trees, as Linux received them |
| The NOR | Linux binds its SPI controller and lists six MTD partitions, `bootinfo`, `fsbl`, `env`, `esos`, `opensbi`, and `uboot`, which together cover 8 MiB; the boot ROM's line names the part by its JEDEC ID, `0xef` `0x6017` | Linux leaves that controller disabled, and lists none | `/proc/mtd`; the device tree; the console log |
| Storage | One NVMe drive, with three partitions: by the kernel's log, an ext4 file system on the second and a Btrfs root on the third; an EFI system partition on the first, by the responsible human's description; no Beryllium partition. The UFS and the absence of a microSD slot by his description | An NVMe drive with Fedora's partitions and the Beryllium partition (M5); a microSD slot (M11-B) | `lsblk`; the kernel's log |
| IOMMU | No IOMMU node in Linux's tree, and none registered | The same (M13's record) | The device tree; `/sys/class/iommu` |
| Identifiers | The tree's top level carries identifiers of the board and its chip | The same | The device tree |

## 4. The questions

**A. The release on a second board.** For each image that the campaign
runs: does it pass as declared? Compared exactly with release candidate
4's record of the same image: its verdict, its markers in their order,
and its measurement log's records. Its measured counts (exits, wakes,
alternations, times) are recorded beside release candidate 4's, and may
differ without contradiction. Each difference is recorded with its run,
and none is explained away.

**B. The platform facts that the probes read**, as the release's four
probe images read them: the hart starts and stops through HSM; the IPIs
in HS-mode and to a guest; the ordering probe; the VMID width and VMID
tagging; and `htval` and `htinst` at a G-stage fault. Each beside the
COM260's value in release candidate 4's record. The firmware console's
input class is not among them: the console-input probe image reads no
input in a campaign, and release candidate 4's record took the COM260's
class from M7's record (Q15).

**C. The boot chain**: the boot ROM's order; U-Boot's banners, its
product name, and its model line; its prompt, and the key that stops
its autoboot in its 2-second window; its saved environment, its import
of `env_k3.txt`, and what it holds before any change; the commands that
the release's tools type (`nvme scan`, `load`, `md5sum`, `booti`);
where U-Boot places itself and its control tree, which the release
passes to the shim (`booti 0x140000000 - ${fdtcontroladdr}`), against
the release's extents; the way out of Fedora, since this board restarts
at a reboot; and what the board does when a run ends with the MVP's
shutdown, which halts the COM260 without powering it off.

**D. The board's Linux**: the read list of M13's read tool, on this
board, beside the COM260's session of 2026-11-23 (Q5).

**E. What is not established**, and why.

## 5. Method and rules

1. **The board policy.** S3-A.1's items 1 to 8 govern every session on
   this board, as they govern the COM260's, with section 11's amendment
   of stops (j) and (q) for this board; and this plan narrows them:
   - **resets** (item 5) are the responsible human's alone, since the
     board has no dongle; he is present for every session at U-Boot,
     and every boot that a session records maps to a reset of his;
   - **the NOR** (item 3): U-Boot's saved environment is changed only by
     `saveenv` in the campaign session: installed before its first run,
     selected for each image, and restored after its last; nothing else
     on the NOR. The responsible human's own environment, which boots
     his Fedora, is his, and in place before M19's sessions (Q9);
   - **the NVMe drive** (item 4): one Beryllium partition, made once by
     the responsible human with the delivered tool, as Q10 has it;
     nothing else on the drive; nothing on the UFS;
   - **commands never sent**: no tool of the project's opens the
     board's MTD devices; none types at U-Boot any `sf`, `mtd`, `spi`,
     `fastboot`, `ums`, `dfu`, `env default`, `env erase`, `reset`, or
     `boot` (items 3 and 5; S3-E.3, item 13);
   - **the vendor's boot effects** are not the project's writes, and
     are not ruled out: S3-E.1 records, for the COM260's vendor boot, a
     training record written after a full memory training, the flash's
     status register written at a probe, and the identity data
     rewritten in named conditions. M19-1 establishes from the vendor's
     sources what this board's boot does of these, and what sign each
     leaves on the console; every session reads its captures for those
     signs, and an effect that is not explained stops the work (stop
     12). No page says that the board was left byte for byte as it was;
   - **S3-E.3**: no reading of the NOR (item 9), since the campaign's
     sessions boot from the NOR and the NVMe drive, as release
     candidate 4's did (Q11); no rehearsal (item 10); items 11 and 12
     do not apply, since there is no microSD card; item 13's list
     applies whole.
2. **The release, unchanged.** Every image staged has the SHA-256 that
   the release's record gives it, which is release candidate 4's. The
   images come from a retained build of the release (the release's own
   gate clone holds them, and M19-1 checks each staged one), or from a
   build at the tag in an environment that M19-1 names, which satisfies
   the tag's tool lock as it stands. The tag's evaluator wrapper is no
   route around a host that fails that lock, and the release's lock is
   not refreshed. A run of any other image does not count (stop 3).
3. **The tools.** The release's own board tools drive and judge the
   characterization and the campaign, as tagged, wherever they serve.
   Where this board needs a change, the change is the smallest, with a
   dry-run case that fails without it, made where Q8 says, and signed
   before its first use on the board (M19-2). Known now:
   - a stop at once, before any line is typed, at a boot that the
     session did not plan, at a banner other than the expected, at
     `reset tlv data`, or at a product name other than `k3-pico-itx`;
     a second stop key in one autoboot window is not a second boot;
   - no further run after a run's timeout, and no reset asked for by a
     tool but the close-out's (rule 5);
   - Fedora brought down by a halt, held until his reset, in place of
     the reboot that halts the COM260 and restarts this board;
   - the preflight's check of `env_k3.txt`, which Fedora here cannot
     read, replaced for this board by what M19-1 shows replaces it, or
     the work stops there (rule 6);
   - one reviewed list of the campaign's runs (rule 5) that drives the
     staging, the install's first image, and the campaign;
   - the platform record's text, which names one COM260 and the MVP
     claim; its comparators; and the record's provenance (section 8).
   M19-1 lists the others, by the tools' dry runs with this board's
   settings, and estimates the lines by tool and test.
4. **The characterization**, as M5-6a was for the COM260, after the
   tools' range is signed and the images are staged; the responsible
   human present for all of it:
   - Fedora brought down by the halt; the console shows that the board
     stays halted, or the session stops;
   - his reset; the session checks the boot's banners, its product
     name, and the absence of `reset tlv data` before it types its
     first key, `s`, in the autoboot window;
   - the release's characterization, as M19-2 leaves it: records of
     the environment at fresh prompts, after his resets; U-Boot's map
     and its control tree checked against the release's extents; and
     **one typed test boot** of the release's GCC `probe-platform`
     image, an extra run outside the campaign, with a run root of its
     own; nothing saved;
   - what the board does at that run's shutdown, and whether his reset
     brings it back to U-Boot, or the session stops;
   - the attended return to Fedora: his reset, his own boot command,
     Fedora up, the preflight again.
   By the release's protocol, about five of his resets, and none
   repeated.
5. **The campaign** (Q4): the release's four probe images; each of its
   three scenarios once with GCC and once with Clang; two of its
   negative images, `reader-write` and `no-inject`; and one of its
   shell sessions, `two-guests-shell`, typed by the release's session
   file under S3-A.1, item 8, which his `campaign: go` authorizes:
   thirteen runs. By the release's protocol: 31 resets, all his (13
   launches, 12 selections at fresh prompts, 2 records, 1 install, and
   3 for the restore), and 14 `saveenv`, with nothing repeated. Release
   candidate 4 ran 25 runs with 49 resets.
   - **One list**: the review point's record names each run in order,
     with its toolchain, its boot file, its flat image, its
     expectation, its references, and the session's file; the staging,
     the install's first image, and the campaign take that list and
     nothing else.
   - **The close-out** of a session that stops with the environment
     installed: no further run; his reset to a fresh prompt; the
     environment recorded; the release's restore; then his reset to
     Fedora, the preflight again, and the audit. If a fresh prompt
     cannot be had, the board is left as it stands, he is told, and its
     recovery is his. A session that stops before the install ends with
     his reset to Fedora, the preflight, and the audit.
6. **Reads from the board's Linux** are read-only preflight checks in
   S3-A.1 item 1's sense, as the M13 plan read its read sessions: M13's
   read tool with its pinned list (Q5), and the release's preflight as
   M19-2 leaves it. The tagged preflight makes a temporary file and may
   mount a file system read-only; M19-1 establishes both on this board,
   and M19-2 keeps or changes them before the preflight's first use
   here. No read touches the NOR, an MTD device, the UFS, or an EFI
   variable.
7. **Privacy**, as M13's rule 8 has it: identifiers (MAC addresses,
   serial numbers, the tree's identity properties), the kernel's command
   line, file systems' identifiers, U-Boot's environment, the memory
   map's reservations, and any digest of a file that holds one of them
   stay in the private store; the board record holds what S3-A.1 item 7
   allows (hashes, the `be_` names and values, and verdicts) and the
   release's console excerpts, which begin at `Autoboot in`. Every
   output is reviewed off the board for identifier forms that the
   release's checks do not know (free-form serial lines, kernel
   arguments, tree properties) before it enters a repository.
8. **Findings about the vendor's product**: as M13's rule 10. A finding
   that bears on the vendor's product's security stops the work, and is
   held privately until the responsible human decides (stop 6).
9. **The terminology rule** (S3-D.2) applies, as everywhere.

## 6. Where the work lives

| What | Where |
| --- | --- |
| This plan, the board's page, and M19's packets | The public line's `planning/`; the packets' decision records in the project's internal records |
| The board record | `mvp/results/`, on the public line |
| The tools' changes | Where Q8 says |
| The raw outputs of every session | The private store on the workstation, outside every repository |

## 7. The work packages

| ID | Work | Exit |
| --- | --- | --- |
| M19-1 | **The reading.** The inputs pinned again; the board's page drafted from the look of 2026-12-09, the console log, the vendor's trees and U-Boot sources, and the COM260's records. For this board: its product name and tree; its environment's imports; its reboot, halt, and shutdown, by source; the vendor's boot effects and their signs (rule 1). The release's images located, and each staged image's digest checked (rule 2). The release's board tools read against this board's facts, and their dry runs run with its settings. One read session with M13's read tool (Q5) | The page's first draft; the list of the tools' changes, with an estimate by tool and test |
| M19-2 | **The tools' changes** (rule 3), each with its dry-run case; a dry run of the characterization, of the campaign's list, of a stop, of the close-out, and of the record's path, on stand-ins | One range, where Q8 says, for the responsible human's sign-off, before any session at U-Boot |
| M19-3 | **The board, before the campaign.** First his preparation, outside M19's sessions: his own environment in place (Q9), and the Beryllium partition (Q10); with no setup that Q10 allows, there is no staging, and M19 records the board's facts alone. Then the images staged from the board's Linux, and the characterization (rule 4) | The characterization's record; the partition |
| M19-4 | **The review point.** The characterization's facts; the campaign's list (rule 5); its count of resets and its length; put to the responsible human as one reply | His reply: `campaign: go`, a narrowed list, or `campaign: no` |
| M19-5 | **The campaign**, on `campaign: go`: one session, him present for every reset; the environment installed and restored; the record made by the release's tools as M19-2 leaves them | The board record, with its platform record |
| M19-6 | **The result.** The board's page completed; the hardware roadmap's lines and the glossary brought up to date; the record, the page, and those lines as one range for his sign-off | The result commit, for his sign-off |

**Order.** M19-1, then M19-2 and its sign-off. M19-3 after both, and
M19-4 after M19-3. M19-5 only on his reply. M19-6 last.

**The board.** Every session waits for the responsible human's word
that the board is free. A read session from the board's Linux needs
nothing more of him. A session at U-Boot needs him present, since every
reset is his.

## 8. What the record says, and what may be said

- The board record holds what release candidate 4's held: each run, its
  verdict, its capture's excerpt, its counts, the preflights, and the
  platform record; the environment's records by their SHA-256 alone. It
  names the images' tag and their manifest apart from the exact source
  of every tool that made the record.
- The platform record compares with M0's record, as the recorder does
  (the COM260's earliest, a historical comparator); the board's page
  compares with release candidate 4's.
- After a stop, or with no campaign, the record says what ran and where
  it stopped. No bundle is made up for what did not run.
- The board's page holds a table for each subject, with each fact's
  source, its value on the COM260, and whether they differ; the list of
  what is not established, and why.
- No word of a claim. The record is diagnostic bring-up evidence for one
  K3 Pico-ITX board, its firmware, and its Fedora kernel. It is not
  hardware validation; it changes no claim text; and no page says, on
  the strength of M19, that the MVP supports this board, or any board
  but the COM260 that its claim names.

## 9. Soft limits

A limit that is passed is a stop for re-evaluation, never a cut to the
work. Only the responsible human re-sets one.

**Counting rule:** added lines by `git diff --numstat`, from the
release's tag for the tools' changes, and from this plan's acceptance
for the pages; tests included; Markdown and generated files reported
apart.

| Lane | Limit | Basis |
| --- | --- | --- |
| The tools' changes and their dry-run cases | 600 lines | The changes that rule 3 names, each with its cases. M19-1's estimate, by tool and test, comes with its list; an estimate past the limit goes to the responsible human then |
| The board's page | 500 lines | A concise comparison that links to M13's record for what the two boards share |

## 10. Stop conditions

Each returns the work to the responsible human. The MVP plan's stops
stand beside them, S3-D's (j) to (o) and S3-E's (p) and (q) among them,
as section 11 reads them and as it amends (j) and (q) for this board.

1. A step would write anything on the board other than what S3-A.1
   allows, as rule 1 narrows it.
2. A step would open an MTD device of the board, type at U-Boot a
   command that rule 1 lists, or write the UFS.
3. An image to be staged differs from its digest in the release's
   record.
4. The board is in use; or a session finds it in a state that the
   session did not plan: not on its Fedora at a session's start; not
   halted after Fedora's halt; booted in a way that the session did not
   plan; a banner other than the expected, `reset tlv data`, or a
   product name other than `k3-pico-itx`; a run's timeout; or no return
   to U-Boot on his reset. Nothing is retried: the session ends by its
   close-out (rule 5) where that is safe, and the responsible human is
   told.
5. A step would need the project's firmware on the board, M-mode code of
   the project's own, a microSD card, a write to the NOR other than
   item 3's, anything staged over USB, or kexec.
6. A finding bears on the vendor's product's security (rule 8).
7. A step would need a change to the release, its tag, or an image; to
   the claim, the release's tool lock, or an accepted text; or to a path
   that the proofs' records bind.
8. A fact contradicts an accepted record of the project's: the hardware
   roadmap, a platform record, M13's record, or the M11 plan's board
   addendum. A difference between the two boards is not a
   contradiction, and the page records it; nor is a measured count that
   differs (question A). The work stops where an accepted claim rests
   on the contradicted fact.
9. The environment after the restore differs from the record of the
   fresh prompt before the install, under the release's restore rule:
   the responsible human's `bootcmd` byte for byte, no `be_` variable
   left, and the rest as that rule compares it (S3-A.1, item 3). The
   NOR's bytes are not compared.
10. Anything would be sent to the vendor or to another project. Errors
    found in the vendor's documents or trees are recorded for the
    responsible human.
11. A soft limit is passed.
12. A session's capture shows an effect of the vendor's boot that M19-1
    did not foresee (rule 1), such as a full memory training or a
    rewrite of the identity data, or one that is not explained.

## 11. Accepted rules that this plan reads, and the two that it amends

The responsible human's sign-off of this plan accepts these readings
and, by name, the amendment below; his answer to Q3 changes them.

**The amendment, by name.** S3-A.1 and S3-E.3 let a milestone plan
narrow the board policy, never widen it, but for the choice that S3-E.2
left to the M11 plan's board addendum. Stops (j) and (q) of S3-E.4 name
the COM260's product name and its firmware device tree, and naming a
second board's in their place is not a narrowing. So this plan asks the
responsible human to decide it by name with his sign-off, as the
[M14 plan](mvp-m14-plan.md)'s acceptance amended the MVP plan's stop
condition 1:

> For the K3 Pico-ITX board of the M19 plan, and for no other board:
> in stop (j), a boot of that board may run under the firmware device
> tree that its resident U-Boot image holds for the product name
> `k3-pico-itx`, in place of `k3_com260_ifx`'s; and in stop (q), its
> U-Boot prints the product name `k3-pico-itx`, in place of
> `k3_com260_ifx`. Every other clause of (j) and (q) stands as written,
> and both stand as written for the COM260.

The name comes from the vendor's U-Boot source at `k3-br-v1.0.2` and
the board's console log (section 3). A session's tools check it, and
the absence of `reset tlv data`, at each boot, before any line is typed
(rule 3).

| Rule | M19's reading |
| --- | --- |
| S3-C.2: "the K3 Mini-ITX as a second platform record"; Q32's answer, "the Mini-ITX joins as a second platform record in 2.0" | A substitution, which the sign-off decides: the project's second K3 board, which is a K3 Pico-ITX, in place of the Mini-ITX that the MVP plan expected |
| S3-A.1: "board work under the MVP plan follows this policy"; items 1 to 8 | They govern every session on this board, as rule 1 narrows them. "The board" in them is the board of the session |
| S3-E.3, items 9 and 10 | Item 9's readings are not used (Q11). Item 10's rehearsal was the COM260's, once; it is not repeated here |
| S3-A.1, item 1: "Linux on the board is used only to stage images and to run read-only preflight checks, never to launch the MVP" | M19's reads are read-only preflight checks in that sense, as the M13 plan read its read sessions to be; the partition is the responsible human's own act under item 4 |
| The MVP plan's stop condition 3, and D16: "Hart 0 control, harts 1 and 2 domains, harts 3 to 7 never started" | The release uses at most harts 0 to 2 and starts no hart outside that layout, as on the COM260; M19 needs no device, IOMMU, or DMA |
| The MVP claim's board clause, which names one K3 COM260 | Unchanged (section 8) |
| D12: "Each milestone plan states its CHERI alignment in one paragraph; no CHERI mechanism" | M19 uses no CHERI mechanism and changes nothing of the CHERI variant; its record is input to the CHERI track as to every later step |

## 12. Questions and defaults

| ID | Question | Default | Alternative |
| --- | --- | --- | --- |
| Q1 | Names | M19, and M19-1 to M19-6. "M19" is also a row's label in the hostile-monitor tables of M11 (`mvp/scenarios/anchor/breach.json`, `breach-control.json`, and `mvp/k3/breach/`), which name no milestone | The responsible human's |
| Q2 | Which board | The K3 Pico-ITX, the project's second K3 board, in the Mini-ITX's place | A K3 Mini-ITX board, if one is set up |
| Q3 | Which images, and the board policy | The release's, as tagged `mvp-1.0` (section 1), with section 11's amendment of stops (j) and (q) by name | A short revision of the MVP plan that states the board policy for two boards first, and M19's board work after its acceptance; or no campaign: M19 records the board's facts alone, and its platform record waits for a later plan |
| Q4 | The campaign's runs | Rule 5's thirteen, with 31 resets | The same with GCC alone, ten runs and 25 resets; the probe images alone, four runs and 13 resets; or release candidate 4's twenty-five, with 49 resets |
| Q5 | M13's read tool on this board | One read session with its pinned list, as its account and as the superuser for the reads that need it | No read session: the board's Linux facts come from the look of 2026-12-09 alone |
| Q6 | M13's probe images on this board | None in M19 | Its first two images, by a revision of this plan |
| Q7 | The COM260 | No session on it: the comparison is with release candidate 4's record | The same campaign on the COM260 at the same images, with its dongle's resets, for a comparison at one time |
| Q8 | Where the tools' changes go | A branch from the release's tag in the public repository, written, dry-run, and signed before their first use on the board, pushed by the responsible human with his sign-off, and never merged into `main`; the board record names its commit | On `main`: the line's board tools taught to stage and judge the release's images, a larger change |
| Q9 | The responsible human's own U-Boot environment | His own, in place before M19's first session at U-Boot, so that a reset boots his Fedora; the session records it at a fresh prompt, he confirms its `bootcmd`'s fingerprint before the install, and the restore returns it under the release's rule (stop 9) | The session records whatever the saved environment then holds, and restores that |
| Q10 | The Beryllium partition | Made once by him with the release's partition tool, dry run first, naming the Btrfs root, the drive's third partition, as the source and `/boot`, its second, as the reference; run with that root unmounted and holder-free, in a maintenance setup of his choosing, such as a live system from a USB drive; a backup of the root off the drive first; the new partition's number read back, not assumed | A further tool change, by M19-2, for another way; or no campaign |
| Q11 | Readings of the NOR around the campaign | None, as for release candidate 4's campaign | S3-E.3 item 9's readings before the install and after the restore, which need the line's reading tools |
| Q12 | The soft limits | Section 9's | The responsible human's |
| Q13 | Errors in the vendor's documents or trees | Recorded for the responsible human; nothing is sent | He reports them to the vendor before M19's result |
| Q14 | How this plan's decision is recorded | As its status says: the sign-off of the proposing commit, with the record kept internally | A second commit that sets a decision record here |
| Q15 | The firmware console's input class | Not measured: the board's page says that it is not established on this board | The release's typed input characterization, once, in the characterization session, with M7's record of the COM260 as its comparator |

## What acceptance would authorize

- M19-1, M19-2 (its range for his sign-off), M19-3 once that range is
  signed, and M19-4; M19-5 only on the responsible human's reply at the
  review point; and M19-6.
- The amendment of stops (j) and (q) for this board alone, as section
  11 states it.
- Fetching the pinned documents and sources, read-only.
- On the board, each session on his word that the board is free: read
  sessions from its own Linux over SSH, as its account and as the
  superuser for the reads in M13's read tool's list and the release's
  preflight as M19-2 leaves it; staging the release's images on the
  Beryllium partition from its Linux; the characterization at U-Boot,
  with him present, its one typed test boot included; and, after
  `campaign: go`, one campaign session under S3-A.1, as rule 1 narrows
  it, with him present.
- Commits for his sign-off: the board's page and its site entries; the
  tools' changes, where Q8 says; the board record; and M19-6's updates
  of the hardware roadmap and the glossary.

It would authorize no write on the board beyond S3-A.1's, as rule 1
narrows it; no microSD card, no M-mode code, no firmware build run on
the board, no write to the NOR other than item 3's, no write to the UFS,
nothing staged over USB, and no kexec; no opening of the board's MTD
devices; nothing sent to the vendor or to another project; no change to
the release, its tag, an image, the claim, the release's tool lock, an
accepted text, or a path that the proofs' records bind; and no push,
merge, tag, or release step.

## Review record

One independent, read-only, automated review read the first candidate
of this plan: four blockers, thirteen major findings, four minor ones,
and one nit. Twenty-one were taken in this candidate; one, on the
roadmap's words for M18's build, was not, with its reason. The findings
and their disposition are in the plan's review packet, in the project's
internal records.

## Status record

```text
mvp_m19_plan=accepted-if-its-proposing-commit-is-on-the-public-main-with-the-responsible-human's-sign-off;otherwise-proposed
mvp_m19_plan_governing_text=mvp-plan.md;S3-C.2-MVP-2.0-the-second-platform-record;Q32
mvp_m19_plan_direction=2026-12-09
mvp_m19_plan_board=one-K3-Pico-ITX-in-the-Mini-ITX's-place;S3-A.1-items-1-8-narrowed;S3-E.3-items-9-13-as-read
mvp_m19_plan_amends=S3-E.4-stops-j-and-q-for-this-board-alone;product-name-k3-pico-itx
mvp_m19_plan_images=chosen;the-MVP-1.0-release-as-tagged-mvp-1.0;release-candidate-4's-images;feasibility-to-be-shown
mvp_m19_plan_work_packages=M19-1-reading;M19-2-tools-signed-before-the-board;M19-3-the-board-before-the-campaign;M19-4-review-point;M19-5-campaign-on-campaign-go;M19-6-result
mvp_m19_plan_reads=S3-C.2-and-Q32-a-substitution;S3-A.1-item-1-read-only-preflight;D16-and-stop-condition-3-unchanged;D12-stated
mvp_m19_plan_sessions=read-sessions;one-characterization-with-one-typed-test-boot;one-campaign-on-campaign-go
mvp_m19_plan_resets=the-responsible-human's-alone;campaign-31;characterization-about-5
mvp_m19_plan_rules=9
mvp_m19_plan_stops=12
mvp_m19_plan_questions=Q1-Q15-defaults
mvp_m19_plan_review=one-round;4-blockers-13-major-4-minor-1-nit;21-taken
mvp_m19_plan_sends=nothing
mvp_m19_plan_claim=none
```
