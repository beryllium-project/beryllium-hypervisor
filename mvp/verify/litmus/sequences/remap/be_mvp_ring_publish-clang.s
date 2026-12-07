# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
# be_mvp_ring_publish (mvp-ring.c), clang: the lines the litmus tests mirror,
# as objdump -d prints them (litmus.py --check-sequences).
# planning/mvp-m16-design.md, 4.14.
# M5 P0: the head's store
   102008874:	e214                	sd	a3,0(a2)
