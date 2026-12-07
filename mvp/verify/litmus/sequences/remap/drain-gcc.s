# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
# drain (mvp-runtime.c), gcc: the lines the litmus tests mirror, as objdump -d
# prints them (litmus.py --check-sequences). planning/mvp-m16-design.md, 4.14.
# M5 P1, a visit of a ring (and M2 P1's look, in a visit): the acquire; fence
#   r,r; the look; the change of hart 0's rights; the take
   102069c60:	cde080e7          	jalr	-802(ra) # 10200893a <be_mvp_ring_acquire>
   102069c82:	f50080e7          	jalr	-176(ra) # 102008bce <be_mvp_exec_fence_r_r>
   102069c8a:	cae080e7          	jalr	-850(ra) # 102069934 <remap_look>
   102069c94:	820080e7          	jalr	-2016(ra) # 1020694b0 <remap_rights>
   102069ca6:	ce4080e7          	jalr	-796(ra) # 102008986 <be_mvp_ring_take>
