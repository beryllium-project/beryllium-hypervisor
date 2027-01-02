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
 * A test image's switches (planning/mvp-m18-design.md, 5.3; M18-3b): each
 * BE_MVP_RESTART_TEST_<NAME> is a seeded defect or a cut point, compiled
 * into a test image of restart's alone, and each has one bit of the
 * image's mask, which the image carries as be_mvp_restart_test
 * (mvp-runtime.c). The bits are this block's, and nowhere else: the test
 * rows' reader (tests/check-restart.py) and the image checker
 * (tests/check-image.py) take the switches' names and their bits here. A
 * test image has its mask and no other image has one, and the mask is
 * exactly the switches that the image was built with (a row gives the same
 * flags to every unit of its image): so a switch in an image that is not a
 * test image, or a mask that is not its image's switches, does not build.
 */
#if defined(BE_MVP_RESTART_TEST) != defined(BE_MVP_RESTART_TEST_MASK)
#error "a restart test image has its mask, and no other image has one"
#elif (defined(BE_MVP_RESTART_TEST) ? BE_MVP_RESTART_TEST_MASK : 0) != ( \
	(defined(BE_MVP_RESTART_TEST_STOP) << 0) | \
	(defined(BE_MVP_RESTART_TEST_SKIP_CLEAR) << 1) | \
	(defined(BE_MVP_RESTART_TEST_SKIP_DIGEST) << 2) | \
	(defined(BE_MVP_RESTART_TEST_OMIT7_HVIP) << 3) | \
	(defined(BE_MVP_RESTART_TEST_OMIT7_HVIEN) << 4) | \
	(defined(BE_MVP_RESTART_TEST_OMIT7_FILES) << 5) | \
	(defined(BE_MVP_RESTART_TEST_OMIT7_SSTATEEN0) << 6) | \
	(defined(BE_MVP_RESTART_TEST_RESEED_VSSIP) << 7) | \
	(defined(BE_MVP_RESTART_TEST_SEED_VSSIP) << 8) | \
	(defined(BE_MVP_RESTART_TEST_SEED_LOCAL13) << 9) | \
	(defined(BE_MVP_RESTART_TEST_SEED_FILES) << 10) | \
	(defined(BE_MVP_RESTART_TEST_SEED_SSTATEEN0) << 11) | \
	(defined(BE_MVP_RESTART_TEST_FAIL_WINDOW) << 12) | \
	(defined(BE_MVP_RESTART_TEST_FAIL_PAGE) << 13) | \
	(defined(BE_MVP_RESTART_TEST_FAIL_DESTINATION) << 14) | \
	(defined(BE_MVP_RESTART_TEST_FAIL_PLACED) << 15) | \
	(defined(BE_MVP_RESTART_TEST_FAIL_DIGEST) << 16) | \
	(defined(BE_MVP_RESTART_TEST_FAIL_INTERRUPTS) << 17) | \
	(defined(BE_MVP_RESTART_TEST_FAIL_RESET) << 18) | \
	(defined(BE_MVP_RESTART_TEST_FAIL_INSTALL) << 19) | \
	(defined(BE_MVP_RESTART_TEST_FAIL_CONTROLS) << 20) | \
	(defined(BE_MVP_RESTART_TEST_FAIL_ROUTE) << 21) | \
	(defined(BE_MVP_RESTART_TEST_FAIL_POINT) << 22) | \
	(defined(BE_MVP_RESTART_TEST_COPY_SEED) << 23) | \
	(defined(BE_MVP_RESTART_TEST_EXTEND_LOG) << 24) | \
	(defined(BE_MVP_RESTART_TEST_STALE_RESUME) << 25) | \
	(defined(BE_MVP_RESTART_TEST_STALE_RESULT) << 26) | \
	(defined(BE_MVP_RESTART_TEST_EARLY_RESTART) << 27) | \
	(defined(BE_MVP_RESTART_TEST_SKIP_INVOLVED) << 28) | \
	(defined(BE_MVP_RESTART_TEST_ORDER_QUEUE) << 29) | \
	(defined(BE_MVP_RESTART_TEST_ORDER_HOLD) << 30) | \
	(defined(BE_MVP_RESTART_TEST_ORDER_RESTARTING) << 31) | \
	(defined(BE_MVP_RESTART_TEST_EARLY_ANSWER) << 32) | \
	(defined(BE_MVP_RESTART_TEST_STALE_NOTIFY) << 33) | \
	(defined(BE_MVP_RESTART_TEST_SKIP_PAGES) << 34) | \
	(defined(BE_MVP_RESTART_TEST_RAISE_AT_POINT) << 35) | \
	(defined(BE_MVP_RESTART_TEST_HOOK_FAKE) << 36) | \
	(defined(BE_MVP_RESTART_TEST_HOOK_RUN) << 37) | \
	(defined(BE_MVP_RESTART_TEST_HOOK_BITS) << 38) | \
	(defined(BE_MVP_RESTART_TEST_HOOK_BOUND) << 39) | \
	(defined(BE_MVP_RESTART_TEST_HOOK_UNBOUND) << 40) | \
	(defined(BE_MVP_RESTART_TEST_HOOK_RESTART_BIT) << 41) | \
	(defined(BE_MVP_RESTART_TEST_HOOK_RESUME) << 42) | \
	(defined(BE_MVP_RESTART_TEST_HOOK_RESTART) << 43) | \
	(defined(BE_MVP_RESTART_TEST_HOOK_RESTART_RUN) << 44) | \
	(defined(BE_MVP_RESTART_TEST_ORDER_FIRST) << 45) | \
	(defined(BE_MVP_RESTART_TEST_NOHOLD) << 46) | \
	(defined(BE_MVP_RESTART_TEST_SC_CODE) << 47) | \
	(defined(BE_MVP_RESTART_TEST_VSTIP_LAG) << 48) | \
	(defined(BE_MVP_RESTART_TEST_VSTIP_STUCK) << 49) | \
	(defined(BE_MVP_RESTART_TEST_COPY_DIRTY) << 50) | \
	(defined(BE_MVP_RESTART_TEST_FILES_SHORT) << 51) | \
	(defined(BE_MVP_RESTART_TEST_FILES_CONST) << 52) | \
	(defined(BE_MVP_RESTART_TEST_FILES_ODD) << 53) | \
	(defined(BE_MVP_RESTART_TEST_FILES_SINK) << 54))
#error "a restart image's switches are its mask's bits"
#endif

/*
 * Where a switch can stand. Step 7's other classes, and their seeds, are
 * the boundary-on image's alone (its machines have them; the off copy's do
 * not); a reseed is its seed's; the declared pages left out (step 4; row
 * 17's control) stand in a restart that makes steps 3 and 5 to 8, which
 * SKIP_CLEAR leaves out with them; and the log's extension, which hart 0
 * makes after the barrier, needs the off copy, since the boundary gives
 * hart 0 the log's extent to read alone.
 */
#if !defined(BE_MVP_BOUNDARY) && \
	(defined(BE_MVP_RESTART_TEST_OMIT7_HVIEN) || \
	 defined(BE_MVP_RESTART_TEST_OMIT7_FILES) || \
	 defined(BE_MVP_RESTART_TEST_OMIT7_SSTATEEN0) || \
	 defined(BE_MVP_RESTART_TEST_SEED_LOCAL13) || \
	 defined(BE_MVP_RESTART_TEST_SEED_FILES) || \
	 defined(BE_MVP_RESTART_TEST_SEED_SSTATEEN0) || \
	 defined(BE_MVP_RESTART_TEST_FILES_SHORT) || \
	 defined(BE_MVP_RESTART_TEST_FILES_CONST) || \
	 defined(BE_MVP_RESTART_TEST_FILES_ODD) || \
	 defined(BE_MVP_RESTART_TEST_FILES_SINK))
#error "step 7's hvien, files, and sstateen0 are the boundary-on image's"
#endif
#if defined(BE_MVP_RESTART_TEST_RESEED_VSSIP) && \
	!defined(BE_MVP_RESTART_TEST_SEED_VSSIP)
#error "a reseed of VSSIP is its seed's"
#endif
#if defined(BE_MVP_RESTART_TEST_SKIP_PAGES) && \
	defined(BE_MVP_RESTART_TEST_SKIP_CLEAR)
#error "step 4 left out is a restart's that makes steps 3 and 5 to 8"
#endif
#if defined(BE_MVP_RESTART_TEST_EXTEND_LOG) && defined(BE_MVP_BOUNDARY)
#error "the log's extension after the barrier is the off copy's"
#endif
/*
 * The vocabulary's order switches (5.3, rows 9, 10, 14, and 15): each that
 * holds a ring of hart 0's is alone in its image, and the two that change
 * an order's outcome each stand with the order whose outcome they change.
 */
#if (defined(BE_MVP_RESTART_TEST_ORDER_QUEUE) + \
     defined(BE_MVP_RESTART_TEST_ORDER_HOLD) + \
     defined(BE_MVP_RESTART_TEST_ORDER_RESTARTING) + \
     defined(BE_MVP_RESTART_TEST_EARLY_ANSWER)) > 1
#error "at most one switch that holds a ring in a restart image"
#endif
#if defined(BE_MVP_RESTART_TEST_EARLY_RESTART) && \
	!defined(BE_MVP_RESTART_TEST_ORDER_QUEUE)
#error "an early RESTART is the queued request's"
#endif
#if defined(BE_MVP_RESTART_TEST_SKIP_INVOLVED) && \
	!defined(BE_MVP_RESTART_TEST_ORDER_HOLD)
#error "a reboot decided as not involved is the held order's"
#endif
/*
 * RELEASE.md's S-06: ORDER_FIRST, with ORDER_HOLD, posts VS domain 0's
 * first order at once, before VS domain 1's own reboot request is answered
 * (mvp-runtime.c); NOHOLD, ORDER_FIRST's control, the image built without
 * BE_MVP_MGMT_HOLD (mvp/Makefile).
 */
#if defined(BE_MVP_RESTART_TEST_ORDER_FIRST) && \
	!defined(BE_MVP_RESTART_TEST_ORDER_HOLD)
#error "the order first is the held order's"
#endif
#if defined(BE_MVP_RESTART_TEST_NOHOLD) && \
	!defined(BE_MVP_RESTART_TEST_ORDER_FIRST)
#error "the hold left out is the order first's"
#endif
/*
 * What a board may give that the emulator does not: step 8's
 * store-conditional's result another nonzero code (SC_CODE, mvp-trap.S);
 * at step 13, VSTIP still pending at the arm helper's sample, cleared by
 * the time that a later read comes (VSTIP_LAG) or never (VSTIP_STUCK,
 * its control: mvp-hartmain.c); and the pristine copy's RAM not zero
 * before hart 0 fills it (COPY_DIRTY: mvp-runtime.c). The two VSTIP
 * switches stand apart.
 */
#if defined(BE_MVP_RESTART_TEST_VSTIP_LAG) && \
	defined(BE_MVP_RESTART_TEST_VSTIP_STUCK)
#error "a lagging VSTIP and a stuck one are two rows"
#endif
/*
 * Step 7's files on a file of another size than the emulator's, whose
 * four words are QEMU's alone (mvp-trap.S): FILES_SHORT starts every
 * file's registers, and the probe's count, at its last eip (eip6), so
 * that the file looks one word long, as one of 63 identities that traps
 * past its words would; FILES_CONST, its control, gives each file a
 * count of four in place of the probe's, as before the probe; FILES_ODD
 * starts the count at 0x81, no register on RV64, whose read traps at
 * once; FILES_SINK reads a CSR that no hart has before the count, under
 * the sink. FILES_CONST is FILES_SHORT's; FILES_ODD and FILES_SINK stand
 * alone.
 */
#if defined(BE_MVP_RESTART_TEST_FILES_CONST) && \
	!defined(BE_MVP_RESTART_TEST_FILES_SHORT)
#error "the constant count is the short file's control"
#endif
#if (defined(BE_MVP_RESTART_TEST_FILES_SHORT) + \
     defined(BE_MVP_RESTART_TEST_FILES_ODD) + \
     defined(BE_MVP_RESTART_TEST_FILES_SINK)) > 1
#error "a short file, an odd count, and a trap under the sink are three rows"
#endif
/*
 * Row 16's protocol hooks (5.3): a hostile VS-domain hart (HOOK_FAKE,
 * HOOK_RUN, HOOK_BITS: mvp-hartmain.c's restart_hook()) or a hostile hart
 * 0 (the others: mvp-runtime.c's restart_hook()), each acting once. One
 * hook in an image, and no other switch, but the unasked restart's, which
 * stands with STOP: its witness is the completion point's. The hooks are
 * the mask's bits 36 to 44.
 */
#if (defined(BE_MVP_RESTART_TEST_HOOK_FAKE) + \
     defined(BE_MVP_RESTART_TEST_HOOK_RUN) + \
     defined(BE_MVP_RESTART_TEST_HOOK_BITS) + \
     defined(BE_MVP_RESTART_TEST_HOOK_BOUND) + \
     defined(BE_MVP_RESTART_TEST_HOOK_UNBOUND) + \
     defined(BE_MVP_RESTART_TEST_HOOK_RESTART_BIT) + \
     defined(BE_MVP_RESTART_TEST_HOOK_RESUME) + \
     defined(BE_MVP_RESTART_TEST_HOOK_RESTART) + \
     defined(BE_MVP_RESTART_TEST_HOOK_RESTART_RUN)) > 1
#error "at most one protocol hook in a restart image"
#endif
#if defined(BE_MVP_RESTART_TEST_HOOK_RESTART) != \
	(defined(BE_MVP_RESTART_TEST_HOOK_RESTART) && \
	 defined(BE_MVP_RESTART_TEST_STOP))
#error "the unasked restart stops at its completion point"
#endif
#if defined(BE_MVP_RESTART_TEST) && \
	((BE_MVP_RESTART_TEST_MASK >> 36) & 0x1ffULL) != 0 && \
	(BE_MVP_RESTART_TEST_MASK & \
	 (defined(BE_MVP_RESTART_TEST_HOOK_RESTART) ? 0xffffffffeULL : \
	  0xfffffffffULL)) != 0
#error "a protocol hook stands alone, but the unasked restart, with STOP"
#endif

/*
 * Row 3's switches (5.3): each makes one check of the restart expect
 * another value, through the constant of its name, 1 in its test image
 * and 0 in every other image, where each use folds away. The route's,
 * which the first entry also checks, is mvp-hartmain.c's own.
 */
#if defined(BE_MVP_RESTART_TEST_FAIL_WINDOW)
#define BE_MVP_RESTART_FLIP_WINDOW	BE_U64_C(1)
#else
#define BE_MVP_RESTART_FLIP_WINDOW	BE_U64_C(0)
#endif
#if defined(BE_MVP_RESTART_TEST_FAIL_PAGE)
#define BE_MVP_RESTART_FLIP_PAGE	BE_U64_C(1)
#else
#define BE_MVP_RESTART_FLIP_PAGE	BE_U64_C(0)
#endif
#if defined(BE_MVP_RESTART_TEST_FAIL_DESTINATION)
#define BE_MVP_RESTART_FLIP_DESTINATION	BE_U64_C(1)
#else
#define BE_MVP_RESTART_FLIP_DESTINATION	BE_U64_C(0)
#endif
#if defined(BE_MVP_RESTART_TEST_FAIL_PLACED)
#define BE_MVP_RESTART_FLIP_PLACED	BE_U64_C(1)
#else
#define BE_MVP_RESTART_FLIP_PLACED	BE_U64_C(0)
#endif
#if defined(BE_MVP_RESTART_TEST_FAIL_DIGEST)
#define BE_MVP_RESTART_FLIP_DIGEST	BE_U64_C(1)
#else
#define BE_MVP_RESTART_FLIP_DIGEST	BE_U64_C(0)
#endif
#if defined(BE_MVP_RESTART_TEST_FAIL_INTERRUPTS)
/* hvip's VSSIP: its check reads hvip's VS bits alone */
#define BE_MVP_RESTART_FLIP_INTERRUPTS	(BE_U64_C(1) << 2)
#else
#define BE_MVP_RESTART_FLIP_INTERRUPTS	BE_U64_C(0)
#endif
#if defined(BE_MVP_RESTART_TEST_FAIL_RESET)
#define BE_MVP_RESTART_FLIP_RESET	BE_U64_C(1)
#else
#define BE_MVP_RESTART_FLIP_RESET	BE_U64_C(0)
#endif
#if defined(BE_MVP_RESTART_TEST_FAIL_INSTALL)
#define BE_MVP_RESTART_FLIP_INSTALL	BE_U64_C(1)
#else
#define BE_MVP_RESTART_FLIP_INSTALL	BE_U64_C(0)
#endif
#if defined(BE_MVP_RESTART_TEST_FAIL_CONTROLS)
#define BE_MVP_RESTART_FLIP_CONTROLS	BE_U64_C(1)
#else
#define BE_MVP_RESTART_FLIP_CONTROLS	BE_U64_C(0)
#endif
#if defined(BE_MVP_RESTART_TEST_FAIL_POINT)
#define BE_MVP_RESTART_FLIP_POINT	BE_U64_C(1)
#else
#define BE_MVP_RESTART_FLIP_POINT	BE_U64_C(0)
#endif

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
 * @bound_bits: by sender, the bits of the binding from it to this VS
 *              domain, 0 where none (4.7)
 * @bound_restart: by sender, that binding's restart bit, 0 where none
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
	be_u64 bound_bits[BE_MVP_DOMAINS];
	be_u64 bound_restart[BE_MVP_DOMAINS];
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
	       __builtin_offsetof(struct be_mvp_restart_published,
				  bound_bits) == 0x70U &&
	       __builtin_offsetof(struct be_mvp_restart_published,
				  bound_restart) == 0x80U &&
	       sizeof(struct be_mvp_restart_published) == 0x90U,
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
 * the steps' checks, step by step, then the doorbell's route and its raise
 * (4.7); at step 17, each control that the tail checks, in that step's
 * order (sscratch, satp, stvec, sie, hstatus, hedeleg, hideleg, hie, hvip,
 * hcounteren, htimedelta, henvcfg, hgeie, hgatp, sstatus); the stop;
 * console input, which no VS domain of restart's images is granted; and
 * hip, step 13's sample at a restart (below). Step 9's are each word of
 * the reset's readback, in struct be_r3_hs_state's order.
 * be_mvp_detail_line() names them.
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
	BE_MVP_RESTART_RAISE,
	BE_MVP_RESTART_POINT,
	BE_MVP_RESTART_STOP = BE_MVP_RESTART_POINT + BE_MVP_RESTART_POINTS,
	BE_MVP_RESTART_INPUT,
	BE_MVP_RESTART_HIP,
	BE_MVP_RESTART_REGISTERS,
};

/*
 * The doorbell (4.7): the VS software interrupt's bit of hideleg, hie, and
 * hvip; and hideleg at every entry of restart's images, after the route.
 */
#define BE_MVP_RESTART_VSSI		(BE_U64_C(1) << 2)
#define BE_MVP_RESTART_HIDELEG		(BE_MVP_HIDELEG_VSTI | BE_MVP_RESTART_VSSI)

/*
 * Step 13's sample of hip at a restart (register hip): Sstc has VSTIP
 * follow a change of vstimecmp "eventually", and the restart changes it
 * (the earlier run's deadline has passed; step 10 sets STCE again; the
 * arm helper writes all ones, then samples hip at once). While the sample
 * is VSTIP alone, hip is read again, another read started only while
 * less than this many ticks of time have passed, 2.73 ms at 24 MHz, far
 * below the restart's own: the bound is on starting a read, not on the
 * clear that the last read sees, which may come after it. A VSTIP that
 * stays, or any other bit, fails the restart.
 */
#define BE_MVP_RESTART_VSTIP		(BE_U64_C(1) << 6)
#define BE_MVP_RESTART_VSTIP_TICKS	BE_MVP_C(0x10000)

/*
 * Step 7's files (register files): each file's even-numbered eip
 * registers, and as many eie, as the probe finds on the hart (mvp-trap.S,
 * be_mvp_arch_restart_words()), from 1 to this many, eip62's, the largest
 * file that the AIA allows; a count outside that range fails the restart,
 * its DETAIL the file's number and the count (0: the first register's
 * read trapped; all ones: another trap came).
 */
#define BE_MVP_RESTART_EI_MAX		32U

/*
 * The hart's private words (I15): written by its hart alone after the
 * barrier, and read by no other, at this offset of its hart page: the
 * first entry's reset readback, which step 9 of each restart compares with
 * its own, but for the four words that follow time and the earlier run
 * (sip, hip, hgeip, vsip), and hvip but for its VS bits
 * (%BE_MVP_HVIP_VS_BITS, mvp.h); and the word that step 8's
 * store-conditional names.
 */
#define BE_MVP_RESTART_PRIVATE_OFFSET		BE_MVP_C(0x800)
#define BE_MVP_RESTART_PENDING(word) \
	(BE_U64_C(1) << (__builtin_offsetof(struct be_r3_hs_state, word) / 8U))
#define BE_MVP_RESTART_RESET_PENDING \
	(BE_MVP_RESTART_PENDING(sip) | BE_MVP_RESTART_PENDING(hip) | \
	 BE_MVP_RESTART_PENDING(hgeip) | BE_MVP_RESTART_PENDING(vsip))
#define BE_MVP_RESTART_RESET_HVIP \
	(__builtin_offsetof(struct be_r3_hs_state, hvip) / 8U)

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

/*
 * The cut point's dump (4.14), in a test image with the stop alone: at
 * this offset of the hart page, after the private words. The CSRs are in
 * be_mvp_arch_restart_dump()'s order (mvp-trap.S): sstatus, sie, stvec,
 * sscratch, sepc, scause, stval, sip, satp, scounteren, senvcfg, stimecmp,
 * hstatus, hedeleg, hideleg, hie, hip, hvip, hcounteren, htimedelta,
 * henvcfg, hgeie, hgeip, hgatp, htval, htinst, vsstatus, vsie, vstvec,
 * vsscratch, vsepc, vscause, vstval, vsip, vsatp, and vstimecmp; then
 * hvien, hstateen0, sstateen0, and vsiselect. Each guest interrupt file 1
 * to 7 gives four words: eidelivery, eithreshold, its eip registers ORed,
 * and its eie registers ORed. The off copy's machines have neither those
 * four CSRs nor the files, and its dump holds
 * BE_MVP_RESTART_DUMP_ABSENT for each. The magic is written last.
 */
#define BE_MVP_RESTART_DUMP_OFFSET		BE_MVP_C(0xc00)
#define BE_MVP_RESTART_DUMP_CSRS		40U
#define BE_MVP_RESTART_DUMP_FILES		7U
#define BE_MVP_RESTART_DUMP_FILE_WORDS		4U
#define BE_MVP_RESTART_DUMP_MAGIC		BE_U64_C(0x7265737461727464)
#define BE_MVP_RESTART_DUMP_ABSENT		BE_U64_C(0xa5a5a5a5a5a5a5a5)

/**
 * struct be_mvp_restart_dump - the cut point's dump
 * @magic: %BE_MVP_RESTART_DUMP_MAGIC, written last
 * @csr: the CSRs, in the order above
 * @file: each guest interrupt file's four words
 */
struct be_mvp_restart_dump {
	be_u64 magic;
	be_u64 csr[BE_MVP_RESTART_DUMP_CSRS];
	be_u64 file[BE_MVP_RESTART_DUMP_FILES][BE_MVP_RESTART_DUMP_FILE_WORDS];
};

_Static_assert(__builtin_offsetof(struct be_mvp_restart_dump, csr) == 8U &&
	       __builtin_offsetof(struct be_mvp_restart_dump, file) == 0x148U &&
	       sizeof(struct be_mvp_restart_dump) == 0x228U &&
	       BE_MVP_RESTART_PRIVATE_OFFSET +
	       sizeof(struct be_mvp_restart_private) <=
	       BE_MVP_RESTART_DUMP_OFFSET &&
	       BE_MVP_RESTART_DUMP_OFFSET +
	       sizeof(struct be_mvp_restart_dump) <= BE_MVP_BLOCK_STATE_BYTES,
	       "the dump's places, which mvp-trap.S's helper writes and the "
	       "judge reads by number; after the private words, inside the "
	       "block's state page");

/*
 * A VS-domain hart's own state words, which the oracle reads at a run's end
 * (planning/mvp-m18-design.md, 5.3, row 16's witnesses, and rows 8 to 10's),
 * as the dump's place, from its hart page (the block's state page): its
 * phase and its failure's class (enum be_mvp_phase and enum be_mvp_class,
 * 32 bits each, one word), its run, and its pending bits. The judge
 * (tests/check-restart.py) takes them here.
 */
#define BE_MVP_RESTART_STATE_PHASE_OFFSET	BE_MVP_C(0xa0)
#define BE_MVP_RESTART_STATE_FAILURE_OFFSET	BE_MVP_C(0xa4)
#define BE_MVP_RESTART_STATE_RUN_OFFSET		BE_MVP_C(0x248)
#define BE_MVP_RESTART_STATE_BITS_OFFSET	BE_MVP_C(0x258)
_Static_assert(__builtin_offsetof(struct be_mvp_state_page, state.phase) ==
	       BE_MVP_RESTART_STATE_PHASE_OFFSET &&
	       sizeof(enum be_mvp_phase) == 4U &&
	       __builtin_offsetof(struct be_mvp_state_page, state.failure) ==
	       BE_MVP_RESTART_STATE_FAILURE_OFFSET &&
	       sizeof(enum be_mvp_class) == 4U &&
	       __builtin_offsetof(struct be_mvp_state_page, state.run) ==
	       BE_MVP_RESTART_STATE_RUN_OFFSET &&
	       __builtin_offsetof(struct be_mvp_state_page, state.bits) ==
	       BE_MVP_RESTART_STATE_BITS_OFFSET &&
	       BE_MVP_RESTART_STATE_BITS_OFFSET + sizeof(be_u64) <=
	       BE_MVP_RESTART_PRIVATE_OFFSET,
	       "the state words' places, which the judge reads by number");

/* The VS-domain role's copy of be_mvp_sha256() (mvp-sha256.h), which
 * restart's block of mvp/Makefile makes by renaming its functions. */
void be_mvp_vs_sha256(const be_u8 *data, be_u64 bytes, be_u8 *digest);

struct be_mvp_hart_page;

/**
 * be_mvp_restart - a VS domain's own restart (4.2, steps 2 to 19), on its
 *                  hart, once the hart has taken RESTART (step 1)
 * @page: the hart's own page
 *
 * The record's handoff (mvp-hartmain.c, wait_serve()) calls it, after the
 * inbound tail's release and the publication, when it finds the hart
 * restarting. It ends in the accepted tail, or in the hart's failure.
 */
void be_mvp_restart(struct be_mvp_hart_page *page) __attribute__((noreturn));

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

/**
 * be_mvp_restart_digest_word - a digest's first eight bytes, as one number
 *                              in their order, for a DETAIL (step 6)
 * @digest: the digest
 *
 * Return: the number, its first byte the most significant.
 */
static inline be_u64 be_mvp_restart_digest_word(const be_u8 *digest)
{
	be_u64 word = 0U;
	be_u32 index;

	for (index = 0U; index < 8U; ++index)
		word = (word << 8) | digest[index];
	return word;
}

/**
 * be_mvp_restart_reset_mismatch - step 9's readback against the first
 *                                 entry's
 * @first: the first entry's (struct be_mvp_restart_private)
 * @now: the restart's
 *
 * Return: the index, in struct be_r3_hs_state's word order, of the first
 *         word that differs, the four words of
 *         %BE_MVP_RESTART_RESET_PENDING set apart and hvip compared in its
 *         VS bits alone; else %BE_MVP_RESTART_RESETS.
 */
static inline be_u32
be_mvp_restart_reset_mismatch(const struct be_r3_hs_state *first,
			      const struct be_r3_hs_state *now)
{
	const be_u64 *a = (const be_u64 *)(const void *)first;
	const be_u64 *b = (const be_u64 *)(const void *)now;
	be_u32 index;

	for (index = 0U; index < BE_MVP_RESTART_RESETS; ++index) {
		be_u64 mask = index == BE_MVP_RESTART_RESET_HVIP ?
			      BE_MVP_HVIP_VS_BITS : ~BE_U64_C(0);

		if (((BE_MVP_RESTART_RESET_PENDING >> index) & 1U) == 0U &&
		    ((a[index] ^ b[index]) & mask) != 0U)
			return index;
	}
	return BE_MVP_RESTART_RESETS;
}

/**
 * be_mvp_restart_point_check - step 17's words, by the tail's rules for
 *                              restart's images (4.7)
 * @words: the words that be_mvp_exec_restart_point() read, in its order
 * @record: the saved frame's address, which sscratch must name
 * @vector: the trap vector's address, stvec's
 * @hedeleg: the armed hedeleg readback, which the tail requires again
 * @hgatp: the published hgatp
 * @wanted: set to what the first failing word's rule wants
 *
 * sscratch, satp, stvec, sie, hedeleg, hideleg, hcounteren, htimedelta,
 * henvcfg, hgeie, and hgatp are compared whole; hstatus under the tail's
 * resume mask; hie and hvip but for the bits that a resume admits (VSTIE
 * and VSSIE; VSSIP, the doorbell's); and sstatus's control bits but SPP,
 * which the tail sets from the frame, must be zero.
 *
 * Return: the index of the first word that fails its rule, else
 *         %BE_MVP_RESTART_POINTS.
 */
static inline be_u32 be_mvp_restart_point_check(const be_u64 *words,
						be_u64 record, be_u64 vector,
						be_u64 hedeleg, be_u64 hgatp,
						be_u64 *wanted)
{
	const be_u64 all = ~BE_U64_C(0);
	const be_u64 mask[BE_MVP_RESTART_POINTS] = {
		all, all, all, all, BE_MVP_HSTATUS_RESUME_MASK, all, all,
		~(BE_MVP_HIE_VSTIE | BE_MVP_RESTART_VSSI),
		BE_MVP_HVIP_VS_BITS & ~BE_MVP_RESTART_VSSI, all, all, all, all,
		all, BE_MVP_SSTATUS_CONTROL_MASK & ~BE_MVP_SSTATUS_SPP,
	};
	const be_u64 value[BE_MVP_RESTART_POINTS] = {
		record, 0U, vector, BE_MVP_SIE_DOMAIN,
		BE_MVP_HSTATUS_RESUME_CONTROLS, hedeleg, BE_MVP_RESTART_HIDELEG,
		0U, 0U, BE_MVP_HCOUNTEREN_TM, 0U, BE_MVP_HENVCFG_ARMED, 0U,
		hgatp, 0U,
	};
	be_u32 index;

	for (index = 0U; index < BE_MVP_RESTART_POINTS; ++index)
		if ((words[index] & mask[index]) != value[index]) {
			*wanted = value[index];
			return index;
		}
	return BE_MVP_RESTART_POINTS;
}

#endif
