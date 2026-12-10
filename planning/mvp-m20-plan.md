<!-- SPDX-License-Identifier: GPL-3.0-only -->
<!-- Copyright (C) 2026 James Morris <jmorris@namei.org> -->

# MVP 2.0 milestone M20 plan: the first non-Linux VS domain

This plan bounds milestone M20. It is step (6) of MVP 2.0 in the
[MVP plan](mvp-plan.md) (S3-C.2): "the first non-Linux domain", chosen
by a bake-off, which the
[runtime sidebar](sidebar-minimal-vs-runtimes.md) left open, of four
of its candidates, "with its candidate set kept or explicitly
narrowed, LiteBox among them", "after the service ABI is
demonstrated". S3-C.2 has the bake-off reopen the sidebar's "do not
select" for LiteBox.

This plan tries four candidates: minimal Linux, as the control; a
purpose-built Rust runtime, as the calibration control; Hermit; and
seL4 with Microkit. It does not try the rest of the sidebar's set,
LiteBox among them, each for the reason that section 5.1 gives. By the
responsible human's answer to Q12 (2026-12-10), a port of LiteBox to
RISC-V is not in M20.

Plan revision S3-F, accepted on 2026-12-10 (`fee63d03`), makes this
step a minor release of MVP 2.0's line (S3-F.3), and reads its last
condition as met by M15's channel protocol "for step (6)'s first
stages" (S3-F.1). This plan rests on that revision: S3-C.2's order
alone keeps step (6) behind the completion of step (5), which M18 does
not complete.

It is written on the responsible human's `step 6 plan: go` of
2026-12-10. The working name M20 follows M19; this plan proposes it,
and the responsible human's sign-off fixes it. "M20" is also a row's
label in the hostile-monitor tables of M11, which name no milestone.
M20 runs under emulation. It plans nothing on the board, and sends
nothing to anyone.

## Status

**Proposed by the commit that adds this page**, on the public
development line, where each commit is prepared unsigned and the
responsible human signs it off and pushes it. If that commit is on the
public `main` with the responsible human's `Signed-off-by`, this plan
is accepted as written, with Q1 to Q12 at their defaults (Q12's is his
answer of 2026-12-10), with the decision that section 13 makes by name,
and with its readings. Any other answer needs a revised commit before
the sign-off. The signed commit differs from the one reviewed only by
that line and its committer date; if it must be rebased first, the
internal record says so. The project's internal records keep both
commit IDs and the instruction.

The commit that adds this page follows Plan revision S3-F, which the
responsible human accepted on 2026-12-10 (`fee63d03`). The commit
changes the text of no accepted document, and no file under `model/` or
`mvp/`.

## 1. What M20 is

- **A VS domain whose service runtime is not Linux.** The MVP's service
  scenarios run Linux in every VS domain; the probe images run a
  freestanding stub of the project's own, which serves nothing. The
  boot image holds one kernel file, which the monitor places in both VS
  domains; the payload check takes a RISC-V Linux Image header and
  nothing else (`mvp/src/mvp-payload.c`), and the boot image's link
  rules lay out one kernel file and two device trees
  (`mvp-guest-payload.S`, `mvp-boot.lds`). M20 puts another runtime in
  one VS domain, beside Linux in the other (Q2), under the monitor,
  under emulation. A runtime, here, is what a VS domain runs in place of
  Linux's kernel and its init.
- **Chosen by a bake-off.** Before the committed build, each of the
  four candidates that this plan tries (section 5.1) is tried in
  scratch, under one
  common scratch adapter of the MVP's monitor and under the emulator of
  record, by the runtime sidebar's eight steps. A design then chooses
  one by the bake-off's record and section 5.3's rule. If none is
  eligible, M20 stops there (stop 9).
- **What the runtime does there (Q3).** By default, the protected VS
  domain's part in M2's `anchor`, in a scenario of M20's own (M20-R2).
  It reads the secret page once. It answers the other VS domain's
  requests 1 to 4, each with HMAC-SHA-256 keyed by the secret over the
  request's number, as eight little-endian bytes, and its 64-byte
  message, writing the digest to the response page. The fifth request,
  made while it is paused, goes unanswered, as in `anchor`. Its two
  management calls, a pause and a termination of the other VS domain,
  are refused by the grants. Its one denied store, made from VU mode,
  is delivered to it as an access fault, after which it runs on. The
  other VS domain pauses it and terminates it with M2's management
  calls. `anchor`'s policy and sealed configuration do not change.
- **What M20 is not.** It is not a general guest, a second kind of
  Linux, or a runtime that M20 uses for any part but this one. Nothing
  of it runs on the board. The runtime is not restarted (Q7). No VS
  domain gets FP or vector state (Q4), another SBI extension (Q6),
  another interrupt, or a device. The policy, the security model, the
  abstract model, the layout's header, and the measurement log's format
  do not change. No proof is made about the runtime.
- **One result, one release.** M20's result is accepted by the sign-off
  of its range. A minor release of MVP 2.0's line follows it (S3-F.4),
  numbered in the order of release (S3-F's Q70), which builds, runs,
  and passes its gates of record on its own (S3-F.3).

## 2. Inputs

| Input | Version | Use |
| --- | --- | --- |
| The development line | The public `main` at `fee63d03` (2026-12-10), which accepts Plan revision S3-F; its `mvp/` tree is that of `9eb466fe` (2026-12-09) | The monitor's offer to a VS domain; the scenarios; the checks; what M8's records bind |
| The runtime sidebar | As checked on 2026-07-23 | The candidate set; the minimum VS platform contract; the bake-off's eight steps; its disposition |
| The LiteBox analysis | [The candidates of 2026-10-31](post-rc3-candidates-2026-10-31.md) | LiteBox at `df2433ba` (2026-10-29) |
| The candidates' sources | Hermit's kernel repository at `2d4d271d` (2026-12-09), which now holds its loader (0.5.9) and its application crates too, the earlier `hermit-rs` (read at `571c2d2`) and loader repositories being archived; seL4 17.0.0 and its development line at `b094156f` (2026-12-09); Microkit at `eb16d47` (2026-11-19, `VERSION` `2.4.0-dev`); `seL4_tools` at `6481cc9` (2026-11-26), for a kernel with a root task of a trial's own (section 5.1); the rust-embedded `riscv` crates at `1e0c91df` (`riscv` 0.16.1, `riscv-rt` 0.18.0); `sbi-rt` 0.0.4 at `85734051`; Tock `a7ebdd49`; Unikraft's `staging` at `6b43e325`; Redox's kernel `85743b65` and bootloader `f3d9261b`; LiteBox `ba428fd8` (2026-12-07) | Section 3.3. At M20-2 each candidate is pinned again, by commit and date, as one coherent build recipe: its kernel, its loader, its application or system, its SDK, and its tools |
| The emulator | QEMU `v10.2.2`, the MVP's tool lock's | Every trial, and every run of the build |
| The RISC-V privileged architecture | The ISA manual's hypervisor chapter, at a commit pinned at M20-2 | The denial path's conditions (section 3.1) |
| Fedora 44's Rust | `rust`, `rust-src`, and `cargo` at `1.94.1-1.fc44` in its release repository and `1.100.0-1.fc44` in its updates repository, as listed on 2026-12-10, and at `1.99.1-2.fc44` on the host of record; no standard library for a bare-metal RISC-V target among its packages | Q9 |

## 3. What is known at the start

### 3.1 What the monitor offers a VS domain

Read from the monitor's source at the base, for `anchor`'s VS domains,
which are the offer that M20's runtime meets. Where this plan says
today's offer, budgets, or Image, it means those of `anchor`'s images at
the plan's base, `fee63d03`, whose `mvp/` tree is that of `9eb466fe`.

| Item | What the monitor does | Where |
| --- | --- | --- |
| The image | One kernel file, placed in both VS domains, at most `KERNEL_FILE_MAX` (4 MiB), with a RISC-V Linux Image header: its two magic numbers, a `text_offset` of `0x200000`, little endian, and an `image_size` at least the file's size and at most 8 MiB. The boot image at most `BOOT_IMAGE_MAX` (`0x4a7000`) | `mvp-payload.c` (`layout_valid()`, `kernel_check()`); `mvp-boot.lds`; `mvp-layout.h` |
| The entry | GPA `0x80200000`, with `a0` zero and `a1` the device tree's GPA, `0x83e00000`, in a 64 MiB window, which is cleared before the kernel file and the tree are placed in it. The VS domain is entered in VS mode with `vsatp` Bare and `vsstatus` holding UXL alone; `henvcfg.STCE` is set, so it has Sstc's timer of its own beside SBI TIME; illegal-instruction exceptions, among others, are delegated to it | `mvp-layout.h`; `mvp-runtime.c` (`clear_guest_ram()`); `mvp-sbi.c` (`be_mvp_vcsr_initial()`); `mvp.h`; `mvp-trap.S` |
| The device tree | One hart with its CPU interrupt controller and `timebase-frequency`, one memory node, `/chosen`'s `bootargs`, and no device. The CPU node names `mmu-type` `riscv,sv39`, `riscv,isa-base` `rv64i`, and `riscv,isa-extensions` `i`, `m`, `a`, `c`, `zicsr`, `zifencei`, `zihintpause`, `zba`, `zbb`, `zbs`, `sstc`, and `svade`: no `f`, `d`, or `v`. Neither Hermit's kernel nor seL4 reads these properties; each takes its ISA from its build. `timebase-frequency` is the scenario's, 24,000,000 for `anchor`, and the emulator of record counts `time` at 10 MHz: Hermit reads the tree's value at boot, and seL4's platform for the emulator fixes 10,000,000 at build time. `io-service`'s I/O service VS domain has an interrupt route of its own, which is that scenario's and not M20's | `mvp/guest/mvp-guest.dts.in`; `gen-dts.py`; the image checker |
| SBI | Base, TIME (`set_timer`), DBCN, and SRST. SRST's shutdown with no reason stops the calling VS domain alone, and the run goes on; a cold or warm reboot ends the run as a guest reboot, and a shutdown for a system failure ends it as a guest failure. M2's management extension, in an image whose accepted exits name it, as `anchor`'s do, for both VS domains: the probe answers 1, and the implementation version is 6 (5 without it). A function other than a pause or a termination is answered `SBI_ERR_NOT_SUPPORTED` on the caller's own hart; hart 0 decides each pause and termination by the caller's grants: a target that does not exist, `SBI_ERR_INVALID_PARAM`; no grant, `SBI_ERR_DENIED`; a granted call on a target whose state does not admit it (a pause of a target that is not running; a termination of one that is neither running nor paused), `SBI_ERR_INVALID_STATE`. A call of any other extension returns `SBI_ERR_NOT_SUPPORTED`, and the VS domain resumes | `mvp-sbi.c` (`sbi_srst()`, `sbi_mgmt()`, `be_mvp_mgmt_decide()`); `gen-scenario.py` |
| Interrupts | The VS timer alone | `mvp-trap.S` |
| FP and vector | None: the HS-level `sstatus.FS` and `.VS` are 0 whenever a VS domain runs, so an FP or vector instruction in the guest raises an illegal-instruction exception in the guest, whatever its own `sstatus` holds | `mvp-trap.S`; the ISA manual's hypervisor chapter |
| Limits | A VS domain's exits, the monitor's own ticks on its hart aside, count against the exit ceiling, 1,048,576 for `anchor`, past which the run ends; the run ends as `run-timeout` at its budget, `0x100000000` ticks of `time` | `mvp-sbi.c`; `mvp-hart.c`; `mvp-layout.h`; `mvp/scenarios/anchor/` |
| Console | Lines of at most 256 bytes, a longer one split; a DBCN write takes at most 256 bytes, from a buffer inside the window; a line feed ends a line, a carriage return is dropped, and any other byte outside `0x20` to `0x7e` is printed as `?`; a full ring ends the run. A DBCN read is answered `SBI_ERR_DENIED` for a VS domain without the console-input grant, which neither of `anchor`'s has. Hermit's kernel makes one SBI call for each byte that it prints, and so does Microkit's loader where its build prints: each is an exit | `mvp-sbi.c`; `mvp.h` |
| Counters | `time` alone: `hcounteren` holds TM, so `cycle` and `instret` are not enabled for VS mode | `mvp.h` |
| A denied access | Taken as a denial only where the image's accepted exits name it (`accept_denial`); the cause is a fetch, load, or store guest-page fault; the trap came from VU mode, with `hstatus.GVA` set; `htval` is within its limit; `htinst` is zero or the transformed load or store that the cause allows; `vstvec`'s mode is direct or vectored; and the guest physical address lies outside the VS domain's window and has no mapping, or is a store to a leaf that lacks W. It is injected as the matching access fault, and the VS domain resumes at its `vstvec`. Any other guest-page fault ends the run | `mvp-sbi.c`, `be_mvp_denial_decide()`, M8's leaf A |
| `anchor`'s pages | The request page at GPA `0x84000000`, the response page at `0x84001000`, and the secret page at `0x84002000`, each a 4 KiB leaf | `mvp/scenarios/anchor/` |
| Measurement | M9's log records each VS domain's kernel file and device tree as placed, and `anchor`'s secret page in the protected VS domain's stream; no VS-domain hart starts unless each VS domain's launch register equals the value that the build expects. The build's generator and the reference take one kernel file for both streams | `mvp-log.c`, `mvp-runtime.c`; `gen-scenario.py`, `gen-reference.py`; `mvp/docs/log-profile.md` |

### 3.2 What assumes Linux

Of the monitor's code, the payload's checks and the boot image's link
rules depend on a Linux-format input: the Image header, and one kernel
file. Comments elsewhere, in `mvp-trap.S` among them, describe how
Linux guests behave. The tools assume Linux in many places:
`gen-payload.py` (one kernel file); `gen-scenario.py` (a kernel `Image`,
a program `/init`, the kernel's command line and the init's lines, and
one kernel file for both measurement streams); each scenario's
expected lines and rejected substrings; `check-capture.py`, which reads
the kernel's own lines; `check-image.py` (the Image header, and the
payload layout's 64 bytes); `gen-reference.py` and `log_module.py`
(one staged kernel, named `guest/Image`); the log profile's words for
the kernel record; the licence manifest; and the tool lock, which holds
no Rust.

The security model states its invariants of VS domains, harts, and
pages. Its instances, its threat model's descriptions, and Revision 7's
sentence on a reboot name Linux guests. The design reads each clause
that M20's images touch (rule 2).

Rows of MVP 1.0's claim ledger name Linux, among them C-11, "The
Beryllium MVP runs Linux guests, one per hart, in separate G-stage
domains.", and C-22, on guest inputs "built from unmodified upstream
Linux v7.2"; C-08 and C-16 name "the untrusted Linux domain", and C-51's
launch measurement is scoped to "the Linux-guest runs the ledger
identifies". None changes: each stays true of its own evidence. M20's
claim is a page of its own, and the design classifies each earlier
clause as unchanged, or as not applicable to M20's images (section 7,
item 10).

### 3.3 The candidates

As read upstream on 2026-12-09, at the commits of section 2. No
candidate was built or run for this plan; the facts about minimal Linux
are those of the tree's accepted runs. In each pinned tree's
documentation and tests, no record was found of a candidate other than
Linux running under a RISC-V hypervisor. Each fact is the pinned
tree's. Section 5.1 says which are tried.

| Candidate | What it is | Where it stands against section 3.1 |
| --- | --- | --- |
| Minimal Linux | Today's guest | The control (section 5.2). Its role maps the three pages through `/dev/mem`, at the addresses that `bootargs` gives (`be.pages=`), and makes its management calls through the project's kernel module |
| A purpose-built Rust `no_std` runtime | The project's own, small | Would take the offer as it is: its SBI calls would be DBCN, TIME, SRST, and the role's management calls; a `riscv64imac-unknown-none-elf` build is soft-float, which the linked code must show; it needs the Image header and a step into VU mode for its denied store. It would map the three pages at their GPAs, from `bootargs`, in page tables of its own. The rust-embedded crates support a program that starts in S-mode under SBI firmware |
| Hermit | A Rust unikernel: a kernel linked with one application, and a loader | Its in-tree loader, built `riscv64imac` and soft-float, reads one ELF of the kernel linked with its application from a `/chosen` module of the device tree, or from `/chosen`'s initrd properties, neither of which the monitor's tree carries; the kernel and the application are built `riscv64gc`, hard-float, and the kernel sets its own `sstatus.FS` at start-up, so its first FP instruction raises an illegal-instruction exception in it (section 3.1). The kernel repository pins nightly Rust (`nightly-2026-12-01`) for the kernel, the loader, and the application crates. On the paths read it calls DBCN, TIME, and SRST on one hart; its devices are features to choose. Its kernel maps the devices that the tree names, and none of the three pages, which lie outside the tree's memory and in no node: a mapping of them would be added; the application receives `bootargs`. It lacks here: FP off; the Image header; its ELF handed over without `/chosen`; and a user mode: its application runs in S-mode, so a denied access of its own ends the run |
| seL4 with Microkit | A microkernel, and the framework that builds its systems | The kernel makes legacy SBI calls on the paths read: set timer, console output where its build prints (console input too, in debug builds), and shutdown, which the monitor answers `SBI_ERR_NOT_SUPPORTED`; its multi-hart paths make more. Its F and D options are on by default. Microkit builds an MCS kernel, and sets the kernel's printing in its `debug` configuration and that configuration's multicore copy alone. Its `qemu_virt_riscv64` system has a loader of its own linked at `0x90000000`, a 2 GiB platform, four cores in its multicore configurations, and the kernel's interrupt-controller platform; the MVP's window starts at `0x80000000` and holds 64 MiB. The loader makes SBI calls of its own: a Base probe, HSM's `hart_start` and `hart_stop` where it is not on its first hart, `hart_start` again for each further core in a multicore configuration, and DBCN's write-byte where it prints. Microkit's user library and examples are built `lp64d`, hard-float, and so is its capDL initialiser, a Rust program built for `riscv64gc-unknown-none-elf` with `RUSTC_BOOTSTRAP=1` (Q9); its loader and monitor `lp64`. Its protection domains, Microkit's term for its user programs, run in U-mode, so their denied accesses take the monitor's denial path; they make no SBI call, so the role's two management calls, and console output outside a debug build, need kernel code. It would give the three pages to a protection domain as memory regions at fixed physical addresses, in a platform whose memory map is fixed at build time. Its RISC-V proofs do not cover hypervisor mode, a VS domain, or this platform: its verified RISC-V configurations have no FPU and are for named boards, the emulator's not among them, and the one MCS configuration is for `hifive`. The kernel's files are `GPL-2.0-only`, Microkit's contributions BSD-2-Clause |
| Tock | An embedded Rust kernel | Its RISC-V board for the emulator runs in M-mode, as the emulator's firmware; no S-mode build under SBI in the pinned tree |
| Unikraft | A unikernel kit | No RISC-V architecture under `arch/` in the pinned tree |
| Redox | A general Rust OS | The pinned bootloader's RISC-V path is UEFI firmware, and the kernel expects platform devices that the offer does not give |
| LiteBox | A library OS | No RISC-V architecture or platform in the pinned tree. A VS runtime would be a new platform under its traits: start-up, traps, SBI, Sv39, and interrupts |
| OpenVMM and OpenHCL; Salus; Muen, Hubris, and Theseus | A VMM and paravisor; an HS-mode manager; separation, embedded, and research kernels | The sidebar's own reasons: "wrong category for the runtime below a service"; "wrong privilege layer and not maintained"; "not realistic K3 VS candidates" |

### 3.4 The inventory, as far as it is known now

S3-F.3 asks of this step's plan that it inventory "every change to the
boot image, the layout, the measurement, and the tool lock, and what
M8's records and the litmus record bind, with its re-proof". What is
known before the bake-off, for the defaults of Q2 and Q3:

- **The boot image.** A second kernel file, for the runtime's VS
  domain, after the first. Each file stays within `KERNEL_FILE_MAX`,
  and the whole within `BOOT_IMAGE_MAX`; neither changes. With the
  plain guest at its budget of 3 MiB (`PLAIN_GUEST_IMAGE_MAX`), 1 MiB
  of aligned room is left for the second file; with today's plain Image
  (`0x2613a4` bytes), `0x19e000`. The CHERI guest's pinned Image
  (`0x369000` bytes) leaves `0x97000`, and its budget of 4 MiB none.
- **The monitor.** The payload's layout, its checks, and its placement
  (`mvp-payload.c`, `mvp-payload.h`); the boot image's link rules
  (`mvp-guest-payload.S`, `mvp-boot.lds`); and the payload layout's
  constant, its static assertions, the placement, and the lines
  `BE_MVP:04 PAYLOAD_CHECKED` and `BE_MVP:06 PAYLOAD_PLACED`, which give
  one kernel file's size (`mvp-runtime.c`).
- **The layout.** `mvp-layout.h` does not change: `ConcreteLayout.v`
  records its digest, it is among the leaves' target digests, and the
  policy checker ties the staging extent to `BOOT_IMAGE_MAX`. The second
  file's bound lives in the payload's own files (M20-R3).
- **The tools.** `gen-payload.py`; the image checker's payload reader;
  `gen-scenario.py`, whose rule has each VS domain name the kernel
  `Image` and the program `/init`; `gen-reference.py` and
  `log_module.py`; the capture checker, which holds the `:04` and `:06`
  lines to the one pinned kernel's values in `mvp/guest/pins.txt`;
  `guest-pins.py`; the payload's host test (`tests/payload-test.c`);
  `mvp/Makefile`, where a scenario joins `MVP_SCENARIOS`; the evidence
  bundle and the record tool, which list the guest's files and hold them
  to their pins; and the build's rules that name the guest's files.
- **The measurement.** No new record and no new field. Each VS domain's
  kernel record names its own file, place, and length, in the build's
  generator and in the reference, on both paths. The reference names
  each VS domain's kernel file by a path that the log profile's
  allowlist already admits; if the design needs a name outside it, that
  is a new version of the profile, and stop 5. The runtime's VS domain's
  launch register, and the secret page's gate on it, take new values;
  the monitor's self-report digests move with its code. The identities
  that hash the scenario's name, its file, or its VS domains' kernel,
  device tree, and program names differ from `anchor`'s: the manifest
  and configuration identities (the second an input of the protected VS
  domain's launch measurement, and in the log's header beside the
  scenario file's digest), and the partition descriptor's.
- **The tool lock.** A toolchain, if the chosen runtime needs one that
  the lock does not hold (Q9), with its roles, its closure, and its
  licences.
- **What M8's records bind.** The target digests bind the pilot's two
  leaves (`mvp-sbi.c`, `mvp-ring.c`), the headers that they include
  (`mvp-layout.h` among them; `mvp-payload.h` is not), their flags, the
  frozen specification, and the verifier's closure and sources. The
  litmus record binds the compiled sequences of 89 symbols (308 lines)
  of the `two-guests` and `remap` monitors, under both toolchains; it
  covers no `anchor` monitor. Its inputs are every file under `mvp/src`,
  the Makefile, the scenarios, two generators, the policy checker, the
  port tool, the lock, `mvp/guest`, and `bringup/k3-b2`;
  `gen-payload.py`, which M20 changes, is outside those inputs (the MVP
  README's open item 174): the record's write guard does not see its
  change, and the sequences check does. Stage 1's readings cite fourteen
  symbols of `mvp-runtime.c`, `place_payload`, `log_launch`,
  `measure_log`, and `be_mvp_runtime_main` among them. The plain
  guest's size reaches GCC's compiled `be_mvp_runtime_main` as
  constants.
- **The re-proof.** The monitor's changes above move no target digest;
  the litmus record is derived again in any case, since its inputs
  change; its sequences may move. Before the build's range is staged,
  `./be model-check` and `verify`, with every suite, run on the last
  integration tree, with the records derived in place as scratch, after
  its rebase on the base that it lands over, and again if a bound input
  moves after that; and each of stage 1's readings of a changed
  function is read again against its new text (stop 4). At the
  candidate, the records are derived from a signed tree whose bound
  inputs equal the candidate's, the ledger's pins are refreshed, and
  the candidate's gates run. Leaf A does not change (Q5).

The design completes this inventory from the bake-off's record and its
choice (section 7, item 9).

## 4. Requirements

- **M20-R1, one VS domain, beside Linux.** The runtime runs in one VS
  domain on its own hart, under static ownership, and Linux in the
  other (Q2). The boot barrier, the rings, and the console are as
  today.
- **M20-R2, a scenario of its own.** M20's scenario has a name of its
  own, and is plain only. Its policy, sealed configuration, grants,
  pages, maps, and physical access profiles are `anchor`'s, equal in
  content, by checks that the design names; the identities that hash
  the scenario's name, its file, or its VS domains' kernel, device
  tree, and program names differ (section 3.4), and the design lists
  them. `anchor` itself does not change, and no model instance changes.
- **M20-R3, the offer.** The runtime takes section 3.1's offer as it is,
  but for the boot image's second kernel file (Q2), the Image header on
  its own file, and its own place in the boot image, within today's
  budgets and with the layout's header unchanged: no FP or vector state
  (Q4), no SBI call beyond today's (Q6), no interrupt beyond the VS
  timer, and no device.
- **M20-R4, its denials.** Its denied accesses are made from VU mode and
  take M1's denial path; leaf A does not change (Q5). An access that the
  policy denies, made from VS mode, ends the run, as today: a failure
  of the runtime, and never a passing row.
- **M20-R5, the protocol.** It takes the protected VS domain's whole
  part (section 1), over the scenario's pages. The other VS domain's
  program does not change, and its lines are those that it prints in
  `anchor`.
- **M20-R6, its image.** Built from pinned inputs with the tool lock's
  tools, reproducibly: two clean builds, in separate work roots,
  without the network, give the same staged file byte for byte, so that
  the reference computes its launch record from the build's inputs
  (S3-C's stop (c)). A difference stops the work.
- **M20-R7, its code.** Every line accounted for: its unsafe blocks and
  its assembly listed; its dependencies pinned, with their licences in
  the licence manifest (Q8, Q10). It is written and reviewed with AI
  tools that can be named, which keeps one condition of S3-D's stop (o)
  for any later offer of it elsewhere; the others, and the offer
  itself, are the responsible human's.
- **M20-R8, the checks.** The capture checker judges the runtime's VS
  domain by expectations of its own, as strictly as a Linux VS domain's:
  every expected line, in order where the order is declared, and no
  other line; each digest that the runtime writes is computed by the
  checker itself from the scenario's test secret. The image checker
  checks the Image header on its own file, and its placement; the
  generator, the reference, and the log's checker compute its records.
  Negative images, each with its expected end: a wrong Image header on
  its own file, refused at boot before any VS-domain hart starts; a
  call outside the set, refused with `SBI_ERR_NOT_SUPPORTED` and no
  other effect, the runtime's observed return checked; a denied access
  from VS mode, the run's failure; and a swapped pair of kernel files,
  or a wrong launch record for one VS domain, failing closed before any
  VS-domain hart starts.
- **M20-R9, every other image unchanged,** `anchor`'s, its CHERI rows,
  and its board record among them, byte for byte, unless the design
  enumerates the change and its reason.
- **M20-R10, the claim.** Only at the result, on a page of its own
  (section 10).

## 5. The candidates and the bake-off

### 5.1 The candidates tried, and those not tried (Q1)

| Candidate | Tried or not | Reason |
| --- | --- | --- |
| Minimal Linux | Tried, as the control | Run under the common adapter with the trials' measures (section 5.2) |
| A purpose-built Rust `no_std` runtime | Tried, as the calibration control | It measures what the offer alone requires; it is chosen only by section 5.3's rule. The sidebar's words bound it: "Start with a stub only if existing runtimes impose clearly measured excess complexity" |
| Hermit | Tried | The sidebar's leading Rust candidate for one service in a VS domain |
| seL4 with Microkit | Tried | The sidebar's leading candidate for high assurance. Its trial measures what its legacy SBI calls, its loader, and its platform need, with changes to it alone. It is tried through Microkit, seL4's own framework for a static system of protection domains, the user programs that the role needs; if Microkit's board model is what fails, a kernel with a root task of the trial's own is within the same trial and its budget |
| Tock | Not tried | An S-mode build under SBI, with Sv39, is a new port of its kernel, beyond the bake-off's budget |
| Unikraft | Not tried | No RISC-V architecture in the pinned tree |
| Redox | Not tried | Its pinned boot path is UEFI firmware, and it needs devices; the sidebar's "too broad for a minimal service" |
| LiteBox | Reopened, read again, and not tried | Read again at `ba428fd8`: no RISC-V architecture or platform, and its Linux shim's program loader and signal code are x86_64's. A port is a project of its own, beyond the bake-off's budget, and is not in M20, by the responsible human's answer to Q12. Its "do not select" stands for the bake-off, for that reason alone, and the design records it |
| OpenVMM and OpenHCL; Salus; Muen, Hubris, and Theseus | Not tried | The sidebar's own reasons (section 3.3) |

"Not tried" is S3-C.2's "explicitly narrowed": a candidate not tried
is outside M20's choice. Only a revised commit of this plan, before its
sign-off, that takes Q1's alternative puts one back. Runtimes outside
the sidebar's set are not added: S3-C.2 keeps the set or narrows it,
and an addition would need a revision of S3-C.2 itself.

**The purpose-built runtime** is written in its trial as a small
runtime of its own, a crate apart from the role that it runs; its
runtime crate and its role crate are measured apart, so that its
record shows both what the offer alone requires and what a generic
runtime for a VS domain needs. If it is chosen, the build writes it
afresh in that form (rule 6), and later steps may use it, for example
as a runtime for tests, probes, or demonstrations, each under its own
plan. If it is not chosen, whether to keep such a runtime is named for
a later plan (section 7, item 13).

### 5.2 The trials

**The common adapter.** One scratch change of the monitor and of its
tools gives each VS domain its own kernel file: the payload's layout,
checks, and placement; the boot image's link rules; the generated
payload header; and the generator's, the reference's, and the image
checker's payload readers (section 3.4). It keeps the layout's header,
the budgets, and every other part of the offer. It is made once, read
line by line before any trial uses it, and used unchanged by every
scored trial and by the Linux control, with Linux in both VS domains.
In the control, both VS domains name the one plain Image, which the
adapter lays out once, since two copies of it would not fit within
`BOOT_IMAGE_MAX` (section 3.4). The design writes its committed form
afresh (rule 6).

**Diagnostic accommodations.** A scratch copy of the monitor may also
answer another SBI call, map a page that stands in for a device,
deliver an interrupt, or give a VS domain FP state, to measure what a
candidate lacks (section 13). A run that needs one is diagnostic: it is
not scored, and it never makes a candidate eligible.

Each of the four is tried by the sidebar's eight steps, as M20 reads
them:

1. **Boot.** A smoke run of its own: the candidate in one VS domain
   under the common adapter, under the emulator of record, beside Linux
   in the other running a role that needs no partner. The sidebar's
   words: "Boot one image under a surrogate RISC-V H environment without
   changing HS policy semantics". The trial records the first console
   line, and the candidate's end of its own VS domain by SRST.
2. **SBI.** Every call that the candidate makes, with its answer; and
   each call that it requires, tested for its success and its error
   returns. It passes if every call that the candidate makes in the
   scored run is in the offer, and none is answered
   `SBI_ERR_NOT_SUPPORTED`.
3. **Sizes and times.** The image's file size, its size compressed by
   one recipe common to all candidates, and its loaded size; its
   resident and writable memory; the guest time, in ticks of `time`, to
   its first line and to its service's readiness; and its externally
   reachable interface. It passes if every measure is taken, and the
   file fits the room that section 5.3 names.
4. **The channel and a denial.** The scored run: "Run one directional
   shared-channel request and one denied access", as the protected VS
   domain's whole part in a scratch copy of M20's scenario, beside the
   other VS domain's unchanged Linux role (section 1). The checker
   computes each expected digest itself. The monitor's denial line, the
   runtime's own record of the access fault, and its progress after it
   are correlated; where the runtime has a page table of its own, it
   permits the access at VS stage, so that the G-stage leaf is the
   refusal's reason.
5. **Restart.** By reading: what the candidate needs to be entered again
   from a fresh copy of its image under M18's design. A run of it in
   M18's own `restart` scenario, which holds no secret, is diagnostic,
   made only after M18's result is accepted, and not scored. The
   sidebar's run of a restart is a departure, recorded as one.
6. **Inventory.** Lines by language; unsafe blocks; assembly; drivers;
   dependencies; each component's licence, how the components are
   linked and packed, and what a distribution of them would carry; the
   toolchain, its version, and where it comes from. For seL4 with
   Microkit, the kernel, the loader, the capDL initialiser, the SDK,
   and the system's configuration, each apart, with the loader's link
   address, its RAM, its interrupt platform, and its calls.
7. **Proofs.** "State exactly which upstream proofs remain applicable to
   the selected configuration".
8. **Maintenance.** "Compare maintenance and security-response
   activity, not only LOC": commits, releases, maintainers, and security
   fixes over the year to the trial.

**The contract sheet.** Each candidate's trial fills one sheet: the
sidebar's minimum VS platform contract, item by item (its reset state,
entry privilege, image format, and memory map; its SBI calls and their
error behaviour; its timer, interrupts, and IPIs; its platform input;
its page tables and allocator; its console, and whether it is trusted;
its panic, crash, watchdog, and restart; its channel layout and
cache-coherence assumptions; its update and rollback; and its code,
dependencies, licences, and proof and test claims), with step 3's
measures in units common to all. An item not measured is recorded as a
departure, never as a pass. Each sheet also records, from the
candidate's diagnostic runs, the smallest set of accommodations under
which it would pass steps 1 to 4.

**How a trial works.** In scratch, under emulation, after this plan's
sign-off. Each fact that rests on a run comes from a run made twice;
each fact from reading cites its source by revision. A candidate may be
changed to go on, for example by a header, a soft-float build, a
packing of its image, or a patch (Q10), and each change is recorded as
a need. Each candidate is built with its own pinned tools, in an
isolated environment: a container, or a separate development machine,
holding a copy of the base commit's tree and nothing else of the
project's, with no key and no access to the board, and with the
network for fetching alone, each fetch recorded by its digest; never
the packages of the host that runs the checks of record. Microkit's SDK
needs, by its own account, Rust and Cargo, Python 3.12 with `sel4-deps`
from PyPI, CMake, Ninja, and a `riscv64-unknown-elf` GCC, among others.

**Time and outcome.** The four trials run in parallel, as light work;
the bake-off's ten days, from this plan's sign-off, are its soft limit
(stop 11). Each trial has three active days, counted on its own clock
from its start, with time spent waiting for a machine or for a check of
record not counted: a fixed bound, set in advance and the same for
each candidate for fairness, and not a soft limit. Three active days do
not cover a port of a candidate: a trial that reaches the bound ends
with the outcome that its record then shows, which is a fact about the
budget, and not about the candidate. Each trial but the control's
ends in one of five outcomes, with its active and its elapsed time
recorded apart:
`eligible`, its scored runs meeting section 5.3's first condition;
`ineligible`, it booted, and its record falls short of that condition;
`did not boot`, no first console line from it under the common adapter
within its three active days, recorded with what it lacked; `blocked`,
its trial stopped for a cause outside the candidate's runs, a stop of
this plan or an input that cannot be fetched or built from its pins;
and `not attempted`, its trial did not start.

### 5.3 The decision rule

Fixed before any trial. The design applies it to the bake-off's record.

- **Eligible:** a candidate whose scored runs passed steps 1 to 4 under
  the common adapter, with no diagnostic accommodation, within M20-R3
  to M20-R5; with changes to the candidate alone; with its file within
  the 1 MiB that the boot image leaves beside the plain guest at its
  budget (section 3.4, stop 15); with a component, link, and
  distribution inventory that leaves no licence question open (stop 8);
  and with an offline route from pinned inputs to its image, two builds
  equal, within the tool lock or put to the responsible human (Q9).
  Minimal Linux, the control, is measured, and is never eligible: its
  trial is recorded with its measures, and takes none of the five
  outcomes.
- **Preferred, in this order:** an existing, maintained runtime before
  a purpose-built one, as the sidebar has it, maintained meaning, by
  step 8's measures, commits on its default branch in the 90 days
  before its trial and a release or tag in the year before; then the
  fewest and smallest changes to the candidate's own code, by step 6's
  count: the lines of its own code changed or added, a new platform or
  a new loader of its own counted as such; then the smaller code in the
  VS domain, by step 6, its unsafe blocks and assembly counted apart;
  then the stronger maintenance record, by step 8. A measure not taken
  for a candidate is named, and the comparison goes on with the rest; a
  tie at the end is put to the responsible human with the design.
- **A purpose-built runtime** is chosen only where no existing candidate
  is eligible, or where the design shows, by steps 3, 6, and 8 side by
  side, that each eligible existing one imposes the excess complexity
  that the sidebar names, which is the responsible human's judgement on
  that record. That choice is put to the responsible human by name at
  the design's sign-off, with what maintaining the runtime would cost:
  its boot, traps, memory, timers, interrupts, panic, update, and
  debugging. It is what the sidebar calls it, "acceptable only as a
  bounded interface probe", and the design and the claim say so.
- **No candidate eligible:** stop 9.

**What is expected.** With Q3 to Q6 at their defaults, neither existing
candidate is expected to pass steps 1 to 4 without a port of it:
Hermit's application runs in S-mode, so it cannot make the denied store
from VU mode (Q5), and its kernel is built hard-float (Q4); seL4's
kernel makes legacy SBI calls that the offer does not answer (Q6), it
is built hard-float under Microkit (Q4), and the role's management
calls (Q3) and a platform for the MVP's window need new code of its
own (section 3.3). The purpose-built runtime, written to the offer, is
then the expected choice, and the bake-off's value is the measured
record of what each existing runtime lacks.

## 6. Method and rules

1. **Under emulation.** M20 issues no command to the board, and runs
   nothing there.
2. **The security model binds in full.** Every clause of Parts 1 to 7
   and of Revisions 1 to 7 binds as written, and none is read away. Its
   invariants are stated of VS domains, harts, and pages; where an
   instance or a description names Linux, the design reads the clause
   for M20's images. A sentence of an accepted text that M20's images
   make untrue of themselves alone is named, with its words, for the
   design's sign-off.
3. **The boundary is not moved.** No M-mode code, no firmware change, no
   change to a physical access profile.
4. **Static ownership.** One VS domain on one hart, as today.
5. **The bake-off is scratch**, in files that no repository of the
   project's tracks (section 5.2). Nothing of it is evidence for a
   claim.
6. **The build is written afresh from the design.** Nothing of the
   trials' code, the common adapter's among it, is committed.
7. **Upstream code** is taken only at pinned commits, checked by digest,
   with its licence recorded. A patch that the build carries over an
   upstream runtime is the project's own, kept in the tree under that
   runtime's licence (Q10).
8. **No accepted model file is edited**, no model instance changes, and
   the layout's header does not change (section 3.4).
9. **Every other image is unchanged** (M20-R9).
10. **Claims only at the result**, in the design's words (section 10).
11. **Nothing is sent** to another project (S3-D's stop (o)). The
    results that are held under the M13 plan's rule 10 are not used.
12. **Order.** The bake-off starts on this plan's sign-off, at a pinned
    scratch base, as light work beside the other lanes, and never beside
    a check of record. The design is presented when it is written
    (S3-F.3). The build is developed on its own branch, and lands on
    `main` only after the release before M20's own is cut (S3-F.3; stop
    (t)), rebased on that cut, with its own checks again. Each material
    move of the base is checked again, M18's changes to the payload's
    consumers, the plain guest, and the proofs' inputs among them.
13. **Words.** Quotations are character-exact. The terminology rule
    holds: VS domain, OpenSBI domain, G-stage root, physical access
    profile.
14. **Review.** One review round by an independent reviewer of another
    model family reads the design, one the build's range, and one the
    result, before each is staged. Each finding is answered once.
15. **CHERI (D12).** M20 uses no CHERI mechanism. M20's scenario is
    plain only, a decision of scope: the CHERI variant's guest has
    `0x97000` left in the boot image, and its budget none. The CHERI
    check stays a gate, and runs at the result with its record; the
    design inventories the plain and CHERI build matrices, the outputs
    that M20 adds, and the reference that the check builds. A runtime's
    Rust code implies no CHERI execution evidence.

## 7. What the design decides

Within this plan's bounds, `planning/mvp-m20-design.md` decides, each
with its reason:

| # | Decision |
| --- | --- |
| 1 | The choice, with the bake-off's record: each candidate's contract sheet and eight steps, and the decision rule of section 5.3 applied |
| 2 | The runtime's image: its format, and the Image header on its own file; its build, toolchain, and dependencies, pinned (Q9, Q10); its two builds; its sizes |
| 3 | The boot image and the payload (Q2): the second kernel file, its place, its check, and its bound in the payload's own files; each monitor file that changes, and whether a guard keeps every other image's bytes; and how it meets M18's pristine copy |
| 4 | The runtime's program: its entry, the device tree that it reads, its traps, its step into VU mode, its use of the pages, its service, its management calls, its console lines, and its ends |
| 5 | The scenario: its name; which files name the runtime's image; the checks that pin its policy, sealed configuration, grants, pages, maps, and physical access profiles equal to `anchor`'s; `anchor` and the model's instances unchanged |
| 6 | The measurement: each VS domain's kernel record tied to its own file on both paths; the launch registers, the secret page's gate, and the reference; the log's format unchanged |
| 7 | The checks: the expectations; the rules of the generator, the capture checker, the image checker, and the reference; the test rows, the negative images, and their witnesses (M20-R8) |
| 8 | The tool lock, the evaluator's closure, and the licence manifest |
| 9 | The inventory of section 3.4, completed: every change to the monitor, the boot image, the measurement, and the tool lock; what M8's records and the litmus record bind of them; stage 1's readings of each changed function; and the points of re-proof |
| 10 | Each accepted sentence that M20's images make untrue of themselves alone, named; and each earlier claim clause that names Linux, classed as unchanged or not applicable |
| 11 | The claim's proposed words, and its limit |
| 12 | The CHERI variant: the build matrices, the outputs added, and the CHERI check's reference (rule 15) |
| 13 | What is left, by name: the restart (Q7), FP, the candidates tried and not chosen (the candidates not tried stay closed unless a later plan reopens one), LiteBox's port, which is not in M20 (Q12), M15's protocol served or used by a VS domain that is not Linux (Q3), the purpose-built runtime's later uses (section 5.1), the board, a runtime in both VS domains or in a scenario of another shape |
| 14 | The build's work packages, the soft limits for each kind of code, and the gates |

## 8. Where the work lives

On the public development line: this plan, the design, and the build,
on a working branch `m20`, each range signed off and pushed by the
responsible human. The bake-off's files, the trials' builds, the
drafts, and the reviews are scratch that no repository of the
project's tracks. The internal records hold each decision, with the
commit IDs and the instruction.

## 9. Work packages

| WP | Delivers | Exit |
| --- | --- | --- |
| M20-1 | This plan | The plan accepted |
| M20-2 | **The bake-off and the design.** The candidates' recipes pinned again; the common adapter; the trials and the Linux control (section 5); then two commits, in this order: the disclosure's section, which covers this plan too; and `planning/mvp-m20-design.md`, with the bake-off's record, section 7's fourteen decisions, and the build's work packages | A whole `./mvp/mvp check` passes from a clean clone at the disclosure's commit. The design accepted, by the sign-off of its commit; that sign-off authorizes M20-3 and M20-4, as the design lists them. Or stop 9, with the bake-off's record alone |
| M20-3 | **The build.** The runtime, the boot image's change, the scenario's files, the checks, and the tests, under emulation | Each package's exit, as the design states it. A checkpoint report goes to the responsible human after each; none needs a decision |
| M20-4 | **The words and the gates.** The claim's page and the ledger's rows; the guide's and the README's lines; the disclosure; the glossary's and the roadmap's lines; the evidence record, `planning/mvp-m20-evidence.md`; the gates from a clean checkout at one exact commit | The gates pass, and a whole `./mvp/mvp check` passes at the result's tree once the ledger names its evidence; the result's one review round is answered. M20's result is accepted, by the sign-off of its range |

**The gates** are the M18 plan's list: the MVP's tool lock;
`./mvp/mvp check`; `evaluate`; the U-Boot rehearsal; `kernel-repro`;
`./be model-check`; the model's evaluator; `verify`, with every suite;
the CHERI check; and the board's build gate, which runs nothing on the
board. To them M20 adds the second clean build of the runtime's image,
compared byte for byte with the first (M20-R6). The design confirms the
list, or names what it adds.

**The release.** After M20's result, its minor release follows by
S3-F.4: a candidate commit with its release page, every gate run at
that candidate, the records, and the responsible human's sign-off and
tag. It is not one of M20's work packages.

**The order of work,** which binds nothing and waives no check. The
bake-off follows this plan's sign-off, within its ten days; the design,
its review round, the whole check at the disclosure's commit, and its
sign-off follow the bake-off; the build follows the design's sign-off,
and lands on `main` only after the release before M20's own is cut
(rule 12), which is MVP 2.0's unless another comes first. MVP 2.0's
release candidate is cut when M18's result is accepted and M12 has
ended. The gates, the result's review round, and the responsible
human's sign-off follow the landing, and the minor release, with every
gate again, follows the result. S3-F.6 aims at MVP 2.0 in the second
half of December 2026, and at this step's minor release in January
2027, before the public demonstration at the end of January 2027 where
its result allows. If M20's result is not accepted by then, the
demonstration could show of M20, as its own plan decides, the
bake-off's record and the design, said to be of work whose result is
not yet accepted, and claiming nothing.

## 10. What may be said, and when

- **Before the result, nothing.** The bake-off's record is scratch; the
  design reports it. No claim's text changes.
- **Each reported outcome of a trial** is stated with its conditions:
  the offer, the candidate's commit, the changes made to it, and the
  time allowed. It is a fact about the trial, and never an assessment
  of the candidate's project.
- **At the result,** on a page of its own, in the words that the design
  fixes, decided at the result under S3-C's stop (d): that in one
  scenario, in the tested runs under emulation and with honest HS code,
  one VS domain ran the named runtime in place of Linux; that requests 1
  to 4 were each answered over the declared pages with the digest that
  the checker computed itself, and that the fifth, made while that VS
  domain was paused, was not; and that each tested access that the
  declared rights do not authorize was denied. A proposal at an exact
  commit is not an accepted claim, and nothing of an earlier result
  changes by implication.
- **With it, the limit,** which names what was not shown. Among it: that
  no proof covers the runtime; that the runtime is in its own VS
  domain's trust alone, and the monitor trusts nothing of it; that it
  was not restarted; what the emulator cannot show; and that nothing ran
  on the board. If the runtime is the project's own, that it is a
  bounded interface probe.
- **Never:** a word for a result beyond its class in the ledger's
  vocabulary; that an upstream proof covers the runtime in a VS domain;
  or that the runtime ran on a real hart, or on the board.

## 11. Soft limits

A soft limit is a point for re-evaluation, and never a cut to the work.
Each is a stop when it is reached, and only the responsible human
re-sets one.

| Lane | Limit |
| --- | --- |
| This plan | 900 lines (Q11), re-set from 800 by this plan's sign-off |
| The bake-off | Ten days, elapsed, from this plan's sign-off to the bake-off's record; each trial's three active days within it are a fixed bound, and not a soft limit (section 5.2) |
| The design | 1,100 lines |
| Each kind of code, test, tool, and proof text | Set by the design, as the M16 and M18 designs set them, and confirmed by its sign-off |

## 12. Stop conditions

Each returns M20 to the responsible human. The MVP plan's stops stand
beside them, as section 13 reads them.

1. A change to monitor source before the design's sign-off, or beyond
   what the design enumerates (S3-C's stop (e)), but for section 13's
   scratch.
2. A change to a unit of M8's two leaves, to a header that they include,
   to their flags, or to the specification, that the design does not
   enumerate with its re-proof (stop (i)).
3. For the build: FP or vector state for a VS domain, an SBI call or
   extension beyond today's, an interrupt beyond the VS timer, a device,
   or a denied access taken from VS mode as a passing row (Q4 to Q6).
4. An accepted invariant that the design cannot keep; a reading of stage
   1 that no longer holds; an edit of an accepted model file; a change
   to a model instance, to the policy, to the policy checker, or to the
   layout's header.
5. A change to the measurement log's format.
6. A change to an accepted image that the design does not enumerate
   (M20-R9).
7. A verdict of `verify` that changes at a point of re-proof.
8. A licence that a distribution of the boot image cannot carry, or a
   licence question left open before the choice; or a toolchain that the
   development host cannot pin with open tools (the MVP plan's stop
   condition 5).
9. No candidate eligible (section 5.3). The bake-off's record goes to
   the responsible human, with no design that authorizes a build, no
   claim, and no release; whether the record is published is his
   decision.
10. A finding that bears on another project's security: recorded
    privately, and told to the responsible human first, as the M13
    plan's rule 10 has it.
11. A soft limit is reached (section 11).
12. Anything that needs the board.
13. Work bound for another project (S3-D's stop (o)).
14. A move of the base, M18's result and the cut that M20 lands over
    among them, that the re-check of rule 12 shows to change a result
    of a trial or a premise of the design.
15. A chosen runtime's image that does not fit, with the plain guest at
    its budget, within `BOOT_IMAGE_MAX`.

## 13. Accepted rules: one decided by name, others named, and the rest read

**Accepting this plan decides one thing by name, and no more.** For the
bake-off's scratch alone: S3-C's stop (e), for the common adapter as
section 5.2 bounds it, and for the diagnostic accommodations; and the
MVP plan's stop condition 3, in its words "a device" and
"guest-visible interrupt injection beyond each domain's own timer", for
the diagnostic accommodations alone. Each is in scratch, under
emulation, with no M-mode code, and with nothing committed. Nothing
admitted only in scratch makes a trial eligible, or enters the design or
the build, which are written afresh (rule 6); a scratch SBI change marks
a diagnostic image, not a supported SBI surface. A change to the
committed build beyond what the design enumerates needs a revised plan
that names each stop and decision that it touches.

**Named now, for the design's sign-off.** That sign-off decides each of
these by name, for M20's scenario alone, where the design takes it:

- S3-C's stop (e), lifted for the monitor's files that the design
  enumerates (section 3.4; Q2);
- D10, for M20's images: "M2's protected research domain, holding a
  secret and an integrity-sensitive computation; no service runtime" is
  MVP 1.0's decision, and M20 gives that VS domain a runtime;
- each accepted sentence that M20's images make untrue of themselves
  alone (rule 2);
- any role that joins the tool lock, and its closure (Q9).

**Read.** The other rules are read, and the text of none is changed.
The responsible human's sign-off of this plan accepts these readings.

| Rule | M20's reading |
| --- | --- |
| S3-C.2's "after the service ABI is demonstrated" | Read with S3-F.1: met, for this step's first stages, by M15's channel protocol as M15's result demonstrated it; its design says that "a VS domain that is not Linux (S3-C.2's step (6)) could serve or use it unchanged". The condition is a precondition of the step, and binds no protocol to it: M20 uses `anchor`'s pages, M2's protocol (Q3) |
| S3-C.2's "with its candidate set kept or explicitly narrowed, LiteBox among them" | Section 5.1: four tried, the rest not tried, each by name with its reason; LiteBox reopened, read again at a pinned commit, and not tried for its reason; none added. LiteBox is in no trial: this plan decides it, by Q12, which the responsible human answered on 2026-12-10, as the analysis of 2026-10-31 left it to MVP 2.0's plan: "The choice between a LiteBox port and the sidebar's candidates is the bake-off the sidebar left to its own plan; MVP 2.0's plan is where it is decided" |
| S3-F.1's "step (6)'s plan shows each candidate's boot, SBI, and channel boundary" | Section 3.3 shows each tried candidate's boot and SBI, and, as read, how it would reach the three pages; each trial's contract sheet records its channel layout (section 5.2) |
| S3-F.3's inventory of "every change to the boot image, the layout, the measurement, and the tool lock" | Section 3.4 inventories what is known before the choice; the design completes it from the bake-off's record and its choice (section 7, item 9), since the choice decides the tool lock's part |
| S3-F.3's landing rule: "A commit that changes code, a tool, a test, a scenario, or a claim page" waits for the cut, and "Plans and planning records land when the responsible human signs them" | The disclosure's section, under `mvp/docs/`, is none of the five: it lands with the design, before the release that precedes M20's own is cut, as M16's and M18's sections landed with their designs. That release then carries a section for work that it does not hold |
| The sidebar's "Evaluate only after a runtime phase is explicitly selected" | Met by this plan's sign-off |
| The sidebar's "No candidate should force HS to expose a general SBI or device surface merely for compatibility" | Kept (M20-R3; Q6; section 13's diagnostic accommodations) |
| The sidebar's "Start with a stub only if existing runtimes impose clearly measured excess complexity" | The purpose-built runtime is built in the bake-off as the calibration control that measures that excess, and chosen only by section 5.3's rule. That rule reads an existing candidate's ineligibility under the offer as that excess, as the sidebar's sentence above supports; where an existing candidate is eligible, the excess is the responsible human's judgement on the side-by-side record |
| The sidebar's purpose-built stub, "acceptable only as a bounded interface probe", which the rest of its sentence sets apart from a new runtime project for deployed use | Kept (section 5.3). Its reuse in tests, probes, or demonstrations, each under its own plan (section 5.1), is a use of such a probe, and not such a project |
| The sidebar's step 5, "Kill and restart the runtime; demonstrate deterministic recovery." | Read by section 5.2's step 5: by reading alone, with a diagnostic run in M18's own `restart` scenario only after M18's result is accepted; the run that the sidebar asks for is a departure, recorded as one (Q7) |
| The MVP plan's stop condition 6, "Checking machinery that grows beyond what the milestone's plan justifies" | The design sets a soft limit for each kind of code, the tests and the tools among them (section 11); a limit that is reached is stop 11 |
| MVP 1.0's non-goal, "LiteBox or another library OS as a guest" | MVP 1.0's; M20 is of MVP 2.0's line |
| D8's step of the SBI implementation version | Not taken: the guest-visible SBI surface does not change (Q6) |
| S3-C's stop (d): "a claim-text change other than those S3-C.7 pre-authorizes" | Stands. The design fixes the proposed words; the result puts the exact clause, the limit's sentences, and the ledger's additions to the responsible human |
| The MVP plan's stop condition 3, its first part: "a hart started or stopped after the boot barrier" | Kept |
| D12 | Stated (rule 15) |

## 14. Questions and defaults

| ID | Question | Default | Alternative |
| --- | --- | --- | --- |
| Q1 | The candidates | Four tried (minimal Linux as the control, a purpose-built Rust `no_std` runtime as the calibration control, Hermit, and seL4 with Microkit); the rest not tried, each for its reason, LiteBox among them (section 5.1). With Q3 to Q6 at their defaults, the purpose-built runtime is the expected choice, and the bake-off's value is its measured record of what Hermit and seL4 lack (section 5.3) | Try another of the sidebar's set, with its trial in the same budget |
| Q2 | Where the runtime runs | In one VS domain, beside Linux in the other: the boot image gives each VS domain its own kernel file, a change to the monitor's payload, its link rules, and its tools, with its re-proof (section 3.4) | In both VS domains, in place of Linux: no payload change, but no Linux peer; a second implementation of the host's role, other evidence of the protocol, and M20-R1, M20-R5, and the claim revised |
| Q3 | Its part | The protected VS domain's part in `anchor`, in a scenario of its own: the secret page, the HMAC service, the refused management calls, its denied store, and the host's pause and termination. M15's channel protocol is then served or used by no VS domain that is not Linux, and its design's "could serve or use it unchanged" stays unshown after M20 | `te-poc`'s reader VS domain: one channel page and its denials, no secret, no service, no management; or `io-service`'s served VS domain: M15's channel protocol, with no device of its own, beside the I/O service VS domain, whose own I/O path stays as accepted. Either changes the workload, the peer, and the evidence, and adds no authority; the second would show M15's protocol served or used by a VS domain that is not Linux. The default keeps out both as they are built upstream: Hermit by the part's denied store (with Q5), and Microkit's seL4 by its management calls (section 5.3) |
| Q4 | FP and vector state | None, for every VS domain: a runtime that needs FP is built soft-float, shown on its linked code and its start-up, or is not eligible | FP state for the runtime's VS domain: a policy for that state at entry, trap, pause, and termination, a change to the controls that the resume tail checks, the security model's `vcpu_state` class and its invariant I5 read for it, and evidence of their own, separately authorized. The default keeps out Hermit and Microkit's seL4 as they are built upstream, each hard-float |
| Q5 | The denied access | From VU mode, by M1's denial path; leaf A unchanged | A denial taken from VS mode, delivered to the VS domain: a change to M8's leaf A, whose frozen specification requires SPVP 0, needing a reviewed change of that specification and a decision on its proof impact; the checks that would run again are named then, and no result outside leaf A's recorded class is implied. The default keeps out Hermit as it is built upstream, whose application runs in S-mode |
| Q6 | The SBI surface | Unchanged: Base, TIME, DBCN, SRST, and M2's management extension | Legacy SBI v0.1 calls for seL4, or another extension; D8's version step with it. The default keeps out seL4 as it is built upstream, whose kernel makes legacy calls |
| Q7 | A restart of the runtime | Not in M20: a later stage, after M18's result (S3-F.3). M18's design holds no secret in a restartable VS domain, so the default part cannot be restarted under it | None in M20 |
| Q8 | The licence of the runtime's code that the project writes | `GPL-3.0-only`, as the guest programs are | `MIT OR Apache-2.0`, so that it could be offered where the project's licence would not fit |
| Q9 | The Rust toolchain, if the chosen runtime needs one | Fedora 44's `rust`, `rust-src`, and `cargo`, at the version that the host of record holds when the build starts (`1.99.1-2.fc44` on 2026-12-10), pinned by version in the tool lock and in the evaluator's closure; the crates vendored, and checked by digest; `core` and `compiler_builtins` built from `rust-src` for the bare-metal target, with `RUSTC_BOOTSTRAP=1` confined to that one step, and paths remapped. A moved version is a lock refresh, with its gates. Where that route does not build the chosen candidate end to end, offline, with two builds equal, its route is put to the responsible human before the choice | A pinned upstream Rust release or nightly, with the target's `core`, fetched and checked by digest and by its project's signature, outside Fedora's closure |
| Q10 | Patches over an upstream runtime | Allowed, as the project's own patches over a pinned commit, kept in the tree under the runtime's licence; nothing is sent upstream | None: a candidate that needs a patch is not eligible |
| Q11 | The page's own length | 900 lines, re-set from 800 by this plan's sign-off: the second review's findings and their confirmation brought the page to 853 lines | None is offered |
| Q12 | A port of LiteBox to RISC-V | Not in M20: LiteBox is not tried, and its port is named for a later plan (section 7, item 13). This is the responsible human's answer of 2026-12-10 | None: the question is answered |

## What acceptance would authorize

- **M20-2, and no more:** the bake-off, in scratch, under emulation, as
  light work beside the other lanes and never beside a check of record
  (rule 12); and the writing of the disclosure's section and of the
  design, as proposals at their own exact commits on the public line,
  in that order.
- The decision that section 13 makes by name, for the bake-off's
  scratch alone.

It would not authorize:

- any committed code, tool, test, proof, or image; any change under
  `mvp/` but the disclosure's section; any change under `model/`,
  `bringup/`, or the firmware's directory. The build and the words,
  M20-3 and M20-4, are authorized by the sign-off of the design;
- a change to an accepted text, or a claim;
- any step on the board, or any use of the held results;
- anything sent to another project;
- a release, which S3-F.4 governs;
- a push: each commit on the public line stays the responsible human's
  to sign off and push.

## Review record

Two independent, read-only, automated review rounds read this plan.
The first, by `gpt-6.2-sol` at `max` with `long_context`, read its
first candidate: three blockers, eighteen major findings, twenty minor
ones, and one nit. All forty-two were taken in the next candidate,
three of them in a narrower form than the review proposed, each with
its reason. The second, at the responsible human's direction, by
`claude-fable-5.2` at `max`, read its third candidate: no blocker, four
major findings, thirty minor ones, and twelve nits. Forty-three were
taken in the fourth candidate, one of them in a smaller form, since
Q12's alternative is gone; three were moot after his answer to Q12.
The same reviewer then read the fourth candidate against its findings:
each closed or moot, but for one count, with two minor findings and
seven nits more, all taken in this candidate. The findings and their
disposition are in the plan's review packet, in the project's internal
records.

## Status record

```text
mvp_m20_plan=accepted-if-its-proposing-commit-is-on-the-public-main-with-the-responsible-human's-sign-off;otherwise-proposed
mvp_m20=MVP-2.0-step-6;the-first-non-Linux-VS-domain;under-emulation;a-minor-release-under-S3-F
mvp_m20_rests_on=Plan-revision-S3-F;accepted-2026-12-10;fee63d03
mvp_m20_decisions=three-in-order;this-plan;the-design;the-result
mvp_m20_work_packages=M20-1-the-plan;M20-2-the-bake-off-and-the-design;M20-3-the-build;M20-4-the-words-and-the-gates
mvp_m20_authorizes=M20-2-only;M20-3-and-M20-4-by-the-sign-off-of-the-design
mvp_m20_candidates=tried-minimal-Linux-control;purpose-built-Rust-no_std-calibration-control;Hermit;seL4-with-Microkit;not-tried-the-rest-each-by-name;LiteBox-reopened-and-not-tried;none-added
mvp_m20_litebox_port=Q12;not-in-M20;answered-2026-12-10
mvp_m20_default_shape=one-VS-domain-beside-Linux;anchor's-protected-part-in-a-scenario-of-its-own;no-FP;denials-from-VU-mode;SBI-unchanged;no-restart;layout-header-unchanged
mvp_m20_requirements=M20-R1-to-M20-R10
mvp_m20_design_decisions=14
mvp_m20_plan_rules=15
mvp_m20_plan_stops=15
mvp_m20_questions=Q1-to-Q12-at-their-defaults;Q12-answered-2026-12-10
mvp_m20_plan_decides=S3-C-stop-(e)-for-the-common-adapter-and-the-diagnostic-accommodations;stop-condition-3's-device-and-interrupt-parts-for-the-accommodations;the-bake-off's-scratch-alone
mvp_m20_plan_review=two-rounds;first-3-blockers-18-major-20-minor-1-nit-42-taken;second-0-blockers-4-major-30-minor-12-nits-43-taken-3-moot;its-confirmation-2-minor-7-nits-taken
mvp_m20_boundary=kept;no-M-mode-code;no-physical-access-profile-change
mvp_m20_claim=none-before-the-result;a-page-of-its-own
mvp_m20_board=nothing
mvp_m20_sent=nothing
```
