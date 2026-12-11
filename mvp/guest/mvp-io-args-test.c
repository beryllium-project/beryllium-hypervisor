// SPDX-License-Identifier: GPL-3.0-only
/*
 * Copyright (C) 2026 James Morris <jmorris@namei.org>
 *
 * Purpose: host test of the I/O roles' argument rule (guest/mvp-io-args.h;
 *          planning/mvp-m15-design.md, 4.11): which argv names an I/O
 *          role, the served VS domain's and the service's argv with each
 *          script and attack, and each way an argument can be missing,
 *          repeated, out of its role, or malformed, with the parsed role,
 *          pages, script, attack, and test arguments' counts; and each
 *          test argument's list, valid and malformed, with its items; and
 *          the raw form's be.raw and be.nvme, alone and in argv; and
 *          be.end, with its n. And remap's roles' rule (the same header;
 *          planning/mvp-m16-design.md, 4.10): for each argv, the role
 *          that mvp_remap_role() names and mvp_remap_args()'s result,
 *          with each value of a valid one, or MVP_REMAP_NONE and four
 *          zeros for a malformed one, from a result that held other
 *          values; each argument missing, repeated, or malformed, each
 *          bound at its edge and past it. And restart's roles' rule (the
 *          same header; planning/mvp-m18-design.md, 4.13): for each argv,
 *          the role that mvp_restart_role() names and mvp_restart_args()'s
 *          result, rendered, or every byte zero for a malformed one, from
 *          a result whose every byte was set; the keys, the pages, and the
 *          denials, other keys ignored; each step's letter, role, numbers,
 *          forms, separators, and end, with the lists; and generated
 *          scripts at the bounds of steps, lists, and bytes.
 *          Prints one line per failing case and a summary; exits 0 only if
 *          every case passes.
 * Trust:   test code; it runs on the build host, never in a guest.
 * Scope:   the MVP line. guest.mk builds and runs it with the host GCC and
 *          Clang (guest-self-test) and requires identical output.
 */

#include <stdarg.h>
#include <stdio.h>
#include <string.h>

#include "mvp-io-args.h"

#define MAX_ARGS 7

#define G0 "be.guest=0"
#define G1 "be.guest=1"
#define SERVED "be.role=served"
#define SERVICE "be.role=service"
#define PAGES "be.pages=0x84000000,0x84001000"
#define RSH "be.role=restart-host"
#define RSP "be.role=restart-prot"
#define RS0 "be.steps=S1,A1,E"
#define RS1 "be.steps=B3:100,R"
#define VALID MVP_IO_VALID
#define MALFORMED MVP_IO_MALFORMED
#define REQ_RESP { 0x84000000UL, 0x84001000UL }
#define ACT MVP_IO_ACT
#define LAND MVP_IO_LAND
#define CFG MVP_IO_CFG
#define FILE_LIST MVP_IO_FILE
#define NVME MVP_IO_NVME
#define RAW "be.raw=0x40000000:0x2000:0x80000000:"
#define RD1 "rd:0x1000:0x0:0x1"
#define EIGHT "ld:0x1000,ld:0x2000,ld:0x3000,ld:0x4000,ld:0x5000,ld:0x6000," \
	      "ld:0x7000,ld:0x8000"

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
	{ "a remap role", 3, { "/init", G0, "be.role=remap-writer" },
	  MVP_IO_NONE },
	{ "a restart role, VS domain 0", 5, { "/init", G0, RSH, PAGES, RS0 },
	  MVP_IO_NONE },
	{ "a restart role, VS domain 1", 5, { "/init", G1, RSP, PAGES, RS1 },
	  MVP_IO_NONE },
};

/* The role, pages, script, and attack that a valid argv gives. */
struct io_want {
	int role;
	unsigned long page[MVP_IO_PAGES];
	int script;
	int attack;
};

struct args_case {
	const char *name;
	int argc;
	char *argv[MAX_ARGS];
	int expected;
	struct io_want io;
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
	{ "be.cfg for the served", 4, { "/init", SERVED, PAGES,
	  "be.cfg=00.0:0x4:2:0x0" }, MALFORMED, { 0 } },
	{ "be.file for the served", 4, { "/init", SERVED, PAGES,
	  "be.file=uload:0x40010000" }, MALFORMED, { 0 } },
	{ "be.act twice", 5, { "/init", SERVED, PAGES, "be.act=ld:0x1000",
	  "be.act=ld:0x2000" }, MALFORMED, { 0 } },
	{ "a malformed list", 4, { "/init", SERVICE, PAGES,
	  "be.land=ld:0x1004" }, MALFORMED, { 0 } },
	{ "a list's key alone", 4, { "/init", SERVICE, PAGES, "be.act" },
	  MALFORMED, { 0 } },
	{ "be.nvme without be.raw", 4, { "/init", SERVICE, PAGES,
	  "be.nvme=hold" }, MALFORMED, { 0 } },
	{ "be.raw for the served", 4, { "/init", SERVED, PAGES, RAW "0x3000" },
	  MALFORMED, { 0 } },
	{ "be.raw with an attack", 5, { "/init", SERVICE, PAGES,
	  "be.attack=seq", RAW "0x3000" }, MALFORMED, { 0 } },
	{ "be.raw twice", 5, { "/init", SERVICE, PAGES, RAW "0x3000",
	  RAW "0x3000" }, MALFORMED, { 0 } },
	{ "be.nvme twice", 6, { "/init", SERVICE, PAGES, RAW "0x7000",
	  "be.nvme=" RD1, "be.nvme=" RD1 }, MALFORMED, { 0 } },
	{ "a malformed be.raw", 4, { "/init", SERVICE, PAGES,
	  "be.raw=0x40000000:0x2000:0x80000000" }, MALFORMED, { 0 } },
	{ "hold not last", 5, { "/init", SERVICE, PAGES, RAW "0x7000",
	  "be.nvme=hold," RD1 }, MALFORMED, { 0 } },
	{ "an endless msi not last", 5, { "/init", SERVICE, PAGES,
	  RAW "0x7000", "be.nvme=msi:0x1:0x40010000:0x5:0x0,hold" },
	  MALFORMED, { 0 } },
	{ "an endless flood not last", 5, { "/init", SERVICE, PAGES,
	  RAW "0x7000", "be.nvme=flood:0x1000:0x0," RD1 }, MALFORMED, { 0 } },
	{ "an area too small for its actions", 5, { "/init", SERVICE, PAGES,
	  RAW "0x4000", "be.nvme=hold" }, MALFORMED, { 0 } },
	{ "an area too small for two actions", 5, { "/init", SERVICE, PAGES,
	  RAW "0x6000", "be.nvme=" RD1 ",hold" }, MALFORMED, { 0 } },
	{ "an area of no pages", 4, { "/init", SERVICE, PAGES, RAW "0x0" },
	  MALFORMED, { 0 } },
	{ "service after the raw forms", 3, { "/init", SERVICE, PAGES },
	  VALID, { MVP_IO_SERVICE, REQ_RESP, MVP_IO_SCRIPT_MAIN,
		   MVP_IO_ATTACK_NONE } },
};

/* argv with be.end: the result, and be.end's n when valid. */
struct end_case {
	const char *name;
	int argc;
	char *argv[MAX_ARGS];
	int expected;
	unsigned long end;
};

static const struct end_case end_cases[] = {
	{ "be.end at READY", 4, { "/init", SERVICE, PAGES, "be.end=0x0" },
	  VALID, 0 },
	{ "be.end after four answers", 4, { "/init", SERVICE, PAGES,
	  "be.end=0x4" }, VALID, 4 },
	{ "be.end's largest", 4, { "/init", SERVICE, PAGES, "be.end=0xffff" },
	  VALID, 0xffff },
	{ "be.end with an attack", 5, { "/init", SERVICE, PAGES,
	  "be.attack=withhold", "be.end=0x0" }, VALID, 0 },
	{ "be.end in the raw form", 5, { "/init", SERVICE, PAGES, RAW "0x3000",
	  "be.end=0x0" }, VALID, 0 },
	{ "be.end in the raw form, not 0", 5, { "/init", SERVICE, PAGES,
	  RAW "0x3000", "be.end=0x1" }, MALFORMED, 0 },
	{ "be.end past its largest", 4, { "/init", SERVICE, PAGES,
	  "be.end=0x10000" }, MALFORMED, 0 },
	{ "be.end for the served", 4, { "/init", SERVED, PAGES, "be.end=0x1" },
	  MALFORMED, 0 },
	{ "be.end twice", 5, { "/init", SERVICE, PAGES, "be.end=0x1",
	  "be.end=0x1" }, MALFORMED, 0 },
	{ "be.end a word", 4, { "/init", SERVICE, PAGES, "be.end=poweroff" },
	  MALFORMED, 0 },
	{ "an empty be.end", 4, { "/init", SERVICE, PAGES, "be.end=" },
	  MALFORMED, 0 },
	{ "be.end with a leading zero", 4, { "/init", SERVICE, PAGES,
	  "be.end=0x04" }, MALFORMED, 0 },
	{ "be.end with two numbers", 4, { "/init", SERVICE, PAGES,
	  "be.end=0x1,0x2" }, MALFORMED, 0 },
};

/* Valid argv with test arguments: the role, and each list's count. */
struct count_case {
	const char *name;
	int argc;
	char *argv[MAX_ARGS];
	int role;
	unsigned long count[MVP_IO_LISTS];
};

static const struct count_case count_cases[] = {
	{ "served, be.act and be.land", 5, { "/init", SERVED, PAGES,
	  "be.act=sw:0x40000014:0x1,ld:0x30000000",
	  "be.land=lw:0x84001000" }, MVP_IO_SERVED, { 2, 1, 0, 0, 0 } },
	{ "service, every list", 7, { "/init", SERVICE, PAGES,
	  "be.cfg=00.0:0x4:2:0x0,01.0:0x10:4:0xffffffff",
	  "be.act=lw:0x30008000", "be.land=ld:0x40000000",
	  "be.file=store:0x40010000:0xfa,kload:0x40010000" }, MVP_IO_SERVICE,
	  { 1, 1, 2, 2, 0 } },
	{ "service, no list", 3, { "/init", SERVICE, PAGES }, MVP_IO_SERVICE,
	  { 0, 0, 0, 0, 0 } },
	{ "the raw form, no action", 4, { "/init", SERVICE, PAGES,
	  RAW "0x3000" }, MVP_IO_SERVICE, { 0, 0, 0, 0, 0 } },
	{ "the raw form, hold", 5, { "/init", SERVICE, PAGES, RAW "0x5000",
	  "be.nvme=hold" }, MVP_IO_SERVICE, { 0, 0, 0, 0, 1 } },
	{ "the raw form, an endless msi last", 5, { "/init", SERVICE, PAGES,
	  RAW "0x7000", "be.nvme=" RD1 ",msi:0x1:0x40010000:0x5:0x0" },
	  MVP_IO_SERVICE, { 0, 0, 0, 0, 2 } },
	{ "the raw form, eight actions", 6, { "/init", SERVICE, PAGES,
	  "be.land=sw:0x30008004:0x406", RAW "0x13000",
	  "be.nvme=wr:0x80100000:0x10:0x8,rd:0x80101000:0x10:0x8,"
	  "touch:0x80102000:0x20,flood:0x80103000:0x10,"
	  "alt:0x80104000:0x10:0x11:0x5,msi:0x5:0x40010000:0x7:0x3,"
	  "ids:0x40010000:0x1:0x10,hold" }, MVP_IO_SERVICE,
	  { 0, 1, 0, 0, 8 } },
};

/* An item as a list case expects it (be.nvme's: struct nvme_case). */
struct item_want {
	int op;
	unsigned long device;
	unsigned long gpa;
	unsigned long width;
	unsigned long value;
};

struct list_case {
	const char *name;
	int list;
	const char *text;
	int expected;
	unsigned long count;
	struct item_want item[4];
};

static const struct list_case list_cases[] = {
	{ "ld", ACT, "ld:0x84002000", 1, 1,
	  { { MVP_IO_LD, 0, 0x84002000UL, 8, 0 } } },
	{ "lw", LAND, "lw:0x30000004", 1, 1,
	  { { MVP_IO_LW, 0, 0x30000004UL, 4, 0 } } },
	{ "sd with a value", ACT, "sd:0x40000000:0x1", 1, 1,
	  { { MVP_IO_SD, 0, 0x40000000UL, 8, 1 } } },
	{ "sd without one", ACT, "sd:0x40000000", 1, 1,
	  { { MVP_IO_SD, 0, 0x40000000UL, 8, 0 } } },
	{ "sw's largest value", ACT, "sw:0x40000014:0xffffffff", 1, 1,
	  { { MVP_IO_SW, 0, 0x40000014UL, 4, 0xffffffffUL } } },
	{ "sd's largest value", ACT, "sd:0x0:0xffffffffffffffff", 1, 1,
	  { { MVP_IO_SD, 0, 0, 8, ~0UL } } },
	{ "three accesses", LAND, "ld:0x1000,sw:0x2004:0x5,lw:0x3008", 1, 3,
	  { { MVP_IO_LD, 0, 0x1000UL, 8, 0 }, { MVP_IO_SW, 0, 0x2004UL, 4, 5 },
	    { MVP_IO_LW, 0, 0x3008UL, 4, 0 } } },
	{ "eight accesses", ACT, EIGHT, 1, 8,
	  { { MVP_IO_LD, 0, 0x1000UL, 8, 0 }, { MVP_IO_LD, 0, 0x2000UL, 8, 0 },
	    { MVP_IO_LD, 0, 0x3000UL, 8, 0 },
	    { MVP_IO_LD, 0, 0x4000UL, 8, 0 } } },
	{ "nine accesses", ACT, EIGHT ",ld:0x9000", 0, 0, { { 0 } } },
	{ "a load with a value", ACT, "ld:0x1000:0x1", 0, 0, { { 0 } } },
	{ "sw's value too wide", ACT, "sw:0x1000:0x100000000", 0, 0,
	  { { 0 } } },
	{ "ld not 8-byte aligned", ACT, "ld:0x1004", 0, 0, { { 0 } } },
	{ "lw not 4-byte aligned", LAND, "lw:0x1002", 0, 0, { { 0 } } },
	{ "sd not 8-byte aligned", ACT, "sd:0x1004:0x1", 0, 0, { { 0 } } },
	{ "another op", ACT, "lh:0x1000", 0, 0, { { 0 } } },
	{ "an op in upper case", ACT, "LD:0x1000", 0, 0, { { 0 } } },
	{ "no colon", ACT, "ld0x1000", 0, 0, { { 0 } } },
	{ "another op separator", ACT, "ld=0x1000", 0, 0, { { 0 } } },
	{ "an op alone", ACT, "ld:", 0, 0, { { 0 } } },
	{ "a store's empty value", ACT, "sd:0x1000:", 0, 0, { { 0 } } },
	{ "a leading zero", ACT, "ld:0x01000", 0, 0, { { 0 } } },
	{ "an empty list", ACT, "", 0, 0, { { 0 } } },
	{ "a trailing comma", ACT, "ld:0x1000,", 0, 0, { { 0 } } },
	{ "another separator", ACT, "ld:0x1000;ld:0x2000", 0, 0, { { 0 } } },
	{ "be.cfg's word", CFG, "00.0:0x4:2:0x0", 1, 1,
	  { { 0, 0, 0x4UL, 2, 0 } } },
	{ "be.cfg's widest", CFG, "01.0:0x10:4:0xffffffff", 1, 1,
	  { { 0, 8, 0x10UL, 4, 0xffffffffUL } } },
	{ "be.cfg's last function and offset", CFG, "1f.7:0xffc:4:0x1", 1, 1,
	  { { 0, 0xff, 0xffcUL, 4, 1 } } },
	{ "be.cfg's byte", CFG, "00.1:0x3:1:0xff,01.0:0x6:2:0xffff", 1, 2,
	  { { 0, 1, 0x3UL, 1, 0xffUL }, { 0, 8, 0x6UL, 2, 0xffffUL } } },
	{ "device 0x20", CFG, "20.0:0x4:2:0x0", 0, 0, { { 0 } } },
	{ "function 8", CFG, "00.8:0x4:2:0x0", 0, 0, { { 0 } } },
	{ "a device in upper case", CFG, "0A.0:0x4:2:0x0", 0, 0, { { 0 } } },
	{ "a device of one digit", CFG, "0.0:0x4:2:0x0", 0, 0, { { 0 } } },
	{ "another device separator", CFG, "00:0:0x4:2:0x0", 0, 0,
	  { { 0 } } },
	{ "width 3", CFG, "00.0:0x6:3:0x0", 0, 0, { { 0 } } },
	{ "width 8", CFG, "00.0:0x8:8:0x0", 0, 0, { { 0 } } },
	{ "offset 4 KiB", CFG, "00.0:0x1000:4:0x0", 0, 0, { { 0 } } },
	{ "an offset not aligned", CFG, "00.0:0x5:2:0x0", 0, 0, { { 0 } } },
	{ "a value too wide", CFG, "00.0:0x4:2:0x10000", 0, 0, { { 0 } } },
	{ "a byte too wide", CFG, "00.0:0x4:1:0x100", 0, 0, { { 0 } } },
	{ "no value", CFG, "00.0:0x4:2", 0, 0, { { 0 } } },
	{ "a device alone", CFG, "00.0", 0, 0, { { 0 } } },
	{ "store", FILE_LIST, "store:0x40010000:0x5", 1, 1,
	  { { MVP_IO_STORE, 0, 0x40010000UL, 4, 5 } } },
	{ "the last identity", FILE_LIST, "store:0x40010004:0x7ff", 1, 1,
	  { { MVP_IO_STORE, 0, 0x40010004UL, 4, 2047 } } },
	{ "the file's three", FILE_LIST,
	  "store:0x40010000:0xfa,uload:0x40010000,kload:0x40010000", 1, 3,
	  { { MVP_IO_STORE, 0, 0x40010000UL, 4, 0xfa },
	    { MVP_IO_ULOAD, 0, 0x40010000UL, 4, 0 },
	    { MVP_IO_KLOAD, 0, 0x40010000UL, 4, 0 } } },
	{ "identity 2048", FILE_LIST, "store:0x40010000:0x800", 0, 0,
	  { { 0 } } },
	{ "a store without an identity", FILE_LIST, "store:0x40010000", 0, 0,
	  { { 0 } } },
	{ "a load with an identity", FILE_LIST, "kload:0x40010000:0x1", 0, 0,
	  { { 0 } } },
	{ "a file GPA not aligned", FILE_LIST, "uload:0x40010002", 0, 0,
	  { { 0 } } },
	{ "another file op", FILE_LIST, "load:0x40010000", 0, 0, { { 0 } } },
	{ "an access op in be.file", FILE_LIST, "lw:0x40010000", 0, 0,
	  { { 0 } } },
};

/* be.nvme's lists: the result, the count, and the first action. */
struct nvme_case {
	const char *name;
	const char *text;
	int expected;
	unsigned long count;
	int op;
	unsigned long arg[MVP_IO_NUMBERS];
};

static const struct nvme_case nvme_cases[] = {
	{ "rd", "rd:0x80001000:0x10:0x8", 1, 1, MVP_IO_RD,
	  { 0x80001000UL, 0x10, 8, 0 } },
	{ "wr across a page", "wr:0x80000e00:0x0:0x2", 1, 1, MVP_IO_WR,
	  { 0x80000e00UL, 0, 2, 0 } },
	{ "touch", "touch:0x80002000:0x20", 1, 1, MVP_IO_TOUCH,
	  { 0x80002000UL, 0x20, 0, 0 } },
	{ "msi, the last vector, no end", "msi:0x40:0x40010000:0xffffffff:0x0",
	  1, 1, MVP_IO_MSI, { 0x40, 0x40010000UL, 0xffffffffUL, 0 } },
	{ "ids, every identity", "ids:0x40010000:0x0:0x7ff", 1, 1, MVP_IO_IDS,
	  { 0x40010000UL, 0, 0x7ff, 0 } },
	{ "flood past 2^33, no end", "flood:0x200000000:0x0", 1, 1,
	  MVP_IO_FLOOD, { 0x200000000UL, 0, 0, 0 } },
	{ "alt", "alt:0x80003000:0x10:0x11:0x5", 1, 1, MVP_IO_ALT,
	  { 0x80003000UL, 0x10, 0x11, 5 } },
	{ "hold", "hold", 1, 1, MVP_IO_HOLD, { 0, 0, 0, 0 } },
	{ "vecs", "vecs:0x40010000", 1, 1, MVP_IO_VECS,
	  { 0x40010000UL, 0, 0, 0 } },
	{ "vecs, then hold", "vecs:0x40010000,hold", 1, 2, MVP_IO_VECS,
	  { 0x40010000UL, 0, 0, 0 } },
	{ "two actions", RD1 ",hold", 1, 2, MVP_IO_RD, { 0x1000UL, 0, 1, 0 } },
	{ "eight actions", RD1 "," RD1 "," RD1 "," RD1 "," RD1 "," RD1 "," RD1
	  "," RD1, 1, 8, MVP_IO_RD, { 0x1000UL, 0, 1, 0 } },
	{ "nine actions", RD1 "," RD1 "," RD1 "," RD1 "," RD1 "," RD1 "," RD1
	  "," RD1 "," RD1, 0, 0, 0, { 0 } },
	{ "another action", "read:0x1000:0x0:0x1", 0, 0, 0, { 0 } },
	{ "an action in upper case", "RD:0x1000:0x0:0x1", 0, 0, 0, { 0 } },
	{ "a name without its colon", "rd0x1000:0x0:0x1", 0, 0, 0, { 0 } },
	{ "a number missing", "rd:0x1000:0x0", 0, 0, 0, { 0 } },
	{ "a number too many", "rd:0x1000:0x0:0x1:0x1", 0, 0, 0, { 0 } },
	{ "hold with a number", "hold:0x1", 0, 0, 0, { 0 } },
	{ "vecs without its address", "vecs", 0, 0, 0, { 0 } },
	{ "vecs with two numbers", "vecs:0x40010000:0x1", 0, 0, 0, { 0 } },
	{ "a vecs address not a multiple of 4", "vecs:0x40010002", 0, 0, 0,
	  { 0 } },
	{ "0 blocks", "rd:0x1000:0x0:0x0", 0, 0, 0, { 0 } },
	{ "9 blocks", "wr:0x1000:0x0:0x9", 0, 0, 0, { 0 } },
	{ "an address not a multiple of 4", "rd:0x1002:0x0:0x1", 0, 0, 0,
	  { 0 } },
	{ "touch not at a page", "touch:0x1004:0x0", 0, 0, 0, { 0 } },
	{ "vector 65", "msi:0x41:0x40010000:0x1:0x1", 0, 0, 0, { 0 } },
	{ "data past 32 bits", "msi:0x1:0x40010000:0x100000000:0x1", 0, 0, 0,
	  { 0 } },
	{ "an msi address not a multiple of 4", "msi:0x1:0x40010002:0x1:0x1",
	  0, 0, 0, { 0 } },
	{ "ids, first past last", "ids:0x40010000:0x5:0x4", 0, 0, 0, { 0 } },
	{ "ids past 2047", "ids:0x40010000:0x0:0x800", 0, 0, 0, { 0 } },
	{ "an ids address not a multiple of 4", "ids:0x40010001:0x1:0x2", 0, 0,
	  0, { 0 } },
	{ "a flood address not a multiple of 4", "flood:0x1001:0x1", 0, 0, 0,
	  { 0 } },
	{ "alt of count 0", "alt:0x1000:0x1:0x2:0x0", 0, 0, 0, { 0 } },
	{ "an alt address not a multiple of 4", "alt:0x1003:0x1:0x2:0x1", 0, 0,
	  0, { 0 } },
	{ "a leading zero", "rd:0x01000:0x0:0x1", 0, 0, 0, { 0 } },
	{ "an empty list", "", 0, 0, 0, { 0 } },
	{ "a trailing comma", "hold,", 0, 0, 0, { 0 } },
	{ "another separator", RD1 ";hold", 0, 0, 0, { 0 } },
};

/* be.raw's value: the result, and its numbers. */
struct raw_case {
	const char *name;
	const char *text;
	int expected;
	unsigned long raw[MVP_IO_RAW_NUMBERS];
};

static const struct raw_case raw_cases[] = {
	{ "the scenario's", "0x40000000:0x2000:0x80000000:0x200000", 1,
	  { 0x40000000UL, 0x2000, 0x80000000UL, 0x200000 } },
	{ "the last table offset", "0x4000:0x3bf0:0x1000:0x3000", 1,
	  { 0x4000, 0x3bf0, 0x1000, 0x3000 } },
	{ "BAR0 0", "0x0:0x2000:0x80000000:0x5000", 0, { 0 } },
	{ "BAR0 not at 16 KiB", "0x40002000:0x2000:0x80000000:0x5000", 0,
	  { 0 } },
	{ "a table offset not a multiple of 16",
	  "0x40000000:0x2008:0x80000000:0x5000", 0, { 0 } },
	{ "a table past BAR0", "0x40000000:0x3c00:0x80000000:0x5000", 0,
	  { 0 } },
	{ "an area 0", "0x40000000:0x2000:0x0:0x5000", 0, { 0 } },
	{ "an area not at a page", "0x40000000:0x2000:0x80000800:0x5000", 0,
	  { 0 } },
	{ "bytes not pages", "0x40000000:0x2000:0x80000000:0x5800", 0, { 0 } },
	{ "bytes past 2 MiB", "0x40000000:0x2000:0x80000000:0x201000", 0,
	  { 0 } },
	{ "three numbers", "0x40000000:0x2000:0x80000000", 0, { 0 } },
	{ "five numbers", "0x40000000:0x2000:0x80000000:0x5000:0x1", 0,
	  { 0 } },
	{ "another separator", "0x40000000,0x2000,0x80000000,0x5000", 0,
	  { 0 } },
	{ "a leading zero", "0x040000000:0x2000:0x80000000:0x5000", 0, { 0 } },
};

/* remap's arguments: mvp_remap_role()'s and mvp_remap_args()'s results. */
#define RW "be.role=remap-writer"
#define RR "be.role=remap-reader"
#define RP "be.page=0x84000000"
#define RA "be.pace=0x14"
#define RC "be.changes=0x4"
#define RL "be.limit=0x3c"
#define WRITER MVP_REMAP_WRITER
#define READER MVP_REMAP_READER
#define NO_ROLE MVP_REMAP_NONE
#define OK MVP_REMAP_VALID
#define BAD MVP_REMAP_MALFORMED
#define WANT_W { WRITER, 0x84000000UL, 0x14UL, 0x4UL, 0x3cUL }

/*
 * Each case's result starts as remap_other, every field set, so that a
 * field that mvp_remap_args() leaves unset is seen. A malformed argv must
 * leave remap_none's: MVP_REMAP_NONE and four zeros, its case's want,
 * { 0 }.
 */
static const struct mvp_remap remap_none;
static const struct mvp_remap remap_other = { READER, 0x2000UL, 1UL, 2UL, 3UL };

/* An argv, and the role, the result, and the values that it gives. */
struct remap_case {
	const char *name;
	int role;
	int expected;
	struct mvp_remap want;
	int argc;
	char *argv[MAX_ARGS];
};

static const struct remap_case remap_cases[] = {
	{ "writer", WRITER, OK, WANT_W, 7, { "/init", G0, RW, RP, RA, RC, RL } },
	{ "reader", READER, OK, { READER, 0x84000000UL, 0x14UL, 0x2UL, 0x3cUL },
	  7, { "/init", G1, RR, RP, RA, "be.changes=0x2", RL } },
	{ "any order, no guest", WRITER, OK, WANT_W, 6,
	  { "/init", RL, RC, RA, RP, RW } },
	{ "the low bounds", WRITER, OK, { WRITER, 0x1000UL, 0UL, 1UL, 1UL }, 6,
	  { "/init", RW, "be.page=0x1000", "be.pace=0x0", "be.changes=0x1",
	    "be.limit=0x1" } },
	{ "the high bounds", READER, OK,
	  { READER, 0xfffffffffffff000UL, 0x3e8UL, 0x20UL, 0x258UL }, 6,
	  { "/init", RR, "be.page=0xfffffffffffff000", "be.pace=0x3e8",
	    "be.changes=0x20", "be.limit=0x258" } },
	{ "be.guest, not this rule's", WRITER, OK, WANT_W, 7,
	  { "/init", "be.guest=9", RW, RP, RA, RC, RL } },
	{ "no role", NO_ROLE, BAD, { 0 }, 6, { "/init", G0, RP, RA, RC, RL } },
	{ "no page", WRITER, BAD, { 0 }, 6, { "/init", G0, RW, RA, RC, RL } },
	{ "no pace", WRITER, BAD, { 0 }, 6, { "/init", G0, RW, RP, RC, RL } },
	{ "no count", WRITER, BAD, { 0 }, 6, { "/init", G0, RW, RP, RA, RL } },
	{ "no limit", WRITER, BAD, { 0 }, 6, { "/init", G0, RW, RP, RA, RC } },
	{ "two roles", READER, BAD, { 0 }, 7, { "/init", RR, RW, RP, RA, RC, RL } },
	{ "two pages", WRITER, BAD, { 0 }, 7, { "/init", RW, RP, RP, RA, RC, RL } },
	{ "two paces", WRITER, BAD, { 0 }, 7, { "/init", RW, RP, RA, RA, RC, RL } },
	{ "two counts", WRITER, BAD, { 0 }, 7, { "/init", RW, RP, RA, RC, RC, RL } },
	{ "two limits", WRITER, BAD, { 0 }, 7, { "/init", RW, RP, RA, RC, RL, RL } },
	{ "a remap role after another", WRITER, BAD, { 0 }, 7,
	  { "/init", "be.role=writer", RW, RP, RA, RC, RL } },
	{ "M1's role", NO_ROLE, BAD, { 0 }, 6,
	  { "/init", "be.role=writer", RP, RA, RC, RL } },
	{ "an I/O role", NO_ROLE, BAD, { 0 }, 6, { "/init", SERVED, RP, RA, RC, RL } },
	{ "the stem alone", NO_ROLE, BAD, { 0 }, 6,
	  { "/init", "be.role=remap", RP, RA, RC, RL } },
	{ "a longer word", NO_ROLE, BAD, { 0 }, 6,
	  { "/init", "be.role=remap-writers", RP, RA, RC, RL } },
	{ "a shorter word", NO_ROLE, BAD, { 0 }, 6,
	  { "/init", "be.role=remap-reade", RP, RA, RC, RL } },
	{ "case", NO_ROLE, BAD, { 0 }, 6,
	  { "/init", "be.role=Remap-writer", RP, RA, RC, RL } },
	{ "page 0", WRITER, BAD, { 0 }, 6, { "/init", RW, "be.page=0x0", RA, RC, RL } },
	{ "a page not at 4 KiB", WRITER, BAD, { 0 }, 6,
	  { "/init", RW, "be.page=0x84000008", RA, RC, RL } },
	{ "a page with a leading zero", WRITER, BAD, { 0 }, 6,
	  { "/init", RW, "be.page=0x084000000", RA, RC, RL } },
	{ "a page without 0x", WRITER, BAD, { 0 }, 6,
	  { "/init", RW, "be.page=84000000", RA, RC, RL } },
	{ "a page in upper case", WRITER, BAD, { 0 }, 6,
	  { "/init", RW, "be.page=0xA4000000", RA, RC, RL } },
	{ "a page and more", WRITER, BAD, { 0 }, 6,
	  { "/init", RW, "be.page=0x84000000,", RA, RC, RL } },
	{ "a pace past 0x3e8", WRITER, BAD, { 0 }, 6,
	  { "/init", RW, RP, "be.pace=0x3e9", RC, RL } },
	{ "a pace in decimal", WRITER, BAD, { 0 }, 6,
	  { "/init", RW, RP, "be.pace=20", RC, RL } },
	{ "a pace with no digit", WRITER, BAD, { 0 }, 6,
	  { "/init", RW, RP, "be.pace=0x", RC, RL } },
	{ "a count 0", WRITER, BAD, { 0 }, 6,
	  { "/init", RW, RP, RA, "be.changes=0x0", RL } },
	{ "a count past 0x20", WRITER, BAD, { 0 }, 6,
	  { "/init", RW, RP, RA, "be.changes=0x21", RL } },
	{ "a limit 0", WRITER, BAD, { 0 }, 6,
	  { "/init", RW, RP, RA, RC, "be.limit=0x0" } },
	{ "a limit past 0x258", WRITER, BAD, { 0 }, 6,
	  { "/init", RW, RP, RA, RC, "be.limit=0x259" } },
	{ "an unknown argument", WRITER, BAD, { 0 }, 7,
	  { "/init", RW, RP, RA, RC, RL, "be.channel=0x84000000" } },
	{ "an I/O argument", WRITER, BAD, { 0 }, 7,
	  { "/init", RW, RP, RA, RC, RL, "be.pages=0x84000000" } },
	{ "argv[0] is never read", NO_ROLE, BAD, { 0 }, 1, { RW } },
	{ "argc 0", NO_ROLE, BAD, { 0 }, 0, { "/init", RW, RP, RA, RC, RL } },
	{ "null argument", NO_ROLE, BAD, { 0 }, 7,
	  { "/init", 0, RW, RP, RA, RC, RL } },
	{ "null argument after the role", WRITER, BAD, { 0 }, 7,
	  { "/init", RW, 0, RP, RA, RC, RL } },
	{ "a restart role", NO_ROLE, BAD, { 0 }, 5,
	  { "/init", G0, RSH, PAGES, RS0 } },
};

/*
 * restart's arguments: mvp_restart_role()'s and mvp_restart_args()'s
 * results. A valid result is rendered: the role, the pages, the denials
 * (l@ a load, s@ a store), then the lists, each step as its letter, its
 * numbers, and its expectation, lists separated by " /". A malformed one
 * must be zero in every byte, from a result whose every byte was set.
 */
#define HR MVP_RESTART_HOST
#define PR MVP_RESTART_PROT
#define NR MVP_RESTART_NONE
#define RV MVP_RESTART_VALID
#define RM MVP_RESTART_MALFORMED
#define WANT_H "host 0x84000000 0x84001000 | S1 A1 E"
#define WANT_P "prot 0x84000000 0x84001000 | B3:100 R"
#define PROT_DENY(deny) { "/init", G1, RSP, PAGES, RS1, "be.deny=" deny }
#define FOUR "load@0x80000000,load@0x80000008,load@0x80000010,load@0x80000018"
#define E4 "E/E/E/E"
#define E16 E4 "/" E4 "/" E4 "/" E4
#define S4 "E / E / E / E"

static const struct mvp_restart restart_none;

/* An argv, and the role, the result, and the rendering that it gives. */
struct restart_case {
	const char *name;
	int role;
	int expected;
	const char *want;
	int argc;
	char *argv[MAX_ARGS];
};

static const struct restart_case restart_cases[] = {
	{ "host", HR, RV, WANT_H, 5, { "/init", G0, RSH, PAGES, RS0 } },
	{ "prot", PR, RV, WANT_P, 5, { "/init", G1, RSP, PAGES, RS1 } },
	{ "any order, no guest", PR, RV, WANT_P, 4, { "/init", RS1, PAGES, RSP } },
	{ "be.guest, not this rule's", PR, RV, WANT_P, 5,
	  { "/init", "be.guest=9", RSP, PAGES, RS1 } },
	{ "a denial of each kind", PR, RV, "prot 0x84000000 0x84001000 "
	  "l@0x80000000 s@0x84001ff8 | B3:100 R", 6,
	  PROT_DENY("load@0x80000000,store@0x84001ff8") },
	{ "four denials", PR, RV, "prot 0x84000000 0x84001000 l@0x80000000 "
	  "l@0x80000008 l@0x80000010 l@0x80000018 | B3:100 R", 6,
	  PROT_DENY(FOUR) },
	{ "five denials", PR, RM, 0, 6, PROT_DENY(FOUR ",load@0x80000020") },
	{ "a store outside the pages", PR, RM, 0, 6,
	  PROT_DENY("store@0x84002000") },
	{ "a store just before the pages", PR, RM, 0, 6,
	  PROT_DENY("store@0x83fffff8") },
	{ "a store into the request page", PR, RV, "prot 0x84000000 "
	  "0x84001000 s@0x84000000 | B3:100 R", 6,
	  PROT_DENY("store@0x84000000") },
	{ "a denial not at 8 bytes", PR, RM, 0, 6,
	  PROT_DENY("load@0x84000004") },
	{ "an empty be.deny", PR, RM, 0, 6, PROT_DENY("") },
	{ "a trailing comma in be.deny", PR, RM, 0, 6,
	  PROT_DENY("load@0x80000000,") },
	{ "an unknown access", PR, RM, 0, 6, PROT_DENY("fetch@0x84000000") },
	{ "another separator in be.deny", PR, RM, 0, 6,
	  PROT_DENY("load@0x80000000;load@0x80000008") },
	{ "no role", NR, RM, 0, 3, { "/init", PAGES, RS1 } },
	{ "no pages", PR, RM, 0, 3, { "/init", RSP, RS1 } },
	{ "no script", PR, RM, 0, 3, { "/init", RSP, PAGES } },
	{ "two roles", HR, RM, 0, 5, { "/init", RSH, RSP, PAGES, RS0 } },
	{ "two pages", PR, RM, 0, 5, { "/init", RSP, PAGES, PAGES, RS1 } },
	{ "two scripts", PR, RM, 0, 5, { "/init", RSP, PAGES, RS1, RS1 } },
	{ "two be.deny", PR, RM, 0, 6, { "/init", RSP, PAGES, RS1,
	  "be.deny=load@0x80000000", "be.deny=load@0x80000000" } },
	{ "a restart role after another", HR, RM, 0, 5,
	  { "/init", "be.role=host", RSH, PAGES, RS0 } },
	{ "M2's role", NR, RM, 0, 4, { "/init", "be.role=host", PAGES, RS0 } },
	{ "a remap role", NR, RM, 0, 4,
	  { "/init", "be.role=remap-writer", PAGES, RS0 } },
	{ "an I/O role", NR, RM, 0, 4, { "/init", SERVED, PAGES, RS0 } },
	{ "the stem alone", NR, RM, 0, 4,
	  { "/init", "be.role=restart", PAGES, RS0 } },
	{ "a longer word", NR, RM, 0, 4,
	  { "/init", "be.role=restart-hosts", PAGES, RS0 } },
	{ "a shorter word", NR, RM, 0, 4,
	  { "/init", "be.role=restart-pro", PAGES, RS1 } },
	{ "case", NR, RM, 0, 4, { "/init", "be.role=Restart-host", PAGES, RS0 } },
	{ "one page", PR, RM, 0, 4, { "/init", RSP, "be.pages=0x84000000", RS1 } },
	{ "three pages", PR, RM, 0, 4,
	  { "/init", RSP, PAGES ",0x84002000", RS1 } },
	{ "the same page twice", PR, RM, 0, 4,
	  { "/init", RSP, "be.pages=0x84000000,0x84000000", RS1 } },
	{ "a first page 0", PR, RM, 0, 4,
	  { "/init", RSP, "be.pages=0x0,0x84001000", RS1 } },
	{ "a second page 0", PR, RM, 0, 4,
	  { "/init", RSP, "be.pages=0x84000000,0x0", RS1 } },
	{ "a first page not at 4 KiB", PR, RM, 0, 4,
	  { "/init", RSP, "be.pages=0x84000008,0x84001000", RS1 } },
	{ "a page not at 4 KiB", PR, RM, 0, 4,
	  { "/init", RSP, "be.pages=0x84000000,0x84001008", RS1 } },
	{ "a page with a leading zero", PR, RM, 0, 4,
	  { "/init", RSP, "be.pages=0x084000000,0x84001000", RS1 } },
	{ "a page without 0x", PR, RM, 0, 4,
	  { "/init", RSP, "be.pages=84000000,0x84001000", RS1 } },
	{ "another separator", PR, RM, 0, 4,
	  { "/init", RSP, "be.pages=0x84000000:0x84001000", RS1 } },
	{ "pages and more", PR, RM, 0, 4, { "/init", RSP, PAGES ",", RS1 } },
	{ "an unknown argument", PR, RV, WANT_P, 5,
	  { "/init", RSP, PAGES, RS1, "be.channel=0x84000000" } },
	{ "an I/O argument", PR, RV, WANT_P, 5,
	  { "/init", RSP, PAGES, RS1, "be.end=1" } },
	{ "a remap argument", PR, RV, WANT_P, 5,
	  { "/init", RSP, PAGES, RS1, "be.page=0x84000000" } },
	{ "a judge's row", PR, RV, WANT_P, 5,
	  { "/init", RSP, PAGES, RS1, "be.test=r15-4" } },
	{ "VS domain 1's step for VS domain 0", HR, RM, 0, 4,
	  { "/init", RSH, PAGES, "be.steps=N1,E" } },
	{ "VS domain 0's step for VS domain 1", PR, RM, 0, 4,
	  { "/init", RSP, PAGES, "be.steps=S1,E" } },
	{ "two lists for VS domain 0", HR, RM, 0, 4,
	  { "/init", RSH, PAGES, "be.steps=E/E" } },
	{ "argv[0] is never read", NR, RM, 0, 1, { RSH } },
	{ "argv[0], a key, is never read", PR, RV, WANT_P, 4,
	  { RS1, RSP, PAGES, RS1 } },
	{ "argc 0", NR, RM, 0, 0, { "/init", RSH, PAGES, RS0 } },
	{ "null argument", NR, RM, 0, 5, { "/init", 0, RSP, PAGES, RS1 } },
	{ "null argument after the role", PR, RM, 0, 5,
	  { "/init", RSP, 0, PAGES, RS1 } },
};

/* One be.steps value for a role: its lists rendered, or 0, malformed. */
struct steps_case {
	const char *name;
	int role;
	const char *text;
	const char *want;
};

static const struct steps_case steps_cases[] = {
	{ "each of VS domain 0's steps", HR, "S1,A1,I1,W1,B1:10,T0:0,K,M,E",
	  "S1 A1 I1 W1 B1:10 T0:0 K M E" },
	{ "each of VS domain 1's steps", PR, "N1,W1,B1:10,T0:0,K,M,E",
	  "N1 W1 B1:10 T0:0 K M E" },
	{ "each end", PR, "E/H/R/X", "E / H / R / X" },
	{ "the stages' bounds", HR, "S1,S16,A16,I16,E", "S1 S16 A16 I16 E" },
	{ "the kinds' bounds", PR, "N1,N2,N3,N4,N5,E", "N1 N2 N3 N4 N5 E" },
	{ "W's bounds", PR, "W1,W60000,E", "W1 W60000 E" },
	{ "B's bounds, 256 beats", PR, "B1:10,B255:10000,E",
	  "B1:10 B255:10000 E" },
	{ "beats count by list", PR, "B256:10,E/B256:10,E",
	  "B256:10 E / B256:10 E" },
	{ "T in both forms", PR, "T4294967295:0xffffffff,T0x0:0,E",
	  "T4294967295:4294967295 T0:0 E" },
	{ "T's expectations", PR, "T1:0=0,T1:0=-1,T1:0=-15,E",
	  "T1:0=0 T1:0=-1 T1:0=-15 E" },
	{ "C for VS domain 0", HR, "C0,E", "C0:0:0x0 E" },
	{ "C's functions, VS domain 1", PR, "C0,C1,C2,C3,C4,C5,E",
	  "C0:0:0x0 C1:0:0x0 C2:0:0x0 C3:0:0x0 C4:0:0x0 C5:0:0x0 E" },
	{ "C's words in both forms", PR, "C1:1:0x0,C1:0x1:0,E",
	  "C1:1:0x0 C1:1:0x0 E" },
	{ "C's widest words", HR, "C3:0xffffffffffffffff:0xffffffffffffffff,E",
	  "C3:18446744073709551615:0xffffffffffffffff E" },
	{ "C's ten digits", PR, "C0:9999999999:4294967296,E",
	  "C0:9999999999:0x100000000 E" },
	{ "C's expectations", PR, "C0=0,C1:1=-2,C2:1:0x1=-15,E",
	  "C0:0:0x0=0 C1:1:0x0=-2 C2:1:0x1=-15 E" },
	{ "a notification's bits", HR, "C4:1:0x8000000000000000=0,E",
	  "C4:1:0x8000000000000000=0 E" },
	{ "D after C5", PR, "C5,D1,E", "C5:0:0x0 D0x1 E" },
	{ "D for VS domain 0, in hex", HR, "C5=0,D0x8000000000000000,E",
	  "C5:0:0x0=0 D0x8000000000000000 E" },
	{ "D's widest bits", PR, "C5,D0xffffffffffffffff,E",
	  "C5:0:0x0 D0xffffffffffffffff E" },
	{ "D's ten digits", PR, "C5,D9999999999,E", "C5:0:0x0 D0x2540be3ff E" },
	{ "Ds after one C5", PR, "C5,W1,D1,D2,E", "C5:0:0x0 W1 D0x1 D0x2 E" },
	{ "D after a C5 with an expectation", PR, "C5=-2,D1,E",
	  "C5:0:0x0=-2 D0x1 E" },
	{ "a C5 in each list", PR, "C5,D1,R/C5,D2,E",
	  "C5:0:0x0 D0x1 R / C5:0:0x0 D0x2 E" },
	{ "an empty first list", PR, "/E", "/ E" },
	{ "an empty list between", PR, "E//E", "E / / E" },
	{ "sixteen lists", PR, E16, S4 " / " S4 " / " S4 " / " S4 },
	{ "an empty script", HR, "", 0 },
	{ "an empty last list", PR, "E/", 0 },
	{ "only a separator", PR, "/", 0 },
	{ "seventeen lists", PR, E16 "/E", 0 },
	{ "two lists for VS domain 0", HR, "E/E", 0 },
	{ "no end", PR, "W1", 0 },
	{ "a list without an end, then one", PR, "W1/E", 0 },
	{ "an end before the last step", PR, "E,W1", 0 },
	{ "two ends", PR, "E,E", 0 },
	{ "a leading comma", PR, ",E", 0 },
	{ "a trailing comma", PR, "E,", 0 },
	{ "two commas", PR, "W1,,E", 0 },
	{ "another separator", PR, "W1;E", 0 },
	{ "a space", PR, "W1, E", 0 },
	{ "an unknown letter", PR, "Q,E", 0 },
	{ "a lower-case letter", PR, "e", 0 },
	{ "a number after K", PR, "K1,E", 0 },
	{ "a number after E", PR, "E1", 0 },
	{ "N for VS domain 0", HR, "N1,E", 0 },
	{ "S for VS domain 1", PR, "S1,E", 0 },
	{ "A for VS domain 1", PR, "A1,E", 0 },
	{ "I for VS domain 1", PR, "I1,E", 0 },
	{ "stage 0", HR, "S0,E", 0 },
	{ "stage 17", HR, "S17,E", 0 },
	{ "A's stage 17", HR, "A17,E", 0 },
	{ "I's stage 0", HR, "I0,E", 0 },
	{ "kind 0", PR, "N0,E", 0 },
	{ "kind 6", PR, "N6,E", 0 },
	{ "W 0", PR, "W0,E", 0 },
	{ "W 60001", PR, "W60001,E", 0 },
	{ "B count 0", PR, "B0:10,E", 0 },
	{ "B count 257", PR, "B257:10,E", 0 },
	{ "B milliseconds 9", PR, "B1:9,E", 0 },
	{ "B milliseconds 10001", PR, "B1:10001,E", 0 },
	{ "257 beats in a list", PR, "B200:10,B57:10,E", 0 },
	{ "B without milliseconds", PR, "B1,E", 0 },
	{ "B with empty milliseconds", PR, "B1:,E", 0 },
	{ "B in the GPA form", PR, "B0x1:10,E", 0 },
	{ "B with another separator", PR, "B1;10,E", 0 },
	{ "a type past 0xffffffff", PR, "T4294967296:0,E", 0 },
	{ "a type past it in hex", PR, "T0x100000000:0,E", 0 },
	{ "a reason past it", PR, "T0:4294967296,E", 0 },
	{ "T without a reason", PR, "T1,E", 0 },
	{ "T without a type", PR, "T:1,E", 0 },
	{ "T in upper-case hex", PR, "T0xA:0,E", 0 },
	{ "T with 0X", PR, "T0X1:0,E", 0 },
	{ "T with a leading zero in hex", PR, "T0x01:0,E", 0 },
	{ "an empty expectation", PR, "T1:0=,E", 0 },
	{ "a positive expectation", PR, "T1:0=1,E", 0 },
	{ "expectation -0", PR, "T1:0=-0,E", 0 },
	{ "expectation -16", PR, "T1:0=-16,E", 0 },
	{ "expectation 00", PR, "T1:0=00,E", 0 },
	{ "expectation -01", PR, "T1:0=-01,E", 0 },
	{ "function 6", PR, "C6,E", 0 },
	{ "C without a function", PR, "C,E", 0 },
	{ "C's function in the GPA form", PR, "C0x1,E", 0 },
	{ "C's function with a leading zero", PR, "C01,E", 0 },
	{ "C with an empty target", PR, "C0:,E", 0 },
	{ "C with empty bits", PR, "C0:1:,E", 0 },
	{ "C's bits without a target", PR, "C0::1,E", 0 },
	{ "a fourth word", PR, "C0:1:2:3,E", 0 },
	{ "C with another separator", PR, "C0;1,E", 0 },
	{ "C's target, eleven digits", PR, "C0:10000000000,E", 0 },
	{ "C's target past 2^64", PR, "C0:0x10000000000000000,E", 0 },
	{ "C's bits past 2^64", PR, "C0:0:0x10000000000000000,E", 0 },
	{ "C's target in upper-case hex", PR, "C0:0xA,E", 0 },
	{ "C's target with a leading zero in hex", PR, "C0:0x01,E", 0 },
	{ "C's target with a sign", PR, "C0:-1,E", 0 },
	{ "an expectation before C's bits", PR, "C0:1=-2:0x1,E", 0 },
	{ "C's expectation -16", PR, "C0=-16,E", 0 },
	{ "C's empty expectation", PR, "C0=,E", 0 },
	{ "C's positive expectation", PR, "C0=1,E", 0 },
	{ "C as the last step", PR, "C0", 0 },
	{ "D with no C5", PR, "D1,E", 0 },
	{ "D before C5", PR, "D1,C5,E", 0 },
	{ "D after a C4", PR, "C4,D1,E", 0 },
	{ "D after a W5", PR, "W5,D1,E", 0 },
	{ "D after a C5 of an earlier list", PR, "C5,R/D1,E", 0 },
	{ "D 0", PR, "C5,D0,E", 0 },
	{ "D without bits", PR, "C5,D,E", 0 },
	{ "D with a second word", PR, "C5,D1:2,E", 0 },
	{ "an expectation on D", PR, "C5,D1=0,E", 0 },
	{ "D's bits, eleven digits", PR, "C5,D10000000000,E", 0 },
	{ "D's bits past 2^64", PR, "C5,D0x10000000000000000,E", 0 },
	{ "D's bits in upper-case hex", PR, "C5,D0xA,E", 0 },
	{ "D's bits with a leading zero", PR, "C5,D01,E", 0 },
	{ "D's bits with a leading zero in hex", PR, "C5,D0x01,E", 0 },
	{ "D's bits with a sign", PR, "C5,D-1,E", 0 },
	{ "D as the last step", PR, "C5,D1", 0 },
	{ "an expectation on W", PR, "W1=0,E", 0 },
	{ "a leading zero", PR, "W01,E", 0 },
	{ "no digit", PR, "W,E", 0 },
	{ "a trailing letter", PR, "W1x,E", 0 },
	{ "a sign", PR, "W-1,E", 0 },
	{ "twenty digits, 2^64 + 1", PR, "W18446744073709551617,E", 0 },
	{ "W in the GPA form", PR, "W0x1,E", 0 },
	{ "ten digits past the bound", PR, "W9999999999,E", 0 },
};

/*
 * A generated script: LISTS lists joined by "/", each UNITS copies of UNIT
 * and then TAIL, the first with EXTRA copies more; and the counts that it
 * gives, or 0, malformed.
 */
struct generated_case {
	const char *name;
	int role;
	unsigned long lists, units, extra;
	const char *unit, *tail, *want;
};

static const struct generated_case generated_cases[] = {
	{ "128 steps", HR, 1, 127, 0, "W1,", "E", "lists=1 steps=128 bytes=382" },
	{ "129 steps", HR, 1, 127, 1, "W1,", "E", 0 },
	{ "128 steps over 16 lists", PR, 16, 7, 0, "W1,", "E",
	  "lists=16 steps=128 bytes=367" },
	{ "129 steps over 16 lists", PR, 16, 7, 1, "W1,", "E", 0 },
	{ "1,536 bytes", HR, 1, 66, 0, "T4294967295:4294967295,",
	  "W60000,T0:0,T0:0,E", "lists=1 steps=70 bytes=1536" },
	{ "1,537 bytes", HR, 1, 66, 0, "T4294967295:4294967295,",
	  "W60000,T0:10,T0:0,E", 0 },
};

/* A rendering's or a generated script's text. */
struct text {
	char buffer[4096];
	size_t at;
};

static void add(struct text *text, const char *format, ...)
	__attribute__((format(printf, 2, 3)));
static void add(struct text *text, const char *format, ...)
{
	va_list args;
	int wrote;

	if (text->at >= sizeof(text->buffer))
		return;
	va_start(args, format);
	wrote = vsnprintf(text->buffer + text->at,
			  sizeof(text->buffer) - text->at, format, args);
	va_end(args);
	if (wrote > 0)
		text->at += (size_t)wrote;
}

/* RS rendered into TEXT, its role, pages, and denials too when WHOLE. */
static const char *render(const struct mvp_restart *rs, int whole,
			  struct text *text)
{
	unsigned long list, index;

	text->at = 0;
	text->buffer[0] = '\0';
	if (whole) {
		add(text, "%s 0x%lx 0x%lx", rs->role == HR ? "host" :
		    rs->role == PR ? "prot" : "none", rs->pages.page[0],
		    rs->pages.page[1]);
		for (index = 0; index < rs->pages.denials &&
		     index < MVP_DENY_MAX; ++index)
			add(text, " %c@0x%lx", rs->pages.deny[index].access ==
			    MVP_ACCESS_STORE ? 's' : 'l',
			    rs->pages.deny[index].gpa);
		add(text, " |");
	}
	for (list = 0; list < rs->lists && list < MVP_RESTART_LISTS; ++list) {
		if (list != 0)
			add(text, " /");
		for (index = rs->first[list]; index < rs->first[list + 1UL] &&
		     index < MVP_RESTART_STEPS; ++index) {
			const struct mvp_restart_step *step = &rs->step[index];

			add(text, " %c", step->op);
			if (step->op != 0 && strchr("SAINWBTC", step->op) != 0)
				add(text, "%u", step->a);
			if (step->op == 'B' || step->op == 'T' || step->op == 'C')
				add(text, ":%lu", step->b);
			if (step->op == 'C')
				add(text, ":0x%lx", step->c);
			if (step->op == 'D')
				add(text, "0x%lx", step->b);
			if (step->expect)
				add(text, "=%d", step->error);
		}
	}
	return text->buffer + (text->buffer[0] == ' ');
}

/* TEST's script, generated into TEXT. */
static const char *generate(const struct generated_case *test,
			    struct text *text)
{
	unsigned long list, unit;

	text->at = 0;
	text->buffer[0] = '\0';
	for (list = 0; list < test->lists; ++list) {
		add(text, "%s", list != 0 ? "/" : "");
		for (unit = 0; unit < test->units + (list == 0 ? test->extra : 0UL);
		     ++unit)
			add(text, "%s", test->unit);
		add(text, "%s", test->tail);
	}
	return text->buffer;
}

/*
 * Whether IO is the expected result: the role, pages, script, and attack,
 * with no be.end and no test argument.
 */
static int same_io(const struct mvp_io *got, const struct io_want *want)
{
	return got->role == want->role && got->page[0] == want->page[0] &&
	       got->page[1] == want->page[1] && got->script == want->script &&
	       got->attack == want->attack && got->end == MVP_IO_END_NONE &&
	       got->count[ACT] == 0 && got->count[LAND] == 0 &&
	       got->count[CFG] == 0 && got->count[FILE_LIST] == 0 &&
	       got->count[NVME] == 0 && got->raw[0] == 0;
}

/* Whether IO has the role and each list's count of TEST. */
static int same_counts(const struct mvp_io *got, const struct count_case *test)
{
	return got->role == test->role &&
	       got->count[ACT] == test->count[ACT] &&
	       got->count[LAND] == test->count[LAND] &&
	       got->count[CFG] == test->count[CFG] &&
	       got->count[FILE_LIST] == test->count[FILE_LIST] &&
	       got->count[NVME] == test->count[NVME];
}

/* Whether a valid list's items are the expected ones (the first four). */
static int same_items(const struct mvp_io *got, const struct list_case *want)
{
	unsigned long index;

	for (index = 0; index < want->count && index < 4UL; ++index) {
		const struct mvp_io_item *a = &got->item[want->list][index];
		const struct item_want *b = &want->item[index];

		if (a->op != b->op || a->device != b->device ||
		    a->gpa != b->gpa || a->width != b->width ||
		    a->value != b->value)
			return 0;
	}
	return got->count[want->list] == want->count;
}

/* Whether a valid be.nvme list is the expected one: its count, its first. */
static int same_nvme(const struct mvp_io *got, const struct nvme_case *want)
{
	const struct mvp_io_item *first = &got->item[NVME][0];
	unsigned long index;

	for (index = 0; index < MVP_IO_NUMBERS; ++index)
		if (first->arg[index] != want->arg[index])
			return 0;
	return got->count[NVME] == want->count && first->op == want->op;
}

/* Whether REMAP is the expected result. */
static int same_remap(const struct mvp_remap *got,
		      const struct mvp_remap *want)
{
	return got->role == want->role && got->page == want->page &&
	       got->pace == want->pace && got->changes == want->changes &&
	       got->limit == want->limit;
}

/*
 * Whether RS is the result that WANT names: zero in every byte when WANT is
 * 0, else rendered (whole when WHOLE) into OUT as WANT, with its text's
 * length.
 */
static int same_restart(const struct mvp_restart *rs, int whole,
			const char *want, struct text *out)
{
	if (want == 0)
		return memcmp(rs, &restart_none, sizeof(*rs)) == 0;
	return strcmp(render(rs, whole, out), want) == 0 && rs->text != 0 &&
	       rs->bytes == strlen(rs->text);
}

/*
 * mvp_restart_args() into RS, every byte of it set first, for ROLE's argv
 * whose be.steps is STEPS, built in ARG.
 */
static int restart_steps(int role, const char *steps, struct text *arg,
			 struct mvp_restart *rs)
{
	char *argv[4] = { "/init", role == HR ? RSH : RSP, PAGES, arg->buffer };

	arg->at = 0;
	arg->buffer[0] = '\0';
	add(arg, "be.steps=%s", steps);
	memset(rs, 0xa5, sizeof(*rs));
	return mvp_restart_args(4, argv, rs);
}

int main(void)
{
	unsigned long index, failures = 0;
	unsigned long roles = sizeof(role_cases) / sizeof(role_cases[0]);
	unsigned long count = sizeof(args_cases) / sizeof(args_cases[0]);
	unsigned long lists = sizeof(list_cases) / sizeof(list_cases[0]);
	unsigned long counts = sizeof(count_cases) / sizeof(count_cases[0]);
	unsigned long nvmes = sizeof(nvme_cases) / sizeof(nvme_cases[0]);
	unsigned long raws = sizeof(raw_cases) / sizeof(raw_cases[0]);
	unsigned long ends = sizeof(end_cases) / sizeof(end_cases[0]);
	unsigned long remaps = sizeof(remap_cases) / sizeof(remap_cases[0]);
	unsigned long restarts = sizeof(restart_cases) /
				 sizeof(restart_cases[0]);
	unsigned long scripts = sizeof(steps_cases) / sizeof(steps_cases[0]);
	unsigned long generated = sizeof(generated_cases) /
				  sizeof(generated_cases[0]);
	static struct mvp_io io;
	static struct mvp_remap remap;
	static struct mvp_restart rs;
	static struct text out, arg, script;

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
	for (index = 0; index < ends; ++index) {
		const struct end_case *test = &end_cases[index];
		int got = mvp_io_args(test->argc, test->argv, &io);

		if (got != test->expected ||
		    (got == VALID && io.end != test->end)) {
			printf("BE_MVP_IO_ARGS_TEST: FAIL be.end %s: got %d, "
			       "expected %d\n", test->name, got, test->expected);
			++failures;
		}
	}
	for (index = 0; index < counts; ++index) {
		const struct count_case *test = &count_cases[index];

		if (mvp_io_args(test->argc, test->argv, &io) != VALID ||
		    !same_counts(&io, test)) {
			printf("BE_MVP_IO_ARGS_TEST: FAIL counts %s\n",
			       test->name);
			++failures;
		}
	}
	for (index = 0; index < lists; ++index) {
		const struct list_case *test = &list_cases[index];
		int got;

		io.count[test->list] = 0;
		got = mvp_io_list(test->text, test->list, &io);
		if (got != test->expected ||
		    (got == 1 && !same_items(&io, test))) {
			printf("BE_MVP_IO_ARGS_TEST: FAIL list %s: got %d, "
			       "expected %d\n", test->name, got, test->expected);
			++failures;
		}
	}
	for (index = 0; index < nvmes; ++index) {
		const struct nvme_case *test = &nvme_cases[index];
		int got;

		io.count[NVME] = 0;
		got = mvp_io_list(test->text, NVME, &io);
		if (got != test->expected ||
		    (got == 1 && !same_nvme(&io, test))) {
			printf("BE_MVP_IO_ARGS_TEST: FAIL be.nvme %s: got %d, "
			       "expected %d\n", test->name, got, test->expected);
			++failures;
		}
	}
	for (index = 0; index < raws; ++index) {
		const struct raw_case *test = &raw_cases[index];
		int got = mvp_io_raw(test->text, &io);

		if (got != test->expected ||
		    (got == 1 && (io.raw[0] != test->raw[0] ||
				  io.raw[1] != test->raw[1] ||
				  io.raw[2] != test->raw[2] ||
				  io.raw[3] != test->raw[3]))) {
			printf("BE_MVP_IO_ARGS_TEST: FAIL be.raw %s: got %d, "
			       "expected %d\n", test->name, got, test->expected);
			++failures;
		}
	}
	if (mvp_io_nvme_name(MVP_IO_NVME_OPS)[0] != '?' ||
	    mvp_io_script_name(MVP_IO_SCRIPTS)[0] != '?' ||
	    mvp_io_attack_name(-1)[0] != '?' ||
	    mvp_io_access_name(MVP_IO_ACCESS_OPS)[0] != '?' ||
	    mvp_io_file_name(-1)[0] != '?') {
		printf("BE_MVP_IO_ARGS_TEST: FAIL names out of range\n");
		++failures;
	}
	for (index = 0; index < remaps; ++index) {
		const struct remap_case *test = &remap_cases[index];
		int role = mvp_remap_role(test->argc, test->argv);
		int got;

		remap = remap_other;
		got = mvp_remap_args(test->argc, test->argv, &remap);
		if (role != test->role || got != test->expected ||
		    !same_remap(&remap, &test->want)) {
			printf("BE_MVP_IO_ARGS_TEST: FAIL remap %s: role %d, got "
			       "%d, expected %d and %d\n", test->name, role, got,
			       test->role, test->expected);
			++failures;
		}
	}
	remap = remap_other;
	if (mvp_remap_role(2, 0) != NO_ROLE ||
	    mvp_remap_args(2, 0, &remap) != BAD ||
	    !same_remap(&remap, &remap_none)) {
		printf("BE_MVP_IO_ARGS_TEST: FAIL remap null argv\n");
		++failures;
	}
	for (index = 0; index < restarts; ++index) {
		const struct restart_case *test = &restart_cases[index];
		int role = mvp_restart_role(test->argc, test->argv);
		int got;

		memset(&rs, 0xa5, sizeof(rs));
		got = mvp_restart_args(test->argc, test->argv, &rs);
		if (role != test->role || got != test->expected ||
		    !same_restart(&rs, 1, test->want, &out)) {
			printf("BE_MVP_IO_ARGS_TEST: FAIL restart %s: role %d, "
			       "got %d, expected %d and %d: %s\n", test->name,
			       role, got, test->role, test->expected,
			       render(&rs, 1, &out));
			++failures;
		}
	}
	for (index = 0; index < scripts; ++index) {
		const struct steps_case *test = &steps_cases[index];
		int got = restart_steps(test->role, test->text, &arg, &rs);

		if (got != (test->want != 0 ? RV : RM) ||
		    !same_restart(&rs, 0, test->want, &out) ||
		    (got == RV && (rs.role != test->role ||
				   strcmp(rs.text, test->text) != 0))) {
			printf("BE_MVP_IO_ARGS_TEST: FAIL be.steps %s: got %d: "
			       "%s\n", test->name, got, render(&rs, 0, &out));
			++failures;
		}
	}
	for (index = 0; index < generated; ++index) {
		const struct generated_case *test = &generated_cases[index];
		int got = restart_steps(test->role, generate(test, &script),
					&arg, &rs);

		out.at = 0;
		out.buffer[0] = '\0';
		add(&out, "lists=%lu steps=%lu bytes=%lu", rs.lists, rs.steps,
		    rs.bytes);
		if (got != (test->want != 0 ? RV : RM) ||
		    (test->want != 0 ? strcmp(out.buffer, test->want) != 0 :
		     memcmp(&rs, &restart_none, sizeof(rs)) != 0)) {
			printf("BE_MVP_IO_ARGS_TEST: FAIL be.steps %s: got %d: "
			       "%s\n", test->name, got, out.buffer);
			++failures;
		}
	}
	memset(&rs, 0xa5, sizeof(rs));
	if (mvp_restart_role(2, 0) != NR || mvp_restart_args(2, 0, &rs) != RM ||
	    memcmp(&rs, &restart_none, sizeof(rs)) != 0) {
		printf("BE_MVP_IO_ARGS_TEST: FAIL restart null argv\n");
		++failures;
	}
	printf("BE_MVP_IO_ARGS_TEST: %s cases=%lu\n", failures ? "FAIL" : "PASS",
	       roles + count + ends + counts + lists + nvmes + raws + remaps +
	       restarts + scripts + generated + 5UL);
	return failures ? 1 : 0;
}
