# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
# control_loop (mvp-runtime.c), gcc: the lines the litmus tests mirror, as
# objdump -d prints them (litmus.py --check-sequences).
# planning/mvp-m16-design.md, 4.14.
# The schedule, at each of hart 0's ticks: the look, where a step is awaited
#   (M2 P1; M3 and M4 P1); the ask of a change's first step, at its tick (M1
#   P0; M3 and M4 P1)
   10206a2f0:	648080e7          	jalr	1608(ra) # 102069934 <remap_look>
   10206a328:	4ae080e7          	jalr	1198(ra) # 1020697d2 <remap_ask>
