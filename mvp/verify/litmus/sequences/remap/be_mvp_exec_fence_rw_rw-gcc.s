# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
# be_mvp_exec_fence_rw_rw (mvp-executor.c), gcc: the lines the litmus tests
# mirror, as objdump -d prints them (litmus.py --check-sequences).
# planning/mvp-m16-design.md, 4.14.
# The executor's tail call of be_mvp_arch_fence_rw_rw
   102008bf2:	00000317          	auipc	t1,0x0
   102008bf6:	a6a30067          	jr	-1430(t1) # 10200865c <be_mvp_arch_fence_rw_rw>
