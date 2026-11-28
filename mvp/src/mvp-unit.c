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
 *          generator's are.
 * Scope:   io-service's monitors (BE_MVP_IO_SERVICE) alone.
 */
#include "mvp-unit.h"

#include "mvp-executor.h"
#include "mvp-unit-state.h"

#if !defined(BE_MVP_IO_SERVICE)
#error "mvp-unit.c is io-service's alone"
#endif

/* The low half of a configuration dword at COMMAND's offset. */
#define COMMAND_MASK	BE_U64_C(0xffff)
/* A vendor of all ones: no function answers. */
#define NO_VENDOR	BE_U64_C(0xffff)
/* The MSI-X control's half of its capability's first dword. */
#define CONTROL_SHIFT	16U
/* A command of the model's queue: two doublewords. */
#define COMMAND_WORDS	2U
/* The APLIC's domaincfg, its first word. */
#define DOMAINCFG_OFFSET BE_U64_C(0)
/* ddtp's mode field: Off is 0. */
#define DDTP_MODE	BE_U64_C(0xf)

static const struct be_mvp_unit_check be_mvp_unit_checks[] =
	BE_MVP_I32_CHECKS_INITIALIZER;
static const be_u64 be_mvp_unit_context[] = BE_MVP_I32_DC_INITIALIZER;
static const be_u64 be_mvp_unit_leaves[] = BE_MVP_I32_LEAVES_INITIALIZER;
static const be_u64 be_mvp_unit_inactive[] =
	BE_MVP_I32_INACTIVE_INITIALIZER;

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

/* Where hart 0's part writes its record, and how far it has come. */
struct installer {
	struct be_mvp_unit_failure *failure;
	be_u64 steps;
};

static be_u64 unit_record(be_u64 offset)
{
	return BE_MVP_UNIT_TABLES_HPA + BE_MVP_UNIT_RECORD_OFFSET + offset;
}

/*
 * One step into the record's next slot of hart 0's: its id, TIME, its
 * RESULT (BE_MVP_UNIT_PASS, or the 1-based number of the check that
 * failed), and the read-back VALUE; a failed step also names WANTED, the
 * derived value. Returns 1 when the step failed.
 */
static int unit_step_at(struct installer *in, be_u64 id, be_u64 time,
			be_u64 result, be_u64 value, be_u64 wanted)
{
	be_u64 slot = unit_record(BE_MVP_UNIT_HART0_STEPS +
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

	unit_write32(unit_function(BE_MVP_I32_FLR_OFFSET), BE_MVP_I32_FLR);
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

	unit_write32(msix, unit_read32(msix) | BE_MVP_I32_MSIX_ENABLE);
	value = unit_read32(msix) >> CONTROL_SHIFT;
	if (value != BE_MVP_I32_MSIX_CONTROL)
		return unit_step(in, BE_MVP_UNIT_STEP_DECODE, 1U, value,
				 BE_MVP_I32_MSIX_CONTROL);
	unit_write32(command, BE_MVP_I32_COMMAND);
	value = unit_read32(command) & COMMAND_MASK;
	if (value != BE_MVP_I32_COMMAND)
		return unit_step(in, BE_MVP_UNIT_STEP_DECODE, 2U, value,
				 BE_MVP_I32_COMMAND);
	for (index = 0U; index < BE_MVP_I32_VECTORS; ++index) {
		value = unit_read32(unit_bar(BE_MVP_I32_TABLE_OFFSET +
					     index * BE_MVP_I32_ENTRY_BYTES +
					     BE_MVP_I32_VECTOR_CONTROL));
		if ((value & BE_MVP_I32_VECTOR_MASKED) !=
		    BE_MVP_I32_VECTOR_MASKED)
			return unit_step(in, BE_MVP_UNIT_STEP_DECODE, 3U,
					 value, BE_MVP_I32_VECTOR_MASKED);
	}
	for (index = 0U; index < BE_MVP_I32_PBA_WORDS; ++index) {
		value = unit_read32(unit_bar(BE_MVP_I32_PBA_OFFSET +
					     4U * index));
		if (value != 0U)
			return unit_step(in, BE_MVP_UNIT_STEP_DECODE, 4U,
					 value, 0U);
	}
	value = unit_read32(unit_bar(BE_MVP_I32_CC_OFFSET));
	if ((value & BE_MVP_I32_CC_ENABLE) != 0U)
		return unit_step(in, BE_MVP_UNIT_STEP_DECODE, 5U, value, 0U);
	value = unit_read32(unit_bar(BE_MVP_I32_CSTS_OFFSET));
	if ((value & BE_MVP_I32_CSTS_READY) != 0U)
		return unit_step(in, BE_MVP_UNIT_STEP_DECODE, 6U, value, 0U);
	return unit_step(in, BE_MVP_UNIT_STEP_DECODE, BE_MVP_UNIT_PASS,
			 BE_MVP_I32_COMMAND, 0U);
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
	unit_write64(unit_tables(BE_MVP_UNIT_MSI_OFFSET), BE_MVP_I32_MSI_PTE);
	unit_write64(root, BE_MVP_I32_ROOT_ENTRY);
	for (index = 0U; index < BE_MVP_I32_LEAVES_COUNT; ++index)
		unit_write64(level1 + 8U * index, be_mvp_unit_leaves[index]);
	be_mvp_exec_fence_w_o();
	return unit_step(in, BE_MVP_UNIT_STEP_TABLES, BE_MVP_UNIT_PASS,
			 unit_read64(context), 0U);
}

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
	return unit_step(in, BE_MVP_UNIT_STEP_QUEUES, BE_MVP_UNIT_PASS,
			 value, 0U);
}

/* ddtp: one level, at the device directory, waited on and read back. */
static int unit_ddtp(struct installer *in)
{
	be_u64 ddtp = unit_element(BE_MVP_I32_REG_DDTP);
	be_u64 value;

	unit_write64(ddtp, BE_MVP_I32_DDTP);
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
	unit_write32(unit_element(BE_MVP_I32_REG_CQT), count);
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
	struct installer in = { failure, 0U };
	be_u64 offset;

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
	    unit_bar_placed(&in) || unit_copy(&in) || unit_host_copy(&in) ||
	    unit_decode(&in) || unit_model(&in) ||
	    unit_tables_written(&in) || unit_queues(&in, hart0) ||
	    unit_ddtp(&in) || unit_invalidated(&in) ||
	    unit_sources_off(&in) || unit_source_routed(&in))
		return 1;
	unit_write64(unit_record(BE_MVP_UNIT_HART0_COUNT_WORD), in.steps);
	be_mvp_exec_fence_w_w();
	return 0;
}
