// SPDX-License-Identifier: GPL-3.0-only
/*
 * Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
 *
 * Purpose: MVP domain hart runtime (planning/mvp-m0-plan.md, "Domain hart
 *          entry and fast path" and "Failure paths"): a started hart's check
 *          of its published block, its arming, the install of its domain's
 *          root, READY and ENTERED, and the first entry; then the service of
 *          each exit through the pure-C SBI core: SBI calls, the console's
 *          LINE records, the tick's PING and PONG, in an image that accepts
 *          denials an accepted denial's injection and DENIAL record
 *          (planning/mvp-m1-plan.md, "The denial path"), in an image that
 *          accepts the management extension a management call's request
 *          and its wait in HS for hart 0's answer, and hart 0's PAUSE and
 *          TERMINATE with the paused and terminated parks
 *          (planning/mvp-m2-plan.md, "The management extension"), the
 *          domain's shutdown, and the hart's FAIL, with its own lines when
 *          hart 0 makes no progress on its ring and does not acknowledge
 *          it (Q10 as revised by Plan revision M1-B); since M7, a granted
 *          DBCN read served from the hart's input ring through its stage
 *          (planning/mvp-m7-plan.md, D-1), and a paused or terminated
 *          domain's partial line flushed before it parks (Q9); in
 *          io-service's image (M15; planning/mvp-m15-design.md, 4.6 to
 *          4.10), on its unit's owner's hart: the failure of bus
 *          mastering's read-back that the owner's part of the handoff
 *          noted, before READY; the route (hstatus.VGEIN, hideleg's VSEI,
 *          hstateen0), read back before the first entry; the configuration
 *          exits, answered from hart 0's copies, and the interrupt file's
 *          identity stores; and the unit's stop (the controller disabled,
 *          the vectors masked) at a pause, a termination, a shutdown, and
 *          the hart's own failure, once. Since M16 and M18, in remap's
 *          images each change of the hart's mappings that hart 0 asks, to
 *          a declared state's root, with its record
 *          (planning/mvp-m16-design.md, 4.4 to 4.7), and in restart's
 *          images the VS domain's own restart (be_mvp_restart()) and its
 *          notifications: a notify's call, the take of the bits in its
 *          word, and the doorbell (planning/mvp-m18-design.md, 4.2 to
 *          4.7).
 * Trust:   privileged restricted-C orchestration on a domain hart. Every CSR
 *          access, fence, and the SRET tail stay in assembly; the hart's
 *          hgatp write and hfence.gvma are the accepted R3 install
 *          function's alone, called here at the first entry, and again at
 *          each change of mappings in remap's images and at each restart in
 *          restart's. This runtime reaches each of these
 *          effects, and each SBI call, only through the executor
 *          (mvp-executor.c; planning/mvp-m6-plan.md, D-5) and performs none
 *          itself. Its fast path reads and writes only its own block: its
 *          state page, its saved page, the outbound ring it writes, and the
 *          inbound and input rings it reads (io-service's owner's hart also
 *          its unit state at its state page's end; the two configuration
 *          copies in its own mailbox, which hart 0 took: the unit's, which
 *          it reads and writes under its write masks, and 00:00.0's, which
 *          it only reads; and its unit's controller registers in BAR0, which
 *          it writes only to stop the unit); it takes no lock and no atomic
 *          read-modify-write, only fences. Guest bytes are read, and since
 *          M7 written, only through a translation the SBI core derived from
 *          its domain's walked window for the guest's whole range. It names
 *          none of hart 0's own state: not the measurement, the grants, the
 *          management state, or the console input's routing, which hart 0
 *          alone decides with (the image checker's rule).
 * Scope:   the MVP line's domain harts. Hart IDs and domain indices are
 *          identifiers, not authority (S1 H03); the block hart 0 published
 *          and the root installed once are the hart's authority. In the
 *          probe images, the probe handler (mvp-probe.c) serves every exit.
 */
#include "mvp-platform.h"

#include "mvp-executor.h"
#include "mvp-input.h"
#include "mvp-ring.h"
#include "mvp-sbi.h"
#if defined(BE_MVP_PROBE_IMAGE)
#include "mvp-probe.h"
#endif
#if defined(BE_MVP_IO_SERVICE)
#include "mvp-unit.h"
#include "mvp-unit-state.h"
#if defined(BE_MVP_IO_TEST)
#include "mvp-io-test.h"
#endif

/* io-service (M15): the owner's unit state after the hart's own page. */
_Static_assert(sizeof(struct be_mvp_hart_page) <= BE_MVP_UNIT_STATE_OFFSET &&
	       sizeof(struct be_mvp_unit_owner) <= BE_MVP_UNIT_STATE_BYTES,
	       "the hart's own page ends before the owner's unit state, "
	       "which fits its bytes");
#endif
#if defined(BE_MVP_REMAP)
#include "mvp-remap.h"

/* remap (M16): the hart's private words after the hart's own page. */
_Static_assert(sizeof(struct be_mvp_hart_page) <= BE_MVP_REMAP_PRIVATE_OFFSET,
	       "the hart's own page ends before its private words");
#endif
#if defined(BE_MVP_RESTART)
/*
 * Trust, in restart's images (M18; planning/mvp-m18-design.md, 4.2 and
 * 4.9): a VS domain's own restart, which be_mvp_restart() makes on the
 * VS domain's hart once the hart has taken RESTART, also writes the VS
 * domain's window and each declared page that the VS domain writes, each
 * cleared word by word and read back, and places its Image and device tree
 * there again from hart 0's pristine copy, which it only reads. It reaches
 * each privileged effect through the executor too: the install function a
 * second time among them, and step 8's dummy store-conditional, its one
 * atomic.
 */
#include "mvp-restart.h"

/* restart (M18): the hart's private words after the hart's own page. */
_Static_assert(sizeof(struct be_mvp_hart_page) <=
	       BE_MVP_RESTART_PRIVATE_OFFSET,
	       "the hart's own page ends before its private words");
#endif

#if !defined(BE_MVP_BOUNDARY)
/* A domain hart's own console lines when hart 0 cannot print its FAIL. */
#define BE_MVP_FALLBACK_ATTEMPTS	64U

static const char hart_failure[] = "BE_MVP:FAIL ";
static const char hart_newline[] = "\n";
#endif

static be_u64 symbol_address(const be_u8 *symbol)
{
	return (be_u64)symbol;
}

/* The state page of the block at @block, when it is one of the region's. */
static struct be_mvp_hart_page *hart_page(be_u64 block)
{
	be_u64 domain;

	for (domain = 0U; domain < BE_MVP_DOMAINS; ++domain)
		if (block == be_mvp_block_hpa(domain))
			return (struct be_mvp_hart_page *)(void *)(block +
				BE_MVP_BLOCK_STATE_OFFSET);
	return (struct be_mvp_hart_page *)0;
}

/* Writer: the records' bytes before the head that admits them. */
static int publish(struct be_mvp_hart_page *page)
{
	be_mvp_exec_fence_w_w();
	return be_mvp_ring_publish(&page->outbound);
}

/*
 * Whether hart 0's ACK is in the inbound ring. Nothing is released: the
 * hart parks either way.
 */
static int acknowledged(struct be_mvp_hart_page *page)
{
	struct be_mvp_record record;
	be_u64 index;

	if (be_mvp_ring_acquire(&page->inbound) == 0U)
		return 0;
	/* Reader: the head, then the records it admits. */
	be_mvp_exec_fence_r_r();
	for (index = 0U; index <= page->inbound.capacity /
			 BE_MVP_RECORD_HEADER_BYTES; ++index) {
		if (be_mvp_ring_take(&page->inbound, &record) !=
		    BE_MVP_RING_RECORD)
			return 0;
		if (record.type == BE_MVP_RECORD_ACK)
			return 1;
	}
	return 0;
}

/* One HS tick: wait, re-arm from a fresh time read, and observe SSIP. */
#if !defined(BE_MVP_PROBE_IMAGE)
static be_u64 wait_tick_raw(be_u64 *answered, int *unexpected_ipi)
{
	be_u64 received;
	be_u64 pending;

	(void)be_mvp_exec_rearm_tick();
	received = be_mvp_exec_wait(BE_MVP_SIE_DOMAIN);
	*answered = be_mvp_exec_read_time();
	pending = be_mvp_exec_clear_ssip();
	*unexpected_ipi = (pending & BE_MVP_SIE_SSIE) != 0U;
	return received;
}
#endif

#if !defined(BE_MVP_BOUNDARY)
/*
 * One fallback line through DBCN from this hart's own stack, never the
 * diagnostic page hart 0 writes; each line is one call when the firmware
 * takes it whole. A boundary-on image has none: a confined VS-domain hart
 * makes no firmware call (planning/mvp-m11-plan.md, D-8).
 */
static void fallback_write(const struct be_mvp_line *line)
{
	be_u64 offset = 0U;
	be_u64 attempt;

	if (line->overflow != 0U)
		return;
	for (attempt = 0U; attempt < BE_MVP_FALLBACK_ATTEMPTS &&
			   offset < line->length; ++attempt) {
		be_u64 address = (be_u64)(const void *)&line->text[offset];
		be_u64 written = 0U;

		if (be_mvp_exec_dbcn_write(line->length - offset, address,
					   &written) != BE_MVP_SBI_SUCCESS ||
		    written > line->length - offset)
			return;
		offset += written;
	}
}
#endif

/*
 * The domain hart's terminal path (Q10, as Plan revision M1-B revises it):
 * its partial line, then FAIL with its detail, then the tick-driven wait
 * for hart 0's ACK, which parks the hart. The wait's 2^24-tick window
 * restarts each time hart 0 takes a record from the hart's outbound ring
 * (be_mvp_ack_wait_step()), so it measures hart 0's progress, not its
 * latency behind a slow console. A ring that cannot carry the FAIL, a
 * window with neither an ACK nor a record taken, or a malformed tail, and
 * the hart prints its own FAIL and DETAIL lines and requests SRST, so a
 * wedged hart 0 cannot hide the failure.
 *
 * In a boundary-on image (M11-7; planning/mvp-m11-plan.md, D-8) the hart is
 * confined, since only the firmware's resume after its confine enters
 * be_mvp_hart_main(): it makes no firmware call, so in place of its own
 * lines and the SRST request it parks, whether or not hart 0 acknowledged,
 * and after a ring that could not carry the FAIL. A second entry, through
 * an exception in HS mode after the first began, posts behind the first
 * FAIL, which stays as published, and ends parked or trapping in HS mode
 * the same way.
 */
#if defined(BE_MVP_IO_SERVICE)
static void unit_stop(struct be_mvp_hart_page *page);
#endif

static void hart_fail(struct be_mvp_hart_page *page, enum be_mvp_class failure,
		      const be_u64 *detail, be_u64 words)
	__attribute__((noreturn));
static void hart_fail(struct be_mvp_hart_page *page, enum be_mvp_class failure,
		      const be_u64 *detail, be_u64 words)
{
	struct be_mvp_state *state = &page->page.state;
	struct be_mvp_ack_wait wait;
	enum be_mvp_ack_step step;
#if !defined(BE_MVP_BOUNDARY)
	struct be_mvp_line line;
#endif

#if defined(BE_MVP_IO_SERVICE)
	/* io-service (4.9): the unit stopped before the FAIL record. */
	unit_stop(page);
#endif
	failure = be_mvp_fail(state, failure);
	(void)be_mvp_console_flush(state, &page->outbound,
				   be_mvp_exec_read_time());
	if (be_mvp_post_fail(state, &page->outbound, detail, words,
			     be_mvp_exec_read_time()) && publish(page)) {
		be_mvp_ack_wait_start(&wait, be_mvp_exec_read_time(),
				      be_mvp_ring_taken(&page->outbound));
		do {
			be_u64 now;
			int unexpected_ipi;
			int ack;

#if defined(BE_MVP_PROBE_IMAGE)
			now = be_mvp_exec_read_time();
			unexpected_ipi = 0;
#else
			(void)wait_tick_raw(&now, &unexpected_ipi);
#endif
			if (unexpected_ipi != 0)
				break;
			ack = acknowledged(page);
			step = be_mvp_ack_wait_step(&wait,
				now,
				be_mvp_ring_taken(&page->outbound),
				be_mvp_ring_published(&page->outbound), ack);
			if (step == BE_MVP_ACK_PARK)
				be_mvp_exec_park();
		} while (step == BE_MVP_ACK_WAIT);
	}
#if defined(BE_MVP_BOUNDARY)
	be_mvp_exec_park();
#else
	be_mvp_line_reset(&line);
	be_mvp_line_text(&line, hart_failure);
	be_mvp_line_text(&line, be_mvp_class_name(failure));
	be_mvp_line_text(&line, hart_newline);
	fallback_write(&line);
	be_mvp_detail_line(&line, failure, page->published->desc.domain,
			   page->published->desc.hart, detail, words);
	fallback_write(&line);
	(void)be_mvp_exec_system_reset();
	be_mvp_exec_park();
#endif
}

/* One register that did not read back as written. */
static void register_fail(struct be_mvp_hart_page *page,
			  enum be_mvp_class failure, be_u64 id, be_u64 wanted,
			  be_u64 readback) __attribute__((noreturn));
static void register_fail(struct be_mvp_hart_page *page,
			  enum be_mvp_class failure, be_u64 id, be_u64 wanted,
			  be_u64 readback)
{
	be_u64 detail[BE_MVP_DETAIL_REGISTER_WORDS] = { id, wanted, readback };

	hart_fail(page, failure, detail, BE_MVP_DETAIL_REGISTER_WORDS);
}

/* A failure decided on an exit names the exit. */
static void exit_fail(struct be_mvp_hart_page *page,
		      const struct be_mvp_exit *record,
		      enum be_mvp_class failure) __attribute__((noreturn));
static void exit_fail(struct be_mvp_hart_page *page,
		      const struct be_mvp_exit *record,
		      enum be_mvp_class failure)
{
	be_u64 detail[BE_MVP_DETAIL_EXIT_WORDS] = {
		record->frame.scause, record->frame.sepc, record->frame.stval,
		record->frame.htval, record->htinst,
		be_mvp_record_spp(record) != 0U ? 1U : 0U, record->vsatp,
		page->page.state.counts.exits,
	};

#if defined(BE_MVP_RESTART)
	/* restart's (planning/mvp-m18-design.md, 4.4): a FAIL's detail one
	 * word shorter, without the exit count, which the totals give. */
	hart_fail(page, failure, detail, BE_MVP_FAIL_DETAIL_WORDS);
#else
	hart_fail(page, failure, detail, BE_MVP_DETAIL_EXIT_WORDS);
#endif
}

#if defined(BE_MVP_IO_SERVICE)
/* io-service (planning/mvp-m15-design.md, 4.6 to 4.9): the owner's unit
 * state, after the hart's own page in its block's state page. */
static struct be_mvp_unit_owner *unit_owner(struct be_mvp_hart_page *page)
{
	return (struct be_mvp_unit_owner *)(void *)((be_u64)(void *)page +
						    BE_MVP_UNIT_STATE_OFFSET);
}

#if defined(BE_MVP_IO_TEST)
/* A test image (M15-3f): the owner's guest interrupt file read into its
 * unit state's test area at @offset (the hold's, D3X's, or the end's,
 * before the stop), then the snapshot's mark, last. */
static void test_snapshot(struct be_mvp_unit_owner *unit, be_u64 offset)
{
	static const be_u64 registers[BE_MVP_IO_T_SNAP_WORDS - 1U] = {
		BE_MVP_I32_EIDELIVERY, BE_MVP_I32_EITHRESHOLD,
		BE_MVP_I32_EIP0, BE_MVP_I32_EIP0 + 2U,
		BE_MVP_I32_EIP0 + 4U, BE_MVP_I32_EIP0 + 6U,
		BE_MVP_I32_EIE0, BE_MVP_I32_EIE0 + 2U,
		BE_MVP_I32_EIE0 + 4U, BE_MVP_I32_EIE0 + 6U,
	};
	be_u64 *snapshot = (be_u64 *)(void *)((be_u64)(void *)unit + offset);
	be_u64 index;

	for (index = 0U; index < BE_MVP_IO_T_SNAP_WORDS - 1U; ++index)
		snapshot[index] = be_mvp_exec_unit_file(registers[index], 0U,
							0U);
	snapshot[index] = BE_MVP_IO_T_SNAP_MARK ^ offset;
}
#endif

#if defined(BE_MVP_IO_TEST_D3X)
static void test_w32(be_u64 address, be_u64 value)
{
	*(volatile be_u32 *)(void *)address = (be_u32)value;
}

static void test_wait(be_u64 address, be_u32 mask, be_u32 want)
{
	be_u64 start = be_mvp_exec_read_time();

	while ((*(volatile be_u32 *)(void *)address & mask) != want &&
	       be_mvp_exec_read_time() - start < BE_MVP_IO_T_SEED_TICKS)
		;
}

/* D3X (M15-3f): with MSI-X off and INTx enabled, one admin command (Get
 * Features, the number of queues) whose completion raises the function's
 * INTx, each wait bounded; the owner's file read into the test area; then
 * the controller off again. */
static void test_intx(struct be_mvp_unit_owner *unit)
{
	be_u64 bar = BE_MVP_UNIT_BAR_GPA;
	be_u64 queues = BE_MVP_IO_T_SEED_HPA;
	be_u64 index;

	for (index = 0U; index < 0x2000U; index += 4U)
		test_w32(queues + index, 0U);
	test_w32(queues, 0x0aU);
	test_w32(queues + 40U, 0x07U);
	test_w32(bar + BE_MVP_IO_T_NVME_AQA,
		 (BE_MVP_IO_T_SEED_CQ_ENTRIES - 1U) << 16 |
		 (BE_MVP_IO_T_SEED_SQ_ENTRIES - 1U));
	test_w32(bar + BE_MVP_IO_T_NVME_ASQ, BE_MVP_IO_T_SEED_IOVA);
	test_w32(bar + BE_MVP_IO_T_NVME_ASQ + 4U, 0U);
	test_w32(bar + BE_MVP_IO_T_NVME_ACQ, BE_MVP_IO_T_SEED_IOVA + 0x1000U);
	test_w32(bar + BE_MVP_IO_T_NVME_ACQ + 4U, 0U);
	test_w32(bar + BE_MVP_I32_CC_OFFSET, BE_MVP_IO_T_SEED_CC);
	test_wait(bar + BE_MVP_I32_CSTS_OFFSET, BE_MVP_I32_CSTS_READY,
		  BE_MVP_I32_CSTS_READY);
	be_mvp_exec_fence_w_o();
	test_w32(bar + BE_MVP_IO_T_NVME_SQ0TDBL, 1U);
	test_wait(queues + 0x1000U + 12U, 0x10000U, 0x10000U);
	index = be_mvp_exec_read_time();
	while (be_mvp_exec_read_time() - index < BE_MVP_IO_T_SEED_FETCH_TICKS)
		;
	test_snapshot(unit, BE_MVP_IO_T_SNAP_D3X);
	test_w32(bar + BE_MVP_I32_CC_OFFSET, 0U);
	test_wait(bar + BE_MVP_I32_CSTS_OFFSET, BE_MVP_I32_CSTS_READY, 0U);
}
#endif

/*
 * The unit's stop (4.9), on its owner's hart alone, once: the controller
 * disabled (CC.EN 0), CSTS.RDY waited on until 0 within the stop's bound,
 * and every MSI-X vector masked, the register writes fenced; its result,
 * its ticks, and CSTS in the owner's unit state. A stop that does not see
 * RDY 0 fails the hart as controls, register unit-csts (F-38).
 */
static void unit_stop(struct be_mvp_hart_page *page)
{
	struct be_mvp_unit_owner *unit = unit_owner(page);
	volatile be_u32 *bar = (volatile be_u32 *)(void *)BE_MVP_UNIT_BAR_GPA;
	be_u64 start;
	be_u64 index;

	if (page->published->desc.domain != BE_MVP_UNIT_OWNER_DOMAIN ||
	    unit->stop != BE_MVP_UNIT_STOP_NONE)
		return;
#if defined(BE_MVP_IO_TEST)
	/* A test image (M15-3f): the owner's guest interrupt file, read
	 * before the stop into its unit state's test area. */
	test_snapshot(unit, BE_MVP_IO_T_SNAP_END);
#endif
#if defined(BE_MVP_IO_TEST_RX_STOP)
	/* RX_STOP (M15-3f): that file cleared and armed, here in the test
	 * and in its control alike. */
	be_mvp_exec_io_test_rx();
#endif
#if defined(BE_MVP_IO_TEST_DC)
	/* DC (M15-3f): the stop left out, the controller left running. */
	return;
#endif
	unit->stop = BE_MVP_UNIT_STOP_STARTED;
#if !defined(BE_MVP_IO_TEST_FAILSTOP)
	/* FAILSTOP (M15-3f) leaves CC.EN 1, so that RDY stays 1. */
	bar[BE_MVP_I32_CC_OFFSET / 4U] &= ~(be_u32)BE_MVP_I32_CC_ENABLE;
#endif
	be_mvp_exec_fence_io();
	start = be_mvp_exec_read_time();
	do
		unit->csts = bar[BE_MVP_I32_CSTS_OFFSET / 4U];
	while ((unit->csts & BE_MVP_I32_CSTS_READY) != 0U &&
	       be_mvp_exec_read_time() - start < BE_MVP_UNIT_STOP_TICKS);
	unit->stop_ticks = be_mvp_exec_read_time() - start;
	for (index = 0U; index < BE_MVP_I32_VECTORS; ++index)
		bar[(BE_MVP_I32_TABLE_OFFSET + index * BE_MVP_I32_ENTRY_BYTES +
		     BE_MVP_I32_VECTOR_CONTROL) / 4U] =
			(be_u32)BE_MVP_I32_VECTOR_MASKED;
	be_mvp_exec_fence_io();
	if ((unit->csts & BE_MVP_I32_CSTS_READY) != 0U) {
		unit->stop = BE_MVP_UNIT_STOP_FAILED;
		register_fail(page, BE_MVP_CLASS_CONTROLS,
			      BE_MVP_REGISTER_UNIT_CSTS, 0U, unit->csts);
	}
#if defined(BE_MVP_IO_TEST_MONFILE)
	/* MONFILE: what the S-level file still holds, claimed and counted,
	 * so that no wait of the stopped hart wakes on it. */
	for (index = 0U; index < BE_MVP_IO_T_MONFILE_CLAIMS &&
	     be_mvp_exec_io_test_claim() != 0U; ++index)
		++*(volatile be_u64 *)(void *)((be_u64)(void *)unit +
					       BE_MVP_IO_T_MONFILE_COUNT);
#endif
	unit->stop = BE_MVP_UNIT_STOP_DONE;
}

/*
 * The inbound records read once more through a copy of the reader's view,
 * which takes them with its own cursor alone (8 item 4): a PAUSE or a
 * TERMINATE among them stops the unit before they are served.
 */
static void unit_peek(struct be_mvp_hart_page *page)
{
	struct be_mvp_ring view = page->inbound;
	struct be_mvp_record record;

	if (page->published->desc.domain != BE_MVP_UNIT_OWNER_DOMAIN)
		return;
	while (be_mvp_ring_take(&view, &record) == BE_MVP_RING_RECORD)
		if (record.type == BE_MVP_RECORD_PAUSE ||
		    record.type == BE_MVP_RECORD_TERMINATE)
			unit_stop(page);
}

/* The route (4.6), on the owner's hart before its READY: set, each control
 * read back, a mismatch a failure of the hart as controls. */
static void unit_route(struct be_mvp_hart_page *page)
{
	be_u64 readback[BE_MVP_UNIT_ROUTE_WORDS];
	be_u64 vgein = BE_MVP_I32_VGEIN << BE_MVP_UNIT_VGEIN_SHIFT;

	be_mvp_exec_unit_route(readback);
	if ((readback[0] & BE_MVP_UNIT_VGEIN_MASK) != vgein)
		register_fail(page, BE_MVP_CLASS_CONTROLS,
			      BE_MVP_REGISTER_UNIT_HSTATUS, vgein,
			      readback[0] & BE_MVP_UNIT_VGEIN_MASK);
	if (readback[1] != BE_MVP_UNIT_HIDELEG)
		register_fail(page, BE_MVP_CLASS_CONTROLS,
			      BE_MVP_REGISTER_UNIT_HIDELEG, BE_MVP_UNIT_HIDELEG,
			      readback[1]);
	if (readback[2] != BE_MVP_UNIT_HSTATEEN0)
		register_fail(page, BE_MVP_CLASS_CONTROLS,
			      BE_MVP_REGISTER_UNIT_HSTATEEN0,
			      BE_MVP_UNIT_HSTATEEN0, readback[2]);
}

/*
 * The owner's hart's own exits (4.7, 4.8), from its saved record alone: a
 * configuration access answered from the unit's copy and 00:00.0's, and a
 * store to the interrupt file's page served as its identity's pending bit
 * in the hart's guest interrupt file, each counted in the owner's unit
 * state. Return: 1 when served; 0 for any other exit, which the accepted
 * path then takes unchanged.
 */
static int unit_exit(struct be_mvp_hart_page *page,
		     struct be_mvp_exit *record)
{
	static const struct be_mvp_unit_window window = {
		BE_MVP_UNIT_CONFIG_GPA, BE_MVP_UNIT_CONFIG_BYTES,
		BE_MVP_I32_DEVICE_ID, 0U, BE_MVP_UNIT_FILE_GPA,
	};
	static const struct be_mvp_unit_mask masks[] =
		BE_MVP_I32_MASKS_INITIALIZER;
	struct be_mvp_unit_owner *unit = unit_owner(page);
	struct be_mvp_unit_access access;
	be_u64 copy = BE_MVP_G1_HART_MAILBOX_HPA + BE_MVP_UNIT_COPY_OFFSET;
	be_u64 host = BE_MVP_G1_HART_MAILBOX_HPA + BE_MVP_UNIT_HOST_COPY_OFFSET;
	be_u64 answer;

	switch (be_mvp_unit_decode(record, &window, &access)) {
	case BE_MVP_UNIT_ACCESS_CONFIG:
		answer = be_mvp_unit_config(&access, &record->frame,
					    (be_u32 *)(void *)copy,
					    (const be_u32 *)(void *)host, masks,
					    sizeof(masks) / sizeof(masks[0]));
		if (answer == 0U)
			return 0;
		unit->configs[answer - 1U] += 1U;
		return 1;
	case BE_MVP_UNIT_ACCESS_FILE:
		answer = be_mvp_unit_file_identity(&access, &record->frame);
		if (answer == 0U)
			return 0;
		(void)be_mvp_exec_unit_file(BE_MVP_I32_EIP0 +
					    2U * (answer / 64U),
					    BE_U64_C(1) << (answer % 64U), 0U);
		unit->files += 1U;
		return 1;
	default:
		return 0;
	}
}
#endif

#if !defined(BE_MVP_PROBE_IMAGE) && BE_MVP_RUN_ACCEPT_MGMT
static void wait_tick(struct be_mvp_hart_page *page,
		      const struct be_mvp_exit *record, be_u64 *answered)
{
	int unexpected_ipi;

	(void)wait_tick_raw(answered, &unexpected_ipi);
	if (unexpected_ipi != 0)
		exit_fail(page, record, BE_MVP_CLASS_INTERRUPT);
}
#endif

void be_mvp_hart_terminal(struct be_mvp_exit *record,
			  enum be_mvp_class failure)
{
	struct be_mvp_hart_page *page =
		hart_page((be_u64)(void *)record - BE_MVP_BLOCK_SAVED_OFFSET);

	if (page == (struct be_mvp_hart_page *)0)
		be_mvp_exec_park();
	exit_fail(page, record, failure);
}

#if defined(BE_MVP_PROBE_IMAGE)
/* In the probe images, the probe handler serves the VS probe stub. */
void be_mvp_dispatch(struct be_mvp_exit *record)
{
	struct be_mvp_hart_page *page =
		hart_page((be_u64)(void *)record - BE_MVP_BLOCK_SAVED_OFFSET);

	if (page == (struct be_mvp_hart_page *)0)
		be_mvp_exec_park();
	be_mvp_probe_exit(page, record);
}
#else
/* The VS domain's bytes, as LINE records found at hart 0's next tick. */
static void console(struct be_mvp_hart_page *page,
		    const struct be_mvp_exit *record, const be_u8 *bytes,
		    be_u64 length)
{
	be_u64 posted = be_mvp_console_feed(&page->page.state, &page->outbound,
					    bytes, length,
					    be_mvp_exec_read_time());

	if (posted == BE_MVP_CONSOLE_INVALID || posted == BE_MVP_CONSOLE_FULL)
		exit_fail(page, record, BE_MVP_CLASS_CONSOLE);
	if (posted == 0U)
		return;
	if (!publish(page))
		exit_fail(page, record, BE_MVP_CLASS_RING);
}

#if defined(BE_MVP_IO_TEST_FEED)
/* FEED's line, posted as mvp-sbi.c's post_line() posts one: a FAIL's room
 * kept behind it; then the buffer empty. */
static void feed_post(struct be_mvp_hart_page *page,
		      const struct be_mvp_exit *record, be_u64 now)
{
	struct be_mvp_state *state = &page->page.state;
	struct be_mvp_ring *ring = &page->outbound;
	be_u64 used = ring->cursor - be_mvp_ring_taken(ring);
	be_u64 bytes = be_mvp_ring_record_bytes(state->console.length);

	if (used > ring->capacity || bytes > ring->capacity - used ||
	    BE_MVP_FAILURE_ROOM_BYTES > ring->capacity - used - bytes ||
	    !be_mvp_ring_post(ring, BE_MVP_RECORD_LINE, now,
			      (const be_u8 *)state->console.text,
			      state->console.length))
		exit_fail(page, record, BE_MVP_CLASS_CONSOLE);
	state->console.length = 0U;
	++state->counts.lines;
}

/*
 * FEED (mvp-io-test.h): the owner's DBCN write by be_mvp_console_feed()'s
 * rules, but each byte loaded twice, FEED_TICKS apart: the first load
 * checked, the second stored for a byte that the check passed.
 */
static void feed(struct be_mvp_hart_page *page,
		 const struct be_mvp_exit *record,
		 const volatile be_u8 *source, be_u64 length)
{
	struct be_mvp_state *state = &page->page.state;
	be_u8 checked[BE_MVP_DBCN_MAX_BYTES];
	be_u64 index, now = be_mvp_exec_read_time(), posted = 0U;

	if (state->phase != BE_MVP_PHASE_RUNNING ||
	    state->console.length > BE_MVP_CONSOLE_LINE_BYTES)
		exit_fail(page, record, BE_MVP_CLASS_CONSOLE);
	for (index = 0U; index < length; ++index)
		checked[index] = source[index];
	while (be_mvp_exec_read_time() - now < BE_MVP_IO_T_FEED_TICKS)
		;
	now = be_mvp_exec_read_time();
	for (index = 0U; index < length; ++index) {
		if (checked[index] == (be_u8)'\r')
			continue;
		if (checked[index] == (be_u8)'\n' ||
		    state->console.length == BE_MVP_CONSOLE_LINE_BYTES) {
			feed_post(page, record, now);
			++posted;
			if (checked[index] == (be_u8)'\n')
				continue;
		}
		state->console.text[state->console.length++] =
			checked[index] >= 0x20U && checked[index] <= 0x7eU ?
			(char)source[index] : '?';
	}
	if (posted != 0U && !publish(page))
		exit_fail(page, record, BE_MVP_CLASS_RING);
}
#endif

/* Copy DBCN bytes from the domain's window; firmware never sees them. */
static void console_write(struct be_mvp_hart_page *page,
			  const struct be_mvp_exit *record,
			  const struct be_mvp_result *result)
{
	const volatile be_u8 *source =
		(const volatile be_u8 *)(void *)result->source_pa;
	be_u8 bytes[BE_MVP_DBCN_MAX_BYTES];
	be_u64 index;

	if (result->length > BE_MVP_DBCN_MAX_BYTES)
		exit_fail(page, record, BE_MVP_CLASS_CONSOLE);
#if defined(BE_MVP_IO_TEST_FEED)
	if (page->published->desc.domain == BE_MVP_UNIT_OWNER_DOMAIN) {
		feed(page, record, source, result->length);
		return;
	}
#endif
	for (index = 0U; index < result->length; ++index)
		bytes[index] = source[index];
	console(page, record, bytes, result->length);
}

/*
 * A granted DBCN read (planning/mvp-m7-plan.md, D-1), after
 * be_mvp_handle_exit() checked a2 and the guest's whole buffer inside the
 * window (the write-authority rule): the hart's staged input, then INPUT
 * records from its input ring, copied through the window's HS physical
 * address, at most the result's length, min(a0, 256); the count becomes
 * the guest's a1. The reader's fences, as for the inbound ring; no record
 * posted, no IPI. A malformed ring or record fails the hart as ring.
 */
static void console_read(struct be_mvp_hart_page *page,
			 const struct be_mvp_exit *record,
			 struct be_mvp_result *result)
{
	be_u64 copied;

	(void)be_mvp_ring_acquire(&page->input);
	/* Reader: the head, then the records it admits. */
	be_mvp_exec_fence_r_r();
	copied = be_mvp_input_serve(&page->stage, &page->input,
				    (be_u8 *)(void *)result->target_pa,
				    result->length);
	if (copied == BE_MVP_INPUT_FAILED)
		exit_fail(page, record, BE_MVP_CLASS_RING);
	/* Reader: every copy out before the tail that frees the bytes. */
	be_mvp_exec_fence_r_w();
	if (!be_mvp_ring_release(&page->input))
		exit_fail(page, record, BE_MVP_CLASS_RING);
	result->value = copied;
}

#if defined(BE_MVP_RESTART)
/*
 * restart (planning/mvp-m18-design.md, 4.7): the raise that a NOTIFY or a
 * RESUME owes, made on the way back to the guest, once the hart runs and
 * waits for no answer (so that it never waits in HS with its doorbell
 * pending): hvip's VSSIP set, which its readback must hold.
 */
static void doorbell_raise(struct be_mvp_hart_page *page)
{
	struct be_mvp_state *state = &page->page.state;
	be_u64 value;

	if (state->raise == 0U || state->phase != BE_MVP_PHASE_RUNNING ||
	    state->awaiting != 0U)
		return;
	state->raise = 0U;
	value = be_mvp_exec_doorbell_raise();
	if ((value & BE_MVP_RESTART_VSSI) == 0U)
		register_fail(page, BE_MVP_CLASS_CONTROLS,
			      BE_MVP_REGISTER_RESTART + BE_MVP_RESTART_RAISE,
			      BE_MVP_RESTART_VSSI, value);
}
#endif

#if BE_MVP_RUN_ACCEPT_MGMT
/*
 * The inbound ring read in HS, outside an exit (be_mvp_wait_serve()), with
 * the reader's fences: a waiting hart's PING and MGMT_RESULT, a paused
 * VS-domain hart's TERMINATE; then any answer published.
 */
static void wait_serve(struct be_mvp_hart_page *page,
		       const struct be_mvp_exit *record)
{
	be_u64 posted = 0U;
	be_u64 received;
	be_u64 answered;
	int served;

	(void)be_mvp_ring_acquire(&page->inbound);
	/* Reader: the head, then the records it admits; the receipt is
	 * read after both. */
	be_mvp_exec_fence_r_r();
#if defined(BE_MVP_IO_SERVICE)
	unit_peek(page);
#endif
	received = be_mvp_exec_read_time();
	answered = be_mvp_exec_read_time();
	served = be_mvp_wait_serve(&page->page.state, &page->inbound,
				   &page->outbound, received, answered, &posted);
	if (!served)
		exit_fail(page, record, page->page.state.failure);
	/* Reader: every copy out before the tail that frees the bytes. */
	be_mvp_exec_fence_r_w();
	if (!be_mvp_ring_release(&page->inbound) ||
	    (posted != 0U && !publish(page)))
		exit_fail(page, record, BE_MVP_CLASS_RING);
#if defined(BE_MVP_RESTART)
	/* restart (planning/mvp-m18-design.md, 4.2): the record's handoff,
	 * after the release and the publication, from the management wait
	 * and from the parked loop alike. */
	if (page->page.state.phase == BE_MVP_PHASE_RESTARTING)
		be_mvp_restart(page);
	doorbell_raise(page);
#endif
}

/*
 * A paused or terminated VS domain (planning/mvp-m2-plan.md, Q4 and Q15):
 * guest's state stays in the saved page, never restored. The hart waits in
 * HS for each tick and reads its inbound ring: a paused hart
 * takes a TERMINATE, answered with TERMINATED, and parks on as terminated;
 * any other record, or any record once terminated, fails the hart as tick;
 * a wake that finds the ring empty waits again.
 */
#if defined(BE_MVP_RESTART)
/* restart's images (planning/mvp-m18-design.md, 4.4): a paused hart that
 * takes a RESUME returns, and its caller resumes the guest from the saved
 * frame, nothing cleared. */
static void parked(struct be_mvp_hart_page *page,
		   const struct be_mvp_exit *record);
#else
static void parked(struct be_mvp_hart_page *page,
		   const struct be_mvp_exit *record) __attribute__((noreturn, noinline));
#endif
static void parked(struct be_mvp_hart_page *page,
		   const struct be_mvp_exit *record)
{
	for (;;) {
		be_u64 answered;

		wait_tick(page, record, &answered);
		wait_serve(page, record);
#if defined(BE_MVP_RESTART)
		if (page->page.state.phase == BE_MVP_PHASE_RUNNING)
			return;
#endif
	}
}
#endif

#if defined(BE_MVP_REMAP)
/*
 * remap (M16; planning/mvp-m16-design.md, 4.4 to 4.7): each VS domain's
 * extent (mvp-scenario.h), { 0, 0 } for a VS domain with one G-stage root.
 * Its first page is the VS domain's states page, which hart 0 wrote before
 * the barrier, and which the hart's physical access profile holds
 * read-only: for each declared state, its G-stage root's hgatp and walked
 * leaves. The table's linkage is external, as no other constant of this
 * object's is: Clang emits a local constant whose address nothing compares
 * in a mergeable section, which the linker joins to another object's of
 * the same output section, the control role's constants among them.
 */
const struct be_mvp_remap_extent be_mvp_remap_extents[BE_MVP_DOMAINS] =
	BE_MVP_SCENARIO_EXTENT_INITIALIZER;

/* The hart's private words (4.4): the state in force, the last served. */
static struct be_mvp_remap_private *remap_private(struct be_mvp_hart_page *page)
{
	return (struct be_mvp_remap_private *)(void *)((be_u64)(void *)page +
		BE_MVP_REMAP_PRIVATE_OFFSET);
}

/* The hart's VS domain's states page; none for one G-stage root. */
static const struct be_mvp_remap_states *
remap_states_page(const struct be_mvp_hart_page *page)
{
	const struct be_mvp_remap_extent *extent =
		&be_mvp_remap_extents[page->published->desc.domain];

	if (extent->bytes == 0U)
		return (const struct be_mvp_remap_states *)0;
	return (const struct be_mvp_remap_states *)(const void *)extent->hpa;
}

/*
 * The slot of the state in force (4.7): the leaves that the denial decision
 * reads and the hgatp that the resume tail compares. None for a VS domain
 * with one G-stage root, whose published copies are its one state's. The
 * private word holds only an index that the hart installed, so a refused
 * slot is a defect, and fails the hart.
 */
static const struct be_mvp_remap_slot *remap_slot(struct be_mvp_hart_page *page)
{
	const struct be_mvp_remap_states *states = remap_states_page(page);
	const struct be_mvp_remap_slot *slot;

	if (states == (const struct be_mvp_remap_states *)0)
		return (const struct be_mvp_remap_slot *)0;
	slot = be_mvp_remap_slot(states, remap_private(page)->state);
	if (slot == (const struct be_mvp_remap_slot *)0)
		register_fail(page, BE_MVP_CLASS_GSTAGE, BE_MVP_REGISTER_HGATP,
			      0U, remap_private(page)->state);
	return slot;
}

static const struct be_mvp_gstage_leaves *
remap_leaves(struct be_mvp_hart_page *page)
{
	const struct be_mvp_remap_slot *slot = remap_slot(page);

#if defined(BE_MVP_REMAP_TEST_STALE_LEAVES)
	/* A control's seeded defect (5.3): the state at boot's leaves. */
	return &page->published->leaves;
#endif
	return slot != (const struct be_mvp_remap_slot *)0 ? &slot->leaves :
	       &page->published->leaves;
}

static be_u64 remap_hgatp(struct be_mvp_hart_page *page)
{
	const struct be_mvp_remap_slot *slot = remap_slot(page);

#if defined(BE_MVP_REMAP_TEST_NO_RESUME_CHECK)
	/* A control's seeded defect (5.3): once the hart has served, the
	 * value that its install returned, which its own record holds. */
	if (remap_private(page)->served != 0U)
		return ((const volatile struct be_mvp_remap_record *)(void *)
			(page->published->desc.hart_mailbox +
			 BE_MVP_REMAP_RECORD_OFFSET))->hgatp;
#endif
	return slot != (const struct be_mvp_remap_slot *)0 ? slot->hgatp :
	       page->published->desc.hgatp;
}

#if defined(BE_MVP_REMAP_TEST_FORM)
/* A control's form of the install (4.6, 5.3): the GPA of page 0's leaf in
 * the state before, or, where that state maps no page, in the state asked. */
static be_u64 remap_form_gpa(struct be_mvp_hart_page *page,
			     const struct be_mvp_remap_slot *slot)
{
	be_u64 gpa = remap_leaves(page)->page[0].gpa;

	return gpa != 0U ? gpa : slot->leaves.page[0].gpa;
}
#endif

/*
 * A request out of protocol (4.5, step 2; 4.8): a number below the last
 * served, no states page, or a state that the page does not declare. The
 * hart fails at its tick, with neither an install nor a record.
 */
static void remap_refuse(struct be_mvp_hart_page *page, be_u64 index,
			 be_u64 number, be_u64 served,
			 const struct be_mvp_remap_states *states)
	__attribute__((noreturn));
static void remap_refuse(struct be_mvp_hart_page *page, be_u64 index,
			 be_u64 number, be_u64 served,
			 const struct be_mvp_remap_states *states)
{
	be_u64 detail[BE_MVP_REMAP_DETAIL_WORDS] = {
		index, number, served,
		states == (const struct be_mvp_remap_states *)0 ? 0U :
		states->count,
	};

	hart_fail(page, BE_MVP_CLASS_TICK, detail, BE_MVP_REMAP_DETAIL_WORDS);
}

/*
 * A changed hart's step, at its tick (4.5), after its inbound ring is
 * served and every record that it posted is published: (1) the request's
 * number, loaded once, is the last served: nothing to do; else, after a
 * fence rw, rw, the requested state, loaded once; (2) a request out of
 * protocol fails the hart; (3) the state's G-stage root installed, fenced,
 * and read back, by the install's second call site; (4) the private words;
 * (5) the record's state, hgatp, and the hart's own published position,
 * then a fence rw, rw, the record's number, and a fence w, w (in one
 * control's image, the state after the fence: below). Hart 0 takes the
 * record; the hart reads no word of hart 0's but the request.
 */
void be_mvp_remap_serve(struct be_mvp_hart_page *page)
{
	const volatile struct be_mvp_remap_request *request =
		(const volatile struct be_mvp_remap_request *)(void *)
		(page->published->desc.control_mailbox +
		 BE_MVP_REMAP_REQUEST_OFFSET);
	volatile struct be_mvp_remap_record *record =
		(volatile struct be_mvp_remap_record *)(void *)
		(page->published->desc.hart_mailbox +
		 BE_MVP_REMAP_RECORD_OFFSET);
	struct be_mvp_remap_private *own = remap_private(page);
	const struct be_mvp_remap_states *states = remap_states_page(page);
	const struct be_mvp_remap_slot *slot =
		(const struct be_mvp_remap_slot *)0;
	be_u64 number = request->number;
	be_u64 index;
	be_u64 value;
#if defined(BE_MVP_REMAP_TEST_RECORD_EARLIER)
	be_u64 last = own->served;
#endif

	/* Under BE_MVP_REMAP_TEST, each switch below is test code of 5.3,
	 * compiled into remap's test images alone. */
#if defined(BE_MVP_REMAP_TEST_NO_SERVE)
	return;
#endif
	if (number == own->served)
		return;
	be_mvp_exec_fence_rw_rw();
	index = request->state;
#if defined(BE_MVP_REMAP_TEST_NO_REQUEST_CHECK)
	if (states != (const struct be_mvp_remap_states *)0)
#else
	if (number > own->served &&
	    states != (const struct be_mvp_remap_states *)0 &&
	    index < states->count)
#endif
#if defined(BE_MVP_REMAP_TEST_NO_SLOT_CHECK)
		slot = (const struct be_mvp_remap_slot *)(const void *)
		       ((be_u64)(const void *)states +
			BE_MVP_REMAP_SLOT_OFFSET +
			index * BE_MVP_REMAP_SLOT_BYTES);
#else
		slot = be_mvp_remap_slot(states, index);
#endif
	if (slot == (const struct be_mvp_remap_slot *)0)
		remap_refuse(page, index, number, own->served, states);
#if defined(BE_MVP_REMAP_TEST_RECORD_NO_INSTALL)
	if (page->published->desc.domain == 0U)
		value = slot->hgatp;
	else
#endif
#if defined(BE_MVP_REMAP_TEST_FORM)
	value = be_mvp_exec_remap_install_form(slot->hgatp,
					      remap_form_gpa(page, slot) >> 2);
#else
	value = be_mvp_exec_install_hgatp(slot->hgatp);
#endif
#if !defined(BE_MVP_REMAP_TEST_NO_INSTALL_CHECK)
	if (value != slot->hgatp)
		register_fail(page, BE_MVP_CLASS_GSTAGE, BE_MVP_REGISTER_HGATP,
			      slot->hgatp, value);
#endif
#if defined(BE_MVP_REMAP_TEST_RECORD_NO_INSTALL)
	if (page->published->desc.domain != 0U)
#endif
	own->state = index;
	own->served = number;
#if !defined(BE_MVP_REMAP_TEST_NO_TAKE_NUMBER_CHECK)
	record->state = index;
#endif
	record->hgatp = value;
#if defined(BE_MVP_REMAP_TEST_POSITION_BELOW)
	record->position = 0U;
#elif defined(BE_MVP_REMAP_TEST_POSITION_BEYOND)
	record->position = be_mvp_ring_published(&page->outbound) +
			   page->outbound.capacity + BE_MVP_RECORD_ALIGN;
#elif defined(BE_MVP_REMAP_TEST_POSITION_UNALIGNED)
	record->position = be_mvp_ring_published(&page->outbound) + 1U;
#else
	record->position = be_mvp_ring_published(&page->outbound);
#endif
	be_mvp_exec_fence_rw_rw();
#if defined(BE_MVP_REMAP_TEST_NO_TAKE_NUMBER_CHECK)
	/* The control of a record for another request: hart 0 takes the
	 * record once its state is the one asked (remap_look(), in
	 * mvp-runtime.c), so in this image alone the state is written after
	 * the fence, and hart 0 reads no word of a record still being
	 * written. */
	record->state = index;
#endif
#if defined(BE_MVP_REMAP_TEST_RECORD_EARLIER)
	if (page->published->desc.domain == 1U && last != 0U)
		number = last;
#endif
	record->number = number;
	be_mvp_exec_fence_w_w();
}
#endif

/*
 * The guest-level tick: re-arm first, read the inbound ring, answer each
 * PING with a PONG, and in an image that accepts management answer PAUSE
 * or TERMINATE with PAUSED or TERMINATED. An empty ring is normal.
 */
#if defined(BE_MVP_IO_TEST_DRIVE_PAUSED)
static void drive(void);
#endif
static void tick(struct be_mvp_hart_page *page,
		 const struct be_mvp_exit *record)
{
	be_u64 posted = 0U;
	be_u64 now;

	(void)be_mvp_exec_rearm_tick();
	(void)be_mvp_ring_acquire(&page->inbound);
	/* Reader: the head, then the records it admits. */
	be_mvp_exec_fence_r_r();
#if defined(BE_MVP_IO_SERVICE)
	unit_peek(page);
#endif
	now = be_mvp_exec_read_time();
	if (!be_mvp_ipi_serve(&page->page.state, &page->inbound,
			      &page->outbound, record, now, &posted))
		exit_fail(page, record, page->page.state.failure);
	/* Reader: every copy out before the tail that frees the bytes. */
	be_mvp_exec_fence_r_w();
	if (!be_mvp_ring_release(&page->inbound) ||
	    (posted != 0U && !publish(page)))
		exit_fail(page, record, BE_MVP_CLASS_RING);
#if defined(BE_MVP_RESTART)
	/* restart (4.7): a raise owed, before the guest runs again. */
	doorbell_raise(page);
#endif
#if defined(BE_MVP_REMAP)
	/* remap (M16; planning/mvp-m16-design.md, 4.5): the hart's step. */
	be_mvp_remap_serve(page);
#endif
#if BE_MVP_RUN_ACCEPT_MGMT
#if defined(BE_MVP_IO_TEST_DRIVE_PAUSED)
	/* DRIVE_PAUSED (M15-3f): once, when the owner is paused and its
	 * stop is done, the drive and then the hook's table, before the
	 * hart parks for good. */
	if (page->page.state.phase == BE_MVP_PHASE_PAUSED &&
	    page->published->desc.domain == BE_MVP_UNIT_OWNER_DOMAIN &&
	    unit_owner(page)->stop == BE_MVP_UNIT_STOP_DONE) {
		drive();
		be_mvp_breach_hook((be_u64)(const void *)record -
				   BE_MVP_BLOCK_SAVED_OFFSET, 0U);
	}
#endif
	if (page->page.state.phase == BE_MVP_PHASE_PAUSED ||
	    page->page.state.phase == BE_MVP_PHASE_TERMINATED)
		parked(page, record);
#endif
}

/* The domain's shutdown: its partial line, SHUTDOWN, and the park. */
static void stopped(struct be_mvp_hart_page *page,
		    const struct be_mvp_exit *record) __attribute__((noreturn));
static void stopped(struct be_mvp_hart_page *page,
		    const struct be_mvp_exit *record)
{
	be_u64 now;
	be_u64 flushed;

#if defined(BE_MVP_IO_SERVICE)
	/* io-service (4.9): the unit stopped before the SHUTDOWN record. */
	unit_stop(page);
#endif
	now = be_mvp_exec_read_time();
	flushed = be_mvp_console_flush(&page->page.state, &page->outbound,
				       now);
	if (flushed == BE_MVP_CONSOLE_INVALID ||
	    flushed == BE_MVP_CONSOLE_FULL ||
	    !be_mvp_post_shutdown(&page->page.state, &page->outbound,
				  page->page.entered, now) ||
	    !publish(page))
		exit_fail(page, record, BE_MVP_CLASS_RING);
	be_mvp_exec_park();
}

#if BE_MVP_RUN_ACCEPT_MGMT
/*
 * A management call (planning/mvp-m2-plan.md, "The management extension"
 * and Q14), after be_mvp_handle_exit() counted it: MGMT_REQUEST posted,
 * published, and found by hart 0 at its next tick; then the wait in HS for
 * its MGMT_RESULT. At each VS-domain-hart tick the inbound ring is read; a
 * PING found meanwhile is answered with its PONG. The wait's 2^24-tick
 * window
 * restarts each time hart 0 takes a record from the hart's outbound ring
 * (be_mvp_ack_wait_step(), M1-B's), so it measures hart 0's progress, not
 * its latency behind a slow console; a window with neither progress nor
 * the answer fails the hart as mgmt. The answer becomes the result's a0,
 * which the dispatch writes into the frame before it resumes the guest
 * after the ecall.
 */
static void mgmt_call(struct be_mvp_hart_page *page,
		      const struct be_mvp_exit *record,
		      struct be_mvp_result *result)
{
	struct be_mvp_state *state = &page->page.state;
	struct be_mvp_ack_wait wait;
	enum be_mvp_ack_step step;

#if defined(BE_MVP_RESTART)
#if defined(BE_MVP_RESTART_SEEDED)
	/* Test code (planning/mvp-m18-design.md, 5.3, row 2): the state that
	 * a run's end might leave, seeded at the own reboot's start, before
	 * its request is posted. */
	if (BE_MVP_MGMT_IS_REBOOT(result->fid))
		be_mvp_exec_restart_seed();
#endif
#endif
	if (!be_mvp_post_mgmt_request(state, &page->outbound, result,
				      be_mvp_exec_read_time()) ||
	    !publish(page))
		exit_fail(page, record, BE_MVP_CLASS_RING);
	be_mvp_ack_wait_start(&wait, be_mvp_exec_read_time(),
			      be_mvp_ring_taken(&page->outbound));
	do {
		be_u64 answered;

		wait_tick(page, record, &answered);
		wait_serve(page, record);
		if (state->awaiting == 0U) {
			result->error = (long)state->answer;
			result->value = 0U;
			return;
		}
		step = be_mvp_ack_wait_step(&wait, answered,
			be_mvp_ring_taken(&page->outbound),
			be_mvp_ring_published(&page->outbound), 0);
	} while (step == BE_MVP_ACK_WAIT);
	exit_fail(page, record, BE_MVP_CLASS_MGMT);
}
#if defined(BE_MVP_RESTART)
#if defined(BE_MVP_RESTART_TEST_HOOK_FAKE) || \
	defined(BE_MVP_RESTART_TEST_HOOK_RUN) || \
	defined(BE_MVP_RESTART_TEST_HOOK_BITS)
/*
 * Test code (planning/mvp-m18-design.md, 5.3, row 16): a hostile VS-domain
 * hart, once, at its VS domain's first exit (be_mvp_dispatch()), through
 * the hart's own posts. HOOK_FAKE, VS domain 1's: a RESTARTED of run 2
 * with no RESTART before it, which hart 0 refuses (class ring). HOOK_RUN,
 * VS domain 0's: a notification request to VS domain 1, bit 0, whose run
 * word is 0, which hart 0 refuses (class run). HOOK_BITS, VS domain 0's:
 * two notification requests to VS domain 1, bit 40 and then bit 63, which
 * its binding does not name, each counted as a guest's call is and waited
 * for as the SBI path waits (mgmt_call()): hart 0 answers each
 * SBI_ERR_DENIED, in its audit lines, and the answers are dropped.
 */
static void restart_hook(struct be_mvp_hart_page *page,
			 const struct be_mvp_exit *record)
{
	struct be_mvp_state *state = &page->page.state;
#if defined(BE_MVP_RESTART_TEST_HOOK_FAKE)
	be_u64 stamps[BE_MVP_RESTART_STAMPS] = { 0U };
	int posted;
	if (state->domain != 1U)
		return;
	state->phase = BE_MVP_PHASE_RESTARTING;
	state->run += 1U;
	posted = be_mvp_post_restarted(state, &page->outbound, &state->counts,
				       page->page.entered, stamps,
				       page->page.entered,
				       be_mvp_exec_read_time());
	state->run -= 1U;
	state->phase = BE_MVP_PHASE_RUNNING;
	if (!posted || !publish(page))
		exit_fail(page, record, BE_MVP_CLASS_RING);
#else
	struct be_mvp_result hook = { .action = BE_MVP_ACTION_MGMT,
				      .fid = BE_MVP_SBI_MGMT_NOTIFY,
				      .target = 1U };
#if defined(BE_MVP_RESTART_TEST_HOOK_RUN)
	be_u64 run = state->run;
#endif
	if (state->domain != 0U)
		return;
#if defined(BE_MVP_RESTART_TEST_HOOK_RUN)
	hook.bits = 1U;
	state->counts.mgmt += 1U;
	state->run = 0U;
	mgmt_call(page, record, &hook);
	state->run = run;
#else
	hook.bits = BE_U64_C(1) << 40;
	state->counts.mgmt += 1U;
	mgmt_call(page, record, &hook);
	hook.bits = BE_U64_C(1) << 63;
	state->counts.mgmt += 1U;
	mgmt_call(page, record, &hook);
#endif
#endif
}
#endif
#endif
#endif

#if BE_MVP_RUN_ACCEPT_DENIAL
/*
 * An accepted denial (planning/mvp-m1-plan.md, "The denial path"), in the
 * plan's order, after be_mvp_handle_exit() counted the exit and the denial:
 * the injection helper writes vscause, vstval, vsepc, and vsstatus and
 * reads each back, and every readback must equal its value (else controls,
 * with a register DETAIL); one DENIAL record is posted and published for
 * hart 0's next tick (else ring, by M0's fallback path); then
 * the frame's sepc becomes the guest's trap vector and the saved SPVP VS,
 * so that M0's resume tail enters VS mode there. No hgatp write, no fence
 * beyond the publish, no lock, and no other hart's block.
 */
static void deny(struct be_mvp_hart_page *page, struct be_mvp_exit *record,
		 const struct be_mvp_denial *denial)
{
	be_u64 written[BE_MVP_INJECT_WORDS];
	be_u64 readback[BE_MVP_INJECT_WORDS];
	be_u32 index;

	be_mvp_inject_words(denial, written);
	be_mvp_exec_inject(written[BE_MVP_INJECT_VSCAUSE],
			   written[BE_MVP_INJECT_VSTVAL],
			   written[BE_MVP_INJECT_VSEPC],
			   written[BE_MVP_INJECT_VSSTATUS], readback);
	index = be_mvp_inject_mismatch(written, readback);
	if (index != BE_MVP_INJECT_WORDS)
		register_fail(page, BE_MVP_CLASS_CONTROLS,
			      BE_MVP_REGISTER_VCSR + be_mvp_inject_vcsr(index),
			      written[index], readback[index]);
	if (!be_mvp_post_denial(&page->page.state, &page->outbound, denial,
				be_mvp_exec_read_time()) ||
	    !publish(page))
		exit_fail(page, record, BE_MVP_CLASS_RING);
	record->frame.sepc = denial->resume_pc;
	record->hstatus |= BE_MVP_HSTATUS_SPVP;
}
#endif

#if defined(BE_MVP_IO_TEST_DRIVE_READ) || defined(BE_MVP_IO_TEST_DRIVE) || \
	defined(BE_MVP_IO_TEST_DRIVE_PAUSED)
/*
 * DRIVE_READ, DRIVE, DRIVE_PAUSED (M15-3f, mvp-io-test.h): the owner's
 * hart drives the function itself, once: copies of the seed's helpers
 * (mvp-io-test.c's lie in hart 0's boot text).
 */
static void drive_w32(be_u64 address, be_u64 value)
{
	*(volatile be_u32 *)(void *)address = (be_u32)value;
}

/* Waits, bounded, until the word at @address under @mask reads @want;
 * returns 1 when the bound passes. */
static int drive_wait(be_u64 address, be_u32 mask, be_u32 want)
{
	be_u64 begin = be_mvp_exec_read_time();

	while ((*(volatile be_u32 *)(void *)address & mask) != want)
		if (be_mvp_exec_read_time() - begin > BE_MVP_IO_T_SEED_TICKS)
			return 1;
	return 0;
}

/* One command into slot @slot of the submission queue at @queue, its
 * doorbell @bell rung, then its completion in the same slot of the
 * completion queue a page above, waited on (each queue's first pass). */
static int drive_command(be_u64 queue, be_u64 bell, be_u32 slot,
			 be_u32 opcode, be_u32 nsid, be_u64 page, be_u32 dw10,
			 be_u32 dw11)
{
	be_u64 entry = queue + 64U * slot;
	be_u64 index;

	for (index = 0U; index < 16U; ++index)
		drive_w32(entry + 4U * index, 0U);
	drive_w32(entry, opcode | slot << 16);
	drive_w32(entry + 4U, nsid);
	drive_w32(entry + 24U, page & 0xffffffffU);
	drive_w32(entry + 28U, page >> 32);
	drive_w32(entry + 40U, dw10);
	drive_w32(entry + 44U, dw11);
	be_mvp_exec_fence_w_o();
	drive_w32(BE_MVP_UNIT_BAR_GPA + bell, slot + 1U);
	return drive_wait(queue + 0x1000U + 16U * slot + 12U, 0x10000U,
			  0x10000U);
}
#endif

#if defined(BE_MVP_IO_TEST_DRIVE_READ)
/* The admin queues at DRIVE_HPA, one I/O queue pair above them (no
 * interrupt), then the Read. */
static void drive_read(void)
{
	be_u64 admin = BE_MVP_IO_T_DRIVE_HPA, io = admin + 0x2000U;
	be_u64 bar = BE_MVP_UNIT_BAR_GPA;
	be_u32 size = (BE_MVP_IO_T_DRIVE_ENTRIES - 1U) << 16;
	be_u64 index;

	for (index = 0U; index < 0x4000U; index += 4U)
		drive_w32(admin + index, 0U);
	if (drive_wait(bar + BE_MVP_I32_CSTS_OFFSET, 1U, 0U))
		return;
	drive_w32(bar + BE_MVP_IO_T_NVME_AQA, size | (size >> 16));
	drive_w32(bar + BE_MVP_IO_T_NVME_ASQ, admin & 0xffffffffU);
	drive_w32(bar + BE_MVP_IO_T_NVME_ASQ + 4U, admin >> 32);
	drive_w32(bar + BE_MVP_IO_T_NVME_ACQ, (admin + 0x1000U) & 0xffffffffU);
	drive_w32(bar + BE_MVP_IO_T_NVME_ACQ + 4U, (admin + 0x1000U) >> 32);
	drive_w32(bar + BE_MVP_I32_CC_OFFSET, BE_MVP_IO_T_SEED_CC);
	if (drive_wait(bar + BE_MVP_I32_CSTS_OFFSET, 1U, 1U) ||
	    drive_command(admin, BE_MVP_IO_T_NVME_SQ0TDBL, 0U,
			  BE_MVP_IO_T_NVME_IOCQ, 0U, io + 0x1000U, size | 1U,
			  1U) ||
	    drive_command(admin, BE_MVP_IO_T_NVME_SQ0TDBL, 1U,
			  BE_MVP_IO_T_NVME_IOSQ, 0U, io, size | 1U,
			  1U << 16 | 1U))
		return;
	(void)drive_command(io, BE_MVP_IO_T_NVME_SQ1TDBL, 0U,
			    BE_MVP_IO_T_NVME_READ, 1U,
			    BE_MVP_IO_T_DRIVE_TARGET, BE_MVP_IO_T_DRIVE_BLOCK,
			    0U);
}
#endif

#if defined(BE_MVP_IO_TEST_DRIVE) || defined(BE_MVP_IO_TEST_DRIVE_PAUSED)
/* MSI-X entry @vector at @file by host address, its identity @vector,
 * unmasked last. */
static void drive_entry(be_u64 vector, be_u64 file)
{
	be_u64 entry = BE_MVP_UNIT_BAR_GPA + BE_MVP_I32_TABLE_OFFSET +
		       vector * BE_MVP_I32_ENTRY_BYTES;

	drive_w32(entry, file & 0xffffffffU);
	drive_w32(entry + 4U, file >> 32);
	drive_w32(entry + 8U, vector);
	drive_w32(entry + BE_MVP_I32_VECTOR_CONTROL, 0U);
}

/*
 * The drive (mvp-io-test.h): the admin queues at DRIVE_HPA; the MSI-X
 * entries; the controller enabled; pair n's completion and submission
 * queues, the completion queue a page above; DRIVE_FIRST's transfers on
 * pair 1; a Flush on each of pairs 2 to 5; DRIVE_LAST's on pair 1. A
 * command not completed within SEED_TICKS ends the drive.
 */
static void drive(void)
{
	be_u64 admin = BE_MVP_IO_T_DRIVE_HPA, bar = BE_MVP_UNIT_BAR_GPA;
	be_u64 io = admin + 0x2000U;
	be_u32 size = (BE_MVP_IO_T_DRIVE_SIZE - 1U) << 16;
	be_u32 slot = 0U, pair;
	be_u64 index;

	for (index = 0U; index < 0x2000U * (BE_MVP_IO_T_DRIVE_PAIRS + 1U);
	     index += 4U)
		drive_w32(admin + index, 0U);
	if (drive_wait(bar + BE_MVP_I32_CSTS_OFFSET, 1U, 0U))
		return;
	drive_w32(bar + BE_MVP_IO_T_NVME_AQA, size | (size >> 16));
	drive_w32(bar + BE_MVP_IO_T_NVME_ASQ, admin & 0xffffffffU);
	drive_w32(bar + BE_MVP_IO_T_NVME_ASQ + 4U, admin >> 32);
	drive_w32(bar + BE_MVP_IO_T_NVME_ACQ, (admin + 0x1000U) & 0xffffffffU);
	drive_w32(bar + BE_MVP_IO_T_NVME_ACQ + 4U, (admin + 0x1000U) >> 32);
#define DRIVE_ENTRY(vector, file) drive_entry((vector), (file));
	BE_MVP_IO_T_DRIVE_FILES(DRIVE_ENTRY)
#undef DRIVE_ENTRY
	drive_w32(bar + BE_MVP_I32_CC_OFFSET, BE_MVP_IO_T_SEED_CC);
	if (drive_wait(bar + BE_MVP_I32_CSTS_OFFSET, 1U, 1U))
		return;
	for (pair = 1U; pair <= BE_MVP_IO_T_DRIVE_PAIRS; ++pair)
		if (drive_command(admin, BE_MVP_IO_T_NVME_SQ0TDBL,
				  2U * pair - 2U, BE_MVP_IO_T_NVME_IOCQ, 0U,
				  admin + 0x2000U * pair + 0x1000U,
				  size | pair, pair == 1U ? 1U :
				  (pair - 1U) << 16 | 3U) ||
		    drive_command(admin, BE_MVP_IO_T_NVME_SQ0TDBL,
				  2U * pair - 1U, BE_MVP_IO_T_NVME_IOSQ, 0U,
				  admin + 0x2000U * pair, size | pair,
				  pair << 16 | 1U))
			return;
#define DRIVE_TRANSFER(command, block, at) \
	if (drive_command(io, BE_MVP_IO_T_NVME_SQ1TDBL, slot++, \
			  BE_MVP_IO_T_NVME_##command, 1U, (at), (block), 0U)) \
		return;
	BE_MVP_IO_T_DRIVE_FIRST(DRIVE_TRANSFER)
	for (pair = 2U; pair <= BE_MVP_IO_T_DRIVE_PAIRS; ++pair)
		if (drive_command(admin + 0x2000U * pair,
				  BE_MVP_IO_T_NVME_SQ0TDBL + 8U * pair, 0U,
				  BE_MVP_IO_T_NVME_FLUSH, 1U, 0U, 0U, 0U))
			return;
	BE_MVP_IO_T_DRIVE_LAST(DRIVE_TRANSFER)
#undef DRIVE_TRANSFER
}
#endif

void be_mvp_dispatch(struct be_mvp_exit *record)
{
	struct be_mvp_hart_page *page =
		hart_page((be_u64)(void *)record - BE_MVP_BLOCK_SAVED_OFFSET);
	struct be_mvp_result result;

	if (page == (struct be_mvp_hart_page *)0)
		be_mvp_exec_park();
#if defined(BE_MVP_BREACH_DOMAIN) && !defined(BE_MVP_IO_TEST_HOOK_LATE) && \
	!defined(BE_MVP_IO_TEST_DRIVE) && !defined(BE_MVP_IO_TEST_DRIVE_PAUSED)
	/* M11-7's hostile-monitor hook, a VS-domain breach image alone: at
	 * the hooked VS domain's first exit, before the leaf counts it. A
	 * tick is never an exit (the leaf counts it apart, M11-4), so it is
	 * skipped: the leaf's own test of one. */
	if (record->frame.reserved != 0U ||
	    (record->hstatus & BE_MVP_HSTATUS_SPV) == 0U ||
	    record->frame.scause != BE_MVP_SCAUSE_SUPERVISOR_TIMER)
		be_mvp_breach_hook((be_u64)(void *)record -
				   BE_MVP_BLOCK_SAVED_OFFSET,
				   page->page.state.counts.exits);
#endif
#if defined(BE_MVP_IO_TEST_DRIVE_READ)
	/* DRIVE_READ: once, at the owner's first exit, after the hook's
	 * table, ticks skipped as the hook skips them. */
	if ((record->frame.reserved != 0U ||
	     (record->hstatus & BE_MVP_HSTATUS_SPV) == 0U ||
	     record->frame.scause != BE_MVP_SCAUSE_SUPERVISOR_TIMER) &&
	    page->page.state.counts.exits == 0U &&
	    (be_u64)(void *)record - BE_MVP_BLOCK_SAVED_OFFSET ==
	    BE_MVP_G1_BLOCK_HPA)
		drive_read();
#endif
#if defined(BE_MVP_IO_TEST_DRIVE)
	/* DRIVE: once, at the owner's first exit, the drive and then the
	 * hook's table, in place of M11's site; ticks skipped as there. */
	if ((record->frame.reserved != 0U ||
	     (record->hstatus & BE_MVP_HSTATUS_SPV) == 0U ||
	     record->frame.scause != BE_MVP_SCAUSE_SUPERVISOR_TIMER) &&
	    page->page.state.counts.exits == 0U &&
	    (be_u64)(void *)record - BE_MVP_BLOCK_SAVED_OFFSET ==
	    BE_MVP_G1_BLOCK_HPA) {
		drive();
		be_mvp_breach_hook(BE_MVP_G1_BLOCK_HPA, 0U);
	}
#endif
#if defined(BE_MVP_RESTART)
#if defined(BE_MVP_RESTART_TEST_HOOK_FAKE) || \
	defined(BE_MVP_RESTART_TEST_HOOK_RUN) || \
	defined(BE_MVP_RESTART_TEST_HOOK_BITS)
	/* Row 16's VS-domain hooks (restart_hook()): once, at the hooked VS
	 * domain's first exit, ticks skipped as M11's hook skips them. */
	if ((record->frame.reserved != 0U ||
	     (record->hstatus & BE_MVP_HSTATUS_SPV) == 0U ||
	     record->frame.scause != BE_MVP_SCAUSE_SUPERVISOR_TIMER) &&
	    page->page.state.counts.exits == 0U)
		restart_hook(page, record);
#endif
#endif
#if defined(BE_MVP_IO_SERVICE)
	/* io-service (4.7, 4.8): the owner's hart's configuration accesses
	 * and file stores, answered and resumed here; every other exit takes
	 * the accepted path unchanged. */
	if (page->published->desc.domain == BE_MVP_UNIT_OWNER_DOMAIN &&
	    unit_exit(page, record))
		be_mvp_exec_resume(record, page->published->desc.hgatp,
				   page->page.controls.hedeleg);
#endif
#if defined(BE_MVP_IO_TEST_MONFILE)
	/* MONFILE (M15-3f): an S external interrupt of the owner's hart,
	 * claimed and counted, and the VS domain resumed; the leaf never
	 * sees it. */
	if (page->published->desc.domain == BE_MVP_UNIT_OWNER_DOMAIN &&
	    record->frame.scause == BE_MVP_IO_T_SEI_CAUSE) {
		if (be_mvp_exec_io_test_claim() != 0U)
			++*(volatile be_u64 *)(void *)((be_u64)(void *)
				unit_owner(page) + BE_MVP_IO_T_MONFILE_COUNT);
		be_mvp_exec_resume(record, page->published->desc.hgatp,
				   page->page.controls.hedeleg);
	}
#endif
#if defined(BE_MVP_IO_TEST_OWNERFAIL)
	/* OWNERFAIL (M15-3f): the owner's hart fails, and so stops the unit
	 * (hart_fail), at the exit after its 64th. */
	if (page->published->desc.domain == BE_MVP_UNIT_OWNER_DOMAIN &&
	    page->page.state.counts.exits == BE_MVP_IO_T_OWNERFAIL_EXITS)
		register_fail(page, BE_MVP_CLASS_CONTROLS,
			      BE_MVP_REGISTER_UNIT_TEST, 0U,
			      page->page.state.counts.exits);
#endif
	switch (be_mvp_handle_exit(&page->page.state, &page->published->map,
#if defined(BE_MVP_REMAP)
				   remap_leaves(page), record, &result)) {
#else
				   &page->published->leaves, record, &result)) {
#endif
	case BE_MVP_ACTION_RETURN:
		break;
	case BE_MVP_ACTION_CONSOLE_WRITE:
		console_write(page, record, &result);
		break;
	case BE_MVP_ACTION_CONSOLE_BYTE:
		console(page, record, &result.byte, 1U);
		break;
	case BE_MVP_ACTION_CONSOLE_READ:
		console_read(page, record, &result);
		break;
	case BE_MVP_ACTION_SET_TIMER:
		be_mvp_exec_set_timer(result.timer);
		break;
	case BE_MVP_ACTION_TICK:
		tick(page, record);
		break;
#if BE_MVP_RUN_ACCEPT_DENIAL
	case BE_MVP_ACTION_DENY:
		deny(page, record, &result.denial);
		break;
#endif
#if BE_MVP_RUN_ACCEPT_MGMT
	case BE_MVP_ACTION_MGMT:
		mgmt_call(page, record, &result);
#if defined(BE_MVP_IO_TEST_HOOK_LATE) && defined(BE_MVP_BREACH_DOMAIN)
		/* HOOK_LATE (M15-3f): VS domain 0's hook once its call is
		 * answered (a terminate's answer follows the owner's
		 * TERMINATED, after its stop), before it re-enters its guest;
		 * once, by its record's state. */
		be_mvp_breach_hook((be_u64)(void *)record -
				   BE_MVP_BLOCK_SAVED_OFFSET, 0U);
#endif
		break;
#endif
	case BE_MVP_ACTION_SHUTDOWN:
#if defined(BE_MVP_IO_TEST_END_FAIL)
		/* END_FAIL (M15-3f): the owner's hart fails at its guest's
		 * system shutdown, in place of it. */
		if (page->published->desc.domain == BE_MVP_UNIT_OWNER_DOMAIN)
			register_fail(page, BE_MVP_CLASS_CONTROLS,
				      BE_MVP_REGISTER_UNIT_TEST, 0U,
				      BE_MVP_IO_T_END_FAIL_READBACK);
#endif
		stopped(page, record);
	case BE_MVP_ACTION_GUEST_FAILURE:
	case BE_MVP_ACTION_GUEST_REBOOT:
	case BE_MVP_ACTION_NONE:
	case BE_MVP_ACTION_TERMINAL:
	default:
		exit_fail(page, record, result.failure);
	}
	be_mvp_apply_return(&record->frame, &result);
#if BE_MVP_RUN_ACCEPT_MGMT && !defined(BE_MVP_MGMT_TEST_NOPARK)
	/*
	 * A hart that its call's wait left paused or terminated (the answer
	 * and an order taken in one pass: planning/mvp-m18-design.md, 4.4;
	 * mvp/README.md, item 191) parks with the answer in its frame; in
	 * restart's images a resume returns here, and the guest takes it.
	 */
	if (page->page.state.phase == BE_MVP_PHASE_PAUSED ||
	    page->page.state.phase == BE_MVP_PHASE_TERMINATED)
		parked(page, record);
#endif
#if defined(BE_MVP_REMAP)
	/* remap (4.7): the state in force, read after the action, since the
	 * tick may have installed another. */
	be_mvp_exec_resume(record, remap_hgatp(page),
			   page->page.controls.hedeleg);
#else
	be_mvp_exec_resume(record, page->published->desc.hgatp,
			   page->page.controls.hedeleg);
#endif
}
#endif

/* The armed readbacks READY would have carried, for a controls FAIL. */
static void controls_fail(struct be_mvp_hart_page *page)
	__attribute__((noreturn));
static void controls_fail(struct be_mvp_hart_page *page)
{
	const struct be_mvp_controls *controls = &page->page.controls;
	be_u64 detail[BE_MVP_DETAIL_EXIT_WORDS] = {
		controls->hgatp,
		controls->hstatus & BE_R3_HSTATUS_CONTROL_MASK,
		controls->hedeleg, controls->hideleg, controls->hcounteren,
		controls->sie, controls->henvcfg, controls->vstimecmp,
	};

#if defined(BE_MVP_RESTART)
	/* restart's (4.4): without vstimecmp, which READY gives. */
	hart_fail(page, BE_MVP_CLASS_CONTROLS, detail,
		  BE_MVP_FAIL_DETAIL_WORDS);
#else
	hart_fail(page, BE_MVP_CLASS_CONTROLS, detail,
		  BE_MVP_DETAIL_EXIT_WORDS);
#endif
}

static const struct be_mvp_published_page *published_page(be_u64 block)
{
	if (block == BE_MVP_G0_BLOCK_HPA)
		return (const struct be_mvp_published_page *)(const void *)
			BE_MVP_G0_PUBLISHED_HPA;
	if (block == BE_MVP_G1_BLOCK_HPA)
		return (const struct be_mvp_published_page *)(const void *)
			BE_MVP_G1_PUBLISHED_HPA;
	return (const struct be_mvp_published_page *)0;
}

static void copy_state_config(struct be_mvp_state *state,
			      const struct be_mvp_state_config *config)
{
	state->exit_ceiling = config->exit_ceiling;
	state->accept_denial = config->accept_denial;
	state->accept_mgmt = config->accept_mgmt;
	state->accept_input = config->accept_input;
}

#if defined(BE_MVP_RESTART)
/* The hart's private words (mvp-restart.h). */
static struct be_mvp_restart_private *
restart_private(struct be_mvp_hart_page *page)
{
	return (struct be_mvp_restart_private *)(void *)((be_u64)(void *)page +
		BE_MVP_RESTART_PRIVATE_OFFSET);
}

/* The words that hart 0 published for the hart's restart (4.3). */
static const struct be_mvp_restart_published *
restart_words(const struct be_mvp_hart_page *page)
{
	return (const struct be_mvp_restart_published *)(const void *)
		((be_u64)(const void *)page->published +
		 BE_MVP_RESTART_PUBLISHED_OFFSET);
}

/*
 * The doorbell's route (planning/mvp-m18-design.md, 4.7), after the
 * validator, at the first entry and at each restart: hideleg read back
 * exactly 0x44, else the hart fails, class controls.
 */
static void doorbell_route(struct be_mvp_hart_page *page)
{
	be_u64 wanted = BE_MVP_RESTART_HIDELEG;
	be_u64 value = be_mvp_exec_doorbell_route();

#if defined(BE_MVP_RESTART_TEST_FAIL_ROUTE)
	/* Test code (5.3, row 3): at a restart, another value wanted. */
	if (page->page.state.phase == BE_MVP_PHASE_RESTARTING)
		wanted ^= 1U;
#endif
	if (value != wanted)
		register_fail(page, BE_MVP_CLASS_CONTROLS,
			      BE_MVP_REGISTER_RESTART + BE_MVP_RESTART_ROUTE,
			      wanted, value);
}

/* One of the restart's own checks failed: its DETAIL names the register. */
static void restart_fail(struct be_mvp_hart_page *page, be_u64 reg,
			 be_u64 wanted, be_u64 readback)
	__attribute__((noreturn));
static void restart_fail(struct be_mvp_hart_page *page, be_u64 reg,
			 be_u64 wanted, be_u64 readback)
{
	register_fail(page, BE_MVP_CLASS_RESTART, BE_MVP_REGISTER_RESTART + reg,
		      wanted, readback);
}

#if !defined(BE_MVP_RESTART_TEST_SKIP_CLEAR)
/*
 * Steps 3 and 4 (4.2): each 64-bit word of @bytes at @hpa stored zero, in
 * order; then each read again, ORed into one residue, which is returned.
 */
static be_u64 clear_words(be_u64 hpa, be_u64 bytes)
{
	volatile be_u64 *word = (volatile be_u64 *)(void *)hpa;
	be_u64 residue = 0U;
	be_u64 index;

	for (index = 0U; index < bytes / sizeof(be_u64); ++index)
		word[index] = 0U;
	for (index = 0U; index < bytes / sizeof(be_u64); ++index)
		residue |= word[index];
	return residue;
}

/*
 * Step 5: one measured range placed from the copy, by words and its last
 * bytes by bytes, as hart 0's place() copies it; then compared again with
 * the copy, byte by byte. Return: the first offset that differs, else
 * @bytes.
 */
static be_u64 place_range(be_u64 target, be_u64 source, be_u64 bytes)
{
	volatile be_u64 *to = (volatile be_u64 *)(void *)target;
	const volatile be_u64 *from =
		(const volatile be_u64 *)(const void *)source;
	volatile be_u8 *to_byte = (volatile be_u8 *)(void *)target;
	const volatile be_u8 *from_byte =
		(const volatile be_u8 *)(const void *)source;
	be_u64 words = bytes / sizeof(be_u64);
	be_u64 index;

	for (index = 0U; index < words; ++index)
		to[index] = from[index];
	for (index = words * sizeof(be_u64); index < bytes; ++index)
		to_byte[index] = from_byte[index];
	for (index = 0U; index < bytes &&
	     to_byte[index] == (from_byte[index] ^
				(index == 0U ? BE_MVP_RESTART_FLIP_PLACED : 0U));
	     ++index)
		;
	return index;
}

/*
 * Step 5's destination check, then the placement, for one range: its pair
 * inside the hart's own window at its guest address, 8-byte aligned, and
 * within its room in the copy (else @destination's DETAIL: the published
 * target, and the guest address); then placed from @source, the first
 * byte that differs from the copy failing the hart (@placed's DETAIL: its
 * offset, and the byte placed there).
 */
static void place_checked(struct be_mvp_hart_page *page, be_u64 destination,
			  be_u64 placed, be_u64 target, be_u64 bytes,
			  be_u64 gpa, be_u64 source, be_u64 room)
{
	const struct be_mvp_gstage_map *map = &page->published->map;
	be_u64 at;

	if (!be_mvp_restart_pair_valid(map->hpa_base, map->size,
				       map->gpa_base, target, bytes, gpa) ||
	    (target & (sizeof(be_u64) - 1U)) != 0U || bytes > room)
		restart_fail(page, destination, target, gpa);
	at = place_range(target, source, bytes);
	if (at != bytes)
		restart_fail(page, placed, at,
			     ((const volatile be_u8 *)(const void *)target)[at]);
}

#if !defined(BE_MVP_RESTART_TEST_SKIP_DIGEST)
/* Step 6: one placed range's SHA-256 against the launch's (else @reg's
 * DETAIL: each digest's first eight bytes, the launch's first). */
static void hash_checked(struct be_mvp_hart_page *page, be_u64 reg,
			 be_u64 target, be_u64 bytes, const be_u8 *launch)
{
	be_u8 digest[BE_MVP_SHA256_BYTES];
	be_u32 index;

	be_mvp_vs_sha256((const be_u8 *)(const void *)target, bytes, digest);
	for (index = 0U; index < BE_MVP_SHA256_BYTES; ++index)
		if (digest[index] != (launch[index] ^
				      (index == 0U ? BE_MVP_RESTART_FLIP_DIGEST :
						     0U)))
			restart_fail(page, reg,
				     be_mvp_restart_digest_word(launch) ^
				     (BE_MVP_RESTART_FLIP_DIGEST << 56),
				     be_mvp_restart_digest_word(digest));
}
#endif
#endif

/*
 * Step 13's hip at a restart (mvp-restart.h): the arm helper writes
 * vstimecmp all ones and samples hip at once, and Sstc has VSTIP follow a
 * change of vstimecmp "eventually" (the earlier run's deadline has passed,
 * and step 10 set STCE again). While @hip holds VSTIP alone, it is read
 * again, another read started only while less than
 * BE_MVP_RESTART_VSTIP_TICKS of time has passed: the bound is on starting
 * a read, not on the clear that it sees, which may come after the bound.
 * The last read is returned, which the caller holds to zero. The emulator
 * clears VSTIP at once, so the loop runs only where a board's comparison
 * lags.
 */
static be_u64 vstip_settle(be_u64 hip)
{
	be_u64 start = be_mvp_exec_read_time();

	while (hip == BE_MVP_RESTART_VSTIP &&
	       be_mvp_exec_read_time() - start < BE_MVP_RESTART_VSTIP_TICKS) {
		hip = be_mvp_exec_restart_hip();
#if defined(BE_MVP_RESTART_TEST_VSTIP_STUCK)
		/* Test code: a VSTIP that never clears, set by a test that the
		 * compiler cannot fold (time is never zero here), so that the
		 * restart's later steps stay in the image. */
		if (be_mvp_exec_read_time() != 0U)
			hip |= BE_MVP_RESTART_VSTIP;
#endif
	}
	return hip;
}

#if defined(BE_MVP_RESTART_TEST_STOP)
/*
 * Test code (planning/mvp-m18-design.md, 5.3, rows 1, 2, 4, and 17): the
 * cut point, after step 17's check and before step 18. The dump is
 * written; then, once its magic reads back, the hart fails with class
 * restart, register stop, and the dump's address in its DETAIL: the
 * monitor's failure path, which reports nothing. The read keeps steps 18
 * and 19 in the image's code, so that it is restart's but for the stop;
 * a dump without its magic would let the restart go on, which the row
 * judges a failure. @files: step 7's counts, which the dump reads by.
 */
static void restart_stop(struct be_mvp_hart_page *page, const be_u64 *files)
{
	struct be_mvp_restart_dump *dump = (struct be_mvp_restart_dump *)
		(void *)((be_u64)(void *)page + BE_MVP_RESTART_DUMP_OFFSET);

	be_mvp_exec_restart_dump(dump, files);
	if (((const volatile struct be_mvp_restart_dump *)dump)->magic ==
	    BE_MVP_RESTART_DUMP_MAGIC)
		restart_fail(page, BE_MVP_RESTART_STOP, 0U,
			     (be_u64)(void *)dump);
}
#endif

#if defined(BE_MVP_RESTART_TEST_RAISE_AT_POINT)
/*
 * Test code (planning/mvp-m18-design.md, 5.3, row 18's control): at the
 * cut point, after step 17's check, bit 0 in the new run's word and the
 * doorbell raised, as a NOTIFY raises it for an armed run (doorbell_raise()
 * on the way back to the guest), its readback checked as there. The new
 * run's start writes the raise away (the design's fact C-21); the word
 * keeps the bit, which the run's first take returns.
 */
static void restart_raise(struct be_mvp_hart_page *page)
{
	be_u64 value;

	page->page.state.bits |= 1U;
	value = be_mvp_exec_doorbell_raise();
	if ((value & BE_MVP_RESTART_VSSI) == 0U)
		register_fail(page, BE_MVP_CLASS_CONTROLS,
			      BE_MVP_REGISTER_RESTART + BE_MVP_RESTART_RAISE,
			      BE_MVP_RESTART_VSSI, value);
}
#endif

/*
 * A VS domain's own restart (planning/mvp-m18-design.md, 4.2, steps 2 to
 * 19; mvp-restart.h), on its hart's own stack, nested in the wait that
 * took RESTART (step 1). Every check comes before the completion point
 * (step 17), which comes before RESTARTED and the accepted tail. Steps 9
 * to 11, 13 to 16, and 19 are the first entry's own, by the executor's
 * functions, each failing as at the first entry; the restart's own
 * checks fail the hart with class restart and their register. The
 * earlier run's ring records stay (4.9); the new run's start is its
 * first-entry frame, published by hart 0 before the barrier.
 */
void be_mvp_restart(struct be_mvp_hart_page *page)
{
	const struct be_mvp_published_page *published = page->published;
	const struct be_mvp_restart_published *words = restart_words(page);
	struct be_mvp_restart_private *private = restart_private(page);
	struct be_mvp_state_page *state = &page->page;
	struct be_mvp_exit *record = (struct be_mvp_exit *)(void *)
		(published->desc.block + BE_MVP_BLOCK_SAVED_OFFSET);
	be_u64 top = published->desc.block + BE_MVP_BLOCK_STACK_TOP_OFFSET;
	be_u64 earlier_entered = state->entered;
	be_u64 stamps[BE_MVP_RESTART_STAMPS];
	be_u64 vcsr[BE_MVP_VCSR_COUNT];
	be_u64 readback[BE_MVP_VCSR_COUNT];
	be_u64 point[BE_MVP_RESTART_POINTS];
#if (defined(BE_MVP_BOUNDARY) && !defined(BE_MVP_RESTART_TEST_SKIP_CLEAR)) || \
	defined(BE_MVP_RESTART_TEST_STOP)
	/* Step 7's counts, which the dump reads by too (0: none counted). */
	be_u64 files[BE_MVP_RESTART_DUMP_FILES] = { 0U };
#endif
	struct be_mvp_counts earlier;
	struct be_r3_hs_state hs;
	enum be_mvp_class failure;
	be_u64 wanted;
	be_u64 value;
	be_u32 index;

	stamps[0] = be_mvp_exec_read_time();
	/* 2: the earlier run's notifications, its counts for RESTARTED, its
	 * management words, and its line, which step 1 flushed; the doorbell
	 * disarmed (4.7). */
	be_mvp_restart_reset(&state->state, &earlier);
#if !defined(BE_MVP_RESTART_TEST_SKIP_CLEAR)
	/* 3 and 4: the window; each declared page that the VS domain may
	 * write, by its published leaf (4.9). */
	value = clear_words(published->map.hpa_base, published->map.size);
	if (value != BE_MVP_RESTART_FLIP_WINDOW)
		restart_fail(page, BE_MVP_RESTART_WINDOW,
			     BE_MVP_RESTART_FLIP_WINDOW, value);
#if !defined(BE_MVP_RESTART_TEST_SKIP_PAGES)
	for (index = 0U; index < BE_MVP_PAGES_MAX; ++index) {
		const struct be_mvp_gstage_leaf *leaf =
			&published->leaves.page[index];

		if (leaf->bytes == 0U || (leaf->pte & BE_MVP_PTE_W) == 0U)
			continue;
		value = clear_words(leaf->hpa, leaf->bytes);
		if (value != BE_MVP_RESTART_FLIP_PAGE)
			restart_fail(page, BE_MVP_RESTART_PAGE,
				     BE_MVP_RESTART_FLIP_PAGE, value);
	}
#else
	/* Test code (5.3, row 17's control): step 4 left out, the window's
	 * clearing kept. */
#endif
#else
	/* Test code (5.3, row 1's controls): steps 3 to 8 left out. */
	(void)words;
#endif
	stamps[1] = be_mvp_exec_read_time();
#if !defined(BE_MVP_RESTART_TEST_SKIP_CLEAR)
	/* 5: the Image at the first-entry frame's sepc, the device tree at
	 * its a1. */
	place_checked(page, BE_MVP_RESTART_DESTINATION_IMAGE,
		      BE_MVP_RESTART_PLACED_IMAGE, words->image_target,
		      words->image_bytes,
		      published->entry.frame.sepc ^
		      BE_MVP_RESTART_FLIP_DESTINATION,
		      words->pristine, BE_MVP_RESTART_PRISTINE_IMAGE_MAX);
	place_checked(page, BE_MVP_RESTART_DESTINATION_DTB,
		      BE_MVP_RESTART_PLACED_DTB, words->dtb_target,
		      words->dtb_bytes, published->entry.frame.gpr[10],
		      words->pristine + BE_MVP_RESTART_PRISTINE_DTB_OFFSET,
		      BE_MVP_RESTART_PRISTINE_DTB_MAX);
#endif
	stamps[2] = be_mvp_exec_read_time();
#if !defined(BE_MVP_RESTART_TEST_SKIP_CLEAR) && \
	!defined(BE_MVP_RESTART_TEST_SKIP_DIGEST)
	/* 6 */
	hash_checked(page, BE_MVP_RESTART_DIGEST_IMAGE, words->image_target,
		     words->image_bytes, words->image_digest);
	hash_checked(page, BE_MVP_RESTART_DIGEST_DTB, words->dtb_target,
		     words->dtb_bytes, words->dtb_digest);
#endif
	stamps[3] = be_mvp_exec_read_time();
#if !defined(BE_MVP_RESTART_TEST_SKIP_CLEAR)
	/* 7: the interrupt state, by the image (4.2, the optional state);
	 * hvip in its VS bits (mvp.h). Row 2's controls (5.3) each leave
	 * out one call. */
#if !defined(BE_MVP_RESTART_TEST_OMIT7_HVIP)
	value = be_mvp_exec_restart_hvip();
	if ((value & BE_MVP_HVIP_VS_BITS) != BE_MVP_RESTART_FLIP_INTERRUPTS)
		restart_fail(page, BE_MVP_RESTART_HVIP,
			     BE_MVP_RESTART_FLIP_INTERRUPTS, value);
#endif
#if defined(BE_MVP_BOUNDARY)
#if !defined(BE_MVP_RESTART_TEST_OMIT7_HVIEN)
	value = be_mvp_exec_restart_hvien();
	if (value != 0U)
		restart_fail(page, BE_MVP_RESTART_HVIEN, 0U, value);
#endif
#if !defined(BE_MVP_RESTART_TEST_OMIT7_SSTATEEN0)
	value = be_mvp_exec_restart_sstateen0();
	if (value != 0U)
		restart_fail(page, BE_MVP_RESTART_SSTATEEN0, 0U, value);
#endif
	/* The files' words, counted on this hart (the probe), each 1 to
	 * BE_MVP_RESTART_EI_MAX, else the restart fails, its DETAIL the file's
	 * number and the count; then that many pairs of each file cleared and
	 * read back. */
	for (index = 0U; index < BE_MVP_RESTART_DUMP_FILES; ++index) {
		files[index] = be_mvp_exec_restart_words(index + 1U);
#if defined(BE_MVP_RESTART_TEST_FILES_CONST)
		/* Test code: four words each, as before the probe. */
		files[index] = 4U;
#endif
		if (files[index] == 0U || files[index] > BE_MVP_RESTART_EI_MAX)
			restart_fail(page, BE_MVP_RESTART_FILES, index + 1U,
				     files[index]);
	}
#if !defined(BE_MVP_RESTART_TEST_OMIT7_FILES)
	value = be_mvp_exec_restart_files(files);
	if (value != 0U)
		restart_fail(page, BE_MVP_RESTART_FILES, 0U, value);
#endif
#endif
	/* 8: the reservation dropped, whatever the result: 0 if it stored,
	 * else not (a nonzero code but 1 is reserved, not impossible), so
	 * no result fails the restart. */
	(void)be_mvp_exec_restart_sc(&private->sc);
#endif
	/* 9: the entry reset, against the first entry's readback. */
	be_mvp_exec_reset_hs_state(symbol_address(be_mvp_trap_vector), &hs);
	/* Row 3's switch (5.3) changes one word that the check wants. */
	private->reset.satp ^= BE_MVP_RESTART_FLIP_RESET;
	index = be_mvp_restart_reset_mismatch(&private->reset, &hs);
	if (index != BE_MVP_RESTART_RESETS)
		restart_fail(page, BE_MVP_RESTART_RESET + index,
			     ((const be_u64 *)(const void *)
			      &private->reset)[index],
			     ((const be_u64 *)(const void *)&hs)[index]);
	/* 10 and 11, as the first entry. */
	value = be_mvp_exec_arm_stce();
	failure = be_mvp_stce_class(value);
	if (failure != BE_MVP_CLASS_NONE)
		register_fail(page, failure, BE_MVP_REGISTER_HENVCFG,
			      BE_MVP_HENVCFG_ARMED, value);
	value = be_mvp_exec_install_hgatp(published->desc.hgatp);
	if (value != (published->desc.hgatp ^ BE_MVP_RESTART_FLIP_INSTALL))
		register_fail(page, BE_MVP_CLASS_GSTAGE, BE_MVP_REGISTER_HGATP,
			      published->desc.hgatp ^
			      BE_MVP_RESTART_FLIP_INSTALL, value);
	/* 12 */
	be_mvp_exec_restart_fence_vvma();
	/* 13, as the first entry: the controls, the validator, the VCSRs,
	 * and the doorbell's route; first, the restart's own wait for VSTIP
	 * to settle (vstip_settle()), which fails the restart with hip. */
	be_mvp_vcsr_initial(vcsr);
	be_mvp_exec_arm_controls(&state->controls, top, vcsr, readback);
#if defined(BE_MVP_RESTART_TEST_VSTIP_LAG) || \
	defined(BE_MVP_RESTART_TEST_VSTIP_STUCK)
	/* Test code: the sample with VSTIP, as a comparison that lags. */
	state->controls.hip |= BE_MVP_RESTART_VSTIP;
#endif
	state->controls.hip = vstip_settle(state->controls.hip);
	if (state->controls.hip != 0U)
		restart_fail(page, BE_MVP_RESTART_HIP, 0U, state->controls.hip);
	if (!be_mvp_controls_valid(&state->controls, published->desc.hgatp ^
				   BE_MVP_RESTART_FLIP_CONTROLS, top))
		controls_fail(page);
	index = be_mvp_vcsr_mismatch(vcsr, readback);
	if (index != BE_MVP_VCSR_COUNT)
		register_fail(page, BE_MVP_CLASS_CONTROLS,
			      BE_MVP_REGISTER_VCSR + index, vcsr[index],
			      readback[index]);
	doorbell_route(page);
	/* 14 to 16: the Image's instructions, the tick, whose time is the
	 * new run's start, and the first-entry frame, whole. */
	be_mvp_exec_fence_i();
	value = be_mvp_exec_rearm_tick();
	state->entered = value;
	*record = published->entry;
#if defined(BE_MVP_RESTART_TEST_RESEED_VSSIP)
	/* Test code (5.3, row 2's control): the seed again, after
	 * step 16. */
	be_mvp_exec_restart_seed();
#endif
	/* 17: the completion point. */
	be_mvp_exec_restart_point(point);
	index = be_mvp_restart_point_check(point, (be_u64)(void *)record ^
					   BE_MVP_RESTART_FLIP_POINT,
					   symbol_address(be_mvp_trap_vector),
					   state->controls.hedeleg,
					   published->desc.hgatp, &wanted);
	if (index != BE_MVP_RESTART_POINTS)
		restart_fail(page, BE_MVP_RESTART_POINT + index, wanted,
			     point[index]);
#if defined(BE_MVP_RESTART_TEST_RAISE_AT_POINT)
	restart_raise(page);
#endif
#if defined(BE_MVP_RESTART_TEST_STOP)
	restart_stop(page, files);
#endif
	/* 18: the report; then the new run runs. */
	if (!be_mvp_post_restarted(&state->state, &page->outbound, &earlier,
				   earlier_entered, stamps, value,
				   be_mvp_exec_read_time()))
		hart_fail(page, BE_MVP_CLASS_RING, (const be_u64 *)0, 0U);
	state->state.phase = BE_MVP_PHASE_RUNNING;
	if (!publish(page))
		hart_fail(page, BE_MVP_CLASS_RING, (const be_u64 *)0, 0U);
	/* 19 */
	be_mvp_exec_resume(record, published->desc.hgatp,
			   state->controls.hedeleg);
}
#endif

void be_mvp_hart_main(be_u64 hart_id, be_u64 block)
{
	struct be_mvp_hart_page *page = hart_page(block);
	const struct be_mvp_published_page *published = published_page(block);
	struct be_mvp_exit *record = (struct be_mvp_exit *)(void *)(block +
		BE_MVP_BLOCK_SAVED_OFFSET);
	be_u64 top = block + BE_MVP_BLOCK_STACK_TOP_OFFSET;
	struct be_mvp_state_page *state;
	struct be_r3_hs_state hs;
	be_u64 vcsr[BE_MVP_VCSR_COUNT];
	be_u64 readback[BE_MVP_VCSR_COUNT];
	enum be_mvp_class failure;
	be_u64 value;
	be_u32 index;

	/* Before the console exists, a block that fails its check parks. */
	if (page == (struct be_mvp_hart_page *)0 ||
	    published == (const struct be_mvp_published_page *)0 ||
	    page->published != published)
		be_mvp_exec_park();
	state = &page->page;
	/* The barrier: the generation word first, then what it publishes. */
	if (*(volatile const be_u64 *)&published->desc.generation !=
	    BE_MVP_GENERATION)
		be_mvp_exec_park();
	be_mvp_exec_fence_r_r();
	/* The SBI core's state and this hart's ring views are hart 0's work
	 * before the barrier; from here on they are this hart's. */
	if (be_mvp_block_check(&published->desc, hart_id, block,
			       be_mvp_bindings,
			       BE_MVP_DOMAINS) != BE_MVP_BLOCK_OK ||
	    state->state.phase != BE_MVP_PHASE_RUNNING ||
	    page->inbound.failed != 0U || page->outbound.failed != 0U ||
	    page->input.failed != 0U)
		be_mvp_exec_park();
	copy_state_config(&state->state, &published->config);
#if defined(BE_MVP_REMAP)
	/* remap (4.4): the state at boot in force, and no request served. */
	remap_private(page)->state = 0U;
	remap_private(page)->served = 0U;
#endif

	be_mvp_exec_reset_hs_state(symbol_address(be_mvp_trap_vector), &hs);
	value = be_mvp_exec_arm_stce();
	failure = be_mvp_stce_class(value);
	if (failure != BE_MVP_CLASS_NONE)
		register_fail(page, failure, BE_MVP_REGISTER_HENVCFG,
			      BE_MVP_HENVCFG_ARMED, value);
	/* The hart's one install: its domain's root, fenced and read back. */
	value = be_mvp_exec_install_hgatp(published->desc.hgatp);
	if (value != published->desc.hgatp)
		register_fail(page, BE_MVP_CLASS_GSTAGE, BE_MVP_REGISTER_HGATP,
			      published->desc.hgatp, value);
	be_mvp_vcsr_initial(vcsr);
	be_mvp_exec_arm_controls(&state->controls, top, vcsr, readback);
	if (!be_mvp_controls_valid(&state->controls, published->desc.hgatp,
				   top))
		controls_fail(page);
	index = be_mvp_vcsr_mismatch(vcsr, readback);
	if (index != BE_MVP_VCSR_COUNT)
		register_fail(page, BE_MVP_CLASS_CONTROLS,
			      BE_MVP_REGISTER_VCSR + index, vcsr[index],
			      readback[index]);
#if defined(BE_MVP_RESTART)
	/*
	 * restart (planning/mvp-m18-design.md, 4.2, 4.7, and 4.8): the
	 * hart's VS domain, whether it is restartable, its copy of the
	 * bindings to it, by sender, its run, 1, and its doorbell disarmed;
	 * the reset's readback, which each restart's step 9 compares with
	 * its own; then the doorbell's route, before READY.
	 */
	state->state.domain = published->desc.domain;
	state->state.restartable = restart_words(page)->restartable;
	for (index = 0U; index < BE_MVP_DOMAINS; ++index) {
		state->state.bound_bits[index] =
			restart_words(page)->bound_bits[index];
		state->state.bound_restart[index] =
			restart_words(page)->bound_restart[index];
	}
	state->state.run = 1U;
	state->state.armed = 0U;
	state->state.raise = 0U;
	restart_private(page)->reset = hs;
	doorbell_route(page);
#endif
#if defined(BE_MVP_IO_SERVICE)
	/* io-service (planning/mvp-m15-design.md, 4.6, 4.8): on the owner's
	 * hart, bus mastering's read-back that the handoff found failed, and
	 * so turned off again, fails the hart before its READY; then the
	 * route, set and read back (unit_route()). */
	if (published->desc.domain == BE_MVP_UNIT_OWNER_DOMAIN) {
		const struct be_mvp_unit_owner *unit =
			(const struct be_mvp_unit_owner *)(void *)(block +
				BE_MVP_BLOCK_STATE_OFFSET +
				BE_MVP_UNIT_STATE_OFFSET);

		if (unit->master_failed != 0U)
			register_fail(page, BE_MVP_CLASS_CONTROLS,
				      BE_MVP_REGISTER_UNIT_COMMAND,
				      BE_MVP_I32_COMMAND_MASTER, unit->master);
		unit_route(page);
	}
#if defined(BE_MVP_IO_TEST)
	/* A test image (M15-3f): the receivers, before READY; on the served
	 * VS domain's hart its guest interrupt file 1 too. */
	be_mvp_exec_io_test_arm(published->desc.domain !=
				BE_MVP_UNIT_OWNER_DOMAIN ? 1U : 0U);
#if defined(BE_MVP_IO_TEST_HELD_RX)
	/* HELD_RX: the owner's guest interrupt file too, after the handoff
	 * cleared it, hstatus.VGEIN kept. */
	if (published->desc.domain == BE_MVP_UNIT_OWNER_DOMAIN)
		be_mvp_exec_io_test_rx();
#endif
#if defined(BE_MVP_IO_TEST_MONFILE)
	/* MONFILE: the owner's hart takes its S-level file's interrupts. */
	if (published->desc.domain == BE_MVP_UNIT_OWNER_DOMAIN)
		be_mvp_exec_io_test_seie();
#endif
#if defined(BE_MVP_IO_TEST_HOLD)
	/* HOLD: the owner waits after its route, then snapshots its file. */
	if (published->desc.domain == BE_MVP_UNIT_OWNER_DOMAIN) {
		be_u64 start = be_mvp_exec_read_time();

		while (be_mvp_exec_read_time() - start <
		       BE_MVP_IO_T_HOLD_TICKS)
			;
		test_snapshot(unit_owner(page), BE_MVP_IO_T_SNAP_HOLD);
	}
#endif
#if defined(BE_MVP_IO_TEST_D3X)
	/* D3X: the function raises INTx once, after bus mastering. */
	if (published->desc.domain == BE_MVP_UNIT_OWNER_DOMAIN)
		test_intx(unit_owner(page));
#endif
#endif
#endif
	be_mvp_exec_fence_i();

#if defined(BE_MVP_PROBE_IMAGE)
	value = be_mvp_exec_read_time();
#else
	value = be_mvp_exec_rearm_tick();
#endif
	state->entered = value;
	if (!be_mvp_post_ready(&state->state, &page->outbound,
			       &state->controls, value) ||
	    !be_mvp_post_entered(&state->state, &page->outbound,
				 &published->entry, value) ||
	    !publish(page))
		hart_fail(page, BE_MVP_CLASS_RING, (const be_u64 *)0, 0U);
	*record = published->entry;
	be_mvp_exec_resume(record, published->desc.hgatp,
			   state->controls.hedeleg);
}
