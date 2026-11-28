/* SPDX-License-Identifier: GPL-3.0-only */
/*
 * Copyright (C) 2026 James Morris <jmorris@namei.org>
 *
 * Purpose: io-service's unit in the monitor (planning/mvp-m15-design.md,
 *          4.4 to 4.9, and section 8, item 3): BAR0's leaves in the owner's
 *          G-stage root, their builder and walker (mvp-gstage.c); the
 *          owner's exits that the unit adds (mvp-unit-exit.c): the decode
 *          of a trapped access from the saved record alone, the
 *          configuration window's answer from the copies, and the identity
 *          that a store to the interrupt file's page raises; and the two
 *          parts of the handoff (mvp-unit.c): hart 0's, the model's ddtp
 *          read Off and the installation of the state of I32, and the
 *          owner's, from the clearing of its hart's guest interrupt file to
 *          bus mastering on. "The owner" is the unit's owner (Revision 5),
 *          the I/O service VS domain.
 * Trust:   restricted C declarations. The builder and walker write and read
 *          pool bytes only; the exits' functions read the saved record and
 *          the copies and write the frame and the unit's copy, with no CSR,
 *          fence, or I/O. Hart 0's part is boot code: it writes and reads
 *          the model's page, the function's, the S-level APLIC's, the
 *          tables' extent, and the two copies, before any VS-domain hart
 *          starts. The owner's part is boot code on the owner's hart,
 *          before its confinement: it writes and reads the same pages but
 *          the copies, its hart's guest interrupt file, and its own unit
 *          state.
 * Scope:   io-service's monitors (BE_MVP_IO_SERVICE) and the host tests;
 *          the handoff's two parts in the monitors alone.
 */

#ifndef BE_MVP_UNIT_H
#define BE_MVP_UNIT_H

#include <be/types.h>

#include "mvp.h"
#include "mvp-gstage.h"
#include "mvp-unit-layout.h"

/**
 * struct be_mvp_unit_extent - the unit's registers in its owner's root, as
 *                             the sealed records give them
 * @gpa: 4 KiB-aligned guest-physical base, below 2^41, in a gigabyte other
 *       than the window's
 * @hpa: 4 KiB-aligned host-physical base, below 2^56, over neither the
 *       window nor the pool
 * @bytes: a nonzero multiple of 4 KiB, inside one 2 MiB region
 */
struct be_mvp_unit_extent {
	be_u64 gpa;
	be_u64 hpa;
	be_u64 bytes;
};

/**
 * be_mvp_gstage_build_unit - add the unit's leaves to a built root
 * @desc: the root's window
 * @unit: the unit's registers
 * @pool: the pool that be_mvp_gstage_build_pages() built for @desc
 * @pool_size: exactly %BE_MVP_GSTAGE_POOL_BYTES
 *
 * Writes the root entry of @unit's gigabyte as a pointer to the pool's
 * first spare page, that page's entry for @unit's 2 MiB region as a
 * pointer to the second, and in it one leaf for each 4 KiB page of @unit,
 * V R W U A D (0xd7), never X, onto @unit's host pages in order. It
 * refuses a unit that breaks a rule of &struct be_mvp_unit_extent, or a
 * pool whose spare pages or whose root entry for @unit's gigabyte are not
 * zero; a refusal scrubs the whole pool.
 *
 * Return: %BE_MVP_GSTAGE_OK, or the refusal: %BE_MVP_GSTAGE_NULL,
 *         %BE_MVP_GSTAGE_POOL, %BE_MVP_GSTAGE_DESC, %BE_MVP_GSTAGE_PAGE (the
 *         unit's rules), %BE_MVP_GSTAGE_ROOT (the root entry of @unit's
 *         gigabyte not zero), or %BE_MVP_GSTAGE_SPARE (a spare page not
 *         zero).
 */
enum be_mvp_gstage_error
be_mvp_gstage_build_unit(const struct be_mvp_gstage_desc *desc,
			 const struct be_mvp_unit_extent *unit, be_u8 *pool,
			 be_u64 pool_size);

/**
 * be_mvp_gstage_walk_unit - parse every pool byte of a root that holds the
 *                           unit's leaves
 * @desc: the window the walk must find
 * @pages: the declared pages, in page order
 * @count: how many, 1 to %BE_MVP_PAGES_MAX
 * @unit: the unit's registers
 * @pool: pool bytes
 * @pool_size: exactly %BE_MVP_GSTAGE_POOL_BYTES
 * @map: zeroed first; filled only on success
 * @leaves: zeroed first; filled only on success, as
 *          be_mvp_gstage_walk_pages() fills them
 *
 * The root holds exactly two entries, each a pointer: one to the pool's
 * level-1 page, whose run and pages be_mvp_gstage_walk_pages()'s rules
 * walk; and one, at @unit's gigabyte, to the first spare page. That page
 * holds exactly one entry, a pointer to the second spare page at @unit's
 * 2 MiB region; and the second holds exactly @unit's leaves, V R W U A D,
 * at @unit's level-0 indices, onto @unit's host pages, and zero elsewhere.
 * A level-0 page that no pointer names is zero.
 *
 * Return: %BE_MVP_GSTAGE_OK or the first error found.
 */
enum be_mvp_gstage_error
be_mvp_gstage_walk_unit(const struct be_mvp_gstage_desc *desc,
			const struct be_mvp_gstage_page *pages, be_u64 count,
			const struct be_mvp_unit_extent *unit,
			const be_u8 *pool, be_u64 pool_size,
			struct be_mvp_gstage_map *map,
			struct be_mvp_gstage_leaves *leaves);

/* What a trapped access is: none of the unit's, a configuration access,
 * or a store to the interrupt file's page. */
#define BE_MVP_UNIT_ACCESS_NONE		BE_U64_C(0)
#define BE_MVP_UNIT_ACCESS_CONFIG	BE_U64_C(1)
#define BE_MVP_UNIT_ACCESS_FILE		BE_U64_C(2)

/* A configuration access's function: the unit's, 00:00.0, or none. */
#define BE_MVP_UNIT_TARGET_UNIT		BE_U64_C(0)
#define BE_MVP_UNIT_TARGET_HOST		BE_U64_C(1)
#define BE_MVP_UNIT_TARGET_ABSENT	BE_U64_C(2)

/* What be_mvp_unit_config() did. */
#define BE_MVP_UNIT_READ		BE_U64_C(1)
#define BE_MVP_UNIT_WRITTEN		BE_U64_C(2)
#define BE_MVP_UNIT_DROPPED		BE_U64_C(3)

/* The configuration words of one function's page. */
#define BE_MVP_UNIT_CONFIG_WORDS	1024U

/**
 * struct be_mvp_unit_window - where the owner's guest finds the unit
 * @config_gpa: its configuration window, 1 MiB-aligned
 * @config_bytes: the window's size, a multiple of 4 KiB
 * @unit_page: the unit's function's page in the window (its BDF)
 * @host_page: 00:00.0's page in the window
 * @file_gpa: its interrupt file's page, outside the window
 */
struct be_mvp_unit_window {
	be_u64 config_gpa;
	be_u64 config_bytes;
	be_u64 unit_page;
	be_u64 host_page;
	be_u64 file_gpa;
};

/**
 * struct be_mvp_unit_mask - one writable word of the unit's copy
 * @word: the word's index in the function's page, below 1,024
 * @mask: the bits that the guest's writes change in the copy
 *
 * A word that no mask names is read-only: the guest's writes to it are
 * dropped.
 */
struct be_mvp_unit_mask {
	be_u32 word;
	be_u32 mask;
};

/**
 * struct be_mvp_unit_access - one decoded access
 * @kind: %BE_MVP_UNIT_ACCESS_CONFIG or %BE_MVP_UNIT_ACCESS_FILE
 * @target: a configuration access's function
 * @store: 1 for a store, 0 for a load
 * @width: the access's bytes: 1, 2, or 4
 * @sign: 1 for a load that sign-extends
 * @reg: a load's rd, or a store's rs2: 0 to 31
 * @length: the instruction's bytes: 4, or 2 for a compressed one
 * @offset: the byte's offset in the function's page, or in the file's
 */
struct be_mvp_unit_access {
	be_u64 kind;
	be_u64 target;
	be_u64 store;
	be_u64 width;
	be_u64 sign;
	be_u64 reg;
	be_u64 length;
	be_u64 offset;
};

/**
 * be_mvp_unit_decode - the unit's part of one exit, from the saved record
 *                      alone
 * @record: the exit as the vector saved it
 * @window: the guest's configuration window and interrupt file
 * @access: zeroed first; filled for a configuration access or a file store
 *
 * A configuration access is a guest-page fault (scause 21 or 23) from VS
 * mode (hstatus SPV 1, SPVP 1, GVA 1) whose htval is below 2^39, whose
 * htinst is a transformed load (lb, lh, lw, lbu, lhu, lwu) or store (sb,
 * sh, sw) from a 32-bit or a compressed instruction, with its address
 * offset and immediate fields zero, naturally aligned, at a GPA,
 * (htval << 2) | (stval & 3), inside @window's configuration window. A
 * file store is such a store's sw, at the file's seteipnum_le (offset 0)
 * or seteipnum_be (offset 4). Anything else, every access from VU mode and
 * an htinst of zero among it, is none of the unit's: the accepted exit
 * path takes it unchanged.
 *
 * Return: %BE_MVP_UNIT_ACCESS_NONE, %BE_MVP_UNIT_ACCESS_CONFIG, or
 *         %BE_MVP_UNIT_ACCESS_FILE.
 */
be_u64 be_mvp_unit_decode(const struct be_mvp_exit *record,
			  const struct be_mvp_unit_window *window,
			  struct be_mvp_unit_access *access);

/**
 * be_mvp_unit_config - answer one configuration access
 * @access: a decoded configuration access
 * @frame: the saved frame: a load's rd is written (never x0), and sepc
 *         advances past the instruction
 * @copy: the unit's copy, %BE_MVP_UNIT_CONFIG_WORDS words
 * @host: 00:00.0's read-only copy, %BE_MVP_UNIT_CONFIG_WORDS words
 * @masks: the unit's writable words
 * @count: how many
 *
 * A load reads its bytes from the unit's copy, from 00:00.0's, or, for an
 * absent function, all ones, zero- or sign-extended as its width says. A
 * store to the unit's function merges its bytes into the copy under the
 * word's mask, so that a BAR's size reads back as the function's would; a
 * store to 00:00.0 or to an absent function is dropped. Nothing outside
 * @frame and @copy is written.
 *
 * Return: %BE_MVP_UNIT_READ, %BE_MVP_UNIT_WRITTEN, or %BE_MVP_UNIT_DROPPED;
 *         0 for an access that is not a configuration access.
 */
be_u64 be_mvp_unit_config(const struct be_mvp_unit_access *access,
			  struct be_r4_frame *frame, be_u32 *copy,
			  const be_u32 *host,
			  const struct be_mvp_unit_mask *masks, be_u64 count);

/**
 * be_mvp_unit_file_identity - the identity that a decoded file store raises
 * @access: a decoded file store
 * @frame: the saved frame, whose rs2 holds the stored value; sepc advances
 *         past the instruction when the identity is served
 *
 * The stored word's low 32 bits, byte-swapped for seteipnum_be.
 *
 * Return: the identity, 1 to 255; or 0, and nothing written, for any other
 *         value or access.
 */
be_u64 be_mvp_unit_file_identity(const struct be_mvp_unit_access *access,
				 struct be_r4_frame *frame);

/*
 * Hart 0's part of the handoff (planning/mvp-m15-design.md, 4.8): boot
 * code (mvp-unit.c), run before any VS-domain hart starts.
 */

/**
 * struct be_mvp_unit_check - one configuration dword read at the
 *                            installation and compared, no pointer followed
 * @offset: its offset in the function's page
 * @mask: the bits compared
 * @value: the derived value of those bits
 */
struct be_mvp_unit_check {
	be_u32 offset;
	be_u32 mask;
	be_u32 value;
};

/**
 * struct be_mvp_unit_hart0 - what hart 0 keeps of the unit, in its own
 *                            control data
 * @flag: 1 while hart 0 holds the unit's state: from the installation's
 *        first write to the owner's start, and again once the arming word
 *        reads FAILED; hart 0's terminal path then undoes the state
 * @queue: 1 once the model's command queue is on: the undoing then
 *         invalidates the directory and fences
 * @ddtp: ddtp as read before the launch measurement
 * @ddtp_time: when it was read
 * @abandoned: 1 once hart 0 has written ABANDON
 * @arming: the arming word that hart 0 read last
 * @ticks: the ticks of hart 0's wait for it
 */
struct be_mvp_unit_hart0 {
	be_u64 flag;
	be_u64 queue;
	be_u64 ddtp;
	be_u64 ddtp_time;
	be_u64 abandoned;
	be_u64 arming;
	be_u64 ticks;
};

/**
 * struct be_mvp_unit_failure - the step of hart 0's part that failed
 * @step: its id
 * @value: the read-back that failed
 * @wanted: the derived value that it was compared with
 */
struct be_mvp_unit_failure {
	be_u64 step;
	be_u64 value;
	be_u64 wanted;
};

/**
 * be_mvp_unit_quiesced - the model's ddtp read Off, before the launch
 *                        measurement
 * @hart0: hart 0's unit state: the value read and its time are kept for the
 *         record
 * @failure: filled when the step fails
 *
 * Off is its mode field 0 and its busy bit 0. Any other value is a
 * failure: something ran before. ddtp is then written 0 (Off); the command
 * queue is not yet set up, so no invalidation follows.
 *
 * Return: 0, or 1 when the step failed.
 */
int be_mvp_unit_quiesced(struct be_mvp_unit_hart0 *hart0,
			 struct be_mvp_unit_failure *failure);

/**
 * be_mvp_unit_install - hart 0's installation of the state of I32
 * @hart0: hart 0's unit state: its flag is set at the first write, and its
 *         queue word once the command queue is on
 * @failure: filled when a step fails
 *
 * After the launch measurement and before the barrier: the tables' extent
 * zeroed, the record's header and each step of hart 0's part in it, each
 * with its time, result, and read-back; the function checked, sized, reset,
 * placed, and copied; 00:00.0 copied; MSI-X on with every vector masked and
 * the function decoding, INTx disabled, bus mastering off; the model's
 * capabilities, tables (the function's context invalid), queues, and ddtp;
 * the directory and the second stage invalidated and a fence waited on;
 * the APLIC's sources set; then the step count. Every value written and
 * compared is mvp-unit-state.h's.
 *
 * Return: 0, or 1 when a step failed; the terminal path then undoes.
 */
int be_mvp_unit_install(struct be_mvp_unit_hart0 *hart0,
			struct be_mvp_unit_failure *failure);

/*
 * The owner's part of the handoff (planning/mvp-m15-design.md, 4.8): boot
 * code (mvp-unit.c) on the owner's hart, from io-service's entry, before
 * the hart's confinement.
 */

/**
 * struct be_mvp_unit_owner - the owner's unit state, in its block's state
 *                            page at %BE_MVP_UNIT_STATE_OFFSET, after the
 *                            hart's own page, which only the owner's hart
 *                            writes and no reach includes
 * @master: COMMAND's low half as read back once the handoff had turned bus
 *          mastering on
 * @master_failed: 1 when that read-back was not
 *                 %BE_MVP_I32_COMMAND_MASTER: the handoff then turned bus
 *                 mastering off again, and the hart's main fails before
 *                 its READY
 * @configs: the configuration accesses that the owner's hart answered,
 *           indexed by be_mvp_unit_config()'s answer less one: reads,
 *           writes into the copy, and dropped writes
 * @files: the stores to the interrupt file's page that it served
 * @stop: the unit's stop (4.9): %BE_MVP_UNIT_STOP_NONE until it starts,
 *        then %BE_MVP_UNIT_STOP_STARTED, %BE_MVP_UNIT_STOP_DONE, or
 *        %BE_MVP_UNIT_STOP_FAILED; it runs once
 * @stop_ticks: the stop's wait for CSTS.RDY 0, in ticks of time
 * @csts: CSTS as the stop last read it
 */
struct be_mvp_unit_owner {
	be_u64 master;
	be_u64 master_failed;
	be_u64 configs[3];
	be_u64 files;
	be_u64 stop;
	be_u64 stop_ticks;
	be_u64 csts;
};

#define BE_MVP_UNIT_STOP_NONE		BE_U64_C(0)
#define BE_MVP_UNIT_STOP_STARTED	BE_U64_C(1)
#define BE_MVP_UNIT_STOP_DONE		BE_U64_C(2)
#define BE_MVP_UNIT_STOP_FAILED		BE_U64_C(3)

/*
 * The route's controls (4.6), which mvp-trap.S's route helper writes on
 * the owner's hart and its resume tail checks: hstatus.VGEIN, bits 17:12,
 * the hart's guest interrupt file; hideleg's VS timer and VS external
 * interrupts; and hstateen0's CSRIND, AIA, and IMSIC bits (60 to 58).
 */
#define BE_MVP_UNIT_VGEIN_MASK		BE_U64_C(0x3f000)
#define BE_MVP_UNIT_VGEIN_SHIFT		12U
#define BE_MVP_UNIT_HIDELEG		BE_U64_C(0x440)
#define BE_MVP_UNIT_HSTATEEN0		BE_U64_C(0x1c00000000000000)
#define BE_MVP_UNIT_ROUTE_WORDS		3U

/**
 * be_mvp_unit_handoff - the owner's part of the handoff
 *
 * Run once, by io-service's entry (be_mvp_unit_entry), on the owner's hart
 * as hart 0 started it, on its block's trusted stack, before its
 * confinement. Each step into the record's slots of the owner's, with its
 * time, its result, and its read-back, in 4.8's order: the record as hart
 * 0 left it; hstatus.VGEIN 1, read back; the hart's guest interrupt file
 * cleared, delivery off and every identity disabled and not pending, each
 * register read back; the function's wired source not pending; the
 * function's device context made valid; that source enabled; the
 * directory invalidated for the function and a fence waited on; each leaf
 * of the reach read back through the model's debug interface, and the MSI
 * page table's entry from memory; then the arming word ARMED, and the
 * decision word polled, with no bound, until it reads GO or ABANDON. On
 * GO: bus mastering on, read back; on a mismatch, off again and the
 * failure noted in the owner's unit state. On ABANDON, and on a failure
 * of a step before ARMED: the context made invalid again, the directory
 * invalidated for the function and a fence waited on, the undoing
 * recorded, and, after a failure, the arming word FAILED; bus mastering
 * was never on. A second entry (the entry is also the hart's stvec, as the
 * firmware leaves it), which finds the owner's first slot written, does
 * nothing. Every wait but the decision's is bounded. It makes no firmware
 * call and writes no CSR but hstatus.VGEIN, vsiselect, and vsireg.
 *
 * Return: 0 once bus mastering is on (or was turned off again on its
 *         read-back's failure), for the entry to join the confining stub;
 *         1 to park.
 */
int be_mvp_unit_handoff(void);

/* The owner's entry (mvp-hartentry.S), at which hart 0 starts the owner's
 * hart. */
extern be_u8 be_mvp_unit_entry[];

#endif
