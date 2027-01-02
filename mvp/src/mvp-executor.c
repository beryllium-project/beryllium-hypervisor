// SPDX-License-Identifier: GPL-3.0-only
/*
 * Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
 *
 * Purpose: the MVP's executor (mvp-executor.h; planning/mvp-m6-plan.md,
 *          D-5): one function per privileged effect, each calling one
 *          assembly helper or one accepted ported helper; and
 *          be_mvp_fw_call, the MVP's one HS-to-M call beyond the accepted
 *          platform helpers', moved here from hart 0's runtime unchanged.
 * Trust:   no decision: each function passes its arguments through and
 *          returns its helper's result. The injection's function is built
 *          only into an image that accepts denials, the raw hgatp
 *          switch's only into the two VMID probe images, the domain
 *          commit extension's two only into a boundary-on image (M11-7),
 *          and the hostile-monitor hook's four only into a breach image
 *          (M11-7), and the device fence and the owner's VGEIN write and
 *          guest interrupt file access only into io-service's image
 *          (M15), each the one caller of its helper, whose prototype is
 *          here alone; so each image links the helper calls it linked
 *          before.
 * Scope:   the MVP line, built for each monitor with its scenario and
 *          variant, as hart 0's and the domain harts' runtimes are.
 */
#include "mvp-executor.h"

#include "mvp-sbi.h"
#include "r0-sbi.h"
#if defined(BE_MVP_PROBE_IMAGE)
#include "mvp-probe.h"
#endif
#if defined(BE_MVP_BOUNDARY)
#include "mvp-boundary.h"
#endif
#if defined(BE_MVP_BREACH)
void be_mvp_breach_arch_enter(struct be_mvp_breach_saved *saved,
			      be_u64 frame);
void be_mvp_breach_arch_translate(be_u64 satp, be_u64 hgatp, be_u64 vsatp);
void be_mvp_breach_arch_attempt(const struct be_mvp_breach_attempt *row,
				struct be_mvp_breach_slot *slot, be_u64 frame);
void be_mvp_breach_arch_leave(const struct be_mvp_breach_saved *saved);
#endif
#if defined(BE_MVP_IO_SERVICE)
void be_mvp_arch_fence_w_o(void);
be_u64 be_mvp_arch_unit_vgein(void);
be_u64 be_mvp_arch_unit_file(be_u64 select, be_u64 set, be_u64 clear);
void be_mvp_arch_unit_route(be_u64 *readback);
void be_mvp_arch_fence_io(void);
#if defined(BE_MVP_IO_TEST)
void be_mvp_arch_io_test_arm(be_u64 guest);
void be_mvp_arch_io_test_arm_boot(void);
#if defined(BE_MVP_IO_TEST_MONFILE)
void be_mvp_arch_io_test_seie(void);
be_u64 be_mvp_arch_io_test_claim(void);
#endif
#if defined(BE_MVP_IO_TEST_RX_STOP) || defined(BE_MVP_IO_TEST_HELD_RX)
void be_mvp_arch_io_test_rx(void);
#endif
#endif
#endif

long be_mvp_fw_call(be_u64 eid, be_u64 fid, be_u64 argument0,
		    be_u64 argument1, be_u64 argument2, be_u64 *value)
{
	struct be_r3_sbi_return result = { BE_R0_SBI_ERR_FAILED, 0U };

	be_r3_arch_sbi_call(&result, eid, fid, argument0, argument1,
			    argument2);
	*value = result.value;
	return result.error;
}

long be_mvp_exec_sbi_version(be_u64 *version)
{
	return be_r3_platform_get_spec_version(version);
}

long be_mvp_exec_sbi_probe(be_u64 eid, be_u64 *value)
{
	return be_r3_platform_probe_extension(eid, value);
}

long be_mvp_exec_hart_start(be_u64 hart, be_u64 entry, be_u64 opaque)
{
	be_u64 value;

	return be_mvp_fw_call(BE_MVP_FW_EID_HSM, BE_MVP_FW_HSM_HART_START,
			      hart, entry, opaque, &value);
}

long be_mvp_exec_hart_status(be_u64 hart, be_u64 *status)
{
	return be_mvp_fw_call(BE_MVP_FW_EID_HSM,
			      BE_MVP_FW_HSM_HART_GET_STATUS, hart, 0U, 0U,
			      status);
}

/* OFF is a switch of remap's test images alone (mvp-remap.h's mask), which
 * this file does not include: an image that is not one does not build. */
#if defined(BE_MVP_REMAP_TEST_OFF) && \
	(!defined(BE_MVP_REMAP) || !defined(BE_MVP_REMAP_TEST))
#error "BE_MVP_REMAP_TEST_OFF is a switch of remap's test images alone"
#endif
#if defined(BE_MVP_BOUNDARY)
#if !defined(BE_MVP_IO_TEST_OFF) && !defined(BE_MVP_REMAP_TEST_OFF)
long be_mvp_exec_confine(void)
{
	be_u64 value;

	return be_mvp_fw_call(BE_MVP_BOUNDARY_EID, BE_MVP_BOUNDARY_FID_CONFINE,
			      0U, 0U, 0U, &value);
}
#endif

long be_mvp_exec_boundary_identity(be_u64 index, be_u64 *word)
{
	return be_mvp_fw_call(BE_MVP_BOUNDARY_EID,
			      BE_MVP_BOUNDARY_FID_IDENTITY, index, 0U, 0U,
			      word);
}
#endif

#if defined(BE_MVP_PROBE_IMAGE)
long be_mvp_exec_send_ipi(be_u64 mask, be_u64 base)
{
	be_u64 value;

	return be_mvp_fw_call(BE_MVP_FW_EID_IPI, BE_MVP_FW_IPI_SEND_IPI, mask,
			      base, 0U, &value);
}
#endif

enum be_r3_error be_mvp_exec_console_write(const char *text, be_u64 length)
{
	return be_r3_platform_write(text, length);
}

long be_mvp_exec_console_read(be_u8 *buffer, be_u64 bytes, be_u64 *read)
{
	return be_mvp_fw_call(BE_R0_SBI_EID_DBCN, BE_MVP_FW_DBCN_READ, bytes,
			      (be_u64)(unsigned long)buffer, 0U, read);
}

long be_mvp_exec_dbcn_write(be_u64 bytes, be_u64 address, be_u64 *written)
{
	return be_mvp_fw_call(BE_R0_SBI_EID_DBCN, BE_R0_SBI_DBCN_FID_WRITE,
			      bytes, address, 0U, written);
}

enum be_r3_error be_mvp_exec_system_reset(void)
{
	return be_r3_platform_reset();
}

void be_mvp_exec_reset_hs_state(be_u64 trap_vector,
				struct be_r3_hs_state *state)
{
	be_r3_arch_reset_state(trap_vector, state);
}

be_u64 be_mvp_exec_install_hgatp(be_u64 hgatp)
{
	return be_r3_arch_install_management(hgatp);
}

be_u64 be_mvp_exec_arm_stce(void)
{
	return be_mvp_arch_arm_stce();
}

void be_mvp_exec_arm_controls(struct be_mvp_controls *controls,
			      be_u64 trusted_top, const be_u64 *vcsr,
			      be_u64 *readback)
{
	be_mvp_arch_arm_controls(controls, trusted_top, vcsr, readback);
}

be_u64 be_mvp_exec_arm_budget(be_u64 deadline, be_u64 trusted_top)
{
	return be_mvp_arch_arm_budget(deadline, trusted_top);
}

void be_mvp_exec_set_timer(be_u64 deadline)
{
	be_mvp_arch_set_timer(deadline);
}

#if !defined(BE_MVP_PROBE_IMAGE)
be_u64 be_mvp_exec_rearm_tick(void)
{
	return be_mvp_arch_rearm_tick();
}
#endif

#if BE_MVP_RUN_ACCEPT_DENIAL
void be_mvp_exec_inject(be_u64 vscause, be_u64 vstval, be_u64 vsepc,
			be_u64 vsstatus, be_u64 *readback)
{
	be_mvp_arch_inject(vscause, vstval, vsepc, vsstatus, readback);
}
#endif

be_u64 be_mvp_exec_clear_ssip(void)
{
	return be_mvp_arch_clear_ssip();
}

be_u64 be_mvp_exec_read_time(void)
{
	return be_mvp_arch_read_time();
}

#if defined(BE_MVP_PROBE_IMAGE)
#if BE_MVP_PROBE_IMAGE != BE_MVP_PROBE_PLATFORM
be_u64 be_mvp_exec_switch_hgatp(be_u64 hgatp)
{
	return be_mvp_probe_arch_switch_hgatp(hgatp);
}
#endif
#endif

void be_mvp_exec_fence_w_w(void)
{
	be_mvp_arch_fence_w_w();
}

void be_mvp_exec_fence_r_r(void)
{
	be_mvp_arch_fence_r_r();
}

void be_mvp_exec_fence_r_w(void)
{
	be_mvp_arch_fence_r_w();
}

void be_mvp_exec_fence_rw_rw(void)
{
	be_mvp_arch_fence_rw_rw();
}

void be_mvp_exec_fence_i(void)
{
	be_mvp_arch_fence_i();
}

#if defined(BE_MVP_IO_SERVICE)
void be_mvp_exec_fence_w_o(void)
{
	be_mvp_arch_fence_w_o();
}

be_u64 be_mvp_exec_unit_vgein(void)
{
	return be_mvp_arch_unit_vgein();
}

be_u64 be_mvp_exec_unit_file(be_u64 select, be_u64 set, be_u64 clear)
{
	return be_mvp_arch_unit_file(select, set, clear);
}

void be_mvp_exec_unit_route(be_u64 *readback)
{
	be_mvp_arch_unit_route(readback);
}

void be_mvp_exec_fence_io(void)
{
	be_mvp_arch_fence_io();
}

#if defined(BE_MVP_IO_TEST)
void be_mvp_exec_io_test_arm(be_u64 guest)
{
	be_mvp_arch_io_test_arm(guest);
}

void be_mvp_exec_io_test_arm_boot(void)
{
	be_mvp_arch_io_test_arm_boot();
}

#if defined(BE_MVP_IO_TEST_MONFILE)
void be_mvp_exec_io_test_seie(void)
{
	be_mvp_arch_io_test_seie();
}

be_u64 be_mvp_exec_io_test_claim(void)
{
	return be_mvp_arch_io_test_claim();
}
#endif
#if defined(BE_MVP_IO_TEST_RX_STOP) || defined(BE_MVP_IO_TEST_HELD_RX)
void be_mvp_exec_io_test_rx(void)
{
	be_mvp_arch_io_test_rx();
}
#endif
#endif
#endif

be_u64 be_mvp_exec_wait(be_u64 pending)
{
	return be_mvp_arch_wait(pending);
}

void be_mvp_exec_park(void)
{
	be_mvp_arch_park();
}

void be_mvp_exec_resume(struct be_mvp_exit *record, be_u64 expected_hgatp,
			be_u64 expected_hedeleg)
{
	be_mvp_arch_resume(record, expected_hgatp, expected_hedeleg);
}

void be_mvp_exec_halt(void)
{
	be_r3_arch_halt();
}

#if defined(BE_MVP_BREACH)
/* In the control role (M11-8), in the hook's own section (mvp-breach.h). */
BE_MVP_BREACH_TEXT
void be_mvp_exec_breach_enter(struct be_mvp_breach_saved *saved,
			      be_u64 frame)
{
	be_mvp_breach_arch_enter(saved, frame);
}

BE_MVP_BREACH_TEXT
void be_mvp_exec_breach_translate(be_u64 satp, be_u64 hgatp, be_u64 vsatp)
{
	be_mvp_breach_arch_translate(satp, hgatp, vsatp);
}

BE_MVP_BREACH_TEXT
void be_mvp_exec_breach_attempt(const struct be_mvp_breach_attempt *row,
				struct be_mvp_breach_slot *slot, be_u64 frame)
{
	be_mvp_breach_arch_attempt(row, slot, frame);
}

BE_MVP_BREACH_TEXT
void be_mvp_exec_breach_leave(const struct be_mvp_breach_saved *saved)
{
	be_mvp_breach_arch_leave(saved);
}
#endif
#if defined(BE_MVP_REMAP_TEST_FORM)
/* M16-3d (4.6): a control's form of the install, in its one test image. */
be_u64 be_mvp_exec_remap_install_form(be_u64 hgatp, be_u64 gpa_shifted)
{
	return be_mvp_arch_remap_install_form(hgatp, gpa_shifted);
}
#endif
#if defined(BE_MVP_RESTART)
/*
 * restart's images (M18; planning/mvp-m18-design.md, 4.2 and 4.7): the
 * doorbell's route, at the first entry and at each restart, and its
 * raise, and the restart's own effects, each one function here, each the
 * one caller of its helper (mvp-trap.S), whose prototype is here alone:
 * step 7's hvip; in a boundary-on image alone, step 7's hvien, sstateen0,
 * and guest interrupt files, each file's words counted on the hart (the
 * probe) before its registers are cleared; step 8's store-conditional;
 * step 12's hfence.vvma; step 13's hip, read again; and step 17's reads
 * of the controls. No decision is made here either.
 */
be_u64 be_mvp_arch_doorbell_route(void);
be_u64 be_mvp_arch_doorbell_raise(void);
be_u64 be_mvp_arch_restart_hvip(void);
#if defined(BE_MVP_BOUNDARY)
be_u64 be_mvp_arch_restart_hvien(void);
be_u64 be_mvp_arch_restart_sstateen0(void);
be_u64 be_mvp_arch_restart_words(be_u64 file);
be_u64 be_mvp_arch_restart_files(const be_u64 *words);
#endif
be_u64 be_mvp_arch_restart_sc(be_u64 *word);
be_u64 be_mvp_arch_restart_hip(void);
void be_mvp_arch_restart_fence_vvma(void);
void be_mvp_arch_restart_point(be_u64 *words);
#if defined(BE_MVP_RESTART_TEST_STOP)
void be_mvp_arch_restart_dump(struct be_mvp_restart_dump *dump,
			      const be_u64 *words);
#endif
#if defined(BE_MVP_RESTART_SEEDED)
void be_mvp_arch_restart_seed(void);
#endif

be_u64 be_mvp_exec_doorbell_route(void)
{
	return be_mvp_arch_doorbell_route();
}

be_u64 be_mvp_exec_doorbell_raise(void)
{
	return be_mvp_arch_doorbell_raise();
}

be_u64 be_mvp_exec_restart_hvip(void)
{
	return be_mvp_arch_restart_hvip();
}

#if defined(BE_MVP_BOUNDARY)
be_u64 be_mvp_exec_restart_hvien(void)
{
	return be_mvp_arch_restart_hvien();
}

be_u64 be_mvp_exec_restart_sstateen0(void)
{
	return be_mvp_arch_restart_sstateen0();
}

be_u64 be_mvp_exec_restart_words(be_u64 file)
{
	return be_mvp_arch_restart_words(file);
}

be_u64 be_mvp_exec_restart_files(const be_u64 *words)
{
	return be_mvp_arch_restart_files(words);
}
#endif

be_u64 be_mvp_exec_restart_sc(be_u64 *word)
{
	return be_mvp_arch_restart_sc(word);
}

be_u64 be_mvp_exec_restart_hip(void)
{
	return be_mvp_arch_restart_hip();
}

void be_mvp_exec_restart_fence_vvma(void)
{
	be_mvp_arch_restart_fence_vvma();
}

void be_mvp_exec_restart_point(be_u64 *words)
{
	be_mvp_arch_restart_point(words);
}
#if defined(BE_MVP_RESTART_TEST_STOP)

void be_mvp_exec_restart_dump(struct be_mvp_restart_dump *dump,
			      const be_u64 *words)
{
	be_mvp_arch_restart_dump(dump, words);
}
#endif
#if defined(BE_MVP_RESTART_SEEDED)

void be_mvp_exec_restart_seed(void)
{
	be_mvp_arch_restart_seed();
}
#endif
#endif
