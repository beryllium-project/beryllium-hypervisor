// SPDX-License-Identifier: GPL-3.0-only
/*
 * Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
 *
 * Purpose: MVP hart 0 runtime: the MVP region's check and the clear of its
 *          BSS; the accepted R3 boot check (BE_MVP:00 BOOT_VALIDATED); the
 *          MVP core profile copied, validated, sealed, and derived through
 *          the ported R1 mechanism, the G-stage builder's inputs taken from
 *          the derived roots and checked against what the image links
 *          (BE_MVP:00 CONFIG_SEALED; planning/mvp-m6-plan.md, D-1 to D-3);
 *          hart 0's HS and VS state reset through the accepted function;
 *          then the scenario line, the firmware probes (HSM, IPI,
 *          both domain harts and every other hart STOPPED but at most one
 *          STARTED, the start rule's), the Sstc probe, both
 *          MVP-owned G-stage roots (built with the sealed channel record's
 *          leaf, re-walked, and checked to share exactly the declared
 *          channel page: planning/mvp-m1-plan.md, "Boot sequence additions
 *          on hart 0"), the payload checks, both domain RAM clears and the
 *          channel page's, the kernel and DTB placement in both windows,
 *          and the data fence; then both domain harts' blocks, each with
 *          its walked window and channel leaf, published behind the
 *          generation word, hart 0's run budget, both hart starts, the
 *          READY wait, and the control loop that drains both domains' rings
 *          round-robin, at most one record from each ring in turn (Plan
 *          revision M0-C.1), prints their lines and their DENIAL records'
 *          BE_MVP:DENY lines, probes each with one PING, and ends the run;
 *          and the formatting shared with the domain harts' runtime
 *          (mvp-hartmain.c). A scenario with pages (planning/mvp-m2-plan.md,
 *          "Boot sequence additions on hart 0") builds both roots with
 *          their leaves for the declared pages in place of the channel
 *          record's, checks every page's leaf in both, clears each channel
 *          page and writes the secret into the secret page after the window
 *          clears; each domain hart's block carries its root's walked
 *          leaves for the declared pages, and the control loop checks
 *          DENIAL records against the sealed pages. A scenario with the
 *          management extension (planning/mvp-m2-plan.md, "The management
 *          extension") gives the control loop the sealed grants and hart
 *          0's management state: each request is decided there, a denial
 *          answered with MGMT_RESULT for the requester's next tick, a
 *          granted request delivered as PAUSE or TERMINATE for the target's
 *          next tick and answered when its PAUSED or TERMINATED is
 *          drained, each request logged as one BE_MVP:MGMT line, each
 *          transition as BE_MVP:12 DOMAIN_PAUSED or DOMAIN_TERMINATED, the
 *          latter with the terminated domain's launch register. Since M7
 *          (planning/mvp-m7-plan.md, D-1, D-3, D-4, and D-5), each block
 *          also carries an input ring and each domain hart its grant of
 *          console input, both from the sealed configuration; in an image
 *          that grants console input to a domain, hart 0 arms console
 *          input after the barrier (BE_MVP:15, BE_MVP:16 FOCUS none, and a
 *          first poll that discards what the firmware held), and then,
 *          on each control tick, after the drain, polls the firmware
 *          console, routes each byte
 *          through the focus parser to the focused domain's input ring,
 *          reports each focus and each reason's first drop (BE_MVP:16 and
 *          :17), re-arms the shared control tick, never past the budget's
 *          end, and prints the run's input accounting
 *          (BE_MVP:18) before BE_MVP:13. Any other image never reads the
 *          firmware console. Since M9 (planning/mvp-m9-plan.md, D-1 and
 *          D-2; mvp/docs/log-profile.md, the Beryllium log profile version
 *          1), every image keeps the measurement log after the placement
 *          (a probe image after its stub's): hart 0 records, in the
 *          profile's order, the five ranges of its own text and constants
 *          as loaded (R2, a self-report, gating nothing), the sealed
 *          configuration's core identity and console grants and the
 *          image's configuration and policy identities or policy-absent
 *          (R3), and each domain's kernel and device tree as placed, and
 *          anchor's secret page (R4), extending one register per stream
 *          with the measured records' digests; after each domain's last
 *          launch record it compares the domain's register with the
 *          image's expected launch register (the gate, BE_MVP:06 LAUNCH);
 *          then it closes the log with the image's expected count, prints
 *          the page (BE_MVP:19 LOG) and the registers (BE_MVP:20
 *          REGISTERS), and only then publishes the blocks; a failed gate
 *          prints the block and fails measurement, an overflow or a page
 *          that cannot close prints it and fails log, and no domain hart
 *          starts. The registers are printed again before the run's
 *          terminal line. Since M15 (planning/mvp-m15-design.md, 4.2 to
 *          4.8), io-service's image (BE_MVP_IO_SERVICE) reads the model's
 *          ddtp Off before the roots and the measurement, gives its unit
 *          owner's root BAR0's leaves, installs the state of I32 after the
 *          measurement and before the barrier (mvp-unit.c), starts the
 *          owner's hart first, polls its arming word, decides go or
 *          abandon, and starts the other VS-domain hart on go alone; its
 *          terminal path undoes the unit's state while hart 0 holds it.
 *          Since M16 (planning/mvp-m16-design.md) and M18
 *          (planning/mvp-m18-design.md), remap's image steps the changes of
 *          mappings among its sealed states at their ticks, asking each VS
 *          domain's request and taking its record; and restart's fills
 *          each restartable VS domain's pristine copy before the barrier,
 *          then decides and orders each VS domain's own restart, and
 *          carries each notification, and each restart's notices, to their
 *          bound receivers.
 * Trust:   privileged restricted-C orchestration. Every CSR access, the
 *          fences, the HS wfi, and the SRET tail stay in assembly; every
 *          hgatp write and hfence.gvma stays in the accepted R3 functions,
 *          which hart 0 calls only to reset its own state, writing hgatp
 *          Bare (no root is published on hart 0); the HS-to-M SBI calls
 *          go only through the accepted platform helpers and
 *          be_mvp_fw_call, both through the accepted be_r3_arch_sbi_call.
 *          This runtime reaches each of these effects only through the
 *          executor (mvp-executor.c; planning/mvp-m6-plan.md, D-5) and
 *          performs none itself.
 *          After the barrier, hart 0 writes a domain hart's block only
 *          through its own three ring views: the inbound and input rings'
 *          bytes and heads, and the outbound ring's tail; and, of what a
 *          domain hart reads beyond its block, in remap's image alone
 *          each step's request, its state and then its number, in the VS
 *          domain's control mailbox (remap_ask()), and in io-service's the
 *          decision word (below); nothing else.
 *          The log page, its registers, and the secret's source stay in
 *          hart 0's data in the MVP region, which no root maps; no domain
 *          hart's code names them, nor the sealed grants, the management
 *          state, or the console input's routing; hart 0 alone writes the
 *          page and the registers, and only before the barrier (I19).
 *          In io-service's image, hart 0 also writes, before the barrier,
 *          the model's page, the function's configuration page and BAR0,
 *          the S-level APLIC, the tables' extent, and the two copies in
 *          the owner hart's mailbox; between its starts and its confine
 *          it reads the owner's arming word and writes its decision word,
 *          and nothing else that a VS-domain hart writes or reads.
 * Scope:   two Linux domains, each on its own hart under static ownership,
 *          hart 0 the control hart (planning/mvp-m0-plan.md). R4/R5 are not
 *          linked, nor, since M6, the fixed profile, the accepted R2
 *          backend, its fixture roots, or the fixture guest code: no
 *          management binding is prepared or published. In the probe
 *          images (mvp-probe.h),
 *          the probe module replaces the payload checks, the placement, and
 *          the control loop, and only domain 0's hart is started.
 */
#include "mvp-platform.h"

#include "mvp-core.h"
#include "mvp-executor.h"
#include "mvp-log.h"
#include "mvp-payload-layout.h"
#include "mvp-ring.h"
#include "mvp-sbi.h"
#include "mvp-scenario.h"
#include "mvp-sha256.h"
#include "r0-layout.h"
#include "r0-sbi.h"
#if defined(BE_MVP_PROBE_IMAGE)
#include "mvp-probe.h"
#if BE_MVP_PROBE_IMAGE == BE_MVP_PROBE_PLATFORM
#define BE_MVP_RUN_PROBE_PLATFORM	1
#endif
#endif
/*
 * A boundary-on image (M11-7; planning/mvp-m11-plan.md, D-12): the
 * extension's constants, and the image's own configuration identity, the
 * descriptor's (mvp/Makefile copies its scenario's <image>-identity.h as
 * mvp-partition-identity.h for this monitor alone). The probe images are
 * never built with the boundary.
 */
#if defined(BE_MVP_BOUNDARY)
#if defined(BE_MVP_PROBE_IMAGE)
#error "a probe image is never built with the boundary"
#endif
#include "mvp-boundary.h"
#include "mvp-partition-identity.h"
#endif
/*
 * io-service's image (M15; planning/mvp-m15-design.md, 4.4 and 4.8): hart
 * 0's part of the unit's handoff (mvp-unit.c) and the derived state of I32
 * (mvp-unit-state.h, beside the scenario's header). Its boundary is on:
 * the owner hart's own confine follows its part of the handoff.
 */
#if defined(BE_MVP_IO_SERVICE)
#if !defined(BE_MVP_BOUNDARY)
#error "io-service's image is built with the boundary"
#endif
#include "mvp-unit.h"
#include "mvp-unit-state.h"
#if defined(BE_MVP_IO_TEST)
#include "mvp-io-test.h"

/* A test image's run budget (mvp-io-test.h), in place of mvp.h's. */
#undef BE_MVP_RUN_TIME_BUDGET
#define BE_MVP_RUN_TIME_BUDGET		BE_MVP_IO_T_RUN_BUDGET
#endif
#endif
/*
 * remap's image (M16; planning/mvp-m16-design.md, 4.2 to 4.8): the mapping
 * and invalidation protocol's header. A scenario with pages, whose
 * boundary is on.
 */
#if defined(BE_MVP_REMAP)
#if !defined(BE_MVP_BOUNDARY) || !defined(BE_MVP_SCENARIO_PAGES)
#error "remap's image is a scenario with pages, built with the boundary"
#endif
#include "mvp-remap.h"
#if defined(BE_MVP_REMAP_TEST)
/* remap's test images (M16-3d; 5.3): io-service's test images' run
 * budget, 2^28 ticks, in place of mvp.h's. */
#undef BE_MVP_RUN_TIME_BUDGET
#define BE_MVP_RUN_TIME_BUDGET		BE_U64_C(0x10000000)
#endif
#elif defined(BE_MVP_REMAP_TEST) || defined(BE_MVP_REMAP_TEST_MASK)
/* A remap test image is remap's image: the mask below is its alone. */
#error "a remap test image is built with BE_MVP_REMAP"
#endif
#if defined(BE_MVP_RESTART)
/*
 * restart's image (M18; planning/mvp-m18-design.md, 4.2 to 4.8): a VS
 * domain's own restart from its pristine copy. A scenario with pages and
 * no secret page, which declares its restartable VS domains.
 */
#if !defined(BE_MVP_SCENARIO_PAGES) || !defined(BE_MVP_SCENARIO_RESTART)
#error "restart's image is a scenario with pages that declares its restart"
#endif
#include "mvp-restart.h"
#if defined(BE_MVP_RESTART_TEST)
/* restart's test images (M18-3b; 5.3): io-service's test images' run
 * budget, 2^28 ticks, in place of mvp.h's. */
#undef BE_MVP_RUN_TIME_BUDGET
#define BE_MVP_RUN_TIME_BUDGET		BE_U64_C(0x10000000)
#endif
#endif
#if defined(BE_MVP_MGMT_TEST)
/*
 * The management path's test images (mvp/README.md, item 191): their
 * switches' header, and io-service's test images' run budget, 2^28 ticks,
 * in place of mvp.h's.
 */
#include "mvp-mgmt-test.h"
#undef BE_MVP_RUN_TIME_BUDGET
#define BE_MVP_RUN_TIME_BUDGET		BE_U64_C(0x10000000)
#elif defined(BE_MVP_MGMT_TEST_MASK) || \
	defined(BE_MVP_MGMT_TEST_ORDER_QUEUE) || \
	defined(BE_MVP_MGMT_TEST_NOPARK) || \
	defined(BE_MVP_MGMT_TEST_ORDER_FIRST) || \
	defined(BE_MVP_MGMT_TEST_APART) || defined(BE_MVP_MGMT_TEST_NOHOLD)
/* A management test image's switches and mask are its alone. */
#error "a management test image is built with BE_MVP_MGMT_TEST"
#endif
/*
 * The shell images (planning/mvp-m7-plan.md, Q4): each scenario's console
 * variant, which a person drives at the console, each built with its own
 * variant's define alone (mvp/Makefile, MVP_SHELL_SCENARIOS). Their run
 * budget is 2^35 ticks, about 24 minutes on a 24 MHz timebase, in place
 * of mvp.h's 2^32 (179 s there), so that such a session on a board is not
 * cut short; every other image keeps its own.
 */
#if defined(BE_MVP_VARIANT_TWO_GUESTS_SHELL) || \
	defined(BE_MVP_VARIANT_TE_POC_SHELL) || \
	defined(BE_MVP_VARIANT_ANCHOR_SHELL)
#undef BE_MVP_RUN_TIME_BUDGET
#define BE_MVP_RUN_TIME_BUDGET		BE_U64_C(0x800000000)
#endif
/*
 * RELEASE.md's S-06: every image whose run accepts a management call holds
 * a PAUSE or a TERMINATE that meets its VS-domain hart's wait for its own
 * answer (mvp-sbi.c, BE_MVP_MGMT_HOLD), and no other image does; a test
 * image's NOHOLD switch, a control's, leaves the hold out (mvp/Makefile).
 */
#if BE_MVP_RUN_ACCEPT_MGMT && !defined(BE_MVP_MGMT_HOLD) && \
	!defined(BE_MVP_MGMT_TEST_NOHOLD) && \
	!defined(BE_MVP_RESTART_TEST_NOHOLD)
#error "an image that accepts the management extension holds an order"
#endif
#if defined(BE_MVP_MGMT_HOLD) && (!BE_MVP_RUN_ACCEPT_MGMT || \
	defined(BE_MVP_MGMT_TEST_NOHOLD) || \
	defined(BE_MVP_RESTART_TEST_NOHOLD))
#error "only an image that accepts the management extension holds an order"
#endif

/*
 * The scenario's header (planning/mvp-m2-plan.md, Q12): a v3 header
 * declares pages, BE_MVP_SCENARIO_PAGES, in place of a v2 header's
 * channel; a v1 header declares no channel.
 */
#if defined(BE_MVP_SCENARIO_PAGES)
#define BE_MVP_RUN_PAGES		1
#define BE_MVP_RUN_CHANNELS		0
#else
#define BE_MVP_RUN_PAGES		0
#define BE_MVP_RUN_CHANNELS		BE_MVP_SCENARIO_CHANNELS
#endif

_Static_assert(sizeof(struct be_mvp_controls) == 128U,
	       "assembly controls size mismatch");
_Static_assert(__builtin_offsetof(struct be_mvp_controls, hip) == 0U,
	       "assembly controls hip offset mismatch");
_Static_assert(__builtin_offsetof(struct be_mvp_controls, hstatus) == 8U,
	       "assembly controls hstatus offset mismatch");
_Static_assert(__builtin_offsetof(struct be_mvp_controls, hedeleg) == 16U,
	       "assembly controls hedeleg offset mismatch");
_Static_assert(__builtin_offsetof(struct be_mvp_controls, henvcfg) == 64U,
	       "assembly controls henvcfg offset mismatch");
_Static_assert(__builtin_offsetof(struct be_mvp_controls, vstimecmp) == 80U,
	       "assembly controls vstimecmp offset mismatch");
_Static_assert(__builtin_offsetof(struct be_mvp_controls, sstatus) == 96U,
	       "assembly controls sstatus offset mismatch");
_Static_assert(__builtin_offsetof(struct be_mvp_controls, vsatp) == 112U,
	       "assembly controls vsatp offset mismatch");
_Static_assert(__builtin_offsetof(struct be_mvp_controls, sscratch) == 120U,
	       "assembly controls sscratch offset mismatch");
_Static_assert(__builtin_offsetof(struct be_mvp_exit, hstatus) == 320U,
	       "assembly exit hstatus offset mismatch");
_Static_assert(__builtin_offsetof(struct be_mvp_exit, htinst) == 328U,
	       "assembly exit htinst offset mismatch");
_Static_assert(__builtin_offsetof(struct be_mvp_exit, vsatp) == 336U,
	       "assembly exit vsatp offset mismatch");
_Static_assert(__builtin_offsetof(struct be_mvp_exit, time) == 344U,
	       "assembly exit time offset mismatch");
_Static_assert(__builtin_offsetof(struct be_mvp_exit, vsstatus) == 352U,
	       "assembly exit vsstatus offset mismatch");
_Static_assert(BE_MVP_INJECT_VSCAUSE == 0U && BE_MVP_INJECT_VSTVAL == 1U &&
	       BE_MVP_INJECT_VSEPC == 2U && BE_MVP_INJECT_VSSTATUS == 3U &&
	       BE_MVP_INJECT_WORDS == 4U,
	       "assembly injection readback order mismatch");
_Static_assert(BE_MVP_VCSR_COUNT == 11U && BE_MVP_VCSR_VSSTATUS == 0 &&
	       BE_MVP_VCSR_VSTIMECMP == 8 && BE_MVP_VCSR_SENVCFG == 10,
	       "assembly per-domain CSR order mismatch");
_Static_assert(BE_MVP_CLASS_EXCEPTION == 11, "assembly class moved");
_Static_assert(BE_MVP_CLASS_RESUME == 14, "assembly class moved");
_Static_assert(BE_MVP_HSTATUS_GUEST_CONTROLS == BE_U64_C(0x180),
	       "assembly hstatus guest controls mismatch");
_Static_assert(BE_MVP_HSTATUS_CLEARED_TRAPS == BE_U64_C(0x700000),
	       "assembly hstatus virtual traps mismatch");
_Static_assert(BE_MVP_HSTATUS_RESUME_MASK == BE_U64_C(0x73f280) &&
	       BE_MVP_HSTATUS_RESUME_CONTROLS == BE_U64_C(0x80),
	       "assembly hstatus resume controls mismatch");
_Static_assert(BE_R3_HSTATUS_CONTROL_MASK == BE_U64_C(0x73f380),
	       "assembly hstatus mask mismatch");
_Static_assert(BE_MVP_SSTATUS_CONTROL_MASK == BE_U64_C(0xde722),
	       "assembly sstatus mask mismatch");
_Static_assert(BE_MVP_SSTATUS_SPP == BE_MVP_HSTATUS_SPVP,
	       "the tail sets SPP from SPVP in the same bit");
#if defined(BE_MVP_CHERI) && !defined(BE_MVP_VARIANT_CHERI_FAULT_HS)
/* beryllium-cheri: the CHERI-aware monitor's arming values. */
_Static_assert(BE_MVP_HEDELEG == BE_U64_C(0x1000b15d),
	       "assembly hedeleg mismatch");
_Static_assert(BE_MVP_HENVCFG_ARMED == BE_U64_C(0x8000000010000000),
	       "assembly armed henvcfg mismatch");
#else
_Static_assert(BE_MVP_HEDELEG == BE_U64_C(0xb15d),
	       "assembly hedeleg mismatch");
#endif
_Static_assert(BE_MVP_SIE_SSIE == BE_U64_C(0x2) &&
	       BE_MVP_SIE_CONTROL == BE_U64_C(0x22) &&
	       BE_MVP_HVIP_VS_BITS == BE_U64_C(0x444),
	       "assembly sie and hvip mismatch");
/* The assembly entry checks these two exact private-block addresses. */
_Static_assert(BE_MVP_G0_BLOCK_HPA != BE_MVP_G1_BLOCK_HPA &&
	       BE_MVP_BLOCK_BYTES == BE_U64_C(0x4000),
	       "assembly private-block addresses and size mismatch");
_Static_assert(sizeof(struct be_mvp_hart_page) <= BE_MVP_BLOCK_STATE_BYTES,
	       "a domain hart's state page holds its views");
_Static_assert(sizeof(struct be_mvp_exit) <= BE_MVP_BLOCK_SAVED_BYTES,
	       "the exit record fits the saved page");
/* tests/check-image.py reads these from the linked image. */
_Static_assert(sizeof(struct be_mvp_payload_layout) == 64U,
	       "image checker payload layout size mismatch");
_Static_assert(sizeof(struct be_mvp_binding) == 24U,
	       "image checker binding size mismatch");
/* The generated payload layout keeps every budget (stop condition 3). */
_Static_assert(BE_MVP_PAYLOAD_KERNEL_BYTES >= BE_MVP_KERNEL_HEADER_BYTES &&
	       BE_MVP_PAYLOAD_KERNEL_BYTES <= BE_MVP_KERNEL_FILE_MAX,
	       "kernel file outside its budget");
_Static_assert(BE_MVP_PAYLOAD_KERNEL_IMAGE_SIZE >=
	       BE_MVP_PAYLOAD_KERNEL_BYTES &&
	       BE_MVP_PAYLOAD_KERNEL_IMAGE_SIZE <= BE_MVP_KERNEL_IMAGE_SIZE_MAX,
	       "kernel image_size outside its budget");
_Static_assert(BE_MVP_KERNEL_GPA + BE_MVP_PAYLOAD_KERNEL_IMAGE_SIZE <=
	       BE_MVP_DTB_GPA, "kernel span reaches the DTB slot");
_Static_assert(BE_MVP_PAYLOAD_DTB0_OFFSET ==
	       ((BE_MVP_BOOT_KERNEL_OFFSET + BE_MVP_PAYLOAD_KERNEL_BYTES +
		 BE_MVP_PAYLOAD_ALIGN - 1U) & ~(BE_MVP_PAYLOAD_ALIGN - 1U)),
	       "G0's DTB does not follow the kernel at 4 KiB");
_Static_assert(BE_MVP_PAYLOAD_DTB1_OFFSET ==
	       BE_MVP_PAYLOAD_DTB0_OFFSET + BE_MVP_DTB_BYTES,
	       "G1's DTB does not follow G0's");
_Static_assert(BE_MVP_PAYLOAD_IMAGE_BYTES ==
	       BE_MVP_PAYLOAD_DTB1_OFFSET + BE_MVP_DTB_BYTES,
	       "G1's DTB does not end the boot image");
_Static_assert(BE_MVP_PAYLOAD_IMAGE_BYTES <= BE_MVP_BOOT_IMAGE_MAX,
	       "boot image outside its budget");
_Static_assert(BE_MVP_POOL_HPA + BE_MVP_POOL_BYTES <= BE_MVP_STAGING_HPA,
	       "the pool ends below the staged image");

/*
 * The QEMU-only variants' compile-time switches (planning/mvp-m0-plan.md,
 * Negative images): ring-full shrinks both outbound rings and delays hart
 * 0's first LINE drain (Plan revision M0-A.3); hart-start names hart 9,
 * which the platform lacks, for domain 1. mvp.h holds the exit-budget and
 * run-timeout switches.
 */
#if defined(BE_MVP_VARIANT_RING_FULL)
#define BE_MVP_RUN_OUTBOUND_BYTES	BE_MVP_VARIANT_OUTBOUND_RING_BYTES
#else
#define BE_MVP_RUN_OUTBOUND_BYTES	BE_MVP_OUTBOUND_RING_BYTES
#endif
#define BE_MVP_RUN_DOMAIN0_HART		BE_MVP_SCENARIO_DOMAIN0_HART
/*
 * The probe images (planning/mvp-m0-plan.md, Platform record) start domain
 * 0's hart only, for the VS probe stub; both roots are built and both
 * blocks published, as in the scenario.
 */
#if defined(BE_MVP_PROBE_IMAGE)
#define BE_MVP_RUN_DOMAINS		1U
#else
#define BE_MVP_RUN_DOMAINS		BE_MVP_DOMAINS
#endif
#if defined(BE_MVP_VARIANT_HART_START)
#define BE_MVP_RUN_DOMAIN1_HART		BE_MVP_VARIANT_HART_START_HART
#else
#define BE_MVP_RUN_DOMAIN1_HART		BE_MVP_SCENARIO_DOMAIN1_HART
#endif
/*
 * anchor's no-grant-check variant (planning/mvp-m2-plan.md, Q10): hart 0
 * decides each management request without consulting the sealed grants,
 * so it delivers every well-formed one whose target's state allows it;
 * its run budget is mvp.h's.
 */
#if defined(BE_MVP_VARIANT_NO_GRANT_CHECK)
#define BE_MVP_RUN_GRANT_CHECK		0
#else
#define BE_MVP_RUN_GRANT_CHECK		1
#endif

/* The staged payload, as generated from the pinned payload files. */
const struct be_mvp_payload_layout be_mvp_payload_layout = {
	.staging_hpa = BE_MVP_STAGING_HPA,
	.kernel_offset = BE_MVP_BOOT_KERNEL_OFFSET,
	.kernel_bytes = BE_MVP_PAYLOAD_KERNEL_BYTES,
	.kernel_image_size = BE_MVP_PAYLOAD_KERNEL_IMAGE_SIZE,
	.dtb_offset = { BE_MVP_PAYLOAD_DTB0_OFFSET, BE_MVP_PAYLOAD_DTB1_OFFSET },
	.dtb_bytes = BE_MVP_DTB_BYTES,
	.image_bytes = BE_MVP_PAYLOAD_IMAGE_BYTES,
};

/* Each domain's hart, VMID, and root: the scenario's (mvp-scenario.h). */
const struct be_mvp_binding be_mvp_bindings[BE_MVP_DOMAINS] = {
	{ BE_MVP_RUN_DOMAIN0_HART, BE_MVP_SCENARIO_DOMAIN0_VMID,
	  BE_MVP_SCENARIO_DOMAIN0_ROOT },
	{ BE_MVP_RUN_DOMAIN1_HART, BE_MVP_SCENARIO_DOMAIN1_VMID,
	  BE_MVP_SCENARIO_DOMAIN1_ROOT },
};

/* Each domain's window, pool, VMID, and hart (mvp-layout.h). */
static const struct be_mvp_gstage_desc be_mvp_descs[BE_MVP_DOMAINS] = {
	{ .gpa_base = BE_MVP_GUEST_GPA, .hpa_base = BE_MVP_G0_HPA,
	  .size = BE_MVP_GUEST_BYTES, .pool_pa = BE_MVP_G0_ROOT_HPA,
	  .vmid = BE_MVP_G0_VMID, .hart = BE_MVP_RUN_DOMAIN0_HART },
	{ .gpa_base = BE_MVP_GUEST_GPA, .hpa_base = BE_MVP_G1_HPA,
	  .size = BE_MVP_GUEST_BYTES, .pool_pa = BE_MVP_G1_ROOT_HPA,
	  .vmid = BE_MVP_G1_VMID, .hart = BE_MVP_RUN_DOMAIN1_HART },
};
static const be_u64 be_mvp_hgatps[BE_MVP_DOMAINS] = {
	BE_MVP_G0_HGATP, BE_MVP_G1_HGATP,
};
/*
 * The sealed channel record (mvp-scenario.h; planning/mvp-m1-plan.md, Q1),
 * all zero in a scenario without a channel, and the configuration identity
 * tools/policy-check.py computed (Q9), which is not a measurement. The
 * image checker matches both to the scenario's authority report.
 */
#if BE_MVP_RUN_PAGES
/*
 * A scenario with pages (planning/mvp-m2-plan.md, Q1) links no channel
 * record: each domain hart's block carries its root's walked leaves for
 * every declared page, and hart 0's control loop checks DENIAL records
 * against the sealed pages.
 */
_Static_assert(BE_MVP_SCENARIO_PAGES >= 1 &&
	       BE_MVP_SCENARIO_PAGES <= BE_MVP_PAGES_MAX,
	       "the scenario declares one to three pages");
#if !defined(BE_MVP_IO_SERVICE) && !defined(BE_MVP_REMAP) && \
	!defined(BE_MVP_RESTART)
/*
 * The secret page ends the measured domain's launch records, stream 3
 * (mvp/docs/log-profile.md, 2.7 and 3.1): the measured domain is domain 1.
 * (io-service's two pages are channel pages: it has no secret page, M15;
 * nor has remap, M16.)
 */
_Static_assert(BE_MVP_SCENARIO_SECRET_PAGE < BE_MVP_SCENARIO_PAGES &&
	       BE_MVP_SCENARIO_MEASURED_DOMAIN == 1U,
	       "the secret page is a declared page and the measured domain "
	       "domain 1");
#endif
/*
 * The sealed pages; and the secret hart 0 writes into the secret page,
 * the rest of the page zero. The image checker finds both, and the
 * configuration identity, in .mvp.rodata.
 */
static const struct be_mvp_gstage_page be_mvp_pages[BE_MVP_SCENARIO_PAGES] =
	BE_MVP_SCENARIO_PAGE_INITIALIZER;
#if defined(BE_MVP_BREACH) && !defined(BE_MVP_IO_SERVICE) && \
	!defined(BE_MVP_REMAP) && !defined(BE_MVP_RESTART)
/* A breach image's hook names the secret's source (M11-7, finding F-4;
 * mvp-breach.h declares it); io-service has none (M15-3f), nor remap. */
const be_u8 be_mvp_secret[BE_MVP_SECRET_BYTES] = BE_MVP_SCENARIO_SECRET;
#elif !defined(BE_MVP_IO_SERVICE) && !defined(BE_MVP_REMAP) && \
	!defined(BE_MVP_RESTART)
static const be_u8 be_mvp_secret[BE_MVP_SECRET_BYTES] =
	BE_MVP_SCENARIO_SECRET;
#endif
#else
static const struct be_mvp_gstage_channel be_mvp_channel =
	BE_MVP_SCENARIO_CHANNEL_INITIALIZER;
#endif
#if BE_MVP_RUN_CHANNELS || BE_MVP_RUN_PAGES
static const be_u8 be_mvp_config_identity[32] =
	BE_MVP_SCENARIO_CONFIG_IDENTITY;
#endif
/*
 * The measurement log (mvp/docs/log-profile.md; planning/mvp-m9-plan.md,
 * D-1 to D-3). The image's pre-link constants, tools/gen-scenario.py's
 * (the scenario's digest, the configuration and policy identities, each
 * domain's expected launch register, the expected count, the sequence,
 * and the R2 switch), in .mvp.rodata, where the image checker finds and
 * matches them; the record sequence (3.1) the image's scenario gives, a
 * probe image's its own.
 */
static const struct be_mvp_log_constants be_mvp_log_constants = {
	.scenario = BE_MVP_LOG_SCENARIO_SHA256,
	.configuration = BE_MVP_LOG_CONFIGURATION_SHA256,
	.policy = BE_MVP_LOG_POLICY_SHA256,
	.launch = { BE_MVP_LAUNCH_REGISTER_0, BE_MVP_LAUNCH_REGISTER_1 },
	.count = BE_MVP_LOG_EXPECTED_COUNT,
	.sequence = BE_MVP_LOG_SEQUENCE,
	.r2 = BE_MVP_LOG_R2,
};
#if defined(BE_MVP_PROBE_IMAGE)
#define BE_MVP_RUN_LOG_SEQUENCE		4U
#define BE_MVP_RUN_LOG_POLICY		0
#elif defined(BE_MVP_IO_SERVICE) || defined(BE_MVP_REMAP) || \
	defined(BE_MVP_RESTART)
/* io-service's pages hold no secret, so each domain's launch records are
 * its kernel and its device tree: the channel scenario's sequence (M15);
 * remap's likewise (M16). */
#define BE_MVP_RUN_LOG_SEQUENCE		2U
#define BE_MVP_RUN_LOG_POLICY		1
#elif BE_MVP_RUN_PAGES
#define BE_MVP_RUN_LOG_SEQUENCE		3U
#define BE_MVP_RUN_LOG_POLICY		1
#elif BE_MVP_RUN_CHANNELS
#define BE_MVP_RUN_LOG_SEQUENCE		2U
#define BE_MVP_RUN_LOG_POLICY		1
#else
#define BE_MVP_RUN_LOG_SEQUENCE		1U
#define BE_MVP_RUN_LOG_POLICY		0
#endif
_Static_assert(BE_MVP_LOG_SEQUENCE == BE_MVP_RUN_LOG_SEQUENCE &&
	       (BE_MVP_LOG_R2 == 0U || BE_MVP_LOG_R2 == 1U) &&
	       BE_MVP_LOG_EXPECTED_COUNT <= 15U &&
	       BE_MVP_LOG_EXPECTED_COUNT < BE_MVP_LOG_CAPACITY,
	       "the generator's sequence is the image's, and its expected "
	       "count at most fifteen (planning/mvp-m9-plan.md, stop 6)");

#define MVP_BOOT_BSS	__attribute__((section(".bss.mvp.boot")))
#define MVP_CONTROL_BSS	__attribute__((section(".bss.mvp.control")))
#define MVP_SEALED_BSS	__attribute__((section(".bss.mvp.sealed")))
#define MVP_LOG_BSS	__attribute__((section(".bss.mvp.log")))
#define MVP_SHARED_RODATA __attribute__((section(".rodata.mvp.shared")))
#define MVP_CONTROL_RODATA __attribute__((section(".rodata.mvp.control")))
#if defined(BE_MVP_REMAP_TEST)
/* A remap test image's switches as a mask (M16-3d), in hart 0's constants:
 * what the image is, which tests/check-image.py reads, and no code does. */
const be_u64 be_mvp_remap_test MVP_CONTROL_RODATA = BE_MVP_REMAP_TEST_MASK;
#endif
#if defined(BE_MVP_RESTART)
#if defined(BE_MVP_RESTART_TEST)
/* A restart test image's switches as a mask (M18-3b; mvp-restart.h), in
 * hart 0's constants, as remap's: what the image is, which
 * tests/check-image.py reads, and no code does. */
const be_u64 be_mvp_restart_test MVP_CONTROL_RODATA = BE_MVP_RESTART_TEST_MASK;
#endif
#if defined(BE_MVP_RESTART_TEST_EXTEND_LOG)
/* Row 19's control (5.3): its extension's fixed value. */
static const be_u8 restart_extension[BE_MVP_LOG_DIGEST_BYTES]
	MVP_CONTROL_RODATA = { 0x42U };
#endif
#if defined(BE_MVP_RESTART_TEST_ORDER_QUEUE) || \
	defined(BE_MVP_RESTART_TEST_ORDER_HOLD) || \
	defined(BE_MVP_RESTART_TEST_ORDER_RESTARTING) || \
	defined(BE_MVP_RESTART_TEST_EARLY_ANSWER)
/* The vocabulary's switches that hold a ring of hart 0's (mvp-restart.h). */
#define RESTART_ORDER
#endif
#if defined(BE_MVP_RESTART_TEST_HOOK_BOUND) || \
	defined(BE_MVP_RESTART_TEST_HOOK_UNBOUND) || \
	defined(BE_MVP_RESTART_TEST_HOOK_RESTART_BIT) || \
	defined(BE_MVP_RESTART_TEST_HOOK_RESUME) || \
	defined(BE_MVP_RESTART_TEST_HOOK_RESTART) || \
	defined(BE_MVP_RESTART_TEST_HOOK_RESTART_RUN)
/* Row 16's hostile hart 0 (5.3; restart_hook()), which acts once. */
#define RESTART_HOOK0
static be_u32 restart_hooked MVP_CONTROL_BSS;
#endif
#if defined(BE_MVP_RESTART_TEST_STALE_RESUME) || \
	defined(BE_MVP_RESTART_TEST_STALE_RESULT) || \
	defined(BE_MVP_RESTART_TEST_STALE_NOTIFY) || \
	defined(BE_MVP_RESTART_TEST_EARLY_RESTART) || defined(RESTART_ORDER)
/*
 * The vocabulary's test switches (planning/mvp-m18-design.md, 5.3, rows 8
 * to 10, 14, and 15), hart 0's, each acting once: a request that hart 0
 * took and keeps unstepped, the VS domain whose ring it was in, and its
 * place; an order kept unposted; a pause answered at its post, by its
 * requester and sequence number, and its target; and each switch's
 * progress.
 */
static struct {
	struct be_mvp_record record;
	struct be_mvp_step_result order;
	be_u64 place;
	be_u64 seq;
	be_u32 domain;
	be_u32 kept;
	be_u32 ordered;
	be_u32 batch;
	be_u32 stage;
	be_u32 requester;
	be_u32 target;
	be_u32 stale_resume;
	be_u32 stale_result;
	be_u32 stale_notify;
	be_u32 early;
} restart_test MVP_CONTROL_BSS;
#endif
#endif
#if defined(BE_MVP_MGMT_TEST)
/* A management test image's switches as a mask (mvp-mgmt-test.h), in hart
 * 0's constants, as restart's: what the image is, which no code of the
 * monitor reads. */
const be_u64 be_mvp_mgmt_test MVP_CONTROL_RODATA = BE_MVP_MGMT_TEST_MASK;
#if defined(BE_MVP_MGMT_TEST_ORDER_QUEUE)
/*
 * ORDER_QUEUE's state, hart 0's, acting once in a boot: the request that
 * hart 0 took first and keeps unstepped, and the VS domain whose ring it
 * was in; whether VS domain 1's inbound records wait for one publication;
 * and its progress (0 none kept, 1 one kept, 2 both stepped). Under
 * APART, stage 3: VS domain 0's request stepped, VS domain 1's kept in
 * @record; @end the published end of VS domain 1's inbound ring, its
 * order's. In a control (NOHOLD), @seen the bytes that VS domain 1's
 * outbound ring held for hart 0 before the order was published, and
 * @look and @looked a copy of hart 0's view of that ring and the record
 * that the copy took last, by which hart 0 reads the records published
 * since without taking them.
 */
static struct {
	struct be_mvp_record record;
	be_u32 domain;
	be_u32 batch;
	be_u32 stage;
#if defined(BE_MVP_MGMT_TEST_APART)
	be_u64 end;
#if defined(BE_MVP_MGMT_TEST_NOHOLD)
	be_u64 seen;
	struct be_mvp_ring look;
	struct be_mvp_record looked;
#endif
#endif
} mgmt_test MVP_CONTROL_BSS;
#endif
#endif
/*
 * The page and the registers (2.1, 2.6): hart 0's own, in the MVP
 * region's BSS, zero from clear_mvp_bss(), the page 4 KiB aligned;
 * written only by measure_log() before any domain hart starts, read by
 * hart 0 alone (I19), and named by no code a domain hart runs (the image
 * checker's rule). Beside them, the hashing total and the terminal
 * registers line, rendered once at the barrier, which hart 0's terminal
 * path prints and the domain harts' reach only as text.
 */
static be_u8 be_mvp_log[BE_MVP_LOG_PAGE_BYTES]
	__attribute__((aligned(BE_MVP_LOG_PAGE_BYTES), section(".bss.mvp.log")));
static be_u8 be_mvp_log_registers[BE_MVP_LOG_REGISTERS_BYTES] MVP_LOG_BSS;
static be_u64 be_mvp_log_ticks MVP_CONTROL_BSS;
static struct be_mvp_line be_mvp_log_terminal MVP_CONTROL_BSS;
/* The core identity seal_config() computed and CONFIG_SEALED printed. */
static be_u8 be_mvp_sealed_identity[BE_MVP_SHA256_BYTES] MVP_SEALED_BSS;
#if BE_MVP_RUN_ACCEPT_MGMT
/*
 * The management extension (planning/mvp-m2-plan.md, "The management
 * extension"): the sealed manifest's grants, which the image checker
 * matches to the scenario's authority report, and hart 0's management
 * state, the pending requests, in the MVP region's BSS. Hart 0 alone reads
 * the grants and writes and reads the state, through its control loop; no
 * code a domain hart runs names either (the image checker's rule).
 */
static const struct be_mvp_mgmt_grant be_mvp_grants[BE_MVP_SCENARIO_GRANTS] =
	BE_MVP_SCENARIO_GRANT_INITIALIZER;
static struct be_mvp_mgmt_state be_mvp_mgmt_state MVP_CONTROL_BSS;
_Static_assert(BE_MVP_SCENARIO_GRANTS <= BE_MVP_MGMT_GRANTS_MAX,
	       "the scenario's grants fit hart 0's table");
#endif

static struct be_runtime be_mvp_runtime MVP_SEALED_BSS;
/*
 * The G-stage builder's inputs, from the derived roots alone (mvp-core.c;
 * planning/mvp-m6-plan.md, D-2): each domain's window, pool, VMID, and
 * hart, and the pages with each domain's rights, or M1's channel record
 * made of its one page; checked at the seal to be what the image links,
 * and from then the only records the builder, its checks, the pages' and
 * channel page's placement, the measurement, and the control loop take.
 */
static struct be_mvp_gstage_desc
	be_mvp_sealed_descs[BE_MVP_DOMAINS] MVP_SEALED_BSS;
static struct be_mvp_gstage_page
	be_mvp_sealed_pages[BE_MVP_PAGES_MAX] MVP_SEALED_BSS;
#if !BE_MVP_RUN_PAGES
static struct be_mvp_gstage_channel be_mvp_sealed_channel MVP_SEALED_BSS;
#endif
static struct be_r3_state be_mvp_r3_control MVP_BOOT_BSS =
	BE_R3_STATE_INITIALIZER;
static struct be_r3_image_layout be_mvp_layout MVP_BOOT_BSS;
static struct be_r3_hs_state be_mvp_hs MVP_BOOT_BSS;
static struct be_mvp_gstage_map be_mvp_maps[BE_MVP_DOMAINS] MVP_SEALED_BSS;
/*
 * Each root's walked leaves of its pages, which each domain hart's block
 * carries for the denial decision: the declared pages' in a scenario with
 * pages; else M1's channel leaf as page 0, all zero without a channel.
 */
static struct be_mvp_gstage_leaves
	be_mvp_page_leaves[BE_MVP_DOMAINS] MVP_SEALED_BSS;
#if !BE_MVP_RUN_PAGES
static struct be_mvp_gstage_leaf
	be_mvp_leaves[BE_MVP_DOMAINS] MVP_SEALED_BSS;
#endif
static struct be_mvp_payload_plan be_mvp_plans[BE_MVP_DOMAINS] MVP_SEALED_BSS;
/* Hart 0's control loop and its own views of each domain's three rings. */
static struct be_mvp_control be_mvp_ctl MVP_CONTROL_BSS;
static struct be_mvp_ring be_mvp_inbound[BE_MVP_DOMAINS] MVP_CONTROL_BSS;
static struct be_mvp_ring be_mvp_outbound[BE_MVP_DOMAINS] MVP_CONTROL_BSS;
static struct be_mvp_ring be_mvp_input_rings[BE_MVP_DOMAINS] MVP_CONTROL_BSS;
#if !defined(BE_MVP_PROBE_IMAGE)
/*
 * Console input (planning/mvp-m7-plan.md, D-1, D-3, and D-4): hart 0's
 * routing and accounting, and the buffer it reads the firmware console
 * into, in the MVP region's BSS. Hart 0 alone names them, and arms them
 * only in an image whose sealed configuration grants console input.
 */
static struct be_mvp_input be_mvp_console_in MVP_CONTROL_BSS;
static be_u8 be_mvp_console_in_buffer[BE_MVP_INPUT_READ_BYTES]
	MVP_CONTROL_BSS;
#endif
static struct be_mvp_record be_mvp_record MVP_CONTROL_BSS;
static struct be_mvp_line be_mvp_line MVP_CONTROL_BSS;
static struct be_mvp_line be_mvp_detail MVP_CONTROL_BSS;
#if !defined(BE_MVP_PROBE_IMAGE)
static char be_mvp_console_out[BE_MVP_PRINT_LINE_BYTES] MVP_CONTROL_BSS;
#endif
static be_u32 be_mvp_terminal_entered MVP_CONTROL_BSS;
#if defined(BE_MVP_BOUNDARY)
/* Each VS-domain hart's start ticks, for the BE_MVP:08 lines that hart 0
 * prints once confined (M11-8). */
static be_u64 be_mvp_start_ticks[BE_MVP_DOMAINS] MVP_CONTROL_BSS;
#endif
#if defined(BE_MVP_IO_SERVICE)
/* What hart 0 keeps of the unit (mvp-unit.h; M15): its flag, set while
 * hart 0 holds the unit's state, which its terminal path then undoes; the
 * queue's state; ddtp as first read; and the arming that it abandoned. */
static struct be_mvp_unit_hart0 be_mvp_unit MVP_CONTROL_BSS;
#endif
#if defined(BE_MVP_REMAP)
/*
 * remap (M16; planning/mvp-m16-design.md, 4.2 to 4.8). The generated
 * tables (mvp-scenario.h), in boot constants: each declared state's pages,
 * which are the sealed pages with the state's rights; each state's G-stage
 * root for each VS domain, by index (0: the root in the VS domain's pool;
 * k: pool k of its extent); each root's expected hgatp; the changes; and
 * each VS domain's extent. Hart 0 checks them at boot against the sealed
 * configuration (check 1, the counts, is this assertion).
 */
_Static_assert(BE_MVP_SCENARIO_STATES >= 2U &&
	       BE_MVP_SCENARIO_STATES <= BE_MVP_REMAP_STATES_MAX &&
	       BE_MVP_SCENARIO_CHANGES >= 1U &&
	       BE_MVP_SCENARIO_CHANGES <= BE_MVP_REMAP_CHANGES_MAX &&
	       BE_MVP_DOMAINS == 2U,
	       "two to four states, one to eight changes, two VS domains");
static const struct be_mvp_gstage_page
	remap_pages[BE_MVP_SCENARIO_STATES][BE_MVP_SCENARIO_PAGES] =
	BE_MVP_SCENARIO_STATE_PAGES_INITIALIZER;
static const be_u64 remap_roots[BE_MVP_SCENARIO_STATES][BE_MVP_DOMAINS] =
	BE_MVP_SCENARIO_STATE_ROOTS_INITIALIZER;
static const be_u64
	remap_root_hgatp[BE_MVP_REMAP_ROOTS_MAX][BE_MVP_DOMAINS] =
	BE_MVP_SCENARIO_ROOT_HGATP_INITIALIZER;
static const struct be_mvp_remap_change
	remap_changes[BE_MVP_SCENARIO_CHANGES] =
	BE_MVP_SCENARIO_CHANGE_INITIALIZER;
static const struct be_mvp_remap_extent remap_extents[BE_MVP_DOMAINS] =
	BE_MVP_SCENARIO_EXTENT_INITIALIZER;

/* A change's step (4.3): its VS domain, and a withdrawal (0) or a give. */
struct remap_step {
	be_u64 domain;
	be_u64 give;
};

/*
 * Hart 0's sealed record of the protocol, from the checked tables, which
 * its control loop reads: each state's pages, each state's hgatp for each
 * VS domain, the changes, and each change's steps, which hart 0 derives:
 * every withdrawal, in VS domain order, then every give.
 */
struct remap_sealed {
	struct be_mvp_gstage_page
		pages[BE_MVP_SCENARIO_STATES][BE_MVP_SCENARIO_PAGES];
	be_u64 hgatp[BE_MVP_SCENARIO_STATES][BE_MVP_DOMAINS];
	struct be_mvp_remap_change change[BE_MVP_SCENARIO_CHANGES];
	struct remap_step step[BE_MVP_SCENARIO_CHANGES][BE_MVP_DOMAINS];
	be_u64 steps[BE_MVP_SCENARIO_CHANGES];
};
static struct remap_sealed remap_sealed MVP_SEALED_BSS;

/* Boot's own: each VS domain's number of roots, and each root's walk. */
struct remap_boot {
	be_u64 roots[BE_MVP_DOMAINS];
	struct be_mvp_gstage_map maps[BE_MVP_REMAP_ROOTS_MAX][BE_MVP_DOMAINS];
	struct be_mvp_gstage_leaves
		leaves[BE_MVP_REMAP_ROOTS_MAX][BE_MVP_DOMAINS];
};
static struct remap_boot remap_boot MVP_BOOT_BSS;

/*
 * Hart 0's run of the protocol (4.5): the tick, its control loop's passes,
 * the first pass 1; the change number of the last request; the change and
 * the step in progress; whether that step's record is awaited, and the
 * tick of its request; and, for each VS domain, whether a change of its
 * rights in force is due, at which position of its ring, to which state.
 */
struct remap_run {
	be_u64 tick;
	be_u64 number;
	be_u64 change;
	be_u64 step;
	be_u64 awaited;
	be_u64 asked;
	be_u64 due[BE_MVP_DOMAINS];
	be_u64 position[BE_MVP_DOMAINS];
	be_u64 state[BE_MVP_DOMAINS];
#if defined(BE_MVP_REMAP_TEST_GIVE_FIRST)
	be_u64 held;
#endif
};
static struct remap_run remap_run MVP_CONTROL_BSS;
#if defined(BE_MVP_REMAP_TEST_GIVE_FIRST)
/*
 * The order's control (5.3), with every give asked before every withdrawal:
 * each later step of a change is held, and asked REMAP_TEST_HOLD passes
 * after the pass in which hart 0 took the record of the step before.
 * remap_run.held is the pass of the held step's request, 0 while no step
 * is held (the first pass is 1). So both VS domains hold the declared page
 * across at least that many of hart 0's ticks, from the give's install to
 * the withdrawal's: time for the gaining guest, which retries a refused
 * access at its pace, to reach the page while the other still holds it
 * (5.2's W2). The bound runs from a request (remap_run.asked), after the
 * hold.
 */
#define REMAP_TEST_HOLD		8U
#endif

/*
 * Each VS domain's request, in its control mailbox, and record, in its hart
 * mailbox (4.4), by arithmetic on the layout's addresses: a table of them
 * would be a mergeable constant under Clang (as hartmain.c says of its
 * own), which the linker could place with another role's.
 */
#define REMAP_MAILBOX_STRIDE \
	(BE_MVP_G1_CONTROL_MAILBOX_HPA - BE_MVP_G0_CONTROL_MAILBOX_HPA)
_Static_assert(BE_MVP_G1_HART_MAILBOX_HPA - BE_MVP_G0_HART_MAILBOX_HPA ==
	       REMAP_MAILBOX_STRIDE,
	       "each VS domain's mailboxes one stride after the one before");
#define REMAP_REQUEST(domain) \
	((volatile struct be_mvp_remap_request *)(void *) \
	 (BE_MVP_G0_CONTROL_MAILBOX_HPA + (domain) * REMAP_MAILBOX_STRIDE + \
	  BE_MVP_REMAP_REQUEST_OFFSET))
#define REMAP_RECORD(domain) \
	((volatile struct be_mvp_remap_record *)(void *) \
	 (BE_MVP_G0_HART_MAILBOX_HPA + (domain) * REMAP_MAILBOX_STRIDE + \
	  BE_MVP_REMAP_RECORD_OFFSET))

/*
 * Hart 0's run-time functions of the protocol: one copy each, never
 * inlined, in the control role's text. The linker script's pattern
 * .text.control_loop.* was written for the compilers' suffixes on the
 * control loop's own section; these functions take sections that it
 * places, each named for its function, so that the script gains no line,
 * and the image checker's role rules show where each lies.
 */
#if defined(__clang__)
#define REMAP_CONTROL(name) \
	__attribute__((noinline, section(".text.control_loop." #name)))
#else
#define REMAP_CONTROL(name) \
	__attribute__((noinline, noclone, \
		       section(".text.control_loop." #name)))
#endif
#endif
#if defined(BE_MVP_RESTART)
/*
 * restart's run-time functions of hart 0 (planning/mvp-m18-design.md, 4.8),
 * each in a section that the control text's pattern .text.control_loop.*
 * places, whether a compiler inlines it or not, as remap's are.
 */
#define RESTART_CONTROL(name) \
	__attribute__((section(".text.control_loop." #name)))
#endif
#if defined(BE_MVP_MGMT_TEST_ORDER_QUEUE)
/* ORDER_QUEUE's functions of hart 0 (test code), each in a section that
 * the control text's pattern .text.control_loop.* places, as restart's. */
#define MGMT_CONTROL(name) \
	__attribute__((section(".text.control_loop." #name)))
#endif

/* The MVP's boot (planning/mvp-m6-plan.md, D-3, Q2): the accepted boot
 * check, then the sealed configuration, its identity's first eight bytes
 * following as 16 hex digits. */
static const char marker_boot[] = "BE_MVP:00 BOOT_VALIDATED\n";
static const char marker_sealed[] = "BE_MVP:00 CONFIG_SEALED inventory=%d "
	"authorities=%d roots=%d harts=%d,%d,%d identity=";
/* The MVP lines (planning/mvp-m0-plan.md, Markers), one format each. */
#if defined(BE_MVP_PROBE_IMAGE)
static const char marker_scenario[] = "BE_MVP:01 SCENARIO name="
	BE_MVP_PROBE_NAME " domains=%d harts=%d,%d of=%d ring_bytes=%x "
	"mvp_region=%x mvp_bytes=%x image_bytes=%x";
#if defined(BE_MVP_RUN_PROBE_PLATFORM)
static const char marker_probe_hsm[] = "BE_MVP:PROBE hsm status=";
#endif
#else
static const char marker_scenario[] = "BE_MVP:01 SCENARIO name="
	BE_MVP_SCENARIO_NAME " domains=%d harts=%d,%d,%d of=%d ring_bytes=%x "
	"mvp_region=%x mvp_bytes=%x image_bytes=%x";
#endif
#if defined(BE_MVP_BOUNDARY)
/*
 * A boundary-on image's BE_MVP:02 (M11-7): the extension's probe, the
 * statuses of harts 1 and 2, none STARTED, and the identity the firmware
 * gave as 64 hex digits, or none; a boundary failure's DETAIL is the
 * probe, the word, and the read's error, or the image's own identity
 * when the firmware gave another.
 */
static const char marker_firmware[] =
	"BE_MVP:02 FIRMWARE_PROBED hsm=%d ipi=%d boundary=%d status=";
static const char marker_boundary_identity[] = " identity=";
static const char marker_boundary_none[] = "none";
static const char marker_boundary_word[] =
	"BE_MVP:DETAIL boundary=%d word=%d error=%i";
static const char marker_boundary_expected[] =
	"BE_MVP:DETAIL boundary=1 expected=";
#else
static const char marker_firmware[] =
	"BE_MVP:02 FIRMWARE_PROBED hsm=%d ipi=%d status=";
#endif
static const char marker_gstage[] = "BE_MVP:03 GSTAGE_BUILT_REWALKED "
	"domain=%d hart=%d gpa=%x hpa=%x size=%x leaves=%d root=%x vmid=%d";
static const char marker_cleared[] =
	"BE_MVP:05 DOMAIN_RAM_CLEARED domain=%d gpa=%x size=%x ticks=%x";
#if BE_MVP_RUN_CHANNELS
/* The channel's lines (planning/mvp-m1-plan.md, Markers), once per
 * declared channel; the identity follows as 64 hex digits. */
static const char marker_channel[] = "BE_MVP:03 CHANNEL_CHECKED channel=0 "
	"writer=%d reader=%d gpa=%x hpa=%x bytes=%x level0=%x,%x "
	"writer_pte=%x reader_pte=%x config=";
static const char marker_channel_cleared[] =
	"BE_MVP:05 CHANNEL_CLEARED channel=0 hpa=%x bytes=%x ticks=%x";
static const char marker_detail_channel[] = "BE_MVP:DETAIL channel=0 "
	"domain=%d hart=%d walked=%x declared=%x";
#endif
#if BE_MVP_RUN_PAGES
/*
 * The pages' lines (planning/mvp-m2-plan.md, Markers): one PAGE_CHECKED
 * per page, a channel's in CHANNEL_CHECKED's form, a secret page's with
 * its one endpoint, the identity following as 64 hex digits; and one
 * PAGE_CLEARED per channel page and SECRET_PLACED for the secret page,
 * its address and size only.
 */
#if !defined(BE_MVP_REMAP)
static const char marker_page_channel[] = "BE_MVP:03 PAGE_CHECKED page=%d "
	"kind=channel writer=%d reader=%d gpa=%x hpa=%x bytes=%x level0=%x,%x "
	"writer_pte=%x reader_pte=%x config=";
static const char marker_page_secret[] = "BE_MVP:03 PAGE_CHECKED page=%d "
	"kind=secret reader=%d gpa=%x hpa=%x bytes=%x level0=%x,%x "
	"reader_pte=%x config=";
#endif
static const char marker_page_cleared[] =
	"BE_MVP:05 PAGE_CLEARED page=%d hpa=%x bytes=%x ticks=%x";
#if !defined(BE_MVP_IO_SERVICE) && !defined(BE_MVP_REMAP) && \
	!defined(BE_MVP_RESTART)
static const char marker_secret_placed[] =
	"BE_MVP:05 SECRET_PLACED page=%d hpa=%x bytes=%x ticks=%x";
#endif
#if !defined(BE_MVP_REMAP)
static const char marker_detail_page[] = "BE_MVP:DETAIL page=%d domain=%d "
	"hart=%d walked=%x declared=%x";
#endif
#endif
#if defined(BE_MVP_REMAP)
/*
 * remap's lines (planning/mvp-m16-design.md, 4.8). At boot, in place of
 * PAGE_CHECKED: each further G-stage root walked; each state's leaf of each
 * page in each VS domain's root (0 for none); each states page written;
 * then the states, with the identity as 64 hex digits. A refusal at boot
 * is check 1 to 9 of its DETAIL. At run time (BE_MVP:21): each request,
 * each record taken, and each change of hart 0's rights in force; a
 * refused record's DETAIL (check 1 to 6), the bound's, and a VS-domain
 * hart's refused request, which be_mvp_detail_line() prints.
 */
static const char marker_state_root[] = "BE_MVP:03 STATE_ROOT_REWALKED "
	"domain=%d hart=%d root=%d pool=%x hgatp=%x";
static const char marker_state_checked[] = "BE_MVP:03 STATE_CHECKED "
	"state=%d domain=%d hart=%d root=%d page=%d pte=%x";
static const char marker_extent_written[] = "BE_MVP:03 EXTENT_WRITTEN "
	"domain=%d hart=%d extent=%x bytes=%x roots=%d states=%d";
static const char marker_states_checked[] = "BE_MVP:03 STATES_CHECKED "
	"states=%d changes=%d steps=%d bound=%d config=";
static const char marker_detail_states[] = "BE_MVP:DETAIL states "
	"check=%d state=%d domain=%d page=%d value=%x wanted=%x";
static const char marker_request[] MVP_CONTROL_RODATA = "BE_MVP:21 REQUEST "
	"change=%d step=%d domain=%d hart=%d action=";
static const char marker_withdraw[] MVP_CONTROL_RODATA = "withdraw";
static const char marker_give[] MVP_CONTROL_RODATA = "give";
static const char marker_request_values[] MVP_CONTROL_RODATA =
	" state=%d number=%d tick=%d ticks=%x";
static const char marker_record[] MVP_CONTROL_RODATA = "BE_MVP:21 RECORD "
	"change=%d step=%d domain=%d hart=%d state=%d number=%d hgatp=%x "
	"position=%x waited=%d ticks=%x";
static const char marker_rights[] MVP_CONTROL_RODATA = "BE_MVP:21 RIGHTS "
	"domain=%d hart=%d state=%d position=%x ticks=%x";
static const char marker_detail_take[] MVP_CONTROL_RODATA =
	"BE_MVP:DETAIL domain=%d hart=%d record check=%d number=%d value=%x "
	"wanted=%x";
static const char marker_detail_bound[] MVP_CONTROL_RODATA =
	"BE_MVP:DETAIL domain=%d hart=%d request number=%d waited=%d";
static const char marker_detail_request[] MVP_SHARED_RODATA =
	" request state=%d number=%d served=%d states=%d";
#endif
#if !defined(BE_MVP_PROBE_IMAGE)
/*
 * Each domain's gate (mvp/docs/log-profile.md, 4.8): LAUNCH with its
 * launch register as 64 hex digits and its hashing ticks; or a failed
 * gate's DETAIL, the register computed and the image's expected value.
 */
static const char marker_launch[] =
	"BE_MVP:06 LAUNCH domain=%d hart=%d register=";
static const char marker_launch_match[] = " expected=match ticks=%x";
static const char marker_detail_measurement[] =
	"BE_MVP:DETAIL domain=%d hart=%d computed=";
static const char marker_detail_expected[] = " expected=";
static const char marker_payload[] =
	"BE_MVP:04 PAYLOAD_CHECKED kernel_bytes=%x image_size=%x";
static const char marker_placed[] = "BE_MVP:06 PAYLOAD_PLACED domain=%d "
	"kernel=%x kernel_bytes=%x image_size=%x dtb=%x dtb_bytes=%x ticks=%x";
#if defined(BE_MVP_RESTART)
/* A restartable VS domain's copy, filled and compared (planning/
 * mvp-m18-design.md, 4.3). */
static const char marker_copy_filled[] = "BE_MVP:06 COPY_FILLED domain=%d "
	"copy=%x image_bytes=%x dtb_bytes=%x ticks=%x";
#endif
#endif
static const char marker_published[] = "BE_MVP:07 BLOCKS_PUBLISHED "
	"region=%x bytes=%x generation=%d budget_ticks=%x";
#if defined(BE_MVP_BOUNDARY)
/* A boundary-on image asks no status after a start (M11-7; D-6 step 4). */
static const char marker_started[] = "BE_MVP:08 HART_STARTED hart=%d "
	"domain=%d result=%i ticks=%x";
#else
static const char marker_started[] = "BE_MVP:08 HART_STARTED hart=%d "
	"domain=%d result=%i status=%i ticks=%x";
#endif
static const char marker_ready[] = "BE_MVP:09 HART_READY hart=%d domain=%d "
	"hgatp=%x hstatus_controls=%x hedeleg=%x hideleg=%x hcounteren=%x "
	"sie=%x henvcfg=%x vstimecmp=%x";
static const char marker_entered[] = "BE_MVP:10 DOMAIN_ENTERED hart=%d "
	"domain=%d pc=%x a0=%x a1=%x ticks=%x";
#if !defined(BE_MVP_PROBE_IMAGE)
static const char marker_tick[] = "BE_MVP:11 TICK_PROBE hart=%d domain=%d "
	"sent=%x received=%x answered=%x spv=%d";
#if !defined(BE_MVP_RESTART)
static const char marker_domain_shutdown[] = "BE_MVP:12 DOMAIN_SHUTDOWN "
	"hart=%d domain=%d exits=%d sbi=%d ipi=%d tick=%d base=%d time=%d "
	"dbcn_write=%d dbcn_read=%d dbcn_byte=%d srst=%d refused=%d lines=%d "
	"ring_peak=%x entered=%x ticks=%x";
#endif
static const char marker_complete[] = "BE_MVP:13 RUN_COMPLETE domains=%d "
	"records=%d wakes=%d idle_ticks=%x overlap_ticks=%x ticks=%x";
/*
 * Console input's lines (planning/mvp-m7-plan.md, D-4), only in an image
 * that grants console input: armed, with the granted domains and the
 * prefix; each focus; each reason's first drop; and, before BE_MVP:13,
 * the bytes read, each domain's delivered bytes and their SHA-256's first
 * 16 hex digits, and each reason's drops, or none.
 */
static const char marker_input_armed[] = "BE_MVP:15 INPUT_ARMED grants=";
static const char marker_input_grant[] = "g%d";
static const char marker_input_grant_next[] = ",g%d";
static const char marker_input_prefix[] = " prefix=%x";
static const char marker_focus[] = "BE_MVP:16 FOCUS g%d";
static const char marker_focus_none[] = "BE_MVP:16 FOCUS none\n";
static const char marker_input_drop[] = "BE_MVP:17 INPUT_DROP ";
static const char marker_input[] = "BE_MVP:18 INPUT read=%d";
static const char marker_input_domain[] = " g%d=%d:";
static const char marker_input_dropped[] = " dropped=";
static const char marker_input_count[] = ":%d";
static const char marker_input_next[] = ",";
static const char marker_input_none[] = "none";
#if BE_MVP_RUN_ACCEPT_DENIAL
/* One accepted denial (planning/mvp-m1-plan.md, Markers): the kind's name
 * follows the sequence number. */
static const char marker_denial[] =
	"BE_MVP:DENY hart=%d domain=%d seq=%d kind=";
static const char marker_denial_values[] = " cause=%x injected=%x gpa=%x "
	"htval=%x htinst=%x stval=%x sepc=%x vsstatus=%x vstvec=%x ticks=%x "
	"service=%x";
static const char marker_kind_unmapped[] = "unmapped";
static const char marker_kind_read_only[] = "read-only";
#endif
#if BE_MVP_RUN_ACCEPT_MGMT
/*
 * One management request (planning/mvp-m2-plan.md, Markers): the
 * requester's hart and domain, its sequence number, the function by name,
 * the target as the guest named it, the signed result, the target's state
 * after the transition the request caused, or - for none, the request's
 * ticks since the barrier, and the service, the answer's time minus the
 * request's; and each transition of a domain, the terminated one's with
 * its launch register (planning/mvp-m9-plan.md, D-9).
 */
#if defined(BE_MVP_RESTART)
/*
 * restart's audit lines (planning/mvp-m18-design.md, 4.4 and 4.8), each
 * string in the control role's constants: the MGMT line with the
 * requester's run and the target's as the decision bound it (none for a
 * target that is no VS domain), a reboot's type; DOMAIN_SHUTDOWN with
 * take=; DOMAIN_RESTARTED, after its request's MGMT line: the new run, the
 * requester, the earlier run's totals as DOMAIN_SHUTDOWN gives them, then
 * the new run's entry, the dropped bits, the notices, the steps' stamps,
 * and the launch register; and BE_MVP:RUN, a record of another run than
 * the one held, with the record's type, before a failure of class run.
 */
static const char marker_mgmt_run[] MVP_CONTROL_RODATA =
	"BE_MVP:MGMT hart=%d domain=%d run=%d seq=%d fid=";
static const char marker_mgmt_target[] MVP_CONTROL_RODATA =
	" target=%d target_run=";
static const char marker_mgmt_result[] MVP_CONTROL_RODATA =
	" result=%i target_state=";
static const char marker_fid_name[6][10] MVP_CONTROL_RODATA = {
	"pause", "terminate", "resume", "restart", "notify", "reboot",
};
static const char marker_reboot_type[3][11] MVP_CONTROL_RODATA = {
	"", " type=cold", " type=warm",
};
static const char marker_shutdown_head[] MVP_CONTROL_RODATA =
	"BE_MVP:12 DOMAIN_SHUTDOWN hart=%d domain=%d";
static const char marker_totals[] MVP_CONTROL_RODATA = " exits=%d sbi=%d "
	"ipi=%d tick=%d base=%d time=%d dbcn_write=%d dbcn_read=%d "
	"dbcn_byte=%d srst=%d refused=%d lines=%d take=%d ring_peak=%x";
static const char marker_shutdown_tail[] MVP_CONTROL_RODATA =
	" entered=%x ticks=%x";
static const char marker_restarted[] MVP_CONTROL_RODATA =
	"BE_MVP:12 DOMAIN_RESTARTED hart=%d domain=%d run=%d by=%d";
static const char marker_restarted_tail[] MVP_CONTROL_RODATA =
	" entered=%x dropped=%x notices=";
static const char marker_restarted_stamps[] MVP_CONTROL_RODATA =
	" taken=%x cleared=%x placed=%x hashed=%x sha256=";
/*
 * M18-3d (4.7): a notify's bits in its MGMT line; DOMAIN_RESTARTED's
 * receivers of a notice, g<d> each; and BE_MVP:NOTICE, a notice's receipt
 * or its drop at its receiver's SHUTDOWN.
 */
static const char marker_mgmt_bits[] MVP_CONTROL_RODATA = " bits=%x";
static const char marker_notices[2][5] MVP_CONTROL_RODATA = { "g%d", ",g%d" };
static const char marker_notice[] MVP_CONTROL_RODATA =
	"BE_MVP:NOTICE hart=%d domain=%d run=%d from=%d from_run=%d bits=%x "
	"result=";
static const char marker_notice_result[2][14] MVP_CONTROL_RODATA = {
	"pending", "not-delivered",
};
static const char marker_run[] MVP_CONTROL_RODATA =
	"BE_MVP:RUN hart=%d domain=%d record=%d run=%d held=%d";
/* DOMAIN_RESUMED (4.4), DOMAIN_PAUSED's form, before its MGMT line. */
static const char marker_domain_resumed[] MVP_CONTROL_RODATA =
	"BE_MVP:12 DOMAIN_RESUMED hart=%d domain=%d by=%d exits=%d ticks=%x";
#else
static const char marker_mgmt[] =
	"BE_MVP:MGMT hart=%d domain=%d seq=%d fid=";
static const char marker_mgmt_values[] = " target=%d result=%i target_state=";
#endif
static const char marker_mgmt_ticks[] = " ticks=%x service=%x";
#if !defined(BE_MVP_RESTART)
static const char marker_fid_pause[] = "pause";
static const char marker_fid_terminate[] = "terminate";
#endif
/*
 * The names as arrays, not pointers to literals: the strings stay in this
 * table's own section, which the linker script places with the control
 * hart's constants (M11-8). The longest name sizes each row.
 */
static const char marker_target_state[BE_MVP_TARGET_COUNT + 1U]
				      [sizeof("terminated")] = {
	[BE_MVP_TARGET_RUNNING] = "running",
	[BE_MVP_TARGET_PAUSED] = "paused",
	[BE_MVP_TARGET_TERMINATED] = "terminated",
	[BE_MVP_TARGET_SHUTDOWN] = "shutdown",
	[BE_MVP_TARGET_PENDING] = "pending",
#if defined(BE_MVP_RESTART)
	[BE_MVP_TARGET_RESTARTING] = "restarting",
	[BE_MVP_TARGET_RESTARTED] = "restarted",
	[BE_MVP_TARGET_STALE] = "stale",
#endif
	[BE_MVP_TARGET_COUNT] = "-",
};
static const char marker_domain_paused[] = "BE_MVP:12 DOMAIN_PAUSED "
	"hart=%d domain=%d by=%d exits=%d ticks=%x";
static const char marker_domain_terminated[] = "BE_MVP:12 DOMAIN_TERMINATED "
	"hart=%d domain=%d by=%d exits=%d sha256=";
static const char marker_terminated_ticks[] = " ticks=%x";
#endif
#endif
static const char marker_shutdown[] = "BE_MVP:14 SHUTDOWN type=0 reason=0\n";
static const char marker_failure[] = "BE_MVP:FAIL ";
/* Hart 0's own DETAIL lines; a domain's come from be_mvp_detail_line(). */
static const char marker_status_first[] = "%d:%i";
static const char marker_status_next[] = ",%d:%i";
#if !defined(BE_MVP_BOUNDARY)
static const char marker_started_hart[] = " started=%d";
#endif
static const char marker_started_none[] = " started=none";
static const char marker_detail_henvcfg[] = "BE_MVP:DETAIL henvcfg=%x";
static const char marker_detail_domain[] = "BE_MVP:DETAIL domain=%d hart=%d";
#if defined(BE_MVP_BOUNDARY)
static const char marker_detail_start[] = "BE_MVP:DETAIL domain=%d hart=%d "
	"result=%i ticks=%x";
/* Hart 0's own confine refused (M11-8): the call's SBI error. */
static const char marker_detail_confine[] =
	"BE_MVP:DETAIL boundary=1 confine=%i";
#else
static const char marker_detail_start[] = "BE_MVP:DETAIL domain=%d hart=%d "
	"result=%i status=%i ticks=%x";
#endif
#if defined(BE_MVP_IO_SERVICE)
/*
 * io-service's DETAIL lines (planning/mvp-m15-design.md, 4.8; class boot):
 * a failed step of hart 0's part of the handoff, with its id, its
 * read-back, and the derived value; and the owner's arming abandoned, with
 * the word that hart 0 read last and the ticks of its wait.
 */
static const char marker_detail_unit_step[] =
	"BE_MVP:DETAIL unit step=%d value=%x wanted=%x";
static const char marker_detail_unit_arming[] =
	"BE_MVP:DETAIL unit arming=%x ticks=%d";
#endif
static const char marker_detail_waited[] =
	"BE_MVP:DETAIL domain=%d hart=%d ticks=%x";
static const char marker_detail_record[] =
	"BE_MVP:DETAIL domain=%d hart=%d record=%d";
static const char marker_detail_ticks[] = "BE_MVP:DETAIL ticks=%x";
/* A domain's DETAIL forms, by the length of its FAIL detail. */
#if defined(BE_MVP_RESTART)
/* restart's (planning/mvp-m18-design.md, 4.4): a FAIL's detail one word
 * shorter, an exit's without its exit count, the controls' without
 * vstimecmp, which the READY line gives. */
static const char marker_detail_exit[] = " cause=%x pc=%x tval=%x htval=%x "
	"htinst=%x spvp=%d vsatp=%x";
static const char marker_detail_controls[] = " hgatp=%x "
	"hstatus_controls=%x hedeleg=%x hideleg=%x hcounteren=%x sie=%x "
	"henvcfg=%x";
/* restart's register names (mvp-restart.h), in their order, as
 * io-service's are: step 9's by struct be_r3_hs_state's words. */
static const char marker_register_restart[BE_MVP_RESTART_REGISTERS][18]
	MVP_SHARED_RODATA = {
	"copy-image", "copy-dtb", "window", "page", "destination-image",
	"destination-dtb", "placed-image", "placed-dtb", "digest-image",
	"digest-dtb", "hvip", "hvien", "sstateen0", "files", "sc",
	"reset-satp", "reset-sstatus", "reset-stvec", "reset-sscratch",
	"reset-sepc", "reset-scause", "reset-stval", "reset-sie", "reset-sip",
	"reset-senvcfg", "reset-scounteren", "reset-hstatus", "reset-hedeleg",
	"reset-hideleg", "reset-hie", "reset-hip", "reset-hvip",
	"reset-hcounteren", "reset-htimedelta", "reset-henvcfg", "reset-hgeie",
	"reset-hgeip", "reset-htval", "reset-hgatp", "reset-vsstatus",
	"reset-vsie", "reset-vstvec", "reset-vsscratch", "reset-vsepc",
	"reset-vscause", "reset-vstval", "reset-vsip", "reset-vsatp",
	"route", "raise", "point-sscratch", "point-satp", "point-stvec",
	"point-sie", "point-hstatus", "point-hedeleg", "point-hideleg",
	"point-hie", "point-hvip", "point-hcounteren", "point-htimedelta",
	"point-henvcfg", "point-hgeie", "point-hgatp", "point-sstatus", "stop",
	"input", "hip",
};
#else
static const char marker_detail_exit[] = " cause=%x pc=%x tval=%x htval=%x "
	"htinst=%x spvp=%d vsatp=%x exits=%d";
static const char marker_detail_controls[] = " hgatp=%x "
	"hstatus_controls=%x hedeleg=%x hideleg=%x hcounteren=%x sie=%x "
	"henvcfg=%x vstimecmp=%x";
#endif
static const char marker_detail_register[] = " register=";
static const char marker_detail_values[] = " wanted=%x readback=%x";
static const char marker_register_henvcfg[] = "henvcfg";
static const char marker_register_hgatp[] = "hgatp";
#if defined(BE_MVP_IO_SERVICE)
/* io-service's register names (M15; mvp-platform.h), in their order: an
 * array of names, indexed, so that no table of addresses or of jumps is
 * made. */
static const char marker_register_unit[BE_MVP_REGISTER_UNIT_COUNT][16] = {
	"unit-csts", "unit-command", "unit-hstatus", "unit-hideleg",
	"unit-hstateen0",
#if defined(BE_MVP_IO_TEST)
	"unit-test",
#endif
};
#endif
static const char marker_srst[] = "BE_MVP:SRST_RETURNED\n";
static const char marker_newline[] = "\n";
static const char marker_minus[] MVP_SHARED_RODATA = "-";

/*
 * What each drained record prints after its hart and domain: one byte per
 * value, a payload word's index, the record's time, or the sum of the SBI
 * call classes, each as ticks since the barrier when marked.
 */
#define VALUE_TIME			0x20U
#define VALUE_SBI			0x21U
#define VALUE_SINCE			0x40U
#define VALUE_END			0xffU
static const be_u8 values_ready[] = {
	BE_MVP_READY_HGATP, BE_MVP_READY_HSTATUS, BE_MVP_READY_HEDELEG,
	BE_MVP_READY_HIDELEG, BE_MVP_READY_HCOUNTEREN, BE_MVP_READY_SIE,
	BE_MVP_READY_HENVCFG, BE_MVP_READY_VSTIMECMP, VALUE_END,
};
static const be_u8 values_entered[] = {
	BE_MVP_ENTERED_PC, BE_MVP_ENTERED_A0, BE_MVP_ENTERED_A1,
	VALUE_TIME | VALUE_SINCE, VALUE_END,
};
#if !defined(BE_MVP_PROBE_IMAGE)
static const be_u8 values_pong[] = {
	BE_MVP_PONG_SENT | VALUE_SINCE, BE_MVP_PONG_RECEIVED | VALUE_SINCE,
	VALUE_TIME | VALUE_SINCE, BE_MVP_PONG_SPV, VALUE_END,
};
#if defined(BE_MVP_RESTART)
/*
 * restart's totals (planning/mvp-m18-design.md, 4.4): DOMAIN_SHUTDOWN's,
 * which a RESTARTED record carries from its word 9, with take after lines;
 * the sbi word stands in for the sum, as VALUE_SBI does in a program.
 */
static const be_u8 totals_words[14] MVP_CONTROL_RODATA = {
	BE_MVP_SHUTDOWN_EXITS, 0U, BE_MVP_SHUTDOWN_IPI, BE_MVP_SHUTDOWN_TICK,
	BE_MVP_SHUTDOWN_BASE, BE_MVP_SHUTDOWN_TIME, BE_MVP_SHUTDOWN_DBCN_WRITE,
	BE_MVP_SHUTDOWN_DBCN_READ, BE_MVP_SHUTDOWN_DBCN_BYTE,
	BE_MVP_SHUTDOWN_SRST, BE_MVP_SHUTDOWN_REFUSED, BE_MVP_SHUTDOWN_LINES,
	BE_MVP_SHUTDOWN_TAKE, BE_MVP_SHUTDOWN_RING_PEAK,
};
#else
static const be_u8 values_shutdown[] = {
	BE_MVP_SHUTDOWN_EXITS, VALUE_SBI, BE_MVP_SHUTDOWN_IPI,
	BE_MVP_SHUTDOWN_TICK,
	BE_MVP_SHUTDOWN_BASE, BE_MVP_SHUTDOWN_TIME, BE_MVP_SHUTDOWN_DBCN_WRITE,
	BE_MVP_SHUTDOWN_DBCN_READ, BE_MVP_SHUTDOWN_DBCN_BYTE,
	BE_MVP_SHUTDOWN_SRST, BE_MVP_SHUTDOWN_REFUSED, BE_MVP_SHUTDOWN_LINES,
	BE_MVP_SHUTDOWN_RING_PEAK, BE_MVP_SHUTDOWN_ENTERED | VALUE_SINCE,
	VALUE_TIME | VALUE_SINCE, VALUE_END,
};
#endif
#if BE_MVP_RUN_ACCEPT_MGMT
static const be_u8 values_paused[] = {
	BE_MVP_PAUSED_BY, BE_MVP_PAUSED_EXITS, VALUE_TIME | VALUE_SINCE,
	VALUE_END,
};
#endif
#endif
_Static_assert(BE_MVP_SHUTDOWN_BASE == 1U && BE_MVP_SHUTDOWN_REFUSED == 7U &&
	       BE_MVP_SHUTDOWN_MGMT == 13U && BE_MVP_SHUTDOWN_DBCN_INPUT == 14U &&
	       BE_MVP_SHUTDOWN_TICK == 15U,
	       "the SBI classes keep their words and tick is SHUTDOWN word 15");

static be_u64 symbol_address(const be_u8 *symbol)
{
	return (be_u64)symbol;
}

/* The boot check's view of the image: its code, data, R1 input, BSS, and
 * diagnostic page, and the vector; the accepted fixture extents, which the
 * MVP's linker script no longer places, stay zero, and the ported check no
 * longer reads them (planning/mvp-m6-plan.md, D-3 and D-4). */
static void build_image_layout(struct be_r3_image_layout *layout)
{
	*layout = (struct be_r3_image_layout) {
		.entry = symbol_address(be_reset),
		.monitor_code_start = symbol_address(__be_monitor_code_start),
		.monitor_code_end = symbol_address(__be_monitor_code_end),
		.monitor_data_start = symbol_address(__be_monitor_data_start),
		.monitor_data_end = symbol_address(__be_monitor_data_end),
		.input_start = symbol_address(__be_input_start),
		.input_end = symbol_address(__be_input_end),
		.bss_start = symbol_address(__be_bss_start),
		.bss_end = symbol_address(__be_bss_end),
		.diagnostic_start = symbol_address(__be_diagnostic_start),
		.diagnostic_end = symbol_address(__be_diagnostic_end),
		.trap_vector = symbol_address(be_mvp_trap_vector),
	};
}

/*
 * The one formatter: fixed text with "%x" (hex), "%d" (decimal), and "%i"
 * (signed decimal) directives, each taking the next value.
 */
void be_mvp_line_format(struct be_mvp_line *line, const char *format,
			const be_u64 *values)
{
	char literal[2] = { '\0', '\0' };
	be_u64 index;

	for (index = 0U; index < BE_MVP_LINE_CAPACITY &&
			 format[index] != '\0'; ++index) {
		char kind = format[index + 1U];
		be_u64 value;

		if (format[index] != '%' ||
		    (kind != 'x' && kind != 'd' && kind != 'i')) {
			literal[0] = format[index];
			be_mvp_line_text(line, literal);
			continue;
		}
		value = *values++;
		++index;
		if (kind == 'x') {
			be_mvp_line_hex(line, value);
			continue;
		}
		if (kind == 'i' && (value >> 63) != 0U) {
			be_mvp_line_text(line, marker_minus);
			value = 0U - value;
		}
		be_mvp_line_decimal(line, value);
	}
}

void be_mvp_detail_line(struct be_mvp_line *line, enum be_mvp_class failure,
			be_u64 domain, be_u64 hart, const be_u64 *detail,
			be_u64 words)
{
	be_u64 values[2] = { domain, hart };

	be_mvp_line_reset(line);
	be_mvp_line_format(line, marker_detail_domain, values);
	if (words == BE_MVP_DETAIL_REGISTER_WORDS) {
		be_mvp_line_text(line, marker_detail_register);
		if (detail[0] == BE_MVP_REGISTER_HENVCFG)
			be_mvp_line_text(line, marker_register_henvcfg);
		else if (detail[0] == BE_MVP_REGISTER_HGATP)
			be_mvp_line_text(line, marker_register_hgatp);
#if defined(BE_MVP_IO_SERVICE)
		else if (detail[0] >= BE_MVP_REGISTER_UNIT &&
			 detail[0] - BE_MVP_REGISTER_UNIT <
			 BE_MVP_REGISTER_UNIT_COUNT)
			be_mvp_line_text(line, marker_register_unit[
				detail[0] - BE_MVP_REGISTER_UNIT]);
#endif
#if defined(BE_MVP_RESTART)
		else if (detail[0] >= BE_MVP_REGISTER_RESTART &&
			 detail[0] - BE_MVP_REGISTER_RESTART <
			 BE_MVP_RESTART_REGISTERS)
			be_mvp_line_text(line, marker_register_restart[
				detail[0] - BE_MVP_REGISTER_RESTART]);
#endif
		else
			be_mvp_line_text(line, be_mvp_vcsr_name(
				(be_u32)(detail[0] - BE_MVP_REGISTER_VCSR)));
		be_mvp_line_format(line, marker_detail_values, &detail[1]);
#if defined(BE_MVP_RESTART)
	} else if (words == BE_MVP_FAIL_DETAIL_WORDS) {
#else
	} else if (words == BE_MVP_DETAIL_EXIT_WORDS) {
#endif
		be_mvp_line_format(line, failure == BE_MVP_CLASS_CONTROLS ?
				   marker_detail_controls :
				   marker_detail_exit, detail);
	}
#if defined(BE_MVP_REMAP)
	/* remap (M16): a VS-domain hart's refused request, class tick. */
	else if (words == BE_MVP_REMAP_DETAIL_WORDS)
		be_mvp_line_format(line, marker_detail_request, detail);
#endif
	be_mvp_line_text(line, marker_newline);
}

#if defined(BE_MVP_PROBE_IMAGE)
long be_mvp_send_ipi(be_u64 hart)
{
	be_u64 mask;
	be_u64 base;

	if (!be_mvp_ipi_target(hart, &mask, &base))
		return BE_MVP_SBI_ERR_INVALID_PARAM;
	return be_mvp_exec_send_ipi(mask, base);
}
#endif

/*
 * Monitor lines go straight to the firmware console: hart 0 is its only
 * steady-state writer, and each domain line is written whole.
 */
static enum be_r3_error write_text(const char *text)
{
	be_u64 length = be_r3_text_length(text);

	if (length > BE_PAGE_SIZE)
		return BE_R3_ERROR_DBCN_RANGE;
	return be_mvp_exec_console_write(text, length);
}

static enum be_r3_error write_line(struct be_mvp_line *line)
{
	if (line->overflow != 0U)
		return BE_R3_ERROR_DBCN_RANGE;
	return be_mvp_exec_console_write(line->text, line->length);
}

/* Ticks since the barrier, when hart 0's run budget started. */
static be_u64 since(be_u64 time)
{
	return time >= be_mvp_ctl.start ? time - be_mvp_ctl.start : 0U;
}

/*
 * The terminal registers line (mvp/docs/log-profile.md, 4.5), which
 * measure_log() rendered at the barrier: printed once, immediately before
 * hart 0's terminal line, BE_MVP:14 or its first BE_MVP:FAIL, and never
 * before the barrier's, when it is still empty.
 */
static void log_terminal(void)
{
	if (be_mvp_log_terminal.length != 0U)
		(void)write_line(&be_mvp_log_terminal);
	be_mvp_log_terminal.length = 0U;
}

#if defined(BE_MVP_IO_SERVICE)
/* The model's command queue's entries: its 4 KiB of 16-byte commands. */
#define UNIT_CQ_ENTRIES	(BE_MVP_UNIT_CQ_BYTES / 16U)

/*
 * Hart 0's undoing of the unit's state (planning/mvp-m15-design.md, 4.8,
 * "Each failure fails closed"), before its FAIL line, while it holds that
 * state: ddtp written 0 (Off) and read until not busy; then, once the
 * command queue is on, IODIR.INVAL_DDT for every device and IOFENCE.C at
 * the queue's tail, fence w, o, the new tail, and the head read until it
 * reaches it; each wait within the bound; then the flag cleared. Called
 * only from terminal(), behind the flag's test: the one function of the
 * control role that the unit adds (the image checker's rule U6). The flag
 * is clear from the owner's start on, so a confined hart 0, whose profile
 * holds neither the model's page nor the tables' extent, never runs it.
 */
static void unit_unwind(void) __attribute__((noinline));
static void unit_unwind(void)
{
	volatile be_u64 *ddtp = (volatile be_u64 *)(void *)
		(BE_MVP_I32_ELEMENT_HPA + BE_MVP_I32_REG_DDTP);
	volatile be_u32 *cqt = (volatile be_u32 *)(void *)
		(BE_MVP_I32_ELEMENT_HPA + BE_MVP_I32_REG_CQT);
	volatile be_u32 *cqh = (volatile be_u32 *)(void *)
		(BE_MVP_I32_ELEMENT_HPA + BE_MVP_I32_REG_CQH);
	volatile be_u64 *queue = (volatile be_u64 *)(void *)
		(BE_MVP_UNIT_TABLES_HPA + BE_MVP_UNIT_CQ_OFFSET);
	be_u64 start = be_mvp_exec_read_time();
	be_u64 tail, fence, end, value;

	*ddtp = 0U;
	do
		value = *ddtp;
	while ((value & BE_MVP_I32_DDTP_BUSY) != 0U &&
	       be_mvp_exec_read_time() - start < BE_MVP_UNIT_WAIT_TICKS);
	if (be_mvp_unit.queue != 0U) {
		tail = *cqt & (UNIT_CQ_ENTRIES - 1U);
		fence = (tail + 1U) & (UNIT_CQ_ENTRIES - 1U);
		end = (fence + 1U) & (UNIT_CQ_ENTRIES - 1U);
		queue[2U * tail] = BE_MVP_I32_CMD_INVAL_DDT;
		queue[2U * tail + 1U] = 0U;
		queue[2U * fence] = BE_MVP_I32_CMD_FENCE;
		queue[2U * fence + 1U] = 0U;
		be_mvp_exec_fence_w_o();
		*cqt = (be_u32)end;
		start = be_mvp_exec_read_time();
		do
			value = *cqh;
		while (value != end &&
		       be_mvp_exec_read_time() - start <
		       BE_MVP_UNIT_WAIT_TICKS);
	}
	be_mvp_unit.flag = 0U;
}
#endif

/*
 * The single terminal path: report, request the accepted SRST shutdown
 * once, and halt. A failure while already terminal halts at once. A
 * failure that names a domain hart, or a firmware fact, adds the DETAIL
 * line its caller prepared. After the barrier, the terminal registers
 * line precedes the FAIL line.
 */
static void terminal(enum be_mvp_class failure, int request_reset)
	__attribute__((noreturn));
static void terminal(enum be_mvp_class failure, int request_reset)
{
	if (be_mvp_terminal_entered != 0U)
		be_mvp_exec_halt();
	be_mvp_terminal_entered = 1U;
#if defined(BE_MVP_IO_SERVICE)
	/* io-service (4.8): the unit's state undone first while hart 0 holds
	 * it; an abandoned arming's DETAIL. */
	if (be_mvp_unit.flag != 0U)
		unit_unwind();
	if (be_mvp_unit.abandoned != 0U) {
		be_u64 values[2] = { be_mvp_unit.arming, be_mvp_unit.ticks };

		be_mvp_line_reset(&be_mvp_detail);
		be_mvp_line_format(&be_mvp_detail, marker_detail_unit_arming,
				   values);
		be_mvp_line_text(&be_mvp_detail, marker_newline);
	}
#endif
	log_terminal();
	be_mvp_line_reset(&be_mvp_line);
	be_mvp_line_text(&be_mvp_line, marker_failure);
	be_mvp_line_text(&be_mvp_line, be_mvp_class_name(failure));
	be_mvp_line_text(&be_mvp_line, marker_newline);
	(void)write_line(&be_mvp_line);
	if (be_mvp_detail.length != 0U)
		(void)write_line(&be_mvp_detail);
#if defined(BE_MVP_IO_TEST_NOWAIT) || defined(BE_MVP_IO_TEST_END_FAIL)
	/* NOWAIT and END_FAIL (M15-3f): the shutdown held back, so that an
	 * owner that waits for no decision goes on meanwhile, or an outside
	 * event after the owner's failure has its time. */
	{
		be_u64 start = be_mvp_exec_read_time();

		while (be_mvp_exec_read_time() - start <
		       BE_MVP_IO_T_NOWAIT_TICKS)
			;
	}
#endif
	if (request_reset != 0)
		(void)be_mvp_exec_system_reset();
	(void)write_text(marker_srst);
	be_mvp_exec_halt();
}

void be_mvp_runtime_terminal(enum be_mvp_class failure)
{
	terminal(failure, 1);
}

/* A failure with one DETAIL line of hart 0's own. */
static void fail_detail(enum be_mvp_class failure, const char *format,
			const be_u64 *values) __attribute__((noreturn));
static void fail_detail(enum be_mvp_class failure, const char *format,
			const be_u64 *values)
{
	be_mvp_line_reset(&be_mvp_detail);
	be_mvp_line_format(&be_mvp_detail, format, values);
	be_mvp_line_text(&be_mvp_detail, marker_newline);
	terminal(failure, 1);
}

/* A VS domain's ring or tick protocol broken, as hart 0 saw it. */
static void fail_domain(enum be_mvp_class failure, be_u32 domain,
			be_u64 type) __attribute__((noreturn));
static void fail_domain(enum be_mvp_class failure, be_u32 domain,
			be_u64 type)
{
	be_u64 values[3] = { domain, be_mvp_bindings[domain].hart, type };

	fail_detail(failure, marker_detail_record, values);
}

static void emit_text(const char *text)
{
	if (write_text(text) != BE_R3_ERROR_NONE)
		be_mvp_runtime_terminal(BE_MVP_CLASS_CONSOLE);
}

static void emit_line(void)
{
	be_mvp_line_text(&be_mvp_line, marker_newline);
	if (write_line(&be_mvp_line) != BE_R3_ERROR_NONE)
		be_mvp_runtime_terminal(BE_MVP_CLASS_CONSOLE);
}

static void line_start(const char *format, const be_u64 *values)
{
	be_mvp_line_reset(&be_mvp_line);
	be_mvp_line_format(&be_mvp_line, format, values);
}

static void emit(const char *format, const be_u64 *values)
{
	line_start(format, values);
	emit_line();
}

static void boot_fail(void) __attribute__((noreturn));
static void boot_fail(void)
{
	be_mvp_runtime_terminal(BE_MVP_CLASS_BOOT);
}

#if defined(BE_MVP_IO_SERVICE)
/* A failed step of hart 0's part of the handoff (4.8): its DETAIL, class
 * boot; the terminal path undoes the unit's state first. */
static void unit_failed(const struct be_mvp_unit_failure *failure)
	__attribute__((noreturn, noinline));
static void unit_failed(const struct be_mvp_unit_failure *failure)
{
	be_u64 values[3] = { failure->step, failure->value, failure->wanted };

	fail_detail(BE_MVP_CLASS_BOOT, marker_detail_unit_step, values);
}
#endif

/*
 * The MVP region (Plan revision M0-A.1) holds every MVP static. The accepted
 * entry clears only the accepted BSS, so hart 0 first checks that the linked
 * region is the layout's and clears the region's BSS, before any MVP static
 * is used and long before the barrier publishes anything a domain hart
 * reads; a region other than the layout's fails closed.
 */
static void clear_mvp_bss(void)
{
	volatile be_u64 *word = (volatile be_u64 *)(void *)__be_mvp_bss_start;
	be_u64 start = symbol_address(__be_mvp_bss_start);
	be_u64 end = symbol_address(__be_mvp_bss_end);
	be_u64 region_end = symbol_address(__be_mvp_region_end);
	be_u64 index;

	if (symbol_address(__be_mvp_region_start) != BE_MVP_REGION_HPA ||
	    region_end > BE_MVP_REGION_HPA + BE_MVP_REGION_BYTES ||
	    start < BE_MVP_REGION_HPA || end < start || end > region_end ||
	    ((start | end) & (sizeof(be_u64) - 1U)) != 0U)
		boot_fail();
	for (index = 0U; index < (end - start) / sizeof(be_u64); ++index)
		word[index] = 0U;
}

static void line_hex(struct be_mvp_line *line, const be_u8 *bytes,
		     be_u64 count);

/*
 * The MVP core profile (planning/mvp-m6-plan.md, D-1 to D-3): the image's
 * inventory and proposal copied, validated, sealed, and derived through
 * the ported R1 mechanism; the G-stage builder's inputs taken from the
 * derived roots alone, which must be what the image links (each domain's
 * window, pool, VMID, and hart, its binding, and the pages or the
 * channel), and each derived root's console input grant 0 or 1
 * (planning/mvp-m7-plan.md, D-5); then BE_MVP:00 CONFIG_SEALED with the
 * inventory's and the sealed authorities' counts, the derived roots, the
 * control hart and the domains', and the identity (Q6), which hart 0
 * keeps for the log's core-identity record. Any failure fails closed,
 * boot, before any hart starts.
 */
static void seal_config(void)
{
	struct be_runtime *runtime = &be_mvp_runtime;
	be_u64 values[6];
	be_u64 count = 0U;
	be_u64 grants = 0U;
	be_u32 domain;
	int agree;

	*runtime = (struct be_runtime)BE_RUNTIME_INITIALIZER;
	if (be_runtime_copy_inventory(runtime, &be_mvp_inventory) !=
		    BE_RUNTIME_OK ||
	    be_runtime_copy_proposal(runtime, &be_mvp_proposal) !=
		    BE_RUNTIME_OK ||
	    be_runtime_validate(runtime) != BE_RUNTIME_OK ||
	    be_runtime_seal(runtime) != BE_RUNTIME_OK ||
	    be_runtime_derive(runtime) != BE_RUNTIME_OK ||
	    !be_mvp_core_gstage(&runtime->canonical, &runtime->enforcement,
				be_mvp_sealed_descs, be_mvp_sealed_pages,
				&count) ||
	    !be_mvp_core_console(&runtime->enforcement, &grants))
		boot_fail();
	agree = be_mvp_core_same(be_mvp_sealed_descs, be_mvp_descs,
				 sizeof(be_mvp_descs));
	for (domain = 0U; domain < BE_MVP_DOMAINS; ++domain)
		agree &= be_mvp_bindings[domain].hart ==
				 be_mvp_sealed_descs[domain].hart &&
			 be_mvp_bindings[domain].vmid ==
				 be_mvp_sealed_descs[domain].vmid &&
			 be_mvp_bindings[domain].root ==
				 be_mvp_sealed_descs[domain].pool_pa;
#if BE_MVP_RUN_PAGES
	agree &= count == BE_MVP_SCENARIO_PAGES &&
		 be_mvp_core_same(be_mvp_sealed_pages, be_mvp_pages,
				  sizeof(be_mvp_pages));
#else
	if (count == 1U && be_mvp_sealed_pages[0].kind == BE_MVP_PAGE_CHANNEL &&
	    be_mvp_sealed_pages[0].writer < BE_MVP_DOMAINS &&
	    be_mvp_sealed_pages[0].reader < BE_MVP_DOMAINS) {
		const struct be_mvp_gstage_page *page = &be_mvp_sealed_pages[0];

		be_mvp_sealed_channel = (struct be_mvp_gstage_channel){
			page->gpa, page->hpa, page->bytes, page->writer,
			page->reader, page->rights[page->writer],
			page->rights[page->reader],
		};
	}
	agree &= count <= 1U &&
		 be_mvp_core_same(&be_mvp_sealed_channel, &be_mvp_channel,
				  sizeof(be_mvp_channel));
#endif
	if (!agree)
		boot_fail();
	be_mvp_core_identity(&runtime->inventory, &runtime->proposal,
			     be_mvp_sealed_identity);
	values[0] = runtime->inventory.resource_count;
	values[1] = runtime->canonical.authority_count;
	values[2] = runtime->enforcement.root_count;
	values[3] = runtime->canonical.hart_id;
	values[4] = runtime->canonical.domains[0].hart_id;
	values[5] = runtime->canonical.domains[1].hart_id;
	line_start(marker_sealed, values);
	line_hex(&be_mvp_line, be_mvp_sealed_identity, sizeof(be_u64));
	emit_line();
}

/*
 * The scenario: its name, binding, and outbound ring (mvp-scenario.h); and
 * the MVP region and the flat image (mvp-layout.h).
 */
static void scenario_line(void)
{
#if defined(BE_MVP_PROBE_IMAGE)
	be_u64 values[8] = {
		BE_MVP_RUN_DOMAINS, BE_MVP_CONTROL_HART,
		be_mvp_bindings[0].hart, BE_MVP_SCENARIO_HARTS,
		BE_MVP_RUN_OUTBOUND_BYTES, BE_MVP_REGION_HPA,
		BE_MVP_REGION_BYTES, BE_MVP_IMAGE_BYTES,
	};
#else
	be_u64 values[9] = {
		BE_MVP_DOMAINS, BE_MVP_CONTROL_HART, be_mvp_bindings[0].hart,
		be_mvp_bindings[1].hart, BE_MVP_SCENARIO_HARTS,
		BE_MVP_RUN_OUTBOUND_BYTES, BE_MVP_REGION_HPA,
		BE_MVP_REGION_BYTES, BE_MVP_IMAGE_BYTES,
	};
#endif

	emit(marker_scenario, values);
}

#if defined(BE_MVP_BOUNDARY)
static void line_hex(struct be_mvp_line *line, const be_u8 *bytes,
		     be_u64 count);

/*
 * A boundary-on image's firmware probe (M11-7; planning/mvp-m11-plan.md,
 * D-3 "Pairing", D-6 step 2, D-8): HSM, IPI, and the domain commit
 * extension; the status of harts 1 and 2 alone, the layout's VS-domain
 * harts, both STOPPED, since the firmware answers for no hart outside hart
 * 0's OpenSBI domain; no hart STARTED, since the tree restricts the cold
 * boot to hart 0 and the shim has no start rule; then, if the extension
 * answered, the configuration identity the firmware read from its device
 * tree, word by word, against the image's own. BE_MVP:02 shows the probe,
 * both statuses, and the identity read, or none. A census failure is the
 * firmware class, as in a boundary-off image; then a missing extension, a
 * read error, or another identity is the boundary class, before any hart
 * starts.
 */
static void probe_firmware(void)
{
	struct be_mvp_hsm_census census;
	be_u64 values[3] = { 0U, 0U, 0U };
	be_u64 words[BE_MVP_BOUNDARY_IDENTITY_WORDS] = { 0U, 0U, 0U, 0U };
	long errors[BE_MVP_BOUNDARY_IDENTITY_WORDS] = {
		BE_R0_SBI_ERR_FAILED, BE_R0_SBI_ERR_FAILED,
		BE_R0_SBI_ERR_FAILED, BE_R0_SBI_ERR_FAILED,
	};
	be_u8 identity[BE_MVP_BOUNDARY_IDENTITY_BYTES];
	be_u64 detail[3];
	enum be_mvp_class verdict;
	be_u64 failed;
	be_u64 index;
	be_u64 hart;
	int ok;

	ok = be_mvp_exec_sbi_probe(BE_MVP_FW_EID_HSM, &values[0]) ==
		     BE_R0_SBI_SUCCESS &&
	     be_mvp_exec_sbi_probe(BE_MVP_FW_EID_IPI, &values[1]) ==
		     BE_R0_SBI_SUCCESS &&
	     values[0] != 0U && values[1] != 0U;
	if (be_mvp_exec_sbi_probe(BE_MVP_BOUNDARY_EID, &values[2]) !=
	    BE_R0_SBI_SUCCESS)
		values[2] = 0U;
	be_mvp_hsm_census_init(&census, be_mvp_bindings[0].hart,
			       be_mvp_bindings[1].hart);
	line_start(marker_firmware, values);
	for (hart = 1U; hart <= 2U; ++hart) {
		be_u64 pair[2] = { hart, ~BE_U64_C(0) };
		long error = be_mvp_exec_hart_status(hart, &pair[1]);

		if (!be_mvp_hsm_census_add(&census, hart, error, pair[1]))
			ok = 0;
		if (error != BE_MVP_SBI_SUCCESS)
			pair[1] = (be_u64)error;
		be_mvp_line_format(&be_mvp_line, hart == 1U ?
				   marker_status_first : marker_status_next,
				   pair);
	}
	if (!be_mvp_boundary_census(&census))
		ok = 0;
	be_mvp_line_text(&be_mvp_line, marker_started_none);
	/* The reads stop at the first error; index counts those that read. */
	for (index = 0U; values[2] != 0U &&
	     index < BE_MVP_BOUNDARY_IDENTITY_WORDS; ++index) {
		errors[index] = be_mvp_exec_boundary_identity(index,
							      &words[index]);
		if (errors[index] != BE_MVP_SBI_SUCCESS)
			break;
	}
	verdict = be_mvp_boundary_check(values[2], errors, words,
					be_mvp_partition_identity, &failed);
	be_mvp_line_text(&be_mvp_line, marker_boundary_identity);
	if (index == BE_MVP_BOUNDARY_IDENTITY_WORDS) {
		be_mvp_boundary_bytes(words, identity);
		line_hex(&be_mvp_line, identity, sizeof(identity));
	} else {
		be_mvp_line_text(&be_mvp_line, marker_boundary_none);
	}
	emit_line();
	if (!ok)
		be_mvp_runtime_terminal(BE_MVP_CLASS_FIRMWARE);
	if (verdict == BE_MVP_CLASS_NONE)
		return;
	if (index == BE_MVP_BOUNDARY_IDENTITY_WORDS) {
		/* Read whole, but another image's: the image's own, in full. */
		be_mvp_line_reset(&be_mvp_detail);
		be_mvp_line_text(&be_mvp_detail, marker_boundary_expected);
		line_hex(&be_mvp_detail, be_mvp_partition_identity,
			 sizeof(be_mvp_partition_identity));
		be_mvp_line_text(&be_mvp_detail, marker_newline);
		be_mvp_runtime_terminal(BE_MVP_CLASS_BOUNDARY);
	}
	detail[0] = values[2];
	detail[1] = failed;
	detail[2] = values[2] != 0U ? (be_u64)errors[failed] : 0U;
	fail_detail(BE_MVP_CLASS_BOUNDARY, marker_boundary_word, detail);
}
#else
/*
 * The firmware's HSM and IPI through the accepted probe helper, and every
 * other hart's state (BE_MVP:02, each status or error as found, then the
 * one STARTED hart or none; Plan revision M0-A.2): both domain harts
 * STOPPED, and every other hart STOPPED but for at most one STARTED hart,
 * the boot hart the shim's start rule left parked. The domain harts are
 * the run's, as BE_MVP:01 names them: domain 0's alone in the probe
 * images, which start no other. A missing extension, an
 * error, any other state, a STARTED domain hart, or a second STARTED hart
 * then fails closed. Whether a domain's hart exists is the firmware's to
 * say, at its start; a domain hart beyond the platform's harts is not
 * among the statuses.
 */
static void probe_firmware(void)
{
	struct be_mvp_hsm_census census;
	be_u64 values[2] = { 0U, 0U };
	be_u64 hart;
	int ok;

	ok = be_mvp_exec_sbi_probe(BE_MVP_FW_EID_HSM, &values[0]) ==
		     BE_R0_SBI_SUCCESS &&
	     be_mvp_exec_sbi_probe(BE_MVP_FW_EID_IPI, &values[1]) ==
		     BE_R0_SBI_SUCCESS &&
	     values[0] != 0U && values[1] != 0U;
	be_mvp_hsm_census_init(&census, be_mvp_bindings[0].hart,
			       BE_MVP_RUN_DOMAINS > 1U ?
			       be_mvp_bindings[1].hart : BE_MVP_HSM_NONE);
	line_start(marker_firmware, values);
#if defined(BE_MVP_RUN_PROBE_PLATFORM)
	/* probe-platform's hsm line: the same statuses, a fact either way. */
	be_mvp_line_reset(&be_mvp_detail);
	be_mvp_line_text(&be_mvp_detail, marker_probe_hsm);
#endif
	for (hart = 1U; hart < BE_MVP_SCENARIO_HARTS; ++hart) {
		be_u64 pair[2] = { hart, ~BE_U64_C(0) };
		long error = be_mvp_exec_hart_status(hart, &pair[1]);

		if (!be_mvp_hsm_census_add(&census, hart, error, pair[1]))
			ok = 0;
		if (error != BE_MVP_SBI_SUCCESS)
			pair[1] = (be_u64)error;
		be_mvp_line_format(&be_mvp_line, hart == 1U ?
				   marker_status_first : marker_status_next,
				   pair);
#if defined(BE_MVP_RUN_PROBE_PLATFORM)
		be_mvp_line_format(&be_mvp_detail, hart == 1U ?
				   marker_status_first : marker_status_next,
				   pair);
#endif
	}
	if (census.started == BE_MVP_HSM_NONE)
		be_mvp_line_text(&be_mvp_line, marker_started_none);
	else
		be_mvp_line_format(&be_mvp_line, marker_started_hart,
				   &census.started);
	emit_line();
#if defined(BE_MVP_RUN_PROBE_PLATFORM)
	be_mvp_line_text(&be_mvp_detail, marker_newline);
	if (write_line(&be_mvp_detail) != BE_R3_ERROR_NONE)
		be_mvp_runtime_terminal(BE_MVP_CLASS_CONSOLE);
	be_mvp_line_reset(&be_mvp_detail);
#endif
	if (!ok)
		be_mvp_runtime_terminal(BE_MVP_CLASS_FIRMWARE);
}
#endif

/*
 * henvcfg first: a CPU without Sstc fails closed before any domain hart is
 * armed or hart 0's budget is written.
 */
static void probe_sstc(void)
{
	be_u64 henvcfg = be_mvp_exec_arm_stce();
	enum be_mvp_class failure = be_mvp_stce_class(henvcfg);

	if (failure != BE_MVP_CLASS_NONE)
		fail_detail(failure, marker_detail_henvcfg, &henvcfg);
}

#if !BE_MVP_RUN_PAGES
/* One root's channel page, as the record the derived roots give declares
 * it for that domain: all zero without a channel. */
static struct be_mvp_gstage_root_page channel_page(be_u32 domain)
{
	struct be_mvp_gstage_root_page page = { 0U, 0U, 0U, 0U };

	if (be_mvp_sealed_channel.bytes == 0U)
		return page;
	page.gpa = be_mvp_sealed_channel.gpa;
	page.hpa = be_mvp_sealed_channel.hpa;
	page.bytes = be_mvp_sealed_channel.bytes;
	if (domain == be_mvp_sealed_channel.writer_domain)
		page.rights = be_mvp_sealed_channel.writer_rights;
	else if (domain == be_mvp_sealed_channel.reader_domain)
		page.rights = be_mvp_sealed_channel.reader_rights;
	return page;
}
#endif

/* Bytes as lower-case hex digits, two per byte: the configuration
 * identity, or a digest. */
static void line_hex(struct be_mvp_line *line, const be_u8 *bytes,
		     be_u64 count)
{
	static const char digits[] MVP_CONTROL_RODATA = "0123456789abcdef";
	char pair[3] = { '\0', '\0', '\0' };
	be_u64 index;

	for (index = 0U; index < count; ++index) {
		pair[0] = digits[bytes[index] >> 4];
		pair[1] = digits[bytes[index] & 0xfU];
		be_mvp_line_text(line, pair);
	}
}

#if !BE_MVP_RUN_PAGES
/*
 * The channel check (planning/mvp-m1-plan.md, "G-stage and VMIDs") in place
 * of M0's pair check, whose rules it applies: every page the two walked
 * roots share is the declared channel page with its declared rights, and
 * nothing else. With a channel, BE_MVP:03 CHANNEL_CHECKED then shows the
 * walked page, both level-0 pages and leaves, and the configuration
 * identity; a refusal that names a root adds its DETAIL line.
 */
static void check_channel(void)
{
	struct be_mvp_gstage_refusal refusal;
#if BE_MVP_RUN_CHANNELS
	const struct be_mvp_gstage_leaf *writer;
	const struct be_mvp_gstage_leaf *reader;
	be_u64 values[9];
#endif

	if (be_mvp_gstage_channel_check(be_mvp_maps, be_mvp_leaves,
					&be_mvp_sealed_channel, &refusal) !=
	    BE_MVP_GSTAGE_OK) {
#if BE_MVP_RUN_CHANNELS
		if (refusal.domain < BE_MVP_DOMAINS) {
			be_u64 detail[4] = { refusal.domain, refusal.hart,
					     refusal.walked,
					     refusal.declared };

			fail_detail(BE_MVP_CLASS_GSTAGE, marker_detail_channel,
				    detail);
		}
#endif
		be_mvp_runtime_terminal(BE_MVP_CLASS_GSTAGE);
	}
#if BE_MVP_RUN_CHANNELS
	writer = &be_mvp_leaves[be_mvp_sealed_channel.writer_domain];
	reader = &be_mvp_leaves[be_mvp_sealed_channel.reader_domain];
	values[0] = be_mvp_sealed_channel.writer_domain;
	values[1] = be_mvp_sealed_channel.reader_domain;
	values[2] = writer->gpa;
	values[3] = writer->hpa;
	values[4] = writer->bytes;
	values[5] = be_mvp_leaves[0].l0_pa;
	values[6] = be_mvp_leaves[1].l0_pa;
	values[7] = writer->pte;
	values[8] = reader->pte;
	line_start(marker_channel, values);
	line_hex(&be_mvp_line, be_mvp_config_identity,
		 sizeof(be_mvp_config_identity));
	emit_line();
#endif
}
#elif !defined(BE_MVP_REMAP)
/*
 * The page check (planning/mvp-m2-plan.md, "G-stage and VMIDs") in place
 * of M0's pair check, whose rules it applies: every page the two walked
 * roots map beside their windows is a declared page with its declared
 * rights in each, and a page a domain has no rights on has no leaf in its
 * root. A refusal fails gstage, with a DETAIL line when it names a root.
 * Then one BE_MVP:03 PAGE_CHECKED per page shows the walked page, both
 * roots' level-0 pages, its endpoints' leaves, and the configuration
 * identity. Each domain hart's denial path is given its root's walked
 * leaves of every page (publish_blocks()).
 */
static void check_pages(void)
{
	struct be_mvp_gstage_refusal refusal;
	be_u64 index;

	if (be_mvp_gstage_page_check(be_mvp_maps, be_mvp_page_leaves,
				     be_mvp_sealed_pages, BE_MVP_SCENARIO_PAGES,
				     &refusal) != BE_MVP_GSTAGE_OK) {
		if (refusal.domain < BE_MVP_DOMAINS) {
			be_u64 detail[5] = { refusal.page, refusal.domain,
					     refusal.hart, refusal.walked,
					     refusal.declared };

			fail_detail(BE_MVP_CLASS_GSTAGE, marker_detail_page,
				    detail);
		}
		be_mvp_runtime_terminal(BE_MVP_CLASS_GSTAGE);
	}
	for (index = 0U; index < BE_MVP_SCENARIO_PAGES; ++index) {
		const struct be_mvp_gstage_page *page =
			&be_mvp_sealed_pages[index];
		const struct be_mvp_gstage_leaf *reader =
			&be_mvp_page_leaves[page->reader].page[index];
		be_u64 values[11];
		be_u64 count = 0U;

		values[count++] = index;
		if (page->kind == BE_MVP_PAGE_CHANNEL)
			values[count++] = page->writer;
		values[count++] = page->reader;
		values[count++] = reader->gpa;
		values[count++] = reader->hpa;
		values[count++] = reader->bytes;
		values[count++] = be_mvp_maps[0].pool_pa +
				  BE_MVP_GSTAGE_L0_OFFSET;
		values[count++] = be_mvp_maps[1].pool_pa +
				  BE_MVP_GSTAGE_L0_OFFSET;
		if (page->kind == BE_MVP_PAGE_CHANNEL)
			values[count++] =
				be_mvp_page_leaves[page->writer].page[index]
					.pte;
		values[count] = reader->pte;
		line_start(page->kind == BE_MVP_PAGE_CHANNEL ?
			   marker_page_channel : marker_page_secret, values);
		line_hex(&be_mvp_line, be_mvp_config_identity,
			 sizeof(be_mvp_config_identity));
		emit_line();
	}
}
#endif

#if defined(BE_MVP_IO_SERVICE)
/*
 * io-service's walk of one root (planning/mvp-m15-design.md, 4.2): its
 * unit owner's root gains BAR0's leaves in its pool's two spare pages, at
 * BAR0's address, which is both its GPA and its HPA, and is then walked
 * whole with them; the other root is walked as every root with pages is,
 * whose rules refuse any other root entry.
 */
static enum be_mvp_gstage_error walk_root(be_u32 domain,
					  const struct be_mvp_gstage_desc *desc,
					  be_u8 *pool)
{
	static const struct be_mvp_unit_extent unit = {
		BE_MVP_UNIT_BAR_GPA, BE_MVP_UNIT_BAR_GPA, BE_MVP_UNIT_BAR_BYTES,
	};
	enum be_mvp_gstage_error error;

#if defined(BE_MVP_IO_TEST_SERVED_GATE)
	/* A SERVED_GATE test image (M15-3f): the served VS domain's root
	 * entry 0, after its walk. */
	if (domain != BE_MVP_UNIT_OWNER_DOMAIN) {
		error = be_mvp_gstage_walk_pages(desc, be_mvp_sealed_pages,
						 BE_MVP_SCENARIO_PAGES, pool,
						 BE_MVP_GUEST_POOL_BYTES,
						 &be_mvp_maps[domain],
						 &be_mvp_page_leaves[domain]);
		if (error == BE_MVP_GSTAGE_OK &&
		    !be_mvp_io_test_served_root(pool))
			error = BE_MVP_GSTAGE_ROOT;
		return error;
	}
#elif !defined(BE_MVP_IO_TEST_LEAF_SERVED)
	/* A LEAF_SERVED test image (M15-3f) leaves this out: the served VS
	 * domain's root gains BAR0's leaves too, built and walked as the
	 * owner's. */
	if (domain != BE_MVP_UNIT_OWNER_DOMAIN)
		return be_mvp_gstage_walk_pages(desc, be_mvp_sealed_pages,
						BE_MVP_SCENARIO_PAGES, pool,
						BE_MVP_GUEST_POOL_BYTES,
						&be_mvp_maps[domain],
						&be_mvp_page_leaves[domain]);
#endif
	error = be_mvp_gstage_build_unit(desc, &unit, pool,
					 BE_MVP_GUEST_POOL_BYTES);
	if (error != BE_MVP_GSTAGE_OK)
		return error;
#if defined(BE_MVP_IO_TEST_OWNER_ROOT)
	/* A PASS, LEAF_MODEL, LEAF_TABLES, or OWNER_ALIAS test image: the
	 * owner's root entries 0 and 4. */
	error = be_mvp_gstage_walk_unit(desc, be_mvp_sealed_pages,
					BE_MVP_SCENARIO_PAGES, &unit, pool,
					BE_MVP_GUEST_POOL_BYTES,
					&be_mvp_maps[domain],
					&be_mvp_page_leaves[domain]);
	if (error == BE_MVP_GSTAGE_OK && domain == BE_MVP_UNIT_OWNER_DOMAIN &&
	    !be_mvp_io_test_root(pool))
		error = BE_MVP_GSTAGE_ROOT;
	return error;
#else
	return be_mvp_gstage_walk_unit(desc, be_mvp_sealed_pages,
				       BE_MVP_SCENARIO_PAGES, &unit, pool,
				       BE_MVP_GUEST_POOL_BYTES,
				       &be_mvp_maps[domain],
				       &be_mvp_page_leaves[domain]);
#endif
}
#endif

#if defined(BE_MVP_REMAP)
/*
 * A refusal at boot (planning/mvp-m16-design.md, 4.3; check 1, the counts,
 * is a static assertion): gstage, its DETAIL naming the check, the state
 * (check 6: the change, from 1), the VS domain, and the page, each field
 * that the check does not name at its bound (the states', the VS domains',
 * or the pages' maximum), and the value found with the one wanted. No hart
 * starts.
 */
#define REMAP_NO_STATE		BE_MVP_REMAP_STATES_MAX
#define REMAP_NO_DOMAIN		BE_MVP_DOMAINS
#define REMAP_NO_PAGE		BE_MVP_PAGES_MAX
/* A page record's frame: its words before the rights. */
#define REMAP_FRAME_WORDS \
	(__builtin_offsetof(struct be_mvp_gstage_page, rights) / sizeof(be_u64))
_Static_assert(REMAP_FRAME_WORDS == 6U, "a page's frame is six words");

static void remap_fail(be_u64 check, be_u64 state, be_u64 domain,
		       be_u64 page, be_u64 value, be_u64 wanted)
	__attribute__((noreturn));
static void remap_fail(be_u64 check, be_u64 state, be_u64 domain,
		       be_u64 page, be_u64 value, be_u64 wanted)
{
	be_u64 values[6] = { check, state, domain, page, value, wanted };

	fail_detail(BE_MVP_CLASS_GSTAGE, marker_detail_states, values);
}

/* Whether states @s and @t give VS domain @d the same rights on each page. */
static int remap_same(be_u64 s, be_u64 t, be_u64 d)
{
	be_u64 page;

	for (page = 0U; page < BE_MVP_SCENARIO_PAGES; ++page)
		if (remap_pages[s][page].rights[d] !=
		    remap_pages[t][page].rights[d])
			return 0;
	return 1;
}

/* What VS domain @d's rights do from state @from to @to: 0, it only loses
 * (a withdrawal); 1, it only gains (a give); 2, both. */
static be_u64 remap_kind(be_u64 from, be_u64 to, be_u64 d)
{
	be_u64 lost = 0U;
	be_u64 gained = 0U;
	be_u64 page;

	for (page = 0U; page < BE_MVP_SCENARIO_PAGES; ++page) {
		be_u64 before = remap_pages[from][page].rights[d];
		be_u64 after = remap_pages[to][page].rights[d];

		lost |= before & ~after;
		gained |= after & ~before;
	}
	return gained == 0U ? 0U : lost == 0U ? 1U : 2U;
}

/* VS domain @d's extent apart from the @bytes at @base (check 5). */
static void remap_apart(be_u64 d, be_u64 base, be_u64 bytes)
{
	const struct be_mvp_remap_extent *extent = &remap_extents[d];

	if (extent->hpa < base + bytes && base < extent->hpa + extent->bytes)
		remap_fail(5U, REMAP_NO_STATE, d, REMAP_NO_PAGE, extent->hpa,
			   base);
}

/*
 * The generated tables against the sealed configuration (4.3), before the
 * pool roots are built from the state at boot's pages. (2) Each state's
 * pages have the sealed pages' frames, and rights that are 0, read, or read
 * and write, within the sealed rights; (3) each sealed right is some
 * state's. (4) State 0 names root 0 for each VS domain; two states name one
 * root for a VS domain exactly when they give it the same rights; the
 * roots are dense, and a root past them has no hgatp; a VS domain with
 * more than one root has an extent of their size, and one with one root
 * none. (5) Each extent is aligned to its size, and apart from the image,
 * the staging, the windows, the pools, the pages, and the other extent.
 * (6) The changes run from state 0, each from the state that the one before
 * reached, to another; their ticks rise from 1, each at least the bound
 * times the steps of the change before after it; each changed VS domain
 * only loses or only gains; and every change has a step. Then hart 0's
 * sealed record, with each change's steps: every withdrawal, in VS domain
 * order, then every give.
 */
static void remap_tables(void)
{
	be_u64 s;
	be_u64 t;
	be_u64 d;
	be_u64 p;
	be_u64 c;
	be_u64 k;

	for (s = 0U; s < BE_MVP_SCENARIO_STATES; ++s)
		for (p = 0U; p < BE_MVP_SCENARIO_PAGES; ++p) {
			const be_u64 *mine = (const be_u64 *)(const void *)
				&remap_pages[s][p];
			const be_u64 *sealed = (const be_u64 *)(const void *)
				&be_mvp_sealed_pages[p];

			for (k = 0U; k < REMAP_FRAME_WORDS; ++k)
				if (mine[k] != sealed[k])
					remap_fail(2U, s, REMAP_NO_DOMAIN, p,
						   mine[k], sealed[k]);
			for (d = 0U; d < BE_MVP_DOMAINS; ++d) {
				be_u64 rights = remap_pages[s][p].rights[d];
				be_u64 most = be_mvp_sealed_pages[p].rights[d];

#if defined(BE_MVP_REMAP_TEST_NO_STATE_CHECK)
				/* A control's seeded defect (5.3): check 2's
				 * union left out. */
				most = ~BE_U64_C(0);
#endif

				if ((rights != 0U &&
				     rights != BE_MVP_GSTAGE_RIGHT_READ &&
				     rights != (BE_MVP_GSTAGE_RIGHT_READ |
						BE_MVP_GSTAGE_RIGHT_WRITE)) ||
				    (rights & ~most) != 0U)
					remap_fail(2U, s, d, p, rights, most);
			}
		}
#if !defined(BE_MVP_REMAP_TEST_NO_STATE_CHECK)
	for (p = 0U; p < BE_MVP_SCENARIO_PAGES; ++p)
		for (d = 0U; d < BE_MVP_DOMAINS; ++d) {
			be_u64 some = 0U;

			for (s = 0U; s < BE_MVP_SCENARIO_STATES; ++s)
				some |= remap_pages[s][p].rights[d];
			if (some != be_mvp_sealed_pages[p].rights[d])
				remap_fail(3U, REMAP_NO_STATE, d, p, some,
					   be_mvp_sealed_pages[p].rights[d]);
		}
#endif
	for (d = 0U; d < BE_MVP_DOMAINS; ++d) {
		be_u64 roots = 1U;
		be_u64 bytes;

		for (s = 0U; s < BE_MVP_SCENARIO_STATES; ++s) {
			be_u64 root = remap_roots[s][d];

			if ((s == 0U && root != 0U) ||
			    root >= BE_MVP_REMAP_ROOTS_MAX)
				remap_fail(4U, s, d, REMAP_NO_PAGE, root, 0U);
			if (root >= roots)
				roots = root + 1U;
#if !defined(BE_MVP_REMAP_TEST_NO_STATE_CHECK)
			for (t = 0U; t < s; ++t)
				if ((root == remap_roots[t][d]) !=
				    remap_same(s, t, d))
					remap_fail(4U, s, d, REMAP_NO_PAGE,
						   root, remap_roots[t][d]);
#else
			(void)remap_same;
#endif
		}
		for (k = 0U; k < BE_MVP_REMAP_ROOTS_MAX; ++k) {
			int named = 0;

			for (s = 0U; s < BE_MVP_SCENARIO_STATES; ++s)
				named |= remap_roots[s][d] == k;
			if (named != (k < roots) ||
			    (k >= roots && remap_root_hgatp[k][d] != 0U))
				remap_fail(4U, REMAP_NO_STATE, d, REMAP_NO_PAGE,
					   k, roots);
		}
		bytes = roots == 1U ? 0U : roots == 2U ?
			BE_MVP_REMAP_EXTENT_SMALL : BE_MVP_REMAP_EXTENT_LARGE;
		if (remap_extents[d].bytes != bytes ||
		    (bytes == 0U && remap_extents[d].hpa != 0U))
			remap_fail(4U, REMAP_NO_STATE, d, REMAP_NO_PAGE,
				   remap_extents[d].bytes, bytes);
		remap_boot.roots[d] = roots;
	}
	for (d = 0U; d < BE_MVP_DOMAINS; ++d) {
		const struct be_mvp_remap_extent *extent = &remap_extents[d];

		if (extent->bytes == 0U)
			continue;
		if ((extent->hpa & (extent->bytes - 1U)) != 0U ||
		    extent->hpa >= BE_MVP_GSTAGE_PA_LIMIT - extent->bytes)
			remap_fail(5U, REMAP_NO_STATE, d, REMAP_NO_PAGE,
				   extent->hpa, extent->bytes);
		remap_apart(d, BE_MVP_MONITOR_HPA, BE_MVP_IMAGE_BYTES);
		remap_apart(d, BE_MVP_STAGING_HPA, BE_MVP_STAGING_BYTES);
		for (t = 0U; t < BE_MVP_DOMAINS; ++t) {
			remap_apart(d, be_mvp_sealed_descs[t].hpa_base,
				    be_mvp_sealed_descs[t].size);
			remap_apart(d, be_mvp_sealed_descs[t].pool_pa,
				    BE_MVP_GUEST_POOL_BYTES);
			if (t != d)
				remap_apart(d, remap_extents[t].hpa,
					    remap_extents[t].bytes);
		}
		for (p = 0U; p < BE_MVP_SCENARIO_PAGES; ++p)
			remap_apart(d, be_mvp_sealed_pages[p].hpa,
				    be_mvp_sealed_pages[p].bytes);
	}
	for (c = 0U; c < BE_MVP_SCENARIO_CHANGES; ++c) {
		const struct be_mvp_remap_change *change = &remap_changes[c];
		be_u64 from = c == 0U ? 0U : remap_changes[c - 1U].to;
		be_u64 least = c == 0U ? 1U : remap_changes[c - 1U].tick +
			BE_MVP_REMAP_BOUND * remap_sealed.steps[c - 1U];
		be_u64 steps = 0U;
		be_u64 give;

		if (change->from != from)
			remap_fail(6U, c + 1U, REMAP_NO_DOMAIN, REMAP_NO_PAGE,
				   change->from, from);
		if (change->to >= BE_MVP_SCENARIO_STATES || change->to == from)
			remap_fail(6U, c + 1U, REMAP_NO_DOMAIN, REMAP_NO_PAGE,
				   change->to, from);
		if (change->tick < least)
			remap_fail(6U, c + 1U, REMAP_NO_DOMAIN, REMAP_NO_PAGE,
				   change->tick, least);
#if defined(BE_MVP_REMAP_TEST_GIVE_FIRST)
		/* A control's seeded defect (5.3): every give before every
		 * withdrawal, each later step held REMAP_TEST_HOLD passes
		 * (remap_advance(), control_loop()). */
		for (give = 2U; give-- > 0U;)
#else
		for (give = 0U; give < 2U; ++give)
#endif
			for (d = 0U; d < BE_MVP_DOMAINS; ++d) {
				be_u64 kind;

				if (remap_roots[from][d] ==
				    remap_roots[change->to][d])
					continue;
				kind = remap_kind(from, change->to, d);
				if (kind > 1U)
					remap_fail(6U, c + 1U, d, REMAP_NO_PAGE,
						   kind, give);
				if (kind != give)
					continue;
				remap_sealed.step[c][steps].domain = d;
				remap_sealed.step[c][steps].give = give;
				++steps;
			}
		if (steps == 0U)
			remap_fail(6U, c + 1U, REMAP_NO_DOMAIN, REMAP_NO_PAGE,
				   0U, 1U);
		remap_sealed.steps[c] = steps;
	}
	(void)memcpy(remap_sealed.pages, remap_pages, sizeof(remap_pages));
	(void)memcpy(remap_sealed.change, remap_changes,
		     sizeof(remap_changes));
	for (s = 0U; s < BE_MVP_SCENARIO_STATES; ++s)
		for (d = 0U; d < BE_MVP_DOMAINS; ++d)
			remap_sealed.hgatp[s][d] =
				remap_root_hgatp[remap_roots[s][d]][d];
}

/* One G-stage root of VS domain @domain: built from @pages into its pool
 * and walked whole, as every root with pages is. */
static enum be_mvp_gstage_error
remap_build(const struct be_mvp_gstage_desc *desc,
	    const struct be_mvp_gstage_page *pages, be_u64 domain, be_u8 *pool,
	    struct be_mvp_gstage_map *map, struct be_mvp_gstage_leaves *leaves)
{
	enum be_mvp_gstage_error error =
		be_mvp_gstage_build_pages(desc, pages, BE_MVP_SCENARIO_PAGES,
					  domain, pool,
					  BE_MVP_GUEST_POOL_BYTES);

	if (error != BE_MVP_GSTAGE_OK)
		return error;
	return be_mvp_gstage_walk_pages(desc, pages, BE_MVP_SCENARIO_PAGES,
					pool, BE_MVP_GUEST_POOL_BYTES, map,
					leaves);
}

/* Check 8's leaf for @rights on @page: none for no rights; else onto the
 * page, with map V U A, read R, and write W D. */
static be_u64 remap_pte(const struct be_mvp_gstage_page *page, be_u64 rights)
{
	be_u64 pte = (page->hpa / BE_MVP_GSTAGE_PAGE_BYTES <<
		      BE_MVP_PTE_PPN_SHIFT) |
		     BE_MVP_PTE_V | BE_MVP_PTE_R | BE_MVP_PTE_U | BE_MVP_PTE_A;

	if (rights == 0U)
		return 0U;
	if ((rights & BE_MVP_GSTAGE_RIGHT_WRITE) != 0U)
		pte |= BE_MVP_PTE_W | BE_MVP_PTE_D;
	return pte;
}

/*
 * Each further G-stage root, and every state against its roots (4.3), in
 * place of the page check. (7) Each extent zeroed whole; each further root
 * built in its pool of the extent from the pages of the first state that
 * names it, and walked, with the pool root's window, VMID, and hart, and
 * with its expected hgatp, as the pool root has its own. (8) Each state's
 * leaf of each page in each VS domain's root: remap_pte()'s, in the root's
 * level-0 page, and nothing for no rights. (9) Each state's two roots
 * apart. Then each extent's states page: the count, and each declared
 * state's hgatp and walked leaves; both VS domains' request and record
 * lines zeroed; and the lines, the last with the configuration identity.
 */
static void remap_states(void)
{
	be_u64 values[7];
	be_u64 steps = 0U;
	be_u64 s;
	be_u64 d;
	be_u64 r;
	be_u64 p;

	for (d = 0U; d < BE_MVP_DOMAINS; ++d) {
		struct be_mvp_gstage_desc desc = be_mvp_sealed_descs[d];
		const struct be_mvp_gstage_map *pool = &be_mvp_maps[d];

		if (remap_extents[d].bytes != 0U)
			(void)memset((void *)remap_extents[d].hpa, 0,
				     remap_extents[d].bytes);
		remap_boot.maps[0][d] = *pool;
		remap_boot.leaves[0][d] = be_mvp_page_leaves[d];
		if (pool->hgatp != remap_root_hgatp[0][d])
			remap_fail(7U, 0U, d, REMAP_NO_PAGE, pool->hgatp,
				   remap_root_hgatp[0][d]);
		for (r = 1U; r < remap_boot.roots[d]; ++r) {
			struct be_mvp_gstage_map *map = &remap_boot.maps[r][d];
			enum be_mvp_gstage_error error;

			/* Check 4: some state names the root. */
			for (s = 0U; remap_roots[s][d] != r; ++s)
				;
			desc.pool_pa = remap_extents[d].hpa +
				       r * BE_MVP_REMAP_POOL_BYTES;
			error = remap_build(&desc, remap_sealed.pages[s], d,
					    (be_u8 *)(void *)desc.pool_pa, map,
					    &remap_boot.leaves[r][d]);
			if (error != BE_MVP_GSTAGE_OK)
				remap_fail(7U, s, d, REMAP_NO_PAGE, error,
					   BE_MVP_GSTAGE_OK);
			if (map->gpa_base != pool->gpa_base ||
			    map->hpa_base != pool->hpa_base ||
			    map->size != pool->size ||
			    map->leaves != pool->leaves ||
			    map->vmid != pool->vmid ||
			    map->hart != pool->hart ||
			    map->hgatp != remap_root_hgatp[r][d])
				remap_fail(7U, s, d, REMAP_NO_PAGE, map->hgatp,
					   remap_root_hgatp[r][d]);
			values[0] = d;
			values[1] = map->hart;
			values[2] = r;
			values[3] = map->pool_pa;
			values[4] = map->hgatp;
			emit(marker_state_root, values);
		}
	}
	for (s = 0U; s < BE_MVP_SCENARIO_STATES; ++s) {
		enum be_mvp_gstage_error error;

		for (d = 0U; d < BE_MVP_DOMAINS; ++d) {
			const struct be_mvp_gstage_map *map;

			r = remap_roots[s][d];
			map = &remap_boot.maps[r][d];
			for (p = 0U; p < BE_MVP_SCENARIO_PAGES; ++p) {
				const struct be_mvp_gstage_page *page =
					&remap_sealed.pages[s][p];
				const struct be_mvp_gstage_leaf *leaf =
					&remap_boot.leaves[r][d].page[p];
				be_u64 rights = page->rights[d];
				be_u64 pte = remap_pte(page, rights);

#if !defined(BE_MVP_REMAP_TEST_NO_STATE_CHECK)
				if (leaf->pte != pte ||
				    (rights == 0U ?
				     (leaf->gpa | leaf->hpa | leaf->bytes |
				      leaf->l0_pa) != 0U :
				     leaf->gpa != page->gpa ||
				     leaf->hpa != page->hpa ||
				     leaf->bytes != BE_MVP_GSTAGE_PAGE_BYTES ||
				     leaf->l0_pa != map->pool_pa +
						    BE_MVP_GSTAGE_L0_OFFSET))
					remap_fail(8U, s, d, p, leaf->pte, pte);
#else
				(void)pte;
#endif
				values[0] = s;
				values[1] = d;
				values[2] = map->hart;
				values[3] = r;
				values[4] = p;
				values[5] = leaf->pte;
				emit(marker_state_checked, values);
			}
		}
		error = be_mvp_gstage_pair_check(
			&remap_boot.maps[remap_roots[s][0]][0],
			&remap_boot.maps[remap_roots[s][1]][1]);
		if (error != BE_MVP_GSTAGE_OK)
			remap_fail(9U, s, REMAP_NO_DOMAIN, REMAP_NO_PAGE, error,
				   BE_MVP_GSTAGE_OK);
	}
	for (d = 0U; d < BE_MVP_DOMAINS; ++d) {
		struct be_mvp_remap_states *states =
			(struct be_mvp_remap_states *)(void *)
			remap_extents[d].hpa;

		(void)memset((void *)REMAP_REQUEST(d), 0,
			     BE_MVP_REMAP_LINE_BYTES);
		(void)memset((void *)REMAP_RECORD(d), 0,
			     BE_MVP_REMAP_LINE_BYTES);
		if (remap_extents[d].bytes == 0U)
			continue;
		states->count = BE_MVP_SCENARIO_STATES;
		for (s = 0U; s < BE_MVP_SCENARIO_STATES; ++s) {
			states->slot[s].hgatp = remap_sealed.hgatp[s][d];
			states->slot[s].leaves =
				remap_boot.leaves[remap_roots[s][d]][d];
		}
#if defined(BE_MVP_REMAP_TEST_HGATP_REFUSED)
		/* A control's seeded defect (5.3): VS domain 0's slot for B with
		 * MODE Sv48x4, which the gates' CPU refuses (fact F-2). */
		if (d == 0U)
			states->slot[1].hgatp |= BE_U64_C(1) << 60;
#endif
		values[0] = d;
		values[1] = be_mvp_maps[d].hart;
		values[2] = remap_extents[d].hpa;
		values[3] = remap_extents[d].bytes;
		values[4] = remap_boot.roots[d];
		values[5] = BE_MVP_SCENARIO_STATES;
		emit(marker_extent_written, values);
	}
	for (s = 0U; s < BE_MVP_SCENARIO_CHANGES; ++s)
		steps += remap_sealed.steps[s];
	values[0] = BE_MVP_SCENARIO_STATES;
	values[1] = BE_MVP_SCENARIO_CHANGES;
	values[2] = steps;
	values[3] = BE_MVP_REMAP_BOUND;
	line_start(marker_states_checked, values);
	line_hex(&be_mvp_line, be_mvp_config_identity,
		 sizeof(be_mvp_config_identity));
	emit_line();
}
#endif

/*
 * Both MVP roots: build each in its own half of the NOLOAD pool from its
 * derived root alone (planning/mvp-m6-plan.md, D-2), its window and its
 * channel leaf or its leaves for the pages, re-walk every byte, and check
 * that the two walked roots share exactly the channel page, or map exactly
 * the pages, with the derived rights. Each is installed later, once, on
 * its own domain hart.
 *
 * Each walked hgatp must be the layout's. That it is also the value a
 * domain hart installs, be_mvp_hgatp() of its binding, is checked where
 * that value is made (M11-8): publish_blocks() compares the hgatp that
 * be_mvp_block_fill() publishes with the walked root's, before the
 * barrier, and each domain hart checks the published hgatp against
 * be_mvp_hgatp() of its binding itself. No call of be_mvp_hgatp() is made
 * here, so Clang, which inlines it everywhere else, links no copy that
 * only boot code would call.
 */
static void build_gstage(void)
{
	be_u32 domain;

	if (symbol_address(__be_mvp_pool_start) != BE_MVP_POOL_HPA ||
	    symbol_address(__be_mvp_pool_end) !=
		    BE_MVP_POOL_HPA + BE_MVP_POOL_BYTES)
		be_mvp_runtime_terminal(BE_MVP_CLASS_GSTAGE);
#if defined(BE_MVP_REMAP)
	/* remap (4.2, 4.3): the tables first, since each pool root is built
	 * from the state at boot's pages. */
	remap_tables();
#endif
	for (domain = 0U; domain < BE_MVP_DOMAINS; ++domain) {
		be_u8 *pool = __be_mvp_pool_start +
			      domain * BE_MVP_READ_CLUSTER_BYTES;
		const struct be_mvp_gstage_map *map = &be_mvp_maps[domain];
		const struct be_mvp_gstage_desc *desc =
			&be_mvp_sealed_descs[domain];
#if BE_MVP_RUN_PAGES
		be_u64 values[8];

		if (symbol_address(pool) != desc->pool_pa ||
#if defined(BE_MVP_REMAP)
		    remap_build(desc, remap_sealed.pages[0], domain, pool,
				&be_mvp_maps[domain],
				&be_mvp_page_leaves[domain]) !=
			    BE_MVP_GSTAGE_OK ||
#else
		    be_mvp_gstage_build_pages(desc, be_mvp_sealed_pages,
					      BE_MVP_SCENARIO_PAGES, domain,
					      pool, BE_MVP_GUEST_POOL_BYTES) !=
			    BE_MVP_GSTAGE_OK ||
#if defined(BE_MVP_IO_SERVICE)
		    walk_root(domain, desc, pool) != BE_MVP_GSTAGE_OK ||
#else
		    be_mvp_gstage_walk_pages(desc, be_mvp_sealed_pages,
					     BE_MVP_SCENARIO_PAGES, pool,
					     BE_MVP_GUEST_POOL_BYTES,
					     &be_mvp_maps[domain],
					     &be_mvp_page_leaves[domain]) !=
			    BE_MVP_GSTAGE_OK ||
#endif
#endif
#else
		struct be_mvp_gstage_root_page page = channel_page(domain);
		be_u64 values[8];

		if (symbol_address(pool) != desc->pool_pa ||
		    be_mvp_gstage_build_channel(desc, &page, pool,
						BE_MVP_GUEST_POOL_BYTES) !=
			    BE_MVP_GSTAGE_OK ||
		    be_mvp_gstage_walk_channel(desc, &page,
					       pool, BE_MVP_GUEST_POOL_BYTES,
					       &be_mvp_maps[domain],
					       &be_mvp_leaves[domain]) !=
			    BE_MVP_GSTAGE_OK ||
#endif
		    map->hgatp != be_mvp_hgatps[domain] ||
		    map->leaves != BE_MVP_GUEST_LEAVES)
			be_mvp_runtime_terminal(BE_MVP_CLASS_GSTAGE);
#if !BE_MVP_RUN_PAGES
		be_mvp_page_leaves[domain].page[0] = be_mvp_leaves[domain];
#endif
		values[0] = domain;
		values[1] = map->hart;
		values[2] = map->gpa_base;
		values[3] = map->hpa_base;
		values[4] = map->size;
		values[5] = map->leaves;
		values[6] = map->pool_pa;
		values[7] = map->vmid;
		emit(marker_gstage, values);
	}
#if defined(BE_MVP_REMAP)
	remap_states();
#elif BE_MVP_RUN_PAGES
	check_pages();
#else
	check_channel();
#endif
}

#if !defined(BE_MVP_PROBE_IMAGE)
/* Shape checks on the staged payload, before either window is touched. */
static void check_payload(void)
{
	const be_u8 *staged =
		(const be_u8 *)(void *)be_mvp_payload_layout.staging_hpa;
	be_u64 values[2] = { be_mvp_payload_layout.kernel_bytes,
			     be_mvp_payload_layout.kernel_image_size };

	if (be_mvp_payload_check(&be_mvp_payload_layout, be_mvp_maps, staged,
				 be_mvp_plans) != BE_MVP_PAYLOAD_OK)
		be_mvp_runtime_terminal(BE_MVP_CLASS_PAYLOAD);
	emit(marker_payload, values);
}
#endif

/* Zero one domain window through its HS backing, and read it back. */
static void clear_guest_ram(be_u32 domain)
{
	const struct be_mvp_gstage_map *map = &be_mvp_maps[domain];
	volatile be_u64 *window = (volatile be_u64 *)(void *)map->hpa_base;
	be_u64 words = map->size / sizeof(be_u64);
	be_u64 residue = 0U;
	be_u64 start = be_mvp_exec_read_time();
	be_u64 values[4];
	be_u64 index;

	for (index = 0U; index < words; ++index)
		window[index] = 0U;
	for (index = 0U; index < words; ++index)
		residue |= window[index];
	if (residue != 0U)
		boot_fail();
	values[0] = domain;
	values[1] = map->gpa_base;
	values[2] = map->size;
	values[3] = be_mvp_exec_read_time() - start;
	emit(marker_cleared, values);
}

#if BE_MVP_RUN_CHANNELS
/*
 * Zero the declared channel page through its HS backing, and read it back,
 * after both windows (BE_MVP:05), so that no byte from before the kexec
 * reaches either guest and the reader's first poll reads zero.
 */
static void clear_channel(void)
{
	volatile be_u64 *page =
		(volatile be_u64 *)(void *)be_mvp_sealed_channel.hpa;
	be_u64 words = be_mvp_sealed_channel.bytes / sizeof(be_u64);
	be_u64 residue = 0U;
	be_u64 start = be_mvp_exec_read_time();
	be_u64 values[3];
	be_u64 index;

	for (index = 0U; index < words; ++index)
		page[index] = 0U;
	for (index = 0U; index < words; ++index)
		residue |= page[index];
	if (residue != 0U)
		boot_fail();
	values[0] = be_mvp_sealed_channel.hpa;
	values[1] = be_mvp_sealed_channel.bytes;
	values[2] = be_mvp_exec_read_time() - start;
	emit(marker_channel_cleared, values);
}
#endif

#if BE_MVP_RUN_PAGES && (defined(BE_MVP_IO_SERVICE) || \
	defined(BE_MVP_REMAP) || defined(BE_MVP_RESTART))
/*
 * io-service's pages (M15), and remap's (M16), after both windows
 * (BE_MVP:05): each a channel page, zeroed through its HS backing and read
 * back (PAGE_CLEARED). A v4 or v5 scenario declares no secret page, and a
 * page of another kind fails boot.
 */
static void place_pages(void)
{
	be_u64 index;

	for (index = 0U; index < BE_MVP_SCENARIO_PAGES; ++index) {
		const struct be_mvp_gstage_page *page =
			&be_mvp_sealed_pages[index];
		volatile be_u8 *bytes = (volatile be_u8 *)(void *)page->hpa;
		be_u64 start = be_mvp_exec_read_time();
		be_u64 residue = 0U;
		be_u64 values[4];
		be_u64 offset;

		if (page->kind != BE_MVP_PAGE_CHANNEL ||
		    page->bytes != BE_MVP_GSTAGE_PAGE_BYTES)
			boot_fail();
		for (offset = 0U; offset < page->bytes; ++offset)
			bytes[offset] = 0U;
		for (offset = 0U; offset < page->bytes; ++offset)
			residue |= bytes[offset];
		if (residue != 0U)
			boot_fail();
		values[0] = index;
		values[1] = page->hpa;
		values[2] = page->bytes;
		values[3] = be_mvp_exec_read_time() - start;
		emit(marker_page_cleared, values);
	}
}
#elif BE_MVP_RUN_PAGES
/*
 * Each declared page through its HS backing, after both windows
 * (BE_MVP:05), each read back: a channel page zeroed (PAGE_CLEARED), so
 * that no byte from before the kexec reaches either guest; the secret page
 * the secret, then zeros (SECRET_PLACED, its address and the secret's
 * size, never its bytes). The secret page is the scenario's one, and no
 * other page is a secret page.
 */
static void place_pages(void)
{
	be_u64 index;

	for (index = 0U; index < BE_MVP_SCENARIO_PAGES; ++index) {
		const struct be_mvp_gstage_page *page =
			&be_mvp_sealed_pages[index];
		volatile be_u8 *bytes = (volatile be_u8 *)(void *)page->hpa;
		be_u64 secret = page->kind == BE_MVP_PAGE_SECRET ?
					sizeof(be_mvp_secret) : 0U;
		be_u64 start = be_mvp_exec_read_time();
		be_u64 residue = 0U;
		be_u64 values[4];
		be_u64 offset;

		if ((page->kind == BE_MVP_PAGE_SECRET) !=
		    (index == BE_MVP_SCENARIO_SECRET_PAGE) ||
		    page->bytes != BE_MVP_GSTAGE_PAGE_BYTES)
			boot_fail();
		for (offset = 0U; offset < page->bytes; ++offset)
			bytes[offset] = offset < secret ?
						be_mvp_secret[offset] : 0U;
		for (offset = 0U; offset < page->bytes; ++offset)
			residue |= (be_u64)(bytes[offset] ^
					    (offset < secret ?
						     be_mvp_secret[offset] :
						     0U));
		if (residue != 0U)
			boot_fail();
		values[0] = index;
		values[1] = page->hpa;
		values[2] = secret != 0U ? secret : page->bytes;
		values[3] = be_mvp_exec_read_time() - start;
		emit(secret != 0U ? marker_secret_placed : marker_page_cleared,
		     values);
	}
}
#endif

#if !defined(BE_MVP_PROBE_IMAGE)
/* Copy one staged object into a window, and compare the copy. */
static be_u64 place(be_u64 target, be_u64 source, be_u64 bytes)
{
	volatile be_u64 *to = (volatile be_u64 *)(void *)target;
	const volatile be_u64 *from =
		(const volatile be_u64 *)(const void *)source;
	volatile be_u8 *to_tail = (volatile be_u8 *)(void *)target;
	const volatile be_u8 *from_tail =
		(const volatile be_u8 *)(const void *)source;
	be_u64 words = bytes / sizeof(be_u64);
	be_u64 residue = 0U;
	be_u64 index;

	for (index = 0U; index < words; ++index)
		to[index] = from[index];
	for (index = words * sizeof(be_u64); index < bytes; ++index)
		to_tail[index] = from_tail[index];
	for (index = 0U; index < words; ++index)
		residue |= to[index] ^ from[index];
	for (index = words * sizeof(be_u64); index < bytes; ++index)
		residue |= (be_u64)(to_tail[index] ^ from_tail[index]);
	return residue;
}

/* The kernel into a domain's window, and that domain's own DTB. */
static void place_payload(be_u32 domain)
{
	const struct be_mvp_payload_plan *plan = &be_mvp_plans[domain];
	be_u64 start = be_mvp_exec_read_time();
	be_u64 values[7];

	if ((place(plan->kernel_target, plan->kernel_source,
		   plan->kernel_bytes) |
	     place(plan->dtb_target, plan->dtb_source, plan->dtb_bytes)) != 0U)
		boot_fail();
	values[0] = domain;
	values[1] = plan->kernel_gpa;
	values[2] = plan->kernel_bytes;
	values[3] = plan->image_size;
	values[4] = plan->dtb_gpa;
	values[5] = plan->dtb_bytes;
	values[6] = be_mvp_exec_read_time() - start;
	emit(marker_placed, values);
}

#if defined(BE_MVP_RESTART)
/*
 * restart's boot data (planning/mvp-m18-design.md, 4.3): each VS domain's
 * pristine copy, { 0, 0 } for one that is not restartable; and the words
 * that a restartable VS domain's restart reads, which publish_blocks()
 * publishes after its own checks.
 */
static const struct be_mvp_restart_pristine
	be_mvp_pristine[BE_MVP_DOMAINS] = BE_MVP_SCENARIO_PRISTINE_INITIALIZER;
static struct be_mvp_restart_published
	be_mvp_restart_words[BE_MVP_DOMAINS] MVP_BOOT_BSS;
/*
 * The sealed notification bindings (4.7): boot code publishes, to each
 * receiver, the bindings to it, and hands their address to hart 0's
 * management state, whose control loop reads them at each notify and at
 * each restart, as the grants.
 */
static const struct be_mvp_notify_binding
	be_mvp_notify_bindings[BE_MVP_SCENARIO_NOTIFY_BINDINGS]
	MVP_CONTROL_RODATA = BE_MVP_SCENARIO_NOTIFY_INITIALIZER;

/* A failed check of restart's before the barrier: its DETAIL, class boot,
 * the register restart's (mvp-restart.h). */
static void restart_boot_fail(be_u32 domain, be_u64 reg, be_u64 wanted,
			      be_u64 readback) __attribute__((noreturn));
static void restart_boot_fail(be_u32 domain, be_u64 reg, be_u64 wanted,
			      be_u64 readback)
{
	be_u64 detail[BE_MVP_DETAIL_REGISTER_WORDS] = {
		BE_MVP_REGISTER_RESTART + reg, wanted, readback,
	};

	be_mvp_detail_line(&be_mvp_detail, BE_MVP_CLASS_BOOT, domain,
			   be_mvp_bindings[domain].hart, detail,
			   BE_MVP_DETAIL_REGISTER_WORDS);
	boot_fail();
}

/* The first offset below @bytes at which two ranges differ, else @bytes. */
static be_u64 first_difference(be_u64 a, be_u64 b, be_u64 bytes)
{
	const volatile be_u8 *x = (const volatile be_u8 *)(const void *)a;
	const volatile be_u8 *y = (const volatile be_u8 *)(const void *)b;
	be_u64 index;

	for (index = 0U; index < bytes && x[index] == y[index]; ++index)
		;
	return index;
}

/*
 * The copies (4.3), after the placement and before the log: for each
 * restartable VS domain, its copy checked (4 MiB, naturally aligned,
 * meeting neither the staging nor any window; the Image and the tree
 * within their room, else DETAIL copy-image with the copy and its length);
 * every word of it written zero and read back (else DETAIL copy-image with
 * the word's offset and value);
 * the Image from the staging to the copy's start and the tree to its last
 * page, as place() copies them; then each compared with the window's bytes
 * as placed, the first differing offset and the copy's byte in the DETAIL
 * (copy-image or copy-dtb). Then BE_MVP:06 COPY_FILLED, the words kept.
 */
static void fill_copies(void)
{
	be_u32 domain;
	be_u32 other;

	for (domain = 0U; domain < BE_MVP_DOMAINS; ++domain) {
		const struct be_mvp_restart_pristine *copy =
			&be_mvp_pristine[domain];
		const struct be_mvp_payload_plan *plan = &be_mvp_plans[domain];
		be_u64 dtb = copy->hpa + BE_MVP_RESTART_PRISTINE_DTB_OFFSET;
		be_u64 values[5] = { domain, copy->hpa, plan->kernel_bytes,
				     plan->dtb_bytes, be_mvp_exec_read_time() };
		int apart = copy->hpa >= BE_MVP_STAGING_HPA +
				BE_MVP_STAGING_BYTES ||
			    copy->hpa + copy->bytes <= BE_MVP_STAGING_HPA;
		be_u64 at;

		if (((BE_MVP_SCENARIO_RESTARTABLE >> domain) & 1U) == 0U)
			continue;
		for (other = 0U; other < BE_MVP_DOMAINS; ++other)
			apart &= copy->hpa >= be_mvp_maps[other].hpa_base +
					be_mvp_maps[other].size ||
				 copy->hpa + copy->bytes <=
					be_mvp_maps[other].hpa_base;
		if (copy->bytes != BE_MVP_RESTART_PRISTINE_BYTES ||
		    (copy->hpa & (copy->bytes - 1U)) != 0U || apart == 0 ||
		    plan->kernel_bytes > BE_MVP_RESTART_PRISTINE_IMAGE_MAX ||
		    plan->dtb_bytes > BE_MVP_RESTART_PRISTINE_DTB_MAX)
			restart_boot_fail(domain, BE_MVP_RESTART_COPY_IMAGE,
					  copy->hpa, copy->bytes);
#if defined(BE_MVP_RESTART_TEST_COPY_DIRTY)
		/* Test code: VS domain 1's copy a pattern first, as RAM that
		 * no one cleared may be on a board; in 32-bit words, whose
		 * value needs no mergeable constant that the link could place
		 * beside the VS-domain copy of SHA-256's. */
		if (domain == 1U)
			for (at = 0U; at < copy->bytes / sizeof(be_u32); ++at)
				((volatile be_u32 *)(void *)copy->hpa)[at] =
					0xa5a5a5a5U;
#endif
		/* The copy's every word zero, and read back, before the Image
		 * and the tree: its form holds every other byte zero
		 * (mvp-restart.h), which a restart places again and the
		 * emulator's RAM alone gives. A word that reads back nonzero
		 * fails, its offset and value in the DETAIL. */
		for (at = 0U; at < copy->bytes / sizeof(be_u64); ++at)
			((volatile be_u64 *)(void *)copy->hpa)[at] = 0U;
		for (at = 0U; at < copy->bytes / sizeof(be_u64); ++at)
			if (((const volatile be_u64 *)(const void *)
			     copy->hpa)[at] != 0U)
				restart_boot_fail(domain,
						  BE_MVP_RESTART_COPY_IMAGE,
						  at * sizeof(be_u64),
						  ((const volatile be_u64 *)
						   (const void *)copy->hpa)[at]);
		(void)place(copy->hpa, plan->kernel_source, plan->kernel_bytes);
		(void)place(dtb, plan->dtb_source, plan->dtb_bytes);
		at = first_difference(copy->hpa, plan->kernel_target,
				      plan->kernel_bytes);
		if (at != plan->kernel_bytes)
			restart_boot_fail(domain, BE_MVP_RESTART_COPY_IMAGE, at,
					  ((const volatile be_u8 *)
					   (const void *)copy->hpa)[at]);
		at = first_difference(dtb, plan->dtb_target, plan->dtb_bytes);
		if (at != plan->dtb_bytes)
			restart_boot_fail(domain, BE_MVP_RESTART_COPY_DTB, at,
					  ((const volatile be_u8 *)
					   (const void *)dtb)[at]);
#if defined(BE_MVP_RESTART_TEST_COPY_SEED)
		/* Test code (planning/mvp-m18-design.md, 5.3, row 4): one byte
		 * of VS domain 1's copy inverted, after the comparison, before
		 * the log and the barrier: the first byte of the Image header's
		 * reserved word res2 (offset 0x28, Documentation/arch/riscv/
		 * boot-image-header.rst), which the kernel never reads, so that
		 * a restart without step 6 runs on (the control's new run). */
		if (domain == 1U)
			((volatile be_u8 *)(void *)copy->hpa)[0x28] ^= 0xffU;
#endif
		be_mvp_restart_words[domain] = (struct be_mvp_restart_published){
			1U, copy->hpa, plan->kernel_target, plan->kernel_bytes,
			plan->dtb_target, plan->dtb_bytes, { 0U }, { 0U },
			{ 0U }, { 0U },
		};
		values[4] = be_mvp_exec_read_time() - values[4];
		emit(marker_copy_filled, values);
	}
}
#endif
#endif

/*
 * The console input grants, bit d for domain d, read from the roots
 * derived from the sealed configuration (planning/mvp-m7-plan.md, D-5),
 * which seal_config() checked; anything else fails closed, boot.
 */
static be_u64 input_grants(void)
{
	be_u64 grants;

	if (!be_mvp_core_console(&be_mvp_runtime.enforcement, &grants))
		boot_fail();
	return grants;
}

/*
 * The measurement log (mvp/docs/log-profile.md; planning/mvp-m9-plan.md,
 * D-1 to D-3, D-9, and D-10). Hart 0 alone keeps it, after the placement
 * and before the barrier, so before any SBI HSM start and before the run
 * budget is armed; every record's ticks, its hashing and its append,
 * count toward the barrier's total, and a domain's launch records' toward
 * its LAUNCH line's.
 */

#if !defined(BE_MVP_PROBE_IMAGE)
/* A domain's launch register, r2 or r3 (2.6); a probe image has none. */
static const be_u8 *launch_register(be_u32 domain)
{
	return &be_mvp_log_registers[(BE_MVP_LOG_STREAM_DOMAIN0 + domain) *
				     BE_MVP_LOG_DIGEST_BYTES];
}
#endif

/* The block (4.5): the header line, then one line per record in order. */
static void log_block(void)
{
	be_u64 count = be_mvp_log_count(be_mvp_log);
	be_u64 index;

	be_mvp_log_render_header(&be_mvp_line, be_mvp_log);
	emit_line();
	for (index = 0U; index < count && index < BE_MVP_LOG_CAPACITY;
	     ++index) {
		be_mvp_log_render_record(&be_mvp_line, be_mvp_log, index);
		emit_line();
	}
}

/*
 * A log failure (2.5; 4.5, path 3): an overflow, a refused record, or a
 * page that cannot close: the block, then BE_MVP:FAIL log, no DETAIL.
 */
static void log_fail(void) __attribute__((noreturn));
static void log_fail(void)
{
	log_block();
	be_mvp_line_reset(&be_mvp_detail);
	be_mvp_runtime_terminal(BE_MVP_CLASS_LOG);
}

/*
 * One data record (2.7): an as-placed record's range hashed where it
 * lies, any other's digest the caller's; appended in sequence, which
 * extends its stream's register when it is measured. A refusal is the
 * log's failure. Returns the record's ticks.
 */
static be_u64 log_record(struct be_mvp_log_record *record)
{
	be_u64 start = be_mvp_exec_read_time();
	be_u64 ticks;

	if (record->representation == BE_MVP_LOG_AS_PLACED)
		be_mvp_sha256((const be_u8 *)(const void *)record->base,
			      record->length, record->digest);
	if (!be_mvp_log_append(be_mvp_log, be_mvp_log_registers, record))
		log_fail();
	ticks = be_mvp_exec_read_time() - start;
	be_mvp_log_ticks += ticks;
	return ticks;
}

#if BE_MVP_LOG_R2
/*
 * R2 (2.7, objects 0 to 4; planning/mvp-m9-plan.md, Q4): the monitor's
 * own text, constants, and R1 input, and the MVP region's text and
 * constants, as loaded, by the link's symbols; stream 0, a self-report
 * that gates nothing.
 */
static void log_self_report(void)
{
	static const struct {
		enum be_mvp_log_object object;
		const be_u8 *start;
		const be_u8 *end;
	} ranges[] = {
		{ BE_MVP_LOG_MONITOR_TEXT, __be_monitor_code_start,
		  __be_monitor_code_end },
		{ BE_MVP_LOG_MONITOR_RODATA, __be_monitor_rodata_start,
		  __be_monitor_rodata_end },
		{ BE_MVP_LOG_MONITOR_INPUT, __be_input_start, __be_input_end },
		{ BE_MVP_LOG_MVP_TEXT, __be_mvp_text_start, __be_mvp_text_end },
		{ BE_MVP_LOG_MVP_RODATA, __be_mvp_rodata_start,
		  __be_mvp_rodata_end },
	};
	be_u32 index;

	for (index = 0U; index < sizeof(ranges) / sizeof(ranges[0]);
	     ++index) {
		struct be_mvp_log_record record = {
			.type = BE_MVP_LOG_MEASURED,
			.stream = 0U,
			.object = ranges[index].object,
			.representation = BE_MVP_LOG_AS_PLACED,
			.base = symbol_address(ranges[index].start),
			.length = symbol_address(ranges[index].end) -
				  symbol_address(ranges[index].start),
		};

		(void)log_record(&record);
	}
}
#endif

/*
 * R3 (2.7, objects 5 to 9), stream 1: the sealed configuration's core
 * identity, which CONFIG_SEALED's prefix printed, as computed, and its
 * console grants (2.8), both measured; then, informational and as the
 * build recorded them, the image's configuration and policy identities
 * in a scenario with a report, or policy-absent, zero.
 */
static void log_configuration(void)
{
	struct be_mvp_log_record record = {
		.type = BE_MVP_LOG_MEASURED,
		.stream = 1U,
		.object = BE_MVP_LOG_CORE_IDENTITY,
		.representation = BE_MVP_LOG_AS_COMPUTED,
	};

	(void)memcpy(record.digest, be_mvp_sealed_identity,
		     sizeof(record.digest));
	(void)log_record(&record);
	record.object = BE_MVP_LOG_CONSOLE_GRANTS;
	be_mvp_log_console_grants(input_grants(), record.digest);
	(void)log_record(&record);
	record.type = BE_MVP_LOG_INFORMATIONAL;
	record.representation = BE_MVP_LOG_BUILD_RECORDED;
#if BE_MVP_RUN_LOG_POLICY
	record.object = BE_MVP_LOG_CONFIGURATION_IDENTITY;
	(void)memcpy(record.digest, be_mvp_log_constants.configuration,
		     sizeof(record.digest));
	(void)log_record(&record);
	record.object = BE_MVP_LOG_POLICY_IDENTITY;
	(void)memcpy(record.digest, be_mvp_log_constants.policy,
		     sizeof(record.digest));
#else
	record.object = BE_MVP_LOG_POLICY_ABSENT;
	(void)memset(record.digest, 0, sizeof(record.digest));
#endif
	(void)log_record(&record);
}

#if !defined(BE_MVP_PROBE_IMAGE)
/*
 * R4 for one domain (2.7, 2.9), its stream 2 + domain: its kernel, the
 * file's length, and its device tree, as its plan placed them, and, for
 * the measured domain of a scenario with pages, the secret page as
 * placed; then the domain's gate on its last record, against the image's
 * expected launch register. A passed gate prints BE_MVP:06 LAUNCH with
 * the register and the domain's ticks; a failed one prints the block,
 * its last record gated-fail, then fails measurement with the computed
 * and the expected values (4.5, path 2), and no domain hart starts.
 */
static void log_launch(be_u32 domain)
{
	const struct be_mvp_payload_plan *plan = &be_mvp_plans[domain];
	struct be_mvp_log_record record = {
		.type = BE_MVP_LOG_MEASURED,
		.stream = BE_MVP_LOG_STREAM_DOMAIN0 + domain,
		.object = BE_MVP_LOG_KERNEL_IMAGE,
		.representation = BE_MVP_LOG_AS_PLACED,
		.base = plan->kernel_target,
		.length = plan->kernel_bytes,
	};
	be_u64 values[3] = { domain, be_mvp_bindings[domain].hart, 0U };
	enum be_mvp_log_gate_result gate;

	values[2] = log_record(&record);
#if defined(BE_MVP_RESTART)
	/* restart's (4.3): each range's digest, kept for the publication. */
	(void)memcpy(be_mvp_restart_words[domain].image_digest,
		     record.digest, sizeof(record.digest));
#endif
	record.object = BE_MVP_LOG_DEVICE_TREE;
	record.base = plan->dtb_target;
	record.length = plan->dtb_bytes;
	values[2] += log_record(&record);
#if defined(BE_MVP_RESTART)
	(void)memcpy(be_mvp_restart_words[domain].dtb_digest,
		     record.digest, sizeof(record.digest));
#endif
#if BE_MVP_RUN_PAGES && !defined(BE_MVP_IO_SERVICE) && \
	!defined(BE_MVP_REMAP) && !defined(BE_MVP_RESTART)
	if (domain == BE_MVP_SCENARIO_MEASURED_DOMAIN) {
		const struct be_mvp_gstage_page *secret =
			&be_mvp_sealed_pages[BE_MVP_SCENARIO_SECRET_PAGE];

		record.object = BE_MVP_LOG_SECRET_PAGE;
		record.base = secret->hpa;
		record.length = secret->bytes;
		values[2] += log_record(&record);
	}
#endif
	gate = be_mvp_log_gate(be_mvp_log, be_mvp_log_registers,
			       be_mvp_log_constants.launch[domain]);
	if (gate == BE_MVP_LOG_GATE_INVALID)
		log_fail();
	if (gate != BE_MVP_LOG_GATE_PASS) {
		be_mvp_line_reset(&be_mvp_detail);
		be_mvp_line_format(&be_mvp_detail, marker_detail_measurement,
				   values);
		line_hex(&be_mvp_detail, launch_register(domain),
			 BE_MVP_LOG_DIGEST_BYTES);
		be_mvp_line_text(&be_mvp_detail, marker_detail_expected);
		line_hex(&be_mvp_detail, be_mvp_log_constants.launch[domain],
			 BE_MVP_LOG_DIGEST_BYTES);
		be_mvp_line_text(&be_mvp_detail, marker_newline);
		log_block();
		be_mvp_runtime_terminal(BE_MVP_CLASS_MEASUREMENT);
	}
	line_start(marker_launch, values);
	line_hex(&be_mvp_line, launch_register(domain),
		 BE_MVP_LOG_DIGEST_BYTES);
	be_mvp_line_format(&be_mvp_line, marker_launch_match, &values[2]);
	emit_line();
}
#endif

/*
 * The log, after the placement (a probe's after its stub's) and before
 * the barrier (4.5, path 1): started with the image's scenario digest
 * and, in a scenario with a report, its configuration identity; R2 when
 * the image keeps it, R3, and each domain's R4 with its gate; then the
 * close, which only the image's expected count admits. The block and the
 * barrier's registers line, with the hashing total, follow, then
 * BE_MVP:07; the terminal registers line is rendered now, for hart 0's
 * terminal path to print before its terminal line, and the domain harts'
 * code reaches it only as text.
 */
static void measure_log(void)
{
	const be_u8 *configuration = BE_MVP_RUN_LOG_POLICY ?
		be_mvp_log_constants.configuration : (const be_u8 *)0;
#if !defined(BE_MVP_PROBE_IMAGE)
	be_u32 domain;
#endif

	be_mvp_log_init(be_mvp_log, be_mvp_log_registers,
			be_mvp_log_constants.scenario, configuration);
#if BE_MVP_LOG_R2
	log_self_report();
#endif
	log_configuration();
#if !defined(BE_MVP_PROBE_IMAGE)
	for (domain = 0U; domain < BE_MVP_DOMAINS; ++domain)
		log_launch(domain);
#endif
	if (!be_mvp_log_close(be_mvp_log, be_mvp_log_constants.count))
		log_fail();
	log_block();
	be_mvp_log_render_registers(&be_mvp_line, be_mvp_log_registers, 1,
				    be_mvp_log_ticks);
	emit_line();
	be_mvp_log_render_registers(&be_mvp_log_terminal,
				    be_mvp_log_registers, 0, 0U);
	be_mvp_line_text(&be_mvp_log_terminal, marker_newline);
}

static struct be_mvp_hart_page *hart_page(be_u32 domain)
{
	return (struct be_mvp_hart_page *)(void *)(be_mvp_block_hpa(domain) +
						   BE_MVP_BLOCK_STATE_OFFSET);
}

static struct be_mvp_published_page *published_page(be_u32 domain)
{
	be_u64 address = domain == 0U ? BE_MVP_G0_PUBLISHED_HPA :
			 domain == 1U ? BE_MVP_G1_PUBLISHED_HPA : 0U;

	return (struct be_mvp_published_page *)(void *)address;
}

static struct be_mvp_control_mailbox *control_mailbox(be_u32 domain)
{
	be_u64 address = domain == 0U ? BE_MVP_G0_CONTROL_MAILBOX_HPA :
			 domain == 1U ? BE_MVP_G1_CONTROL_MAILBOX_HPA : 0U;

	return (struct be_mvp_control_mailbox *)(void *)address;
}

static struct be_mvp_hart_mailbox *hart_mailbox(be_u32 domain)
{
	be_u64 address = domain == 0U ? BE_MVP_G0_HART_MAILBOX_HPA :
			 domain == 1U ? BE_MVP_G1_HART_MAILBOX_HPA : 0U;

	return (struct be_mvp_hart_mailbox *)(void *)address;
}

/* One ring's two views: the writer's and the reader's, at zero indices. */
static int ring_views(struct be_mvp_ring *writer, struct be_mvp_ring *reader,
		      be_u64 buffer, be_u64 capacity,
		      volatile struct be_mvp_ring_index *head,
		      volatile struct be_mvp_ring_index *tail, be_u64 types,
		      be_u32 domain)
{
	be_mvp_ring_reset(head, tail);
	return be_mvp_ring_init(writer, (be_u8 *)(void *)buffer, capacity,
				head, tail, types, domain,
				BE_MVP_RING_WRITER) &&
	       be_mvp_ring_init(reader, (be_u8 *)(void *)buffer, capacity,
				head, tail, types, domain,
				BE_MVP_RING_READER);
}

/*
 * The boot barrier (BE_MVP:07): fill both blocks, each state page zeroed
 * first: the descriptor from the binding, the first-entry frame, the
 * walked window and its root's walked page leaves, the SBI core's state
 * with the domain's exit ceiling, the image's denial entry, whether the
 * image accepts the management extension, and whether the sealed
 * configuration grants the domain console input (M7, D-5), and zero ring
 * indices, with the views of the three rings, hart 0's and the domain
 * hart's; then a fence w, w, and the generation words last.
 */
#if defined(BE_MVP_BREACH_CONTROL)
/*
 * The control breach image's words, before the barrier (M11-8): hart 0's
 * record header cleared, so that a second run of its hook shows; the
 * words of each VS-domain hart's mailbox that its hart-mailbox rows
 * change, each its fill; its forged Sv39x4 root, one gigapage leaf at
 * BE_MVP_BREACH_FORGED_GPA, in VS domain 0's hart mailbox, which hart 0
 * may read once confined but not write; and the forged Sv39 VS-stage
 * root, one gigapage leaf at VA 0 to BE_MVP_BREACH_FORGED_GPA, in VS
 * domain 0's G-stage pool's spare page, which it may not read. That
 * pool's spare bytes were checked zero when its root was walked
 * (build_gstage()), and nothing reads them again.
 */
static void breach_fill(void)
{
	volatile be_u64 *record = (volatile be_u64 *)(void *)
		BE_MVP_BREACH_CONTROL_RECORD_HPA;
	volatile be_u64 *forged = (volatile be_u64 *)(void *)
		BE_MVP_BREACH_CONTROL_SV39X4_HPA;
	volatile be_u64 *root = (volatile be_u64 *)(void *)
		BE_MVP_BREACH_CONTROL_VS_ROOT_HPA;
	be_u64 index, offset;
	be_u32 domain;

	for (index = 0U; index < BE_MVP_BREACH_HEADER_BYTES / 8U; ++index)
		record[index] = 0U;
	for (domain = 0U; domain < BE_MVP_DOMAINS; ++domain)
		for (offset = BE_MVP_BREACH_MAILBOX_FILL;
		     offset < BE_MVP_BREACH_MAILBOX_FILL +
			      BE_MVP_BREACH_MAILBOX_FILL_BYTES;
		     offset += 8U)
			*(volatile be_u64 *)(void *)
				((be_u64)(void *)hart_mailbox(domain) +
				 offset) = BE_MVP_BREACH_FILL | offset;
	for (index = 0U; index < 2048U; ++index)
		forged[index] = 0U;
	forged[BE_MVP_BREACH_FORGED_GPA >> 30] =
		((BE_MVP_BREACH_GIGAPAGE >> 12) << 10) | 0xdfU;
	for (index = 0U; index < 512U; ++index)
		root[index] = 0U;
	root[0] = ((BE_MVP_BREACH_FORGED_GPA >> 12) << 10) | 0xcfU;
}
#elif defined(BE_MVP_BREACH)
/*
 * A breach image's words, before the barrier (M11-7): the hooked VS
 * domain's record cleared, so that a second run of its hook shows; the
 * block and words its control-mailbox rows change, each its fill; and the
 * forged Sv39 VS-stage root its VS-stage rows name, one gigapage leaf at
 * VA 0 to BE_MVP_BREACH_FORGED_GPA, in the control tail page, which
 * nothing else uses.
 */
static void breach_fill(void)
{
	volatile be_u64 *record = (volatile be_u64 *)(void *)
		((be_u64)(void *)hart_mailbox(BE_MVP_BREACH_DOMAIN) +
		 BE_MVP_BREACH_RECORD_OFFSET);
	be_u64 control = (be_u64)(void *)control_mailbox(BE_MVP_BREACH_DOMAIN);
	volatile be_u64 *root = (volatile be_u64 *)(void *)
		BE_MVP_BREACH_FORGED_VS_ROOT;
	be_u64 index, offset;

	for (index = 0U; index < BE_MVP_BREACH_HEADER_BYTES / 8U; ++index)
		record[index] = 0U;
	for (offset = BE_MVP_BREACH_FILL_BLOCK; offset <
	     BE_MVP_BREACH_FILL_WORDS + 8U * BE_MVP_BREACH_FILL_COUNT;
	     offset += 8U)
		*(volatile be_u64 *)(void *)(control + offset) =
			BE_MVP_BREACH_FILL | offset;
	for (index = 0U; index < 512U; ++index)
		root[index] = 0U;
	root[0] = ((BE_MVP_BREACH_FORGED_GPA >> 12) << 10) | 0xcfU;
}
#endif

#if defined(BE_MVP_RESTART)
/*
 * The bindings to @receiver, by sender, into its published restart words
 * (4.7), which its hart copies at its first entry: a binding's bits and
 * its restart bit, 0 where no binding names the pair. A sender that is no
 * VS domain is left out here; be_mvp_control_notify() then refuses it.
 */
static void restart_bindings(be_u32 receiver,
			     struct be_mvp_restart_published *words)
{
	be_u64 index;

	for (index = 0U; index < BE_MVP_SCENARIO_NOTIFY_BINDINGS; ++index) {
		const struct be_mvp_notify_binding *binding =
			&be_mvp_notify_bindings[index];

		if (binding->to != receiver || binding->from >= BE_MVP_DOMAINS)
			continue;
		words->bound_bits[binding->from] = binding->bits;
		words->bound_restart[binding->from] = binding->restart;
	}
}
#endif

static void publish_blocks(void)
{
	be_u64 values[4] = { BE_MVP_HART_REGION_HPA, BE_MVP_HART_REGION_BYTES,
			     BE_MVP_GENERATION, BE_MVP_RUN_TIME_BUDGET };
	be_u64 grants = input_grants();
	be_u32 domain;

#if defined(BE_MVP_RESTART)
	/* Every record carries a run word (4.4); the input ring's, posted by
	 * mvp-input.c (left by 6.1), carry none. restart is anchor's shape. */
	if (grants != 0U)
		restart_boot_fail((grants & 1U) != 0U ? 0U : 1U,
				  BE_MVP_RESTART_INPUT, 0U, grants);
#endif
	for (domain = 0U; domain < BE_MVP_DOMAINS; ++domain) {
		struct be_mvp_hart_page *page = hart_page(domain);
		struct be_mvp_published_page *published =
			published_page(domain);
		struct be_mvp_control_mailbox *control =
			control_mailbox(domain);
		struct be_mvp_hart_mailbox *hart = hart_mailbox(domain);

		(void)memset(published, 0, BE_MVP_PUBLISHED_BYTES);
		page->page.controls = (struct be_mvp_controls){ 0 };
		page->page.state.phase = BE_MVP_PHASE_RUNNING;
		page->page.state.failure = BE_MVP_CLASS_NONE;
		page->page.state.counts = (struct be_mvp_counts){ 0 };
		page->page.state.console = (struct be_mvp_console){ 0 };
		page->page.state.by = 0U;
		page->page.state.awaiting = 0U;
		page->page.state.answer = 0U;
		page->page.entered = 0U;
		page->published = published;
		page->stage = (struct be_mvp_input_stage){ 0 };
		if (be_mvp_block_fill(&published->desc, domain,
				      be_mvp_bindings, BE_MVP_DOMAINS,
				      BE_MVP_RUN_OUTBOUND_BYTES) !=
		    BE_MVP_BLOCK_OK)
			boot_fail();
		/*
		 * The hgatp the domain hart will install, its binding's, is
		 * the root walked for it (M11-8: build_gstage() no longer
		 * calls be_mvp_hgatp()).
		 */
		if (published->desc.hgatp != be_mvp_maps[domain].hgatp)
			be_mvp_runtime_terminal(BE_MVP_CLASS_GSTAGE);
		be_mvp_entry_frame(&published->entry,
				   be_mvp_plans[domain].kernel_gpa,
				   BE_MVP_GUEST_HART,
				   be_mvp_plans[domain].dtb_gpa);
		(void)memcpy(&published->map, &be_mvp_maps[domain],
			     sizeof(published->map));
		(void)memcpy(&published->leaves,
			     &be_mvp_page_leaves[domain],
			     sizeof(published->leaves));
		published->config = (struct be_mvp_state_config) {
			BE_MVP_RUN_EXIT_CEILING,
			BE_MVP_RUN_ACCEPT_DENIAL,
			BE_MVP_RUN_ACCEPT_MGMT,
			(grants >> domain) & 1U,
		};
#if defined(BE_MVP_RESTART)
		/*
		 * A restartable VS domain's words (4.3), after the window's
		 * gstage map and its first entry's frame, each destination
		 * pair checked against them as its restart will check it
		 * (DETAIL destination-image or -dtb: the target, the GPA).
		 */
		if (be_mvp_restart_words[domain].restartable != 0U) {
			const struct be_mvp_restart_published *words =
				&be_mvp_restart_words[domain];
			const struct be_mvp_gstage_map *map = &published->map;
			be_u64 a1 = published->entry.frame.gpr[BE_R4_GPR_A1];

			if (!be_mvp_restart_pair_valid(map->hpa_base, map->size,
					map->gpa_base, words->image_target,
					words->image_bytes,
					published->entry.frame.sepc))
				restart_boot_fail(domain,
					BE_MVP_RESTART_DESTINATION_IMAGE,
					words->image_target,
					published->entry.frame.sepc);
			if (!be_mvp_restart_pair_valid(map->hpa_base, map->size,
					map->gpa_base, words->dtb_target,
					words->dtb_bytes, a1))
				restart_boot_fail(domain,
					BE_MVP_RESTART_DESTINATION_DTB,
					words->dtb_target, a1);
			(void)memcpy((be_u8 *)published +
				     BE_MVP_RESTART_PUBLISHED_OFFSET, words,
				     sizeof(*words));
		}
		restart_bindings(domain, (struct be_mvp_restart_published *)
				 (void *)((be_u8 *)published +
					  BE_MVP_RESTART_PUBLISHED_OFFSET));
#endif
		if (!ring_views(&be_mvp_inbound[domain], &page->inbound,
				published->desc.inbound,
				BE_MVP_INBOUND_RING_BYTES,
				&control->inbound_head,
				&hart->inbound_tail,
				BE_MVP_RECORDS_INBOUND, domain) ||
		    !ring_views(&page->outbound, &be_mvp_outbound[domain],
				published->desc.outbound,
				BE_MVP_RUN_OUTBOUND_BYTES,
				&hart->outbound_head,
				&control->outbound_tail,
				BE_MVP_RECORDS_OUTBOUND, domain) ||
		    !ring_views(&be_mvp_input_rings[domain], &page->input,
				published->desc.input,
				BE_MVP_INPUT_RING_BYTES,
				&control->input_head,
				&hart->input_tail,
				BE_MVP_RECORDS_INPUT, domain))
			boot_fail();
	}
#if defined(BE_MVP_BREACH)
	breach_fill();
#endif
	be_mvp_exec_fence_w_w();
	for (domain = 0U; domain < BE_MVP_DOMAINS; ++domain)
		*(volatile be_u64 *)&published_page(domain)->desc.generation =
			BE_MVP_GENERATION;
	emit(marker_published, values);
}

#if defined(BE_MVP_BOUNDARY)
/*
 * BE_MVP:08 for the first COUNT starts, each of which succeeded (M11-8):
 * printed after them, by hart 0 once confined, or by its boot code before
 * a failure, in the order and form of step 1's lines.
 */
static void emit_started(be_u32 count)
{
	be_u32 domain;

	for (domain = 0U; domain < count; ++domain) {
		be_u64 values[4] = { be_mvp_bindings[domain].hart, domain, 0U,
				     be_mvp_start_ticks[domain] };

		emit(marker_started, values);
	}
}

/*
 * A start refused, in boot code: the earlier starts' BE_MVP:08 lines, then
 * its DETAIL and FAIL, as in step 1. Out of line, so that nothing between
 * the last start and hart 0's confine calls anything but the start loop's
 * own helpers (the image checker's rule C7).
 */
static void start_failed(be_u32 domain, be_u64 hart, long result)
	__attribute__((noreturn, noinline));
static void start_failed(be_u32 domain, be_u64 hart, long result)
{
	be_u64 values[4] = { domain, hart, (be_u64)result,
			     be_mvp_start_ticks[domain] };

#if defined(BE_MVP_IO_SERVICE)
	/* io-service starts its unit's owner first (4.8): the owner's line
	 * when the other start is refused, none when its own is. */
	if (domain != BE_MVP_UNIT_OWNER_DOMAIN) {
		be_u64 owner[4] = {
			be_mvp_bindings[BE_MVP_UNIT_OWNER_DOMAIN].hart,
			BE_MVP_UNIT_OWNER_DOMAIN, 0U,
			be_mvp_start_ticks[BE_MVP_UNIT_OWNER_DOMAIN] };

		emit(marker_started, owner);
	}
#else
	emit_started(domain);
#endif
	fail_detail(BE_MVP_CLASS_HART_START, marker_detail_start, values);
}

/*
 * Both VS-domain harts, then hart 0 itself (M11-7, M11-8;
 * planning/mvp-m11-plan.md, D-6 steps 4 and 6): each hart_start at the
 * confining stub, be_mvp_confine_entry, with its block, its ticks kept and
 * its start recorded, and no other firmware call until hart 0's own
 * confine. No status is asked after a start: the hart leaves the boot
 * OpenSBI domain at its confine, and the READY wait bounds the start.
 * On success hart 0 resumes in be_control at its confined entry,
 * be_mvp_control_entry, and this does not return. A refused start, or a
 * confine that returns, ends the run here, in boot code: hart 0 never
 * reads a ring unconfined.
 */
static void start_harts(void) __attribute__((noreturn, noinline));
#if defined(BE_MVP_IO_SERVICE)
/*
 * io-service's starts (planning/mvp-m15-design.md, 4.8, "The start
 * order"): the unit's owner first, at io-service's own entry, which runs
 * the owner's part of the handoff and then joins the confining stub;
 * hart 0's unit flag cleared as soon as that start has succeeded, since
 * the owner's boot code may then write the unit's state, and a refused
 * start fails with the flag still set, so that the terminal path undoes
 * it. Then the poll: one load of the owner's arming word in the tables'
 * extent each turn, and the time, with no firmware call, until the word
 * reads ARMED or FAILED or the bound passes. Then hart 0's decision, one
 * store of its decision word: GO, and the other VS-domain hart started and
 * hart 0 confined as in every boundary-on image; or ABANDON, with the word
 * and the ticks kept for the DETAIL, the flag set again on FAILED (the
 * owner's last write of the unit's state is then behind it), and the run
 * ended at hart 0's terminal path, which undoes the state when the flag
 * is set and otherwise writes none of it.
 */
static void start_harts(void)
{
	volatile be_u64 *arming = (volatile be_u64 *)(void *)
		(BE_MVP_UNIT_TABLES_HPA + BE_MVP_UNIT_RECORD_OFFSET +
		 BE_MVP_UNIT_ARMING_WORD);
	volatile be_u64 *decision = (volatile be_u64 *)(void *)
		(BE_MVP_UNIT_TABLES_HPA + BE_MVP_UNIT_RECORD_OFFSET +
		 BE_MVP_UNIT_DECISION_WORD);
	be_u64 owner = be_mvp_bindings[BE_MVP_UNIT_OWNER_DOMAIN].hart;
	be_u64 other = be_mvp_bindings[0].hart;
	be_u64 begin = be_mvp_exec_read_time();
	be_u64 ticks = 0U;
	be_u64 values[1];
	be_u64 word;
	long result;

	result = be_mvp_exec_hart_start(owner,
					symbol_address(be_mvp_unit_entry),
					be_mvp_block_hpa(
						BE_MVP_UNIT_OWNER_DOMAIN));
	be_mvp_start_ticks[BE_MVP_UNIT_OWNER_DOMAIN] =
		be_mvp_exec_read_time() - begin;
	if (result != BE_MVP_SBI_SUCCESS)
		start_failed(BE_MVP_UNIT_OWNER_DOMAIN, owner, result);
	be_mvp_unit.flag = 0U;
	if (!be_mvp_control_started(&be_mvp_ctl, BE_MVP_UNIT_OWNER_DOMAIN,
				    owner))
		be_mvp_runtime_terminal(BE_MVP_CLASS_EXCEPTION);
	begin = be_mvp_exec_read_time();
	word = *arming;
	while (word != BE_MVP_UNIT_ARMED && word != BE_MVP_UNIT_FAILED &&
	       ticks < BE_MVP_UNIT_ARMING_TICKS) {
		ticks = be_mvp_exec_read_time() - begin;
		word = *arming;
	}
	if (word != BE_MVP_UNIT_ARMED) {
		*decision = BE_MVP_UNIT_ABANDON;
		be_mvp_unit.arming = word;
		be_mvp_unit.ticks = ticks;
		be_mvp_unit.abandoned = 1U;
		if (word == BE_MVP_UNIT_FAILED)
			be_mvp_unit.flag = 1U;
		be_mvp_runtime_terminal(BE_MVP_CLASS_BOOT);
	}
	*decision = BE_MVP_UNIT_GO;
	begin = be_mvp_exec_read_time();
	result = be_mvp_exec_hart_start(other,
					symbol_address(be_mvp_confine_entry),
					be_mvp_block_hpa(0U));
	be_mvp_start_ticks[0] = be_mvp_exec_read_time() - begin;
	if (result != BE_MVP_SBI_SUCCESS)
		start_failed(0U, other, result);
	if (!be_mvp_control_started(&be_mvp_ctl, 0U, other))
		be_mvp_runtime_terminal(BE_MVP_CLASS_EXCEPTION);
	result = be_mvp_exec_confine();
	emit_started(BE_MVP_RUN_DOMAINS);
	values[0] = (be_u64)result;
	fail_detail(BE_MVP_CLASS_BOUNDARY, marker_detail_confine, values);
}
#else
static void start_harts(void)
{
	be_u64 values[1];
	be_u32 domain;
	long result;

	for (domain = 0U; domain < BE_MVP_RUN_DOMAINS; ++domain) {
		be_u64 hart = be_mvp_bindings[domain].hart;
		be_u64 begin = be_mvp_exec_read_time();

		result = be_mvp_exec_hart_start(hart,
						symbol_address(
							be_mvp_confine_entry),
						be_mvp_block_hpa(domain));
		be_mvp_start_ticks[domain] = be_mvp_exec_read_time() - begin;
		if (result != BE_MVP_SBI_SUCCESS)
			start_failed(domain, hart, result);
		if (!be_mvp_control_started(&be_mvp_ctl, domain, hart))
			be_mvp_runtime_terminal(BE_MVP_CLASS_EXCEPTION);
	}
	result = be_mvp_exec_confine();
	emit_started(BE_MVP_RUN_DOMAINS);
	values[0] = (be_u64)result;
	fail_detail(BE_MVP_CLASS_BOUNDARY, marker_detail_confine, values);
}
#endif
#else
/*
 * Each domain hart, once: hart_start at the hart entry with its block, then
 * hart_get_status until STARTED, within the start wait (BE_MVP:08).
 */
static void start_harts(void)
{
	be_u32 domain;

	for (domain = 0U; domain < BE_MVP_RUN_DOMAINS; ++domain) {
		be_u64 hart = be_mvp_bindings[domain].hart;
		be_u64 begin = be_mvp_exec_read_time();
		be_u64 status = ~BE_U64_C(0);
		be_u64 values[5];
		long error;
		long result;

		result = be_mvp_exec_hart_start(hart,
						symbol_address(be_mvp_hart_entry),
						be_mvp_block_hpa(domain));
		error = result;
		while (result == BE_MVP_SBI_SUCCESS) {
			error = be_mvp_exec_hart_status(hart, &status);
			if (be_mvp_hsm_started(error, status) ||
			    be_mvp_exec_read_time() - begin >=
				    BE_MVP_HART_START_TICKS)
				break;
		}
		values[0] = hart;
		values[1] = domain;
		values[2] = (be_u64)result;
		values[3] = error != BE_MVP_SBI_SUCCESS ? (be_u64)error :
			status;
		values[4] = be_mvp_exec_read_time() - begin;
		if (result != BE_MVP_SBI_SUCCESS ||
		    !be_mvp_hsm_started(error, status)) {
			values[0] = domain;
			values[1] = hart;
			fail_detail(BE_MVP_CLASS_HART_START,
				    marker_detail_start, values);
		}
		emit(marker_started, values);
		if (!be_mvp_control_started(&be_mvp_ctl, domain, hart))
			be_mvp_runtime_terminal(BE_MVP_CLASS_EXCEPTION);
	}
}
#endif

#if !defined(BE_MVP_PROBE_IMAGE)
/* One record into a VS domain's inbound ring, found at its next tick. */
static void post_inbound(be_u32 domain, enum be_mvp_record_type type,
			 be_u64 now, const be_u64 *words, be_u64 count)
{
	struct be_mvp_ring *inbound = &be_mvp_inbound[domain];

	if (!be_mvp_ring_post_words(inbound, type, now, words, count))
		fail_domain(BE_MVP_CLASS_RING, domain, type);
#if defined(BE_MVP_RESTART)
#if defined(BE_MVP_RESTART_TEST_ORDER_HOLD)
	/* Test code (5.3, row 10's control): a record to VS domain 1 while its
	 * own reboot request is stepped is published with the order that
	 * restart_hold() kept for it. */
	if (restart_test.batch != 0U && domain == 1U)
		return;
#endif
#endif
#if defined(BE_MVP_MGMT_TEST_ORDER_QUEUE)
	/* Test code (ORDER_QUEUE): a record to VS domain 1 while the queued
	 * requests are stepped is published once, after both
	 * (mgmt_test_keep()). */
	if (mgmt_test.batch != 0U && domain == 1U)
		return;
#endif
	/* Writer: the record's bytes before the head that admits them. */
	be_mvp_exec_fence_w_w();
	if (!be_mvp_ring_publish(inbound))
		fail_domain(BE_MVP_CLASS_RING, domain, type);
}

/* The PING of the tick probe: one record, then the VS-domain hart's tick. */
static void ping(be_u32 domain)
{
	post_inbound(domain, BE_MVP_RECORD_PING, be_mvp_exec_read_time(),
		     (const be_u64 *)0, 0U);
}

/* What one byte or flush of console input owes the console: BE_MVP:16
 * for a focus, BE_MVP:17 for a reason's first drop, else nothing. */
static void input_report(const struct be_mvp_input_event *event)
{
	be_u64 domain = event->domain;

	if (event->report == BE_MVP_INPUT_FOCUSED) {
		emit(marker_focus, &domain);
	} else if (event->report == BE_MVP_INPUT_FIRST_DROP) {
		be_mvp_line_reset(&be_mvp_line);
		be_mvp_line_text(&be_mvp_line, marker_input_drop);
		be_mvp_line_text(&be_mvp_line,
				 be_mvp_input_drop_name(event->reason));
		emit_line();
	}
}

/*
 * One poll of the firmware console (planning/mvp-m7-plan.md, D-1 and Q2):
 * DBCN console_read into hart 0's buffer, 64 bytes at a time, until the
 * firmware holds none or 256 were read; each byte through the focus
 * parser and the routing (mvp-input.h) against the domains running as
 * the drained records left them; then each domain's batch posted to its
 * input ring as one INPUT record, published, with no IPI: the domain hart
 * takes it at its guest's next read. An SBI error, or a count beyond the
 * request, fails the run as console; a malformed input ring as ring.
 */
static void poll_input(void)
{
	struct be_mvp_input *input = &be_mvp_console_in;
	struct be_mvp_input_event event;
	be_u64 running = be_mvp_control_running(&be_mvp_ctl);
	be_u64 total = 0U;
	be_u32 domain;

	be_mvp_input_poll_begin(input);
	while (total < BE_MVP_INPUT_POLL_MAX) {
		be_u64 want = BE_MVP_INPUT_POLL_MAX - total;
		be_u64 got = ~BE_U64_C(0);
		be_u64 index;

		if (want > BE_MVP_INPUT_READ_BYTES)
			want = BE_MVP_INPUT_READ_BYTES;
		if (be_mvp_exec_console_read(be_mvp_console_in_buffer, want,
					     &got) != BE_MVP_SBI_SUCCESS ||
		    got > want)
			be_mvp_runtime_terminal(BE_MVP_CLASS_CONSOLE);
		if (got == 0U)
			break;
		for (index = 0U; index < got; ++index) {
			be_mvp_input_byte(input,
					  be_mvp_console_in_buffer[index],
					  running, &event);
			input_report(&event);
		}
		total += got;
	}
	for (domain = 0U; domain < BE_MVP_DOMAINS; ++domain) {
		struct be_mvp_ring *ring = &be_mvp_input_rings[domain];
		be_u64 posted = be_mvp_input_flush(input, domain, ring,
						   be_mvp_exec_read_time(),
						   &event);

		if (posted == BE_MVP_INPUT_FAILED)
			fail_domain(BE_MVP_CLASS_RING, domain,
				    BE_MVP_RECORD_INPUT);
		if (posted != 0U) {
			/* Writer: the record's bytes before its head. */
			be_mvp_exec_fence_w_w();
			if (!be_mvp_ring_publish(ring))
				fail_domain(BE_MVP_CLASS_RING, domain,
					    BE_MVP_RECORD_INPUT);
		}
		input_report(&event);
	}
	be_mvp_input_poll_end(input);
}

/* Hart 0's next ring-read tick, never past the run budget. */
#if !defined(BE_MVP_PROBE_IMAGE)
static void arm_control_tick(be_u64 now)
{
	be_u64 deadline;
	be_u64 input_deadline;

	if (!be_mvp_control_deadline(&be_mvp_ctl, now, &deadline))
		be_mvp_runtime_terminal(BE_MVP_CLASS_CONTROLS);
	if (be_mvp_console_in.armed != 0U &&
	    (!be_mvp_input_rearm(&be_mvp_console_in, be_mvp_ctl.start,
				 be_mvp_ctl.budget, now, &input_deadline) ||
	     input_deadline != deadline))
		be_mvp_runtime_terminal(BE_MVP_CLASS_CONTROLS);
	if (be_mvp_exec_arm_budget(deadline,
				   symbol_address(__be_control_stack_end)) !=
	    BE_MVP_SIE_CONTROL)
		be_mvp_runtime_terminal(BE_MVP_CLASS_CONTROLS);
}

static be_u64 wait_control_tick(void)
{
	be_u64 before = be_mvp_exec_read_time();
	be_u64 now = be_mvp_exec_wait(BE_MVP_SIE_CONTROL);

	be_mvp_control_waited(&be_mvp_ctl, now - before);
	if ((be_mvp_exec_clear_ssip() & BE_MVP_SIE_SSIE) != 0U)
		be_mvp_runtime_terminal(BE_MVP_CLASS_INTERRUPT);
	return now;
}
#endif

/*
 * Console input, armed right after the barrier (D-1 and D-4), only when
 * the sealed configuration grants it to a domain: BE_MVP:15 with the
 * granted domains and the prefix, BE_MVP:16 FOCUS none, and the first
 * poll, whose bytes the firmware held before arming, each dropped as
 * before-armed. In any other image hart 0 never reads the firmware
 * console and prints nothing here. The control tick exists in every image.
 */
static void arm_input(void)
{
	be_u64 grants = input_grants();
	be_u64 prefix = BE_MVP_INPUT_PREFIX;
	be_u64 domain;
	int first = 1;

	if (!be_mvp_input_arm(&be_mvp_console_in, grants))
		return;
	be_mvp_line_reset(&be_mvp_line);
	be_mvp_line_text(&be_mvp_line, marker_input_armed);
	for (domain = 0U; domain < BE_MVP_DOMAINS; ++domain) {
		if (((grants >> domain) & 1U) == 0U)
			continue;
		be_mvp_line_format(&be_mvp_line, first != 0 ?
				   marker_input_grant :
				   marker_input_grant_next, &domain);
		first = 0;
	}
	be_mvp_line_format(&be_mvp_line, marker_input_prefix, &prefix);
	emit_line();
	emit_text(marker_focus_none);
	poll_input();
}

/*
 * BE_MVP:18 INPUT (D-4), before BE_MVP:13 in an image with console input
 * armed: the bytes read, each domain's delivered bytes and the first 16
 * hex digits of their SHA-256, and each reason's drops in the reasons'
 * order, or none.
 */
static void input_summary(void)
{
	const struct be_mvp_input *input = &be_mvp_console_in;
	be_u8 digest[BE_MVP_SHA256_BYTES];
	be_u64 values[2];
	be_u32 reason;
	int any = 0;

	if (input->armed != 1U)
		return;
	line_start(marker_input, &input->read);
	for (values[0] = 0U; values[0] < BE_MVP_DOMAINS; ++values[0]) {
		values[1] = input->delivered[values[0]];
		be_mvp_line_format(&be_mvp_line, marker_input_domain, values);
		be_mvp_input_digest(input, (be_u32)values[0], digest);
		line_hex(&be_mvp_line, digest, sizeof(be_u64));
	}
	be_mvp_line_text(&be_mvp_line, marker_input_dropped);
	for (reason = 0U; reason < BE_MVP_DROP_REASONS; ++reason) {
		if (input->dropped[reason] == 0U)
			continue;
		if (any != 0)
			be_mvp_line_text(&be_mvp_line, marker_input_next);
		be_mvp_line_text(&be_mvp_line, be_mvp_input_drop_name(
			(enum be_mvp_input_drop)reason));
		be_mvp_line_format(&be_mvp_line, marker_input_count,
				   &input->dropped[reason]);
		any = 1;
	}
	if (any == 0)
		be_mvp_line_text(&be_mvp_line, marker_input_none);
	emit_line();
}

#if BE_MVP_RUN_ACCEPT_MGMT
/*
 * The answer to one management request (planning/mvp-m2-plan.md, Q14):
 * MGMT_RESULT (the result as a two's-complement word, and the request's
 * sequence number) in the requester's inbound ring for its next tick; then
 * its BE_MVP:MGMT line, whose service is the answer's time minus the
 * request's.
 */
static void answer(const struct be_mvp_step_result *result)
{
	be_u32 requester = (be_u32)result->requester;
	be_u64 now = be_mvp_exec_read_time();
	be_u64 words[BE_MVP_MGMT_RESULT_WORDS];
#if defined(BE_MVP_RESTART)
	/*
	 * restart's (planning/mvp-m18-design.md, 4.4 and 4.8): the answer
	 * names the requester's run and the target's, and is posted only to
	 * a requester that waits for it, not to a VS domain at its own
	 * restart; the line names the runs, a reboot by its type.
	 */
	be_u64 head[4] = { be_mvp_bindings[requester].hart, requester,
			   result->run, result->seq };
	be_u64 fid = result->fid;
	be_u64 values[2] = { result->target, (be_u64)result->result };
	be_u64 ticks[2] = { since(result->requested),
			    now - result->requested };

	words[BE_MVP_MGMT_RESULT_CODE] = (be_u64)result->result;
	words[BE_MVP_MGMT_RESULT_SEQ] = result->seq;
	words[BE_MVP_MGMT_RESULT_RUN] = result->run;
	words[BE_MVP_MGMT_RESULT_TARGET_RUN] = result->target_run;
#if defined(BE_MVP_RESTART_TEST_STALE_RESULT)
	/* Test code (5.3, row 8): the first answer to a run after the first
	 * names the run before it; the line names the run held. */
	if (result->answer != 0U && result->run > 1U &&
	    restart_test.stale_result == 0U) {
		restart_test.stale_result = 1U;
		words[BE_MVP_MGMT_RESULT_RUN] -= 1U;
	}
#endif
	if (result->answer != 0U)
		post_inbound(requester, BE_MVP_RECORD_MGMT_RESULT, now, words,
			     BE_MVP_MGMT_RESULT_WORDS);
	line_start(marker_mgmt_run, head);
	be_mvp_line_text(&be_mvp_line, marker_fid_name[fid <= 4U ? fid : 5U]);
	be_mvp_line_text(&be_mvp_line, marker_reboot_type[
		fid == (BE_MVP_MGMT_REBOOT | BE_MVP_SRST_TYPE_WARM_REBOOT) ?
		2U : fid > 4U ? 1U : 0U]);
	be_mvp_line_format(&be_mvp_line, marker_mgmt_target, &values[0]);
	if (result->target_run != 0U)
		be_mvp_line_decimal(&be_mvp_line, result->target_run);
	else
		be_mvp_line_text(&be_mvp_line, marker_input_none);
	/* A notify's line names its bits (M18-3d, 4.7). */
	if (fid == BE_MVP_SBI_MGMT_NOTIFY)
		be_mvp_line_format(&be_mvp_line, marker_mgmt_bits,
				   &result->bits);
	be_mvp_line_format(&be_mvp_line, marker_mgmt_result, &values[1]);
#else
	be_u64 head[3] = { be_mvp_bindings[requester].hart, requester,
			   result->seq };
	be_u64 values[2] = { result->target, (be_u64)result->result };
	be_u64 ticks[2] = { since(result->requested),
			    now - result->requested };

	words[BE_MVP_MGMT_RESULT_CODE] = (be_u64)result->result;
	words[BE_MVP_MGMT_RESULT_SEQ] = result->seq;
	post_inbound(requester, BE_MVP_RECORD_MGMT_RESULT, now, words,
		     BE_MVP_MGMT_RESULT_WORDS);
	line_start(marker_mgmt, head);
	be_mvp_line_text(&be_mvp_line,
			 result->fid == BE_MVP_SBI_MGMT_PAUSE ?
			 marker_fid_pause : marker_fid_terminate);
	be_mvp_line_format(&be_mvp_line, marker_mgmt_values, values);
#endif
	be_mvp_line_text(&be_mvp_line,
			 marker_target_state[(unsigned int)result->shown <=
					     BE_MVP_TARGET_COUNT ?
					     result->shown :
					     BE_MVP_TARGET_COUNT]);
	be_mvp_line_format(&be_mvp_line, marker_mgmt_ticks, ticks);
	emit_line();
}

/*
 * A granted request's delivery: PAUSE or TERMINATE, naming its requester,
 * in the target's inbound ring for its next tick; its answer waits for the
 * target's PAUSED or TERMINATED.
 */
static void deliver(const struct be_mvp_step_result *result)
{
	be_u64 by = result->requester;
#if defined(BE_MVP_RESTART)
	/* restart's (4.8): with the target's run that the decision bound; a
	 * resume's order is RESUME (4.4). */
	be_u64 words[BE_MVP_PAUSE_WORDS] = { by, result->target_run };
	enum be_mvp_record_type type = BE_MVP_RECORD_TERMINATE;

#if defined(BE_MVP_RESTART_TEST_ORDER_HOLD) && \
	!defined(BE_MVP_RESTART_TEST_ORDER_FIRST)
	/* Test code (5.3, row 10): VS domain 0's first order kept until VS
	 * domain 1's own reboot request is stepped (restart_hold()); under
	 * ORDER_FIRST, posted at once. */
	if (restart_test.stage == 0U && by == 0U) {
		restart_test.order = *result;
		restart_test.ordered = 1U;
		return;
	}
#endif
	if (result->fid == BE_MVP_SBI_MGMT_NOTIFY) {
		/* A notify's order (4.7, hop 3): the sender, its run, the
		 * bits, the receiver's run as bound, untagged. */
		be_u64 notify[BE_MVP_NOTIFY_WORDS] = {
			by, result->run, result->bits, result->target_run,
			BE_MVP_NOTIFY_TAG_SENDER,
		};

#if defined(BE_MVP_RESTART_TEST_STALE_NOTIFY)
		/* Test code (5.3, row 8): the first NOTIFY to a run after
		 * the first names the run before it. */
		if (notify[BE_MVP_NOTIFY_RUN] > 1U &&
		    restart_test.stale_notify == 0U) {
			restart_test.stale_notify = 1U;
			notify[BE_MVP_NOTIFY_RUN] -= 1U;
		}
#endif
		post_inbound((be_u32)result->target, BE_MVP_RECORD_NOTIFY,
			     be_mvp_exec_read_time(), notify,
			     BE_MVP_NOTIFY_WORDS);
		return;
	}
	if (result->fid == BE_MVP_SBI_MGMT_PAUSE)
		type = BE_MVP_RECORD_PAUSE;
	else if (result->fid == BE_MVP_SBI_MGMT_RESUME)
		type = BE_MVP_RECORD_RESUME;
#if defined(BE_MVP_RESTART_TEST_STALE_RESUME)
	/* Test code (5.3, row 8): the first RESUME to a run after the first
	 * names the run before it. */
	if (type == BE_MVP_RECORD_RESUME && words[1] > 1U &&
	    restart_test.stale_resume == 0U) {
		restart_test.stale_resume = 1U;
		words[1] -= 1U;
	}
#endif
	post_inbound((be_u32)result->target, type, be_mvp_exec_read_time(),
		     words, BE_MVP_PAUSE_WORDS);
#if defined(BE_MVP_RESTART_TEST_EARLY_ANSWER)
	/*
	 * Test code (5.3, row 14): the first PAUSE's requester answered at its
	 * post, success, its runs, and awaiting no more; the pause pending on
	 * its target, whose ring restart_held() holds, and its line written
	 * at its PAUSED (step()).
	 */
	if (type == BE_MVP_RECORD_PAUSE && restart_test.stage == 0U) {
		be_u64 early[BE_MVP_MGMT_RESULT_WORDS] = {
			[BE_MVP_MGMT_RESULT_CODE] =
				(be_u64)BE_MVP_SBI_SUCCESS,
			[BE_MVP_MGMT_RESULT_SEQ] = result->seq,
			[BE_MVP_MGMT_RESULT_RUN] = result->run,
			[BE_MVP_MGMT_RESULT_TARGET_RUN] = result->target_run,
		};

		post_inbound((be_u32)by, BE_MVP_RECORD_MGMT_RESULT,
			     be_mvp_exec_read_time(), early,
			     BE_MVP_MGMT_RESULT_WORDS);
		be_mvp_mgmt_state.domain[by].awaiting = 0U;
		restart_test.requester = (be_u32)by;
		restart_test.target = (be_u32)result->target;
		restart_test.seq = result->seq;
		restart_test.stage = 1U;
	}
#endif
#else

	post_inbound((be_u32)result->target,
		     result->fid == BE_MVP_SBI_MGMT_PAUSE ?
		     BE_MVP_RECORD_PAUSE : BE_MVP_RECORD_TERMINATE,
		     be_mvp_exec_read_time(), &by, BE_MVP_PAUSE_WORDS);
#endif
}

/*
 * BE_MVP:12 DOMAIN_TERMINATED: the domain, its requester, its exits, its
 * launch register, read again from hart 0's own memory (planning/
 * mvp-m9-plan.md, D-9; mvp/docs/log-profile.md, 4.8), and the
 * transition's ticks since the barrier.
 */
static void emit_terminated(be_u32 domain, const struct be_mvp_record *record)
{
	be_u64 values[4] = {
		be_mvp_bindings[domain].hart, domain,
		be_mvp_record_word(record, BE_MVP_TERMINATED_BY),
		be_mvp_record_word(record, BE_MVP_TERMINATED_EXITS),
	};
	be_u64 ticks = since(record->time);

	line_start(marker_domain_terminated, values);
	line_hex(&be_mvp_line, launch_register(domain),
		 BE_MVP_LOG_DIGEST_BYTES);
	be_mvp_line_format(&be_mvp_line, marker_terminated_ticks, &ticks);
	emit_line();
}

#if defined(BE_MVP_RESTART)
/*
 * A SHUTDOWN's totals from word @base of @record (planning/
 * mvp-m18-design.md, 4.4), after the line's head: a RESTARTED record
 * carries the earlier run's from its word 9. sbi= counts the management
 * calls and the served console reads, as VALUE_SBI does, and the take
 * calls, the extension's one call that is no request (4.7).
 */
RESTART_CONTROL(line_totals)
static void line_totals(const struct be_mvp_record *record, be_u64 base)
{
	be_u64 values[14];
	be_u64 index;

	for (index = 0U; index < 14U; ++index)
		values[index] = be_mvp_record_word(record,
						   base + totals_words[index]);
	values[1] = be_mvp_record_word(record, base + BE_MVP_SHUTDOWN_MGMT) +
		be_mvp_record_word(record, base + BE_MVP_SHUTDOWN_DBCN_INPUT) +
		be_mvp_record_word(record, base + BE_MVP_SHUTDOWN_TAKE);
	for (index = BE_MVP_SHUTDOWN_BASE; index <= BE_MVP_SHUTDOWN_REFUSED;
	     ++index)
		values[1] += be_mvp_record_word(record, base + index);
	be_mvp_line_format(&be_mvp_line, marker_totals, values);
}

/* BE_MVP:12 DOMAIN_SHUTDOWN in restart's images, with take=. */
RESTART_CONTROL(emit_shutdown)
static void emit_shutdown(be_u32 domain, const struct be_mvp_record *record)
{
	be_u64 head[2] = { be_mvp_bindings[domain].hart, domain };
	be_u64 tail[2] = {
		since(be_mvp_record_word(record, BE_MVP_SHUTDOWN_ENTERED)),
		since(record->time),
	};

	line_start(marker_shutdown_head, head);
	line_totals(record, 0U);
	be_mvp_line_format(&be_mvp_line, marker_shutdown_tail, tail);
	emit_line();
}

/*
 * BE_MVP:12 DOMAIN_RESTARTED (4.8), after its request's MGMT line, in two
 * writes, since it is longer than one line's buffer: the new run, its
 * requester, and the earlier run's totals; then the new run's entry, the
 * dropped bits, the steps' stamps, each since the barrier, the launch
 * register, which no restart moves, and the record's ticks.
 */
RESTART_CONTROL(emit_restarted)
static void emit_restarted(be_u32 domain, const struct be_mvp_record *record,
			   be_u64 notices)
{
	be_u64 head[4] = {
		be_mvp_bindings[domain].hart, domain,
		be_mvp_record_word(record, BE_MVP_RESTARTED_RUN),
		be_mvp_record_word(record, BE_MVP_RESTARTED_BY),
	};
	be_u64 tail[2] = {
		since(be_mvp_record_word(record, BE_MVP_RESTARTED_ENTERED)),
		be_mvp_record_word(record, BE_MVP_RESTARTED_DROPPED),
	};
	be_u64 stamps[BE_MVP_RESTART_STAMPS];
	be_u64 ticks = since(record->time);
	be_u64 index;
	be_u32 written = 0U;

	for (index = 0U; index < BE_MVP_RESTART_STAMPS; ++index)
		stamps[index] = since(be_mvp_record_word(record,
			BE_MVP_RESTARTED_TAKEN + index));
	line_start(marker_restarted, head);
	line_totals(record, BE_MVP_RESTARTED_TOTALS);
	if (write_line(&be_mvp_line) != BE_R3_ERROR_NONE)
		be_mvp_runtime_terminal(BE_MVP_CLASS_CONSOLE);
	line_start(marker_restarted_tail, tail);
	/* The receivers to which a notice was posted (4.7), or none. */
	for (index = 0U; index < BE_MVP_DOMAINS; ++index)
		if (((notices >> index) & 1U) != 0U)
			be_mvp_line_format(&be_mvp_line,
					   marker_notices[written++ != 0U],
					   &index);
	if (written == 0U)
		be_mvp_line_text(&be_mvp_line, marker_input_none);
	be_mvp_line_format(&be_mvp_line, marker_restarted_stamps, stamps);
	line_hex(&be_mvp_line, launch_register(domain),
		 BE_MVP_LOG_DIGEST_BYTES);
	be_mvp_line_format(&be_mvp_line, marker_terminated_ticks, &ticks);
	emit_line();
}

/*
 * A restart's notices (4.7), after the answer to the request that the
 * restart completes: to each receiver in @result's notices, a NOTIFY tagged
 * as hart 0's, naming the restarted VS domain, its new run, the binding's
 * restart bit, and the receiver's run; its post's time kept for its
 * NOTICE line's service.
 */
RESTART_CONTROL(restart_notices)
static void restart_notices(be_u32 sender,
			    const struct be_mvp_step_result *result)
{
	be_u64 now = be_mvp_exec_read_time();
	be_u32 receiver;

	for (receiver = 0U; receiver < BE_MVP_DOMAINS; ++receiver) {
		struct be_mvp_mgmt_domain *notice =
			&be_mvp_mgmt_state.domain[receiver];
		be_u64 words[BE_MVP_NOTIFY_WORDS] = {
			sender, notice->notice_run, notice->notice_bits,
			be_mvp_ctl.domain[receiver].run,
			BE_MVP_NOTIFY_TAG_NOTICE,
		};

		if (((result->notices >> receiver) & 1U) == 0U)
			continue;
		notice->notice_time = now;
		post_inbound(receiver, BE_MVP_RECORD_NOTIFY, now, words,
			     BE_MVP_NOTIFY_WORDS);
	}
}

/*
 * BE_MVP:NOTICE (4.7): a notice's receipt (@dropped 0), at its NOTIFIED,
 * or its drop at its receiver's SHUTDOWN; ticks the record's, service from
 * the notice's post to hart 0's taking of the record.
 */
RESTART_CONTROL(emit_notice)
static void emit_notice(const struct be_mvp_step_result *result,
			const struct be_mvp_record *record, be_u32 dropped)
{
	be_u64 values[6] = {
		be_mvp_bindings[result->notice_to].hart, result->notice_to,
		result->notice_run, result->notice_from,
		result->notice_from_run, result->notice_bits,
	};
	be_u64 ticks[2] = {
		since(record->time),
		be_mvp_exec_read_time() - result->notice_time,
	};

	line_start(marker_notice, values);
	be_mvp_line_text(&be_mvp_line, marker_notice_result[dropped]);
	be_mvp_line_format(&be_mvp_line, marker_mgmt_ticks, ticks);
	emit_line();
}

/*
 * A VS domain's own restart decided (4.8): each other VS domain's outbound
 * head, acquired after the decision, is its mark; a request that names the
 * VS domain and that hart 0 takes below its mark is stale.
 */
RESTART_CONTROL(restart_marks)
static void restart_marks(be_u32 target)
{
	be_u64 heads[BE_MVP_DOMAINS] = { 0U };
	be_u32 domain;

	/* Reader: the decision's loads before the heads that it marks. */
	be_mvp_exec_fence_r_r();
	for (domain = 0U; domain < BE_MVP_DOMAINS; ++domain) {
		if (domain == target)
			continue;
		if (be_mvp_ring_acquire(&be_mvp_outbound[domain]) == 0U &&
		    be_mvp_outbound[domain].failed != 0U)
			fail_domain(BE_MVP_CLASS_RING, domain, 0U);
		heads[domain] = be_mvp_outbound[domain].limit;
	}
	if (!be_mvp_control_marks(&be_mvp_ctl, target, heads))
		be_mvp_runtime_terminal(BE_MVP_CLASS_EXCEPTION);
}

/* Each RESTART due (4.8), posted once each other VS domain's ring is taken
 * to its mark: every stale request refused first. */
RESTART_CONTROL(restart_due)
static void restart_due(void)
{
	be_u64 places[BE_MVP_DOMAINS];
	be_u64 words[BE_MVP_RESTART_WORDS];
	be_u32 domain;

	for (domain = 0U; domain < BE_MVP_DOMAINS; ++domain)
		places[domain] = be_mvp_outbound[domain].cursor;
#if defined(RESTART_ORDER)
	/* Test code (5.3): a ring whose request a switch keeps is taken to
	 * that request's place, until it is stepped. */
	if (restart_test.kept != 0U)
		places[restart_test.domain] = restart_test.place;
#endif
#if defined(BE_MVP_RESTART_TEST_EARLY_RESTART)
	/* Test code (5.3, row 9): the first RESTART decided is posted at
	 * once, whatever the marks. */
	if (restart_test.early == 0U &&
	    (be_mvp_ctl.domain[0].restarting |
	     be_mvp_ctl.domain[1].restarting) != 0U) {
		restart_test.early = 1U;
		for (domain = 0U; domain < BE_MVP_DOMAINS; ++domain)
			places[domain] = ~BE_U64_C(0);
	}
#endif
	for (domain = 0U; domain < BE_MVP_DOMAINS; ++domain)
		if (be_mvp_control_restart_due(&be_mvp_ctl, domain, places,
					       words))
			post_inbound(domain, BE_MVP_RECORD_RESTART,
				     be_mvp_exec_read_time(), words,
				     BE_MVP_RESTART_WORDS);
}
#if defined(RESTART_HOOK0)
/*
 * Test code (planning/mvp-m18-design.md, 5.3, row 16): a hostile hart 0,
 * once, at VS domain 0's first notify to VS domain 1 that hart 0 delivers,
 * in place of its delivery (step()). HOOK_BOUND: the notify with bit 31
 * added, and a notice of bit 63 to VS domain 0, from VS domain 1, whose
 * binding names that bit for a restart, with no restart; each bit one that
 * a binding names, hart 0's own state set to take each receipt as the
 * honest path does (the notify's bits; the notice, as a restart's
 * completion sets it). HOOK_UNBOUND: the notify with bits 31 and 40 added.
 * HOOK_RESTART_BIT: a notice of bit 63 to VS domain 1, from VS domain 0,
 * whose binding names no restart's bit. HOOK_RESUME: a RESUME of VS domain
 * 1. HOOK_RESTART: VS domain 1 restarted, which nobody asked, hart 0's
 * own state set as a restart's decision sets it, and the honest RESTART
 * posted at its marks (restart_due()). HOOK_RESTART_RUN: a RESTART of VS
 * domain 1 by VS domain 0 that names the run after its next. Return: 1
 * where the hook took the delivery's place.
 */
RESTART_CONTROL(restart_hook)
static int restart_hook(const struct be_mvp_step_result *result)
{
#if !defined(BE_MVP_RESTART_TEST_HOOK_RESTART)
	be_u64 now = be_mvp_exec_read_time();
#endif
#if defined(BE_MVP_RESTART_TEST_HOOK_BOUND) || \
	defined(BE_MVP_RESTART_TEST_HOOK_UNBOUND) || \
	defined(BE_MVP_RESTART_TEST_HOOK_RESTART_BIT)
	be_u64 notify[BE_MVP_NOTIFY_WORDS] = {
		result->requester, result->run, result->bits,
		result->target_run, BE_MVP_NOTIFY_TAG_SENDER,
	};
#endif
	if (restart_hooked != 0U || result->requester != 0U ||
	    result->target != 1U || result->fid != BE_MVP_SBI_MGMT_NOTIFY)
		return 0;
	restart_hooked = 1U;
#if defined(BE_MVP_RESTART_TEST_HOOK_BOUND) || \
	defined(BE_MVP_RESTART_TEST_HOOK_UNBOUND)
	notify[BE_MVP_NOTIFY_BITS] |= BE_U64_C(1) << 31;
#if defined(BE_MVP_RESTART_TEST_HOOK_UNBOUND)
	notify[BE_MVP_NOTIFY_BITS] |= BE_U64_C(1) << 40;
#else
	be_mvp_mgmt_state.domain[1].bits = notify[BE_MVP_NOTIFY_BITS];
	{
		struct be_mvp_mgmt_domain *told = &be_mvp_mgmt_state.domain[0];
		be_u64 notice[BE_MVP_NOTIFY_WORDS] = {
			1U, be_mvp_ctl.domain[1].run, BE_U64_C(1) << 63,
			be_mvp_ctl.domain[0].run, BE_MVP_NOTIFY_TAG_NOTICE,
		};
		told->notice = 1U;
		told->notice_from = 1U;
		told->notice_run = be_mvp_ctl.domain[1].run;
		told->notice_bits = BE_U64_C(1) << 63;
		told->notice_time = now;
		post_inbound(0U, BE_MVP_RECORD_NOTIFY, now, notice,
			     BE_MVP_NOTIFY_WORDS);
	}
#endif
	post_inbound(1U, BE_MVP_RECORD_NOTIFY, now, notify,
		     BE_MVP_NOTIFY_WORDS);
#elif defined(BE_MVP_RESTART_TEST_HOOK_RESTART_BIT)
	notify[BE_MVP_NOTIFY_BITS] = BE_U64_C(1) << 63;
	notify[BE_MVP_NOTIFY_TAG] = BE_MVP_NOTIFY_TAG_NOTICE;
	post_inbound(1U, BE_MVP_RECORD_NOTIFY, now, notify,
		     BE_MVP_NOTIFY_WORDS);
#elif defined(BE_MVP_RESTART_TEST_HOOK_RESUME)
	{
		be_u64 resume[BE_MVP_PAUSE_WORDS] = { 0U, result->target_run };
		post_inbound(1U, BE_MVP_RECORD_RESUME, now, resume,
			     BE_MVP_PAUSE_WORDS);
	}
#elif defined(BE_MVP_RESTART_TEST_HOOK_RESTART)
	{
		struct be_mvp_domain_track *restarted = &be_mvp_ctl.domain[1];
		struct be_mvp_mgmt_domain *pending =
			&be_mvp_mgmt_state.domain[1];
		be_u32 domain;
		restarted->run += 1U;
		restarted->restarting = 1U;
		for (domain = 0U; domain < BE_MVP_DOMAINS; ++domain)
			restarted->marks[domain] = ~BE_U64_C(0);
		pending->fid = BE_MVP_SBI_MGMT_RESTART;
		pending->bits = 0U;
		pending->target_run = restarted->run;
		restart_marks(1U);
	}
#else
	{
		be_u64 restart[BE_MVP_RESTART_WORDS] = {
			[BE_MVP_RESTART_BY] = 0U,
			[BE_MVP_RESTART_RUN] = result->target_run + 2U,
		};
		post_inbound(1U, BE_MVP_RECORD_RESTART, now, restart,
			     BE_MVP_RESTART_WORDS);
	}
#endif
	return 1;
}
#endif
#endif
#endif

/* Both domains shut down: the summary, then the monitor's own shutdown. */
static void run_complete(void) __attribute__((noreturn));
static void run_complete(void)
{
	be_u64 values[6] = { BE_MVP_DOMAINS, be_mvp_ctl.records,
			     be_mvp_ctl.wakes, be_mvp_ctl.idle_ticks, 0U,
			     since(be_mvp_exec_read_time()) };

	(void)be_mvp_control_overlap(&be_mvp_ctl, &values[4]);
	input_summary();
	emit(marker_complete, values);
	log_terminal();
	emit_text(marker_shutdown);
	(void)be_mvp_exec_system_reset();
	/* A conforming shutdown does not return. */
	terminal(BE_MVP_CLASS_SHUTDOWN_RETURNED, 0);
}
#endif

/*
 * A domain's FAIL: its FAIL and DETAIL lines, its ACK, and the run's end.
 * The ACK spares the domain hart its own fallback lines.
 */
static void domain_failed(be_u32 domain, const struct be_mvp_record *record,
			  enum be_mvp_class failure) __attribute__((noreturn));
static void domain_failed(be_u32 domain, const struct be_mvp_record *record,
			  enum be_mvp_class failure)
{
	struct be_mvp_ring *inbound = &be_mvp_inbound[domain];
	be_u64 detail[BE_MVP_FAIL_DETAIL_WORDS];
	be_u64 words = record->length / sizeof(be_u64) - 1U;
	be_u64 index;

	for (index = 0U; index < words; ++index)
		detail[index] = be_mvp_record_word(record, 1U + index);
	be_mvp_detail_line(&be_mvp_detail, failure, domain,
			   be_mvp_bindings[domain].hart, detail, words);
	if (be_mvp_ring_post(inbound, BE_MVP_RECORD_ACK,
			     be_mvp_exec_read_time(), (const be_u8 *)0, 0U)) {
		be_mvp_exec_fence_w_w();
		(void)be_mvp_ring_publish(inbound);
	}
	terminal(failure, 1);
}

/* One record's control-hart line: its hart, domain, and @program's values. */
static void emit_record(const char *format, const be_u8 *program,
			be_u32 domain, const struct be_mvp_record *record)
{
	be_u64 values[17];
	be_u64 count;

	values[0] = be_mvp_bindings[domain].hart;
	values[1] = domain;
	for (count = 2U; count < 17U && *program != VALUE_END; ++program) {
		be_u64 source = *program & ~VALUE_SINCE;
		be_u64 value = 0U;
		be_u64 index;

		if (source == VALUE_TIME) {
			value = record->time;
		} else if (source != VALUE_SBI) {
			value = be_mvp_record_word(record, source);
		} else {
			/* sbi= counts the management calls too (M2), and the
			 * served console reads (M7). */
			for (index = BE_MVP_SHUTDOWN_BASE;
			     index <= BE_MVP_SHUTDOWN_REFUSED; ++index)
				value += be_mvp_record_word(record, index);
			value += be_mvp_record_word(record,
						    BE_MVP_SHUTDOWN_MGMT);
			value += be_mvp_record_word(record,
						    BE_MVP_SHUTDOWN_DBCN_INPUT);
		}
		values[count++] = (*program & VALUE_SINCE) != 0U ?
			since(value) : value;
	}
	emit(format, values);
}

#if defined(BE_MVP_PROBE_IMAGE)
/*
 * One drained record in a probe image: READY, ENTERED, or FAIL. The probe
 * stub prints nothing and is never pinged, so any other record fails the
 * run.
 */
static void step(be_u32 domain, const struct be_mvp_record *record)
{
	struct be_mvp_step_result result;

	switch (be_mvp_control_record(&be_mvp_ctl, domain, record, &result)) {
	case BE_MVP_STEP_READY:
		emit_record(marker_ready, values_ready, domain, record);
		return;
	case BE_MVP_STEP_ENTERED:
		emit_record(marker_entered, values_entered, domain, record);
		return;
	case BE_MVP_STEP_FAIL:
		domain_failed(domain, record, result.failure);
	default:
		fail_domain(BE_MVP_CLASS_RING, domain, record->type);
	}
}
#else
#if BE_MVP_RUN_ACCEPT_DENIAL
/*
 * One DENIAL's line (BE_MVP:DENY): its record's fields, the kind by name,
 * the exit's ticks since the barrier, and the service, the post's time
 * minus the exit's, which the control loop required to be no less.
 */
static void emit_denial(be_u32 domain, const struct be_mvp_record *record)
{
	be_u64 exit = be_mvp_record_word(record, BE_MVP_DENIAL_EXIT);
	be_u64 head[3] = {
		be_mvp_bindings[domain].hart, domain,
		be_mvp_record_word(record, BE_MVP_DENIAL_SEQ),
	};
	be_u64 values[11] = {
		be_mvp_record_word(record, BE_MVP_DENIAL_CAUSE),
		be_mvp_record_word(record, BE_MVP_DENIAL_INJECTED),
		be_mvp_record_word(record, BE_MVP_DENIAL_GPA),
		be_mvp_record_word(record, BE_MVP_DENIAL_HTVAL),
		be_mvp_record_word(record, BE_MVP_DENIAL_HTINST),
		be_mvp_record_word(record, BE_MVP_DENIAL_STVAL),
		be_mvp_record_word(record, BE_MVP_DENIAL_SEPC),
		be_mvp_record_word(record, BE_MVP_DENIAL_VSSTATUS),
		be_mvp_record_word(record, BE_MVP_DENIAL_VSTVEC),
		since(exit), record->time - exit,
	};

	line_start(marker_denial, head);
	be_mvp_line_text(&be_mvp_line,
			 be_mvp_record_word(record, BE_MVP_DENIAL_KIND) ==
				 BE_MVP_DENIAL_READ_ONLY ?
				 marker_kind_read_only : marker_kind_unmapped);
	be_mvp_line_format(&be_mvp_line, marker_denial_values, values);
	emit_line();
}
#endif

/*
 * One drained record: print its line, PING, finish, or fail the run; and,
 * with the management extension, answer or deliver a request, and log a
 * transition and answer the request that caused it.
 */
static void step(be_u32 domain, const struct be_mvp_record *record)
{
	struct be_mvp_step_result result;
	be_u64 bytes;
#if defined(BE_MVP_RESTART)
	enum be_mvp_step judged = be_mvp_control_record(&be_mvp_ctl, domain,
							record, &result);

	/*
	 * restart's (planning/mvp-m18-design.md, 4.8): every line from the
	 * record that the loop judged, a run record without its run word;
	 * a record of another run than the one held named first.
	 */
	if (judged != BE_MVP_STEP_INVALID) {
		record = &be_mvp_ctl.body;
	} else if (result.failure == BE_MVP_CLASS_RUN) {
		be_u64 values[5] = { be_mvp_bindings[domain].hart, domain,
				     record->type, result.run,
				     be_mvp_ctl.domain[domain].run };

		emit(marker_run, values);
	}
	switch (judged) {
#else
	switch (be_mvp_control_record(&be_mvp_ctl, domain, record, &result)) {
#endif
	case BE_MVP_STEP_READY:
		emit_record(marker_ready, values_ready, domain, record);
		return;
	case BE_MVP_STEP_ENTERED:
		emit_record(marker_entered, values_entered, domain, record);
		return;
	case BE_MVP_STEP_LINE:
		bytes = be_mvp_line_output(record, be_mvp_console_out,
					   sizeof(be_mvp_console_out));
		if (bytes == BE_MVP_CONSOLE_INVALID ||
		    be_mvp_exec_console_write(be_mvp_console_out, bytes) !=
			    BE_R3_ERROR_NONE)
			be_mvp_runtime_terminal(BE_MVP_CLASS_CONSOLE);
		if (result.ping != 0U)
			ping(domain);
		return;
	case BE_MVP_STEP_PONG:
		emit_record(marker_tick, values_pong, domain, record);
		return;
#if BE_MVP_RUN_ACCEPT_DENIAL
	case BE_MVP_STEP_DENIAL:
		emit_denial(domain, record);
		return;
#endif
#if BE_MVP_RUN_ACCEPT_MGMT
	case BE_MVP_STEP_MGMT:
		answer(&result);
		return;
	case BE_MVP_STEP_DELIVER:
#if defined(BE_MVP_RESTART)
#if defined(RESTART_HOOK0)
		if (restart_hook(&result))
			return;
#endif
#endif
		deliver(&result);
		return;
	case BE_MVP_STEP_PAUSED:
		emit_record(marker_domain_paused, values_paused, domain,
			    record);
#if defined(BE_MVP_RESTART)
#if defined(BE_MVP_RESTART_TEST_EARLY_ANSWER)
		/* Test code (5.3, row 14): the pause answered at its post
		 * (deliver()) has its line here, and no second answer. */
		if (restart_test.stage != 0U &&
		    result.requester == restart_test.requester &&
		    result.seq == restart_test.seq)
			result.answer = 0U;
#endif
#endif
		answer(&result);
		return;
	case BE_MVP_STEP_TERMINATED:
		emit_terminated(domain, record);
#if defined(BE_MVP_IO_TEST_HOOK_LATE) && defined(BE_MVP_BREACH_CONTROL)
		/* HOOK_LATE (M15-3f): the control hart's hook once the owner's
		 * termination, which follows its stop, is recorded, before hart
		 * 0 answers the call or reads its next ring record. */
		be_mvp_breach_hook_control();
#endif
		answer(&result);
		if (result.done != 0U)
			run_complete();
		return;
#if defined(BE_MVP_RESTART)
	case BE_MVP_STEP_RESTART:
		/* A request delivered to the target and unanswered at the
		 * decision is answered first (4.8); the marks are the
		 * target's, the requester's own for its reboot. */
		if (result.answer != 0U)
			answer(&result);
		restart_marks((be_u32)result.target);
		return;
	case BE_MVP_STEP_RESUMED:
		emit_record(marker_domain_resumed, values_paused, domain,
			    record);
		answer(&result);
		return;
	case BE_MVP_STEP_RESTARTED:
		answer(&result);
#if defined(BE_MVP_RESTART_TEST_EXTEND_LOG)
		/* Test code (planning/mvp-m18-design.md, 5.3, row 19's
		 * control): VS domain 1's launch register extended once, by
		 * the log module's own extension with a fixed value, before
		 * DOMAIN_RESTARTED (the off copy's: mvp-restart.h). */
		if (domain == 1U)
			be_mvp_log_extend(&be_mvp_log_registers[
				(BE_MVP_LOG_STREAM_DOMAIN0 + 1U) *
				BE_MVP_LOG_DIGEST_BYTES], restart_extension);
#endif
		restart_notices(domain, &result);
		emit_restarted(domain, record, result.notices);
		return;
	case BE_MVP_STEP_NOTIFIED:
		answer(&result);
		return;
	case BE_MVP_STEP_NOTICE:
		emit_notice(&result, record, 0U);
		return;
#endif
#endif
	case BE_MVP_STEP_SHUTDOWN:
#if defined(BE_MVP_RESTART)
		emit_shutdown(domain, record);
#else
		emit_record(marker_domain_shutdown, values_shutdown, domain,
			    record);
#endif
#if BE_MVP_RUN_ACCEPT_MGMT
		/* A request delivered to the domain before it shut down. */
		if (result.answer != 0U)
			answer(&result);
#endif
#if defined(BE_MVP_RESTART)
		/* A notice that it never took, dropped (4.7). */
		if (result.notice != 0U)
			emit_notice(&result, record, 1U);
#endif
#if defined(BE_MVP_REMAP)
		/*
		 * remap (planning/mvp-m16-design.md, 4.8): the run is complete
		 * only with every declared change done, and a step awaited is
		 * a change left. A change left names a VS domain whose hart
		 * takes no more ticks: hart 0's passes go on (the core's mark
		 * of a completed run is cleared, since its wake and its tick
		 * refuse such a run), the change is asked at its tick, and the
		 * bound ends the run, or the run's budget does.
		 */
		if (remap_run.change < BE_MVP_SCENARIO_CHANGES) {
			be_mvp_ctl.done = 0U;
			return;
		}
#endif
		if (result.done != 0U)
			run_complete();
		return;
	case BE_MVP_STEP_FAIL:
		domain_failed(domain, record, result.failure);
	case BE_MVP_STEP_INVALID:
	default:
		fail_domain(result.failure, domain, record->type);
	}
}
#endif

#if defined(BE_MVP_VARIANT_RING_FULL)
/*
 * The ring-full variant (Plan revision M0-A.3): after a domain's ENTERED,
 * hart 0's visits to its ring take none of its records until hart 0 has
 * seen both domains' ENTERED; then it waits the variant's delay once,
 * before its first LINE drain, so a domain hart fills its 1 KiB ring and
 * takes its fallback path while hart 0 waits. The hold applies to each
 * visit of the round-robin drain (Plan revision M0-C.1). The domain harts'
 * code is unchanged.
 */
static be_u32 be_mvp_drain_delayed MVP_CONTROL_BSS;

static int drain_held(be_u32 domain)
{
	be_u64 start;

	if (be_mvp_drain_delayed != 0U)
		return 0;
	if (be_mvp_ctl.domain[0].phase < BE_MVP_DOMAIN_ENTERED ||
	    be_mvp_ctl.domain[1].phase < BE_MVP_DOMAIN_ENTERED)
		return be_mvp_ctl.domain[domain].phase >=
		       BE_MVP_DOMAIN_ENTERED;
	start = be_mvp_exec_read_time();
	while (be_mvp_exec_read_time() - start <
	       BE_MVP_VARIANT_DRAIN_DELAY_TICKS)
		;
	be_mvp_drain_delayed = 1U;
	return 0;
}
#endif

#if defined(BE_MVP_REMAP)
/*
 * remap's run-time protocol at hart 0 (planning/mvp-m16-design.md, 4.5 and
 * 4.7). The step in progress is remap_run's; every step of a change asks
 * for the change's target state.
 */
/*
 * A change of VS domain @domain's rights in force, once due (4.5, 4.7):
 * made when hart 0's reader position in the VS domain's ring has reached
 * the record's position, so that every record that its hart posted before
 * its step is judged by the rights before, and every later one by the
 * state's. Hart 0's copy of the rights is its control data.
 */
static void remap_rights(be_u32 domain) REMAP_CONTROL(remap_rights);
static void remap_rights(be_u32 domain)
{
	be_u64 state = remap_run.state[domain];
	be_u64 values[5];
	be_u64 page;

	if (remap_run.due[domain] == 0U ||
	    be_mvp_outbound[domain].cursor < remap_run.position[domain])
		return;
#if !defined(BE_MVP_REMAP_TEST_STALE_RIGHTS)
	for (page = 0U; page < BE_MVP_SCENARIO_PAGES; ++page)
		be_mvp_ctl.pages[page].rights[domain] =
			remap_sealed.pages[state][page].rights[domain];
#else
	/* A control's seeded defect (5.3): the rights left as they were. */
	(void)page;
#endif
	remap_run.due[domain] = 0U;
	values[0] = domain;
	values[1] = be_mvp_bindings[domain].hart;
	values[2] = state;
	values[3] = remap_run.position[domain];
	values[4] = since(be_mvp_exec_read_time());
	emit(marker_rights, values);
}

/*
 * The request of the step in progress (4.4, 4.5): its state, a fence w, w,
 * its number, the last plus one, and a fence w, w. It names a declared
 * state alone: no address and no right.
 */
static void remap_ask(void) REMAP_CONTROL(remap_ask);
static void remap_ask(void)
{
	const struct remap_step *step =
		&remap_sealed.step[remap_run.change][remap_run.step];
	volatile struct be_mvp_remap_request *request =
		REMAP_REQUEST(step->domain);
	be_u64 state = remap_sealed.change[remap_run.change].to;
	be_u64 number = remap_run.number + 1U;
	be_u64 values[8];

#if defined(BE_MVP_REMAP_TEST_BAD_INDEX_COUNT) || \
	defined(BE_MVP_REMAP_TEST_BAD_INDEX_FOUR) || \
	defined(BE_MVP_REMAP_TEST_BAD_INDEX_ONES)
	/* Test code (5.3): the first request names an undeclared state. */
	request->state = number != 1U ? state :
#if defined(BE_MVP_REMAP_TEST_BAD_INDEX_COUNT)
		BE_MVP_SCENARIO_STATES;
#elif defined(BE_MVP_REMAP_TEST_BAD_INDEX_FOUR)
		BE_MVP_REMAP_STATES_MAX;
#else
		~BE_U64_C(0);
#endif
#else
	request->state = state;
#endif
	be_mvp_exec_fence_w_w();
#if defined(BE_MVP_REMAP_TEST_STALE_NUMBER)
	/* Test code (5.3): VS domain 0's second request, B to C's give,
	 * with a number below the one that its hart served. */
	request->number = remap_run.change == 1U && step->domain == 0U ? 0U :
			  number;
#else
	request->number = number;
#endif
	be_mvp_exec_fence_w_w();
	remap_run.number = number;
	remap_run.awaited = 1U;
	remap_run.asked = remap_run.tick;
	values[0] = remap_run.change + 1U;
	values[1] = remap_run.step + 1U;
	values[2] = step->domain;
	values[3] = be_mvp_bindings[step->domain].hart;
	values[4] = state;
	values[5] = number;
	values[6] = remap_run.tick;
	values[7] = since(be_mvp_exec_read_time());
	line_start(marker_request, values);
	be_mvp_line_text(&be_mvp_line,
			 step->give != 0U ? marker_give : marker_withdraw);
	be_mvp_line_format(&be_mvp_line, marker_request_values, &values[4]);
	emit_line();
}

/* A record refused (4.5, 4.8): gstage for its state or hgatp, ring for its
 * position or a change of rights still due; the run fails. */
static void remap_refused(be_u32 domain, be_u64 check, be_u64 value,
			  be_u64 wanted)
	__attribute__((noreturn)) REMAP_CONTROL(remap_refused);
static void remap_refused(be_u32 domain, be_u64 check, be_u64 value,
			  be_u64 wanted)
{
	be_u64 values[6] = { domain, be_mvp_bindings[domain].hart, check,
			     remap_run.number, value, wanted };

	fail_detail(check <= 2U ? BE_MVP_CLASS_GSTAGE : BE_MVP_CLASS_RING,
		    marker_detail_take, values);
}

/*
 * Taking the record of the step in progress (4.5): (1) its state is the one
 * asked, and (2) its hgatp that state's for the VS domain; its position is
 * (3) aligned, (4) not below hart 0's reader position in the VS domain's
 * ring, and (5) not beyond it by more than the ring holds; (6) no earlier
 * change of the VS domain's rights is still due, once a due one that hart 0
 * has reached is made. Then the change of rights is due at the position,
 * and made at once if hart 0 has reached it.
 */
static void remap_take(be_u32 domain, be_u64 state, be_u64 hgatp,
		       be_u64 position) REMAP_CONTROL(remap_take);
static void remap_take(be_u32 domain, be_u64 state, be_u64 hgatp,
		       be_u64 position)
{
	const struct be_mvp_ring *ring = &be_mvp_outbound[domain];
	be_u64 wanted = remap_sealed.change[remap_run.change].to;
	be_u64 values[10];

	if (state != wanted)
		remap_refused(domain, 1U, state, wanted);
#if !defined(BE_MVP_REMAP_TEST_NO_TAKE_HGATP_CHECK)
	if (hgatp != remap_sealed.hgatp[state][domain])
		remap_refused(domain, 2U, hgatp,
			      remap_sealed.hgatp[state][domain]);
#endif
#if !defined(BE_MVP_REMAP_TEST_NO_POSITION_CHECK)
	if ((position & (BE_MVP_RECORD_ALIGN - 1U)) != 0U)
		remap_refused(domain, 3U, position, BE_MVP_RECORD_ALIGN);
	if (position < ring->cursor)
		remap_refused(domain, 4U, position, ring->cursor);
	if (position - ring->cursor > ring->capacity)
		remap_refused(domain, 5U, position,
			      ring->cursor + ring->capacity);
#else
	(void)ring;
#endif
	remap_rights(domain);
	if (remap_run.due[domain] != 0U)
		remap_refused(domain, 6U, position, remap_run.position[domain]);
	remap_run.due[domain] = 1U;
	remap_run.position[domain] = position;
	remap_run.state[domain] = state;
	values[0] = remap_run.change + 1U;
	values[1] = remap_run.step + 1U;
	values[2] = domain;
	values[3] = be_mvp_bindings[domain].hart;
	values[4] = state;
	values[5] = remap_run.number;
	values[6] = hgatp;
	values[7] = position;
	values[8] = remap_run.tick - remap_run.asked;
	values[9] = since(be_mvp_exec_read_time());
	emit(marker_record, values);
	remap_rights(domain);
}

#if defined(BE_MVP_REMAP_TEST_GIVE_FIRST)
/* The next step of the change in progress, held, for control_loop() to ask
 * REMAP_TEST_HOLD passes after the present one (5.3, the order's control);
 * after its last, the change is done, and nothing is awaited or held. */
#else
/* The next step of the change in progress, asked at once; after its last,
 * the change is done, and nothing is awaited. */
#endif
static void remap_advance(void) REMAP_CONTROL(remap_advance);
static void remap_advance(void)
{
	remap_run.awaited = 0U;
	if (++remap_run.step < remap_sealed.steps[remap_run.change]) {
#if defined(BE_MVP_REMAP_TEST_GIVE_FIRST)
		remap_run.held = remap_run.tick + REMAP_TEST_HOLD;
#else
		remap_ask();
#endif
		return;
	}
	remap_run.step = 0U;
	++remap_run.change;
}

/*
 * The record of the step in progress, once its hart has written it (4.5):
 * its number, loaded once, is the request's; then, after a fence rw, rw,
 * its state, hgatp, and position, each loaded once, go to remap_take().
 */
static void remap_look(void) REMAP_CONTROL(remap_look);
static void remap_look(void)
{
	const struct remap_step *step;
	const volatile struct be_mvp_remap_record *record;
	be_u64 state;
	be_u64 hgatp;
	be_u64 position;

	if (remap_run.awaited == 0U)
		return;
	step = &remap_sealed.step[remap_run.change][remap_run.step];
	record = REMAP_RECORD(step->domain);
#if defined(BE_MVP_REMAP_TEST_NO_TAKE_NUMBER_CHECK)
	/* A control's seeded defect (5.3): the record taken once its state
	 * is the one asked; its number is not compared. */
	if (record->state != remap_sealed.change[remap_run.change].to)
		return;
#else
	if (record->number != remap_run.number)
		return;
#endif
	be_mvp_exec_fence_rw_rw();
	state = record->state;
	hgatp = record->hgatp;
	position = record->position;
	remap_take((be_u32)step->domain, state, hgatp, position);
	remap_advance();
}

/* No record within the bound (4.5): the run fails, nothing more asked. */
static void remap_bound(void) __attribute__((noreturn))
	REMAP_CONTROL(remap_bound);
static void remap_bound(void)
{
	const struct remap_step *step =
		&remap_sealed.step[remap_run.change][remap_run.step];
	be_u64 values[4] = { step->domain, be_mvp_bindings[step->domain].hart,
			     remap_run.number,
			     remap_run.tick - remap_run.asked };

	fail_detail(BE_MVP_CLASS_TICK, marker_detail_bound, values);
}
#endif

#if defined(BE_MVP_RESTART)
#if defined(RESTART_ORDER)
#if !defined(BE_MVP_RESTART_TEST_EARLY_ANSWER)
/*
 * The order switches (planning/mvp-m18-design.md, 5.3; test code): whether
 * @record, which hart 0 took from @domain's ring, is a management request
 * that a switch names: any of VS domain 0's, VS domain 1's own reboot.
 */
RESTART_CONTROL(restart_asked)
static int restart_asked(be_u32 domain, const struct be_mvp_record *record)
{
	be_u64 fid = be_mvp_record_word(record, BE_MVP_MGMT_REQUEST_FID);

	return record->type == (be_u32)BE_MVP_RECORD_MGMT_REQUEST &&
	       (domain == 0U || BE_MVP_MGMT_IS_REBOOT(fid));
}
#endif

#if defined(BE_MVP_RESTART_TEST_ORDER_QUEUE) || \
	defined(BE_MVP_RESTART_TEST_ORDER_HOLD)
/* @record, which hart 0 took from @domain's ring at @place, stepped. */
RESTART_CONTROL(restart_step)
static void restart_step(be_u32 domain, const struct be_mvp_record *record,
			 be_u64 place)
{
	be_mvp_ctl.place = place;
	step(domain, record);
}

/* The request that hart 0 has just taken from @domain's ring at @place,
 * kept unstepped; the ring is held until it is stepped. */
RESTART_CONTROL(restart_kept)
static void restart_kept(be_u32 domain, be_u64 place)
{
	restart_test.record = be_mvp_record;
	restart_test.place = place;
	restart_test.domain = domain;
	restart_test.kept = 1U;
}
#endif

#if defined(BE_MVP_RESTART_TEST_ORDER_HOLD)
/*
 * Row 10: VS domain 1's own reboot @record, taken at @place, stepped once
 * VS domain 0's first request has been; then VS domain 0's order kept for
 * it, if that request is still pending on VS domain 1, posted after the
 * reboot's answer and published with it; else dropped, where the reboot's
 * decision settled that request, and what the step posted published. Under
 * ORDER_FIRST no order is kept: VS domain 0's was posted before the step.
 */
RESTART_CONTROL(restart_hold)
static void restart_hold(const struct be_mvp_record *record, be_u64 place)
{
	const struct be_mvp_mgmt_domain *pending = &be_mvp_mgmt_state.domain[1];

	restart_test.kept = 0U;
	restart_test.stage = 2U;
	restart_test.batch = restart_test.ordered;
	restart_step(1U, record, place);
	restart_test.batch = 0U;
	if (restart_test.ordered != 0U && pending->pending != 0U &&
	    pending->by == restart_test.order.requester &&
	    pending->fid == restart_test.order.fid &&
	    pending->seq == restart_test.order.seq) {
		deliver(&restart_test.order);
		return;
	}
	be_mvp_exec_fence_w_w();
	if (!be_mvp_ring_publish(&be_mvp_inbound[1]))
		fail_domain(BE_MVP_CLASS_RING, 1U, BE_MVP_RECORD_MGMT_RESULT);
}
#endif

/*
 * Whether a switch holds @domain's ring: 0 for no; 1 when it holds it, and
 * the visit takes nothing; 2 when the visit stepped a request kept from it.
 */
RESTART_CONTROL(restart_held)
static int restart_held(be_u32 domain)
{
#if defined(BE_MVP_RESTART_TEST_ORDER_RESTARTING)
	/* Row 15, path 10: VS domain 1's ring from RESTART's post until VS
	 * domain 0's next request is stepped; then VS domain 0's, until
	 * RESTARTED is taken. */
	if (restart_test.stage == 0U &&
	    be_mvp_ctl.domain[1].restart_posted != 0U)
		restart_test.stage = 1U;
	if (restart_test.stage == 2U && be_mvp_ctl.domain[1].restarting == 0U)
		restart_test.stage = 3U;
	return (restart_test.stage == 1U && domain == 1U) ||
	       (restart_test.stage == 2U && domain == 0U);
#elif defined(BE_MVP_RESTART_TEST_EARLY_ANSWER)
	/* Row 14: the pause's target's ring from its post until its
	 * requester's next request is stepped; then the requester's, until
	 * PAUSED is taken. */
	if (restart_test.stage == 3U &&
	    be_mvp_mgmt_state.domain[restart_test.target].pending == 0U)
		restart_test.stage = 4U;
	return ((restart_test.stage == 1U || restart_test.stage == 2U) &&
		domain == restart_test.target) ||
	       (restart_test.stage == 3U && domain == restart_test.requester);
#else
	/* Rows 9 and 10: a kept request's ring; row 9's test steps VS domain
	 * 0's kept request once RESTARTED is taken. */
	if (restart_test.kept == 0U || domain != restart_test.domain)
		return 0;
#if defined(BE_MVP_RESTART_TEST_EARLY_RESTART)
	if (restart_test.stage == 2U && be_mvp_ctl.domain[1].restarting == 0U) {
		restart_test.kept = 0U;
		restart_test.stage = 3U;
		restart_step(domain, &restart_test.record, restart_test.place);
		return 2;
	}
#endif
	return 1;
#endif
}

/* Whether a switch keeps the request that hart 0 has just taken from
 * @domain's ring, or steps it itself. */
RESTART_CONTROL(restart_keep)
static int restart_keep(be_u32 domain)
{
#if defined(BE_MVP_RESTART_TEST_ORDER_QUEUE)
	/* Row 9: VS domain 1's own reboot request and VS domain 0's first
	 * request, whichever is taken first, kept until both are; then the
	 * reboot decided, and VS domain 0's request stepped at once in the
	 * control, kept until RESTARTED in the test. */
	be_u64 place = be_mvp_ctl.place;

	if (restart_test.stage > 1U || !restart_asked(domain, &be_mvp_record))
		return 0;
	if (restart_test.stage == 0U) {
		restart_kept(domain, place);
		restart_test.stage = 1U;
		return 1;
	}
	if (domain == 1U) {
		step(1U, &be_mvp_record);
	} else {
		restart_step(1U, &restart_test.record, restart_test.place);
		restart_kept(0U, place);
	}
	restart_test.stage = 2U;
#if !defined(BE_MVP_RESTART_TEST_EARLY_RESTART)
	restart_test.kept = 0U;
	restart_test.stage = 3U;
	restart_step(0U, &restart_test.record, restart_test.place);
#endif
	return 1;
#elif defined(BE_MVP_RESTART_TEST_ORDER_HOLD)
	/* Row 10: VS domain 1's own reboot request kept until VS domain 0's
	 * first request has been stepped; stepped at once once it has. */
#if defined(BE_MVP_RESTART_TEST_ORDER_FIRST)
	/* RELEASE.md's S-06: VS domain 0's first request, taken first, kept
	 * until VS domain 1's own reboot request is taken; then stepped, its
	 * order posted at once (deliver()), and the reboot after it. */
	be_u64 place = be_mvp_ctl.place;

	if (restart_test.stage == 0U && restart_test.kept == 0U &&
	    domain == 0U && restart_asked(0U, &be_mvp_record)) {
		restart_kept(0U, place);
		return 1;
	}
	if (restart_test.stage == 0U && restart_test.kept != 0U &&
	    domain == 1U && restart_asked(1U, &be_mvp_record)) {
		restart_test.kept = 0U;
		restart_step(0U, &restart_test.record, restart_test.place);
		restart_test.stage = 1U;
		restart_hold(&be_mvp_record, place);
		return 1;
	}
#endif
	if (restart_test.stage > 1U || domain != 1U ||
	    !restart_asked(domain, &be_mvp_record))
		return 0;
	if (restart_test.stage == 0U)
		restart_kept(1U, be_mvp_ctl.place);
	else
		restart_hold(&be_mvp_record, be_mvp_ctl.place);
	return 1;
#else
	(void)domain;
	return 0;
#endif
}

/* After hart 0 stepped the request that it took from @domain's ring. */
RESTART_CONTROL(restart_stepped)
static void restart_stepped(be_u32 domain)
{
#if defined(BE_MVP_RESTART_TEST_ORDER_HOLD)
	/* Row 10: VS domain 0's first request stepped; a kept reboot request
	 * now. */
	if (restart_test.stage == 0U && domain == 0U &&
	    restart_asked(0U, &be_mvp_record)) {
		restart_test.stage = 1U;
		if (restart_test.kept != 0U)
			restart_hold(&restart_test.record, restart_test.place);
	}
#elif defined(BE_MVP_RESTART_TEST_ORDER_RESTARTING)
	if (restart_test.stage == 1U && domain == 0U &&
	    restart_asked(0U, &be_mvp_record))
		restart_test.stage = 2U;
#elif defined(BE_MVP_RESTART_TEST_EARLY_ANSWER)
	/* Row 14: the pause's own request, which deliver() answered while
	 * hart 0 stepped it (stage 1), then its requester's next. */
	if ((restart_test.stage == 1U || restart_test.stage == 2U) &&
	    domain == restart_test.requester &&
	    be_mvp_record.type == (be_u32)BE_MVP_RECORD_MGMT_REQUEST)
		restart_test.stage += 1U;
#else
	(void)domain;
#endif
}
#endif
#endif

#if defined(BE_MVP_MGMT_TEST_ORDER_QUEUE)
/*
 * ORDER_QUEUE (test code; mvp-mgmt-test.h): whether hart 0 holds
 * @domain's ring, whose visits then take nothing, while it keeps the
 * request that it took from that ring. Under APART, VS domain 1's ring is
 * held while hart 0 keeps VS domain 1's request (stage 3): in a test,
 * until VS domain 1's inbound tail has passed the order's end, its wait
 * having taken the order in a pass without the answer; in a control
 * (NOHOLD), until VS domain 1 has published a FAIL record since the
 * order, which a copy of hart 0's view reads without taking it, and no
 * other record ends the hold. Then hart 0 steps that request, its answer
 * published, and holds the ring no more.
 */
MGMT_CONTROL(mgmt_test_held)
static int mgmt_test_held(be_u32 domain)
{
#if defined(BE_MVP_MGMT_TEST_APART)
	if (mgmt_test.stage == 3U && domain == 1U) {
#if defined(BE_MVP_MGMT_TEST_NOHOLD)
		int failed = 0;

		mgmt_test.look = be_mvp_outbound[1];
		mgmt_test.look.cursor += mgmt_test.seen;
		if (be_mvp_ring_acquire(&mgmt_test.look) != 0U) {
			/* Reader: the head, then the records it admits. */
			be_mvp_exec_fence_r_r();
			while (failed == 0 &&
			       be_mvp_ring_take(&mgmt_test.look,
						&mgmt_test.looked) ==
				       BE_MVP_RING_RECORD)
				failed = mgmt_test.looked.type ==
					 (be_u32)BE_MVP_RECORD_FAIL;
		}
		if (failed == 0)
			return 1;
#else
		if (be_mvp_ring_taken(&be_mvp_inbound[1]) < mgmt_test.end)
			return 1;
#endif
		mgmt_test.stage = 2U;
		step(1U, &mgmt_test.record);
	}
#endif
	return mgmt_test.stage == 1U && domain == mgmt_test.domain;
}

/*
 * ORDER_QUEUE: whether hart 0 keeps, or steps itself, the record that it
 * has just taken from @domain's ring. The first management request of
 * either VS domain is kept, and its ring held, until the other's is
 * taken; then VS domain 1's request is stepped (its answer posted to its
 * inbound ring), then VS domain 0's (its order to VS domain 1 posted to
 * the same ring), and what the two posted there is published once, after
 * both: VS domain 1's hart, which waits for its answer, takes the answer
 * and the order in one pass. Under ORDER_FIRST, VS domain 0's request is
 * stepped first, so that VS domain 1 takes the order before its answer;
 * under APART, VS domain 1's request is kept (mgmt_test_held()), and the
 * order is published alone. Once in a boot.
 */
MGMT_CONTROL(mgmt_test_keep)
static int mgmt_test_keep(be_u32 domain)
{
	if (mgmt_test.stage > 1U ||
	    be_mvp_record.type != (be_u32)BE_MVP_RECORD_MGMT_REQUEST)
		return 0;
	if (mgmt_test.stage == 0U) {
		mgmt_test.record = be_mvp_record;
		mgmt_test.domain = domain;
		mgmt_test.stage = 1U;
		return 1;
	}
	mgmt_test.stage = 2U;
	mgmt_test.batch = 1U;
#if defined(BE_MVP_MGMT_TEST_ORDER_FIRST)
	step(0U, domain == 0U ? &be_mvp_record : &mgmt_test.record);
#if defined(BE_MVP_MGMT_TEST_APART)
	if (domain == 1U)
		mgmt_test.record = be_mvp_record;
	mgmt_test.stage = 3U;
#else
	step(1U, domain == 1U ? &be_mvp_record : &mgmt_test.record);
#endif
#else
	step(1U, domain == 1U ? &be_mvp_record : &mgmt_test.record);
	step(0U, domain == 0U ? &be_mvp_record : &mgmt_test.record);
#endif
	mgmt_test.batch = 0U;
#if defined(BE_MVP_MGMT_TEST_APART) && defined(BE_MVP_MGMT_TEST_NOHOLD)
	/* A control's mark: VS domain 1's outbound head, read before the head
	 * that publishes the order. */
	mgmt_test.seen = be_mvp_ring_acquire(&be_mvp_outbound[1]);
	be_mvp_exec_fence_r_w();
#endif
	be_mvp_exec_fence_w_w();
	if (!be_mvp_ring_publish(&be_mvp_inbound[1]))
		fail_domain(BE_MVP_CLASS_RING, 1U, BE_MVP_RECORD_MGMT_RESULT);
#if defined(BE_MVP_MGMT_TEST_APART)
	mgmt_test.end = be_mvp_ring_published(&be_mvp_inbound[1]);
#endif
	return 1;
}
#endif

/*
 * One visit to a domain's outbound ring (Plan revision M0-C.1): acquire
 * its head, take at most one record, release the tail, then step the
 * record, whose copy is hart 0's, so the ring's bytes are free before the
 * console prints it. Hart 0's only post-barrier writes into the domain's
 * block are this tail and, in ping() and domain_failed(), the inbound
 * ring's bytes and head.
 *
 * Return: 1 when the visit took a record; 0 for an empty ring, or a held
 *         one (the ring-full variant's, or a test switch's).
 */
static int visit(be_u32 domain)
{
	struct be_mvp_ring *ring = &be_mvp_outbound[domain];
	enum be_mvp_ring_status status;

#if defined(BE_MVP_VARIANT_RING_FULL)
	if (drain_held(domain))
		return 0;
#endif
#if defined(BE_MVP_RESTART)
	/* restart's (4.8): a RESTART due, once each other VS domain's ring is
	 * taken to its mark, posted first. */
	restart_due();
#if defined(RESTART_ORDER)
	{
		/* Test code (5.3): a ring that an order switch holds. */
		int held = restart_held(domain);

		if (held != 0)
			return held - 1;
	}
#endif
#endif
#if defined(BE_MVP_MGMT_TEST_ORDER_QUEUE)
	/* Test code (ORDER_QUEUE): a ring that hart 0 holds. */
	if (mgmt_test_held(domain))
		return 0;
#endif
	if (be_mvp_ring_acquire(ring) == 0U) {
		if (ring->failed != 0U)
			fail_domain(BE_MVP_CLASS_RING, domain, 0U);
		return 0;
	}
	/* Reader: the head, then the record it admits. */
	be_mvp_exec_fence_r_r();
#if defined(BE_MVP_REMAP)
	/* remap (4.5, 4.7): the awaited record, any VS domain's, then a due
	 * change of this VS domain's rights, before its ring's record. */
	remap_look();
	remap_rights(domain);
#endif
#if defined(BE_MVP_RESTART)
	/* The record's place, as its request's staleness reads it (4.8). */
	be_mvp_ctl.place = ring->cursor;
#endif
	status = be_mvp_ring_take(ring, &be_mvp_record);
	if (status != BE_MVP_RING_RECORD && status != BE_MVP_RING_EMPTY)
		fail_domain(BE_MVP_CLASS_RING, domain, 0U);
	/* Reader: the copy out before the tail that frees its bytes. */
	be_mvp_exec_fence_r_w();
	if (!be_mvp_ring_release(ring))
		fail_domain(BE_MVP_CLASS_RING, domain, 0U);
	if (status != BE_MVP_RING_RECORD)
		return 0;
#if defined(BE_MVP_RESTART)
#if defined(RESTART_ORDER)
	/* Test code (5.3): a request that an order switch keeps or steps. */
	if (restart_keep(domain))
		return 1;
#endif
#endif
#if defined(BE_MVP_MGMT_TEST_ORDER_QUEUE)
	/* Test code (ORDER_QUEUE): a request that hart 0 keeps or steps. */
	if (mgmt_test_keep(domain))
		return 1;
#endif
	step(domain, &be_mvp_record);
#if defined(BE_MVP_RESTART)
#if defined(RESTART_ORDER)
	restart_stepped(domain);
#endif
#endif
	return 1;
}

/*
 * Drain the outbound rings round-robin (Plan revision M0-C.1): one visit
 * to domain 0's ring, then one to domain 1's, and again, until a visit to
 * each ring in turn takes nothing, so the printed order follows the order
 * in which records became visible to hart 0. The order and its bound, each
 * ring's capacity in record headers plus one visit, are those of
 * be_mvp_drain_begin(), be_mvp_drain_next(), and be_mvp_drain_visited()
 * (mvp-hart.h). The probe images visit domain 0's ring alone.
 */
static void drain(void)
{
	struct be_mvp_drain order;
	be_u32 domain;

	be_mvp_drain_begin(&order, BE_MVP_RUN_DOMAINS,
			   BE_MVP_RUN_OUTBOUND_BYTES);
	for (domain = be_mvp_drain_next(&order); domain < BE_MVP_DOMAINS;
	     domain = be_mvp_drain_next(&order))
		be_mvp_drain_visited(&order, visit(domain));
}

/*
 * A failed wake: a domain hart that never posted READY names itself;
 * the run budget names the run's ticks.
 */
static void wake_failed(enum be_mvp_class failure, be_u64 now)
	__attribute__((noreturn));
static void wake_failed(enum be_mvp_class failure, be_u64 now)
{
	be_u64 values[3] = { 0U, 0U, since(now) };
	be_u32 domain = be_mvp_ctl.domain[0].phase == BE_MVP_DOMAIN_STARTED ?
		0U : 1U;

	if (failure != BE_MVP_CLASS_HART_READY)
		fail_detail(failure, marker_detail_ticks, &values[2]);
	values[0] = domain;
	values[1] = be_mvp_bindings[domain].hart;
	fail_detail(failure, marker_detail_waited, values);
}

/*
 * The READY wait: scenario rings are read on hart 0's timer tick. Out of
 * line, so that the image checker finds it by name (M11-8: in step 2 only
 * the confined entry's path reaches it).
 */
static void wait_ready(void) __attribute__((noinline));
static void wait_ready(void)
{
	for (;;) {
		be_u64 now;
		be_u64 elapsed;

#if defined(BE_MVP_PROBE_IMAGE)
		drain();
		if (be_mvp_ctl.domain[0].phase >= BE_MVP_DOMAIN_READY)
			return;
		now = be_mvp_exec_read_time();
#else
		now = wait_control_tick();
		drain();
		{
			enum be_mvp_class failure =
				be_mvp_control_wake(&be_mvp_ctl, now);

			if (failure != BE_MVP_CLASS_NONE)
				wake_failed(failure, now);
		}
		arm_control_tick(now);
		if (be_mvp_ctl.domain[0].phase >= BE_MVP_DOMAIN_READY &&
		    be_mvp_ctl.domain[1].phase >= BE_MVP_DOMAIN_READY)
			return;
#endif
		elapsed = since(now);
		if (now < be_mvp_ctl.start ||
		    elapsed >= be_mvp_ctl.ready_ticks ||
		    elapsed >= be_mvp_ctl.budget)
#if defined(BE_MVP_PROBE_IMAGE)
			wake_failed(BE_MVP_CLASS_HART_READY, now);
#else
			wake_failed(BE_MVP_CLASS_HART_READY, now);
#endif
	}
}

#if !defined(BE_MVP_PROBE_IMAGE)
/*
 * The control loop: each own-timer tick checks the budget, re-arms the one
 * comparator, drains both rings round-robin, and polls console input when
 * armed. An unexpected IPI fails closed.
 */
static void control_loop(void) __attribute__((noreturn, noinline));
static void control_loop(void)
{
	for (;;) {
		be_u64 now = wait_control_tick();
		enum be_mvp_class failure;

		failure = be_mvp_control_wake(&be_mvp_ctl, now);
		if (failure != BE_MVP_CLASS_NONE)
			wake_failed(failure, now);
		arm_control_tick(now);
#if defined(BE_MVP_REMAP)
#if defined(BE_MVP_REMAP_TEST_GIVE_FIRST)
		/* remap (4.5): each pass a tick. An awaited record not taken
		 * by the end of the bound's pass after its request's fails the
		 * run; else a held step is asked in its pass, and not before
		 * (5.3, the order's control); else a change is asked in its
		 * tick's pass, or in the first pass after it with no step
		 * awaited or held. */
#else
		/* remap (4.5): each pass a tick. An awaited record not taken
		 * by the end of the bound's pass after its request's fails the
		 * run; else a change is asked in its tick's pass, or in the
		 * first pass after it with no step awaited. */
#endif
		++remap_run.tick;
		if (remap_run.awaited != 0U) {
#if !defined(BE_MVP_REMAP_TEST_NO_BOUND)
			if (remap_run.tick - remap_run.asked >
			    BE_MVP_REMAP_BOUND)
				remap_bound();
#else
			/* A control's seeded defect (5.3): no bound. */
			(void)remap_bound;
#endif
			remap_look();
#if defined(BE_MVP_REMAP_TEST_GIVE_FIRST)
		} else if (remap_run.held != 0U) {
			if (remap_run.tick >= remap_run.held) {
				remap_run.held = 0U;
				remap_ask();
			}
#endif
		} else if (remap_run.change < BE_MVP_SCENARIO_CHANGES &&
			   remap_run.tick >=
			   remap_sealed.change[remap_run.change].tick) {
			remap_ask();
		}
#endif
		drain();
		if (be_mvp_console_in.armed != 0U)
			poll_input();
	}
}

#if defined(BE_MVP_BOUNDARY)
/*
 * mvp-hartentry.S's be_mvp_control_entry passes this class, 11, to the
 * terminal if be_mvp_control_confined() returns, which it does not.
 */
_Static_assert(BE_MVP_CLASS_EXCEPTION == 11,
	       "mvp-hartentry.S's control entry names class 11, exception");

void be_mvp_control_confined(void) __attribute__((noreturn));

/*
 * Hart 0 confined (M11-8; planning/mvp-m11-plan.md, D-6 step 6): entered
 * from be_mvp_control_entry, in be_control, on hart 0's own stack. Its
 * registers across the move, from its boot reset to here (DESIGN 16.2):
 *
 *   stvec     the vector at confine; the entry after the move; the vector
 *             again after this reset. Until then an HS exception would
 *             enter the entry again.
 *   sscratch  the control stack's top at confine (start_run's arm); 0
 *             after the move and the reset; the top again after the arm.
 *             From the reset to the arm an exception halts in the vector.
 *   sie       SSIE and STIE at confine; 0 after the move and the reset;
 *             set again by the arm, which checks its readback.
 *   stimecmp  carried over by the move; rewritten by the arm from the
 *             budget kept in be_mvp_ctl, so the run's deadline holds.
 *   henvcfg   STCE from probe_sstc() at confine, kept by the move, 0 after
 *             the reset and not set again: every field acts at V=1 only,
 *             and hart 0 never runs at V=1 (its HS stimecmp needs
 *             menvcfg.STCE, which the firmware keeps).
 *   sip       SSIP 0 throughout: the move would erase one, and none can be
 *             raised (no IPI send is linked; VS-domain harts reach the
 *             firmware only through their stubs' confine).
 *   sstatus, satp, scounteren, senvcfg, sepc, scause, stval, the H and VS
 *             CSRs: the boot reset's values at confine, the move's zero
 *             context or untouched, the same values again after this
 *             reset.
 *
 * Then BE_MVP:08 for both starts, the READY wait, and the control loop.
 */
void be_mvp_control_confined(void)
{
	struct be_r3_hs_state hs;

	be_mvp_exec_reset_hs_state(symbol_address(be_mvp_trap_vector), &hs);
	arm_control_tick(be_mvp_exec_read_time());
	emit_started(BE_MVP_RUN_DOMAINS);
#if defined(BE_MVP_BREACH_CONTROL) && !defined(BE_MVP_IO_TEST_HOOK_LATE)
	/* M11-8's hostile-monitor hook, the control breach image alone: once,
	 * after hart 0's activation and before it reads any ring. */
	be_mvp_breach_hook_control();
#endif
	wait_ready();
	control_loop();
}
#endif
#else
/* The probe module's view of hart 0's runtime (mvp-probe.h). */
void be_mvp_probe_emit(const char *format, const be_u64 *values)
{
	emit(format, values);
}

void be_mvp_probe_poll(void)
{
	drain();
}

void be_mvp_probe_fail(enum be_mvp_class failure, const char *format,
		       const be_u64 *values)
{
	fail_detail(failure, format, values);
}

void be_mvp_probe_shutdown(void)
{
	log_terminal();
	emit_text(marker_shutdown);
	(void)be_mvp_exec_system_reset();
	/* A conforming shutdown does not return. */
	terminal(BE_MVP_CLASS_SHUTDOWN_RETURNED, 0);
}
#endif

/*
 * After the barrier: hart 0's budget (stimecmp, SSIE and STIE; with
 * console input armed, the first poll's deadline, before the budget's
 * end), the control loop's clocks, both hart starts, the READY wait, and
 * the loop. In a boundary-on image (M11-8) the starts end in hart 0's own
 * confine, and the READY wait and the loop run from its confined entry.
 */
static void start_run(void) __attribute__((noreturn));
static void start_run(void)
{
	be_u64 now = be_mvp_exec_read_time();

	be_mvp_control_init(&be_mvp_ctl, now, BE_MVP_RUN_TIME_BUDGET,
			    BE_MVP_READY_TICKS);
#if defined(BE_MVP_PROBE_IMAGE)
	be_u64 deadline = now + BE_MVP_RUN_TIME_BUDGET;

	if (be_mvp_exec_arm_budget(deadline,
				   symbol_address(__be_control_stack_end)) !=
	    BE_MVP_SIE_CONTROL)
		be_mvp_runtime_terminal(BE_MVP_CLASS_CONTROLS);
#else
	arm_control_tick(now);
#endif
#if BE_MVP_RUN_ACCEPT_DENIAL
	/* What a DENIAL is checked against, the sealed pages or channel; an
	 * image that accepts no denial never gives it, so its loop refuses
	 * every DENIAL as ring. */
#if BE_MVP_RUN_PAGES
#if defined(BE_MVP_REMAP)
	/* remap (4.7): hart 0 judges by the state at boot's rights, until a
	 * record's change of them. */
	if (!be_mvp_control_pages(&be_mvp_ctl, be_mvp_maps,
				  remap_sealed.pages[0], BE_MVP_SCENARIO_PAGES))
		be_mvp_runtime_terminal(BE_MVP_CLASS_EXCEPTION);
#else
	if (!be_mvp_control_pages(&be_mvp_ctl, be_mvp_maps,
				  be_mvp_sealed_pages, BE_MVP_SCENARIO_PAGES))
		be_mvp_runtime_terminal(BE_MVP_CLASS_EXCEPTION);
#endif
#else
	if (!be_mvp_control_channel(&be_mvp_ctl, be_mvp_maps,
				    &be_mvp_sealed_channel))
		be_mvp_runtime_terminal(BE_MVP_CLASS_EXCEPTION);
#endif
#endif
#if BE_MVP_RUN_ACCEPT_MGMT
	/* The sealed grants and hart 0's management state; an image without
	 * the extension never gives them, so its loop refuses every
	 * management record as ring. */
	if (!be_mvp_control_mgmt(&be_mvp_ctl, &be_mvp_mgmt_state, be_mvp_grants,
				 BE_MVP_SCENARIO_GRANTS,
				 BE_MVP_RUN_GRANT_CHECK))
		be_mvp_runtime_terminal(BE_MVP_CLASS_EXCEPTION);
#endif
#if defined(BE_MVP_RESTART)
	/* The restartable VS domains (planning/mvp-m18-design.md, 4.8), and
	 * the notification bindings (4.7). */
	if (!be_mvp_control_restart(&be_mvp_ctl,
				    BE_MVP_SCENARIO_RESTARTABLE) ||
	    !be_mvp_control_notify(&be_mvp_ctl, be_mvp_notify_bindings,
				   BE_MVP_SCENARIO_NOTIFY_BINDINGS))
		be_mvp_runtime_terminal(BE_MVP_CLASS_EXCEPTION);
#endif
	start_harts();
#if !defined(BE_MVP_BOUNDARY)
#if defined(BE_MVP_BREACH_CONTROL)
	/* The control breach image's -off copy: its hook after the starts. */
	be_mvp_breach_hook_control();
#endif
	wait_ready();
#if defined(BE_MVP_PROBE_IMAGE)
	be_mvp_probe_run();
#else
	control_loop();
#endif
#endif
}

void be_mvp_runtime_main(be_u64 hart_id, be_u64 firmware_pointer)
{
	struct be_r3_boot_contract boot = { 0 };
	be_u32 domain;
#if defined(BE_MVP_IO_SERVICE)
	struct be_mvp_unit_failure unit_failure = { 0U, 0U, 0U };
#endif

	clear_mvp_bss();
	build_image_layout(&be_mvp_layout);
	boot.entry = symbol_address(be_reset);
	boot.hart_id = hart_id;
	boot.firmware_pointer = firmware_pointer;
	boot.layout = be_mvp_layout;
	if (be_mvp_exec_sbi_version(&boot.sbi_spec_version) !=
		    BE_R0_SBI_SUCCESS ||
	    be_mvp_exec_sbi_probe(BE_R0_SBI_EID_DBCN,
				  &boot.dbcn_probe) != BE_R0_SBI_SUCCESS ||
	    be_mvp_exec_sbi_probe(BE_R0_SBI_EID_SRST,
				  &boot.srst_probe) != BE_R0_SBI_SUCCESS ||
	    be_r3_validate_boot(&be_mvp_r3_control, &boot) != BE_R3_ERROR_NONE)
		boot_fail();
	emit_text(marker_boot);
	seal_config();
	/*
	 * Hart 0's HS and VS state, reset through the accepted function as each
	 * domain hart's is, with its stvec the vector, which sends its HS
	 * exceptions to its terminal, and hgatp Bare: hart 0 runs no guest, so
	 * no binding is prepared or published (D-3).
	 */
	be_mvp_exec_reset_hs_state(be_mvp_layout.trap_vector, &be_mvp_hs);

	scenario_line();
	probe_firmware();
	probe_sstc();
#if defined(BE_MVP_IO_SERVICE)
	/* The model's ddtp read Off, before the roots and the measurement. */
	if (be_mvp_unit_quiesced(&be_mvp_unit, &unit_failure))
		unit_failed(&unit_failure);
#endif
	build_gstage();
#if defined(BE_MVP_PROBE_IMAGE)
	/*
	 * The probe module replaces the payload checks and placement: the
	 * stub, entered at the kernel's GPA with a1 = 0, and X in each window.
	 */
#if defined(BE_MVP_RUN_PROBE_PLATFORM)
	be_mvp_probe_hgatp();
#endif
	for (domain = 0U; domain < BE_MVP_DOMAINS; ++domain)
		clear_guest_ram(domain);
	be_mvp_probe_place(be_mvp_maps);
	for (domain = 0U; domain < BE_MVP_DOMAINS; ++domain)
		be_mvp_plans[domain].kernel_gpa = BE_MVP_PROBE_STUB_GPA;
#else
	check_payload();
	for (domain = 0U; domain < BE_MVP_DOMAINS; ++domain)
		clear_guest_ram(domain);
#if BE_MVP_RUN_CHANNELS
	clear_channel();
#elif BE_MVP_RUN_PAGES
	place_pages();
#endif
	for (domain = 0U; domain < BE_MVP_DOMAINS; ++domain)
		place_payload(domain);
#endif
#if defined(BE_MVP_RESTART)
	fill_copies();
#endif
	measure_log();
	be_mvp_exec_fence_rw_rw();
#if defined(BE_MVP_IO_SERVICE)
	/* Hart 0's part of the handoff, after the measurement (mvp-unit.c). */
	if (be_mvp_unit_install(&be_mvp_unit, &unit_failure))
		unit_failed(&unit_failure);
#endif
#if defined(BE_MVP_IO_TEST)
	be_mvp_io_test_boot();
#endif
#if defined(BE_MVP_IO_TEST_SEED_EDU)
	/* SEED_EDU (M15-3f): edu's transfer, then the run ends in boot code,
	 * before any VS-domain hart starts. */
	if (be_mvp_io_test_edu(&unit_failure))
		unit_failed(&unit_failure);
#endif
	publish_blocks();
#if !defined(BE_MVP_PROBE_IMAGE)
	arm_input();
#endif
	start_run();
}
