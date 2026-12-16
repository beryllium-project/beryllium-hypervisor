/* SPDX-License-Identifier: GPL-3.0-only */
/*
 * Copyright (C) 2026 James Morris <jmorris@namei.org>
 *
 * Purpose: the management path's test images (mvp/README.md, item 191):
 *          a VS-domain hart's management call whose wait takes its own
 *          answer and a peer's order in one pass. Each switch
 *          BE_MVP_MGMT_TEST_<NAME> is a cut point or a defect, compiled
 *          into such a test image alone: ORDER_QUEUE, hart 0 keeps the
 *          first management request that it takes from either VS domain
 *          until it takes the other's, then steps VS domain 1's request,
 *          then VS domain 0's, and publishes what the two posted to VS
 *          domain 1's inbound ring once, after both (mvp-runtime.c); and
 *          NOPARK, the park at the wait's end left out (mvp-hartmain.c),
 *          ORDER_QUEUE's control.
 * Trust:   test code's switches: compiled into those test images
 *          (BE_MVP_MGMT_TEST) alone, which no accepted image is.
 * Scope:   the test images of a scenario that accepts the management
 *          extension and is not restart's, io-service's, or remap's, nor
 *          a hostile, CHERI, or probe image; mvp-runtime.c includes it in
 *          such an image alone, and refuses the switches in every other.
 */

#ifndef BE_MVP_MGMT_TEST_H
#define BE_MVP_MGMT_TEST_H

#include "mvp-platform.h"

#if !defined(BE_MVP_MGMT_TEST)
#error "mvp-mgmt-test.h is the management path's test images' alone"
#endif
#if !BE_MVP_RUN_ACCEPT_MGMT
#error "a management test image accepts the management extension"
#endif
#if defined(BE_MVP_RESTART) || defined(BE_MVP_IO_SERVICE) || \
	defined(BE_MVP_REMAP)
#error "a management test image is not restart's, io-service's, or remap's"
#endif
#if defined(BE_MVP_BREACH) || defined(BE_MVP_CHERI) || \
	defined(BE_MVP_PROBE_IMAGE)
#error "a management test image is no hostile, CHERI, or probe image"
#endif

/*
 * The image's mask: one bit for each switch, bit 0 ORDER_QUEUE and bit 1
 * NOPARK, which the image carries as be_mvp_mgmt_test (mvp-runtime.c).
 * Every unit of a test image takes the same flags, so a mask that is not
 * its image's switches does not build.
 */
#if !defined(BE_MVP_MGMT_TEST_MASK)
#error "a management test image has its mask"
#elif BE_MVP_MGMT_TEST_MASK != ( \
	(defined(BE_MVP_MGMT_TEST_ORDER_QUEUE) << 0) | \
	(defined(BE_MVP_MGMT_TEST_NOPARK) << 1))
#error "a management test image's switches are its mask's bits"
#endif
#if defined(BE_MVP_MGMT_TEST_NOPARK) && \
	!defined(BE_MVP_MGMT_TEST_ORDER_QUEUE)
#error "the park left out is the queued requests' control"
#endif

#endif
