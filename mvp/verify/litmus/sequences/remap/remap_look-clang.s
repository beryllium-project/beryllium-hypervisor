# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
# remap_look (mvp-runtime.c), clang: the lines the litmus tests mirror, as
# objdump -d prints them (litmus.py --check-sequences).
# planning/mvp-m16-design.md, 4.14.
# M2 P1; M3 and M4 P1; M5 P1: the record's change number; the branch to the
#   return where it is not the awaited one; fence rw,rw; the record's state,
#   hgatp, and ring position; the take; then the advance, which asks for the
#   next step
   102069994:	6c8c                	ld	a1,24(s1)
   102069998:	02a59763          	bne	a1,a0,1020699c6 <remap_look+0x6e>
   1020699a0:	1d4080e7          	jalr	468(ra) # 102008b70 <be_mvp_exec_fence_rw_rw>
   1020699a4:	608c                	ld	a1,0(s1)
   1020699a6:	6490                	ld	a2,8(s1)
   1020699a8:	6894                	ld	a3,16(s1)
   1020699b2:	144080e7          	jalr	324(ra) # 102069af2 <remap_take>
   1020699c2:	2a630067          	jr	678(t1) # 102069c64 <remap_advance>
