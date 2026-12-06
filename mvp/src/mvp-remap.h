/* SPDX-License-Identifier: GPL-3.0-only */
/*
 * Copyright (C) 2026 James Morris <jmorris@namei.org>
 *
 * Purpose: the mapping and invalidation protocol's own header
 *          (planning/mvp-m16-design.md, 4.2 to 4.5): its limits and the
 *          bound of a step; the layout of a changed VS domain's extent, its
 *          states page and then one G-stage pool for each further root; the
 *          places and forms of the request, the record, and a changed
 *          hart's two private words; the forms of the generated tables'
 *          elements; and the one function through which a VS-domain hart
 *          reads its states page. mvp-layout.h stays as it is.
 * Trust:   constants, forms, and one pure function. Each constant is a
 *          literal inside BE_MVP_C() so that the generators read it by
 *          name; C static assertions tie each place to mvp-layout.h's and
 *          each form to its constants.
 * Scope:   remap's monitors (BE_MVP_REMAP), their host test
 *          (tests/remap-test.c), and the scenario generator
 *          (tools/gen-scenario.py), which reads the limits and the bound
 *          from this file. Usable from C alone.
 */

#ifndef BE_MVP_REMAP_H
#define BE_MVP_REMAP_H

#if !defined(BE_MVP_REMAP)
#error "mvp-remap.h is remap's alone: its objects are built with BE_MVP_REMAP"
#endif

#include <be/types.h>

#include "mvp-gstage.h"
#include "mvp-layout.h"

/*
 * A test image's switches (M16-3d, 5.3): each BE_MVP_REMAP_TEST_<NAME> is a
 * seeded defect, compiled into a test image of remap's alone, and each has
 * one bit of the image's mask, which the image carries as be_mvp_remap_test
 * (mvp-runtime.c). The bits are this block's, and nowhere else: the test
 * rows' reader (tests/check-remap.py) takes the switches' names and their
 * bits here, and so does the image checker (tests/check-image.py). A test
 * image has its mask and no other image has one, and the mask is exactly
 * the switches that the image was built with (a row gives the same flags to
 * every unit of its image): so a switch in an image that is not a test
 * image, or a mask that is not its image's switches, does not build.
 * BE_MVP_REMAP_TEST_FORM is mvp-executor.h's, from the three forms' bits.
 */
#if defined(BE_MVP_REMAP_TEST) != defined(BE_MVP_REMAP_TEST_MASK)
#error "a remap test image has its mask, and no other image has one"
#elif (defined(BE_MVP_REMAP_TEST) ? BE_MVP_REMAP_TEST_MASK : 0) != ( \
	(defined(BE_MVP_REMAP_TEST_NO_SERVE) << 0) | \
	(defined(BE_MVP_REMAP_TEST_NO_REQUEST_CHECK) << 1) | \
	(defined(BE_MVP_REMAP_TEST_NO_SLOT_CHECK) << 2) | \
	(defined(BE_MVP_REMAP_TEST_NO_INSTALL_CHECK) << 3) | \
	(defined(BE_MVP_REMAP_TEST_NO_RESUME_CHECK) << 4) | \
	(defined(BE_MVP_REMAP_TEST_RECORD_EARLIER) << 5) | \
	(defined(BE_MVP_REMAP_TEST_POSITION_BELOW) << 6) | \
	(defined(BE_MVP_REMAP_TEST_POSITION_BEYOND) << 7) | \
	(defined(BE_MVP_REMAP_TEST_POSITION_UNALIGNED) << 8) | \
	(defined(BE_MVP_REMAP_TEST_RECORD_NO_INSTALL) << 9) | \
	(defined(BE_MVP_REMAP_TEST_OFF) << 10) | \
	(defined(BE_MVP_REMAP_TEST_INSTALL_NOFENCE) << 11) | \
	(defined(BE_MVP_REMAP_TEST_INSTALL_FENCE_ADDR) << 12) | \
	(defined(BE_MVP_REMAP_TEST_INSTALL_NOREADBACK) << 13) | \
	(defined(BE_MVP_REMAP_TEST_STALE_LEAVES) << 14) | \
	(defined(BE_MVP_REMAP_TEST_GIVE_FIRST) << 15) | \
	(defined(BE_MVP_REMAP_TEST_HGATP_REFUSED) << 16) | \
	(defined(BE_MVP_REMAP_TEST_NO_STATE_CHECK) << 17) | \
	(defined(BE_MVP_REMAP_TEST_BAD_INDEX_COUNT) << 18) | \
	(defined(BE_MVP_REMAP_TEST_BAD_INDEX_FOUR) << 19) | \
	(defined(BE_MVP_REMAP_TEST_BAD_INDEX_ONES) << 20) | \
	(defined(BE_MVP_REMAP_TEST_STALE_NUMBER) << 21) | \
	(defined(BE_MVP_REMAP_TEST_NO_TAKE_NUMBER_CHECK) << 22) | \
	(defined(BE_MVP_REMAP_TEST_NO_TAKE_HGATP_CHECK) << 23) | \
	(defined(BE_MVP_REMAP_TEST_NO_POSITION_CHECK) << 24) | \
	(defined(BE_MVP_REMAP_TEST_STALE_RIGHTS) << 25) | \
	(defined(BE_MVP_REMAP_TEST_NO_BOUND) << 26))
#error "a remap image's switches are its mask's bits"
#endif

/*
 * Three groups of switches exclude each other: each switch of a group is
 * another defect of one place, whose code takes one of them (#if, #elif):
 * the install's forms (mvp-trap.S's be_mvp_arch_remap_install_form), a
 * record's position (mvp-hartmain.c), and a request's undeclared state
 * (mvp-runtime.c's remap_ask()). An image with two of one group does not
 * build.
 */
#if defined(BE_MVP_REMAP_TEST_INSTALL_NOFENCE) + \
	defined(BE_MVP_REMAP_TEST_INSTALL_FENCE_ADDR) + \
	defined(BE_MVP_REMAP_TEST_INSTALL_NOREADBACK) > 1 || \
	defined(BE_MVP_REMAP_TEST_POSITION_BELOW) + \
	defined(BE_MVP_REMAP_TEST_POSITION_BEYOND) + \
	defined(BE_MVP_REMAP_TEST_POSITION_UNALIGNED) > 1 || \
	defined(BE_MVP_REMAP_TEST_BAD_INDEX_COUNT) + \
	defined(BE_MVP_REMAP_TEST_BAD_INDEX_FOUR) + \
	defined(BE_MVP_REMAP_TEST_BAD_INDEX_ONES) > 1
#error "two switches of one group, which exclude each other"
#endif

/*
 * The limits (4.3): at most four declared states, the first of them the
 * state at boot; at most eight changes; at most four G-stage roots for one
 * VS domain, the root in its pool and up to three in its extent. The bound
 * (4.5): a step's record is taken within BE_MVP_REMAP_BOUND of the control
 * hart's ticks after its request, a tick being one pass of the control
 * hart's loop, or the run fails; so a change of n steps ends, or fails,
 * within n times the bound.
 */
#define BE_MVP_REMAP_STATES_MAX		BE_MVP_C(4)
#define BE_MVP_REMAP_CHANGES_MAX	BE_MVP_C(8)
#define BE_MVP_REMAP_ROOTS_MAX		BE_MVP_C(4)
#define BE_MVP_REMAP_BOUND		BE_MVP_C(32)

/*
 * A changed VS domain's extent (4.2): naturally aligned, of exactly 64 KiB
 * for two roots and 128 KiB for three or four. Its first page is the
 * states page; further root k (1 to 3) has a whole G-stage pool of its own
 * at the extent's base plus k times the pool's size. Hart 0 clears the
 * extent whole before the barrier, then writes the roots and the states
 * page, and nothing writes it after the barrier.
 */
#define BE_MVP_REMAP_POOL_BYTES		BE_MVP_C(0x8000)
#define BE_MVP_REMAP_EXTENT_SMALL	BE_MVP_C(0x10000)
#define BE_MVP_REMAP_EXTENT_LARGE	BE_MVP_C(0x20000)

/*
 * The states page (4.4): the number of declared states; then, from
 * BE_MVP_REMAP_SLOT_OFFSET, one slot for each state that a scenario may
 * declare, each the hgatp value of the VS domain's root for that state
 * followed by that root's walked leaves for the declared pages (struct
 * be_mvp_gstage_leaves, mvp-gstage.h). A slot past the number of states,
 * and every other byte of the page, is zero.
 */
#define BE_MVP_REMAP_STATES_PAGE_BYTES	BE_MVP_C(0x1000)
#define BE_MVP_REMAP_COUNT_OFFSET	BE_MVP_C(0x0)
#define BE_MVP_REMAP_SLOT_OFFSET	BE_MVP_C(0x80)
#define BE_MVP_REMAP_SLOT_BYTES		BE_MVP_C(0x80)
#define BE_MVP_REMAP_SLOT_HGATP		BE_MVP_C(0x0)
#define BE_MVP_REMAP_SLOT_LEAVES	BE_MVP_C(0x8)
#define BE_MVP_REMAP_LEAF_BYTES		BE_MVP_C(0x28)

/*
 * The request and the record (4.4, 4.5), each on a 64-byte line of its own.
 * The request, which hart 0 alone writes, in the changed VS domain's control
 * mailbox past the lines that its rings use: the state's index, then the
 * change number. The record, which the changed hart alone writes, in its
 * hart mailbox past its rings' lines and before a hostile-monitor image's
 * record (mvp-breach.h): the state's index, the hgatp value that the install
 * read back, the hart's position in its outbound ring, then the change
 * number. The change number is hart 0's one counter of requests: never 0,
 * rising by one with each request; a record carries the number of the
 * request that it answers.
 */
#define BE_MVP_REMAP_LINE_BYTES		BE_MVP_C(0x40)
#define BE_MVP_REMAP_REQUEST_OFFSET	BE_MVP_C(0x20c0)
#define BE_MVP_REMAP_REQUEST_STATE	BE_MVP_C(0x0)
#define BE_MVP_REMAP_REQUEST_NUMBER	BE_MVP_C(0x8)
#define BE_MVP_REMAP_RECORD_OFFSET	BE_MVP_C(0x80c0)
#define BE_MVP_REMAP_RECORD_STATE	BE_MVP_C(0x0)
#define BE_MVP_REMAP_RECORD_HGATP	BE_MVP_C(0x8)
#define BE_MVP_REMAP_RECORD_POSITION	BE_MVP_C(0x10)
#define BE_MVP_REMAP_RECORD_NUMBER	BE_MVP_C(0x18)

/*
 * A changed hart's private words (4.4), in its block's state page after the
 * hart's own page, which only that hart writes after the barrier: the index
 * of the state that it last installed, and the last change number that it
 * served. The hart sets both to 0 at its entry.
 */
#define BE_MVP_REMAP_PRIVATE_OFFSET	BE_MVP_C(0xc00)
#define BE_MVP_REMAP_PRIVATE_STATE	BE_MVP_C(0x0)
#define BE_MVP_REMAP_PRIVATE_SERVED	BE_MVP_C(0x8)

/*
 * A refused request's FAIL detail (4.8): the index asked for, the change
 * number, the last number served, and the states page's count.
 */
#define BE_MVP_REMAP_DETAIL_WORDS	BE_MVP_C(4)

/**
 * struct be_mvp_remap_request - the request, as hart 0 writes it
 * @state: the index of the state asked for
 * @number: the change number, written after @state
 */
struct be_mvp_remap_request {
	be_u64 state;
	be_u64 number;
};

/**
 * struct be_mvp_remap_record - the record, as the changed hart writes it
 * @state: the index of the state installed
 * @hgatp: the value that the install read back
 * @position: the hart's published position in its outbound ring
 * @number: the change number of the request answered, written last
 */
struct be_mvp_remap_record {
	be_u64 state;
	be_u64 hgatp;
	be_u64 position;
	be_u64 number;
};

/**
 * struct be_mvp_remap_private - a changed hart's two private words
 * @state: the index of the state that the hart last installed
 * @served: the last change number that the hart served
 */
struct be_mvp_remap_private {
	be_u64 state;
	be_u64 served;
};

/**
 * struct be_mvp_remap_slot - one state's slot of a states page
 * @hgatp: the hgatp value of the VS domain's root for the state; 0 for a
 *         slot past the number of states
 * @leaves: that root's walked leaves for the declared pages
 */
struct be_mvp_remap_slot {
	be_u64 hgatp;
	struct be_mvp_gstage_leaves leaves;
};

/**
 * struct be_mvp_remap_states - a VS domain's states page
 * @count: the number of declared states
 * @zero: zero
 * @slot: by state index, each state's slot
 */
struct be_mvp_remap_states {
	be_u64 count;
	be_u64 zero[15];
	struct be_mvp_remap_slot slot[BE_MVP_REMAP_STATES_MAX];
};

/**
 * struct be_mvp_remap_change - one element of the generated changes
 * @from: the index of the state that the change leaves
 * @to: the index of the state that it reaches
 * @tick: the control hart's tick at which it starts
 */
struct be_mvp_remap_change {
	be_u64 from;
	be_u64 to;
	be_u64 tick;
};

/**
 * struct be_mvp_remap_extent - one element of the generated extents
 * @hpa: the extent's host-physical base; 0 for a VS domain with one root
 * @bytes: its size; 0 for a VS domain with one root
 */
struct be_mvp_remap_extent {
	be_u64 hpa;
	be_u64 bytes;
};

_Static_assert(BE_MVP_REMAP_STATES_MAX >= 2 &&
	       BE_MVP_REMAP_CHANGES_MAX >= 1 && BE_MVP_REMAP_ROOTS_MAX >= 2 &&
	       BE_MVP_REMAP_ROOTS_MAX <= BE_MVP_REMAP_STATES_MAX &&
	       BE_MVP_REMAP_BOUND >= 1,
	       "the limits: two states at least, each root a state's");
_Static_assert(BE_MVP_REMAP_POOL_BYTES == BE_MVP_GUEST_POOL_BYTES &&
	       BE_MVP_REMAP_POOL_BYTES == BE_MVP_GSTAGE_POOL_BYTES &&
	       BE_MVP_REMAP_EXTENT_SMALL == 2U * BE_MVP_REMAP_POOL_BYTES &&
	       BE_MVP_REMAP_EXTENT_LARGE ==
	       BE_MVP_REMAP_ROOTS_MAX * BE_MVP_REMAP_POOL_BYTES &&
	       BE_MVP_REMAP_STATES_PAGE_BYTES == BE_MVP_GSTAGE_PAGE_BYTES &&
	       BE_MVP_REMAP_STATES_PAGE_BYTES <= BE_MVP_REMAP_POOL_BYTES,
	       "an extent: the states page, then a whole pool for each further "
	       "root");
_Static_assert(__builtin_offsetof(struct be_mvp_remap_states, count) ==
	       BE_MVP_REMAP_COUNT_OFFSET &&
	       __builtin_offsetof(struct be_mvp_remap_states, slot) ==
	       BE_MVP_REMAP_SLOT_OFFSET &&
	       sizeof(struct be_mvp_remap_slot) == BE_MVP_REMAP_SLOT_BYTES &&
	       __builtin_offsetof(struct be_mvp_remap_slot, hgatp) ==
	       BE_MVP_REMAP_SLOT_HGATP &&
	       __builtin_offsetof(struct be_mvp_remap_slot, leaves) ==
	       BE_MVP_REMAP_SLOT_LEAVES &&
	       sizeof(struct be_mvp_gstage_leaf) == BE_MVP_REMAP_LEAF_BYTES &&
	       sizeof(struct be_mvp_gstage_leaves) ==
	       BE_MVP_PAGES_MAX * BE_MVP_REMAP_LEAF_BYTES &&
	       sizeof(struct be_mvp_remap_states) == BE_MVP_REMAP_SLOT_OFFSET +
	       BE_MVP_REMAP_STATES_MAX * BE_MVP_REMAP_SLOT_BYTES &&
	       sizeof(struct be_mvp_remap_states) <=
	       BE_MVP_REMAP_STATES_PAGE_BYTES,
	       "the states page: the count, then a slot of hgatp and leaves "
	       "for each state");
_Static_assert(__builtin_offsetof(struct be_mvp_remap_request, state) ==
	       BE_MVP_REMAP_REQUEST_STATE &&
	       __builtin_offsetof(struct be_mvp_remap_request, number) ==
	       BE_MVP_REMAP_REQUEST_NUMBER &&
	       __builtin_offsetof(struct be_mvp_remap_record, state) ==
	       BE_MVP_REMAP_RECORD_STATE &&
	       __builtin_offsetof(struct be_mvp_remap_record, hgatp) ==
	       BE_MVP_REMAP_RECORD_HGATP &&
	       __builtin_offsetof(struct be_mvp_remap_record, position) ==
	       BE_MVP_REMAP_RECORD_POSITION &&
	       __builtin_offsetof(struct be_mvp_remap_record, number) ==
	       BE_MVP_REMAP_RECORD_NUMBER &&
	       __builtin_offsetof(struct be_mvp_remap_private, state) ==
	       BE_MVP_REMAP_PRIVATE_STATE &&
	       __builtin_offsetof(struct be_mvp_remap_private, served) ==
	       BE_MVP_REMAP_PRIVATE_SERVED &&
	       sizeof(struct be_mvp_remap_request) <= BE_MVP_REMAP_LINE_BYTES &&
	       sizeof(struct be_mvp_remap_record) <= BE_MVP_REMAP_LINE_BYTES &&
	       sizeof(struct be_mvp_remap_private) <= BE_MVP_REMAP_LINE_BYTES,
	       "the request's, the record's, and the private words' forms");
_Static_assert(BE_MVP_REMAP_REQUEST_OFFSET % BE_MVP_REMAP_LINE_BYTES == 0 &&
	       BE_MVP_REMAP_REQUEST_OFFSET >=
	       BE_MVP_CONTROL_INBOUND_HEAD_OFFSET + BE_MVP_REMAP_LINE_BYTES &&
	       BE_MVP_REMAP_REQUEST_OFFSET >=
	       BE_MVP_CONTROL_INPUT_HEAD_OFFSET + BE_MVP_REMAP_LINE_BYTES &&
	       BE_MVP_REMAP_REQUEST_OFFSET >=
	       BE_MVP_CONTROL_OUTBOUND_TAIL_OFFSET + BE_MVP_REMAP_LINE_BYTES &&
	       BE_MVP_REMAP_REQUEST_OFFSET + BE_MVP_REMAP_LINE_BYTES <=
	       BE_MVP_CONTROL_MAILBOX_BYTES,
	       "the request on a line of its own in the control mailbox, past "
	       "the rings' lines");
_Static_assert(BE_MVP_REMAP_RECORD_OFFSET % BE_MVP_REMAP_LINE_BYTES == 0 &&
	       BE_MVP_REMAP_RECORD_OFFSET >=
	       BE_MVP_HART_OUTBOUND_HEAD_OFFSET + BE_MVP_REMAP_LINE_BYTES &&
	       BE_MVP_REMAP_RECORD_OFFSET >=
	       BE_MVP_HART_INBOUND_TAIL_OFFSET + BE_MVP_REMAP_LINE_BYTES &&
	       BE_MVP_REMAP_RECORD_OFFSET >=
	       BE_MVP_HART_INPUT_TAIL_OFFSET + BE_MVP_REMAP_LINE_BYTES &&
	       BE_MVP_REMAP_RECORD_OFFSET + BE_MVP_REMAP_LINE_BYTES <=
	       BE_MVP_HART_MAILBOX_BYTES,
	       "the record on a line of its own in the hart mailbox, past the "
	       "rings' lines");
_Static_assert(BE_MVP_REMAP_PRIVATE_OFFSET % BE_MVP_REMAP_LINE_BYTES == 0 &&
	       BE_MVP_REMAP_PRIVATE_OFFSET + BE_MVP_REMAP_LINE_BYTES <=
	       BE_MVP_BLOCK_STATE_BYTES,
	       "the private words on a line of their own in the hart's state "
	       "page");

/**
 * be_mvp_remap_slot - read a states page's slot (4.4)
 * @states: a VS domain's states page, or none
 * @index: a state's index
 *
 * The one function through which a VS-domain hart reads its states page. It
 * refuses an index that is not below %BE_MVP_REMAP_STATES_MAX and a slot
 * whose hgatp value is zero, as every slot past the number of states is; so
 * whatever index reaches the install, the value installed is a declared
 * state's root for the VS domain. The states page's count is the caller's
 * to check (4.5, step 2).
 *
 * Return: @index's slot; or none, for a refused index or slot, or no page.
 */
static inline const struct be_mvp_remap_slot *
be_mvp_remap_slot(const struct be_mvp_remap_states *states, be_u64 index)
{
	if (states == (const struct be_mvp_remap_states *)0 ||
	    index >= BE_MVP_REMAP_STATES_MAX ||
	    states->slot[index].hgatp == 0U)
		return (const struct be_mvp_remap_slot *)0;
	return &states->slot[index];
}

struct be_mvp_hart_page;

/**
 * be_mvp_remap_serve - a changed hart's step, at its tick (4.5)
 * @page: the hart's own page
 *
 * Defined in mvp-hartmain.c, and called from the hart's tick after its
 * inbound ring is served. Not inlined, so that it is a function of its own
 * under both compilers and holds the install's second call site, which the
 * image checker names (4.6).
 */
void be_mvp_remap_serve(struct be_mvp_hart_page *page)
	__attribute__((noinline));

#endif
