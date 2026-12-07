# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
# control_loop (mvp-runtime.c), clang: the lines the litmus tests mirror, as
# objdump -d prints them (litmus.py --check-sequences).
# planning/mvp-m16-design.md, 4.14.
# The schedule, at each of hart 0's ticks: the look, where a step is awaited
#   (M2 P1; M3 and M4 P1); the ask of a change's first step, at its tick (M1
#   P0; M3 and M4 P1)
   102069330:	62c080e7          	jalr	1580(ra) # 102069958 <remap_look>
   102069352:	9a2080e7          	jalr	-1630(ra) # 102069cf0 <remap_ask>
