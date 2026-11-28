// SPDX-License-Identifier: GPL-3.0-only
/*
 * Copyright (C) 2026 James Morris <jmorris@namei.org>
 *
 * Purpose: host test of the I/O roles' argument rule (guest/mvp-io-args.h;
 *          planning/mvp-m15-design.md, 4.11): which argv names an I/O
 *          role, the served VS domain's and the service's argv with each
 *          script and attack, and each way an argument can be missing,
 *          repeated, out of its role, or malformed, with the parsed role,
 *          pages, script, and attack. Prints one line per failing case
 *          and a summary; exits 0 only if every case passes.
 * Trust:   test code; it runs on the build host, never in a guest.
 * Scope:   the MVP line. guest.mk builds and runs it with the host GCC and
 *          Clang (guest-self-test) and requires identical output.
 */

#include <stdio.h>

#include "mvp-io-args.h"

#define MAX_ARGS 7

#define G0 "be.guest=0"
#define G1 "be.guest=1"
#define SERVED "be.role=served"
#define SERVICE "be.role=service"
#define PAGES "be.pages=0x84000000,0x84001000"
#define VALID MVP_IO_VALID
#define MALFORMED MVP_IO_MALFORMED
#define REQ_RESP { 0x84000000UL, 0x84001000UL }

struct role_case {
	const char *name;
	int argc;
	char *argv[MAX_ARGS];
	int expected;
};

static const struct role_case role_cases[] = {
	{ "served", 4, { "/init", G0, SERVED, PAGES }, MVP_IO_SERVED },
	{ "service", 4, { "/init", G1, SERVICE, PAGES }, MVP_IO_SERVICE },
	{ "M0's init", 2, { "/init", G0 }, MVP_IO_NONE },
	{ "M1's role", 3, { "/init", G0, "be.role=writer" }, MVP_IO_NONE },
	{ "M2's role", 3, { "/init", G1, "be.role=prot" }, MVP_IO_NONE },
	{ "a longer word", 2, { "/init", "be.role=servedx" }, MVP_IO_NONE },
	{ "a shorter word", 2, { "/init", "be.role=serve" }, MVP_IO_NONE },
	{ "case", 2, { "/init", "be.role=Served" }, MVP_IO_NONE },
	{ "the first I/O role", 3, { "/init", SERVICE, SERVED },
	  MVP_IO_SERVICE },
	{ "an I/O role after another", 3, { "/init", "be.role=host", SERVED },
	  MVP_IO_SERVED },
	{ "argv[0] is never read", 1, { SERVED }, MVP_IO_NONE },
	{ "argc 0", 0, { "/init", SERVED }, MVP_IO_NONE },
	{ "null argument", 3, { "/init", 0, SERVED }, MVP_IO_NONE },
};

struct args_case {
	const char *name;
	int argc;
	char *argv[MAX_ARGS];
	int expected;
	struct mvp_io io;
};

static const struct args_case args_cases[] = {
	{ "served", 4, { "/init", G0, SERVED, PAGES }, VALID,
	  { MVP_IO_SERVED, REQ_RESP, MVP_IO_SCRIPT_MAIN, MVP_IO_ATTACK_NONE } },
	{ "service", 4, { "/init", G1, SERVICE, PAGES }, VALID,
	  { MVP_IO_SERVICE, REQ_RESP, MVP_IO_SCRIPT_MAIN,
	    MVP_IO_ATTACK_NONE } },
	{ "any order, no guest", 3, { "/init", PAGES, SERVED }, VALID,
	  { MVP_IO_SERVED, REQ_RESP, MVP_IO_SCRIPT_MAIN, MVP_IO_ATTACK_NONE } },
	{ "script main", 4, { "/init", SERVED, PAGES, "be.script=main" },
	  VALID, { MVP_IO_SERVED, REQ_RESP, MVP_IO_SCRIPT_MAIN,
		   MVP_IO_ATTACK_NONE } },
	{ "script shutdown", 4, { "/init", SERVED, PAGES,
	  "be.script=shutdown" }, VALID, { MVP_IO_SERVED, REQ_RESP,
	  MVP_IO_SCRIPT_SHUTDOWN, MVP_IO_ATTACK_NONE } },
	{ "script hostile", 4, { "/init", SERVED, PAGES, "be.script=hostile" },
	  VALID, { MVP_IO_SERVED, REQ_RESP, MVP_IO_SCRIPT_HOSTILE,
		   MVP_IO_ATTACK_NONE } },
	{ "script pause", 4, { "/init", SERVED, PAGES, "be.script=pause" },
	  VALID, { MVP_IO_SERVED, REQ_RESP, MVP_IO_SCRIPT_PAUSE,
		   MVP_IO_ATTACK_NONE } },
	{ "script terminate", 4, { "/init", SERVED, PAGES,
	  "be.script=terminate" }, VALID, { MVP_IO_SERVED, REQ_RESP,
	  MVP_IO_SCRIPT_TERMINATE, MVP_IO_ATTACK_NONE } },
	{ "script none", 4, { "/init", SERVED, PAGES, "be.script=none" },
	  VALID, { MVP_IO_SERVED, REQ_RESP, MVP_IO_SCRIPT_NONE,
		   MVP_IO_ATTACK_NONE } },
	{ "attack withhold", 4, { "/init", SERVICE, PAGES,
	  "be.attack=withhold" }, VALID, { MVP_IO_SERVICE, REQ_RESP,
	  MVP_IO_SCRIPT_MAIN, MVP_IO_ATTACK_WITHHOLD } },
	{ "attack seq", 4, { "/init", SERVICE, PAGES, "be.attack=seq" },
	  VALID, { MVP_IO_SERVICE, REQ_RESP, MVP_IO_SCRIPT_MAIN,
		   MVP_IO_ATTACK_SEQ } },
	{ "attack status", 4, { "/init", SERVICE, PAGES, "be.attack=status" },
	  VALID, { MVP_IO_SERVICE, REQ_RESP, MVP_IO_SCRIPT_MAIN,
		   MVP_IO_ATTACK_STATUS } },
	{ "attack size", 4, { "/init", SERVICE, PAGES, "be.attack=size" },
	  VALID, { MVP_IO_SERVICE, REQ_RESP, MVP_IO_SCRIPT_MAIN,
		   MVP_IO_ATTACK_SIZE } },
	{ "attack head", 4, { "/init", SERVICE, PAGES, "be.attack=head" },
	  VALID, { MVP_IO_SERVICE, REQ_RESP, MVP_IO_SCRIPT_MAIN,
		   MVP_IO_ATTACK_HEAD } },
	{ "attack data", 4, { "/init", SERVICE, PAGES, "be.attack=data" },
	  VALID, { MVP_IO_SERVICE, REQ_RESP, MVP_IO_SCRIPT_MAIN,
		   MVP_IO_ATTACK_DATA } },
	{ "attack fill", 4, { "/init", SERVICE, PAGES, "be.attack=fill" },
	  VALID, { MVP_IO_SERVICE, REQ_RESP, MVP_IO_SCRIPT_MAIN,
		   MVP_IO_ATTACK_FILL } },
	{ "other pages", 3, { "/init", SERVED, "be.pages=0x1000,0xff000" },
	  VALID, { MVP_IO_SERVED, { 0x1000UL, 0xff000UL },
		   MVP_IO_SCRIPT_MAIN, MVP_IO_ATTACK_NONE } },
	{ "no role", 3, { "/init", G0, PAGES }, MALFORMED, { 0 } },
	{ "M2's role", 3, { "/init", "be.role=host", PAGES }, MALFORMED,
	  { 0 } },
	{ "two roles", 4, { "/init", SERVED, SERVICE, PAGES }, MALFORMED,
	  { 0 } },
	{ "a role twice", 4, { "/init", SERVED, SERVED, PAGES }, MALFORMED,
	  { 0 } },
	{ "no pages", 2, { "/init", SERVED }, MALFORMED, { 0 } },
	{ "be.pages twice", 4, { "/init", SERVED, PAGES, PAGES }, MALFORMED,
	  { 0 } },
	{ "one page", 3, { "/init", SERVED, "be.pages=0x84000000" },
	  MALFORMED, { 0 } },
	{ "three pages", 3, { "/init", SERVED,
	  "be.pages=0x84000000,0x84001000,0x84002000" }, MALFORMED, { 0 } },
	{ "a repeated page", 3, { "/init", SERVED,
	  "be.pages=0x84000000,0x84000000" }, MALFORMED, { 0 } },
	{ "a page not 4 KiB-aligned", 3, { "/init", SERVED,
	  "be.pages=0x84000000,0x84001008" }, MALFORMED, { 0 } },
	{ "a zero page", 3, { "/init", SERVED, "be.pages=0x0,0x84001000" },
	  MALFORMED, { 0 } },
	{ "a page with a leading zero", 3, { "/init", SERVED,
	  "be.pages=0x084000000,0x84001000" }, MALFORMED, { 0 } },
	{ "a page in upper case", 3, { "/init", SERVED,
	  "be.pages=0x84000000,0x8400A000" }, MALFORMED, { 0 } },
	{ "a trailing comma", 3, { "/init", SERVED,
	  "be.pages=0x84000000,0x84001000," }, MALFORMED, { 0 } },
	{ "another separator", 3, { "/init", SERVED,
	  "be.pages=0x84000000;0x84001000" }, MALFORMED, { 0 } },
	{ "an empty be.pages", 3, { "/init", SERVED, "be.pages=" }, MALFORMED,
	  { 0 } },
	{ "a script for the service", 4, { "/init", SERVICE, PAGES,
	  "be.script=main" }, MALFORMED, { 0 } },
	{ "an attack for the served", 4, { "/init", SERVED, PAGES,
	  "be.attack=seq" }, MALFORMED, { 0 } },
	{ "another script", 4, { "/init", SERVED, PAGES, "be.script=fast" },
	  MALFORMED, { 0 } },
	{ "an empty script", 4, { "/init", SERVED, PAGES, "be.script=" },
	  MALFORMED, { 0 } },
	{ "a script twice", 5, { "/init", SERVED, PAGES, "be.script=main",
	  "be.script=main" }, MALFORMED, { 0 } },
	{ "another attack", 4, { "/init", SERVICE, PAGES, "be.attack=flood" },
	  MALFORMED, { 0 } },
	{ "the attack none", 4, { "/init", SERVICE, PAGES, "be.attack=none" },
	  MALFORMED, { 0 } },
	{ "an attack twice", 5, { "/init", SERVICE, PAGES, "be.attack=seq",
	  "be.attack=seq" }, MALFORMED, { 0 } },
	{ "M1's channel", 4, { "/init", SERVED, PAGES,
	  "be.channel=0x84000000" }, MALFORMED, { 0 } },
	{ "M1's denials", 4, { "/init", SERVED, PAGES,
	  "be.deny=load@0x84001000" }, MALFORMED, { 0 } },
	{ "another argument", 4, { "/init", SERVED, PAGES, "x=y" },
	  MALFORMED, { 0 } },
	{ "a word", 4, { "/init", SERVED, PAGES, "quiet" }, MALFORMED, { 0 } },
	{ "null argument", 4, { "/init", SERVED, 0, PAGES }, MALFORMED,
	  { 0 } },
	{ "argv[0] is never read", 2, { SERVED, PAGES }, MALFORMED, { 0 } },
};

/* Whether IO is the expected result: the role, pages, script, and attack. */
static int same_io(const struct mvp_io *got, const struct mvp_io *want)
{
	return got->role == want->role && got->page[0] == want->page[0] &&
	       got->page[1] == want->page[1] && got->script == want->script &&
	       got->attack == want->attack;
}

int main(void)
{
	unsigned long index, failures = 0;
	unsigned long roles = sizeof(role_cases) / sizeof(role_cases[0]);
	unsigned long count = sizeof(args_cases) / sizeof(args_cases[0]);
	struct mvp_io io;

	for (index = 0; index < roles; ++index) {
		const struct role_case *test = &role_cases[index];
		int got = mvp_io_role(test->argc, test->argv);

		if (got != test->expected) {
			printf("BE_MVP_IO_ARGS_TEST: FAIL role %s: got %d, "
			       "expected %d\n", test->name, got, test->expected);
			++failures;
		}
	}
	if (mvp_io_role(2, 0) != MVP_IO_NONE) {
		printf("BE_MVP_IO_ARGS_TEST: FAIL role null argv\n");
		++failures;
	}
	for (index = 0; index < count; ++index) {
		const struct args_case *test = &args_cases[index];
		int got = mvp_io_args(test->argc, test->argv, &io);

		if (got != test->expected ||
		    (got == VALID && !same_io(&io, &test->io))) {
			printf("BE_MVP_IO_ARGS_TEST: FAIL args %s: got %d, "
			       "expected %d\n", test->name, got, test->expected);
			++failures;
		}
	}
	if (mvp_io_args(2, 0, &io) != MALFORMED) {
		printf("BE_MVP_IO_ARGS_TEST: FAIL args null argv\n");
		++failures;
	}
	if (mvp_io_script_name(MVP_IO_SCRIPTS)[0] != '?' ||
	    mvp_io_attack_name(-1)[0] != '?') {
		printf("BE_MVP_IO_ARGS_TEST: FAIL names out of range\n");
		++failures;
	}
	printf("BE_MVP_IO_ARGS_TEST: %s cases=%lu\n", failures ? "FAIL" : "PASS",
	       roles + count + 3UL);
	return failures ? 1 : 0;
}
