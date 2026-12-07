# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
# be_mvp_dispatch (mvp-hartmain.c), clang: the lines the litmus tests mirror,
# as objdump -d prints them (litmus.py --check-sequences).
# planning/mvp-m16-design.md, 4.14.
# M1 to M5: the serve, at the hart's tick
   1020704ac:	c32080e7          	jalr	-974(ra) # 1020700da <be_mvp_remap_serve>
# M5 P0: a DENIAL record that the guest's access posts after the step: its
#   bytes; fence w,w; the head
   10207030e:	4be080e7          	jalr	1214(ra) # 1020717c8 <be_mvp_post_denial>
   10207031a:	82e080e7          	jalr	-2002(ra) # 102008b44 <be_mvp_exec_fence_w_w>
   102070324:	540080e7          	jalr	1344(ra) # 102008860 <be_mvp_ring_publish>
