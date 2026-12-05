/* SPDX-License-Identifier: GPL-3.0-only */
/*
 * Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
 *
 * Purpose: MVP hart entry, where HSM hart_start delivers each domain hart,
 *          and the image's one fence.i, which each domain hart executes
 *          after its install readback (planning/mvp-m0-plan.md, "Domain
 *          hart entry and fast path").
 * Contract: entered in HS (V=0) with satp Bare, sstatus.SIE 0, sie 0, and
 *          stvec here, as OpenSBI's hart_start leaves a started hart, with
 *          a0 = the hart's ID and a1 = the opaque word hart 0 passed: its
 *          block in the hart region.
 * Trust:   no memory access before sp holds the block's trusted-stack top,
 *          and a1 must name one of the region's blocks first, by arithmetic
 *          alone; anything else parks the hart without a stack. C then
 *          checks the published block before the hart touches anything else.
 * Scope:   the MVP line's domain harts, and hart 0's confined entry (M11-8).
 *
 * In a boundary-on image (M11-7; planning/mvp-m11-plan.md, D-6 step 5)
 * hart 0 starts each VS-domain hart at be_mvp_confine_entry instead, in the
 * boot OpenSBI domain, with the same a1. It checks a1 and sets sp exactly
 * as the hart entry does, then makes the domain commit extension's confine
 * call, which on success enters the hart's narrow OpenSBI domain at its
 * confined entry, be_mvp_hart_entry, with the same a0 and a1, and does not
 * return. A refused or failed call, or a block that is not one of the two,
 * parks the hart in HS mode, having entered no guest.
 *
 * In step 2 (M11-8; D-6 step 6) hart 0 makes the same call itself, from
 * its boot code, after both starts; on success the firmware enters hart 0
 * in its own narrow OpenSBI domain, be_control, at be_mvp_control_entry,
 * the first word of the MVP control text (the device tree's next-addr for
 * be_control), which no instruction names. It reads no argument and no
 * register: it sets sp to hart 0's own stack top, from the link, and calls
 * the C side, which does not return.
 *
 * In io-service's image (M15; planning/mvp-m15-design.md, 4.8) hart 0
 * starts the unit's owner's hart at be_mvp_unit_entry instead, which checks
 * a1 and sets sp as the stub does, runs the owner's part of the handoff,
 * and then joins the stub with the same a1, or parks.
 */

#include "mvp-layout.h"

/* OFF is a switch of remap's test images alone (mvp-remap.h's mask), which
 * this file does not include: an image that is not one does not build. */
#if defined(BE_MVP_REMAP_TEST_OFF) && \
	(!defined(BE_MVP_REMAP) || !defined(BE_MVP_REMAP_TEST))
#error "BE_MVP_REMAP_TEST_OFF is a switch of remap's test images alone"
#endif

	.option norvc

	.section .text.mvp.domain, "ax"
	.align 4
	.globl be_mvp_hart_entry
	.type be_mvp_hart_entry, @function
be_mvp_hart_entry:
	/* a1 must be exactly one of the two private-state extent bases. */
	li	t0, BE_MVP_G0_BLOCK_HPA
	beq	a1, t0, 2f
	li	t0, BE_MVP_G1_BLOCK_HPA
	bne	a1, t0, 1f
2:
	/* The trusted stack grows down from the saved page. */
	li	t2, BE_MVP_BLOCK_STACK_TOP_OFFSET
	add	sp, a1, t2
	call	be_mvp_hart_main
1:
	/* No block, or a return the hart's C never makes. */
	tail	be_mvp_arch_park
	.size be_mvp_hart_entry, . - be_mvp_hart_entry

	/*
	 * The image's one fence.i: after hart 0's data fence and the barrier's
	 * publication, and this hart's acquisition of it, this hart's fetches
	 * through the G-stage observe the kernel hart 0 placed.
	 */
	.align 4
	.globl be_mvp_arch_fence_i
	.type be_mvp_arch_fence_i, @function
be_mvp_arch_fence_i:
	fence.i
	ret
	.size be_mvp_arch_fence_i, . - be_mvp_arch_fence_i

	.section .text.mvp.boot, "ax"
	.align 4
	.globl be_mvp_park_entry
	.type be_mvp_park_entry, @function
be_mvp_park_entry:
1:
	wfi
	j	1b
	.size be_mvp_park_entry, . - be_mvp_park_entry

#if defined(BE_MVP_BOUNDARY)
	.section .text.mvp.confine, "ax"
	.align 4
	.globl be_mvp_confine_entry
	.type be_mvp_confine_entry, @function
be_mvp_confine_entry:
	/* a1 must be exactly one of the two private-state extent bases. */
	li	t0, BE_MVP_G0_BLOCK_HPA
	beq	a1, t0, 2f
	li	t0, BE_MVP_G1_BLOCK_HPA
	bne	a1, t0, 1f
2:
	/* The block's trusted stack, as the hart entry sets it. */
	li	t2, BE_MVP_BLOCK_STACK_TOP_OFFSET
	add	sp, a1, t2
	call	be_mvp_exec_confine
1:
	/* Refused, or no block: park in HS mode, having entered no guest. */
	tail	be_mvp_arch_park
	.size be_mvp_confine_entry, . - be_mvp_confine_entry

#if defined(BE_MVP_IO_TEST_OFF) || defined(BE_MVP_REMAP_TEST_OFF)
	/*
	 * M15-3f's OFF, a control's switch (mvp-io-test.h): in place of the
	 * executor's confine, its two callers' harts enter what the firmware
	 * enters from the device tree, as it enters it, and stay in the boot
	 * OpenSBI domain: the stub's (its sp a block's trusted-stack top) the
	 * hart entry, a0 the block's VS domain's hart, a1 the block; hart
	 * 0's start, the control entry.
	 */
	.globl be_mvp_exec_confine
	.type be_mvp_exec_confine, @function
be_mvp_exec_confine:
	li	t0, BE_MVP_BLOCK_STACK_TOP_OFFSET
	sub	a1, sp, t0
	li	a0, BE_MVP_DOMAIN0_HART
	li	t0, BE_MVP_G0_BLOCK_HPA
	beq	a1, t0, 1f
	li	a0, BE_MVP_DOMAIN1_HART
	li	t0, BE_MVP_G1_BLOCK_HPA
	beq	a1, t0, 1f
	tail	be_mvp_control_entry
1:
	tail	be_mvp_hart_entry
	.size be_mvp_exec_confine, . - be_mvp_exec_confine
#endif

	/* enum be_mvp_class's exception; mvp-runtime.c asserts the value. */
	.equ	MVP_CLASS_EXCEPTION, 11

	.section .text.mvp.control.entry, "ax"
	.align 4
	.globl be_mvp_control_entry
	.type be_mvp_control_entry, @function
be_mvp_control_entry:
	/* Hart 0's own stack, from the link: no register is trusted. */
	la	sp, __be_control_stack_end
	call	be_mvp_control_confined
	/* It does not return. */
	li	a0, MVP_CLASS_EXCEPTION
	tail	be_mvp_runtime_terminal
	.size be_mvp_control_entry, . - be_mvp_control_entry
#endif

#if defined(BE_MVP_IO_SERVICE)
#if !defined(BE_MVP_BOUNDARY)
#error "io-service's image is built with the physical boundary"
#endif
	/*
	 * io-service's owner's entry (M15; planning/mvp-m15-design.md, 4.8,
	 * "The start order"), where hart 0 starts the unit's owner's hart, in
	 * the boot OpenSBI domain, with a1 its block: a1 must be exactly the
	 * owner's block, VS domain 1's (G1's), else the hart parks without a
	 * stack; sp is the block's trusted-stack top, as the stub sets it;
	 * then the owner's part of the handoff (mvp-unit.c), boot code, which
	 * returns 0 once bus mastering is on and nonzero to park. On 0, a1 is
	 * the block again and the hart joins the confining stub, whose rule
	 * stays as it is. This entry is also the hart's stvec, as the firmware
	 * leaves it: the handoff parks on a second entry.
	 */
	.section .text.mvp.unit, "ax"
	.align 4
	.globl be_mvp_unit_entry
	.type be_mvp_unit_entry, @function
be_mvp_unit_entry:
	li	t0, BE_MVP_G1_BLOCK_HPA
	bne	a1, t0, 1f
	li	t2, BE_MVP_BLOCK_STACK_TOP_OFFSET
	add	sp, a1, t2
	call	be_mvp_unit_handoff
	bnez	a0, 1f
	li	a1, BE_MVP_G1_BLOCK_HPA
	tail	be_mvp_confine_entry
1:
	tail	be_mvp_arch_park
	.size be_mvp_unit_entry, . - be_mvp_unit_entry
#endif
