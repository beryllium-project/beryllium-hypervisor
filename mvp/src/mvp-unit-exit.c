// SPDX-License-Identifier: GPL-3.0-only
/*
 * Copyright (C) 2026 James Morris <jmorris@namei.org>
 *
 * Purpose: io-service's exits on the owner's hart
 *          (planning/mvp-m15-design.md, 4.6 and 4.7): the decode of a
 *          trapped access from the saved record alone, the configuration
 *          window's answer from the unit's copy and 00:00.0's read-only
 *          copy, and the identity that a store to the interrupt file's page
 *          raises.
 * Trust:   restricted C with bounded loops. No CSR, fence, or I/O: it reads
 *          the saved record, the copies, and the mask table, and writes the
 *          frame and the unit's copy alone.
 * Scope:   io-service's monitors (BE_MVP_IO_SERVICE), which alone link it,
 *          and the host tests; see mvp-unit.h.
 */
#include "mvp-unit.h"

#define CAUSE_LOAD_GUEST_PAGE	BE_U64_C(21)
#define CAUSE_STORE_GUEST_PAGE	BE_U64_C(23)
/* A transformed instruction's bits 1:0: 3 from a 32-bit one, 1 from a
 * compressed one; its fields. */
#define LENGTH_MASK		BE_U64_C(3)
#define FROM_FULL		BE_U64_C(3)
#define FROM_COMPRESSED		BE_U64_C(1)
#define FIELD_MASK		BE_U64_C(0x1f)
#define RD_SHIFT		7U
#define FUNCT3_SHIFT		12U
#define FUNCT3_MASK		BE_U64_C(7)
#define OFFSET_SHIFT		15U
#define RS2_SHIFT		20U
#define LOAD_IMM_SHIFT		20U
#define STORE_IMM_SHIFT		25U
#define FUNCT3_LD		BE_U64_C(3)
#define FUNCT3_INVALID		BE_U64_C(7)
#define FUNCT3_UNSIGNED		BE_U64_C(4)
#define FUNCT3_WIDTH		BE_U64_C(3)
#define PAGE_SHIFT		12U
#define PAGE_MASK		BE_U64_C(0xfff)
#define WORD_ONES		BE_U64_C(0xffffffff)
/* The interrupt file's seteipnum_le and seteipnum_be, and its identities. */
#define FILE_LE			BE_U64_C(0)
#define FILE_BE			BE_U64_C(4)
#define IDENTITY_LIMIT		BE_U64_C(256)

static const struct be_mvp_unit_access no_access = { 0U, 0U, 0U, 0U, 0U,
						      0U, 0U, 0U };

/*
 * A transformed load or store: its width, sign, register, and length into
 * @access; 0 for anything else, an access at an address offset (a
 * misaligned one) among it.
 */
static int decode_instruction(be_u64 htinst, be_u64 cause,
			      struct be_mvp_unit_access *access)
{
	be_u64 opcode = (htinst >> BE_MVP_HTINST_OPCODE_SHIFT) &
			BE_MVP_HTINST_OPCODE_MASK;
	be_u64 funct3 = (htinst >> FUNCT3_SHIFT) & FUNCT3_MASK;

	if (htinst == 0U || htinst >= BE_MVP_HTINST_LIMIT ||
	    ((htinst >> OFFSET_SHIFT) & FIELD_MASK) != 0U)
		return 0;
	if ((htinst & LENGTH_MASK) == FROM_FULL)
		access->length = 4U;
	else if ((htinst & LENGTH_MASK) == FROM_COMPRESSED)
		access->length = 2U;
	else
		return 0;
	if (cause == CAUSE_LOAD_GUEST_PAGE && opcode == BE_MVP_OPCODE_LOAD &&
	    (htinst >> LOAD_IMM_SHIFT) == 0U && funct3 != FUNCT3_LD &&
	    funct3 != FUNCT3_INVALID) {
		access->store = 0U;
		access->width = BE_U64_C(1) << (funct3 & FUNCT3_WIDTH);
		access->sign = funct3 < FUNCT3_UNSIGNED ? 1U : 0U;
		access->reg = (htinst >> RD_SHIFT) & FIELD_MASK;
		return 1;
	}
	if (cause == CAUSE_STORE_GUEST_PAGE && opcode == BE_MVP_OPCODE_STORE &&
	    (htinst >> STORE_IMM_SHIFT) == 0U &&
	    ((htinst >> RD_SHIFT) & FIELD_MASK) == 0U && funct3 < FUNCT3_LD) {
		access->store = 1U;
		access->width = BE_U64_C(1) << funct3;
		access->sign = 0U;
		access->reg = (htinst >> RS2_SHIFT) & FIELD_MASK;
		return 1;
	}
	return 0;
}

be_u64 be_mvp_unit_decode(const struct be_mvp_exit *record,
			  const struct be_mvp_unit_window *window,
			  struct be_mvp_unit_access *access)
{
	struct be_mvp_unit_access found = no_access;
	be_u64 cause;
	be_u64 gpa;

	if (access != (struct be_mvp_unit_access *)0)
		*access = no_access;
	if (record == (const struct be_mvp_exit *)0 ||
	    window == (const struct be_mvp_unit_window *)0 ||
	    access == (struct be_mvp_unit_access *)0)
		return BE_MVP_UNIT_ACCESS_NONE;
	cause = record->frame.scause;
	/* A guest-page fault from VS mode, its GVA in stval. */
	if ((cause != CAUSE_LOAD_GUEST_PAGE &&
	     cause != CAUSE_STORE_GUEST_PAGE) ||
	    (record->hstatus & BE_MVP_HSTATUS_SPV) == 0U ||
	    (record->hstatus & BE_MVP_HSTATUS_SPVP) == 0U ||
	    (record->hstatus & BE_MVP_HSTATUS_GVA) == 0U ||
	    record->frame.htval >= BE_MVP_HTVAL_LIMIT ||
	    !decode_instruction(record->htinst, cause, &found))
		return BE_MVP_UNIT_ACCESS_NONE;
	gpa = (record->frame.htval << BE_MVP_HTVAL_SHIFT) |
	      (record->frame.stval & BE_MVP_GPA_LOW_MASK);
	if ((gpa & (found.width - 1U)) != 0U)
		return BE_MVP_UNIT_ACCESS_NONE;
	if (gpa >= window->config_gpa &&
	    gpa - window->config_gpa < window->config_bytes) {
		be_u64 page = (gpa - window->config_gpa) >> PAGE_SHIFT;

		found.kind = BE_MVP_UNIT_ACCESS_CONFIG;
		found.target = page == window->unit_page ?
				       BE_MVP_UNIT_TARGET_UNIT :
			       page == window->host_page ?
				       BE_MVP_UNIT_TARGET_HOST :
				       BE_MVP_UNIT_TARGET_ABSENT;
		found.offset = (gpa - window->config_gpa) & PAGE_MASK;
		*access = found;
		return BE_MVP_UNIT_ACCESS_CONFIG;
	}
	/* The file's seteipnum_le or seteipnum_be, by a 4-byte store alone. */
	if ((gpa == window->file_gpa + FILE_LE ||
	     gpa == window->file_gpa + FILE_BE) &&
	    found.store != 0U && found.width == 4U) {
		found.kind = BE_MVP_UNIT_ACCESS_FILE;
		found.offset = gpa - window->file_gpa;
		*access = found;
		return BE_MVP_UNIT_ACCESS_FILE;
	}
	return BE_MVP_UNIT_ACCESS_NONE;
}

/* The bits of an access of @width bytes. */
static be_u64 lanes_of(be_u64 width)
{
	return width == 4U ? WORD_ONES : (BE_U64_C(1) << (8U * width)) - 1U;
}

/* Whether @access is one that its consumer may act on. */
static int access_valid(const struct be_mvp_unit_access *access,
			be_u64 kind)
{
	return access->kind == kind && access->reg <= FIELD_MASK &&
	       (access->width == 1U || access->width == 2U ||
		access->width == 4U) &&
	       access->offset <= PAGE_MASK &&
	       (access->offset & (access->width - 1U)) == 0U &&
	       (access->length == 2U || access->length == 4U) &&
	       access->store <= 1U;
}

be_u64 be_mvp_unit_config(const struct be_mvp_unit_access *access,
			  struct be_r4_frame *frame, be_u32 *copy,
			  const be_u32 *host,
			  const struct be_mvp_unit_mask *masks, be_u64 count)
{
	be_u64 lanes;
	be_u64 shift;
	be_u64 word;
	be_u64 value;
	be_u64 mask = 0U;
	be_u64 index;

	if (access == (const struct be_mvp_unit_access *)0 ||
	    frame == (struct be_r4_frame *)0 || copy == (be_u32 *)0 ||
	    host == (const be_u32 *)0 ||
	    (masks == (const struct be_mvp_unit_mask *)0 && count != 0U) ||
	    !access_valid(access, BE_MVP_UNIT_ACCESS_CONFIG))
		return 0U;
	lanes = lanes_of(access->width);
	shift = 8U * (access->offset & 3U);
	word = access->offset >> 2;
	frame->sepc += access->length;
	if (access->store == 0U) {
		value = WORD_ONES;
		if (access->target == BE_MVP_UNIT_TARGET_UNIT)
			value = copy[word];
		else if (access->target == BE_MVP_UNIT_TARGET_HOST)
			value = host[word];
		value = (value >> shift) & lanes;
		if (access->sign != 0U &&
		    (value >> (8U * access->width - 1U)) != 0U)
			value |= ~lanes;
		if (access->reg != 0U)
			frame->gpr[access->reg - 1U] = value;
		return BE_MVP_UNIT_READ;
	}
	if (access->target != BE_MVP_UNIT_TARGET_UNIT)
		return BE_MVP_UNIT_DROPPED;
	for (index = 0U; index < count; ++index)
		if (masks[index].word == word)
			mask |= masks[index].mask;
	mask &= lanes << shift;
	if (mask == 0U)
		return BE_MVP_UNIT_DROPPED;
	value = access->reg == 0U ? 0U : frame->gpr[access->reg - 1U];
	copy[word] = (be_u32)((copy[word] & ~mask) |
			      (((value & lanes) << shift) & mask));
	return BE_MVP_UNIT_WRITTEN;
}

be_u64 be_mvp_unit_file_identity(const struct be_mvp_unit_access *access,
				 struct be_r4_frame *frame)
{
	be_u64 value;

	if (access == (const struct be_mvp_unit_access *)0 ||
	    frame == (struct be_r4_frame *)0 ||
	    !access_valid(access, BE_MVP_UNIT_ACCESS_FILE) ||
	    access->store == 0U || access->width != 4U ||
	    (access->offset != FILE_LE && access->offset != FILE_BE))
		return 0U;
	value = access->reg == 0U ? 0U :
		frame->gpr[access->reg - 1U] & WORD_ONES;
	if (access->offset == FILE_BE)
		value = ((value & 0xffU) << 24) | ((value & 0xff00U) << 8) |
			((value >> 8) & 0xff00U) | (value >> 24);
	if (value == 0U || value >= IDENTITY_LIMIT)
		return 0U;
	frame->sepc += access->length;
	return value;
}
