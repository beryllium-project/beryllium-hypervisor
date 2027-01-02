# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jmorris@namei.org>
ifneq ($(origin MVP_MAKE_CONTROL),file)
$(error mvp/k3/firmware.mk is read through mvp/Makefile: make -C mvp TARGET)
endif
# M11-B: the firmware's builds for the board, and B-2's tests.
#
# planning/mvp-m11-board-addendum.md, B-1 and B-2: the board's firmware is
# the candidate's configuration with CONFIG_SBI_SYSTEM_RESET_HALT, built by
# firmware/build.sh; the board gate builds one for each image, with its
# tree, through K3B_FW_BUILD_ENV. Tier 1, inside check:
#
#   k3-firmware        the board's configuration without a tree, against
#                      its pin in k3/firmware-pins.txt, copied into
#                      k3/check/firmware/board/ for QEMU's rows
#   k3-firmware-rows   the rows' inputs (qemu-test's): the tree without
#                      reset devices (partition/base/k3-like-no-reset.dts),
#                      its console named as the board's after step 4,
#                      rendered for two-guests's descriptor and recorded by
#                      the partition checker for each firmware, board and
#                      base; the sittings' two forms, the board's
#                      configuration with a tree built in: first, that
#                      tree alone, second, k3-halt's, rendered and recorded
#                      again for its own ELF; the expectations of k3-halt,
#                      k3-reset-absent, k3-halt-fallback, k3-first, and
#                      k3-second; and their reference manifests
#   k3-firmware-check  build.sh's refusals, and tools/k3-firmware-rows.py's
#                      self-test and tree check (records/k3/)
#
# and tier 2, never in check (B-10), before any card is written:
#
#   k3-rehearsal       k3-second's row made for each image that the board
#                      runs (common.mk's table), under QEMU (below)

# For the board gate: build.sh's environment for the board's
# configuration; the reset device's name in the banner; the build's inputs
# (mvp/Makefile defines FIRMWARE_INPUTS after this file is read); and the
# banner's two SBI extension lists, standard then experimental, for an
# image with the boundary on and with it off. One configuration serves
# both (B-1); of its extensions only srst, which the halt device provides,
# and dbcn, which a console provides, depend on the platform.
K3B_FW_BUILD_ENV = $(FIRMWARE_BUILD_ENV) \
	FIRMWARE_WITH=CONFIG_SBI_SYSTEM_RESET_HALT \
	MVP_FIRMWARE_TOOL_NM='$(MVP_TOOL_cross_nm_command)'
K3B_FW_RESET_DEVICE := halt
K3B_FIRMWARE_INPUTS := $(FIRMWARE_SOURCE_STAMP) \
	$(MVP_DIR)/firmware/build.sh $(MVP_DIR)/firmware/pins.mk \
	$(FIRMWARE_SERIES) $(FIRMWARE_CONFIG) $(FIRMWARE_PATCHES) \
	$(MVP_DIR)/tools/lock/tool-lock.conf
K3B_FW_SBI_EXTENSIONS_ON := ipi,base,hsm,srst,dbcn dcommit
K3B_FW_SBI_EXTENSIONS_OFF := ipi,base,hsm,srst,dbcn dcommit

K3B_FIRMWARE_TOOL := $(MVP_DIR)/tools/k3-firmware-rows.py
K3B_FIRMWARE_PINS := $(K3B_DIR)/firmware-pins.txt
K3B_FIRMWARE_BASE := $(MVP_DIR)/partition/base/k3-like-pmp.dts
K3B_FIRMWARE_NO_RESET := $(MVP_DIR)/partition/base/k3-like-no-reset.dts
K3B_FIRMWARE_WORK := $(K3B_WORK)/firmware
K3B_FIRMWARE_CHECK := $(K3B_CHECK)/firmware
K3B_FIRMWARE_BUILD := $(K3B_FIRMWARE_WORK)/board
K3B_FIRMWARE_BIN := $(K3B_FIRMWARE_BUILD)/platform/generic/firmware/fw_dynamic.bin

.PHONY: k3-firmware k3-firmware-rows k3-firmware-check
tools-check: k3-firmware-check
qemu-test: k3-firmware-rows

$(K3B_FIRMWARE_BIN): $(K3B_FIRMWARE_INPUTS)
	$(K3B_FW_BUILD_ENV) $(MVP_DIR)/firmware/build.sh $(FIRMWARE_SRC) \
		$(K3B_FIRMWARE_BUILD)

k3-firmware: tool-lock-check $(K3B_FIRMWARE_BIN)
	rm -rf $(K3B_FIRMWARE_CHECK)/board
	mkdir -p $(K3B_FIRMWARE_CHECK)
	$(PYTHON) -I -B $(K3B_FIRMWARE_TOOL) board --pins $(K3B_FIRMWARE_PINS) \
		--build $(K3B_FIRMWARE_BUILD) --out $(K3B_FIRMWARE_CHECK)/board

# $(1) a firmware role, board, base, or second: the ELF whose regions the
# tables hold, the role's outputs, and its render and record; $(1) a row and
# $(2) its image's directory: the row's reference spec (mvp/Makefile's
# reference_spec form).
k3b_firmware_elf = $(if $(filter base,$(1)),$(FIRMWARE_ELF),$(K3B_FIRMWARE_CHECK)/$(1)/fw_dynamic.elf)
k3b_firmware_no_reset = $(K3B_FIRMWARE_CHECK)/no-reset/$(1)
k3b_firmware_reference = $(1):$(K3B_FIRMWARE_CHECK)/rows/expect/$(1).json:$(2)/be-mvp.elf:$(2)/be-mvp-boot.img:$(MVP_GUEST_IMAGE):$(MVP_GUEST_DTB_G0):$(MVP_GUEST_DTB_G1)

k3b_firmware_render = $(PYTHON) -I -B $(PARTITION_BACKEND) \
	--descriptor $(PARTITION_DIR_two-guests)/two-guests.json \
	--base-dts $(K3B_FIRMWARE_NO_RESET) \
	--base-warnings $(PARTITION_WARN_plain) \
	--firmware-elf $(call k3b_firmware_elf,$(1)) \
	--dtc $(MVP_TOOL_dtc_command) --nm $(MVP_TOOL_cross_nm_command) \
	--readelf $(MVP_TOOL_cross_readelf_command) \
	--control-hart $(PARTITION_CONTROL_HART) \
	--out $(call k3b_firmware_no_reset,$(1)) && \
	$(PYTHON) -I -B $(PARTITION_CHECK) \
	--descriptor $(PARTITION_DIR_two-guests)/two-guests.json \
	--partition-authority $(PARTITION_AUTHORITY_two-guests) \
	--scenario $(MVP_DIR)/scenarios/two-guests/scenario.json \
	--layout $(MVP_DIR)/src/mvp-layout.h \
	--dtb $(call k3b_firmware_no_reset,$(1))/two-guests.dtb \
	--base-dts $(K3B_FIRMWARE_NO_RESET) \
	--tables $(call k3b_firmware_no_reset,$(1))/two-guests-pmp.json \
	--firmware-elf $(call k3b_firmware_elf,$(1)) \
	--image-elf $(MVP_ELF_gcc) --nm $(MVP_TOOL_cross_nm_command) \
	--readelf $(MVP_TOOL_cross_readelf_command) \
	--control-hart $(PARTITION_CONTROL_HART) \
	--record $(call k3b_firmware_no_reset,$(1))/record.json
# $(1) a sitting's form, first or second, built with the tree $(2) in, then
# against its pin and with board's regions.
k3b_firmware_form = $(K3B_FW_BUILD_ENV) FIRMWARE_FDT=$(2) \
	$(MVP_DIR)/firmware/build.sh $(FIRMWARE_SRC) $(K3B_FIRMWARE_WORK)/$(1) && \
	$(PYTHON) -I -B $(K3B_FIRMWARE_TOOL) board --pins $(K3B_FIRMWARE_PINS) \
	--name $(1) --build $(K3B_FIRMWARE_WORK)/$(1) \
	--out $(K3B_FIRMWARE_CHECK)/$(1) \
	--like $(K3B_FIRMWARE_CHECK)/board/fw_dynamic.elf \
	--nm $(MVP_TOOL_cross_nm_command)

k3-firmware-rows: k3-firmware | firmware references partition-descriptors
	rm -rf $(K3B_FIRMWARE_CHECK)/no-reset $(K3B_FIRMWARE_CHECK)/rows \
		$(K3B_FIRMWARE_CHECK)/first $(K3B_FIRMWARE_CHECK)/second \
		$(K3B_FIRMWARE_WORK)/trees
	mkdir -p $(K3B_FIRMWARE_CHECK)/no-reset $(K3B_FIRMWARE_WORK)/trees
	$(call k3b_firmware_render,board) && $(call k3b_firmware_render,base)
	$(MVP_TOOL_dtc_command) -q -I dts -O dtb -i $(MVP_DIR)/partition/base \
		-o $(K3B_FIRMWARE_WORK)/trees/first.dtb $(K3B_FIRMWARE_NO_RESET)
	$(call k3b_firmware_form,first,$(K3B_FIRMWARE_WORK)/trees/first.dtb)
	$(call k3b_firmware_form,second,$(call \
		k3b_firmware_no_reset,board)/two-guests.dtb)
	$(call k3b_firmware_render,second)
	$(PYTHON) -I -B $(K3B_FIRMWARE_TOOL) expect --source $(GEN) \
		--out $(K3B_FIRMWARE_CHECK)/rows
	$(GEN_REFERENCE) --toolchain gcc --build-root $(BUILD) \
		--out $(K3B_CHECK)/references/gcc \
		--image $(call k3b_firmware_reference,k3-halt,$(BUILD)/gcc) \
		--image $(call k3b_firmware_reference,k3-reset-absent,$(BUILD)/gcc) \
		--image $(call k3b_firmware_reference,k3-halt-fallback,$(call \
		off_dir,gcc,two-guests-off)) \
		--image $(call k3b_firmware_reference,k3-first,$(call \
		off_dir,gcc,two-guests-off)) \
		--image $(call k3b_firmware_reference,k3-second,$(BUILD)/gcc)

k3-firmware-check: tool-lock-check
	rm -rf $(K3B_FIRMWARE_WORK)/check
	mkdir -p $(K3B_FIRMWARE_WORK)/check $(K3B_RECORDS)
	set -o pipefail; { $(MVP_DIR)/tests/test-k3-firmware-build.sh \
		$(K3B_FIRMWARE_WORK)/check/build && \
		$(PYTHON) -I -B $(K3B_FIRMWARE_TOOL) --self-test \
		--scratch $(K3B_FIRMWARE_WORK)/check/self-test \
		--base $(K3B_FIRMWARE_BASE) --no-reset $(K3B_FIRMWARE_NO_RESET) \
		--dtc $(MVP_TOOL_dtc_command) && \
		$(PYTHON) -I -B $(K3B_FIRMWARE_TOOL) tree-check \
		--base $(K3B_FIRMWARE_BASE) --no-reset $(K3B_FIRMWARE_NO_RESET) \
		--dtc $(MVP_TOOL_dtc_command) \
		--scratch $(K3B_FIRMWARE_WORK)/check/tree && \
		echo 'BE_MVP_K3_FIRMWARE: PASS k3-firmware-check'; } 2>&1 | \
		tee $(K3B_RECORDS)/k3-firmware-check.txt

# The rehearsal, in K3B_REHEARSAL (tier 2; B-10): for each image that the
# board runs (common.mk's K3B_IMAGES), its descriptor's tree without reset
# devices rendered with the board firmware's regions; the board's
# configuration built with that tree in, the firmware role form-IMAGE,
# against its pin in k3/firmware-pins.txt and with board's regions
# (firmware/form-IMAGE/); the tree rendered again for that build's own ELF
# and recorded by the partition checker against the image's own monitor
# (firmware/no-reset/form-IMAGE/); and its form expectation
# (expect/IMAGE.json; tools/k3-firmware-rows.py form), judged against the
# image's own reference. rows.txt gives tests/run-qemu.sh each row's boot
# ELF, reference, authority report, and measured inputs. Then, on QEMU's
# k3-like machine, each with its form's firmware: run-qemu.sh's rows
# rehearsal/gcc/IMAGE of the images without a session (runs/), and
# tests/session-typist.py's run of each shell image's session
# (sessions/IMAGE/); then tools/k3-firmware-rows.py summary, each image's
# line and last the BE_MVP_K3_REHEARSAL: line (summary.txt). With
# BE_MVP_QEMU_CONSOLE_TICKS=N in Make's environment (./mvp/mvp
# k3-rehearsal passes it), every run and session has a console at that
# rate, N=2083 the board's (run-qemu.sh's slow console), and the summary,
# given N, requires each image's own console record, of N ticks, PASS;
# without it, none.
K3B_REHEARSAL := $(K3B_BUILD)/rehearsal
K3B_REHEARSAL_SESSIONS := $(foreach i,$(K3B_IMAGES),\
	$(if $(K3B_SESSION_FILE_$(i)),$(i)))
K3B_REHEARSAL_RUNS := $(filter-out $(K3B_REHEARSAL_SESSIONS),$(K3B_IMAGES))

# $(1) an image: its form's firmware, its tree without reset devices, its
# boot ELF, its authority report or -, and its measured inputs
# (KERNEL:DTB, anchor's domain) or -.
k3b_form_dir = $(K3B_REHEARSAL)/firmware/form-$(1)
k3b_form_tree = $(K3B_REHEARSAL)/firmware/no-reset/form-$(1)
k3b_boot_elf = $(patsubst %.img,%.elf,$(strip $(K3B_BOARD_IMAGE_$(1))))
k3b_form_report = $(or $(call k3b_policy,$(1)),-)
k3b_form_measured = $(if $(filter anchor,$(K3B_SCENARIO_$(1))),$(strip \
	$(MVP_GUEST_IMAGE)):$(MVP_GUEST_DTB_G1_ANCHOR),-)
# $(1) an image, $(2) a firmware ELF, $(3) a new directory: the image's
# descriptor's tree without reset devices and its tables, for the ELF's
# regions; with $(4), the partition checker's record of them too.
k3b_form_render = $(PYTHON) -I -B $(PARTITION_BACKEND) \
	--descriptor $(call k3b_descriptor,$(1)).json \
	--base-dts $(K3B_FIRMWARE_NO_RESET) \
	--base-warnings $(PARTITION_WARN_plain) --firmware-elf $(2) \
	--dtc $(MVP_TOOL_dtc_command) --nm $(MVP_TOOL_cross_nm_command) \
	--readelf $(MVP_TOOL_cross_readelf_command) \
	--control-hart $(PARTITION_CONTROL_HART) --out $(3)$(if $(4), && \
	$(PYTHON) -I -B $(PARTITION_CHECK) \
	--descriptor $(call k3b_descriptor,$(1)).json \
	$(call k3b_authorities,$(1)) $(call k3b_scenario,$(1)) \
	--dtb $(3)/$(K3B_DESCRIPTOR_$(1)).dtb \
	--base-dts $(K3B_FIRMWARE_NO_RESET) \
	--tables $(3)/$(K3B_DESCRIPTOR_$(1))-pmp.json --firmware-elf $(2) \
	--image-elf $(K3B_ELF_$(1)) --nm $(MVP_TOOL_cross_nm_command) \
	--readelf $(MVP_TOOL_cross_readelf_command) \
	--control-hart $(PARTITION_CONTROL_HART) --record $(3)/record.json)
# $(1) an image: its form, from its tree to its row.
K3B_BOARD_ELF := $(K3B_FIRMWARE_CHECK)/board/fw_dynamic.elf
k3b_form = $(call k3b_form_render,$(1),$(K3B_BOARD_ELF),$(strip \
	$(K3B_REHEARSAL))/work/$(1)) && $(K3B_FW_BUILD_ENV) \
	FIRMWARE_FDT=$(K3B_REHEARSAL)/work/$(1)/$(K3B_DESCRIPTOR_$(1)).dtb \
	$(MVP_DIR)/firmware/build.sh $(FIRMWARE_SRC) \
	$(K3B_FIRMWARE_WORK)/form-$(1) && \
	$(PYTHON) -I -B $(K3B_FIRMWARE_TOOL) board --pins $(K3B_FIRMWARE_PINS) \
	--name form-$(1) --build $(K3B_FIRMWARE_WORK)/form-$(1) \
	--out $(call k3b_form_dir,$(1)) --like $(K3B_BOARD_ELF) \
	--nm $(MVP_TOOL_cross_nm_command) && \
	$(call k3b_form_render,$(1),$(call \
	k3b_form_dir,$(1))/fw_dynamic.elf,$(call k3b_form_tree,$(1)),record) && \
	$(PYTHON) -I -B $(K3B_FIRMWARE_TOOL) form --image $(1) \
	--descriptor $(K3B_DESCRIPTOR_$(1)) --expect $(K3B_EXPECT_$(1)) \
	--out $(K3B_REHEARSAL)/expect/$(1).json && \
	echo '$(1) $(call k3b_boot_elf,$(1)) $(strip $(K3B_REFERENCE_$(1)) \
	$(call k3b_form_report,$(1)) $(call k3b_form_measured,$(1)))' \
	>>$(K3B_REHEARSAL)/rows.txt
# $(1) a shell image: its session, typed by tests/session-typist.py.
k3b_form_session = $(SESSION_TYPIST) run --qemu $(QEMU) \
	--firmware $(call k3b_form_dir,$(1))/fw_dynamic.bin \
	--pins $(K3B_FIRMWARE_PINS) --role form-$(1) \
	--tree $(call k3b_form_tree,$(1)) --elf $(call k3b_boot_elf,$(1)) \
	--expect $(K3B_REHEARSAL)/expect/$(1).json \
	--session $(K3B_SESSION_FILE_$(1)) --build $(BUILD) --toolchain gcc \
	--output $(K3B_REHEARSAL)/sessions/$(1) $(addprefix \
	--report ,$(call k3b_policy,$(1))) $(if $(filter \
	anchor,$(K3B_SCENARIO_$(1))),--kernel $(MVP_GUEST_IMAGE) \
	--dtb $(MVP_GUEST_DTB_G1_ANCHOR))

.PHONY: k3-rehearsal
# Each run's and session's failure is the summary's to name: the recipe
# goes on to it.
# k3-breach-images and references make the expectations and references.
k3-rehearsal: k3-firmware k3-breach-images references partition-descriptors \
		$(MEASURED_INPUTS) $(foreach i,$(K3B_IMAGES),$(K3B_BOARD_IMAGE_$(i)) \
		$(K3B_ELF_$(i)) $(call k3b_inputs,$(i))) | firmware variants
	rm -rf $(K3B_REHEARSAL) $(addprefix $(K3B_FIRMWARE_WORK)/form-,$(K3B_IMAGES))
	mkdir -p $(K3B_REHEARSAL)/work $(K3B_REHEARSAL)/firmware/no-reset \
		$(K3B_REHEARSAL)/expect $(K3B_REHEARSAL)/sessions
	set -o pipefail; { $(foreach i,$(K3B_IMAGES),$(call k3b_form,$(i)) &&) \
		echo 'BE_MVP_K3_FIRMWARE: PASS forms=$(words $(K3B_IMAGES))'; } 2>&1 | \
		tee $(K3B_REHEARSAL)/forms.txt
	-QEMU=$(QEMU) PYTHON=$(PYTHON) $(MVP_DIR)/tests/run-qemu.sh $(BUILD) \
		$(FIRMWARE_BIN) $(K3B_REHEARSAL)/runs $(addprefix \
		rehearsal/gcc/,$(K3B_REHEARSAL_RUNS))
	-$(foreach i,$(K3B_REHEARSAL_SESSIONS),$(call k3b_form_session,$(i));)
	set -o pipefail; $(PYTHON) -I -B $(K3B_FIRMWARE_TOOL) summary \
		--layout $(MVP_DIR)/src/mvp-layout.h --runs $(K3B_REHEARSAL)/runs \
		--sessions $(K3B_REHEARSAL)/sessions $(addprefix \
		--run ,$(K3B_REHEARSAL_RUNS)) $(addprefix \
		--session ,$(K3B_REHEARSAL_SESSIONS)) $(addprefix \
		--console-ticks ,$(BE_MVP_QEMU_CONSOLE_TICKS)) | \
		tee $(K3B_REHEARSAL)/summary.txt
