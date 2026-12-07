# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
# be_mvp_arch_fence_r_r (mvp-trap.S), clang: the lines the litmus tests mirror,
# as objdump -d prints them (litmus.py --check-sequences).
# planning/mvp-m16-design.md, 4.14.
# M5 P1: the fence r,r that the visit's call reaches
   102008498:	0220000f          	fence	r,r
