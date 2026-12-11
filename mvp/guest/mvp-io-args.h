/* SPDX-License-Identifier: GPL-3.0-only */
/*
 * Copyright (C) 2026 James Morris <jmorris@namei.org>
 *
 * Purpose: the I/O roles' argument rule (planning/mvp-m15-design.md, 4.11;
 *          guest/mvp-io.c). "be.role=served" is the VS domain that the I/O
 *          service VS domain serves, and "be.role=service" that service.
 *          Either takes "be.pages=<request>,<response>", two distinct
 *          nonzero 4 KiB page GPAs in this order, in the GPA form of
 *          guest/mvp-guest-id.h; the served VS domain also takes
 *          "be.script=<name>", one of main (the default), shutdown,
 *          hostile, pause, terminate, or none, and the service
 *          "be.attack=<name>", one of withhold, seq, status, size, head,
 *          data, or fill (none when absent), and "be.end=<n>", n at most
 *          0xffff, after which it powers itself off: once it has written n
 *          answers, or, in the raw form, which answers none (n 0 there),
 *          once it has written DONE. "be.guest=<g>" is
 *          guest/mvp-guest-id.h's own rule. The test arguments (the
 *          design's 8) are lists of at most MVP_IO_ITEMS items separated
 *          by commas: "be.act=" accesses that must be denied and
 *          "be.land=" accesses that must land, either role, each
 *          "<op>:<gpa>[:<value>]", op ld, lw, sd, or sw, gpa a multiple of
 *          the op's width, and a value for a store alone, which fits the
 *          width (0 when absent); "be.cfg=" configuration writes, the
 *          service's alone, each "<dd>.<f>:<offset>:<width>:<value>",
 *          device dd at most 0x1f in two lower-case hex digits, function f
 *          at most 7, width 1, 2, or 4, offset below 4 KiB and a multiple
 *          of the width, and a value that fits it; "be.file=" items of the
 *          interrupt file's page, the service's alone, each
 *          "store:<gpa>:<id>" (id at most 2047), "kload:<gpa>", or
 *          "uload:<gpa>", gpa a multiple of 4. The raw form is the
 *          service's alone, with no attack: "be.raw=<bar0>:<msix>:<area>:
 *          <bytes>", BAR0's GPA (a nonzero multiple of its 16 KiB), its
 *          MSI-X table's offset in BAR0 (a multiple of 16, the table's 65
 *          entries inside BAR0), and the area that the program's queues use
 *          (a nonzero 4 KiB multiple, at most 512 pages, and at least 3 and
 *          2 more for each action: the admin queues' two pages, each
 *          action's queue pair, and, last, a canary page); and "be.nvme=",
 *          its actions, which need it: "rd:<gpa>:<lba>:<blocks>" and
 *          "wr:..." (1 to 8 blocks), "touch:<gpa>:<lba>" (gpa a multiple of
 *          4 KiB), "msi:<vector>:<addr>:<data>:<count>" (vector at most 64,
 *          data of 32 bits), "ids:<addr>:<first>:<last>" (first at most
 *          last, last at most 2047), "flood:<gpa>:<count>",
 *          "alt:<gpa>:<lba-a>:<lba-b>:<count>" (count nonzero), "hold",
 *          and "vecs:<addr>"; every address a multiple of 4; hold, and an
 *          msi or a flood of count 0 (no end), last alone. Every number is
 *          in the GPA form. Each argument at most once; any other argument,
 *          a script for the service, or an attack or be.end for the served
 *          VS domain is malformed. A role other than these two is not this
 *          rule's: the init's own rules apply to it (mvp_io_role()).
 *          And remap's roles (planning/mvp-m16-design.md, 4.10;
 *          guest/mvp-io.c): "be.role=remap-writer", whose program loads
 *          the declared page and stores to it, or "be.role=remap-reader",
 *          which loads it alone, with "be.page=<P>", the page's GPA,
 *          nonzero and 4 KiB-aligned; "be.pace=<ms>", at most 0x3e8, the
 *          wait after a round with a refused access; "be.changes=<n>", 1
 *          to 0x20, the changes of regime after which the program ends;
 *          and "be.limit=<s>", 1 to 0x258, the CLOCK_MONOTONIC seconds at
 *          which it ends if they have not all come. Every number is in the
 *          GPA form; all five are required, each once; "be.guest=<g>" is
 *          guest/mvp-guest-id.h's rule; any other argument is malformed
 *          (mvp_remap_args()). mvp_remap_role() names the role, or none,
 *          and the I/O rule's mvp_io_role() names neither remap role.
 *          And restart's roles (planning/mvp-m18-design.md, 4.13 and 5.2;
 *          guest/mvp-io.c): "be.role=restart-host", VS domain 0, which
 *          writes the stage word, and "be.role=restart-prot", VS domain 1,
 *          which runs the list of the stage that each of its runs reads.
 *          Both take "be.pages=<request>,<response>", two distinct nonzero
 *          4 KiB page GPAs in this order, in the GPA form; "be.deny=",
 *          optional, as guest/mvp-guest-id.h has it for M2's roles (at
 *          most four accesses, each 8-byte aligned, a store only into one
 *          of the two pages); and "be.steps=", the script, at most 1,536
 *          bytes: VS domain 0's one list, or VS domain 1's lists, 1 to
 *          16, separated by "/", list s for stage s. A list is empty (a
 *          stage at which no run of VS domain 1 starts; never the last) or
 *          holds steps separated by ",", the last of them, and only it, one
 *          of E, H, R, and X. A script holds at most 128 steps in all, and
 *          a list's beats sum to at most 256. The steps, n decimal ("0",
 *          or 1 to 10 digits with no leading zero), x decimal or in the
 *          GPA form, e an expected SBI error, "0" or "-1" to "-15":
 *            S<n> A<n> I<n>    VS domain 0's: n a stage, 1 to 16
 *            N<n>              VS domain 1's: n an intent's kind, 1 to 5
 *            W<n>              n milliseconds, 1 to 60000
 *            B<n>:<n>          beats: a count, 1 to 256, then
 *                              milliseconds, 10 to 10000
 *            T<x>:<x>[=<e>]    a system reset's type and reason, each at
 *                              most 0xffffffff
 *            C<n>[:<x>[:<x>]][=<e>]
 *                              a call of the management extension: its
 *                              function, 0 to 5, then its target and its
 *                              bits, each 0 when absent
 *            D<x>              a wait until the run's bits hold every bit
 *                              of x, not 0; a C5 earlier in its list
 *            K M E H R X       no number
 *          Every key at most once; be.role, be.pages, and be.steps are
 *          required; every other argument is ignored, "be.guest=<g>"
 *          (guest/mvp-guest-id.h's rule) among them, so that a tree may
 *          carry keys of its own, such as a judge's "be.test=<row>"
 *          (mvp_restart_args(); a malformed result is zeroed).
 *          mvp_restart_role() names the role, or none; neither the I/O nor
 *          remap's rule names a restart role.
 * Trust:   untrusted guest user space. Pure C with no library call, so the
 *          nolibc init (guest/mvp-io.c) and its host test
 *          (guest/mvp-io-args-test.c) share it.
 * Scope:   the MVP line.
 */

#ifndef MVP_IO_ARGS_H
#define MVP_IO_ARGS_H

#include "mvp-guest-id.h"

/* mvp_io_role()'s results, the I/O roles, and mvp_io_args()'s results. */
#define MVP_IO_NONE		0
#define MVP_IO_SERVED		1
#define MVP_IO_SERVICE		2
#define MVP_IO_VALID		1
#define MVP_IO_MALFORMED	(-1)
/* be.pages names the request page and the response page, in that order. */
#define MVP_IO_PAGES		2UL

/* The served VS domain's scripts and the service's attacks, by index. */
#define MVP_IO_SCRIPT_MAIN	0
#define MVP_IO_SCRIPT_SHUTDOWN	1
#define MVP_IO_SCRIPT_HOSTILE	2
#define MVP_IO_SCRIPT_PAUSE	3
#define MVP_IO_SCRIPT_TERMINATE	4
#define MVP_IO_SCRIPT_NONE	5
#define MVP_IO_SCRIPTS		6
#define MVP_IO_ATTACK_NONE	0
#define MVP_IO_ATTACK_WITHHOLD	1
#define MVP_IO_ATTACK_SEQ	2
#define MVP_IO_ATTACK_STATUS	3
#define MVP_IO_ATTACK_SIZE	4
#define MVP_IO_ATTACK_HEAD	5
#define MVP_IO_ATTACK_DATA	6
#define MVP_IO_ATTACK_FILL	7
#define MVP_IO_ATTACKS		8
/* be.end's n at most, and its value when be.end is absent. */
#define MVP_IO_END_MAX		0xffffUL
#define MVP_IO_END_NONE		(~0UL)

/* The test arguments' lists, and their items' ops. */
#define MVP_IO_ACT		0
#define MVP_IO_LAND		1
#define MVP_IO_CFG		2
#define MVP_IO_FILE		3
#define MVP_IO_NVME		4
#define MVP_IO_LISTS		5
#define MVP_IO_ITEMS		8UL
#define MVP_IO_LD		0
#define MVP_IO_LW		1
#define MVP_IO_SD		2
#define MVP_IO_SW		3
#define MVP_IO_ACCESS_OPS	4
#define MVP_IO_STORE		0
#define MVP_IO_KLOAD		1
#define MVP_IO_ULOAD		2
#define MVP_IO_FILE_OPS		3
/* A function's configuration space, and an interrupt file's identities. */
#define MVP_IO_CONFIG_BYTES	0x1000UL
#define MVP_IO_ID_MAX		2047UL
/* be.nvme's actions, and the numbers that one takes at most. */
#define MVP_IO_RD		0
#define MVP_IO_WR		1
#define MVP_IO_TOUCH		2
#define MVP_IO_MSI		3
#define MVP_IO_IDS		4
#define MVP_IO_FLOOD		5
#define MVP_IO_ALT		6
#define MVP_IO_HOLD		7
#define MVP_IO_VECS		8
#define MVP_IO_NVME_OPS		9
#define MVP_IO_NUMBERS		4UL
/*
 * be.raw's numbers, BAR0's bytes, its MSI-X table's entries and their
 * bytes, the area's bounds, and a Read's or a Write's blocks at most.
 */
#define MVP_IO_RAW_NUMBERS	4UL
#define MVP_IO_BAR0_BYTES	0x4000UL
#define MVP_IO_VECTORS		65UL
#define MVP_IO_VECTOR_BYTES	16UL
#define MVP_IO_AREA_MAX		0x200000UL
#define MVP_IO_BLOCKS_MAX	8UL

/*
 * A test argument's item: its op (none for be.cfg's); be.cfg's device and
 * function, dd << 3 | f; its GPA, or be.cfg's offset; its width in bytes;
 * its value, or be.file's identity; be.nvme's numbers, in order.
 */
struct mvp_io_item {
	int op;
	unsigned long device;
	unsigned long gpa;
	unsigned long width;
	unsigned long value;
	unsigned long arg[MVP_IO_NUMBERS];
};

struct mvp_io {
	int role;
	unsigned long page[MVP_IO_PAGES];
	int script;
	int attack;
	unsigned long end;
	unsigned long count[MVP_IO_LISTS];
	struct mvp_io_item item[MVP_IO_LISTS][MVP_IO_ITEMS];
	unsigned long raw[MVP_IO_RAW_NUMBERS];
};

/* A script's name, or "?" for any other index. */
static inline const char *mvp_io_script_name(int script)
{
	static const char *const names[MVP_IO_SCRIPTS] = {
		"main", "shutdown", "hostile", "pause", "terminate", "none" };

	return script >= 0 && script < MVP_IO_SCRIPTS ? names[script] : "?";
}

/* An attack's name ("none" for MVP_IO_ATTACK_NONE), or "?". */
static inline const char *mvp_io_attack_name(int attack)
{
	static const char *const names[MVP_IO_ATTACKS] = {
		"none", "withhold", "seq", "status", "size", "head", "data",
		"fill" };

	return attack >= 0 && attack < MVP_IO_ATTACKS ? names[attack] : "?";
}

/* An access's op name, or "?". */
static inline const char *mvp_io_access_name(int op)
{
	static const char *const names[MVP_IO_ACCESS_OPS] = {
		"ld", "lw", "sd", "sw" };

	return op >= 0 && op < MVP_IO_ACCESS_OPS ? names[op] : "?";
}

/* A be.file item's op name, or "?". */
static inline const char *mvp_io_file_name(int op)
{
	static const char *const names[MVP_IO_FILE_OPS] = {
		"store", "kload", "uload" };

	return op >= 0 && op < MVP_IO_FILE_OPS ? names[op] : "?";
}

/* A be.nvme action's name, or "?". */
static inline const char *mvp_io_nvme_name(int op)
{
	static const char *const names[MVP_IO_NVME_OPS] = {
		"rd", "wr", "touch", "msi", "ids", "flood", "alt", "hold",
		"vecs" };

	return op >= 0 && op < MVP_IO_NVME_OPS ? names[op] : "?";
}

/* Whether ITEM is an action with no end: an msi or a flood of count 0. */
static inline int mvp_io_endless(const struct mvp_io_item *item)
{
	return (item->op == MVP_IO_MSI && item->arg[3] == 0) ||
	       (item->op == MVP_IO_FLOOD && item->arg[1] == 0);
}

/*
 * The I/O role that argv[1..argc-1] names: MVP_IO_SERVED or MVP_IO_SERVICE
 * when an argument is exactly "be.role=served" or "be.role=service" (the
 * first such), else MVP_IO_NONE. argv[0] is never read.
 */
static inline int mvp_io_role(int argc, char *const *argv)
{
	int arg_index;

	if (argv == 0)
		return MVP_IO_NONE;
	for (arg_index = 1; arg_index < argc; ++arg_index) {
		const char *arg = argv[arg_index];

		if (arg == 0)
			return MVP_IO_NONE;
		if (mvp_is(arg, "be.role=served"))
			return MVP_IO_SERVED;
		if (mvp_is(arg, "be.role=service"))
			return MVP_IO_SERVICE;
	}
	return MVP_IO_NONE;
}

/* be.pages's value at TEXT into IO; 1, or 0 for any other form. */
static inline int mvp_io_pages(const char *text, struct mvp_io *io)
{
	unsigned long index;

	for (index = 0; index < MVP_IO_PAGES; ++index) {
		if (index != 0 && *text++ != ',')
			return 0;
		text = mvp_gpa(text, &io->page[index]);
		if (text == 0 || io->page[index] == 0 ||
		    io->page[index] % MVP_PAGE_BYTES != 0)
			return 0;
	}
	return *text == '\0' && io->page[0] != io->page[1];
}

/* The index of the name that TEXT is exactly, among COUNT, or -1. */
static inline int mvp_io_name(const char *text, const char *(*name)(int),
			      int count)
{
	int index;

	for (index = 0; index < count; ++index)
		if (mvp_is(text, name(index)))
			return index;
	return -1;
}

/*
 * The index of the name, among COUNT, that *TEXT starts with, a colon after
 * it; *TEXT moves past the colon. -1 for none.
 */
static inline int mvp_io_op(const char **text, const char *(*name)(int),
			    int count)
{
	const char *rest;
	int index;

	for (index = 0; index < count; ++index) {
		rest = mvp_after(*text, name(index));
		if (rest != 0 && *rest == ':') {
			*text = rest + 1;
			return index;
		}
	}
	return -1;
}

/* A lower-case hex digit's value, or 16 for any other character. */
static inline unsigned long mvp_io_hex(char digit)
{
	if (digit >= '0' && digit <= '9')
		return (unsigned long)(digit - '0');
	if (digit >= 'a' && digit <= 'f')
		return (unsigned long)(digit - 'a' + 10);
	return 16UL;
}

/* An access at TEXT into ITEM; the text after it, or 0. */
static inline const char *mvp_io_access(const char *text,
					struct mvp_io_item *item)
{
	item->op = mvp_io_op(&text, mvp_io_access_name, MVP_IO_ACCESS_OPS);
	item->width = item->op == MVP_IO_LW || item->op == MVP_IO_SW ? 4UL :
		      8UL;
	item->value = 0;
	if (item->op < 0 || (text = mvp_gpa(text, &item->gpa)) == 0)
		return 0;
	if (*text == ':' && item->op >= MVP_IO_SD)
		text = mvp_gpa(text + 1, &item->value);
	if (text == 0 || item->gpa % item->width != 0 ||
	    (item->width == 4UL && item->value >> 32 != 0))
		return 0;
	return text;
}

/* A configuration write at TEXT into ITEM; the text after it, or 0. */
static inline const char *mvp_io_cfg(const char *text,
				     struct mvp_io_item *item)
{
	unsigned long high = mvp_io_hex(text[0]), low;

	if (high > 1UL || (low = mvp_io_hex(text[1])) > 15UL ||
	    text[2] != '.' || text[3] < '0' || text[3] > '7' || text[4] != ':')
		return 0;
	item->op = 0;
	item->device = (high << 4 | low) << 3 | (unsigned long)(text[3] - '0');
	text = mvp_gpa(text + 5, &item->gpa);
	if (text == 0 || text[0] != ':' ||
	    (text[1] != '1' && text[1] != '2' && text[1] != '4') ||
	    text[2] != ':')
		return 0;
	item->width = (unsigned long)(text[1] - '0');
	text = mvp_gpa(text + 3, &item->value);
	if (text == 0 || item->gpa >= MVP_IO_CONFIG_BYTES ||
	    item->gpa % item->width != 0 ||
	    item->value >> (8UL * item->width) != 0)
		return 0;
	return text;
}

/*
 * An item of the interrupt file's page at TEXT into ITEM; the text after it,
 * or 0.
 */
static inline const char *mvp_io_file(const char *text,
				      struct mvp_io_item *item)
{
	item->op = mvp_io_op(&text, mvp_io_file_name, MVP_IO_FILE_OPS);
	item->width = 4UL;
	item->value = 0;
	if (item->op < 0 || (text = mvp_gpa(text, &item->gpa)) == 0)
		return 0;
	if (item->op == MVP_IO_STORE)
		text = *text == ':' ? mvp_gpa(text + 1, &item->value) : 0;
	if (text == 0 || item->gpa % item->width != 0 ||
	    item->value > MVP_IO_ID_MAX)
		return 0;
	return text;
}

/*
 * A be.nvme action at TEXT into ITEM: its name (none is the start of
 * another), then each of its numbers after a colon, within the action's
 * bounds; the text after it, or 0.
 */
static inline const char *mvp_io_nvme(const char *text,
				      struct mvp_io_item *item)
{
	static const unsigned long numbers[MVP_IO_NVME_OPS] = {
		3, 3, 2, 4, 3, 2, 4, 0, 1 };
	const unsigned long *arg = item->arg;
	const char *rest = 0;
	unsigned long index;

	for (index = 0; index < MVP_IO_NUMBERS; ++index)
		item->arg[index] = 0;
	for (item->op = 0; item->op < MVP_IO_NVME_OPS; ++item->op)
		if ((rest = mvp_after(text, mvp_io_nvme_name(item->op))) != 0)
			break;
	if (item->op == MVP_IO_NVME_OPS)
		return 0;
	for (index = 0; index < numbers[item->op]; ++index)
		if (*rest != ':' ||
		    (rest = mvp_gpa(rest + 1, &item->arg[index])) == 0)
			return 0;
	if (arg[item->op == MVP_IO_MSI ? 1 : 0] % 4UL != 0 ||
	    (item->op <= MVP_IO_WR &&
	     (arg[2] == 0 || arg[2] > MVP_IO_BLOCKS_MAX)) ||
	    (item->op == MVP_IO_TOUCH && arg[0] % MVP_PAGE_BYTES != 0) ||
	    (item->op == MVP_IO_MSI &&
	     (arg[0] >= MVP_IO_VECTORS || arg[2] >> 32 != 0)) ||
	    (item->op == MVP_IO_IDS &&
	     (arg[1] > arg[2] || arg[2] > MVP_IO_ID_MAX)) ||
	    (item->op == MVP_IO_ALT && arg[3] == 0))
		return 0;
	return rest;
}

/*
 * List LIST's items at TEXT into IO, after any that it holds; 1, or 0 for
 * any other form or more than MVP_IO_ITEMS.
 */
static inline int mvp_io_list(const char *text, int list, struct mvp_io *io)
{
	struct mvp_io_item *item;

	for (;;) {
		if (io->count[list] == MVP_IO_ITEMS)
			return 0;
		item = &io->item[list][io->count[list]++];
		text = list == MVP_IO_CFG ? mvp_io_cfg(text, item) :
		       list == MVP_IO_FILE ? mvp_io_file(text, item) :
		       list == MVP_IO_NVME ? mvp_io_nvme(text, item) :
		       mvp_io_access(text, item);
		if (text == 0 || *text == '\0')
			return text != 0;
		if (*text++ != ',')
			return 0;
	}
}

/* be.raw's value at TEXT into IO->raw; 1, or 0 for any other form. */
static inline int mvp_io_raw(const char *text, struct mvp_io *io)
{
	unsigned long index, *raw = io->raw;

	for (index = 0; index < MVP_IO_RAW_NUMBERS; ++index)
		if ((index != 0 && *text++ != ':') ||
		    (text = mvp_gpa(text, &raw[index])) == 0)
			return 0;
	return *text == '\0' && raw[0] != 0 &&
	       raw[0] % MVP_IO_BAR0_BYTES == 0 &&
	       raw[1] % MVP_IO_VECTOR_BYTES == 0 &&
	       raw[1] <= MVP_IO_BAR0_BYTES -
			 MVP_IO_VECTORS * MVP_IO_VECTOR_BYTES &&
	       raw[2] != 0 && raw[2] % MVP_PAGE_BYTES == 0 &&
	       raw[3] % MVP_PAGE_BYTES == 0 && raw[3] <= MVP_IO_AREA_MAX;
}

/*
 * The I/O role's arguments in argv[1..argc-1] into *IO: MVP_IO_VALID or
 * MVP_IO_MALFORMED (also when argv names no I/O role). argv[0] is never
 * read.
 */
static inline int mvp_io_args(int argc, char *const *argv, struct mvp_io *io)
{
	const char *role = 0, *pages = 0, *script = 0, *attack = 0, *rest;
	const char *list[MVP_IO_LISTS] = { 0, 0, 0, 0, 0 }, *raw = 0, *end = 0;
	unsigned long item;
	int arg_index, index;

	io->role = MVP_IO_NONE;
	io->page[0] = 0;
	io->page[1] = 0;
	io->script = MVP_IO_SCRIPT_MAIN;
	io->attack = MVP_IO_ATTACK_NONE;
	io->end = MVP_IO_END_NONE;
	for (index = 0; index < MVP_IO_LISTS; ++index)
		io->count[index] = 0;
	for (item = 0; item < MVP_IO_RAW_NUMBERS; ++item)
		io->raw[item] = 0;
	if (argv == 0)
		return MVP_IO_MALFORMED;
	for (arg_index = 1; arg_index < argc; ++arg_index) {
		const char *arg = argv[arg_index];
		const char **slot;

		if (arg == 0)
			return MVP_IO_MALFORMED;
		if (mvp_after(arg, "be.guest=") != 0)
			continue;
		if ((rest = mvp_after(arg, "be.role=")) != 0)
			slot = &role;
		else if ((rest = mvp_after(arg, "be.pages=")) != 0)
			slot = &pages;
		else if ((rest = mvp_after(arg, "be.script=")) != 0)
			slot = &script;
		else if ((rest = mvp_after(arg, "be.attack=")) != 0)
			slot = &attack;
		else if ((rest = mvp_after(arg, "be.act=")) != 0)
			slot = &list[MVP_IO_ACT];
		else if ((rest = mvp_after(arg, "be.land=")) != 0)
			slot = &list[MVP_IO_LAND];
		else if ((rest = mvp_after(arg, "be.cfg=")) != 0)
			slot = &list[MVP_IO_CFG];
		else if ((rest = mvp_after(arg, "be.file=")) != 0)
			slot = &list[MVP_IO_FILE];
		else if ((rest = mvp_after(arg, "be.nvme=")) != 0)
			slot = &list[MVP_IO_NVME];
		else if ((rest = mvp_after(arg, "be.raw=")) != 0)
			slot = &raw;
		else if ((rest = mvp_after(arg, "be.end=")) != 0)
			slot = &end;
		else
			return MVP_IO_MALFORMED;
		if (*slot != 0)
			return MVP_IO_MALFORMED;
		*slot = rest;
	}
	if (role != 0 && mvp_is(role, "served"))
		io->role = MVP_IO_SERVED;
	else if (role != 0 && mvp_is(role, "service"))
		io->role = MVP_IO_SERVICE;
	else
		return MVP_IO_MALFORMED;
	if (pages == 0 || !mvp_io_pages(pages, io))
		return MVP_IO_MALFORMED;
	if (script != 0) {
		io->script = mvp_io_name(script, mvp_io_script_name,
					 MVP_IO_SCRIPTS);
		if (io->role != MVP_IO_SERVED || io->script < 0)
			return MVP_IO_MALFORMED;
	}
	if (attack != 0) {
		io->attack = mvp_io_name(attack, mvp_io_attack_name,
					 MVP_IO_ATTACKS);
		if (io->role != MVP_IO_SERVICE ||
		    io->attack <= MVP_IO_ATTACK_NONE)
			return MVP_IO_MALFORMED;
	}
	if (end != 0 && (io->role != MVP_IO_SERVICE ||
			 (rest = mvp_gpa(end, &io->end)) == 0 ||
			 *rest != '\0' || io->end > MVP_IO_END_MAX))
		return MVP_IO_MALFORMED;
	for (index = 0; index < MVP_IO_LISTS; ++index)
		if (list[index] != 0 &&
		    (!mvp_io_list(list[index], index, io) ||
		     (index >= MVP_IO_CFG && io->role != MVP_IO_SERVICE)))
			return MVP_IO_MALFORMED;
	if (raw != 0 && (io->role != MVP_IO_SERVICE ||
			 io->attack != MVP_IO_ATTACK_NONE || !mvp_io_raw(raw, io)))
		return MVP_IO_MALFORMED;
	if ((raw == 0 && io->count[MVP_IO_NVME] != 0) ||
	    (raw != 0 && io->raw[3] < (3UL + 2UL * io->count[MVP_IO_NVME]) *
				      MVP_PAGE_BYTES) ||
	    (raw != 0 && end != 0 && io->end != 0))
		return MVP_IO_MALFORMED;
	for (item = 0; item + 1UL < io->count[MVP_IO_NVME]; ++item)
		if (io->item[MVP_IO_NVME][item].op == MVP_IO_HOLD ||
		    mvp_io_endless(&io->item[MVP_IO_NVME][item]))
			return MVP_IO_MALFORMED;
	return MVP_IO_VALID;
}

/* mvp_remap_role()'s results, mvp_remap_args()'s, and the bounds. */
#define MVP_REMAP_NONE		0
#define MVP_REMAP_WRITER	1
#define MVP_REMAP_READER	2
#define MVP_REMAP_VALID		1
#define MVP_REMAP_MALFORMED	(-1)
#define MVP_REMAP_PACE_MAX	0x3e8UL
#define MVP_REMAP_CHANGES_MAX	0x20UL
#define MVP_REMAP_LIMIT_MAX	0x258UL
#define MVP_REMAP_KEYS		5

struct mvp_remap {
	int role;
	unsigned long page, pace, changes, limit;
};

/*
 * The remap role that argv[1..argc-1] names: MVP_REMAP_WRITER or
 * MVP_REMAP_READER when an argument is exactly "be.role=remap-writer" or
 * "be.role=remap-reader" (the first such), else MVP_REMAP_NONE. argv[0] is
 * never read.
 */
static inline int mvp_remap_role(int argc, char *const *argv)
{
	int arg_index;

	if (argv == 0)
		return MVP_REMAP_NONE;
	for (arg_index = 1; arg_index < argc; ++arg_index) {
		const char *arg = argv[arg_index];

		if (arg == 0)
			return MVP_REMAP_NONE;
		if (mvp_is(arg, "be.role=remap-writer"))
			return MVP_REMAP_WRITER;
		if (mvp_is(arg, "be.role=remap-reader"))
			return MVP_REMAP_READER;
	}
	return MVP_REMAP_NONE;
}

/* TEXT, whole, a number in the GPA form from MIN to MAX, into *VALUE. */
static inline int mvp_remap_number(const char *text, unsigned long min,
				   unsigned long max, unsigned long *value)
{
	const char *rest = mvp_gpa(text, value);

	return rest != 0 && *rest == '\0' && *value >= min && *value <= max;
}

/*
 * remap's arguments, argv[1..argc-1], into REMAP: MVP_REMAP_VALID with
 * their values, or MVP_REMAP_MALFORMED (the rule above) with REMAP
 * holding MVP_REMAP_NONE and four zeros.
 */
static inline int mvp_remap_args(int argc, char *const *argv,
				 struct mvp_remap *remap)
{
	static const char *const keys[MVP_REMAP_KEYS] = {
		"be.role=", "be.page=", "be.pace=", "be.changes=", "be.limit="
	};
	const char *value[MVP_REMAP_KEYS] = { 0, 0, 0, 0, 0 };
	struct mvp_remap got = { MVP_REMAP_NONE, 0, 0, 0, 0 };
	int arg_index, key;

	*remap = got;
	if (argv == 0)
		return MVP_REMAP_MALFORMED;
	for (arg_index = 1; arg_index < argc; ++arg_index) {
		const char *arg = argv[arg_index], *rest = 0;

		if (arg == 0)
			return MVP_REMAP_MALFORMED;
		if (mvp_after(arg, "be.guest=") != 0)
			continue;
		for (key = 0; key < MVP_REMAP_KEYS; ++key)
			if ((rest = mvp_after(arg, keys[key])) != 0)
				break;
		if (key == MVP_REMAP_KEYS || value[key] != 0)
			return MVP_REMAP_MALFORMED;
		value[key] = rest;
	}
	for (key = 0; key < MVP_REMAP_KEYS; ++key)
		if (value[key] == 0)
			return MVP_REMAP_MALFORMED;
	if (mvp_is(value[0], "remap-writer"))
		got.role = MVP_REMAP_WRITER;
	else if (mvp_is(value[0], "remap-reader"))
		got.role = MVP_REMAP_READER;
	else
		return MVP_REMAP_MALFORMED;
	if (!mvp_remap_number(value[1], 1UL, ~0UL, &got.page) ||
	    got.page % MVP_PAGE_BYTES != 0 ||
	    !mvp_remap_number(value[2], 0, MVP_REMAP_PACE_MAX, &got.pace) ||
	    !mvp_remap_number(value[3], 1UL, MVP_REMAP_CHANGES_MAX,
			      &got.changes) ||
	    !mvp_remap_number(value[4], 1UL, MVP_REMAP_LIMIT_MAX, &got.limit))
		return MVP_REMAP_MALFORMED;
	*remap = got;
	return MVP_REMAP_VALID;
}

/*
 * mvp_restart_role()'s results, mvp_restart_args()'s, an intent's kinds
 * (1 reboot, 2 panic, 3 reset, 4 end, 5 sync), the management functions
 * that a script calls (0 pause, 1 terminate, 2 resume, 3 restart, 4
 * notify, 5 take), and a script's bounds (the rule above). Its bytes leave
 * room in Linux's command line for the tree's other arguments
 * (tools/gen-dts.py's COMMAND_LINE_BYTES).
 */
#define MVP_RESTART_NONE	0
#define MVP_RESTART_HOST	1
#define MVP_RESTART_PROT	2
#define MVP_RESTART_VALID	1
#define MVP_RESTART_MALFORMED	(-1)
#define MVP_RESTART_KEYS	4
#define MVP_RESTART_KINDS	5UL
#define MVP_RESTART_SYNC	5U
#define MVP_RESTART_FIDS	5UL
#define MVP_RESTART_TAKE	5U
#define MVP_RESTART_LISTS	16UL
#define MVP_RESTART_STEPS	128UL
#define MVP_RESTART_BEATS	256UL
#define MVP_RESTART_BYTES	1536UL

/*
 * One step: its letter, its numbers (a; b after ':'; c after a second
 * ':'; D's bits in b), and, when expect is 1, the SBI error that it
 * expects.
 */
struct mvp_restart_step {
	char op;
	char expect;
	short error;
	unsigned int a;
	unsigned long b, c;
};

/*
 * A role's arguments: be.pages's two pages and be.deny's accesses, in
 * guest/mvp-guest-id.h's struct (both pages read-write, as M2's request
 * and response pages); be.steps's text and its length; its lists (list
 * l's steps are step[first[l]] up to step[first[l + 1]]); and its steps.
 */
struct mvp_restart {
	int role;
	struct mvp_role pages;
	const char *text;
	unsigned long bytes, lists, steps;
	unsigned long first[MVP_RESTART_LISTS + 1UL];
	struct mvp_restart_step step[MVP_RESTART_STEPS];
};

/*
 * The restart role that argv[1..argc-1] names: MVP_RESTART_HOST or
 * MVP_RESTART_PROT when an argument is exactly "be.role=restart-host" or
 * "be.role=restart-prot" (the first such), else MVP_RESTART_NONE. argv[0]
 * is never read.
 */
static inline int mvp_restart_role(int argc, char *const *argv)
{
	int arg_index;

	for (arg_index = 1; argv != 0 && arg_index < argc; ++arg_index) {
		if (argv[arg_index] == 0)
			return MVP_RESTART_NONE;
		if (mvp_is(argv[arg_index], "be.role=restart-host"))
			return MVP_RESTART_HOST;
		if (mvp_is(argv[arg_index], "be.role=restart-prot"))
			return MVP_RESTART_PROT;
	}
	return MVP_RESTART_NONE;
}

/*
 * A number at TEXT, decimal, or in the GPA form too when HEX, from MIN to
 * MAX, into *VALUE; the text after it, or 0.
 */
static inline const char *mvp_restart_number(const char *text, int hex,
					     unsigned long min,
					     unsigned long max,
					     unsigned long *value)
{
	const char *start = text;

	*value = 0;
	if (hex && text[0] == '0' && text[1] == 'x')
		text = mvp_gpa(text, value);
	else
		while (*text >= '0' && *text <= '9' &&
		       (text == start || *value != 0)) {
			if (text - start == 10)
				return 0;
			*value = *value * 10UL + (unsigned long)(*text++ - '0');
		}
	if (text == 0 || text == start || *value < min || *value > max)
		return 0;
	return text;
}

/* Whether a step of letter OP ends its list. */
static inline int mvp_restart_terminal(char op)
{
	return op == 'E' || op == 'H' || op == 'R' || op == 'X';
}

/*
 * One step at TEXT, for ROLE, into STEP (the rule above): the text after
 * it, or 0.
 */
static inline const char *mvp_restart_step(const char *text, int role,
					   struct mvp_restart_step *step)
{
	int host = role == MVP_RESTART_HOST, beat = *text == 'B';
	unsigned long a = 0, b = 0, c = 0, error = 0;

	step->op = *text++;
	step->expect = 0;
	step->error = 0;
	if (((step->op == 'S' || step->op == 'A' || step->op == 'I') &&
	     host) || (step->op == 'N' && !host)) {
		text = mvp_restart_number(text, 0, 1UL, host ?
					  MVP_RESTART_LISTS :
					  MVP_RESTART_KINDS, &a);
	} else if (step->op == 'W') {
		text = mvp_restart_number(text, 0, 1UL, 60000UL, &a);
	} else if (step->op == 'B' || step->op == 'T') {
		text = mvp_restart_number(text, !beat, beat ? 1UL : 0UL, beat ?
					  MVP_RESTART_BEATS : 0xffffffffUL,
					  &a);
		if (text == 0 || *text++ != ':')
			return 0;
		text = mvp_restart_number(text, !beat, beat ? 10UL : 0UL,
					  beat ? 10000UL : 0xffffffffUL, &b);
	} else if (step->op == 'C') {
		text = mvp_restart_number(text, 0, 0UL, MVP_RESTART_FIDS, &a);
		if (text != 0 && *text == ':')
			text = mvp_restart_number(text + 1, 1, 0UL, ~0UL, &b);
		if (text != 0 && *text == ':')
			text = mvp_restart_number(text + 1, 1, 0UL, ~0UL, &c);
	} else if (step->op == 'D') {
		text = mvp_restart_number(text, 1, 1UL, ~0UL, &b);
	} else if (step->op != 'K' && step->op != 'M' &&
		   !mvp_restart_terminal(step->op)) {
		return 0;
	}
	if (text != 0 && (step->op == 'T' || step->op == 'C') &&
	    *text == '=') {
		step->expect = 1;
		if (text[1] == '0')
			text += 2;
		else if (text[1] != '-' ||
			 (text = mvp_restart_number(text + 2, 0, 1UL, 15UL,
						    &error)) == 0)
			return 0;
		step->error = (short)-(long)error;
	}
	step->a = (unsigned int)a;
	step->b = b;
	step->c = c;
	return text;
}

/*
 * be.steps's value at TEXT, for RS's role, into RS (the rule above): 1, or
 * 0.
 */
static inline int mvp_restart_steps(const char *text, struct mvp_restart *rs)
{
	unsigned long beats;
	int ended, took;

	rs->text = text;
	rs->lists = rs->steps = 0;
	for (rs->bytes = 0; text[rs->bytes] != '\0'; ++rs->bytes)
		if (rs->bytes == MVP_RESTART_BYTES)
			return 0;
	for (;;) {
		if (rs->lists == MVP_RESTART_LISTS)
			return 0;
		rs->first[rs->lists++] = rs->steps;
		for (beats = 0, ended = 0, took = 0;
		     *text != '/' && *text != '\0';) {
			struct mvp_restart_step *step = &rs->step[rs->steps];

			if (ended || rs->steps == MVP_RESTART_STEPS ||
			    (rs->steps != rs->first[rs->lists - 1UL] &&
			     *text++ != ','))
				return 0;
			text = mvp_restart_step(text, rs->role, step);
			if (text == 0 || (step->op == 'D' && !took))
				return 0;
			took |= step->op == 'C' && step->a == MVP_RESTART_TAKE;
			++rs->steps;
			beats += step->op == 'B' ? step->a : 0UL;
			ended = mvp_restart_terminal(step->op);
			if (beats > MVP_RESTART_BEATS)
				return 0;
		}
		if (rs->steps != rs->first[rs->lists - 1UL] && !ended)
			return 0;
		if (*text++ == '\0')
			break;
	}
	rs->first[rs->lists] = rs->steps;
	return rs->steps != rs->first[rs->lists - 1UL] &&
	       (rs->role == MVP_RESTART_PROT || rs->lists == 1UL);
}

/*
 * be.deny's value at TEXT into ROLE, whose two pages are set, as
 * guest/mvp-guest-id.h's mvp_role_args() reads it for M2's roles: 1, or 0.
 */
static inline int mvp_restart_deny(const char *text, struct mvp_role *role)
{
	while (text != 0) {
		struct mvp_denial *entry;
		const char *gpa;

		if (role->denials == MVP_DENY_MAX)
			return 0;
		entry = &role->deny[role->denials++];
		if ((gpa = mvp_after(text, "load@")) != 0)
			entry->access = MVP_ACCESS_LOAD;
		else if ((gpa = mvp_after(text, "store@")) != 0)
			entry->access = MVP_ACCESS_STORE;
		else
			return 0;
		text = mvp_gpa(gpa, &entry->gpa);
		if (text == 0 || entry->gpa % 8UL != 0 ||
		    (entry->access == MVP_ACCESS_STORE &&
		     !mvp_writable(role, entry->gpa)))
			return 0;
		if (*text == '\0')
			text = 0;
		else if (*text++ != ',')
			return 0;
	}
	return 1;
}

/*
 * RS zeroed, every byte of it: no role, page, denial, text, list, or step;
 * MVP_RESTART_MALFORMED.
 */
static inline int mvp_restart_clear(struct mvp_restart *rs)
{
	unsigned char *byte = (unsigned char *)rs;
	unsigned long index;

	for (index = 0; index < sizeof(*rs); ++index)
		byte[index] = 0;
	return MVP_RESTART_MALFORMED;
}

/*
 * restart's arguments, argv[1..argc-1], into RS: MVP_RESTART_VALID, or
 * MVP_RESTART_MALFORMED (the rule above) with RS zeroed.
 */
static inline int mvp_restart_args(int argc, char *const *argv,
				   struct mvp_restart *rs)
{
	static const char *const keys[MVP_RESTART_KEYS] = {
		"be.role=", "be.pages=", "be.steps=", "be.deny="
	};
	const char *value[MVP_RESTART_KEYS] = { 0, 0, 0, 0 }, *rest = 0;
	unsigned long *page = rs->pages.page;
	int arg_index, key;

	(void)mvp_restart_clear(rs);
	for (arg_index = 1; argv != 0 && arg_index < argc; ++arg_index) {
		const char *arg = argv[arg_index];

		if (arg == 0)
			return MVP_RESTART_MALFORMED;
		for (key = 0; key < MVP_RESTART_KEYS; ++key)
			if ((rest = mvp_after(arg, keys[key])) != 0)
				break;
		if (key == MVP_RESTART_KEYS)
			continue;
		if (value[key] != 0)
			return MVP_RESTART_MALFORMED;
		value[key] = rest;
	}
	if (value[0] == 0 || value[1] == 0 || value[2] == 0)
		return MVP_RESTART_MALFORMED;
	if (mvp_is(value[0], "restart-host"))
		rs->role = MVP_RESTART_HOST;
	else if (mvp_is(value[0], "restart-prot"))
		rs->role = MVP_RESTART_PROT;
	rest = mvp_gpa(value[1], &page[0]);
	if (rest != 0 && *rest == ',')
		rest = mvp_gpa(rest + 1, &page[1]);
	else
		rest = 0;
	rs->pages.pages = MVP_PAGES_WRITABLE;
	if (rs->role == MVP_RESTART_NONE || rest == 0 || *rest != '\0' ||
	    page[0] == 0 || page[1] == 0 || page[0] == page[1] ||
	    page[0] % MVP_PAGE_BYTES != 0 || page[1] % MVP_PAGE_BYTES != 0 ||
	    (value[3] != 0 && !mvp_restart_deny(value[3], &rs->pages)) ||
	    !mvp_restart_steps(value[2], rs))
		return mvp_restart_clear(rs);
	return MVP_RESTART_VALID;
}

#endif /* MVP_IO_ARGS_H */
