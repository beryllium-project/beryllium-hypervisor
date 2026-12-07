# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
# be_mvp_dispatch (mvp-hartmain.c), gcc: the lines the litmus tests mirror, as
# objdump -d prints them (litmus.py --check-sequences).
# planning/mvp-m16-design.md, 4.14.
# M1 to M5: the serve, at the hart's tick
   102070602:	d18080e7          	jalr	-744(ra) # 102070316 <be_mvp_remap_serve>
# M5 P0: a DENIAL record that the guest's access posts after the step: its
#   bytes; fence w,w; the head
   102070688:	f4e080e7          	jalr	-178(ra) # 1020715d2 <be_mvp_post_denial>
   102070694:	536080e7          	jalr	1334(ra) # 102008bc6 <be_mvp_exec_fence_w_w>
   1020706a0:	27a080e7          	jalr	634(ra) # 102008916 <be_mvp_ring_publish>
