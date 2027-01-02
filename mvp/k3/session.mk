# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jmorris@namei.org>
ifneq ($(origin MVP_MAKE_CONTROL),file)
$(error mvp/k3/session.mk is read through mvp/Makefile: make -C mvp TARGET)
endif
# M11-B: the sittings' readings, and the session's driver.
#
# The sittings at the board (planning/mvp-m11-board-addendum.md, "The
# sittings, and their sessions"; M11-B1), each by its name, one step at a
# time, by tools/k3-sitting.py:
#
#   make -C mvp k3-sitting K3_SITTING=NAME K3_SITTING_STEP=STEP \
#       K3_RUN_ROOT=DIR K3_SERIAL_LOG=FILE [K3_WORD=...] [K3_HUMAN_SAID=...] \
#       [K3_REHEARSAL=...] [K3_SITTING_RESUME=STEP]
#
# (./mvp/mvp k3-sitting STEP ... runs it), with the gate's record and the
# card images of build/mvp/k3/, this tree as the source, and the
# workstation's USB bus; the sitting's record, once it has closed or
# stopped, a board record under mvp/results/ (tools/evidence.py --sitting):
#
#   make -C mvp k3-sitting-record K3_SITTING=NAME K3_RUN_ROOT=DIR
#
# and in tools-check (tier 1), k3-session-check:
# the driver's self-test and the sittings' dry run on stand-ins
# (tests/run-tool-dry-run.sh BUILD OUT sittings, tests/test-k3-session.sh),
# on the build's images, expectations, and references.

# The sittings, by name: each one's form, the `sitting` of every image's
# board.json that it runs (first, the boundary off and the board's facts
# read; second, the boundary on and the first's facts held, observed.json);
# its sessions, IMAGE:BOOTS:STAGED, in their order, BOOTS a count, or
# COUNT+SPARES for spare boots, each only in place of a boot whose one
# finding was a path above half its window; and its record's title. The
# last (K3B_SITTING_LAST) is the one after which the card reader's access
# rule goes.
#
# M11-B's two (B-10's table, and QB12's three runs of a scenario image and
# one of a hostile-monitor image), which have run. Their image of the first
# form, two-guests-off, is no longer among the images under test
# (common.mk), so its names are written here.
#
# MVP 2.0's two, over the ten images under test: three runs of a scenario
# image, with two spare boots for restart, and two of a hostile-monitor or
# a shell image, on one day or on two, what may fail first (anchor first,
# the one scenario with a board record of its own to compare with).
K3B_SITTINGS := first second mvp2-a mvp2-b
K3B_SITTING_LAST := mvp2-b
K3B_SESSION_OFF := two-guests-off
K3B_SITTING_FORM_first := first
K3B_SESSION_first := $(K3B_SESSION_OFF):3:be-mvp-two-guests-off-gcc.img
K3B_SITTING_TITLE_first := M11-B COM260 sitting first
K3B_SITTING_FORM_second := second
K3B_SESSION_second := anchor:3:$(K3B_STAGED_anchor) \
	k3-breach-g1:1:$(K3B_STAGED_k3-breach-g1) \
	k3-breach-c:1:$(K3B_STAGED_k3-breach-c)
K3B_SITTING_TITLE_second := M11-B COM260 sitting second
K3B_SITTING_FORM_mvp2-a := second
K3B_SESSION_mvp2-a := anchor:3:$(K3B_STAGED_anchor) \
	restart:3+2:$(K3B_STAGED_restart) remap:3:$(K3B_STAGED_remap) \
	k3-breach-g1:2:$(K3B_STAGED_k3-breach-g1) \
	k3-breach-c:2:$(K3B_STAGED_k3-breach-c)
K3B_SITTING_TITLE_mvp2-a := MVP 2.0 COM260 sitting mvp2-a
K3B_SITTING_FORM_mvp2-b := second
K3B_SESSION_mvp2-b := two-guests:3:$(K3B_STAGED_two-guests) \
	te-poc:3:$(K3B_STAGED_te-poc) \
	two-guests-shell:2:$(K3B_STAGED_two-guests-shell) \
	te-poc-shell:2:$(K3B_STAGED_te-poc-shell) \
	anchor-shell:2:$(K3B_STAGED_anchor-shell)
K3B_SITTING_TITLE_mvp2-b := MVP 2.0 COM260 sitting mvp2-b
# The form of each image of M11-B's sittings, for the dry run.
K3B_SESSION_FORMS := $(K3B_SESSION_OFF)=first anchor=second \
	k3-breach-g1=second k3-breach-c=second
# $(1) a sitting: --form, --last, and --observed as it needs them, and
# --session-file IMAGE=PATH for each shell image of its plan, the session
# file that the console tool types into it (common.mk's row).
k3b_sitting_args = --form $(K3B_SITTING_FORM_$(1)) \
	$(if $(filter $(1),$(K3B_SITTING_LAST)),--last) \
	$(if $(filter second,$(K3B_SITTING_FORM_$(1))),\
	--observed $(K3B_DIR)/observed.json) \
	$(foreach i,$(foreach e,$(K3B_SESSION_$(1)),$(firstword \
	$(subst :, ,$(e)))),$(if $(K3B_SESSION_FILE_$(i)),--session-file \
	$(i)=$(strip $(K3B_SESSION_FILE_$(i)))))
K3B_SESSION_TOOL := $(PYTHON) -I -B $(MVP_DIR)/tools/k3-sitting.py
# The dry run's boots from a card are whole, passing captures
# (tests/test-k3-form.py --write-card-fixtures): anchor's authority report
# and measured inputs, then each image's expectation and board image, and
# the board's two hostile-monitor images' references (k3/breach.mk), which
# lie beside the board's and not among the build's; and, for its sitting of
# a typed shell and spare boots, anchor's shell image (its typed session's
# keys and nonce beside it) and restart, with their references.
K3B_SESSION_BREACH := k3-breach-g1 k3-breach-c
K3B_SESSION_TYPED := anchor-shell restart
K3B_SESSION_CAPTURES = --report $(ANCHOR_REPORT) $(MEASURED_ARGS) \
	$(K3B_SESSION_OFF)=$(GEN)/expect/$(K3B_SESSION_OFF).json:$(call \
	off_dir,gcc,$(K3B_SESSION_OFF))/be-mvp-boot.img \
	anchor=$(K3B_EXPECT_anchor):$(K3B_BOARD_IMAGE_anchor) \
	$(foreach i,$(K3B_SESSION_BREACH) $(K3B_SESSION_TYPED),$(i)=$(strip \
	$(K3B_EXPECT_$(i))):$(strip $(K3B_BOARD_IMAGE_$(i))):$(strip \
	$(K3B_REFERENCE_$(i))))

ifneq ($(filter k3-sitting k3-sitting-record,$(MAKECMDGOALS)),)
ifeq ($(K3_RUN_ROOT),)
$(error $(MAKECMDGOALS) needs K3_RUN_ROOT, the sitting's directory)
endif
ifeq ($(filter $(K3_SITTING),$(K3B_SITTINGS)),)
$(error $(MAKECMDGOALS) needs K3_SITTING, one of the sittings: $(K3B_SITTINGS))
endif
endif

.PHONY: k3-sitting k3-sitting-record k3-session-check

k3-sitting:
	K3CTL_PIN=$(K3CTL_PIN) $(K3B_SESSION_TOOL) --sitting $(K3_SITTING) \
		$(call k3b_sitting_args,$(K3_SITTING)) \
		--plan '$(K3B_SESSION_$(K3_SITTING))' \
		--build $(BUILD) --gate $(K3B_GATE) --cards $(K3B_CARD) \
		--usb /sys/bus/usb/devices --source $(REPO_ROOT) \
		$(K3_SITTING_STEP)

# The record judges each boot again with the inputs that the sitting ran
# on, so it builds nothing first.
k3-sitting-record:
	$(EVIDENCE) --sitting $(K3_RUN_ROOT) --name $(K3_SITTING) \
		--build $(BUILD) --gate $(K3B_GATE) --source $(REPO_ROOT) \
		$(if $(filter second,$(K3B_SITTING_FORM_$(K3_SITTING))),\
		--observed $(K3B_DIR)/observed.json) \
		--out $(MVP_DIR)/results/$(notdir $(K3_RUN_ROOT)) \
		--title "$(K3B_SITTING_TITLE_$(K3_SITTING))"

tools-check: k3-session-check

k3-session-check: $(MVP_EXPECT_STAMP) $(TE_POC_EXPECT_STAMP) \
		$(ANCHOR_EXPECT_STAMP) $(MEASURED_INPUTS) \
		$(foreach i,$(K3B_SESSION_BREACH),$(K3B_REFERENCE_$(i))) | references
	mkdir -p $(K3B_RECORDS) $(K3B_WORK)
	set -o pipefail; PYTHON=$(PYTHON) \
		K3_SITTING_PLAN_first='$(K3B_SESSION_first)' \
		K3_SITTING_PLAN_second='$(K3B_SESSION_second)' \
		K3_SITTING_PLAN_mvp2_a='$(K3B_SESSION_mvp2-a)' \
		K3_SITTING_PLAN_mvp2_b='$(K3B_SESSION_mvp2-b)' \
		K3_SITTING_TABLE='$(foreach i,$(K3B_IMAGES),$(i)=$(K3B_FORM_$(i)))' \
		K3_SITTING_SESSION_FILES='$(foreach i,$(K3B_IMAGES),$(if \
		$(K3B_SESSION_FILE_$(i)),$(i)=$(strip $(K3B_SESSION_FILE_$(i)))))' \
		K3_SITTING_CAPTURES='$(K3B_SESSION_CAPTURES)' \
		K3_SITTING_IMAGES='$(K3B_SESSION_FORMS)' \
		$(MVP_DIR)/tests/run-tool-dry-run.sh $(BUILD) $(K3B_WORK)/session \
		sittings 2>&1 | tee $(K3B_RECORDS)/k3-session-check.txt
