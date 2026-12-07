# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
# be_mvp_exec_install_hgatp (mvp-executor.c), gcc: the lines the litmus tests
# mirror, as objdump -d prints them (litmus.py --check-sequences).
# planning/mvp-m16-design.md, 4.14.
# M3 and M4: the executor's tail call of the install
   102071986:	fff98317          	auipc	t1,0xfff98
   10207198a:	67a30067          	jr	1658(t1) # 10200a000 <be_r3_arch_install_management>
