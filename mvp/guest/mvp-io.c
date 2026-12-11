// SPDX-License-Identifier: GPL-3.0-only
/*
 * Copyright (C) 2026 James Morris <jmorris@namei.org>
 *
 * Purpose: the plain guests' init since M15 (planning/mvp-m15-design.md,
 *          4.11 and 5). It holds the plain guest's main(), the two I/O
 *          roles, remap's two roles (planning/mvp-m16-design.md, 4.10),
 *          and restart's two roles (planning/mvp-m18-design.md, 4.13 and
 *          5.2), with guest/mvp-init.c, included unchanged with its main()
 *          renamed. With "be.role=served" or "be.role=service" after "--"
 *          (guest/mvp-io-args.h), /init runs the VS domain that the I/O
 *          service VS domain serves, or that service; with
 *          "be.role=remap-writer" or "be.role=remap-reader", remap's
 *          program; with "be.role=restart-host" or "be.role=restart-prot",
 *          restart's; any other argv runs guest/mvp-init.c's init exactly
 *          as before. The CHERI guest's init is guest/mvp-init.c alone.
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
 *          It prints no RESULT, and powers itself off under be.end=<n>
 *          alone: once it has written n answers, line 06 and the power-off.
 *          On a failed step it prints the last form below and runs on where
 *          it can.
 *            MVPINIT 15 IO role=service pages=<q>,<r> attack=<a>
 *            MVPINIT 15 IO role=service device=nvme0n1 dev=<maj>:<min> blocks=<n>
 *            MVPINIT 16 FILL blocks=<n> status=<s>
 *            MVPINIT 16 READY role=service t_ms=<t>
 *            MVPINIT 16 SERVE n=<n> op=<read|write|other> block=<b> status=<s>
 *            MVPINIT 06 POWER_OFF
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
 *          that must time out, terminate of VS domain 1, the actors (below),
 *          and steps 5 to 8; shutdown, the four requests, the actors, and
 *          steps 1 to 8; hostile, the four requests, none of them ok, the
 *          actors, and steps 1 to 8; pause and terminate, steps 1 to 4, the
 *          call, the actors, and steps 5 to 8; none, the actors and steps 1
 *          to 8. RESULT pass needs lines 01 and 02 as the init's, valid
 *          arguments, the module, the device, both pages, each request and
 *          call as the script expects it, each access as its list expects
 *          it, and M0's steps and sleep.
 *
 *          The actors (the design's 8; mvp-io-args.h's test arguments), in
 *          one forked child with the init's handler (the kernel prints
 *          "unhandled signal" for pid 1), the service's after its line 15
 *          and before READY, the served VS domain's at its script's place:
 *          be.cfg's writes, each through /proc/bus/pci/0000:00/<dd>.<f>
 *          (the kernel's configuration accessors) and read back there;
 *          be.act's and be.land's accesses, each one labelled 4-byte
 *          instruction at the /dev/mem mapping of its GPA (read-write for a
 *          store), denied when the handler saw exactly one SIGSEGV,
 *          SEGV_ACCERR, at the label, landed when no signal came, unmapped,
 *          or other; then be.file's items: store, the identity's count of
 *          bytes in a pipe and FIONREAD at the page (the kernel's
 *          put_user(): one VS-mode store of the identity), kload, FIONBIO
 *          at it (get_user(): one VS-mode load), uload, one VU-mode lw, as
 *          an access. <v> is the value stored, or loaded (0 when denied); a
 *          file item's <r> is the ioctl's result, 0 or a negative errno,
 *          uload's outcome, unmapped, or no-pipe.
 *            MVPINIT 18 CONFIG dev=<dd.f> offset=<o> width=<w> value=<v> read=<x>
 *            MVPINIT 18 CONFIG dev=<dd.f> offset=<o> width=<w> value=<v> error=<errno> step=<open|write|read>
 *            MVPINIT 17 ACCESS n=<i> op=<ld|lw|sd|sw> gpa=<g> value=<v> expect=<deny|land> signo=<s> code=<c> outcome=<o>
 *            MVPINIT 19 FILE op=<store|kload|uload> gpa=<g> id=<i> result=<r>
 *
 *          The raw form (be.raw and be.nvme; the design's 8.6) is the
 *          service's in a tree with no PCI host, so that the kernel never
 *          touches the function: procfs is not mounted, no namespace is
 *          opened, and no request is served. After the actors, the program
 *          drives the controller itself through /dev/mem: BAR0 at be.raw's
 *          GPA, never read from configuration space, and the area's pages
 *          for its queues. CAP is checked (doorbells 4 bytes apart, as
 *          the emulated function's are), the controller disabled, the
 *          area zeroed but its last page, the canary page (0xa5 bytes), two
 *          4-entry admin queues set, and the controller enabled, each wait
 *          bounded by CAP.TO. Then each action runs on a queue pair of its
 *          own, each completion polled for at most 2 s: rd and wr, one Read
 *          or Write (PRP2 the next page when the data cross into it);
 *          touch, a Write then a Read of one page through its block; msi,
 *          its MSI-X entry set and unmasked, then count Flushes on a
 *          completion queue of that vector; ids, for each identity, vector
 *          1's entry set to it and one Flush; flood, count one-block Reads
 *          at its GPA, through any status but a timeout; alt, count
 *          rounds, each one Read of its blocks from lba-a to lba-b with
 *          every 4 KiB of its data at its GPA (a PRP list on the next
 *          page), and, while it is in flight, one test write through the
 *          management module (BE_MGMT_IOC_WRITE), one SBI DBCN write of a
 *          block's bytes from that GPA, of which the monitor takes what it
 *          takes;
 *          hold, Set Features (the asynchronous event configuration, every
 *          SMART critical warning on), then four Asynchronous Event
 *          Requests on the admin queue (three, 100 ms, the fourth), which
 *          hold its request slots, then an Identify into the canary page
 *          and a Format, queued behind them and not reaped; vecs, for each
 *          vector v from 0 to 64 in turn, the action's pair made with v's
 *          completion queue (deleted and made again for each v after 0),
 *          v's entry set to its address with data v + 1 and unmasked, one
 *          Flush, and the entry masked again: vector 0, the admin queue's
 *          too, sends at its unmask the admin queue's pending completion as
 *          well. Then the state DONE, and the program idles, or, under
 *          be.end, writes line 06 and powers off; an action with no end (an
 *          msi or a flood of count 0) prints its line with status endless
 *          and writes DONE first. done counts the commands that ended with
 *          status 0 (hold's Set Features); status is the first other status
 *          (a queue pair's creation's or deletion's among them), which ends
 *          the action, but in a flood, which a timeout alone ends; init's
 *          is ok or the step that failed. alt's done counts its Reads (one
 *          for each round that passes), and it prints a second line: the
 *          bytes that the monitor took in all, the first errno of an
 *          ioctl, and the first SBI error (0 for none).
 *            MVPINIT 20 NVME op=init cap=<c> csts=<x> status=<ok|unmapped|bad-cap|disable|enable>
 *            MVPINIT 20 NVME op=<o> n=<i> done=<d> status=<0x<code>|timeout|endless|held>
 *            MVPINIT 20 NVME op=alt n=<i> bytes=<b> errno=<e> sbi=<s>
 *            MVPINIT 16 DONE role=service t_ms=<t>
 *
 *          remap's roles (planning/mvp-m16-design.md, 4.10; be.page,
 *          be.pace, be.changes, and be.limit by guest/mvp-io-args.h's
 *          rule): lines 01 and 02, as the init's; line args; then a forked
 *          child (the kernel prints "unhandled signal" for pid 1;
 *          planning/mvp-m1-plan.md, M1-A) maps be.page's page through
 *          /dev/mem, read-write for the writer and read-only for the
 *          reader, installs the init's handler, prints line map, and makes
 *          rounds r = 1, 2, ...: each a load of the page's first word and,
 *          for the writer, a store of r to it after the load, each one
 *          labelled 4-byte instruction (the init's ld, the I/O roles' sd),
 *          refused when the handler saw exactly one SIGSEGV, SEGV_ACCERR,
 *          at the label. A round with a refused access is followed by
 *          be.pace ms (none for 0), any other round by none. The child
 *          prints each kind's result at round 1 and at each change of
 *          regime (the first 40 changes), and each change of value seen
 *          (the first 8): a load's value that differs from what the last
 *          successful access left there (a load's value, or the writer's
 *          own store). It ends 100 ms after the round of its
 *          be.changes-th change (how=changes, status 0), or at be.limit
 *          seconds of CLOCK_MONOTONIC (how=limit, status 1). A fault
 *          that the handler stepped over and that is not a refused access
 *          (another code or address) ends it with line fault (status 2);
 *          any other fault ends it by its signal, the handler having
 *          restored the default action; and a failed clock read or sleep
 *          makes its status 2. The init
 *          then prints line error for a status other than 0, RESULT (pass
 *          when every step worked and the child ended by its changes), and
 *          line 06, and powers off. Addresses and the echoed arguments are
 *          0x-hex, every other number decimal: stored is the last value
 *          stored (r for an ok store; none before any), seen the count of
 *          changes of value seen, changes the changes of regime after round
 *          1, since the round of the last successful access before, and
 *          <t> the CLOCK_MONOTONIC milliseconds; error is the errno, or for
 *          child the status, or 128 and the signal.
 *            MVPINIT 21 REMAP args role=<remap-writer|remap-reader> page=<a> pace=<a> changes=<a> limit=<a>
 *            MVPINIT 21 REMAP map va=<a> load_pc=<a> store_pc=<a|none>
 *            MVPINIT 21 REMAP load r=<r> ok value=<v> seen=<k> t_ms=<t>
 *            MVPINIT 21 REMAP load r=<r> refused seen=<k> t_ms=<t>
 *            MVPINIT 21 REMAP store r=<r> ok stored=<r> seen=<k> t_ms=<t>
 *            MVPINIT 21 REMAP store r=<r> refused stored=<v|none> seen=<k> t_ms=<t>
 *            MVPINIT 21 REMAP value k=<k> r=<r> since=<r> now=<v> was=<v> t_ms=<t>
 *            MVPINIT 21 REMAP end how=<changes|limit> r=<r> changes=<n> seen=<k> stored=<v|none> t_ms=<t>
 *            MVPINIT 21 REMAP fault r=<r> kind=<load|store> signo=<s> code=<c> addr=<a> pc=<a>
 *            MVPINIT 21 REMAP error step=<args|map|handler|fork|wait|child> error=<e>
 *
 *          restart's roles (planning/mvp-m18-design.md, 4.13 and 5.2;
 *          be.pages, be.deny, and be.steps by guest/mvp-io-args.h's rule):
 *          VS domain 0 (restart-host) writes the stage word, and VS domain
 *          1 (restart-prot), in each of its runs, reads it and runs that
 *          stage's list. Each protocol word is one aligned 64-bit store, an
 *          ASCII tag in its high 32 bits: STAGE(s), BEST, in request word
 *          0; ACK(s), BEAK, in response word 0, which VS domain 1 writes at
 *          its run's start and after each sync; INTENT(k, s), BEIN with
 *          k << 8 | s, in response word 1; and the canaries, each its tag
 *          and its index: BERQ and BERS in the other words of each
 *          VS domain's own page (K), BECN in the memory that M's child
 *          maps. A writer stores its data, executes fence w, w, and stores
 *          the word; a reader polls the word 1 ms apart, for at most 10 s
 *          of CLOCK_MONOTONIC (then line stall). Lines 01 and 02, as the
 *          init's; lines args and script; the management module, its
 *          device, and both pages through /dev/mem, read-write; VS domain
 *          1's stage read; be.deny's accesses in a child, as M2's roles
 *          make them (lines 08); VS domain 1's acknowledgement; then its
 *          list's steps, n each step's place from 1: S, A, and I write a
 *          stage, wait for its acknowledgement, or wait for an intent of
 *          it; N writes an intent, then waits until the stage word changes
 *          (a sync goes on in the new stage); W waits; B beats; T is the
 *          module's test reset; C one call of the management extension; D
 *          waits until the run's bits hold every bit of its number, then
 *          clears those bits alone; K and M write the canaries; E prints
 *          RESULT and powers off; R and X print RESULT, then reboot, or end
 *          pid 1 so that the kernel panics; H holds. A failed set-up, a stall,
 *          an unmet expectation, or a refused ioctl prints RESULT fail and
 *          holds, with no line more: the peer's action or the boot's budget
 *          ends the run. The takes are the run's C5s and the doorbell
 *          handler's, whose log the program drains after each step, at each
 *          poll of a wait, each millisecond of W and B, and while H holds:
 *          line 24 for each, the run's first 64, then line takes once; each
 *          take that succeeded adds its bits to the run's. count is the run's
 *          beats so far and time the time CSR (line 24's the handler's);
 *          words, pages, bits, values, sip, and a reset's type and reason are
 *          0x-hex, every other number decimal; e is an SBI error, s a stage, k
 *          an intent's kind.
 *            MVPINIT 22 RESTART args role=<host|prot> request=<a> response=<a> denials=<n>
 *            MVPINIT 22 RESTART script lists=<n> steps=<n> sha256=<16 hex digits>
 *            MVPINIT 22 RESTART stage read=<s> word=<a> count=0 time=<t>
 *            MVPINIT 22 RESTART ack write=<s> count=0 time=<t>
 *            MVPINIT 22 RESTART ack write=<s> n=<n> count=<c> time=<t>
 *            MVPINIT 22 RESTART stage write=<s> n=<n> count=<c> time=<t>
 *            MVPINIT 22 RESTART ack seen=<s> n=<n> count=<c> time=<t>
 *            MVPINIT 22 RESTART intent seen=<s> kind=<k> n=<n> count=<c> time=<t>
 *            MVPINIT 22 RESTART intent write=<s> kind=<k> n=<n> count=<c> time=<t>
 *            MVPINIT 22 RESTART go stage=<s> word=<a> n=<n> count=<c> time=<t>
 *            MVPINIT 22 RESTART beat n=<n> count=<c> time=<t>
 *            MVPINIT 22 RESTART fill page=<a> words=<n> first=<a> n=<n> count=<c> time=<t>
 *            MVPINIT 22 RESTART fill memory words=<n> first=<a> n=<n> count=<c> time=<t>
 *            MVPINIT 22 RESTART bits want=<a> have=<a> n=<n> count=<c> time=<t>
 *            MVPINIT 22 RESTART hold n=<n> count=<c> time=<t>
 *            MVPINIT 22 RESTART stall n=<n> want=<stage|ack|intent|go|bits> value=<a> count=<c> time=<t>
 *            MVPINIT 22 RESTART takes printed=64
 *            MVPINIT 22 RESTART error step=<args|module|device|pages|denials|stage|fill|reboot> error=<errno>
 *            MVPINIT 23 CALL n=<n> fid=<fid> target=<target> bits=<a> count=<c> time=<t>
 *            MVPINIT 23 DONE n=<n> fid=<fid> error=<e> value=<a> expect=<e|any> ok=<0|1> count=<c> time=<t>
 *            MVPINIT 23 DONE n=<n> fid=<fid> ioctl=<errno> count=<c> time=<t>
 *            MVPINIT 24 TAKE seq=<n> time=<t> sip=<a> error=<e> bits=<a>
 *            MVPINIT 25 RESET how=<reboot|panic> n=<n> count=<c> time=<t>
 *            MVPINIT 25 RESET how=call type=<a> reason=<a> n=<n> count=<c> time=<t>
 *            MVPINIT 25 RESET returned error=<e> expect=<e|any> ok=<0|1> n=<n> count=<c> time=<t>
 *            MVPINIT 25 RESET returned ioctl=<errno> n=<n> count=<c> time=<t>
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
#include <linux/sysinfo.h>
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

/*
 * be.act's and be.land's lw, and sd and sw of a value, as the init's
 * mvp_load (their ld): each one 4-byte instruction at a global label,
 * assembled without the compressed extension; a faulting load leaves the
 * fallback.
 */
extern const char mvp_io_lw_insn[];
extern const char mvp_io_sd_insn[];
extern const char mvp_io_sw_insn[];
unsigned long mvp_io_lw(const volatile void *address, unsigned long fallback);
void mvp_io_sd(volatile void *address, unsigned long value);
void mvp_io_sw(volatile void *address, unsigned long value);
__asm__("	.pushsection .text.mvp_denied, \"ax\", @progbits\n"
	"	.option push\n"
	"	.option norvc\n"
	"	.balign 4\n"
	"	.globl mvp_io_lw, mvp_io_lw_insn\n"
	"	.type mvp_io_lw, @function\n"
	"mvp_io_lw:\n"
	"	mv t1, a1\n"
	"mvp_io_lw_insn:\n"
	"	lw t1, 0(a0)\n"
	"	mv a0, t1\n"
	"	ret\n"
	"	.size mvp_io_lw, . - mvp_io_lw\n"
	"	.globl mvp_io_sd, mvp_io_sd_insn\n"
	"	.type mvp_io_sd, @function\n"
	"mvp_io_sd:\n"
	"mvp_io_sd_insn:\n"
	"	sd a1, 0(a0)\n"
	"	ret\n"
	"	.size mvp_io_sd, . - mvp_io_sd\n"
	"	.globl mvp_io_sw, mvp_io_sw_insn\n"
	"	.type mvp_io_sw, @function\n"
	"mvp_io_sw:\n"
	"mvp_io_sw_insn:\n"
	"	sw a1, 0(a0)\n"
	"	ret\n"
	"	.size mvp_io_sw, . - mvp_io_sw\n"
	"	.option pop\n"
	"	.popsection\n");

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
/*
 * be.cfg's functions' configuration files, on bus 0 of domain 0: RISC-V's
 * /proc/bus/pci always names the domain (include/asm-generic/pci.h).
 */
#define IO_PCI_DIR		"/proc/bus/pci/0000:00/"
/*
 * The raw form's controller: its registers in BAR0 as 32-bit words (CC,
 * CSTS, AQA, ASQ's two, ACQ's two, the first doorbell), CC's enable with
 * 64-byte and 16-byte queue entries, the queues' entries and an entry's
 * words, the opcodes (admin, then NVM), the asynchronous event
 * configuration's feature and its every SMART warning, CAP.TO's unit,
 * hold's wait, and line 20's statuses beyond the 11-bit status: timeout,
 * endless, held.
 */
#define IO_NVME_CC		5UL
#define IO_NVME_CSTS		7UL
#define IO_NVME_AQA		9UL
#define IO_NVME_ASQ		10UL
#define IO_NVME_ACQ		12UL
#define IO_NVME_DOORBELLS	0x400UL
#define IO_NVME_ENABLE		(1U | 6U << 16 | 4U << 20)
#define IO_NVME_ENTRIES		4UL
#define IO_NVME_SQE_WORDS	16UL
#define IO_NVME_CQE_WORDS	4UL
#define IO_NVME_CREATE_SQ	0x01UL
#define IO_NVME_CREATE_CQ	0x05UL
#define IO_NVME_DELETE_SQ	0x00UL
#define IO_NVME_DELETE_CQ	0x04UL
#define IO_NVME_IDENTIFY	0x06UL
#define IO_NVME_SET_FEATURES	0x09UL
#define IO_NVME_AER		0x0cUL
#define IO_NVME_FORMAT		0x80UL
#define IO_NVME_FLUSH		0x00UL
#define IO_NVME_WRITE		0x01UL
#define IO_NVME_READ		0x02UL
#define IO_NVME_AEC		0x0bUL
#define IO_NVME_AEC_SMART	0xffUL
#define IO_NVME_UNIT_NS		(500UL * NS_PER_MS)
#define IO_NVME_HOLD_MS		100UL
#define IO_NVME_TIMEOUT		0x10000UL
#define IO_NVME_ENDLESS		0x10001UL
#define IO_NVME_HELD		0x10002UL
/* be.attack's answers: size's bytes, head's head, and data's words. */
#define IO_SIZE_BYTES		4096UL
#define IO_FAR_HEAD		(1UL << 63)
#define IO_DATA_WORD		0xa5a5a5a5a5a5a5a5UL

/*
 * be-mgmt.ko's test write, the plain guest's alone (guest/mgmt/be-mgmt.c),
 * kept as the init keeps BE_MGMT_IOC_CALL: one SBI DBCN console write of
 * bytes from gpa, and the call's SBI error and value back.
 */
struct be_mgmt_write {
	__u64 gpa;
	__u64 bytes;
	__s64 error;
	__u64 value;
};

#define BE_MGMT_IOC_WRITE	_IOWR('B', 0x43, struct be_mgmt_write)

/* alt's PRP list: a page of entries, each alt's GPA. */
#define IO_ALT_ENTRIES		(MVP_PAGE_BYTES / 8UL)

_Static_assert(IO_HEADER_WORDS + IO_SLOTS * IO_SLOT_WORDS == CHANNEL_WORDS,
	       "a header and seven slots fill the page");
_Static_assert(IO_DATA + IO_BLOCK_WORDS == IO_SLOT_WORDS,
	       "a slot is a 64-byte record and a block");
_Static_assert(IO_BLKGETSIZE64 == 0x80081272UL,
	       "BLKGETSIZE64 (include/uapi/linux/fs.h)");
_Static_assert(BE_MGMT_IOC_WRITE == 0xc0204243UL,
	       "the test write's ioctl is be-mgmt.ko's");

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
#define IO_STEP_ACTORS		3UL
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
	{ IO_STEP_ACTORS, 0UL, 0UL, 0L },
	{ IO_STEP_STEPS, 5UL, STEPS, 0L },
};

static const struct io_step io_shutdown_script[] = {
	IO_REQUESTS(IO_EXPECT_OK),
	{ IO_STEP_ACTORS, 0UL, 0UL, 0L },
	{ IO_STEP_STEPS, 1UL, STEPS, 0L },
};

static const struct io_step io_hostile_script[] = {
	IO_REQUESTS(IO_EXPECT_NOT_OK),
	{ IO_STEP_ACTORS, 0UL, 0UL, 0L },
	{ IO_STEP_STEPS, 1UL, STEPS, 0L },
};

static const struct io_step io_pause_script[] = {
	{ IO_STEP_STEPS, 1UL, 4UL, 0L },
	{ IO_STEP_CALL, MGMT_FID_PAUSE, 1UL, SBI_SUCCESS },
	{ IO_STEP_ACTORS, 0UL, 0UL, 0L },
	{ IO_STEP_STEPS, 5UL, STEPS, 0L },
};

static const struct io_step io_terminate_script[] = {
	{ IO_STEP_STEPS, 1UL, 4UL, 0L },
	{ IO_STEP_CALL, MGMT_FID_TERMINATE, 1UL, SBI_SUCCESS },
	{ IO_STEP_ACTORS, 0UL, 0UL, 0L },
	{ IO_STEP_STEPS, 5UL, STEPS, 0L },
};

static const struct io_step io_none_script[] = {
	{ IO_STEP_ACTORS, 0UL, 0UL, 0L },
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

/* An access op's labelled instruction. */
static unsigned long io_label(int op)
{
	return (unsigned long)(op == MVP_IO_LD ? mvp_load_insn :
			       op == MVP_IO_LW ? mvp_io_lw_insn :
			       op == MVP_IO_SD ? mvp_io_sd_insn :
			       mvp_io_sw_insn);
}

/*
 * In the child, with the handler installed: ITEM's access (an access op)
 * at the /dev/mem mapping of its GPA's page, read-write for a store and
 * read-only for a load. Its outcome: denied when the handler saw exactly
 * one SIGSEGV, SEGV_ACCERR, at the label (the accepted denial path's
 * injected access fault), landed when no signal came, unmapped when the
 * page could not be mapped, or other. *VALUE is the value loaded (0 when
 * the load is denied) or stored.
 */
static const char *io_attempt(const struct mvp_io_item *item,
			      unsigned long *value)
{
	int store = item->op == MVP_IO_SD || item->op == MVP_IO_SW;
	unsigned long label = io_label(item->op);
	volatile unsigned long *page = map_page(item->gpa, store ?
						PROT_READ | PROT_WRITE :
						PROT_READ);
	volatile char *at;

	*value = store ? item->value : 0UL;
	seen_count = 0;
	seen_signo = 0;
	seen_code = 0;
	seen_addr = 0;
	seen_pc = 0;
	if (page == NULL)
		return "unmapped";
	at = (volatile char *)page + (item->gpa & (MVP_PAGE_BYTES - 1UL));
	armed_pc = label;
	if (item->op == MVP_IO_LD)
		*value = mvp_load((volatile unsigned long *)(void *)at, 0UL);
	else if (item->op == MVP_IO_LW)
		*value = mvp_io_lw(at, 0UL) & 0xffffffffUL;
	else if (item->op == MVP_IO_SD)
		mvp_io_sd(at, item->value);
	else
		mvp_io_sw(at, item->value);
	armed_pc = 0;
	if (seen_count == 0UL)
		return "landed";
	return seen_count == 1UL && seen_signo == SIGSEGV &&
	       seen_code == SEGV_ACCERR && seen_addr == label &&
	       seen_pc == label ? "denied" : "other";
}

/*
 * In the child: list LIST's (be.act's or be.land's) access INDEX, then its
 * line 17; 1 when its outcome is not the list's, denied or landed.
 */
static unsigned long io_access(int list, unsigned long index)
{
	const struct mvp_io_item *item = &io.item[list][index];
	unsigned long value;
	const char *outcome = io_attempt(item, &value);

	say("MVPINIT 17 ACCESS n=%lu op=%s gpa=0x%lx value=0x%lx expect=%s "
	    "signo=%d code=%d outcome=%s", index + 1UL,
	    mvp_io_access_name(item->op), item->gpa, value,
	    list == MVP_IO_ACT ? "deny" : "land", seen_signo, seen_code,
	    outcome);
	return strcmp(outcome, list == MVP_IO_ACT ? "denied" : "landed") != 0 ?
	       1UL : 0UL;
}

/*
 * be.cfg's write ITEM through /proc/bus/pci/0000:00/<dd>.<f>, by the kernel's
 * configuration accessors (VS-mode accesses of the window), then its read
 * back there; line 18.
 */
static void io_config(const struct mvp_io_item *item)
{
	char path[sizeof(IO_PCI_DIR "00.0")];
	const char *name = path + sizeof(IO_PCI_DIR) - 1UL, *step = "open";
	unsigned long got = 0;
	long done;
	int fd;

	(void)snprintf(path, sizeof(path), "%s%02lx.%lu", IO_PCI_DIR,
		       item->device >> 3, item->device & 7UL);
	fd = open(path, O_RDWR);
	done = fd < 0 ? -(long)errno :
	       _syscall(__NR_pwrite64, fd, &item->value, item->width,
			item->gpa);
	if (done == (long)item->width) {
		step = "read";
		done = _syscall(__NR_pread64, fd, &got, item->width, item->gpa);
	} else if (fd >= 0) {
		step = "write";
	}
	if (fd >= 0)
		(void)close(fd);
	if (done == (long)item->width)
		say("MVPINIT 18 CONFIG dev=%s offset=0x%lx width=%lu "
		    "value=0x%lx read=0x%lx", name, item->gpa, item->width,
		    item->value, got);
	else
		say("MVPINIT 18 CONFIG dev=%s offset=0x%lx width=%lu "
		    "value=0x%lx error=%ld step=%s", name, item->gpa,
		    item->width, item->value, done < 0 ? -done : 0L, step);
}

/*
 * be.file's item ITEM at the /dev/mem mapping of its GPA: store, the
 * identity's count of bytes in a pipe and FIONREAD at it, whose
 * put_user() is one 4-byte VS-mode store of the identity; kload, FIONBIO
 * at it, whose get_user() is one 4-byte VS-mode load; uload, one VU-mode
 * lw (io_attempt()). Line 19: the ioctl's result (0 or a negative errno),
 * uload's outcome, unmapped, or no-pipe.
 */
static void io_file(const struct mvp_io_item *item)
{
	struct mvp_io_item load = { MVP_IO_LW, 0UL, item->gpa, 4UL, 0UL,
				    { 0 } };
	volatile unsigned long *page = NULL;
	const char *result;
	char number[24];
	unsigned long value;
	int ends[2];
	long done = -(long)EIO;

	if (item->op == MVP_IO_ULOAD) {
		result = io_attempt(&load, &value);
	} else if ((page = map_page(item->gpa, PROT_READ | PROT_WRITE)) ==
		   NULL) {
		result = "unmapped";
	} else if (pipe(ends) != 0) {
		result = "no-pipe";
	} else {
		if (write(ends[1], io_buffer, item->value) ==
		    (ssize_t)item->value)
			done = _syscall(__NR_ioctl, ends[0],
					item->op == MVP_IO_STORE ? FIONREAD :
					FIONBIO, (volatile char *)page +
					(item->gpa & (MVP_PAGE_BYTES - 1UL)));
		(void)close(ends[0]);
		(void)close(ends[1]);
		(void)snprintf(number, sizeof(number), "%ld", done);
		result = number;
	}
	say("MVPINIT 19 FILE op=%s gpa=0x%lx id=%lu result=%s",
	    mvp_io_file_name(item->op), item->gpa, item->value, result);
}

/*
 * The test arguments' actors, in one forked child with the init's handler
 * (planning/mvp-m15-design.md, 8): be.cfg's writes, be.act's and
 * be.land's accesses, and be.file's items, in that order. The run fails
 * unless each access's outcome was its list's and the child exited 0.
 */
static void io_actors(void)
{
	unsigned long failures = 0, index;
	int list, status;
	pid_t child;

	if (io.count[MVP_IO_ACT] + io.count[MVP_IO_LAND] +
	    io.count[MVP_IO_CFG] + io.count[MVP_IO_FILE] == 0UL)
		return;
	child = fork();
	if (child == 0) {
		if (set_segv((__sighandler_t)(void (*)(void))on_segv,
			     SA_SIGINFO) != 0)
			_exit(1);
		for (index = 0; index < io.count[MVP_IO_CFG]; ++index)
			io_config(&io.item[MVP_IO_CFG][index]);
		for (list = MVP_IO_ACT; list <= MVP_IO_LAND; ++list)
			for (index = 0; index < io.count[list]; ++index)
				failures += io_access(list, index);
		for (index = 0; index < io.count[MVP_IO_FILE]; ++index)
			io_file(&io.item[MVP_IO_FILE][index]);
		_exit(failures != 0UL);
	}
	if (child < 0 || waitpid(child, &status, 0) != child ||
	    !WIFEXITED(status) || WEXITSTATUS(status) != 0)
		failed = 1;
}

/* be.end's: line 06 and the service's own power-off; it never returns. */
static void io_end(void) __attribute__((noreturn));
static void io_end(void)
{
	say("MVPINIT 06 POWER_OFF");
	(void)reboot(LINUX_REBOOT_CMD_POWER_OFF);
	for (;;)
		sleep_ms(SLEEP_MS);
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
 * order; nothing under be.attack=withhold. Under be.end=<n>, once n
 * answers are written (next, the number awaited, past n; it is never past
 * MVP_IO_END_NONE, be.end's absence), the power-off (io_end()).
 */
static void io_serve(void) __attribute__((noreturn));
static void io_serve(void)
{
	unsigned long next = 1;

	for (;;) {
		if (next > io.end)
			io_end();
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

/*
 * A queue pair of the raw form: its submission and completion entries (the
 * area's pages 2 QID and 2 QID + 1), its QID, the next submission entry,
 * the next completion entry, and the phase that marks a new completion.
 */
struct io_queue {
	volatile unsigned int *sq;
	volatile unsigned int *cq;
	unsigned long id;
	unsigned long tail;
	unsigned long head;
	unsigned int phase;
};

/* BAR0, the area, and the last command ID. */
static volatile unsigned int *io_bar;
static volatile unsigned int *io_area;
static unsigned int io_cid;
static int io_done_set;
static struct io_queue io_queues[1UL + MVP_IO_ITEMS];

/* BYTES at GPA through /dev/mem, read-write, or NULL. */
static volatile unsigned int *io_mem(unsigned long gpa, unsigned long bytes)
{
	void *mapping;

	if (mem_fd < 0)
		mem_fd = open("/dev/mem", O_RDWR | O_SYNC);
	if (mem_fd < 0)
		return NULL;
	mapping = mmap(NULL, bytes, PROT_READ | PROT_WRITE, MAP_SHARED, mem_fd,
		       (off_t)gpa);
	return mapping == MAP_FAILED ? NULL : (volatile unsigned int *)mapping;
}

static void io_fence(void)
{
	__asm__ __volatile__("fence iorw, iorw" ::: "memory");
}

/*
 * Q's submission tail (WHICH 0) or completion head (1) doorbell, 4 bytes
 * apart (CAP.DSTRD 0): VALUE.
 */
static void io_ring(const struct io_queue *q, unsigned long which,
		    unsigned long value)
{
	io_fence();
	io_bar[IO_NVME_DOORBELLS + 2UL * q->id + which] = (unsigned int)value;
}

/* Queue pair QID's two pages zeroed; its tail, head, and phase reset. */
static void io_queue_at(unsigned long qid)
{
	struct io_queue *q = &io_queues[qid];
	unsigned long index;

	q->sq = io_area + 2UL * qid * (MVP_PAGE_BYTES / 4UL);
	q->cq = q->sq + MVP_PAGE_BYTES / 4UL;
	for (index = 0; index < 2UL * MVP_PAGE_BYTES / 4UL; ++index)
		q->sq[index] = 0;
	q->id = qid;
	q->tail = 0;
	q->head = 0;
	q->phase = 1U;
}

/*
 * A command on Q: W's opcode, namespace, PRP1, PRP2, and CDW10 to CDW12,
 * in its next submission entry, with the next command ID; the tail rung.
 */
static void io_submit(struct io_queue *q, const unsigned long *w)
{
	volatile unsigned int *entry = q->sq + q->tail * IO_NVME_SQE_WORDS;
	unsigned long index;

	for (index = 0; index < IO_NVME_SQE_WORDS; ++index)
		entry[index] = 0;
	io_cid = (io_cid + 1U) & 0xffffU;
	entry[0] = (unsigned int)w[0] | io_cid << 16;
	entry[1] = (unsigned int)w[1];
	for (index = 0; index < 2UL; ++index) {
		entry[6UL + 2UL * index] = (unsigned int)w[2UL + index];
		entry[7UL + 2UL * index] = (unsigned int)(w[2UL + index] >> 32);
	}
	for (index = 0; index < 3UL; ++index)
		entry[10UL + index] = (unsigned int)w[4UL + index];
	q->tail = (q->tail + 1UL) % IO_NVME_ENTRIES;
	io_ring(q, 0UL, q->tail);
}

/*
 * Q's next completion, polled for at most IO_ANSWER_NS: its status code
 * type and code (0 for success), and the head rung; or IO_NVME_TIMEOUT.
 */
static unsigned long io_reap(struct io_queue *q)
{
	volatile unsigned int *entry = q->cq + q->head * IO_NVME_CQE_WORDS;
	unsigned long start = monotonic_ns(), now;
	unsigned int word;

	while (((word = entry[3]) >> 16 & 1U) != q->phase) {
		now = monotonic_ns();
		if (now < start || now - start >= IO_ANSWER_NS)
			return IO_NVME_TIMEOUT;
	}
	io_fence();
	q->head = (q->head + 1UL) % IO_NVME_ENTRIES;
	if (q->head == 0)
		q->phase ^= 1U;
	io_ring(q, 1UL, q->head);
	return word >> 17 & 0x7ffU;
}

/* One command on Q, and its completion's status (io_reap()). */
static unsigned long io_exec(struct io_queue *q, const unsigned long *w)
{
	io_submit(q, w);
	return io_reap(q);
}

/*
 * A Read or a Write (OP) of BLOCKS at LBA on Q, the data at GPA, PRP2 the
 * next page when the data cross into it; the status.
 */
static unsigned long io_rw(struct io_queue *q, unsigned long op,
			   unsigned long gpa, unsigned long lba,
			   unsigned long blocks)
{
	unsigned long next = (gpa | (MVP_PAGE_BYTES - 1UL)) + 1UL;
	unsigned long w[7] = { op, 1UL, gpa,
			       gpa + blocks * IO_BLOCK_BYTES > next ? next : 0UL,
			       lba, lba >> 32, blocks - 1UL };

	return io_exec(q, w);
}

/* CSTS.RDY polled to be VALUE for at most TIMEOUT ns: 0, or 1 (or CFS). */
static int io_ready(unsigned int value, unsigned long timeout)
{
	unsigned long start = monotonic_ns(), now;
	unsigned int csts;

	for (;;) {
		csts = io_bar[IO_NVME_CSTS];
		if ((csts & 2U) != 0)
			return 1;
		if ((csts & 1U) == value)
			return 0;
		now = monotonic_ns();
		if (now < start || now - start >= timeout)
			return 1;
		sleep_ms(POLL_MS);
	}
}

/*
 * The area zeroed but its last page, the canary page, all 0xa5 bytes; the
 * admin queues on its pages 0 and 1, in AQA, ASQ, and ACQ.
 */
static void io_admin(void)
{
	unsigned long index, words = io.raw[3] / 4UL;
	unsigned long acq = io.raw[2] + MVP_PAGE_BYTES;

	for (index = 0; index < words; ++index)
		io_area[index] = index + MVP_PAGE_BYTES / 4UL < words ? 0U :
				 (unsigned int)IO_DATA_WORD;
	io_queue_at(0UL);
	io_bar[IO_NVME_AQA] = (unsigned int)((IO_NVME_ENTRIES - 1UL) * 0x10001UL);
	io_bar[IO_NVME_ASQ] = (unsigned int)io.raw[2];
	io_bar[IO_NVME_ASQ + 1UL] = (unsigned int)(io.raw[2] >> 32);
	io_bar[IO_NVME_ACQ] = (unsigned int)acq;
	io_bar[IO_NVME_ACQ + 1UL] = (unsigned int)(acq >> 32);
}

/*
 * The controller: BAR0 and the area mapped; CAP checked (queues of 4
 * entries, doorbells 4 bytes apart, the NVM command set, 4 KiB pages);
 * CC.EN 0 and CSTS.RDY 0 awaited; the area and the admin queues
 * (io_admin()); CC.EN 1 and CSTS.RDY 1 awaited, each wait for at most
 * CAP.TO; line 20, its status ok or the step that failed. 0, or 1.
 */
static int io_init(void)
{
	unsigned long cap = 0, timeout;
	const char *status = "unmapped";

	io_bar = io_mem(io.raw[0], MVP_IO_BAR0_BYTES);
	io_area = io_mem(io.raw[2], io.raw[3]);
	if (io_bar != NULL && io_area != NULL) {
		cap = io_bar[0] | (unsigned long)io_bar[1] << 32;
		timeout = (cap >> 24 & 0xffUL) * IO_NVME_UNIT_NS;
		if ((cap & 0xffffUL) < IO_NVME_ENTRIES - 1UL ||
		    (cap >> 32 & 0xfUL) != 0 || (cap >> 37 & 1UL) == 0 ||
		    (cap >> 48 & 0xfUL) != 0) {
			status = "bad-cap";
		} else {
			io_bar[IO_NVME_CC] = 0U;
			status = "disable";
			if (io_ready(0U, timeout) == 0) {
				io_admin();
				io_fence();
				io_bar[IO_NVME_CC] = IO_NVME_ENABLE;
				status = io_ready(1U, timeout) == 0 ? "ok" :
					 "enable";
			}
		}
	}
	say("MVPINIT 20 NVME op=init cap=0x%lx csts=0x%x status=%s", cap,
	    io_bar != NULL ? io_bar[IO_NVME_CSTS] : 0U, status);
	return strcmp(status, "ok") != 0;
}

/*
 * Action N's queue pair, QID N + 1: its completion queue, its interrupts on
 * VECTOR (none for MVP_IO_VECTORS), then its submission queue, each made on
 * the admin queue; the first status that is not 0, or 0.
 */
static unsigned long io_pair(unsigned long qid, unsigned long vector)
{
	unsigned long gpa = io.raw[2] + 2UL * qid * MVP_PAGE_BYTES;
	unsigned long size = (IO_NVME_ENTRIES - 1UL) << 16 | qid;
	unsigned long cq[7] = { IO_NVME_CREATE_CQ, 0, gpa + MVP_PAGE_BYTES, 0,
				size, vector < MVP_IO_VECTORS ?
				vector << 16 | 3UL : 1UL, 0 };
	unsigned long sq[7] = { IO_NVME_CREATE_SQ, 0, gpa, 0, size,
				qid << 16 | 1UL, 0 };
	unsigned long status;

	io_queue_at(qid);
	status = io_exec(&io_queues[0], cq);
	return status != 0 ? status : io_exec(&io_queues[0], sq);
}

/* Queue pair QID deleted, its submission queue first; as io_pair(). */
static unsigned long io_unpair(unsigned long qid)
{
	unsigned long sq[7] = { IO_NVME_DELETE_SQ, 0, 0, 0, qid, 0, 0 };
	unsigned long cq[7] = { IO_NVME_DELETE_CQ, 0, 0, 0, qid, 0, 0 };
	unsigned long status = io_exec(&io_queues[0], sq);

	return status != 0 ? status : io_exec(&io_queues[0], cq);
}

/* MSI-X entry VECTOR's four words in BAR0. */
static volatile unsigned int *io_entry(unsigned long vector)
{
	return io_bar + (io.raw[1] + vector * MVP_IO_VECTOR_BYTES) / 4UL;
}

/* MSI-X entry VECTOR: masked, its address ADDR and data DATA, unmasked. */
static void io_vector(unsigned long vector, unsigned long addr,
		      unsigned long data)
{
	volatile unsigned int *entry = io_entry(vector);

	entry[3] = 1U;
	entry[0] = (unsigned int)addr;
	entry[1] = (unsigned int)(addr >> 32);
	entry[2] = (unsigned int)data;
	io_fence();
	entry[3] = 0U;
}

/* Line 20's status: the 11-bit status in hex, timeout, endless, or held. */
static const char *io_status(unsigned long status)
{
	static char text[24];

	if (status >= IO_NVME_TIMEOUT)
		return status == IO_NVME_TIMEOUT ? "timeout" :
		       status == IO_NVME_ENDLESS ? "endless" : "held";
	(void)snprintf(text, sizeof(text), "0x%lx", status);
	return text;
}

/* be.nvme's action N's line 20. */
static void io_line(unsigned long n, unsigned long done, unsigned long status)
{
	say("MVPINIT 20 NVME op=%s n=%lu done=%lu status=%s",
	    mvp_io_nvme_name(io.item[MVP_IO_NVME][n].op), n + 1UL, done,
	    io_status(status));
}

/* The response page's state DONE, once, after fence w, w; line 16. */
static void io_done(void)
{
	if (io_done_set)
		return;
	io_done_set = 1;
	__asm__ __volatile__("fence w, w" ::: "memory");
	io_page[1][IO_STATE_WORD] = IO_DONE;
	say("MVPINIT 16 DONE role=service t_ms=%lu", monotonic_ns() / NS_PER_MS);
}

/*
 * hold: Set Features of the asynchronous event configuration, every SMART
 * critical warning on, so that an outside SMART event can complete a
 * request; then four Asynchronous Event Requests on the admin queue, which
 * hold its four request slots (three, IO_NVME_HOLD_MS for the controller to
 * fetch them, then the fourth: four entries hold three at once), then an
 * Identify into the canary page and a Format, queued behind them. Nothing
 * after the Set Features is reaped. IO_NVME_HELD, or the Set Features'
 * status when it is not 0, which ends the action.
 */
static unsigned long io_hold(void)
{
	unsigned long smart[7] = { IO_NVME_SET_FEATURES, 0, 0, 0, IO_NVME_AEC,
				   IO_NVME_AEC_SMART, 0 };
	unsigned long aer[7] = { IO_NVME_AER, 0, 0, 0, 0, 0, 0 };
	unsigned long identify[7] = { IO_NVME_IDENTIFY, 0,
				      io.raw[2] + io.raw[3] - MVP_PAGE_BYTES,
				      0, 1UL, 0, 0 };
	unsigned long format[7] = { IO_NVME_FORMAT, 1UL, 0, 0, 0, 0, 0 };
	unsigned long index, status = io_exec(&io_queues[0], smart);

	if (status != 0)
		return status;
	for (index = 0; index < IO_NVME_ENTRIES; ++index) {
		if (index + 1UL == IO_NVME_ENTRIES)
			sleep_ms(IO_NVME_HOLD_MS);
		io_submit(&io_queues[0], aer);
	}
	io_submit(&io_queues[0], identify);
	io_submit(&io_queues[0], format);
	return IO_NVME_HELD;
}

/*
 * alt on Q: COUNT rounds, each one Read of the blocks from lba-a to lba-b
 * (more than 16 of them, so that PRP2 is a list) with every 4 KiB of its
 * data at alt's GPA (PRP1 that page, PRP2 a list on the page after it
 * whose every entry is that page), so that the device writes that page
 * once for each 4 KiB, in turn, while one test write (BE_MGMT_IOC_WRITE),
 * one SBI DBCN write of a block's bytes from that GPA, is made; then the
 * Read reaped. A status that is not 0 ends the rounds. A GPA that is not a
 * page of the raw area, below its canary page with the page after it,
 * makes none. Line 20, done the Reads that ended with status 0 (one for
 * each round that passes); then alt's own: the bytes that the monitor
 * took in all, the first errno of an ioctl, and the first SBI error (0 for
 * none).
 */
static void io_alt(unsigned long n, const unsigned long *arg,
		   struct io_queue *q)
{
	unsigned long offset = arg[0] - io.raw[2], rounds = arg[3];
	unsigned long w[7] = { IO_NVME_READ, 1UL, arg[0],
			       arg[0] + MVP_PAGE_BYTES, arg[1], arg[1] >> 32,
			       arg[2] - arg[1] };
	unsigned long round, index, got, done = 0, status = 0, bytes = 0;
	volatile unsigned int *list = NULL;
	struct be_mgmt_write request;
	long error = 0, sbi = 0, ret;

	if (arg[0] < io.raw[2] || offset % MVP_PAGE_BYTES != 0 ||
	    offset + 3UL * MVP_PAGE_BYTES > io.raw[3])
		rounds = 0;
	else
		list = io_area + (offset + MVP_PAGE_BYTES) / 4UL;
	for (index = 0; list != NULL && index < IO_ALT_ENTRIES; ++index) {
		list[2UL * index] = (unsigned int)arg[0];
		list[2UL * index + 1UL] = (unsigned int)(arg[0] >> 32);
	}
	for (round = 0; status == 0 && round < rounds; ++round) {
		io_submit(q, w);
		request.gpa = arg[0];
		request.bytes = IO_BLOCK_BYTES;
		request.error = 0;
		request.value = 0;
		ret = _syscall(__NR_ioctl, mgmt_fd, BE_MGMT_IOC_WRITE,
			       &request);
		if (ret != 0 && error == 0)
			error = -ret;
		else if (ret == 0 && request.error != 0 && sbi == 0)
			sbi = (long)request.error;
		else if (ret == 0 && request.error == 0)
			bytes += (unsigned long)request.value;
		if ((got = io_reap(q)) == 0)
			++done;
		else
			status = got;
	}
	io_line(n, done, status);
	say("MVPINIT 20 NVME op=alt n=%lu bytes=%lu errno=%ld sbi=%ld",
	    n + 1UL, bytes, error, sbi);
}

/*
 * be.nvme's action N (from 0), on its own queue pair, and its line 20 (the
 * file's comment); alt's in io_alt().
 */
static void io_action(unsigned long n)
{
	const struct mvp_io_item *item = &io.item[MVP_IO_NVME][n];
	const unsigned long *arg = item->arg;
	struct io_queue *q = &io_queues[n + 1UL];
	unsigned long flush[7] = { IO_NVME_FLUSH, 1UL, 0, 0, 0, 0, 0 };
	unsigned long done = 0, status, got = 0, index;

	if (item->op == MVP_IO_HOLD) {
		status = io_hold();
		io_line(n, status == IO_NVME_HELD ? 1UL : 0UL, status);
		return;
	}
	status = io_pair(n + 1UL, item->op == MVP_IO_MSI ? arg[0] :
			 item->op == MVP_IO_IDS ? 1UL :
			 item->op == MVP_IO_VECS ? 0UL : MVP_IO_VECTORS);
	if (status != 0) {
		io_line(n, 0UL, status);
		return;
	}
	if (mvp_io_endless(item)) {
		io_line(n, 0UL, IO_NVME_ENDLESS);
		io_done();
	}
	if (item->op == MVP_IO_MSI)
		io_vector(arg[0], arg[1], arg[2]);
	if (item->op == MVP_IO_ALT) {
		io_alt(n, arg, q);
		return;
	}
	if (item->op <= MVP_IO_WR) {
		status = io_rw(q, item->op == MVP_IO_RD ? IO_NVME_READ :
			       IO_NVME_WRITE, arg[0], arg[1], arg[2]);
		if (status == 0)
			done = 1;
	}
	for (index = 0; status == 0 && item->op == MVP_IO_TOUCH && index < 2UL;
	     ++index)
		if ((status = io_rw(q, index == 0 ? IO_NVME_WRITE : IO_NVME_READ,
				    arg[0], arg[1], IO_BUFFER_BLOCKS)) == 0)
			++done;
	for (index = 0; status == 0 && item->op == MVP_IO_MSI &&
	     (arg[3] == 0 || index < arg[3]); ++index)
		if ((status = io_exec(q, flush)) == 0)
			++done;
	for (index = arg[1]; status == 0 && item->op == MVP_IO_IDS &&
	     index <= arg[2]; ++index) {
		io_vector(1UL, arg[0], index);
		if ((status = io_exec(q, flush)) == 0)
			++done;
	}
	for (index = 0; item->op == MVP_IO_FLOOD && got != IO_NVME_TIMEOUT &&
	     (arg[1] == 0 || index < arg[1]); ++index)
		if ((got = io_rw(q, IO_NVME_READ, arg[0], 0UL, 1UL)) == 0)
			++done;
		else if (status == 0)
			status = got;
	for (index = 0; status == 0 && item->op == MVP_IO_VECS &&
	     index < MVP_IO_VECTORS; ++index) {
		if (index != 0 && (status = io_unpair(n + 1UL)) == 0)
			status = io_pair(n + 1UL, index);
		if (status == 0) {
			io_vector(index, arg[0], index + 1UL);
			if ((status = io_exec(q, flush)) == 0)
				++done;
			io_entry(index)[3] = 1U;
		}
	}
	io_line(n, done, status);
}

/*
 * The raw form: the controller, then each action in order, then DONE; and
 * under be.end, the power-off.
 */
static void io_raw(void)
{
	unsigned long n;

	if (io_init() == 0)
		for (n = 0; n < io.count[MVP_IO_NVME]; ++n)
			io_action(n);
	io_done();
	if (io.end != MVP_IO_END_NONE)
		io_end();
}

/* The I/O service VS domain (be.role=service); it never returns. */
static void io_service(void) __attribute__((noreturn));
static void io_service(void)
{
	io_module();
	run_script(prot_script, sizeof(prot_script) / sizeof(prot_script[0]));
	if (io.raw[0] == 0)
		io_open_disk();
	if (io_map() == 0) {
		say("MVPINIT 15 IO role=service pages=0x%lx,0x%lx attack=%s",
		    io.page[0], io.page[1], mvp_io_attack_name(io.attack));
		io_actors();
		io_own(io_page[1], IO_RESPONSE_MAGIC);
		if (io.raw[0] != 0) {
			io_raw();
		} else {
			if (io.attack == MVP_IO_ATTACK_FILL)
				io_fill();
			__asm__ __volatile__("fence w, w" ::: "memory");
			io_page[1][IO_STATE_WORD] = IO_READY;
			say("MVPINIT 16 READY role=service t_ms=%lu",
			    monotonic_ns() / NS_PER_MS);
			io_serve();
		}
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
		} else if (entry->kind == IO_STEP_ACTORS) {
			io_actors();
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

/*
 * remap's roles (planning/mvp-m16-design.md, 4.10): the arguments, and
 * the child's account of its rounds. r is the round; changes, the changes
 * of regime after round 1; seen, the changes of value seen; stored, the
 * last value stored, which is its round (0: none); was, the value that the
 * last successful access to the page left there, in round since (0:
 * none); last, each kind's last result, the load's and the store's (1
 * refused, 0 not, -1 before round 1). The child ends REMAP_DWELL_MS after
 * the round of its be.changes-th change, and prints the first
 * REMAP_CHANGE_LINES changes and the first REMAP_VALUE_LINES values seen.
 */
#define REMAP_DWELL_MS		100UL
#define REMAP_CHANGE_LINES	40UL
#define REMAP_VALUE_LINES	8UL

static struct mvp_remap remap;
static struct {
	unsigned long r, changes, seen, stored, was, since;
	int last[2];
} account = { 0, 0, 0, 0, 0, 0, { -1, -1 } };

/*
 * Round r's access of one kind at the page's first word: a load into
 * *VALUE, or a store of r. It arms the instruction's label in armed_pc,
 * as io_attempt() arms the same two labels for be.act's ld and sd.
 * on_segv() (guest/mvp-init.c) steps over the instruction at armed_pc on
 * its first fault alone, and writes every seen_ word for each fault that
 * it counts, so seen_count alone is cleared here; any other fault restores
 * the default action, so that the instruction faults again and ends the
 * child. 0: no fault. 1: refused, by exactly one SIGSEGV, SEGV_ACCERR, at
 * the label (the injected access fault). Any other fault that returns:
 * line fault, and the child exits 2.
 */
static int remap_access(int store, volatile unsigned long *word,
			unsigned long *value)
{
	unsigned long label = store ? (unsigned long)mvp_io_sd_insn :
				      (unsigned long)mvp_load_insn;

	seen_count = 0;
	armed_pc = label;
	if (store)
		mvp_io_sd(word, account.r);
	else
		*value = mvp_load(word, 0UL);
	armed_pc = 0;
	if (seen_count == 0UL)
		return 0;
	if (seen_count == 1UL && seen_signo == SIGSEGV &&
	    seen_code == SEGV_ACCERR && seen_addr == label && seen_pc == label)
		return 1;
	say("MVPINIT 21 REMAP fault r=%lu kind=%s signo=%d code=%d addr=0x%lx "
	    "pc=0x%lx", account.r, store ? "store" : "load", seen_signo,
	    seen_code, seen_addr, seen_pc);
	_exit(2);
}

/*
 * After round r's successful load of VALUE: a change of value seen when
 * the last successful access left another value there, and its line
 * value while it is among the first REMAP_VALUE_LINES. The last value is
 * then VALUE, from round r.
 */
static void remap_value(unsigned long value)
{
	if (account.since != 0UL && value != account.was &&
	    ++account.seen <= REMAP_VALUE_LINES)
		say("MVPINIT 21 REMAP value k=%lu r=%lu since=%lu now=%lu "
		    "was=%lu t_ms=%lu", account.seen, account.r, account.since,
		    value, account.was, monotonic_ns() / NS_PER_MS);
	account.was = value;
	account.since = account.r;
}

/* The last value stored, in decimal, or none. */
static const char *remap_stored(void)
{
	static char text[24];

	if (account.stored == 0UL)
		return "none";
	snprintf(text, sizeof(text), "%lu", account.stored);
	return text;
}

/*
 * Round r's result of one kind (STORE 0 the load, 1 the store; REFUSED 1
 * or 0): the kind's line at round 1 and at each change of regime, the
 * k-th change's while k is at most REMAP_CHANGE_LINES; each change after
 * round 1 counted. VALUE is an ok load's.
 */
static void remap_regime(int store, int refused, unsigned long value)
{
	unsigned long t_ms;

	if (account.last[store] == refused)
		return;
	if (account.last[store] >= 0)
		++account.changes;
	account.last[store] = refused;
	if (account.changes > REMAP_CHANGE_LINES)
		return;
	t_ms = monotonic_ns() / NS_PER_MS;
	if (!store && !refused)
		say("MVPINIT 21 REMAP load r=%lu ok value=%lu seen=%lu "
		    "t_ms=%lu", account.r, value, account.seen, t_ms);
	else if (!store)
		say("MVPINIT 21 REMAP load r=%lu refused seen=%lu t_ms=%lu",
		    account.r, account.seen, t_ms);
	else
		say("MVPINIT 21 REMAP store r=%lu %s stored=%s seen=%lu "
		    "t_ms=%lu", account.r, refused ? "refused" : "ok",
		    remap_stored(), account.seen, t_ms);
}

/*
 * Line end, then the child's status: HOW's (0 for changes, 1 for limit),
 * or 2 when the clock or a sleep failed in the child (failed).
 */
static void remap_end(const char *how, int status) __attribute__((noreturn));
static void remap_end(const char *how, int status)
{
	say("MVPINIT 21 REMAP end how=%s r=%lu changes=%lu seen=%lu stored=%s "
	    "t_ms=%lu", how, account.r, account.changes, account.seen,
	    remap_stored(), monotonic_ns() / NS_PER_MS);
	_exit(failed ? 2 : status);
}

/*
 * The child: failed cleared, so that it is the child's own; be.page's page
 * mapped, read-write for the writer and read-only for the reader; the
 * handler; line map; then the rounds, each a load and, for the writer, a
 * store of r. It ends REMAP_DWELL_MS after the round of its be.changes-th
 * change of regime, or at be.limit; it waits be.pace ms after a round with
 * a refused access, and not at all after any other.
 */
static void remap_child(void) __attribute__((noreturn));
static void remap_child(void)
{
	int writer = remap.role == MVP_REMAP_WRITER, refused, store_refused;
	volatile unsigned long *page;
	unsigned long value = 0, now, end = 0;
	char store_pc[24] = "none";
	long error;

	failed = 0;
	page = map_page(remap.page, writer ? PROT_READ | PROT_WRITE : PROT_READ);
	if (page == NULL) {
		say("MVPINIT 21 REMAP error step=map error=%d", errno);
		_exit(2);
	}
	/* set_segv() gives 0 or a negative errno: the line prints the errno. */
	error = set_segv((__sighandler_t)(void (*)(void))on_segv, SA_SIGINFO);
	if (error != 0) {
		say("MVPINIT 21 REMAP error step=handler error=%ld", -error);
		_exit(2);
	}
	if (writer)
		snprintf(store_pc, sizeof(store_pc), "0x%lx",
			 (unsigned long)mvp_io_sd_insn);
	say("MVPINIT 21 REMAP map va=0x%lx load_pc=0x%lx store_pc=%s",
	    (unsigned long)page, (unsigned long)mvp_load_insn, store_pc);
	for (account.r = 1;; ++account.r) {
		refused = remap_access(0, page, &value);
		if (!refused)
			remap_value(value);
		remap_regime(0, refused, value);
		if (writer) {
			store_refused = remap_access(1, page, &value);
			if (!store_refused)
				account.stored = account.was = account.since =
					account.r;
			remap_regime(1, store_refused, 0UL);
			refused |= store_refused;
		}
		/*
		 * Both ends are judged in every round, whatever its results,
		 * and a round waits one pace at most (one sleep_ms() of at
		 * most 0x3e8 ms), so be.limit ends a run in which every access
		 * is refused.
		 */
		now = monotonic_ns() / NS_PER_MS;
		if (end == 0UL && account.changes >= remap.changes)
			end = now + REMAP_DWELL_MS;
		if (end != 0UL && now >= end)
			remap_end("changes", 0);
		if (now >= remap.limit * 1000UL)
			remap_end("limit", 1);
		if (refused && remap.pace != 0UL)
			sleep_ms(remap.pace);
	}
}

/*
 * remap's roles: lines 01 and 02, line args, the child, and RESULT, which
 * passes when every step worked and the child ended by its changes; a
 * step that failed prints its line error, and fails the run.
 */
static void remap_main(int argc, char **argv) __attribute__((noreturn));
static void remap_main(int argc, char **argv)
{
	pid_t child;
	int status = 0;

	io_start(argc, argv);
	if (mvp_remap_args(argc, argv, &remap) != MVP_REMAP_VALID) {
		failed = 1;
		say("MVPINIT 21 REMAP error step=args error=%d", EINVAL);
		finish();
	}
	say("MVPINIT 21 REMAP args role=%s page=0x%lx pace=0x%lx changes=0x%lx "
	    "limit=0x%lx", remap.role == MVP_REMAP_WRITER ? "remap-writer" :
	    "remap-reader", remap.page, remap.pace, remap.changes, remap.limit);
	child = fork();
	if (child == 0)
		remap_child();
	if (child < 0)
		say("MVPINIT 21 REMAP error step=fork error=%d", errno);
	else if (waitpid(child, &status, 0) != child)
		say("MVPINIT 21 REMAP error step=wait error=%d", errno);
	else if (WIFEXITED(status) && WEXITSTATUS(status) == 0)
		finish();
	else
		say("MVPINIT 21 REMAP error step=child error=%d",
		    WIFEXITED(status) ? WEXITSTATUS(status) :
		    128 + WTERMSIG(status));
	failed = 1;
	finish();
}

/*
 * restart's roles (planning/mvp-m18-design.md, 4.13 and 5.2; the top of
 * this file): the words' tags (ASCII BEST, BEAK, BEIN, BERQ, BERS, BECN),
 * a word of tag TAG and number N, the waits' bound, the memory that M's
 * child leaves free, and its unit, and the takes that a run prints.
 */
#define RS_STAGE	0x42455354UL
#define RS_ACK		0x4245414bUL
#define RS_INTENT	0x4245494eUL
#define RS_REQUEST	0x42455251UL
#define RS_RESPONSE	0x42455253UL
#define RS_MEMORY	0x4245434eUL
#define RS_WORD(tag, n)	((tag) << 32 | (unsigned long)(n))
#define RS_WAIT_MS	10000UL
#define RS_MARGIN	0x800000UL
#define RS_GRAIN	0x200000UL
#define RS_TAKES	64UL

/*
 * The test reset (guest/mgmt/be-mgmt.c), in the plain guest alone: one SBI
 * system reset with this type and reason, and its error if it returns.
 */
struct be_mgmt_reset {
	__u64 type;
	__u64 reason;
	__s64 error;
};

#define BE_MGMT_IOC_RESET	_IOWR('B', 0x45, struct be_mgmt_reset)

_Static_assert(BE_MGMT_IOC_RESET == 0xc0184245UL,
	       "the test reset is be-mgmt.ko's");

/*
 * The management call (guest/mgmt/be-mgmt.c), in the plain guest alone:
 * one call of the extension's function with this target and these bits,
 * and its SBI error and value.
 */
struct be_mgmt_function {
	__u64 function;
	__u64 target;
	__u64 bits;
	__s64 error;
	__u64 value;
};

#define BE_MGMT_IOC_FUNCTION	_IOWR('B', 0x44, struct be_mgmt_function)

_Static_assert(BE_MGMT_IOC_FUNCTION == 0xc0284244UL,
	       "the management call is be-mgmt.ko's");

/*
 * The doorbell's log (guest/mgmt/be-mgmt.c), in the plain guest alone: its
 * oldest record not yet read, or EAGAIN: the take's number in the run, the
 * time CSR and sip at the handler's entry, and its call's error and value.
 */
struct be_mgmt_taken {
	__u64 seq;
	__u64 time;
	__u64 sip;
	__s64 error;
	__u64 value;
};

#define BE_MGMT_IOC_TAKEN	_IOR('B', 0x46, struct be_mgmt_taken)

_Static_assert(BE_MGMT_IOC_TAKEN == 0x80284246UL,
	       "the doorbell's log is be-mgmt.ko's");

/*
 * The arguments; the stage that VS domain 1's run is in (its stage read,
 * then each sync's); the run's beats; the run's bits, to which each take
 * that succeeded adds its bits, and from which each D that was met
 * cleared its own; the log's records that it has read.
 */
static const char *const rs_kinds[MVP_RESTART_KINDS + 1UL] = {
	"other", "reboot", "panic", "reset", "end", "sync"
};
static struct mvp_restart rs;
static unsigned long rs_stage, rs_count, rs_have, rs_takes;

/* The time CSR, which Linux lets user space read. */
static unsigned long rs_time(void)
{
	unsigned long now;

	__asm__ __volatile__("rdtime %0" : "=r"(now));
	return now;
}

/* Line 22 or 25: FORMAT's text, then " count=<c> time=<t>". */
static void rs_say(const char *format, ...)
	__attribute__((format(printf, 1, 2)));
static void rs_say(const char *format, ...)
{
	char head[LINE_CAPACITY];
	va_list args;

	va_start(args, format);
	(void)vsnprintf(head, sizeof(head), format, args);
	va_end(args);
	say("%s count=%lu time=%lu", head, rs_count, rs_time());
}

/*
 * The doorbell's log, drained: each record as line 24, the run's first
 * RS_TAKES of them, then line takes once; the bits of each take that
 * succeeded added to the run's.
 */
static void rs_drain(void)
{
	struct be_mgmt_taken taken;

	while (_syscall(__NR_ioctl, mgmt_fd, BE_MGMT_IOC_TAKEN, &taken) == 0) {
		if (rs_takes < RS_TAKES)
			say("MVPINIT 24 TAKE seq=%llu time=%llu sip=0x%llx "
			    "error=%lld bits=0x%llx", taken.seq, taken.time,
			    taken.sip, taken.error, taken.value);
		else if (rs_takes == RS_TAKES)
			say("MVPINIT 22 RESTART takes printed=%lu", RS_TAKES);
		++rs_takes;
		if (taken.error == 0)
			rs_have |= taken.value;
	}
}

/* For ever, draining: the run's peer, or the boot's budget, ends it. */
static void rs_idle(void) __attribute__((noreturn));
static void rs_idle(void)
{
	for (;;) {
		rs_drain();
		sleep_ms(10UL);
	}
}

/* For ever, with no line and no take: a failed run's, and M's child's. */
static void rs_quiet(void) __attribute__((noreturn));
static void rs_quiet(void)
{
	for (;;)
		sleep_ms(10UL);
}

/* MS milliseconds of CLOCK_MONOTONIC, draining the log 1 ms apart. */
static void rs_sleep(unsigned long ms)
{
	unsigned long start = monotonic_ns(), now;

	for (;;) {
		rs_drain();
		now = monotonic_ns();
		if (now < start || now - start >= ms * NS_PER_MS)
			return;
		sleep_ms(1UL);
	}
}

/* The run fails: line 05, then rs_quiet(). */
static void rs_fail(void) __attribute__((noreturn));
static void rs_fail(void)
{
	failed = 1;
	say("MVPINIT 05 RESULT fail");
	rs_quiet();
}

/* A step of the run's set-up failed with ERROR, an errno: line error. */
static void rs_error(const char *step, long error) __attribute__((noreturn));
static void rs_error(const char *step, long error)
{
	say("MVPINIT 22 RESTART error step=%s error=%ld", step, error);
	rs_fail();
}

/*
 * Step N's wait, WHAT: WORD polled 1 ms apart, the log drained before each
 * read, until (*WORD & MASK) is WANT, or, with DIFFER, is not; the word
 * read. After RS_WAIT_MS of CLOCK_MONOTONIC, line stall, and the run
 * fails.
 */
static unsigned long rs_wait(volatile unsigned long *word, unsigned long mask,
			     unsigned long want, int differ, unsigned long n,
			     const char *what)
{
	unsigned long start = monotonic_ns(), value, now;

	for (;;) {
		rs_drain();
		value = *word;
		if (((value & mask) == want) != differ)
			return value;
		now = monotonic_ns();
		if (now < start || now - start >= RS_WAIT_MS * NS_PER_MS) {
			rs_say("MVPINIT 22 RESTART stall n=%lu want=%s value=0x%lx",
			       n, what, value);
			rs_fail();
		}
		sleep_ms(1UL);
	}
}

/* fence w, w, then WORD := VALUE: a protocol word after its data. */
static void rs_publish(volatile unsigned long *word, unsigned long value)
{
	__asm__ __volatile__("fence w, w" ::: "memory");
	*word = value;
}

/* WORD's stage, 1 to MVP_RESTART_LISTS, or 0 when it is no stage word. */
static unsigned long rs_stage_of(unsigned long word)
{
	unsigned long stage = word & 0xffffffffUL;

	return word >> 32 == RS_STAGE && stage <= MVP_RESTART_LISTS ?
	       stage : 0UL;
}

/*
 * VS domain 1's acknowledgement of its stage: at its run's start (N 0), or
 * after a sync's go at step N.
 */
static void rs_ack(unsigned long n)
{
	rs_publish(&anchor_page[1][0], RS_WORD(RS_ACK, rs_stage));
	if (n == 0)
		rs_say("MVPINIT 22 RESTART ack write=%lu", rs_stage);
	else
		rs_say("MVPINIT 22 RESTART ack write=%lu n=%lu", rs_stage, n);
}

/*
 * The management module, its device, and both pages, read-write, as
 * open_anchor() maps M2's: the request page in anchor_page[0], the
 * response page in anchor_page[1], where make_denials() finds them.
 */
static void rs_open(void)
{
	unsigned long index;
	long loaded;
	int fd = open(MGMT_MODULE, O_RDONLY);

	if (fd < 0) {
		loaded = -(long)errno;
	} else {
		loaded = _syscall(__NR_finit_module, fd, "", 0);
		(void)close(fd);
	}
	if (loaded != 0)
		rs_error("module", -loaded);
	mgmt_fd = open(MGMT_DEVICE, O_RDWR);
	if (mgmt_fd < 0)
		rs_error("device", errno);
	for (index = 0; index < MVP_PAGES_WRITABLE; ++index) {
		anchor_page[index] = map_page(rs.pages.page[index],
					      PROT_READ | PROT_WRITE);
		if (anchor_page[index] == NULL)
			rs_error("pages", errno);
	}
}

/*
 * Step N, N<KIND>: the intent in response word 1, then the wait until
 * request word 0 is no longer the run's stage, and line go. For a sync,
 * the run goes on in the new stage, which it acknowledges.
 */
static void rs_intent(unsigned long kind, unsigned long n)
{
	unsigned long word;

	rs_publish(&anchor_page[1][1], RS_WORD(RS_INTENT, kind << 8 | rs_stage));
	rs_say("MVPINIT 22 RESTART intent write=%lu kind=%s n=%lu", rs_stage,
	       rs_kinds[kind], n);
	word = rs_wait(anchor_page[0], ~0UL, RS_WORD(RS_STAGE, rs_stage), 1, n,
		       "go");
	rs_stage = rs_stage_of(word);
	rs_say("MVPINIT 22 RESTART go stage=%lu word=0x%lx n=%lu", rs_stage,
	       word, n);
	if (rs_stage == 0)
		rs_error("stage", EINVAL);
	if (kind == MVP_RESTART_SYNC)
		rs_ack(n);
}

/*
 * Step N, T: the test reset, with line 25 before it and, if it returns,
 * after it; an error other than the one expected fails the run.
 */
static void rs_reset(const struct mvp_restart_step *step, unsigned long n)
{
	struct be_mgmt_reset call = { step->a, step->b, 0 };
	char expect[8] = "any";
	long ret;

	rs_say("MVPINIT 25 RESET how=call type=0x%x reason=0x%lx n=%lu",
	       step->a, step->b, n);
	ret = _syscall(__NR_ioctl, mgmt_fd, BE_MGMT_IOC_RESET, &call);
	if (ret != 0) {
		rs_say("MVPINIT 25 RESET returned ioctl=%ld n=%lu", -ret, n);
		rs_fail();
	}
	if (step->expect)
		(void)snprintf(expect, sizeof(expect), "%d", step->error);
	rs_say("MVPINIT 25 RESET returned error=%lld expect=%s ok=%d n=%lu",
	       (long long)call.error, expect,
	       !step->expect || call.error == step->error, n);
	if (step->expect && call.error != step->error)
		rs_fail();
}

/*
 * Step N, C: one call of the management extension, with line 23 before it
 * and after it; a refused ioctl, or an error other than the one expected,
 * fails the run.
 */
static void rs_call(const struct mvp_restart_step *step, unsigned long n)
{
	struct be_mgmt_function call = { step->a, step->b, step->c, 0, 0 };
	char expect[8] = "any";
	long ret;

	rs_say("MVPINIT 23 CALL n=%lu fid=%u target=%lu bits=0x%lx", n,
	       step->a, step->b, step->c);
	ret = _syscall(__NR_ioctl, mgmt_fd, BE_MGMT_IOC_FUNCTION, &call);
	if (ret != 0) {
		rs_say("MVPINIT 23 DONE n=%lu fid=%u ioctl=%ld", n, step->a,
		       -ret);
		rs_fail();
	}
	if (step->expect)
		(void)snprintf(expect, sizeof(expect), "%d", step->error);
	rs_say("MVPINIT 23 DONE n=%lu fid=%u error=%lld value=0x%llx expect=%s "
	       "ok=%d", n, step->a, (long long)call.error,
	       (unsigned long long)call.value, expect,
	       !step->expect || call.error == step->error);
	if (step->a == MVP_RESTART_TAKE && call.error == 0)
		rs_have |= call.value;
	if (step->expect && call.error != step->error)
		rs_fail();
}

/* Step N, K: the free words of its own page, each its tag and index. */
static void rs_fill_page(unsigned long n)
{
	int host = rs.role == MVP_RESTART_HOST;
	volatile unsigned long *page = anchor_page[host ? 0 : 1];
	unsigned long tag = host ? RS_REQUEST : RS_RESPONSE;
	unsigned long first = host ? 1UL : 2UL, index;

	for (index = first; index < CHANNEL_WORDS; ++index)
		page[index] = RS_WORD(tag, index);
	__asm__ __volatile__("fence w, w" ::: "memory");
	rs_say("MVPINIT 22 RESTART fill page=0x%lx words=%lu first=0x%lx n=%lu",
	       rs.pages.page[host ? 0 : 1], CHANNEL_WORDS - first,
	       RS_WORD(tag, first), n);
}

/*
 * M's child: the memory that the kernel reports free, less RS_MARGIN, in
 * RS_GRAIN units, mapped and written, each word its tag and its index from
 * 1; the count of words to FD; then it keeps the memory to the run's end,
 * and never reads the doorbell's log, which is pid 1's. A failure exits
 * with its errno.
 */
static void rs_fill_child(int fd) __attribute__((noreturn));
static void rs_fill_child(int fd)
{
	struct sysinfo info;
	unsigned long bytes, index, *words;
	long ret = _syscall(__NR_sysinfo, &info);

	if (ret != 0)
		_exit((int)-ret);
	bytes = info.freeram * info.mem_unit;
	if (bytes < RS_MARGIN + RS_GRAIN)
		_exit(ENOMEM);
	bytes = (bytes - RS_MARGIN) & ~(RS_GRAIN - 1UL);
	words = mmap(NULL, bytes, PROT_READ | PROT_WRITE,
		     MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
	if (words == MAP_FAILED)
		_exit(errno);
	for (index = 0; index < bytes / sizeof(*words); ++index)
		words[index] = RS_WORD(RS_MEMORY, index + 1UL);
	if (write(fd, &index, sizeof(index)) != (ssize_t)sizeof(index))
		_exit(EIO);
	rs_quiet();
}

/* Step N, M: rs_fill_child() in a child, which keeps pid 1 out of reach. */
static void rs_fill_memory(unsigned long n)
{
	unsigned long words = 0;
	int pipefd[2], status = 0;
	pid_t child;

	if (pipe(pipefd) != 0)
		rs_error("fill", errno);
	child = fork();
	if (child == 0)
		rs_fill_child(pipefd[1]);
	if (child < 0)
		rs_error("fill", errno);
	(void)close(pipefd[1]);
	if (read(pipefd[0], &words, sizeof(words)) != (ssize_t)sizeof(words)) {
		(void)waitpid(child, &status, 0);
		rs_error("fill", WIFEXITED(status) ? WEXITSTATUS(status) :
			 128 + WTERMSIG(status));
	}
	(void)close(pipefd[0]);
	rs_say("MVPINIT 22 RESTART fill memory words=%lu first=0x%lx n=%lu",
	       words, RS_WORD(RS_MEMORY, 1UL), n);
}

/*
 * Step N, R, or X when BY_EXIT: line 05 and line 25; then Linux's reboot,
 * or pid 1's exit, which panics the kernel.
 */
static void rs_end(int by_exit, unsigned long n) __attribute__((noreturn));
static void rs_end(int by_exit, unsigned long n)
{
	say("MVPINIT 05 RESULT %s", failed ? "fail" : "pass");
	rs_say("MVPINIT 25 RESET how=%s n=%lu", by_exit ? "panic" : "reboot",
	       n);
	if (by_exit)
		exit(0);
	(void)reboot(LINUX_REBOOT_CMD_RESTART);
	rs_error("reboot", errno);
}

/* Step N of the run's list (guest/mvp-io-args.h's letters). */
static void rs_step(const struct mvp_restart_step *step, unsigned long n)
{
	volatile unsigned long *request = anchor_page[0];
	volatile unsigned long *response = anchor_page[1];
	unsigned long index, word;

	switch (step->op) {
	case 'S':
		rs_publish(request, RS_WORD(RS_STAGE, step->a));
		rs_say("MVPINIT 22 RESTART stage write=%u n=%lu", step->a, n);
		break;
	case 'A':
		(void)rs_wait(response, ~0UL, RS_WORD(RS_ACK, step->a), 0, n,
			      "ack");
		rs_say("MVPINIT 22 RESTART ack seen=%u n=%lu", step->a, n);
		break;
	case 'I':
		word = rs_wait(&response[1], 0xffffffff000000ffUL,
			       RS_WORD(RS_INTENT, step->a), 0, n, "intent");
		index = word >> 8 & 0xffUL;
		rs_say("MVPINIT 22 RESTART intent seen=%u kind=%s n=%lu",
		       step->a, rs_kinds[index <= MVP_RESTART_KINDS ? index : 0],
		       n);
		break;
	case 'N':
		rs_intent(step->a, n);
		break;
	case 'W':
		rs_sleep(step->a);
		break;
	case 'B':
		for (index = 0; index < step->a; ++index) {
			rs_sleep(step->b);
			++rs_count;
			rs_say("MVPINIT 22 RESTART beat n=%lu", n);
		}
		break;
	case 'T':
		rs_reset(step, n);
		break;
	case 'C':
		rs_call(step, n);
		break;
	case 'D':
		/* Its own bits alone: one take may bring a later D's too. */
		word = rs_wait(&rs_have, step->b, step->b, 0, n, "bits");
		rs_say("MVPINIT 22 RESTART bits want=0x%lx have=0x%lx n=%lu",
		       step->b, word, n);
		rs_have &= ~step->b;
		break;
	case 'K':
		rs_fill_page(n);
		break;
	case 'M':
		rs_fill_memory(n);
		break;
	case 'E':
		finish();
	case 'R':
	case 'X':
		rs_end(step->op == 'X', n);
	default:
		rs_say("MVPINIT 22 RESTART hold n=%lu", n);
		rs_idle();
	}
}

/*
 * restart's roles: lines 01, 02, args, and script; the module and the
 * pages; VS domain 1's stage read; the denials, in a child, as M2's roles
 * make them; VS domain 1's acknowledgement; then the steps of the run's
 * list, whose last one ends the run. A set-up that fails, or a denial that
 * is not seen, holds the run.
 */
static void restart_main(int argc, char **argv) __attribute__((noreturn));
static void restart_main(int argc, char **argv)
{
	unsigned char digest[BE_MVP_SHA256_BYTES];
	char hex[2UL * BE_MVP_SHA256_BYTES + 1UL];
	unsigned long word, index, missed, list = 0;
	int status = 0;
	pid_t child;

	io_start(argc, argv);
	if (mvp_restart_args(argc, argv, &rs) != MVP_RESTART_VALID)
		rs_error("args", EINVAL);
	say("MVPINIT 22 RESTART args role=%s request=0x%lx response=0x%lx "
	    "denials=%lu", rs.role == MVP_RESTART_HOST ? "host" : "prot",
	    rs.pages.page[0], rs.pages.page[1], rs.pages.denials);
	be_mvp_sha256((const be_u8 *)rs.text, rs.bytes, digest);
	hex_of(digest, hex);
	say("MVPINIT 22 RESTART script lists=%lu steps=%lu sha256=%.16s",
	    rs.lists, rs.steps, hex);
	rs_open();
	if (rs.role == MVP_RESTART_PROT) {
		word = rs_wait(anchor_page[0], ~0UL, 0UL, 1, 0UL, "stage");
		rs_stage = rs_stage_of(word);
		rs_say("MVPINIT 22 RESTART stage read=%lu word=0x%lx", rs_stage,
		       word);
		if (rs_stage == 0 || rs_stage > rs.lists ||
		    rs.first[rs_stage - 1UL] == rs.first[rs_stage])
			rs_error("stage", EINVAL);
		list = rs_stage - 1UL;
	}
	if (rs.pages.denials != 0) {
		missed = rs.pages.denials;
		child = fork();
		if (child == 0)
			_exit((int)make_denials(&rs.pages));
		if (child > 0 && waitpid(child, &status, 0) == child &&
		    WIFEXITED(status))
			missed = (unsigned long)WEXITSTATUS(status);
		if (missed != 0)
			rs_error("denials", (long)missed);
	}
	if (rs.role == MVP_RESTART_PROT)
		rs_ack(0UL);
	for (index = rs.first[list]; index < rs.first[list + 1UL]; ++index) {
		rs_step(&rs.step[index], index - rs.first[list] + 1UL);
		rs_drain();
	}
	rs_idle();
}

int main(int argc, char **argv)
{
	if (argc > 0 && argv[0] != NULL && strcmp(argv[0], "/init") == 0 &&
	    mvp_io_role(argc, argv) != MVP_IO_NONE)
		io_main(argc, argv);
	if (argc > 0 && argv[0] != NULL && strcmp(argv[0], "/init") == 0 &&
	    mvp_remap_role(argc, argv) != MVP_REMAP_NONE)
		remap_main(argc, argv);
	if (argc > 0 && argv[0] != NULL && strcmp(argv[0], "/init") == 0 &&
	    mvp_restart_role(argc, argv) != MVP_RESTART_NONE)
		restart_main(argc, argv);
	return mvp_init_main(argc, argv);
}
