# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
# be_r3_arch_install_management (privileged.S), clang: the lines the litmus
# tests mirror, as objdump -d prints them (litmus.py --check-sequences).
# planning/mvp-m16-design.md, 4.14.
# M3 and M4: the install: the write of hgatp, the fence of every G-stage
#   translation, the readback
   10200a000:	68051073          	csrw	hgatp,a0
   10200a004:	62000073          	hfence.gvma
   10200a008:	68002573          	csrr	a0,hgatp
