#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jmorris@namei.org>
"""Tier 1 of M11-B's card reader tool, mvp/tools/k3-card-device.py, on a
stand-in machine of regular files, never a device.

  test-k3-card-device.py --scratch DIR

Purpose: the stand-in, under DIR (made again, and removed at the end),
is one USB card reader, sdz, with a partition, sdz1: its by-id link to a
regular file that stands for the card, its sysfs and udev files, mounts,
and swaps. The card's directory holds a 16 MiB card.img with the regions
of k3-card.py's layout. The stand-in's caller, and the owner that its
files report, is uid 4242 whoever runs the test, so that it runs as root
too, as in the evaluator's container. The dry run passes, prints the
reader's facts, the regions, the access rule's exact text, its two
commands, and the confirmation, and leaves the stand-in unchanged; each
check refuses a case built to misbehave, with exactly its own failures,
and each reader of /sys, /run/udev, and /proc a line of another form;
two cases run the machine's own stat and ioctls on the regular file,
which they refuse. A write is refused, with nothing written, for each
refusal of the dry run (the rule's own aside), for a wrong or stale
confirmation, another program's lock, a card changed at the open, a
record that cannot be made, and a caller of uid 0, who is refused first
and alone. The dry run says what the card holds in its first and last 4
MiB (D14): ours, blank, or other, and of another's card nothing of its
names or content; a card image of ours with any one of its marks spoilt
is other; another's card is refused without the responsible human's
word, in the dry run and in the write, and written with it; a card
changed after the dry run, in its first or last 4 MiB alone, is refused
by D12; an area that cannot be read is refused. With the right
confirmation, and his word, the write makes an old card of another's
card.img byte for byte, front to back in aligned writes, after its
record (which says what the card held) and with the flush before its
PASS line, the card opened
exclusively, and the read-back then passes; a short write, a write that
fails, and a flush that fails each end in FAIL with the offset reached,
and so does a card.img changed during the write, by the SHA-256 of what
was written; a new record's number is one more than the highest there.
The read-back of a stand-in made the card passes, from a read-only
stand-in too, with its record made before the first read and
`insertion=same` or `new`; it fails, naming the region and the offset,
on an old backup table, old bytes at 12 MiB, and one changed byte in
each region, and with where it stopped on a read that fails; it refuses,
reading nothing, without a passed write or rewrite of the card image (the
newest of the two; a write and a rewrite of one number refused), for a
write's record not of its form, and for a card of another size. A card
that holds another card image of ours of its size, restart's, which
differs in the tables, the environment, and the FIT, is given anchor's by
the three blocks that differ: see rewrites() for the rewrite's cases.
remove-command prints the rule's removal.
What it misses: the kernel's exclusive open and its ioctls on a real
device, real sysfs and udev files (the forms are those of the
workstation's own disks), and the access rule's effect: only a real dry
run shows them; and that the kernel changes a disk's sequence number when
a card is put in, which only a real reader shows (a dry run before and
after the card is put in again gives two confirmations). DIR's file
system must take O_DIRECT: that is tried first, and a refusal fails the
test, never skips it.
Exit 0 pass, 1 fail, 2 usage.
"""

import argparse
import contextlib
import errno
import fcntl
import functools
import hashlib
import importlib.util
import io
import json
import mmap
import os
import pathlib
import re
import shlex
import shutil
import sys
import zlib

TOOLS = pathlib.Path(__file__).resolve().parent.parent / "tools"


def load(name):
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"),
                                                  TOOLS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


TOOL, LAYOUT = load("k3-card-device"), load("k3-card")
SIZE = 16 << 20
# The first and the last 4 MiB of a card, which a write's dry run reads
# (D14), and the environment's offset in k3-card.py's layout.
AREA = 4 << 20
ENV = {name: offset for name, offset, *_ in LAYOUT.AREAS}["env"]
WORD = ("--first-use", "human-authorized")
SERIAL = "Card_Reader_0001-0:0"
BYID = f"/dev/disk/by-id/usb-{SERIAL}"
USB = ("sys/devices/pci0000:00/0000:00:14.0/usb1/1-1/1-1:1.0/host9/"
       "target9:0:0/9:0:0:0/block")
UDEV = (f"S:disk/by-id/usb-{SERIAL}\nI:1234567\nE:ID_BUS=usb\n"
        f"E:ID_SERIAL={SERIAL}\nE:ID_VENDOR_ID=0bda\nE:ID_MODEL_ID=0158\n"
        "E:ID_MODEL=Card Reader\nG:systemd\nQ:systemd\nV:1\n")
MOUNTS = "22 1 0:21 / /proc rw,nosuid,nodev shared:5 - proc proc rw\n"
SWAPS = ("Filename\t\t\t\tType\t\tSize\t\tUsed\t\tPriority\n"
         "/dev/zram0                              partition\t8388604\t\t0"
         "\t\t100\n")
RULE = ("# Beryllium M11-B: the account below may write the one card reader\n"
        "# named here (planning/mvp-m11-board-addendum.md, QB4). Generated "
        "by\n# mvp/tools/k3-card-device.py; remove it after the sittings.\n"
        'ACTION=="add|change", SUBSYSTEM=="block", ENV{DEVTYPE}=="disk", '
        'ENV{ID_BUS}=="usb", ENV{ID_VENDOR_ID}=="0bda", '
        f'ENV{{ID_MODEL_ID}}=="0158", ENV{{ID_SERIAL}}=="{SERIAL}", '
        'OWNER="tester", MODE="0600", ENV{UDISKS_IGNORE}="1"\n')
NAME = "99-beryllium-card-reader.rules"
RULES = f"/etc/udev/rules.d/{NAME}"
# The stand-in's caller, and owner of its files: not root, whoever runs the
# test (the evaluator runs check as root in its container).
CALLER = 4242


def sha(data):
    return hashlib.sha256(data).hexdigest()


def put(path, data):
    """PATH made anew holding DATA, never written through a hard link."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.unlink(missing_ok=True)
    (path.write_bytes if isinstance(data, bytes) else path.write_text)(data)
    return path


def edit(path, old, new):
    put(path, path.read_text().replace(old, new))


def relink(path, target):
    path.unlink()
    path.symlink_to(target)


def flip(path, offset):
    """PATH made anew, with its byte at OFFSET changed."""
    data = bytearray(path.read_bytes())
    data[offset] ^= 0xFF
    put(path, bytes(data))


class Machine(TOOL.System):
    """The stand-in machine under ROOT, for the card's directory CARD and
    the sitting pins PINS. The caller, the node's and the open card's
    facts are its attributes, which a case may change: the node reports
    its owner and mode, and each file of the stand-in the owner `files`,
    whatever their own."""

    def __init__(self, root, card, pins):
        root.mkdir()
        super().__init__(root)
        self.caller = self.owner = self.files = CALLER
        self.rdev, self.logical, self.readonly = "8:208", 512, 0
        self.mode, self.seq, self.busy = 0o600, 7, False
        self.faults, self.reads, self.ready = {}, 0, None
        self.writes, self.flushed_before, self.flags = [], None, []
        # Each read, write, and flush of the card, in order.
        self.events = []
        self.disk = self.root / USB / "sdz"
        self.udev = self.root / "run/udev/data/b8:208"
        self.mounts = self.root / "proc/self/mountinfo"
        self.swaps = self.root / "proc/swaps"
        self.link, self.stand_in = self.path(BYID), self.root / "dev/sdz"
        # A rewrite's --from: the card directory of the card image that the
        # card holds.
        self.source = None
        for path, data in (
                (self.disk / "uevent", "MAJOR=8\nMINOR=208\nDEVNAME=sdz\n"
                 "DEVTYPE=disk\nDISKSEQ=7\n"),
                (self.disk / "dev", "8:208\n"),
                (self.disk / "size", f"{SIZE // 512}\n"),
                (self.disk / "removable", "1\n"), (self.disk / "ro", "0\n"),
                (self.disk / "diskseq", "7\n"),
                (self.disk / "sdz1/partition", "1\n"),
                (self.disk / "sdz1/dev", "8:209\n"), (self.udev, UDEV),
                (self.mounts, MOUNTS), (self.swaps, SWAPS),
                (self.stand_in, b"")):
            put(path, data)
        os.truncate(self.stand_in, SIZE)
        os.chmod(self.stand_in, 0o600)
        for path in (self.disk / "holders", self.disk / "sdz1/holders",
                     self.root / "runs", self.root / "rules",
                     self.link.parent):
            path.mkdir(0o700, parents=True)
        self.link.symlink_to("../../sdz")
        classes = self.root / "sys/class/block"
        classes.mkdir(parents=True)
        for name, target in (("sdz", self.disk), ("sdz1", self.disk / "sdz1")):
            (classes / name).symlink_to(os.path.relpath(target, classes))
        self.args = {"--card": card, "--device": BYID, "--sitting-pins": pins,
                     "--run-root": self.root / "runs",
                     "--rule-dir": self.root / "rules"}

    def uid(self):
        return self.caller

    def account(self):
        return "tester"

    def ownership(self, path):
        mode, owner = super().ownership(path)
        return mode, self.files if owner == os.getuid() else owner

    def node(self, path):
        return True, self.rdev, self.owner, self.mode

    def open(self, path, flags):
        self.flags.append(flags & (os.O_ACCMODE | os.O_EXCL | os.O_DIRECT))
        if self.busy:
            raise OSError(errno.EBUSY, os.strerror(errno.EBUSY))
        if flags & os.O_ACCMODE == os.O_RDWR:
            if self.faults.pop("vanish", None):  # card.img, after D10
                os.rename(self.args["--card"] / "card.img",
                          self.args["--card"] / "gone.img")
            if self.faults.pop("records", None):  # card/, after D11
                shutil.rmtree(self.root / "runs/card")
                put(self.root / "runs/card", "x")
        return super().open(path, flags)

    def facts(self, descriptor):
        return (True, self.rdev, os.fstat(descriptor).st_size, self.logical,
                self.readonly, self.seq)

    def note(self):
        """The run root's records as they are at the card's first read or
        write: its files."""
        self.ready = self.ready or {
            path.name: path.read_text() for path in sorted(
                self.root.glob("runs/card/*")) if path.is_file()}

    def read(self, descriptor, view, offset):
        self.note()
        self.reads += 1
        self.events.append(("read", offset))
        if self.faults.pop("change_from", None):  # --from's card.img
            with open(self.source / "card.img", "r+b") as file:
                file.write(b"\xee")
        if offset >= self.faults.get("read", SIZE) or self.reads == (
                self.faults.get("nth_read")):
            raise OSError(errno.EIO, os.strerror(errno.EIO))
        return super().read(descriptor, view[:4096] if offset >= (
            self.faults.get("short_read", SIZE)) else view, offset)

    def write(self, descriptor, view, offset):
        self.note()
        self.writes.append(offset)
        self.events.append(("write", offset))
        if self.faults.pop("change", None):  # card.img's last byte, in place
            with open(self.args["--card"] / "card.img", "r+b") as file:
                file.seek(SIZE - 1)
                file.write(b"\0")
        if offset >= self.faults.get("write", SIZE):
            raise OSError(errno.EIO, os.strerror(errno.EIO))
        if offset == self.faults.get("drop"):  # a device that loses a write
            return len(view)
        return super().write(descriptor, view[:4096] if offset >= (
            self.faults.get("short", SIZE)) else view, offset)

    def flush(self, descriptor):
        self.flushed_before = ": PASS " not in sys.stdout.getvalue()
        self.events.append(("flush",))
        if self.faults.get("flush"):
            raise OSError(errno.EIO, os.strerror(errno.EIO))
        super().flush(descriptor)


def call(machine, *argv):
    """(exit, output) of the tool's main with ARGV on MACHINE."""
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        status = TOOL.main(["k3-card-device.py", *map(str, argv)], machine)
    return status, out.getvalue()


def run(machine, *extra, command="write"):
    """call with COMMAND, MACHINE's arguments for it (a rewrite's --from
    MACHINE's source), then EXTRA."""
    args = [item for name, value in machine.args.items()
            if command == "write" or name != "--rule-dir"
            for item in (name, value)]
    if command == "rewrite":
        args += ["--from", machine.source]
    return call(machine, command, *args, *extra)


def seal(directory):
    """DIRECTORY's SHA256SUMS, from its four files as they are."""
    put(directory / "SHA256SUMS", "".join(
        f"{sha((directory / name).read_bytes())}  {name}\n" for name in (
            "card.img", "card.json", "environment.bin", "firmware.itb")))


def rejson(directory, change):
    """DIRECTORY's card.json changed by CHANGE, and its SHA256SUMS to fit."""
    record = json.loads((directory / "card.json").read_text())
    change(record)
    put(directory / "card.json", json.dumps(record, indent=2) + "\n")
    seal(directory)


def make_card(scratch):
    """(the card's directory for the image anchor, the sitting pins): each
    region of k3-card.py's layout of a 16 MiB card holds a byte of its
    own."""
    image = card_directory(scratch / "card/anchor", "anchor", SIZE,
                           lambda number, name: number)
    return scratch / "card/anchor", put(scratch / "sitting-pins.txt", (
        "# sitting pins, made up\n\nfirmware anchor sha256="
        f"{sha(b'firmware')} bytes=8\ncard anchor sha256={sha(image)} "
        f"bytes={SIZE}\n"))


def card_directory(directory, image, size, fill):
    """The card image of DIRECTORY, made a card directory of IMAGE as
    k3-card.py makes one, for a card of SIZE bytes: its region NAME, the
    NUMBERth of k3-card.py's layout, holds the byte FILL(NUMBER, NAME)
    throughout."""
    data, regions = bytearray(size), []
    for number, (name, offset, length) in enumerate(LAYOUT.regions(size), 1):
        data[offset:offset + length] = bytes([fill(number, name)]) * length
        regions.append({"name": name, "offset": offset, "length": length,
                        "sha256": sha(data[offset:offset + length])})
    mark = b"" if image == "anchor" else f"-{image}".encode()
    record = {
        "schema": "be-mvp-k3-card-v1", "image": image, "sitting": "second",
        "card_bytes": size, "card_sha256": sha(data),
        "disk_guid": "0F1E2D3C-4B5A-4978-8695-A4B3C2D1E0F0",
        "be_image": f"be-mvp-{image}-gcc.img", "be_part": "6",
        "firmware_sha256": sha(b"firmware" + mark), "firmware_bytes": 8,
        "fit_sha256": sha(b"fit" + mark),
        "environment_sha256": sha(b"environment" + mark), "published": {},
        "regions": regions}
    for name, content in (("card.img", bytes(data)),
                          ("card.json", json.dumps(record, indent=2) + "\n"),
                          ("environment.bin", b"environment" + mark),
                          ("firmware.itb", b"fit" + mark)):
        put(directory / name, content)
    seal(directory)
    return bytes(data)


def recard(machine, change, name="anchor"):
    """MACHINE's card: a copy of the card's directory, named NAME, changed
    by CHANGE (each file a hard link until it is made anew)."""
    directory = machine.root / "card" / name
    shutil.copytree(machine.args["--card"], directory, copy_function=os.link)
    change(directory)
    machine.args["--card"] = directory


def other(machine, udev):
    """A second disk, sdy, whose udev data is UDEV."""
    disk = put(machine.root / USB / "sdy/dev", "8:192\n").parent
    classes = machine.root / "sys/class/block"
    (classes / "sdy").symlink_to(os.path.relpath(disk, classes))
    put(machine.root / "run/udev/data/b8:192", udev)


def not_usb(machine):
    """The reader's sysfs link through a path with no USB device in it."""
    hop = machine.root / "sys/devices/platform/host0/block"
    hop.parent.mkdir(parents=True)
    hop.symlink_to(machine.disk.parent)
    relink(machine.root / "sys/class/block/sdz",
           "../../devices/platform/host0/block/sdz")


def direct(scratch):
    """Whether DIR's file system takes an aligned O_DIRECT write and read."""
    buffer = mmap.mmap(-1, 4096)
    buffer.write(b"\x5a" * 4096)
    try:
        descriptor = os.open(scratch / "direct", os.O_RDWR | os.O_CREAT |
                             os.O_EXCL | os.O_DIRECT, 0o600)
        try:
            written = os.write(descriptor, buffer)
            buffer[:] = bytes(4096)
            read = os.preadv(descriptor, [buffer], 0)
        finally:
            os.close(descriptor)
    except OSError:
        return False
    return written == read == 4096 and buffer[:] == b"\x5a" * 4096


# Each check's refusal: (name, the change to the stand-in, what the output
# says, and the number of failures if it is not one). Each D4, D6, and D7
# file has a line of another form among them.
REFUSALS = (
    ("D1: a path outside by-id",
     lambda m: m.args.update({"--device": "/dev/sdz"}), "D1: /dev/sdz"),
    ("D1: a partition's link",
     lambda m: m.args.update({"--device": BYID + "-part1"}), "D1:"),
    ("D1: a name with ..",
     lambda m: m.args.update({"--device": "/dev/disk/by-id/usb-.."}), "D1:"),
    ("D1: a reader on the workstation's own bus",
     lambda m: m.args.update({"--device": "/dev/disk/by-id/mmc-Card_0x12"}),
     "through a USB reader only"),
    ("D2: not a link", lambda m: put(m.link, "x"), "D2:"),
    ("D2: a link to another node",
     lambda m: relink(m.link, "../../nvme0n1"), "D2:"),
    ("D3: a node of another dev", lambda m: setattr(m, "rdev", "8:224"),
     "D3: /dev/sdz is not the whole disk"),
    ("D3: the machine's own node(), on the stand-in's regular file",
     lambda m: setattr(m, "node", functools.partial(TOOL.System.node, m)),
     "D3: /dev/sdz is not the whole disk"),
    ("D3: a partition",
     lambda m: edit(m.disk / "uevent", "=disk", "=partition"), "D3:"),
    ("D3: uevent: a line of another form",
     lambda m: edit(m.disk / "uevent", "DEVNAME", "devname"),
     "uevent line 3 is not of its form"),
    ("D3: dev: a line of another form",
     lambda m: put(m.disk / "dev", "8:208 \n"), "D3:"),
    ("D4: udev does not list the link",
     lambda m: edit(m.udev, "S:disk/by-id/usb-", "S:disk/by-id/usb-x"),
     "udev does not list"),
    ("D4: another ID_SERIAL", lambda m: edit(m.udev, "=Card_", "=Other_"),
     "its ID_SERIAL is not the link's NAME"),
    ("D4: ID_BUS=ata", lambda m: edit(m.udev, "=usb", "=ata"),
     "it is not on USB"),
    ("D4: no USB vendor ID", lambda m: edit(m.udev, "E:ID_VENDOR_ID", "E:X"),
     "no USB vendor and product IDs"),
    ("D4: a second disk with the reader's ID_SERIAL",
     lambda m: other(m, f"E:ID_SERIAL={SERIAL}\n"),
     ("sdy has its ID_SERIAL too", "access rule: not written")),
    ("D4: udev data: a line of another form",
     lambda m: edit(m.udev, "V:1", "V:"), "b8:208 line 10 is not"),
    ("D4: another disk's udev data: a line of another form",
     lambda m: other(m, "E:ID_SERIAL=x\nX\n"), "b8:192 line 2 is not"),
    ("D4: another disk's dev: a line of another form", lambda m: (
        other(m, "E:ID_SERIAL=x\n"), put(m.root / USB / "sdy/dev", "8\n")),
     "sdy/dev line 1 is not"),
    ("D5: not under a USB device", not_usb, "D5:"),
    ("D6: not removable", lambda m: put(m.disk / "removable", "0\n"),
     "sdz is not removable"),
    ("D6: read-only", lambda m: put(m.disk / "ro", "1\n"),
     "sdz is read-only"),
    ("D6: 64 GiB and 4 KiB",
     lambda m: put(m.disk / "size", f"{(64 << 30) // 512 + 8}\n"),
     ("larger than 64 GiB", "its image"), 2),
    ("D6: 4 KiB more than the image",
     lambda m: put(m.disk / "size", f"{SIZE // 512 + 8}\n"),
     f"bytes, its image {SIZE}"),
    ("D6: 4 KiB less than the image",
     lambda m: put(m.disk / "size", f"{SIZE // 512 - 8}\n"),
     f"bytes, its image {SIZE}"),
    ("D6: removable: a line of another form",
     lambda m: put(m.disk / "removable", "yes\n"), "D6:"),
    ("D6: size: a line not ended",
     lambda m: put(m.disk / "size", f"{SIZE // 512}"), "does not end"),
    ("D6: ro: a line of another form", lambda m: put(m.disk / "ro", "0 \n"),
     "sdz/ro line 1 is not"),
    ("D6: diskseq: a line of another form",
     lambda m: put(m.disk / "diskseq", "-7\n"), "sdz/diskseq line 1 is not"),
    ("D7: a mounted partition", lambda m: put(m.mounts, MOUNTS + (
        "40 22 8:209 / /media/card rw - vfat /dev/sdz1 rw\n")),
     "/dev/sdz1 is mounted"),
    ("D7: a mount of the disk's MAJ:MIN", lambda m: put(m.mounts, MOUNTS + (
        "41 22 8:208 / /x rw shared:9 - btrfs /dev/mapper/x rw\n")),
     "/dev/mapper/x is mounted"),
    ("D7: a swap partition", lambda m: put(m.swaps, SWAPS + (
        "/dev/sdz1  partition\t1024\t0\t-2\n")), "/dev/sdz1 is swap"),
    ("D7: a holder", lambda m: (m.disk / "sdz1/holders/dm-0").mkdir(),
     "dm-0 holds sdz1"),
    ("D7: mountinfo: a line of another form",
     lambda m: put(m.mounts, MOUNTS + "41 22 8:1 / /x rw\n"),
     ("failure: D7: /", "mountinfo line 2 is not")),
    ("D7: a partition's dev: a line of another form",
     lambda m: put(m.disk / "sdz1/dev", "8:209:0\n"),
     "sdz1/dev line 1 is not"),
    ("D7: swaps: a first line of another form",
     lambda m: put(m.swaps, SWAPS.replace("Filename", "File")),
     ("failure: D7: /", "swaps does not end its last line, or its")),
    ("D7: swaps: a line of another form",
     lambda m: put(m.swaps, SWAPS + "/dev/sdz1 partition\n"),
     "swaps line 3 is not"),
    ("D8: mode 0660", lambda m: setattr(m, "mode", 0o660),
     ("D8:", "\ninstall: /usr/bin/udevadm verify ")),
    ("D8: a node of another account",
     lambda m: setattr(m, "owner", m.caller + 1), "D8:"),
    ("D9: the exclusive open refused (EBUSY)",
     lambda m: setattr(m, "busy", True), "Device or resource busy"),
    ("D9: a logical block of 4096 bytes",
     lambda m: setattr(m, "logical", 4096), "D9: the open"),
    ("D9: the open card read-only", lambda m: setattr(m, "readonly", 1),
     "D9: the open"),
    ("D9: the machine's own facts(), on the stand-in's regular file",
     lambda m: setattr(m, "facts", functools.partial(TOOL.System.facts, m)),
     "D9: the open /dev/sdz is not the block device"),
    ("D10: SHA256SUMS unlike card.img", lambda m: recard(m, lambda d: edit(
        d / "SHA256SUMS", sha((d / "card.img").read_bytes()), "0" * 64)),
     "card.img is not the card"),
    ("D10: card.json gives a name twice", lambda m: recard(m, lambda d: (
        edit(d / "card.json", '"image"', '"image": "anchor",\n  "image"'),
        seal(d))), "gives a name twice"),
    ("D10: card.json holds one more name", lambda m: recard(
        m, lambda d: rejson(d, lambda r: r.update(extra=1))),
     "does not hold exactly its names"),
    ("D10: card.json's regions end before the card's end", lambda m: recard(
        m, lambda d: rejson(d, lambda r: r["regions"].pop())),
     "do not end at the card's end"),
    ("D10: SHA256SUMS lists a file twice", lambda m: recard(m, lambda d: put(
        d / "SHA256SUMS", (d / "SHA256SUMS").read_text() * 2)),
     "does not list its four files, each once"),
    ("D10: a gap between card.json's regions",
     lambda m: recard(m, lambda d: rejson(d, lambda r: r["regions"][3].update(
         offset=r["regions"][3]["offset"] + 512))), "not contiguous"),
    ("D10: one byte of card.img changed",
     lambda m: recard(m, lambda d: flip(d / "card.img", 0x700000)),
     "card.img is not the card"),
    ("D10: card.img a link", lambda m: recard(m, lambda d: relink(
        d / "card.img", m.args["--card"] / "card.img")),
     "Too many levels of symbolic links"),
    ("D10: a card directory that its group writes",
     lambda m: recard(m, lambda d: d.chmod(0o775)), "D10:"),
    ("D10: a card directory of another image's name",
     lambda m: recard(m, lambda d: None, "te-poc"), "of the image te-poc"),
    ("D10: no `card anchor` line", lambda m: m.args.update(
        {"--sitting-pins": put(m.root / "pins.txt", "# none\n")}),
     f"has 0 `card anchor` lines of {SIZE} bytes"),
    ("D10: a `card anchor` line of another size alone",
     lambda m: m.args.update({"--sitting-pins": put(m.root / "pins.txt", (
         "card anchor sha256="
         f"{sha((m.args['--card'] / 'card.img').read_bytes())} "
         f"bytes={2 * SIZE}\n"))}),
     f"has 0 `card anchor` lines of {SIZE} bytes"),
    ("D10: two `card anchor` lines of its size", lambda m: m.args.update(
        {"--sitting-pins": put(m.root / "pins.txt", (
            m.args["--sitting-pins"].read_text() * 2))}),
     f"has 2 `card anchor` lines of {SIZE} bytes"),
    ("D10: a `card anchor` line of another digest", lambda m: m.args.update(
        {"--sitting-pins": put(m.root / "pins.txt", (
            f"card anchor sha256={'0' * 64} bytes={SIZE}\n"))}),
     f"`card anchor` line of {SIZE} bytes is not card.img's"),
    ("D10: a sitting pins' line of another form", lambda m: m.args.update(
        {"--sitting-pins": put(m.root / "pins.txt", "card anchor\n")}),
     "line 1 is not `KIND NAME"),
    ("D11: a run root not absolute",
     lambda m: m.args.update({"--run-root": pathlib.Path("runs")}),
     "runs is not absolute"),
    ("D11: a run root that its group writes",
     lambda m: m.args["--run-root"].chmod(0o770), "D11:"),
    ("D11: card/ planted as a file",
     lambda m: put(m.args["--run-root"] / "card", "x"), "D11:"),
    ("D11: card/ planted as a link",
     lambda m: (m.args["--run-root"] / "card").symlink_to(m.root), "D11:"),
    ("D8, D10, D11, the rule: the caller another account",
     lambda m: setattr(m, "caller", m.caller + 1),
     ("D8:", "D10:", "D11:", "rule:"), 4),
    ("another rule where the rule goes", lambda m: put(
        m.root / "rules" / sha(RULE.encode())[:12] / NAME,
        "# another\n"), "holds another rule"),
    ("a rule directory that its group writes",
     lambda m: (m.root / "rules").chmod(0o770), "rules is not a directory"),
    ("the rule's HEX12 directory planted as a link", lambda m: (
        m.root / "rules" / sha(RULE.encode())[:12]).symlink_to(m.root),
     f"{sha(RULE.encode())[:12]} is not a directory"),
)


def removal(link):
    """The line that removes the access rule, for the reader LINK."""
    return (f"/usr/bin/sudo /usr/bin/rm -f {RULES} && /usr/bin/sudo "
            "/usr/bin/udevadm control --reload && { [ ! -e "
            f"{link} ] || /usr/bin/sudo /usr/bin/udevadm trigger "
            f"--action=change --settle {link}; }}")


def failures(out):
    return sum(line.startswith("failure: ") for line in out.splitlines())


def untouched(machine, card=bytes(SIZE)):
    """Whether MACHINE's card still holds CARD, and no record of a write or
    a rewrite was made."""
    return machine.stand_in.read_bytes() == card and not list(
        (machine.root / "runs").glob("card/write-*")) and not list(
            (machine.root / "runs").glob("card/rewrite-*"))


def confirm_of(machine, *extra):
    """The confirmation that MACHINE's dry run prints, with EXTRA."""
    return run(machine, *extra)[1].rsplit("confirm=", 1)[1].strip()


def dry_run(scratch, card, pins, case):
    """The dry run passes, prints what it should, and leaves the stand-in
    as it was; a second one finds the rule and gives the same output."""
    machine = Machine(scratch / "dry-run", card, pins)
    status, out = run(machine)
    rule = machine.root / "rules" / sha(RULE.encode())[:12] / NAME
    confirm = sha("\n".join([
        "anchor", sha((card / "card.img").read_bytes()), BYID, "8:208",
        str(SIZE), SERIAL, "7", "blank", sha(bytes(2 * AREA))]).encode())[:12]
    quoted = shlex.quote(str(rule))
    case("the dry run passes", status == 0 and out.endswith(
        f"BE_MVP_K3_CARD: PASS dry-run image=anchor confirm={confirm}\n"), out)
    case("it prints the reader's facts, and what the card holds", (
        f"\nnode=/dev/sdz dev=8:208 diskseq=7\nudev: ID_BUS=usb ID_VENDOR_ID="
        f"0bda ID_MODEL_ID=0158 ID_SERIAL={SERIAL}\nremovable=1 ro=0 "
        f"logical_block=512 size={SIZE}\npartitions=sdz1\n"
        "exclusive_open=yes\nholds=blank\n") in out)
    case("it prints the regions, in the card's order", [
        line.split()[1] for line in out.splitlines() if line.startswith(
            "  0x")] == [name for name, _, _ in LAYOUT.regions(SIZE)])
    case("the access rule's text, exactly, in its file and printed",
         rule.read_text() == RULE and f"\naccess rule: {rule}\n" + "".join(
             f"rule: {line}\n" for line in RULE.splitlines()) +
         "install: " in out)
    case("the rule's install command", (
        f"\ninstall: /usr/bin/udevadm verify {quoted} && /usr/bin/sudo "
        f"/usr/bin/install -m 0644 -o root -g root -T {quoted} {RULES} && "
        "/usr/bin/sudo /usr/bin/udevadm control --reload && /usr/bin/sudo "
        f"/usr/bin/udevadm trigger --action=change --settle {BYID}\n") in out)
    case("the rule's remove command, with the reader gone too",
         f"\nremove: {removal(BYID)}\n" in out)
    case("the write's command line", "\nwrite: " + shlex.join([
        str(TOOLS.parent / "mvp"), "k3-card-write", "K3_CARD_IMAGE=anchor",
        f"K3_CARD_BYTES={SIZE}", f"K3_CARD_DEVICE={BYID}",
        f"K3_RUN_ROOT={machine.root / 'runs'}",
        f"K3_CARD_CONFIRM={confirm}"]) + "\n" in out)
    case("the stand-in is as it was",
         machine.stand_in.read_bytes() == bytes(SIZE))
    case("a second dry run gives the same output", run(machine) == (0, out))


def hold(machine):
    """Another program's lock on the card, held while MACHINE lives."""
    machine.held = open(machine.stand_in, "rb")
    fcntl.flock(machine.held, fcntl.LOCK_EX)


# Each way that a write with a confirmation is refused before its first
# byte, each with one failure: (name, the change to the stand-in after its
# dry run, the confirmation if not the dry run's, what the failure says).
WRITES = (
    ("D12: a wrong confirmation", None, "0" * 12, "D12: --confirm is not"),
    ("D12: a confirmation from before the card was put in again",
     lambda m: (put(m.disk / "diskseq", "8\n"), setattr(m, "seq", 8)), None,
     "D12: --confirm is not"),
    ("D9: another program holds the card's lock", hold, None,
     "D9: another program holds the lock of /dev/sdz"),
    ("D9: the card changed between the checks and the open",
     lambda m: setattr(m, "seq", 8), None,
     "D9: the card was changed: make the dry run again"),
    ("the caller is root", lambda m: setattr(m, "caller", 0), None,
     "the caller is root"),
    ("the record cannot be made", lambda m: m.faults.update(records=True),
     None, "D11: [Errno 20] Not a directory"),
)


def writes(scratch, card, pins, case):
    """Each of WRITES is refused, with nothing written."""
    for number, (name, change, confirm, expected) in enumerate(WRITES):
        machine = Machine(scratch / f"write-{number}", card, pins)
        confirm = confirm or confirm_of(machine)
        if change:
            change(machine)
        status, out = run(machine, "--confirm", confirm)
        case(f"{name}: refused, nothing written", status == 1 and failures(
            out) == 1 and f"\nfailure: {expected}" in "\n" + out and
            out.endswith(" refused failures=1\n") and untouched(machine), out)


def alone(scratch, card, pins, case):
    """The caller root is refused first and alone, with nothing read or
    made; remove-command prints the rule's removal for a BYID of D1's form,
    reading nothing of the reader, and refuses another form."""
    machine = Machine(scratch / "root", card, pins)
    machine.caller = 0
    status, out = run(machine)
    case("the caller root: refused first, and alone", (status, out) == (
        1, "failure: the caller is root: run this tool as the account that "
        "the access rule names, never as root\nBE_MVP_K3_CARD: FAIL dry-run "
        "image=anchor refused failures=1\n") and not (
            machine.root / "runs/card").exists() and not any(
                (machine.root / "rules").iterdir()), out)
    machine.caller, gone = CALLER, "/dev/disk/by-id/usb-Gone_Reader-0:0"
    case("remove-command prints the rule's removal, for a reader not there",
         call(machine, "remove-command", "--device", gone) == (
             0, f"BE_MVP_K3_CARD: REMOVE {removal(gone)}\n"))
    case("remove-command refuses a BYID of another form", call(
        machine, "remove-command", "--device", "/dev/sdz") == (
        1, "failure: D1: /dev/sdz is not /dev/disk/by-id/usb-NAME of a whole "
        "disk\nBE_MVP_K3_CARD: FAIL remove-command refused failures=1\n"))


def record(machine, kind, name=None):
    """The text of MACHINE's last KIND record, or of its record NAME, its
    times, seconds, and rate masked once they are of their forms."""
    found = sorted((machine.root / "runs").glob(f"card/{kind}-*"))
    if name:
        found = [machine.root / "runs/card" / name]
    return re.sub(r"(?m)^(seconds|rate)=[0-9]+\.[0-9]$", r"\1=N", re.sub(
        r"(?m)^(started|ended|utc)=[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:"
        r"[0-9]{2}:[0-9]{2}Z$", r"\1=T", found[-1].read_text() if found and
        found[-1].exists() else ""))


def read_back(machine):
    """(exit, output, the last read-back record, as record gives it) of a
    read-back on MACHINE."""
    status, out = run(machine, command="readback")
    return status, out, record(machine, "readback")


def heading(kind, image):
    """A record's identity lines, for the card image IMAGE, to its
    reader's."""
    return "".join(f"{line}\n" for line in (
        f"schema=be-mvp-k3-card-{kind}-v1",
        f"tool_sha256={sha((TOOLS / 'k3-card-device.py').read_bytes())}",
        "image=anchor", "sitting=second", f"card_bytes={SIZE}",
        f"card_sha256={sha(image)}", f"firmware_sha256={sha(b'firmware')}",
        f"fit_sha256={sha(b'fit')}",
        f"environment_sha256={sha(b'environment')}",
        "be_image=be-mvp-anchor-gcc.img", "be_part=6",
        f"reader_sha256={sha(BYID.encode())}"))


def readbacks(scratch, card, pins, case):
    """The read-back of a card made card.img passes, with its record, also
    from a read-only stand-in and after the card was put in again; it
    fails, naming the region and the offset, for an old backup table, old
    bytes at 12 MiB, and one changed byte in each region, and with where it
    stopped for a read that fails; it refuses, reading nothing, without a
    passed write of this card image, and a card of another size."""
    image, regions = (card / "card.img").read_bytes(), LAYOUT.regions(SIZE)
    head = heading("readback", image)

    def verdicts(name=None, at=0, unread=SIZE):
        return "".join(f"region={region} " + (
            f"differ first={at:#x}" if region == name else "unread" if
            offset + length > unread else "equal") + "\n"
            for region, offset, length in regions)

    def made(label, change=None, data=image):
        """A machine whose card holds DATA, with a stand-in record of its
        write (the three lines that the read-back reads)."""
        machine = Machine(scratch / f"read-{label}", card, pins)
        put(machine.stand_in, data)
        put(machine.root / "runs/card/write-anchor-1.txt",
            f"card_sha256={sha(image)}\ndiskseq=7\nverdict=PASS\n")
        if change:
            change(machine)
        return machine

    for label, change, seq, insertion in (
            ("in the same insertion", None, "7", "same"),
            ("from a read-only stand-in", lambda m: m.stand_in.chmod(0o444),
             "7", "same"),
            ("after the card was put in again", lambda m: (
                put(m.disk / "diskseq", "8\n"), setattr(m, "seq", 8)), "8",
             "new")):
        machine = made(label.split()[-1], change)
        status, out, text = read_back(machine)
        case(f"the read-back passes {label}, with its record", status == 0
             and list(machine.ready) == ["readback-anchor-1.txt",
                                         "write-anchor-1.txt"] and
             "\nstarted=" in machine.ready["readback-anchor-1.txt"] and
             "verdict" not in machine.ready["readback-anchor-1.txt"] and
             out.endswith(
                 f"PASS readback image=anchor bytes={SIZE} sha256={sha(image)}"
                 f" insertion={insertion} record=card/readback-anchor-1.txt\n")
             and text == head + f"diskseq={seq}\n"
             "write_record=write-anchor-1.txt\ndiskseq_at_write=7\n"
             f"started=T\nended=T\nread_bytes={SIZE}\nread_sha256="
             f"{sha(image)}\n" + verdicts() +
             f"verdict=PASS\ninsertion={insertion}\n", out + text)
    differences = [("an old backup table", "gpt-backup", SIZE - 16896,
                    b"\xee" * 16896),
                   ("an old partition's bytes at 12 MiB", "zeros", 12 << 20,
                    b"\xee" * 4096)] + [
        (f"one byte changed in {name}", name, offset + length // 2,
         bytes([image[offset + length // 2] ^ 0xFF]))
        for name, offset, length in regions]
    for number, (label, name, at, new) in enumerate(differences):
        data = image[:at] + new + image[at + len(new):]
        status, out, text = read_back(made(f"differ-{number}", data=data))
        case(f"the read-back fails on {label}, naming it", status == 1 and
             out.endswith(f"FAIL readback image=anchor first_difference="
                          f"{at:#x} region={name} insertion=same record="
                          "card/readback-anchor-1.txt\n") and text.endswith(
                 f"read_bytes={SIZE}\nread_sha256={sha(data)}\n" +
                 verdicts(name, at) + f"verdict=FAIL first_difference="
                 f"{at:#x} region={name}\ninsertion=same\n"), out + text)
    status, out, text = read_back(made(
        "error", lambda m: m.faults.update(read=8 << 20)))
    case("a read that fails: FAIL, with where it stopped", status == 1 and
         out.endswith("FAIL readback image=anchor failed_at=0x800000 "
                      "insertion=same record=card/readback-anchor-1.txt\n")
         and text.endswith(f"read_bytes={8 << 20}\nread_sha256="
                           f"{sha(image[:8 << 20])}\n" + verdicts(
                               unread=8 << 20) + "reason=Input/output error"
                           "\nverdict=FAIL failed_at=0x800000\ninsertion="
                           "same\n"), out + text)
    for number, (label, change, expected) in enumerate((
            ("no record of a write", lambda m: (
                m.root / "runs/card/write-anchor-1.txt").unlink(),
             "holds no record of a write of anchor"),
            ("a last write that failed", lambda m: put(
                m.root / "runs/card/write-anchor-2.txt", f"card_sha256="
                f"{sha(image)}\ndiskseq=7\nverdict=FAIL failed_at=0x0\n"),
             "write-anchor-2.txt, the last write of anchor, did not pass"),
            ("a last write of another card image", lambda m: put(
                m.root / "runs/card/write-anchor-2.txt",
                f"card_sha256={'0' * 64}\ndiskseq=7\nverdict=PASS\n"),
             "or was of another card image"),
            ("a write's record cut inside a line", lambda m: put(
                m.root / "runs/card/write-anchor-1.txt",
                f"card_sha256={sha(image)}\ndiskseq=7\nverd"),
             "write-anchor-1.txt does not end its last line"),
            ("a write's record with a line of another form", lambda m: put(
                m.root / "runs/card/write-anchor-1.txt",
                f"card_sha256={sha(image)}\ndiskseq=7\nVerdict=PASS\n"),
             "write-anchor-1.txt line 3 is not of its form"),
            ("a write's record giving a key twice", lambda m: put(
                m.root / "runs/card/write-anchor-1.txt",
                f"card_sha256={sha(image)}\ndiskseq=7\nverdict=PASS\n"
                "verdict=PASS\n"), "write-anchor-1.txt gives verdict twice"),
            ("a card 4 KiB larger than its image", lambda m: put(
                m.disk / "size", f"{SIZE // 512 + 8}\n"), f"image {SIZE}"),
            ("a card 4 KiB smaller than its image", lambda m: put(
                m.disk / "size", f"{SIZE // 512 - 8}\n"), f"image {SIZE}"),
            ("a write and a rewrite of one number", lambda m: put(
                m.root / "runs/card/rewrite-anchor-1.txt",
                f"card_sha256={sha(image)}\ndiskseq=7\ncard_rewrite=passed\n"),
             "holds a write and a rewrite of anchor numbered 1"),
            ("a last rewrite that failed", lambda m: put(
                m.root / "runs/card/rewrite-anchor-2.txt", f"card_sha256="
                f"{sha(image)}\ndiskseq=7\ncard_rewrite=failed "
                "failed_at=0x0\n"),
             "rewrite-anchor-2.txt, the last write of anchor, did not pass"),
            ("a last rewrite with a verdict but no card_rewrite=", lambda m:
             put(m.root / "runs/card/rewrite-anchor-2.txt", f"card_sha256="
                 f"{sha(image)}\ndiskseq=7\nverdict=PASS\n"),
             "rewrite-anchor-2.txt, the last write of anchor, did not pass"))):
        machine = made(f"refused-{number}", change)
        status, out, text = read_back(machine)
        case(f"the read-back refuses {label}, reading nothing", status == 1
             and failures(out) == 1 and expected in out and out.endswith(
                 "FAIL readback image=anchor refused failures=1\n") and not
             text and not machine.reads, out)
    machine, outside = made("link"), put(scratch / "outside.txt", "out\n")
    (machine.root / "runs/card/readback-anchor-1.txt").symlink_to(outside)
    status, out, _ = read_back(machine)
    case("a link planted where the record goes is not followed",
         status == 0 and out.endswith("record=card/readback-anchor-2.txt\n")
         and outside.read_text() == "out\n", out)


def written(scratch, card, pins, case):
    """The write makes an old card card.img, byte for byte and front to
    back, its record made first and the flush before the PASS line; the
    read-back then passes. A short write, a write that fails, and a flush
    that fails each end in FAIL with the offset reached, and the card's
    read-back is then refused. A link where the record goes is not
    followed."""
    image = (card / "card.img").read_bytes()
    old = bytearray((b"an old card's bytes " * (SIZE // 20 + 1))[:SIZE])
    for at in (512, SIZE - 512):  # its primary and backup tables
        old[at:at + 8] = b"EFI PART"
    old[1208:1220] = "bootfs".encode("utf-16-le")  # its second entry's name

    def old_card(label, before=None, **faults):
        """(a machine whose card holds the old one, another's data, changed
        by BEFORE, its dry run made with his word and then FAULTS set; the
        dry run's confirmation, with his word)."""
        machine = Machine(scratch / f"wrote-{label}", card, pins)
        put(machine.stand_in, bytes(old))
        if before:
            before(machine)
        confirm = confirm_of(machine, *WORD)
        machine.faults.update(faults)
        return machine, (confirm, *WORD)

    machine, confirm = old_card("pass")
    status, out = run(machine, "--confirm", *confirm)
    case("the write passes, and says that it flushed", status == 0 and
         re.search(f"\nflushed=yes\nBE_MVP_K3_CARD: PASS write image=anchor "
                   f"bytes={SIZE} sha256={sha(image)} seconds=[0-9.]+ rate="
                   r"[0-9.]+ record=card/write-anchor-1\.txt\n$", out), out)
    case("the old card is now card.img, byte for byte",
         machine.stand_in.read_bytes() == image)
    case("written front to back, in aligned 4 MiB writes",
         machine.writes == list(range(0, SIZE, 4 << 20)))
    case("its record was made before the first byte", list(
        machine.ready) == ["write-anchor-1.txt"] and "\nstarted=" in
        machine.ready["write-anchor-1.txt"] and "verdict" not in
        machine.ready["write-anchor-1.txt"])
    case("the flush came before the PASS line", machine.flushed_before)
    case("the write's record, with what the card held and his word",
         record(machine, "write") == heading("write", image) +
         f"diskseq=7\nconfirm={confirm[0]}\nheld=other\nfirst_use="
         f"human-authorized\nstarted=T\nended=T\nwritten_bytes={SIZE}\n"
         f"written_sha256={sha(image)}\nseconds=N\nrate=N\nflushed=yes\n"
         "verdict=PASS\n", record(machine, "write"))
    status, out = run(machine, command="readback")
    case("the read-back then passes, in the same insertion", status == 0 and
         out.endswith("insertion=same record=card/readback-anchor-1.txt\n"),
         out)
    read, write = os.O_RDONLY | os.O_EXCL | os.O_DIRECT, os.O_RDWR | (
        os.O_EXCL | os.O_DIRECT)
    case("each open exclusive and direct; only the write's to write",
         machine.flags == [read, write, read], machine.flags)
    machine, confirm = old_card("changed", lambda m: recard(
        m, lambda d: put(d / "card.img", image)), change=True)
    status, out = run(machine, "--confirm", *confirm)
    case("card.img changed during the write: FAIL, by the SHA-256 of what "
         "was written", status == 1 and out.endswith(
             "flushed=yes\nreason=the bytes written are not card.json's card"
             "\nBE_MVP_K3_CARD: FAIL write image=anchor failed_at=0x1000000 "
             "record=card/write-anchor-1.txt: the card is not usable; write "
             "it again whole\n"), out)
    for number, (label, faults, at, reason) in enumerate((
            ("a short write", {"short": 4 << 20}, (4 << 20) + 4096,
             "a short write of 4096 of 4194304 bytes"),
            ("a write that fails", {"write": 8 << 20}, 8 << 20,
             "Input/output error"),
            ("a flush that fails", {"flush": True}, SIZE,
             "the flush failed: Input/output error"))):
        machine, confirm = old_card(f"fail-{number}", **faults)
        status, out = run(machine, "--confirm", *confirm)
        data, text = machine.stand_in.read_bytes(), record(machine, "write")
        case(f"{label}: FAIL, with the offset reached", status == 1 and
             out.endswith(f"flushed=no\nreason={reason}\nBE_MVP_K3_CARD: "
                          f"FAIL write image=anchor failed_at={at:#x} record="
                          "card/write-anchor-1.txt: the card is not usable; "
                          "write it again whole\n") and text.endswith(
                 f"written_bytes={at}\nwritten_sha256={sha(image[:at])}\n"
                 f"seconds=N\nrate=N\nflushed=no\nreason={reason}\nverdict="
                 f"FAIL failed_at={at:#x}\n") and data[:at] == image[:at] and
             data[at:] == old[at:], out + text)
        status, out = run(machine, command="readback")
        case(f"{label}: the card's read-back is then refused", status == 1
             and "the last write of anchor, did not pass" in out, out)
    machine, confirm = old_card("vanished", lambda m: recard(
        m, lambda d: None), vanish=True)
    status, out = run(machine, "--confirm", *confirm)
    case("card.img gone after the checks: FAIL, nothing written", status == 1
         and "card.img: No such file or directory\nBE_MVP_K3_CARD: FAIL write "
         "image=anchor failed_at=0x0 " in out and not machine.writes and
         machine.stand_in.read_bytes() == bytes(old), out)
    machine, confirm = old_card("numbers")
    for number in (1, 3):
        put(machine.root / f"runs/card/write-anchor-{number}.txt",
            "verdict=FAIL failed_at=0x0\n")
    status, out = run(machine, "--confirm", *confirm)
    case("a new record's number is one more than the highest there",
         status == 0 and out.endswith("record=card/write-anchor-4.txt\n"),
         out)
    machine, confirm = old_card("link")
    outside = put(scratch / "outside-write.txt", "out\n")
    (machine.root / "runs/card/write-anchor-1.txt").symlink_to(outside)
    status, out = run(machine, "--confirm", *confirm)
    case("a link planted where the write's record goes is not followed",
         status == 0 and out.endswith("record=card/write-anchor-2.txt\n") and
         outside.read_text() == "out\n", out)


def ours_card(be_image="be-mvp-restart-gcc.img"):
    """A card of SIZE bytes that holds a card image of ours as k3-card.py
    makes one: its protective MBR, both GPT tables, and at its offset an
    environment that names BE_IMAGE; zeros elsewhere."""
    sectors, data = SIZE // 512, bytearray(SIZE)
    guid = LAYOUT.disk_guid("restart", SIZE, [sha(b"restart")])
    data[:512] = LAYOUT.protective_mbr(sectors)
    data[512:512 + LAYOUT.TABLE] = LAYOUT.gpt(sectors, guid.bytes_le)
    data[SIZE - LAYOUT.TABLE:] = LAYOUT.gpt(sectors, guid.bytes_le, True)
    data[ENV:ENV + LAYOUT.ENV_SIZE] = LAYOUT.render(
        {"be_image": be_image, "bootcmd": "run be_boot"})
    return data


def resealed(data):
    """DATA with its primary GPT's entries' CRC (of as many entries as its
    header gives, from sector 2) and its header's CRC made right again,
    after a change."""
    count = int.from_bytes(data[512 + 80:512 + 84], "little")
    data[512 + 88:512 + 92] = zlib.crc32(
        data[1024:1024 + count * 128]).to_bytes(4, "little")
    data[512 + 16:512 + 20] = bytes(4)
    data[512 + 16:512 + 20] = zlib.crc32(data[512:512 + 92]).to_bytes(
        4, "little")
    return data


def changed(data, *edits):
    """A copy of DATA with each (offset, bytes) of EDITS."""
    data = bytearray(data)
    for offset, new in edits:
        data[offset:offset + len(new)] = new
    return data


def holds(scratch, card, pins, case):
    """D14. The dry run reads the card's first and last 4 MiB and says
    what it holds: ours, with the staged name that its environment gives;
    blank, each area of 0x00 or 0xff; or other, with its MBR's signature,
    the MBR's used entries' types, and whether it has a GPT and how many
    of its entries are used, and nothing of its names or content. A card
    image of ours with any one of its marks spoilt is other. Another's
    card is refused without his word, and passes with it; so is the write
    that the word was not given to. The write's record says what the card
    held. A card changed after the dry run, in its first 4 MiB alone or
    its last, in the same insertion, is refused by D12, and nothing is
    written; an area that cannot be read is refused, in the dry run and in
    the write."""
    blank, image = bytes(SIZE), (card / "card.img").read_bytes()
    table = changed(blank, (510, b"\x55\xaa"), (450, b"\x0c"),
                    (466, b"\x83"))
    used = resealed(changed(ours_card(), (1024, b"\x01" * 16)))
    version = bytearray(ours_card())
    version[512 + 63] = version[512 + 63] & 0x0F | 0x40
    labelled = changed(bytes((b"an old card's bytes " * (SIZE // 20 + 1))[
        :SIZE]), (1208, "bootfs".encode("utf-16-le")))
    numbers = iter(range(1000))

    def machine_of(data, **faults):
        machine = Machine(scratch / f"holds-{next(numbers)}", card, pins)
        put(machine.stand_in, bytes(data))
        machine.faults.update(faults)
        return machine

    for label, data, line in (
            ("a blank card, of zeros", blank, "holds=blank"),
            ("a blank card, of 0xff", b"\xff" * SIZE, "holds=blank"),
            ("a card of zeros first and 0xff last", bytes(SIZE - AREA) +
             b"\xff" * AREA, "holds=blank"),
            ("a card image of ours", ours_card(),
             "holds=ours be_image=be-mvp-restart-gcc.img"),
            ("zeros but one byte in the last 4 MiB", changed(
                blank, (SIZE - 4096, b"\x01")),
             "holds=other mbr_signature=no mbr_types=none gpt=no"),
            ("a card of one other byte throughout", b"\x5a" * SIZE,
             "holds=other mbr_signature=no mbr_types=none gpt=no"),
            ("a card of an MBR with two partitions", table,
             "holds=other mbr_signature=yes mbr_types=0c,83 gpt=no"),
            ("a card whose GPT has an entry used, its name and content "
             "unsaid", used, "holds=other mbr_signature=yes mbr_types=ee "
             "gpt=yes gpt_used=1"),
            ("a card of another's names and content, unsaid", labelled,
             "holds=other mbr_signature=no mbr_types=none gpt=no"),
            ("ours but its MBR's signature", changed(
                ours_card(), (510, bytes(2))),
             "holds=other mbr_signature=no mbr_types=none gpt=yes "
             "gpt_used=0"),
            ("ours but its MBR's entry of type 0xee", changed(
                ours_card(), (450, b"\x83")),
             "holds=other mbr_signature=yes mbr_types=83 gpt=yes "
             "gpt_used=0"),
            ("ours but its GPT header's CRC", changed(
                ours_card(), (512 + 20, b"\x01")),
             "holds=other mbr_signature=yes mbr_types=ee gpt=no"),
            ("ours but its GPT entries' CRC", changed(
                ours_card(), (1024 + 20, b"\x01")),
             "holds=other mbr_signature=yes mbr_types=ee gpt=yes "
             "gpt_used=0"),
            ("ours but its GPT entries from sector 3", resealed(changed(
                ours_card(), (512 + 72, b"\x03"))),
             "holds=other mbr_signature=yes mbr_types=ee gpt=yes "
             "gpt_used=0"),
            ("ours but 64 GPT entries", resealed(changed(
                ours_card(), (512 + 80, b"\x40"))),
             "holds=other mbr_signature=yes mbr_types=ee gpt=yes "
             "gpt_used=0"),
            ("ours but a disk GUID of version 4", resealed(version),
             "holds=other mbr_signature=yes mbr_types=ee gpt=yes "
             "gpt_used=0"),
            ("ours but its environment's CRC", changed(
                ours_card(), (ENV + 100, b"\x01")),
             "holds=other mbr_signature=yes mbr_types=ee gpt=yes "
             "gpt_used=0"),
            ("ours but a be_image not a staged name", ours_card(
                "be-mvp-restart-gcc.bin"),
             "holds=other mbr_signature=yes mbr_types=ee gpt=yes "
             "gpt_used=0")):
        machine = machine_of(data)
        status, out = run(machine)
        other = line.startswith("holds=other")
        case(f"D14: {label}: `{line}`", f"\nexclusive_open=yes\n{line}\n" in
             out and (status, failures(out)) == ((1, 1) if other else (0, 0))
             and ("failure: D14: the card holds another's data" in out) ==
             other and not any(word in out for word in (
                 "bootfs", "old card")) and untouched(machine, bytes(data)),
             out)

    def written_as(data, held, *word):
        """A write of a card that holds DATA, after its dry run with WORD:
        it passes, and its record says HELD, lines of its own."""
        machine = machine_of(data)
        confirm = confirm_of(machine, *word)
        status, out = run(machine, "--confirm", confirm, *word)
        text = record(machine, "write")
        return status == 0 and machine.stand_in.read_bytes() == image and \
            f"\nconfirm={confirm}\n{held}started=T\n" in text, out + text

    for label, data, held, word in (
            ("ours", ours_card(), "held=ours\nheld_be_image=be-mvp-restart-"
             "gcc.img\n", ()),
            ("blank", blank, "held=blank\n", ()),
            ("another's, with his word", table, "held=other\nfirst_use="
             "human-authorized\n", WORD)):
        case(f"D14: a card that holds {label}: written, its record saying "
             "so", *written_as(data, held, *word))
    machine = machine_of(table)
    status, out = run(machine, *WORD)
    case("D14: another's card with his word: the dry run passes, with his "
         "word in it and in the write's line", status == 0 and
         "\nfirst_use=human-authorized\n" in out and
         " K3_CARD_FIRST_USE=human-authorized\n" in out, out)
    status, out = run(machine, "--confirm", confirm_of(machine, *WORD))
    case("D14: another's card, the write without his word: refused, nothing "
         "written", status == 1 and failures(out) == 1 and
         "failure: D14: the card holds another's data" in out and
         untouched(machine, bytes(table)), out)
    for label, at in (("its first 4 MiB", 0x300000),
                      ("its last 4 MiB", SIZE - 0x100000)):
        machine = machine_of(ours_card())
        confirm = confirm_of(machine)
        data = changed(ours_card(), (at, b"\x5a"))
        put(machine.stand_in, bytes(data))
        status, out = run(machine, "--confirm", confirm)
        case(f"D12: a card changed after the dry run, in {label} alone, the "
             "same insertion: refused, nothing written", status == 1 and
             failures(out) == 1 and "failure: D12: --confirm is not" in out
             and untouched(machine, bytes(data)), out)
    for label, where, faults, reason in (
            ("its first 4 MiB", "first", {"nth_read": 1},
             "Input/output error"),
            ("its last 4 MiB", "last", {"read": SIZE - AREA},
             "Input/output error"),
            ("its last 4 MiB, read short", "last",
             {"short_read": SIZE - AREA}, "a short read of 4096 bytes")):
        machine = machine_of(blank, **faults)
        status, out = run(machine)
        case(f"D14: {label} that cannot be read: the dry run refused",
             status == 1 and failures(out) == 1 and f"failure: D14: the "
             f"card's {where} 4 MiB cannot be read: {reason}" in out and
             "holds=" not in out, out)
    machine = machine_of(blank)
    confirm = confirm_of(machine)
    machine.faults.update(read=SIZE - AREA)
    status, out = run(machine, "--confirm", confirm)
    case("D14: an area that cannot be read at the write: refused, nothing "
         "written", status == 1 and failures(out) == 1 and "failure: D14: "
         "the card's last 4 MiB cannot be read" in out and untouched(
             machine), out)


# The regions in which two of k3-card.py's card images of one size differ.
DIFFER = ("gpt-primary", "env", "fit", "gpt-backup")
# The blocks of 4 MiB in which anchor's card image and restart's differ:
# the first, which holds the primary table and the environment; the
# second, the FIT; and the last, the backup table.
BLOCKS = ((0, 4 << 20), (4 << 20, 4 << 20), (12 << 20, 4 << 20))


def source_of(scratch, name, size, byte):
    """The card directory NAME/restart/ under SCRATCH, of a card of SIZE
    bytes: anchor's card image but DIFFER's regions, which hold BYTE."""
    directory = scratch / name / "restart"
    card_directory(directory, "restart", size, lambda number, region: (
        byte if region in DIFFER else number))
    return directory


def rewrites(scratch, card, pins, case):
    """A card that holds restart's card image is given anchor's, of its
    size, by the blocks in which the two differ: the dry run prints them,
    the estimate, and the confirmation, and touches nothing; the rewrite
    makes its record, reads those blocks and finds them restart's, writes
    anchor's, the backup table last, flushes, reads the whole card back,
    and finds it anchor's, in that order and before its PASS line; a
    later read-back takes the rewrite for the card's write. Nothing is
    written, and the record says why (refused), for a card that holds
    another image of ours, anchor's already, or none of ours, for a read
    that fails, and for --from's card.img changed after the blocks were
    compared. card_rewrite=failed, with where, for a short write, a write
    or a flush that fails, anchor's card.img changed or gone, a block that
    the device loses, a card that differs from restart's outside the
    blocks, and a read of the whole card that fails; the card's read-back
    is then refused. Nothing is read or written, and no record made, for
    --from of another size, of --card's card image, not of its form, or
    not pinned; a wrong or stale confirmation, or the write's; a card
    changed at the open; a lock held; a record that cannot be made; a
    caller of uid 0."""
    image = (card / "card.img").read_bytes()
    old_directory = source_of(scratch, "card-a", SIZE, 0xA5)
    old = (old_directory / "card.img").read_bytes()
    both = put(scratch / "pins-both.txt", pins.read_text() + (
        f"card restart sha256={sha(old)} bytes={SIZE}\n"))
    confirm = sha("\n".join([
        "anchor", sha(image), "restart", sha(old), BYID, "8:208", str(SIZE),
        SERIAL, "7"]).encode())[:12]
    regions = "".join(f"region={name} equal\n"
                      for name, _, _ in LAYOUT.regions(SIZE))

    def ready(label, change=None, data=old, own=False):
        """A machine whose card holds DATA, to be given anchor's card image
        from restart's, both pinned, changed by CHANGE; with OWN, --from is
        a copy of restart's card directory of its own."""
        machine = Machine(scratch / f"rewrite-{label}", card, both)
        machine.source = old_directory
        if own:
            machine.source = machine.root / "from" / "restart"
            shutil.copytree(old_directory, machine.source)
        put(machine.stand_in, data)
        if change:
            change(machine)
        return machine

    def confirm_of_rewrite(machine):
        status, out = run(machine, command="rewrite")
        return out.rsplit("confirm=", 1)[1].strip() if status == 0 else ""

    def untouched_card(machine, data=old):
        """Whether MACHINE's card still holds DATA, with nothing written."""
        return machine.stand_in.read_bytes() == data and not machine.writes

    machine = ready("pass")
    status, out = run(machine, command="rewrite")
    case("the rewrite's dry run passes", status == 0 and out.endswith(
        f"BE_MVP_K3_CARD: PASS rewrite-dry-run image=anchor from=restart "
        f"blocks=3 confirm={confirm}\n"), out)
    case("it prints the reader's facts, as the write's dry run does", (
        "BE_MVP_K3_CARD: dry run of a rewrite, nothing is written\nreader="
        f"{BYID}\nnode=/dev/sdz dev=8:208 diskseq=7\nudev: ID_BUS=usb "
        f"ID_VENDOR_ID=0bda ID_MODEL_ID=0158 ID_SERIAL={SERIAL}\nremovable=1 "
        f"ro=0 logical_block=512 size={SIZE}\npartitions=sdz1\n"
        "exclusive_open=yes\n") in out)
    case("it prints both card images, the blocks that differ (the first "
         "two and the last), and the estimate", (
             f"\nimage=anchor sitting=second bytes={SIZE} sha256={sha(image)}"
             f"\nfrom=restart sha256={sha(old)}\nwould compare these blocks "
             "of the card with restart's card image, write anchor's, in "
             "this order, then flush, and read the whole card back:\n" +
             "".join(f"  {offset:#012x}-{offset + length - 1:#012x} sha256="
                     f"{sha(image[offset:offset + length])} from_sha256="
                     f"{sha(old[offset:offset + length])}\n"
                     for offset, length in BLOCKS) + "estimate: read-back "
             "0.0 min at 90 MB/s, 0.0 min at 35 MB/s\n") in out)
    case("the rewrite's command line", "\nrewrite: " + shlex.join([
        str(TOOLS.parent / "mvp"), "k3-card-rewrite", "K3_CARD_IMAGE=anchor",
        "K3_CARD_FROM=restart", f"K3_CARD_BYTES={SIZE}",
        f"K3_CARD_DEVICE={BYID}",
        f"K3_RUN_ROOT={machine.root / 'runs'}",
        f"K3_CARD_CONFIRM={confirm}"]) + "\n" in out)
    case("the dry run reads and writes nothing of the card, and makes no "
         "record", untouched_card(machine) and not machine.reads and not
         list((machine.root / "runs").glob("card/*")))
    status, out = run(machine, "--confirm", confirm, command="rewrite")
    case("the rewrite passes", status == 0 and out == (
        f"BE_MVP_K3_CARD: rewriting the card in {BYID}, of restart, to "
        f"anchor: 3 blocks, then the whole card read back, {SIZE} bytes\n"
        "from_blocks=equal\nflushed=yes\n" + regions +
        f"BE_MVP_K3_CARD: PASS rewrite image=anchor from=restart blocks=3 "
        f"bytes={SIZE} sha256={sha(image)} record=card/rewrite-anchor-1.txt"
        "\n"), out)
    case("the card now holds anchor's card image, byte for byte",
         machine.stand_in.read_bytes() == image)
    case("the blocks read and found restart's, then written, the backup "
         "table last, flushed, and then the whole card read", machine.events
         == [("read", offset) for offset, _ in BLOCKS] + [
             ("write", offset) for offset, _ in BLOCKS] + [("flush",)] + [
             ("read", offset) for offset in range(0, SIZE, 4 << 20)],
         machine.events)
    case("its record was made before the card's first read", list(
        machine.ready) == ["rewrite-anchor-1.txt"] and "\nstarted=" in
        machine.ready["rewrite-anchor-1.txt"] and "from_blocks" not in
        machine.ready["rewrite-anchor-1.txt"])
    case("the flush came before the PASS line", machine.flushed_before)
    text = record(machine, "rewrite")
    case("the rewrite's record", text == heading("rewrite", image).replace(
        f"card_sha256={sha(image)}\n", "") + (
            f"diskseq=7\nfrom=restart\nfrom_sha256={sha(old)}\nblocks=0x0 "
            f"0x400000 0xc00000\nconfirm={confirm}\nstarted=T\nfrom_blocks="
            f"equal\nwritten_bytes={12 << 20}\nflushed=yes\nread_bytes="
            f"{SIZE}\n" + regions + f"card_sha256={sha(image)}\nutc=T\n"
            "card_rewrite=passed\n"), text)
    read, write = os.O_RDONLY | os.O_EXCL | os.O_DIRECT, os.O_RDWR | (
        os.O_EXCL | os.O_DIRECT)
    case("each open exclusive and direct; only the rewrite's to write",
         machine.flags == [read, write], machine.flags)
    status, out = run(machine, command="readback")
    text = record(machine, "readback")
    case("a later read-back of anchor takes the rewrite for its write",
         status == 0 and out.endswith("insertion=same record=card/readback-"
                                      "anchor-1.txt\n") and "\nwrite_record="
         "rewrite-anchor-1.txt\ndiskseq_at_write=7\n" in text, out + text)

    machine = ready("numbers", lambda m: [put(
        m.root / f"runs/card/write-anchor-{number}.txt",
        "diskseq=6\nverdict=FAIL failed_at=0x0\n") for number in (1, 3)])
    status, out = run(machine, "--confirm", confirm_of_rewrite(machine),
                      command="rewrite")
    case("a rewrite's number is one more than the highest of the image's "
         "writes and rewrites", status == 0 and out.endswith(
             "record=card/rewrite-anchor-4.txt\n"), out)
    status, out = run(machine, command="readback")
    case("the read-back takes the newest of the writes and rewrites",
         status == 0 and "\nwrite_record=rewrite-anchor-4.txt\n" in record(
             machine, "readback"), out)
    for label, digests in (("anchor's", ("0" * 64, sha(old))),
                           ("restart's", (sha(image), "0" * 64))):
        try:
            TOOL.differing(card / "card.img", old_directory / "card.img",
                           SIZE, digests)
            found = ""
        except TOOL.Refused as error:
            found = str(error)
        case(f"the blocks are refused if {label} card image is no longer "
             "the one checked", found == "a card image changed after its "
             "checks", found)

    other = source_of(scratch, "card-b", SIZE, 0x5A)
    flipped = bytearray(old)
    flipped[9 << 20] ^= 0xFF
    # Each rewrite that the card's blocks refuse, with nothing written and
    # the record saying why: (name, the card's data, the machine's faults,
    # and where.)
    for number, (name, data, faults, own, where, reason) in enumerate((
            ("a card that holds another image of ours", (
                other / "card.img").read_bytes(), {}, False,
             "from_blocks=differ first=0x200", None),
            ("a card that holds anchor's card image already", image, {},
             False, "from_blocks=differ first=0x200", None),
            ("a card that holds none of ours", bytes(SIZE), {}, False,
             "from_blocks=differ first=0x0", None),
            ("a read of the blocks that fails", old, {"read": 4 << 20},
             False, "from_blocks=unread failed_at=0x400000",
             "Input/output error"),
            ("a short read of the blocks", old, {"short_read": 12 << 20},
             False, "from_blocks=unread failed_at=0xc00000",
             "a short read of 4096 bytes"),
            ("--from's card.img changed after the blocks were compared",
             old, {"change_from": True}, True,
             "from_blocks=unread failed_at=0x0", "--from's card.img "
             "changed after its blocks were compared"))):
        machine = ready(f"refused-{number}", data=data, own=own)
        confirmation = confirm_of_rewrite(machine)
        machine.faults.update(faults)
        status, out = run(machine, "--confirm", confirmation,
                          command="rewrite")
        text = record(machine, "rewrite")
        lines = [where.split(" ", 1)[0] if reason else where] + (
            [f"reason={reason}"] if reason else [])
        case(f"{name}: refused, nothing written, the record saying why",
             status == 1 and untouched_card(machine, data) and
             text.endswith("started=T\n" + "".join(
                 f"{line}\n" for line in lines) + "utc=T\ncard_rewrite="
                 "refused\n") and out.endswith(
                     f"FAIL rewrite image=anchor from=restart {where} "
                     "record=card/rewrite-anchor-1.txt: " + (
                         "the blocks could not be compared; nothing was "
                         "written" if "unread" in where else "the card does "
                         "not hold restart's card image; nothing was "
                         "written") + "\n"), out + text)

    # Each rewrite that fails after the blocks were found restart's:
    # (name, the faults, the card's data, where, the reason, the bytes
    # written, and whether it flushed); anchor's card.img is the machine's
    # own copy.
    for number, (name, faults, data, where, reason, done, flushed) in \
            enumerate((
                ("a short write", {"short": 4 << 20}, old,
                 f"failed_at={(4 << 20) + 4096:#x}",
                 "a short write of 4096 of 4194304 bytes",
                 (4 << 20) + 4096, "no"),
                ("a write that fails", {"write": 12 << 20}, old,
                 "failed_at=0xc00000", "Input/output error", 8 << 20,
                 "no"),
                ("a flush that fails", {"flush": True}, old,
                 f"failed_at={SIZE:#x}",
                 "the flush failed: Input/output error", 12 << 20, "no"),
                ("anchor's card.img changed after the blocks were compared",
                 {"change": True}, old, "failed_at=0xc00000",
                 "card.img changed after its blocks were compared",
                 8 << 20, "no"),
                ("a block that the device loses", {"drop": 4 << 20}, old,
                 "first_difference=0x700000 region=fit", None, 12 << 20,
                 "yes"),
                ("a card that differs from restart's outside the blocks",
                 {}, bytes(flipped), "first_difference=0x900000 "
                 "region=uboot", None, 12 << 20, "yes"),
                ("a read of the whole card that fails", {"nth_read": 5},
                 old, "failed_at=0x400000", "Input/output error", 12 << 20,
                 "yes"))):
        machine = ready(f"failed-{number}", lambda m: recard(
            m, lambda d: put(d / "card.img", image)), data=data)
        confirmation = confirm_of_rewrite(machine)
        machine.faults.update(faults)
        status, out = run(machine, "--confirm", confirmation,
                          command="rewrite")
        text = record(machine, "rewrite")
        case(f"{name}: card_rewrite=failed, with where", status == 1 and
             f"\nwritten_bytes={done}\nflushed={flushed}\n" in text and (
                 reason is None or f"\nreason={reason}\n" in text) and
             text.endswith(f"utc=T\ncard_rewrite=failed {where}\n") and
             out.endswith(f"FAIL rewrite image=anchor from=restart {where} "
                          "record=card/rewrite-anchor-1.txt: the card is "
                          "not usable; write it again whole\n"), out + text)
        machine.args["--card"] = card
        status, out = run(machine, command="readback")
        case(f"{name}: the card's read-back is then refused", status == 1
             and "rewrite-anchor-1.txt, the last write of anchor, did not "
             "pass" in out and failures(out) == 1, out)
    machine = ready("vanished", lambda m: recard(m, lambda d: None))
    confirmation = confirm_of_rewrite(machine)
    machine.faults["vanish"] = True
    status, out = run(machine, "--confirm", confirmation, command="rewrite")
    case("anchor's card.img gone after the checks: card_rewrite=failed, "
         "nothing written", status == 1 and "\nreason=" in record(
             machine, "rewrite") and out.endswith(
                 "FAIL rewrite image=anchor from=restart failed_at=0x0 "
                 "record=card/rewrite-anchor-1.txt: the card is not usable; "
                 "write it again whole\n") and untouched_card(machine), out)

    def no_record(machine):
        return not list((machine.root / "runs").glob("card/rewrite-*"))

    larger = source_of(scratch, "card-d", 2 * SIZE, 0xA5)
    two_sizes = put(scratch / "pins-two-sizes.txt", both.read_text() + (
        f"card restart sha256={sha((larger / 'card.img').read_bytes())} "
        f"bytes={2 * SIZE}\n"))

    # Each rewrite refused before the card is opened to write, with no
    # record: (name, the change after the dry run, the confirmation if not
    # the dry run's, or a function of the machine that gives it, what the
    # failures say, and their count).
    for number, (name, change, given, expected, count) in enumerate((
            ("--from of another size, pinned at it", lambda m: (
                setattr(m, "source", larger), m.args.update(
                    {"--sitting-pins": two_sizes})),
             None, f"D13: --from's card image is {2 * SIZE} bytes, --card's "
             f"{SIZE}", 1),
            ("--from of --card's card image", lambda m: setattr(
                m, "source", card), None, "D13: --from's card image is "
             "--card's: nothing differs", 1),
            ("--from not of its form", lambda m: setattr(m, "source", (
                lambda d: (shutil.copytree(old_directory, d), flip(
                    d / "card.img", 0), d)[-1])(m.root / "from-e" /
                                                "restart")),
             None, "D13: --from: card.img is not the card", 1),
            ("--from not pinned", lambda m: m.args.update(
                {"--sitting-pins": pins}), None, "D13: --from: ", 1),
            ("a wrong confirmation", None, "0" * 12,
             "D12: --confirm is not the confirmation of this rewrite", 1),
            ("the write's confirmation for anchor", None,
             lambda m: confirm_of(m, *WORD),
             "D12: --confirm is not the confirmation of this rewrite", 1),
            ("a confirmation from before the card was put in again",
             lambda m: (put(m.disk / "diskseq", "8\n"), setattr(m, "seq",
                                                                8)),
             None, "D12: --confirm is not the confirmation of this rewrite",
             1),
            ("the card changed between the checks and the open",
             lambda m: setattr(m, "seq", 8), None,
             "D9: the card was changed: make the dry run again", 1),
            ("another program holds the card's lock", hold, None,
             "D9: another program holds the lock of /dev/sdz", 1),
            ("the record cannot be made", lambda m: m.faults.update(
                records=True), None, "D11: [Errno 20] Not a directory", 1),
            ("the caller is root", lambda m: setattr(m, "caller", 0), None,
             "the caller is root", 1))):
        machine = ready(f"confirmed-{number}")
        confirmation = confirm_of_rewrite(machine)
        if callable(given):
            confirmation = given(machine)
        elif given:
            confirmation = given
        if change:
            change(machine)
        machine.reads = 0
        status, out = run(machine, "--confirm", confirmation,
                          command="rewrite")
        case(f"{name}: the rewrite refused, nothing read or written, no "
             "record", status == 1 and failures(out) == count and
             f"\nfailure: {expected}" in "\n" + out and out.endswith(
                 f" refused failures={count}\n") and untouched_card(machine)
             and not machine.reads and no_record(machine), out)


def main(argv):
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--scratch", type=pathlib.Path, required=True)
    scratch = parser.parse_args(argv[1:]).scratch.resolve()
    shutil.rmtree(scratch, ignore_errors=True)
    scratch.mkdir(parents=True)
    results = []

    def case(name, condition, detail=""):
        results.append(bool(condition))
        print(f"{'ok  ' if condition else 'FAIL'} {name}")
        if not condition and detail:
            print(detail, end="")

    case("DIR's file system takes O_DIRECT", direct(scratch))
    card, pins = make_card(scratch)
    dry_run(scratch, card, pins, case)
    writes(scratch, card, pins, case)
    alone(scratch, card, pins, case)
    readbacks(scratch, card, pins, case)
    written(scratch, card, pins, case)
    holds(scratch, card, pins, case)
    rewrites(scratch, card, pins, case)
    confirm = confirm_of(Machine(scratch / "confirmation", card, pins))
    source = source_of(scratch, "card-refusals", SIZE, 0xA5)
    for number, (name, change, expected, *count) in enumerate(REFUSALS):
        machine = Machine(scratch / f"refusal-{number}", card, pins)
        change(machine)
        status, out = run(machine)
        count = count[0] if count else 1
        case(name, status == 1 and failures(out) == count and out.endswith(
            f"FAIL dry-run image={machine.args['--card'].name} refused "
            f"failures={count}\n") and all(text in out for text in (
                expected if isinstance(expected, tuple) else (expected,))),
             out)
        # The write with the confirmation of a sound card is refused for
        # the same failures (the rule's file is the dry run's alone), and
        # so is the rewrite's dry run.
        listed = {line for line in out.splitlines() if line.startswith(
            "failure: ") and not line.startswith("failure: rule: ")}
        if listed:
            status, out = run(machine, "--confirm", confirm)
            case(f"{name}: the write, refused too, with nothing written",
                 status == 1 and listed <= set(out.splitlines()) and
                 " refused failures=" in out and untouched(machine), out)
            machine.source = source
            status, out = run(machine, command="rewrite")
            case(f"{name}: the rewrite's dry run, refused too, with nothing "
                 "written", status == 1 and listed <= set(out.splitlines())
                 and " refused failures=" in out and untouched(machine), out)
    machine = Machine(scratch / "two-sizes", card, put(
        scratch / "pins-anchor-two-sizes.txt", pins.read_text() + (
            f"card anchor sha256={'0' * 64} bytes={2 * SIZE}\n")))
    case("the dry run passes with a `card anchor` line for each of two "
         "sizes", run(machine)[0] == 0)
    for facts, account in (({"serial": 'Card"0'}, "tester"),
                           ({"serial": "Card\n0"}, "tester"),
                           ({}, "tes ter")):
        try:
            TOOL.access_rule({"serial": SERIAL, "vendor": "0bda",
                              "model": "0158", **facts}, account)
            refused = False
        except TOOL.Refused:
            refused = True
        case(f"the rule refuses {facts or account!r}", refused)
    shutil.rmtree(scratch, ignore_errors=True)
    failed = results.count(False)
    print(f"BE_MVP_K3_CARD_DEVICE_TEST: {'FAIL' if failed else 'PASS'} "
          f"cases={len(results)}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
