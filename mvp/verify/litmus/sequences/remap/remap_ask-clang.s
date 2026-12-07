# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
# remap_ask (mvp-runtime.c), clang: the lines the litmus tests mirror, as
# objdump -d prints them (litmus.py --check-sequences).
# planning/mvp-m16-design.md, 4.14.
# M1 P0; M3 and M4 P1: the request's state; fence w,w; its change number; fence
#   w,w
   102069d48:	01443023          	sd	s4,0(s0)
   102069d50:	df8080e7          	jalr	-520(ra) # 102008b44 <be_mvp_exec_fence_w_w>
   102069d54:	01543423          	sd	s5,8(s0)
   102069d5c:	dec080e7          	jalr	-532(ra) # 102008b44 <be_mvp_exec_fence_w_w>
