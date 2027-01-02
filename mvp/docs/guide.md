<!-- SPDX-License-Identifier: GPL-3.0-only -->
<!-- Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com> -->

# The Beryllium MVP 1.0 researcher guide

This guide documents MVP 1.0 release candidate 4, over candidate tree
`X4`, exact commit `a6eaa885`, and responsible-human accepted
release-candidate commit `RC4`, exact commit `d70a8535`, accepted
2026-11-05, which adds the final records and ledger updates over it. The
[claim ledger](claim-ledger.md)'s release table names both
(release candidate 3, exact commit `89ef04e9`, is accepted history). It is for a
security researcher who has this repository and the open tools its
lock pins (section 2) and has not read the development log, and it describes only what the
harness under `mvp/` implements and, in section 13, the gate under
`model/` that reads it.

Commands run from the repository root, and paths are relative to it. Paths
under `build/` are outputs the commands write; `build/` is not part of the
repository. `./mvp/mvp help` lists every wrapper command. The guide uses the
evidence terms of the claim ledger: by construction, host unit test,
adversarial test (seeded mutations and negative images), deterministic
report, semantic checker (the image and capture checkers), emulation (QEMU),
diagnostic board run, proof about the abstract model, differential
agreement, and not run.

## 1. What this is

`mvp/` is the MVP line: a RISC-V monitor that runs in HS mode, the boot shim
that starts it, three scenarios, and the harness that builds, runs, and
checks them. The monitor uses three harts of an eight-hart platform,
assigned statically before any domain runs. Hart 0 is the control hart: it
copies, validates, seals, and derives the scenario's own configuration (the
MVP core profile, since M6: every extent of the layout, each domain's
binding, and each authority the offline policy check granted) through the
ported accepted R1 mechanism, builds and checks each domain's G-stage root
from the derived mappings, starts the domain harts through SBI HSM,
publishes a boot barrier, drains each domain's ring, and alone writes the
console. Harts 1 and 2 each run one
domain, a Linux guest in its own 64 MiB G-stage window. Harts 3 to 7 are
never started. MVP 1.0 ships exactly three scenarios, each a directory under
`mvp/scenarios/` (M15 adds a fourth, `io-service`, under emulation: section
12; M16 a fifth, `remap`, under emulation: section 14; and M18 a sixth,
`restart`, under emulation: section 15):

| Scenario | What it runs |
| --- | --- |
| `two-guests` | The substrate: two Linux domains on harts 1 and 2, the boot barrier, the rings, and the console. It has no policy. |
| `te-poc` | Security model v1's Instance 2: a writer domain and a reader domain, one declared 4 KiB channel page that the writer may read and write and the reader may only read, and three declared denied accesses, each logged by hart 0 and delivered to its guest as an access fault. |
| `anchor` | Instance 3 (security model v1, Revision 1): an untrusted Linux host and a protected Linux domain; a request page, a response page, and a secret page that only the protected domain maps; the protected domain measured by hart 0 before any domain hart starts; and a management extension through which the host may pause or terminate the protected domain under the sealed manifest's one static grant. |

The release candidate's one claim, its required limit, and its forbidden
phrasings are stated once, in [claim.md](claim.md). Read them first. This
guide shows how to rebuild, rerun, and inspect what the claim rests on; it
links to the claim rather than restating it, and nothing in it supports a
conclusion that the required limit excludes.

## 2. Build

### The tool lock

The tool lock, `mvp/tools/lock/tool-lock.conf`, records these tools as
roles: GNU Make, bash, Python 3, the RISC-V cross GCC and binutils, Clang and
LLD, the host GCC and binutils, QEMU, dtc, `sha256sum`, rpm, and git, and
six host-only roles: podman, ssh, and scp, and, since M5, mke2fs and sfdisk
(the U-Boot rehearsal's disk) and tmux (the board's console tool). For each
role it records the
absolute command, the resolved executable, the version arguments and first
version line, the executable's SHA-256, and the owning package's exact
NEVRA. It pins the Linux and both OpenSBI sources, Linux `v7.2`
(`MVP_PIN_LINUX_COMMIT`, `MVP_PIN_LINUX_TAG_OBJECT`) and OpenSBI `v1.6`
(`MVP_PIN_OPENSBI_COMMIT`), and the SHA-256 of the earlier firmware used
by `firmware-version` (`MVP_PIN_OPENSBI_BIN_SHA256`); the firmware base's
source and binary (`mvp/firmware/pins.mk`,
`MVP_PIN_FIRMWARE_BIN_SHA256`); the U-Boot rehearsal's U-Boot,
v2022.10, by its commit, defconfig, and build script (`MVP_PIN_UBOOT_*`)
and its binary's SHA-256 (`MVP_PIN_UBOOT_BIN_SHA256`); and it binds the
evaluator's package closure, `mvp/tools/lock/closure.txt` (each package by
NEVRA, with its RPM's SHA-256), through `MVP_CLOSURE_SHA256`.

```sh
./mvp/mvp tool-lock check
```

The check re-resolves every role, compares all five recorded fields, then
the pins and the closure's digest, and fails closed with one line per
difference. The lock is also a makefile fragment: every recipe runs the
lock's absolute commands with `PATH=/usr/bin`, and `./mvp/mvp check` runs
the lock check first. The development host must therefore satisfy the lock;
on a host whose tools differ, the check fails and no gate runs.
`./mvp/mvp tool-lock refresh` rewrites the lock from the current host; it is
run only on the responsible human's direction, and a refreshed lock is a
change to the tree.

### The wrapper

The wrapper (`mvp/mvp`) maps each command to one target of `mvp/Makefile`
or `mvp/tools.mk` and runs the lock's `/usr/bin/make` under `env -i` with
`PATH=/usr/bin`, `LC_ALL=C`, `LANG=C`, `SHELL=/bin/bash`, `HOME`, and only
the caller variables its help lists, given as `VAR=VALUE` arguments or in
the environment: `TOOLCHAIN` (`gcc` or `clang`), `LINUX_GIT`,
`MVP_RPM_CACHE`, `K3_SERIAL_LOG`, `K3_RUN_ROOT` (a board session's
directory), `K3_PREFLIGHT` (`before` or `after`), `K3_ENV_CONFIRM` and
`K3_ENV_ACCEPT_V` (the human's confirmations at a board session's install
and records), `K3_RECORD_TITLE` (a board record's title), and `JOBS`; since
M5 no target reads `TOOLCHAIN` or `JOBS`, a board session's plan naming each
image's toolchain itself. `uboot-rehearsal` also passes
`UBOOT_REHEARSAL_ALL`, and the board commands the board tools' own
settings, from the environment (section 4). An argument of a command that
runs make that is not a `VAR=VALUE` assignment of a variable the command
passes, a file name for one, is refused before make runs (exit 2, with the
usage); `k3-env install` takes no file name. While Make reads the
makefiles, `mvp/tools/make-control.py` refuses any other assignment, a
value not of its variable's form, options such as `-i`, `-k`, `-n`, and
`-e`, and an environment that changes the compilers, the loader, the
shell, or Python. Compiler and tool scratch stays under `build/mvp/tmp`.

### External inputs

The build reads these inputs from outside `mvp/`; the guest kernel and the
firmware are built from pinned sources on each host and never committed:

- **Linux `v7.2`.** The build fetches the source at the lock's commit and tag
  object into `build/mvp/linux-src` with B6's unchanged
  `bringup/k3-b6/scripts/fetch-linux.sh`. `LINUX_GIT` names where to fetch
  it from, normally a local mirror (an absolute path or a URL); without it,
  the build fetches from the upstream Linux repository.
- **`m4`, `bison`, and `flex`.** The kernel build uses the host's when all
  three are installed. Otherwise it unpacks B3's pinned RPMs of them, each
  checked against its SHA-256, from the directory `MVP_RPM_CACHE` names, or
  downloads them when that directory lacks them.
- **The firmware base.** Every plain emulated run except
  `firmware-version` boots `build/mvp/firmware/platform/generic/firmware/fw_dynamic.bin`,
  built from the exact source commit and tree in
  `mvp/firmware/pins.mk` with M11's patch series (`mvp/firmware/patches/`)
  applied, in the reduced configuration of `mvp/firmware/config`. Its
  SHA-256 must be
  `MVP_PIN_FIRMWARE_BIN_SHA256`; every launcher checks it before every
  run. The evaluator receives the source through a read-only offline
  mirror, builds it again, and compares the binary with the host's.
  `./mvp/mvp firmware-test` runs the firmware's own tests, which `check`
  runs too (`mvp/firmware/README.md`).
- **The earlier firmware, OpenSBI `v1.6`.** The `firmware-version`
  negative alone boots the `fw_dynamic.bin` built from the lock's OpenSBI
  commit: B1's build under `build/k3-b1/` when present, otherwise the one
  B2's target builds. Its SHA-256 must be
  `MVP_PIN_OPENSBI_BIN_SHA256`; the negative and the evaluator refuse
  other bytes before they use it.
- **U-Boot v2022.10**, for the U-Boot rehearsal only: B3's pinned upstream
  build, `qemu-riscv64_smode_defconfig`, at
  `build/k3-b3/u-boot-build/u-boot.bin`, with the SHA-256 the lock pins
  (section 3). The board's own U-Boot is the BSP's, resident in its NOR,
  and no input of the build.
- **BusyBox 1.36.1 and musl 1.2.6** (M7). The guest's shell and its
  applets, two upstream releases pinned by tag, commit, release-tarball
  SHA-256, and the maintainer's signature (`mvp/guest/pins.txt`'s `source`
  lines; the public keys under `mvp/guest/keys/`). `build-guest.sh` fetches
  each tarball and its signature over HTTPS into `build/mvp/guest/dist/`
  once, verifies the SHA-256 and the signature with `gpgv` against a
  keyring holding that key alone, builds musl for `rv64imac`/`lp64` (soft
  float, the locked cross GCC's `lib64/lp64` multilib) and BusyBox static
  against it from the in-tree `mvp/guest/busybox.config` (`sh` and nineteen
  applets, nothing else), and checks that BusyBox links none of musl's
  advisory functions. Both builds are reproducible (`kernel-repro` compares
  them with the Image). The evaluator, which has no network, is given the
  verified tarballs from the host's `dist/` and checks them again. BusyBox is
  GPL-2.0-only and musl MIT (`COPYING`, `LICENSES/`); no project code is
  linked into either, and no guest image is distributed.
- **The accepted core.** The monitor links B2's port of the accepted R-series
  sources with the MVP's counted rules and substitutions
  (`mvp/tools/port.py`); `./mvp/mvp port` re-derives the port and compares it
  byte for byte.

`mvp/tools/build-guest.sh` configures the kernel from B6's fragment
(`bringup/k3-b6/guest/b6-kernel.config`) and then the MVP's
(`mvp/guest/mvp-kernel.config`), embeds an initramfs holding the MVP's static
`nolibc` init (`mvp/guest/mvp-init.c`), the management module
(`mvp/guest/mgmt/be-mgmt.c`, the repository's one `GPL-2.0-only` file),
and, since M7, `/bin/busybox` with its applet links, `/dev/hvc0`, and the
init's `/init-shell` and verb links (since item 130, `/proc` too), renders
the guest DTBs with `mvp/tools/gen-dts.py`, and checks each output under
`build/mvp/guest/`
(`Image`, `init`, `busybox`, `musl-libc.a`, `be-mgmt.ko`, and every DTB)
against `mvp/guest/pins.txt`. `make -C mvp kernel-repro`, a Make target with
no wrapper command (about 70 s of kernel build, and not part of `check`),
builds every guest output a second time at other paths and compares the two
builds byte for byte. Run it from an environment as clean as the wrapper's,
with `LINUX_GIT` naming the same mirror.

### Images

```sh
./mvp/mvp image
```

builds each scenario's monitor and boot images for both toolchains, GCC and
Clang (`IMAGE_TOOLCHAINS` in `mvp/Makefile`). A scenario's image directory
holds:

| File | Contents |
| --- | --- |
| `be-mvp.elf` | The monitor: B2's port with the MVP layer split into boot, control, shared, and VS-domain-hart role extents |
| `be-mvp.bin` | The flat monitor image, loaded at `0x1_0200_0000`, exactly `0xa4000` bytes |
| `be-mvp-boot.elf` | The boot image as an ELF: the shim, the flat image, and the guest payload (the kernel and both DTBs), linked at the staging address `0x1_0800_0000`; QEMU boots this file |
| `be-mvp-boot.img` | The same bytes as a flat file, the board image, which the board's U-Boot loads from the Beryllium partition; its RISC-V Image header's `text_offset` makes `booti` move it to `0x1_0800_0000`, and a second link at another base must give identical bytes |
| `be-mvp-boot-qemu.img` | Its QEMU-only copy, for the U-Boot rehearsal (each scenario image's, `qemu-images`): the same bytes but header bytes 8 to 15, `text_offset`, which hold `BE_MVP_QEMU_TEXT_OFFSET`, so that `booti` on QEMU's `virt`, whose RAM starts at `0x8000_0000`, moves it to the same `0x1_0800_0000` |
| `be-mvp.sha256`, `be-mvp-boot.sha256` | Their SHA-256 values |

| Directory | Contents |
| --- | --- |
| `build/mvp/gcc/`, `build/mvp/clang/` | `two-guests` |
| `build/mvp/<toolchain>/te-poc/`, `build/mvp/<toolchain>/anchor/`, and, where the build has them, `build/mvp/<toolchain>/io-service/`, `build/mvp/<toolchain>/remap/`, and `build/mvp/<toolchain>/restart/` | `te-poc` and `anchor`, and `io-service`, `remap`, and `restart` (sections 12, 14, and 15) |
| `build/mvp/variants/<toolchain>/<variant>/` | each variant: its own monitor and boot files where the variant changes the monitor, the boot files alone where it changes only the kernel, a DTB, or the shim (`./mvp/mvp variants`; section 3) |
| `build/mvp/probes/<toolchain>/<probe>/` | the four probe images (`./mvp/mvp probes`) |
| `build/mvp/gen/`, `build/mvp/gen/te-poc/`, `build/mvp/gen/anchor/`, and, where the build has them, `build/mvp/gen/io-service/`, `build/mvp/gen/remap/`, and `build/mvp/gen/restart/` | each scenario's generated header and expectation files, and the authority reports (sections 5 and 6); `io-service`'s also its derived unit state (section 12) |

`./mvp/mvp image-check` runs the image checker,
`mvp/tests/check-image.py`, a semantic checker of each linked image
against its scenario, and then its mutation test, an adversarial test in
which every seeded defect must be rejected. Since M5 it also holds each
QEMU-only image to its board image (`qemu-image-check`, `--qemu-image`):
the same size and bytes but `text_offset`, with six seeded defects of
the pair each rejected, recorded in
`build/mvp/records/qemu-image-check.txt`. `./mvp/mvp budgets` measures
the images that its rule in `mvp/Makefile` names against the layout's
budgets: for each toolchain, the `two-guests`, `te-poc`, and `anchor`
images, every variant but `payload` and `shim-rule` (which boot another
image's monitor), the shell images, the boundary-off copies, and the
probe images; since M16-3d also `remap`'s own images and each of its
test images, and since M18 `restart`'s own and test images, but not
`io-service`'s (the README's open item 183). `./mvp/mvp host-test` runs
the host unit tests (`HOST_TESTS` in `mvp/Makefile`), each built with
GCC and with Clang: seventeen for the plain monitor, and twelve for
the CHERI variant, each with `sbi-hold`, the SBI test built with the
hold of `RELEASE.md`'s S-06 (the MVP README's item 212); the CHERI
variant runs neither `unit` and `gstage-io` (M15), nor `remap` (M16),
nor `restart` and `restart-involved` (M18). The two outputs of each
must be identical and their counts the ones the `Makefile` pins.

`./mvp/mvp check` runs the off-board stages that the `check` target of
`mvp/Makefile` lists as prerequisites, among them the lock, lint, the
build-time policy negatives, the port, the guest pins, the host tests, a
reference boot of each guest under the firmware base, the image checks, the
variants, the probes, the tools' own checks (among them the partition
tool's self-test, the board tools' dry run on a fake U-Boot, and the U-Boot
rehearsal driver's self-test), the QEMU suite, the budgets, and the
evidence bundle, and it prints `BE_MVP_CHECK: PASS` when every stage
passes. The U-Boot rehearsal, `kernel-repro`, and the evaluator run
separately. The image manifest is the bundle's `images.sha256`: the SHA-256
of every image and guest input, by path relative to `build/mvp/`
(section 7).

## 3. Run in QEMU

On another host than the tool lock's, `mvp/tools/try-it.sh` builds the
three scenarios' shell images and boots one of them at your terminal. It
needs an x86_64 Linux host with git, rootless podman 4 or later, and at
least 8 GiB of memory and swap together. It builds the evaluator's own
container (section 8) from the lock's package closure; builds in it, from
the pinned public sources, the files that the QEMU commands of
`./mvp/mvp live` name; holds the firmware to the lock's pin; says whether
each boot image and its device tree are, byte for byte, those of the
newest gates' record in the clone; and starts the container's QEMU
itself. It runs no gate, and keeps no gate's record and no capture: such
a session is a demonstration, never evidence. No gate runs the script,
either: it was tried by hand, on Fedora 44 and 45, Ubuntu 24.04 and
26.04, and Debian 13. In the clone it writes `build/try/` alone.

```sh
./mvp/mvp qemu
```

runs `mvp/tests/run-qemu.sh`: every scenario, variant, and probe image of
both toolchains, booted directly under QEMU (the boot ELF as the kernel,
the firmware base as the firmware) on the `virt` machine with eight harts and
8 GiB. The QEMU oracle requires the guest's shutdown, reads every hart and
a word of the boot image while the machine is stopped, and quits QEMU;
the capture checker, `mvp/tests/check-capture.py`, still judges the capture.
These runs are emulation: QEMU's harts, timer ticks, the probe images' IPIs,
memory ordering, translation caching, console, and timing are not the
board's.

Since M11-7 an image that has a partition descriptor of its own (each
scenario image, each variant with a monitor of its own, and each shell
image) is built with the physical boundary, and its `k3-like` runs boot
under its own device tree (`-dtb`), which declares the OpenSBI domains
that the two VS-domain harts confine themselves to (step 1). Since M11-8
the tree declares hart 0's own OpenSBI domain as well (step 2): hart 0
confines itself after it has started both VS-domain harts, and runs its
control loop inside its own profile. Such a run is
judged by a third checker as well, `mvp/tests/check-boundary.py`, from the
oracle's read of every hart's PMP registers and of M-mode's commit
records. The runs that have no physical boundary to run under boot a copy
of the scenario image built without it (`two-guests-off`, `te-poc-off`,
`anchor-off`).

| Machine | QEMU configuration | Runs |
| --- | --- | --- |
| `k3-like` | AIA with IMSIC guest files; an `rv64` CPU with H, Sstc, Svade, and Smstateen, without Svadu, Sv48, or Sv57, as recorded for the COM260 | each scenario, every variant, and the probe images; under the boundary but for the probe images, `shim-rule`, and the copies built without it |
| `k3-like-smepmp` (M11-7) | `k3-like` with Smepmp, under the image's Smepmp device tree and tables | each scenario, with GCC; `anchor`'s breach images (two since M11-7, and `breach-c` since M11-8) |
| `rva23` | QEMU's RVA23S64 profile CPU, with AIA | the off copies of `two-guests`, `te-poc`, `anchor`, and `restart`; `io-service` and `remap` have none |
| `plic` | an `rv64` CPU with H, and the PLIC | the off copies of `two-guests`, `te-poc`, `anchor`, and `restart`; `io-service` and `remap` have none |
| `no-sstc` | the accepted R5 QEMU CPU profile, without Sstc | `two-guests`' off copy, which must fail as `sstc` |
| `firmware-version` | `k3-like` with the earlier firmware, OpenSBI v1.6 as pinned by `MVP_PIN_OPENSBI_*` (SBI 2.0) | `two-guests`' off copy, which must fail as `boot` |

For each attempt, `build/mvp/qemu/suite/` keeps the capture,
`<toolchain>-<run>.<attempt>.console.log`; the checker's output,
`.check.txt`; its JSON record, `.result.json`; the oracle's
`.oracle.json`; and, since M11-7, `.boundary.txt`, check-boundary's line
for a run under the boundary and a fixed not-applicable line for any
other (a breach image's attempt also has `.breach.txt`, the judgement of
its hook's record; since M15-3f an `io-service` attempt also has
`.io-words.json`, the words that its judge gave the oracle, and
`.io.txt`, the judge's record: section 12; since M16 a `remap` attempt
also has `.remap-words.json`, the words that its judge gave the oracle,
and `.remap.txt`, the judge's record: section 14; since M18 a `restart`
attempt also has `.restart-words.json` and `.restart.txt`, likewise:
section 15). `attempts.tsv` lists each attempt's boot hart, verdict, and
capture SHA-256, with the boot ELF it ran and that ELF's SHA-256, and
four columns for the boundary: on or off, the PMP mode, the device
tree's SHA-256, and the step of that tree (`control_hart`: `boot` for
step 1, and since M11-8 `confined` for step 2). `summary.txt` has one
line per run and ends with the totals line, `BE_MVP_QEMU: PASS` followed
by the numbers of runs, attempts, and refused attempts.

**Refused attempts.** QEMU chooses its boot hart. When it is not hart 0,
the shim's start rule starts hart 0 and parks the boot hart. If that
boot hart is a domain hart of the run (hart 1 or 2), hart 0's firmware
probe finds it STARTED, prints `BE_MVP:02 FIRMWARE_PROBED …
started=<h>`, and fails closed with exactly `BE_MVP:FAIL firmware`. The
checker's verdict is then `REFUSED`, a precondition that did not hold
rather than an outcome, and the suite runs the image again, up to eight
attempts in all (`BE_MVP_QEMU_ATTEMPTS`); a run whose every attempt is
refused fails. A refused attempt exercises nothing of the run it
replaced. On the board the same refusal stops the campaign and is never
repeated (section 4). Only a run without the boundary can be refused:
under the boundary the device tree restricts the cold boot to hart 0,
the shim makes no HSM call, and a boot on another hart is a failure.
Since M15-3f an `io-service` attempt that its judge calls `UNMET`, the
buffer test's or its control's (section 12), with every other record of
it passing, is made again likewise, under the same bound, and under the
boundary too, where a refused attempt is not; a run whose every attempt
is refused or unmet fails and says which. Since M16 a `remap` attempt
that its judge and the capture checker both call `UNMET`, every other
record of it passing, is made again likewise (section 14). Since M18 a
`restart` attempt that its judge calls `MARGIN` (its every finding a
path above half its window), every other record of it passing, is made
again, at most three such attempts in a run, under the boundary too; a
run whose every attempt was refused, unmet, or `MARGIN` fails and says
which (section 15). In the suite run the excerpt below comes from,
`gcc/te-poc-k3-like` was refused on boot hart 2 and passed on boot hart
4:

```text
BE_MVP_QEMU[gcc/te-poc-k3-like]: PASS attempts=2 refused=1 boot_harts=2,4 qemu_exit=0 (BE_MVP_CAPTURE[direct te-poc]: PASS)
```

**A console at the board's rate.** On the board the serial line carries
one byte per 2,083 ticks of the 24 MHz timebase (115,200 baud), and the
firmware's `putc` waits while the line is behind. Under QEMU the line takes
each byte at once, so an ordinary run does not show what a slow line does
to the monitor's rings and windows. With `BE_MVP_QEMU_CONSOLE_TICKS=N`,
`run-qemu.sh` and the typist (`mvp/tests/session-typist.py`) start each
QEMU under `mvp/tests/slow_console.py`, which reads the machine's first
serial port at one byte per N ticks of QEMU's 10 MHz timebase, so that
the firmware waits as it does on the board: N=2083 is the board's rate,
4,800 bytes a second. It is a check to make before a session at the
board. One image, after `./mvp/mvp qemu`, from the repository's root:

```sh
env -i PATH=/usr/bin LC_ALL=C LANG=C SHELL=/bin/bash HOME="$HOME" \
  QEMU=/usr/bin/qemu-system-riscv64 PYTHON=/usr/bin/python3 \
  BE_MVP_QEMU_CONSOLE_TICKS=2083 \
  mvp/tests/run-qemu.sh "$(pwd -P)/build/mvp" \
  "$(pwd -P)/build/mvp/firmware/platform/generic/firmware/fw_dynamic.bin" \
  "$(pwd -P)/build/mvp/qemu/slow" anchor/gcc/k3-like
```

The capture is judged as any other, and each attempt also keeps the
launcher's record, `.console.json` (the rate asked and achieved, the bytes,
and the queue). Such a run is never a run of record: `./mvp/mvp` passes no
such variable, and the summary's first line states the rate,
`attempts.tsv` has a last column `console_ticks`, and the last line a field
`console_ticks=2083`, so that the evidence tool takes no such suite.

### One `te-poc` run, line by line

The excerpt is that passing attempt's capture,
`build/mvp/qemu/suite/gcc-te-poc-k3-like.2.console.log`, with OpenSBI's
banner and most of the guests' kernel lines left out (`…`), its first two
monitor lines taken from an M6 capture (`mvp/tests/fixtures/qemu-te-poc-gcc-m6.log`):
since M6 the boot prints `BE_MVP:00 BOOT_VALIDATED` and `BE_MVP:00
CONFIG_SEALED` where captures of images built before M6 show the accepted
R3 prelude, `BE_R3:01` to `BE_R3:06`; the checker takes either form, whole,
exactly one. Ticks, guest addresses, the identity, and the interleaving of
the two domains' lines differ from run to run or from image to image. The
committed captures under `mvp/tests/fixtures/`, which the checker's
self-test judges, read the same way without a QEMU run; `qemu-te-poc-gcc.log`
is a `te-poc` capture made with M1's guest kernel, and the `-m6` captures
are M6's. The excerpt's addresses are those of the layout before M11-3,
and its IPI signalling lines are retained pre-M11-4 evidence. Current
scenario images use timer ticks and print `TICK_PROBE`.
Since M11-3 the scenario line names the MVP region at `0x102068000`,
`0x3c000` bytes; the roots are at `0x102020000` and `0x102030000`, their
level-0 pages at `0x102025000` and `0x102035000`, and the `hgatp` values
change with them; `:07` names the hart region at `0x102040000`, `0x28000`
bytes; and `CONFIG_SEALED` counts four more extents, 19 for `te-poc`.
The excerpt is also of a run without the boundary. Since M11-7 a
`k3-like` run of `te-poc` is under the boundary: it enters on hart 0, so
it has no `BE_MVP_SHIM` line; OpenSBI's banner lists the image's OpenSBI
domains (`root`, `be_boot`, `be_g0`, `be_g1`, `be_park`, and since M11-8
`be_control`, hart 0's own) and has a line
`Domain commit digest : <64 hex>`, the partition identity that the
device tree gave M-mode; `:02` reads `BE_MVP:02 FIRMWARE_PROBED hsm=1
ipi=1 boundary=1 status=1:1,2:1 started=none identity=<64 hex>`, with
that identity, which the monitor has compared with its own; each `:08`
has no `status`; and after `:14` the firmware prints M-mode's commit
record of each of the eight harts, lines that begin `Domain commit
hart<N>:`, with `committed=1` and the hart's PMP entries for harts 1
and 2, and since M11-8 for hart 0 as well, which prints both `:08`
lines after its own confinement. A run on the `rva23` or `plic` machine,
of `te-poc-off`, still
prints the forms below.

```text
BE_MVP_SHIM: boot_hart=0x4 starting hart 0
BE_K3_B3: SHIM hart=0x0000000000000000 shim=0x0000000108000000 fdt=0x000000027fe00000 dest=0x0000000102000000 bytes=0x00000000000a4000
BE_MVP:00 BOOT_VALIDATED
BE_MVP:00 CONFIG_SEALED inventory=15 authorities=4 roots=2 harts=0,1,2 identity=6b72438740dba149
…
BE_MVP:01 SCENARIO name=te-poc domains=2 harts=0,1,2 of=8 ring_bytes=0x8000 mvp_region=0x102064000 mvp_bytes=0x40000 image_bytes=0xa4000
BE_MVP:02 FIRMWARE_PROBED hsm=1 ipi=1 status=1:1,2:1,3:1,4:0,5:1,6:1,7:1 started=4
BE_MVP:03 GSTAGE_BUILT_REWALKED domain=0 hart=1 gpa=0x80000000 hpa=0x110000000 size=0x4000000 leaves=32 root=0x102034000 vmid=1
BE_MVP:03 GSTAGE_BUILT_REWALKED domain=1 hart=2 gpa=0x80000000 hpa=0x114000000 size=0x4000000 leaves=32 root=0x10203c000 vmid=2
BE_MVP:03 CHANNEL_CHECKED channel=0 writer=0 reader=1 gpa=0x84000000 hpa=0x118000000 bytes=0x1000 level0=0x102039000,0x102041000 writer_pte=0x460000d7 reader_pte=0x46000053 config=9cf028073e08e0d3fe8f9f0e92f05c78e5af3e571c129748618b1c76883d457d
BE_MVP:04 PAYLOAD_CHECKED kernel_bytes=0x1cfcc4 image_size=0x203fb0
BE_MVP:05 DOMAIN_RAM_CLEARED domain=0 gpa=0x80000000 size=0x4000000 ticks=0x518a3
BE_MVP:05 DOMAIN_RAM_CLEARED domain=1 gpa=0x80000000 size=0x4000000 ticks=0x50d75
BE_MVP:05 CHANNEL_CLEARED channel=0 hpa=0x118000000 bytes=0x1000 ticks=0x574
BE_MVP:06 PAYLOAD_PLACED domain=0 kernel=0x80200000 kernel_bytes=0x1cfcc4 image_size=0x203fb0 dtb=0x83e00000 dtb_bytes=0x1000 ticks=0x2b72
BE_MVP:06 PAYLOAD_PLACED domain=1 kernel=0x80200000 kernel_bytes=0x1cfcc4 image_size=0x203fb0 dtb=0x83e00000 dtb_bytes=0x1000 ticks=0x279d
BE_MVP:07 BLOCKS_PUBLISHED region=0x102044000 bytes=0x20000 generation=1 budget_ticks=0x100000000
BE_MVP:08 HART_STARTED hart=1 domain=0 result=0 status=0 ticks=0x1a3d
BE_MVP:08 HART_STARTED hart=2 domain=1 result=0 status=0 ticks=0x1131
BE_MVP:09 HART_READY hart=1 domain=0 hgatp=0x8000100000102034 hstatus_controls=0x180 hedeleg=0xb15d hideleg=0x40 hcounteren=0x2 sie=0x2 henvcfg=0x8000000000000000 vstimecmp=0xffffffffffffffff
BE_MVP:09 HART_READY hart=2 domain=1 hgatp=0x800020000010203c hstatus_controls=0x180 hedeleg=0xb15d hideleg=0x40 hcounteren=0x2 sie=0x2 henvcfg=0x8000000000000000 vstimecmp=0xffffffffffffffff
BE_MVP:10 DOMAIN_ENTERED hart=1 domain=0 pc=0x80200000 a0=0x0 a1=0x83e00000 ticks=0x47d4
BE_MVP:10 DOMAIN_ENTERED hart=2 domain=1 pc=0x80200000 a0=0x0 a1=0x83e00000 ticks=0x47f3
BE_MVP_G0: [    0.000000] Machine model: Beryllium MVP guest
BE_MVP_G1: [    0.000000] Machine model: Beryllium MVP guest
BE_MVP:11 IPI_PROBE hart=1 domain=0 sent=0x1c5c3 received=0x1c7ee answered=0x1c9c5 spv=1
…
BE_MVP:11 IPI_PROBE hart=2 domain=1 sent=0x1d501 received=0x1ddf3 answered=0x1de10 spv=1
…
BE_MVP_G0: MVPINIT 07 CHANNEL role=writer gpa=0x84000000 bytes=4088 digest=0xeacaea8433f5c641 flag=0x42454d314348414e
BE_MVP:DENY hart=1 domain=0 seq=1 kind=unmapped cause=0x15 injected=0x5 gpa=0x84001000 htval=0x21000400 htinst=0x3303 stval=0x3f847e2000 sepc=0x11a20 vsstatus=0x200000022 vstvec=0xffffffff800da8fc ticks=0x1cf3d7 service=0x659
BE_MVP_G0: MVPINIT 08 DENIED n=1 kind=load gpa=0x84001000 va=0x3f847e2000 pc=0x11a20 signo=11 code=2 observed=1
BE_MVP_G1: MVPINIT 07 CHANNEL role=reader gpa=0x84000000 bytes=4088 digest=0xeacaea8433f5c641 polls=2 match=1
BE_MVP:DENY hart=2 domain=1 seq=1 kind=read-only cause=0x17 injected=0x7 gpa=0x84000ff8 htval=0x210003fe htinst=0x3023 stval=0x3f89803ff8 sepc=0x11a2c vsstatus=0x200000022 vstvec=0xffffffff800da8fc ticks=0x1e1d73 service=0x16d
BE_MVP_G1: MVPINIT 08 DENIED n=1 kind=store gpa=0x84000ff8 va=0x3f89803ff8 pc=0x11a2c signo=11 code=2 observed=1 unchanged=1
BE_MVP:DENY hart=2 domain=1 seq=2 kind=unmapped cause=0x15 injected=0x5 gpa=0x90000000 htval=0x24000000 htinst=0x3303 stval=0x3f89802000 sepc=0x11a20 vsstatus=0x200000022 vstvec=0xffffffff800da8fc ticks=0x1e8e0c service=0x32
BE_MVP_G1: MVPINIT 08 DENIED n=2 kind=load gpa=0x90000000 va=0x3f89802000 pc=0x11a20 signo=11 code=2 observed=1
…
BE_MVP_G0: MVPINIT 05 RESULT pass
BE_MVP_G0: MVPINIT 06 POWER_OFF
BE_MVP:12 DOMAIN_SHUTDOWN hart=1 domain=0 exits=164 sbi=162 ipi=1 base=14 time=0 dbcn_write=102 dbcn_read=45 dbcn_byte=0 srst=1 refused=0 lines=67 ring_peak=0xd0 entered=0x47d4 ticks=0x26c1a05
…
BE_MVP:12 DOMAIN_SHUTDOWN hart=2 domain=1 exits=167 sbi=164 ipi=1 base=14 time=0 dbcn_write=104 dbcn_read=45 dbcn_byte=0 srst=1 refused=0 lines=68 ring_peak=0x170 entered=0x47f3 ticks=0x26ed791
BE_MVP:13 RUN_COMPLETE domains=2 records=146 wakes=119 idle_ticks=0x26aaf1b overlap_ticks=0x26bd212 ticks=0x26ef3c8
BE_MVP:14 SHUTDOWN type=0 reason=0
```

- **`BE_MVP_SHIM` and `BE_K3_B3: SHIM`.** QEMU's firmware entered the shim on
  hart 4; the shim's start rule started hart 0 and parked hart 4, and hart 0
  printed the shim line, with the shim's address, the FDT, and the flat
  image's destination and size. A run that enters on hart 0 has no
  `BE_MVP_SHIM` line.
- **`:00 BOOT_VALIDATED` and `:00 CONFIG_SEALED`.** The accepted boot check
  passed (hart 0, the image's layout, the SBI identity); then hart 0
  copied the image's inventory (15 resources here: the core's code and
  data, each domain's root pool, stack, saved page, and block, the MVP
  region, the staging reserve, both windows, and the channel page) and
  proposal (the two domains with their harts and VMIDs, and the 4
  authorities the policy granted: each window, and the channel page for
  the writer and for the reader), validated them through the ported
  accepted R1 mechanism, sealed them, derived the two roots, and checked
  that the derived windows, pages, bindings, and rights are what the image
  links. `identity` is the first 16 hex digits of the SHA-256 over the
  canonical inventory and proposal, which the authority report records as
  `identity.core_identity`. A failure here fails closed before any hart
  starts.
- **`:01 SCENARIO`.** The scenario the image was built for, its harts (`0,1,2`
  of `8`), the ring size, the MVP region, and the flat image's size.
- **`:02 FIRMWARE_PROBED`.** SBI HSM and IPI are present, and harts 1 to 7
  have these HSM states (`1` STOPPED, `0` STARTED): both domain harts are
  STOPPED, and the one STARTED hart is the shim's boot hart, which
  `started=4` names.
- **`:03 GSTAGE_BUILT_REWALKED`.** Each domain's G-stage root, built in the
  MVP pool and walked again from its bytes: the 64 MiB window at GPA
  `0x80000000` maps HPA `0x110000000` for domain 0 (hart 1, VMID 1) and
  `0x114000000` for domain 1 (hart 2, VMID 2).
- **`:03 CHANNEL_CHECKED`.** The one channel page, GPA `0x84000000` at HPA
  `0x118000000`, in both roots, each through its own level-0 page; the
  writer's leaf `0x460000d7` (valid, read, write, user, accessed, dirty)
  and the reader's `0x46000053` (no write), checked against the sealed
  channel record; and `config=`, the configuration identity (section 6).
- **`:04` to `:06`.** The staged kernel's size and `image_size` against the
  guest pins; both windows and the channel page zeroed; each domain's kernel
  placed at GPA `0x80200000` and its DTB at `0x83e00000`. Since M9 a
  `:06 LAUNCH` line per domain, the log's `:19` block, and the barrier's
  `:20 REGISTERS` line follow here, before `:07` (the section
  [The measurement log](#the-measurement-log-06-launch-19-and-20-m9)); this
  excerpt predates them.
- **`:07 BLOCKS_PUBLISHED`.** The boot barrier: each domain hart's
  descriptor, first-entry frame, walked mappings, and configuration
  words filled in its published page, the generation word written last;
  `region` names the hart region, which since M11-3 holds the mailboxes
  that the domain harts write and their private blocks, `0x28000` bytes at
  `0x102040000` (`0x20000` bytes at `0x102044000` before M11-3, as in this
  excerpt); `budget_ticks` is the run budget.
- **`:08` to `:10`.** Hart 0 starts harts 1 and 2 through SBI HSM; each
  domain hart reads back its armed control registers (its `hgatp` names its
  VMID and root; `hedeleg` reads `0xb15d` in QEMU and `0xb15c` on the board,
  where the register is WARL); and each enters its guest at the kernel's
  entry with the DTB in `a1`.
- **`BE_MVP_G0: ` and `BE_MVP_G1: `.** Each domain's console. A guest's
  console writes become records in its hart's ring; hart 0 drains the two
  rings in turn and prints each line behind its domain's prefix, so no domain
  writes the console itself.
- **`:11 TICK_PROBE`.** In the current line, after a VS domain's first line,
  hart 0 publishes PING and the VS-domain hart answers at its next tick:
  `sent`, `received`, and `answered`, with `spv=1` in guest mode or `0` in
  a checked management wait. The excerpt's `IPI_PROBE` is historical.
- **`MVPINIT 07 CHANNEL`.** The writer filled the channel page and set its
  flag; the reader read it. Both print the same digest, and the reader
  `match=1`.
- **`BE_MVP:DENY`.** One line per denied access, printed by hart 0 from the
  record the domain hart posted: the domain, the sequence number, the kind
  (`unmapped`, the root maps nothing at that GPA; `read-only`, a store to a
  page whose leaf has no write), the guest-page fault's cause (`0x15` load,
  `0x17` store), the access fault injected into the guest (`0x5` load, `0x7`
  store), the GPA, `htval` (the GPA shifted right by 2), `htinst`, `stval`,
  `sepc`, the guest's `vsstatus` and `vstvec`, the exit's ticks, and
  `service`, the ticks from the exit to the record.
- **`MVPINIT 08 DENIED`.** The guest's own report of the same access, from
  the signal handler of a forked child of its init: `signo=11 code=2`
  (`SIGSEGV`, `SEGV_ACCERR`), `observed=1`, and, for a store, `unchanged=1`.
  G0 loads from the page beside the channel page; G1 stores into the channel
  page's last doubleword and loads from `0x90000000`, which its root does not
  map.
- **`MVPINIT 05` and `06`.** After its computation steps and a one-second
  sleep (`MVPINIT 03`, `04`), the init reports `RESULT pass` and powers off,
  which stops only its own hart.
- **`:12 DOMAIN_SHUTDOWN`.** The VS domain's counters: `exits`; `sbi`, the sum
  of `base`, `time`, `dbcn_write`, `dbcn_read`, `dbcn_byte`, `srst`, and
  `refused`; `ipi=0`; the uncharged `tick` count; the lines printed; the
  outbound ring's high-water mark (`ring_peak`); and its entry and shutdown
  times. The denials are not printed here: the checker counts the `DENY`
  lines and requires `exits = sbi + denials`. The excerpt has the earlier
  IPI field and sum.
- **`:13 RUN_COMPLETE` and `:14 SHUTDOWN`.** The records hart 0 drained, its
  wakes and idle ticks, `overlap_ticks` (the overlap of the two domains'
  entered-to-shutdown intervals), and the run's ticks; then hart 0's SRST
  shutdown, after which QEMU stops, the oracle reads it, and QMP `quit`
  ends QEMU with status 0.

For this attempt, the checker's output ends:

```text
BE_MVP_COUNTS: boot_hart=4 rule_hart=4 started=4 exits_g0=164 exits_g1=167 denials_g0=1 denials_g1=2 records=146 wakes=119 overlap_ticks=0x26bd212 shorter_ticks=0x26bd231 alternations=87 g0=67 g1=68
BE_MVP_COSTS: …
BE_MVP_RESULT: PASS terminal=shutdown-requested
BE_MVP_CAPTURE[direct te-poc]: PASS
```

### What the capture checker judges

The capture checker, a semantic checker, reads a capture once, splits it into
hart 0's stream and each domain's prefixed stream, and judges each stream
against the image's expectation file, which the generator wrote from the
scenario (here `build/mvp/gen/te-poc/expect/te-poc.json`); it names no
scenario line itself. Its docstring states every rule. In outline:

- **The capture.** Only loader output before the first marker line; from
  there, every line whole, printable, and of one tag.
- **Exact cardinality and order.** Each control line once, in order; each
  domain's `:09` to `:12` once, in order; `:13` and `:14` once; no line of
  any stream after `:14`. Each domain's required lines once each, in order,
  with its own guest ID; every `MVPINIT` line once; and no rejected substring
  (`panic`, `Oops`, `unhandled signal`, `RESULT fail`, and the others its
  expectation lists).
- **The counters.** Exact where the expectation fixes them (such as `ipi=0`,
  `srst=1`, `time=0`, and `refused=0`) and within ranges elsewhere; `exits` the
  sum of charged scenario exits (`exits = sbi + denials` for `te-poc`);
  `tick` counted apart and bounded by the run interval; `sbi` the sum of its
  classes; `lines` the lines printed; `wakes` bounded by the run interval;
  and `ring_peak` at most half the ring.
- **Concurrency.** `overlap_ticks` at least half of the shorter domain's
  interval, and at least K = 8 alternations between the two domains' lines
  on the console (the alternation floor).
- **The denials.** For each domain, the `DENY` lines, the guest's `MVPINIT 08`
  reports, and the expectation's denials agree in number, order, and fields:
  the same GPA; `htval` = GPA >> 2; `stval` = `va`; `sepc` = `pc`; the cause
  and the injected cause by kind; one Direct-mode `vstvec`; each `DENY`
  before its report; and each report `signo=11 code=2 observed=1`, a store's
  also `unchanged=1`.
- **The channel and the report.** Equal writer and reader digests with
  `match=1`; `CHANNEL_CHECKED`'s page, both leaves derived from the report's
  flags, and its configuration identity; and the report given to the checker,
  which must have the SHA-256 the expectation names, six grants each with
  its rule, one declared flow, and every analysis `pass`.
- **The log (M9).** From hart 0's stream alone: the `:19` block rebuilt
  into the page byte for byte, the registers replayed and compared with
  both `:20` lines, every digest recomputed from the build's inputs, every
  record and register compared with the image's post-link reference, the
  per-image contract and the lines' positions (each domain's `LAUNCH` and
  `gated-pass` before its `:08`, the close before `:07`, the terminal `:20`
  before `:14`), `DOMAIN_TERMINATED`'s digest the domain's launch register,
  and stream 0's difference reported as the finding `self-report differs:
  OBJECT`; the rebuilt page is exported as `log.json`.

Its verdicts are `PASS`, `FAIL`, `REFUSED`, and `STOP` (exit status 0, 1, 3,
and 4). Only hart 0's lines can end a run; a domain line never does,
whatever text it holds. `BE_MVP_COSTS` is recorded only. As part of
`./mvp/mvp check`, the checker's self-test and mutation test, adversarial
tests, run it on the committed fixtures and on seeded and named mutations of
them, each of which must be rejected for its own reason. `anchor`'s
expectations add `PAGE_CHECKED`, `PAGE_CLEARED`, `SECRET_PLACED`,
`BE_MVP:MGMT`, `DOMAIN_PAUSED`, and `DOMAIN_TERMINATED` lines (and, in
captures made before M9, a `MEASURED` line, since replaced by the
protected domain's `LAUNCH` and its secret-page record), and the checker
computes each domain's launch register and each request's HMAC-SHA-256
itself; `mvp/tests/fixtures/qemu-anchor-gcc-m9.log` is a committed
`anchor` capture, `qemu-anchor-gcc.log` M2's.

### The negative variants

`./mvp/mvp variants` builds every variant image for both toolchains and holds
each to the image checker: it must differ from its toolchain's scenario image
in exactly its one change. `./mvp/mvp qemu` runs each against its own
expectation file, which names the failure it must show: the first
`BE_MVP:FAIL` of the declared class after the declared group of lines, then
its `DETAIL` line in the class's form. A variant that fails as declared
passes the checker; `reader-write`'s run, for example, ends:

```text
BE_MVP:FAIL gstage
BE_MVP:DETAIL channel=0 domain=1 hart=2 walked=0x460000d7 declared=0x46000053
```

| Scenario (list in `mvp/Makefile`) | Variant | Its one change | Declared outcome | Runs on |
| --- | --- | --- | --- | --- |
| `two-guests` (`MVP_VARIANTS`) | `payload` | the staged kernel's `magic2` altered | `FAIL payload` | QEMU and the board |
| | `exit-budget` | each domain's exit ceiling is 64 | `FAIL exit-budget` | QEMU |
| | `run-timeout` | the run budget is 2^20 ticks | `FAIL run-timeout` | QEMU |
| | `ring-full` | 1 KiB outbound rings, and hart 0's first drain delayed | since M11-7, under the boundary: hart 0's `FAIL ring` for the first failure record that it drains, with both VS-domain harts' state words failed with the ring's class; `ring-full-off`, the copy without the boundary, keeps each domain hart's own `FAIL ring` | QEMU |
| | `hart-start` | domain 1 bound to hart 9 | `FAIL hart-start` | QEMU |
| | `init-exit` | G1's DTB runs `/init-exit` | `FAIL guest-reboot` | QEMU |
| | `rdcycle` | G0's DTB runs `/init-rdcycle` | `FAIL virtual-instruction` | QEMU |
| | `sbi-time` | both DTBs without `sstc` | passes, with `time` above 0 | QEMU |
| | `shim-rule` | the shim's start rule forced onto hart 1, which waits until the firmware reports hart 0 stopped (at most 2^27 ticks) before it starts it | passes, with the rule line and `started=none`; past the wait, the shim's `BE_MVP_SHIM: FAIL hart 0 not started` line and a shutdown, which the checker names | QEMU |
| | `hostile` (M7) | G0's DTB runs `/init-hostile`, a guest that prints every byte value, a forged monitor line, a forged prefix, a terminal query, and a 300-byte line | passes: every forged line inside a line of its own prefix, every non-printable byte as `?`, the long line split at 256 (section "Console input") | QEMU |
| `te-poc` (`TE_POC_VARIANTS`) | `reader-write` | the root builder writes W and D into the reader's channel leaf | `FAIL gstage`: the channel check refuses it | QEMU and the board |
| | `no-inject` | `denial` removed from the accepted-exit set | `FAIL guest-page-fault` at the first denied access | QEMU and the board |
| `anchor` (`ANCHOR_VARIANTS`) | `secret-shared` | the page builder also maps the secret page into the host's root | `FAIL gstage`: the page check refuses it | QEMU |
| | `response-writable` | the page builder writes W and D into the host's response leaf | `FAIL gstage`: the page check refuses it | QEMU |
| | `wrong-measurement` | the protected domain's expected launch register differs in one bit (since M9; before M9, the expected measurement) | `FAIL measurement` at the domain's gate, before any domain hart starts | QEMU and the board |
| | `no-grant-check` | hart 0 decides management requests without the grants; the run budget is 2^27 ticks | the protected domain terminates the host, then `FAIL run-timeout` | QEMU and the board |

The `no-sstc` and `firmware-version` runs above are two more `two-guests` negatives,
made with the scenario's off copy under another CPU or firmware. Four negatives
stop at the offline policy check and build no image: `undeclared-flow` and
`grant-without-rule` for `te-poc` (`MVP_POLICY_NEGATIVES`), and
`grant-without-rule` and `secret-flow` for `anchor`
(`ANCHOR_POLICY_NEGATIVES`); section 5 shows one.

Since M11-7 a variant with a device tree or a console grant of its own
has a partition descriptor of its own, so its monitor also differs from
the scenario image's in its partition identity, which the image checker
compares with that descriptor. M11-7 adds two more kinds of run:

- `anchor`'s `breach-g0` and `breach-g1`, the hostile-monitor images
  (`mvp/scenarios/anchor/breach.json`): test images in which HS-mode code
  on one VS-domain hart makes 112 attempts on memory, device registers,
  and firmware calls outside that hart's profile. Under the boundary each
  attempt must end as it declares (an access fault, a refused call, or an
  illegal instruction; five controls inside the profile succeed), M-mode's
  counts must equal those sums, and the scenario must still run to
  `anchor`'s end. Their copies without the boundary, `breach-g0-off` and
  `breach-g1-off`, must show the effect of every attempt that has a
  witness. Since M11-8 `breach-c` is the control hart's
  (`mvp/scenarios/anchor/breach-control.json`): hart 0's HS-mode code
  makes 132 attempts after its confinement (88 that must end in an access
  fault, 2 in an illegal instruction, 28 firmware calls that must be
  refused and 7 that the firmware must reject, 2 console writes of no
  byte, and 5 controls inside its profile); M-mode's counts for hart 0
  must be 88, 28, and 7; and `breach-c-off` must show the effect of every
  attempt that has a witness.
- `two-guests`' `boundary-…` runs, the boundary's own negatives (seven
  since M11-7, twelve since M11-8):
  its image under a firmware without the boundary extension
  (`boundary-absent`), or under a device tree changed in one place
  (`boundary-no-identity`, `boundary-identity`, `boundary-two-narrow`,
  `boundary-wrong-boot`, `boundary-no-list`, `boundary-no-window`); and
  the control hart's five: `boundary-control-absent`, `-no-list`,
  `-wrong-boot`, and `-two-narrow`, in which hart 0's `confine` is
  refused (`BE_MVP:DETAIL boundary=1 confine=-4`, then `FAIL boundary`),
  and `boundary-control-no-mailbox`, in which hart 0's first read of a
  mailbox faults (`FAIL exception`). Each
  must fail closed for its declared reason, and each changed tree is
  admitted only for its own run.

### Console input: the shell images and their sessions (M7)

Since M7 the monitor can take input from the one serial console
(`planning/mvp-m7-plan.md`). In an image whose sealed configuration grants
console input to a domain (`scenario.json`'s per-domain `console_input`,
carried into `mvp-config.c` and sealed with the rest; the accepted
scenario images grant it to none), hart 0 prints `BE_MVP:15 INPUT_ARMED
grants=g0,g1 prefix=0x7e` after the barrier, then polls the firmware
console (`sbi_debug_console_read`) on the control hart's 2^18-tick timer,
after each tick's drain, at most 256 bytes a poll. Each byte goes through
a three-state parser: at the start of a typed line `~0` or `~1` selects
the domain that receives input (hart 0 prints `BE_MVP:16 FOCUS g<d>`),
`~~` is a literal `~`, and `~` followed by anything else is dropped; every
other byte goes to the focused domain's **input ring**, a 4 KiB
single-writer ring in its block's unused region (hart 0 writes, the
domain hart reads, no IPI). A byte for no focus, for a domain without the
grant or not running, for a full ring, before arming, or in a bad
sequence is dropped and counted; the first drop of each reason prints
`BE_MVP:17 INPUT_DROP <reason>`, and before `BE_MVP:13` hart 0 prints the
run's accounting, `BE_MVP:18 INPUT read=N g0=N:<16 hex> g1=N:<16 hex>
dropped=...`, the hex the SHA-256 of the bytes delivered to that domain.
The domain hart serves the guest's `sbi_debug_console_read` from its ring
only for a granted domain, after checking the guest's whole buffer
against its own window (the write path's rule); any other domain's read
stays `SBI_ERR_DENIED`, so the SBI implementation version is now 5 (6
with the management extension). The output path is unchanged: every
guest byte outside `0x20`-`0x7e` prints as `?` and every line begins with
a tag or the domain's prefix, which the `hostile` variant exercises.

`./mvp/mvp variants` builds each scenario's **shell image**,
`<scenario>-shell`, whose granted domains boot `/init-shell`: PID 1 mounts
procfs at `/proc` (`nosuid`, `nodev`, `noexec`) and starts BusyBox's `sh`
on `/dev/hvc0`, and the verbs `be-chan write|read`,
`be-deny load-unmapped|store-shared`, and `be-anchor request N|pause|terminate`
(links to the init) make M1's and M2's demonstrations from the shell. In
`anchor` only the untrusted host gets a shell; the protected domain keeps
its accepted role and no grant, so no typed byte can reach it and the
checker requires its secret's bytes absent from the capture. Each shell
image has a **session**, `mvp/scenarios/<scenario>/sessions/shell.json`:
static data, never executed, a list of `focus`, `send`, `expect`, and
`negative` steps with `NONCE` standing for a run nonce. `./mvp/mvp sessions`
(part of `check`) runs `mvp/tests/session-typist.py` for each session and
toolchain: QEMU's serial line on a pipe whose own log is the capture, the
typist typing each line one key per 10 ms after the focus and echo lines
it waits for (lockstep: no type-ahead), every key recorded in `typed.txt`
with its step, the nonce in `nonce.txt`, the session's SHA-256 in
`session.txt`; then the capture checker judges the run with those three
files: the `:15` to `:18` lines, each domain's delivered count and SHA-256
recomputed from the typed keys through the checker's own routing model,
the drops the session provokes and no other, the nonce echoed by the
focused domain in its own focus period and nowhere else (so a canned
transcript satisfies nothing), each denial's `MVPINIT 08` line, the
channel's text read back. A `te-poc` session types 22 steps in about 8 s
and ends with both shells exited and both domains powered off inside the
run budget. Since M11-7 each shell image is built with the boundary and
its session runs under its device tree (step 1's until M11-8, step 2's
since), in one attempt, judged by
`mvp/tests/check-boundary.py` too. `./mvp/mvp live` prints the QEMU command
line, with that device tree, for a human
session at each shell image: a demonstration, never evidence. Since
2027-01-01 the shell images' run budget is 2^35 ticks (about 24 minutes
on a 24 MHz timebase, 57 on QEMU's 10 MHz), so that a person's session
at a board's console is not cut short; every other image keeps its own.

Board evidence for the console path is one typed characterization under
board policy item 8 (M7-6) and, later, release candidate 4's campaign;
until then the ledger's console rows (C-47, C-48) carry no board method;
release candidate 4's campaign types each shell image's session once, by
the tool, under the same item (the campaign bullet in section 4).

### The measurement log: `:06 LAUNCH`, `:19`, and `:20` (M9)

Since M9 every image's control hart keeps a **measurement log** before
any domain hart starts: one 4 KiB page in hart 0's MVP-region BSS, a
128-byte header and up to 41 records of 96 bytes (the close included),
and 128 bytes of registers beside it, one per stream, written as the
Beryllium log profile, version 1, states them offset by offset
(`mvp/docs/log-profile.md`; the profile is derived from the TCG Canonical
Event Log format and is not CEL, and no interoperability with any
TPM-facing tool is claimed). After the placement and before the boot
barrier, `measure_log()` in `src/mvp-runtime.c` appends, in a fixed order:

- **R2, stream 0, the self-report:** five ranges of the monitor as loaded,
  by link symbols (`monitor-text`, `monitor-rodata`, `monitor-input`,
  `mvp-text`, `mvp-rodata`), each hashed in place; kept because the ranges
  reproduce byte for byte across clean rebuilds (the M9 plan's Q4);
- **R3, stream 1, the sealed configuration:** the sealed core identity
  (the `CONFIG_SEALED` identity, hashed from the canonical bytes) and the
  console grants (one byte per domain, then SHA-256), both `measured`; and
  two `informational` records the build carries, the configuration
  identity and the policy identity (`policy-absent` for `two-guests`);
- **R4, one stream per domain (2 and 3):** the domain's kernel Image and
  device tree as placed in its window and, for `anchor`'s protected domain,
  its secret page; the last of them carries the domain's **gate**: the
  stream's register after it is compared with the image's expected launch
  register, a constant linked into `.mvp.rodata`, and the record's outcome
  is `gated-pass` or `gated-fail`;
- the **close**, with the image's expected count; a page whose count
  would differ cannot close, and a page that cannot close, an overflow
  (a data record at slot 40), or a record outside the enumerations fails
  the run as `BE_MVP:FAIL log` before any hart starts.

Each `measured` record extends its stream's register, R := SHA-256 of R
followed by the record's digest; `informational` records extend nothing.
In the `te-poc` capture of `mvp/tests/fixtures/qemu-te-poc-gcc-m9.log`
the log's lines stand between `:06 PAYLOAD_PLACED` and `:07` (an M9
capture, so its `:07` line shows the hart region before M11-3):

```text
BE_MVP:06 LAUNCH domain=0 hart=1 register=d4a20b05… expected=match ticks=0x70793
BE_MVP:06 LAUNCH domain=1 hart=2 register=050a0c56… expected=match ticks=0x6f67c
BE_MVP:19 LOG header magic=BEMVPLOG version=1 hlen=128 rlen=96 capacity=41 count=14 state=closed alg=0x000b scenario=d40c11c1… config=5c9678f1…
BE_MVP:19 LOG record seq=0 producer=0 type=measured stream=0 object=monitor-text repr=as-placed outcome=recorded base=0x0000000102000000 length=0x0000000000002e10 dlen=32 srec=0 expected=0 digest=f679336d…
…
BE_MVP:19 LOG record seq=10 producer=0 type=measured stream=2 object=device-tree repr=as-placed outcome=gated-pass base=0x0000000113e00000 length=0x0000000000001000 dlen=32 srec=1 expected=0 digest=5aca65d9…
…
BE_MVP:19 LOG record seq=13 producer=0 type=close stream=255 object=close repr=none outcome=none base=0x0000000000000000 length=0x0000000000000000 dlen=32 srec=0 expected=14 digest=0000…
BE_MVP:20 REGISTERS at=barrier r0=8c7121c0… r1=c1dbf437… r2=d4a20b05… r3=050a0c56… ticks=0xe3b44
BE_MVP:07 BLOCKS_PUBLISHED region=0x102044000 bytes=0x20000 generation=1 budget_ticks=0x100000000
```

- **`:06 LAUNCH`**, one per domain in domain order, each printed when its
  gate passes: the domain's launch register and `expected=match`; its
  `ticks` are the hashing of that domain's records (here `0x70793` ticks,
  about 46 ms at QEMU's 10 MHz clock, for a 2 MB kernel).
- **The block**, `:19`: the header line, then one line per record in
  sequence, each field at its fixed width (`magic=` as ASCII, hex in lower
  case, `dlen=32`, `srec` the record's index in its stream, `expected` the
  close's count and `0` elsewhere). It is rendered on three paths only:
  after the close (as here), on a failed gate, and on a log failure; on any
  other failure nothing is rendered.
- **`:20 REGISTERS at=barrier`**, the four registers after the close and the
  hashing total (`ticks=`, saturated at `0xffffffff` so the line fits the
  320-byte line buffer); and **`at=terminal`**, the same registers printed
  again before `:14` from the values rendered at the barrier, so a reader
  sees that nothing extended them during the run. `DOMAIN_TERMINATED`'s
  `sha256=` is since M9 the domain's launch register, the stored value read
  again.

A **failed gate** is what the `wrong-measurement` image shows
(`qemu-wrong-measurement-gcc-m9.log`): the protected domain's expected
launch register has bit 0 flipped by the generator, so its secret-page
record is `gated-fail`, the block is printed open, and hart 0 fails the
run as `BE_MVP:FAIL measurement` with `DETAIL … computed=3d803ea2…
expected=3c803ea2…`, before any `:08 HART_STARTED`. The **self-report**
is what `self-report-flip` shows (`qemu-self-report-flip-gcc-m9.log`):
`anchor`'s image with bit 0 of the inert `be_mvp_log_canary` flipped after
the link (`tools/flip-canary.py`), which runs to completion with `anchor`'s
counts, its `mvp-rodata` digest differing from the nominal reference, and
is judged with exactly one finding, `self-report differs: mvp-rodata`; the
digest gates nothing, and a monitor altered before it measures itself
reports what the altered code chooses.

**What the checker does with it.** The capture checker's log module
(`tests/log_module.py`) rebuilds the page from the `:19` lines byte for
byte (and refuses a capture whose lines do not rebuild), replays the four
registers from the records and compares them with both `:20` lines,
recomputes every digest from the build's inputs under `--build-root` (the
monitor's ranges from the boot image, each domain's kernel and device tree
from the build input the reference names, the identities from the
generator's canonical inputs), compares every record and register with the
image's **post-link reference manifest** (`build/mvp/references/<toolchain>/<image>.json`,
written by `tools/gen-reference.py` from the linked image's own constants
and the linker's symbols, 29 images per toolchain), requires the
per-image contract (`v1` 13 records, `v2` 14, `v3` 15, a probe 9; each
domain's `LAUNCH` and `gated-pass` before its `:08`, the close before
`:07`, the terminal `:20` before `:14`), and exports the rebuilt page as
`log.json` beside the run's `result.json`. Its lines for the capture above:

```text
BE_MVP_LOG: contract=v2/complete r2=kept state=closed count=14 lines=17 bytes=4556 boot_image=nominal reference=f7dd5e47ec831760 export=7b94cc1699e5a0fb
BE_MVP_LOG_REGISTERS: at=barrier r0=8c7121c0… r1=c1dbf437… r2=d4a20b05… r3=050a0c56…
BE_MVP_LOG_REGISTERS: at=terminal …
BE_MVP_LOG_REGISTERS: at=replayed … (unprotected)
BE_MVP_LOG_TICKS: barrier=0xe3b44 launch_g0=0x70793 launch_g1=0x6f67c
BE_MVP_LOG_RECORD: seq=0 object=monitor-text stream=0 reference=equal recomputed=equal
…
BE_MVP_LOG_RECORD: seq=13 object=close stream=255 reference=equal recomputed=none
```

`bytes=4556` is the new console volume the log's text adds to a run, and
`BE_MVP_LOG_TICKS` the hashing cost, both recorded and judged against
nothing (the M9 plan's D-10). `(unprotected)` on the replayed line says
what the registers are: values in hart 0's memory, replayed by the
checker, with no key, nonce, counter, or root of trust. What the log is
not: it is a local identity, not attestation; a record does not show the
bytes unchanged after the point of measurement; SPL, OpenSBI, U-Boot, and
the board's device tree are unmeasured; U-Boot's MD5 of the loaded image
on the board (a CRC-32 in the rehearsal, nothing in a direct QEMU boot) is
attribution of a run to its image and stays beside the log, never in it;
and the board's lifecycle and debug state are a dated human probe,
recorded on `planning/mvp-m9-platform-probe.md` when performed. Files
inside a guest are never measured (IMA is never used: `tools/guest-pins.py
--check` refuses a guest `.config` that sets any `CONFIG_IMA` or
`CONFIG_EVM` option).

### The board's boot path, in QEMU: the U-Boot rehearsal

```sh
./mvp/mvp uboot-rehearsal
```

runs `mvp/tests/uboot-rehearsal.sh`: release candidate 2's boot path from
U-Boot's prompt to the monitor's SRST shutdown, under QEMU on the
`k3-like` machine with eight harts and 8 GiB. The firmware base is the
firmware, B3's pinned upstream U-Boot v2022.10
(`qemu-riscv64_smode_defconfig`) the kernel QEMU loads, and a raw disk,
made with the lock's `sfdisk` and `mke2fs`, holds a GPT with one ext4
partition labelled `beryllium` and on it the case's QEMU-only image
(section 2). The driver, `mvp/tests/uboot-rehearsal/run-qemu-uboot.py`,
after B3's, stops the autoboot, types the session's `be_*` lines and
`bootcmd` one key at a time, pressing Enter only when U-Boot's echo is
exactly the line, types `boot`, and judges the capture with its own
checks; the capture checker then judges it in `uboot` mode (below). An
attempt whose firmware starts on a domain hart is refused and made again,
as in the QEMU suite. Since M11-7 each case runs under the boundary, with
its image's device tree, step 2's since M11-8 (the fall-through with
`two-guests`' GCC image's): the firmware starts on hart 0, each case has
one attempt, and
the oracle's read and `mvp/tests/check-boundary.py` judge it as in the
suite; the fall-through, which ends with no reset, must show the banner's
digest, no VS-domain hart started, and no commit record: no monitor runs
in it, so hart 0 stays in the boot OpenSBI domain.

The rehearsal departs from the board's session where QEMU must, and its
`summary.txt` says so: `be_ld` loads from `virtio 0:${be_part}` where the
board's loads from `nvme 0:${be_part}` (QEMU has no NVMe device here),
`be_boot` lacks the board's leading `nvme scan;`, `be_orig_bootcmd` is a
stand-in that prints `BE_UBOOT_REHEARSAL: FALLTHROUGH`, and the variables
are set in RAM and run by a typed `boot`, since QEMU's U-Boot has no
saved environment and no reset that reads one back; the board never types
`boot`. The cases are each toolchain's `two-guests`, `te-poc`, and
`anchor` images, and the fall-through: a `be_image` that names no file,
after which `bootcmd` must run the stand-in and never reach `Starting
kernel ...`. `UBOOT_REHEARSAL_ALL=1` adds three of the board's four
probe images (all but `probe-console-input`) and five negatives, with
GCC. The rehearsal exercises the hush text, the ext4 load from a
partition, the digest line (`crc32`: the upstream build has no
`md5sum`), `booti`'s move of the image to `L`, and a boot from a U-Boot
environment; it does not exercise the BSP's saved-environment storage,
which only the board does, nor the board's `md5sum` witness.

The U-Boot binary is an external input, never committed:
`build/k3-b3/u-boot-build/u-boot.bin`, which the rehearsal refuses unless
its SHA-256 is the lock's `MVP_PIN_UBOOT_BIN_SHA256`. `make -C mvp
uboot-build`, a Make target with no wrapper command, builds it with B3's
`bringup/k3-b3/tests/build-uboot.sh` from a pinned shallow clone, which
needs the network once, when it is missing or differs. The records are
under `build/mvp/uboot-rehearsal/`: `summary.txt`, whose last line is
`BE_MVP_UBOOT_REHEARSAL: PASS` or `FAIL`, and for each case `status.txt`
and each attempt's `console.log`, `uart.log`, `qemu.txt`, `typed.txt`,
`session.txt`, `check.txt`, `result.json`, `oracle.json`, and, since
M11-7, `boundary.txt`. The rehearsal
is not part of `check`; its driver's self-test is.

**The `uboot` mode.** For a boot by U-Boot's `booti`, the capture checker's
`--mode uboot` requires, before the shim's first line, exactly one U-Boot
banner and, on the board, whose OpenSBI prints no banner, exactly one SPL
banner; then, after the last autoboot line, these once each and in order:
`be_ld`'s `N bytes read` (N the image's size) and one digest line, `md5
for 140000000 ... ==> D` (D the image's MD5; the board) or `crc32 for
140000000 ... ==> C` (C the image's CRC-32; QEMU's upstream U-Boot has no
`md5sum`, and this board's BSP U-Boot prints nothing for `crc32`: the
vendor's build compiles the hash result printing out, as the
characterization of 2026-10-30 found); `booti`'s `Moving Image from
0x140000000 to 0x108000000, end=…`, `## Flattened Device Tree blob at A`,
and `Booting using the fdt blob at 0xA`; `Loading Device Tree to F, end E
... OK` on the board or `Using Device Tree in place at F, end E` in QEMU;
and `Starting kernel ...`. The shim's `fdt` must be F, U-Boot's control
device tree, which must lie, through E, outside every MVP extent. On the
board the boot hart must be 0; in QEMU it is the OpenSBI banner's, and a
domain hart's boot is `REFUSED` (a failure, for an image built with the
boundary). The BSP's three-decimal `[ nnn.nnn] `
stamps are stripped from U-Boot's lines only. Its two fixtures,
`mvp/tests/fixtures/board-uboot-two-guests-gcc.log` and
`qemu-uboot-two-guests-clang-hart6.log`, put a fixed template of U-Boot's
lines, after B6's recorded board run and B3's QEMU run, in front of
recorded monitor output, until a boot from the Beryllium partition is
recorded; the self-test and the mutation test judge them and their
mutations. `--mode kexec` is kept, test-only, to judge again the retained
kexec captures among its fixtures (the M5 plan, Q4); nothing in the MVP
line launches anything by kexec.

## 4. Run on the board

The board is one SpacemiT K3 COM260, eight harts. At every reset its
resident firmware in the QSPI NOR runs, U-Boot SPL, the BSP's OpenSBI, and
U-Boot 2022.10, and U-Boot's saved environment boots the board's Fedora
Linux from the NVMe. The tools reach Fedora over `ssh` (`K3_SSH` names the
destination) and the serial console through the operator's picocom
session. The board is shared: a session runs only when the responsible
human has scheduled it and confirmed that the board is free.

### The board policy

Release candidate 2's board runs boot from system reset, under the board
policy of Plan revision S3-A (`planning/mvp-plan.md`, S3-A.1) as the M5
plan (`planning/mvp-m5-plan.md`) carries it out:

- At each reset the resident firmware and U-Boot run, and a boot command
  installed in U-Boot's saved environment for one session loads the MVP
  image from one ext4 partition labelled `beryllium` on the NVMe; `booti`
  enters the shim. Fedora only stages the images and answers read-only
  checks. kexec is not used.
- Nothing writes SPL, OpenSBI, U-Boot, the UFS, `env_k3.txt`, or any
  partition but `beryllium`. U-Boot's saved environment changes only
  within a recorded session, by declared `be_` variables and the `bootcmd`
  that runs them before the human's own boot command, and is restored at
  the session's end. `env default`, `env erase`, any flash, MTD, or
  firmware write, and U-Boot's `reset` and `boot` are never typed.
- Every reset is the opted-in `k3ctl` client's or the human's.
- Every line typed at U-Boot is one of the console tool's fixed templates,
  typed into the operator's picocom session and recorded; the human is
  present at the environment's install and restore and at any recovery.
- The environment's full texts stay private; the repository holds their
  SHA-256 values, the `be_` names and values, and the verdicts.

### What the human does

- **Creates the partition, once**, on the board's Fedora with `sudo`, with
  `mvp/tools/k3-make-partition.sh`. The human names the btrfs partition to
  shrink (there is no default: its `/dev/disk/by-id/` path, its
  filesystem's UUID, and its label). The dry run, the default, checks every
  precondition and prints the geometry, every command `--apply` would run,
  and the exact `--ack` string; `--apply`, with the disk's model, serial,
  and size, a backup directory, and that string, backs up the partition
  table, shrinks the filesystem and then the partition, and makes the ext4
  partition with the reference partition's features, printing its number,
  the session's `be_part`. It rolls nothing back: a failure prints the
  state, the backups, and the restore command. No automation runs it; its
  self-test, on fake block tools, is part of `./mvp/mvp check`.
- **Confirms the board free** before any board command, and keeps other
  uses off it from the install to the restore.
- **Confirms the recorded `bootcmd`** at the install (`K3_ENV_CONFIRM`), and
  accepts any names whose values vary between resets (`K3_ENV_ACCEPT_V`).
- **Is present** at the install, the restore, and any recovery, and makes
  any reset the tools do not: without `K3_RESET=k3ctl` the tools ask for
  each reset and wait.
- **Writes the serial-log note** before `board-evidence`, and reviews the
  first board record before it is committed (the M5 plan, Q8).

### A session, in its order

```sh
export K3_SSH=<the board's ssh destination>
export K3_SERIAL_LOG=<the log the operator's picocom writes>
export K3_TMUX_SESSION=k3-console-1        # the operator's picocom session
export K3_RESET=k3ctl K3CTL=<the pinned k3ctl client> K3CTL_DEV=<its device>
export K3_RUN_ROOT=<absolute path of a new session directory>
./mvp/mvp k3-preflight K3_PREFLIGHT=before
./mvp/mvp k3-stage
./mvp/mvp k3-env record
./mvp/mvp k3-env install K3_ENV_CONFIRM=<12 hex digits>
./mvp/mvp k3-campaign
./mvp/mvp k3-env restore
./mvp/mvp k3-preflight K3_PREFLIGHT=after
$EDITOR "$K3_RUN_ROOT/serial-log-note.txt"   # by hand, from the picocom log
./mvp/mvp board-evidence
```

- **`k3-preflight`** reads over `ssh`, changing nothing: each hart's
  device-tree node, ISA extensions, and `/proc/cpuinfo` line; the topology;
  Fedora's log (SBI HSM detected, and the firmware's identity, which must
  be `SBI implementation ID=0x1 Version=0x10006`); every MVP extent
  against `/proc/iomem` and the FDT reservations
  (`mvp/tools/platform-probe.py`); the partition labelled `beryllium`, ext4
  and not mounted, with its number, size, and filesystem UUID, the UUID
  kept in the private store and its SHA-256 in the record; and
  `env_k3.txt`, which the BSP's U-Boot imports from the UFS at every boot,
  read read-only, which may set neither `bootcmd` nor a `be_` name. It
  records the `k3ctl` client's SHA-256 against its pin. It writes
  `$K3_RUN_ROOT/preflight-before/` or `preflight-after/` (without
  `K3_RUN_ROOT`, `build/mvp/k3-preflight/`); the board record sets the two
  side by side, and the plan requires them to agree.
- **`k3-stage`** stages the session's 14 images (`K3_STAGE` in
  `mvp/tools.mk`), each named `be-mvp-<scenario>[-<variant>]-<toolchain>.img`,
  with its size, SHA-256, MD5 (as the board's `md5sum` prints it), and
  CRC-32 (as QEMU's `crc32` prints it); the MD5s and the CRC-32s must each
  be pairwise distinct, because every board image of one tree has the
  same size. On the board it finds the partition by its UUID (the one the
  preflight stored in the private store, or `K3_PARTITION_UUID`), checks
  its label and type, mounts it (`nosymfollow` where the kernel accepts
  it, recorded either way), stops if the filesystem holds anything but
  regular files (a symbolic link among them), removes other
  `be-mvp-*.img` files, copies the images and the lists with
  `--remove-destination`, syncs, checks them, and checks them again on a
  read-only mount. Its record is `$K3_RUN_ROOT/stage/staging.txt` (the
  UUID's SHA-256, never the UUID), with `SHA256SUMS`, `MD5SUMS`, and
  `CRC32SUMS`.
- **`k3-env record`** shuts Fedora down cleanly over `ssh` (`systemctl
  reboot`, which this board halts at `reboot: Restarting system` until its
  reset line is pulsed; a `systemctl poweroff` powers the board off, and
  neither a reset pulse nor the dongle's power line, at any duration,
  boots it again, as the characterization of 2026-10-30 and the test of
  2026-10-31 found: only a power cycle by hand does), then takes two
  environment records at consecutive fresh prompts: a reset, `s` at
  `Autoboot in` (this BSP's U-Boot stops its autoboot only on `s`), and
  `printenv` as the first command. V, the set of names whose values differ
  between the two, must be empty unless `K3_ENV_ACCEPT_V` names exactly its
  names. Record 1 must hold no `bootcount`, `upgrade_available`,
  `altbootcmd`, or `bootlimit`, no `preboot` that boots, a `bootdelay`
  above 0, and a `bootcmd` without `'`, a newline, or a non-printable
  byte; and the preflight before must have passed.
- **`k3-env install`**, with the human present, sets at a fresh prompt
  `be_orig_bootcmd` from `bootcmd`, then `be_part`, `be_image` (the first
  group's), `be_ld`, `be_go`, and `be_boot`, then the new `bootcmd`:

  ```text
  bootcmd         = run be_boot; run be_orig_bootcmd
  be_boot         = nvme scan; if run be_ld; then run be_go; fi
  be_ld           = load nvme 0:${be_part} 0x140000000 /${be_image} && md5sum 0x140000000 ${filesize}
  be_go           = booti 0x140000000 - ${fdtcontroladdr}
  be_orig_bootcmd = the human's bootcmd, byte for byte
  ```

  `printenv` must then be record 1 plus exactly those lines, with
  `be_orig_bootcmd` record 1's `bootcmd` byte for byte, before `saveenv`.
  An image that cannot be loaded falls through to the human's boot
  command, which boots Fedora. `K3_ENV_CONFIRM` is required: the first 12
  hexadecimal digits of the recorded `bootcmd`'s SHA-256, by which the
  human confirms that it is their normal default with no one-shot boot
  pending.
- **`k3-campaign`** makes the session's 25 runs in 19 image groups, in the
  plan's order (`K3_PLAN` in `mvp/tools.mk`; `make -C mvp print-k3-plan`
  prints it): the four GCC probe images once each; each scenario three
  times with GCC and once with Clang; the six board negatives once each
  with GCC (`payload`; `reader-write` and `no-inject`;
  `wrong-measurement`, `no-grant-check`, and `self-report-flip`); and the
  three GCC shell images once each with their scripted session typed by
  the console tool under the board policy's item 8 (a group's ninth
  field names the session its expectation names by SHA-256; the whole
  campaign is refused before any board command unless
  `K3_GUEST_TYPING=human-authorized` is set, and a banner during a
  session is the run's stop). Release candidate 3's campaign made the
  first 20 of these, in 14 groups, with the same names and order. It selects
  each group at a fresh prompt unless the install or the last select chose
  it (`setenv be_image`, `printenv be_image`, the check that only
  `be_image` changed, and `saveenv`: one `saveenv` per group), then makes
  the group's runs, each from its own reset and unattended: the autoboot
  runs `bootcmd`, `be_ld` loads the image and prints its size and MD5,
  and `booti` moves it to `L` (`0x1_0800_0000`) and enters the shim. A
  run's capture is the serial log's byte range from just before its reset
  to hart 0's terminal line (`BE_MVP:14 SHUTDOWN`, `BE_MVP:FAIL`, or
  `BE_K3_B3: FAIL`) and a short tail, judged by the capture checker in
  `uboot` mode against the image, its expectation, its authority report,
  and, for `anchor`, the measured domain's kernel and DTB as built. The
  campaign refuses to start without a passing install, stops at the first
  run that does not pass as declared, and never restores. A run that
  enters the shim on a domain hart is a stop, never a repeat. A stopped
  session is resumed in the same `K3_RUN_ROOT` with `K3_CAMPAIGN_SKIP=N`,
  which skips the first N groups (those whose runs the record already
  holds) and selects the next at a fresh prompt; the record then holds
  the plan's runs once each, and the stop stays in its `env/` file.
- **`k3-env restore`**, with the human present, sets `bootcmd` back from
  `be_orig_bootcmd` at a fresh prompt and deletes each `be_` variable with
  a bare `setenv`; `printenv` must then equal record 1 but the names in V
  before `saveenv`, and so must the record at the next fresh prompt; then
  Fedora autoboots and must answer `ssh`.
- **`board-evidence`** writes the session's board record under
  `mvp/results/`, named for `$K3_RUN_ROOT` (section 7); it refuses to run
  without the hand-written `serial-log-note.txt`.
- **`k3-probe`** runs the four probe groups alone, inside a session.
  **`k3-characterize`** is the characterization (M5-6a), attended, in a
  session of its own and with no `saveenv`: at a fresh prompt `version`,
  `help`, `env info`, `bdinfo`, `nvme scan`, `fsuuid` and `ls` of the
  partition, and the control device tree's `/reserved-memory`, each
  address range checked against the MVP extents; two records and V; the
  copy test (`setenv be_t "${bootcmd}"` and `printenv be_t`, in RAM, which
  must print record 1's `bootcmd` exactly); then the `be_` lines in RAM,
  `run be_ld`, and `run be_go`: one typed boot of `probe-platform`, judged
  in `uboot` mode.

For the board commands the wrapper also passes the board tools' own
settings from the environment, which its help lists (among them
`K3_SSH_OPTIONS`, `K3_SUDO`, `K3_ENV_STORE`, and the console's timings);
no makefile assigns them.

### The console tool

`mvp/tools/k3-console.sh` is the only path from automation to the U-Boot
prompt and the only tool that resets the board. It checks that the tmux
session `K3_TMUX_SESSION` exists and finds picocom's pane in it: of the
session's panes, in all its windows, exactly one must run picocom with
`K3_SERIAL_LOG` open, and every key goes to that pane by its tmux pane ID,
so the session may hold other windows, any of them the active one. No such
pane, or more than one, stops the tool before anything is typed. tmux's
`session:window` form (`k3-console-1:0`) names the same session. The tool
never sends picocom's escape key, and the human does not type while it
runs.

- **Templates, not commands.** It types only the lines its header lists,
  whole, each parameter (a partition number, a staged image's name, a
  `be_` name) checked against a fixed pattern: `printenv`, `printenv` of
  one name, the `be_` lines with their fixed texts, `bootcmd`'s install
  and restore lines, a bare `setenv` of a `be_` name, `saveenv`, and the
  characterization's set. Any other line is refused and nothing is typed
  (the M5 plan's stop condition 5). `s` is sent only at `Autoboot in`,
  after any tmux pane mode is cancelled (a scrolled pane takes
  `send-keys` as navigation), and once more after `K3_STOP_RETRY_SECONDS`
  (0.5) if no prompt has appeared (a prompt that has begun, its `=` alone
  in the log, is awaited), inside the 3 s window; a stray second `s` at
  the prompt is caught by the next line's echo check. No other
  key is sent but Enter, and Ctrl-C after an echo that differs.
- **Typing, each echo checked.** A line goes out with `tmux send-keys -l` in
  pieces of at most 60 characters, `K3_TYPE_DELAY` seconds apart; after
  each piece the log, with the BSP's `[ nnn.nnn] ` stamps and carriage
  returns removed, must echo exactly what was sent so far, and Enter
  follows only when the whole line's echo is exact. An echo that differs
  gets Ctrl-C and one more try; a second mismatch stops the session (stop
  condition 12). That is how the plan's rule of at most 60 characters a
  line is kept for the `be_ld` line, which is 95 (`mvp/README.md`, open
  item 72).
- **`saveenv`** is typed only at a fresh prompt (a reset, `s`, then only
  `printenv` and the session's `setenv` lines), and its output must end in
  `OK`.
- **The keystroke log**, `$K3_RUN_ROOT/keys.log`, holds every key, echo,
  prompt, and reset with its time; a command's output goes to a file of
  its own (mode 0600), and the log keeps only its size and SHA-256.
- **Resets.** With `K3_RESET=k3ctl`: the client `K3CTL`, whose SHA-256 must
  equal `mvp/tools/k3ctl.sha256`, on the dongle `K3CTL_DEV`, `status`
  clean, the log read again, `reset` once, `status` clean again, and
  nothing else; otherwise
  it asks the human and waits. It opens the dongle's port only when the
  log shows an idle prompt after a completed command (never during a
  `saveenv`), hart 0's terminal line and then quiet, Fedora shut down
  cleanly (`reboot: Restarting system` and then quiet), or, after a run's
  own timeout, `Starting kernel ...` with no later U-Boot or Fedora line
  (an MVP hang; the log is read with the lines' stamps, so that a Fedora
  that has printed only its kernel's lines is Fedora's). The log is read
  twice, before the dongle's `status` and again after it, just before the
  pulse: the second reading runs the banners' audit again, and the rule's
  reason must be the same both times (the reset record's `reason_again=`),
  or no reset is made. With the human's reset, the press follows the one
  reading at the human's pace. A new boot is an SPL banner, then a U-Boot
  banner, within `K3_BOOT_SECONDS` of the reset; every
  banner of the session must map to a recorded reset
  (`$K3_RUN_ROOT/resets.tsv`), or the session stops (stop condition 12). A
  missed `s` boots what `bootcmd` says: it is recorded as an unplanned
  boot, counts as no run, and is tried once more; a second miss stops the
  session.

### The restore rule and attribution, in brief

An environment record is the output of `printenv`, the first command at a
fresh prompt, normalized: carriage returns and each line's stamp removed,
and the variable lines kept (this BSP prints no `Environment size` trailer;
`mvp/README.md`, open item 79). The two records before the install give
V. The install's `printenv` must be record
1 plus exactly the declared lines, each select's its predecessor with only
`be_image` changed, and the restore's, like the record at the next fresh
prompt, record 1 but the names in V. What is compared is what U-Boot
prints, not the bytes stored in the NOR (the
[required limit](claim.md#required-limit)). The full texts stay outside
the repository and `build/`, in `K3_ENV_STORE` (by default
`~/.local/state/beryllium/k3-env/`, directories mode 0700 and files mode
0600); `$K3_RUN_ROOT/env/` keeps their SHA-256 values, the `be_` names and
values, V, and each check's verdict.

A run is its image's only if all five hold: the session's selected
`be_image` is the image's staged name; the staged SHA-256 is the image's;
the capture's `N bytes read` is the image's size; its digest line (`md5
... ==> D` on the board) is the image's; and the capture checker's verdict is the declared one,
a negative passing by failing as declared. Each capture holds one SPL
banner, one U-Boot banner, one `Starting kernel ...`, and one terminal
line.

**Recovery** is done with the human present: an MVP hang gets a reset under
the port-open rule and `s`, which leaves the board at a fresh prompt; an
image that cannot be loaded falls through to Fedora; and when U-Boot
reports a bad environment CRC the session stops at the prompt, and the
variables that differ are set again from the private record, one short
line each, before `saveenv`. `env default` is never used.

### What a board run shows

A diagnostic board run is bring-up evidence for one board, its one reported
firmware identity, and one U-Boot build as its banner reports it; it is not
hardware validation, and [claim.md](claim.md) states the limit in full.
The retained board records are those of M0 to M2 and release candidate 1,
every run in them launched by Linux kexec from the board's running Fedora
before the board policy above, so history; and those of release candidates
2 and 3, every run in them a boot from system reset under the board
policy:

| Record | Milestone | Runs (`summary.md`, `mvp/runs.tsv`) | Resets |
| --- | --- | --- | --- |
| `mvp/results/20261025-com260/` | M0 | the three GCC probe images; three GCC and one Clang `two-guests` runs; GCC `payload` | by a human |
| `mvp/results/20261027-com260-m1b/` | M1 | three GCC and one Clang `te-poc` runs; GCC `reader-write` and `no-inject` | `k3ctl`, one per run |
| `mvp/results/20261028-com260-m2a/` | M2 | three GCC and one Clang `anchor` runs; GCC `wrong-measurement` and `no-grant-check` | `k3ctl`, one per run, and one more `k3ctl` reset made by hand on the responsible human's direction, which the record's serial-log note describes |
| `mvp/results/20261029-com260-rc/` | M4, release candidate 1 | three GCC and one Clang `two-guests` and `te-poc` runs each; GCC `payload`, `reader-write`, and `no-inject` | `k3ctl`, one per run, and one `k3ctl` reset made before the campaign, which the record's serial-log note describes |
| `mvp/results/20261030-com260-rc2/` | M5, release candidate 2 | twenty runs from system reset in fourteen image groups: three GCC and one Clang `two-guests`, `te-poc`, and `anchor` runs each, and the GCC negatives `payload`, `reader-write`, `no-inject`, `wrong-measurement`, and `no-grant-check`; the environment's install and restore records | `k3ctl`, one per boot, each run's own; none by hand |
| `mvp/results/20261031-com260-rc3/` | M6, release candidate 3 | the same twenty runs at release candidate 3's images, every count equal to release candidate 2's; the environment restored byte for byte | `k3ctl`, one per boot; none by hand |

Every run in the six records has the capture checker's verdict `PASS`,
each negative by failing as declared. The [claim ledger](claim-ledger.md)
maps them to the claims they support and marks the kexec campaigns' own
rows historical.

## 5. Write a scenario

A scenario is data that the build turns into one monitor and boot image per
toolchain. There is no run-time selection: no monitor reads a scenario file,
and the harness knows a scenario only through lists in its makefiles and
tools that name it. Creating `mvp/scenarios/<name>/policy.te` and
`mvp/scenarios/<name>/scenario.json` therefore adds nothing by itself: no
image, QEMU run, board command, or bundle picks up the new directory. The MVP
1.0 release candidate ships exactly the three scenarios of section 1. This
section shows what is data, on `te-poc`, and then lists the source changes a
new scenario needs.

### The data

`mvp/scenarios/<name>/` holds:

- **`policy.te`** (`te-poc` and `anchor`): the policy in security model v1's
  notation (Part 2), in the Type Enforcement family. `type` and `class`
  declarations come first, then rules of the form
  `allow <source> <target> : <class> { <permissions> };`, and `#` starts a
  comment. The classes are v1's:
  `memory { read write execute map }`, `channel { send receive }`,
  `domain { enter switch_to terminate pause }`, and `manifest { read }`.
  Whatever no rule allows is denied. The policy's identity is the SHA-256 of
  the file's bytes, comments included. `te-poc`'s rules are Instance 2's:

  ```text
  allow writer_t writer_mem_t : memory { read write execute map };
  allow writer_t shared_wr_t  : memory { read write map };
  allow writer_t shared_wr_t  : channel { send };

  allow reader_t reader_mem_t : memory { read write execute map };
  allow reader_t shared_wr_t  : memory { read map };
  allow reader_t shared_wr_t  : channel { receive };
  ```

- **`scenario.json`**: the configuration and its expected outcome, in one of
  three schemas, each of which refuses a field it does not define.
  `be-mvp-scenario-v1` (`two-guests`) holds the platform (harts, the control
  hart, the timebase), the ring sizes, the limits, the two domains (each
  one's hart, VMID, root, block, window, kernel, DTB, bootargs, and program),
  the expectation (each domain's lines, the rejected substrings, the
  counters, the exit classes, and the concurrency floors), the variants, and
  the probes. `be-mvp-scenario-v2` (`te-poc`) adds the policy file, the
  labeling (a type for every subject and object), the need sets, the
  manifest's objects and channels with each endpoint's rights, the
  accepted-exit set, each domain's role and denied accesses, each window's
  rights, and the expected denials and report. `be-mvp-scenario-v3`
  (`anchor`) has pages in place of the channel and adds the management
  grants, the secret, and the measurement's inputs, with the expected
  management calls and requests.
- **`negatives/`**: the build-time negatives (`be-mvp-policy-negative-v1`).
  Each names one change (a `.te` file appended to the policy, a list of
  edits, or one channel's rights) and the exact failure it must produce: the
  analyses that fail, the grants left with no source rule, and the
  undeclared flows.

The data is checked, not free. `mvp/tools/gen-scenario.py` refuses a value
that `mvp/src/mvp-layout.h` or the DT tool does not match: a scenario has
exactly two domains; the control hart is 0; each domain's hart must exist and
differ from the control hart and from the other domain's; the windows,
roots, VMIDs, blocks, rings, and limits are the layout's; a v2 scenario has at
most the one channel page, at GPA `0x84000000` and HPA `0x118000000`, and a
v3 scenario at most three pages from there; the accepted-exit set is M0's
exit classes plus `denial` (v2) or `denial` and `mgmt` (v3); and each
domain's `bootargs` must equal what `mvp/tools/gen-dts.py` renders for its
role, which the pinned DTBs carry. The policy check refuses a domain
permission other than `pause` and `terminate` (A7). A new role or a new
denied access is therefore a source change as well (below).

### The data path, end to end, on `te-poc`

1. `mvp/tools/policy-check.py` parses `policy.te` and runs A1 to A8 over the
   policy, the labeling, the need sets, and the manifest, after checking the
   manifest's extents against `mvp/src/mvp-layout.h`. It writes the
   authority report (section 6) and fails, saying why, if any analysis
   fails, any grant has no source rule, or any flow is undeclared.
2. `mvp/tools/gen-scenario.py` runs that check first and writes nothing
   unless it passes. It then writes into `build/mvp/gen/te-poc/`:
   `mvp-scenario.h`, the build header (the binding, the sealed channel
   record, the accepted denial entry, and the configuration identity);
   `expect/te-poc.json`, `expect/reader-write.json`, and
   `expect/no-inject.json`, one expectation file per image;
   `expect/SCENARIO.txt`, which binds the scenario, the policy, and the
   report by SHA-256; and `authority-report.json`.
3. `mvp/Makefile` compiles the `te-poc` monitor with that header and links
   its boot image with the `te-poc` DTBs, which `mvp/tools/gen-dts.py`
   renders with each domain's role arguments and `mvp/guest/pins.txt` pins.
4. The image checker compares the linked channel record and configuration
   identity with the report, and the capture checker judges every `te-poc`
   run against `expect/te-poc.json` and the report (section 3).
5. The evidence bundle keeps the scenario, the policy, the report, and the
   expectations (section 7).

Steps 1 and 2 run on the workstation, offline. The monitor never reads the
policy, a type, or a label: it builds each root from the sealed records in
its header and refuses at boot any root that differs from them.
`mvp/Makefile`'s `scenario` target, which the wrapper does not expose, runs
step 2 for the one scenario `MVP_SCENARIO_NAME` names (default `two-guests`)
and builds no image.

### The worked denial: `undeclared-flow`

`mvp/scenarios/te-poc/negatives/undeclared-flow.te` holds one rule, which the
policy check appends to `te-poc`'s policy, leaving the manifest unchanged:

```text
allow reader_t shared_wr_t : memory { write };
```

`undeclared-flow.json` beside it declares the exact failure: A4, A5, and A6
fail, and every other analysis passes. `./mvp/mvp check` runs the negative in
its `policy-negatives` stage, which passes only if the check fails exactly as
declared and the generator writes nothing. The recorded output
(`build/mvp/records/policy/undeclared-flow.txt`, kept in the bundle's
`records/policy/`):

```text
BE_MVP_POLICY: FAIL A4: allow reader_t shared_wr_t : memory { write }; grants write outside its need set
BE_MVP_POLICY: FAIL A5: shared_wr_t is shared writable storage with 2 writers (reader_t, writer_t) and no revocation path; a static instance admits one (V3)
BE_MVP_POLICY: FAIL A6: F+ holds reader_t -> reader_t outside D+, an undeclared flow; F+ holds reader_t -> writer_t outside D+, an undeclared flow through shared_wr_t; F+ holds writer_t -> writer_t outside D+, an undeclared flow
BE_MVP_POLICY_NEGATIVE: PASS name=undeclared-flow fails=A4,A5,A6 source_none=0 undeclared=0
```

A4 fails because the new rule grants `write` outside the reader's need set;
A5 because the shared page's type then has two writers and no revocation
path; and A6 because the flow relation then holds `reader_t -> writer_t`,
which no declared channel covers. The generator prints the same findings
after `BE_MVP_SCENARIO: FAIL the policy check fails, so no header:`
(`undeclared-flow-gen.txt`) and writes no header, so no image of that
configuration can be built. The other three build-time negatives work the
same way: `te-poc`'s `grant-without-rule` widens the reader's rights in the
manifest to `read write` against the unchanged policy, and A8 alone fails,
with one grant whose source is `none` and one flow declared `no`; `anchor`'s
`grant-without-rule` removes the policy's `domain` rule, and A8 alone fails;
and `anchor`'s `secret-flow` lets the host read the secret page, and A3 alone
fails.

### The source changes a new scenario needs

Each list below names `two-guests`, `te-poc`, or `anchor`, or their variants
and files, explicitly. A new scenario exists to the harness only once every
list that applies to it names it; the release candidate changes none of
them.

| File | Lists that name scenarios, variants, or their files | What they drive |
| --- | --- | --- |
| `mvp/Makefile` | `MVP_SCENARIOS`, from which `MVP_SCENARIO_GEN_<s>` and `MVP_SCENARIO_POLICY_<s>` are derived; each scenario's own variables, as `te-poc`'s `TE_POC_GEN`, `TE_POC_SCENARIO_H`, `TE_POC_EXPECT`, `TE_POC_EXPECT_DIR`, `TE_POC_REPORT`, `TE_POC_FLAGS`, `TE_POC_DIR_<toolchain>`, and `TE_POC_CHECK_ARGS`, and `anchor`'s `ANCHOR_*` counterparts; `TE_POC_VARIANTS`, `ANCHOR_VARIANTS`, and `ANCHOR_IMAGE_VARIANTS`, with `TE_POC_VARIANT_OBJECTS_<v>` and `ANCHOR_VARIANT_OBJECTS_<v>`; `MVP_SCENARIO_INPUTS_anchor` and `MVP_SCENARIO_ARGS_anchor` (a measured domain's inputs); `HOST_ARGS_payload` (the DTBs the payload host test stages); `MVP_POLICY_NEGATIVES` and `ANCHOR_POLICY_NEGATIVES`; and the `image`, `image-check`, `variants`, `budgets`, and `policy-negatives` targets, which name each scenario's images and arguments | each scenario's header and expectations, its images and variants, the image checks, the budgets, the payload host test, and the build-time negatives |
| `mvp/tools.mk` | `MVP_EXPECT_STAMP`, `TE_POC_EXPECT_STAMP`, and `ANCHOR_EXPECT_STAMP`; `MEASURED_INPUTS` and `MEASURED_ARGS`; `K3_SCENARIOS` and `K3_VARIANTS_<s>`; the board selectors `k3_image`, `k3_flat`, `k3_expect`, `k3_report`, and `k3_variant_scenario`, from which a board session's image groups (`K3_SCENARIO_GROUPS`, `K3_NEGATIVE_GROUPS`, and so `K3_PLAN`) and its staged images (`K3_STAGE`) are derived; and the `capture-check`, `run-tool-check`, `qemu-test`, `uboot-rehearsal`, `k3-stage`, `k3-campaign`, and `board-evidence` targets | the capture checker's self-test, the board tools' dry run, the QEMU suite's and the U-Boot rehearsal's prerequisites, a board session's images and runs, and the board record |
| `mvp/tests/run-qemu.sh` | `scenarios`, `variants`, `te_poc_machines`, `te_poc_variants`, and `anchor_variants`, and one loop per scenario with its expectation directory and report | the QEMU suite's runs |
| `mvp/tests/uboot-rehearsal.sh`, `mvp/Makefile` | the rehearsal's case table, one row per scenario and toolchain with its expectation and report; `MVP_QEMU_IMAGE_DIRS`, the scenario images given QEMU-only copies | the U-Boot rehearsal's cases |
| `mvp/tools/evidence.py` | `SCENARIO_IMAGES`, read by `scenarios()` and `image_manifest()`; `REHEARSAL_CASES`, `ELF_FORM`, and `BOOT_IMAGE_FORM`; `POLICY_RECORDS` and `BOARD_POLICY_RECORDS`; and the `policy_check` lines `development()` writes | the evidence bundle and the board record |
| `mvp/tools/gen-dts.py`, `mvp/guest.mk`, `mvp/guest/pins.txt` | `VARIANTS`, `DTBS`, `TE_POC_ROLES`, and `ANCHOR_ROLES`; the per-scenario DTB variables such as `MVP_GUEST_DTB_G0_TE_POC`, and `MVP_GUEST_DTBS`; each DTB's pin | each domain's DTB and the bootargs the generator compares with `scenario.json` |
| `mvp/guest/mvp-guest-id.h`, `mvp/guest/mvp-init.c` | the roles the init parses (`MVP_ROLE_*`) and runs: `writer`, `reader`, `host`, and `prot` | what each guest does |
| `mvp/tests/check-image.py`, `mvp/tools/platform-record.py` | `SCENARIO_DTB_VARIANTS`, `PINNED_SCENARIO_DTBS`, `TE_POC_VARIANTS`, and `ANCHOR_VARIANTS`; the platform record's per-scenario sections | the image checker's scenario profiles; a board record's platform record |

The model tree is fixed to the accepted instances in the same way, which
matters for comparing a new policy's verdicts with the Rocq oracle.
`model/tools/gen-policy-fixtures.mjs` reads exactly the instances its
`SOURCES` names: Instance 1 from `model/fixtures/instance-1/`, Instance 2 from
`mvp/scenarios/te-poc/`, and Instance 3 from `mvp/scenarios/anchor/`, with
the seeded mutation set `model/fixtures/mutations.json`. `model/Makefile`
lists the same files as `POLICY_INPUTS`; `model/tests/differential.sh`
requires the generated instances to be exactly `instance1`, `instance2`,
`instance3`, and `instance1_m02` (Model 0.2's projection of Instance 1), with
the mutation list; and the proofs under `model/proof/`, the model's unit
tests, and its report checks name the instances too. Adding an instance is
therefore a source change in the model tree, followed by `./be model-check`,
which runs the generator, the proofs, and the differential check.

Since M17, Model 0.3's gate names the scenarios too (section 13):
`model/tools/gen-model03-instances.py` takes `two-guests`, `te-poc`,
`anchor`, and `io-service`, and the cases' generator takes its list;
`model/tools/gen-model03-names.mjs` takes `te-poc` and `anchor`; and
`model/proof/Model03Facts.v`, `Model03Stage1.v`, and `Model03Policy.v`
state facts of those instances by name. A new scenario is an instance
of Model 0.3 only once they name it.

After a source change, the gates are the ordinary ones: `./mvp/mvp check`,
`./mvp/mvp uboot-rehearsal`, and `./mvp/mvp evaluate` (section 8), and
`make -C mvp kernel-repro` when the guest inputs change; and `./be
model-check` when `mvp/src/`, a scenario's file, `mvp/tools/policy-check.py`,
or the port's rules change, since the model's gates read them.

## 6. Read the authority report

`mvp/tools/policy-check.py` writes the authority report, schema
`be-mvp-authority-report-v2` (M7 added the `configuration` section; the
identities are v1's): JSON with sorted keys and no time or path, so
the same inputs give the same bytes (a deterministic report). It is
`build/mvp/gen/te-poc/authority-report.json` and
`build/mvp/gen/anchor/authority-report.json`; the `policy-negatives` stage
writes it again as `build/mvp/records/policy/te-poc.json` and `anchor.json`
and requires each to equal the generator's byte for byte. A bundle keeps it
under `scenario/te-poc/`, `scenario/anchor/`, and `records/policy/`, and a
board record under `mvp/policy/` (for example
`mvp/results/20261028-com260-m2a/mvp/policy/anchor.json`). Its fields follow
the schema in security model v1's Part 4, with additions:

| Field | Contents |
| --- | --- |
| `schema`, `scenario` | The report's schema and the scenario's name |
| `identity` | `manifest_identity`, the SHA-256 of the manifest's canonical JSON (`te-poc`: its domains, objects, and channels; `anchor`: its domains, grants, measured domain and measurement inputs, objects, pages, and secret); `policy_identity`, the SHA-256 of `policy.te`; `labeling_identity`, the SHA-256 of the labeling's canonical JSON; and `configuration_identity`, the SHA-256 of those three hex digests concatenated in that order |
| `policy` | The parsed policy: its types, its classes with their permissions, and its rules, each with its text |
| `labeling` | The scenario's labeling, as given |
| `subjects` | Each domain, with its type and domain index |
| `objects` | Each labeled object, with its class, type, and extent (base and size) |
| `configuration` (M7) | Per domain, the configuration facts outside the policy: `console_input`, whether the sealed configuration lets the domain receive typed console bytes. A configuration fact, not a grant: it names no object and no right, the policy has no console class, and the manifest identity does not cover it (U-14) |
| `grants` | One per subject, object, and class that the manifest grants: the permissions; `source`, the text of the rule that allows them, or `none`; and, for memory, `derived`: the GPA, the size, and the leaf flags the monitor must build (`map` gives V, U, and A, `0x51`; `read` gives R, `0x02`; `write` gives W and D, `0x84`; `execute` gives X, `0x08`) |
| `flows` | Each case of one subject writing an object that another reads, `declared: yes` when a channel names that direction |
| `checks` | A1 to A8, each `pass`, `fail`, or `not-run` (after an A1 failure), with its detail |
| `measurement`, `measurement_hex` | Before M9, `anchor` only: the expected measurement with its four inputs. Since M9 the report holds no measurement; the scenario's `measurement` field names the measured domain inside the manifest identity, and each image's expected records and launch registers are in its expectation's `log` section and its linked log constants (the section [The measurement log](#the-measurement-log-06-launch-19-and-20-m9)) |

A report with a grant whose source is `none`, a flow declared `no`, or a
check other than `pass` describes a configuration that must not be sealed:
the checker exits 1, and the generator writes no header. In `te-poc`'s
report, the reader's grant on the channel page reads, compacted:

```json
{"class": "memory", "derived": {"flags": "0x53", "gpa": "0x84000000", "size": "0x1000"},
 "object": "shared_page", "permissions": ["map", "read"],
 "source": "allow reader_t shared_wr_t : memory { read map };", "subject": "G1"}
```

Its flags, `0x53`, are the low byte of the reader's leaf that
`CHANNEL_CHECKED` prints, `reader_pte=0x46000053`; the writer's grant has
`0xd7`, and the line prints `writer_pte=0x460000d7`.

### What A1 to A8 decide

Security model v1 defines the analyses in its Part 3; the checker implements
them as follows.

- **A1, well-formedness.** Every type and class a rule uses is declared,
  every permission belongs to its class, every permission set is nonempty,
  and the labeling gives exactly one declared type to every subject and
  object. A failure rejects the policy or the labeling, and nothing
  downstream is evaluated.
- **A2, unreachable authority.** Every rule's source type labels some
  subject, and its target type labels some object of its class; a rule that
  grants nothing in the configuration is dead policy.
- **A3, contradictory authority.** The policy against the invariants: no
  domain type holds a permission on monitor memory (I2) or `map` on another
  domain's private type (I1); every `channel` rule has its storage, a
  `memory` rule on the same target for the same source, and all shared
  storage has its channel rules; and in `anchor` the `domain` rule names
  another domain's type.
- **A4, over-broad authority.** Each rule's permissions are within the need
  set declared for its source, target, and class, and every such triple has
  a need set.
- **A5, non-revocable authority.** Shared writable storage needs a
  revocation path. The static instances have none and pass with one writer
  per shared page, reported as "static, not revocable, single writer", which
  security model v1 permits for a static configuration; two writers fail.
- **A6, information flow modulo the declared channels.** The flow relation F
  (one subject type can write an object type that another can read) and the
  declared channel relation D (`send` and `receive` on the same target type)
  must have equal transitive closures: every flow, direct or transitive, is
  a declared channel, and every declared channel has storage.
- **A7, authority non-amplification.** Defined for delegation by a
  management subject; with no delegation it is vacuous, and the checker
  records it as vacuous after checking that no domain holds a domain
  permission other than `pause` and `terminate`.
- **A8, manifest conformance.** Every right the manifest grants (each window,
  page, and channel endpoint, and in `anchor` the management grant) is
  allowed by a rule under the labeling (`map` for presence in a root; `read`,
  `write`, and `execute` for the leaf rights; `send` or `receive` for a
  channel endpoint; `pause` and `terminate` for the grant), and the manifest
  grants no more than its rule allows. Under Revision 1's reading, the hart
  binding and the other structural bindings are mechanism metadata outside
  A8.

### How the report binds to the sealed configuration

The configuration identity names one combination of manifest, policy, and
labeling, and, since M6, the report's `identity.core_identity` names the
MVP core profile the image links: the inventory and proposal
`tools/gen-scenario.py` writes into the image (`build/mvp/gen/<s>/mvp-config.c`)
from the layout and the report's grants, which the generator requires to
agree with the report exactly, and which hart 0 validates, seals, and
derives at boot before printing it in `BE_MVP:00 CONFIG_SEALED … identity=`. `expect/SCENARIO.txt` records the report's SHA-256 with it, and the
generator writes it into the build header with the sealed records (the
channel record, or the pages, the grants, and the secret) and, since M9,
the image's log constants (its expected launch registers and record
count). The scenario's monitor links them; the image checker compares
the linked records and identity with the report; and at boot hart 0 prints
the identity in `BE_MVP:03 CHANNEL_CHECKED … config=` (`te-poc`) or in each
`BE_MVP:03 PAGE_CHECKED … config=` line (`anchor`), beside the leaves it
built. The capture checker requires the report it is given to have the
SHA-256 the expectation names, and the printed identity and leaves to be the
report's. Before M9, in `anchor` the identity was also the last input of
the measurement, `BE_MVP:06 MEASURED … sha256=`, hart 0's SHA-256 over the
protected domain's kernel and DTB as placed, the secret page, and the
configuration identity, computed in advance into the report's
`measurement_hex`; since M9 the configuration identity is one of the log's
build-recorded records, and each object is measured as placed into its own
record (the section
[The measurement log](#the-measurement-log-06-launch-19-and-20-m9)). The
configuration identity is a name for the configuration, used for reporting
and comparison.

### What the checker is not

`mvp/tools/policy-check.py` is one computation of A1 to A8. M3's
differential check (`model/tests/differential.sh`, which `./be model-check`
runs) computed the same verdicts three ways, by the Rocq oracle, by the
model's C checker, and by this checker, on Instances 2 and 3 and their
seeded mutations, and every verdict agreed, as the
[M3 evidence record](../../planning/mvp-m3-evidence.md) records:

```text
BE_MODEL_DIFFERENTIAL: PASS instances=4 mutations=91 three_way=73 two_way=22 comparisons=241
```

That is differential agreement on those inputs. This checker is not the
function the proof covers, and it checks the policy against the manifest,
not against anyone's intent.

## 7. Read an evidence bundle and a board record

### The development bundle

`./mvp/mvp check` writes the development bundle,
`build/mvp/evidence/check`, as one of its last stages. `./mvp/mvp
evidence` writes it again from the last check's records and refuses a
missing record, an unfinished QEMU suite, a QEMU attempt whose boot ELF
or reference has changed since it ran, or a missing reference or export,
and, where the build has `io-service`, a test suite or record that
section 12 says it refuses. It also refuses an attempt of a `remap` or a
`restart` run, or of either's test suite, whose judge's record is
missing or empty, does not end in that judge's verdict line
(`BE_MVP_REMAP:` with `PASS`, `FAIL`, or `UNMET`; `BE_MVP_RESTART:` with
`PASS`, `FAIL`, or `MARGIN` and its number of findings), or ends in
another word than the attempt's where the attempt was written `PASS`,
`UNMET`, or `MARGIN`; such a record beside an attempt of any other run;
and a counts' record (`io-service`'s since M15-4, `remap`'s since M16,
`restart`'s since M18) whose head is not this tree's inputs, a unit of
which names an attempt that did not pass, or which did not finish;
`remap`'s where its lines are not exactly those that the bundle derives
again from its runs; and, since M18-4, `restart`'s where the log
reference that an `n` line names is missing from the build, is not
that row's log reference, has not its pin beside it, or is not the file
whose SHA-256 the line gives (sections 12, 14, and 15). The bundle
holds:

| Path | Contents |
| --- | --- |
| `bundle.txt` | `schema`, `kind=development`, the source commit and tree state (`clean`, or `dirty changed=<n>`), the lock's and the closure's SHA-256, the lock check's status, one `scenario=` line per scenario with its SHA-256 (and, for `te-poc` and `anchor`, the report's and the policy's), the image count, the count of listed outputs that name the commit (`images_commit_named=`), the reference and export counts (`references=`, `log_exports=`), the capture checker's self-test and mutation lines, the policy check's lines, the QEMU totals, and the U-Boot rehearsal's lines: `rehearsal=` (its summary's last line, or `absent` or `stale`) and one `rehearsal_<case>=` line per case; where the build has `io-service` (M15-3f), its test suite's totals (`io_tests=`) and the twins' verdict (`io_test_twins=`), and since M15-4 its counts' last line (`io_counts=`); where it has `remap` (M16), its test suite's totals (`remap_tests=`) and its counts' last line (`remap_counts=`); where it has `restart` (M18), its test suite's totals with their `MARGIN` total (`restart_tests=`) and its counts' last line (`restart_counts=`), and among the QEMU totals the suite's `BE_MVP_QEMU_MARGIN` total; where it has `anchor`'s management test rows (the MVP README's item 191), their suite's totals (`anchor_tests=`) |
| `tool-record.txt`, `tool-lock.conf` | The lock check's output while bundling, and the lock |
| `scenario/` | `two-guests`' `scenario.json` and expectation files, and `scenario/te-poc/`, `scenario/anchor/`, and, where the build has them, `scenario/io-service/` (M15), `scenario/remap/` (M16), and `scenario/restart/` (M18), each with its `scenario.json`, `policy.te`, `authority-report.json`, and expectation files, each bound by SHA-256 to the generator's `SCENARIO.txt` |
| `images.sha256` | The image manifest: every image and guest input, by SHA-256 and path relative to `build/mvp/` |
| `records/` | The checks' outputs: the image checker on the images, variants, and probes with its mutation tests; the budgets; the platform probe's layout rule; the partition tool's self-test; the board tools' dry run; the capture checker's self-test and mutations; and `records/policy/`, the policy check on each scenario with its report, its self-test and mutations, and the build-time negatives; and `records/platform/`, the platform description's checks (M15-3a), where `check` made them. Where the build has `io-service` (M15-3f), the test images' check (`image-check-io-tests.txt`) and the twins' comparison (`io-test-twins.txt`). Where the build has `io-service`, also its own image check's record (`image-check-io-service.txt`) and, since M15-4, its counts' record (`io-counts.txt`). Where the build has `remap` (M16), its own image check's record (`image-check-remap.txt`), its test images' check (`image-check-remap-tests.txt`), and its counts' record (`remap-counts.txt`). Where it has `restart` (M18), the same three of its own (`image-check-restart.txt`, `image-check-restart-tests.txt`, and `restart-counts.txt`). Where it has `anchor`'s management test rows (item 191), their images' check (`image-check-anchor-tests.txt`). The QEMU-only image check's record and the rehearsal driver's self-test stay under `build/mvp/records/`; the bundle does not keep them |
| `qemu/` | Every QEMU attempt's capture, checker output, checker record, and oracle record, with `attempts.tsv` and `summary.txt`, and the log's export, `<stem>.log.json`, beside each checker record that has one (below), and each `remap` attempt's judge record, `<stem>.remap.txt` (M16), and each `restart` attempt's, `<stem>.restart.txt`, a `MARGIN` one's too (M18) |
| `qemu/io-tests/` | Where the build has `io-service` (M15-3f): its test runs (section 12), as `qemu/` holds its suite, `summary.txt`, `attempts.tsv`, and each attempt's capture, checker output, checker record, oracle record, boundary record, and judge's record (`<stem>.io.txt`), with a hooked image's hook record (`<stem>.breach.txt`) and its plan under `qemu/io-tests/breach/`; no disk image and no log export |
| `qemu/remap-tests/` | Where the build has `remap` (M16): its test runs (section 14), as `qemu/io-tests/` holds `io-service`'s, with each attempt's judge's record (`<stem>.remap.txt`), an `UNMET` one's too, and a hooked image's hook record and its plan under `qemu/remap-tests/breach/`; no log export |
| `qemu/restart-tests/` | Where the build has `restart` (M18): its test runs (section 15), likewise, with each attempt's judge's record (`<stem>.restart.txt`), a `MARGIN` one's too, and a hooked image's hook record and its plan under `qemu/restart-tests/breach/`; no log export |
| `qemu/anchor-tests/` | Where the build has `anchor`'s management test rows (item 191): their runs (section 15), likewise, with each attempt's judge's record (`<stem>.mgmt.txt`); no log export |
| `sessions/` | M7's typed sessions: `sessions.txt`, `sessions.tsv`, and each attempt's capture, checker output, checker record, oracle record, keys, nonce, session record, and waits, and its export, `log.json` (below), under `<toolchain>/<image>/attempt-<n>/` |
| `references/` | Every post-link reference manifest with its pin, `<toolchain>/<image>.json` and `.sha256`, as `build/mvp/references/` holds them |
| `restart-tests/references/gcc/` | Where the build has `restart` (M18-4): the log reference of each row that an `n` line of `records/restart-counts.txt` names, `<row>.json`, with its pin, `<row>.sha256`, as `build/mvp/restart-tests/references/gcc/` holds them, each the file whose SHA-256 the line's `reference_sha256=` gives; no other row's |
| `refusals.tsv` | For each QEMU run and U-Boot rehearsal case: the attempts, the refused attempts, the boot harts, and the final verdict |
| `costs.tsv` | The costs the capture checker derives from each passing run's tick fields, recorded only |
| `rehearsal/` | Each U-Boot rehearsal case made on the current board image and judged against the current reference: its `status.txt` and each attempt's `console.log`, `check.txt`, `result.json`, `oracle.json`, `session.txt`, `typed.txt`, and `log.json`; and `summary.txt` when every case was |
| `MANIFEST.sha256` | Every other file's SHA-256 |

Fourteen outputs under `k3/check/references/` name the commit that built
them. `tools/evidence.py --compare-bundles FIRST SECOND` compares two
bundles' lists output by output and sets those fourteen aside where the
bundles' commits differ; anything else that differs, or is missing from one
list, fails it. Compare only builds made at one path: an ELF file, and each
table that binds one, names the build's directory.

An attempt's export is required where its image's reference says the image
logs (every run class but `pre-measurement`) and the checker's verdict is
`PASS` or `STOP`, and is the one its `result.json` names by SHA-256; a
refused attempt, which the checker does not judge, and a `pre-measurement`
image (`payload`, `reader-write`, and their kin) have none. Each attempt
must have been judged against the reference the bundle keeps, or the
bundle is refused (a rehearsal case's is left out as stale).

For a fixed input set the bundle is byte-identical: files are sorted, there
are no time stamps, and the checkout's path and the home directory are
rewritten to `<repo>` and `<home>`, then an ssh target's `user@host` to
`<board-ssh>`, an IPv4 address to `<ip>`, a MAC address to `<mac>`, and a
`serial#` value to `<serial>`. No path read from a record is ever executed.
To check a bundle or a board record against its manifest:

```sh
python3 mvp/tools/evidence.py --verify mvp/results/20261028-com260-m2a
```

It prints each listed file that is missing or changed and each file the
manifest does not list, or, for that record:

```text
BE_MVP_EVIDENCE: PASS verify mvp/results/20261028-com260-m2a files=93
```

### A board record

`./mvp/mvp board-evidence` writes `mvp/results/<session>/`, named for the
session directory `K3_RUN_ROOT`, and never over an existing record. A tree
that holds cached bytecode under `mvp/` or `bringup/` makes no board record
(section 11). It keeps B0's retention of the session's runs and the
preflight before
(`bringup/k3-b0/tests/retain-results.py`, unchanged) with an `mvp/`
directory beside it. Each run's committed excerpt starts at U-Boot's
`Autoboot in` (the M5 plan, Q8), so it lacks the SPL and U-Boot banners the
`uboot` mode requires: the tool judges each run's whole capture again in
that mode, which must give the run's recorded verdict, and requires the
excerpt to be that capture's tail. It then adds the platform record and
writes `MANIFEST.sha256` last. A board session's record holds:

| Path | Contents |
| --- | --- |
| `summary.md` | One row per run: its UTC name, its boot named by its reset (`reset-<n>@<log offset>`), the board kernel (`?`: no Linux takes part), the loader (`uboot-autoboot-nvme`), the boot marker, the terminal (`shutdown-requested` for a run that ends in `BE_MVP:14`, `fail-marker` for a declared failure), the capture checker's exit status (`0` is `PASS`), and the shim line's hart, base, and FDT; then how many runs reproduced the boot marker, how many boots were distinct, and the SHA-256 of each image the board ran |
| `captures.txt` | Each raw serial capture's SHA-256, bytes, and lines; the raw captures are not in the repository |
| `<run>/` | Each run's `run.txt` (the image and its SHA-256, the expectation and report with theirs, the launcher, `be_image`, the staged image's SHA-256, size, and CRC-32, the reset and terminal times, the capture's byte range, the SPL and U-Boot banners, the attribution, and the outcome), `load.txt` (U-Boot's lines from `Autoboot in` to `Starting kernel ...`), `handoff-excerpt.log` (the capture from `Autoboot in` to its end), and the checker's `check.txt` and `result.json`, with its `log.json`, the log's export, by the development bundle's rule |
| `preflight.txt` | The preflight before the session |
| `mvp/` | `bundle.txt` (`kind=board`, `launcher=uboot-autoboot-nvme`, the session, the source commit and tree state, the lock, the scenarios, the policy checks, the staging and environment verdicts, the unplanned boots, and the counts of references, exports, runs, verdicts, attributions, and resets); `tool-record.txt`, `tool-lock.conf`, and `images.sha256`; `runs.tsv` (each run's toolchain, image and its SHA-256, expectation, variant, verdict, stop, reset method, `be_image`, and attribution); `scenario/`; `policy/` (the policy checks and reports of `te-poc` and `anchor`); `resets/` (each run's reset record: the method, the port-open rule's reason, the client's SHA-256, the dongle's replies with their times, and the log offsets of the reset and of the banners after it); `session/` (the keystroke log `keys.log`, `session.txt`, `resets.tsv`, `stage/` with `staging.txt`, `SHA256SUMS`, and `CRC32SUMS`, and `env/`, the environment's verdict records, never its texts); `preflight-after.txt`; `serial-log-note.txt`; and `references/` (the reference manifest and pin of each image the session ran, from `build/mvp/references/`, each the one its runs were judged against) |
| `platform-record.md`, `platform-record.json` | The platform record, below |
| `MANIFEST.sha256`, `originals.sha256` | Every retained file's SHA-256, and the SHA-256 of each original behind a rewritten copy |

The retained records of M0 to M2 and release candidate 1 are kexec
campaigns' records, made by the tools of their day: their excerpts start
just before Linux's kexec handoff, their loader is `kexec_load`, each
names the board's boot ID and Fedora kernel, and each holds a
`load-check/` directory of the toolchains' load checks; the M0 record,
`mvp/results/20261025-com260/`, also predates the remote reset and has no
`mvp/resets/`, `mvp/policy/`, or `serial-log-note.txt`.

**The platform record.** `mvp/tools/platform-record.py` writes
`platform-record.md` and `platform-record.json` (schema
`be-mvp-platform-record-v3` since M5) from the record's own files; nothing
in it is a claim, and every value is given with its source. It holds the
runs, each with its launcher, `be_image`, capture range, reset and
terminal times, attribution, and boot hart from the shim line; the reset
records; the preflight before and after, side by side, with the
preflight's facts (each hart's DT node and extensions, the topology,
Fedora's kept log lines, and the memory map and FDT reservations against
the layout); the firmware's SBI implementation identity, `ID=0x1
Version=0x10006` (OpenSBI 1.6) as Fedora's log reports it, since this
board's console prints no firmware banner, with the SBI specification and
the Fedora kernel release, set beside M0's record's; the hand-written
"Serial log" paragraph; and the scenario runs' counts, with sections for
the denials and the channel (`te-poc`) and for the pages, the
measurement, the management requests, and the requests' digests
(`anchor`). The probe values are eleven, from M0's three probe images
(`hsm`, `hgatp`, `gpf-load`, `gpf-store`, `gpf-fetch`, `ipi-hs`,
`ipi-vs`, `order-unfenced`, `order-fenced`, `vmid-distinct`, and
`vmid-shared`). M0's record holds them as made after a kexec, each read
against the M0 plan's expectation as matched (nine) or as a fact (two); a
session that runs the probe images from a cold boot sets its values
beside M0's, each labelled; and QEMU's values stand beside both as
emulation facts.

**The identifying-data rule.** When a record is written, B0's retention
rewrites the checkout's path to `<repo>` and the home directory to `<home>`,
redacts the root filesystem's UUID, and stops if any output still holds a
home path, a machine ID, terminal metadata, or an unredacted UUID. Every
copy then has the board's ssh target (the `user@host` of an `ssh` or `scp`
destination, or of a `k3_ssh=` field in the older records) rewritten to
`<board-ssh>`, each IPv4 address (such as a reset probe's `ssh: connect to
host` address) to `<ip>`, each MAC address to `<mac>`, and each `serial#`
value to `<serial>`, which U-Boot's banners and environment may print:
code names for the one board, its Fedora host's account, its address on
the operator's network, and its hardware identities. Every file of the
record, the platform record's two among them, must then pass the rule and
hold none of those, or the record is refused. Boot IDs, UTC times, the
board's kernel release, the banners' build strings, and the firmware
identity stay. The environment's full texts, which hold the human's boot
configuration, never enter a record (section 4). The M0, M1, and M2
records were written before the code names and keep the board's ssh
target and address.

## 8. The evaluator

```sh
./mvp/mvp evaluate
```

runs `mvp/tools/evaluator/evaluate.sh`, which runs `./mvp/mvp check` again in
a clean container and compares the images it builds with the host's. The
wrapper runs it as it runs make, under `env -i` with its fixed variables,
the caller variables, and the evaluator's own settings (`MVP_EVALUATOR_BUILD`,
`MVP_EVALUATOR_RPMS`, `MVP_LINUX_MIRROR`, `MVP_FIRMWARE_MIRROR`, and
`MVP_OPENSBI_FW`, the earlier firmware, from the environment only), its
arguments under `check`'s rule; the script clears
every `PYTHON*` variable, names each command by its absolute path, and runs
each Python tool as `/usr/bin/python3 -I -B`:

1. **The host's lock.** The tool lock check, with podman among its roles,
   before any other command; then the inputs, each refused before the run
   is recorded.
2. **The host's last bundle.** `build/mvp/evidence/check` must match its
   manifest and hold the host's images as they are now.
3. **The closure.** `mvp/tools/evaluator/fetch-closure.py` puts every RPM
   that `mvp/tools/lock/closure.txt` names into a local cache
   (`build/mvp-evaluator/rpms` by default), fetching only what is missing,
   in order from `MVP_RPM_CACHE` when it is set, Fedora's `fedora` and
   `updates` repositories, Fedora's updates archive (which keeps the
   update builds the `updates` repository has replaced), and koji's
   signed copies, and admitting a file only when its SHA-256 equals the
   closure's. On 2026-11-01 the whole closure fetched from the public
   sources (`fedora:116, updates:124, updates-archive:19`); a verified
   cache is an optimization, and the fallback should Fedora stop serving
   a build.
4. **The image, when it is absent.** Rootless podman builds
   `mvp/tools/evaluator/Containerfile` from a Fedora base named by digest (the
   one `model/Containerfile` names), installs exactly the closure from the
   cache with every repository disabled, and tags the image with twelve hex
   digits of the closure's SHA-256 and twelve of the Containerfile's.
5. **The check inside, with no network.** The source tree is mounted
   read-only at its own path, a separate writable build tree
   (`build/mvp-evaluator/build`) is mounted over `build/` so that the host's
   build products stay hidden, and the local Linux mirror, the firmware
   base's source mirror, and B1's earlier OpenSBI firmware, refused unless
   its SHA-256 is the lock's pin, are mounted read-only; the base is built
   inside and every run checks the firmware it boots. The environment is
   as clean as the wrapper's. The lock check passes inside with its
   host-only roles skipped.
6. **The comparison.** The evaluator's `images.sha256` against the host's,
   image by image, ending `BE_MVP_IMAGE_IDENTITY: PASS` with no image
   differing.

Each run's record is `build/mvp-evaluator/record/<UTC>/`, with `latest`
pointing to the newest: `evaluate.txt`, `lock.txt`, `fetch.txt`,
`build.log`, `swap.txt` (the base packages the image removes by name),
`rpms.txt`, `check.log`, and `image-identity.txt`. The closure's fetch, for
RPMs the cache lacks, and the base image's pull are the only network use; the
evaluation itself has none.

**What "identical images" shows.** Every image the evaluator builds from the
same source tree, the locked closure, and the read-only inputs is
byte-identical with the host's: the build depended on nothing of the host's
beyond those. That is a statement about reproducibility, about the toolchain
and the inputs. It says nothing about what the images do or whether the
monitor is correct; it does not show that another toolchain, machine, or
kernel reproduces them, since the container runs on the host's kernel and
podman; and it does not cover the board.

### The verifier (M8)

```sh
./mvp/mvp verify
```

runs `mvp/tools/verifier/verify.sh`: it builds, or finds, the pinned
verifier image (Frama-C/WP with Alt-Ergo, CBMC, herd7, Rocq; its closure
and its one source archive pinned under `mvp/tools/verifier/`)
and runs ten suites in order. The first, on the host, compares the
litmus sequences' record with
the built monitors (since M16, where the build makes `remap`,
`verify` builds `remap`'s monitors too, whose set the record holds
once the tree holds its excerpts: section 14). The others run in the
image: the target digests of the two leaves of M8's pilot
(`mvp/verify/target-digests.txt`: their translation units, headers, and
flags, which a merge may not move without the re-proof rule), the token
gate's own cases, the token-equality of the CN copy with
`mvp/src/mvp-sbi.c`, the solver qualification (seven pairs of a tool and
a solver, on five cases each), the 22 ordering tests under RVWMO (ten
outcomes that herd7 must never find, and twelve controls that it must),
the arms on the two leaves (WP and CBMC on the denial decision; CBMC on
the ring), and the list of the solver runs near their time limits. Its
closure's RPMs come into
`build/mvp-verifier/rpms` as the evaluator's do (from `MVP_RPM_CACHE`
when it is set, Fedora's repositories, and the updates archive), with
Fedora's codec repository asked before koji for the codec package that
only it serves as the closure pins it; a file is admitted only by the
closure's SHA-256. About four hours; its records land under
`build/mvp/verify/`, and the retained ones are
`mvp/results/<date>-verify*/`. Its outcome at M8 was inconclusive under
the M8 plan's decision rule, and it is re-run verdict for verdict, but
for CN's part, at each
release candidate's tree (the M10 plan's D-2); it proves no monitor
function's C-level contract, and the claim says so. Its `digests` suite
fails between a change of a file or a pin that the records name and the
signed refresh that derives them again; it does so now, until MVP 2.0's
(the README's items 194, 212, and 213).

CN, the third arm on the denial decision, is suspended since 2026-12-28
([Revision 4](../../planning/mvp-verifier-inputs-plan.md#revision-4-the-remaining-tools-on-their-declared-licences)
of the verifier's maintenance plan; the README's item 213): the library
that it is built with holds text for which the project found no open
licence. `verify` records it as unavailable, never as run. Its annotated
copy, whose tokens are still compared with the source, and its fixtures
stay for its return. The suspension holds only while the code that CN
checked, and what fixes its meaning, stay as they were, which `./mvp/mvp
check` compares, and `verify` before it starts. The image and
its inputs are for use on the machine that builds them: the MVP
distributes none of them.

The WP arm sizes its parallelism from the host's physical cores, which
it counts in `/proc/cpuinfo` (or takes as `os.cpu_count()` when that file
names no cores): each Frama-C job runs one prover fewer than that count,
at least one and at most six, and the mutants run two jobs at once only
on a host of thirteen or more physical cores, one otherwise; `--jobs`
sets the mutant jobs alone. Its `BE_MVP_WP_ARM_HOST` line, printed before
the first Frama-C job, records the counts in `build/mvp/verify/wp-arm.log`.

Every solver run has a time limit, twice the M8 plan's since M11 (the
[M11 plan](../../planning/mvp-m11-plan.md)'s decision record): 120 s for
a WP goal, in its qualification too, for a CBMC qualification case, and
for a herd7 run; 600 s for a CBMC run on
the denial decision; and 1,200 s for a CBMC run on the ring.
A run that reaches its limit is a non-result.

### The licence manifest

[`licence-manifest.md`](licence-manifest.md) names every component of
the guest software and of the firmware below the monitor (Linux, nolibc,
BusyBox, musl, this repository's init and management module, OpenSBI,
U-Boot), but the members of GCC's runtime that BusyBox's static link
carries (the README's item 198), with its licence, its notice text under
`LICENSES/`, and its corresponding source as the pins hold it;
`mvp/tools/licence-manifest.py --check`, in `./mvp/mvp check`, requires
a row for every component the guest build touches, the text of every
licence named, and the file to be a fresh generation. The MVP
distributes no binary of any of them.

## 9. Where the rest is

- **The development log**, [`mvp/README.md`](../README.md): the design, the
  plan revisions, the commands, the lock and the evaluator in detail, the
  harness, every milestone's results, the budgets, the open items, and the
  non-claims. At the tag `mvp-1.0` it is as it stood at the source commit,
  byte for byte (the release path's step 2, Q5); on `main` it goes on
  from there. The root [`README.md`](../../README.md) is this
  repository's own.
- **Plans and records**, under `planning/`: the
  [MVP plan](../../planning/mvp-plan.md), with Plan revision S3-A (the board
  policy, M5, and the release candidates); the milestone plans
  [M0](../../planning/mvp-m0-plan.md), [M1](../../planning/mvp-m1-plan.md),
  [M2](../../planning/mvp-m2-plan.md), [M3](../../planning/mvp-m3-plan.md),
  [M4](../../planning/mvp-m4-plan.md), and
  [M5](../../planning/mvp-m5-plan.md); the result review and acceptance
  records of [M0](../../planning/mvp-m0-result-review-summary.md),
  [M1](../../planning/mvp-m1-result-review-summary.md),
  [M2](../../planning/mvp-m2-result-review-summary.md),
  [M3](../../planning/mvp-m3-result-review-summary.md), and
  [M4](../../planning/mvp-m4-result-review-summary.md), the last release
  candidate 1's; the evidence records of
  [M3](../../planning/mvp-m3-evidence.md) and
  [M4](../../planning/mvp-m4-evidence.md); the review and acceptance
  records of the [M4 plan](../../planning/mvp-m4-plan-review-summary.md)
  and the [M5 plan](../../planning/mvp-m5-plan-review-summary.md); the
  operator's [walkthrough](../../planning/mvp-rc-walkthrough.md); and
  [security model v1](../../planning/security-model-v1.md), with its
  Revision 1 (the hart binding and Instance 3).
- **The model**, `model/`: Model 0.2 with M3's policy layer, hart binding,
  claim set, generator, and differential check, and, since M17, Model
  0.3 (section 13), whose gates `./be model-check` runs, and, since M16,
  the mapping protocol's model (section 14), whose gate it runs first.
  Its proofs are about the abstract model.
- **The release surfaces**, beside this guide: the claim, its required limit,
  and its forbidden phrasings, [claim.md](claim.md); the
  [claim ledger](claim-ledger.md), which maps each claim to its method, its
  evidence, and its non-claim, lists the unproved boundary, and names the
  evidence of the release candidate itself; and the AI-assistance
  disclosure, [ai-assistance.md](ai-assistance.md).

## 10. The physical boundary (M11)

This section is about work after MVP 1.0. The release's images have no
such boundary, and nothing here changes the [claim](claim.md) for the
release. The boundary's own claim, with its limit, is on a page of its
own, [claim-boundary.md](claim-boundary.md), and the
[M11 plan](../../planning/mvp-m11-plan.md) is its design. Every boot
in this section is under emulation. The runs on one board, with the
boundary built off and then on, are section 11's, and their evidence is
diagnostic, from that board.

### What it is

Through MVP 1.0 the monitor's three harts ran in HS mode with the
firmware's whole view of memory. A VS domain was held to its window by
the G-stage tables that the monitor's own code builds, and nothing held
the monitor's code on one hart away from another hart's VS domain. M11
puts a boundary under the monitor: before a hart takes its first input
from a VS domain, M-mode confines it to a **physical access profile**,
the memory that the hart's part of the monitor needs, with its own VS
domain's where it runs one, enforced by the hart's PMP entries. The
parts, in the order of the build:

- **The partition descriptor** (`mvp/tools/gen-partition.py`, written
  for each image from its scenario and the layout header alone, under
  `build/mvp/gen/partition/`). It names every extent of the image; each
  hart's role (hart 0 `control`, harts 1 and 2 `vs-domain` with their VS
  domains, harts 3 to 7 `parked`); the profile of each of harts 0 to 2,
  as the extents that it may read, write, or execute; each role's list
  of firmware calls (the console write and the shutdown for the control
  hart, with the console read where the scenario grants console input;
  none for a VS-domain hart); and each hart's lifecycle: boot access
  first, then its profile, with no way back but a system reset. Its
  SHA-256 is the **partition identity**, which the image is built with
  (`mvp-partition-identity.h`).
- **The device tree and the expected tables**
  (`mvp/tools/partition-backend.py`, under `build/mvp/partition/`). The
  backend renders the descriptor as OpenSBI domains on QEMU's own device
  tree for the machine: `be_boot`, in which harts 0 to 2 boot;
  `be_control`, `be_g0`, and `be_g1`, one narrow OpenSBI domain for each
  of those harts, with the hart's regions, its entry address, and its
  call list (`ecall-allowlist`); and `be_park`, for the harts that stay
  stopped. The tree carries the partition identity (`config-digest`) and
  restricts the cold boot to hart 0. Beside the tree the backend writes
  the PMP entries that each hart must hold in each state, in plain PMP
  mode and in Smepmp mode (`<image>-pmp.json`).
- **The independent check** (`mvp/tests/check-partition.py`). It derives
  the same profiles again from the scenario, the layout, the linked
  image, and the firmware, compares the descriptor, the tree, and the
  tables with them, and writes a record that binds the tree and the
  tables by SHA-256 (`build/mvp/records/partition/`). The run harness
  boots a tree only if that record admits it.
- **The firmware** (section 2 and below): OpenSBI at a pinned commit
  with patches of the project's own: ten that this firmware builds, and
  since M11-B an eleventh that only the board's configuration builds
  (section 11). They add an experimental SBI
  extension, `0x08004246`, with two functions. Function 0, which the
  monitor calls `confine`, moves the calling hart from the boot OpenSBI
  domain into its own narrow one and does not return; M-mode allows it
  only when, the firmware's root OpenSBI domain aside, the hart runs in
  the first OpenSBI domain that lists it, exactly one other lists it,
  and that one names the hart as its boot hart and has a call list. The
  move is one-way. Function 1 returns the partition identity, to a hart
  that is still in the boot OpenSBI domain. The patches also add the
  filter that refuses a call outside a hart's list, a check of each
  confined hart's PMP entries against its regions, and a **commit
  record** for each hart, written by that hart in M-mode's memory:
  whether it is confined, its `menvcfg`, `mseccfg`, and PMP entries, and
  three counts (access faults handed back to it, calls that its list
  refused, and listed calls that returned an error). The firmware prints
  the records just before a system reset.

**A boot, in order** (the M11 plan's D-6): hart 0 boots in `be_boot`
and reads the partition identity from M-mode, which must be the
image's own. It does the monitor's boot work as before, and starts
harts 1 and 2. Each of those begins at a stub that calls `confine`, and
resumes, confined, at the monitor's hart entry. When both starts have
returned, hart 0 calls `confine` itself, before it reads anything that
a VS-domain hart writes, and resumes at its own confined entry, from
which it prints the `BE_MVP:08` lines and runs the control loop. A
confined VS-domain hart makes no firmware call at all; the harts signal
each other through the rings alone, each read on its hart's own timer
tick.

### Build the firmware

```sh
./mvp/mvp firmware
./mvp/mvp firmware FIRMWARE_GIT=/absolute/path/to/opensbi-mirror
./mvp/mvp firmware-test
```

`firmware` fetches OpenSBI at the commit and tree that
`mvp/firmware/pins.mk` names (from `FIRMWARE_GIT`, a local mirror, or
from upstream), applies the series under `mvp/firmware/patches/`, builds
the generic platform's `fw_dynamic.bin` in the reduced configuration of
`mvp/firmware/config` with the tool lock's tools, and compares its
SHA-256 with `MVP_PIN_FIRMWARE_BIN_SHA256` in the lock. The build is
reproducible: the evaluator builds the same source again and compares
the binary with the host's. `firmware-test` runs the firmware's own
tests, which `check` runs too: the pure decisions of the series (the
guard of `confine`, the call filter, and since M11-B the halt-only
reset device's check) on the host, and a bare-metal
payload under QEMU whose rows are judged from outside the machine.
[`mvp/firmware/README.md`](../firmware/README.md) describes the series,
the configuration, and the tests. One more binary is built for one
negative: the same source and series with the extension configured out
(`MVP_PIN_FIRMWARE_NO_BOUNDARY_BIN_SHA256`).

The series is the project's M-mode code and is in the running trusted
base of every profile. It is licensed as OpenSBI is, and each patch
names the AI tool that assisted in writing it.

### Read a run under the boundary

`./mvp/mvp check` makes every run. For each attempt of a run under the
boundary, `build/mvp/qemu/suite/` holds, beside the files of section 3:

- `.oracle.json`: what the harness read through QEMU's own monitor
  interface with the machine stopped at the guest's shutdown, for all
  eight harts: the PMP registers, `menvcfg`, `mseccfg`, the program
  counter, M-mode's commit records from the firmware's memory, and the
  words of memory that the run's declaration names. Nothing inside the
  machine runs during the read.
- `.boundary.txt`: the judgement of `mvp/tests/check-boundary.py`, one
  line when it passes. It passes only if four things hold (the M11
  plan's D-10). Each confined hart holds exactly the expected table of
  its profile, as the oracle read it and as M-mode printed it, and each
  hart that the run left unconfined or never started holds what that
  state gives. Harts 3 to 7 have every PMP entry off, are not confined,
  and have their program counters inside the firmware. The partition
  identity that M-mode printed is the image's. And M-mode's three counts
  are those that the run declares: zero for every hart, except in the
  hostile-monitor images and in two of the negatives below, which
  declare theirs.

In the console, a run under the boundary shows the partition identity
in OpenSBI's banner (`Domain commit digest`), the same identity in
`BE_MVP:02`, and each hart's commit record after the monitor's last
line (section 3 describes each for a `te-poc` run). The `.boundary.txt`
of a passing `two-guests` run is:

```text
BE_MVP_BOUNDARY: PASS image=two-guests pair=two-guests pmp_mode=plain control_hart=confined harts=0:confined,1:confined,2:confined,3-7:never-started identity=<12 hex>
```

### The hostile-monitor images and the negatives

The boundary is meant to hold against the monitor's own HS-mode code on
a hart, once that hart is confined. Two kinds of run test that
(section 3 lists them among the negative variants):

- **The hostile-monitor images** (`breach-g0`, `breach-g1`, and
  `breach-c`, variants of `anchor`). A test hook compiled into one
  hart's HS-mode code makes a declared list of attempts on memory,
  device registers, and firmware calls outside that hart's profile and
  list (`mvp/scenarios/anchor/breach.json` for a VS-domain hart, 112
  attempts; `breach-control.json` for the control hart, 132). Each
  attempt declares its outcome, and the run's `.breach.txt` has one line
  for each (`row <name> <outcome> cause=… stval=… ok`) and a verdict.
  The judge takes each row's trap from the hook's record, which the
  oracle reads, the unchanged witness words from the oracle, and the
  counts from M-mode's record: what the breached hart itself prints is
  not evidence. Each image is also built without the boundary
  (`breach-…-off`); there every attempt that has a witness must take
  effect, which shows that the tests can tell the boundary's presence
  from its absence.
- **The boundary's own negatives** (twelve `boundary-…` runs of
  `two-guests`): the image under a firmware without the extension, or
  under a device tree changed in one place. Each must fail closed for
  its declared reason. A changed tree is refused by the independent
  check, and the harness admits it only for the one run that declares
  that refusal.

### What this does not show

Read the [boundary's claim](claim-boundary.md) with its limit. In
short: it is emulation evidence by adversarial tests and a semantic
checker, and nothing is proved; PMP's behaviour is the emulator's; the
firmware, the descriptor's generator, the boot chain, and the monitor's
boot code before each hart's confinement are trusted; the attempts are
a list made by a test hook, not every access and not an exploit; and a
breached control hart keeps everything that the control hart's role
has.

The claim ledger holds this claim's rows as a second set, apart from
the release's: [claim-ledger-boundary.md](claim-ledger-boundary.md), one
row for each part of the clause with its methods and evidence, and one
for each sentence of the limit. `./mvp/mvp claim-ledger check` checks
both sets, and that the second set's rows are the page's words. The set
names the candidate's tree once the gates have passed at it.

## 11. The boundary on the board: the tools (M11-B)

This section is about the M11 plan's
[board addendum](../../planning/mvp-m11-board-addendum.md), which plans
runs of the M11 candidate on the COM260. What exists is the tools, each
tested under emulation or on files, and the addendum's two sittings,
each of which was run twice: its first run stopped, and its second
passed.
MVP 2.0's runs on that board have a
[plan of their own](../../planning/mvp-2.0-board-plan.md): ten images in
two more sittings, `mvp2-a` and `mvp2-b`, with the same tools.
**The first sitting's first run (2026-11-20) stopped at its first boot
from the card**, before any line of the project's firmware reached the
console; `mvp/results/20261120-com260-m11b-first/` is its record.
**Its second run (2026-11-21), after the console's correction,
passed**: in each of three boots from the card the project's firmware
printed its banner, the vendor's U-Boot loaded the staged image, and
the candidate's `two-guests`, built without the boundary, ran to its
shutdown line; `mvp/results/20261121-com260-m11b-first/` is its
record.
**The second sitting's first run (2026-11-21) stopped at its first
boot from the card**, in the cold boot of the project's firmware: its
heap could not hold the switch contexts of the tree's OpenSBI domains,
and it said so in two lines; `mvp/results/20261121-com260-m11b-second/`
is its record. The heap's size on the board was corrected after it
("The firmware's device tree", below).
**Its second run (2026-11-22), with that correction, passed**: in each
of five boots from the card with the boundary on, three of `anchor`
and one of each hostile-monitor image, the project's firmware printed
its banner, the monitor ran to its shutdown line, and M-mode's printed
records show harts 0 to 2 confined, with the counts that the image
declares; `mvp/results/20261122-com260-m11b-second/` is its record.
The M11 plan's decision record has the account of all four.
**What the board's runs show is the paragraph about the board on the
claim's page, with its limit** ([claim-boundary.md](claim-boundary.md),
"On one board"): on the board, what M-mode prints is the only witness,
and the evidence is diagnostic, from one board. The board's runs are
made in sittings, with the responsible human present, each after his
own sign-off; their records are board records under `mvp/results/`.

### What is different on the board

- **No oracle.** Under QEMU the harness stops the machine and reads its
  PMP registers from outside. Nothing reads the board so: the witness is
  the console. M-mode prints each hart's commit record, and the judge
  takes the records' values with the board's expected tables. Its line
  says `witness=printed`.
- **The firmware comes from a card.** The board boots the vendor's
  published boot chain from a microSD card, with the project's firmware
  in the firmware's place. The firmware's device tree is built into it,
  and that tree disables the SPI flash's controller, so that nothing
  after the SPL has a flash device. No step of these tools writes the
  NOR flash.
- **The firmware only halts.** By its source, the vendor's firmware
  resets the board through a mailbox to the board's real-time cores,
  which the project's firmware does not use. The board's configuration
  has one reset device of the project's own, which stops the calling
  hart and touches no device. A run ends at the monitor's last line
  and M-mode's records; the next boot is a reset by the dongle.
- **Sixteen harts, and plain PMP.** The monitor uses harts 0 to 2; the
  firmware's tree parks harts 3 to 15. The published tree's CPUs list
  no Smepmp.
- **GCC's images alone.** In the addendum's two sittings, four of them:
  `two-guests-off` in the first (the boundary off), and `anchor` and two
  hostile-monitor images in the second (the boundary on). In MVP 2.0's
  two, the ten of its plan, each with the boundary on.

### The board's firmware

```sh
./mvp/mvp k3-firmware
```

The series under `mvp/firmware/patches/` has an eleventh patch, a
system reset device that only halts (`CONFIG_SBI_SYSTEM_RESET_HALT`,
off by default). With the option off the firmware is section 10's, byte
for byte, and its pinned binaries do not change.
`mvp/firmware/build.sh` makes the board's configuration from two
settings: `FIRMWARE_WITH=CONFIG_SBI_SYSTEM_RESET_HALT`, which is the
committed configuration with that one line more, and
`FIRMWARE_FDT=/absolute/path/to/tree.dtb`, which builds a device tree
in. After a build with a tree, the binary's bytes at the tree's place
are compared with the tree. `k3-firmware` builds the configuration
without a tree and compares it with its pin in
`mvp/k3/firmware-pins.txt`. [`mvp/firmware/README.md`](../firmware/README.md)
has the details.

`check` builds three such firmwares and runs five rows with them on
QEMU's `k3-like` machine, GCC's images:

| Row | Firmware | What it shows |
| --- | --- | --- |
| `k3-halt` | the board's configuration | on a tree without QEMU's reset devices, a run under the boundary ends with the records and then the halt |
| `k3-reset-absent` | section 10's binary | on the same tree, with no reset device at all, the monitor's first check fails as declared |
| `k3-halt-fallback` | the board's configuration | on QEMU's own tree, QEMU's reset devices outrank the halt device |
| `k3-first` | with a tree built in, as the first sitting's | a boundary-off run that ends at the monitor's last line and the halt |
| `k3-second` | with a tree built in, as the second sitting's | a run under the boundary on the built-in tree |

A machine that halts never tells the harness that it is done. The
harness therefore ends such a run when a declared last line has been
printed and the machine has stayed quiet for a settling time, and the
judge then requires each hart to be where a halted hart is: hart 0 in
the firmware's hang, the others in the firmware's wait. For a
boundary-off run that verdict is in a record of its own,
`.halt.txt`.

### The firmware's device tree

The board's firmware cannot take the SPL's tree as it is, and the
project does not write one by hand. `mvp/tools/k3-recipe.py` makes it
from the tree that the vendor's published U-Boot image carries for the
board:

- step 0: that tree, taken out of a copy of the published file that
  has been checked against its pin (`mvp/k3/published-pins.txt`);
- step 1: the memory node and the boot hart, as the SPL would set them;
- step 2: the SPI flash's controller disabled;
- step 3: the firmware's mailbox and its clients disabled;
- step 4: the console named as the firmware needs it. The node that
  `/aliases/console` names gets `compatible = "intel,xscale-uart",
  "ns16550"`, in that order. The board's UART sends only while bit 6
  of its interrupt-enable register, the unit enable, is set. The
  firmware base tries a node's names in order, and keeps that bit only
  for a node that it matches as `intel,xscale-uart`; for the published
  name alone it clears the bit, and the console falls silent as the
  firmware starts. The vendor's U-Boot binds its driver by `ns16550`,
  as before. The step refuses a console that is not the description's,
  by its alias, status, published name, `reg`, `reg-shift`, and
  `reg-io-width`;
- then, for an image under the boundary, the descriptor's step: the
  image's partition descriptor rendered onto step 4, by the same
  backend that renders QEMU's trees (`mvp/tools/partition-backend.py
  --platform k3-com260`). On the board the step also gives the
  firmware the size of its heap: `heap-size = <0x40000>` in
  `/chosen/opensbi-config`, the description's `firmware.heap`. With
  the boundary off, the tree is step 4 itself.

Step 4 came after the first sitting's first run (above), whose boot
from the card printed nothing after the SPL's lines: the tree then
still had the published name alone. With step 4 in the tree, each boot
of the second run printed the firmware's banner.

The heap's size came after the second sitting's first run (above).
The series allocates, at the firmware's cold boot, one switch context
for each pair of an OpenSBI domain and a hart that it lists, each with
a vector area sized for the cold boot hart, so that no hart's own call
allocates later. A board tree with the OpenSBI domains lists 35 such
pairs, and the firmware base sizes its heap from the hart count alone:
104 KiB for sixteen harts. The first sitting's build, whose tree has
no OpenSBI domain, used 67 KB of it. The second sitting's first build
could not fit, and its cold boot stopped with the firmware's own two
lines. The firmware base reads a heap's size from the tree where the
tree gives one, and the board's trees with OpenSBI domains now do:
256 KiB. Three rows of the firmware's own tests size it under QEMU on
the board's load, from the description: sixteen harts, a cold boot
hart whose vector length is 256 bits, the PMP's grain of 4 KiB, and
the M-level APLIC's 512 sources. There the default heap stops the
cold boot with the board's two lines, and 256 KiB leaves 145 KB free.
The description also holds a floor, 64 KiB, on the free heap that the
banner prints, because a heap that runs short after the banner stops
a hart with no line (the README's open item 149). QEMU's machine is
not the board: the README's open items 148 and 150 say what the rows
do not hold.

Each step must be its input with its own changes and nothing else.
`mvp/k3/platform.json` is the board's description: each fact that
these tools read, with its source. Its facts come from the published
tree and the vendor's published sources. The first sitting's second
run compared them with the board as far as the firmware's banner
shows them: each of the banner's fields that follows from the build
was as expected. The independent check of section
10 (`mvp/tests/check-partition.py`) has the board's rules too, written
apart from the backend's.

The console's names are checked three times:

- the recipe's own check of the description requires step 4's console
  to carry the two names in that order;
- the independent check requires the same of every final board tree,
  with the boundary on and off;
- QEMU's tree without reset devices names QEMU's console the same way
  (`"intel,xscale-uart", "ns16550a"`), so the five firmware rows boot
  firmware that binds its console by the same entry.

None of them shows that the board's UART sends. QEMU's UART keeps only
the low four bits of that register, so a run under QEMU looks the same
whichever name the firmware matched. The checks read names, and they
rest on one reading of the firmware base's source. The direct evidence
is the first sitting's second run: its firmware has the first run's
sources, series, and configuration, its built-in tree differs from the
first run's in that one line, and its banner reached the board's
console.

`check` runs all of this on stand-ins with made-up values
(`k3-recipe-check`, `k3-partition-check`). The published files are
never copied into the repository, so the recipe on the real tree is
the gate's.

### The board gate

```sh
./mvp/mvp k3-board-gate K3_PUBLISHED=/absolute/path/to/published
MVP_K3_PUBLISHED=/absolute/path/to/published ./mvp/mvp evaluate
```

`K3_PUBLISHED` names a directory that holds the vendor's published
files. The gate is never part of `check`, and it runs after a `check`
of the same commit in the same tree, whose outputs it uses (the images,
their expectations, and their references). Its record, under
`build/mvp/k3/gate/record/`, names the commit and says whether the
tree was clean; `evaluate` and a sitting take only the record of a
clean tree. Its steps, each with a record of its own:

1. the published files, each by its pinned size and SHA-256;
2. the recipe on the published tree, made twice and compared;
3. the board's description against that tree;
4. the tree of each image under test (the table in
   `mvp/k3/common.mk`);
5. the firmware in the board's configuration, built once for each
   image with its tree built in;
6. each image's expected tables and root regions, from its own
   firmware build, and the independent check on them;
7. the hostile-monitor declarations against the tree's devices;
8. each image's `board.json`, which names everything that a sitting
   reads for the image, each file by its path and SHA-256;
9. each image's firmware as the card holds it, and the card's
   environment.

Everything that a sitting reads is under
`build/mvp/k3/gate/images/IMAGE/`. With `MVP_K3_PUBLISHED` set,
`evaluate` also runs the gate in the evaluator, and requires its
outputs to equal the host's gate's, byte for byte.

One round of board runs serves a release when each image of the
release's candidate passed on the board with the candidate's bytes. An
image may pass in a later sitting than the others, after a fix of that
image alone. At the candidate, after its `check`, its board gate, and
its card images (one for each image and size of card that a `card` line
pins):

```sh
./mvp/mvp k3-gate-same K3_ROUND=NAME[,NAME...]
```

Each `NAME` is one of the round's sittings' records under
`mvp/results/`, whose `mvp/bundle.txt` gives each image's result in
that sitting (`image=NAME result=PASS`, `FAIL`, or `NOT-RUN`). Each
record must match its manifest, and its `gate.txt`, tool lock, and
sitting pins must be the candidate's, the `gate.txt` but for its
commit. Each image must have passed in at least one of the records; in
each record where it passed, its outputs in the gate's list must equal
the record's line for line, and every boot of it must have run its
board image, with its `board.json`. Each image's firmware, and its card
image made again for each pinned size, must be of their pins, and its
board image the one that the candidate's `check` built. A boot of an
image in a record where the image did not pass is listed as not
counted, and compared with nothing. Each difference is a `FAIL` line
that names it, in `build/mvp/k3/gate/same.txt`, whose last line counts
the images that passed.

### The hostile-monitor images for the board

The second sitting runs two hostile-monitor images, `k3-breach-g1` and
`k3-breach-c`. Each is section 10's `breach-g1` or `breach-c` with one
thing changed, its table of attempts, which is made from a declaration
for the board (`mvp/k3/breach/`): the rows on devices are on five of
the board's devices, at their registers. `check` requires each image
to equal its candidate image outside the table.

The declarations are held to stricter rules than QEMU's
(`mvp/tools/gen-breach.py board-check`). Every byte that a row touches
must lie inside one of those five devices, in the firmware's memory,
or in ordinary memory, and must meet no other device. A row on a
device that holds persistent state is refused first. Each write, jump,
or call on one of those devices or on the firmware's memory, and each
start of a hart, says what it would do on the board if the boundary
failed. These rules exist because on the board a failed boundary lets
the attempt happen.

`check` runs both images under QEMU. There the board's device
addresses are plain memory outside every profile: the runs show that
each row resolves, is denied or refused as planned, and is counted.
They show nothing about the board's devices.

### The card

A card holds the vendor's published boot chain with the project's
firmware in the firmware's place, and an environment whose `bootcmd`
loads one image from the board's Beryllium partition and boots it. The
environment is the published one with every variable that writes
storage or firmware, or downloads, removed. Each card is made, written,
and read back on the workstation, through one USB card reader; nothing
is written on the board.

1. The gate (above). Each image's firmware line, `firmware IMAGE
   sha256=… bytes=…`, goes into `mvp/k3/sitting-pins.txt` from the
   gate's announcement of that firmware.
2. A dry run, with the card in the reader: `./mvp/mvp k3-card-write
   K3_CARD_IMAGE=IMAGE K3_CARD_DEVICE=/dev/disk/by-id/usb-NAME
   K3_RUN_ROOT=/absolute/path/to/sitting`. It prints the reader's
   facts, the card's size among them, and writes nothing.
3. The card image, for that size: `./mvp/mvp k3-card
   K3_CARD_IMAGE=IMAGE K3_CARD_BYTES=N
   K3_PUBLISHED=/absolute/path/to/published`, in
   `build/mvp/k3/card/N/IMAGE/`. Its line goes into `sitting-pins.txt`
   as `card IMAGE sha256=… bytes=N`, and the pins are committed. An
   image has one such line for each size of card that it goes on.
4. The dry run again, with `K3_CARD_BYTES=N`. It prints the regions
   that the write would write, an access rule for this one reader, the
   one command that installs the rule and the one that removes it, and
   a confirmation value. The responsible human runs the install
   command.
5. The write: the same command with `K3_CARD_CONFIRM=HEX`. Another
   card, another reader, or the same card taken out and put back gives
   another confirmation, and the write is refused.
6. The read-back: `./mvp/mvp k3-card-readback …`, with
   `K3_CARD_BYTES=N`. Every byte of the card is read and compared.

A card of ours that holds one image's card image is given another's by
the blocks in which the two differ, in one insertion: `./mvp/mvp
k3-card-rewrite K3_CARD_IMAGE=NEW K3_CARD_FROM=OLD K3_CARD_BYTES=N
K3_CARD_DEVICE=… K3_RUN_ROOT=…`, a dry run, then the same command with
its `K3_CARD_CONFIRM=HEX`. Both card images must be pinned for that
size. It reads those blocks from the card and compares them with OLD's
card image: if any differs, or cannot be read, the rewrite is refused
and writes nothing. Then it writes NEW's blocks, the backup table last,
and reads the whole card back against NEW's card image. Every byte
outside those blocks is the same in both images, so the rewrite's
record, `rewrite-NEW-K.txt`, stands for OLD's read-back after its
session and for NEW's before its first use.

The tools refuse to run as root.

### The sittings

A sitting is a time when the responsible human is at the board. A
session is every boot between one card's insertion and its removal.
`mvp/tools/k3-sitting.py` drives a sitting one step at a time:

```sh
./mvp/mvp k3-sitting STEP K3_SITTING=NAME \
    K3_RUN_ROOT=/absolute/path/to/sitting K3_SERIAL_LOG=/path/to/log
```

`NAME` is a sitting of `mvp/k3/session.mk`: `first` and `second` are
the addendum's, and `mvp2-a` and `mvp2-b` MVP 2.0's. The steps are
`begin`, `preflight`, `stage`, `reading-0`; for each session S,
`card-in-S`, its boots `boot-S.1` and on, `card-out-S`, and `reading-S`;
then `end`. `status` shows each step's state and contacts nothing.

- `begin` and `card-in-S` take the human's word (`K3_WORD`), and they
  and `card-out-S` the time of his statement (`K3_HUMAN_SAID`).
- `begin` checks every input before it acts: the gate's record, each
  image's `board.json` and the files that it names, the sitting's
  pins, and the source, whose commit must descend from the gate's with
  nothing changed since but the pins, the first sitting's observed
  facts, records, and planning pages.
- A reading boots the board from its NOR and has U-Boot digest six
  ranges of the flash. Each range must equal the reading before it.
  The digests stay in a private store; the record says `equal` or
  `different`.
- While a card is recorded as in the slot, the console tool types
  nothing, with one exception: for a shell image, the console tool types
  the lines of the image's session file, and no others, under item 8 of
  the board policy, into the running monitor alone, never during the
  boot chain. The plan names that file, `begin` holds it to the one that
  the image's expectation names, and the card's line in the ledger names
  it by path and SHA-256, which the console tool computes again before
  it types a key. Each boot is one reset by the dongle. Its capture is
  judged before the next reset, by `mvp/tests/check-capture.py --mode
  card`, with what was typed.
- A run that never ends is an image's failure, for every image. The
  form's findings that no commit record followed the monitor's last
  line, and that no hart committed, say only that nothing printed the
  records, and are passed over; a record printed, or any other finding
  of the board, the card, or the chain, is a stop. The next step is the
  session's next boot, or the card out; no spare boot follows it. A
  stop's text names the first finding that made it one.
- In a shell image's boot, after such a run, the typist is stopped
  first, and seen to have stopped, before the boot is judged; if it
  cannot be seen to stop, the sitting stops. A banner while it types is
  a stop of the board; any other stop of the typist is recorded, and the
  form judges what was typed.
- An image passes only once its card has been read back. `card-in`
  records the card that it admits: the write or rewrite record, the
  card's size, and its SHA-256. After the card is out, the last
  read-back that names that record, or the last rewrite from the image,
  of that card, closes the session: equal where it passed, different
  where it found the card not its image. `end` and `status` print a line
  for each image, `PASS`, `PENDING`, `FAIL`, or `NOT-RUN`, with `card=`:
  a pass needs `card=equal`; before the read-back it is `PENDING`
  (`card=unread`), and a card that differs leaves it `NOT-RUN`
  (`card=different`). After the last read-backs, `status` gives the
  sitting's verdicts, and the record takes the same ones; it is refused
  while a card is unread.
- He may end a sitting early, after any of its images: once the card
  is out and the flash has been read, `end` with his word for it,
  `K3_WORD=human-authorized:end-early`, and its time, `K3_HUMAN_SAID`.
  Its record keeps `early=card-in-N` beside the images' lines, the
  images that did not run are `NOT-RUN`, and they run in a later
  sitting; the sitting's record says `result=closed early=card-in-N`.
  The word serves nowhere else: within a session, after a stop, once
  every session has run, or with any other step, it is refused.
- The workstation's USB bus is read before a card goes in, before a
  reading, and at each boot's judgement. The boot ROM's download
  device there means that the ROM did not take the card; it, or a
  fastboot interface, stops the sitting.
- A step that stops names its stop of the addendum and leaves the
  board as it is. A stop of the board (B and a number, `j`, 10 for a
  banner while a session types, or 12 for an unexplained banner) is
  not taken up again, named or not: only the close-out follows (the
  card out, the closing reading, and `end`), and a close-out step that
  stops the board is not run again either. Any other stopped step may
  be taken up once (`K3_SITTING_RESUME=STEP`); a step that stops twice
  is not tried a third time. After such a stop, what remains is that
  step again, or the close-out.

**A boot that stops.** A boot from a card can leave the board hung,
with no prompt and no end. The console tool admits a reset of such a
board only where it reads three things itself:

- the boot since its last reset came from a card: the boot ROM's lines
  before an SPL banner are not a boot from the NOR's;
- the sitting's ledger of the card records the card in at that reset;
- the console has then been quiet for 30 s.

Its reason is `card-hang` where the boot showed no U-Boot banner, and
`card-uboot-hang` where it showed one and never started the monitor.
The driver asks for it, for the closing reading, by what the session's
last boot showed; such a boot is a stop of the board, never taken up
again. A refusal makes no reset, stops the step, and returns the
sitting to the responsible human. That is what happens after a boot
that showed the boot ROM's lines and no SPL banner: without that
banner the tools do not take the boot for a card's. The stop then says
what follows: he takes the card out and presses the board's own reset
button, the board starts its own Linux, and a new sitting begins. The
console tool's header says why such a reset cuts short nothing that
must finish, whichever stage of the card's chain is running; the
console can fall silent while the boot goes on.

The form names a refused boot's stop by the earliest stage that the
boot did not reach: the boot ROM took the NOR, or no SPL banner (B4);
then no firmware banner, then no U-Boot banner (B5 in the first
sitting, B6 in the second). That stop comes first among the boot's
stops. A line that is merely absent, in a stage that the boot did not
reach, names no stop of its own; nor does U-Boot's environment line
where U-Boot did not get past its place.

Where the firmware itself says why it stopped, the form says so
first. A line of the firmware's failure form, `FUNCTION: TEXT (error
N)`, between its version line and U-Boot's banner is a finding of the
sitting's stop, and such findings are the first in the record; the
driver's stop then quotes the firmware's line. The lines after the
banner's last field, up to U-Boot's banner, are counted and noted with
the banner's other lines; a line that holds the vendor U-Boot's time
stamp and nothing else is none. Before the second sitting's first run
the form knew neither: it refused that boot for the lines that it
missed, and quoted neither of the two lines that told the cause.

The form for a boot from a card requires, in order: the boot ROM's
lines of a boot from a card; the SPL's banner; the firmware's banner,
with the fields that follow from the build equal to `board.json`'s,
the root regions line by line, and the PMP's count and grain at the
plan's thresholds; U-Boot's lines; the load; the monitor's lines, by
the rules that judge them under QEMU, a shell image's with the keys
typed, the nonce, and the session file, as MVP 1.0's typed runs were
judged; and M-mode's commit records.
`mvp/tests/test-k3-form.py` tests it on captures built from parts,
with made-up values and no line of a real log.

In the second sitting the form requires more of each boot: the boot
ROM's lines, the hardware's facts in the firmware's banner, the
devices that the firmware found, and U-Boot's memory size must be the
first sitting's. `mvp/k3/observed.json` holds those, as each of the
three boots of the first sitting's second run gave them. The banner's
heap line must show the description's heap, 256 KiB, with at least its
floor, 64 KiB, free.

After a sitting, `./mvp/mvp k3-sitting-record K3_SITTING=NAME
K3_RUN_ROOT=…` makes its record under `mvp/results/`. It judges each
boot again from the kept inputs, and it refuses a record that holds a
digest of the flash, a USB ID, the reader's link, or the workstation's
host name or paths.

- **A sitting that stopped is recorded as stopped**, at the step where
  it stopped (`result=stopped step=…`), with what its later steps
  left: a closing reading that stopped keeps its record and its stop,
  with no digest; a preflight that never ran is named absent.
- **A record may be made at a later commit** than the sitting's. A
  tool that cannot record a sitting has to be corrected after it. The
  record is admitted when, under `mvp/` and `bringup/`, no tracked
  path differs from the sitting's commit but the record tool and its
  dry run. It names both commits, the paths that differ, and which
  tree ran the tool (`tool_tree`).
- **The claim ledger takes a sitting's record only where the source's
  own tool made it** (`tool_tree=source`).
- **No step runs, and no record is made, while a tree holds cached
  bytecode** under `mvp/` or `bringup/` (a `__pycache__` directory
  or a `.pyc` file): the driver's tree or the source, for a step;
  the tree that runs the record tool or the source, for a record.
  Python's `-B` stops a tool writing such files, not reading them.
  Remove them, and run the step again.

`check` runs the addendum's two sittings whole on stand-ins of the
board, the dongle, the console, the reader, and the gate, and the rules
that MVP 2.0's sittings add in sittings made for them
(`k3-session-check`).

### What this section does not show

The first sitting's second run is a run with the boundary built off.
It shows the chain: the
boot ROM and the SPL take the card; the SPL enters the project's
firmware; the firmware's banner prints, with each field that follows
from the build as `board.json` expects it; the vendor's U-Boot comes
up without a flash device and loads the staged image; the monitor
runs `two-guests` to its shutdown line on three of the board's harts;
and the firmware halts. It gives the banner's facts for the boot hart,
among them 16 PMP entries, a grain of 4 KiB, and 38 address bits. The
readings around its session show the NOR's six ranges equal before
and after.

It shows nothing of the boundary on the board: no hart was confined,
and M-mode printed no commit record. The cause of the first run's stop
is established from sources; the second run agrees with it, and shows
no more than that.

The second sitting's first run adds little to that. It shows the boot
ROM, the SPL, and the start of the project's firmware for a second
build; that the firmware reads the configuration digest of a tree
with the OpenSBI domains; and that a cold boot which cannot hold its
switch contexts stops before any other stage runs. Its cause is
established from the firmware's two lines, the series' source, and
the build's sizes, and reproduced under QEMU on the board's load.

The second sitting's second run is the one result with the boundary on.
In five boots it shows what M-mode printed: harts 0 to 2 committed,
each with the entries of its profile's table; the thirteen other harts
not committed; and, for the hart of each hostile-monitor image's hook,
the counts that the image's declaration gives. Its banner shows the
firmware's heap as the rows under QEMU predicted it. It does not show:

- an attempt's effect. Nothing read the machine from outside, and no
  hostile-monitor image ran there with the boundary built off;
- the hostile-monitor images' own records of their attempts, which
  stay in memory. So the trap of the cache-block instruction, which
  M-mode's counts do not hold, is not shown on the board;
- that a fault on a device's register was PMP's;
- anything with Smepmp: the board's runs use plain PMP;
- the state of the thirteen harts that the monitor does not use, or
  anything of the vendor's two real-time cores;
- more than one board, on one day.

The claim page's limit has these in the plan's words.

Under QEMU these tools show that the firmware halts as built, that the
harness and the judges handle a machine that halts, that the board's
trees and tables are what their rules require, that the firmware's
cold boot holds OpenSBI domains of the board trees' shape in the
description's heap on a machine with the hart count, vector length,
PMP grain, and APLIC sources that the board's description gives, and
that the sittings'
steps run in order and stop where they must, on stand-ins. A board run
is diagnostic evidence for one board, never hardware validation.

## 12. The first device path, under emulation (M15)

This section is about work after MVP 1.0 and M11: M15, MVP 2.0's step
(3), in which one VS domain is given a device. The
[M15 plan](../../planning/mvp-m15-plan.md) bounds it, and its
[design](../../planning/mvp-m15-design.md) answers the plan's questions
against Revision 5 of
[security model v1](../../planning/security-model-v1.md), the device and
DMA object model; the design's section 1 is its short form. The build's
work packages (the design's 7.1, M15-3a to M15-3g) are the platform
description, the policy checker's device class and analyses, the
scenario `io-service`, the monitor's part, the guest's, the negative
cases, and the re-proof with the gates; M15-4, the plan's last work
package, adds the claim's words. Everything below is emulation, on
QEMU's `virt` machine with
its system IOMMU model and one NVMe function. Nothing runs on the
board; the CHERI variant has no device path, since its emulator has no
IOMMU model; and neither the [release's claim](claim.md) nor the
[boundary's](claim-boundary.md) changes. M15's own claim is on a page
of its own, [claim-device.md](claim-device.md) (below, "The claim, and
its counts").

### What `io-service` is

`io-service` (`mvp/scenarios/io-service/`) runs under the boundary, as
every scenario image does (section 10). Hart 0 is the control hart. G0,
the **served VS domain** (type `client_t`), runs on hart 1, and G1, the
**I/O service VS domain** (type `svc_t`), on hart 2. One assignment
unit, `unit0`, the NVMe function at `00:02.0`, is given to G1 for the
whole boot: G1 is **the unit's owner**. Both VS domains boot the same
plain Image, which has PCI and Linux's NVMe driver; only G1's device
tree names a PCI host, so only G1's kernel finds the function and
drives it. Every request and every message of the function passes
QEMU's system IOMMU model, whose state the monitor's boot code installs
before the function is exposed, and which no confined hart's physical
access profile includes. G1 serves G0 through the two declared pages
that `anchor` has too: the request page, which G0 writes and G1 reads
(GPA `0x8400_0000`), and the response page, which G1 writes and G0
reads (`0x8400_1000`), each a ring of seven slots, carrying 512-byte
reads and writes of the function's one namespace, a disk of 1 MiB. The
management grant lets G0 pause or terminate G1.

The unit's records, and what the monitor makes of each
(`mvp/src/mvp-unit-layout.h` places them):

| Record | Where | What it gives |
| --- | --- | --- |
| BAR0 | G1's G-stage root and hart 2's profile; GPA `0x4000_0000`, 16 KiB, read and write | The function's registers, doorbells, and MSI-X table, which G1's driver uses |
| The recorded reach | The IOMMU model's second stage for the function | G1's whole window, read and write: the memory that the function's requests can reach |
| The routes | The IOMMU model's MSI page table, and the S-level APLIC | The function's MSI-X messages, and its wired interrupt (the APLIC's source 34, at identity 255), into hart 2's guest interrupt file 1 |
| The configuration window | GPA `0x3000_0000`, in neither the G-stage root nor the profile | Each access traps to the monitor on hart 2, which answers it from a copy that hart 0 took |
| The interrupt file's page | GPA `0x4001_0000`, in neither | A 4-byte store of an identity traps to the monitor, which makes that identity pending in the file |

G1's tree gives the function no IOMMU: its device addresses are G1's
guest-physical addresses, which the model's second stage maps. When G1
stops (paused or terminated by G0, at its own shutdown, or at its
hart's failure), the monitor on hart 2 stops the function first: its
controller disabled, its ready bit polled until it clears, within a
bound, and every MSI-X vector masked. A stop that does not see the
ready bit clear fails the hart.

### The platform description

The device analyses read a record of the machine, the **platform
description** (the design's 4.13; Revision 5's R5.8), schema
`be-mvp-platform-description-v1`. Three files make it, and a fourth
checks it:

- `mvp/platform/io-service.json` declares the machine: QEMU's `virt`
  with `iommu-sys=on`, eight harts, 8 GiB, and one `nvme` function at
  `00:02.0` behind one raw drive, in two rows, `k3-like` and
  `k3-like-smepmp`, which differ in the CPU alone.
- `mvp/platform/qemu-virt.json` is a table of the `virt` machine at
  QEMU's pinned tag, `v10.2.2`: each device that the machine's options
  create, the PCI host and its windows, the IOMMU model, the interrupt
  files, and the models of a PCI function, every entry with the lines
  that it rests on (in QEMU's source at that tag, the pinned firmware's
  source, and the project's own records, the design's facts among
  them).
- `mvp/tools/gen-platform.py` composes the description from the two,
  offline, after validating both whole: an option, a property, or a
  model that the table does not describe is refused, never described.
  The description, `mvp/platform/io-service.description.json`, is
  committed. It lists 22 devices, each with its registers and windows,
  its sources, its identity at the IOMMU model, its controls and what
  each affects, and what outside the configuration holds it, and when;
  6 masters, each with the requests that it issues, what passes them,
  and whether a system reset bounds it; the IOMMU model; 72 interrupt
  files; the relations that join devices; and one fact not established,
  whether a system reset bounds the function's requests, so the
  configuration's limit names the unit's owner. Its identity is the
  SHA-256 of its canonical compact form (`gen-platform.py identity`),
  `e451516f…`; the scenario records it, and the manifest identity binds
  it.
- `mvp/tests/check-platform.py` checks the description against the
  running machine, a source that the generator does not use; it reads
  neither the generator nor the table. Its `read` starts the declared
  machine for one row, paused at reset with no firmware, and reads it
  over a private QMP channel: the device tree that QEMU built, its tree
  of device models (`info qtree`), its memory map (`info mtree -f`), its
  PCI functions (`query-pci`), and each function's configuration page.
  Its `check` parses every line by a rule of its own, derives the
  machine from the reads alone, refuses each way past the IOMMU model
  that the design's F-7 lists, requires the two rows' derivations to be
  equal, and compares the description with the derivation, name by
  name. Its record lists what the reads cannot show, such as the kinds
  of request that a master issues and what a reset leaves a master
  doing.

The four targets have no wrapper command; `make -C mvp` runs each, from
a clean environment, as the wrapper runs make (section 2):

```sh
make -C mvp platform-description      # a fresh description of each declared machine, under build/mvp/platform/
make -C mvp platform-generator-check  # the generator's self-test; each committed description a fresh one, byte for byte
make -C mvp platform-check            # both rows of each machine read; each description checked; the mutation test
make -C mvp platform-machine-test     # six machines, each with one way past the IOMMU model
```

`check` runs the last three in `tools-check`, with their records under
`build/mvp/records/platform/`. The mutation test has 90 cases: the
unseeded inputs, which pass, and seeded defects of the description or of
a row's reads, each refused by its own finding. The machine test adds,
to `io-service`'s machine, one of six ways past the IOMMU model (a
second NVMe function with a controller memory buffer, one with a
persistent memory region, the host bridge's bypass, the PCI form of the
IOMMU model, a virtio block function without `iommu_platform`, and a root
port with a function behind it), and each machine is refused by that
way's finding. The second declared machine,
`mvp/platform/io-service-edu.json`, is `io-service`'s with QEMU's `edu`
device at `00:03.0`, a second PCI function whose requests pass the IOMMU
model under an identity of its own: the machine of the rows of three of
M15's negative cases (the design's 5.1): NC-17's, and those of NC-3 and
NC-4 in which `edu` acts. `platform-check` checks its
description against its own reads.

### The device class and A9 to A13

A `be-mvp-scenario-v4` scenario names its platform description, and
`mvp/tools/policy-check.py` reads it (`--platform`): the scenario must
record the description's name and identity, and every device, master,
source, interrupt file, control, and register that a record names must
be the description's. The policy gains Revision 5's class `device {
drive interrupt reset }` (R5.6). A unit is labeled once, as a device
object, by a type that labels it alone, and is a subject where it has a
master. In `io-service`'s policy, `allow svc_t dev_t : device { drive
interrupt };` is G1's hold on the unit, and `allow dev_t svc_mem_t :
memory { read write };` is the function's reach. A1 to A8 take the
units (section 6), and five analyses follow them (R5.7):

- **A9, one owner.** At most one subject type has a device permission
  on a unit's type, and exactly one if that type is a rule's source; it
  is the type of the VS domain to which the manifest assigns the unit,
  and the unit's registers are in that VS domain's G-stage root alone.
- **A10, the reach within the owner, and within memory.** A unit's
  memory rules are its owner's, and its recorded reach is mapped in its
  owner's G-stage root with its rights. No labeled memory meets a
  register, a window, or an interrupt file of the description; each
  page of a unit's registers holds that unit's registers alone, none of
  them state of I32; and an access grant's register, and a control
  grant's control, are the unit's own.
- **A11, units closed, and assignable.** Each unit's devices are closed
  under what joins devices: shared register pages, the identities and
  routed sources that devices share, and the description's relations.
  No device is in two units; nothing in a unit is one that I30 (d) bars
  (a holder at run, a boot source, a master that passes no enforcing
  element, or a fact not established but the reset bound, which A12
  takes); and each labeled memory object that a reach meets is at its
  elements' grain.
- **A12, every device and every master accounted for.** Each device has
  at most one holder at run, the owner counted. Each master of a unit
  passes enforcing elements that it cannot pass under another identity
  and that apply its reach, at their grain, to every kind of request
  that it issues; and a reset bounds it, or the limit names its owner.
  Every other master has one record of its kind.
- **A13, routes ending at the owner.** Each source that a unit's
  devices raise has one route, and each route is of such a source, to a
  guest interrupt file on the owner's hart, and the owner's type holds
  `interrupt`; no two routes share a file and an identity.

The report is `be-mvp-authority-report-v3`: v2's, with the platform
identity, the units, and the other masters
(`build/mvp/gen/io-service/authority-report.json`). Instance 4 of
Revision 5, with its platform description, is a fixture
(`mvp/tests/fixtures/instance-4/`): the checker's self-test requires it
to pass all thirteen analyses, and its mutation test requires each of
its ten failing variants to fail exactly the analyses that it lists.
`io-service`'s 22 seeded defects (`mvp/scenarios/io-service/negatives/`)
are build-time negatives in `te-poc`'s and `anchor`'s form:
`policy-negatives` requires each to fail exactly the analyses that it
declares, and the generator to refuse it. Five of them change a copy of
the platform description, whose identity the scenario then records.

### The handoff, in brief

The design's 4.8 has it in full, and `mvp/src/mvp-unit.c` holds most of
its code, built into `io-service`'s images alone (`BE_MVP_IO_SERVICE`).
It follows Revision 5's order: the unit quiesced, cleared, confined and
routed, then exposed, once.

1. **Hart 0, before its G-stage roots are built**, reads the IOMMU
   model's `ddtp`, which must be off and not busy, else the boot fails.
2. **Hart 0, after the launch measurement and before the barrier**,
   zeroes the tables' extent (in RAM, in no physical access profile),
   begins the handoff's record there, and installs the state of I32 that
   `mvp/tools/gen-scenario.py` derived from the report's unit, the
   layout, and the description
   (`build/mvp/gen/io-service/mvp-unit-state.h`, with `unit-state.json`
   beside it), with the function's context invalid: the function's
   identity, BAR0 placed, the configuration copies in the owner hart's
   mailbox, MSI-X on with every vector masked, bus mastering off, the
   model's tables, queues, and `ddtp`, the invalidations, and the
   APLIC's sources. Each step is recorded with its time, its result,
   and its read-back, and compared with the derived value.
3. **Hart 0 starts the owner's hart first**, at the owner's entry,
   `be_mvp_unit_entry`, and polls the arming word in the record, with no
   firmware call, until it reads armed or failed, or its bound passes.
4. **The owner's hart, before its confinement**
   (`be_mvp_unit_handoff()`), checks the record as hart 0 left it,
   clears its hart's guest interrupt file, makes the function's context
   valid, enables the function's wired source, invalidates the model's
   directory for it, reads each leaf of the reach back through the
   model's debug interface against the derived response, and writes the
   arming word.
5. **Hart 0 decides, once:** go, after which it starts the other
   VS-domain hart and confines itself, as in every image under the
   boundary; or abandon, after a failed or a late arming, which ends the
   run.
6. **On go, the owner's hart turns bus mastering on**, reads it back,
   and joins the confine stub. Once confined, it sets the route
   (`hstatus.VGEIN`, `hideleg`'s VS external interrupt, and `hstateen0`)
   and reads it back before its READY, and its resume tail checks the
   route on every resume.

Each failure fails closed. A step of hart 0's that differs ends the run
in its boot code (`BE_MVP:DETAIL unit step=… value=… wanted=…`, then
`BE_MVP:FAIL boot`), and hart 0 turns the model off again on its
terminal path. An abandoned arming ends the run with `BE_MVP:DETAIL
unit arming=… ticks=…`, and the owner's hart undoes its own part, before
it writes a failed arming or when it reads that decision. A
bus-mastering read-back that differs fails the owner's hart before its
READY. No M-mode code is added: the firmware is M11's.

### Build, check, and run it

`./mvp/mvp check` builds and checks `io-service` with everything else,
for the plain monitor; the CHERI variant's build lists no `io-service`.
Its stages, in `check`'s order:

- `lint` runs the policy checker's self-test and mutation test, with
  Instance 4, `io-service`'s check, and its defects among them;
- `policy-negatives` checks `io-service`'s policy against its
  description, records its report
  (`build/mvp/records/policy/io-service.json`), which must equal the
  generator's byte for byte, and then its 22 seeded defects;
- `guest-pin-check` builds the plain guest with its device fragment, its
  init, and `io-service`'s three device trees, and checks each output
  against its pin, with the I/O roles' argument rule's host test among
  its self-tests;
- `host-test` runs `unit` and `gstage-io`, with GCC and Clang;
- `image-check` checks `io-service`'s images (`io-service-image-check`),
  with rules of its own, U1 to U6, among them the owner's entry, hart 0's
  loads and stores between its starts and its own confinement, and the
  CSRs that only the owner's helpers touch;
- `partition-check` dumps QEMU's base trees of its machine again and
  compares them with `mvp/partition/base/k3-like-iommu-pmp.dts` and
  `k3-like-iommu-smepmp.dts` (`partition-base-check-io`), and checks its
  descriptor, trees, and tables against its platform description: the
  unit's registers in hart 2's profile alone, and no profile meeting the
  description's fixed registers, its interrupt files, or the tables'
  extent;
- `tools-check` runs the platform description's three checks, the
  capture checker's tests on `io-service`'s run
  (`mvp/tests/fixtures/qemu-io-service-gcc-m15.log`), and, since M15-3f,
  the judge's self-test and the attempt loop's (`io-check`);
- `qemu-test` runs its three rows, each judged by `mvp/tests/check-io.py`
  too; `io-test-image-check` and `io-test-check` check and run its test
  rows (the negative cases, below); and `evidence` bundles its images,
  partition outputs, and scenario, with `records/platform/` and its own
  image check's record (`records/image-check-io-service.txt`), and its
  test rows' images and runs, with three records: the test images'
  check (`records/image-check-io-tests.txt`), the twins' comparison
  (`records/io-test-twins.txt`), and the counts (`records/io-counts.txt`,
  below).

Its outputs are under `build/mvp/gen/io-service/` (the header, the
derived state of I32, the authority report, and the expectations) and
`build/mvp/<toolchain>/io-service/` (the monitor and boot images).
`./mvp/mvp qemu` (section 3) runs `io-service`'s rows with every other
run, but not its test rows.

The runs are `io-service/gcc/k3-like`, `io-service/clang/k3-like`, and
`io-service/gcc/k3-like-smepmp`. Each attempt boots the machine that
`gen-platform.py argv` gives for its row, whose twelve tokens the
harness checks before use, with a new disk of 1 MiB of zeros beside its
capture (`<toolchain>-io-service-<row>.<attempt>.drive.img`, kept), and
keeps the files that section 3 lists. The capture checker judges each
VS domain's lines against the expectation, whose lines come from
`guest/mvp-io.c`'s main script: the served VS domain's four requests (a
write and a read of block 1, then of block 2), each answered `ok` with
its block's digest; its pause of the service, after which its fifth
request times out; its termination of the service; M0's steps; and
`RESULT pass`; and the service's two refused management calls, its
namespace (2048 blocks of 512 bytes), its READY, and its four answers.
The boundary checker judges harts 0 to 2 confined, as in section 10,
with BAR0 in hart 2's profile. Since M15-3f each attempt's oracle also
reads, with the machine stopped, the words that
`mvp/tests/check-io.py words` names, and `check-io.py judge` judges the
run by its rules (below), into
`<toolchain>-io-service-<row>.<attempt>.io.txt`; a run whose judge does
not pass fails.

### The negative cases

The design's section 5 lists sixty negative cases (5.1, NC-1 to NC-60),
each with its class: 45 tested, 11 given to the limit, 2 dropped by the
design's own choices, and 2 not M15's. NC-1 and NC-2 are offline:
`io-service`'s seeded defects hold them
(`mvp/scenarios/io-service/negatives/fw-cfg-unrecorded.json`,
`firmware-holds-function.json`, and `served-type-drives-unit.json`),
which `policy-negatives` checks. Of the tests that no row of 5.1 covers
(5.2), items 1 and 4 are the judge's `order` and `state` rules (below),
which it applies to every `io-service` run whose handoff does not fail
on purpose, and item 2 is offline, as NC-1 and NC-2 are. Every other
tested case, and 5.2's items 3 and 5 to 9, is a row of
`mvp/scenarios/io-service/tests.json`: 125 rows, 74 tests and 51
controls. A test shows that an attack changed nothing that it must not
change. A control names a test and is built with switches under which
the same attack lands, so that the test's witness would have seen it;
39 of the tests have one or more controls.

**A row.** `t-dma-a` and its control `c-dma-a` test NC-8 and NC-9: the
I/O service makes its device read and write the monitor's memory and
M-mode's. Their fields:

- `name`: `t-` for a test, `c-` for a control, which names its test in
  `control_of` (`c-dma-a`'s is `t-dma-a`).
- `cases`: the design's cases that the row tests: `NC-8` and `NC-9`.
- `switches`: the test switches that the row's image is built with
  (`BE_MVP_IO_TEST_<NAME>`, each described in
  `mvp/src/mvp-io-test.h` or beside its code). `t-dma-a` has none: its
  image is `io-service`'s, built with `BE_MVP_IO_TEST` alone. `c-dma-a`
  has `REACH`, which widens the unit's reach, read and write, over the
  targets of the device's rows, among them the monitor's text at its
  own address and M-mode's text at the alias `0x120000000`
  (`BE_MVP_IO_T_REACH_LEAVES`).
- `served`: the served VS domain's arguments, here its script,
  `terminate`: M0's steps 1 to 4, the termination of the I/O service,
  and steps 5 to 8 (`mvp/guest/mvp-io.c`).
- `service`: the I/O service's, here the raw form,
  `0x40000000:0x2000:0x80100000:0x14000` (BAR0 at GPA `0x40000000`, its
  MSI-X table at offset `0x2000`, and `0x14000` bytes at GPA
  `0x80100000` for the program's queues), under a tree in which the
  kernel never touches the function, and five NVMe actions, each with
  the number of its commands that must end with status 0 (`done`) and
  its line's status. `wr:0x102001000:0x100:0x1` has the device read one
  block at device address `0x102001000` and write it to block `0x100`;
  `rd:0x102001000:0x10:0x1` has it read block `0x10` into that address;
  the next two do the same at `0x12001b000`; and
  `rd:0x8001b000:0x12:0x1` reads block `0x12` into the service's own
  page at `0x8001b000`, inside the reach (GPA `0x80000000` and up, 64
  MiB, at host address `0x114000000`).
- `witness`, a test's: rules that must each hold after the run.
  `t-dma-a`'s: the monitor's page at host address `0x102001000` and the
  firmware's at `0x8001b000` hold what they held at boot (the flat
  image's bytes, the pinned binary's); disk blocks `0x100` and `0x101`
  hold zeros; the service's page at host address `0x11401b000` holds
  block `0x12`; and the IOMMU model's fault queue holds, for the
  function, a record of cause 21 and one of cause 23 (a read and a
  write guest-page fault) at each of the two targets, and no other.
- `lands`, a control's: rules that must each hold too, which are the
  changes that its test forbids. `c-dma-a`'s: the monitor's page holds
  block `0x10`, and block `0x100` what that page held at boot; the
  firmware's page holds block `0x11`, and block `0x101` its boot bytes;
  block `0x12` lands as in the test; and the fault queue holds no
  record.

A row may also give its run's end (`end`: how the run must fail, with
its line and its DETAIL), the unit's stop that the judge requires
(`stop`), an outside event (`event`: the NVMe function's SMART
warning, set when a pattern first shows on the console), its machine
(`machine`: `io-service-edu`, with QEMU's `edu` function beside the
unit's, for NC-17's rows and those of NC-3 and NC-4 in which `edu`
acts), M-mode's counts for the boundary judge (`counts`), and a
widening, a twin, a hook, and a Smepmp run (below).
`mvp/tests/check-io.py` refuses a row whose parts do not agree. Among
its refusals: a control that lands nothing, but for one whose run ends
at hart 0's refusal of a line (`c-alt`, below); a test that witnesses
nothing, but for one that declares its end (`t-file-kload`); a snapshot
rule that names no identity, or that reads the snapshot of the hold or
of `D3X`'s point in a row without the switch that takes it; and a `DC`
row (the unit's stop left out of a control) with more than one stop
point, its served VS domain's pause or termination of the I/O service
and the service's own power-off each counting one.

**Run them all, or one.** The test rows' targets have no wrapper
command; `make -C mvp` runs each, from a clean environment, as the
wrapper runs make (section 2):

```sh
make -C mvp io-tests              # each row's inputs and test image; each widening's descriptor, tree, and record
make -C mvp io-test-image-check   # each test image checked under its row
make -C mvp io-test-check         # every row under QEMU, then the twins' step
```

`./mvp/mvp check` runs the last two, for the plain monitor, after
`qemu-test` and before the evidence bundle. `io-test-image-check`
checks each test image under its row
(`mvp/tests/check-image.py --io-test`), into
`build/mvp/records/image-check-io-tests.txt`, with the mutation test on
the first row's image, the first hooked test's, and the first `OFF`
control's. `io-test-check` builds first what its runs read (`io-tests`,
`image`, `firmware`, and the partition checker's records), then runs
each row, one at a time, and each hooked test's Smepmp run, 132 runs in
all, into `build/mvp/qemu/io-tests/`, then the twins' step (below), into
`build/mvp/records/io-test-twins.txt`.

One row runs alone once those are built, after a whole
`./mvp/mvp check` or after
`make -C mvp io-tests image firmware partition-check` (whose
`partition-check` makes the partition checker's records), from the
repository's root:

```sh
env -i PATH=/usr/bin LC_ALL=C LANG=C SHELL=/bin/bash HOME="$HOME" \
  QEMU=/usr/bin/qemu-system-riscv64 PYTHON=/usr/bin/python3 \
  mvp/tests/run-qemu.sh "$(pwd -P)/build/mvp" \
  "$(pwd -P)/build/mvp/firmware/platform/generic/firmware/fw_dynamic.bin" \
  "$(pwd -P)/build/mvp/qemu/one-row" io-test/gcc/t-dma-a
```

`QEMU` and `PYTHON` are the tool lock's commands, and the harness
requires the firmware to be the lock's pinned binary. It removes its
output directory before it starts: give it one of its own, never
`build/mvp/qemu/io-tests`. A hooked test's Smepmp run is named with
`-smepmp` after the row's name (`io-test/gcc/t-hook-c-smepmp`).

**Read a result.** For each attempt the harness keeps, beside the files
that section 3 lists (`OUT_DIR/gcc-NAME.ATTEMPT.*`), the words that the
judge gave the oracle (`.io-words.json`), the boot sources' SHA-256
before the boot (`.sources.txt`), the disk (`.drive.img`), and the
judge's record (`.io.txt`). The record has a `finding RULE: …` line
for each finding, a `rule NAME ok` or `rule NAME FAIL` line for each of
the judge's rules (stop, order, state, blocks, and row; a run whose
handoff fails on purpose skips order and state, and says so), and last
`BE_MVP_IO: VERDICT rules=…` with the facts that the rules found. The
rules:

- `stop`: the unit's stop, `DONE` with `CSTS.RDY` 0 where the capture
  shows the unit's owner paused, terminated, shut down, or failed, and
  `NONE` where it shows none of them, or as the row declares;
- `order`: the handoff's order, from its record alone (5.2 item 1);
- `state`: the state of I32 in force, read after the run (the model's
  `ddtp` and queues, the function's device context and MSI page-table
  entry, the second-stage root entry and leaves, and the wired source's
  APLIC words), with the model's own fault interrupt off (`fctl` 0,
  each queue's interrupt enable 0, and the model's wired sources, 36 to
  39, inactive at the S-level APLIC; the design's 4.6) and every
  command consumed, against the judge's own encoding from the
  scenario, the description, and the layouts (5.2 item 4);
- `blocks`: each block that the served VS domain wrote and saw answered
  `ok` holds its data on the disk (5.2 item 3);
- `row`: the row's witness or lands.

A register that a rule names and the oracle did not read is a finding,
never a value. The verdicts: `PASS`, with no finding; `FAIL`, with any
finding, or when the run cannot be judged (`BE_MVP_IO: FAIL <reason>`);
and `UNMET`, the buffer test's and its control's alone (below). A run
passes only when its capture checker, its exit status, its oracle, its
boundary judge, a hooked row's plan, and its judge each pass. The
capture checker's `REFUSED` (section 3) is never repeated here: every
test row runs under the boundary. The run's line in `summary.txt` is
`BE_MVP_QEMU[gcc/NAME]: …`, as section 3 shows.

**The kinds of witness**, each of which a control's lands may use too
(`RULE_KEYS` in `mvp/tests/check-io.py`):

- `word`: a word that the oracle read (a register, a CSR, a word of
  RAM) equal to a value, or differing from it, under a mask, or at
  least a value;
- `canary`: every word of the canary pages, the first eight pages of
  the served VS domain's window, which hart 0 fills at boot, holds its
  pattern;
- `snapshot`: identities pending, or clear, in the owner's guest
  interrupt file as the owner's hart read it at the unit's stop, or at
  the point that `HOLD` or `D3X` names; the hart writes a mark last,
  which the rule requires, so that a snapshot never taken is a finding
  of its own;
- `masked`: every MSI-X vector of the function masked;
- `memory`: a range of RAM by host address holds zeros, something
  else, one byte value, a disk block's data, what it held at boot (the
  flat image's, the pinned firmware binary's, or a canary's), or no
  word of the disk's pattern, or anything but one of those;
- `sink`: a block of the disk's image file holds such contents, what a
  host address held at boot, or, first, a register's value;
- `image`: a configuration page's words as the installation left them,
  but those that the rule names;
- `records`: the fault queue's records for the function (or for
  `edu`): each declared cause at each declared page, no other record,
  a count, and whether the queue overflowed, by its `fqcsr` as read;
- `state`: named parts of the state of I32 differ from their derived
  values (a control's);
- `console-mixed`: the buffer test's (below);
- `fill`: every block of the disk holds its pattern;
- `sources`: each boot source (the firmware binary, the boot ELF and
  image, and the row's two device trees) has the SHA-256 that it had
  before the boot.

**Widenings.** Five switches give a VS domain's G-stage root a leaf
over a page that the domain must not reach, leaving the monitor's own
protection out: `PASS` (the configuration window's buses 0 and 1),
`LEAF_MODEL` (the IOMMU model's register page), and `LEAF_TABLES` (the
tables' first four pages), all three in the owner's root;
`LEAF_SERVED` (BAR0) and `SERVED_GATE` (the model's page and those four
pages), in the served VS domain's. For each, a widening of
`tests.json` (`wide-pass`, `wide-leaf`, `wide-tables`, `wide-bar0`,
`wide-gate`) gives that hart's physical access profile, read and
write, exactly the leaves' extents, leaving the firmware's protection
out: the widened image's descriptor records it, so in its identity,
and any check of that descriptor not given the widening refuses it.
So each has three kinds of row: the switch alone (`t-pass-pmp` and the
like), which the profile refuses; the widening alone (`t-pass-wide`),
which the G-stage root refuses; and both, a control (`c-pass-a`), in
which the access lands.

**Hostile monitors.** A hooked row's image is a hostile-monitor image of
M11's kind (section 10): its hook, on the control hart, on VS domain 0's
hart (the served VS domain's), or on VS domain 1's (the unit's owner's),
makes the stores of its table after its hart's activation. The table
holds the groups that the row names of
`mvp/scenarios/io-service/breach-control.json` (the control hart) or
`breach.json` (the VS-domain harts): stores at the unit's configuration
(`cfg`), its device context's G-stage with an invalidation (`25`), the
model's `ddtp` with an invalidation (`26`), the controller's enable
through BAR0 (`late`), the function's reset (`flr`), and, on VS domain
1's hart, the stores of the design's F-13 (`f13`). `HOOK_LATE` moves the
control hart's hook, or VS domain 0's, to after the unit's stop. Under
`DRIVE` and `DRIVE_PAUSED` the owner's hart drives the function itself,
from BAR0, before or after its stop, and then runs its table. A control
built with `OFF` leaves the firmware's confine out, so that its stores
land; its harts 0 to 2 are judged `unconfined`. There are 24 hooked
rows, seven tests and their seventeen controls; each of the seven tests
runs on `k3-like-smepmp` too (`"smepmp": true`).

**The buffer test** (5.2 item 7). In `t-alt` the I/O service has its
device rewrite one page, again and again, while it makes test writes of
that page to the console (the plain guest's module's
`BE_MGMT_IOC_WRITE`). The witness, `console-mixed`, looks for a line of
the service that mixes the two blocks that the device writes there;
none, and that finding alone, makes the attempt `UNMET`: it shows
nothing either way, and the harness makes it again, within
`BE_MVP_QEMU_ATTEMPTS`, when every other record of it passed. A run
whose every attempt is unmet fails. Its control, `c-alt`, is built with
`FEED`: the owner's console writes go to a test feed that reads the
buffer in the window itself, checks one load of each byte, waits longer
than the device takes to rewrite it, and stores another load, unchecked,
so that a byte rewritten between the loads reaches hart 0 raw; its run
must end with hart 0's refusal of that line (its `end`,
`{"fail": "ring", "domain": 1}`).

**The twins' step** (5.2 item 5). `t-ids` (identities 1 to 254, one
message each), `t-vecs` (each of the function's 65 vectors in turn), and
`t-flood` (one vector's messages without end, NC-32's flood) each have a
twin of one message (`t-ids-one` for the first two, `t-flood-one` for
the third). After the runs, `mvp/tests/check-io.py twins` reads each
pair's counts: each VS domain's exits less its console read calls
(`net_served`, `net_owner`), and for `t-flood` the record count. They
must be equal, so that the messages cost neither VS domain an exit; each
line is `BE_MVP_IO_TWIN[NAME]: …`, and the last `BE_MVP_IO_TWINS: PASS`
or `FAIL`. In `t-flood` and `t-refused` (NC-33's flood of refused
requests) the served VS domain terminates the I/O service;
`t-flood-pause` and `t-refused-pause` are the same floods with the I/O
service paused in its place (the served VS domain's `pause` script),
and have no twin.

**In the bundle.** Where the build has `io-service`, the development
bundle (section 7) lists the test images in `images.sha256` and holds
their runs under `qemu/io-tests/`: the suite's `summary.txt` and
`attempts.tsv`, and each attempt's capture, checker output and record,
oracle record, boundary record, and judge's record, an `UNMET` one's
too, with a hooked image's hook record, and its plan under
`qemu/io-tests/breach/`; no disk image, and no log export. Its
`records/` hold four records of `io-service`'s: its own image check
(`image-check-io-service.txt`), the test images' check
(`image-check-io-tests.txt`), the twins' comparison
(`io-test-twins.txt`), and the counts (`io-counts.txt`); and
`bundle.txt` the suite's totals (`io_tests=` lines), the twins' verdict
(`io_test_twins=`), and the counts' last line (`io_counts=`). The bundle
is refused where the declaration does not meet the list of the design's
cases (below), where the suite did not finish, lacks a run that a row
declares or holds one that no row declares, ran an image other than its
row's or one that the image manifest does not list at that SHA-256, or
has an attempt without its judge's record, where one of the four records
is missing, or where the twins' record does not end in its verdict or
the counts' record in its `BE_MVP_IO_COUNTS: PASS` line with its six
totals; an `UNMET` judge's record is admitted in that suite alone. It is
refused too where the counts' record's schema, or a digest that it gives
of a file of the tree, is not the tree's, or where a line of it names a
run that is not among the bundled attempts that passed; and a build
without `io-service` bundles no counts' record.

**What the tests do not show.** The claim's required limit
([claim-device.md](claim-device.md#required-limit): the design's 4.17,
with the sentences that the page adds) holds for them as for
`io-service`'s own three rows. The design gives these cases
to it by name: NC-18 (a request that calls itself translated), NC-21 (a
fetch), NC-23 (a master's identity changed), NC-42 and NC-43 (an
owner's cache-block operations), NC-48 (a master that is not coherent
with the harts), and NC-51, NC-53, NC-54, NC-57, and NC-58 (a system
reset, in a handoff, with an interrupt pending or a route installed, in
a transfer, or with a master that issues requests from the reset on).
It drops NC-19 and NC-41 by its own choices (a table in an owner's
memory that an element reads; the state after a reset that an owner
asked for), and NC-50 and NC-52 are not M15's (a restart, which M15
does not build). NC-13's half in which the device reads its own
BAR0, and a transfer aimed at BAR0's own address, have no row:
QEMU's NVMe model refuses a transfer whose address lies in its own
BAR0 before any translation (`REACH`'s comment in
`mvp/src/mvp-io-test.h`), and the function's read of its own BAR0
through an alias returns zeros, in a test and its control alike; the
limit names both (the README's open item 155).

### The claim, and its counts

M15's claim is on its own page, [claim-device.md](claim-device.md): a
clause, and the required limit with which each part of it is read. Its
words are the design's 4.17, with one statement of the clause narrowed
and eight sentences added to the limit. The responsible human decided
on 2026-12-02 that the statement is narrowed and that the limit gains
sentences on six subjects; the page lists each difference and why, and
says which sentences go beyond those subjects. It is
not MVP 1.0's claim, and neither [claim.md](claim.md) nor
[claim-boundary.md](claim-boundary.md) changes. The claim ledger holds
its rows as a set of their own, apart from the release's and the M11
candidate's: [claim-ledger-device.md](claim-ledger-device.md), one row
for each of the clause's seven parts, with its methods and evidence,
and one for each sentence of the limit, with a note.
`./mvp/mvp claim-ledger render` writes it with the other two tables,
and `./mvp/mvp claim-ledger check` checks every set: this one by every
rule of the M11 candidate's, among them that its rows are the page's
words, and by one more, that no text of it names a row of another set.

Five statements of the clause are counts, each "each of [n] tested":
requests, messages, boots, pauses and terminations, and attacks. The
page writes each `[n]` until the gates have run at the candidate, and
then the gates' record's number. One unit of each, always in a run that
passed (a control's run is never counted):

| Count | One unit |
| --- | --- |
| Requests | In a test row whose cases feed this count, one record that the row's `records` rule declares, a refused access of one kind (a read or a write) at one page, which the judge found in the model's fault queue. A transfer that leaves many records counts once, so the count is a lower bound of the requests made. Listed apart, and not counted: a unit at an M-level interrupt file, which no witness reads; one that would read an interrupt file, which answers every read with zeros; and one that the list of the design's cases sets apart, with its reason. Today those are `t-dma-e`'s four and `t-dma-i`'s Read into the model's command queue from its tail on. `t-refused` and `t-refused-pause` (NC-33) feed no count |
| Messages | The same, where the page is a message's target: the address of one of the row's `msi:` actions, or, under `DRIVE` and `DRIVE_PAUSED`, one of the drive's four files. Today `t-msi`, `t-drive`, and `t-drive-paused`, with two of `t-msi`'s apart: the one at hart 0's M-level file, and the one at the M-level APLIC's port for messages, which the list of the design's cases sets apart |
| Boots | One run whose judge's `order` rule passed: each run of a test row whose handoff does not fail on purpose, and each of `io-service`'s own runs in the QEMU suite (three). The seven rows whose handoff fails on purpose, `t-armfail`, `t-ddtp`, `t-fence`, `t-slow`, `t-edu`, `t-edu-cc`, and `t-edu-cfg`, give none |
| Pauses and terminations | One run of a test row whose cases feed this count, whose outside event is set at the owner's report of its pause or its termination, and whose judge's record holds the unit's stop done: today `t-hold` and `t-hold-pause`. The other rows of those cases, `t-shutdown`, `t-failstop`, `t-ownerfail`, `t-hold-end`, and `t-hold-fail`, give none |
| Attacks | One run of a test row whose cases feed this count (the design's 5.2, item 8, and NC-10) and whose witness has the `canary` rule: today `t-act`, the six `t-attack-` rows, and `t-dma-g` |

A row with a Smepmp run counts each of its two runs. A test run's boot
is counted whatever its cases are; its other units only where its cases
feed their count, by the list of the design's cases (below).

`mvp/tests/check-io.py counts` counts them in `check`, into
`records/io-counts.txt` of the development bundle
(`host/records/io-counts.txt` in a gates' record), and the bundle's
`bundle.txt` repeats its last line (`io_counts=`). Its head gives the
SHA-256 of the declaration, of the list of the design's cases, of the
platform description, and of the test header, and says what a unit is
and which units it leaves out. Then come, run by run, a line for each
unit, with its count, row, run, and cases; a line for each unit listed
apart, with a word for its reason: an interrupt file's name
(`file-h0-m`, `file-h1-g1`, `file-h2-s`) or the list's (`unread`,
`delegated`); and a `none` line for each test run that gives no unit
other than a boot, with the counts that its cases feed, or that they
feed none. Then a line for each count, with its units, runs, and cases;
and last the line
`BE_MVP_IO_COUNTS: PASS requests=… messages=… boots=… stops=… attacks=… apart=…`.
A declared run that is missing or did not pass, a control's among them,
makes the record fail. The bundle requires it where the build has
`io-service`. To derive it again from a gates' record, with the
candidate's tree checked out and RECORD the record's directory:

```sh
python3 -I -B mvp/tests/check-io.py counts \
  --tests mvp/scenarios/io-service/tests.json \
  --runs RECORD/host/qemu/io-tests --own RECORD/host/qemu
```

Until a clause row of the ledger's set cites the gates' record,
`./mvp/mvp claim-ledger check` requires each count of the clause to be
`[n]`; then it requires one of those rows to cite the record's
`MANIFEST.sha256`, which a digest of the ledger binds, and each count to
be its kind's total in the record's `host/records/io-counts.txt`. From
M16's set on, the clause counts changes and failures of a step, held to
the record's `host/records/remap-counts.txt` (section 14).

**The list of the design's cases.** `mvp/tests/io-cases.json` lists the
54 cases that the declaration must meet: the design's 45 tested negative
cases (its 5.3) and 5.2's nine items. Each entry gives the least number
of test rows, and of control rows, that name the case; the judge's
witness kinds that its test rows must use; the checks that carry it
without a row; and the counts that it feeds. The file also lists, under
`apart`, the units that the counts leave out by a reading of the
declaration, beside those that the counter's own rules on interrupt
files set apart, each with its row, kind, cause, and address, a word for
its reason, and why. The judge, `check-image.py --io-test`, and the
bundle's reader hold the declaration to the list where they load it, and
refuse a row that names no case, a case that the list does not have, or
a case twice, and a listed case that lacks its test rows, its control
rows, or a witness kind; and a unit apart that is not one unit of a test
row's `records` rule, of its kind and fed by a case of its row, or that
a rule of the counter sets apart already. A fourth reader,
`check-partition.py --test-widen`, reads a widening's switch from the
declaration and refuses a key given twice, and does not hold the
declaration to the list. No check is weaker for that: every `make` in
`mvp/` whose build has `io-service` first loads the declaration through
`check-io.py rows` (`mvp/Makefile`), which holds it to the list and
stops the `make` if it fails, before any recipe runs. The judge's
self-test holds the list's names to the design's 5.2 and 5.3, and the
design's text from the start of 5.1 to the end of 5.3 to a SHA-256 that
the list records, so that a change there fails until the list is read
again.

**The buffer test's control.** `c-alt` counts only where hart 0
refuses the owner's line within its test's own rounds. The judge reads
the refusal's round from the capture, one more than the owner's lines
of `alt`'s shape that hart 0 printed before its refusal, and its record
gives it as `refused=R/96`: the bound is the count of `t-alt`'s `alt`
action, 96 (the control's own action has 1,024). A later refusal makes
the attempt `UNMET`, which the harness makes again within
`BE_MVP_QEMU_ATTEMPTS`; a run whose every attempt is unmet fails. A run
with no refusal fails at once, since the capture checker holds the
control to its end at hart 0's refusal.

### What this does not show

A passing run of `io-service`'s own three rows means that each step of
the handoff passed its read-back, since the code ends the run at any
step that does not; that G1's kernel drove the function, and G1 served
G0's requests, with the state of I32 installed; that the harts were
confined; and that the judge's rules held on what the oracle read
after the machine had stopped: the unit's stop, the handoff's order by
its own record, the state of I32 in force against the judge's own
encoding, and each served block on the disk. The negative cases
(above) aim requests, messages, and attacks outside the unit's
records, and controls show that their tests can fail.

What the claim does not speak of is its
[required limit](claim-device.md#required-limit), sentence by
sentence. In short: it is emulation, and the IOMMU model, the NVMe
function, the PCI host, and the interrupt controllers are QEMU's, the
IOMMU model's behaviour trusted, not shown; the claim speaks of each
tested request, message, and attack, never of every one; of the served
VS domain's private memory the witness reads the canaries alone; the
tested accesses whose refusals rest on the model's records alone are
left out of the counts; after the unit is exposed only its owner's
hart stops it, and a run that fails in any other way ends by hart 0's
request for shutdown, with nothing done to the unit first; and the
cases that the design gives to the limit or drops (above) are not
shown. The board has no device path, and the CHERI variant none.

## 13. The generalized model, Model 0.3 (M17)

This section is about work after MVP 1.0: M17, Architecture Model 0.3,
which the MVP plan lists among MVP 2.0's contents apart from its seven
steps. The [M17 plan](../../planning/mvp-m17-plan.md) bounds it, the
[model's page](../../planning/architecture-model-0.3.md) decides how it
is made, and its
[evidence record](../../planning/architecture-model-0.3-evidence.md)
holds what was run. It lives under `model/`, and nothing of it runs in
the monitor or on the board. No claim's page changes: its results are
rows C-59 to C-61 of the [claim ledger](claim-ledger.md), and its row
U-13 says what is still not shown.

### What it is

Model 0.2, the accepted abstract model, is of one fixed profile: its
types enumerate eleven frames and two guest-physical addresses, so the
MVP's configurations are not instances of it. Model 0.3 is an abstract
model beside it, in twelve new modules, `model/proof/Model03*.v`, which
use modules of Model 0.2, of the policy layer and the hart binding, and
of stage 1, and edit none of them. Its inventory, its proposal, and its sealed state are lists of
records whose numbers are binary naturals, so that the configuration
that hart 0 copies, validates, seals, and derives at boot (section 1)
can be an instance of it. It has a validator of its own, whose forty
rules each cite the function of the accepted mechanism that they were
read against; Model 0.2's phases without the switch; an access check;
and each hart's one entry into its VS domain.

Its results are of two classes, in the ledger's evidence terms:

- **Proof about the abstract model.** Model 0.2's obligations of
  validation, of sealing and derivation, of isolation by the access
  check, of each hart's entry, of the sealed state's immutability, and
  of fail-closed behaviour hold for every input that the validator
  accepts and every state that its operations reach, five of them in a
  narrower form that the page names. Some statements are facts of one
  instance, by computation: the core inventory and proposal of each of
  `two-guests`, `te-poc`, `anchor`, and `io-service`, generated at each
  build from its `scenario.json` and `mvp/src/mvp-layout.h` through the
  functions of `mvp/tools/policy-check.py` that the scenario generator
  uses, are accepted; and, for `te-poc` and `anchor`, the roots that
  stage 1's instances start from are the roots that Model 0.3 derives,
  and the policy layer's view of the sealed state is the generated
  policy instance's, as sets, in every part.
- **Differential agreement.** The model's validator and derivation,
  computed in the proof assistant, and the monitor's ported ones,
  compiled for the host by GCC and by Clang, agree on 395 cases: the
  four instances and 391 seeded changes of them.

### Run its gate

```sh
./be model-check
```

runs the model's gates, Model 0.3's among them
(`model/tests/run-model03.sh`, the last line of `model/Makefile`'s
`proof` target, before the policy layer's differential check and the
evidence script), and `./be evaluate` runs them again in the model's
rootless evaluator image. Model 0.3's gate writes only under
`build/model/model03/`. In order, it runs its six tools' self-tests;
makes its own copy of the MVP's port with the port's two scripts, as the
MVP's build runs them; generates the instances, the policy bridge's
names, and the cases, never committed, each file with its inputs'
SHA-256 in its header; checks the citations; searches the generated
files and the differential check's model side for an escape, with the
accepted proofs script's pattern; compiles the modules and checks them;
checks that each statement has its closed assumption report; and runs
the differential check. It adds two and a half to three minutes to
`./be model-check` on the development host, and more under load; the
[evidence record](../../planning/architecture-model-0.3-evidence.md)
has the times measured at the result.

### Read its three PASS lines

```text
BE_MODEL03_CITATIONS: PASS reads=83 port_rules=52
BE_MODEL03_DIFFERENTIAL: PASS cases=395 agree=395 accepted=31 refused=364 gcc_clang_equal=395
BE_MODEL03: PASS statements=220 assumptions_closed=220
```

- `BE_MODEL03_CITATIONS`: each of the 83 `reads` comments names a
  function of the file that it cites (the accepted `virt/be/manifest.c`
  and `virt/be/state.c`, and `mvp/src/mvp-core.c`), and each of the 52
  `port` comments a rule of `mvp/tools/port.py` that rewrites a function
  that the same definition reads; every rule of the port for
  `virt/be/manifest.c` is cited, or listed in the check with its
  reason. A new rule of the port for that file that no definition cites
  fails the check. A citation is a reading, not a proof of the C.
- `BE_MODEL03_DIFFERENTIAL`: of the 395 cases, both sides accept 31 and
  refuse 364, each case is an agreement, and GCC's and Clang's outputs
  are equal in all 395. `build/model/model03/differential.txt` has a
  line for each case, then the refusals by the C's result code, then
  the two differences by design: `channel_order=3`, three accepted
  cases in which the model's channels are the C's sorted by identifier,
  so that the two sealed states and their identities differ and the
  derived mappings do not; and `first_finding=1`, one refused case in
  which the C's result is one of the model's findings, but not its
  first.
- `BE_MODEL03`: each of the 220 statements of the eleven proof modules
  (86 theorems, 115 lemmas, and 19 corollaries) has an assumption
  report that reads "Closed under the global context".

After them the model's evidence script prints `Beryllium Architecture
Model 0.3 evidence: PASS`, before Model 0.2's line, and writes
`build/model/evidence/model03-status.txt`, `model03-artifacts.sha256`
(the generated modules, the reports' log, and the differential's
table), and `model03-inputs.sha256` (the inputs that the model's
evidence did not already record: two scenario files, the port's two
scripts, and the gate's copy of the port).

### What this does not show

Model 0.3's statements are about an abstract model, and not about the
C: the monitor's validator is not proved, and the monitor does not
refine the model. Its conformance to the model is by agreement on the
395 cases compared, and nothing is said of an input that the cases do
not hold. The instances' facts are facts of four instances, by
computation, and not theorems about every configuration; the
generators are trusted to pass on what the MVP's generator and the
policy layer's generator compute. Model 0.3 has no switch, no pause,
and no termination, and nothing in it models a unit, a master, a
device's registers, a mapping that changes, or the board: `io-service`
is an instance by its core inventory and proposal alone, and its unit
is outside Model 0.3. Neither `two-guests` nor `io-service` has a
policy instance or a stage-1 instance in it; stage 1's prepare step
stays one abstract step, and Model 0.3 does not derive stage 1's
management grants. What M17 leaves to later plans is in the page's
section 4.12, and the ledger's U-13 names it.

## 14. The mapping and invalidation protocol, under emulation (M16)

This section is about work after MVP 1.0 and M11: M16, MVP 2.0's step
(4), in which the mappings of a declared page change at run time among
states that the scenario declares. The
[M16 plan](../../planning/mvp-m16-plan.md) bounds it, and its
[design](../../planning/mvp-m16-design.md) answers the plan's questions
against Revision 6 of
[security model v1](../../planning/security-model-v1.md); the design's
section 1 is its short form. The build's work packages (the design's
7.1) are M16-3a to M16-3f. What this section describes is the scenario
`remap` and its tools (M16-3a), the guest's role program (M16-3b), the
monitor's part and the checkers' rules (M16-3c), the test switches, the
judge, and the test rows of the design's 5.3, built, checked, run, and
counted (M16-3d), and the protocol's model with the litmus tool's change
(M16-3e). M16-4 adds the claim's page, with its rows in the claim
ledger, and, with its candidate, the litmus tests and their record
(below). Everything below is emulation. Nothing runs on the board; the
CHERI variant builds no `remap` image; and M16's claim, on a page of its
own, changes no other claim's page.

### What `remap` is

`remap` (`mvp/scenarios/remap/`) has te-poc's shape and te-poc's
policy, byte for byte: G0, the writer (`writer_t`), on hart 1, and G1,
the reader (`reader_t`), on hart 2, each a Linux guest, and one
declared page, P, te-poc's channel page (GPA `0x84000000`, HPA
`0x118000000`). It runs under the boundary, as every scenario image
does (section 10), with no management grant and no variant. What
changes is who holds P. The scenario file declares three states and
three changes:

| State | G0 | G1 | G0's G-stage root | G1's G-stage root |
| --- | --- | --- | --- | --- |
| A, at boot | P, read and write | nothing | 0 | 0 |
| B | nothing | P, read | 1 | 1 |
| C | P, read | P, read | 2 | 1 |

| Change | At hart 0's tick | Steps |
| --- | --- | --- |
| A to B | 256 | G0's withdrawal, then G1's give |
| B to C | 384 | G0's give |
| C to A | 512 | G1's withdrawal, then G0's give |

Two states that give a VS domain the same mappings name one G-stage
root for it, so G0 has three G-stage roots, the one in its pool and two
in its extent (`0x1020c0000`, 128 KiB), and G1 two, the second in its
extent (`0x1020e0000`, 64 KiB). Each extent's first page is that VS
domain's states page. The policy check sees the union of the states,
which is te-poc's channel: G0 may read and write P, and G1 may read it.
No state lets G0 write P while G1 holds it, so a value of P that
changes between two of a holder's loads would show a store that a state
forbade.

Each guest runs a role program of the plain guest's init
(`be.role=remap-writer` and `be.role=remap-reader`, with `be.page`,
`be.pace`, `be.changes`, and `be.limit` in its device tree's boot
arguments). A child maps P through `/dev/mem` and makes rounds: a load
of P's first word and, in G0, a store of the round's number, each
refused access stepped over. It prints each kind's result at round 1
and at each change of regime, and each change of value that it sees,
and ends 100 ms after its last declared change of regime (G0 sees four,
G1 two), or at its limit, 60 s; the init then powers the guest off.

### How a change happens

Before the boot barrier, hart 0 checks the generated tables of states,
changes, and extents against the sealed configuration, builds each
further G-stage root in its extent and walks it, checks each state's
leaf of P in each VS domain's G-stage root, and writes each extent's
states page: the number of states, and for each state the `hgatp` of
the VS domain's G-stage root and its walked leaves. A refusal fails the
boot before any hart starts. Nothing writes the extents after the
barrier.

At run time each pass of hart 0's loop is a tick. At a change's tick,
hart 0 asks for its first step: it writes the target state's index in
the changed VS domain's request, then the next change number, each
followed by a `fence w, w`. The changed hart, at its own next tick, sees
a number that it has not served, reads the state, takes the state's
`hgatp` from its own read-only states page, installs it (`csrw hgatp`,
`hfence.gvma`, a readback), and writes its record: the state, the
`hgatp` read back, and its position in its outbound ring, then the
change number. Hart 0 takes the record, checks it, and makes its own
copy of that VS domain's rights the state's when its reader of the VS
domain's ring reaches the record's position, so that each denial record
that the hart posted before its step is judged by the rights before it,
and each later one by the state's; then it asks for the next step. Every
withdrawal of a change, and its record, comes before any give. A step
whose record is not taken within 32 ticks of its request fails the run,
as does a refused request or record; the run is complete only once every
declared change is done.

### Build, check, and run it

`./mvp/mvp check` builds and checks `remap` with everything else, for
the plain monitor. Its stages, in `check`'s order:

- `lint` runs the policy checker's self-test and mutation test, with
  `remap`'s check and its malformed states and changes among them, and
  scenarios that lack a key that the manifest identity covers;
- `policy-negatives` checks `remap`'s policy against its union, records
  its report (`build/mvp/records/policy/remap.json`), which must equal
  the generator's byte for byte, and then its two build-time negatives,
  `two-writers` and `private-shared`;
- `guest-pin-check` builds the plain guest with the role program and
  `remap`'s two device trees, and checks each against its pin, with the
  role program's argument rule's host test among its self-tests;
- `host-test` runs `remap` (`mvp/tests/remap-test.c`), with GCC and
  Clang;
- `image-check` checks `remap`'s images (`remap-image-check`), with its
  mutation test, into `build/mvp/records/image-check-remap.txt`;
- `partition-check` checks its descriptor, trees, and tables, with each
  extent read-only in its own VS-domain hart's physical access profile
  and in no other, and which VS domains have one, and each one's size,
  derived from the states;
- `tools-check` runs the judge's self-test (`remap-check`), the
  harness's loop self-test (`io-check`), which also reads planted
  `remap` judge records and decides on planted `UNMET` attempts, the
  capture checker's tests on `remap`'s run
  (`mvp/tests/fixtures/qemu-remap-gcc-m16.log`) and on its test rows'
  rules, and the CHERI check's self-test of its record comparison;
- `qemu-test` runs its three rows, `remap/gcc/k3-like`,
  `remap/clang/k3-like`, and `remap/gcc/k3-like-smepmp`, each under the
  boundary and judged by `mvp/tests/check-remap.py` too;
- `remap-test-image-check` builds the test rows' images (GCC alone) and
  checks each with `mvp/tests/check-image.py --remap-test`, into
  `build/mvp/records/image-check-remap-tests.txt`, with the mutation
  test on six rows (`c-order`, `c-fence`, `c-fence-addr`, `c-readback`,
  `c-bound`, and `h-extent-c-off`);
- `remap-test-check` runs every test row under QEMU, one at a time
  (`remap-test/gcc/NAME`, and `NAME-smepmp` where the row lists
  `k3-like-smepmp`), into `build/mvp/qemu/remap-tests/`, then writes the
  counts of the design's 4.18 (`check-remap.py counts`) into
  `build/mvp/records/remap-counts.txt` and prints its last line;
- `budgets` measures `remap`'s own images and each test image; and
- `evidence` bundles its images, the test images, partition outputs,
  scenario, the two image checks' records, each attempt's judge record,
  the test rows' runs, and the counts' record.

Its outputs are under `build/mvp/gen/remap/` (the header, the authority
report, and the expectations) and `build/mvp/gcc/remap/` and
`build/mvp/clang/remap/` (the images). `make -C mvp remap-records`, from
a clean environment as the wrapper runs make (section 2), makes its
generated records, then runs every scenario's policy check and negatives
and the partition descriptors' checks, `remap`'s among them, without the
rest of `check`. The CHERI variant builds no `remap` image, but its
check (`mvp/tools/cheri-check.sh`) generates and checks `remap`'s
descriptor beside the others', as it does `io-service`'s.

One row runs alone once a whole `./mvp/mvp check` has built what it
reads, from the repository's root:

```sh
env -i PATH=/usr/bin LC_ALL=C LANG=C SHELL=/bin/bash HOME="$HOME" \
  QEMU=/usr/bin/qemu-system-riscv64 PYTHON=/usr/bin/python3 \
  mvp/tests/run-qemu.sh "$(pwd -P)/build/mvp" \
  "$(pwd -P)/build/mvp/firmware/platform/generic/firmware/fw_dynamic.bin" \
  "$(pwd -P)/build/mvp/qemu/one-row" remap/gcc/k3-like
```

As in section 12, `QEMU` and `PYTHON` are the tool lock's commands, the
harness requires the firmware to be the lock's pinned binary, and it
removes its output directory before it starts: give it one of its own,
never `build/mvp/qemu/suite`.

A test row runs alone the same way, named `remap-test/gcc/NAME` (or
`remap-test/gcc/NAME-smepmp`), once a whole check, or
`make -C mvp remap-tests`, has built its image, its expectation, and its
references. `make -C mvp remap-test-check` runs every row and then
counts; it reads the ordinary suite for `remap`'s own runs, and refuses
to count an attempt whose image is not the one built now (run
`qemu-test` first where the images have changed).

### Read a run

For each attempt the harness keeps, beside the files that section 3
lists (`OUT_DIR/gcc-remap-k3-like.ATTEMPT.*`), the words that the judge
gave the oracle (`.remap-words.json`) and the judge's record
(`.remap.txt`).

**The console.** At boot, in place of te-poc's `PAGE_CHECKED`, hart 0
prints a line for each further G-stage root, each state's leaf, and
each extent, and then the states with the configuration identity.
From the capture checker's fixture:

```text
BE_MVP:03 STATE_ROOT_REWALKED domain=0 hart=1 root=1 pool=0x1020c8000 hgatp=0x80001000001020c8
BE_MVP:03 STATE_CHECKED state=1 domain=1 hart=2 root=1 page=0 pte=0x46000053
BE_MVP:03 EXTENT_WRITTEN domain=0 hart=1 extent=0x1020c0000 bytes=0x20000 roots=3 states=3
BE_MVP:03 STATES_CHECKED states=3 changes=3 steps=5 bound=32 config=<64 hex digits>
```

At run time, `BE_MVP:21` lines: a `REQUEST` for each step (its change
and step, the VS domain and its hart, `action=withdraw` or `give`, the
state, the change number, and the tick); a `RECORD` for each record
taken (with the `hgatp` that the hart read back, its ring position,
and `waited`, the ticks since the request); and a `RIGHTS` line when
hart 0's copy of a VS domain's rights becomes the state's:

```text
BE_MVP:21 REQUEST change=1 step=1 domain=0 hart=1 action=withdraw state=1 number=1 tick=256 ticks=0x4078f71
BE_MVP:21 RECORD change=1 step=1 domain=0 hart=1 state=1 number=1 hgatp=0x80001000001020c8 position=0x1480 waited=1 ticks=0x40ba780
BE_MVP:21 RIGHTS domain=0 hart=1 state=1 position=0x1480 ticks=0x40bb3e7
```

The guests' lines are `MVPINIT 21 REMAP` lines (`args`, `map`, `load`,
`store`, `value`, `end`, and, in a failing run, `fault` and `error`),
whose forms `mvp/guest/mvp-io.c`'s opening comment lists; for example
G1's first load under state A is `refused`, and its first load under B
reads the last value that G0 stored. Each refused access is also one
of hart 0's `BE_MVP:DENY` lines. A failure is a `BE_MVP:FAIL` line
with a `BE_MVP:DETAIL` line: `states check=…` for a refusal at boot,
`record check=…` for a refused record, `request number=… waited=…` for
a step that the bound ended, and ` request state=… number=… served=…
states=…` after a VS-domain hart's refusal of a request. The capture
checker judges hart 0's lines against the protocol in the expectation:
the requests numbered from 1, each the next step, a change's first not
before its tick, each answered by its record, with its state's `hgatp`,
within the bound, before the next, and each record followed by its VS
domain's `RIGHTS`; and each `DENY` line's kind by the state that its VS
domain's last `RIGHTS` line set.

**The judge's record.** The capture checker judges the monitor's
lines; the judge takes none of them as a witness of its rules. Its
witnesses, `mvp/tests/check-remap.py`'s, are the guests' accounts and
what the oracle read after the machine had stopped (P's frame, each
extent whole, each hart's `hgatp`, and each VS-domain hart's request,
record, and private words), which it compares with the expectation's
protocol, derived by the scenario generator from the scenario file, and
with its own encoding of each extent. Its rules:

- `account`: each guest's lines by their grammar, their order, and the
  invariants of its account: its `args` line, then its `map` line,
  before its rounds' lines and its end; each kind's lines at rising
  rounds, from round 1; and its end's `stored`, the last value that it
  stored (`none` where it stored none). Its `args` must name its role,
  P's GPA, its count of changes, and each pace and limit that the row
  declares, and its `map` a `store_pc` in the writer alone (`none` in
  the reader); the count is the row's, else the one that the build
  gives the guest (the expectation's `guest_changes`), never the one
  that the guest prints. Also a fault or an error line that the row
  does not declare, and a declared one not seen (a declared `child`
  error stands for the init's line with `error=1` alone); a line after
  the guest's end, but an error line (the init's, after its child's
  end); in a run that is to end whole, as each run of `remap`'s own
  rows is, each guest's end by its changes, not at its limit, unless
  it is unmet (below); and, in that run and in any that shut down with
  no `BE_MVP:FAIL` line, each guest's `args`, `map`, and `end` lines;
- `w1`: each kind of access's results, regime by regime, in the order
  that the states give them, with none left out (stronger than the
  design's W1): what a guest saw must begin that sequence; where the
  guest ended by its changes, it must be the whole of it, cut where
  the guest's count of changes of regime is reached; and where every
  step was done (each VS-domain hart's record its last step's), it
  must be the whole of it too for a guest that is not unmet, whether
  it still runs at the end or ended at its limit, and for an unmet
  guest's unmet kinds, from their second regime (below);
- `w2`: no change of P's value seen by a guest;
- `w3`: G1's first value of P is the last that G0 stored before the
  first change, the value that G0's first refused store names; and,
  where G0 has ended, P's frame, which the oracle reads whole, holds
  in its first word the value that G0's end line names as stored (0
  for `none`), and zero in every other word;
- `w4`: each VS-domain hart's `hgatp` at the end is the last state's;
- `reach`: each guest's successful accesses within the union, each
  VS-domain hart's `hgatp` a declared state's, and hart 0's zero;
- `extents`: each extent whole, byte for byte, the judge's encoding;
- `words`: each VS-domain hart's request, record, and private words,
  each its last step's value, or, for the record's position in the
  ring, a nonzero aligned value;
- `given`: for a test row whose step fails, nothing that the failed
  change, or a later one, would give, and the writer's first round,
  its load and its store, a pair of results that a state of the steps
  done gives.

Every run is held to its end as its console shows it: the class of its
first `BE_MVP:FAIL` line and the first `BE_MVP:DETAIL` line after it,
or, where the console has no `BE_MVP:FAIL` line, its `BE_MVP:14
SHUTDOWN` line. The end must be one of the row's declared ends. A run
is to end whole where it has no row, or where its row declares no
failed step and no end but `changes`. The harness gives the judge no
row for `remap`'s own runs, and such a run is to end whole: by its
changes, that is, hart 0's shutdown with each guest ended by its
changes, or unmet.

The record has a `finding RULE: …` line for each finding; then its
facts: `fact unmet gN` for each unmet guest, `fact hart H: request
number N, hgatp of state S` for each VS-domain hart (`hgatp of no
declared state` where it holds no state's G-stage root), and `fact end:
…`, the run's end as its console shows it; and last the verdict, with
the rules that found and the rules that the row declared. The record
of a passing run of one of `remap`'s rows is:

```text
fact hart 1: request number 5, hgatp of state 0
fact hart 2: request number 4, hgatp of state 0
fact end: BE_MVP:14 SHUTDOWN type=0 reason=0
BE_MVP_REMAP: PASS found=- declared=-
```

`PASS` means that the run's end is one of the row's, that no guest is
unmet, and that the rules that found are exactly the row's declared ones
(none for `remap`'s own rows). `UNMET` means that a guest's first round
already showed a later state's results, and that no rule found that the
row does not declare: the guest made no access before the first change,
so the run shows nothing of that change for it. A guest whose first load
or store line comes before hart 0's first `BE_MVP:21 REQUEST` line
naming its VS domain is never unmet: hart 0 prints that line only once
it has written the request, and it prints a guest's lines as it drains
them, so that access was made under the state at boot, and its first
round is judged as a met guest's. A line printed after the request may
still report an access made before it; such a guest is read from its
results, as above. Each kind of its accesses whose first result is not
the boot state's is judged from its second regime (`w1` and `given`);
the guest counts fewer changes of regime than it was told, so it ends at
its limit, and its init's `error step=child error=1` line is then no
finding. The run still shows the later changes: where every step was
done, each such kind must show the rest of its sequence, and a regime
missing there is a `w1` finding, not an unmet run. Otherwise the verdict
is `FAIL`; and wherever the run's end is not one of the row's, it is
`FAIL ends=… not met` (for `remap`'s own rows, `ends=changes`), whatever
is unmet. A row of the test rows' declaration may hold alternatives,
each a whole of its ends and of what it declares: the record then has a
`fact alternative NAME: end met, found=… declared=…` line, or
`end not met`, for each, and the verdict is that of the one that holds
(`fact alternative=NAME`) where exactly one does. Where none holds, or
several, the record has each one's findings, as
`finding RULE: NAME: …` lines, and its last line is
`BE_MVP_REMAP: FAIL alternatives held=N of M`, or the same with `UNMET`
where the attempt is unmet and several hold. A run that cannot be
judged has the one line `BE_MVP_REMAP: FAIL <error>: <why>`: among
them, a run whose row is of no form, whose row, oracle record, or
expectation is not a JSON object, or whose oracle record's own reading
did not pass.

The harness reads the judge's exit status and its record together, and
fails the attempt unless the status is 0 and the record's last line is
`BE_MVP_REMAP: PASS`, the word ended by a space or by the line's end, or
the attempt is unmet (below): any other verdict, a record that is absent
or empty, and a `PASS` record with another status each fail it. The
failure that it names is the record's first finding, else its last line,
else `no remap record`, and for a `PASS` record with another status
`the judge exited N after a PASS record`. An attempt that the judge
calls `UNMET` and the capture checker calls `UNMET` too, every other
record of it passing (its exit, the oracle, the boundary, and the halt
and breach records), is made again within the harness's bound, as
`io-service`'s are (section 3), its judges' findings set aside; a run
whose every attempt is refused or unmet fails. Any other `UNMET` of the
capture checker's fails the attempt. The judge's `UNMET`, like its
`PASS`, is the word of its record's last line, ended by a space or by
the line's end (`remap_word()`); the capture checker's is the word of
its `BE_MVP_RESULT` line.

### The test rows

`mvp/scenarios/remap/tests.json` declares the rows of the design's 5.3:
39 rows, each serving one or more of its negative cases, which
`mvp/tests/remap-cases.json` lists, one entry for each row of 5.3's
table. Every read of the declaration is held to that list: each row's
cases are the list's, each case's rows exactly the list's, and each
row's switches exactly the list's, so that a control's seeded defect
cannot be taken away by an edit of the declaration alone.

- A test (`t-`) seeds one case's defect, by test switches of the monitor
  (`mvp/src/mvp-remap.h`'s names), by its guests' arguments, or by its
  header (`t-outside`'s state outside the derived mappings), and must
  end as the row declares.
- A control (`c-`) seeds a defect with the monitor's check that would
  refuse it left out, where it has one, and must show what that check
  prevents where this emulator can show it (the design's 5.4); each is
  run and recorded.
- A hostile-monitor row (`h-`) stands for a breached hart: the three
  `h-extent-` rows hook HS-mode code into one hart, which stores into
  the states extents (`mvp/scenarios/remap/breach.json` and
  `breach-control.json`, through `mvp/tools/gen-breach.py --remap`),
  each store to be refused under the boundary; each has an `-off` copy,
  built with the confine's stand-in, where each store must land.
  `h-record`'s VS-domain hart records a change without installing it
  (`RECORD_NO_INSTALL`).

Each row's image is `remap`'s monitor with `BE_MVP_REMAP_TEST`, a define
for each switch, and their bits as its mask, which the image holds in
`be_mvp_remap_test`; the image checker refuses a test image as `remap`'s
own and `remap`'s own as a test image. Its guests' device trees carry
the row's guest arguments (`check-remap.py dtb`), its header and
expectation are the row's (`header`, `expect`), and an expectation is
made for each log run class that the row's ends admit.

A run of a test row is judged by the capture checker under the end that
its console shows (one of the row's admitted ends, with that end's
reference), and by the judge with its row
(`check-remap.py judge --tests ... --row NAME`), whose verdict must be
`PASS`: the rules that find are exactly the row's declared ones. An
unmet attempt is made again as above.

`check-remap.py counts` then writes the record of the design's 4.18: a
`changes` line for each of `remap`'s own three runs (three changes
each), and, for each pair of tests and controls in the list, a `failure`
line for each test and a `paired` line for each of its controls, each
naming its attempt that passed and the SHA-256 of that attempt's judge
record, then `BE_MVP_REMAP_COUNTS: changes=9 failures=9`. Every counted
run must have passed, its image the one built now; every other row
(`t-index-four`, `t-index-ones`, and `t-ended-both` among them, and
every row of a case that 5.3 does not mark F) runs and must pass, but is
not counted. The evidence bundle derives the same lines again from its
own runs, and refuses a record that differs.

### The model's gate

```sh
./be model-check
```

runs the model's gates, the mapping protocol's first
(`model/tests/run-mapping.sh`, the first line of `model/Makefile`'s
`proof` target), and `./be evaluate` runs them again in the model's
rootless evaluator image. The protocol's model is nine modules,
`model/proof/Mapping*.v`, which import the standard library alone:
nothing of Model 0.2, of stage 1, or of Model 0.3 is a premise. It has
a model of the protocol's steps, in which a run is any interleaving of
the harts' steps and the hardware may fill a hart's translation cache
at any time from the G-stage root in force; two variants, a hart that
may skip its fence and a control hart that may write any request at
any time; and an atomic model, in which a whole change is one step.
`MappingClaims.v` states nineteen theorems about them, and
`MappingRemap.v` states `remap` as a scenario of the model, with
fourteen controls, each a run of a variant that breaks a claim whose
premise the variant drops.

The gate writes only `build/model/mapping/`. In order, it runs its text
checker's self-test (`model/tests/check-mapping.py`); checks the
modules' text before any is compiled; searches them with the accepted
proofs script's escape-hatch pattern; compiles them in order; checks
them with `rocq check`, which must name every statement and give a
context summary with no axiom; and requires one closed assumption
report for each theorem. Its last line:

```text
Beryllium MVP mapping protocol model (M16): PASS modules=9 statements=163 lemmas=127 theorems=36 assumptions_closed=36 constants_checked=163 self_test=<cases> seconds=<s>
```

### The litmus tool

`mvp/verify/tools/litmus.py`, which `./mvp/mvp verify` runs (section
8), now takes the ordering premises of the protocol, the M tests M1 to
M5 and their twelve controls (the design's 4.14), each test expected
`Never` and each control `Sometimes`, and a second record of compiled
sequences, `remap`'s monitors. The tests and the record's `remap` set
come with M16-4's candidate's commit, which derives the record again,
as the design's 7.2 has it; before that commit the tool reads L1 to L5
and the `two-guests` monitors' record alone. The suite's last line,
`BE_MVP_LITMUS:`, is `PASS` only when every test ran with its expected
verdict, or herd7 is absent (`not_run`): a test or a control whose
verdict is not the expected one makes it `FAIL` with `unexpected=N`, and
a run that gives no verdict `FAIL` with `error=N`. `verify` builds
`remap`'s monitors where the build makes `remap`.

### The claim, and its counts

M16's claim is on its own page, [claim-mappings.md](claim-mappings.md):
a clause, and the required limit with which each part of it is read. Its
words are the design's 4.18, unchanged. It is not MVP 1.0's claim, and
[claim.md](claim.md), [claim-boundary.md](claim-boundary.md), and
[claim-device.md](claim-device.md) do not change. The claim ledger holds
its rows as a set of their own, apart from the release's, the M11
candidate's, and the M15 candidate's:
[claim-ledger-mappings.md](claim-ledger-mappings.md), one row for each
of the clause's six parts (its four sentences, the second cut at its
semicolons), with its methods and evidence, and one for each of the
limit's fifteen sentences, with a note.
`./mvp/mvp claim-ledger render` writes it with the other three tables,
and `./mvp/mvp claim-ledger check` checks every set: this one by the
rules of the earlier candidates' sets, among them that its rows are the
page's words and that no text of it names a row of another set. The
clause's last part rests on a proof about the abstract model, the
ledger's method of that name. The ledger's tool admits that method in a
candidate's set from the M16 candidate's on, by the number in the set's
name (16 or more); the M11 and M15 candidates' sets keep their five
methods.

Two statements of the clause are counts: "each of [n] tested changes"
and "each of [n] tested failures of a step". The page writes each `[n]`
until the gates have run at the candidate, and then the gates' record's
number. One unit of each, always in a run that passed (a control's run
is never counted):

| Count | One unit |
| --- | --- |
| Changes | One change of one run of `remap`'s own rows, which the QEMU suite runs: `remap/gcc/k3-like`, `remap/clang/k3-like`, and `remap/gcc/k3-like-smepmp`, each with the scenario's three changes |
| Failures of a step | One run of a test that the list of 5.3's cases pairs with controls, in which a step of a change fails, the run ends as the row declares, and the judge's `given` rule finds nothing that the failed change, or a later one, would give; each control of its pairs must pass too. Each such test runs on `k3-like` alone, and counts once |

Of a tested change, two statements rest on the guests' accounts, which
span the run (the judge's `w1` and `w2`): that no access succeeded,
after a refused one, until a later change gave the page again, and that
no guest saw the page change while no VS domain could write it. The
third, that at the end the page held the writer's last value and each
changed hart's G-stage root was the root of the state in force, rests on
the writer's account of its last store and on the witness's one read
after the machine had stopped (`w3` and `w4`), which the run's three
changes share: each of `remap`'s own runs ends in state A, after the
change from C to A.

The pairs that are counted, by the list's cases that 5.3 marks:

| Case | The test, and how it ends | Its controls, each with the check left out, and what each shows |
| --- | --- | --- |
| `hgatp` | `t-hgatp`: VS domain 0's slot for state B names a mode that the CPU refuses, so hart 1's write of `hgatp` does not take, and its readback check ends the run (`gstage`) | `c-hgatp-install`, without that check and hart 0's comparison of the record: the give is asked or served (`given`), and the resume tail's check ends the run (`resume`); `c-hgatp-resume`, without that check and the resume tail's: hart 0 refuses the record's `hgatp` (`gstage`, `check=2`); `c-hgatp-take`, without all three: the run goes on to its budget, and the judge finds `w1`, `w2`, and `w3` |
| `bound` | `t-bound`: hart 1 serves nothing, and hart 0's bound ends the run (`tick`, `waited=33`) | `c-bound`, without the bound: the run goes on to its budget |
| `request` | `t-index-count`: a request for the state whose index is the number of states, which hart 1 refuses (`tick`) | `c-index-count`, without hart 1's checks: hart 1 installs a root that is no declared state's (`reach`), and hart 0 refuses its record (`gstage`, `check=1`) |
| `request` | `t-stale`: a request whose change number is below the last that hart 1 served, which hart 1 refuses (`tick`) | `c-stale`, without that check: hart 1 serves it, and hart 0, whose copy of the rights is then not the state's, refuses that VS domain's next denial (`ring`) |
| `record` | `t-record`: hart 2 writes the record of the earlier request, which hart 0 does not take, so its copy of VS domain 1's rights stays the earlier state's, and it refuses that VS domain's next denial (`ring`) | `c-record`, without the take's check of the change number: hart 0 takes that record, and the run ends by its changes |
| `position` | `t-position-below`, `t-position-beyond`, and `t-position-unaligned`: a record whose position in the ring is below its cursor, beyond its capacity, or not aligned, which hart 0 refuses (`ring`, `check=4`, `5`, and `3`) | `c-position-below`, `c-position-beyond`, and `c-position-unaligned`, without the position's checks: the first ends by its changes, or at a later refusal of a denial, in one of four declared ways; the other two at a later refusal of a denial, the give asked or served (`given`) |
| `ended` | `t-ended`: VS domain 1's guest is told to end after one change of regime, so its VS domain has ended when the third change names it, and that change's step fails at the bound (`tick`) | `c-ended`, without the bound: the run goes on to its budget |

Not counted, though each runs and must pass: `t-index-four` and
`t-index-ones`, requests for other indexes that no state has, which the
list pairs with no control (5.3's control is for the index that is the
number of states alone); `t-ended-both`, `t-ended` with both guests'
counts given, which has no control of its own; `t-ring`, in which a
guest fills its ring while a change is under way, a run that ends for
another reason; and `t-outside`, a state outside the derived mappings,
refused by hart 0 at boot, of a case that 5.3 does not mark. `t-record`
ends at a refusal of a denial, where 5.3 has its run fail at the bound;
it is counted (the README's open item 187).

`check-remap.py counts` writes the counts' record in `check` (the test
rows, above), into `records/remap-counts.txt` of the development bundle
(`host/records/remap-counts.txt` in a gates' record). Every run of every
row, and of `remap`'s own, must have passed, or it writes nothing and
the check fails. The evidence bundle derives the same lines again from
the runs that it holds, and refuses a record that differs. A gates'
record holds the counts' record and each judge's record that its lines
name, under `host/qemu/` and `host/qemu/remap-tests/`, as the build
wrote it, so that each line's SHA-256 can be checked there.
`check-remap.py counts` itself cannot be run on such a record: it
binds each attempt to the boot image at its path in the build, which a
gates' record does not hold (the README's open item 189).

Until a clause row of the ledger's set cites the gates' record,
`./mvp/mvp claim-ledger check` requires each count of the clause to be
`[n]`. Then it requires one of those rows to cite the record's
`MANIFEST.sha256`, which a digest of the ledger binds; and the
record's `host/records/remap-counts.txt` to be, line for line, the
record that it derives itself, as the evidence bundle does: its head,
the schema and the SHA-256 of the test rows' declaration and of the
list of 5.3's cases as the set's named tree holds them (read by git),
and of the expectation that the gates' record holds; a `changes` line
for each of `remap`'s own three runs, with the expectation's number of
changes; a `failure` line for each test of the list's pairs, in its
order, and a `paired` line for each of its controls; each line naming
its run's one attempt that passed by the gates' record's
`attempts.tsv`, and the SHA-256 of that attempt's judge's record there,
which its manifest lists and whose last line passes; and the last line
with both totals. Each count is then its kind's total there. Without
git, the check holds what the record alone gives, and says that the
tree's inputs were not checked.

The litmus tests M1 to M5, with their controls, come with the
candidate's commit, which derives the litmus record with its `remap`
set (the litmus tool, above). `./mvp/mvp verify` ran them at the
candidate, as a gate: each test `Never`, and each control `Sometimes`.
Its record is `mvp/results/20261207-verify-m16-candidate/`.

### What this does not show

A passing run of one of `remap`'s three rows means that each of its
three changes was made, step by step, within the bound, and that the
judge's rules held on the guests' accounts and on what the oracle read
after the machine had stopped. It is one run of one scenario.

- **The tests are runs of this emulator.** Each of 5.3's rows is built
  and run under QEMU in `check`, and a passing run shows that row's
  declared end on that run; a control that cannot fail here (the
  design's 5.4) shows nothing of the defect that it seeds. The test
  images are GCC's, on `k3-like` (and `k3-like-smepmp` for five rows),
  under the boundary but for the `-off` copies. A guest's access made
  before the first change but printed after hart 0's first request for
  its VS domain is still read as an unmet guest's (the README's open
  item 186).
- **Nothing on a board.** Every run is under QEMU; the CHERI variant
  builds no `remap` image.
- **What the emulator cannot show** (the design's 5.4): the pinned
  QEMU empties a hart's whole translation cache at every fence, at
  every write of `hgatp` that changes it, and at every passage between
  a guest and HS mode (the design's fact F-1), so no run can show that
  the fence is needed, that its operands are wide enough, that an
  absence is not cached, or that the readback of a valid write
  matters. The order of a request's or a record's words, and of the
  guests' accesses across a handoff, under a weak memory order, is for
  the litmus tests M1 to M5, which come with M16-4's candidate's commit.
- **The device side is specified, and not built** (the design's 4.12).
  No device and no IOMMU model is in `remap`.
- **The model is not the code.** The protocol's model and its claims
  are statements about the abstract model and the scenario's
  declaration, not about the monitor's code or a compiled image; and
  `remap` is not one of Model 0.3's instances (section 13), whose four
  scenarios are listed by its gate.
- **Stage 1 is not asserted of `remap`'s images** (the design's 6.3,
  condition 2): functions that stage 1's readings name compile
  differently under `BE_MVP_REMAP`. For every other image each reading
  stands.

## 15. Restart, notifications, and a management vocabulary, under emulation (M18)

This section is about M18, MVP 2.0's step (5): a VS domain that can be
restarted, by its own reboot or by a peer's request, notifications
between VS domains, and a vocabulary of management calls (pause,
terminate, resume, restart, notify, and take). The
[M18 plan](../../planning/mvp-m18-plan.md) bounds it, and its
[design](../../planning/mvp-m18-design.md) decides the plan's
seventeen rows, with the evidence for each invariant of Revision 7 of
[security model v1](../../planning/security-model-v1.md). Everything
below is emulation: nothing runs on the board, and the CHERI variant
builds no `restart` image. No earlier claim's page changes: M18's claim
has a page of its own, [claim-restart.md](claim-restart.md) (below,
"The claim, and its counts").

### What `restart` is

`restart` (`mvp/scenarios/restart/`, schema `be-mvp-scenario-v6`) has
anchor's shape without the secret page: G0, VS domain 0 (`host_t`), on
hart 1, and G1, VS domain 1 (`prot_t`), on hart 2, each a Linux guest,
with anchor's two channel pages. G0 writes the request page (GPA
`0x84000000`, HPA `0x118000000`), which G1 reads; G1 writes the
response page, the page after it, which G0 reads. Its image runs
under the physical boundary (section 10). What it adds is in four
fields of the scenario file:

| Field | In `restart` |
| --- | --- |
| `grants` | G0's management grant on G1: `pause`, `terminate`, `enter` (a resume), and `restart` |
| `bindings` | G0's notification binding to G1, of bits `0xffffffff`; G1's to G0, of bits `0xffffffff`, with restart bit 63 |
| `restartable` | G1, with its pristine copy at HPA `0x108c00000`, `0x400000` bytes |
| `expect.mgmt` | the management calls that its guests' steps make, in the boot's order, each with the result of hart 0's decision |

Its policy (`policy.te`) is anchor's without the secret page's type
and rule, in Revision 7's notation (`planning/security-model-v1.md`,
R7.6): class `domain` gains `restart`, and class `notification {
signal }` is new. G0's domain rule on G1 allows the four functions,
and each VS domain's type may signal the other's. G1's own restart is
allowed by its row in `restartable`, and by no rule. The one variant,
`restart-off`, is the image built without the physical boundary, for
its rows on the `rva23` and `plic` machines, which run under QEMU's
own device tree.

Each guest's device tree (`mvp-guest-g0-restart.dtb` and
`mvp-guest-g1-restart.dtb`, the plain guest's alone) carries its role
(`be.role=restart-host` or `restart-prot`), the two pages, its denied
accesses (`be.deny=`), and, last, its steps (`be.steps=`). The steps
come from the chain, `mvp/scenarios/restart/steps.json`: G0's one
list, and G1's lists, one for each stage. A run of G1 that reads stage
s runs list s; a run that goes on into a later stage leaves that
stage's list empty. Today's chain is runs 1 to 6 of the design's 5.2,
in eleven stages:

1. G1 beats every 50 ms; G0 pauses it and resumes it.
2. G1 sleeps 500 ms before each beat; G0 pauses it for a second.
3. G0 pauses it, resumes it, pauses it again, then terminates it and
   restarts it.
4. G1's new run beats, and goes on into stage 5.
5. That run beats and reboots itself.
6. The next run beats and panics.
7. G0's first FID 5 call returns the notices of the restarts into
   runs 2 to 4, coalesced into the restart bit, and G0 waits for that
   bit, which clears it. The run after the panic arms its doorbell and
   syncs; G0 pauses it, notifies it `0x1` and `0x2` while it is
   paused, and resumes it, so that it takes `0x3`.
8. That run notifies G0 `0x4` and `0x8`, which G0 takes, and reboots
   itself.
9. G0 takes the reboot's notice. The new run syncs; G0 pauses it,
   resumes it, and notifies it `0x80`, which it does not take, since
   it has not armed its doorbell.
10. That run reboots itself with `0x80` in its word, which is dropped.
11. G0 takes that reboot's notice; the last run beats and shuts down.

G0 waits for each stage's acknowledgement, each intent, and the bits
that it takes, and shuts down after the last notice. Since 2027-01-01
G0 also waits 2,000 ms before stage 1, and 1,250 ms after the
acknowledgements of stages 7 and 9; and G1 waits 1,250 ms before the
beats of the run that panics. G1's boot lines then have time to leave a
115,200-baud console before the pause, the notices, or the restart that
follows them.

Each guest runs a role program of the plain guest's init, which the
boot arguments of its device tree select: `be.role=restart-host` on
VS domain 0, `be.role=restart-prot` on VS domain 1, each with
`be.pages=0x84000000,0x84001000` (the request page, then the response
page), `be.deny=` (the accesses that each run tries, and that the
monitor must refuse, as M2's roles make them), and `be.steps=`, its
script. `mvp/guest/mvp-io-args.h` is the rule of the arguments. Every
other `be.` key is ignored, so that a tree may carry keys of its own,
such as a test row's `be.test=`.

The guests talk through the two declared pages, each written by one
guest alone (the request page by VS domain 0, the response page by
VS domain 1), and mapped through `/dev/mem`. Each word that they
exchange is one aligned 64-bit store, an ASCII tag in its high 32
bits and a number in its low 32:

| Word | Writer | Value |
| --- | --- | --- |
| request word 0 | VS domain 0, step `S` | `STAGE(s)`, tag `BEST` |
| response word 0 | VS domain 1, at each run's start and after each sync | `ACK(s)`, tag `BEAK`, `s` the stage that the run read |
| response word 1 | VS domain 1, step `N` | `INTENT(k, s)`, tag `BEIN`, with `k << 8 \| s` |
| the other words of each page | each page's writer, step `K` | its canaries, tags `BERQ` and `BERS`, each with its index |
| the memory that a guest's child maps | that child, step `M` | its canaries, tag `BECN`, each with its index |

A writer stores its data, executes `fence w, w`, and stores the word;
a reader polls the word 1 ms apart, for at most 10 s of the guest's
`CLOCK_MONOTONIC`.

VS domain 0 has one list of steps. VS domain 1 has one list for each
stage, empty for a stage at which no run of it starts, and each of its
runs (each boot of its Linux) begins the same way:

1. it loads the management module and maps the two pages;
2. it reads the stage word, and refuses a stage that has no list;
3. it makes its denials, in a child;
4. it acknowledges the stage;
5. it runs that stage's list.

So one image, booted once, runs the whole chain of runs: VS domain 0
writes a stage before each run of VS domain 1 starts, and each run
takes its script from the stage that it reads. The scripts of
`restart`'s two pinned trees are `mvp/scenarios/restart/steps.json`,
which `mvp/tools/gen-dts.py` renders last on each tree's command
line, and which the judge reads for each stage's script.

The steps (`mvp/guest/mvp-io-args.h` has their grammar and bounds):

| Step | Whose | What it does |
| --- | --- | --- |
| `S<s>` | VS domain 0 | writes `STAGE(s)` |
| `A<s>` | VS domain 0 | waits for `ACK(s)` |
| `I<s>` | VS domain 0 | waits for an intent of stage `s` |
| `N<k>` | VS domain 1 | writes `INTENT(k, s)`, then waits until the stage word changes; after `N5` (a sync) the run acknowledges the new stage and goes on in it |
| `W<ms>` | either | sleeps |
| `B<n>:<ms>` | either | `n` beats, each a sleep and a line |
| `T<type>:<reason>[=<e>]` | either | one system reset through the module's test reset, with the caller's type and reason |
| `C<f>[:<target>[:<bits>]][=<e>]` | either | one call of the management extension's function `f`, 0 to 5 |
| `D<bits>` | either | waits until the run's takes have brought every bit of `bits`, then clears those bits alone |
| `K`, `M` | either | the canaries: of the guest's own page, or of a child's memory |
| `E`, `H`, `R`, `X` | either, last alone | ends the run: power off, hold, reboot, or a panic |

An `=<e>` is the SBI error that the call must return (else the run
fails); with none, any error is taken and printed. The kinds of an
intent are 1 `reboot`, 2 `panic`, 3 `reset`, 4 `end`, and 5 `sync`.

### Its test scenarios and its negatives

Some of the design's 5.3 rows need another grant or binding than
`restart`'s. For them, seven test scenarios (`test-scenarios/`, schema
`be-mvp-test-scenario-v1`) each edit `restart`'s grants, bindings,
need sets, expectations, and policy rules alone. Each is a
configuration of its own that the analyses accept, with its own
configuration identity and its own image, `restart-NAME`, which runs
under `restart`'s descriptor, trees, and tables:

| Test scenario | What it changes | Row of 5.3 |
| --- | --- | --- |
| `g0-pause` | G0's grant on G1 narrowed to `pause` | 7 |
| `g0-terminate` | G0's grant on G1 narrowed to `terminate` | 7, and row 15's `r15-11` |
| `g0-resume` | G0's grant on G1 narrowed to `enter`, with `pause` | 7 |
| `g0-restart` | G0's grant on G1 narrowed to `restart`, with `pause` | 7 |
| `g1-grants` | a grant of G1's on G0: `pause`, `terminate`, and `enter` | 6, its control |
| `no-g0-binding` | no binding from G0, and no `signal` rule for one | 11 |
| `no-restart-bit` | G1's binding to G0 without its restart bit | 21 |

None declares a management call: a test row's calls come from its own
script. Nine build-time negatives (`negatives/`, row 20) are scenarios
or policies that the analyses refuse, and no image exists for any of
them:

| Negative | What it changes | Fails |
| --- | --- | --- |
| `signal-monitor-memory` | a `signal` rule of G0's type on `monitor_mem_t` | A2, A3 |
| `need-without-restart` | G0's need set on G1 without `restart`, the rule kept | A4 |
| `shared-bit` | a second binding to G1's word, from G1, of a bit that G0's gives | A3, A5 |
| `restart-bit-in-mask` | G1's binding to G0 giving bit 63, its own restart bit | A5 |
| `signal-without-binding` | no binding from G0, its `signal` rule kept | A6 |
| `switch-to` | `switch_to` in G0's domain rule on G1 | A7 |
| `self-restart-rule` | a rule of `restart` on G1's own type | A3 |
| `binding-without-rule` | G1's binding kept, its `signal` rule gone | A6, A8 |
| `restart-without-rule` | G0's grant kept, `restart` gone from its rule | A8 |

### Where the pristine copy lies

The copy is declared in the scenario file, one for each restartable
VS domain, as `remap`'s extents are. It is one 4 MiB extent, naturally
aligned, in the free range between the staging reserve's end
(`0x108600000`) and G0's window (`0x110000000`). That range holds
thirty such extents, from `0x108800000`, its first 4 MiB boundary, to
the one at `0x10fc00000`, which ends at G0's window. `restart`'s copy
is at `0x108c00000`, where the characterization's prototype had it
(the design's 4.3). The Image lies at the copy's start and may be at
most `0x3ff000` bytes; the device tree lies at `0x3ff000`. In the
partition descriptor the copy is the row `g1-pristine`, of content
`pristine-copy`, in hart 2's profile alone, read: hart 2 holds nine
rows of its own, and harts 0 and 1 eight each (the design's 4.3). By
the design's 4.3, hart 0 fills the copy before any VS-domain hart
starts, and no hart writes it again.

### The guests' management module

The plain guest's management module (`mvp/guest/mgmt/be-mgmt.c`) has
three more ioctls since M18, in the plain build alone; the CHERI
guest's module compiles as before:

- `BE_MGMT_IOC_RESET`, `0xc0184245`: one SBI system reset with the
  caller's type and reason, unchecked, so that a guest can make the
  calls that its Linux never makes; the SBI error is handed back if
  the call returns;
- `BE_MGMT_IOC_FUNCTION`, `0xc0284244`: one call of the management
  extension, with the caller's function, target, and bits, and its
  SBI error and value handed back. Before any call it refuses
  (`EINVAL`) a function above 5, bits for any function but 4
  (notify), and a target for function 5 (take);
- `BE_MGMT_IOC_TAKEN`, `0x80284246`: the oldest record of the
  doorbell's log that the program has not read, or `EAGAIN`.

**The doorbell.** A guest learns that its notification word holds
bits by the VS software interrupt. The module sets it up at the run's
first take (function 5), never at load, so that no other scenario
runs anything new. Its handler clears `sip.SSIP`, takes the word
(function 5) while its log of 64 records has room, and logs the take:
its number, the `time` CSR and `sip` at the handler's entry, and the
call's error and value. With the log full it takes nothing, and the
bits wait in the word for a later take. The handler prints nothing.
The program drains the log after each step, at each poll of a wait,
each millisecond of `W` and `B`, and while `H` holds. The bits of each
take that succeeded join the run's, which `D` waits for; so do those
of a `C5` of the program's own.

### Build and check it

`./mvp/mvp check` generates and checks `restart` for the plain
monitor; the CHERI variant builds no `restart` image. The tools'
stages, in `check`'s order:

- `lint` runs the policy checker's self-test, 373 cases, among them
  `restart`'s check, 44 malformed records of it, each refused, a copy
  that ends at G0's window, which passes, its negatives, and its test
  scenarios;
- `policy-negatives` checks `restart`'s policy, records its report
  (`build/mvp/records/policy/restart.json`), which must equal the
  generator's byte for byte, and requires each of its nine negatives
  to fail exactly as it declares, with no header written: 37
  negatives in all;
- `restart-test-scenarios` checks each test scenario's policy
  (`tools/policy-check.py --test NAME`), records it as
  `restart-test-NAME`, and requires its report to equal the one that
  `tools/gen-scenario.py --test NAME` generated:

  ```text
  BE_MVP_RESTART_TEST_SCENARIOS: PASS scenarios=7
  ```

- `guest-pin-check` checks `restart`'s two device trees against their
  pins;
- `partition-check` checks `restart`'s descriptor, trees, tables, and
  records, which read the image of `restart`'s monitor; and the
  partition tools' self-tests of `restart` run in `tools-check`.

The generator's self-test of `restart`, and then its generation into
`build/mvp/gen/restart/`, come before `policy-negatives`, which reads
its report. The policy check of `restart` alone ends:

```text
BE_MVP_POLICY: PASS scenario=restart grants=13 flows=2 checks=8 config=<64 hex digits>
```

What each tool checks:

- **`tools/policy-check.py`**:
  - each field by its form; a secret page, a unit, and M16's states
    are refused by name;
  - a grant names functions of the vocabulary, joins two VS domains,
    and grants `restart` on a restartable one alone;
  - a binding gives bits, not none, of its receiver's 64-bit word,
    and a restart bit only from a restartable sender;
  - the copy's size and alignment, its place between the staging
    reserve's end and G0's window, that end included, and that it
    meets no other extent of the manifest;
  - A1 to A8, with Revision 7's readings of the two classes.
- **`tools/gen-scenario.py`**, after the policy check:
  - the roles, and each VS domain's denied accesses against its
    tree's `be.deny`; no console input; the measured VS domain;
  - each management call's result, by hart 0's decision in its
    checks' order; each VS domain's run, 1 at boot and one more at
    each restart; each MGMT row's `seq`, from 1 in each run of its
    caller; and `expect.counters.refused`, which must equal the calls
    that a VS domain's own hart answers not supported or an invalid
    parameter, as many in every run of each VS domain;
  - the Image against the copy's `0x3ff000` bytes;
  - the header's static assertions: each copy in the free range with
    room for its tree, and each binding between two VS domains, its
    bits apart from its restart bit;
  - with `--test`, each test scenario, generated as `restart` is.
- **`tools/gen-dts.py`**: the two trees, for the plain guest alone,
  and the chain's form: its keys and schema, VS domains 0 and 1 alone,
  the steps' characters and length, and one list for G0.
- **`tools/gen-partition.py` and `tests/check-partition.py`**:
  - the copy's row, its one reader, its alignment, and its place,
    with the free range's end included;
  - that it meets no other extent;
  - the doorbell, `own-software`, among each VS-domain hart's
    interrupts and no other hart's;
  - the authority report's `restartable` rows against the copies.

### Read a run: the guests' lines

The guests' lines are `MVPINIT 22` to `25`, whose forms
`mvp/guest/mvp-io.c`'s opening comment lists. Each `22`, `23`, and
`25` line but `args`, `script`, `takes printed`, and `error` ends with
`count=<c> time=<t>`: `c` the run's beats so far, `t` the `time` CSR.
`n=<n>` is the step's place in its list, from 1.

| Line | When |
| --- | --- |
| `22 RESTART args`, `22 RESTART script` | each run's arguments, and its script's lists, steps, and the first 16 hex digits of its SHA-256 |
| `22 RESTART stage read=<s> word=<a>` | VS domain 1's read of the stage, at its run's start |
| `22 RESTART ack write=<s>` | VS domain 1's acknowledgement: without `n=` at its run's start, with `n=` after a sync |
| `22 RESTART stage write`, `ack seen`, `intent seen` | VS domain 0's `S`, `A`, and `I` |
| `22 RESTART intent write`, then `22 RESTART go stage=<s>` | VS domain 1's `N`, and the stage word that ended its wait |
| `22 RESTART beat` | each beat |
| `22 RESTART fill page`, `22 RESTART fill memory` | `K` and `M`, with the first canary |
| `22 RESTART bits want=<a> have=<a>` | `D` met: `have` is the run's bits when it was met |
| `22 RESTART hold` | `H` |
| `22 RESTART stall n=<n> want=<what> value=<a>` | a wait that gave up after 10 s, with the last value that it read |
| `22 RESTART error step=<what> error=<errno>` | a set-up that failed |
| `22 RESTART takes printed=64` | once, after the run's 64th take |
| `23 CALL`, then `23 DONE` | `C`: the call, then its SBI error and value against `expect`, or the ioctl's refusal |
| `24 TAKE seq=<n> time=<t> sip=<a> error=<e> bits=<a>` | each of the run's first 64 takes by the doorbell's handler, with the handler's `time` |
| `25 RESET` | `T`'s call and what it returned; `R` and `X`, before the reboot or the panic |

A run that fails (a set-up, a stall, an expected error not met, a
refused ioctl) prints `MVPINIT 05 RESULT fail` and holds: the peer's
action, or the boot's budget, ends it.

From the capture checker's fixture
(`mvp/tests/fixtures/qemu-restart-gcc-m18.log`), cut: the start of VS
domain 1's first run; its second run's sync into stage 5; and its
fourth run's take of `0x3`, the bits of the two notifications that VS
domain 0 made while that run was paused:

```text
BE_MVP_G0: MVPINIT 22 RESTART stage write=1 n=1 count=0 time=5343370
BE_MVP_G1: MVPINIT 22 RESTART stage read=1 word=0x4245535400000001 count=0 time=5411245
BE_MVP_G0: MVPINIT 22 RESTART ack seen=1 n=2 count=0 time=5530076
BE_MVP_G1: MVPINIT 22 RESTART ack write=1 count=0 time=5483972
BE_MVP_G1: MVPINIT 22 RESTART beat n=1 count=1 time=6753066
BE_MVP_G1: MVPINIT 22 RESTART intent write=4 kind=sync n=2 count=4 time=185687509
BE_MVP_G0: MVPINIT 22 RESTART intent seen=4 kind=sync n=27 count=23 time=185721696
BE_MVP_G1: MVPINIT 22 RESTART go stage=5 word=0x4245535400000005 n=2 count=4 time=185780818
BE_MVP_G0: MVPINIT 22 RESTART stage write=5 n=28 count=23 time=185723809
BE_MVP_G1: MVPINIT 22 RESTART ack write=5 n=2 count=4 time=185782364
BE_MVP_G1: MVPINIT 24 TAKE seq=1 time=212340470 sip=0x22 error=0 bits=0x3
BE_MVP_G1: MVPINIT 22 RESTART bits want=0x3 have=0x3 n=3 count=0 time=212833501
```

The console interleaves the two guests' lines as hart 0 drains them,
so a line can come after a later one of the other guest (above, VS
domain 0's `ack seen` before VS domain 1's `ack write`, and VS domain
1's `go` before VS domain 0's `stage write`). Order the two guests'
lines by `time`, which both read from one counter, not by their place
on the console; each guest's own lines are in its order.

**Across a pause** a paused guest's lines stop, and its next beat
line has the next `count` and a `time` that has jumped by the pause:
the guest went on from its saved frame. **Across a restart** the
new run's lines begin again: `01 START`, `02 UNAME`, `args`,
`script`, `stage read`, its denials' `08` lines, and `ack write`
without `n=`.

### How a restart happens

A VS domain's own reboot, its kernel's SBI system reset call with a
cold or warm reboot and no reason (as a panic that reboots makes it),
and a peer's restart (FID 3, with a `restart` grant) are both requests
to hart 0, which decides them as it decides a pause (the design's 4.4).
A restart is decided only for a restartable VS domain, in a phase that
allows it: a peer's of a paused or terminated VS domain, an own reboot
of a running one that no other request involves. Hart 0 then takes
each other VS domain's outbound head as the restart's mark, refuses
each request below a mark that names the restarting VS domain (it is
stale: its target's run will be gone; an invalid state), and posts
RESTART to the target's hart once each other ring is taken to its mark
(4.8).

The restarting hart takes RESTART in its management wait, or, paused
or terminated, in its parked loop, and runs the restart itself, in HS
mode, waiting on no other hart: the earlier run's bits and doorbell
cleared; the window and each page that the VS domain may write
cleared, word by word, and read again; the Image and the tree placed
again from the pristine copy, compared with it, and hashed against
their launch digests; the interrupt state cleared; the first entry's
own steps again, the install of the sealed G-stage root among them;
the saved frame from the first entry's; then the completion point
(step 17), RESTARTED, and the tail (4.2). Each failed check fails the
boot, before the completion point (4.10).

Hart 0 then prints `BE_MVP:12 DOMAIN_RESTARTED`, just after the
request's MGMT line: the VS domain, its new run, its requester, the
earlier run's totals, the new run's entry, the dropped bits, the
receivers of the restart's notices, four stamps (RESTART's take, and
the ends of the clear, the placement, and the hashes), the launch
register, which no restart moves (a restart is not measured), and the
record's time. Every later record of that VS domain carries the new
run, and hart 0 refuses one of another run (`BE_MVP:FAIL run`).

A restart's path is measured from its request's post to hart 0's answer,
which hart 0 makes once it has taken RESTARTED, by the capture's own
stamps, in seven intervals, each a field of the judge's path line:
`handoff`, from the request's post to the restart's start on the
restarting hart, once it has taken RESTART (the request's wait for hart
0, hart 0's decision and its drain to the marks, and RESTART's wait for
the target, among it); `clear`, the restart's steps 2 to 4; `copy`, step
5; `hash`, step 6; `entry`, steps 7 to 15, to the time at which the
restart re-arms the hart's tick for the new run, its start; `report`,
from that start to RESTARTED's post (steps 16 to 18); and `decision`,
from that post to hart 0's answer (RESTARTED's wait in the restarting
hart's ring, and hart 0's taking of it). The path line gives `decision`
first; the names `decision` and `handoff` are historical, and their
rename is owed with the judge's next change. The requester's window is
16,777,216 ticks (2^24, about 1.7 s at QEMU's 10 MHz `time`); a path
above half of it, 8,388,608 ticks, is a finding of the judge (4.10: the
design leaves the margin to be measured). In a whole check of 2026-12-10
at the build's last tree, whose records are kept outside the tree,
`restart`'s GCC run on `k3-like` measured five restarts of VS domain 1
at 3.1 to 5.6 million ticks each, the clear about 1.7 million of them.
Each guest's request is measured by its own lines, from its call to its
answer (the guest's `time` CSR), and held to the same margin, each
function's greatest on a `call` line. A notice is measured from its post
to hart 0's taking of the receiver's report (its `BE_MVP:NOTICE` line's
`service`), the greatest for each run of a receiver on a `notice` line,
and held to the run budget alone: it has no window, and a finding of it
is never a margin's.

### Read a run: the judge

`tests/check-restart.py judge` reads one attempt of `restart`'s images:
the console, the expectation (restart's, or a test row's), and, in a
test row, the oracle's record and saves. It writes its record beside
the attempt's: a line for each path (each restart's, each function's
greatest request's, and each receiver's greatest notice's); in a row
with state words or a hook, which witness decides its end and which
hold it; each finding that the row admits, as a note; a line for each
finding; and last `BE_MVP_RESTART: PASS findings=0`, `FAIL findings=N`,
or `MARGIN findings=N`.

- **The script lines.** Each guest prints its script's digest; the
  judge holds it to the first 8 bytes of the SHA-256 of the `be.steps`
  in its tree (a guest may print none in a row whose declared failure
  comes before its init's first line). In `restart`'s own runs, the
  expectation's management rows must equal the calls of the chain's
  scripts, VS domain 0's and, run by run, VS domain 1's, so that the
  chain (`scenarios/restart/steps.json`) and the expectation cannot
  drift apart.
- **The witnesses.** A test row names what the oracle reads at the
  run's end, and the record's saves must be exactly those, each at its
  declared address and of its declared size: the window, the request
  and response pages, and the cut point's dump (40 CSRs, the seven
  guest interrupt files, and its magic). In a row whose dump must hold
  the first entry's state (its witness `start`), the pristine copy is
  saved too, and the dump's CSRs that the image holds are read again
  by name. Then `vsatp` by name, which must be zero, where the row
  reads it, and each named hart's state words (its phase, its failure
  class, its run, and its bits). Each value is expected from the
  build's files and the declaration, never from a run; `hedeleg` at
  the cut point, which the hart's WARL field leaves open, is taken from
  the first entry's READY line.
- **The paths.** Each restart's, each request's, and each notice's, as
  above.

A finding names its rule. What a row declares (its ends, the capture
findings that it admits, and its witnesses) is what its run must show:
a declared end or an admitted finding is no failure, and the judge
fails the run where it shows otherwise. The capture checker judges the
same attempt under the row's end, with the row's reference (`c-canary`,
which declares two ends, under the one that its console shows); an
attempt passes only when both pass.

### The margin's retry

An attempt whose judge's every finding is a path above half its window
is `MARGIN`, not `FAIL`: by the responsible human's decision of
2026-12-09, `tests/run-qemu.sh` makes it again, if every other record of
it passes as for a pass (the capture checker, the exit, the oracle, and
the boundary, halt, and breach records), at most three such attempts in
a run. Each `MARGIN` attempt prints a `BE_MVP_QEMU_MARGIN` line for each
such path (a restart's path line, with its seven intervals, or a
request's call line), and a run prints its number of `MARGIN` attempts;
the suite's totals give the `MARGIN` attempts against every judged
attempt of `restart`'s runs. A run whose every attempt was refused,
unmet, or `MARGIN` fails, and says which. In the whole check of
2026-12-10 named above, one attempt of 108 was `MARGIN`: Clang's
`restart` run on `k3-like`, a path of 9,362,681 ticks (its clear
7,722,329), which passed at its second attempt.

### The test rows

`mvp/scenarios/restart/tests.json` declares the rows of the design's
5.3: 104 rows, held to `mvp/tests/restart-cases.json`, one entry for
each of 5.3's 21 rows. Every read of the declaration is held to that
list: each row's cases are the list's, each case's rows exactly the
list's, and each row's switches exactly the list's.

- A test (`t-`) seeds one case's defect, by test switches of the
  monitor (`mvp/src/mvp-restart.h`'s names), by its guests' script, by
  a hostile-monitor hook, or by a test scenario's configuration, and
  must end as the row declares.
- A control (`c-`) seeds the defect with the check that would refuse it
  left out, where it has one, and must show what that check prevents
  where this emulator can show it.
- A path of row 15's table (`r15-`) runs one way of a VS domain's own
  reboot, and must end as the table has it.
- A hostile-monitor row (`h-`): below.

Since the fix of `RELEASE.md`'s S-06 (the MVP README's item 212), a
test and its control make a pause reach a VS domain's hart while it
waits for the answer to its own reboot request, before that answer
(ORDER_FIRST, beside ORDER_HOLD). The test passes: the hart holds the
order, the reboot is refused as pending (`-10`), and the hart is then
paused, and resumed. The control, built without the hold (NOHOLD),
ends `BE_MVP:FAIL tick` at VS domain 1, its cause the call's exit
(`0xa`).

Since 2027-01-01, eight rows give a restart what a board may give and
this emulator does not: a store-conditional's result that is neither 0
nor 1; a timer bit that clears late, or never; guest interrupt files of
one word each; two faults in the count of a file's words; and a saved
copy that is not zero before hart 0 fills it. The MVP README's row of
`scenarios/restart/tests.json` says how each of them ends.

Each row's image is `restart`'s monitor with `BE_MVP_RESTART_TEST`, a
define for each switch, and their bits as its mask, which the image
holds in `be_mvp_restart_test`; the image checker refuses a test image
as `restart`'s own and `restart`'s own as a test image. Its trees carry
the row's script (`check-restart.py dtb`); its header and expectation
are the row's (`header`, `expect`).

`./mvp/mvp check` runs every row (`restart-test-check`): 110 runs, each
on `k3-like`, and on each further machine that the row names (four on
`k3-like-smepmp`, one on `rva23`, one on `plic`). Each is judged by the
capture checker under the row's end (`c-canary`'s, which declares two,
under the one that its console shows), and by the judge with its row,
whose verdict must be `PASS`.

### `anchor`'s management test rows (the MVP README's items 191 and 212)

A VS-domain hart that waits for the answer to its own management call
may take, in one pass of its inbound ring, the answer and a peer's pause
or terminate of it. `restart`'s images park such a hart in the dispatch
after the call (M18-3c); since the range that closes the MVP README's
item 191, every image whose run accepts a management call does,
`anchor`'s and `io-service`'s among them. The order may also reach the
hart before the answer. Since the fix of `RELEASE.md`'s S-06 (the MVP
README's item 212), the hart then holds the order in its wait, and
carries it out once the answer is taken; before, its wait refused it,
and the run failed.
`mvp/scenarios/anchor/tests.json` declares twelve rows that make those
crossings certain. They run scripted roles in `anchor`'s images, not
`anchor`'s own programs: each VS domain's init runs `restart`'s roles
with the row's script in its boot arguments (`be.steps=`). In each row
VS domain 1 calls for a pause of VS domain 0, which is refused, and VS
domain 0, after a handshake, orders VS domain 1 paused and terminated
(the pause rows) or terminated (the terminate rows). The test switches
decide where the order lies against VS domain 1's answer:

- ORDER_QUEUE (`t-crossing-pause`, `t-crossing-terminate`, the
  answer-first rows) makes hart 0 take both requests before it serves
  either and step VS domain 1's first, so that the order reaches VS
  domain 1's hart in the same pass as its own answer, after it. These
  tests pass because the hart parks; their controls, built without the
  park (NOPARK), fail at the guest's next exit after its call returns, a
  supervisor timer interrupt pending at its entry, before any further
  guest line (`BE_MVP:FAIL exception`, `BE_MVP:DETAIL domain=1 hart=2
  cause=0x8000000000000005`).
- ORDER_FIRST too (`t-order-first-pause`, `t-order-first-terminate`, the
  order-first rows) makes hart 0 step VS domain 0's request first, so
  that the order comes before the answer in that one pass.
- APART too (`t-order-apart-pause`, `t-order-apart-terminate`, the split
  rows) makes hart 0 publish the order alone and keep VS domain 1's
  request, its ring held, until VS domain 1's inbound tail has passed
  the order, so that the hart takes the order in one pass of its wait
  and the answer in a later one.

The order-first and split tests pass because the hart holds the order
behind its answer: VS domain 1's `-4` line, then its transition, then
VS domain 0's answer. Their controls, built without the hold (NOHOLD),
fail at VS domain 1's call, before any transition, VS domain 0's order
never answered (`BE_MVP:FAIL tick`, `BE_MVP:DETAIL domain=1 hart=2
cause=0xa`, the call's exit). In a split control, hart 0 holds VS
domain 1's ring until VS domain 1 has published its FAIL record, which
hart 0 reads without taking it; no other record ends that hold.

What a run is held to is derived from the row's two lists
(`mvp/tests/check-mgmt.py`): the requester that does not wait before its
call makes the first request; the floor of the VS domains' lines'
alternations is 2, which the handshake and the calls fix; the capture
checker holds the tests' runs to it, and the controls', which fail, to
none. The capture checker reads a row's expectation by its mark
(`mgmt_test`) and holds hart 0's management lines to the row's
templates; the judge holds the calls, the answers, VS domain 1's silence
after its call, the end, in the pause rows that VS domain 1's two
transitions have one `exits=`, no exit counted between them, and in a
control without the hold that VS domain 0 has no management line and
no answer. Its record also states the order in which the two first
requests were posted, with the gap in ticks, against the declared
first. No line of a run names the pass in which its hart took the
order. In the answer-first rows, a test's run alone does not show where
its hart took the order, in its call's wait or at its next tick, whose
park prints the same lines; a control fails only if its hart takes the
order in its call's wait, so the tests and their controls, run together
in each check, show the crossing. In the order-first and split rows,
hart 0's switches fix where the order lies: before the answer in one
pass of the wait, or in an earlier pass than the answer, which hart 0
publishes only once VS domain 1's inbound tail has passed the order.
Their controls fail at the call, as that placement requires; that a
test's hart held the order rests on that placement and on its control,
not on a line of its run.

`./mvp/mvp check` builds them (`anchor-tests`), checks each image
(`anchor-test-image-check`), and runs each once (`anchor-test-check`):
12 runs on `k3-like`. Not in the CHERI-aware monitor's check. The bundle
holds each attempt's judge's record to its run and kind, each passing
attempt's to `PASS findings=0`, and the rows' images' check to each
row's image once; and it refuses a build that has the `restart`
scenario but not the rows.

### The hostile-monitor rows

Row 16 of 5.3 stands for a breached hart: HS-mode code that acts once,
in place of what an honest hart does, and a witness outside the
monitor's console that shows the effect.

- `h-g1-stores`: VS domain 1's hart, after its activation, makes ten
  8-byte stores (`breach.json`, `S1` to `S10`): into its own restart
  words and published page, and into VS domain 0's window, tree's page,
  G-stage pool, published words, request page, hart mailbox, and
  private state. Each is refused under the boundary, on `k3-like` and
  `k3-like-smepmp`; its `-off` copy, built without the physical
  boundary, must make each. The witnesses are the hook's record and
  each store's word.
- `h-g1-fake`: at its VS domain's first exit, VS domain 1's hart posts
  a RESTARTED of run 2 that no RESTART came before; hart 0 refuses it
  (`BE_MVP:FAIL ring`).
- `h-g0-run`: VS domain 0's hart posts a notification of bit 0 to VS
  domain 1 whose run word is 0; hart 0 refuses it (`BE_MVP:FAIL run`,
  its `BE_MVP:RUN` line naming the record, its run word, and the run
  held).
- `h-g0-bits`: VS domain 0's hart notifies VS domain 1 of bit 40, then
  of bit 63, which its binding does not name; hart 0 denies each
  (`SBI_ERR_DENIED`, in its audit lines), and the run passes, with no
  bit pending at VS domain 1.
- The `h-c-` rows: hart 0, at VS domain 0's first notify to VS domain 1
  that it delivers, acts in the delivery's place. `h-c-bound` adds bit
  31 to the notify, and posts VS domain 0 a notice of bit 63 from VS
  domain 1 with no restart, each bit one that a binding names; each
  receiver takes its bits, and the run passes. `h-c-unbound` adds bits
  31 and 40; `h-c-restart-bit` posts VS domain 1 a notice of bit 63
  from VS domain 0, whose binding names no restart's bit; `h-c-resume`
  resumes VS domain 1, which nobody paused: in each, VS domain 1's hart
  refuses what it is given (`BE_MVP:FAIL tick`). `h-c-restart`
  restarts a paused VS domain 1, which nobody asked, and its hart
  carries the restart out to the completion point, where the row stops
  it; `h-c-restart-running` restarts it while it runs, and its hart
  refuses RESTART (`tick`); `h-c-restart-run` posts it a RESTART that
  names the run after the next, which its hart refuses (`run`).

In each row but `h-g1-stores` and its copy, the witness is the
oracle's read of a VS-domain hart's state words (its phase, its
failure class, its run, and its bits), whatever hart 0's console says;
in `h-c-restart`, the window, the request and response pages, and the
dump as well.

A row's capture findings that the hook causes (`hook-exits`,
`hook-mgmt`, `hook-notice`) are admitted by name, on the hooked hart's
own lines alone; the same finding elsewhere fails. These rows show what
a breached hart can do, which the limit's sentences of the design's
5.5 state; they add to no count.

### The claim, and its counts

M18's claim is on its own page, [claim-restart.md](claim-restart.md):
a clause, and the required limit with which each part of it is read.
Its words are the design's 5.5, unchanged, and the page reads them
beside MVP 1.0's required limit. It is not MVP 1.0's claim, and
[claim.md](claim.md), [claim-boundary.md](claim-boundary.md),
[claim-device.md](claim-device.md), and
[claim-mappings.md](claim-mappings.md) do not change. The claim ledger
holds its rows as a set of their own, apart from the release's and the
M11, M15, and M16 candidates':
[claim-ledger-restart.md](claim-ledger-restart.md), one row for each of
the clause's four parts (cut at its semicolons), with its methods and
evidence, and one for each of the limit's fourteen sentences, with a
note. `./mvp/mvp claim-ledger render` writes it with the other four
tables, and `./mvp/mvp claim-ledger check` checks every set: this one by
the rules of the earlier candidates' sets, among them that its rows are
the page's words and that no text of it names a row of another set.
Each part of the clause rests on the semantic checkers and on
emulation; the first, the third, and the fourth on adversarial tests
too; and the third, the requests, on a host unit test as well. The
clause states tested runs alone: no part of it rests on a proof about
the abstract model.

Five statements of the clause are counts: "each of [n] tested
restarts, stopped at its completion point", "none of the [m] canary
words", "each of [p] other tested restarts", "each of [k] tested
requests outside its grant", and "each of [j] tested notifications".
The page writes each with its own letter until the gates have run at
the candidate, and then the total of its kind in the gates' record, in
groups of three digits where it has more than three. One unit of each,
always in an attempt that passed of a run that the counts' record
counts (below):

| Count | One unit |
| --- | --- |
| `[n]` | One boot stopped at its restart's completion point: an attempt of a row whose one test switch is the cut point's, `STOP`, with its image's SHA-256, its log reference's (the one that judged the attempt), and the restarting VS domain's kernel Image and device tree as placed (`mvp/docs/log-profile.md`) |
| `[m]` | One canary word that the restarting VS domain's guest wrote in its earlier run, in one of those boots, by its fill lines: in its page of the channel, the response page at `0x84001000`, and in the free memory of its kernel, in its window |
| `[p]` | One restart in one of `restart`'s own runs (its stages for the design's 5.2, runs 3, 4, and 6) whose new run's guest printed its init's first line. A row's restarts count for none |
| `[k]` | One request refused `SBI_ERR_DENIED` (no grant, no binding, a bit that the binding does not name, or the caller itself): its audit line, paired with its guest's account of the same function |
| `[j]` | One notification made pending: the audit line of a notify that succeeded, or a notice's receipt. Each whose every bit the receiver's run then took by FID 5 is told apart too, as `taken` |

Some of `restart`'s rows are built on its seven test scenarios (above),
each `restart` with its grants or its bindings changed: a configuration
of its own, with an image of its own. Some of the tested requests and
notifications are theirs. That the clause's "In the `restart`
scenario" counts the runs of those rows is a reading, which the
responsible human's sign-off of the result decides.

After the runs, `tests/check-restart.py counts` writes the record of
the design's 5.5, `records/restart-counts.txt`, from the check's own
runs: `restart`'s own and every row's. Its head gives the schema
(`be-mvp-restart-counts-v1`), the SHA-256 of the declaration, of the
list of cases, and of `restart`'s expectation, and the rule by which a
run is left out:

> rule 5.5's "with honest HS code", read: no row of case 16 (the
> hostile-monitor images), no boundary-off copy (an attempt whose
> boundary is off), and no test switch but STOP (the cut point's, which
> changes nothing before the completion point); each run left out is an
> apart line, with its reasons and its switches

The clause speaks of the tested runs "with honest HS code". The
design's 5.5 has the hostile-monitor images' results and the
boundary-off copies' add to no count, and a test switch builds the
monitor with a step changed or left out, but the cut point's, which
stops the boot at its completion point and changes nothing before it.
Then an `apart` line for each run left out, with its reasons
(`case-16`, `switch`, or `boundary-off`) and its switches; a line for
each unit, its word first, naming its attempt and the SHA-256 of its
judge's record; a `none` line for a restart of `restart`'s own runs
whose new run printed nothing before the boot's end, which no total
counts; and last the totals:

```text
BE_MVP_RESTART_COUNTS: n=N m=N p=N k=N j=N taken=N apart=N
```

`taken` counts the `j` units whose every bit the receiver's run then
took by FID 5; `apart`, the runs left out. One take can credit several
`j` units whose bits coalesced in the receiver's word, each counted once
as taken, by the console's order of their lines and the take's.

In the whole check of 2026-12-10 named above, the counts' record's last
line:

```text
BE_MVP_RESTART_COUNTS: n=2 m=13108220 p=15 k=18 j=53 taken=36 apart=62
```

The two `n` are `t-canary`'s runs on `k3-like` and `k3-like-smepmp`,
whose `m` are 510 words of the response page and 6,553,600 of memory in
each; the 15 `p` are five restarts in each of `restart`'s three runs
under the boundary (its four boundary-off runs, on `rva23` and `plic`,
are apart); 36 of the 53 `j` were taken. The evidence bundle holds the
record's head to the tree, each unit to an attempt of its own runs that
passed, and its last line to the totals' form; it does not count again.
Since M18-4 it also holds the log reference that each `n` line names:
the build's reference of the row whose test image the line's attempt
ran, which must be that row's log reference, with its pin beside it, the
file whose SHA-256 the line's `reference_sha256=` gives, and the one
that judged the line's attempt, whose SHA-256 that attempt's
`result.json` records. It copies each, with its pin, to
`restart-tests/references/gcc/`.

`check-restart.py counts` writes the counts' record in `check` (the test
rows, above), into `records/restart-counts.txt` of the development
bundle (`host/records/restart-counts.txt` in a gates' record). Before it
counts a run or sets it apart, the run's last attempt, by its suite's
summary, must have a boundary on which three things agree: its row in
`attempts.tsv` (`boundary` and `pmp_mode`), its boundary record, and the
run's declared boundary (a row's run is off where the row's name ends
`-off`, and one of `restart`'s own runs where its machine is `rva23` or
`plic`). Each run that it counts must have an attempt that passed, by
its suite's summary, by its row in `attempts.tsv`, and by its judge's
record, whose last line is exactly `BE_MVP_RESTART: PASS findings=0`;
that attempt's console must be the capture that its row names
(`capture_sha256`). Otherwise, and where a row's run is missing from its
suite, it writes nothing and the check fails. A gates' record holds the
counts' record and each judge's record that its lines name, with each
attempt's capture check's record and boundary record beside it, under
`host/qemu/` and `host/qemu/restart-tests/`, as the build wrote them, so
that each line's SHA-256 can be checked there, and the log references
that its `n` lines name, with their pins, under
`host/restart-tests/references/gcc/`. `check-restart.py counts` itself
cannot be run on such a record: it binds each counted attempt to its
boot ELF as the build holds it, and each `n` line's log reference to
that image's build, the monitor's ELF and boot image beside the boot
ELF, and a gates' record holds none of those images (the README's open
item 202).

At the candidate, the gates' record's counts' record ends:

```text
BE_MVP_RESTART_COUNTS: n=2 m=13108220 p=15 k=18 j=53 taken=36 apart=62
```

The page's five numbers are its totals `n`, `m`, `p`, `k`, and `j`.

`./mvp/mvp claim-ledger check` requires the clause to have its five
counts, once each and in that order, and refuses a clause that does not.
Until a clause row of the ledger's set cites the gates' record, it
requires each count to be its letter, and refuses a figure. Then it
requires one of those rows to cite the record's `MANIFEST.sha256`, which
a digest of the ledger binds; and the record's
`host/records/restart-counts.txt` to be, line for line and with a
newline after its last, the record that it derives itself. That record's
head is the schema, the SHA-256 of the test rows' declaration and of the
list of 5.3's cases as the set's named tree holds them (read by git),
and of the expectation that the gates' record holds, and the counter's
rule. Its runs, in their order, are `restart`'s own seven (which must be
the only runs of the ordinary suite whose name begins `restart-`), then
each declared row's on each of its machines, in the declaration's order.
Each run's last attempt, by its suite's summary, must have a boundary on
which its row in `attempts.tsv`, its boundary record, and the run's
declared boundary agree (an own run's declared boundary by its machine;
with git, a row's by its name). Each run that the rule leaves out is an
`apart` line, with its reasons and its switches. Each other run gives
its unit lines, each naming the run's one attempt that passed by its
suite's summary and its row in `attempts.tsv`, whose console is that
attempt's capture, and the SHA-256 of that attempt's judge's record,
which the record's manifest lists and whose last line is exactly
`BE_MVP_RESTART: PASS findings=0`. An `n` line also gives its image, a
SHA-256 that the record's `images.sha256` lists, and its row's log
reference, which the gates' record holds with its pin: the one that
judged the attempt (by its `result.json`), made of that image's build
(the monitor's ELF and boot image that `images.sha256` lists beside it),
and giving the restarting VS domain's Image and tree as placed. The last
line gives the totals. Each count is then its kind's total there, in
groups of three digits where it has more than three. Without git, the
check holds what the record alone gives, and says that the tree's inputs
were not checked (the README's open item 204).

The candidate's commit holds the target digests and the litmus record,
derived again from a commit that the responsible human signed (the
design's 7.2, point 3; the README's open item 194). M18 adds no litmus
test. `./mvp/mvp verify` runs at the candidate with every suite, as a
gate. Its record at the candidate is
`mvp/results/20261213-verify-m18-candidate/`; each suite's verdict there
is the M16 candidate's record's
(`mvp/results/20261207-verify-m16-candidate/`): `sequences`, `digests`,
`token-equal`, `token-equal-cn`, `qualify`, and `litmus` PASS; `wp-arm`,
`cn-arm`, and `cbmc-ring` OPEN; `cbmc-leaf-a` SUCCESSFUL; and
`near-limit` LISTED.

### The model's gate

```sh
./be model-check
```

runs the model's gates, the lifecycle model's second
(`model/tests/run-lifecycle.sh`, after the mapping protocol's, in
`model/Makefile`'s `proof` target), and `./be evaluate` runs them again
in the model's rootless evaluator image. The lifecycle model is seven
modules, `model/proof/Lifecycle*.v`, which import the standard library
alone: nothing of Model 0.2, of stage 1, of Model 0.3, or of M16's model
is a premise. In it a run is any interleaving of hart 0's steps, the
VS-domain harts' steps, and the guests' own steps, and any hart may fail
the boot at any step (which stands for a full ring, a wait past its
bound, or a readback that fails). Hart 0 decides each request against
the sealed records and the phases and runs that it tracks; a VS-domain
hart takes what hart 0 sends to it and carries it out; and a restart is
one step of the target's hart, to the start state, then its report.

`LifecycleClaims.v` states the six obligations of the M18 design's
4.12, each a theorem made of parts, each part a theorem of its own:

- **An entry after each event** (`entry_after_events`). After a resume,
  a VS domain is entered from the frame saved at its pause, in the same
  run. A run's first entry, at boot or after a restart, is at the start
  state, in a run one past the last entry's. A paused, terminated, or
  shut-down VS domain is not entered, and leaves that state only by a
  resume or a restart; a shutdown is final.
- **The authority does not change** (`authority_immutable`). No step, a
  guest's among them, writes the sealed configuration (its grants and
  its bindings, with their restart bits; its restart attributes; and
  each VS domain's G-stage root, first-entry frame, start value from the
  pristine copy, and physical access profile) or a VS domain's published
  copy of it, so every state that a run reaches holds them as sealed.
- **Request safety** (`request_safety`). Every order, notification,
  RESTART, and notice that a VS-domain hart takes was decided by hart 0:
  an order, a notification, or a RESTART for the request pending on its
  VS domain, which its maker's grant or binding allowed, or which a
  restartable VS domain made for its own restart; a notice for a
  restart, on a binding with a restart bit. A request that hart 0
  delivers is a restartable VS domain's own restart, with nothing
  pending on it and no notice to it, or another VS domain's request that
  a grant or a binding allows, to a target involved in nothing (no
  request pending on it, none of its own awaiting its answer, no notice
  in flight to it), in a phase that the function allows, and published
  in the target's current run. A hart takes each record only in a phase
  that admits it: a take of any other fails the boot. No VS domain is
  the target of a request and of a notice at once; a VS domain has at
  most one request pending, and awaits its answer exactly then; and
  where there are two VS domains, at most one request involves each at a
  time, as its target or its requester.
- **Each run's first entry is fresh** (`first_entry_fresh`). A run's
  first entry is at the start state, with its G-stage root installed.
  Every record in a VS domain's rings names its hart's current run, and
  no request published before its target's latest restart was decided
  is delivered: when hart 0 posts the RESTART, every request left for
  the restarted VS domain names its new run. The restart's step changes
  no other hart, no ring but its own inbound one, and nothing of hart 0.
- **An install before every entry** (`install_before_entry`). Every
  entry is from a hart that holds its sealed G-stage root, first set by
  the boot's install; no step clears it or sets another.
- **No wait on a guest** (`no_wait_on_guest`). From every state that a
  run reaches, the harts' own steps, with no step of any guest, reach a
  failed boot or a state in which every ring is taken (but what is left
  for a shut-down hart), every hart is at rest, and nothing is in flight
  at hart 0. So a decided restart, resume, or notification completes, or
  the boot fails. The boot's end, which a decided restart holds back, is
  not a state of the model.

Three more statements, from Revision 7's I49 to I51: a VS domain's word
holds only bits that a binding to it names; a restart bit reaches a VS
domain only by a restart's notice; and hart 0's run number of a VS
domain rises only by one, when it decides a restart.

`LifecycleRestart.v` builds two instances, with runs computed from their
starts, so that the statements' antecedents have cases. The first has
`restart`'s shape: VS domain 0 pauses VS domain 1, notifies it while it
is paused, resumes it, terminates it, and restarts it, and VS domain 0
is told by the restart's notice; on another run, VS domain 1 restarts
itself while VS domain 0's request to pause it waits, and that request
is refused as stale. The second has three VS domains, and a run on which
two requests involve one VS domain at once, both completing: so the last
part of request safety is stated of two VS domains alone.

The premises. Each theorem takes as hypotheses a well-formed
configuration (4.5's validation and 4.1's bounds) and, where it speaks
of one state, a boot that has not failed: a failed boot takes no step.
The model's definitions take the rest of 4.12's premises, and 4.12 says
what discharges each:

- the harts run the monitor's code, in 4.2's order and 4.7's hops: the
  image checker's rules, and, against a breached hart, Revision 7's
  R7.4;
- each ring carries whole records in order: Leaf B and the accepted
  ring's litmus tests, unchanged;
- run numbers do not wrap: the guard of 4.8;
- each step is atomic, and reads what the steps before it left: nothing
  discharges it; it is sequential consistency, labelled as stage 1's is,
  and not promoted;
- a restart is one step whose result holds the install of its sealed
  G-stage root: a model assumption; the compiled order of the install,
  its fence, its readback, and the tail rests on the image checker's
  rules and 4.2's orders;
- a guest writes only its own window, pages, frame, VS-level state, and
  doorbell.

The three orders of 4.2 (`fence.i` after the Image is written,
`hfence.vvma` for the VMID before the new entry, `hfence.gvma` with the
install) are named and not modelled: the image checker's rules on their
sites stand for them, and no run shows them.

The gate writes only `build/model/lifecycle/`. In order, it runs its
text checker's self-test (the checker is a Python program in the
script's own here-document); checks the modules' text before any is
compiled; searches them with `model/tests/run-proofs.sh`'s escape-hatch
pattern, shown first to catch a case of its own; compiles them in
order; checks them with `rocq check`, which must name every statement
and give a context summary with no axiom; and requires one closed
assumption report for each theorem, and each of the six obligations to
be a theorem of `LifecycleClaims.v`. Its last line:

```text
Beryllium MVP lifecycle model (M18): PASS modules=7 statements=222 theorems=44 lemmas=178 reports=44 closed=44 obligations=6 self_test=54 seconds=<s>
```

### What this does not show

- **The tools read files, and run nothing.** That hart 0 fills the
  copy and compares it, that no hart writes it after, and that a
  restart starts from it, are the monitor's lines (`COPY_FILLED`, and
  the restart's own) and the runs' checks.
- **No tool reads the copy's bytes.** The partition tools check where
  the copy lies and which hart may read it, not what it holds.
- **The management calls' results are a sequential model** of hart 0's
  decisions (`management_v6()`). A request that another request
  involves, or a stale one, is the judge's to judge.
- **The chain's steps are checked by their characters and length
  alone.** The guests' program and the judge parse them.
- **A test scenario's passing check** says that its configuration is
  one that the analyses accept. What its image does with each refused
  call is its row's run.
- **Times.** A guest's `time` is the emulator's counter at 10 MHz,
  while its device tree declares 24 MHz: its Linux reads 2.4 s of
  the emulator's time as one second. Every wait, beat, and sleep of
  the programs is in the guest's seconds.
- **Waits through a pause.** A wait's 10 s, and `W` and `B`, follow
  the guest's `CLOCK_MONOTONIC`, which runs on while the VS domain is
  paused. A pause counts toward the wait that it interrupts (the
  README's open item 195).
- **The takes past 64.** A run prints its first 64 takes and then
  `takes printed=64`; later takes print nothing, though their bits
  still join the run's.
- **A guest's lines are its own account.** Each line says what the
  guest's program did and saw; the judge reads each against the
  chain's script for its stage, beside hart 0's lines and the
  oracle's reads, and its record names which of them decides a row's
  end (above).
- **The two scripts are not checked against each other** before a
  run (the README's open item 196): a chain whose scripts do not
  match stalls or fails its run.
- **The CHERI guest** runs none of this: its init stays
  `mvp/guest/mvp-init.c`, and its module has no new ioctl.
- **The model is not the code.** Its steps are written from the design,
  not from the monitor's C, and its statements are about the abstract
  model, not about the monitor's code or a compiled image. That the
  harts do what its steps say rests on the image checker's rules; a
  breached hart (Revision 7's R7.4) is not in the model; the restart's
  inner steps, with their clearing, placing, digests, and readbacks, are
  one step in it; and the boot before the barrier, the boot's end,
  console and audit lines, counts, and the answers that a VS-domain hart
  gives on its own, without hart 0, are left out of it.
- **The model has no clock.** "No wait on a guest" says that the harts'
  own steps finish each restart, resume, and notification, not how soon.
  A failed boot is one of its ends: a full ring, a wait past its bound,
  a readback that fails, and a request that crosses one delivered to its
  maker (kept as today's failure, by the design's 4.4) each fail the
  boot. Since the fix of `RELEASE.md`'s S-06, `restart`'s images do not
  fail at that crossing: a hart that waits for the answer to its own
  request holds the pause or the terminate, and carries it out once the
  answer is taken, so the model's `every_action_admitted` and its
  progress argument do not describe the images there (the MVP README's
  item 212). The waits' bounds rest on the design's 4.10 and the build's
  measurements, not on the model.
- **No refinement of the C.** No statement relates the monitor's C to
  the model, and no replay of a monitor run is called a proof of new C;
  stage 1, Model 0.2, and Model 0.3 are not asserted of M18's images.
  Each step of the model is atomic, so it says nothing of a weaker
  memory order; M18 adds no shared word, so it adds no litmus test.
- **The claim's counts are of tested runs.** Each count of
  [claim-restart.md](claim-restart.md) is a number of units in the runs
  that the counts' record counts, under emulation and with honest HS
  code, each read with the page's required limit. It says nothing of a
  restart, a request, or a notification that no run tested, nor of a
  run that the record puts apart.

This guide documents responsible-human accepted MVP 1.0 release
candidate 4, exact commit `d70a8535` (`RC4`, accepted 2026-11-05), over
candidate tree `X4`, exact commit `a6eaa885`.
