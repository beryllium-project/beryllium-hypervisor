// SPDX-License-Identifier: GPL-3.0-only
/*
 * Copyright (C) 2026 James Morris <jmorris@namei.org>
 *
 * Purpose: host coverage for the mapping and invalidation protocol's header
 *          (src/mvp-remap.h; planning/mvp-m16-design.md, 4.2 to 4.5):
 *          be_mvp_remap_slot() for every kind of index on states pages with
 *          every set of declared slots and every kind of count, each page at
 *          the head of a larger object whose every byte past the page is
 *          nonzero, and on no page; a states page's and the request's, the
 *          record's, and the private words' bytes, against an image built
 *          from the header's literals alone, which the generators read;
 *          the design's numbers and the words' places, each by its value;
 *          and, at compile time, the request's and the record's lines
 *          against the places of a hostile-monitor image's fill and record
 *          (mvp-breach.h), which the header cannot include.
 * Trust:   host evidence only. No CSR, fence, guest entry, QEMU, or hardware
 *          behaviour is exercised.
 * Scope:   remap's monitors (built with BE_MVP_REMAP).
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "mvp-breach.h"
#include "mvp-remap.h"

static unsigned long assertions;
static unsigned long scenarios;

#define CHECK(condition) \
	do { \
		++assertions; \
		if (!(condition)) { \
			printf("BE_MVP_REMAP_CHECK: assertion failed: %s:%d: %s\n", \
			       __FILE__, __LINE__, #condition); \
			exit(1); \
		} \
	} while (0)

#define SCENARIO() \
	do { \
		++scenarios; \
	} while (0)

/*
 * A hostile-monitor image keeps its fill block and words in the hooked
 * VS domain's control mailbox, and its record in the hooked hart's mailbox
 * (in the control role's image, its fill in VS domain 0's hart mailbox):
 * the request's and the record's lines lie before each.
 */
_Static_assert(BE_MVP_REMAP_REQUEST_OFFSET + BE_MVP_REMAP_LINE_BYTES <=
	       BE_MVP_BREACH_FILL_BLOCK &&
	       BE_MVP_BREACH_FILL_BLOCK < BE_MVP_BREACH_FILL_WORDS &&
	       BE_MVP_REMAP_RECORD_OFFSET + BE_MVP_REMAP_LINE_BYTES <=
	       BE_MVP_BREACH_RECORD_OFFSET &&
	       BE_MVP_BREACH_RECORD_OFFSET < BE_MVP_BREACH_MAILBOX_FILL,
	       "the request and the record before a hostile-monitor image's "
	       "places");

/* Indices of every kind: each slot's, past the slots, and far past. */
static const be_u64 indices[] = {
	BE_U64_C(0), BE_U64_C(1), BE_U64_C(2), BE_U64_C(3), BE_U64_C(4),
	BE_U64_C(5), BE_U64_C(7), BE_U64_C(8), BE_U64_C(0x10),
	BE_U64_C(0xff), BE_U64_C(0x100), BE_U64_C(0xffffffff),
	BE_U64_C(0x100000000), BE_U64_C(0x8000000000000000),
	BE_U64_C(0xfffffffffffffffe), BE_U64_C(0xffffffffffffffff),
};

#define INDICES		(sizeof(indices) / sizeof(indices[0]))

/*
 * Counts of every kind: none, one, the limit, past it, and the largest. The
 * reader takes no count: the caller checks it (4.5, step 2).
 */
static const be_u64 counts[] = {
	BE_U64_C(0), BE_U64_C(1), BE_MVP_REMAP_STATES_MAX,
	BE_MVP_REMAP_STATES_MAX + 1U, BE_U64_C(0xffffffffffffffff),
};

#define COUNTS		(sizeof(counts) / sizeof(counts[0]))

/*
 * The indices past the slots whose slot-sized places lie inside the area:
 * at each, a reader that passed the index would read a nonzero hgatp value.
 */
static const be_u64 past[] = {
	BE_U64_C(4), BE_U64_C(5), BE_U64_C(7), BE_U64_C(8), BE_U64_C(0x10),
};

#define PASTS		(sizeof(past) / sizeof(past[0]))
#define PAST_BYTE	0xa5

/*
 * The page that the tests read, at the head of two 4 KiB pages of the
 * test's own. Every byte after its struct is PAST_BYTE, so that what a
 * reader reads past the four slots is the test's, not the compiler's.
 */
static union {
	struct be_mvp_remap_states states;
	be_u8 bytes[2U * BE_MVP_REMAP_STATES_PAGE_BYTES];
} area;

_Static_assert(BE_MVP_REMAP_SLOT_OFFSET + 0x11U * BE_MVP_REMAP_SLOT_BYTES <=
	       sizeof(area.bytes),
	       "the slot-sized place that an index of 0x10 names, in the area");

static void put_le64(be_u8 *destination, be_u64 value)
{
	unsigned int byte;

	for (byte = 0U; byte < 8U; ++byte)
		destination[byte] = (be_u8)(value >> (8U * byte));
}

/* A nonzero hgatp value of the test's own for slot I, each slot's distinct. */
static be_u64 slot_hgatp(be_u64 index)
{
	return BE_U64_C(0x8000100000102020) + (index << 4);
}

/* A walked leaf's words of the test's own, nonzero and each distinct. */
static be_u64 leaf_word(be_u64 slot, be_u64 leaf, be_u64 word)
{
	return BE_U64_C(0x1000000) + (slot << 16) + (leaf << 8) + word + 1U;
}

/*
 * The page with the slots in MASK declared and COUNT as its count; every
 * other slot with a zero hgatp value and nonzero leaves, so that only its
 * hgatp value refuses it; and past the page, the area's bytes, whose
 * slot-sized places past the slots each hold a nonzero hgatp value.
 */
static void fill(unsigned int mask, be_u64 count)
{
	be_u64 slot;
	be_u64 leaf;
	be_u64 place;

	memset(area.bytes, PAST_BYTE, sizeof(area.bytes));
	memset(&area.states, 0, sizeof(area.states));
	area.states.count = count;
	for (slot = 0U; slot < BE_MVP_REMAP_STATES_MAX; ++slot) {
		area.states.slot[slot].hgatp = (mask >> slot) & 1U ?
			slot_hgatp(slot) : 0U;
		for (leaf = 0U; leaf < BE_MVP_PAGES_MAX; ++leaf)
			area.states.slot[slot].leaves.page[leaf].pte =
				leaf_word(slot, leaf, 3U);
	}
	for (place = 0U; place < PASTS; ++place) {
		be_u64 hgatp;

		memcpy(&hgatp, area.bytes + BE_MVP_REMAP_SLOT_OFFSET +
		       past[place] * BE_MVP_REMAP_SLOT_BYTES +
		       BE_MVP_REMAP_SLOT_HGATP, sizeof(hgatp));
		CHECK(hgatp != 0U);
	}
}

/* No page: every index is refused. */
static void test_slot_no_page(void)
{
	be_u64 index;

	SCENARIO();
	for (index = 0U; index < INDICES; ++index)
		CHECK(be_mvp_remap_slot((const struct be_mvp_remap_states *)0,
					indices[index]) ==
		      (const struct be_mvp_remap_slot *)0);
}

/*
 * The reader on the area's page, as fill() left it with the slots in MASK
 * declared: an index's slot exactly when the index is below the limit and
 * its slot declared, with that slot's own hgatp value; else none.
 */
static void check_indices(unsigned int mask)
{
	be_u64 index;

	for (index = 0U; index < INDICES; ++index) {
		be_u64 value = indices[index];
		const struct be_mvp_remap_slot *slot =
			be_mvp_remap_slot(&area.states, value);
		int declared = value < BE_MVP_REMAP_STATES_MAX &&
			((mask >> value) & 1U) != 0U;

		CHECK(slot == (declared ? &area.states.slot[value] :
			       (const struct be_mvp_remap_slot *)0));
		if (declared)
			CHECK(slot->hgatp == slot_hgatp(value));
	}
}

/* Each set of declared slots, with each kind of count: the same results. */
static void test_slot_sets(void)
{
	unsigned int mask;
	be_u64 count;

	for (mask = 0U; mask < (1U << BE_MVP_REMAP_STATES_MAX); ++mask)
		for (count = 0U; count < COUNTS; ++count) {
			SCENARIO();
			fill(mask, counts[count]);
			check_indices(mask);
		}
}

/* A states page's bytes: the header's literals alone place every word. */
static void test_states_bytes(void)
{
	static be_u8 expected[sizeof(struct be_mvp_remap_states)];
	struct be_mvp_remap_states *const page = &area.states;
	be_u64 slot;
	be_u64 leaf;
	be_u64 base;

	SCENARIO();
	memset(page, 0, sizeof(*page));
	memset(expected, 0, sizeof(expected));
	page->count = BE_U64_C(3);
	put_le64(expected + BE_MVP_REMAP_COUNT_OFFSET, BE_U64_C(3));
	for (slot = 0U; slot < BE_MVP_REMAP_STATES_MAX; ++slot) {
		base = BE_MVP_REMAP_SLOT_OFFSET +
			slot * BE_MVP_REMAP_SLOT_BYTES;
		page->slot[slot].hgatp = slot_hgatp(slot);
		put_le64(expected + base + BE_MVP_REMAP_SLOT_HGATP,
			 slot_hgatp(slot));
		for (leaf = 0U; leaf < BE_MVP_PAGES_MAX; ++leaf) {
			struct be_mvp_gstage_leaf *walked =
				&page->slot[slot].leaves.page[leaf];
			be_u8 *bytes = expected + base +
				BE_MVP_REMAP_SLOT_LEAVES +
				leaf * BE_MVP_REMAP_LEAF_BYTES;

			walked->gpa = leaf_word(slot, leaf, 0U);
			walked->hpa = leaf_word(slot, leaf, 1U);
			walked->bytes = leaf_word(slot, leaf, 2U);
			walked->pte = leaf_word(slot, leaf, 3U);
			walked->l0_pa = leaf_word(slot, leaf, 4U);
			put_le64(bytes, leaf_word(slot, leaf, 0U));
			put_le64(bytes + 8U, leaf_word(slot, leaf, 1U));
			put_le64(bytes + 16U, leaf_word(slot, leaf, 2U));
			put_le64(bytes + 24U, leaf_word(slot, leaf, 3U));
			put_le64(bytes + 32U, leaf_word(slot, leaf, 4U));
		}
	}
	CHECK(sizeof(*page) == BE_MVP_REMAP_SLOT_OFFSET +
	      BE_MVP_REMAP_STATES_MAX * BE_MVP_REMAP_SLOT_BYTES);
	CHECK(memcmp(page, expected, sizeof(*page)) == 0);
}

/*
 * The request's, the record's, and the private words' bytes, each word set
 * by its name, so that the bytes show each name's place.
 */
static void test_words_bytes(void)
{
	struct be_mvp_remap_request request = {
		.state = 2U,
		.number = 7U,
	};
	struct be_mvp_remap_record record = {
		.state = 1U,
		.hgatp = slot_hgatp(1U),
		.position = BE_U64_C(0x1f8),
		.number = 7U,
	};
	struct be_mvp_remap_private own = {
		.state = 1U,
		.served = 7U,
	};
	be_u8 expected[BE_MVP_REMAP_LINE_BYTES];

	SCENARIO();
	memset(expected, 0, sizeof(expected));
	put_le64(expected + BE_MVP_REMAP_REQUEST_STATE, 2U);
	put_le64(expected + BE_MVP_REMAP_REQUEST_NUMBER, 7U);
	CHECK(memcmp(&request, expected, sizeof(request)) == 0);
	memset(expected, 0, sizeof(expected));
	put_le64(expected + BE_MVP_REMAP_RECORD_STATE, 1U);
	put_le64(expected + BE_MVP_REMAP_RECORD_HGATP, slot_hgatp(1U));
	put_le64(expected + BE_MVP_REMAP_RECORD_POSITION, BE_U64_C(0x1f8));
	put_le64(expected + BE_MVP_REMAP_RECORD_NUMBER, 7U);
	CHECK(memcmp(&record, expected, sizeof(record)) == 0);
	memset(expected, 0, sizeof(expected));
	put_le64(expected + BE_MVP_REMAP_PRIVATE_STATE, 1U);
	put_le64(expected + BE_MVP_REMAP_PRIVATE_SERVED, 7U);
	CHECK(memcmp(&own, expected, sizeof(own)) == 0);
}

/*
 * The numbers that the design fixes (planning/mvp-m16-design.md: at most
 * four states and eight changes, 4.2; the bound of 32, 4.5; an extent of
 * 64 KiB for one further root and of 128 KiB for two or three, 4.1, so
 * four roots in all), and the places of the request, the record, and the
 * private words, which the generators, the oracle, and the judge read:
 * each by its value, since the tests above compare bytes with the
 * header's own literals.
 */
static void test_design_numbers(void)
{
	SCENARIO();
	CHECK(BE_MVP_REMAP_STATES_MAX == BE_U64_C(4));
	CHECK(BE_MVP_REMAP_CHANGES_MAX == BE_U64_C(8));
	CHECK(BE_MVP_REMAP_ROOTS_MAX == BE_U64_C(4));
	CHECK(BE_MVP_REMAP_BOUND == BE_U64_C(32));
	CHECK(BE_MVP_REMAP_EXTENT_SMALL == BE_U64_C(0x10000));
	CHECK(BE_MVP_REMAP_EXTENT_LARGE == BE_U64_C(0x20000));
	CHECK(BE_MVP_REMAP_LINE_BYTES == BE_U64_C(0x40));
	CHECK(BE_MVP_REMAP_REQUEST_OFFSET == BE_U64_C(0x20c0));
	CHECK(BE_MVP_REMAP_RECORD_OFFSET == BE_U64_C(0x80c0));
	CHECK(BE_MVP_REMAP_PRIVATE_OFFSET == BE_U64_C(0xc00));
}

int main(void)
{
	test_slot_no_page();
	test_slot_sets();
	test_states_bytes();
	test_words_bytes();
	test_design_numbers();
	printf("BE_MVP_REMAP_CHECK: PASS\n");
	printf("BE_MVP_REMAP_CHECK: scenarios=%lu\n", scenarios);
	printf("BE_MVP_REMAP_CHECK: assertions=%lu\n", assertions);
	return 0;
}
