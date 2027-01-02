<!-- SPDX-License-Identifier: GPL-3.0-only -->
<!-- Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com> -->

# MVP 2.0 on the K3 COM260: the board plan

**Status.** Proposed by the commit that adds this page, on the public
development line, as Plan revision S3-G of the [MVP
plan](mvp-plan.md#plan-revision-s3-g-mvp-2-0-on-hardware-its-release-candidate-and-the-supervisor-domains-workstream)
asks (its S3-G.2, item 3). If that commit is on the public `main` with
the responsible human's `Signed-off-by`, this plan is accepted as
written, with its questions at their defaults. Any other answer needs a
revised commit before the sign-off. Nothing here has run on a board.

**In short:**

| | |
| --- | --- |
| What | The ten images of S3-G.2 run on one SpacemiT K3 COM260 board, with the boundary on, from two microSD cards |
| Why | MVP 2.0's results after the boundary have run under emulation alone, and its release candidate waits for these runs |
| First | Fixes for what emulation hides, and the builds and tools for ten images (section 2) |
| The visit | Two parts, on two days: 25 boots, about an hour for each part (section 4). The responsible human is at the board and moves the cards |
| A pass | Every planned boot of an image meets its checks, in a session closed by its procedure (section 5) |
| Never | No write to the board's own flash, no change of its firmware, nothing sent to it over USB |

The rules of the M11 plan's [board addendum](mvp-m11-board-addendum.md)
(M11-B) and the board policy (the MVP plan's S3-A.1 and S3-E.3) hold.
Section 7 names each line of them that this plan reads another way. "VS
domain" and "card" are as there: a guest's partition, and a microSD
card.

## 1. What runs, and what each run shows

| Image | What its printed log shows when it passes | Boots |
| --- | --- | ---: |
| `anchor` | A protected VS domain beside an untrusted host: each denied access, the measured launch, and its pause and end at the host's request | 3 |
| `restart` | A VS domain restarted five times, by its peer, by its own reboot, and after a panic; and notices between the two | 3 |
| `remap` | Three declared changes, while both VS domains run, of who may read and who may write one page; and what each guest then finds | 3 |
| `k3-breach-g1` | Hostile code in the monitor's place on a guest's hart: M-mode's counts of what it refused are the declared sums | 2 |
| `k3-breach-c` | The same on the control hart | 2 |
| `two-guests` | Two Linux guests on two harts, to their end | 3 |
| `te-poc` | A page that one VS domain may write and the other may only read, with each denied access | 3 |
| `two-guests-shell`, `te-poc-shell`, `anchor-shell` | Typed input that reaches the chosen VS domain and no other | 2 each |

In every run M-mode also prints each hart's PMP entries: for the
monitor's three harts they must be their tables', and the other thirteen
must show no confinement and no count.

Each image is built by GCC. Eight are, byte for byte, the images that
the gates boot under QEMU. The two hostile-monitor images are the
board's own, as they were for M11-B, and QEMU boots them too. Each image
needs a card of its own: the firmware on the card carries the digest of
one image's description, and the monitor stops at a firmware that
carries another's.

**What a run does not show** is M11-B's limit, unchanged: these are
diagnostic runs on one board. Nothing reads the machine from outside, so
what M-mode and the monitor print is the only witness. The boot chain
and the real-time cores are trusted. A hostile-monitor image's counts
are sums, which do not tell one attempt from another. And the board does
not show the bytes that a restart put back, or, for `remap`, the page
tables in force, the further memory that they use, or the page's last
contents: only the tests under emulation read those.

## 2. What changes first

### 2.1 Fixes for what emulation hides

An audit by reading found these, but for one that the tests' own numbers
then showed: the wait of the guest that panics, in the second row. The
first two failed under the emulator too, once it had a console as slow
as the board's. None of the others has been seen to fail. Each fix has a
test that fails without it. For that one wait the test may also pass:
without it the emulator's runs came to 97 to 104 % of the bound, and the
board's own times of November give about the same.

| What may fail on a board | The fix |
| --- | --- |
| `remap`: two refused accesses every 20 ms print faster than the serial line carries, and the log's buffer fills | The guests pace themselves at 100 ms |
| `restart`: a pause waits behind a guest's boot messages, longer than its bound. So may the restart after a guest's panic | The host's script waits for the console at three points, and that guest's once, before its panic. The bounds stay |
| `restart`: the monitor clears a guest's interrupt files by the emulator's number of identities | It counts each file's registers on the hart itself, with interrupts masked and the one trap that the count expects contained; any other trap fails the restart. Every register found is cleared, and must then read zero |
| `restart`: the check that the earlier run's timer is off may read too early | While the timer's bit is the only one set, it reads again, for at most 2.7 ms. Any other bit, or that one still set, fails the restart as today |
| `restart`: memory between the parts of the saved copy is zero only under an emulator | The whole copy is cleared, and read back as zero, before anything is placed in it |
| `restart`: one result code of a discarded store ends the restart | No result of that store does; it has dropped the reservation either way |
| The judge of notices reads the order in which two harts' lines print | It reads the receiving hart's own lines, whose order is that hart's |
| The capture checker does not know one form of a restarted guest's request, and would refuse a good run | It reads that form too, by the same rule of hart and time |
| A shell image ends after 179 s on the board, which is short for a person at the keys | 24 minutes, for the three shell images alone |

Three more points need no change. U-Boot arms a 60-second watchdog, and
did in each of M11-B's boots from a card with the boundary on: it reset
the board in none, though the board then stood halted for up to four and
a half minutes. Harts 1 and 2 first enter the firmware when the monitor
starts them, by the vendor's sources, and that path fetches instructions
afresh. And `anchor`'s first request is close to its time limit, as it
was in the runs that passed. One point stays open, as the MVP README's
item 214.

**The files:** `mvp/`: `Makefile`; `mvp/guest/`: `pins.txt`;
`mvp/scenarios/remap/`: `scenario.json`; `mvp/scenarios/restart/`:
`scenario.json`, `steps.json`, `tests.json`; `mvp/src/`:
`mvp-executor.c`, `mvp-executor.h`, `mvp-hartmain.c`, `mvp-restart.h`,
`mvp-runtime.c`, `mvp-trap.S`; `mvp/tests/`: `check-capture.py`,
`check-image.py`, `check-remap.py`, `check-restart.py`,
`restart-cases.json`, `session-typist.py`; `mvp/tests/fixtures/`:
`qemu-remap-gcc-m16.log`, `qemu-restart-gcc-m18.log`; `mvp/tools/`:
`gen-dts.py`, `gen-scenario.py`; and the MVP README, the guide, and the
claim ledger.

### 2.2 The board's builds and tools

| What |
| --- |
| Ten images in place of M11-B's four, by one table |
| A sitting's own name; an image's failure told apart from a board stop; `restart`'s spare boots |
| The typed sessions with a card in |
| The judges of `restart` and `remap` on the serial log alone |
| The checks that nothing of the board's uses the memory that an image writes, with the further ranges of `restart` and `remap`: in the board's own Linux, at U-Boot's prompt, in each firmware's built-in device tree before a card is made, and in each log |
| A card given another image by its differing blocks; a card image for each size of card; and the boot ROM's lines, where a card of another model may add some |
| The comparison of the release candidate's board builds with the ones that ran |
| Each of the ten images under QEMU first, with the board's firmware settings, and with a console as slow as the board's |

**The files:** `mvp/`: `mvp`; `mvp/k3/`: `card.mk`, `common.mk`,
`firmware-pins.txt`, `firmware.mk`, `frame.mk`, `session.mk`,
`sitting-pins.txt`, `tree.mk`; `mvp/k3/fixtures/recipe/`:
`descriptor.json`; `mvp/tests/`: `check-capture.py`, `fake-uboot.py`,
`run-qemu.sh`, `run-tool-dry-run.sh`, `session-typist.py`,
`slow-console-dry-run.sh`, `slow_console.py`, `test-k3-card-device.py`,
`test-k3-extents.py`, `test-k3-form.py`, `test-k3-m13-run.py`,
`test-k3-session.sh`, `test-platform-probe.py`; `mvp/tools/`:
`evidence.py`, `k3-card-device.py`, `k3-card.py`, `k3-console.sh`,
`k3-firmware-rows.py`, `k3-frame.py`, `k3-preflight.sh`, `k3-recipe.py`,
`k3-sitting.py`, `k3-uboot.py`, `make-control.py`, `platform-probe.py`;
and the MVP README, the guide, and the claim ledger.

The firmware's own code, the boot chain's files, and the board's device
description do not change.

### 2.3 In this order

1. The fixes and the tools, with their tests, in the commits that follow
   this page for the same sign-off.
2. Before the sign-off, on the tree that is signed, but for the digests
   that its last commit adds: `./mvp/mvp check`; the board's build gate,
   on the host and in the evaluator, whose firmware must be equal; each
   of the ten images under QEMU, with the board's firmware settings and
   with the slow console; and the card images, each made for the size of
   each card that may hold it. The last commit holds the SHA-256 of each
   firmware and of each card image, and has a `./mvp/mvp check` of its
   own.
3. At the signed commit: the board's build gate again, whose firmware
   must be the signed ones.
4. The two cards, written and read back. Then the visit.

The files of section 2.1 are inputs of the verifier's two records.
`verify` runs whole at the release candidate, as for the fixes that were
signed after M18's result, and a verdict that changes there is a stop.
The two records are derived again after the runs, and signed apart
(S3-G.2, item 4). The two functions of M8's pilot, and the files that
fix their meaning, do not change.

## 3. The cards

Two microSD cards serve the visit: one of 32 GB, and one of 64 GB.

- **What a card holds** is M11-B's B-4, unchanged: the vendor's
  published boot files, the project's firmware in the firmware's place,
  and an environment that loads one image. The images themselves are on
  the board's NVMe drive, in the Beryllium partition.
- **Before a part,** each card is written whole, as B-4 has it, and read
  back whole. For both cards that is about an hour and a half, without
  the responsible human. The tool first says what a card holds: one of
  the project's card images, nothing, or something else. It writes over
  something else only at a card's first use, on his word for that card.
- **Between two images,** a card goes back to the workstation while the
  other card is at the board. In one insertion the tool does three
  things. It compares the blocks that differ between the two card
  images, about 12 MiB, with the old image: at any difference it writes
  nothing, and that is a board stop. It writes the new image's blocks.
  And it reads the whole card, which must be the new image. That one
  reading serves both images: every other block is the same in both, and
  nothing wrote it in between. So nothing of an earlier image stays,
  which is what B-4's rule is for. It takes about 7 minutes for the 32
  GB card, and 13 for the other.
- **After its last session** in a part, a card is read back whole.
- **The 64 GB card goes first,** because no card of its size has been in
  this board. If the board's first boot with it does not come from the
  card, no image has run: that sitting is closed, and the part starts
  again on the 32 GB card alone. The part then takes about half an hour
  more.
- **If the board prints nothing but its boot ROM's lines** after a
  reset, the tools do not reset it again. He takes the card out and
  presses the board's own reset button, and the board starts its own
  Linux. That sitting is recorded as stopped. The next one is a new
  sitting, whose first reading of the board's flash must equal the
  stopped one's first.

## 4. The visit

The responsible human is at the board throughout. Nothing starts without
his word: for each part, and for each card.

| Part | The images, in this order | Boots | Time |
| --- | --- | ---: | --- |
| A, what has changed most | `anchor`, `restart`, `remap`, `k3-breach-g1`, `k3-breach-c` | 13 | about an hour |
| B | `two-guests`, `te-poc`, `two-guests-shell`, `te-poc-shell`, `anchor-shell` | 12 | about an hour |

Part A comes first because a fix after it may change the monitor, and
then every image runs again. If an image of part A fails, he decides
whether part B is still worth running before the fix.

**Each part, step by step:**

1. The board runs its own Linux. The tools check it, and put the part's
   images on its NVMe drive.
2. The board halts. One reset takes it to the U-Boot prompt, from its
   own flash, and the tools read that flash: the reference for what
   follows.
3. For each image:
   1. He puts its card in and says so. The tool resets the board, which
      boots from the card and runs the image to its halt, in about half
      a minute. Nobody touches anything.
   2. That boot is judged. Then the next planned boot, by one reset.
   3. After the last one he takes the card out and says so. One reset
      takes the board back to the U-Boot prompt, from its own flash,
      which must read as it did before. He puts the card in the
      workstation's reader, for its next image.
4. One reset takes the board back to its own Linux, and the tools check
   it again.

The times are from M11-B's sittings of November 2026, and from the
workstation's measured speed with one of its cards.

**He may end a part early,** after any of its images. Once the card is
out and the flash has been read, he says so, and the closing steps
follow as they do after the last image. The record names the images that
did not run, and they run in a later sitting.

**A run that does not end in its time** is given up: the tool stops
typing, and the next step is the next reset, or the card out. Nothing
reads the card once the image is loaded.

**The typed sessions.** In a shell image's boots the console tool types
the lines of the image's session file, and no others, under item 8 of
the board policy: into the running monitor alone, never during the boot
chain, each line only after the line that it waits for, every key
recorded.

## 5. A pass, a failure, and a stop

- **A boot passes** when the capture checker, the boundary's judge, and,
  for `restart` and `remap`, the scenario's own judge accept its log.
- **An image passes** when all its planned boots pass and its session
  has closed: the card out, the flash unchanged, the card read back
  equal. Until its card is read, its result is pending.
- **`restart` may use two spare boots.** One may stand in for a boot
  whose only finding is a request or a restart that took more than half
  of the time that it is allowed, with everything else in that boot
  right. A request that ran out of time, any other finding, and any
  other image get none. It passes with three clean boots of at most
  five, and every attempt is kept.
- **An image's failure** is a verdict about its scenario: the monitor or
  a guest reports a failure, a judge refuses what they printed, or the
  run does not end. It is recorded, and the image's other planned boots
  are made. The visit then goes on with the next image, so that one
  visit tells of every image. Its fix is a range of its own for the
  responsible human's sign-off, and then every image whose bytes it
  changes runs again.
- **A board stop** ends the visit (section 8): only the closing steps
  follow, and the step that stopped is not tried again. Any failure of
  the boundary's checks is one, in every image. A fault of the tools
  themselves is not one: that step may be tried once more.

The record of the visit, redacted as M11-B's are, goes under
`mvp/results/`, with every attempt, for his sign-off. The claim's words
for it are M11-B's B-11, with the images named, and only for images that
passed.

## 6. The release candidate afterwards

The candidate is cut once the signed record has a pass for each of the
ten images, and the verifier's two records are signed again. It adds
texts alone. At it:

- the board's build gate runs again, the card images that the runs used
  are made again, and the ten images run again under QEMU with the
  board's firmware settings;
- a tool compares each boot image, firmware, and card image with the
  record of the boots that passed. Each must be the one that ran, byte
  for byte.

An image for which one differs is not passed: it runs on the board
again, and its new record is signed, before the release.

**A live scene on a board at the demonstration** is not in this plan. It
needs a plan of its own (the demonstration plan's Q7), written after the
visit, when it is known what has passed.

## 7. Accepted lines that this plan reads another way

| Where | Text | For this plan |
| --- | --- | --- |
| M11-B, B-4, narrowing 1 | "The whole card is written, every time" | Before each part. Within a part, by blocks (section 3) |
| M11-B, B-4, narrowing 3 | "nothing is typed in a session with a card" | The three shell images' session files are typed, under item 8 (section 4) |
| M11-B, B-8, on the boot ROM's lines | "whose captures must hold the same" | They must hold the same lines, in the same order. Others may stand among them, and are recorded: a card of another model may make the ROM print more |
| M11-B, stop B4 | "A card that the boot ROM or the SPL does not take" | For the 64 GB card's first boot, the part starts again on the other card (section 3) |
| M11-B, B-10, "The sittings, and their sessions", and stop B1 | Its four images and two sittings; "Any board step that this addendum's sittings do not name" | The ten images and two parts of section 4, and the steps named there |
| M11-B, stop B6 | "any other capture that the form refuses" | A board stop for the boundary's checks, in every image; an image's failure for the rest (section 5) |
| M11-B, stop B7 | "a change to the monitor's source or to an image of the candidate's; a change under a path that the proofs' records bind, without the re-proof that D-11 asks" | Lifted for the fixes of section 2.1 and no others. Their re-proof is section 2.3's last paragraph |
| S3-C's stop (e) | No change of the monitor's source beyond comments, unless an accepted plan names it | The files that section 2.1 lists |
| M18's design, 4.2, steps 7, 8, and 13; the M18 evidence record's readings 23 and 50 | As written: the files' registers, the store's result, and the timer's check | The fixes of section 2.1 depart from them. Neither page is edited |
| M18's plan, section 9, what is never to be said | "that a restart or a notification is shown on a real hart, or on the board" | That was for M18's result, whose runs were all under emulation. S3-G.2 has `restart` run on a board. A page may then say what section 1 says of it, and no more. The rest of that list stands |
| The limits of M16's claim and of M18's (`mvp/docs/claim-mappings.md`, `mvp/docs/claim-restart.md`) | "Nothing ran on the board"; "the board is not established" | They stand until the visit's record is signed. The commit that brings the record then proposes new words for the two, which say no more of the board than section 1 does |

Nothing else of those pages changes.

## 8. Board stops

Each ends the visit but for its closing steps, and returns the work to
the responsible human. The board policy's stops, S3-G's stop (u), and
M11-B's stops stand, as section 7 reads them. In this plan's words:

1. The board's own flash differs before and after a session, or a boot
   from a card finds it.
2. A card differs from its image when it is read back.
3. A boot that was not planned; or a board that names itself as another
   product, or with another size of memory.
4. Any failure of the boundary's checks, in any image: a hart whose PMP
   entries are not its table's, a record that is missing, a count that
   is not the declared one, or a fact of the firmware's banner that is
   not this board's.
5. A step of the tools that fails twice.
6. Anything that would need a line at U-Boot outside the recorded forms,
   a change of the firmware, or a write to the board's flash.
7. A fix that would need a file which section 2 does not list.

## 9. Questions and defaults

| ID | Question | Default | Alternative |
| --- | --- | --- | --- |
| QC1 | The images | The ten of S3-G.2, by GCC | Fewer, or Clang's too: about ten minutes for each |
| QC2 | The cards | The two that there are, a later image by blocks | Ten of one size, each written once: about 35 minutes for each part |
| QC3 | The parts | Part A on Sunday 3 January 2027, and part B on Monday 4 January | Both on one day; or later, if the tests before them find something |
| QC4 | An image's failure | The visit goes on with the next image | The visit ends |

## 10. What acceptance would authorize

- the changes that section 2 lists, each in the commits that follow this
  page for the same sign-off;
- the cards, written on the workstation once their digests are signed;
- the visit of section 4, on the responsible human's word for each part
  and each card, with him at the board; and the same again for an image
  that a fix has changed;
- the record of the visit, and its words by M11-B's B-11, for his
  sign-off.

It would authorize no other change of the monitor; no write to the
board's own flash; no change of the firmware's code; nothing sent to the
board over USB; no command to the reset dongle but the tools' `status`
and `reset`; no live scene on a board; no run on the K3 Pico-ITX;
nothing sent to another project; and no push, tag, or publication.

## Status record

```text
mvp_2_0_board_plan=accepted-if-its-proposing-commit-is-on-the-public-main-with-the-responsible-human's-sign-off;otherwise-proposed
mvp_2_0_board_plan_basis=mvp-plan.md-Plan-revision-S3-G;mvp-m11-board-addendum.md;the-board-policy-S3-A.1-and-S3-E.3
mvp_2_0_board_images=anchor;restart;remap;k3-breach-g1;k3-breach-c;two-guests;te-poc;two-guests-shell;te-poc-shell;anchor-shell;GCC;boundary-on
mvp_2_0_board_boots=25;two-spare-for-restart's-slow-paths-alone
mvp_2_0_board_visit=part-A-then-part-B;his-word-for-each-part-and-card;an-image's-failure-does-not-end-it;a-failed-boundary-check-does
mvp_2_0_board_changes=section-2's-lists;no-firmware-change
mvp_2_0_board_live_scene=not-here;a-plan-of-its-own-after-the-visit
mvp_2_0_board_questions=QC1-QC4;defaults
```
