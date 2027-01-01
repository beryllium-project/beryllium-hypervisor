#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jmorris@namei.org>
#
# Purpose: try the monitor at your own terminal, on a host whose tools are not
#   the tool lock's (README.md, "What you can run"). Builds three scenarios'
#   shell images in a container, from the pinned public sources, and boots one
#   of them there under that container's QEMU. A demonstration, never evidence:
#   it runs no gate, and keeps no gate's record and no capture of a session.
# Usage:   mvp/tools/try-it.sh [two-guests | te-poc | anchor | --build]
#   two-guests is the default; --build stops before the boot. The first run
#   fetches and builds, for some minutes. Later runs of the same source boot at
#   once, and use no network.
# Needs:   an x86_64 Linux host with bash, git, tar, flock, GNU coreutils and
#   sed, and rootless podman 4 or later (an older one refuses system calls that
#   the container's tools make); 6 GB of disk while it builds, and 3 GB after;
#   for a session, 8 GiB of memory and swap together, which is checked first;
#   and, to build, the network, with no proxy between. Tried on Fedora 44 and
#   45, Ubuntu 24.04 and 26.04, and Debian 13.
# Source:  what this clone has committed, with your changes to tracked files.
#   Files that git does not track are left out. Another source is built again,
#   whole.
# Container: the evaluator's (mvp/tools/evaluator/Containerfile): a Fedora base
#   named by its digest, with the packages of the tool lock's closure, each
#   checked against its SHA-256. They are fetched in a first container of that
#   base, thrown away after, to which python3 is added from Fedora's own
#   repositories. The build's container has the network and the source; the
#   boot's has neither, and only the boot files, read-only. SELinux separation
#   is off in all three (label=disable), so that they can read this clone.
# Checks:  the firmware against the lock's pin, and each boot file against what
#   was built, before every boot. Each image and device tree is compared with
#   the newest gates' record in the clone: a statement about bytes alone.
# Leaves:  build/try/ in this clone (the packages, the boot files, the last
#   build's log), and the container's image in podman's store, which the
#   evaluator uses too. The last line of --build says how to remove both.
set -euo pipefail
export LC_ALL=C
unset CDPATH
stop() { printf 'try-it: %s\n' "$*" >&2; exit 1; }
say() { printf '\n== %s\n' "$*"; }
pod() { podman "$@" 9>&-; } # podman's own lasting process must not hold the lock
usage() { sed -n 's/^# Usage: */usage: /p' "${BASH_SOURCE[0]}" >&2; exit 2; }
shells=(two-guests te-poc anchor)
[ $# -le 1 ] || usage
scenario=${1:-two-guests}
case $scenario in
two-guests | te-poc | anchor) [ -t 0 ] && [ -t 1 ] || stop 'a session needs a terminal; --build needs none' ;;
--build) ;;
*) usage ;;
esac
[ "$(uname -m)" = x86_64 ] || stop "this host is $(uname -m), and the container's packages are x86_64"
# QEMU maps the machine's 8 GiB at once. Linux refuses that where memory and
# swap together are less, unless it is set to refuse nothing.
if [ "$scenario" != --build ] && [ "$(</proc/sys/vm/overcommit_memory)" != 1 ]; then
	room=0
	while read -r name size _; do
		case $name in MemTotal: | SwapTotal:) room=$((room + size)) ;; esac
	done </proc/meminfo
	[ "$room" -ge 8388608 ] || stop "this host has $((room / 1024)) MiB of memory and swap together, and a session needs 8192: add swap, or use another host"
fi
for tool in git tar flock sha256sum podman; do
	command -v "$tool" >/dev/null || stop "$tool is not installed"
done
version=$(pod version --format '{{.Client.Version}}') || stop 'podman version failed'
[[ $version =~ ^([0-9]+)\. ]] && [ "${BASH_REMATCH[1]}" -ge 4 ] || stop "this is podman $version, and 4 or later is needed"
kind=$(pod info --format '{{.Host.Security.Rootless}} {{.Host.ServiceIsRemote}}') || stop 'podman info failed'
[ "$kind" = 'true false' ] || stop "podman is not a local and rootless one: run this as an ordinary user"

here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
tree=$(git -C "$here" rev-parse --show-toplevel) || stop 'this is no clone of the repository'
[ "$here" = "$tree/mvp/tools" ] || stop "it runs from its place in the repository, mvp/tools, and not from $here"
case $tree in *[:,\"\\]* | *$'\n'*) stop "podman cannot mount a path with one of : , \" \\ in it: $tree" ;; esac
work=$tree/build/try
for d in "$tree/build" "$work"; do # this user's own, and no symbolic link
	[ -L "$d" ] || [ -e "$d" ] || mkdir -- "$d"
	[ -d "$d" ] && [ ! -L "$d" ] && [ -O "$d" ] || stop "$d is not a directory of your own"
done
[ ! -L "$work/lock" ] || stop "$work/lock is a symbolic link"
exec 9>"$work/lock"
flock -s -n 9 || stop 'another run is building in this clone'

# The source, as one Git tree: its ID names what is built from it.
index=$work/index.$$
trap 'rm -f -- "$index"' EXIT
of_source() { GIT_INDEX_FILE=$index git -C "$tree" "$@"; }
if ! { of_source read-tree HEAD && of_source add -u && source_id=$(of_source write-tree); }; then
	stop 'git cannot name the source'
fi
rm -f -- "$index"
show() { git -C "$tree" show "$source_id:$1"; }
pin=$(show mvp/tools/lock/tool-lock.conf | sed -n 's/^MVP_PIN_FIRMWARE_BIN_SHA256=\([0-9a-f]\{64\}\)$/\1/p')
[ "${#pin}" = 64 ] || stop "the tool lock has not one pin of the firmware"
closure=$(show mvp/tools/lock/closure.txt | sha256sum | cut -d' ' -f1)
recipe=$(show mvp/tools/evaluator/Containerfile | sha256sum | cut -d' ' -f1)
tag=localhost/beryllium-mvp-evaluator:${closure:0:12}-${recipe:0:12}
boot=$work/boot-$source_id

image_there() { # 0 if podman holds the image, and it is this recipe's and closure's
	local rc=0
	pod image exists "$tag" || rc=$?
	[ "$rc" -le 1 ] || stop "podman cannot look for $tag"
	[ "$rc" = 0 ] || return 1
	[ "$(pod image inspect --format '{{index .Labels "be.mvp.closure-sha256"}} {{index .Labels "be.mvp.containerfile-sha256"}}' "$tag")" = "$closure $recipe" ] ||
		stop "$tag is another image under this one's name: remove it with podman rmi $tag"
}
whole() { # the boot files are there, as they were built, with the pinned firmware
	[ -d "$boot" ] && [ ! -L "$boot" ] && (cd -- "$boot" && sha256sum --check --quiet --strict SHA256SUMS >/dev/null 2>&1) &&
		[ "$(sha256sum <"$boot/fw_dynamic.bin" | cut -d' ' -f1)" = "$pin" ]
}

compare() { # RUN: what was built there, beside the newest gates' record that the clone has committed
	local record='' path rows=$1/images.sha256 s file is was word
	while read -r path; do
		[[ $path =~ ^mvp/results/[0-9]{8}-[a-z0-9.-]+-candidate/host/images\.sha256$ ]] &&
			show "${path%/host/*}/rc.txt" >/dev/null 2>&1 && record=${path%/host/*}
	done < <(git -C "$tree" ls-tree -r --name-only "$source_id" mvp/results/ | sort)
	if [ -z "$record" ] || ! show "$record/host/images.sha256" >"$rows" 2>/dev/null; then
		echo "No record of a candidate's gates in this clone lists its images."
		return
	fi
	echo "Beside $record, the newest record of a candidate's gates here:"
	for s in "${shells[@]}"; do
		word='the same bytes'
		for file in "variants/gcc/$s-shell/be-mvp-boot.img" "partition/$s/$s-shell/plain/$s-shell.dtb"; do
			is=$(sha256sum <"$1/build/mvp/$file" | cut -d' ' -f1)
			was=$(sed -n "s#^\([0-9a-f]\{64\}\)  $file\$#\1#p" "$rows")
			if [ "${#was}" != 64 ]; then word='not listed there'; break; fi
			[ "$is" = "$was" ] || word='other bytes'
		done
		printf '  %-11s %s (its boot image and its device tree)\n' "$s" "$word"
	done
}

build() {
	local run=$1 base rc s goals=()
	mkdir -- "$run/source" "$run/build" "$run/boot"
	git -C "$tree" archive "$source_id" -- . ':(exclude)mvp/results' ':(exclude)planning' | tar -x -C "$run/source" -f -
	mkdir -p -- "$run/source/build" "$work/rpms"
	if ! image_there; then
		base=$(sed -n 's/^FROM //p' "$run/source/mvp/tools/evaluator/Containerfile")
		say "1 of 3: the container's packages (about 500 MB), each checked against its SHA-256"
		pod run --rm --security-opt label=disable -v "$run/source/mvp/tools:/work/mvp/tools:ro" \
			-v "$run/build:/work/build" -v "$work/rpms:/rpms" -w /work "$base" sh -c '
			dnf5 -y -q --setopt=install_weak_deps=False install python3 >/dev/null 2>&1 &&
			python3 -I -B mvp/tools/evaluator/fetch-closure.py --cache /rpms' | sed -n '/: source \|: PASS\|: FAIL/p' ||
			stop 'not every package was fetched; those that were are kept: run it again'
		say '2 of 3: the container'
		pod build -q --pull=missing --security-opt label=disable --volume "$work/rpms:/rpms:ro" \
			--label "be.mvp.closure-sha256=$closure" --label "be.mvp.containerfile-sha256=$recipe" \
			-t "$tag" -f "$run/source/mvp/tools/evaluator/Containerfile" "$run/source/mvp/tools" >"$run/container.log" 2>&1 ||
			{ tail -n 5 -- "$run/container.log" >&2; stop 'podman could not build the container'; }
		image_there || stop "podman has built no $tag"
	fi
	say "3 of 3: a Linux kernel, the firmware, and the monitor's images, from the pinned sources: some minutes"
	for s in "${shells[@]}"; do
		goals+=("/work/build/mvp/variants/gcc/$s-shell/be-mvp-boot.elf" "/work/build/mvp/variants/gcc/$s-shell/be-mvp-boot.img"
			"/work/build/mvp/partition/$s/$s-shell/plain/$s-shell.dtb")
	done
	# A shell is the container's first process, so that make has the parent
	# that make-control.py asks for, and so that Ctrl-C ends the build. QEMU
	# boots the ELF file, which must hold the flat image that is compared.
	rc=0
	# shellcheck disable=SC2016 # the container's shell expands it
	pod run --rm --pull=never --security-opt label=disable -v "$run/source:/work:ro" -v "$run/build:/work/build" -w /work "$tag" \
		/usr/bin/env -i PATH=/usr/bin LC_ALL=C LANG=C SHELL=/bin/bash GIT_OPTIONAL_LOCKS=0 HOME=/work/build/mvp/evaluator-home \
		/usr/bin/bash -c 'umask 022
			trap "trap - INT TERM; kill -TERM -- -1; exit 130" INT TERM
			mkdir -p "$HOME"
			/usr/bin/make -C mvp firmware "$@" & wait $! || exit
			for elf; do
				[ "${elf%.elf}" != "$elf" ] || continue
				riscv64-linux-gnu-objcopy -O binary "$elf" /tmp/flat && cmp /tmp/flat "${elf%.elf}.img" || exit
			done' inside "${goals[@]}" >"$run/build.log" 2>&1 || rc=$?
	mv -f -- "$run/build.log" "$work/build.log"
	[ "$rc" = 0 ] || { tail -n 5 -- "$work/build.log" >&2; stop "the build ended with status $rc; its log: $work/build.log"; }
	for s in "${shells[@]}"; do
		cp -- "$run/build/mvp/variants/gcc/$s-shell/be-mvp-boot.elf" "$run/boot/$s.elf"
		cp -- "$run/build/mvp/partition/$s/$s-shell/plain/$s-shell.dtb" "$run/boot/$s.dtb"
	done
	cp -- "$run/build/mvp/firmware/platform/generic/firmware/fw_dynamic.bin" "$run/boot/"
	# The machine that `mvp live` prints, from the same makefile.
	sed -n 's/^.*"BE_MVP_LIVE: .* qemu: [$](QEMU) \(-machine .*\) -bios .*$/\1/p' "$run/source/mvp/Makefile" >"$run/boot/machine"
	[ "$(grep -c '^-machine virt,.* -smp 8 -m 8G$' "$run/boot/machine")" = 1 ] || stop "mvp/Makefile's live names no machine in the form that is read here"
	compare "$run" >"$run/boot/compared"
	(cd -- "$run/boot" && sha256sum -- * >SHA256SUMS)
	rm -rf -- "$boot"
	mv -T -- "$run/boot" "$boot"
}

if ! { image_there && whole; }; then
	flock -n 9 || stop 'a session or a build is open in this clone: end it first'
	run=$(mktemp -d -- "$work/run-XXXXXX")
	trap 'chmod -R u+w -- "$run" && rm -rf -- "$run"' EXIT
	build "$run"
	chmod -R u+w -- "$run" && rm -rf -- "$run"
	trap - EXIT
	whole || stop "what was built is not whole: $boot"
	flock -s 9
fi
echo
cat -- "$boot/compared"
if [ "$scenario" = --build ]; then
	echo "Built. To remove it all: rm -r $work; podman rmi $tag"
	exit 0
fi
echo
case $scenario in
two-guests) echo 'two-guests: two Linux guests and one console; it has no policy.
  Wait for both shells ("MVPINIT 11 SHELL"). ~0 or ~1, at the start of a line, chooses the guest that you
  type to. "exit" in each guest ends the run.' ;;
te-poc) echo 'te-poc: a guest that may write to a page, and one that may only read it.
  Wait for both shells ("MVPINIT 11 SHELL"). ~0, then: be-chan write hello
  ~1, then: be-chan read, and: be-deny store-shared, a write of its own, which is denied.
  "exit" in each guest ends the run.' ;;
anchor) echo 'anchor: an untrusted host, and a protected guest that has no shell.
  Wait for the shell ("MVPINIT 11 SHELL"). ~0, then: be-anchor request 7, which the protected guest answers;
  be-deny load-unmapped, a read of its secret page, which is denied; be-anchor terminate, which ends it.
  Then "exit" ends the run.' ;;
esac
printf '  It ends by itself after about 7 minutes, and at once with Ctrl-C.\n  A demonstration, never evidence. [Enter] boots it '
read -r _ || exit 0
read -r -a machine <"$boot/machine"
pod run -it --rm --pull=never --network=none --read-only --security-opt label=disable -v "$boot:/boot-files:ro" "$tag" \
	/usr/bin/qemu-system-riscv64 "${machine[@]}" -bios /boot-files/fw_dynamic.bin -kernel "/boot-files/$scenario.elf" \
	-dtb "/boot-files/$scenario.dtb" -nographic -monitor none -no-reboot
