# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
# be_mvp_exec_fence_r_r (mvp-executor.c), gcc: the lines the litmus tests
# mirror, as objdump -d prints them (litmus.py --check-sequences).
# planning/mvp-m16-design.md, 4.14.
# The executor's tail call of be_mvp_arch_fence_r_r
   102008bce:	00000317          	auipc	t1,0x0
   102008bd2:	8f630067          	jr	-1802(t1) # 1020084c4 <be_mvp_arch_fence_r_r>
