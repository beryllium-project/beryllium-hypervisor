# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
# be_mvp_remap_serve (mvp-hartmain.c), clang: the lines the litmus tests
# mirror, as objdump -d prints them (litmus.py --check-sequences).
# planning/mvp-m16-design.md, 4.14.
# M1 P1; M3 and M4 P2, the gaining hart: the request's change number; the
#   branch on it against the number last served, past the step where they are
#   equal; fence rw,rw; the request's state
   102070116:	00843b03          	ld	s6,8(s0)
   10207011e:	00ab1c63          	bne	s6,a0,102070136 <be_mvp_remap_serve+0x5c>
   10207013a:	a3a080e7          	jalr	-1478(ra) # 102008b70 <be_mvp_exec_fence_rw_rw>
   10207013e:	6000                	ld	s0,0(s0)
# M3 and M4: the install, between the step's two wide fences
   102070164:	aa6080e7          	jalr	-1370(ra) # 102071c06 <be_mvp_exec_install_hgatp>
# M2 P0; M3 and M4 P0, the losing hart; M5 P0: the record's state, hgatp, and
#   ring position; fence rw,rw; its change number; fence w,w
   102070180:	008ab023          	sd	s0,0(s5)
   102070184:	00eab423          	sd	a4,8(s5)
   102070194:	00aab823          	sd	a0,16(s5)
   10207019c:	9d8080e7          	jalr	-1576(ra) # 102008b70 <be_mvp_exec_fence_rw_rw>
   1020701a0:	016abc23          	sd	s6,24(s5)
   1020701ba:	98e30067          	jr	-1650(t1) # 102008b44 <be_mvp_exec_fence_w_w>
