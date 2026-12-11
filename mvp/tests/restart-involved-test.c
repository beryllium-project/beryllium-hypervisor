// SPDX-License-Identifier: GPL-3.0-only
/*
 * Copyright (C) 2026 James Morris <jmorris@namei.org>
 *
 * Purpose: restart's host test, restart-test.c, built with the switches of
 *          row 10's test image (planning/mvp-m18-design.md, 5.3): a VS
 *          domain's own reboot decided once as if it were not involved, so
 *          that hart 0's guard, which no request reaches otherwise, is
 *          reached by the protocol's own steps, and answers the order
 *          pending on it invalid state, its target restarting. Every other
 *          case and count is that of the build without the switches.
 * Trust:   host evidence only.
 * Scope:   restart's monitors (BE_MVP_RESTART), row 10's test image's
 *          switches (BE_MVP_RESTART_TEST_SKIP_INVOLVED with
 *          BE_MVP_RESTART_TEST_ORDER_HOLD).
 */
#if !defined(BE_MVP_RESTART_TEST_SKIP_INVOLVED) || \
	!defined(BE_MVP_RESTART_TEST_ORDER_HOLD)
#error "restart-involved-test.c is restart-test.c built with row 10's switches"
#endif

#include "restart-test.c"
