#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
#
# Host self-test of tools/k3-make-partition.sh (planning/mvp-m5-plan.md, Q1)
# without root and without a block device. The tool runs against the
# commands of fake-partition-tools/bin/, first on PATH, which answer from a
# synthetic K3 COM260 NVMe (fake-partition-tools/k3-nvme.json: the board's
# layout with invented UUIDs and serial) and log every command that changes
# something to calls.log. Each case runs on a fresh copy of the fixture,
# with K3MP_ROOT its tree and, unless the case says otherwise,
# K3MP_FAKE_ROOT_OK=1, and checks the exit status, the lines that matter,
# and calls.log: empty after every dry run, refusal, and usage error, and
# for each --apply exactly a golden file of fake-partition-tools/ (lines
# starting with # are not compared). The cases:
#
#   dry-run              exit 0: the plan (partition 3 shrunk to 829044736
#                        sectors, new partition 6 at 834166784 for 2097152,
#                        between partitions 3 and 4, be_part=6, the resize
#                        by 1140850688 bytes), the --ack string, `DRY RUN:
#                        nothing was written`, no call, the backup
#                        directory still empty
#   refuse-*             exit 3, the reason listed, no call: a wrong
#                        --source-uuid, a wrong --source-label, --disk
#                        /dev/nvme0n1 (not by-id), the source mounted, the
#                        kernel's view of partition 3 not the table's, the
#                        label beryllium already on partition 2, a wrong
#                        --expect-serial with --apply, --apply without
#                        --ack, --apply with a wrong --ack (a missing or
#                        wrong --ack is precondition 11, exit 3, so a run
#                        lists it with every other failure), --backup-dir
#                        on the source, --apply without root, a wrong
#                        UUID and label at once (both listed), and the
#                        backup directory holding a planted link (not
#                        empty; its target untouched), group-writable, a
#                        symbolic link, or under a group-writable
#                        non-sticky directory (row C of the RC3 snapshot
#                        reviews)
#   accept-backup-under-sticky-parent  the backup directory under a sticky
#                        1777 directory, as /tmp is: the dry run accepts it
#   apply                exit 0 although the mounted reference partition
#                        shows the state flags needs_recovery and
#                        orphan_present and the new filesystem neither (as
#                        the board did on 2026-10-30), calls.log is
#                        expected-calls.txt, the
#                        backup directory holds every record and a
#                        SHA256SUMS that verifies, sfdisk-dump.after.txt
#                        holds partition 3 shrunk and partition 6, and the
#                        summary names partition 6 and be_part=6
#   feature-mismatch     the new filesystem has one more feature: exit 5,
#                        the feature named, calls.log is expected-calls.txt
#                        (no partition is ever deleted)
#   feature-allowed      the same with --allow-feature-mismatch: exit 0
#   stop-backup-link-planted-<record>  the fake dd plants <record> as a
#                        link to a victim after the check, once the primary
#                        GPT copy is written: exit 6 in step 1 (dd conv=excl
#                        for gpt-backup.before.bin, the exclusive
#                        redirection for blkid.before.txt), the victim and
#                        the link unchanged, no table or filesystem write
#   resize-fails         btrfs filesystem resize fails: exit 6, the table
#                        unchanged, calls.log is
#                        expected-calls-resize-fails.txt (umount, then no
#                        sfdisk write)
#   kernel-stale         partx -u leaves the kernel's size: exit 6, a reboot
#                        named, the restore command printed, no mkfs.ext4
#   identity-changed     mkfs.ext4 also relabels partition 2 (a write to the
#                        wrong device): exit 6, partition 2 named
#   dry-run-non-root     no K3MP_FAKE_ROOT_OK: exit 4, the root-only reads
#                        listed, no call
#   usage                an unknown option, an option twice, a missing
#                        required option, and K3MP_FAKE_ROOT_OK without
#                        K3MP_ROOT: each exit 2, no call
#
# The online form's cases run on the second board's layout (the fixture
# patched: partitions 4 and 5 gone, partition 3 to 7 sectors before the
# last usable sector, mounted at /, /home, and /var; the reference
# partition 2, the backups on it), with --online and --reference-part 2:
#
#   dry-run-online       exit 0: the mounts, the kernel's view, and the
#                        error counters among the facts; partition 3 shrunk
#                        to 969553920 sectors, partition 4 at 974675968 for
#                        2097167 (the 7 free sectors taken: none left for
#                        systemd-repart), the resize by 1140854784 bytes on
#                        /, the scrub, the online --ack, no call
#   dry-run-online-wide-gap  a gap of 2 GiB after partition 3: partition 4
#                        ends where partition 3 ends, the gap after it; the
#                        filesystem shrinks by partition 3's 2097159
#                        sectors rounded up to 4 KiB, plus 64 MiB
#   dry-run-online-non-root  no K3MP_FAKE_ROOT_OK: exit 4, btrfs device
#                        stats listed among the skipped reads
#   apply-online         exit 0, calls.log is expected-calls-online.txt
#                        (the scrub twice, the resize on /, no mount), the
#                        scrub's and device stats' records and a SHA256SUMS
#                        that verifies, partition 4 in sfdisk-dump.after.txt,
#                        the summary's scrub and next boot
#   online-*             exit 3, the reason listed, no call: partition 3 not
#                        mounted; mounted, without --online; not mounted at
#                        /; a mount not btrfs; a mount read-only in its
#                        options, or in its superblock's; a holder; the
#                        kernel's view with a second device, another label,
#                        a balance running, or no exclusive_operation file;
#                        a swap file on partition 3, partition 3 as swap, a
#                        swap file findmnt cannot place, no /proc/swaps,
#                        a /proc/swaps without its header line;
#                        device stats with an error, a counter missing, or
#                        another device's path; a gap of 4096 sectors after
#                        partition 3; --apply with the offline --ack;
#                        partition 3's start in /sys not the table's; no
#                        device for the backup directory (findmnt -T fails)
#   online-scrub-*, online-mounts-changed, online-size, online-grow,
#   online-restore-fails, online-append-fails, online-append-written,
#   online-start-new, online-stale, online-unknown
#                        exit 6: the scrub exits 3, counts an uncorrectable
#                        error, or prints no verify_errors (each at step 2,
#                        nothing resized, the table unwritten); the second
#                        scrub counts a checksum error (step 6: no word of a
#                        boot); the resize adds a mount, or takes 4 KiB more
#                        (step 4, the table unwritten); the filesystem grows
#                        as sfdisk -N runs (step 4: the table written back,
#                        the kernel's size too; or that write fails, and no
#                        word of a boot); sfdisk --append fails before or
#                        after it writes, or partition 4's start in /sys is
#                        not the table's; partx -u leaves the kernel's size
#                        (step 4: no restore, the size fits); --append
#                        writes, fails, and --verify fails (the table
#                        unknown): each with the table read back and named,
#                        and the state's words
#   lint                 `shellcheck -s bash` of the tool, this test, and the
#                        wrappers (skipped, and said, when it is absent)
#
#   test-k3-make-partition.sh [OUT]   (default build/mvp/test-k3-make-partition)
set -euo pipefail
export LC_ALL=C

# The tool refuses its test-only hooks as root, so the self-test cannot run
# as root. The clean evaluator (tools/evaluator/Containerfile) runs `check`
# as root inside its user namespace; there the self-test is skipped and says
# so, as the lock's host-only roles are (the tool is the human's host-run
# maintenance tool). Root anywhere else is an error, not a skip.
if [ "$(id -u)" = 0 ]; then
	if [ -f /etc/mvp-evaluator-rpms.txt ]; then
		printf 'k3-make-partition self-test: SKIPPED (root inside the clean evaluator; the tool refuses its test-only hooks as root; run the self-test on the host as a user)\n'
		exit 0
	fi
	printf 'k3-make-partition self-test: FAIL (running as root; the tool refuses its test-only hooks as root)\n' >&2
	exit 1
fi

here=$(cd -- "$(dirname -- "$0")" && pwd -P)
mvp_dir=$(dirname -- "$here")
repo_root=$(dirname -- "$mvp_dir")
tool=$mvp_dir/tools/k3-make-partition.sh
fakes=$here/fake-partition-tools
fake=$fakes/fake-partition-tools.py
python=${PYTHON:-python3}
out=${1:-$repo_root/build/mvp/test-k3-make-partition}
unset K3MP_ROOT K3MP_FAKE_ROOT_OK K3MP_FAKE_STATE
mkdir -p -- "$out"
out=$(cd -- "$out" && pwd -P)

disk=/dev/disk/by-id/nvme-WD_Red_SN700_500GB_FAKE0000SERIAL
uuid=33333333-4444-4555-8666-000000000003
ack="I accept shrinking $disk-part3 by 1 GiB"
base=(--disk "$disk" --source-part 3 --source-uuid "$uuid" --source-label fedora)
identity=(--expect-model 'WD Red SN700 500GB' --expect-serial FAKE0000SERIAL
	--expect-size-bytes 500107862016)

cases=0
failed=0
name=
case_dir=
backup=
status=
problems=()

# begin NAME [PATCH...]: a case on a fresh copy of the fixture, each PATCH
# (a JSON merge patch) applied in order, with an empty backup directory.
begin() {
	local patch

	name=$1
	shift
	problems=()
	case_dir=$out/k3mp-$name
	rm -rf -- "$case_dir"
	mkdir -p -- "$case_dir/state" "$case_dir/root"
	cp -- "$fakes/k3-nvme.json" "$case_dir/state/state.json"
	for patch in "$@"; do
		"$python" -B "$fake" patch "$case_dir/state" "$patch"
	done
	K3MP_ROOT=$case_dir/root "$python" -B "$fake" setup "$case_dir/state"
	backup=$case_dir/root/var/k3mp-backup
	mkdir -p -- "$backup"
}

# run_tool [VAR=VALUE ...] -- ARG...: the tool on the case's fixture.
run_tool() {
	local -a settings=()

	while [ "$1" != -- ]; do
		settings+=("$1")
		shift
	done
	shift
	set +e
	env PATH="$fakes/bin:$PATH" K3MP_ROOT="$case_dir/root" \
		K3MP_FAKE_STATE="$case_dir/state" "${settings[@]}" "$tool" "$@" \
		>"$case_dir/output.txt" 2>&1
	status=$?
	set -e
}

problem() {
	problems+=("$*")
}

expect_status() {
	[ "$status" = "$1" ] || problem "exit $status, expected $1"
}

expect_output() {
	grep -q -F -- "$1" "$case_dir/output.txt" || problem "no output line holds: $1"
}

expect_no_calls() {
	[ ! -s "$case_dir/state/calls.log" ] ||
		problem "calls.log is not empty: $(head -n 1 -- "$case_dir/state/calls.log")"
}

# expect_calls GOLDEN: calls.log, mktemp's suffix as XXXXXX, is GOLDEN
# without its # lines.
expect_calls() {
	if ! diff -u <(grep -v '^#' -- "$fakes/$1") \
		<(sed 's/k3-make-partition\.[A-Za-z0-9]\{6\}/k3-make-partition.XXXXXX/g' \
			-- "$case_dir/state/calls.log" 2>/dev/null) >"$case_dir/calls.diff"; then
		problem "calls.log is not $1: $case_dir/calls.diff"
	fi
}

refused() {
	local reason

	expect_status 3
	for reason in "$@"; do
		expect_output "REFUSED $reason"
	done
	expect_no_calls
}

end() {
	cases=$((cases + 1))
	if [ "${#problems[@]}" = 0 ]; then
		printf 'PASS %s\n' "$name"
		return
	fi
	failed=$((failed + 1))
	printf 'FAIL %s\n' "$name"
	printf '  %s\n' "${problems[@]}"
	sed 's/^/  | /' -- "$case_dir/output.txt"
}

begin dry-run
run_tool K3MP_FAKE_ROOT_OK=1 -- "${base[@]}" "${identity[@]}" --backup-dir "$backup"
expect_status 0
expect_output 'partition 3 after   start 5122048 size 829044736 end 834166783 (395.32 GiB)'
expect_output 'new partition 6     start 834166784 size 2097152 end 836263935 (1.00 GiB), 1 MiB aligned'
expect_output 'partition 6 is GPT entry 6, the first free entry; on disk it lies between partition 3 and partition 4 (start 836263936)'
expect_output 'be_part=6'
expect_output 'btrfs filesystem resize 1:-1140850688 '
expect_output "ack: $ack"
expect_output 'BE_MVP_K3_PARTITION: DRY RUN: nothing was written'
expect_no_calls
[ -z "$(find "$backup" -mindepth 1)" ] || problem "the dry run wrote into the backup directory"
end

begin refuse-uuid
run_tool K3MP_FAKE_ROOT_OK=1 -- --disk "$disk" --source-part 3 \
	--source-uuid 33333333-4444-4555-8666-00000000000f --source-label fedora
refused "(5) partition 3's filesystem UUID is $uuid, not the expected 33333333-4444-4555-8666-00000000000f"
end

begin refuse-label
run_tool K3MP_FAKE_ROOT_OK=1 -- --disk "$disk" --source-part 3 \
	--source-uuid "$uuid" --source-label fedora45
refused "(5) partition 3's filesystem label is 'fedora', not the expected 'fedora45'"
end

begin refuse-not-by-id
run_tool K3MP_FAKE_ROOT_OK=1 -- --disk /dev/nvme0n1 --source-part 3 \
	--source-uuid "$uuid" --source-label fedora
refused "(3) --disk /dev/nvme0n1 is not a /dev/disk/by-id/ name"
end

begin refuse-mounted '{"mounts": {"3": ["/mnt/f44"]}}'
run_tool K3MP_FAKE_ROOT_OK=1 -- "${base[@]}"
refused "(5) partition 3 is mounted at /mnt/f44"
end

begin refuse-kernel-view '{"kernel": {"3": 829044736}}'
run_tool K3MP_FAKE_ROOT_OK=1 -- "${base[@]}"
refused "(4) the kernel's partitions (lsblk) are not the table's; reboot, or find out why, first"
end

begin refuse-label-taken '{"filesystems": {"2": {"label": "beryllium"}}}'
run_tool K3MP_FAKE_ROOT_OK=1 -- "${base[@]}"
refused "(8) a filesystem labelled beryllium exists: $case_dir/root/dev/nvme0n1p2"
end

begin refuse-serial
run_tool K3MP_FAKE_ROOT_OK=1 -- "${base[@]}" --expect-model 'WD Red SN700 500GB' \
	--expect-serial FAKE0000SERIAX --expect-size-bytes 500107862016 \
	--backup-dir "$backup" --ack "$ack" --apply
refused "(3) the disk's serial is 'FAKE0000SERIAL', not the expected 'FAKE0000SERIAX'"
end

begin refuse-no-ack
run_tool K3MP_FAKE_ROOT_OK=1 -- "${base[@]}" "${identity[@]}" \
	--backup-dir "$backup" --apply
refused "(11) --apply needs --ack '$ack'"
end

begin refuse-wrong-ack
run_tool K3MP_FAKE_ROOT_OK=1 -- "${base[@]}" "${identity[@]}" \
	--backup-dir "$backup" --ack "I accept shrinking $disk-part3 by 2 GiB" --apply
refused "(11) --ack is not exactly '$ack'"
end

begin refuse-backup-on-source '{"backup_on": "3"}'
run_tool K3MP_FAKE_ROOT_OK=1 -- "${base[@]}" "${identity[@]}" \
	--backup-dir "$backup" --ack "$ack" --apply
refused "(11) --backup-dir $backup is on the source partition"
end

begin refuse-not-root
run_tool -- "${base[@]}" "${identity[@]}" --backup-dir "$backup" --ack "$ack" --apply
refused "(1) --apply needs root: run it with sudo"
end

begin refuse-two
run_tool K3MP_FAKE_ROOT_OK=1 -- --disk "$disk" --source-part 3 \
	--source-uuid 33333333-4444-4555-8666-00000000000f --source-label fedora45
refused "(5) partition 3's filesystem UUID is $uuid, not the expected 33333333-4444-4555-8666-00000000000f" \
	"(5) partition 3's filesystem label is 'fedora', not the expected 'fedora45'" \
	"2 failed precondition(s); nothing was written"
end

apply=("${base[@]}" "${identity[@]}" --ack "$ack" --apply)
begin apply
run_tool K3MP_FAKE_ROOT_OK=1 -- "${apply[@]}" --backup-dir "$backup"
expect_status 0
expect_calls expected-calls.txt
expect_output "BE_MVP_K3_PARTITION: DONE partition 6, $disk-part6 -> $case_dir/root/dev/nvme0n1p6: ext4, label beryllium, UUID 66666666-7777-4888-8999-000000000006, start 834166784, 2097152 sectors (1.00 GiB); be_part=6"
for file in sfdisk-dump.before.txt gpt-primary.before.bin \
	gpt-backup.before.bin blkid.before.txt lsblk.before.txt \
	reference-features.txt identity.before.txt sfdisk-dump.after.txt \
	blkid.after.txt lsblk.after.txt identity.after.txt SHA256SUMS; do
	[ -s "$backup/$file" ] || problem "the backup directory has no $file"
done
(cd -- "$backup" && sha256sum --quiet -c SHA256SUMS) >/dev/null 2>&1 ||
	problem "SHA256SUMS does not verify"
cmp -s -- "$backup/identity.before.txt" "$backup/identity.after.txt" ||
	problem "identity.after.txt differs from identity.before.txt"
grep -q -x -F "$case_dir/root$disk-part3 : start=     5122048, size=   829044736, type=0FC63DAF-8483-4772-8E79-3D69D8477DE4, uuid=11111111-2222-4333-8444-000000000003, name=\"p.lxroot\"" \
	-- "$backup/sfdisk-dump.after.txt" || problem "sfdisk-dump.after.txt has no shrunken partition 3"
grep -q -x -F "$case_dir/root$disk-part6 : start=   834166784, size=     2097152, type=0FC63DAF-8483-4772-8E79-3D69D8477DE4, uuid=11111111-2222-4333-8444-000000000006, name=\"beryllium\"" \
	-- "$backup/sfdisk-dump.after.txt" || problem "sfdisk-dump.after.txt has no partition 6"
end

# Row C of the RC3 snapshot reviews (2026-11-01): the backup directory
# must be one the caller alone can write into, and every record is
# created exclusively, so a link planted at a record's path, before or
# after the check, is refused and its target left alone.
begin refuse-backup-planted-link
victim=$case_dir/victim.txt
printf 'victim\n' >"$victim"
ln -s -- "$victim" "$backup/sfdisk-dump.before.txt"
run_tool K3MP_FAKE_ROOT_OK=1 -- "${apply[@]}" --backup-dir "$backup"
refused "(11) --backup-dir $backup is not empty"
[ "$(cat "$victim")" = victim ] || problem "the planted link's target was written"
end

begin refuse-backup-group-writable
chmod 0775 -- "$backup"
run_tool K3MP_FAKE_ROOT_OK=1 -- "${apply[@]}" --backup-dir "$backup"
refused "(11) --backup-dir $backup is writable by its group or by others (mode 0775); another writer could plant an entry in it"
end

begin refuse-backup-symlink
rmdir -- "$backup"
mkdir -p -- "$case_dir/elsewhere"
ln -s -- "$case_dir/elsewhere" "$backup"
run_tool K3MP_FAKE_ROOT_OK=1 -- "${apply[@]}" --backup-dir "$backup"
refused "(11) --backup-dir $backup is a symbolic link"
end

begin refuse-backup-parent-writable
chmod 0777 -- "$case_dir/root/var"
run_tool K3MP_FAKE_ROOT_OK=1 -- "${apply[@]}" --backup-dir "$backup"
refused "(11) --backup-dir $backup lies under $case_dir/root/var, writable by its group or by others (mode 0777) and not sticky; another writer could swap a directory on the way to the backups"
end

begin accept-backup-under-sticky-parent
chmod 1777 -- "$case_dir/root/var"
run_tool K3MP_FAKE_ROOT_OK=1 -- "${base[@]}" "${identity[@]}" --backup-dir "$backup"
expect_status 0
expect_output 'BE_MVP_K3_PARTITION: DRY RUN: nothing was written'
expect_no_calls
end

# A link planted after the check, the race the check alone cannot close:
# the fake dd plants it once the first GPT copy is written, so the next
# exclusive write meets it. With dd conv=excl (the backup GPT copy) and
# with the shell's exclusive redirection (blkid.before.txt), the write
# fails, the victim is untouched, and the tool stops in step 1 before the
# table is touched.
for planted in gpt-backup.before.bin blkid.before.txt; do
	begin "stop-backup-link-planted-$planted"
	victim=$case_dir/victim.txt
	printf 'victim\n' >"$victim"
	"$python" -B "$fake" patch "$case_dir/state" \
		"{\"plant\": {\"after\": \"dd:gpt-primary.before.bin\", \"link\": \"$backup/$planted\", \"target\": \"$victim\"}}"
	run_tool K3MP_FAKE_ROOT_OK=1 -- "${apply[@]}" --backup-dir "$backup"
	expect_status 6
	case $planted in
	gpt-backup.before.bin) expect_output 'STOP step 1: dd of the backup GPT failed' ;;
	blkid.before.txt) expect_output 'STOP step 1: blkid failed' ;;
	esac
	[ "$(cat "$victim")" = victim ] || problem "the link planted after the check was written through"
	[ -L "$backup/$planted" ] || problem "the planted link is gone"
	[ "$(readlink -- "$backup/$planted")" = "$victim" ] || problem "the planted link was changed"
	! grep -q -e '^sfdisk --no-reread' -e '^mkfs.ext4' -- "$case_dir/state/calls.log" ||
		problem "the table or a filesystem was written"
	end
done

begin feature-mismatch '{"mkfs": {"extra_features": "inline_data"}}'
run_tool K3MP_FAKE_ROOT_OK=1 -- "${apply[@]}" --backup-dir "$backup"
expect_status 5
expect_output 'MISMATCH the new filesystem on partition 6 differs from partition 4: features only on the new filesystem: inline_data;'
expect_calls expected-calls.txt
end

begin feature-allowed '{"mkfs": {"extra_features": "inline_data"}}'
run_tool K3MP_FAKE_ROOT_OK=1 -- "${apply[@]}" --backup-dir "$backup" \
	--allow-feature-mismatch
expect_status 0
expect_output 'the difference from partition 4 is accepted (--allow-feature-mismatch): features only on the new filesystem: inline_data'
expect_calls expected-calls.txt
end

begin resize-fails '{"fail": ["resize"]}'
run_tool K3MP_FAKE_ROOT_OK=1 -- "${apply[@]}" --backup-dir "$backup"
expect_status 6
expect_output 'STOP step 3: btrfs filesystem resize failed; the partition table was not touched'
expect_output 'The partition table is unchanged.'
expect_calls expected-calls-resize-fails.txt
end

begin kernel-stale '{"kernel_stale": true}'
run_tool K3MP_FAKE_ROOT_OK=1 -- "${apply[@]}" --backup-dir "$backup"
expect_status 6
expect_output 'STOP step 4: the kernel does not show partition 3 at 424470904832 bytes; reboot before making the filesystem, which was not made'
expect_output "sfdisk --no-reread --no-tell-kernel -- $case_dir/root$disk < $backup/sfdisk-dump.before.txt"
if grep -q '^mkfs' -- "$case_dir/state/calls.log"; then
	problem "mkfs.ext4 ran on a stale kernel view"
fi
end

begin identity-changed '{"mkfs": {"relabel": {"2": "BOOTX"}}}'
run_tool K3MP_FAKE_ROOT_OK=1 -- "${apply[@]}" --backup-dir "$backup"
expect_status 6
expect_output 'STOP step 6: the TYPE, UUID, or LABEL of partition(s) 2 changed'
end

begin dry-run-non-root
run_tool -- "${base[@]}" "${identity[@]}"
expect_status 4
expect_output "sfdisk --dump -- $case_dir/root$disk (preconditions 4, 6, 8, and 9"
expect_output 'INCOMPLETE dry run incomplete without root'
expect_no_calls
end

begin usage
run_tool K3MP_FAKE_ROOT_OK=1 -- "${base[@]}" --frobnicate
expect_status 2
run_tool K3MP_FAKE_ROOT_OK=1 -- "${base[@]}" --source-part 3
expect_status 2
run_tool K3MP_FAKE_ROOT_OK=1 -- --disk "$disk" --source-part 3
expect_status 2
expect_output 'USAGE missing --source-uuid --source-label'
set +e
env -u K3MP_ROOT PATH="$fakes/bin:$PATH" K3MP_FAKE_STATE="$case_dir/state" \
	K3MP_FAKE_ROOT_OK=1 "$tool" "${base[@]}" >"$case_dir/output.txt" 2>&1
status=$?
set -e
expect_status 2
expect_output 'USAGE K3MP_FAKE_ROOT_OK=1 needs K3MP_ROOT'
expect_no_calls
end

# The online form, on the second board's layout.
pico='{"table": {"3": {"size": 971651080}, "4": null, "5": null},
	"kernel": {"3": 971651080, "4": null, "5": null},
	"filesystems": {"3": {"size": 497485352960}, "4": null, "5": null},
	"mounts": {"2": ["/boot"], "3": ["/", "/home", "/var"], "4": null, "5": null},
	"backup_on": "2"}'
online=("${base[@]}" "${identity[@]}" --online --reference-part 2)
online_ack="I accept shrinking the mounted root $disk-part3 online from 971651080 to 969553920 sectors"
online_apply=("${online[@]}" --ack "$online_ack" --apply)

begin dry-run-online "$pico"
run_tool K3MP_FAKE_ROOT_OK=1 -- "${online[@]}" --backup-dir "$backup"
expect_status 0
expect_output 'prefixes every /dev, /sys, /proc, and /run path'
expect_output "partition 3, $disk-part3 -> $case_dir/root/dev/nvme0n1p3: btrfs, UUID $uuid, label 'fedora', mounted read-write at / /home /var, no holders, no swap on it, no exclusive btrfs operation"
expect_output 'mount        /home: btrfs, rw,relatime; rw,seclabel,compress=zstd:1,ssd,discard=async,space_cache=v2,subvolid=257,subvol=/home'
expect_output "kernel       $case_dir/root/sys/fs/btrfs/$uuid: label 'fedora', on nvme0n1p3 alone, exclusive operation none"
expect_output 'stats        partition 3: write_io_errs 0, read_io_errs 0, flush_io_errs 0, corruption_errs 0, generation_errs 0'
expect_output 'partition 3 after   start 5122048 size 969553920 end 974675967 (462.32 GiB)'
expect_output 'new partition 4     start 974675968 size 2097167 end 976773134 (1.00 GiB), 1 MiB aligned'
expect_output 'online: partition 4 follows partition 3 with no free sector between them, and takes the 7 free sectors after partition 3 (less than 1 MiB)'
expect_output "the btrfs filesystem shrinks by 1140854784 bytes (partition 3's 2097160 sectors, to 4 KiB, + 64 MiB): 497485352960 -> 496344498176 bytes, in a partition of 496411607040 bytes"
expect_output "btrfs scrub start -B -R -r -- / > $backup/scrub.before.txt"
expect_output 'btrfs filesystem resize 1:-1140854784 /'
expect_output "ack: $online_ack"
expect_output 'BE_MVP_K3_PARTITION: DRY RUN: nothing was written'
expect_no_calls
end

begin dry-run-online-wide-gap "$pico" '{"table": {"3": {"size": 967456775}},
	"kernel": {"3": 967456775}, "filesystems": {"3": {"size": 495337865216}}}'
run_tool K3MP_FAKE_ROOT_OK=1 -- "${online[@]}"
expect_status 0
expect_output 'new partition 4     start 970481664 size 2097159 end 972578822 (1.00 GiB), 1 MiB aligned'
expect_output 'and the 4194312 free sectors after partition 3 now follow partition 4'
expect_output "the btrfs filesystem shrinks by 1140854784 bytes (partition 3's 2097159 sectors, to 4 KiB, + 64 MiB): 495337865216 -> 494197010432 bytes"
expect_no_calls
end

begin dry-run-online-non-root "$pico"
run_tool -- "${online[@]}"
expect_status 4
expect_output 'btrfs device stats -- / (precondition 7: the error counters)'
expect_output 'INCOMPLETE dry run incomplete without root'
expect_no_calls
end

begin apply-online "$pico"
run_tool K3MP_FAKE_ROOT_OK=1 -- "${online_apply[@]}" --backup-dir "$backup"
expect_status 0
expect_calls expected-calls-online.txt
expect_output "BE_MVP_K3_PARTITION: DONE partition 4, $disk-part4 -> $case_dir/root/dev/nvme0n1p4: ext4, label beryllium, UUID 66666666-7777-4888-8999-000000000006, start 974675968, 2097167 sectors (1.00 GiB); be_part=4"
expect_output 'partition 3: 971651080 -> 969553920 sectors; its btrfs filesystem 497485352960 -> 496344498176 bytes, scrubbed read-only before and after'
expect_output "at the next boot systemd-growfs grows it to its partition's end (496411607040 bytes); systemd-repart finds no free space after partition 3"
for file in scrub.before.txt device-stats.before.txt scrub.after.txt \
	device-stats.after.txt sfdisk-dump.after.txt identity.after.txt SHA256SUMS; do
	[ -s "$backup/$file" ] || problem "the backup directory has no $file"
done
(cd -- "$backup" && sha256sum --quiet -c SHA256SUMS) >/dev/null 2>&1 ||
	problem "SHA256SUMS does not verify"
grep -q -x -F "$case_dir/root$disk-part4 : start=   974675968, size=     2097167, type=0FC63DAF-8483-4772-8E79-3D69D8477DE4, uuid=11111111-2222-4333-8444-000000000006, name=\"beryllium\"" \
	-- "$backup/sfdisk-dump.after.txt" || problem "sfdisk-dump.after.txt has no partition 4"
end

# Each refusal: NAME|FORM|PATCH|REASON, FORM the dry run with --online, the
# dry run without it, or --apply with the offline --ack; @ROOT@ is the
# case's K3MP_ROOT and @UUID@ partition 3's filesystem UUID.
while IFS='|' read -r -u 3 which form patch reason; do
	begin "online-$which" "$pico" "$patch"
	case $form in
	online) args=("${online[@]}") ;;
	offline) args=("${base[@]}" "${identity[@]}" --reference-part 2) ;;
	ack) args=("${online[@]}" --ack "$ack" --apply) ;;
	esac
	run_tool K3MP_FAKE_ROOT_OK=1 -- "${args[@]}" --backup-dir "$backup"
	reason=${reason//@ROOT@/$case_dir/root}
	refused "${reason//@UUID@/$uuid}"
	end
done 3<<'REFUSALS'
unmounted|online|{"mounts": {"3": null}}|(5) partition 3 is not mounted: --online is for the running system's mounted root; an unmounted source takes the form without --online
no-option|offline|{}|(5) partition 3 is mounted at / /home /var
not-root|online|{"mounts": {"3": ["/home", "/var"]}}|(5) partition 3 is not mounted at /: --online is for the running root alone
fstype|online|{"mount_info": {"/var": {"fstype": "ext4"}}}|(5) partition 3 is mounted at /var as ext4, not btrfs
vfs-ro|online|{"mount_info": {"/home": {"vfs": "ro,relatime"}}}|(5) partition 3 is mounted read-only at /home (ro,relatime; rw,seclabel,
fs-ro|online|{"mount_info": {"/home": {"fs": "ro,seclabel,subvol=/home"}}}|(5) partition 3 is mounted read-only at /home (rw,relatime; ro,seclabel,subvol=/home)
holder|online|{"holders": {"3": ["dm-0"]}}|(5) partition 3 has holders: dm-0
kernel-devices|online|{"kernel_fs": {"3": {"devices": ["nvme0n1p3", "nvme1n1p1"]}}}|(5) the kernel's btrfs filesystem @UUID@ is on nvme0n1p3 nvme1n1p1, not on partition 3 alone (@ROOT@/sys/fs/btrfs/@UUID@/devices)
kernel-label|online|{"kernel_fs": {"3": {"label": "fedora-old"}}}|(5) the kernel's btrfs filesystem @UUID@ is labelled 'fedora-old', not 'fedora' (@ROOT@/sys/fs/btrfs/@UUID@/label)
exclusive|online|{"kernel_fs": {"3": {"exclusive_operation": "balance"}}}|(5) an exclusive btrfs operation runs on the source: balance
exclusive-unknown|online|{"kernel_fs": {"3": {"exclusive_operation": false}}}|(5) @ROOT@/sys/fs/btrfs/@UUID@/exclusive_operation cannot be read: the tool cannot tell whether a balance, a device add, remove, or replace, or a resize runs
swap-file|online|{"swaps": [["/dev/zram0", "partition"], ["@ROOT@/var/swap/swapfile", "file"]], "swap_on": {"@ROOT@/var/swap/swapfile": "3"}}|(5) swap is active on partition 3: @ROOT@/var/swap/swapfile (file)
swap-partition|online|{"swaps": [["@ROOT@/dev/nvme0n1p3", "partition"]]}|(5) swap is active on partition 3: @ROOT@/dev/nvme0n1p3 (partition)
swap-unplaced|online|{"swaps": [["@ROOT@/var/swap/swapfile", "file"]]}|(5) swap entry @ROOT@/var/swap/swapfile (file) in /proc/swaps cannot be placed on a device: the tool cannot tell whether it is on partition 3
swaps-unreadable|online|{"swaps": false}|(5) @ROOT@/proc/swaps cannot be read, or has no header line: the tool cannot tell whether swap is active on partition 3
swaps-headerless|online|{"swaps": "@ROOT@/dev/nvme0n1p3 partition 8388604 0 100"}|(5) @ROOT@/proc/swaps cannot be read, or has no header line: the tool cannot tell whether swap is active on partition 3
stats|online|{"stats": {"corruption_errs": 2}}|(7) btrfs device stats reports errors on partition 3: corruption_errs 2
stats-absent|online|{"stats": {"flush_io_errs": "omit"}}|(7) btrfs device stats -- / failed or does not report partition 3's five counters once each
stats-device|online|{"stats_device": "2"}|(7) btrfs device stats -- / failed or does not report partition 3's five counters once each
gap|online|{"table": {"3": {"size": 971646991}}, "kernel": {"3": 971646991}}|(6) a gap of 4096 sectors follows partition 3: neither less than 1 MiB, which the new partition takes, nor at least the new size
kernel-start|online|{"kernel_start": {"3": 5122049}}|(4) the kernel's start of partition 3 is 5122049, not the table's 5122048; reboot, or find out why, first
backup-unknown|online|{"backup_on": null}|(11) --backup-dir @ROOT@/var/k3mp-backup is not on a partition of @ROOT@/dev/disk/by-id/nvme-WD_Red_SN700_500GB_FAKE0000SERIAL (findmnt -T: nothing)
ack|ack|{}|(11) --ack is not exactly 'I accept shrinking the mounted root /dev/disk/by-id/nvme-WD_Red_SN700_500GB_FAKE0000SERIAL-part3 online from 971651080 to 969553920 sectors'
REFUSALS

# online_stop NAME PATCH STEP MESSAGE [LINE...]: --apply --online with PATCH
# stops at step STEP with MESSAGE, every LINE in its output (a LINE !TEXT:
# no line holds TEXT); a stop at step 2 resized nothing, and a stop that
# wrote no table says so and wrote none.
online_stop() {
	local line

	begin "online-$1" "$pico" "$2"
	run_tool K3MP_FAKE_ROOT_OK=1 -- "${online_apply[@]}" --backup-dir "$backup"
	expect_status 6
	expect_output "STOP step $3: $4"
	if [ "$3" = 2 ] && grep -q '^btrfs filesystem resize' -- "$case_dir/state/calls.log"; then
		problem "the filesystem was resized after the scrub failed"
	fi
	case $4 in
	*'was not written' | *'nothing was shrunk')
		! grep -q '^sfdisk' -- "$case_dir/state/calls.log" ||
			problem "the partition table was written"
		;;
	esac
	shift 4
	for line in "$@"; do
		case $line in
		'!'*)
			! grep -q -F -- "${line#!}" "$case_dir/output.txt" ||
				problem "an output line holds: ${line#!}"
			;;
		*) expect_output "$line" ;;
		esac
	done
	end
}

online_stop scrub-status '{"scrub": [{"status": 3}]}' 2 \
	'btrfs scrub failed (status 3; its output is scrub.before.txt); nothing was shrunk' \
	'The partition table is unchanged.'
online_stop scrub-counter '{"scrub": [{"uncorrectable_errors": 1}]}' 2 \
	'scrub.before.txt reports uncorrectable_errors 1; nothing was shrunk'
online_stop scrub-absent '{"scrub": [{"verify_errors": "omit"}]}' 2 \
	'scrub.before.txt does not report verify_errors once; nothing was shrunk'
online_stop scrub-after '{"scrub": [{}, {"csum_errors": 1}]}' 6 \
	'scrub.after.txt reports csum_errors 1' \
	"read back (sfdisk --dump, and --verify), is the planned one: partition 3's entry shrunk and partition 4 appended." \
	'it fits the backed-up table and either planned one' \
	"the filesystem's health is not established" '!At the next boot' '!then reboot;'
online_stop mounts-changed '{"resize_mount": "/srv"}' 4 \
	"partition 3's mounts changed since the preconditions; the partition table was not written" \
	"It is the mounted root: at the next boot systemd-growfs grows it back to its partition's end, or now: btrfs filesystem resize 1:max /."
online_stop size '{"resize_extra": 4096}' 4 \
	"the filesystem's size is 496344494080 bytes, not 496344498176; the partition table was not written"
online_stop grow '{"grow": 497485352960}' 4 \
	"the filesystem's size, read again after partition 3's entry was shrunk, is not 496344498176 bytes (read: 497485352960)" \
	'is the backed-up one.' 'The tool wrote the backed-up table back, and partx -u' \
	'nvme0n1p3 497485352960' "grows the filesystem to its partition's end"
online_stop restore-fails '{"grow": 497485352960, "fail": ["restore"]}' 4 \
	"the filesystem's size, read again after partition 3's entry was shrunk, is not 496344498176 bytes (read: 497485352960)" \
	"is the backed-up one with partition 3's entry shrunk." 'The tool tried to write the backed-up table back, and sfdisk or partx -u failed' \
	'was not the planned 496344498176 bytes (read: 497485352960).' '!At the next boot' 'and reboot only once you have looked and decided'
online_stop append-fails '{"fail": ["append"]}' 4 'sfdisk --append failed' \
	"is the backed-up one with partition 3's entry shrunk." \
	'At the next boot systemd-repart grows partition 3 back into the free space' \
	'!Partition 4 has no filesystem yet'
online_stop append-written '{"fail": ["append-written"]}' 4 'sfdisk --append failed' \
	"partition 3's entry shrunk and partition 4 appended." \
	"At the next boot nothing moves but the filesystem's 64 MiB margin" \
	'Partition 4 has no filesystem yet'
online_stop start-new '{"kernel_start": {"4": 974675969}}' 4 \
	"the kernel's start of partition 4 is 974675969, not the table's 974675968; reboot before making the filesystem, which was not made"
online_stop stale '{"kernel_stale": true}' 4 \
	"the kernel does not show partition 3 at 496411607040 bytes; the filesystem's size is still 496344498176 bytes; partition 4 was not appended" \
	"is the backed-up one with partition 3's entry shrunk." 'nvme0n1p3 497485352960'
online_stop unknown '{"fail": ["append-written", "verify"]}' 4 'sfdisk --append failed' \
	'its state is unknown; look at it before anything else' \
	'and reboot only once you have looked and decided' '!At the next boot'

if command -v shellcheck >/dev/null; then
	name=lint
	problems=()
	case_dir=$out/k3mp-lint
	mkdir -p -- "$case_dir"
	shellcheck -s bash "$tool" "$here/test-k3-make-partition.sh" \
		"$fakes"/bin/* >"$case_dir/output.txt" 2>&1 || problem "shellcheck reports findings"
	end
else
	printf 'SKIP lint: shellcheck is not installed\n'
fi

if [ "$failed" != 0 ]; then
	printf 'k3-make-partition self-test: FAIL (%s of %s cases)\n' "$failed" "$cases"
	exit 1
fi
printf 'k3-make-partition self-test: PASS (%s cases)\n' "$cases"
