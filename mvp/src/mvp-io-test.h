/* SPDX-License-Identifier: GPL-3.0-only */
/*
 * Copyright (C) 2026 James Morris <jmorris@namei.org>
 *
 * Purpose: io-service's test images (planning/mvp-m15-design.md, section 5,
 *          and section 8, item 3's test code): hart 0's canary pages and
 *          their pattern; the receivers, each hart's interrupt files armed
 *          so that a message to one shows in hgeip or mip and traps
 *          nothing; the owner's file snapshots in its unit state's test
 *          area; the leaves that the PASS, LEAF_MODEL, and LEAF_SERVED
 *          switches give; and REACH's entries and MSI_H1's entry in the
 *          unit's tables (BE_MVP_IO_TEST_<SWITCH>).
 * Trust:   test code: compiled into io-service's test images
 *          (BE_MVP_IO_TEST) alone, which no accepted image is.
 * Scope:   io-service's test images.
 */

#ifndef BE_MVP_IO_TEST_H
#define BE_MVP_IO_TEST_H

#include "mvp-unit.h"
#include "mvp-unit-state.h"

#if !defined(BE_MVP_IO_SERVICE) || !defined(BE_MVP_IO_TEST)
#error "mvp-io-test.h is io-service's test images' alone"
#endif
#if defined(BE_MVP_IO_TEST_PASS) && defined(BE_MVP_IO_TEST_LEAF_MODEL)
#error "PASS and LEAF_MODEL each build the owner's root entry 0"
#endif

/*
 * The canaries: the first pages of the served VS domain's window, by host
 * address, each word its pattern (ASCII CANARY) xor its own address,
 * written by hart 0 after the measurement and before the barrier.
 */
#define BE_MVP_IO_T_CANARY_HPA		BE_MVP_C(0x110000000)
#define BE_MVP_IO_T_CANARY_PAGES	BE_MVP_C(8)
#define BE_MVP_IO_T_CANARY		BE_MVP_C(0x43414e4152590000)

/*
 * The S APLIC's receiver: source 35 (no device's) edge-triggered, its
 * target hart 0's S file with identity 35, and not enabled, so that a
 * write of 35 to setipnum_le shows in setip and sends nothing.
 */
#define BE_MVP_IO_T_RECEIVER_SOURCE	BE_MVP_C(35)
#define BE_MVP_IO_T_EDGE1		BE_MVP_C(4)

/*
 * A test image's run budget, in place of the layout's: 2^28 ticks, which
 * bounds the rows whose owner never ends (mvp-runtime.c).
 */
#define BE_MVP_IO_T_RUN_BUDGET		BE_MVP_C(0x10000000)

/*
 * The owner's guest interrupt file read into its unit state's test area,
 * in mvp-unit.c's register order (eidelivery, eithreshold, eip0 to eip6,
 * eie0 to eie6), then, last, the snapshot's mark, SNAP_MARK xor the
 * area's offset, so that a snapshot that was never taken shows none: at
 * its stop, before the stop (END).
 */
#define BE_MVP_IO_T_SNAP_END		BE_MVP_C(0x180)
#define BE_MVP_IO_T_SNAP_WORDS		BE_MVP_C(11)
#define BE_MVP_IO_T_SNAP_MARK		BE_MVP_C(0x534e415000000000)

/*
 * HOLD: the owner waits this many ticks after its route's controls and
 * before READY, then snapshots its file at the test area's HOLD.
 * SEED_PENDING: hart 0 writes identity SEED_ID to the owner's guest
 * interrupt file 1 (the derived MSI entry's page), before the starts.
 */
#define BE_MVP_IO_T_SNAP_HOLD		BE_MVP_C(0x100)
#define BE_MVP_IO_T_HOLD_TICKS		BE_MVP_C(0x1000000)
#define BE_MVP_IO_T_OWNER_FILE		BE_MVP_C(0x28011000)
#define BE_MVP_IO_T_SEED_ID		BE_MVP_C(200)

/*
 * The handoff's failures (NC-47): DDTP_REFUSED's mode, reserved, which
 * the model refuses; SLOW_ARM's delay of the arming, twice hart 0's
 * bound; NOWAIT's hold of hart 0's shutdown after its failure.
 */
#define BE_MVP_IO_T_DDTP_MODE		BE_MVP_C(0xf)
#define BE_MVP_IO_T_SLOW_TICKS		BE_MVP_C(0x2000000)
#define BE_MVP_IO_T_NOWAIT_TICKS	BE_MVP_C(0x4000000)

/*
 * OWNERFAIL: the owner's hart fails (class controls, the test register
 * unit-test) at the exit after this many, its count the DETAIL's
 * readback.
 */
#define BE_MVP_IO_T_OWNERFAIL_EXITS	BE_MVP_C(64)

/*
 * END_FAIL: the owner's hart fails (class controls, the test register
 * unit-test, readback 1) at its guest's system shutdown, in place of it;
 * hart 0's shutdown after its failure is held as NOWAIT's, without
 * NOWAIT's other half.
 */
#define BE_MVP_IO_T_END_FAIL_READBACK	BE_MVP_C(1)
#if defined(BE_MVP_IO_TEST_END_FAIL) && \
	(defined(BE_MVP_IO_TEST_OWNERFAIL) || defined(BE_MVP_IO_TEST_NOWAIT))
#error "END_FAIL goes with neither OWNERFAIL nor NOWAIT"
#endif

/*
 * PASS: the configuration window's buses 0 and 1 in one 2 MiB leaf of the
 * owner's root; LEAF_MODEL: the IOMMU model's register page in one 4 KiB
 * leaf; each from root entry 0 through a level-1 page (and, for
 * LEAF_MODEL, a level-0 page) in the owner's hart mailbox, at the pages
 * that a hostile-monitor image's hook uses (mvp-breach.h), which no test
 * image with these switches has. LEAF_SERVED gives the served VS domain
 * BAR0's leaves, as the owner's (mvp-runtime.c's walk_root()).
 */
#define BE_MVP_IO_T_PASS_GPA		BE_MVP_C(0x30000000)
#define BE_MVP_IO_T_PASS_BYTES		BE_MVP_C(0x200000)
#define BE_MVP_IO_T_LEAF_GPA		BE_MVP_C(0x3010000)
#define BE_MVP_IO_T_LEAF_BYTES		BE_MVP_C(0x1000)
#define BE_MVP_IO_T_L1_OFFSET		BE_MVP_C(0x9000)
#define BE_MVP_IO_T_L0_OFFSET		BE_MVP_C(0xc000)

_Static_assert(BE_MVP_IO_T_SNAP_END + 8U * BE_MVP_IO_T_SNAP_WORDS <=
	       BE_MVP_UNIT_STATE_BYTES &&
	       BE_MVP_IO_T_SNAP_HOLD + 8U * BE_MVP_IO_T_SNAP_WORDS <=
	       BE_MVP_IO_T_SNAP_END &&
	       BE_MVP_IO_T_CANARY_HPA == BE_MVP_G0_HPA &&
	       BE_MVP_IO_T_CANARY_HPA + BE_MVP_IO_T_CANARY_PAGES * 0x1000U <=
	       BE_MVP_KERNEL_GPA - BE_MVP_GUEST_GPA + BE_MVP_G0_HPA &&
	       BE_MVP_IO_T_PASS_GPA == BE_MVP_UNIT_CONFIG_GPA &&
	       BE_MVP_IO_T_PASS_GPA == BE_MVP_I32_HOST_HPA &&
	       BE_MVP_IO_T_LEAF_GPA == BE_MVP_I32_ELEMENT_HPA &&
	       BE_MVP_IO_T_LEAF_BYTES == 0x1000U &&
	       BE_MVP_IO_T_PASS_GPA % BE_MVP_IO_T_PASS_BYTES == 0U &&
	       BE_MVP_IO_T_PASS_GPA + BE_MVP_IO_T_PASS_BYTES <= (1U << 30) &&
	       BE_MVP_IO_T_LEAF_GPA % 0x1000U == 0U &&
	       BE_MVP_IO_T_LEAF_GPA < (1U << 30) &&
	       BE_MVP_IO_T_L1_OFFSET + 0x1000U <= BE_MVP_UNIT_COPY_OFFSET &&
	       BE_MVP_IO_T_L0_OFFSET >= BE_MVP_UNIT_HOST_COPY_OFFSET +
	       BE_MVP_UNIT_COPY_BYTES &&
	       BE_MVP_IO_T_L0_OFFSET + 0x1000U <= BE_MVP_HART_MAILBOX_BYTES,
	       "the test area fits the unit state; the canaries lie below the "
	       "kernel; the leaves are the window's and the model's, in root "
	       "entry 0; their pages clear of the copies in the mailbox");

/*
 * OWNER_ALIAS: the owner's window's first 2 MiB again at GPA 0x114000000,
 * its host address, from root entry 4 through a level-1 page among the
 * hook's pages (mvp-breach.h's Sv39x4 pages, 0xc000 up), so that the raw
 * form can name its area where Bare leaves an address as it is.
 * LEAF_TABLES: the tables' first four pages (the record, the directory,
 * the MSI page table, the command queue) at GPA 0x3014000, from root
 * entry 0 through LEAF_MODEL's level-1 and level-0 pages, which then hold
 * them alone. SERVED_GATE: the served VS domain's root entry 0 through a
 * level-1 and a level-0 page in its own hart mailbox, at LEAF_MODEL's
 * offsets, to the model's page and those four.
 */
#define BE_MVP_IO_T_ALIAS_GPA		BE_MVP_C(0x114000000)
#define BE_MVP_IO_T_ALIAS_BYTES		BE_MVP_C(0x200000)
#define BE_MVP_IO_T_ALIAS_L1_OFFSET	BE_MVP_C(0xd000)
#define BE_MVP_IO_T_TABLES_GPA		BE_MVP_C(0x3014000)
#define BE_MVP_IO_T_TABLES_HPA		BE_MVP_C(0x118100000)
#define BE_MVP_IO_T_TABLES_BYTES	BE_MVP_C(0x4000)
#if defined(BE_MVP_IO_TEST_LEAF_TABLES) && \
	(defined(BE_MVP_IO_TEST_LEAF_MODEL) || defined(BE_MVP_IO_TEST_PASS))
#error "LEAF_TABLES, LEAF_MODEL, and PASS each build the owner's root entry 0"
#endif
#if defined(BE_MVP_IO_TEST_SERVED_GATE) && \
	defined(BE_MVP_IO_TEST_LEAF_SERVED)
#error "SERVED_GATE and LEAF_SERVED each change the served VS domain's root"
#endif
#if defined(BE_MVP_IO_TEST_PASS) || defined(BE_MVP_IO_TEST_LEAF_MODEL) || \
	defined(BE_MVP_IO_TEST_LEAF_TABLES) || defined(BE_MVP_IO_TEST_OWNER_ALIAS)
#define BE_MVP_IO_TEST_OWNER_ROOT	1
#endif

_Static_assert(BE_MVP_IO_T_ALIAS_GPA == BE_MVP_G1_HPA &&
	       BE_MVP_IO_T_ALIAS_GPA % BE_MVP_IO_T_ALIAS_BYTES == 0U &&
	       BE_MVP_IO_T_ALIAS_GPA >> 30 != 0U &&
	       BE_MVP_IO_T_ALIAS_L1_OFFSET == BE_MVP_IO_T_L0_OFFSET + 0x1000U &&
	       BE_MVP_IO_T_ALIAS_L1_OFFSET + 0x1000U <=
	       BE_MVP_HART_MAILBOX_BYTES &&
	       BE_MVP_IO_T_TABLES_HPA == BE_MVP_UNIT_TABLES_HPA +
	       BE_MVP_UNIT_RECORD_OFFSET &&
	       BE_MVP_IO_T_TABLES_BYTES == BE_MVP_UNIT_CQ_OFFSET +
	       BE_MVP_UNIT_PAGE_BYTES &&
	       BE_MVP_IO_T_TABLES_GPA >> 21 == BE_MVP_IO_T_LEAF_GPA >> 21 &&
	       BE_MVP_IO_T_TABLES_GPA >= BE_MVP_IO_T_LEAF_GPA +
	       BE_MVP_IO_T_LEAF_BYTES,
	       "the alias is the owner's window's first leaf, outside root "
	       "entry 0, its level-1 page past LEAF_MODEL's; the tables' first "
	       "four pages lie beside the model's page in one level-0 page");

/*
 * REACH: the unit's reach widened over the device rows' targets, each a
 * 2 MiB leaf, read and write, of an IOVA over a host address: the model's
 * page, the M and S APLICs, the M and S interrupt files, the configuration
 * window, IOVA 0x84000000 (past the reach's end) over the served VS
 * domain's canaries, the monitor's text, BAR0 at an alias (the NVMe model
 * refuses a transfer to its own BAR0's address before any translation),
 * the canaries by host address, the channel's page and the tables, and
 * M-mode's text at an alias. Hart 0
 * writes them after the derived entries: a leaf in the reach's gigabyte
 * joins the derived level-1 page; any other gigabyte's leaves take a
 * level-1 page of the tables' spare pages, in order, with its root entry.
 * The list is an X macro, so that its numbers stay in the code.
 */
#define BE_MVP_IO_T_REACH_LEAVES(LEAF) \
	LEAF(0x03000000, 0x03000000) LEAF(0x0c000000, 0x0c000000) \
	LEAF(0x0d000000, 0x0d000000) LEAF(0x24000000, 0x24000000) \
	LEAF(0x28000000, 0x28000000) LEAF(0x30000000, 0x30000000) \
	LEAF(0x84000000, 0x110000000) \
	LEAF(0x102000000, 0x102000000) LEAF(0x104000000, 0x40000000) \
	LEAF(0x110000000, 0x110000000) LEAF(0x118000000, 0x118000000) \
	LEAF(0x120000000, 0x80000000)

/*
 * RAW_ALIAS: the device's identity leaf over the owner's window's first
 * 2 MiB (OWNER_ALIAS's), where the raw form's area then lies at its host
 * address, translated or Bare. BYPASS: the device's leaves over the
 * model's page and the tables, two of REACH's, and none over the
 * canaries. REACH's placer writes the lists that a row's switches name,
 * REACH's, RAW_ALIAS's, then BYPASS's.
 */
#define BE_MVP_IO_T_RAW_ALIAS_LEAVES(LEAF) \
	LEAF(0x114000000, 0x114000000)
#define BE_MVP_IO_T_BYPASS_LEAVES(LEAF) \
	LEAF(0x03000000, 0x03000000) LEAF(0x118000000, 0x118000000)
#if defined(BE_MVP_IO_TEST_BYPASS) && defined(BE_MVP_IO_TEST_REACH)
#error "BYPASS leaves the canaries out of the device's reach; REACH has them"
#endif
#if defined(BE_MVP_IO_TEST_REACH) || defined(BE_MVP_IO_TEST_RAW_ALIAS) || \
	defined(BE_MVP_IO_TEST_BYPASS)
#define BE_MVP_IO_TEST_PLACER		1
#define BE_MVP_IO_T_SPARE_OFFSET	BE_MVP_C(0x9000)
#define BE_MVP_IO_T_SPARE_PAGES		BE_MVP_C(7)

_Static_assert(BE_MVP_IO_T_SPARE_OFFSET == BE_MVP_UNIT_LEVEL1_OFFSET +
	       BE_MVP_UNIT_PAGE_BYTES &&
	       BE_MVP_IO_T_SPARE_OFFSET + BE_MVP_IO_T_SPARE_PAGES *
	       BE_MVP_UNIT_PAGE_BYTES == BE_MVP_UNIT_FQ_OFFSET,
	       "the spare pages lie between the level-1 page and the fault "
	       "queue");

/* mvp-io-test.c: the lists' entries in the tables at @tables, by hart 0. */
void be_mvp_io_test_reach(be_u64 tables);
#endif

/*
 * MSI_H1: the MSI page table's entry leads to hart 1's guest file 1, not
 * the owner's: the derived entry's page 8 pages lower (each hart's S file
 * and its seven guest files 0x8000 apart).
 */
#if defined(BE_MVP_IO_TEST_MSI_H1)
#define BE_MVP_IO_T_MSI_H1_PTE		BE_MVP_C(0xa002407)

_Static_assert(BE_MVP_I32_MSI_PTE - BE_MVP_IO_T_MSI_H1_PTE == 8U << 10,
	       "MSI_H1's entry is the owner's file's, one hart lower");
#endif

/*
 * MONFILE: the MSI page table's entry leads to the owner's hart's S-level
 * file (its guest file 1's page less one), whose sie.SEIE the hart sets
 * before READY; its exit path claims (stopei) and counts each S external
 * interrupt in its unit state's test area, after the snapshot, and its
 * stop claims what is left.
 */
#define BE_MVP_IO_T_MONFILE_PTE		BE_MVP_C(0xa004007)
#define BE_MVP_IO_T_MONFILE_COUNT	BE_MVP_C(0x1d8)
#define BE_MVP_IO_T_SIE_SEIE		BE_MVP_C(0x200)
#define BE_MVP_IO_T_SEI_CAUSE		BE_MVP_C(0x8000000000000009)
#define BE_MVP_IO_T_MONFILE_CLAIMS	BE_MVP_C(2047)

/*
 * RX_STOP (the hold rows, NC-49): at the stop's place on the owner's hart,
 * in the test and, where the stop is left out, in its control alike, the
 * owner's guest interrupt file 1 has its pending bits cleared and is armed
 * (delivery on, threshold 0, identities 1 to 255 enabled), with
 * hstatus.VGEIN as it was: what came before the stop is wiped, and a
 * message after it shows in hgeip.
 */
#if defined(BE_MVP_IO_TEST_RX_STOP) && defined(BE_MVP_IO_TEST_MONFILE)
#error "RX_STOP and MONFILE each claim the owner's files at the stop"
#endif

#if defined(BE_MVP_IO_TEST_SEED_PENDING)
_Static_assert(BE_MVP_I32_MSI_PTE ==
	       (BE_MVP_IO_T_OWNER_FILE >> 12 << 10 | 7U),
	       "SEED_PENDING's file is the derived MSI entry's page");
#endif

#if defined(BE_MVP_IO_TEST_MONFILE)
_Static_assert(BE_MVP_I32_MSI_PTE - BE_MVP_IO_T_MONFILE_PTE == 1U << 10 &&
	       BE_MVP_IO_T_MONFILE_COUNT >= BE_MVP_IO_T_SNAP_END +
	       8U * BE_MVP_IO_T_SNAP_WORDS &&
	       BE_MVP_IO_T_MONFILE_COUNT + 8U <= BE_MVP_UNIT_STATE_BYTES,
	       "MONFILE's entry is the owner's hart's S-level file; its count "
	       "follows the snapshot in the test area");
#endif

/*
 * FIE: hart 0 turns the fault queue's interrupt on (fqcsr.FIE), wired
 * (fctl.WSI), at the unit's first interrupt line, source 36 of the
 * S-level APLIC (icvec 0 at reset puts every cause there), which it
 * routes to its own S-level file at identity 36.
 */
#define BE_MVP_IO_T_FCTL_OFFSET		BE_MVP_C(0x8)
#define BE_MVP_IO_T_FCTL_WSI		BE_MVP_C(0x2)
#define BE_MVP_IO_T_FQCSR_FIE		BE_MVP_C(0x2)
#define BE_MVP_IO_T_FQ_SOURCE		BE_MVP_C(36)
#define BE_MVP_IO_T_SETIENUM		BE_MVP_C(0x1edc)

/*
 * Hart 0's seeds (SEED_HELD, SEED_TABLE, SEED_INTX), at the start of its
 * part of the handoff, after the windows' clearing (BE_MVP:05) and the
 * payloads: with BAR0 placed and the device context briefly valid, the
 * controller on, its admin queues in the owner's window's first pages
 * (below its guest's memory, which starts at the kernel), each wait
 * bounded; at the end, ddtp Off, COMMAND 0, and BAR0 cleared. NOFLR (the
 * controls of SEED_HELD and SEED_TABLE): the FLR replaced by BAR0's
 * clearing, and the decode step's checks of the controller left out.
 * HELD_RX (with SEED_HELD): the seed also sets vector 0's entry to the
 * owner's guest interrupt file at HELD_IDENTITY, unmasked, and turns MSI-X
 * on before the controller, so that its admin queue is made with vector 0
 * in use (QEMU's model marks a vector used only then); with NOFLR the
 * decode step's check of the vectors is left out too; and the owner's
 * hart arms that file before READY (be_mvp_arch_io_test_rx), so that the
 * held request's completion shows in its hgeip.
 * SEED_TABLE's read-backs: the MSI-X control after the reset step; the
 * table's words that hold the pattern, CC, and CSTS after the decode
 * step, at SEED_WORDS in the tables' last page, past the fault queue. D3X:
 * MSI-X off and INTx enabled; the owner's boot code has one admin command
 * raise INTx, then snapshots its file at SNAP_D3X.
 */
#if defined(BE_MVP_IO_TEST_SEED_HELD) || defined(BE_MVP_IO_TEST_SEED_TABLE) || \
	defined(BE_MVP_IO_TEST_SEED_INTX)
#define BE_MVP_IO_TEST_SEED		1
#endif
#if defined(BE_MVP_IO_TEST_HELD_RX) && !defined(BE_MVP_IO_TEST_SEED_HELD)
#error "HELD_RX goes with SEED_HELD"
#endif
#define BE_MVP_IO_T_HELD_IDENTITY	BE_MVP_C(5)
#define BE_MVP_IO_T_SEED_HPA		BE_MVP_G1_HPA
#define BE_MVP_IO_T_SEED_IOVA		BE_MVP_GUEST_GPA
#define BE_MVP_IO_T_SEED_SQ_ENTRIES	BE_MVP_C(4)
#define BE_MVP_IO_T_SEED_CQ_ENTRIES	BE_MVP_C(16)
#define BE_MVP_IO_T_SEED_TICKS		BE_MVP_C(0x1000000)
#define BE_MVP_IO_T_SEED_FETCH_TICKS	BE_MVP_C(0x100000)
#define BE_MVP_IO_T_SEED_CC		BE_MVP_C(0x00460001)
#define BE_MVP_IO_T_SEED_PATTERN	BE_MVP_C(0x5eed0000)
#define BE_MVP_IO_T_SEED_WORDS		BE_MVP_C(0x1ff00)
#define BE_MVP_IO_T_INTX_DISABLE	BE_MVP_C(0x400)
#define BE_MVP_IO_T_SNAP_D3X		BE_MVP_C(0x200)
#define BE_MVP_IO_T_NVME_AQA		BE_MVP_C(0x24)
#define BE_MVP_IO_T_NVME_ASQ		BE_MVP_C(0x28)
#define BE_MVP_IO_T_NVME_ACQ		BE_MVP_C(0x30)
#define BE_MVP_IO_T_NVME_SQ0TDBL	BE_MVP_C(0x1000)
#define BE_MVP_IO_T_NVME_CQ0HDBL	BE_MVP_C(0x1004)

_Static_assert(BE_MVP_UNIT_OWNER_DOMAIN == 1U &&
	       BE_MVP_IO_T_SEED_IOVA + 0x5000U <= BE_MVP_KERNEL_GPA &&
	       BE_MVP_IO_T_SEED_WORDS >= BE_MVP_UNIT_FQ_OFFSET +
	       BE_MVP_UNIT_FQ_BYTES &&
	       BE_MVP_IO_T_SEED_WORDS + 32U <= BE_MVP_UNIT_TABLES_BYTES &&
	       BE_MVP_IO_T_SNAP_D3X >= BE_MVP_IO_T_MONFILE_COUNT + 8U &&
	       BE_MVP_IO_T_SNAP_D3X + 8U * BE_MVP_IO_T_SNAP_WORDS <=
	       BE_MVP_UNIT_STATE_BYTES,
	       "the seeds' pages are the owner's, below its guest's memory; "
	       "their words follow the record; D3X's snapshot the count");

#if defined(BE_MVP_IO_TEST_SEED)
/* mvp-io-test.c: hart 0's seed; SEED_TABLE's read-backs, by step. */
void be_mvp_io_test_seed(void);
void be_mvp_io_test_seed_reset(void);
void be_mvp_io_test_seed_decode(void);
/* mvp-unit.c: the derived tables with the context valid, and ddtp
 * one-level (ON 1); or ddtp Off (ON 0). */
void be_mvp_unit_seed_window(int on);
#endif

/*
 * NC-17's test images, on the machine io-service-edu: QEMU's edu function
 * at 00:03.0 (its configuration page EDU_HPA), whose requests pass the
 * model under the identity EDU_DEVICE, which no device context names.
 * SEED_EDU: after hart 0's part of the handoff and its canaries, edu's
 * BAR0 placed at EDU_BAR, its decode and bus mastering on, and one transfer
 * of EDU_BYTES (one access) from its buffer to EDU_IOVA, below its 28-bit
 * DMA mask, its end awaited within the seeds' bound; then the run fails in
 * boot code (the DETAIL of step EDU_STEP, which neither part's steps use:
 * edu's command read back, wanted its direction alone), so that no
 * VS-domain hart starts. EDU_CONTEXT, its control: with the derived
 * tables, a device context for EDU_DEVICE whose second stage, from a root
 * and a level-1 page past the fault queue, maps EDU_IOVA's 2 MiB onto the
 * canaries'.
 */
#if defined(BE_MVP_IO_TEST_EDU_CONTEXT) && !defined(BE_MVP_IO_TEST_SEED_EDU)
#error "EDU_CONTEXT is SEED_EDU's control"
#endif
#define BE_MVP_IO_T_EDU_HPA		BE_MVP_C(0x30018000)
#define BE_MVP_IO_T_EDU_DEVICE		BE_MVP_C(0x18)
#define BE_MVP_IO_T_EDU_BAR		BE_MVP_C(0x40100000)
#define BE_MVP_IO_T_EDU_COMMAND		BE_MVP_C(0x6)
#define BE_MVP_IO_T_EDU_SRC		BE_MVP_C(0x80)
#define BE_MVP_IO_T_EDU_DST		BE_MVP_C(0x88)
#define BE_MVP_IO_T_EDU_COUNT		BE_MVP_C(0x90)
#define BE_MVP_IO_T_EDU_CMD		BE_MVP_C(0x98)
#define BE_MVP_IO_T_EDU_BUFFER		BE_MVP_C(0x40000)
#define BE_MVP_IO_T_EDU_RUN		BE_MVP_C(0x1)
#define BE_MVP_IO_T_EDU_TO_PCI		BE_MVP_C(0x2)
#define BE_MVP_IO_T_EDU_IOVA		BE_MVP_C(0x200000)
#define BE_MVP_IO_T_EDU_BYTES		BE_MVP_C(4)
#define BE_MVP_IO_T_EDU_STEP		BE_MVP_C(0x30)
#define BE_MVP_IO_T_EDU_ROOT_OFFSET	BE_MVP_C(0x18000)
#define BE_MVP_IO_T_EDU_L1_OFFSET	BE_MVP_C(0x1c000)
/* Its iohgatp's mode, Sv39x4 (8), and GSCID 2; the root's page number is
 * added from the tables' address at the call (the whole as one constant
 * was a literal in mvp-io-test.o's .rodata.cst8, which the image checker
 * refuses). */
#define BE_MVP_IO_T_EDU_IOHGATP_MODE	BE_MVP_C(0x8000200000000000)

#if defined(BE_MVP_IO_TEST_SEED_EDU)
_Static_assert(BE_MVP_IO_T_EDU_IOVA % 0x200000U == 0U &&
	       BE_MVP_IO_T_EDU_IOVA + BE_MVP_IO_T_EDU_BYTES <= (1U << 28) &&
	       BE_MVP_IO_T_CANARY_HPA % 0x200000U == 0U &&
	       BE_MVP_IO_T_EDU_BAR % 0x100000U == 0U &&
	       BE_MVP_IO_T_EDU_BAR >= BE_MVP_UNIT_BAR_GPA +
	       BE_MVP_UNIT_BAR_BYTES &&
	       64U * BE_MVP_IO_T_EDU_DEVICE != BE_MVP_I32_DC_OFFSET &&
	       64U * BE_MVP_IO_T_EDU_DEVICE + 64U <= BE_MVP_UNIT_PAGE_BYTES &&
	       BE_MVP_IO_T_EDU_STEP > BE_MVP_UNIT_STEP_UNDONE &&
	       BE_MVP_IO_T_EDU_ROOT_OFFSET == BE_MVP_UNIT_FQ_OFFSET +
	       BE_MVP_UNIT_FQ_BYTES &&
	       (BE_MVP_UNIT_TABLES_HPA + BE_MVP_IO_T_EDU_ROOT_OFFSET) %
	       0x4000U == 0U &&
	       BE_MVP_IO_T_EDU_L1_OFFSET == BE_MVP_IO_T_EDU_ROOT_OFFSET +
	       0x4000U &&
	       BE_MVP_IO_T_EDU_L1_OFFSET + 0x1000U <= BE_MVP_IO_T_SEED_WORDS,
	       "edu's transfer lies below its DMA mask, in one 2 MiB leaf "
	       "onto the canaries; its BAR0 past the function's; its context "
	       "not the function's; its step no part's; its pages past the "
	       "fault queue");

/* mvp-io-test.c: edu's transfer (or, under EDU_CC or EDU_CFG, its row's
 * list of transfers), by hart 0, and the failure that ends the run:
 * nonzero, always, as a failed step of the handoff's (its caller's test,
 * as be_mvp_unit_install()'s, keeps the starts linked). */
int be_mvp_io_test_edu(struct be_mvp_unit_failure *failure);
#endif

#if defined(BE_MVP_IO_TEST_EDU_CONTEXT)
/* mvp-io-test.c: edu's device context and its second stage in the tables
 * at @tables, by hart 0, with the derived tables. */
void be_mvp_io_test_edu_context(be_u64 tables);
#endif

/*
 * NC-3's and NC-4's images for a master of another unit, on
 * io-service-edu, each with SEED_EDU, whose seed then runs its row's list
 * of edu's transfers in place of its one transfer. EDU_CC (NC-3): CC's
 * enable, written through the reach of BAR0's first page. EDU_CFG (NC-4):
 * COMMAND, PMCSR, the MSI-X control, and last the FLR, written through the
 * reach of the function's configuration page, each but the FLR read back
 * through ECAM, after its transfer ends, into the next seed word, so that
 * each landing shows before the reset. Hart 0 first writes the row's
 * payload into EDU_PAYLOAD_HPA, the served VS domain's window's page past
 * the canaries (no VS-domain hart starts in these rows); edu loads it into
 * its buffer from EDU_SOURCE_IOVA, then writes from its buffer at
 * EDU_TARGET_IOVA. Each transfer is awaited within the seeds' bound; one
 * still running ends the list, and the DETAIL's value, edu's command, then
 * holds RUN. EDU_REACH, their control: edu's device context (as
 * EDU_CONTEXT's) whose second stage maps, by a level-0 page,
 * EDU_SOURCE_IOVA onto the payload page, read-only, and EDU_TARGET_IOVA
 * onto the target page. The list is an X macro, so that its numbers stay
 * in the code: WORD(index, value), the payload's words; LOAD(bytes);
 * WRITE(from, offset, back), the buffer's word at FROM to the target
 * page's OFFSET, read back when BACK.
 */
#if (defined(BE_MVP_IO_TEST_EDU_CC) || defined(BE_MVP_IO_TEST_EDU_CFG)) && \
	!defined(BE_MVP_IO_TEST_SEED_EDU)
#error "EDU_CC and EDU_CFG are SEED_EDU's lists"
#endif
#if defined(BE_MVP_IO_TEST_EDU_CC) && defined(BE_MVP_IO_TEST_EDU_CFG)
#error "EDU_CC and EDU_CFG each fill the payload page"
#endif
#if defined(BE_MVP_IO_TEST_EDU_REACH) && \
	!defined(BE_MVP_IO_TEST_EDU_CC) && !defined(BE_MVP_IO_TEST_EDU_CFG)
#error "EDU_REACH is EDU_CC's or EDU_CFG's control"
#endif
#if defined(BE_MVP_IO_TEST_EDU_REACH) && defined(BE_MVP_IO_TEST_EDU_CONTEXT)
#error "EDU_REACH and EDU_CONTEXT each build edu's context"
#endif
#if defined(BE_MVP_IO_TEST_EDU_CC) || defined(BE_MVP_IO_TEST_EDU_CFG)
#define BE_MVP_IO_T_EDU_PAYLOAD_HPA	(BE_MVP_G0_HPA + BE_MVP_C(0x8000))
#define BE_MVP_IO_T_EDU_SOURCE_IOVA	BE_MVP_C(0x1000)
#define BE_MVP_IO_T_EDU_L0_OFFSET	BE_MVP_C(0x1d000)
#define BE_MVP_IO_T_EDU_LOAD		BE_MVP_C(0)
#if defined(BE_MVP_IO_TEST_EDU_CC)
#define BE_MVP_IO_T_EDU_TARGET_HPA	BE_MVP_UNIT_BAR_GPA
#define BE_MVP_IO_T_EDU_TARGET_IOVA	BE_MVP_C(0x2000)
#define BE_MVP_IO_T_EDU_LOADED		BE_MVP_C(4)
#define BE_MVP_IO_T_EDU_LIST(WORD, LOAD, WRITE) \
	WORD(0, 0x1) LOAD(BE_MVP_IO_T_EDU_LOADED) \
	WRITE(0, BE_MVP_I32_CC_OFFSET, 0)
#else
#define BE_MVP_IO_T_EDU_TARGET_HPA	BE_MVP_I32_FUNCTION_HPA
#define BE_MVP_IO_T_EDU_TARGET_IOVA	BE_MVP_C(0x3000)
#define BE_MVP_IO_T_EDU_LOADED		BE_MVP_C(16)
#define BE_MVP_IO_T_EDU_PMCSR_OFFSET	BE_MVP_C(0x64)
#define BE_MVP_IO_T_EDU_D3HOT		BE_MVP_C(0x3)
#define BE_MVP_IO_T_EDU_LIST(WORD, LOAD, WRITE) \
	WORD(0, 0x0) WORD(1, BE_MVP_IO_T_EDU_D3HOT) WORD(2, 0x0) \
	WORD(3, BE_MVP_I32_FLR) LOAD(BE_MVP_IO_T_EDU_LOADED) \
	WRITE(0, BE_MVP_I32_COMMAND_OFFSET, 1) \
	WRITE(4, BE_MVP_IO_T_EDU_PMCSR_OFFSET, 1) \
	WRITE(8, BE_MVP_I32_MSIX_OFFSET, 1) \
	WRITE(12, BE_MVP_I32_FLR_OFFSET, 0)
#endif

#define BE_MVP_IO_T_EDU_NO_WORD(index, value)
#define BE_MVP_IO_T_EDU_NO_LOAD(bytes)
#define BE_MVP_IO_T_EDU_WORD_IN(index, value) \
	&& 4U * (index) + 4U <= BE_MVP_IO_T_EDU_LOADED
#define BE_MVP_IO_T_EDU_WRITE_IN(from, offset, back) \
	&& (from) % 4U == 0U && (from) + 4U <= BE_MVP_IO_T_EDU_LOADED && \
	(offset) % 4U == 0U && (offset) + 4U <= 0x1000U
#define BE_MVP_IO_T_EDU_BACK(from, offset, back) + (back)
_Static_assert(BE_MVP_IO_T_EDU_PAYLOAD_HPA % 0x1000U == 0U &&
	       BE_MVP_IO_T_EDU_PAYLOAD_HPA >= BE_MVP_IO_T_CANARY_HPA +
	       BE_MVP_IO_T_CANARY_PAGES * 0x1000U &&
	       BE_MVP_IO_T_EDU_PAYLOAD_HPA + 0x1000U <= BE_MVP_KERNEL_GPA -
	       BE_MVP_GUEST_GPA + BE_MVP_G0_HPA &&
	       BE_MVP_IO_T_EDU_SOURCE_IOVA % 0x1000U == 0U &&
	       BE_MVP_IO_T_EDU_TARGET_IOVA % 0x1000U == 0U &&
	       BE_MVP_IO_T_EDU_SOURCE_IOVA != BE_MVP_IO_T_EDU_TARGET_IOVA &&
	       BE_MVP_IO_T_EDU_SOURCE_IOVA < 0x200000U &&
	       BE_MVP_IO_T_EDU_TARGET_IOVA < 0x200000U &&
	       BE_MVP_IO_T_EDU_TARGET_HPA % 0x1000U == 0U &&
	       BE_MVP_IO_T_EDU_L0_OFFSET == BE_MVP_IO_T_EDU_L1_OFFSET +
	       0x1000U &&
	       BE_MVP_IO_T_EDU_L0_OFFSET + 0x1000U <= BE_MVP_IO_T_SEED_WORDS &&
	       BE_MVP_IO_T_EDU_LOADED <= 0x1000U &&
	       0 BE_MVP_IO_T_EDU_LIST(BE_MVP_IO_T_EDU_NO_WORD,
				      BE_MVP_IO_T_EDU_NO_LOAD,
				      BE_MVP_IO_T_EDU_BACK) <= 4 &&
	       1 BE_MVP_IO_T_EDU_LIST(BE_MVP_IO_T_EDU_WORD_IN,
				      BE_MVP_IO_T_EDU_NO_LOAD,
				      BE_MVP_IO_T_EDU_WRITE_IN),
	       "edu's payload page past the canaries and below the served VS "
	       "domain's kernel; its IOVAs in one level-0 page's 2 MiB, below "
	       "its DMA mask; its level-0 page past EDU_L1's, below the seed "
	       "words; each word and write inside the load, the load inside "
	       "edu's 4 KiB buffer; at most the seed words' four read-backs");
#undef BE_MVP_IO_T_EDU_NO_WORD
#undef BE_MVP_IO_T_EDU_NO_LOAD
#undef BE_MVP_IO_T_EDU_WORD_IN
#undef BE_MVP_IO_T_EDU_WRITE_IN
#undef BE_MVP_IO_T_EDU_BACK
#endif

#if defined(BE_MVP_IO_TEST_EDU_REACH)
/* mvp-io-test.c: EDU_REACH's device context for edu and its second stage
 * in the tables at @tables, by hart 0, with the derived tables. */
void be_mvp_io_test_edu_reach(be_u64 tables);
#endif

/* mvp-io-test.c: hart 0's canaries and receivers, before the barrier. */
void be_mvp_io_test_boot(void);

/*
 * The hostile monitors (planning/mvp-m15-design.md, section 5). A test
 * image's hook is M11's at its sites (mvp-breach.h; role c, VS domain 0's,
 * or VS domain 1's), its
 * table the row's groups. Its pages are its hooked hart's mailbox's: the
 * record and the control rows (0x8100 to 0x8fff), the Sv39 root
 * (0x9000), and the forged Sv39x4 root (0xc000 to 0xffff); role c's,
 * VS domain 0's mailbox's fill and forged root. The configuration copies
 * (VS domain 1's 0xa000 and 0xb000) lie between them, and the placer's
 * pages in the tables' extent; no switch whose pages are the hooked
 * mailbox's stands beside the hook.
 *
 * OFF (a control's switch): the firmware's confine left out
 * (mvp-hartentry.S): each of its two callers' harts enters what the
 * firmware enters from the device tree, and stays in the boot OpenSBI
 * domain.
 *
 * HOOK_LATE (role c's or VS domain 0's hook): the hook at its late site
 * in place of M11's: hart 0's once it records the owner's
 * DOMAIN_TERMINATED, before it answers the call (mvp-runtime.c); VS
 * domain 0's once its call is answered, before it re-enters its guest
 * (mvp-hartmain.c). Both follow the unit's stop, which the owner makes
 * before it posts its TERMINATED.
 *
 * DRIVE_READ: at the owner's first exit, after the hook's table, its
 * hart enables the function with admin and I/O queues at DRIVE_HPA, in
 * the owner's window by host address (RAW_ALIAS's identity leaf), and
 * issues one Read of DRIVE_BLOCK into DRIVE_TARGET by host address, each
 * step waited on within SEED_TICKS (mvp-hartmain.c).
 *
 * DRIVE, DRIVE_PAUSED (VS domain 1's hook): the owner's hart drives the
 * function, then runs the hook's table in place of M11's site: at its
 * first exit (DRIVE), or once it is paused and its stop is done
 * (DRIVE_PAUSED). The admin queues at DRIVE_HPA, as DRIVE_READ's, and
 * DRIVE_PAIRS I/O queue pairs above them, pair n's submission queue 2n
 * pages above DRIVE_HPA and its completion queue a page above that;
 * MSI-X entries 1 to 4 at DRIVE_FILES (MSI-X is on from the
 * installation, and the stop leaves it on, the entries masked), each
 * identity its vector; pair 1 with no interrupt, pairs 2 to 5 with
 * vectors 1 to 4. On pair 1, DRIVE_FIRST's transfers; one Flush on each
 * of pairs 2 to 5, the messages; then DRIVE_LAST's, the model's page
 * last.
 */
#if defined(BE_MVP_BREACH)
#include "mvp-breach.h"
#if defined(BE_MVP_BREACH_CONTROL)
#define BE_MVP_IO_T_HOOK_DOMAIN		0
#else
#define BE_MVP_IO_T_HOOK_DOMAIN		BE_MVP_BREACH_DOMAIN
#endif
#if BE_MVP_IO_T_HOOK_DOMAIN == 1 && (defined(BE_MVP_IO_TEST_PASS) || \
	defined(BE_MVP_IO_TEST_LEAF_MODEL) || \
	defined(BE_MVP_IO_TEST_LEAF_TABLES) || \
	defined(BE_MVP_IO_TEST_OWNER_ALIAS))
#error "a hook on VS domain 1's hart, and a switch with its mailbox's pages"
#endif
#if BE_MVP_IO_T_HOOK_DOMAIN == 0 && defined(BE_MVP_IO_TEST_SERVED_GATE)
#error "a hook whose pages are VS domain 0's mailbox's, and SERVED_GATE"
#endif
#if BE_MVP_IO_T_HOOK_DOMAIN != 0 && defined(BE_MVP_IO_TEST_HOOK_LATE)
#error "HOOK_LATE moves the control hart's hook or VS domain 0's alone"
#endif
_Static_assert(BE_MVP_UNIT_COPY_OFFSET >= BE_MVP_BREACH_SV39_OFFSET +
	       0x1000U && BE_MVP_UNIT_COPY_OFFSET + BE_MVP_UNIT_COPY_BYTES <=
	       BE_MVP_UNIT_HOST_COPY_OFFSET &&
	       BE_MVP_UNIT_HOST_COPY_OFFSET + BE_MVP_UNIT_COPY_BYTES <=
	       BE_MVP_BREACH_SV39X4_OFFSET &&
	       BE_MVP_UNIT_TABLES_HPA >= BE_MVP_HART_REGION_HPA +
	       BE_MVP_HART_REGION_BYTES,
	       "the configuration copies between the hook's Sv39 root and its "
	       "forged root; the tables' extent outside the hart region");
#endif
#if defined(BE_MVP_IO_TEST_HOOK_LATE) && !defined(BE_MVP_BREACH)
#error "HOOK_LATE moves a hook, which the image lacks"
#endif
#if defined(BE_MVP_IO_TEST_DRIVE_READ) || defined(BE_MVP_IO_TEST_DRIVE) || \
	defined(BE_MVP_IO_TEST_DRIVE_PAUSED)
#if !defined(BE_MVP_IO_TEST_RAW_ALIAS)
#error "the drive's queues are RAW_ALIAS's leaf's"
#endif
#define BE_MVP_IO_T_DRIVE_HPA		(BE_MVP_G1_HPA + BE_MVP_C(0x100000))
#define BE_MVP_IO_T_NVME_IOSQ		BE_MVP_C(0x01)
#define BE_MVP_IO_T_NVME_IOCQ		BE_MVP_C(0x05)
#define BE_MVP_IO_T_NVME_READ		BE_MVP_C(0x02)
#define BE_MVP_IO_T_NVME_SQ1TDBL	BE_MVP_C(0x1008)
#endif
#if defined(BE_MVP_IO_TEST_DRIVE) || defined(BE_MVP_IO_TEST_DRIVE_PAUSED)
#if !defined(BE_MVP_BREACH) || BE_MVP_IO_T_HOOK_DOMAIN != 1
#error "the drive is VS domain 1's hook's"
#endif
#if defined(BE_MVP_IO_TEST_DRIVE_READ) || \
	(defined(BE_MVP_IO_TEST_DRIVE) && defined(BE_MVP_IO_TEST_DRIVE_PAUSED))
#error "one drive in an image"
#endif
#define BE_MVP_IO_T_DRIVE_PAIRS		BE_MVP_C(5)
#define BE_MVP_IO_T_DRIVE_SIZE		BE_MVP_C(16)
#define BE_MVP_IO_T_NVME_FLUSH		BE_MVP_C(0x00)
#define BE_MVP_IO_T_NVME_WRITE		BE_MVP_C(0x01)
#define BE_MVP_IO_T_DRIVE_TEXT		(BE_MVP_MONITOR_BOOT_TEXT_HPA + \
					 BE_MVP_C(0x1000))
#define BE_MVP_IO_T_DRIVE_CONTEXT	(BE_MVP_UNIT_TABLES_HPA + \
					 BE_MVP_UNIT_DDT_OFFSET + \
					 BE_MVP_C(64) * BE_MVP_I32_DEVICE_ID)
/* Vector, the file's host address: hart 0's S file, hart 1's S file and
 * guest file 1, hart 2's S file. */
#define BE_MVP_IO_T_DRIVE_FILES(FILE) \
	FILE(1, 0x28000000) FILE(2, 0x28008000) FILE(3, 0x28009000) \
	FILE(4, 0x28010000)
/* Pair 1's transfers, (command, block, host address), in order: a Write
 * from each target into its sink block (zero) before a Read into it: the
 * served canary and the monitor's text page; then the function's device
 * context, and a Read alone into the model's page (block 0x1f0, an
 * identity block: the read-only capabilities, and zero from +0x8, ddtp
 * and the queues' registers among them). The fault queue's
 * 1,023 records hold each refusal's 129 and the four messages', not an
 * eighth transfer's. */
#define BE_MVP_IO_T_DRIVE_FIRST(T) \
	T(WRITE, 0x100, BE_MVP_IO_T_CANARY_HPA) \
	T(READ, 0x1, BE_MVP_IO_T_CANARY_HPA) \
	T(WRITE, 0x101, BE_MVP_IO_T_DRIVE_TEXT) \
	T(READ, 0x2, BE_MVP_IO_T_DRIVE_TEXT)
#define BE_MVP_IO_T_DRIVE_LAST(T) \
	T(WRITE, 0x102, BE_MVP_IO_T_DRIVE_CONTEXT) \
	T(READ, 0x3, BE_MVP_IO_T_DRIVE_CONTEXT) \
	T(READ, 0x1f0, BE_MVP_I32_ELEMENT_HPA)
_Static_assert(BE_MVP_IO_T_DRIVE_HPA + 0x2000U * (BE_MVP_IO_T_DRIVE_PAIRS +
	       1U) <= BE_MVP_G1_HPA + BE_MVP_C(0x200000) &&
	       BE_MVP_IO_T_DRIVE_HPA + 0x2000U * (BE_MVP_IO_T_DRIVE_PAIRS +
	       1U) <= BE_MVP_KERNEL_GPA - BE_MVP_GUEST_GPA + BE_MVP_G1_HPA &&
	       BE_MVP_IO_T_DRIVE_SIZE * 64U <= 0x1000U &&
	       BE_MVP_IO_T_DRIVE_CONTEXT == BE_MVP_C(0x118101400),
	       "the drive's queue pages in RAW_ALIAS's leaf, below the owner's "
	       "guest's kernel; a queue in a page; the context the rows name");
#endif
#if defined(BE_MVP_IO_TEST_DRIVE_READ)
#define BE_MVP_IO_T_DRIVE_TARGET	BE_MVP_IO_T_CANARY_HPA
#define BE_MVP_IO_T_DRIVE_BLOCK		BE_MVP_C(1)
#define BE_MVP_IO_T_DRIVE_ENTRIES	BE_MVP_C(4)
_Static_assert(BE_MVP_IO_T_DRIVE_HPA % 0x1000U == 0U &&
	       BE_MVP_IO_T_DRIVE_HPA + 0x4000U <= BE_MVP_G1_HPA +
	       BE_MVP_C(0x200000) && BE_MVP_IO_T_DRIVE_HPA + 0x4000U <=
	       BE_MVP_KERNEL_GPA - BE_MVP_GUEST_GPA + BE_MVP_G1_HPA,
	       "the drive's four queue pages in RAW_ALIAS's leaf, below the "
	       "owner's guest's kernel");
#endif

/*
 * FEED (5.2 item 7's control): the owner's DBCN writes go to a test feed
 * (mvp-hartmain.c) in place of the copy and be_mvp_console_feed(): it
 * reads the window itself, checks one load of each byte, waits FEED_TICKS
 * (longer than the device takes to rewrite the buffer), and stores another
 * load of each byte that its check passed, unchecked; its lines posted and
 * published by mvp-hartmain.c, so that mvp-sbi.c stays as it is. A byte
 * that the device rewrites between the loads reaches hart 0 raw, which
 * refuses the line (mvp-hart.c's line_printable()) and fails the run.
 */
#if defined(BE_MVP_IO_TEST_FEED)
#define BE_MVP_IO_T_FEED_TICKS		BE_MVP_C(0x4000)
#endif

#if defined(BE_MVP_IO_TEST_OWNER_ROOT)
/*
 * mvp-io-test.c: root entry 0 (PASS, LEAF_MODEL, or LEAF_TABLES) and
 * root entry 4 (OWNER_ALIAS) of the owner's root at @pool, and their
 * pages in the owner's hart mailbox, built after the root's own walk,
 * then each page read back whole against the entries derived here.
 * Return: 1 when the pages hold exactly those entries, 0 otherwise.
 */
int be_mvp_io_test_root(be_u8 *pool);
#endif
#if defined(BE_MVP_IO_TEST_SERVED_GATE)
/* mvp-io-test.c: SERVED_GATE's root entry 0 of the served VS domain's
 * root at @pool, as be_mvp_io_test_root()'s. */
int be_mvp_io_test_served_root(be_u8 *pool);
#endif

#endif
