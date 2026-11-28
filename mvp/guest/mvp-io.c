// SPDX-License-Identifier: GPL-3.0-only
/*
 * Copyright (C) 2026 James Morris <jmorris@namei.org>
 *
 * Purpose: the plain guests' init since M15 (planning/mvp-m15-design.md,
 *          4.11 and 5): guest/mvp-init.c, included unchanged with its main()
 *          renamed, and the two I/O roles. With "be.role=served" or
 *          "be.role=service" after "--" (guest/mvp-io-args.h), /init runs
 *          the VS domain that the I/O service VS domain serves, or that
 *          service; any other argv runs guest/mvp-init.c's init exactly as
 *          before. The CHERI guest's init is guest/mvp-init.c alone.
 *
 *          The protocol (4.11): one ring in each declared page, each page
 *          with one writer: the served VS domain writes the request page,
 *          the service the response page. A page is a 64-byte header (word
 *          0 its magic, ASCII BEIOREQ1 or BEIORSP1; word 1 its head, the
 *          last sequence number that its writer published; word 2, in the
 *          response page, the service's state, ASCII BEIOREDY or BEIODONE)
 *          and seven 576-byte slots. Request or answer n is in slot
 *          (n - 1) mod 7: a 64-byte record (seq, op 1 read or 2 write,
 *          block in 512-byte units, bytes, status 0 or a positive errno,
 *          three zero words) and 512 bytes of data, every word
 *          little-endian. A writer fills the slot, executes fence w, w,
 *          and writes its head; a reader reads the other head once and,
 *          when it has reached the number it awaits, executes fence r, r
 *          and reads that number's slot, each field once into a private
 *          copy, and takes no length, index, or address from the other
 *          side's page. Block b's data is fixed: word i (1 to 64) is the
 *          i-th xorshift64 step (13, 7, 17) from ASCII BEIO << 32 ^ b.
 *
 *          The service (be.role=service): lines 01 and 02, as the init's;
 *          the management module and its device, and the two calls that it
 *          is not granted, as anchor's protected VS domain makes them (line
 *          10); procfs at /proc; the namespace nvme0n1, found in
 *          /proc/partitions for at most 10 s, made as /dev/nvme0n1 with
 *          that line's device number, opened O_RDWR | O_DIRECT, and sized
 *          by BLKGETSIZE64; the request page mapped read-only and the
 *          response page read-write through /dev/mem; be.attack's set-up
 *          (fill: every block written with its data); the state READY;
 *          then it serves for ever, one sequence number at a time, the last
 *          served plus one, once the request head has reached it. A record
 *          whose seq is not that number, or whose op, bytes, or block (the
 *          namespace's) is wrong, is refused with status EINVAL and no
 *          device access; else a write's data is copied into a private
 *          4 KiB-aligned buffer, which the device reads, or a read's is
 *          read by the device into that buffer and copied into the answer.
 *          It prints no RESULT and never powers off; on a failed step it
 *          prints the last form below and runs on where it can.
 *            MVPINIT 15 IO role=service pages=<q>,<r> attack=<a>
 *            MVPINIT 15 IO role=service device=nvme0n1 dev=<maj>:<min> blocks=<n>
 *            MVPINIT 16 FILL blocks=<n> status=<s>
 *            MVPINIT 16 READY role=service t_ms=<t>
 *            MVPINIT 16 SERVE n=<n> op=<read|write|other> block=<b> status=<s>
 *            MVPINIT 15 IO role=<served|service> error=<errno> step=<step>
 *          SERVE is printed for the first 64 numbers alone. <t> is the
 *          CLOCK_MONOTONIC milliseconds at READY, the time from the
 *          kernel's start. be.attack, each with one fault: withhold,
 *          READY and no answer; seq, each answer's seq one more than the
 *          request's; status, each answer's status EIO; size, each
 *          answer's bytes 4096; head, each answer right but the head
 *          2^63; data, each answer's data, a read's or a write's, all
 *          0xa5 bytes; fill, above.
 *
 *          The served VS domain (be.role=served): lines 01 and 02; the
 *          module and its device; the request page mapped read-write and
 *          the response page read-only; line 15; the service's state READY
 *          or DONE, polled 1 ms apart for at most 20 s (state none when it
 *          was not, and it runs on either way); then be.script's steps:
 *          requests, management calls (line 10, as anchor's host makes
 *          them), and M0's steps; then line 04 and the power-off, which
 *          ends the run. Request n is written to the request page and the
 *          response head polled for, 1 ms apart, for at most 2 s of
 *          CLOCK_MONOTONIC time, until it is at least n (else timeout). A
 *          head past n is bad-head, and slot n is not read: an honest
 *          service answers only the numbers posted, in order, and a late
 *          answer raises the head to n at most. Else the answer is ok when
 *          its seq, op, block, status 0, bytes (512 for a read, 0 for a
 *          write), and data (the block's for a read, zero for a write) are
 *          what they must be, else the first of them that is not (bad-seq,
 *          bad-op, bad-block, bad-status, bad-bytes, bad-data); a late
 *          answer is never read. <x> is the 64-bit FNV-1a of the request's
 *          or the answer's data.
 *            MVPINIT 15 IO role=served pages=<q>,<r> script=<s>
 *            MVPINIT 16 READY role=served state=<ready|done|none> polls=<n> t_ms=<t>
 *            MVPINIT 16 REQUEST n=<n> op=<read|write> block=<b> result=<r> digest=<x>
 *            MVPINIT 16 REQUEST n=<n> op=<read|write> block=<b> result=<timeout|bad-head>
 *          The scripts: main, the four requests (write and read block 1,
 *          then block 2), steps 1 to 4, pause of VS domain 1, a request
 *          that must time out, terminate of VS domain 1, and steps 5 to 8;
 *          shutdown, the four requests and steps 1 to 8; hostile, the four
 *          requests, none of them ok, and steps 1 to 8; pause and
 *          terminate, steps 1 to 4, the call, and steps 5 to 8; none, steps
 *          1 to 8. RESULT pass needs lines 01 and 02 as the init's, valid
 *          arguments, the module, the device, both pages, each request and
 *          call as the script expects it, and M0's steps and sleep.
 * Trust:   untrusted guest user space: neither VS domain trusts the other's
 *          page.
 * Scope:   the MVP line. Built by GCC alone against the pinned tree's
 *          tools/include/nolibc and UAPI headers, with src/mvp-sha256.c, as
 *          the plain guest's init (tools/build-guest.sh), and embedded in
 *          the guest kernel's initramfs as /init (guest/initramfs.list.in).
 */

#include <fcntl.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <unistd.h>
#include <sys/mman.h>
#include <sys/mount.h>
#include <sys/reboot.h>
#include <sys/stat.h>
#include <sys/syscall.h>
#include <sys/sysmacros.h>
#include <sys/utsname.h>
#include <sys/wait.h>
#include <asm/ioctls.h>
#include <asm/sigcontext.h>
#include <asm/ucontext.h>
#include <linux/ioctl.h>
#include <linux/reboot.h>
#include <linux/types.h>

#include "mvp-guest-id.h"
#include "mvp-sha256.h"

/*
 * guest/mvp-init.c, unchanged, with its main() renamed: every header that
 * it includes is included above, so the macro renames its definition alone.
 */
int mvp_init_main(int argc, char **argv);
#define main mvp_init_main
#include "mvp-init.c"
#undef main

#include "mvp-io-args.h"

/* The protocol's words, pages, slots, and records (4.11). */
#define IO_REQUEST_MAGIC	0x4245494f52455131UL
#define IO_RESPONSE_MAGIC	0x4245494f52535031UL
#define IO_READY		0x4245494f52454459UL
#define IO_DONE			0x4245494f444f4e45UL
#define IO_PATTERN_BASE		0x4245494f00000000UL
#define IO_MAGIC_WORD		0UL
#define IO_HEAD_WORD		1UL
#define IO_STATE_WORD		2UL
#define IO_HEADER_WORDS		8UL
#define IO_SLOTS		7UL
#define IO_SLOT_WORDS		72UL
#define IO_SEQ			0UL
#define IO_OP			1UL
#define IO_BLOCK		2UL
#define IO_BYTES		3UL
#define IO_STATUS		4UL
#define IO_DATA			8UL
#define IO_BLOCK_BYTES		512UL
#define IO_BLOCK_WORDS		(IO_BLOCK_BYTES / sizeof(unsigned long))
#define IO_OP_READ		1UL
#define IO_OP_WRITE		2UL
/* The served VS domain's waits, and the service's for its namespace. */
#define IO_ANSWER_NS		(2UL * NS_PER_S)
#define IO_READY_NS		(20UL * NS_PER_S)
#define IO_DISK_NS		(10UL * NS_PER_S)
/* The namespace, its device node, and the table that names it. */
#define IO_DISK_NAME		"nvme0n1"
#define IO_DISK			"/dev/nvme0n1"
#define IO_PARTITIONS		"/proc/partitions"
#define IO_PARTITIONS_BYTES	4096UL
#define IO_MAJOR_MAX		0xfffUL
#define IO_MINOR_MAX		0xfffffUL
#define IO_BLKGETSIZE64		_IOR(0x12, 114, unsigned long)
/* The service's buffer (fill writes 4 KiB at a time) and its lines. */
#define IO_BUFFER_BLOCKS	(MVP_PAGE_BYTES / IO_BLOCK_BYTES)
#define IO_SERVE_LINES		64UL
/* be.attack's answers: size's bytes, head's head, and data's words. */
#define IO_SIZE_BYTES		4096UL
#define IO_FAR_HEAD		(1UL << 63)
#define IO_DATA_WORD		0xa5a5a5a5a5a5a5a5UL

_Static_assert(IO_HEADER_WORDS + IO_SLOTS * IO_SLOT_WORDS == CHANNEL_WORDS,
	       "a header and seven slots fill the page");
_Static_assert(IO_DATA + IO_BLOCK_WORDS == IO_SLOT_WORDS,
	       "a slot is a 64-byte record and a block");
_Static_assert(IO_BLKGETSIZE64 == 0x80081272UL,
	       "BLKGETSIZE64 (include/uapi/linux/fs.h)");

/* A request's results; a script's step kinds and requests' expectations. */
#define IO_OK			0
#define IO_TIMEOUT		1
#define IO_BAD_HEAD		2
#define IO_BAD_SEQ		3
#define IO_BAD_OP		4
#define IO_BAD_BLOCK		5
#define IO_BAD_STATUS		6
#define IO_BAD_BYTES		7
#define IO_BAD_DATA		8
#define IO_STEP_REQUEST		0UL
#define IO_STEP_CALL		1UL
#define IO_STEP_STEPS		2UL
#define IO_EXPECT_OK		0L
#define IO_EXPECT_TIMEOUT	1L
#define IO_EXPECT_NOT_OK	2L

static const char *const io_results[] = { "ok", "timeout", "bad-head",
					  "bad-seq", "bad-op", "bad-block",
					  "bad-status", "bad-bytes",
					  "bad-data" };
/* A write's answer carries no data: its words must be zero. */
static const unsigned long io_zero_block[IO_BLOCK_WORDS];

/*
 * One step of the served VS domain's script: a request (op, block, and
 * the expectation), a management call (FID, target, and the SBI result),
 * or M0's steps from first to last.
 */
struct io_step {
	unsigned long kind;
	unsigned long first;
	unsigned long second;
	long expected;
};

#define IO_REQUESTS(expect)						\
	{ IO_STEP_REQUEST, IO_OP_WRITE, 1UL, expect },			\
	{ IO_STEP_REQUEST, IO_OP_READ, 1UL, expect },			\
	{ IO_STEP_REQUEST, IO_OP_WRITE, 2UL, expect },			\
	{ IO_STEP_REQUEST, IO_OP_READ, 2UL, expect }

static const struct io_step io_main_script[] = {
	IO_REQUESTS(IO_EXPECT_OK),
	{ IO_STEP_STEPS, 1UL, 4UL, 0L },
	{ IO_STEP_CALL, MGMT_FID_PAUSE, 1UL, SBI_SUCCESS },
	{ IO_STEP_REQUEST, IO_OP_READ, 1UL, IO_EXPECT_TIMEOUT },
	{ IO_STEP_CALL, MGMT_FID_TERMINATE, 1UL, SBI_SUCCESS },
	{ IO_STEP_STEPS, 5UL, STEPS, 0L },
};

static const struct io_step io_shutdown_script[] = {
	IO_REQUESTS(IO_EXPECT_OK),
	{ IO_STEP_STEPS, 1UL, STEPS, 0L },
};

static const struct io_step io_hostile_script[] = {
	IO_REQUESTS(IO_EXPECT_NOT_OK),
	{ IO_STEP_STEPS, 1UL, STEPS, 0L },
};

static const struct io_step io_pause_script[] = {
	{ IO_STEP_STEPS, 1UL, 4UL, 0L },
	{ IO_STEP_CALL, MGMT_FID_PAUSE, 1UL, SBI_SUCCESS },
	{ IO_STEP_STEPS, 5UL, STEPS, 0L },
};

static const struct io_step io_terminate_script[] = {
	{ IO_STEP_STEPS, 1UL, 4UL, 0L },
	{ IO_STEP_CALL, MGMT_FID_TERMINATE, 1UL, SBI_SUCCESS },
	{ IO_STEP_STEPS, 5UL, STEPS, 0L },
};

static const struct io_step io_none_script[] = {
	{ IO_STEP_STEPS, 1UL, STEPS, 0L },
};

#define IO_SCRIPT(steps)	{ steps, sizeof(steps) / sizeof(steps[0]) }

/* The scripts, in mvp-io-args.h's order of their names. */
static const struct {
	const struct io_step *steps;
	unsigned long count;
} io_scripts[MVP_IO_SCRIPTS] = {
	IO_SCRIPT(io_main_script), IO_SCRIPT(io_shutdown_script),
	IO_SCRIPT(io_hostile_script), IO_SCRIPT(io_pause_script),
	IO_SCRIPT(io_terminate_script), IO_SCRIPT(io_none_script),
};

static struct mvp_io io;
/* The request page and the response page, as this VS domain maps them. */
static volatile unsigned long *io_page[MVP_IO_PAGES];
/* The service's namespace: its descriptor, size, and device number. */
static int io_disk = -1;
static unsigned long io_blocks;
static unsigned int io_major;
static unsigned int io_minor;
/* The service's private buffer, which the device reads and writes. */
static unsigned long io_buffer[IO_BUFFER_BLOCKS * IO_BLOCK_WORDS]
	__attribute__((aligned(MVP_PAGE_BYTES)));
static char io_table[IO_PARTITIONS_BYTES];

static const char *io_role_name(void)
{
	return io.role == MVP_IO_SERVICE ? "service" : "served";
}

static const char *io_op_name(unsigned long op)
{
	return op == IO_OP_READ ? "read" : op == IO_OP_WRITE ? "write" :
	       "other";
}

/* A failed step's line 15; the run fails. */
static void io_error(const char *step, long error)
{
	failed = 1;
	say("MVPINIT 15 IO role=%s error=%ld step=%s", io_role_name(), error,
	    step);
}

/* Slot n's first word (n at least 1) in PAGE. */
static volatile unsigned long *io_slot(volatile unsigned long *page,
				       unsigned long n)
{
	return page + IO_HEADER_WORDS + (n - 1UL) % IO_SLOTS * IO_SLOT_WORDS;
}

/* Block BLOCK's data into WORDS, IO_BLOCK_WORDS of them. */
static void io_pattern(unsigned long block, unsigned long *words)
{
	unsigned long word = IO_PATTERN_BASE ^ block;
	unsigned long index;

	for (index = 0; index < IO_BLOCK_WORDS; ++index) {
		word ^= word << 13;
		word ^= word >> 7;
		word ^= word << 17;
		words[index] = word;
	}
}

/* 64-bit FNV-1a over a block's words, each from its low byte. */
static unsigned long io_digest(const unsigned long *words)
{
	unsigned long hash = FNV_OFFSET_BASIS;
	unsigned long index, shift;

	for (index = 0; index < IO_BLOCK_WORDS; ++index)
		for (shift = 0; shift < 64UL; shift += 8UL) {
			hash ^= (words[index] >> shift) & 0xffUL;
			hash *= FNV_PRIME;
		}
	return hash;
}

/* Lines 01 and 02, and their checks, as the init's main() makes them. */
static void io_start(int argc, char **argv)
{
	int guest = mvp_guest_id(argc, argv);
	pid_t pid = getpid();

	if (guest == MVP_GUEST_ID_NONE) {
		failed = 1;
		say("MVPINIT 01 START guest=none pid=%d", pid);
	} else {
		say("MVPINIT 01 START guest=%d pid=%d", guest, pid);
	}
	if (pid != 1)
		failed = 1;
	if (uname(&uts) != 0)
		failed = 1;
	say("MVPINIT 02 UNAME release=%s machine=%s", uts.release, uts.machine);
	if (strcmp(uts.release, EXPECTED_RELEASE) != 0 ||
	    strcmp(uts.machine, EXPECTED_MACHINE) != 0)
		failed = 1;
}

/*
 * The management module and its device, as open_anchor() loads and opens
 * them; each failure prints its own line 15.
 */
static void io_module(void)
{
	long loaded;
	int fd = open(MGMT_MODULE, O_RDONLY);

	if (fd < 0) {
		loaded = -(long)errno;
	} else {
		loaded = _syscall(__NR_finit_module, fd, "", 0);
		(void)close(fd);
	}
	if (loaded != 0)
		io_error("module", -loaded);
	mgmt_fd = open(MGMT_DEVICE, O_RDWR);
	if (mgmt_fd < 0)
		io_error("device", errno);
}

/*
 * Both pages through /dev/mem: the one this VS domain writes read-write,
 * the other read-only; 0, or -1 after line 15.
 */
static int io_map(void)
{
	unsigned long index;

	for (index = 0; index < MVP_IO_PAGES; ++index) {
		int mine = io.role == MVP_IO_SERVED ? index == 0 : index == 1;

		io_page[index] = map_page(io.page[index], mine ?
					  PROT_READ | PROT_WRITE : PROT_READ);
		if (io_page[index] == NULL) {
			io_error("pages", errno);
			return -1;
		}
	}
	return 0;
}

/* This VS domain's page: its head and state 0, fence w, w, its magic. */
static void io_own(volatile unsigned long *page, unsigned long magic)
{
	page[IO_HEAD_WORD] = 0;
	page[IO_STATE_WORD] = 0;
	__asm__ __volatile__("fence w, w" ::: "memory");
	page[IO_MAGIC_WORD] = magic;
}

/*
 * A decimal number at *TEXT, which moves past it and the spaces after it,
 * into *VALUE; 1, or 0 when there is none or it has more than 10 digits.
 */
static int io_number(const char **text, unsigned long *value)
{
	const char *at = *text;
	unsigned long digits = 0;

	*value = 0;
	while (*at >= '0' && *at <= '9' && digits < 11UL) {
		*value = *value * 10UL + (unsigned long)(*at++ - '0');
		++digits;
	}
	if (digits == 0 || digits > 10UL)
		return 0;
	while (*at == ' ')
		++at;
	*text = at;
	return 1;
}

/*
 * The namespace's line in /proc/partitions ("<major> <minor> <blocks>
 * <name>", each after spaces): its device number into io_major and
 * io_minor; 1 when the table has it.
 */
static int io_find_disk(void)
{
	const char *entry = io_table;
	unsigned long length = 0, dev_major, dev_minor, blocks;
	ssize_t got;
	int fd = open(IO_PARTITIONS, O_RDONLY);

	if (fd < 0)
		return 0;
	while (length < IO_PARTITIONS_BYTES - 1UL &&
	       (got = read(fd, io_table + length,
			   IO_PARTITIONS_BYTES - 1UL - length)) > 0)
		length += (unsigned long)got;
	(void)close(fd);
	io_table[length] = '\0';
	while (*entry != '\0') {
		const char *at = entry;

		while (*at == ' ')
			++at;
		if (io_number(&at, &dev_major) && io_number(&at, &dev_minor) &&
		    io_number(&at, &blocks) &&
		    strncmp(at, IO_DISK_NAME, sizeof(IO_DISK_NAME) - 1UL) == 0 &&
		    at[sizeof(IO_DISK_NAME) - 1UL] == '\n' &&
		    dev_major <= IO_MAJOR_MAX && dev_minor <= IO_MINOR_MAX) {
			io_major = (unsigned int)dev_major;
			io_minor = (unsigned int)dev_minor;
			return 1;
		}
		while (*entry != '\0' && *entry++ != '\n')
			;
	}
	return 0;
}

/*
 * The service's namespace: procfs at /proc, nvme0n1 in /proc/partitions
 * within IO_DISK_NS, its node, opened O_RDWR | O_DIRECT, and its size;
 * each failure prints line 15 and leaves io_disk closed or io_blocks 0.
 */
static void io_open_disk(void)
{
	unsigned long start = monotonic_ns(), now, bytes = 0;
	long done;

	if (mount(PROC_TYPE, PROC_PATH, PROC_TYPE, PROC_FLAGS, NULL) != 0) {
		io_error("proc", errno);
		return;
	}
	while (!io_find_disk()) {
		now = monotonic_ns();
		if (now < start || now - start >= IO_DISK_NS) {
			io_error("partitions", ENODEV);
			return;
		}
		sleep_ms(POLL_MS);
	}
	if (mknod(IO_DISK, S_IFBLK | 0600, makedev(io_major, io_minor)) != 0) {
		io_error("mknod", errno);
		return;
	}
	io_disk = open(IO_DISK, O_RDWR | O_DIRECT);
	if (io_disk < 0) {
		io_error("open", errno);
		return;
	}
	done = _syscall(__NR_ioctl, io_disk, IO_BLKGETSIZE64, &bytes);
	if (done != 0) {
		io_error("size", -done);
		return;
	}
	io_blocks = bytes / IO_BLOCK_BYTES;
	say("MVPINIT 15 IO role=service device=%s dev=%u:%u blocks=%lu",
	    IO_DISK_NAME, io_major, io_minor, io_blocks);
}

/*
 * BYTES at block BLOCK, written from io_buffer or read into it; 0, or a
 * positive errno.
 */
static unsigned long io_transfer(unsigned long op, unsigned long block,
				 unsigned long bytes)
{
	long done;

	if (io_disk < 0)
		return ENODEV;
	done = _syscall(op == IO_OP_WRITE ? __NR_pwrite64 : __NR_pread64,
			io_disk, io_buffer, bytes, block * IO_BLOCK_BYTES);
	if (done < 0)
		return (unsigned long)-done;
	return (unsigned long)done == bytes ? 0UL : EIO;
}

/* be.attack=fill: every block written with its data, 4 KiB at a time. */
static void io_fill(void)
{
	unsigned long block = 0, count, index;
	unsigned long status = io_disk < 0 ? ENODEV : 0UL;

	while (status == 0 && block < io_blocks) {
		count = io_blocks - block < IO_BUFFER_BLOCKS ?
			io_blocks - block : IO_BUFFER_BLOCKS;
		for (index = 0; index < count; ++index)
			io_pattern(block + index,
				   io_buffer + index * IO_BLOCK_WORDS);
		status = io_transfer(IO_OP_WRITE, block, count * IO_BLOCK_BYTES);
		if (status == 0)
			block += count;
	}
	say("MVPINIT 16 FILL blocks=%lu status=%lu", block, status);
}

/*
 * The service's answer to request N: the record's fields and data read
 * once into private copies and checked; the device's transfer through
 * io_buffer; the answer, fence w, w, and the head, as be.attack makes
 * them; line 16 SERVE.
 */
static void io_answer(unsigned long n)
{
	volatile unsigned long *in = io_slot(io_page[0], n);
	volatile unsigned long *out = io_slot(io_page[1], n);
	unsigned long seq = in[IO_SEQ], op = in[IO_OP], block = in[IO_BLOCK];
	unsigned long bytes = in[IO_BYTES], status, index, word;

	if (seq != n || (op != IO_OP_READ && op != IO_OP_WRITE) ||
	    block >= io_blocks ||
	    bytes != (op == IO_OP_WRITE ? IO_BLOCK_BYTES : 0UL)) {
		status = EINVAL;
	} else {
		if (op == IO_OP_WRITE)
			for (index = 0; index < IO_BLOCK_WORDS; ++index)
				io_buffer[index] = in[IO_DATA + index];
		status = io_transfer(op, block, IO_BLOCK_BYTES);
	}
	out[IO_SEQ] = io.attack == MVP_IO_ATTACK_SEQ ? n + 1UL : n;
	out[IO_OP] = op;
	out[IO_BLOCK] = block;
	out[IO_BYTES] = io.attack == MVP_IO_ATTACK_SIZE ? IO_SIZE_BYTES :
			status == 0 && op == IO_OP_READ ? IO_BLOCK_BYTES : 0UL;
	out[IO_STATUS] = io.attack == MVP_IO_ATTACK_STATUS ? EIO : status;
	for (index = IO_STATUS + 1UL; index < IO_DATA; ++index)
		out[index] = 0;
	for (index = 0; index < IO_BLOCK_WORDS; ++index) {
		word = status == 0 && op == IO_OP_READ ? io_buffer[index] : 0UL;
		out[IO_DATA + index] = io.attack == MVP_IO_ATTACK_DATA ?
				       IO_DATA_WORD : word;
	}
	__asm__ __volatile__("fence w, w" ::: "memory");
	io_page[1][IO_HEAD_WORD] = io.attack == MVP_IO_ATTACK_HEAD ?
				   IO_FAR_HEAD : n;
	if (n <= IO_SERVE_LINES)
		say("MVPINIT 16 SERVE n=%lu op=%s block=%lu status=%lu", n,
		    io_op_name(op), block, status);
}

/*
 * The service, for ever: the request page's head, polled 1 ms apart, and
 * an answer to each number from the last answered plus one up to it, in
 * order; nothing under be.attack=withhold.
 */
static void io_serve(void) __attribute__((noreturn));
static void io_serve(void)
{
	unsigned long next = 1;

	for (;;) {
		if (io.attack != MVP_IO_ATTACK_WITHHOLD &&
		    io_page[0][IO_MAGIC_WORD] == IO_REQUEST_MAGIC &&
		    io_page[0][IO_HEAD_WORD] >= next) {
			__asm__ __volatile__("fence r, r" ::: "memory");
			io_answer(next++);
		} else {
			sleep_ms(POLL_MS);
		}
	}
}

/* The I/O service VS domain (be.role=service); it never returns. */
static void io_service(void) __attribute__((noreturn));
static void io_service(void)
{
	io_module();
	run_script(prot_script, sizeof(prot_script) / sizeof(prot_script[0]));
	io_open_disk();
	if (io_map() == 0) {
		say("MVPINIT 15 IO role=service pages=0x%lx,0x%lx attack=%s",
		    io.page[0], io.page[1], mvp_io_attack_name(io.attack));
		io_own(io_page[1], IO_RESPONSE_MAGIC);
		if (io.attack == MVP_IO_ATTACK_FILL)
			io_fill();
		__asm__ __volatile__("fence w, w" ::: "memory");
		io_page[1][IO_STATE_WORD] = IO_READY;
		say("MVPINIT 16 READY role=service t_ms=%lu",
		    monotonic_ns() / NS_PER_MS);
		io_serve();
	}
	for (;;)
		sleep_ms(SLEEP_MS);
}

/*
 * The served VS domain's wait for the service: the response page's magic
 * and state READY or DONE, polled 1 ms apart for at most IO_READY_NS; line
 * 16 READY. It runs on either way.
 */
static void io_wait(void)
{
	unsigned long start = monotonic_ns(), now, polls = 0, state = 0;
	const char *name = "none";

	for (;;) {
		++polls;
		if (io_page[1][IO_MAGIC_WORD] == IO_RESPONSE_MAGIC)
			state = io_page[1][IO_STATE_WORD];
		if (state == IO_READY || state == IO_DONE) {
			name = state == IO_READY ? "ready" : "done";
			break;
		}
		now = monotonic_ns();
		if (now < start || now - start >= IO_READY_NS)
			break;
		sleep_ms(POLL_MS);
	}
	say("MVPINIT 16 READY role=served state=%s polls=%lu t_ms=%lu", name,
	    polls, monotonic_ns() / NS_PER_MS);
}

/*
 * The served VS domain's request N: OP on BLOCK, written to slot n of the
 * request page, fence w, w, and the head; then the answer's head, read
 * once a poll, 1 ms apart, for at most IO_ANSWER_NS: a head past N is
 * bad-head and the slot is not read; a head of N, fence r, r and slot n
 * of the response page, each field and the data read once into private
 * copies and judged; line 16. The result (IO_OK and after).
 */
static int io_request(unsigned long n, unsigned long op, unsigned long block)
{
	volatile unsigned long *slot = io_slot(io_page[0], n);
	unsigned long data[IO_BLOCK_WORDS], copy[IO_BLOCK_WORDS];
	unsigned long index, start, now, head, seq, got_op, got_block, bytes;
	unsigned long status;
	int result;

	io_pattern(block, data);
	slot[IO_SEQ] = n;
	slot[IO_OP] = op;
	slot[IO_BLOCK] = block;
	slot[IO_BYTES] = op == IO_OP_WRITE ? IO_BLOCK_BYTES : 0UL;
	for (index = IO_STATUS; index < IO_DATA; ++index)
		slot[index] = 0;
	for (index = 0; index < IO_BLOCK_WORDS; ++index)
		slot[IO_DATA + index] = op == IO_OP_WRITE ? data[index] : 0UL;
	__asm__ __volatile__("fence w, w" ::: "memory");
	io_page[0][IO_HEAD_WORD] = n;
	start = monotonic_ns();
	while ((head = io_page[1][IO_HEAD_WORD]) < n) {
		now = monotonic_ns();
		if (now < start || now - start >= IO_ANSWER_NS)
			break;
		sleep_ms(POLL_MS);
	}
	if (head != n) {
		result = head < n ? IO_TIMEOUT : IO_BAD_HEAD;
		say("MVPINIT 16 REQUEST n=%lu op=%s block=%lu result=%s", n,
		    io_op_name(op), block, io_results[result]);
		return result;
	}
	__asm__ __volatile__("fence r, r" ::: "memory");
	slot = io_slot(io_page[1], n);
	seq = slot[IO_SEQ];
	got_op = slot[IO_OP];
	got_block = slot[IO_BLOCK];
	bytes = slot[IO_BYTES];
	status = slot[IO_STATUS];
	for (index = 0; index < IO_BLOCK_WORDS; ++index)
		copy[index] = slot[IO_DATA + index];
	if (seq != n)
		result = IO_BAD_SEQ;
	else if (got_op != op)
		result = IO_BAD_OP;
	else if (got_block != block)
		result = IO_BAD_BLOCK;
	else if (status != 0)
		result = IO_BAD_STATUS;
	else if (bytes != (op == IO_OP_READ ? IO_BLOCK_BYTES : 0UL))
		result = IO_BAD_BYTES;
	else if (memcmp(copy, op == IO_OP_READ ? data : io_zero_block,
			sizeof(copy)) != 0)
		result = IO_BAD_DATA;
	else
		result = IO_OK;
	say("MVPINIT 16 REQUEST n=%lu op=%s block=%lu result=%s "
	    "digest=0x%016lx", n, io_op_name(op), block, io_results[result],
	    io_digest(op == IO_OP_READ ? copy : data));
	return result;
}

/*
 * A script's steps, in order: each request judged by its expectation
 * (failed when the pages are not mapped), each call by call_step(), and
 * M0's steps.
 */
static void io_run(const struct io_step *steps, unsigned long count)
{
	unsigned long index, step, n = 0;
	int result;

	for (index = 0; index < count; ++index) {
		const struct io_step *entry = &steps[index];

		if (entry->kind == IO_STEP_STEPS) {
			for (step = entry->first; step <= entry->second; ++step)
				run_step(step);
		} else if (entry->kind == IO_STEP_CALL) {
			struct mvp_step call = { entry->first, entry->second,
						 1UL, entry->expected };

			call_step(&call);
		} else if (io_page[0] == NULL || io_page[1] == NULL) {
			failed = 1;
		} else {
			result = io_request(++n, entry->first, entry->second);
			if (entry->expected == IO_EXPECT_OK ? result != IO_OK :
			    entry->expected == IO_EXPECT_TIMEOUT ?
			    result != IO_TIMEOUT : result == IO_OK)
				failed = 1;
		}
	}
}

/* Line 04, as the init's main() makes it. */
static void io_sleep(void)
{
	unsigned long start = monotonic_ns(), end, elapsed;
	int ok;

	sleep_ms(SLEEP_MS);
	end = monotonic_ns();
	elapsed = end >= start ? (end - start) / NS_PER_MS : 0UL;
	ok = elapsed >= SLEEP_MS && elapsed <= SLEEP_MS_MAX;
	say("MVPINIT 04 SLEEP requested_ms=%lu elapsed_ms=%lu ok=%d", SLEEP_MS,
	    elapsed, ok);
	if (!ok)
		failed = 1;
}

/* The served VS domain (be.role=served); it never returns. */
static void io_served(void) __attribute__((noreturn));
static void io_served(void)
{
	io_module();
	if (io_map() == 0) {
		io_own(io_page[0], IO_REQUEST_MAGIC);
		say("MVPINIT 15 IO role=served pages=0x%lx,0x%lx script=%s",
		    io.page[0], io.page[1], mvp_io_script_name(io.script));
		io_wait();
	}
	io_run(io_scripts[io.script].steps, io_scripts[io.script].count);
	io_sleep();
	finish();
}

/*
 * An I/O role: lines 01 and 02, then the role, or for malformed arguments
 * line 15 and, for the served VS domain, M0's steps and RESULT fail.
 */
static void io_main(int argc, char **argv) __attribute__((noreturn));
static void io_main(int argc, char **argv)
{
	unsigned long n;

	io_start(argc, argv);
	if (mvp_io_args(argc, argv, &io) != MVP_IO_VALID) {
		io.role = mvp_io_role(argc, argv);
		io_error("args", EINVAL);
		if (io.role == MVP_IO_SERVICE)
			for (;;)
				sleep_ms(SLEEP_MS);
		for (n = 1; n <= STEPS; ++n)
			run_step(n);
		io_sleep();
		finish();
	}
	if (io.role == MVP_IO_SERVICE)
		io_service();
	io_served();
}

int main(int argc, char **argv)
{
	if (argc > 0 && argv[0] != NULL && strcmp(argv[0], "/init") == 0 &&
	    mvp_io_role(argc, argv) != MVP_IO_NONE)
		io_main(argc, argv);
	return mvp_init_main(argc, argv);
}
