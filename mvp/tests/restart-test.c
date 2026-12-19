// SPDX-License-Identifier: GPL-3.0-only
/*
 * Copyright (C) 2026 James Morris <jmorris@namei.org>
 *
 * Purpose: host coverage for a VS domain's own restart in restart's
 *          monitors (planning/mvp-m18-design.md, 4.2, 4.3, 4.4, and 4.8):
 *          the constants, the record words, and the pristine copy's form;
 *          the destination pair's check at each edge; the decision on a
 *          VS domain's own reboot, its restart attribute in place of a
 *          grant, and the new target states; the SRST rows that become a
 *          request and those that stay today's; the request's words; the
 *          run word first in each record of a run; the hart's RESTART, in
 *          each state and with each bad word, the earlier run's partial
 *          line flushed with its run; the runs that MGMT_RESULT, PAUSE,
 *          and TERMINATE name; RESTARTED's words; hart 0's run gate and
 *          the body it hands on; its decision on a VS domain's own reboot,
 *          the requests that name a restarting VS domain, stale or not
 *          (staleness before the grants); the marks and RESTART's turn;
 *          RESTARTED's every check and what it starts again; the end held
 *          while a VS domain restarts; the run's bound; PAUSED's run; and
 *          one restart end to end, the VS-domain hart's posts taken by
 *          hart 0 from the rings. And the notifications (4.7): FIDs 4 and
 *          5 at the hart; NOTIFY in each phase, the word, and the raise
 *          that it and RESUME owe; step 2's reset, which disarms; the
 *          sealed bindings; the decision on a notify; NOTIFIED at hart 0;
 *          and the restart's notice, its receipt, and its drop. Built with
 *          BE_MVP_MGMT_HOLD, as restart's monitors are (RELEASE.md's
 *          S-06): an order held in the wait for the hart's own reboot,
 *          and reported with its run after the answer.
 * Trust:   host evidence only. No CSR, fence, IPI, guest entry, second
 *          hart, QEMU, or hardware behaviour is exercised; the restart's
 *          own steps (the clearing, the copy, the hashes, the entry) are
 *          not here.
 * Scope:   restart's monitors (BE_MVP_RESTART), against restart's
 *          generated header.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "restart/mvp-scenario.h"
#include "mvp.h"
#include "mvp-hart.h"
#include "mvp-restart.h"
#include "mvp-ring.h"
#include "mvp-sbi.h"

static unsigned long assertions;
static unsigned long scenarios;

#define CHECK(condition) \
	do { \
		++assertions; \
		if (!(condition)) { \
			printf("BE_MVP_RESTART_CHECK: assertion failed: %s:%d: %s\n", \
			       __FILE__, __LINE__, #condition); \
			exit(1); \
		} \
	} while (0)

#define SCENARIO() \
	do { \
		++scenarios; \
	} while (0)

#define WORD			8U
#define ALL_ONES		(~BE_U64_C(0))
#define START			BE_U64_C(0x1000)
#define ECALL_PC		BE_U64_C(0x80201040)
#define EXIT_TIME		BE_U64_C(0x123456789)
#define COLD		(BE_MVP_MGMT_REBOOT | BE_MVP_SRST_TYPE_COLD_REBOOT)
#define WARM		(BE_MVP_MGMT_REBOOT | BE_MVP_SRST_TYPE_WARM_REBOOT)
#define PAUSE			BE_MVP_SBI_MGMT_PAUSE
#define TERMINATE		BE_MVP_SBI_MGMT_TERMINATE
#define DENIED			BE_MVP_SBI_ERR_DENIED
#define INVALID_STATE		BE_MVP_SBI_ERR_INVALID_STATE
#define DELIVER			BE_MVP_MGMT_DELIVER
#define STEP_INVALID		BE_MVP_STEP_INVALID
#define CLASS_NONE		BE_MVP_CLASS_NONE
#define CLASS_RING		BE_MVP_CLASS_RING
#define CLASS_RUN		BE_MVP_CLASS_RUN
#define CLASS_TICK		BE_MVP_CLASS_TICK
#define WINDOW_GPA		BE_U64_C(0x80000000)
#define WINDOW_HPA		BE_U64_C(0x110000000)
#define WINDOW_BYTES		BE_U64_C(0x4000000)
#define PROBE_GPA		BE_U64_C(0x90000000)
#define DENY_VA			BE_U64_C(0x3fffd5000)
#define NOTIFY			BE_MVP_SBI_MGMT_NOTIFY
#define TAKE			BE_MVP_SBI_MGMT_TAKE
#define LOW_BITS		BE_U64_C(0xffffffff)
#define NOTICE_BIT		(BE_U64_C(1) << 63)

/* restart's sealed grant, its copies, and its notification bindings,
 * from its header. */
static const struct be_mvp_mgmt_grant grants[BE_MVP_SCENARIO_GRANTS] =
	BE_MVP_SCENARIO_GRANT_INITIALIZER;
static const struct be_mvp_restart_pristine pristine[BE_MVP_DOMAINS] =
	BE_MVP_SCENARIO_PRISTINE_INITIALIZER;
static const struct be_mvp_notify_binding
	bindings[BE_MVP_SCENARIO_NOTIFY_BINDINGS] =
		BE_MVP_SCENARIO_NOTIFY_INITIALIZER;

/* ------------------------------------------------ the VS-domain hart */

static const struct be_mvp_gstage_map window = {
	.gpa_base = WINDOW_GPA, .hpa_base = WINDOW_HPA, .size = WINDOW_BYTES,
	.hart = BE_MVP_DOMAIN1_HART,
};
static const struct be_mvp_gstage_leaves no_leaf;
/* Each VS domain's outbound ring, its writer's view and hart 0's; hart
 * 0's inbound ring to VS domain 1, both views. */
static be_u8 out_bytes[BE_MVP_DOMAINS][BE_MVP_OUTBOUND_RING_BYTES];
static struct be_mvp_ring_index out_index[BE_MVP_DOMAINS][2];
static struct be_mvp_ring out[BE_MVP_DOMAINS];
static struct be_mvp_ring drain[BE_MVP_DOMAINS];
static be_u8 in_bytes[BE_MVP_INBOUND_RING_BYTES];
static struct be_mvp_ring_index in_index[2];
static struct be_mvp_ring in_writer;
static struct be_mvp_ring in;
static struct be_mvp_state hart;
static struct be_mvp_result outcome;
static struct be_mvp_record taken;

static void open_rings(void)
{
	be_u32 domain;

	for (domain = 0U; domain < BE_MVP_DOMAINS; ++domain) {
		be_mvp_ring_reset(&out_index[domain][0], &out_index[domain][1]);
		CHECK(be_mvp_ring_init(&out[domain], out_bytes[domain],
				       BE_MVP_OUTBOUND_RING_BYTES,
				       &out_index[domain][0],
				       &out_index[domain][1],
				       BE_MVP_RECORDS_OUTBOUND, domain,
				       BE_MVP_RING_WRITER) == 1);
		CHECK(be_mvp_ring_init(&drain[domain], out_bytes[domain],
				       BE_MVP_OUTBOUND_RING_BYTES,
				       &out_index[domain][0],
				       &out_index[domain][1],
				       BE_MVP_RECORDS_OUTBOUND, domain,
				       BE_MVP_RING_READER) == 1);
	}
	be_mvp_ring_reset(&in_index[0], &in_index[1]);
	CHECK(be_mvp_ring_init(&in_writer, in_bytes, BE_MVP_INBOUND_RING_BYTES,
			       &in_index[0], &in_index[1],
			       BE_MVP_RECORDS_INBOUND, 1U,
			       BE_MVP_RING_WRITER) == 1);
	CHECK(be_mvp_ring_init(&in, in_bytes, BE_MVP_INBOUND_RING_BYTES,
			       &in_index[0], &in_index[1],
			       BE_MVP_RECORDS_INBOUND, 1U,
			       BE_MVP_RING_READER) == 1);
}

/* VS domain 1's hart at its run's start: restartable, run 1. */
static void open_hart(void)
{
	struct be_mvp_state state = BE_MVP_STATE_INITIALIZER(
		BE_MVP_EXIT_CEILING);

	open_rings();
	hart = state;
	hart.accept_mgmt = 1U;
	hart.domain = 1U;
	hart.restartable = 1U;
	hart.run = 1U;
}

static struct be_mvp_exit ecall(be_u64 eid, be_u64 fid, be_u64 a0, be_u64 a1)
{
	struct be_mvp_exit record;

	memset(&record, 0, sizeof(record));
	record.frame.scause = BE_MVP_SCAUSE_VS_ECALL;
	record.frame.sepc = ECALL_PC;
	record.frame.gpr[BE_R4_GPR_A7] = eid;
	record.frame.gpr[BE_R4_GPR_A6] = fid;
	record.frame.gpr[BE_R4_GPR_A0] = a0;
	record.frame.gpr[BE_R4_GPR_A1] = a1;
	record.hstatus = BE_U64_C(0x200000180);
	record.time = EXIT_TIME;
	return record;
}

static enum be_mvp_action call(be_u64 eid, be_u64 fid, be_u64 a0, be_u64 a1)
{
	struct be_mvp_exit record = ecall(eid, fid, a0, a1);

	return be_mvp_handle_exit(&hart, &window, &no_leaf, &record, &outcome);
}

/* The guest's reboot of @type, and its request posted at @now. */
static void reboot(be_u64 type, be_u64 now)
{
	CHECK(call(BE_MVP_SBI_EID_SRST, BE_MVP_SBI_SRST_SYSTEM_RESET, type,
		   BE_MVP_SRST_REASON_NONE) == BE_MVP_ACTION_MGMT);
	CHECK(be_mvp_post_mgmt_request(&hart, &out[1], &outcome, now) == 1);
}

/* Hart 0's record to the hart, published; the hart acquires. */
static void to_hart(enum be_mvp_record_type type, const be_u64 *words,
		    be_u64 count)
{
	CHECK(be_mvp_ring_post_words(&in_writer, type, 0x2000U, words,
				     count) == 1);
	CHECK(be_mvp_ring_publish(&in_writer) == 1);
	(void)be_mvp_ring_acquire(&in);
}

static void order(enum be_mvp_record_type type, be_u64 by, be_u64 run)
{
	be_u64 words[2] = { by, run };

	to_hart(type, words, 2U);
}

/* The hart's wait, served once: 1 and the records it posted, or 0. */
static int wait_once(be_u64 *posted)
{
	return be_mvp_wait_serve(&hart, &in, &out[1], 0x2fffU, 0x3000U,
				 posted);
}

static int tick_once(be_u64 *posted)
{
	struct be_mvp_exit record = ecall(0U, 0U, 0U, 0U);

	return be_mvp_ipi_serve(&hart, &in, &out[1], &record, 0x3000U, posted);
}

static void failed(enum be_mvp_class failure)
{
	CHECK(hart.phase == BE_MVP_PHASE_FAILED && hart.failure == failure);
}

/* The next record of @domain's outbound ring, as hart 0 takes it. */
static void next(be_u32 domain, be_u32 type, be_u64 length)
{
	CHECK(be_mvp_ring_publish(&out[domain]) == 1);
	(void)be_mvp_ring_acquire(&drain[domain]);
	CHECK(be_mvp_ring_take(&drain[domain], &taken) == BE_MVP_RING_RECORD);
	CHECK(taken.type == type && taken.domain == domain &&
	      taken.length == length);
}

static void none_left(be_u32 domain)
{
	CHECK(be_mvp_ring_publish(&out[domain]) == 1);
	(void)be_mvp_ring_acquire(&drain[domain]);
	CHECK(be_mvp_ring_take(&drain[domain], &taken) == BE_MVP_RING_EMPTY);
}

static be_u64 word(be_u64 index)
{
	return be_mvp_record_word(&taken, index);
}

/* Counts each of a distinct value from @base, in the struct's order. */
static void fill_counts(struct be_mvp_counts *counts, be_u64 base)
{
	be_u64 values[BE_MVP_SHUTDOWN_WORDS - 2U];
	be_u64 index;

	_Static_assert(sizeof(*counts) == sizeof(values),
		       "the counts are SHUTDOWN's words but two");
	for (index = 0U; index < BE_ARRAY_SIZE(values); ++index)
		values[index] = base + index;
	memcpy(counts, values, sizeof(values));
}

/* SHUTDOWN's words, at @at in the taken record, from fill_counts(@base). */
static void expect_totals(be_u64 at, be_u64 base, be_u64 peak,
			  be_u64 entered_at)
{
	static const be_u64 order[BE_MVP_SHUTDOWN_WORDS] = {
		BE_MVP_SHUTDOWN_EXITS, BE_MVP_SHUTDOWN_BASE,
		BE_MVP_SHUTDOWN_TIME, BE_MVP_SHUTDOWN_DBCN_WRITE,
		BE_MVP_SHUTDOWN_DBCN_READ, BE_MVP_SHUTDOWN_DBCN_BYTE,
		BE_MVP_SHUTDOWN_SRST, BE_MVP_SHUTDOWN_REFUSED,
		BE_MVP_SHUTDOWN_IPI, BE_MVP_SHUTDOWN_LINES,
		BE_MVP_SHUTDOWN_DENIALS, BE_MVP_SHUTDOWN_MGMT,
		BE_MVP_SHUTDOWN_DBCN_INPUT, BE_MVP_SHUTDOWN_TICK,
		BE_MVP_SHUTDOWN_TAKE, BE_MVP_SHUTDOWN_RING_PEAK,
		BE_MVP_SHUTDOWN_ENTERED,
	};
	be_u64 index;

	/* The counts' fields in their order, then the two words that are
	 * no count. */
	for (index = 0U; index < BE_MVP_SHUTDOWN_WORDS - 2U; ++index)
		CHECK(word(at + order[index]) == base + index);
	CHECK(word(at + BE_MVP_SHUTDOWN_RING_PEAK) == peak &&
	      word(at + BE_MVP_SHUTDOWN_ENTERED) == entered_at);
}

/* ------------------------------------------------------------ hart 0 */

static const struct be_mvp_gstage_map maps[BE_MVP_DOMAINS] = {
	{ .gpa_base = BE_MVP_GUEST_GPA, .hpa_base = BE_MVP_G0_HPA,
	  .size = BE_MVP_GUEST_BYTES, .hart = BE_MVP_DOMAIN0_HART },
	{ .gpa_base = BE_MVP_GUEST_GPA, .hpa_base = BE_MVP_G1_HPA,
	  .size = BE_MVP_GUEST_BYTES, .hart = BE_MVP_DOMAIN1_HART },
};
static const struct be_mvp_gstage_channel no_channel;
static const be_u64 harts[BE_MVP_DOMAINS] = {
	BE_MVP_DOMAIN0_HART, BE_MVP_DOMAIN1_HART,
};
static struct be_mvp_control ctl;
static struct be_mvp_mgmt_state mgmt;
static struct be_mvp_step_result result;
static struct be_mvp_record record;
/* Each VS domain's next record time, its run as its hart writes it, and
 * what its run sent, as SHUTDOWN and RESTARTED reconcile it. */
static be_u64 times[BE_MVP_DOMAINS];
static be_u64 runs[BE_MVP_DOMAINS];
static be_u64 entered[BE_MVP_DOMAINS];
static be_u64 lines[BE_MVP_DOMAINS];
static be_u64 denials[BE_MVP_DOMAINS];
static be_u64 requests[BE_MVP_DOMAINS];

static be_u64 tick(be_u32 domain)
{
	times[domain] += 0x10U;
	return times[domain];
}

static void set_word(be_u64 index, be_u64 value)
{
	be_u64 byte;

	for (byte = 0U; byte < WORD; ++byte)
		record.payload[index * WORD + byte] =
			(be_u8)((value >> (8U * byte)) & 0xffU);
}

/* Whether @type's records carry their run first. */
static be_u64 first(be_u32 type)
{
	return type < (be_u32)BE_MVP_RECORD_COUNT &&
	       (BE_MVP_RECORDS_RUN & BE_MVP_RECORD_BIT(type)) != 0U ? 1U : 0U;
}

/* Word @index of the record's body, after its run word if it has one. */
static void set_body(be_u64 index, be_u64 value)
{
	set_word(first(record.type) + index, value);
}

/* @domain's record of @words body words, each a marker, at @time. */
static void make(be_u32 type, be_u32 domain, be_u64 time, be_u64 words)
{
	be_u64 index;

	memset(&record, 0, sizeof(record));
	record.type = type;
	record.domain = domain;
	record.time = time;
	record.length = (first(type) + words) * WORD;
	if (first(type) != 0U)
		set_word(0U, runs[domain]);
	for (index = 0U; index < words; ++index)
		set_body(index, BE_U64_C(0x5100) + index);
}

static void make_line(be_u32 domain, be_u64 time, const char *text)
{
	make(BE_MVP_RECORD_LINE, domain, time, 0U);
	memcpy(record.payload + WORD, text, strlen(text));
	record.length = WORD + strlen(text);
}

static void make_pong(be_u32 domain, be_u64 time)
{
	make(BE_MVP_RECORD_PONG, domain, time, BE_MVP_PONG_WORDS);
	set_body(BE_MVP_PONG_SENT, time - 2U);
	set_body(BE_MVP_PONG_RECEIVED, time - 1U);
	set_body(BE_MVP_PONG_SPV, 1U);
}

static void make_shutdown(be_u32 domain, be_u64 time)
{
	make(BE_MVP_RECORD_SHUTDOWN, domain, time, BE_MVP_SHUTDOWN_WORDS);
	set_body(BE_MVP_SHUTDOWN_LINES, lines[domain]);
	set_body(BE_MVP_SHUTDOWN_RING_PEAK, 0x1000U);
	set_body(BE_MVP_SHUTDOWN_ENTERED, entered[domain]);
	set_body(BE_MVP_SHUTDOWN_DENIALS, denials[domain]);
	set_body(BE_MVP_SHUTDOWN_MGMT, requests[domain]);
}

static void make_request(be_u32 domain, be_u64 fid, be_u64 target)
{
	make(BE_MVP_RECORD_MGMT_REQUEST, domain, tick(domain),
	     BE_MVP_MGMT_REQUEST_WORDS);
	set_body(BE_MVP_MGMT_REQUEST_FID, fid);
	set_body(BE_MVP_MGMT_REQUEST_TARGET, target);
	set_body(BE_MVP_MGMT_REQUEST_SEQ, requests[domain] + 1U);
	set_body(BE_MVP_MGMT_REQUEST_RUN, runs[domain]);
	set_body(BE_MVP_MGMT_REQUEST_BITS, 0U);
}

static void make_transition(be_u32 type, be_u32 domain, be_u64 by,
			    be_u64 run)
{
	make(type, domain, tick(domain), BE_MVP_PAUSED_WORDS);
	set_body(BE_MVP_PAUSED_EXITS, 0x40U);
	set_body(BE_MVP_PAUSED_BY, by);
	set_body(BE_MVP_PAUSED_RUN, run);
}

/* VS domain 1's DENIAL @seq: a load outside its window, unmapped. */
static void make_denial(be_u64 seq)
{
	be_u64 time = tick(1U);

	make(BE_MVP_RECORD_DENIAL, 1U, time, BE_MVP_DENIAL_WORDS);
	set_body(BE_MVP_DENIAL_SEQ, seq);
	set_body(BE_MVP_DENIAL_CAUSE, BE_MVP_SCAUSE_LOAD_GUEST_PAGE_FAULT);
	set_body(BE_MVP_DENIAL_KIND, BE_MVP_DENIAL_UNMAPPED);
	set_body(BE_MVP_DENIAL_GPA, PROBE_GPA);
	set_body(BE_MVP_DENIAL_HTVAL, PROBE_GPA >> 2);
	set_body(BE_MVP_DENIAL_STVAL, DENY_VA);
	set_body(BE_MVP_DENIAL_INJECTED, 5U);
	set_body(BE_MVP_DENIAL_EXIT, time);
}

/* RESTARTED from @domain at @time: its new run entered at @at, after
 * stamps one apart from @from, with its earlier run's totals. */
static void make_restarted(be_u32 domain, be_u64 time, be_u64 from,
			   be_u64 at)
{
	be_u64 index;

	make(BE_MVP_RECORD_RESTARTED, domain, time, BE_MVP_RESTARTED_WORDS);
	set_body(BE_MVP_RESTARTED_RUN, runs[domain]);
	set_body(BE_MVP_RESTARTED_BY, domain);
	set_body(BE_MVP_RESTARTED_ENTERED, at);
	set_body(BE_MVP_RESTARTED_DROPPED, 0U);
	set_body(BE_MVP_RESTARTED_INPUT_DROPPED, 0U);
	for (index = 0U; index < BE_MVP_RESTART_STAMPS; ++index)
		set_body(BE_MVP_RESTARTED_TAKEN + index, from + index);
	set_body(BE_MVP_RESTARTED_TOTALS + BE_MVP_SHUTDOWN_ENTERED,
		 entered[domain]);
	set_body(BE_MVP_RESTARTED_TOTALS + BE_MVP_SHUTDOWN_LINES,
		 lines[domain]);
	set_body(BE_MVP_RESTARTED_TOTALS + BE_MVP_SHUTDOWN_DENIALS,
		 denials[domain]);
	set_body(BE_MVP_RESTARTED_TOTALS + BE_MVP_SHUTDOWN_MGMT,
		 requests[domain]);
}

/* VS domain 1's RESTARTED at its next tick: entered then, its stamps just
 * before, after the last record that hart 0 took from it. */
static void restarted_next(void)
{
	be_u64 at = tick(1U);

	make_restarted(1U, at, at - 8U, at);
}

static enum be_mvp_step apply(be_u32 domain)
{
	return be_mvp_control_record(&ctl, domain, &record, &result);
}

static void expect(be_u32 domain, enum be_mvp_step step)
{
	CHECK(apply(domain) == step);
	CHECK(result.step == step && result.failure == CLASS_NONE &&
	      ctl.failed == 0U);
}

/* The record under test refused: the loop failed as @failure. */
static void refused(be_u32 domain, enum be_mvp_class failure)
{
	CHECK(apply(domain) == STEP_INVALID);
	CHECK(result.step == STEP_INVALID && result.failure == failure);
	CHECK(ctl.failed == 1U && ctl.failure == failure);
}

/* A fresh loop with @count grants and the restart attribute @mask; the
 * scenario's bindings. */
static void fresh_with(const struct be_mvp_mgmt_grant *table, be_u64 count,
		       be_u64 mask)
{
	be_u32 domain;

	be_mvp_control_init(&ctl, START, BE_MVP_RUN_BUDGET,
			    BE_MVP_READY_TICKS);
	CHECK(be_mvp_control_channel(&ctl, maps, &no_channel) == 1);
	CHECK(be_mvp_control_mgmt(&ctl, &mgmt, table, count, 1) == 1);
	CHECK(be_mvp_control_restart(&ctl, mask) == 1);
	CHECK(mgmt.restartable == mask);
	CHECK(be_mvp_control_notify(&ctl, bindings,
				    BE_MVP_SCENARIO_NOTIFY_BINDINGS) == 1);
	CHECK(mgmt.bindings == bindings &&
	      mgmt.binding_count == BE_MVP_SCENARIO_NOTIFY_BINDINGS);
	for (domain = 0U; domain < BE_MVP_DOMAINS; ++domain) {
		times[domain] = START + 0x100U * (domain + 1U);
		runs[domain] = 1U;
		entered[domain] = 0U;
		lines[domain] = 0U;
		denials[domain] = 0U;
		requests[domain] = 0U;
	}
}

/* VS domain @domain through READY, ENTERED, its first LINE and its
 * PONG: running, at its run 1. */
static void drive(be_u32 domain)
{
	CHECK(be_mvp_control_started(&ctl, domain, harts[domain]) == 1);
	CHECK(ctl.domain[domain].run == 1U);
	make(BE_MVP_RECORD_READY, domain, tick(domain), BE_MVP_READY_WORDS);
	expect(domain, BE_MVP_STEP_READY);
	entered[domain] = tick(domain);
	make(BE_MVP_RECORD_ENTERED, domain, entered[domain],
	     BE_MVP_ENTERED_WORDS);
	expect(domain, BE_MVP_STEP_ENTERED);
	make_line(domain, tick(domain), "first");
	expect(domain, BE_MVP_STEP_LINE);
	CHECK(result.ping == 1U);
	++lines[domain];
	make_pong(domain, tick(domain));
	expect(domain, BE_MVP_STEP_PONG);
}

/* restart's loop, both VS domains running. */
static void both(void)
{
	SCENARIO();
	fresh_with(grants, BE_MVP_SCENARIO_GRANTS, BE_MVP_SCENARIO_RESTARTABLE);
	drive(0U);
	drive(1U);
}

/* @domain's request, applied; the step. */
static enum be_mvp_step ask(be_u32 domain, be_u64 fid, be_u64 target)
{
	make_request(domain, fid, target);
	if (apply(domain) != STEP_INVALID)
		++requests[domain];
	return result.step;
}

/* @domain's request answered at once: @code, shown as @shown. */
static void decided(be_u32 domain, be_u64 fid, be_u64 target, long code,
		    enum be_mvp_target_state shown)
{
	CHECK(ask(domain, fid, target) == BE_MVP_STEP_MGMT);
	CHECK(result.answer == 1U && result.requester == domain &&
	      result.seq == requests[domain] && result.fid == fid &&
	      result.target == target && result.result == code &&
	      result.shown == shown && result.failure == CLASS_NONE &&
	      result.run == runs[domain]);
	CHECK(mgmt.domain[domain].awaiting == 0U && ctl.failed == 0U);
}

/* VS domain 1's own reboot decided: its restart, at the next run. */
static void restart_decided(be_u64 fid)
{
	CHECK(ask(1U, fid, 1U) == BE_MVP_STEP_RESTART);
	CHECK(result.answer == 0U && result.requester == 1U &&
	      result.seq == requests[1] && result.fid == fid &&
	      result.target == 1U && result.run == runs[1] &&
	      result.target_run == runs[1] + 1U &&
	      result.failure == CLASS_NONE && ctl.failed == 0U);
	CHECK(ctl.domain[1].run == runs[1] + 1U &&
	      ctl.domain[1].restarting == 1U &&
	      ctl.domain[1].restart_posted == 0U &&
	      ctl.domain[1].marks[0] == ALL_ONES &&
	      ctl.domain[1].marks[1] == ALL_ONES &&
	      ctl.domain[1].phase == BE_MVP_DOMAIN_ENTERED);
	CHECK(mgmt.domain[1].pending == 1U && mgmt.domain[1].by == 1U &&
	      mgmt.domain[1].fid == fid && mgmt.domain[1].seq == requests[1] &&
	      mgmt.domain[1].run == runs[1] &&
	      mgmt.domain[1].target_run == runs[1] + 1U &&
	      mgmt.domain[1].awaiting == 1U);
	runs[1] += 1U;
}

/* The marks at @heads, and RESTART's words once VS domain 0's ring is
 * taken to @place. */
static void restart_sent(be_u64 head, be_u64 place)
{
	be_u64 heads[BE_MVP_DOMAINS] = { head, ALL_ONES };
	be_u64 places[BE_MVP_DOMAINS] = { place, 0U };
	be_u64 words[BE_MVP_RESTART_WORDS] = { ALL_ONES, ALL_ONES };

	CHECK(be_mvp_control_marks(&ctl, 1U, heads) == 1);
	CHECK(be_mvp_control_restart_due(&ctl, 1U, places, words) == 1);
	CHECK(words[BE_MVP_RESTART_BY] == 1U &&
	      words[BE_MVP_RESTART_RUN] == runs[1] &&
	      ctl.domain[1].restart_posted == 1U);
}

/* -------------------------------------------------------------- tests */

static void test_constants(void)
{
	SCENARIO();
	CHECK(BE_MVP_SBI_IMPL_VERSION == 5U &&
	      BE_MVP_SBI_IMPL_VERSION_MGMT == 7U);
	CHECK(BE_MVP_MGMT_REBOOT == 0x100U && COLD == 0x101U &&
	      WARM == 0x102U && BE_MVP_RUN_MAX == BE_U64_C(0xffffffff));
	CHECK(BE_MVP_MGMT_IS_REBOOT(COLD) && BE_MVP_MGMT_IS_REBOOT(WARM));
	CHECK(!BE_MVP_MGMT_IS_REBOOT(BE_MVP_MGMT_REBOOT) &&
	      !BE_MVP_MGMT_IS_REBOOT(BE_U64_C(0x103)) &&
	      !BE_MVP_MGMT_IS_REBOOT(PAUSE) &&
	      !BE_MVP_MGMT_IS_REBOOT(TERMINATE) &&
	      !BE_MVP_MGMT_IS_REBOOT(BE_U64_C(1)) &&
	      !BE_MVP_MGMT_IS_REBOOT(BE_U64_C(0x10101)) &&
	      !BE_MVP_MGMT_IS_REBOOT(ALL_ONES));
	CHECK(BE_MVP_MGMT_PAUSE == 1U && BE_MVP_MGMT_TERMINATE == 2U &&
	      BE_MVP_MGMT_ENTER == 4U && BE_MVP_MGMT_RESTART == 8U);
	CHECK(BE_MVP_SBI_MGMT_PAUSE == 0U && BE_MVP_SBI_MGMT_TERMINATE == 1U &&
	      BE_MVP_SBI_MGMT_RESUME == 2U && BE_MVP_SBI_MGMT_RESTART == 3U &&
	      !BE_MVP_MGMT_IS_REBOOT(BE_MVP_SBI_MGMT_RESUME) &&
	      !BE_MVP_MGMT_IS_REBOOT(BE_MVP_SBI_MGMT_RESTART));
	CHECK(BE_MVP_RECORD_RESTART == 17 && BE_MVP_RECORD_RESTARTED == 18 &&
	      BE_MVP_RECORD_RESUME == 19 && BE_MVP_RECORD_RESUMED == 20 &&
	      BE_MVP_RECORD_NOTIFY == 21 && BE_MVP_RECORD_NOTIFIED == 22 &&
	      BE_MVP_RECORD_COUNT == 23);
	/* The notifications (4.7): NOTIFY in, NOTIFIED out, neither an
	 * input record nor one that carries the run first. */
	CHECK(BE_MVP_SBI_MGMT_NOTIFY == 4U && BE_MVP_SBI_MGMT_TAKE == 5U &&
	      !BE_MVP_MGMT_IS_REBOOT(BE_MVP_SBI_MGMT_NOTIFY) &&
	      !BE_MVP_MGMT_IS_REBOOT(BE_MVP_SBI_MGMT_TAKE));
	CHECK((BE_MVP_RECORDS_INBOUND &
	       BE_MVP_RECORD_BIT(BE_MVP_RECORD_NOTIFY)) != 0U &&
	      (BE_MVP_RECORDS_OUTBOUND &
	       BE_MVP_RECORD_BIT(BE_MVP_RECORD_NOTIFY)) == 0U &&
	      (BE_MVP_RECORDS_OUTBOUND &
	       BE_MVP_RECORD_BIT(BE_MVP_RECORD_NOTIFIED)) != 0U &&
	      (BE_MVP_RECORDS_INBOUND &
	       BE_MVP_RECORD_BIT(BE_MVP_RECORD_NOTIFIED)) == 0U &&
	      ((BE_MVP_RECORDS_INPUT | BE_MVP_RECORDS_RUN) &
	       (BE_MVP_RECORD_BIT(BE_MVP_RECORD_NOTIFY) |
		BE_MVP_RECORD_BIT(BE_MVP_RECORD_NOTIFIED))) == 0U);
	CHECK(BE_MVP_NOTIFY_SENDER == 0U && BE_MVP_NOTIFY_SENDER_RUN == 1U &&
	      BE_MVP_NOTIFY_BITS == 2U && BE_MVP_NOTIFY_RUN == 3U &&
	      BE_MVP_NOTIFY_TAG == 4U && BE_MVP_NOTIFY_WORDS == 5U &&
	      BE_MVP_NOTIFIED_RUN == 0U && BE_MVP_NOTIFIED_SENDER == 1U &&
	      BE_MVP_NOTIFIED_SENDER_RUN == 2U &&
	      BE_MVP_NOTIFIED_BITS == 3U && BE_MVP_NOTIFIED_TAG == 4U &&
	      BE_MVP_NOTIFIED_WORDS == 5U &&
	      BE_MVP_NOTIFY_TAG_SENDER == 0U &&
	      BE_MVP_NOTIFY_TAG_NOTICE == 1U);
	CHECK((BE_MVP_RECORDS_OUTBOUND &
	       BE_MVP_RECORD_BIT(BE_MVP_RECORD_RESTARTED)) != 0U &&
	      (BE_MVP_RECORDS_OUTBOUND &
	       BE_MVP_RECORD_BIT(BE_MVP_RECORD_RESTART)) == 0U &&
	      (BE_MVP_RECORDS_INBOUND &
	       BE_MVP_RECORD_BIT(BE_MVP_RECORD_RESTART)) != 0U &&
	      (BE_MVP_RECORDS_INBOUND &
	       BE_MVP_RECORD_BIT(BE_MVP_RECORD_RESTARTED)) == 0U &&
	      (BE_MVP_RECORDS_INBOUND & BE_MVP_RECORDS_OUTBOUND) == 0U);
	CHECK((BE_MVP_RECORDS_OUTBOUND &
	       BE_MVP_RECORD_BIT(BE_MVP_RECORD_RESUMED)) != 0U &&
	      (BE_MVP_RECORDS_OUTBOUND &
	       BE_MVP_RECORD_BIT(BE_MVP_RECORD_RESUME)) == 0U &&
	      (BE_MVP_RECORDS_INBOUND &
	       BE_MVP_RECORD_BIT(BE_MVP_RECORD_RESUME)) != 0U &&
	      (BE_MVP_RECORDS_INBOUND &
	       BE_MVP_RECORD_BIT(BE_MVP_RECORD_RESUMED)) == 0U &&
	      (BE_MVP_RECORDS_INPUT &
	       (BE_MVP_RECORD_BIT(BE_MVP_RECORD_RESUME) |
		BE_MVP_RECORD_BIT(BE_MVP_RECORD_RESUMED))) == 0U);
	CHECK(BE_MVP_RECORDS_RUN ==
	      (BE_MVP_RECORD_BIT(BE_MVP_RECORD_LINE) |
	       BE_MVP_RECORD_BIT(BE_MVP_RECORD_PONG) |
	       BE_MVP_RECORD_BIT(BE_MVP_RECORD_SHUTDOWN) |
	       BE_MVP_RECORD_BIT(BE_MVP_RECORD_FAIL) |
	       BE_MVP_RECORD_BIT(BE_MVP_RECORD_DENIAL)) &&
	      (BE_MVP_RECORDS_RUN & ~BE_MVP_RECORDS_OUTBOUND) == 0U);
	CHECK(BE_MVP_SHUTDOWN_TAKE == 16U && BE_MVP_SHUTDOWN_WORDS == 17U &&
	      BE_MVP_FAIL_DETAIL_WORDS == 7U && BE_MVP_FAIL_MAX_WORDS == 8U);
	CHECK(BE_MVP_MGMT_REQUEST_FID == 0U &&
	      BE_MVP_MGMT_REQUEST_TARGET == 1U &&
	      BE_MVP_MGMT_REQUEST_SEQ == 2U && BE_MVP_MGMT_REQUEST_RUN == 3U &&
	      BE_MVP_MGMT_REQUEST_BITS == 4U &&
	      BE_MVP_MGMT_REQUEST_WORDS == 5U);
	CHECK(BE_MVP_MGMT_RESULT_CODE == 0U && BE_MVP_MGMT_RESULT_SEQ == 1U &&
	      BE_MVP_MGMT_RESULT_RUN == 2U &&
	      BE_MVP_MGMT_RESULT_TARGET_RUN == 3U &&
	      BE_MVP_MGMT_RESULT_WORDS == 4U);
	CHECK(BE_MVP_PAUSE_BY == 0U && BE_MVP_PAUSE_RUN == 1U &&
	      BE_MVP_PAUSE_WORDS == 2U && BE_MVP_TERMINATE_BY == 0U &&
	      BE_MVP_TERMINATE_RUN == 1U && BE_MVP_TERMINATE_WORDS == 2U);
	CHECK(BE_MVP_PAUSED_EXITS == 0U && BE_MVP_PAUSED_BY == 1U &&
	      BE_MVP_PAUSED_RUN == 2U && BE_MVP_PAUSED_WORDS == 3U &&
	      BE_MVP_TERMINATED_EXITS == 0U && BE_MVP_TERMINATED_BY == 1U &&
	      BE_MVP_TERMINATED_RUN == 2U && BE_MVP_TERMINATED_WORDS == 3U);
	CHECK(BE_MVP_RESTART_BY == 0U && BE_MVP_RESTART_RUN == 1U &&
	      BE_MVP_RESTART_WORDS == 2U);
	CHECK(BE_MVP_RESUME_BY == 0U && BE_MVP_RESUME_RUN == 1U &&
	      BE_MVP_RESUME_WORDS == 2U && BE_MVP_RESUMED_EXITS == 0U &&
	      BE_MVP_RESUMED_BY == 1U && BE_MVP_RESUMED_RUN == 2U &&
	      BE_MVP_RESUMED_WORDS == 3U);
	CHECK(BE_MVP_RESTARTED_RUN == 0U && BE_MVP_RESTARTED_BY == 1U &&
	      BE_MVP_RESTARTED_ENTERED == 2U &&
	      BE_MVP_RESTARTED_DROPPED == 3U &&
	      BE_MVP_RESTARTED_INPUT_DROPPED == 4U &&
	      BE_MVP_RESTARTED_TAKEN == 5U && BE_MVP_RESTARTED_CLEARED == 6U &&
	      BE_MVP_RESTARTED_PLACED == 7U && BE_MVP_RESTARTED_HASHED == 8U &&
	      BE_MVP_RESTARTED_TOTALS == 9U && BE_MVP_RESTART_STAMPS == 4U &&
	      BE_MVP_RESTARTED_WORDS == 26U);
	CHECK(BE_MVP_RUN_WORD_BYTES == 8U && BE_MVP_CONSOLE_LINE_BYTES == 248U &&
	      BE_MVP_PRINT_LINE_BYTES == 260U);
	CHECK(strcmp(be_mvp_class_name(BE_MVP_CLASS_RUN), "run") == 0 &&
	      strcmp(be_mvp_class_name(BE_MVP_CLASS_RESTART), "restart") == 0 &&
	      BE_MVP_CLASS_RESTART + 1 == BE_MVP_CLASS_COUNT);
	CHECK(BE_MVP_TARGET_RESTARTING + 1 == BE_MVP_TARGET_RESTARTED &&
	      BE_MVP_TARGET_STALE + 1 == BE_MVP_TARGET_COUNT);

	/* The copy's form and the published words' places (4.3). */
	SCENARIO();
	CHECK(BE_MVP_RESTART_PRISTINE_BYTES == BE_U64_C(0x400000) &&
	      BE_MVP_RESTART_PRISTINE_DTB_OFFSET == BE_U64_C(0x3ff000) &&
	      BE_MVP_RESTART_PRISTINE_IMAGE_MAX == BE_U64_C(0x3ff000) &&
	      BE_MVP_RESTART_PRISTINE_DTB_MAX == BE_U64_C(0x1000));
	CHECK(BE_MVP_RESTART_PUBLISHED_OFFSET == BE_U64_C(0x800) &&
	      sizeof(struct be_mvp_published_page) <= 0x800U &&
	      sizeof(struct be_mvp_restart_published) == 0x90U &&
	      __builtin_offsetof(struct be_mvp_restart_published,
				 bound_bits) == 0x70U &&
	      __builtin_offsetof(struct be_mvp_restart_published,
				 bound_restart) == 0x80U);
	CHECK(BE_MVP_SCENARIO_RESTART == 1 &&
	      BE_MVP_SCENARIO_RESTARTABLE == 0x2U &&
	      BE_MVP_SCENARIO_PRISTINE_DTB_OFFSET ==
		      BE_MVP_RESTART_PRISTINE_DTB_OFFSET &&
	      BE_MVP_SCENARIO_PRISTINE_IMAGE_MAX ==
		      BE_MVP_RESTART_PRISTINE_IMAGE_MAX);
	/* VS domain 1's copy, naturally aligned; VS domain 0 has none. */
	CHECK(pristine[0].hpa == 0U && pristine[0].bytes == 0U &&
	      pristine[1].bytes == BE_MVP_RESTART_PRISTINE_BYTES &&
	      pristine[1].hpa != 0U &&
	      pristine[1].hpa % BE_MVP_RESTART_PRISTINE_BYTES == 0U);
	/* restart's grant: VS domain 0 to 1, the policy's four words. */
	CHECK(BE_MVP_SCENARIO_GRANTS == 1U && grants[0].from == 0U &&
	      grants[0].to == 1U &&
	      grants[0].permissions ==
		      (BE_MVP_MGMT_PAUSE | BE_MVP_MGMT_TERMINATE |
		       BE_MVP_MGMT_ENTER | BE_MVP_MGMT_RESTART));
	/* Its bindings (4.7): each way, 32 bits; VS domain 1's to VS
	 * domain 0 with bit 63 for its restart, apart from its bits. */
	CHECK(BE_MVP_SCENARIO_NOTIFY_BINDINGS == 2U &&
	      bindings[0].from == 0U && bindings[0].to == 1U &&
	      bindings[0].bits == BE_U64_C(0xffffffff) &&
	      bindings[0].restart == 0U && bindings[1].from == 1U &&
	      bindings[1].to == 0U &&
	      bindings[1].bits == BE_U64_C(0xffffffff) &&
	      bindings[1].restart == NOTICE_BIT &&
	      (bindings[1].bits & bindings[1].restart) == 0U);
}

static int pair(be_u64 target, be_u64 bytes, be_u64 gpa)
{
	return be_mvp_restart_pair_valid(WINDOW_HPA, WINDOW_BYTES, WINDOW_GPA,
					 target, bytes, gpa);
}

/* The destination pair's check (4.3) at each edge. */
static void test_pair(void)
{
	SCENARIO();
	CHECK(pair(WINDOW_HPA + 0x200000U, 0x1000U, WINDOW_GPA + 0x200000U));
	CHECK(pair(WINDOW_HPA, WINDOW_BYTES, WINDOW_GPA));
	CHECK(pair(WINDOW_HPA, 1U, WINDOW_GPA));
	CHECK(pair(WINDOW_HPA + WINDOW_BYTES - 1U, 1U,
		   WINDOW_GPA + WINDOW_BYTES - 1U));
	CHECK(pair(WINDOW_HPA + WINDOW_BYTES - 0x1000U, 0x1000U,
		   WINDOW_GPA + WINDOW_BYTES - 0x1000U));
	/* Empty, too long, before, past the end, or at another offset. */
	CHECK(!pair(WINDOW_HPA, 0U, WINDOW_GPA));
	CHECK(!pair(WINDOW_HPA, WINDOW_BYTES + 1U, WINDOW_GPA));
	CHECK(!pair(WINDOW_HPA - 1U, 0x1000U, WINDOW_GPA));
	CHECK(!pair(WINDOW_HPA + WINDOW_BYTES - 0xfffU, 0x1000U,
		    WINDOW_GPA + WINDOW_BYTES - 0xfffU));
	CHECK(!pair(WINDOW_HPA + WINDOW_BYTES, 1U, WINDOW_GPA + WINDOW_BYTES));
	CHECK(!pair(WINDOW_HPA + 0x200000U, 0x1000U, WINDOW_GPA + 0x201000U));
	CHECK(!pair(WINDOW_HPA + 0x200000U, 0x1000U, WINDOW_GPA + 0x1ff000U));
	CHECK(!pair(WINDOW_HPA, 0x1000U, WINDOW_GPA - 0x1000U));
	CHECK(!pair(WINDOW_HPA, 0x1000U, 0U));
	/* No sum wraps. */
	CHECK(!pair(ALL_ONES - 0xfffU, 0x1000U, ALL_ONES - 0xfffU));
	CHECK(!pair(WINDOW_HPA, ALL_ONES, WINDOW_GPA));
	CHECK(!pair(ALL_ONES, 1U, WINDOW_GPA + (ALL_ONES - WINDOW_HPA)));
	CHECK(be_mvp_restart_pair_valid(0U, ALL_ONES, 0U, 0U, ALL_ONES, 0U));
	CHECK(!be_mvp_restart_pair_valid(1U, ALL_ONES, 0U, 0U, 1U, 0U));
}

/* Step 6's DETAIL words: a digest's first eight bytes, the first byte the
 * most significant. */
static void test_digest_word(void)
{
	static const be_u8 digest[BE_MVP_SHA256_BYTES] = {
		0x01U, 0x23U, 0x45U, 0x67U, 0x89U, 0xabU, 0xcdU, 0xefU, 0xffU,
	};
	static const be_u8 high[BE_MVP_SHA256_BYTES] = {
		0xffU, 0xffU, 0xffU, 0xffU, 0xffU, 0xffU, 0xffU, 0xffU,
	};
	static const be_u8 zero[BE_MVP_SHA256_BYTES];

	SCENARIO();
	CHECK(be_mvp_restart_digest_word(digest) ==
	      BE_U64_C(0x0123456789abcdef));
	CHECK(be_mvp_restart_digest_word(high) == ALL_ONES);
	CHECK(be_mvp_restart_digest_word(zero) == 0U);
}

/* Step 9's comparison: every word of the reset's readback but sip, hip,
 * hgeip, and vsip (words 8, 15, 21, and 31), which follow time. */
static void test_reset_mismatch(void)
{
	struct be_r3_hs_state first;
	struct be_r3_hs_state now;
	be_u64 *a = (be_u64 *)(void *)&first;
	be_u64 *b = (be_u64 *)(void *)&now;
	be_u32 index;

	SCENARIO();
	CHECK(__builtin_offsetof(struct be_r3_hs_state, sip) == 8U * WORD &&
	      __builtin_offsetof(struct be_r3_hs_state, hip) == 15U * WORD &&
	      BE_MVP_RESTART_RESET_HVIP == 16U &&
	      __builtin_offsetof(struct be_r3_hs_state, hgeip) == 21U * WORD &&
	      __builtin_offsetof(struct be_r3_hs_state, vsip) == 31U * WORD &&
	      sizeof(first) == BE_MVP_RESTART_RESETS * WORD);
	for (index = 0U; index < BE_MVP_RESTART_RESETS; ++index)
		a[index] = b[index] = 0x1000U + index;
	CHECK(be_mvp_restart_reset_mismatch(&first, &now) ==
	      BE_MVP_RESTART_RESETS);
	for (index = 0U; index < BE_MVP_RESTART_RESETS; ++index) {
		int apart = index == 8U || index == 15U || index == 21U ||
			    index == 31U || index == 16U;

		b[index] ^= BE_U64_C(1) << 63;
		CHECK(be_mvp_restart_reset_mismatch(&first, &now) ==
		      (apart ? BE_MVP_RESTART_RESETS : index));
		b[index] ^= BE_U64_C(1) << 63;
	}
	/* hvip: its VS bits alone, not the HS bits that QEMU shows. */
	for (index = 0U; index < 64U; ++index) {
		b[16] = a[16] ^ (BE_U64_C(1) << index);
		CHECK(be_mvp_restart_reset_mismatch(&first, &now) ==
		      (index == 2U || index == 6U || index == 10U ?
		       16U : BE_MVP_RESTART_RESETS));
	}
	b[16] = a[16];
	/* The four apart all differ at once; then the first of two. */
	b[8] = b[15] = b[21] = b[31] = ALL_ONES;
	CHECK(be_mvp_restart_reset_mismatch(&first, &now) ==
	      BE_MVP_RESTART_RESETS);
	b[20] ^= 1U;
	b[3] ^= 1U;
	CHECK(be_mvp_restart_reset_mismatch(&first, &now) == 3U);
}

#define POINT_RECORD		BE_U64_C(0x102006000)
#define POINT_VECTOR		BE_U64_C(0x102000100)
#define POINT_HEDELEG		BE_U64_C(0xb15c)
#define POINT_HGATP		BE_U64_C(0x8000200000102050)

/*
 * Step 17's rules (4.7), as the tail's constants for restart's images give
 * them (mvp-trap.S): each word's checked bits, the value that they must
 * hold, and the bits that no rule reads, set in every word here.
 */
static const struct {
	be_u64 value;
	be_u64 checked;
	be_u64 free;
} point_rules[BE_MVP_RESTART_POINTS] = {
	{ POINT_RECORD, ALL_ONES, 0U },			/* sscratch */
	{ 0U, ALL_ONES, 0U },				/* satp */
	{ POINT_VECTOR, ALL_ONES, 0U },			/* stvec */
	{ 0x22U, ALL_ONES, 0U },			/* sie */
	{ 0x80U, 0x73f280U, ~BE_U64_C(0x73f280) },	/* hstatus */
	{ POINT_HEDELEG, ALL_ONES, 0U },		/* hedeleg */
	{ 0x44U, ALL_ONES, 0U },			/* hideleg */
	{ 0U, ~BE_U64_C(0x44), 0x44U },			/* hie */
	{ 0U, 0x440U, ~BE_U64_C(0x440) },		/* hvip */
	{ 0x2U, ALL_ONES, 0U },				/* hcounteren */
	{ 0U, ALL_ONES, 0U },				/* htimedelta */
	{ BE_U64_C(1) << 63, ALL_ONES, 0U },		/* henvcfg */
	{ 0U, ALL_ONES, 0U },				/* hgeie */
	{ POINT_HGATP, ALL_ONES, 0U },			/* hgatp */
	{ 0U, 0xde622U, ~BE_U64_C(0xde622) },		/* sstatus */
};

static be_u32 point(const be_u64 *words, be_u64 *wanted)
{
	return be_mvp_restart_point_check(words, POINT_RECORD, POINT_VECTOR,
					  POINT_HEDELEG, POINT_HGATP, wanted);
}

/* Step 17's check: each bit that a rule reads fails its word alone, the
 * rule's value wanted; no other bit fails; the first failing word named. */
static void test_point(void)
{
	be_u64 words[BE_MVP_RESTART_POINTS];
	be_u64 wanted;
	be_u32 index;
	be_u32 bit;

	SCENARIO();
	for (index = 0U; index < BE_MVP_RESTART_POINTS; ++index)
		words[index] = point_rules[index].value |
			       point_rules[index].free;
	wanted = 7U;
	CHECK(point(words, &wanted) == BE_MVP_RESTART_POINTS && wanted == 7U);
	for (index = 0U; index < BE_MVP_RESTART_POINTS; ++index)
		for (bit = 0U; bit < 64U; ++bit) {
			be_u64 mask = BE_U64_C(1) << bit;
			int read = (point_rules[index].checked & mask) != 0U;

			words[index] ^= mask;
			wanted = 7U;
			CHECK(point(words, &wanted) ==
			      (read ? index : BE_MVP_RESTART_POINTS));
			CHECK(wanted == (read ? point_rules[index].value : 7U));
			words[index] ^= mask;
		}
	words[9] ^= 1U;
	words[2] ^= 1U;
	CHECK(point(words, &wanted) == 2U && wanted == POINT_VECTOR);
}

static long decide(const struct be_mvp_mgmt_grant *table, be_u64 count,
		   be_u64 requester, be_u64 fid, be_u64 target,
		   enum be_mvp_target_state state, be_u64 mask)
{
	return be_mvp_mgmt_decide(table, count, requester, fid, target, state,
				  mask, bindings,
				  BE_MVP_SCENARIO_NOTIFY_BINDINGS, 0U);
}

/* A notify of @bits decided against @table's @count bindings, with every
 * grant that restart's header seals and its restart attribute. */
static long notify_decide(const struct be_mvp_notify_binding *table,
			  be_u64 count, be_u64 requester, be_u64 target,
			  enum be_mvp_target_state state, be_u64 bits)
{
	return be_mvp_mgmt_decide(grants, BE_MVP_SCENARIO_GRANTS, requester,
				  BE_MVP_SBI_MGMT_NOTIFY, target, state,
				  BE_MVP_SCENARIO_RESTARTABLE, table, count,
				  bits);
}

/* The decision (4.4): a VS domain's own reboot needs its restart
 * attribute, never a grant; the new states are not running. */
static void test_decide(void)
{
	static const struct be_mvp_mgmt_grant words_only[1] = {
		{ 0U, 1U, BE_MVP_MGMT_ENTER | BE_MVP_MGMT_RESTART },
	};
	static const struct be_mvp_mgmt_grant everything[2] = {
		{ 0U, 1U, ALL_ONES }, { 1U, 0U, ALL_ONES },
	};
	static const be_u64 reboots[2] = { COLD, WARM };
	static const enum be_mvp_target_state stopped[] = {
		BE_MVP_TARGET_PAUSED, BE_MVP_TARGET_TERMINATED,
		BE_MVP_TARGET_SHUTDOWN, BE_MVP_TARGET_PENDING,
		BE_MVP_TARGET_RESTARTING, BE_MVP_TARGET_RESTARTED,
		BE_MVP_TARGET_STALE,
	};
	be_u64 index;
	be_u64 state;

	SCENARIO();
	for (index = 0U; index < 2U; ++index) {
		be_u64 fid = reboots[index];

		CHECK(decide(grants, 1U, 1U, fid, 1U, BE_MVP_TARGET_RUNNING,
			     0x2U) == DELIVER);
		CHECK(decide(grants, 1U, 1U, fid, 1U, BE_MVP_TARGET_RUNNING,
			     0x3U) == DELIVER);
		CHECK(decide(grants, 1U, 1U, fid, 1U, BE_MVP_TARGET_RUNNING,
			     0x1U) == DENIED);
		CHECK(decide(grants, 1U, 1U, fid, 1U, BE_MVP_TARGET_RUNNING,
			     0U) == DENIED);
		CHECK(decide(grants, 1U, 0U, fid, 0U, BE_MVP_TARGET_RUNNING,
			     0x2U) == DENIED);
		CHECK(decide(grants, 1U, 0U, fid, 0U, BE_MVP_TARGET_RUNNING,
			     0x1U) == DELIVER);
		/* Never another VS domain's reboot, whatever is granted. */
		CHECK(decide(grants, 1U, 0U, fid, 1U, BE_MVP_TARGET_RUNNING,
			     0x3U) == DENIED);
		CHECK(decide(everything, 2U, 1U, fid, 0U,
			     BE_MVP_TARGET_RUNNING, 0x3U) == DENIED);
		CHECK(decide(grants, 1U, 1U, fid, 2U, BE_MVP_TARGET_RUNNING,
			     0x3U) == BE_MVP_SBI_ERR_INVALID_PARAM);
		/* No table: the attribute alone; a bad table does not
		 * matter to it. */
		CHECK(decide((const struct be_mvp_mgmt_grant *)0, 0U, 1U, fid,
			     1U, BE_MVP_TARGET_RUNNING, 0x2U) == DELIVER);
		CHECK(decide(grants, BE_MVP_MGMT_GRANTS_MAX + 1U, 1U, fid, 1U,
			     BE_MVP_TARGET_RUNNING, 0x2U) == DELIVER);
		CHECK(decide(grants, 1U, 2U, fid, 1U, BE_MVP_TARGET_RUNNING,
			     0x2U) == DENIED);
		for (state = 0U; state < BE_ARRAY_SIZE(stopped); ++state)
			CHECK(decide(grants, 1U, 1U, fid, 1U, stopped[state],
				     0x2U) == INVALID_STATE);
	}
	/* Only the reboot's two types. */
	CHECK(decide(grants, 1U, 1U, BE_MVP_MGMT_REBOOT, 1U,
		     BE_MVP_TARGET_RUNNING, 0x2U) ==
	      BE_MVP_SBI_ERR_NOT_SUPPORTED);
	CHECK(decide(grants, 1U, 1U, BE_U64_C(0x103), 1U,
		     BE_MVP_TARGET_RUNNING, 0x2U) ==
	      BE_MVP_SBI_ERR_NOT_SUPPORTED);
	/* The attribute grants no pause or terminate; enter and restart
	 * grant neither. */
	SCENARIO();
	CHECK(decide((const struct be_mvp_mgmt_grant *)0, 0U, 1U, PAUSE, 1U,
		     BE_MVP_TARGET_RUNNING, 0x3U) == DENIED);
	CHECK(decide(words_only, 1U, 0U, PAUSE, 1U, BE_MVP_TARGET_RUNNING,
		     0x2U) == DENIED);
	CHECK(decide(words_only, 1U, 0U, TERMINATE, 1U, BE_MVP_TARGET_RUNNING,
		     0x2U) == DENIED);
	CHECK(decide(grants, 1U, 0U, PAUSE, 1U, BE_MVP_TARGET_RUNNING, 0U) ==
	      DELIVER);
	CHECK(decide(grants, 1U, 0U, TERMINATE, 1U, BE_MVP_TARGET_PAUSED,
		     0U) == DELIVER);
	CHECK(decide(grants, 1U, 1U, PAUSE, 0U, BE_MVP_TARGET_RUNNING,
		     0x3U) == DENIED);
	for (state = 0U; state < BE_ARRAY_SIZE(stopped); ++state) {
		if (stopped[state] == BE_MVP_TARGET_PAUSED)
			continue;
		CHECK(decide(grants, 1U, 0U, PAUSE, 1U, stopped[state],
			     0x2U) == INVALID_STATE);
		CHECK(decide(grants, 1U, 0U, TERMINATE, 1U, stopped[state],
			     0x2U) == INVALID_STATE);
	}
}

/* The SRST rows (4.4): a restartable VS domain's reboot with reason none
 * is a request; every other row is today's. */
static void test_srst(void)
{
	static const be_u64 types[2] = { BE_MVP_SRST_TYPE_COLD_REBOOT,
					 BE_MVP_SRST_TYPE_WARM_REBOOT };
	be_u64 index;

	for (index = 0U; index < 2U; ++index) {
		SCENARIO();
		open_hart();
		CHECK(call(BE_MVP_SBI_EID_SRST, BE_MVP_SBI_SRST_SYSTEM_RESET,
			   types[index], BE_MVP_SRST_REASON_NONE) ==
		      BE_MVP_ACTION_MGMT);
		CHECK(outcome.fid == (BE_MVP_MGMT_REBOOT | types[index]) &&
		      outcome.target == 1U && outcome.error == 0 &&
		      outcome.value == 0U && outcome.resume_pc == ECALL_PC + 4U &&
		      outcome.failure == CLASS_NONE);
		CHECK(hart.counts.mgmt == 1U && hart.counts.srst == 0U &&
		      hart.counts.refused == 0U && hart.counts.exits == 1U &&
		      be_mvp_counts_sbi(&hart.counts) == 1U &&
		      hart.phase == BE_MVP_PHASE_RUNNING &&
		      hart.awaiting == 0U);
		/* VS domain 0's hart names itself. */
		open_hart();
		hart.domain = 0U;
		CHECK(call(BE_MVP_SBI_EID_SRST, BE_MVP_SBI_SRST_SYSTEM_RESET,
			   types[index], BE_MVP_SRST_REASON_NONE) ==
		      BE_MVP_ACTION_MGMT);
		CHECK(outcome.target == 0U);
		/* A failure's reboot, a VS domain not restartable, an image
		 * without the extension: today's terminal reboot. */
		open_hart();
		CHECK(call(BE_MVP_SBI_EID_SRST, BE_MVP_SBI_SRST_SYSTEM_RESET,
			   types[index], BE_MVP_SRST_REASON_FAILURE) ==
		      BE_MVP_ACTION_GUEST_REBOOT);
		CHECK(outcome.failure == BE_MVP_CLASS_GUEST_REBOOT &&
		      hart.counts.srst == 1U && hart.counts.mgmt == 0U);
		failed(BE_MVP_CLASS_GUEST_REBOOT);
		open_hart();
		hart.restartable = 0U;
		CHECK(call(BE_MVP_SBI_EID_SRST, BE_MVP_SBI_SRST_SYSTEM_RESET,
			   types[index], BE_MVP_SRST_REASON_NONE) ==
		      BE_MVP_ACTION_GUEST_REBOOT);
		failed(BE_MVP_CLASS_GUEST_REBOOT);
		open_hart();
		hart.restartable = 2U;
		CHECK(call(BE_MVP_SBI_EID_SRST, BE_MVP_SBI_SRST_SYSTEM_RESET,
			   types[index], BE_MVP_SRST_REASON_NONE) ==
		      BE_MVP_ACTION_GUEST_REBOOT);
		open_hart();
		hart.accept_mgmt = 0U;
		CHECK(call(BE_MVP_SBI_EID_SRST, BE_MVP_SBI_SRST_SYSTEM_RESET,
			   types[index], BE_MVP_SRST_REASON_NONE) ==
		      BE_MVP_ACTION_GUEST_REBOOT);
		/* Another function, or the type's high word set. */
		open_hart();
		CHECK(call(BE_MVP_SBI_EID_SRST, 1U, types[index],
			   BE_MVP_SRST_REASON_NONE) == BE_MVP_ACTION_RETURN);
		CHECK(outcome.error == BE_MVP_SBI_ERR_NOT_SUPPORTED &&
		      hart.counts.refused == 1U && hart.counts.mgmt == 0U);
		open_hart();
		CHECK(call(BE_MVP_SBI_EID_SRST, BE_MVP_SBI_SRST_SYSTEM_RESET,
			   types[index] | BE_U64_C(1) << 32,
			   BE_MVP_SRST_REASON_NONE) == BE_MVP_ACTION_RETURN);
		CHECK(outcome.error == BE_MVP_SBI_ERR_INVALID_PARAM);
	}
	/* The shutdown stays the VS domain's own stop. */
	SCENARIO();
	open_hart();
	CHECK(call(BE_MVP_SBI_EID_SRST, BE_MVP_SBI_SRST_SYSTEM_RESET,
		   BE_MVP_SRST_TYPE_SHUTDOWN, BE_MVP_SRST_REASON_NONE) ==
	      BE_MVP_ACTION_SHUTDOWN);
	CHECK(hart.phase == BE_MVP_PHASE_STOPPED && hart.counts.srst == 1U);
	/* Probe and version: the extension, implementation 7. */
	open_hart();
	CHECK(call(BE_MVP_SBI_EID_BASE, 2U, 0U, 0U) == BE_MVP_ACTION_RETURN);
	CHECK(outcome.value == 7U);
	CHECK(call(BE_MVP_SBI_EID_BASE, 3U, BE_MVP_SBI_EID_MGMT, 0U) ==
	      BE_MVP_ACTION_RETURN);
	CHECK(outcome.value == 1U);
}

/* The request's words (4.4): the requester's run and no bits; the
 * function awaited. */
static void test_request_post(void)
{
	SCENARIO();
	open_hart();
	reboot(BE_MVP_SRST_TYPE_COLD_REBOOT, 0x500U);
	CHECK(hart.awaiting == 1U && hart.awaiting_fid == COLD &&
	      hart.answer == 0U);
	next(1U, BE_MVP_RECORD_MGMT_REQUEST, BE_MVP_MGMT_REQUEST_WORDS * WORD);
	CHECK(taken.time == 0x500U && word(BE_MVP_MGMT_REQUEST_FID) == COLD &&
	      word(BE_MVP_MGMT_REQUEST_TARGET) == 1U &&
	      word(BE_MVP_MGMT_REQUEST_SEQ) == 1U &&
	      word(BE_MVP_MGMT_REQUEST_RUN) == 1U &&
	      word(BE_MVP_MGMT_REQUEST_BITS) == 0U);
	/* Another run's request names it; a pause awaits function 0. */
	SCENARIO();
	open_hart();
	hart.run = 7U;
	CHECK(call(BE_MVP_SBI_EID_MGMT, PAUSE, 0U, 0U) == BE_MVP_ACTION_MGMT);
	CHECK(be_mvp_post_mgmt_request(&hart, &out[1], &outcome, 0x600U) == 1);
	CHECK(hart.awaiting_fid == PAUSE);
	next(1U, BE_MVP_RECORD_MGMT_REQUEST, BE_MVP_MGMT_REQUEST_WORDS * WORD);
	CHECK(word(BE_MVP_MGMT_REQUEST_FID) == PAUSE &&
	      word(BE_MVP_MGMT_REQUEST_TARGET) == 0U &&
	      word(BE_MVP_MGMT_REQUEST_RUN) == 7U &&
	      word(BE_MVP_MGMT_REQUEST_BITS) == 0U);
	/* No other function; nothing while awaiting. */
	SCENARIO();
	open_hart();
	CHECK(call(BE_MVP_SBI_EID_SRST, BE_MVP_SBI_SRST_SYSTEM_RESET,
		   BE_MVP_SRST_TYPE_WARM_REBOOT, BE_MVP_SRST_REASON_NONE) ==
	      BE_MVP_ACTION_MGMT);
	outcome.fid = BE_MVP_MGMT_REBOOT;
	CHECK(be_mvp_post_mgmt_request(&hart, &out[1], &outcome, 0x600U) == 0);
	outcome.fid = BE_U64_C(0x103);
	CHECK(be_mvp_post_mgmt_request(&hart, &out[1], &outcome, 0x600U) == 0);
	outcome.fid = WARM;
	CHECK(be_mvp_post_mgmt_request(&hart, &out[1], &outcome, 0x600U) == 1);
	CHECK(be_mvp_post_mgmt_request(&hart, &out[1], &outcome, 0x601U) == 0);
	CHECK(hart.awaiting == 1U && hart.awaiting_fid == WARM);
	next(1U, BE_MVP_RECORD_MGMT_REQUEST, BE_MVP_MGMT_REQUEST_WORDS * WORD);
	CHECK(word(BE_MVP_MGMT_REQUEST_FID) == WARM);
	none_left(1U);
}

/* Each record of a run carries its run first (4.4). */
static void test_run_words(void)
{
	struct be_mvp_denial denial;
	be_u64 detail[BE_MVP_FAIL_DETAIL_WORDS + 1U];
	be_u8 full[BE_MVP_CONSOLE_LINE_BYTES + 1U];
	be_u64 posted;
	be_u64 peak;
	be_u64 index;

	SCENARIO();
	open_hart();
	hart.run = 3U;
	CHECK(be_mvp_console_feed(&hart, &out[1], (const be_u8 *)"abc\n", 4U,
				  0x700U) == 1U);
	next(1U, BE_MVP_RECORD_LINE, WORD + 3U);
	CHECK(word(0U) == 3U && memcmp(taken.payload + WORD, "abc", 3U) == 0);
	/* A full buffer: its run word and 248 bytes fill one payload. */
	memset(full, 'x', sizeof(full));
	CHECK(be_mvp_console_feed(&hart, &out[1], full, sizeof(full), 0x701U) ==
	      1U);
	next(1U, BE_MVP_RECORD_LINE, BE_MVP_RECORD_PAYLOAD_MAX);
	CHECK(word(0U) == 3U && taken.payload[WORD] == 'x' &&
	      taken.payload[BE_MVP_RECORD_PAYLOAD_MAX - 1U] == 'x');
	CHECK(be_mvp_console_flush(&hart, &out[1], 0x702U) == 1U);
	next(1U, BE_MVP_RECORD_LINE, WORD + 1U);
	CHECK(word(0U) == 3U && taken.payload[WORD] == 'x');
	/* The PONG. */
	SCENARIO();
	CHECK(be_mvp_ring_post(&in_writer, BE_MVP_RECORD_PING, 0x800U,
			       (const be_u8 *)0, 0U) == 1);
	CHECK(be_mvp_ring_publish(&in_writer) == 1);
	(void)be_mvp_ring_acquire(&in);
	CHECK(tick_once(&posted) == 1 && posted == 1U);
	next(1U, BE_MVP_RECORD_PONG, WORD + BE_MVP_PONG_WORDS * WORD);
	CHECK(word(0U) == 3U && word(1U + BE_MVP_PONG_SENT) == 0x800U &&
	      word(1U + BE_MVP_PONG_RECEIVED) == 0x3000U &&
	      word(1U + BE_MVP_PONG_SPV) == 1U);
	/* The DENIAL. */
	SCENARIO();
	memset(&denial, 0, sizeof(denial));
	denial.cause = BE_MVP_SCAUSE_LOAD_GUEST_PAGE_FAULT;
	denial.gpa = BE_U64_C(0x90000000);
	denial.time = 0x900U;
	hart.counts.denials = 1U;
	CHECK(be_mvp_post_denial(&hart, &out[1], &denial, 0x901U) == 1);
	next(1U, BE_MVP_RECORD_DENIAL, WORD + BE_MVP_DENIAL_WORDS * WORD);
	CHECK(word(0U) == 3U && word(1U + BE_MVP_DENIAL_SEQ) == 1U &&
	      word(1U + BE_MVP_DENIAL_GPA) == BE_U64_C(0x90000000) &&
	      word(1U + BE_MVP_DENIAL_EXIT) == 0x900U);
	/* The SHUTDOWN: every count in its place, FID 5's last. */
	SCENARIO();
	fill_counts(&hart.counts, 0x5500U);
	hart.phase = BE_MVP_PHASE_STOPPED;
	peak = be_mvp_ring_peak(&out[1]);
	CHECK(peak != 0U);
	CHECK(be_mvp_post_shutdown(&hart, &out[1], 0x123U, 0xa00U) == 1);
	next(1U, BE_MVP_RECORD_SHUTDOWN, WORD + BE_MVP_SHUTDOWN_WORDS * WORD);
	CHECK(word(0U) == 3U && word(1U + BE_MVP_SHUTDOWN_TAKE) == 0x550eU);
	expect_totals(1U, 0x5500U, peak, 0x123U);
	/* The FAIL: seven words of detail at most. */
	SCENARIO();
	for (index = 0U; index < BE_ARRAY_SIZE(detail); ++index)
		detail[index] = 0x7700U + index;
	(void)be_mvp_fail(&hart, BE_MVP_CLASS_RESTART);
	CHECK(be_mvp_post_fail(&hart, &out[1], detail,
			       BE_MVP_FAIL_DETAIL_WORDS + 1U, 0xb00U) == 0);
	CHECK(be_mvp_post_fail(&hart, &out[1], detail,
			       BE_MVP_FAIL_DETAIL_WORDS, 0xb01U) == 1);
	next(1U, BE_MVP_RECORD_FAIL, WORD + BE_MVP_FAIL_MAX_WORDS * WORD);
	CHECK(word(0U) == 3U &&
	      word(1U + BE_MVP_FAIL_CLASS) == BE_MVP_CLASS_RESTART &&
	      word(2U) == 0x7700U && word(1U + BE_MVP_FAIL_MAX_WORDS - 1U) ==
					   0x7700U + BE_MVP_FAIL_DETAIL_WORDS -
						   1U);
	none_left(1U);
}

/* RESTART at the hart (4.2, step 1): its states, its words, the earlier
 * run's partial line flushed with that run, nothing served after it. */
static void test_restart_order(void)
{
	be_u64 posted;

	/* Waiting for its own reboot's answer, no partial line. */
	SCENARIO();
	open_hart();
	reboot(BE_MVP_SRST_TYPE_COLD_REBOOT, 0x500U);
	order(BE_MVP_RECORD_RESTART, 1U, 2U);
	CHECK(wait_once(&posted) == 1 && posted == 0U);
	CHECK(hart.phase == BE_MVP_PHASE_RESTARTING && hart.run == 2U &&
	      hart.restart_by == 1U && hart.awaiting == 1U);
	next(1U, BE_MVP_RECORD_MGMT_REQUEST, BE_MVP_MGMT_REQUEST_WORDS * WORD);
	none_left(1U);
	/* Its wait does not go on. */
	CHECK(wait_once(&posted) == 0 && posted == 0U);
	failed(CLASS_TICK);

	/* The earlier run's partial line goes first, with that run. */
	SCENARIO();
	open_hart();
	CHECK(be_mvp_console_feed(&hart, &out[1], (const be_u8 *)"part", 4U,
				  0x400U) == 0U);
	reboot(BE_MVP_SRST_TYPE_WARM_REBOOT, 0x500U);
	order(BE_MVP_RECORD_RESTART, 1U, 2U);
	CHECK(wait_once(&posted) == 1 && posted == 1U);
	CHECK(hart.phase == BE_MVP_PHASE_RESTARTING && hart.run == 2U &&
	      hart.console.length == 0U && hart.counts.lines == 1U);
	next(1U, BE_MVP_RECORD_MGMT_REQUEST, BE_MVP_MGMT_REQUEST_WORDS * WORD);
	next(1U, BE_MVP_RECORD_LINE, WORD + 4U);
	CHECK(word(0U) == 1U && taken.time == 0x3000U &&
	      memcmp(taken.payload + WORD, "part", 4U) == 0);

	/* A record after RESTART in the same wait: refused, a second
	 * RESTART among them. */
	SCENARIO();
	open_hart();
	reboot(BE_MVP_SRST_TYPE_COLD_REBOOT, 0x500U);
	order(BE_MVP_RECORD_RESTART, 1U, 2U);
	CHECK(be_mvp_ring_post(&in_writer, BE_MVP_RECORD_PING, 0x2001U,
			       (const be_u8 *)0, 0U) == 1);
	CHECK(be_mvp_ring_publish(&in_writer) == 1);
	(void)be_mvp_ring_acquire(&in);
	CHECK(wait_once(&posted) == 0);
	failed(CLASS_TICK);
	open_hart();
	reboot(BE_MVP_SRST_TYPE_COLD_REBOOT, 0x500U);
	order(BE_MVP_RECORD_RESTART, 1U, 2U);
	order(BE_MVP_RECORD_RESTART, 1U, 3U);
	CHECK(wait_once(&posted) == 0);
	failed(CLASS_TICK);
	CHECK(hart.run == 2U);

	/* The new run is one more than its own. */
	SCENARIO();
	open_hart();
	reboot(BE_MVP_SRST_TYPE_COLD_REBOOT, 0x500U);
	order(BE_MVP_RECORD_RESTART, 1U, 1U);
	CHECK(wait_once(&posted) == 0);
	failed(CLASS_RUN);
	open_hart();
	reboot(BE_MVP_SRST_TYPE_COLD_REBOOT, 0x500U);
	order(BE_MVP_RECORD_RESTART, 1U, 3U);
	CHECK(wait_once(&posted) == 0);
	failed(CLASS_RUN);
	open_hart();
	reboot(BE_MVP_SRST_TYPE_COLD_REBOOT, 0x500U);
	order(BE_MVP_RECORD_RESTART, 1U, 0U);
	CHECK(wait_once(&posted) == 0);
	failed(CLASS_RUN);

	/* Not waiting for its own reboot: a pause's answer, or running. */
	SCENARIO();
	open_hart();
	CHECK(call(BE_MVP_SBI_EID_MGMT, PAUSE, 0U, 0U) == BE_MVP_ACTION_MGMT);
	CHECK(be_mvp_post_mgmt_request(&hart, &out[1], &outcome, 0x500U) == 1);
	order(BE_MVP_RECORD_RESTART, 1U, 2U);
	CHECK(wait_once(&posted) == 0);
	failed(CLASS_TICK);
	open_hart();
	order(BE_MVP_RECORD_RESTART, 1U, 2U);
	CHECK(tick_once(&posted) == 0);
	failed(CLASS_TICK);
	/* Its reboot answered (refused), running on. */
	open_hart();
	reboot(BE_MVP_SRST_TYPE_COLD_REBOOT, 0x500U);
	{
		be_u64 words[BE_MVP_MGMT_RESULT_WORDS] = {
			[BE_MVP_MGMT_RESULT_CODE] = (be_u64)INVALID_STATE,
			[BE_MVP_MGMT_RESULT_SEQ] = 1U,
			[BE_MVP_MGMT_RESULT_RUN] = 1U,
			[BE_MVP_MGMT_RESULT_TARGET_RUN] = 1U,
		};

		to_hart(BE_MVP_RECORD_MGMT_RESULT, words,
			BE_MVP_MGMT_RESULT_WORDS);
	}
	CHECK(wait_once(&posted) == 1 && hart.awaiting == 0U &&
	      hart.phase == BE_MVP_PHASE_RUNNING);
	order(BE_MVP_RECORD_RESTART, 1U, 2U);
	CHECK(tick_once(&posted) == 0);
	failed(CLASS_TICK);

	/* Paused or terminated: the restart that another VS domain asks. */
	SCENARIO();
	open_hart();
	order(BE_MVP_RECORD_PAUSE, 0U, 1U);
	CHECK(tick_once(&posted) == 1 && posted == 1U &&
	      hart.phase == BE_MVP_PHASE_PAUSED);
	order(BE_MVP_RECORD_RESTART, 0U, 2U);
	CHECK(wait_once(&posted) == 1 && posted == 0U);
	CHECK(hart.phase == BE_MVP_PHASE_RESTARTING && hart.run == 2U &&
	      hart.restart_by == 0U);
	open_hart();
	order(BE_MVP_RECORD_TERMINATE, 0U, 1U);
	CHECK(tick_once(&posted) == 1 && hart.phase == BE_MVP_PHASE_TERMINATED);
	order(BE_MVP_RECORD_RESTART, 0U, 2U);
	CHECK(wait_once(&posted) == 1 && hart.phase == BE_MVP_PHASE_RESTARTING);
	/* A VS domain not restartable. */
	open_hart();
	hart.restartable = 0U;
	order(BE_MVP_RECORD_PAUSE, 0U, 1U);
	CHECK(tick_once(&posted) == 1);
	order(BE_MVP_RECORD_RESTART, 0U, 2U);
	CHECK(wait_once(&posted) == 0);
	failed(BE_MVP_CLASS_RESTART);

	/* Its words: two, the requester a VS domain. */
	SCENARIO();
	open_hart();
	reboot(BE_MVP_SRST_TYPE_COLD_REBOOT, 0x500U);
	{
		be_u64 words[3] = { 1U, 2U, 0U };

		to_hart(BE_MVP_RECORD_RESTART, words, 3U);
	}
	CHECK(wait_once(&posted) == 0);
	failed(CLASS_TICK);
	open_hart();
	reboot(BE_MVP_SRST_TYPE_COLD_REBOOT, 0x500U);
	{
		be_u64 words[1] = { 1U };

		to_hart(BE_MVP_RECORD_RESTART, words, 1U);
	}
	CHECK(wait_once(&posted) == 0);
	failed(CLASS_TICK);
	open_hart();
	reboot(BE_MVP_SRST_TYPE_COLD_REBOOT, 0x500U);
	order(BE_MVP_RECORD_RESTART, BE_MVP_DOMAINS, 2U);
	CHECK(wait_once(&posted) == 0);
	failed(CLASS_TICK);
}

/* The answer names the run that asked (4.8). */
static void test_result_run(void)
{
	be_u64 words[BE_MVP_MGMT_RESULT_WORDS];
	be_u64 posted;

	SCENARIO();
	open_hart();
	hart.run = 4U;
	CHECK(call(BE_MVP_SBI_EID_MGMT, TERMINATE, 0U, 0U) ==
	      BE_MVP_ACTION_MGMT);
	CHECK(be_mvp_post_mgmt_request(&hart, &out[1], &outcome, 0x500U) == 1);
	words[BE_MVP_MGMT_RESULT_CODE] = (be_u64)DENIED;
	words[BE_MVP_MGMT_RESULT_SEQ] = 1U;
	words[BE_MVP_MGMT_RESULT_RUN] = 4U;
	words[BE_MVP_MGMT_RESULT_TARGET_RUN] = 1U;
	to_hart(BE_MVP_RECORD_MGMT_RESULT, words, BE_MVP_MGMT_RESULT_WORDS);
	CHECK(wait_once(&posted) == 1 && posted == 0U);
	CHECK(hart.awaiting == 0U && hart.answer == (be_u64)DENIED &&
	      hart.phase == BE_MVP_PHASE_RUNNING);
	/* Another run's answer, or today's two words. */
	open_hart();
	hart.run = 4U;
	CHECK(call(BE_MVP_SBI_EID_MGMT, TERMINATE, 0U, 0U) ==
	      BE_MVP_ACTION_MGMT);
	CHECK(be_mvp_post_mgmt_request(&hart, &out[1], &outcome, 0x500U) == 1);
	words[BE_MVP_MGMT_RESULT_RUN] = 3U;
	to_hart(BE_MVP_RECORD_MGMT_RESULT, words, BE_MVP_MGMT_RESULT_WORDS);
	CHECK(wait_once(&posted) == 0);
	failed(CLASS_RUN);
	open_hart();
	CHECK(call(BE_MVP_SBI_EID_MGMT, TERMINATE, 0U, 0U) ==
	      BE_MVP_ACTION_MGMT);
	CHECK(be_mvp_post_mgmt_request(&hart, &out[1], &outcome, 0x500U) == 1);
	words[BE_MVP_MGMT_RESULT_RUN] = 1U;
	to_hart(BE_MVP_RECORD_MGMT_RESULT, words, 2U);
	CHECK(wait_once(&posted) == 0);
	failed(CLASS_TICK);
}

/* PAUSE and TERMINATE name the run they bound; the report names the run
 * that took them (4.8). */
static void test_order_run(void)
{
	be_u64 posted;
	be_u32 type;

	for (type = BE_MVP_RECORD_PAUSE; type <= BE_MVP_RECORD_TERMINATE;
	     ++type) {
		be_u32 report = type == BE_MVP_RECORD_PAUSE ?
			BE_MVP_RECORD_PAUSED : BE_MVP_RECORD_TERMINATED;

		SCENARIO();
		open_hart();
		hart.run = 5U;
		order((enum be_mvp_record_type)type, 0U, 5U);
		CHECK(tick_once(&posted) == 1 && posted == 1U);
		next(1U, report, BE_MVP_PAUSED_WORDS * WORD);
		CHECK(word(BE_MVP_PAUSED_BY) == 0U &&
		      word(BE_MVP_PAUSED_RUN) == 5U &&
		      word(BE_MVP_PAUSED_EXITS) == hart.counts.exits);
		open_hart();
		hart.run = 5U;
		order((enum be_mvp_record_type)type, 0U, 4U);
		CHECK(tick_once(&posted) == 0);
		failed(CLASS_RUN);
		open_hart();
		order((enum be_mvp_record_type)type, 0U, 2U);
		CHECK(tick_once(&posted) == 0);
		failed(CLASS_RUN);
		/* Today's one word is no order. */
		open_hart();
		{
			be_u64 by = 0U;

			to_hart((enum be_mvp_record_type)type, &by, 1U);
		}
		CHECK(tick_once(&posted) == 0);
		failed(CLASS_TICK);
	}
}

/* RESTARTED's words at the hart (4.2, step 18; 4.8). */
static void test_post_restarted(void)
{
	struct be_mvp_counts earlier;
	be_u64 stamps[BE_MVP_RESTART_STAMPS] = { 0x10U, 0x20U, 0x30U, 0x40U };
	be_u64 posted;
	be_u64 index;
	be_u64 peak;

	SCENARIO();
	open_hart();
	CHECK(be_mvp_console_feed(&hart, &out[1], (const be_u8 *)"one\n", 4U,
				  0x400U) == 1U);
	reboot(BE_MVP_SRST_TYPE_COLD_REBOOT, 0x500U);
	/* Before RESTART, none. */
	fill_counts(&earlier, 0x6600U);
	CHECK(be_mvp_post_restarted(&hart, &out[1], &earlier, 0x99U, stamps,
				    0x50U, 0x60U) == 0);
	order(BE_MVP_RECORD_RESTART, 1U, 2U);
	CHECK(wait_once(&posted) == 1);
	hart.dropped = 0x5aU;
	hart.counts = (struct be_mvp_counts){ 0 };
	CHECK(be_mvp_post_restarted(&hart, &out[1],
				    (const struct be_mvp_counts *)0, 0x99U,
				    stamps, 0x50U, 0x60U) == 0);
	CHECK(be_mvp_post_restarted(&hart, &out[1], &earlier, 0x99U,
				    (const be_u64 *)0, 0x50U, 0x60U) == 0);
	CHECK(be_mvp_post_restarted(&hart, (struct be_mvp_ring *)0, &earlier,
				    0x99U, stamps, 0x50U, 0x60U) == 0);
	peak = be_mvp_ring_peak(&out[1]);
	CHECK(be_mvp_post_restarted(&hart, &out[1], &earlier, 0x99U, stamps,
				    0x50U, 0x60U) == 1);
	next(1U, BE_MVP_RECORD_LINE, WORD + 3U);
	next(1U, BE_MVP_RECORD_MGMT_REQUEST, BE_MVP_MGMT_REQUEST_WORDS * WORD);
	next(1U, BE_MVP_RECORD_RESTARTED, BE_MVP_RESTARTED_WORDS * WORD);
	CHECK(taken.time == 0x60U && word(BE_MVP_RESTARTED_RUN) == 2U &&
	      word(BE_MVP_RESTARTED_BY) == 1U &&
	      word(BE_MVP_RESTARTED_ENTERED) == 0x50U &&
	      word(BE_MVP_RESTARTED_DROPPED) == 0x5aU &&
	      word(BE_MVP_RESTARTED_INPUT_DROPPED) == 0U);
	for (index = 0U; index < BE_MVP_RESTART_STAMPS; ++index)
		CHECK(word(BE_MVP_RESTARTED_TAKEN + index) == stamps[index]);
	CHECK(peak != 0U);
	expect_totals(BE_MVP_RESTARTED_TOTALS, 0x6600U, peak, 0x99U);
	none_left(1U);
	/* Running again: none. */
	hart.phase = BE_MVP_PHASE_RUNNING;
	CHECK(be_mvp_post_restarted(&hart, &out[1], &earlier, 0x99U, stamps,
				    0x50U, 0x60U) == 0);
}

/* VS domain 1's outbound ring with room for @payload and the failure
 * room, less @shortfall bytes. */
static be_u64 place_writer(be_u64 payload, be_u64 shortfall)
{
	out[1].cursor = BE_MVP_OUTBOUND_RING_BYTES -
			BE_MVP_FAILURE_ROOM_BYTES -
			be_mvp_ring_record_bytes(payload) + shortfall;
	out[1].peak = out[1].cursor;
	return out[1].cursor;
}

static void room_failed(be_u64 cursor)
{
	failed(CLASS_RING);
	CHECK(out[1].cursor == cursor && out[1].failed == 0U);
}

/* Every run record and RESTARTED keep the failure room: a full LINE and
 * the largest FAIL, each with its run word. */
static void test_room(void)
{
	be_u64 stamps[BE_MVP_RESTART_STAMPS] = { 0x10U, 0x20U, 0x30U, 0x40U };
	struct be_mvp_counts earlier = { 0 };
	be_u64 posted;
	be_u64 cursor;

	SCENARIO();
	open_hart();
	hart.phase = BE_MVP_PHASE_STOPPED;
	cursor = place_writer(WORD + BE_MVP_SHUTDOWN_WORDS * WORD, 0U);
	CHECK(be_mvp_post_shutdown(&hart, &out[1], 0x10U, 0x20U) == 1);
	CHECK(out[1].cursor == cursor + be_mvp_ring_record_bytes(
		      WORD + BE_MVP_SHUTDOWN_WORDS * WORD));
	open_hart();
	hart.phase = BE_MVP_PHASE_STOPPED;
	cursor = place_writer(WORD + BE_MVP_SHUTDOWN_WORDS * WORD, 8U);
	CHECK(be_mvp_post_shutdown(&hart, &out[1], 0x10U, 0x20U) == 0);
	room_failed(cursor);

	SCENARIO();
	open_hart();
	hart.phase = BE_MVP_PHASE_RESTARTING;
	cursor = place_writer(BE_MVP_RESTARTED_WORDS * WORD, 0U);
	CHECK(be_mvp_post_restarted(&hart, &out[1], &earlier, 0x9U, stamps,
				    0x50U, 0x60U) == 1);
	open_hart();
	hart.phase = BE_MVP_PHASE_RESTARTING;
	cursor = place_writer(BE_MVP_RESTARTED_WORDS * WORD, 8U);
	CHECK(be_mvp_post_restarted(&hart, &out[1], &earlier, 0x9U, stamps,
				    0x50U, 0x60U) == 0);
	room_failed(cursor);

	/* RESTART: the earlier run's partial line, kept with the room, or the
	 * run fails as it stands. */
	SCENARIO();
	open_hart();
	CHECK(be_mvp_console_feed(&hart, &out[1], (const be_u8 *)"part", 4U,
				  0x400U) == 0U);
	reboot(BE_MVP_SRST_TYPE_COLD_REBOOT, 0x500U);
	cursor = place_writer(WORD + 4U, 0U);
	order(BE_MVP_RECORD_RESTART, 1U, 2U);
	CHECK(wait_once(&posted) == 1 && posted == 1U &&
	      hart.phase == BE_MVP_PHASE_RESTARTING);
	open_hart();
	CHECK(be_mvp_console_feed(&hart, &out[1], (const be_u8 *)"part", 4U,
				  0x400U) == 0U);
	reboot(BE_MVP_SRST_TYPE_COLD_REBOOT, 0x500U);
	cursor = place_writer(WORD + 4U, 8U);
	order(BE_MVP_RECORD_RESTART, 1U, 2U);
	CHECK(wait_once(&posted) == 0);
	room_failed(cursor);
	CHECK(hart.run == 1U);
}

/* Hart 0's run gate (4.4 and 4.8): a run record of the VS domain's run,
 * its body handed on without its run word; any other run refused. */
static void test_admit(void)
{
	char output[BE_MVP_PRINT_LINE_BYTES];
	be_u32 type;
	be_u64 index;

	both();
	make_line(1U, tick(1U), "hello");
	expect(1U, BE_MVP_STEP_LINE);
	CHECK(ctl.body.type == BE_MVP_RECORD_LINE && ctl.body.domain == 1U &&
	      ctl.body.length == 5U && ctl.body.time == record.time &&
	      memcmp(ctl.body.payload, "hello", 5U) == 0 &&
	      ctl.body.payload[5] == 0U && ctl.body.payload[248] == 0U);
	CHECK(be_mvp_line_output(&ctl.body, output, sizeof(output)) == 17U &&
	      memcmp(output, "BE_MVP_G1: hello\n", 17U) == 0);
	CHECK(be_mvp_line_output(&record, output, sizeof(output)) ==
	      BE_MVP_CONSOLE_INVALID);
	/* A whole line of 248 bytes. */
	make_line(1U, tick(1U), "");
	memset(record.payload + WORD, 'y', BE_MVP_CONSOLE_LINE_BYTES);
	record.length = BE_MVP_RECORD_PAYLOAD_MAX;
	expect(1U, BE_MVP_STEP_LINE);
	CHECK(ctl.body.length == BE_MVP_CONSOLE_LINE_BYTES &&
	      ctl.body.payload[0] == 'y' && ctl.body.payload[247] == 'y' &&
	      ctl.body.payload[248] == 0U);
	/* Other records go whole. */
	make_request(0U, PAUSE, 0U);
	CHECK(ask(0U, PAUSE, 0U) == BE_MVP_STEP_MGMT);
	CHECK(ctl.body.type == BE_MVP_RECORD_MGMT_REQUEST &&
	      ctl.body.length == BE_MVP_MGMT_REQUEST_WORDS * WORD &&
	      memcmp(ctl.body.payload, record.payload,
		     BE_MVP_MGMT_REQUEST_WORDS * WORD) == 0);
	/* Bytes past a record's length are never handed on. */
	make_line(1U, tick(1U), "ab");
	record.payload[WORD + 2U] = 'Z';
	record.payload[200] = 'Z';
	expect(1U, BE_MVP_STEP_LINE);
	CHECK(ctl.body.length == 2U && ctl.body.payload[2] == 0U &&
	      ctl.body.payload[192] == 0U && ctl.body.payload[200] == 0U);

	/* Another run, of each run record; a record shorter than its run
	 * word. */
	for (type = 0U; type < BE_MVP_RECORD_COUNT; ++type) {
		static const be_u64 wrong[3] = { 0U, 2U, ALL_ONES };

		if (first(type) == 0U)
			continue;
		for (index = 0U; index < 3U; ++index) {
			both();
			runs[1] = wrong[index];
			make(type, 1U, tick(1U),
			     type == BE_MVP_RECORD_LINE ? 0U : 1U);
			refused(1U, CLASS_RUN);
			CHECK(result.run == wrong[index]);
		}
		both();
		make(type, 1U, tick(1U), 0U);
		record.length = WORD - 1U;
		refused(1U, CLASS_RING);
	}
	/* No such record. */
	both();
	make(BE_MVP_RECORD_COUNT, 1U, tick(1U), 1U);
	refused(1U, CLASS_RING);
	both();
	make(99U, 1U, tick(1U), 1U);
	refused(1U, CLASS_RING);
	both();
	make(64U + BE_MVP_RECORD_LINE, 1U, tick(1U), 1U);
	refused(1U, CLASS_RING);
}

/* Hart 0's decision on a VS domain's own reboot, and on requests that
 * name a VS domain restarting (4.4 and 4.8). */
static void test_request(void)
{
	/* VS domain 1's own reboot, either type: its restart decided. */
	both();
	restart_decided(COLD);
	both();
	restart_decided(WARM);
	/* VS domain 0 is not restartable. */
	both();
	decided(0U, COLD, 0U, DENIED, BE_MVP_TARGET_COUNT);
	CHECK(ctl.domain[0].run == 1U && ctl.domain[0].restarting == 0U);
	/* No table: the restart attribute alone. */
	SCENARIO();
	fresh_with((const struct be_mvp_mgmt_grant *)0, 0U, 0x2U);
	drive(0U);
	drive(1U);
	restart_decided(COLD);
	/* A reboot that names another VS domain, or the bare function. */
	both();
	make_request(1U, COLD, 0U);
	refused(1U, CLASS_RING);
	both();
	make_request(0U, WARM, 1U);
	refused(0U, CLASS_RING);
	both();
	make_request(1U, BE_MVP_MGMT_REBOOT, 1U);
	refused(1U, CLASS_RING);
	/* A request of another run. */
	both();
	runs[1] = 2U;
	make_request(1U, COLD, 1U);
	refused(1U, CLASS_RUN);
	CHECK(result.run == 2U);
	both();
	runs[0] = 0U;
	make_request(0U, PAUSE, 1U);
	refused(0U, CLASS_RUN);
	CHECK(result.run == 0U);
	/* An order pending on it: its reboot finds it pending. */
	both();
	CHECK(ask(0U, PAUSE, 1U) == BE_MVP_STEP_DELIVER);
	CHECK(result.run == 1U && result.target_run == 1U &&
	      mgmt.domain[1].run == 1U && mgmt.domain[1].target_run == 1U);
#if defined(BE_MVP_RESTART_TEST_SKIP_INVOLVED)
	/*
	 * Row 10's test switch (5.3): that reboot decided once as if VS
	 * domain 1 were not involved. The guard answers the pause invalid
	 * state, its target restarting, with its own runs; the reboot takes
	 * its place and runs to RESTARTED. Its next reboot, with another
	 * order pending, finds it pending.
	 */
	CHECK(ask(1U, COLD, 1U) == BE_MVP_STEP_RESTART);
	CHECK(ctl.skipped == 1U && result.answer == 1U &&
	      result.requester == 0U && result.seq == requests[0] &&
	      result.fid == PAUSE && result.target == 1U &&
	      result.result == INVALID_STATE &&
	      result.shown == BE_MVP_TARGET_RESTARTING &&
	      result.run == 1U && result.target_run == 1U &&
	      result.failure == CLASS_NONE && ctl.failed == 0U);
	CHECK(mgmt.domain[0].awaiting == 0U && mgmt.domain[1].pending == 1U &&
	      mgmt.domain[1].by == 1U && mgmt.domain[1].fid == COLD &&
	      mgmt.domain[1].seq == requests[1] &&
	      mgmt.domain[1].target_run == 2U &&
	      mgmt.domain[1].awaiting == 1U);
	CHECK(ctl.domain[1].run == 2U && ctl.domain[1].restarting == 1U);
	runs[1] = 2U;
	restart_sent(0U, 0U);
	restarted_next();
	expect(1U, BE_MVP_STEP_RESTARTED);
	CHECK(result.requester == 1U && result.fid == COLD &&
	      result.result == BE_MVP_SBI_SUCCESS &&
	      result.shown == BE_MVP_TARGET_RESTARTED &&
	      result.target_run == 2U && ctl.domain[1].restarting == 0U);
	entered[1] = record.time;
	lines[1] = 0U;
	requests[1] = 0U;
	CHECK(ask(0U, PAUSE, 1U) == BE_MVP_STEP_DELIVER);
	CHECK(result.target_run == 2U);
	decided(1U, COLD, 1U, INVALID_STATE, BE_MVP_TARGET_PENDING);
	CHECK(ctl.skipped == 1U && ctl.domain[1].restarting == 0U &&
	      ctl.domain[1].run == 2U);
	/* A reboot that is not involved leaves the switch unspent. */
	both();
	restart_decided(COLD);
	CHECK(ctl.skipped == 0U);
	restart_sent(0U, 0U);
	restarted_next();
	expect(1U, BE_MVP_STEP_RESTARTED);
	entered[1] = record.time;
	lines[1] = 0U;
	requests[1] = 0U;
	CHECK(ask(0U, PAUSE, 1U) == BE_MVP_STEP_DELIVER);
	CHECK(ask(1U, COLD, 1U) == BE_MVP_STEP_RESTART);
	CHECK(ctl.skipped == 1U && result.answer == 1U &&
	      result.requester == 0U && result.result == INVALID_STATE &&
	      result.shown == BE_MVP_TARGET_RESTARTING &&
	      result.target_run == 2U && ctl.domain[1].run == 3U);
#else
	decided(1U, COLD, 1U, INVALID_STATE, BE_MVP_TARGET_PENDING);
	CHECK(ctl.domain[1].restarting == 0U && ctl.domain[1].run == 1U);
#endif
	/* A second reboot while its first awaits: a broken ring. */
	both();
	restart_decided(COLD);
	runs[1] -= 1U;
	make_request(1U, COLD, 1U);
	refused(1U, CLASS_RING);

	/*
	 * Once its restart is decided, a request that names it is stale
	 * until the marks are given, then below its mark; at or above it,
	 * its target is restarting. Staleness is decided before the
	 * grants: a requester without a grant is answered invalid state
	 * while stale, denied after.
	 */
	both();
	restart_decided(COLD);
	decided(0U, PAUSE, 1U, INVALID_STATE, BE_MVP_TARGET_STALE);
	CHECK(result.target_run == 2U);
	{
		be_u64 heads[BE_MVP_DOMAINS] = { 0x200U, 0U };

		CHECK(be_mvp_control_marks(&ctl, 1U, heads) == 1);
	}
	ctl.place = 0x1f8U;
	decided(0U, TERMINATE, 1U, INVALID_STATE, BE_MVP_TARGET_STALE);
	ctl.place = 0x200U;
	decided(0U, TERMINATE, 1U, INVALID_STATE, BE_MVP_TARGET_RESTARTING);
	CHECK(result.target_run == 2U);
	/* A request that names itself, or VS domain 0, is never stale. */
	ctl.place = 0U;
	decided(0U, PAUSE, 0U, DENIED, BE_MVP_TARGET_COUNT);
	SCENARIO();
	fresh_with((const struct be_mvp_mgmt_grant *)0, 0U, 0x2U);
	drive(0U);
	drive(1U);
	restart_decided(COLD);
	decided(0U, PAUSE, 1U, INVALID_STATE, BE_MVP_TARGET_STALE);
	{
		be_u64 heads[BE_MVP_DOMAINS] = { 0x100U, 0U };

		CHECK(be_mvp_control_marks(&ctl, 1U, heads) == 1);
	}
	ctl.place = 0xf8U;
	decided(0U, PAUSE, 1U, INVALID_STATE, BE_MVP_TARGET_STALE);
	ctl.place = 0x100U;
	decided(0U, PAUSE, 1U, DENIED, BE_MVP_TARGET_COUNT);
}

/* The marks and RESTART's turn (4.8). */
static void test_marks(void)
{
	be_u64 heads[BE_MVP_DOMAINS] = { 0x300U, 0x5000U };
	be_u64 places[BE_MVP_DOMAINS] = { 0U, 0U };
	be_u64 words[BE_MVP_RESTART_WORDS] = { 0x77U, 0x77U };

	both();
	restart_decided(COLD);
	/* Before the marks, never. */
	places[0] = ALL_ONES - 1U;
	CHECK(be_mvp_control_restart_due(&ctl, 1U, places, words) == 0);
	CHECK(words[0] == 0x77U && words[1] == 0x77U);
	CHECK(be_mvp_control_marks(&ctl, 1U, heads) == 1);
	CHECK(ctl.domain[1].marks[0] == 0x300U &&
	      ctl.domain[1].marks[1] == ALL_ONES);
	/* Its own ring is never waited for. */
	places[0] = 0x2f8U;
	places[1] = 0U;
	CHECK(be_mvp_control_restart_due(&ctl, 1U, places, words) == 0);
	CHECK(ctl.domain[1].restart_posted == 0U && words[0] == 0x77U);
	places[0] = 0x300U;
	CHECK(be_mvp_control_restart_due(&ctl, 1U, places, words) == 1);
	CHECK(words[BE_MVP_RESTART_BY] == 1U &&
	      words[BE_MVP_RESTART_RUN] == 2U &&
	      ctl.domain[1].restart_posted == 1U);
	/* Once. */
	CHECK(be_mvp_control_restart_due(&ctl, 1U, places, words) == 0);
	CHECK(ctl.failed == 0U);
	/* Not for a VS domain not restarting. */
	CHECK(be_mvp_control_restart_due(&ctl, 0U, places, words) == 0);
	CHECK(be_mvp_control_restart_due(&ctl, BE_MVP_DOMAINS, places,
					 words) == 0);
	CHECK(be_mvp_control_restart_due(&ctl, 1U, (const be_u64 *)0,
					 words) == 0);
	CHECK(be_mvp_control_restart_due(&ctl, 1U, places,
					 (be_u64 *)0) == 0);
	CHECK(ctl.failed == 0U);
	/* After RESTART went, no marks. */
	CHECK(be_mvp_control_marks(&ctl, 1U, heads) == 0);
	CHECK(ctl.failed == 1U && ctl.failure == BE_MVP_CLASS_EXCEPTION);
	CHECK(be_mvp_control_restart_due(&ctl, 1U, places, words) == 0);

	/* Marks for a VS domain not restarting, or of no VS domain. */
	both();
	CHECK(be_mvp_control_marks(&ctl, 1U, heads) == 0);
	CHECK(ctl.failed == 1U && ctl.failure == BE_MVP_CLASS_EXCEPTION);
	both();
	restart_decided(COLD);
	CHECK(be_mvp_control_marks(&ctl, BE_MVP_DOMAINS, heads) == 0);
	CHECK(ctl.failed == 1U);
	both();
	restart_decided(COLD);
	CHECK(be_mvp_control_marks(&ctl, 1U, (const be_u64 *)0) == 0);
	CHECK(ctl.failed == 1U);
	CHECK(be_mvp_control_marks((struct be_mvp_control *)0, 1U, heads) ==
	      0);

	/* The attribute: VS domains alone, after the management state. */
	SCENARIO();
	be_mvp_control_init(&ctl, START, BE_MVP_RUN_BUDGET,
			    BE_MVP_READY_TICKS);
	CHECK(be_mvp_control_restart(&ctl, 0x2U) == 0);
	CHECK(ctl.failed == 1U && ctl.failure == BE_MVP_CLASS_EXCEPTION);
	be_mvp_control_init(&ctl, START, BE_MVP_RUN_BUDGET,
			    BE_MVP_READY_TICKS);
	CHECK(be_mvp_control_mgmt(&ctl, &mgmt, grants, 1U, 1) == 1);
	CHECK(be_mvp_control_restart(&ctl, BE_U64_C(1) << BE_MVP_DOMAINS) ==
	      0);
	CHECK(ctl.failed == 1U && ctl.failure == BE_MVP_CLASS_EXCEPTION);
	CHECK(be_mvp_control_restart(&ctl, 0x2U) == 0);
	be_mvp_control_init(&ctl, START, BE_MVP_RUN_BUDGET,
			    BE_MVP_READY_TICKS);
	CHECK(be_mvp_control_mgmt(&ctl, &mgmt, grants, 1U, 1) == 1);
	CHECK(be_mvp_control_restart(&ctl, 0x3U) == 1 &&
	      mgmt.restartable == 0x3U);
	CHECK(be_mvp_control_restart((struct be_mvp_control *)0, 0x2U) == 0);
}

/* VS domain 1's restart decided, its marks given, RESTART gone, and the
 * earlier run's partial line taken. */
static void restarting(void)
{
	both();
	restart_decided(COLD);
	restart_sent(0U, 0U);
	runs[1] -= 1U;
	make_line(1U, tick(1U), "partial");
	expect(1U, BE_MVP_STEP_LINE);
	CHECK(result.ping == 0U);
	++lines[1];
	runs[1] += 1U;
}

/* RESTARTED (4.2, step 18; 4.8): every check, and what starts again. */
static void test_restarted(void)
{
	be_u64 at;

	restarting();
	at = tick(1U);
	make_restarted(1U, at + 0x10U, at - 0x8U, at);
	CHECK(apply(1U) == BE_MVP_STEP_RESTARTED);
	CHECK(result.step == BE_MVP_STEP_RESTARTED && result.answer == 0U &&
	      result.requester == 1U && result.seq == 1U &&
	      result.fid == COLD && result.target == 1U &&
	      result.result == BE_MVP_SBI_SUCCESS &&
	      result.shown == BE_MVP_TARGET_RESTARTED && result.run == 1U &&
	      result.target_run == 2U && result.done == 0U &&
	      result.failure == CLASS_NONE && ctl.failed == 0U);
	CHECK(ctl.domain[1].phase == BE_MVP_DOMAIN_ENTERED &&
	      ctl.domain[1].entered == at && ctl.domain[1].lines == 0U &&
	      ctl.domain[1].denials == 0U && ctl.domain[1].requests == 0U &&
	      ctl.domain[1].pinged == 0U && ctl.domain[1].ponged == 0U &&
	      ctl.domain[1].restarting == 0U &&
	      ctl.domain[1].restart_posted == 0U &&
	      ctl.domain[1].run == 2U);
	CHECK(mgmt.domain[1].pending == 0U && mgmt.domain[1].awaiting == 0U);
	/* The new run: its records, its first line's PING, its requests
	 * from 1, and its SHUTDOWN from zero. */
	entered[1] = at;
	lines[1] = 0U;
	requests[1] = 0U;
	runs[1] = 1U;
	make_line(1U, tick(1U), "old");
	refused(1U, CLASS_RUN);
	/* Its entry at its last stamp and at its post. */
	restarting();
	at = tick(1U);
	make_restarted(1U, at, at - 3U, at);
	expect(1U, BE_MVP_STEP_RESTARTED);
	entered[1] = at;
	lines[1] = 0U;
	requests[1] = 0U;
	make_line(1U, tick(1U), "new");
	expect(1U, BE_MVP_STEP_LINE);
	CHECK(result.ping == 1U);
	++lines[1];
	decided(1U, PAUSE, 0U, DENIED, BE_MVP_TARGET_COUNT);
	CHECK(result.seq == 1U && result.run == 2U);
	make_pong(1U, tick(1U));
	expect(1U, BE_MVP_STEP_PONG);
	make_shutdown(1U, tick(1U));
	expect(1U, BE_MVP_STEP_SHUTDOWN);

	/* Not yet: before RESTART went, or with no restart at all. */
	both();
	restart_decided(COLD);
	restarted_next();
	refused(1U, CLASS_RING);
	both();
	restarted_next();
	refused(1U, CLASS_RING);
	/* Its length, its requester. */
	restarting();
	restarted_next();
	record.length -= WORD;
	refused(1U, CLASS_RING);
	restarting();
	restarted_next();
	record.length += WORD;
	refused(1U, CLASS_RING);
	restarting();
	restarted_next();
	set_body(BE_MVP_RESTARTED_BY, 0U);
	refused(1U, CLASS_RING);
	/* Its run. */
	restarting();
	runs[1] = 1U;
	restarted_next();
	refused(1U, CLASS_RUN);
	CHECK(result.run == 1U);
	restarting();
	runs[1] = 3U;
	restarted_next();
	refused(1U, CLASS_RUN);
	/* Its stamps: none before the last record taken from it, each at or
	 * after the one before, the entry between the last and the post. */
	restarting();
	at = tick(1U);
	make_restarted(1U, at, ctl.domain[1].last - 1U, at);
	refused(1U, CLASS_RING);
	restarting();
	at = tick(1U);
	make_restarted(1U, at, ctl.domain[1].last, at);
	expect(1U, BE_MVP_STEP_RESTARTED);
	{
		static const be_u64 stamp[3] = { BE_MVP_RESTARTED_CLEARED,
						 BE_MVP_RESTARTED_PLACED,
						 BE_MVP_RESTARTED_HASHED };
		be_u64 index;

		for (index = 0U; index < 3U; ++index) {
			restarting();
			at = tick(1U);
			make_restarted(1U, at, at - 0x8U, at);
			set_body(stamp[index], at - 0x8U + index - 1U);
			refused(1U, CLASS_RING);
		}
	}
	restarting();
	at = tick(1U);
	make_restarted(1U, at, at - 0x8U, at - 0x6U);
	refused(1U, CLASS_RING);
	restarting();
	at = tick(1U);
	make_restarted(1U, at, at - 0x8U, at - 0x5U);
	expect(1U, BE_MVP_STEP_RESTARTED);
	restarting();
	at = tick(1U);
	make_restarted(1U, at, at - 0x8U, at + 1U);
	refused(1U, CLASS_RING);
	/* The earlier run's totals. */
	{
		static const be_u64 total[4] = {
			BE_MVP_SHUTDOWN_ENTERED, BE_MVP_SHUTDOWN_LINES,
			BE_MVP_SHUTDOWN_DENIALS, BE_MVP_SHUTDOWN_MGMT,
		};
		be_u64 index;

		for (index = 0U; index < 4U; ++index) {
			restarting();
			at = tick(1U);
			make_restarted(1U, at, at - 0x8U, at);
			set_body(BE_MVP_RESTARTED_TOTALS + total[index],
				 0x5100U);
			refused(1U, CLASS_RING);
		}
	}
	/* Any other total is the hart's to report. */
	restarting();
	at = tick(1U);
	make_restarted(1U, at, at - 0x8U, at);
	set_body(BE_MVP_RESTARTED_TOTALS + BE_MVP_SHUTDOWN_EXITS, ALL_ONES);
	set_body(BE_MVP_RESTARTED_TOTALS + BE_MVP_SHUTDOWN_TAKE, ALL_ONES);
	set_body(BE_MVP_RESTARTED_DROPPED, ALL_ONES);
	expect(1U, BE_MVP_STEP_RESTARTED);

	/* The earlier run's denials reconciled, and counted again from 1. */
	both();
	make_denial(1U);
	expect(1U, BE_MVP_STEP_DENIAL);
	++denials[1];
	restart_decided(COLD);
	restart_sent(0U, 0U);
	restarted_next();
	expect(1U, BE_MVP_STEP_RESTARTED);
	CHECK(ctl.domain[1].denials == 0U);
	make_denial(1U);
	expect(1U, BE_MVP_STEP_DENIAL);

	/* A second restart: its own request is never stale, and its marks
	 * are given again. */
	restarting();
	restarted_next();
	expect(1U, BE_MVP_STEP_RESTARTED);
	entered[1] = times[1];
	lines[1] = 0U;
	requests[1] = 0U;
	restart_decided(WARM);
	restart_sent(0U, 0U);
	restarted_next();
	expect(1U, BE_MVP_STEP_RESTARTED);
	CHECK(result.run == 2U && result.target_run == 3U &&
	      ctl.domain[1].run == 3U);

	/* A VS domain that restarts from a pause (the vocabulary's restart,
	 * set here by hand) is entered again at its RESTARTED. */
	restarting();
	ctl.domain[1].phase = BE_MVP_DOMAIN_PAUSED;
	restarted_next();
	expect(1U, BE_MVP_STEP_RESTARTED);
	CHECK(ctl.domain[1].phase == BE_MVP_DOMAIN_ENTERED);
}

/* A VS domain's records while it restarts (4.8): the earlier run's line,
 * PONG, and FAIL; the new run's FAIL; nothing else. */
static void test_while_restarting(void)
{
	static const be_u32 refused_types[2] = { BE_MVP_RECORD_SHUTDOWN,
						 BE_MVP_RECORD_DENIAL };
	be_u64 index;

	/* The earlier run's PONG to a PING before the decision. */
	SCENARIO();
	fresh_with(grants, BE_MVP_SCENARIO_GRANTS, BE_MVP_SCENARIO_RESTARTABLE);
	drive(0U);
	CHECK(be_mvp_control_started(&ctl, 1U, harts[1]) == 1);
	make(BE_MVP_RECORD_READY, 1U, tick(1U), BE_MVP_READY_WORDS);
	expect(1U, BE_MVP_STEP_READY);
	entered[1] = tick(1U);
	make(BE_MVP_RECORD_ENTERED, 1U, entered[1], BE_MVP_ENTERED_WORDS);
	expect(1U, BE_MVP_STEP_ENTERED);
	make_line(1U, tick(1U), "first");
	expect(1U, BE_MVP_STEP_LINE);
	CHECK(result.ping == 1U);
	restart_decided(COLD);
	runs[1] -= 1U;
	make_pong(1U, tick(1U));
	expect(1U, BE_MVP_STEP_PONG);
	make_pong(1U, tick(1U));
	CHECK(apply(1U) == STEP_INVALID && result.failure == CLASS_TICK);
	/* The earlier run's FAIL, and the new run's. */
	for (index = 0U; index < 2U; ++index) {
		restarting();
		runs[1] -= index;
		make(BE_MVP_RECORD_FAIL, 1U, tick(1U), 2U);
		set_body(BE_MVP_FAIL_CLASS, BE_MVP_CLASS_RESTART);
		CHECK(apply(1U) == BE_MVP_STEP_FAIL);
	}
	/* The new run's line or PONG, or the earlier run's SHUTDOWN or
	 * DENIAL. */
	restarting();
	make_line(1U, tick(1U), "early");
	refused(1U, CLASS_RUN);
	restarting();
	make_pong(1U, tick(1U));
	refused(1U, CLASS_RUN);
	for (index = 0U; index < 2U; ++index) {
		restarting();
		runs[1] -= 1U;
		make(refused_types[index], 1U, tick(1U), 1U);
		refused(1U, CLASS_RUN);
	}
	/* No request while its own awaits. */
	restarting();
	runs[1] -= 1U;
	make_request(1U, PAUSE, 0U);
	refused(1U, CLASS_RING);
}

/* The end waits for a VS domain restarting (4.4). */
static void test_complete(void)
{
	both();
	CHECK(ask(0U, TERMINATE, 1U) == BE_MVP_STEP_DELIVER);
	make_transition(BE_MVP_RECORD_TERMINATED, 1U, 0U, 1U);
	expect(1U, BE_MVP_STEP_TERMINATED);
	CHECK(result.done == 0U);
	/* A terminated VS domain that restarts (the vocabulary's restart,
	 * set here by hand) holds the end back. */
	ctl.domain[1].restarting = 1U;
	make_shutdown(0U, tick(0U));
	expect(0U, BE_MVP_STEP_SHUTDOWN);
	CHECK(result.done == 0U && ctl.done == 0U);
	both();
	CHECK(ask(0U, TERMINATE, 1U) == BE_MVP_STEP_DELIVER);
	make_transition(BE_MVP_RECORD_TERMINATED, 1U, 0U, 1U);
	expect(1U, BE_MVP_STEP_TERMINATED);
	make_shutdown(0U, tick(0U));
	expect(0U, BE_MVP_STEP_SHUTDOWN);
	CHECK(result.done == 1U && ctl.done == 1U);
	/* VS domain 0 shut down while VS domain 1 restarts: the run goes
	 * on to VS domain 1's own end. */
	restarting();
	make_shutdown(0U, tick(0U));
	expect(0U, BE_MVP_STEP_SHUTDOWN);
	CHECK(result.done == 0U);
	restarted_next();
	expect(1U, BE_MVP_STEP_RESTARTED);
	CHECK(result.done == 0U);
	entered[1] = times[1];
	lines[1] = 0U;
	requests[1] = 0U;
	make_line(1U, tick(1U), "again");
	expect(1U, BE_MVP_STEP_LINE);
	++lines[1];
	make_pong(1U, tick(1U));
	expect(1U, BE_MVP_STEP_PONG);
	make_shutdown(1U, tick(1U));
	expect(1U, BE_MVP_STEP_SHUTDOWN);
	CHECK(result.done == 1U && ctl.done == 1U);
}

/* No run past BE_MVP_RUN_MAX (4.8). */
static void test_wrap(void)
{
	both();
	ctl.domain[1].run = BE_MVP_RUN_MAX - 1U;
	runs[1] = BE_MVP_RUN_MAX - 1U;
	restart_decided(COLD);
	CHECK(ctl.domain[1].run == BE_MVP_RUN_MAX);
	both();
	ctl.domain[1].run = BE_MVP_RUN_MAX;
	runs[1] = BE_MVP_RUN_MAX;
	make_request(1U, COLD, 1U);
	refused(1U, CLASS_RUN);
}

/* PAUSED and TERMINATED name the target's run as bound (4.8). */
static void test_paused_run(void)
{
	be_u32 type;

	for (type = BE_MVP_RECORD_PAUSED; type <= BE_MVP_RECORD_TERMINATED;
	     ++type) {
		enum be_mvp_step step = type == BE_MVP_RECORD_PAUSED ?
			BE_MVP_STEP_PAUSED : BE_MVP_STEP_TERMINATED;
		be_u64 fid = type == BE_MVP_RECORD_PAUSED ? PAUSE : TERMINATE;

		both();
		CHECK(ask(0U, fid, 1U) == BE_MVP_STEP_DELIVER);
		make_transition(type, 1U, 0U, 1U);
		expect(1U, step);
		CHECK(result.answer == 1U && result.requester == 0U &&
		      result.run == 1U && result.target_run == 1U);
		both();
		CHECK(ask(0U, fid, 1U) == BE_MVP_STEP_DELIVER);
		make_transition(type, 1U, 0U, 2U);
		refused(1U, CLASS_RUN);
		CHECK(result.run == 2U);
		both();
		CHECK(ask(0U, fid, 1U) == BE_MVP_STEP_DELIVER);
		make_transition(type, 1U, 0U, 0U);
		refused(1U, CLASS_RUN);
		/* After a restart, the new run is the one bound. */
		restarting();
		restarted_next();
		expect(1U, BE_MVP_STEP_RESTARTED);
		ctl.place = 0U;
		CHECK(ask(0U, fid, 1U) == BE_MVP_STEP_DELIVER);
		CHECK(result.target_run == 2U);
		make_transition(type, 1U, 0U, 1U);
		refused(1U, CLASS_RUN);
		restarting();
		restarted_next();
		expect(1U, BE_MVP_STEP_RESTARTED);
		CHECK(ask(0U, fid, 1U) == BE_MVP_STEP_DELIVER);
		make_transition(type, 1U, 0U, 2U);
		expect(1U, step);
		CHECK(result.run == 1U && result.target_run == 2U);
	}
}

/* Hart 0 takes VS domain 1's next record from its ring, and applies it. */
static enum be_mvp_step take_apply(void)
{
	CHECK(be_mvp_ring_publish(&out[1]) == 1);
	(void)be_mvp_ring_acquire(&drain[1]);
	ctl.place = drain[1].cursor;
	CHECK(be_mvp_ring_take(&drain[1], &taken) == BE_MVP_RING_RECORD);
	return be_mvp_control_record(&ctl, 1U, &taken, &result);
}

/* One own restart end to end: the hart's posts through the rings to hart
 * 0, and hart 0's RESTART back. */
static void test_end_to_end(void)
{
	struct be_mvp_counts earlier;
	be_u64 stamps[BE_MVP_RESTART_STAMPS];
	be_u64 places[BE_MVP_DOMAINS];
	be_u64 heads[BE_MVP_DOMAINS];
	be_u64 words[BE_MVP_RESTART_WORDS];
	be_u64 posted;
	be_u64 index;

	SCENARIO();
	open_hart();
	fresh_with(grants, BE_MVP_SCENARIO_GRANTS, BE_MVP_SCENARIO_RESTARTABLE);
	drive(0U);
	CHECK(be_mvp_control_started(&ctl, 1U, harts[1]) == 1);
	make(BE_MVP_RECORD_READY, 1U, 0x100U, BE_MVP_READY_WORDS);
	expect(1U, BE_MVP_STEP_READY);
	make(BE_MVP_RECORD_ENTERED, 1U, 0x110U, BE_MVP_ENTERED_WORDS);
	expect(1U, BE_MVP_STEP_ENTERED);
	/* The first run: a line, hart 0's PING, the PONG. */
	CHECK(be_mvp_console_feed(&hart, &out[1], (const be_u8 *)"hello\n", 6U,
				  0x120U) == 1U);
	CHECK(take_apply() == BE_MVP_STEP_LINE && result.ping == 1U);
	CHECK(be_mvp_ring_post(&in_writer, BE_MVP_RECORD_PING, 0x130U,
			       (const be_u8 *)0, 0U) == 1);
	CHECK(be_mvp_ring_publish(&in_writer) == 1);
	(void)be_mvp_ring_acquire(&in);
	CHECK(tick_once(&posted) == 1 && posted == 1U);
	CHECK(take_apply() == BE_MVP_STEP_PONG);
	/* A partial line, then the reboot. */
	CHECK(be_mvp_console_feed(&hart, &out[1], (const be_u8 *)"bye", 3U,
				  0x3100U) == 0U);
	reboot(BE_MVP_SRST_TYPE_COLD_REBOOT, 0x3200U);
	CHECK(take_apply() == BE_MVP_STEP_RESTART);
	CHECK(result.run == 1U && result.target_run == 2U &&
	      result.fid == COLD && result.answer == 0U);
	/* The marks: VS domain 0's ring at its head, so RESTART is due. */
	CHECK(be_mvp_ring_publish(&out[0]) == 1);
	heads[0] = be_mvp_ring_acquire(&drain[0]) + drain[0].cursor;
	heads[1] = ALL_ONES;
	CHECK(be_mvp_control_marks(&ctl, 1U, heads) == 1);
	places[0] = drain[0].cursor;
	places[1] = drain[1].cursor;
	CHECK(be_mvp_control_restart_due(&ctl, 1U, places, words) == 1);
	to_hart(BE_MVP_RECORD_RESTART, words, BE_MVP_RESTART_WORDS);
	CHECK(be_mvp_wait_serve(&hart, &in, &out[1], 0x32ffU, 0x3300U,
				&posted) == 1 && posted == 1U);
	CHECK(hart.phase == BE_MVP_PHASE_RESTARTING && hart.run == 2U);
	/* The earlier run's partial line, while it restarts. */
	CHECK(take_apply() == BE_MVP_STEP_LINE && result.ping == 0U);
	CHECK(ctl.body.length == 3U && memcmp(ctl.body.payload, "bye", 3U) == 0);
	/* Its restart's report: the earlier run's counts, then zero. */
	earlier = hart.counts;
	for (index = 0U; index < BE_MVP_RESTART_STAMPS; ++index)
		stamps[index] = 0x3400U + index;
	hart.counts = (struct be_mvp_counts){ 0 };
	CHECK(be_mvp_post_restarted(&hart, &out[1], &earlier, 0x110U, stamps,
				    0x3500U, 0x3600U) == 1);
	CHECK(take_apply() == BE_MVP_STEP_RESTARTED);
	CHECK(result.answer == 0U && result.run == 1U &&
	      result.target_run == 2U &&
	      result.shown == BE_MVP_TARGET_RESTARTED &&
	      ctl.domain[1].entered == 0x3500U && ctl.domain[1].run == 2U);
	/* The new run. */
	hart.phase = BE_MVP_PHASE_RUNNING;
	hart.awaiting = 0U;
	CHECK(be_mvp_console_feed(&hart, &out[1], (const be_u8 *)"again\n", 6U,
				  0x3700U) == 1U);
	CHECK(take_apply() == BE_MVP_STEP_LINE && result.ping == 1U);
	CHECK(ctl.body.length == 5U && ctl.failed == 0U);
	CHECK(be_mvp_ring_publish(&out[1]) == 1);
	CHECK(be_mvp_ring_acquire(&drain[1]) == 0U);
}

/* ------------------------------------------------------ the vocabulary */

#define RESUME			BE_MVP_SBI_MGMT_RESUME
#define RESTART			BE_MVP_SBI_MGMT_RESTART

/* FIDs 2 and 3 at the VS-domain hart (4.4): requests, as FIDs 0 and 1,
 * with their target and no bits; FIDs 4 on, no request. */
static void test_vocabulary_calls(void)
{
	static const be_u64 fids[2] = { RESUME, RESTART };
	be_u64 index;

	for (index = 0U; index < 2U; ++index) {
		SCENARIO();
		open_hart();
		CHECK(call(BE_MVP_SBI_EID_MGMT, fids[index], 0U, 0x99U) ==
		      BE_MVP_ACTION_MGMT);
		CHECK(outcome.fid == fids[index] && outcome.target == 0U &&
		      outcome.error == BE_MVP_SBI_SUCCESS &&
		      hart.counts.mgmt == 1U && hart.counts.refused == 0U);
		CHECK(be_mvp_post_mgmt_request(&hart, &out[1], &outcome,
					       0x500U) == 1);
		CHECK(hart.awaiting == 1U && hart.awaiting_fid == fids[index]);
		next(1U, BE_MVP_RECORD_MGMT_REQUEST,
		     BE_MVP_MGMT_REQUEST_WORDS * WORD);
		CHECK(word(BE_MVP_MGMT_REQUEST_FID) == fids[index] &&
		      word(BE_MVP_MGMT_REQUEST_TARGET) == 0U &&
		      word(BE_MVP_MGMT_REQUEST_SEQ) == 1U &&
		      word(BE_MVP_MGMT_REQUEST_RUN) == 1U &&
		      word(BE_MVP_MGMT_REQUEST_BITS) == 0U);
	}
	/* FIDs 6 on are no function of the extension's; FIDs 4 and 5 are
	 * test_notify_calls()'s. */
	for (index = 6U; index < 8U; ++index) {
		SCENARIO();
		open_hart();
		CHECK(call(BE_MVP_SBI_EID_MGMT, index, 0U, 0U) ==
		      BE_MVP_ACTION_RETURN);
		CHECK(outcome.error == BE_MVP_SBI_ERR_NOT_SUPPORTED &&
		      hart.counts.refused == 1U && hart.counts.mgmt == 0U);
		CHECK(be_mvp_post_mgmt_request(&hart, &out[1], &outcome,
					       0x500U) == 0);
		none_left(1U);
	}
}

/* The decision on FIDs 2 and 3 (4.4): enter for a resume, restart on a
 * restartable target for a restart; check 4 by the target's state; the
 * checks in their order, the first that fails answering. */
static void test_vocabulary_decide(void)
{
	static const struct be_mvp_mgmt_grant no_enter[1] = {
		{ 0U, 1U, BE_MVP_MGMT_PAUSE | BE_MVP_MGMT_TERMINATE |
			  BE_MVP_MGMT_RESTART },
	};
	static const struct be_mvp_mgmt_grant no_restart[1] = {
		{ 0U, 1U, BE_MVP_MGMT_PAUSE | BE_MVP_MGMT_TERMINATE |
			  BE_MVP_MGMT_ENTER },
	};
	static const struct be_mvp_mgmt_grant enter_only[1] = {
		{ 0U, 1U, BE_MVP_MGMT_ENTER },
	};
	static const struct be_mvp_mgmt_grant restart_only[1] = {
		{ 0U, 1U, BE_MVP_MGMT_RESTART },
	};
	static const struct be_mvp_mgmt_grant everything[2] = {
		{ 0U, 1U, ALL_ONES }, { 1U, 0U, ALL_ONES },
	};
	be_u32 state;

	/* Resume: a paused target alone; restart: a paused or a terminated
	 * one. */
	SCENARIO();
	for (state = 0U; state < (be_u32)BE_MVP_TARGET_COUNT; ++state) {
		enum be_mvp_target_state shown =
			(enum be_mvp_target_state)state;
		int paused = state == (be_u32)BE_MVP_TARGET_PAUSED;
		int ended = state == (be_u32)BE_MVP_TARGET_TERMINATED;

		CHECK(decide(grants, 1U, 0U, RESUME, 1U, shown, 0x2U) ==
		      (paused ? DELIVER : INVALID_STATE));
		CHECK(decide(grants, 1U, 0U, RESTART, 1U, shown, 0x2U) ==
		      (paused || ended ? DELIVER : INVALID_STATE));
	}
	/* Each function its own word: enter grants no restart, restart no
	 * resume, and pause and terminate grant neither. */
	SCENARIO();
	CHECK(decide(enter_only, 1U, 0U, RESUME, 1U, BE_MVP_TARGET_PAUSED,
		     0U) == DELIVER);
	CHECK(decide(enter_only, 1U, 0U, RESTART, 1U, BE_MVP_TARGET_PAUSED,
		     0x2U) == DENIED);
	CHECK(decide(restart_only, 1U, 0U, RESTART, 1U,
		     BE_MVP_TARGET_TERMINATED, 0x2U) == DELIVER);
	CHECK(decide(restart_only, 1U, 0U, RESUME, 1U, BE_MVP_TARGET_PAUSED,
		     0x2U) == DENIED);
	CHECK(decide(no_enter, 1U, 0U, RESUME, 1U, BE_MVP_TARGET_PAUSED,
		     0x2U) == DENIED);
	CHECK(decide(no_restart, 1U, 0U, RESTART, 1U, BE_MVP_TARGET_PAUSED,
		     0x2U) == DENIED);
	CHECK(decide((const struct be_mvp_mgmt_grant *)0, 0U, 0U, RESUME, 1U,
		     BE_MVP_TARGET_PAUSED, 0x3U) == DENIED);
	CHECK(decide((const struct be_mvp_mgmt_grant *)0, 0U, 0U, RESTART, 1U,
		     BE_MVP_TARGET_PAUSED, 0x3U) == DENIED);
	/* A restart's target restartable too, whatever is granted; a
	 * resume's need not be. */
	SCENARIO();
	CHECK(decide(grants, 1U, 0U, RESTART, 1U, BE_MVP_TARGET_PAUSED, 0U) ==
	      DENIED);
	CHECK(decide(grants, 1U, 0U, RESTART, 1U, BE_MVP_TARGET_TERMINATED,
		     0x1U) == DENIED);
	CHECK(decide(everything, 2U, 1U, RESTART, 0U, BE_MVP_TARGET_PAUSED,
		     0x2U) == DENIED);
	CHECK(decide(everything, 2U, 1U, RESTART, 0U, BE_MVP_TARGET_PAUSED,
		     0x1U) == DELIVER);
	CHECK(decide(grants, 1U, 0U, RESUME, 1U, BE_MVP_TARGET_PAUSED, 0U) ==
	      DELIVER);
	/* The caller itself, never granted; another's grant, not its own. */
	CHECK(decide(everything, 2U, 1U, RESTART, 1U, BE_MVP_TARGET_PAUSED,
		     0x3U) == DENIED);
	CHECK(decide(everything, 2U, 0U, RESUME, 0U, BE_MVP_TARGET_PAUSED,
		     0x3U) == DENIED);
	CHECK(decide(grants, 1U, 1U, RESUME, 0U, BE_MVP_TARGET_PAUSED,
		     0x3U) == DENIED);
	/* The order: a target that is no VS domain, then the grant, then
	 * the state. */
	SCENARIO();
	CHECK(decide(grants, 1U, 0U, RESUME, 2U, BE_MVP_TARGET_RUNNING,
		     0x2U) == BE_MVP_SBI_ERR_INVALID_PARAM);
	CHECK(decide(no_restart, 1U, 0U, RESTART, BE_MVP_DOMAINS,
		     BE_MVP_TARGET_RUNNING, 0U) ==
	      BE_MVP_SBI_ERR_INVALID_PARAM);
	CHECK(decide(no_enter, 1U, 0U, RESUME, 1U, BE_MVP_TARGET_RUNNING,
		     0x2U) == DENIED);
	CHECK(decide(grants, 1U, 0U, RESTART, 1U, BE_MVP_TARGET_RUNNING, 0U) ==
	      DENIED);
	CHECK(decide(grants, 1U, 0U, RESTART, 1U, BE_MVP_TARGET_STALE, 0U) ==
	      DENIED);
	/* FID 5 and on are not a request of the vocabulary's here; FID 4's
	 * decision is test_notify_decide()'s. */
	for (state = 5U; state < 8U; ++state)
		CHECK(decide(everything, 2U, 0U, state, 1U,
			     BE_MVP_TARGET_PAUSED, 0x3U) ==
		      BE_MVP_SBI_ERR_NOT_SUPPORTED);
}

/* RESUME at the hart (4.4): a paused hart's alone, answered RESUMED with
 * PAUSED's words, the hart running again; any other phase, the wrong
 * words, or another run, the hart failed. */
static void test_resume_order(void)
{
	be_u64 posted;

	SCENARIO();
	open_hart();
	order(BE_MVP_RECORD_PAUSE, 0U, 1U);
	CHECK(tick_once(&posted) == 1 && posted == 1U &&
	      hart.phase == BE_MVP_PHASE_PAUSED);
	hart.counts.exits = 0x44U;
	order(BE_MVP_RECORD_RESUME, 0U, 1U);
	CHECK(wait_once(&posted) == 1 && posted == 1U);
	CHECK(hart.phase == BE_MVP_PHASE_RUNNING && hart.by == 0U &&
	      hart.awaiting == 0U && hart.run == 1U);
	next(1U, BE_MVP_RECORD_PAUSED, BE_MVP_PAUSED_WORDS * WORD);
	next(1U, BE_MVP_RECORD_RESUMED, BE_MVP_RESUMED_WORDS * WORD);
	CHECK(word(BE_MVP_RESUMED_EXITS) == 0x44U &&
	      word(BE_MVP_RESUMED_BY) == 0U && word(BE_MVP_RESUMED_RUN) == 1U &&
	      taken.time == 0x3000U);
	none_left(1U);
	/* Running again: a PING at its tick, then a pause and a resume
	 * again, and a resume and a pause in one pass. */
	CHECK(be_mvp_ring_post(&in_writer, BE_MVP_RECORD_PING, 0x2100U,
			       (const be_u8 *)0, 0U) == 1);
	CHECK(be_mvp_ring_publish(&in_writer) == 1);
	(void)be_mvp_ring_acquire(&in);
	CHECK(tick_once(&posted) == 1 && posted == 1U);
	next(1U, BE_MVP_RECORD_PONG, WORD + BE_MVP_PONG_WORDS * WORD);
	order(BE_MVP_RECORD_PAUSE, 0U, 1U);
	CHECK(tick_once(&posted) == 1 && hart.phase == BE_MVP_PHASE_PAUSED);
	order(BE_MVP_RECORD_RESUME, 0U, 1U);
	order(BE_MVP_RECORD_PAUSE, 0U, 1U);
	CHECK(wait_once(&posted) == 1 && posted == 2U &&
	      hart.phase == BE_MVP_PHASE_PAUSED);
	next(1U, BE_MVP_RECORD_PAUSED, BE_MVP_PAUSED_WORDS * WORD);
	next(1U, BE_MVP_RECORD_RESUMED, BE_MVP_RESUMED_WORDS * WORD);
	next(1U, BE_MVP_RECORD_PAUSED, BE_MVP_PAUSED_WORDS * WORD);
	order(BE_MVP_RECORD_RESUME, 0U, 1U);
	CHECK(wait_once(&posted) == 1 && hart.phase == BE_MVP_PHASE_RUNNING);

	/* Running, waiting for an answer, or terminated: refused. */
	SCENARIO();
	open_hart();
	order(BE_MVP_RECORD_RESUME, 0U, 1U);
	CHECK(tick_once(&posted) == 0);
	failed(CLASS_TICK);
	open_hart();
	CHECK(call(BE_MVP_SBI_EID_MGMT, PAUSE, 0U, 0U) == BE_MVP_ACTION_MGMT);
	CHECK(be_mvp_post_mgmt_request(&hart, &out[1], &outcome, 0x500U) == 1);
	order(BE_MVP_RECORD_RESUME, 0U, 1U);
	CHECK(wait_once(&posted) == 0);
	failed(CLASS_TICK);
	open_hart();
	order(BE_MVP_RECORD_TERMINATE, 0U, 1U);
	CHECK(tick_once(&posted) == 1 && hart.phase == BE_MVP_PHASE_TERMINATED);
	order(BE_MVP_RECORD_RESUME, 0U, 1U);
	CHECK(wait_once(&posted) == 0);
	failed(CLASS_TICK);
	/* Resumed twice in one pass: the second finds it running. */
	open_hart();
	order(BE_MVP_RECORD_PAUSE, 0U, 1U);
	CHECK(tick_once(&posted) == 1);
	order(BE_MVP_RECORD_RESUME, 0U, 1U);
	order(BE_MVP_RECORD_RESUME, 0U, 1U);
	CHECK(wait_once(&posted) == 0);
	failed(CLASS_TICK);
	/* No management extension: no order at all. */
	open_hart();
	order(BE_MVP_RECORD_PAUSE, 0U, 1U);
	CHECK(tick_once(&posted) == 1);
	hart.accept_mgmt = 0U;
	order(BE_MVP_RECORD_RESUME, 0U, 1U);
	CHECK(wait_once(&posted) == 0);
	failed(CLASS_TICK);

	/* Its words: two, the requester a VS domain, the run its own. */
	SCENARIO();
	open_hart();
	order(BE_MVP_RECORD_PAUSE, 0U, 1U);
	CHECK(tick_once(&posted) == 1);
	{
		be_u64 words[3] = { 0U, 1U, 0U };

		to_hart(BE_MVP_RECORD_RESUME, words, 3U);
	}
	CHECK(wait_once(&posted) == 0);
	failed(CLASS_TICK);
	open_hart();
	order(BE_MVP_RECORD_PAUSE, 0U, 1U);
	CHECK(tick_once(&posted) == 1);
	{
		be_u64 words[1] = { 0U };

		to_hart(BE_MVP_RECORD_RESUME, words, 1U);
	}
	CHECK(wait_once(&posted) == 0);
	failed(CLASS_TICK);
	open_hart();
	order(BE_MVP_RECORD_PAUSE, 0U, 1U);
	CHECK(tick_once(&posted) == 1);
	order(BE_MVP_RECORD_RESUME, BE_MVP_DOMAINS, 1U);
	CHECK(wait_once(&posted) == 0);
	failed(CLASS_TICK);
	open_hart();
	order(BE_MVP_RECORD_PAUSE, 0U, 1U);
	CHECK(tick_once(&posted) == 1);
	order(BE_MVP_RECORD_RESUME, 0U, 2U);
	CHECK(wait_once(&posted) == 0);
	failed(CLASS_RUN);
	open_hart();
	order(BE_MVP_RECORD_PAUSE, 0U, 1U);
	CHECK(tick_once(&posted) == 1);
	order(BE_MVP_RECORD_RESUME, 0U, 0U);
	CHECK(wait_once(&posted) == 0);
	failed(CLASS_RUN);
}

/* VS domain 1 paused, or terminated, at VS domain 0's request. */
static void stopped_by_0(be_u32 type)
{
	int paused = type == (be_u32)BE_MVP_RECORD_PAUSED;

	CHECK(ask(0U, paused ? PAUSE : TERMINATE, 1U) == BE_MVP_STEP_DELIVER);
	make_transition(type, 1U, 0U, runs[1]);
	expect(1U, paused ? BE_MVP_STEP_PAUSED : BE_MVP_STEP_TERMINATED);
}

/* A paused VS domain with VS domain 0's resume delivered to it. */
static void resume_delivered(void)
{
	both();
	stopped_by_0(BE_MVP_RECORD_PAUSED);
	CHECK(ask(0U, RESUME, 1U) == BE_MVP_STEP_DELIVER);
}

/* Hart 0's resume (4.4): delivered to a paused VS domain alone, bound to
 * its run; RESUMED answers it, the VS domain running again. */
static void test_resume(void)
{
	be_u64 asked;

	resume_delivered();
	asked = times[0];
	CHECK(result.answer == 0U && result.requester == 0U &&
	      result.seq == requests[0] && result.fid == RESUME &&
	      result.target == 1U && result.run == 1U &&
	      result.target_run == 1U);
	CHECK(mgmt.domain[1].pending == 1U && mgmt.domain[1].by == 0U &&
	      mgmt.domain[1].fid == RESUME &&
	      mgmt.domain[1].seq == requests[0] && mgmt.domain[1].run == 1U &&
	      mgmt.domain[1].target_run == 1U &&
	      mgmt.domain[0].awaiting == 1U &&
	      ctl.domain[1].phase == BE_MVP_DOMAIN_PAUSED);
	make_transition(BE_MVP_RECORD_RESUMED, 1U, 0U, 1U);
	expect(1U, BE_MVP_STEP_RESUMED);
	CHECK(result.answer == 1U && result.requester == 0U &&
	      result.seq == requests[0] && result.fid == RESUME &&
	      result.target == 1U && result.result == BE_MVP_SBI_SUCCESS &&
	      result.shown == BE_MVP_TARGET_RUNNING && result.run == 1U &&
	      result.target_run == 1U && result.requested == asked &&
	      result.done == 0U);
	CHECK(ctl.domain[1].phase == BE_MVP_DOMAIN_ENTERED &&
	      mgmt.domain[1].pending == 0U && mgmt.domain[0].awaiting == 0U &&
	      ctl.domain[1].run == 1U && ctl.domain[1].restarting == 0U);
	/* Its records again, a pause and a resume again, and its end. */
	make_line(1U, tick(1U), "on");
	expect(1U, BE_MVP_STEP_LINE);
	CHECK(result.ping == 0U);
	++lines[1];
	stopped_by_0(BE_MVP_RECORD_PAUSED);
	CHECK(ask(0U, RESUME, 1U) == BE_MVP_STEP_DELIVER);
	make_transition(BE_MVP_RECORD_RESUMED, 1U, 0U, 1U);
	expect(1U, BE_MVP_STEP_RESUMED);
	make_shutdown(1U, tick(1U));
	expect(1U, BE_MVP_STEP_SHUTDOWN);
	CHECK(result.answer == 0U);

	/* RESUMED's checks: a resume pending, its requester named, a
	 * paused VS domain, the run bound, its words. */
	SCENARIO();
	both();
	make_transition(BE_MVP_RECORD_RESUMED, 1U, 0U, 1U);
	refused(1U, CLASS_RING);
	both();
	CHECK(ask(0U, PAUSE, 1U) == BE_MVP_STEP_DELIVER);
	make_transition(BE_MVP_RECORD_RESUMED, 1U, 0U, 1U);
	refused(1U, CLASS_RING);
	both();
	stopped_by_0(BE_MVP_RECORD_PAUSED);
	CHECK(ask(0U, TERMINATE, 1U) == BE_MVP_STEP_DELIVER);
	make_transition(BE_MVP_RECORD_RESUMED, 1U, 0U, 1U);
	refused(1U, CLASS_RING);
	resume_delivered();
	make_transition(BE_MVP_RECORD_RESUMED, 1U, 1U, 1U);
	refused(1U, CLASS_RING);
	resume_delivered();
	make_transition(BE_MVP_RECORD_PAUSED, 1U, 0U, 1U);
	refused(1U, CLASS_RING);
	resume_delivered();
	ctl.domain[1].phase = BE_MVP_DOMAIN_ENTERED;
	make_transition(BE_MVP_RECORD_RESUMED, 1U, 0U, 1U);
	refused(1U, CLASS_RING);
	resume_delivered();
	make_transition(BE_MVP_RECORD_RESUMED, 1U, 0U, 2U);
	refused(1U, CLASS_RUN);
	CHECK(result.run == 2U);
	resume_delivered();
	make(BE_MVP_RECORD_RESUMED, 1U, tick(1U), 2U);
	set_body(BE_MVP_RESUMED_BY, 0U);
	refused(1U, CLASS_RING);
	resume_delivered();
	make_transition(BE_MVP_RECORD_RESUMED, 1U, 0U, 1U);
	record.length += WORD;
	refused(1U, CLASS_RING);
	/* A record that still names a resume but is not pending (no path
	 * leaves one: every answer clears the record, set here by hand). */
	resume_delivered();
	mgmt.domain[1].pending = 0U;
	make_transition(BE_MVP_RECORD_RESUMED, 1U, 0U, 1U);
	refused(1U, CLASS_RING);
}

/* Refusals at once (4.4), each with the state that refused it, and the
 * requests that hart 0 never decides. */
static void test_vocabulary_refused(void)
{
	be_u64 heads[BE_MVP_DOMAINS] = { 0x100U, 0U };

	/* Running, not granted, itself, or no VS domain. */
	SCENARIO();
	both();
	decided(0U, RESUME, 1U, INVALID_STATE, BE_MVP_TARGET_RUNNING);
	CHECK(result.target_run == 1U);
	decided(0U, RESTART, 1U, INVALID_STATE, BE_MVP_TARGET_RUNNING);
	decided(1U, RESUME, 0U, DENIED, BE_MVP_TARGET_COUNT);
	decided(1U, RESTART, 1U, DENIED, BE_MVP_TARGET_COUNT);
	decided(0U, RESUME, 0U, DENIED, BE_MVP_TARGET_COUNT);
	decided(0U, RESTART, 2U, BE_MVP_SBI_ERR_INVALID_PARAM,
		BE_MVP_TARGET_COUNT);
	CHECK(result.target_run == 0U);
	/* Paused: a pause again; terminated: a resume, a pause, a
	 * terminate; not restartable: a restart, denied. */
	stopped_by_0(BE_MVP_RECORD_PAUSED);
	decided(0U, PAUSE, 1U, INVALID_STATE, BE_MVP_TARGET_PAUSED);
	stopped_by_0(BE_MVP_RECORD_TERMINATED);
	decided(0U, RESUME, 1U, INVALID_STATE, BE_MVP_TARGET_TERMINATED);
	decided(0U, PAUSE, 1U, INVALID_STATE, BE_MVP_TARGET_TERMINATED);
	decided(0U, TERMINATE, 1U, INVALID_STATE, BE_MVP_TARGET_TERMINATED);
	SCENARIO();
	fresh_with(grants, BE_MVP_SCENARIO_GRANTS, 0U);
	drive(0U);
	drive(1U);
	stopped_by_0(BE_MVP_RECORD_PAUSED);
	decided(0U, RESTART, 1U, DENIED, BE_MVP_TARGET_COUNT);
	CHECK(ctl.domain[1].restarting == 0U && ctl.domain[1].run == 1U);
	/* Shut down. */
	both();
	make_shutdown(1U, tick(1U));
	expect(1U, BE_MVP_STEP_SHUTDOWN);
	decided(0U, RESUME, 1U, INVALID_STATE, BE_MVP_TARGET_SHUTDOWN);
	decided(0U, RESTART, 1U, INVALID_STATE, BE_MVP_TARGET_SHUTDOWN);
	/* Involved: VS domain 0's pause answered before its target took
	 * it (a test switch does that; here, by hand), the order still
	 * pending on VS domain 1. */
	SCENARIO();
	both();
	CHECK(ask(0U, PAUSE, 1U) == BE_MVP_STEP_DELIVER);
	mgmt.domain[0].awaiting = 0U;
	decided(0U, RESTART, 1U, INVALID_STATE, BE_MVP_TARGET_PENDING);
	decided(0U, RESUME, 1U, INVALID_STATE, BE_MVP_TARGET_PENDING);
	CHECK(mgmt.domain[1].pending == 1U && mgmt.domain[1].fid == PAUSE &&
	      ctl.domain[1].restarting == 0U && ctl.domain[1].run == 1U);
	/* Restarting, at or above its mark. */
	both();
	restart_decided(COLD);
	CHECK(be_mvp_control_marks(&ctl, 1U, heads) == 1);
	ctl.place = 0x100U;
	decided(0U, RESTART, 1U, INVALID_STATE, BE_MVP_TARGET_RESTARTING);
	decided(0U, RESUME, 1U, INVALID_STATE, BE_MVP_TARGET_RESTARTING);
	CHECK(result.target_run == 2U);
	/* Stale and without authority: invalid state while stale, before
	 * the grants are read; denied after. */
	SCENARIO();
	fresh_with((const struct be_mvp_mgmt_grant *)0, 0U, 0x2U);
	drive(0U);
	drive(1U);
	restart_decided(COLD);
	ctl.place = 0U;
	decided(0U, RESUME, 1U, INVALID_STATE, BE_MVP_TARGET_STALE);
	decided(0U, RESTART, 1U, INVALID_STATE, BE_MVP_TARGET_STALE);
	CHECK(be_mvp_control_marks(&ctl, 1U, heads) == 1);
	ctl.place = 0xf8U;
	decided(0U, RESUME, 1U, INVALID_STATE, BE_MVP_TARGET_STALE);
	decided(0U, RESTART, 1U, INVALID_STATE, BE_MVP_TARGET_STALE);
	ctl.place = 0x100U;
	decided(0U, RESUME, 1U, DENIED, BE_MVP_TARGET_COUNT);
	decided(0U, RESTART, 1U, DENIED, BE_MVP_TARGET_COUNT);
	/* A second request while its first is outstanding: never decided,
	 * the ring broken (4.8); a restart while a pause is unanswered,
	 * or while a resume is. */
	SCENARIO();
	both();
	CHECK(ask(0U, PAUSE, 1U) == BE_MVP_STEP_DELIVER);
	make_request(0U, RESTART, 1U);
	refused(0U, CLASS_RING);
	resume_delivered();
	make_request(0U, RESTART, 1U);
	refused(0U, CLASS_RING);
}

/* A peer's restart (4.4 and 4.8): delivered to a paused or a terminated
 * restartable VS domain; the target's run advanced and its marks set;
 * RESTART naming the requester; RESTARTED answering it. */
static void test_peer_restart(void)
{
	static const be_u32 types[2] = {
		BE_MVP_RECORD_PAUSED, BE_MVP_RECORD_TERMINATED,
	};
	be_u64 heads[BE_MVP_DOMAINS] = { 0x200U, ALL_ONES };
	be_u64 places[BE_MVP_DOMAINS] = { 0x1f8U, 0U };
	be_u64 words[BE_MVP_RESTART_WORDS];
	be_u32 index;
	be_u64 asked;
	be_u64 at;

	for (index = 0U; index < 2U; ++index) {
		SCENARIO();
		both();
		stopped_by_0(types[index]);
		CHECK(ask(0U, RESTART, 1U) == BE_MVP_STEP_RESTART);
		asked = times[0];
		CHECK(result.answer == 0U && result.requester == 0U &&
		      result.seq == requests[0] && result.fid == RESTART &&
		      result.target == 1U && result.run == 1U &&
		      result.target_run == 2U &&
		      result.failure == CLASS_NONE && ctl.failed == 0U);
		CHECK(ctl.domain[1].run == 2U &&
		      ctl.domain[1].restarting == 1U &&
		      ctl.domain[1].restart_posted == 0U &&
		      ctl.domain[1].marks[0] == ALL_ONES &&
		      ctl.domain[1].marks[1] == ALL_ONES &&
		      ctl.domain[0].run == 1U &&
		      ctl.domain[0].restarting == 0U);
		CHECK(mgmt.domain[1].pending == 1U && mgmt.domain[1].by == 0U &&
		      mgmt.domain[1].fid == RESTART &&
		      mgmt.domain[1].seq == requests[0] &&
		      mgmt.domain[1].run == 1U &&
		      mgmt.domain[1].target_run == 2U &&
		      mgmt.domain[0].awaiting == 1U &&
		      mgmt.domain[1].awaiting == 0U);
		/* The marks: VS domain 0's ring; RESTART due once it is
		 * taken to its mark, naming VS domain 0. */
		places[0] = 0x1f8U;
		CHECK(be_mvp_control_restart_due(&ctl, 1U, places, words) ==
		      0);
		CHECK(be_mvp_control_marks(&ctl, 1U, heads) == 1);
		CHECK(ctl.domain[1].marks[0] == 0x200U &&
		      ctl.domain[1].marks[1] == ALL_ONES);
		CHECK(be_mvp_control_restart_due(&ctl, 1U, places, words) ==
		      0);
		places[0] = 0x200U;
		CHECK(be_mvp_control_restart_due(&ctl, 1U, places, words) ==
		      1);
		CHECK(words[BE_MVP_RESTART_BY] == 0U &&
		      words[BE_MVP_RESTART_RUN] == 2U &&
		      ctl.domain[1].restart_posted == 1U);
		/* RESTARTED names VS domain 0, which it answers. */
		runs[1] = 2U;
		at = tick(1U);
		make_restarted(1U, at + 0x10U, at - 0x8U, at);
		set_body(BE_MVP_RESTARTED_BY, 0U);
		expect(1U, BE_MVP_STEP_RESTARTED);
		CHECK(result.answer == 1U && result.requester == 0U &&
		      result.seq == requests[0] && result.fid == RESTART &&
		      result.target == 1U &&
		      result.result == BE_MVP_SBI_SUCCESS &&
		      result.shown == BE_MVP_TARGET_RESTARTED &&
		      result.run == 1U && result.target_run == 2U &&
		      result.requested == asked && result.done == 0U);
		CHECK(ctl.domain[1].phase == BE_MVP_DOMAIN_ENTERED &&
		      ctl.domain[1].run == 2U &&
		      ctl.domain[1].restarting == 0U &&
		      ctl.domain[1].entered == at &&
		      mgmt.domain[0].awaiting == 0U &&
		      mgmt.domain[1].pending == 0U);
		/* The new run's records; VS domain 0's next request. */
		entered[1] = at;
		lines[1] = 0U;
		requests[1] = 0U;
		make_line(1U, tick(1U), "new");
		expect(1U, BE_MVP_STEP_LINE);
		CHECK(result.ping == 1U);
		ctl.place = 0x200U;
		CHECK(ask(0U, PAUSE, 1U) == BE_MVP_STEP_DELIVER);
		CHECK(result.target_run == 2U);
		/* The new run terminated, and its peer shut down: the end, a
		 * terminated VS domain holding nothing back (4.4). */
		make_transition(BE_MVP_RECORD_PAUSED, 1U, 0U, 2U);
		expect(1U, BE_MVP_STEP_PAUSED);
		CHECK(ask(0U, TERMINATE, 1U) == BE_MVP_STEP_DELIVER);
		make_transition(BE_MVP_RECORD_TERMINATED, 1U, 0U, 2U);
		expect(1U, BE_MVP_STEP_TERMINATED);
		CHECK(result.done == 0U);
		make_shutdown(0U, tick(0U));
		expect(0U, BE_MVP_STEP_SHUTDOWN);
		CHECK(result.done == 1U && ctl.done == 1U);
	}
	/* RESTARTED that names another requester. */
	SCENARIO();
	both();
	stopped_by_0(BE_MVP_RECORD_PAUSED);
	CHECK(ask(0U, RESTART, 1U) == BE_MVP_STEP_RESTART);
	places[0] = 0x200U;
	CHECK(be_mvp_control_marks(&ctl, 1U, heads) == 1);
	CHECK(be_mvp_control_restart_due(&ctl, 1U, places, words) == 1);
	runs[1] = 2U;
	at = tick(1U);
	make_restarted(1U, at + 0x10U, at - 0x8U, at);
	refused(1U, CLASS_RING);
}

/*
 * The guard (4.8, "hart 0 still checks"): a restart decided while a
 * request delivered to its target is unanswered answers that request
 * invalid state, the target restarting, before the restart's own request
 * takes its place. Check 4 keeps an involved target from a restart, so
 * no run reaches it without a test switch; the record is set by hand on
 * a terminated target, which shows terminated whatever is pending.
 */
static void test_guard(void)
{
	SCENARIO();
	both();
	stopped_by_0(BE_MVP_RECORD_TERMINATED);
	mgmt.domain[1].pending = 1U;
	mgmt.domain[1].by = 1U;
	mgmt.domain[1].fid = COLD;
	mgmt.domain[1].seq = 7U;
	mgmt.domain[1].time = 0x777U;
	mgmt.domain[1].run = 5U;
	mgmt.domain[1].target_run = 6U;
	mgmt.domain[1].awaiting = 1U;
	CHECK(ask(0U, RESTART, 1U) == BE_MVP_STEP_RESTART);
	CHECK(result.answer == 1U && result.requester == 1U &&
	      result.seq == 7U && result.fid == COLD && result.target == 1U &&
	      result.result == INVALID_STATE &&
	      result.shown == BE_MVP_TARGET_RESTARTING &&
	      result.requested == 0x777U && result.run == 5U &&
	      result.target_run == 6U && result.failure == CLASS_NONE &&
	      ctl.failed == 0U);
	CHECK(mgmt.domain[1].awaiting == 0U && mgmt.domain[1].pending == 1U &&
	      mgmt.domain[1].by == 0U && mgmt.domain[1].fid == RESTART &&
	      mgmt.domain[1].seq == requests[0] && mgmt.domain[1].run == 1U &&
	      mgmt.domain[1].target_run == 2U &&
	      mgmt.domain[0].awaiting == 1U);
	CHECK(ctl.domain[1].run == 2U && ctl.domain[1].restarting == 1U);
	/* Nothing pending: nothing answered at the decision. */
	both();
	stopped_by_0(BE_MVP_RECORD_TERMINATED);
	CHECK(ask(0U, RESTART, 1U) == BE_MVP_STEP_RESTART);
	CHECK(result.answer == 0U && result.requester == 0U &&
	      result.result == 0 && result.target_run == 2U);
}

/* One resume end to end: VS domain 1's hart and hart 0, through the
 * rings. */
static void test_resume_end_to_end(void)
{
	be_u64 posted;

	SCENARIO();
	open_hart();
	fresh_with(grants, BE_MVP_SCENARIO_GRANTS, BE_MVP_SCENARIO_RESTARTABLE);
	drive(0U);
	CHECK(be_mvp_control_started(&ctl, 1U, harts[1]) == 1);
	make(BE_MVP_RECORD_READY, 1U, 0x100U, BE_MVP_READY_WORDS);
	expect(1U, BE_MVP_STEP_READY);
	make(BE_MVP_RECORD_ENTERED, 1U, 0x110U, BE_MVP_ENTERED_WORDS);
	expect(1U, BE_MVP_STEP_ENTERED);
	CHECK(ask(0U, PAUSE, 1U) == BE_MVP_STEP_DELIVER);
	order(BE_MVP_RECORD_PAUSE, 0U, result.target_run);
	CHECK(tick_once(&posted) == 1 && posted == 1U &&
	      hart.phase == BE_MVP_PHASE_PAUSED);
	CHECK(take_apply() == BE_MVP_STEP_PAUSED && result.answer == 1U);
	CHECK(ask(0U, RESUME, 1U) == BE_MVP_STEP_DELIVER);
	order(BE_MVP_RECORD_RESUME, 0U, result.target_run);
	CHECK(wait_once(&posted) == 1 && posted == 1U &&
	      hart.phase == BE_MVP_PHASE_RUNNING);
	CHECK(take_apply() == BE_MVP_STEP_RESUMED);
	CHECK(result.answer == 1U && result.requester == 0U &&
	      result.result == BE_MVP_SBI_SUCCESS &&
	      result.shown == BE_MVP_TARGET_RUNNING &&
	      ctl.domain[1].phase == BE_MVP_DOMAIN_ENTERED);
	CHECK(be_mvp_console_feed(&hart, &out[1], (const be_u8 *)"again\n", 6U,
				  0x3100U) == 1U);
	CHECK(take_apply() == BE_MVP_STEP_LINE && result.ping == 1U &&
	      ctl.failed == 0U);
}

/* ---------------------------------------------------- notifications */

/* VS domain 1's binding from VS domain 0, as its first entry copies it:
 * @bits, and @restart for a notice of VS domain 0's restart. */
static void bound(be_u64 bits, be_u64 restart)
{
	hart.bound_bits[0] = bits;
	hart.bound_restart[0] = restart;
}

/* Hart 0's NOTIFY to the hart: from @sender at @sender_run, @bits, the
 * hart's run as @run, and @tag. */
static void notify(be_u64 sender, be_u64 sender_run, be_u64 bits, be_u64 run,
		   be_u64 tag)
{
	be_u64 words[BE_MVP_NOTIFY_WORDS];

	words[BE_MVP_NOTIFY_SENDER] = sender;
	words[BE_MVP_NOTIFY_SENDER_RUN] = sender_run;
	words[BE_MVP_NOTIFY_BITS] = bits;
	words[BE_MVP_NOTIFY_RUN] = run;
	words[BE_MVP_NOTIFY_TAG] = tag;
	to_hart(BE_MVP_RECORD_NOTIFY, words, BE_MVP_NOTIFY_WORDS);
}

/* The NOTIFIED that the hart posted: its run, then NOTIFY's words. */
static void notified(be_u64 sender, be_u64 sender_run, be_u64 bits,
		     be_u64 tag)
{
	next(1U, BE_MVP_RECORD_NOTIFIED, BE_MVP_NOTIFIED_WORDS * WORD);
	CHECK(word(BE_MVP_NOTIFIED_RUN) == hart.run &&
	      word(BE_MVP_NOTIFIED_SENDER) == sender &&
	      word(BE_MVP_NOTIFIED_SENDER_RUN) == sender_run &&
	      word(BE_MVP_NOTIFIED_BITS) == bits &&
	      word(BE_MVP_NOTIFIED_TAG) == tag && taken.time == 0x3000U);
}

/* FIDs 4 and 5 at the VS-domain hart (4.4 and 4.7): a notify is a
 * request, its bits a1's, in its BITS word; a take returns the word,
 * clears it, and arms the doorbell, counted as a take. */
static void test_notify_calls(void)
{
	SCENARIO();
	open_hart();
	CHECK(call(BE_MVP_SBI_EID_MGMT, NOTIFY, 0U, 0x123U) ==
	      BE_MVP_ACTION_MGMT);
	CHECK(outcome.fid == NOTIFY && outcome.target == 0U &&
	      outcome.bits == 0x123U && outcome.error == BE_MVP_SBI_SUCCESS &&
	      hart.counts.mgmt == 1U && hart.counts.refused == 0U &&
	      hart.counts.take == 0U);
	CHECK(be_mvp_post_mgmt_request(&hart, &out[1], &outcome, 0x500U) == 1);
	CHECK(hart.awaiting == 1U && hart.awaiting_fid == NOTIFY);
	next(1U, BE_MVP_RECORD_MGMT_REQUEST, BE_MVP_MGMT_REQUEST_WORDS * WORD);
	CHECK(word(BE_MVP_MGMT_REQUEST_FID) == NOTIFY &&
	      word(BE_MVP_MGMT_REQUEST_TARGET) == 0U &&
	      word(BE_MVP_MGMT_REQUEST_SEQ) == 1U &&
	      word(BE_MVP_MGMT_REQUEST_RUN) == 1U &&
	      word(BE_MVP_MGMT_REQUEST_BITS) == 0x123U);
	/* Zero bits, or no VS domain, go to hart 0 too, whose check 2
	 * refuses them; another function's BITS word is zero. */
	open_hart();
	CHECK(call(BE_MVP_SBI_EID_MGMT, NOTIFY, 2U, 0U) == BE_MVP_ACTION_MGMT &&
	      outcome.bits == 0U && outcome.target == 2U);
	CHECK(be_mvp_post_mgmt_request(&hart, &out[1], &outcome, 0x500U) == 1);
	next(1U, BE_MVP_RECORD_MGMT_REQUEST, BE_MVP_MGMT_REQUEST_WORDS * WORD);
	CHECK(word(BE_MVP_MGMT_REQUEST_TARGET) == 2U &&
	      word(BE_MVP_MGMT_REQUEST_BITS) == 0U);
	open_hart();
	CHECK(call(BE_MVP_SBI_EID_MGMT, PAUSE, 0U, 0x77U) ==
	      BE_MVP_ACTION_MGMT && outcome.bits == 0U);

	/* A take: the word, then zero; armed; counted; nothing posted. */
	SCENARIO();
	open_hart();
	hart.bits = BE_U64_C(0x8000000000000081);
	CHECK(call(BE_MVP_SBI_EID_MGMT, TAKE, 7U, 9U) == BE_MVP_ACTION_RETURN);
	CHECK(outcome.error == BE_MVP_SBI_SUCCESS &&
	      outcome.value == BE_U64_C(0x8000000000000081) &&
	      outcome.resume_pc == ECALL_PC + BE_MVP_INSTRUCTION_SIZE &&
	      hart.bits == 0U && hart.armed == 1U && hart.counts.take == 1U &&
	      hart.counts.mgmt == 0U && hart.counts.refused == 0U &&
	      hart.awaiting == 0U);
	none_left(1U);
	CHECK(call(BE_MVP_SBI_EID_MGMT, TAKE, 0U, 0U) == BE_MVP_ACTION_RETURN);
	CHECK(outcome.error == BE_MVP_SBI_SUCCESS && outcome.value == 0U &&
	      hart.armed == 1U && hart.counts.take == 2U);
	/* Without the extension: not supported, the word kept, unarmed. */
	open_hart();
	hart.accept_mgmt = 0U;
	hart.bits = 0x4U;
	CHECK(call(BE_MVP_SBI_EID_MGMT, TAKE, 0U, 0U) == BE_MVP_ACTION_RETURN);
	CHECK(outcome.error == BE_MVP_SBI_ERR_NOT_SUPPORTED &&
	      hart.bits == 0x4U && hart.armed == 0U &&
	      hart.counts.refused == 1U && hart.counts.take == 0U);
}

/* NOTIFY at the VS-domain hart (4.7, hop 4): running, in its management
 * wait, or paused; the bits joined to the word; a raise owed only to a
 * running hart that is armed; NOTIFIED with its run and NOTIFY's words;
 * RESUME's raise; each refusal's class. */
static void test_notify_serve(void)
{
	static const be_u64 lengths[2] = {
		BE_MVP_NOTIFY_WORDS - 1U, BE_MVP_NOTIFY_WORDS + 1U,
	};
	be_u64 posted;
	be_u64 index;

	/* Running and unarmed: the bits joined, no raise; coalesced. */
	SCENARIO();
	open_hart();
	bound(LOW_BITS, 0U);
	notify(0U, 1U, 0x5U, 1U, BE_MVP_NOTIFY_TAG_SENDER);
	CHECK(tick_once(&posted) == 1 && posted == 1U);
	CHECK(hart.bits == 0x5U && hart.raise == 0U && hart.armed == 0U &&
	      hart.phase == BE_MVP_PHASE_RUNNING);
	notified(0U, 1U, 0x5U, BE_MVP_NOTIFY_TAG_SENDER);
	none_left(1U);
	notify(0U, 2U, 0x30U, 1U, BE_MVP_NOTIFY_TAG_SENDER);
	notify(0U, 2U, 0x1U, 1U, BE_MVP_NOTIFY_TAG_SENDER);
	CHECK(tick_once(&posted) == 1 && posted == 2U && hart.bits == 0x35U &&
	      hart.raise == 0U);
	notified(0U, 2U, 0x30U, BE_MVP_NOTIFY_TAG_SENDER);
	notified(0U, 2U, 0x1U, BE_MVP_NOTIFY_TAG_SENDER);
	CHECK(call(BE_MVP_SBI_EID_MGMT, TAKE, 0U, 0U) == BE_MVP_ACTION_RETURN &&
	      outcome.value == 0x35U && hart.bits == 0U && hart.armed == 1U);
	/* Armed: a raise owed. */
	notify(0U, 2U, LOW_BITS, 1U, BE_MVP_NOTIFY_TAG_SENDER);
	CHECK(tick_once(&posted) == 1 && posted == 1U &&
	      hart.bits == LOW_BITS && hart.raise == 1U);
	notified(0U, 2U, LOW_BITS, BE_MVP_NOTIFY_TAG_SENDER);

	/* In its management wait: taken there, a raise owed when armed. */
	SCENARIO();
	open_hart();
	bound(LOW_BITS, 0U);
	hart.armed = 1U;
	CHECK(call(BE_MVP_SBI_EID_MGMT, PAUSE, 0U, 0U) == BE_MVP_ACTION_MGMT);
	CHECK(be_mvp_post_mgmt_request(&hart, &out[1], &outcome, 0x500U) == 1);
	next(1U, BE_MVP_RECORD_MGMT_REQUEST, BE_MVP_MGMT_REQUEST_WORDS * WORD);
	notify(0U, 1U, 0x2U, 1U, BE_MVP_NOTIFY_TAG_SENDER);
	CHECK(wait_once(&posted) == 1 && posted == 1U && hart.awaiting == 1U &&
	      hart.bits == 0x2U && hart.raise == 1U);
	notified(0U, 1U, 0x2U, BE_MVP_NOTIFY_TAG_SENDER);

	/* Paused: joined, no raise; RESUME then owes one, armed and with
	 * bits; without either it owes none. */
	SCENARIO();
	open_hart();
	bound(LOW_BITS, 0U);
	hart.armed = 1U;
	order(BE_MVP_RECORD_PAUSE, 0U, 1U);
	CHECK(tick_once(&posted) == 1 && hart.phase == BE_MVP_PHASE_PAUSED);
	next(1U, BE_MVP_RECORD_PAUSED, BE_MVP_PAUSED_WORDS * WORD);
	notify(0U, 1U, 0x80U, 1U, BE_MVP_NOTIFY_TAG_SENDER);
	CHECK(wait_once(&posted) == 1 && posted == 1U && hart.bits == 0x80U &&
	      hart.raise == 0U && hart.phase == BE_MVP_PHASE_PAUSED);
	notified(0U, 1U, 0x80U, BE_MVP_NOTIFY_TAG_SENDER);
	order(BE_MVP_RECORD_RESUME, 0U, 1U);
	CHECK(wait_once(&posted) == 1 && posted == 1U &&
	      hart.phase == BE_MVP_PHASE_RUNNING && hart.raise == 1U);
	next(1U, BE_MVP_RECORD_RESUMED, BE_MVP_RESUMED_WORDS * WORD);
	for (index = 0U; index < 2U; ++index) {
		open_hart();
		hart.armed = index;
		hart.bits = index == 0U ? 0x4U : 0U;
		order(BE_MVP_RECORD_PAUSE, 0U, 1U);
		CHECK(tick_once(&posted) == 1);
		order(BE_MVP_RECORD_RESUME, 0U, 1U);
		CHECK(wait_once(&posted) == 1 &&
		      hart.phase == BE_MVP_PHASE_RUNNING && hart.raise == 0U);
	}

	/* The notice: the sender's restart bit alone, tagged. */
	SCENARIO();
	open_hart();
	bound(LOW_BITS, NOTICE_BIT);
	hart.armed = 1U;
	notify(0U, 2U, NOTICE_BIT, 1U, BE_MVP_NOTIFY_TAG_NOTICE);
	CHECK(tick_once(&posted) == 1 && posted == 1U &&
	      hart.bits == NOTICE_BIT && hart.raise == 1U);
	notified(0U, 2U, NOTICE_BIT, BE_MVP_NOTIFY_TAG_NOTICE);

	/*
	 * Refused: another phase (tick); another length (ring); another run
	 * (run); itself or no VS domain as the sender, no bits, a bit that
	 * the binding does not name, the restart bit untagged, a notice of
	 * other bits or with no restart bit bound, another tag (tick).
	 */
	SCENARIO();
	open_hart();
	bound(LOW_BITS, 0U);
	order(BE_MVP_RECORD_TERMINATE, 0U, 1U);
	CHECK(tick_once(&posted) == 1 &&
	      hart.phase == BE_MVP_PHASE_TERMINATED);
	notify(0U, 1U, 0x1U, 1U, BE_MVP_NOTIFY_TAG_SENDER);
	CHECK(wait_once(&posted) == 0);
	failed(CLASS_TICK);
	for (index = 0U; index < 2U; ++index) {
		be_u64 words[BE_MVP_NOTIFY_WORDS + 1U] = { 0U, 1U, 1U, 1U, 0U,
							   0U };

		open_hart();
		bound(LOW_BITS, 0U);
		to_hart(BE_MVP_RECORD_NOTIFY, words, lengths[index]);
		CHECK(tick_once(&posted) == 0);
		failed(CLASS_RING);
	}
	for (index = 0U; index < 3U; ++index) {
		static const be_u64 runs_wrong[3] = { 0U, 2U, ALL_ONES };

		open_hart();
		bound(LOW_BITS, 0U);
		notify(0U, 1U, 0x1U, runs_wrong[index],
		       BE_MVP_NOTIFY_TAG_SENDER);
		CHECK(tick_once(&posted) == 0);
		failed(CLASS_RUN);
	}
	/* Row 8's switch (5.3; STALE_NOTIFY, hart 0's test code in
	 * mvp-runtime.c, which this test does not build) makes the NOTIFY
	 * to a run 2 name run 1: refused, the hart failed with class run,
	 * its word unchanged. */
	open_hart();
	bound(LOW_BITS, 0U);
	hart.run = 2U;
	notify(0U, 1U, 0x1U, 1U, BE_MVP_NOTIFY_TAG_SENDER);
	CHECK(tick_once(&posted) == 0 && hart.bits == 0U);
	failed(CLASS_RUN);
	{
		/* sender, bits, tag; then the binding's bits and restart
		 * bit at the hart. */
		static const be_u64 bad[][5] = {
			{ 1U, 0x1U, BE_MVP_NOTIFY_TAG_SENDER, LOW_BITS, 0U },
			{ BE_MVP_DOMAINS, 0x1U, BE_MVP_NOTIFY_TAG_SENDER,
			  LOW_BITS, 0U },
			{ 0U, 0U, BE_MVP_NOTIFY_TAG_SENDER, LOW_BITS, 0U },
			{ 0U, BE_U64_C(0x100000000), BE_MVP_NOTIFY_TAG_SENDER,
			  LOW_BITS, 0U },
			{ 0U, NOTICE_BIT, BE_MVP_NOTIFY_TAG_SENDER, ALL_ONES,
			  NOTICE_BIT },
			{ 0U, NOTICE_BIT | 1U, BE_MVP_NOTIFY_TAG_NOTICE,
			  LOW_BITS, NOTICE_BIT },
			{ 0U, 0x1U, BE_MVP_NOTIFY_TAG_NOTICE, LOW_BITS,
			  NOTICE_BIT },
			{ 0U, NOTICE_BIT, BE_MVP_NOTIFY_TAG_NOTICE, LOW_BITS,
			  0U },
			{ 0U, 0x1U, 2U, LOW_BITS, NOTICE_BIT },
			{ 0U, NOTICE_BIT, 2U, LOW_BITS, NOTICE_BIT },
		};

		for (index = 0U; index < BE_ARRAY_SIZE(bad); ++index) {
			open_hart();
			bound(bad[index][3], bad[index][4]);
			notify(bad[index][0], 1U, bad[index][1], 1U,
			       bad[index][2]);
			CHECK(tick_once(&posted) == 0);
			failed(CLASS_TICK);
			CHECK(hart.bits == 0U);
		}
	}
}

/* Step 2's reset (4.2 and 4.7), the must: the earlier run's word becomes
 * its dropped bits and the word zero, its management words, counts, and
 * line zero, the doorbell disarmed and no raise owed; the bindings, which
 * are sealed, stay. A NOTIFY to the new run then owes no raise until its
 * first take. */
static void test_restart_reset(void)
{
	struct be_mvp_counts earlier;
	struct be_mvp_counts expected;
	struct be_mvp_counts zero;
	be_u64 posted;

	SCENARIO();
	open_hart();
	bound(LOW_BITS, NOTICE_BIT);
	hart.bits = 0x81U;
	hart.armed = 1U;
	hart.raise = 1U;
	hart.by = 1U;
	hart.awaiting = 3U;
	hart.awaiting_fid = COLD;
	hart.answer = 7U;
	hart.console.length = 5U;
	fill_counts(&hart.counts, 0x10U);
	fill_counts(&expected, 0x10U);
	memset(&zero, 0, sizeof(zero));
	be_mvp_restart_reset(&hart, &earlier);
	CHECK(memcmp(&earlier, &expected, sizeof(earlier)) == 0 &&
	      memcmp(&hart.counts, &zero, sizeof(zero)) == 0);
	CHECK(hart.dropped == 0x81U && hart.bits == 0U && hart.armed == 0U &&
	      hart.raise == 0U && hart.by == 0U && hart.awaiting == 0U &&
	      hart.awaiting_fid == 0U && hart.answer == 0U &&
	      hart.console.length == 0U);
	CHECK(hart.bound_bits[0] == LOW_BITS &&
	      hart.bound_restart[0] == NOTICE_BIT && hart.run == 1U);
	/* An empty word drops nothing. */
	be_mvp_restart_reset(&hart, &earlier);
	CHECK(hart.dropped == 0U && hart.bits == 0U &&
	      memcmp(&earlier, &zero, sizeof(zero)) == 0);
	/* The new run: a NOTIFY joins its word and owes no raise until
	 * its first take arms it again. */
	open_hart();
	bound(LOW_BITS, 0U);
	hart.armed = 1U;
	be_mvp_restart_reset(&hart, &earlier);
	notify(0U, 1U, 0x9U, 1U, BE_MVP_NOTIFY_TAG_SENDER);
	CHECK(tick_once(&posted) == 1 && hart.bits == 0x9U &&
	      hart.raise == 0U);
	notified(0U, 1U, 0x9U, BE_MVP_NOTIFY_TAG_SENDER);
	CHECK(call(BE_MVP_SBI_EID_MGMT, TAKE, 0U, 0U) == BE_MVP_ACTION_RETURN &&
	      outcome.value == 0x9U && hart.armed == 1U);
	notify(0U, 1U, 0x2U, 1U, BE_MVP_NOTIFY_TAG_SENDER);
	CHECK(tick_once(&posted) == 1 && hart.raise == 1U);
	/* Row 18's control (5.3; RAISE_AT_POINT, the VS-domain hart's test
	 * code in mvp-hartmain.c, which this test does not build) leaves
	 * bit 0 in the new run's word after the reset, disarmed: the run's
	 * first take returns it and arms, and owes no raise. */
	open_hart();
	bound(LOW_BITS, 0U);
	hart.armed = 1U;
	be_mvp_restart_reset(&hart, &earlier);
	hart.bits |= 1U;
	CHECK(call(BE_MVP_SBI_EID_MGMT, TAKE, 0U, 0U) == BE_MVP_ACTION_RETURN &&
	      outcome.value == 0x1U && hart.bits == 0U && hart.armed == 1U &&
	      hart.raise == 0U);
}

/* @domain's notify of @bits to @target, applied; the step. */
static enum be_mvp_step ask_notify(be_u32 domain, be_u64 target, be_u64 bits)
{
	make_request(domain, NOTIFY, target);
	set_body(BE_MVP_MGMT_REQUEST_BITS, bits);
	if (apply(domain) != STEP_INVALID)
		++requests[domain];
	return result.step;
}

/* @domain's notify answered at once: @code, shown as @shown. */
static void notify_decided(be_u32 domain, be_u64 target, be_u64 bits,
			   long code, enum be_mvp_target_state shown)
{
	CHECK(ask_notify(domain, target, bits) == BE_MVP_STEP_MGMT);
	CHECK(result.answer == 1U && result.requester == domain &&
	      result.seq == requests[domain] && result.fid == NOTIFY &&
	      result.target == target && result.result == code &&
	      result.shown == shown && result.bits == bits &&
	      result.failure == CLASS_NONE && result.run == runs[domain]);
	CHECK(mgmt.domain[domain].awaiting == 0U && ctl.failed == 0U);
}

/* @domain's NOTIFIED of @sender's @bits at @sender_run, with @tag. */
static void make_notified(be_u32 domain, be_u64 sender, be_u64 sender_run,
			  be_u64 bits, be_u64 tag)
{
	make(BE_MVP_RECORD_NOTIFIED, domain, tick(domain),
	     BE_MVP_NOTIFIED_WORDS);
	set_body(BE_MVP_NOTIFIED_RUN, runs[domain]);
	set_body(BE_MVP_NOTIFIED_SENDER, sender);
	set_body(BE_MVP_NOTIFIED_SENDER_RUN, sender_run);
	set_body(BE_MVP_NOTIFIED_BITS, bits);
	set_body(BE_MVP_NOTIFIED_TAG, tag);
}

/* VS domain 1's own reboot decided, RESTART given, and its RESTARTED
 * applied; its new run's counts begun. */
static void restarted_once(void)
{
	restart_decided(COLD);
	restart_sent(0U, 0U);
	restarted_next();
	expect(1U, BE_MVP_STEP_RESTARTED);
	entered[1] = record.time;
	lines[1] = 0U;
	denials[1] = 0U;
	requests[1] = 0U;
}

/* VS domain 0's notify of 0x5 delivered to VS domain 1. */
static void notify_pending(void)
{
	both();
	CHECK(ask_notify(0U, 1U, 0x5U) == BE_MVP_STEP_DELIVER);
}

/* The sealed bindings (4.7): each between two VS domains, one for each
 * ordered pair, at most the grants' count, a restart bit of at most one
 * bit and apart from the bits; else the loop fails, as exception. */
static void test_control_notify(void)
{
	static const struct be_mvp_notify_binding bad[][1] = {
		{ { 0U, 0U, 1U, 0U } },
		{ { 2U, 1U, 1U, 0U } },
		{ { 0U, 2U, 1U, 0U } },
		{ { 0U, 1U, 3U, 2U } },
		{ { 0U, 1U, 1U, 6U } },
	};
	static const struct be_mvp_notify_binding twice[2] = {
		{ 0U, 1U, 1U, 0U }, { 0U, 1U, 2U, 0U },
	};
	static const struct be_mvp_notify_binding each_way[2] = {
		{ 0U, 1U, 1U, 0U }, { 1U, 0U, 1U, NOTICE_BIT },
	};
	be_u64 index;

	for (index = 0U; index < BE_ARRAY_SIZE(bad); ++index) {
		SCENARIO();
		be_mvp_control_init(&ctl, START, BE_MVP_RUN_BUDGET,
				    BE_MVP_READY_TICKS);
		CHECK(be_mvp_control_mgmt(&ctl, &mgmt, grants,
					  BE_MVP_SCENARIO_GRANTS, 1) == 1);
		CHECK(be_mvp_control_notify(&ctl, bad[index], 1U) == 0);
		CHECK(ctl.failed == 1U &&
		      ctl.failure == BE_MVP_CLASS_EXCEPTION);
	}
	SCENARIO();
	be_mvp_control_init(&ctl, START, BE_MVP_RUN_BUDGET, BE_MVP_READY_TICKS);
	CHECK(be_mvp_control_mgmt(&ctl, &mgmt, grants, BE_MVP_SCENARIO_GRANTS,
				  1) == 1);
	CHECK(be_mvp_control_notify(&ctl, twice, 2U) == 0 && ctl.failed == 1U);
	be_mvp_control_init(&ctl, START, BE_MVP_RUN_BUDGET, BE_MVP_READY_TICKS);
	CHECK(be_mvp_control_mgmt(&ctl, &mgmt, grants, BE_MVP_SCENARIO_GRANTS,
				  1) == 1);
	CHECK(be_mvp_control_notify(&ctl, each_way,
				    BE_MVP_MGMT_GRANTS_MAX + 1U) == 0 &&
	      ctl.failed == 1U);
	be_mvp_control_init(&ctl, START, BE_MVP_RUN_BUDGET, BE_MVP_READY_TICKS);
	CHECK(be_mvp_control_mgmt(&ctl, &mgmt, grants, BE_MVP_SCENARIO_GRANTS,
				  1) == 1);
	CHECK(be_mvp_control_notify(&ctl,
				    (const struct be_mvp_notify_binding *)0,
				    1U) == 0 && ctl.failed == 1U);
	/* No management state, or a failed loop. */
	be_mvp_control_init(&ctl, START, BE_MVP_RUN_BUDGET, BE_MVP_READY_TICKS);
	CHECK(be_mvp_control_notify(&ctl, each_way, 2U) == 0 &&
	      ctl.failed == 1U);
	CHECK(be_mvp_control_notify(&ctl, each_way, 2U) == 0);
	/* None, and one each way with a restart bit. */
	be_mvp_control_init(&ctl, START, BE_MVP_RUN_BUDGET, BE_MVP_READY_TICKS);
	CHECK(be_mvp_control_mgmt(&ctl, &mgmt, grants, BE_MVP_SCENARIO_GRANTS,
				  1) == 1);
	CHECK(be_mvp_control_notify(&ctl,
				    (const struct be_mvp_notify_binding *)0,
				    0U) == 1 && mgmt.binding_count == 0U);
	CHECK(be_mvp_control_notify(&ctl, each_way, 2U) == 1 &&
	      mgmt.bindings == each_way && mgmt.binding_count == 2U &&
	      ctl.failed == 0U);
}

/* The decision on FID 4 (4.4 and 4.7): check 2 (a VS domain, and bits),
 * check 3 by a binding alone, never a grant, from the requester to
 * another VS domain that names each bit, then check 4: a running or a
 * paused receiver. */
static void test_notify_decide(void)
{
	static const struct be_mvp_notify_binding narrow[1] = {
		{ 0U, 1U, 0x6U, 0U },
	};
	static const struct be_mvp_notify_binding self[1] = {
		{ 1U, 1U, LOW_BITS, 0U },
	};
	be_u32 state;

	SCENARIO();
	for (state = 0U; state < (be_u32)BE_MVP_TARGET_COUNT; ++state) {
		enum be_mvp_target_state shown =
			(enum be_mvp_target_state)state;
		int open = state == (be_u32)BE_MVP_TARGET_RUNNING ||
			   state == (be_u32)BE_MVP_TARGET_PAUSED;

		CHECK(notify_decide(bindings, 2U, 0U, 1U, shown, 0x1U) ==
		      (open ? DELIVER : INVALID_STATE));
		CHECK(notify_decide(bindings, 2U, 1U, 0U, shown, LOW_BITS) ==
		      (open ? DELIVER : INVALID_STATE));
		/* Checks 2 and 3 before the state. */
		CHECK(notify_decide(bindings, 2U, 0U, 1U, shown, 0U) ==
		      BE_MVP_SBI_ERR_INVALID_PARAM);
		CHECK(notify_decide(bindings, 2U, 0U, 1U, shown,
				    BE_U64_C(0x100000000)) == DENIED);
	}
	/* Each bit named: a bit outside, the restart bit, a mask. */
	SCENARIO();
	CHECK(notify_decide(narrow, 1U, 0U, 1U, BE_MVP_TARGET_RUNNING, 0x6U) ==
	      DELIVER);
	CHECK(notify_decide(narrow, 1U, 0U, 1U, BE_MVP_TARGET_RUNNING, 0x2U) ==
	      DELIVER);
	CHECK(notify_decide(narrow, 1U, 0U, 1U, BE_MVP_TARGET_RUNNING, 0x7U) ==
	      DENIED);
	CHECK(notify_decide(narrow, 1U, 0U, 1U, BE_MVP_TARGET_RUNNING, 0x1U) ==
	      DENIED);
	CHECK(notify_decide(bindings, 2U, 1U, 0U, BE_MVP_TARGET_RUNNING,
			    NOTICE_BIT) == DENIED);
	CHECK(notify_decide(bindings, 2U, 1U, 0U, BE_MVP_TARGET_RUNNING,
			    NOTICE_BIT | 1U) == DENIED);
	/* A binding's own direction alone; the caller itself, even
	 * bound; none, or more than the grants' count. */
	CHECK(notify_decide(narrow, 1U, 1U, 0U, BE_MVP_TARGET_RUNNING, 0x2U) ==
	      DENIED);
	CHECK(notify_decide(self, 1U, 1U, 1U, BE_MVP_TARGET_RUNNING, 0x2U) ==
	      DENIED);
	CHECK(notify_decide(bindings, 2U, 0U, 0U, BE_MVP_TARGET_RUNNING,
			    0x2U) == DENIED);
	CHECK(notify_decide((const struct be_mvp_notify_binding *)0, 0U, 0U,
			    1U, BE_MVP_TARGET_RUNNING, 0x2U) == DENIED);
	CHECK(notify_decide(bindings, BE_MVP_MGMT_GRANTS_MAX + 1U, 0U, 1U,
			    BE_MVP_TARGET_RUNNING, 0x2U) == DENIED);
	/* No VS domain: check 2, before the bits. */
	CHECK(notify_decide(bindings, 2U, 0U, 2U, BE_MVP_TARGET_RUNNING,
			    0x2U) == BE_MVP_SBI_ERR_INVALID_PARAM);
	CHECK(notify_decide(bindings, 2U, 0U, ALL_ONES, BE_MVP_TARGET_RUNNING,
			    0U) == BE_MVP_SBI_ERR_INVALID_PARAM);
	/* No grant authorizes it, and its bindings authorize nothing
	 * else. */
	{
		static const struct be_mvp_mgmt_grant everything[2] = {
			{ 0U, 1U, ALL_ONES }, { 1U, 0U, ALL_ONES },
		};

		CHECK(be_mvp_mgmt_decide(everything, 2U, 0U, NOTIFY, 1U,
					 BE_MVP_TARGET_RUNNING, 0x3U,
					 (const struct
					  be_mvp_notify_binding *)0,
					 0U, 0x1U) == DENIED);
		CHECK(be_mvp_mgmt_decide((const struct be_mvp_mgmt_grant *)0,
					 0U, 0U, PAUSE, 1U,
					 BE_MVP_TARGET_RUNNING, 0x3U, bindings,
					 2U, 0x1U) == DENIED);
	}
}

/* Hart 0's notify (4.4 and 4.7): delivered to a running or a paused
 * receiver, pending on it with its bits, which it involves; answered at
 * its NOTIFIED with the receiver's state; answered at once otherwise. */
static void test_notify_control(void)
{
	static const struct be_mvp_mgmt_grant everything[2] = {
		{ 0U, 1U, ALL_ONES }, { 1U, 0U, ALL_ONES },
	};
	be_u64 asked;

	SCENARIO();
	both();
	CHECK(ask_notify(0U, 1U, 0x5U) == BE_MVP_STEP_DELIVER);
	asked = times[0];
	CHECK(result.answer == 0U && result.requester == 0U &&
	      result.seq == requests[0] && result.fid == NOTIFY &&
	      result.target == 1U && result.run == 1U &&
	      result.target_run == 1U && result.bits == 0x5U);
	CHECK(mgmt.domain[1].pending == 1U && mgmt.domain[1].by == 0U &&
	      mgmt.domain[1].fid == NOTIFY && mgmt.domain[1].bits == 0x5U &&
	      mgmt.domain[1].run == 1U && mgmt.domain[1].target_run == 1U &&
	      mgmt.domain[0].awaiting == 1U);
	/* It involves its receiver: VS domain 1's own reboot waits. */
#if defined(BE_MVP_RESTART_TEST_SKIP_INVOLVED)
	/*
	 * Row 10's switch: the reboot decided once as if VS domain 1 were not
	 * involved, the guard answers the notify invalid state, its receiver
	 * restarting, with its bits (row 15's path 5, by a notify).
	 */
	CHECK(ask(1U, COLD, 1U) == BE_MVP_STEP_RESTART);
	CHECK(ctl.skipped == 1U && result.answer == 1U &&
	      result.requester == 0U && result.fid == NOTIFY &&
	      result.result == INVALID_STATE &&
	      result.shown == BE_MVP_TARGET_RESTARTING &&
	      result.bits == 0x5U && result.target_run == 1U &&
	      ctl.domain[1].run == 2U && mgmt.domain[0].awaiting == 0U &&
	      mgmt.domain[1].fid == COLD && mgmt.domain[1].bits == 0U);
	both();
	CHECK(ask_notify(0U, 1U, 0x5U) == BE_MVP_STEP_DELIVER);
	asked = times[0];
	ctl.skipped = 1U;
#endif
	decided(1U, COLD, 1U, INVALID_STATE, BE_MVP_TARGET_PENDING);
	CHECK(ctl.domain[1].restarting == 0U && ctl.domain[1].run == 1U);
	make_notified(1U, 0U, 1U, 0x5U, BE_MVP_NOTIFY_TAG_SENDER);
	expect(1U, BE_MVP_STEP_NOTIFIED);
	CHECK(result.answer == 1U && result.requester == 0U &&
	      result.seq == requests[0] && result.fid == NOTIFY &&
	      result.target == 1U && result.result == BE_MVP_SBI_SUCCESS &&
	      result.shown == BE_MVP_TARGET_RUNNING && result.run == 1U &&
	      result.target_run == 1U && result.bits == 0x5U &&
	      result.requested == asked);
	CHECK(mgmt.domain[1].pending == 0U && mgmt.domain[1].bits == 0U &&
	      mgmt.domain[0].awaiting == 0U);
	/* The other way, its 32 bits. */
	CHECK(ask_notify(1U, 0U, LOW_BITS) == BE_MVP_STEP_DELIVER);
	make_notified(0U, 1U, 1U, LOW_BITS, BE_MVP_NOTIFY_TAG_SENDER);
	expect(0U, BE_MVP_STEP_NOTIFIED);
	CHECK(result.requester == 1U && result.target == 0U &&
	      result.bits == LOW_BITS && mgmt.domain[1].awaiting == 0U);
	/* A paused receiver: answered, shown paused, still paused. */
	both();
	stopped_by_0(BE_MVP_RECORD_PAUSED);
	CHECK(ask_notify(0U, 1U, 0x80U) == BE_MVP_STEP_DELIVER);
	make_notified(1U, 0U, 1U, 0x80U, BE_MVP_NOTIFY_TAG_SENDER);
	expect(1U, BE_MVP_STEP_NOTIFIED);
	CHECK(result.result == BE_MVP_SBI_SUCCESS &&
	      result.shown == BE_MVP_TARGET_PAUSED &&
	      ctl.domain[1].phase == BE_MVP_DOMAIN_PAUSED);
	/* A receiver that shuts down answers it invalid state. */
	notify_pending();
	make_shutdown(1U, tick(1U));
	expect(1U, BE_MVP_STEP_SHUTDOWN);
	CHECK(result.answer == 1U && result.requester == 0U &&
	      result.fid == NOTIFY && result.result == INVALID_STATE &&
	      result.shown == BE_MVP_TARGET_SHUTDOWN && result.bits == 0x5U &&
	      result.notice == 0U && mgmt.domain[0].awaiting == 0U &&
	      mgmt.domain[1].bits == 0U);

	/* Answered at once: check 2, the binding, then the state. */
	SCENARIO();
	both();
	notify_decided(0U, 1U, 0U, BE_MVP_SBI_ERR_INVALID_PARAM,
		       BE_MVP_TARGET_COUNT);
	CHECK(result.target_run == 0U);
	notify_decided(0U, 2U, 0x1U, BE_MVP_SBI_ERR_INVALID_PARAM,
		       BE_MVP_TARGET_COUNT);
	CHECK(result.target_run == 0U);
	notify_decided(0U, 1U, BE_U64_C(0x100000000), DENIED,
		       BE_MVP_TARGET_COUNT);
	CHECK(result.target_run == 1U);
	notify_decided(1U, 0U, NOTICE_BIT, DENIED, BE_MVP_TARGET_COUNT);
	notify_decided(0U, 0U, 0x1U, DENIED, BE_MVP_TARGET_COUNT);
	notify_decided(1U, 1U, 0x1U, DENIED, BE_MVP_TARGET_COUNT);
	mgmt.binding_count = 0U;
	notify_decided(0U, 1U, 0x1U, DENIED, BE_MVP_TARGET_COUNT);
	both();
	stopped_by_0(BE_MVP_RECORD_TERMINATED);
	notify_decided(0U, 1U, 0x1U, INVALID_STATE, BE_MVP_TARGET_TERMINATED);
	both();
	make_shutdown(1U, tick(1U));
	expect(1U, BE_MVP_STEP_SHUTDOWN);
	notify_decided(0U, 1U, 0x1U, INVALID_STATE, BE_MVP_TARGET_SHUTDOWN);
	/* Involved: its receiver awaits its own notify's answer. */
	both();
	CHECK(ask_notify(1U, 0U, 0x1U) == BE_MVP_STEP_DELIVER);
	notify_decided(0U, 1U, 0x1U, INVALID_STATE, BE_MVP_TARGET_PENDING);
	/* Restarting, once the marks are given; stale before, check 2
	 * first; stale and unbound, invalid state, then denied. */
	both();
	restart_decided(COLD);
	notify_decided(0U, 1U, 0x1U, INVALID_STATE, BE_MVP_TARGET_STALE);
	CHECK(result.target_run == 2U);
	notify_decided(0U, 1U, 0U, BE_MVP_SBI_ERR_INVALID_PARAM,
		       BE_MVP_TARGET_COUNT);
	CHECK(result.target_run == 0U);
	{
		be_u64 heads[BE_MVP_DOMAINS] = { 0x200U, 0U };

		CHECK(be_mvp_control_marks(&ctl, 1U, heads) == 1);
	}
	ctl.place = 0x200U;
	notify_decided(0U, 1U, 0x1U, INVALID_STATE,
		       BE_MVP_TARGET_RESTARTING);
	mgmt.binding_count = 0U;
	ctl.place = 0x1f8U;
	notify_decided(0U, 1U, 0x1U, INVALID_STATE, BE_MVP_TARGET_STALE);
	ctl.place = 0x200U;
	notify_decided(0U, 1U, 0x1U, DENIED, BE_MVP_TARGET_COUNT);

	/*
	 * NOTIFIED's checks: a notify pending, of its requester, the
	 * requester's run, and its bits; untagged; the receiver's run; five
	 * words.
	 */
	SCENARIO();
	both();
	make_notified(1U, 0U, 1U, 0x5U, BE_MVP_NOTIFY_TAG_SENDER);
	refused(1U, CLASS_RING);
	both();
	CHECK(ask(0U, PAUSE, 1U) == BE_MVP_STEP_DELIVER);
	make_notified(1U, 0U, 1U, 0U, BE_MVP_NOTIFY_TAG_SENDER);
	refused(1U, CLASS_RING);
	notify_pending();
	make_notified(1U, 1U, 1U, 0x5U, BE_MVP_NOTIFY_TAG_SENDER);
	refused(1U, CLASS_RING);
	notify_pending();
	make_notified(1U, 0U, 2U, 0x5U, BE_MVP_NOTIFY_TAG_SENDER);
	refused(1U, CLASS_RING);
	notify_pending();
	make_notified(1U, 0U, 1U, 0x4U, BE_MVP_NOTIFY_TAG_SENDER);
	refused(1U, CLASS_RING);
	notify_pending();
	make_notified(1U, 0U, 1U, 0x5U, BE_MVP_NOTIFY_TAG_NOTICE);
	refused(1U, CLASS_RING);
	notify_pending();
	make_notified(1U, 0U, 1U, 0x5U, 2U);
	refused(1U, CLASS_RING);
	notify_pending();
	runs[1] = 2U;
	make_notified(1U, 0U, 1U, 0x5U, BE_MVP_NOTIFY_TAG_SENDER);
	refused(1U, CLASS_RUN);
	CHECK(result.run == 2U);
	notify_pending();
	make_notified(1U, 0U, 1U, 0x5U, BE_MVP_NOTIFY_TAG_SENDER);
	record.length -= WORD;
	refused(1U, CLASS_RING);
	notify_pending();
	make_notified(1U, 0U, 1U, 0x5U, BE_MVP_NOTIFY_TAG_SENDER);
	record.length += WORD;
	refused(1U, CLASS_RING);

	/*
	 * The notice (4.7): VS domain 1's restart, to VS domain 0, which it
	 * involves until VS domain 0's NOTIFIED of the tag; to a paused
	 * receiver too; to none that is stopped or still involved.
	 */
	SCENARIO();
	both();
	restarted_once();
	CHECK(result.notices == 0x1U && mgmt.domain[0].notice == 1U &&
	      mgmt.domain[0].notice_from == 1U &&
	      mgmt.domain[0].notice_run == 2U &&
	      mgmt.domain[0].notice_bits == NOTICE_BIT);
	notify_decided(1U, 0U, 0x1U, INVALID_STATE, BE_MVP_TARGET_PENDING);
	restarted_once();
	CHECK(result.notices == 0U && mgmt.domain[0].notice == 1U &&
	      mgmt.domain[0].notice_run == 2U);
	make_notified(0U, 1U, 2U, NOTICE_BIT, BE_MVP_NOTIFY_TAG_NOTICE);
	expect(0U, BE_MVP_STEP_NOTICE);
	CHECK(result.notice == 1U && result.notice_to == 0U &&
	      result.notice_run == 1U && result.notice_from == 1U &&
	      result.notice_from_run == 2U &&
	      result.notice_bits == NOTICE_BIT && result.answer == 0U &&
	      mgmt.domain[0].notice == 0U);
	CHECK(ask_notify(1U, 0U, 0x1U) == BE_MVP_STEP_DELIVER);
	/* The notice's checks: of its sender, its run, and its bit. */
	both();
	restarted_once();
	make_notified(0U, 1U, 1U, NOTICE_BIT, BE_MVP_NOTIFY_TAG_NOTICE);
	refused(0U, CLASS_RING);
	both();
	restarted_once();
	make_notified(0U, 1U, 2U, LOW_BITS, BE_MVP_NOTIFY_TAG_NOTICE);
	refused(0U, CLASS_RING);
	both();
	restarted_once();
	make_notified(0U, 0U, 2U, NOTICE_BIT, BE_MVP_NOTIFY_TAG_NOTICE);
	refused(0U, CLASS_RING);
	both();
	restarted_once();
	make_notified(0U, 1U, 2U, NOTICE_BIT, BE_MVP_NOTIFY_TAG_SENDER);
	refused(0U, CLASS_RING);
	/* Dropped at its receiver's SHUTDOWN, not delivered. */
	both();
	restarted_once();
	make_shutdown(0U, tick(0U));
	expect(0U, BE_MVP_STEP_SHUTDOWN);
	CHECK(result.notice == 1U && result.notice_to == 0U &&
	      result.notice_from == 1U && result.notice_from_run == 2U &&
	      result.notice_bits == NOTICE_BIT && result.answer == 0U &&
	      mgmt.domain[0].notice == 0U);
	/* A paused receiver is told; a stopped one is not. */
	SCENARIO();
	fresh_with(everything, 2U, 0x2U);
	drive(0U);
	drive(1U);
	CHECK(ask(1U, PAUSE, 0U) == BE_MVP_STEP_DELIVER);
	make_transition(BE_MVP_RECORD_PAUSED, 0U, 1U, runs[0]);
	expect(0U, BE_MVP_STEP_PAUSED);
	restarted_once();
	CHECK(result.notices == 0x1U && mgmt.domain[0].notice == 1U);
	fresh_with(everything, 2U, 0x2U);
	drive(0U);
	drive(1U);
	CHECK(ask(1U, TERMINATE, 0U) == BE_MVP_STEP_DELIVER);
	make_transition(BE_MVP_RECORD_TERMINATED, 0U, 1U, runs[0]);
	expect(0U, BE_MVP_STEP_TERMINATED);
	restarted_once();
	CHECK(result.notices == 0U && mgmt.domain[0].notice == 0U);
	both();
	make_shutdown(0U, tick(0U));
	expect(0U, BE_MVP_STEP_SHUTDOWN);
	restarted_once();
	CHECK(result.notices == 0U && mgmt.domain[0].notice == 0U);
	/* No binding with a restart bit: no notice. */
	both();
	mgmt.binding_count = 1U;
	restarted_once();
	CHECK(result.notices == 0U && mgmt.domain[0].notice == 0U);
}

#if defined(BE_MVP_MGMT_HOLD)
/* Hart 0's answer @code to the hart's request 1 of its run @run. */
static void answer_hart(long code, be_u64 run)
{
	be_u64 words[BE_MVP_MGMT_RESULT_WORDS];

	words[BE_MVP_MGMT_RESULT_CODE] = (be_u64)code;
	words[BE_MVP_MGMT_RESULT_SEQ] = 1U;
	words[BE_MVP_MGMT_RESULT_RUN] = run;
	words[BE_MVP_MGMT_RESULT_TARGET_RUN] = run;
	to_hart(BE_MVP_RECORD_MGMT_RESULT, words, BE_MVP_MGMT_RESULT_WORDS);
}

/*
 * RELEASE.md's S-06 in restart's images (BE_MVP_MGMT_HOLD): a PAUSE or a
 * TERMINATE met in the wait for the answer to the hart's own reboot is
 * held, of the hart's own run, and reported with that run once the answer
 * is taken; a NOTIFY is served meanwhile; a RESTART is taken as in any
 * wait for its own reboot, and its step 2 drops the order held (hart 0
 * has answered that order's requester itself: 4.8); and an order that
 * follows a RESTART in one wait, or a second order while one is held, is
 * refused, as before.
 */
static void test_hold(void)
{
	struct be_mvp_counts earlier;
	be_u64 posted;
	be_u32 type;

	/* Its reboot refused, a pause or a termination held: the report
	 * after the answer, naming the run; another run's order refused. */
	for (type = BE_MVP_RECORD_PAUSE; type <= BE_MVP_RECORD_TERMINATE;
	     ++type) {
		SCENARIO();
		open_hart();
		hart.run = 3U;
		reboot(BE_MVP_SRST_TYPE_COLD_REBOOT, 0x500U);
		order((enum be_mvp_record_type)type, 0U, 3U);
		CHECK(wait_once(&posted) == 1 && posted == 0U &&
		      hart.phase == BE_MVP_PHASE_RUNNING &&
		      hart.awaiting == 1U && hart.answer == type);
		answer_hart(INVALID_STATE, 3U);
		CHECK(wait_once(&posted) == 1 && posted == 1U &&
		      hart.awaiting == 0U &&
		      hart.answer == (be_u64)INVALID_STATE);
		CHECK(hart.phase == (type == BE_MVP_RECORD_PAUSE ?
				     BE_MVP_PHASE_PAUSED :
				     BE_MVP_PHASE_TERMINATED));
		next(1U, BE_MVP_RECORD_MGMT_REQUEST,
		     BE_MVP_MGMT_REQUEST_WORDS * WORD);
		next(1U, type == BE_MVP_RECORD_PAUSE ? BE_MVP_RECORD_PAUSED :
		     BE_MVP_RECORD_TERMINATED, BE_MVP_PAUSED_WORDS * WORD);
		CHECK(word(BE_MVP_PAUSED_RUN) == 3U &&
		      word(BE_MVP_PAUSED_BY) == 0U &&
		      word(BE_MVP_PAUSED_EXITS) == hart.counts.exits);
		none_left(1U);
		open_hart();
		hart.run = 3U;
		reboot(BE_MVP_SRST_TYPE_COLD_REBOOT, 0x500U);
		order((enum be_mvp_record_type)type, 0U, 2U);
		CHECK(wait_once(&posted) == 0);
		failed(CLASS_RUN);
	}

	/* A NOTIFY while a pause is held: NOTIFIED, the order still held;
	 * then the answer, and PAUSED. */
	SCENARIO();
	open_hart();
	bound(LOW_BITS, 0U);
	reboot(BE_MVP_SRST_TYPE_COLD_REBOOT, 0x500U);
	next(1U, BE_MVP_RECORD_MGMT_REQUEST, BE_MVP_MGMT_REQUEST_WORDS * WORD);
	order(BE_MVP_RECORD_PAUSE, 0U, 1U);
	notify(0U, 1U, 0x2U, 1U, BE_MVP_NOTIFY_TAG_SENDER);
	CHECK(wait_once(&posted) == 1 && posted == 1U && hart.awaiting == 1U &&
	      hart.answer == BE_MVP_RECORD_PAUSE && hart.bits == 0x2U);
	notified(0U, 1U, 0x2U, BE_MVP_NOTIFY_TAG_SENDER);
	answer_hart(INVALID_STATE, 1U);
	CHECK(wait_once(&posted) == 1 && posted == 1U &&
	      hart.phase == BE_MVP_PHASE_PAUSED);
	next(1U, BE_MVP_RECORD_PAUSED, BE_MVP_PAUSED_WORDS * WORD);
	none_left(1U);

	/* A RESTART while a pause is held: taken, nothing posted; its step
	 * 2 drops the order. */
	SCENARIO();
	open_hart();
	reboot(BE_MVP_SRST_TYPE_COLD_REBOOT, 0x500U);
	order(BE_MVP_RECORD_PAUSE, 0U, 1U);
	order(BE_MVP_RECORD_RESTART, 1U, 2U);
	CHECK(wait_once(&posted) == 1 && posted == 0U &&
	      hart.phase == BE_MVP_PHASE_RESTARTING && hart.run == 2U &&
	      hart.answer == BE_MVP_RECORD_PAUSE);
	be_mvp_restart_reset(&hart, &earlier);
	CHECK(hart.answer == 0U && hart.awaiting == 0U);
	next(1U, BE_MVP_RECORD_MGMT_REQUEST, BE_MVP_MGMT_REQUEST_WORDS * WORD);
	none_left(1U);
	/* A PAUSE after a RESTART in one wait: refused, not held. */
	open_hart();
	reboot(BE_MVP_SRST_TYPE_COLD_REBOOT, 0x500U);
	order(BE_MVP_RECORD_RESTART, 1U, 2U);
	order(BE_MVP_RECORD_PAUSE, 0U, 2U);
	CHECK(wait_once(&posted) == 0);
	failed(CLASS_TICK);

	/* A second order of the hart's run in one wait, while one is held:
	 * tick, one held at most. */
	SCENARIO();
	open_hart();
	reboot(BE_MVP_SRST_TYPE_COLD_REBOOT, 0x500U);
	order(BE_MVP_RECORD_PAUSE, 0U, 1U);
	order(BE_MVP_RECORD_TERMINATE, 0U, 1U);
	CHECK(wait_once(&posted) == 0);
	failed(CLASS_TICK);
}
#endif

int main(void)
{
	test_constants();
	test_pair();
	test_digest_word();
	test_reset_mismatch();
	test_point();
	test_decide();
	test_srst();
	test_request_post();
	test_run_words();
	test_restart_order();
	test_result_run();
	test_order_run();
	test_post_restarted();
	test_room();
	test_admit();
	test_request();
	test_marks();
	test_restarted();
	test_while_restarting();
	test_complete();
	test_wrap();
	test_paused_run();
	test_end_to_end();
	test_vocabulary_calls();
	test_vocabulary_decide();
	test_resume_order();
	test_resume();
	test_vocabulary_refused();
	test_peer_restart();
	test_guard();
	test_resume_end_to_end();
	test_notify_calls();
	test_notify_serve();
	test_restart_reset();
	test_control_notify();
	test_notify_decide();
	test_notify_control();
#if defined(BE_MVP_MGMT_HOLD)
	test_hold();
#endif
	printf("BE_MVP_RESTART_CHECK: PASS\n");
	printf("BE_MVP_RESTART_CHECK: scenarios=%lu\n", scenarios);
	printf("BE_MVP_RESTART_CHECK: assertions=%lu\n", assertions);
	return 0;
}
