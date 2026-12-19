// SPDX-License-Identifier: GPL-3.0-only
/*
 * Copyright (C) 2026 James Morris <jmorris@namei.org>
 *
 * Purpose: the SBI core's host test, sbi-test.c, built with
 *          BE_MVP_MGMT_HOLD, as every image whose run accepts a management
 *          call builds its SBI core (RELEASE.md's S-06): a PAUSE or a
 *          TERMINATE that meets a VS-domain hart's wait for the answer to
 *          its own request is held, and carried out once the answer is
 *          taken. Every other case is the plain build's, but that one,
 *          which the plain build refuses.
 * Trust:   host evidence only.
 * Scope:   the SBI core of anchor's and io-service's monitors and of the
 *          CHERI-aware monitor's anchor; restart's, built with
 *          BE_MVP_RESTART too, is restart-test.c's (mvp/Makefile).
 */
#if !defined(BE_MVP_MGMT_HOLD)
#error "sbi-hold-test.c is sbi-test.c built with BE_MVP_MGMT_HOLD"
#endif

#include "sbi-test.c"
