# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
# be_mvp_exec_fence_w_w (mvp-executor.c), clang: the lines the litmus tests
# mirror, as objdump -d prints them (litmus.py --check-sequences).
# planning/mvp-m16-design.md, 4.14.
# The executor's tail call of be_mvp_arch_fence_w_w
   102008b44:	00000317          	auipc	t1,0x0
   102008b48:	94c30067          	jr	-1716(t1) # 102008490 <be_mvp_arch_fence_w_w>
