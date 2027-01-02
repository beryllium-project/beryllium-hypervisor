# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jmorris@namei.org>
#
# M11-B's names (planning/mvp-m11-board-addendum.md), for every fragment
# under mvp/k3/. mvp/tools.mk includes the fragments that its last line
# names, this one first, before mvp/Makefile's image variables: a
# prerequisite or a := value here names only what is defined above it.
ifneq ($(origin MVP_MAKE_CONTROL),file)
$(error mvp/k3/common.mk is read through mvp/Makefile: make -C mvp TARGET)
endif

K3B_DIR := $(MVP_DIR)/k3
K3B_BUILD := $(BUILD)/k3
# Tier 1: check's deterministic outputs, which the evidence bundle's
# images.sha256 lists, and its scratch, which nothing lists.
K3B_CHECK := $(K3B_BUILD)/check
K3B_WORK := $(K3B_BUILD)/work
# Tier 2: the board gate's outputs and record, and the card images.
K3B_GATE := $(K3B_BUILD)/gate
K3B_CARD := $(K3B_BUILD)/card
K3B_RECORDS := $(RECORDS)/k3
K3B_PUBLISHED_PINS := $(K3B_DIR)/published-pins.txt
K3B_PLATFORM := $(K3B_DIR)/platform.json

# The images under test, GCC only (QB12), in the order of the board's
# sessions. Each image I has one row of facts, a variable each:
#   K3B_SCENARIO_I      its scenario, scenarios/S/
#   K3B_DESCRIPTOR_I    its partition descriptor's image D, of
#                       gen/partition/S/D.json: its own name, but for the
#                       board's hostile-monitor images, which run under
#                       the candidate's breach-g1 and breach-c
#   K3B_FORM_I          the form of the sitting that runs it, as board.json
#                       names it: first (the boundary off, the board's facts
#                       read) or second (the boundary on, the first
#                       sitting's facts held)
#   K3B_BOARD_IMAGE_I   the boot image that U-Boot loads
#   K3B_ELF_I           its monitor's ELF, against which the board's tables
#                       are checked
#   K3B_EXPECT_I        its expectation
#   K3B_REFERENCE_I     its reference manifest (tools/gen-reference.py)
#   K3B_STAGED_I        its name on the board's Beryllium partition
#   K3B_SESSION_FILE_I  a shell image's session file, typed into it
# tools/k3-frame.py check holds each image to its whole row.
K3B_IMAGES := anchor restart remap k3-breach-g1 k3-breach-c two-guests \
	te-poc two-guests-shell te-poc-shell anchor-shell

K3B_SCENARIO_anchor := anchor
K3B_DESCRIPTOR_anchor := anchor
K3B_FORM_anchor := second
K3B_BOARD_IMAGE_anchor := $(BUILD)/gcc/anchor/be-mvp-boot.img
K3B_ELF_anchor := $(BUILD)/gcc/anchor/be-mvp.elf
K3B_EXPECT_anchor := $(GEN)/anchor/expect/anchor.json
K3B_REFERENCE_anchor := $(BUILD)/references/gcc/anchor.json
K3B_STAGED_anchor := be-mvp-anchor-gcc.img

K3B_SCENARIO_restart := restart
K3B_DESCRIPTOR_restart := restart
K3B_FORM_restart := second
K3B_BOARD_IMAGE_restart := $(BUILD)/gcc/restart/be-mvp-boot.img
K3B_ELF_restart := $(BUILD)/gcc/restart/be-mvp.elf
K3B_EXPECT_restart := $(GEN)/restart/expect/restart.json
K3B_REFERENCE_restart := $(BUILD)/references/gcc/restart.json
K3B_STAGED_restart := be-mvp-restart-gcc.img

K3B_SCENARIO_remap := remap
K3B_DESCRIPTOR_remap := remap
K3B_FORM_remap := second
K3B_BOARD_IMAGE_remap := $(BUILD)/gcc/remap/be-mvp-boot.img
K3B_ELF_remap := $(BUILD)/gcc/remap/be-mvp.elf
K3B_EXPECT_remap := $(GEN)/remap/expect/remap.json
K3B_REFERENCE_remap := $(BUILD)/references/gcc/remap.json
K3B_STAGED_remap := be-mvp-remap-gcc.img

K3B_SCENARIO_k3-breach-g1 := anchor
K3B_DESCRIPTOR_k3-breach-g1 := breach-g1
K3B_FORM_k3-breach-g1 := second
K3B_BOARD_IMAGE_k3-breach-g1 := \
	$(K3B_CHECK)/breach/gcc/k3-breach-g1/be-mvp-boot.img
K3B_ELF_k3-breach-g1 := $(K3B_CHECK)/breach/gcc/k3-breach-g1/be-mvp.elf
K3B_EXPECT_k3-breach-g1 := $(K3B_CHECK)/breach/expect/k3-breach-g1.json
K3B_REFERENCE_k3-breach-g1 := $(K3B_CHECK)/references/gcc/k3-breach-g1.json
K3B_STAGED_k3-breach-g1 := be-mvp-anchor-k3-breach-g1-gcc.img

K3B_SCENARIO_k3-breach-c := anchor
K3B_DESCRIPTOR_k3-breach-c := breach-c
K3B_FORM_k3-breach-c := second
K3B_BOARD_IMAGE_k3-breach-c := \
	$(K3B_CHECK)/breach/gcc/k3-breach-c/be-mvp-boot.img
K3B_ELF_k3-breach-c := $(K3B_CHECK)/breach/gcc/k3-breach-c/be-mvp.elf
K3B_EXPECT_k3-breach-c := $(K3B_CHECK)/breach/expect/k3-breach-c.json
K3B_REFERENCE_k3-breach-c := $(K3B_CHECK)/references/gcc/k3-breach-c.json
K3B_STAGED_k3-breach-c := be-mvp-anchor-k3-breach-c-gcc.img

K3B_SCENARIO_two-guests := two-guests
K3B_DESCRIPTOR_two-guests := two-guests
K3B_FORM_two-guests := second
K3B_BOARD_IMAGE_two-guests := $(BUILD)/gcc/be-mvp-boot.img
K3B_ELF_two-guests := $(BUILD)/gcc/be-mvp.elf
K3B_EXPECT_two-guests := $(GEN)/expect/two-guests.json
K3B_REFERENCE_two-guests := $(BUILD)/references/gcc/two-guests.json
K3B_STAGED_two-guests := be-mvp-two-guests-gcc.img

K3B_SCENARIO_te-poc := te-poc
K3B_DESCRIPTOR_te-poc := te-poc
K3B_FORM_te-poc := second
K3B_BOARD_IMAGE_te-poc := $(BUILD)/gcc/te-poc/be-mvp-boot.img
K3B_ELF_te-poc := $(BUILD)/gcc/te-poc/be-mvp.elf
K3B_EXPECT_te-poc := $(GEN)/te-poc/expect/te-poc.json
K3B_REFERENCE_te-poc := $(BUILD)/references/gcc/te-poc.json
K3B_STAGED_te-poc := be-mvp-te-poc-gcc.img

K3B_SCENARIO_two-guests-shell := two-guests
K3B_DESCRIPTOR_two-guests-shell := two-guests-shell
K3B_FORM_two-guests-shell := second
K3B_BOARD_IMAGE_two-guests-shell := \
	$(BUILD)/variants/gcc/two-guests-shell/be-mvp-boot.img
K3B_ELF_two-guests-shell := $(BUILD)/variants/gcc/two-guests-shell/be-mvp.elf
K3B_EXPECT_two-guests-shell := $(GEN)/expect/two-guests-shell.json
K3B_REFERENCE_two-guests-shell := $(BUILD)/references/gcc/two-guests-shell.json
K3B_STAGED_two-guests-shell := be-mvp-two-guests-shell-gcc.img
K3B_SESSION_FILE_two-guests-shell := \
	$(MVP_DIR)/scenarios/two-guests/sessions/shell.json

K3B_SCENARIO_te-poc-shell := te-poc
K3B_DESCRIPTOR_te-poc-shell := te-poc-shell
K3B_FORM_te-poc-shell := second
K3B_BOARD_IMAGE_te-poc-shell := \
	$(BUILD)/variants/gcc/te-poc-shell/be-mvp-boot.img
K3B_ELF_te-poc-shell := $(BUILD)/variants/gcc/te-poc-shell/be-mvp.elf
K3B_EXPECT_te-poc-shell := $(GEN)/te-poc/expect/te-poc-shell.json
K3B_REFERENCE_te-poc-shell := $(BUILD)/references/gcc/te-poc-shell.json
K3B_STAGED_te-poc-shell := be-mvp-te-poc-shell-gcc.img
K3B_SESSION_FILE_te-poc-shell := \
	$(MVP_DIR)/scenarios/te-poc/sessions/shell.json

K3B_SCENARIO_anchor-shell := anchor
K3B_DESCRIPTOR_anchor-shell := anchor-shell
K3B_FORM_anchor-shell := second
K3B_BOARD_IMAGE_anchor-shell := \
	$(BUILD)/variants/gcc/anchor-shell/be-mvp-boot.img
K3B_ELF_anchor-shell := $(BUILD)/variants/gcc/anchor-shell/be-mvp.elf
K3B_EXPECT_anchor-shell := $(GEN)/anchor/expect/anchor-shell.json
K3B_REFERENCE_anchor-shell := $(BUILD)/references/gcc/anchor-shell.json
K3B_STAGED_anchor-shell := be-mvp-anchor-shell-gcc.img
K3B_SESSION_FILE_anchor-shell := \
	$(MVP_DIR)/scenarios/anchor/sessions/shell.json

# The board gate's steps, in order; each fragment adds its own.
K3B_GATE_STEPS :=
