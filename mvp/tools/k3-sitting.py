#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jmorris@namei.org>
"""M11-B's sittings at the board, one step at a time.

  k3-sitting.py --sitting NAME --form first|second [--last] --plan PLAN
                --build DIR --gate DIR --cards DIR --usb DIR --source DIR
                [--observed FILE] [--sitting-pins FILE]
                [--session-file IMAGE=PATH ...] STEP
  k3-sitting.py --self-test --scratch DIR

Purpose: planning/mvp-m11-board-addendum.md, "The sittings, and their
sessions" (M11-B1). A sitting's steps, each a command of its own, run with
the responsible human at the board, their state in the run root
K3_RUN_ROOT: begin, preflight, stage, reading-0; for each session S of PLAN
(IMAGE:BOOTS:STAGED, mvp/k3/session.mk's), card-in-S, boot-S.1 to
boot-S.B, card-out-S, reading-S; then end. A sitting's NAME is its own
(mvp/k3/session.mk's), and FORM is the form of its images' board.json
(their `sitting`): first, the boundary off and the board's facts read
(observed.json's source); second, the boundary on and those facts held
(--observed). Every image of the plan is of that form; --last marks the
sitting after which the card reader's access rule goes. status prints the
inputs given
and each step's state, and contacts nothing. The order is
order_problem()'s; a refusal acts on nothing. A stop of the board
(BOARD_STOP: B and a number, j, 10, 12) is never taken up again, and
only the close-out follows it; any other stopped step may be taken up
once by its name (K3_SITTING_RESUME). He may end a sitting early, at a
session's boundary: end before the plan's last session, with no stop
standing, the card out, and the plan's first step not run a card-in, on
his word (K3_WORD=human-authorized:end-early, with K3_HUMAN_SAID), which
end's record keeps as early=card-in-N beside the images' lines; the
images that did not run are NOT-RUN, and that word is end's alone, refused
anywhere else (early_problem()). Every step is refused while
the driver's tree or the source holds cached bytecode under mvp/ or
bringup/ (bytecode_refusal(); mvp/README.md, item 141).

begin checks every input before it acts (the gate's record, each image's
board.json and the files it names by SHA-256, the sitting pins' firmware
lines, the expectations, the second sitting's observed facts, the card mode
of the tree's capture checker, the source's changes since the gate's
commit), records them in sitting/plan.txt, and a later step refuses when
one has changed. It takes the responsible human's word for the sitting
(K3_WORD=human-authorized:sitting-NAME), as card-in-S takes his word for
the session (human-authorized:session-IMAGE); K3_HUMAN_SAID is the UTC
time of his statement (his word, the card in, the card out), and the
begin of a sitting of the first form needs the rehearsal's date
(K3_REHEARSAL, B12).

card-in-S and card-out-S write card-slot.txt, the ledger whose last line
the console tool reads: nothing is typed while a card is recorded in
(B-4). card-in-S needs the card's record that put the image on it
(K3_RUN_ROOT/card/): its last whole write and read-back, or a rewrite
record from another image (tools/k3-card-device.py rewrite, which closes
the other image's session and opens this one's), whichever is the later;
the card known by its size, which those records give, and which no later
record of another image names; card.json of the card's size (--cards/IMAGE
or --cards/SIZE/IMAGE); and the sitting pins, the card's of its size, as
card_problem() and card_json_problem() check them. Before its other
rules, any record of the card that found it different from its image (a
rewrite's from_blocks=differ; a read-back's or a rewrite's region=NAME
differ) is stop B3, whichever image goes in next, before the card goes
in (card_differs()); a rewrite that read nothing (unread), or failed
after its writes, is refused, and made again. A write or rewrite of a
card of that size that began after the record that admits the image
revokes it, whatever its image and however it ended, or if it never
ended, but one that wrote nothing (held_problem()); a write or rewrite
without a UTC started= is refused (unstarted()). The
workstation's USB
bus is read as files (bus_stop()): at card-in-S and at a reading before
either acts, and at each boot's judgement.

boot-S.B: the console's reset (the banners within K3_CARD_BOOT_SECONDS,
120 by default: every boot from a card trains the memory in full), the
wait for the run's end (k3-uboot.py wait-end), the capture, the form
(tests/check-capture.py --mode card), the bus, the console's audit, and,
for restart's and remap's own images, the scenario's judge on the capture
alone (JUDGES). A shell image (its expectation's console input) has its
session file in the plan (--session-file IMAGE=PATH), which begin records
as an input, held to the SHA-256 that the expectation names, and which
card-in-S's line names by its path and SHA-256: the console tool types the
lines of the image's session file, and no others, under item 8 of the
board policy, into the running monitor alone, never during the boot
chain. boot-S.B starts the console tool's guest-type of it after the
reset, a child of its own process group, K3_GUEST_TYPING=human-authorized
given to that child alone after his word for the card (card-in-S's
word=human-authorized:session-IMAGE) and never taken from the caller, a
nonce of 16 hex digits from os.urandom, its records in the boot's
directory (typist.txt, typed.txt, nonce.txt, session.txt, steps.txt).
After a run that the board was not seen to end, the typist is stopped
first (TERM to its group, KILL after TYPIST_TERM s) and seen to have
ended, and recorded (typist=stopped), before the boot is judged; after
one that it was, waited for up to K3_TYPIST_SECONDS (TYPIST_SECONDS),
then stopped likewise; a typist that cannot be seen to end stops the
sitting, and no later step races it. A typist's own stop 10 (a banner) is
a stop of the board; its refusal a tool stop; any other end is recorded
(typist=session typist_status=N), and the form judges the capture with
what was typed (--typed, --nonce, --session), so that the image fails by
the form's finding. Two kinds of end that is not a pass: a stop of the board,
the card, or the chain (boot_stop()'s: the bus, the wait's outcome, the
form's findings of its card.board by card.stops (form_stop(),
form_class()), among them, for every image, each of M-mode's records and
of the boundary's judgement, the audit, the console, or a judge that gave
no verdict), after which nothing more is sent and only the close-out
follows; and an image's failure, a verdict about the scenario alone (the
form's findings of the monitor's or a guest's lines alone, with the
records right, the monitor's own BE_MVP:FAIL among them; a run that
never ends, whose records nothing printed, the form's card.absent, for
every image; or the judge's failure), which
the step records as run (verdict=FAIL, class image, or margin where the
judge's one finding is a path above half its window, one restart's two
measures counting as one (judge_class()), and all else passed), and the
sitting goes on: the session's other boots, each reset
for the boot before it, its card out, its reading, and the next session.
run.txt says whether the board was seen to halt (halt=). A plan's spare
boots (IMAGE:BOOTS+SPARES:STAGED), for restart's own image alone
(MARGINS), run only in place of a boot of class margin (spare_problem()):
three clean boots of at most five. end prints one line for each image,
PASS, PENDING, FAIL, or NOT-RUN, with its boots and its card's closing
evidence (image_lines(), closing()), and status the same: an image passes
only where its card, the one that its card-in admitted (card-in's record
keeps the admitting record, the card's size and SHA-256), was read back
equal after its card-out (card=equal); before that, PENDING
(card=unread); a card that differs, NOT-RUN (card=different). run.txt
names each input of the form by its path from the build and its
SHA-256, and the judge's verdict line. reading-N is
k3-env.sh reading N. The reading's reset, and a boot's reset when the
boot is taken up again, are given the flag of the session's last boot
that reached the board (reset_flag(), last_flag()): --hang after a boot
that never ended, --card-hang after a boot from the card that showed no
U-Boot banner; the console then admits a reset only on its own reading
of the log and the card's ledger (k3-console.sh's header), and a refusal
stops the step and returns the sitting to the responsible human.
end: Fedora (k3-env.sh fedora), the preflight again (B2 if its verdict
line is not the first's), and k3-card-device.py's command that removes the
card reader's access rule, printed and never run.

Records: sitting/steps/NN-STEP-aK.txt, attempt K of the plan's NNth step,
ending verdict=PASS, verdict=FAIL class=CLASS TEXT, or verdict=STOP
stop=LABEL TEXT; sitting/refusals.txt;
sitting/logs/, each tool's output. Every file is created exclusively, mode
0600, never through a symbolic link, in directories of mode 0700 of this
account's; card-slot.txt and refusals.txt are appended to.

Trust: the tree's tools by their fixed paths, never a path that a record
names; Python children as /usr/bin/python3 -I -B with no PYTHON* variable
(the release's security review, S-05); git read-only on the source; the
bus read as files. Scope: the sittings at the COM260 of mvp/k3/session.mk.
Exit status: 0 the step passed; 1 it stopped; 2 usage; 3 it recorded an
image's failure, and the sitting goes on; 5 refused, nothing acted.
"""

import argparse
import datetime
import fcntl
import hashlib
import json
import os
import pathlib
import re
import shutil
import signal
import stat
import subprocess
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
MVP_DIR = HERE.parent
# The tree that runs this driver, whose tools each step runs.
TREE = MVP_DIR.parent
PYTHON = "/usr/bin/python3"
GIT = "/usr/bin/git"
CONSOLE = HERE / "k3-console.sh"
ENV_TOOL = HERE / "k3-env.sh"
UBOOT = HERE / "k3-uboot.py"
PREFLIGHT = HERE / "k3-preflight.sh"
STAGE = HERE / "k3-stage.sh"
CARD_DEVICE = HERE / "k3-card-device.py"
CHECK_CAPTURE = MVP_DIR / "tests" / "check-capture.py"
GUEST_PINS = MVP_DIR / "guest" / "pins.txt"
SITTING_PINS = MVP_DIR / "k3" / "sitting-pins.txt"
TAG = "BE_MVP_K3_SITTING"
PASS, STOP, USAGE, FAILED, REFUSED = 0, 1, 2, 3, 5
# The forms of a sitting (board.json's `sitting`).
SITTINGS = ("first", "second")
STEP_FORM = re.compile(r"begin|preflight|stage|end|reading-(?:0|[1-9])|"
                       r"card-(?:in|out)-[1-9]|boot-[1-9]\.[1-9]")
IMAGE_FORM = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
STAGED_FORM = re.compile(r"be-mvp-[a-z0-9]+(?:-[a-z0-9]+)*-(?:gcc|clang)\.img")
WORD_FORM = re.compile(r"human-authorized:(?:(?:sitting|session)-"
                       r"[a-z0-9]+(?:-[a-z0-9]+)*|end-early)")
# His word for an early end of a sitting, at a session's boundary.
END_EARLY = "human-authorized:end-early"
UTC_FORM = re.compile(r"20[0-9]{2}-[01][0-9]-[0-3][0-9]T[0-2][0-9]:[0-5][0-9]:"
                      r"[0-5][0-9]Z")
DATE_FORM = re.compile(r"20[0-9]{2}-[01][0-9]-[0-3][0-9]")
SECONDS_FORM = re.compile(r"[1-9][0-9]{0,3}")
# A statement of his may be recorded at most this long after now: the
# typing of the time that he said it.
SLACK = 60
CARD_BOOT_SECONDS = 120
WAIT_SECONDS = 240
TAIL_SECONDS = 5
# A shell image's typist (k3-console.sh guest-type): how long it may run on
# after the run ended, longer than its longest wait (a ready line's, 120 s);
# and, when it is stopped, how long its process group has after TERM, then
# after KILL, to be seen to have ended.
TYPIST_SECONDS = 150
TYPIST_TERM = 5
TYPIST_KILL = 5
# A plan's session file of a shell image, --session-file IMAGE=PATH: an
# absolute path that card-slot.txt's fields can hold (no space or =).
SESSION_FILE = re.compile(r"([a-z0-9]+(?:-[a-z0-9]+)*)=(/[^\s=]+)")
HEX64 = re.compile(r"[0-9a-f]{64}")
COMMIT = re.compile(r"[0-9a-f]{40}")
GUEST_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}")
# A line of card-slot.txt: the card's state, then KEY=VALUE fields, a
# key a lower-case word (session_sha256 among them).
SLOT_LINE = re.compile(r"card=(?:in|out)(?: [a-z][a-z0-9_]*=[^ =]+)+")
RECORD_NAME = re.compile(r"([0-9]{2})-([a-z0-9.-]+)-a([12])\.txt")
# A stop of the board (the board plan's section 8): the addendum's B and a
# number, the bus's j, a banner while a session types (the console's 10),
# and an unexplained banner (its 12). A tool's stop, the console's other
# numbers, and the preflight's 3, 7, and 8 are not: such a step may be
# taken up once by its name.
BOARD_STOP = re.compile(r"B[0-9]+|j|10|12")
CARD_RECORD = re.compile(r"(write|readback|rewrite)-"
                         r"([a-z0-9]+(?:-[a-z0-9]+)*)-([1-9][0-9]*)\.txt")
# Each card record's time: a write's end, a read-back's start, and a
# rewrite's (tools/k3-card-device.py's records).
CARD_TIME = {"write": "ended", "readback": "started", "rewrite": "utc"}
PIN_LINE = re.compile(r"(firmware|card) ([a-z0-9]+(?:-[a-z0-9]+)*) "
                      r"sha256=([0-9a-f]{64}) bytes=([1-9][0-9]*)")
# What may change between the gate run's commit and a sitting's: the
# sitting pins, the observed facts, mvp/results/, and planning/.
AFTER_GATE = re.compile(r"mvp/k3/sitting-pins\.txt|mvp/k3/observed\.json|"
                        r"mvp/results/.+|planning/.+")
GATE_LAST = re.compile(r"BE_MVP_K3_GATE: PASS steps=[0-9]+ images=[0-9]+")
ROM_DEVICE = ("361c", "1001")
FASTBOOT = ("ff", "42", "03")
INTERFACE_NAME = re.compile(r"(usb[0-9]+|[0-9]+-[0-9]+(?:\.[0-9]+)*):"
                            r"[0-9]+\.[0-9]+")
TOOL_STOP = re.compile(r"STOP stop=(\S+) (.*)")
# The form (tests/check-capture.py --mode card): a stop that result.json's
# card.stops names, a finding that names its own stop, and its card mode
# in the usage.
FORM_STOP = re.compile(r"B[0-9]+")
FINDING_STOP = re.compile(r" \(stop B[0-9]+\)$")
# The scenario judges of a capture alone, by the expectation's scenario, for
# that scenario's own image: restart's paths and their windows, and remap's
# protocol, each by its subcommand judge; and the last line of the record
# that each writes (--out), which ends witness=capture, restart's with its
# count of paths above half their window (margin=N or none).
JUDGES = {"restart": ("check-restart.py", ("judge",)),
          "remap": ("check-remap.py", ("judge", "--capture-only"))}
# The own images whose judge may find a margin, the only ones that a plan
# may give spare boots.
MARGINS = ("restart",)
JUDGE_LAST = re.compile(r"BE_MVP_(RESTART|REMAP): (PASS|FAIL|MARGIN|UNMET)"
                        r"((?: \S+)*) witness=capture"
                        r"(?: margin=([1-9][0-9]*|none))?")
# One restart that a VS domain asked for, measured twice by restart's judge
# (tests/check-restart.py): the restart's path (hart 0's service, S ticks)
# and the request's (GA run B request N, P ticks), each above half its
# window (W ticks), and the judge's line of that request, which ties them.
RESTART_PATH = re.compile(r"finding path: VS domain [0-9]+'s restart into run "
                          r"[0-9]+, ([0-9]+) ticks, above half its window "
                          r"\(([0-9]+) ticks\)")
REQUEST_PATH = re.compile(r"finding path: G([0-9]+) run ([0-9]+) request "
                          r"([0-9]+) \(restart\), ([0-9]+) ticks, above half "
                          r"its window \(([0-9]+) ticks\)")
RESTART_CALL = re.compile(r"call fid=restart domain=([0-9]+) run=([0-9]+) "
                          r"seq=([0-9]+) path=([0-9]+) service=([0-9]+) "
                          r"window=([0-9]+)")
CARD_MODE = re.compile(r"--mode \{[a-z,]*\bcard\b[a-z,]*\}")
PLAN_SCHEMA = "be-mvp-k3-sitting-plan-v1"
STEP_SCHEMA = "be-mvp-k3-sitting-step-v1"
PLAN_PIN = re.compile(r"pin ([a-z0-9]+(?:-[a-z0-9]+)*)\.firmware "
                      r"sha256=([0-9a-f]{64}) bytes=([1-9][0-9]*)")
# The expectations' schemas: two-guests' (v1), te-poc's (v2), anchor's and
# its variants' (v3), io-service's (v4), remap's (v5), and restart's (v6);
# from v3 on an expectation may declare its measured inputs.
EXPECT_SCHEMAS = ("be-mvp-expect-v1", "be-mvp-expect-v2", "be-mvp-expect-v3",
                  "be-mvp-expect-v4", "be-mvp-expect-v5", "be-mvp-expect-v6")
BOARD_FILES = ("board_image", "expectation", "reference", "tree", "tables",
               "root", "check", "partition_authority")
BOARD_REQUIRED = ("board_image", "expectation", "tree", "root", "check")
ROLES = ("control", "vs-domain", "parked")
LOAD_LINE = re.compile(r"Autoboot in|bytes read in|md5 for|crc32 for|"
                       r"Moving Image from|Flattened Device Tree|"
                       r"Booting using the fdt|Loading Device Tree|"
                       r"Starting kernel|Bad Linux RISCV|Failed|"
                       r"not found|rror")
STAMP = re.compile(r"\[ *[0-9]+\.[0-9]+\] ")
# The flag that asks the console tool for its condition after a boot whose
# outcome left the board with no other reason for a reset, by that outcome
# (k3-console.sh reset); and the words that a step's stop gains when the
# console still refused the reset (its stop 1, the port-open rule's).
RESET_FLAGS = {"timeout": "--hang", "no-banners": "--card-hang"}
REFUSED_RESET = "the port-open rule holds no reason to reset now"
FLAG_WORDS = {
    "--hang": "the session's last boot having never ended",
    "--card-hang": "the session's last boot having shown no U-Boot banner"}


class Refused(Exception):
    """A step that may not run; nothing acted."""


class Stop(Exception):
    """A step that stopped: an addendum stop (B2 to B12), S3-E's j, a
    board tool's own stop number, or `tool`, and its text."""

    def __init__(self, label, text):
        super().__init__(f"stop={label} {text}")
        self.label, self.text = label, text


class Failed(Exception):
    """A boot that recorded an image's failure (section 4 of the board
    plan): its CLASS, image (the monitor's or a guest's lines, a run that
    never ends, or a scenario judge's failure) or margin (a judge's one
    finding a path above half its window), and its text. The step has
    run; the sitting goes on."""

    def __init__(self, kind, text):
        super().__init__(f"class={kind} {text}")
        self.kind, self.text = kind, text


class BusUnreadable(Exception):
    """An attribute of the workstation's USB bus that cannot be read."""


def utc(seconds=None):
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(seconds))


def epoch(text):
    """Seconds since the epoch of a UTC time of UTC_FORM; ValueError for
    any other text, or a time that does not exist."""
    if not UTC_FORM.fullmatch(text or ""):
        raise ValueError(f"{text!r} is not a UTC time")
    return datetime.datetime.strptime(text, "%Y-%m-%dT%H:%M:%SZ").replace(
        tzinfo=datetime.timezone.utc).timestamp()


def file_sha(path):
    digest = hashlib.sha256()
    with open(path, "rb") as file:
        for block in iter(lambda: file.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def first_word(text):
    return (text or "").split(" ", 1)[0]


def first_match(text, pattern):
    match = re.search(pattern, text, re.M)
    return match.group(0).strip() if match else ""


def read_json(path):
    """PATH's JSON, or None when it cannot be read or parsed."""
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def read_line(path):
    """The last line of PATH that is not blank, or ''."""
    try:
        lines = path.read_text(encoding="utf-8").split("\n")
    except OSError:
        return ""
    return next((line for line in reversed(lines) if line.strip()), "")


def read_text(path):
    """PATH's text, or '' where it cannot be read."""
    try:
        return path.read_text(encoding="utf-8")
    except OSError:
        return ""


def last_stop_text(text):
    """What follows a tool's last `STOP `, or its last line."""
    lines = [line for line in text.splitlines() if line.strip()]
    stops = [line.split("STOP ", 1)[1] for line in lines if "STOP " in line]
    return (stops or lines or ["no output"])[-1].strip()


def create(path, data):
    """PATH, created exclusively with mode 0600, never through a link."""
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL |
                         os.O_NOFOLLOW, 0o600)
    with os.fdopen(descriptor, "wb") as file:
        file.write(data if isinstance(data, bytes) else data.encode())


def append(path, text):
    """TEXT onto PATH, which must be a regular file of this account's."""
    info = os.lstat(path)
    if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid():
        raise Refused(f"{path.name} is not a regular file of this account's")
    descriptor = os.open(path, os.O_WRONLY | os.O_APPEND | os.O_NOFOLLOW)
    with os.fdopen(descriptor, "a", encoding="utf-8") as file:
        file.write(text)


def private_problem(info, uid):
    """Why a directory, by its lstat INFO, is not a run root's: it must be
    a directory, not a link, of UID's, of mode 0700; or None."""
    if stat.S_ISLNK(info.st_mode):
        return "is a symbolic link"
    if not stat.S_ISDIR(info.st_mode):
        return "is not a directory"
    if info.st_uid != uid:
        return "is not this account's"
    mode = stat.S_IMODE(info.st_mode)
    return None if mode == 0o700 else f"has mode {mode:04o}, not 0700"


def bytecode(tree):
    """The __pycache__ directories and .pyc files under TREE's mvp/ and
    bringup/, by their paths from TREE, sorted. python3 -B stops a tool
    from writing them, not from reading them: a tool that loads another by
    spec_from_file_location takes that module's NAME.cpython-*.pyc from
    __pycache__ beside it when the file's recorded source time and size
    match (mvp/README.md, item 141)."""
    found = []
    for top in ("mvp", "bringup"):
        for directory, names, files in os.walk(tree / top):
            here = pathlib.Path(directory).relative_to(tree)
            found += [(here / name).as_posix() for name in names
                      if name == "__pycache__"]
            found += [(here / name).as_posix() for name in files
                      if name.endswith(".pyc")]
            names[:] = [name for name in names if name != "__pycache__"]
    return sorted(found)


def bytecode_refusal(*trees):
    """Refused while one of TREES holds cached bytecode (bytecode()),
    which the rules on a tree's paths, git's tracked files, would not
    see."""
    for tree in dict.fromkeys(tree.resolve() for tree in trees):
        found = bytecode(tree)
        if found:
            more = f" and {len(found) - 1} more" if len(found) > 1 else ""
            raise Refused(
                f"{tree} holds cached bytecode, which a tool run as python3 "
                f"-B would read: {found[0]}{more} (mvp/README.md, item 141: "
                "remove each __pycache__ and .pyc under mvp/ and bringup/)")


def last_attempt(text):
    """TEXT from its last attempt_utc= line on (k3-env.sh's records hold
    one such line per attempt)."""
    index = text.rfind("\nattempt_utc=")
    return text if index < 0 else text[index + 1:]


def key_values(text):
    """The first value of each KEY=VALUE line of TEXT."""
    fields = {}
    for line in text.splitlines():
        key, separator, value = line.partition("=")
        if separator and re.fullmatch(r"[a-z0-9_.-]+", key):
            fields.setdefault(key, value)
    return fields


class Record:
    """One attempt's record, created exclusively, a line at a time."""

    def __init__(self, path, attempt):
        descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL |
                             os.O_NOFOLLOW, 0o600)
        self.file = os.fdopen(descriptor, "w", encoding="utf-8")
        self.stem, self.attempt = path.stem, attempt

    def line(self, text):
        self.file.write(text.replace("\n", " ") + "\n")
        self.file.flush()

    def close(self):
        self.file.close()


# ---------------------------------------------------------------- the plan
def parse_plan(text):
    """[(image, boots, staged, spares)] of PLAN, IMAGE:BOOTS:STAGED each,
    BOOTS the planned boots, or BOOTS+SPARES with one or two spare boots,
    each run only in place of a boot whose one finding was a margin
    (spare_problem()), nine boots at most."""
    sessions = []
    for item in (text or "").split():
        parts = item.split(":")
        boots = re.fullmatch(r"([1-9])(?:\+([12]))?", parts[1]) \
            if len(parts) == 3 else None
        if not boots or not IMAGE_FORM.fullmatch(parts[0]) or \
                not STAGED_FORM.fullmatch(parts[2]) or len(parts[2]) > 44 \
                or int(boots.group(1)) + int(boots.group(2) or 0) > 9:
            raise Refused(f"the plan's session {item!r} is not "
                          "IMAGE:BOOTS:STAGED, BOOTS a count or COUNT+SPARES")
        sessions.append((parts[0], int(boots.group(1)), parts[2],
                         int(boots.group(2) or 0)))
    if not 1 <= len(sessions) <= 9:
        raise Refused("the plan holds no session, or more than nine")
    for index, what in ((0, "image"), (2, "staged name")):
        names = [session[index] for session in sessions]
        if len(set(names)) != len(names):
            raise Refused(f"the plan names an {what} twice")
    return sessions


def plan_steps(sessions):
    steps = ["begin", "preflight", "stage", "reading-0"]
    for number, (_, boots, _, spares) in enumerate(sessions, 1):
        steps.append(f"card-in-{number}")
        steps += [f"boot-{number}.{boot}" for boot in
                  range(1, boots + spares + 1)]
        steps += [f"card-out-{number}", f"reading-{number}"]
    return steps + ["end"]


def step_kind(step):
    """(kind, session or reading number, boot) of a step's name."""
    match = re.fullmatch(r"(reading|card-in|card-out|boot)-([0-9])"
                         r"(?:\.([0-9]))?", step)
    if not match:
        return step, None, None
    boot = int(match.group(3)) if match.group(3) else None
    return match.group(1).replace("-", "_"), int(match.group(2)), boot


# -------------------------------------------------------------- the order
def attempts_of(directory, steps):
    """{step: [(attempt, path, last line)]} of the records under
    DIRECTORY; refused on a record of no step of the plan, attempts that
    are not 1, or 1 then 2, or an attempt after one that passed."""
    found = {step: [] for step in steps}
    names = sorted(os.listdir(directory)) if directory.is_dir() else []
    for name in names:
        match = RECORD_NAME.fullmatch(name)
        step = match.group(2) if match else None
        if step not in found or int(match.group(1)) != \
                steps.index(step) + 1:
            raise Refused(f"sitting/steps/{name} is the record of no step "
                          "of this plan")
        lines = [line for line in (directory / name).read_text(
            encoding="utf-8").splitlines() if line.strip()]
        found[step].append((int(match.group(3)), directory / name,
                            lines[-1] if lines else ""))
    for step, records in found.items():
        records.sort()
        if [number for number, _, _ in records] not in ([], [1], [1, 2]):
            raise Refused(f"{step}'s attempts are not 1, or 1 then 2")
        if len(records) == 2 and (records[0][2] == "verdict=PASS" or
                                  records[0][2].startswith("verdict=FAIL ")):
            raise Refused(f"{step} has an attempt after one that passed, "
                          "or that recorded an image's failure")
        if len(records) == 2 and state_of(records[:1]) == "board-stop":
            raise Refused(f"{step} has an attempt after one that stopped "
                          "the board")
    return found


def state_of(records):
    """A step's state by its last attempt: passed; failed, a boot that
    recorded an image's failure, or margin, one whose one finding was a
    margin (FAILED_CLASSES), each a step that has run; board-stop, a stop
    of the board (BOARD_STOP), never taken up again; stopped, or
    failed-twice (B10); or not-run."""
    if not records:
        return "not-run"
    last = records[-1][2]
    if last == "verdict=PASS":
        return "passed"
    found = re.fullmatch(r"verdict=FAIL class=(image|margin) .*", last)
    if found:
        return "failed" if found.group(1) == "image" else "margin"
    found = re.fullmatch(r"verdict=STOP stop=(\S+)(?: .*)?", last)
    if found and BOARD_STOP.fullmatch(found.group(1)):
        return "board-stop"
    return "failed-twice" if len(records) == 2 else "stopped"


# A step that has run: it is not run again, and the next may follow it.
DONE = ("passed", "failed", "margin")


def spare_problem(step, states, sessions):
    """Why STEP, a spare boot of its session (parse_plan()'s SPARES), may
    not run, or None (None too for a step that is no spare): a spare runs
    only in place of a boot whose one finding was a margin, after every
    boot before it has run, while no boot of the session recorded any
    other failure and fewer than its planned boots have passed."""
    kind, number, boot = step_kind(step)
    if kind != "boot":
        return None
    planned, spares = sessions[number - 1][1], sessions[number - 1][3]
    if boot <= planned:
        return None
    before = []
    for earlier in range(1, boot):
        state = states[f"boot-{number}.{earlier}"]
        if state not in DONE:
            # A spare passed over passes over each after it; a boot yet to
            # run leaves the spare to be judged after it.
            return spare_problem(f"boot-{number}.{earlier}", states,
                                 sessions) if earlier > planned else None
        before.append(state)
    if "failed" in before:
        return (f"{step} is a spare boot, and a boot before it recorded an "
                "image's failure other than a margin: the image has failed")
    if before.count("passed") >= planned:
        return (f"{step} is a spare boot, and {planned} boots have passed: "
                "the image has passed")
    if before.count("margin") < boot - planned:
        return (f"{step} is a spare boot, run only in place of a boot whose "
                f"one finding was a margin: {before.count('margin')} such "
                f"boots for spare {boot - planned} of {spares}")
    return None


def order_problem(step, steps, states, card, session, resume,
                  sessions=None, early=False):
    """Why STEP may not run now, or None. STATES maps each step to its
    state; CARD and SESSION are card-slot.txt's; RESUME is
    K3_SITTING_RESUME; SESSIONS parse_plan()'s, for its spare boots; EARLY,
    his word for an early end given (END_EARLY). The rules in their order:
    the sitting has not ended; the word is end's alone; the step has not
    run (passed, or recorded an image's failure), nor stopped the board,
    nor failed twice (B10); a stopped step is taken up only with its name;
    then its place in the plan, where a spare boot that may not run
    (spare_problem()) is passed over, and is refused itself, and end
    before the plan's last session only as an early end (early_problem());
    after a stop of the board, anywhere, only the close-out: no step is
    taken up again, and the word is refused."""
    if states["end"] == "passed":
        return "the sitting is closed: end has passed"
    if early and step != "end":
        return (f"K3_WORD={END_EARLY} is end's alone, for an early end "
                "between two sessions")
    state = states[step]
    if state == "passed":
        return f"{step} has passed; a step that has passed is not run twice"
    if state in DONE:
        return (f"{step} recorded an image's failure; a step that has run "
                "is not run twice")
    if state == "board-stop":
        return (f"{step} stopped the board: a stop of the board is not "
                "taken up again, named by K3_SITTING_RESUME or not; only "
                "the close-out follows it")
    if state == "failed-twice":
        return (f"B10: {step} has failed twice; the tools do not try it a "
                "third time")
    if state == "stopped" and resume != step:
        if resume:
            return f"K3_SITTING_RESUME names {resume}, not {step}"
        return (f"{step} stopped; K3_SITTING_RESUME={step} takes it up, once "
                "its cause is dealt with")
    if state != "stopped" and resume:
        return f"K3_SITTING_RESUME={resume}, but {step} has not stopped"
    board = next((name for name in steps
                  if states[name] == "board-stop"), None)
    stopped = board or next((name for name in steps if states[name] in (
        "stopped", "failed-twice")), None)
    index = steps.index(step)
    if board is None and (stopped is None or stopped == step):
        spare = spare_problem(step, states, sessions) if sessions else None
        if spare:
            return spare
        pending = first_pending(steps[:index], states, sessions)
        if step == "end" and (pending is not None or early):
            return early_problem(pending, card, early)
        return None if pending is None else f"{pending} has not passed"
    if early:
        return (f"K3_WORD={END_EARLY} is not for a sitting that stopped: "
                "the close-out's end takes no word")
    kind, number, _ = step_kind(step)
    if kind == "card_out" and card == "in" and session == number:
        return None
    if kind == "reading" and number and \
            states[f"card-out-{number}"] == "passed":
        return None
    if kind == "end":
        return None if card == "out" else (
            "end needs the card recorded out: the card is recorded in")
    if board:
        return (f"the board stopped at {board}: after a stop of the board "
                "only the close-out (card-out while the card is in, the "
                "reading after it, end once the card is out) may run")
    return (f"the sitting stopped at {stopped}: after a stop only {stopped} "
            "again, or the close-out (card-out while the card is in, the "
            "reading after it, end once the card is out), may run")


def first_pending(steps, states, sessions=None):
    """The first of STEPS that has not run (passed, or recorded an
    image's failure), a spare boot that may not run passed over; or
    None."""
    return next((name for name in steps if states[name] not in DONE and not (
        sessions and spare_problem(name, states, sessions))), None)


def early_problem(pending, card, early):
    """end's problem, or None, where no stop stands and PENDING is the
    plan's first step not run before end (None where every session has
    run): an early end, on his word (EARLY), only at a session's boundary,
    PENDING a card-in, with the card recorded out. Without the word, the
    refusal names it where it would serve; the word where every session
    has run, or within a session, refused."""
    if pending is None:
        return (f"K3_WORD={END_EARLY} is for an end before the plan's last "
                "session; every session has run, and end takes no word")
    kind = step_kind(pending)[0]
    if not early:
        return f"{pending} has not passed" + (
            f"; an early end, before it, needs K3_WORD={END_EARLY} and "
            "K3_HUMAN_SAID, his word and its time" if kind == "card_in"
            else "")
    if kind != "card_in":
        return (f"{pending} has not passed: an early end "
                f"(K3_WORD={END_EARLY}) comes between two sessions, before "
                "a card-in, never within a session")
    if card != "out":
        return "end needs the card recorded out: the card is recorded in"
    return None


# --------------------------------------------------------- the card's slot
def read_ledger(path):
    """card-slot.txt's lines, each {key: value}; refused unless the file is
    a regular file of this account's and every line a whole card= line:
    the rule fails closed."""
    try:
        info = os.lstat(path)
    except FileNotFoundError:
        raise Refused("no card-slot.txt in K3_RUN_ROOT: begin first") \
            from None
    if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid():
        raise Refused("card-slot.txt is not a regular file of this account's")
    ledger = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        if not SLOT_LINE.fullmatch(line):
            raise Refused(f"card-slot.txt holds {line!r}, not a card= line")
        ledger.append(dict(part.split("=", 1) for part in line.split(" ")))
    if not ledger:
        raise Refused("card-slot.txt holds no card= line")
    last = ledger[-1]
    if last["card"] == "in" and not (
            re.fullmatch(r"[1-9]", last.get("session", "")) and
            last.get("image")):
        raise Refused("card-slot.txt records a card in without its session "
                      "and image")
    return ledger


def slot_state(ledger):
    """(card, session) of the ledger's last line."""
    last = ledger[-1]
    return last["card"], int(last["session"]) if last["card"] == "in" \
        else None


def banner_label(text, ledger):
    """B3 when the unexplained banner that TEXT names (`at OFFSET`) lies
    inside a card session of the ledger, else the console's 12."""
    match = re.search(r" at ([0-9]+)", text)
    if not match:
        return "12"
    offset, start = int(match.group(1)), None
    for fields in ledger:
        at = int(fields.get("log_offset", "0"))
        if fields["card"] == "in":
            start = at
        elif start is not None:
            if start <= offset < at:
                return "B3"
            start = None
    return "B3" if start is not None and offset >= start else "12"


# ----------------------------------------------- his word, times, and date
def word_problem(value, expected):
    if value is None:
        return (f"needs K3_WORD={expected}, the responsible human's word "
                f"for this {expected.split(':')[1].split('-')[0]}")
    if not WORD_FORM.fullmatch(value):
        return "K3_WORD is not of its form, human-authorized:WHAT"
    if value != expected:
        return (f"K3_WORD is the word for {value.split(':', 1)[1]}, not "
                f"{expected.split(':', 1)[1]}")
    return None


def said_problem(value, now, after=None, after_name=None):
    """K3_HUMAN_SAID's problem, or None: a real UTC time, at most SLACK s
    after NOW, and not before AFTER, the time that AFTER_NAME ended."""
    if value is None:
        return ("needs K3_HUMAN_SAID, the UTC time of the responsible "
                "human's statement")
    if not UTC_FORM.fullmatch(value):
        return ("K3_HUMAN_SAID is not a UTC time of the form "
                "YYYY-MM-DDTHH:MM:SSZ")
    try:
        said = epoch(value)
    except ValueError:
        return f"K3_HUMAN_SAID={value} is not a real time"
    if said > now + SLACK:
        return f"K3_HUMAN_SAID={value} is later than now"
    if after is not None and said < after:
        return f"K3_HUMAN_SAID={value} is before {after_name} ended"
    return None


def rehearsal_problem(value, today):
    """K3_REHEARSAL's problem, or None: the date, not after TODAY, of the
    rehearsal's passing record (B12)."""
    if value is None:
        return ("B12: the first sitting's begin needs K3_REHEARSAL, the date "
                "of the rehearsal's passing record")
    if not DATE_FORM.fullmatch(value):
        return "K3_REHEARSAL is not a date of the form YYYY-MM-DD"
    try:
        date = datetime.date.fromisoformat(value)
    except ValueError:
        return f"K3_REHEARSAL={value} is not a real date"
    if date > today:
        return f"K3_REHEARSAL={value} is after today"
    return None


def seconds_value(environ, name, default, form=None):
    """A time limit of the environment: NAME's value, or DEFAULT."""
    value = environ.get(name)
    if value is None:
        return default
    if form is not None and not form.fullmatch(value):
        raise Refused(f"{name}={value!r} is not of its form")
    try:
        seconds = float(value)
    except ValueError:
        raise Refused(f"{name}={value!r} is not a number of seconds") \
            from None
    if not 0 < seconds <= 9999:
        raise Refused(f"{name}={value!r} is out of range")
    return seconds


# ------------------------------------------------------- the card's records
def sitting_pins(path):
    """{(kind, image) or, for a card, (kind, image, bytes): (sha256, bytes)}
    of the sitting pins: comments and blank lines aside, every line
    `firmware|card IMAGE sha256=HEX bytes=N`, a firmware line once for each
    image, a card line once for each image and size."""
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as error:
        raise Refused(f"the sitting pins {path} cannot be read "
                      f"({error.strerror})") from None
    pins = {}
    for number, line in enumerate(text.splitlines(), 1):
        if not line.strip() or line.startswith("#"):
            continue
        match = PIN_LINE.fullmatch(line)
        if not match:
            raise Refused(f"the sitting pins' line {number} is not "
                          "`firmware|card IMAGE sha256=HEX bytes=N`")
        key = (match.group(1), match.group(2)) + (
            (int(match.group(4)),) if match.group(1) == "card" else ())
        if key in pins:
            raise Refused(f"the sitting pins name {' '.join(map(str, key))} "
                          "twice")
        pins[key] = (match.group(3), int(match.group(4)))
    return pins


def last_records(directory, image):
    """(write, readback, rewrite): the card's last write record, read-back,
    and rewrite record of IMAGE under DIRECTORY, by their numbers, each
    (name, fields), or None."""
    last = {"write": None, "readback": None, "rewrite": None}
    names = sorted(os.listdir(directory)) if directory.is_dir() else []
    for name in names:
        match = CARD_RECORD.fullmatch(name)
        if match and match.group(2) == image:
            kind, number = match.group(1), int(match.group(3))
            if last[kind] is None or number > last[kind][0]:
                last[kind] = (number, name)
    return tuple(None if last[kind] is None else (
        last[kind][1], key_values((directory / last[kind][1]).read_text(
            encoding="utf-8"))) for kind in ("write", "readback", "rewrite"))


def card_events(directory):
    """[(time, kind, image, name, fields)] of the card's records under
    DIRECTORY, by their times (CARD_TIME); None for a time that is not a
    UTC time."""
    events = []
    names = sorted(os.listdir(directory)) if directory.is_dir() else []
    for name in names:
        match = CARD_RECORD.fullmatch(name)
        if not match:
            continue
        fields = key_values((directory / name).read_text(encoding="utf-8"))
        try:
            at = epoch(fields.get(CARD_TIME[match.group(1)]))
        except ValueError:
            at = None
        events.append((at, match.group(1), match.group(2), name, fields))
    return events


def card_differs(directory):
    """Stop B3, (label, text), where any of the card's records under
    DIRECTORY found a card that differs from its image, whichever image
    goes in next: a rewrite whose changed blocks were not the old image's
    (from_blocks=differ), or a rewrite or a read-back with a region that
    differs (region=NAME differ, each region= line read); else None."""
    names = sorted(os.listdir(directory)) if directory.is_dir() else []
    for name in names:
        found = differing(directory, name)
        if found:
            return "B3", (f"card/{name}: {found}: a card that differs "
                          "from its image, a stop of the board whichever "
                          "image goes in next")
    return None


def differing(directory, name):
    """The first line of the card's record NAME under DIRECTORY that
    finds the card different from its image, or None: a read-back's or a
    rewrite's region=NAME differ, or a rewrite's from_blocks=differ."""
    match = CARD_RECORD.fullmatch(name)
    if not match or match.group(1) == "write":
        return None
    text = (directory / name).read_text(encoding="utf-8")
    return next((line for line in text.splitlines()
                 if re.fullmatch(r"region=\S+ differ(?: .*)?", line) or
                 match.group(1) == "rewrite" and
                 line.startswith("from_blocks=differ")), None)


def closing(directory, image, admitted, said):
    """The closing evidence of IMAGE's session (the board plan's section
    5), (state, record's name or None), of the card that its card-in
    admitted (ADMITTED, card-in's record: admitted=, the write or rewrite
    record's name; card_bytes=; card_sha256=) after its card-out (SAID,
    his said= time): of the card's records under DIRECTORY that began
    after SAID, the last read-back that names the admitted record
    (write_record=), or rewrite from IMAGE, each of the admitted card's
    bytes and SHA-256 (a rewrite's from_sha256=): equal where the
    read-back passed, or the rewrite did (card_rewrite=passed); different
    where it found the card not its image (differing()); else, or with
    none, unread."""
    name, size, digest = (admitted.get(key) for key in (
        "admitted", "card_bytes", "card_sha256"))
    try:
        after = epoch(said)
    except ValueError:
        return "unread", None
    found = []
    for _, kind, _, record, fields in card_events(directory):
        try:
            began = epoch(fields.get("started"))
        except ValueError:
            continue
        if not name or began <= after or fields.get("card_bytes") != size:
            continue
        if kind == "readback" and fields.get("card_sha256") == digest and \
                first_word(fields.get("write_record")) == name:
            found.append((began, record,
                          first_word(fields.get("verdict")) == "PASS"))
        elif kind == "rewrite" and fields.get("from") == image and \
                fields.get("from_sha256") == digest:
            found.append((began, record,
                          fields.get("card_rewrite") == "passed"))
    if not found:
        return "unread", None
    _, record, passed = max(found)
    return ("equal" if passed else "different" if differing(
        directory, record) else "unread"), record


def unstarted(directory):
    """The first write or rewrite record under DIRECTORY without a UTC
    started=, whose beginning cannot be placed, or None."""
    for _, kind, _, name, fields in card_events(directory):
        if kind == "readback":
            continue
        try:
            epoch(fields.get("started"))
        except ValueError:
            return name
    return None


def rewrite_of(directory, image):
    """(name, fields, stop) of IMAGE's last rewrite record where the last
    record that put IMAGE on a card, by time, is a rewrite and not a whole
    write: STOP, (label, text), where the rewrite found the card not the
    other image's after that image's session (from_blocks=differ, with its
    first differing offset: stop B3, a card that differs from its image);
    None where the last was a whole write, or there is none. A rewrite
    that read no block (from_blocks=unread) or failed after its writes is
    no stop: card_problem() refuses it, and it is made again."""
    events = [event for event in card_events(directory)
              if event[2] == image and event[1] in ("write", "rewrite")]
    if not events or any(event[0] is None for event in events):
        return None
    _, kind, _, name, fields = max(events, key=lambda event: event[0])
    if kind != "rewrite":
        return None
    blocks = fields.get("from_blocks", "")
    if blocks.startswith("differ"):
        return name, fields, ("B3", (
            f"{name}: the card was not {fields.get('from', 'its image')}'s "
            f"image after its session (from_blocks={blocks}): a card that "
            "differs from its image"))
    return name, fields, None


def card_problem(directory, image, sitting, pins, partition, staged,
                 staged_name, described=None):
    """The first reason that the card of IMAGE may not go in, or None: its
    write record and read-back, or the rewrite record that put IMAGE on it
    (in DIRECTORY), whichever is the later; the card known by its size,
    which no later record of another image names; the sitting pins PINS
    (the card's of its size), the preflight's PARTITION, the STAGED names,
    and board.json's STAGED_NAME; DESCRIBED, card.json's fields, give a
    rewritten card's firmware, staged image, and partition."""
    name = unstarted(directory)
    if name:
        return (f"card/{name} has no UTC started=: a write or rewrite whose "
                "beginning cannot be placed")
    rewrite = rewrite_of(directory, image)
    if rewrite is not None:
        return rewrite_problem(directory, image, rewrite, pins, partition,
                               staged, staged_name, described, sitting)
    write, readback, _ = last_records(directory, image)
    if write is None:
        return f"no write record of {image} in K3_RUN_ROOT/card"
    write_name, written = write
    if first_word(written.get("verdict")) != "PASS":
        return f"the last write record of {image}, {write_name}, did not pass"
    if readback is None:
        return f"no read-back of {write_name}"
    read_name, read = readback
    if first_word(read.get("verdict")) != "PASS":
        return f"the read-back did not pass ({read_name})"
    named = first_word(read.get("write_record"))
    if named != write_name:
        return (f"the read-back names {named or 'no write record'}, not "
                f"{write_name}")
    try:
        if epoch(read.get("started")) < epoch(written.get("ended")):
            return "the read-back started before its write ended"
    except ValueError:
        return f"{read_name} or {write_name} has no UTC started= or ended="
    for key, want in (("image", image), ("sitting", sitting)):
        for name, fields in (write, readback):
            if fields.get(key) != want:
                return f"{name} is of {key} {fields.get(key)}, not {want}"
    for key in ("card_sha256", "card_bytes", "firmware_sha256", "be_image",
                "be_part"):
        if not written.get(key) or written.get(key) != read.get(key):
            return f"the write and the read-back differ in {key}"
    return held_problem(directory, image, write_name, written, pins,
                        partition, staged, staged_name, read)


# A rewrite record's identity fields (tools/k3-card-device.py's), which
# card.json gives too where it names one.
REWRITE_IDENTITY = ("image", "sitting", "card_bytes", "firmware_sha256",
                    "fit_sha256", "environment_sha256", "be_image",
                    "be_part")


def rewrite_problem(directory, image, rewrite, pins, partition, staged,
                    staged_name, described, form=None):
    """card_problem()'s rules of a card that a rewrite record put IMAGE on:
    the record passed, with the card's facts and its identity's, of IMAGE
    and the sitting's FORM, from another image; each identity field
    card.json's (DESCRIBED) where that names it too, and its card image
    the one that the rewrite read back; a read-back of IMAGE after it, as
    tools/k3-card-device.py readback takes a rewrite for its write,
    passed."""
    name, fields, _ = rewrite
    if fields.get("card_rewrite") != "passed":
        return (f"the rewrite did not pass ({name}: card_rewrite="
                f"{fields.get('card_rewrite')}, from_blocks="
                f"{fields.get('from_blocks')}): make it again")
    if fields.get("image") != image or fields.get("from") in (None, image) \
            or fields.get("from_blocks") != "equal" or not all(
                fields.get(key) for key in ("card_sha256", "card_bytes",
                                            "diskseq", "blocks") +
                REWRITE_IDENTITY):
        return (f"{name} is not a rewrite of the card to {image} from "
                "another image, with its card's facts and its identity")
    if form is not None and fields["sitting"] != form:
        return f"{name} is of sitting {fields['sitting']}, not {form}"
    if described is None:
        return (f"no card.json of {image} for the card of "
                f"{fields['card_bytes']} bytes")
    if str(described.get("card_sha256")) != fields["card_sha256"]:
        return f"card.json is not the card image that {name} read back"
    for key in REWRITE_IDENTITY:
        if key in described and str(described[key]) != fields[key]:
            return f"{name}'s {key} is not card.json's"
    read = [event for event in card_events(directory)
            if event[1] == "readback" and event[2] == image and
            event[4].get("write_record", "").split(" ")[0] == name]
    if read and first_word(read[-1][4].get("verdict")) != "PASS":
        return f"the read-back after {name}, {read[-1][3]}, did not pass"
    return held_problem(directory, image, name, fields, pins, partition,
                        staged, staged_name)


def held_problem(directory, image, name, held, pins, partition, staged,
                 staged_name, checked=None):
    """The rules of the card that holds IMAGE by its write or rewrite
    record NAME, whose facts are HELD: no write or rewrite of a card of
    the same size (the card is known by its size) began (started=) after
    NAME began, whatever its image and however it ended, or if it never
    ended, but one that wrote nothing (card_rewrite=refused); no read-back
    of another image of it began after the read-back that admits a write
    (CHECKED, its facts), or after the rewrite, as before such writes
    revoked it; its firmware and card the sitting pins' (the card's of its
    size); its partition and staged image."""
    since = epoch(held.get("started"))
    seen = epoch(checked.get("started")) if checked else since
    later = []
    for _, kind, other, event, fields in card_events(directory):
        try:
            began = epoch(fields.get("started"))
        except ValueError:
            continue
        if event == name or fields.get("card_bytes") != held["card_bytes"]:
            continue
        if kind == "readback" and other != image and began > seen or \
                kind != "readback" and began > since and \
                fields.get("card_rewrite") != "refused":
            later.append((began, event, other, fields))
    later.sort()
    if later:
        _, last, other, fields = later[-1]
        written = fields.get("card_rewrite") == "passed" or \
            first_word(fields.get("verdict")) == "PASS" or \
            not last.startswith(("write-", "rewrite-"))
        return (f"the card of {held['card_bytes']} bytes holds {other} "
                f"since {last}, not {image}" if written else
                f"the card of {held['card_bytes']} bytes has been written "
                f"since {name}: {last} began at {fields['started']}, and "
                f"did not pass, so the card holds no image for certain")
    firmware = pins.get(("firmware", image))
    card = pins.get(("card", image, int(held["card_bytes"])))
    if firmware is None:
        return f"no firmware line for {image} in the sitting pins"
    if held["firmware_sha256"] != firmware[0]:
        return "the card's firmware_sha256 is not the sitting pin's firmware"
    if card is None:
        return (f"no card line for {image} of {held['card_bytes']} bytes in "
                "the sitting pins")
    if held["card_sha256"] != card[0]:
        return "the card image is not the sitting pin's card"
    written = held
    if written["be_part"] != partition:
        return (f"be_part {written['be_part']} is not the preflight's "
                f"partition_number {partition}")
    if written["be_image"] not in staged:
        return (f"be_image {written['be_image']} is not staged "
                "(stage/staging.txt)")
    if written["be_image"] != staged_name:
        return (f"be_image {written['be_image']} is not board.json's "
                f"staged_name {staged_name}")
    return None


def card_json_path(cards, image, size):
    """The directory of k3-card.py's card image of IMAGE for a card of SIZE
    bytes under CARDS (--cards, mvp/k3/card.mk's): CARDS/SIZE/IMAGE where
    it holds a card.json, else CARDS/IMAGE."""
    sized = cards / str(size) / image
    return sized if (sized / "card.json").is_file() else cards / image


def card_json_of(cards, image, size):
    """card.json's fields of IMAGE's card image for a card of SIZE bytes
    (card_json_path()), or None."""
    data = read_json(card_json_path(cards, image, size) / "card.json")
    return data if isinstance(data, dict) and \
        str(data.get("card_bytes")) == str(size) else None


def card_json_problem(directory, image, sitting, written):
    """The first reason that k3-card.py's card.json of IMAGE, in DIRECTORY
    (card_json_path()'s), is not the card that the records WRITTEN name,
    or None."""
    try:
        data = (directory / "card.json").read_bytes()
        card = json.loads(data)
        sums = (directory / "SHA256SUMS").read_text(encoding="utf-8")
    except (OSError, ValueError):
        return f"no card.json of {image} with its SHA256SUMS ({directory})"
    if not isinstance(card, dict) or card.get("schema") != "be-mvp-k3-card-v1":
        return "card.json is not of schema be-mvp-k3-card-v1"
    if card.get("image") != image:
        return f"card.json names image {card.get('image')}, not {image}"
    if card.get("sitting") != sitting:
        return f"card.json names sitting {card.get('sitting')}, not {sitting}"
    if f"{hashlib.sha256(data).hexdigest()}  card.json" not in \
            sums.splitlines():
        return "card.json is not the one its SHA256SUMS lists"
    for key in ("card_sha256", "card_bytes") + (
            ("be_image", "be_part") if "be_image" in written else ()):
        if str(card.get(key)) != written.get(key):
            return f"card.json's {key} is not the records'"
    return None


# ------------------------------------------------- the workstation's bus
def attribute(entry, name, required=False):
    """An attribute's text, lower case; None when it does not exist (or
    the entry has gone); BusUnreadable when it cannot be read."""
    try:
        with open(entry / name, encoding="ascii") as file:
            return file.read().strip().lower()
    except FileNotFoundError:
        if required and entry.exists():
            raise BusUnreadable(f"{entry.name}/{name}") from None
        return None
    except (OSError, UnicodeDecodeError):
        raise BusUnreadable(f"{entry.name}/{name}") from None


def bus_scan(usb):
    """(devices, interfaces, rom, fastboot) on the bus at USB: the boot
    ROM's download devices, and the fastboot interfaces of any other
    device (the ROM's own interface is ff/42/03 too)."""
    try:
        names = sorted(os.listdir(usb))
    except OSError as error:
        raise BusUnreadable(f"{usb} ({error.strerror})") from None
    devices, interfaces = {}, []
    for name in names:
        entry = usb / name
        vendor = attribute(entry, "idVendor")
        if vendor is not None:
            devices[name] = (vendor, attribute(entry, "idProduct", True))
        kind = attribute(entry, "bInterfaceClass")
        if kind is not None:
            interfaces.append((name, (kind, attribute(
                entry, "bInterfaceSubClass", True), attribute(
                    entry, "bInterfaceProtocol", True))))
    fastboot = 0
    for name, kind in interfaces:
        match = INTERFACE_NAME.fullmatch(name)
        owner = devices.get(match.group(1)) if match else None
        fastboot += kind == FASTBOOT and owner != ROM_DEVICE
    rom = sum(ids == ROM_DEVICE for ids in devices.values())
    return len(devices), len(interfaces), rom, fastboot


def bus_stop(usb, place):
    """((label, text) or None, the record's line) of the bus rule where a
    step reads it: at a boot's judgement (PLACE boot), or before card-in
    or a reading acts. The line names no device's ID."""
    try:
        devices, interfaces, rom, fastboot = bus_scan(usb)
    except BusUnreadable as error:
        return ("tool", f"the workstation's bus cannot be read ({error})"), \
            "usb=unreadable"
    line = (f"usb={'clean' if not rom + fastboot else 'download-mode'} "
            f"devices={devices} interfaces={interfaces}")
    if rom:
        return (("B4", "the boot ROM's download device is on the "
                 "workstation's bus: the ROM did not take the card")
                if place == "boot" else
                ("j", "the boot ROM's download device is on the "
                 "workstation's bus (S3-E's stop (j))")), line
    if fastboot:
        return (("B3", "a fastboot interface is on the workstation's bus: "
                 "U-Boot entered something other than the MVP's images")
                if place == "boot" else
                ("j", "a fastboot interface is on the workstation's bus "
                 "(S3-E's stop (j))")), line
    return None, line


# ------------------------------------------------- a boot's verdicts
def sitting_stop(form):
    """"Any other capture that the form refuses": B5 in a sitting of the
    first form, B6 in one of the second."""
    return "B5" if form == "first" else "B6"


def form_stop(result, form):
    """(label, stops) of a capture that the form refused (exit 1), by
    result.json's card.stops, a list whose first is the stop of the
    earliest stage that the boot did not reach, when there is one, and the
    rest by number: its first, or the sitting's when it is empty, or a tool
    stop when it is not a list of B-numbers; STOPS the list as recorded
    (none when empty)."""
    card = result.get("card") if isinstance(result, dict) else None
    stops = card.get("stops") if isinstance(card, dict) else None
    if not isinstance(stops, list) or not all(
            isinstance(stop, str) and FORM_STOP.fullmatch(stop)
            for stop in stops):
        return "tool", "unreadable"
    return (stops[0], ",".join(stops)) if stops else \
        (sitting_stop(form), "none")


def form_finding(text, label, result=None, ended=True):
    """The form's finding that a boot's stop or failure names, never one
    passed over (RESULT's card.absent, of a run that never ENDED:
    form_class()): of the board's (card.board) where RESULT lists one,
    else of all, the first that names LABEL's stop, else the first that
    names none (the sitting's), else the first; else its last line."""
    card = result.get("card") if isinstance(result, dict) else None
    board, absent = ((card.get(key) if isinstance(card, dict) else None)
                     for key in ("board", "absent"))
    over = absent if not ended and isinstance(absent, list) else []
    findings = [line[9:] for line in text.splitlines()
                if line.startswith("finding: ") and line[9:] not in over]
    pool = [finding for finding in findings if isinstance(board, list)
            and finding in board] or findings
    return next((finding for finding in pool
                 if finding.endswith(f"(stop {label})")),
                next((finding for finding in pool
                      if not FINDING_STOP.search(finding)),
                     pool[0] if pool else last_stop_text(text)))


def form_present(path):
    """Whether the capture checker at PATH has its card mode."""
    run = subprocess.run([PYTHON, "-I", "-B", str(path), "--help"],
                         cwd="/", capture_output=True, text=True,
                         check=False, env={"PATH": "/usr/bin"})
    return run.returncode == 0 and CARD_MODE.search(run.stdout) is not None


def boot_stop(bus, outcome, form, audit, console):
    """The stop of a boot: the first of the bus rule's, the wait's outcome,
    the form's, and the audit's; the console's when none applies; None
    when the boot passed. A device on the bus says where the board went;
    the form then says the same of the capture."""
    return next((stop for stop in (bus, outcome, form, audit, console)
                 if stop is not None), None)


def form_class(code, result, label, ended=True):
    """A boot's form by its exit CODE and RESULT (result.json): None where
    it passed; board where a finding is of the board, the card, or the
    chain (its card.board, which the form gives: the card's rules, U-Boot's
    load, the firmware's banner, and M-mode's records and the boundary's
    judgement, for every image), or where RESULT cannot be read (LABEL
    tool), or gives no card.board or card.absent; image where every
    finding is of the monitor's or a guest's lines; tool where the form
    could not judge its inputs. Of a run that never ENDED, card.absent's
    findings are passed over, and no other: no record after the monitor's
    last line, and the boundary's judgement that no hart committed, which
    says it again; nothing printed the records."""
    if code == 0:
        return None
    if code != 1:
        return "tool"
    card = result.get("card") if isinstance(result, dict) else None
    board = card.get("board") if isinstance(card, dict) else None
    absent = card.get("absent") if isinstance(card, dict) else None
    if label == "tool" or not isinstance(board, list) or \
            not isinstance(absent, list):
        return "board"
    return "board" if [finding for finding in board if ended or
                       finding not in absent] else "image"


def judge_class(record, code):
    """The verdict of a scenario judge's record RECORD (its --out file's
    text) by its last line that is not blank (JUDGE_LAST), with its exit
    CODE: pass; margin where restart's one finding is a path above half its
    window (MARGIN, findings=1, margin=1), or where its two are the two
    measures of one restart (MARGIN, findings=2, margin=2, one_restart());
    image for any other failure; None where the line is of no judge's form
    (restart's with its margin=, remap's without), or the code does not
    agree with it."""
    line = next((row for row in reversed(record.split("\n"))
                 if row.strip()), "")
    found = JUDGE_LAST.fullmatch(line.strip())
    if not found or (found.group(4) is None) != (found.group(1) == "REMAP") \
            or code != (0 if found.group(2) == "PASS" else 1):
        return None
    words = found.group(3).split()
    if found.group(2) == "PASS":
        return "pass" if found.group(4) in (None, "none") else None
    if found.group(2) != "MARGIN":
        return "image"
    if words == ["findings=1"] and found.group(4) == "1":
        return "margin"
    return "margin" if words == ["findings=2"] and found.group(4) == "2" \
        and one_restart(record) else "image"


def one_restart(record):
    """Whether the two findings of judge record RECORD are the two measures
    of one restart that a VS domain asked for, and nothing else: the
    restart's path, S ticks (RESTART_PATH), and the request's, GA run B
    request N (restart), P ticks (REQUEST_PATH), both of the window W, held
    together by the record's own line of that request, call fid=restart
    domain=A run=B seq=N path=P service=S window=W (RESTART_CALL). Two slow
    requests, two slow restarts, or a slow restart beside another request
    are not; nor is a pair that no such line ties."""
    rows = [row.strip() for row in record.split("\n")]
    findings = [row for row in rows if row.startswith("finding ")]
    restart = [match for match in map(RESTART_PATH.fullmatch, findings)
               if match]
    request = [match for match in map(REQUEST_PATH.fullmatch, findings)
               if match]
    if len(findings) != 2 or len(restart) != 1 or len(request) != 1:
        return False
    service, window = restart[0].groups()
    domain, run, seq, path, other = request[0].groups()
    calls = [match.groups() for match in map(RESTART_CALL.fullmatch, rows)
             if match]
    return other == window and \
        (domain, run, seq, path, service, window) in calls


def judged_after(failure, verdict):
    """(stop, failure, note) of a boot whose run ended, after its judge
    gave VERDICT (Sitting.judge()'s) and the form FAILURE or none: where
    the form found no failure, a judge's tool stop is the boot's stop and
    any other verdict its failure; after the form's failure, that failure
    stands (an image's failure is no stop of the board), and a judge that
    gave no verdict is said, in a NOTE of the step."""
    if failure is None:
        stop = verdict if verdict and verdict[0] == "tool" else None
        return stop, None if stop else verdict, None
    note = None if not verdict or verdict[0] != "tool" else (
        f"after the form's failure, which stands, {verdict[1]}")
    return None, failure, note


def image_verdicts(sessions, states, cards=None):
    """[(image, verdict, counts)] of each image of the plan, by its boots'
    states: PASS where its planned boots passed (a spare's in place of a
    boot whose one finding was a margin) in a session whose reading passed,
    no boot stopped, and its card read back equal (CARDS, each session's
    closing(), by its number); PENDING where all else passed and the card
    is unread; FAIL where a boot recorded an image's failure, or its
    boots and spares have all run without its planned passes; else
    NOT-RUN, a card that differs among them. COUNTS: planned, boots (that
    ran), spares (that ran), passed, failed, margin, stopped, and card
    (equal, unread, different, or none where it never went in).
    tools/evidence.py's record of a sitting takes the same verdicts."""
    out = []
    for number, (image, planned, _, spares) in enumerate(sessions, 1):
        boots = {f"boot-{number}.{b}": states[f"boot-{number}.{b}"]
                 for b in range(1, planned + spares + 1)}
        counts = {state: list(boots.values()).count(state) for state in (
            "passed", "failed", "margin", "stopped", "failed-twice",
            "board-stop")}
        stopped = counts.pop("stopped") + counts.pop("failed-twice") + \
            counts.pop("board-stop")
        settled = all(state in DONE or spare_problem(
            step, states, sessions) for step, state in boots.items())
        closed = states[f"reading-{number}"] == "passed"
        verdict = "FAIL" if counts["failed"] or (
            settled and counts["passed"] < planned) else "PASS" if (
                counts["passed"] >= planned and closed and not stopped) \
            else "NOT-RUN"
        card = (cards or {}).get(number, "none")
        if verdict == "PASS" and card != "equal":
            verdict = "PENDING" if card == "unread" else "NOT-RUN"
        ran = [step for step, state in boots.items() if state != "not-run"]
        out.append((image, verdict, dict(
            counts, planned=planned, boots=len(ran), stopped=stopped,
            spares=sum(int(step.split(".")[1]) > planned for step in ran),
            card=card)))
    return out


def image_lines(sessions, states, cards=None):
    """One line for each image of the plan, image_verdicts()'s, with its
    boots and its card's closing evidence."""
    return [f"{image} {verdict} boots={counts['boots']} "
            f"passed={counts['passed']} failed={counts['failed']} "
            f"margin={counts['margin']} stopped={counts['stopped']} "
            f"card={counts['card']}" for image, verdict, counts in
            image_verdicts(sessions, states, cards)]


def load_lines(text):
    """The loader's lines of a capture, as tools/k3-run.sh cuts load.txt:
    from each `Autoboot in` to the next `Starting kernel`, stamps and
    returns removed."""
    kept, inside = [], False
    for line in STAMP.sub("", text).replace("\r", "").splitlines():
        inside = inside or "Autoboot in" in line
        if inside and LOAD_LINE.search(line):
            kept.append(line)
        if inside and "Starting kernel" in line:
            inside = False
    return "".join(f"{line}\n" for line in kept)


# ----------------------------------------------------------- the source
def git(source, *args):
    environment = {"PATH": "/usr/bin", "LC_ALL": "C", "LANG": "C",
                   "GIT_OPTIONAL_LOCKS": "0", "GIT_CONFIG_NOSYSTEM": "1",
                   "HOME": os.environ.get("HOME", "/")}
    return subprocess.run([GIT, "-C", str(source), *args], env=environment,
                          stdin=subprocess.DEVNULL, capture_output=True,
                          text=True, check=False)


def source_rule(source, gate_commit):
    """(HEAD, state) of the source repository; refused unless the gate's
    commit is an ancestor of HEAD and the commits since change nothing but
    the sitting pins, the observed facts, mvp/results/, and planning/."""
    head = git(source, "rev-parse", "--verify", "HEAD")
    if head.returncode or not COMMIT.fullmatch(head.stdout.strip()):
        raise Refused(f"the source {source} has no commit at HEAD")
    head = head.stdout.strip()
    if git(source, "merge-base", "--is-ancestor", gate_commit,
           head).returncode:
        raise Refused(f"the gate's commit {gate_commit[:12]} is not an "
                      f"ancestor of the source's HEAD {head[:12]}")
    changed = git(source, "diff", "--name-only", "-z", gate_commit, head)
    if changed.returncode:
        raise Refused("the source's changes since the gate's commit cannot "
                      "be listed")
    for path in sorted(filter(None, changed.stdout.split("\0"))):
        if not AFTER_GATE.fullmatch(path):
            raise Refused(f"{path} changed since the gate's commit (only "
                          "the sitting pins, the observed facts, "
                          "mvp/results/, and planning/ may)")
    status = git(source, "status", "--porcelain=v1")
    state = "unknown" if status.returncode else (
        f"dirty changed={len(status.stdout.splitlines())}"
        if status.stdout.strip() else "clean")
    return head, state


# --------------------------------------------- the gate, and each image
def gate_facts(gate):
    """(commit, gate.txt's SHA-256, {path: SHA-256} of images.sha256) of the
    gate's record; refused unless it passed, with k3-gate-board among its
    steps, on a clean tree, and its files are its MANIFEST.sha256's."""
    record = gate / "record"
    try:
        text = (record / "gate.txt").read_text(encoding="utf-8")
        manifest = (record / "MANIFEST.sha256").read_text(encoding="utf-8")
        listed = (record / "images.sha256").read_text(encoding="utf-8")
    except OSError:
        raise Refused(f"no gate record with its images and manifest "
                      f"({record})") from None
    lines = text.splitlines()
    fields = dict(line.partition("=")[::2] for line in lines if "=" in line)
    if fields.get("schema") != "be-mvp-k3-gate-v1" or not lines or \
            not GATE_LAST.fullmatch(lines[-1]):
        raise Refused("the gate's record did not pass")
    steps = fields.get("steps", "").split(",")
    for step in ("k3-gate-published", "k3-gate-board"):
        if step not in steps:
            raise Refused(f"the gate's record has no {step} step")
    for step in steps:
        if not fields.get(f"step_{step}", "").startswith(
                f"BE_MVP_K3_GATE[{step}]: PASS"):
            raise Refused(f"the gate's record did not pass: its step {step}")
    commit = fields.get("source_commit", "")
    if not COMMIT.fullmatch(commit):
        raise Refused("the gate's record names no source commit")
    if fields.get("source_tree") != "clean":
        raise Refused("the gate ran on a tree that was not clean")
    names = set()
    for line in manifest.splitlines():
        digest, _, name = line.partition("  ")
        path = record / name
        names.add(name)
        if ".." in pathlib.PurePosixPath(name).parts or not path.is_file() \
                or file_sha(path) != digest:
            raise Refused("the gate's record is not its MANIFEST.sha256's")
    if not {"gate.txt", "images.sha256"} <= names:
        raise Refused("the gate's record is not its MANIFEST.sha256's")
    images = {}
    for line in listed.splitlines():
        digest, _, path = line.partition("  ")
        images[path] = digest
    return commit, file_sha(record / "gate.txt"), images


def build_file(build, entry, what):
    """BUILD/FILE of a board.json entry {file, sha256}; refused unless FILE
    lies under the build and has that SHA-256."""
    if not isinstance(entry, dict) or not isinstance(entry.get("file"), str) \
            or not HEX64.fullmatch(str(entry.get("sha256", ""))):
        raise Refused(f"board.json's {what} is not {{file, sha256}}")
    relative = pathlib.PurePosixPath(entry["file"])
    if relative.is_absolute() or ".." in relative.parts or \
            not relative.parts:
        raise Refused(f"board.json's {what} {entry['file']} is not a path "
                      "under the build")
    path = build / relative
    if not path.is_file() or file_sha(path) != entry["sha256"]:
        raise Refused(f"board.json's {what} {entry['file']} is not of its "
                      "SHA-256")
    return path


def board_facts(build, gate, images, image, sitting, staged):
    """(board, its path, {name: path} of the files it names) of IMAGE's
    board.json in the gate; refused unless the gate lists it with its
    SHA-256 and it is this image's, of this sitting, staged by the plan's
    name, its files of their SHA-256s."""
    path = gate / "images" / image / "board.json"
    relative = path.relative_to(gate.parent.parent).as_posix()
    if not path.is_file() or images.get(relative) != file_sha(path):
        raise Refused(f"board.json of {image} is not the gate's (its "
                      "images.sha256)")
    try:
        board = json.loads(path.read_text(encoding="utf-8"))
    except ValueError:
        raise Refused(f"board.json of {image} does not parse") from None
    if not isinstance(board, dict) or \
            board.get("schema") != "be-mvp-k3-board-v1":
        raise Refused(f"board.json of {image} is not be-mvp-k3-board-v1")
    if board.get("image") != image:
        raise Refused(f"board.json of {image} names {board.get('image')}")
    if board.get("sitting") != sitting:
        raise Refused(f"board.json of {image} names sitting "
                      f"{board.get('sitting')}, not {sitting}")
    if board.get("toolchain") != "gcc" or \
            board.get("boundary") not in ("on", "off"):
        raise Refused(f"board.json of {image} is not of a GCC image with "
                      "the boundary on or off")
    if board.get("staged_name") != staged:
        raise Refused(f"board.json's staged_name of {image} is not the "
                      f"plan's {staged}")
    files = {key: build_file(build, board.get(key), key) for key in
             BOARD_FILES if board.get(key) is not None or
             key in BOARD_REQUIRED}
    if (board["boundary"] == "on") != ("tables" in files):
        raise Refused(f"board.json of {image} has tables with the boundary "
                      "off, or none with it on")
    firmware = board.get("firmware")
    files["firmware"] = build_file(build, firmware, "firmware")
    if firmware.get("bytes") != files["firmware"].stat().st_size:
        raise Refused(f"board.json's firmware of {image} is not of its size")
    files["firmware_elf"] = build_file(build, firmware.get("elf"),
                                       "firmware's elf")
    harts = board.get("harts")
    if not isinstance(harts, list) or not harts or not all(
            isinstance(hart, dict) and isinstance(hart.get("hartid"), int)
            and hart.get("role") in ROLES for hart in harts):
        raise Refused(f"board.json of {image} has no harts in their order")
    digest = board.get("digest")
    if digest is not None and not (isinstance(digest, str) and
                                   re.fullmatch(r"[0-9a-f]{8,64}", digest)):
        raise Refused(f"board.json of {image} has a digest of another form")
    return board, path, files


def expectation_inputs(build, path, image):
    """(terminal_regex, {report, kernel, dtb: path}) of IMAGE's
    expectation: its report for any expectation but a v1, the scenario's
    authority report; and the measured inputs of one from v3 on that
    declares them (anchor's, restart's), by the checked file names in
    BUILD/guest that it gives with their SHA-256s."""
    try:
        expect = json.loads(path.read_text(encoding="utf-8"))
    except ValueError:
        raise Refused(f"the expectation of {image} does not parse") from None
    if not isinstance(expect, dict) or \
            expect.get("schema") not in EXPECT_SCHEMAS:
        raise Refused(f"the expectation of {image} is of no expectation's "
                      "schema")
    terminal = expect.get("terminal_regex")
    try:
        if not isinstance(terminal, str) or not terminal:
            raise re.error("absent")
        re.compile(terminal)
    except re.error:
        raise Refused(f"the expectation of {image} has no terminal_regex "
                      "that compiles") from None
    files = {}
    if expect["schema"] != EXPECT_SCHEMAS[0]:
        scenario = expect.get("scenario")
        report = build / "gen" / str(scenario) / "authority-report.json"
        if not isinstance(scenario, str) or \
                not IMAGE_FORM.fullmatch(scenario) or not report.is_file():
            raise Refused(f"the expectation of {image} has no scenario "
                          "whose authority report the build holds")
        files["report"] = report
    measurement = expect.get("measurement")
    if expect["schema"] in EXPECT_SCHEMAS[2:] and measurement is not None:
        entries = measurement.get("inputs") if isinstance(
            measurement, dict) else None
        if not isinstance(entries, list) or len(entries) < 2:
            raise Refused(f"the expectation of {image} has no measured "
                          "inputs")
        for kind, entry in zip(("kernel", "dtb"), entries):
            name = str(entry.get("file", "")) if isinstance(
                entry, dict) else ""
            measured = build / "guest" / name
            if not GUEST_NAME.fullmatch(name) or not measured.is_file() or \
                    file_sha(measured) != entry.get("sha256"):
                raise Refused(f"the measured input {name!r} of {image} is not "
                              "the one the build's guest holds with its "
                              "SHA-256")
            files[kind] = measured
    return terminal, files


def session_problem(expect, image, path):
    """IMAGE's session file, PATH (--session-file), by its EXPECT: None
    where the image has no console input and no PATH; for a shell image,
    PATH as a path where it is a regular file, no link, of the SHA-256 that
    the expectation's console_input names (as tools/k3-run.sh holds a
    session to its expectation); else the reason why not, a string."""
    console = expect.get("console_input") if isinstance(expect, dict) \
        else None
    if console is None:
        return None if path is None else (
            f"--session-file names {image}, whose expectation has no "
            "console input")
    if path is None:
        return (f"{image} is a shell image: the plan needs its session "
                f"file (--session-file {image}=PATH)")
    named = console.get("session") if isinstance(console, dict) else None
    session = pathlib.Path(path)
    if session.is_symlink() or not session.is_file() or \
            not isinstance(named, dict) or \
            file_sha(session) != named.get("sha256"):
        return (f"{path} is not the session file that the expectation of "
                f"{image} names (console_input's session, by SHA-256)")
    return session


def typist_stop(code, text):
    """The stop of a shell image's typist (k3-console.sh guest-type)
    that ended with exit CODE and output TEXT: a banner during its
    session, its stop 10 (S3-C's stop (b)), a stop of the board; refused
    (5), or a usage error (2), a tool stop, nothing typed; None for one
    that passed, or stopped otherwise, which the form judges by what was
    typed."""
    if code in (2, 5):
        return "tool", (f"the console tool's guest-type ended with exit "
                        f"{code}, nothing typed: {last_stop_text(text)}")
    label, reason = tool_stop(text, (None, None))
    return (label, reason) if code == 1 and label == "10" else None


def group_alive(group, proc="/proc"):
    """Whether a process of process group GROUP has not ended (a zombie
    has), read from PROC."""
    for name in os.listdir(proc):
        if not name.isdigit():
            continue
        try:
            text = pathlib.Path(proc, name, "stat").read_text(
                encoding="utf-8", errors="replace")
        except OSError:
            continue
        fields = text[text.rfind(")") + 2:].split()
        if len(fields) > 2 and fields[2] == str(group) and fields[0] != "Z":
            return True
    return False


def stop_group(process, term=TYPIST_TERM, kill=TYPIST_KILL,
               alive=group_alive):
    """PROCESS, the leader of a process group of its own, stopped with
    that group: TERM to the group, and, where not every process of it is
    seen to have ended within TERM s, KILL, then KILL s more; whether every
    process of it was seen to have ended (ALIVE)."""
    for number, seconds in ((signal.SIGTERM, term), (signal.SIGKILL, kill)):
        try:
            os.killpg(process.pid, number)
        except ProcessLookupError:
            pass
        deadline = time.monotonic() + seconds
        while True:
            try:
                process.wait(timeout=0.05)
            except subprocess.TimeoutExpired:
                pass
            if process.returncode is not None and not alive(process.pid):
                return True
            if time.monotonic() >= deadline:
                break
    return False


def tool_stop(text, default):
    """(label, text) of a board tool's last `STOP stop=N TEXT` line in
    TEXT, else DEFAULT."""
    found = [match for match in map(TOOL_STOP.search, text.splitlines())
             if match]
    return (found[-1].group(1), found[-1].group(2)) if found else default


def reset_flag(outcome):
    """The console's flag for the next reset after a boot of OUTCOME
    (RESET_FLAGS), or None."""
    return RESET_FLAGS.get(outcome)


def last_flag(records, number, boot=9):
    """reset_flag() of session NUMBER's last boot, up to boot-NUMBER.BOOT,
    that reached the board: RECORDS' last attempt (attempts_of()'s) that
    recorded an outcome. An attempt whose reset the console refused
    recorded none, and left the board as the attempt before it did."""
    found = last_boot(records, number, boot)
    return reset_flag(found[2]) if found else None


def last_boot(records, number, boot=9):
    """(step, attempt, outcome) of last_flag()'s boot, or None."""
    for step in (f"boot-{number}.{b}" for b in range(boot, 0, -1)):
        for attempt, path, _ in reversed(records.get(step, [])):
            outcome = key_values(path.read_text(encoding="utf-8")).get(
                "outcome")
            if outcome:
                return step, attempt, outcome
    return None


def rom_only(root, records, number):
    """Whether session NUMBER's last boot that reached the board
    (last_boot()'s) showed nothing but the boot ROM's lines: its run.txt,
    under ROOT's boots/, names no SPL banner (spl_banner=)."""
    found = last_boot(records, number)
    if not found:
        return False
    run = root / "boots" / f"{found[0]}-a{found[1]}" / "run.txt"
    try:
        fields = key_values(run.read_text(encoding="utf-8"))
    except OSError:
        return False
    return fields.get("spl_banner") == ""


def flagged(stop, flag, rom=False):
    """STOP, (label, text), with FLAG's words where FLAG was given and the
    console still refused the reset (its stop 1, the port-open rule's):
    the sitting then stops and returns to the responsible human; and,
    where the boot showed nothing but the boot ROM's lines (ROM), what
    follows (the board plan's close-out of such a boot)."""
    label, text = stop
    if flag and label == "1" and REFUSED_RESET in text:
        text += (f"; {flag} was given, {FLAG_WORDS[flag]}, and the "
                 "console's own condition still refused the reset: the "
                 "sitting stops here and returns to the responsible human, "
                 "who is present")
        if rom:
            text += ("; the boot showed nothing but the boot ROM's lines: "
                     "he takes the card out and presses the board's own "
                     "reset button, the board starts its own Linux, and a "
                     "new sitting begins")
    return label, text


def preflight_stop(code, verdict):
    """MVP 1.0's stop of a preflight that did not pass, by the first fact
    of its verdict line that fails (tools/k3-preflight.sh's header): 7 an
    MVP extent not free, 3 the partition or env_k3.txt, 8 the harts, HSM,
    or the firmware; a tool stop when it could not run (exit 2)."""
    if code == 2 or not verdict:
        return "tool"
    if " region_check=STOP " in verdict:
        return "7"
    if not re.search(r" partition=[1-9][0-9]?:ext4:no env_k3=PASS ", verdict):
        return "3"
    return "8"


# ------------------------------------------------------------ the sitting
class Sitting:
    """A sitting's run root, K3_RUN_ROOT: its plan, records, and steps."""

    def __init__(self, args, environ):
        self.args, self.env, self.name = args, environ, args.sitting
        self.form, self.last = args.form, bool(args.last)
        self.sessions = parse_plan(args.plan)
        self.steps = plan_steps(self.sessions)
        root = environ.get("K3_RUN_ROOT", "")
        if not os.path.isabs(root) or \
                ".." in pathlib.PurePosixPath(root).parts:
            raise Refused("needs K3_RUN_ROOT, the sitting's directory, an "
                          "absolute path")
        self.root = pathlib.Path(root)
        self.home = self.root / "sitting"
        self.plan_file = self.home / "plan.txt"
        self.slot = self.root / "card-slot.txt"
        self.build, self.gate = pathlib.Path(args.build), \
            pathlib.Path(args.gate)
        self.cards, self.usb = pathlib.Path(args.cards), \
            pathlib.Path(args.usb)
        self.pins_file = pathlib.Path(args.sitting_pins)
        self.recorded, self.pins, self.boards = {}, {}, {}
        self.inputs = {}
        self.lock_file, self.writable = None, False
        # Each shell image's session file, the plan's (--session-file).
        self.session_files = {}
        images = [image for image, _, _, _ in self.sessions]
        for value in getattr(args, "session_file", None) or []:
            image, path = SESSION_FILE.fullmatch(value).groups()
            if image not in images or image in self.session_files:
                raise Refused(f"--session-file {value}: {image} is not an "
                              "image of the plan, or is named twice")
            self.session_files[image] = path

    # ------------------------------------------------- the run root
    def check_root(self, begin):
        """Whether K3_RUN_ROOT exists; refused unless it is a directory,
        not a link, of this account's, of mode 0700, or absent at begin
        with a directory for its parent."""
        try:
            info = os.lstat(self.root)
        except FileNotFoundError:
            if not begin:
                raise Refused("no sitting in K3_RUN_ROOT; begin first") \
                    from None
            if not self.root.parent.is_dir():
                raise Refused("K3_RUN_ROOT's parent is not a directory") \
                    from None
            return False
        problem = private_problem(info, os.getuid())
        if problem:
            raise Refused(f"K3_RUN_ROOT {problem}")
        return True

    def lock(self):
        """The sitting's lock, held until the step ends: one step at a
        time."""
        try:
            descriptor = os.open(self.home / "lock", os.O_RDWR |
                                 os.O_NOFOLLOW)
        except OSError:
            raise Refused("sitting/lock cannot be opened") from None
        try:
            fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            os.close(descriptor)
            raise Refused("another step of this sitting is running") \
                from None
        self.lock_file = descriptor

    def index(self, step):
        return self.steps.index(step) + 1

    def record_path(self, step, attempt):
        return self.home / "steps" / \
            f"{self.index(step):02d}-{step}-a{attempt}.txt"

    def fields_of(self, records, step):
        """KEY=VALUE fields of STEP's last attempt, or {}."""
        if not records[step]:
            return {}
        return key_values(records[step][-1][1].read_text(encoding="utf-8"))

    def ended(self, records, step):
        """When STEP's last attempt ended (or began, if it has no end)."""
        fields = self.fields_of(records, step)
        value = fields.get("ended") or fields.get("started")
        try:
            return epoch(value)
        except ValueError:
            return None

    # --------------------------------------------------- the inputs
    def facts(self, now):
        """plan.txt's text, from begin's inputs, every one checked; and
        the gate's commit and the source's state. Refused on any."""
        args, env = self.args, self.env
        log = env.get("K3_SERIAL_LOG", "")
        if not os.path.isabs(log) or not os.path.isfile(log) or \
                not os.access(log, os.R_OK):
            raise Refused("needs K3_SERIAL_LOG, the operator's serial log, "
                          "an absolute path to a readable file")
        if self.form == "first" and args.observed:
            raise Refused("a sitting of the first form has no observed "
                          "facts (--observed)")
        if self.form == "second" and not args.observed:
            raise Refused("a sitting of the second form needs the first's "
                          "observed.json (--observed)")
        commit, gate_sha, images = gate_facts(self.gate)
        inputs = [("gate.txt", self.gate / "record" / "gate.txt", gate_sha)]
        if args.observed:
            path = pathlib.Path(args.observed)
            try:
                observed = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                observed = None
            if not isinstance(observed, dict) or \
                    observed.get("schema") != "be-mvp-k3-observed-v1":
                raise Refused(f"{path} is not an observed.json of schema "
                              "be-mvp-k3-observed-v1")
            inputs.append(("observed", path, file_sha(path)))
        pins = sitting_pins(self.pins_file)
        lines = []
        for image, _, staged, spares in self.sessions:
            board, path, files = board_facts(self.build, self.gate, images,
                                             image, self.form, staged)
            firmware = pins.get(("firmware", image))
            if firmware is None:
                raise Refused(f"no firmware line for {image} in the sitting "
                              "pins")
            if firmware != (board["firmware"]["sha256"],
                            board["firmware"]["bytes"]):
                raise Refused(f"the sitting pins' firmware line of {image} "
                              "is not board.json's firmware")
            _, measured = expectation_inputs(self.build,
                                             files["expectation"], image)
            files.update(measured)
            expect = read_json(files["expectation"])
            if spares and not (isinstance(expect, dict) and expect.get(
                    "scenario") in MARGINS and expect.get("image") ==
                               expect.get("scenario")):
                raise Refused(f"the plan gives {image} spare boots, which "
                              "are for restart's own image alone (MARGINS)")
            session = session_problem(expect, image,
                                      self.session_files.get(image))
            if isinstance(session, str):
                raise Refused(session)
            if session is not None:
                files["session"] = session
            inputs.append((f"{image}.board", path, file_sha(path)))
            inputs += [(f"{image}.{key}", value, file_sha(value))
                       for key, value in files.items()]
            lines.append(f"pin {image}.firmware sha256={firmware[0]} "
                         f"bytes={firmware[1]}")
        head, state = source_rule(pathlib.Path(args.source), commit)
        rehearsal = env.get("K3_REHEARSAL", "none")
        return "".join(f"{line}\n" for line in [
            f"schema={PLAN_SCHEMA}", f"sitting={self.name}",
            f"form={self.form}", f"last={'yes' if self.last else 'no'}",
            f"plan={args.plan}", f"steps={','.join(self.steps)}",
            f"build={self.build}", f"gate={self.gate}",
            f"source={args.source}", f"observed={args.observed or 'none'}",
            f"serial_log={log}", f"source_commit={head}",
            f"source_state={state}", f"gate_commit={commit}",
            f"rehearsal={rehearsal if self.form == 'first' else 'none'}",
            f"sitting_pins={self.pins_file} "
            f"sha256={file_sha(self.pins_file)}",
            f"session_files={self.session_text()}"] + [
                f"input {name} path={path} sha256={digest}"
                for name, path, digest in inputs] + lines)

    def load(self):
        """plan.txt, the arguments equal to begin's, and every input it
        records unchanged; then each image's board.json again."""
        try:
            text = self.plan_file.read_text(encoding="utf-8")
        except OSError:
            raise Refused("sitting/plan.txt cannot be read") from None
        fields = key_values(text)
        if fields.get("schema") != PLAN_SCHEMA:
            raise Refused(f"sitting/plan.txt is not of {PLAN_SCHEMA}")
        given = {"sitting": self.name, "form": self.form,
                 "last": "yes" if self.last else "no",
                 "plan": self.args.plan,
                 "steps": ",".join(self.steps), "build": str(self.build),
                 "gate": str(self.gate), "source": self.args.source,
                 "observed": self.args.observed or "none",
                 "session_files": self.session_text()}
        for key, value in given.items():
            if fields.get(key) != value:
                raise Refused(f"{key} {value} is not the sitting's "
                              f"{fields.get(key)} (sitting/plan.txt)")
        for line in text.splitlines():
            match = re.fullmatch(r"input (\S+) path=(/.*) sha256=([0-9a-f]"
                                 r"{64})", line)
            if match and (not os.path.isfile(match.group(2)) or file_sha(
                    match.group(2)) != match.group(3)):
                raise Refused(f"{match.group(1)} has changed since begin "
                              f"({match.group(2)})")
            if match:
                self.inputs[match.group(1)] = (match.group(2),
                                               match.group(3))
            match = PLAN_PIN.fullmatch(line)
            if match:
                self.pins[match.group(1)] = (match.group(2),
                                             int(match.group(3)))
        _, _, images = gate_facts(self.gate)
        for image, _, staged, _ in self.sessions:
            self.boards[image] = board_facts(self.build, self.gate, images,
                                             image, self.form, staged)
        self.recorded = fields

    def session_text(self):
        """The plan's session files, IMAGE=PATH in the plan's order, or
        none."""
        return " ".join(f"{image}={self.session_files[image]}"
                        for image, _, _, _ in self.sessions
                        if image in self.session_files) or "none"

    def session_of(self, image):
        """(path, SHA-256) of IMAGE's session file as begin recorded it
        (its input IMAGE.session), or None for an image with none."""
        return self.inputs.get(f"{image}.session")

    def serial_log(self):
        log = self.env.get("K3_SERIAL_LOG")
        if log != self.recorded.get("serial_log"):
            raise Refused(f"K3_SERIAL_LOG is not the sitting's "
                          f"{self.recorded.get('serial_log')}")
        return log

    # ------------------------------------------------- the children
    def child_env(self, **extra):
        """The step's environment for a child: no PYTHON* variable, and
        none of the human's authorizations to type, which a step gives
        where it needs one (the reading's K3_NOR_READ, a shell image's
        typist's K3_GUEST_TYPING); a caller's own is not taken."""
        environment = {name: value for name, value in self.env.items()
                       if not name.startswith("PYTHON") and
                       name not in ("K3_NOR_READ", "K3_DIAGNOSTICS",
                                    "K3_GUEST_TYPING")}
        environment.update(extra)
        return environment

    def tool(self, record, name, argv, environment=None, output=None):
        """(exit, output) of a tool of the tree, run by its fixed path from
        /, its output into OUTPUT or sitting/logs/, created exclusively."""
        output = output or self.home / "logs" / f"{record.stem}-{name}.log"
        descriptor = os.open(output, os.O_WRONLY | os.O_CREAT | os.O_EXCL |
                             os.O_NOFOLLOW, 0o600)
        with os.fdopen(descriptor, "wb") as file:
            code = subprocess.run(
                [str(part) for part in argv], cwd="/",
                env=environment or self.child_env(),
                stdin=subprocess.DEVNULL, stdout=file,
                stderr=subprocess.STDOUT, check=False).returncode
        record.line(f"tool {name} exit={code} output="
                    f"{output.relative_to(self.root)}")
        return code, output.read_text(encoding="utf-8", errors="replace")

    def set_aside(self, record, name):
        """The attempt before's output directory NAME, moved under
        sitting/logs/ by that attempt's name, so that this one writes a new
        one."""
        path = self.root / name
        if os.path.lexists(path):
            aside = self.home / "logs" / \
                f"{record.stem[:-1]}{record.attempt - 1}-{name}"
            os.rename(path, aside)
            record.line(f"set_aside {name} "
                        f"to={aside.relative_to(self.root)}")

    # ------------------------------------------------------- a step
    def run(self, step):
        """STEP once: refused (nothing acted), stopped, or passed."""
        begin, resume = step == "begin", self.env.get("K3_SITTING_RESUME")
        if resume is not None and not STEP_FORM.fullmatch(resume):
            raise Refused("K3_SITTING_RESUME is not a step's name")
        present = self.check_root(begin)
        exists = present and os.path.lexists(self.home)
        if not exists:
            if not begin:
                raise Refused("no sitting in K3_RUN_ROOT; begin first")
            if present and not set(os.listdir(self.root)) <= {"card"}:
                raise Refused("K3_RUN_ROOT holds more than its card/: "
                              "a sitting begins in a new run root")
            records = {name: [] for name in self.steps}
        else:
            problem = private_problem(os.lstat(self.home), os.getuid())
            if problem:
                raise Refused(f"K3_RUN_ROOT/sitting {problem}")
            self.writable = True
            steps = self.home / "steps"
            if begin and not attempts_of(steps, self.steps)["begin"]:
                raise Refused("K3_RUN_ROOT holds a sitting, and no begin "
                              "there: a sitting begins in a new run root")
            self.lock()
            records = attempts_of(steps, self.steps)
        states = {name: state_of(found) for name, found in records.items()}
        ledger = read_ledger(self.slot) if exists and not (
            begin and not os.path.lexists(self.slot)) else [{"card": "out"}]
        card, session = slot_state(ledger)
        problem = order_problem(step, self.steps, states, card, session,
                                resume, self.sessions,
                                self.env.get("K3_WORD") == END_EARLY)
        if problem:
            raise Refused(problem)
        bytecode_refusal(TREE, pathlib.Path(self.args.source))
        if not begin:
            self.load()
        kind, number, boot = step_kind(step)
        context = getattr(self, f"needs_{kind}")(
            number, boot, records, card, session, time.time())
        if not exists:
            self.make_home(present)
        attempt = len(records[step]) + 1
        record = Record(self.record_path(step, attempt), attempt)
        for line in (f"schema={STEP_SCHEMA}", f"step={step}",
                     f"index={self.index(step):02d}", f"attempt={attempt}",
                     f"sitting={self.name}", f"started={utc()}") + \
                tuple(f"{key}={context[key]}" for key in
                      ("resumed", "word", "said", "flag")
                      if context.get(key)):
            record.line(line)
        stop = failed = None
        try:
            getattr(self, f"act_{kind}")(record, number, boot, context)
        except Stop as error:
            stop = error
        except Failed as error:
            failed = error
        except (OSError, ValueError, Refused) as error:
            stop = Stop("tool", f"the step failed: {error}")
        record.line(f"ended={utc()}")
        record.line(f"verdict=STOP stop={stop.label} {stop.text}" if stop
                    else f"verdict=FAIL {failed}" if failed else
                    "verdict=PASS")
        record.close()
        for note in context.get("notes", []):
            print(f"{TAG}: NOTE {note}")
        for line in context.get("images", []):
            print(f"{TAG}: IMAGE {line}")
        if failed is not None:
            print(f"{TAG}: FAIL step={step} attempt={attempt} {failed}")
            return FAILED
        if stop is None:
            print(f"{TAG}: PASS step={step} attempt={attempt}")
            return PASS
        print(f"{TAG}: STOP step={step} attempt={attempt} stop={stop.label} "
              f"{stop.text}")
        return STOP

    def make_home(self, present):
        """The run root, if new, and sitting/ with its steps/, logs/, and
        lock, each of mode 0700, sitting/ created exclusively."""
        if not present:
            os.mkdir(self.root, 0o700)
        try:
            os.mkdir(self.home, 0o700)
        except FileExistsError:
            raise Refused("K3_RUN_ROOT holds a sitting") from None
        self.writable = True
        os.mkdir(self.home / "steps", 0o700)
        os.mkdir(self.home / "logs", 0o700)
        create(self.home / "lock", "")
        self.lock()

    def word(self, expected):
        problem = word_problem(self.env.get("K3_WORD"), expected)
        if problem:
            raise Refused(problem)
        return expected

    def said(self, now, after=None, name=None):
        problem = said_problem(self.env.get("K3_HUMAN_SAID"), now, after,
                               name)
        if problem:
            raise Refused(problem)
        return self.env["K3_HUMAN_SAID"]

    def resumed(self, records, step):
        return self.env.get("K3_SITTING_RESUME") if records[step] else None

    def staged_names(self):
        """{name: sha256} of stage/staging.txt's images."""
        try:
            text = (self.root / "stage" / "staging.txt").read_text(
                encoding="utf-8")
        except OSError:
            return {}
        return dict(re.findall(r"^image name=(\S+) bytes=[0-9]+ "
                               r"sha256=([0-9a-f]{64}) ", text, re.M))

    def log_offset(self):
        return os.stat(self.serial_log()).st_size

    # -------------------------------------------------- each step's needs
    def needs_begin(self, number, boot, records, card, session, now):
        context = {"word": self.word(f"human-authorized:sitting-"
                                     f"{self.name}"),
                   "said": self.said(now), "resumed": self.resumed(
                       records, "begin")}
        if self.form == "first":
            problem = rehearsal_problem(self.env.get("K3_REHEARSAL"),
                                        datetime.datetime.fromtimestamp(
                                            now, datetime.timezone.utc)
                                        .date())
            if problem:
                raise Refused(problem)
        if not form_present(CHECK_CAPTURE):
            raise Refused("tests/check-capture.py has no card mode "
                          "(--mode card)")
        context["plan"] = self.facts(now)
        if records["begin"] and os.path.lexists(self.plan_file) and \
                self.plan_file.read_text(encoding="utf-8") != \
                context["plan"]:
            raise Refused("begin's inputs are not the ones that its first "
                          "attempt recorded (sitting/plan.txt)")
        return context

    def needs_preflight(self, number, boot, records, card, session, now):
        return {"resumed": self.resumed(records, "preflight")}

    def needs_stage(self, number, boot, records, card, session, now):
        return {"resumed": self.resumed(records, "stage")}

    def needs_reading(self, number, boot, records, card, session, now):
        step = f"reading-{number}"
        if card != "out":
            raise Refused(f"{step} needs the card recorded out")
        self.serial_log()
        return {"resumed": self.resumed(records, step),
                "flag": last_flag(records, number),
                "rom": rom_only(self.root, records, number)}

    def needs_card_in(self, number, boot, records, card, session, now):
        step, before = f"card-in-{number}", f"reading-{number - 1}"
        image = self.sessions[number - 1][0]
        if card != "out":
            raise Refused(f"{step} needs the card recorded out")
        context = {"word": self.word(f"human-authorized:session-{image}"),
                   "said": self.said(now, self.ended(records, before),
                                     before),
                   "resumed": self.resumed(records, step), "image": image,
                   "offset": self.log_offset(),
                   "session": self.session_of(image)}
        directory = self.root / "card"
        stop = card_differs(directory)
        if stop:
            # A card that differs from its image, whichever image goes in
            # next: a stop, before the card goes in.
            context["stop"] = stop
            return context
        rewrite = rewrite_of(directory, image)
        write, readback, _ = last_records(directory, image)
        named = rewrite[1] if rewrite else (write or (None, {}))[1]
        pins = sitting_pins(self.pins_file)
        board = self.boards[image][0]
        problem = card_problem(
            directory, image, self.form, pins,
            self.fields_of(records, "preflight").get("partition_number"),
            self.staged_names(), board["staged_name"],
            card_json_of(self.cards, image, named.get("card_bytes")))
        if problem:
            raise Refused(problem)
        if pins[("firmware", image)] != self.pins.get(image):
            raise Refused(f"the sitting pins' firmware line of {image} has "
                          "changed since begin")
        place = card_json_path(self.cards, image, named["card_bytes"])
        problem = card_json_problem(place, image, self.form, named)
        if problem:
            raise Refused(problem)
        context["cited"] = [
            (name, directory / name) for name in (
                (rewrite[0],) if rewrite else (write[0], readback[0]))] + [
                    ("card.json", place / "card.json")]
        # The card that this session's closing evidence must read back
        # (closing()): the record that admits it, its size and SHA-256.
        context["admitted"] = (rewrite[0] if rewrite else write[0],
                               named["card_bytes"], named["card_sha256"])
        return context

    def needs_boot(self, number, boot, records, card, session, now):
        step = f"boot-{number}.{boot}"
        if card != "in" or session != number:
            raise Refused(f"{step} needs session {number}'s card recorded "
                          "in")
        memory = self.fields_of(records, "reading-0").get("memory")
        if not memory:
            raise Refused("reading-0 recorded no memory line")
        image = self.sessions[number - 1][0]
        session = self.session_of(image)
        if session:
            # A shell image's session is typed only under his word for the
            # card, and only the one that the card's line names.
            word = f"human-authorized:session-{image}"
            last = read_ledger(self.slot)[-1]
            if self.fields_of(records, f"card-in-{number}").get("word") != \
                    word:
                raise Refused(f"{step}: card-in-{number} recorded no word "
                              f"{word}, under which alone its session is "
                              "typed")
            if (last.get("session_file"), last.get("session_sha256")) != \
                    session:
                raise Refused(f"{step}: card-slot.txt's last line does not "
                              f"name {image}'s session file by its path and "
                              "SHA-256")
        # A boot resets after the session's boot before it (this step's
        # attempt before, or the boot before that recorded an image's
        # failure), which may have left no other reason for a reset; a
        # boot after card-in follows a reading's prompt.
        return {"resumed": self.resumed(records, step), "memory": memory,
                "flag": last_flag(records, number, boot),
                "log": self.serial_log(),
                "card_boot": seconds_value(self.env, "K3_CARD_BOOT_SECONDS",
                                           CARD_BOOT_SECONDS, SECONDS_FORM),
                "wait": seconds_value(self.env, "K3_WAIT_SECONDS",
                                      WAIT_SECONDS),
                "tail": seconds_value(self.env, "K3_TAIL_SECONDS",
                                      TAIL_SECONDS),
                "session": session,
                "typist": seconds_value(self.env, "K3_TYPIST_SECONDS",
                                        TYPIST_SECONDS)}

    def needs_card_out(self, number, boot, records, card, session, now):
        step = f"card-out-{number}"
        if card != "in" or session != number:
            raise Refused(f"{step} needs session {number}'s card recorded "
                          "in")
        last = next((f"boot-{number}.{b}" for b in range(9, 0, -1)
                     if records.get(f"boot-{number}.{b}")),
                    f"card-in-{number}")
        return {"said": self.said(now, self.ended(records, last), last),
                "resumed": self.resumed(records, step),
                "image": self.sessions[number - 1][0],
                "offset": self.log_offset()}

    def needs_end(self, number, boot, records, card, session, now):
        if card != "out":
            raise Refused("end needs the card recorded out: the card is "
                          "recorded in")
        self.serial_log()
        states = {name: state_of(found) for name, found in records.items()}
        context = {"resumed": self.resumed(records, "end"),
                   "device": self.env.get("K3_CARD_DEVICE"), "notes": [],
                   "images": image_lines(self.sessions, states,
                                         self.closings(records))}
        if self.env.get("K3_WORD") == END_EARLY:
            # An early end (order_problem()): his word and its time, after
            # the last step that ran, and the first that did not.
            pending = first_pending(self.steps[:-1], states, self.sessions)
            before = self.steps[self.steps.index(pending) - 1]
            context.update(word=END_EARLY, early=pending, said=self.said(
                now, self.ended(records, before), before))
            context["notes"].append(
                f"an early end, before {pending}, on his word of "
                f"{context['said']}: each image that did not run is NOT-RUN, "
                "and runs in a later sitting")
        return context

    def closings(self, records):
        """{session: closing()'s state} of each session whose card-in
        passed, by the card that it admitted (its record's admitted=,
        card_bytes=, card_sha256=) after its card-out (the ledger's
        said=); unread while the card is in."""
        ledger = read_ledger(self.slot) if os.path.lexists(self.slot) \
            else []
        out = {}
        for number, (image, *_) in enumerate(self.sessions, 1):
            passed = [path for _, path, last in records.get(
                f"card-in-{number}", []) if last == "verdict=PASS"]
            if not passed:
                continue
            said = next((entry.get("said") for entry in ledger
                         if entry["card"] == "out" and
                         entry.get("session") == str(number)), None)
            out[number] = closing(self.root / "card", image, key_values(
                passed[-1].read_text(encoding="utf-8")), said)[0] \
                if said else "unread"
        return out

    # --------------------------------------------------------- the acts
    def act_begin(self, record, number, boot, context):
        if not os.path.lexists(self.plan_file):
            create(self.plan_file, context["plan"])
        record.line(f"plan=sitting/plan.txt sha256="
                    f"{file_sha(self.plan_file)}")
        if not os.path.lexists(self.slot):
            create(self.slot, f"card=out step=begin recorded={utc()} "
                   f"log_offset={os.stat(self.env['K3_SERIAL_LOG']).st_size}"
                   "\n")
        code, text = self.tool(record, "console-check", [CONSOLE, "check"])
        if code:
            raise Stop(*tool_stop(text, ("1", "the console tool's check "
                                         "did not pass")))
        if not os.path.lexists(self.root / "session.txt"):
            code, text = self.tool(record, "console-start",
                                   [CONSOLE, "start"])
            if code:
                raise Stop(*tool_stop(text, ("1", "the console tool's "
                                             "session did not start")))

    def act_preflight(self, record, number, boot, context):
        self.set_aside(record, "preflight-before")
        output = self.root / "preflight-before"
        code, _ = self.tool(record, "preflight", [PREFLIGHT, output])
        verdict = read_line(output / "verdict.txt")
        record.line(f"preflight={verdict.split(' ', 2)[1] if verdict else ''}")
        if code:
            raise Stop(preflight_stop(code, verdict),
                       "the preflight did not pass: "
                       f"{verdict or 'no verdict'}")
        numbers = re.findall(r"^partition_number=(.*)$", (
            output / "preflight.txt").read_text(encoding="utf-8"), re.M)
        if not numbers or not re.fullmatch(r"[1-9][0-9]?", numbers[-1]):
            raise Stop("3", "the preflight recorded no partition_number")
        record.line(f"partition_number={numbers[-1]}")

    def act_stage(self, record, number, boot, context):
        self.set_aside(record, "stage")
        pairs = [f"{staged}={self.boards[image][2]['board_image']}"
                 for image, _, staged, _ in self.sessions]
        code, text = self.tool(record, "stage",
                               [STAGE, self.root / "stage", *pairs])
        if code:
            raise Stop(*tool_stop(text, ("tool", last_stop_text(text))))
        staged = self.staged_names()
        for image, _, name, _ in self.sessions:
            want = self.boards[image][0]["board_image"]["sha256"]
            if staged.get(name) != want:
                raise Stop("tool", f"{name} on the partition is not "
                           f"board.json's board image of {image}")
            record.line(f"staged {name} sha256={want}")

    def act_card_in(self, record, number, boot, context):
        if context.get("stop"):
            raise Stop(*context["stop"])
        stop, line = bus_stop(self.usb, "card-in")
        record.line(line)
        if stop:
            raise Stop(*stop)
        for name, path in context["cited"]:
            record.line(f"cited {name} sha256={file_sha(path)}")
        for key, value in zip(("admitted", "card_bytes", "card_sha256"),
                              context["admitted"]):
            record.line(f"{key}={value}")
        entry = (f"card=in session={number} image={context['image']} "
                 f"step=card-in-{number} said={context['said']} "
                 f"recorded={utc()} log_offset={context['offset']}")
        if context["session"]:
            # A shell image's session file, which the console tool types
            # with this card in, and only it (k3-console.sh card_admit()).
            entry += (f" session_file={context['session'][0]} "
                      f"session_sha256={context['session'][1]}")
        append(self.slot, f"{entry}\n")
        record.line(entry)

    def act_card_out(self, record, number, boot, context):
        entry = (f"card=out session={number} image={context['image']} "
                 f"step=card-out-{number} said={context['said']} "
                 f"recorded={utc()} log_offset={context['offset']}")
        append(self.slot, f"{entry}\n")
        record.line(entry)

    def act_reading(self, record, number, boot, context):
        stop, line = bus_stop(self.usb, "reading")
        record.line(line)
        if stop:
            raise Stop(*stop)
        argv = [ENV_TOOL, "reading", number] + (
            [context["flag"]] if context["flag"] else [])
        code, text = self.tool(record, "reading", argv, self.child_env(
            K3_NOR_READ="human-authorized"))
        if code:
            raise Stop(*flagged(tool_stop(text, (
                "tool", last_stop_text(text))), context["flag"],
                context["rom"]))
        fields = key_values(last_attempt((
            self.root / "readings" / f"reading-{number}.txt").read_text(
                encoding="utf-8")))
        if number == 0:
            if fields.get("memory", "none") == "none":
                raise Stop("tool", "reading-0 recorded no memory line")
            record.line(f"memory={fields['memory']}")
        record.line(f"compared={fields.get('compared', 'none')}")

    def act_boot(self, record, number, boot, context):
        image, _, staged, _ = self.sessions[number - 1]
        board, board_path, files = self.boards[image]
        terminal, measured = expectation_inputs(self.build,
                                                files["expectation"], image)
        if not os.path.lexists(self.root / "boots"):
            os.mkdir(self.root / "boots", 0o700)
        directory = self.root / "boots" / \
            f"boot-{number}.{boot}-a{record.attempt}"
        os.mkdir(directory, 0o700)
        code, text = self.tool(
            record, "reset", [CONSOLE, "reset"] + (
                [context["flag"]] if context["flag"] else []),
            self.child_env(K3_BOOT_SECONDS=f"{context['card_boot']:g}"),
            directory / "reset.txt")
        reset = key_values(text)
        console = None if code == 0 else tool_stop(
            text, ("tool", last_stop_text(text)))
        if console and console[0] == "12":
            console = (banner_label(console[1], read_ledger(self.slot)),
                       console[1])
        if console and "reset_utc" not in reset:
            raise Stop(*flagged(console, context["flag"]))
        log, offset = context["log"], int(reset["offset_before"])
        outcome, end, outcome_stop = "no-banners", os.stat(log).st_size, None
        # A shell image's session, typed into the monitor that this reset
        # booted, by the console tool alone, from the reset's banners on.
        typist = self.start_typist(directory, context["session"][0]) \
            if code == 0 and context["session"] else None
        if code == 0:
            argv = [PYTHON, "-I", "-B", UBOOT, "wait-end", log, offset,
                    f"{context['wait']:g}", f"{context['tail']:g}", terminal]
            if board.get("digest"):
                argv.append(board["harts"][-1]["hartid"])
            wait_code, wait_text = self.tool(record, "wait-end", argv)
            match = re.fullmatch(r"([a-z]+) ([0-9]+)",
                                 (wait_text.strip().splitlines() or [""])[-1])
            if wait_code or not match:
                outcome_stop = ("tool", "the wait for the run's end failed")
            else:
                outcome, end = match.group(1), int(match.group(2))
        typed, typist_stopped = ["typist=none"], None
        if typist is not None:
            typed, typist_stopped = self.end_typist(record, directory,
                                                    typist, outcome, context)
        with open(log, "rb") as source:
            source.seek(offset)
            data = source.read(max(0, end - offset))
        capture = directory / "serial.log"
        create(capture, data)
        create(directory / "load.txt",
               load_lines(data.decode("utf-8", "replace")))
        argv = [PYTHON, "-I", "-B", CHECK_CAPTURE, capture, "--mode", "card",
                "--expect", files["expectation"], "--board", board_path,
                "--memory", context["memory"], "--image",
                files["board_image"], "--toolchain", "gcc", "--pins",
                GUEST_PINS]
        if self.args.observed:
            argv += ["--observed", self.args.observed]
        for key in ("report", "kernel", "dtb"):
            argv += [f"--{key}", measured[key]] if key in measured else []
        if "reference" in files:
            argv += ["--reference", files["reference"]]
        if context["session"]:
            # What was typed, as MVP 1.0's typed runs gave it to the form.
            for option, name in (("--typed", "typed.txt"),
                                 ("--nonce", "nonce.txt")):
                if (directory / name).is_file():
                    argv += [option, directory / name]
            argv += ["--session", context["session"][0]]
        argv += ["--build-root", self.build, "--json",
                 directory / "result.json"]
        form_code, form_text = self.tool(record, "form", argv,
                                         output=directory / "check.txt")
        result = read_json(directory / "result.json") \
            if form_code == 1 else None
        label, stops = form_stop(result, self.form) if form_code == 1 else \
            (None, "none")
        ended = outcome != "timeout"
        finding = form_finding(form_text, label, result, ended)
        kind = form_class(form_code, result, label, ended)
        form = (label, finding) if kind == "board" else ("tool", (
            "the form cannot judge its inputs")) if kind == "tool" else None
        never = (f"a run that never ends: no end line within "
                 f"{context['wait']:g} s; {finding}")
        outcome_stop = outcome_stop or {
            "boot": ("B3", "a boot that the session did not plan: a second "
                     "SPL banner after the reset's (S3-E's stop (q))"),
            "nor": ("B4", "the boot's ROM lines are the NOR's: the boot ROM "
                    "did not take the card"),
            "timeout": (form[0], never) if form else None}.get(outcome)
        audit_code, audit_text = self.tool(record, "audit",
                                           [CONSOLE, "audit"])
        audit = None
        if audit_code:
            label, reason = tool_stop(audit_text, ("12", "the console's "
                                                   "audit failed"))
            audit = (banner_label(reason, read_ledger(self.slot))
                     if label == "12" else label, reason)
        bus, usb = bus_stop(self.usb, "boot")
        stop = boot_stop(bus, outcome_stop, typist_stopped or form, audit,
                         console)
        failure = None if stop else ("image", never) \
            if outcome == "timeout" else ("image", finding) \
            if kind == "image" else None
        # The judge runs wherever the run ended and the board did not stop
        # it; after the form's failure its record is kept, and changes no
        # verdict, but a judge that gave none is said (judged_after()).
        judged = "none"
        if stop is None and outcome in ("end", "terminal"):
            judged, verdict = self.judge(record, directory,
                                         files["expectation"], capture)
            stop, failure, note = judged_after(failure, verdict)
            if note:
                context.setdefault("notes", []).append(note)
        text = capture.read_text(encoding="utf-8", errors="replace")
        lines = [
            f"run={directory.name}", f"step=boot-{number}.{boot}",
            f"attempt={record.attempt}", f"sitting={self.name}",
            f"form={self.form}", f"session={number}", f"image={image}",
            f"image_sha256={board['board_image']['sha256']}",
            f"board_json_sha256={file_sha(board_path)}",
            *(f"{key}=" + (f"{path.relative_to(self.build).as_posix()} "
                          f"sha256={file_sha(path)}" if path else "none")
              for key, path in (("expect", files["expectation"]),
                                ("report", measured.get("report")),
                                ("kernel", measured.get("kernel")),
                                ("dtb", measured.get("dtb")),
                                ("reference", files.get("reference")))),
            f"memory={context['memory']}",
            "observed_sha256=" + (file_sha(self.args.observed)
                                  if self.args.observed else "none"),
            "session_file=" + (" sha256=".join(context["session"])
                               if context["session"] else "none"),
            *typed,
            "toolchain=gcc", "launcher=uboot-autoboot-card",
            f"loader=uboot-autoboot-card be_image={staged}",
            f"be_image={staged}",
            f"remote_image_sha256={self.staged_names().get(staged, 'none')}",
            "card=in", f"boot_id_before=reset-{reset.get('reset_seq')}"
            f"@{offset}", f"reset_utc={reset.get('reset_utc', '')}",
            f"serial_range={offset}-{end}", f"outcome={outcome}",
            "halt=" + ("seen" if outcome in ("end", "terminal") else
                       "not-seen"),
            f"spl_banner={first_match(text, r'^U-Boot SPL .*$')}",
            f"uboot_banner={first_match(text, r'^U-Boot 20.*$')}",
            "board_kernel=none (boot from system reset)",
            f"check_status={form_code}", f"stops={stops}",
            first_match(form_text, r"^BE_MVP_RESULT: .*$"), usb,
            f"banner_audit={'PASS' if audit is None else audit[1]}",
            f"judge={judged}"] + (
                [] if stop is None else [f"stop={stop[0]} {stop[1]}"]) + (
                [] if failure is None else
                [f"failure={failure[0]} {failure[1]}"]) + [
                    "verdict=" + ("STOP" if stop else "FAIL" if failure
                                  else "PASS")]
        create(directory / "run.txt",
               "".join(f"{line}\n" for line in lines if line))
        sums = "".join(f"{file_sha(path)}  {path.name}\n" for path in
                       sorted(directory.iterdir()) if path.is_file())
        create(directory / "SHA256SUMS", sums)
        record.line(f"outcome={outcome}")
        record.line(f"stops={stops}")
        record.line(f"judge={judged}")
        record.line(usb)
        if stop is not None:
            raise Stop(*stop)
        if failure is not None:
            raise Failed(*failure)

    def start_typist(self, directory, session):
        """The console tool's guest-type of SESSION into DIRECTORY, the
        boot's, with a fresh nonce: a child of its own process group, with
        K3_GUEST_TYPING=human-authorized for it alone, its output
        typist.txt."""
        descriptor = os.open(directory / "typist.txt", os.O_WRONLY |
                             os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
        with os.fdopen(descriptor, "wb") as file:
            return subprocess.Popen(
                [str(CONSOLE), "guest-type", session, os.urandom(8).hex(),
                 str(directory)], cwd="/",
                env=self.child_env(K3_GUEST_TYPING="human-authorized"),
                stdin=subprocess.DEVNULL, stdout=file,
                stderr=subprocess.STDOUT, start_new_session=True)

    def end_typist(self, record, directory, typist, outcome, context):
        """The typist's end, before anything of the boot is judged: after
        a run that the board was not seen to end (OUTCOME neither end nor
        terminal), stopped first (stop_group()) where it has not ended by
        itself; after one that it was, waited for up to K3_TYPIST_SECONDS,
        then stopped likewise. Recorded (typist=stopped, or typist=session
        with its exit status and last line); a tool stop, nothing more
        done, where its process group was not seen to end. (run.txt's lines
        of what was typed, typist_stop()'s of a typist that ended by
        itself.)"""
        if outcome in ("end", "terminal"):
            try:
                typist.wait(timeout=context["typist"])
            except subprocess.TimeoutExpired:
                pass
        stopped = typist.poll() is None
        if (stopped or group_alive(typist.pid)) and not stop_group(typist):
            record.line("typist=running")
            raise Stop("tool", "the typist's process group was not seen to "
                       "end after TERM and KILL: no later step may race it")
        text = (directory / "typist.txt").read_text(encoding="utf-8",
                                                     errors="replace")
        last = (text.strip().splitlines() or [""])[-1]
        line = (f"typist=stopped typist_status={typist.returncode}"
                if stopped else f"typist=session typist_status="
                f"{typist.returncode} {last}")
        record.line(line)
        lines = [line.strip()]
        for name in ("typed.txt", "nonce.txt"):
            path = directory / name
            lines.append(f"{path.stem}=" + (
                f"{name} sha256={file_sha(path)}" if path.is_file()
                else "none"))
        return lines, None if stopped else typist_stop(typist.returncode,
                                                       text)

    def judge(self, record, directory, expectation, capture):
        """(judge= line, verdict) of the scenario's judge on the capture
        alone (JUDGES), where the image is its scenario's own: verdict None
        for its PASS, (class, text) for a failure (judge_class()), or a
        tool stop for a judge that did not give its verdict, or for an
        expectation that cannot be read to choose it; ("none", None) for
        an image with no judge."""
        expect = read_json(expectation)
        if not isinstance(expect, dict):
            return "unread", ("tool", (
                "the image's expectation cannot be read, so its scenario's "
                "judge cannot be chosen"))
        scenario = expect.get("scenario")
        if scenario not in JUDGES or expect.get("image") != scenario:
            return "none", None
        name, options = JUDGES[scenario]
        code, _ = self.tool(
            record, "judge", [PYTHON, "-I", "-B", MVP_DIR / "tests" / name,
                              *options, "--expect", expectation, "--console",
                              capture, "--out", directory / "judge.txt"],
            output=directory / "judge.log")
        line = read_line(directory / "judge.txt")
        verdict = judge_class(read_text(directory / "judge.txt"), code)
        if verdict is None:
            return f"{name} exit={code}", ("tool", (
                f"the scenario's judge {name} gave no verdict (exit {code}): "
                f"{line[:120] or 'no output'}"))
        return f"{name} {line}", None if verdict == "pass" else (
            verdict, line)

    def act_end(self, record, number, boot, context):
        for line in context["images"]:
            record.line(f"image {line}")
        if context.get("early"):
            record.line(f"early={context['early']} said={context['said']}")
        code, text = self.tool(record, "fedora", [ENV_TOOL, "fedora"])
        if code:
            raise Stop(*tool_stop(text, ("2", "Fedora did not come up")))
        self.set_aside(record, "preflight-after")
        output = self.root / "preflight-after"
        code, _ = self.tool(record, "preflight", [PREFLIGHT, output])
        after = read_line(output / "verdict.txt")
        if code:
            raise Stop(preflight_stop(code, after), "the preflight after the "
                       f"sitting did not pass: {after or 'no verdict'}")
        if after != read_line(self.root / "preflight-before" /
                              "verdict.txt"):
            raise Stop("B2", "the preflight after the sitting is not the one "
                       "before it: a board that does not come back to its "
                       "boot from the NOR (S3-E's stop (p))")
        rule = ("the last sitting has ended: remove the card reader's access "
                "rule" if self.last else "the card reader's "
                "access rule stays until the last sitting has ended")
        if context["device"]:
            code, text = self.tool(record, "remove-command", [
                PYTHON, "-I", "-B", CARD_DEVICE, "remove-command",
                "--device", context["device"]])
            command = first_match(text, r"^BE_MVP_K3_CARD: REMOVE .*$")
            if code or not command:
                raise Stop("tool", "k3-card-device.py printed no "
                           "removal command")
            context["notes"].append(f"{rule}; {command}")
        else:
            context["notes"].append(f"{rule}; K3_CARD_DEVICE was not given, "
                                    "so no removal command is printed")

    # ------------------------------------------------------------ status
    def status(self):
        """The inputs given, each step's state, the card's, and each
        image's line (end's): read from the run root alone, contacting
        nothing."""
        args = self.args
        print(f"{TAG}: STATUS sitting={self.name} form={self.form} "
              f"run_root={self.root}")
        for key, value in (("plan", args.plan), ("build", args.build),
                           ("gate", args.gate), ("cards", args.cards),
                           ("usb", args.usb), ("source", args.source),
                           ("observed", args.observed or "none"),
                           ("sitting_pins", args.sitting_pins),
                           ("session_files", self.session_text())):
            print(f"input {key}={value}")
        records = attempts_of(self.home / "steps", self.steps)
        for step in self.steps:
            print(f"step {self.index(step):02d} {step} "
                  f"{state_of(records[step])}")
        # Each image's line, end's, by the records as they stand: after the
        # last read-backs, the visit's verdicts.
        states = {name: state_of(found) for name, found in records.items()}
        for line in image_lines(self.sessions, states, self.closings(records)):
            print(f"image {line}")
        if os.path.lexists(self.slot):
            card, session = slot_state(read_ledger(self.slot))
            print(f"card={card}" + (f" session={session}" if session else ""))
        else:
            print("card=none")
        return PASS


# ------------------------------------------------------------- self-test
SELF_FIRST = "two-guests-off:3:be-mvp-two-guests-off-gcc.img"
# A rewrite record as tools/k3-card-device.py rewrite writes it, at the
# commit of the board's card tools b243cff7: its own test's stand-in
# machine (tests/test-k3-card-device.py), a passing rewrite of restart's
# card image to anchor's on a card of 16 MiB.
SELF_REWRITE = (
    "schema=be-mvp-k3-card-rewrite-v1\n"
    "tool_sha256="
    "49174caff594d51b357fd21a0ad03711a18382426b7f67438461d90625cb9937\n"
    "image=anchor\n"
    "sitting=second\n"
    "card_bytes=16777216\n"
    "firmware_sha256="
    "c3bf47ea1f4a4a605470313cacb3a44f4a461f68c6faeab07e737610cb5ac835\n"
    "fit_sha256="
    "da4270e3735a3418c9d462af2e17d045132dede43df058e85b1f0399fcf96f1b\n"
    "environment_sha256="
    "ba5285161ba6eed0085fb13784ce5c92f70ebc268b94fd66aa1d68a32884204d\n"
    "be_image=be-mvp-anchor-gcc.img\n"
    "be_part=6\n"
    "reader_sha256="
    "bf1d7c6552378ad01a5e990aa593e44dd2f33113e0368db9ed84db605e75b2f1\n"
    "diskseq=7\n"
    "from=restart\n"
    "from_sha256="
    "96858ce03517c0be3b264f6810ec1abbf09adf0a0b454800028066a764d65e94\n"
    "blocks=0x0 0x400000 0xc00000\n"
    "confirm=1b7ae271320e\n"
    "started=2027-01-01T09:20:25Z\n"
    "from_blocks=equal\n"
    "written_bytes=12582912\n"
    "flushed=yes\n"
    "read_bytes=16777216\n"
    "region=mbr equal\n"
    "region=gpt-primary equal\n"
    "region=gap-0 equal\n"
    "region=env equal\n"
    "region=gap-1 equal\n"
    "region=bootinfo equal\n"
    "region=gap-2 equal\n"
    "region=fsbl equal\n"
    "region=gap-3 equal\n"
    "region=esos equal\n"
    "region=fit equal\n"
    "region=uboot equal\n"
    "region=zeros equal\n"
    "region=gpt-backup equal\n"
    "card_sha256="
    "85d744dce3ab502aa027a5d7823ac9cd9cc5787416fb6041396c37ba580f3da6\n"
    "utc=2027-01-01T09:20:25Z\n"
    "card_rewrite=passed\n"
)
SELF_SECOND = ("anchor:3:be-mvp-anchor-gcc.img "
               "k3-breach-g1:1:be-mvp-anchor-k3-breach-g1-gcc.img "
               "k3-breach-c:1:be-mvp-anchor-k3-breach-c-gcc.img")


class Cases:
    """The self-test's verdicts, one per case."""

    def __init__(self):
        self.count, self.failures = 0, []

    def case(self, name, condition):
        self.count += 1
        if not condition:
            self.failures.append(name)
            print(f"{TAG}_SELF_TEST: FAIL {name}")

    def problem(self, name, got, text):
        """GOT, a rule's problem, holds TEXT (or is None for None)."""
        self.case(name, got is None if text is None else
                  got is not None and text in got)

    def refused(self, name, text, function, *arguments):
        try:
            function(*arguments)
        except Refused as error:
            self.case(name, text in str(error))
            return
        except (OSError, ValueError, KeyError) as error:
            self.case(f"{name} ({type(error).__name__}: {error})", False)
            return
        self.case(f"{name} (not refused)", False)


def write_fields(path, fields):
    path.write_text("".join(f"{key}={value}\n" for key, value in
                            fields.items()), encoding="utf-8")


def test_plan_and_order(cases):
    first, second = parse_plan(SELF_FIRST), parse_plan(SELF_SECOND)
    steps = plan_steps(first)
    cases.case("plan: the first sitting's 11 steps", steps == [
        "begin", "preflight", "stage", "reading-0", "card-in-1", "boot-1.1",
        "boot-1.2", "boot-1.3", "card-out-1", "reading-1", "end"])
    cases.case("plan: the second sitting's 19 steps",
               len(plan_steps(second)) == 19 and plan_steps(second)[10:14]
               == ["card-in-2", "boot-2.1", "card-out-2", "reading-2"])
    cases.case("plan: step kinds", (step_kind("boot-2.1"), step_kind(
        "card-in-3"), step_kind("reading-0"), step_kind("end")) == (
        ("boot", 2, 1), ("card_in", 3, None), ("reading", 0, None),
        ("end", None, None)))
    for name, text, want in (
            ("an item", "anchor:3", "IMAGE:BOOTS:STAGED"),
            ("no boots", "anchor:0:be-mvp-anchor-gcc.img", "IMAGE:BOOTS"),
            ("ten boots", "anchor:10:be-mvp-anchor-gcc.img", "IMAGE:BOOTS"),
            ("a staged name", "anchor:1:anchor.img", "IMAGE:BOOTS"),
            ("a long staged name", f"a:1:be-mvp-{'x' * 31}-gcc.img",
             "IMAGE:BOOTS"),
            ("no session", "", "no session"),
            ("ten sessions", " ".join(f"i{n}:1:be-mvp-i{n}-gcc.img"
                                      for n in range(10)), "more than nine"),
            ("an image twice", "a:1:be-mvp-a-gcc.img a:1:be-mvp-b-gcc.img",
             "an image twice"),
            ("a staged name twice", "a:1:be-mvp-a-gcc.img "
             "b:1:be-mvp-a-gcc.img", "staged name twice")):
        cases.refused(f"plan: {name}", want, parse_plan, text)

    def order(name, step, given, want, card="out", session=None,
              resume=None):
        states = dict.fromkeys(steps, "not-run")
        states.update(given)
        cases.problem(f"order: {name}", order_problem(
            step, steps, states, card, session, resume), want)

    def upto(last, **more):
        given = dict.fromkeys(steps[:steps.index(last) + 1], "passed")
        given.update({key.replace("_", "-"): value for key, value in
                      more.items()})
        return given

    order("begin first", "begin", {}, None)
    order("the step before", "preflight", {}, "begin has not passed")
    order("the step before, stopped", "stage", {"begin": "passed",
                                                "preflight": "stopped"},
          "the sitting stopped at preflight")
    order("passed", "stage", upto("stage"), "stage has passed")
    order("closed, before passed", "reading-1", upto("end"),
          "the sitting is closed")
    order("B10", "reading-0", upto("stage", reading_0="failed-twice"),
          "B10: reading-0 has failed twice", resume="reading-0")
    order("B10, without resume", "reading-0",
          upto("stage", reading_0="failed-twice"), "B10")
    order("stopped", "reading-0", upto("stage", reading_0="stopped"),
          "K3_SITTING_RESUME=reading-0 takes it up")
    order("resume names another", "reading-0",
          upto("stage", reading_0="stopped"), "names stage, not reading-0",
          resume="stage")
    order("resumed", "reading-0", upto("stage", reading_0="stopped"), None,
          resume="reading-0")
    order("resume of a step that has not stopped", "stage",
          upto("preflight"), "but stage has not stopped", resume="stage")
    stopped = upto("boot-1.1", **{"boot-1.2": "stopped"})
    order("after a stop", "boot-1.3", stopped, "stopped at boot-1.2",
          card="in", session=1)
    order("close-out: card-out", "card-out-1", stopped, None, card="in",
          session=1)
    order("close-out: card-out, the card out", "card-out-1", stopped,
          "stopped at boot-1.2")
    order("close-out: the reading", "reading-1",
          dict(stopped, **{"card-out-1": "passed"}), None)
    order("close-out: the reading, before card-out", "reading-1", stopped,
          "stopped at boot-1.2")
    order("close-out: end", "end", dict(stopped, **{
        "card-out-1": "passed", "reading-1": "passed"}), None)
    order("close-out: end, the card in", "end", stopped,
          "the card is recorded in", card="in", session=1)
    # An early end, on his word (END_EARLY): end at a session's boundary
    # alone, the card out, no stop standing; the word refused elsewhere.
    steps2 = plan_steps(second)

    def early(name, step, last, want, card="out", session=None,
              given=None, word=True):
        states = dict.fromkeys(steps2, "not-run")
        states.update(dict.fromkeys(steps2[:steps2.index(last) + 1],
                                    "passed"), **(given or {}))
        cases.problem(f"early end: {name}", order_problem(
            step, steps2, states, card, session, None, second, word), want)

    early("after the first session", "end", "reading-1", None)
    early("after reading-0, before any card", "end", "reading-0", None)
    early("without the word, named", "end", "reading-1",
          "card-in-2 has not passed; an early end, before it, needs "
          f"K3_WORD={END_EARLY}", word=False)
    within = dict.fromkeys(steps2, "not-run")
    within.update(dict.fromkeys(steps2[:steps2.index("boot-2.1") + 1],
                                "passed"))
    cases.case("early end: within a session without the word, refused as "
               "before, the word not named where it would not serve",
               order_problem("end", steps2, within, "in", 2, None, second,
                             False) == "card-out-2 has not passed")
    early("within a session", "end", "boot-2.1",
          "card-out-2 has not passed: an early end", card="in", session=2)
    early("within a session, the card out", "end", "card-out-2",
          "reading-2 has not passed: an early end")
    early("the card recorded in", "end", "reading-1",
          "the card is recorded in", card="in", session=1)
    early("every session run", "end", "reading-3",
          "every session has run, and end takes no word")
    early("a stop standing", "end", "reading-1",
          "not for a sitting that stopped", given={"boot-2.1": "stopped",
                                                   "card-in-2": "passed"})
    early("with another step", "card-in-2", "reading-1",
          f"K3_WORD={END_EARLY} is end's alone")
    early("the card's next step after it", "card-in-2", "reading-1",
          "the sitting is closed", given={"end": "passed"}, word=False)
    cases.case("early end: the word's form", word_problem(
        END_EARLY, END_EARLY) is None and word_problem(
            "human-authorized:end-late", END_EARLY) is not None)
    # An image's failure: the step has run, and the sitting goes on.
    failed = upto("boot-1.1", **{"boot-1.2": "failed"})
    order("after an image's failure, the next boot", "boot-1.3", failed,
          None, card="in", session=1)
    order("an image's failure is not run again", "boot-1.2", failed,
          "recorded an image's failure", card="in", session=1)
    order("an image's failure is not taken up", "boot-1.2", failed,
          "recorded an image's failure", card="in", session=1,
          resume="boot-1.2")
    order("after an image's failure, the card out", "card-out-1", dict(
        failed, **{"boot-1.3": "failed"}), None, card="in", session=1)
    # A stop of the board: never taken up again; only the close-out, the
    # close-out's own stop of the board not run again either.
    cases.case("state: a stop of the board, by its label", [state_of(
        [(1, None, f"verdict=STOP stop={label} x")]) for label in (
            "B2", "B4", "B11", "j", "10", "12")] == ["board-stop"] * 6)
    cases.case("state: any other stop, taken up once", [state_of(
        [(1, None, f"verdict=STOP stop={label} x")]) for label in (
            "tool", "1", "3", "7", "8", "13", "2")] == ["stopped"] * 7)
    board = upto("boot-1.1", **{"boot-1.2": "board-stop"})
    order("a stop of the board, taken up by name", "boot-1.2", board,
          "is not taken up again", card="in", session=1, resume="boot-1.2")
    order("a stop of the board, without resume", "boot-1.2", board,
          "is not taken up again", card="in", session=1)
    order("after a stop of the board, the next boot", "boot-1.3", board,
          "the board stopped at boot-1.2", card="in", session=1)
    order("after a stop of the board: card-out", "card-out-1", board, None,
          card="in", session=1)
    order("after a stop of the board: the reading", "reading-1",
          dict(board, **{"card-out-1": "passed"}), None)
    order("a close-out's stop of the board is not run again", "reading-1",
          dict(board, **{"card-out-1": "passed", "reading-1":
                         "board-stop"}), "is not taken up again",
          resume="reading-1")
    order("after the close-out's stop of the board: end", "end", dict(
        board, **{"card-out-1": "passed", "reading-1": "board-stop"}), None)
    order("a tool's stop before a stop of the board, not taken up",
          "boot-1.1", dict(board, **{"boot-1.1": "stopped"}),
          "the board stopped at boot-1.2", card="in", session=1,
          resume="boot-1.1")
    order("a tool's stop in the close-out, taken up by name", "reading-1",
          dict(board, **{"card-out-1": "passed", "reading-1": "stopped"}),
          None, resume="reading-1")

    # Spare boots: restart:3+2, two in place of boots of class margin.
    spared = parse_plan("restart:3+2:be-mvp-restart-gcc.img")
    spare_steps = plan_steps(spared)
    cases.case("plan: two spare boots", spared == [
        ("restart", 3, "be-mvp-restart-gcc.img", 2)] and spare_steps[4:11]
        == ["card-in-1", "boot-1.1", "boot-1.2", "boot-1.3", "boot-1.4",
            "boot-1.5", "card-out-1"] and "boot-1.6" not in spare_steps)
    for name, text in (("a third spare", "restart:3+3:be-mvp-r-gcc.img"),
                       ("no spare", "restart:3+0:be-mvp-r-gcc.img"),
                       ("ten boots with spares", "a:8+2:be-mvp-a-gcc.img")):
        cases.refused(f"plan: {name}", "COUNT+SPARES", parse_plan, text)

    def spare(name, step, boots, want):
        states = dict.fromkeys(spare_steps, "not-run")
        states.update(dict.fromkeys(spare_steps[:5], "passed"))
        states.update({f"boot-1.{n}": state for n, state in
                       enumerate(boots, 1)})
        cases.problem(f"spares: {name}", order_problem(
            step, spare_steps, states, "in", 1, None, spared), want)
    spare("none needed: the card out", "card-out-1",
          ["passed"] * 3, None)
    spare("none needed: refused", "boot-1.4", ["passed"] * 3,
          "3 boots have passed")
    spare("one margin: its spare", "boot-1.4",
          ["margin", "passed", "passed"], None)
    spare("one margin: the card out before its spare", "card-out-1",
          ["margin", "passed", "passed"], "boot-1.4 has not passed")
    spare("one margin, its spare passed: the second refused", "boot-1.5",
          ["margin", "passed", "passed", "passed"], "3 boots have passed")
    spare("one margin, its spare passed: the card out", "card-out-1",
          ["margin", "passed", "passed", "passed"], None)
    spare("one margin, its spare a margin: the second", "boot-1.5",
          ["margin", "passed", "passed", "margin"], None)
    spare("both spares used: the card out", "card-out-1",
          ["margin", "margin", "passed", "passed", "passed"], None)
    spare("two margins: the second spare", "boot-1.5",
          ["margin", "margin", "passed", "passed"], None)
    spare("an image's failure: no spare", "boot-1.4",
          ["margin", "failed", "passed"], "the image has failed")
    spare("an image's failure: the card out", "card-out-1",
          ["margin", "failed", "passed"], None)
    spare("a spare before the planned boots", "boot-1.4",
          ["margin", "passed"], "boot-1.3 has not passed")
    spare("the second spare, the first passed over", "boot-1.5",
          ["passed"] * 3, "3 boots have passed")
    spare("a run that never ended before it: no spare", "boot-1.4",
          ["failed", "margin", "passed"], "the image has failed")


def test_records(cases, scratch):
    steps = plan_steps(parse_plan(SELF_FIRST))

    def records(name, files):
        directory = scratch / "records" / name
        directory.mkdir(parents=True)
        for file, lines in files.items():
            (directory / file).write_text("".join(
                f"{line}\n" for line in lines), encoding="utf-8")
        return directory

    found = attempts_of(records("states", {
        "01-begin-a1.txt": ["step=begin", "verdict=PASS"],
        "02-preflight-a1.txt": ["verdict=STOP stop=3 x"],
        "02-preflight-a2.txt": ["started=x"],
        "03-stage-a1.txt": ["started=x"]}), steps)
    cases.case("records: the states", [state_of(found[step]) for step in (
        "begin", "preflight", "stage", "reading-0")] == [
        "passed", "failed-twice", "stopped", "not-run"])
    found = attempts_of(records("failures", {
        "06-boot-1.1-a1.txt": ["verdict=FAIL class=image a monitor line"],
        "07-boot-1.2-a1.txt": ["verdict=STOP stop=tool x"],
        "07-boot-1.2-a2.txt": ["verdict=FAIL class=margin x"],
        "08-boot-1.3-a1.txt": ["verdict=FAIL class=other x"]}), steps)
    cases.case("records: an image's failure, a margin after a stop, and "
               "a class of neither", [state_of(found[step]) for step in (
                   "boot-1.1", "boot-1.2", "boot-1.3")] == [
                       "failed", "margin", "stopped"])
    for name, files, want in (
            ("a record of no step", {"05-boot-9.9-a1.txt": []},
             "the record of no step"),
            ("a record at another index", {"03-begin-a1.txt": []},
             "the record of no step"),
            ("an attempt 2 alone", {"04-reading-0-a2.txt": []},
             "not 1, or 1 then 2"),
            ("an attempt after a pass", {
                "01-begin-a1.txt": ["verdict=PASS"],
                "01-begin-a2.txt": []}, "after one that passed"),
            ("an attempt after an image's failure", {
                "06-boot-1.1-a1.txt": ["verdict=FAIL class=image x"],
                "06-boot-1.1-a2.txt": []}, "recorded an image's failure"),
            ("an attempt after a stop of the board", {
                "06-boot-1.1-a1.txt": ["verdict=STOP stop=B4 x"],
                "06-boot-1.1-a2.txt": []}, "stopped the board")):
        cases.refused(f"records: {name}", want, attempts_of,
                      records(name.replace(" ", "-"), files), steps)
    slot = scratch / "card-slot.txt"
    cases.refused("ledger: absent", "no card-slot.txt", read_ledger, slot)
    for name, text, want in (
            ("not a card= line", "card=maybe\n", "not a card= line"),
            ("two spaces", "card=out  step=begin\n", "not a card= line"),
            ("empty", "\n", "no card= line"),
            ("in without its session", "card=in image=anchor x=y\n",
             "without its session"),
            ("a key not a lower-case word", "card=out _x=y\n",
             "not a card= line"),
            ("a key of digits first", "card=out 2x=y\n", "not a card= line")):
        slot.write_text(text, encoding="utf-8")
        cases.refused(f"ledger: {name}", want, read_ledger, slot)
    lines = ["card=out step=begin log_offset=0",
             "card=in session=1 image=a log_offset=100 session_file=/s "
             f"session_sha256={'0' * 64}",
             "card=out session=1 image=a log_offset=200"]
    slot.write_text("".join(f"{line}\n" for line in lines), "utf-8")
    ledger = read_ledger(slot)
    cases.case("ledger: a shell image's session file and its SHA-256",
               ledger[1]["session_sha256"] == "0" * 64 and
               ledger[1]["session_file"] == "/s")
    cases.case("ledger: the card out", slot_state(ledger) == ("out", None))
    cases.case("ledger: the card in", slot_state(ledger[:2]) == ("in", 1))
    cases.case("ledger: a banner inside a card session",
               banner_label("unexplained: a banner at 150", ledger) == "B3")
    cases.case("ledger: a banner outside it",
               banner_label("unexplained: a banner at 250", ledger) == "12")
    cases.case("ledger: a banner while the card is in",
               banner_label("a banner at 150", ledger[:2]) == "B3")
    slot.unlink()
    os.symlink(scratch / "elsewhere", slot)
    cases.refused("ledger: a symbolic link", "not a regular file",
                  read_ledger, slot)
    cases.case("records: a reading's last attempt", key_values(last_attempt(
        "attempt_utc=1\nmemory=8 GiB\nverdict=STOP stop=3 x\n"
        "attempt_utc=2\nmemory=16 GiB\nverdict=PASS\n")) == {
            "attempt_utc": "2", "memory": "16 GiB", "verdict": "PASS"})
    cases.case("records: a reading's one attempt", key_values(last_attempt(
        "attempt_utc=1\nmemory=8 GiB\n"))["memory"] == "8 GiB")


def test_variables(cases):
    now = epoch("2026-11-20T10:00:00Z")
    sitting = "human-authorized:sitting-first"
    cases.problem("word: absent", word_problem(None, sitting),
                  "needs K3_WORD=human-authorized:sitting-first")
    cases.problem("word: its form", word_problem(
        "human-authorised:sitting-first", sitting), "not of its form")
    cases.problem("word: another's", word_problem(
        "human-authorized:sitting-second", sitting),
        "sitting-second, not sitting-first")
    cases.problem("word: another session's", word_problem(
        "human-authorized:session-k3-breach-g1",
        "human-authorized:session-anchor"),
        "session-k3-breach-g1, not session-anchor")
    cases.problem("word", word_problem(sitting, sitting), None)
    cases.problem("word: a sitting's own name", word_problem(
        "human-authorized:sitting-mvp2-a", "human-authorized:sitting-mvp2-a"),
        None)
    cases.problem("word: another sitting's name", word_problem(
        "human-authorized:sitting-mvp2-b", "human-authorized:sitting-mvp2-a"),
        "sitting-mvp2-b, not sitting-mvp2-a")
    usage = argparse.Namespace(
        sitting="mvp2-a", form="second", plan="a:1:be-mvp-a-gcc.img",
        build="/b", gate="/g", cards="/c", usb="/u", source="/s",
        observed=None, sitting_pins="/p", step="begin")
    cases.problem("usage: a sitting's name and form", usage_problem(usage),
                  None)
    for name, change, want in (
            ("a name of another form", {"sitting": "Mvp2_A"},
             "--sitting is the sitting's name"),
            ("no name", {"sitting": None}, "--sitting is the sitting's name"),
            ("no form", {"form": None}, "--form is first or second"),
            ("a form of neither", {"form": "third"},
             "--form is first or second")):
        cases.problem(f"usage: {name}", usage_problem(argparse.Namespace(
            **dict(vars(usage), **change))), want)
    for name, value, after, want in (
            ("absent", None, None, "needs K3_HUMAN_SAID"),
            ("its form", "2026-11-20 10:00:00", None, "not a UTC time"),
            ("a time that is not", "2026-02-30T10:00:00Z", None,
             "not a real time"),
            ("later than now", "2026-11-20T10:01:01Z", None,
             "later than now"),
            ("now and the typing's slack", "2026-11-20T10:01:00Z", None,
             None),
            ("before the step before", "2026-11-20T09:59:59Z", now,
             "before reading-0 ended"),
            ("as the step before ended", "2026-11-20T10:00:00Z", now,
             None)):
        cases.problem(f"said: {name}", said_problem(value, now, after,
                                                    "reading-0"), want)
    today = datetime.date(2026, 11, 20)
    for name, value, want in (("absent", None, "B12"),
                              ("its form", "17-11-2026", "not a date"),
                              ("a date that is not", "2026-02-30",
                               "not a real date"),
                              ("tomorrow", "2026-11-21", "after today"),
                              ("today", "2026-11-20", None)):
        cases.problem(f"rehearsal: {name}", rehearsal_problem(value, today),
                      want)
    cases.case("seconds: the default", seconds_value({}, "X", 120) == 120)
    cases.case("seconds: given", seconds_value({"X": "30"}, "X", 1) == 30)
    for name, value, form, want in (
            ("the card boot's form", "1.5", SECONDS_FORM, "not of its form"),
            ("the card boot's zero", "0", SECONDS_FORM, "not of its form"),
            ("not a number", "abc", None, "not a number"),
            ("out of range", "0", None, "out of range")):
        cases.refused(f"seconds: {name}", want, seconds_value, {"X": value},
                      "X", 1, form)


def test_cards(cases, scratch):
    pins = scratch / "pins.txt"
    pins.write_text(f"# the pins\n\nfirmware a sha256={'1' * 64} bytes=10\n"
                    f"card a sha256={'2' * 64} bytes=20\n", "utf-8")
    pinned = sitting_pins(pins)
    cases.case("pins: read", pinned == {("firmware", "a"): ("1" * 64, 10),
                                        ("card", "a", 20): ("2" * 64, 20)})
    pins.write_text(f"card a sha256={'2' * 64} bytes=20\n"
                    f"card a sha256={'3' * 64} bytes=30\n", "utf-8")
    cases.case("pins: a card line for each size of one image",
               sitting_pins(pins) == {("card", "a", 20): ("2" * 64, 20),
                                      ("card", "a", 30): ("3" * 64, 30)})
    for name, text, want in (
            ("a line", "firmware a sha256=xyz bytes=1\n", "line 1 is not"),
            ("named twice", f"card a sha256={'2' * 64} bytes=2\n" * 2,
             "twice"),
            ("a firmware line twice", f"firmware a sha256={'2' * 64} "
             "bytes=2\nfirmware a sha256=" + "3" * 64 + " bytes=3\n",
             "firmware a twice")):
        pins.write_text(text, "utf-8")
        cases.refused(f"pins: {name}", want, sitting_pins, pins)
    cases.refused("pins: unreadable", "cannot be read", sitting_pins,
                  scratch / "no-pins.txt")
    write = {"image": "a", "sitting": "first", "card_bytes": "20",
             "card_sha256": "2" * 64, "firmware_sha256": "1" * 64,
             "be_image": "be-mvp-a-gcc.img", "be_part": "6",
             "started": "2026-11-20T09:00:00Z",
             "ended": "2026-11-20T09:10:00Z", "verdict": "PASS"}
    read = dict(write, write_record=f"write-a-1.txt sha256={'4' * 64}",
                started="2026-11-20T09:11:00Z",
                ended="2026-11-20T09:20:00Z")
    staged = {"be-mvp-a-gcc.img": "3" * 64, "be-mvp-b-gcc.img": "5" * 64}

    def card(name, want, writes=(write,), reads=(read,), read_image="a",
             keys=pinned, staged_name="be-mvp-a-gcc.img"):
        directory = scratch / "card" / name.replace(" ", "-")
        directory.mkdir(parents=True)
        for kind, image, all_fields in (("write", "a", writes),
                                        ("readback", read_image, reads)):
            for number, fields in enumerate(all_fields, 1):
                write_fields(directory / f"{kind}-{image}-{number}.txt",
                             fields)
        cases.problem(f"card: {name}", card_problem(
            directory, "a", "first", keys, "6", staged, staged_name), want)

    card("the card", None)
    card("the last write record, by its number", None,
         writes=(dict(write, verdict="STOP stop=1 x"), write),
         reads=(dict(read, write_record="write-a-2.txt"),))
    card("no write record", "no write record of a", writes=(), reads=())
    card("the last write record did not pass", "did not pass",
         writes=(write, dict(write, verdict="STOP stop=1 x")))
    card("no read-back", "no read-back of write-a-1.txt", reads=())
    card("another image's read-back", "no read-back of write-a-1.txt",
         read_image="b")
    card("the read-back did not pass", "the read-back did not pass",
         reads=(dict(read, verdict="FAIL"),))
    card("the read-back names another", "names write-a-2.txt, not "
         "write-a-1.txt", reads=(dict(read, write_record="write-a-2.txt"),))
    card("the read-back before the write ended", "started before its "
         "write ended", reads=(dict(read, started="2026-11-20T09:05:00Z"),))
    card("no time", "has no UTC started=",
         reads=(dict(read, started="soon"),))
    card("the image", "is of image b, not a",
         writes=(dict(write, image="b"),))
    card("the sitting", "of sitting second, not first",
         reads=(dict(read, sitting="second"),))
    card("the card's digest", "differ in card_sha256",
         reads=(dict(read, card_sha256="6" * 64),))
    card("the firmware pin", "not the sitting pin's firmware",
         writes=(dict(write, firmware_sha256="6" * 64),),
         reads=(dict(read, firmware_sha256="6" * 64),))
    card("no firmware pin", "no firmware line for a",
         keys={("card", "a", 20): pinned[("card", "a", 20)]})
    card("no card pin", "no card line for a of 20 bytes",
         keys={("firmware", "a"): pinned[("firmware", "a")]})
    card("a card pin of another size alone", "no card line for a of 20",
         keys={("firmware", "a"): pinned[("firmware", "a")],
               ("card", "a", 30): ("2" * 64, 30)})
    card("the card pin", "not the sitting pin's card",
         keys={**pinned, ("card", "a", 20): ("7" * 64, 20)})
    card("the partition", "be_part 7 is not the preflight's",
         writes=(dict(write, be_part="7"),), reads=(dict(read, be_part="7"),))
    card("not staged", "is not staged",
         writes=(dict(write, be_image="be-mvp-c-gcc.img"),),
         reads=(dict(read, be_image="be-mvp-c-gcc.img"),))
    card("not board.json's", "staged_name be-mvp-b-gcc.img",
         staged_name="be-mvp-b-gcc.img")
    directory = scratch / "cards" / "a"
    directory.mkdir(parents=True)
    fields = {"schema": "be-mvp-k3-card-v1", "image": "a",
              "sitting": "first", "card_sha256": "2" * 64,
              "card_bytes": 20, "be_image": "be-mvp-a-gcc.img",
              "be_part": "6"}

    def card_json(name, want, sums=True, **changed):
        data = json.dumps(dict(fields, **changed)).encode()
        (directory / "card.json").write_bytes(data)
        (directory / "SHA256SUMS").write_text(
            f"{hashlib.sha256(data if sums else b'').hexdigest()}  "
            "card.json\n", "utf-8")
        cases.problem(f"card.json: {name}", card_json_problem(
            directory, "a", "first", write), want)

    card_json("the card", None)
    card_json("its schema", "be-mvp-k3-card-v1", schema="v0")
    card_json("another image", "card.json names image b", image="b")
    card_json("another sitting", "card.json names sitting second",
              sitting="second")
    card_json("unlike its SHA256SUMS", "SHA256SUMS", sums=False)
    card_json("another card", "card.json's card_sha256",
              card_sha256="6" * 64)
    (directory / "card.json").unlink()
    cases.problem("card.json: absent", card_json_problem(
        directory, "a", "first", write), "no card.json of a")
    sized = scratch / "cards" / "30" / "a"
    sized.mkdir(parents=True)
    data = json.dumps(dict(fields, card_bytes=30)).encode()
    (sized / "card.json").write_bytes(data)
    (sized / "SHA256SUMS").write_text(
        f"{hashlib.sha256(data).hexdigest()}  card.json\n", "utf-8")
    cases.case("card.json: the card of its size", card_json_path(
        scratch / "cards", "a", 30) == sized and card_json_of(
            scratch / "cards", "a", 30)["card_bytes"] == 30 and card_json_of(
                scratch / "cards", "a", 20) is None and card_json_path(
                    scratch / "cards", "a", 20) == scratch / "cards" / "a")

    # Two cards, of 20 and 30 bytes, each known by its size, in turn: a
    # rewrite closes OLD's session and opens NEW's. The records are of the
    # tool's form (SELF_REWRITE).
    pins2 = {("firmware", image): ("1" * 64, 10) for image in "abc"}
    pins2.update({("card", image, size): (digit * 64, size) for image in
                  "abc" for size, digit in ((20, "2"), (30, "3"))})
    described = {"schema": "be-mvp-k3-card-v1", "image": "c",
                 "sitting": "second", "firmware_sha256": "1" * 64,
                 "be_image": "be-mvp-c-gcc.img", "be_part": 6,
                 "card_sha256": "2" * 64, "card_bytes": 20}
    staged2 = {f"be-mvp-{image}-gcc.img": "3" * 64 for image in "abc"}

    def rewritten(name, records, image, want, stop=None, held=described,
                  pins=pins2, staged=staged2, form="second"):
        directory = scratch / "card2" / name.replace(" ", "-")
        directory.mkdir(parents=True)
        for file, fields in records.items():
            if isinstance(fields, str):
                (directory / file).write_text(fields, "utf-8")
            else:
                write_fields(directory / file, fields)
        found = rewrite_of(directory, image)
        cases.case(f"rewrite: {name}, its stop", (
            found[2] if found else None) == stop or
            stop is not None and found and found[2] and stop in found[2][1])
        if stop is None:
            cases.problem(f"rewrite: {name}", card_problem(
                directory, image, form, pins, "6", staged,
                f"be-mvp-{image}-gcc.img", held), want)

    def of(image, size, **more):
        digit = "2" if size == 20 else "3"
        base = dict(write, image=image, sitting="second",
                    card_bytes=str(size), card_sha256=digit * 64,
                    be_image=f"be-mvp-{image}-gcc.img")
        return dict(base, **more)
    day = {"write-a-1.txt": of("a", 20, ended="2027-01-05T09:10:00Z"),
           "readback-a-1.txt": of("a", 20, started="2027-01-05T09:11:00Z",
                                  write_record="write-a-1.txt"),
           "write-b-1.txt": of("b", 30, ended="2027-01-05T09:20:00Z"),
           "readback-b-1.txt": of("b", 30, started="2027-01-05T09:21:00Z",
                                  write_record="write-b-1.txt")}
    model = key_values(SELF_REWRITE)
    moved = dict(model, image="c", **{"from": "a"}, sitting="second",
                 card_bytes="20", card_sha256="2" * 64,
                 firmware_sha256="1" * 64, be_image="be-mvp-c-gcc.img",
                 be_part="6", started="2027-01-05T10:00:00Z",
                 utc="2027-01-05T10:00:00Z")
    rewritten("both cards, the first rewritten to c",
              dict(day, **{"rewrite-c-2.txt": moved}), "c", None)
    rewritten("both cards, the second still b",
              dict(day, **{"rewrite-c-2.txt": moved}), "b", None,
              held=None)
    rewritten("both cards, a card that holds another image than a",
              dict(day, **{"rewrite-c-2.txt": moved}), "a",
              "the card of 20 bytes holds c since rewrite-c-2.txt, not a",
              held=None)
    rewritten("a rewrite that read nothing, no stop", {
        "rewrite-c-1.txt": dict(moved, from_blocks="unread",
                                card_rewrite="refused")}, "c",
        "the rewrite did not pass")
    rewritten("a rewrite that failed after its writes", {
        "rewrite-c-1.txt": dict(moved, card_rewrite="failed write at "
                                "0x400000")}, "c", "the rewrite did not pass")
    rewritten("a rewrite from the same image", {
        "rewrite-c-1.txt": dict(moved, **{"from": "c"})}, "c",
        "from another image")
    rewritten("a rewrite without its identity", {
        "rewrite-c-1.txt": {key: value for key, value in moved.items()
                            if key != "firmware_sha256"}}, "c",
        "with its card's facts and its identity")
    rewritten("a rewrite of another sitting's form", {
        "rewrite-c-1.txt": moved}, "c", "is of sitting second, not first",
        form="first")
    rewritten("a rewrite without its card.json", {
        "rewrite-c-1.txt": moved}, "c", "no card.json of c", held=None)
    rewritten("a rewrite of another card image than card.json's", {
        "rewrite-c-1.txt": moved}, "c", "not the card image",
        held=dict(described, card_sha256="6" * 64))
    rewritten("a rewrite's identity unlike card.json's", {
        "rewrite-c-1.txt": moved}, "c", "be_part is not card.json's",
        held=dict(described, be_part=7))
    rewritten("a read-back after the rewrite that did not pass", {
        "rewrite-c-1.txt": moved, "readback-c-2.txt": of(
            "c", 20, started="2027-01-05T10:05:00Z", verdict="FAIL",
            write_record="rewrite-c-1.txt")}, "c",
        "the read-back after rewrite-c-1.txt, readback-c-2.txt, did not "
        "pass")
    rewritten("a read-back after the rewrite that passed", {
        "rewrite-c-1.txt": moved, "readback-c-2.txt": of(
            "c", 20, started="2027-01-05T10:05:00Z",
            write_record="rewrite-c-1.txt")}, "c", None)
    rewritten("a rewrite whose card was not OLD's image", {
        "rewrite-c-1.txt": dict(moved, from_blocks="differ first=0x400000",
                                card_rewrite="refused")}, "c", None,
        stop="not a's image after its session")
    rewritten("a whole write after a rewrite", dict(day, **{
        "rewrite-c-2.txt": moved,
        "write-a-2.txt": of("a", 20, started="2027-01-05T10:50:00Z",
                            ended="2027-01-05T11:00:00Z"),
        "readback-a-2.txt": of("a", 20, started="2027-01-05T11:01:00Z",
                               write_record="write-a-2.txt")}), "a", None,
        held=None)
    # The tool's own record, as it wrote it.
    rewritten("the tool's record of a passing rewrite", {
        "rewrite-anchor-1.txt": SELF_REWRITE}, "anchor", None, held={
            key: model[key] for key in REWRITE_IDENTITY + ("card_sha256",)},
        pins={("firmware", "anchor"): (model["firmware_sha256"], 1),
              ("card", "anchor", int(model["card_bytes"])): (
                  model["card_sha256"], int(model["card_bytes"]))},
        staged={model["be_image"]: "3" * 64})
    # A write that began revokes the card's earlier admission, whatever
    # its image and however it ended, or if it never ended; one that wrote
    # nothing does not; a write or rewrite without a UTC started= refused.
    later = "2027-01-05T12:00:00Z"
    for name, record, want in (
            ("a later write of another image that failed", {
                "write-b-2.txt": of("b", 20, started=later,
                                    verdict="FAIL failed_at=0x0")},
             "has been written since write-a-1.txt: write-b-2.txt began"),
            ("a later write that never ended", {
                "write-b-2.txt": {key: value for key, value in of(
                    "b", 20, started=later).items()
                    if key not in ("ended", "verdict")}},
             "write-b-2.txt began at 2027-01-05T12:00:00Z"),
            ("a later rewrite that failed after its writes", {
                "rewrite-b-2.txt": dict(moved, image="b", started=later,
                                        card_rewrite="failed write at 0x0")},
             "rewrite-b-2.txt began"),
            ("a later rewrite that wrote nothing", {
                "rewrite-b-2.txt": dict(moved, image="b", started=later,
                                        card_rewrite="refused",
                                        from_blocks="unread")}, None),
            ("a later write of a card of another size", {
                "write-c-1.txt": of("c", 30, started=later)}, None),
            ("a write of another image before the admitting read-back", {
                "write-b-2.txt": of("b", 20,
                                    started="2027-01-05T09:10:30Z")},
             "the card of 20 bytes holds b since write-b-2.txt, not a"),
            ("a later read-back of another image", {
                "readback-b-2.txt": of("b", 20, started=later,
                                       write_record="write-b-1.txt")},
             "the card of 20 bytes holds b since readback-b-2.txt, not a"),
            ("a read-back of another image before the admitting one", {
                "readback-b-2.txt": of("b", 20,
                                       started="2027-01-05T09:10:30Z",
                                       write_record="write-b-1.txt")},
             None),
            ("a write without a UTC started=", {
                "write-c-1.txt": of("c", 30, started="soon")},
             "card/write-c-1.txt has no UTC started=")):
        rewritten(f"revoked: {name}", dict(day, **record), "a", want,
                  held=None)
    # A card that differs from its image, in any record, whichever image
    # goes in next: each region= line read, and from_blocks=.
    differ = scratch / "card-differs"
    for name, file, text, want in (
            ("none", "readback-b-1.txt", "region=mbr equal\n", None),
            ("a read-back's second region", "readback-b-1.txt",
             "region=mbr equal\nregion=fit differ first=0x10\n",
             "card/readback-b-1.txt: region=fit differ first=0x10"),
            ("a rewrite's region", "rewrite-c-1.txt",
             "from_blocks=equal\nregion=env differ first=0x0\n",
             "card/rewrite-c-1.txt: region=env differ"),
            ("a rewrite's changed blocks", "rewrite-c-1.txt",
             "from_blocks=differ first=0x400000\ncard_rewrite=refused\n",
             "card/rewrite-c-1.txt: from_blocks=differ"),
            ("a write's line, not read", "write-c-1.txt",
             "region=fit differ first=0x10\n", None)):
        shutil.rmtree(differ, ignore_errors=True)
        differ.mkdir()
        (differ / file).write_text(text, "utf-8")
        found = card_differs(differ)
        cases.case(f"card differs: {name}", found is None if want is None
                   else found[0] == "B3" and want in found[1])
    # A session's closing evidence: of the card that its card-in admitted,
    # after its card-out, the last read-back that names the admitted record
    # or rewrite from the image, of the card's size and SHA-256.
    admitted = {"admitted": "write-a-1.txt", "card_bytes": "20",
                "card_sha256": "2" * 64}
    said, closed = "2027-01-05T10:00:00Z", scratch / "closing"
    back = {"image": "a", "card_bytes": "20", "card_sha256": "2" * 64,
            "write_record": f"write-a-1.txt sha256={'4' * 64}",
            "started": "2027-01-05T10:05:00Z", "verdict": "PASS"}
    rewrite = {"image": "c", "from": "a", "card_bytes": "20",
               "from_sha256": "2" * 64, "started": "2027-01-05T10:05:00Z",
               "card_rewrite": "passed"}
    for name, records, want in (
            ("none", {}, ("unread", None)),
            ("a read-back before the card-out", {"readback-a-2.txt": dict(
                back, started="2027-01-05T09:55:00Z")}, ("unread", None)),
            ("a read-back that passed", {"readback-a-2.txt": back},
             ("equal", "readback-a-2.txt")),
            ("a read-back of another record", {"readback-a-2.txt": dict(
                back, write_record="write-a-2.txt")}, ("unread", None)),
            ("a read-back of a card of another size", {
                "readback-a-2.txt": dict(back, card_bytes="30")},
             ("unread", None)),
            ("a read-back of another card image", {
                "readback-a-2.txt": dict(back, card_sha256="6" * 64)},
             ("unread", None)),
            ("a read-back that found a region different", {
                "readback-a-2.txt": dict(back, **{
                    "verdict": "FAIL first_difference=0x10 region=fit",
                    "region": "fit differ first=0x10"})},
             ("different", "readback-a-2.txt")),
            ("a read-back that failed to read", {"readback-a-2.txt": dict(
                back, verdict="FAIL failed_at=0x0")},
             ("unread", "readback-a-2.txt")),
            ("a rewrite from the image that passed", {
                "rewrite-c-1.txt": rewrite}, ("equal", "rewrite-c-1.txt")),
            ("a rewrite from the image, its blocks not the image's", {
                "rewrite-c-1.txt": dict(rewrite, card_rewrite="refused",
                                        from_blocks="differ first=0x0")},
             ("different", "rewrite-c-1.txt")),
            ("a rewrite from another card image", {
                "rewrite-c-1.txt": dict(rewrite, from_sha256="6" * 64)},
             ("unread", None)),
            ("a rewrite that names another image", {
                "rewrite-c-1.txt": dict(rewrite, **{"from": "b"})},
             ("unread", None)),
            ("the last of them", {"rewrite-c-1.txt": rewrite,
                                  "readback-a-2.txt": dict(back, **{
                                      "started": "2027-01-05T10:09:00Z",
                                      "verdict": "FAIL x",
                                      "region": "env differ first=0x0"})},
             ("different", "readback-a-2.txt"))):
        shutil.rmtree(closed, ignore_errors=True)
        closed.mkdir()
        for file, fields in records.items():
            write_fields(closed / file, fields)
        cases.case(f"closing: {name}",
                   closing(closed, "a", admitted, said) == want)


def test_bus(cases, scratch):
    def bus(name, entries):
        root = scratch / "usb" / name
        root.mkdir(parents=True)
        for entry, attributes in entries.items():
            (root / entry).mkdir()
            for key, value in attributes.items():
                if value is None:
                    (root / entry / key).mkdir()
                else:
                    (root / entry / key).write_text(f"{value}\n", "ascii")
        return root

    hub = {"1-1": {"idVendor": "1d6b", "idProduct": "0002"},
           "1-1:1.0": {"bInterfaceClass": "09", "bInterfaceSubClass": "00",
                       "bInterfaceProtocol": "00"}}
    fastboot = {"bInterfaceClass": "ff", "bInterfaceSubClass": "42",
                "bInterfaceProtocol": "03"}
    rom = dict(hub, **{"1-2": {"idVendor": "361c", "idProduct": "1001"},
                       "1-2:1.0": fastboot})
    other = dict(hub, **{"1-3": {"idVendor": "18d1", "idProduct": "4ee0"},
                         "1-3:1.0": fastboot})
    cases.case("bus: clean", bus_stop(bus("clean", hub), "boot") == (
        None, "usb=clean devices=1 interfaces=1"))
    cases.case("bus: the ROM's own interface is the ROM's",
               bus_scan(bus("rom", rom)) == (2, 2, 1, 0))
    for name, entries, place, label, text in (
            ("the ROM at a boot", rom, "boot", "B4", "the ROM did not take"),
            ("the ROM at card-in", rom, "card-in", "j", "stop (j)"),
            ("fastboot at a boot", other, "boot", "B3", "U-Boot entered"),
            ("fastboot at a reading", other, "reading", "j", "stop (j)"),
            ("an unreadable attribute", dict(hub, **{"1-4": {
                "idVendor": None}}), "card-in", "tool", "cannot be read"),
            ("an attribute missing", dict(hub, **{"1-5": {
                "idVendor": "1234"}}), "boot", "tool", "cannot be read")):
        directory = bus(name.replace(" ", "-"), entries)
        stop, line = bus_stop(directory, place)
        cases.case(f"bus: {name}", stop is not None and stop[0] == label and
                   text in stop[1] and "361c" not in line + stop[1] and
                   "18d1" not in line + stop[1])
    cases.case("bus: an entry gone", bus_stop(bus("gone", dict(
        hub, **{"1-6:1.0": {}})), "reading")[0] is None)
    cases.case("bus: no bus", bus_stop(scratch / "usb" / "none",
                                       "reading")[0][0] == "tool")


def test_verdicts(cases, scratch):
    none = "no commit record after the monitor's last line"

    def result(board, absent=()):
        return {"card": {"stops": ["B6"], "board": board,
                         "absent": list(absent)}}
    for name, code, given, label, ended, want in (
            ("passed", 0, None, None, True, None),
            ("could not judge", 2, None, None, True, "tool"),
            ("result.json unreadable", 1, None, "tool", True, "board"),
            ("no card.board (an earlier form)", 1, {"card": {}}, "B6", True,
             "board"),
            ("no card.absent (an earlier form)", 1, {"card": {"board": []}},
             "B6", True, "board"),
            ("a finding of the chain", 1, result(["no U-Boot banner"]),
             "B6", True, "board"),
            ("a boundary refusal in a scenario's image", 1, result([
                "hart 1 (confined): the printed menvcfg has CBIE set"]),
             "B6", True, "board"),
            ("findings of the monitor's lines alone", 1, result([]), "B6",
             True, "image"),
            ("no records after a run that ended", 1,
             result([none], [none]), "B6", True, "board"),
            ("no records after a run that never ended", 1,
             result([none], [none]), "B6", False, "image"),
            ("a run that never ended, and a banner fact", 1,
             result([none, "the banner's harts are not observed's"],
                    [none]), "B6", False, "board")):
        cases.case(f"form: {name}",
                   form_class(code, given, label, ended) == want)
    # The judges' last lines as each writes them (tests/check-restart.py
    # judge and tests/check-remap.py judge --capture-only, on a capture
    # alone): the first two each's on its retained QEMU run.
    restart, remap = "BE_MVP_RESTART:", "BE_MVP_REMAP:"
    for name, line, code, want in (
            ("restart's pass", f"{restart} PASS findings=0 witness=capture "
             "margin=none", 0, "pass"),
            ("remap's pass", f"{remap} PASS found=- declared=- "
             "witness=capture", 0, "pass"),
            ("one finding, a margin", f"{restart} MARGIN findings=1 "
             "witness=capture margin=1", 1, "margin"),
            ("two findings, both margins, no lines of them",
             f"{restart} MARGIN findings=2 witness=capture margin=2", 1,
             "image"),
            ("a margin and another finding", f"{restart} FAIL findings=2 "
             "witness=capture margin=1", 1, "image"),
            ("restart's failure", f"{restart} FAIL findings=1 "
             "witness=capture margin=none", 1, "image"),
            ("remap's failure", f"{remap} FAIL found=w1 declared=- "
             "witness=capture", 1, "image"),
            ("remap's error", f"{remap} FAIL Refused: no end line "
             "witness=capture", 1, "image"),
            ("remap's alternatives", f"{remap} FAIL alternatives held=0 of "
             "2 witness=capture", 1, "image"),
            ("a line of the oracle's judgement", f"{restart} PASS "
             "findings=0", 0, None),
            ("restart's line without its margin", f"{restart} PASS "
             "findings=0 witness=capture", 0, None),
            ("remap's line with a margin", f"{remap} PASS found=- "
             "declared=- witness=capture margin=none", 0, None),
            ("a pass with a margin", f"{restart} PASS findings=0 "
             "witness=capture margin=1", 0, None),
            ("a pass that exits 1", f"{restart} PASS findings=0 "
             "witness=capture margin=none", 1, None),
            ("a failure that exits 0", f"{remap} FAIL found=w1 "
             "declared=- witness=capture", 0, None),
            ("a failure that exits 2", f"{remap} FAIL found=w1 "
             "declared=- witness=capture", 2, None),
            ("a usage error", "usage: check-restart.py ...", 2, None),
            ("an input that the judge cannot read: exit 2, no verdict line",
             "", 2, None),
            ("another judge's line", "BE_MVP_RESULT: PASS", 0, None)):
        cases.case(f"judge: {name}", judge_class(line, code) == want)
    # One restart that G0 asked for, measured twice: restart's judge's
    # record of restart's capture with that restart's service just above
    # half its window, its later stamps moved with it; then the same record
    # with one thing changed.
    slow = "\n".join((
        "path domain=1 run=2 decision=5069163 handoff=273058 clear=1490238 "
        "copy=922830 hash=622113 entry=10584 report=878 path=8388864 "
        "window=16777216",
        "path domain=1 run=3 decision=30147 handoff=262833 clear=1481727 "
        "copy=936797 hash=630050 entry=1777 report=80 path=3343411 "
        "window=16777216",
        "call fid=notify domain=1 run=4 seq=1 path=789616 service=712758 "
        "window=16777216",
        "call fid=pause domain=0 run=1 seq=1 path=532046 service=385822 "
        "window=16777216",
        "call fid=restart domain=0 run=1 seq=9 path=8683859 service=8388864 "
        "window=16777216",
        "call fid=resume domain=0 run=1 seq=6 path=539437 service=526562 "
        "window=16777216",
        "notice domain=0 run=1 from=1 from_run=6 bits=0x8000000000000000 "
        "service=255592 budget=4294967296",
        "finding path: VS domain 1's restart into run 2, 8388864 ticks, above "
        "half its window (16777216 ticks)",
        "finding path: G0 run 1 request 9 (restart), 8683859 ticks, above "
        "half its window (16777216 ticks)",
        f"{restart} MARGIN findings=2 witness=capture margin=2", ""))
    into, request = "restart into run 2, 8388864 ticks", \
        "G0 run 1 request 9 (restart), 8683859 ticks"
    resume = ("finding path: G0 run 1 request 6 (resume), 8500000 ticks, "
              "above half its window (16777216 ticks)")
    last = f"{restart} MARGIN findings=2 witness=capture margin=2"
    for name, record, want in (
            ("one restart, measured twice", slow, "margin"),
            ("one restart, its service not its request line's",
             slow.replace(into, "restart into run 2, 8388865 ticks"),
             "image"),
            ("one restart, its path not its request line's",
             slow.replace(request, "G0 run 1 request 9 (restart), 8683860 "
                          "ticks"), "image"),
            ("one restart, another request than its line's",
             slow.replace(request, "G0 run 1 request 8 (restart), 8683859 "
                          "ticks"), "image"),
            ("one restart, another requester than its line's",
             slow.replace(request, "G1 run 1 request 9 (restart), 8683859 "
                          "ticks"), "image"),
            ("one restart, another run than its line's",
             slow.replace(request, "G0 run 2 request 9 (restart), 8683859 "
                          "ticks"), "image"),
            ("one restart, its request's window not its line's",
             slow.replace("8683859 ticks, above half its window (16777216",
                          "8683859 ticks, above half its window (16777218"),
             "image"),
            ("one restart, its line's window not its findings'",
             slow.replace("service=8388864 window=16777216",
                          "service=8388864 window=16777218"), "image"),
            ("one restart, no line of its request",
             slow.replace("call fid=restart ", "call fid=restarted "),
             "image"),
            ("two slow requests",
             slow.replace(f"finding path: VS domain 1's {into}, above half "
                          "its window (16777216 ticks)", resume), "image"),
            ("two slow restarts",
             slow.replace(f"finding path: {request}, above half its window "
                          "(16777216 ticks)", "finding path: VS domain 1's "
                          "restart into run 3, 8388864 ticks, above half its "
                          "window (16777216 ticks)"), "image"),
            ("a slow restart beside another slow request",
             slow.replace(f"finding path: {request}, above half its window "
                          "(16777216 ticks)", resume), "image"),
            ("one restart, measured twice, and a third finding",
             slow.replace(last, f"{resume}\n{restart} MARGIN findings=3 "
                          "witness=capture margin=3"), "image"),
            ("one restart's two findings, with margin=1",
             slow.replace(last, f"{restart} MARGIN findings=2 "
                          "witness=capture margin=1"), "image"),
            # Records that the judge cannot write.
            ("three findings, the last line's findings=2",
             slow.replace(last, f"{resume}\n{last}"), "image"),
            ("one restart's two findings, the last line's findings=3",
             slow.replace(last, f"{restart} MARGIN findings=3 "
                          "witness=capture margin=3"), "image"),
            ("one restart's two findings, the last line a FAIL",
             slow.replace(last, f"{restart} FAIL findings=2 "
                          "witness=capture margin=2"), "image"),
            ("one finding, the last line's margin=2",
             f"finding path: VS domain 1's {into}, above half its window "
             f"(16777216 ticks)\n{restart} MARGIN findings=1 "
             "witness=capture margin=2\n", "image")):
        cases.case(f"judge: {name}", judge_class(record, 1) == want)
    # The judge after the form: its tool stop, the boot's where the form
    # found no failure; after the form's failure, said alone.
    mute, image = ("tool", "the scenario's judge gave no verdict"), (
        "image", "a monitor line")
    for name, failure, verdict, want in (
            ("a pass", None, None, (None, None, None)),
            ("a judge's failure", None, ("margin", "m"),
             (None, ("margin", "m"), None)),
            ("no verdict, the form passing: a tool stop", None, mute,
             (mute, None, None)),
            ("a judge's failure after the form's", image, ("image", "j"),
             (None, image, None))):
        cases.case(f"judge after the form: {name}",
                   judged_after(failure, verdict) == want)
    got = judged_after(image, mute)
    cases.case("judge after the form: no verdict after the form's failure, "
               "which stands, said in a NOTE", got[:2] == (None, image) and
               got[2] is not None and mute[1] in got[2])
    unread = scratch / "judge"
    unread.mkdir()
    (unread / "list.json").write_text("[]\n", encoding="utf-8")
    bare = Sitting.__new__(Sitting)
    for name, path in (("absent", unread / "none.json"),
                       ("not an object", unread / "list.json")):
        judged, verdict = bare.judge(None, unread, path, unread / "capture")
        cases.case(f"judge: an expectation {name}, a tool stop, not no "
                   "judge", judged == "unread" and verdict is not None and
                   verdict[0] == "tool")
    sessions = parse_plan("a:3:be-mvp-a-gcc.img restart:3+2:be-mvp-r-gcc.img "
                          "b:1:be-mvp-b-gcc.img c:2:be-mvp-c-gcc.img")
    states = dict.fromkeys(plan_steps(sessions), "passed")
    states.update({"boot-1.2": "failed", "boot-2.1": "margin",
                   "boot-2.5": "not-run", "boot-3.1": "board-stop",
                   "card-out-3": "not-run", "reading-3": "not-run",
                   "card-in-4": "not-run", "boot-4.1": "not-run",
                   "boot-4.2": "not-run", "card-out-4": "not-run",
                   "reading-4": "not-run"})
    cards = {1: "unread", 2: "equal", 3: "unread"}
    cases.case("end: each image's line", image_lines(
        sessions, states, cards) == [
        "a FAIL boots=3 passed=2 failed=1 margin=0 stopped=0 card=unread",
        "restart PASS boots=4 passed=3 failed=0 margin=1 stopped=0 "
        "card=equal",
        "b NOT-RUN boots=1 passed=0 failed=0 margin=0 stopped=1 "
        "card=unread",
        "c NOT-RUN boots=0 passed=0 failed=0 margin=0 stopped=0 card=none"])
    cases.case("end: a pass only with its card read back equal: PENDING "
               "before, NOT-RUN where it differs", [image_lines(
                   sessions, states, {**cards, 2: card})[1] for card
                   in ("unread", "different")] == [
        "restart PENDING boots=4 passed=3 failed=0 margin=1 stopped=0 "
        "card=unread",
        "restart NOT-RUN boots=4 passed=3 failed=0 margin=1 stopped=0 "
        "card=different"])
    states.update({"boot-2.2": "margin", "boot-2.3": "margin",
                   "boot-2.5": "margin"})
    cases.case("end: five boots without three passes, an image's failure",
               image_lines(sessions, states, cards)[1] ==
               "restart FAIL boots=5 passed=1 failed=0 margin=4 stopped=0 "
               "card=equal")
    given = lambda stops: {"card": {"stops": stops}}
    cases.case("form: a B11 alone", form_stop(given(["B11"]), "first") ==
               ("B11", "B11"))
    cases.case("form: B3 with B11, the first of the list", form_stop(given(
        ["B3", "B11"]), "second") == ("B3", "B3,B11"))
    cases.case("form: an earliest stage's B5 before B2, the first of the "
               "list", form_stop(given(["B5", "B2"]), "first") ==
               ("B5", "B5,B2"))
    cases.case("form: an empty list, the sitting's", [form_stop(
        given([]), name) for name in SITTINGS] == [("B5", "none"),
                                                   ("B6", "none")])
    cases.case("form: a stop of another form, or no list, a tool stop", [
        form_stop(value, "first")[0] for value in (
            given(["B3", "stop 4"]), given("B3"), {"card": None}, None)] ==
        ["tool"] * 4)
    cases.case("form: the finding of its stop", form_finding(
        "finding: a\nfinding: b (stop B4)\nlast", "B4") == "b (stop B4)" and
        form_finding("finding: a\nlast", "B5") == "a" and
        form_finding("x\nlast", "B5") == "last")
    # What a stop's text or a failure's names: the first finding that made
    # it one, never one passed over (the two of a run that never ended,
    # whose harts printed nothing, or printed their lines).
    nobody = "committed harts [], declared [0, 1, 2]"
    silent = "hart 1 (confined): the capture has no BE_MVP:09 HART_READY"
    walk, pmic = ("the sequence stops before 'BE_MVP:13 RUN_COMPLETE'",
                  "the power chip's register 0xab holds 0x1 (stop B11)")

    def found(*findings):
        return "".join(f"finding: {finding}\n" for finding in findings) + \
            "BE_MVP_RESULT: FAIL terminal=none\n"

    def lists(board, absent):
        return {"card": {"board": board, "absent": absent}}
    for name, text, label, result, ended, want in (
            ("harts silent, a run that never ended", found(
                none, silent, nobody, walk), "B6", lists(
                    [none, silent, nobody], [none, nobody]), False, silent),
            ("harts silent, a run that ended", found(
                none, silent, nobody, walk), "B6", lists(
                    [none, silent, nobody], [none, nobody]), True, none),
            ("no record, an image's failure", found(none, nobody, walk),
             "B6", lists([none, nobody], [none, nobody]), False, walk),
            ("a finding before the board's", found(
                "no marker line", silent), "B5", lists([silent], []), True,
             silent),
            ("another stop's finding first", found(pmic, silent), "B6",
             lists([pmic, silent], []), True, silent),
            ("that stop's", found(pmic, silent), "B11",
             lists([pmic, silent], []), True, pmic)):
        cases.case(f"form: the finding named, {name}", form_finding(
            text, label, result, ended) == want)
    stand_in = scratch / "check-capture.py"
    stand_in.write_text("print('usage: x [--mode {direct,kexec,uboot}]')\n",
                        encoding="utf-8")
    cases.case("form: the card mode, present in the tree's checker, absent "
               "from a checker without it", form_present(CHECK_CAPTURE) and
               not form_present(stand_in))
    stops = [("B4", "bus"), ("B3", "boot"), ("B5", "form"), ("12", "audit"),
             ("1", "console")]
    for number in range(5):
        given = [None] * number + stops[number:]
        cases.case(f"boot: stop {number + 1} of 5 in its order",
                   boot_stop(*given) == stops[number])
    cases.case("boot: none", boot_stop(None, None, None, None, None) is None)
    verdict = ("BE_MVP_PREFLIGHT: STOP hart0_dt=h:yes region_check={} "
               "partition={} env_k3={} k3ctl_client=matches-pin")
    cases.case("preflight: its stops", [preflight_stop(1, verdict.format(
        *facts)) for facts in (("STOP", "6:ext4:no", "PASS"),
                               ("PASS", "6:ext4:yes", "PASS"),
                               ("PASS", "6:ext4:no", "STOP"),
                               ("PASS", "6:ext4:no", "PASS"))] + [
        preflight_stop(2, "")] == ["7", "3", "3", "8", "tool"])
    cases.case("a tool's stop", tool_stop("x\nBE_MVP_K3_CONSOLE: STOP "
                                          "stop=1 a b\n", None) == (
        "1", "a b") and tool_stop("x\n", ("2", "y")) == ("2", "y"))
    cases.case("a tool's last stop text", last_stop_text(
        "a\nBE_MVP_K3_STAGE: STOP the board is unreachable\n") ==
        "the board is unreachable" and last_stop_text("") == "no output")
    cases.case("the loader's lines", load_lines(
        "[  1.0] Autoboot in 3\r\nnoise\r\nmd5 for 1 ==> 2\r\n"
        "Starting kernel ...\r\nmd5 for after\r\n") ==
        "Autoboot in 3\nmd5 for 1 ==> 2\nStarting kernel ...\n")
    cases.case("flag: by the boot's outcome", [reset_flag(outcome) for
                                                outcome in (
        "timeout", "no-banners", "prompt", "end", None)] == [
        "--hang", "--card-hang", None, None, None])
    steps = scratch / "flags"
    steps.mkdir()

    def boots(*attempts):
        """attempts_of()'s records of (STEP, OUTCOME or None) in order."""
        found = {}
        for step, outcome in attempts:
            path = steps / f"{step}-a{len(found.get(step, [])) + 1}.txt"
            write_fields(path, {"step": step, **(
                {"outcome": outcome} if outcome else {}),
                "verdict": "STOP stop=1 x"})
            found.setdefault(step, []).append((0, path, ""))
        return found
    for name, attempts, boot, want in (
            ("the last boot's", [("boot-1.1", "end"), ("boot-1.2",
                                                       "no-banners")], 9,
             "--card-hang"),
            ("up to a boot", [("boot-1.1", "end"), ("boot-1.2", "timeout")],
             1, None),
            ("an attempt that reached no board", [
                ("boot-1.1", "end"), ("boot-1.2", "timeout"),
                ("boot-1.2", None)], 9, "--hang"),
            ("another session's", [("boot-2.1", "timeout")], 9, None),
            ("no boot", [], 9, None)):
        cases.case(f"flag: {name}",
                   last_flag(boots(*attempts), 1, boot) == want)
        shutil.rmtree(steps)
        steps.mkdir()
    refused = ("1", f"k3-console.sh reset stopped (exit 1): {REFUSED_RESET} "
               "(no idle prompt); no reset was made")
    for name, stop, flag, words in (
            ("the console's refusal after --card-hang", refused,
             "--card-hang", "shown no U-Boot banner"),
            ("the console's refusal after --hang", refused, "--hang",
             "never ended"),
            ("no flag", refused, None, None),
            ("another stop 1", ("1", "no SPL and U-Boot banner within 2 s "
                                "of the reset"), "--card-hang", None),
            ("another stop", ("B3", refused[1]), "--hang", None)):
        got = flagged(stop, flag)
        cases.case(f"flag: the words, {name}", got == stop if words is None
                   else got[0] == stop[0] and got[1].startswith(stop[1]) and
                   got[1].endswith(f"{words}, and the console's own "
                                   "condition still refused the reset: the "
                                   "sitting stops here and returns to the "
                                   "responsible human, who is present"))
    # A close-out's reset refused after a boot that showed nothing but the
    # boot ROM's lines: the stop says what follows.
    rom = flagged(refused, "--card-hang", True)[1]
    cases.case("flag: the words after a boot of the boot ROM's lines alone",
               rom.startswith(flagged(refused, "--card-hang")[1]) and
               rom.endswith("presses the board's own reset button, the "
                            "board starts its own Linux, and a new sitting "
                            "begins") and
               flagged(("B4", refused[1]), "--card-hang", True)[1] ==
               refused[1])
    root = scratch / "rom-only"
    for name, banner, want in (("the ROM's lines alone", "", True),
                               ("an SPL banner", "U-Boot SPL 2022.10 (x)",
                                False),
                               ("a run.txt without its banner line", None,
                                False)):
        shutil.rmtree(root, ignore_errors=True)
        (root / "boots" / "boot-1.1-a1").mkdir(parents=True)
        write_fields(root / "boots" / "boot-1.1-a1" / "run.txt",
                     dict({"outcome": "no-banners"}, **(
                         {} if banner is None else {"spl_banner": banner})))
        record = root / "01-boot-1.1-a1.txt"
        write_fields(record, {"step": "boot-1.1", "outcome": "no-banners",
                              "verdict": "STOP stop=B4 x"})
        cases.case(f"flag: a boot of {name}", rom_only(
            root, {"boot-1.1": [(1, record, "")]}, 1) is want)


def test_files(cases, scratch):
    path = scratch / "made.txt"
    create(path, "x")
    cases.case("files: created 0600",
               stat.S_IMODE(os.lstat(path).st_mode) == 0o600)
    try:
        create(path, "y")
        cases.case("files: created twice", False)
    except FileExistsError:
        cases.case("files: created once", path.read_text() == "x")
    link = scratch / "made-link.txt"
    os.symlink(scratch / "made-target.txt", link)
    try:
        create(link, "y")
        cases.case("files: through a link", False)
    except FileExistsError:
        cases.case("files: never through a link",
                   not os.path.lexists(scratch / "made-target.txt"))
    cases.refused("files: appended through a link", "not a regular file",
                  append, link, "y")
    append(path, "z")
    cases.case("files: appended", path.read_text() == "xz")
    uid = os.getuid()

    def info(mode, owner=uid):
        return os.stat_result((mode, 0, 0, 1, owner, 0, 0, 0, 0, 0))

    cases.problem("run root: 0700", private_problem(
        info(stat.S_IFDIR | 0o700), uid), None)
    for name, mode, owner, want in (
            ("0750", stat.S_IFDIR | 0o750, uid, "0750, not 0700"),
            ("a link", stat.S_IFLNK | 0o777, uid, "symbolic link"),
            ("a file", stat.S_IFREG | 0o700, uid, "not a directory"),
            ("another's", stat.S_IFDIR | 0o700, uid + 1,
             "not this account's")):
        cases.problem(f"run root: {name}", private_problem(
            info(mode, owner), uid), want)


class World:
    """A synthetic gate, build, sitting pins, and source repository, for
    begin's and the later steps' rules on their inputs."""

    def __init__(self, scratch):
        self.top = scratch / "world"
        self.build = self.top / "build"
        self.gate = self.build / "k3" / "gate"
        self.board_path = self.gate / "images" / "a" / "board.json"
        self.pins = self.top / "pins.txt"
        self.log = self.top / "serial.log"
        self.source = self.top / "source"
        names = {"board_image": "img/a.img",
                 "expectation": "gen/expect/a.json", "tree": "tree/a.dtb",
                 "root": "root/a.dts", "check": "check/a.txt",
                 "firmware": "fw/fw.bin", "elf": "fw/fw.elf"}
        self.paths = {key: self.build / name for key, name in names.items()}
        for key, path in self.paths.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(f"{key} of a\n".encode())
        self.expect({"schema": "be-mvp-expect-v1", "scenario": "two-guests",
                     "terminal_regex": "BE_MVP:14 "})
        self.log.write_text("", "utf-8")
        self.commits = self.repository()
        self.board = {
            "schema": "be-mvp-k3-board-v1", "image": "a", "sitting": "first",
            "toolchain": "gcc", "boundary": "off",
            "staged_name": "be-mvp-a-gcc.img", "digest": None,
            "harts": [{"hartid": 0, "role": "control"}]}
        for key in ("board_image", "expectation", "tree", "root", "check"):
            self.board[key] = self.entry(key)
        self.board["firmware"] = dict(self.entry("firmware"), bytes=len(
            self.paths["firmware"].read_bytes()), elf=self.entry("elf"))
        self.edit()
        self.pin()

    def entry(self, key):
        path = self.paths[key]
        return {"file": path.relative_to(self.build).as_posix(),
                "sha256": file_sha(path)}

    def expect(self, data):
        self.paths["expectation"].write_text(json.dumps(data), "utf-8")
        if hasattr(self, "board"):
            self.edit(expectation=self.entry("expectation"))

    def pin(self, text=None):
        self.pins.write_text(text if text is not None else (
            f"firmware a sha256={file_sha(self.paths['firmware'])} "
            f"bytes={self.board['firmware']['bytes']}\n"
            f"card a sha256={'2' * 64} bytes=20\n"), "utf-8")

    def edit(self, **changes):
        """board.json with CHANGES (None removes a key), and the gate's
        record sealed over it."""
        board = dict(self.board, **changes)
        board = {key: value for key, value in board.items()
                 if value is not None or key == "digest"}
        self.board_path.parent.mkdir(parents=True, exist_ok=True)
        self.board_path.write_text(json.dumps(board), "utf-8")
        self.seal()

    def seal(self, commit=None, steps=("k3-gate-published", "k3-gate-board"),
             tree="clean", last=None, verdict="PASS"):
        """The gate's record, as k3-frame.py record writes it."""
        record = self.gate / "record"
        record.mkdir(parents=True, exist_ok=True)
        images = sorted(path for path in (self.gate / "images").rglob("*")
                        if path.is_file())
        listed = "".join(f"{file_sha(path)}  "
                         f"{path.relative_to(self.gate.parent.parent)}\n"
                         for path in images)
        lines = ["schema=be-mvp-k3-gate-v1",
                 f"source_commit={commit or self.commits['a']}",
                 f"source_tree={tree}", "steps=" + ",".join(steps)] + [
                     f"step_{step}=BE_MVP_K3_GATE[{step}]: {verdict}"
                     for step in steps] + [
                         f"images={len(images)}",
                         last or f"BE_MVP_K3_GATE: PASS steps={len(steps)} "
                         f"images={len(images)}"]
        (record / "gate.txt").write_text("\n".join(lines) + "\n", "utf-8")
        (record / "images.sha256").write_text(listed, "utf-8")
        (record / "MANIFEST.sha256").write_text("".join(
            f"{file_sha(record / name)}  {name}\n"
            for name in ("gate.txt", "images.sha256")), "utf-8")

    def git(self, *args):
        environment = {
            "PATH": "/usr/bin", "LC_ALL": "C", "HOME": str(self.top),
            "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null",
            "GIT_AUTHOR_NAME": "self-test", "GIT_COMMITTER_NAME": "self-test",
            "GIT_AUTHOR_EMAIL": "self-test@invalid",
            "GIT_COMMITTER_EMAIL": "self-test@invalid"}
        return subprocess.run([GIT, "-C", str(self.source), *args],
                              env=environment, check=True,
                              capture_output=True, text=True).stdout.strip()

    def repository(self):
        """Commits a (the gate's), b on main (the sitting pins, the
        observed facts, planning/, mvp/results/), and c on a branch of
        its own from a (mvp/tools/)."""
        self.source.mkdir(parents=True)
        self.git("init", "-q", "-b", "main")
        commits = {}
        for name, files, branch in (
                ("a", ("mvp/tools/x.py",), None),
                ("b", ("mvp/k3/sitting-pins.txt", "mvp/k3/observed.json",
                       "planning/a.md", "mvp/results/r/x.txt"), None),
                ("c", ("mvp/tools/x.py",), "side")):
            if branch:
                self.git("checkout", "-q", "-b", branch, commits["a"])
            for file in files:
                path = self.source / file
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(f"{name}\n", "utf-8")
            self.git("add", "-A")
            self.git("commit", "-q", "-m", name)
            commits[name] = self.git("rev-parse", "HEAD")
        self.git("checkout", "-q", "main")
        return commits

    def sitting(self, environment=None, **arguments):
        given = {"sitting": "first", "form": "first", "last": False,
                 "plan": "a:3:be-mvp-a-gcc.img",
                 "build": str(self.build), "gate": str(self.gate),
                 "cards": str(self.top / "cards"),
                 "usb": str(self.top / "usb"), "source": str(self.source),
                 "observed": None, "sitting_pins": str(self.pins),
                 "step": "begin"}
        given.update(arguments)
        return Sitting(argparse.Namespace(**given), environment or {
            "K3_RUN_ROOT": str(self.top / "run"),
            "K3_SERIAL_LOG": str(self.log)})


def test_typing(cases, scratch):
    """A shell image's session file and its typist: the plan's form of
    it, the expectation's hold on it, the typist's stops, and the stop of
    its process group."""
    base = ["--sitting", "a", "--form", "second", "--plan", "x", "--build",
            "/b", "--gate", "/g", "--cards", "/c", "--usb", "/u", "--source",
            "/s", "--observed", "/o"]
    for value, good in (("a-shell=/m/s.json", True), ("a=s.json", False),
                        ("a=/m/s t.json", False), ("a=/m/s=t.json", False),
                        ("A=/m/s.json", False), ("a=/m/../s.json", False),
                        ("=/m/s.json", False)):
        problem = usage_problem(parse(base + ["--session-file", value,
                                              "begin"]))
        cases.case(f"typing: --session-file {value} "
                   f"{'admitted' if good else 'refused'}",
                   (problem is None) == good)
    session = scratch / "typing" / "shell.json"
    session.parent.mkdir()
    session.write_text('{"schema": "be-mvp-session-v1"}\n', "utf-8")
    link = session.with_name("link.json")
    link.symlink_to(session.name)
    shell = {"console_input": {"session": {"sha256": file_sha(session)}}}
    other = {"console_input": {"session": {"sha256": "0" * 64}}}
    cases.case("typing: no console input and no session file",
               session_problem({}, "a", None) is None)
    cases.case("typing: the session file of a shell image",
               session_problem(shell, "a-shell", str(session)) == session)
    for name, expect, path, want in (
            ("a session file for an image without console input", {},
             str(session), "has no console input"),
            ("a shell image without its session file", shell, None,
             "needs its session file"),
            ("a session file of another SHA-256", other, str(session),
             "is not the session file"),
            ("a session file through a link", shell, str(link),
             "is not the session file"),
            ("no session file", shell, str(session.with_name("none")),
             "is not the session file")):
        cases.problem(f"typing: {name}", session_problem(
            expect, "a-shell", path), want)
    for name, code, text, want in (
            ("passed", 0, "BE_MVP_K3_CONSOLE: PASS guest-type steps=16", None),
            ("stop 6, judged by the form", 1,
             "BE_MVP_K3_CONSOLE: STOP stop=6 step=3: the echo", None),
            ("stop 13, judged by the form", 1,
             "BE_MVP_K3_CONSOLE: STOP stop=13 ready-armed: no armed", None),
            ("a banner, stop 10: the board's", 1,
             "BE_MVP_K3_CONSOLE: STOP stop=10 a banner during", "10"),
            ("refused: a tool stop", 5,
             "BE_MVP_K3_CONSOLE: REFUSED guest-type: a card", "tool"),
            ("a usage error: a tool stop", 2, "usage", "tool"),
            ("killed", -15, "", None)):
        got = typist_stop(code, text)
        cases.case(f"typing: a typist {name}",
                   (got and got[0]) == want)
    table = scratch / "typing" / "proc"
    for pid, line in (("10", "10 (bash) S 1 77 77"),
                      ("11", "11 (a (b) c) R 10 77 77"),
                      ("12", "12 (sleep) Z 10 77 77"),
                      ("13", "13 (other) S 1 78 78"), ("self", "x")):
        (table / pid).mkdir(parents=True)
        (table / pid / "stat").write_text(line, "utf-8")
    cases.case("typing: a group with a process that has not ended",
               group_alive(77, table) and group_alive(78, table))
    (table / "10" / "stat").write_text("10 (bash) Z 1 77 77", "utf-8")
    (table / "11" / "stat").write_text("11 (a (b) c) Z 10 77 77", "utf-8")
    cases.case("typing: a group whose processes are zombies has ended",
               not group_alive(77, table) and not group_alive(79, table))
    for name, script, want in (
            ("stopped by TERM", "exec /usr/bin/sleep 30", -signal.SIGTERM),
            ("stopped by KILL, TERM ignored", "trap '' TERM; "
             "while :; do /usr/bin/sleep 0.05; done", -signal.SIGKILL)):
        process = subprocess.Popen(["/usr/bin/bash", "-c", script],
                                   start_new_session=True,
                                   stdin=subprocess.DEVNULL)
        time.sleep(0.2)
        seen = stop_group(process, term=0.5, kill=5)
        cases.case(f"typing: a typist's group {name}, seen to end",
                   seen and process.returncode == want and
                   not group_alive(process.pid))
    process = subprocess.Popen(["/usr/bin/sleep", "30"],
                               start_new_session=True,
                               stdin=subprocess.DEVNULL)
    seen = stop_group(process, term=0.1, kill=0.2, alive=lambda group: True)
    cases.case("typing: a group not seen to end", not seen)
    try:
        os.killpg(process.pid, signal.SIGKILL)
    except ProcessLookupError:
        pass
    process.wait()


def test_measured(cases, top):
    """expectation_inputs() of restart's schema (v6), which declares its
    measured inputs, and of remap's (v5), which declares none: the report,
    and the measured files by their names and SHA-256s."""
    build = top / "measured"
    (build / "guest").mkdir(parents=True)
    (build / "gen" / "restart").mkdir(parents=True)
    (build / "gen" / "restart" / "authority-report.json").write_text(
        "{}", "utf-8")
    inputs = []
    for name, data in (("Image", b"kernel"), ("g1.dtb", b"tree")):
        (build / "guest" / name).write_bytes(data)
        inputs.append({"file": name,
                       "sha256": hashlib.sha256(data).hexdigest()})
    path = build / "restart.json"
    for schema, measurement, want in (
            ("be-mvp-expect-v6", {"inputs": inputs},
             {"report", "kernel", "dtb"}),
            ("be-mvp-expect-v5", None, {"report"})):
        path.write_text(json.dumps({
            "schema": schema, "scenario": "restart", "terminal_regex": "x",
            "measurement": measurement}), "utf-8")
        _, files = expectation_inputs(build, path, "restart")
        cases.case(f"expectations: {schema}'s inputs", set(files) == want)
    path.write_text(json.dumps({
        "schema": "be-mvp-expect-v6", "scenario": "restart",
        "terminal_regex": "x", "measurement": {"inputs": [
            inputs[0], dict(inputs[1], sha256="0" * 64)]}}), "utf-8")
    cases.refused("expectations: a v6 measured input of another SHA-256",
                  "is not the one the build's guest holds",
                  expectation_inputs, build, path, "restart")


def test_world(cases, scratch):
    world, now = World(scratch), time.time()
    given = world.sitting({"K3_RUN_ROOT": "/r", "K3_NOR_READ": "x",
                           "K3_DIAGNOSTICS": "x", "K3_GUEST_TYPING": "x",
                           "PYTHONPATH": "/p"})
    cases.case("children: no authorization to type, the caller's own "
               "K3_GUEST_TYPING among them, and no PYTHON*",
               given.child_env() == {"K3_RUN_ROOT": "/r"})
    cases.case("children: a typist's K3_GUEST_TYPING, given by the step",
               given.child_env(K3_GUEST_TYPING="human-authorized")[
                   "K3_GUEST_TYPING"] == "human-authorized")
    cases.case("children: the reading's K3_NOR_READ, given by the step",
               given.child_env(K3_NOR_READ="human-authorized")[
                   "K3_NOR_READ"] == "human-authorized")
    text = world.sitting().facts(now)
    cases.case("begin: its inputs", all(line in text.splitlines() for line in (
        f"gate_commit={world.commits['a']}",
        f"source_commit={world.commits['b']}", "source_state=clean",
        f"input a.board path={world.board_path} "
        f"sha256={file_sha(world.board_path)}")))
    named = world.sitting(sitting="mvp2-a", last=True).facts(now)
    cases.case("begin: a sitting's name, its form, and whether it is last",
               all(line in named.splitlines() for line in (
                   "sitting=mvp2-a", "form=first", "last=yes",
                   "rehearsal=none")))

    def refused(name, want, change, undo, sitting=None):
        change()
        try:
            cases.refused(f"begin: {name}", want, (
                sitting or world.sitting()).facts, now)
        finally:
            undo()

    record = world.gate / "record"
    for name, want, change in (
            ("the gate did not pass", "did not pass",
             lambda: world.seal(last="BE_MVP_K3_GATE: FAIL x")),
            ("no k3-gate-board step", "k3-gate-board",
             lambda: world.seal(steps=("k3-gate-published",))),
            ("a step did not pass", "its step k3-gate-published",
             lambda: world.seal(verdict="FAIL")),
            ("no commit", "names no source commit",
             lambda: world.seal(commit="none")),
            ("a tree not clean", "not clean",
             lambda: world.seal(tree="dirty changed=1")),
            ("its manifest", "MANIFEST", lambda: (
                record / "images.sha256").write_text("x", "utf-8")),
            ("no record", "no gate record",
             lambda: (record / "gate.txt").unlink()),
            ("a gate commit that is not an ancestor", "not an ancestor",
             lambda: world.seal(commit=world.commits["c"]))):
        refused(name, want, change, world.seal)
    board = world.board
    for name, want, changes in (
            ("board.json of another image", "names b", {"image": "b"}),
            ("board.json of another sitting", "names sitting second, not "
             "first", {"sitting": "second"}),
            ("a Clang image", "GCC image", {"toolchain": "clang"}),
            ("another staged name", "staged_name",
             {"staged_name": "be-mvp-b-gcc.img"}),
            ("tables with the boundary off", "tables",
             {"tables": world.entry("check")}),
            ("no tables with the boundary on", "tables",
             {"boundary": "on"}),
            ("a file outside the build", "not a path under the build", {
                "board_image": dict(board["board_image"], file="../a")}),
            ("a file of another digest", "img/a.img is not of its", {
                "board_image": dict(board["board_image"], sha256="0" * 64)}),
            ("no expectation", "expectation", {"expectation": None}),
            ("the firmware's size", "not of its size",
             {"firmware": dict(board["firmware"], bytes=1)}),
            ("no harts", "no harts", {"harts": []}),
            ("a digest of another form", "digest of another form",
             {"digest": "XYZ"})):
        refused(name, want, lambda changes=changes: world.edit(**changes),
                world.edit)
    refused("board.json not the gate's", "not the gate's", lambda: (
        world.board_path.write_text("{}", "utf-8")), world.edit)
    expectation = json.loads(world.paths["expectation"].read_text("utf-8"))
    for name, want, data in (
            ("no terminal_regex", "terminal_regex",
             {"schema": "be-mvp-expect-v1"}),
            ("a v2 expectation without its report", "authority report",
             dict(expectation, schema="be-mvp-expect-v2")),
            ("a v6 expectation without its report", "authority report",
             dict(expectation, schema="be-mvp-expect-v6")),
            ("an expectation of another schema", "of no expectation's "
             "schema", dict(expectation, schema="be-mvp-expect-v7"))):
        refused(name, want, lambda data=data: world.expect(data),
                lambda: world.expect(expectation))
    test_measured(cases, world.top)
    for name, want, pins in (
            ("no firmware pin", "no firmware line for a", ""),
            ("another firmware's pin", "not board.json's firmware",
             f"firmware a sha256={'0' * 64} bytes=1\n")):
        refused(name, want, lambda pins=pins: world.pin(pins), world.pin)
    observed = world.top / "observed.json"
    observed.write_text('{"schema": "be-mvp-k3-observed-v0"}', "utf-8")
    facts = world.top / "observed-v1.json"
    facts.write_text('{"schema": "be-mvp-k3-observed-v1"}', "utf-8")
    for name, want, sitting in (
            ("observed facts at the first", "no observed facts",
             world.sitting(observed=str(observed))),
            ("no observed facts at the second", "needs the first's",
             world.sitting(sitting="second", form="second")),
            ("no observed facts at a sitting named first of the second form",
             "needs the first's", world.sitting(form="second")),
            ("observed facts of another form", "be-mvp-k3-observed-v1",
             world.sitting(sitting="second", form="second",
                           observed=str(observed))),
            ("a plan's image of the other form", "names sitting first, not "
             "second", world.sitting(sitting="b", form="second",
                                     observed=str(facts))),
            ("spare boots for an image other than restart's own",
             "spare boots, which are for restart's own image alone",
             world.sitting(plan="a:3+2:be-mvp-a-gcc.img")),
            ("no serial log", "K3_SERIAL_LOG",
             world.sitting({"K3_RUN_ROOT": str(world.top / "run")}))):
        refused(name, want, lambda: None, lambda: None, sitting)
    refused("a source changed since the gate", "mvp/tools/x.py changed "
            "since the gate's commit", lambda: world.git(
                "checkout", "-q", "side"),
            lambda: world.git("checkout", "-q", "main"))
    (world.source / "untracked").write_text("x", "utf-8")
    cases.case("begin: a source not clean", "source_state=dirty changed=1"
               in world.sitting().facts(now))
    (world.source / "untracked").unlink()
    test_bytecode(cases, world, scratch / "bytecode")
    test_steps(cases, world, text, now)


def test_bytecode(cases, world, scratch):
    """bytecode() and every step's refusal while the driver's tree (TREE,
    which ran() rebinds for the one call) or the source holds cached
    bytecode (mvp/README.md, item 141): begin refused before its needs,
    and nothing made."""
    held, clean = scratch / "held", scratch / "clean"
    planted = world.source / "mvp" / "tools" / "__pycache__" / \
        "x.cpython-314.pyc"
    for path in (held / "mvp" / "tests" / "__pycache__" / "x.cpython-314.pyc",
                 held / "bringup" / "k3-b1" / "y.pyc",
                 held / "planning" / "__pycache__" / "z.cpython-314.pyc",
                 clean / "mvp" / "tools" / "x.py", planted):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"")
    cases.case("bytecode: each __pycache__ and .pyc under mvp/ and bringup/, "
               "none elsewhere", bytecode(held) == [
                   "bringup/k3-b1/y.pyc", "mvp/tests/__pycache__"] and
               bytecode(clean) == [])

    def ran(tree):
        global TREE
        saved, TREE = TREE, tree
        try:
            world.sitting().run("begin")
        except Refused as error:
            return str(error)
        finally:
            TREE = saved
        return "not refused"
    source = ran(clean)
    shutil.rmtree(planted.parent)
    tree, neither = ran(held), ran(clean)
    cases.case("bytecode: begin refused while the source or the driver's "
               "tree holds cached bytecode, before its needs; nothing made",
               source.startswith(f"{world.source.resolve()} holds cached "
                                 "bytecode, which a tool run as python3 -B "
                                 "would read: mvp/tools/__pycache__ (") and
               tree.startswith(f"{held.resolve()} holds cached bytecode")
               and neither.startswith("needs K3_WORD=") and
               not os.path.lexists(world.top / "run"))


def test_steps(cases, world, text, now):
    """The later steps' rules on begin's inputs, and the run root's."""
    sitting = world.sitting()
    cases.refused("root: absent, after begin", "begin first",
                  sitting.check_root, False)
    cases.case("root: absent, at begin", sitting.check_root(True) is False)
    cases.refused("root: no parent", "parent is not a directory",
                  world.sitting({"K3_RUN_ROOT": str(
                      world.top / "none" / "run")}).check_root, True)
    run = world.top / "run"
    os.mkdir(run, 0o750)
    cases.refused("root: 0750", "has mode 0750", sitting.check_root, True)
    os.chmod(run, 0o700)
    home = run / "sitting"
    for name in ("", "steps", "logs"):
        os.mkdir(home / name, 0o700)
    create(home / "plan.txt", text)
    create(home / "lock", "")
    sitting.lock()
    cases.refused("lock: one step at a time", "another step",
                  world.sitting().lock)
    cases.refused("load: another gate", "is not the sitting's",
                  world.sitting(gate=str(world.top / "gate")).load)
    path, saved = world.paths["tree"], world.paths["tree"].read_bytes()
    path.write_bytes(b"another tree")
    cases.refused("load: an input changed", "a.tree has changed since "
                  "begin", world.sitting().load)
    path.write_bytes(saved)
    sitting.load()
    cases.case("load: begin's inputs", sitting.pins["a"][1] == world.board[
        "firmware"]["bytes"] and "a" in sitting.boards)
    cases.refused("load: another serial log", "K3_SERIAL_LOG is not",
                  world.sitting({"K3_RUN_ROOT": str(run), "K3_SERIAL_LOG":
                                 str(world.pins)}).serial_log)
    for name, lines in (("02-preflight-a1.txt", ["partition_number=6",
                                                  "verdict=PASS"]),
                        ("04-reading-0-a1.txt", [f"ended={utc(now - 60)}",
                                                  "verdict=PASS"])):
        (home / "steps" / name).write_text("".join(
            f"{line}\n" for line in lines), "utf-8")
    (run / "stage").mkdir()
    (run / "stage" / "staging.txt").write_text(
        f"image name=be-mvp-a-gcc.img bytes=1 sha256="
        f"{file_sha(world.paths['board_image'])} md5=x\n", "utf-8")
    (run / "card").mkdir()
    write = {"image": "a", "sitting": "first", "card_bytes": "20",
             "card_sha256": "2" * 64,
             "firmware_sha256": file_sha(world.paths["firmware"]),
             "be_image": "be-mvp-a-gcc.img", "be_part": "6",
             "started": utc(now - 900), "ended": utc(now - 800),
             "verdict": "PASS"}
    cards = world.top / "cards" / "a"
    cards.mkdir(parents=True)
    data = json.dumps({key: write[key] for key in (
        "card_sha256", "card_bytes", "be_image", "be_part", "image",
        "sitting")} | {"schema": "be-mvp-k3-card-v1"}).encode()
    (cards / "card.json").write_bytes(data)
    (cards / "SHA256SUMS").write_text(
        f"{hashlib.sha256(data).hexdigest()}  card.json\n", "utf-8")
    environment = {"K3_RUN_ROOT": str(run), "K3_SERIAL_LOG": str(world.log),
                   "K3_WORD": "human-authorized:session-a",
                   "K3_HUMAN_SAID": utc(now)}

    def card_in(name, want, firmware):
        write_fields(run / "card" / "write-a-1.txt",
                     dict(write, firmware_sha256=firmware))
        write_fields(run / "card" / "readback-a-1.txt", dict(
            write, firmware_sha256=firmware, write_record="write-a-1.txt",
            started=utc(now - 700), ended=utc(now - 600)))
        later = world.sitting(environment)
        later.load()
        records = attempts_of(home / "steps", later.steps)
        if want is None:
            context = later.needs_card_in(1, None, records, "out", None, now)
            cases.case(f"card-in: {name}", [name for name, _ in
                                            context["cited"]] == [
                "write-a-1.txt", "readback-a-1.txt", "card.json"])
        else:
            cases.refused(f"card-in: {name}", want, later.needs_card_in, 1,
                          None, records, "out", None, now)

    card_in("the card's records", None, file_sha(world.paths["firmware"]))
    world.pin(f"firmware a sha256={'9' * 64} bytes="
              f"{world.board['firmware']['bytes']}\n"
              f"card a sha256={'2' * 64} bytes=20\n")
    card_in("the firmware pin changed since begin", "has changed since "
            "begin", "9" * 64)
    world.pin()
    os.close(sitting.lock_file)


def self_test(scratch):
    """Each rule, with a negative that fails by it alone, on synthetic
    inputs under SCRATCH, made anew."""
    shutil.rmtree(scratch, ignore_errors=True)
    scratch.mkdir(parents=True, mode=0o700)
    cases = Cases()
    test_plan_and_order(cases)
    test_records(cases, scratch)
    test_variables(cases)
    test_cards(cases, scratch)
    test_bus(cases, scratch)
    test_verdicts(cases, scratch)
    test_files(cases, scratch)
    test_typing(cases, scratch)
    test_world(cases, scratch)
    if cases.failures:
        print(f"{TAG}_SELF_TEST: FAIL cases={cases.count} "
              f"failures={len(cases.failures)}")
        return 1
    print(f"{TAG}_SELF_TEST: PASS cases={cases.count}")
    return 0


# ------------------------------------------------------------------ main
def parse(argv):
    parser = argparse.ArgumentParser(
        prog="k3-sitting.py", description="M11-B's sittings, one step at "
        "a time (planning/mvp-m11-board-addendum.md, M11-B1)")
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--scratch")
    for name in ("sitting", "form", "plan", "build", "gate", "cards", "usb",
                 "source", "observed"):
        parser.add_argument(f"--{name}")
    parser.add_argument("--last", action="store_true")
    parser.add_argument("--sitting-pins", default=str(SITTING_PINS))
    parser.add_argument("--session-file", action="append", default=[],
                        metavar="IMAGE=PATH")
    parser.add_argument("step", nargs="?")
    return parser.parse_args(argv)


def usage_problem(args):
    """Why ARGS are not a step's command line, or None."""
    if not IMAGE_FORM.fullmatch(args.sitting or ""):
        return "--sitting is the sitting's name, of lower-case words and -"
    if args.form not in SITTINGS:
        return "--form is first or second"
    if args.plan is None:
        return "--plan is the sitting's sessions, IMAGE:BOOTS:STAGED each"
    for name in ("build", "gate", "cards", "usb", "source", "observed",
                 "sitting_pins"):
        value = getattr(args, name)
        if (value is not None or name != "observed") and not (
                value and os.path.isabs(value) and
                ".." not in pathlib.PurePosixPath(value).parts):
            return f"--{name.replace('_', '-')} is an absolute path"
    for value in getattr(args, "session_file", None) or []:
        found = SESSION_FILE.fullmatch(value)
        if not found or ".." in pathlib.PurePosixPath(found.group(2)).parts:
            return ("--session-file is IMAGE=PATH, PATH absolute, with no "
                    "space or =")
    if args.step != "status" and not STEP_FORM.fullmatch(args.step or ""):
        return "STEP is status or a step's name"
    return None


def main(argv):
    args = parse(argv[1:])
    if args.self_test:
        if not args.scratch or not os.path.isabs(args.scratch):
            print(f"{TAG}: --self-test needs --scratch DIR, an absolute path",
                  file=sys.stderr)
            return USAGE
        return self_test(pathlib.Path(args.scratch))
    problem = usage_problem(args)
    if problem:
        print(f"{TAG}: usage: {problem}", file=sys.stderr)
        return USAGE
    sitting = None
    try:
        sitting = Sitting(args, dict(os.environ))
        if args.step == "status":
            if sitting.env.get("K3_WORD") == END_EARLY:
                raise Refused(f"K3_WORD={END_EARLY} is end's alone, for "
                              "an early end between two sessions")
            return sitting.status()
        if args.step not in sitting.steps:
            raise Refused(f"{args.step} is not a step of the {args.sitting} "
                          "sitting's plan")
        return sitting.run(args.step)
    except Refused as error:
        line = f"{TAG}: REFUSED {args.step}: {error}"
        print(line)
        if sitting is not None and sitting.writable:
            path = sitting.home / "refusals.txt"
            try:
                if os.path.lexists(path):
                    append(path, f"{utc()} {line}\n")
                else:
                    create(path, f"{utc()} {line}\n")
            except (OSError, Refused):
                pass
        return REFUSED


if __name__ == "__main__":
    sys.exit(main(sys.argv))
