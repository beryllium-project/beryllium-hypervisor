# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
# remap_advance (mvp-runtime.c), gcc: the lines the litmus tests mirror, as
# objdump -d prints them (litmus.py --check-sequences).
# planning/mvp-m16-design.md, 4.14.
# M3 and M4 P1: the next step's request, asked in the look's call
   102069922:	eb430067          	jr	-332(t1) # 1020697d2 <remap_ask>
