# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
# be_mvp_exec_fence_rw_rw (mvp-executor.c), clang: the lines the litmus tests
# mirror, as objdump -d prints them (litmus.py --check-sequences).
# planning/mvp-m16-design.md, 4.14.
# The executor's tail call of be_mvp_arch_fence_rw_rw
   102008b70:	00000317          	auipc	t1,0x0
   102008b74:	ac030067          	jr	-1344(t1) # 102008630 <be_mvp_arch_fence_rw_rw>
