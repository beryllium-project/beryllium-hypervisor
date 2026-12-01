/* SPDX-License-Identifier: GPL-3.0-only */
/*
 * Copyright (C) 2026 James Morris <jmorris@namei.org>
 *
 * Purpose: io-service's own layout (planning/mvp-m15-design.md, 4.4 to
 *          4.9, and section 8, item 3): the tables' extent, which holds the
 *          state of I32 that lives in RAM and the handoff's record; the
 *          record's words, its steps' ids, and its values; the unit's
 *          configuration copy, 00:00.0's read-only copy, and the owner's
 *          unit state; the guest-physical addresses of the I/O service VS
 *          domain's configuration window, BAR0, and interrupt file; the two
 *          pages of the owner's G-stage pool that hold BAR0's leaves; and
 *          the bounds of the boot code's waits. Placement only: each
 *          register's offset and format is the derivation's
 *          (mvp-unit-state.h, tools/gen-scenario.py), and mvp-layout.h
 *          stays as it is. "The owner" is the unit's owner (Revision 5),
 *          the I/O service VS domain, VS domain 1 on hart 2.
 * Trust:   constants only, each a literal inside BE_MVP_C() so that the
 *          generators can parse it; C static assertions tie the extents to
 *          mvp-layout.h's.
 * Scope:   io-service's monitors (BE_MVP_IO_SERVICE), its trees
 *          (tools/gen-dts.py), and its derivation (tools/gen-scenario.py).
 *          Usable from C and assembly.
 */

#ifndef BE_MVP_UNIT_LAYOUT_H
#define BE_MVP_UNIT_LAYOUT_H

#include "mvp-layout.h"

/*
 * The tables' extent (4.4, 4.5): in RAM above the shared pages, in no
 * window, pool, region, or physical access profile. The handoff's record,
 * the device directory (one level, 64-byte contexts, the unit's device at
 * its identity's slot), the MSI page table, the command queue, the reach's
 * second-stage root and its level-1 page, and the fault queue; the rest
 * zero.
 */
#define BE_MVP_UNIT_TABLES_HPA		BE_MVP_C(0x118100000)
#define BE_MVP_UNIT_TABLES_BYTES	BE_MVP_C(0x20000)
#define BE_MVP_UNIT_RECORD_OFFSET	BE_MVP_C(0x0)
#define BE_MVP_UNIT_DDT_OFFSET		BE_MVP_C(0x1000)
#define BE_MVP_UNIT_MSI_OFFSET		BE_MVP_C(0x2000)
#define BE_MVP_UNIT_CQ_OFFSET		BE_MVP_C(0x3000)
#define BE_MVP_UNIT_CQ_BYTES		BE_MVP_C(0x1000)
#define BE_MVP_UNIT_ROOT_OFFSET		BE_MVP_C(0x4000)
#define BE_MVP_UNIT_ROOT_BYTES		BE_MVP_C(0x4000)
#define BE_MVP_UNIT_LEVEL1_OFFSET	BE_MVP_C(0x8000)
#define BE_MVP_UNIT_FQ_OFFSET		BE_MVP_C(0x10000)
#define BE_MVP_UNIT_FQ_BYTES		BE_MVP_C(0x8000)
#define BE_MVP_UNIT_PAGE_BYTES		BE_MVP_C(0x1000)

/*
 * The handoff's record (4.8), at the extent's start: its header, the
 * owner hart's arming word and hart 0's decision word, each alone on its
 * 64-byte line, then hart 0's steps and the owner's, each step
 * { id, time, result, value }.
 */
#define BE_MVP_UNIT_RECORD_MAGIC	BE_MVP_C(0x313054494e554542)
#define BE_MVP_UNIT_RECORD_VERSION	BE_MVP_C(1)
#define BE_MVP_UNIT_MAGIC_WORD		BE_MVP_C(0x0)
#define BE_MVP_UNIT_VERSION_WORD	BE_MVP_C(0x8)
#define BE_MVP_UNIT_HART0_COUNT_WORD	BE_MVP_C(0x10)
#define BE_MVP_UNIT_OWNER_COUNT_WORD	BE_MVP_C(0x18)
#define BE_MVP_UNIT_ARMING_WORD		BE_MVP_C(0x40)
#define BE_MVP_UNIT_DECISION_WORD	BE_MVP_C(0x80)
#define BE_MVP_UNIT_HART0_STEPS		BE_MVP_C(0x100)
#define BE_MVP_UNIT_HART0_SLOTS		BE_MVP_C(32)
#define BE_MVP_UNIT_OWNER_STEPS		BE_MVP_C(0x500)
#define BE_MVP_UNIT_OWNER_SLOTS		BE_MVP_C(64)
#define BE_MVP_UNIT_STEP_BYTES		BE_MVP_C(32)
#define BE_MVP_UNIT_RECORD_BYTES	BE_MVP_C(0xd00)

/*
 * The two words' values, ASCII packed little-endian, so that a zeroed or
 * stray word reads as none of them: ARMED or FAILED (the owner's arming),
 * GO or ABANDON (hart 0's decision); 0 is none yet.
 */
#define BE_MVP_UNIT_NONE		BE_MVP_C(0)
#define BE_MVP_UNIT_ARMED		BE_MVP_C(0x44454d5241)
#define BE_MVP_UNIT_FAILED		BE_MVP_C(0x44454c494146)
#define BE_MVP_UNIT_GO			BE_MVP_C(0x4f47)
#define BE_MVP_UNIT_ABANDON		BE_MVP_C(0x4e4f444e414241)

/*
 * The steps' ids, in 4.8's order (the design's states: quiesced, cleared,
 * confined and routed, exposed). A step's result is 0 when every check of
 * the step passed, else the 1-based number of the first check that failed;
 * its value is the read-back that the result names.
 */
#define BE_MVP_UNIT_PASS		BE_MVP_C(0)
#define BE_MVP_UNIT_STEP_DDTP_OFF	BE_MVP_C(0x01)
#define BE_MVP_UNIT_STEP_IDENTITY	BE_MVP_C(0x02)
#define BE_MVP_UNIT_STEP_BAR_SIZE	BE_MVP_C(0x03)
#define BE_MVP_UNIT_STEP_RESET		BE_MVP_C(0x04)
#define BE_MVP_UNIT_STEP_BAR_PLACED	BE_MVP_C(0x05)
#define BE_MVP_UNIT_STEP_COPY		BE_MVP_C(0x06)
#define BE_MVP_UNIT_STEP_HOST_COPY	BE_MVP_C(0x07)
#define BE_MVP_UNIT_STEP_DECODE		BE_MVP_C(0x08)
#define BE_MVP_UNIT_STEP_MODEL		BE_MVP_C(0x09)
#define BE_MVP_UNIT_STEP_TABLES		BE_MVP_C(0x0a)
#define BE_MVP_UNIT_STEP_QUEUES		BE_MVP_C(0x0b)
#define BE_MVP_UNIT_STEP_DDTP		BE_MVP_C(0x0c)
#define BE_MVP_UNIT_STEP_INVALIDATED	BE_MVP_C(0x0d)
#define BE_MVP_UNIT_STEP_SOURCES_OFF	BE_MVP_C(0x0e)
#define BE_MVP_UNIT_STEP_SOURCE_ROUTED	BE_MVP_C(0x0f)
#define BE_MVP_UNIT_STEP_CHECKED	BE_MVP_C(0x20)
#define BE_MVP_UNIT_STEP_FILE		BE_MVP_C(0x21)
#define BE_MVP_UNIT_STEP_FILE_CLEARED	BE_MVP_C(0x22)
#define BE_MVP_UNIT_STEP_PENDING	BE_MVP_C(0x23)
#define BE_MVP_UNIT_STEP_VALID		BE_MVP_C(0x24)
#define BE_MVP_UNIT_STEP_ENABLED	BE_MVP_C(0x25)
#define BE_MVP_UNIT_STEP_FENCED		BE_MVP_C(0x26)
#define BE_MVP_UNIT_STEP_LEAF		BE_MVP_C(0x27)
#define BE_MVP_UNIT_STEP_MSI		BE_MVP_C(0x28)
#define BE_MVP_UNIT_STEP_ARMED		BE_MVP_C(0x29)
#define BE_MVP_UNIT_STEP_DECIDED	BE_MVP_C(0x2a)
#define BE_MVP_UNIT_STEP_MASTER		BE_MVP_C(0x2b)
#define BE_MVP_UNIT_STEP_UNDONE		BE_MVP_C(0x2c)

/*
 * The copies (4.7), in the owner hart's mailbox past the bytes that its
 * rings use, and outside the record and the roots of a hostile-monitor
 * image's hook on that hart (mvp-breach.h: its record and Sv39 root up to
 * 0xa000, its forged Sv39x4 root from 0xc000): the unit's configuration
 * copy, which hart 0 takes before the barrier and the owner's hart keeps;
 * and 00:00.0's read-only copy, which hart 0 takes and no hart writes
 * after it. The owner's unit state (its exits' counts, its route's
 * read-backs, its stop's result), which only the owner's hart writes, in
 * its block's state page after the hart's own page.
 */
#define BE_MVP_UNIT_OWNER_DOMAIN	BE_MVP_C(1)
#define BE_MVP_UNIT_COPY_OFFSET		BE_MVP_C(0xa000)
#define BE_MVP_UNIT_HOST_COPY_OFFSET	BE_MVP_C(0xb000)
#define BE_MVP_UNIT_COPY_BYTES		BE_MVP_C(0x1000)
#define BE_MVP_UNIT_STATE_OFFSET	BE_MVP_C(0xc00)
#define BE_MVP_UNIT_STATE_BYTES		BE_MVP_C(0x400)

/*
 * A VS-domain hart's first entry time (struct be_mvp_state_page's
 * entered: the time CSR as the hart's entry read it, the clock of the
 * record's steps), at this offset in its block's state page: the harness
 * reads the served VS domain's, to show that its hart entered after the
 * owner armed the unit (5.2 item 1). mvp-unit.c ties it to the structure.
 */
#define BE_MVP_UNIT_ENTERED_OFFSET	BE_MVP_C(0x238)

/*
 * A VS-domain hart's counts (struct be_mvp_state_page's state.counts:
 * struct be_mvp_counts), at these offsets in its block's state page: the
 * harness reads each VS domain's exits and its console read calls,
 * refused and served, after the run (M15-3f's twins: exits less the
 * guest's own console poll, whose count follows the run's length).
 * mvp-unit.c ties them to the structure.
 */
#define BE_MVP_UNIT_EXITS_OFFSET	BE_MVP_C(0xa8)
#define BE_MVP_UNIT_DBCN_READ_OFFSET	BE_MVP_C(0xc8)
#define BE_MVP_UNIT_DBCN_INPUT_OFFSET	BE_MVP_C(0x108)

/*
 * The I/O service VS domain's guest-physical addresses (4.6, 4.7): its
 * configuration window, bus 0's 1 MiB, in no root entry, so that every
 * access faults; BAR0 at its host-physical address, in a root entry of its
 * own; and its interrupt file's page, in BAR0's level-0 page with no leaf.
 * The trees (tools/gen-dts.py) and the derivation read these.
 */
#define BE_MVP_UNIT_CONFIG_GPA		BE_MVP_C(0x30000000)
#define BE_MVP_UNIT_CONFIG_BYTES	BE_MVP_C(0x100000)
#define BE_MVP_UNIT_BAR_GPA		BE_MVP_C(0x40000000)
#define BE_MVP_UNIT_BAR_BYTES		BE_MVP_C(0x4000)
#define BE_MVP_UNIT_FILE_GPA		BE_MVP_C(0x40010000)
#define BE_MVP_UNIT_FILE_BYTES		BE_MVP_C(0x1000)

/*
 * BAR0's level-1 and level-0 pages: the two pages that the layout leaves
 * spare in the owner's G-stage pool, after its level-0 page (section 8,
 * item 3).
 */
#define BE_MVP_UNIT_GSTAGE_L1_OFFSET	BE_MVP_C(0x6000)
#define BE_MVP_UNIT_GSTAGE_L0_OFFSET	BE_MVP_C(0x7000)

/* The bounds, in ticks of time (4.8, 4.9). */
#define BE_MVP_UNIT_ARMING_TICKS	BE_MVP_C(0x1000000)
#define BE_MVP_UNIT_WAIT_TICKS		BE_MVP_C(0x100000)
#define BE_MVP_UNIT_STOP_TICKS		BE_MVP_C(0x400000)

#ifndef __ASSEMBLER__
#define BE_MVP_UNIT_DISJOINT(first, first_bytes, second, second_bytes) \
	((first) + (first_bytes) <= (second) || \
	 (second) + (second_bytes) <= (first))

_Static_assert((BE_MVP_UNIT_TABLES_HPA & BE_MVP_C(0xffff)) == 0 &&
	       BE_MVP_UNIT_TABLES_BYTES == BE_MVP_C(0x20000),
	       "the tables' extent is 64 KiB-aligned and 128 KiB");
_Static_assert(BE_MVP_UNIT_DISJOINT(BE_MVP_UNIT_TABLES_HPA,
				    BE_MVP_UNIT_TABLES_BYTES,
				    BE_MVP_MONITOR_HPA,
				    BE_MVP_STAGING_HPA - BE_MVP_MONITOR_HPA) &&
	       BE_MVP_UNIT_DISJOINT(BE_MVP_UNIT_TABLES_HPA,
				    BE_MVP_UNIT_TABLES_BYTES,
				    BE_MVP_STAGING_HPA, BE_MVP_STAGING_BYTES) &&
	       BE_MVP_UNIT_DISJOINT(BE_MVP_UNIT_TABLES_HPA,
				    BE_MVP_UNIT_TABLES_BYTES, BE_MVP_G0_HPA,
				    BE_MVP_GUEST_BYTES) &&
	       BE_MVP_UNIT_DISJOINT(BE_MVP_UNIT_TABLES_HPA,
				    BE_MVP_UNIT_TABLES_BYTES, BE_MVP_G1_HPA,
				    BE_MVP_GUEST_BYTES) &&
	       BE_MVP_UNIT_DISJOINT(BE_MVP_UNIT_TABLES_HPA,
				    BE_MVP_UNIT_TABLES_BYTES,
				    BE_MVP_SHARED_PAGES_HPA,
				    BE_MVP_SHARED_PAGES_BYTES),
	       "the tables' extent meets no extent of the MVP's");
_Static_assert(BE_MVP_UNIT_RECORD_OFFSET == 0 &&
	       BE_MVP_UNIT_RECORD_BYTES <= BE_MVP_UNIT_DDT_OFFSET &&
	       BE_MVP_UNIT_MSI_OFFSET ==
	       BE_MVP_UNIT_DDT_OFFSET + BE_MVP_UNIT_PAGE_BYTES &&
	       BE_MVP_UNIT_CQ_OFFSET ==
	       BE_MVP_UNIT_MSI_OFFSET + BE_MVP_UNIT_PAGE_BYTES &&
	       BE_MVP_UNIT_ROOT_OFFSET ==
	       BE_MVP_UNIT_CQ_OFFSET + BE_MVP_UNIT_CQ_BYTES &&
	       (BE_MVP_UNIT_ROOT_OFFSET & (BE_MVP_UNIT_ROOT_BYTES - 1U)) == 0 &&
	       BE_MVP_UNIT_LEVEL1_OFFSET ==
	       BE_MVP_UNIT_ROOT_OFFSET + BE_MVP_UNIT_ROOT_BYTES &&
	       BE_MVP_UNIT_LEVEL1_OFFSET + BE_MVP_UNIT_PAGE_BYTES <=
	       BE_MVP_UNIT_FQ_OFFSET &&
	       (BE_MVP_UNIT_FQ_OFFSET & (BE_MVP_UNIT_FQ_BYTES - 1U)) == 0 &&
	       BE_MVP_UNIT_FQ_OFFSET + BE_MVP_UNIT_FQ_BYTES <=
	       BE_MVP_UNIT_TABLES_BYTES,
	       "the tables' parts, each aligned to its size, in order");
_Static_assert(BE_MVP_UNIT_ARMING_WORD % 64 == 0 &&
	       BE_MVP_UNIT_DECISION_WORD == BE_MVP_UNIT_ARMING_WORD + 64 &&
	       BE_MVP_UNIT_HART0_STEPS >= BE_MVP_UNIT_DECISION_WORD + 64 &&
	       BE_MVP_UNIT_OWNER_STEPS == BE_MVP_UNIT_HART0_STEPS +
	       BE_MVP_UNIT_HART0_SLOTS * BE_MVP_UNIT_STEP_BYTES &&
	       BE_MVP_UNIT_RECORD_BYTES == BE_MVP_UNIT_OWNER_STEPS +
	       BE_MVP_UNIT_OWNER_SLOTS * BE_MVP_UNIT_STEP_BYTES,
	       "the record's words each on a line of its own, then the steps");
_Static_assert(BE_MVP_UNIT_COPY_OFFSET >= BE_MVP_HART_INPUT_TAIL_OFFSET +
	       BE_MVP_C(0x40) &&
	       BE_MVP_UNIT_HOST_COPY_OFFSET ==
	       BE_MVP_UNIT_COPY_OFFSET + BE_MVP_UNIT_COPY_BYTES &&
	       BE_MVP_UNIT_HOST_COPY_OFFSET + BE_MVP_UNIT_COPY_BYTES <=
	       BE_MVP_HART_MAILBOX_BYTES && BE_MVP_UNIT_OWNER_DOMAIN == 1,
	       "both copies in the owner hart's mailbox, past its rings");
_Static_assert(BE_MVP_UNIT_STATE_OFFSET + BE_MVP_UNIT_STATE_BYTES ==
	       BE_MVP_BLOCK_STATE_BYTES,
	       "the owner's unit state ends its block's state page");
_Static_assert((BE_MVP_UNIT_CONFIG_GPA & (BE_MVP_UNIT_CONFIG_BYTES - 1U)) ==
	       0 && (BE_MVP_UNIT_BAR_GPA >> 30) != (BE_MVP_GUEST_GPA >> 30) &&
	       (BE_MVP_UNIT_CONFIG_GPA >> 30) != (BE_MVP_GUEST_GPA >> 30) &&
	       (BE_MVP_UNIT_CONFIG_GPA >> 30) != (BE_MVP_UNIT_BAR_GPA >> 30) &&
	       (BE_MVP_UNIT_BAR_GPA & (BE_MVP_UNIT_PAGE_BYTES - 1U)) == 0 &&
	       (BE_MVP_UNIT_BAR_GPA >> 21) ==
	       ((BE_MVP_UNIT_BAR_GPA + BE_MVP_UNIT_BAR_BYTES - 1U) >> 21) &&
	       (BE_MVP_UNIT_FILE_GPA >> 21) == (BE_MVP_UNIT_BAR_GPA >> 21) &&
	       BE_MVP_UNIT_DISJOINT(BE_MVP_UNIT_FILE_GPA, BE_MVP_UNIT_FILE_BYTES,
				    BE_MVP_UNIT_BAR_GPA,
				    BE_MVP_UNIT_BAR_BYTES),
	       "the window and BAR0 each in a gigabyte of its own, BAR0 in one "
	       "2 MiB region, the file's page beside it with no leaf");
_Static_assert(BE_MVP_UNIT_GSTAGE_L1_OFFSET ==
	       BE_MVP_ROOT_BYTES + BE_MVP_C(0x2000) &&
	       BE_MVP_UNIT_GSTAGE_L0_OFFSET ==
	       BE_MVP_UNIT_GSTAGE_L1_OFFSET + BE_MVP_UNIT_PAGE_BYTES &&
	       BE_MVP_UNIT_GSTAGE_L0_OFFSET + BE_MVP_UNIT_PAGE_BYTES ==
	       BE_MVP_GUEST_POOL_BYTES,
	       "BAR0's two pages are the pool's two spare pages");
#endif

#endif
