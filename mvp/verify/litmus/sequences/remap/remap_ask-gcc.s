# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
# remap_ask (mvp-runtime.c), gcc: the lines the litmus tests mirror, as objdump
# -d prints them (litmus.py --check-sequences). planning/mvp-m16-design.md,
# 4.14.
# M1 P0; M3 and M4 P1: the request's state; fence w,w; its change number; fence
#   w,w
   102069828:	01493023          	sd	s4,0(s2)
   102069830:	39a080e7          	jalr	922(ra) # 102008bc6 <be_mvp_exec_fence_w_w>
   102069834:	01393423          	sd	s3,8(s2)
   10206983c:	38e080e7          	jalr	910(ra) # 102008bc6 <be_mvp_exec_fence_w_w>
