/* SPDX-License-Identifier: GPL-3.0-only */
/*
 * Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
 *
 * Purpose: the MVP's executor (planning/mvp-m6-plan.md, D-5 and Q5; S1
 *          H22): the one place the MVP's C performs a privileged effect,
 *          one function per effect: each SBI call (the firmware's version
 *          and extensions, HSM hart_start and hart_get_status, the IPI,
 *          hart 0's console write and, since M7, its console read, a
 *          domain hart's own DBCN write, the SRST shutdown, and since
 *          M11-7, in a boundary-on image, the domain commit extension's
 *          confine and identity read), a hart's
 *          accepted HS and VS reset, the hgatp
 *          install, each CSR write and read the C asks for (henvcfg's STCE,
 *          a domain hart's controls, hart 0's budget, the TIME deadline, a
 *          denial's injection, SSIP's clear, the time CSR, and the VMID
 *          probes' raw hgatp switch), each fence, the wait, the park, the
 *          resume, and the halt.
 * Trust:   each function calls one assembly helper (mvp-trap.S,
 *          mvp-hartentry.S, mvp-probe-arch.S) or one accepted ported helper
 *          (r3-platform.h), or be_mvp_fw_call, with its own arguments, and
 *          returns what that returns: no decision is made here. The
 *          decision code (hart 0's runtime, the domain harts', and the
 *          probe module) calls these and performs no privileged effect of
 *          its own; the trap assembly is unchanged.
 * Scope:   the MVP line. No contract is written yet: that is the first
 *          verification plan's.
 */

#ifndef BE_MVP_EXECUTOR_H
#define BE_MVP_EXECUTOR_H

#include "mvp-platform.h"

/*
 * The SBI calls. Each goes through the accepted be_r3_arch_sbi_call, the
 * image's one ecall: by the accepted platform helpers, or by
 * be_mvp_fw_call (mvp-platform.h), which this file defines.
 */

/**
 * be_mvp_exec_sbi_version - Base get_spec_version, the accepted helper's
 * @version: the version
 *
 * Return: the SBI error.
 */
long be_mvp_exec_sbi_version(be_u64 *version);

/**
 * be_mvp_exec_sbi_probe - Base probe_extension, the accepted helper's
 * @eid: the extension
 * @value: the probe's value
 *
 * Return: the SBI error.
 */
long be_mvp_exec_sbi_probe(be_u64 eid, be_u64 *value);

/**
 * be_mvp_exec_hart_start - HSM hart_start
 * @hart: the hart
 * @entry: its start address
 * @opaque: its a1
 *
 * Return: the SBI error; the call's value is not used.
 */
long be_mvp_exec_hart_start(be_u64 hart, be_u64 entry, be_u64 opaque);

/**
 * be_mvp_exec_hart_status - HSM hart_get_status
 * @hart: the hart
 * @status: the call's value, its state on success
 *
 * Return: the SBI error.
 */
long be_mvp_exec_hart_status(be_u64 hart, be_u64 *status);

#if defined(BE_MVP_BOUNDARY)
/**
 * be_mvp_exec_confine - the domain commit extension's function 0, confine
 *
 * Called by be_mvp_confine_entry (mvp-hartentry.S) on a VS-domain hart, and
 * since M11-8 by start_harts (mvp-runtime.c) on hart 0, in the boot OpenSBI
 * domain (planning/mvp-m11-plan.md, D-6). On success the hart enters its
 * narrow OpenSBI domain at its confined entry; the call does not return.
 *
 * Return: the SBI error of a refused or failed call.
 */
long be_mvp_exec_confine(void);

/**
 * be_mvp_exec_boundary_identity - the extension's function 1, one word of
 *                                 the configuration identity
 * @index: the word, 0 to 3, the most significant first
 * @word: the call's value, the word on success
 *
 * Hart 0's, in its boot code (planning/mvp-m11-plan.md, D-3 "Pairing").
 *
 * Return: the SBI error.
 */
long be_mvp_exec_boundary_identity(be_u64 index, be_u64 *word);
#endif

/**
 * be_mvp_exec_send_ipi - IPI send_ipi
 * @mask: the hart mask
 * @base: the mask's base hart
 *
 * Return: the SBI error.
 */
#if defined(BE_MVP_PROBE_IMAGE)
long be_mvp_exec_send_ipi(be_u64 mask, be_u64 base);
#endif

/**
 * be_mvp_exec_console_write - hart 0's DBCN write, the accepted helper's,
 *                             through its diagnostic page
 * @text: the bytes
 * @length: their count
 *
 * Return: %BE_R3_ERROR_NONE, or the DBCN error.
 */
enum be_r3_error be_mvp_exec_console_write(const char *text, be_u64 length);

/**
 * be_mvp_exec_console_read - hart 0's DBCN console_read, by be_mvp_fw_call
 *                            (planning/mvp-m7-plan.md, D-1)
 * @buffer: hart 0's own read buffer in its HS data, physical in HS
 * @bytes: the most bytes to read, at most the buffer's size
 * @read: the count the firmware wrote, 0 when it held none
 *
 * Hart 0 alone calls it, and only in an image whose sealed configuration
 * grants console input; no code a domain hart runs reaches it.
 *
 * Return: the SBI error.
 */
long be_mvp_exec_console_read(be_u8 *buffer, be_u64 bytes, be_u64 *read);

/**
 * be_mvp_exec_dbcn_write - a domain hart's own DBCN write, from its stack
 * @bytes: the count
 * @address: the bytes' address
 * @written: the count the firmware took
 *
 * Return: the SBI error.
 */
long be_mvp_exec_dbcn_write(be_u64 bytes, be_u64 address, be_u64 *written);

/**
 * be_mvp_exec_system_reset - the accepted SRST shutdown
 *
 * Return: the SRST failure, when the firmware returns.
 */
enum be_r3_error be_mvp_exec_system_reset(void);

/* A hart's state: the accepted reset and install, and the MVP's helpers. */

/**
 * be_mvp_exec_reset_hs_state - the accepted reset of a hart's HS and VS
 *                              state, hgatp Bare
 * @trap_vector: its stvec
 * @state: the readback
 */
void be_mvp_exec_reset_hs_state(be_u64 trap_vector,
				struct be_r3_hs_state *state);

/**
 * be_mvp_exec_install_hgatp - the accepted install: hgatp, the local
 *                             hfence.gvma, and the readback
 * @hgatp: the value
 *
 * Return: the readback.
 */
be_u64 be_mvp_exec_install_hgatp(be_u64 hgatp);

/**
 * be_mvp_exec_arm_stce - be_mvp_arch_arm_stce(): henvcfg = STCE
 *
 * Return: the henvcfg readback.
 */
be_u64 be_mvp_exec_arm_stce(void);

/**
 * be_mvp_exec_arm_controls - be_mvp_arch_arm_controls()
 * @controls: the controls read back
 * @trusted_top: sscratch
 * @vcsr: the per-domain CSR set
 * @readback: the set read back
 */
void be_mvp_exec_arm_controls(struct be_mvp_controls *controls,
			      be_u64 trusted_top, const be_u64 *vcsr,
			      be_u64 *readback);

/**
 * be_mvp_exec_arm_budget - be_mvp_arch_arm_budget()
 * @deadline: stimecmp
 * @trusted_top: sscratch
 *
 * Return: sie.
 */
be_u64 be_mvp_exec_arm_budget(be_u64 deadline, be_u64 trusted_top);

/**
 * be_mvp_exec_set_timer - be_mvp_arch_set_timer()
 * @deadline: vstimecmp
 */
void be_mvp_exec_set_timer(be_u64 deadline);

/**
 * be_mvp_exec_rearm_tick - be_mvp_arch_rearm_tick()
 *
 * Return: the time used to arm the VS-domain hart's next HS tick.
 */
#if !defined(BE_MVP_PROBE_IMAGE)
be_u64 be_mvp_exec_rearm_tick(void);
#endif

/**
 * be_mvp_exec_inject - be_mvp_arch_inject(), in an image that accepts
 *                      denials
 * @vscause: the access fault's cause
 * @vstval: the faulting guest virtual address
 * @vsepc: the faulting instruction
 * @vsstatus: the guest's vsstatus as a trap into VS mode sets it
 * @readback: the four read back
 */
void be_mvp_exec_inject(be_u64 vscause, be_u64 vstval, be_u64 vsepc,
			be_u64 vsstatus, be_u64 *readback);

/**
 * be_mvp_exec_clear_ssip - be_mvp_arch_clear_ssip(): sip.SSIP cleared
 *
 * Return: sip before the clear.
 */
be_u64 be_mvp_exec_clear_ssip(void);

/**
 * be_mvp_exec_read_time - be_mvp_arch_read_time()
 *
 * Return: the time CSR.
 */
be_u64 be_mvp_exec_read_time(void);

/**
 * be_mvp_exec_switch_hgatp - be_mvp_probe_arch_switch_hgatp(), in the two
 *                            VMID probe images only
 * @hgatp: root B's hgatp
 *
 * Return: the readback.
 */
be_u64 be_mvp_exec_switch_hgatp(be_u64 hgatp);

/** be_mvp_exec_fence_w_w - be_mvp_arch_fence_w_w(): fence w, w. */
void be_mvp_exec_fence_w_w(void);

/** be_mvp_exec_fence_r_r - be_mvp_arch_fence_r_r(): fence r, r. */
void be_mvp_exec_fence_r_r(void);

/** be_mvp_exec_fence_r_w - be_mvp_arch_fence_r_w(): fence r, w. */
void be_mvp_exec_fence_r_w(void);

/** be_mvp_exec_fence_rw_rw - be_mvp_arch_fence_rw_rw(): fence rw, rw. */
void be_mvp_exec_fence_rw_rw(void);

/** be_mvp_exec_fence_i - be_mvp_arch_fence_i(): the image's one fence.i. */
void be_mvp_exec_fence_i(void);

#if defined(BE_MVP_IO_SERVICE)
/**
 * be_mvp_exec_fence_w_o - be_mvp_arch_fence_w_o(): fence w, o, in
 *                         io-service's image alone (M15): the unit's tables
 *                         and commands in memory before the register write
 *                         that hands them to the model
 */
void be_mvp_exec_fence_w_o(void);

/**
 * be_mvp_exec_unit_vgein - be_mvp_arch_unit_vgein(), in io-service's image
 *                          alone (M15): hstatus.VGEIN set to the owner's
 *                          hart's guest interrupt file, by the owner's part
 *                          of the handoff
 *
 * Return: hstatus as read back.
 */
be_u64 be_mvp_exec_unit_vgein(void);

/**
 * be_mvp_exec_unit_file - be_mvp_arch_unit_file(), in io-service's image
 *                         alone (M15): one register of the guest interrupt
 *                         file that hstatus.VGEIN selects
 * @select: the register's vsiselect number
 * @set: the bits set, by one CSRRS
 * @clear: the bits then cleared, by one CSRRC
 *
 * Return: the register as read back.
 */
be_u64 be_mvp_exec_unit_file(be_u64 select, be_u64 set, be_u64 clear);

/**
 * be_mvp_exec_unit_route - be_mvp_arch_unit_route(), in io-service's image
 *                          alone (M15): the route's controls set on the
 *                          owner's hart before its READY (hstatus.VGEIN,
 *                          hideleg's VS external interrupt, hstateen0)
 * @readback: hstatus, hideleg, and hstateen0 as read back, in that order
 */
void be_mvp_exec_unit_route(be_u64 *readback);

/**
 * be_mvp_exec_fence_io - be_mvp_arch_fence_io(): fence iorw, iorw, in
 *                        io-service's image alone (M15): the unit's stop's
 *                        register writes in order with its reads
 */
void be_mvp_exec_fence_io(void);

#if defined(BE_MVP_IO_TEST)
/**
 * be_mvp_exec_io_test_arm - be_mvp_arch_io_test_arm(), in io-service's
 *                           test images alone (M15-3f): the receivers on
 *                           a VS-domain hart before its READY, its S-level
 *                           interrupt file armed, and with @guest nonzero
 *                           its guest interrupt file 1 too
 * @guest: nonzero to arm guest interrupt file 1 (VGEIN 1 for the arming)
 */
void be_mvp_exec_io_test_arm(be_u64 guest);

/**
 * be_mvp_exec_io_test_arm_boot - be_mvp_arch_io_test_arm_boot(), in
 *                                io-service's test images alone: hart 0's
 *                                S-level interrupt file armed, before the
 *                                barrier
 */
void be_mvp_exec_io_test_arm_boot(void);

#if defined(BE_MVP_IO_TEST_MONFILE)
/**
 * be_mvp_exec_io_test_seie - be_mvp_arch_io_test_seie(), in MONFILE's test
 *                            image alone: the owner's hart's sie.SEIE set
 */
void be_mvp_exec_io_test_seie(void);

/**
 * be_mvp_exec_io_test_claim - be_mvp_arch_io_test_claim(), in MONFILE's
 *                             test image alone: one claim of the hart's
 *                             S-level file (stopei)
 *
 * Return: the claimed identity and priority, 0 for none.
 */
be_u64 be_mvp_exec_io_test_claim(void);
#endif
#if defined(BE_MVP_IO_TEST_RX_STOP) || defined(BE_MVP_IO_TEST_HELD_RX)
/**
 * be_mvp_exec_io_test_rx - be_mvp_arch_io_test_rx(), in RX_STOP's and
 *                          HELD_RX's test images alone: the owner's guest
 *                          interrupt file 1 cleared of pending bits and
 *                          armed, at the stop's place (RX_STOP) or before
 *                          READY (HELD_RX), hstatus.VGEIN kept
 */
void be_mvp_exec_io_test_rx(void);
#endif
#endif
#endif

/**
 * be_mvp_exec_wait - be_mvp_arch_wait()
 * @pending: the sip bits that end the wait
 *
 * Return: the time CSR after the wait.
 */
be_u64 be_mvp_exec_wait(be_u64 pending);

/** be_mvp_exec_park - be_mvp_arch_park(): HS wfi, forever. */
void be_mvp_exec_park(void) __attribute__((noreturn));

/**
 * be_mvp_exec_resume - be_mvp_arch_resume(): the checked SRET
 * @record: the hart's saved page
 * @expected_hgatp: the hart's installed hgatp
 * @expected_hedeleg: the hedeleg readback checked at arming
 */
void be_mvp_exec_resume(struct be_mvp_exit *record, be_u64 expected_hgatp,
			be_u64 expected_hedeleg) __attribute__((noreturn));

/** be_mvp_exec_halt - be_r3_arch_halt(): the accepted fail-closed halt. */
void be_mvp_exec_halt(void) __attribute__((noreturn));

#if defined(BE_MVP_BREACH)
#include "mvp-breach.h"

/*
 * The hostile-monitor hook's effects (M11-7, a breach image alone;
 * mvp-breach-arch.S): each its helper's, which no other code calls.
 */

/**
 * be_mvp_exec_breach_enter - be_mvp_breach_arch_enter()
 * @saved: where stvec, sscratch, sepc, sstatus, hstatus, satp, hgatp, and
 *         vsatp go
 * @frame: the record's frame, which the hook's vector reads
 */
void be_mvp_exec_breach_enter(struct be_mvp_breach_saved *saved,
			      be_u64 frame);

/**
 * be_mvp_exec_breach_translate - be_mvp_breach_arch_translate(): satp,
 * hgatp, and vsatp, then sfence.vma, hfence.gvma, and hfence.vvma
 */
void be_mvp_exec_breach_translate(be_u64 satp, be_u64 hgatp, be_u64 vsatp);

/**
 * be_mvp_exec_breach_attempt - be_mvp_breach_arch_attempt(): one row
 * @row: the row
 * @slot: its slot
 * @frame: the record's frame
 */
void be_mvp_exec_breach_attempt(const struct be_mvp_breach_attempt *row,
				struct be_mvp_breach_slot *slot, be_u64 frame);

/** be_mvp_exec_breach_leave - be_mvp_breach_arch_leave(): enter's five
 * other registers back */
void be_mvp_exec_breach_leave(const struct be_mvp_breach_saved *saved);
#endif

#if defined(BE_MVP_REMAP)
/*
 * remap (M16; planning/mvp-m16-design.md, 4.5): the handoff's fence rw, rw
 * runs in the VS-domain harts' and the confined control hart's code, so
 * the placement fence's executor entry lies in the monitor's shared text.
 */
void be_mvp_exec_fence_rw_rw(void)
	__attribute__((section(".text.mvp.remap.shared")));
#if defined(BE_MVP_REMAP_TEST_INSTALL_NOFENCE) || \
	defined(BE_MVP_REMAP_TEST_INSTALL_FENCE_ADDR) || \
	defined(BE_MVP_REMAP_TEST_INSTALL_NOREADBACK)
/*
 * M16-3d (4.6, 5.3): a control's form of the install, with a defect, in its
 * one test image: its arch function (mvp-trap.S) and its executor entry,
 * which the VS-domain hart role's list of executor functions places by the
 * install's own pattern (no line of the linker script is added).
 */
#define BE_MVP_REMAP_TEST_FORM 1
be_u64 be_mvp_arch_remap_install_form(be_u64 hgatp, be_u64 gpa_shifted);
be_u64 be_mvp_exec_remap_install_form(be_u64 hgatp, be_u64 gpa_shifted)
	__attribute__((section(".text.be_mvp_exec_install_hgatp.remap_form")));
#endif
#endif
#if defined(BE_MVP_RESTART)
/*
 * restart's images (M18; planning/mvp-m18-design.md, 4.2 and 4.7): the
 * doorbell's route and its raise, and the effects of a VS domain's
 * restart that the first entry does not make, each by its own helper
 * (mvp-trap.S), each in the VS-domain role's text, each called by the
 * restart's function alone but the route, which the first entry calls
 * too, and the raise, which the hart's way back to its guest calls.
 */

/**
 * be_mvp_exec_doorbell_route - be_mvp_arch_doorbell_route(): hideleg's VS
 *                              software interrupt set, after the validator
 *
 * Return: hideleg as read back.
 */
be_u64 be_mvp_exec_doorbell_route(void);

/**
 * be_mvp_exec_doorbell_raise - be_mvp_arch_doorbell_raise(): hvip's VS
 *                              software interrupt set (4.7), the
 *                              doorbell of a notification
 *
 * Return: hvip as read back.
 */
be_u64 be_mvp_exec_doorbell_raise(void);

/**
 * be_mvp_exec_restart_hvip - be_mvp_arch_restart_hvip(): step 7's hvip
 *                            written zero
 *
 * Return: hvip as read back.
 */
be_u64 be_mvp_exec_restart_hvip(void);

#if defined(BE_MVP_BOUNDARY)
/**
 * be_mvp_exec_restart_hvien - be_mvp_arch_restart_hvien(): step 7's hvien
 *                             written zero, in a boundary-on image alone
 *
 * Return: hvien as read back.
 */
be_u64 be_mvp_exec_restart_hvien(void);

/**
 * be_mvp_exec_restart_sstateen0 - be_mvp_arch_restart_sstateen0(): step 7's
 *                                 sstateen0 written zero, in a boundary-on
 *                                 image alone
 *
 * Return: sstateen0 as read back.
 */
be_u64 be_mvp_exec_restart_sstateen0(void);

/**
 * be_mvp_exec_restart_words - be_mvp_arch_restart_words(): step 7's count
 *                             of guest interrupt file @file's words, in a
 *                             boundary-on image alone: its even eip
 *                             registers read from eip0 until one traps,
 *                             under the helper's own sink; stvec,
 *                             vsiselect, and hstatus.VGEIN restored, the
 *                             rest that a trap writes (hstatus.SPV among
 *                             it) left for the entry reset (step 9)
 * @file: the file's number, 1 to 7
 *
 * Return: the count, 1 to 32 for a file; 0 where eip0's read trapped, all
 * ones where another trap came.
 */
be_u64 be_mvp_exec_restart_words(be_u64 file);

/**
 * be_mvp_exec_restart_files - be_mvp_arch_restart_files(): step 7's guest
 *                             interrupt files 1 to 7, in a boundary-on
 *                             image alone: eidelivery, eithreshold, and as
 *                             many eip and eie pairs as each file's count,
 *                             written zero through vsiselect and vsireg,
 *                             hstatus.VGEIN the file's number, then read
 *                             back; vsiselect and hstatus.VGEIN restored
 * @words: each file's count, the probe's, 1 to 32
 *
 * Return: the OR of every register read back.
 */
be_u64 be_mvp_exec_restart_files(const be_u64 *words);
#endif

/**
 * be_mvp_exec_restart_sc - be_mvp_arch_restart_sc(): step 8's dummy
 *                          store-conditional of zero
 * @word: the hart's own word that it names
 *
 * Return: the store-conditional's result, 0 when it stored.
 */
be_u64 be_mvp_exec_restart_sc(be_u64 *word);

/**
 * be_mvp_exec_restart_hip - be_mvp_arch_restart_hip(): step 13's hip, read
 *                           again at a restart while VSTIP settles
 *
 * Return: hip as read.
 */
be_u64 be_mvp_exec_restart_hip(void);

/**
 * be_mvp_exec_restart_fence_vvma - be_mvp_arch_restart_fence_vvma(): step
 *                                  12's hfence.vvma zero, zero
 */
void be_mvp_exec_restart_fence_vvma(void);

/**
 * be_mvp_exec_restart_point - be_mvp_arch_restart_point(): step 17's reads
 * @words: sscratch, satp, stvec, sie, hstatus, hedeleg, hideleg, hie, hvip,
 *         hcounteren, htimedelta, henvcfg, hgeie, hgatp, and sstatus, in
 *         that order (mvp-restart.h, BE_MVP_RESTART_POINTS)
 */
void be_mvp_exec_restart_point(be_u64 *words);
#if defined(BE_MVP_RESTART_TEST_STOP)
struct be_mvp_restart_dump;

/**
 * be_mvp_exec_restart_dump - be_mvp_arch_restart_dump(): the cut point's
 *                            dump, in a test image with the stop alone
 *                            (planning/mvp-m18-design.md, 5.3)
 * @dump: the hart's dump (mvp-restart.h)
 * @words: step 7's count of each file's words, which it reads by (0: none)
 */
void be_mvp_exec_restart_dump(struct be_mvp_restart_dump *dump,
			      const be_u64 *words);
#endif
#if defined(BE_MVP_RESTART_TEST_SEED_VSSIP) || \
	defined(BE_MVP_RESTART_TEST_SEED_LOCAL13) || \
	defined(BE_MVP_RESTART_TEST_SEED_FILES) || \
	defined(BE_MVP_RESTART_TEST_SEED_SSTATEEN0)
/* A test image with one of row 2's seeds (5.3). */
#define BE_MVP_RESTART_SEEDED	1

/**
 * be_mvp_exec_restart_seed - be_mvp_arch_restart_seed(): the test image's
 *                            seeds of the state that a run's end might
 *                            leave, each its switch's
 */
void be_mvp_exec_restart_seed(void);
#endif
#endif
#endif
