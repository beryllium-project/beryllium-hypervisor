# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
#
# The MVP line (planning/mvp-m0-plan.md): the maintained MVP source tree,
# seeded once from B7 by B7's counted port method and changed in place from
# here on. M0 runs two Linux domains, each on its own hart under static
# ownership, with hart 0 as the control hart. The port is B2's checked port
# with B7's five counted rules, MVP names, and seven more rules, the hart
# region and Plan revision M0-A's six for the MVP region, which holds the
# MVP layer's C (tools/port.py). Work package M0-1 adds the guest inputs
# (guest.mk), the tool lock (tools/lock/), the evaluator
# (tools/evaluator/), the Make controls, and the wrapper (./mvp); M0-2 adds
# the pure-C ring, hart, and SBI core with their host tests. M0-3 adds the
# monitor and boot images (image, image-check, variants) and M0-4 the QEMU,
# kexec, capture, and board tools and the evidence bundle (tools.mk).
#
#   make -C mvp check   every off-board check, then the evidence bundle and
#                       the claim ledger's check (tools/claim-ledger.py)
#
# Make controls are validated while this file is parsed (S1 H33;
# tools/make-control.py), and every tool is the tool lock's
# (tools/lock/tool-lock.conf), run with PATH=/usr/bin. guest.mk builds the
# guest inputs (Linux, the init, the DTBs); tools.mk, when present, adds the
# capture, QEMU, and board tools. Caller variables: TOOLCHAIN,
# LINUX_GIT and FIRMWARE_GIT (local mirrors), MVP_RPM_CACHE,
# MVP_SCENARIO_NAME (the scenario target's scenario, default two-guests),
# and, for later targets,
# K3_SERIAL_LOG, K3_RUN_ROOT, K3_PREFLIGHT, K3_ENV_CONFIRM, K3_ENV_ACCEPT_V,
# K3_RECORD_TITLE, and JOBS.
#
# beryllium-cheri: on the CHERI platform branch (planning/cheri-platform.md)
# two more caller variables select what is built. MVP_MONITOR is the
# monitor variant: riscv, the default, the RISC-V monitor, whose images are
# the development line's byte for byte; or cheri, the CHERI-aware monitor
# for CHERI v0.9.3 (BE_MVP_CHERI in the sources and host tests,
# tools/port.py --cheri, and the checkers' --monitor cheri), which needs
# CHERI firmware (SBI 3.0) and a CHERI emulator. MVP_GUEST_FLAVOUR is the
# guest flavour (guest.mk): linux, the default, the development line's
# guests; or cheri-linux, the CHERI Linux guests (tools/build-guest-cheri.sh,
# from the CHERI_* inputs), which need the CHERI-aware monitor. Each pair
# builds in its own tree, build/mvp for the defaults and
# build/mvp.MONITOR.FLAVOUR for any other. tools/cheri-check.sh selects
# MVP_MONITOR=cheri MVP_GUEST_FLAVOUR=cheri-linux; `make -C mvp check`, with
# neither, is the development line's check.

MVP_DIR := $(abspath $(dir $(lastword $(MAKEFILE_LIST))))
SHELL := /usr/bin/bash
# The Make controls, before anything else is read (S1 H33).
MVP_MAKE_CONTROL := $(shell /usr/bin/env -i PATH=/usr/bin LC_ALL=C LANG=C \
	/usr/bin/python3 -B $(MVP_DIR)/tools/make-control.py 2>&1)
ifneq ($(MVP_MAKE_CONTROL),BE_MVP_MAKE_CONTROL: PASS)
$(error $(MVP_MAKE_CONTROL))
endif
# The tool lock: the roles every recipe runs, and the source pins.
include $(MVP_DIR)/tools/lock/tool-lock.conf
# M11's unmodified upstream OpenSBI base, whose binary pin is in the lock.
include $(MVP_DIR)/firmware/pins.mk
PATH := $(MVP_EXECUTION_PATH)
LC_ALL := C
LANG := C
export PATH LC_ALL LANG

REPO_ROOT := $(abspath $(MVP_DIR)/..)
B1_DIR := $(REPO_ROOT)/bringup/k3-b1
B2_DIR := $(REPO_ROOT)/bringup/k3-b2
B6_DIR := $(REPO_ROOT)/bringup/k3-b6
B2_BUILD := $(REPO_ROOT)/build/k3-b2
# beryllium-cheri: the build switches, as above, and their tree.
MVP_MONITORS := riscv cheri
MVP_GUEST_FLAVOURS := linux cheri-linux
MVP_MONITOR ?= riscv
MVP_GUEST_FLAVOUR ?= linux
ifneq ($(words $(MVP_MONITOR)) $(words $(MVP_GUEST_FLAVOUR)),1 1)
$(error MVP_MONITOR must be one of: $(MVP_MONITORS); MVP_GUEST_FLAVOUR one of: $(MVP_GUEST_FLAVOURS))
endif
ifeq ($(filter $(MVP_MONITOR),$(MVP_MONITORS)),)
$(error MVP_MONITOR must be one of: $(MVP_MONITORS))
endif
ifeq ($(filter $(MVP_GUEST_FLAVOUR),$(MVP_GUEST_FLAVOURS)),)
$(error MVP_GUEST_FLAVOUR must be one of: $(MVP_GUEST_FLAVOURS))
endif
ifeq ($(MVP_MONITOR):$(MVP_GUEST_FLAVOUR),riscv:cheri-linux)
$(error MVP_GUEST_FLAVOUR=cheri-linux needs MVP_MONITOR=cheri: a CHERI guest runs only under the CHERI-aware monitor)
endif
MVP_BUILD_NAME := $(if $(filter riscv:linux,$(MVP_MONITOR):$(MVP_GUEST_FLAVOUR)),mvp,mvp.$(MVP_MONITOR).$(MVP_GUEST_FLAVOUR))
BUILD := $(REPO_ROOT)/build/$(MVP_BUILD_NAME)
# Compiler and tool scratch stays in the build tree, never the host's /tmp.
TMPDIR := $(BUILD)/tmp
export TMPDIR
$(shell /usr/bin/mkdir -p $(TMPDIR))
PORT := $(BUILD)/port
B2_PORT := $(B2_BUILD)/port
GEN := $(BUILD)/gen
# The checks' outputs, kept for the evidence bundle (tools/evidence.py).
RECORDS := $(BUILD)/records
PYTHON := $(MVP_TOOL_python3_command)
QEMU := $(MVP_TOOL_qemu_command)
CROSS_COMPILE := riscv64-linux-gnu-
TOOLCHAINS := gcc clang
TOOLCHAIN ?= gcc
ifneq ($(words $(TOOLCHAIN)),1)
$(error TOOLCHAIN must be one of: $(TOOLCHAINS))
endif
ifeq ($(filter $(TOOLCHAIN),$(TOOLCHAINS)),)
$(error TOOLCHAIN must be one of: $(TOOLCHAINS))
endif

# The earlier firmware, OpenSBI v1.6 (SBI 2.0), as B2 builds it: B1's build
# when present, otherwise B2's target builds it. Both pin the lock's commit.
# It is retained for the firmware-version negative alone; these accepted
# identifiers keep their names.
B1_OPENSBI_FW := $(REPO_ROOT)/build/k3-b1/opensbi-build/platform/generic/firmware/fw_dynamic.bin
B2_OPENSBI_FW := $(B2_BUILD)/opensbi-build/platform/generic/firmware/fw_dynamic.bin
OPENSBI_FW := $(if $(wildcard $(B1_OPENSBI_FW)),$(B1_OPENSBI_FW),$(B2_OPENSBI_FW))

# M11's firmware base. Every plain run boots this binary except the
# firmware-version negative, which boots OPENSBI_FW above.
FIRMWARE_GIT ?= $(MVP_FIRMWARE_URL)
FIRMWARE_SRC := $(BUILD)/firmware-src
FIRMWARE_BUILD := $(BUILD)/firmware
FIRMWARE_SOURCE_STAMP := $(BUILD)/firmware-source.txt
FIRMWARE_BIN := $(FIRMWARE_BUILD)/platform/generic/firmware/fw_dynamic.bin
FIRMWARE_ELF := $(FIRMWARE_BUILD)/platform/generic/firmware/fw_dynamic.elf
FIRMWARE_SERIES := $(MVP_DIR)/firmware/patches/series
FIRMWARE_CONFIG := $(MVP_DIR)/firmware/config
FIRMWARE_PATCHES := $(sort $(wildcard $(MVP_DIR)/firmware/patches/*.patch))
# M11-7 (D-10's negative 1): the M11 firmware without the boundary
# extension, from the same source and series, its configuration derived
# from FIRMWARE_CONFIG with CONFIG_SBI_ECALL_DCOMMIT off (firmware/build.sh,
# FIRMWARE_WITHOUT) and pinned by the lock's
# MVP_PIN_FIRMWARE_NO_BOUNDARY_BIN_SHA256; negative 1's rows boot it alone.
FIRMWARE_NB_BUILD := $(BUILD)/firmware-no-boundary
FIRMWARE_NB_BIN := $(FIRMWARE_NB_BUILD)/platform/generic/firmware/fw_dynamic.bin
FIRMWARE_NB_ELF := $(FIRMWARE_NB_BUILD)/platform/generic/firmware/fw_dynamic.elf

.DEFAULT_GOAL := all
-include $(MVP_DIR)/guest.mk
-include $(MVP_DIR)/tools.mk

# K3 load address of the monitor flat image, as B2's, and its exact size:
# the core's 0x20000 bytes (M11-3), the NOLOAD pool and hart region as
# zeros, and the MVP region, which ends it (Plan revision M0-A.1).
MVP_BASE := 0x102000000
MVP_IMAGE_BYTES := 0xa4000

# Accepted R5 flags (tests/r5/Makefile, as B2 and B5-B7 use them), pointed
# at the MVP port, the MVP sources, and the generated payload layout. The
# MVP's own C compiles at -Os, as B7's did, placed after the accepted -O2;
# the port's files and B1's quiesce keep their flags.
WARNINGS := -Wall -Wextra -Werror -Wconversion -Wformat=2 \
	-Wmissing-prototypes -Wshadow -Wstrict-prototypes -Wundef
MARCH := rv64imac_zicsr_zifencei
TARGET_FLAGS := -std=gnu11 -march=$(MARCH) -mabi=lp64 \
	-mcmodel=medany -mno-relax -msmall-data-limit=0 -ffreestanding \
	-fno-builtin -fno-common -fno-pic -fno-pie -fno-stack-protector \
	-fno-asynchronous-unwind-tables -fno-unwind-tables -ffunction-sections \
	-fdata-sections -g3 -gdwarf-4 -O2 $(WARNINGS) -I$(PORT)/include \
	-I$(PORT)/arch/riscv/be -I$(MVP_DIR)/src -I$(GEN)
MVP_OPT := -Os
# The MVP's own linker script since M6 (planning/mvp-m6-plan.md, D-4), a
# counted copy of the port's r5-beryllium.lds without the fixture sections.
MVP_LDS := $(MVP_DIR)/src/mvp-monitor.lds
LINK_FLAGS := -nostdlib -nostartfiles -static -Wl,--build-id=none \
	-Wl,--gc-sections -Wl,--no-relax -Wl,--fatal-warnings \
	-Wl,-z,max-page-size=4096 -Wl,-T,$(MVP_LDS)
HOST_FLAGS := -std=gnu11 -O2 -g3 $(WARNINGS) -I$(PORT)/include \
	-I$(PORT)/arch/riscv/be -I$(MVP_DIR)/src -I$(GEN)
# beryllium-cheri: the CHERI-aware monitor's objects and host tests, and
# only they, are compiled with BE_MVP_CHERI, by a pattern-specific value on
# its build tree, so that the global TARGET_FLAGS and HOST_FLAGS stay the
# development line's, as verify/tools/digests.py reads them for build/mvp;
# and its port, expectations, and checks take its arguments.
ifeq ($(MVP_MONITOR),cheri)
$(BUILD)/%.o: TARGET_FLAGS += -DBE_MVP_CHERI
$(BUILD)/host/%: HOST_FLAGS += -DBE_MVP_CHERI
endif
MVP_PORT_ARGS := $(if $(filter cheri,$(MVP_MONITOR)),--cheri)
MVP_VARIANT_ARGS := $(if $(filter cheri,$(MVP_MONITOR)),--monitor cheri) \
	$(if $(filter cheri-linux,$(MVP_GUEST_FLAVOUR)),--guest-flavour cheri-linux)

# The MVP's pure-C mechanism (M0-2): the SBI core, the rings, the hart
# blocks and control loop, the G-stage builder and walker, and the payload
# checks; and M2-2's SHA-256 and HMAC-SHA-256, which only an image with
# pages links (planning/mvp-m2-plan.md, "The measurement"). M0-3 adds the
# runtime (hart 0's and the domain harts'), the trap and hart-entry
# assembly, and, in the probe images only, the probe module.
# M6 adds the MVP core profile's identity and the G-stage inputs from the
# derived roots (mvp-core.c; planning/mvp-m6-plan.md, D-1 and D-2), and
# every image now computes a SHA-256, the configuration's identity; and,
# beside the runtimes, the executor (mvp-executor.c, D-5). M7 adds console
# input: the focus parser, hart 0's routing, and a domain hart's served
# read (mvp-input.c; planning/mvp-m7-plan.md, D-1, D-3, and D-4). M9 adds
# the measurement log (mvp-log.c; mvp/docs/log-profile.md), every image's.
MVP_C := mvp-sbi.c mvp-ring.c mvp-hart.c mvp-gstage.c mvp-payload.c \
	mvp-sha256.c mvp-core.c mvp-input.c mvp-log.c
MVP_HEADERS := $(addprefix $(MVP_DIR)/src/,mvp.h mvp-sbi.h mvp-ring.h \
	mvp-hart.h mvp-gstage.h mvp-payload.h mvp-layout.h mvp-sha256.h \
	mvp-core.h mvp-input.h mvp-log.h mvp-boundary.h)
MVP_PAYLOAD_LAYOUT := $(GEN)/mvp-payload-layout.h
# The scenarios (Q9): each one's build header and expectation files. M0's
# two-guests (v1), generated in $(GEN), is the scenario of M0's images, its
# variants, and the probe images; M1's te-poc (v2; planning/mvp-m1-plan.md,
# M1-1 and M1-3), generated in $(GEN)/te-poc after its policy check and
# with its authority report, is the scenario of the te-poc images and their
# variants reader-write and no-inject. MVP_SCENARIO_NAME names the scenario
# the scenario target generates (default two-guests). M2's anchor (v3;
# planning/mvp-m2-plan.md, M2-1), generated in $(GEN)/anchor after its
# policy check, with its authority report and the expected measurement,
# is the scenario of the anchor images and their four runtime negatives,
# which M2-2 and M2-3 build. M15's io-service (v4; planning/mvp-m15-design.md,
# 4.3 to 4.13), the scenario of the first device path, joins for the plain
# monitor alone (4.19), once the guest build lists its DTBs (guest.mk); its
# generation takes its platform description (--platform, MVP_SCENARIO_PLATFORM)
# and src/mvp-unit-layout.h, and writes the derived state of I32 beside its
# header (mvp-unit-state.h, unit-state.json). M16's remap (v5;
# planning/mvp-m16-design.md, 4.10), the scenario of the mapping and
# invalidation protocol, joins the same way once the guest build lists its
# DTBs; its generation, and the check of its partition descriptor, read
# src/mvp-remap.h beside the layout (MVP_SCENARIO_LAYOUT). M18's restart
# (v6; planning/mvp-m18-design.md, 4.13), the scenario of a VS domain's
# restart, its notifications, and the management vocabulary, joins the
# same way; its generator's self-test reads its negatives and its test
# scenarios, and makes one of them in a scratch directory
# (MVP_SCENARIO_SCRATCH).
MVP_SCENARIOS := two-guests te-poc anchor $(if $(filter cheri,$(MVP_MONITOR)),,\
	$(if $(filter %/mvp-guest-g1-io-service.dtb,$(MVP_GUEST_DTBS)),io-service) \
	$(if $(filter %/mvp-guest-g1-remap.dtb,$(MVP_GUEST_DTBS)),remap) \
	$(if $(filter %/mvp-guest-g1-restart.dtb,$(MVP_GUEST_DTBS)),restart))
MVP_SCENARIO_PLATFORM_io-service := $(MVP_DIR)/platform/io-service.description.json
MVP_SCENARIO_LAYOUT_remap := $(MVP_DIR)/src/mvp-remap.h
MVP_SCENARIO_SCRATCH_restart := $(BUILD)/scenario-self-test-restart
MVP_SCENARIO_NAME ?= two-guests
ifeq ($(wildcard $(MVP_DIR)/scenarios/$(MVP_SCENARIO_NAME)/scenario.json),)
$(error MVP_SCENARIO_NAME=$(MVP_SCENARIO_NAME) names no scenarios/*/scenario.json)
endif
# The offline policy check (tools/policy-check.py), which the generator
# runs first on a v2 scenario, whose policy is its .te file.
MVP_POLICY_CHECK := $(MVP_DIR)/tools/policy-check.py
$(foreach s,$(MVP_SCENARIOS) $(MVP_SCENARIO_NAME),$(eval \
	MVP_SCENARIO_GEN_$(s) := $(if $(filter two-guests,$(s)),$(GEN),$(GEN)/$(s))))
$(foreach s,$(MVP_SCENARIOS) $(MVP_SCENARIO_NAME),$(eval \
	MVP_SCENARIO_POLICY_$(s) := $(wildcard $(MVP_DIR)/scenarios/$(s)/*.te)))
# Every scenario's header carries its images' log constants
# (planning/mvp-m9-plan.md, D-1 to D-3; mvp/docs/log-profile.md): each
# domain's expected launch register, which the generator computes over the
# guest's Image and each image's own device trees as built, so every
# scenario follows them and is given the guest build directory.
MVP_SCENARIO_INPUTS := $(MVP_GUEST_IMAGE) $(MVP_GUEST_DTBS)
# $(1) scenario
gen_scenario = $(PYTHON) -B $(MVP_DIR)/tools/gen-scenario.py \
	--scenario $(MVP_DIR)/scenarios/$(1)/scenario.json \
	--layout $(MVP_DIR)/src/mvp-layout.h \
	--dts-tool $(MVP_DIR)/tools/gen-dts.py --policy-tool $(MVP_POLICY_CHECK) \
	--guest $(GUEST_BUILD) $(MVP_VARIANT_ARGS) $(MVP_BOUNDARY_ARGS) \
	--control-hart $(PARTITION_CONTROL_HART) \
	$(if $(MVP_SCENARIO_PLATFORM_$(1)),--platform $(MVP_SCENARIO_PLATFORM_$(1)))
# Each scenario's header, MVP core profile (mvp-config.c, M6), and
# expectations; the te-poc and anchor reports too.
MVP_SCENARIO_H := $(MVP_SCENARIO_GEN_two-guests)/mvp-scenario.h
MVP_EXPECT := $(MVP_SCENARIO_GEN_two-guests)/expect/SCENARIO.txt
MVP_SCENARIO_EXPECT := $(MVP_SCENARIO_GEN_two-guests)/expect/two-guests.json
TE_POC_GEN := $(MVP_SCENARIO_GEN_te-poc)
TE_POC_SCENARIO_H := $(TE_POC_GEN)/mvp-scenario.h
TE_POC_EXPECT := $(TE_POC_GEN)/expect/SCENARIO.txt
TE_POC_EXPECT_DIR := $(TE_POC_GEN)/expect
TE_POC_REPORT := $(TE_POC_GEN)/authority-report.json
ANCHOR_GEN := $(MVP_SCENARIO_GEN_anchor)
ANCHOR_SCENARIO_H := $(ANCHOR_GEN)/mvp-scenario.h
ANCHOR_EXPECT := $(ANCHOR_GEN)/expect/SCENARIO.txt
ANCHOR_EXPECT_DIR := $(ANCHOR_GEN)/expect
ANCHOR_REPORT := $(ANCHOR_GEN)/authority-report.json
# anchor's four runtime negatives (planning/mvp-m2-plan.md, Scenarios and
# the harness, Q10), whose expectations the generator writes and whose
# images the anchor image rules build, each a monitor variant with the
# shared MVP C sources ANCHOR_VARIANT_OBJECTS_<variant> names, as
# te-poc's: secret-shared and response-writable, whose root builder
# (src/mvp-gstage.c) maps the secret page into the host's root or sets W
# in the host's response leaf; wrong-measurement, whose expected
# measurement differs in one bit; and no-grant-check, whose hart 0
# delivers every well-formed management request.
ANCHOR_VARIANTS := secret-shared response-writable wrong-measurement \
	no-grant-check
ANCHOR_VARIANT_OBJECTS_secret-shared := mvp-gstage.c
ANCHOR_VARIANT_OBJECTS_response-writable := mvp-gstage.c
ANCHOR_VARIANT_OBJECTS_wrong-measurement :=
ANCHOR_VARIANT_OBJECTS_no-grant-check :=
# M11-7 (planning/mvp-m11-plan.md, D-10): anchor's hostile-monitor images,
# the RISC-V monitor's alone. breach-g0 and breach-g1 are anchor's monitor
# with the hook (src/mvp-breach.c, src/mvp-breach-arch.S) on VS domain 0's
# hart or VS domain 1's, boundary-on, each with its own descriptor; their
# -off copies (below) are built without the boundary and with only the
# attempts that have a witness. Each one's table is generated before the
# link from scenarios/anchor/breach.json (tools/gen-breach.py table), and
# its plan after it (breach-plan.json, breach-words.json; plan), which the
# run harness judges a run by (tests/check-boundary.py breach). breach-c
# (M11-8, D-10's control-hart column) is the same with the hook on the
# control hart, its role control, from scenarios/anchor/
# breach-control.json.
MVP_BREACH_VARIANTS := $(if $(filter cheri,$(MVP_MONITOR)),,breach-g0 \
	breach-g1 breach-c)
ANCHOR_VARIANTS += $(MVP_BREACH_VARIANTS)
ANCHOR_VARIANT_OBJECTS_breach-g0 :=
ANCHOR_VARIANT_OBJECTS_breach-g1 :=
ANCHOR_VARIANT_OBJECTS_breach-c :=
MVP_BREACH_OFF := $(addsuffix -off,$(MVP_BREACH_VARIANTS))
BREACH_DECLARATION := $(MVP_DIR)/scenarios/anchor/breach.json
BREACH_CONTROL_DECLARATION := $(MVP_DIR)/scenarios/anchor/breach-control.json
BREACH_GEN := $(MVP_DIR)/tools/gen-breach.py
BREACH_DOMAIN_breach-g0 := 0
BREACH_DOMAIN_breach-g1 := 1
BREACH_DOMAIN_breach-c := control
BREACH_DOMAIN_breach-g0-off := 0
BREACH_DOMAIN_breach-g1-off := 1
BREACH_DOMAIN_breach-c-off := control
# $(1) breach image: its compile-time hook, its declaration, and where its
# table lies.
breach_table_dir = $(GEN)/breach/$(1)
breach_declaration = $(if $(filter control,$(BREACH_DOMAIN_$(1))),$(BREACH_CONTROL_DECLARATION),$(BREACH_DECLARATION))
breach_flags = -DBE_MVP_BREACH $(if $(filter control,$(BREACH_DOMAIN_$(1))),\
	-DBE_MVP_BREACH_CONTROL,-DBE_MVP_BREACH_DOMAIN=$(BREACH_DOMAIN_$(1))) \
	$(if $(filter %-off,$(1)),-DBE_MVP_BREACH_DISCRIMINATE) \
	-iquote $(call breach_table_dir,$(1))
# $(1) toolchain, $(2) image: a breach image's two hook objects, else none.
breach_objects = $(if $(BREACH_DOMAIN_$(2)),\
	$(BUILD)/variants/$(1)/$(2)/obj/mvp/mvp-breach.o \
	$(BUILD)/variants/$(1)/$(2)/obj/mvp/mvp-breach-arch.o)

PORT_STAMP := $(PORT)/PORT-MANIFEST.txt
B2_PORT_STAMP := $(B2_PORT)/PORT-MANIFEST.txt
PORT_INPUTS := $(shell $(PYTHON) -B $(B2_DIR)/scripts/port.py --inputs)
PORT_FILES := $(addprefix $(PORT)/,$(PORT_INPUTS))
HOST_CC_gcc := gcc -B/usr/bin/
HOST_CC_clang := clang --ld-path=/usr/bin/ld

# Host tests: identical GCC and Clang output with these pinned counts.
HOST_TESTS := ring hart sbi gstage payload deny sha256 config input log \
	probe
HOST_PREFIX_ring := BE_MVP_RING_CHECK
HOST_PREFIX_hart := BE_MVP_HART_CHECK
HOST_PREFIX_sbi := BE_MVP_SBI_CHECK
HOST_PREFIX_gstage := BE_MVP_GSTAGE_CHECK
HOST_PREFIX_payload := BE_MVP_PAYLOAD_CHECK
HOST_PREFIX_deny := BE_MVP_DENY_CHECK
HOST_PREFIX_sha256 := BE_MVP_SHA256_CHECK
HOST_PREFIX_config := BE_MVP_CONFIG_CHECK
HOST_PREFIX_input := BE_MVP_INPUT_CHECK
HOST_PREFIX_log := BE_MVP_LOG_CHECK
HOST_PREFIX_probe := BE_MVP_PROBE_CHECK
HOST_SCENARIOS_ring := 160
HOST_ASSERTIONS_ring := 409415
HOST_SCENARIOS_hart := 857
HOST_ASSERTIONS_hart := 177645
HOST_SCENARIOS_sbi := 141
HOST_ASSERTIONS_sbi := 16350
# beryllium-cheri: the CHERI-aware monitor's SBI test makes two more
# assertions: hedeleg without cause 28 refused, and henvcfg STCE without
# CRE refused.
ifeq ($(MVP_MONITOR),cheri)
HOST_ASSERTIONS_sbi := 16352
endif
HOST_SCENARIOS_gstage := 44
HOST_ASSERTIONS_gstage := 39647
# beryllium-cheri: the CHERI-aware monitor's G-stage test checks CW in
# every window leaf (planning/cheri-enforcement-plan.md, CE-2) in two more
# scenarios: CW in no other entry, and the walker's refusals.
ifeq ($(MVP_MONITOR),cheri)
HOST_SCENARIOS_gstage := 46
HOST_ASSERTIONS_gstage := 40765
endif
HOST_SCENARIOS_payload := 8
HOST_ASSERTIONS_payload := 706
HOST_SCENARIOS_deny := 38
HOST_ASSERTIONS_deny := 2933
HOST_SCENARIOS_sha256 := 16
HOST_ASSERTIONS_sha256 := 626
HOST_SCENARIOS_config := 42
HOST_ASSERTIONS_config := 180
HOST_SCENARIOS_input := 17
HOST_ASSERTIONS_input := 5188
HOST_SCENARIOS_log := 47
HOST_ASSERTIONS_log := 874
HOST_SCENARIOS_probe := 65
HOST_ASSERTIONS_probe := 779
HOST_SOURCES_ring := src/mvp-ring.c
HOST_SOURCES_hart := src/mvp-hart.c src/mvp-ring.c src/mvp-sbi.c \
	src/mvp-gstage.c
HOST_SOURCES_sbi := src/mvp-sbi.c src/mvp-ring.c src/mvp-hart.c \
	src/mvp-gstage.c
HOST_SOURCES_gstage := src/mvp-gstage.c
HOST_SOURCES_payload := src/mvp-payload.c src/mvp-gstage.c
HOST_SOURCES_deny := src/mvp-sbi.c src/mvp-ring.c src/mvp-gstage.c
HOST_SOURCES_sha256 := src/mvp-sha256.c
# The input test (M7, planning/mvp-m7-plan.md, D-1, D-3, D-4): the parser,
# the routing, the input ring's drop rule, the poll's deadline, and the
# served read with its write-authority rule.
HOST_SOURCES_input := src/mvp-input.c src/mvp-ring.c src/mvp-sha256.c \
	src/mvp-hart.c src/mvp-sbi.c src/mvp-gstage.c
# The log test (M9, planning/mvp-m9-plan.md, D-1; mvp/docs/log-profile.md):
# the page's encoding, the close, overflow, the gate, the registers, the
# profile's test vectors, and the lines, with the SBI core's line builder.
HOST_SOURCES_log := src/mvp-log.c src/mvp-sha256.c src/mvp-sbi.c \
	src/mvp-ring.c src/mvp-gstage.c
# The probe test (M9-3; planning/mvp-m9-plan.md, stop 2): probe-platform's
# IPI phases (src/mvp-probe.c, which it includes) against a modelled domain
# hart whose V=1 phase starts at each of hart 0's calls after the
# hundredth HS receipt, with the SBI core's line builder.
HOST_SOURCES_probe := src/mvp-sbi.c src/mvp-ring.c src/mvp-gstage.c
HOST_INPUTS_probe := $(addprefix $(MVP_DIR)/src/,mvp-probe.c mvp-probe.h \
	mvp-executor.h mvp-platform.h) $(MVP_SCENARIO_H)
# The SBI test built with BE_MVP_MGMT_HOLD (tests/sbi-hold-test.c;
# RELEASE.md's S-06), as anchor's and io-service's monitors build their
# SBI core, the CHERI-aware monitor's anchor among them: an order that
# meets the requester's wait held, in place of the wait's refusal of it,
# and the crossing through hart 0's loop.
HOST_TESTS += sbi-hold
HOST_PREFIX_sbi-hold := $(HOST_PREFIX_sbi)
HOST_SCENARIOS_sbi-hold := 158
HOST_ASSERTIONS_sbi-hold := 16798
ifeq ($(MVP_MONITOR),cheri)
HOST_ASSERTIONS_sbi-hold := 16800
endif
HOST_SOURCES_sbi-hold := $(HOST_SOURCES_sbi)
HOST_INPUTS_sbi-hold := $(MVP_DIR)/tests/sbi-test.c
$(foreach t,$(TOOLCHAINS),$(BUILD)/host/$(t)/sbi-hold-test): \
	HOST_FLAGS += -DBE_MVP_MGMT_HOLD
# io-service's tests (M15; planning/mvp-m15-design.md, section 8, item 3),
# built with its define, for the plain monitor alone (the device path is
# off for the CHERI variant): the unit test (BAR0's leaves in the owner's
# root, the exits' decode, the configuration copies, the file's
# identities), and gstage-test.c again, whose counts stay the same.
ifneq ($(MVP_MONITOR),cheri)
HOST_TESTS += unit gstage-io
endif
HOST_PREFIX_unit := BE_MVP_UNIT_CHECK
HOST_PREFIX_gstage-io := BE_MVP_GSTAGE_CHECK
HOST_SCENARIOS_unit := 15
HOST_ASSERTIONS_unit := 13135
HOST_SCENARIOS_gstage-io := $(HOST_SCENARIOS_gstage)
HOST_ASSERTIONS_gstage-io := $(HOST_ASSERTIONS_gstage)
HOST_SOURCES_unit := src/mvp-gstage.c src/mvp-unit-exit.c
HOST_SOURCES_gstage-io := src/mvp-gstage.c
HOST_INPUTS_unit := $(addprefix $(MVP_DIR)/src/,mvp-unit.h mvp-unit-layout.h)
HOST_INPUTS_gstage-io := $(MVP_DIR)/tests/gstage-test.c $(HOST_INPUTS_unit)
$(foreach t,$(TOOLCHAINS),$(BUILD)/host/$(t)/unit-test \
	$(BUILD)/host/$(t)/gstage-io-test): HOST_FLAGS += -DBE_MVP_IO_SERVICE
# remap's test (M16; planning/mvp-m16-design.md, 4.4 and 4.5), built with
# its define, for the plain monitor alone (the protocol is off for the CHERI
# variant, 4.19): the states page's one reader on every kind of index and
# count, and the states page's and the words' bytes against the header's
# literals.
ifneq ($(MVP_MONITOR),cheri)
HOST_TESTS += remap
endif
HOST_PREFIX_remap := BE_MVP_REMAP_CHECK
HOST_SCENARIOS_remap := 84
HOST_ASSERTIONS_remap := 1871
HOST_INPUTS_remap := $(addprefix $(MVP_DIR)/src/,mvp-remap.h mvp-breach.h)
$(foreach t,$(TOOLCHAINS),$(BUILD)/host/$(t)/remap-test): \
	HOST_FLAGS += -DBE_MVP_REMAP
# restart's test (M18; planning/mvp-m18-design.md, 4.2, 4.4, 4.7, and 4.8),
# built with its define against restart's generated header, for the plain
# monitor alone, once the scenario is built (MVP_SCENARIOS): a VS domain's
# own restart at its hart (the reboot's request, RESTART, the run words,
# RESTARTED) and at hart 0 (the run gate, the decision, the marks,
# RESTARTED's checks, the stale requests), and the notifications (NOTIFY
# and its decision, the raise, the take, a restart's notices); with
# BE_MVP_MGMT_HOLD, as restart's monitors (RELEASE.md's S-06), an order
# held in the wait for its own reboot's answer.
ifneq ($(MVP_MONITOR),cheri)
ifneq ($(filter restart,$(MVP_SCENARIOS)),)
HOST_TESTS += restart restart-involved
endif
endif
HOST_PREFIX_restart := BE_MVP_RESTART_CHECK
HOST_SCENARIOS_restart := 220
HOST_ASSERTIONS_restart := 9088
HOST_SOURCES_restart := src/mvp-sbi.c src/mvp-ring.c src/mvp-hart.c \
	src/mvp-gstage.c
HOST_INPUTS_restart := $(MVP_DIR)/src/mvp-restart.h \
	$(GEN)/restart/mvp-scenario.h
$(foreach t,$(TOOLCHAINS),$(BUILD)/host/$(t)/restart-test): \
	HOST_FLAGS += -DBE_MVP_RESTART -DBE_MVP_MGMT_HOLD
# The same test with row 10's test switches (planning/mvp-m18-design.md,
# 5.3): a VS domain's own reboot decided once as if it were not involved,
# so that hart 0's guard is reached by the protocol's steps.
HOST_PREFIX_restart-involved := $(HOST_PREFIX_restart)
HOST_SCENARIOS_restart-involved := 222
HOST_ASSERTIONS_restart-involved := 9172
HOST_SOURCES_restart-involved := $(HOST_SOURCES_restart)
HOST_INPUTS_restart-involved := $(MVP_DIR)/tests/restart-test.c \
	$(HOST_INPUTS_restart)
$(foreach t,$(TOOLCHAINS),$(BUILD)/host/$(t)/restart-involved-test): \
	HOST_FLAGS += -DBE_MVP_RESTART -DBE_MVP_MGMT_HOLD -DBE_MVP_RESTART_TEST \
	-DBE_MVP_RESTART_TEST_MASK=0x50000000 \
	-DBE_MVP_RESTART_TEST_SKIP_INVOLVED -DBE_MVP_RESTART_TEST_ORDER_HOLD
# The config test (M6): the MVP port's widened R1 validator and state
# machine on each scenario's generated configuration (mvp-config.c, which
# it includes), and mvp-core.c's identity and G-stage inputs.
HOST_SOURCES_config := src/mvp-core.c src/mvp-sha256.c
HOST_PORT_config := $(PORT)/virt/be/manifest.c $(PORT)/virt/be/state.c
HOST_INPUTS_config = $(foreach s,$(MVP_SCENARIOS),\
	$(MVP_SCENARIO_GEN_$(s))/mvp-config.c)
# The payload test stages each variant DTB (M7-4's hostile among them),
# te-poc's two, anchor's two, and M7-4's shell DTBs in each slot.
HOST_ARGS_payload = $(MVP_GUEST_IMAGE) $(MVP_GUEST_DTB_G0) \
	$(MVP_GUEST_DTB_G1) $(MVP_VARIANT_DTBS) $(MVP_GUEST_DTB_G0_TE_POC) \
	$(MVP_GUEST_DTB_G1_TE_POC) $(MVP_GUEST_DTB_G0_ANCHOR) \
	$(MVP_GUEST_DTB_G1_ANCHOR) $(MVP_GUEST_DTB_G0_SHELL) \
	$(MVP_GUEST_DTB_G1_SHELL) $(MVP_GUEST_DTB_G0_TE_POC_SHELL) \
	$(MVP_GUEST_DTB_G1_TE_POC_SHELL) $(MVP_GUEST_DTB_G0_ANCHOR_SHELL)
MVP_VARIANT_DTBS = $(filter-out $(MVP_GUEST_DTB_G0) $(MVP_GUEST_DTB_G1),$(sort \
	$(foreach v,$(MVP_GUEST_DTB_VARIANTS),$(MVP_GUEST_DTB_G0_$(v)) \
	$(MVP_GUEST_DTB_G1_$(v)))))

.PHONY: all b2-port port port-check payload-layout scenario host-test \
	target-check image image-check variants probes budgets tool-lock-check \
	opensbi layout-source-check lint policy-negatives claim-ledger-check \
	check clean
.DELETE_ON_ERROR:

all: image

# ------------------------------------------------------------------ port
# B2's port comes from B2's own build; tools/port.py re-checks it with B2's
# unchanged port.py --check and B2's pinned manifest before copying it.
b2-port:
	$(MAKE) --no-print-directory -C $(B2_DIR) port

$(B2_PORT_STAMP): | b2-port ;

$(PORT_STAMP) $(PORT_FILES) &: $(MVP_DIR)/tools/port.py $(B2_PORT_STAMP)
	rm -rf -- $(PORT)
	$(PYTHON) -B $(MVP_DIR)/tools/port.py $(MVP_PORT_ARGS) $(REPO_ROOT) \
		$(B2_PORT) $(PORT)

port: $(PORT_STAMP)

port-check: $(PORT_STAMP)
	$(PYTHON) -B $(MVP_DIR)/tools/port.py $(MVP_PORT_ARGS) --check \
		$(REPO_ROOT) $(B2_PORT) $(PORT)

# -------------------------------------------------------- payload layout
# The monitor's link-time payload constants, from the pinned kernel and
# both guests' DTBs after an independent shape check
# (tools/gen-payload.py). Every variant DTB has the same size, so one
# layout serves every image.
$(MVP_PAYLOAD_LAYOUT): $(MVP_GUEST_IMAGE) $(MVP_GUEST_DTB_G0) \
		$(MVP_GUEST_DTB_G1) $(MVP_DIR)/tools/gen-payload.py \
		$(MVP_DIR)/src/mvp-layout.h
	mkdir -p $(@D)
	$(PYTHON) -B $(MVP_DIR)/tools/gen-payload.py header $(MVP_GUEST_IMAGE) \
		$(MVP_GUEST_DTB_G0) $(MVP_GUEST_DTB_G1) $@

payload-layout: $(MVP_PAYLOAD_LAYOUT)

# -------------------------------------------------------------- scenario
# Each scenario's build header and expectation files
# (tools/gen-scenario.py), after its self-test; a scenario change is a
# rebuild. For a v2 or v3 scenario the generator's policy check comes first
# and writes nothing unless it passes; a v3 scenario's (anchor's) also
# follows its measured inputs, and a v5 scenario's (remap's) its layout
# header (MVP_SCENARIO_LAYOUT) and its negatives, which its self-test reads;
# a v6 scenario's (restart's) its negatives and its test scenarios, which
# its self-test reads, the self-test making one test scenario in its
# scratch directory (MVP_SCENARIO_SCRATCH).
# A console variant's expectation follows its
# session file (M7-4; planning/mvp-m7-plan.md, Q8) and the guest's /bin
# (guest/initramfs.list.in), which a session may count, and since M11-7 the
# boundary-on images (MVP_BOUNDARY_STAMP, below) and the pairing. $(1)
# scenario
MVP_BOUNDARY_STAMP := $(GEN)/boundary-images.txt
define mvp_scenario
$(MVP_SCENARIO_GEN_$(1))/mvp-scenario.h \
		$(MVP_SCENARIO_GEN_$(1))/mvp-config.c \
		$(MVP_SCENARIO_GEN_$(1))/expect/SCENARIO.txt \
		$(if $(MVP_SCENARIO_PLATFORM_$(1)),$(addprefix $(MVP_SCENARIO_GEN_$(1))/,mvp-unit-state.h unit-state.json)) \
		$(if $(MVP_SCENARIO_POLICY_$(1)),$(MVP_SCENARIO_GEN_$(1))/authority-report.json) &: \
		$(MVP_DIR)/scenarios/$(1)/scenario.json \
		$(MVP_DIR)/tools/gen-scenario.py $(MVP_DIR)/tools/gen-dts.py \
		$(MVP_DIR)/src/mvp-layout.h \
		$(if $(MVP_SCENARIO_LAYOUT_$(1)),$(MVP_SCENARIO_LAYOUT_$(1)) \
		$(wildcard $(MVP_DIR)/scenarios/$(1)/negatives/*)) \
		$(if $(MVP_SCENARIO_PLATFORM_$(1)),$(MVP_SCENARIO_PLATFORM_$(1)) \
		$(MVP_DIR)/src/mvp-unit-layout.h \
		$(wildcard $(MVP_DIR)/scenarios/$(1)/negatives/*)) \
		$(if $(MVP_SCENARIO_SCRATCH_$(1)),$(wildcard \
		$(MVP_DIR)/scenarios/$(1)/negatives/*) $(wildcard \
		$(MVP_DIR)/scenarios/$(1)/test-scenarios/*)) \
		$(if $(MVP_SCENARIO_POLICY_$(1)),$(MVP_SCENARIO_POLICY_$(1)) $(MVP_POLICY_CHECK)) \
		$(MVP_SCENARIO_INPUTS) \
		$(wildcard $(MVP_DIR)/scenarios/$(1)/sessions/*.json) \
		$(MVP_DIR)/guest/initramfs.list.in $(MVP_BOUNDARY_STAMP) \
		$(MVP_DIR)/scenarios/pairing.txt \
		$(wildcard $(MVP_DIR)/scenarios/$(1)/breach.json) \
		$(wildcard $(MVP_DIR)/scenarios/$(1)/breach-control.json) \
		$(MVP_DIR)/tools/gen-breach.py
	$$(call gen_scenario,$(1)) --self-test $(if $(MVP_SCENARIO_SCRATCH_$(1)),\
		--scratch $(MVP_SCENARIO_SCRATCH_$(1)))
	$$(call gen_scenario,$(1)) --out $(MVP_SCENARIO_GEN_$(1))
endef
$(foreach s,$(sort $(MVP_SCENARIOS) $(MVP_SCENARIO_NAME)),$(eval $(call mvp_scenario,$(s))))
# M18's restart's test scenarios (planning/mvp-m18-design.md, 5.3), where
# restart is generated: each a configuration of its own, an edit of
# restart's scenario and policy (scenarios/restart/test-scenarios/NAME.json,
# as a policy negative edits them), generated by the generator's --test
# into its own directory (restart_test_scenario_gen): its header, its MVP
# core profile, its authority report, and its image restart-NAME's
# expectation, boundary-on under restart's descriptor, trees, and tables.
# Each follows restart's own generation, and so its inputs and its
# self-test. restart-test-scenarios checks each one's policy.
RESTART_TEST_SCENARIOS := $(if $(filter restart,$(MVP_SCENARIOS)),\
	$(sort $(basename $(notdir $(wildcard \
	$(MVP_DIR)/scenarios/restart/test-scenarios/*.json)))))
restart_test_scenario_gen = $(MVP_SCENARIO_GEN_restart)/test-scenarios/$(1)
restart_test_scenario_outputs = $(addprefix $(call \
	restart_test_scenario_gen,$(1))/,mvp-scenario.h mvp-config.c \
	expect/SCENARIO.txt authority-report.json)
define restart_test_scenario
$(call restart_test_scenario_outputs,$(1)) &: \
		$(MVP_DIR)/scenarios/restart/test-scenarios/$(1).json \
		$(MVP_SCENARIO_GEN_restart)/mvp-scenario.h
	rm -rf -- $(call restart_test_scenario_gen,$(1))
	$$(call gen_scenario,restart) --test $(1) \
		--out $(call restart_test_scenario_gen,$(1))
endef
$(foreach n,$(RESTART_TEST_SCENARIOS),$(eval $(call restart_test_scenario,$(n))))

# M11-7: the boundary-on images as built (MVP_BOUNDARY_ON), a file whose
# time changes only with its content; M11-8: with the trees' step
# (PARTITION_CONTROL_HART), on which the expectations, the trees, their
# tables, and their records depend.
.PHONY: mvp-boundary-stamp
$(MVP_BOUNDARY_STAMP): mvp-boundary-stamp
	mkdir -p $(@D)
	printf '%s\n' \
		'$(strip $(MVP_BOUNDARY) $(PARTITION_CONTROL_HART) $(MVP_BOUNDARY_ON))' \
		>$@.new
	if cmp -s -- $@.new $@; then rm -f -- $@.new; else mv -- $@.new $@; fi

scenario: $(MVP_SCENARIO_GEN_$(MVP_SCENARIO_NAME))/mvp-scenario.h

# ------------------------------------------------------------ host tests
# $(1) test name, $(2) toolchain
define mvp_host_test
$(BUILD)/host/$(2)/$(1)-test: $(MVP_DIR)/tests/$(1)-test.c \
		$(addprefix $(MVP_DIR)/,$(HOST_SOURCES_$(1))) $(MVP_HEADERS) \
		$(MVP_PAYLOAD_LAYOUT) $(PORT_STAMP) $(HOST_INPUTS_$(1))
	mkdir -p $$(@D)
	$$(HOST_CC_$(2)) $$(HOST_FLAGS) $(MVP_DIR)/tests/$(1)-test.c \
		$(addprefix $(MVP_DIR)/,$(HOST_SOURCES_$(1))) \
		$(HOST_PORT_$(1)) -o $$@
endef

$(foreach n,$(HOST_TESTS),$(foreach t,$(TOOLCHAINS),$(eval $(call mvp_host_test,$(n),$(t)))))

# Each test: the same three lines from GCC and Clang, with the pinned counts.
host-test: $(foreach n,$(HOST_TESTS),$(foreach t,$(TOOLCHAINS),$(BUILD)/host/$(t)/$(n)-test)) \
		$(HOST_ARGS_payload)
	set -e; $(foreach n,$(HOST_TESTS), \
		$(foreach t,$(TOOLCHAINS),$(BUILD)/host/$(t)/$(n)-test \
			$(HOST_ARGS_$(n)) > $(BUILD)/host/$(n)-$(t).out;) \
		cmp $(BUILD)/host/$(n)-gcc.out $(BUILD)/host/$(n)-clang.out; \
		test "$$(wc -l < $(BUILD)/host/$(n)-gcc.out)" = 3; \
		grep -qx '$(HOST_PREFIX_$(n)): PASS' $(BUILD)/host/$(n)-gcc.out; \
		grep -qx '$(HOST_PREFIX_$(n)): scenarios=$(HOST_SCENARIOS_$(n))' \
			$(BUILD)/host/$(n)-gcc.out; \
		grep -qx '$(HOST_PREFIX_$(n)): assertions=$(HOST_ASSERTIONS_$(n))' \
			$(BUILD)/host/$(n)-gcc.out; \
		echo "BE_MVP_HOST: PASS $(n) scenarios=$(HOST_SCENARIOS_$(n)) assertions=$(HOST_ASSERTIONS_$(n)) gcc=clang";)

# --------------------------------------------------------------- target
# The pure-C mechanism compiled for the target with both toolchains and the
# accepted flags, as the monitor will link it at M0-3: the code must build
# warning-free freestanding, with no libc.
CC_gcc := $(CROSS_COMPILE)gcc -B/usr/bin/$(CROSS_COMPILE)
CC_clang := clang --target=riscv64-linux-gnu --gcc-toolchain=/usr
define mvp_target_object
$(BUILD)/$(2)/obj/mvp/$(1:.c=.o): $(MVP_DIR)/src/$(1) $(MVP_HEADERS) \
		$(MVP_PAYLOAD_LAYOUT) $(PORT_STAMP)
	mkdir -p $$(@D)
	$$(CC_$(2)) $$(TARGET_FLAGS) $$(MVP_OPT) -c $$< -o $$@
endef
$(foreach c,$(MVP_C),$(foreach t,$(TOOLCHAINS),$(eval $(call mvp_target_object,$(c),$(t)))))

target-check: $(foreach t,$(TOOLCHAINS),$(addprefix $(BUILD)/$(t)/obj/mvp/,$(MVP_C:.c=.o)))
	@echo "BE_MVP_TARGET: PASS objects=$(words $^) gcc clang"

# --------------------------------------------------------------- monitor
# The monitor link set: B2's port minus the R4/R5 mechanism (r4.c, r5.c,
# r5-runtime.c, r5-trap.S), plus the MVP layer and B1's quiesce, as B7's.
# Since M6 (planning/mvp-m6-plan.md, D-1 to D-3) also minus the fixed
# profile (r1-config.c), the R2 backend (sv39x4.c), and the fixture guest
# code (r5-guest.S): each monitor links its scenario's MVP core profile,
# mvp-config.o, in their place.
PORT_C := virt/be/manifest.c virt/be/state.c virt/be/r3.c \
	arch/riscv/be/platform.c arch/riscv/be/freestanding.c
PORT_ASM := arch/riscv/be/privileged.S arch/riscv/be/r5-entry.S
MVP_ASM := mvp-trap.S mvp-hartentry.S
# hart 0's runtime and the domain harts', and since M6 the executor that
# performs their privileged effects (planning/mvp-m6-plan.md, D-5): rebuilt
# for each monitor with its scenario's header (M0's two-guests, or te-poc's)
# and each monitor variant's one compile-time switch. A variant that changes
# a shared MVP object (reader-write's root builder, src/mvp-gstage.c)
# rebuilds it too.
MVP_RUNTIME_C := mvp-runtime.c mvp-hartmain.c mvp-executor.c
# M11-7 (planning/mvp-m11-plan.md, D-12): the physical boundary's build
# option, internal to this file. The monitor of each scenario image, each
# variant with a monitor of its own, and each shell image, every image
# with a partition descriptor of its own (MVP_BOUNDARY_IMAGES, the
# partition images below), is built with it (mvp_monitor's identity
# header, below), and so is the shim of each boot image that carries such
# a monitor. The off copies, the probes, the discrimination builds, and
# every CHERI-aware image are built without it.
MVP_BOUNDARY := $(if $(filter cheri,$(MVP_MONITOR)),off,on)
MVP_BOUNDARY_IMAGES = $(foreach s,$(PARTITION_SCENARIOS),\
	$(PARTITION_IMAGES_$(s)))
# The tools that judge an image's build (tests/check-image.py) or write its
# expectation (tools/gen-scenario.py) are told the same: each boundary-on
# image, the pairing (a run image paired with another runs that image's
# monitor), and, for the identities, each scenario's partition authority
# report. MVP_BOUNDARY_STAMP (with the scenarios, above) holds the list as
# built, rewritten only when it changes, so that a change regenerates the
# expectations.
MVP_BOUNDARY_ON = $(if $(filter on,$(MVP_BOUNDARY)),$(MVP_BOUNDARY_IMAGES))
MVP_BOUNDARY_ARGS = --pairing $(PARTITION_PAIRING) \
	$(foreach i,$(MVP_BOUNDARY_ON),--boundary-image $(i))
MVP_BOUNDARY_REPORTS = $(if $(MVP_BOUNDARY_ON),$(foreach \
	s,$(PARTITION_SCENARIOS),--partition-report $(PARTITION_AUTHORITY_$(s))))
# $(1) scenario, $(2) image: the image's identity header (the partition
# descriptor's, tools/gen-partition.py's) when the boundary is on. Each
# caller is an image of MVP_BOUNDARY_IMAGES (defined later, so not read
# here): one without a descriptor has no such header to build.
boundary_identity = $(if $(filter on,$(MVP_BOUNDARY)),\
	$(GEN)/partition/$(1)/$(2)-identity.h)
boundary_shim = $(if $(call boundary_identity,$(1),$(2)),-DBE_MVP_BOUNDARY)
MVP_RUNTIME_HEADERS := $(MVP_HEADERS) $(MVP_DIR)/src/mvp-platform.h \
	$(MVP_DIR)/src/mvp-probe.h $(MVP_DIR)/src/mvp-executor.h \
	$(MVP_DIR)/src/mvp-breach.h $(MVP_PAYLOAD_LAYOUT) \
	$(MVP_DIR)/src/mvp-unit.h $(MVP_DIR)/src/mvp-unit-layout.h
monitor_objects = $(addprefix $(BUILD)/$(1)/obj/,$(PORT_C:.c=.o) \
	$(PORT_ASM:.S=.o)) $(addprefix $(BUILD)/$(1)/obj/mvp/,$(MVP_C:.c=.o) \
	$(MVP_ASM:.S=.o)) $(BUILD)/$(1)/obj/b1/b1-handoff.o
OBJECTS_gcc := $(call monitor_objects,gcc)
OBJECTS_clang := $(call monitor_objects,clang)
# The link set of the monitor in $(1) for toolchain $(2): the toolchain's
# objects, each in $(4) (shared MVP C sources) or $(5) (shared MVP assembly
# sources) replaced by $(1)'s own, then $(1)'s runtime objects, then $(3)
# (extra objects), in M0's order; then its MVP core profile (M6).
monitor_object_names = $(patsubst %.S,%.o,$(patsubst %.c,%.o,$(1)))
monitor_link = $(foreach o,$(OBJECTS_$(2)),$(if $(filter $(notdir $(o)),\
	$(call monitor_object_names,$(4) $(5))),\
	$(1)/obj/mvp/$(notdir $(o)),$(o))) \
	$(addprefix $(1)/obj/mvp/,$(MVP_RUNTIME_C:.c=.o)) $(3) \
	$(1)/obj/mvp/mvp-config.o
LD_gcc :=
LD_clang := --ld-path=/usr/bin/ld.lld
OBJCOPY := $(CROSS_COMPILE)objcopy
OBJDUMP := $(CROSS_COMPILE)objdump
IMAGE_CHECK = $(PYTHON) -B $(MVP_DIR)/tests/check-image.py $(MVP_VARIANT_ARGS) \
	$(MVP_BOUNDARY_ARGS) $(MVP_BOUNDARY_REPORTS)

# The boot image: the MVP shim (a counted copy of B3's) wrapping the
# monitor flat image, then the guest payload, linked by src/mvp-boot.lds at
# L for QEMU's -kernel. B3's booti header stays: every loader stages the
# image at L. A second link at another base must give the same bytes.
BOOT_TEXT_OFFSET := 0x6000000
BOOT_LINK_BASE := 0x108000000
BOOT_PIC_BASE := 0x86000000
# The QEMU-only images' text_offset (planning/mvp-m5-plan.md, "Tool changes
# (M5-2)"): QEMU's booti moves an image to its RAM base, 0x8000_0000, plus
# text_offset, so the U-Boot rehearsal's copy of each board image holds
# BE_MVP_QEMU_TEXT_OFFSET, as src/mvp-layout.h defines it.
BOOT_QEMU_TEXT_OFFSET := $(shell sed -En 's/^.define[[:space:]]+BE_MVP_QEMU_TEXT_OFFSET[[:space:]]+BE_MVP_C\((0x[0-9a-fA-F]+)\)$$/\1/p' $(MVP_DIR)/src/mvp-layout.h)
ifneq ($(words $(BOOT_QEMU_TEXT_OFFSET)),1)
$(error src/mvp-layout.h does not define BE_MVP_QEMU_TEXT_OFFSET once)
endif
# The flat monitor's offset in the boot image, for tools/flip-canary.py.
BOOT_MONITOR_OFFSET := $(shell sed -En 's/^.define[[:space:]]+BE_MVP_BOOT_MONITOR_OFFSET[[:space:]]+BE_MVP_C\((0x[0-9a-fA-F]+)\)$$/\1/p' $(MVP_DIR)/src/mvp-layout.h)
ifneq ($(words $(BOOT_MONITOR_OFFSET)),1)
$(error src/mvp-layout.h does not define BE_MVP_BOOT_MONITOR_OFFSET once)
endif
SHIM_AS_FLAGS := -march=rv64i_zicsr_zifencei -mabi=lp64
AS_gcc := $(CROSS_COMPILE)gcc -B/usr/bin/$(CROSS_COMPILE)
AS_clang := clang --target=riscv64-linux-gnu
SHIM_LD_gcc := $(CROSS_COMPILE)ld
SHIM_LD_clang := ld.lld
BOOT_LD_FLAGS := -nostdlib -static --build-id=none --no-relax \
	--fatal-warnings -z max-page-size=4096 -T $(MVP_DIR)/src/mvp-boot.lds

# Both toolchains' images: with the MVP layer's C in the MVP region, both
# monitors keep their text below the accepted 0x1_0200_8000 (Plan revision
# M0-A.1, which cleared stop condition 3). A toolchain left out of
# IMAGE_TOOLCHAINS would be measured on a measurement link (`budgets`).
# The negative variants are built for both toolchains too, beyond the
# plan's GCC rows.
IMAGE_TOOLCHAINS := gcc clang
PROBE_TOOLCHAINS := gcc clang
VARIANT_TOOLCHAINS := gcc clang

# The outputs other makefiles (tools.mk) use.
$(foreach t,$(TOOLCHAINS),$(eval MVP_ELF_$(t) := $(BUILD)/$(t)/be-mvp.elf))
$(foreach t,$(TOOLCHAINS),$(eval MVP_BIN_$(t) := $(BUILD)/$(t)/be-mvp.bin))
$(foreach t,$(TOOLCHAINS),$(eval MVP_BOOT_ELF_$(t) := $(BUILD)/$(t)/be-mvp-boot.elf))
$(foreach t,$(TOOLCHAINS),$(eval MVP_BOOT_IMG_$(t) := $(BUILD)/$(t)/be-mvp-boot.img))

# The negative variants built as images for each toolchain in
# VARIANT_TOOLCHAINS, each one change (plan, Platform record: negative
# images): a monitor switch, the staged kernel, the DTB pair, or the shim.
# no-sstc and firmware-version run the main images under another QEMU CPU or
# firmware. M7-4's hostile (planning/mvp-m7-plan.md, D-4) is a DTB
# variant too, G0's with rdinit=/init-hostile, and passes. Since M9
# (planning/mvp-m9-plan.md, D-3) each image carries its domains' expected
# launch registers, which a DTB variant's device trees change, so each
# DTB variant links its own monitor too, with its macro, under which the
# scenario's header gives its registers: its code is the scenario's.
MVP_VARIANTS := payload exit-budget run-timeout ring-full hart-start \
	init-exit rdcycle sbi-time shim-rule hostile
MVP_MONITOR_VARIANTS := exit-budget run-timeout ring-full hart-start
MVP_DTB_VARIANTS := init-exit rdcycle sbi-time hostile
$(foreach t,$(VARIANT_TOOLCHAINS),$(foreach v,$(MVP_VARIANTS),$(eval MVP_VARIANT_BOOT_ELF_$(t)_$(v) := $(BUILD)/variants/$(t)/$(v)/be-mvp-boot.elf)))
$(foreach t,$(VARIANT_TOOLCHAINS),$(foreach v,$(MVP_VARIANTS),$(eval MVP_VARIANT_BOOT_IMG_$(t)_$(v) := $(BUILD)/variants/$(t)/$(v)/be-mvp-boot.img)))
variant_macro = BE_MVP_VARIANT_$(subst -,_,$(shell printf '%s' '$(1)' | tr a-z A-Z))
# $(1) toolchain, $(2) variant
variant_bin = $(if $(filter $(2),$(MVP_MONITOR_VARIANTS) $(MVP_DTB_VARIANTS)),$(BUILD)/variants/$(1)/$(2)/be-mvp.bin,$(if $(filter shim-rule,$(2)),$(BUILD)/variants/$(1)/two-guests-off/be-mvp.bin,$(MVP_BIN_$(1))))
variant_kernel = $(if $(filter payload,$(1)),$(BUILD)/variants/payload/Image,$(MVP_GUEST_IMAGE))
variant_dtb0 = $(if $(filter $(1),$(MVP_DTB_VARIANTS)),$(MVP_GUEST_DTB_G0_$(1)),$(MVP_GUEST_DTB_G0))
variant_dtb1 = $(if $(filter $(1),$(MVP_DTB_VARIANTS)),$(MVP_GUEST_DTB_G1_$(1)),$(MVP_GUEST_DTB_G1))
# The start rule's shim (shim-rule, which carries the off copy's monitor),
# or the boundary's where the monitor carried is built with it (payload
# carries the scenario's).
variant_shim = $(if $(filter shim-rule,$(1)),-DBE_MVP_SHIM_RULE,$(call \
	boundary_shim,two-guests,$(if $(filter payload,$(1)),two-guests,$(1))))

# The te-poc images (planning/mvp-m1-plan.md, M1-3): te-poc's monitor, with
# its header (the channel record, the configuration identity, and the
# denial entry), and its boot image, with its DTBs, for each toolchain in
# $(BUILD)/TOOLCHAIN/te-poc; and its two negative variants, each its own
# monitor beside the toolchain's other variants: reader-write, whose root
# builder writes W and D into the reader's channel leaf (src/mvp-gstage.c),
# and no-inject, without the denial entry (src/mvp-platform.h). Both run
# in QEMU and on the board.
TE_POC_FLAGS := -iquote $(TE_POC_GEN)
TE_POC_VARIANTS := reader-write no-inject
TE_POC_VARIANT_OBJECTS_reader-write := mvp-gstage.c
TE_POC_VARIANT_OBJECTS_no-inject :=
# beryllium-cheri: the CHERI-aware monitor's third, channel-cw
# (planning/cheri-enforcement-plan.md, section 6, B2), whose root builder
# also sets CW in each channel leaf (src/mvp-gstage.c), which the walker
# refuses at boot. It runs in QEMU only, in tools/cheri-check.sh.
ifeq ($(MVP_MONITOR),cheri)
TE_POC_VARIANTS += channel-cw
TE_POC_VARIANT_OBJECTS_channel-cw := mvp-gstage.c
endif
$(foreach t,$(TOOLCHAINS),$(eval TE_POC_DIR_$(t) := $(BUILD)/$(t)/te-poc))
$(foreach t,$(TOOLCHAINS),$(eval TE_POC_ELF_$(t) := $(TE_POC_DIR_$(t))/be-mvp.elf))
$(foreach t,$(TOOLCHAINS),$(eval TE_POC_BIN_$(t) := $(TE_POC_DIR_$(t))/be-mvp.bin))
$(foreach t,$(TOOLCHAINS),$(eval TE_POC_BOOT_ELF_$(t) := $(TE_POC_DIR_$(t))/be-mvp-boot.elf))
$(foreach t,$(TOOLCHAINS),$(eval TE_POC_BOOT_IMG_$(t) := $(TE_POC_DIR_$(t))/be-mvp-boot.img))
$(foreach t,$(VARIANT_TOOLCHAINS),$(foreach v,$(TE_POC_VARIANTS),$(eval MVP_VARIANT_BOOT_ELF_$(t)_$(v) := $(BUILD)/variants/$(t)/$(v)/be-mvp-boot.elf)))
$(foreach t,$(VARIANT_TOOLCHAINS),$(foreach v,$(TE_POC_VARIANTS),$(eval MVP_VARIANT_BOOT_IMG_$(t)_$(v) := $(BUILD)/variants/$(t)/$(v)/be-mvp-boot.img)))

$(BUILD)/gcc/obj/%.o: $(PORT)/%.c $(PORT_STAMP)
	mkdir -p $(@D)
	$(CC_gcc) $(TARGET_FLAGS) -c $< -o $@
$(BUILD)/gcc/obj/%.o: $(PORT)/%.S $(PORT_STAMP)
	mkdir -p $(@D)
	$(CC_gcc) $(TARGET_FLAGS) -c $< -o $@
$(BUILD)/clang/obj/%.o: $(PORT)/%.c $(PORT_STAMP)
	mkdir -p $(@D)
	$(CC_clang) $(TARGET_FLAGS) -c $< -o $@
$(BUILD)/clang/obj/%.o: $(PORT)/%.S $(PORT_STAMP)
	mkdir -p $(@D)
	$(CC_clang) $(TARGET_FLAGS) -c $< -o $@
$(BUILD)/%/obj/mvp/mvp-trap.o: $(MVP_DIR)/src/mvp-trap.S \
		$(MVP_DIR)/src/mvp-layout.h $(PORT_STAMP)
	mkdir -p $(@D)
	$(CC_$*) $(TARGET_FLAGS) -c $< -o $@
$(BUILD)/%/obj/mvp/mvp-hartentry.o: $(MVP_DIR)/src/mvp-hartentry.S \
		$(MVP_DIR)/src/mvp-layout.h $(PORT_STAMP)
	mkdir -p $(@D)
	$(CC_$*) $(TARGET_FLAGS) -c $< -o $@
$(BUILD)/%/obj/b1/b1-handoff.o: $(B1_DIR)/src/b1-handoff.S
	mkdir -p $(@D)
	$(CC_$*) $(TARGET_FLAGS) -c $< -o $@

# One MVP C object of the monitor in $(1): $(1) output directory, $(2)
# toolchain, $(3) extra flags, $(4) source, $(5) the scenario's header
define mvp_monitor_object
$(1)/obj/mvp/$(4:.c=.o): $(MVP_DIR)/src/$(4) $(MVP_RUNTIME_HEADERS) $(5) \
		$(PORT_STAMP)
	mkdir -p $$(@D)
	$$(CC_$(2)) $$(TARGET_FLAGS) $$(MVP_OPT) $(3) -c $$< -o $$@
endef

# One MVP assembly object rebuilt for a monitor-specific compile-time profile.
define mvp_monitor_asm_object
$(1)/obj/mvp/$(4:.S=.o): $(MVP_DIR)/src/$(4) \
		$(MVP_DIR)/src/mvp-layout.h $(PORT_STAMP)
	mkdir -p $$(@D)
	$$(CC_$(2)) $$(TARGET_FLAGS) $(3) -c $$< -o $$@
endef

# The image's identity header, copied for a monitor in $(1). $(2) header
define mvp_identity_copy
$(1)/boundary/mvp-partition-identity.h: $(2)
	mkdir -p $$(@D)
	cp -- $$< $$@
endef

# $(1) output directory, $(2) toolchain, $(3) extra flags, $(4) extra
# objects, $(5) the scenario's header, $(6) the shared MVP C sources the
# monitor rebuilds with $(3), $(7) the shared MVP assembly sources it
# rebuilds with $(3), $(8) the image's identity header when its boundary
# is on (M11-7): then the runtime objects compile with BE_MVP_BOUNDARY and
# the header, copied as $(1)/boundary/mvp-partition-identity.h; $(6) and
# the core profile keep $(3). The scenario's MVP core profile, beside its
# header, compiles with $(3) too: the hart-start variant names its hart.
# Every monitor rebuilds the hart entry, with BE_MVP_BOUNDARY exactly where
# its boundary is on (M11-8): a boundary-on hart entry holds the control
# hart's confined entry, kept by the linker script and calling a function
# only a boundary-on runtime defines, so no boundary-off monitor may link
# it (the main two-guests monitor's object is the toolchain's shared one).
# A monitor whose $(3) holds BE_MVP_MGMT_HOLD (RELEASE.md's S-06) rebuilds
# src/mvp-sbi.c with $(3) too, once (monitor_shared). A test row's flags,
# $(1), lose the define where its switches, $(2), name NOHOLD: a control's,
# whose SBI core holds no order (mgmt_hold_flags).
monitor_shared = $(sort $(1) $(if $(filter -DBE_MVP_MGMT_HOLD,$(2)),mvp-sbi.c))
mgmt_hold_flags = $(filter-out $(if $(filter NOHOLD,$(2)),-DBE_MVP_MGMT_HOLD),$(1))
define mvp_monitor
$(foreach c,$(MVP_RUNTIME_C),$(eval $(call mvp_monitor_object,$(1),$(2),$(3) \
	$(if $(8),-DBE_MVP_BOUNDARY -iquote $(1)/boundary),$(c),$(5) \
	$(if $(8),$(1)/boundary/mvp-partition-identity.h))))
$(foreach c,$(call monitor_shared,$(6),$(3)),$(eval $(call \
	mvp_monitor_object,$(1),$(2),$(3),$(c),$(5))))
$(foreach a,$(7) mvp-hartentry.S,$(eval $(call \
	mvp_monitor_asm_object,$(1),$(2),$(3) $(if $(8),-DBE_MVP_BOUNDARY),$(a))))
$(if $(8),$(eval $(call mvp_identity_copy,$(1),$(8))))
$(1)/obj/mvp/mvp-config.o: $(dir $(5))mvp-config.c $(MVP_RUNTIME_HEADERS) \
		$(PORT_STAMP)
	mkdir -p $$(@D)
	$$(CC_$(2)) $$(TARGET_FLAGS) $(3) -c $$< -o $$@

$(1)/be-mvp.elf: $(call monitor_link,$(1),$(2),$(4),$(call \
		monitor_shared,$(6),$(3)),$(7) mvp-hartentry.S) $(PORT_STAMP) \
		$(MVP_LDS)
	$$(CC_$(2)) $$(LD_$(2)) $$(TARGET_FLAGS) $$(LINK_FLAGS) \
		-Wl,-Map,$(1)/be-mvp.map \
		$(call monitor_link,$(1),$(2),$(4),$(call \
		monitor_shared,$(6),$(3)),$(7) mvp-hartentry.S) -o $$@
	$$(OBJDUMP) -d -S $$@ > $(1)/be-mvp.dis
	$$(CROSS_COMPILE)size -A -x $$@ > $(1)/be-mvp.size.txt

# The flat image loaded at MVP_BASE: every byte from the base to the end of
# the MVP region's 0x40000 bytes, with the NOLOAD regions (the diagnostic
# page, hart 0's stack, the pool, and the hart region), the core's unused
# rest, and the region's unused tail as zeros.
$(1)/be-mvp.bin: $(1)/be-mvp.elf
	$$(OBJCOPY) -O binary \
		--pad-to=$$$$(($(MVP_BASE) + $(MVP_IMAGE_BYTES))) $$< $$@
	test "$$$$(stat -c %s $$@)" = "$$$$(($(MVP_IMAGE_BYTES)))"
	cd $(1) && sha256sum be-mvp.bin be-mvp.elf > be-mvp.sha256
endef

$(foreach t,$(TOOLCHAINS),$(eval $(call mvp_monitor,$(BUILD)/$(t),$(t),,,$(MVP_SCENARIO_H),,,$(call boundary_identity,two-guests,two-guests))))
$(foreach t,$(VARIANT_TOOLCHAINS),$(foreach v,$(MVP_MONITOR_VARIANTS) $(MVP_DTB_VARIANTS),$(eval $(call mvp_monitor,$(BUILD)/variants/$(t)/$(v),$(t),-D$(call variant_macro,$(v)),,$(MVP_SCENARIO_H),,,$(call boundary_identity,two-guests,$(v))))))
$(foreach t,$(TOOLCHAINS),$(eval $(call mvp_monitor,$(TE_POC_DIR_$(t)),$(t),$(TE_POC_FLAGS),,$(TE_POC_SCENARIO_H),,,$(call boundary_identity,te-poc,te-poc))))
$(foreach t,$(VARIANT_TOOLCHAINS),$(foreach v,$(TE_POC_VARIANTS),$(eval $(call mvp_monitor,$(BUILD)/variants/$(t)/$(v),$(t),$(TE_POC_FLAGS) -D$(call variant_macro,$(v)),,$(TE_POC_SCENARIO_H),$(TE_POC_VARIANT_OBJECTS_$(v)),,$(call boundary_identity,te-poc,$(v))))))
# beryllium-cheri: the CHERI Linux guest's te-poc variant cheri-fault-hs
# (planning/cheri-enforcement-plan.md, section 6, C3), whose switch leaves
# cause 28, the CHERI fault, out of src/mvp.h's and src/mvp-trap.S's
# hedeleg values, so that the guest's own CHERI fault reaches HS. Its
# monitor is te-poc's with the SBI core, which checks the armed hedeleg,
# and its own mvp-trap.o built with the switch: it links as for a
# toolchain of its own, TOOLCHAIN-cheri-fault-hs, whose compiler is
# TOOLCHAIN's and whose objects are TOOLCHAIN's but for that mvp-trap.o.
# It runs in QEMU only, in tools/cheri-check.sh's part 1.
ifeq ($(MVP_MONITOR):$(MVP_GUEST_FLAVOUR),cheri:cheri-linux)
TE_POC_VARIANTS += cheri-fault-hs
$(foreach t,$(VARIANT_TOOLCHAINS),$(eval MVP_VARIANT_BOOT_ELF_$(t)_cheri-fault-hs := $(BUILD)/variants/$(t)/cheri-fault-hs/be-mvp-boot.elf))
$(foreach t,$(VARIANT_TOOLCHAINS),$(eval MVP_VARIANT_BOOT_IMG_$(t)_cheri-fault-hs := $(BUILD)/variants/$(t)/cheri-fault-hs/be-mvp-boot.img))
$(foreach t,$(VARIANT_TOOLCHAINS),$(eval CC_$(t)-cheri-fault-hs := $(CC_$(t))) \
	$(eval LD_$(t)-cheri-fault-hs := $(LD_$(t))) \
	$(eval OBJECTS_$(t)-cheri-fault-hs := $(patsubst \
	$(BUILD)/$(t)/obj/mvp/mvp-trap.o,$(BUILD)/variants/$(t)/cheri-fault-hs/obj/mvp/mvp-trap.o,$(OBJECTS_$(t)))))
$(foreach t,$(VARIANT_TOOLCHAINS),$(eval $(call mvp_monitor,$(BUILD)/variants/$(t)/cheri-fault-hs,$(t)-cheri-fault-hs,$(TE_POC_FLAGS) -D$(call variant_macro,cheri-fault-hs),,$(TE_POC_SCENARIO_H),mvp-sbi.c)))
$(BUILD)/variants/%/cheri-fault-hs/obj/mvp/mvp-trap.o: \
		$(MVP_DIR)/src/mvp-trap.S $(MVP_DIR)/src/mvp-layout.h $(PORT_STAMP)
	mkdir -p $(@D)
	$(CC_$*) $(TARGET_FLAGS) -D$(call variant_macro,cheri-fault-hs) -c $< -o $@
endif

# ------------------------------------------------------------ boot image
# $(1) output directory, $(2) toolchain, $(3) text_offset, $(4) monitor flat
# image, $(5) kernel Image, $(6) G0's DTB, $(7) G1's DTB, $(8) shim flags
define mvp_boot
$(1)/mvp-shim.o: $(MVP_DIR)/shim/mvp-shim.S $(4)
	mkdir -p $$(@D)
	$$(AS_$(2)) $$(SHIM_AS_FLAGS) -DBE_B3_TEXT_OFFSET=$(3) $(8) \
		-DBE_B3_PAYLOAD='"$(4)"' -c $$< -o $$@

$(1)/mvp-guest-payload.o: $(MVP_DIR)/src/mvp-guest-payload.S $(5) $(6) $(7)
	mkdir -p $$(@D)
	$$(AS_$(2)) $$(SHIM_AS_FLAGS) -DBE_MVP_GUEST_KERNEL='"$(5)"' \
		-DBE_MVP_GUEST_DTB0='"$(6)"' -DBE_MVP_GUEST_DTB1='"$(7)"' \
		-c $$< -o $$@

$(1)/be-mvp-boot.elf: $(1)/mvp-shim.o $(1)/mvp-guest-payload.o \
		$(MVP_DIR)/src/mvp-boot.lds
	$$(SHIM_LD_$(2)) $$(BOOT_LD_FLAGS) \
		--defsym=BE_B3_LINK_BASE=$$(BOOT_LINK_BASE) \
		-Map=$$(@D)/be-mvp-boot.map $(1)/mvp-shim.o \
		$(1)/mvp-guest-payload.o -o $$@
	$$(OBJDUMP) -d $$@ > $$(@D)/be-mvp-boot.dis

$(1)/be-mvp-boot-pic.elf: $(1)/mvp-shim.o $(1)/mvp-guest-payload.o \
		$(MVP_DIR)/src/mvp-boot.lds
	$$(SHIM_LD_$(2)) $$(BOOT_LD_FLAGS) \
		--defsym=BE_B3_LINK_BASE=$$(BOOT_PIC_BASE) $(1)/mvp-shim.o \
		$(1)/mvp-guest-payload.o -o $$@

# The file every loader stages: the same bytes from both links.
$(1)/be-mvp-boot.img: $(1)/be-mvp-boot.elf $(1)/be-mvp-boot-pic.elf
	$$(OBJCOPY) -O binary $$< $$@
	$$(OBJCOPY) -O binary $(1)/be-mvp-boot-pic.elf \
		$(1)/be-mvp-boot-pic.img
	cmp $$@ $(1)/be-mvp-boot-pic.img
	cd $$(@D) && sha256sum be-mvp-boot.img be-mvp-boot.elf > \
		be-mvp-boot.sha256

# Its QEMU-only copy for the U-Boot rehearsal: header bytes 8 to 15,
# text_offset, BOOT_QEMU_TEXT_OFFSET little-endian, and no other byte
# changed, which the two cmp show.
$(1)/be-mvp-boot-qemu.img: $(1)/be-mvp-boot.img $(MVP_DIR)/src/mvp-layout.h
	cp -- $$< $$@
	$$(PYTHON) -B -c 'import struct, sys; image = open(sys.argv[1], "r+b"); image.seek(8); image.write(struct.pack("<Q", int(sys.argv[2], 0))); image.close()' \
		$$@ $$(BOOT_QEMU_TEXT_OFFSET)
	cmp -n 8 -- $$< $$@
	cmp -i 16:16 -- $$< $$@
endef

$(foreach t,$(TOOLCHAINS),$(eval $(call mvp_boot,$(BUILD)/$(t),$(t),$(BOOT_TEXT_OFFSET),$(MVP_BIN_$(t)),$(MVP_GUEST_IMAGE),$(MVP_GUEST_DTB_G0),$(MVP_GUEST_DTB_G1),$(call boundary_shim,two-guests,two-guests))))
$(foreach t,$(VARIANT_TOOLCHAINS),$(foreach v,$(MVP_VARIANTS),$(eval $(call mvp_boot,$(BUILD)/variants/$(t)/$(v),$(t),$(BOOT_TEXT_OFFSET),$(call \
	variant_bin,$(t),$(v)),$(call variant_kernel,$(v)),$(call variant_dtb0,$(v)),$(call variant_dtb1,$(v)),$(call variant_shim,$(v))))))
$(foreach t,$(TOOLCHAINS),$(eval $(call mvp_boot,$(TE_POC_DIR_$(t)),$(t),$(BOOT_TEXT_OFFSET),$(TE_POC_BIN_$(t)),$(MVP_GUEST_IMAGE),$(MVP_GUEST_DTB_G0_TE_POC),$(MVP_GUEST_DTB_G1_TE_POC),$(call boundary_shim,te-poc,te-poc))))
$(foreach t,$(VARIANT_TOOLCHAINS),$(foreach v,$(TE_POC_VARIANTS),$(eval $(call mvp_boot,$(BUILD)/variants/$(t)/$(v),$(t),$(BOOT_TEXT_OFFSET),$(BUILD)/variants/$(t)/$(v)/be-mvp.bin,$(MVP_GUEST_IMAGE),$(MVP_GUEST_DTB_G0_TE_POC),$(MVP_GUEST_DTB_G1_TE_POC),$(call boundary_shim,te-poc,$(v))))))
# beryllium-cheri: the CHERI Linux guest's te-poc variant cap-store
# (planning/cheri-enforcement-plan.md, CE-4; section 6, B3 and B4):
# te-poc's monitor with its own launch registers, and G0's DTB cap-store's
# (rdinit=/init-cap-store, TE_POC_DTB0_cap-store), whose init loads the
# capability-store module, which stores a tagged capability into the
# channel page. Its boot image runs twice in QEMU, in tools/cheri-check.sh's
# part 1: with Zcheripte, against cap-store.json, and without it, the
# control, against cap-store-control.json, whose reference is that image's.
ifeq ($(MVP_MONITOR):$(MVP_GUEST_FLAVOUR),cheri:cheri-linux)
TE_POC_VARIANTS += cap-store
TE_POC_DTB0_cap-store := $(MVP_GUEST_DTB_G0_CAP_STORE)
$(foreach t,$(VARIANT_TOOLCHAINS),$(eval MVP_VARIANT_BOOT_ELF_$(t)_cap-store := $(BUILD)/variants/$(t)/cap-store/be-mvp-boot.elf))
$(foreach t,$(VARIANT_TOOLCHAINS),$(eval MVP_VARIANT_BOOT_IMG_$(t)_cap-store := $(BUILD)/variants/$(t)/cap-store/be-mvp-boot.img))
$(foreach t,$(VARIANT_TOOLCHAINS),$(eval $(call mvp_monitor,$(BUILD)/variants/$(t)/cap-store,$(t),$(TE_POC_FLAGS) -D$(call variant_macro,cap-store),,$(TE_POC_SCENARIO_H),)))
$(foreach t,$(VARIANT_TOOLCHAINS),$(eval $(call mvp_boot,$(BUILD)/variants/$(t)/cap-store,$(t),$(BOOT_TEXT_OFFSET),$(BUILD)/variants/$(t)/cap-store/be-mvp.bin,$(MVP_GUEST_IMAGE),$(TE_POC_DTB0_cap-store),$(MVP_GUEST_DTB_G1_TE_POC),)))
endif
# A te-poc variant's G0 DTB: te-poc's, or the variant's own. $(1) variant
te_poc_dtb0 = $(or $(TE_POC_DTB0_$(1)),$(MVP_GUEST_DTB_G0_TE_POC))

# --- anchor images (M2-2)
# The anchor images (planning/mvp-m2-plan.md, M2-2): anchor's monitor,
# with its header (the sealed pages, the secret, the expected measurement,
# and the configuration identity), and its boot image, with anchor's DTBs,
# for each toolchain in $(BUILD)/TOOLCHAIN/anchor; and the runtime
# negative variants of the pages and the measurement, each its own monitor
# beside the toolchain's other variants: secret-shared and
# response-writable, whose page builder (src/mvp-gstage.c) also maps the
# secret page into the host's root or writes W and D into the host's
# response leaf, which the page check refuses (BE_MVP:FAIL gstage), and
# wrong-measurement, whose expected measurement differs in one bit
# (BE_MVP:FAIL measurement); and no-grant-check (M2-3), whose hart 0
# decides each management request without the sealed grants
# (src/mvp-runtime.c), so that it delivers every well-formed one, under a
# run budget of 2^27 ticks (src/mvp.h; BE_MVP:FAIL run-timeout). Each
# takes BE_MVP_MGMT_HOLD (RELEASE.md's S-06), as every image whose run
# accepts a management call does: its monitor rebuilds src/mvp-sbi.c with
# it (mvp_monitor).
ANCHOR_DTB0 := $(MVP_GUEST_DTB_G0_ANCHOR)
ANCHOR_DTB1 := $(MVP_GUEST_DTB_G1_ANCHOR)
ANCHOR_PINS := $(MVP_GUEST_PINS)
ANCHOR_FLAGS := -iquote $(ANCHOR_GEN) -DBE_MVP_MGMT_HOLD
ANCHOR_IMAGE_VARIANTS := $(ANCHOR_VARIANTS)
$(foreach t,$(TOOLCHAINS),$(eval ANCHOR_DIR_$(t) := $(BUILD)/$(t)/anchor))
$(foreach t,$(TOOLCHAINS),$(eval ANCHOR_ELF_$(t) := $(ANCHOR_DIR_$(t))/be-mvp.elf))
$(foreach t,$(TOOLCHAINS),$(eval ANCHOR_BIN_$(t) := $(ANCHOR_DIR_$(t))/be-mvp.bin))
$(foreach t,$(TOOLCHAINS),$(eval ANCHOR_BOOT_ELF_$(t) := $(ANCHOR_DIR_$(t))/be-mvp-boot.elf))
$(foreach t,$(TOOLCHAINS),$(eval ANCHOR_BOOT_IMG_$(t) := $(ANCHOR_DIR_$(t))/be-mvp-boot.img))
$(foreach t,$(VARIANT_TOOLCHAINS),$(foreach v,$(ANCHOR_IMAGE_VARIANTS),$(eval MVP_VARIANT_BOOT_ELF_$(t)_$(v) := $(BUILD)/variants/$(t)/$(v)/be-mvp-boot.elf)))
$(foreach t,$(VARIANT_TOOLCHAINS),$(foreach v,$(ANCHOR_IMAGE_VARIANTS),$(eval MVP_VARIANT_BOOT_IMG_$(t)_$(v) := $(BUILD)/variants/$(t)/$(v)/be-mvp-boot.img)))
$(foreach t,$(TOOLCHAINS),$(eval $(call mvp_monitor,$(ANCHOR_DIR_$(t)),$(t),$(ANCHOR_FLAGS),,$(ANCHOR_SCENARIO_H),,,$(call boundary_identity,anchor,anchor))))
$(foreach t,$(VARIANT_TOOLCHAINS),$(foreach v,$(ANCHOR_IMAGE_VARIANTS),$(eval $(call mvp_monitor,$(BUILD)/variants/$(t)/$(v),$(t),$(ANCHOR_FLAGS) -D$(call variant_macro,$(v))$(if $(BREACH_DOMAIN_$(v)), $(call breach_flags,$(v))),$(call breach_objects,$(t),$(v)),$(ANCHOR_SCENARIO_H),$(ANCHOR_VARIANT_OBJECTS_$(v)),,$(call boundary_identity,anchor,$(v))))))
$(foreach t,$(TOOLCHAINS),$(eval $(call mvp_boot,$(ANCHOR_DIR_$(t)),$(t),$(BOOT_TEXT_OFFSET),$(ANCHOR_BIN_$(t)),$(MVP_GUEST_IMAGE),$(ANCHOR_DTB0),$(ANCHOR_DTB1),$(call boundary_shim,anchor,anchor))))
$(foreach t,$(VARIANT_TOOLCHAINS),$(foreach v,$(ANCHOR_IMAGE_VARIANTS),$(eval $(call mvp_boot,$(BUILD)/variants/$(t)/$(v),$(t),$(BOOT_TEXT_OFFSET),$(BUILD)/variants/$(t)/$(v)/be-mvp.bin,$(MVP_GUEST_IMAGE),$(ANCHOR_DTB0),$(ANCHOR_DTB1),$(call boundary_shim,anchor,$(v))))))
ANCHOR_IMAGES = $(foreach t,$(IMAGE_TOOLCHAINS),$(ANCHOR_ELF_$(t)) \
	$(ANCHOR_BIN_$(t)) $(ANCHOR_BOOT_ELF_$(t)) $(ANCHOR_BOOT_IMG_$(t)))
# The image checker's anchor profile: anchor's DTBs, expectation, and
# authority report (the linked pages, the configuration identity, and
# where the secret and the measurement lie). $(1) toolchain
ANCHOR_CHECK_ARGS = --pins $(ANCHOR_PINS) --kernel $(MVP_GUEST_IMAGE) \
	--dtb0 $(ANCHOR_DTB0) --dtb1 $(ANCHOR_DTB1) \
	--expect $(ANCHOR_EXPECT_DIR)/anchor.json --report $(ANCHOR_REPORT)
anchor_spec = $(1):$(ANCHOR_ELF_$(1)):$(ANCHOR_BIN_$(1)):$(ANCHOR_BOOT_ELF_$(1)):$(ANCHOR_BOOT_IMG_$(1))
anchor_variant_specs = $(foreach v,$(ANCHOR_IMAGE_VARIANTS) $(MVP_FLIP_VARIANTS),--variant $(v):$(BUILD)/variants/$(1)/$(v)/be-mvp.elf:$(BUILD)/variants/$(1)/$(v)/be-mvp.bin:$(MVP_VARIANT_BOOT_ELF_$(1)_$(v)):$(MVP_VARIANT_BOOT_IMG_$(1)_$(v)))

# M9's self-report-flip (planning/mvp-m9-plan.md, D-4), built while the
# image logs R2 (Q4): the toolchain's anchor monitor ELF, flat image, boot
# ELF, and boot image, each with bit 0 of be_mvp_log_canary flipped after
# the link, found through the monitor ELF's symbol table
# (tools/flip-canary.py), the link map copied, and the variant's metadata
# (self-report-flip.json: the mutated image's SHA-256 beside the nominal
# one); the reference stays the nominal build's. $(1) toolchain
MVP_FLIP_VARIANTS := self-report-flip
flip_dir = $(BUILD)/variants/$(1)/self-report-flip
$(foreach t,$(VARIANT_TOOLCHAINS),$(eval MVP_VARIANT_BOOT_ELF_$(t)_self-report-flip := $(call flip_dir,$(t))/be-mvp-boot.elf))
$(foreach t,$(VARIANT_TOOLCHAINS),$(eval MVP_VARIANT_BOOT_IMG_$(t)_self-report-flip := $(call flip_dir,$(t))/be-mvp-boot.img))
define mvp_flip
$(call flip_dir,$(1))/self-report-flip.json: $(ANCHOR_ELF_$(1)) \
		$(ANCHOR_BIN_$(1)) $(ANCHOR_BOOT_ELF_$(1)) $(ANCHOR_BOOT_IMG_$(1)) \
		$(MVP_DIR)/tools/flip-canary.py
	rm -rf -- $$(@D)
	$$(PYTHON) -B $(MVP_DIR)/tools/flip-canary.py \
		--symbol be_mvp_log_canary --bit 0 --elf $(ANCHOR_ELF_$(1)) \
		--map $(ANCHOR_DIR_$(1))/be-mvp.map --bin $(ANCHOR_BIN_$(1)) \
		--boot-elf $(ANCHOR_BOOT_ELF_$(1)) \
		--boot-img $(ANCHOR_BOOT_IMG_$(1)) --base $(MVP_BASE) \
		--staging $(BOOT_LINK_BASE) \
		--monitor-offset $(BOOT_MONITOR_OFFSET) --out $$(@D)
$(call flip_dir,$(1))/be-mvp-boot.elf $(call flip_dir,$(1))/be-mvp-boot.img \
$(call flip_dir,$(1))/be-mvp.elf $(call flip_dir,$(1))/be-mvp.bin: \
		$(call flip_dir,$(1))/self-report-flip.json ;
endef
$(foreach t,$(VARIANT_TOOLCHAINS),$(eval $(call mvp_flip,$(t))))

# --- shell images (M7-4)
# Each scenario's console variant, SCENARIO-shell, a `shell` image
# (planning/mvp-m7-plan.md, Q4 and D-11): its monitor the scenario's, built
# with BE_MVP_VARIANT_<SCENARIO>_SHELL, under which the scenario's MVP core
# profile (mvp-config.c) grants console input to each domain the variant
# runs a shell in, and its boot image with the shell DTBs
# (rdinit=/init-shell; anchor's protected domain keeps its own DTB and has
# no grant, Q27), for each toolchain in
# $(BUILD)/variants/TOOLCHAIN/SCENARIO-shell. tests/session-typist.py types
# each one's session (tools.mk, sessions).
MVP_SHELL_SCENARIOS := two-guests te-poc anchor
MVP_SHELL_FLAGS_two-guests :=
MVP_SHELL_FLAGS_te-poc := $(TE_POC_FLAGS)
MVP_SHELL_FLAGS_anchor := $(ANCHOR_FLAGS)
MVP_SHELL_H_two-guests := $(MVP_SCENARIO_H)
MVP_SHELL_H_te-poc := $(TE_POC_SCENARIO_H)
MVP_SHELL_H_anchor := $(ANCHOR_SCENARIO_H)
MVP_SHELL_DTB0_two-guests := $(MVP_GUEST_DTB_G0_SHELL)
MVP_SHELL_DTB1_two-guests := $(MVP_GUEST_DTB_G1_SHELL)
MVP_SHELL_DTB0_te-poc := $(MVP_GUEST_DTB_G0_TE_POC_SHELL)
MVP_SHELL_DTB1_te-poc := $(MVP_GUEST_DTB_G1_TE_POC_SHELL)
MVP_SHELL_DTB0_anchor := $(MVP_GUEST_DTB_G0_ANCHOR_SHELL)
MVP_SHELL_DTB1_anchor := $(MVP_GUEST_DTB_G1_ANCHOR)
# $(1) toolchain, $(2) scenario
shell_dir = $(BUILD)/variants/$(1)/$(2)-shell
shell_spec = $(call shell_dir,$(1),$(2))/be-mvp.elf:$(call \
	shell_dir,$(1),$(2))/be-mvp.bin:$(call \
	shell_dir,$(1),$(2))/be-mvp-boot.elf:$(call \
	shell_dir,$(1),$(2))/be-mvp-boot.img
$(foreach t,$(VARIANT_TOOLCHAINS),$(foreach s,$(MVP_SHELL_SCENARIOS),$(eval $(call mvp_monitor,$(call shell_dir,$(t),$(s)),$(t),$(MVP_SHELL_FLAGS_$(s)) -D$(call variant_macro,$(s)-shell),,$(MVP_SHELL_H_$(s)),,,$(call boundary_identity,$(s),$(s)-shell)))))
$(foreach t,$(VARIANT_TOOLCHAINS),$(foreach s,$(MVP_SHELL_SCENARIOS),$(eval $(call mvp_boot,$(call shell_dir,$(t),$(s)),$(t),$(BOOT_TEXT_OFFSET),$(call shell_dir,$(t),$(s))/be-mvp.bin,$(MVP_GUEST_IMAGE),$(MVP_SHELL_DTB0_$(s)),$(MVP_SHELL_DTB1_$(s)),$(call boundary_shim,$(s),$(s)-shell)))))
MVP_SHELL_IMAGES = $(foreach t,$(VARIANT_TOOLCHAINS),$(foreach \
	s,$(MVP_SHELL_SCENARIOS),$(call shell_dir,$(t),$(s))/be-mvp-boot.elf \
	$(call shell_dir,$(t),$(s))/be-mvp-boot.img))

# --- off copies (M11-7)
# Each scenario's image built without the boundary whatever MVP_BOUNDARY
# says (planning/mvp-m11-plan.md, D-12), for the rows that run without a
# physical boundary (rva23, plic, no-sstc, firmware-version) and for
# shim-rule's monitor: $(BUILD)/variants/TOOLCHAIN/SCENARIO-off, each the
# scenario's monitor and boot image with no other change. Each is its
# scenario's variant of the same name (scenario.json's off_copy_of), with
# its own expectation and reference.
# ring-full-off is ring-full's monitor so built (D-12's unconfined path of
# ring-full: each VS-domain hart prints its own failure).
MVP_OFF_COPIES := two-guests-off te-poc-off anchor-off ring-full-off \
	$(MVP_BREACH_OFF)
OFF_FLAGS_two-guests-off :=
OFF_FLAGS_te-poc-off := $(TE_POC_FLAGS)
OFF_FLAGS_anchor-off := $(ANCHOR_FLAGS)
OFF_FLAGS_ring-full-off := -D$(call variant_macro,ring-full)
OFF_H_two-guests-off := $(MVP_SCENARIO_H)
OFF_H_te-poc-off := $(TE_POC_SCENARIO_H)
OFF_H_anchor-off := $(ANCHOR_SCENARIO_H)
OFF_H_ring-full-off := $(MVP_SCENARIO_H)
OFF_SCENARIO_two-guests-off := two-guests
OFF_SCENARIO_te-poc-off := te-poc
OFF_SCENARIO_anchor-off := anchor
OFF_SCENARIO_ring-full-off := two-guests
OFF_DTB0_two-guests-off := $(MVP_GUEST_DTB_G0)
OFF_DTB1_two-guests-off := $(MVP_GUEST_DTB_G1)
OFF_DTB0_ring-full-off := $(MVP_GUEST_DTB_G0)
OFF_DTB1_ring-full-off := $(MVP_GUEST_DTB_G1)
OFF_DTB0_te-poc-off := $(MVP_GUEST_DTB_G0_TE_POC)
OFF_DTB1_te-poc-off := $(MVP_GUEST_DTB_G1_TE_POC)
OFF_DTB0_anchor-off := $(ANCHOR_DTB0)
OFF_DTB1_anchor-off := $(ANCHOR_DTB1)
# A breach image's discrimination build (D-10): its monitor without the
# boundary, its hook running the attempts that have a witness alone.
$(foreach o,$(MVP_BREACH_OFF),$(eval OFF_FLAGS_$(o) := $(ANCHOR_FLAGS) \
	-D$(call variant_macro,$(o:-off=)) $(call breach_flags,$(o))) \
	$(eval OFF_H_$(o) := $(ANCHOR_SCENARIO_H)) \
	$(eval OFF_SCENARIO_$(o) := anchor) \
	$(eval OFF_DTB0_$(o) := $(ANCHOR_DTB0)) \
	$(eval OFF_DTB1_$(o) := $(ANCHOR_DTB1)))
off_dir = $(BUILD)/variants/$(1)/$(2)
$(foreach t,$(VARIANT_TOOLCHAINS),$(foreach o,$(MVP_OFF_COPIES),$(eval $(call mvp_monitor,$(call off_dir,$(t),$(o)),$(t),$(OFF_FLAGS_$(o)),$(call breach_objects,$(t),$(o)),$(OFF_H_$(o)),))))
$(foreach t,$(VARIANT_TOOLCHAINS),$(foreach o,$(MVP_OFF_COPIES),$(eval $(call mvp_boot,$(call off_dir,$(t),$(o)),$(t),$(BOOT_TEXT_OFFSET),$(call off_dir,$(t),$(o))/be-mvp.bin,$(MVP_GUEST_IMAGE),$(OFF_DTB0_$(o)),$(OFF_DTB1_$(o)),))))
MVP_OFF_IMAGES = $(foreach t,$(VARIANT_TOOLCHAINS),$(foreach \
	o,$(MVP_OFF_COPIES),$(call off_dir,$(t),$(o))/be-mvp-boot.elf \
	$(call off_dir,$(t),$(o))/be-mvp-boot.img))
# An off copy as tests/check-image.py's variant with its own monitor
# (NAME:ELF:BIN:BOOT_ELF:BOOT_IMG). $(1) toolchain, $(2) off copy
off_spec = --variant $(2):$(call off_dir,$(1),$(2))/be-mvp.elf:$(call \
	off_dir,$(1),$(2))/be-mvp.bin:$(call off_dir,$(1),$(2))/be-mvp-boot.elf:$(call \
	off_dir,$(1),$(2))/be-mvp-boot.img

# --- io-service (M15)
# io-service's monitor (planning/mvp-m15-design.md, 4.2 to 4.10, and
# section 8, item 3), for each toolchain, once the scenario is built
# (MVP_SCENARIOS): BE_MVP_IO_SERVICE, its scenario's header and the derived
# state of I32 beside it (mvp-unit-state.h), the handoff (mvp-unit.o) and
# the owner's hart's exits (mvp-unit-exit.o), and its own root builder
# (mvp-gstage.c) and trap assembly (mvp-trap.S) rebuilt with the define;
# and its boot image, with its VS domains' trees (guest.mk). It has no
# image variant: its seeded defects are its policy's, which the generator
# refuses before any header (scenarios/io-service/negatives/). It takes
# BE_MVP_MGMT_HOLD, as anchor's images do.
ifneq ($(filter io-service,$(MVP_SCENARIOS)),)
IO_SERVICE_GEN := $(MVP_SCENARIO_GEN_io-service)
IO_SERVICE_SCENARIO_H := $(IO_SERVICE_GEN)/mvp-scenario.h
IO_SERVICE_EXPECT := $(IO_SERVICE_GEN)/expect/SCENARIO.txt
IO_SERVICE_EXPECT_DIR := $(IO_SERVICE_GEN)/expect
IO_SERVICE_REPORT := $(IO_SERVICE_GEN)/authority-report.json
IO_SERVICE_FLAGS := -iquote $(IO_SERVICE_GEN) -DBE_MVP_IO_SERVICE \
	-DBE_MVP_MGMT_HOLD
IO_SERVICE_DTB0 := $(MVP_GUEST_DTB_G0_IO_SERVICE)
IO_SERVICE_DTB1 := $(MVP_GUEST_DTB_G1_IO_SERVICE)
$(foreach t,$(TOOLCHAINS),$(eval IO_SERVICE_DIR_$(t) := $(BUILD)/$(t)/io-service))
$(foreach t,$(TOOLCHAINS),$(eval IO_SERVICE_ELF_$(t) := $(IO_SERVICE_DIR_$(t))/be-mvp.elf))
$(foreach t,$(TOOLCHAINS),$(eval IO_SERVICE_BIN_$(t) := $(IO_SERVICE_DIR_$(t))/be-mvp.bin))
$(foreach t,$(TOOLCHAINS),$(eval IO_SERVICE_BOOT_ELF_$(t) := $(IO_SERVICE_DIR_$(t))/be-mvp-boot.elf))
$(foreach t,$(TOOLCHAINS),$(eval IO_SERVICE_BOOT_IMG_$(t) := $(IO_SERVICE_DIR_$(t))/be-mvp-boot.img))
$(foreach t,$(TOOLCHAINS),$(foreach c,mvp-unit.c mvp-unit-exit.c,$(eval $(call mvp_monitor_object,$(IO_SERVICE_DIR_$(t)),$(t),$(IO_SERVICE_FLAGS),$(c),$(IO_SERVICE_SCENARIO_H)))))
$(foreach t,$(TOOLCHAINS),$(eval $(call mvp_monitor,$(IO_SERVICE_DIR_$(t)),$(t),$(IO_SERVICE_FLAGS),$(IO_SERVICE_DIR_$(t))/obj/mvp/mvp-unit.o $(IO_SERVICE_DIR_$(t))/obj/mvp/mvp-unit-exit.o,$(IO_SERVICE_SCENARIO_H),mvp-gstage.c,mvp-trap.S,$(call boundary_identity,io-service,io-service))))
$(foreach t,$(TOOLCHAINS),$(eval $(call mvp_boot,$(IO_SERVICE_DIR_$(t)),$(t),$(BOOT_TEXT_OFFSET),$(IO_SERVICE_BIN_$(t)),$(MVP_GUEST_IMAGE),$(IO_SERVICE_DTB0),$(IO_SERVICE_DTB1),$(call boundary_shim,io-service,io-service))))
IO_SERVICE_IMAGES = $(foreach t,$(IMAGE_TOOLCHAINS),$(IO_SERVICE_ELF_$(t)) \
	$(IO_SERVICE_BIN_$(t)) $(IO_SERVICE_BOOT_ELF_$(t)) \
	$(IO_SERVICE_BOOT_IMG_$(t)))
endif

# --- remap (M16)
# remap's monitor (planning/mvp-m16-design.md, 4.1 to 4.10, and section
# 6), for each toolchain, once the scenario is built (MVP_SCENARIOS):
# BE_MVP_REMAP and its scenario's header, the protocol's own header beside
# the runtime's (src/mvp-remap.h, which MVP_RUNTIME_HEADERS does not name),
# and its trap assembly rebuilt with the define; and its boot image, with
# its VS domains' trees (guest.mk). Its test rows' images are built after
# io-service's test rows (remap-tests).
ifneq ($(filter remap,$(MVP_SCENARIOS)),)
REMAP_GEN := $(MVP_SCENARIO_GEN_remap)
REMAP_SCENARIO_H := $(REMAP_GEN)/mvp-scenario.h
REMAP_EXPECT := $(REMAP_GEN)/expect/SCENARIO.txt
REMAP_EXPECT_DIR := $(REMAP_GEN)/expect
REMAP_REPORT := $(REMAP_GEN)/authority-report.json
$(foreach t,$(TOOLCHAINS),$(eval REMAP_DIR_$(t) := $(BUILD)/$(t)/remap))
$(foreach t,$(TOOLCHAINS),$(foreach f,ELF:be-mvp.elf BIN:be-mvp.bin \
	BOOT_ELF:be-mvp-boot.elf BOOT_IMG:be-mvp-boot.img,$(eval REMAP_$(word \
	1,$(subst :, ,$(f)))_$(t) := $(REMAP_DIR_$(t))/$(word 2,$(subst :, ,$(f))))))
$(foreach t,$(TOOLCHAINS),$(eval $(call mvp_monitor,$(REMAP_DIR_$(t)),$(t),-iquote $(REMAP_GEN) -DBE_MVP_REMAP,,$(REMAP_SCENARIO_H),,mvp-trap.S,$(call boundary_identity,remap,remap))))
$(foreach t,$(TOOLCHAINS),$(foreach o,$(MVP_RUNTIME_C:.c=) mvp-trap mvp-hartentry,$(eval $(REMAP_DIR_$(t))/obj/mvp/$(o).o: $(MVP_SCENARIO_LAYOUT_remap))))
$(foreach t,$(TOOLCHAINS),$(eval $(call mvp_boot,$(REMAP_DIR_$(t)),$(t),$(BOOT_TEXT_OFFSET),$(REMAP_BIN_$(t)),$(MVP_GUEST_IMAGE),$(MVP_GUEST_DTB_G0_REMAP),$(MVP_GUEST_DTB_G1_REMAP),$(call boundary_shim,remap,remap))))
REMAP_IMAGES = $(foreach t,$(IMAGE_TOOLCHAINS),$(foreach \
	f,ELF BIN BOOT_ELF BOOT_IMG,$(REMAP_$(f)_$(t))))
endif

# --- restart (M18)
# restart's monitor (planning/mvp-m18-design.md, 4.1 to 4.4, and section
# 6), for each toolchain, once the scenario is built (MVP_SCENARIOS):
# BE_MVP_RESTART and its scenario's header, the restart's own header beside
# the runtime's (src/mvp-restart.h, which MVP_RUNTIME_HEADERS does not
# name), every shared object whose preprocessed text the define changes
# (RESTART_SHARED_C; mvp-input.c and mvp-log.c compile to the same bytes
# either way today, and are rebuilt all the same) and its trap assembly
# rebuilt with the define, and a VS-domain copy of SHA-256: the
# toolchain's mvp-sha256.o with each allocated section's name prefixed
# with .mvp.vs and each global name with be_mvp_vs_, so that
# src/mvp-monitor.lds places it in the VS-domain text and constants (the
# core's catch-all of .rodata would take the copy's constants under their
# own names) and the hart 0 copy keeps its names. Then its boot image, with
# its VS domains' trees (guest.mk), and its off copy, restart-off (the
# boundary off; its variant in scenario.json), whose monitor rebuilds the
# same shared objects and so is made here, not by MVP_OFF_COPIES' rules.
# Each takes BE_MVP_MGMT_HOLD, as anchor's images do.
ifneq ($(filter restart,$(MVP_SCENARIOS)),)
RESTART_GEN := $(MVP_SCENARIO_GEN_restart)
RESTART_SCENARIO_H := $(RESTART_GEN)/mvp-scenario.h
RESTART_EXPECT := $(RESTART_GEN)/expect/SCENARIO.txt
RESTART_EXPECT_DIR := $(RESTART_GEN)/expect
RESTART_REPORT := $(RESTART_GEN)/authority-report.json
RESTART_FLAGS := -iquote $(RESTART_GEN) -DBE_MVP_RESTART -DBE_MVP_MGMT_HOLD
RESTART_SHARED_C := mvp-sbi.c mvp-ring.c mvp-hart.c mvp-input.c mvp-log.c
RESTART_DTB0 := $(MVP_GUEST_DTB_G0_RESTART)
RESTART_DTB1 := $(MVP_GUEST_DTB_G1_RESTART)
RESTART_VS_SHA256 := --prefix-alloc-sections=.mvp.vs $(foreach \
	f,sha256_init sha256_update sha256_final sha256 hmac_sha256,\
	--redefine-sym be_mvp_$(f)=be_mvp_vs_$(f))
# $(1) the monitor's directory, $(2) toolchain, $(3) its identity header
# when its boundary is on, and, for a test row's image, $(4) its flags,
# $(5) its header, $(6) and $(7) its trees, and $(8) its further objects
# (a hooked row's hook): the VS-domain copy, the monitor, its objects' own
# header, and its boot image.
define restart_monitor
$(1)/obj/mvp/mvp-sha256-vs.o: $(BUILD)/$(2)/obj/mvp/mvp-sha256.o
	mkdir -p $$(@D)
	$$(OBJCOPY) $$(RESTART_VS_SHA256) $$< $$@
$(call mvp_monitor,$(1),$(2),$(or $(4),$(RESTART_FLAGS)),$(1)/obj/mvp/mvp-sha256-vs.o $(8),$(or $(5),$(RESTART_SCENARIO_H)),$(RESTART_SHARED_C),mvp-trap.S,$(3))
$(1)/obj/mvp/mvp-runtime.o $(1)/obj/mvp/mvp-hartmain.o: \
		$(MVP_DIR)/src/mvp-restart.h
$(call mvp_boot,$(1),$(2),$(BOOT_TEXT_OFFSET),$(1)/be-mvp.bin,$(MVP_GUEST_IMAGE),$(or $(6),$(RESTART_DTB0)),$(or $(7),$(RESTART_DTB1)),$(if $(3),$(call boundary_shim,restart,restart)))
endef
$(foreach t,$(TOOLCHAINS),$(eval RESTART_DIR_$(t) := $(BUILD)/$(t)/restart))
$(foreach t,$(TOOLCHAINS),$(foreach f,ELF:be-mvp.elf BIN:be-mvp.bin \
	BOOT_ELF:be-mvp-boot.elf BOOT_IMG:be-mvp-boot.img,$(eval RESTART_$(word \
	1,$(subst :, ,$(f)))_$(t) := $(RESTART_DIR_$(t))/$(word 2,$(subst :, ,$(f))))))
$(foreach t,$(TOOLCHAINS),$(eval $(call restart_monitor,$(RESTART_DIR_$(t)),$(t),$(call boundary_identity,restart,restart))))
RESTART_IMAGES = $(foreach t,$(IMAGE_TOOLCHAINS),$(foreach \
	f,ELF BIN BOOT_ELF BOOT_IMG,$(RESTART_$(f)_$(t))))
image: $(RESTART_IMAGES)
MVP_OFF_COPIES += restart-off
OFF_FLAGS_restart-off := $(RESTART_FLAGS)
OFF_H_restart-off := $(RESTART_SCENARIO_H)
OFF_SCENARIO_restart-off := restart
OFF_DTB0_restart-off := $(RESTART_DTB0)
OFF_DTB1_restart-off := $(RESTART_DTB1)
$(foreach t,$(VARIANT_TOOLCHAINS),$(eval $(call restart_monitor,$(call off_dir,$(t),restart-off),$(t),)))
endif

# ------------------------------------------------ partition descriptor
# M11-5: one descriptor per boundary-on scenario image, generated only from
# scenario.json and mvp-layout.h. The policy authority report is an
# independent checker input, never a generator input.
PARTITION_GEN := $(MVP_DIR)/tools/gen-partition.py
PARTITION_BACKEND := $(MVP_DIR)/tools/partition-backend.py
PARTITION_CHECK := $(MVP_DIR)/tests/check-partition.py
PARTITION_SCENARIOS := two-guests te-poc anchor \
	$(filter io-service remap restart,$(MVP_SCENARIOS))
# M11-7: a run image paired with another (scenarios/pairing.txt) has no
# descriptor of its own; it runs under its pair's. The tree realizes step 2
# (PARTITION_CONTROL_HART, M11-8): hart 0 confines itself into be_control
# after both starts; step 1, `boot` (M11-7: hart 0 stays in be_boot, and no
# OpenSBI domain names it), remains an option of the backend and the
# checker, which the control hart's negative boundary-control-absent uses.
PARTITION_PAIRING := $(MVP_DIR)/scenarios/pairing.txt
PARTITION_PAIRED := $(shell sed -n 's/^\([a-z0-9-]*\) [a-z0-9-]*$$/\1/p' \
	$(PARTITION_PAIRING))
PARTITION_CONTROL_HART := confined
PARTITION_IMAGES_two-guests := $(filter-out $(PARTITION_PAIRED),two-guests \
	payload exit-budget run-timeout ring-full hart-start init-exit rdcycle \
	sbi-time hostile two-guests-shell)
PARTITION_IMAGES_te-poc := te-poc reader-write no-inject te-poc-shell
PARTITION_IMAGES_anchor := $(filter-out $(PARTITION_PAIRED),anchor \
	secret-shared response-writable wrong-measurement no-grant-check \
	self-report-flip anchor-shell $(MVP_BREACH_VARIANTS))
# M15-3c (planning/mvp-m15-design.md, 3.4): io-service's descriptor, with
# its unit's registers in its owner's profile, is generated and checked
# against its platform description beside the others'; its trees, tables,
# and image checks join with its monitor (M15-3d), among
# PARTITION_SCENARIOS once the scenario is built.
PARTITION_IMAGES_io-service := io-service
# M16-3a (planning/mvp-m16-design.md, 6.1): remap's descriptor, with each
# changed VS domain's extent a read-only row of its own hart's profile, is
# generated and checked beside the others'; its trees, tables, and image
# checks join with its monitor, among PARTITION_SCENARIOS.
PARTITION_IMAGES_remap := remap
# M18-3a (planning/mvp-m18-design.md, 4.3 and 4.7): restart's descriptor,
# with VS domain 1's pristine copy a read-only row of its own hart's
# profile and the doorbell among each VS-domain hart's interrupts, is
# generated and checked beside the others'; its trees, tables, and image
# checks join with its monitor, among PARTITION_SCENARIOS, whose records
# read its ELF (partition_elf_restart). Its test scenarios' images run
# under its descriptor, trees, and tables.
PARTITION_IMAGES_restart := restart
PARTITION_DESCRIBED := $(PARTITION_SCENARIOS) \
	$(filter-out $(PARTITION_SCENARIOS),io-service remap restart)
partition_platform_arg = $(if $(MVP_SCENARIO_PLATFORM_$(1)),\
	--platform-description $(MVP_SCENARIO_PLATFORM_$(1)))
$(foreach s,$(PARTITION_DESCRIBED),$(eval \
	PARTITION_DIR_$(s) := $(GEN)/partition/$(s)))
$(foreach s,$(PARTITION_DESCRIBED),$(eval \
	PARTITION_AUTHORITY_$(s) := $(PARTITION_DIR_$(s))/authority-report.json))
$(foreach s,$(PARTITION_DESCRIBED),$(eval PARTITION_OUTPUTS_$(s) := \
	$(PARTITION_AUTHORITY_$(s)) \
	$(foreach i,$(PARTITION_IMAGES_$(s)),$(PARTITION_DIR_$(s))/$(i).json \
	$(PARTITION_DIR_$(s))/$(i)-identity.h)))

define partition_generate
$$(PARTITION_OUTPUTS_$(1)) &: $(MVP_DIR)/scenarios/$(1)/scenario.json \
		$(MVP_DIR)/src/mvp-layout.h $(PARTITION_GEN)
	rm -rf -- $$(PARTITION_DIR_$(1))
	$$(PYTHON) -I -B $(PARTITION_GEN) \
		--scenario $(MVP_DIR)/scenarios/$(1)/scenario.json \
		--layout $(MVP_DIR)/src/mvp-layout.h \
		$(foreach i,$(PARTITION_IMAGES_$(1)),--image $(i)) \
		--out $$(PARTITION_DIR_$(1))
endef
$(foreach s,$(PARTITION_DESCRIBED),$(eval $(call partition_generate,$(s))))
$(foreach s,$(PARTITION_DESCRIBED),$(PARTITION_OUTPUTS_$(s))): \
	$(PARTITION_PAIRING)

.PHONY: partition-descriptors
partition-descriptors: $(foreach s,$(PARTITION_DESCRIBED),\
	$(PARTITION_OUTPUTS_$(s)))

PARTITION_BASE_DIR := $(MVP_DIR)/partition/base
PARTITION_MODES := plain smepmp
PARTITION_BASE_plain := $(PARTITION_BASE_DIR)/k3-like-pmp.dts
PARTITION_BASE_smepmp := $(PARTITION_BASE_DIR)/k3-like-smepmp.dts
PARTITION_WARN_plain := $(PARTITION_BASE_DIR)/k3-like-pmp.warnings.json
PARTITION_WARN_smepmp := $(PARTITION_BASE_DIR)/k3-like-smepmp.warnings.json
# M15-3c: io-service's base trees, from its machine with the IOMMU model and
# the NVMe function (partition-base-check-io, below). $(1) scenario, $(2)
# mode: the base tree, and its warnings, of the scenario's trees.
PARTITION_ROW_plain := k3-like
PARTITION_ROW_smepmp := k3-like-smepmp
PARTITION_BASE_IO_plain := $(PARTITION_BASE_DIR)/k3-like-iommu-pmp.dts
PARTITION_BASE_IO_smepmp := $(PARTITION_BASE_DIR)/k3-like-iommu-smepmp.dts
PARTITION_WARN_IO_plain := $(PARTITION_BASE_DIR)/k3-like-iommu-pmp.warnings.json
PARTITION_WARN_IO_smepmp := $(PARTITION_BASE_DIR)/k3-like-iommu-smepmp.warnings.json
partition_base = $(if $(filter io-service,$(1)),$(PARTITION_BASE_IO_$(2)),\
	$(PARTITION_BASE_$(2)))
partition_warn = $(if $(filter io-service,$(1)),$(PARTITION_WARN_IO_$(2)),\
	$(PARTITION_WARN_$(2)))
partition_dir = $(or $(PARTITION_WIDEN_DIR_$(2)),$(PARTITION_DIR_$(1)))
partition_descriptor = $(call partition_dir,$(1),$(2))/$(2).json
partition_authority = $(call partition_dir,$(1),$(2))/authority-report.json
partition_backend_dir = $(BUILD)/partition/$(1)/$(2)/$(3)
partition_backend_dts = $(call partition_backend_dir,$(1),$(2),$(3))/$(2).dts
partition_backend_dtb = $(call partition_backend_dir,$(1),$(2),$(3))/$(2).dtb
partition_backend_pmp = $(call partition_backend_dir,$(1),$(2),$(3))/$(2)-pmp.json

define partition_backend_rule
$(call partition_backend_dts,$(1),$(2),$(3)) \
$(call partition_backend_dtb,$(1),$(2),$(3)) \
$(call partition_backend_pmp,$(1),$(2),$(3)) &: \
		$(call partition_descriptor,$(1),$(2)) \
		$(call partition_base,$(1),$(3)) $(call partition_warn,$(1),$(3)) \
		$(FIRMWARE_ELF) $(PARTITION_BACKEND) $(MVP_BOUNDARY_STAMP)
	rm -rf -- $(call partition_backend_dir,$(1),$(2),$(3))
	$$(PYTHON) -I -B $(PARTITION_BACKEND) \
		--descriptor $(call partition_descriptor,$(1),$(2)) \
		--base-dts $(call partition_base,$(1),$(3)) \
		--base-warnings $(call partition_warn,$(1),$(3)) \
		--firmware-elf $(FIRMWARE_ELF) \
		--dtc $$(MVP_TOOL_dtc_command) \
		--nm $$(MVP_TOOL_cross_nm_command) \
		--readelf $$(MVP_TOOL_cross_readelf_command) \
		--control-hart $(PARTITION_CONTROL_HART) \
		--out $(call partition_backend_dir,$(1),$(2),$(3))
endef
$(foreach s,$(PARTITION_SCENARIOS),$(foreach i,$(PARTITION_IMAGES_$(s)),\
	$(foreach m,$(PARTITION_MODES),\
	$(eval $(call partition_backend_rule,$(s),$(i),$(m))))))

PARTITION_BACKEND_OUTPUTS := $(foreach s,$(PARTITION_SCENARIOS),\
	$(foreach i,$(PARTITION_IMAGES_$(s)),$(foreach m,$(PARTITION_MODES),\
	$(call partition_backend_pmp,$(s),$(i),$(m)))))
.PHONY: partition-backend
partition-backend: $(PARTITION_BACKEND_OUTPUTS)

# The image whose role extents the independent checker reads.
partition_elf_two-guests = $(if $(filter two-guests,$(2)),\
	$(MVP_ELF_$(1)),$(if $(filter two-guests-shell,$(2)),\
	$(call shell_dir,$(1),two-guests)/be-mvp.elf,\
	$(BUILD)/variants/$(1)/$(2)/be-mvp.elf))
partition_elf_te-poc = $(if $(filter te-poc,$(2)),$(TE_POC_ELF_$(1)),\
	$(if $(filter te-poc-shell,$(2)),\
	$(call shell_dir,$(1),te-poc)/be-mvp.elf,\
	$(BUILD)/variants/$(1)/$(2)/be-mvp.elf))
partition_elf_anchor = $(if $(filter anchor,$(2)),$(ANCHOR_ELF_$(1)),\
	$(if $(filter anchor-shell,$(2)),\
	$(call shell_dir,$(1),anchor)/be-mvp.elf,\
	$(BUILD)/variants/$(1)/$(2)/be-mvp.elf))
partition_elf_io-service = $(IO_SERVICE_ELF_$(1))
partition_elf_remap = $(REMAP_ELF_$(1))
partition_elf_restart = $(RESTART_ELF_$(1))
partition_elf = $(call partition_elf_$(1),$(2),$(3))
PARTITION_IMAGE_ELFS := $(foreach s,$(PARTITION_SCENARIOS),\
	$(foreach i,$(PARTITION_IMAGES_$(s)),$(foreach t,gcc clang,\
	$(call partition_elf,$(s),$(t),$(i)))))
partition_policy_arg = $(if $(filter te-poc,$(1)),--authority-report \
	$(TE_POC_REPORT),$(if $(filter anchor,$(1)),--authority-report \
	$(ANCHOR_REPORT),$(if $(filter io-service,$(1)),--authority-report \
	$(IO_SERVICE_REPORT),$(if $(filter remap,$(1)),--authority-report \
	$(REMAP_REPORT),$(if $(filter restart,$(1)),--authority-report \
	$(MVP_SCENARIO_GEN_restart)/authority-report.json)))))
partition_policy_dep = $(if $(filter te-poc,$(1)),$(TE_POC_REPORT),\
	$(if $(filter anchor,$(1)),$(ANCHOR_REPORT),\
	$(if $(filter io-service,$(1)),$(IO_SERVICE_REPORT),\
	$(if $(filter remap,$(1)),$(REMAP_REPORT),\
	$(if $(filter restart,$(1)),\
	$(MVP_SCENARIO_GEN_restart)/authority-report.json)))))
partition_record = $(RECORDS)/partition/$(1)/$(2)/$(3)/$(4).json

# These are the exact k3-like options of every boundary-on run. The oracle's
# -no-shutdown and QMP chardev, and the serial backend, do not alter the FDT.
# No k3-like row passes -initrd or -append. -kernel is present, so the dump is
# made with a representative boot ELF; a /chosen difference is not ignored.
PARTITION_MACHINE := virt,aia=aplic-imsic,aia-guests=7
PARTITION_CPU := rv64,h=true,sstc=true,svadu=false,svade=true,sv48=off,sv57=off,smstateen=true
PARTITION_BASE_CHECK := $(BUILD)/partition/base-check
.PHONY: partition-base-check
partition-base-check: $(foreach m,$(PARTITION_MODES),\
	$(PARTITION_BASE_$(m)) $(PARTITION_WARN_$(m))) firmware image
	rm -rf -- $(PARTITION_BASE_CHECK)
	mkdir -m 700 -p -- $(PARTITION_BASE_CHECK)
	$(MVP_TOOL_qemu_command) \
		-machine '$(PARTITION_MACHINE),dumpdtb=$(abspath $(PARTITION_BASE_CHECK)/plain.dtb)' \
		-cpu '$(PARTITION_CPU)' -smp 8 -m 8G -bios $(FIRMWARE_BIN) \
		-kernel $(MVP_BOOT_ELF_gcc) -display none -serial none \
		-no-reboot -no-shutdown
	$(MVP_TOOL_qemu_command) \
		-machine '$(PARTITION_MACHINE),dumpdtb=$(abspath $(PARTITION_BASE_CHECK)/smepmp.dtb)' \
		-cpu '$(PARTITION_CPU),smepmp=true' -smp 8 -m 8G \
		-bios $(FIRMWARE_BIN) -kernel $(MVP_BOOT_ELF_gcc) \
		-display none -serial none -no-reboot -no-shutdown
	set -e -o pipefail; $(foreach m,$(PARTITION_MODES),$(PYTHON) -I -B $(PARTITION_BACKEND) \
		--check-base --raw-dtb $(PARTITION_BASE_CHECK)/$(m).dtb \
		--base-dts $(PARTITION_BASE_$(m)) \
		--base-warnings $(PARTITION_WARN_$(m)) \
		--dtc $(MVP_TOOL_dtc_command) \
		--scratch $(PARTITION_BASE_CHECK)/check-$(m);)

# M15-3c (planning/mvp-m15-design.md, 3.4): io-service's base trees, dumped
# from its machine as tools/gen-platform.py argv gives each row's options
# (the system IOMMU model and the NVMe function, on a scratch drive), so
# that its trees and its runs use one machine.
PARTITION_BASE_CHECK_IO := $(BUILD)/partition/base-check-io
.PHONY: partition-base-check-io
partition-base-check-io: $(foreach m,$(PARTITION_MODES),\
	$(PARTITION_BASE_IO_$(m)) $(PARTITION_WARN_IO_$(m))) firmware image
	rm -rf -- $(PARTITION_BASE_CHECK_IO)
	mkdir -m 700 -p -- $(PARTITION_BASE_CHECK_IO)
	truncate -s 1M $(PARTITION_BASE_CHECK_IO)/drive.img
	set -e -o pipefail; $(foreach m,$(PARTITION_MODES),$(MVP_TOOL_qemu_command) \
		$$($(GEN_PLATFORM) argv --machine $(PLATFORM_DIR)/io-service.json \
		--table $(PLATFORM_TABLE) --row $(PARTITION_ROW_$(m)) \
		--disk $(abspath $(PARTITION_BASE_CHECK_IO)/drive.img)) \
		-machine 'dumpdtb=$(abspath $(PARTITION_BASE_CHECK_IO)/$(m).dtb)' \
		-bios $(FIRMWARE_BIN) -kernel $(MVP_BOOT_ELF_gcc) -display none \
		-serial none -no-reboot -no-shutdown; \
		$(PYTHON) -I -B $(PARTITION_BACKEND) --check-base \
		--raw-dtb $(PARTITION_BASE_CHECK_IO)/$(m).dtb \
		--base-dts $(PARTITION_BASE_IO_$(m)) \
		--base-warnings $(PARTITION_WARN_IO_$(m)) \
		--dtc $(MVP_TOOL_dtc_command) \
		--scratch $(PARTITION_BASE_CHECK_IO)/check-$(m);)

.PHONY: partition-descriptor-tools-check
partition-descriptor-tools-check: partition-descriptors
	rm -rf -- $(RECORDS)/partition-tools
	mkdir -m 700 -p -- $(RECORDS)/partition-tools
	set -e -o pipefail; $(foreach s,$(PARTITION_DESCRIBED),$(PYTHON) -I -B \
		$(PARTITION_GEN) --self-test \
		--scenario $(MVP_DIR)/scenarios/$(s)/scenario.json \
		--layout $(MVP_DIR)/src/mvp-layout.h \
		--scratch $(BUILD)/partition-self-test-$(s) | \
		tee $(RECORDS)/partition-tools/generator-$(s).txt;)
	set -e -o pipefail; $(PYTHON) -I -B $(PARTITION_BACKEND) --self-test \
		--descriptor $(PARTITION_DIR_te-poc)/te-poc.json \
		--dtc $(MVP_TOOL_dtc_command) \
		--scratch $(BUILD)/partition-backend-self-test | \
		tee $(RECORDS)/partition-tools/backend.txt
	set -e -o pipefail; $(foreach s,$(PARTITION_DESCRIBED),$(PYTHON) -I -B \
		$(PARTITION_CHECK) --self-test \
		--descriptor $(PARTITION_DIR_$(s))/$(s).json \
		--scenario $(MVP_DIR)/scenarios/$(s)/scenario.json \
		--layout $(MVP_DIR)/src/mvp-layout.h \
		$(call partition_platform_arg,$(s)) | \
		tee $(RECORDS)/partition-tools/checker-$(s).txt;)
	set -e -o pipefail; $(foreach s,te-poc anchor,$(PYTHON) -I -B \
		$(PARTITION_CHECK) --mutation-test \
		--descriptor $(PARTITION_DIR_$(s))/$(s).json \
		--scenario $(MVP_DIR)/scenarios/$(s)/scenario.json \
		--layout $(MVP_DIR)/src/mvp-layout.h \
		--dtc $(MVP_TOOL_dtc_command) --backend $(PARTITION_BACKEND) \
		--control-hart $(PARTITION_CONTROL_HART) \
		--scratch $(BUILD)/partition-mutations-$(s) | \
		tee $(RECORDS)/partition-tools/mutations-$(s).txt;)
	@echo "BE_MVP_PARTITION_TOOLS: PASS"

tools-check: partition-descriptor-tools-check

define partition_check_rule
$(call partition_record,$(3),$(4),$(1),$(2)): \
		$(call partition_descriptor,$(1),$(2)) \
		$(call partition_authority,$(1),$(2)) \
		$(MVP_DIR)/scenarios/$(1)/scenario.json $(MVP_DIR)/src/mvp-layout.h \
		$(MVP_SCENARIO_LAYOUT_$(1)) $(call partition_policy_dep,$(1)) \
		$(call partition_backend_dtb,$(1),$(2),$(3)) \
		$(call partition_base,$(1),$(3)) \
		$(call partition_backend_pmp,$(1),$(2),$(3)) \
		$(MVP_SCENARIO_PLATFORM_$(1)) \
		$(FIRMWARE_ELF) $(call partition_elf,$(1),$(4),$(2)) $(PARTITION_CHECK) \
		$(MVP_BOUNDARY_STAMP) $(if $(PARTITION_WIDEN_DIR_$(2)),$(IO_TESTS) \
		$(MVP_DIR)/src/mvp-io-test.h $(MVP_DIR)/src/mvp-unit-layout.h)
	mkdir -m 700 -p -- $$(@D)
	rm -f -- $$@
	$$(PYTHON) -I -B $(PARTITION_CHECK) \
		--descriptor $(call partition_descriptor,$(1),$(2)) \
		--partition-authority $(call partition_authority,$(1),$(2)) \
		$(if $(PARTITION_WIDEN_DIR_$(2)),--test-widen $(PARTITION_WIDEN_DIR_$(2)).json \
		--tests $(IO_TESTS)) \
		--scenario $(MVP_DIR)/scenarios/$(1)/scenario.json \
		--layout $(MVP_DIR)/src/mvp-layout.h $(call partition_policy_arg,$(1)) \
		$(call partition_platform_arg,$(1)) \
		--dtb $(call partition_backend_dtb,$(1),$(2),$(3)) \
		--base-dts $(call partition_base,$(1),$(3)) \
		--tables $(call partition_backend_pmp,$(1),$(2),$(3)) \
		--firmware-elf $(FIRMWARE_ELF) \
		--image-elf $(call partition_elf,$(1),$(4),$(2)) \
		--nm $$(MVP_TOOL_cross_nm_command) \
		--readelf $$(MVP_TOOL_cross_readelf_command) \
		--control-hart $(PARTITION_CONTROL_HART) --record $$@
endef
$(foreach s,$(PARTITION_SCENARIOS),$(foreach i,$(PARTITION_IMAGES_$(s)),\
	$(foreach m,$(PARTITION_MODES),$(foreach t,gcc clang,\
	$(eval $(call partition_check_rule,$(s),$(i),$(m),$(t)))))))
PARTITION_CHECK_RECORDS := $(foreach s,$(PARTITION_SCENARIOS),\
	$(foreach i,$(PARTITION_IMAGES_$(s)),$(foreach m,$(PARTITION_MODES),\
	$(foreach t,gcc clang,$(call partition_record,$(m),$(t),$(s),$(i))))))

.PHONY: partition-check
partition-check: partition-base-check partition-base-check-io \
		partition-backend image variants \
		$(TE_POC_REPORT) $(ANCHOR_REPORT) $(PARTITION_IMAGE_ELFS) \
		$(PARTITION_CHECK_RECORDS)
	set -e -o pipefail; $(foreach s,$(PARTITION_SCENARIOS),$(foreach i,$(PARTITION_IMAGES_$(s)),\
	$(foreach m,$(PARTITION_MODES),cmp \
		$(call partition_record,$(m),gcc,$(s),$(i)) \
		$(call partition_record,$(m),clang,$(s),$(i));)))
	@echo "BE_MVP_PARTITION_CHECK: PASS scenarios=$(words $(PARTITION_SCENARIOS)) modes=2"
# --- io-service's test rows (M15-3f; planning/mvp-m15-design.md, section 5)
# Each row of scenarios/io-service/tests.json, as tests/check-io.py rows
# gives it (NAME:SWITCHES:WIDENING:HOOK-ROLE:HOOK-GROUPS:SMEPMP): its DTBs
# (check-io.py dtb, io-service's pinned DTBs, or the owner's io-raw for a
# row of the raw form, with the row's edits, which it decompiles again:
# the test-tree rule); its header directory (check-io.py header:
# io-service's generated header with the row's launch registers, and its
# mvp-config.c); its monitor, io-service's with BE_MVP_IO_TEST and its
# switches, GCC alone; its boot image, expectation (check-io.py expect),
# and reference (with io-service's authority report beside its header,
# where tools/gen-reference.py reads a scenario's); and each widening's
# descriptor (tools/gen-partition.py --test-widen, from check-io.py widen:
# a leaf control's profile widened over its leaves), tree, and partition
# record, k3-like's plain mode. io-tests builds them. check builds and
# runs them (IO_TEST_CHECKS, below): io-test-image-check checks each
# image, and io-test-check runs every row under QEMU (tests/run-qemu.sh's
# io-test/gcc/NAME rows), then compares each row with its twin.
ifneq ($(filter io-service,$(MVP_SCENARIOS)),)
IO_TESTS := $(MVP_DIR)/scenarios/io-service/tests.json
IO_CHECK_PY := $(MVP_DIR)/tests/check-io.py
IO_CHECK := $(PYTHON) -I -B $(IO_CHECK_PY)
IO_TEST_HEADER := $(MVP_DIR)/src/mvp-io-test.h
IO_TEST_INPUTS := --scenario $(MVP_DIR)/scenarios/io-service/scenario.json \
	--description $(MVP_SCENARIO_PLATFORM_io-service) \
	--layout $(MVP_DIR)/src/mvp-layout.h \
	--unit-layout $(MVP_DIR)/src/mvp-unit-layout.h \
	--unit-header $(MVP_DIR)/src/mvp-unit.h --test-header $(IO_TEST_HEADER)
IO_TEST_ROWS := $(shell $(IO_CHECK) rows --tests $(IO_TESTS))
$(if $(IO_TEST_ROWS),,$(error $(IO_TESTS) gives no rows))
IO_TEST_REFERENCES := $(BUILD)/io-tests/references/gcc
io_test_name = $(word 1,$(subst :, ,$(1)))
io_test_widen = $(filter-out -,$(word 3,$(subst :, ,$(1))))
io_test_dir = $(BUILD)/gcc/io-tests/$(call io_test_name,$(1))
io_test_gen = $(GEN)/io-service/tests/$(call io_test_name,$(1))
IO_COMMA := ,
io_test_flags = -iquote $(call io_test_gen,$(1)) $(IO_SERVICE_FLAGS) \
	-DBE_MVP_IO_TEST $(addprefix -DBE_MVP_IO_TEST_,$(call \
	io_test_switches,$(1))) $(call io_test_hook_flags,$(1))
io_test_switches = $(filter-out -,$(subst $(IO_COMMA), ,$(word 2,$(subst :, \
	,$(1)))))
# M15-3f: a row's hook (M11's), its role ($(io_test_hook): 0, 1, or
# control) and its table's groups, from io-service's declaration of that
# role; its table beside the row's generated header, before the link, and
# its plan and the oracle's words beside its ELF, after it: against the
# descriptor's profile, or, for an OFF control, every row made.
io_test_hook = $(filter-out -,$(word 4,$(subst :, ,$(1))))
io_test_smepmp = $(filter smepmp,$(word 6,$(subst :, ,$(1))))
io_test_groups = $(subst +, ,$(filter-out -,$(word 5,$(subst :, ,$(1)))))
io_test_declaration = $(MVP_DIR)/scenarios/io-service/breach$(if $(filter \
	control,$(call io_test_hook,$(1))),-control).json
io_test_hook_flags = $(if $(call io_test_hook,$(1)),-DBE_MVP_BREACH $(if \
	$(filter control,$(call io_test_hook,$(1))),-DBE_MVP_BREACH_CONTROL,\
	-DBE_MVP_BREACH_DOMAIN=$(call io_test_hook,$(1))))
io_test_hook_objects = $(if $(call io_test_hook,$(1)),$(addprefix $(call \
	io_test_dir,$(1))/obj/mvp/,mvp-breach.o mvp-breach-arch.o))
IO_TEST_HOOK_ARGS = --layout $(MVP_DIR)/src/mvp-layout.h \
	--header $(MVP_DIR)/src/mvp-breach.h \
	--unit-layout $(MVP_DIR)/src/mvp-unit-layout.h \
	--unit-state $(IO_SERVICE_GEN)/mvp-unit-state.h
io_test_hook_args = --declaration $(call io_test_declaration,$(1)) \
	$(IO_TEST_HOOK_ARGS) --domain $(call io_test_hook,$(1)) $(addprefix \
	--group ,$(call io_test_groups,$(1)))
define io_test_hook_rules
$(call io_test_gen,$(1))/mvp-breach-table.h: $(call io_test_declaration,$(1)) \
		$(BREACH_GEN) $(MVP_DIR)/src/mvp-layout.h \
		$(MVP_DIR)/src/mvp-breach.h $(MVP_DIR)/src/mvp-unit-layout.h \
		$(IO_SERVICE_GEN)/mvp-unit-state.h $(IO_TESTS)
	mkdir -p $$(@D)
	$$(PYTHON) -I -B $(BREACH_GEN) table $(call io_test_hook_args,$(1)) \
		--out $$@
$(call io_test_dir,$(1))/obj/mvp/mvp-breach.o: \
	$(call io_test_gen,$(1))/mvp-breach-table.h
$(eval $(call mvp_monitor_object,$(call io_test_dir,$(1)),gcc,$(call \
	io_test_flags,$(1)),mvp-breach.c,$(call io_test_gen,$(1))/mvp-scenario.h))
$(eval $(call mvp_monitor_asm_object,$(call io_test_dir,$(1)),gcc,$(call \
	io_test_flags,$(1)),mvp-breach-arch.S))
$(call io_test_dir,$(1))/breach-plan.json \
$(call io_test_dir,$(1))/breach-words.json &: \
		$(call io_test_dir,$(1))/be-mvp.elf \
		$(call io_test_dir,$(1))/be-mvp.bin \
		$(call io_test_dir,$(1))/be-mvp-boot.img $(call io_test_dtbs,$(1)) \
		$(call io_test_declaration,$(1)) $(BREACH_GEN) \
		$(MVP_DIR)/src/mvp-layout.h $(MVP_DIR)/src/mvp-breach.h \
		$(MVP_DIR)/src/mvp-unit-layout.h \
		$(IO_SERVICE_GEN)/mvp-unit-state.h \
		$(call partition_descriptor,io-service,io-service)
	$$(PYTHON) -I -B $(BREACH_GEN) plan $(call io_test_hook_args,$(1)) \
		$(if $(filter OFF,$(call io_test_switches,$(1))),--off,\
		--descriptor $(call partition_descriptor,io-service,io-service)) \
		--image $(call io_test_name,$(1)) \
		--elf $(call io_test_dir,$(1))/be-mvp.elf \
		--bin $(call io_test_dir,$(1))/be-mvp.bin \
		--boot-img $(call io_test_dir,$(1))/be-mvp-boot.img \
		--dtb0 $(call io_test_dtb,$(1),0) \
		--dtb1 $(call io_test_dtb,$(1),1) \
		--nm $$(MVP_TOOL_cross_nm_command) \
		--out $(call io_test_dir,$(1))/breach-plan.json \
		--words $(call io_test_dir,$(1))/breach-words.json
endef
io_test_identity = $(if $(call io_test_widen,$(1)),$(GEN)/partition/io-tests/$(call \
	io_test_widen,$(1))/$(call io_test_widen,$(1))-identity.h,$(call \
	boundary_identity,io-service,io-service))
io_test_dtb = $(call io_test_gen,$(1))/mvp-guest-g$(2).dtb
io_test_dtbs = $(call io_test_dtb,$(1),0) $(call io_test_dtb,$(1),1)
io_test_expect = $(call io_test_gen,$(1))/expect/$(call io_test_name,$(1)).json
io_test_files = $(call io_test_dir,$(1))/be-mvp-boot.elf \
	$(call io_test_dir,$(1))/be-mvp-boot.img $(call io_test_expect,$(1)) \
	$(IO_TEST_REFERENCES)/$(call io_test_name,$(1)).json $(if $(call \
	io_test_hook,$(1)),$(call io_test_dir,$(1))/breach-plan.json)
# The row's inputs from io-service's: $(1) the row's token.
define io_test_inputs
$(call io_test_dtbs,$(1)): $(call io_test_gen,$(1))/mvp-guest-g%.dtb: \
		$(dir $(IO_SERVICE_DTB0))mvp-guest-g%-io-service.dtb $(IO_TESTS) \
		$(MVP_GUEST_DTB_G1_IO_RAW) $(IO_CHECK_PY) $(IO_TEST_HEADER)
	mkdir -p $$(@D)
	rm -f -- $$@
	$$(IO_CHECK) dtb $$(IO_TEST_INPUTS) --tests $(IO_TESTS) \
		--row $(call io_test_name,$(1)) --domain $$* --pinned $$< \
		--raw-pinned $(MVP_GUEST_DTB_G1_IO_RAW) \
		--dtc $$(MVP_TOOL_dtc_command) --out $$@
$(call io_test_gen,$(1))/mvp-scenario.h $(call io_test_gen,$(1))/mvp-config.c &: \
		$(IO_SERVICE_SCENARIO_H) $(MVP_GUEST_IMAGE) $(IO_SERVICE_DTB0) \
		$(IO_SERVICE_DTB1) $(call io_test_dtbs,$(1)) $(IO_CHECK_PY)
	rm -f -- $(call io_test_gen,$(1))/mvp-scenario.h \
		$(call io_test_gen,$(1))/mvp-config.c
	$$(IO_CHECK) header --scenario-header $(IO_SERVICE_SCENARIO_H) \
		--config $(IO_SERVICE_GEN)/mvp-config.c --kernel $(MVP_GUEST_IMAGE) \
		--pinned0 $(IO_SERVICE_DTB0) --pinned1 $(IO_SERVICE_DTB1) \
		$(foreach d,0 1,--dtb$(d) $(call io_test_dtb,$(1),$(d))) \
		--out $(call io_test_gen,$(1))
$(call io_test_expect,$(1)): $(IO_SERVICE_EXPECT) $(MVP_GUEST_IMAGE) \
		$(call io_test_dtbs,$(1)) $(IO_TESTS) $(IO_CHECK_PY) $(IO_TEST_HEADER)
	mkdir -p $$(@D)
	rm -f -- $$@
	$$(IO_CHECK) expect $$(IO_TEST_INPUTS) --tests $(IO_TESTS) \
		--row $(call io_test_name,$(1)) \
		--expect $(IO_SERVICE_EXPECT_DIR)/io-service.json \
		--kernel $(MVP_GUEST_IMAGE) --pinned0 $(IO_SERVICE_DTB0) \
		--pinned1 $(IO_SERVICE_DTB1) \
		$(foreach d,0 1,--dtb$(d) $(call io_test_dtb,$(1),$(d))) --out $$@
$(call io_test_gen,$(1))/authority-report.json: $(IO_SERVICE_REPORT)
	mkdir -p $$(@D)
	cp -f -- $$< $$@
$(IO_TEST_REFERENCES)/$(call io_test_name,$(1)).json: $(call io_test_expect,$(1)) \
		$(call io_test_dir,$(1))/be-mvp.elf \
		$(call io_test_dir,$(1))/be-mvp-boot.img $(call io_test_dtbs,$(1)) \
		$(call io_test_gen,$(1))/authority-report.json
	$$(GEN_REFERENCE) --toolchain gcc --build-root $(BUILD) \
		--out $(IO_TEST_REFERENCES) --image $(call \
		io_test_name,$(1)):$(call io_test_expect,$(1)):$(call \
		io_test_dir,$(1))/be-mvp.elf:$(call \
		io_test_dir,$(1))/be-mvp-boot.img:$(MVP_GUEST_IMAGE):$(call \
		io_test_dtb,$(1),0):$(call io_test_dtb,$(1),1)
$(addprefix $(call io_test_dir,$(1))/obj/mvp/,mvp-runtime.o mvp-hartmain.o \
	mvp-executor.o mvp-io-test.o mvp-gstage.o): $(IO_TEST_HEADER)
endef
$(foreach r,$(IO_TEST_ROWS),$(foreach c,mvp-unit.c mvp-unit-exit.c \
	mvp-io-test.c,$(eval $(call mvp_monitor_object,$(call io_test_dir,$(r)),gcc,$(call \
	io_test_flags,$(r)),$(c),$(call io_test_gen,$(r))/mvp-scenario.h))))
$(foreach r,$(IO_TEST_ROWS),$(eval $(call mvp_monitor,$(call io_test_dir,$(r)),gcc,$(call \
	io_test_flags,$(r)),$(addprefix $(call io_test_dir,$(r))/obj/mvp/,mvp-unit.o \
	mvp-unit-exit.o mvp-io-test.o) $(call io_test_hook_objects,$(r)),$(call \
	io_test_gen,$(r))/mvp-scenario.h,mvp-gstage.c,mvp-trap.S,$(call \
	io_test_identity,$(r)))))
$(foreach r,$(IO_TEST_ROWS),$(if $(call io_test_hook,$(r)),$(eval $(call \
	io_test_hook_rules,$(r)))))
$(foreach r,$(IO_TEST_ROWS),$(eval $(call mvp_boot,$(call io_test_dir,$(r)),gcc,$(BOOT_TEXT_OFFSET),$(call \
	io_test_dir,$(r))/be-mvp.bin,$(MVP_GUEST_IMAGE),$(call io_test_dtb,$(r),0),$(call \
	io_test_dtb,$(r),1),$(call boundary_shim,io-service,io-service))))
$(foreach r,$(IO_TEST_ROWS),$(eval $(call io_test_inputs,$(r))))
# Each widening's descriptor: check-io.py widen's file beside its
# directory, which tools/gen-partition.py makes afresh; its tree and its
# record as a paired image's (partition_dir), k3-like's plain mode, GCC.
IO_TEST_WIDENINGS := $(sort $(foreach r,$(IO_TEST_ROWS),$(call io_test_widen,$(r))))
$(foreach w,$(IO_TEST_WIDENINGS),$(eval PARTITION_WIDEN_DIR_$(w) := \
	$(GEN)/partition/io-tests/$(w)))
define io_widening
$(PARTITION_WIDEN_DIR_$(1)).json: $(IO_TESTS) $(IO_CHECK_PY) $(IO_TEST_HEADER)
	mkdir -p $$(@D)
	rm -f -- $$@
	$$(IO_CHECK) widen $$(IO_TEST_INPUTS) --tests $(IO_TESTS) --name $(1) \
		--out $$@
$(PARTITION_WIDEN_DIR_$(1))/authority-report.json \
$(PARTITION_WIDEN_DIR_$(1))/$(1).json \
$(PARTITION_WIDEN_DIR_$(1))/$(1)-identity.h &: $(PARTITION_WIDEN_DIR_$(1)).json \
		$(MVP_DIR)/scenarios/io-service/scenario.json \
		$(MVP_DIR)/src/mvp-layout.h $(PARTITION_GEN)
	rm -rf -- $(PARTITION_WIDEN_DIR_$(1))
	$$(PYTHON) -I -B $(PARTITION_GEN) \
		--scenario $(MVP_DIR)/scenarios/io-service/scenario.json \
		--layout $(MVP_DIR)/src/mvp-layout.h --image $(1) \
		--test-widen $(PARTITION_WIDEN_DIR_$(1)).json \
		--out $(PARTITION_WIDEN_DIR_$(1))
endef
$(foreach w,$(IO_TEST_WIDENINGS),$(eval $(call io_widening,$(w))))
$(foreach w,$(IO_TEST_WIDENINGS),$(eval $(call partition_backend_rule,io-service,$(w),plain)))
$(foreach w,$(IO_TEST_WIDENINGS),$(eval $(call partition_check_rule,io-service,$(w),plain,gcc)))
.PHONY: io-tests io-test-image-check io-test-check
io-tests: $(foreach r,$(IO_TEST_ROWS),$(call io_test_files,$(r))) \
	$(foreach w,$(IO_TEST_WIDENINGS),$(call partition_record,plain,gcc,io-service,$(w)))
# Each test image's check (tests/check-image.py --io-test: its row's
# pairing, its trees as its expectation binds them, its receivers' CSRs),
# with each widening's descriptor among the partition reports; the first
# row's with the mutation test, which holds the test rules' defects, and
# the first hooked test's and the first OFF control's with a hooked
# image's own (check-image.py's hook_mutation_test).
io_test_spec = gcc:$(call io_test_dir,$(1))/be-mvp.elf:$(call \
	io_test_dir,$(1))/be-mvp.bin:$(call io_test_dir,$(1))/be-mvp-boot.elf:$(call \
	io_test_dir,$(1))/be-mvp-boot.img
IO_TEST_MUTATED := $(firstword $(IO_TEST_ROWS)) $(firstword $(foreach \
	r,$(IO_TEST_ROWS),$(if $(call io_test_hook,$(r)),$(filter t-%,$(r))))) \
	$(firstword $(foreach r,$(IO_TEST_ROWS),$(if $(filter OFF,$(call \
	io_test_switches,$(r))),$(r))))
# One recipe line a row, each appending to the record: the rows' checks
# together pass one shell more than the kernel's longest argument.
define io_test_image_line
	set -o pipefail; $(IMAGE_CHECK) \
		--base $(MVP_BASE) --pins $(MVP_GUEST_PINS) \
		--kernel $(MVP_GUEST_IMAGE) --dtb0 $(call io_test_dtb,$(1),0) \
		--dtb1 $(call io_test_dtb,$(1),1) --expect $(call io_test_expect,$(1)) \
		--report $(IO_SERVICE_REPORT) --io-test $(IO_TESTS) \
		--unit-state $(IO_SERVICE_GEN)/mvp-unit-state.h $(foreach \
		w,$(IO_TEST_WIDENINGS),--partition-report \
		$(PARTITION_WIDEN_DIR_$(w))/authority-report.json) \
		--image $(call io_test_spec,$(1)) $(if $(filter \
		$(1),$(IO_TEST_MUTATED)),--mutation-test $(call \
		io_test_spec,$(1))) 2>&1 | \
		tee -a $(RECORDS)/image-check-io-tests.txt

endef
io-test-image-check: io-tests port-check
	mkdir -p $(RECORDS)
	rm -f -- $(RECORDS)/image-check-io-tests.txt
	$(foreach r,$(IO_TEST_ROWS),$(call io_test_image_line,$(r)))
# Every row under QEMU, one at a time (tests/run-qemu.sh io-test/gcc/NAME);
# then each row with a twin against its twin's counts (check-io.py twins),
# recorded among the checks' records, which the evidence bundle holds.
# Each run's boundary gate reads the partition checker's record of its
# tree (a widened row's from io-tests, any other io-service's own), as
# qemu-test's runs do.
io-test-check: io-tests image firmware $(PARTITION_CHECK_RECORDS)
	mkdir -p $(RECORDS)
	rm -f -- $(RECORDS)/io-test-twins.txt
	QEMU=$(QEMU) PYTHON=$(PYTHON) $(MVP_DIR)/tests/run-qemu.sh $(BUILD) \
		$(FIRMWARE_BIN) $(BUILD)/qemu/io-tests $(foreach \
		r,$(IO_TEST_ROWS),io-test/gcc/$(call io_test_name,$(r)) $(if \
		$(call io_test_smepmp,$(r)),io-test/gcc/$(call \
		io_test_name,$(r))-smepmp))
	set -o pipefail; $(IO_CHECK) twins --tests $(IO_TESTS) --runs \
		$(BUILD)/qemu/io-tests 2>&1 | tee $(RECORDS)/io-test-twins.txt
# M15-3f: both join check, the plain monitor's alone (the CHERI variant
# builds no io-service: the M15 design's 4.19), before its evidence bundle,
# whose images.sha256 lists the test images, and which holds the test runs
# and both records (tools/evidence.py).
IO_TEST_CHECKS := io-test-image-check io-test-check
ifneq ($(filter check,$(MAKECMDGOALS)),)
evidence: $(IO_TEST_CHECKS)
endif
endif

# --- remap's test rows (M16-3d; planning/mvp-m16-design.md, 5.3)
# Each row of scenarios/remap/tests.json, as tests/check-remap.py rows
# gives it (NAME:KIND:SWITCHES:MASK:TREES:HEADER:HOOK:MACHINES:CLASSES):
# a tree for each VS domain of TREES, remap's pinned tree with the row's
# arguments for that VS domain's guest (check-remap.py dtb; every other VS
# domain keeps remap's pinned tree); its header directory (check-remap.py
# header, every row's: remap's generated header with the row's launch
# registers, and its mvp-config.c; an `outside` row's with 5.3's state
# outside the derived mappings), with remap's authority report beside it,
# where tools/gen-reference.py reads a scenario's; its monitor, remap's
# with BE_MVP_REMAP_TEST, a define for each of its switches, and their bits
# as its mask (src/mvp-remap.h refuses any other mask), under remap's
# descriptor (its boundary identity), GCC alone; a hooked row's hook
# (M11-7's, with remap's extents and states: tools/gen-breach.py --remap);
# its boot image; and for each run class of CLASSES, the first and then
# each further one, its expectation (check-remap.py expect, --run-class
# for a further one) and its reference. remap-tests builds them. check
# builds and runs them (REMAP_TEST_CHECKS, below): remap-test-image-check
# checks each image, and remap-test-check runs every row under QEMU
# (tests/run-qemu.sh's remap-test/gcc/NAME runs) and then counts them.
ifneq ($(filter remap,$(MVP_SCENARIOS)),)
REMAP_TESTS := $(MVP_DIR)/scenarios/remap/tests.json
REMAP_CHECK_PY := $(MVP_DIR)/tests/check-remap.py
REMAP_CHECK := $(PYTHON) -I -B $(REMAP_CHECK_PY)
REMAP_TEST_ROWS := $(shell $(REMAP_CHECK) rows --tests $(REMAP_TESTS) \
	--remap $(MVP_SCENARIO_LAYOUT_remap))
$(if $(REMAP_TEST_ROWS),,$(error $(REMAP_TESTS) gives no rows))
REMAP_TEST_REFERENCES := $(BUILD)/remap-tests/references/gcc
# What the judge's build commands read: the declaration, the judge, the
# protocol's header, and tests/check-io.py, whose tools the judge loads.
REMAP_TEST_TOOLS := $(REMAP_TESTS) $(REMAP_CHECK_PY) \
	$(MVP_SCENARIO_LAYOUT_remap) $(MVP_DIR)/tests/check-io.py
REMAP_COMMA := ,
# A token's field $(2): its list's items as words, none for -.
remap_test_field = $(filter-out -,$(subst $(REMAP_COMMA), ,$(word $(2),$(subst \
	:, ,$(1)))))
remap_test_name = $(word 1,$(subst :, ,$(1)))
remap_test_switches = $(call remap_test_field,$(1),3)
remap_test_mask = $(word 4,$(subst :, ,$(1)))
remap_test_trees = $(call remap_test_field,$(1),5)
remap_test_hook = $(call remap_test_field,$(1),7)
remap_test_further = $(wordlist 2,$(words $(call \
	remap_test_field,$(1),9)),$(call remap_test_field,$(1),9))
remap_test_dir = $(BUILD)/gcc/remap-tests/$(call remap_test_name,$(1))
remap_test_gen = $(GEN)/remap/tests/$(call remap_test_name,$(1))
# VS domain $(2)'s tree: the row's own where its guest has arguments, else
# remap's pinned tree.
remap_test_dtb = $(if $(filter $(2),$(call remap_test_trees,$(1))),$(call \
	remap_test_gen,$(1))/mvp-guest-g$(2).dtb,$(MVP_GUEST_DTB_G$(2)_REMAP))
remap_test_dtbs = $(call remap_test_dtb,$(1),0) $(call remap_test_dtb,$(1),1)
# The expectation and the reference of run class $(2), none for the first.
remap_test_expect = $(call remap_test_gen,$(1))/expect$(if $(2),-$(2))/$(call \
	remap_test_name,$(1)).json
remap_test_reference = $(REMAP_TEST_REFERENCES)/$(if $(2),$(2)/)$(call \
	remap_test_name,$(1)).json
remap_test_flags = -iquote $(call remap_test_gen,$(1)) -iquote $(REMAP_GEN) \
	-DBE_MVP_REMAP -DBE_MVP_REMAP_TEST $(addprefix -DBE_MVP_REMAP_TEST_,$(call \
	remap_test_switches,$(1))) -DBE_MVP_REMAP_TEST_MASK=$(call \
	remap_test_mask,$(1)) $(call remap_test_hook_flags,$(1))
# A hooked row's hook, its role ($(remap_test_hook): 0, 1, or control),
# from remap's declaration of that role; its table, with remap's extents
# and states from the row's header, beside that header before the link,
# and its plan and the oracle's words beside its ELF after it: against
# remap's descriptor's profile, or, for an OFF copy, every row made.
remap_test_declaration = $(MVP_DIR)/scenarios/remap/breach$(if $(filter \
	control,$(call remap_test_hook,$(1))),-control).json
remap_test_hook_flags = $(if $(call remap_test_hook,$(1)),-DBE_MVP_BREACH $(if \
	$(filter control,$(call remap_test_hook,$(1))),-DBE_MVP_BREACH_CONTROL,\
	-DBE_MVP_BREACH_DOMAIN=$(call remap_test_hook,$(1))))
remap_test_hook_objects = $(if $(call remap_test_hook,$(1)),$(addprefix $(call \
	remap_test_dir,$(1))/obj/mvp/,mvp-breach.o mvp-breach-arch.o))
remap_test_hook_args = --declaration $(call remap_test_declaration,$(1)) \
	--layout $(MVP_DIR)/src/mvp-layout.h --header $(MVP_DIR)/src/mvp-breach.h \
	--domain $(call remap_test_hook,$(1)) --remap $(call \
	remap_test_gen,$(1))/mvp-scenario.h $(MVP_SCENARIO_LAYOUT_remap)
define remap_test_hook_rules
$(call remap_test_gen,$(1))/mvp-breach-table.h: $(call \
		remap_test_declaration,$(1)) $(BREACH_GEN) \
		$(MVP_DIR)/src/mvp-layout.h $(MVP_DIR)/src/mvp-breach.h \
		$(call remap_test_gen,$(1))/mvp-scenario.h $(MVP_SCENARIO_LAYOUT_remap)
	mkdir -p $$(@D)
	$$(PYTHON) -I -B $(BREACH_GEN) table $(call remap_test_hook_args,$(1)) \
		--out $$@
$(call remap_test_dir,$(1))/obj/mvp/mvp-breach.o: \
	$(call remap_test_gen,$(1))/mvp-breach-table.h
$(eval $(call mvp_monitor_object,$(call remap_test_dir,$(1)),gcc,$(call \
	remap_test_flags,$(1)),mvp-breach.c,$(call remap_test_gen,$(1))/mvp-scenario.h))
$(eval $(call mvp_monitor_asm_object,$(call remap_test_dir,$(1)),gcc,$(call \
	remap_test_flags,$(1)),mvp-breach-arch.S))
$(call remap_test_dir,$(1))/breach-plan.json \
$(call remap_test_dir,$(1))/breach-words.json &: \
		$(call remap_test_dir,$(1))/be-mvp.elf \
		$(call remap_test_dir,$(1))/be-mvp.bin \
		$(call remap_test_dir,$(1))/be-mvp-boot.img $(call remap_test_dtbs,$(1)) \
		$(call remap_test_declaration,$(1)) $(BREACH_GEN) \
		$(MVP_DIR)/src/mvp-layout.h $(MVP_DIR)/src/mvp-breach.h \
		$(call remap_test_gen,$(1))/mvp-scenario.h $(MVP_SCENARIO_LAYOUT_remap) \
		$(call partition_descriptor,remap,remap)
	$$(PYTHON) -I -B $(BREACH_GEN) plan $(call remap_test_hook_args,$(1)) \
		$(if $(filter OFF,$(call remap_test_switches,$(1))),--off,\
		--descriptor $(call partition_descriptor,remap,remap)) \
		--image $(call remap_test_name,$(1)) \
		--elf $(call remap_test_dir,$(1))/be-mvp.elf \
		--bin $(call remap_test_dir,$(1))/be-mvp.bin \
		--boot-img $(call remap_test_dir,$(1))/be-mvp-boot.img \
		--dtb0 $(call remap_test_dtb,$(1),0) \
		--dtb1 $(call remap_test_dtb,$(1),1) \
		--nm $$(MVP_TOOL_cross_nm_command) \
		--out $(call remap_test_dir,$(1))/breach-plan.json \
		--words $(call remap_test_dir,$(1))/breach-words.json
endef
# A row's trees, each its VS domain's pinned tree with the row's arguments:
# $(1) the token of a row with trees.
define remap_test_trees_rule
$(foreach d,$(call remap_test_trees,$(1)),$(call \
	remap_test_gen,$(1))/mvp-guest-g$(d).dtb): $(call \
		remap_test_gen,$(1))/mvp-guest-g%.dtb: \
		$(dir $(MVP_GUEST_DTB_G0_REMAP))mvp-guest-g%-remap.dtb \
		$(REMAP_TEST_TOOLS)
	mkdir -p $$(@D)
	rm -f -- $$@
	$$(REMAP_CHECK) dtb --tests $(REMAP_TESTS) \
		--remap $(MVP_SCENARIO_LAYOUT_remap) --row $(call \
		remap_test_name,$(1)) --domain $$* --pinned $$< \
		--dtc $$(MVP_TOOL_dtc_command) --out $$@
endef
# A row's header directory and the report beside it: $(1) the row's token.
define remap_test_inputs
$(call remap_test_gen,$(1))/mvp-scenario.h $(call remap_test_gen,$(1))/mvp-config.c &: \
		$(REMAP_SCENARIO_H) $(MVP_GUEST_IMAGE) $(MVP_GUEST_DTB_G0_REMAP) \
		$(MVP_GUEST_DTB_G1_REMAP) $(call remap_test_dtbs,$(1)) \
		$(REMAP_TEST_TOOLS)
	mkdir -p $(call remap_test_gen,$(1))
	rm -f -- $(call remap_test_gen,$(1))/mvp-scenario.h \
		$(call remap_test_gen,$(1))/mvp-config.c
	$$(REMAP_CHECK) header --tests $(REMAP_TESTS) \
		--remap $(MVP_SCENARIO_LAYOUT_remap) --row $(call \
		remap_test_name,$(1)) --scenario-header $(REMAP_SCENARIO_H) \
		--config $(REMAP_GEN)/mvp-config.c --kernel $(MVP_GUEST_IMAGE) \
		--pinned0 $(MVP_GUEST_DTB_G0_REMAP) --pinned1 $(MVP_GUEST_DTB_G1_REMAP) \
		$(foreach d,0 1,--dtb$(d) $(call remap_test_dtb,$(1),$(d))) \
		--out $(call remap_test_gen,$(1))
$(call remap_test_gen,$(1))/authority-report.json: $(REMAP_REPORT)
	mkdir -p $$(@D)
	cp -f -- $$< $$@
$(addprefix $(call remap_test_dir,$(1))/obj/mvp/,$(MVP_RUNTIME_C:.c=.o) \
	mvp-trap.o mvp-hartentry.o): $(MVP_SCENARIO_LAYOUT_remap)
endef
# A row's expectation and reference of run class $(2), none for the first:
# $(1) the row's token. A hooked row's expectation takes the hook's counts
# from its declaration (tools/gen-breach.py).
define remap_test_class_rules
$(call remap_test_expect,$(1),$(2)): $(REMAP_EXPECT) $(MVP_GUEST_IMAGE) \
		$(MVP_GUEST_DTB_G0_REMAP) $(MVP_GUEST_DTB_G1_REMAP) \
		$(call remap_test_dtbs,$(1)) $(REMAP_TEST_TOOLS) $(if $(call \
		remap_test_hook,$(1)),$(call remap_test_declaration,$(1)) $(BREACH_GEN))
	mkdir -p $$(@D)
	rm -f -- $$@
	$$(REMAP_CHECK) expect --tests $(REMAP_TESTS) \
		--remap $(MVP_SCENARIO_LAYOUT_remap) --row $(call \
		remap_test_name,$(1)) --expect $(REMAP_EXPECT_DIR)/remap.json \
		--kernel $(MVP_GUEST_IMAGE) --pinned0 $(MVP_GUEST_DTB_G0_REMAP) \
		--pinned1 $(MVP_GUEST_DTB_G1_REMAP) \
		$(foreach d,0 1,--dtb$(d) $(call remap_test_dtb,$(1),$(d))) \
		$(if $(2),--run-class $(2)) --out $$@
$(call remap_test_reference,$(1),$(2)): $(call remap_test_expect,$(1),$(2)) \
		$(call remap_test_dir,$(1))/be-mvp.elf \
		$(call remap_test_dir,$(1))/be-mvp-boot.img $(call remap_test_dtbs,$(1)) \
		$(call remap_test_gen,$(1))/authority-report.json
	$$(GEN_REFERENCE) --toolchain gcc --build-root $(BUILD) \
		--out $(REMAP_TEST_REFERENCES)$(if $(2),/$(2)) --image $(call \
		remap_test_name,$(1)):$(call remap_test_expect,$(1),$(2)):$(call \
		remap_test_dir,$(1))/be-mvp.elf:$(call \
		remap_test_dir,$(1))/be-mvp-boot.img:$(MVP_GUEST_IMAGE):$(call \
		remap_test_dtb,$(1),0):$(call remap_test_dtb,$(1),1)
endef
$(foreach r,$(REMAP_TEST_ROWS),$(if $(call remap_test_trees,$(r)),$(eval $(call \
	remap_test_trees_rule,$(r)))))
$(foreach r,$(REMAP_TEST_ROWS),$(eval $(call remap_test_inputs,$(r))))
$(foreach r,$(REMAP_TEST_ROWS),$(foreach c,- $(call remap_test_further,$(r)),$(eval \
	$(call remap_test_class_rules,$(r),$(filter-out -,$(c))))))
$(foreach r,$(REMAP_TEST_ROWS),$(if $(call remap_test_hook,$(r)),$(eval $(call \
	remap_test_hook_rules,$(r)))))
$(foreach r,$(REMAP_TEST_ROWS),$(eval $(call mvp_monitor,$(call \
	remap_test_dir,$(r)),gcc,$(call remap_test_flags,$(r)),$(call \
	remap_test_hook_objects,$(r)),$(call \
	remap_test_gen,$(r))/mvp-scenario.h,,mvp-trap.S,$(call \
	boundary_identity,remap,remap))))
$(foreach r,$(REMAP_TEST_ROWS),$(eval $(call mvp_boot,$(call \
	remap_test_dir,$(r)),gcc,$(BOOT_TEXT_OFFSET),$(call \
	remap_test_dir,$(r))/be-mvp.bin,$(MVP_GUEST_IMAGE),$(call \
	remap_test_dtb,$(r),0),$(call remap_test_dtb,$(r),1),$(call \
	boundary_shim,remap,remap))))
remap_test_files = $(call remap_test_dir,$(1))/be-mvp-boot.elf \
	$(call remap_test_dir,$(1))/be-mvp-boot.img $(foreach c,- $(call \
	remap_test_further,$(1)),$(call remap_test_expect,$(1),$(filter-out \
	-,$(c))) $(call remap_test_reference,$(1),$(filter-out -,$(c)))) $(if \
	$(call remap_test_hook,$(1)),$(call remap_test_dir,$(1))/breach-plan.json)
.PHONY: remap-tests remap-test-image-check remap-test-check
remap-tests: $(foreach r,$(REMAP_TEST_ROWS),$(call remap_test_files,$(r)))
# Each test image's check (tests/check-image.py --remap-test: its row's
# switches against its mask, its hook against its expectation's, its trees
# as its expectation binds them; its objects for the rule on merged
# sections), and the mutation test (the marker's word changed; a form's
# second call site, one of its own words, and its readback; the image
# under its row without each switch that changes its code, and an OFF
# copy without OFF) on six rows: the first, c-order; each form's row,
# c-fence, c-fence-addr, and c-readback; c-bound; and the first OFF copy,
# h-extent-c-off, each held at the parse to be a row. A hooked image's own
# mutation test is the checker's. The checker reads every scenario's
# partition report (IMAGE_CHECK), which partition-descriptors makes.
remap_test_spec = gcc:$(call remap_test_dir,$(1))/be-mvp.elf:$(call \
	remap_test_dir,$(1))/be-mvp.bin:$(call \
	remap_test_dir,$(1))/be-mvp-boot.elf:$(call \
	remap_test_dir,$(1))/be-mvp-boot.img
REMAP_TEST_NAMES := $(foreach r,$(REMAP_TEST_ROWS),$(call remap_test_name,$(r)))
REMAP_TEST_MUTATED := c-order c-fence c-fence-addr c-readback c-bound \
	h-extent-c-off
$(if $(filter-out $(REMAP_TEST_NAMES),$(REMAP_TEST_MUTATED)),$(error \
	$(REMAP_TESTS) has no row $(filter-out \
	$(REMAP_TEST_NAMES),$(REMAP_TEST_MUTATED))))
# One recipe line a row, each appending to the record, as io-service's.
define remap_test_image_line
	set -o pipefail; $(IMAGE_CHECK) \
		--base $(MVP_BASE) --pins $(MVP_GUEST_PINS) \
		--kernel $(MVP_GUEST_IMAGE) --dtb0 $(call remap_test_dtb,$(1),0) \
		--dtb1 $(call remap_test_dtb,$(1),1) --expect $(call \
		remap_test_expect,$(1),) --report $(REMAP_REPORT) \
		--remap-test $(call remap_test_name,$(1)):$(word 3,$(subst :, ,$(1))) \
		--image $(call remap_test_spec,$(1)) --objects gcc:$(call \
		remap_test_dir,$(1))/obj/mvp/mvp-hartmain.o:$(call \
		remap_test_dir,$(1))/obj/mvp/mvp-runtime.o $(if $(filter $(call \
		remap_test_name,$(1)),$(REMAP_TEST_MUTATED)),--mutation-test $(call \
		remap_test_spec,$(1))) 2>&1 | \
		tee -a $(RECORDS)/image-check-remap-tests.txt

endef
remap-test-image-check: remap-tests partition-descriptors port-check
	mkdir -p $(RECORDS)
	rm -f -- $(RECORDS)/image-check-remap-tests.txt
	$(foreach r,$(REMAP_TEST_ROWS),$(call remap_test_image_line,$(r)))
# Every row under QEMU, one at a time (tests/run-qemu.sh's
# remap-test/gcc/NAME, and NAME-smepmp where the row's machines list
# k3-like-smepmp), each run's boundary gate reading the partition
# checker's record of remap's tree; then the counts of the design's 4.18
# (check-remap.py counts) over those runs and remap's own runs of the
# ordinary suite (qemu/suite: under check, this check's, qemu-test being a
# prerequisite then), recorded among the checks' records, whose last line
# is printed.
remap-test-check: remap-tests image firmware $(PARTITION_CHECK_RECORDS) \
		$(if $(filter check,$(MAKECMDGOALS)),qemu-test)
	mkdir -p $(RECORDS)
	rm -f -- $(RECORDS)/remap-counts.txt
	QEMU=$(QEMU) PYTHON=$(PYTHON) $(MVP_DIR)/tests/run-qemu.sh $(BUILD) \
		$(FIRMWARE_BIN) $(BUILD)/qemu/remap-tests $(foreach \
		r,$(REMAP_TEST_ROWS),remap-test/gcc/$(call remap_test_name,$(r)) $(if \
		$(filter k3-like-smepmp,$(call remap_test_field,$(r),8)),remap-test/gcc/$(call \
		remap_test_name,$(r))-smepmp))
	$(REMAP_CHECK) counts --tests $(REMAP_TESTS) \
		--remap $(MVP_SCENARIO_LAYOUT_remap) \
		--expect $(REMAP_EXPECT_DIR)/remap.json \
		--runs $(BUILD)/qemu/remap-tests --own $(BUILD)/qemu/suite \
		--out $(RECORDS)/remap-counts.txt
	tail -n 1 -- $(RECORDS)/remap-counts.txt
# Both join check, after io-service's, before the budgets (whose images
# include remap's own and its test images: REMAP_BUDGETS) and the
# evidence bundle, which follows the runs and the counts' record.
REMAP_TEST_CHECKS := remap-test-image-check remap-test-check
ifneq ($(filter check,$(MAKECMDGOALS)),)
evidence: $(REMAP_TEST_CHECKS)
endif
REMAP_BUDGETS = $(foreach t,$(IMAGE_TOOLCHAINS),--image \
	$(t)/remap:$(REMAP_ELF_$(t)):$(REMAP_BIN_$(t)):$(REMAP_BOOT_IMG_$(t))) \
	$(foreach r,$(REMAP_TEST_ROWS),--image gcc/remap-test/$(call \
	remap_test_name,$(r)):$(call remap_test_dir,$(r))/be-mvp.elf:$(call \
	remap_test_dir,$(r))/be-mvp.bin:$(call remap_test_dir,$(r))/be-mvp-boot.img)
budgets: remap-tests
endif

# M18-3b: restart's test rows (planning/mvp-m18-design.md, 5.3), declared
# in scenarios/restart/tests.json, which tests/check-restart.py reads and
# holds to the list of 5.3's cases (tests/restart-cases.json). Each row's
# image is restart's monitor with BE_MVP_RESTART_TEST, a define for each
# of its switches, and their bits as its mask (src/mvp-restart.h), from
# the row's own header (each launch register the row's) and trees (each VS
# domain's script in its bootargs: check-restart.py dtb), with its
# expectation and its reference; a row whose name ends -off is built as the
# off copy is, the boundary off; a hooked row's image holds M11-7's hook,
# with the stores of scenarios/restart/breach-copy.json (tools/gen-breach.py
# --restart); a row that names a test scenario (M18-3c) takes that
# scenario's header, configuration, authority report, and expectation in
# place of restart's, its trees and tables restart's. restart-tests builds
# them. check builds and runs them (RESTART_TEST_CHECKS, below):
# restart-test-image-check checks each image, and restart-test-check runs
# every row under QEMU (tests/run-qemu.sh's restart-test/gcc/NAME runs,
# and NAME-MACHINE on each further machine of the row).
ifneq ($(filter restart,$(MVP_SCENARIOS)),)
RESTART_TESTS := $(MVP_DIR)/scenarios/restart/tests.json
RESTART_CHECK_PY := $(MVP_DIR)/tests/check-restart.py
RESTART_CHECK := $(PYTHON) -I -B $(RESTART_CHECK_PY)
RESTART_H := $(MVP_DIR)/src/mvp-restart.h
RESTART_ROWS := $(shell $(RESTART_CHECK) rows --tests $(RESTART_TESTS) \
	--restart $(RESTART_H))
$(if $(RESTART_ROWS),,$(error $(RESTART_TESTS) gives no rows))
RESTART_ROW_REFERENCES := $(BUILD)/restart-tests/references/gcc
# What the judge's build commands read: the declaration, the list of
# cases, the judge, restart's header, tests/check-io.py, whose tools the
# judge loads, and the hooked rows' tables of stores, whose M-mode counts
# a hooked expectation holds.
RESTART_ROW_TOOLS := $(RESTART_TESTS) $(MVP_DIR)/tests/restart-cases.json \
	$(RESTART_CHECK_PY) $(RESTART_H) $(MVP_DIR)/tests/check-io.py \
	$(MVP_DIR)/scenarios/restart/breach-copy.json \
	$(MVP_DIR)/scenarios/restart/breach.json
RESTART_COMMA := ,
# A row's token (check-restart.py rows: NAME:KIND:SWITCHES:MASK:MACHINES:
# HOOK:SCENARIO:DECLARATION) and its parts: field $(2)'s items as words
# (none for -).
restart_row_field = $(filter-out -,$(subst $(RESTART_COMMA), ,$(word \
	$(2),$(subst :, ,$(1)))))
restart_row_name = $(word 1,$(subst :, ,$(1)))
restart_row_off = $(filter %-off,$(call restart_row_name,$(1)))
restart_row_dir = $(BUILD)/gcc/restart-tests/$(call restart_row_name,$(1))
restart_row_gen = $(GEN)/restart/tests/$(call restart_row_name,$(1))
restart_row_dtb = $(call restart_row_gen,$(1))/mvp-guest-g$(2).dtb
restart_row_dtbs = $(call restart_row_dtb,$(1),0) $(call \
	restart_row_dtb,$(1),1)
restart_row_expect = $(call restart_row_gen,$(1))/expect/$(call \
	restart_row_name,$(1)).json
restart_row_reference = $(RESTART_ROW_REFERENCES)/$(call \
	restart_row_name,$(1)).json
restart_row_hook = $(call restart_row_field,$(1),6)
# The row's scenario: a test scenario's directory, or restart's own; the
# expectation that the row's is made from (its base: restart's, the off
# copy's for an -off row, or the test scenario's image's).
restart_row_scenario = $(call restart_row_field,$(1),7)
restart_row_base = $(if $(call restart_row_scenario,$(1)),$(call \
	restart_test_scenario_gen,$(call \
	restart_row_scenario,$(1))),$(RESTART_GEN))
restart_row_base_expect = $(call restart_row_base,$(1))/expect/restart$(if \
	$(call restart_row_scenario,$(1)),-$(call restart_row_scenario,$(1)))$(if \
	$(call restart_row_off,$(1)),-off).json
restart_row_flags = -iquote $(call restart_row_gen,$(1)) $(call \
	mgmt_hold_flags,$(RESTART_FLAGS),$(call restart_row_field,$(1),3)) \
	-DBE_MVP_RESTART_TEST $(addprefix -DBE_MVP_RESTART_TEST_,$(call \
	restart_row_field,$(1),3)) -DBE_MVP_RESTART_TEST_MASK=$(word 4,$(subst \
	:, ,$(1))) $(if $(call restart_row_hook,$(1)),-DBE_MVP_BREACH \
	-DBE_MVP_BREACH_DOMAIN=$(call restart_row_hook,$(1)))
restart_row_args = --tests $(RESTART_TESTS) --restart $(RESTART_H) \
	--row $(call restart_row_name,$(1))
restart_row_inputs = --kernel $(MVP_GUEST_IMAGE) --pinned0 $(RESTART_DTB0) \
	--pinned1 $(RESTART_DTB1) $(foreach d,0 1,--dtb$(d) $(call \
	restart_row_dtb,$(1),$(d)))
# A row's trees, its header's directory (with restart's mvp-config.c and
# authority report), its expectation, and its reference: $(1) its token.
define restart_row_rules
$(call restart_row_dtbs,$(1)): $(call \
		restart_row_gen,$(1))/mvp-guest-g%.dtb: \
		$(dir $(RESTART_DTB0))mvp-guest-g%-restart.dtb $(RESTART_ROW_TOOLS)
	mkdir -p $$(@D)
	rm -f -- $$@
	$$(RESTART_CHECK) dtb $(call restart_row_args,$(1)) --domain $$* \
		--pinned $$< --dtc $$(MVP_TOOL_dtc_command) --out $$@
$(addprefix $(call restart_row_gen,$(1))/,mvp-scenario.h mvp-config.c \
		authority-report.json) &: $(addprefix $(call \
		restart_row_base,$(1))/,mvp-scenario.h mvp-config.c \
		authority-report.json) $(MVP_GUEST_IMAGE) $(RESTART_DTB0) \
		$(RESTART_DTB1) $(call restart_row_dtbs,$(1)) $(RESTART_ROW_TOOLS)
	rm -f -- $(addprefix $(call restart_row_gen,$(1))/,mvp-scenario.h \
		mvp-config.c authority-report.json)
	$$(RESTART_CHECK) header $(call restart_row_args,$(1)) \
		--scenario-header $(call restart_row_base,$(1))/mvp-scenario.h \
		--config $(call restart_row_base,$(1))/mvp-config.c \
		--report $(call restart_row_base,$(1))/authority-report.json \
		$(call restart_row_inputs,$(1)) --out $(call restart_row_gen,$(1))
$(call restart_row_expect,$(1)): $(call \
		restart_row_base,$(1))/expect/SCENARIO.txt $(MVP_GUEST_IMAGE) \
		$(RESTART_DTB0) $(RESTART_DTB1) $(call restart_row_dtbs,$(1)) \
		$(RESTART_ROW_TOOLS)
	mkdir -p $$(@D)
	rm -f -- $$@
	$$(RESTART_CHECK) expect $(call restart_row_args,$(1)) \
		--expect $(call restart_row_base_expect,$(1)) $(call \
		restart_row_inputs,$(1)) --out $$@
$(call restart_row_reference,$(1)): $(call restart_row_expect,$(1)) \
		$(call restart_row_dir,$(1))/be-mvp.elf \
		$(call restart_row_dir,$(1))/be-mvp-boot.img \
		$(call restart_row_dtbs,$(1)) \
		$(call restart_row_gen,$(1))/authority-report.json
	$$(GEN_REFERENCE) --toolchain gcc --build-root $(BUILD) \
		--out $(RESTART_ROW_REFERENCES) --image $(call \
		restart_row_name,$(1)):$(call restart_row_expect,$(1)):$(call \
		restart_row_dir,$(1))/be-mvp.elf:$(call \
		restart_row_dir,$(1))/be-mvp-boot.img:$(MVP_GUEST_IMAGE):$(call \
		restart_row_dtb,$(1),0):$(call restart_row_dtb,$(1),1)
endef
# A hooked row's hook: its table, from its declaration (the row's, or row
# 5's breach-copy.json), the row's header, and VS domain 1's copied image
# and tree, beside that header before the link, and its plan and the
# oracle's words beside its ELF after it, against restart's descriptor's
# profile, or every row made for an -off row.
restart_row_declaration = $(MVP_DIR)/scenarios/restart/$(or $(call \
	restart_row_field,$(1),8),breach-copy).json
restart_row_hook_args = --declaration $(call restart_row_declaration,$(1)) \
	--layout $(MVP_DIR)/src/mvp-layout.h --header $(MVP_DIR)/src/mvp-breach.h \
	--domain $(call restart_row_hook,$(1)) --restart $(call \
	restart_row_gen,$(1))/mvp-scenario.h $(MVP_GUEST_IMAGE) $(call \
	restart_row_dtb,$(1),1)
restart_row_hook_inputs = $(call restart_row_declaration,$(1)) \
	$(BREACH_GEN) $(MVP_DIR)/src/mvp-layout.h $(MVP_DIR)/src/mvp-breach.h \
	$(call restart_row_gen,$(1))/mvp-scenario.h $(MVP_GUEST_IMAGE) $(call \
	restart_row_dtb,$(1),1)
define restart_row_hook_rules
$(call restart_row_gen,$(1))/mvp-breach-table.h: $(call \
		restart_row_hook_inputs,$(1))
	mkdir -p $$(@D)
	$$(PYTHON) -I -B $(BREACH_GEN) table $(call restart_row_hook_args,$(1)) \
		--out $$@
$(call restart_row_dir,$(1))/obj/mvp/mvp-breach.o: \
	$(call restart_row_gen,$(1))/mvp-breach-table.h
$(eval $(call mvp_monitor_object,$(call restart_row_dir,$(1)),gcc,$(call \
	restart_row_flags,$(1)),mvp-breach.c,$(call \
	restart_row_gen,$(1))/mvp-scenario.h))
$(eval $(call mvp_monitor_asm_object,$(call restart_row_dir,$(1)),gcc,$(call \
	restart_row_flags,$(1)),mvp-breach-arch.S))
$(call restart_row_dir,$(1))/breach-plan.json \
$(call restart_row_dir,$(1))/breach-words.json &: \
		$(call restart_row_dir,$(1))/be-mvp.elf \
		$(call restart_row_dir,$(1))/be-mvp.bin \
		$(call restart_row_dir,$(1))/be-mvp-boot.img \
		$(call restart_row_dtbs,$(1)) $(call restart_row_hook_inputs,$(1)) \
		$(call partition_descriptor,restart,restart)
	$$(PYTHON) -I -B $(BREACH_GEN) plan $(call restart_row_hook_args,$(1)) \
		$(if $(call restart_row_off,$(1)),--off,--descriptor $(call \
		partition_descriptor,restart,restart)) \
		--image $(call restart_row_name,$(1)) \
		--elf $(call restart_row_dir,$(1))/be-mvp.elf \
		--bin $(call restart_row_dir,$(1))/be-mvp.bin \
		--boot-img $(call restart_row_dir,$(1))/be-mvp-boot.img \
		--dtb0 $(call restart_row_dtb,$(1),0) \
		--dtb1 $(call restart_row_dtb,$(1),1) \
		--nm $$(MVP_TOOL_cross_nm_command) \
		--out $(call restart_row_dir,$(1))/breach-plan.json \
		--words $(call restart_row_dir,$(1))/breach-words.json
endef
$(foreach r,$(RESTART_ROWS),$(eval $(call restart_row_rules,$(r))))
$(foreach r,$(RESTART_ROWS),$(if $(call restart_row_hook,$(r)),$(eval $(call \
	restart_row_hook_rules,$(r)))))
$(foreach r,$(RESTART_ROWS),$(eval $(call restart_monitor,$(call \
	restart_row_dir,$(r)),gcc,$(if $(call restart_row_off,$(r)),,$(call \
	boundary_identity,restart,restart)),$(call restart_row_flags,$(r)),$(call \
	restart_row_gen,$(r))/mvp-scenario.h,$(call \
	restart_row_dtb,$(r),0),$(call restart_row_dtb,$(r),1),$(if $(call \
	restart_row_hook,$(r)),$(addprefix $(call restart_row_dir,$(r))/obj/mvp/,\
	mvp-breach.o mvp-breach-arch.o)))))
restart_row_files = $(call restart_row_dir,$(1))/be-mvp-boot.elf \
	$(call restart_row_dir,$(1))/be-mvp-boot.img $(call \
	restart_row_expect,$(1)) $(call restart_row_reference,$(1)) $(if $(call \
	restart_row_hook,$(1)),$(call restart_row_dir,$(1))/breach-plan.json)
.PHONY: restart-tests restart-test-image-check restart-test-check
restart-tests: $(foreach r,$(RESTART_ROWS),$(call restart_row_files,$(r)))
# Each test image's check (tests/check-image.py --restart-test: its row's
# switches against its mask, its hook against its expectation's, its trees
# as its expectation binds them), and the mutation test (the marker's word
# changed; the image under its row without each switch whose names that
# switch alone links; a hook's own defects) on eleven rows,
# each held at the parse to be a row: the first, t-canary; the controls of
# the most switches, c-canary-stop, c-seed-vssip, and c-copy-stop; a failed
# check's, t-fail-point; the off copy's EXTEND_LOG, c-log-off; a hooked
# image's, t-store-peer; c-order-first, a control built without
# BE_MVP_MGMT_HOLD (RELEASE.md's S-06); and, since the review of
# 2027-01-01, the rows of step 7's probe's three switches, t-files-short,
# c-files-odd, and c-files-sink, each image refused by the forms without
# its switch. The checker reads every scenario's partition report
# (IMAGE_CHECK), which partition-descriptors makes.
restart_row_spec = gcc:$(call restart_row_dir,$(1))/be-mvp.elf:$(call \
	restart_row_dir,$(1))/be-mvp.bin:$(call \
	restart_row_dir,$(1))/be-mvp-boot.elf:$(call \
	restart_row_dir,$(1))/be-mvp-boot.img
RESTART_ROW_NAMES := $(foreach r,$(RESTART_ROWS),$(call restart_row_name,$(r)))
RESTART_ROW_MUTATED := t-canary c-canary-stop c-seed-vssip c-copy-stop \
	t-fail-point c-log-off t-store-peer c-order-first t-files-short \
	c-files-odd c-files-sink
$(if $(filter-out $(RESTART_ROW_NAMES),$(RESTART_ROW_MUTATED)),$(error \
	$(RESTART_TESTS) has no row $(filter-out \
	$(RESTART_ROW_NAMES),$(RESTART_ROW_MUTATED))))
# One recipe line a row, each appending to the record, as remap's.
define restart_row_image_line
	set -o pipefail; $(IMAGE_CHECK) --base $(MVP_BASE) \
		--pins $(MVP_GUEST_PINS) --kernel $(MVP_GUEST_IMAGE) \
		--dtb0 $(call restart_row_dtb,$(1),0) --dtb1 $(call \
		restart_row_dtb,$(1),1) --expect $(call restart_row_expect,$(1)) \
		--report $(call restart_row_gen,$(1))/authority-report.json \
		--restart-test $(call restart_row_name,$(1)):$(word 3,$(subst \
		:, ,$(1))) \
		--image $(call restart_row_spec,$(1)) $(if $(filter $(call \
		restart_row_name,$(1)),$(RESTART_ROW_MUTATED)),--mutation-test \
		$(call restart_row_spec,$(1))) 2>&1 | \
		tee -a $(RECORDS)/image-check-restart-tests.txt

endef
restart-test-image-check: restart-tests partition-descriptors port-check
	mkdir -p $(RECORDS)
	rm -f -- $(RECORDS)/image-check-restart-tests.txt
	$(foreach r,$(RESTART_ROWS),$(call restart_row_image_line,$(r)))
# Every row under QEMU, one at a time: restart-test/gcc/NAME on k3-like,
# and NAME-MACHINE on each further machine that the row names
# (k3-like-smepmp as NAME-smepmp; an -off row's rva23 and plic), each
# boundary-on run's gate reading the partition checker's record of
# restart's tree; then the counts of the design's 5.5 (check-restart.py
# counts) over those runs and restart's own runs of the ordinary suite
# (qemu/suite: under check, this check's, qemu-test being a prerequisite
# then), each row's log reference among its inputs, recorded among the
# checks' records, whose last line is printed.
restart-test-check: restart-tests image firmware $(PARTITION_CHECK_RECORDS) \
		$(if $(filter check,$(MAKECMDGOALS)),qemu-test)
	mkdir -p $(RECORDS)
	rm -f -- $(RECORDS)/restart-counts.txt
	QEMU=$(QEMU) PYTHON=$(PYTHON) $(MVP_DIR)/tests/run-qemu.sh $(BUILD) \
		$(FIRMWARE_BIN) $(BUILD)/qemu/restart-tests $(foreach \
		r,$(RESTART_ROWS),$(foreach m,$(call restart_row_field,$(r),5),\
		restart-test/gcc/$(call restart_row_name,$(r))$(if $(filter-out \
		k3-like,$(m)),-$(patsubst k3-like-%,%,$(m)))))
	$(RESTART_CHECK) counts --tests $(RESTART_TESTS) --restart $(RESTART_H) \
		--expect $(RESTART_EXPECT_DIR)/restart.json \
		--runs $(BUILD)/qemu/restart-tests --own $(BUILD)/qemu/suite \
		--references $(RESTART_ROW_REFERENCES) \
		--out $(RECORDS)/restart-counts.txt
	tail -n 1 -- $(RECORDS)/restart-counts.txt
# Both join check, after remap's, before the budgets (whose images
# include the test images: RESTART_BUDGETS) and the evidence bundle,
# which follows the runs and the counts' record.
RESTART_TEST_CHECKS := restart-test-image-check restart-test-check
ifneq ($(filter check,$(MAKECMDGOALS)),)
evidence: $(RESTART_TEST_CHECKS)
endif
endif

# Item 191 (mvp/README.md): the management path's test rows, declared in
# scenarios/anchor/tests.json, which tests/check-mgmt.py reads, for the
# plain monitor and GCC alone. Each row's image is anchor's monitor with
# BE_MVP_MGMT_TEST, a define for each of its switches, and their bits as
# its mask (src/mvp-mgmt-test.h), from the row's own header (each launch
# register the row's) and trees (anchor's pinned trees with the init's
# arguments of restart's roles and the row's scripts: check-mgmt.py dtb),
# with its expectation and its reference. anchor-tests builds them;
# anchor-test-image-check checks each image; anchor-test-check runs each
# row under QEMU and judges each run; the budgets measure them.
ifneq ($(MVP_MONITOR),cheri)
ANCHOR_TESTS := $(MVP_DIR)/scenarios/anchor/tests.json
ANCHOR_TEST_CHECK_PY := $(MVP_DIR)/tests/check-mgmt.py
ANCHOR_TEST_CHECK := $(PYTHON) -I -B $(ANCHOR_TEST_CHECK_PY)
ANCHOR_TEST_H := $(MVP_DIR)/src/mvp-mgmt-test.h
ANCHOR_TEST_ROWS := $(shell $(ANCHOR_TEST_CHECK) rows --tests \
	$(ANCHOR_TESTS) --mgmt $(ANCHOR_TEST_H))
$(if $(ANCHOR_TEST_ROWS),,$(error $(ANCHOR_TESTS) gives no rows))
ANCHOR_TEST_REFERENCES := $(BUILD)/anchor-tests/references/gcc
# What the judge's build commands read: the declaration, the judge, the
# switches' header, and tests/check-io.py and tests/check-restart.py,
# whose tools the judge loads; and its expect, tests/check-capture.py,
# with src/mvp.h, whose console line it reads (ANCHOR_TEST_LINE: a long
# command line's template is its first piece).
ANCHOR_TEST_TOOLS := $(ANCHOR_TESTS) $(ANCHOR_TEST_CHECK_PY) \
	$(ANCHOR_TEST_H) $(MVP_DIR)/tests/check-io.py \
	$(MVP_DIR)/tests/check-restart.py
ANCHOR_TEST_LINE := $(MVP_DIR)/tests/check-capture.py $(MVP_DIR)/src/mvp.h
ANCHOR_TEST_COMMA := ,
# A row's token (check-mgmt.py rows: NAME:KIND:SWITCHES:MASK) and its
# parts; $(2) a VS domain.
anchor_test_name = $(word 1,$(subst :, ,$(1)))
anchor_test_switches = $(subst $(ANCHOR_TEST_COMMA), ,$(word 3,$(subst \
	:, ,$(1))))
anchor_test_dir = $(BUILD)/gcc/anchor-tests/$(call anchor_test_name,$(1))
anchor_test_gen = $(ANCHOR_GEN)/tests/$(call anchor_test_name,$(1))
anchor_test_dtb = $(call anchor_test_gen,$(1))/mvp-guest-g$(2).dtb
anchor_test_dtbs = $(call anchor_test_dtb,$(1),0) $(call \
	anchor_test_dtb,$(1),1)
anchor_test_expect = $(call anchor_test_gen,$(1))/expect/$(call \
	anchor_test_name,$(1)).json
anchor_test_reference = $(ANCHOR_TEST_REFERENCES)/$(call \
	anchor_test_name,$(1)).json
anchor_test_flags = -iquote $(call anchor_test_gen,$(1)) $(call \
	mgmt_hold_flags,$(ANCHOR_FLAGS),$(call anchor_test_switches,$(1))) \
	-DBE_MVP_MGMT_TEST $(addprefix -DBE_MVP_MGMT_TEST_,$(call \
	anchor_test_switches,$(1))) -DBE_MVP_MGMT_TEST_MASK=$(word 4,$(subst \
	:, ,$(1)))
anchor_test_args = --tests $(ANCHOR_TESTS) --mgmt $(ANCHOR_TEST_H) \
	--row $(call anchor_test_name,$(1))
anchor_test_inputs = --scenario-header $(ANCHOR_SCENARIO_H) \
	--kernel $(MVP_GUEST_IMAGE) --pinned0 $(ANCHOR_DTB0) \
	--pinned1 $(ANCHOR_DTB1) $(foreach d,0 1,--dtb$(d) $(call \
	anchor_test_dtb,$(1),$(d)))
# A row's trees, its header's directory (with anchor's mvp-config.c and
# authority report), its expectation, and its reference: $(1) its token.
define anchor_test_rules
$(call anchor_test_dtbs,$(1)): $(call \
		anchor_test_gen,$(1))/mvp-guest-g%.dtb: \
		$(dir $(ANCHOR_DTB0))mvp-guest-g%-anchor.dtb $(ANCHOR_TEST_TOOLS)
	mkdir -p $$(@D)
	rm -f -- $$@
	$$(ANCHOR_TEST_CHECK) dtb $(call anchor_test_args,$(1)) --domain $$* \
		--pinned $$< --dtc $$(MVP_TOOL_dtc_command) --out $$@
$(addprefix $(call anchor_test_gen,$(1))/,mvp-scenario.h mvp-config.c \
		authority-report.json) &: $(ANCHOR_SCENARIO_H) \
		$(ANCHOR_GEN)/mvp-config.c $(ANCHOR_REPORT) $(MVP_GUEST_IMAGE) \
		$(ANCHOR_DTB0) $(ANCHOR_DTB1) $(call anchor_test_dtbs,$(1)) \
		$(ANCHOR_TEST_TOOLS)
	rm -f -- $(addprefix $(call anchor_test_gen,$(1))/,mvp-scenario.h \
		mvp-config.c authority-report.json)
	$$(ANCHOR_TEST_CHECK) header $(call anchor_test_args,$(1)) \
		$(call anchor_test_inputs,$(1)) --config $(ANCHOR_GEN)/mvp-config.c \
		--report $(ANCHOR_REPORT) --out $(call anchor_test_gen,$(1))
$(call anchor_test_expect,$(1)): $(ANCHOR_EXPECT) $(ANCHOR_SCENARIO_H) \
		$(MVP_GUEST_IMAGE) $(ANCHOR_DTB0) $(ANCHOR_DTB1) \
		$(call anchor_test_dtbs,$(1)) $(ANCHOR_TEST_TOOLS) \
		$(ANCHOR_TEST_LINE)
	mkdir -p $$(@D)
	rm -f -- $$@
	$$(ANCHOR_TEST_CHECK) expect $(call anchor_test_args,$(1)) \
		$(call anchor_test_inputs,$(1)) \
		--expect $(ANCHOR_EXPECT_DIR)/anchor.json --out $$@
$(call anchor_test_reference,$(1)): $(call anchor_test_expect,$(1)) \
		$(call anchor_test_dir,$(1))/be-mvp.elf \
		$(call anchor_test_dir,$(1))/be-mvp-boot.img \
		$(call anchor_test_dtbs,$(1)) \
		$(call anchor_test_gen,$(1))/authority-report.json
	$$(GEN_REFERENCE) --toolchain gcc --build-root $(BUILD) \
		--out $(ANCHOR_TEST_REFERENCES) --image $(call \
		anchor_test_name,$(1)):$(call anchor_test_expect,$(1)):$(call \
		anchor_test_dir,$(1))/be-mvp.elf:$(call \
		anchor_test_dir,$(1))/be-mvp-boot.img:$(MVP_GUEST_IMAGE):$(call \
		anchor_test_dtb,$(1),0):$(call anchor_test_dtb,$(1),1)
$(call anchor_test_dir,$(1))/obj/mvp/mvp-runtime.o: $(ANCHOR_TEST_H)
endef
$(foreach r,$(ANCHOR_TEST_ROWS),$(eval $(call anchor_test_rules,$(r))))
$(foreach r,$(ANCHOR_TEST_ROWS),$(eval $(call mvp_monitor,$(call \
	anchor_test_dir,$(r)),gcc,$(call anchor_test_flags,$(r)),,$(call \
	anchor_test_gen,$(r))/mvp-scenario.h,,,$(call \
	boundary_identity,anchor,anchor))))
$(foreach r,$(ANCHOR_TEST_ROWS),$(eval $(call mvp_boot,$(call \
	anchor_test_dir,$(r)),gcc,$(BOOT_TEXT_OFFSET),$(call \
	anchor_test_dir,$(r))/be-mvp.bin,$(MVP_GUEST_IMAGE),$(call \
	anchor_test_dtb,$(r),0),$(call anchor_test_dtb,$(r),1),$(call \
	boundary_shim,anchor,anchor))))
anchor_test_files = $(call anchor_test_dir,$(1))/be-mvp-boot.elf \
	$(call anchor_test_dir,$(1))/be-mvp-boot.img \
	$(call anchor_test_expect,$(1)) $(call anchor_test_reference,$(1))
.PHONY: anchor-tests anchor-test-image-check anchor-test-check
anchor-tests: $(foreach r,$(ANCHOR_TEST_ROWS),$(call anchor_test_files,$(r)))
# Each test image's check (tests/check-image.py --mgmt-test: its row's
# switches against its mask; the park's rules, which a control's image,
# built without the park, must fail as a resume before any check of the
# hart's phase; its trees as its expectation binds them), and the
# mutation test on a row of each kind, each held at the parse to be a
# row: t-crossing-pause and its control, c-crossing-pause, and
# c-order-first-pause, a control built without BE_MVP_MGMT_HOLD
# (RELEASE.md's S-06). The checker reads every scenario's partition
# report (IMAGE_CHECK), which partition-descriptors makes.
anchor_test_spec = gcc:$(call anchor_test_dir,$(1))/be-mvp.elf:$(call \
	anchor_test_dir,$(1))/be-mvp.bin:$(call \
	anchor_test_dir,$(1))/be-mvp-boot.elf:$(call \
	anchor_test_dir,$(1))/be-mvp-boot.img
ANCHOR_TEST_NAMES := $(foreach r,$(ANCHOR_TEST_ROWS),$(call \
	anchor_test_name,$(r)))
ANCHOR_TEST_MUTATED := t-crossing-pause c-crossing-pause c-order-first-pause
$(if $(filter-out $(ANCHOR_TEST_NAMES),$(ANCHOR_TEST_MUTATED)),$(error \
	$(ANCHOR_TESTS) has no row $(filter-out \
	$(ANCHOR_TEST_NAMES),$(ANCHOR_TEST_MUTATED))))
# One recipe line a row, each appending to the record, as restart's.
define anchor_test_image_line
	set -o pipefail; $(IMAGE_CHECK) --base $(MVP_BASE) \
		--pins $(MVP_GUEST_PINS) --kernel $(MVP_GUEST_IMAGE) \
		--dtb0 $(call anchor_test_dtb,$(1),0) --dtb1 $(call \
		anchor_test_dtb,$(1),1) --expect $(call anchor_test_expect,$(1)) \
		--report $(call anchor_test_gen,$(1))/authority-report.json \
		--mgmt-test $(call anchor_test_name,$(1)):$(word 3,$(subst \
		:, ,$(1))) \
		--image $(call anchor_test_spec,$(1)) $(if $(filter $(call \
		anchor_test_name,$(1)),$(ANCHOR_TEST_MUTATED)),--mutation-test \
		$(call anchor_test_spec,$(1))) 2>&1 | \
		tee -a $(RECORDS)/image-check-anchor-tests.txt

endef
anchor-test-image-check: anchor-tests partition-descriptors port-check
	mkdir -p $(RECORDS)
	rm -f -- $(RECORDS)/image-check-anchor-tests.txt
	$(foreach r,$(ANCHOR_TEST_ROWS),$(call anchor_test_image_line,$(r)))
# Each row under QEMU (tests/run-qemu.sh's anchor-test/gcc/NAME, on
# te-poc's k3-like row), each boundary-on run's gate reading the partition
# checker's record of anchor's tree, and each run judged by the rows' judge
# (tests/check-mgmt.py judge).
anchor-test-check: anchor-tests image firmware $(PARTITION_CHECK_RECORDS)
	QEMU=$(QEMU) PYTHON=$(PYTHON) $(MVP_DIR)/tests/run-qemu.sh $(BUILD) \
		$(FIRMWARE_BIN) $(BUILD)/qemu/anchor-tests $(addprefix \
		anchor-test/gcc/,$(ANCHOR_TEST_NAMES))
# Both join check, after restart's, before the budgets (whose images
# include the test images: ANCHOR_TEST_BUDGETS) and the evidence bundle,
# which follows the runs.
ANCHOR_TEST_CHECKS := anchor-test-image-check anchor-test-check
ifneq ($(filter check,$(MAKECMDGOALS)),)
evidence: $(ANCHOR_TEST_CHECKS)
endif
# The budgets measure the test images too (ANCHOR_TEST_BUDGETS), as
# restart's.
ANCHOR_TEST_BUDGETS = $(foreach r,$(ANCHOR_TEST_ROWS),--image \
	gcc/anchor-test/$(call anchor_test_name,$(r)):$(call \
	anchor_test_dir,$(r))/be-mvp.elf:$(call \
	anchor_test_dir,$(r))/be-mvp.bin:$(call \
	anchor_test_dir,$(r))/be-mvp-boot.img)
budgets: anchor-tests
endif

# M11-7: tests/run-qemu.sh, tests/session-typist.py, and
# tests/uboot-rehearsal.sh admit a boundary-on run's tree only by the
# checker's record of it (tests/check-boundary.py gate); the board tools'
# dry run boots k3-like's row with a stand-in QEMU.
qemu-test sessions uboot-rehearsal run-tool-check: $(PARTITION_CHECK_RECORDS)

# --- the boundary's own negatives (M11-7; planning/mvp-m11-plan.md, D-10)
# Each negative's tree (tests/boundary-negatives.py tree): two-guests'
# plain tree, of PARTITION_CONTROL_HART's step, by one named edit,
# compiled as the backend compiles, or (M11-8) boundary-control-absent's,
# the backend's step-1 render of the pair as it is; its tables, the
# pair's, but boundary-no-window's and boundary-control-no-mailbox's,
# which the backend makes from that negative's descriptor, and
# boundary-control-absent's, the step-1 render's; and its record, which
# names the tree's step, the independent
# checker's refusal of that tree with the checker's reason. The run
# harness admits a refused tree only for the run that declares that
# negative and that reason (tests/check-boundary.py gate, A-9). $(1)
# negative
BOUNDARY_NEGATIVES := $(if $(filter on,$(MVP_BOUNDARY)),boundary-no-identity \
	boundary-identity boundary-two-narrow boundary-wrong-boot \
	boundary-no-list boundary-no-window boundary-no-cold-boot \
	$(if $(filter confined,$(PARTITION_CONTROL_HART)),\
	boundary-control-absent boundary-control-no-list \
	boundary-control-wrong-boot boundary-control-two-narrow \
	boundary-control-no-mailbox))
# Their trees' own descriptors (the backend's tables from them), and the
# one whose tree is the step-1 render.
NEGATIVE_DESCRIPTORS := boundary-no-window boundary-control-no-mailbox
NEGATIVE_STEP_ONE := boundary-control-absent
# The negatives' runs (two-guests' variants of the same names, and
# boundary-absent under the firmware without the extension); every
# negative but boundary-no-cold-boot, which no run may boot.
BOUNDARY_NEGATIVE_RUNS := $(if $(BOUNDARY_NEGATIVES),boundary-absent \
	$(filter-out boundary-no-cold-boot,$(BOUNDARY_NEGATIVES)))
BOUNDARY_NEGATIVES_TOOL := $(MVP_DIR)/tests/boundary-negatives.py
negative_dir = $(BUILD)/partition/two-guests/negatives/$(1)
negative_record = $(call negative_dir,$(1))/record.json
PARTITION_CHECK_ARGS_two-guests = $(PARTITION_CHECK) \
	--descriptor $(call partition_descriptor,two-guests,two-guests) \
	--partition-authority $(PARTITION_AUTHORITY_two-guests) \
	--scenario $(MVP_DIR)/scenarios/two-guests/scenario.json \
	--layout $(MVP_DIR)/src/mvp-layout.h --base-dts $(PARTITION_BASE_plain) \
	--firmware-elf $(FIRMWARE_ELF) \
	--image-elf $(call partition_elf,two-guests,gcc,two-guests) \
	--nm $(MVP_TOOL_cross_nm_command) \
	--readelf $(MVP_TOOL_cross_readelf_command) \
	--control-hart $(PARTITION_CONTROL_HART)
define boundary_negative_rule
$(call negative_dir,$(1))/$(1).dtb $(call negative_dir,$(1))/$(1)-pmp.json \
$(call negative_record,$(1)) &: $(BOUNDARY_NEGATIVES_TOOL) \
		$(PARTITION_BACKEND) $(PARTITION_CHECK) \
		$(call partition_backend_dts,two-guests,two-guests,plain) \
		$(call partition_backend_pmp,two-guests,two-guests,plain) \
		$(call partition_descriptor,two-guests,two-guests) \
		$(PARTITION_AUTHORITY_two-guests) $(PARTITION_BASE_plain) \
		$(PARTITION_WARN_plain) $(FIRMWARE_ELF) \
		$(call partition_elf,two-guests,gcc,two-guests) \
		$(MVP_DIR)/scenarios/two-guests/scenario.json \
		$(MVP_DIR)/src/mvp-layout.h $(MVP_BOUNDARY_STAMP)
	rm -rf -- $(call negative_dir,$(1))
	$(if $(filter $(NEGATIVE_STEP_ONE),$(1)),$$(PYTHON) -I -B \
		$(PARTITION_BACKEND) \
		--descriptor $(call partition_descriptor,two-guests,two-guests) \
		--base-dts $(PARTITION_BASE_plain) \
		--base-warnings $(PARTITION_WARN_plain) \
		--firmware-elf $(FIRMWARE_ELF) --dtc $$(MVP_TOOL_dtc_command) \
		--nm $$(MVP_TOOL_cross_nm_command) \
		--readelf $$(MVP_TOOL_cross_readelf_command) \
		--control-hart boot --out $(call negative_dir,$(1))/step-1)
	$$(PYTHON) -I -B $(BOUNDARY_NEGATIVES_TOOL) tree --name $(1) \
		--dts $(if $(filter $(NEGATIVE_STEP_ONE),$(1)),$(call \
		negative_dir,$(1))/step-1/two-guests.dts,$(call \
		partition_backend_dts,two-guests,two-guests,plain)) \
		--include $(PARTITION_BASE_DIR) --dtc $$(MVP_TOOL_dtc_command) \
		--descriptor $(call partition_descriptor,two-guests,two-guests) \
		--authority $(PARTITION_AUTHORITY_two-guests) \
		--out $(call negative_dir,$(1))
	$(if $(filter $(NEGATIVE_DESCRIPTORS),$(1)),$$(PYTHON) -I -B \
		$(PARTITION_BACKEND) \
		--descriptor $(call negative_dir,$(1))/descriptor.json \
		--base-dts $(PARTITION_BASE_plain) \
		--base-warnings $(PARTITION_WARN_plain) \
		--firmware-elf $(FIRMWARE_ELF) --dtc $$(MVP_TOOL_dtc_command) \
		--nm $$(MVP_TOOL_cross_nm_command) \
		--readelf $$(MVP_TOOL_cross_readelf_command) \
		--control-hart $(PARTITION_CONTROL_HART) \
		--out $(call negative_dir,$(1))/backend && cp -- \
		$(call negative_dir,$(1))/backend/two-guests-pmp.json,cp -- \
		$(if $(filter $(NEGATIVE_STEP_ONE),$(1)),$(call \
		negative_dir,$(1))/step-1/two-guests-pmp.json,$(call \
		partition_backend_pmp,two-guests,two-guests,plain))) \
		$(call negative_dir,$(1))/$(1)-pmp.json
	$$(PYTHON) -I -B $(BOUNDARY_NEGATIVES_TOOL) record --name $(1) \
		--image two-guests --control-hart $(if $(filter \
		$(NEGATIVE_STEP_ONE),$(1)),boot,$(PARTITION_CONTROL_HART)) \
		--dtb $(call negative_dir,$(1))/$(1).dtb \
		--tables $(call negative_dir,$(1))/$(1)-pmp.json \
		--out $(call negative_record,$(1)) -- \
		$$(PYTHON) -I -B $$(PARTITION_CHECK_ARGS_two-guests)
endef
$(foreach n,$(BOUNDARY_NEGATIVES),$(eval $(call \
	boundary_negative_rule,$(n))))
BOUNDARY_NEGATIVE_RECORDS := $(foreach n,$(BOUNDARY_NEGATIVES),\
	$(call negative_record,$(n)))
# The tool's self-test, then the gate on every record against every
# negative run's declaration and two-guests' own: each record admitted for
# its own run alone, boundary-no-cold-boot's for none.
.PHONY: boundary-negatives-check
boundary-negatives-check: $(BOUNDARY_NEGATIVE_RECORDS) $(MVP_EXPECT)
	$(PYTHON) -I -B $(BOUNDARY_NEGATIVES_TOOL) --self-test \
		--scratch $(TMPDIR)/boundary-negatives-self-test
	$(if $(BOUNDARY_NEGATIVES),$(PYTHON) -I -B $(BOUNDARY_NEGATIVES_TOOL) \
		gates --checker $(MVP_DIR)/tests/check-boundary.py \
		--expect-dir $(MVP_SCENARIO_GEN_two-guests)/expect \
		$(foreach r,two-guests $(BOUNDARY_NEGATIVE_RUNS),--run $(r)) \
		$(foreach n,$(BOUNDARY_NEGATIVES),--negative \
		$(n):$(call negative_dir,$(n))))
qemu-test: $(if $(BOUNDARY_NEGATIVES),boundary-negatives-check \
	firmware-no-boundary)
# The board tools' dry run runs boundary-two-narrow's row under that
# negative's tree, admitted by its record, then refused with the tree
# changed (its boundary-gate case, A-9).
run-tool-check: $(BOUNDARY_NEGATIVE_RECORDS)

# --- the hostile-monitor hook (M11-7)
# Each breach image's table (tools/gen-breach.py table), its two hook
# objects, built with its own flags beside its runtime objects, and, after
# the link, its plan and the oracle's words (plan), which check a
# boundary-on image's rows against its descriptor's profile first. $(1)
# image
define mvp_breach_table
$(call breach_table_dir,$(1))/mvp-breach-table.h: \
		$(call breach_declaration,$(1)) \
		$(BREACH_GEN) $(MVP_DIR)/src/mvp-layout.h \
		$(MVP_DIR)/src/mvp-breach.h
	mkdir -p $$(@D)
	$$(PYTHON) -I -B $(BREACH_GEN) table \
		--declaration $(call breach_declaration,$(1)) \
		--layout $(MVP_DIR)/src/mvp-layout.h \
		--header $(MVP_DIR)/src/mvp-breach.h \
		--domain $(BREACH_DOMAIN_$(1)) \
		$(if $(filter %-off,$(1)),--discriminate) --out $$@
endef
# $(1) toolchain, $(2) image
define mvp_breach_objects
$(BUILD)/variants/$(1)/$(2)/obj/mvp/mvp-breach.o: $(MVP_DIR)/src/mvp-breach.c \
		$(MVP_RUNTIME_HEADERS) $(ANCHOR_SCENARIO_H) \
		$(call breach_table_dir,$(2))/mvp-breach-table.h $(PORT_STAMP)
	mkdir -p $$(@D)
	$$(CC_$(1)) $$(TARGET_FLAGS) $$(MVP_OPT) $(ANCHOR_FLAGS) \
		$(call breach_flags,$(2)) -c $$< -o $$@
$(BUILD)/variants/$(1)/$(2)/obj/mvp/mvp-breach-arch.o: \
		$(MVP_DIR)/src/mvp-breach-arch.S $(MVP_DIR)/src/mvp-breach.h \
		$(MVP_DIR)/src/mvp-layout.h $(PORT_STAMP)
	mkdir -p $$(@D)
	$$(CC_$(1)) $$(TARGET_FLAGS) $(call breach_flags,$(2)) -c $$< -o $$@
$(BUILD)/variants/$(1)/$(2)/breach-plan.json \
$(BUILD)/variants/$(1)/$(2)/breach-words.json &: \
		$(BUILD)/variants/$(1)/$(2)/be-mvp.elf \
		$(BUILD)/variants/$(1)/$(2)/be-mvp.bin \
		$(BUILD)/variants/$(1)/$(2)/be-mvp-boot.img $(ANCHOR_DTB0) \
		$(ANCHOR_DTB1) $(call breach_declaration,$(2)) $(BREACH_GEN) \
		$(MVP_DIR)/src/mvp-layout.h $(MVP_DIR)/src/mvp-breach.h \
		$(if $(filter %-off,$(2)),,$(call partition_descriptor,anchor,$(2)))
	$$(PYTHON) -I -B $(BREACH_GEN) plan \
		--declaration $(call breach_declaration,$(2)) \
		--layout $(MVP_DIR)/src/mvp-layout.h \
		--header $(MVP_DIR)/src/mvp-breach.h \
		--domain $(BREACH_DOMAIN_$(2)) \
		$(if $(filter %-off,$(2)),--discriminate,--descriptor \
		$(call partition_descriptor,anchor,$(2))) --image $(2) \
		--elf $(BUILD)/variants/$(1)/$(2)/be-mvp.elf \
		--bin $(BUILD)/variants/$(1)/$(2)/be-mvp.bin \
		--boot-img $(BUILD)/variants/$(1)/$(2)/be-mvp-boot.img \
		--dtb0 $(ANCHOR_DTB0) --dtb1 $(ANCHOR_DTB1) \
		--nm $$(MVP_TOOL_cross_nm_command) \
		--out $(BUILD)/variants/$(1)/$(2)/breach-plan.json \
		--words $(BUILD)/variants/$(1)/$(2)/breach-words.json
endef
$(foreach v,$(MVP_BREACH_VARIANTS) $(MVP_BREACH_OFF),$(eval $(call \
	mvp_breach_table,$(v))))
$(foreach t,$(VARIANT_TOOLCHAINS),$(foreach v,$(MVP_BREACH_VARIANTS) \
	$(MVP_BREACH_OFF),$(eval $(call mvp_breach_objects,$(t),$(v)))))
MVP_BREACH_PLANS := $(foreach t,$(VARIANT_TOOLCHAINS),$(foreach \
	v,$(MVP_BREACH_VARIANTS) $(MVP_BREACH_OFF),\
	$(BUILD)/variants/$(t)/$(v)/breach-plan.json))
.PHONY: breach-plans
breach-plans: $(MVP_BREACH_PLANS)
qemu-test: breach-plans

# The payload variant's kernel: magic2 "RSC\x05" becomes "RSC\0".
$(BUILD)/variants/payload/Image: $(MVP_GUEST_IMAGE) $(MVP_DIR)/tools/gen-payload.py
	mkdir -p $(@D)
	$(PYTHON) -B $(MVP_DIR)/tools/gen-payload.py alter-magic2 $< $@

image: $(foreach t,$(IMAGE_TOOLCHAINS),$(MVP_ELF_$(t)) $(MVP_BIN_$(t)) \
	$(MVP_BOOT_ELF_$(t)) $(MVP_BOOT_IMG_$(t)) $(TE_POC_ELF_$(t)) \
	$(TE_POC_BIN_$(t)) $(TE_POC_BOOT_ELF_$(t)) $(TE_POC_BOOT_IMG_$(t))) \
	$(ANCHOR_IMAGES) $(IO_SERVICE_IMAGES) $(REMAP_IMAGES)

# The QEMU-only copies of the scenario images, which the U-Boot rehearsal
# boots (planning/mvp-m5-plan.md, "The U-Boot rehearsal in QEMU (M5-3)");
# any other board image's copy builds on request. image-check checks each
# against its board image (tests/check-image.py --qemu-image).
MVP_QEMU_IMAGE_DIRS = $(foreach t,$(IMAGE_TOOLCHAINS),$(BUILD)/$(t) \
	$(TE_POC_DIR_$(t)) $(ANCHOR_DIR_$(t)))
.PHONY: qemu-images qemu-image-check
qemu-images: $(addsuffix /be-mvp-boot-qemu.img,$(MVP_QEMU_IMAGE_DIRS))

qemu-image-check: qemu-images
	mkdir -p $(RECORDS)
	set -o pipefail; $(IMAGE_CHECK) $(IMAGE_CHECK_ARGS) \
		$(foreach d,$(MVP_QEMU_IMAGE_DIRS),--qemu-image \
		$(d)/be-mvp-boot-qemu.img --board-image $(d)/be-mvp-boot.img) \
		2>&1 | tee $(RECORDS)/qemu-image-check.txt

image-check: qemu-image-check

# ----------------------------------------------------------- image check
# tests/check-image.py: the MVP profile for each image, with the scenario's
# binding, then the checker's own mutation test against each: M0's
# two-guests images, then the te-poc images with te-poc's DTBs, its
# expectation, and its authority report (the linked channel record and
# configuration identity, and the injection helper's one call site).
IMAGE_CHECK_ARGS = --pins $(MVP_GUEST_PINS) --kernel $(MVP_GUEST_IMAGE) \
	--dtb0 $(MVP_GUEST_DTB_G0) --dtb1 $(MVP_GUEST_DTB_G1)
TE_POC_CHECK_ARGS = --pins $(MVP_GUEST_PINS) --kernel $(MVP_GUEST_IMAGE) \
	--dtb0 $(MVP_GUEST_DTB_G0_TE_POC) --dtb1 $(MVP_GUEST_DTB_G1_TE_POC) \
	--expect $(TE_POC_EXPECT_DIR)/te-poc.json --report $(TE_POC_REPORT)
image_spec = $(1):$(MVP_ELF_$(1)):$(MVP_BIN_$(1)):$(MVP_BOOT_ELF_$(1)):$(MVP_BOOT_IMG_$(1))
te_poc_spec = $(1):$(TE_POC_ELF_$(1)):$(TE_POC_BIN_$(1)):$(TE_POC_BOOT_ELF_$(1)):$(TE_POC_BOOT_IMG_$(1))
probe_spec = $(1):$(2):$(BUILD)/probes/$(2)/$(1)/be-mvp.elf:$(BUILD)/probes/$(2)/$(1)/be-mvp.bin:$(BUILD)/probes/$(2)/$(1)/be-mvp-boot.elf:$(BUILD)/probes/$(2)/$(1)/be-mvp-boot.img

image-check: image port-check $(MVP_EXPECT) $(TE_POC_EXPECT) $(ANCHOR_EXPECT)
	mkdir -p $(RECORDS)
	set -o pipefail; $(IMAGE_CHECK) --base $(MVP_BASE) $(IMAGE_CHECK_ARGS) \
		--expect $(MVP_SCENARIO_EXPECT) \
		$(foreach t,$(IMAGE_TOOLCHAINS),--image $(call image_spec,$(t))) \
		2>&1 | tee $(RECORDS)/image-check.txt
	set -o pipefail; { $(foreach t,$(IMAGE_TOOLCHAINS),$(IMAGE_CHECK) \
		$(IMAGE_CHECK_ARGS) --mutation-test $(call image_spec,$(t)) &&) \
		true; } 2>&1 | tee -a $(RECORDS)/image-check.txt
	set -o pipefail; $(IMAGE_CHECK) --base $(MVP_BASE) $(TE_POC_CHECK_ARGS) \
		$(foreach t,$(IMAGE_TOOLCHAINS),--image $(call te_poc_spec,$(t))) \
		2>&1 | tee -a $(RECORDS)/image-check.txt
	set -o pipefail; { $(foreach t,$(IMAGE_TOOLCHAINS),$(IMAGE_CHECK) \
		$(TE_POC_CHECK_ARGS) --mutation-test $(call te_poc_spec,$(t)) &&) \
		true; } 2>&1 | tee -a $(RECORDS)/image-check.txt
	set -o pipefail; $(IMAGE_CHECK) --base $(MVP_BASE) $(ANCHOR_CHECK_ARGS) \
		$(foreach t,$(IMAGE_TOOLCHAINS),--image $(call anchor_spec,$(t))) \
		2>&1 | tee -a $(RECORDS)/image-check.txt
	set -o pipefail; { $(foreach t,$(IMAGE_TOOLCHAINS),$(IMAGE_CHECK) \
		$(ANCHOR_CHECK_ARGS) --mutation-test $(call anchor_spec,$(t)) &&) \
		true; } 2>&1 | tee -a $(RECORDS)/image-check.txt

# M15-3d: io-service's images, with its trees (its owner's additions,
# planning/mvp-m15-design.md, 4.3), its expectation, and its authority
# report (its pages and its unit), and its monitor's own rules (the poll's
# accesses, U2; hart 0's undoing, U6), once it is built.
ifneq ($(filter io-service,$(MVP_SCENARIOS)),)
IO_SERVICE_CHECK_ARGS = --pins $(MVP_GUEST_PINS) --kernel $(MVP_GUEST_IMAGE) \
	--dtb0 $(IO_SERVICE_DTB0) --dtb1 $(IO_SERVICE_DTB1) \
	--expect $(IO_SERVICE_EXPECT_DIR)/io-service.json \
	--report $(IO_SERVICE_REPORT)
io_service_spec = $(1):$(IO_SERVICE_ELF_$(1)):$(IO_SERVICE_BIN_$(1)):$(IO_SERVICE_BOOT_ELF_$(1)):$(IO_SERVICE_BOOT_IMG_$(1))
.PHONY: io-service-image-check
io-service-image-check: image port-check $(IO_SERVICE_EXPECT)
	mkdir -p $(RECORDS)
	set -o pipefail; $(IMAGE_CHECK) --base $(MVP_BASE) \
		$(IO_SERVICE_CHECK_ARGS) \
		$(foreach t,$(IMAGE_TOOLCHAINS),--image $(call io_service_spec,$(t))) \
		2>&1 | tee $(RECORDS)/image-check-io-service.txt
	set -o pipefail; { $(foreach t,$(IMAGE_TOOLCHAINS),$(IMAGE_CHECK) \
		$(IO_SERVICE_CHECK_ARGS) --mutation-test \
		$(call io_service_spec,$(t)) &&) \
		true; } 2>&1 | tee -a $(RECORDS)/image-check-io-service.txt
image-check: io-service-image-check
endif

# M16: remap's images, with its trees, its expectation (its protocol), and
# its authority report, once it is built; each toolchain's mvp-hartmain.o
# and mvp-runtime.o for the image checker's rule on merged sections
# (--objects, named for the toolchains that each run checks).
ifneq ($(filter remap,$(MVP_SCENARIOS)),)
REMAP_CHECK_ARGS = --pins $(MVP_GUEST_PINS) --kernel $(MVP_GUEST_IMAGE) \
	--dtb0 $(MVP_GUEST_DTB_G0_REMAP) --dtb1 $(MVP_GUEST_DTB_G1_REMAP) \
	--expect $(REMAP_EXPECT_DIR)/remap.json --report $(REMAP_REPORT)
remap_spec = $(1):$(REMAP_ELF_$(1)):$(REMAP_BIN_$(1)):$(REMAP_BOOT_ELF_$(1)):$(REMAP_BOOT_IMG_$(1))
remap_objects = --objects $(1):$(REMAP_DIR_$(1))/obj/mvp/mvp-hartmain.o:$(REMAP_DIR_$(1))/obj/mvp/mvp-runtime.o
.PHONY: remap-image-check
remap-image-check: image port-check $(REMAP_EXPECT)
	mkdir -p $(RECORDS)
	set -o pipefail; $(IMAGE_CHECK) --base $(MVP_BASE) $(REMAP_CHECK_ARGS) \
		$(foreach t,$(IMAGE_TOOLCHAINS),--image $(call remap_spec,$(t)) \
		$(call remap_objects,$(t))) 2>&1 | tee $(RECORDS)/image-check-remap.txt
	set -o pipefail; { $(foreach t,$(IMAGE_TOOLCHAINS),$(IMAGE_CHECK) \
		$(REMAP_CHECK_ARGS) $(call remap_objects,$(t)) --mutation-test \
		$(call remap_spec,$(t)) &&) \
		true; } 2>&1 | tee -a $(RECORDS)/image-check-remap.txt
image-check: remap-image-check
endif

# M18-3b: restart's images, with its trees, its expectation (its
# restartable VS domain's copy and the vocabulary's grants), and its
# authority report, once it is built, and its monitor's own rules
# (planning/mvp-m18-design.md, 6.1: tests/check-image.py's restart
# rules); and its off copy, restart-off, its variant with its own
# monitor, against it.
ifneq ($(filter restart,$(MVP_SCENARIOS)),)
RESTART_CHECK_ARGS = --pins $(MVP_GUEST_PINS) --kernel $(MVP_GUEST_IMAGE) \
	--dtb0 $(RESTART_DTB0) --dtb1 $(RESTART_DTB1) \
	--expect $(RESTART_EXPECT_DIR)/restart.json --report $(RESTART_REPORT)
restart_spec = $(1):$(RESTART_ELF_$(1)):$(RESTART_BIN_$(1)):$(RESTART_BOOT_ELF_$(1)):$(RESTART_BOOT_IMG_$(1))
.PHONY: restart-image-check
restart-image-check: image port-check $(RESTART_EXPECT) $(MVP_OFF_IMAGES)
	mkdir -p $(RECORDS)
	set -o pipefail; $(IMAGE_CHECK) --base $(MVP_BASE) $(RESTART_CHECK_ARGS) \
		$(foreach t,$(IMAGE_TOOLCHAINS),--image $(call restart_spec,$(t))) \
		2>&1 | tee $(RECORDS)/image-check-restart.txt
	set -o pipefail; { $(foreach t,$(IMAGE_TOOLCHAINS),$(IMAGE_CHECK) \
		$(RESTART_CHECK_ARGS) --mutation-test $(call restart_spec,$(t)) &&) \
		true; } 2>&1 | tee -a $(RECORDS)/image-check-restart.txt
	set -o pipefail; { $(foreach t,$(VARIANT_TOOLCHAINS),$(IMAGE_CHECK) \
		--base $(MVP_BASE) $(RESTART_CHECK_ARGS) \
		--reference $(call restart_spec,$(t)) \
		$(call off_spec,$(t),restart-off) &&) true; } 2>&1 | \
		tee -a $(RECORDS)/image-check-restart.txt
image-check: restart-image-check
# restart's own images and its test rows' in the budgets, as remap's are
# (REMAP_BUDGETS).
RESTART_BUDGETS = $(foreach t,$(IMAGE_TOOLCHAINS),--image \
	$(t)/restart:$(RESTART_ELF_$(t)):$(RESTART_BIN_$(t)):$(RESTART_BOOT_IMG_$(t))) \
	$(foreach r,$(RESTART_ROWS),--image gcc/restart-test/$(call \
	restart_row_name,$(r)):$(call restart_row_dir,$(r))/be-mvp.elf:$(call \
	restart_row_dir,$(r))/be-mvp.bin:$(call restart_row_dir,$(r))/be-mvp-boot.img)
budgets: restart-tests
endif

# Each variant differs from its toolchain's image only in its one change; a
# monitor variant's monitor passes the MVP profile itself, as does a DTB
# variant's (M9: its launch registers its own). $(1) toolchain
MVP_OWN_MONITOR_VARIANTS = $(MVP_MONITOR_VARIANTS) $(MVP_DTB_VARIANTS)
variant_specs = $(foreach v,$(filter-out $(MVP_OWN_MONITOR_VARIANTS),$(MVP_VARIANTS)),--variant $(v):$(MVP_VARIANT_BOOT_ELF_$(1)_$(v)):$(MVP_VARIANT_BOOT_IMG_$(1)_$(v))) \
	$(foreach v,$(MVP_OWN_MONITOR_VARIANTS),--variant $(v):$(BUILD)/variants/$(1)/$(v)/be-mvp.elf:$(BUILD)/variants/$(1)/$(v)/be-mvp.bin:$(MVP_VARIANT_BOOT_ELF_$(1)_$(v)):$(MVP_VARIANT_BOOT_IMG_$(1)_$(v)))

# te-poc's two variants, each a monitor variant of its toolchain's te-poc
# image. $(1) toolchain
te_poc_variant_specs = $(foreach v,$(TE_POC_VARIANTS),--variant $(v):$(BUILD)/variants/$(1)/$(v)/be-mvp.elf:$(BUILD)/variants/$(1)/$(v)/be-mvp.bin:$(MVP_VARIANT_BOOT_ELF_$(1)_$(v)):$(MVP_VARIANT_BOOT_IMG_$(1)_$(v)))

variants: image $(foreach t,$(VARIANT_TOOLCHAINS),$(foreach v,$(MVP_VARIANTS) \
	$(TE_POC_VARIANTS) $(ANCHOR_IMAGE_VARIANTS) $(MVP_FLIP_VARIANTS),$(MVP_VARIANT_BOOT_ELF_$(t)_$(v)) \
	$(MVP_VARIANT_BOOT_IMG_$(t)_$(v)))) $(MVP_SHELL_IMAGES) \
	$(MVP_OFF_IMAGES) $(MVP_EXPECT) $(TE_POC_EXPECT) $(ANCHOR_EXPECT) \
	$(if $(MVP_BREACH_VARIANTS),breach-plans)
	mkdir -p $(RECORDS)
	set -o pipefail; { $(foreach t,$(VARIANT_TOOLCHAINS),$(IMAGE_CHECK) \
		--base $(MVP_BASE) $(IMAGE_CHECK_ARGS) \
		--expect $(MVP_SCENARIO_EXPECT) --reference $(call image_spec,$(t)) \
		$(foreach v,$(MVP_GUEST_DTB_VARIANTS),--variant-dtbs $(v):$(MVP_GUEST_DTB_G0_$(v)):$(MVP_GUEST_DTB_G1_$(v))) \
		$(call off_spec,$(t),two-guests-off) $(call variant_specs,$(t)) \
		$(call off_spec,$(t),ring-full-off) \
		--variant two-guests-shell:$(call shell_spec,$(t),two-guests) &&) true; } \
		2>&1 | tee $(RECORDS)/variants.txt
	set -o pipefail; { $(foreach t,$(VARIANT_TOOLCHAINS),$(IMAGE_CHECK) \
		--base $(MVP_BASE) $(TE_POC_CHECK_ARGS) \
		--reference $(call te_poc_spec,$(t)) \
		$(call off_spec,$(t),te-poc-off) $(call te_poc_variant_specs,$(t)) \
		--variant te-poc-shell:$(call shell_spec,$(t),te-poc) &&) true; } 2>&1 | \
		tee -a $(RECORDS)/variants.txt
	set -o pipefail; { $(foreach t,$(VARIANT_TOOLCHAINS),$(IMAGE_CHECK) \
		--base $(MVP_BASE) $(ANCHOR_CHECK_ARGS) \
		--reference $(call anchor_spec,$(t)) \
		$(call off_spec,$(t),anchor-off) $(call anchor_variant_specs,$(t)) \
		$(foreach o,$(MVP_BREACH_OFF),$(call off_spec,$(t),$(o))) \
		$(foreach v,$(MVP_BREACH_VARIANTS) $(MVP_BREACH_OFF),--breach \
		$(v):$(call breach_declaration,$(v)):$(BREACH_DOMAIN_$(v))) \
		--variant anchor-shell:$(call shell_spec,$(t),anchor) &&) true; } 2>&1 | \
		tee -a $(RECORDS)/variants.txt

# The live variant (planning/mvp-m7-plan.md, Q12): each scenario's shell
# images, built and checked by `variants`, for a human at the console, a
# demonstration and never evidence, which `check` never runs. Since
# 2027-01-01 each runs under Q12's budget of 2^35 ticks (src/mvp-runtime.c,
# under the define that the shell images' build alone sets; 24 minutes on
# the board, about 57 minutes at QEMU's timebase), where M7-4 had kept the
# accepted 2^32 ticks. The images' paths and a QEMU command line for each
# are printed; since M11-7 each boots under its tree in plain PMP (-dtb),
# which the partition checker passed (step 2 since M11-8).
.PHONY: live
live: variants firmware $(PARTITION_CHECK_RECORDS)
	@$(foreach t,$(VARIANT_TOOLCHAINS),$(foreach s,$(MVP_SHELL_SCENARIOS),echo \
		"BE_MVP_LIVE: $(t)/$(s) image=$(call shell_dir,$(t),$(s))/be-mvp-boot.img qemu: $(QEMU) -machine virt,aia=aplic-imsic,aia-guests=7 -cpu rv64,h=true,sstc=true,svadu=false,svade=true,sv48=off,sv57=off,smstateen=true -smp 8 -m 8G -bios $(FIRMWARE_BIN) -kernel $(call shell_dir,$(t),$(s))/be-mvp-boot.elf$(if $(filter on,$(MVP_BOUNDARY)), -dtb $(call partition_backend_dtb,$(s),$(s)-shell,plain)) -nographic -monitor none -no-reboot";))
	@echo "BE_MVP_LIVE: a demonstration, never evidence; run budget 0x800000000 ticks, Q12's 2^35"

# ---------------------------------------------------------------- probes
# The probe images (plan, Platform record: probes): hart 0's prelude and
# the substrate, with the probe module (src/mvp-probe.c, linked only here)
# in place of the payload placement and the VS probe stub (guest/) as
# domain 0's guest; the staged payload is the scenario's and stays unused.
# probe-platform is probe 1; the two VMID images, 2 and 3, alone hold the
# raw hgatp write (src/mvp-probe-arch.S). probe-console-input, probe 4
# (planning/mvp-m7-plan.md, D-12), reads the firmware console on hart 0.
MVP_PROBES := probe-platform probe-vmid-distinct probe-vmid-shared \
	probe-console-input
PROBE_NUMBER_probe-platform := 1
PROBE_NUMBER_probe-vmid-distinct := 2
PROBE_NUMBER_probe-vmid-shared := 3
PROBE_NUMBER_probe-console-input := 4
# The stub: B5's guest flags (bringup/k3-b5/Makefile) and its own layout.
STUB_FLAGS := -std=gnu11 -march=$(MARCH) -mabi=lp64 -mcmodel=medany -O2 \
	-ffreestanding -nostdlib -msmall-data-limit=0 -mno-relax -fno-builtin \
	-fno-common -fno-pic -fno-pie -fno-stack-protector \
	-fno-asynchronous-unwind-tables -fno-unwind-tables $(WARNINGS)
STUB_LINK_FLAGS := -nostdlib -nostartfiles -static -Wl,--build-id=none \
	-Wl,--no-relax -Wl,--fatal-warnings -Wl,-z,max-page-size=4096 \
	-Wl,-T,$(MVP_DIR)/guest/probe-stub.lds
STUB_SOURCES := $(MVP_DIR)/guest/probe-stub.S $(MVP_DIR)/guest/probe-stub.c \
	$(MVP_DIR)/guest/probe-stub.lds
$(foreach t,$(TOOLCHAINS),$(foreach p,$(MVP_PROBES),$(eval MVP_PROBE_BOOT_ELF_$(t)_$(p) := $(BUILD)/probes/$(t)/$(p)/be-mvp-boot.elf)))
$(foreach t,$(TOOLCHAINS),$(foreach p,$(MVP_PROBES),$(eval MVP_PROBE_BOOT_IMG_$(t)_$(p) := $(BUILD)/probes/$(t)/$(p)/be-mvp-boot.img)))

# $(1) toolchain
define mvp_probe_stub
$(BUILD)/probes/$(1)/stub/probe-stub-entry.o: $(STUB_SOURCES)
	mkdir -p $$(@D)
	$$(CC_$(1)) $$(STUB_FLAGS) -c $(MVP_DIR)/guest/probe-stub.S -o $$@

$(BUILD)/probes/$(1)/stub/probe-stub.o: $(STUB_SOURCES)
	mkdir -p $$(@D)
	$$(CC_$(1)) $$(STUB_FLAGS) -c $(MVP_DIR)/guest/probe-stub.c -o $$@

$(BUILD)/probes/$(1)/stub/probe-stub.elf: \
		$(BUILD)/probes/$(1)/stub/probe-stub-entry.o \
		$(BUILD)/probes/$(1)/stub/probe-stub.o
	$$(CC_$(1)) $$(LD_$(1)) $$(STUB_FLAGS) $$(STUB_LINK_FLAGS) \
		-Wl,-Map,$$(@D)/probe-stub.map $$^ -o $$@
	$$(OBJDUMP) -d $$@ > $$(@D)/probe-stub.dis

# The stub's bytes: .text and .rodata only.
$(BUILD)/probes/$(1)/stub/probe-stub.bin: \
		$(BUILD)/probes/$(1)/stub/probe-stub.elf
	$$(OBJCOPY) -O binary -j .text -j .rodata $$< $$@
endef

# $(1) probe, $(2) toolchain
define mvp_probe
$(BUILD)/probes/$(2)/$(1)/obj/mvp/mvp-probe.o: $(MVP_DIR)/src/mvp-probe.c \
		$(MVP_RUNTIME_HEADERS) $(MVP_SCENARIO_H) $(PORT_STAMP)
	mkdir -p $$(@D)
	$$(CC_$(2)) $$(TARGET_FLAGS) $$(MVP_OPT) \
		-DBE_MVP_PROBE_IMAGE=$(PROBE_NUMBER_$(1)) -c $$< -o $$@

$(BUILD)/probes/$(2)/$(1)/obj/mvp/mvp-probe-arch.o: \
		$(MVP_DIR)/src/mvp-probe-arch.S \
		$(BUILD)/probes/$(2)/stub/probe-stub.bin $(PORT_STAMP)
	mkdir -p $$(@D)
	$$(CC_$(2)) $$(TARGET_FLAGS) -DBE_MVP_PROBE_IMAGE=$(PROBE_NUMBER_$(1)) \
		-DBE_MVP_PROBE_STUB='"$(BUILD)/probes/$(2)/stub/probe-stub.bin"' \
		-c $$< -o $$@
endef

$(foreach t,$(TOOLCHAINS),$(eval $(call mvp_probe_stub,$(t))))
$(foreach t,$(TOOLCHAINS),$(foreach p,$(MVP_PROBES),$(eval $(call mvp_probe,$(p),$(t)))))
$(foreach t,$(TOOLCHAINS),$(foreach p,$(MVP_PROBES),$(eval $(call \
	mvp_monitor,$(BUILD)/probes/$(t)/$(p),$(t),-DBE_MVP_PROBE_IMAGE=$(PROBE_NUMBER_$(p)),$(BUILD)/probes/$(t)/$(p)/obj/mvp/mvp-probe.o \
	$(BUILD)/probes/$(t)/$(p)/obj/mvp/mvp-probe-arch.o,$(MVP_SCENARIO_H),mvp-sbi.c,mvp-trap.S))))
$(foreach t,$(TOOLCHAINS),$(foreach p,$(MVP_PROBES),$(eval $(call \
	mvp_boot,$(BUILD)/probes/$(t)/$(p),$(t),$(BOOT_TEXT_OFFSET),$(BUILD)/probes/$(t)/$(p)/be-mvp.bin,$(MVP_GUEST_IMAGE),$(MVP_GUEST_DTB_G0),$(MVP_GUEST_DTB_G1),))))

# Each probe image passes its probe profile, and the profile's mutation
# test runs on probe-platform and a VMID image.
probes: $(foreach t,$(PROBE_TOOLCHAINS),$(foreach p,$(MVP_PROBES),\
	$(MVP_PROBE_BOOT_ELF_$(t)_$(p)) $(MVP_PROBE_BOOT_IMG_$(t)_$(p))))
	mkdir -p $(RECORDS)
	set -o pipefail; $(IMAGE_CHECK) --base $(MVP_BASE) $(IMAGE_CHECK_ARGS) \
		$(foreach t,$(PROBE_TOOLCHAINS),$(foreach p,$(MVP_PROBES),--probe $(call probe_spec,$(p),$(t)))) \
		2>&1 | tee $(RECORDS)/probes.txt
	set -o pipefail; $(IMAGE_CHECK) $(IMAGE_CHECK_ARGS) \
		$(foreach t,$(PROBE_TOOLCHAINS),$(foreach p,probe-platform probe-vmid-distinct,--mutation-probe $(call probe_spec,$(p),$(t)))) \
		2>&1 | tee -a $(RECORDS)/probes.txt

# ------------------------------------------------------------ references
# The post-link reference manifests (planning/mvp-m9-plan.md, D-3, Q6;
# mvp/docs/log-profile.md, 5.3; tools/gen-reference.py): one per image and
# toolchain, $(BUILD)/references/TOOLCHAIN/IMAGE.json, and its pin beside
# it, IMAGE.sha256; each from the image's expectation, its monitor ELF and
# boot image, and the kernel and device trees it stages, named relative to
# $(BUILD). Build products, regenerated on every build and never edited or
# tracked. Each is refused unless the image's linked log constants and the
# generator's log section are the reference's own. self-report-flip's is
# the nominal anchor build's, given its mutated boot image (beside which
# tools/flip-canary.py's metadata lies). reference-check runs the tool's
# self-test, generates every reference again and compares it byte for
# byte, and compares the host's references with the evaluator's
# (./mvp/mvp evaluate's hidden build tree) when those exist and are of
# the same source commit and tree state (the tool reports references of
# another source state as stale, not compared, and a directory of mixed
# provenance as a failure; mvp/README.md items 126 and 128).
REFERENCES := $(BUILD)/references
# beryllium-cheri: the evaluator's tree of the same build name.
EVALUATOR_REFERENCES := $(REPO_ROOT)/build/mvp-evaluator/build/$(MVP_BUILD_NAME)/references
GEN_REFERENCE := $(PYTHON) -I -B $(MVP_DIR)/tools/gen-reference.py
# NAME:EXPECT:ELF:BOOT:KERNEL:DTB0:DTB1 for each image of toolchain $(1).
reference_spec = $(1):$(2):$(3):$(4):$(MVP_GUEST_IMAGE):$(5):$(6)
variant_elf = $(if $(filter $(2),$(MVP_OWN_MONITOR_VARIANTS)),$(BUILD)/variants/$(1)/$(2)/be-mvp.elf,$(if $(filter shim-rule,$(2)),$(call off_dir,$(1),two-guests-off)/be-mvp.elf,$(MVP_ELF_$(1))))
reference_specs = \
	$(call reference_spec,two-guests,$(MVP_SCENARIO_GEN_two-guests)/expect/two-guests.json,$(MVP_ELF_$(1)),$(MVP_BOOT_IMG_$(1)),$(MVP_GUEST_DTB_G0),$(MVP_GUEST_DTB_G1)) \
	$(foreach e,no-sstc firmware-version,$(call reference_spec,$(e),$(MVP_SCENARIO_GEN_two-guests)/expect/$(e).json,$(call off_dir,$(1),two-guests-off)/be-mvp.elf,$(call off_dir,$(1),two-guests-off)/be-mvp-boot.img,$(MVP_GUEST_DTB_G0),$(MVP_GUEST_DTB_G1))) \
	$(foreach e,$(BOUNDARY_NEGATIVE_RUNS),$(call reference_spec,$(e),$(MVP_SCENARIO_GEN_two-guests)/expect/$(e).json,$(MVP_ELF_$(1)),$(MVP_BOOT_IMG_$(1)),$(MVP_GUEST_DTB_G0),$(MVP_GUEST_DTB_G1))) \
	$(foreach v,$(MVP_VARIANTS),$(v):$(MVP_SCENARIO_GEN_two-guests)/expect/$(v).json:$(call variant_elf,$(1),$(v)):$(MVP_VARIANT_BOOT_IMG_$(1)_$(v)):$(call variant_kernel,$(v)):$(call variant_dtb0,$(v)):$(call variant_dtb1,$(v))) \
	$(foreach p,$(MVP_PROBES),$(call reference_spec,$(p),$(MVP_SCENARIO_GEN_two-guests)/expect/$(p).json,$(BUILD)/probes/$(1)/$(p)/be-mvp.elf,$(BUILD)/probes/$(1)/$(p)/be-mvp-boot.img,$(MVP_GUEST_DTB_G0),$(MVP_GUEST_DTB_G1))) \
	$(foreach o,$(MVP_OFF_COPIES),$(call reference_spec,$(o),$(MVP_SCENARIO_GEN_$(OFF_SCENARIO_$(o)))/expect/$(o).json,$(call off_dir,$(1),$(o))/be-mvp.elf,$(call off_dir,$(1),$(o))/be-mvp-boot.img,$(OFF_DTB0_$(o)),$(OFF_DTB1_$(o)))) \
	$(call reference_spec,te-poc,$(TE_POC_EXPECT_DIR)/te-poc.json,$(TE_POC_ELF_$(1)),$(TE_POC_BOOT_IMG_$(1)),$(MVP_GUEST_DTB_G0_TE_POC),$(MVP_GUEST_DTB_G1_TE_POC)) \
	$(foreach v,$(TE_POC_VARIANTS),$(call reference_spec,$(v),$(TE_POC_EXPECT_DIR)/$(v).json,$(BUILD)/variants/$(1)/$(v)/be-mvp.elf,$(MVP_VARIANT_BOOT_IMG_$(1)_$(v)),$(call te_poc_dtb0,$(v)),$(MVP_GUEST_DTB_G1_TE_POC))) \
	$(call reference_spec,anchor,$(ANCHOR_EXPECT_DIR)/anchor.json,$(ANCHOR_ELF_$(1)),$(ANCHOR_BOOT_IMG_$(1)),$(ANCHOR_DTB0),$(ANCHOR_DTB1)) \
	$(foreach v,$(ANCHOR_IMAGE_VARIANTS),$(call reference_spec,$(v),$(ANCHOR_EXPECT_DIR)/$(v).json,$(BUILD)/variants/$(1)/$(v)/be-mvp.elf,$(MVP_VARIANT_BOOT_IMG_$(1)_$(v)),$(ANCHOR_DTB0),$(ANCHOR_DTB1))) \
	$(foreach v,$(MVP_FLIP_VARIANTS),$(call reference_spec,$(v),$(ANCHOR_EXPECT_DIR)/$(v).json,$(ANCHOR_ELF_$(1)),$(ANCHOR_BOOT_IMG_$(1)),$(ANCHOR_DTB0),$(ANCHOR_DTB1)):$(MVP_VARIANT_BOOT_IMG_$(1)_$(v))) \
	$(foreach s,$(MVP_SHELL_SCENARIOS),$(call reference_spec,$(s)-shell,$(MVP_SCENARIO_GEN_$(s))/expect/$(s)-shell.json,$(call shell_dir,$(1),$(s))/be-mvp.elf,$(call shell_dir,$(1),$(s))/be-mvp-boot.img,$(MVP_SHELL_DTB0_$(s)),$(MVP_SHELL_DTB1_$(s))))
# beryllium-cheri: cap-store's control run (CE-4, B4), whose reference is
# cap-store's image's under the control's expectation.
ifeq ($(MVP_MONITOR):$(MVP_GUEST_FLAVOUR),cheri:cheri-linux)
reference_specs += $(call reference_spec,cap-store-control,$(TE_POC_EXPECT_DIR)/cap-store-control.json,$(BUILD)/variants/$(1)/cap-store/be-mvp.elf,$(MVP_VARIANT_BOOT_IMG_$(1)_cap-store),$(TE_POC_DTB0_cap-store),$(MVP_GUEST_DTB_G1_TE_POC))
endif
# M15-3d: io-service's, where its monitor is built (MVP_SCENARIOS); its
# runs (tests/run-qemu.sh's io-service rows) and the capture checker's
# tests (tools.mk's capture-check) take its expectation.
ifneq ($(filter io-service,$(MVP_SCENARIOS)),)
reference_specs += $(call reference_spec,io-service,$(IO_SERVICE_EXPECT_DIR)/io-service.json,$(IO_SERVICE_ELF_$(1)),$(IO_SERVICE_BOOT_IMG_$(1)),$(IO_SERVICE_DTB0),$(IO_SERVICE_DTB1))
references qemu-test capture-check: $(IO_SERVICE_EXPECT)
endif
# M16: remap's, where its monitor is built, for its runs (tests/
# run-qemu.sh's remap rows) and the capture checker's tests.
ifneq ($(filter remap,$(MVP_SCENARIOS)),)
reference_specs += $(call reference_spec,remap,$(REMAP_EXPECT_DIR)/remap.json,$(REMAP_ELF_$(1)),$(REMAP_BOOT_IMG_$(1)),$(MVP_GUEST_DTB_G0_REMAP),$(MVP_GUEST_DTB_G1_REMAP))
references qemu-test capture-check: $(REMAP_EXPECT)
endif
# M18-3b: restart's, where its monitor is built, for its runs and the
# capture checker's tests (its off copy's is among MVP_OFF_COPIES').
ifneq ($(filter restart,$(MVP_SCENARIOS)),)
reference_specs += $(call reference_spec,restart,$(RESTART_EXPECT_DIR)/restart.json,$(RESTART_ELF_$(1)),$(RESTART_BOOT_IMG_$(1)),$(RESTART_DTB0),$(RESTART_DTB1))
references qemu-test capture-check: $(RESTART_EXPECT)
endif
# $(1) toolchain, $(2) extra arguments
gen_references = $(GEN_REFERENCE) --toolchain $(1) --build-root $(BUILD) \
	--out $(REFERENCES)/$(1) $(2) \
	$(addprefix --image ,$(call reference_specs,$(1)))
.PHONY: references reference-check

references: image variants probes $(MVP_EXPECT) $(TE_POC_EXPECT) \
		$(ANCHOR_EXPECT)
	mkdir -p $(RECORDS)
	set -o pipefail; { $(foreach t,$(sort $(IMAGE_TOOLCHAINS) \
		$(VARIANT_TOOLCHAINS) $(PROBE_TOOLCHAINS)),$(call \
		gen_references,$(t),) &&) true; } 2>&1 | \
		tee $(RECORDS)/references.txt

reference-check: references
	set -o pipefail; $(GEN_REFERENCE) --self-test | \
		tee $(RECORDS)/reference-check.txt
	set -o pipefail; { $(foreach t,$(sort $(IMAGE_TOOLCHAINS) \
		$(VARIANT_TOOLCHAINS) $(PROBE_TOOLCHAINS)),$(call \
		gen_references,$(t),--check) &&) true; } 2>&1 | \
		tee -a $(RECORDS)/reference-check.txt
	set -o pipefail; if [ -d $(EVALUATOR_REFERENCES) ]; then \
		$(GEN_REFERENCE) --compare $(REFERENCES) \
		$(EVALUATOR_REFERENCES); else echo "BE_MVP_LOG_REFERENCE_COMPARE:" \
		"none (no evaluator references under" \
		"$(patsubst $(REPO_ROOT)/%,%,$(EVALUATOR_REFERENCES)))"; \
		fi 2>&1 | tee -a $(RECORDS)/reference-check.txt

# --------------------------------------------------------------- budgets
# The plan's budgets (tools/budgets.py) on every linked image. A toolchain
# without an image (stop condition 3) is measured on a measurement link:
# its monitor objects linked with the port's linker script while lld
# reports the accepted ASSERT failures as warnings; that ELF is never an
# image. A budget that does not hold fails, and names the stop condition.
MEASURE_TOOLCHAINS := $(filter-out $(IMAGE_TOOLCHAINS),$(TOOLCHAINS))
comma := ,
MEASURE_LINK_FLAGS := $(filter-out -Wl$(comma)--fatal-warnings,$(LINK_FLAGS)) \
	-Wl,--noinhibit-exec -Wl,--no-check-sections
define mvp_measure
$(BUILD)/budgets/$(1)/be-mvp-measure.elf: $$(OBJECTS_$(1)) \
		$(addprefix $(BUILD)/$(1)/obj/mvp/,$(MVP_RUNTIME_C:.c=.o)) \
		$(PORT_STAMP)
	mkdir -p $$(@D)
	$$(CC_$(1)) $$(LD_$(1)) $$(TARGET_FLAGS) $$(MEASURE_LINK_FLAGS) \
		$$(OBJECTS_$(1)) \
		$(addprefix $(BUILD)/$(1)/obj/mvp/,$(MVP_RUNTIME_C:.c=.o)) -o $$@
endef
$(foreach t,$(MEASURE_TOOLCHAINS),$(eval $(call mvp_measure,$(t))))

budgets: image variants probes \
		$(foreach t,$(MEASURE_TOOLCHAINS),$(BUILD)/budgets/$(t)/be-mvp-measure.elf)
	mkdir -p $(RECORDS)
	$(PYTHON) -B $(MVP_DIR)/tools/budgets.py --self-test
	set -o pipefail; $(PYTHON) -B $(MVP_DIR)/tools/budgets.py \
		$(foreach t,$(IMAGE_TOOLCHAINS),--image $(t):$(MVP_ELF_$(t)):$(MVP_BIN_$(t)):$(MVP_BOOT_IMG_$(t))) \
		$(foreach t,$(IMAGE_TOOLCHAINS),--image $(t)/te-poc:$(TE_POC_ELF_$(t)):$(TE_POC_BIN_$(t)):$(TE_POC_BOOT_IMG_$(t))) \
		$(foreach t,$(IMAGE_TOOLCHAINS),--image $(t)/anchor:$(ANCHOR_ELF_$(t)):$(ANCHOR_BIN_$(t)):$(ANCHOR_BOOT_IMG_$(t))) \
		$(foreach t,$(VARIANT_TOOLCHAINS),$(foreach v,$(MVP_OWN_MONITOR_VARIANTS) $(TE_POC_VARIANTS) $(ANCHOR_IMAGE_VARIANTS) $(MVP_FLIP_VARIANTS),--image $(t)/variant/$(v):$(BUILD)/variants/$(t)/$(v)/be-mvp.elf:$(BUILD)/variants/$(t)/$(v)/be-mvp.bin:$(MVP_VARIANT_BOOT_IMG_$(t)_$(v)))) \
		$(foreach t,$(VARIANT_TOOLCHAINS),$(foreach s,$(MVP_SHELL_SCENARIOS),--image $(t)/variant/$(s)-shell:$(call shell_dir,$(t),$(s))/be-mvp.elf:$(call shell_dir,$(t),$(s))/be-mvp.bin:$(call shell_dir,$(t),$(s))/be-mvp-boot.img)) \
		$(foreach t,$(VARIANT_TOOLCHAINS),$(foreach o,$(MVP_OFF_COPIES),--image $(t)/variant/$(o):$(call off_dir,$(t),$(o))/be-mvp.elf:$(call off_dir,$(t),$(o))/be-mvp.bin:$(call off_dir,$(t),$(o))/be-mvp-boot.img)) \
		$(foreach t,$(PROBE_TOOLCHAINS),$(foreach p,$(MVP_PROBES),--image $(t)/$(p):$(BUILD)/probes/$(t)/$(p)/be-mvp.elf:$(BUILD)/probes/$(t)/$(p)/be-mvp.bin:$(BUILD)/probes/$(t)/$(p)/be-mvp-boot.img)) \
		$(REMAP_BUDGETS) \
		$(RESTART_BUDGETS) $(ANCHOR_TEST_BUDGETS) \
		$(foreach t,$(MEASURE_TOOLCHAINS),--measure $(t):$(BUILD)/budgets/$(t)/be-mvp-measure.elf) \
		2>&1 | tee $(RECORDS)/budgets.txt

# -------------------------------------------------------------- firmware
$(B2_OPENSBI_FW):
	$(MAKE) -C $(B2_DIR) opensbi

# OPENSBI_FW, the earlier firmware used only by firmware-version, against
# the lock's pin (guest.mk's MVP_OPENSBI_PIN_CHECK; the release's security
# review, S-01). tests/run-qemu.sh checks it again before each negative run.
opensbi: $(OPENSBI_FW)
	$(MVP_OPENSBI_PIN_CHECK)

# The M11 base is fetched by exact commit and tree, patched with the series
# under firmware/patches, built in the reduced configuration of
# firmware/config, and pinned separately from the earlier OpenSBI v1.6
# binary.
$(FIRMWARE_SOURCE_STAMP): $(MVP_DIR)/firmware/pins.mk \
		$(MVP_DIR)/firmware/fetch.sh
	FIRMWARE_GIT='$(FIRMWARE_GIT)' \
		FIRMWARE_COMMIT='$(MVP_FIRMWARE_COMMIT)' \
		FIRMWARE_TREE='$(MVP_FIRMWARE_TREE)' \
		$(MVP_DIR)/firmware/fetch.sh $(FIRMWARE_SRC)
	@set -eu; \
		/usr/bin/mkdir -p -- '$(@D)'; \
		{ printf 'commit=%s\n' '$(MVP_FIRMWARE_COMMIT)'; \
		  printf 'tree=%s\n' '$(MVP_FIRMWARE_TREE)'; } >'$@.part'; \
		/usr/bin/mv -- '$@.part' '$@'

FIRMWARE_BUILD_ENV = FIRMWARE_COMMIT='$(MVP_FIRMWARE_COMMIT)' \
		FIRMWARE_TREE='$(MVP_FIRMWARE_TREE)' \
		FIRMWARE_SERIES='$(FIRMWARE_SERIES)' \
		FIRMWARE_CONFIG='$(FIRMWARE_CONFIG)' \
		MVP_FIRMWARE_TOOL_MAKE='$(MVP_TOOL_make_command)' \
		MVP_FIRMWARE_TOOL_SHELL='$(MVP_TOOL_shell_command)' \
		MVP_FIRMWARE_TOOL_GIT='$(MVP_TOOL_git_command)' \
		MVP_FIRMWARE_TOOL_CC='$(MVP_TOOL_cross_gcc_command)' \
		MVP_FIRMWARE_TOOL_AR='$(MVP_TOOL_cross_ar_command)' \
		MVP_FIRMWARE_TOOL_LD='$(MVP_TOOL_cross_ld_command)' \
		MVP_FIRMWARE_TOOL_OBJCOPY='$(MVP_TOOL_cross_objcopy_command)' \
		MVP_FIRMWARE_TOOL_DTC='$(MVP_TOOL_dtc_command)'
FIRMWARE_INPUTS := $(FIRMWARE_SOURCE_STAMP) \
		$(MVP_DIR)/firmware/build.sh $(MVP_DIR)/firmware/pins.mk \
		$(FIRMWARE_SERIES) $(FIRMWARE_CONFIG) $(FIRMWARE_PATCHES) \
		$(MVP_DIR)/tools/lock/tool-lock.conf
$(FIRMWARE_BIN): $(FIRMWARE_INPUTS)
	$(FIRMWARE_BUILD_ENV) \
		$(MVP_DIR)/firmware/build.sh $(FIRMWARE_SRC) $(FIRMWARE_BUILD)

$(FIRMWARE_ELF): $(FIRMWARE_BIN)
	test -s "$@"

$(FIRMWARE_NB_BIN): $(FIRMWARE_INPUTS)
	$(FIRMWARE_BUILD_ENV) FIRMWARE_WITHOUT=CONFIG_SBI_ECALL_DCOMMIT \
		$(MVP_DIR)/firmware/build.sh $(FIRMWARE_SRC) $(FIRMWARE_NB_BUILD)

$(FIRMWARE_NB_ELF): $(FIRMWARE_NB_BIN)
	test -s "$@"

.PHONY: firmware-source firmware firmware-no-boundary
firmware-source: $(FIRMWARE_SOURCE_STAMP)

firmware: tool-lock-check $(FIRMWARE_BIN)
	$(MVP_FIRMWARE_PIN_CHECK)

firmware-no-boundary: tool-lock-check $(FIRMWARE_NB_BIN)
	$(MVP_FIRMWARE_NB_PIN_CHECK)

# The firmware's own tests (planning/mvp-m11-plan.md, M11-6): the host
# tests of the series' three pure decisions (the commit guard, the SBI call
# filter, and since M11-B2 the halt-only reset device's check), built from
# the patched header of the firmware build, then every row of
# firmware/tests/fwtest.py on QEMU's k3-like machine, in plain PMP and in
# Smepmp mode, each judged through the QEMU oracle; the rows' S-mode
# payload is built here.
FIRMWARE_TEST := $(BUILD)/firmware-test
FIRMWARE_TEST_SRC := $(MVP_DIR)/firmware/tests
FIRMWARE_TEST_PAYLOAD := $(FIRMWARE_TEST)/fwtest.elf
FIRMWARE_TEST_WARNINGS := -Wall -Wextra -Werror

$(FIRMWARE_TEST_PAYLOAD): $(addprefix $(FIRMWARE_TEST_SRC)/,fwtest.S fwtest.c \
		fwtest.h fwtest.ld)
	mkdir -p $(@D)
	$(CC_gcc) -std=gnu11 -march=rv64gc -mabi=lp64d -mcmodel=medany -O2 \
		$(FIRMWARE_TEST_WARNINGS) -ffreestanding -fno-builtin -nostdlib \
		-nostartfiles -static -fno-pic -fno-stack-protector \
		-fno-asynchronous-unwind-tables -Wl,--build-id=none \
		-T $(FIRMWARE_TEST_SRC)/fwtest.ld -o $@ \
		$(FIRMWARE_TEST_SRC)/fwtest.S $(FIRMWARE_TEST_SRC)/fwtest.c

.PHONY: firmware-test
firmware-test: firmware $(FIRMWARE_TEST_PAYLOAD)
	mkdir -p $(RECORDS)/firmware-test
	$(HOST_CC_gcc) -std=gnu11 -O2 $(FIRMWARE_TEST_WARNINGS) -D__riscv_xlen=64 \
		-I$(FIRMWARE_BUILD)/source/include \
		-o $(FIRMWARE_TEST)/host-decisions \
		$(FIRMWARE_TEST_SRC)/host-decisions.c
	set -o pipefail; $(FIRMWARE_TEST)/host-decisions | \
		tee $(RECORDS)/firmware-test/host-decisions.txt
	set -o pipefail; $(PYTHON) -I -B $(FIRMWARE_TEST_SRC)/fwtest.py run \
		--firmware-dir $(FIRMWARE_BUILD) \
		--payload $(FIRMWARE_TEST_PAYLOAD) --qemu $(QEMU) \
		--dtc $(MVP_TOOL_dtc_command) --nm $(MVP_TOOL_cross_nm_command) \
		--out $(FIRMWARE_TEST)/runs | tee $(RECORDS)/firmware-test/rows.txt

# -------------------------------------------------------------- the lock
# Every role of the tool lock, the pins, and the evaluator's closure,
# before anything is built (planning/mvp-m0-plan.md, "Tool lock and the
# clean evaluator"); the lock tool's own self-test first, and the closure
# fetcher's (Plan revision M0-B.2), which needs no network.
tool-lock-check:
	$(PYTHON) -B $(MVP_DIR)/tools/lock/tool-lock.py --self-test
	$(PYTHON) -B $(MVP_DIR)/tools/evaluator/fetch-closure.py --self-test
	$(PYTHON) -B $(MVP_DIR)/tools/lock/tool-lock.py check

# ------------------------------------------------------------------ lint
# bash -n and shellcheck, Python's parse, the Make controls, the licence
# check (tools/check-licenses.py), and the licence manifest
# (tools/licence-manifest.py; planning/mvp-m10-plan.md, D-5: a row for
# every component the guest build touches, every licence's text, and
# docs/licence-manifest.md a fresh generation), each with its self-test,
# then the policy check's self-test and mutations.
MVP_SHELL_SCRIPTS = $(wildcard $(MVP_DIR)/mvp $(MVP_DIR)/firmware/*.sh \
	$(MVP_DIR)/tools/*.sh \
	$(MVP_DIR)/tools/evaluator/*.sh $(MVP_DIR)/tests/*.sh)
MVP_PYTHON = $(wildcard $(MVP_DIR)/tools/*.py $(MVP_DIR)/tools/lock/*.py \
	$(MVP_DIR)/tools/evaluator/*.py $(MVP_DIR)/tests/*.py \
	$(MVP_DIR)/firmware/tests/*.py)

layout-source-check:
	$(PYTHON) -I -B $(MVP_DIR)/tests/check-layout-source.py --self-test
	$(PYTHON) -I -B $(MVP_DIR)/tests/check-layout-source.py --check

lint:
	set -e; for script in $(MVP_SHELL_SCRIPTS); do bash -n "$$script"; done
	$(if $(MVP_SHELL_SCRIPTS),shellcheck $(MVP_SHELL_SCRIPTS))
	$(PYTHON) -B -c 'import ast, sys; [ast.parse(open(f).read(), f) for f in sys.argv[1:]]' \
		$(MVP_PYTHON)
	$(PYTHON) -B $(MVP_DIR)/tools/make-control.py --self-test
	$(PYTHON) -B $(MVP_DIR)/tools/check-licenses.py --self-test \
		--scratch $(TMPDIR)/check-licenses-self-test
	mkdir -p $(RECORDS)
	set -o pipefail; $(PYTHON) -B $(MVP_DIR)/tools/check-licenses.py check \
		--root $(MVP_DIR)/.. | tee $(RECORDS)/licenses.txt
	$(PYTHON) -B $(MVP_DIR)/tools/licence-manifest.py --self-test \
		--scratch $(TMPDIR)/licence-manifest-self-test
	set -o pipefail; $(PYTHON) -B $(MVP_DIR)/tools/licence-manifest.py \
		--check --root $(MVP_DIR)/.. | tee $(RECORDS)/licence-manifest.txt
	mkdir -p $(RECORDS)/policy
	set -o pipefail; $(PYTHON) -B $(MVP_POLICY_CHECK) --self-test | \
		tee $(RECORDS)/policy/self-test.txt
	set -o pipefail; $(PYTHON) -B $(MVP_POLICY_CHECK) --mutation-test | \
		tee $(RECORDS)/policy/mutation-test.txt

# ---------------------------------------------------------------- policy
# The policy check on te-poc itself, recorded for the evidence bundle with
# its report, which must be the generator's byte for byte; then the two
# build-time negative images (planning/mvp-m1-plan.md, "Scenarios
# and the harness"): te-poc's policy plus an undeclared write
# (undeclared-flow), and its manifest with the reader's rights widened
# (grant-without-rule), each in scenarios/te-poc/negatives/. Each must fail
# exactly the analyses it declares, and the generator must refuse it and
# write nothing: no header, so no image. The same for anchor
# (planning/mvp-m2-plan.md, "Scenarios and the harness", Q10), whose
# report, the generator's too, holds no measurement since M9 (the log's
# values are the header's, planning/mvp-m9-plan.md, D-3); and its two
# build-time
# negatives in scenarios/anchor/negatives/, recorded as anchor-NAME: its
# manifest's management grant without the policy's domain rule
# (grant-without-rule) and the secret page readable by the host
# (secret-flow).
MVP_POLICY_SCENARIO := $(MVP_DIR)/scenarios/te-poc
MVP_POLICY_NEGATIVES := undeclared-flow grant-without-rule
ANCHOR_POLICY_NEGATIVES := grant-without-rule secret-flow
# M15: io-service's seeded defects (scenarios/io-service/negatives/), each
# checked, and refused by the generator, with its platform description;
# one that edits the description edits a copy of it.
IO_POLICY_NEGATIVES := $(if $(filter io-service,$(MVP_SCENARIOS)),\
	$(sort $(basename $(notdir $(wildcard \
	$(MVP_DIR)/scenarios/io-service/negatives/*.json)))))
IO_POLICY_ARGS := --platform $(MVP_SCENARIO_PLATFORM_io-service)
# M16: remap's two build-time negatives (scenarios/remap/negatives/), each
# a union that its policy check refuses, recorded as remap-NAME where remap
# is generated: two writers of the declared page, and a private frame that
# both VS domains map.
REMAP_POLICY_NEGATIVES := $(if $(filter remap,$(MVP_SCENARIOS)),\
	$(sort $(basename $(notdir $(wildcard \
	$(MVP_DIR)/scenarios/remap/negatives/*.json)))))
# M18: restart's nine build-time negatives (scenarios/restart/negatives/;
# planning/mvp-m18-design.md, 4.5), each a scenario or a policy that its
# policy check refuses, recorded as restart-NAME where restart is
# generated.
RESTART_POLICY_NEGATIVES := $(if $(filter restart,$(MVP_SCENARIOS)),\
	$(sort $(basename $(notdir $(wildcard \
	$(MVP_DIR)/scenarios/restart/negatives/*.json)))))

# One scenario's policy check and build-time negatives: $(1) scenario,
# $(2) its negatives, $(3) the negatives' record prefix, $(4) further
# arguments (none since M9)
define policy_negatives
$(PYTHON) -B $(MVP_POLICY_CHECK) --scenario $(MVP_DIR)/scenarios/$(1) \
		--layout $(MVP_DIR)/src/mvp-layout.h $(4) \
		--report $(RECORDS)/policy/$(1).json \
		> $(RECORDS)/policy/$(1).txt || \
		{ cat $(RECORDS)/policy/$(1).txt; exit 1; }
	cmp $(RECORDS)/policy/$(1).json \
		$(MVP_SCENARIO_GEN_$(1))/authority-report.json
	tail -n 1 $(RECORDS)/policy/$(1).txt
	set -e; for negative in $(2); do \
		record=$(RECORDS)/policy/$(3)$$negative; \
		out=$(BUILD)/policy-negatives/$(3)$$negative; \
		rm -rf -- "$$out"; \
		$(PYTHON) -B $(MVP_POLICY_CHECK) \
			--scenario $(MVP_DIR)/scenarios/$(1) \
			--layout $(MVP_DIR)/src/mvp-layout.h $(4) \
			--report "$$record.json" --negative "$$negative" \
			> "$$record.txt" || { cat "$$record.txt"; exit 1; }; \
		if $(PYTHON) -B $(MVP_DIR)/tools/gen-scenario.py \
			--scenario $(MVP_DIR)/scenarios/$(1)/scenario.json \
			--layout $(MVP_DIR)/src/mvp-layout.h \
			--dts-tool $(MVP_DIR)/tools/gen-dts.py \
			--policy-tool $(MVP_POLICY_CHECK) $(4) \
			--negative "$$negative" \
			--out "$$out" > "$$record-gen.txt"; then \
			echo "BE_MVP_POLICY_NEGATIVES: FAIL $(1) $$negative: generated"; \
			exit 1; \
		fi; \
		grep -q '^BE_MVP_SCENARIO: FAIL the policy check fails, so no header: ' \
			"$$record-gen.txt" || { cat "$$record-gen.txt"; exit 1; }; \
		test ! -e "$$out" || { \
			echo "BE_MVP_POLICY_NEGATIVES: FAIL $(1) $$negative: wrote $$out"; \
			exit 1; }; \
		tail -n 1 "$$record.txt"; \
	done
endef

policy-negatives: $(TE_POC_REPORT) $(ANCHOR_REPORT) \
		$(if $(IO_POLICY_NEGATIVES),$(MVP_SCENARIO_GEN_io-service)/authority-report.json) \
		$(if $(REMAP_POLICY_NEGATIVES),$(MVP_SCENARIO_GEN_remap)/authority-report.json) \
		$(if $(RESTART_POLICY_NEGATIVES),$(MVP_SCENARIO_GEN_restart)/authority-report.json)
	mkdir -p $(RECORDS)/policy
	$(call policy_negatives,te-poc,$(MVP_POLICY_NEGATIVES),,)
	$(call policy_negatives,anchor,$(ANCHOR_POLICY_NEGATIVES),anchor-,)
	$(if $(IO_POLICY_NEGATIVES),$(call policy_negatives,io-service,$(IO_POLICY_NEGATIVES),io-service-,$(IO_POLICY_ARGS)))
	$(if $(REMAP_POLICY_NEGATIVES),$(call policy_negatives,remap,$(REMAP_POLICY_NEGATIVES),remap-,))
	$(if $(RESTART_POLICY_NEGATIVES),$(call policy_negatives,restart,$(RESTART_POLICY_NEGATIVES),restart-,))
	@echo "BE_MVP_POLICY_NEGATIVES: PASS negatives=$(words $(MVP_POLICY_NEGATIVES) $(ANCHOR_POLICY_NEGATIVES) $(IO_POLICY_NEGATIVES) $(REMAP_POLICY_NEGATIVES) $(RESTART_POLICY_NEGATIVES))"

# M18-3a: restart's test scenarios (RESTART_TEST_SCENARIOS), each one's
# policy check (tools/policy-check.py --test NAME), recorded as
# restart-test-NAME beside the negatives' records; its report must be its
# generation's byte for byte.
.PHONY: restart-test-scenarios
restart-test-scenarios: $(foreach n,$(RESTART_TEST_SCENARIOS),\
		$(call restart_test_scenario_outputs,$(n)))
	mkdir -p $(RECORDS)/policy
	set -e; for name in $(RESTART_TEST_SCENARIOS); do \
		record=$(RECORDS)/policy/restart-test-$$name; \
		$(PYTHON) -B $(MVP_POLICY_CHECK) \
			--scenario $(MVP_DIR)/scenarios/restart \
			--layout $(MVP_DIR)/src/mvp-layout.h \
			--report "$$record.json" --test "$$name" \
			> "$$record.txt" || { cat "$$record.txt"; exit 1; }; \
		cmp "$$record.json" \
			$(MVP_SCENARIO_GEN_restart)/test-scenarios/$$name/authority-report.json; \
		tail -n 1 "$$record.txt"; \
	done
	@echo "BE_MVP_RESTART_TEST_SCENARIOS: PASS scenarios=$(words $(RESTART_TEST_SCENARIOS))"
ifneq ($(RESTART_TEST_SCENARIOS),)
ifneq ($(filter check,$(MAKECMDGOALS)),)
evidence: restart-test-scenarios
endif
endif

# Every off-board check but kernel-repro, the U-Boot rehearsal, the
# evaluator, and the board (plan, "Scenarios and the harness"): the lock
# first, then the budgets, then the evidence bundle of every check's
# records; tools.mk adds its rows, and io-service's test rows join where
# the build makes io-service (IO_TEST_CHECKS, M15-3f), and restart's test
# scenarios' policy where it generates restart (restart-test-scenarios,
# after the policy negatives); then the claim ledger's check.
TOOLS_CHECKS := $(if $(wildcard $(MVP_DIR)/tools.mk),tools-check qemu-test \
	sessions)
TOOLS_EVIDENCE := $(if $(wildcard $(MVP_DIR)/tools.mk),evidence)

# ---------------------------------------------------------- claim ledger
# The claim ledger and the release surfaces under docs/
# (planning/mvp-m4-plan.md, "The claim ledger (M4-1)"): the checker's
# self-test, then its check, each recorded; in `check` after the evidence
# bundle, which both records then join (records/claim-ledger/, the
# bundle's manifest written again). Alone, it joins the last bundle.
CLAIM_LEDGER := $(PYTHON) -B $(MVP_DIR)/tools/claim-ledger.py
claim-ledger-check: $(if $(filter check,$(MAKECMDGOALS)),$(TOOLS_EVIDENCE))
	mkdir -p $(RECORDS)/claim-ledger
	set -o pipefail; $(CLAIM_LEDGER) --self-test \
		--scratch $(TMPDIR)/claim-ledger-self-test | \
		tee $(RECORDS)/claim-ledger/self-test.txt
	set -o pipefail; $(CLAIM_LEDGER) check | \
		tee $(RECORDS)/claim-ledger/check.txt
	$(CLAIM_LEDGER) join --bundle $(BUILD)/evidence/check \
		$(RECORDS)/claim-ledger/self-test.txt \
		$(RECORDS)/claim-ledger/check.txt

check: tool-lock-check opensbi firmware firmware-test lint layout-source-check \
	policy-negatives $(if $(RESTART_TEST_SCENARIOS),restart-test-scenarios) \
	port-check \
	guest-pin-check host-test target-check reference-boot image-check \
	partition-check \
	variants probes reference-check $(TOOLS_CHECKS) $(IO_TEST_CHECKS) \
	$(REMAP_TEST_CHECKS) $(RESTART_TEST_CHECKS) $(ANCHOR_TEST_CHECKS) \
	budgets $(TOOLS_EVIDENCE) \
	claim-ledger-check
	@echo "BE_MVP_CHECK: PASS"

clean:
	rm -rf -- $(PORT) $(GEN) $(BUILD)/host $(BUILD)/gcc $(BUILD)/clang \
		$(BUILD)/variants $(BUILD)/probes $(BUILD)/budgets $(RECORDS) \
		$(BUILD)/policy-negatives $(FIRMWARE_BUILD) $(FIRMWARE_SOURCE_STAMP) \
		$(FIRMWARE_TEST)
