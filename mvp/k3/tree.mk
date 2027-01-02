# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jmorris@namei.org>
ifneq ($(origin MVP_MAKE_CONTROL),file)
$(error mvp/k3/tree.mk is read through mvp/Makefile: make -C mvp TARGET)
endif
# M11-B: the board's device tree (B-3), and D-3's checker on it.
#
# k3-recipe-check (tier 1): tools/k3-recipe.py's self-test, on the stand-ins
# under fixtures/recipe/ (every value made up), with the lock's dtc.
#
# k3-partition-check (tier 1): the backend's board platform (k3-com260) on
# the stand-in step 4 and description under fixtures/partition/: its own
# board cases; then each image's descriptor (common.mk's K3B_IMAGES and
# their rows) rendered onto it, each tree through the recipe's tree test
# and identity comparison against the candidate's QEMU tree of that
# descriptor, and the tables and root regions from the candidate's
# firmware ELF, with the boundary-off root regions and tree beside them;
# D-3's checker (tests/check-partition.py --platform k3-com260) on each
# tree, its tables, root regions, and the candidate's monitor of its
# descriptor; on the boundary-off form (step 4 with no OpenSBI node, as
# the first sitting had it for two-guests-off), which no image of the
# table now takes, so that the form stays tested; and its board mutations
# on anchor's descriptor.

K3B_RECIPE := $(PYTHON) -I -B $(MVP_DIR)/tools/k3-recipe.py
K3B_PARTITION := $(PYTHON) -I -B $(MVP_DIR)/tools/partition-backend.py \
	--platform k3-com260 --dtc $(MVP_TOOL_dtc_command)
K3B_PARTITION_STAND_IN := \
	--platform-file $(K3B_DIR)/fixtures/partition/platform.json \
	--base-dts $(K3B_DIR)/fixtures/partition/step4.dts
K3B_PARTITION_WORK := $(K3B_WORK)/partition
K3B_PARTITION_ELF := --firmware-elf $(FIRMWARE_ELF) \
	--nm $(MVP_TOOL_cross_nm_command) \
	--readelf $(MVP_TOOL_cross_readelf_command)
K3B_CHECKER := $(PYTHON) -I -B $(MVP_DIR)/tests/check-partition.py \
	--platform k3-com260
# The image whose descriptor the checker's board mutations edit, in both
# tiers: a test of the checker, not of the images.
K3B_MUTATED := anchor
# $(1) an image (common.mk's rows): its scenario's files; its descriptor,
# the path without .json; the candidate's QEMU tree of that descriptor, in
# plain PMP; its partition authority, and its scenario's policy authority
# report, which two-guests, with no policy, has none (as mvp/Makefile's
# partition checker reads them, partition_policy_arg); every file of these,
# as prerequisites; and the candidate's monitor of its descriptor, which
# tier 1 checks: the image's own, but for the hostile-monitor images, whose
# board builds tier 2 checks (k3-gate-partition).
k3b_scenario = --scenario \
	$(MVP_DIR)/scenarios/$(K3B_SCENARIO_$(1))/scenario.json \
	--layout $(MVP_DIR)/src/mvp-layout.h
k3b_descriptor = $(GEN)/partition/$(K3B_SCENARIO_$(1))/$(K3B_DESCRIPTOR_$(1))
k3b_qemu_tree = $(BUILD)/partition/$(K3B_SCENARIO_$(1))/$(strip \
	$(K3B_DESCRIPTOR_$(1)))/plain/$(K3B_DESCRIPTOR_$(1)).dtb
k3b_policy = $(if $(filter two-guests,$(K3B_SCENARIO_$(1))),,\
	$(GEN)/$(K3B_SCENARIO_$(1))/authority-report.json)
k3b_authorities = --partition-authority \
	$(GEN)/partition/$(K3B_SCENARIO_$(1))/authority-report.json \
	$(addprefix --authority-report ,$(call k3b_policy,$(1)))
k3b_inputs = $(call k3b_descriptor,$(1)).json \
	$(call k3b_descriptor,$(1))-identity.h $(call k3b_qemu_tree,$(1)) \
	$(GEN)/partition/$(K3B_SCENARIO_$(1))/authority-report.json \
	$(call k3b_policy,$(1))
k3b_candidate_elf = $(if $(filter $(1),$(K3B_DESCRIPTOR_$(1))),\
	$(K3B_ELF_$(1)),$(BUILD)/variants/gcc/$(K3B_DESCRIPTOR_$(1))/be-mvp.elf)
# $(1) an image: its tree on the stand-in step 4, tested against the
# candidate's QEMU tree of its descriptor; its tables and root regions from
# the candidate's firmware ELF; D-3's checker on them and on its monitor.
k3b_stand_in = $(K3B_PARTITION) $(K3B_PARTITION_STAND_IN) --board-tree \
	--image $(1) --descriptor $(call k3b_descriptor,$(1)).json \
	--out $(K3B_PARTITION_WORK)/$(1)/tree && \
	$(K3B_PARTITION) $(K3B_PARTITION_STAND_IN) --board-tables \
	--image $(1) --descriptor $(call k3b_descriptor,$(1)).json \
	$(K3B_PARTITION_ELF) --out $(K3B_PARTITION_WORK)/$(1)/tables && \
	$(K3B_RECIPE) tree --dir $(K3B_PARTITION_WORK)/base \
	--tree $(K3B_PARTITION_WORK)/$(1)/tree/$(1).dtb \
	--qemu-tree $(call k3b_qemu_tree,$(1)) \
	--descriptor $(call k3b_descriptor,$(1)).json \
	--identity-header $(call k3b_descriptor,$(1))-identity.h \
	--platform $(K3B_DIR)/fixtures/partition/platform.json && \
	$(K3B_CHECKER) $(K3B_PARTITION_STAND_IN) $(call k3b_scenario,$(1)) \
	--image $(1) --descriptor $(call k3b_descriptor,$(1)).json \
	$(call k3b_authorities,$(1)) \
	--dtb $(K3B_PARTITION_WORK)/$(1)/tree/$(1).dtb \
	--tables $(K3B_PARTITION_WORK)/$(1)/tables/$(1)-pmp.json \
	--root $(K3B_PARTITION_WORK)/$(1)/tables/$(1)-root.json \
	$(K3B_PARTITION_ELF) --image-elf $(call k3b_candidate_elf,$(1)) \
	--record $(K3B_PARTITION_WORK)/$(1)/$(1)-check.json

.PHONY: k3-recipe-check k3-partition-check

tools-check: k3-recipe-check k3-partition-check

k3-recipe-check:
	mkdir -p $(K3B_RECORDS) $(K3B_WORK)
	set -o pipefail; $(K3B_RECIPE) --self-test --dtc $(MVP_TOOL_dtc_command) \
		--fixtures $(K3B_DIR)/fixtures/recipe --scratch $(K3B_WORK)/recipe | \
		tee $(K3B_RECORDS)/k3-recipe-check.txt

k3-partition-check: $(FIRMWARE_ELF) $(call k3b_inputs,$(K3B_MUTATED)) \
		$(foreach i,$(K3B_IMAGES),$(call k3b_inputs,$(i)) \
		$(call k3b_candidate_elf,$(i)))
	rm -rf $(K3B_PARTITION_WORK)
	mkdir -p $(K3B_RECORDS) $(K3B_PARTITION_WORK)/base
	$(MVP_TOOL_dtc_command) -I dts -O dtb \
		-o $(K3B_PARTITION_WORK)/base/step4.dtb \
		$(K3B_DIR)/fixtures/partition/step4.dts
	set -o pipefail; { $(K3B_PARTITION) $(K3B_PARTITION_STAND_IN) \
		--self-test --descriptor $(call k3b_descriptor,$(K3B_MUTATED)).json \
		--scratch $(K3B_PARTITION_WORK)/self-test && \
	$(foreach i,$(K3B_IMAGES),$(call k3b_stand_in,$(i)) &&) \
	$(K3B_PARTITION) $(K3B_PARTITION_STAND_IN) --board-tables \
		--image two-guests-off $(K3B_PARTITION_ELF) \
		--out $(K3B_PARTITION_WORK)/two-guests-off && \
	$(K3B_RECIPE) tree --dir $(K3B_PARTITION_WORK)/base \
		--tree $(K3B_PARTITION_WORK)/base/step4.dtb && \
	$(K3B_CHECKER) $(K3B_PARTITION_STAND_IN) --off --image two-guests-off \
		--dtb $(K3B_PARTITION_WORK)/base/step4.dtb $(K3B_PARTITION_ELF) \
		--root $(K3B_PARTITION_WORK)/two-guests-off/two-guests-off-root.json \
		--record $(K3B_PARTITION_WORK)/two-guests-off/two-guests-off-check.json && \
	$(K3B_CHECKER) $(K3B_PARTITION_STAND_IN) \
		$(call k3b_scenario,$(K3B_MUTATED)) --mutation-test \
		--descriptor $(call k3b_descriptor,$(K3B_MUTATED)).json \
		--dtc $(MVP_TOOL_dtc_command) \
		--backend $(MVP_DIR)/tools/partition-backend.py \
		$(K3B_PARTITION_ELF) --scratch $(K3B_PARTITION_WORK)/mutations && \
	echo "BE_MVP_K3_PARTITION: PASS trees=$(words $(K3B_IMAGES))" \
		"tables=$(words $(K3B_IMAGES)) root=$(words x $(K3B_IMAGES))" \
		"checks=$(words x $(K3B_IMAGES))"; } | \
		tee $(K3B_RECORDS)/k3-partition-check.txt

# The board gate's steps (tier 2, as common.mk has it), after
# k3-gate-published and each after the one before, each recorded under
# record/steps/: k3-gate-recipe, the recipe on the published FIT, twice;
# k3-gate-platform, the description against the tree, and the tree's
# devices; k3-gate-tree, each image's tree (the descriptor's step for an
# image of the second form, with the boundary on, rendered with its
# descriptor and tested against the candidate's QEMU tree; step 4 for one
# of the first form, with it off), and the room left after each;
# k3-gate-firmware, firmware/build.sh's build of the board's
# configuration with each tree built in, which holds the tree
# (tools/k3-board.py holds-tree); k3-gate-partition, each image's tables
# and root regions from its own build, D-3's checker on them and on its
# own monitor, and the checker's board mutations on the published step 4;
# k3-gate-breach, the generator's board rules on the tree's devices; and
# k3-gate-board, each image's board.json, then the announcements. Every
# output that an image's sitting reads is under images/IMAGE/; the rest
# under work/.
K3B_GATE_STEPS += k3-gate-recipe k3-gate-platform k3-gate-tree \
	k3-gate-firmware k3-gate-partition k3-gate-breach k3-gate-board
K3B_GATE_WORK := $(K3B_GATE)/work
K3B_GATE_IMAGES := $(K3B_GATE)/images
K3B_GATE_STEP4 := $(K3B_GATE_WORK)/recipe/step4
K3B_GATE_BASE := --platform-file $(K3B_PLATFORM) \
	--base-dts $(K3B_GATE_STEP4).dts
# The images of the first form (the boundary off: step 4 alone, no
# descriptor) and of the second (the boundary on).
K3B_GATE_OFF := $(foreach i,$(K3B_IMAGES),\
	$(if $(filter first,$(K3B_FORM_$(i))),$(i)))
K3B_GATE_ON := $(filter-out $(K3B_GATE_OFF),$(K3B_IMAGES))
k3b_record = | tee $(K3B_GATE)/record/steps/$(1).txt
# $(1) an image with the boundary on: its tree on step 4, tested against
# the candidate's QEMU tree of its descriptor.
k3b_tree = $(K3B_PARTITION) $(K3B_GATE_BASE) --board-tree --image $(1) \
	--descriptor $(call k3b_descriptor,$(1)).json \
	--out $(K3B_GATE_IMAGES)/$(1) && \
	$(K3B_RECIPE) tree --dir $(K3B_GATE_WORK)/recipe \
	--tree $(K3B_GATE_IMAGES)/$(1)/$(1).dtb \
	--qemu-tree $(call k3b_qemu_tree,$(1)) \
	--descriptor $(call k3b_descriptor,$(1)).json \
	--identity-header $(call k3b_descriptor,$(1))-identity.h \
	--platform $(K3B_PLATFORM)
# $(1) an image with the boundary off: its tree, step 4 itself.
k3b_off_tree = mkdir -m 700 $(K3B_GATE_IMAGES)/$(1) && \
	cp $(K3B_GATE_STEP4).dtb $(K3B_GATE_IMAGES)/$(1)/$(1).dtb
# $(1) an image: its firmware's ELF in the gate, for the backend and D-3's
# checker; its build's directory.
k3b_gate_elf = --firmware-elf $(K3B_GATE_IMAGES)/$(1)/fw_dynamic.elf \
	--nm $(MVP_TOOL_cross_nm_command) \
	--readelf $(MVP_TOOL_cross_readelf_command)
k3b_gate_build = $(K3B_GATE_WORK)/firmware/$(1)
# $(1) an image: its row for tools/k3-board.py board's --image,
# IMAGE:FORM:STAGED:BOOT:EXPECT:REFERENCE.
k3b_board_row = $(1):$(K3B_FORM_$(1)):$(K3B_STAGED_$(1)):$(strip \
	$(K3B_BOARD_IMAGE_$(1))):$(K3B_EXPECT_$(1)):$(K3B_REFERENCE_$(1))
# $(1) an image with the boundary on: its tables and root regions, D-3's
# checker on them and on its own monitor.
k3b_tables = $(K3B_PARTITION) $(K3B_GATE_BASE) --board-tables --image $(1) \
	--descriptor $(call k3b_descriptor,$(1)).json $(call \
	k3b_gate_elf,$(1)) --out $(K3B_GATE_WORK)/partition/$(1) && \
	$(K3B_CHECKER) $(K3B_GATE_BASE) $(call k3b_scenario,$(1)) --image $(1) \
	--descriptor $(call k3b_descriptor,$(1)).json \
	$(call k3b_authorities,$(1)) \
	--dtb $(K3B_GATE_IMAGES)/$(1)/$(1).dtb \
	--tables $(K3B_GATE_WORK)/partition/$(1)/$(1)-pmp.json \
	--root $(K3B_GATE_WORK)/partition/$(1)/$(1)-root.json \
	$(call k3b_gate_elf,$(1)) --image-elf $(K3B_ELF_$(1)) \
	--record $(K3B_GATE_IMAGES)/$(1)/$(1)-check.json && \
	cp $(K3B_GATE_WORK)/partition/$(1)/$(1)-pmp.json \
	$(K3B_GATE_WORK)/partition/$(1)/$(1)-root.json $(K3B_GATE_IMAGES)/$(1)/
# $(1) an image with the boundary off: its root regions from its own build,
# and D-3's checker on its tree, step 4, which must hold no OpenSBI node.
k3b_off_tables = $(K3B_PARTITION) $(K3B_GATE_BASE) --board-tables \
	--image $(1) $(call k3b_gate_elf,$(1)) \
	--out $(K3B_GATE_WORK)/partition/$(1) && \
	cp $(K3B_GATE_WORK)/partition/$(1)/$(1)-root.json \
	$(K3B_GATE_IMAGES)/$(1)/ && \
	$(K3B_CHECKER) $(K3B_GATE_BASE) --off --image $(1) \
	--dtb $(K3B_GATE_IMAGES)/$(1)/$(1).dtb $(call k3b_gate_elf,$(1)) \
	--root $(K3B_GATE_IMAGES)/$(1)/$(1)-root.json \
	--record $(K3B_GATE_IMAGES)/$(1)/$(1)-check.json

.PHONY: k3-gate-recipe k3-gate-platform k3-gate-tree k3-gate-firmware \
	k3-gate-partition k3-gate-breach k3-gate-board

k3-board-gate: k3-gate-board

k3-gate-recipe: k3-gate-published
	mkdir -m 700 $(K3B_GATE_WORK) $(K3B_GATE_IMAGES)
	set -o pipefail; { $(K3B_RECIPE) extract --fit $(K3_PUBLISHED)/u-boot.itb \
		--pins $(K3B_PUBLISHED_PINS) --platform $(K3B_PLATFORM) \
		--dtc $(MVP_TOOL_dtc_command) --out $(K3B_GATE_WORK)/recipe \
		--twice $(K3B_GATE_WORK)/recipe-twice && \
	echo "BE_MVP_K3_GATE[$@]: PASS"; } $(call k3b_record,$@)

k3-gate-platform: k3-gate-recipe
	set -o pipefail; { $(K3B_RECIPE) platform --platform $(K3B_PLATFORM) \
		--dir $(K3B_GATE_WORK)/recipe \
		--out $(K3B_GATE_WORK)/recipe/devices.json && \
	echo "BE_MVP_K3_GATE[$@]: PASS"; } $(call k3b_record,$@)

k3-gate-tree: k3-gate-platform $(foreach i,$(K3B_GATE_ON),\
		$(call k3b_qemu_tree,$(i)))
	set -o pipefail; { $(foreach i,$(K3B_GATE_ON),$(call \
		k3b_tree,$(i)) &&) \
	$(K3B_RECIPE) tree --dir $(K3B_GATE_WORK)/recipe \
		--tree $(K3B_GATE_STEP4).dtb && \
	$(foreach i,$(K3B_GATE_OFF),$(call k3b_off_tree,$(i)) &&) \
	$(K3B_RECIPE) room --dir $(K3B_GATE_WORK)/recipe \
		--platform $(K3B_PLATFORM) $(foreach \
		i,$(K3B_IMAGES),$(K3B_GATE_IMAGES)/$(i)/$(i).dtb) && \
	echo "BE_MVP_K3_GATE[$@]: PASS images=$(words $(K3B_IMAGES))"; } \
		$(call k3b_record,$@)

k3-gate-firmware: k3-gate-tree $(K3B_FIRMWARE_INPUTS)
	set -o pipefail; { $(foreach i,$(K3B_IMAGES),$(K3B_FW_BUILD_ENV) \
		FIRMWARE_FDT=$(K3B_GATE_IMAGES)/$(i)/$(i).dtb \
		$(MVP_DIR)/firmware/build.sh $(FIRMWARE_SRC) \
		$(call k3b_gate_build,$(i)) && \
		$(K3B_BOARD) holds-tree --nm $(MVP_TOOL_cross_nm_command) \
		--build $(call k3b_gate_build,$(i)) \
		--tree $(K3B_GATE_IMAGES)/$(i)/$(i).dtb && \
		cp $(addprefix $(call k3b_gate_build,$(i))/platform/generic/firmware/,\
		fw_dynamic.bin fw_dynamic.elf) $(K3B_GATE_IMAGES)/$(i)/ &&) \
	echo "BE_MVP_K3_GATE[$@]: PASS images=$(words $(K3B_IMAGES))"; } \
		$(call k3b_record,$@)

k3-gate-partition: k3-gate-firmware $(call k3b_inputs,$(K3B_MUTATED)) \
		$(foreach i,$(K3B_GATE_ON),$(call k3b_inputs,$(i)) $(K3B_ELF_$(i)))
	set -o pipefail; { $(foreach i,$(K3B_GATE_ON),$(call \
		k3b_tables,$(i)) &&) \
	$(foreach i,$(K3B_GATE_OFF),$(call k3b_off_tables,$(i)) &&) \
	$(K3B_CHECKER) $(K3B_GATE_BASE) $(call k3b_scenario,$(K3B_MUTATED)) \
		--mutation-test \
		--descriptor $(call k3b_descriptor,$(K3B_MUTATED)).json \
		--dtc $(MVP_TOOL_dtc_command) \
		--backend $(MVP_DIR)/tools/partition-backend.py \
		$(call k3b_gate_elf,$(K3B_MUTATED)) \
		--scratch $(K3B_GATE_WORK)/partition/mutations && \
	echo "BE_MVP_K3_GATE[$@]: PASS images=$(words $(K3B_IMAGES))"; } \
		$(call k3b_record,$@)

k3-gate-breach: k3-gate-partition
	set -o pipefail; { $(foreach i,$(K3B_BREACH_PAIRS),\
		$(K3B_BREACH) board-check $(call k3b_breach_declaration,$(i)) \
		$(K3B_BREACH_SOURCES) --platform-file $(K3B_PLATFORM) \
		--devices $(K3B_GATE_WORK)/recipe/devices.json --mutations &&) \
	echo "BE_MVP_K3_GATE[$@]: PASS" \
		"declarations=$(words $(K3B_BREACH_PAIRS))"; } $(call k3b_record,$@)

k3-gate-board: k3-gate-breach $(foreach i,$(K3B_IMAGES),\
		$(K3B_BOARD_IMAGE_$(i)) $(K3B_EXPECT_$(i)) $(K3B_REFERENCE_$(i)))
	set -o pipefail; $(K3B_BOARD) board --build $(BUILD) \
		--platform $(K3B_PLATFORM) \
		--extensions-on '$(K3B_FW_SBI_EXTENSIONS_ON)' \
		--extensions-off '$(K3B_FW_SBI_EXTENSIONS_OFF)' \
		--shutdown $(K3B_FW_RESET_DEVICE) $(foreach i,$(K3B_IMAGES),--image \
		$(call k3b_board_row,$(i))) $(call k3b_record,$@)
