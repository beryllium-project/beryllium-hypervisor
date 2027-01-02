# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jmorris@namei.org>
#
# Purpose: the sittings' dry run (planning/mvp-m11-board-addendum.md,
#          M11-B1), sourced by tests/run-tool-dry-run.sh BUILD OUT sittings
#          after its preamble (the fakes first on PATH, the hostile traps,
#          the dongle's pin, board, expect, has, fail, pass):
#          tools/k3-sitting.py's self-test, then the cases. Each case runs
#          the steps as a sitting's command runs them, a process from its
#          command line: the driver's, with this file's stand-ins in place
#          of the recipe's gate, cards, bus, and source, or ./mvp/mvp itself
#          for the wrapper's own forms and the recipe's fixed paths. A
#          stand-in boot prints what the board's boots print, in their
#          order and count, the values made up where a line holds one:
#          from the NOR, the boot ROM's eight lines, the SPL's banner and
#          two lines, and U-Boot (tests/fake-uboot.py); from a card
#          (card_head), the ROM's four lines, the SPL's banner and two
#          lines, and the rest of a capture that tests/test-k3-form.py
#          writes, or less of it.
# Trust:   test-only; every stand-in lies under OUT with made-up values but
#          the boot ROM's USB IDs, which the bus rule names, and the board
#          steps of the bases reach the fakes alone. As uid 0 (the
#          evaluator's container), whom k3-card-device.py refuses, the end
#          of cases 2 and 27 runs a copy of the driver beside that tool run
#          for another uid (beside()), and says so in a NOTE line.
# Scope:   cases 3 (the declarations), 19 (the order: begin, preflight,
#          stage, and reading-0, a step stopped and taken up, one stopped
#          twice), 31 (the refusals that act on nothing, in one table), 4
#          to 7 (the console tool's rule for a card recorded in, and what a
#          sitting's run root types), 34 (its flag for a boot from a card
#          that stopped), 13 (a boot from a card with none recorded in, at
#          the console and through the driver's reading), 32 (k3-uboot.py
#          medium's, wait-end's, and can-reset's outcomes), 8 to 11
#          (k3-env.sh reading: a difference, its own checks and refusals, a
#          missed s, and what stays private; k3-env.sh fedora; its usage),
#          and the boots from a card on captures that tests/test-k3-form.py
#          writes (on the build's images): 1 and 2 (the whole sittings, and
#          their records), 12 (a boot from the NOR with the card in), 14 to
#          16 (the form's refusal, a stop of the board, not taken up again,
#          and in a sitting of its own an image's failure; a run that never
#          ends, an image's failure, and the session's next boots; an
#          unplanned boot), 37 (an image's failure in a sitting that goes
#          on, the monitor's BE_MVP:FAIL with its records right among them,
#          a stop of the board after it, and end's line for each image), 38
#          (a boundary refusal in a scenario's image, which ends the
#          sitting), 39 (two cards in one sitting, in turn, a card
#          rewritten from one image to another, and a card that holds
#          another image than the session's), 44 (a card read back with a
#          region different: the next card-in, of another image, a stop of
#          the board), 45 (an early end on his word after the first
#          session, each refusal of that word, and its record), 40 (a
#          shell image's session
#          typed by the console tool with its card recorded in: refused
#          without his authorization, for a session file that the card's
#          line does not name by path and SHA-256, before `Starting kernel`,
#          and at a banner, the boot ROM's first line or the SPL's, after a
#          key of a piece (stop 10 within a key) or a step; every other
#          typing command refused), 41 (a
#          sitting of anchor-shell and restart: each typed boot by the
#          driver's typist, a typed capture that does not reconcile an
#          image's failure by the form; restart's spare boot in place of a
#          margin, one slow restart measured twice in its judge's form, and
#          the next passed over; the record with what was typed), 42 (a
#          typist's stop 6 recorded and the form's finding, an
#          image's failure; a typed session whose run never ends, its typist
#          stopped first and recorded before the boot is judged, then the
#          boundary's stop, named by its first finding that is not the
#          records' absence, and the close-out), 43 (a run of anchor and one
#          of restart, boundary on, that never end, each an image's failure
#          whose findings of the board are the records' absence alone,
#          passed over; the next boot made; restart's spare refused after
#          it), 17 and 18 (the dongle, an input changed), 20 (the
#          close-out), 25 (the bus), 27 (the end), each stop of the board
#          refused when taken up by name, 28 and
#          29 (the record of a sitting, tools/evidence.py --sitting, and the
#          read-back after a session), 33 (the first sitting's boot, a stop
#          of the board, closed out by the tools; the record of the sitting
#          stopped there, and closed; and a sitting that the bus stopped at
#          reading-1), 35 (the other ways that a boot from a card stops,
#          each closed out, or stopped with its record), 36 (a boot whose
#          form ended before its verdict, and its record), and 30 (the
#          fakes). The last line is BE_MVP_K3_SESSION: PASS self_test=N
#          cases=M.
# shellcheck shell=bash disable=SC2154

unset K3_SITTING K3_SITTING_STEP K3_WORD K3_HUMAN_SAID K3_REHEARSAL \
	K3_SITTING_RESUME K3_CARD_BOOT_SECONDS K3_NOR_READ K3_CARD_DEVICE
# The console's quiet after a boot from a card that stopped, before it
# admits a reset for it (30 s on the board).
export K3_CARD_QUIET_SECONDS=0.5
for name in K3_SITTING_PLAN_first K3_SITTING_PLAN_second K3_SITTING_IMAGES \
	K3_SITTING_CAPTURES K3_SITTING_PLAN_mvp2_a K3_SITTING_PLAN_mvp2_b \
	K3_SITTING_TABLE K3_SITTING_SESSION_FILES; do
	[ -n "${!name:-}" ] ||
		fail "$name is not set: run make -C mvp k3-session-check"
done
plan_first=$K3_SITTING_PLAN_first
plan_second=$K3_SITTING_PLAN_second
plan_mvp2_a=$K3_SITTING_PLAN_mvp2_a
plan_mvp2_b=$K3_SITTING_PLAN_mvp2_b
# Each shell image's session file, common.mk's; and this dry run's own
# sittings of the second form: typed, anchor's shell image, then restart
# with its two spare boots; and never, anchor, then restart, the first
# boot of each a run that never ends; each as MVP 2.0's sittings plan it.
declare -A plan_sessions=()
for entry in $K3_SITTING_SESSION_FILES; do
	plan_sessions[${entry%%=*}]=${entry#*=}
done
read -r -a mvp2_entries <<<"$plan_mvp2_b $plan_mvp2_a"
plan_typed=$(printf '%s\n' "${mvp2_entries[@]}" |
	grep -E '^(anchor-shell|restart):' | sort | tr '\n' ' ')
plan_typed=${plan_typed% }
plan_never=$(printf '%s\n' "${mvp2_entries[@]}" |
	grep -E '^(anchor|restart):' | tr '\n' ' ')
plan_never=${plan_never% }
sitting_tool=$tools/k3-sitting.py
stand=$out/stand
now=$(date -u +%Y-%m-%dT%H:%M:%SZ)
today=$(date -u +%F)
cases=0
expect sitting-self-test 0 "$python" -I -B "$sitting_tool" --self-test \
	--scratch "$out/self-test"
self_test=$(sed -n 's/^BE_MVP_K3_SITTING_SELF_TEST: PASS cases=\([0-9]*\)$/\1/p' \
	"$out/sitting-self-test.txt")
[ -n "$self_test" ] || fail "sitting-self-test: no passing line"

# ------------------------------------------------------------ stand-ins
# The source: a repository of its own, whose commit a is the stand-in
# gate's, and holds a copy of each shell image's session file where the
# tree holds it (the sitting's typist types that copy); b on main changes
# the sitting pins and the observed facts alone (admitted), and c, in the
# worktree source-c, mvp/tools/.
source_git() {
	/usr/bin/env -i PATH=/usr/bin LC_ALL=C HOME="$stand" GIT_CONFIG_NOSYSTEM=1 \
		GIT_CONFIG_GLOBAL=/dev/null GIT_AUTHOR_NAME=stand-in \
		GIT_AUTHOR_EMAIL=stand-in@invalid GIT_COMMITTER_NAME=stand-in \
		GIT_COMMITTER_EMAIL=stand-in@invalid /usr/bin/git -C "$1" "${@:2}"
}
mkdir -p -- "$stand/source/mvp/tools" "$stand/source/mvp/k3"
source_git "$stand/source" init -q -b main
printf 'a\n' >"$stand/source/mvp/tools/x.py"
declare -A stand_sessions=()
for entry in "${!plan_sessions[@]}"; do
	file=${plan_sessions[$entry]}
	[ "${file#"$mvp_dir"/}" != "$file" ] && [ -f "$file" ] ||
		fail "the session file of $entry, $file, is not a file of $mvp_dir"
	stand_sessions[$entry]=$stand/source/mvp/${file#"$mvp_dir"/}
	mkdir -p -- "${stand_sessions[$entry]%/*}"
	cp -- "$file" "${stand_sessions[$entry]}"
done
source_git "$stand/source" add -A
source_git "$stand/source" commit -q -m a
commit_a=$(source_git "$stand/source" rev-parse HEAD)
printf 'b\n' >"$stand/source/mvp/k3/sitting-pins.txt"
printf '{}\n' >"$stand/source/mvp/k3/observed.json"
source_git "$stand/source" add -A
source_git "$stand/source" commit -q -m b
source_git "$stand/source" worktree add -q -b side "$stand/source-c" "$commit_a"
printf 'c\n' >"$stand/source-c/mvp/tools/x.py"
source_git "$stand/source-c" commit -q -a -m c
commit_c=$(source_git "$stand/source-c" rev-parse HEAD)

# The gate (board.json for each image, as k3-board.py writes it, and a
# record that tools/k3-frame.py record writes over stand-in step records),
# its variants, the sitting pins and theirs, the cards (k3-card.py's
# card.json and SHA256SUMS) and theirs, the fields of k3-card-device.py's
# records, the observed facts, and the workstation's bus; every path of
# board.json relative to BUILD. Then gate-written, for the boots from a card:
# the captures of the four images that tests/test-k3-form.py writes (on
# K3_SITTING_CAPTURES), each board.json the capture's with the stand-in
# gate's files.
read -r -a captures <<<"$K3_SITTING_CAPTURES"
"$python" -I -B - "$stand" "$build" "$tools" "$commit_a" "$commit_c" \
	"$plan_first" "$plan_second" "$plan_typed" "$mvp_dir" "${captures[@]}" \
	>"$out/stand.txt" <<'EOF'
import hashlib, importlib.util, json, pathlib, shutil, subprocess, sys
stand, build, tools = map(pathlib.Path, sys.argv[1:4])
commit_a, commit_c = sys.argv[4:6]
plans = dict(zip(("first", "second", "typed"), sys.argv[6:9]))
# Each sitting's form, the `sitting` of its images' board.json.
forms = {"first": "first", "second": "second", "typed": "second"}
sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()

def put(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data if isinstance(data, bytes) else data.encode())
    return {"file": path.relative_to(build).as_posix(), "sha256": sha(path)}

spec = importlib.util.spec_from_file_location("frame", tools / "k3-frame.py")
frame = importlib.util.module_from_spec(spec)
spec.loader.exec_module(frame)
published = stand / "published-pins.txt"
put(published, f"published stand-in.bin sha256={'0' * 64} bytes=1\n")
pins = []
for name, plan in plans.items():
    sitting = forms[name]
    for entry in plan.split():
        image, _, staged = entry.split(":")
        top = stand / "files" / image
        files = {key: put(top / key, f"stand-in {key} of {image}\n") for key
                 in ("board_image", "tree", "root", "check", "tables",
                     "firmware", "elf")}
        boundary = "off" if image.endswith("-off") else "on"
        board = {"schema": "be-mvp-k3-board-v1", "image": image,
                 "sitting": sitting, "toolchain": "gcc", "boundary": boundary,
                 "staged_name": staged, "digest": None, "reference": None,
                 "expectation": put(top / "expect.json", json.dumps({
                     "schema": "be-mvp-expect-v1", "scenario": image,
                     "terminal_regex": "BE_MVP:14 "})),
                 "firmware": dict(files.pop("firmware"), bytes=len(
                     f"stand-in firmware of {image}\n"),
                     elf=files.pop("elf")),
                 "harts": [{"hartid": 0, "role": "control"},
                           {"hartid": 1, "role": "vs-domain"}], **files}
        board["tables"] = board["tables"] if boundary == "on" else None
        put(stand / "gate" / "images" / image / "board.json",
            json.dumps(board, indent=1, sort_keys=True))
        card = hashlib.sha256(f"card of {image}".encode()).hexdigest()
        card2 = hashlib.sha256(f"card2 of {image}".encode()).hexdigest()
        firmware = board["firmware"]
        pins += [f"firmware {image} sha256={firmware['sha256']} "
                 f"bytes={firmware['bytes']}",
                 f"card {image} sha256={card} bytes=4096",
                 f"card {image} sha256={card2} bytes=8192"]
        # The second card, of 8192 bytes: its record's fields, and its
        # card.json in the directory of its size (mvp/k3/card.mk's
        # card/BYTES/IMAGE).
        put(stand / f"card2-{image}.txt", "".join(
            f"{key}={value}\n" for key, value in {
                "image": image, "sitting": sitting, "card_bytes": "8192",
                "card_sha256": card2, "firmware_sha256": firmware["sha256"],
                "fit_sha256": "1" * 64, "environment_sha256": "2" * 64,
                "be_image": staged, "be_part": "6"}.items()))
        data = json.dumps({"schema": "be-mvp-k3-card-v1", "image": image,
                           "sitting": sitting, "card_sha256": card2,
                           "card_bytes": 8192, "be_image": staged,
                           "be_part": 6,
                           "firmware_sha256": firmware["sha256"]}).encode()
        put(stand / "cards" / "8192" / image / "card.json", data)
        put(stand / "cards" / "8192" / image / "SHA256SUMS",
            f"{hashlib.sha256(data).hexdigest()}  card.json\n")
        fields = {"image": image, "sitting": sitting, "card_bytes": "4096",
                  "card_sha256": card, "firmware_sha256": firmware["sha256"],
                  "fit_sha256": "1" * 64, "environment_sha256": "2" * 64,
                  "be_image": staged, "be_part": "6"}
        put(stand / f"card-{image}.txt",
            "".join(f"{key}={value}\n" for key, value in fields.items()))
        data = json.dumps({"schema": "be-mvp-k3-card-v1", "image": image,
                           "sitting": sitting, "card_sha256": card,
                           "card_bytes": 4096, "be_image": staged,
                           "be_part": 6}).encode()
        put(stand / "cards" / image / "card.json", data)
        put(stand / "cards" / image / "SHA256SUMS",
            f"{hashlib.sha256(data).hexdigest()}  card.json\n")

def seal(gate, commit):
    for name in ("gate.txt", "images.sha256", "MANIFEST.sha256"):
        (gate / "record" / name).unlink(missing_ok=True)
    frame.EVIDENCE.source_state = lambda: (commit, "clean")
    frame.record(gate, published, ["k3-gate-published", "k3-gate-board"])

steps = stand / "gate" / "record" / "steps"
put(steps / "k3-gate-published.txt", "BE_MVP_K3_GATE[k3-gate-published]: "
    f"PASS files=1 pins_sha256={sha(published)}\n")
put(steps / "k3-gate-board.txt", "BE_MVP_K3_GATE[k3-gate-board]: PASS\n")
seal(stand / "gate", commit_a)
first = plans["first"].split(":")[0]

def edit(path, change):
    data = json.loads(path.read_text())
    change(data)
    path.write_text(json.dumps(data))

def variant(name, before=None, after=None, commit=commit_a):
    gate = stand / name
    shutil.copytree(stand / "gate", gate)
    board = gate / "images" / first / "board.json"
    if before:
        edit(board, before)
    seal(gate, commit)
    if after:
        after(gate / "record" / "gate.txt", board)

no_terminal = put(stand / "files" / first / "no-terminal.json", json.dumps(
    {"schema": "be-mvp-expect-v1", "scenario": first}))
replace = lambda path, old, new: path.write_text(path.read_text().replace(
    old, new))
variant("gate-failed", after=lambda text, board: replace(
    text, "BE_MVP_K3_GATE: PASS", "BE_MVP_K3_GATE: FAIL"))
variant("gate-noboard", after=lambda text, board: replace(
    text, "steps=k3-gate-published,k3-gate-board", "steps=k3-gate-published"))
variant("gate-unlisted", after=lambda text, board: edit(
    board, lambda data: data.update(note="changed")))
variant("gate-image", before=lambda data: data.update(image="anchor"))
variant("gate-sitting", before=lambda data: data.update(sitting="second"))
variant("gate-digest", before=lambda data: data["board_image"].update(
    sha256="0" * 64))
variant("gate-terminal", before=lambda data: data.update(
    expectation=no_terminal))
variant("gate-c", commit=commit_c)
lines = lambda keep: "".join(f"{line}\n" for line in map(keep, pins) if line)
other = lambda kind: lambda line: (
    line.split(" sha256=")[0] + f" sha256={'f' * 64} " + line.split()[-1]
    if line.startswith(f"{kind} {first} ") else line)
without = lambda kind: lambda line: (
    None if line.startswith(f"{kind} {first} ") else line)
put(stand / "sitting-pins.txt", lines(str))
for kind in ("firmware", "card"):
    put(stand / f"pins-no-{kind}.txt", lines(without(kind)))
    put(stand / f"pins-other-{kind}.txt", lines(other(kind)))
for name, change, sums in (
        ("cards-sha", lambda data: data.update(card_sha256="e" * 64), True),
        ("cards-sums", lambda data: data.update(note="changed"), False),
        ("cards-image", lambda data: data.update(image="anchor"), True)):
    shutil.copytree(stand / "cards", stand / name)
    path = stand / name / first / "card.json"
    edit(path, change)
    if sums:
        put(path.parent / "SHA256SUMS", f"{sha(path)}  card.json\n")
put(stand / "observed-standin.json", json.dumps(
    {"schema": "be-mvp-k3-observed-v1", "stand_in": True}))
fastboot = {"bInterfaceClass": "ff", "bInterfaceSubClass": "42",
            "bInterfaceProtocol": "03"}
hub = {"1-1": {"idVendor": "1234", "idProduct": "0001"},
       "1-1:1.0": {"bInterfaceClass": "09", "bInterfaceSubClass": "00",
                   "bInterfaceProtocol": "00"}}
for name, entries in (
        ("clean", hub),
        ("fastboot", dict(hub, **{"1-3": {"idVendor": "1234",
                                          "idProduct": "0003"},
                                  "1-3:1.0": fastboot})),
        ("rom", dict(hub, **{"1-2": {"idVendor": "361c", "idProduct": "1001"},
                             "1-2:1.0": fastboot})),
        ("unreadable", dict(hub, **{"1-4": {"idVendor": None}}))):
    for entry, attributes in entries.items():
        for key, value in attributes.items():
            path = stand / "usb" / name / entry / key
            if value is None:
                path.mkdir(parents=True)
            else:
                put(path, f"{value}\n")

# --write-card-fixtures' options, then IMAGE=EXPECT:BOARD_IMAGE[:REFERENCE]
# for each image, the board's own (session.mk's K3B_SESSION_CAPTURES).
written, mvp = stand / "written", pathlib.Path(sys.argv[9])
link = lambda path: {"file": path.relative_to(build).as_posix(),
                     "sha256": sha(path)}
subprocess.run([sys.executable, "-I", "-B", str(mvp / "tests/test-k3-form.py"),
                "--write-card-fixtures", str(written), "--memory", "16 GiB",
                "--build-root", str(build), "--fixtures",
                str(mvp / "k3/fixtures/form"), *sys.argv[10:]], check=True)
shutil.copytree(stand / "gate", stand / "gate-written")
for plan in plans.values():
    for image in (entry.split(":")[0] for entry in plan.split()):
        path = stand / "gate-written" / "images" / image / "board.json"
        board = json.loads(path.read_text())
        made = json.loads((written / image / "board.json").read_text())
        args = json.loads((written / image / "card-args.json").read_text())
        made.update({key: board[key] for key in (
            "staged_name", "tree", "root", "check")}, **{key: link(
                pathlib.Path(args[args.index(f"--{option}") + 1])) for
                key, option in (("expectation", "expect"),
                                ("reference", "reference"))})
        made["firmware"] = dict(board["firmware"], **{
            key: made["firmware"][key] for key in ("load", "entry")})
        path.write_text(json.dumps(made, indent=1, sort_keys=True))
seal(stand / "gate-written", commit_a)
EOF
# anchor's shell image's written capture: its expectation, the nonce that
# its capture echoes, and its session file (the stand-in source's copy).
typed_expect=$("$python" -I -B -c 'import json, sys
words = json.load(open(sys.argv[1]))
print(words[words.index("--expect") + 1])' "$stand/written/anchor-shell/card-args.json")
typed_nonce=$(cat -- "$stand/written/anchor-shell/nonce.txt")
typed_session=${stand_sessions[anchor-shell]:-}
[ -f "$typed_expect" ] && [[ $typed_nonce =~ ^[0-9a-f]{16}$ ]] &&
	[ -f "$typed_session" ] || fail "no written capture of anchor-shell's typed session"

# ---------------------------------------------------------------- helpers
# Each plan's step indexes, from status (which contacts nothing).
declare -A index=()
for name in first second mvp2-a mvp2-b typed; do
	plan=plan_${name/-/_} form=second
	[ "$name" != first ] || form=first
	K3_RUN_ROOT=$out/no-sitting "$python" -I -B "$sitting_tool" \
		--sitting "$name" --form "$form" --plan "${!plan}" --build "$build" \
		--gate "$stand/gate" --cards "$stand/cards" --usb "$stand/usb/clean" \
		--source "$stand/source" status >"$out/status-$name.txt"
	while read -r word number step _; do
		[ "$word" != step ] || index[$name:$step]=$number
	done <"$out/status-$name.txt"
done

# image_of SITTING S: session S's image.
image_of() {
	local plan=plan_${1/-/_} sessions

	read -r -a sessions <<<"${!plan}"
	printf '%s\n' "${sessions[$2 - 1]%%:*}"
}

# drive NAME STATUS ROOT SITTING STEP [ARGUMENT...]: the driver's command
# line, as the recipe's, with the stand-ins for its fixed paths (an
# argument gate=, cards=, source=, pins=, or observed= names another under
# OUT/stand, usb= another bus, observed=none none), the run root's serial log, and
# what the step needs (his word, his time, the rehearsal's date) unless a
# VAR=VALUE gives another value or -VAR none; tool= runs another copy of
# the driver (beside's).
drive() {
	local name=$1 want=$2 root=$3 sitting=$4 step=$5 argument plan observed=
	local last='' form=second entry
	local driver=$sitting_tool
	local gate=$stand/gate cards=$stand/cards usb=$stand/usb/clean
	local source=$stand/source pins=$stand/sitting-pins.txt
	local -A vars=([K3_RUN_ROOT]=$root [K3_SERIAL_LOG]=$K3_SERIAL_LOG)
	local -a settings=() sessions=()
	shift 5
	plan=plan_${sitting/-/_}
	[ "$sitting" = first ] || observed=$stand/observed-standin.json last=yes
	[ "$sitting" != first ] || form=first
	# The plan's shell images, each with its session file, as session.mk
	# gives them, the stand-in source's copy.
	for entry in ${!plan}; do
		[ -z "${stand_sessions[${entry%%:*}]:-}" ] ||
			sessions+=(--session-file "${entry%%:*}=${stand_sessions[${entry%%:*}]}")
	done
	if [ -f "$root/sitting/plan.txt" ]; then
		vars[K3_SERIAL_LOG]=$(sed -n 's/^serial_log=//p' "$root/sitting/plan.txt")
	fi
	case $step in
	begin)
		vars[K3_WORD]=human-authorized:sitting-$sitting vars[K3_HUMAN_SAID]=$now
		[ "$sitting" != first ] || vars[K3_REHEARSAL]=$today
		;;
	card-in-*)
		vars[K3_WORD]=human-authorized:session-$(image_of "$sitting" "${step#card-in-}")
		vars[K3_HUMAN_SAID]=$now
		;;
	card-out-*) vars[K3_HUMAN_SAID]=$now ;;
	esac
	for argument; do
		case $argument in
		gate=*) gate=$stand/${argument#gate=} ;;
		cards=*) cards=$stand/${argument#cards=} ;;
		source=*) source=$stand/${argument#source=} ;;
		pins=*) pins=$stand/${argument#pins=} ;;
		usb=*) usb=$stand/usb/${argument#usb=} ;;
		observed=none) observed= ;;
		observed=*) observed=$stand/${argument#observed=} ;;
		tool=*) driver=${argument#tool=} ;;
		-*) unset "vars[${argument#-}]" ;;
		*=*) vars[${argument%%=*}]=${argument#*=} ;;
		esac
	done
	for argument in "${!vars[@]}"; do
		settings+=("$argument=${vars[$argument]}")
	done
	expect "$name" "$want" env "${settings[@]}" "$python" -I -B \
		"$driver" --sitting "$sitting" --form "$form" \
		${last:+--last} --plan "${!plan}" \
		--build "$build" --gate "$gate" --cards "$cards" --usb "$usb" \
		--source "$source" --sitting-pins "$pins" \
		${observed:+--observed "$observed"} "${sessions[@]}" "$step"
}

# wrapper NAME STATUS ROOT STEP [VAR=VALUE...]: ./mvp/mvp k3-sitting
# itself, as it is typed at a sitting.
wrapper() {
	local name=$1 want=$2 root=$3 step=$4
	shift 4
	expect "$name" "$want" "$mvp_dir/mvp" k3-sitting "$step" \
		"K3_RUN_ROOT=$root" "K3_SERIAL_LOG=$K3_SERIAL_LOG" "$@"
}

# beside NAME KIND: OUT/beside/NAME/mvp, a tree whose tools/ holds a copy
# of the driver and a stand-in of KIND as k3-card-device.py, beside a link
# to each other file of the tree's tools/ (its own k3-card-device.py as
# k3-card-device.tree.py) and links to its src/, tests/, guest/, and k3/,
# so that the copy's steps call the stand-in in place of that tool and
# the tree's for every other; prints the copy's path. KIND root: the
# tree's tool, its System's caller the uid 4242 (as in its own test),
# for a caller of uid 0, whom that tool refuses first (the evaluator's
# container); silent: a tool that passes and prints no removal command;
# judge: the tree's tool, and tests/ a directory of links to the tree's
# tests but check-restart.py, a stand-in of restart's judge whose first
# verdict is a margin and each after it a pass; judge-restart: the same,
# its margin the judge's record of one slow restart that G0 asked for,
# measured twice (two findings, and the judge's line of that request).
beside() {
	local directory=$out/beside/$1 file
	[ ! -e "$directory" ] || fail "beside: $directory exists"
	mkdir -p -- "$directory/mvp/tools"
	for file in src tests guest k3; do
		ln -s -- "$mvp_dir/$file" "$directory/mvp/$file"
	done
	for file in "$tools"/*; do
		case ${file##*/} in
		k3-sitting.py) cp -- "$file" "$directory/mvp/tools/" ;;
		k3-card-device.py) ln -s -- "$file" "$directory/mvp/tools/k3-card-device.tree.py" ;;
		*) ln -s -- "$file" "$directory/mvp/tools/" ;;
		esac
	done
	cmp -s -- "$directory/mvp/tools/k3-sitting.py" "$sitting_tool" ||
		fail "beside: the copy is not the tree's driver"
	case $2 in
	root)
		cat >"$directory/mvp/tools/k3-card-device.py" <<'EOF'
import importlib.util, pathlib, sys
spec = importlib.util.spec_from_file_location(
    "card_device", pathlib.Path(__file__).parent / "k3-card-device.tree.py")
card_device = importlib.util.module_from_spec(spec)
spec.loader.exec_module(card_device)


class Caller(card_device.System):
    def uid(self):
        return 4242


sys.exit(card_device.main(sys.argv, Caller()))
EOF
		;;
	silent)
		printf 'print("BE_MVP_K3_CARD: PASS remove-command, and no removal command")\n' \
			>"$directory/mvp/tools/k3-card-device.py"
		;;
	judge | judge-restart)
		# The tree's card reader's tool, and in tests/ a stand-in of
		# restart's judge beside a link to each other file: its first
		# verdict a margin (margin.txt: its one finding a path above half
		# its window; for judge-restart, the judge's record of one slow
		# restart, its two measures tied by its call line), each after it
		# a pass, each in its --out record's last line and its exit
		# status, as the judge writes them.
		ln -s -- "$tools/k3-card-device.py" "$directory/mvp/tools/k3-card-device.py"
		rm -- "$directory/mvp/tests"
		mkdir -- "$directory/mvp/tests"
		for file in "$mvp_dir"/tests/*; do
			[ "${file##*/}" = check-restart.py ] ||
				ln -s -- "$file" "$directory/mvp/tests/"
		done
		if [ "$2" = judge ]; then
			printf '%s\n' 'finding: a stand-in path above half its window' \
				'BE_MVP_RESTART: MARGIN findings=1 witness=capture margin=1'
		else
			printf '%s\n' \
				'path domain=1 run=2 decision=5069163 handoff=273058 clear=1490238 copy=922830 hash=622113 entry=10584 report=878 path=8388864 window=16777216' \
				'call fid=pause domain=0 run=1 seq=1 path=532046 service=385822 window=16777216' \
				'call fid=restart domain=0 run=1 seq=9 path=8683859 service=8388864 window=16777216' \
				"finding path: VS domain 1's restart into run 2, 8388864 ticks, above half its window (16777216 ticks)" \
				'finding path: G0 run 1 request 9 (restart), 8683859 ticks, above half its window (16777216 ticks)' \
				'BE_MVP_RESTART: MARGIN findings=2 witness=capture margin=2'
		fi >"$directory/mvp/tests/margin.txt"
		cat >"$directory/mvp/tests/check-restart.py" <<'EOF'
import pathlib, sys
words = sys.argv[1:]
out = pathlib.Path(words[words.index("--out") + 1])
calls = pathlib.Path(__file__).with_name("judged.txt")
first = not calls.exists()
with calls.open("a", encoding="utf-8") as file:
    file.write(f"{' '.join(words)}\n")
if first:
    out.write_text(pathlib.Path(__file__).with_name("margin.txt").read_text(
        encoding="utf-8"), encoding="utf-8")
    sys.exit(1)
out.write_text("BE_MVP_RESTART: PASS findings=0 witness=capture "
               "margin=none\n", encoding="utf-8")
EOF
		;;
	*) fail "beside: no stand-in $2" ;;
	esac
	printf '%s\n' "$directory/mvp/tools/k3-sitting.py"
}

# card_tool_end CASE: end_args, the arguments that give the case's end its
# k3-card-device.py: none for the account; for uid 0, which that tool
# refuses, the copy beside its root stand-in, said in a NOTE line.
card_tool_end() {
	local driver
	end_args=()
	if [ "$EUID" = 0 ]; then
		driver=$(beside "$1" root)
		end_args=("tool=$driver")
		printf 'BE_MVP_RUN_TOOL[%s]: NOTE this account is uid 0, whom k3-card-device.py refuses: end ran a copy of the driver beside that tool run for the uid 4242, and its own remove-command was not called\n' "$1"
	fi
}

# record_of ROOT SITTING STEP VERDICT: a stand-in record of STEP's next
# attempt, in the driver's form, its last line VERDICT.
record_of() {
	local number=${index[$2:$3]} attempt=1

	[ ! -e "$1/sitting/steps/$number-$3-a1.txt" ] || attempt=2
	printf 'schema=be-mvp-k3-sitting-step-v1\nstep=%s\nindex=%s\nattempt=%s\nsitting=%s\nstarted=%s\nended=%s\n%s\n' \
		"$3" "$number" "$attempt" "$2" "$now" "$now" "$4" \
		>"$1/sitting/steps/$number-$3-a$attempt.txt"
}

# card_records ROOT IMAGE [SIZE]: a write record and a read-back of IMAGE,
# in k3-card-device.py's form, each passing, the read-back made after the
# write, on the card of SIZE bytes (4096, or the second card's 8192).
card_records() {
	local fields=$stand/card-$2.txt
	[ "${3:-4096}" = 4096 ] || fields=$stand/card2-$2.txt
	[ -d "$1/card" ] || mkdir -m 700 -- "$1/card"
	{ cat -- "$fields"
	  printf 'started=2026-01-02T10:00:00Z\nended=2026-01-02T10:10:00Z\nverdict=PASS\n'
	} >"$1/card/write-$2-1.txt"
	{ cat -- "$fields"
	  printf 'write_record=write-%s-1.txt sha256=%s\n' "$2" "$(sha "$1/card/write-$2-1.txt")"
	  printf 'started=2026-01-02T10:11:00Z\nended=2026-01-02T10:20:00Z\nverdict=PASS\n'
	} >"$1/card/readback-$2-1.txt"
}

# setup ROOT SITTING WORD: one change of a row's run root (case 31).
setup() {
	local root=$1 sitting=$2 word=$3 step kind files=() session
	case $word in
	passed:* | stopped:* | twice:*)
		kind=${word%%:*}
		IFS=, read -r -a files <<<"${word#*:}"
		for step in "${files[@]}"; do
			case $kind in
			passed) record_of "$root" "$sitting" "$step" verdict=PASS ;;
			*)
				record_of "$root" "$sitting" "$step" 'verdict=STOP stop=3 a stand-in stop'
				[ "$kind" = stopped ] ||
					record_of "$root" "$sitting" "$step" 'verdict=STOP stop=3 a stand-in stop'
				;;
			esac
		done
		;;
	closed)
		while read -r kind _ step _; do
			[ "$kind" != step ] || [ -e "$root/sitting/steps/${index[$sitting:$step]}-$step-a1.txt" ] ||
				record_of "$root" "$sitting" "$step" verdict=PASS
		done <"$out/status-$sitting.txt"
		;;
	in:* | out:*)
		session=${word#*:}
		printf 'card=%s session=%s image=%s step=card-%s-%s said=%s recorded=%s log_offset=0\n' \
			"${word%%:*}" "$session" "$(image_of "$sitting" "$session")" \
			"${word%%:*}" "$session" "$now" "$now" >>"$root/card-slot.txt"
		;;
	cards:*) row_image=${word#cards:}; card_records "$root" "$row_image" ;;
	write:* | read:* | both:*)
		kind=${word%%:*} word=${word#*:}
		[ "$kind" = read ] || files+=("$root/card/write-$row_image-1.txt")
		[ "$kind" = write ] || files+=("$root/card/readback-$row_image-1.txt")
		sed -i "s|^${word%%=*}=.*|$word|" -- "${files[@]}"
		;;
	noread) rm -f -- "$root/card/readback-$row_image-1.txt" ;;
	readof:*)
		mv -- "$root/card/readback-$row_image-1.txt" \
			"$root/card/readback-${word#readof:}-1.txt"
		;;
	mode:*) chmod "${word#mode:}" -- "$root" ;;
	planonly)
		mkdir -m 700 -- "$root/sitting"
		cp -- "$base_first/sitting/plan.txt" "$root/sitting/"
		;;
	link) mv -- "$root" "$root.target" && ln -s -- "$root.target" "$root" ;;
	*) fail "a row's setup $word is not known" ;;
	esac
}

# contacts ROOT: the fakes' logs and the run root's console and card files,
# each by its SHA-256, or none.
contacts() {
	local file
	for file in "$FAKE_UBOOT/tmux.log" "$FAKE_UBOOT/received.log" \
		"$FAKE_K3CTL/commands.log" "$FAKE_K3_BOARD/commands.log" \
		"$1/session.txt" "$1/keys.log" "$1/resets.tsv" "$1/console.state" \
		"$1/card-slot.txt"; do
		if [ -f "$file" ]; then sha "$file"; else echo none; fi
	done
}

count() {
	if [ -e "$1" ]; then find -L "$1" -maxdepth 1 -type f | wc -l; else echo 0; fi
}

# ------------------------------------------------------------ the bases
# F and S: the first and the second sitting after begin, preflight, and
# stage, each by the real steps on a board of its own; N, a new run root.
for name in first second; do
	board "base-$name"
	for step in begin preflight stage; do
		drive "base-$name.$step" 0 "$K3_RUN_ROOT" "$name" "$step"
	done
	declare "base_$name=$K3_RUN_ROOT"
done
[ -n "${base_first:-}" ] && [ -n "${base_second:-}" ] || fail "no bases"

# ------------------------------------------------------- 3: declarations
case_declarations() {
	local entry image sitting plan found=0 mvp2_a mvp2_b
	[ "$plan_first" = two-guests-off:3:be-mvp-two-guests-off-gcc.img ] ||
		fail "sitting-declarations: the first sitting's plan is $plan_first"
	[ "$plan_second" = "anchor:3:be-mvp-anchor-gcc.img k3-breach-g1:1:be-mvp-anchor-k3-breach-g1-gcc.img k3-breach-c:1:be-mvp-anchor-k3-breach-c-gcc.img" ] ||
		fail "sitting-declarations: the second sitting's plan is $plan_second"
	for entry in $K3_SITTING_IMAGES; do
		image=${entry%%=*} sitting=${entry#*=} plan=plan_$sitting
		[[ " ${!plan} " == *" $image:"* ]] ||
			fail "sitting-declarations: $image's sitting $sitting does not plan it"
		found=$((found + 1))
	done
	[ "$found" = 4 ] || fail "sitting-declarations: $found images, not 4"
	[ "$(grep -c '^step ' "$out/status-first.txt")" = 11 ] &&
		[ "$(grep -c '^step ' "$out/status-second.txt")" = 19 ] ||
		fail "sitting-declarations: the plans' steps are not 11 and 19"
	# MVP 2.0's two sittings: their order, each image under test in one
	# of them, of the second form, as its sitting is; and their steps.
	read -r -a mvp2_a <<<"$plan_mvp2_a"
	read -r -a mvp2_b <<<"$plan_mvp2_b"
	[ "$(printf '%s ' "${mvp2_a[@]}" | sed 's/:be-mvp-[a-z0-9-]*-gcc\.img / /g')" = \
		"anchor:3 restart:3+2 remap:3 k3-breach-g1:2 k3-breach-c:2 " ] &&
		[ "$(printf '%s ' "${mvp2_b[@]}" | sed 's/:be-mvp-[a-z0-9-]*-gcc\.img / /g')" = \
			"two-guests:3 te-poc:3 two-guests-shell:2 te-poc-shell:2 anchor-shell:2 " ] ||
		fail "sitting-declarations: MVP 2.0's plans are $plan_mvp2_a; $plan_mvp2_b"
	found=0
	for entry in $K3_SITTING_TABLE; do
		image=${entry%%=*} sitting=${entry#*=}
		[ "$sitting" = second ] &&
			[ "$(printf '%s\n' "${mvp2_a[@]}" "${mvp2_b[@]}" | grep -c "^$image:")" = 1 ] ||
			fail "sitting-declarations: $image, of the form $sitting, is not in one of MVP 2.0's sittings"
		found=$((found + 1))
	done
	[ "$found" = 10 ] && [ "$((${#mvp2_a[@]} + ${#mvp2_b[@]}))" = 10 ] ||
		fail "sitting-declarations: $found images under test, not the ten of MVP 2.0's plans"
	[ "$(grep -c '^step ' "$out/status-mvp2-a.txt")" = 35 ] &&
		[ "$(grep -c '^step ' "$out/status-mvp2-b.txt")" = 32 ] ||
		fail "sitting-declarations: MVP 2.0's plans' steps are not 35 and 32"
	# The three shell images, each with its scenario's session file, the
	# one that its expectation names; no other image has one.
	[ "$(printf '%s\n' "${!plan_sessions[@]}" | sort | tr '\n' ' ')" = \
		'anchor-shell te-poc-shell two-guests-shell ' ] ||
		fail "sitting-declarations: the session files are of ${!plan_sessions[*]}"
	for image in "${!plan_sessions[@]}"; do
		[ "${plan_sessions[$image]}" = "$mvp_dir/scenarios/${image%-shell}/sessions/shell.json" ] ||
			fail "sitting-declarations: $image's session file is ${plan_sessions[$image]}"
	done
	[ "$plan_typed" = "anchor-shell:2:be-mvp-anchor-shell-gcc.img restart:3+2:be-mvp-restart-gcc.img" ] ||
		fail "sitting-declarations: the dry run's typed sitting is $plan_typed"
	[ "$plan_never" = "anchor:3:be-mvp-anchor-gcc.img restart:3+2:be-mvp-restart-gcc.img" ] ||
		fail "sitting-declarations: the dry run's sitting never is $plan_never"
	pass sitting-declarations "two-guests-off:3; anchor:3 k3-breach-g1:1 k3-breach-c:1; each image's sitting plans it; 11 and 19 steps; MVP 2.0's mvp2-a and mvp2-b in their order, each of the ten images under test in one, of their form, restart with two spare boots; 35 and 32 steps; a session file for each of the three shell images alone, its scenario's; the dry run's own sittings, typed (anchor-shell, restart) and never (anchor, restart), each entry as MVP 2.0's sittings have it"
}

# ------------------------------------------------- 19: the order, in part
case_order() {
	local root
	board order
	root=$K3_RUN_ROOT
	drive order.begin 0 "$root" first begin
	has "$root/sitting/steps/01-begin-a1.txt" verdict=PASS \
		word=human-authorized:sitting-first "said=$now"
	"$python" -B -c 'import json, sys
path = sys.argv[1] + "/config.json"
config = json.load(open(path))
config["hsm_detected"] = sys.argv[2] == "true"
json.dump(config, open(path, "w"))' "$FAKE_K3_BOARD" false
	drive order.preflight-1 1 "$root" first preflight
	grep -q '^BE_MVP_K3_SITTING: STOP step=preflight attempt=1 stop=8 the preflight did not pass: BE_MVP_PREFLIGHT: STOP ' \
		"$out/order.preflight-1.txt" || fail "order: the preflight's stop is not stop 8"
	drive order.preflight-refused 5 "$root" first preflight
	grep -q 'REFUSED preflight: preflight stopped; K3_SITTING_RESUME=preflight takes it up' \
		"$out/order.preflight-refused.txt" || fail "order: a stopped step ran again"
	drive order.stage-refused 5 "$root" first stage
	grep -q 'REFUSED stage: the sitting stopped at preflight' \
		"$out/order.stage-refused.txt" || fail "order: a step ran after a stop"
	"$python" -B -c 'import json, sys
path = sys.argv[1] + "/config.json"
config = json.load(open(path))
config["hsm_detected"] = True
json.dump(config, open(path, "w"))' "$FAKE_K3_BOARD"
	drive order.preflight-2 0 "$root" first preflight K3_SITTING_RESUME=preflight
	has "$root/sitting/steps/02-preflight-a2.txt" resumed=preflight \
		partition_number=6 verdict=PASS
	grep -q '^set_aside preflight-before to=sitting/logs/02-preflight-a1-preflight-before$' \
		"$root/sitting/steps/02-preflight-a2.txt" ||
		fail "order: the stopped attempt's output was not set aside"
	drive order.preflight-again 5 "$root" first preflight
	grep -q 'preflight has passed; a step that has passed is not run twice' \
		"$out/order.preflight-again.txt" || fail "order: a step ran twice"
	printf '{"fedora": "down", "boot_id": "00000000-0000-4000-8000-000000000001", "boots": 1}\n' \
		>"$FAKE_K3_BOARD/state.json"
	drive order.stage-1 1 "$root" first stage
	drive order.stage-2 1 "$root" first stage K3_SITTING_RESUME=stage
	grep -q '^BE_MVP_K3_SITTING: STOP step=stage attempt=2 stop=tool .*unreachable' \
		"$out/order.stage-2.txt" || fail "order: the staging's second stop"
	drive order.stage-3 5 "$root" first stage K3_SITTING_RESUME=stage
	grep -q 'REFUSED stage: B10: stage has failed twice; the tools do not try it a third time' \
		"$out/order.stage-3.txt" || fail "order: B10"
	drive order.status 0 "$root" first status
	has "$out/order.status.txt" 'step 01 begin passed' \
		'step 02 preflight passed' 'step 03 stage failed-twice' \
		'step 04 reading-0 not-run' card=out
	[ "$(grep -c REFUSED "$root/sitting/refusals.txt")" = 4 ] ||
		fail "order: the refusals are not in sitting/refusals.txt"
	[ ! -s "$FAKE_UBOOT/received.log" ] && [ ! -s "$FAKE_K3CTL/commands.log" ] ||
		fail "order: a key or a dongle command before any reading"
	# reading-0 stopped once (a read error), then taken up.
	nor_board order-reading '{"read_error": [1]}'
	root=$K3_RUN_ROOT
	for step in begin preflight stage; do
		drive "order-reading.$step" 0 "$root" first "$step"
	done
	drive order-reading.1 1 "$root" first reading-0
	grep -q '^BE_MVP_K3_SITTING: STOP step=reading-0 attempt=1 stop=3 sf read 1 did not print Read: OK; the board is left at the U-Boot prompt$' \
		"$out/order-reading.1.txt" || fail "order: reading-0's stop"
	drive order-reading.refused 5 "$root" first reading-0
	grep -q 'REFUSED reading-0: reading-0 stopped; K3_SITTING_RESUME=reading-0 takes it up' \
		"$out/order-reading.refused.txt" || fail "order: reading-0 ran again untaken"
	drive order-reading.2 0 "$root" first reading-0 K3_SITTING_RESUME=reading-0
	has "$root/sitting/steps/04-reading-0-a2.txt" resumed=reading-0 \
		'memory=16 GiB' compared=none verdict=PASS
	[ "$(grep -c '^attempt_utc=' "$root/readings/reading-0.txt")" = 2 ] ||
		fail "order: reading-0's record does not hold two attempts"
	pass sitting-order "begin; preflight stop 8, refused untaken, taken up (resumed=, set aside); stage refused after the stop, stopped twice, B10; status; reading-0 stop 3 (a read error), refused untaken, taken up: memory recorded, compared=none"
}

# ------------------------------------------------- 31: the refusals
# row ID BASE SETUP... -- STATUS TEXT drive|wrapper ARGUMENT...: one row of
# case 31's table on a copy of base BASE (F, S, or N, a new run root of mode
# 0700), changed by each SETUP word: its exit status, TEXT in its output,
# no fake contacted; a refusal of the driver's one more line in
# sitting/refusals.txt and no step record, a stop one step record more.
rows=0
row() {
	local id=$1 base=$2 root=$out/rows/$1 sitting=first want text how
	local before records refusals
	shift 2
	case $base in
	F) cp -a -- "$base_first" "$root" ;;
	S) cp -a -- "$base_second" "$root" && sitting=second ;;
	N) mkdir -m 700 -- "$root" ;;
	esac
	while [ "$1" != -- ]; do
		setup "$root" "$sitting" "$1"
		shift
	done
	want=$2 text=$3 how=$4
	shift 4
	before=$(contacts "$root")
	records=$(count "$root/sitting/steps")
	refusals=$(grep -c . "$root/sitting/refusals.txt" 2>/dev/null || true)
	if [ "$how" = drive ]; then
		[ "${1:-}" != second ] || { sitting=second; shift; }
		drive "row-$id" "$want" "$root" "$sitting" "$@"
	else
		wrapper "row-$id" "$want" "$root" "$@"
	fi
	grep -qF -- "$text" "$out/row-$id.txt" ||
		fail "row $id: its output lacks '$text': $(tr '\n' '|' <"$out/row-$id.txt")"
	[ "$(contacts "$root")" = "$before" ] || fail "row $id: a fake or the run root's console or card files changed"
	case $want:$how in
	5:drive)
		[ "$(count "$root/sitting/steps")" = "$records" ] || fail "row $id: a step record was made"
		[ ! -d "$root/sitting" ] || [ -L "$root" ] ||
			[ "$(grep -c . "$root/sitting/refusals.txt")" = $((${refusals:-0} + 1)) ] ||
			fail "row $id: its refusal is not in sitting/refusals.txt"
		;;
	1:drive)
		[ "$(count "$root/sitting/steps")" = $((records + 1)) ] || fail "row $id: no step record of its stop"
		;;
	*) [ "$(count "$root/sitting/steps")" = "$records" ] || fail "row $id: a step record was made" ;;
	esac
	rows=$((rows + 1))
}

case_refusals() {
	local in3=passed:reading-0,card-in-1,boot-1.1,boot-1.2,boot-1.3
	local tgo=two-guests-off
	board rows
	mkdir -p -- "$out/rows"
	row 31.1 N -- 2 'FAIL MVP rejects command-line K3_SITTING value' wrapper begin K3_SITTING=Third
	row 31.75 N -- 2 'needs K3_SITTING, one of the sittings: first second mvp2-a mvp2-b' wrapper begin K3_SITTING=third
	row 31.2 N -- 2 './mvp k3-sitting STEP K3_SITTING=NAME' wrapper boot-1 K3_SITTING=first
	row 31.3 F stopped:reading-0 -- 2 'FAIL MVP rejects command-line K3_SITTING_RESUME value' wrapper reading-0 K3_SITTING=first K3_SITTING_RESUME=../reading-0
	row 31.4 N -- 5 'REFUSED preflight: no sitting in K3_RUN_ROOT; begin first' drive preflight
	row 31.5 F -- 5 'reading-0 has not passed' drive card-in-1
	row 31.6 F passed:reading-0 -- 5 'card-in-1 has not passed' drive boot-1.1
	row 31.7 F -- 5 'stage has passed' drive stage
	row 31.8 F stopped:reading-0 -- 5 'K3_SITTING_RESUME=reading-0 takes it up' drive reading-0
	row 31.9 F stopped:reading-0 -- 5 'names stage, not reading-0' drive reading-0 K3_SITTING_RESUME=stage
	row 31.10 F twice:reading-0 -- 5 'B10: reading-0 has failed twice; the tools do not try it a third time' drive reading-0 K3_SITTING_RESUME=reading-0
	row 31.11 F closed -- 5 'the sitting is closed' drive reading-1
	row 31.12 F closed -- 5 'the sitting is closed' drive end
	row 31.13 S passed:reading-0,card-in-1,boot-1.1 stopped:boot-1.2 passed:card-out-1,reading-1 in:1 out:1 -- 5 'the sitting stopped at boot-1.2' drive second boot-1.3
	row 31.14 S passed:reading-0,card-in-1,boot-1.1 stopped:boot-1.2 passed:card-out-1,reading-1 in:1 out:1 -- 5 'the sitting stopped at boot-1.2' drive second card-in-2
	row 31.15 F passed:reading-0,card-in-1,boot-1.1 stopped:boot-1.2 in:1 -- 5 'the card is recorded in' drive end
	row 31.16 N -- 2 'FAIL MVP rejects command-line K3_WORD value' wrapper begin K3_SITTING=first K3_WORD=human-authorised:sitting-first
	row 31.17 N -- 5 'K3_WORD=human-authorized:sitting-first' drive begin -K3_WORD
	row 31.18 N -- 5 'sitting-second, not sitting-first' drive begin K3_WORD=human-authorized:sitting-second
	row 31.19 S passed:reading-0 -- 5 'K3_WORD=human-authorized:session-anchor' drive second card-in-1 -K3_WORD
	row 31.20 S passed:reading-0 -- 5 'session-k3-breach-g1, not session-anchor' drive second card-in-1 K3_WORD=human-authorized:session-k3-breach-g1
	row 31.21 N -- 2 'FAIL MVP rejects command-line K3_HUMAN_SAID value' wrapper begin K3_SITTING=first 'K3_HUMAN_SAID=2026-11-20 10:00:00'
	row 31.22 N -- 5 'needs K3_HUMAN_SAID' drive begin -K3_HUMAN_SAID
	row 31.23 F passed:reading-0 -- 5 'later than now' drive card-in-1 "K3_HUMAN_SAID=$(date -u -d '+5 minutes' +%Y-%m-%dT%H:%M:%SZ)"
	row 31.24 F passed:reading-0 -- 5 'before reading-0 ended' drive card-in-1 K3_HUMAN_SAID=2026-01-01T00:00:00Z
	row 31.25 F passed:reading-0 -- 5 'not a real time' drive card-in-1 K3_HUMAN_SAID=2026-02-30T10:00:00Z
	row 31.26 F "$in3" in:1 -- 5 'needs K3_HUMAN_SAID' drive card-out-1 -K3_HUMAN_SAID
	row 31.27 F "$in3" in:1 -- 5 'before boot-1.3 ended' drive card-out-1 K3_HUMAN_SAID=2026-01-01T00:00:00Z
	row 31.28 N -- 2 'FAIL MVP rejects command-line K3_REHEARSAL value' wrapper begin K3_SITTING=first K3_REHEARSAL=17-11-2026
	row 31.29 N -- 5 'B12' drive begin -K3_REHEARSAL
	row 31.30 N -- 5 'after today' drive begin "K3_REHEARSAL=$(date -u -d tomorrow +%F)"
	row 31.31 F passed:reading-0 -- 5 "no write record of $tgo" drive card-in-1
	row 31.32 F passed:reading-0 "cards:$tgo" write:verdict=STOP -- 5 'did not pass' drive card-in-1
	row 31.33 F passed:reading-0 "cards:$tgo" noread -- 5 "no read-back of write-$tgo-" drive card-in-1
	row 31.34 F passed:reading-0 "cards:$tgo" readof:anchor -- 5 "no read-back of write-$tgo-" drive card-in-1
	row 31.35 F passed:reading-0 "cards:$tgo" read:verdict=FAIL -- 5 'the read-back did not pass' drive card-in-1
	row 31.36 F passed:reading-0 "cards:$tgo" "read:write_record=write-$tgo-2.txt" -- 5 "names write-$tgo-" drive card-in-1
	row 31.37 F passed:reading-0 "cards:$tgo" read:started=2026-01-02T10:05:00Z -- 5 'started before its write ended' drive card-in-1
	row 31.38 F passed:reading-0 "cards:$tgo" "read:card_sha256=$(printf '%064d' 7)" -- 5 'differ in card_sha256' drive card-in-1
	row 31.39 F passed:reading-0 "cards:$tgo" "both:firmware_sha256=$(printf '%064d' 7)" -- 5 "not the sitting pin's firmware" drive card-in-1
	row 31.40 F passed:reading-0 "cards:$tgo" -- 5 "no firmware line for $tgo" drive card-in-1 pins=pins-no-firmware.txt
	row 31.41 F passed:reading-0 "cards:$tgo" -- 5 "not the sitting pin's card" drive card-in-1 pins=pins-other-card.txt
	row 31.42 F passed:reading-0 "cards:$tgo" -- 5 "no card line for $tgo" drive card-in-1 pins=pins-no-card.txt
	row 31.43 F passed:reading-0 "cards:$tgo" both:be_part=7 -- 5 'be_part' drive card-in-1
	row 31.44 F passed:reading-0 "cards:$tgo" both:be_image=be-mvp-other-gcc.img -- 5 'is not staged' drive card-in-1
	row 31.45 S passed:reading-0 cards:anchor both:be_image=be-mvp-anchor-k3-breach-g1-gcc.img -- 5 'staged_name' drive second card-in-1
	row 31.46 F passed:reading-0 "cards:$tgo" -- 5 "card.json's card_sha256" drive card-in-1 cards=cards-sha
	row 31.47 F passed:reading-0 "cards:$tgo" -- 5 'SHA256SUMS' drive card-in-1 cards=cards-sums
	row 31.48 F passed:reading-0 "cards:$tgo" -- 5 'card.json names' drive card-in-1 cards=cards-image
	row 31.49 F passed:reading-0 "cards:$tgo" -- 1 'STOP step=card-in-1 attempt=1 stop=j a fastboot interface' drive card-in-1 usb=fastboot
	row 31.50 F passed:reading-0 "cards:$tgo" -- 1 "stop=j the boot ROM's download device" drive card-in-1 usb=rom
	row 31.51 F "$in3,card-out-1" in:1 out:1 -- 1 'STOP step=reading-1 attempt=1 stop=j a fastboot interface' drive reading-1 usb=fastboot
	row 31.52 F passed:reading-0 "cards:$tgo" -- 1 "the workstation's bus cannot be read" drive card-in-1 usb=unreadable
	row 31.53 N -- 5 'no gate record' drive begin gate=none
	row 31.54 N -- 5 "the gate's record did not pass" drive begin gate=gate-failed
	row 31.55 N -- 5 'k3-gate-board' drive begin gate=gate-noboard
	row 31.56 N -- 5 "not the gate's" drive begin gate=gate-unlisted
	row 31.57 N -- 5 'names anchor' drive begin gate=gate-image
	row 31.58 N -- 5 'names sitting second' drive begin gate=gate-sitting
	row 31.59 N -- 5 'board_image' drive begin gate=gate-digest
	row 31.60 N -- 5 'terminal_regex' drive begin gate=gate-terminal
	row 31.61 N -- 5 'no firmware line' drive begin pins=pins-no-firmware.txt
	row 31.62 N -- 5 "not board.json's firmware" drive begin pins=pins-other-firmware.txt
	row 31.63 N -- 5 'observed.json' drive second begin observed=none
	row 31.64 N planonly -- 5 'holds a sitting' drive begin
	row 31.65 N mode:0750 -- 5 '0700' drive begin
	row 31.66 N link -- 5 'symbolic link' drive begin
	row 31.67 N -- 5 "changed since the gate's commit" drive begin source=source-c
	row 31.68 N -- 5 'not an ancestor' drive begin gate=gate-c
	# Each step's own rule on the card's state, behind the order's.
	row 31.71 F passed:reading-0,card-in-1 -- 5 "boot-1.1 needs session 1's card recorded in" drive boot-1.1
	row 31.72 F passed:reading-0 in:1 -- 5 'card-in-1 needs the card recorded out' drive card-in-1
	row 31.74 F "$in3" -- 5 "card-out-1 needs session 1's card recorded in" drive card-out-1
	row 31.73 N -- 2 'refused K3_SITTING_STEP=end' wrapper begin K3_SITTING=first K3_SITTING_STEP=end
	# status through the wrapper prints the recipe's fixed inputs.
	row 31.69 N -- 0 'input observed=none' wrapper status K3_SITTING=first
	row 31.70 N -- 0 "input observed=$repo_root/mvp/k3/observed.json" wrapper status K3_SITTING=second
	# The recipe's session files, for the shell images of the plan alone.
	row 31.76 N -- 0 "input session_files=$(for image in two-guests-shell te-poc-shell anchor-shell; do
		printf '%s=%s ' "$image" "$repo_root/mvp/scenarios/${image%-shell}/sessions/shell.json"; done | sed 's/ $//')" \
		wrapper status K3_SITTING=mvp2-b
	row 31.77 N -- 0 'input session_files=none' wrapper status K3_SITTING=mvp2-a
	for name in 31.69 31.70; do
		has "$out/row-$name.txt" "input build=$repo_root/build/mvp" \
			"input gate=$repo_root/build/mvp/k3/gate" \
			"input cards=$repo_root/build/mvp/k3/card" \
			'input usb=/sys/bus/usb/devices' "input source=$repo_root" \
			"input sitting_pins=$repo_root/mvp/k3/sitting-pins.txt"
	done
	has "$out/row-31.69.txt" "input plan=$plan_first"
	has "$out/row-31.70.txt" "input plan=$plan_second"
	# begin's own check of the card mode: the driver's copy beside a
	# capture checker without it.
	mkdir -p -- "$out/no-card-mode/tools" "$out/no-card-mode/tests"
	mkdir -m 700 -- "$out/rows/no-card-mode"
	cp -- "$sitting_tool" "$out/no-card-mode/tools/"
	printf 'print("usage: check-capture.py [--mode {direct,kexec,uboot}]")\n' \
		>"$out/no-card-mode/tests/check-capture.py"
	sitting_tool=$out/no-card-mode/tools/k3-sitting.py drive no-card-mode 5 \
		"$out/rows/no-card-mode" first begin
	grep -qF "REFUSED begin: tests/check-capture.py has no card mode (--mode card)" \
		"$out/no-card-mode.txt" || fail "sitting-refusals: begin without the card mode"
	pass sitting-refusals "$rows rows: each its exit status and reason, no fake contacted; status's recipe inputs through the wrapper; begin beside a checker without the card mode"
}

# ------------------------------------------------------ the console's rule
# The first sitting's boot from a card as its console showed it, the
# values made up, in printf %b's form: the boot ROM's four lines (the first
# after two NULs), then the SPL's banner and two lines; then nothing.
card_rom='\0\0sys: 0x00000000\r\ntry sd...\r\nbm:3\r\nj...\r\n\r\n'
card_spl='U-Boot SPL 2022.10 (stand-in)\r\nDDR Part Number: stand-in, Size: 0MB, Data Rate: 0MT/s\r\nDDR training consume 0ms\r\n'
# The reading's eight lines (S3-E item 9), as this dry run's own list.
reading_lines=('sf probe' 'sf read 0x140000000 0x0 0x800000'
	'md5sum 0x140000000 0x10000' 'md5sum 0x140010000 0xa000'
	'md5sum 0x14001a000 0x86000' 'md5sum 0x1400a0000 0x10000'
	'md5sum 0x1400b0000 0x750000' 'md5sum 0x140000000 0x800000')
shell_session=$mvp_dir/scenarios/two-guests/sessions/shell.json

# console_sitting NAME in|out: a fresh board, and stand_in_sitting.
console_sitting() {
	board "$1"
	stand_in_sitting "$1" "$2"
}

# stand_in_sitting NAME in|out: K3_RUN_ROOT a sitting's run root (a
# stand-in sitting/plan.txt) with its console session, the card recorded in
# or out.
stand_in_sitting() {
	mkdir -m 700 -- "$K3_RUN_ROOT" "$K3_RUN_ROOT/sitting"
	printf 'schema=be-mvp-k3-sitting-plan-v1\nsitting=first\n' \
		>"$K3_RUN_ROOT/sitting/plan.txt"
	printf 'card=out step=begin recorded=%s log_offset=0\n' "$now" \
		>"$K3_RUN_ROOT/card-slot.txt"
	[ "$2" = out ] || card_slot in
	expect "$1.start" 0 "$console" start
}

# card_slot in|out: the card so recorded in K3_RUN_ROOT's ledger.
card_slot() {
	printf 'card=%s session=1 image=two-guests-off step=card-%s-1 said=%s recorded=%s log_offset=0\n' \
		"$1" "$1" "$now" "$now" >>"$K3_RUN_ROOT/card-slot.txt"
}

# wait_state STATE: the fake U-Boot's state, waited for.
wait_state() {
	local _
	for _ in $(seq 200); do
		[ "$(uboot_state 2>/dev/null)" != "$1" ] || return 0
		sleep 0.05
	done
	fail "the fake board did not reach $1 (it is $(uboot_state))"
}

# halted: Fedora shut down on the fake board, which halts until a reset.
halted() {
	ssh "$fake_host" sudo -n systemctl reboot
	wait_state halted
}

# lines PATTERN FILE: FILE's lines that hold PATTERN, 0 without FILE.
lines() {
	if [ -f "$2" ]; then grep -c -- "$1" "$2" || true; else echo 0; fi
}

# sends: the fake tmux's send-keys commands so far.
sends() {
	lines '"send-keys"' "$FAKE_UBOOT/tmux.log"
}

refused_count() {
	lines '	refused	' "$K3_RUN_ROOT/keys.log"
}

# -------------------------------------------- 4: nothing typed, card in
case_card_typing() {
	local name
	console_sitting card-typing in
	expect card-typing.type 5 env K3_NOR_READ=human-authorized "$console" type 'sf probe'
	expect card-typing.diag 5 env K3_DIAGNOSTICS=human-authorized "$console" diag version
	expect card-typing.stop-autoboot 5 "$console" stop-autoboot
	expect card-typing.guest-type 5 env K3_GUEST_TYPING=human-authorized \
		"$console" guest-type "$shell_session" 0123456789abcdef "$out/card-typing-guest"
	expect card-typing.probe-type 5 env K3_GUEST_TYPING=human-authorized \
		"$console" probe-type "$out/card-typing-probe"
	for name in type diag stop-autoboot probe-type; do
		grep -qF "REFUSED $name: a card is recorded in (planning/mvp-m11-board-addendum.md, B-4); nothing was typed" \
			"$out/card-typing.$name.txt" || fail "card-typing: $name was not refused"
	done
	grep -qF "REFUSED guest-type: a card is recorded in (planning/mvp-m11-board-addendum.md, B-4), and its ledger's last line names no shell image's session file; nothing was typed" \
		"$out/card-typing.guest-type.txt" || fail "card-typing: guest-type was not refused"
	[ "$(sends)" = 0 ] && [ "$(refused_count)" = 5 ] ||
		fail "card-typing: a key was sent, or the keystroke log lacks a refusal"
	halted
	expect card-typing.reset 0 "$console" reset
	has "$out/card-typing.reset.txt" outcome=reset
	expect_dongle card-typing 'ping status ping reset ping status'
	card_slot out
	expect card-typing.stop 0 "$console" stop-autoboot
	expect card-typing.typed 0 env K3_NOR_READ=human-authorized "$console" type 'sf probe'
	grep -q '"line": "sf probe"' "$FAKE_UBOOT/received.log" ||
		fail "card-typing: the reading's line was not typed with the card out"
	pass sitting-card-typing "the card recorded in: type, diag, stop-autoboot, guest-type, probe-type each refused (exit 5), no send-keys, five refusals in the keystroke log; the reset pulses; the card out: s, then the reading's line typed"
}

# ---------------------------------------- 5: the rule, built to misbehave
# mutant NAME SED...: a copy of the console tool, each sed expression
# applied, beside the tree's k3-uboot.py.
mutant() {
	local directory=$out/mutants/$1
	shift
	mkdir -p -- "$directory"
	sed "$@" -- "$console" >"$directory/k3-console.sh"
	chmod +x -- "$directory/k3-console.sh"
	ln -sf -- "$tools/k3-uboot.py" "$directory/k3-uboot.py"
	cmp -s -- "$directory/k3-console.sh" "$console" &&
		fail "card-mutants: the copy $directory is the tool"
	printf '%s\n' "$directory/k3-console.sh"
}

# one_send FILE: whether FILE runs tmux send-keys at one place alone.
one_send() {
	[ "$(grep -v '^[[:space:]]*#' -- "$1" | grep -c 'tmux send-keys')" = 1 ]
}

case_card_mutants() {
	local name tool before entry='/^\tcard_refuse /d' press='s/^\t\tcard_out ||$/\t\ttrue ||/'
	console_sitting card-mutants out
	for name in entry press both; do
		case $name in
		entry) tool=$(mutant entry -e "$entry") ;;
		press) tool=$(mutant press -e "$press") ;;
		both) tool=$(mutant both -e "$entry" -e "$press") ;;
		esac
		# The board at its prompt, the card recorded out; then in.
		[ "$(uboot_state)" != fedora ] || halted
		expect "card-mutants.$name.reset" 0 "$console" reset
		expect "card-mutants.$name.stop" 0 "$console" stop-autoboot
		card_slot in
		before=$(sends)
		case $name in
		entry)
			expect card-mutants.entry.type 1 env K3_NOR_READ=human-authorized "$tool" type 'sf probe'
			grep -qF 'STOP stop=5 a card is recorded in (planning/mvp-m11-board-addendum.md, B-4); nothing more is sent' \
				"$out/card-mutants.entry.type.txt" || fail "card-mutants: press did not stop type"
			;;
		press)
			expect card-mutants.press.type 5 env K3_NOR_READ=human-authorized "$tool" type 'sf probe'
			grep -qF 'REFUSED type: a card is recorded in' "$out/card-mutants.press.type.txt" ||
				fail "card-mutants: the entry check did not refuse type"
			;;
		both)
			expect card-mutants.both.type 0 env K3_NOR_READ=human-authorized "$tool" type 'sf probe'
			if [ "$(sends)" = "$before" ] ||
				! grep -q '"line": "sf probe"' "$FAKE_UBOOT/received.log"; then
				fail "card-mutants: without both checks no key reached the fake, so the case could not fail"
			fi
			card_slot out
			continue
			;;
		esac
		[ "$(sends)" = "$before" ] || fail "card-mutants: $name sent a key"
		expect "card-mutants.$name.reset-2" 0 "$console" reset
		expect "card-mutants.$name.stop-autoboot" "$([ "$name" = entry ] && echo 1 || echo 5)" \
			"$tool" stop-autoboot
		grep -qF "$([ "$name" = entry ] && echo 'STOP stop=5 a card is recorded in' ||
			echo 'REFUSED stop-autoboot: a card is recorded in')" \
			"$out/card-mutants.$name.stop-autoboot.txt" ||
			fail "card-mutants: stop-autoboot under $name"
		[ "$(sends)" = "$before" ] || fail "card-mutants: $name's stop-autoboot sent a key"
		wait_state fedora
		card_slot out
	done
	one_send "$console" || fail "card-mutants: tmux send-keys is not at one place in the tool"
	# shellcheck disable=SC2016 # the line as the copy holds it
	sed 's/^\t\t\tpress Enter$/\t\t\ttmux send-keys -t "$pane_id" Enter/' -- "$console" \
		>"$out/mutants/second-send.sh"
	! one_send "$out/mutants/second-send.sh" ||
		fail "card-mutants: the rule of one send-keys passes a copy with a second"
	pass sitting-card-mutants "the entry checks deleted: press stops type and stop-autoboot (stop 5), nothing sent; press's check deleted: the entry checks refuse each (exit 5); both deleted: a key reaches the fake; tmux send-keys at one place, and a copy with a second fails that rule"
}

# ------------------------------------------- 6: the ledger fails closed
case_card_state() {
	local name slot
	console_sitting card-state out
	slot=$K3_RUN_ROOT/card-slot.txt
	cp -- "$slot" "$out/card-state.slot"
	for name in absent link unreadable maybe cut space; do
		rm -f -- "$slot" "$slot.target"
		cp -- "$out/card-state.slot" "$slot"
		case $name in
		absent) rm -- "$slot" ;;
		link) mv -- "$slot" "$slot.target" && ln -s -- "$slot.target" "$slot" ;;
		unreadable)
			chmod 000 -- "$slot"
			if [ -r "$slot" ]; then
				printf 'BE_MVP_RUN_TOOL[sitting-card-state]: NOTE an unreadable ledger not tried: this account reads a file of mode 0000\n'
				chmod 600 -- "$slot"
				continue
			fi
			;;
		maybe) printf 'card=maybe\n' >>"$slot" ;;
		cut) printf 'card=out step=\n' >>"$slot" ;;
		space) printf 'card=out step=card-out-1 \n' >>"$slot" ;;
		esac
		expect "card-state.$name" 5 env K3_NOR_READ=human-authorized "$console" type 'sf probe'
		grep -qF 'REFUSED type: a card is recorded in' "$out/card-state.$name.txt" ||
			fail "card-state: a ledger $name did not refuse"
		[ ! -e "$slot" ] || [ -L "$slot" ] || chmod 600 -- "$slot"
	done
	rm -f -- "$slot" "$slot.target"
	cp -- "$out/card-state.slot" "$slot"
	[ "$(sends)" = 0 ] || fail "card-state: a key was sent"
	# A run root that is not a sitting's: no rule, MVP 1.0's template typed.
	rm -- "$K3_RUN_ROOT/sitting/plan.txt"
	card_slot in
	halted
	expect card-state.reset 0 "$console" reset
	expect card-state.stop 0 "$console" stop-autoboot
	expect card-state.version 0 "$console" type version
	grep -q '"line": "version"' "$FAKE_UBOOT/received.log" ||
		fail "card-state: MVP 1.0's template was not typed outside a sitting"
	pass sitting-card-state "absent, a symbolic link, unreadable, ending card=maybe, cut, or with a trailing space: each the card in, refused; outside a sitting's run root, MVP 1.0's template typed"
}

# ------------------------------------- 7: what a sitting's run root types
case_templates() {
	local line refusals
	console_sitting templates out
	for line in saveenv printenv 'setenv be_image be-mvp-two-guests-off-gcc.img' 'run be_go' 'nvme scan'; do
		expect templates.mvp 5 env K3_NOR_READ=human-authorized "$console" type "$line"
		grep -qF "REFUSED a line in a sitting's run root that is not one of the reading's lines" \
			"$out/templates.mvp.txt" || fail "templates: $line"
	done
	for line in "${reading_lines[@]}"; do
		expect templates.unauthorized 5 "$console" type "$line"
		grep -qF "REFUSED a line in a sitting's run root" "$out/templates.unauthorized.txt" ||
			fail "templates: $line without K3_NOR_READ"
	done
	for line in 'md5sum 0x140000004 0x10000' 'md5sum 0x140000000 0x10001' \
		'sf read 0x140000000 0x0 0x400000' 'sf read 0x140000000 0x0 0x800000 0' \
		'sf write 0x140000000 0x0 0x800000' 'sf erase 0x0 0x800000' \
		'sf update 0x140000000 0x0 0x800000' 'sf probe 0:0' 'sf probe; saveenv' \
		'SF PROBE' 'md5sum 0x140000000 0x10000 0x150000000'; do
		expect templates.near 5 env K3_NOR_READ=human-authorized "$console" type "$line"
		grep -qF "REFUSED a line in a sitting's run root" "$out/templates.near.txt" ||
			fail "templates: $line"
	done
	expect templates.diag 5 env K3_DIAGNOSTICS=human-authorized "$console" diag version
	expect templates.guest-type 5 env K3_GUEST_TYPING=human-authorized \
		"$console" guest-type "$shell_session" 0123456789abcdef "$out/templates-guest"
	expect templates.probe-type 5 env K3_GUEST_TYPING=human-authorized \
		"$console" probe-type "$out/templates-probe"
	for line in diag guest-type probe-type; do
		grep -qF "REFUSED $line in a sitting's run root" "$out/templates.$line.txt" ||
			fail "templates: $line in a sitting"
	done
	rm -- "$K3_RUN_ROOT/sitting/plan.txt"
	for line in "${reading_lines[@]}"; do
		expect templates.outside 5 env K3_NOR_READ=human-authorized "$console" type "$line"
		grep -qF 'REFUSED a line outside the templates' "$out/templates.outside.txt" ||
			fail "templates: $line outside a sitting"
	done
	refusals=$(refused_count)
	[ ! -e "$FAKE_UBOOT/keys.in" ] && [ "$refusals" = 35 ] ||
		fail "templates: a key was sent, or $refusals refusals, not 35"
	pass sitting-templates "in a sitting's run root: 5 of MVP 1.0's templates, the 8 reading lines without K3_NOR_READ, 11 near ones with it, diag, guest-type, probe-type: each refused; outside one, the 8 reading lines refused with K3_NOR_READ; nothing typed"
}

# ------------------------- 34: the console's flag for a boot that stopped
# A sitting's run root whose last reset booted a card that stopped after
# the SPL's lines (the reset's own wait for the banners stops): reset
# --card-hang with the card recorded out at that reset stops (stop 1)
# with its condition's words, and no command reaches the dongle; with the
# card recorded in at it, the reset is made, its reason card-hang in the
# reset's record, resets.tsv, and the keystroke log; outside a sitting's
# run root the flag is a usage error.
case_card_hang_console() {
	local capture=$out/card-hang-console.capture commands
	console_sitting card-hang-console out
	printf '%b' "$card_rom$card_spl" >"$capture"
	printf '{"image": "two-guests-off", "capture": "%s"}\n' "$capture" \
		>"$FAKE_K3_BOARD/card.json"
	halted
	expect card-hang-console.boot 1 env K3_BOOT_SECONDS=1 "$console" reset
	grep -qF 'STOP stop=1 no SPL and U-Boot banner within 1 s of the reset' \
		"$out/card-hang-console.boot.txt" || fail "card-hang-console: the boot's reset did not stop at its banners"
	commands=$(grep -c . "$FAKE_K3CTL/commands.log")
	expect card-hang-console.out 1 "$console" reset --card-hang
	grep -qF "STOP stop=1 the port-open rule holds no reason to reset now (no idle prompt, no terminal marker or Fedora halted with ${K3_TAIL_SECONDS} s quiet, no boot from a card stopped before U-Boot's banner with the card recorded in and ${K3_CARD_QUIET_SECONDS} s quiet, and no prior halt or terminal marker before a session's first reset); no reset was made" \
		"$out/card-hang-console.out.txt" ||
		fail "card-hang-console: the card recorded out: $(tail -n 1 "$out/card-hang-console.out.txt")"
	[ "$(grep -c . "$FAKE_K3CTL/commands.log")" = "$commands" ] ||
		fail "card-hang-console: a command reached the dongle before the rule refused the reset"
	rm -- "$FAKE_K3_BOARD/card.json"
	card_slot in
	expect card-hang-console.in 0 "$console" reset --card-hang
	has "$out/card-hang-console.in.txt" reason=card-hang outcome=reset
	[ "$(tail -n 1 "$K3_RUN_ROOT/resets.tsv" | cut -f5)" = card-hang ] ||
		fail "card-hang-console: resets.tsv's reason is not card-hang"
	grep -q '	reset	seq=2 method=k3ctl reason=card-hang offset=' "$K3_RUN_ROOT/keys.log" ||
		fail "card-hang-console: the keystroke log's reset is not card-hang's"
	# That reset booted the NOR, and Fedora after it: --hang in a sitting's
	# run root, refused, names both of its conditions.
	wait_state fedora
	expect card-hang-console.hang 1 "$console" reset --hang
	grep -qF ", no MVP hang or boot from a card stopped after U-Boot's banner with the card recorded in and ${K3_CARD_QUIET_SECONDS} s quiet, and no prior halt" \
		"$out/card-hang-console.hang.txt" ||
		fail "card-hang-console: --hang's refusal: $(tail -n 1 "$out/card-hang-console.hang.txt")"
	rm -- "$K3_RUN_ROOT/sitting/plan.txt"
	expect card-hang-console.outside 2 "$console" reset --card-hang
	pass sitting-card-hang-console "a boot from a card that stopped after the SPL's lines: reset --card-hang with the card recorded out at its reset, STOP stop=1 with the condition's words and no command to the dongle; recorded in, the reset made with reason card-hang (its record, resets.tsv, keys.log); --hang refused in a sitting's run root, naming both of its conditions; outside a sitting's run root, --card-hang a usage error"
}

# ------------------------------------------ 13: a card boot, none in
# card_capture FILE ROM: a stand-in boot from a card, its boot ROM's lines
# ROM (made up), then the SPL and U-Boot banners and `Autoboot in 0`.
card_capture() {
	printf '%b' "$2" >"$1"
	printf 'U-Boot SPL 2022.10 (stand-in)\r\n\r\nU-Boot 2022.10 (stand-in), Build: stand-in\r\n\r\nLoading Environment from MMC... OK\r\nAutoboot in 0 seconds\r\n' \
		>>"$1"
}

case_card_boot() {
	local name rom text root
	for name in card none; do
		rom='ROM: stand-in boot from a card\r\nrom m:0x1 d:0x2\r\n\r\n'
		text="came from a card, and no card is recorded in (S3-E's stop (q)); nothing was typed"
		if [ "$name" = none ]; then
			rom='' text="its medium cannot be told (medium=none rom_lines=0), and no card is recorded in"
		fi
		console_sitting "card-boot-$name" out
		card_capture "$out/card-boot-$name.capture" "$rom"
		printf '{"image": "two-guests-off", "capture": "%s"}\n' \
			"$out/card-boot-$name.capture" >"$FAKE_K3_BOARD/card.json"
		halted
		expect "card-boot-$name.reset" 0 "$console" reset
		expect "card-boot-$name" 1 "$console" stop-autoboot
		if ! grep -qF "STOP stop=B3 the boot of reset 1" "$out/card-boot-$name.txt" ||
			! grep -qF "$text" "$out/card-boot-$name.txt"; then
			fail "card-boot-$name: not its stop: $(tail -n 1 "$out/card-boot-$name.txt")"
		fi
		if [ "$(sends)" != 0 ] || grep -q '"t": "literal"' "$FAKE_UBOOT/received.log" 2>/dev/null; then
			fail "card-boot-$name: a key was sent"
		fi
	done
	# Through the driver: reading-1 after session 1 (stand-in records), its
	# boot from a card in the fake, the card recorded out.
	nor_board card-boot-driver
	root=$K3_RUN_ROOT
	for name in begin preflight stage reading-0; do
		drive "card-boot-driver.$name" 0 "$root" first "$name"
	done
	setup "$root" first passed:card-in-1,boot-1.1,boot-1.2,boot-1.3,card-out-1
	setup "$root" first in:1
	setup "$root" first out:1
	card_capture "$out/card-boot-driver.capture" 'ROM: stand-in boot from a card\r\n\r\n'
	printf '{"image": "two-guests-off", "capture": "%s"}\n' \
		"$out/card-boot-driver.capture" >"$FAKE_K3_BOARD/card.json"
	name=$(lines '"v": "s"' "$FAKE_UBOOT/received.log")
	drive card-boot-driver 1 "$root" first reading-1
	grep -q "^BE_MVP_K3_SITTING: STOP step=reading-1 attempt=1 stop=B3 k3-console.sh stop-autoboot stopped (exit 1): the boot of reset [0-9]* came from a card, and no card is recorded in (S3-E's stop (q)); nothing was typed\$" \
		"$out/card-boot-driver.txt" || fail "card-boot-driver: $(tail -n 1 "$out/card-boot-driver.txt")"
	[ "$(lines '"v": "s"' "$FAKE_UBOOT/received.log")" = "$name" ] ||
		fail "card-boot-driver: an s at the boot from a card"
	pass sitting-card-boot "the card recorded out and a boot from a card: stop B3, no s; a boot whose medium cannot be told: stop B3, no s; the driver's reading-1 at a boot from a card: stop B3, no s"
}

# ---------------------------------- 32: the readers of a boot from reset
# Each outcome of k3-uboot.py medium and wait-end on a log of its own, in
# the forms they read: the boot ROM's lines (the NOR's as the fake board
# prints them), the banners, the monitor's last line, and the firmware's
# commit records (tests/check-capture.py's RECORD_FORMS), the values made up.
case_readers() {
	local dir=$out/readers row name how want args status hart
	local nor='ERROR:   CMD8\r\nbm:4\r\nnor m:0xc8 d:0x6017\r\n\r\n'
	local card='ROM: stand-in boot from a card\r\n\r\n'
	local banners='U-Boot SPL 2022.10 (stand-in)\r\nU-Boot 2022.10 (stand-in)\r\nAutoboot in 0 seconds\r\n'
	local last='BE_MVP:14 SHUTDOWN type=0 reason=0\r\n'
	local zero="committed=0 pmp_faults=0 blocked_calls=0 failed_calls=0"
	local addresses
	addresses=$(printf '0x%016x,' 1 2 3 4 5 6 7)0x0000000000000008
	record() {
		local hart=$1 cut=${2:-5} lines
		lines=("committed=1 pmp_faults=1 blocked_calls=2 failed_calls=3"
			"menvcfg=0x0000000000000000 mseccfg=0x0000000000000000"
			"pmpcfg=$(printf '%032d' 0)" "pmpaddr0=$addresses" "pmpaddr8=$addresses")
		printf "Domain commit hart$hart: %s\\\\r\\\\n" "${lines[@]:0:cut}"
	}
	mkdir -p -- "$dir"
	for row in "medium-nor|medium|0 medium=nor rom_lines=3|$nor$banners" \
		"medium-card|medium|1 medium=card rom_lines=1|$card$banners" \
		"medium-none|medium|1 medium=none rom_lines=0|$banners" \
		"end-0|wait 1|end|$card$banners${last}$(record 0)Domain commit hart1: $zero\\r\\n" \
		"end-1|wait 1|end|$card$banners${last}$(record 0)$(record 1)" \
		"terminal|wait 1|terminal|$card$banners${last}$(record 0)$(record 1 3)" \
		"end-no-digest|wait|end|$card$banners$last" \
		"boot|wait|boot|$card${banners}U-Boot SPL 2022.10 (stand-in)\\r\\n" \
		"nor|wait|nor|$nor$banners" \
		"prompt|wait|prompt|$card$banners=> " \
		"fedora|wait|fedora|$card${banners}[    1.234567] Linux version 7.3 (stand-in)\\r\\n" \
		"timeout|wait|timeout|$card$banners"; do
		IFS='|' read -r name how want text <<<"$row"
		printf '%b' "$text" >"$dir/$name.log"
		if [ "$how" = medium ]; then
			args=(medium "$dir/$name.log" 0 "$(stat -c %s -- "$dir/$name.log")")
			status=${want%% *} want=${want#* }
		else
			hart=${how#wait} hart=${hart# }
			args=(wait-end "$dir/$name.log" 0 1 0.2
				'BE_MVP:14 SHUTDOWN|BE_MVP:FAIL|BE_K3_B3: FAIL' ${hart:+"$hart"})
			status=0 want="$want $(stat -c %s -- "$dir/$name.log")"
		fi
		expect "readers.$name" "$status" "$python" -I -B "$tools/k3-uboot.py" "${args[@]}"
		[ "$(cat -- "$out/readers.$name.txt")" = "$want" ] ||
			fail "readers: $name: $(cat -- "$out/readers.$name.txt"), not $want"
	done
	unset -f record
	# can-reset after a boot from a card that stopped: each row's log from
	# offset 0, the first sitting's boot from a card (rom, spl) or a boot
	# from the NOR's ROM lines, then what the row adds; its ledger (good:
	# begin's card=out, and the card in at offset 0; empty: a file with no
	# line); its flag, with the ledger and a quiet of 0.2 s unless the row
	# says. Each row that wants none differs from the first row of its
	# reason in one thing alone.
	local rom=$card_rom spl=$card_spl
	local norrom='sys: 0x00000000\r\ntry sd...\r\nbm:3\r\nERROR:   CMD8\r\nERROR:   sd f! l:90\r\nbm:4\r\nnor m:0xc8 d:0x6017\r\nj...\r\n\r\n'
	local uboot='\r\nU-Boot 2022.10 (stand-in)\r\n\r\nDRAM:  16 GiB\r\n'
	local good='card=out step=begin log_offset=0\ncard=in session=1 image=a log_offset=0\n'
	local flag words slot writer
	for row in "card-hang|card S 0.2|card-hang|$rom$spl|$good" \
		"card-hang-firmware|card S 0.2|card-hang|$rom$spl\\r\\nOpenSBI v1.7\\r\\n|$good" \
		"card-hang-no-flag||none|$rom$spl|$good" \
		"card-hang-nor|card S 0.2|none|$norrom$spl|$good" \
		"card-hang-no-rom|card S 0.2|none|$spl|$good" \
		"card-hang-no-spl|card S 0.2|none|$rom|$good" \
		"card-hang-uboot|card S 0.2|none|$rom$spl$uboot|$good" \
		"card-hang-noisy|card S 1|none|$rom$spl|$good" \
		"card-hang-out|card S 0.2|none|$rom$spl|card=out step=begin log_offset=0\\ncard=in session=1 image=a log_offset=0\\ncard=out session=1 image=a log_offset=0\\n" \
		"card-hang-later|card S 0.2|none|$rom$spl|card=out step=begin log_offset=0\\ncard=in session=1 image=a log_offset=10\\n" \
		"card-hang-only-later|card S 0.2|none|$rom$spl|card=in session=1 image=a log_offset=10\\n" \
		"card-hang-empty|card S 0.2|none|$rom$spl|empty" \
		"card-hang-link|card S 0.2|none|$rom$spl|link" \
		"card-hang-form|card S 0.2|none|$rom$spl|${good}card=out  session=1 image=a log_offset=0\\n" \
		"card-hang-offset|card S 0.2|none|$rom$spl|${good}card=out session=1 image=a\\n" \
		"card-hang-twice|card S 0.2|none|$rom$spl|card=out step=begin log_offset=0\\ncard=in session=1 log_offset=0 card=out\\n" \
		"card-hang-absent|card S 0.2|none|$rom$spl|absent" \
		"uboot-hang|hang S 0.2|card-uboot-hang|$rom$spl$uboot|$good" \
		"uboot-hang-alone|hang|none|$rom$spl$uboot|$good" \
		"uboot-hang-mvp|hang S 0.2|hang|$rom$spl${uboot}Starting kernel ...\\r\\n\\r\\nBE_MVP:00 BOOT_VALIDATED\\r\\n|$good" \
		"uboot-hang-not-mvp|hang S 0.2|none|$rom$spl${uboot}Starting kernel ...\\r\\n\\r\\nU-Boot 2022.10 (stand-in)\\r\\n|$good" \
		"uboot-hang-nor|hang S 0.2|none|$norrom$spl$uboot|$good" \
		"uboot-hang-no-uboot|hang S 0.2|none|$rom$spl|$good" \
		"uboot-hang-out|hang S 0.2|none|$rom$spl$uboot|card=out step=begin log_offset=0\\n" \
		"uboot-hang-noisy|hang S 1|none|$rom$spl$uboot|$good"; do
		IFS='|' read -r name flag want text slot <<<"$row"
		printf '%b' "$text" >"$dir/$name.log"
		case $slot in
		link) printf '%b' "$good" >"$dir/$name.target" &&
			ln -s -- "$name.target" "$dir/$name.slot" ;;
		absent) ;;
		empty) : >"$dir/$name.slot" ;;
		*) printf '%b' "$slot" >"$dir/$name.slot" ;;
		esac
		read -r -a words <<<"$flag"
		args=(can-reset "$dir/$name.log" 0 0.2)
		[ "${#words[@]}" = 0 ] || args+=("--${words[0]/card/card-hang}")
		[ "${#words[@]}" != 3 ] || args+=("$dir/$name.slot" "${words[2]}")
		writer=
		if [ "${name##*-}" = noisy ]; then
			# A line every 0.05 s until the reader ends (10 s at most):
			# not quiet.
			for _ in $(seq 200); do
				printf 'spl: a stand-in line\r\n' >>"$dir/$name.log"
				sleep 0.05
			done &
			writer=$!
		fi
		status=1
		[ "$want" = none ] || status=0
		expect "readers.$name" "$status" "$python" -I -B "$tools/k3-uboot.py" "${args[@]}"
		[ -z "$writer" ] || { kill "$writer"; wait "$writer" || true; }
		[ "$(cat -- "$out/readers.$name.txt")" = "$want" ] ||
			fail "readers: $name: $(cat -- "$out/readers.$name.txt"), not $want"
	done
	pass sitting-readers "medium: nor, card, none; wait-end: the end with the last hart's record committed=0 and committed=1, a record cut short (terminal), the end with no digest, a second SPL banner (boot), a boot from the NOR, U-Boot's prompt, Fedora, and the time limit; can-reset after a boot from a card that stopped: card-hang (after the SPL's lines, or the firmware's banner), card-uboot-hang (U-Boot's banner), and MVP 1.0's hang, and none without the flag, for a boot from the NOR, with no boot ROM line or no SPL banner, with U-Boot's banner (--card-hang) or without it (--hang), with a line not the MVP's after Starting kernel ... (--hang), with output during the quiet, with the card recorded out at the reset or in only after it, or with a ledger that is empty, whose only line is after the reset, that is a link, holds a line not of its form, without its log_offset, or with a second card=, or is absent, and with --hang alone"
}

# ------------------------------------------------------------ the readings
env_tool=$tools/k3-env.sh
nor_file=$out/nor.bin
"$python" -B -c 'import random, sys
open(sys.argv[1], "wb").write(random.Random(9).randbytes(8 << 20))' "$nor_file"
ranges=(bootinfo record fsbl env images whole)

# nor_board NAME [FAULTS]: a fresh board whose NOR is its own copy of
# nor.bin, the fake U-Boot's faults FAULTS; its run root new, as begin
# wants it.
nor_board() {
	board "$1" '{}' "{\"nor\": \"$out/board-$1/nor.bin\", \"faults\": ${2:-"{}"}}"
	cp -- "$nor_file" "$FAKE_K3_BOARD/nor.bin"
}

# reading_sitting NAME [FAULTS]: a nor_board, and stand_in_sitting NAME out.
reading_sitting() {
	nor_board "$@"
	stand_in_sitting "$1" out
}

# reading NAME STATUS N [VAR=VALUE...]: k3-env.sh reading N, authorized.
reading() {
	local name=$1 want=$2 number=$3
	shift 3
	expect "$name" "$want" env K3_NOR_READ=human-authorized "$@" "$env_tool" \
		reading "$number"
}

# flip FILE OFFSET: one bit of FILE's byte at OFFSET (hexadecimal) flipped.
flip() {
	"$python" -B -c 'import sys
data = bytearray(open(sys.argv[1], "rb").read())
data[int(sys.argv[2], 16)] ^= 0x80
open(sys.argv[1], "wb").write(data)' "$1" "$2"
}

# last_typed: the line of the fake U-Boot's last record of a key, empty
# when that key ended no typed line.
last_typed() {
	tail -n 1 -- "$FAKE_UBOOT/received.log" | sed -n 's/.*"line": "\([^"]*\)".*/\1/p'
}

dongle_resets() {
	lines '^reset$' "$FAKE_K3CTL/commands.log"
}

# at_prompt NAME LINE RESETS: nothing typed after LINE, RESETS resets by
# the dongle, and the fake U-Boot at its prompt.
at_prompt() {
	[ "$(last_typed)" = "$2" ] && [ "$(dongle_resets)" = "$3" ] &&
		[ "$(uboot_state)" = prompt ] ||
		fail "$1: after its stop, the last line typed is $(last_typed), $(dongle_resets) resets, the board $(uboot_state)"
}

# ------------------------------------------- 8: a reading that differs
# Reading 0, then one more byte flipped before each of readings 1 to 5, in
# bootinfo, record, fsbl, env, and images in turn: each differs from the
# one before in that range and the whole flash (any byte is in both), the
# four others equal. Then the sitting's end, k3-env.sh fedora.
case_reading_differs() {
	local root number=0 row name range state resets
	reading_sitting reading-differs
	root=$K3_RUN_ROOT
	reading reading-differs.0 0 0
	grep -qxF 'BE_MVP_K3_ENV: PASS reading-0 ranges=6 compared=none' \
		"$out/reading-differs.0.txt" || fail "reading-differs: reading 0"
	has "$root/readings/reading-0.txt" fedora_shutdown=clean-halt \
		'medium=nor rom_lines=8' 'memory=16 GiB' sf_probe=8MiB sf_read_1=OK \
		sf_read_2=OK whole_again=equal compared=none published=not-compared \
		verdict=PASS
	for row in bootinfo:0x100 record:0x10100 fsbl:0x1a100 env:0xa0100 images:0x7fff00; do
		name=${row%%:*} number=$((number + 1)) resets=$(($(dongle_resets) + 1))
		flip "$FAKE_K3_BOARD/nor.bin" "${row#*:}"
		reading "reading-differs.$number" 1 "$number"
		grep -qxF "BE_MVP_K3_ENV: STOP stop=B2 reading $number differs from reading $((number - 1)) in $name,whole (S3-E's stop (p)); the board is left at the U-Boot prompt" \
			"$out/reading-differs.$number.txt" ||
			fail "reading-differs: reading $number: $(tail -n 1 "$out/reading-differs.$number.txt")"
		for range in "${ranges[@]}"; do
			state=equal
			[ "$range" != "$name" ] && [ "$range" != whole ] || state=different
			grep -qx "range=$range $state" "$root/readings/reading-$number.txt" ||
				fail "reading-differs: reading $number's $range is not $state"
		done
		at_prompt "reading-differs.$number" 'md5sum 0x140000000 0x800000' "$resets"
	done
	state=$(lines '"v": "s"' "$FAKE_UBOOT/received.log")
	expect reading-differs.fedora 0 "$env_tool" fedora
	has "$root/env/fedora.txt" fedora=up 'audit=banners=7 resets=7 findings=0' verdict=PASS
	[ "$(lines '"v": "s"' "$FAKE_UBOOT/received.log")" = "$state" ] &&
		[ "$(uboot_state)" = fedora ] || fail "reading-differs: fedora typed s, or Fedora is not up"
	# Taken up again (end's second attempt): Fedora answers, so no reset.
	resets=$(dongle_resets)
	expect reading-differs.fedora-again 0 "$env_tool" fedora
	grep -qx 'fedora=up-before' "$root/env/fedora.txt" && [ "$(dongle_resets)" = "$resets" ] ||
		fail "reading-differs: fedora reset a board whose Fedora answered"
	pass sitting-reading-differs "readings 1 to 5, a byte flipped before each in bootinfo, record, fsbl, env, images: STOP stop=B2 naming that range and whole, the four others equal, nothing typed after the last md5sum, no reset after, the board at its prompt; then fedora: a reset with no s, Fedora up, the audit; again, with Fedora up: no reset"
}

# --------------------------------------- 9: the reading's own checks
# Each fault on a board of its own: its stop, nothing typed after the line
# that failed, no reset after the reading's one, the board at its prompt.
# Then the refusals, each exit 5 (2 for the usage) with nothing contacted.
case_reading_faults() {
	local row name faults want text last root before tool
	for row in 'probe|{"nor_total": "16 MiB"}|3|sf probe did not print SF: Detected ... total 8 MiB; nothing was read, and the board is left at the U-Boot prompt|sf probe' \
		'read|{"read_error": [1]}|3|sf read 1 did not print Read: OK; the board is left at the U-Boot prompt|sf read 0x140000000 0x0 0x800000' \
		'md5|{"md5_range": [3]}|3|md5sum of fsbl did not print exactly md5 for 14001a000 ... 14009ffff ==> MD5; the board is left at the U-Boot prompt|md5sum 0x14001a000 0x86000' \
		"again|{\"read_differs\": [2]}|4|the second read's whole digest is not the first's; the board is left at the U-Boot prompt|md5sum 0x140000000 0x800000"; do
		IFS='|' read -r name faults want text last <<<"$row"
		reading_sitting "reading-fault-$name" "$faults"
		reading "reading-fault-$name" 1 0
		grep -qxF "BE_MVP_K3_ENV: STOP stop=$want $text" "$out/reading-fault-$name.txt" ||
			fail "reading-fault-$name: $(tail -n 1 "$out/reading-fault-$name.txt")"
		grep -qxF "verdict=STOP stop=$want $text" "$K3_RUN_ROOT/readings/reading-0.txt" ||
			fail "reading-fault-$name: the record's verdict"
		at_prompt "reading-fault-$name" "$last" 1
	done
	root=$K3_RUN_ROOT
	before=$(contacts "$root"; sha "$root/readings/reading-0.txt")
	expect reading-refused.word 5 "$env_tool" reading 0
	reading reading-refused.previous 5 2
	mv -- "$out/store/$(basename -- "$root")/readings" "$out/reading-refused.store"
	ln -s -- "$out/reading-refused.store" "$out/store/$(basename -- "$root")/readings"
	reading reading-refused.link 5 0
	rm -- "$out/store/$(basename -- "$root")/readings"
	mv -- "$out/reading-refused.store" "$out/store/$(basename -- "$root")/readings"
	mv -- "$root/sitting/plan.txt" "$root/sitting/plan.target"
	ln -s -- plan.target "$root/sitting/plan.txt"
	reading reading-refused.plan 5 0
	for row in 'word|it needs K3_NOR_READ=human-authorized' \
		"previous|reading 1's six digests are not in the store" \
		"link|the store's readings is a symbolic link" \
		"plan|K3_RUN_ROOT is not a sitting's run root (no sitting/plan.txt)"; do
		grep -qxF "BE_MVP_K3_ENV: REFUSED reading: ${row#*|}; nothing was contacted" \
			"$out/reading-refused.${row%%|*}.txt" || fail "reading-refused: ${row%%|*}"
	done
	expect reading-refused.number 2 env K3_NOR_READ=human-authorized "$env_tool" reading 10
	expect reading-refused.option 2 env K3_NOR_READ=human-authorized "$env_tool" reading 0 --hand
	[ "$(contacts "$root"; sha "$root/readings/reading-0.txt")" = "$before" ] ||
		fail "reading-refused: a refusal contacted a fake, or wrote a record"
	# With no argument, its usage: the header's two blocks of commands.
	expect reading-usage 2 "$env_tool"
	[ "$(head -n 1 "$out/reading-usage.txt")" = '  k3-env.sh record          Fedora shut down cleanly over ssh (step g);' ] &&
		[ "$(tail -n 1 "$out/reading-usage.txt")" = '                            over ssh within K3_FEDORA_SECONDS, the audit' ] &&
		[ "$(grep -c '^  k3-env.sh ' "$out/reading-usage.txt")" = 7 ] &&
		[ "$(wc -l <"$out/reading-usage.txt")" = 36 ] ||
		fail "reading-usage: not the two blocks of the header's commands: $(wc -l <"$out/reading-usage.txt") lines"
	# k3-env.sh's own rule on the reading's medium, behind the
	# console's: a copy of the console tool that records a card's medium for
	# the NOR's that it judged, the tree's other tools beside it.
	reading_sitting reading-medium
	# shellcheck disable=SC2016 # the console's line as the copy holds it
	tool=$(mutant reading-medium -e 's/^\t\tkeys medium "\$medium"$/\t\tkeys medium "medium=card rom_lines=1"/')
	cp -- "$env_tool" "${tool%/*}/k3-env.sh"
	expect reading-medium 1 env K3_NOR_READ=human-authorized "${tool%/*}/k3-env.sh" reading 0
	grep -qxF "BE_MVP_K3_ENV: STOP stop=B3 this reading's boot is not recorded as the NOR's (medium=card rom_lines=1); the board is left at the U-Boot prompt" \
		"$out/reading-medium.txt" && [ "$(lines '"line": ' "$FAKE_UBOOT/received.log")" = 0 ] ||
		fail "reading-medium: k3-env.sh's own rule on the medium did not stop B3 before any line"
	pass sitting-reading-faults "a 16 MiB probe, a read error, an md5sum of another range, a second read that differs: stops 3, 3, 3, 4, nothing typed after, the board at its prompt; refused with nothing contacted: no K3_NOR_READ, no reading 1's digests, the store's readings a link, plan.txt a link, N 10, an option neither --hang nor --card-hang; with no argument, the usage, the header's two blocks of commands; a console that records another medium: k3-env.sh's own B3, no line typed"
}

# ------------------------------------------ 10: a missed s in a reading
case_reading_missed_s() {
	reading_sitting reading-missed '{"miss_s": 2}'
	reading reading-missed 0 0 K3_ECHO_SECONDS=5
	grep -q '^unplanned_boot step=reading-0 attempt=1 ' "$K3_RUN_ROOT/readings/unplanned.txt" ||
		fail "reading-missed: no unplanned boot recorded"
	has "$K3_RUN_ROOT/readings/reading-0.txt" verdict=PASS
	[ "$(dongle_resets)" = 2 ] &&
		[ "$(autoboot_s counts "$FAKE_UBOOT")" = 'stopped=1 ignored=2 late=0 after-prompt=0' ] ||
		fail "reading-missed: $(dongle_resets) resets, $(autoboot_s counts "$FAKE_UBOOT")"
	reading_sitting reading-missed-twice '{"miss_s": 4}'
	reading reading-missed-twice 1 0 K3_ECHO_SECONDS=5
	grep -qxF 'BE_MVP_K3_ENV: STOP stop=12 a second missed s' "$out/reading-missed-twice.txt" &&
		[ "$(lines '"line": ' "$FAKE_UBOOT/received.log")" = 0 ] ||
		fail "reading-missed-twice: $(tail -n 1 "$out/reading-missed-twice.txt")"
	pass sitting-reading-missed-s "one missed s: the unplanned boot recorded, Fedora shut down, a second reset, then PASS; two: STOP stop=12 a second missed s, nothing typed"
}

# ------------------------------------------ 11: the reading's privacy
# On case 8's run root and store: no digest in the record or the output.
case_reading_private() {
	local root=$out/session-reading-differs store=$out/store/session-reading-differs
	local digest
	! grep -qE '[0-9a-fA-F]{32}' "$root"/readings/*.txt ||
		fail "reading-private: a 32-digit run in readings/"
	[ "$(lines 'prompt	template=md5-[a-z]* output_bytes=[0-9]* output_sha256=withheld$' "$root/keys.log")" = 42 ] &&
		[ "$(lines 'prompt	template=md5-' "$root/keys.log")" = 42 ] ||
		fail "reading-private: an md5sum's output_sha256 is not withheld"
	[ -z "$(find "$store/readings" \( -type f ! -perm 0600 \) -o \( -type d ! -perm 0700 \))" ] &&
		[ "$(find "$store/readings" -type f -name digests.tsv | wc -l)" = 6 ] ||
		fail "reading-private: the store's modes"
	while read -r _ digest; do
		! grep -rqF -- "$digest" "$root" "$out"/reading-differs.*.txt ||
			fail "reading-private: a digest in the run root or an output"
	done < <(cat -- "$store"/readings/*/digests.tsv)
	pass sitting-reading-private "no 32-digit run in readings/*.txt; 42 md5sums, each output_sha256=withheld; the store's 6 digests.tsv and outputs 0600 in 0700 directories; no digest in the run root or the step's output"
}

# ------------------------------------------------- the boots from a card
reading_order=("${reading_lines[@]}" 'sf read 0x140000000 0x0 0x800000'
	'md5sum 0x140000000 0x800000')
reader=/dev/disk/by-id/usb-Stand_In_Reader_0-0:0
sit_args=()

# written_sitting NAME SITTING [FAULTS]: a nor_board NAME, and SITTING's begin,
# preflight, stage, and reading-0 through the driver on gate-written, each
# passing: the case's root and sitting.
written_sitting() {
	local step
	nor_board "$1" "${3:-}"
	root=$K3_RUN_ROOT sitting=$2 case_name=$1
	for step in begin preflight stage reading-0; do
		sit "$step" 0 "$step"
	done
}

# sit NAME STATUS STEP [ARGUMENT...]: the driver's STEP of the case's
# sitting on gate-written, with sit_args; at card-in and card-out, the
# responsible human's statement made now.
sit() {
	local said=()
	case $3 in
	card-in-* | card-out-*) said=("K3_HUMAN_SAID=$(date -u +%Y-%m-%dT%H:%M:%SZ)") ;;
	esac
	drive "$case_name.$1" "$2" "$root" "$sitting" "$3" gate=gate-written \
		"${sit_args[@]}" "${said[@]}" "${@:4}"
}

# insert IMAGE [CAPTURE]: a card in the fake's slot, which boots CAPTURE
# (the written capture of IMAGE by default).
insert() {
	printf '{"image": "%s", "capture": "%s"}\n' "$1" \
		"${2:-$stand/written/$1/serial.log}" >"$FAKE_K3_BOARD/card.json"
}

# derived NAME SED...: the written capture of two-guests-off changed by
# each sed expression, as OUT/captures/NAME.log.
derived() {
	local file=$out/captures/$1.log
	shift
	mkdir -p -- "$out/captures"
	sed "$@" -- "$stand/written/two-guests-off/serial.log" >"$file"
	cmp -s -- "$file" "$stand/written/two-guests-off/serial.log" &&
		fail "derived: $file is the written capture"
	printf '%s\n' "$file"
}

# derived_of IMAGE NAME SED...: the written capture of IMAGE changed by each
# sed expression, as OUT/captures/NAME.log.
derived_of() {
	local image=$1 file=$out/captures/$2.log
	shift 2
	mkdir -p -- "$out/captures"
	sed "$@" -- "$stand/written/$image/serial.log" >"$file"
	cmp -s -- "$file" "$stand/written/$image/serial.log" &&
		fail "derived_of: $file is the written capture"
	printf '%s\n' "$file"
}

# derived's expressions for the first sitting's boot from a card, its
# order and count: the boot ROM's four lines in place of the written
# capture's two (the first after their two NULs), and the SPL's two lines
# in place of its one; the values made up (card_rom's and card_spl's).
card_head=(-e '1s/rom: stand-in line 1$/sys: 0x00000000\ntry sd...\nbm:3/'
	-e 's/^rom: stand-in line 2$/j...\n/'
	-e 's/^spl: a stand-in line$/DDR Part Number: stand-in, Size: 0MB, Data Rate: 0MT\/s\nDDR training consume 0ms/')

# rewrite_record ROOT NEW OLD [SIZE [FIELD=VALUE...]]: the record of the
# card of SIZE bytes (4096 by default) rewritten from OLD to NEW, in the
# form of tools/k3-card-device.py rewrite's (the driver's self-test keeps
# one that the tool wrote, SELF_REWRITE), its times now, passing unless a
# FIELD=VALUE gives another value; numbered after NEW's last write or
# rewrite, as the tool numbers it; from_sha256, OLD's card image of that
# size where the stand-ins have one.
rewrite_record() {
	local root=$1 new=$2 old=$3 size=${4:-4096} fields=$stand/card-$2.txt
	local number=1 key setting region now from=$stand/card-$3.txt
	local -A value=()
	[ "$size" = 4096 ] || fields=$stand/card2-$2.txt from=$stand/card2-$3.txt
	while [ -e "$root/card/rewrite-$new-$number.txt" ] ||
		[ -e "$root/card/write-$new-$number.txt" ]; do
		number=$((number + 1))
	done
	now=$(date -u +%Y-%m-%dT%H:%M:%SZ)
	value=([schema]=be-mvp-k3-card-rewrite-v1 [tool_sha256]=$(printf '%064d' 1)
		[image]=$new [sitting]=second [card_bytes]=$size
		[firmware_sha256]=$(printf '%064d' 2) [fit_sha256]=$(printf '%064d' 3)
		[environment_sha256]=$(printf '%064d' 4) [be_image]=be-mvp-$new-gcc.img
		[be_part]=6 [reader_sha256]=$(printf '%064d' 5) [diskseq]=7
		[from]=$old [from_sha256]=$(printf '%064d' 6) [blocks]='0x0 0xc00'
		[confirm]=0123456789ab [started]=$now [from_blocks]=equal
		[written_bytes]=2048 [flushed]=yes [read_bytes]=$size
		[card_sha256]=$(printf '%064d' 9) [utc]=$now [card_rewrite]=passed)
	if [ -f "$from" ]; then
		value[from_sha256]=$(sed -n 's/^card_sha256=//p' -- "$from")
	fi
	while IFS='=' read -r key setting; do
		[ -z "${value[$key]+set}" ] || value[$key]=$setting
	done < <(grep -E '^(image|sitting|card_bytes|card_sha256|firmware_sha256|fit_sha256|environment_sha256|be_image|be_part)=' "$fields" 2>/dev/null)
	for setting in "${@:5}"; do
		value[${setting%%=*}]=${setting#*=}
	done
	[ -d "$root/card" ] || mkdir -m 700 -- "$root/card"
	{ for key in schema tool_sha256 image sitting card_bytes firmware_sha256 \
		fit_sha256 environment_sha256 be_image be_part reader_sha256 diskseq \
		from from_sha256 blocks confirm started from_blocks written_bytes \
		flushed read_bytes; do
		printf '%s=%s\n' "$key" "${value[$key]}"
	  done
	  for region in mbr gpt-primary env fit uboot gpt-backup; do
		printf 'region=%s equal\n' "$region"
	  done
	  for key in card_sha256 utc card_rewrite; do
		printf '%s=%s\n' "$key" "${value[$key]}"
	  done
	} >"$root/card/rewrite-$new-$number.txt"
}

# whole_read ROOT IMAGE [SIZE]: a whole read-back of IMAGE's card after its
# session, in k3-card-device.py's form, naming IMAGE's last write or
# rewrite by its number (write_record=), as that tool's read-back does,
# passing, started a minute from now.
whole_read() {
	local fields=$stand/card-$2.txt later number=1 named=
	[ "${3:-4096}" = 4096 ] || fields=$stand/card2-$2.txt
	while [ -e "$1/card/write-$2-$number.txt" ] ||
		[ -e "$1/card/rewrite-$2-$number.txt" ]; do
		named=write-$2-$number.txt
		[ -e "$1/card/$named" ] || named=rewrite-$2-$number.txt
		number=$((number + 1))
	done
	[ -n "$named" ] || fail "whole_read: no write or rewrite of $2"
	later=$(date -u -d '+1 minute' +%Y-%m-%dT%H:%M:%SZ)
	{ cat -- "$fields"
	  printf 'write_record=%s sha256=%s\n' "$named" "$(sha "$1/card/$named")"
	  printf 'started=%s\nended=%s\nverdict=PASS\n' "$later" "$later"
	} >"$1/card/readback-$2-9.txt"
}

# session S BOOTS: session S of the case's sitting, each step passing:
# the card's records, the card in, card-in-S, BOOTS boots from it, the card
# out, card-out-S, and reading-S.
session() {
	card_records "$root" "$(image_of "$sitting" "$1")"
	session_on "$@"
}

# session_on S BOOTS: session S as session() has it, on the card's records
# as they are.
session_on() {
	local image boot
	image=$(image_of "$sitting" "$1")
	insert "$image"
	sit "card-in-$1" 0 "card-in-$1"
	for boot in $(seq "$2"); do
		sit "boot-$1.$boot" 0 "boot-$1.$boot"
	done
	rm -- "$FAKE_K3_BOARD/card.json"
	sit "card-out-$1" 0 "card-out-$1"
	sit "reading-$1" 0 "reading-$1"
}

# equal N...: each reading N found each range equal to the one before.
equal() {
	local number
	for number; do
		[ "$(grep -c '^range=[a-z]* equal$' "$root/readings/reading-$number.txt")" = 6 ] ||
			fail "$case_name: reading $number is not equal=6"
	done
}

# passed N: N boots of the run root, each passing, judged by the form.
passed() {
	[ "$(grep -lx 'verdict=PASS' "$root"/boots/*/run.txt | wc -l)" = "$1" ] &&
		[ "$(grep -lx 'stops=none' "$root"/boots/*/run.txt | wc -l)" = "$1" ] ||
		fail "$case_name: not $1 boots, each passing the form"
}

# read_back ROOT IMAGE [VERDICT]: a read-back of IMAGE after the session,
# in k3-card-device.py's form, started a minute from now (after his card=out
# time), passing unless VERDICT gives another.
read_back() {
	local later

	later=$(date -u -d '+1 minute' +%Y-%m-%dT%H:%M:%SZ)
	sed -e "s/^started=.*/started=$later/" -e "s/^ended=.*/ended=$later/" \
		-e "s/^verdict=.*/verdict=${3:-PASS}/" -- \
		"$1/card/readback-$2-1.txt" >"$1/card/readback-$2-2.txt"
}

# make_record NAME STATUS ROOT SITTING [-defaults]: the sitting's record, as
# the recipe makes it (tools/evidence.py --sitting), with the stand-ins for
# its fixed paths and OUT/records/ for mvp/results/; -defaults gives none
# of them, so that the record takes the recipe's own.
make_record() {
	local -a fixed=(--gate "$stand/gate-written" --source "$stand/source"
		--sitting-pins "$stand/sitting-pins.txt")

	[ "$4" = first ] || fixed+=(--observed "$stand/observed-first.json")
	[ "${5:-}" != -defaults ] || fixed=()
	mkdir -p -- "$out/records"
	expect "$1" "$2" "$python" -B "$tools/evidence.py" --sitting "$3" \
		--name "$4" --build "$build" "${fixed[@]}" \
		--out "$out/records/${3##*/}" --title "M11-B COM260 sitting $4"
}

# recorded NAME ROOT: ROOT's record checked by its manifest, a board record
# by the claim ledger's own method (tools/claim-ledger.py, board_record()),
# each boot judged again, and nothing in it that the store holds, that the
# ledger's privacy rule finds, a home path, or the board's host name.
recorded() {
	local dir=$out/records/${2##*/}

	expect "$1.verify" 0 "$python" -B "$tools/evidence.py" --verify "$dir"
	[ "$(grep -cE '^ok   boot-.*: recorded (PASS|STOP|FAIL), judged again: exit [012], the same output, result\.json, and log\.json$' "$out/$1.record.txt")" = \
		"$(find "$2/boots" -name run.txt | wc -l)" ] ||
		fail "$1: a boot not judged again"
	"$python" -B - "$tools" "$dir" "$out/store/${2##*/}" <<'EOF' || fail "$1: the record is no board record by the ledger's method, or holds what it may not"
import importlib.util, pathlib, sys
tools, record, store = map(pathlib.Path, sys.argv[1:])
spec = importlib.util.spec_from_file_location("ledger", tools / "claim-ledger.py")
ledger = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ledger)
digests = {line.split("\t")[1] for table in store.glob("readings/*/digests.tsv")
           for line in table.read_text().splitlines()}
bad = [] if ledger.board_record(record.parent, f"{record.name}/MANIFEST.sha256") \
    else ["not a board record"]
for path in (path for path in record.rglob("*") if path.is_file()):
    text = path.read_text(errors="replace")
    bad += [f"{path}: {what}" for what, hit in (
        ("a digest", any(digest in text.lower() for digest in digests)),
        ("the ledger's privacy rule", any(pattern.search(text) for _, pattern
                                          in ledger.PRIVACY)),
        ("a home path", "/home/" in text or "<home>" in text),
        ("the board's host name", "k3e" in text)) if hit]
print("\n".join(bad) or "clean")
sys.exit(bool(bad) or not digests)
EOF
	if ! grep -qx 'hostname=<host>' "$dir/mvp/preflight-before.txt" ||
		! grep -qx 'serial_log=<serial-log>' "$dir/mvp/sitting/plan.txt" ||
		! grep -q '^input [a-z0-9.-]*\.board path=<build>/k3/work/session/stand/gate-written/images/' "$dir/mvp/sitting/plan.txt"; then
		fail "$1: the record's host name and paths are not rewritten from their roots"
	fi
}

# --------------------------------------- 1: the whole first sitting
case_sitting_first() {
	local runs
	written_sitting sitting-first first
	session 1 3
	sit end 0 end
	runs=$(printf 'ping status ping reset ping status %.0s' 1 2 3 4 5 6)
	expect_dongle sitting-first "${runs% }"
	[ "$(sed -n 's/.*"line": "\([^"]*\)".*/\1/p' "$FAKE_UBOOT/received.log" | tr '\n' '|')" = \
		"$(printf '%s|' "${reading_order[@]}" "${reading_order[@]}")" ] ||
		fail "sitting-first: the typed lines are not each reading's ten"
	[ "$(lines '"card": true' "$FAKE_UBOOT/received.log")" = 0 ] ||
		fail "sitting-first: a key reached a boot from a card"
	[ "$(cut -d' ' -f1 "$root/card-slot.txt" | tr '\n' ' ')" = 'card=out card=in card=out ' ] &&
		[ "$(grep -c ' said=20[^ ]* recorded=20' "$root/card-slot.txt")" = 2 ] ||
		fail "sitting-first: card-slot.txt is not out, in, out, with his times"
	equal 1
	passed 3
	# The image's line before its card is read back, and after it.
	has "$out/sitting-first.end.txt" \
		'BE_MVP_K3_SITTING: IMAGE two-guests-off PENDING boots=3 passed=3 failed=0 margin=0 stopped=0 card=unread'
	# The first sitting's facts, from its first boot, for the second.
	"$python" -B -c 'import json, sys
json.dump(json.load(open(sys.argv[1]))["observed"], open(sys.argv[2], "w"), indent=1, sort_keys=True)' \
		"$root/boots/boot-1.1-a1/result.json" "$stand/observed-first.json"
	read_back "$root" two-guests-off
	sit status 0 status
	has "$out/sitting-first.status.txt" \
		'image two-guests-off PASS boots=3 passed=3 failed=0 margin=0 stopped=0 card=equal'
	make_record sitting-first.record 0 "$root" first
	recorded sitting-first "$root"
	has "$out/records/${root##*/}/mvp/bundle.txt" \
		'image=two-guests-off result=PASS boots=3/3 spares=0'
	pass sitting-first "every step on the declared plan: six resets by the dongle; each reading's s and ten lines, and nothing typed in a boot from a card; card-slot.txt out, in, out with his times; reading 1 equal=6; three boots, each passing the form; end's line of the image PENDING card=unread, and status's after the read-back PASS card=equal; the record: the image PASS, each boot judged again, its manifest checked, a board record by the ledger's method, its paths from their roots and the host name <host>, and no digest, home path, or private value in it"
}

# --------------------------------------- 2: the whole second sitting
case_sitting_second() {
	local image

	[ -s "$stand/observed-first.json" ] || fail "sitting-second: no facts of sitting-first"
	sit_args=(observed=observed-first.json)
	written_sitting sitting-second second
	session 1 3
	session 2 1
	session 3 1
	card_tool_end sitting-second
	sit end 0 end "K3_CARD_DEVICE=$reader" "${end_args[@]}"
	sit_args=()
	[ "$(dongle_resets)" = 10 ] || fail "sitting-second: $(dongle_resets) resets, not ten"
	equal 1 2 3
	passed 5
	grep -qF "NOTE the last sitting has ended: remove the card reader's access rule; BE_MVP_K3_CARD: REMOVE /usr/bin/sudo " \
		"$out/sitting-second.end.txt" || fail "sitting-second: the access rule's removal"
	for image in anchor k3-breach-g1 k3-breach-c; do
		read_back "$root" "$image"
	done
	make_record sitting-second.record 0 "$root" second
	recorded sitting-second "$root"
	[ "$(grep -c '^readback=[1-3] image=[a-z0-9-]* record=readback-[a-z0-9-]*-2\.txt verdict=same$' \
		"$out/records/${root##*/}/mvp/bundle.txt")" = 3 ] ||
		fail "sitting-second: the record's three read-backs"
	pass sitting-second "three sessions with the first sitting's facts: ten resets; four readings, each equal=6; five boots, each passing the form; the access rule's removal printed; the record, of three sessions, each read back the same"
}

# ------------------------------------- 12: a boot from the NOR, card in
case_nor_boot() {
	local resets keys
	written_sitting nor-boot first
	card_records "$root" two-guests-off
	sit card-in-1 0 card-in-1
	resets=$(dongle_resets) keys=$(lines '"t": ' "$FAKE_UBOOT/received.log")
	sit boot-1.1 1 boot-1.1
	grep -q "^BE_MVP_K3_SITTING: STOP step=boot-1.1 attempt=1 stop=B4 the boot's ROM lines are the NOR's" \
		"$out/nor-boot.boot-1.1.txt" || fail "nor-boot: not B4"
	has "$root/boots/boot-1.1-a1/run.txt" outcome=nor
	grep -q '(stop B4)$' "$root/boots/boot-1.1-a1/check.txt" || fail "nor-boot: no finding of the form's B4"
	[ "$(dongle_resets)" = $((resets + 1)) ] && [ "$(lines '"t": ' "$FAKE_UBOOT/received.log")" = "$keys" ] ||
		fail "nor-boot: a key, or a reset after the boot"
	# The NOR's own boot command runs on, to Fedora; the close-out.
	wait_state fedora
	sit card-out-1 0 card-out-1
	sit reading-1 0 reading-1
	grep -qx fedora_shutdown=clean-halt "$root/readings/reading-1.txt" &&
		[ "$(tail -n 1 "$root/resets.tsv" | cut -f5)" = fedora-down ] ||
		fail "nor-boot: reading-1 did not shut Fedora down, then reset"
	equal 1
	sit end 0 end
	pass sitting-nor-boot "the card recorded in and none in the slot: outcome nor, STOP stop=B4 with the form's finding, no key and no reset after, the NOR's boot to Fedora; then card-out-1, reading-1 (Fedora shut down, the reset fedora-down, equal=6), and end"
}

# -------------------------------------- 14: captures the form refuses
case_form_refused() {
	local resets
	written_sitting form-refused first
	card_records "$root" two-guests-off
	insert two-guests-off "$(derived flash \
		-e '/^DRAM:/a SF: Detected gd25lq64c with page size 256 Bytes, erase size 4 KiB, total 8 MiB' \
		-e 's/^\(.* reboot: read PMIC reg 0xab value\) 0x0$/\1 0x1/')"
	sit card-in-1 0 card-in-1
	resets=$(dongle_resets)
	sit boot-1.1 1 boot-1.1
	grep -q '^BE_MVP_K3_SITTING: STOP step=boot-1.1 attempt=1 stop=B2 .*(stop B2)$' \
		"$out/form-refused.boot-1.1.txt" || fail "form-refused: not B2 of the flash's line"
	has "$root/boots/boot-1.1-a1/run.txt" stops=B2,B11
	# A stop of the board is not taken up again: refused, no reset; only
	# the close-out follows.
	sit boot-1.1-again 5 boot-1.1 K3_SITTING_RESUME=boot-1.1
	grep -qF 'boot-1.1 stopped the board: a stop of the board is not taken up again' \
		"$out/form-refused.boot-1.1-again.txt" && [ ! -e "$root/boots/boot-1.1-a2" ] &&
		[ "$(dongle_resets)" = $((resets + 1)) ] ||
		fail "form-refused: the stop of the board taken up again, or a reset after it"
	sit boot-1.2 5 boot-1.2
	grep -qF 'the board stopped at boot-1.1' "$out/form-refused.boot-1.2.txt" ||
		fail "form-refused: a boot after the stop of the board"
	rm -- "$FAKE_K3_BOARD/card.json"
	sit card-out-1 0 card-out-1
	sit reading-1 0 reading-1
	equal 1
	sit end 0 end
	grep -qx 'BE_MVP_K3_SITTING: IMAGE two-guests-off NOT-RUN boots=1 passed=0 failed=0 margin=0 stopped=1 card=unread' \
		"$out/form-refused.end.txt" || fail "form-refused: end's line of the image"
	# A sitting of its own: a monitor line changed, an image's failure,
	# recorded, and the session's other boots go on.
	written_sitting form-image first
	card_records "$root" two-guests-off
	insert two-guests-off "$(derived monitor -e 's/^\(BE_MVP:13 RUN_COMPLETE domains=2 records=\)138 /\1137 /')"
	sit card-in-1 0 card-in-1
	resets=$(dongle_resets)
	sit boot-1.1 3 boot-1.1
	grep -q '^BE_MVP_K3_SITTING: FAIL step=boot-1.1 attempt=1 class=image ' "$out/form-image.boot-1.1.txt" ||
		fail "form-refused: a monitor line changed is not an image's failure"
	has "$root/boots/boot-1.1-a1/run.txt" verdict=FAIL
	[ "$(dongle_resets)" = $((resets + 1)) ] || fail "form-refused: a reset after the image's failure"
	insert two-guests-off
	sit boot-1.2 0 boot-1.2
	sit boot-1.3 0 boot-1.3
	rm -- "$FAKE_K3_BOARD/card.json"
	sit card-out-1 0 card-out-1
	sit reading-1 0 reading-1
	equal 1
	sit end 0 end
	grep -qx 'BE_MVP_K3_SITTING: IMAGE two-guests-off FAIL boots=3 passed=2 failed=1 margin=0 stopped=0 card=unread' \
		"$out/form-image.end.txt" || fail "form-refused: end's line of the image's failure"
	pass sitting-form-refused "a probe of the flash with the power chip's download flag: STOP stop=B2, stops=B2,B11 recorded, no reset after it; taken up by name, refused (a stop of the board), and boot-1.2 refused; card-out-1, reading-1 equal=6, and end, its line two-guests-off NOT-RUN stopped=1; in a sitting of its own, a monitor line changed: FAIL class=image, the image's failure recorded, no reset after it; boot-1.2 and boot-1.3, card-out-1, reading-1 equal=6, and end, its line two-guests-off FAIL boots=3 passed=2 failed=1"
}

# -------------------------- 15 and 20: a run that never ends, closed out
case_never_ends() {
	local resets silent
	written_sitting never-ends first
	card_records "$root" two-guests-off
	insert two-guests-off "$(derived cut -e '/^Starting kernel \.\.\./q')"
	sit card-in-1 0 card-in-1
	resets=$(dongle_resets)
	sit boot-1.1 3 boot-1.1 K3_WAIT_SECONDS=2
	grep -q '^BE_MVP_K3_SITTING: FAIL step=boot-1.1 attempt=1 class=image a run that never ends: no end line within 2 s; ' \
		"$out/never-ends.boot-1.1.txt" && grep -qx outcome=timeout "$root/boots/boot-1.1-a1/run.txt" &&
		[ "$(dongle_resets)" = $((resets + 1)) ] ||
		fail "never-ends: not the time limit's failure with the form's finding, or a reset after"
	# An image's failure: the session's next boot, its reset by the hang
	# reason (the driver's --hang), passes; the one after it never ends.
	insert two-guests-off
	sit boot-1.2 0 boot-1.2
	has "$root/boots/boot-1.2-a1/reset.txt" reason=hang
	insert two-guests-off "$(derived cut -e '/^Starting kernel \.\.\./q')"
	sit boot-1.3 3 boot-1.3 K3_WAIT_SECONDS=2
	grep -q '^BE_MVP_K3_SITTING: FAIL step=boot-1.3 attempt=1 class=image a run that never ends: ' \
		"$out/never-ends.boot-1.3.txt" ||
		fail "never-ends: the third boot did not fail as the first did"
	has "$root/boots/boot-1.3-a1/run.txt" outcome=timeout
	pass sitting-never-ends "a capture cut after Starting kernel: outcome timeout, FAIL class=image naming the time limit with the form's finding, no reset after; the next boot, its reset by the hang reason (--hang), passing; the third, cut again, failing the same way"
	# reading-1's one reset by the hang reason, after the timeout.
	rm -- "$FAKE_K3_BOARD/card.json"
	sit card-out-1 0 card-out-1
	sit reading-1 0 reading-1
	[ "$(tail -n 1 "$root/resets.tsv" | cut -f5)" = hang ] || fail "close-out: reading-1's reset is not the hang reason's"
	equal 1
	# The end, first with a card reader's tool that passes and prints no
	# removal command (beside's), then taken up without K3_CARD_DEVICE.
	silent=$(beside close-out silent)
	sit end 1 end "K3_CARD_DEVICE=$reader" "tool=$silent"
	grep -qF "STOP step=end attempt=1 stop=tool k3-card-device.py printed no removal command" \
		"$out/never-ends.end.txt" || fail "close-out: a card reader's tool that printed no removal command is not stop=tool"
	sit end-again 0 end K3_SITTING_RESUME=end
	grep -qF "NOTE the card reader's access rule stays until the last sitting has ended; K3_CARD_DEVICE was not given, so no removal command is printed" \
		"$out/never-ends.end-again.txt" || fail "close-out: the end without K3_CARD_DEVICE"
	has "$root/env/fedora.txt" fedora=up-before
	grep -qx 'BE_MVP_K3_SITTING: IMAGE two-guests-off FAIL boots=3 passed=1 failed=2 margin=0 stopped=0 card=unread' \
		"$out/never-ends.end-again.txt" || fail "close-out: end's line of the image"
	pass sitting-close-out "after the stopped boot: card-out-1, reading-1 (its reset by the hang reason, --hang), and end: given a card reader's tool that prints no removal command, STOP stop=tool; taken up without K3_CARD_DEVICE, Fedora up before it and not reset again"
}

# ----------------------------------------- 16: boots the session did not plan
case_unplanned_boot() {
	local spl='U-Boot SPL 2022.10 (Jan 01 2026 - 00:00:00 +0000)'
	written_sitting unplanned first
	card_records "$root" two-guests-off
	insert two-guests-off "$(derived second -e "\$a $spl")"
	sit card-in-1 0 card-in-1
	sit boot-1.1 1 boot-1.1
	grep -q '^BE_MVP_K3_SITTING: STOP step=boot-1.1 attempt=1 stop=B3 a boot that the session did not plan' \
		"$out/unplanned.boot-1.1.txt" || fail "unplanned: a second SPL banner is not B3"
	has "$root/boots/boot-1.1-a1/run.txt" outcome=boot
	# A banner between two boots, inside the session: the next reset's audit.
	written_sitting unplanned-in first
	card_records "$root" two-guests-off
	insert two-guests-off
	sit card-in-1 0 card-in-1
	sit boot-1.1 0 boot-1.1
	printf '%s\nU-Boot 2022.10 (stand-in)\n' "$spl" >>"$K3_SERIAL_LOG"
	sit boot-1.2 1 boot-1.2
	grep -q '^BE_MVP_K3_SITTING: STOP step=boot-1.2 attempt=1 stop=B3 .*an unexplained banner' \
		"$out/unplanned-in.boot-1.2.txt" || fail "unplanned: a banner inside the session is not B3"
	# Outside it: after reading-0, before the card goes in.
	written_sitting unplanned-out first
	printf '%s\nU-Boot 2022.10 (stand-in)\n' "$spl" >>"$K3_SERIAL_LOG"
	card_records "$root" two-guests-off
	insert two-guests-off
	sit card-in-1 0 card-in-1
	sit boot-1.1 1 boot-1.1
	grep -q '^BE_MVP_K3_SITTING: STOP step=boot-1.1 attempt=1 stop=12 .*an unexplained banner' \
		"$out/unplanned-out.boot-1.1.txt" || fail "unplanned: a banner outside the session is not 12"
	pass sitting-unplanned-boot "a second SPL banner in a boot: outcome boot, STOP stop=B3; a banner between two boots: the next reset's audit, STOP stop=B3 inside the session, 12 outside it"
}

# --------------------------- 18 and 17: an input changed, then the dongle
case_dongle() {
	local board=$stand/gate-written/images/two-guests-off/board.json before
	written_sitting dongle first
	card_records "$root" two-guests-off
	insert two-guests-off
	sit card-in-1 0 card-in-1
	cp -- "$board" "$out/dongle.board.json"
	printf ' ' >>"$board"
	before=$(contacts "$root")
	sit boot-1.1-changed 5 boot-1.1
	grep -q '^BE_MVP_K3_SITTING: REFUSED boot-1.1: .* has changed since begin' "$out/dongle.boot-1.1-changed.txt" &&
		[ "$(contacts "$root")" = "$before" ] || fail "inputs-changed: not refused before any reset"
	cp -- "$out/dongle.board.json" "$board"
	pass sitting-inputs-changed "board.json changed after begin: boot-1.1 refused, exit 5, before any reset"
	before=$(grep -c . "$FAKE_K3CTL/commands.log")
	"$python" -B -c 'import json, sys
path = sys.argv[1] + "/spec.json"
spec = json.load(open(path))
spec["fcrec"] = 1
json.dump(spec, open(path, "w"))' "$FAKE_K3CTL"
	sit boot-1.1 1 boot-1.1
	grep -qF "STOP step=boot-1.1 attempt=1 stop=1 the dongle's status before the reset is not clean" \
		"$out/dongle.boot-1.1.txt" &&
		[ "$(tail -n +$((before + 1)) "$FAKE_K3CTL/commands.log" | tr '\n' ' ')" = 'ping status ' ] ||
		fail "dongle: not the console's stop 1 after ping and status alone"
	pass sitting-dongle "fcrec=1 at boot-1.1: the console's STOP stop=1, the dongle received ping and status alone, the boot step stopped"
}

# ------------------------------------- 25: the workstation's bus at a boot
case_usb() {
	written_sitting usb first
	card_records "$root" two-guests-off
	insert two-guests-off
	sit card-in-1 0 card-in-1
	sit boot-1.1 1 boot-1.1 usb=rom
	grep -qF "STOP step=boot-1.1 attempt=1 stop=B4 the boot ROM's download device is on the workstation's bus: the ROM did not take the card" \
		"$out/usb.boot-1.1.txt" || fail "usb: the boot ROM's device is not B4"
	has "$root/boots/boot-1.1-a1/run.txt" check_status=0
	sit boot-1.1-again 5 boot-1.1 usb=fastboot K3_SITTING_RESUME=boot-1.1
	grep -qF 'boot-1.1 stopped the board: a stop of the board is not taken up again' \
		"$out/usb.boot-1.1-again.txt" && [ ! -e "$root/boots/boot-1.1-a2" ] ||
		fail "usb: the stop of the board taken up again"
	# A sitting of its own: a fastboot interface of another device.
	written_sitting usb-fastboot first
	card_records "$root" two-guests-off
	insert two-guests-off
	sit card-in-1 0 card-in-1
	sit boot-1.1 1 boot-1.1 usb=fastboot
	grep -qF 'STOP step=boot-1.1 attempt=1 stop=B3 a fastboot interface is on the workstation' \
		"$out/usb-fastboot.boot-1.1.txt" || fail "usb: a fastboot interface of another device is not B3"
	! grep -h 'STOP\|^usb=' "$out"/usb.boot-1.1*.txt "$out"/usb-fastboot.boot-1.1.txt \
		"$root"/boots/*/run.txt "$out"/session-usb/boots/*/run.txt | grep -q '361c\|1001\|1234' ||
		fail "usb: a device's ID in a stop or a record"
	pass sitting-usb "the boot ROM's download device at a boot's judgement: STOP stop=B4 ahead of the form's pass, not taken up again; in a sitting of its own, a fastboot interface of another device: STOP stop=B3; no ID in either"
}

# ------------------------------------------------- 27: the sitting's end
case_end() {
	written_sitting end first
	session 1 3
	cp -- "$root/preflight-before/verdict.txt" "$out/end.verdict"
	sed -i 's/ timebase_frequency=24000000 / timebase_frequency=25000000 /' "$root/preflight-before/verdict.txt"
	sit end 1 end
	grep -qF 'STOP step=end attempt=1 stop=B2 the preflight after the sitting is not the one before it' \
		"$out/end.end.txt" || fail "end: another verdict line is not B2"
	cp -- "$out/end.verdict" "$root/preflight-before/verdict.txt"
	sit end-again 5 end K3_SITTING_RESUME=end
	grep -qF 'end stopped the board: a stop of the board is not taken up again' \
		"$out/end.end-again.txt" || fail "end: the stop of the board taken up again"
	# A sitting of its own whose end passes.
	written_sitting end-rule first
	session 1 3
	card_tool_end sitting-end
	sit end 0 end "K3_CARD_DEVICE=$reader" "${end_args[@]}"
	grep -qF "NOTE the card reader's access rule stays until the last sitting has ended; BE_MVP_K3_CARD: REMOVE /usr/bin/sudo /usr/bin/rm -f " \
		"$out/end-rule.end.txt" || fail "end: no line of the access rule's removal"
	has "$root/env/fedora.txt" fedora=up
	! grep -qh 'udevadm\|rules\.d' "$FAKE_K3_BOARD/commands.log" "$FAKE_K3CTL/commands.log" "$FAKE_UBOOT/tmux.log" ||
		fail "end: the access rule's removal reached a fake"
	pass sitting-end "the preflight after with another verdict line: STOP stop=B2, not taken up again; in a sitting of its own, end: Fedora started, the access rule's removal printed, with the rule kept until the last sitting; nothing of it reached a fake"
}

# ------------------------------------------- 28: the record of a sitting
# copy NAME [SITTING]: case 1's (or case 2's) run root, with its read-back
# after the session, and its store, as OUT/session-record-NAME.
copy() {
	local to=$out/session-record-$1 from=session-sitting-${2:-first}

	[ ! -e "$to" ] || fail "copy: $to exists"
	cp -a -- "$out/$from" "$to"
	cp -a -- "$out/store/$from" "$out/store/${to##*/}"
	printf '%s\n' "$to"
}

# refused NAME WHY: the record of copy NAME refused, its output naming WHY,
# and no record left of it.
refused_record() {
	grep -qF -- "$2" "$out/record-$1.txt" &&
		[ ! -e "$out/records/session-record-$1" ] ||
		fail "sitting-record: $1 is not refused for '$2', or its record is left"
}

case_record() {
	local copy file saved=$out/record-saved row name text why

	# A digest of a range of the NOR, planted in a kept step record.
	copy=$(copy digest)
	printf 'note=%s\n' "$(cut -f2 -- "$out/store/session-record-digest/readings/reading-1/digests.tsv" | head -n 1)" \
		>>"$copy/sitting/steps/04-reading-0-a1.txt"
	make_record record-digest 1 "$copy" first
	refused_record digest "finding mvp/sitting/steps/04-reading-0-a1.txt: a digest of a range of the NOR"
	# A boot's capture changed, and its line of SHA256SUMS with it.
	copy=$(copy capture)
	sed -i 's/BE_MVP:14 /BE_MVP:15 /' -- "$copy/boots/boot-1.2-a1/serial.log"
	for file in "$copy"/boots/boot-1.2-a1/*; do
		[ "${file##*/}" = SHA256SUMS ] || printf '%s  %s\n' "$(sha "$file")" "${file##*/}"
	done >"$saved"
	mv -- "$saved" "$copy/boots/boot-1.2-a1/SHA256SUMS"
	make_record record-capture 1 "$copy" first
	refused_record capture 'FAIL boot-1.2-a1 two-guests-off: recorded PASS, judged again, its exit status, check.txt, result.json, log.json not the same'
	# board.json, then the second sitting's observed.json, changed after
	# the sitting (each put back).
	for row in "board|first|gate-written/images/two-guests-off/board.json|two-guests-off.board" \
		"observed|second|observed-first.json|observed"; do
		IFS='|' read -r name text file why <<<"$row"
		copy=$(copy "$name" "$text")
		cp -- "$stand/$file" "$saved"
		printf ' ' >>"$stand/$file"
		make_record "record-$name" 1 "$copy" "$text"
		mv -- "$saved" "$stand/$file"
		refused_record "$name" "inputs changed since begin: $why"
	done
	# A sitting on stand-ins, recorded with the recipe's own paths: by the
	# tool, and by ./mvp/mvp, whose recipe would write under mvp/results/.
	copy=$(copy defaults)
	make_record record-defaults 1 "$copy" first -defaults
	refused_record defaults "the sitting ran with gate=$stand/gate-written, and this record is given "
	expect record-wrapper 2 "$mvp_dir/mvp" k3-sitting-record K3_SITTING=first "K3_RUN_ROOT=$copy"
	grep -qF "the sitting ran with gate=$stand/gate-written, and this record is given $repo_root/build/mvp/k3/gate" \
		"$out/record-wrapper.txt" && [ ! -e "$mvp_dir/results/session-record-defaults" ] ||
		fail "sitting-record: ./mvp/mvp k3-sitting-record on a sitting on stand-ins"
	# A path of the checkout outside the sitting's roots (refused on
	# the host and in the evaluator alike), the workstation's host name, a
	# USB ID, and the card reader's link, each in a kept file. Another
	# account's home path is tools/evidence.py's self-test's case.
	for row in "checkout|${mvp_dir%/mvp}/notes/serial.txt|a path under the checkout or HOME outside the sitting's roots" \
		"host|on $(uname -n)|the workstation's host name" \
		"usb|idVendor=361c idProduct=1001|a USB vendor or product ID" \
		"reader|$reader|a card reader's stable link"; do
		IFS='|' read -r name text why <<<"$row"
		copy=$(copy "$name")
		printf '%s\n' "$text" >>"$copy/sitting/refusals.txt"
		make_record "record-$name" 1 "$copy" first
		refused_record "$name" "finding mvp/sitting/refusals.txt: $why"
	done
	# The source one commit past the sitting's that changes the record's
	# tool and a plan's page: the record made, naming both commits, the
	# tool, and one path elsewhere. Then a later commit that changes the
	# driver: refused. The source is put back after each.
	copy=$(copy head)
	name=$(source_git "$stand/source" rev-parse HEAD)
	mkdir -p -- "$stand/source/planning"
	printf 'a page\n' >"$stand/source/planning/page.md"
	printf 'a later tool\n' >"$stand/source/mvp/tools/evidence.py"
	source_git "$stand/source" add planning/page.md mvp/tools/evidence.py
	source_git "$stand/source" commit -q -m later
	text=$(source_git "$stand/source" rev-parse HEAD)
	make_record record-head 0 "$copy" first
	source_git "$stand/source" reset -q --hard "$name"
	has "$out/records/session-record-head/mvp/bundle.txt" \
		"source_commit=$text" "sitting_commit=$name" \
		changed_since_sitting=mvp/tools/evidence.py changed_elsewhere=1 \
		watched=bringup/,mvp/ may_change=mvp/tests/test-k3-session.sh,mvp/tools/evidence.py
	copy=$(copy driver)
	printf 'a changed driver\n' >"$stand/source/mvp/tools/k3-sitting.py"
	source_git "$stand/source" add mvp/tools/k3-sitting.py
	source_git "$stand/source" commit -q -m driver
	make_record record-driver 1 "$copy" first
	source_git "$stand/source" reset -q --hard "$name"
	refused_record driver "mvp/tools/k3-sitting.py differs from the sitting's commit ${name:0:12} in the source"
	# A passing boot's result.json and export gone, with their lines of
	# SHA256SUMS: judged again, the form writes both, so it is refused.
	copy=$(copy result)
	rm -f -- "$copy/boots/boot-1.1-a1/result.json" "$copy/boots/boot-1.1-a1/log.json"
	sed -i '/  \(result\|log\)\.json$/d' -- "$copy/boots/boot-1.1-a1/SHA256SUMS"
	make_record record-result 1 "$copy" first
	refused_record result 'FAIL boot-1.1-a1 two-guests-off: recorded PASS, judged again, result.json'
	# One byte of a boot's load.txt changed after the boot, and not
	# its line of SHA256SUMS, which nothing else of the record compares.
	copy=$(copy sums)
	sed -i '1s/^./X/' -- "$copy/boots/boot-1.1-a1/load.txt"
	make_record record-sums 1 "$copy" first
	refused_record sums 'boot-1.1-a1: its files are not its SHA256SUMS'
	pass sitting-record "case 1's and case 2's records (cases 1 and 2); the record made at a later commit that changes the record's tool and a plan's page, naming both commits, the tool, and one path elsewhere; refused, and no record left: a digest of a range of the NOR in a step record; a capture changed with its SHA256SUMS (judged again, not the same); board.json, and the second sitting's observed.json, changed; a sitting on stand-ins with the recipe's paths, by the tool and by ./mvp/mvp; a path of the checkout outside the sitting's roots, the workstation's host name, a USB ID, the reader's link; a later commit that changes the driver; a passing boot's result.json and export gone; one byte of a boot's load.txt, its SHA256SUMS unchanged"
}

# ------------------------------------- 29: the read-back after a session
case_readback() {
	local copy unread="session 1's card, of two-guests-off, is unread since its card=out"

	copy=$(copy no-readback)
	rm -- "$copy/card/readback-two-guests-off-2.txt"
	make_record record-no-readback 1 "$copy" first
	refused_record no-readback "$unread"
	copy=$(copy early-readback)
	sed -i 's/^started=.*/started=2026-01-02T10:30:00Z/' -- "$copy/card/readback-two-guests-off-2.txt"
	make_record record-early-readback 1 "$copy" first
	refused_record early-readback "$unread"
	# A read-back of another record of the image than the one that
	# card-in-1 admitted, or of another card image: neither is its card's.
	copy=$(copy other-readback)
	sed -i 's/^write_record=write-two-guests-off-1\.txt /write_record=write-two-guests-off-2.txt /' -- \
		"$copy/card/readback-two-guests-off-2.txt"
	make_record record-other-readback 1 "$copy" first
	refused_record other-readback "$unread"
	copy=$(copy digest-readback)
	sed -i "s/^card_sha256=.*/card_sha256=$(printf '%064d' 7)/" -- \
		"$copy/card/readback-two-guests-off-2.txt"
	make_record record-digest-readback 1 "$copy" first
	refused_record digest-readback "$unread"
	# One that failed without a region that differs (a read that stopped):
	# unread; one that found a region different: different.
	copy=$(copy stopped-readback)
	sed -i 's/^verdict=.*/verdict=FAIL failed_at=0x400/' -- \
		"$copy/card/readback-two-guests-off-2.txt"
	make_record record-stopped-readback 1 "$copy" first
	refused_record stopped-readback "$unread"
	copy=$(copy failed-readback)
	sed -i 's/^verdict=.*/region=fit differ first=0x400\nverdict=FAIL first_difference=0x400 region=fit/' -- \
		"$copy/card/readback-two-guests-off-2.txt"
	make_record record-failed-readback 0 "$copy" first
	has "$out/records/session-record-failed-readback/mvp/bundle.txt" stops=B3 \
		'readback=1 image=two-guests-off record=readback-two-guests-off-2.txt verdict=different' \
		'image=two-guests-off result=NOT-RUN boots=3/3 spares=0'
	pass sitting-readback "no read-back after card-out-1, one that started before his card=out time, one that names another write record than card-in-1's, one of another card image, and one that stopped without a region that differs: each unread, the record refused; one that found a region different: the record made, different, stops=B3, the image NOT-RUN"
}

# ------------- 33: the first sitting's boot, closed out by the tools
# The first sitting's facts: begin to card-in-1 passed; boot-1.1's banners
# began and did not finish (the first sitting's boot from a card, its
# SPL's lines, then nothing), outcome no-banners, the form's exit 1, a
# stop of the board, not taken up again; card-out-1. The record of a copy
# of that run root, a sitting stopped at a boot, the card out and read
# back. Then reading-1, its reset the console's card-hang, and end; the
# record of the sitting, closed. Then a
# sitting whose three boots passed and whose reading-1 the bus stopped
# before its reading began: its record, stopped at reading-1, with no
# reading-1.
case_stopped_record() {
	local early=$out/session-record-stopped-boot store record boot
	written_sitting stopped first
	store=$out/store/${root##*/} record=$out/records/${root##*/}
	card_records "$root" two-guests-off
	insert two-guests-off "$(derived first-sitting "${card_head[@]}" -e '/DDR training consume/q')"
	sit card-in-1 0 card-in-1
	sit boot-1.1 1 boot-1.1 K3_CARD_BOOT_SECONDS=2
	has "$root/boots/boot-1.1-a1/run.txt" outcome=no-banners check_status=1 verdict=STOP stops=B5
	grep -qx 'BE_MVP_K3_SITTING: STOP step=boot-1.1 attempt=1 stop=B5 0 firmware banner lines before the markers, expected 1 (stop B5)' \
		"$out/stopped.boot-1.1.txt" || fail "stopped-record: boot-1.1: $(tail -n 1 "$out/stopped.boot-1.1.txt")"
	sit boot-1.1-again 5 boot-1.1 K3_SITTING_RESUME=boot-1.1 K3_CARD_BOOT_SECONDS=2
	grep -qF 'boot-1.1 stopped the board: a stop of the board is not taken up again' \
		"$out/stopped.boot-1.1-again.txt" && [ ! -e "$root/boots/boot-1.1-a2" ] ||
		fail "stopped-record: the stop of the board taken up again"
	rm -- "$FAKE_K3_BOARD/card.json"
	sit card-out-1 0 card-out-1
	read_back "$root" two-guests-off
	printf 'insertion=new\n' >>"$root/card/readback-two-guests-off-2.txt"
	cp -a -- "$root" "$early"
	cp -a -- "$store" "$out/store/${early##*/}"
	make_record stopped-boot.record 0 "$early" first
	recorded stopped-boot "$early"
	has "$out/records/${early##*/}/mvp/bundle.txt" 'result=stopped step=boot-1.1' \
		'steps=7 pass=6 stop=1 fail=0' preflight_before=kept 'preflight_after=absent: end did not pass'
	sit reading-1 0 reading-1
	has "$root/sitting/steps/${index[first:reading-1]}-reading-1-a1.txt" flag=--card-hang
	equal 1
	sit end 0 end
	[ "$(tail -n +2 -- "$root/resets.tsv" | cut -f5 | tr '\n' ' ')" = 'fedora-down idle-prompt card-hang idle-prompt ' ] &&
		grep -qx 'audit=banners=4 resets=4 findings=0' "$root/env/fedora.txt" &&
		[ "$(lines '"card": true' "$FAKE_UBOOT/received.log")" = 0 ] ||
		fail "stopped-record: not the closed sitting's resets and audit, or a key in a boot from the card"
	make_record stopped.record 0 "$root" first
	recorded stopped "$root"
	has "$record/mvp/bundle.txt" result=closed 'steps=9 pass=8 stop=1 fail=0' \
		preflight_before=kept preflight_after=kept 'resets=human=0 k3ctl=4' \
		stops=B5 changed_since_sitting=none changed_elsewhere=0 tool_tree=other \
		'boot=boot-1.1-a1 image=two-guests-off outcome=no-banners check=1 stops=B5 usb=clean verdict=STOP judged=again excerpt=none' \
		'reading=reading-1 verdict=PASS equal=6'
	! grep -q '^boot=boot-1.1-a2 ' "$record/mvp/bundle.txt" ||
		fail "stopped-record: a second attempt of a stop of the board in the record"
	grep -q '^commits=the boots were run and judged at the sitting with the tools of sitting_commit .*; that tree is not the source, so the record shows nothing of that form beyond its results, ' "$record/mvp/bundle.txt" ||
		fail "stopped-record: the record's line of its commits"
	written_sitting stopped-bus first
	card_records "$root" two-guests-off
	insert two-guests-off
	sit card-in-1 0 card-in-1
	for boot in 1 2 3; do
		sit "boot-1.$boot" 0 "boot-1.$boot"
	done
	rm -- "$FAKE_K3_BOARD/card.json"
	sit card-out-1 0 card-out-1
	read_back "$root" two-guests-off
	sit reading-1 1 reading-1 usb=fastboot
	grep -qF 'STOP step=reading-1 attempt=1 stop=j a fastboot interface' "$out/stopped-bus.reading-1.txt" &&
		[ ! -e "$root/readings/reading-1.txt" ] && [ ! -e "$out/store/${root##*/}/readings/reading-1" ] ||
		fail "stopped-record: reading-1 not stopped by the bus before its reading began"
	make_record stopped-bus.record 0 "$root" first
	recorded stopped-bus "$root"
	has "$out/records/${root##*/}/mvp/bundle.txt" 'result=stopped step=reading-1' 'steps=10 pass=9 stop=1 fail=0' \
		preflight_before=kept 'preflight_after=absent: end did not pass' stops=j
	! grep -q '^reading=reading-1 ' "$out/records/${root##*/}/mvp/bundle.txt" ||
		fail "stopped-record: a line of a reading-1 that never began"
	pass sitting-stopped-record "the first sitting's boot (its banners begun and not finished, outcome no-banners, the form's exit 1, stop B5 by its firmware banner, the earliest stage not reached), a stop of the board, refused when taken up by name; card-out-1; the record of that sitting, stopped at boot-1.1, the card out and read back; reading-1 with --card-hang (its reset card-hang, equal=6), end (the audit's 4 banners and 4 resets, no finding), no key in a boot from the card, and the record, closed, with the boot judged again; and a sitting whose three boots passed, stopped by a fastboot interface at reading-1 before its reading began: its record, result=stopped step=reading-1, stops=j, no reading-1 line"
}

# ---------------- 35: the other ways that a boot from a card stops
# closed_out REASON: after the case's boot-1.1 stopped with the card in,
# card-out-1, the card's read-back, reading-1 (its reset REASON's,
# equal=6), end (its audit without a finding), and the sitting's record,
# closed; no key reached a boot from the card.
closed_out() {
	rm -- "$FAKE_K3_BOARD/card.json"
	sit card-out-1 0 card-out-1
	read_back "$root" two-guests-off
	sit reading-1 0 reading-1
	[ "$(tail -n 1 "$root/resets.tsv" | cut -f5)" = "$1" ] ||
		fail "$case_name: reading-1's reset is not $1's"
	equal 1
	sit end 0 end
	grep -q '^audit=banners=[0-9]* resets=[0-9]* findings=0$' "$root/env/fedora.txt" &&
		[ "$(lines '"card": true' "$FAKE_UBOOT/received.log")" = 0 ] ||
		fail "$case_name: the audit found a banner, or a key reached a boot from the card"
	make_record "$case_name.record" 0 "$root" first
	recorded "$case_name" "$root"
	has "$out/records/${root##*/}/mvp/bundle.txt" result=closed preflight_after=kept
}

# stopped_at NAME OUTCOME REASON CAPTURE [VAR=VALUE...]: a sitting of its
# own whose boot-1.1, with the driver's settings VAR=VALUE, boots CAPTURE
# from the card and stops with OUTCOME; then closed_out REASON.
stopped_at() {
	local capture=$4 outcome=$2 reason=$3
	written_sitting "$1" first
	shift 4
	card_records "$root" two-guests-off
	insert two-guests-off "$capture"
	sit card-in-1 0 card-in-1
	sit boot-1.1 1 boot-1.1 "$@"
	has "$root/boots/boot-1.1-a1/run.txt" "outcome=$outcome" verdict=STOP
	closed_out "$reason"
}

# The first sitting's boot from a card cut at each of its later stages:
# after the firmware's banner (no U-Boot banner, so its reset's wait for
# the banners stops: outcome no-banners, the reading's reset card-hang);
# after the firmware's art and two lines of its failure form (the same,
# the stop's text the first of them, as the form puts it first);
# at U-Boot's prompt after a load that failed (outcome prompt;
# idle-prompt); after U-Boot's banner (outcome timeout; the reading's
# reset card-uboot-hang): each closed out. And after the boot ROM's lines
# alone (outcome no-banners): the boot taken up again, and then reading-1,
# each with --card-hang, and each reset refused, since no SPL banner shows
# a boot from a card, so that each stops (stop 1, the flag's words) with
# no reset made, the reading with an empty digests.tsv in the store, and
# the sitting returns to the responsible human; no end; its record,
# stopped at boot-1.1, holds the boot taken up again as an attempt with no
# capture to judge, and keeps reading-1's record and stop with no digest.
case_card_stops() {
	local capture store record resets
	local refused="the port-open rule holds no reason to reset now (no idle prompt, no terminal marker or Fedora halted with ${K3_TAIL_SECONDS} s quiet, no boot from a card stopped before U-Boot's banner with the card recorded in and ${K3_CARD_QUIET_SECONDS} s quiet, and no prior halt or terminal marker before a session's first reset); no reset was made; --card-hang was given, the session's last boot having shown no U-Boot banner, and the console's own condition still refused the reset: the sitting stops here and returns to the responsible human, who is present"
	# shellcheck disable=SC2016 # sed's last line, $
	stopped_at card-stop-banner no-banners card-hang \
		"$(derived card-stop-banner "${card_head[@]}" -e '/^U-Boot 2022\.10 /,$d')" \
		K3_CARD_BOOT_SECONDS=2
	grep -qx 'BE_MVP_K3_SITTING: STOP step=boot-1.1 attempt=1 stop=B5 0 U-Boot banner lines before the markers, expected 1 (stop B5)' \
		"$out/card-stop-banner.boot-1.1.txt" || fail "card-stops: the firmware's banner, then nothing: $(tail -n 1 "$out/card-stop-banner.boot-1.1.txt")"
	# shellcheck disable=SC2016 # sed's last line, $
	stopped_at card-stop-firmware no-banners card-hang \
		"$(derived card-stop-firmware "${card_head[@]}" \
			-e '/^Platform Name /i sbi_domain_finalize: domain context allocation failed (error -1004)\ninit_coldboot: domain finalize failed (error -1004)' \
			-e '/^Platform Name /,$d')" K3_CARD_BOOT_SECONDS=2
	grep -qx 'BE_MVP_K3_SITTING: STOP step=boot-1.1 attempt=1 stop=B5 the firmware stopped: sbi_domain_finalize: domain context allocation failed (error -1004) (stop B5)' \
		"$out/card-stop-firmware.boot-1.1.txt" || fail "card-stops: the firmware's art, then its two failure lines: $(tail -n 1 "$out/card-stop-firmware.boot-1.1.txt")"
	capture=$(derived card-stop-prompt "${card_head[@]}" \
		-e "/^Autoboot in 0 seconds\$/{a Failed to load '/be-mvp-two-guests-off-gcc.img'" -e 'q}')
	printf '=> ' >>"$capture"
	stopped_at card-stop-prompt prompt idle-prompt "$capture"
	stopped_at card-stop-uboot timeout card-uboot-hang \
		"$(derived card-stop-uboot "${card_head[@]}" -e '/^U-Boot 2022\.10 /q')" \
		K3_WAIT_SECONDS=2
	grep -qx "BE_MVP_K3_SITTING: STOP step=boot-1.1 attempt=1 stop=B5 a run that never ends: no end line within 2 s; 0 'DRAM:' lines after U-Boot's banner, expected 1" \
		"$out/card-stop-uboot.boot-1.1.txt" || fail "card-stops: U-Boot's banner, then nothing: $(tail -n 1 "$out/card-stop-uboot.boot-1.1.txt")"
	has "$root/boots/boot-1.1-a1/run.txt" stops=B5
	has "$out/records/${root##*/}/mvp/bundle.txt" stops=B5
	written_sitting card-stop-rom first
	store=$out/store/${root##*/} record=$out/records/${root##*/}
	card_records "$root" two-guests-off
	insert two-guests-off "$(derived card-stop-rom "${card_head[@]}" -e '/^j\.\.\./q')"
	sit card-in-1 0 card-in-1
	sit boot-1.1 1 boot-1.1 K3_CARD_BOOT_SECONDS=2
	has "$root/boots/boot-1.1-a1/run.txt" outcome=no-banners check_status=1 verdict=STOP stops=B4,B5
	grep -qx 'BE_MVP_K3_SITTING: STOP step=boot-1.1 attempt=1 stop=B4 0 U-Boot SPL banner lines before the markers, expected 1 (stop B4)' \
		"$out/card-stop-rom.boot-1.1.txt" || fail "card-stops: the boot ROM's lines alone: $(tail -n 1 "$out/card-stop-rom.boot-1.1.txt")"
	resets=$(grep -cx reset "$FAKE_K3CTL/commands.log")
	sit boot-1.1-again 5 boot-1.1 K3_SITTING_RESUME=boot-1.1 K3_CARD_BOOT_SECONDS=2
	grep -qF 'boot-1.1 stopped the board: a stop of the board is not taken up again' \
		"$out/card-stop-rom.boot-1.1-again.txt" || fail "card-stops: boot-1.1 again: $(tail -n 1 "$out/card-stop-rom.boot-1.1-again.txt")"
	[ "$(grep -cx reset "$FAKE_K3CTL/commands.log")" = "$resets" ] && [ ! -e "$root/boots/boot-1.1-a2" ] &&
		[ ! -e "$root/sitting/steps/${index[first:boot-1.1]}-boot-1.1-a2.txt" ] ||
		fail "card-stops: boot-1.1 again: a reset reached the dongle, or the attempt was recorded"
	rm -- "$FAKE_K3_BOARD/card.json"
	sit card-out-1 0 card-out-1
	read_back "$root" two-guests-off
	sit reading-1 1 reading-1
	# The close-out's reset refused after the boot ROM's lines alone: the
	# stop says what follows.
	grep -qx "BE_MVP_K3_SITTING: STOP step=reading-1 attempt=1 stop=1 k3-console.sh reset stopped (exit 1): $refused; the boot showed nothing but the boot ROM's lines: he takes the card out and presses the board's own reset button, the board starts its own Linux, and a new sitting begins" \
		"$out/card-stop-rom.reading-1.txt" || fail "card-stops: reading-1: $(tail -n 1 "$out/card-stop-rom.reading-1.txt")"
	[ "$(tail -n +2 -- "$root/resets.tsv" | cut -f5 | tr '\n' ' ')" = 'fedora-down idle-prompt ' ] &&
		[ -f "$store/readings/reading-1/digests.tsv" ] && [ ! -s "$store/readings/reading-1/digests.tsv" ] &&
		[ "$(grep -c . -- "$store/readings/reading-0/digests.tsv")" = 6 ] &&
		[ ! -e "$root/preflight-after" ] && [ ! -e "$root/sitting/steps/${index[first:end]}-end-a1.txt" ] ||
		fail "card-stops: the boot ROM's lines alone: not its resets, digests, and missing end"
	make_record card-stop-rom.record 0 "$root" first
	recorded card-stop-rom "$root"
	has "$record/mvp/bundle.txt" 'result=stopped step=boot-1.1' 'steps=8 pass=6 stop=2 fail=0' \
		preflight_before=kept 'preflight_after=absent: end did not pass' \
		'resets=human=0 k3ctl=2' 'stops=1 B4' \
		'boot=boot-1.1-a1 image=two-guests-off outcome=no-banners check=1 stops=B4,B5 usb=clean verdict=STOP judged=again excerpt=none'
	grep -q '^reading=reading-1 verdict=STOP stop=1 k3-console.sh reset stopped (exit 1): .* equal=0$' "$record/mvp/bundle.txt" &&
		grep -q '^attempt_utc=' "$record/mvp/sitting/readings/reading-1.txt" &&
		grep -q '^verdict=STOP stop=1 ' "$record/mvp/sitting/readings/reading-1.txt" &&
		[ ! -e "$record/mvp/preflight-after.txt" ] && [ -f "$record/mvp/preflight-before.txt" ] ||
		fail "card-stops: the record's reading-1, or its preflights"
	pass sitting-card-stops "the first sitting's boot from a card stopped after the firmware's banner (outcome no-banners, stop B5 by U-Boot's banner, the earliest stage not reached; reading-1's reset card-hang), after the firmware's art and two lines of its failure form (stop B5, its text the first of them), at U-Boot's prompt after a failed load (prompt; idle-prompt), and after U-Boot's banner (timeout, stop B5: U-Boot did not reach its environment's line, the stop named by its DRAM line's absence, the first finding of the board's, not the marker line's; card-uboot-hang): each closed out, equal=6, end's audit without a finding, no key in a boot from the card, and its record, closed; after the boot ROM's lines alone (no-banners, stop B4 by the SPL banner): the boot, a stop of the board, refused when taken up by name, nothing recorded and no reset; reading-1 with --card-hang, its reset refused with no reset made, STOP stop=1 with the flag's words and what follows (he takes the card out and presses the board's reset button, and a new sitting begins), the step's record flag=--card-hang, an empty digests.tsv, no end; its record, stopped at boot-1.1, reading-1's record and stop kept with no digest, preflight_after absent"
}

# ------------ 37: an image's failure in a sitting, and a board stop after
case_image_failures() {
	sit_args=(observed=observed-first.json)
	written_sitting image-failures second
	card_records "$root" anchor
	insert anchor
	sit card-in-1 0 card-in-1
	sit boot-1.1 0 boot-1.1
	insert anchor "$(derived_of anchor anchor-monitor \
		-e 's/^\(BE_MVP:13 RUN_COMPLETE domains=2 records=\)[0-9]* /\1999 /')"
	sit boot-1.2 3 boot-1.2
	grep -q '^BE_MVP_K3_SITTING: FAIL step=boot-1.2 attempt=1 class=image ' \
		"$out/image-failures.boot-1.2.txt" ||
		fail "image-failures: a monitor line changed is not an image's failure"
	# The monitor's own BE_MVP:FAIL, its records right: an image's failure.
	insert anchor "$(derived_of anchor anchor-fail \
		-e '/^BE_MVP:13 RUN_COMPLETE /i BE_MVP:FAIL stand-in: the monitor failed')"
	sit boot-1.3 3 boot-1.3
	grep -q '^BE_MVP_K3_SITTING: FAIL step=boot-1.3 attempt=1 class=image ' \
		"$out/image-failures.boot-1.3.txt" ||
		fail "image-failures: the monitor's BE_MVP:FAIL with its records right is not an image's failure"
	has "$root/boots/boot-1.3-a1/run.txt" halt=seen
	rm -- "$FAKE_K3_BOARD/card.json"
	sit card-out-1 0 card-out-1
	sit reading-1 0 reading-1
	# The sitting goes on: the next session passes; the one after it boots
	# from the NOR, a stop of the board, and only the close-out follows.
	session 2 1
	card_records "$root" k3-breach-c
	sit card-in-3 0 card-in-3
	sit boot-3.1 1 boot-3.1
	grep -q "^BE_MVP_K3_SITTING: STOP step=boot-3.1 attempt=1 stop=B4 " \
		"$out/image-failures.boot-3.1.txt" || fail "image-failures: not B4"
	wait_state fedora
	sit card-out-3 0 card-out-3
	sit reading-3 0 reading-3
	sit end 0 end
	sit_args=()
	[ "$(grep '^BE_MVP_K3_SITTING: IMAGE ' "$out/image-failures.end.txt")" = \
		"$(printf 'BE_MVP_K3_SITTING: IMAGE %s\n' \
			'anchor FAIL boots=3 passed=1 failed=2 margin=0 stopped=0 card=unread' \
			'k3-breach-g1 PENDING boots=1 passed=1 failed=0 margin=0 stopped=0 card=unread' \
			'k3-breach-c NOT-RUN boots=1 passed=0 failed=0 margin=0 stopped=1 card=unread')" ] ||
		fail "image-failures: end's lines of the images"
	equal 1 2 3
	for image in anchor k3-breach-g1 k3-breach-c; do
		read_back "$root" "$image"
	done
	make_record image-failures.record 0 "$root" second
	recorded image-failures "$root"
	grep -qx 'steps=19 pass=16 stop=1 fail=2' \
		"$out/records/${root##*/}/mvp/bundle.txt" ||
		fail "image-failures: the record's count of the steps"
	pass sitting-image-failures "the second sitting: anchor's second boot a monitor line changed, and its third the monitor's BE_MVP:FAIL with its records right, each FAIL class=image, the board seen to halt, and the next session all the same; the third session's boot from the NOR, STOP stop=B4, then its close-out alone; end's lines anchor FAIL, k3-breach-g1 PASS, k3-breach-c NOT-RUN, each with its boots; the record, closed, of 19 steps, two failed and one stopped"
}

# ------------- 38: a boundary refusal in a scenario's image ends the sitting
case_boundary_stop() {
	sit_args=(observed=observed-first.json)
	written_sitting boundary-stop second
	card_records "$root" anchor
	insert anchor "$(derived_of anchor anchor-cbie \
		-e 's/^\(Domain commit hart1: menvcfg=\)0x80000000000000c0/\10x80000000000000f0/')"
	sit card-in-1 0 card-in-1
	sit boot-1.1 1 boot-1.1
	grep -q '^BE_MVP_K3_SITTING: STOP step=boot-1.1 attempt=1 stop=B6 .*CBIE' \
		"$out/boundary-stop.boot-1.1.txt" ||
		fail "boundary-stop: a record's CBIE set in anchor is not a stop of the sitting"
	sit boot-1.2 5 boot-1.2
	grep -q 'the board stopped at boot-1.1' "$out/boundary-stop.boot-1.2.txt" ||
		fail "boundary-stop: a boot after the stop was not refused"
	rm -- "$FAKE_K3_BOARD/card.json"
	sit card-out-1 0 card-out-1
	sit reading-1 0 reading-1
	sit end 0 end
	sit_args=()
	[ "$(grep '^BE_MVP_K3_SITTING: IMAGE ' "$out/boundary-stop.end.txt")" = \
		"$(printf 'BE_MVP_K3_SITTING: IMAGE %s\n' \
			'anchor NOT-RUN boots=1 passed=0 failed=0 margin=0 stopped=1 card=unread' \
			'k3-breach-g1 NOT-RUN boots=0 passed=0 failed=0 margin=0 stopped=0 card=none' \
			'k3-breach-c NOT-RUN boots=0 passed=0 failed=0 margin=0 stopped=0 card=none')" ] ||
		fail "boundary-stop: end's lines of the images"
	pass sitting-boundary-stop "the second sitting: anchor's first boot with hart 1's record CBIE set, STOP stop=B6, the next boot refused, the close-out alone; end's lines, each image NOT-RUN"
}

# ---------------- 39: two cards in one sitting, in turn, by their records
case_two_cards() {
	local bundle
	sit_args=(observed=observed-first.json)
	written_sitting two-cards second
	card_records "$root" anchor
	card_records "$root" k3-breach-g1 8192
	session_on 1 3
	session_on 2 1
	# The first card, anchor's, rewritten to the third session's image,
	# then to another image: the card holds another image than the
	# session's, and card-in-3 is refused; rewritten to it again, it goes
	# in. Each record a second after the one before it.
	rewrite_record "$root" k3-breach-c anchor
	sleep 1
	rewrite_record "$root" two-guests k3-breach-c
	sit card-in-3-held 5 card-in-3
	grep -qF 'the card of 4096 bytes holds two-guests since rewrite-two-guests-1.txt, not k3-breach-c' \
		"$out/two-cards.card-in-3-held.txt" ||
		fail "two-cards: a card that holds another image than the session's was not refused"
	sleep 1
	rewrite_record "$root" k3-breach-c two-guests
	session_on 3 1
	sit end 0 end
	sit_args=()
	if ! grep -q "^cited rewrite-k3-breach-c-2\.txt sha256=" \
		"$root/sitting/steps/${index[second:card-in-3]}-card-in-3-a1.txt" ||
		! grep -q "^cited card\.json sha256=" \
			"$root/sitting/steps/${index[second:card-in-2]}-card-in-2-a1.txt"; then
		fail "two-cards: card-in's cited records"
	fi
	# The sessions' cards after them: anchor's by the rewrite that followed
	# its session, the others' by a whole read each, which names the
	# record that card-in admitted: k3-breach-c's, its rewrite.
	whole_read "$root" k3-breach-g1 8192
	whole_read "$root" k3-breach-c
	make_record two-cards.record 0 "$root" second
	recorded two-cards "$root"
	bundle=$out/records/${root##*/}/mvp/bundle.txt
	has "$bundle" 'readback=1 image=anchor record=rewrite-k3-breach-c-1.txt verdict=same' \
		'readback=2 image=k3-breach-g1 record=readback-k3-breach-g1-9.txt verdict=same' \
		'readback=3 image=k3-breach-c record=readback-k3-breach-c-9.txt verdict=same'
	grep -q '^write_record=rewrite-k3-breach-c-2\.txt ' "$root/card/readback-k3-breach-c-9.txt" ||
		fail "two-cards: k3-breach-c's read-back does not name its rewrite"
	pass sitting-two-cards "the second sitting on two cards, of 4096 and 8192 bytes, each known by its records: anchor on the first, k3-breach-g1 on the second, then the first rewritten to k3-breach-c; rewritten on to another image, card-in-3 refused (the card holds two-guests), then rewritten back and its session run; card-in's citations, the rewrite record and card.json of each card's size; the record, anchor's session closed by the rewrite after it, the others' by a whole read each"
}

# -------------- 44: a card found different, whichever image goes in next
# The second sitting's anchor session, its card read back after it with
# one region that differs (the read-back's second region= line); then the
# other card, k3-breach-g1's, goes in: card-in-2 is stop B3, by the
# read-back's name, before the card goes in, and not taken up again; end
# once the card is out.
case_card_differs() {
	sit_args=(observed=observed-first.json)
	written_sitting card-differs second
	session 1 3
	read_back "$root" anchor 'FAIL first_difference=0x10 region=fit'
	printf 'region=mbr equal\nregion=fit differ first=0x10\n' \
		>>"$root/card/readback-anchor-2.txt"
	card_records "$root" k3-breach-g1 8192
	insert k3-breach-g1
	sit card-in-2 1 card-in-2
	grep -qF 'STOP step=card-in-2 attempt=1 stop=B3 card/readback-anchor-2.txt: region=fit differ first=0x10: a card that differs from its image' \
		"$out/card-differs.card-in-2.txt" && [ "$(tail -n 1 "$root/card-slot.txt" | cut -d' ' -f1)" = card=out ] ||
		fail "card-differs: a read-back that found a region different is not B3 at the next card-in, the card recorded out"
	sit card-in-2-again 5 card-in-2 K3_SITTING_RESUME=card-in-2
	grep -qF 'card-in-2 stopped the board' "$out/card-differs.card-in-2-again.txt" ||
		fail "card-differs: the stop of the board taken up again"
	rm -- "$FAKE_K3_BOARD/card.json"
	sit end 0 end
	sit_args=()
	[ "$(grep '^BE_MVP_K3_SITTING: IMAGE ' "$out/card-differs.end.txt")" = \
		"$(printf 'BE_MVP_K3_SITTING: IMAGE %s\n' \
			'anchor NOT-RUN boots=3 passed=3 failed=0 margin=0 stopped=0 card=different' \
			'k3-breach-g1 NOT-RUN boots=0 passed=0 failed=0 margin=0 stopped=0 card=none' \
			'k3-breach-c NOT-RUN boots=0 passed=0 failed=0 margin=0 stopped=0 card=none')" ] ||
		fail "card-differs: end's lines of the images"
	pass sitting-card-differs "the second sitting: anchor's session, its card read back after it with its second region different; the other card's card-in-2, STOP stop=B3 by that read-back's name before the card goes in, not taken up again; end, the card out, its lines anchor NOT-RUN card=different, its three boots passed, and the others NOT-RUN card=none"
}

# ------------------------------------- 45: an early end, on his word
# The second sitting ended after its first session, on his word for an
# early end (K3_WORD=human-authorized:end-early, with K3_HUMAN_SAID): end
# refused within the session (the card in), and after it without the word
# (the refusal naming it); the word refused with status and with the next
# card-in, and his word's time from before reading-1 ended; then the
# early end, its first attempt stopped by the tools and taken up by its
# name with the word: end's record early=card-in-2 beside the images'
# lines, the board back in its own Linux, status (anchor PASS,
# the two images that did not run NOT-RUN), the next card-in refused (the
# sitting closed), the record closed early=card-in-2 and checked by its
# manifest, and tools/k3-frame.py's reading of the round (k3-gate-same's
# results_of()) anchor's pass and the two NOT-RUN. Then the word refused
# in a first sitting whose one session has run, and in one that stopped
# at its boot, whose close-out's end passes without it.
case_early_end() {
	local word=K3_WORD=human-authorized:end-early said record silent
	sit_args=(observed=observed-first.json)
	written_sitting early-end second
	card_records "$root" anchor
	insert anchor
	sit card-in-1 0 card-in-1
	sit boot-1.1 0 boot-1.1
	sit end-within 5 end "$word" "K3_HUMAN_SAID=$(date -u +%Y-%m-%dT%H:%M:%SZ)"
	grep -qF 'REFUSED end: boot-1.2 has not passed: an early end (K3_WORD=human-authorized:end-early) comes between two sessions, before a card-in, never within a session' \
		"$out/early-end.end-within.txt" || fail "early-end: the word within a session was not refused"
	sit boot-1.2 0 boot-1.2
	sit boot-1.3 0 boot-1.3
	rm -- "$FAKE_K3_BOARD/card.json"
	sit card-out-1 0 card-out-1
	sit reading-1 0 reading-1
	sit end-plain 5 end
	grep -qF 'REFUSED end: card-in-2 has not passed; an early end, before it, needs K3_WORD=human-authorized:end-early and K3_HUMAN_SAID' \
		"$out/early-end.end-plain.txt" || fail "early-end: end without the word, its refusal naming it"
	sit status-word 5 status "$word"
	sit card-in-2-word 5 card-in-2 "$word" "K3_HUMAN_SAID=$(date -u +%Y-%m-%dT%H:%M:%SZ)"
	if ! grep -qF "REFUSED status: K3_WORD=human-authorized:end-early is end's alone" "$out/early-end.status-word.txt" ||
		! grep -qF "REFUSED card-in-2: K3_WORD=human-authorized:end-early is end's alone" "$out/early-end.card-in-2-word.txt"; then
		fail "early-end: the word with another step was not refused"
	fi
	# His word's time from before reading-1 ended: refused.
	sit end-before 5 end "$word" K3_HUMAN_SAID=2026-01-01T00:00:00Z
	grep -qF 'REFUSED end: K3_HUMAN_SAID=2026-01-01T00:00:00Z is before reading-1 ended' \
		"$out/early-end.end-before.txt" || fail "early-end: his word's time from before reading-1 ended"
	# The early end: its first attempt stopped after Fedora came up (a
	# card reader's tool that prints no removal command, a fault of the
	# tools), then taken up by its name with the word again.
	silent=$(beside early-end silent)
	said=$(date -u +%Y-%m-%dT%H:%M:%SZ)
	sit end 1 end "$word" "K3_HUMAN_SAID=$said" "K3_CARD_DEVICE=$reader" "tool=$silent"
	grep -qF 'STOP step=end attempt=1 stop=tool k3-card-device.py printed no removal command' \
		"$out/early-end.end.txt" || fail "early-end: the early end's stop of the tools"
	has "$root/sitting/steps/${index[second:end]}-end-a1.txt" "early=card-in-2 said=$said"
	said=$(date -u +%Y-%m-%dT%H:%M:%SZ)
	sit end-again 0 end K3_SITTING_RESUME=end "$word" "K3_HUMAN_SAID=$said"
	has "$root/sitting/steps/${index[second:end]}-end-a2.txt" "word=human-authorized:end-early" \
		"said=$said" "early=card-in-2 said=$said" \
		'image k3-breach-g1 NOT-RUN boots=0 passed=0 failed=0 margin=0 stopped=0 card=none'
	has "$root/env/fedora.txt" fedora=up fedora=up-before
	grep -qF 'NOTE an early end, before card-in-2, on his word of' "$out/early-end.end-again.txt" ||
		fail "early-end: end's note of the early end"
	read_back "$root" anchor
	sit status 0 status
	has "$out/early-end.status.txt" "step ${index[second:end]} end passed" \
		'image anchor PASS boots=3 passed=3 failed=0 margin=0 stopped=0 card=equal' \
		'image k3-breach-g1 NOT-RUN boots=0 passed=0 failed=0 margin=0 stopped=0 card=none' \
		'image k3-breach-c NOT-RUN boots=0 passed=0 failed=0 margin=0 stopped=0 card=none'
	sit card-in-2-after 5 card-in-2
	grep -qF 'REFUSED card-in-2: the sitting is closed: end has passed' "$out/early-end.card-in-2-after.txt" ||
		fail "early-end: the next card-in after the early end"
	make_record early-end.record 0 "$root" second
	recorded early-end "$root"
	record=$out/records/${root##*/}
	has "$record/mvp/bundle.txt" 'result=closed early=card-in-2' \
		'image=anchor result=PASS boots=3/3 spares=0' \
		'image=k3-breach-g1 result=NOT-RUN boots=0/1 spares=0' \
		'image=k3-breach-c result=NOT-RUN boots=0/1 spares=0'
	"$python" -I -B - "$tools/k3-frame.py" "$record" <<'EOF' || fail "early-end: k3-gate-same's reading of the record"
import importlib.util, pathlib, sys
spec = importlib.util.spec_from_file_location("frame", sys.argv[1])
frame = importlib.util.module_from_spec(spec)
spec.loader.exec_module(frame)
found, counts, rows = frame.results_of(pathlib.Path(sys.argv[2]))
sys.exit(not (rows == [] and found == {"anchor": "PASS", "k3-breach-g1": "NOT-RUN",
                                       "k3-breach-c": "NOT-RUN"}))
EOF
	sit_args=()
	# The word where every session has run, and after a stop.
	written_sitting early-late first
	session 1 3
	sit end-word 5 end "$word" "K3_HUMAN_SAID=$(date -u +%Y-%m-%dT%H:%M:%SZ)"
	grep -qF 'REFUSED end: K3_WORD=human-authorized:end-early is for an end before the plan'"'"'s last session; every session has run' \
		"$out/early-late.end-word.txt" || fail "early-end: the word where every session has run"
	sit end 0 end
	written_sitting early-stop first
	card_records "$root" two-guests-off
	sit card-in-1 0 card-in-1
	sit boot-1.1 1 boot-1.1
	wait_state fedora
	sit card-out-1 0 card-out-1
	sit reading-1 0 reading-1
	sit end-word 5 end "$word" "K3_HUMAN_SAID=$(date -u +%Y-%m-%dT%H:%M:%SZ)"
	grep -qF 'REFUSED end: K3_WORD=human-authorized:end-early is not for a sitting that stopped' \
		"$out/early-stop.end-word.txt" || fail "early-end: the word after a stop"
	sit end 0 end
	pass sitting-early-end "the second sitting ended after its first session on his word (end-early): end refused within the session and, after it, without the word, naming it; the word refused with status and with card-in-2, and its time from before reading-1 ended; the early end, its first attempt stopped by the tools (no removal command) and taken up by name with the word: early=card-in-2 beside the images' lines in end's record, Fedora up, status anchor PASS and the two images that did not run NOT-RUN, the next card-in refused, the record closed early=card-in-2 and checked by its manifest, and k3-gate-same's reading of it; the word refused where every session has run and after a stop, whose close-out's end passes without it"
}

# ------------------ 36: a boot whose form ended before its verdict
# A board whose U-Boot prints a DRAM line of more than the size that
# U-Boot's print_size() prints: reading-0 records it, and the form, given
# it as the sitting's --memory, exits 2 before any verdict and writes no
# result.json; the boot stops (stop=tool), its run.txt check_status=2 and
# stops=none. Then card-out-1, the read-back, and the record of the
# sitting stopped there: the boot judged again, exit 2 both times, and no
# result.json either time.
case_form_exit() {
	local record
	written_sitting form-exit first '{"dram": "16 GiB (effective 4 GiB)"}'
	record=$out/records/${root##*/}
	has "$root/readings/reading-0.txt" 'memory=16 GiB (effective 4 GiB)'
	card_records "$root" two-guests-off
	insert two-guests-off
	sit card-in-1 0 card-in-1
	sit boot-1.1 1 boot-1.1
	grep -qx 'BE_MVP_K3_SITTING: STOP step=boot-1.1 attempt=1 stop=tool the form cannot judge its inputs' \
		"$out/form-exit.boot-1.1.txt" || fail "form-exit: $(tail -n 1 "$out/form-exit.boot-1.1.txt")"
	has "$root/boots/boot-1.1-a1/run.txt" check_status=2 stops=none verdict=STOP
	grep -q "^usage: check-capture.py " "$root/boots/boot-1.1-a1/check.txt" &&
		[ ! -e "$root/boots/boot-1.1-a1/result.json" ] ||
		fail "form-exit: the form did not end at its arguments, or wrote a result.json"
	rm -- "$FAKE_K3_BOARD/card.json"
	sit card-out-1 0 card-out-1
	read_back "$root" two-guests-off
	make_record form-exit.record 0 "$root" first
	recorded form-exit "$root"
	grep -qx 'ok   boot-1.1-a1 two-guests-off: recorded STOP, judged again: exit 2, the same output, result.json, and log.json' \
		"$out/form-exit.record.txt" &&
		grep -q '^boot=boot-1.1-a1 image=two-guests-off outcome=end check=2 stops=none usb=clean verdict=STOP judged=again ' "$record/mvp/bundle.txt" &&
		[ -z "$(find "$record" -name result.json -path '*boot-1.1-a1*')" ] ||
		fail "form-exit: the record does not judge the boot again with exit 2 and no result.json"
	has "$record/mvp/bundle.txt" 'result=stopped step=boot-1.1' stops=tool
	pass sitting-form-exit "a DRAM line that print_size() does not print, recorded by reading-0: the form given it as --memory exits 2 before a verdict, no result.json; the boot STOP stop=tool, check_status=2, stops=none; card-out-1 and the read-back; the record, stopped at boot-1.1: the boot judged again, exit 2 and no result.json both times"
}

# ----------------------------- 40: a shell image's session, a card in
# card_session_slot FILE SHA256: the card recorded in K3_RUN_ROOT's ledger,
# anchor-shell's session 1, the line naming FILE by its path and SHA256,
# as the driver's card-in-S writes it.
card_session_slot() {
	printf 'card=in session=1 image=anchor-shell step=card-in-1 said=%s recorded=%s log_offset=0 session_file=%s session_sha256=%s\n' \
		"$now" "$now" "$1" "$2" >>"$K3_RUN_ROOT/card-slot.txt"
}

# insert_typed [CAPTURE]: anchor-shell's card in the fake's slot: its
# written capture, or CAPTURE, played up to its monitor's first line, and
# then as a running MVP whose lines wait for the session's keys.
insert_typed() {
	printf '{"image": "anchor-shell", "capture": "%s", "session": {"expect": "%s", "nonce": "%s"}}\n' \
		"${1:-$stand/written/anchor-shell/serial.log}" "$typed_expect" \
		"$typed_nonce" >"$FAKE_K3_BOARD/card.json"
}

# typed_count FILE: the keys of a typed.txt.
typed_count() {
	grep -c ' key=0x' -- "$1" 2>/dev/null || true
}

case_typed_console() {
	local sha other dir=$out/typed-console keys name
	console_sitting typed-console out
	sha=$(sha "$typed_session")
	other=${stand_sessions[te-poc-shell]}
	card_session_slot "$typed_session" "$sha"
	halted
	insert_typed
	expect typed-console.reset 0 "$console" reset
	# Refused, nothing typed: without his authorization; a session file
	# that the card's line does not name; its line naming another SHA-256
	# or no session file; and every other typing command.
	expect typed-console.unauthorized 5 env -u K3_GUEST_TYPING "$console" \
		guest-type "$typed_session" 0123456789abcdef "$dir-unauthorized"
	grep -qF 'REFUSED guest-type: typing into the MVP needs K3_GUEST_TYPING=human-authorized' \
		"$out/typed-console.unauthorized.txt" || fail "typed-console: without K3_GUEST_TYPING"
	expect typed-console.other 5 env K3_GUEST_TYPING=human-authorized \
		"$console" guest-type "$other" 0123456789abcdef "$dir-other"
	grep -qF "and its ledger's last line names the session file $typed_session, not $other; nothing was typed" \
		"$out/typed-console.other.txt" || fail "typed-console: another session file"
	card_session_slot "$typed_session" "$(printf '%064d' 0)"
	expect typed-console.digest 5 env K3_GUEST_TYPING=human-authorized \
		"$console" guest-type "$typed_session" 0123456789abcdef "$dir-digest"
	grep -qF "$typed_session's SHA-256 $sha is not the one that its ledger's last line names" \
		"$out/typed-console.digest.txt" || fail "typed-console: another SHA-256"
	card_slot in
	expect typed-console.unnamed 5 env K3_GUEST_TYPING=human-authorized \
		"$console" guest-type "$typed_session" 0123456789abcdef "$dir-unnamed"
	grep -qF "its ledger's last line names no shell image's session file" \
		"$out/typed-console.unnamed.txt" || fail "typed-console: a card's line with no session file"
	card_session_slot "$typed_session" "$sha"
	expect typed-console.probe-type 5 env K3_GUEST_TYPING=human-authorized \
		"$console" probe-type "$dir-probe"
	expect typed-console.type 5 env K3_NOR_READ=human-authorized "$console" type 'sf probe'
	expect typed-console.diag 5 env K3_DIAGNOSTICS=human-authorized "$console" diag version
	expect typed-console.stop-autoboot 5 "$console" stop-autoboot
	for name in probe-type type diag stop-autoboot; do
		grep -qF "REFUSED $name: a card is recorded in (planning/mvp-m11-board-addendum.md, B-4); nothing was typed" \
			"$out/typed-console.$name.txt" || fail "typed-console: $name was not refused"
	done
	[ "$(sends)" = 0 ] || fail "typed-console: a key before the session was admitted"
	# Admitted: the card's line names it by path and SHA-256, and the boot
	# from the card runs its monitor; each key recorded, into the monitor.
	expect typed-console.typed 0 env K3_GUEST_TYPING=human-authorized \
		K3_GUEST_READY_SECONDS=30 "$console" guest-type "$typed_session" \
		0123456789abcdef "$dir-typed"
	grep -q '^BE_MVP_K3_CONSOLE: PASS guest-type steps=[0-9]* keys=[1-9][0-9]*$' \
		"$out/typed-console.typed.txt" || fail "typed-console: the session was not typed"
	keys=$(typed_count "$dir-typed/typed.txt")
	[ "$(lines '"card_session": true' "$FAKE_UBOOT/received.log")" = "$keys" ] &&
		[ "$(lines '"card": true' "$FAKE_UBOOT/received.log")" = 0 ] &&
		[ "$(lines '"mvp": true' "$FAKE_UBOOT/received.log")" = "$keys" ] ||
		fail "typed-console: the keys that reached the board are not the session's $keys, each into the running monitor"
	grep -q "	guest-card	admitted card=in session=1 image=anchor-shell .* session_sha256=$sha$" \
		"$K3_RUN_ROOT/keys.log" &&
		grep -q '	medium	medium=card rom_lines=[0-9]*$' "$K3_RUN_ROOT/keys.log" &&
		[ -s "$dir-typed/nonce.txt" ] && [ -s "$dir-typed/session.txt" ] ||
		fail "typed-console: the admission, the boot's medium, or the session's records"
	# Nothing before `Starting kernel ...`: a boot from the card that stops
	# in U-Boot; stop 13 and no key.
	wait_state halted
	# shellcheck disable=SC2016 # sed's last line, $
	insert anchor-shell "$(derived_of anchor-shell typed-cut -e '/^Starting kernel \.\.\./,$d')"
	expect typed-console.reset-2 0 "$console" reset
	keys=$(sends)
	expect typed-console.no-kernel 1 env K3_GUEST_TYPING=human-authorized \
		K3_GUEST_READY_SECONDS=1 "$console" guest-type "$typed_session" \
		0123456789abcdef "$dir-no-kernel"
	grep -qF 'STOP stop=13 ready-boot: no boot line within 1 s' \
		"$out/typed-console.no-kernel.txt" && [ "$(sends)" = "$keys" ] ||
		fail "typed-console: typing before Starting kernel"
	# A banner at a key (banner_key): after the fifth key of the echo's
	# piece of 22 (the session's seventh), the boot ROM's first line: stop
	# 10 before the key after the next, and nothing more; the same line
	# after the first step's lines, by the wait's and the gate's pattern.
	printf '{"banner_after_key": [7, "rom"]}\n' >"$FAKE_UBOOT/faults.json"
	insert_typed
	sleep "$K3_CARD_QUIET_SECONDS"
	expect typed-console.reset-rom 0 "$console" reset --hang
	banner_key typed-console.rom-key "$dir-rom-key"
	printf '{"banner_after_step": [1, "rom"]}\n' >"$FAKE_UBOOT/faults.json"
	insert_typed
	expect typed-console.reset-rom-step 0 "$console" reset --hang
	expect typed-console.rom-step 1 env K3_GUEST_TYPING=human-authorized \
		K3_GUEST_READY_SECONDS=30 "$console" guest-type "$typed_session" \
		0123456789abcdef "$dir-rom-step"
	if ! grep -qF "STOP stop=10 a banner during a guest-typing session (S3-C's stop (b)), waiting at step=" \
		"$out/typed-console.rom-step.txt" ||
		grep -q ' step=\([3-9]\|[1-9][0-9]\) ' "$dir-rom-step/typed.txt"; then
		fail "typed-console: the boot ROM's line after a step did not stop the session"
	fi
	# A banner during the session: stop 10, and nothing more is typed.
	printf '{"banner_after_step": 1}\n' >"$FAKE_UBOOT/faults.json"
	insert_typed
	expect typed-console.reset-3 0 "$console" reset --hang
	expect typed-console.banner 1 env K3_GUEST_TYPING=human-authorized \
		K3_GUEST_READY_SECONDS=30 "$console" guest-type "$typed_session" \
		0123456789abcdef "$dir-banner"
	rm -- "$FAKE_UBOOT/faults.json"
	grep -qF 'STOP stop=10 a banner during a guest-typing session' \
		"$out/typed-console.banner.txt" ||
		fail "typed-console: a banner did not stop the session"
	if grep -q ' step=\([2-9]\|[1-9][0-9]\) ' "$dir-banner/typed.txt"; then
		fail "typed-console: a key went after the banner"
	fi
	# The SPL's banner at the seventh key, on a board of its own (a banner
	# that the console's audit holds unexplained, so its board's last).
	console_sitting typed-console-spl out
	card_session_slot "$typed_session" "$sha"
	halted
	printf '{"banner_after_key": [7, "spl"]}\n' >"$FAKE_UBOOT/faults.json"
	insert_typed
	expect typed-console-spl.reset 0 "$console" reset
	banner_key typed-console-spl.key "$dir-spl-key"
	rm -- "$FAKE_UBOOT/faults.json"
	pass sitting-typed-console "a card recorded in for anchor-shell's session, its line naming the session file by path and SHA-256: guest-type refused (exit 5, no key) without K3_GUEST_TYPING, for another session file, for a line naming another SHA-256 or none; probe-type, type, diag, and stop-autoboot refused; admitted, the session typed into the running monitor of the boot from the card, every key recorded, its admission and the boot's medium in the keystroke log; a boot from the card that stops before Starting kernel: stop 13, no key; a banner after a step: stop 10, no key after it; the boot ROM's first line, and on a board of its own the SPL's banner, after the fifth key of a piece of 22: stop 10 before the key after the next, no further key; the ROM's line after a step: stop 10 at the wait, no key after it"
}

# banner_key NAME OUT: guest-type of anchor-shell's session into OUT, the
# keys 0.1 s apart, where the fake prints a banner at once after the
# session's seventh key (the fifth of the echo's piece): stop 10 before a
# key of that piece, seven keys typed or one more, and no more reached the
# board.
banner_key() {
	local keys before
	before=$(lines '"mvp": true' "$FAKE_UBOOT/received.log")
	expect "$1" 1 env K3_GUEST_TYPING=human-authorized \
		K3_GUEST_READY_SECONDS=30 K3_GUEST_KEY_DELAY=0.1 "$console" \
		guest-type "$typed_session" 0123456789abcdef "$2"
	keys=$(typed_count "$2/typed.txt")
	grep -qF "STOP stop=10 a banner during a guest-typing session (S3-C's stop (b)), before a key of guest-line 1; nothing more is typed" \
		"$out/$1.txt" && [ "$keys" -ge 7 ] && [ "$keys" -le 8 ] &&
		[ "$(($(lines '"mvp": true' "$FAKE_UBOOT/received.log") - before))" = "$keys" ] ||
		fail "$1: not stop 10 within a key of the banner ($keys keys typed)"
}

# ------------- 41: a shell image's sessions in a sitting, typed by the driver
# typed_boot ROOT BOOT: BOOT's run.txt names the plan's session file, and
# its typed keys and nonce by their SHA-256.
typed_boot() {
	local run=$1/boots/$2/run.txt
	has "$run" "session_file=$typed_session sha256=$(sha "$typed_session")" \
		"typed=typed.txt sha256=$(sha "$1/boots/$2/typed.txt")" \
		"nonce=nonce.txt sha256=$(sha "$1/boots/$2/nonce.txt")"
}

case_typed_sitting() {
	local judge file
	sit_args=(observed=observed-first.json)
	written_sitting typed-sitting typed
	card_records "$root" anchor-shell
	insert_typed
	sit card-in-1 0 card-in-1
	grep -q " session_file=$typed_session session_sha256=$(sha "$typed_session")$" \
		"$root/card-slot.txt" || fail "typed-sitting: card-in-1's line names no session file"
	sit boot-1.1 0 boot-1.1 K3_GUEST_READY_SECONDS=30 K3_WAIT_SECONDS=120
	typed_boot "$root" boot-1.1-a1
	grep -q '^typist=session typist_status=0 BE_MVP_K3_CONSOLE: PASS guest-type ' \
		"$root/boots/boot-1.1-a1/run.txt" ||
		fail "typed-sitting: the first boot's typist did not pass"
	has "$root/boots/boot-1.1-a1/run.txt" verdict=PASS stops=none
	# The second: the monitor's count of the bytes delivered to G0 one
	# more than the keys typed while it had the focus: the form refuses
	# the typed capture, an image's failure.
	mkdir -p -- "$out/captures"
	"$python" -I -B -c 'import re, sys
text = open(sys.argv[1], encoding="latin-1").read()
more = re.sub(r"(?m)^(BE_MVP:18 INPUT read=[0-9]+ g0=)([0-9]+):", lambda found:
              f"{found.group(1)}{int(found.group(2)) + 1}:", text, count=1)
assert more != text
open(sys.argv[2], "w", encoding="latin-1").write(more)' \
		"$stand/written/anchor-shell/serial.log" "$out/captures/typed-more.log"
	insert_typed "$out/captures/typed-more.log"
	sit boot-1.2 3 boot-1.2 K3_GUEST_READY_SECONDS=30 K3_WAIT_SECONDS=120
	grep -q '^BE_MVP_K3_SITTING: FAIL step=boot-1.2 attempt=1 class=image .*the keys typed while g0 had the focus are ' \
		"$out/typed-sitting.boot-1.2.txt" ||
		fail "typed-sitting: a typed capture that does not reconcile is not the form's image failure"
	grep -q '^typist=session typist_status=0 ' "$root/boots/boot-1.2-a1/run.txt" ||
		fail "typed-sitting: the second boot's typist did not pass"
	has "$root/boots/boot-1.2-a1/run.txt" halt=seen check_status=1
	typed_boot "$root" boot-1.2-a1
	rm -- "$FAKE_K3_BOARD/card.json"
	sit card-out-1 0 card-out-1
	sit reading-1 0 reading-1
	# restart's session: its judge's first verdict a margin, one slow
	# restart measured twice, in the judge's form; then passes; the spare
	# boot-2.4 in its place, and boot-2.5 passed over.
	judge=$(beside typed-sitting-judge judge-restart)
	card_records "$root" restart
	insert restart
	sit card-in-2 0 card-in-2
	sit boot-2.1 3 boot-2.1 "tool=$judge"
	grep -qx 'BE_MVP_K3_SITTING: FAIL step=boot-2.1 attempt=1 class=margin BE_MVP_RESTART: MARGIN findings=2 witness=capture margin=2' \
		"$out/typed-sitting.boot-2.1.txt" || fail "typed-sitting: restart's margin, one restart measured twice"
	sit boot-2.2 0 boot-2.2 "tool=$judge"
	sit boot-2.3 0 boot-2.3 "tool=$judge"
	sit boot-2.4 0 boot-2.4 "tool=$judge"
	sit boot-2.5 5 boot-2.5 "tool=$judge"
	grep -qF 'boot-2.5 is a spare boot, and 3 boots have passed: the image has passed' \
		"$out/typed-sitting.boot-2.5.txt" || fail "typed-sitting: boot-2.5 was not passed over"
	rm -- "$FAKE_K3_BOARD/card.json"
	sit card-out-2 0 card-out-2
	sit reading-2 0 reading-2
	card_tool_end typed-sitting
	sit end 0 end "K3_CARD_DEVICE=$reader" "${end_args[@]}"
	sit_args=()
	[ "$(grep '^BE_MVP_K3_SITTING: IMAGE ' "$out/typed-sitting.end.txt")" = \
		"$(printf 'BE_MVP_K3_SITTING: IMAGE %s\n' \
			'anchor-shell FAIL boots=2 passed=1 failed=1 margin=0 stopped=0 card=unread' \
			'restart PENDING boots=4 passed=3 failed=0 margin=1 stopped=0 card=unread')" ] ||
		fail "typed-sitting: end's lines of the images"
	equal 1 2
	for image in anchor-shell restart; do
		read_back "$root" "$image"
	done
	make_record typed-sitting.record 0 "$root" typed
	recorded typed-sitting "$root"
	for file in typist.txt typed.txt nonce.txt session.txt steps.txt; do
		[ -f "$out/records/${root##*/}/boot-1.1-a1/$file" ] ||
			fail "typed-sitting: the record keeps no $file of the typed boot"
	done
	pass sitting-typed-sitting "a sitting of anchor-shell and restart: card-in-1's line names the session file by path and SHA-256; boot-1.1 typed by the driver's typist, run.txt naming the session file, the keys, and the nonce, PASS; boot-1.2's BE_MVP:18 one byte more to G0 than the keys typed, the typist passing and the form's finding an image's failure; restart's judge a margin at boot-2.1, then passes, the spare boot-2.4 run in its place and boot-2.5 passed over; end's lines anchor-shell FAIL and restart PASS; the record keeps each typed boot's typist, keys, nonce, session, and steps, and judges each boot again with them"
}

# ---------- 42: a typist's stop, and a typed run that never ends, closed out
case_typed_timeout() {
	local pid order
	sit_args=(observed=observed-first.json)
	written_sitting typed-timeout typed
	card_records "$root" anchor-shell
	# The guest's echo of the session's last line garbled: the typist's
	# stop 6 recorded, and the form, judging what was typed, refuses the
	# guest's lines: an image's failure, and the sitting goes on.
	printf '{"garble_echo": 14}\n' >"$FAKE_UBOOT/faults.json"
	insert_typed
	sit card-in-1 0 card-in-1
	sit boot-1.1 3 boot-1.1 K3_GUEST_READY_SECONDS=30 K3_WAIT_SECONDS=120
	rm -- "$FAKE_UBOOT/faults.json"
	has "$root/boots/boot-1.1-a1/run.txt" halt=seen check_status=1 verdict=FAIL
	grep -q '^typist=session typist_status=1 .*STOP stop=6 step=14: the echo ' \
		"$root/boots/boot-1.1-a1/run.txt" ||
		fail "typed-timeout: the typist's stop 6 is not recorded"
	grep -q '^BE_MVP_K3_SITTING: FAIL step=boot-1.1 attempt=1 class=image ' \
		"$out/typed-timeout.boot-1.1.txt" ||
		fail "typed-timeout: the garbled echo is not the form's image failure"
	typed_boot "$root" boot-1.1-a1
	# The monitor never arms its input, and the run never ends: the typist,
	# waiting 60 s for the arming line, is stopped first (TERM to its
	# group), seen to have ended, and recorded (typist=stopped), before the
	# boot is judged; then the boot: a run that never ends whose VS-domain
	# harts printed nothing, which the boundary's judgement refuses beside
	# the records' absence, a stop of the board that its first such finding
	# names, not the absence passed over; and the close-out alone.
	printf '{"unarmed": true}\n' >"$FAKE_UBOOT/faults.json"
	insert_typed
	sit boot-1.2 1 boot-1.2 K3_WAIT_SECONDS=3 K3_GUEST_READY_SECONDS=60
	rm -- "$FAKE_UBOOT/faults.json"
	grep -qx 'BE_MVP_K3_SITTING: STOP step=boot-1.2 attempt=1 stop=B6 a run that never ends: no end line within 3 s; hart 1 (confined): the capture has no BE_MVP:09 HART_READY for it' \
		"$out/typed-timeout.boot-1.2.txt" ||
		fail "typed-timeout: a run that never ends is not judged after the typist's stop, or its stop is not named by the first finding that made it one"
	order=$(grep -o '^typist=\|^outcome=\|^tool form ' \
		"$root/sitting/steps/"*"-boot-1.2-a1.txt" | tr '\n' '|')
	[ "$order" = 'typist=|tool form |outcome=|' ] ||
		fail "typed-timeout: the typist was not recorded before the boot's judgement ($order)"
	has "$root/boots/boot-1.2-a1/run.txt" 'typist=stopped typist_status=-15' \
		outcome=timeout halt=not-seen verdict=STOP
	pid=$(cat -- "$root/guest-typing.pid" 2>/dev/null || true)
	if [ -n "$pid" ] && [ -e "/proc/$pid" ] &&
		[ "$(cut -d' ' -f3 "/proc/$pid/stat" 2>/dev/null)" != Z ]; then
		fail "typed-timeout: the typist runs on"
	fi
	# The close-out: the card out, reading-1 (its reset by the hang
	# reason), and end.
	rm -- "$FAKE_K3_BOARD/card.json"
	sit card-out-1 0 card-out-1
	sit reading-1 0 reading-1
	[ "$(tail -n 1 "$root/resets.tsv" | cut -f5)" = hang ] ||
		fail "typed-timeout: reading-1's reset is not the hang reason's"
	equal 1
	sit end 0 end
	sit_args=()
	[ "$(grep '^BE_MVP_K3_SITTING: IMAGE ' "$out/typed-timeout.end.txt")" = \
		"$(printf 'BE_MVP_K3_SITTING: IMAGE %s\n' \
			'anchor-shell FAIL boots=2 passed=0 failed=1 margin=0 stopped=1 card=unread' \
			'restart NOT-RUN boots=0 passed=0 failed=0 margin=0 stopped=0 card=none')" ] ||
		fail "typed-timeout: end's lines of the images"
	pass sitting-typed-timeout "the echo of a typed session's last line garbled: the typist's stop 6 recorded, the form's finding an image's failure, and the sitting goes on; then a typed session whose monitor never arms its input: the run never ends, the typist stopped first (TERM to its group), seen to have ended, and recorded (typist=stopped) before the boot is judged, then STOP stop=B6 by the boundary's judgement of harts that printed nothing, its text that first finding, not the records' absence passed over; the close-out, reading-1's reset by the hang reason, and end's lines anchor-shell FAIL, restart NOT-RUN"
}

# ---- 43: a run of a boundary-on image that never ends, an image's failure
# A capture of anchor's, then of restart's, cut at its monitor's first
# BE_MVP:12 line, its guests running: no record follows the monitor's last
# line, and the boundary's judgement finds no hart committed, the one
# absence that card.absent lists twice and that a run that never ends
# passes over. Each boot FAIL class=image, its text naming neither; the
# session's next boot made, its reset by the hang reason; and restart's
# spare boot refused, a boot before it an image's failure, though the
# judge found a margin in the next.
never_boot() {
	local said
	sit "boot-$1" 3 "boot-$1" K3_WAIT_SECONDS=2 "${@:2}"
	said=$(grep '^BE_MVP_K3_SITTING: FAIL ' "$out/boundary-never.boot-$1.txt" || true)
	[[ $said == "BE_MVP_K3_SITTING: FAIL step=boot-$1 attempt=1 class=image a run that never ends: no end line within 2 s; "* &&
		$said != *"no commit record"* && $said != *"committed harts"* ]] ||
		fail "boundary-never: boot-$1 is not an image's failure named by a finding not passed over: $said"
	has "$root/boots/boot-$1-a1/run.txt" outcome=timeout halt=not-seen verdict=FAIL
	"$python" -I -B -c 'import json, sys
card = json.load(open(sys.argv[1]))["card"]
sys.exit(not card["board"] == card["absent"] == sys.argv[2:])' \
		"$root/boots/boot-$1-a1/result.json" \
		"no commit record after the monitor's last line" \
		"committed harts [], declared [0, 1, 2]" ||
		fail "boundary-never: boot-$1's card.board is not card.absent's two findings"
}

case_boundary_never() {
	local judge
	sit_args=(observed=observed-first.json)
	written_sitting boundary-never never
	card_records "$root" anchor
	# shellcheck disable=SC2016 # sed's last line, $
	insert anchor "$(derived_of anchor anchor-never -e '/^BE_MVP:12 /,$d')"
	sit card-in-1 0 card-in-1
	never_boot 1.1
	insert anchor
	sit boot-1.2 0 boot-1.2
	has "$root/boots/boot-1.2-a1/reset.txt" reason=hang
	sit boot-1.3 0 boot-1.3
	rm -- "$FAKE_K3_BOARD/card.json"
	sit card-out-1 0 card-out-1
	sit reading-1 0 reading-1
	judge=$(beside boundary-never-judge judge)
	card_records "$root" restart
	# shellcheck disable=SC2016 # sed's last line, $
	insert restart "$(derived_of restart restart-never -e '/^BE_MVP:12 /,$d')"
	sit card-in-2 0 card-in-2
	never_boot 2.1 "tool=$judge"
	insert restart
	sit boot-2.2 3 boot-2.2 "tool=$judge"
	grep -q '^BE_MVP_K3_SITTING: FAIL step=boot-2.2 attempt=1 class=margin ' \
		"$out/boundary-never.boot-2.2.txt" || fail "boundary-never: restart's margin"
	has "$root/boots/boot-2.2-a1/reset.txt" reason=hang
	sit boot-2.3 0 boot-2.3 "tool=$judge"
	sit boot-2.4 5 boot-2.4 "tool=$judge"
	grep -qF "boot-2.4 is a spare boot, and a boot before it recorded an image's failure other than a margin: the image has failed" \
		"$out/boundary-never.boot-2.4.txt" || fail "boundary-never: the spare after a run that never ends was not refused"
	rm -- "$FAKE_K3_BOARD/card.json"
	sit card-out-2 0 card-out-2
	sit reading-2 0 reading-2
	equal 1 2
	sit end 0 end
	sit_args=()
	[ "$(grep '^BE_MVP_K3_SITTING: IMAGE ' "$out/boundary-never.end.txt")" = \
		"$(printf 'BE_MVP_K3_SITTING: IMAGE %s\n' \
			'anchor FAIL boots=3 passed=2 failed=1 margin=0 stopped=0 card=unread' \
			'restart FAIL boots=3 passed=1 failed=1 margin=1 stopped=0 card=unread')" ] ||
		fail "boundary-never: end's lines of the images"
	pass sitting-boundary-never "a sitting of anchor and restart, boundary on, each session's first boot a run that never ends, cut at the monitor's first BE_MVP:12 line, its guests running: FAIL class=image, its text naming neither the records' absence nor the boundary's judgement that no hart committed, which card.board and card.absent hold alone, both passed over; the next boot made, its reset by the hang reason; restart's judge a margin at boot-2.2, and the spare boot-2.4 refused, boot-2.1 an image's failure; end's lines anchor FAIL and restart FAIL"
}

# ---------------------------------------------- 30: the sittings' fakes
case_fakes() {
	"$python" -B - "$out" "${reading_order[@]}" <<'EOF' || fail "sitting-fakes: a fake received what a sitting never sends"
import json, pathlib, sys
out, lines, bad = pathlib.Path(sys.argv[1]), set(sys.argv[2:]), []
for board in sorted(out.glob("board-*")):
    plan = out / f"session-{board.name[6:]}" / "sitting" / "plan.txt"
    if not plan.is_file() or "schema=be-mvp-k3-sitting-plan-v1\n" not in \
            plan.read_text():
        continue
    received = board / "uboot" / "received.log"
    for record in map(json.loads, received.read_text().splitlines() if
                      received.is_file() else []):
        if record.get("card") or record.get("line", next(iter(lines))) not \
                in lines or record["state"] == "autoboot" and record[
                    "v"] != "s" or record["state"] == "mvp" and not (
                        record.get("card_session") and record.get("mvp")):
            bad.append(f"{board.name}: {record}")
    commands = board / "k3ctl" / "commands.log"
    bad += [f"{board.name}: {line}" for line in (commands.read_text().split(
        ) if commands.is_file() else []) if line not in ("ping", "status",
                                                         "reset")]
print("\n".join(bad) or "clean")
sys.exit(bool(bad))
EOF
	hostile_clean sitting-fakes
	pass sitting-fakes "on the sittings' boards: every typed line a reading's, every key at the autoboot an s, no key in a boot from a card but a shell image's session into its running monitor, the dongles' commands ping, status, and reset alone; no hostile trap reached"
}

case_declarations
case_order
case_refusals
case_card_typing
case_card_mutants
case_card_state
case_templates
case_card_hang_console
case_card_boot
case_readers
case_reading_differs
case_reading_faults
case_reading_missed_s
case_reading_private
case_sitting_first
case_sitting_second
case_nor_boot
case_form_refused
case_never_ends
case_unplanned_boot
case_dongle
case_usb
case_end
case_record
case_readback
case_stopped_record
case_card_stops
case_form_exit
case_image_failures
case_boundary_stop
case_two_cards
case_card_differs
case_early_end
case_typed_console
case_typed_sitting
case_typed_timeout
case_boundary_never
case_fakes
cases=40
printf 'BE_MVP_K3_SESSION: PASS self_test=%s cases=%s\n' "$self_test" "$cases"
