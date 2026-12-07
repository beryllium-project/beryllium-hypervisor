# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
# be_mvp_ring_acquire (mvp-ring.c), clang: the lines the litmus tests mirror,
# as objdump -d prints them (litmus.py --check-sequences).
# planning/mvp-m16-design.md, 4.14.
# M5 P1: the head's load
   102008892:	618c                	ld	a1,0(a1)
