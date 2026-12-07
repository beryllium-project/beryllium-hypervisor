# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
# be_mvp_remap_serve (mvp-hartmain.c), gcc: the lines the litmus tests mirror,
# as objdump -d prints them (litmus.py --check-sequences).
# planning/mvp-m16-design.md, 4.14.
# M1 P1; M3 and M4 P2, the gaining hart: the request's change number; the
#   branch on it against the number last served, past the step where they are
#   equal; fence rw,rw; the request's state
   102070354:	0089ba83          	ld	s5,8(s3)
   10207035c:	0d578163          	beq	a5,s5,10207041e <be_mvp_remap_serve+0x108>
   10207036a:	88c080e7          	jalr	-1908(ra) # 102008bf2 <be_mvp_exec_fence_rw_rw>
   102070372:	0009b983          	ld	s3,0(s3)
# M3 and M4: the install, between the step's two wide fences
   102070398:	5f2080e7          	jalr	1522(ra) # 102071986 <be_mvp_exec_install_hgatp>
# M2 P0; M3 and M4 P0, the losing hart; M5 P0: the record's state, hgatp, and
#   ring position; fence rw,rw; its change number; fence w,w
   1020703e0:	01393023          	sd	s3,0(s2)
   1020703e4:	00d93423          	sd	a3,8(s2)
   1020703f4:	00a93823          	sd	a0,16(s2)
   1020703fc:	7fa080e7          	jalr	2042(ra) # 102008bf2 <be_mvp_exec_fence_rw_rw>
   102070402:	01593c23          	sd	s5,24(s2)
   10207041a:	7b030067          	jr	1968(t1) # 102008bc6 <be_mvp_exec_fence_w_w>
