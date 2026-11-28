// SPDX-License-Identifier: GPL-3.0-only
/*
 * Copyright (C) 2026 James Morris <jmorris@namei.org>
 *
 * Purpose: host coverage for io-service's unit in the monitor
 *          (planning/mvp-m15-design.md, 4.6, 4.7, and section 8, item 3):
 *          BAR0's leaves in the owner's root against an independent model
 *          of every pool byte, the walker's acceptance of that root and its
 *          refusals (every single-bit flip of every nonzero entry, every
 *          zero byte of BAR0's two pages made nonzero, a fifth leaf, an
 *          executable leaf, a leaf off BAR0, a third root entry), the
 *          builder's refusals, and the accepted walker's refusal of a root
 *          that holds BAR0; the exit decoder on every load and store width
 *          from 32-bit and compressed instructions and on each refused
 *          form, VU mode among them; the configuration window's answers
 *          from the unit's copy, 00:00.0's read-only copy, and an absent
 *          function, the copy's masked writes and a BAR's sizing, and the
 *          dropped writes; and the interrupt file's identities.
 * Trust:   host evidence only. No CSR, fence, guest entry, QEMU, or hardware
 *          behaviour is exercised.
 * Scope:   io-service's monitors (built with BE_MVP_IO_SERVICE).
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "mvp-unit.h"

static unsigned long assertions;
static unsigned long scenarios;

#define CHECK(condition) \
	do { \
		++assertions; \
		if (!(condition)) { \
			printf("BE_MVP_UNIT_CHECK: assertion failed: %s:%d: %s\n", \
			       __FILE__, __LINE__, #condition); \
			exit(1); \
		} \
	} while (0)

#define SCENARIO() \
	do { \
		++scenarios; \
	} while (0)

#define PAGE			BE_U64_C(0x1000)
#define MIB			(BE_U64_C(1) << 20)
#define GIB			(BE_U64_C(1) << 30)
#define POOL_BYTES		BE_MVP_GSTAGE_POOL_BYTES
/* The leaves' flags, literals of the test's own: V R W U A D, and V R U A. */
#define LEAF_RW			BE_U64_C(0xd7)
#define LEAF_R			BE_U64_C(0x53)
#define RIGHT_R			BE_MVP_GSTAGE_RIGHT_READ
#define RIGHT_RW		(BE_MVP_GSTAGE_RIGHT_READ | \
				 BE_MVP_GSTAGE_RIGHT_WRITE)
/* hstatus: GVA, SPV, SPVP. */
#define HS_GVA			(BE_U64_C(1) << 6)
#define HS_SPV			(BE_U64_C(1) << 7)
#define HS_SPVP			(BE_U64_C(1) << 8)
#define HS_VS			(HS_GVA | HS_SPV | HS_SPVP)
#define WINDOW_GPA		BE_U64_C(0x30000000)
#define FILE_GPA		BE_U64_C(0x40010000)
#define UNIT_PAGE		BE_U64_C(0x10)

static be_u8 pool[POOL_BYTES];
static be_u8 expected[POOL_BYTES];
static be_u8 work[POOL_BYTES];

static void put_le64(be_u8 *destination, be_u64 value)
{
	unsigned int byte;

	for (byte = 0U; byte < 8U; ++byte)
		destination[byte] = (be_u8)(value >> (8U * byte));
}

static be_u64 get_le64(const be_u8 *source)
{
	be_u64 value = 0U;
	unsigned int byte;

	for (byte = 0U; byte < 8U; ++byte)
		value |= (be_u64)source[byte] << (8U * byte);
	return value;
}

/* VS domain 1's fixed window, pool, VMID, and hart (mvp-layout.h). */
static struct be_mvp_gstage_desc io_desc(void)
{
	struct be_mvp_gstage_desc desc = { BE_MVP_GUEST_GPA, BE_MVP_G1_HPA,
					   BE_MVP_GUEST_BYTES,
					   BE_MVP_G1_ROOT_HPA, BE_MVP_G1_VMID,
					   BE_MVP_DOMAIN1_HART };

	return desc;
}

/* io-service's two pages: the request page (VS domain 0 writes, VS domain
 * 1 reads) and the response page (VS domain 1 writes, VS domain 0 reads). */
static struct be_mvp_gstage_page io_pages[2] = {
	{ BE_U64_C(0x84000000), BE_U64_C(0x118000000), PAGE,
	  BE_MVP_PAGE_CHANNEL, 0U, 1U, { RIGHT_RW, RIGHT_R } },
	{ BE_U64_C(0x84001000), BE_U64_C(0x118001000), PAGE,
	  BE_MVP_PAGE_CHANNEL, 1U, 0U, { RIGHT_R, RIGHT_RW } },
};

/* BAR0, at its host-physical address (mvp-unit-layout.h). */
static struct be_mvp_unit_extent io_unit(void)
{
	struct be_mvp_unit_extent unit = { BE_MVP_UNIT_BAR_GPA,
					   BE_MVP_UNIT_BAR_GPA,
					   BE_MVP_UNIT_BAR_BYTES };

	return unit;
}

/*
 * An independent model of the owner's pool from the Sv39x4 rules alone:
 * the window's root entry and 2 MiB leaves (V R W X U A D), the level-1
 * pointer to the level-0 page at +0x5000 and the pages' leaves for
 * @domain, then BAR0's root entry onto +0x6000, its pointer there onto
 * +0x7000, and its leaves.
 */
static void model(const struct be_mvp_gstage_desc *desc,
		  const struct be_mvp_unit_extent *unit, be_u64 domain)
{
	be_u64 index;

	memset(expected, 0, sizeof(expected));
	put_le64(expected + (desc->gpa_base / GIB) * 8U,
		 1U | (((desc->pool_pa + 0x4000U) / PAGE) << 10));
	for (index = 0U; index < desc->size / (2U * MIB); ++index)
		put_le64(expected + 0x4000U +
				 ((desc->gpa_base % GIB) / (2U * MIB) + index) *
					 8U,
			 0xdfU | (((desc->hpa_base + index * 2U * MIB) / PAGE)
				  << 10));
	put_le64(expected + 0x4000U + ((io_pages[0].gpa % GIB) / (2U * MIB)) * 8U,
		 1U | (((desc->pool_pa + 0x5000U) / PAGE) << 10));
	for (index = 0U; index < 2U; ++index)
		put_le64(expected + 0x5000U +
				 ((io_pages[index].gpa % (2U * MIB)) / PAGE) *
					 8U,
			 (io_pages[index].rights[domain] == RIGHT_RW ? LEAF_RW :
								       LEAF_R) |
				 ((io_pages[index].hpa / PAGE) << 10));
	if (unit == (const struct be_mvp_unit_extent *)0)
		return;
	put_le64(expected + (unit->gpa / GIB) * 8U,
		 1U | (((desc->pool_pa + 0x6000U) / PAGE) << 10));
	put_le64(expected + 0x6000U + ((unit->gpa % GIB) / (2U * MIB)) * 8U,
		 1U | (((desc->pool_pa + 0x7000U) / PAGE) << 10));
	for (index = 0U; index < unit->bytes / PAGE; ++index)
		put_le64(expected + 0x7000U +
				 ((unit->gpa % (2U * MIB)) / PAGE + index) * 8U,
			 LEAF_RW | (((unit->hpa / PAGE) + index) << 10));
}

/* The owner's root as the monitor builds it: the pages, then BAR0. */
static void build_owner(const struct be_mvp_unit_extent *unit)
{
	struct be_mvp_gstage_desc desc = io_desc();

	CHECK(be_mvp_gstage_build_pages(&desc, io_pages, 2U, 1U, pool,
					POOL_BYTES) == BE_MVP_GSTAGE_OK);
	CHECK(be_mvp_gstage_build_unit(&desc, unit, pool, POOL_BYTES) ==
	      BE_MVP_GSTAGE_OK);
}

static enum be_mvp_gstage_error walk_owner(const be_u8 *bytes,
					   const struct be_mvp_unit_extent *unit)
{
	struct be_mvp_gstage_desc desc = io_desc();
	struct be_mvp_gstage_map map;
	struct be_mvp_gstage_leaves leaves;

	return be_mvp_gstage_walk_unit(&desc, io_pages, 2U, unit, bytes,
				       POOL_BYTES, &map, &leaves);
}

static int pool_zero(const be_u8 *bytes)
{
	be_u64 index;

	for (index = 0U; index < POOL_BYTES; ++index)
		if (bytes[index] != 0U)
			return 0;
	return 1;
}

/* The built root, byte for byte the model's; the walk's map and leaves are
 * the accepted walker's for the same root without BAR0. */
static void test_unit_root(void)
{
	struct be_mvp_gstage_desc desc = io_desc();
	struct be_mvp_unit_extent unit = io_unit();
	struct be_mvp_gstage_map map;
	struct be_mvp_gstage_map plain_map;
	struct be_mvp_gstage_leaves leaves;
	struct be_mvp_gstage_leaves plain_leaves;

	SCENARIO();
	build_owner(&unit);
	model(&desc, &unit, 1U);
	CHECK(memcmp(pool, expected, sizeof(pool)) == 0);
	CHECK(get_le64(pool + 8U) == 0x4080d801U);
	CHECK(get_le64(pool + 0x6000U) == 0x4080dc01U);
	CHECK(get_le64(pool + 0x7000U) == 0x100000d7U);
	CHECK(get_le64(pool + 0x7018U) == 0x10000cd7U);
	CHECK(be_mvp_gstage_walk_unit(&desc, io_pages, 2U, &unit, pool,
				      POOL_BYTES, &map, &leaves) ==
	      BE_MVP_GSTAGE_OK);
	CHECK(be_mvp_gstage_build_pages(&desc, io_pages, 2U, 1U, work,
					POOL_BYTES) == BE_MVP_GSTAGE_OK);
	CHECK(be_mvp_gstage_walk_pages(&desc, io_pages, 2U, work, POOL_BYTES,
				       &plain_map, &plain_leaves) ==
	      BE_MVP_GSTAGE_OK);
	CHECK(memcmp(&map, &plain_map, sizeof(map)) == 0);
	CHECK(memcmp(&leaves, &plain_leaves, sizeof(leaves)) == 0);
	CHECK(map.hgatp == BE_MVP_G1_HGATP && map.leaves == 32U);
	/* DBCN reaches the window alone: not BAR0. */
	{
		be_u64 hpa = 0U;

		CHECK(!be_mvp_gstage_translate(&map, BE_MVP_UNIT_BAR_GPA, 4U,
					       &hpa));
		CHECK(hpa == 0U);
	}
	/* The accepted walker refuses the root that holds BAR0. */
	CHECK(be_mvp_gstage_walk_pages(&desc, io_pages, 2U, pool, POOL_BYTES,
				       &plain_map, &plain_leaves) ==
	      BE_MVP_GSTAGE_ROOT);
	CHECK(plain_map.hgatp == 0U);
}

/* Every single-bit flip of every nonzero entry is refused. */
static void test_unit_flips(void)
{
	struct be_mvp_unit_extent unit = io_unit();
	be_u64 entry;
	unsigned int bit;

	SCENARIO();
	build_owner(&unit);
	for (entry = 0U; entry < POOL_BYTES / 8U; ++entry) {
		be_u64 pte = get_le64(pool + entry * 8U);

		if (pte == 0U)
			continue;
		for (bit = 0U; bit < 64U; ++bit) {
			memcpy(work, pool, sizeof(work));
			put_le64(work + entry * 8U, pte ^ (BE_U64_C(1) << bit));
			CHECK(walk_owner(work, &unit) != BE_MVP_GSTAGE_OK);
		}
	}
}

/* Every zero byte of BAR0's two pages, made nonzero, is refused. */
static void test_unit_bytes(void)
{
	struct be_mvp_unit_extent unit = io_unit();
	be_u64 index;

	SCENARIO();
	build_owner(&unit);
	memcpy(work, pool, sizeof(work));
	for (index = BE_MVP_UNIT_GSTAGE_L1_OFFSET; index < POOL_BYTES; ++index) {
		if (pool[index] != 0U)
			continue;
		work[index] = 0x01U;
		CHECK(walk_owner(work, &unit) != BE_MVP_GSTAGE_OK);
		work[index] = 0x00U;
	}
	CHECK(walk_owner(work, &unit) == BE_MVP_GSTAGE_OK);
}

/* One entry of the owner's pool replaced, refused with @error. */
static void check_entry(be_u64 offset, be_u64 value,
			enum be_mvp_gstage_error error)
{
	struct be_mvp_unit_extent unit = io_unit();

	memcpy(work, pool, sizeof(work));
	put_le64(work + offset, value);
	CHECK(walk_owner(work, &unit) == error);
}

/* The walker's named refusals. */
static void test_unit_walker(void)
{
	struct be_mvp_unit_extent unit = io_unit();
	struct be_mvp_unit_extent other = io_unit();
	be_u64 window_pointer;
	be_u64 unit_pointer;
	be_u64 leaf;

	SCENARIO();
	build_owner(&unit);
	window_pointer = get_le64(pool + 2U * 8U);
	unit_pointer = get_le64(pool + 1U * 8U);
	leaf = get_le64(pool + 0x7000U);
	/* A fifth leaf, an executable leaf, a leaf onto another page. */
	check_entry(0x7020U, LEAF_RW | ((0x40004000U / PAGE) << 10),
		    BE_MVP_GSTAGE_L0);
	check_entry(0x7000U, leaf | 0x08U, BE_MVP_GSTAGE_L0);
	check_entry(0x7000U, leaf + (BE_U64_C(1) << 10), BE_MVP_GSTAGE_L0);
	check_entry(0x7000U, (leaf & ~BE_U64_C(0x3ff)) | LEAF_R,
		    BE_MVP_GSTAGE_L0);
	check_entry(0x7000U, 0U, BE_MVP_GSTAGE_L0);
	/* BAR0's pointer missing, moved, or onto the level-1 page; a third
	 * root entry. */
	check_entry(8U, 0U, BE_MVP_GSTAGE_ROOT);
	check_entry(8U, window_pointer, BE_MVP_GSTAGE_ROOT);
	check_entry(3U * 8U, unit_pointer, BE_MVP_GSTAGE_ROOT);
	check_entry(5U * 8U, 1U | ((0x102037000U / PAGE) << 10),
		    BE_MVP_GSTAGE_ROOT);
	/* The level-1 page of BAR0: a second pointer, a leaf. */
	check_entry(0x6008U, get_le64(pool + 0x6000U), BE_MVP_GSTAGE_L1);
	check_entry(0x6000U, LEAF_RW | ((0x40000000U / PAGE) << 10),
		    BE_MVP_GSTAGE_L1);
	/* The window's run and pages keep their rules. */
	check_entry(0x4000U + 33U * 8U, get_le64(pool + 0x4000U) +
			(BE_U64_C(0x200) << 10), BE_MVP_GSTAGE_L1);
	/* Another unit than the root's: off by a page, smaller, larger. */
	other.hpa += PAGE;
	CHECK(walk_owner(pool, &other) == BE_MVP_GSTAGE_L0);
	other = io_unit();
	other.bytes = 3U * PAGE;
	CHECK(walk_owner(pool, &other) == BE_MVP_GSTAGE_L0);
	other.bytes = 5U * PAGE;
	CHECK(walk_owner(pool, &other) == BE_MVP_GSTAGE_L0);
	/* A unit over a declared page is refused before any byte is read. */
	other = io_unit();
	other.hpa = io_pages[1].hpa;
	CHECK(walk_owner(pool, &other) == BE_MVP_GSTAGE_PAGE);
	CHECK(walk_owner(pool, (const struct be_mvp_unit_extent *)0) ==
	      BE_MVP_GSTAGE_NULL);
}

/* A root whose level-0 page no pointer names: that page stays zero. */
static void test_unit_unpointed(void)
{
	static const struct be_mvp_gstage_page alone[1] = {
		{ BE_U64_C(0x84000000), BE_U64_C(0x118000000), PAGE,
		  BE_MVP_PAGE_CHANNEL, 0U, 1U, { RIGHT_RW, 0U } },
	};
	struct be_mvp_gstage_desc desc = io_desc();
	struct be_mvp_unit_extent unit = io_unit();
	struct be_mvp_gstage_map map;
	struct be_mvp_gstage_leaves leaves;
	be_u64 index;

	SCENARIO();
	CHECK(be_mvp_gstage_build_pages(&desc, alone, 1U, 1U, pool,
					POOL_BYTES) == BE_MVP_GSTAGE_OK);
	CHECK(be_mvp_gstage_build_unit(&desc, &unit, pool, POOL_BYTES) ==
	      BE_MVP_GSTAGE_OK);
	CHECK(get_le64(pool + 0x4000U + 32U * 8U) == 0U);
	CHECK(be_mvp_gstage_walk_unit(&desc, alone, 1U, &unit, pool,
				      POOL_BYTES, &map, &leaves) ==
	      BE_MVP_GSTAGE_OK);
	CHECK(leaves.page[0].pte == 0U && map.leaves == 32U);
	for (index = 0x5000U; index < 0x6000U; index += 0x3ffU) {
		memcpy(work, pool, sizeof(work));
		work[index] = 0x80U;
		CHECK(be_mvp_gstage_walk_unit(&desc, alone, 1U, &unit, work,
					      POOL_BYTES, &map, &leaves) ==
		      BE_MVP_GSTAGE_SPARE);
		CHECK(map.hgatp == 0U);
	}
}

/* The builder refuses, and scrubs the pool, for every rule. */
static void check_build_refused(const struct be_mvp_gstage_desc *desc,
				const struct be_mvp_unit_extent *unit,
				enum be_mvp_gstage_error error)
{
	struct be_mvp_gstage_desc owner = io_desc();

	CHECK(be_mvp_gstage_build_pages(&owner, io_pages, 2U, 1U, pool,
					POOL_BYTES) == BE_MVP_GSTAGE_OK);
	CHECK(be_mvp_gstage_build_unit(desc, unit, pool, POOL_BYTES) == error);
	CHECK(pool_zero(pool));
}

static void test_unit_builder(void)
{
	struct be_mvp_gstage_desc desc = io_desc();
	struct be_mvp_unit_extent unit;

	SCENARIO();
	unit = io_unit();
	unit.gpa = BE_MVP_GUEST_GPA + 0x3000000U;
	check_build_refused(&desc, &unit, BE_MVP_GSTAGE_PAGE);
	unit = io_unit();
	unit.gpa += 0x800U;
	check_build_refused(&desc, &unit, BE_MVP_GSTAGE_PAGE);
	unit = io_unit();
	unit.hpa += 0x800U;
	check_build_refused(&desc, &unit, BE_MVP_GSTAGE_PAGE);
	unit = io_unit();
	unit.bytes = 0x4800U;
	check_build_refused(&desc, &unit, BE_MVP_GSTAGE_PAGE);
	unit = io_unit();
	unit.bytes = 0U;
	check_build_refused(&desc, &unit, BE_MVP_GSTAGE_PAGE);
	unit = io_unit();
	unit.gpa = 0x401fe000U;
	check_build_refused(&desc, &unit, BE_MVP_GSTAGE_PAGE);
	unit = io_unit();
	unit.hpa = BE_MVP_G1_HPA + 0x200000U;
	check_build_refused(&desc, &unit, BE_MVP_GSTAGE_PAGE);
	unit = io_unit();
	unit.hpa = BE_MVP_G1_ROOT_HPA + 0x6000U;
	check_build_refused(&desc, &unit, BE_MVP_GSTAGE_PAGE);
	unit = io_unit();
	unit.gpa = BE_U64_C(1) << 41;
	check_build_refused(&desc, &unit, BE_MVP_GSTAGE_PAGE);
	unit = io_unit();
	unit.hpa = (BE_U64_C(1) << 56) - PAGE;
	check_build_refused(&desc, &unit, BE_MVP_GSTAGE_PAGE);
	unit = io_unit();
	check_build_refused((const struct be_mvp_gstage_desc *)0, &unit,
			    BE_MVP_GSTAGE_NULL);
	check_build_refused(&desc, (const struct be_mvp_unit_extent *)0,
			    BE_MVP_GSTAGE_NULL);
	desc.vmid = BE_MVP_GSTAGE_VMID_LIMIT;
	check_build_refused(&desc, &unit, BE_MVP_GSTAGE_DESC);
	desc = io_desc();
	/* A pool that already holds BAR0, or a byte in a spare page. */
	build_owner(&unit);
	CHECK(be_mvp_gstage_build_unit(&desc, &unit, pool, POOL_BYTES) ==
	      BE_MVP_GSTAGE_ROOT);
	CHECK(pool_zero(pool));
	CHECK(be_mvp_gstage_build_pages(&desc, io_pages, 2U, 1U, pool,
					POOL_BYTES) == BE_MVP_GSTAGE_OK);
	pool[POOL_BYTES - 1U] = 1U;
	CHECK(be_mvp_gstage_build_unit(&desc, &unit, pool, POOL_BYTES) ==
	      BE_MVP_GSTAGE_SPARE);
	CHECK(pool_zero(pool));
	/* No pool, or one of the wrong size, is never written. */
	memset(work, 0x5a, sizeof(work));
	CHECK(be_mvp_gstage_build_unit(&desc, &unit, (be_u8 *)0, POOL_BYTES) ==
	      BE_MVP_GSTAGE_NULL);
	CHECK(be_mvp_gstage_build_unit(&desc, &unit, work, POOL_BYTES - 8U) ==
	      BE_MVP_GSTAGE_POOL);
	CHECK(work[0] == 0x5aU && work[POOL_BYTES - 1U] == 0x5aU);
}

/* A unit of a whole 2 MiB region, and one in its last page; VS domain 0's
 * root with BAR0 is refused by the accepted walker. */
static void test_unit_edges(void)
{
	struct be_mvp_gstage_desc desc = io_desc();
	struct be_mvp_gstage_desc zero = io_desc();
	struct be_mvp_unit_extent unit = { BE_U64_C(0x40200000),
					   BE_U64_C(0x140000000),
					   2U * MIB };
	struct be_mvp_gstage_map map;
	struct be_mvp_gstage_leaves leaves;

	SCENARIO();
	build_owner(&unit);
	model(&desc, &unit, 1U);
	CHECK(memcmp(pool, expected, sizeof(pool)) == 0);
	CHECK(walk_owner(pool, &unit) == BE_MVP_GSTAGE_OK);
	unit.gpa = BE_U64_C(0x5ffff000);
	unit.bytes = PAGE;
	build_owner(&unit);
	model(&desc, &unit, 1U);
	CHECK(memcmp(pool, expected, sizeof(pool)) == 0);
	CHECK(walk_owner(pool, &unit) == BE_MVP_GSTAGE_OK);
	unit = io_unit();
	zero.hpa_base = BE_MVP_G0_HPA;
	zero.pool_pa = BE_MVP_G0_ROOT_HPA;
	zero.vmid = BE_MVP_G0_VMID;
	zero.hart = BE_MVP_DOMAIN0_HART;
	CHECK(be_mvp_gstage_build_pages(&zero, io_pages, 2U, 0U, pool,
					POOL_BYTES) == BE_MVP_GSTAGE_OK);
	CHECK(be_mvp_gstage_build_unit(&zero, &unit, pool, POOL_BYTES) ==
	      BE_MVP_GSTAGE_OK);
	CHECK(be_mvp_gstage_walk_pages(&zero, io_pages, 2U, pool, POOL_BYTES,
				       &map, &leaves) == BE_MVP_GSTAGE_ROOT);
}

/* The exits. */
static const struct be_mvp_unit_window io_window = {
	WINDOW_GPA, BE_U64_C(0x100000), UNIT_PAGE, 0U, FILE_GPA
};

static be_u64 load_insn(be_u64 funct3, be_u64 rd, int compressed)
{
	be_u64 insn = (funct3 << 12) | (rd << 7) | 0x03U;

	return compressed ? insn & ~BE_U64_C(2) : insn;
}

static be_u64 store_insn(be_u64 funct3, be_u64 rs2, int compressed)
{
	be_u64 insn = (rs2 << 20) | (funct3 << 12) | 0x23U;

	return compressed ? insn & ~BE_U64_C(2) : insn;
}

static struct be_mvp_exit exit_at(be_u64 cause, be_u64 gpa, be_u64 htinst)
{
	struct be_mvp_exit record;

	memset(&record, 0, sizeof(record));
	record.frame.scause = cause;
	record.frame.htval = gpa >> 2;
	/* A guest virtual address whose low bits are the GPA's. */
	record.frame.stval = BE_U64_C(0xffffffd800000000) | (gpa & 0xfffU);
	record.frame.sepc = BE_U64_C(0xffffffff80001000);
	record.hstatus = HS_VS;
	record.htinst = htinst;
	return record;
}

static be_u64 decode(const struct be_mvp_exit *record,
		     struct be_mvp_unit_access *access)
{
	return be_mvp_unit_decode(record, &io_window, access);
}

/* Every load and store width, from 32-bit and compressed instructions, at
 * the unit's function, 00:00.0, and an absent one. */
static void test_decode_forms(void)
{
	static const be_u64 loads[6][3] = {
		{ 0U, 1U, 1U }, { 1U, 2U, 1U }, { 2U, 4U, 1U },
		{ 4U, 1U, 0U }, { 5U, 2U, 0U }, { 6U, 4U, 0U },
	};
	static const be_u64 pages[3][2] = {
		{ UNIT_PAGE, BE_MVP_UNIT_TARGET_UNIT },
		{ 0U, BE_MVP_UNIT_TARGET_HOST },
		{ 0x11U, BE_MVP_UNIT_TARGET_ABSENT },
	};
	struct be_mvp_unit_access access;
	struct be_mvp_exit record;
	unsigned int form;
	unsigned int page;
	int compressed;

	SCENARIO();
	for (page = 0U; page < 3U; ++page)
		for (compressed = 0; compressed < 2; ++compressed)
			for (form = 0U; form < 6U; ++form) {
				be_u64 width = loads[form][1];
				be_u64 gpa = WINDOW_GPA +
					     (pages[page][0] << 12) + 0x10U -
					     width;

				record = exit_at(21U, gpa,
						 load_insn(loads[form][0],
							   11U + form,
							   compressed));
				CHECK(decode(&record, &access) ==
				      BE_MVP_UNIT_ACCESS_CONFIG);
				CHECK(access.kind == BE_MVP_UNIT_ACCESS_CONFIG);
				CHECK(access.target == pages[page][1]);
				CHECK(access.store == 0U);
				CHECK(access.width == width);
				CHECK(access.sign == loads[form][2]);
				CHECK(access.reg == 11U + form);
				CHECK(access.length == (compressed ? 2U : 4U));
				CHECK(access.offset == 0x10U - width);
				if (form >= 3U)
					continue;
				record = exit_at(23U, gpa,
						 store_insn(loads[form][0],
							    20U + form,
							    compressed));
				CHECK(decode(&record, &access) ==
				      BE_MVP_UNIT_ACCESS_CONFIG);
				CHECK(access.store == 1U && access.sign == 0U);
				CHECK(access.width == width);
				CHECK(access.reg == 20U + form);
				CHECK(access.target == pages[page][1]);
				CHECK(access.length == (compressed ? 2U : 4U));
			}
	/* The window's first and last bytes. */
	record = exit_at(21U, WINDOW_GPA, load_insn(4U, 5U, 0));
	CHECK(decode(&record, &access) == BE_MVP_UNIT_ACCESS_CONFIG &&
	      access.target == BE_MVP_UNIT_TARGET_HOST && access.offset == 0U);
	record = exit_at(21U, WINDOW_GPA + 0xfffffU, load_insn(4U, 5U, 0));
	CHECK(decode(&record, &access) == BE_MVP_UNIT_ACCESS_CONFIG &&
	      access.target == BE_MVP_UNIT_TARGET_ABSENT &&
	      access.offset == 0xfffU);
}

/* One refused record: none of the unit's, and the access left zero. */
static void check_none(const struct be_mvp_exit *record)
{
	struct be_mvp_unit_access access;

	memset(&access, 0x5a, sizeof(access));
	CHECK(decode(record, &access) == BE_MVP_UNIT_ACCESS_NONE);
	CHECK(access.kind == 0U && access.width == 0U && access.reg == 0U &&
	      access.length == 0U && access.offset == 0U);
}

static void test_decode_refusals(void)
{
	be_u64 gpa = WINDOW_GPA + (UNIT_PAGE << 12) + 4U;
	struct be_mvp_exit record;
	struct be_mvp_unit_access access;
	be_u64 funct3;

	SCENARIO();
	/* Other causes; VU mode; no SPV; no GVA; htval out of range. */
	record = exit_at(20U, gpa, load_insn(2U, 5U, 0));
	check_none(&record);
	record = exit_at(13U, gpa, load_insn(2U, 5U, 0));
	check_none(&record);
	record = exit_at(22U, gpa, load_insn(2U, 5U, 0));
	check_none(&record);
	record = exit_at(21U, gpa, load_insn(2U, 5U, 0));
	record.hstatus = HS_GVA | HS_SPV;
	check_none(&record);
	record.hstatus = HS_GVA | HS_SPVP;
	check_none(&record);
	record.hstatus = HS_SPV | HS_SPVP;
	check_none(&record);
	record.hstatus = HS_VS;
	record.frame.htval = BE_MVP_HTVAL_LIMIT;
	check_none(&record);
	/* htinst: none, too wide, not transformed, its fields. */
	record = exit_at(21U, gpa, 0U);
	check_none(&record);
	record = exit_at(21U, gpa, load_insn(2U, 5U, 0) | (BE_U64_C(1) << 32));
	check_none(&record);
	record = exit_at(21U, gpa, load_insn(2U, 5U, 0) & ~BE_U64_C(3));
	check_none(&record);
	record = exit_at(21U, gpa, (load_insn(2U, 5U, 0) & ~BE_U64_C(3)) | 2U);
	check_none(&record);
	record = exit_at(21U, gpa, load_insn(2U, 5U, 0) | (BE_U64_C(1) << 15));
	check_none(&record);
	record = exit_at(21U, gpa, load_insn(2U, 5U, 0) | (BE_U64_C(1) << 20));
	check_none(&record);
	record = exit_at(21U, gpa, load_insn(2U, 5U, 0) | (BE_U64_C(1) << 31));
	check_none(&record);
	record = exit_at(23U, gpa, store_insn(2U, 5U, 0) | (BE_U64_C(1) << 7));
	check_none(&record);
	record = exit_at(23U, gpa, store_insn(2U, 5U, 0) | (BE_U64_C(1) << 25));
	check_none(&record);
	/* ld, the reserved load, sd and every wider store; FP and AMO. */
	record = exit_at(21U, gpa & ~BE_U64_C(7), load_insn(3U, 5U, 0));
	check_none(&record);
	record = exit_at(21U, gpa, load_insn(7U, 5U, 0));
	check_none(&record);
	for (funct3 = 3U; funct3 < 8U; ++funct3) {
		record = exit_at(23U, gpa & ~BE_U64_C(7),
				 store_insn(funct3, 5U, 0));
		check_none(&record);
	}
	record = exit_at(21U, gpa, load_insn(2U, 5U, 0) | 0x04U);
	check_none(&record);
	record = exit_at(23U, gpa, store_insn(2U, 5U, 0) | 0x04U);
	check_none(&record);
	record = exit_at(23U, gpa, (BE_U64_C(2) << 12) | 0x2fU);
	check_none(&record);
	/* A load reported as a store's fault, and the reverse. */
	record = exit_at(23U, gpa, load_insn(2U, 5U, 0));
	check_none(&record);
	record = exit_at(21U, gpa, store_insn(2U, 5U, 0));
	check_none(&record);
	/* Misaligned; below the window; past it. */
	record = exit_at(21U, gpa + 2U, load_insn(2U, 5U, 0));
	check_none(&record);
	record = exit_at(21U, gpa + 1U, load_insn(1U, 5U, 0));
	check_none(&record);
	record = exit_at(21U, WINDOW_GPA - 4U, load_insn(2U, 5U, 0));
	check_none(&record);
	record = exit_at(21U, WINDOW_GPA + 0x100000U, load_insn(2U, 5U, 0));
	check_none(&record);
	/* BAR0 and the window's own GPA are not the unit's either. */
	record = exit_at(21U, BE_MVP_UNIT_BAR_GPA, load_insn(2U, 5U, 0));
	check_none(&record);
	record = exit_at(23U, BE_MVP_GUEST_GPA, store_insn(2U, 5U, 0));
	check_none(&record);
	/* Absent pointers. */
	record = exit_at(21U, gpa, load_insn(2U, 5U, 0));
	CHECK(be_mvp_unit_decode((const struct be_mvp_exit *)0, &io_window,
				 &access) == BE_MVP_UNIT_ACCESS_NONE);
	CHECK(be_mvp_unit_decode(&record, (const struct be_mvp_unit_window *)0,
				 &access) == BE_MVP_UNIT_ACCESS_NONE);
	CHECK(be_mvp_unit_decode(&record, &io_window,
				 (struct be_mvp_unit_access *)0) ==
	      BE_MVP_UNIT_ACCESS_NONE);
}

/* The file's page: a 4-byte store to seteipnum_le or seteipnum_be alone. */
static void test_decode_file(void)
{
	struct be_mvp_unit_access access;
	struct be_mvp_exit record;
	int compressed;

	SCENARIO();
	for (compressed = 0; compressed < 2; ++compressed) {
		record = exit_at(23U, FILE_GPA, store_insn(2U, 9U, compressed));
		CHECK(decode(&record, &access) == BE_MVP_UNIT_ACCESS_FILE);
		CHECK(access.offset == 0U && access.reg == 9U &&
		      access.width == 4U && access.store == 1U &&
		      access.length == (compressed ? 2U : 4U));
		record = exit_at(23U, FILE_GPA + 4U,
				 store_insn(2U, 9U, compressed));
		CHECK(decode(&record, &access) == BE_MVP_UNIT_ACCESS_FILE);
		CHECK(access.offset == 4U);
	}
	record = exit_at(23U, FILE_GPA + 8U, store_insn(2U, 9U, 0));
	check_none(&record);
	record = exit_at(23U, FILE_GPA, store_insn(1U, 9U, 0));
	check_none(&record);
	record = exit_at(23U, FILE_GPA, store_insn(0U, 9U, 0));
	check_none(&record);
	record = exit_at(21U, FILE_GPA, load_insn(2U, 9U, 0));
	check_none(&record);
	record = exit_at(21U, FILE_GPA, load_insn(6U, 9U, 0));
	check_none(&record);
	record = exit_at(23U, FILE_GPA, store_insn(2U, 9U, 0));
	record.hstatus = HS_GVA | HS_SPV;
	check_none(&record);
	record = exit_at(23U, FILE_GPA + 0x1000U, store_insn(2U, 9U, 0));
	check_none(&record);
}

static be_u32 copy[BE_MVP_UNIT_CONFIG_WORDS];
static be_u32 copy_before[BE_MVP_UNIT_CONFIG_WORDS];
static be_u32 host[BE_MVP_UNIT_CONFIG_WORDS];
static be_u32 host_before[BE_MVP_UNIT_CONFIG_WORDS];

/* The copy's writable words in this test: COMMAND, the cache line, BAR0's
 * two halves, and a word written in two masks. */
static const struct be_mvp_unit_mask masks[] = {
	{ 1U, 0x00000547U }, { 3U, 0x000000ffU }, { 4U, 0xffffc000U },
	{ 5U, 0xffffffffU }, { 0x22U, 0x0000ff00U }, { 0x22U, 0x00ff0000U },
};
#define MASKS	(sizeof(masks) / sizeof(masks[0]))

static void fill_copies(void)
{
	be_u64 index;

	for (index = 0U; index < BE_MVP_UNIT_CONFIG_WORDS; ++index) {
		copy[index] = (be_u32)(0x80706050U ^ (index * 0x01010101U));
		host[index] = (be_u32)(0x00112233U + index);
	}
	copy[4] = 0x40000004U;
	copy[5] = 0U;
	memcpy(copy_before, copy, sizeof(copy));
	memcpy(host_before, host, sizeof(host));
}

static struct be_mvp_unit_access config_access(be_u64 target, be_u64 store,
					       be_u64 width, be_u64 sign,
					       be_u64 reg, be_u64 offset)
{
	struct be_mvp_unit_access access = { BE_MVP_UNIT_ACCESS_CONFIG, target,
					     store, width, sign, reg, 4U,
					     offset };

	return access;
}

/* A load's value: its bytes, extended as its form says. */
static be_u64 expected_load(be_u64 word, be_u64 offset, be_u64 width,
			    be_u64 sign)
{
	be_u64 bits = 8U * width;
	be_u64 value = (word >> (8U * (offset & 3U))) &
		       ((BE_U64_C(1) << bits) - 1U);

	if (sign != 0U && (value >> (bits - 1U)) != 0U)
		value |= ~((BE_U64_C(1) << bits) - 1U);
	return value;
}

static void test_config_loads(void)
{
	static const be_u64 targets[3] = { BE_MVP_UNIT_TARGET_UNIT,
					   BE_MVP_UNIT_TARGET_HOST,
					   BE_MVP_UNIT_TARGET_ABSENT };
	struct be_r4_frame frame;
	struct be_mvp_unit_access access;
	be_u64 target, width, offset, sign;

	SCENARIO();
	fill_copies();
	for (target = 0U; target < 3U; ++target)
		for (width = 1U; width <= 4U; width *= 2U)
			for (sign = 0U; sign < 2U; ++sign)
				for (offset = 0x100U; offset < 0x110U;
				     offset += width) {
					be_u64 word = targets[target] ==
						BE_MVP_UNIT_TARGET_UNIT ?
						copy[offset >> 2] :
						targets[target] ==
						BE_MVP_UNIT_TARGET_HOST ?
						host[offset >> 2] :
						BE_U64_C(0xffffffff);

					memset(&frame, 0, sizeof(frame));
					frame.sepc = 0x1000U;
					frame.gpr[9] = BE_U64_C(0x5a5a);
					access = config_access(targets[target],
							       0U, width, sign,
							       10U, offset);
					CHECK(be_mvp_unit_config(&access,
								 &frame, copy,
								 host, masks,
								 MASKS) ==
					      BE_MVP_UNIT_READ);
					CHECK(frame.gpr[9] ==
					      expected_load(word, offset, width,
							    sign));
					CHECK(frame.sepc == 0x1004U);
				}
	/* The absent function's all ones, and 00:00.0's bytes, signed. */
	memset(&frame, 0, sizeof(frame));
	access = config_access(BE_MVP_UNIT_TARGET_ABSENT, 0U, 1U, 1U, 1U, 3U);
	CHECK(be_mvp_unit_config(&access, &frame, copy, host, masks, MASKS) ==
	      BE_MVP_UNIT_READ);
	CHECK(frame.gpr[0] == ~BE_U64_C(0));
	access.sign = 0U;
	CHECK(be_mvp_unit_config(&access, &frame, copy, host, masks, MASKS) ==
	      BE_MVP_UNIT_READ);
	CHECK(frame.gpr[0] == 0xffU);
	/* x0 is never written; a compressed load advances sepc by 2. */
	memset(&frame, 0, sizeof(frame));
	access = config_access(BE_MVP_UNIT_TARGET_UNIT, 0U, 4U, 0U, 0U, 0U);
	access.length = 2U;
	CHECK(be_mvp_unit_config(&access, &frame, copy, host, masks, MASKS) ==
	      BE_MVP_UNIT_READ);
	{
		struct be_r4_frame zero;

		memset(&zero, 0, sizeof(zero));
		zero.sepc = 2U;
		CHECK(memcmp(&frame, &zero, sizeof(frame)) == 0);
	}
	CHECK(memcmp(copy, copy_before, sizeof(copy)) == 0);
	CHECK(memcmp(host, host_before, sizeof(host)) == 0);
}

/* One store of @value into @offset; the copy as @word after it. */
static void store_config(be_u64 target, be_u64 width, be_u64 offset,
			 be_u64 value, be_u64 result)
{
	struct be_r4_frame frame;
	struct be_mvp_unit_access access =
		config_access(target, 1U, width, 0U, 7U, offset);

	memset(&frame, 0, sizeof(frame));
	frame.gpr[6] = value;
	CHECK(be_mvp_unit_config(&access, &frame, copy, host, masks, MASKS) ==
	      result);
	CHECK(frame.sepc == 4U && frame.gpr[6] == value);
}

static void test_config_stores(void)
{
	struct be_r4_frame frame;
	struct be_mvp_unit_access access;

	SCENARIO();
	fill_copies();
	/* COMMAND under its mask; STATUS's half read-only. */
	store_config(BE_MVP_UNIT_TARGET_UNIT, 2U, 4U, 0xffffU,
		     BE_MVP_UNIT_WRITTEN);
	CHECK(copy[1] == ((copy_before[1] & ~0x547U) | 0x547U));
	store_config(BE_MVP_UNIT_TARGET_UNIT, 2U, 4U, 0x0006U,
		     BE_MVP_UNIT_WRITTEN);
	CHECK(copy[1] == ((copy_before[1] & ~0x547U) | 0x006U));
	store_config(BE_MVP_UNIT_TARGET_UNIT, 2U, 6U, 0xffffU,
		     BE_MVP_UNIT_DROPPED);
	CHECK(copy[1] == ((copy_before[1] & ~0x547U) | 0x006U));
	/* BAR0's sizing: all ones, the size read back, the old value. */
	store_config(BE_MVP_UNIT_TARGET_UNIT, 4U, 0x10U, 0xffffffffU,
		     BE_MVP_UNIT_WRITTEN);
	CHECK(copy[4] == 0xffffc004U);
	store_config(BE_MVP_UNIT_TARGET_UNIT, 4U, 0x14U, 0xffffffffU,
		     BE_MVP_UNIT_WRITTEN);
	CHECK(copy[5] == 0xffffffffU);
	store_config(BE_MVP_UNIT_TARGET_UNIT, 4U, 0x10U, 0x40000004U,
		     BE_MVP_UNIT_WRITTEN);
	store_config(BE_MVP_UNIT_TARGET_UNIT, 4U, 0x14U, 0U,
		     BE_MVP_UNIT_WRITTEN);
	CHECK(copy[4] == 0x40000004U && copy[5] == 0U);
	/* The cache line's byte; the next byte read-only; two masks of one
	 * word joined. */
	store_config(BE_MVP_UNIT_TARGET_UNIT, 1U, 0x0cU, 0x40U,
		     BE_MVP_UNIT_WRITTEN);
	CHECK(copy[3] == ((copy_before[3] & ~0xffU) | 0x40U));
	store_config(BE_MVP_UNIT_TARGET_UNIT, 1U, 0x0dU, 0x40U,
		     BE_MVP_UNIT_DROPPED);
	store_config(BE_MVP_UNIT_TARGET_UNIT, 4U, 0x88U, 0xffffffffU,
		     BE_MVP_UNIT_WRITTEN);
	CHECK(copy[0x22] == (copy_before[0x22] | 0x00ffff00U));
	/* A read-only word; a word past the table's. */
	store_config(BE_MVP_UNIT_TARGET_UNIT, 4U, 0U, 0U, BE_MVP_UNIT_DROPPED);
	store_config(BE_MVP_UNIT_TARGET_UNIT, 4U, 0xffcU, 0U,
		     BE_MVP_UNIT_DROPPED);
	/* 00:00.0 and an absent function: every write dropped, COMMAND
	 * among them. */
	store_config(BE_MVP_UNIT_TARGET_HOST, 2U, 4U, 0x0007U,
		     BE_MVP_UNIT_DROPPED);
	store_config(BE_MVP_UNIT_TARGET_HOST, 4U, 0x10U, 0xffffffffU,
		     BE_MVP_UNIT_DROPPED);
	store_config(BE_MVP_UNIT_TARGET_ABSENT, 4U, 4U, 0xffffffffU,
		     BE_MVP_UNIT_DROPPED);
	CHECK(memcmp(host, host_before, sizeof(host)) == 0);
	copy_before[1] = copy[1];
	copy_before[3] = copy[3];
	copy_before[0x22] = copy[0x22];
	CHECK(memcmp(copy, copy_before, sizeof(copy)) == 0);
	/* A store from x0 writes zero under the mask. */
	memset(&frame, 0, sizeof(frame));
	access = config_access(BE_MVP_UNIT_TARGET_UNIT, 1U, 1U, 0U, 0U, 0x0cU);
	CHECK(be_mvp_unit_config(&access, &frame, copy, host, masks, MASKS) ==
	      BE_MVP_UNIT_WRITTEN);
	CHECK(copy[3] == (copy_before[3] & ~0xffU));
	/* No mask table: every word read-only. */
	memset(&frame, 0, sizeof(frame));
	access = config_access(BE_MVP_UNIT_TARGET_UNIT, 1U, 4U, 0U, 7U, 0x10U);
	CHECK(be_mvp_unit_config(&access, &frame, copy, host,
				 (const struct be_mvp_unit_mask *)0, 0U) ==
	      BE_MVP_UNIT_DROPPED);
}

/* Malformed accesses: nothing read, nothing written, sepc kept. */
static void check_config_refused(const struct be_mvp_unit_access *access)
{
	struct be_r4_frame frame;

	memset(&frame, 0, sizeof(frame));
	frame.gpr[6] = 0x1234U;
	memcpy(copy_before, copy, sizeof(copy));
	CHECK(be_mvp_unit_config(access, &frame, copy, host, masks, MASKS) ==
	      0U);
	CHECK(frame.sepc == 0U && frame.gpr[9] == 0U);
	CHECK(memcmp(copy, copy_before, sizeof(copy)) == 0);
}

static void test_config_refusals(void)
{
	struct be_mvp_unit_access access;
	struct be_r4_frame frame;

	SCENARIO();
	fill_copies();
	access = config_access(BE_MVP_UNIT_TARGET_UNIT, 0U, 4U, 0U, 10U, 0x10U);
	access.kind = BE_MVP_UNIT_ACCESS_FILE;
	check_config_refused(&access);
	access = config_access(BE_MVP_UNIT_TARGET_UNIT, 0U, 3U, 0U, 10U, 0x10U);
	check_config_refused(&access);
	access = config_access(BE_MVP_UNIT_TARGET_UNIT, 0U, 8U, 0U, 10U, 0x10U);
	check_config_refused(&access);
	access = config_access(BE_MVP_UNIT_TARGET_UNIT, 0U, 4U, 0U, 10U, 0x12U);
	check_config_refused(&access);
	access = config_access(BE_MVP_UNIT_TARGET_UNIT, 0U, 1U, 0U, 10U,
			       0x1000U);
	check_config_refused(&access);
	access = config_access(BE_MVP_UNIT_TARGET_UNIT, 0U, 4U, 0U, 32U, 0x10U);
	check_config_refused(&access);
	access = config_access(BE_MVP_UNIT_TARGET_UNIT, 2U, 4U, 0U, 10U, 0x10U);
	check_config_refused(&access);
	access = config_access(BE_MVP_UNIT_TARGET_UNIT, 1U, 4U, 0U, 7U, 0x10U);
	access.length = 3U;
	check_config_refused(&access);
	memset(&frame, 0, sizeof(frame));
	access = config_access(BE_MVP_UNIT_TARGET_UNIT, 0U, 4U, 0U, 10U, 0x10U);
	CHECK(be_mvp_unit_config((const struct be_mvp_unit_access *)0, &frame,
				 copy, host, masks, MASKS) == 0U);
	CHECK(be_mvp_unit_config(&access, (struct be_r4_frame *)0, copy, host,
				 masks, MASKS) == 0U);
	CHECK(be_mvp_unit_config(&access, &frame, (be_u32 *)0, host, masks,
				 MASKS) == 0U);
	CHECK(be_mvp_unit_config(&access, &frame, copy, (const be_u32 *)0,
				 masks, MASKS) == 0U);
	CHECK(be_mvp_unit_config(&access, &frame, copy, host,
				 (const struct be_mvp_unit_mask *)0, 1U) == 0U);
	CHECK(frame.sepc == 0U);
}

/* The identity a file store raises. */
static be_u64 file_store(be_u64 offset, be_u64 value, be_u64 length,
			 be_u64 *sepc)
{
	struct be_r4_frame frame;
	struct be_mvp_unit_access access = { BE_MVP_UNIT_ACCESS_FILE, 0U, 1U,
					     4U, 0U, 9U, length, offset };
	be_u64 identity;

	memset(&frame, 0, sizeof(frame));
	frame.sepc = 0x2000U;
	frame.gpr[8] = value;
	identity = be_mvp_unit_file_identity(&access, &frame);
	*sepc = frame.sepc;
	return identity;
}

static void test_file_identity(void)
{
	struct be_mvp_unit_access access = { BE_MVP_UNIT_ACCESS_FILE, 0U, 1U,
					     4U, 0U, 0U, 4U, 0U };
	struct be_r4_frame frame;
	be_u64 sepc;
	be_u64 identity;

	SCENARIO();
	for (identity = 1U; identity < 256U; ++identity) {
		CHECK(file_store(0U, identity, 4U, &sepc) == identity);
		CHECK(sepc == 0x2004U);
		CHECK(file_store(4U, identity << 24, 2U, &sepc) == identity);
		CHECK(sepc == 0x2002U);
	}
	CHECK(file_store(0U, BE_U64_C(0x100000007), 4U, &sepc) == 7U);
	CHECK(file_store(4U, BE_U64_C(0x07000000), 4U, &sepc) == 7U);
	/* Identities 0 and 256 and up, and a big-endian value read as
	 * little-endian: refused, sepc kept. */
	CHECK(file_store(0U, 0U, 4U, &sepc) == 0U && sepc == 0x2000U);
	CHECK(file_store(0U, 256U, 4U, &sepc) == 0U && sepc == 0x2000U);
	CHECK(file_store(0U, 0xffffffffU, 4U, &sepc) == 0U);
	CHECK(file_store(0U, 0x07000000U, 4U, &sepc) == 0U);
	CHECK(file_store(4U, 7U, 4U, &sepc) == 0U && sepc == 0x2000U);
	CHECK(file_store(8U, 7U, 4U, &sepc) == 0U && sepc == 0x2000U);
	/* x0, a load, a narrower store, another kind. */
	memset(&frame, 0, sizeof(frame));
	CHECK(be_mvp_unit_file_identity(&access, &frame) == 0U);
	access.reg = 9U;
	frame.gpr[8] = 5U;
	access.store = 0U;
	CHECK(be_mvp_unit_file_identity(&access, &frame) == 0U);
	access.store = 1U;
	access.width = 2U;
	CHECK(be_mvp_unit_file_identity(&access, &frame) == 0U);
	access.width = 4U;
	access.kind = BE_MVP_UNIT_ACCESS_CONFIG;
	CHECK(be_mvp_unit_file_identity(&access, &frame) == 0U);
	access.kind = BE_MVP_UNIT_ACCESS_FILE;
	CHECK(be_mvp_unit_file_identity(&access, &frame) == 5U);
	CHECK(frame.sepc == 4U);
	CHECK(be_mvp_unit_file_identity((const struct be_mvp_unit_access *)0,
					&frame) == 0U);
	CHECK(be_mvp_unit_file_identity(&access, (struct be_r4_frame *)0) ==
	      0U);
}

/* The layout's values that the trees and the derivation read. */
static void test_layout(void)
{
	SCENARIO();
	CHECK(BE_MVP_UNIT_TABLES_HPA == BE_U64_C(0x118100000));
	CHECK(BE_MVP_G1_HART_MAILBOX_HPA + BE_MVP_UNIT_COPY_OFFSET ==
	      BE_U64_C(0x10205a000));
	CHECK(BE_MVP_G1_HART_MAILBOX_HPA + BE_MVP_UNIT_HOST_COPY_OFFSET ==
	      BE_U64_C(0x10205b000));
	CHECK(BE_MVP_G1_BLOCK_HPA + BE_MVP_BLOCK_STATE_OFFSET +
	      BE_MVP_UNIT_STATE_OFFSET == BE_U64_C(0x102067c00));
	CHECK(BE_MVP_UNIT_ARMED == 0x44454d5241U &&
	      BE_MVP_UNIT_FAILED == 0x44454c494146U &&
	      BE_MVP_UNIT_GO == 0x4f47U &&
	      BE_MVP_UNIT_ABANDON == 0x4e4f444e414241U);
	CHECK(memcmp("BEUNIT01", &(be_u64){ BE_MVP_UNIT_RECORD_MAGIC }, 8U) ==
	      0);
}

int main(void)
{
	test_layout();
	test_unit_root();
	test_unit_flips();
	test_unit_bytes();
	test_unit_walker();
	test_unit_unpointed();
	test_unit_builder();
	test_unit_edges();
	test_decode_forms();
	test_decode_refusals();
	test_decode_file();
	test_config_loads();
	test_config_stores();
	test_config_refusals();
	test_file_identity();
	printf("BE_MVP_UNIT_CHECK: PASS\n");
	printf("BE_MVP_UNIT_CHECK: scenarios=%lu\n", scenarios);
	printf("BE_MVP_UNIT_CHECK: assertions=%lu\n", assertions);
	return 0;
}
