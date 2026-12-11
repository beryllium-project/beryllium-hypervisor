/* SPDX-License-Identifier: GPL-3.0-only */
/*
 * Copyright (C) 2026 James Morris <jmorris@namei.org>
 *
 * Purpose: a VS domain's restart's own header (planning/mvp-m18-design.md,
 *          4.2 and 4.3): the pristine copy's form; the words that hart 0
 *          publishes for a VS domain before the barrier, which its hart
 *          reads at a restart; and the one check of a destination pair,
 *          which hart 0 makes before it publishes the pair and the
 *          restarting hart before its first store. mvp-layout.h stays as
 *          it is.
 * Trust:   constants, forms, and one pure function. Each constant is a
 *          literal inside BE_MVP_C(); C static assertions tie each place
 *          to mvp-layout.h's and mvp-hart.h's, and the copy's form to the
 *          generated header's wherever that header is included first.
 * Scope:   restart's monitors (BE_MVP_RESTART) and their host test
 *          (tests/restart-test.c). Usable from C alone.
 */

#ifndef BE_MVP_RESTART_H
#define BE_MVP_RESTART_H

#if !defined(BE_MVP_RESTART)
#error "mvp-restart.h is restart's alone: its objects are built with BE_MVP_RESTART"
#endif
#if defined(BE_MVP_IO_SERVICE) || defined(BE_MVP_REMAP)
#error "a restart image is neither io-service's nor remap's"
#endif

#include <be/types.h>

#include "mvp-hart.h"
#include "mvp-layout.h"
#include "mvp-sha256.h"

/*
 * The pristine copy (4.3): for each restartable VS domain, 4 MiB of RAM,
 * naturally aligned, that hart 0 fills before the barrier and no hart
 * writes after it: the Image at its start, the device tree in its last
 * page, every other byte zero. The generated header gives each VS domain's
 * copy, { 0, 0 } for one that is not restartable
 * (BE_MVP_SCENARIO_PRISTINE_INITIALIZER).
 */
#define BE_MVP_RESTART_PRISTINE_BYTES		BE_MVP_C(0x400000)
#define BE_MVP_RESTART_PRISTINE_DTB_OFFSET	BE_MVP_C(0x3ff000)
#define BE_MVP_RESTART_PRISTINE_IMAGE_MAX	BE_MVP_C(0x3ff000)
#define BE_MVP_RESTART_PRISTINE_DTB_MAX		BE_MVP_C(0x1000)

/*
 * The published words (4.3), at this offset in each VS domain's published
 * page, after struct be_mvp_published_page, which does not change: hart 0
 * writes them before the barrier, and no confined hart writes them (I16).
 */
#define BE_MVP_RESTART_PUBLISHED_OFFSET		BE_MVP_C(0x800)

/**
 * struct be_mvp_restart_pristine - one VS domain's pristine copy
 * @hpa: its place, or 0 for a VS domain that is not restartable
 * @bytes: %BE_MVP_RESTART_PRISTINE_BYTES, or 0 with @hpa
 */
struct be_mvp_restart_pristine {
	be_u64 hpa;
	be_u64 bytes;
};

/**
 * struct be_mvp_restart_published - the words that a restart reads
 * @restartable: 1 for a restartable VS domain, else 0
 * @pristine: its copy's place, or 0
 * @image_target: where log_launch measured the Image, in the window
 * @image_bytes: the Image's length
 * @dtb_target: where log_launch measured the device tree
 * @dtb_bytes: the device tree's length
 * @image_digest: the Image's SHA-256, as log_launch recorded it
 * @dtb_digest: the device tree's
 */
struct be_mvp_restart_published {
	be_u64 restartable;
	be_u64 pristine;
	be_u64 image_target;
	be_u64 image_bytes;
	be_u64 dtb_target;
	be_u64 dtb_bytes;
	be_u8 image_digest[BE_MVP_SHA256_BYTES];
	be_u8 dtb_digest[BE_MVP_SHA256_BYTES];
};

_Static_assert(BE_MVP_RESTART_PRISTINE_IMAGE_MAX ==
	       BE_MVP_RESTART_PRISTINE_DTB_OFFSET &&
	       BE_MVP_RESTART_PRISTINE_DTB_OFFSET +
	       BE_MVP_RESTART_PRISTINE_DTB_MAX ==
	       BE_MVP_RESTART_PRISTINE_BYTES &&
	       sizeof(struct be_mvp_restart_pristine) == 16U,
	       "a copy holds the Image, then the device tree in its last page");
_Static_assert(sizeof(struct be_mvp_published_page) <=
	       BE_MVP_RESTART_PUBLISHED_OFFSET &&
	       BE_MVP_RESTART_PUBLISHED_OFFSET % 8U == 0U &&
	       BE_MVP_RESTART_PUBLISHED_OFFSET +
	       sizeof(struct be_mvp_restart_published) <=
	       BE_MVP_PUBLISHED_BYTES,
	       "the published words follow the published page's struct, "
	       "inside the page");
_Static_assert(__builtin_offsetof(struct be_mvp_restart_published,
				  pristine) == 0x08U &&
	       __builtin_offsetof(struct be_mvp_restart_published,
				  image_target) == 0x10U &&
	       __builtin_offsetof(struct be_mvp_restart_published,
				  image_bytes) == 0x18U &&
	       __builtin_offsetof(struct be_mvp_restart_published,
				  dtb_target) == 0x20U &&
	       __builtin_offsetof(struct be_mvp_restart_published,
				  dtb_bytes) == 0x28U &&
	       __builtin_offsetof(struct be_mvp_restart_published,
				  image_digest) == 0x30U &&
	       __builtin_offsetof(struct be_mvp_restart_published,
				  dtb_digest) == 0x50U &&
	       sizeof(struct be_mvp_restart_published) == 0x70U,
	       "the published words' places, which the oracle and the judge "
	       "read by number");
#if defined(BE_MVP_SCENARIO_RESTART)
_Static_assert(BE_MVP_SCENARIO_PRISTINE_DTB_OFFSET ==
	       BE_MVP_RESTART_PRISTINE_DTB_OFFSET &&
	       BE_MVP_SCENARIO_PRISTINE_IMAGE_MAX ==
	       BE_MVP_RESTART_PRISTINE_IMAGE_MAX &&
	       BE_MVP_SCENARIO_ACCEPT_MGMT == 1,
	       "the generated header's copy is this header's, and its scenario "
	       "takes the management extension, through which a restart goes");
#endif

/*
 * The registers that a restart's DETAIL names (4.2, 4.3, and 4.10), from
 * mvp-platform.h's first number past the VCSRs, which io-service's take in
 * its own images (never a restart image, above): hart 0's copy's checks;
 * the steps' checks, step by step; at step 17, each control that the tail
 * checks, in that step's order (sscratch, satp, stvec, sie, hstatus,
 * hedeleg, hideleg, hie, hvip, hcounteren, htimedelta, henvcfg, hgeie,
 * hgatp, sstatus); the stop; and console input, which no VS domain of
 * restart's images is granted. Step 9's are each word of the reset's
 * readback, in struct be_r3_hs_state's order. be_mvp_detail_line() names
 * them.
 */
#define BE_MVP_REGISTER_RESTART	(BE_MVP_REGISTER_VCSR + BE_MVP_VCSR_COUNT)
#define BE_MVP_RESTART_RESETS	33U
#define BE_MVP_RESTART_POINTS	15U
enum be_mvp_restart_register {
	BE_MVP_RESTART_COPY_IMAGE, BE_MVP_RESTART_COPY_DTB,
	BE_MVP_RESTART_WINDOW, BE_MVP_RESTART_PAGE,
	BE_MVP_RESTART_DESTINATION_IMAGE, BE_MVP_RESTART_DESTINATION_DTB,
	BE_MVP_RESTART_PLACED_IMAGE, BE_MVP_RESTART_PLACED_DTB,
	BE_MVP_RESTART_DIGEST_IMAGE, BE_MVP_RESTART_DIGEST_DTB,
	BE_MVP_RESTART_HVIP, BE_MVP_RESTART_HVIEN, BE_MVP_RESTART_SSTATEEN0,
	BE_MVP_RESTART_FILES, BE_MVP_RESTART_SC, BE_MVP_RESTART_RESET,
	BE_MVP_RESTART_ROUTE = BE_MVP_RESTART_RESET + BE_MVP_RESTART_RESETS,
	BE_MVP_RESTART_POINT,
	BE_MVP_RESTART_STOP = BE_MVP_RESTART_POINT + BE_MVP_RESTART_POINTS,
	BE_MVP_RESTART_INPUT,
	BE_MVP_RESTART_REGISTERS,
};

/*
 * The doorbell (4.7): the VS software interrupt's bit of hideleg, hie, and
 * hvip; and hideleg at every entry of restart's images, after the route.
 */
#define BE_MVP_RESTART_VSSI		(BE_U64_C(1) << 2)
#define BE_MVP_RESTART_HIDELEG		(BE_MVP_HIDELEG_VSTI | BE_MVP_RESTART_VSSI)

/*
 * The hart's private words (I15): written by its hart alone after the
 * barrier, and read by no other, at this offset of its hart page: the
 * first entry's reset readback, which step 9 of each restart compares with
 * its own, but for the four words that follow time and the earlier run
 * (sip, hip, hgeip, vsip); and the word that step 8's store-conditional
 * names.
 */
#define BE_MVP_RESTART_PRIVATE_OFFSET		BE_MVP_C(0x800)
#define BE_MVP_RESTART_PENDING(word) \
	(BE_U64_C(1) << (__builtin_offsetof(struct be_r3_hs_state, word) / 8U))
#define BE_MVP_RESTART_RESET_PENDING \
	(BE_MVP_RESTART_PENDING(sip) | BE_MVP_RESTART_PENDING(hip) | \
	 BE_MVP_RESTART_PENDING(hgeip) | BE_MVP_RESTART_PENDING(vsip))

/**
 * struct be_mvp_restart_private - a VS-domain hart's private words
 * @reset: the first entry's reset readback
 * @sc: the word of step 8's store-conditional
 */
struct be_mvp_restart_private {
	struct be_r3_hs_state reset;
	be_u64 sc;
};

_Static_assert(sizeof(struct be_r3_hs_state) == BE_MVP_RESTART_RESETS * 8U &&
	       BE_MVP_RESTART_PRIVATE_OFFSET +
	       sizeof(struct be_mvp_restart_private) <=
	       BE_MVP_BLOCK_STATE_BYTES,
	       "the reset's words; the private words inside the block's state "
	       "page, after the hart page (mvp-hartmain.c asserts it)");

/* The doorbell's route (4.7), in mvp-trap.S, which returns hideleg as read
 * back; and the VS-domain role's copy of be_mvp_sha256() (mvp-sha256.h),
 * which restart's block of mvp/Makefile makes by renaming its functions. */
be_u64 be_mvp_arch_doorbell_route(void);
void be_mvp_vs_sha256(const be_u8 *data, be_u64 bytes, be_u8 *digest);

/**
 * be_mvp_restart_pair_valid - a destination range in its VS domain's window
 * @window_hpa: the window's base
 * @window_bytes: the window's length
 * @window_gpa: the window's base in the guest's space
 * @target: the range's destination, a physical address
 * @bytes: the range's length
 * @gpa: the range's guest address: the first-entry frame's sepc for the
 *       Image, its a1 for the device tree
 *
 * Return: 1 when the range is not empty, lies inside the window, and its
 *         offset there is its guest address's offset from the window's
 *         guest base; else 0.
 */
static inline int be_mvp_restart_pair_valid(be_u64 window_hpa,
					    be_u64 window_bytes,
					    be_u64 window_gpa, be_u64 target,
					    be_u64 bytes, be_u64 gpa)
{
	return bytes != 0U && bytes <= window_bytes && target >= window_hpa &&
	       target - window_hpa <= window_bytes - bytes &&
	       gpa >= window_gpa && gpa - window_gpa == target - window_hpa;
}

#endif
