# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
# be_mvp_arch_fence_w_w (mvp-trap.S), clang: the lines the litmus tests mirror,
# as objdump -d prints them (litmus.py --check-sequences).
# planning/mvp-m16-design.md, 4.14.
# M1, M3, M4, M5: the fence w,w that each call reaches
   102008490:	0110000f          	fence	w,w
