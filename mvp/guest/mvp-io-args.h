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
 *          data, or fill (none when absent). "be.guest=<g>" is
 *          guest/mvp-guest-id.h's own rule. Each argument at most once;
 *          any other argument, a script for the service, or an attack for
 *          the served VS domain is malformed. A role other than these two
 *          is not this rule's: the init's own rules apply to it
 *          (mvp_io_role()).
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

struct mvp_io {
	int role;
	unsigned long page[MVP_IO_PAGES];
	int script;
	int attack;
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
 * The I/O role's arguments in argv[1..argc-1] into *IO: MVP_IO_VALID or
 * MVP_IO_MALFORMED (also when argv names no I/O role). argv[0] is never
 * read.
 */
static inline int mvp_io_args(int argc, char *const *argv, struct mvp_io *io)
{
	const char *role = 0, *pages = 0, *script = 0, *attack = 0, *rest;
	int arg_index;

	io->role = MVP_IO_NONE;
	io->page[0] = 0;
	io->page[1] = 0;
	io->script = MVP_IO_SCRIPT_MAIN;
	io->attack = MVP_IO_ATTACK_NONE;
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
	return MVP_IO_VALID;
}

#endif /* MVP_IO_ARGS_H */
