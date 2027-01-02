# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jmorris@namei.org>
#
# M11-B's frame (planning/mvp-m11-board-addendum.md, B-1, B-10;
# tools/k3-frame.py): the source policy of mvp/k3/ and of the board's new
# tools, and the extents of the images under test's descriptors in U-Boot's
# two readers (tests/test-k3-extents.py; the preflight's reader is
# tools.mk's platform-probe-check), in tools-check (tier 1); and the board
# gate (tier 2), which check never names:
#
#   make -C mvp k3-board-gate K3_PUBLISHED=DIR
#   make -C mvp k3-gate-same K3_ROUND=NAME[,NAME...]
#
# DIR is the absolute path of the board vendor's release directory as
# published. The first step checks each file that published-pins.txt pins
# there, by size and SHA-256; every other step depends on it and joins
# K3B_GATE_STEPS; then the gate writes its record, under
# build/mvp/k3/gate/record/.
#
# k3-gate-same runs at a release's candidate, after its check, its board
# gate, and its card images (k3-card, for each image and size of card
# that a card line of the sitting pins names). It compares the gate's
# record with the round of board runs, whose sittings' records are
# mvp/results/NAME, one for each NAME of K3_ROUND: in every record, the
# same gate but for its commit, the same tool lock and sitting pins, and
# the same outputs of no image; each image passed in at least one record,
# and in each record where it passed, its outputs the same and every boot
# of it of its board image; each firmware and card image of its pin; and
# each board image the one that the check built (tools/k3-frame.py same).
# A boot of an image in a record where the image did not pass is not
# counted. It reads no published file, and writes
# build/mvp/k3/gate/same.txt.
ifneq ($(origin MVP_MAKE_CONTROL),file)
$(error mvp/k3/frame.mk is read through mvp/Makefile: make -C mvp TARGET)
endif

K3B_FRAME := $(PYTHON) -I -B $(MVP_DIR)/tools/k3-frame.py

K3B_GATE_GOALS := $(filter-out k3-gate-same,\
	$(filter k3-board-gate k3-gate-%,$(MAKECMDGOALS)))
ifneq ($(K3B_GATE_GOALS),)
ifeq ($(K3_PUBLISHED),)
$(error BE_MVP_K3_GATE: FAIL no K3_PUBLISHED: make -C mvp k3-board-gate K3_PUBLISHED=DIR (the published release directory's absolute path))
endif
endif
ifneq ($(filter k3-gate-same,$(MAKECMDGOALS)),)
ifeq ($(K3_ROUND),)
$(error BE_MVP_K3_GATE: FAIL no K3_ROUND: make -C mvp k3-gate-same \
    K3_ROUND=NAME[,NAME...], the round's sittings' records under \
    mvp/results/)
endif
endif
K3B_COMMA := ,
K3B_SAME_ROUNDS = $(foreach name,$(subst $(K3B_COMMA), ,$(K3_ROUND)),\
	--round $(MVP_DIR)/results/$(name))

.PHONY: k3-frame-check k3-extents-check k3-gate-published k3-board-gate \
	k3-gate-same

tools-check: k3-frame-check

k3-frame-check:
	mkdir -p $(K3B_RECORDS)
	set -o pipefail; { $(K3B_FRAME) --self-test \
		--scratch $(TMPDIR)/k3-frame-self-test && \
		$(K3B_FRAME) check --root $(REPO_ROOT); } | \
		tee $(K3B_RECORDS)/k3-frame-check.txt

tools-check: k3-extents-check

k3-extents-check:
	mkdir -p $(K3B_RECORDS) $(K3B_WORK)
	set -o pipefail; $(PYTHON) -I -B $(MVP_DIR)/tests/test-k3-extents.py \
		--scratch $(K3B_WORK)/extents | tee $(K3B_RECORDS)/$@.txt

K3B_GATE_STEPS += k3-gate-published

k3-gate-published:
	rm -rf $(K3B_GATE)
	mkdir -p $(K3B_BUILD)
	mkdir -m 700 $(K3B_GATE) $(K3B_GATE)/record $(K3B_GATE)/record/steps
	$(K3B_FRAME) published --pins $(K3B_PUBLISHED_PINS) \
		--dir $(K3_PUBLISHED) --out $(K3B_GATE)/record/steps/$@.txt

k3-board-gate: k3-gate-published
	$(K3B_FRAME) record --gate $(K3B_GATE) --pins $(K3B_PUBLISHED_PINS) \
		$(K3B_GATE_STEPS)

k3-gate-same:
	rm -f $(K3B_GATE)/same.txt
	$(K3B_FRAME) same --gate $(K3B_GATE) $(K3B_SAME_ROUNDS) \
		--pins $(K3B_CARD_SITTING_PINS) --cards $(K3B_CARD) \
		--check $(BUILD)/evidence/check/images.sha256 \
		--lock $(MVP_DIR)/tools/lock/tool-lock.conf \
		--out $(K3B_GATE)/same.txt
