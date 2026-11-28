// SPDX-License-Identifier: GPL-3.0-only
/*
 * Copyright (C) 2026 James Morris <jmorris@namei.org>
 *
 * Purpose: the G-stage host test, gstage-test.c, built with io-service's
 *          define (planning/mvp-m15-design.md, section 8, item 3: the
 *          walker's rules for every root but the owner's stay as they are),
 *          so that its cases and counts are those of the build without it.
 * Trust:   host evidence only.
 * Scope:   io-service's monitors (BE_MVP_IO_SERVICE).
 */
#if !defined(BE_MVP_IO_SERVICE)
#error "gstage-io-test.c is gstage-test.c built with BE_MVP_IO_SERVICE"
#endif

#include "gstage-test.c"
