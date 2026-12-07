# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
# drain (mvp-runtime.c), clang: the lines the litmus tests mirror, as objdump
# -d prints them (litmus.py --check-sequences). planning/mvp-m16-design.md,
# 4.14.
# M5 P1, a visit of a ring (and M2 P1's look, in a visit): the acquire; fence
#   r,r; the look; the change of hart 0's rights; the take
   1020695da:	2ac080e7          	jalr	684(ra) # 102008882 <be_mvp_ring_acquire>
   1020695e6:	56a080e7          	jalr	1386(ra) # 102008b4c <be_mvp_exec_fence_r_r>
   1020695ee:	36e080e7          	jalr	878(ra) # 102069958 <remap_look>
   1020695f8:	3dc080e7          	jalr	988(ra) # 1020699d0 <remap_rights>
   102069604:	2c6080e7          	jalr	710(ra) # 1020088c6 <be_mvp_ring_take>
