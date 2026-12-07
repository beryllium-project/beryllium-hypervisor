# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
# remap_advance (mvp-runtime.c), clang: the lines the litmus tests mirror, as
# objdump -d prints them (litmus.py --check-sequences).
# planning/mvp-m16-design.md, 4.14.
# M3 and M4 P1: the next step's request, asked in the look's call
   102069c92:	06230067          	jr	98(t1) # 102069cf0 <remap_ask>
