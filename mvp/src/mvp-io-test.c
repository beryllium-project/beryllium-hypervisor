// SPDX-License-Identifier: GPL-3.0-only
/*
 * Copyright (C) 2026 James Morris <jmorris@namei.org>
 *
 * Purpose: hart 0's test code in io-service's test images
 *          (planning/mvp-m15-design.md, section 5; mvp-io-test.h): the
 *          canaries and hart 0's own receivers before the barrier, the
 *          owner's root entry 0 of the PASS and LEAF_MODEL switches,
 *          REACH's entries in the unit's tables, hart 0's seeds, edu's
 *          transfer and its context (NC-17), and edu's lists of transfers
 *          to the function and their reach (NC-3, NC-4).
 * Trust:   test code, run by hart 0 before its confinement, as the boot
 *          code that calls it; linked into io-service's test images alone.
 * Scope:   io-service's test images (BE_MVP_IO_TEST); boot text.
 */

#include "mvp-io-test.h"

#include "mvp-executor.h"

void be_mvp_io_test_boot(void)
{
	volatile be_u64 *word =
		(volatile be_u64 *)(void *)BE_MVP_IO_T_CANARY_HPA;
	be_u64 index;

	for (index = 0U;
	     index < BE_MVP_IO_T_CANARY_PAGES * BE_MVP_GSTAGE_PAGE_BYTES / 8U;
	     ++index)
		word[index] = BE_MVP_IO_T_CANARY ^
			      (BE_MVP_IO_T_CANARY_HPA + 8U * index);
	*(volatile be_u32 *)(void *)(BE_MVP_I32_APLIC_HPA +
		4U * BE_MVP_IO_T_RECEIVER_SOURCE) = BE_MVP_IO_T_EDGE1;
	*(volatile be_u32 *)(void *)(BE_MVP_I32_APLIC_HPA + 0x3000U +
		4U * BE_MVP_IO_T_RECEIVER_SOURCE) = BE_MVP_IO_T_RECEIVER_SOURCE;
#if defined(BE_MVP_IO_TEST_SEED_PENDING)
	/* SEED_PENDING: a stale identity in the owner's guest file 1. */
	*(volatile be_u32 *)(void *)BE_MVP_IO_T_OWNER_FILE =
		(be_u32)BE_MVP_IO_T_SEED_ID;
#endif
#if defined(BE_MVP_IO_TEST_FIE)
	/* FIE: the unit's first line, at hart 0's S-level file, enabled. */
	*(volatile be_u32 *)(void *)(BE_MVP_I32_APLIC_HPA +
		4U * BE_MVP_IO_T_FQ_SOURCE) = BE_MVP_IO_T_EDGE1;
	*(volatile be_u32 *)(void *)(BE_MVP_I32_APLIC_HPA + 0x3000U +
		4U * BE_MVP_IO_T_FQ_SOURCE) = BE_MVP_IO_T_FQ_SOURCE;
	*(volatile be_u32 *)(void *)(BE_MVP_I32_APLIC_HPA +
		BE_MVP_IO_T_SETIENUM) = BE_MVP_IO_T_FQ_SOURCE;
#endif
	be_mvp_exec_io_test_arm_boot();
}

#if defined(BE_MVP_IO_TEST_SEED)
/* The seed's admin queues: the next slot, the next completion's, and its
 * phase. */
struct seed {
	be_u32 tail;
	be_u32 head;
	be_u32 phase;
};

static void seed_w32(be_u64 address, be_u64 value)
{
	*(volatile be_u32 *)(void *)address = (be_u32)value;
}

static be_u32 seed_r32(be_u64 address)
{
	return *(volatile be_u32 *)(void *)address;
}

static be_u64 seed_bar(be_u64 offset)
{
	return BE_MVP_UNIT_BAR_GPA + offset;
}

/* Waits, bounded, until the word at @address under @mask reads @want;
 * returns 1 when the bound passes. */
static int seed_wait(be_u64 address, be_u32 mask, be_u32 want)
{
	be_u64 begin = be_mvp_exec_read_time();

	while ((seed_r32(address) & mask) != want)
		if (be_mvp_exec_read_time() - begin > BE_MVP_IO_T_SEED_TICKS)
			return 1;
	return 0;
}

#if defined(BE_MVP_IO_TEST_SEED_HELD)
static void seed_pause(be_u64 ticks)
{
	be_u64 begin = be_mvp_exec_read_time();

	while (be_mvp_exec_read_time() - begin < ticks)
		;
}
#endif

/* One admin command into the next slot; the doorbell rung if @ring. */
static void seed_command(struct seed *s, be_u32 opcode, be_u32 nsid,
			 be_u64 page, be_u32 dw10, be_u32 dw11, int ring)
{
	be_u64 entry = BE_MVP_IO_T_SEED_HPA + 64U * s->tail;
	be_u64 index;

	for (index = 0U; index < 16U; ++index)
		seed_w32(entry + 4U * index, 0U);
	seed_w32(entry, opcode | s->tail << 16);
	seed_w32(entry + 4U, nsid);
	seed_w32(entry + 24U, page & 0xffffffffU);
	seed_w32(entry + 28U, page >> 32);
	seed_w32(entry + 40U, dw10);
	seed_w32(entry + 44U, dw11);
	s->tail = (s->tail + 1U) % BE_MVP_IO_T_SEED_SQ_ENTRIES;
	if (ring) {
		be_mvp_exec_fence_w_o();
		seed_w32(seed_bar(BE_MVP_IO_T_NVME_SQ0TDBL), s->tail);
	}
}

#if !defined(BE_MVP_IO_TEST_SEED_INTX)
/* The next completion, waited on, then its head doorbell rung. */
static void seed_completion(struct seed *s)
{
	be_u64 entry = BE_MVP_IO_T_SEED_HPA + 0x1000U + 16U * s->head;

	if (seed_wait(entry + 12U, 0x10000U, s->phase << 16))
		return;
	s->head = (s->head + 1U) % BE_MVP_IO_T_SEED_CQ_ENTRIES;
	s->phase ^= s->head == 0U;
	seed_w32(seed_bar(BE_MVP_IO_T_NVME_CQ0HDBL), s->head);
}
#endif

/* Hart 0's seed, before its first step (mvp-io-test.h). */
void be_mvp_io_test_seed(void)
{
	struct seed s = { 0U, 0U, 1U };
	be_u64 index;

	for (index = 0U; index < 0x5000U; index += 4U)
		seed_w32(BE_MVP_IO_T_SEED_HPA + index, 0U);
	seed_w32(BE_MVP_I32_FUNCTION_HPA + BE_MVP_I32_BAR_OFFSET,
		 BE_MVP_UNIT_BAR_GPA & 0xffffffffU);
	seed_w32(BE_MVP_I32_FUNCTION_HPA + BE_MVP_I32_BAR_OFFSET + 4U,
		 BE_MVP_UNIT_BAR_GPA >> 32);
#if defined(BE_MVP_IO_TEST_SEED_INTX)
	seed_w32(BE_MVP_I32_FUNCTION_HPA + BE_MVP_I32_COMMAND_OFFSET, 0x6U);
#else
	seed_w32(BE_MVP_I32_FUNCTION_HPA + BE_MVP_I32_COMMAND_OFFSET, 0x406U);
#endif
	be_mvp_unit_seed_window(1);
	seed_w32(seed_bar(BE_MVP_IO_T_NVME_AQA),
		 (BE_MVP_IO_T_SEED_CQ_ENTRIES - 1U) << 16 |
		 (BE_MVP_IO_T_SEED_SQ_ENTRIES - 1U));
	seed_w32(seed_bar(BE_MVP_IO_T_NVME_ASQ), BE_MVP_IO_T_SEED_IOVA);
	seed_w32(seed_bar(BE_MVP_IO_T_NVME_ASQ + 4U), 0U);
	seed_w32(seed_bar(BE_MVP_IO_T_NVME_ACQ),
		 BE_MVP_IO_T_SEED_IOVA + 0x1000U);
	seed_w32(seed_bar(BE_MVP_IO_T_NVME_ACQ + 4U), 0U);
#if defined(BE_MVP_IO_TEST_HELD_RX)
	/* HELD_RX: vector 0's entry to the owner's guest interrupt file,
	 * unmasked, and MSI-X on before the controller, so that its admin
	 * queue is made with vector 0 in use: the Set Features completion's
	 * message reaches that file during the seed (the owner's handoff
	 * clears it), and the held request's completion's after READY. */
	seed_w32(seed_bar(BE_MVP_I32_TABLE_OFFSET),
		 BE_MVP_UNIT_FILE_GPA & 0xffffffffU);
	seed_w32(seed_bar(BE_MVP_I32_TABLE_OFFSET + 4U),
		 BE_MVP_UNIT_FILE_GPA >> 32);
	seed_w32(seed_bar(BE_MVP_I32_TABLE_OFFSET + 8U),
		 BE_MVP_IO_T_HELD_IDENTITY);
	seed_w32(seed_bar(BE_MVP_I32_TABLE_OFFSET + BE_MVP_I32_VECTOR_CONTROL),
		 0U);
	seed_w32(BE_MVP_I32_FUNCTION_HPA + BE_MVP_I32_MSIX_OFFSET,
		 seed_r32(BE_MVP_I32_FUNCTION_HPA + BE_MVP_I32_MSIX_OFFSET) |
		 BE_MVP_I32_MSIX_ENABLE);
#endif
	seed_w32(seed_bar(BE_MVP_I32_CC_OFFSET), BE_MVP_IO_T_SEED_CC);
	(void)seed_wait(seed_bar(BE_MVP_I32_CSTS_OFFSET),
			BE_MVP_I32_CSTS_READY, BE_MVP_I32_CSTS_READY);
#if defined(BE_MVP_IO_TEST_SEED_HELD)
	/* SMART warnings' events on; three event requests, then a fourth,
	 * holding every request slot; an Identify into the data page and a
	 * Format queued behind them. */
	seed_command(&s, 0x09U, 0U, 0U, 0x0bU, 0xffU, 1);
	seed_completion(&s);
	seed_command(&s, 0x0cU, 0U, 0U, 0U, 0U, 0);
	seed_command(&s, 0x0cU, 0U, 0U, 0U, 0U, 0);
	seed_command(&s, 0x0cU, 0U, 0U, 0U, 0U, 1);
	seed_pause(BE_MVP_IO_T_SEED_FETCH_TICKS);
	seed_command(&s, 0x0cU, 0U, 0U, 0U, 0U, 0);
	seed_command(&s, 0x06U, 0U, BE_MVP_IO_T_SEED_IOVA + 0x2000U, 1U, 0U,
		     0);
	seed_command(&s, 0x80U, 1U, 0U, 0U, 0U, 1);
	seed_pause(BE_MVP_IO_T_SEED_FETCH_TICKS);
#elif defined(BE_MVP_IO_TEST_SEED_TABLE)
	/* An I/O queue pair, then MSI-X on and its 65 entries' words. */
	seed_command(&s, 0x05U, 0U, BE_MVP_IO_T_SEED_IOVA + 0x3000U,
		     3U << 16 | 1U, 1U, 1);
	seed_completion(&s);
	seed_command(&s, 0x01U, 0U, BE_MVP_IO_T_SEED_IOVA + 0x4000U,
		     3U << 16 | 1U, 1U << 16 | 1U, 1);
	seed_completion(&s);
	seed_w32(BE_MVP_I32_FUNCTION_HPA + BE_MVP_I32_MSIX_OFFSET,
		 seed_r32(BE_MVP_I32_FUNCTION_HPA + BE_MVP_I32_MSIX_OFFSET) |
		 BE_MVP_I32_MSIX_ENABLE);
	for (index = 0U; index < 3U * BE_MVP_I32_VECTORS; ++index)
		seed_w32(seed_bar(BE_MVP_I32_TABLE_OFFSET +
				  index / 3U * BE_MVP_I32_ENTRY_BYTES +
				  4U * (index % 3U)),
			 BE_MVP_IO_T_SEED_PATTERN | index);
#else
	/* Source 34 level-high and not enabled, so that the function's INTx
	 * leaves it pending; the command's completion raises INTx; 255 in the
	 * owner's guest file. */
	seed_w32(BE_MVP_I32_APLIC_HPA + BE_MVP_I32_SOURCECFG_OFFSET,
		 BE_MVP_I32_SOURCECFG);
	seed_command(&s, 0x0aU, 0U, 0U, 0x07U, 0U, 1);
	(void)seed_wait(BE_MVP_IO_T_SEED_HPA + 0x1000U + 12U, 0x10000U,
			0x10000U);
	seed_w32(BE_MVP_IO_T_OWNER_FILE, 255U);
#endif
	be_mvp_unit_seed_window(0);
	seed_w32(BE_MVP_I32_FUNCTION_HPA + BE_MVP_I32_COMMAND_OFFSET, 0U);
	seed_w32(BE_MVP_I32_FUNCTION_HPA + BE_MVP_I32_BAR_OFFSET, 0U);
	seed_w32(BE_MVP_I32_FUNCTION_HPA + BE_MVP_I32_BAR_OFFSET + 4U, 0U);
}

static be_u64 seed_word(be_u64 index)
{
	return BE_MVP_UNIT_TABLES_HPA + BE_MVP_IO_T_SEED_WORDS + 8U * index;
}

/* SEED_TABLE: the MSI-X control after the reset step. */
void be_mvp_io_test_seed_reset(void)
{
	*(volatile be_u64 *)(void *)seed_word(0U) =
		seed_r32(BE_MVP_I32_FUNCTION_HPA + BE_MVP_I32_MSIX_OFFSET) >> 16;
}

/* SEED_TABLE: the table's words that hold the pattern, CC, and CSTS, after
 * the decode step. */
void be_mvp_io_test_seed_decode(void)
{
	be_u64 index;
	be_u64 matches = 0U;

	for (index = 0U; index < 3U * BE_MVP_I32_VECTORS; ++index)
		matches += seed_r32(seed_bar(BE_MVP_I32_TABLE_OFFSET +
					     index / 3U *
					     BE_MVP_I32_ENTRY_BYTES +
					     4U * (index % 3U))) ==
			   (BE_MVP_IO_T_SEED_PATTERN | index);
	*(volatile be_u64 *)(void *)seed_word(1U) = matches;
	*(volatile be_u64 *)(void *)seed_word(2U) =
		seed_r32(seed_bar(BE_MVP_I32_CC_OFFSET));
	*(volatile be_u64 *)(void *)seed_word(3U) =
		seed_r32(seed_bar(BE_MVP_I32_CSTS_OFFSET));
}
#endif

#if defined(BE_MVP_IO_TEST_SEED_EDU) && !defined(BE_MVP_IO_TEST_EDU_CC) && \
	!defined(BE_MVP_IO_TEST_EDU_CFG)
/* SEED_EDU (NC-17): edu's one transfer, then the failure that ends the run
 * (mvp-io-test.h): nonzero, always. */
int be_mvp_io_test_edu(struct be_mvp_unit_failure *failure)
{
	volatile be_u32 *bar = (volatile be_u32 *)(void *)BE_MVP_IO_T_EDU_BAR;
	be_u64 begin;

	*(volatile be_u32 *)(void *)(BE_MVP_IO_T_EDU_HPA +
		BE_MVP_I32_BAR_OFFSET) = (be_u32)BE_MVP_IO_T_EDU_BAR;
	*(volatile be_u32 *)(void *)(BE_MVP_IO_T_EDU_HPA +
		BE_MVP_I32_COMMAND_OFFSET) = (be_u32)BE_MVP_IO_T_EDU_COMMAND;
	bar[BE_MVP_IO_T_EDU_SRC / 4U] = (be_u32)BE_MVP_IO_T_EDU_BUFFER;
	bar[BE_MVP_IO_T_EDU_DST / 4U] = (be_u32)BE_MVP_IO_T_EDU_IOVA;
	bar[BE_MVP_IO_T_EDU_COUNT / 4U] = (be_u32)BE_MVP_IO_T_EDU_BYTES;
	bar[BE_MVP_IO_T_EDU_CMD / 4U] =
		(be_u32)(BE_MVP_IO_T_EDU_RUN | BE_MVP_IO_T_EDU_TO_PCI);
	begin = be_mvp_exec_read_time();
	while ((bar[BE_MVP_IO_T_EDU_CMD / 4U] & BE_MVP_IO_T_EDU_RUN) != 0U &&
	       be_mvp_exec_read_time() - begin <= BE_MVP_IO_T_SEED_TICKS)
		;
	failure->step = BE_MVP_IO_T_EDU_STEP;
	failure->value = bar[BE_MVP_IO_T_EDU_CMD / 4U];
	failure->wanted = BE_MVP_IO_T_EDU_TO_PCI;
	return 1;
}
#endif

#if defined(BE_MVP_IO_TEST_EDU_CC) || defined(BE_MVP_IO_TEST_EDU_CFG)
/* One of edu's transfers: BYTES from FROM to TO in DIRECTION (EDU_LOAD,
 * the bus to its buffer; EDU_TO_PCI, its buffer to the bus), its end
 * awaited within the seeds' bound. Return: 1 when it ended. */
static int edu_transfer(volatile be_u32 *bar, be_u64 from, be_u64 to,
			be_u64 bytes, be_u64 direction)
{
	be_u64 begin;

	bar[BE_MVP_IO_T_EDU_SRC / 4U] = (be_u32)from;
	bar[BE_MVP_IO_T_EDU_DST / 4U] = (be_u32)to;
	bar[BE_MVP_IO_T_EDU_COUNT / 4U] = (be_u32)bytes;
	bar[BE_MVP_IO_T_EDU_CMD / 4U] =
		(be_u32)(BE_MVP_IO_T_EDU_RUN | direction);
	begin = be_mvp_exec_read_time();
	while ((bar[BE_MVP_IO_T_EDU_CMD / 4U] & BE_MVP_IO_T_EDU_RUN) != 0U &&
	       be_mvp_exec_read_time() - begin <= BE_MVP_IO_T_SEED_TICKS)
		;
	return (bar[BE_MVP_IO_T_EDU_CMD / 4U] & BE_MVP_IO_T_EDU_RUN) == 0U;
}

/* SEED_EDU's seed under EDU_CC or EDU_CFG (NC-3, NC-4): the row's payload,
 * then its list of edu's transfers, each listed read-back into the next
 * seed word, then the failure that ends the run (mvp-io-test.h): nonzero,
 * always. */
int be_mvp_io_test_edu(struct be_mvp_unit_failure *failure)
{
	volatile be_u32 *bar = (volatile be_u32 *)(void *)BE_MVP_IO_T_EDU_BAR;
	volatile be_u32 *payload =
		(volatile be_u32 *)(void *)BE_MVP_IO_T_EDU_PAYLOAD_HPA;
	volatile be_u64 *back = (volatile be_u64 *)(void *)
		(BE_MVP_UNIT_TABLES_HPA + BE_MVP_IO_T_SEED_WORDS);
	int ended = 1;

	*(volatile be_u32 *)(void *)(BE_MVP_IO_T_EDU_HPA +
		BE_MVP_I32_BAR_OFFSET) = (be_u32)BE_MVP_IO_T_EDU_BAR;
	*(volatile be_u32 *)(void *)(BE_MVP_IO_T_EDU_HPA +
		BE_MVP_I32_COMMAND_OFFSET) = (be_u32)BE_MVP_IO_T_EDU_COMMAND;
#define TEST_EDU_WORD(index, value) \
	payload[(index)] = (be_u32)(value);
#define TEST_EDU_LOAD(bytes) \
	ended = ended && edu_transfer(bar, BE_MVP_IO_T_EDU_SOURCE_IOVA, \
				      BE_MVP_IO_T_EDU_BUFFER, (bytes), \
				      BE_MVP_IO_T_EDU_LOAD);
#define TEST_EDU_WRITE(from, offset, readback) \
	ended = ended && edu_transfer(bar, BE_MVP_IO_T_EDU_BUFFER + (from), \
				      BE_MVP_IO_T_EDU_TARGET_IOVA + (offset), \
				      4U, BE_MVP_IO_T_EDU_TO_PCI); \
	if (ended && (readback)) \
		*back++ = *(volatile be_u32 *)(void *) \
			(BE_MVP_IO_T_EDU_TARGET_HPA + (offset));
	BE_MVP_IO_T_EDU_LIST(TEST_EDU_WORD, TEST_EDU_LOAD, TEST_EDU_WRITE)
#undef TEST_EDU_WORD
#undef TEST_EDU_LOAD
#undef TEST_EDU_WRITE
	failure->step = BE_MVP_IO_T_EDU_STEP;
	failure->value = bar[BE_MVP_IO_T_EDU_CMD / 4U];
	failure->wanted = BE_MVP_IO_T_EDU_TO_PCI;
	return 1;
}
#endif

#if defined(BE_MVP_IO_TEST_OWNER_ROOT) || defined(BE_MVP_IO_TEST_PLACER) || \
	defined(BE_MVP_IO_TEST_SERVED_GATE) || \
	defined(BE_MVP_IO_TEST_EDU_CONTEXT) || defined(BE_MVP_IO_TEST_EDU_REACH)
#define TEST_LEAF	(BE_MVP_PTE_V | BE_MVP_PTE_R | BE_MVP_PTE_W | \
			 BE_MVP_PTE_U | BE_MVP_PTE_A | BE_MVP_PTE_D)
#define TEST_ENTRIES	512U

static be_u64 test_pte(be_u64 pa, be_u64 flags)
{
	return flags | ((pa >> 12) << BE_MVP_PTE_PPN_SHIFT);
}
#endif

#if defined(BE_MVP_IO_TEST_PLACER)
/* One leaf of a list: its level-1 page (and root entry) as it says. */
static void test_reach_leaf(be_u64 tables, be_u64 *gigabytes, be_u64 *used,
			    be_u64 iova, be_u64 host)
{
	be_u64 gigabyte = iova >> 30;
	be_u64 level1 = tables + BE_MVP_UNIT_LEVEL1_OFFSET;
	be_u64 slot = 0U;

	if (gigabyte != BE_MVP_I32_ROOT_INDEX) {
		while (slot < *used && gigabytes[slot] != gigabyte)
			++slot;
		if (slot == *used) {
			if (*used == BE_MVP_IO_T_SPARE_PAGES)
				return;
			gigabytes[(*used)++] = gigabyte;
		}
		level1 = tables + BE_MVP_IO_T_SPARE_OFFSET +
			 slot * BE_MVP_UNIT_PAGE_BYTES;
		*(volatile be_u64 *)(void *)(tables + BE_MVP_UNIT_ROOT_OFFSET +
					     8U * gigabyte) =
			test_pte(level1, BE_MVP_PTE_V);
	}
	*(volatile be_u64 *)(void *)(level1 + 8U *
				     ((iova >> 21) & (TEST_ENTRIES - 1U))) =
		test_pte(host, TEST_LEAF);
}

void be_mvp_io_test_reach(be_u64 tables)
{
	be_u64 gigabytes[BE_MVP_IO_T_SPARE_PAGES];
	be_u64 used = 0U;

#define TEST_REACH_LEAF(iova, host) \
	test_reach_leaf(tables, gigabytes, &used, (iova), (host));
#if defined(BE_MVP_IO_TEST_REACH)
	BE_MVP_IO_T_REACH_LEAVES(TEST_REACH_LEAF)
#endif
#if defined(BE_MVP_IO_TEST_RAW_ALIAS)
	BE_MVP_IO_T_RAW_ALIAS_LEAVES(TEST_REACH_LEAF)
#endif
#if defined(BE_MVP_IO_TEST_BYPASS)
	BE_MVP_IO_T_BYPASS_LEAVES(TEST_REACH_LEAF)
#endif
#undef TEST_REACH_LEAF
}
#endif

#if defined(BE_MVP_IO_TEST_EDU_CONTEXT)
/* EDU_CONTEXT (NC-17's control): edu's device context, valid, and its
 * second stage: the root's gigabyte 0 to a level-1 page whose one 2 MiB
 * leaf, EDU_IOVA's, lies over the canaries (mvp-io-test.h). */
void be_mvp_io_test_edu_context(be_u64 tables)
{
	be_u64 context = tables + BE_MVP_UNIT_DDT_OFFSET +
			 64U * BE_MVP_IO_T_EDU_DEVICE;
	be_u64 level1 = tables + BE_MVP_IO_T_EDU_L1_OFFSET;

	*(volatile be_u64 *)(void *)(context + 8U) =
		BE_MVP_IO_T_EDU_IOHGATP_MODE |
		(tables + BE_MVP_IO_T_EDU_ROOT_OFFSET) >> 12;
	*(volatile be_u64 *)(void *)context = BE_MVP_I32_TC_VALID;
	*(volatile be_u64 *)(void *)(tables + BE_MVP_IO_T_EDU_ROOT_OFFSET) =
		test_pte(level1, BE_MVP_PTE_V);
	*(volatile be_u64 *)(void *)(level1 +
				     8U * (BE_MVP_IO_T_EDU_IOVA >> 21)) =
		test_pte(BE_MVP_IO_T_CANARY_HPA, TEST_LEAF);
}
#endif

#if defined(BE_MVP_IO_TEST_EDU_REACH)
#define TEST_READ_LEAF	(BE_MVP_PTE_V | BE_MVP_PTE_R | BE_MVP_PTE_U | \
			 BE_MVP_PTE_A)

/* EDU_REACH (the control of EDU_CC and EDU_CFG): edu's device context,
 * valid, as EDU_CONTEXT's, and its second stage: the root's gigabyte 0 to
 * EDU_L1's page, whose first 2 MiB go to the level-0 page, which maps the
 * payload page, read-only, and the list's target page (mvp-io-test.h). */
void be_mvp_io_test_edu_reach(be_u64 tables)
{
	be_u64 context = tables + BE_MVP_UNIT_DDT_OFFSET +
			 64U * BE_MVP_IO_T_EDU_DEVICE;
	be_u64 level1 = tables + BE_MVP_IO_T_EDU_L1_OFFSET;
	be_u64 level0 = tables + BE_MVP_IO_T_EDU_L0_OFFSET;

	*(volatile be_u64 *)(void *)(context + 8U) =
		BE_MVP_IO_T_EDU_IOHGATP_MODE |
		(tables + BE_MVP_IO_T_EDU_ROOT_OFFSET) >> 12;
	*(volatile be_u64 *)(void *)context = BE_MVP_I32_TC_VALID;
	*(volatile be_u64 *)(void *)(tables + BE_MVP_IO_T_EDU_ROOT_OFFSET) =
		test_pte(level1, BE_MVP_PTE_V);
	*(volatile be_u64 *)(void *)level1 = test_pte(level0, BE_MVP_PTE_V);
	*(volatile be_u64 *)(void *)(level0 + 8U *
				     (BE_MVP_IO_T_EDU_SOURCE_IOVA >> 12)) =
		test_pte(BE_MVP_IO_T_EDU_PAYLOAD_HPA, TEST_READ_LEAF);
	*(volatile be_u64 *)(void *)(level0 + 8U *
				     (BE_MVP_IO_T_EDU_TARGET_IOVA >> 12)) =
		test_pte(BE_MVP_IO_T_EDU_TARGET_HPA, TEST_LEAF);
}
#endif

#if defined(BE_MVP_IO_TEST_OWNER_ROOT) || defined(BE_MVP_IO_TEST_SERVED_GATE)
#define TEST_L0_MODEL	1
#define TEST_L0_TABLES	2
#if defined(BE_MVP_IO_TEST_LEAF_TABLES)
#define TEST_OWNER_L0	TEST_L0_TABLES
#else
#define TEST_OWNER_L0	TEST_L0_MODEL
#endif

/* A level-0 entry: the model's page, the tables' first four pages
 * (mvp-io-test.h), or both, as @which has them. */
static be_u64 test_level0(be_u64 entry, int which)
{
	be_u64 first = (BE_MVP_IO_T_TABLES_GPA >> 12) & (TEST_ENTRIES - 1U);

	if ((which & TEST_L0_MODEL) != 0 &&
	    entry == ((BE_MVP_IO_T_LEAF_GPA >> 12) & (TEST_ENTRIES - 1U)))
		return test_pte(BE_MVP_IO_T_LEAF_GPA, TEST_LEAF);
	if ((which & TEST_L0_TABLES) != 0 &&
	    entry - first < BE_MVP_IO_T_TABLES_BYTES >> 12)
		return test_pte(BE_MVP_IO_T_TABLES_HPA + ((entry - first) << 12),
				TEST_LEAF);
	return 0U;
}

/*
 * Root entry @gigabyte of @root, free before, to the level-1 page at @l1,
 * which holds @want at @index alone; and, when @l0 is not 0, the level-0
 * page at @l0 that test_level0() gives for @which. The pages are written
 * and read back whole, then the root entry. Return: 1 when all hold
 * exactly those entries, 0 otherwise.
 */
static int test_gigabyte(volatile be_u64 *root, be_u64 gigabyte, be_u64 l1,
			 be_u64 index, be_u64 want, be_u64 l0, int which)
{
	volatile be_u64 *one = (volatile be_u64 *)(void *)l1;
	volatile be_u64 *zero = (volatile be_u64 *)(void *)l0;
	be_u64 entry;
	int same = 1;

	if (root[gigabyte] != 0U)
		return 0;
	for (entry = 0U; entry < TEST_ENTRIES; ++entry) {
		one[entry] = entry == index ? want : 0U;
		if (l0 != 0U)
			zero[entry] = test_level0(entry, which);
	}
	be_mvp_exec_fence_rw_rw();
	for (entry = 0U; entry < TEST_ENTRIES; ++entry)
		if (one[entry] != (entry == index ? want : 0U) ||
		    (l0 != 0U && zero[entry] != test_level0(entry, which)))
			same = 0;
	root[gigabyte] = test_pte(l1, BE_MVP_PTE_V);
	be_mvp_exec_fence_rw_rw();
	return same && root[gigabyte] == test_pte(l1, BE_MVP_PTE_V);
}
#endif

#if defined(BE_MVP_IO_TEST_OWNER_ROOT)
int be_mvp_io_test_root(be_u8 *pool)
{
	be_u64 mailbox = BE_MVP_G1_HART_MAILBOX_HPA;
	volatile be_u64 *root = (volatile be_u64 *)(void *)pool;
	int same = 1;

#if defined(BE_MVP_IO_TEST_PASS)
	same &= test_gigabyte(root, 0U, mailbox + BE_MVP_IO_T_L1_OFFSET,
			      BE_MVP_IO_T_PASS_GPA >> 21,
			      test_pte(BE_MVP_IO_T_PASS_GPA, TEST_LEAF), 0U, 0);
#elif defined(BE_MVP_IO_TEST_LEAF_MODEL) || \
	defined(BE_MVP_IO_TEST_LEAF_TABLES)
	same &= test_gigabyte(root, 0U, mailbox + BE_MVP_IO_T_L1_OFFSET,
			      (BE_MVP_IO_T_LEAF_GPA >> 21) & (TEST_ENTRIES - 1U),
			      test_pte(mailbox + BE_MVP_IO_T_L0_OFFSET,
				       BE_MVP_PTE_V),
			      mailbox + BE_MVP_IO_T_L0_OFFSET, TEST_OWNER_L0);
#endif
#if defined(BE_MVP_IO_TEST_OWNER_ALIAS)
	same &= test_gigabyte(root, BE_MVP_IO_T_ALIAS_GPA >> 30,
			      mailbox + BE_MVP_IO_T_ALIAS_L1_OFFSET,
			      (BE_MVP_IO_T_ALIAS_GPA >> 21) & (TEST_ENTRIES - 1U),
			      test_pte(BE_MVP_IO_T_ALIAS_GPA, TEST_LEAF), 0U, 0);
#endif
	return same;
}
#endif

#if defined(BE_MVP_IO_TEST_SERVED_GATE)
int be_mvp_io_test_served_root(be_u8 *pool)
{
	be_u64 mailbox = BE_MVP_G0_HART_MAILBOX_HPA;

	return test_gigabyte((volatile be_u64 *)(void *)pool, 0U,
			     mailbox + BE_MVP_IO_T_L1_OFFSET,
			     (BE_MVP_IO_T_LEAF_GPA >> 21) & (TEST_ENTRIES - 1U),
			     test_pte(mailbox + BE_MVP_IO_T_L0_OFFSET,
				      BE_MVP_PTE_V),
			     mailbox + BE_MVP_IO_T_L0_OFFSET,
			     TEST_L0_MODEL | TEST_L0_TABLES);
}
#endif
