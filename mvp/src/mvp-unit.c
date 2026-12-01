// SPDX-License-Identifier: GPL-3.0-only
/*
 * Copyright (C) 2026 James Morris <jmorris@namei.org>
 *
 * Purpose: io-service's handoff in the monitor's boot code
 *          (planning/mvp-m15-design.md, 4.4 and 4.8): hart 0's part, run
 *          before any VS-domain hart starts. The model's ddtp read Off
 *          before the launch measurement; after it, the tables' extent
 *          zeroed and the handoff's record begun, then the state of I32
 *          installed with the function's context invalid, each step
 *          recorded with its time, its result, and its read-back: the
 *          function's identity, BAR0's size, its reset, BAR0 placed, the
 *          unit's configuration copy and 00:00.0's read-only copy, MSI-X on
 *          with every vector masked and the function decoding, the model's
 *          capabilities, its tables, its queues, ddtp, the directory and
 *          the second stage invalidated, and the S-level APLIC's sources.
 *          Then the owner's part, run on the owner's hart from io-service's
 *          entry, before its confinement: its unit state cleared, the record
 *          as hart 0 left it checked, its hart's guest interrupt file
 *          cleared, the function's wired source not pending, its context
 *          made valid and that source enabled, the directory invalidated for
 *          it, each leaf of the reach and the MSI page table's entry read
 *          back, the arming, the wait for hart 0's decision, and bus
 *          mastering on; or the undoing.
 * Trust:   boot code on hart 0, before the barrier. It writes the
 *          function's configuration page and BAR0, the model's registers,
 *          the tables' extent, the APLIC's source registers, and the two
 *          copies in the owner hart's mailbox; it reads each back and
 *          compares it with mvp-unit-state.h's derived value, and follows
 *          no pointer that it reads. Every wait is bounded. Its fences go
 *          through the executor. The registers' formats that it uses beyond
 *          the derived values (ddtp's mode field; the low half of a
 *          configuration dword is COMMAND; a command is two words; the
 *          APLIC's domaincfg is its first word) are the kinds' own, as the
 *          generator's are. The owner's part is boot code on the owner's
 *          hart, under the same rules, but for its one unbounded wait, the
 *          decision's, which hart 0's bound ends: it writes the model's
 *          registers and the tables' extent but hart 0's part of the
 *          record, the APLIC's enable and pending registers for the
 *          function's source, COMMAND, its own unit state, and, through
 *          the executor, hstatus.VGEIN and its hart's guest interrupt file
 *          (hstatus.VGEIN, bits 17:12, and the file's registers are the
 *          kinds' own too).
 * Scope:   io-service's monitors (BE_MVP_IO_SERVICE) alone.
 */
#include "mvp-unit.h"

#include "mvp-executor.h"
#include "mvp-unit-state.h"
#if defined(BE_MVP_IO_TEST)
#include "mvp-io-test.h"
#endif

/* The MSI page table's entry: the derived one, or MSI_H1's or MONFILE's
 * in its test image. */
#if defined(BE_MVP_IO_TEST_MSI_H1)
#define UNIT_MSI_PTE	BE_MVP_IO_T_MSI_H1_PTE
#elif defined(BE_MVP_IO_TEST_MONFILE)
#define UNIT_MSI_PTE	BE_MVP_IO_T_MONFILE_PTE
#else
#define UNIT_MSI_PTE	BE_MVP_I32_MSI_PTE
#endif

#if !defined(BE_MVP_IO_SERVICE)
#error "mvp-unit.c is io-service's alone"
#endif

/* The low half of a configuration dword at COMMAND's offset. */
#define COMMAND_MASK	BE_U64_C(0xffff)
/* A vendor of all ones: no function answers. */
#define NO_VENDOR	BE_U64_C(0xffff)
/* The MSI-X control's half of its capability's first dword. */
#define CONTROL_SHIFT	16U

/* D3X (M15-3f): MSI-X left off and INTx enabled, in hart 0's decode and the
 * owner's bus mastering. SEED_TABLE: its read-backs after two steps. */
#if defined(BE_MVP_IO_TEST_D3X)
#define UNIT_MSIX_ENABLE	0U
#define UNIT_MSIX_CONTROL	(BE_MVP_I32_MSIX_CONTROL & \
				 ~(BE_MVP_I32_MSIX_ENABLE >> CONTROL_SHIFT))
#define UNIT_COMMAND		(BE_MVP_I32_COMMAND & \
				 ~BE_MVP_IO_T_INTX_DISABLE)
#define UNIT_MASTER		(BE_MVP_I32_COMMAND_MASTER & \
				 ~BE_MVP_IO_T_INTX_DISABLE)
#else
#define UNIT_MSIX_ENABLE	BE_MVP_I32_MSIX_ENABLE
#define UNIT_MSIX_CONTROL	BE_MVP_I32_MSIX_CONTROL
#define UNIT_COMMAND		BE_MVP_I32_COMMAND
#define UNIT_MASTER		BE_MVP_I32_COMMAND_MASTER
#endif
#if defined(BE_MVP_IO_TEST_SEED_TABLE)
#define TEST_RESET()		(be_mvp_io_test_seed_reset(), 0)
#define TEST_DECODE()		(be_mvp_io_test_seed_decode(), 0)
#else
#define TEST_RESET()		0
#define TEST_DECODE()		0
#endif
/* A command of the model's queue: two doublewords. */
#define COMMAND_WORDS	2U
/* The APLIC's domaincfg, its first word. */
#define DOMAINCFG_OFFSET BE_U64_C(0)
/* ddtp's mode field: Off is 0. */
#define DDTP_MODE	BE_U64_C(0xf)
/* hstatus.VGEIN, bits 17:12: the guest interrupt file of the hart's VS
 * mode. */
#define VGEIN_SHIFT	12U
#define VGEIN_MASK	(BE_U64_C(0x3f) << VGEIN_SHIFT)
/* Every bit of a guest interrupt file's register, which the owner clears. */
#define ALL_BITS	(~BE_U64_C(0))
/* The model's command queue's entries. */
#define CQ_ENTRIES	(BE_MVP_UNIT_CQ_BYTES / (8U * COMMAND_WORDS))

static const struct be_mvp_unit_check be_mvp_unit_checks[] =
	BE_MVP_I32_CHECKS_INITIALIZER;
static const be_u64 be_mvp_unit_context[] = BE_MVP_I32_DC_INITIALIZER;
static const be_u64 be_mvp_unit_leaves[] = BE_MVP_I32_LEAVES_INITIALIZER;
static const be_u64 be_mvp_unit_inactive[] =
	BE_MVP_I32_INACTIVE_INITIALIZER;
/*
 * The owner's part's tables: the record's words that it reads first, each
 * with its value (the header, hart 0's count, and the arming and decision
 * words still none); hart 0's steps' ids; the guest interrupt file's
 * registers that it clears, in order (delivery, the threshold, then each
 * eip and each eie register, RV64's even ones, which hold the file's
 * identities); and each leaf's debug response.
 */
static const be_u64 be_mvp_unit_header[][2] = {
	{ BE_MVP_UNIT_MAGIC_WORD, BE_MVP_UNIT_RECORD_MAGIC },
	{ BE_MVP_UNIT_VERSION_WORD, BE_MVP_UNIT_RECORD_VERSION },
	{ BE_MVP_UNIT_HART0_COUNT_WORD, BE_MVP_I32_HART0_STEPS_COUNT },
	{ BE_MVP_UNIT_ARMING_WORD, BE_MVP_UNIT_NONE },
	{ BE_MVP_UNIT_DECISION_WORD, BE_MVP_UNIT_NONE },
};
static const be_u64 be_mvp_unit_hart0_steps[] =
	BE_MVP_I32_HART0_STEPS_INITIALIZER;
static const be_u64 be_mvp_unit_file_registers[] = {
	BE_MVP_I32_EIDELIVERY, BE_MVP_I32_EITHRESHOLD,
	BE_MVP_I32_EIP0, BE_MVP_I32_EIP0 + 2U, BE_MVP_I32_EIP0 + 4U,
	BE_MVP_I32_EIP0 + 6U,
	BE_MVP_I32_EIE0, BE_MVP_I32_EIE0 + 2U, BE_MVP_I32_EIE0 + 4U,
	BE_MVP_I32_EIE0 + 6U,
};
static const be_u64 be_mvp_unit_responses[] =
	BE_MVP_I32_RESPONSES_INITIALIZER;

#define HEADER_WORDS \
	(sizeof(be_mvp_unit_header) / sizeof(be_mvp_unit_header[0]))
#define FILE_REGISTERS \
	(sizeof(be_mvp_unit_file_registers) / \
	 sizeof(be_mvp_unit_file_registers[0]))

_Static_assert(sizeof(be_mvp_unit_checks) / sizeof(be_mvp_unit_checks[0]) ==
	       BE_MVP_I32_CHECKS_COUNT &&
	       sizeof(be_mvp_unit_context) / sizeof(be_mvp_unit_context[0]) ==
	       BE_MVP_I32_DC_COUNT &&
	       sizeof(be_mvp_unit_leaves) / sizeof(be_mvp_unit_leaves[0]) ==
	       BE_MVP_I32_LEAVES_COUNT &&
	       sizeof(be_mvp_unit_inactive) / sizeof(be_mvp_unit_inactive[0])
	       == BE_MVP_I32_INACTIVE_COUNT,
	       "the derived tables are whole");
_Static_assert(BE_MVP_I32_HART0_STEPS_COUNT == 15U,
	       "hart 0's part records the derivation's fifteen steps");
_Static_assert(sizeof(be_mvp_unit_hart0_steps) /
	       sizeof(be_mvp_unit_hart0_steps[0]) ==
	       BE_MVP_I32_HART0_STEPS_COUNT &&
	       sizeof(be_mvp_unit_responses) /
	       sizeof(be_mvp_unit_responses[0]) ==
	       BE_MVP_I32_RESPONSES_COUNT &&
	       BE_MVP_I32_RESPONSES_COUNT == BE_MVP_I32_LEAVES_COUNT &&
	       BE_MVP_I32_OWNER_STEPS_COUNT ==
	       7U + BE_MVP_I32_RESPONSES_COUNT + 4U,
	       "the owner's part records the derivation's steps: seven, one "
	       "for each leaf, then the MSI entry, the arming, the decision, "
	       "and bus mastering");
_Static_assert(BE_MVP_I32_EI_REGISTERS == 4U &&
	       FILE_REGISTERS == 2U + 2U * BE_MVP_I32_EI_REGISTERS &&
	       BE_MVP_I32_IDENTITIES < 64U * BE_MVP_I32_EI_REGISTERS,
	       "the file's eip and eie registers hold its identities");
_Static_assert(BE_MVP_I32_VGEIN == 1U,
	       "the owner's hart's guest interrupt file is the one that "
	       "mvp-trap.S's VGEIN helper selects");
_Static_assert((CQ_ENTRIES & (CQ_ENTRIES - 1U)) == 0U,
	       "the command queue's index wraps by a mask");
_Static_assert((BE_MVP_I32_BAR_PLACED & ~BE_MVP_C(0xf)) ==
	       (BE_MVP_UNIT_BAR_GPA & BE_MVP_C(0xffffffff)) &&
	       BE_MVP_I32_BAR_PLACED_HIGH == BE_MVP_UNIT_BAR_GPA >> 32,
	       "BAR0 is placed at its guest-physical address");
_Static_assert(BE_MVP_I32_DC_OFFSET + 8U * BE_MVP_I32_DC_COUNT <=
	       BE_MVP_UNIT_PAGE_BYTES &&
	       8U * (BE_MVP_I32_LEVEL1_INDEX + BE_MVP_I32_LEAVES_COUNT) <=
	       BE_MVP_UNIT_PAGE_BYTES &&
	       8U * BE_MVP_I32_ROOT_INDEX < BE_MVP_UNIT_ROOT_BYTES,
	       "the context, the root entry, and the leaves fit their pages");
_Static_assert(__builtin_offsetof(struct be_mvp_hart_page, page.entered) ==
	       BE_MVP_UNIT_ENTERED_OFFSET,
	       "a VS-domain hart's first entry time is where the harness reads "
	       "it in its block's state page");
_Static_assert(__builtin_offsetof(struct be_mvp_hart_page,
				  page.state.counts.exits) ==
	       BE_MVP_UNIT_EXITS_OFFSET &&
	       __builtin_offsetof(struct be_mvp_hart_page,
				  page.state.counts.dbcn_read) ==
	       BE_MVP_UNIT_DBCN_READ_OFFSET &&
	       __builtin_offsetof(struct be_mvp_hart_page,
				  page.state.counts.dbcn_input) ==
	       BE_MVP_UNIT_DBCN_INPUT_OFFSET,
	       "a VS-domain hart's exits and console read calls are where the "
	       "harness reads them in its block's state page");

static be_u32 unit_read32(be_u64 address)
{
	return *(volatile be_u32 *)(void *)address;
}

static void unit_write32(be_u64 address, be_u64 value)
{
	*(volatile be_u32 *)(void *)address = (be_u32)value;
}

static be_u64 unit_read64(be_u64 address)
{
	return *(volatile be_u64 *)(void *)address;
}

static void unit_write64(be_u64 address, be_u64 value)
{
	*(volatile be_u64 *)(void *)address = value;
}

/* The 32-bit register at ADDRESS until its bits MASK read WANTED, within
 * the bound; the last value read. */
static be_u64 unit_wait32(be_u64 address, be_u64 mask, be_u64 wanted)
{
	be_u64 start = be_mvp_exec_read_time();
	be_u64 value = unit_read32(address);

	while ((value & mask) != wanted &&
	       be_mvp_exec_read_time() - start < BE_MVP_UNIT_WAIT_TICKS)
		value = unit_read32(address);
	return value;
}

/* As unit_wait32(), for a 64-bit register. */
static be_u64 unit_wait64(be_u64 address, be_u64 mask, be_u64 wanted)
{
	be_u64 start = be_mvp_exec_read_time();
	be_u64 value = unit_read64(address);

	while ((value & mask) != wanted &&
	       be_mvp_exec_read_time() - start < BE_MVP_UNIT_WAIT_TICKS)
		value = unit_read64(address);
	return value;
}

/* Where a part of the handoff writes its record: its slots (hart 0's or
 * the owner's), how far it has come, and its failure. */
struct installer {
	struct be_mvp_unit_failure *failure;
	be_u64 steps;
	be_u64 slots;
};

static be_u64 unit_record(be_u64 offset)
{
	return BE_MVP_UNIT_TABLES_HPA + BE_MVP_UNIT_RECORD_OFFSET + offset;
}

/*
 * One step into the record's next slot of the part's: its id, TIME, its
 * RESULT (BE_MVP_UNIT_PASS, or the 1-based number of the check that
 * failed), and the read-back VALUE; a failed step also names WANTED, the
 * derived value. Returns 1 when the step failed.
 */
static int unit_step_at(struct installer *in, be_u64 id, be_u64 time,
			be_u64 result, be_u64 value, be_u64 wanted)
{
	be_u64 slot = unit_record(in->slots +
				  in->steps * BE_MVP_UNIT_STEP_BYTES);

	unit_write64(slot, id);
	unit_write64(slot + 8U, time);
	unit_write64(slot + 16U, result);
	unit_write64(slot + 24U, value);
	in->steps += 1U;
	if (result == BE_MVP_UNIT_PASS)
		return 0;
	in->failure->step = id;
	in->failure->value = value;
	in->failure->wanted = wanted;
	return 1;
}

static int unit_step(struct installer *in, be_u64 id, be_u64 result,
		     be_u64 value, be_u64 wanted)
{
	return unit_step_at(in, id, be_mvp_exec_read_time(), result, value,
			    wanted);
}

static be_u64 unit_function(be_u64 offset)
{
	return BE_MVP_I32_FUNCTION_HPA + offset;
}

static be_u64 unit_bar(be_u64 offset)
{
	return BE_MVP_UNIT_BAR_GPA + offset;
}

static be_u64 unit_element(be_u64 offset)
{
	return BE_MVP_I32_ELEMENT_HPA + offset;
}

static be_u64 unit_aplic(be_u64 offset)
{
	return BE_MVP_I32_APLIC_HPA + offset;
}

static be_u64 unit_tables(be_u64 offset)
{
	return BE_MVP_UNIT_TABLES_HPA + offset;
}

/* The owner hart's mailbox (mvp-unit-layout.h: the owner is VS domain 1). */
static be_u64 unit_owner_mailbox(be_u64 offset)
{
	return BE_MVP_G1_HART_MAILBOX_HPA + offset;
}

int be_mvp_unit_quiesced(struct be_mvp_unit_hart0 *hart0,
			 struct be_mvp_unit_failure *failure)
{
	be_u64 ddtp = unit_read64(unit_element(BE_MVP_I32_REG_DDTP));

	hart0->ddtp = ddtp;
	hart0->ddtp_time = be_mvp_exec_read_time();
	if ((ddtp & (DDTP_MODE | BE_MVP_I32_DDTP_BUSY)) == 0U)
		return 0;
	unit_write64(unit_element(BE_MVP_I32_REG_DDTP), 0U);
	failure->step = BE_MVP_UNIT_STEP_DDTP_OFF;
	failure->value = ddtp;
	failure->wanted = 0U;
	return 1;
}

/* The function's identity and the places its reset keeps, each checked. */
static int unit_identity(struct installer *in)
{
	be_u64 index;

	for (index = 0U; index < BE_MVP_I32_CHECKS_COUNT; ++index) {
		const struct be_mvp_unit_check *check =
			&be_mvp_unit_checks[index];
		be_u64 value = unit_read32(unit_function(check->offset));

		if ((value & check->mask) != check->value)
			return unit_step(in, BE_MVP_UNIT_STEP_IDENTITY,
					 index + 1U, value, check->value);
	}
	return unit_step(in, BE_MVP_UNIT_STEP_IDENTITY, BE_MVP_UNIT_PASS,
			 unit_read32(unit_function(0U)), 0U);
}

/* BAR0's size: all ones written to both halves, its size read back. */
static int unit_bar_size(struct installer *in)
{
	be_u64 low = unit_function(BE_MVP_I32_BAR_OFFSET);
	be_u64 value;

	unit_write32(low, 0xffffffffU);
	unit_write32(low + 4U, 0xffffffffU);
	value = unit_read32(low);
	if (value != BE_MVP_I32_BAR_SIZED)
		return unit_step(in, BE_MVP_UNIT_STEP_BAR_SIZE, 1U, value,
				 BE_MVP_I32_BAR_SIZED);
	value = unit_read32(low + 4U);
	if (value != BE_MVP_I32_BAR_SIZED_HIGH)
		return unit_step(in, BE_MVP_UNIT_STEP_BAR_SIZE, 2U, value,
				 BE_MVP_I32_BAR_SIZED_HIGH);
	return unit_step(in, BE_MVP_UNIT_STEP_BAR_SIZE, BE_MVP_UNIT_PASS,
			 BE_MVP_I32_BAR_SIZED, 0U);
}

/* The function reset: COMMAND reads 0 and BAR0 its type alone. */
static int unit_reset(struct installer *in)
{
	be_u64 low = unit_function(BE_MVP_I32_BAR_OFFSET);
	be_u64 value;

#if defined(BE_MVP_IO_TEST_NOFLR)
	/* NOFLR (M15-3f): the FLR replaced by BAR0's clearing. */
	unit_write32(low, 0U);
	unit_write32(low + 4U, 0U);
#else
	unit_write32(unit_function(BE_MVP_I32_FLR_OFFSET), BE_MVP_I32_FLR);
#endif
	value = unit_wait32(unit_function(BE_MVP_I32_COMMAND_OFFSET),
			    COMMAND_MASK, 0U);
	if ((value & COMMAND_MASK) != 0U)
		return unit_step(in, BE_MVP_UNIT_STEP_RESET, 1U, value, 0U);
	value = unit_read32(low);
	if (value != BE_MVP_I32_BAR_CLEARED)
		return unit_step(in, BE_MVP_UNIT_STEP_RESET, 2U, value,
				 BE_MVP_I32_BAR_CLEARED);
	value = unit_read32(low + 4U);
	if (value != 0U)
		return unit_step(in, BE_MVP_UNIT_STEP_RESET, 3U, value, 0U);
	return unit_step(in, BE_MVP_UNIT_STEP_RESET, BE_MVP_UNIT_PASS,
			 BE_MVP_I32_BAR_CLEARED, 0U);
}

/* BAR0 placed at its recorded address (GPA = HPA), read back. */
static int unit_bar_placed(struct installer *in)
{
	be_u64 low = unit_function(BE_MVP_I32_BAR_OFFSET);
	be_u64 value;

	unit_write32(low, BE_MVP_UNIT_BAR_GPA & 0xffffffffU);
	unit_write32(low + 4U, BE_MVP_UNIT_BAR_GPA >> 32);
	value = unit_read32(low);
	if (value != BE_MVP_I32_BAR_PLACED)
		return unit_step(in, BE_MVP_UNIT_STEP_BAR_PLACED, 1U, value,
				 BE_MVP_I32_BAR_PLACED);
	value = unit_read32(low + 4U);
	if (value != BE_MVP_I32_BAR_PLACED_HIGH)
		return unit_step(in, BE_MVP_UNIT_STEP_BAR_PLACED, 2U, value,
				 BE_MVP_I32_BAR_PLACED_HIGH);
	return unit_step(in, BE_MVP_UNIT_STEP_BAR_PLACED, BE_MVP_UNIT_PASS,
			 BE_MVP_I32_BAR_PLACED, 0U);
}

/* A function's configuration page, dword by dword, into a copy. */
static be_u64 unit_copy_page(be_u64 from, be_u64 to)
{
	be_u64 index;

	for (index = 0U; index < BE_MVP_UNIT_CONFIG_WORDS; ++index)
		unit_write32(to + 4U * index, unit_read32(from + 4U * index));
	return unit_read32(to);
}

/* The unit's copy, as its page now reads, which the owner's hart keeps. */
static int unit_copy(struct installer *in)
{
	be_u64 to = unit_owner_mailbox(BE_MVP_UNIT_COPY_OFFSET);
	be_u64 first = unit_copy_page(unit_function(0U), to);

	return unit_step(in, BE_MVP_UNIT_STEP_COPY, BE_MVP_UNIT_PASS, first,
			 0U);
}

/* 00:00.0's read-only copy, its page read whole and nothing written to
 * it; a vendor of all ones (no function there) is refused. */
static int unit_host_copy(struct installer *in)
{
	be_u64 to = unit_owner_mailbox(BE_MVP_UNIT_HOST_COPY_OFFSET);
	be_u64 first = unit_copy_page(BE_MVP_I32_HOST_HPA, to);

	return unit_step(in, BE_MVP_UNIT_STEP_HOST_COPY,
			 (first & NO_VENDOR) == NO_VENDOR ? 1U :
			 BE_MVP_UNIT_PASS, first, NO_VENDOR);
}

/*
 * MSI-X on, read back; the function decoding with INTx disabled and bus
 * mastering off, read back; then, with decode on, every vector masked,
 * nothing pending, and the controller off and not ready.
 */
static int unit_decode(struct installer *in)
{
	be_u64 msix = unit_function(BE_MVP_I32_MSIX_OFFSET);
	be_u64 command = unit_function(BE_MVP_I32_COMMAND_OFFSET);
	be_u64 value;
	be_u64 index;

	unit_write32(msix, unit_read32(msix) | UNIT_MSIX_ENABLE);
	value = unit_read32(msix) >> CONTROL_SHIFT;
	if (value != UNIT_MSIX_CONTROL)
		return unit_step(in, BE_MVP_UNIT_STEP_DECODE, 1U, value,
				 UNIT_MSIX_CONTROL);
	unit_write32(command, UNIT_COMMAND);
	value = unit_read32(command) & COMMAND_MASK;
	if (value != UNIT_COMMAND)
		return unit_step(in, BE_MVP_UNIT_STEP_DECODE, 2U, value,
				 UNIT_COMMAND);
#if !defined(BE_MVP_IO_TEST_NOFLR) || !defined(BE_MVP_IO_TEST_HELD_RX)
	/* HELD_RX's control (M15-3f) leaves vector 0 unmasked. */
	for (index = 0U; index < BE_MVP_I32_VECTORS; ++index) {
		value = unit_read32(unit_bar(BE_MVP_I32_TABLE_OFFSET +
					     index * BE_MVP_I32_ENTRY_BYTES +
					     BE_MVP_I32_VECTOR_CONTROL));
		if ((value & BE_MVP_I32_VECTOR_MASKED) !=
		    BE_MVP_I32_VECTOR_MASKED)
			return unit_step(in, BE_MVP_UNIT_STEP_DECODE, 3U,
					 value, BE_MVP_I32_VECTOR_MASKED);
	}
#endif
	for (index = 0U; index < BE_MVP_I32_PBA_WORDS; ++index) {
		value = unit_read32(unit_bar(BE_MVP_I32_PBA_OFFSET +
					     4U * index));
		if (value != 0U)
			return unit_step(in, BE_MVP_UNIT_STEP_DECODE, 4U,
					 value, 0U);
	}
#if !defined(BE_MVP_IO_TEST_NOFLR)
	value = unit_read32(unit_bar(BE_MVP_I32_CC_OFFSET));
	if ((value & BE_MVP_I32_CC_ENABLE) != 0U)
		return unit_step(in, BE_MVP_UNIT_STEP_DECODE, 5U, value, 0U);
	value = unit_read32(unit_bar(BE_MVP_I32_CSTS_OFFSET));
	if ((value & BE_MVP_I32_CSTS_READY) != 0U)
		return unit_step(in, BE_MVP_UNIT_STEP_DECODE, 6U, value, 0U);
#endif
	return unit_step(in, BE_MVP_UNIT_STEP_DECODE, BE_MVP_UNIT_PASS,
			 UNIT_COMMAND, 0U);
}

/* The model's capabilities: its version, Sv39x4, flat MSI tables, and its
 * debug interface. */
static int unit_model(struct installer *in)
{
	be_u64 value = unit_read64(unit_element(BE_MVP_I32_REG_CAPABILITIES));

	return unit_step(in, BE_MVP_UNIT_STEP_MODEL,
			 (value & BE_MVP_I32_CAPABILITIES_MASK) !=
			 BE_MVP_I32_CAPABILITIES ? 1U : BE_MVP_UNIT_PASS,
			 value, BE_MVP_I32_CAPABILITIES);
}

/*
 * The tables, into the zeroed extent: the function's device context with
 * tc 0 (invalid), the MSI page table's entry, the second stage's root
 * entry and its leaves; then fence w, o, before any register hands them to
 * the model.
 */
static int unit_tables_written(struct installer *in)
{
	be_u64 context = unit_tables(BE_MVP_UNIT_DDT_OFFSET +
				     BE_MVP_I32_DC_OFFSET);
	be_u64 root = unit_tables(BE_MVP_UNIT_ROOT_OFFSET +
				  8U * BE_MVP_I32_ROOT_INDEX);
	be_u64 level1 = unit_tables(BE_MVP_UNIT_LEVEL1_OFFSET +
				    8U * BE_MVP_I32_LEVEL1_INDEX);
	be_u64 index;

	for (index = 0U; index < BE_MVP_I32_DC_COUNT; ++index)
		unit_write64(context + 8U * index, be_mvp_unit_context[index]);
	unit_write64(unit_tables(BE_MVP_UNIT_MSI_OFFSET), UNIT_MSI_PTE);
	unit_write64(root, BE_MVP_I32_ROOT_ENTRY);
	for (index = 0U; index < BE_MVP_I32_LEAVES_COUNT; ++index)
		unit_write64(level1 + 8U * index, be_mvp_unit_leaves[index]);
#if defined(BE_MVP_IO_TEST_PLACER)
	be_mvp_io_test_reach(BE_MVP_UNIT_TABLES_HPA);
#endif
#if defined(BE_MVP_IO_TEST_EDU_CONTEXT)
	be_mvp_io_test_edu_context(BE_MVP_UNIT_TABLES_HPA);
#endif
#if defined(BE_MVP_IO_TEST_EDU_REACH)
	be_mvp_io_test_edu_reach(BE_MVP_UNIT_TABLES_HPA);
#endif
	be_mvp_exec_fence_w_o();
	return unit_step(in, BE_MVP_UNIT_STEP_TABLES, BE_MVP_UNIT_PASS,
			 unit_read64(context), 0U);
}

#if defined(BE_MVP_IO_TEST_SEED)
/* The seed's window (mvp-io-test.h): the tables as unit_tables_written()
 * writes them, the context valid, ddtp one-level; or ddtp Off. */
void be_mvp_unit_seed_window(int on)
{
	be_u64 context = unit_tables(BE_MVP_UNIT_DDT_OFFSET +
				     BE_MVP_I32_DC_OFFSET);
	be_u64 index;

	if (on) {
		for (index = 0U; index < BE_MVP_I32_DC_COUNT; ++index)
			unit_write64(context + 8U * index,
				     be_mvp_unit_context[index]);
		unit_write64(context, be_mvp_unit_context[0] |
			     BE_MVP_I32_TC_VALID);
		unit_write64(unit_tables(BE_MVP_UNIT_MSI_OFFSET), UNIT_MSI_PTE);
		unit_write64(unit_tables(BE_MVP_UNIT_ROOT_OFFSET +
					 8U * BE_MVP_I32_ROOT_INDEX),
			     BE_MVP_I32_ROOT_ENTRY);
		for (index = 0U; index < BE_MVP_I32_LEAVES_COUNT; ++index)
			unit_write64(unit_tables(BE_MVP_UNIT_LEVEL1_OFFSET +
						 8U * (BE_MVP_I32_LEVEL1_INDEX +
						       index)),
				     be_mvp_unit_leaves[index]);
		be_mvp_exec_fence_w_o();
	}
	unit_write64(unit_element(BE_MVP_I32_REG_DDTP),
		     on ? BE_MVP_I32_DDTP : 0U);
	(void)unit_wait64(unit_element(BE_MVP_I32_REG_DDTP),
			  BE_MVP_I32_DDTP_BUSY, 0U);
}
#endif

/* A queue's control register enabled, waited on until on and not busy. */
static be_u64 unit_queue_on(be_u64 control)
{
	unit_write32(control, BE_MVP_I32_QUEUE_ENABLE);
	return unit_wait32(control,
			   BE_MVP_I32_QUEUE_ON | BE_MVP_I32_QUEUE_BUSY,
			   BE_MVP_I32_QUEUE_ON);
}

/* The command and fault queues, each on with its interrupt off. */
static int unit_queues(struct installer *in, struct be_mvp_unit_hart0 *hart0)
{
	be_u64 value;

#if defined(BE_MVP_IO_TEST_FIE)
	/* FIE (M15-3f): interrupts wired, before any queue comes on and with
	 * ddtp Off, where the specification defines a change of fctl. */
	unit_write32(unit_element(BE_MVP_IO_T_FCTL_OFFSET),
		     BE_MVP_IO_T_FCTL_WSI);
#endif
	unit_write64(unit_element(BE_MVP_I32_REG_CQB), BE_MVP_I32_CQB);
	unit_write32(unit_element(BE_MVP_I32_REG_CQT), 0U);
	unit_write64(unit_element(BE_MVP_I32_REG_FQB), BE_MVP_I32_FQB);
	unit_write32(unit_element(BE_MVP_I32_REG_FQH), 0U);
	value = unit_queue_on(unit_element(BE_MVP_I32_REG_CQCSR));
	if ((value & BE_MVP_I32_QUEUE_ON) != 0U)
		hart0->queue = 1U;
	if ((value & (BE_MVP_I32_QUEUE_ON | BE_MVP_I32_QUEUE_BUSY |
		      BE_MVP_I32_CQCSR_ERRORS)) != BE_MVP_I32_QUEUE_ON)
		return unit_step(in, BE_MVP_UNIT_STEP_QUEUES, 1U, value,
				 BE_MVP_I32_QUEUE_ON);
	value = unit_queue_on(unit_element(BE_MVP_I32_REG_FQCSR));
	if ((value & (BE_MVP_I32_QUEUE_ON | BE_MVP_I32_QUEUE_BUSY |
		      BE_MVP_I32_FQCSR_ERRORS)) != BE_MVP_I32_QUEUE_ON)
		return unit_step(in, BE_MVP_UNIT_STEP_QUEUES, 2U, value,
				 BE_MVP_I32_QUEUE_ON);
#if defined(BE_MVP_IO_TEST_FIE)
	/* FIE (M15-3f): the fault queue's interrupt on. */
	unit_write32(unit_element(BE_MVP_I32_REG_FQCSR),
		     BE_MVP_I32_QUEUE_ENABLE | BE_MVP_IO_T_FQCSR_FIE);
#endif
	return unit_step(in, BE_MVP_UNIT_STEP_QUEUES, BE_MVP_UNIT_PASS,
			 value, 0U);
}

/* ddtp: one level, at the device directory, waited on and read back. */
static int unit_ddtp(struct installer *in)
{
	be_u64 ddtp = unit_element(BE_MVP_I32_REG_DDTP);
	be_u64 value;

#if defined(BE_MVP_IO_TEST_DDTP_REFUSED)
	/* DDTP_REFUSED (M15-3f): a mode that the model refuses. */
	unit_write64(ddtp, BE_MVP_I32_DDTP | BE_MVP_IO_T_DDTP_MODE);
#else
	unit_write64(ddtp, BE_MVP_I32_DDTP);
#endif
	value = unit_wait64(ddtp, BE_MVP_I32_DDTP_BUSY, 0U);
	return unit_step(in, BE_MVP_UNIT_STEP_DDTP,
			 value != BE_MVP_I32_DDTP ? 1U : BE_MVP_UNIT_PASS,
			 value, BE_MVP_I32_DDTP);
}

/*
 * The directory invalidated for every device, the second stage for every
 * guest, and a fence: three commands at the fresh queue's start, fence w,
 * o, the tail, and the head waited on until it reaches the tail, with no
 * error bit set.
 */
static int unit_invalidated(struct installer *in)
{
	static const be_u64 commands[] = {
		BE_MVP_I32_CMD_INVAL_DDT, BE_MVP_I32_CMD_INVAL_GVMA,
		BE_MVP_I32_CMD_FENCE,
	};
	be_u64 count = sizeof(commands) / sizeof(commands[0]);
	be_u64 index;
	be_u64 value;

	for (index = 0U; index < count; ++index) {
		be_u64 entry = unit_tables(BE_MVP_UNIT_CQ_OFFSET +
					   8U * COMMAND_WORDS * index);

		unit_write64(entry, commands[index]);
		unit_write64(entry + 8U, 0U);
	}
	be_mvp_exec_fence_w_o();
#if defined(BE_MVP_IO_TEST_FENCE_STUCK)
	/* FENCE_STUCK (M15-3f): the fence, the last command, not submitted. */
	unit_write32(unit_element(BE_MVP_I32_REG_CQT), count - 1U);
#else
	unit_write32(unit_element(BE_MVP_I32_REG_CQT), count);
#endif
	value = unit_wait32(unit_element(BE_MVP_I32_REG_CQH), 0xffffffffU,
			    count);
	if (value != count)
		return unit_step(in, BE_MVP_UNIT_STEP_INVALIDATED, 1U, value,
				 count);
	value = unit_read32(unit_element(BE_MVP_I32_REG_CQCSR));
	if ((value & BE_MVP_I32_CQCSR_ERRORS) != 0U)
		return unit_step(in, BE_MVP_UNIT_STEP_INVALIDATED, 2U, value,
				 0U);
	return unit_step(in, BE_MVP_UNIT_STEP_INVALIDATED, BE_MVP_UNIT_PASS,
			 count, 0U);
}

/* The model's own wired sources, inactive, each read back. */
static int unit_sources_off(struct installer *in)
{
	be_u64 index;

	for (index = 0U; index < BE_MVP_I32_INACTIVE_COUNT; ++index) {
		be_u64 at = unit_aplic(be_mvp_unit_inactive[index]);
		be_u64 value;

		unit_write32(at, 0U);
		value = unit_read32(at);
		if (value != 0U)
			return unit_step(in, BE_MVP_UNIT_STEP_SOURCES_OFF,
					 index + 1U, value, 0U);
	}
	return unit_step(in, BE_MVP_UNIT_STEP_SOURCES_OFF, BE_MVP_UNIT_PASS,
			 0U, 0U);
}

/*
 * The function's wired source: its configuration and its route, each read
 * back; disabled and not pending; then the domain's MSI delivery on.
 */
static int unit_source_routed(struct installer *in)
{
	be_u64 sourcecfg = unit_aplic(BE_MVP_I32_SOURCECFG_OFFSET);
	be_u64 target = unit_aplic(BE_MVP_I32_TARGET_OFFSET);
	be_u64 value;

	unit_write32(sourcecfg, BE_MVP_I32_SOURCECFG);
	value = unit_read32(sourcecfg);
	if (value != BE_MVP_I32_SOURCECFG)
		return unit_step(in, BE_MVP_UNIT_STEP_SOURCE_ROUTED, 1U,
				 value, BE_MVP_I32_SOURCECFG);
	unit_write32(target, BE_MVP_I32_TARGET);
	value = unit_read32(target);
	if (value != BE_MVP_I32_TARGET)
		return unit_step(in, BE_MVP_UNIT_STEP_SOURCE_ROUTED, 2U,
				 value, BE_MVP_I32_TARGET);
	unit_write32(unit_aplic(BE_MVP_I32_CLRIENUM), BE_MVP_I32_SOURCE);
	unit_write32(unit_aplic(BE_MVP_I32_CLRIPNUM), BE_MVP_I32_SOURCE);
	value = unit_read32(unit_aplic(BE_MVP_I32_SETIE_OFFSET));
	if ((value & BE_MVP_I32_SOURCE_BIT) != 0U)
		return unit_step(in, BE_MVP_UNIT_STEP_SOURCE_ROUTED, 3U,
				 value, 0U);
	value = unit_read32(unit_aplic(BE_MVP_I32_SETIP_OFFSET));
	if ((value & BE_MVP_I32_SOURCE_BIT) != 0U)
		return unit_step(in, BE_MVP_UNIT_STEP_SOURCE_ROUTED, 4U,
				 value, 0U);
	unit_write32(unit_aplic(DOMAINCFG_OFFSET), BE_MVP_I32_DOMAINCFG);
	value = unit_read32(unit_aplic(DOMAINCFG_OFFSET));
	return unit_step(in, BE_MVP_UNIT_STEP_SOURCE_ROUTED,
			 value != BE_MVP_I32_DOMAINCFG_READ ? 5U :
			 BE_MVP_UNIT_PASS, value, BE_MVP_I32_DOMAINCFG_READ);
}

int be_mvp_unit_install(struct be_mvp_unit_hart0 *hart0,
			struct be_mvp_unit_failure *failure)
{
	struct installer in = { failure, 0U, BE_MVP_UNIT_HART0_STEPS };
	be_u64 offset;

#if defined(BE_MVP_IO_TEST_SEED)
	be_mvp_io_test_seed();
#endif
	hart0->flag = 1U;
	for (offset = 0U; offset < BE_MVP_UNIT_TABLES_BYTES; offset += 8U)
		unit_write64(unit_tables(offset), 0U);
	unit_write64(unit_record(BE_MVP_UNIT_MAGIC_WORD),
		     BE_MVP_UNIT_RECORD_MAGIC);
	unit_write64(unit_record(BE_MVP_UNIT_VERSION_WORD),
		     BE_MVP_UNIT_RECORD_VERSION);
	(void)unit_step_at(&in, BE_MVP_UNIT_STEP_DDTP_OFF, hart0->ddtp_time,
			   BE_MVP_UNIT_PASS, hart0->ddtp, 0U);
	if (unit_identity(&in) || unit_bar_size(&in) || unit_reset(&in) ||
	    TEST_RESET() || unit_bar_placed(&in) || unit_copy(&in) ||
	    unit_host_copy(&in) || unit_decode(&in) || TEST_DECODE() ||
	    unit_model(&in) ||
	    unit_tables_written(&in) || unit_queues(&in, hart0) ||
	    unit_ddtp(&in) || unit_invalidated(&in) ||
	    unit_sources_off(&in) || unit_source_routed(&in))
		return 1;
	unit_write64(unit_record(BE_MVP_UNIT_HART0_COUNT_WORD), in.steps);
	be_mvp_exec_fence_w_w();
	return 0;
}

/*
 * The owner's part (4.8), on the owner's hart, from io-service's entry,
 * before its confinement.
 */

/* The owner's unit state, in its block's state page (mvp-unit-layout.h:
 * the owner is VS domain 1, whose block is G1's). */
static struct be_mvp_unit_owner *unit_owner(void)
{
	return (struct be_mvp_unit_owner *)(void *)(BE_MVP_G1_BLOCK_HPA +
		BE_MVP_BLOCK_STATE_OFFSET + BE_MVP_UNIT_STATE_OFFSET);
}

_Static_assert(BE_MVP_UNIT_STOP_NONE == 0U &&
	       sizeof(struct be_mvp_unit_owner) % 8U == 0U,
	       "the owner's unit state is cleared a word at a time, its "
	       "stop's state NONE");

/* Every word of the owner's unit state zero, the stop's state NONE among
 * them (4.9), before the first step: the hart region is NOLOAD, so the
 * image gives these words no value of their own, and the state never
 * rests on what the region held. */
static void owner_cleared(void)
{
	be_u64 state = (be_u64)(void *)unit_owner();
	be_u64 offset;

	for (offset = 0U; offset < sizeof(struct be_mvp_unit_owner);
	     offset += 8U)
		unit_write64(state + offset, 0U);
}

/*
 * The record as hart 0 left it before the owner's start: the header, hart
 * 0's count, and the arming and decision words still none (checks 1 to
 * 5); then each of hart 0's steps the derived one (check 6 + 2n, step n's
 * id) and passed (7 + 2n, its result).
 */
static int owner_checked(struct installer *in)
{
	be_u64 index;
	be_u64 value;

	for (index = 0U; index < HEADER_WORDS; ++index) {
		value = unit_read64(unit_record(be_mvp_unit_header[index][0]));
		if (value != be_mvp_unit_header[index][1])
			return unit_step(in, BE_MVP_UNIT_STEP_CHECKED,
					 index + 1U, value,
					 be_mvp_unit_header[index][1]);
	}
	for (index = 0U; index < BE_MVP_I32_HART0_STEPS_COUNT; ++index) {
		be_u64 slot = unit_record(BE_MVP_UNIT_HART0_STEPS +
					  index * BE_MVP_UNIT_STEP_BYTES);

		value = unit_read64(slot);
		if (value != be_mvp_unit_hart0_steps[index])
			return unit_step(in, BE_MVP_UNIT_STEP_CHECKED,
					 HEADER_WORDS + 1U + 2U * index, value,
					 be_mvp_unit_hart0_steps[index]);
		value = unit_read64(slot + 16U);
		if (value != BE_MVP_UNIT_PASS)
			return unit_step(in, BE_MVP_UNIT_STEP_CHECKED,
					 HEADER_WORDS + 2U + 2U * index, value,
					 BE_MVP_UNIT_PASS);
	}
	return unit_step(in, BE_MVP_UNIT_STEP_CHECKED, BE_MVP_UNIT_PASS,
			 BE_MVP_I32_HART0_STEPS_COUNT, 0U);
}

/* hstatus.VGEIN set to the hart's guest interrupt file and read back: the
 * file exists. */
static int owner_file(struct installer *in)
{
	be_u64 value = be_mvp_exec_unit_vgein();

	return unit_step(in, BE_MVP_UNIT_STEP_FILE,
			 (value & VGEIN_MASK) !=
			 BE_MVP_I32_VGEIN << VGEIN_SHIFT ? 1U :
			 BE_MVP_UNIT_PASS, value,
			 BE_MVP_I32_VGEIN << VGEIN_SHIFT);
}

/* The file cleared through vsiselect and vsireg: each register's every bit
 * cleared, in order, and read back 0 (check n, the nth register). */
static int owner_file_cleared(struct installer *in)
{
	be_u64 index;

#if defined(BE_MVP_IO_TEST_NOCLEAR)
	/* NOCLEAR (M15-3f): the file left as it is, and the step passed, so
	 * that the hold's snapshot shows what the clearing removes. */
	(void)index;
	return unit_step(in, BE_MVP_UNIT_STEP_FILE_CLEARED, BE_MVP_UNIT_PASS,
			 0U, 0U);
#endif
	for (index = 0U; index < FILE_REGISTERS; ++index) {
		be_u64 value = be_mvp_exec_unit_file(
			be_mvp_unit_file_registers[index], 0U, ALL_BITS);

		if (value != 0U)
			return unit_step(in, BE_MVP_UNIT_STEP_FILE_CLEARED,
					 index + 1U, value, 0U);
	}
	return unit_step(in, BE_MVP_UNIT_STEP_FILE_CLEARED, BE_MVP_UNIT_PASS,
			 0U, 0U);
}

/* The function's wired source's pending bit cleared again, and read 0. */
static int owner_pending(struct installer *in)
{
	be_u64 value;

#if defined(BE_MVP_IO_TEST_NOCLEAR)
	/* NOCLEAR: the source's pending bit left as it is, the step passed. */
	(void)value;
	return unit_step(in, BE_MVP_UNIT_STEP_PENDING, BE_MVP_UNIT_PASS, 0U,
			 0U);
#endif
	unit_write32(unit_aplic(BE_MVP_I32_CLRIPNUM), BE_MVP_I32_SOURCE);
	value = unit_read32(unit_aplic(BE_MVP_I32_SETIP_OFFSET));
	return unit_step(in, BE_MVP_UNIT_STEP_PENDING,
			 (value & BE_MVP_I32_SOURCE_BIT) != 0U ? 1U :
			 BE_MVP_UNIT_PASS, value, 0U);
}

/* The function's device context made valid in memory and read back; then
 * fence w, o, before the APLIC's next write. */
static int owner_valid(struct installer *in)
{
	be_u64 context = unit_tables(BE_MVP_UNIT_DDT_OFFSET +
				     BE_MVP_I32_DC_OFFSET);
	be_u64 wanted = be_mvp_unit_context[0] | BE_MVP_I32_TC_VALID;
	be_u64 value;

	unit_write64(context, wanted);
	value = unit_read64(context);
#if defined(BE_MVP_IO_TEST_ARMFAIL)
	/* ARMFAIL (M15-3f): the read-back seeded wrong. */
	value &= ~(be_u64)BE_MVP_I32_TC_VALID;
#endif
	be_mvp_exec_fence_w_o();
	return unit_step(in, BE_MVP_UNIT_STEP_VALID,
			 value != wanted ? 1U : BE_MVP_UNIT_PASS, value,
			 wanted);
}

/* The function's wired source enabled, and read enabled. */
static int owner_enabled(struct installer *in)
{
	be_u64 value;

	unit_write32(unit_aplic(BE_MVP_I32_SETIENUM), BE_MVP_I32_SOURCE);
	value = unit_read32(unit_aplic(BE_MVP_I32_SETIE_OFFSET));
	return unit_step(in, BE_MVP_UNIT_STEP_ENABLED,
			 (value & BE_MVP_I32_SOURCE_BIT) !=
			 BE_MVP_I32_SOURCE_BIT ? 1U : BE_MVP_UNIT_PASS, value,
			 BE_MVP_I32_SOURCE_BIT);
}

/* One command into the queue's entry at INDEX. */
static void unit_command(be_u64 index, be_u64 command)
{
	be_u64 entry = unit_tables(BE_MVP_UNIT_CQ_OFFSET +
				   8U * COMMAND_WORDS * index);

	unit_write64(entry, command);
	unit_write64(entry + 8U, 0U);
}

/*
 * IODIR.INVAL_DDT for the function's device and IOFENCE.C at the queue's
 * tail, as the model's tail register gives it, taken within the queue;
 * fence w, o; the new tail; and the head waited on until it reaches it.
 * Returns 0; 1 when the head did not reach the tail within the bound; or 2
 * when an error bit of the queue is set. *VALUE is the last head or CQCSR
 * read.
 */
static be_u64 unit_invalidate_device(be_u64 *value)
{
	be_u64 tail = unit_read32(unit_element(BE_MVP_I32_REG_CQT)) &
		(CQ_ENTRIES - 1U);
	be_u64 fence = (tail + 1U) & (CQ_ENTRIES - 1U);
	be_u64 end = (fence + 1U) & (CQ_ENTRIES - 1U);

	unit_command(tail, BE_MVP_I32_CMD_INVAL_DEVICE);
	unit_command(fence, BE_MVP_I32_CMD_FENCE);
	be_mvp_exec_fence_w_o();
	unit_write32(unit_element(BE_MVP_I32_REG_CQT), end);
	*value = unit_wait32(unit_element(BE_MVP_I32_REG_CQH), 0xffffffffU,
			     end);
	if (*value != end)
		return 1U;
	*value = unit_read32(unit_element(BE_MVP_I32_REG_CQCSR));
	return (*value & BE_MVP_I32_CQCSR_ERRORS) != 0U ? 2U : 0U;
}

/* The directory invalidated for the function, and a fence waited on: the
 * context's validity in force. */
static int owner_fenced(struct installer *in)
{
	be_u64 value;
	be_u64 result = unit_invalidate_device(&value);

	return unit_step(in, BE_MVP_UNIT_STEP_FENCED, result, value, 0U);
}

/*
 * Each leaf of the reach through the model's debug interface, one step for
 * each: its guest-physical address requested for the function's device,
 * the request waited on until done (check 1), and the response the
 * derived one, with no fault and the leaf's host page (check 2).
 */
static int owner_leaves(struct installer *in)
{
	be_u64 control = unit_element(BE_MVP_I32_REG_TR_CTL);
	be_u64 index;

	for (index = 0U; index < BE_MVP_I32_RESPONSES_COUNT; ++index) {
		be_u64 wanted = be_mvp_unit_responses[index];
		be_u64 value;

		unit_write64(unit_element(BE_MVP_I32_REG_TR_IOVA),
			     BE_MVP_I32_REACH_GPA +
			     index * BE_MVP_I32_LEAF_BYTES);
		unit_write64(control, BE_MVP_I32_TR_CTL);
		value = unit_wait64(control, BE_MVP_I32_TR_GO_BUSY, 0U);
		if ((value & BE_MVP_I32_TR_GO_BUSY) != 0U)
			return unit_step(in, BE_MVP_UNIT_STEP_LEAF, 1U, value,
					 0U);
		value = unit_read64(unit_element(BE_MVP_I32_REG_TR_RESPONSE));
		if (unit_step(in, BE_MVP_UNIT_STEP_LEAF,
			      value != wanted ? 2U : BE_MVP_UNIT_PASS, value,
			      wanted))
			return 1;
	}
	return 0;
}

/* The MSI page table's entry, read from memory: the debug interface
 * answers an MSI address with itself (F-66). */
static int owner_msi(struct installer *in)
{
	be_u64 value = unit_read64(unit_tables(BE_MVP_UNIT_MSI_OFFSET));

	return unit_step(in, BE_MVP_UNIT_STEP_MSI,
			 value != UNIT_MSI_PTE ? 1U : BE_MVP_UNIT_PASS,
			 value, UNIT_MSI_PTE);
}

/* The owner's count of its steps, then fence w, w, before any later word
 * of the record. */
static void owner_count(const struct installer *in)
{
	unit_write64(unit_record(BE_MVP_UNIT_OWNER_COUNT_WORD), in->steps);
	be_mvp_exec_fence_w_w();
}

/*
 * The undoing (4.8, "Each failure fails closed"): the function's context
 * invalid again in memory, then the directory invalidated for the function
 * and a fence waited on, whose fence w, o orders the context's write
 * before the queue's tail; recorded, with the count.
 */
static void owner_undo(struct installer *in)
{
	be_u64 value;
	be_u64 result;

	unit_write64(unit_tables(BE_MVP_UNIT_DDT_OFFSET +
				 BE_MVP_I32_DC_OFFSET),
		     be_mvp_unit_context[0]);
	result = unit_invalidate_device(&value);
	(void)unit_step(in, BE_MVP_UNIT_STEP_UNDONE, result, value, 0U);
	owner_count(in);
}

/* Bus mastering on, read back; on a mismatch, off again and the failure
 * noted for the hart's main; recorded, with the count. */
static void owner_master(struct installer *in)
{
	struct be_mvp_unit_owner *owner = unit_owner();
	be_u64 command = unit_function(BE_MVP_I32_COMMAND_OFFSET);
	be_u64 value;

	unit_write32(command, UNIT_MASTER);
	value = unit_read32(command) & COMMAND_MASK;
	owner->master = value;
	owner->master_failed = 0U;
	if (value != UNIT_MASTER) {
		unit_write32(command, UNIT_COMMAND);
		owner->master_failed = 1U;
	}
	(void)unit_step(in, BE_MVP_UNIT_STEP_MASTER,
			value != UNIT_MASTER ? 1U :
			BE_MVP_UNIT_PASS, value, UNIT_MASTER);
	owner_count(in);
}

int be_mvp_unit_handoff(void)
{
	struct be_mvp_unit_failure failure;
	struct installer in = { &failure, 0U, BE_MVP_UNIT_OWNER_STEPS };
	be_u64 word;

	/* A second entry: the first step writes the first slot. */
	if (unit_read64(unit_record(BE_MVP_UNIT_OWNER_STEPS)) != 0U)
		return 1;
	owner_cleared();
	if (owner_checked(&in) || owner_file(&in) ||
	    owner_file_cleared(&in) || owner_pending(&in) ||
	    owner_valid(&in) || owner_enabled(&in) || owner_fenced(&in) ||
	    owner_leaves(&in) || owner_msi(&in)) {
		owner_undo(&in);
		unit_write64(unit_record(BE_MVP_UNIT_ARMING_WORD),
			     BE_MVP_UNIT_FAILED);
		return 1;
	}
#if defined(BE_MVP_IO_TEST_SLOW_ARM)
	/* SLOW_ARM (M15-3f): the arming written past hart 0's bound. */
	word = be_mvp_exec_read_time();
	while (be_mvp_exec_read_time() - word < BE_MVP_IO_T_SLOW_TICKS)
		;
#endif
	(void)unit_step(&in, BE_MVP_UNIT_STEP_ARMED, BE_MVP_UNIT_PASS,
			BE_MVP_UNIT_ARMED, 0U);
	be_mvp_exec_fence_w_w();
	unit_write64(unit_record(BE_MVP_UNIT_ARMING_WORD), BE_MVP_UNIT_ARMED);
#if defined(BE_MVP_IO_TEST_NOWAIT)
	/* NOWAIT (M15-3f): the wait for hart 0's decision left out. */
	word = BE_MVP_UNIT_GO;
#else
	/* Hart 0's decision, with no bound of the owner's: hart 0's bound
	 * ensures that the word is written (4.8). */
	do
		word = unit_read64(unit_record(BE_MVP_UNIT_DECISION_WORD));
	while (word != BE_MVP_UNIT_GO && word != BE_MVP_UNIT_ABANDON);
#endif
	(void)unit_step(&in, BE_MVP_UNIT_STEP_DECIDED, BE_MVP_UNIT_PASS, word,
			0U);
	if (word != BE_MVP_UNIT_GO) {
		owner_undo(&in);
		return 1;
	}
	owner_master(&in);
	return 0;
}
