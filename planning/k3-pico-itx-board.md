<!-- SPDX-License-Identifier: GPL-3.0-only -->
<!-- Copyright (C) 2026 James Morris <jmorris@namei.org> -->

# K3 Pico-ITX: the second board's facts beside the COM260's (M19's page)

This page holds the facts of the project's second K3 board, a K3
Pico-ITX, each beside the K3 COM260's where the project has that
board's value. The [M19 plan](mvp-m19-plan.md) bounds it: its sections
1, 3, 4, and 8 say what the page holds, and its questions A to E are
the plan's section 4. What the two boards share is cited to [M13's
record](k3-com260-devices.md), the COM260's device facts, by row.

**Status: M19's page, as its result (M19-6).** M19-1 wrote it from the
documents and sources, the look and the read session of the board's
own Linux on 2026-12-09, and the board's console log. The
characterization of 2026-12-11 (input CH) added what U-Boot and the
board do here at the release's boot and at its end, and the campaign
of the same day (input CR, the board record) the probes' facts and
the release's runs. Question C is sections 3 to 5, D section 10, B
section 11, A section 12, and E the list of what is not established.
The plan has no session after the campaign: a later milestone that
needs a fact that this page leaves open measures it under its own
plan.

The page is diagnostic: facts from the vendor's documents and sources,
one board's Linux and console, and the release's images run on it from
U-Boot. The board record is diagnostic bring-up evidence for one K3
Pico-ITX board, its firmware, and its Fedora kernel. Neither the page
nor the record is hardware validation or evidence for a claim of the
project's, and neither changes claim text. Nothing here says that the
MVP supports this board, or any board but the COM260 that its claim
names.

## How to read this page

- Every row holds one fact of this board, its source, the COM260's
  value with that value's source, and whether the two differ.
- The sources' classes are three of M13's (its "How to read this
  page"), document, source, and board-Linux, and four more: console,
  description, characterization, and board record:
  - *document*: the vendor's guide for this board, and the Fedora
    wiki's page for it;
  - *source*: a source tree at a pinned commit, this project's among
    them;
  - *board-Linux*: the board's own Linux in a recorded session: LK, the
    look of 2026-12-09, cited by what it read; RS, the read session of
    2026-12-09, cited by the read's name in the read tool's list
    (`mvp/tools/k3-read-list.txt`);
  - *console*: the board's serial console log, LOG, cited by its boot
    (1 to 6, below) and the line's text;
  - *description*: the responsible human's description of the board,
    as the plan's section 2 gives it;
  - *characterization*: the characterization of 2026-12-11 (CH, the
    plan's rule 4), a recorded session at U-Boot and on the board's
    own Linux, cited by what it did: its preflights, its records of
    the environment, its one typed test boot, and its resets;
  - *board record*: the campaign's record (CR), made by the release's
    board tools as M19-2 changed them (CR, in the inputs below), cited
    by its file, and by its section or run where it has them.
- The COM260's values are cited to the project's records: M13's rows by
  number; release candidate 4's board record (RC4), and in sections 11
  and 12 its runs of the same images; the MVP plan's S3-E.1 (S3E) by
  its statement's number; M5's evidence and plan.
- "Differ" is one of: *same*; *differs*; *same by source*, where the
  code that makes the fact is the same at both boards' tags and the
  fact has not been seen on both; *same so far*, where what has run
  here shows the COM260's value, and more runs could show more; *not
  established*; or "—", where there is nothing to compare. A word may
  be qualified by the fields that it covers, in parentheses: *same
  (the size)*.
- "Inferred" marks an inference, with what it rests on. An inference is
  not a fact of the board. "Seen" marks what was observed, and "By
  source" what a reading of a source says.
- No identifier is on this page: the identity data's values, the
  serial numbers, the addresses of the network ports, the memory's part
  number, the file systems' identifiers, U-Boot's environment's values,
  the kernel's command line, and the memory map's reservations stay in
  the private records (the plan's rule 7). The names of the
  environment's variables are given where they matter.
- Addresses are written as the vendor's manual writes them
  (`0xE040_0000`), but in a quoted line or a node's name.
- Row numbers hold from the first draft on: a row added later (EN-09,
  RA-05) takes the next free number of its section, and stands with
  the rows on its topic.

## Inputs, as read

Read on 2026-12-09 between 10:19Z and 11:30Z; CH and CR on 2026-12-11,
after the campaign. Line numbers are those of the commits named here.

| Label | Input | Identity |
| --- | --- | --- |
| UB2 | The vendor's U-Boot and SPL, tag `k3-br-v1.0.2`, the tag that follows the COM260's U-Boot commit (S3E, statement 1) | `spacemit-com/uboot-2022.10` at `6747f87ae4cd359ff6e22daa38b06c3ecc2fecb4` (2026-05-26) |
| UB5 | The same, tag `k3-br-v1.0.5` | `769ed686043d06b65c2863af479e97985e3b0d64` (committed 2026-07-03; the tag made 2026-07-15 06:52:46Z) |
| UB11 | The same, tag `k3-br-v1.0.11`, the branch `k3-br-v1.0.y`'s tip | `7373eca5113a25b1b301f03b11f10839d80116bb` (2026-12-01) |
| OS2, OS5, OS11 | The vendor's OpenSBI at the tags `k3-br-v1.0.2`, `k3-br-v1.0.5`, and `k3-br-v1.0.11` | `spacemit-com/opensbi` at `e5fc30394ac18263fa045dcaef52f86f180ed512` (2026-05-26), `4869910a0aff3d69f0d469d5e1c0ca15cd05a56f` (2026-07-02), and `61cd5319681ead5d8cd025b64df1ef78a8731712` (2026-11-24) |
| ES2 | The real-time firmware, ESOS, tag `k3-br-v1.0.2` | `spacemit-com/esos` at `cd33a1a98d259f51e5cf28e766a532030a94e27d` (2026-05-27) |
| VL | The vendor's Linux; this board's trees under `arch/riscv/boot/dts/spacemit/` | `spacemit-com/linux-6.18`, branch `k3-br-v1.0.y`, at `010bb57f2d13304633364d4e99418d64ac502743` (2026-12-02), a sparse checkout |
| UG | The vendor's *K3 Pico-ITX User Guide*, version 1.4, 2026-11-06 | The vendor's PDF, SHA-256 `7ce42ea2b94a1462dfa07b34e36d73aa0e28548b94935e257ca54171ba6e2660` |
| FWK | The Fedora wiki's page `Architectures/RISC-V/SpacemiT/K3-Pico-ITX` | Revision 793837, 2026-10-29T21:26:38Z |
| LK | The owner's read-only look at the board's own Linux (Fedora Linux 45, kernel `7.3.8-300.0.riscv64.omni.fc45.riscv64`): its device tree as Linux received it, `/proc/mtd`, `lsblk`, the PCI functions, and the kernel's log | Session 2026-12-09, 08:44Z to 08:46Z; the records are private (rule 7) |
| RS | The board's own Linux, the same kernel, read by M13's read tool, `mvp/tools/k3-read.py`, with its fixed list (the tool's and the list's SHA-256 as M13's input BL2 gives them): 33 reads, each `ok`, as the superuser where the list says so, with debugfs mounted, and 6 PCI functions | Session 2026-12-09, 10:12:41Z to 10:12:56Z, from a clean clone at the public `main` `9eb466fe`; the records are private (rule 7) |
| LOG | The board's serial console log, kept by the responsible human through the board's setup: six boots, numbered below | As it stood at 10:40Z on 2026-12-09; only its non-identifying lines are used here; private (rule 7) |
| CH | The characterization (M19-3, the plan's rule 4), with the responsible human at the board: a preflight from the board's own Linux before and after; the release's 13 images staged on the Beryllium partition, each checked by SHA-256 against the release's record; two records of U-Boot's environment at fresh prompts; one typed test boot of the release's GCC `probe-platform`; and five resets, each his | Session 2026-12-11, 19:59:36Z to 20:16:33Z; the records are private (rule 7) |
| CR | The campaign's board record (M19-5): 13 runs of the release's images from U-Boot in one session, each launched by a reset of the responsible human's: its `summary.md`, `platform-record.md`, `mvp/bundle.txt`, `mvp/preflight-after.txt`, and `mvp/serial-log-note.txt`, and each run's `run.txt`, `check.txt`, and `handoff-excerpt.log` | `mvp/results/20261211-pico-itx-m19/`, made by the release's board tools as M19-2 changed them, on their branch from REL's tag, at the commit that `mvp/bundle.txt` names (`source_commit`, `02bc0eed`); the images REL's tag's, by the release's manifest (`images_tag`, `images_manifest`). The session 2026-12-11, from its first preflight (21:54:55Z; `platform-record.md`, "Preflight", `captured_utc`) to its preflight after the restore (22:25:47Z; `mvp/preflight-after.txt`, `captured_utc`); its recorded serial range ends after the 31st reset (22:24:44Z; `mvp/serial-log-note.txt`) |
| REL | The MVP 1.0 release's board tools | Tag `mvp-1.0`, commit `0b2a4367363ab871bf5e84b00a80d38bb3d97221` |
| RC4 | Release candidate 4's board record | `mvp/results/20261105-com260-rc4/`: `preflight.txt`, `platform-record.md`, `mvp/bundle.txt`, `mvp/serial-log-note.txt`, each run's `run.txt`, `check.txt`, and `handoff-excerpt.log` |
| M13, S3E, M5 | [M13's record](k3-com260-devices.md); the [MVP plan](mvp-plan.md)'s S3-E.1; [M5's evidence](mvp-m5-evidence.md) and [plan](mvp-m5-plan.md) | The public line at `9eb466fe` |

The log's six boots:

| Boot | How it began | What ran |
| --- | --- | --- |
| 1 | The log's start | `Autoboot in 0 seconds`: the factory system (Bianbu, kernel 6.18) on the UFS |
| 2 | An event of the responsible human's, with no reboot line | Stopped at U-Boot; commands typed; the factory system |
| 3 | While the factory system ran | Stopped at U-Boot; Fedora booted by typed commands; ended by Fedora's reboot |
| 4 | Fedora's reboot | Stopped at U-Boot; the environment set and saved (EN-07); U-Boot's `reset` typed |
| 5 | U-Boot's `reset` | `Autoboot in 2 seconds`: Fedora; ended by Fedora's reboot |
| 6 | Fedora's reboot | `Autoboot in 2 seconds`: Fedora, running at the look and the read session |

## 1. Processors

| Row | Fact | This board | Source | The COM260 | Differ |
| --- | --- | --- | --- | --- | --- |
| PR-01 | Harts in Linux | Possible, present, and online 0 to 7; none offline | board-Linux; RS, cpus | The same (M13 D-70) | same |
| PR-02 | Their identity | `uarch` `spacemit,x100`; `mvendorid` `0x710`, `marchid` `0x8000000058000002`, `mimpid` `0x33d8a600`; `mmu` `sv39`; one ISA string for all eight, `rv64imafdcvh_...` | board-Linux; RS, cpuinfo | The same values, and the same ISA string, character for character (RC4 `preflight.txt`) | same |
| PR-03 | The tree's harts | Each `cpu@N`: compatible `spacemit,x100`, `riscv`; `mmu-type` `riscv,sv39`; no `status` property; its `riscv,isa-extensions` list of 82 names, `smepmp` not among them | board-Linux; LK, `/cpus` | The same lists (RC4 `preflight.txt`, `dt_cpu`, `dt_cpu_extensions`) | same |
| PR-04 | Topology | `cpu-map`: two clusters of four, harts 0 to 3 and 4 to 7 | board-Linux; LK, `/cpus/cpu-map` | The same (RC4 `preflight.txt`, `dt_cpu_map`, `cpu_topology`) | same |
| PR-05 | Timebase | 24 MHz | board-Linux; LK, `/cpus` | 24 MHz (RC4 `preflight.txt`) | same |
| PR-06 | Harts 8 to 15 | The factory system's kernel brought up 16 harts; Fedora's tree lists 8 | console; LOG boots 1 and 2 (the kernel's line `Brought up 1 node, 16 CPUs`); board-Linux; LK, `/cpus` | The vendor's trees have 16 harts, 8 to 15 without the hypervisor extension; Fedora's 8 (M13 B-04, B-05) | — |
| PR-07 | The guide | 8 cores, 2.4 GHz, RVA23 | document; UG 2.4 | — | — |

## 2. Firmware

| Row | Fact | This board | Source | The COM260 | Differ |
| --- | --- | --- | --- | --- | --- |
| FM-01 | The resident firmware | SBI specification v2.0; implementation ID 1 (OpenSBI), version `0x10006` (1.6) | board-Linux; RS, dmesg | The same (RC4 `preflight.txt`; M13 B-66) | same |
| FM-02 | The SBI extensions that Linux finds | TIME, IPI, RFENCE, SRST, DBCN, HSM, SUSP, and PMU (16 firmware and 18 hardware counters) | board-Linux; RS, dmesg | The same (RC4 `preflight.txt`, Fedora's log) | same |
| FM-03 | The firmware's commit | Not established: no boot prints an OpenSBI banner, and OS2, OS5, and OS11 all report 1.6 | console; LOG; source; OS2, OS5, OS11 `include/sbi/sbi_version.h`:13-14 | The vendor's commit `e4d27728` (S3E, statement 1) | not established |
| FM-04 | Its system reset | The same code at OS2, OS5, and OS11: one reset device for this tree, which asks the real-time firmware (section 5) | source; OS2, OS5, OS11 `lib/sbi/sbi_system.c`, `lib/sbi/sbi_ecall_srst.c`, and the reset driver that M13 C-03 cites | M13 C-03 | same by source |
| FM-05 | The boot path's other firmware | Inferred: the firmware, the real-time firmware's image, and U-Boot from the NOR, since the boot ROM booted the SPL from it (BC-01) and the SPL takes them from the medium that it booted from (S3E, statement 2, by source at UB2); their partitions are there (BC-03) | console; LOG; board-Linux; LK, `/proc/mtd` | From the NOR (S3E, statements 1 and 2) | not established |

## 3. The boot chain (question C)

| Row | Fact | This board | Source | The COM260 | Differ |
| --- | --- | --- | --- | --- | --- |
| BC-01 | The boot ROM's order | A microSD card first (`try sd...`, then `ERROR:   CMD8`), then the NOR, whose part it names by its JEDEC ID (`nor m:0xef d:0x6017`) | console; LOG, every boot | A microSD card before the NOR (S3E, statement 2) | same |
| BC-02 | The NOR's part | `w25q64dw`: 8 MiB, 4 KiB erase blocks (`SF: Detected w25q64dw with page size 256 Bytes, erase size 4 KiB, total 8 MiB`) | console; LOG, every boot | `gd25lq64c`: 8 MiB, 4 KiB erase blocks (S3E, statement 1) | differs |
| BC-03 | The NOR's layout | Six partitions, by name and size, in `/proc/mtd`'s order: `bootinfo` (128 KiB), `fsbl` (512 KiB), `env` (64 KiB), `esos` (1 MiB), `opensbi` (384 KiB), and `uboot` (the rest), 8 MiB in all | board-Linux; LK, `/proc/mtd` | The same names and sizes, in the same order (S3E, statement 1) | same (names and sizes) |
| BC-04 | A microSD slot | None | description | One (the [M11 plan's board addendum](mvp-m11-board-addendum.md)) | differs |
| BC-05 | The SPL's and U-Boot's banners | `U-Boot SPL 2022.10 (Jul 15 2026 - 08:17:41 +0000)`; `U-Boot 2022.10 (Jul 15 2026 - 08:17:41 +0000), Build: jenkins-BSP-build-bsp-deb-463` | console; LOG, every boot; board record; CR, each run's `run.txt` (`spl_banner`, `uboot_banner`): the same two lines in 13 of 13 runs | `... (May 21 2026 - 07:43:32 +0000)`, build `...-395` (RC4, each run's `run.txt`, `spl_banner`, `uboot_banner`) | differs |
| BC-06 | Their source | Not established. They were built 85 minutes after the tag `k3-br-v1.0.5` was made, and three commits beyond the tag carry earlier dates; their log level is not UB11's, which would hide lines that this board prints | source; UB5, UB11 `configs/k3_defconfig` (`CONFIG_LOGLEVEL`: 7 at UB5, 6 at UB11) | The vendor's commit `0dcf0d83` (S3E, statement 1) | not established |
| BC-21 | The guide's other firmware | A UEFI preview image for this board, with NVMe, USB, and UFS boot devices; this board's NOR holds the vendor's U-Boot (BC-05) | document; UG 1.2 | — | — |
| BC-07 | The code of what the release's tools type and read | `cmd/nvme.c`, `cmd/md5sum.c`, `common/hash.c`, `cmd/booti.c`, `cmd/fs.c`, `fs/fs.c`, `boot/bootm.c`, `arch/riscv/lib/bootm.c`, the NVMe drivers, `common/autoboot.c`, `common/console.c`, `env/mtd.c`, and `cmd/nvedit.c`: each the same, by SHA-256, at UB2 and UB5; `CONFIG_CMD_MD5SUM`, `CONFIG_CMD_EXT4`, `CONFIG_CMD_FS_GENERIC`, and `CONFIG_NVME_PCI` set at both | source; UB2, UB5 | UB2 | same by source |
| BC-08 | Those commands on this board | The release's saved boot command runs four: `nvme scan`, `load` of the image from the Beryllium partition, `md5sum` of what it loaded, and `booti` (REL `mvp/tools/k3-env.sh`:97-100). In the log's first three boots, `nvme scan` and `load` from the NVMe drive's FAT and ext4 partitions ran at the prompt, and `booti` booted the factory system's kernel (`Moving Image from ...`, `## Flattened Device Tree blob at ...`); `nvme info`, typed in boot 2, was a setup command, not one of the four. In the characterization's typed test boot, and in each of the campaign's 13 runs by the release's saved boot command, U-Boot read the image's 2,748,416 bytes from the Beryllium partition, `md5sum` printed the staged image's MD5, and `booti` moved the image from `0x1_4000_0000` to `0x1_0800_0000` | console; LOG boots 1 to 3; characterization; CH; board record; CR, each run's `check.txt` (`BE_MVP_UBOOT`) and `run.txt` (`attribution`); source; REL `mvp/tools/k3-env.sh`:97-100 | All four, in every run (M5's evidence; RC4); for each image the same MD5 as here (RC4, each run's `check.txt`) | same |
| BC-09 | The product name | `k3-pico-itx`, read from the identity data by its line; the identity data's other lines are identifiers, left out | console; LOG, every boot | `k3_com260_ifx` (S3E, statement 2) | differs |
| BC-10 | Its tree | The SPL takes the configuration whose name equals the product name; `k3-pico-itx`'s holds `k3-pico-itx.dtb` at UB2, UB5, and UB11. With no match it falls back, printing nothing, to the default, `conf_3`, whose tree is another board's (`k3_deb1`). U-Boot proper keeps the tree that the SPL passed on | source; UB5 `board/spacemit/k3/spl.c`:755-768; `boot/common_fit.c`:72-90; `board/spacemit/k3/configs/uboot_fdt.its`:122, 193, 206-210, 255; `board/spacemit/k3/k3.c`:1136-1149 | `k3_com260_ifx`'s holds `k3_com260_ifx.dtb` (UB2 `uboot_fdt.its`:142, 247; S3E, statement 2) | same by source |
| BC-11 | The model line | `Model: spacemit k3 pico itx board`, that tree's `model`; a fallback's would be `Model: spacemit k3 deb1 board` | console; LOG, every boot; source; UB5 `arch/riscv/dts/k3-pico-itx.dts`:11, `arch/riscv/dts/k3_deb1.dts`:11 | `spacemit k3 com260 ifx board` (UB2 `arch/riscv/dts/k3_com260_ifx.dts`:13) | differs |
| BC-12 | The memory's training | `DDR quick boot consume 9ms`: the saved training record used, no full training, in all six boots | console; LOG boots 1 to 6; source; UB5 `drivers/ddr/spacemit/k3/ddr_init.c`:254, 258 | Quick in 80 logged boots; full, with the record written, in seven boots staged through the boot ROM's USB mode (S3E, statement 3) | same so far |
| BC-13 | The vendor's boot effects and their signs | By source, as on the COM260: a full training's record saved into the NOR at `0x1_0000` (`save DDR training info`, `write ... to spinor @offset 65536`); the flash's status register written at every probe of the part, with no line of its own; the identity data rewritten in S3-E.1's conditions (`reset tlv data`, `generate 4 random ethaddr.`); and three bits of the power chip's register `0xAB` cleared by U-Boot at every boot (`spacemit reboot: read PMIC reg 0xab value 0xf0`). Each of the six boots prints the last line, and none prints the others | source; UB5 `board/spacemit/k3/k3.c`:461-475, 533-551, 764-797, 1680-1720; `board/spacemit/k3/k3-tlvinfo.c`:155-180; `drivers/mtd/spi/spi-nor-core.c`:3719-3730; `drivers/mtd/spi/spi-nor-ids.c`:380-382; console; LOG | S3E, statement 3 | same by source |
| BC-14 | The SPL's fastboot path | At UB5 and UB11, before the memory's training, the SPL reads the same register over I2C8 and clears the same bits; if those three bits read 1, it prints `reboot fastboot: jumping to BROM download mode...` and enters the boot ROM's USB download mode. Its line that reads the register is below the SPL's log level. Whether this board's SPL holds the path: not established (BC-06); no boot printed the line | source; UB5 `board/spacemit/k3/spl.c`:403-484, `include/configs/k3.h`:112-116, `configs/k3_defconfig`:46; console; LOG | Not in UB2's SPL; at UB2, U-Boot proper reads those bits for the same request (`board/spacemit/k3/k3.c`:731-768) | not established |
| BC-15 | The watchdog | U-Boot starts the SoC's watchdog (`WDT:   Started watchdog@d4014000 with servicing (60s timeout)`), and stops it when it hands over to the next stage | console; LOG, every boot; source; UB5 `drivers/watchdog/spacemit_wdt.c`:197-205; `arch/riscv/lib/bootm.c`:53-60 | Observed stopped after U-Boot's boot (the M5 plan: B3 and B5's runs); U-Boot resets through it (M13 C-07) | same by source |
| BC-16 | The autoboot | `Autoboot in 0 seconds` in boots 1 to 4, `Autoboot in 2 seconds` in boots 5 and 6, after the responsible human's setting (EN-07), and at the characterization; stop key `s`, typed by the release's tools after `Autoboot in` (BC-17); the built-in delay 0. The prompt is `=> ` at a line's start, as the release's console tool recognizes it (REL `mvp/tools/k3-uboot.py`:158, `PROMPT_END`); the characterization took its two records of the environment at fresh prompts (CH) | console; LOG; characterization; CH; source; UB5 `configs/k3_defconfig`:41-43; REL `mvp/tools/k3-uboot.py`:158 | `Autoboot in 3 seconds` (RC4, every run's `handoff-excerpt.log` and `load.txt`); the same options (UB2 `configs/k3_defconfig`:40-42); the same prompt and stop key, by which the release's tools stopped every run's autoboot and took its records of the environment (REL `mvp/tools/k3-console.sh`:543-600; RC4 `mvp/bundle.txt`, `env_records`) | same (the prompt, the stop key); differs (the window) |
| BC-17 | Keys typed before the autoboot | U-Boot reads no console input before its autoboot check but in a NOR erase loop (a training record's save). Its serial driver resets the receive FIFO when U-Boot proper probes it, just before the `Core:` line, so keys typed earlier are lost, and keys typed after that line are read by the autoboot check, one each 10 ms | source; UB5 `drivers/serial/ns16550.c`:270, 600; `common/board_r.c`:687-689; `common/autoboot.c`:226-301, 442-481 | The release types `s` after `Autoboot in` (REL `mvp/tools/k3-console.sh`:543-600) | same by source |
| BC-18 | Fedora's boot | U-Boot's EFI support loads the shim from the NVMe drive's first partition (`Booting /EFI\fedora\shimriscv64.efi`), with the tree that U-Boot loads from the drive's second partition; the shim then runs GRUB, and GRUB Fedora's kernel, which receives that tree; boot hart 0. The kernel's own log reports `EFI v2.9 by Das U-Boot` (LK) | console; LOG boots 3, 5, 6; description; board-Linux; LK, the kernel's log, `/chosen` | Boots from U-Boot with Fedora's own tree (M13 D-20, D-55) | — |
| BC-19 | Where U-Boot keeps itself and what `booti` loads | Inferred: below `0x4_0000_0000`, where U-Boot caps its usable memory, since this board's memory reaches beyond it (ME-01). The factory system's boots put their tree just below it (`Loading Device Tree to 00000003f9738000`). The release's boot puts its control tree at `0x3_FBD5_F000`, below that cap, in the characterization's typed test boot and in each of the campaign's 13 runs; there `booti` moved the image to `0x1_0800_0000` (its end `0x1_0829_F000`). U-Boot's 15 reserved ranges (its control tree's reservations, its own reserved regions, its relocation address, and its frame buffer) meet none of the release's staging extents | source; UB5 `board/spacemit/k3/k3.c`:1116-1134, the same at UB2; console; LOG boots 1 and 2; characterization; CH; board record; CR `summary.md` (`fdt`), each run's `check.txt` (`BE_MVP_UBOOT`) | Below its memory's top, `0x3_0000_0000`: the control tree at `0x2_FBD5_D000` (M5's evidence; RC4, each run's `check.txt`), outside the release's extents (the M5 plan) | differs (the tree's address) |
| BC-20 | The release's extents | The monitor's and the guests' within 384 MiB above `0x1_0200_0000`, and U-Boot's load buffer at `0x1_4000_0000` (the plan's section 3). Linux's reservations at its boot meet neither | board-Linux; LK, `/reserved-memory`, compared privately | The same extents (the M5 plan) | — |

## 4. The environment (question C)

| Row | Fact | This board | Source | The COM260 | Differ |
| --- | --- | --- | --- | --- | --- |
| EN-01 | The saved environment | In the NOR's `env` partition, 16 KiB at `0xA0000`: `Loading Environment from mtdENV...`, then the NOR driver's lines, then `OK` | console; LOG, every boot; source; UB5 `configs/k3_defconfig`:5-6, 138 | The same (UB2 `configs/k3_defconfig`:5-6, 136; S3E, statement 1) | same |
| EN-02 | The import of `env_k3.txt` | `227 bytes read in 1 ms` (`0 ms` in one boot), then `load env_k3.txt from bootfs successful`: from the partition named `bootfs` of the factory layout on the UFS, in `board_late_init()`, before the autoboot | console; LOG, every boot; source; UB5 `board/spacemit/k3/k3.c`:952-1029 (the import at :998; `import_env_from_bootfs()`, :1508-1616) | A file of 227 bytes that sets neither `bootcmd` nor any `be_` variable (RC4 `preflight.txt`, `env_k3_bytes`, `env_k3_sets`) | same (the size) |
| EN-03 | What the file can set | Any variable: the import merges the file into the environment, and a variable that it names replaces the saved one | source; UB5 `board/spacemit/k3/k3.c`:1508-1616; `cmd/nvedit.c`:1005 | The same code at UB2 | same by source |
| EN-04 | What it sets here | Not established: the file's content, and which variables it sets. Seen: boots 5 and 6 ran the responsible human's saved boot command after his saved delay (`Autoboot in 2 seconds`), and in the campaign each boot loaded the image that its selection had saved (BC-08) | console; LOG boots 4 to 6; board record; CR, `platform-record.md`, "Runs" (`be_image`, Attribution) | The file sets neither `bootcmd` nor any `be_` variable, as the release's preflight read it from Fedora (RC4 `preflight.txt`, `env_k3_sets`; REL `mvp/tools/k3-preflight.sh`:230) | not established |
| EN-05 | Without the file | U-Boot goes on: a failed load prints `Failed to load 'env_k3.txt'`, and with no `bootfs` partition nothing is printed | source; UB5 `fs/fs.c`:804; `board/spacemit/k3/k3.c`:1508-1616 | The same code at UB2 | same by source |
| EN-06 | The file from Fedora | Fedora binds no driver to the UFS and lists no UFS device, so the release's preflight cannot read the file there (the plan's rule 6). The campaign's preflights, before and after, record `env_k3_device` `absent`, `env_k3_source` `at-uboot`, and `env_k3_check` `AT-UBOOT` | board-Linux; RS, platform (`c0e00000.ufshc`, no driver), kconfig (`CONFIG_SCSI_UFS_SPACEMIT=m`), modules (not loaded); LK, `lsblk`; board record; CR `platform-record.md`, "Preflight" | Read through debugfs (RC4 `preflight.txt`, `env_k3_source`) | differs |
| EN-07 | The responsible human's environment | Made at the prompt in boot 4: the defaults (`env default -af`), then `fdtfile`, `bootdev`, `bootcmd`, and `bootdelay`, the four variables that the Fedora wiki's page sets, then `env save` (`Saving Environment to mtdENV...`); its values are private | console; LOG boot 4; document; FWK | His, in place before release candidate 4's session (RC4 `preflight.txt`) | — |
| EN-09 | The environment at M19's sessions | His (EN-07): the characterization's two records of it at fresh prompts are equal, and the campaign's three are equal byte for byte (no variable varied between them). The campaign's install, its twelve selections, and its restore each completed its `saveenv`, fourteen in all; after the restore, Fedora booted on his saved boot command, unchanged | characterization; CH; board record; CR `mvp/serial-log-note.txt`; `mvp/bundle.txt` (`env_records`, `env_install`, `env_select_01` to `env_select_12`, `env_restore`: each `PASS`) | His, the same way in release candidate 4's session: the records, the install, 18 selections, and the restore each passed (RC4 `mvp/bundle.txt`; `mvp/serial-log-note.txt`) | same |
| EN-08 | The factory environment | No `be_` variable, no second stop key, and no variable of an update or boot-count scheme (`bootcount`, `upgrade_available`, `altbootcmd`, `bootlimit`); its values are private | console; LOG boot 2 (`printenv`, its names alone) | — | — |

## 5. Reset, halt, and shutdown (question C)

| Row | Fact | This board | Source | The COM260 | Differ |
| --- | --- | --- | --- | --- | --- |
| RP-01 | Fedora's reboot | Seen: Fedora's two reboots in the log, which begin boots 4 and 6, restarted the board at once: the boot ROM's first line, `sys: 0x10000200`, follows `reboot: Restarting system`. Before the campaign, under another project's test kernel, run from a one-shot boot entry, Fedora's reboot halted at `reboot: Restarting system`, as that kernel's reboots had that day; the reset button followed it, outside the recorded range | console; LOG boots 4 and 6; board record; CR `mvp/serial-log-note.txt`:24-31 | Halts the board at `reboot: Restarting system` until the reset line is pulsed (REL `mvp/tools/k3-env.sh`:164-170) | differs (the outcome of Fedora's reboot) |
| RP-02 | A restart's path | By source: Linux's SBI restart handler (priority 192) runs before the power chip driver's; OpenSBI's SRST call does not return; its one reset device for this tree asks the real-time firmware, which resets the board by bit 1 of the power chip's register `0x7E` | source; VL `arch/riscv/kernel/sbi.c`:691-698; OS5 `lib/sbi/sbi_ecall_srst.c`:43-47, `lib/sbi/sbi_system.c`:66-87; M13 C-03 to C-05, C-38 | The same path (M13 C-03 to C-05, C-39, C-40) | same by source |
| RP-03 | The real-time firmware's tree for this board | Enables the power chip's node, on the COM260's bus and address (`ri2c2`, `0x41`), with no shutdown GPIO | source; ES2 `bsp/spacemit/platform/rt24/os0_rcpu/pico-itx/dts/k3_rt240_pico_itx.dts`:37-39; `bsp/spacemit/platform/rt24/k3.dtsi`:146-155 | M13 C-05, C-06 | same |
| RP-04 | So | A source-based interpretation: by RP-02's source reading, Linux's reboot asks for the firmware's cold reboot on both boards (on the COM260, if its kernel does as upstream `v7.3` does: M13 C-39, C-40). Which path either board took, and why the outcomes differ (RP-01), are not established | RP-02; M13 C-39, C-40 | — | — |
| RP-05 | Halt and power-off | Seen: after Fedora's halt the board printed nothing, and the power button brought it to U-Boot, in the characterization and at the campaign's start. By the vendor's 6.18 source (VL), a halt and a power-off both run the power chip's power-off: RISC-V's `machine_halt()` runs the power-off handlers before its loop, and the power chip's driver, which the board's kernel binds, sets bit 2 of the chip's register `0x7E` over I2C8 at the default priority, before SRST's power-off at the platform priority (M13 C-38); the kernel's last line is `reboot: System halted` for a halt, `reboot: Power down` for a power-off. That the board's power was off is that source's prediction, not observed; the board's kernel's own source was not read | characterization; CH; board record; CR `mvp/serial-log-note.txt`:12-13; source; VL `arch/riscv/kernel/reset.c`:24-34, `kernel/reboot.c`:8, 315-323, 705-711, `include/linux/reboot.h`:86-90; board-Linux; RS, platform (`spacemit-p1-reboot`), kconfig (`CONFIG_POWER_RESET_SPACEMIT_P1=y`); M13 C-38 | The same driver and options (M13 C-37 to C-40) | same by source |
| RP-06 | The end of the MVP's runs | Seen: after the characterization's typed test boot ended in its shutdown, the board printed nothing until the reset button was pressed; then it booted. In the campaign, after each run's terminal line (a shutdown request, or a fail marker in `reader-write` and `no-inject`), the board did not boot again until he pressed the reset button (31 resets, 31 banners, no finding, no unplanned boot). Inferred: either the board was not off after the run's end, or RST powers on a board in the Shutdown state (RP-07); which of the two: not established. By source, the firmware's shutdown sets bit 2 of the power chip's register `0x7E` (M13 C-04, C-38); what that does to the board's power: not established, as M13 leaves it (its "Not established", item 14) | characterization; CH; board record; CR, each run's `check.txt` (`BE_MVP_RESULT`, `terminal`), `mvp/serial-log-note.txt`:3-10, `mvp/bundle.txt` (`unplanned_boots=0`); M13 C-04, C-38 | Halts the board without powering it off (the plan's section 4) | not established |
| RP-07 | The buttons | PWR: "Short press in Shutdown state: power on"; held 3 s, its LED blinks, and held on, a forced power-off. RST: "Short press: power reset, forces a reboot". FDL: held while power is applied or reset, the flashing mode. In M19's sessions, PWR brought the board to U-Boot after Fedora's halt, and RST brought it back after each run's terminal line and restarted it from U-Boot's prompt (RP-05, RP-06). Whether RST powers on a board in the Shutdown state: not established | document; UG 2.2; characterization; CH; board record; CR `mvp/serial-log-note.txt`, `platform-record.md`, "Resets" | A reset line, driven by the dongle; a pulse did not boot a COM260 that Fedora had powered off (REL `mvp/tools/k3-env.sh`:164-170) | differs |
| RP-08 | U-Boot's `reset` | Restarts the board at once. U-Boot's reset devices: two through the watchdog, then SBI's | console; LOG boots 4 and 5, boot 2 (`dm tree`) | U-Boot resets through the watchdog (M13 C-07) | same (the watchdog's reset) |
| RP-09 | Who resets | The responsible human alone: the board has no reset dongle. The characterization's five resets were his (one by the power button, four by the reset button), and so were the campaign's 31, each at the tool's prompt (one by the power button, thirty by the reset button) | description; characterization; CH; board record; CR `mvp/serial-log-note.txt`, `mvp/bundle.txt` (`resets=human=13 k3ctl=0`, the runs' launches), `platform-record.md`, "Preflight" (`workstation_k3_reset` `human`) | The dongle, by the release's tools (RC4 `mvp/bundle.txt`, `resets=human=0 k3ctl=25`) | differs |

## 6. Memory

| Row | Fact | This board | Source | The COM260 | Differ |
| --- | --- | --- | --- | --- | --- |
| ME-01 | Size | 32 GiB (`DRAM:  32 GiB`). Linux's memory node: from `0x1_0200_0000`, 32 GiB less 32 MiB | console; LOG; board-Linux; LK, `/memory@102000000`; RS, dmesg (`Memory:`) | 8 GiB; the node from the same base, 8 GiB less 32 MiB (RC4 `platform-record.md`, "Memory") | differs |
| ME-02 | The guide | LPDDR5, two 32-bit channels, 6400 MT/s; 16 GB or 32 GB | document; UG 2.4 | — | — |
| ME-03 | Linux's reservations | Kept private (rule 7); they meet none of the release's extents (BC-20) | board-Linux; LK, compared privately | — | — |

## 7. Interrupt controllers

| Row | Fact | This board | Source | The COM260 | Differ |
| --- | --- | --- | --- | --- | --- |
| IC-01 | S-level IMSIC | `0xE040_0000`, 2 MiB; 511 identities, 63 guest identities; hart-index bits 4, guest-index bits 6 | board-Linux; LK, `/soc/interrupt-controller@e0400000`; RS, dmesg | The same (M13 B-15) | same |
| IC-02 | S-level APLIC | `0xE080_4000`, 16 KiB, 512 sources, MSIs to the S-level IMSIC | board-Linux; LK, `/soc/interrupt-controller@e0804000` | The same (M13 B-09) | same |
| IC-03 | M-level IMSIC and APLIC | `0xF100_0000` (64 KiB, 511 identities, hart-index bits 4) and `0xF180_0000` (16 KiB, 512 sources), each with status `reserved` | board-Linux; LK, `/soc/interrupt-controller@f1000000`, `/soc/interrupt-controller@f1800000` | The same (M13 B-07, B-11) | same |
| IC-04 | ACLINT | An MSWI at `0xF181_0000`, an MTIMER at `0xF181_4000`, and an SSWI at `0xF181_C000`; Linux's SSWI driver registers 8 harts, then cannot create its IPIs | board-Linux; LK; RS, dmesg | The same (M13 B-18, B-59) | same |
| IC-05 | Guest interrupt files | KVM: "AIA available with 7 guest external interrupts" | board-Linux; RS, dmesg | The same (M13 B-62) | same |
| IC-06 | Wired sources in use | Through the S-level APLIC, sources 19 (I2C8), 38 (I2C2), 42 (UART0), 58 (GPIO), 72 (DMA), 105, 125, 148, and 149 (USB), 117 (the NOR's controller), and 131 and 276 (GMAC0); 64 and 118 mapped with no handler | board-Linux; RS, irqs, interrupts | Fourteen, another set; 64 and 118 the same (M13 B-52, B-54) | differs |
| IC-07 | MSIs in use | One MSI of port A's root port, nine MSI-X vectors of the NVMe drive, one MSI-X vector of the Ethernet controller behind port C, and one MSI of the Wi-Fi card | board-Linux; RS, irqs | The same, but for the Ethernet controller (M13 B-55) | differs |
| IC-08 | Through the GPIO block | One edge interrupt: the embedded controller's | board-Linux; RS, irqs | Two: the microSD card's detect line and the Type-C controller's (M13 B-56) | differs |
| IC-09 | Local interrupts | Handlers for 5 (the S-mode timer), 12 (KVM's), and 13 (the PMU's) | board-Linux; RS, irqs | The same (M13 B-57) | same |

## 8. The device tree's devices

| Row | Fact | This board | Source | The COM260 | Differ |
| --- | --- | --- | --- | --- | --- |
| DT-01 | Where Linux's tree comes from | Fedora's `k3-pico-itx.dtb` of the running kernel, 45,580 bytes: every node and property of it is in Linux's tree with the same value, but its memory node; the rest is of the kinds that U-Boot adds (`/chosen`'s properties, a boot-hart property, a memory node, the reserved-memory nodes, the chip's eFuse values, and properties that identify the board, the chip, and an Ethernet port, left out) | board-Linux; RS, boot-files, boot-dtb, and device-tree, compared property by property; console; LOG boot 6 (`45580 bytes read`) | The same with `k3-com260-ifx.dtb` (M13 D-51 to D-55) | same |
| DT-02 | Fedora's K3 trees | `k3-com260-ifx.dtb`, `k3-deepcomputing-fml13v05.dtb`, and `k3-pico-itx.dtb` | board-Linux; RS, boot-files | The same three (M13 D-51) | same |
| DT-03 | Model and compatible | `SpacemiT K3 Pico-ITX`; `spacemit,k3-pico-itx`, `spacemit,k3` | board-Linux; LK, `/` | `SpacemiT K3 CoM260 IFX` (Fedora's `k3-com260-ifx.dtb`, RS, boot-dtb) | differs |
| DT-04 | `/soc`'s nodes | 88, the same set as the COM260's | board-Linux; LK; RS, boot-dtb | 88, in Fedora's `k3-com260-ifx.dtb` of this board's kernel (RS, boot-dtb) | same |
| DT-05 | Enabled here and disabled there | The NOR's controller (`spi@d420c000`), the eSPI controller (`espi@cac8c000`), PCIe port C (`pcie@80800000`), two PHYs (`phy@81800000`, `phy@81b00000`), two USB controllers (`usb@81700000`, `usb@81a00000`), GMAC0 (`ethernet@cac80000`), and a PWM controller (`pwm@d4020c00`) | board-Linux; LK; RS, boot-dtb | Disabled (Fedora's `k3-com260-ifx.dtb`; the plan's section 3, against the COM260's tree as Linux received it) | differs |
| DT-06 | Disabled here and enabled there | The microSD card's controller (`mmc@d4280000`), I2C0 (`i2c@d4010800`), I2C6 (`i2c@d4018800`), PCIe port D (`pcie@80c00000`), and GMAC1 (`ethernet@cac82000`) | board-Linux; LK; RS, boot-dtb | Enabled (the same) | differs |
| DT-07 | No watchdog node and no IOMMU node | — | board-Linux; LK | The same (M13 C-09; IO-01) | same |
| DT-08 | The tree at the two sessions | The same, property for property, but for the `name` properties that `/proc` adds | board-Linux; LK and RS, device-tree, compared | — | — |

## 9. Storage and IOMMU

| Row | Fact | This board | Source | The COM260 | Differ |
| --- | --- | --- | --- | --- | --- |
| ST-01 | The NVMe drive | Behind PCIe port A. On 2026-12-09, three partitions: FAT at `/boot/efi`, ext4 at `/boot`, and Btrfs at `/`, `/home`, and `/var`; no Beryllium partition. At the campaign's preflights, the Beryllium partition too: partition 4, ext4, 1,073,749,504 bytes, not mounted | board-Linux; RS, pci, mounts; LK, `lsblk`; board record; CR `platform-record.md`, "Preflight" | Behind port A, with the Beryllium partition, partition 6, ext4, 1,073,741,824 bytes, not mounted (RC4 `preflight.txt`) | differs (the partition's number and size) |
| ST-02 | The UFS | The guide: UFS 2.2, 128 GB or 256 GB. It holds the factory system (`Try to boot from scsi0 ...`) and the `bootfs` partition (EN-02); Fedora lists it not (EN-06) | document; UG 2.4; console; LOG boots 1 and 2 | Fedora binds `ufshcd-spacemit` to it (M13 D-63) | differs |
| ST-03 | The NOR from Linux | Linux binds the NOR's controller (`fsl-quadspi`) and the flash (`spi-nor`, `spi0.0`), and lists its six partitions (BC-03); MTD built as modules, both loaded | board-Linux; RS, platform, i2c-spi, kconfig, modules; LK, `/proc/mtd` | No SPI device (M13 D-68) | differs |
| ST-04 | M.2 slots | M-key, 2280 NVMe, PCIe Gen3 x4 (x2 when the B-key slot holds an SSD); B-key, 2242 or 3042, PCIe Gen3 x2 and USB | document; UG 2.3.4, 2.4 | — | — |
| IO-01 | IOMMU | No IOMMU node; Linux registers no IOMMU and no IOMMU group, and no platform device or PCI function has one; the driver built in (`CONFIG_RISCV_IOMMU=y`) | board-Linux; LK; RS, iommu, platform, pci, kconfig | The same (M13 A-81; A-131 to A-133) | same |
| IO-02 | The PCIe driver's IOMMU bypass | No line of the PCIe driver on it in the kernel's log | board-Linux; RS, dmesg | The same (M13 A-134) | same |

## 10. The board's Linux (question D)

The read list of M13's read tool, on this board, beside the COM260's
session of 2026-11-23 (M13's input BL2). Rows that the sections above
hold are not repeated.

| Row | Fact | This board | Source | The COM260 | Differ |
| --- | --- | --- | --- | --- | --- |
| LX-01 | Kernel | `7.3.8-300.0.riscv64.omni.fc45.riscv64`, Fedora Linux 45 | board-Linux; RS, uname, os-release | `7.3.1-300.0.riscv64.omni.fc45.riscv64` (M13 BL2) | differs |
| LX-02 | The reads | 33, each `ok`: the list's, with one configuration-space read for each of 6 PCI functions | board-Linux; RS | The same list, with 5 PCI functions (M13 BL2) | differs |
| LX-03 | KVM | The hypervisor extension; Sv39x4 as its highest G-stage mode; 14 VMID bits | board-Linux; RS, dmesg | The same (M13 B-61) | same |
| LX-04 | PCI functions | Six: three root ports (`pcieport`, no reset method, a 32-bit DMA mask), the NVMe drive (`nvme`; FLR and bus reset; 64-bit), an Ethernet controller behind port C (`r8169`; bus reset; 64-bit), and the Wi-Fi card behind port E (`rtw89_8852be`; FLR and bus reset; 36-bit) | board-Linux; RS, pci | Five: the root ports of A, D, and E, the NVMe drive, and the Wi-Fi card (M13 D-61, C-46 to C-48, A-137) | differs |
| LX-05 | PCIe controllers | `spacemit-k1-pcie` binds ports A, C, and E; its regions: 31 outbound and 31 inbound on A, 16 and 16 on C and on E | board-Linux; RS, platform, dmesg | Ports A, D, and E; 31 and 31 on A, 16 and 16 on D and on E (M13 D-57, A-139) | differs |
| LX-06 | USB | `dwc3-generic-plat` binds five controllers; Linux registers four xHCI hosts | board-Linux; RS, platform | Three controllers and two xHCI hosts (M13 D-62) | differs |
| LX-07 | Ethernet | GMAC0 (`spacemit-dwmac`), and the PCIe controller of LX-04 | board-Linux; RS, platform | GMAC1 (M13 D-63) | differs |
| LX-08 | An embedded controller | On the eSPI bus (`spacemit-k3-espi`): `google,cros-ec-espi`, bound by `cros_ec_espi`, with its PWM, GPIO, LED, real-time clock, hardware-monitor, and character-device drivers. The guide: an "Onboard EC management system" | board-Linux; RS, platform; LK, the tree; document; UG 2.4 | None (its eSPI controller disabled) | differs |
| LX-09 | I2C | On I2C2, a 256-byte EEPROM (`at24`, `24c02`) at `0x50`; on I2C8, the power chip (`simple-mfd-i2c`, with its reboot, regulator, and real-time clock drivers) at `0x41`. I2C1's node is enabled, with no driver bound | board-Linux; RS, i2c-spi, platform | I2C0 the Type-C controller; I2C1 and I2C2 an EEPROM each; I2C6 a temperature sensor; I2C8 the power chip (M13 D-67) | differs |
| LX-10 | Regulators | The power chip's 17 (`buck1` to `buck6`, `aldo1` to `aldo4`, `dldo1` to `dldo7`), and two fixed ones (`AUX_VCC3V3`, `AUX_VCC5V`) | board-Linux; RS, regulators | The 17, and four fixed ones (M13 C-55, C-56) | differs |
| LX-11 | Other drivers bound | UART0 (`of_serial`), GPIO (`spacemit-gpio`), pins (`k1-pinctrl`), DMA (`mmp-pdma`), five clock and reset units (`spacemit,k3-ccu`), the S-level IMSIC and APLIC, and the PWM controller (`pxa25x-pwm`) with a fan (`pwm-fan`) | board-Linux; RS, platform | The same but the PWM and the fan (M13 D-64 to D-66) | differs |
| LX-12 | Not bound | The UFS host (its driver built as a module, not loaded); the thermal sensor (`k3_thermal` cannot register it, `-19`); the ACLINT's three nodes | board-Linux; RS, platform, dmesg, kconfig, modules | `ufshcd-spacemit` and `k3_thermal` bound; the ACLINT's nodes not (M13 D-63, D-64, D-66) | differs |
| LX-13 | Watchdog | Linux registers no watchdog device; the kernel has no option for this SoC's watchdog; its clocks' gates read off; the embedded controller's watchdog driver is a module (`CONFIG_CROS_EC_WATCHDOG=m`), not loaded | board-Linux; RS, classes, kconfig, clk-summary, modules | The same, without the embedded controller (M13 C-41 to C-43) | same |
| LX-14 | Clocks and power | "Not disabling unused clocks"; `hdma_clk` enabled; no generic power domain | board-Linux; RS, dmesg, clk-summary, genpd-summary | The same (M13 C-51, C-53, C-54) | same |
| LX-15 | VFIO | Modules (`CONFIG_VFIO=m`, `CONFIG_VFIO_PCI=m`), none loaded | board-Linux; RS, kconfig, modules | The same (M13 D-69) | same |
| LX-16 | File systems that the release's preflight uses | `/tmp` is a tmpfs; debugfs is mounted at `/sys/kernel/debug` | board-Linux; RS, mounts | The preflight read `env_k3.txt` through debugfs (RC4 `preflight.txt`) | — |

## 11. The probes' facts (question B)

The release's four probe images read them as booted (the plan's
question B), each run once with GCC in the campaign: `probe-platform`
(run `20261211T220722Z`), `probe-vmid-distinct` (`20261211T221405Z`),
`probe-vmid-shared` (`20261211T221446Z`), and `probe-console-input`
(`20261211T221556Z`). This board's values are those runs' (CR
`platform-record.md`, "Probe images", and each run's `check.txt`, its
`BE_MVP_PROBE_VALUES` lines). The characterization's typed test boot
of `probe-platform` gave the same results as the campaign's run in
what CH reports: harts 1 to 7 stopped; Sv39x4 alone accepted, with 14
VMID bits; the three guest-page-fault rows; 100 of 100 IPIs each way;
no stale read in 10,000 iterations, fenced or not. CH gives its IPI
times only as within two ticks of the COM260's, and they are not on
this page: PB-04's times are the campaign's. The COM260's values are
release candidate 4's cold-boot runs of the same images,
`20261105T222530Z`, `20261105T222559Z`, `20261105T222628Z`, and
`20261105T222656Z` (RC4 `platform-record.md`, "Probe images", and
each run's `check.txt`).

| Row | Fact | This board | Source | The COM260 | Differ |
| --- | --- | --- | --- | --- | --- |
| PB-01 | HSM: harts 1 to 7 at the prelude, and hart 1's start | All `STOPPED` at the prelude (`status=1:1,2:1,3:1,4:1,5:1,6:1,7:1`). Hart 1 started through HSM (`BE_MVP:08 HART_STARTED hart=1 domain=0 result=0 status=0`), then `BE_MVP:09 HART_READY` and `BE_MVP:10 DOMAIN_ENTERED`. The other harts' states were read; no stop operation was tested | board record; CR, run `20261211T220722Z`; `platform-record.md`, "Probe images" | The same lines, character for character (RC4, run `20261105T222530Z`; `platform-record.md`, "Probe images") | same |
| PB-02 | `hgatp`: G-stage modes and VMID width | Sv39x4 is accepted, with 14 VMID bits (its readback `0x83fff00000102014`: Sv39x4, VMID `0x3fff`); Sv48x4 and Sv57x4 read back Bare (`0x3fff00000102014`). Linux finds Sv39x4 and 14 bits too (LX-03) | board record; CR, run `20261211T220722Z` (`hgatp`) | The same values (RC4, run `20261105T222530Z`). After a kexec, M0's record read Sv39x4 back for both (CR `platform-record.md`, "Probe images") | same |
| PB-03 | A G-stage fault: `htval` and `htinst` | For a load, a store, and a fetch at GPA `0x9000_0000`: `htval` `0x24000000`, the GPA shifted right by 2; `htinst` `0x3303`, `0x3023`, and `0x0`; every field of the three rows the COM260's | board record; CR, run `20261211T220722Z` (`gpf-load`, `gpf-store`, `gpf-fetch`) | `htval` = the GPA shifted right by 2 for a load, a store, and a fetch; `htinst` `0x3303`, `0x3023`, and `0x0` (RC4, run `20261105T222530Z`) | same |
| PB-04 | IPIs | 100 of 100 delivered in HS-mode, and 100 of 100 to a guest. Their times in ticks, the least, the median, and the most: `0x1e`, `0x1f`, and `0x37` in HS-mode; `0x21`, `0x21`, and `0x25` to a guest | board record; CR, run `20261211T220722Z` (`ipi-hs`, `ipi-vs`) | 100 of 100 in each; `0x1f`, `0x1f`, and `0x3c` in HS-mode; `0x21`, `0x22`, and `0x24` to a guest (RC4, run `20261105T222530Z`) | differs (the times, by at most 5 ticks) |
| PB-05 | The ordering probe | 0 stale reads in 10,000, unfenced and fenced | board record; CR, run `20261211T220722Z` (`order-unfenced`, `order-fenced`) | 0 stale reads in 10,000, unfenced and fenced (RC4, run `20261105T222530Z`) | same |
| PB-06 | VMID tagging | Two VMIDs: the second root's value after the switch, `0x5a5a5a5a5a5a5a5a` (tagging); one VMID shared: the first's, `0xa5a5a5a5a5a5a5a5` (a translation cached) | board record; CR, runs `20261211T221405Z` (`vmid-distinct`) and `20261211T221446Z` (`vmid-shared`) | The same values (RC4, runs `20261105T222559Z` and `20261105T222628Z`) | same |
| PB-07 | The firmware console's input class | Not read: nothing was typed to `probe-console-input`, which polled the console 2,049 times and read no byte, and the record holds no typed characterization | board record; CR, run `20261211T221556Z` (`console-input-total`); `platform-record.md`, "Console input on K3" | From M7's record (the plan's Q15); release candidate 4's run of the image read no byte either (RC4, run `20261105T222656Z`) | not established |

## 12. The release on this board (question A)

The campaign ran the plan's rule 5 list: thirteen runs of the
release's images as tagged, in one session, each launched by a reset
of the responsible human's (RP-09). Each passed as declared: 13 of 13
runs, each a distinct boot from system reset on boot hart 0, with no
stop and no unplanned boot (CR `platform-record.md`, "Runs";
`summary.md`; `mvp/bundle.txt`, `runs=13 pass=13 fail=0 refused=0
stop=0` and `unplanned_boots=0`). The preflights before and after read
the same Fedora kernel and the same firmware identity, and their
verdict lines are equal (CR `platform-record.md`, "Preflight";
`mvp/serial-log-note.txt`). The COM260's values are release candidate
4's runs of the same images, where each passed as declared (RC4
`platform-record.md`, "Runs", and each run's `check.txt`).

The markers were compared in their order. In each of the 13 runs, the
sequence of the monitor's markers in the run's `handoff-excerpt.log`
(each `BE_MVP:NN NAME`, its number and name, in order, the values set
aside) equals that of each of release candidate 4's runs of the same
image, the runs matched by the image's SHA-256 in each `run.txt`: 19
of release candidate 4's runs in all, every one equal (board record;
CR, each run's `run.txt` and `handoff-excerpt.log`; RC4, the same
files).

| Row | Runs | This board | Source | The COM260 | Differ |
| --- | --- | --- | --- | --- | --- |
| RA-01 | `probe-platform`, `probe-vmid-distinct`, `probe-vmid-shared`, `probe-console-input` (GCC) | Each passed (`PASS terminal=shutdown-requested`; section 11) | board record; CR `platform-record.md`, "Runs"; each run's `check.txt` | Each passed (RC4) | same (verdicts, markers) |
| RA-02 | `two-guests`, `te-poc`, and `anchor`, each once with GCC and once with Clang | Each passed (runs `20261211T221718Z` and `20261211T221759Z`, `20261211T221855Z` and `20261211T221939Z`, `20261211T222020Z` and `20261211T222112Z`), and each scenario's GCC run and Clang run gave the same counts: `two-guests` `exits_g0=157 exits_g1=157 records=138 wakes=2 alternations=125`; `te-poc` `exits_g0=162 exits_g1=165 denials_g0=1 denials_g1=2 records=146 wakes=2 alternations=127`; `anchor` `exits_g0=247 exits_g1=132 denials_g0=4 denials_g1=1 mgmt_g0=13 mgmt_g1=2 records=174 wakes=16 alternations=122`. Each scenario's counts here, all of them, are those of at least one of release candidate 4's runs of the same scenario. The longest runs, by the `BE_MVP:13` ticks: `0x26d1f10` (`two-guests`, `20261211T221718Z`), `0x26d2f5a` (`te-poc`, `20261211T221855Z`), and `0x59b507c` (`anchor`, `20261211T222112Z`), which are 1.696 s, 1.696 s, and 3.919 s at 24 MHz | board record; CR `platform-record.md`, "Scenario runs", "te-poc runs", and "anchor runs"; each run's `check.txt` (`BE_MVP_COUNTS`; `BE_MVP_COSTS`, `hart0_run_ticks`, the `BE_MVP:13` ticks) | Each scenario ran four times, three with GCC and one with Clang, and passed in each (RC4 `platform-record.md`, "Scenario runs", "te-poc runs", and "anchor runs"). `two-guests` gave this board's counts in all four. The counts that differ are exits: `te-poc`'s `exits_g0` was 163 in `20261105T223004Z`, and its `exits_g1` 167 in `20261105T223039Z` (Clang), while `20261105T222928Z` and `20261105T222944Z` gave this board's 162 and 165; `anchor`'s `exits_g1` was 129 in `20261105T223127Z` and `20261105T223227Z` (Clang), and this board's 132 in `20261105T223109Z` and `20261105T223150Z`; every other count is this board's. The longest runs' ticks: `0x26d1f12` (`20261105T222803Z`, 2 more than here), `0x26d2f5a` (`20261105T222944Z`, the same), and `0x59b4ee2` (`20261105T223127Z` and `20261105T223150Z`, 410 fewer than here); the same seconds, to the millisecond (RC4, each run's `check.txt`) | same (verdicts, markers) |
| RA-03 | `reader-write` and `no-inject` (GCC), each failing as declared | Each passed as declared (`PASS terminal=fail-marker`): `reader-write` (`20261211T222200Z`) ended `BE_MVP:FAIL gstage` with the COM260's `DETAIL` line; `no-inject` (`20261211T222239Z`) ended `BE_MVP:FAIL guest-page-fault`, its `DETAIL` line the COM260's but for `tval` and `exits`: `tval=0x3f82fe5000` and `exits=94` here, `tval=0x3f87f67000` and `exits=91` in release candidate 4's run, `20261105T223357Z` | board record; CR `platform-record.md`, "Other runs"; each run's `check.txt` | Each passed as declared (RC4 `platform-record.md`, "Other runs": `reader-write`, `20261105T223328Z`; `no-inject`, `20261105T223357Z`) | same (verdicts, markers); differs (`no-inject`'s `tval` and `exits`) |
| RA-04 | `two-guests-shell` (GCC), its session typed | Passed (`20261211T222320Z`): its session file, `shell.json`, typed in 16 steps, 100 keys; the capture checker counted 100 bytes read, `g0=43,g1=46` delivered, and `bad-sequence:1` dropped, and the bytes read equal the keys typed, as on the COM260. Its `records=134 alternations=111` are the COM260's too; its exits and wakes differ: `exits_g0=349 exits_g1=391 wakes=642` here, `exits_g0=342 exits_g1=367 wakes=532` in release candidate 4's run, `20261105T223604Z`. Its time, by the `BE_MVP:13` ticks: `0xb22cbb2` here (7.785 s at 24 MHz), `0x96ccac5` there (6.589 s) | board record; CR `platform-record.md`, "Console input on K3"; the run's `check.txt` (`BE_MVP_COUNTS`; `BE_MVP_COSTS`, `hart0_run_ticks`) | Passed, with the same session's accounting (RC4 `platform-record.md`, "Console input on K3"; the run's `check.txt`) | same (verdict, markers, the session's accounting); differs (exits, wakes, time) |
| RA-05 | The measurement log | In the 12 runs whose log closes, each record, in order, and the three register reports (at the barrier, at the terminal line, and replayed) equal those of release candidate 4's runs of the same image, and each record equals the image's reference. `reader-write` fails before measurement in both records, with no record and no register sample at the barrier or the terminal line (`none`), as its contract declares (`v2/pre-measurement`; CR and RC4, the run's `check.txt`, `BE_MVP_LOG` and `BE_MVP_LOG_REGISTERS`). The comparison is of the records' and the registers' values (each run's `BE_MVP_LOG_RECORD` and `BE_MVP_LOG_REGISTERS` lines), not of the checker's whole text or of times. The reference manifests that each run's `BE_MVP_LOG` line names differ in their digest in all 13 runs: a reference names, among other things, the source commit that made it (REL `mvp/tools/gen-reference.py`:13-18), and the two records name different source commits (each `mvp/bundle.txt`, `source_commit`). In the 12 runs whose log closes, the log exports' digests are equal | board record; CR `platform-record.md`, "The measurement log"; each run's `check.txt` (`BE_MVP_LOG`, `BE_MVP_LOG_RECORD`, `BE_MVP_LOG_REGISTERS`) | The log judged in each of its 25 runs (RC4 `platform-record.md`, "The measurement log"; each run's `check.txt`) | same (records, registers) |

## Not established (question E)

What M19 leaves open, each with its reason. The characterization and
the campaign settled the rest: the environment as M19's sessions find
it (EN-09), where U-Boot puts the release's control tree (BC-19), and
questions B and A (sections 11 and 12).

1. **The commit of this board's SPL and U-Boot** (BC-06): no published
   image of that build was read, and the NOR is not read (the plan's
   rule 1 and Q11).
2. **The commit of its OpenSBI** (FM-03), and of its real-time
   firmware: no boot prints either's banner, and OS2, OS5, and OS11
   report the same version. The reset path was read at OS2, OS5, OS11,
   and ES2 alone.
3. **The content of `env_k3.txt`, and which variables it sets**
   (EN-04): Fedora here cannot read the UFS, and the tools do not open
   it. Seen: boots 5 and 6 ran the responsible human's saved boot
   command after his saved delay, and in the campaign each boot loaded
   the image that its selection had saved.
4. **Whether the board is off or halted after the MVP's runs end**
   (RP-06): after each run's terminal line, no boot followed until the
   reset button was pressed, and in M19's sessions only that button
   followed it; whether RST powers on a board in the Shutdown state is
   not established either (RP-07), nor what the power chip's shutdown
   bit does to the board's power (as M13 leaves it, its "Not
   established", item 14).
5. **Whether Fedora's halt and power-off power this board off**
   (RP-05). Seen: after its halt the board printed nothing, and the
   power button brought it to U-Boot. That its power was off is the
   prediction of the vendor's 6.18 source alone; the board's kernel's
   own `arch/riscv/kernel/reset.c` was not read.
6. **Which path Linux's reboot took on either board, and why the
   outcomes differ** (RP-01, RP-04): Fedora's reboot restarted this
   board and halts the COM260; by source both ask for the firmware's
   cold reboot. Why another kernel's reboot halted here is not
   established either.
7. **Why Fedora binds no driver to the UFS host and to I2C1** (LX-09,
   LX-12).
8. **Keys typed before the `Core:` line** (BC-17): by source alone.
9. **The firmware console's input class** (PB-07): the campaign typed
   nothing to the probe that reads it (the plan's Q15).
10. **What the boot ROM checks, the eFuses' state, and the cores'
    PMP**, as S3-E.1 left them open for the COM260 (S3E, statement
    7). For the PMP, two gaps:
    - (a) on this board, no M-mode read of the PMP's capability (the
      number of entries, their grain, and Smepmp), which only M-mode
      can read: none of the project's M-mode code has run here. On the
      COM260 the banner of the project's own firmware build reported
      sixteen entries, a grain of 4 KiB, and 38 address bits for its
      boot hart (the [hardware roadmap](riscv-security-hardware.md)),
      which is that firmware's report, not the resident firmware's;
    - (b) on either board, no record of the PMP entries that the
      resident firmware programs or locks at its handoff, which MVP
      1.0 relies on.
