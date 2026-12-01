// SPDX-License-Identifier: GPL-3.0-only
/*
 * Copyright (C) 2026 James Morris <jmorris@namei.org>
 *
 * Purpose: hart 0's test code in io-service's test images
 *          (planning/mvp-m15-design.md, section 5; mvp-io-test.h): the
 *          canaries and hart 0's own receivers before the barrier, the
 *          owner's root entry 0 of the PASS and LEAF_MODEL switches, and
 *          REACH's entries in the unit's tables.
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

#if defined(BE_MVP_IO_TEST_PASS) || defined(BE_MVP_IO_TEST_LEAF_MODEL) || \
	defined(BE_MVP_IO_TEST_REACH)
#define TEST_LEAF	(BE_MVP_PTE_V | BE_MVP_PTE_R | BE_MVP_PTE_W | \
			 BE_MVP_PTE_U | BE_MVP_PTE_A | BE_MVP_PTE_D)
#define TEST_ENTRIES	512U

static be_u64 test_pte(be_u64 pa, be_u64 flags)
{
	return flags | ((pa >> 12) << BE_MVP_PTE_PPN_SHIFT);
}
#endif

#if defined(BE_MVP_IO_TEST_REACH)
/* One REACH leaf: its level-1 page (and root entry) as the list says. */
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
	BE_MVP_IO_T_REACH_LEAVES(TEST_REACH_LEAF)
#undef TEST_REACH_LEAF
}
#endif

#if defined(BE_MVP_IO_TEST_PASS) || defined(BE_MVP_IO_TEST_LEAF_MODEL)

/* One page of the mailbox, @at, holding exactly @want at @index. */
static int test_page(volatile be_u64 *page, be_u64 index, be_u64 want)
{
	be_u64 entry;

	for (entry = 0U; entry < TEST_ENTRIES; ++entry)
		if (page[entry] != (entry == index ? want : 0U))
			return 0;
	return 1;
}

int be_mvp_io_test_root(be_u8 *pool)
{
	be_u64 mailbox = BE_MVP_G1_HART_MAILBOX_HPA;
	volatile be_u64 *root = (volatile be_u64 *)(void *)pool;
	volatile be_u64 *l1 = (volatile be_u64 *)(void *)(mailbox +
		BE_MVP_IO_T_L1_OFFSET);
	be_u64 entry;
#if defined(BE_MVP_IO_TEST_PASS)
	be_u64 index = BE_MVP_IO_T_PASS_GPA >> 21;
	be_u64 want = test_pte(BE_MVP_IO_T_PASS_GPA, TEST_LEAF);
#else
	volatile be_u64 *l0 = (volatile be_u64 *)(void *)(mailbox +
		BE_MVP_IO_T_L0_OFFSET);
	be_u64 index = (BE_MVP_IO_T_LEAF_GPA >> 21) & (TEST_ENTRIES - 1U);
	be_u64 leaf = (BE_MVP_IO_T_LEAF_GPA >> 12) & (TEST_ENTRIES - 1U);
	be_u64 want = test_pte(mailbox + BE_MVP_IO_T_L0_OFFSET,
			       BE_MVP_PTE_V);
#endif

	if (root[0] != 0U)
		return 0;
	for (entry = 0U; entry < TEST_ENTRIES; ++entry) {
		l1[entry] = 0U;
#if defined(BE_MVP_IO_TEST_LEAF_MODEL)
		l0[entry] = 0U;
#endif
	}
	l1[index] = want;
#if defined(BE_MVP_IO_TEST_LEAF_MODEL)
	l0[leaf] = test_pte(BE_MVP_IO_T_LEAF_GPA, TEST_LEAF);
	if (!test_page(l0, leaf, test_pte(BE_MVP_IO_T_LEAF_GPA, TEST_LEAF)))
		return 0;
#endif
	root[0] = test_pte(mailbox + BE_MVP_IO_T_L1_OFFSET, BE_MVP_PTE_V);
	be_mvp_exec_fence_rw_rw();
	return root[0] == test_pte(mailbox + BE_MVP_IO_T_L1_OFFSET,
				   BE_MVP_PTE_V) && test_page(l1, index, want);
}
#endif
