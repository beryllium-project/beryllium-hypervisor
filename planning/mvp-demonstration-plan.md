<!-- SPDX-License-Identifier: GPL-3.0-only -->
<!-- Copyright (C) 2026 James Morris <jmorris@namei.org> -->

# The public demonstration plan

This plan bounds the public demonstration that Plan revision S3-F of
the [MVP plan](mvp-plan.md) sets out: its section S3-F.6, decision
D32, and question Q76. The responsible human's aim, which S3-F records,
is a public demonstration at the end of January 2027. S3-F.6 fixes the
demonstration's rules, and leaves the rest to "A page of its own,
proposed for his sign-off": "its scenes, its schedule, the date after
which the demonstrated build does not change, and any tool that runs
the scenes". This is that page.

It is written under S3-F's acceptance, which authorizes "the writing of
the demonstration's plan, as a proposal at its own exact commit". Three
read-only readings informed it: the project's accepted results, with
the commands and records that build, run, and judge them; public
practice for live demonstrations of systems software, and the terminal
tools that Fedora 44 packages; and the accepted board results, with the
board policy. Nothing was built or run for it. It sends nothing to
anyone, and names no venue.

## Status

**Proposed by the commit that adds this page**, on the public
development line, where each commit is prepared unsigned and the
responsible human signs it off and pushes it. If that commit is on the
public `main` with the responsible human's `Signed-off-by`, this plan
is accepted as written, with Q1 to Q12 at their defaults. Any other
answer needs a revised commit before the sign-off. The signed commit
differs from the one reviewed only by that line and its committer
date; if it must be rebased first, the internal record says so. The
project's internal records keep both commit IDs and the instruction.

The commit that adds this page comes after the range that closes the
MVP README's item 191, and after M21-2's three commits (the
AI-assistance disclosure's section 39, Revision 8 of the security
model, and M21's design), whose planning pages it updates beside them.
It is signed only after them: the command that signs it refuses while
any of them is unsigned, so its sign-off decides this plan alone. It
changes the text of no accepted document, and no file under `model/`
or `mvp/`.

## 1. What the demonstration is

- **A showing of accepted results**, under emulation, for people who
  do not know the project: what the monitor does, and what each
  accepted claim says, with its required limit. S3-F.6: "Accepted
  results: their images, their runs, and their records, under
  emulation, and on a board as far as accepted board results go."
- **One build.** The demonstrated build is one candidate whose gates of
  record passed and whose record is on the signed `main` (section 4).
  Every scene shows that build, or a record that its caption names.
- **Three kinds of scene**, each named on screen as what it is
  (section 5): a live run of the build's images, typed into by the
  presenter; a record, a file that the repository holds, shown as it
  is; and a recording, which replays a scene or a check made
  beforehand.
- **Not evidence.** S3-C.3's rule holds: "Scripted sessions are the
  evidence; a live session is a demonstration, not evidence". Nothing
  that the demonstration runs is a run of record, nothing of it lands
  in `mvp/results/`, and it changes no claim. It is not a release, and
  needs none: S3-F.4 governs releases.
- **No board session.** Board results are shown from their records
  (rule 9).
- **What is his.** S3-F.6 leaves to the responsible human "The talk,
  its slides, the venue, and anything sent to it." This plan prepares
  the scenes and a kit that runs them. It writes no slide, and names no
  venue (Q76's default: "Public text names no venue").

## 2. Inputs

- Plan revision S3-F of the [MVP plan](mvp-plan.md): S3-F.2, what MVP
  2.0 holds and how it is declared; S3-F.3, the minor releases, landed
  in release order (stop (t)); S3-F.4, the release process; S3-F.6, the
  demonstration's rules; stops (r) to (t); and Q76.
- The claim pages, each read with its required limit:
  `mvp/docs/claim.md` (MVP 1.0's claim, with its list of forbidden
  phrasings), `mvp/docs/claim-boundary.md` (M11),
  `mvp/docs/claim-device.md` (M15), `mvp/docs/claim-mappings.md` (M16),
  and `mvp/docs/claim-restart.md` (M18).
- The gates' records of the candidates on `main`, under `mvp/results/`
  (today the newest is M18's, `mvp/results/20261213-m18-candidate/`),
  with the verifier's and the CHERI check's records beside each.
- M7's live variant (the [M7 plan](mvp-m7-plan.md)'s Q12, and its D-2
  on output volume): `./mvp/mvp live` builds the shell images of
  `two-guests`, `te-poc`, and `anchor`, and prints a QEMU command for
  each, "a demonstration, never evidence". The scenarios' checked
  sessions, `mvp/scenarios/*/sessions/shell.json`, and the MVP's guide,
  `mvp/docs/guide.md`.
- The board results' records: release candidate 4's campaign on one K3
  COM260 (`mvp/results/20261105-com260-rc4/`), with the release's gates'
  record (`mvp/results/20261108-release/`); M11's two sittings on that
  board (`mvp/results/20261121-com260-m11b-first/` and
  `mvp/results/20261122-com260-m11b-second/`); and M19's campaign on one
  K3 Pico-ITX (`mvp/results/20261211-pico-itx-m19/`), with
  [the board's page](k3-pico-itx-board.md). The board policy (S3-A.1
  and S3-E), and the [M19 plan](mvp-m19-plan.md)'s rule 7 on privacy,
  are read, and not amended.
- The [M20 plan](mvp-m20-plan.md) and the [M21 plan](mvp-m21-plan.md),
  each of which says what the demonstration could show of it if its
  result is not accepted by then.
- [The CHERI platform](cheri-platform.md)'s page.
- Public sources, read for practice alone: guides to live
  demonstrations; Fedora 44's packages `util-linux-script` (2.41.6) and
  `asciinema` (3.0.0); and the documentation of QEMU 10.2's serial,
  monitor, record-and-replay, and snapshot options.

## 3. What is known at the start

- **What runs live.** Three scenarios have images made for a person at
  the console: `two-guests`, `te-poc`, and `anchor`, each built by
  `./mvp/mvp live` with GCC and with Clang; `check` never runs them. In
  them a VS domain's console is BusyBox's `sh`. The presenter moves the
  console between the VS domains with `~0` and `~1` at the start of a
  line, and types the guest's own commands: `be-chan`, which writes and
  reads the channel page in `te-poc`; `be-deny`, which makes a declared
  denied load or store; and `be-anchor`, which asks the protected VS
  domain for an answer, pauses it, or terminates it, in `anchor`, where
  only the host VS domain has a shell. Since M11, `main` builds its
  images with the physical boundary on, so a live run boots under it,
  and OpenSBI's banner lists its OpenSBI domains. `exit` in a shell ends
  it; when every VS domain has ended, the run ends and QEMU exits; and
  Ctrl-C ends QEMU at once, since the command gives it no monitor.
- **Two limits of a live run**, both of the monitor, which this plan
  does not change. Time: a run ends at 2^32 ticks of the 10 MHz
  timebase, about 7 minutes under QEMU (the `live` target's note in
  `mvp/Makefile`). Output: a VS domain's output ring holds 32 KiB, and
  a VS domain whose next line finds no room in it, with the room kept
  for a failure record, before hart 0 drains it, ends the run as
  `ring`; the sessions are written so that no command's output passes
  half of it, 16 KiB, which the capture checker judges in a scripted
  run (the M7 plan's D-2). A scene's typed lines are therefore short,
  and print little.
- **A candidate's gates' record.** Each result's candidate, and each
  release's, has a gates' record under `mvp/results/`, made at the
  candidate itself. Its `rc.txt` names the candidate's tree; its
  `host/images.sha256` lists every output of the candidate's build, the
  shell images' flat boot images, the firmware, and the device trees
  among them; and its `host/qemu/` keeps, for each run of the gates,
  the console, the capture checker's verdict, and each judge's record:
  the hostile-monitor runs' `.breach.txt`, the device path's `.io.txt`,
  the mapping protocol's `.remap.txt`, and the restart tests'
  `.restart.txt`. M18's candidate's record holds each of these.
- **Records are not runs.** The harness runs QEMU without `-icount`:
  each hart is a host thread, and the timer follows the host's clock.
  A new run of an image differs from its recorded run, and from a
  recording, in its tick counts, in the order of lines from different
  harts, and in the length of a restart's path, and it can fail where
  its record passed: on a slow or loaded host, `restart`'s runs go over
  their margin (the MVP README's item 200). A record, or a recording,
  shows the same bytes each time. QEMU's record and replay needs
  `-icount`, and its snapshots need a qcow2 drive, which the runs do
  not have: either would be a configuration that no accepted record
  ran.
- **Hosts.** Every build and run of record is on the project's
  workstation, which satisfies the tool lock: Fedora 44 on x86_64,
  with exact packages. "The MVP distributes no binary of any
  component" (`mvp/docs/licence-manifest.md`). At this writing the
  lock's QEMU is Fedora 44's `qemu-system-riscv-core` 10.2.2-1.fc44.
- **The measurement log.** A run's capture holds the log's lines as far
  as the run reaches: `BE_MVP:06`, `:19`, and `:20` in a run that
  completes; in the run whose measurement does not match, the launch
  and log records, then `BE_MVP:FAIL measurement`, before any VS domain
  starts. A record under `mvp/results/` is checked against its manifest
  by `python3 mvp/tools/evidence.py --verify DIR`, a check of its files
  alone. The verifier's records give each suite's verdict, and say that
  a verifier run is "evidence of these tools on these bytes, never a
  proof of the whole monitor". At M18's candidate a whole `./mvp/mvp
  check` took 5,616 s, and the candidate's gates ran from 00:15Z to
  09:46Z on 2026-12-13.
- **Boards.** The accepted board results are diagnostic board runs:
  release candidate 4's 25 runs on one K3 COM260 (2026-11-05); M11's
  two sittings on that board (2026-11-21 and 2026-11-22); and M19's 13
  runs of MVP 1.0's images on one K3 Pico-ITX (2026-12-11). Since M11
  the MVP's images ask for an SBI version that neither board's resident
  firmware reports, and the project's firmware reaches the COM260 on a
  microSD card alone (the M19 plan's section 1). No accepted plan names
  a further board session. A board's console prints, from reset,
  identifiers that the records keep out: their excerpts begin at
  U-Boot's `Autoboot in` line. The flat boot images that release
  candidate 4's campaign ran on the board have the digests that the
  release's record of its images gives them, and the same record lists
  each one's ELF, which the release's gates ran under QEMU.
- **The screen.** Fedora 44's default prompt shows the user's name, the
  host's name, and the directory. A shell can also emit sequences that
  do not show, such as a window's title and systemd's OSC 3008 context,
  whose fields can carry the machine and boot IDs, and every recording
  keeps them. `./mvp/mvp live` prints the clone's absolute paths, and a
  check's diagnostics name the paths that it reads. The guests'
  kernels are built with a fixed user and host name
  (`mvp/tools/build-guest.sh`). What reaches the screen is therefore
  chosen, and read as bytes before it is shown, and not only watched.
- **M20 and M21.** M20 is two results, Hermit's and the purpose-built
  runtime's, each with its own minor release; its build is under way,
  and lands after MVP 2.0 is cut. M21's design was proposed on
  2026-12-16, and its build waits for the design's sign-off. Each
  result, and then each minor release, comes later; S3-F.6 aims at them
  "before the demonstration where their results allow". If a result is
  not accepted by then, the M20 plan lets the demonstration show "the
  bake-off's record and the design, said to be of work whose result is
  not yet accepted, and claiming nothing", and the M21 plan its design,
  likewise; of M20 it also says: "The bake-off's record is scratch; the
  design reports it."
- **The CHERI platform.** Its check's record at each candidate
  (`mvp/results/*-cheri-check-*/summary.txt`) names the CHERI-aware
  monitor's build and its parts' verdicts. Its page says of that work
  that "none of it is evidence for the MVP's claim".

## 4. The demonstrated build, and the freeze

- **The freeze date is 2027-01-20** (Q2). At the end of that day, UTC,
  two things are fixed: the demonstrated build, and the presenting
  machine's tools (the QEMU package that the build's tool lock names,
  and the recording tool's package).
- **The demonstrated build** (Q3) is the newest candidate whose gates'
  record is on the signed public `main` at that time: MVP 2.0's release
  candidate once MVP 2.0 is cut, or a later release's; until then, the
  newest result's candidate, today M18's. It is named by its record,
  and built from the signed commit of `main` whose tree is the one that
  the record's `rc.txt` names.
- **Its name.** A release is named only if the build is that release's
  candidate. A build that is not is named by its record and its
  commit, never as a release, and nothing is called MVP 2.0 before MVP
  2.0 is declared (S3-F.2).
- **What it shows.** The accepted results that the build holds. A
  result whose candidate is newer than the build, or that is accepted
  after the freeze date, is not shown by its runs: rule 8 says what is
  shown of it.
- **The live scenes' boot inputs** are built from a clean clone at that
  commit, on the workstation, by `./mvp/mvp live`, which requires the
  build's tool lock: once a candidate's record is on `main`, while the
  workstation satisfies its lock, and the kit takes those of the build
  that the freeze date fixes. Each is compared with the SHA-256 that
  the record's `host/images.sha256` gives it: the flat boot image, the
  firmware, and the device tree of each live scene. QEMU boots the boot
  image's ELF, which holds "The same bytes as a flat file"
  (`mvp/docs/guide.md`) and comes from the same build; its own digest
  follows the build's directory. A difference is a stop (stop 5).
- **The kit is sealed** at the end of DEM-4. From then on it does not
  change without his word, and a change is checked as the kit was
  (rules 7 and 11).
- **If the dates slip.** If MVP 2.0 is not cut by the freeze date, the
  build is the newest result's candidate, and the scenes name its
  record, not a release. If the demonstration moves, the freeze date
  moves only by his word.

## 5. The scenes

Each scene has a kind, which its caption names:

- **live:** run by the presenter on the presenting machine from the
  kit, by the command that `./mvp/mvp live` printed for the
  demonstrated build, and typed into;
- **record:** files of the demonstrated build's gates' record, or of
  the record that the caption names, shown as they are, each judge's
  record as the witness and a console as an illustration;
- **recording:** a terminal recording made from the kit (DEM-4) and
  replayed, with the date on which it was made.

Every live scene has a recording of itself as its fallback. A scene's
mark is 1 if it is kept in any running order, and 2 if it is dropped
first when time is short; the minutes are estimates, narration
included. The running order and the time are the responsible human's.
Each scene's words are its claim page's sentences, named here by their
opening words and quoted whole in its caption (rule 12).

| # | Scene | Kind | What is shown | Its words | Mark | Min. |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | The build | record | A slate made from the frozen tree: the build, named as section 4 says, with its record and the dates of its gates; the accepted results that it holds, each with its date; and, if the build is a release's candidate, a recording of its tag's check by `git verify-tag` (DEM-4) | "a demonstration, never evidence" | 1 | 1 |
| 2 | Two Linux VS domains, one console | live | `two-guests`' shell image: its boot under the physical boundary, with OpenSBI's banner and the monitor's lines; each VS domain's shell; the console moved between them; in one, a fixed `echo` of a short token that someone watching gives (rule 2), so that the run is shown to be live | Live: "a demonstration, never evidence". The claim: `claim.md`'s sentence that begins "Over the one serial console", with its required limit's sentences that begin "The guests' software is a test input" and "The operator at the console and the typing tool are trusted inputs" | 1 | 4 |
| 3 | A channel, and two denials | live | `te-poc`'s shell image: a line written to the channel page by one VS domain and read by the other; a denied load and a denied store, each with hart 0's `BE_MVP:DENY` line and the guest's `MVPINIT 08 DENIED` line | Live: "a demonstration, never evidence". The claim: `claim.md`'s sentence that begins "In the `te-poc` and `anchor` scenarios", with its required limit's sentence that begins "Isolation is architectural only" | 1 | 3 |
| 4 | A host and a protected VS domain | live | `anchor`'s shell image: the host's request and the protected VS domain's answer; the host's denied store and denied load; the protected VS domain paused, then terminated, shown as actions with no claim of their own here | As scene 3, for `anchor`'s tested attempts | 1 | 3 |
| 5 | The measurement log, and a wrong one | record | The record's run of the image whose measurement does not match: its console, with the launch and log records, then `BE_MVP:FAIL measurement` before any VS domain starts, and its verdict; scene 2's live boot illustrates the lines of a run that completes | `claim.md`'s sentence that begins "For the Linux-guest runs the ledger identifies", with its required limit's sentence that begins "The log is a local identity, not attestation" | 1 | 2 |
| 6 | The physical boundary | record | The record's pair of runs of one of M11's hostile-monitor images, built with the boundary and without it: each run's judge record (`.breach.txt`), one line for each declared attempt with its outcome, and its verdict; a console as an illustration | `claim-boundary.md`'s sentences that begin "In the hostile-monitor test images" and "With the boundary built off", with its required limit's sentences that begin "This is emulation evidence", "The runs with the boundary off do not cover", and "What a breached hart prints is not evidence" | 1 | 3 |
| 7 | One device for one VS domain | record | The record's run of `io-service`: its judge record (`.io.txt`) and its verdict; its console as an illustration of the served VS domain's four requests answered, its pause of the service VS domain, its fifth request timing out, and its termination of the service | `claim-device.md`'s clause, with its required limit's sentences that begin "Nothing is claimed of hardware, of the K3, or of a board" and "The emulator's IOMMU model is trusted" | 2 | 2 |
| 8 | Changing a VS domain's mappings | record | The record's run of `remap`: its judge record (`.remap.txt`) and its verdict; its console as an illustration of the three declared states in turn | `claim-mappings.md`'s clause, with its required limit's sentence that begins "So no run shows that a fence is needed" | 2 | 2 |
| 9 | A restart | record | The record's runs of the test row `t-canary`, each stopped at a restart's completion point and read from outside the monitor: their judge records (`.restart.txt`) and verdicts; then the record's run of `restart`, whose console illustrates pauses and resumes, terminations and restarts, and notifications | `claim-restart.md`'s clause, with its required limit's sentences that begin "The restarts were tested under emulation alone", "The statements of the measured bytes and of the bound bits", and "A restart is not measured" | 1 | 3 |
| 10 | On two boards | record | Three parts, each labelled: (a) one of release candidate 4's runs on the K3 COM260, beside the release's gates' QEMU run of the same build, the flat board image and the ELF that QEMU boots linked through the release's image list; (b) M11's sitting lines on that board; (c) the K3 Pico-ITX page's comparison of its 13 runs of MVP 1.0's images with release candidate 4's. None of them ran the demonstrated build | (a) `claim.md`'s board clause, with its required limit's first sentence; (b) `claim-boundary.md`'s sentences that begin "On the board this is diagnostic evidence from one board" and "What M-mode prints there is the only witness"; (c) "The board record is diagnostic bring-up evidence for one K3 Pico-ITX board, its firmware, and its Fedora kernel." | 2 | 3 |
| 11 | What was checked, and how | record | The verifier's record at the build, or the newest at or below it (its suites' verdicts: WP and CN open, CBMC's results bounded model checks); the model check's line in the gates' record; and a recording of `evidence.py --verify` on the gates' record (DEM-4), a check of its files against its manifest that runs nothing again | "evidence of these tools on these bytes, never a proof of the whole monitor"; `claim.md`'s required limit's sentence that begins "The monitor's implementation is unproved" | 2 | 2 |
| 12 | The CHERI platform | record | The CHERI check's record at the build (Q9): the CHERI-aware monitor's build and its parts' verdicts | "none of it is evidence for the MVP's claim" | 2 | 1 |
| 13 | What comes next | record | M20's two results and M21's, each as rule 8 decides: its own records if it is accepted and in the build; otherwise its design, if it is on the signed `main` at the freeze date, labelled; otherwise nothing | A result's claim page and limit, if shown; otherwise its plan's words, "said to be of work whose result is not yet accepted, and claiming nothing", or the label of a result accepted after the build was frozen | 2 | 2 |

Scenes 1 to 6 and 9 take about 19 minutes, and all thirteen about 31.
Of the steps that are text (M13, M14, M17, and the H57 and H58
analyses), scene 1's slate gives the name and the date alone. M12's
work is bound for other projects, and has no scene, nor a line on the
slate.

## 6. Method and rules

1. **The build's own files.** A record scene shows files of a record as
   they are, each named in the scene sheet with its path. A live scene
   runs the QEMU command that `./mvp/mvp live` printed for the
   demonstrated build, with its paths made relative to the kit and
   nothing else changed; QEMU's standard error goes to the private
   directory (rule 4). No scene runs the harness again, or adds
   `-icount`, record and replay, a snapshot, or any other option of
   QEMU. If a file that a scene names is not in its record, the scene
   is left out.
2. **Typing.** The scene sheet holds each live scene's lines and waits:
   the steps of the scenario's checked session, and short lines of the
   guest's own commands. The presenter waits for the ready lines
   (`BE_MVP:15 INPUT_ARMED`, `BE_MVP:16 FOCUS none`, and each shell's
   `MVPINIT 11` line), types a focus sequence and waits for its
   `BE_MVP:16 FOCUS` line, and types each line only after the reply to
   the one before, with nothing typed ahead. The line that someone
   watching gives is a token of at most 16 letters and digits, typed
   into a fixed `echo` line; nothing else of theirs is typed. Nothing
   typed prints much: no `dmesg`, and no listing of a large file.
3. **The end of a live scene.** `exit` in each shell, and the run then
   ends and QEMU exits. A live scene that has not ended by its deadline
   on the scene sheet, or that fails, is ended with Ctrl-C; the
   terminal is restored; and the presenter plays the scene's recording,
   whose caption says that it is one. Nothing is mended on screen.
4. **The kit** is two directories, outside the project's repositories,
   assembled on the workstation after the freeze date (DEM-3 and DEM-4).
   The display directory holds the live scenes' boot inputs, the record
   files that the scenes show, the recordings, the scene sheet, the
   captions, and the scene scripts; it is sealed read-only, with a
   manifest of the SHA-256 of every file in it. The private directory
   holds the logs; it is never shown, never copied into the display
   directory, and never published.
5. **The presenting machine** (Q5) is the responsible human's: Fedora
   44 on x86_64. He copies the display directory to it twice, in two
   places. The kit's preflight checks there, before each rehearsal and
   on the day, first integrity: the copy against its manifest, refusing
   a missing, changed, or unlisted file. If integrity fails, nothing of
   that copy is shown: the other copy is checked and used, or the
   scenes are left out. Then compatibility: QEMU's executable, its
   SHA-256, and its package, as the demonstrated build's tool lock names
   them; the free memory that the live machine's 8 GiB needs;
   util-linux's `scriptreplay`; and a terminal of at least 100 columns.
   If only compatibility fails, each live scene is shown from its
   recording in the verified copy. Nothing is built there, and no scene
   needs the network.
6. **Recordings** (Q6) are made on the workstation from the kit, with
   util-linux's `script`, and replayed with its `scriptreplay`. Each is
   made in a shell started with an empty environment but for its
   terminal type, with a fixed prompt, no profile or start-up file, the
   kit as its working directory, and paths relative to it. A live
   scene's lines are typed into its recording from the scene sheet by
   tmux's `send-keys`, with the waits of rule 2. The checks that a
   scene shows (a tag's, a record's) are recorded there too, and never
   run on the presenting machine.
7. **What may reach the screen.** The display directory's files, and
   the live scenes' consoles, and nothing else. Before the kit is
   sealed, every display file is scanned, the recordings, the record
   files, the captions, and the scene sheet among them. The scan
   refuses each class of private data: those that the board records'
   tools refuse (`mvp/tools/evidence.py`: home and repository paths,
   UUIDs, the SSH target, MAC addresses, serial numbers, IP addresses,
   and a sitting's private digests and reader and USB identifiers);
   those that the M19 plan's rule 7 keeps private (identity properties,
   the kernel's command line, file systems' identifiers, U-Boot's
   environment, the memory map's reservations, and the digest of a file
   that holds one of them); and the host's own (the user's and the
   host's names, home paths, machine and boot IDs, and the title and
   context sequences that begin with an escape and `]`). Its controls
   are one copy for each class, seeded with that class alone, which it
   must refuse, and one clean copy, which it must pass. Each hit is
   read: a file that holds an identifier is not admitted, and a hit
   that is no identifier (a version number with the shape of an
   address, say) is recorded with that reading. A live scene's console
   is the emulated machine's: its boot inputs are the build's, as
   compared (section 4), and the same scene's recording has passed the
   scan.
8. **Work not yet accepted.** Each of M20's two results, and M21's, is
   decided apart. If it is accepted, and the build is its candidate or
   a later one, it is shown by its own records, with its claim page's
   words and limit; M21's result by its
   records of a report and its appraisal, never by a monitor's run.
   Otherwise, if its design is on the signed `main` at the freeze date,
   the design's summary is shown, "said to be of work whose result is
   not yet accepted, and claiming nothing", in the M20 plan's words,
   or, for a result accepted after the build was frozen, labelled so;
   for M20, the design's report of the bake-off, never the bake-off's
   scratch record. Otherwise nothing of it is shown.
9. **Boards: records only** (Q7). No board session, no command to a
   reset dongle, and no microSD card. A board scene shows only files
   that the repository holds, each from the rows that the scene sheet
   names: a run's excerpt, which begins at U-Boot's `Autoboot in` line,
   its checker's verdict, and the pages' tables. It shows no platform
   record whole, and no line that the records keep out.
10. **The screen.** About 100 columns, at a size that the room can
    read; a line longer than the width wraps, as M-mode's commit
    records do. The prompt is fixed, and names no user, host, or path.
11. **The scene scripts** (Q10) are the kit's own, outside the project's
    repositories and never committed: a preflight; one script that
    shows a scene's caption and then runs its live command, shows its
    record files, or replays its recording; and one that makes a
    recording on the workstation. They read only the display directory,
    and write only to the private directory. They change no file of any
    repository, so they change no file under `mvp/src` and no file that
    an accepted claim's evidence rests on (S3-F.6). They are read by one
    review round of another model family before the freeze date.
12. **The captions** are the scene sheet's. Each names its scene's kind
    and its result. A live scene's caption says "a demonstration, never
    evidence", and keeps what the run shows apart from what the accepted
    claim says, naming the record that the claim rests on. Each caption
    quotes its claim page's sentences whole, and gives rule 8's label
    where it applies. The scene sheet and the captions pass the
    release's text check and a scan for the claim's forbidden phrasings
    before the first rehearsal. Nothing in them calls the architecture
    final, or names a venue.
13. **Light work.** The dry runs before the freeze date are light work
    on the workstation, one QEMU run at a time, never beside a check of
    record. The build of the live scenes' boot inputs is a heavy step,
    run alone.

## 7. Where the work lives

The scene sheet, the captions, the scene scripts, the kit, and the dry
runs' logs are outside the project's repositories, on the workstation;
the kit's copies on the presenting machine are the responsible
human's. The project's internal records keep the kit's manifest digest,
the scripts' review and its answers, and, after the day, a short record
of what ran live, what from a recording, and what failed. Nothing of the
work lands on `main`: a later planning commit brings the roadmap's line
on the demonstration up to date, naming the build and no venue.

## 8. Work packages and schedule

| ID | Work package | When | Exit |
| --- | --- | --- | --- |
| DEM-1 | This plan, its review round, and the responsible human's sign-off | From 2026-12-17 | The sign-off |
| DEM-2 | The scene sheet, the captions, and the scene scripts; a dry run of each live scene on a scratch build of the signed `main` of the day; each record file that a scene names found in the newest candidate's record of the day; the scripts' review round; the captions' checks | After DEM-1; the dry run once MVP 2.0's release commit is signed, or on 2027-01-08 on the signed `main` of that day, whichever comes first | Each live scene ran once, with its time recorded; each named file found; every finding of the review answered; the captions' checks pass |
| DEM-3 | The build named (section 4); its live scenes' boot inputs, built as section 4 says and compared; the record files that the scenes show copied into the display directory | 2027-01-21 and 2027-01-22; a candidate's boot inputs may be built as soon as its record is on `main` | Every compare equal |
| DEM-4 | The recordings and the recorded checks, each made from the kit; every display file scanned (rule 7); the kit sealed, with its manifest | 2027-01-22 to 2027-01-24 | Every scan read, its controls as they must be; the manifest written; the kit sealed |
| DEM-5 | Rehearsal and the day: he copies the display directory twice, runs its preflight, and rehearses twice, on two days, each live scene live and from its recording; then the demonstration; then the internal record | From 2027-01-25 to the end of January 2027 | His |

The dates after the freeze date follow it if he moves it. Before the
freeze date nothing in DEM-2 is final: the dry run's builds are scratch,
and the scene sheet follows the line.

## 9. What may be said

- What the accepted claim pages say, each with its required limit, and
  facts of the results (S3-F.6). A scene names its kind, and a
  recording says when it was made.
- Never a phrasing of `claim.md`'s forbidden list; never that MVP 2.0's
  architecture is final, before the compatibility analysis is accepted
  and the responsible human has decided so (stop (r)); never that a
  board run is more than a diagnostic board run; and nothing of a
  board's security state beyond what the accepted pages say.
- A release is named only as section 4 says; work not yet accepted only
  as rule 8 says.
- No venue in any text of the plan's work (Q76). The talk and its
  slides are the responsible human's, and this plan writes neither.

## 10. Soft limits

| Kind | Soft limit |
| --- | --- |
| This page | 700 lines (Q12) |
| The scene scripts | 200 counted lines of shell, comments and blank lines not counted (Q12) |
| The scene sheet and the captions | None: text, checked by rule 12 |

The responsible human sets and re-sets each limit. If one would be
passed, the number goes to him first, and nothing more of that kind is
written before his answer.

## 11. Stop conditions

Each returns the work to the responsible human, with what stopped it.

1. A scene would need a change to a file under `mvp/src`, to any file
   that an accepted claim's evidence rests on, or to any tracked file of
   the project's repositories; or a new tool, target, or test in them.
2. A caption, the scene sheet, or a display file holds a phrasing of
   the claim's forbidden list, calls MVP 2.0's architecture final, says
   more than an accepted claim page with its required limit, or shows
   work not yet accepted without rule 8's label.
3. A file that a scene needs holds a private identifier that rule 7
   names, and cannot be replaced by one that is clean; or a private
   identifier reaches the screen.
4. Any step on a board, a reset dongle, or a microSD card, or a board
   powered as a scene.
5. A live scene's boot input differs from the SHA-256 that the
   demonstrated build's record gives it; or the build of those inputs
   fails, a workstation that no longer satisfies the build's tool lock
   among the causes.
6. A change of the demonstrated build after the freeze date, or of the
   sealed kit, without his word.
7. A scene would show anything of M12's work, any of M13's probe
   values, or a board's security state.
8. Anything sent to another project, an organizer, or a venue; or a
   publication of the kit, its recordings, or the scene sheet. Each is
   his act alone (Q11).
9. A scene would use `-icount`, QEMU's record and replay, or its
   snapshots.
10. A soft limit would be passed (section 10).

## 12. Accepted rules that this plan reads

It amends none.

| Rule | Where | How this plan reads it |
| --- | --- | --- |
| The demonstration's rules | S3-F.6 | Sections 1, 4, and 9, and rules 8 and 11 |
| A live session is a demonstration, not evidence | S3-C.3 | No scene is a run of record, and none adds a record |
| The landing order of minor releases | S3-F.3, stop (t) | Nothing of this plan's work lands on `main` |
| No architecture called final | S3-F.2, stop (r) | Section 9 and stop 2 |
| No venue in public text | Q76 | Section 9 and stop 8 |
| The output bound of a session | The M7 plan's D-2 | Section 3 and rule 2 |
| The board policy | S3-A.1 and S3-E, with M19's amendment for the K3 Pico-ITX | Not used: no board session (rule 9, stop 4) |
| Privacy of board data | The M19 plan's rule 7; the board records' tools | Rule 7 |
| What may be shown of M20 and M21 before their results | The M20 plan and the M21 plan | Rule 8, in their words |
| The claim's forbidden phrasings | `mvp/docs/claim.md` | Rule 12 and stop 2 |
| Publication and announcement are his | S3-F.4 | Stop 8 and Q11 |

## 13. Questions and defaults

| ID | Question | Default | Alternative |
| --- | --- | --- | --- |
| Q1 | The name | "The public demonstration", with no milestone number | A number that he gives it |
| Q2 | The freeze date | 2027-01-20 | A date that he names |
| Q3 | The demonstrated build | The newest candidate whose gates' record is on the signed `main` at the end of the freeze date, built from the signed commit with its tree; a release named only if the build is that release's candidate | MVP 1.0's release, `mvp-1.0`, with its own records |
| Q4 | Which scenes are live | Scenes 2, 3, and 4, from their GCC images, each with its recording | None: each from its recording |
| Q5 | The presenting machine | His own, with Fedora 44 on x86_64 and the lock's QEMU, from two copies of the sealed display directory, with no network | The workstation, shown over the network; or a recording of every live scene |
| Q6 | The recording tool | util-linux's `script` and `scriptreplay`, which Fedora 44 packages as `util-linux-script` | asciinema, which he installs on each machine that records or replays |
| Q7 | Boards | Records only: no board session, and no board powered as a scene | A live board scene, under a plan of its own and the board policy |
| Q8 | Work not yet accepted | As rule 8, decided for each of M20's two results and M21's | No scene of M20 or M21 |
| Q9 | The CHERI platform | Scene 12, the CHERI check's record at the build | A recording of the CHERI-aware monitor's live shell, its build and emulator pinned by a later step; or no CHERI scene |
| Q10 | The scene scripts | The kit's own, outside the repositories and never committed (rule 11) | None, the presenter typing each command from the scene sheet; or a tool in the repository, as a proposal of its own under S3-F.3's landing order |
| Q11 | Publication | Nothing of the kit, its recordings, or the scene sheet is published by this plan | Some of it published with the talk, by his act |
| Q12 | The soft limits | This page 700 lines; the scene scripts 200 counted lines | His numbers |

## What acceptance would authorize

- **DEM-2 to DEM-4**, by the owner session: the scene sheet, the
  captions, and the scene scripts, with the scripts' review round and
  the captions' checks; scratch builds and dry runs of the live scenes
  on the workstation, as light work, never beside a check of record;
  the builds of the live scenes' boot inputs that section 4 allows, each
  a heavy step run alone; and the recordings, the scans, and the sealed
  kit. The files that existing commands generate, in disposable scratch
  clones and in the kit, are part of that work.
- **DEM-5's preparation** for the responsible human: the kit, its
  preflight, and the scene sheet, for his rehearsals and the day.

It would not authorize:

- any change to a tracked file of the project's repositories, or to an
  accepted record, but the planning lines that record this plan's
  state, in later planning commits;
- any code, tool, test, target, scenario, gate, or claim of the
  project's;
- any step on a board, any command to a reset dongle, or any microSD
  card;
- any change to the workstation's or the presenting machine's
  packages, which are his;
- anything sent to anyone, or any publication, which stay his.

## Review record

One independent, read-only, automated review round reads this plan
before it is staged. Its findings and their disposition are in the
plan's review packet, in the project's internal records.

## Status record

```text
mvp_demonstration_plan=accepted-if-its-proposing-commit-is-on-the-public-main-with-the-responsible-human's-sign-off;otherwise-proposed
mvp_demonstration=S3-F.6;D32;Q76;the-responsible-human's-aim-a-public-demonstration-at-the-end-of-January-2027;no-venue-in-public-text
mvp_demonstration_rests_on=Plan-revision-S3-F;accepted-2026-12-10;fee63d03
mvp_demonstration_freeze=2027-01-20;the-build-and-the-presenting-machine's-tools-fixed;the-kit-sealed-at-DEM-4's-end
mvp_demonstration_build=the-newest-gated-candidate-whose-record-is-on-the-signed-main;built-from-the-signed-commit-with-its-tree;boot-inputs-compared-with-its-record
mvp_demonstration_scenes=13;live-2-3-4;record-1-and-5-to-13;recordings-as-fallbacks-and-of-checks
mvp_demonstration_work_packages=DEM-1-the-plan;DEM-2-the-scene-sheet-and-the-dry-run;DEM-3-the-boot-inputs;DEM-4-the-recordings-the-scans-and-the-sealed-kit;DEM-5-rehearsal-and-the-day
mvp_demonstration_scripts=the-kit's-own;outside-the-repositories;never-committed;at-most-200-counted-lines
mvp_demonstration_board=none;records-only
mvp_demonstration_claim=none;the-claim-pages'-words-with-their-required-limits
mvp_demonstration_stops=10
mvp_demonstration_questions=Q1-to-Q12-at-their-defaults
mvp_demonstration_review=one-round;22-findings;21-taken;1-in-part
mvp_demonstration_sent=nothing
```
