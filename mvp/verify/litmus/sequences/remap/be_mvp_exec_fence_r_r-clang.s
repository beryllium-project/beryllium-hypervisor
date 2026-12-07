# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
# be_mvp_exec_fence_r_r (mvp-executor.c), clang: the lines the litmus tests
# mirror, as objdump -d prints them (litmus.py --check-sequences).
# planning/mvp-m16-design.md, 4.14.
# The executor's tail call of be_mvp_arch_fence_r_r
   102008b4c:	00000317          	auipc	t1,0x0
   102008b50:	94c30067          	jr	-1716(t1) # 102008498 <be_mvp_arch_fence_r_r>
