# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
# remap_look (mvp-runtime.c), gcc: the lines the litmus tests mirror, as
# objdump -d prints them (litmus.py --check-sequences).
# planning/mvp-m16-design.md, 4.14.
# M2 P1; M3 and M4 P1; M5 P1: the record's change number; the branch to the
#   return where it is not the awaited one; fence rw,rw; the record's state,
#   hgatp, and ring position; the take; then the advance, which asks for the
#   next step
   10206996e:	6c14                	ld	a3,24(s0)
   102069974:	02f69663          	bne	a3,a5,1020699a0 <remap_look+0x6c>
   10206997c:	27a080e7          	jalr	634(ra) # 102008bf2 <be_mvp_exec_fence_rw_rw>
   102069980:	600c                	ld	a1,0(s0)
   102069984:	6410                	ld	a2,8(s0)
   102069986:	6814                	ld	a3,16(s0)
   10206998c:	be6080e7          	jalr	-1050(ra) # 10206956e <remap_take>
   10206999c:	f5630067          	jr	-170(t1) # 1020698ee <remap_advance>
