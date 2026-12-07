# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
# be_mvp_arch_fence_rw_rw (mvp-trap.S), clang: the lines the litmus tests
# mirror, as objdump -d prints them (litmus.py --check-sequences).
# planning/mvp-m16-design.md, 4.14.
# M1 to M4: the fence rw,rw that each wide fence's call reaches
   102008630:	0330000f          	fence	rw,rw
