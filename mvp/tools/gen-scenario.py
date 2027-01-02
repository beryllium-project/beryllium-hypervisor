#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
"""Generate the MVP build header and expectation files from a scenario.

  gen-scenario.py --scenario JSON --layout H --dts-tool PY [--policy-tool PY]
                  --guest DIR --out DIR [--negative NAME | --test NAME]
  gen-scenario.py --scenario JSON --layout H --dts-tool PY [--policy-tool PY]
                  --guest DIR --self-test [--scratch DIR]

beryllium-cheri: either form also takes --monitor riscv|cheri and
--guest-flavour linux|cheri-linux (planning/cheri-platform.md; the
defaults are riscv and linux): the monitor variant's armed henvcfg in
each BE_MVP:09 line, and the guest flavour's kernel release in the domain
lines (FLAVOUR_LINES). scenario.json is read, and its SHA-256 taken, as
it is. For the CHERI enforcement plan (planning/cheri-enforcement-plan.md,
CE-2), the CHERI Linux guest's images also require its root capability's
line and its capability-write PTE line (FLAVOUR_ADDED), and the
CHERI-aware monitor's te-poc has the variant channel-cw (CHANNEL_CW). For
its CE-3, each CHERI Linux guest's domain with an M1 role also requires
its init's lines of its own CHERI faults (CHERI_TEST_LINES), every CHERI
Linux guest's lines reject the guest kernel's CHERI exception report, and
that guest's te-poc has the variant cheri-fault-hs (CHERI_FAULT_HS). For
its CE-4, that te-poc also has the variant cap-store (CHERI_CAP_STORE),
whose G0's module stores a tagged capability into the channel page, and
that image's control run, the expectation cap-store-control.

Purpose: a scenario is data (planning/mvp-m0-plan.md, "Scenarios and the
harness", Q9): scenarios/<name>/scenario.json names the domains, their harts,
windows, roots, VMIDs, DTB bootargs, guest programs, and expected outcomes.
This one generator turns it into everything the build and the checkers read,
so a scenario change is a rebuild, never a run-time selection:

  DIR/mvp-scenario.h        the build header: the scenario's name, the
                            platform's harts, each domain's hart, VMID, and
                            root, the ring sizes, and the binding initializer,
                            with static assertions against src/mvp-layout.h
  DIR/expect/<image>.json   one expectation file per image: the scenario
                            (two-guests), each negative variant, and each
                            probe image (S1 H27), with the control-hart lines
                            in order as templates and regular expressions
                            (a probe image's whole sequence, its probe lines
                            in place), each domain's required lines, the
                            rejected substrings, the counters, the accepted
                            exit classes, the concurrency floors, and the
                            variant's or probe's own outcome; the capture
                            checker (tests/check-capture.py) reads them
  DIR/expect/SCENARIO.txt   the file list and the scenario's SHA-256

Schemas: be-mvp-scenario-v1 (M0's two-guests, whose expectation files keep
schema be-mvp-expect-v1 byte for byte, and whose header declares no channel
and no denial entry) and be-mvp-scenario-v2 (planning/mvp-m1-plan.md,
"Scenarios and the harness", Q10: v1's fields, with no probe image (Q13),
plus the policy, labeling, need sets, manifest objects and channels,
accepted exits, each domain's role, denials, and window rights, and the
expected denials and report). Each schema refuses a field it does not
define. For a v2 scenario it first runs tools/policy-check.py's analyses
(--policy-tool) and writes nothing unless they pass (Part 4: such a
configuration "must not be sealed"); then it also writes

  DIR/authority-report.json the policy check's authority report
  DIR/mvp-scenario.h        with the sealed channel record, the accepted
                            denial entry, and the configuration identity
  DIR/expect/<image>.json   schema be-mvp-expect-v2: each domain's own lines
                            (its command line, then its role's MVPINIT 07
                            and 08 lines after MVPINIT 02), the channel's
                            :03 and :05 lines, each expected denial with its
                            BE_MVP:DENY line, the exit sum, the accepted
                            exits, the report's identity, and the variants'
                            DETAIL lines

and --negative NAME applies the scenario's build-time negative image
(negatives/NAME.json, read by tools/policy-check.py), which must write
nothing.

be-mvp-scenario-v3 (planning/mvp-m2-plan.md, "Scenarios and the harness",
Q12: anchor) is v2 with the pages in place of the channel (Q1: a request
page the host writes, a response page the protected domain writes, and a
secret page it alone reads), the management grants (Q3), the secret (Q5),
and the measurement's inputs (Q7); each role's domain lines, management
calls, and requests in its expect; and the plan's four runtime negatives.
Its policy check (A1 to A8 with the domain class) and, given --kernel and
--dtb, the protected domain's kernel and DTB as built, the expected
measurement come first; then the management calls are checked against
hart 0's decision (Q3, Q14) and the requests' HMAC-SHA-256 digests
computed (Q6, Q8), and it writes the report with the management grants
and the measurement, a header with the pages, the secret, the expected
measurement, and the grants (BE_MVP_PAGE_* and BE_MVP_MGMT_* are M2-2's
and M2-3's names), and expectations of schema be-mvp-expect-v3: v2's
fields with each role's MVPINIT 07 PAGES, 08, 09, and 10 lines, the
:03 PAGE_CHECKED, :05 PAGE_CLEARED and SECRET_PLACED, :06 MEASURED, :12
DOMAIN_PAUSED and DOMAIN_TERMINATED lines, each domain's BE_MVP:MGMT
lines, the pages and leaves, grants, secret, measurement and its inputs,
requests and digests, and each runtime negative's failure; each
domain's :11 line carries spv=<S> (Plan revision M2-A.1: the PONG's SPV,
1, or 0 inside a management wait of its hart, which the capture checker
resolves).

be-mvp-scenario-v5 (planning/mvp-m16-design.md, 4.3 and 4.10: remap) is
v4 without the units, the other masters, and the description, with the
declared states (each one's G-stage root and rights on each page for
each VS domain), the changes (each from the state in force to another,
at a tick of the control hart), and the extents of each changed VS
domain's states page and further roots. Its pages are the union of the
states, which the policy check checks; the limits and the bound of a
step are src/mvp-remap.h's, read by name beside the layout.

be-mvp-scenario-v6 (planning/mvp-m18-design.md, 4.3 to 4.5 and 4.13:
restart) has channel pages, as v4's and v5's, with each VS domain's
denied accesses, the management grants, the notification bindings, and
the restartable VS domains with their pristine copies; and expect.mgmt,
the management calls in the boot's order, each given hart 0's decision.
Its header adds the copies and the bindings, and its expectations
(schema be-mvp-expect-v6) each VS domain's lines once, the copies'
COPY_FILLED lines, and the MGMT rows with their runs. --test NAME makes
instead its test scenario, test-scenarios/NAME.json as
tools/policy-check.py applies it: a configuration of its own, image
SCENARIO-NAME, whose expectation names the scenario, its file's SHA-256,
and the test's own record, and whose image runs under the scenario's
descriptor, trees, and tables. Its self-test takes --scratch DIR, into
which it makes a test scenario through main(), and which it removes.

Trust: it checks the scenario against src/mvp-layout.h (the platform's harts,
the control hart, every window, root, VMID, block, ring, and limit) and
against tools/gen-dts.py (each domain's bootargs, which the pinned DTBs carry);
a domain hart must exist on the platform, differ from the control hart and the
other domain's, and is otherwise only a name. Nothing here selects a hart at
run time: the monitor reads the generated header, and hart 0 validates the
binding at boot through the firmware.

Every schema's domains carry, since M7 (planning/mvp-m7-plan.md, D-5),
"console_input": true or false, present and boolean: whether the domain
is granted console input, a configuration fact outside the policy, which
the generated proposal (mvp-config.c) carries into the configuration hart
0 validates, seals, and derives at boot. The schema strings are
unchanged: the accepted model's policy fixture generator
(model/tools/gen-policy-fixtures.mjs) reads te-poc's and anchor's
scenarios and names exactly v2 and v3.

M7-4's console variants (planning/mvp-m7-plan.md, Q4, Q8, D-4, D-11), in
any schema's variants: SCENARIO-shell, whose domains with a shell
(rdinit=/init-shell, tools/gen-dts.py's shell DTBs) are granted console
input (never anchor's protected domain, Q27) and whose session file,
sessions/<name>.json (be-mvp-session-v1: focus, send, expect, and
negative steps, NONCE the run's nonce), tests/session-typist.py types;
and two-guests' QEMU-only hostile, G0's DTB with rdinit=/init-hostile.
Its monitor seals the variant's grants (mvp-config.c, under
BE_MVP_VARIANT_<NAME>, outside the core identity), and its expectation is
the scenario's with the variant's command lines and inits, each shell's
lines (its line 11, each send's echo and the lines the command prints,
its exit), BE_MVP:15 and :16 FOCUS none after :07 and :18 before :13, the
console_input section (the grants, the prefix, the session's file,
SHA-256, and steps, each with the bytes it types and the lines it waits
for, the focus order, and the drops it provokes), dbcn_input among sbi's
terms, a granted domain's dbcn_read=0, and, with a role, the session's
denials, management calls, and requests in place of the role's; or the
hostile guest's lines and its forged look-alikes. A session is refused
unless each expect is in its focused domain's last send's lines, each
command is one the generator knows, every shell exits, and no step's
expected lines could exceed the outbound ring's peak budget,
BE_MVP_RING_PEAK_BUDGET (D-2, session_bound(): each line a LINE record,
16 bytes and its payload padded to 8 per 256 bytes of line, each
placeholder counted as 64 bytes, and 512 bytes of slack).

M9 (planning/mvp-m9-plan.md, D-1 to D-4; mvp/docs/log-profile.md, the
Beryllium log profile version 1) replaces M2's one measurement by the
log: from --guest DIR, the guest build directory (the Image and every
device tree tools/gen-dts.py makes), it computes each image's records as
its monitor logs them (R2's five ranges as slots, which only the link
fixes; R3's core identity, console grants, and the configuration and
policy identities or policy-absent; R4's kernel and device trees as
placed, and anchor's secret page), each domain's expected launch register
by the profile's recurrence, and the image's expected count; it writes
them into the header (BE_MVP_LAUNCH_REGISTER_0 and _1, BE_MVP_LOG_*,
under the image's variant macro where they differ from the scenario's,
and under BE_MVP_PROBE_IMAGE for the probes) and the expected :06 LAUNCH,
:19 LOG, and :20 REGISTERS lines into each expectation in the profile's
positions for the image's run class (3.2), with a `log` section in the
export's shapes; wrong-measurement carries its protected domain's
expected launch register with bit 0 of its first byte flipped (Q16); and
anchor's self-report-flip variant, its image's be_mvp_log_canary flipped
by one bit after the link (tools/flip-canary.py), a complete run, expects
one finding, `self-report differs: mvp-rodata`.

Scope: M0's binding of two domains; M1's channel, denials, and identity;
M2's pages, secret, management calls, and requests; M7's console input
grant; M7-4's console variants and sessions; M9's log.
--self-test checks the generator's own refusals on mutated copies of the
scenario, and for v2 and v3 the policy check's structural refusals and
the generated lines (v3's: the pages', the measurement's, the management
calls', the roles', the probe's spv=<S>, and the negatives' DETAIL lines)
and header; and, for each scenario, its console variants' and session's
refusals and the D-2 bound.
"""

import argparse
import contextlib
import copy
import hashlib
import hmac
import importlib.util
import io
import json
import pathlib
import re
import shutil
import sys

sys.dont_write_bytecode = True
SCHEMA = "be-mvp-scenario-v1"
SCHEMA_V2 = "be-mvp-scenario-v2"
SCHEMA_V3 = "be-mvp-scenario-v3"
SCHEMA_V4 = "be-mvp-scenario-v4"
SCHEMA_V5 = "be-mvp-scenario-v5"
SCHEMA_V6 = "be-mvp-scenario-v6"
EXPECT_SCHEMA = "be-mvp-expect-v1"
EXPECT_SCHEMA_V2 = "be-mvp-expect-v2"
EXPECT_SCHEMA_V3 = "be-mvp-expect-v3"
EXPECT_SCHEMA_V4 = "be-mvp-expect-v4"
EXPECT_SCHEMA_V5 = "be-mvp-expect-v5"
EXPECT_SCHEMA_V6 = "be-mvp-expect-v6"
TERMINAL_REGEX = "BE_MVP:14 SHUTDOWN|BE_MVP:FAIL|BE_K3_B3: FAIL"
DOMAINS = 2
# Each schema's fields (Q10: the generator refuses unknown fields); v2
# keeps every v1 field.
FIELDS = {1: {"top": {"spdx", "copyright", "purpose", "trust", "scope",
                      "schema", "name", "platform", "rings", "limits",
                      "domains", "expect", "variants", "probes"},
              "domain": {"index", "name", "prefix", "hart", "vmid", "root",
                         "block", "window", "kernel", "dtb", "bootargs",
                         "program", "console_input"},
              "window": {"gpa", "hpa", "bytes"},
              "expect": {"domain_lines", "rejected", "counters",
                         "exit_classes", "concurrency"}}}
FIELDS[2] = {"top": FIELDS[1]["top"] | {"policy", "labeling", "need",
                                        "objects", "channels",
                                        "accepted_exits"},
             "domain": FIELDS[1]["domain"] | {"role", "deny"},
             "window": FIELDS[1]["window"] | {"rights"},
             "expect": FIELDS[1]["expect"] | {"denials", "report"}}
# v3 (planning/mvp-m2-plan.md, Q12): v2's fields, with the pages in place
# of the channel and no probes, the management grants, the secret, and
# the measurement's inputs; its expect holds each role's domain lines, and
# each domain's management calls and the requests.
FIELDS[3] = {"top": FIELDS[2]["top"] - {"channels", "probes"} | {
    "pages", "grants", "secret", "measurement"},
    "domain": FIELDS[2]["domain"], "window": FIELDS[2]["window"],
    "expect": FIELDS[2]["expect"] | {"mgmt", "requests"}}
# v4 (planning/mvp-m15-design.md, 4.3 to 4.13; tools/policy-check.py's
# be-mvp-scenario-v4): v3's fields without the secret and the measurement,
# with the units, the other masters, and the platform description's record;
# its expect holds no requests.
FIELDS[4] = {"top": FIELDS[3]["top"] - {"secret", "measurement"} | {
    "units", "other_masters", "platform_description"},
    "domain": FIELDS[3]["domain"], "window": FIELDS[3]["window"],
    "expect": FIELDS[3]["expect"] - {"requests"}}
# v5 (planning/mvp-m16-design.md, 4.3; tools/policy-check.py's
# be-mvp-scenario-v5): v4's fields without the units, the other masters,
# and the description, with the declared states, the changes, and the
# extents; its expect holds no denials and no management calls.
FIELDS[5] = {"top": FIELDS[4]["top"] - {
    "units", "other_masters", "platform_description"} | {
    "states", "changes", "extents"},
    "domain": FIELDS[4]["domain"], "window": FIELDS[4]["window"],
    "expect": FIELDS[4]["expect"] - {"denials", "mgmt"}}
# v6 (planning/mvp-m18-design.md, 4.13; tools/policy-check.py's
# be-mvp-scenario-v6): v3's fields without the secret, with the
# notification bindings and the restartable VS domains; its expect holds
# no requests, and its management calls are one list (management_v6()).
FIELDS[6] = {"top": FIELDS[3]["top"] - {"secret"} | {
    "bindings", "restartable"}, "domain": FIELDS[3]["domain"],
    "window": FIELDS[3]["window"], "expect": FIELDS[4]["expect"]}
SECTIONS = {"platform": {"harts", "control_hart", "timebase_hz"},
            "rings": {"inbound_bytes", "outbound_bytes"},
            "limits": {"exit_ceiling", "run_budget_ticks", "hart_start_ticks",
                       "ready_ticks", "fail_ack_ticks"}}
# Q1's channel page, which the layout's BE_MVP_CHANNEL_* must name.
Q1_CHANNEL = {"gpa": 0x84000000, "hpa": 0x118000000, "bytes": 0x1000}
# The channel record's rights as M1-2's channel check admits them: one
# writer's read and write, the reader's read (src/mvp-gstage.h).
CHANNEL_RIGHTS = {"writer": ["read", "write"], "reader": ["read"]}
# V4: each window stays read, write, and execute.
WINDOW_RIGHTS = ["read", "write", "execute"]
# The guest-page fault each denied access takes and the access fault it is
# delivered as (planning/mvp-m1-plan.md, Q4 and Q5; Q3: no scenario access
# is a fetch, so cause 20 is the host tests' alone).
CAUSES = {"load": 21, "store": 23}
INJECTED = {20: 1, 21: 5, 23: 7}
# The writer's flag (ASCII BEM1CHAN) at the page's offset 0, before the
# pattern ("Guest software"); and the placeholders of the roles' lines
# ("Markers"): <x> a digest, <n> a count, <v> the access's virtual address,
# <p> its instruction's.
CHANNEL_FLAG = 0x42454d314348414e
FLAG_BYTES = 8
ROLE_PLACEHOLDERS = {"<x>": r"0x[0-9a-f]+", "<n>": r"[0-9]+",
                     "<v>": r"0x[0-9a-f]+", "<p>": r"0x[0-9a-f]+"}
BOOTARGS_TEMPLATE = "[<s>] Kernel command line: <bootargs>"
REPORT_FILE = "authority-report.json"
HSM_STOPPED = 1
# The plan's Markers, as generated from the binding: <T> ticks, <N> a count,
# <K> and <S> the kernel's bytes and image_size, <B> bytes, <h> the hedeleg
# readback, <f> the FDT pointer; every one but <N> is lower-case hex. <H> is
# a hart's HSM state that may be STARTED (0) or STOPPED (1), and <W>
# BE_MVP:02's started hart, a number or none (Plan revision M0-A.2): which
# hart may be STARTED is the capture checker's to judge, against the shim's
# boot_hart line.
PLACEHOLDERS = {
    "<T>": r"0x[0-9a-f]+",
    "<K>": r"0x[0-9a-f]+",
    "<S>": r"0x[0-9a-f]+",
    "<B>": r"0x[0-9a-f]+",
    "<X>": r"0x[0-9a-f]+",
    "<h>": r"0x[0-9a-f]+",
    "<f>": r"[0-9a-f]{16}",
    "<N>": r"[0-9]+",
    "<I>": r"-?[0-9]+",
    "<H>": r"[01]",
    "<W>": r"(?:none|[0-9]+)",
    # M7-4's BE_MVP:18 (planning/mvp-m7-plan.md, D-3): a delivered SHA-256's
    # first 16 hex digits, and the drops by reason, or none.
    "<Q>": r"[0-9a-f]{16}",
    "<D>": r"(?:none|[a-z-]+:[0-9]+(?:,[a-z-]+:[0-9]+)*)",
    # M9's log lines (mvp/docs/log-profile.md, 4.1): a value only the link
    # fixes, a hex64 (<Y>) or a digest (<Z>), which the capture checker
    # takes from the image's reference manifest; and the barrier's hashing
    # ticks (<U>), at most eight digits.
    "<Y>": r"0x[0-9a-f]{16}",
    "<Z>": r"[0-9a-f]{64}",
    "<U>": r"0x(?:0|[1-9a-f][0-9a-f]{0,7})",
}
# Plan revision M2-A.1 (planning/mvp-m2-plan.md): in the BE_MVP:11 line of
# an image with the management extension (a v3 scenario's, and its
# runtime negatives'), and there alone, <S> is the PONG's SPV, 1, or 0
# where the PING reached the VS-domain hart while it waited in HS for hart
# 0's answer to a management request (Q14); the line's regular expression
# admits either, and the capture checker resolves which against the
# capture's BE_MVP:MGMT lines. Other scenario lines keep spv=1.
SPV = "<S>"
SPV_PLACEHOLDERS = dict(PLACEHOLDERS, **{SPV: r"[01]"})
CLASSES = ("boot", "gstage", "sstc", "controls", "payload", "interrupt",
           "guest-page-fault", "virtual-instruction", "access-fault",
           "illegal-instruction", "exception", "exit-budget", "run-timeout",
           "resume", "console", "guest-failure", "guest-reboot",
           "shutdown-returned", "firmware", "hart-start", "hart-ready",
           "ring", "ipi", "measurement", "mgmt", "log", "tick", "boundary")
PROBE_LINES = {
    "hsm": "BE_MVP:PROBE hsm status={status}",
    "hgatp": "BE_MVP:PROBE hgatp vmid=0x3fff sv48x4=<X> sv57x4=<X> "
             "sv39x4=<X> vmid_bits=<N> restored=<X>",
    "gpf": "BE_MVP:PROBE gpf access={access} gpa=<X> scause=<X> stval=<X> "
           "htval=<X> htinst=<X> sepc=<X> gva=<N>",
    "ipi": "BE_MVP:PROBE ipi mode={mode} sent=100 delivered=<N> min=<T> "
           "median=<T> max=<T> spv=<N>",
    "order": "BE_MVP:PROBE order mode={mode} iterations=10000 stale=<N>",
    "vmid": "BE_MVP:PROBE vmid mode={mode} gpa=<X> hgatp_a=<X> hgatp_b=<X> "
            "value_a=<X> value_b=<X> reads=10 before=<X> after=<X>",
    # probe-console-input (planning/mvp-m7-plan.md, D-12): its window, and
    # its counts with every byte's SHA-256; the lines of the bytes received
    # between them, as many as were, are the capture checker's.
    "input-window": "BE_MVP:PROBE console-input window_ticks=<X> "
                    "prefix=none",
    "input-total": "BE_MVP:PROBE console-input total=<N> polls=<N> "
                   "nonzero_polls=<N> max_per_poll=<N> errors=<N> "
                   "sha256=<Q>",
}
PROBE_ARGUMENTS = {"gpf": ("load", "store", "fetch"), "ipi": ("hs", "vs"),
                   "order": ("unfenced", "fenced")}
VARIANT_KEYS = {"name", "toolchains", "where", "change", "fail", "after",
                "detail", "fallback", "domain", "hart", "cause", "pass",
                "time_above_zero", "shim_line", "exit_ceiling",
                "run_budget_ticks", "outbound_bytes", "drain_delay_ticks",
                "rdinit", "console_input", "session", "mutate", "findings",
                "off_copy_of", "negative"}
# M11-7 (planning/mvp-m11-plan.md, D-10's negatives): a run of the
# scenario's own boundary-on image that the pairing pairs with it, under the
# firmware without the boundary extension ("firmware") or under its own
# edited tree, which the independent checker refuses with "refusal"
# (tests/boundary-negatives.py makes it); with the probe and the error of
# its BE_MVP:02, the image whose identity the firmware gives, whether that
# tree holds a digest ("record"), and its VS-domain harts' states and
# counts where the outcome does not decide them.
NEGATIVE_KEYS = {"firmware", "refusal", "probe", "error", "identity",
                 "record", "harts", "counts", "control_hart"}
NEGATIVE_FIRMWARE = "no-boundary"
COUNT_NAMES = ("pmp_faults", "blocked_calls", "failed_calls")
# A v2 variant may also name the leaf a refused channel check walked and
# declared (reader-write), or each domain's first fault and the accepted
# exits it builds with (no-inject).
VARIANT_KEYS_V2 = VARIANT_KEYS | {"walked", "declared", "first_fault",
                                  "accepted_exits"}
# A v3 variant's (planning/mvp-m2-plan.md, Scenarios and the harness):
# the page whose leaf the refused page check walked and declared
# (secret-shared, response-writable); the measured domain whose
# measurement differs (wrong-measurement); or, under the variant's run
# budget, the domain another terminates and each domain's management
# calls (no-grant-check); and M9's post-link mutation and its finding
# (self-report-flip).
VARIANT_KEYS_V3 = {"name", "toolchains", "where", "change", "fail", "after",
                   "detail", "page", "domain", "hart", "walked", "declared",
                   "run_budget_ticks", "terminated", "mgmt", "pass",
                   "rdinit", "console_input", "session",
                   "mutate", "findings", "off_copy_of", "breach"}
# M11-7 (planning/mvp-m11-plan.md, D-10): a v3 scenario's hostile-monitor
# images, each its own run with its hook on one VS domain's hart, whose
# attempts tools/gen-breach.py makes from this file beside the scenario;
# a boundary-on one declares that hart's commit-record counts. M11-8: the
# control hart's (its breach role control), from BREACH_CONTROL_FILE.
BREACH_FILE = "breach.json"
BREACH_CONTROL = "control"
BREACH_CONTROL_FILE = "breach-control.json"
BREACH_TOOL = pathlib.Path(__file__).resolve().with_name("gen-breach.py")
# M11-7 (planning/mvp-m11-plan.md, D-12): an off copy, an image of the
# scenario (the scenario's own, or a variant's) built without the physical
# boundary, for the rows D-12 keeps off; its expectation and log are that
# image's, under its own name, toolchains, where, and change, and it is
# never boundary-on. Its name is the image's with -off.
OFF_COPY_KEY = "off_copy_of"
# The boundary-on form of an expectation (M11-7, step 1: the VS-domain
# harts confined, the control hart not; M11-8, step 2: the control hart
# confined too): BE_MVP:02 with the extension's probe, harts 1 and 2
# STOPPED, none STARTED, and the identity the firmware read; each BE_MVP:08
# without its status; and the "boundary" section that tests/check-capture.py
# and tests/check-boundary.py read: the control hart's step (the tree's,
# mvp/Makefile's PARTITION_CONTROL_HART), the image whose descriptor the
# run's tree is, whether that tree holds a digest, each of harts 0 to 2's
# state at the run's end, and for ring-full the VS domains whose state word
# the oracle reads (A-2). A VS-domain hart is declared started where the
# outcome fails after BE_MVP:07, :08, or :09 and before both READY lines:
# the capture's own lines then decide its rules (A-1 and C-1 of M11-7).
# Under step 2 the control hart's own confinement is its synchronous call,
# so its state is decided by the outcome (CONTROL_BOOT_FAILURES).
BOUNDARY_FIRMWARE = ("BE_MVP:02 FIRMWARE_PROBED hsm=1 ipi=1 boundary=1 "
                     "status=1:{stopped},2:{stopped} started=none "
                     "identity=<Z>")
# An image whose harts the rule below does not decide: hart-start's hart 2
# is the one whose start is refused.
BOUNDARY_HARTS = {"hart-start": {"0": "boot", "1": "started",
                                 "2": "never-started"}}
# The markers hart 0 prints before the barrier, BE_MVP:19's log among them
# (the log closes before BE_MVP:07, or no domain hart starts): a failure
# after one of them starts no hart. A failure after BE_MVP:10 follows both
# entries, so both READY lines; one after BE_MVP:07, :08, or :09, which
# names a marker kind and not a hart's line, may end with either hart
# between its start and its confinement. No other marker is decided.
BEFORE_BARRIER = ("none", "BE_MVP:00", "BE_MVP:01", "BE_MVP:02", "BE_MVP:03",
                  "BE_MVP:04", "BE_MVP:05", "BE_MVP:06", "BE_MVP:19")
STARTING = ("BE_MVP:07", "BE_MVP:08", "BE_MVP:09")
# M11-8: the control hart's steps (the tree's), and under step 2 the
# failures its boot code prints after the barrier, so that it ends in
# be_boot: a VS-domain hart's start refused, or its own confine refused
# (after the :08 lines). Every other failure after the barrier comes from
# its confined phase.
CONTROL_STEPS = ("boot", "confined")
CONTROL_BOOT_FAILURES = {"hart-start": STARTING,
                         "boundary": ("BE_MVP:07", "BE_MVP:08")}
# A variant's one compile-time change, as the layout names its value.
VARIANT_VALUES = {"exit_ceiling": "VARIANT_EXIT_CEILING",
                  "run_budget_ticks": "VARIANT_RUN_BUDGET",
                  "outbound_bytes": "VARIANT_OUTBOUND_RING_BYTES",
                  "drain_delay_ticks": "VARIANT_DRAIN_DELAY_TICKS"}
# M2 (planning/mvp-m2-plan.md): the management extension's functions and
# the SBI results hart 0's decision gives (Q3, Q14), or the requester's
# hart for another FID, the states hart 0 prints; Q5's 32-byte secret;
# Q8's 64-byte request message; the leaf
# rights the page check admits, by page kind and end (Q1); and the
# no-grant-check variant's run budget, 2^27 ticks (Q10, Budgets).
MGMT_FIDS = {0: "pause", 1: "terminate"}
SBI_SUCCESS, SBI_NOT_SUPPORTED, SBI_INVALID_PARAM = 0, -2, -3
SBI_DENIED, SBI_INVALID_STATE = -4, -10
SECRET_BYTES, REQUEST_BYTES = 32, 64
PAGE_RIGHTS = {"channel": {"writer": ["read", "write"], "reader": ["read"]},
               "secret": {"reader": ["read"]}}
MGMT_RUN_BUDGET = 1 << 27
# The shell images' run budget (src/mvp-runtime.c), 2^35 ticks, in place
# of the layout's BE_MVP_RUN_BUDGET, which a person's session at a board's
# console would outlast; no scenario file names it.
SHELL_RUN_BUDGET = 1 << 35
# M18 (planning/mvp-m18-design.md, 4.1 and 4.4): the vocabulary's
# functions by FID, each with the grant that allows it (a notification's
# is its binding), the target phases that it allows, and the target's
# state after it, which hart 0's line prints (none: the phase stays); and
# a pristine copy's device tree's offset, which bounds the Image (4.3).
MGMT_V6 = {0: ("pause", "pause", "running", "paused"),
           1: ("terminate", "terminate", "running paused", "terminated"),
           2: ("resume", "enter", "paused", "running"),
           3: ("restart", "restart", "paused terminated", "restarted"),
           4: ("notify", None, "running paused", None)}
PRISTINE_DTB_OFFSET = 0x3ff000
HMAC_TEXT = ("HMAC-SHA-256 (RFC 2104, FIPS 180-4), key the secret's 32 "
             "bytes, message the request's sequence number as 8 "
             "little-endian bytes and then its message, zero-padded to "
             "64 bytes")
# The MVP core profile's C names (src/mvp-core.h; the R1 enums of the MVP
# port's include/be/manifest.h), by the codes tools/policy-check.py's
# core() gives them, and the generated file (planning/mvp-m6-plan.md, D-1).
KINDS = ("MONITOR_CODE", "MONITOR_DATA", "ROOT_TABLE", "TRUSTED_STACK",
         "SAVED_STATE", "ASSIGNABLE", "GUEST_CODE")
FRAMES = KINDS[:5] + ("PRIVATE", "SHARED", "GUEST_CODE")
DOMAIN_IDS = ("INVALID", "MANAGEMENT", "PROTECTED")
RIGHT_BITS = {"read": 1, "write": 2, "execute": 4}
CONFIG_FILE = "mvp-config.c"
# The kernel's line when each v3 init loads the management module, an
# out-of-tree one (planning/mvp-m2-plan.md, Guest software), between its
# MVPINIT 02 and 07 lines.
MODULE_LINE = "[<s>] be_mgmt: loading out-of-tree module taints kernel."


# beryllium-cheri: the monitor variant's armed henvcfg, which its
# BE_MVP:09 HART_READY lines carry: the RISC-V monitor's STCE only, or the
# CHERI-aware monitor's STCE and CHERI v0.9.3's CRE (src/mvp.h,
# BE_MVP_HENVCFG_ARMED); main() selects it (--monitor).
ARMED_HENVCFG = {"riscv": "0x8000000000000000",
                 "cheri": "0x8000000010000000"}
MONITOR = "riscv"
# beryllium-cheri: the guest flavour's domain lines (--guest-flavour).
# scenario.json states the Linux guest's kernel release, v7.2's, and the
# CHERI Linux guest's, CHERI Alliance Linux v7.1's (guest/cheri-pins.txt's
# banner; guest/mvp-init.c's EXPECTED_RELEASE), replaces it in the two
# lines of each domain's that name it.
FLAVOUR_LINES = {
    "linux": (),
    "cheri-linux": (("[<s>] Linux version 7.2.0 <banner>",
                     "[<s>] Linux version 7.1.0 <banner>"),
                    ("MVPINIT 02 UNAME release=7.2.0 machine=riscv64",
                     "MVPINIT 02 UNAME release=7.1.0 machine=riscv64")),
}
# beryllium-cheri: the lines the guest flavour adds to each domain's lines
# (planning/cheri-enforcement-plan.md, CE-2, Q6), each beside a line of
# the scenario's, before it (0) or after it (1): the CHERI Linux guest's
# root capability, which its kernel prints before its banner and requires
# to be the whole address space with every permission, its address and
# raw words the flavour's placeholders; and its kernel's probe of the
# capability-write PTE bit, which the CHERI emulator's Zcheripte makes
# yes, after its timer line. FLAVOUR_PLACEHOLDERS go into each
# expectation's domain_placeholders, which the capture checker reads.
FLAVOUR_ADDED = {
    "linux": (),
    "cheri-linux": (
        ("[<s>] Linux version 7.1.0 <banner>", 0,
         "[<s>] CHERI: Root capability: <capaddr>[V:1111:C:rwxCalse:1:.:"
         "0x0000000000000000-0xffffffffffffffff] (1:<capword>:<capword>)"),
        ("[<s>] riscv-timer: Timer interrupt in S-mode is available via "
         "sstc extension", 1, "[<s>] CHERI: Selected SATP mode: "
         "0x8000000000000000 PTE.CW support: yes")),
}
FLAVOUR_PLACEHOLDERS = {"linux": {},
                        "cheri-linux": {"<capaddr>": r"0x[0-9a-f]{16}",
                                        "<capword>": r"[0-9a-f]{16}"}}
# beryllium-cheri: the CHERI-aware monitor's variant of a scenario with a
# channel (--monitor cheri; planning/cheri-enforcement-plan.md, section 6,
# B2), which monitor_variants() adds after the scenario's own: channel-cw,
# whose root builder also sets CW in each channel leaf, which the walker
# refuses at domain 0's root, before any root's line: BE_MVP:FAIL gstage
# after BE_MVP:02, with no DETAIL line, and no domain hart started.
CHANNEL_CW = {"name": "channel-cw", "toolchains": ["gcc", "clang"],
              "where": ["qemu"],
              "change": "the root builder also sets CW, the capability-"
                        "write bit, in each channel leaf (a compile-time "
                        "switch in src/mvp-gstage.c, under BE_MVP_CHERI); "
                        "the sealed record is unchanged",
              "fail": "gstage", "after": "BE_MVP:02"}
# beryllium-cheri: te-poc's two roles' own CHERI faults (planning/
# cheri-enforcement-plan.md, CE-3 and section 6, C1 and C2), which the
# CHERI Linux guest's init makes after its line 02 in each domain with an
# M1 role, whose lines name its channel (guest/cheri/cheri-tests.c): the
# exception-trace sysctl written 0, so that the kernel prints no report of
# the one user fault; a child's load one byte past a capability bounded to
# 16 bytes at the probe page, delivered to its handler as SIGSEGV with
# SEGV_CAPBOUNDSERR at the base plus 16; a write of 64 bytes from that
# capability, EFAULT, and from one bounded to 64; and the sysctl written 1.
# Every value is fixed, the probe page's address too. The report, which
# begins with CHERI_REPORT, is rejected in every CHERI Linux guest's lines.
CHERI_PROBE_VA = 0x100000000
CHERI_TEST_LINES = (
    "MVPINIT 14 CHERI exception-trace=0",
    f"MVPINIT 14 CHERI bounds signo=11 code=12 base={CHERI_PROBE_VA:#x} "
    f"addr={CHERI_PROBE_VA + 16:#x}",
    "MVPINIT 14 CHERI write bound=16 bytes=64 result=-1 errno=14",
    "MVPINIT 14 CHERI write bound=64 bytes=64 result=64 errno=0",
    "MVPINIT 14 CHERI exception-trace=1")
CHERI_TEST_ROLES = "MVPINIT 07 CHANNEL role="
CHERI_TEST_AFTER = FLAVOUR_LINES["cheri-linux"][1][1]
CHERI_REPORT = "===== CHERI exception"
# beryllium-cheri: the CHERI Linux guest's te-poc variant (section 6, C3),
# which monitor_variants() adds after channel-cw: cheri-fault-hs, whose
# hedeleg leaves out cause 28, so that the first child's bounds fault
# reaches HS: BE_MVP:FAIL exception after the domains' entries, with the
# DETAIL of either domain's fault (CHERI_FAULT_DETAIL: cause 0x1c from VU
# mode, tval the faulting address, and no guest-page fault's htval or
# htinst), no line of its child, the faulting domain's last line its
# exception-trace line, and each BE_MVP:09's hedeleg a WARL reading of
# 0xb15d holding 0xb10c (cheri_fault_images()).
CHERI_FAULT_HS = {"name": "cheri-fault-hs", "toolchains": ["gcc", "clang"],
                  "where": ["qemu"],
                  "change": "hedeleg and its required set leave out cause "
                            "28, the CHERI fault (a compile-time switch over "
                            "src/mvp.h's and src/mvp-trap.S's values, under "
                            "BE_MVP_CHERI)",
                  "fail": "exception", "after": "BE_MVP:10"}
CHERI_FAULT_DETAIL = ("BE_MVP:DETAIL domain={index} hart={hart} cause=0x1c "
                      f"pc=<X> tval={CHERI_PROBE_VA + 16:#x} htval=0x0 "
                      "htinst=0x0 spvp=0 vsatp=<X> exits=<N>")
# beryllium-cheri: the CHERI Linux guest's te-poc variant cap-store (CE-4;
# section 6, B3), which monitor_variants() adds after cheri-fault-hs: G0's
# device tree is tools/gen-dts.py's cap-store, whose init, /init-cap-store,
# loads the capability-store module (guest/cheri/be-cheri-store.c) with the
# channel's GPA before its pattern write. The module stores a tagged
# capability into its own data, an integer at the channel page's offset 64,
# and the mapping's tagged capability at offset 128, which the page's
# G-stage leaf, without CW, faults under Zcheripte: BE_MVP:FAIL
# guest-page-fault after the domains' entries, with G0's DETAIL
# (CAP_STORE_DETAIL: cause 23 from VS mode, htval the store's GPA >> 2, no
# transformed instruction, a nonzero vsatp, and tval's page offset 0x080),
# and G0's last lines the kernel's taint line and the module's first two
# (CAP_STORE_LINES), so that the module printed nothing after its store
# (cap_store_images()). Its control, cap-store-control (B4), the same image
# without Zcheripte, passes as te-poc does, with G0's lines its device
# tree's and the module's and the init's after its own CHERI faults' lines,
# the tag landing (cap_store_control()).
CHERI_CAP_STORE = {"name": "cap-store", "toolchains": ["gcc", "clang"],
                   "where": ["qemu"],
                   "change": "G0's device tree names rdinit=/init-cap-store, "
                             "whose init loads the capability-store module "
                             "with the channel's GPA before its pattern "
                             "write; the monitor is te-poc's with its own "
                             "launch registers",
                   "fail": "guest-page-fault", "after": "BE_MVP:10"}
CAP_STORE_INIT, CAP_STORE_OFFSET = "/init-cap-store", 0x80
CAP_STORE_LINES = (
    "[<s>] be_cheri_store: loading out-of-tree module taints kernel.",
    "[<s>] be_cheri_store: own tag=1",
    f"[<s>] be_cheri_store: channel gpa={Q1_CHANNEL['gpa']:#x} offset=0x40 "
    "value=0x5678",
    f"[<s>] be_cheri_store: channel offset={CAP_STORE_OFFSET:#x} tag=1",
    f"MVPINIT 14 CHERI cap-store gpa={Q1_CHANNEL['gpa']:#x} result=0 "
    "errno=0")
CAP_STORE_DETAIL = (
    "BE_MVP:DETAIL domain=0 hart={hart} cause=0x17 pc=<X> tval=<O> "
    f"htval={(Q1_CHANNEL['gpa'] + CAP_STORE_OFFSET) >> 2:#x} htinst=0x0 "
    "spvp=1 vsatp=<V> exits=<N>")
CAP_STORE_PLACEHOLDERS = dict(PLACEHOLDERS, **{
    "<O>": r"0x[0-9a-f]*080", "<V>": r"0x[0-9a-f]*[1-9a-f][0-9a-f]*"})


class ScenarioError(Exception):
    pass


def require(condition, message):
    if not condition:
        raise ScenarioError(message)


def flavour_lines(scenario, flavour):
    """beryllium-cheri: SCENARIO with FLAVOUR's domain lines: each line
    FLAVOUR_LINES replaces, found once in each domain's lines."""
    lines = scenario.get("expect", {}).get("domain_lines")
    for own in lines.values() if isinstance(lines, dict) else [lines]:
        for old, new in FLAVOUR_LINES[flavour]:
            found = own.count(old) if isinstance(own, list) else 0
            require(found == 1, f"expect.domain_lines holds {old!r} "
                    f"{found} times, not once, for the {flavour} guest")
            own[own.index(old)] = new
    return scenario


def flavour_images(images, flavour):
    """beryllium-cheri: each image's domain lines with the lines
    FLAVOUR_ADDED adds beside theirs, each found once in each domain's
    lines, and its domain placeholders with FLAVOUR_PLACEHOLDERS beside its
    own; for the CHERI Linux guest, each domain's lines with an M1 role's
    with CHERI_TEST_LINES after its line 02, and each image's rejected
    substrings with CHERI_REPORT. They are added to the images as
    generated, so that the generator's rules and its self-test, which name
    the scenario's lines' places, read the scenario's lines."""
    for image in images.values() if FLAVOUR_ADDED[flavour] else ():
        if "rejected" in image:
            image["rejected"] = image["rejected"] + [CHERI_REPORT]
        lines = image.get("domain_lines")
        if lines is None:
            continue
        added = {}
        for key, own in lines.items() if isinstance(lines, dict) else [
                (None, lines)]:
            own = list(own)
            tests = ((CHERI_TEST_AFTER, 1, CHERI_TEST_LINES),) if any(
                text.startswith(CHERI_TEST_ROLES) for text in own) else ()
            for beside, after, new in FLAVOUR_ADDED[flavour] + tests:
                found = own.count(beside)
                require(found == 1, f"{image['image']}'s domain lines hold "
                        f"{beside!r} {found} times, not once, for the "
                        f"{flavour} guest")
                at = own.index(beside) + after
                own[at:at] = [new] if isinstance(new, str) else list(new)
            added[key] = own
        image["domain_lines"] = added if isinstance(lines, dict) else \
            added[None]
        image["domain_placeholders"] = dict(
            image.get("domain_placeholders") or {},
            **FLAVOUR_PLACEHOLDERS[flavour])
    return images


def cheri_fault_images(images):
    """beryllium-cheri: cheri-fault-hs's outcome (CHERI_FAULT_HS): either
    domain's DETAIL, its child's line absent, the faulting domain's last
    line, and the hedeleg its BE_MVP:09 lines read, with what must hold."""
    image = images.get(CHERI_FAULT_HS["name"])
    if image is not None:
        image["outcome"].update(
            detail_lines=[line(CHERI_FAULT_DETAIL.format(**domain))
                          for domain in image["domains"]],
            absent=["MVPINIT 14 CHERI bounds"],
            last_lines=[CHERI_TEST_LINES[0]], hedeleg=["0xb15d", "0xb10c"])
    return images


def cap_store_images(images):
    """beryllium-cheri: cap-store's outcome (CHERI_CAP_STORE): G0's DETAIL,
    and G0's last lines, the taint line and the module's first two."""
    image = images.get(CHERI_CAP_STORE["name"])
    if image is not None:
        image["outcome"].update(
            detail_lines=[line(CAP_STORE_DETAIL.format(
                hart=image["domains"][0]["hart"]), CAP_STORE_PLACEHOLDERS)],
            last_lines=list(CAP_STORE_LINES[:3]))
    return images


def cap_store_control(images):
    """beryllium-cheri: cap-store's control (CE-4; section 6, B4), the same
    image without Zcheripte, whose expectation is cap-store's with te-poc's
    passing outcome, denials, and complete log; G0's lines with its device
    tree's command line and init (console_head()) and, after its own CHERI
    faults' lines, the module's four and the init's (CAP_STORE_LINES); and
    each domain's capability-write PTE line reading no."""
    image = images.get(CHERI_CAP_STORE["name"])
    if image is None:
        return images
    control = copy.deepcopy(image)
    control.update(
        image=image["image"] + "-control", outcome={"pass": True},
        denials=copy.deepcopy(images[image["scenario"]]["denials"]),
        change="cap-store's image, run without the CHERI emulator's "
               "Zcheripte: the module's capability store lands, and the "
               "pattern's integer stores clear its tag")
    control["log"].update(run="complete", terminal="before-shutdown")
    own = control["domain_lines"]["0"]
    bootargs = image["domains"][0]["bootargs"].replace(
        " -- ", f" rdinit={CAP_STORE_INIT} -- ", 1)
    after = own.index(CHERI_TEST_LINES[-1]) + 1
    control["domain_lines"]["0"] = console_head(
        own, CAP_STORE_INIT, bootargs, CHERI_TEST_LINES[-1]) + \
        list(CAP_STORE_LINES) + own[after:]
    for key, lines in control["domain_lines"].items():
        control["domain_lines"][key] = [
            text.replace("PTE.CW support: yes", "PTE.CW support: no")
            for text in lines]
    images[control["image"]] = control
    return images


def monitor_variants(scenario, flavour):
    """beryllium-cheri: SCENARIO with the monitor variant's own variants
    after its own: the CHERI-aware monitor's channel-cw in a scenario with
    a channel (a v2 scenario, te-poc), and for its CHERI Linux guest,
    cheri-fault-hs and cap-store."""
    if MONITOR == "cheri" and version_of(scenario) == 2:
        scenario["variants"] = scenario.get("variants", []) + [
            copy.deepcopy(CHANNEL_CW)] + ([
                copy.deepcopy(CHERI_FAULT_HS), copy.deepcopy(CHERI_CAP_STORE)]
                if flavour == "cheri-linux" else [])
    return scenario


def layout_constants(path, text=None):
    """Every BE_MVP_* literal of mvp-layout.h (or of TEXT), as integers."""
    text = pathlib.Path(path).read_text(encoding="utf-8") if text is None \
        else text
    values = {}
    for name, value in re.findall(
            r"^#define\s+BE_MVP_(\w+)\s+BE_MVP_C\((0x[0-9a-fA-F]+|\d+)\)",
            text, re.M):
        require(name not in values, f"BE_MVP_{name} is defined twice")
        values[name] = int(value, 0)
    return values


def load_tool(path, name):
    """A sibling tool as a module (tools/gen-dts.py, tools/policy-check.py),
    so that the generator and the tool share one implementation."""
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def number(value, label):
    """A JSON integer, or a string holding one (hex for addresses)."""
    if isinstance(value, bool):
        raise ScenarioError(f"{label} is not a number")
    if isinstance(value, int):
        return value
    require(isinstance(value, str) and
            re.fullmatch(r"0x[0-9a-f]+|[0-9]+", value) is not None,
            f"{label} is not a number: {value!r}")
    return int(value, 0)


def hgatp(vmid, root):
    return 8 << 60 | vmid << 44 | root >> 12


def known(value, fields, label):
    """An object holding only fields its schema defines (Q10)."""
    require(isinstance(value, dict), f"{label} is not an object")
    unknown = sorted(set(value) - fields)
    require(not unknown, f"{label} has unknown fields {unknown}")
    return value


def version_of(scenario):
    require(isinstance(scenario, dict), "the scenario is not an object")
    version = {SCHEMA: 1, SCHEMA_V2: 2, SCHEMA_V3: 3, SCHEMA_V4: 4,
               SCHEMA_V5: 5, SCHEMA_V6: 6}.get(scenario.get("schema"))
    require(version is not None, f"schema is not {SCHEMA}, {SCHEMA_V2}, "
            f"{SCHEMA_V3}, {SCHEMA_V4}, {SCHEMA_V5}, or {SCHEMA_V6}")
    return version


# The grammar of an image name, one path component under expect/ and the
# build directory: the scenario's has no separator, dot, or upper case; a
# variant's may also hold a dot between two characters (M0's accepted
# `sbi-3.0`), never leading, trailing, or doubled, so `.`, `..`, hidden
# names, and paths are out; a probe's is probe- and letters.
SCENARIO_NAME = r"[a-z][a-z0-9-]{0,31}"
VARIANT_NAME = r"(?=.{1,32}$)[a-z][a-z0-9-]*(?:\.[a-z0-9-]+)*"
PROBE_NAME = r"probe-[a-z][a-z-]{0,25}"


def check(scenario, layout, dts, base=None):
    """Every rule both schemas share; return the normalized binding. A
    test scenario (--test) runs the trees of its scenario, BASE."""
    version = version_of(scenario)
    fields = FIELDS[version]
    known(scenario, fields["top"], "the scenario")
    name = scenario.get("name")
    require(isinstance(name, str) and
            re.fullmatch(SCENARIO_NAME, name) is not None,
            f"scenario name {name!r} is not a short lower-case name")
    platform = known(scenario.get("platform", {}), SECTIONS["platform"],
                     "platform")
    harts = number(platform.get("harts"), "platform.harts")
    control = number(platform.get("control_hart"), "platform.control_hart")
    require(harts == layout["HARTS"],
            f"platform.harts {harts} is not the layout's {layout['HARTS']}")
    require(control == layout["CONTROL_HART"] == 0,
            "the control hart is not hart 0, which the accepted R3 boot "
            "check requires")
    require(number(platform.get("timebase_hz"), "platform.timebase_hz") ==
            layout["TIMEBASE_HZ"], "platform.timebase_hz is not the layout's")
    rings = known(scenario.get("rings", {}), SECTIONS["rings"], "rings")
    inbound = number(rings.get("inbound_bytes"), "rings.inbound_bytes")
    outbound = number(rings.get("outbound_bytes"), "rings.outbound_bytes")
    require(inbound == layout["INBOUND_RING_BYTES"] and
            outbound == layout["OUTBOUND_RING_BYTES"],
            "the ring sizes are not the layout's")
    limits = known(scenario.get("limits", {}), SECTIONS["limits"], "limits")
    for key, constant in (("exit_ceiling", "EXIT_CEILING"),
                          ("run_budget_ticks", "RUN_BUDGET"),
                          ("hart_start_ticks", "HART_START_TICKS"),
                          ("ready_ticks", "READY_TICKS"),
                          ("fail_ack_ticks", "FAIL_ACK_TICKS")):
        require(number(limits.get(key), f"limits.{key}") == layout[constant],
                f"limits.{key} is not the layout's BE_MVP_{constant}")
    domains = scenario.get("domains")
    require(isinstance(domains, list) and len(domains) == DOMAINS,
            f"the scenario does not name exactly {DOMAINS} domains")
    binding = []
    for index, domain in enumerate(domains):
        label = f"domains[{index}]"
        known(domain, fields["domain"], label)
        require(number(domain.get("index"), f"{label}.index") == index,
                f"{label} is out of order")
        require(domain.get("name") == f"G{index}" and
                domain.get("prefix") == f"BE_MVP_G{index}: ",
                f"{label} is not named G{index} with prefix BE_MVP_G{index}: ")
        hart = number(domain.get("hart"), f"{label}.hart")
        require(hart != control and hart < harts,
                f"{label}.hart {hart} is the control hart or not on the "
                f"platform's {harts}")
        vmid = number(domain.get("vmid"), f"{label}.vmid")
        root = number(domain.get("root"), f"{label}.root")
        block = number(domain.get("block"), f"{label}.block")
        window = known(domain.get("window", {}), fields["window"],
                       f"{label}.window")
        gpa = number(window.get("gpa"), f"{label}.window.gpa")
        hpa = number(window.get("hpa"), f"{label}.window.hpa")
        size = number(window.get("bytes"), f"{label}.window.bytes")
        prefix = f"G{index}_"
        require(vmid == layout[prefix + "VMID"] and
                root == layout[prefix + "ROOT_HPA"] and
                block == layout[prefix + "BLOCK_HPA"],
                f"{label}'s VMID, root, or block is not the layout's")
        require(hgatp(vmid, root) == layout[prefix + "HGATP"],
                f"{label}'s hgatp is not the layout's")
        require(gpa == layout["GUEST_GPA"] and hpa == layout[prefix + "HPA"]
                and size == layout["GUEST_BYTES"],
                f"{label}'s window is not the layout's")
        # A v2 scenario's DTBs carry its roles' arguments, so they are its
        # own (gen-dts.py's naming of a variant DTB); check_v2() checks
        # their bootargs.
        dtb = f"mvp-guest-g{index}.dtb" if version == 1 else \
            f"mvp-guest-g{index}-{base or name}.dtb"
        require(domain.get("kernel") == "Image" and domain.get("dtb") == dtb,
                f"{label} does not name the pinned Image and its own DTB")
        require(version != 1 or
                domain.get("bootargs") == dts.guest_bootargs(index),
                f"{label}.bootargs differs from tools/gen-dts.py's, which "
                "the pinned DTBs carry")
        require(domain.get("program") == "/init",
                f"{label}.program is not /init")
        # M7 (planning/mvp-m7-plan.md, D-5): a configuration fact, stated.
        console = domain.get("console_input")
        require(isinstance(console, bool),
                f"{label}.console_input is not true or false")
        binding.append({"index": index, "hart": hart, "vmid": vmid,
                        "root": root, "hgatp": hgatp(vmid, root),
                        "block": block, "gpa": gpa, "hpa": hpa,
                        "bytes": size, "prefix": domain["prefix"],
                        "bootargs": domain.get("bootargs"),
                        "console_input": console})
    first, second = binding
    for key in ("hart", "vmid", "root", "block", "hpa"):
        require(first[key] != second[key],
                f"both domains share their {key}")
    expect = known(scenario.get("expect", {}), fields["expect"], "expect")
    # A v3 or v4 scenario's domain lines are its roles' (check_v3()).
    for key in ("domain_lines", "rejected", "exit_classes")[
            1 if version >= 3 else 0:]:
        require(isinstance(expect.get(key), list) and expect[key] and
                all(isinstance(item, str) and item for item in expect[key]),
                f"expect.{key} is not a list of text")
    require(isinstance(expect.get("counters"), dict),
            "expect.counters is not an object")
    for counter, rule in expect["counters"].items():
        require(isinstance(rule, dict) and set(rule) in ({"exact"},
                                                         {"min", "max"}),
                f"counter {counter} is neither exact nor a range")
    concurrency = expect.get("concurrency", {})
    require(concurrency == {"overlap": "half-of-shorter", "alternations": 8},
            "expect.concurrency is not Q5's floors (half of the shorter "
            "interval, K = 8)")
    names = set()
    variant_keys = {1: VARIANT_KEYS, 2: VARIANT_KEYS_V2,
                    3: VARIANT_KEYS_V3, 4: VARIANT_KEYS_V3,
                    5: VARIANT_KEYS_V3, 6: VARIANT_KEYS_V3}[version]
    for variant in scenario.get("variants", []):
        require(isinstance(variant, dict) and set(variant) <= variant_keys,
                f"variant {variant!r} has unknown keys")
        # A variant's name is an image name and a file name under expect/,
        # as the scenario's is: the scenario's grammar with an interior
        # dot, and not the scenario's own name (row F of the RC3 snapshot
        # reviews, 2026-11-01).
        require(isinstance(variant.get("name"), str) and
                re.fullmatch(VARIANT_NAME, variant["name"]) is not None,
                f"variant name {variant.get('name')!r} is not a short "
                "lower-case name")
        require(variant["name"] != name,
                f"variant {variant['name']} is named like the scenario")
        require(variant["name"] not in names,
                f"variant {variant['name']} appears twice")
        names.add(variant["name"])
        require(("fail" in variant) != bool(variant.get("pass")),
                f"variant {variant['name']} neither passes nor fails")
        require("fail" not in variant or variant["fail"] in CLASSES,
                f"variant {variant['name']} fails with an unknown class")
        require(set(variant.get("toolchains", ())) <= {"gcc", "clang"} and
                variant.get("toolchains"),
                f"variant {variant['name']} names no toolchain")
        # A v3 variant's run budget is the plan's (check_v3()).
        for key, constant in VARIANT_VALUES.items() if version < 3 else ():
            require(key not in variant or
                    number(variant[key], key) == layout[constant],
                    f"variant {variant['name']}'s {key} is not the layout's "
                    f"BE_MVP_{constant}")
        # M9's self-report-flip (planning/mvp-m9-plan.md, D-4): the one
        # variant that names a post-link mutation, one bit of the canary,
        # and its one finding; none where R2 is dropped (Q4).
        require(("mutate" in variant or "findings" in variant) ==
                (variant["name"] == SELF_REPORT_FLIP) and (
                    variant["name"] != SELF_REPORT_FLIP or LOG_R2 and
                    variant.get("pass") is True and
                    variant.get("mutate") == CANARY and
                    variant.get("findings") == [SELF_REPORT_FINDING]),
                f"variant {variant['name']} is not M9's self-report-flip, "
                "one bit of be_mvp_log_canary and its one finding")
        # A v2 variant's hart is the one its DETAIL names (check_v2()).
        if "hart" in variant and version == 1:
            require(number(variant["hart"], "hart") ==
                    layout["VARIANT_HART_START_HART"] and
                    variant.get("domain") == 1,
                    f"variant {variant['name']} does not name the layout's "
                    "absent hart for domain 1")
    check_off_copies(scenario)
    check_negatives(scenario)
    # Q13: M0's platform record stands, so a v2 scenario has no probes.
    require(version == 1 or not scenario.get("probes"),
            "a v2 scenario declares no probe images (M1 plan, Q13)")
    for probe in scenario.get("probes", []):
        require(isinstance(probe, dict) and
                isinstance(probe.get("name"), str) and
                re.fullmatch(PROBE_NAME, probe["name"]),
                f"probe {probe!r} is not named probe-*")
        require(probe["name"] not in names and probe["name"] != name,
                f"probe {probe['name']} is named like another image")
        names.add(probe["name"])
        require(all(line in PROBE_LINES for line in probe.get("lines", ())),
                f"probe {probe['name']} names an unknown line")
    return binding


def off_copies(scenario):
    """The scenario's off copies (OFF_COPY_KEY), in order."""
    return [variant for variant in scenario.get("variants", [])
            if OFF_COPY_KEY in variant]


def own_variants(scenario):
    """The scenario's variants but its off copies, in order."""
    return [variant for variant in scenario.get("variants", [])
            if OFF_COPY_KEY not in variant]


def check_off_copies(scenario):
    """Each off copy names an image of the scenario that is not an off copy,
    is named for it with -off, and declares that image's outcome."""
    name = scenario["name"]
    others = {variant["name"]: variant for variant in own_variants(scenario)}
    plain = ("name", "toolchains", "where", "change", OFF_COPY_KEY)
    for variant in off_copies(scenario):
        source = variant[OFF_COPY_KEY]
        require(source == name or source in others,
                f"off copy {variant['name']} names no image of scenario "
                f"{name}")
        require(variant["name"] == f"{source}-off",
                f"off copy {variant['name']} is not named {source}-off")
        wanted = {"pass": True} if source == name else {
            key: value for key, value in others[source].items()
            if key not in plain}
        got = {key: value for key, value in variant.items()
               if key not in plain}
        require(got == wanted, f"off copy {variant['name']} does not "
                f"declare {source}'s outcome {wanted}")


def off_copy_images(scenario, images):
    """{name: expectation} of each off copy: its image's, under its name; a
    breach image's (M11-7) without the boundary's counts, which an off run
    has none of."""
    copies = {}
    for variant in off_copies(scenario):
        out = dict(copy.deepcopy(images[variant[OFF_COPY_KEY]]),
                   image=variant["name"], toolchains=variant["toolchains"],
                   where=variant["where"], change=variant["change"])
        if "breach" in out:
            out["breach"].pop("counts", None)
        copies[variant["name"]] = out
    return copies


def check_negatives(scenario):
    """Each boundary negative's declaration (NEGATIVE_KEYS): a failing run
    under either the firmware without the extension or a tree the checker
    refuses, never both; its probe 1 but under that firmware; another
    image's identity an image of the scenario; harts 1 and 2 alone, each a
    state; counts for harts 0 to 2 (M11-8: the control hart's own); the
    tree's step where it is not the build's (M11-8); and a boundary failure
    after the BE_MVP:08 lines (M11-8: the control hart's own confine
    refused) under a refused tree with the confine's error and nothing of
    the firmware probe's."""
    names = {scenario["name"]} | {variant["name"] for variant in
                                  scenario.get("variants", [])}
    for variant in scenario.get("variants", []):
        negative = variant.get("negative")
        if negative is None:
            continue
        label = f"negative {variant['name']}"
        require(isinstance(negative, dict) and set(negative) <= NEGATIVE_KEYS
                and "fail" in variant, f"{label} is not a failing run of "
                f"{', '.join(sorted(NEGATIVE_KEYS))}")
        require(("firmware" in negative) != ("refusal" in negative),
                f"{label} names neither or both of its firmware and its "
                f"tree's refusal")
        require(negative.get("firmware", NEGATIVE_FIRMWARE) ==
                NEGATIVE_FIRMWARE, f"{label}'s firmware is not "
                f"{NEGATIVE_FIRMWARE}")
        require(isinstance(negative.get("refusal", "x"), str) and
                negative.get("refusal", "x"), f"{label}'s refusal is empty")
        require(negative.get("probe", 1) in (0, 1) and
                (negative.get("probe", 1) == 1) != ("firmware" in negative),
                f"{label}'s probe is not 0 under the firmware without the "
                f"extension and 1 otherwise")
        require(isinstance(negative.get("error", -1), int) and
                negative.get("error", -1) < 0, f"{label}'s error is not an "
                f"SBI error")
        require(negative.get("identity", variant["name"]) in names,
                f"{label} names no image of the scenario")
        require(isinstance(negative.get("record", True), bool),
                f"{label}'s record is not true or false")
        harts = negative.get("harts", {})
        require(isinstance(harts, dict) and set(harts) <= {"1", "2"} and
                all(state in ("boot", "confined", "never-started")
                    for state in harts.values()),
                f"{label}'s harts are not VS-domain harts' states")
        counts = negative.get("counts", {})
        require(isinstance(counts, dict) and
                set(counts) <= {"0", "1", "2"} and
                all(isinstance(row, dict) and set(row) <= set(COUNT_NAMES)
                    and all(isinstance(value, int) and value > 0
                            for value in row.values())
                    for row in counts.values()),
                f"{label}'s counts are not harts' counts (harts 0 to 2)")
        require(negative.get("control_hart", "boot") in CONTROL_STEPS,
                f"{label}'s tree's step is not one of "
                f"{', '.join(CONTROL_STEPS)}")
        if variant["fail"] == "boundary" and \
                variant.get("after") == "BE_MVP:08":
            require("refusal" in negative and "error" in negative and
                    not {"probe", "identity", "record"} & set(negative),
                    f"{label}, the control hart's refused confine, declares "
                    f"its tree's refusal and the confine's error alone")


def negative_form(out, name, negative):
    """OUT, image NAME's boundary-on expectation, as boundary negative
    NEGATIVE's run (check_negatives()): its section names the negative and
    its declared facts; a boundary failure's BE_MVP:02 shows the probe and
    the identity read, or none, and its DETAIL the read's error or the
    image's own identity."""
    boundary = out["boundary"]
    boundary["negative"] = name
    for key in ("firmware", "refusal", "identity", "record", "counts"):
        if key in negative:
            boundary[key] = copy.deepcopy(negative[key])
    if "control_hart" in negative:
        # M11-8: a tree of another step than the build's (the step-1
        # render boundary-control-absent runs under).
        boundary["control_hart"] = negative["control_hart"]
        boundary["harts"] = boundary_harts(name, out["outcome"],
                                           control=negative["control_hart"])
    if "harts" in negative:
        boundary["harts"] = boundary_harts(name, out["outcome"], {name: dict(
            boundary["harts"], **negative["harts"])},
            boundary["control_hart"])
    if out["outcome"]["fail"] != "boundary":
        return
    if out["outcome"].get("after") == "BE_MVP:08":
        # M11-8: the control hart's own confine refused; the probe and the
        # identity read as the scenario's.
        out["outcome"]["detail_lines"] = [line(
            f"BE_MVP:DETAIL boundary=1 confine={negative['error']}")]
        return
    probe = negative.get("probe", 1)
    read = probe == 1 and "error" not in negative
    entries = []
    for entry in out["control_lines"]:
        if entry["template"].startswith("BE_MVP:02 "):
            entry = line(f"BE_MVP:02 FIRMWARE_PROBED hsm=1 ipi=1 "
                         f"boundary={probe} status=1:{HSM_STOPPED},"
                         f"2:{HSM_STOPPED} started=none "
                         f"identity={'<Z>' if read else 'none'}")
        entries.append(entry)
    out["control_lines"] = entries
    out["outcome"]["detail_lines"] = [line(
        "BE_MVP:DETAIL boundary=1 expected=<Z>" if read else
        f"BE_MVP:DETAIL boundary={probe} word=0 "
        f"error={negative.get('error', 0)}")]


def parse_pairing(text, label):
    """The pairing's TEXT: {run image: the image it is paired with}."""
    pairs = {}
    for number_, entry in enumerate(text.splitlines(), 1):
        entry = entry.strip()
        if not entry or entry.startswith("#"):
            continue
        fields = entry.split()
        require(len(fields) == 2 and fields[0] != fields[1] and
                fields[0] not in pairs,
                f"{label}:{number_}: not one pair of two images")
        pairs[fields[0]] = fields[1]
    return pairs


def read_pairing(path):
    """scenarios/pairing.txt, or no pairs without one."""
    if path is None:
        return {}
    return parse_pairing(pathlib.Path(path).read_text(encoding="utf-8"),
                         path)


def control_state(outcome, control):
    """Hart 0's state when a boundary-on run with OUTCOME ends under a tree
    of step CONTROL: in the boot OpenSBI domain under step 1; under step 2
    in it where the run fails before the barrier or with one of
    CONTROL_BOOT_FAILURES, and confined otherwise (M11-8)."""
    require(control in CONTROL_STEPS, f"the control hart's step {control!r} "
            f"is not one of {', '.join(CONTROL_STEPS)}")
    if control == "boot" or outcome.get("pass"):
        return control
    after = outcome.get("after")
    return "boot" if after in BEFORE_BARRIER or after in \
        CONTROL_BOOT_FAILURES.get(outcome.get("fail"), ()) else "confined"


def boundary_harts(name, outcome, declared=None, control="boot"):
    """Harts 0 to 2's states when a boundary-on run of image NAME ends under
    a tree of step CONTROL: hart 0 by control_state(); harts 1 and 2
    confined after a pass or a failure after BE_MVP:10, started after a
    failure after one of STARTING, never started after a failure before
    the barrier; or the image's own declaration in DECLARED
    (BOUNDARY_HARTS), started only where the rule allows it, and its hart
    0 the rule's."""
    after = None if outcome.get("pass") else outcome.get("after")
    harts = (declared or BOUNDARY_HARTS).get(name)
    if harts is None:
        require(after is None or after == "BE_MVP:10" or
                after in STARTING + BEFORE_BARRIER,
                f"{name}'s failure after {after} is not one whose harts' "
                f"states are decided")
        state = "confined" if after in (None, "BE_MVP:10") else \
            "started" if after in STARTING else "never-started"
        harts = {"1": state, "2": state}
    require("started" not in harts.values() or after in STARTING,
            f"{name} declares a started hart, but its outcome does not fail "
            f"after {', '.join(STARTING)}")
    hart0 = control_state(outcome, control)
    require(harts.get("0", hart0) == hart0,
            f"{name} declares hart 0 {harts.get('0')}, but under a step-"
            f"{CONTROL_STEPS.index(control) + 1} tree its outcome leaves it "
            f"{hart0}")
    return {"0": hart0, "1": harts["1"], "2": harts["2"]}


def boundary_form(image, name, pair, control="boot"):
    """IMAGE, the expectation of image NAME, in its boundary-on form, run
    under the descriptor and tree of image PAIR, a tree of step CONTROL."""
    out = copy.deepcopy(image)
    negative = out.pop("negative", None)
    entries = []
    firmware = 0
    for entry in out["control_lines"]:
        text = entry["template"]
        if text.startswith("BE_MVP:02 "):
            firmware += 1
            entries.append(line(BOUNDARY_FIRMWARE.format(
                stopped=HSM_STOPPED)))
        elif text.startswith("BE_MVP:08 HART_STARTED "):
            require(text.count(" status=0 ") == 1,
                    f"{name}'s BE_MVP:08 {text!r} has no one status")
            entries.append(line(text.replace(" status=0 ", " ")))
        else:
            entries.append(entry)
    require(firmware == 1, f"{name} has no one BE_MVP:02")
    out["control_lines"] = entries
    out["boundary"] = {"control_hart": control, "pair": pair,
                       "record": True, "harts": boundary_harts(
                           name, out["outcome"], control=control)}
    if "breach" in out:
        # M11-7: the hooked hart's counts, each attempt refused as declared.
        out["boundary"]["counts"] = {str(out["breach"]["hart"]): {
            key: value for key, value in out["breach"].pop("counts").items()
            if value}}
    if negative is not None:
        negative_form(out, name, negative)
    if out["outcome"].pop("fallback", False):
        # ring-full (Q-C2, A-2): a confined VS-domain hart prints nothing,
        # so hart 0 reports the first FAIL it drains, of either VS domain,
        # after its terminal :20 as in any post-launch failure; the oracle
        # reads each VS domain's state word, FAILED with the class ring.
        out["log"]["terminal"] = "before-fail"
        out["boundary"]["phase"] = list(range(len(out["domains"])))
        out["change"] += ("; under the physical boundary hart 0 reports "
                          "the first FAIL it drains, of either VS domain")
    return out


def breach_counts(scenario_path, images):
    """Each breach image's commit-record counts (M11-7), from the
    scenario's BREACH_FILE, or for the control hart's (M11-8) its
    BREACH_CONTROL_FILE, by tools/gen-breach.py."""
    hooked = [image for image in images.values() if "breach" in image]
    if not hooked:
        return
    tool = load_tool(BREACH_TOOL, "mvp_gen_breach")
    for image in hooked:
        domain = image["breach"]["domain"]
        path = pathlib.Path(scenario_path).parent / (
            BREACH_CONTROL_FILE if domain == BREACH_CONTROL else BREACH_FILE)
        image["breach"]["counts"] = tool.expected_counts(path, domain)


def apply_boundary(images, scenario, boundary_images, pairing,
                   control="boot"):
    """Each image the build makes boundary-on (its own name, or the image it
    is paired with, in BOUNDARY_IMAGES) in its boundary-on form under trees
    of step CONTROL; an off copy or a probe never."""
    copies = {variant["name"] for variant in off_copies(scenario)}
    probes = {probe["name"] for probe in scenario.get("probes", [])}
    for name in sorted(images):
        pair = pairing.get(name, name)
        if pair not in boundary_images:
            # A boundary negative is a run of the boundary alone.
            if "negative" in images[name]:
                del images[name]
            continue
        require(name not in copies and name not in probes,
                f"{name}, an off copy or a probe, is named boundary-on")
        images[name] = boundary_form(images[name], name, pair, control)


def boundary_self_test(scenario, images):
    """M11-7's forms on the v1 scenario's IMAGES: the boundary-on BE_MVP:02
    and BE_MVP:08 lines and the boundary section, by outcome; the pairing;
    the off copies; and each refusal. Returns (cases, failures)."""
    failures = []
    identity = "c2" * 32
    pairs = {"payload": "two-guests"}
    on = copy.deepcopy(images)
    apply_boundary(on, scenario, {"two-guests"}, pairs)
    # Every image with a descriptor of its own on, as the build has it.
    named = {"two-guests", "exit-budget", "run-timeout", "ring-full",
             "hart-start", "init-exit", "rdcycle", "sbi-time", "hostile",
             "two-guests-shell"}
    every = copy.deepcopy(images)
    apply_boundary(every, scenario, named, pairs)

    def matches(entry, text):
        return re.fullmatch(entry["regex"], text) is not None

    def tagged(image, tag):
        return [entry for entry in image["control_lines"]
                if entry["template"].startswith(tag)]

    firmware = tagged(on["two-guests"], "BE_MVP:02 ")
    started = tagged(on["two-guests"], "BE_MVP:08 ")
    checks = [
        ("the scenario image's BE_MVP:02 in its on form", len(firmware) == 1
         and matches(firmware[0], "BE_MVP:02 FIRMWARE_PROBED hsm=1 ipi=1 "
                     f"boundary=1 status=1:1,2:1 started=none "
                     f"identity={identity}")),
        ("no identity, no on-form BE_MVP:02", not matches(
            firmware[0], "BE_MVP:02 FIRMWARE_PROBED hsm=1 ipi=1 boundary=1 "
            "status=1:1,2:1 started=none identity=none")),
        ("an off-form BE_MVP:02 refused", not matches(
            firmware[0], "BE_MVP:02 FIRMWARE_PROBED hsm=1 ipi=1 "
            "status=1:1,2:1,3:1,4:1,5:1,6:1,7:1 started=none")),
        ("each BE_MVP:08 without its status", len(started) == 2 and all(
            " status=" not in entry["template"] for entry in started) and
         matches(started[0], "BE_MVP:08 HART_STARTED hart=1 domain=0 "
                 "result=0 ticks=0x2c26") and not matches(
             started[0], "BE_MVP:08 HART_STARTED hart=1 domain=0 result=0 "
             "status=0 ticks=0x2c26")),
        ("the scenario image's section", on["two-guests"]["boundary"] == {
            "control_hart": "boot", "pair": "two-guests", "record": True,
            "harts": {"0": "boot", "1": "confined", "2": "confined"}}),
        ("payload paired, its harts never started",
         on["payload"]["boundary"]["pair"] == "two-guests" and
         on["payload"]["boundary"]["harts"] == {
             "0": "boot", "1": "never-started", "2": "never-started"}),
        ("an image not named stays off", "boundary" not in on["ring-full"]
         and on["ring-full"] == images["ring-full"]),
        ("the off copy is its image's, off", "boundary" not in on[
            "two-guests-off"] and {key: value for key, value in on[
                "two-guests-off"].items() if key not in (
                    "image", "toolchains", "where", "change")} == {
            key: value for key, value in images["two-guests"].items()
            if key not in ("image", "toolchains", "where", "change")}),
        ("hart-start's hart 1 started, hart 2 never",
         boundary_harts("hart-start", images["hart-start"]["outcome"]) == {
             "0": "boot", "1": "started", "2": "never-started"}),
        ("a failure after BE_MVP:10 confines both",
         boundary_harts("ring-full", images["ring-full"]["outcome"]) == {
             "0": "boot", "1": "confined", "2": "confined"}),
        ("run-timeout's, after BE_MVP:07, starts both",
         boundary_harts("run-timeout", images["run-timeout"]["outcome"])
         == {"0": "boot", "1": "started", "2": "started"} and every[
             "run-timeout"]["boundary"]["harts"]["2"] == "started"),
        ("a failure after BE_MVP:08 or :09 starts both", all(
            boundary_harts("x", {"fail": "hart-ready", "after": after}) == {
                "0": "boot", "1": "started", "2": "started"}
            for after in ("BE_MVP:08", "BE_MVP:09"))),
        ("a failure at BE_MVP:19's gate starts neither",
         boundary_harts("x", {"fail": "measurement", "after": "BE_MVP:19"})
         == {"0": "boot", "1": "never-started", "2": "never-started"}),
        ("ring-full on: no fallback, its terminal :20 before the FAIL, "
         "both state words read", "fallback" not in every["ring-full"][
             "outcome"] and every["ring-full"]["log"]["terminal"] ==
         "before-fail" and every["ring-full"]["boundary"]["phase"] ==
         [0, 1] and "either VS domain" in every["ring-full"]["change"] and
         images["ring-full"]["outcome"]["fallback"]),
        ("ring-full-off is ring-full's, off, with its fallback",
         "boundary" not in every["ring-full-off"] and
         every["ring-full-off"]["outcome"] == images["ring-full"]["outcome"]
         and every["ring-full-off"]["log"]["terminal"] == "none"),
        ("the rows without the boundary stay off", all(
            "boundary" not in every[name] for name in (
                "no-sstc", "firmware-version", "shim-rule",
                "two-guests-off"))),
        ("every descriptor image on", all(
            every[name]["boundary"]["pair"] == name for name in named)),
    ]
    # M11-7's boundary negatives, each a run of two-guests' on image.
    negatives = [variant["name"] for variant in scenario["variants"]
                 if "negative" in variant]
    neg = copy.deepcopy(images)
    apply_boundary(neg, scenario, {"two-guests"}, dict.fromkeys(
        negatives, "two-guests"))
    off_only = copy.deepcopy(images)
    apply_boundary(off_only, scenario, set(), {})

    def section(name):
        return neg[name]["boundary"]

    def detail(name):
        return [entry["template"] for entry in
                neg[name]["outcome"].get("detail_lines", [])]
    checks += [
        ("the negatives: each a run of two-guests' on image", len(
            negatives) == 12 and all(
                section(name)["pair"] == "two-guests" and
                section(name)["negative"] == name and
                "negative" not in neg[name] for name in negatives)),
        ("boundary-absent: no extension, under the other firmware",
         matches(tagged(neg["boundary-absent"], "BE_MVP:02 ")[0],
                 "BE_MVP:02 FIRMWARE_PROBED hsm=1 ipi=1 boundary=0 "
                 "status=1:1,2:1 started=none identity=none") and
         detail("boundary-absent") == [
             "BE_MVP:DETAIL boundary=0 word=0 error=0"] and
         section("boundary-absent")["firmware"] == "no-boundary" and
         "refusal" not in section("boundary-absent") and
         section("boundary-absent")["harts"] == {
             "0": "boot", "1": "never-started", "2": "never-started"}),
        ("boundary-no-identity: the read's error, no digest, its refusal",
         detail("boundary-no-identity") == [
             "BE_MVP:DETAIL boundary=1 word=0 error=-2"] and
         section("boundary-no-identity")["record"] is False and
         section("boundary-no-identity")["refusal"] == "FDT lacks "
         "/chosen/opensbi-domains:config-digest"),
        ("boundary-identity: another image's identity read, the DETAIL the "
         "image's own", matches(tagged(neg["boundary-identity"],
                                       "BE_MVP:02 ")[0],
                                "BE_MVP:02 FIRMWARE_PROBED hsm=1 ipi=1 "
                                f"boundary=1 status=1:1,2:1 started=none "
                                f"identity={identity}") and
         detail("boundary-identity") == [
             "BE_MVP:DETAIL boundary=1 expected=<Z>"] and
         section("boundary-identity")["identity"] == "two-guests-shell"),
        ("the refused confines: both harts boot, the scenario's BE_MVP:02",
         all(section(name)["harts"] == {"0": "boot", "1": "boot",
                                        "2": "boot"} and
             tagged(neg[name], "BE_MVP:02 ") == tagged(
                 on["two-guests"], "BE_MVP:02 ") and not detail(name)
             for name in ("boundary-two-narrow", "boundary-wrong-boot",
                          "boundary-no-list"))),
        ("boundary-no-window: hart 1's one PMP fault, both confined",
         section("boundary-no-window")["counts"] == {
             "1": {"pmp_faults": 1}} and
         section("boundary-no-window")["harts"] == {
             "0": "boot", "1": "confined", "2": "confined"}),
        ("a negative without the boundary is no run", not any(
            name in off_only for name in negatives)),
    ]
    # M11-8: the same under step 2's trees, the control hart confined by
    # its own call where its boot code does not end the run.
    second = copy.deepcopy(images)
    apply_boundary(second, scenario, named, pairs, "confined")
    neg2 = copy.deepcopy(images)
    apply_boundary(neg2, scenario, {"two-guests"}, dict.fromkeys(
        negatives, "two-guests"), "confined")

    def states(image, name):
        return image[name]["boundary"]["harts"]
    checks += [
        ("step 2: the scenario image's section", second["two-guests"][
            "boundary"] == {"control_hart": "confined", "pair": "two-guests",
                            "record": True, "harts": {
                                "0": "confined", "1": "confined",
                                "2": "confined"}}),
        ("step 2: the lines as step 1's", all(
            second[name]["control_lines"] == every[name]["control_lines"]
            and second[name]["outcome"] == every[name]["outcome"]
            for name in named)),
        ("step 2: payload, a failure before the barrier, hart 0 boot",
         states(second, "payload") == {"0": "boot", "1": "never-started",
                                       "2": "never-started"}),
        ("step 2: hart-start, its boot code's failure, hart 0 boot",
         states(second, "hart-start") == {"0": "boot", "1": "started",
                                          "2": "never-started"}),
        ("step 2: run-timeout, from the confined phase",
         states(second, "run-timeout") == {"0": "confined", "1": "started",
                                           "2": "started"}),
        ("step 2: a failure after BE_MVP:10, all three confined",
         all(states(second, name) == {"0": "confined", "1": "confined",
                                      "2": "confined"}
             for name in ("exit-budget", "ring-full", "init-exit",
                          "rdcycle"))),
        ("step 2: the control hart's refused confine, after the :08 lines",
         boundary_harts("x", {"fail": "boundary", "after": "BE_MVP:08"},
                        control="confined") == {
                            "0": "boot", "1": "started", "2": "started"}),
        ("step 2: a hart-ready failure, hart 0 confined", all(
            boundary_harts("x", {"fail": "hart-ready", "after": after},
                           control="confined") == {
                               "0": "confined", "1": "started",
                               "2": "started"}
            for after in ("BE_MVP:08", "BE_MVP:09"))),
        ("step 2: a failure at BE_MVP:19's gate, hart 0 boot",
         boundary_harts("x", {"fail": "measurement", "after": "BE_MVP:19"},
                        control="confined") == {
                            "0": "boot", "1": "never-started",
                            "2": "never-started"}),
        ("step 2: the negatives' trees name step 2 but the step-1 render's",
         all(neg2[name]["boundary"]["control_hart"] == (
             "boot" if name == "boundary-control-absent" else "confined")
             for name in negatives)),
        ("step 2: the probe negatives, hart 0 boot", all(
            states(neg2, name)["0"] == "boot" for name in (
                "boundary-absent", "boundary-no-identity",
                "boundary-identity"))),
        ("step 2: a VS-domain hart's refused confine, hart 0 confined", all(
            states(neg2, name) == {"0": "confined", "1": "boot", "2": "boot"}
            for name in ("boundary-two-narrow", "boundary-wrong-boot",
                         "boundary-no-list"))),
        ("step 2: boundary-no-window, all three confined",
         states(neg2, "boundary-no-window") == {
             "0": "confined", "1": "confined", "2": "confined"}),
        ("step 2: the control hart's refused confines, hart 0 boot, the "
         "VS-domain harts started, its error, the scenario's BE_MVP:02",
         all(states(neg2, name) == {"0": "boot", "1": "started",
                                    "2": "started"} and
             [entry["template"] for entry in neg2[name]["outcome"][
                 "detail_lines"]] == ["BE_MVP:DETAIL boundary=1 confine=-4"]
             and tagged(neg2[name], "BE_MVP:02 ") == tagged(
                 second["two-guests"], "BE_MVP:02 ") and
             neg2[name]["control_lines"] == second["two-guests"][
                 "control_lines"]
             for name in ("boundary-control-absent",
                          "boundary-control-no-list",
                          "boundary-control-wrong-boot",
                          "boundary-control-two-narrow"))),
        ("step 2: boundary-control-no-mailbox, hart 0 confined with its one "
         "PMP fault, no DETAIL",
         states(neg2, "boundary-control-no-mailbox") == {
             "0": "confined", "1": "started", "2": "started"} and
         neg2["boundary-control-no-mailbox"]["boundary"]["counts"] == {
             "0": {"pmp_faults": 1}} and
         "detail_lines" not in neg2["boundary-control-no-mailbox"][
             "outcome"]),
    ]
    refusals = []

    def refused(label, call, reason):
        try:
            call()
        except ScenarioError as error:
            refusals.append((label, reason in str(error)))
            return
        refusals.append((label, False))

    refused("a failure after a marker the rule does not decide",
            lambda: boundary_harts("x", {"fail": "ring",
                                         "after": "BE_MVP:11"}),
            "is not one whose harts' states are decided")
    for label, outcome in (
            ("a passing outcome", {"pass": True}),
            ("a failure after BE_MVP:10", {"fail": "ring",
                                           "after": "BE_MVP:10"}),
            ("a failure before the barrier", {"fail": "payload",
                                              "after": "BE_MVP:03"})):
        refused(f"a started hart declared for {label}",
                lambda outcome=outcome: boundary_harts(
                    "x", outcome, {"x": {"0": "boot", "1": "started",
                                         "2": "confined"}}),
                "declares a started hart")
    refused("hart 0 declared confined under a step-1 tree",
            lambda: boundary_harts("x", {"pass": True}, {"x": {
                "0": "confined", "1": "confined", "2": "confined"}}),
            "under a step-1 tree its outcome leaves it boot")
    refused("hart 0 declared boot where step 2 confines it",
            lambda: boundary_harts("x", {"pass": True}, {"x": {
                "0": "boot", "1": "confined", "2": "confined"}}, "confined"),
            "under a step-2 tree its outcome leaves it confined")
    refused("hart 0 declared confined where its boot code fails",
            lambda: boundary_harts("x", {"fail": "hart-start",
                                         "after": "BE_MVP:07"}, {"x": {
                "0": "confined", "1": "started", "2": "never-started"}},
                "confined"), "its outcome leaves it boot")
    refused("a step that is neither", lambda: boundary_harts(
        "x", {"pass": True}, control="parked"), "is not one of")
    refused("an off copy named on", lambda: apply_boundary(
        copy.deepcopy(images), scenario, {"two-guests-off"}, {}),
        "an off copy or a probe")
    refused("a probe named on", lambda: apply_boundary(
        copy.deepcopy(images), scenario, {"probe-platform"}, {}),
        "an off copy or a probe")
    for label, text, reason in (
            ("a pairing line of three images", "payload two-guests x\n",
             "not one pair"),
            ("an image paired with itself", "payload payload\n",
             "not one pair"),
            ("an image paired twice", "payload two-guests\n"
             "payload anchor\n", "not one pair")):
        refused(label, lambda: parse_pairing(text, "pairing"), reason)
    for label, edit, reason in (
            ("an off copy of no image", {"off_copy_of": "nothing"},
             "names no image"),
            ("an off copy not named for its image",
             {"name": "two-guests-copy"}, "is not named"),
            ("an off copy with another outcome",
             {"pass": None, "fail": "boot", "after": "none"},
             "does not declare")):
        mutated = copy.deepcopy(scenario)
        entry = next(variant for variant in mutated["variants"]
                     if OFF_COPY_KEY in variant)
        for key, value in edit.items():
            if value is None:
                entry.pop(key)
            else:
                entry[key] = value
        refused(label, lambda: check_off_copies(mutated), reason)
    for label, edit, reason in (
            ("a negative under both the other firmware and a refused tree",
             {"firmware": "no-boundary"}, "neither or both"),
            ("a negative's other firmware unknown", {
                "firmware": "earlier", "refusal": None}, "firmware is not"),
            ("a probe of 0 under its own tree", {"probe": 0},
             "probe is not 0"),
            ("an unknown key", {"tree": "x"}, "is not a failing run"),
            ("an empty refusal", {"refusal": ""}, "refusal is empty"),
            ("an error that is not an SBI error", {"error": 2},
             "is not an SBI error"),
            ("another scenario's image", {"identity": "anchor"},
             "names no image"),
            ("a record neither true nor false", {"record": 1},
             "is not true or false"),
            ("hart 0's state", {"harts": {"0": "confined"}},
             "harts' states"),
            ("a started hart declared", {"harts": {"1": "started"}},
             "harts' states"),
            ("a count of zero", {"counts": {"1": {"pmp_faults": 0}}},
             "harts' counts"),
            ("an unknown count", {"counts": {"1": {"denied": 1}}},
             "harts' counts"),
            ("a count of hart 3", {"counts": {"3": {"pmp_faults": 1}}},
             "harts' counts"),
            ("a tree's step that is neither", {"control_hart": "parked"},
             "tree's step is not one of")):
        mutated = copy.deepcopy(scenario)
        entry = next(variant for variant in mutated["variants"]
                     if variant["name"] == "boundary-identity")
        for key, value in edit.items():
            if value is None:
                entry["negative"].pop(key)
            else:
                entry["negative"][key] = value
        refused(label, lambda: check_negatives(mutated), reason)
    mutated = copy.deepcopy(scenario)
    entry = next(variant for variant in mutated["variants"]
                 if variant["name"] == "boundary-identity")
    entry.pop("fail")
    entry["pass"] = True
    refused("a negative that passes", lambda: check_negatives(mutated),
            "is not a failing run")
    # M11-8: the control hart's refused confine declares its error, and
    # nothing of the firmware probe's.
    for label, edit in (
            ("the control hart's refused confine without its error",
             {"error": None}),
            ("the control hart's refused confine with an identity",
             {"identity": "two-guests-shell"}),
            ("the control hart's refused confine with the probe's field",
             {"probe": 1})):
        mutated = copy.deepcopy(scenario)
        entry = next(variant for variant in mutated["variants"]
                     if variant["name"] == "boundary-control-no-list")
        for key, value in edit.items():
            if value is None:
                entry["negative"].pop(key)
            else:
                entry["negative"][key] = value
        refused(label, lambda: check_negatives(mutated),
                "declares its tree's refusal and the confine's error alone")
    for label, ok in checks + refusals:
        if not ok:
            failures.append(f"boundary: {label}")
    return len(checks) + len(refusals), failures


def policy_input(scenario_path, scenario, policy, negative=None):
    """A v2 scenario's policy (its .te file, beside it) and, for NEGATIVE,
    the scenario and policy of that build-time negative image (negatives/
    NEGATIVE.json, as tools/policy-check.py applies it)."""
    directory = pathlib.Path(scenario_path).parent
    name = scenario.get("policy")
    require(isinstance(name, str) and
            re.fullmatch(r"[a-z0-9][a-z0-9-]*\.te", name) is not None,
            "policy does not name a .te file beside the scenario")
    policy_bytes = (directory / name).read_bytes()
    if negative is not None:
        scenario, policy_bytes, _ = policy.negative(directory, negative,
                                                    scenario, policy_bytes)
    return scenario, policy_bytes


def test_input(scenario_path, scenario, policy, policy_bytes, test,
               negative=None):
    """--test TEST (planning/mvp-m18-design.md, 5.3): a v6 scenario's test
    scenario, a configuration of its own named SCENARIO-TEST, whose edits
    tools/policy-check.py's test_applied() applies; and its record, the
    edit file's name and SHA-256. (scenario, policy bytes, record)."""
    require(version_of(scenario) == 6 and negative is None, "--test names "
            "a v6 scenario's test scenario, without --negative")
    directory = pathlib.Path(scenario_path).parent
    scenario, policy_bytes = policy.test_applied(directory, test, scenario,
                                                 policy_bytes)
    file = f"test-scenarios/{test}.json"
    return scenario, policy_bytes, {"file": file, "sha256": hashlib.sha256(
        (directory / file).read_bytes()).hexdigest()}


def test_images(images, base, record):
    """A test scenario's expectations: each names its scenario, BASE, from
    whose file it is made and whose descriptor, trees, and tables it runs
    under, and the test's RECORD. Returns the pairs, {image: BASE}."""
    for image in images.values():
        image.update(scenario=base, test=record)
    return {name: base for name in images}


def v4_input(scenario_path, scenario, policy, platform, negative=None):
    """A v4 scenario's policy and platform description and, for NEGATIVE,
    those of that build-time negative image: tools/policy-check.py's
    negative_applied(), whose edit of the description edits a copy of it."""
    scenario, policy_bytes = policy_input(scenario_path, scenario, policy)
    if negative is not None:
        scenario, policy_bytes, platform, _ = policy.negative_applied(
            pathlib.Path(scenario_path).parent, negative, scenario,
            policy_bytes, platform)
    return scenario, policy_bytes, platform


def unit_layout(layout, layout_path, dts):
    """LAYOUT with src/mvp-unit-layout.h's UNIT_ constants, as
    tools/gen-dts.py reads and checks them for io-service's trees."""
    try:
        return dts.with_unit(layout, dts.unit_text(layout_path))
    except (dts.LayoutError, OSError) as error:
        raise ScenarioError(f"mvp-unit-layout.h: {error}") from None


def platform_of(policy, path, version):
    """--platform's description, parsed: a v4 scenario's, and none other's
    (tools/policy-check.py's load_platform())."""
    require((path is None) == (version != 4), "--platform names a v4 "
            "scenario's platform description, and no other scenario takes one")
    return None if path is None else policy.load_platform(
        pathlib.Path(path).read_bytes())


def policy_check(policy, scenario, policy_bytes, layout, platform=None):
    """tools/policy-check.py's analyses, before anything else: the
    authority report, or why the configuration must not be sealed (security
    model v1, Part 4), in which case nothing is written."""
    try:
        report = policy.analyze(scenario, policy_bytes, layout, platform)
    except (ValueError, KeyError, TypeError, AttributeError) as error:
        raise ScenarioError(f"the policy check refuses the scenario: "
                            f"{error}") from None
    problems = policy.problems(report)
    require(not problems, "the policy check fails, so no header: " +
            "; ".join(problems))
    return report


def denied_accesses(deny, label):
    """A domain's denied accesses, [(access, GPA)], in the init's order."""
    require(isinstance(deny, list) and all(
        isinstance(entry, dict) and set(entry) == {"access", "gpa"}
        for entry in deny), f"{label}.deny is not a list of access and gpa")
    for entry in deny:
        require(entry["access"] in CAUSES, f"{label}.deny names "
                f"{entry['access']!r}, not a load or a store (Q3)")
    return [(entry["access"], number(entry["gpa"], f"{label}.deny gpa"))
            for entry in deny]


def pte(hpa, flags):
    return (hpa >> 12) << 10 | flags


def check_v2(scenario, layout, dts, binding, report, policy):
    """M1's rules (planning/mvp-m1-plan.md, "Scenarios and the harness"),
    after the policy check: the sealed channel record, each domain's role,
    window rights, bootargs, and denials, the accepted exits, the expected
    denials and report, and the variants; return what the header and the
    expectations add to M0's."""
    expect = scenario["expect"]
    channels = scenario["channels"]
    require(len(channels) == 1 == layout.get("CHANNELS_MAX"),
            "the scenario does not declare exactly one channel, the "
            "layout's BE_MVP_CHANNELS_MAX")
    channel = channels[0]
    page = [item for item in scenario["objects"]
            if item["name"] == channel["object"]][0]
    record = {"gpa": number(channel["gpa"], "the channel's gpa"),
              "hpa": number(page["hpa"], "the channel page's hpa"),
              "bytes": number(page["bytes"], "the channel page's bytes")}
    require(record == Q1_CHANNEL and all(
        layout.get(f"CHANNEL_{key.upper()}") == value
        for key, value in Q1_CHANNEL.items()), "the channel page is not "
        "Q1's, which the layout's BE_MVP_CHANNEL_* name")
    indices = {domain["name"]: domain["index"]
               for domain in scenario["domains"]}
    ends = {role: indices.get(channel[role]) for role in CHANNEL_RIGHTS}
    for role, rights in CHANNEL_RIGHTS.items():
        require(channel[f"{role}_rights"] == rights,
                f"the channel's {role}_rights are not {' '.join(rights)}, "
                "which M1-2's channel check admits")
    require(all(f"G{index}_LEVEL0_HPA" in layout for index in range(DOMAINS)),
            "the layout names no level-0 page in each pool")
    # Each endpoint's leaf from the report's derived flags (map V U A, read
    # R, write W D): the flags the CHANNEL_CHECKED line shows.
    flags = {grant["subject"]: int(grant["derived"]["flags"], 16)
             for grant in report["grants"]
             if grant["object"] == page["name"] and
             grant["class"] == "memory"}
    leaves = {role: pte(record["hpa"], flags[channel[role]])
              for role in CHANNEL_RIGHTS}
    roles, denials, firsts = {}, {}, []
    templates = expect["domain_lines"]
    require(templates.count(BOOTARGS_TEMPLATE) == 1 and
            sum("<bootargs>" in text for text in templates) == 1 and
            sum(text.startswith("MVPINIT 02 ") for text in templates) == 1,
            f"expect.domain_lines does not hold one {BOOTARGS_TEMPLATE!r} "
            "and one MVPINIT 02 line")
    for domain, bound in zip(scenario["domains"], binding):
        index, label = bound["index"], f"domains[{bound['index']}]"
        ended = [name for name, end in ends.items() if end == index]
        require(len(ended) == 1, f"{label} is not one end of "
                f"{channel['name']}")
        role = roles[index] = ended[0]
        require(domain.get("role") == role,
                f"{label}.role is not {role}, its end of {channel['name']}")
        require(domain["window"].get("rights") == WINDOW_RIGHTS,
                f"{label}.window.rights are not read write execute (V4)")
        accesses = denied_accesses(domain.get("deny"), label)
        entries = denials[str(index)] = []
        for seq, (access, gpa) in enumerate(accesses, 1):
            where = f"{label}.deny[{seq - 1}]"
            # Doubleword-aligned, so the access lies in one page; below
            # 2^41, so htval = GPA >> 2 stays below 2^39 (Q4).
            require(gpa % 8 == 0 and gpa >> 2 < 1 << 39,
                    f"{where} is not a doubleword-aligned GPA below 2^41")
            require(not bound["gpa"] <= gpa < bound["gpa"] + bound["bytes"],
                    f"{where} is in its own window, which its root maps")
            on_page = record["gpa"] <= gpa < record["gpa"] + record["bytes"]
            require(not on_page or (access == "store" and role == "reader"),
                    f"{where} is an access the channel page grants")
            entries.append({"seq": seq, "access": access,
                            "kind": "read-only" if on_page else "unmapped",
                            "gpa": f"{gpa:#x}"})
        if entries:
            firsts.append({"domain": index, "hart": bound["hart"],
                           "cause": CAUSES[entries[0]["access"]],
                           "htval": f"{accesses[0][1] >> 2:#x}"})
        try:
            bootargs = dts.guest_bootargs(index, init=dts.role_arguments(
                role, record["gpa"], accesses))
        except ValueError as error:
            raise ScenarioError(f"{label}: {error}") from None
        require(domain.get("bootargs") == bootargs,
                f"{label}.bootargs differs from tools/gen-dts.py's, which "
                "the pinned DTBs carry")
    require(expect.get("denials") == denials, "expect.denials is not each "
            "domain's denied accesses, in order, with the kind the sealed "
            "record gives each")
    exits = expect["exit_classes"] + (["denial"] if firsts else [])
    require(scenario.get("accepted_exits") == exits, "accepted_exits is not "
            "M0's exit classes plus denial, the one denial entry (Q4)")
    require(expect.get("report") == {"grants": len(report["grants"]),
                                     "flows": report["flows"]},
            "expect.report is not the authority report's grants and flows")
    reader = ends["reader"]
    # reader-write: the builder writes W and D into the reader's leaf, so
    # the check walks the reader's flags with write's against its declared
    # leaf.
    widened = flags[channel["reader"]] | policy.FLAGS["write"]
    walked = {"fail": "gstage", "after": "BE_MVP:03", "detail": "channel",
              "domain": reader, "hart": binding[reader]["hart"],
              "walked": f"{pte(record['hpa'], widened):#x}",
              "declared": f"{leaves['reader']:#x}"}
    # no-inject: te-poc without the denial entry; either domain's first
    # denied access ends the run.
    unaccepted = {"fail": "guest-page-fault", "after": "BE_MVP:10",
                  "detail": "domain", "first_fault": firsts,
                  "accepted_exits": [name for name in exits
                                     if name != "denial"]}
    for variant in scenario.get("variants", []):
        if {"walked", "declared"} & set(variant):
            require({key: variant.get(key) for key in walked} == walked,
                    f"variant {variant['name']} is not the reader's leaf "
                    "with W and D refused against its declared leaf")
        if {"first_fault", "accepted_exits"} & set(variant):
            require(firsts and {key: variant.get(key) for key in unaccepted}
                    == unaccepted, f"variant {variant['name']} is not "
                    "te-poc without its denial entry, ended by either "
                    "domain's first denied access")
    return {"channel": dict(record, index=0, writer=ends["writer"],
                            reader=reader, writer_pte=leaves["writer"],
                            reader_pte=leaves["reader"],
                            level0=[layout[f"G{index}_LEVEL0_HPA"]
                                    for index in range(DOMAINS)],
                            config=report["identity"][
                                "configuration_identity"]),
            "roles": roles, "denials": denials, "accepted_exits": exits,
            "report": report,
            "config": report["identity"]["configuration_identity"]}


def management(grants, calls, checked=True):
    """Each domain's management calls (expect.mgmt, or a variant's) with
    the result each gets (planning/mvp-m2-plan.md, Q3, Q14, and "The
    management extension"): another FID is answered not supported on the
    requester's hart, without a request, so hart 0 has no entry for it;
    hart 0 decides the rest, one entry per request (a call's count
    repeats it), numbered per requester: an unknown target an invalid
    parameter, a call without the requester's grant for its function
    denied (when CHECKED), and a terminated target, or a pause of a
    paused one, an invalid state. Each domain's calls in order, domain
    0's first; a declared result the decision does not give is refused.
    Returns hart 0's entries and the domains' final states."""
    require(isinstance(calls, dict) and sorted(calls) == [
        str(index) for index in range(DOMAINS)] and all(
        isinstance(rows, list) for rows in calls.values()),
        "expect.mgmt is not each domain's management calls")
    allowed = {(grant["from"], grant["to"]): grant["permissions"]
               for grant in grants}
    states, out = ["running"] * DOMAINS, {}
    for domain in sorted(calls):
        rows = out[domain] = []
        for call in calls[domain]:
            require(isinstance(call, dict) and {"fid", "target", "result"}
                    <= set(call) <= {"fid", "target", "result", "count"}
                    and all(type(value) is int for value in call.values())
                    and call.get("count", 1) >= 1, f"management call "
                    f"{call!r} is not a FID, a target, a result, and a count")
            fid, target, name = call["fid"], call["target"], MGMT_FIDS.get(
                call["fid"])
            for _ in range(call.get("count", 1)):
                if name is None:
                    result = SBI_NOT_SUPPORTED
                elif not 0 <= target < DOMAINS:
                    result = SBI_INVALID_PARAM
                elif checked and name not in allowed.get(
                        (int(domain), target), ()):
                    result = SBI_DENIED
                elif states[target] == "terminated" or (
                        name == "pause" and states[target] == "paused"):
                    result = SBI_INVALID_STATE
                else:
                    result = SBI_SUCCESS
                    states[target] = {"pause": "paused",
                                      "terminate": "terminated"}[name]
                require(result == call["result"], f"domain {domain}'s call "
                        f"{name or fid} of {target} gets {result} " + (
                            "on its own hart, without a request" if name is
                            None else "from hart 0's decision") +
                        f" (Q3, Q14), not {call['result']}")
                if name is not None:
                    rows.append({"seq": len(rows) + 1, "fid": fid,
                                 "fid_name": name, "target": target,
                                 "result": result, "target_state":
                                 states[target] if result == SBI_SUCCESS
                                 else "-"})
    return out, states


def denials_of(domains, binding, pages):
    """Each domain's window rights (V4) and denied accesses, and each
    access's entry, its kind the one its page's leaf gives (check_v3()'s
    rules, which check_v6() shares); returns the entries and accesses."""
    denials, accesses = {}, []
    for domain, bound in zip(domains, binding):
        index, label = bound["index"], f"domains[{bound['index']}]"
        require(domain["window"].get("rights") == WINDOW_RIGHTS,
                f"{label}.window.rights are not read write execute (V4)")
        accesses.append(denied_accesses(domain.get("deny"), label))
        entries = denials[str(index)] = []
        for seq, (access, gpa) in enumerate(accesses[-1], 1):
            where = f"{label}.deny[{seq - 1}]"
            require(gpa % 8 == 0 and gpa >> 2 < 1 << 39,
                    f"{where} is not a doubleword-aligned GPA below 2^41")
            require(not bound["gpa"] <= gpa < bound["gpa"] + bound["bytes"],
                    f"{where} is in its own window, which its root maps")
            held = next((page["rights"][index] for page in pages
                         if page["gpa"] <= gpa < page["gpa"] + page["bytes"]),
                        [])
            require(not held or access == "store" and "write" not in held,
                    f"{where} is an access its page's leaf grants")
            entries.append({"seq": seq, "access": access, "kind":
                            "read-only" if held else "unmapped",
                            "gpa": f"{gpa:#x}"})
    return denials, accesses


def check_v3(scenario, layout, dts, binding, report, policy):
    """M2's rules (planning/mvp-m2-plan.md, "Scenarios and the harness"),
    after the policy check: the pages with the rights the page check
    admits and their leaves (Q1); one host and one protected domain, their
    window rights, bootargs, and denials; the secret (Q5); the measured
    domain, whose launch records end with the secret page (Q7, M9); the
    management calls against hart 0's decision (Q3, Q14); the requests and their HMAC-SHA-256 digests
    (Q6, Q8); the accepted exits; the expected report; and the four
    runtime negatives; return what the header and the expectations add to
    M0's."""
    expect, domains = scenario["expect"], scenario["domains"]
    roles = [domain.get("role") for domain in domains]
    require(sorted(map(str, roles)) == ["host", "prot"],
            "the domains' roles are not host and prot (Guest software)")
    host, prot = roles.index("host"), roles.index("prot")
    require(all(f"G{index}_LEVEL0_HPA" in layout for index in range(DOMAINS)),
            "the layout names no level-0 page in each pool")
    # Each leaf from the report's derived flags (map V U A, read R, write
    # W D), as the PAGE_CHECKED line shows it.
    flags = {(grant["subject"], grant["object"]): int(
        grant["derived"]["flags"], 16) for grant in report["grants"]
        if grant["derived"]}
    pages = []
    for page in scenario["pages"]:
        ends = {end: page[end] for end in ("writer", "reader") if end in page}
        rights = [PAGE_RIGHTS[page["kind"]].get(next(
            (end for end, at in ends.items() if at == index), ""), [])
            for index in range(DOMAINS)]
        require(page["rights"] == rights, f"pages[{page['index']}]'s rights "
                f"are not {rights}, which the page check admits (Q1)")
        hpa = number(page["hpa"], "a page's hpa")
        pages.append(dict(ends, index=page["index"], name=page["name"],
                          kind=page["kind"], gpa=number(page["gpa"], "a gpa"),
                          hpa=hpa, bytes=number(page["bytes"], "bytes"),
                          rights=rights, leaves=[pte(hpa, flags[(
                              domains[index]["name"], page["name"])])
                              if rights[index] else None
                              for index in range(DOMAINS)]))
    request, response, secret_page = ([page for page in pages if (
        page["kind"], page.get("writer")) == key] for key in (
        ("channel", host), ("channel", prot), ("secret", None)))
    require(len(request) == len(response) == len(secret_page) == 1 ==
            len(pages) - 2 and secret_page[0]["reader"] == prot,
            "the pages are not the host's request page, the protected "
            "domain's response page, and its secret page (Q1)")
    response, secret_page = response[0], secret_page[0]
    secret = scenario["secret"]
    require(isinstance(secret, dict) and set(secret) == {
        "page", "bytes", "hex"} and secret["page"] == secret_page["index"]
        and number(secret["bytes"], "secret.bytes") == SECRET_BYTES and
        re.fullmatch(r"[0-9a-f]{64}", str(secret["hex"])) is not None,
        "the secret is not Q5's 32 bytes in lower-case hex on the secret "
        "page")
    # The field stays M2's, with Q7's inputs (it is in the manifest
    # identity); since M9 it names the domain whose launch records end
    # with the secret page.
    require(scenario["measurement"] == {"domain": prot, "inputs": [
        "kernel", "dtb", "secret_page", "configuration_identity"]},
        "the measurement is not the protected domain's, over Q7's inputs "
        "in order")
    lines = expect.get("domain_lines")
    require(isinstance(lines, dict) and sorted(lines) == ["host", "prot"]
            and all(isinstance(own, list) and all(
                isinstance(text, str) and text for text in own) and
                own.count(BOOTARGS_TEMPLATE) == 1 and
                sum("<bootargs>" in text for text in own) == 1 and
                sum(text.startswith("MVPINIT 02 ") for text in own) == 1
                for own in lines.values()), "expect.domain_lines is not "
            f"each role's text, with one {BOOTARGS_TEMPLATE!r} and one "
            "MVPINIT 02 line")
    denials, accesses = denials_of(domains, binding, pages)
    for domain, bound in zip(domains, binding):
        index, label = bound["index"], f"domains[{bound['index']}]"
        try:
            bootargs = dts.guest_bootargs(index, init=dts.page_arguments(
                roles[index], [page["gpa"] for page in pages],
                accesses[index]))
        except ValueError as error:
            raise ScenarioError(f"{label}: {error}") from None
        require(domain.get("bootargs") == bootargs,
                f"{label}.bootargs differs from tools/gen-dts.py's, which "
                "the pinned DTBs carry")
    require(expect.get("denials") == denials, "expect.denials is not each "
            "domain's denied accesses, in order, with the kind its leaves "
            "give each")
    exits = expect["exit_classes"] + ["denial", "mgmt"]
    require(scenario.get("accepted_exits") == exits, "accepted_exits is not "
            "M0's exit classes plus denial and mgmt, the denial and the "
            "management entries")
    grants = [dict(grant) for grant in scenario["grants"]]
    mgmt, _ = management(grants, expect.get("mgmt"))
    # A call another FID names is answered on its own hart, one of M0's
    # refused calls; the host is the domain that shuts down.
    local = sum(call.get("count", 1) for call in expect["mgmt"][str(host)]
                if call["fid"] not in MGMT_FIDS)
    require(expect["counters"].get("refused") == {"exact": local},
            f"expect.counters.refused is not exactly the host's {local} "
            "calls answered on its own hart")
    require([(entry["fid_name"], entry["target"]) for entry in mgmt[str(
        host)] if entry["result"] == SBI_SUCCESS] == [
        ("pause", prot), ("terminate", prot)] and not any(
        entry["result"] == SBI_SUCCESS for entry in mgmt[str(prot)]),
        "the host's granted calls are not a pause and then a termination "
        "of the protected domain, or a protected domain's call is granted")
    requests = expect.get("requests")
    require(isinstance(requests, list) and len(requests) > 1 and all(
        isinstance(item, dict) and set(item) - {"timeout"} == {
            "n", "message"} and item.get("timeout", True) is True and
        type(item["n"]) is int and re.fullmatch(
            r"[ -~]{1,64}", str(item["message"])) for item in requests) and [
        item["n"] for item in requests] == list(range(1, len(requests) + 1))
        and ["timeout" in item for item in requests] == [False] * (
            len(requests) - 1) + [True], "expect.requests is not n = 1, 2, "
        "..., each a printable message of at most 64 bytes, the last one "
        "unanswered (Q8)")
    key, messages = bytes.fromhex(secret["hex"]), []
    for item in requests:
        message = item["message"].encode("ascii").ljust(REQUEST_BYTES, b"\0")
        messages.append(dict(n=item["n"], message=item["message"],
                             message_hex=message.hex(), **({"timeout": True}
                             if item.get("timeout") else {"digest": hmac.new(
                                 key, item["n"].to_bytes(8, "little") +
                                 message, hashlib.sha256).hexdigest()})))
    managed = [{key: grant[key] for key in ("subject", "object",
                                            "permissions", "source")}
               for grant in report["grants"] if grant["class"] == "domain"]
    require(expect.get("report") == {"grants": len(report["grants"]),
                                     "flows": report["flows"],
                                     "management": managed},
            "expect.report is not the authority report's grants, flows, "
            "and management grants")
    # The plan's four runtime negatives, as this scenario gives them, and
    # M9's self-report-flip: secret-shared's and response-writable's walked
    # and declared leaves,
    # wrong-measurement's domain, and no-grant-check's budget, calls, and
    # the termination of the host they end in.
    hart = [bound["hart"] for bound in binding]
    expected = {
        "secret-shared": dict(
            fail="gstage", after="BE_MVP:03", detail="page",
            page=secret_page["index"], domain=host, hart=hart[host],
            walked=f"{secret_page['leaves'][prot]:#x}", declared="0x0"),
        "response-writable": dict(
            fail="gstage", after="BE_MVP:03", detail="page",
            page=response["index"], domain=host, hart=hart[host],
            walked=f"{response['leaves'][host] | policy.FLAGS['write']:#x}",
            declared=f"{response['leaves'][host]:#x}"),
        "wrong-measurement": dict(fail="measurement", after="BE_MVP:19",
                                  detail="measurement", domain=prot,
                                  hart=hart[prot]),
        "no-grant-check": dict(fail="run-timeout", after="BE_MVP:10",
                               detail="ticks",
                               run_budget_ticks=MGMT_RUN_BUDGET,
                               terminated={"domain": host, "by": prot})}
    # M9's self-report-flip (planning/mvp-m9-plan.md, D-4), while the image
    # logs R2 (Q4): a complete run of anchor's image with one bit of the
    # canary flipped, and its one finding.
    if LOG_R2:
        expected[SELF_REPORT_FLIP] = {"pass": True, "mutate": CANARY,
                                      "findings": [SELF_REPORT_FINDING]}
    # M11-7 (planning/mvp-m11-plan.md, D-10): the hostile-monitor images,
    # anchor's own run with its hook on each VS domain's hart; M11-8's on
    # the control hart.
    for domain in range(DOMAINS):
        expected[f"breach-g{domain}"] = {"pass": True, "breach": domain}
    expected["breach-c"] = {"pass": True, "breach": BREACH_CONTROL}
    variants = [variant for variant in own_variants(scenario)
                if variant not in console_variants(scenario)]
    require(sorted(variant["name"] for variant in variants) == sorted(
        expected), f"the variants are not the plan's {sorted(expected)}")
    unchecked = None
    for variant in variants:
        name, got = variant["name"], dict(variant)
        if "run_budget_ticks" in got:
            got["run_budget_ticks"] = number(got["run_budget_ticks"],
                                             "run_budget_ticks")
        wanted = expected[name]
        require({key: got.get(key) for key in wanted} == wanted and set(
            got) - set(wanted) - {"name", "toolchains", "where", "change"}
            == ({"mgmt"} if name == "no-grant-check" else set()),
            f"variant {name} is not the plan's, as {wanted}")
        if name == "no-grant-check":
            unchecked, states = management(grants, variant["mgmt"], False)
            require(variant["mgmt"][str(host)] == [] and [
                {key: call[key] for key in call if key != "result"}
                for call in variant["mgmt"][str(prot)]] == [
                {key: call[key] for key in call if key != "result"}
                for call in expect["mgmt"][str(prot)]] and states[host] ==
                "terminated", "variant no-grant-check's calls are not the "
                "protected domain's, ending the host, with none of its own")
    return {"pages": pages, "roles": roles, "host": host, "prot": prot,
            "denials": denials, "accepted_exits": exits, "report": report,
            "config": report["identity"]["configuration_identity"],
            "secret": secret["hex"], "secret_page": secret_page,
            "mgmt": mgmt, "calls": expect["mgmt"], "requests": messages,
            "grants": grants, "unchecked": unchecked,
            "level0": [layout[f"G{index}_LEVEL0_HPA"]
                       for index in range(DOMAINS)]}


# v4's roles (planning/mvp-m15-design.md, 4.11): the served VS domain and
# the I/O service VS domain, the unit's owner.
V4_ROLES = ("served", "service")


def channel_roles(scenario, layout, dts, binding, report, roles, deny=False,
                  base=None):
    """What a v4 and a v5 scenario share (planning/mvp-m15-design.md, 4.3;
    planning/mvp-m16-design.md, 4.3): channel pages alone, each with its
    ends' rights, which the page check admits, and each VS domain's leaf
    (pte() of the report's derived flags); ROLES' domain lines, each with
    one bootargs template and one MVPINIT 02 line; each window read, write,
    and execute; no denied access (a v6 scenario's DENY admits them); and
    the bootargs of tools/gen-dts.py, which the pinned DTBs carry (a test
    scenario's, those of its scenario, BASE). Returns the pages."""
    domains = scenario["domains"]
    flags = {(grant["subject"], grant["object"]): int(
        grant["derived"]["flags"], 16) for grant in report["grants"]
        if grant["derived"]}
    pages = []
    for page in scenario["pages"]:
        ends = {end: page[end] for end in ("writer", "reader") if end in page}
        rights = [PAGE_RIGHTS["channel"].get(next(
            (end for end, at in ends.items() if at == index), ""), [])
            for index in range(DOMAINS)]
        require(page["kind"] == "channel" and page["rights"] == rights,
                f"pages[{page['index']}] is not a channel page with the "
                f"rights {rights}, which the page check admits")
        hpa = number(page["hpa"], "a page's hpa")
        pages.append(dict(ends, index=page["index"], name=page["name"],
                          kind="channel", gpa=number(page["gpa"], "a gpa"),
                          hpa=hpa, bytes=number(page["bytes"], "bytes"),
                          rights=rights, leaves=[pte(hpa, flags[(
                              domains[index]["name"], page["name"])])
                              if rights[index] else None
                              for index in range(DOMAINS)]))
    lines = scenario["expect"].get("domain_lines")
    require(isinstance(lines, dict) and sorted(lines) == sorted(roles)
            and all(isinstance(own, list) and all(
                isinstance(text, str) and text for text in own) and
                own.count(BOOTARGS_TEMPLATE) == 1 and
                sum("<bootargs>" in text for text in own) == 1 and
                sum(text.startswith("MVPINIT 02 ") for text in own) == 1
                for own in lines.values()), "expect.domain_lines is not "
            f"each role's text, with one {BOOTARGS_TEMPLATE!r} and one "
            "MVPINIT 02 line")
    for domain, bound in zip(domains, binding):
        label = f"domains[{bound['index']}]"
        require(domain["window"].get("rights") == WINDOW_RIGHTS and (
            deny or domain.get("deny") == []), f"{label}'s window rights are "
            "not read write execute, or it declares a denied access")
        require(domain.get("bootargs") == dts.values(
            layout, bound["index"], base or scenario["name"])["BOOTARGS"],
            f"{label}.bootargs differs from tools/gen-dts.py's, which the "
            "pinned DTBs carry")
    return pages


def check_v4(scenario, layout, dts, binding, report, policy, platform):
    """M15's rules (planning/mvp-m15-design.md, 4.3 to 4.13), after the
    policy check: check_v3()'s for the served and the I/O service VS
    domain, without a secret, a measurement, requests, or denials; the
    accepted exits with the unit's two; the report's one unit against
    mvp-unit-layout.h; and the state of I32 derived (unit_state())."""
    expect, domains = scenario["expect"], scenario["domains"]
    roles = [domain.get("role") for domain in domains]
    owner = layout["UNIT_OWNER_DOMAIN"]
    served = 1 - owner
    require(roles == list(V4_ROLES) and roles[owner] == V4_ROLES[1],
            "the domains' roles are not served and service, the service the "
            "unit's owner (mvp-unit-layout.h)")
    pages = channel_roles(scenario, layout, dts, binding, report, V4_ROLES)
    lines = expect["domain_lines"]
    require([page.get("writer") for page in pages] == [served, owner],
            "the pages are not the served VS domain's request page and the "
            "I/O service VS domain's response page")
    denials = {str(index): [] for index in range(DOMAINS)}
    require(expect.get("denials") == denials, "expect.denials is not none "
            "for each VS domain")
    exits = expect["exit_classes"] + ["denial", "mgmt", "unit_config",
                                      "unit_file"]
    require(scenario.get("accepted_exits") == exits, "accepted_exits is not "
            "M0's exit classes plus denial, mgmt, unit_config, and unit_file")
    grants = [dict(grant) for grant in scenario["grants"]]
    mgmt, _ = management(grants, expect.get("mgmt"))
    local = sum(call.get("count", 1) for call in expect["mgmt"][str(served)]
                if call["fid"] not in MGMT_FIDS)
    require(expect["counters"].get("refused") == {"exact": local},
            f"expect.counters.refused is not exactly the served VS domain's "
            f"{local} calls answered on its own hart")
    require([(entry["fid_name"], entry["target"]) for entry in mgmt[str(
        served)] if entry["result"] == SBI_SUCCESS] == [
        ("pause", owner), ("terminate", owner)] and not any(
        entry["result"] == SBI_SUCCESS for entry in mgmt[str(owner)]),
        "the served VS domain's granted calls are not a pause and then a "
        "termination of the I/O service VS domain, or the latter's is granted")
    # Each role's MVPINIT 10 lines are its management calls (expect.mgmt), in
    # order, and its one line 15 with pages= names the scenario's two pages
    # (the guest's lines, mvp/guest/mvp-io.c).
    named = f"pages={pages[0]['gpa']:#x},{pages[1]['gpa']:#x} "
    for index, role in enumerate(roles):
        own = lines[role]
        require([text for text in own if text.startswith("MVPINIT 10 ")] ==
                [mgmt_report(call) for call in expect["mgmt"][str(index)]],
                f"expect.domain_lines.{role}'s MVPINIT 10 lines are not its "
                "management calls (expect.mgmt), in order")
        require([named in text for text in own if text.startswith(
            f"MVPINIT 15 IO role={role} pages=")] == [True],
            f"expect.domain_lines.{role} has no one MVPINIT 15 line with "
            "the scenario's pages")
    managed = [{key: grant[key] for key in ("subject", "object",
                                            "permissions", "source")}
               for grant in report["grants"] if grant["class"] == "domain"]
    require(expect.get("report") == {"grants": len(report["grants"]),
                                     "flows": report["flows"],
                                     "management": managed},
            "expect.report is not the authority report's grants, flows, "
            "and management grants")
    # The unit's records as the boot code takes them: BAR0 at the layout's
    # address, GPA equal to HPA, read and write (V R W U A D), in its
    # owner's root; its master's reach the owner's whole window; its
    # routes at one file of the owner's hart. The layout's assertions keep
    # BAR0, the window, and the file's page apart.
    unit, window = (report["units"] + [{}])[0], binding[owner]
    bar = f"{layout['UNIT_BAR_GPA']:#x}"
    leaf = sum(policy.FLAGS[right] for right in ("map", "read", "write"))
    require(len(report["units"]) == 1 and unit["owner_index"] == owner and
            unit["registers"] == [{"base": bar, "gpa": bar, "size": f"{layout[
                'UNIT_BAR_BYTES']:#x}", "rights": ["read", "write"], "root":
                f"G{owner}", "flags": f"{leaf:#x}"}], "the report does not "
            "hold one unit, its owner mvp-unit-layout.h's, whose one "
            "register record is BAR0 at the layout's address, read and write")
    require([[(item["gpa"], item["base"], item["size"], item["rights"])
              for item in master["reach"]] for master in unit["masters"]] ==
            [[(f"{window['gpa']:#x}", f"{window['hpa']:#x}",
               f"{window['bytes']:#x}", ["read", "write"])]],
            "the unit's one master's reach is not its owner's whole window")
    require(len({route["file"] for route in unit["routes"]}) == 1 and all(
        route["hart"] == window["hart"] for route in unit["routes"]),
        "the unit's routes do not end at one interrupt file of its owner's "
        "hart")
    return {"pages": pages, "roles": roles, "host": served, "prot": owner,
            "denials": denials, "accepted_exits": exits, "report": report,
            "config": report["identity"]["configuration_identity"],
            "secret_page": None, "mgmt": mgmt, "calls": expect["mgmt"],
            "requests": [], "grants": grants, "unchecked": None,
            "level0": [layout[f"G{index}_LEVEL0_HPA"]
                       for index in range(DOMAINS)],
            "units": report["units"], "unit": unit_state(
                layout, unit, platform, policy)}


# The kinds' own facts, which the platform description leaves out (its
# 5.2) and the scenario never holds (M15-R16), that unit_state() reads: the
# RISC-V IOMMU 1.0 element's registers; the capabilities that the boot
# code requires (version 1.0, Sv39x4, MSI_FLAT, the debug interface); its
# directory's mode (one level), its contexts' and queue entries' sizes,
# second-stage mode (Sv39x4), and MSI mode (flat); its commands' first
# doublewords (the second is zero): IODIR.INVAL_DDT (DV and the device's
# identity at bit 40 for one device), IOTINVAL.GVMA of every address and
# GSCID, IOFENCE.C; its queues' control bits; and its debug interface's
# GO_BUSY and FAULT. The PCI kind's header words, its writable bits
# (COMMAND's, the cache line, the interrupt line, MSI-X's enable and mask,
# PMCSR's, DevCtl's but its function reset, DevCtl2's end-end prefix
# blocking), its memory decode, a 64-bit memory BAR's type, Express's
# function-reset capability, and an MSI-X entry's vector control. The NVMe
# kind's CSTS and its RDY. The AIA's APLIC registers (domaincfg IE and
# MSI delivery, which reads back with bit 31; a level-high source; setip,
# setie, and the number registers) and an IMSIC file's indirect registers.
IOMMU_REGISTERS = {"CAPABILITIES": 0x0, "DDTP": 0x10, "CQB": 0x18,
                   "CQH": 0x20, "CQT": 0x24, "FQB": 0x28, "FQH": 0x30,
                   "FQT": 0x34, "CQCSR": 0x48, "FQCSR": 0x4c,
                   "TR_IOVA": 0x258, "TR_CTL": 0x260, "TR_RESPONSE": 0x268}
IOMMU_REQUIRED = 0x10 | 1 << 17 | 1 << 22 | 1 << 31
IOMMU_ONE_LEVEL, IOMMU_SV39X4, IOMMU_FLAT, IOMMU_GSCID = 2, 8, 1, 1
IOMMU_DC_BYTES, IOMMU_CQ_ENTRY, IOMMU_FQ_ENTRY = 64, 16, 32
IOMMU_COMMANDS = {"CMD_INVAL_DDT": 0x3, "CMD_INVAL_DEVICE": 0x3 | 1 << 33,
                  "CMD_INVAL_GVMA": 0x81, "CMD_FENCE": 0x2}
IOMMU_BITS = {"DDTP_BUSY": 1 << 4, "QUEUE_ENABLE": 1, "QUEUE_ON": 1 << 16,
              "QUEUE_BUSY": 1 << 17, "CQCSR_ERRORS": 0x700,
              "FQCSR_ERRORS": 0x300, "TC_VALID": 1, "TR_GO_BUSY": 1,
              "TR_FAULT": 1}
PCI_WRITABLE = {0x4: 0x547, 0xc: 0xff, 0x3c: 0xff}
PCI_MEMORY_DECODE, PCI_BAR_MEMORY_64, PCI_FLR_CAPABLE = 0x2, 0x4, 1 << 28
PCI_CAP = {"msix": 0x11, "pm": 0x01, "express": 0x10}
NVME_CSTS = {"CSTS_OFFSET": 0x1c, "CSTS_READY": 0x1}
APLIC = {"DOMAINCFG": 0x104, "DOMAINCFG_READ": 0x80000104, "SOURCECFG": 6,
         "SETIENUM": 0x1edc, "CLRIENUM": 0x1fdc, "CLRIPNUM": 0x1ddc}
IMSIC = {"EIDELIVERY": 0x70, "EITHRESHOLD": 0x72, "EIP0": 0x80,
         "EIE0": 0xc0}
UNIT_STATE_SCHEMA = "be-mvp-unit-state-v1"
UNIT_STATE_FILES = ("mvp-unit-state.h", "unit-state.json")
# The steps' ids in each hart's order (planning/mvp-m15-design.md, 4.8;
# mvp-unit-layout.h's BE_MVP_UNIT_STEP_*), the owner's LEAF once a leaf.
HART0_STEPS = ("DDTP_OFF", "IDENTITY", "BAR_SIZE", "RESET", "BAR_PLACED",
               "COPY", "HOST_COPY", "DECODE", "MODEL", "TABLES", "QUEUES",
               "DDTP", "INVALIDATED", "SOURCES_OFF", "SOURCE_ROUTED")
OWNER_STEPS = ("CHECKED", "FILE", "FILE_CLEARED", "PENDING", "VALID",
               "ENABLED", "FENCED", "LEAF", "MSI", "ARMED", "DECIDED",
               "MASTER")


def unit_state(layout, unit, platform, policy):
    """The state of I32 that io-service's boot code installs and checks
    (planning/mvp-m15-design.md, 4.4, 4.8; section 5), {name: value or
    [values]}: from the report's unit (the sealed records),
    mvp-unit-layout.h, the platform description's facts, and the kinds'
    own above; nothing is read from a machine."""
    devices = {device["name"]: device for device in platform["devices"]}
    files = {item["name"]: item for item in platform["interrupt_files"]}
    function, element = devices[unit["devices"][0]], platform["elements"][0]
    model = devices[element["device"]]
    hosts = [name for name in element["passes"] if name != function["name"]]
    require(len(unit["devices"]) == len(platform["elements"]) == len(
        hosts) == 1 and function["master"]["passes"] == [model["name"]] and
        devices[hosts[0]]["kind"] == function["kind"] == "pci-function",
        "the unit is not one PCI function behind the one element, beside "
        "one other function")

    def page(device, name):
        return int(next(item["base"] for item in device["registers"]
                        if item["name"] == name), 16)

    controls = {item["name"].rsplit(":", 1)[1]: (
        item["extent"], int(item["offset"], 16),
        sum(1 << bit for bit in item["bits"])) for item in function[
            "controls"]}
    caps = {int(item["id"], 16): int(item["offset"], 16)
            for item in function["capabilities"]}
    caps = {name: caps.get(ident) for name, ident in PCI_CAP.items()}
    bars = [item for item in function["registers"] if "placed_by" in item]
    bar = (bars + [{}])[0]
    size, offset = int(bar.get("size", "0"), 16), int(bar.get(
        "placed_by", {}).get("offset", "0"), 16)
    parts = {item["name"]: int(item["offset"], 16)
             for item in bar.get("layout", [])}
    require(len(bars) == 1 and bar["type"] == "memory-64" and bar[
        "placed_by"]["extent"] == "configuration" and 16 <= size == size & -size
        and offset in range(0x10, 0x24, 4) and None not in caps.values() and
        {"message-table", "pending-bits"} <= set(parts),
        "the function is not one 64-bit memory BAR of a power-of-two size, "
        "with its message table and pending bits, and MSI-X, PM, and "
        "Express capabilities")
    require({controls[name][0] for name in ("decode", "bus-master",
                                            "wired-disable",
                                            "function-reset")} ==
            {"configuration"} and controls["controller-enable"][0] == "bar0"
            and controls["decode"][1] == 0x4 and PCI_MEMORY_DECODE &
            controls["decode"][2] and controls["message-enable"][1] ==
            caps["msix"] + 2, "the function's controls are not at the PCI "
            "kind's places, or its controller's enable not in BAR0")
    wired = next(item for item in function["sources"]
                 if item["kind"] == "wired")
    vectors = next(item["vectors"] for item in function["sources"]
                   if item["kind"] == "message")
    route = next(item for item in unit["routes"]
                 if item["source"] == wired["name"])
    file = files[route["file"]]
    reach = unit["masters"][0]["reach"][0]
    gpa, hpa, extent = (int(reach[key], 16) for key in ("gpa", "base", "size"))
    leaf = 1 << 21
    require(not (gpa | hpa | extent) % leaf and gpa >> 30 == (
        gpa + extent - 1) >> 30, "the reach is not whole 2 MiB leaves in "
        "one gigabyte")
    hpas = range(hpa, hpa + extent, leaf)
    tables = {part: layout["UNIT_TABLES_HPA"] + layout[f"UNIT_{part}_OFFSET"]
              for part in ("DDT", "MSI", "CQ", "ROOT", "LEVEL1", "FQ")}
    device = int(function["identities"][model["name"]], 16)
    bir = (offset - 0x10) // 4
    identity = function["identity"]
    command = PCI_MEMORY_DECODE | controls["wired-disable"][2]
    control = controls["message-enable"][2] | vectors - 1
    masks = {**PCI_WRITABLE, offset: ~(size - 1) & 0xfffffff0,
             offset + 4: 0xffffffff, caps["msix"]: 0xc0000000,
             caps["pm"] + 4: 0x0103, caps["express"] + 8: 0x7fff,
             caps["express"] + 0x28: 0x8000}
    source = wired["source"]
    return dict(
        ELEMENT_HPA=page(model, "registers"),
        **{f"REG_{name}": at for name, at in IOMMU_REGISTERS.items()},
        CAPABILITIES_MASK=0xff | IOMMU_REQUIRED, CAPABILITIES=IOMMU_REQUIRED,
        DDTP=tables["DDT"] >> 12 << 10 | IOMMU_ONE_LEVEL,
        CQB=tables["CQ"] >> 12 << 10 | (layout["UNIT_CQ_BYTES"] //
                                        IOMMU_CQ_ENTRY).bit_length() - 2,
        FQB=tables["FQ"] >> 12 << 10 | (layout["UNIT_FQ_BYTES"] //
                                        IOMMU_FQ_ENTRY).bit_length() - 2,
        **IOMMU_BITS, **dict(IOMMU_COMMANDS, CMD_INVAL_DEVICE=IOMMU_COMMANDS[
            "CMD_INVAL_DEVICE"] | device << 40),
        DEVICE_ID=device, DC_OFFSET=device * IOMMU_DC_BYTES,
        DC=[0, IOMMU_SV39X4 << 60 | IOMMU_GSCID << 44 | tables["ROOT"] >> 12,
            0, 0, IOMMU_FLAT << 60 | tables["MSI"] >> 12, 0,
            layout["UNIT_FILE_GPA"] >> 12, 0],
        MSI_PTE=int(file["base"], 16) >> 12 << 10 | 0x7,
        ROOT_INDEX=gpa >> 30, ROOT_ENTRY=pte(tables["LEVEL1"], 0x1),
        LEVEL1_INDEX=gpa >> 21 & 0x1ff, REACH_GPA=gpa, LEAF_BYTES=leaf,
        LEAVES=[pte(at, sum(policy.FLAGS[right] for right in (
            "map",) + tuple(reach["rights"]))) for at in hpas],
        RESPONSES=[pte(at, 0) for at in hpas],
        TR_CTL=IOMMU_BITS["TR_GO_BUSY"] | device << 40,
        FUNCTION_HPA=page(function, "configuration"),
        HOST_HPA=page(devices[hosts[0]], "configuration"),
        CHECKS=[[0x0, 0xffffffff, int(identity["device"], 16) << 16 |
                 int(identity["vendor"], 16)],
                [0x8, 0xffffff00, int(identity["class"], 16) << 8],
                [offset, 0x7, PCI_BAR_MEMORY_64],
                [caps["msix"], 0x7ff00ff, (vectors - 1) << 16 |
                 PCI_CAP["msix"]],
                [caps["msix"] + 4, 0xffffffff, parts["message-table"] | bir],
                [caps["msix"] + 8, 0xffffffff, parts["pending-bits"] | bir],
                [caps["pm"], 0xff, PCI_CAP["pm"]],
                [caps["express"], 0xff, PCI_CAP["express"]],
                [caps["express"] + 4, PCI_FLR_CAPABLE, PCI_FLR_CAPABLE]],
        BAR_OFFSET=offset, BAR_SIZED=~(size - 1) & 0xfffffff0 |
        PCI_BAR_MEMORY_64, BAR_SIZED_HIGH=0xffffffff,
        BAR_CLEARED=PCI_BAR_MEMORY_64,
        BAR_PLACED=layout["UNIT_BAR_GPA"] & 0xffffffff | PCI_BAR_MEMORY_64,
        BAR_PLACED_HIGH=layout["UNIT_BAR_GPA"] >> 32,
        COMMAND_OFFSET=controls["decode"][1], COMMAND=command,
        COMMAND_MASTER=command | controls["bus-master"][2],
        FLR_OFFSET=controls["function-reset"][1],
        FLR=controls["function-reset"][2], MSIX_OFFSET=caps["msix"],
        MSIX_ENABLE=controls["message-enable"][2] << 16,
        MSIX_CONTROL=control, VECTORS=vectors,
        TABLE_OFFSET=parts["message-table"], ENTRY_BYTES=16,
        VECTOR_CONTROL=12, VECTOR_MASKED=1, PBA_OFFSET=parts["pending-bits"],
        PBA_WORDS=(vectors + 31) // 32,
        CC_OFFSET=controls["controller-enable"][1],
        CC_ENABLE=controls["controller-enable"][2], **NVME_CSTS,
        MASKS=[[at // 4, mask] for at, mask in sorted(masks.items())],
        APLIC_HPA=page(devices[wired["delivered_by"]], "registers"),
        **APLIC, SOURCE=source, SOURCECFG_OFFSET=4 * source,
        TARGET_OFFSET=0x3000 + 4 * source, TARGET=file["hart"] << 18 |
        file["guest"] << 12 | route["identity"],
        SETIP_OFFSET=0x1c00 + 4 * (source // 32),
        SETIE_OFFSET=0x1e00 + 4 * (source // 32), SOURCE_BIT=1 << source % 32,
        INACTIVE=[4 * item["source"] for item in model["sources"]
                  if item["kind"] == "wired"],
        VGEIN=file["guest"], IDENTITIES=file["identities"], **IMSIC,
        EI_REGISTERS=(file["identities"] + 64) // 64,
        HART0_STEPS=[layout[f"UNIT_STEP_{name}"] for name in HART0_STEPS],
        OWNER_STEPS=[layout[f"UNIT_STEP_{name}"] for name in OWNER_STEPS
                     for _ in (hpas if name == "LEAF" else (0,))])


def unit_files(name, digest, record, state):
    """{file: text}: STATE as mvp-unit-state.h, a BE_MVP_I32_ literal or
    initializer for each value, which the boot code installs and compares,
    and as unit-state.json, each value in hex, for the offline check."""
    def text(value):
        return f"{value:#x}" if isinstance(value, int) else \
            "{ " + ", ".join(map(text, value)) + " }"

    def hexed(value):
        return text(value) if isinstance(value, int) else list(map(hexed,
                                                                    value))

    lines = ["/* SPDX-License-Identifier: GPL-3.0-only */", "/*",
             " * Generated by mvp/tools/gen-scenario.py; do not edit.",
             f" * Scenario {name}, scenario.json sha256", f" * {digest};",
             f" * platform description {record['name']}, sha256",
             f" * {record['sha256']}:",
             " * the state of I32 that the boot code installs and compares",
             " * (planning/mvp-m15-design.md, 4.4 and 4.8), derived from the",
             " * sealed records, the description, and the kinds' facts.",
             " */", "", "#ifndef BE_MVP_UNIT_STATE_H",
             "#define BE_MVP_UNIT_STATE_H", "",
             '#include "mvp-unit-layout.h"', ""]
    for key, value in state.items():
        step = 0 if isinstance(value, int) else 1 if value and isinstance(
            value[0], list) else 4
        lines += [f"#define BE_MVP_I32_{key}\tBE_MVP_C({value:#x})"] if \
            not step else [
            f"#define BE_MVP_I32_{key}_COUNT\tBE_MVP_C({len(value)})",
            f"#define BE_MVP_I32_{key}_INITIALIZER {{ \\"] + [
            "\t" + ", ".join(map(text, value[at:at + step])) + ", \\"
            for at in range(0, len(value), step)] + ["}"]
    lines += ["", "#ifndef __ASSEMBLER__",
              "_Static_assert(BE_MVP_I32_HART0_STEPS_COUNT <= "
              "BE_MVP_UNIT_HART0_SLOTS &&",
              "\t       BE_MVP_I32_OWNER_STEPS_COUNT <= BE_MVP_UNIT_OWNER_SLOTS,",
              '\t       "the derived steps fit the record\'s slots");',
              "#endif", "", "#endif"]
    data = {"schema": UNIT_STATE_SCHEMA, "scenario": name,
            "scenario_sha256": digest, "platform_description": record,
            "values": {key: hexed(value) for key, value in state.items()}}
    return {UNIT_STATE_FILES[0]: "\n".join(lines) + "\n",
            UNIT_STATE_FILES[1]: json.dumps(data, indent=1, sort_keys=True) +
            "\n"}


# M16 (planning/mvp-m16-design.md, 4.2 to 4.5 and 4.10):
# remap's roles, the page's writer's and its reader's; a state's rights on
# a page for a VS domain (no write without read, a reserved leaf; no
# execute on a declared page); a state's name; the protocol's own header,
# beside mvp-layout.h, whose limits, bound, and extent's forms the generator
# reads by name; and the guests' line.
V5_ROLES = ("remap-writer", "remap-reader")
STATE_RIGHTS = ([], ["read"], ["read", "write"])
STATE_NAME = r"[A-Za-z][A-Za-z0-9-]{0,15}"
REMAP_HEADER = "mvp-remap.h"
REMAP_NAMES = ("STATES_MAX", "CHANGES_MAX", "ROOTS_MAX", "BOUND",
               "POOL_BYTES", "EXTENT_SMALL", "EXTENT_LARGE")
REMAP_LINE = "MVPINIT 21 REMAP "


def remap_layout(layout, layout_path, text=None):
    """LAYOUT with the REMAP_ constants of src/mvp-remap.h, the header
    beside --layout, or of TEXT: each of REMAP_NAMES, and no name of
    mvp-layout.h's."""
    if text is None:
        try:
            text = pathlib.Path(layout_path).with_name(
                REMAP_HEADER).read_text(encoding="utf-8")
        except OSError as error:
            raise ScenarioError(f"{REMAP_HEADER}: {error}") from None
    remap = layout_constants(None, text)
    missing = [f"BE_MVP_REMAP_{name}" for name in REMAP_NAMES
               if f"REMAP_{name}" not in remap]
    require(not missing, f"{REMAP_HEADER} does not define {missing}")
    require(not set(remap) & set(layout), f"{REMAP_HEADER} defines a name "
            "of mvp-layout.h's")
    return dict(layout, **remap)


def check_v5(scenario, layout, dts, binding, report, policy):
    """M16's rules (planning/mvp-m16-design.md, 4.3 and 4.10), after the
    policy check, which has checked the union: te-poc's shape on the
    union's one channel page; the declared states within the union and
    covering it, each VS domain's roots numbered by its distinct mappings;
    the changes along a path from the state at boot, in which each VS
    domain only loses or only gains; the ticks; the extents; and the
    guests' arguments. Returns what the header and the expectation take,
    with the derivation under "remap" (each state's roots and leaves, each
    change's steps, each VS domain's count of changes of regime)."""
    expect, domains = scenario["expect"], scenario["domains"]
    states_max, changes_max, roots_max, bound, pool, small, large = (
        layout[f"REMAP_{name}"] for name in REMAP_NAMES)
    require(scenario.get("grants") == [] and scenario.get("variants") == [],
            "a v5 scenario declares a management grant or a variant")
    pages = channel_roles(scenario, layout, dts, binding, report, V5_ROLES)
    writer, page = pages[0]["writer"], pages[0]
    roles = [domain.get("role") for domain in domains]
    require(roles == [V5_ROLES[index != writer] for index in range(DOMAINS)],
            "the roles are not remap-writer for the page's writer and "
            "remap-reader for its reader")
    exits = expect["exit_classes"] + ["denial"]
    require(scenario.get("accepted_exits") == exits and expect.get(
        "report") == {"grants": len(report["grants"]),
                      "flows": report["flows"]}, "accepted_exits is not M0's "
            "exit classes plus denial, or expect.report not the authority "
            "report's grants and flows")
    # The states: their form (the policy check has checked their rights'
    # shape), their rights, within the union and covering it, distinct.
    states = scenario["states"]
    require(2 <= len(states) <= states_max and all(
        set(state) == {"name", "roots", "rights"} and re.fullmatch(
            STATE_NAME, state["name"]) and isinstance(state["roots"], list)
        and len(state["roots"]) == DOMAINS and all(
            type(root) is int for root in state["roots"])
        for state in states) and len({state["name"] for state in states})
        == len(states), f"states are not 2 to {states_max} with distinct "
        "short names, each with a root for each VS domain")
    require(all(value in STATE_RIGHTS for state in states for row in state[
        "rights"] for value in row), "a state gives a VS domain rights on a "
        "page other than none, read, or read and write")
    held = [[[set(value) for value in row] for row in state["rights"]]
            for state in states]
    union = [[set(own) for own in item["rights"]] for item in pages]
    cells = [(at, index) for at in range(len(pages))
             for index in range(DOMAINS)]
    require(all(state[at][index] <= union[at][index] for state in held
                for at, index in cells), "a state gives a VS domain a right "
            "that the union does not")
    require(all(set().union(*(state[at][index] for state in held)) == union[
        at][index] for at, index in cells), "the union gives a right that "
        "no state gives")
    require(len({json.dumps(state["rights"]) for state in states}) == len(
        states), "two states give every VS domain the same mappings")

    def column(state, index):
        return json.dumps([row[index] for row in states[state]["rights"]])

    # Each VS domain's roots, by its distinct mappings in state order.
    mappings = [list(dict.fromkeys(column(state, index) for state in range(
        len(states)))) for index in range(DOMAINS)]
    require(all(state["roots"][index] == mappings[index].index(column(
        at, index)) for at, state in enumerate(states)
        for index in range(DOMAINS)), "a state's root is not its mapping's: "
        "a VS domain's roots are numbered from 0 by its distinct mappings, "
        "in the order of their first state")
    require(all(len(own) <= roots_max for own in mappings),
            f"a VS domain has more than {roots_max} roots")
    # The changes: their form, their path, and each one's steps.
    named, changes = [state["name"] for state in states], scenario["changes"]
    require(1 <= len(changes) <= changes_max and all(
        set(change) == {"from", "to", "tick"} and change["from"] !=
        change["to"] for change in changes), f"changes are not 1 to "
        f"{changes_max}, each from one declared state to another")
    path = [0] + [named.index(change["to"]) for change in changes]
    require([named.index(change["from"]) for change in changes] == path[:-1],
            "a change does not leave the state in force: the first leaves "
            "the state at boot, each later one the state that the one "
            "before reached")
    require(set(path) == set(range(len(states))),
            "a declared state is never in force")
    # Each change's steps: every withdrawal, then every give, each in VS
    # domain order. Every change has one step at least, since no two states
    # give every VS domain the same mappings and a change's two states
    # differ.
    steps = []
    for at, (before, after) in enumerate(zip(path, path[1:])):
        moved = [index for index in range(DOMAINS)
                 if column(before, index) != column(after, index)]
        lose, gain = ([index for index in moved if all(test(
            held[after][cell][index], held[before][cell][index])
            for cell in range(len(pages)))] for test in (
                set.__le__, set.__ge__))
        require(sorted(lose + gain) == moved, f"in change {at + 1} a VS "
                "domain both loses and gains")
        steps.append([(index, "withdraw") for index in lose] +
                     [(index, "give") for index in gain])
    ticks, last = [change["tick"] for change in changes], layout[
        "RUN_BUDGET"] // layout["TICK_TICKS"]
    require(ticks[0] >= 1 and ticks[-1] < last and all(
        ticks[at] >= ticks[at - 1] + bound * len(steps[at - 1])
        for at in range(1, len(ticks))), f"the ticks do not start at 1 or "
        f"later, each change {bound} ticks for each step of the one before "
        f"after it, and the last before tick {last}")
    # The extents: one for each VS domain with two roots or more, of the
    # size that its states page and further pools take, naturally aligned,
    # in the free memory after the image, meeting nothing else.
    extents = scenario["extents"]
    require(isinstance(extents, list) and all(isinstance(
        extent, dict) and set(extent) == {"domain", "hpa", "bytes"} and
        type(extent["domain"]) is int for extent in extents) and [
        extent["domain"] for extent in extents] == [
        index for index in range(DOMAINS) if len(mappings[index]) > 1],
        "extents are not one {domain, hpa, bytes} for each VS domain with "
        "two roots or more, in order")
    objects = [tuple(int(item["extent"][key], 16) for key in (
        "base", "size")) for item in report["objects"]]
    free = (layout["MONITOR_HPA"] + layout["IMAGE_BYTES"],
            layout["FEDORA_KERNEL_HPA"])
    placed = {}
    for extent in extents:
        index = extent["domain"]
        hpa, size = (number(extent[key], f"extents[{index}].{key}")
                     for key in ("hpa", "bytes"))
        wanted = small if len(mappings[index]) * pool <= small else large
        require(size == wanted and hpa % size == 0, f"G{index}'s extent is "
                f"not {wanted:#x} bytes, naturally aligned")
        require(not any(hpa < base + bytes_ and base < hpa + size
                        for base, bytes_ in objects), f"G{index}'s extent "
                "meets an object, a window, or a page of the manifest")
        require(free[0] <= hpa and hpa + size <= free[1], f"G{index}'s "
                f"extent is not in the free memory after the image, "
                f"[{free[0]:#x}, {free[1]:#x})")
        require(not any(hpa < base + bytes_ and base < hpa + size
                        for base, bytes_ in placed.values()),
                f"G{index}'s extent meets another's")
        placed[index] = (hpa, size)
    # The guests: the roles take one page; each one's count of changes of
    # regime (planning/mvp-m16-design.md, 4.10: each change of its load's
    # result and of its store's, which only the writer's can have) in its
    # bootargs, and its lines' echo of its arguments.
    require(len(pages) == 1, "the union is not one page, which the roles "
            "take")
    counts = []
    for index, role in enumerate(roles):
        results = [(bool(held[state][0][index]), "write" in held[state][0][
            index]) for state in path]
        count = sum((one[0] != two[0]) + (one[1] != two[1])
                    for one, two in zip(results, results[1:]))
        try:
            wanted = dts.command_line(dts.guest_bootargs(
                index, init=dts.remap_role_arguments(
                    role, page["gpa"], dts.REMAP_PACE, count,
                    dts.REMAP_LIMIT)))
        except ValueError as error:
            raise ScenarioError(f"G{index}'s guest: {error}") from None
        require(domains[index]["bootargs"] == wanted, f"domains[{index}]."
                f"bootargs do not hold its {count} changes of regime")
        echo = (f"{REMAP_LINE}args role={role} page={page['gpa']:#x} pace="
                f"{dts.REMAP_PACE:#x} changes={count:#x} limit="
                f"{dts.REMAP_LIMIT:#x}")
        own = expect["domain_lines"][role]
        require(own.count(echo) == 1 and sum(text.startswith(
            f"{REMAP_LINE}end how=changes ") and f" changes={count} " in text
            for text in own) == 1, f"expect.domain_lines.{role} does not "
            f"echo its arguments once and end once after its {count} "
            "changes of regime")
        counts.append(count)
    roots = [[layout[f"G{index}_ROOT_HPA"]] + [
        placed[index][0] + root * pool for root in range(
            1, len(mappings[index]))] for index in range(DOMAINS)]
    return {"pages": pages, "roles": roles, "accepted_exits": exits,
            "report": report, "config": report["identity"][
                "configuration_identity"], "secret_page": None,
            "grants": [], "requests": [], "denials": {
                str(index): [] for index in range(DOMAINS)},
            "level0": [layout[f"G{index}_LEVEL0_HPA"]
                       for index in range(DOMAINS)],
            "remap": {"bound": bound, "path": path, "steps": steps,
                      "counts": counts, "roots": roots, "extents": placed,
                      "ticks": ticks, "state_roots": [
                          state["roots"] for state in states],
                      "names": named, "leaves": [[[pte(cell["hpa"], sum(
                          policy.FLAGS[right] for right in {"map"} | value))
                          if value else None for value in row]
                          for row, cell in zip(state, pages)]
                          for state in held],
                      "held": [[[sorted(value, key=RIGHT_BITS.get)
                                 for value in row] for row in state]
                               for state in held]}}


def management_v6(sealed, calls):
    """A v6 scenario's management calls, one list in the boot's order
    (expect.mgmt), each with the result that hart 0's decision gives it
    (planning/mvp-m18-design.md, 4.4), in its checks' order: FID 5 is
    local, another FID not supported, neither with a row; a target that is
    no VS domain, or a notification without bits, an invalid parameter;
    the caller itself, no grant, or a bit that no binding gives, denied; a
    phase that the function does not allow, an invalid state, whose row
    names the state that refused it, the target's phase at the request
    (running, paused, or terminated: the sequential model's), where a
    denial or an invalid parameter names none (-). A VS domain's own
    reboot restarts it where it is restartable (rows 3 and 4; else the
    boot fails, row 7). Each VS domain's run is 1 at boot, one more at
    each restart, and its rows' seq counts from 1 in each of its runs
    (4.8: its counts.mgmt is zero at step 2 and at RESTARTED). The model
    is sequential: a request that another involves, or a stale one, is
    the judge's. Returns hart 0's rows, and for each VS domain, by run,
    its calls that its own hart answers not supported or an invalid
    parameter, which src/mvp-sbi.c's count_call() counts as refused and a
    restart zeroes (4.8)."""
    grants = {(g["from"], g["to"]): g["permissions"] for g in sealed[
        "grants"]}
    binds = {(b["from"], b["to"]): b["bits"] for b in sealed["restart"][
        "bindings"]}
    copies = [c["domain"] for c in sealed["restart"]["restartable"]]
    phase, run = ["running"] * DOMAINS, [1] * DOMAINS
    local = [[0] for _ in range(DOMAINS)]
    out = {str(index): [] for index in range(DOMAINS)}
    require(isinstance(calls, list), "expect.mgmt is not one list of the "
            "boot's management calls")
    for call in calls:
        require(isinstance(call, dict) and type(call.get("domain")) is int
                and 0 <= call["domain"] < DOMAINS and type(call.get(
                    "result")) is int and (set(call) == {
                        "domain", "reboot", "result"} and call["reboot"] in (
                        "cold", "warm") or set(call) - {"bits"} == {
                        "domain", "fid", "target", "result"} and type(
                        call["fid"]) is type(call["target"]) is int and (
                        "bits" in call) == (call["fid"] == 4) and re.fullmatch(
                        r"0x[0-9a-f]{1,16}", str(call.get("bits", "0x0")))),
                f"management call {call!r} is not a VS domain's FID, "
                "target, bits for FID 4, and result, or its own reboot")
        caller, reboot, fid = call["domain"], call.get("reboot"), call.get(
            "fid")
        require(phase[caller] == "running", f"VS domain {caller} calls "
                f"while {phase[caller]}")
        target, bits = call.get("target", caller), int(call.get(
            "bits", "0x0"), 16)
        name, grant, allowed, word = ("reboot", None, "running", "restarted") \
            if reboot else MGMT_V6.get(fid, (None,) * 4)
        require(not reboot or caller in copies, f"VS domain {caller}'s "
                "reboot fails the boot: it is not restartable (4.4, row 7)")
        result = SBI_SUCCESS if reboot or fid == 5 else SBI_NOT_SUPPORTED \
            if name is None else SBI_INVALID_PARAM if not 0 <= target < \
            DOMAINS or fid == 4 and not bits else SBI_DENIED if target == \
            caller or (bits & ~binds.get((caller, target), 0) if fid == 4
                       else grant not in grants.get((caller, target), ())) \
            else SBI_INVALID_STATE if phase[target] not in allowed.split() \
            else SBI_SUCCESS
        require(result == call["result"], f"VS domain {caller}'s "
                f"{name or fid} of {target} gets {result} from hart 0's "
                f"decision (4.4), not {call['result']}")
        if name is None:
            # Answered on the caller's own hart, with no row: FID 5, and
            # every other FID not supported, which count_call() counts.
            local[caller][-1] += result in (SBI_NOT_SUPPORTED,
                                            SBI_INVALID_PARAM)
            continue
        before = run[caller]
        if result == SBI_SUCCESS:
            word = word or phase[target]
            phase[target] = "running" if word == "restarted" else word
            run[target] += word == "restarted"
            local[target] += [0] * (word == "restarted")
        rows = out[str(caller)]
        rows.append(dict({"seq": 1 + sum(row["run"] == before for row in
                                         rows), "fid": fid, "fid_name": name,
                          "target": target, "run": before, "target_run":
                          None if result == SBI_INVALID_PARAM else
                          run[target], "result": result, "target_state":
                          word if result == SBI_SUCCESS else phase[target]
                          if result == SBI_INVALID_STATE else "-"},
                         **({"type": reboot} if reboot else {}),
                         **({"bits": hex(bits)} if fid == 4 else {})))
    return out, local


def check_v6(scenario, layout, dts, binding, report, policy, base=None):
    """M18's rules (planning/mvp-m18-design.md, 4.3 to 4.5 and 4.13),
    after the policy check: channel_roles()'s, with check_v3()'s denials,
    which the trees' bootargs carry (a test scenario's, its scenario
    BASE's), for restart-host and restart-prot under the plain guest
    (4.18); no console input; the measured VS domain over its Image and
    tree; M2's accepted exits; the management calls (management_v6()) and
    the counters' refused; the report, with its notification grants; and
    no variant but an off copy. Returns what the header and the
    expectations take."""
    expect, domains = scenario["expect"], scenario["domains"]
    roles = [domain.get("role") for domain in domains]
    require(roles == ["restart-host", "restart-prot"] and dts.FLAVOUR ==
            "linux", "the VS domains' roles are not restart-host and "
            "restart-prot, under the plain guest (4.13, 4.18)")
    pages = channel_roles(scenario, layout, dts, binding, report, roles, True,
                          base)
    denials, accesses = denials_of(domains, binding, pages)
    require(expect.get("denials") == denials, "expect.denials is not each "
            "VS domain's denied accesses, in order, with the kind its leaves "
            "give each")
    require(all(f"be.deny={','.join(f'{a}@{g:#x}' for a, g in own)}" in
                bound["bootargs"].split() for own, bound in zip(
                    accesses, binding)), "a VS domain's denied accesses are "
            "not its tree's be.deny")
    require(not any(bound["console_input"] for bound in binding),
            "a v6 scenario's VS domain takes console input")
    require(scenario["measurement"] == {"domain": 1, "inputs": [
        "kernel", "dtb", "configuration_identity"]}, "the measurement is "
        "not restart-prot's, over its Image, its tree, and the identity")
    exits = expect["exit_classes"] + ["denial", "mgmt"]
    require(scenario.get("accepted_exits") == exits, "accepted_exits is not "
            "M0's exit classes plus denial and mgmt")
    granted = {klass: [{key: grant[key] for key in (
        "subject", "object", "permissions", "source")} for grant in report[
        "grants"] if grant["class"] == klass] for klass in (
        "domain", "notification")}
    require(expect.get("report") == {
        "grants": len(report["grants"]), "flows": report["flows"],
        "management": granted["domain"], "notifications": granted[
            "notification"]}, "expect.report is not the authority report's "
        "grants, flows, and management and notification grants")
    variants = scenario.get("variants", [])
    require(len(variants) <= 1 and all(OFF_COPY_KEY in variant for variant
                                       in variants), "a v6 scenario's one "
            "variant is not its off copy")
    sealed = {"pages": pages, "roles": roles, "denials": denials,
              "accepted_exits": exits, "report": report, "secret_page": None,
              "config": report["identity"]["configuration_identity"],
              "level0": [layout[f"G{index}_LEVEL0_HPA"] for index in range(
                  DOMAINS)], "grants": [dict(g) for g in scenario["grants"]],
              "restart": {"bindings": [{
                  "from": b["from"], "to": b["to"], "bits": int(b["bits"], 16),
                  "restart": 1 << b["restart_bit"] if "restart_bit" in b
                  else 0} for b in scenario["bindings"]], "restartable": [{
                      "domain": c["domain"], "hart": binding[c["domain"]][
                          "hart"], "hpa": int(c["hpa"], 16), "bytes": int(
                          c["bytes"], 16)} for c in scenario["restartable"]]}}
    sealed["mgmt"], local = management_v6(sealed, expect.get("mgmt"))
    # The counters' refused, count_call()'s: the calls that a VS domain's
    # own hart answers not supported or an invalid parameter, as many in
    # every run of each VS domain, since one value serves each one's
    # BE_MVP:12 lines: DOMAIN_SHUTDOWN's, and each DOMAIN_RESTARTED's,
    # which holds the earlier run's counts (4.8).
    counts = {count for runs in local for count in runs}
    require(len(counts) == 1, f"the VS domains' runs have {local} calls "
            "answered on their own harts, not supported or an invalid "
            "parameter, where one expect.counters.refused serves each VS "
            "domain's BE_MVP:12 lines")
    require(expect["counters"].get("refused") == {"exact": min(counts)},
            f"expect.counters.refused is not exactly the {min(counts)} calls "
            "answered on each VS domain's own hart in each of its runs")
    return sealed


def seal(scenario, policy_bytes, layout, dts, policy, platform=None,
         base=None):
    """For a v2 to v5 scenario the policy check first (a v4 one's with its
    platform description), then every rule: the binding, and what a v2 to
    v5 scenario adds (None for v1). BASE: a test scenario's scenario."""
    version = version_of(scenario)
    if version == 1:
        binding = check(scenario, layout, dts)
        check_console(scenario, binding, layout, dts, version)
        return binding, None
    require(policy is not None, "a v2 scenario needs --policy-tool, "
            "tools/policy-check.py")
    report = policy_check(policy, scenario, policy_bytes, layout, platform)
    binding = check(scenario, layout, dts, base)
    sealed = check_v2(scenario, layout, dts, binding, report, policy) \
        if version == 2 else check_v3(scenario, layout, dts, binding, report,
                                      policy) if version == 3 else check_v4(
        scenario, layout, dts, binding, report, policy, platform) \
        if version == 4 else check_v5(scenario, layout, dts, binding, report,
                                      policy) if version == 5 else check_v6(
        scenario, layout, dts, binding, report, policy, base)
    # M7-4's console variants, after every rule of the scenario's own.
    check_console(scenario, binding, layout, dts, version)
    # The MVP core profile, which must be the report's (stop condition 11).
    sealed["core"] = core_config(policy, scenario, binding, layout)
    core_agrees(report, sealed["core"])
    return binding, sealed


def core_config(policy, scenario, binding, layout):
    """BINDING's MVP core profile (tools/policy-check.py's core()): the
    layout's extents, each domain's binding and window, and a v2 or v3
    manifest's pages."""
    pages = policy.core_inputs(scenario, policy.manifest(scenario))[1] \
        if version_of(scenario) > 1 else []
    return policy.core([dict(domain, rights=WINDOW_RIGHTS)
                        for domain in binding], pages, layout)


def core_agrees(report, core):
    """The report's memory grants are the proposal's authorities exactly,
    and its memory objects the inventory's resources, each object tiled by
    the resources inside it, each resource in one object and owned
    (planning/mvp-m6-plan.md, D-1; stop condition 11)."""
    require(core["identity"] == report["identity"].get("core_identity"),
            "the authority report's core identity is not the proposal's")
    extents = {o["name"]: tuple(int(o["extent"][key], 16) for key in (
        "base", "size")) for o in report["objects"] if o["class"] == "memory"}
    resources = {row[0]: (row[1], row[2]) for row in core["resources"]}
    granted = sorted((int(g["subject"][1:]) + 1, int(g["derived"]["gpa"], 16),
                      extents.get(g["object"]), sum(RIGHT_BITS[perm] for perm
                                                    in g["permissions"] if
                                                    perm != "map"))
                     for g in report["grants"] if g["derived"])
    authorities = sorted((row[0], row[1], resources.get(row[2]), row[3])
                         for row in core["authorities"])
    require(granted == authorities, f"the report's grants {granted} are not "
            f"the proposal's authorities {authorities}")
    for name, (base, size) in extents.items():
        inside = sorted(extent for extent in resources.values()
                        if base <= extent[0] < base + size)
        require(inside and inside[0][0] == base and all(
            first[0] + first[1] == second[0] for first, second in zip(
                inside, inside[1:])) and sum(extent[1] for extent in inside)
            == size, f"{name} is not tiled by the inventory's resources")
    require(all(any(base <= extent[0] < base + size for base, size in
                    extents.values()) for extent in resources.values()),
            "a resource lies in no object of the authority report")
    require(all(row[3] <= 5 or row[4] or any(channel[3] == row[0] for channel
                                              in core["channels"])
                for row in core["requests"]),
            "a resource has no owner: neither the monitor's, a domain's, "
            "nor a channel's")


def sealed_line(core):
    """BE_MVP:00 CONFIG_SEALED for CORE (src/mvp-runtime.c's seal_config()):
    its counts, its harts, and its identity's first 16 hex digits."""
    return (f"BE_MVP:00 CONFIG_SEALED inventory={len(core['resources'])} "
            f"authorities={len(core['authorities'])} "
            f"roots={len(core['domains'])} harts="
            f"{','.join(str(hart) for hart in core['harts'])} "
            f"identity={core['identity'][:16]}")


def config_source(name, digest, core, variants, console, consoles=()):
    """CONFIG_FILE: CORE's inventory and proposal as initializers, and its
    identity; VARIANTS, [(macro, its core)], name a domain's other hart
    under the macro, as the hart-start variant does; CONSOLE, each
    domain's console input grant, ends its request (M7, D-5), and
    CONSOLES, [(macro, each domain's grant)], name a console variant's
    grants under its macro (M7-4), which the grant's identity does not
    cover (src/mvp-core.c)."""
    def rights(bits):
        return " | ".join(f"BE_RIGHT_{right}" for right, bit in (
            ("READ", 1), ("WRITE", 2), ("EXECUTE", 4)) if bits & bit)

    lines = [
        "// SPDX-License-Identifier: GPL-3.0-only",
        "/*",
        " * Generated by mvp/tools/gen-scenario.py; do not edit.",
        f" * Scenario {name}, scenario.json sha256 {digest}:",
        " * the MVP core profile's inventory and proposal",
        " * (planning/mvp-m6-plan.md, D-1), which hart 0 copies, validates,",
        " * seals, and derives at boot (src/mvp-core.h).",
        " */",
        '#include "mvp-core.h"', ""]
    branch = "#if"
    for macro, other in variants:
        lines.append(f"{branch} defined({macro})")
        lines += [f"#define BE_MVP_CORE_DOMAIN{index}_HART\t{hart}U"
                  for index, hart in enumerate(other["harts"][1:])]
        lines.append("#define BE_MVP_CORE_IDENTITY_HEX\t"
                     f'"{other["identity"]}"')
        branch = "#elif"
    lines += ["#else"] if variants else []
    lines += [f"#define BE_MVP_CORE_DOMAIN{index}_HART\t{hart}U"
              for index, hart in enumerate(core["harts"][1:])] + [
        f'#define BE_MVP_CORE_IDENTITY_HEX\t"{core["identity"]}"']
    lines += ["#endif"] if variants else []
    branch = "#if"
    for macro, grants in consoles:
        lines.append(f"{branch} defined({macro})")
        lines += [f"#define BE_MVP_CORE_DOMAIN{index}_CONSOLE\t"
                  f"{int(grant)}U" for index, grant in enumerate(grants)]
        branch = "#elif"
    if consoles:
        lines += ["#else"] + [
            f"#define BE_MVP_CORE_DOMAIN{index}_CONSOLE\t{int(grant)}U"
            for index, grant in enumerate(console)] + ["#endif"]
    lines += [
        "", "const struct be_platform_inventory be_mvp_inventory = {",
        "\t.configuration_version = BE_CONFIGURATION_VERSION,",
        "\t.architecture = BE_ARCH_RISCV64,",
        "\t.profile = BE_PROFILE_MVP_CORE,",
        f"\t.hart_id = {core['harts'][0]}U,",
        f"\t.hart_count = {core['hart_count']}U,",
        f"\t.resource_count = {len(core['resources'])}U,",
        "\t.resources = {"] + [
        f"\t\t{{ {ident}U, BE_U64_C(0x{base:x}), BE_U64_C(0x{size:x}), "
        f"BE_RESOURCE_{KINDS[kind - 1]} }}, /* {label} */"
        for (ident, base, size, kind), label in zip(core["resources"],
                                                   core["names"])] + [
        "\t},", "};", "",
        "const struct be_proposal be_mvp_proposal = {",
        f"\t.proposal_id = BE_U64_C(0x{core['proposal_id']:x}),",
        "\t.source_vocabulary = BE_VOCABULARY_A,",
        f"\t.domain_count = {len(core['domains'])}U,", "\t.domains = {"] + [
        f"\t\t{{ BE_DOMAIN_{DOMAIN_IDS[row[0]]}, "
        + ", ".join(f"{value}U" for value in row[1:8]) +
        f", BE_MVP_CORE_DOMAIN{index}_HART, " + (
            f"BE_MVP_CORE_DOMAIN{index}_CONSOLE" if consoles else
            f"{int(console[index])}U") + " },"
        for index, row in enumerate(core["domains"])] + [
        "\t},", f"\t.resource_count = {len(core['requests'])}U,",
        "\t.resources = {"] + [
        f"\t\t{{ {ident}U, BE_U64_C(0x{base:x}), BE_U64_C(0x{size:x}), "
        f"BE_FRAME_{FRAMES[frame - 1]}, BE_DOMAIN_{DOMAIN_IDS[owner]} }},"
        for ident, base, size, frame, owner in core["requests"]] + [
        "\t},", f"\t.authority_count = {len(core['authorities'])}U,",
        "\t.authorities = {"] + [
        f"\t\t{{ BE_DOMAIN_{DOMAIN_IDS[domain]}, BE_U64_C(0x{gpa:x}), "
        f"{ident}U, {rights(bits)} }},"
        for domain, gpa, ident, bits in core["authorities"]] + [
        "\t},", f"\t.channel_count = {len(core['channels'])}U,"] + [
        "\t.channels = {"] * bool(core["channels"]) + [
        f"\t\t{{ {ident}U, BE_DOMAIN_{DOMAIN_IDS[source]}, "
        f"BE_DOMAIN_{DOMAIN_IDS[target]}, {resource}U, {rights(first)}, "
        f"{rights(second)} }},"
        for ident, source, target, resource, first, second in
        core["channels"]] + ["\t},"] * bool(core["channels"]) + ["};"]
    mappings = max(sum(1 for row in core["authorities"] if row[0] == domain)
                   for domain in range(1, len(DOMAIN_IDS)))
    limits = [(len(core["resources"]), "RESOURCES"),
              (len(core["requests"]), "RESOURCES"),
              (len(core["authorities"]), "AUTHORITIES"),
              (len(core["channels"]), "CHANNELS"),
              (len(core["domains"]), "DOMAINS"),
              (len(core["domains"]), "ROOTS"), (mappings, "MAPPINGS"),
              (len(core["harts"]), "HARTS")]
    lines += ["", "_Static_assert(" + " &&\n\t       ".join(
        f"{count}U <= BE_MAX_{name}" for count, name in limits if count) +
        ",\n\t       \"the MVP core profile's limits hold the "
        "configuration\");"]
    return "\n".join(lines) + "\n"


def regex(template, placeholders=None):
    """The template as a full-line regular expression; PLACEHOLDERS, the
    line's own (default PLACEHOLDERS)."""
    placeholders = placeholders or PLACEHOLDERS
    out = ""
    for part in re.split(r"(<[A-Za-z]>)", template):
        out += placeholders[part] if part in placeholders else \
            re.escape(part)
    return "^" + out + "$"


def line(template, placeholders=None):
    return {"template": template, "regex": regex(template, placeholders)}


def runtime_counters(counters, budget, layout):
    """Scenario counters with the tick's run-budget upper bound."""
    out = copy.deepcopy(counters)
    period = layout["TICK_TICKS"]
    out["tick"] = {"min": 1, "max": (budget + period - 1) // period + 1}
    return out


def control_lines(name, binding, layout, outbound, budget, time="0",
                  channel=None, extra=None, refused="0", spv="1", core=None):
    """The control-hart lines before and after the domains' lines, from the
    MVP's boot (planning/mvp-m6-plan.md, D-3: BOOT_VALIDATED, then CORE's
    CONFIG_SEALED, sealed_line()); TIME is
    each BE_MVP:12's time field (<N> where SBI TIME is the guests'), and
    REFUSED its refused field (a v3 scenario's expected count: the host's
    call of another management FID, M2 plan, Q9); SPV is each BE_MVP:11's
    spv field, M0's 1, or SPV for an image with the management extension
    (Plan revision M2-A.1). A CHANNEL adds its two lines (M1 plan,
    Markers): CHANNEL_CHECKED after the roots' BE_MVP:03 lines,
    CHANNEL_CLEARED after the windows' :05. EXTRA ({"03": [...], "05":
    [...], "06": [...]}) adds a v3 scenario's page, secret, and
    measurement lines after each group's (M2 plan, Markers)."""
    extra = extra or {}
    harts = ",".join(str(hart) for hart in [0] +
                     [domain["hart"] for domain in binding])
    # Both domain harts STOPPED; any other hart STOPPED or the start rule's
    # boot hart, STARTED (Plan revision M0-A.2).
    domain_harts = {domain["hart"] for domain in binding}
    status = ",".join(f"{hart}:{HSM_STOPPED}" if hart in domain_harts else
                      f"{hart}:<H>" for hart in range(1, layout["HARTS"]))
    before = [
        f"BE_K3_B3: SHIM hart=0x{0:016x} "
        f"shim=0x{layout['STAGING_HPA']:016x} fdt=0x<f> "
        f"dest=0x{layout['MONITOR_HPA']:016x} "
        f"bytes=0x{layout['IMAGE_BYTES']:016x}",
        "BE_MVP:00 BOOT_VALIDATED", sealed_line(core),
        f"BE_MVP:01 SCENARIO name={name} domains={len(binding)} "
        f"harts={harts} of={layout['HARTS']} ring_bytes=0x{outbound:x} "
        f"mvp_region=0x{layout['REGION_HPA']:x} "
        f"mvp_bytes=0x{layout['REGION_BYTES']:x} "
        f"image_bytes=0x{layout['IMAGE_BYTES']:x}",
        f"BE_MVP:02 FIRMWARE_PROBED hsm=1 ipi=1 status={status} "
        "started=<W>",
    ]
    for domain in binding:
        before.append(
            f"BE_MVP:03 GSTAGE_BUILT_REWALKED domain={domain['index']} "
            f"hart={domain['hart']} gpa=0x{domain['gpa']:x} "
            f"hpa=0x{domain['hpa']:x} size=0x{domain['bytes']:x} "
            f"leaves={layout['GUEST_LEAVES']} root=0x{domain['root']:x} "
            f"vmid={domain['vmid']}")
    if channel:
        before.append(
            f"BE_MVP:03 CHANNEL_CHECKED channel={channel['index']} "
            f"writer={channel['writer']} reader={channel['reader']} "
            f"gpa=0x{channel['gpa']:x} hpa=0x{channel['hpa']:x} "
            f"bytes=0x{channel['bytes']:x} level0="
            + ",".join(f"0x{page:x}" for page in channel["level0"]) +
            f" writer_pte=0x{channel['writer_pte']:x} "
            f"reader_pte=0x{channel['reader_pte']:x} "
            f"config={channel['config']}")
    before += extra.get("03", [])
    before.append("BE_MVP:04 PAYLOAD_CHECKED kernel_bytes=<K> "
                  "image_size=<S>")
    for domain in binding:
        before.append(f"BE_MVP:05 DOMAIN_RAM_CLEARED "
                      f"domain={domain['index']} gpa=0x{domain['gpa']:x} "
                      f"size=0x{domain['bytes']:x} ticks=<T>")
    if channel:
        before.append(f"BE_MVP:05 CHANNEL_CLEARED channel={channel['index']} "
                      f"hpa=0x{channel['hpa']:x} "
                      f"bytes=0x{channel['bytes']:x} ticks=<T>")
    before += extra.get("05", [])
    for domain in binding:
        before.append(f"BE_MVP:06 PAYLOAD_PLACED domain={domain['index']} "
                      f"kernel=0x{layout['KERNEL_GPA']:x} kernel_bytes=<K> "
                      f"image_size=<S> dtb=0x{layout['DTB_GPA']:x} "
                      f"dtb_bytes=0x{layout['DTB_BYTES']:x} ticks=<T>")
    before += extra.get("06", [])
    before.append(f"BE_MVP:07 BLOCKS_PUBLISHED "
                  f"region=0x{layout['HART_REGION_HPA']:x} "
                  f"bytes=0x{layout['HART_REGION_BYTES']:x} "
                  f"generation={layout['GENERATION']} "
                  f"budget_ticks=0x{budget:x}")
    for domain in binding:
        before.append(f"BE_MVP:08 HART_STARTED hart={domain['hart']} "
                      f"domain={domain['index']} result=0 status=0 "
                      "ticks=<T>")
    for domain in binding:
        before.append(f"BE_MVP:09 HART_READY hart={domain['hart']} "
                      f"domain={domain['index']} "
                      f"hgatp=0x{domain['hgatp']:x} hstatus_controls=0x180 "
                      "hedeleg=<h> hideleg=0x40 hcounteren=0x2 sie=0x22 "
                      # beryllium-cheri: the monitor variant's.
                      f"henvcfg={ARMED_HENVCFG[MONITOR]} "
                      "vstimecmp=0xffffffffffffffff")
    for domain in binding:
        before.append(f"BE_MVP:10 DOMAIN_ENTERED hart={domain['hart']} "
                      f"domain={domain['index']} "
                      f"pc=0x{layout['KERNEL_GPA']:x} a0=0x0 "
                      f"a1=0x{layout['DTB_GPA']:x} ticks=<T>")
    per_domain = {}
    for domain in binding:
        per_domain[str(domain["index"])] = [line(
            f"BE_MVP:11 TICK_PROBE hart={domain['hart']} "
            f"domain={domain['index']} sent=<T> received=<T> answered=<T> "
            f"spv={spv}", SPV_PLACEHOLDERS), line(
            f"BE_MVP:12 DOMAIN_SHUTDOWN hart={domain['hart']} "
            f"domain={domain['index']} exits=<N> sbi=<N> ipi=0 tick=<N> "
            f"base=<N> time={time} dbcn_write=<N> dbcn_read=<N> "
            f"dbcn_byte=0 srst=1 refused={refused} lines=<N> "
            f"ring_peak=<B> entered=<T> "
            "ticks=<T>")]
    after = [f"BE_MVP:13 RUN_COMPLETE domains={len(binding)} records=<N> "
             "wakes=<N> idle_ticks=<T> overlap_ticks=<T> ticks=<T>",
             "BE_MVP:14 SHUTDOWN type=0 reason=0"]
    return ([line(text) for text in before], per_domain,
            [line(text) for text in after])


def probe_lines(probe, layout):
    status = ",".join(f"{hart}:<N>" for hart in range(1, layout["HARTS"]))
    counters = {}
    out = []
    for kind in probe["lines"]:
        template = PROBE_LINES[kind]
        if kind == "hsm":
            template = template.format(status=status)
        elif kind == "gpf":
            template = template.format(
                access=PROBE_ARGUMENTS[kind][counters.get(kind, 0)])
        elif kind in ("ipi", "order"):
            template = template.format(
                mode=PROBE_ARGUMENTS[kind][counters.get(kind, 0)])
        elif kind == "vmid":
            template = template.format(
                mode=probe["name"].rsplit("-", 1)[1])
        counters[kind] = counters.get(kind, 0) + 1
        out.append(line(template))
    out.append(line("BE_MVP:14 SHUTDOWN type=0 reason=0"))
    return out


def probe_control_lines(probe, binding, layout, core):
    """A probe image's whole control-hart sequence before BE_MVP:14, as
    src/mvp-runtime.c prints it: the scenario's prelude with domain 0 alone
    started (its hart the only domain hart BE_MVP:02 holds STOPPED), no
    payload lines, the stub entered with a1 = 0, and the probe's lines in
    place: hsm after BE_MVP:02, hgatp after both roots, the rest after the
    stub's entry."""
    scenario, _, _ = control_lines(probe["name"], binding, layout,
                                   layout["OUTBOUND_RING_BYTES"],
                                   layout["RUN_BUDGET"], core=core)
    first = binding[0]
    status = ",".join(f"{hart}:{HSM_STOPPED}" if hart == first["hart"] else
                      f"{hart}:<H>" for hart in range(1, layout["HARTS"]))
    probes = probe_lines(probe, layout)[:-1]
    placed = {"hsm": [], "hgatp": [], "run": []}
    for kind, entry in zip(probe["lines"], probes):
        placed[kind if kind in ("hsm", "hgatp") else "run"].append(entry)
    out = []
    for entry in scenario:
        tag = entry["template"].split(" ", 1)[0]
        text = entry["template"]
        if tag in ("BE_MVP:04", "BE_MVP:06") or (
                tag in ("BE_MVP:08", "BE_MVP:09", "BE_MVP:10") and
                f" domain={first['index']} " not in text):
            continue
        if tag == "BE_MVP:01":
            text = (f"BE_MVP:01 SCENARIO name={probe['name']} domains=1 "
                    f"harts=0,{first['hart']} of={layout['HARTS']} "
                    + text.split(f" of={layout['HARTS']} ", 1)[1])
        elif tag == "BE_MVP:02":
            text = (f"BE_MVP:02 FIRMWARE_PROBED hsm=1 ipi=1 status={status} "
                    "started=<W>")
        elif tag == "BE_MVP:09":
            text = text.replace(" sie=0x22 ", " sie=0x2 ")
        elif tag == "BE_MVP:10":
            text = text.replace(f" a1=0x{layout['DTB_GPA']:x} ", " a1=0x0 ")
        out.append(line(text))
        if tag == "BE_MVP:02":
            out += placed["hsm"]
        elif tag == "BE_MVP:03" and f" domain={binding[-1]['index']} " in text:
            out += placed["hgatp"]
    return out + placed["run"]


def channel_header(sealed):
    """The header's channel record, accepted-exit set, and configuration
    identity (defines, static assertions): none for a v1 scenario, whose
    header differs from M0's only by declaring no channel and no denial
    entry (M1 plan, Scenarios and the harness)."""
    if sealed is None:
        return [
            "/* No channel and no denial entry: M0's accepted exits. */",
            "#define BE_MVP_SCENARIO_CHANNELS\tBE_MVP_C(0)",
            "#define BE_MVP_SCENARIO_CHANNEL_INITIALIZER\t"
            "{ 0, 0, 0, 0, 0, 0, 0 }",
            "#define BE_MVP_SCENARIO_ACCEPT_DENIAL\tBE_MVP_C(0)",
            "",
        ], []
    channel, identity = sealed["channel"], sealed["channel"]["config"]
    rights = {"read": "BE_MVP_GSTAGE_RIGHT_READ",
              "write": "BE_MVP_GSTAGE_RIGHT_WRITE"}
    octets = [f"0x{octet:02x}" for octet in bytes.fromhex(identity)]
    prefix = "#define BE_MVP_SCENARIO_CHANNEL0_"
    defines = [
        "/*",
        " * The sealed channel record, in struct be_mvp_gstage_channel's",
        " * order, its rights mvp-gstage.h's BE_MVP_GSTAGE_RIGHT_*; the",
        " * accepted-exit set, M0's plus the denial entry; and the",
        " * configuration identity, the SHA-256 of the authority report's",
        " * manifest, policy, and labeling identities (not a measurement),",
        " * which tools/policy-check.py computed before this header.",
        " */",
        "#define BE_MVP_SCENARIO_CHANNELS\tBE_MVP_C(1)",
        f"{prefix}GPA\tBE_MVP_C(0x{channel['gpa']:x})",
        f"{prefix}HPA\tBE_MVP_C(0x{channel['hpa']:x})",
        f"{prefix}BYTES\tBE_MVP_C(0x{channel['bytes']:x})",
        f"{prefix}WRITER\tBE_MVP_C({channel['writer']})",
        f"{prefix}READER\tBE_MVP_C({channel['reader']})",
        f"{prefix}WRITER_RIGHTS \\",
        "\t(" + " | ".join(rights[right] for right in
                           CHANNEL_RIGHTS["writer"]) + ")",
        f"{prefix}READER_RIGHTS \\",
        "\t(" + " | ".join(rights[right] for right in
                           CHANNEL_RIGHTS["reader"]) + ")",
        "#define BE_MVP_SCENARIO_CHANNEL_INITIALIZER { \\",
        "\tBE_MVP_SCENARIO_CHANNEL0_GPA, BE_MVP_SCENARIO_CHANNEL0_HPA, \\",
        "\tBE_MVP_SCENARIO_CHANNEL0_BYTES, "
        "BE_MVP_SCENARIO_CHANNEL0_WRITER, \\",
        "\tBE_MVP_SCENARIO_CHANNEL0_READER, \\",
        "\tBE_MVP_SCENARIO_CHANNEL0_WRITER_RIGHTS, \\",
        "\tBE_MVP_SCENARIO_CHANNEL0_READER_RIGHTS, \\",
        "}",
        "#define BE_MVP_SCENARIO_ACCEPT_DENIAL\tBE_MVP_C("
        f"{int('denial' in sealed['accepted_exits'])})",
        "#define BE_MVP_SCENARIO_CONFIG_IDENTITY_HEX \\",
        f'\t"{identity}"',
        "#define BE_MVP_SCENARIO_CONFIG_IDENTITY { \\",
    ] + ["\t" + ", ".join(octets[start:start + 8]) + ", \\"
         for start in range(0, len(octets), 8)] + ["}", ""]
    asserts = [
        "_Static_assert(BE_MVP_SCENARIO_CHANNELS <= BE_MVP_CHANNELS_MAX &&",
        "\t       BE_MVP_SCENARIO_CHANNEL0_GPA == BE_MVP_CHANNEL_GPA &&",
        "\t       BE_MVP_SCENARIO_CHANNEL0_HPA == BE_MVP_CHANNEL_HPA &&",
        "\t       BE_MVP_SCENARIO_CHANNEL0_BYTES == BE_MVP_CHANNEL_BYTES,",
        '\t       "the scenario\'s channel page is the layout\'s");',
        "_Static_assert(BE_MVP_SCENARIO_CHANNEL0_WRITER < BE_MVP_DOMAINS &&",
        "\t       BE_MVP_SCENARIO_CHANNEL0_READER < BE_MVP_DOMAINS &&",
        "\t       BE_MVP_SCENARIO_CHANNEL0_WRITER !=",
        "\t       BE_MVP_SCENARIO_CHANNEL0_READER,",
        '\t       "the channel joins the scenario\'s two domains");',
    ]
    return defines, asserts


def octet_lines(name, text):
    """A 32-byte value's initializer, eight octets a line, as v2's
    configuration identity's."""
    octets = [f"0x{octet:02x}" for octet in bytes.fromhex(text)]
    return [f"#define {name} {{ \\"] + [
        "\t" + ", ".join(octets[start:start + 8]) + ", \\"
        for start in range(0, len(octets), 8)] + ["}"]


def pages_header(sealed):
    """A v3 header's sealed pages, secret, measurement, management grants,
    accepted exits, and configuration identity (defines, static
    assertions), by the names M2-2 and M2-3 read (planning/mvp-m2-plan.md,
    Work packages): BE_MVP_PAGE_CHANNEL, BE_MVP_PAGE_SECRET,
    BE_MVP_PAGE_NONE, BE_MVP_MGMT_PAUSE, and BE_MVP_MGMT_TERMINATE are
    theirs; the assertions use the layout's names alone."""
    rights = {"read": "BE_MVP_GSTAGE_RIGHT_READ",
              "write": "BE_MVP_GSTAGE_RIGHT_WRITE"}
    pages, grants = sealed["pages"], sealed["grants"]
    defines = [
        "/*",
        " * The sealed pages (planning/mvp-m2-plan.md, Q1), each in the page",
        " * record's order: GPA, HPA, bytes, kind (BE_MVP_PAGE_*), writer",
        " * (BE_MVP_PAGE_NONE for the secret page), reader, and each",
        " * domain's rights (mvp-gstage.h's BE_MVP_GSTAGE_RIGHT_*); the",
        " * secret page and the 32-byte test secret, public by design (Q5);",
        " * the measured domain, whose launch records end with the secret",
        " * page (Q7; M9's log, mvp/docs/log-profile.md, whose constants",
        " * follow); the management grants (BE_MVP_MGMT_*, Q3); the",
        " * accepted-exit set, M0's plus the denial and management entries;",
        " * and the configuration identity, which tools/policy-check.py",
        " * computed before this header.",
        " */",
        f"#define BE_MVP_SCENARIO_PAGES\t\tBE_MVP_C({len(pages)})"]
    asserts = []
    initializer = ["#define BE_MVP_SCENARIO_PAGE_INITIALIZER { \\"]
    for page in pages:
        name = f"BE_MVP_SCENARIO_PAGE{page['index']}_"
        offset = f" + BE_MVP_C(0x{page['index'] * 0x1000:x})" if page[
            "index"] else ""
        defines += [
            f"#define {name}GPA\tBE_MVP_C(0x{page['gpa']:x})",
            f"#define {name}HPA\tBE_MVP_C(0x{page['hpa']:x})",
            f"#define {name}BYTES\tBE_MVP_C(0x{page['bytes']:x})",
            f"#define {name}KIND\tBE_MVP_PAGE_{page['kind'].upper()}",
            f"#define {name}WRITER\t" + (f"BE_MVP_C({page['writer']})"
                                         if "writer" in page else
                                         "BE_MVP_PAGE_NONE"),
            f"#define {name}READER\tBE_MVP_C({page['reader']})"]
        for index, held in enumerate(page["rights"]):
            value = " | ".join(rights[right] for right in held)
            defines += [f"#define {name}DOMAIN{index}_RIGHTS \\",
                        f"\t({value})"] if len(held) > 1 else [
                f"#define {name}DOMAIN{index}_RIGHTS " +
                (f"({value})" if held else "BE_MVP_C(0)")]
        initializer += [
            f"\t{{ {name}GPA, {name}HPA, \\",
            f"\t  {name}BYTES, {name}KIND, \\",
            f"\t  {name}WRITER, {name}READER, \\",
            f"\t  {{ {name}DOMAIN0_RIGHTS, \\",
            f"\t    {name}DOMAIN1_RIGHTS }} }}, \\"]
        asserts += [
            f"_Static_assert({name}GPA ==",
            f"\t       BE_MVP_CHANNEL_GPA{offset} &&",
            f"\t       {name}HPA ==",
            f"\t       BE_MVP_CHANNEL_HPA{offset} &&",
            f"\t       {name}BYTES == BE_MVP_CHANNEL_BYTES &&"] + ([
                f"\t       {name}WRITER < BE_MVP_DOMAINS &&",
                f"\t       {name}WRITER != {name}READER &&"]
                if "writer" in page else []) + [
            f"\t       {name}READER < BE_MVP_DOMAINS,",
            f"\t       \"page {page['index']} is Q1's page {page['index']}, "
            "of the scenario's domains\");"]
    secret = sealed["secret_page"]
    defines += initializer + ["}"] + ([
        f"#define BE_MVP_SCENARIO_SECRET_PAGE\tBE_MVP_C({secret['index']})",
        "#define BE_MVP_SCENARIO_SECRET_HEX \\",
        f'\t"{sealed["secret"]}"'] + octet_lines(
        "BE_MVP_SCENARIO_SECRET", sealed["secret"]) + [
        f"#define BE_MVP_SCENARIO_MEASURED_DOMAIN\tBE_MVP_C({sealed['prot']})"]
        if secret else [
        f"/* A v{5 if 'remap' in sealed else 4} scenario's: no secret page "
        f"and no measured {'VS ' if 'remap' in sealed else ''}domain. */"]
        if "restart" not in sealed else [
        "/* A v6 scenario's: no secret page, and no MEASURED_DOMAIN: each VS",
        " * domain's launch records are its Image and its tree alone. */"]) + [
        f"#define BE_MVP_SCENARIO_GRANTS\t\tBE_MVP_C({len(grants)})"]
    initializer = ["#define BE_MVP_SCENARIO_GRANT_INITIALIZER { \\"]
    for index, grant in enumerate(grants):
        name = f"BE_MVP_SCENARIO_GRANT{index}_"
        defines += [
            f"#define {name}FROM\tBE_MVP_C({grant['from']})",
            f"#define {name}TO\tBE_MVP_C({grant['to']})",
            f"#define {name}PERMISSIONS \\",
            "\t(" + " | ".join(f"BE_MVP_MGMT_{permission.upper()}"
                               for permission in grant["permissions"]) + ")"]
        initializer += [f"\t{{ {name}FROM, {name}TO, \\",
                        f"\t  {name}PERMISSIONS }}, \\"]
        asserts += [
            f"_Static_assert({name}FROM < BE_MVP_DOMAINS &&",
            f"\t       {name}TO < BE_MVP_DOMAINS &&",
            f"\t       {name}FROM != {name}TO,",
            f"\t       \"grant {index} joins two of the scenario's "
            "domains\");"]
    defines += initializer + [
        "}",
        "#define BE_MVP_SCENARIO_ACCEPT_DENIAL\tBE_MVP_C("
        f"{int('denial' in sealed['accepted_exits'])})",
        "#define BE_MVP_SCENARIO_ACCEPT_MGMT\tBE_MVP_C("
        f"{int('mgmt' in sealed['accepted_exits'])})",
        "#define BE_MVP_SCENARIO_CONFIG_IDENTITY_HEX \\",
        f'\t"{sealed["config"]}"'] + octet_lines(
        "BE_MVP_SCENARIO_CONFIG_IDENTITY", sealed["config"]) + [""]
    asserts += [
        "_Static_assert(BE_MVP_SCENARIO_MEASURED_DOMAIN < BE_MVP_DOMAINS &&",
        "\t       BE_MVP_SCENARIO_SECRET_PAGE < BE_MVP_SCENARIO_PAGES,",
        '\t       "the measured domain and the secret page are the '
        'scenario\'s");'] if secret else []
    return defines, asserts


def states_header(sealed, binding, layout):
    """A v5 header's declared states and changes (planning/mvp-m16-design.md,
    4.2 to 4.5), in the order of mvp-remap.h's elements: the numbers of
    states and of changes; each state's pages, the page records above with
    the state's rights; each state's root for each VS domain, by index; for
    BE_MVP_REMAP_ROOTS_MAX roots, each one's expected hgatp, 0 for none;
    each change's states, by index, and its tick; each VS domain's extent,
    { 0, 0 } for one with one root; and, for its assertions, each extent's
    address and size. The limits and the bound are mvp-remap.h's alone."""
    remap, vmids = sealed["remap"], [domain["vmid"] for domain in binding]

    def c(value, form=""):
        return f"BE_MVP_C({value:{form}})" if value else "BE_MVP_C(0)"

    def initializer(name, rows):
        return [f"#define BE_MVP_SCENARIO_{name}_INITIALIZER {{ \\"] + [
            f"\t{{ {row} }}, \\" for row in rows] + ["}"]

    def rights(held):
        return "(" + " | ".join(f"BE_MVP_GSTAGE_RIGHT_{right.upper()}" for
                                right in held) + ")" if held else c(0)

    states = []
    for state in remap["held"]:
        records = []
        for page, row in zip(sealed["pages"], state):
            name = f"BE_MVP_SCENARIO_PAGE{page['index']}_"
            records.append(
                f"{{ {name}GPA, {name}HPA, \\\n\t    {name}BYTES, {name}KIND, "
                f"\\\n\t    {name}WRITER, {name}READER, \\\n\t    {{ " +
                ", \\\n\t      ".join(map(rights, row)) + " } }")
        states.append(", ".join(records))
    roots, path = remap["roots"], remap["path"]
    defines = [
        "/*",
        " * The declared states and their changes",
        " * (planning/mvp-m16-design.md, 4.2 to 4.5), in the order of",
        " * mvp-remap.h's elements: each state's pages, the page records",
        " * above with the state's rights; each state's root for each VS",
        " * domain, by index (0: the root in its pool; k: pool k of its",
        " * extent); each root's expected hgatp, 0 for none; each change's",
        " * states, by index, and its tick; and each VS domain's extent,",
        " * { 0, 0 } for one with one root.",
        " */",
        f"#define BE_MVP_SCENARIO_STATES\t\tBE_MVP_C({len(states)})",
        f"#define BE_MVP_SCENARIO_CHANGES\t\tBE_MVP_C({len(remap['ticks'])})"
        ] + initializer("STATE_PAGES", states) + initializer(
        "STATE_ROOTS", [", ".join(map(c, own)) for own in remap[
            "state_roots"]]) + initializer("ROOT_HGATP", [", ".join(c(hgatp(
                vmids[index], roots[index][root]) if root < len(roots[
                    index]) else 0, "#x") for index in range(DOMAINS))
                for root in range(layout["REMAP_ROOTS_MAX"])]) + initializer(
        "CHANGE", [", ".join(map(c, (path[at], path[at + 1], tick)))
                   for at, tick in enumerate(remap["ticks"])]) + initializer(
        "EXTENT", [", ".join(c(value, "#x") for value in remap[
            "extents"].get(index, (0, 0))) for index in range(DOMAINS)])
    asserts = []
    for index, (hpa, size) in sorted(remap["extents"].items()):
        name = f"BE_MVP_SCENARIO_EXTENT{index}_"
        defines += [f"#define {name}HPA\tBE_MVP_C({hpa:#x})",
                    f"#define {name}BYTES\tBE_MVP_C({size:#x})"]
        asserts += [
            f"_Static_assert({name}HPA % {name}BYTES == 0 &&",
            f"\t       {name}HPA >=",
            "\t       BE_MVP_MONITOR_HPA + BE_MVP_IMAGE_BYTES &&",
            f"\t       {name}HPA + {name}BYTES <=",
            "\t       BE_MVP_FEDORA_KERNEL_HPA,",
            f"\t       \"G{index}'s extent: aligned, in the free memory after "
            "the image\");"]
    return defines + [""], asserts


def restart_header(sealed):
    """A v6 header's restartable VS domains with their pristine copies,
    and its notification bindings, by the names that the monitor reads
    (planning/mvp-m18-design.md, 4.3 and 4.5); the assertions use the
    layout's names alone."""
    copies = {c["domain"]: c for c in sealed["restart"]["restartable"]}
    bindings, name = sealed["restart"]["bindings"], "BE_MVP_SCENARIO_PRISTINE"
    defines = [
        "/* The restartable VS domains, each with its pristine copy, and the",
        " * notification bindings (planning/mvp-m18-design.md, 4.3, 4.5). */",
        "#define BE_MVP_SCENARIO_RESTART\t\t1",
        "#define BE_MVP_SCENARIO_RESTARTABLE\tBE_MVP_C("
        f"{sum(1 << domain for domain in copies):#x})",
        f"#define {name}_DTB_OFFSET\tBE_MVP_C({PRISTINE_DTB_OFFSET:#x})",
        f"#define {name}_IMAGE_MAX\tBE_MVP_C({PRISTINE_DTB_OFFSET:#x})"]
    asserts = []
    for domain, copy_ in sorted(copies.items()):
        at = f"{name}{domain}_"
        defines += [f"#define {at}HPA\tBE_MVP_C({copy_['hpa']:#x})",
                    f"#define {at}BYTES\tBE_MVP_C({copy_['bytes']:#x})"]
        asserts += [
            f"_Static_assert({at}HPA >= BE_MVP_STAGING_HPA + "
            "BE_MVP_STAGING_BYTES &&",
            f"\t       {at}HPA + {at}BYTES <= BE_MVP_G0_HPA &&",
            f"\t       ({at}BYTES & ({at}BYTES - 1)) == 0 &&",
            f"\t       ({at}HPA & ({at}BYTES - 1)) == 0 &&",
            f"\t       {name}_DTB_OFFSET + BE_MVP_DTB_BYTES <= {at}BYTES,",
            f"\t       \"copy {domain} is naturally aligned in the free "
            "range, with its tree's room\");"]
    defines += [f"#define {name}_INITIALIZER {{ \\"] + [
        f"\t{{ {name}{domain}_HPA, {name}{domain}_BYTES }}, \\"
        if domain in copies else "\t{ BE_MVP_C(0), BE_MVP_C(0) }, \\"
        for domain in range(DOMAINS)] + [
        "}", f"#define BE_MVP_SCENARIO_NOTIFY_BINDINGS\tBE_MVP_C("
        f"{len(bindings)})"]
    initializer = ["#define BE_MVP_SCENARIO_NOTIFY_INITIALIZER { \\"]
    for index, binding in enumerate(bindings):
        at = f"BE_MVP_SCENARIO_NOTIFY{index}_"
        defines += [f"#define {at}FROM\tBE_MVP_C({binding['from']})",
                    f"#define {at}TO\tBE_MVP_C({binding['to']})",
                    f"#define {at}BITS\tBE_MVP_C({binding['bits']:#x})",
                    f"#define {at}RESTART\tBE_MVP_C({binding['restart']:#x})"]
        initializer += [f"\t{{ {at}FROM, {at}TO, \\",
                        f"\t  {at}BITS, {at}RESTART }}, \\"]
        asserts += [
            f"_Static_assert({at}FROM < BE_MVP_DOMAINS && {at}TO < "
            "BE_MVP_DOMAINS &&",
            f"\t       {at}FROM != {at}TO && {at}BITS != 0 &&",
            f"\t       ({at}BITS & {at}RESTART) == 0,",
            f"\t       \"binding {index} joins two VS domains, its bits "
            "apart from its restart bit\");"]
    return defines + initializer + ["}", ""], asserts


def header(name, binding, digest, layout, sealed=None, log=None):
    """The scenario's header; LOG, its log constants' lines
    (log_header())."""
    defines, asserts = (pages_header if sealed and "pages" in sealed else
                        channel_header)(sealed)
    if sealed and "remap" in sealed:
        more, checks = states_header(sealed, binding, layout)
        defines, asserts = defines + more, asserts + checks
    if sealed and "restart" in sealed:
        more, checks = restart_header(sealed)
        defines, asserts = defines + more, asserts + checks
    defines += log or []
    lines = [
        "/* SPDX-License-Identifier: GPL-3.0-only */",
        "/*",
        " * Generated by mvp/tools/gen-scenario.py; do not edit.",
        f" * Scenario {name}, scenario.json sha256 {digest}:",
        " * the binding of each domain to its hart, VMID, and root, which",
        " * the monitor validates at boot; hart IDs are names, not authority.",
        " */",
        "",
        "#ifndef BE_MVP_SCENARIO_H",
        "#define BE_MVP_SCENARIO_H",
        "",
        '#include "mvp-layout.h"',
        "",
        f'#define BE_MVP_SCENARIO_NAME\t\t"{name}"',
        f"#define BE_MVP_SCENARIO_HARTS\t\tBE_MVP_C({layout['HARTS']})",
    ]
    for domain in binding:
        index = domain["index"]
        lines += [
            f"#define BE_MVP_SCENARIO_DOMAIN{index}_HART\t"
            f"BE_MVP_C({domain['hart']})",
            f"#define BE_MVP_SCENARIO_DOMAIN{index}_VMID\t"
            f"BE_MVP_C({domain['vmid']})",
            f"#define BE_MVP_SCENARIO_DOMAIN{index}_ROOT\t"
            f"BE_MVP_C(0x{domain['root']:x})",
        ]
    lines += [
        "#define BE_MVP_SCENARIO_BINDINGS_INITIALIZER { \\",
        "\t{ BE_MVP_SCENARIO_DOMAIN0_HART, BE_MVP_SCENARIO_DOMAIN0_VMID, "
        "\\",
        "\t  BE_MVP_SCENARIO_DOMAIN0_ROOT }, \\",
        "\t{ BE_MVP_SCENARIO_DOMAIN1_HART, BE_MVP_SCENARIO_DOMAIN1_VMID, "
        "\\",
        "\t  BE_MVP_SCENARIO_DOMAIN1_ROOT }, \\",
        "}",
        "",
    ] + defines + [
        "#ifndef __ASSEMBLER__",
        "_Static_assert(BE_MVP_SCENARIO_HARTS == BE_MVP_HARTS,",
        '\t       "the scenario\'s platform is the layout\'s");',
        "_Static_assert(BE_MVP_SCENARIO_DOMAIN0_HART != BE_MVP_CONTROL_HART "
        "&&",
        "\t       BE_MVP_SCENARIO_DOMAIN1_HART != BE_MVP_CONTROL_HART &&",
        "\t       BE_MVP_SCENARIO_DOMAIN0_HART != "
        "BE_MVP_SCENARIO_DOMAIN1_HART &&",
        "\t       BE_MVP_SCENARIO_DOMAIN0_HART < BE_MVP_HARTS &&",
        "\t       BE_MVP_SCENARIO_DOMAIN1_HART < BE_MVP_HARTS,",
        '\t       "each domain has its own hart on the platform, never the '
        'control hart");',
        "_Static_assert(BE_MVP_SCENARIO_DOMAIN0_VMID == BE_MVP_G0_VMID &&",
        "\t       BE_MVP_SCENARIO_DOMAIN1_VMID == BE_MVP_G1_VMID &&",
        "\t       BE_MVP_SCENARIO_DOMAIN0_ROOT == BE_MVP_G0_ROOT_HPA &&",
        "\t       BE_MVP_SCENARIO_DOMAIN1_ROOT == BE_MVP_G1_ROOT_HPA,",
        '\t       "the scenario\'s VMIDs and roots are the layout\'s pools");',
    ] + asserts + [
        "#endif",
        "",
        "#endif",
    ]
    return "\n".join(lines) + "\n"


def expectations(scenario, binding, layout, digest, core_of):
    """{image: expectation} for the scenario, its variants, its probes;
    CORE_OF gives a binding's MVP core profile (core_config())."""
    name = scenario["name"]
    before, per_domain, after = control_lines(
        name, binding, layout, layout["OUTBOUND_RING_BYTES"],
        layout["RUN_BUDGET"], core=core_of(binding))
    common = {
        "schema": EXPECT_SCHEMA,
        "scenario": name,
        "scenario_sha256": digest,
        "terminal_regex": TERMINAL_REGEX,
        "domains": [{key: domain[key] for key in
                     ("index", "hart", "vmid", "root", "hgatp", "block",
                      "gpa", "hpa", "bytes", "prefix", "bootargs")}
                    for domain in binding],
        "domain_lines": scenario["expect"]["domain_lines"],
        "rejected": scenario["expect"]["rejected"],
        "counters": runtime_counters(scenario["expect"]["counters"],
                                     layout["RUN_BUDGET"], layout),
        "exit_classes": scenario["expect"]["exit_classes"],
        "concurrency": scenario["expect"]["concurrency"],
    }
    images = {name: dict(common, image=name, outcome={"pass": True},
                         toolchains=["gcc", "clang"],
                         control_lines=before,
                         domain_control_lines=per_domain,
                         final_lines=after)}
    for variant in own_variants(scenario):
        if variant in console_variants(scenario):
            continue  # console_images()
        outcome = {key: variant[key] for key in variant
                   if key not in ("name", "toolchains", "where", "change",
                                  "negative")}
        # The variant's one change shows in the lines that print it.
        changed = copy.deepcopy(binding)
        if "hart" in variant:
            changed[variant["domain"]]["hart"] = variant["hart"]
        lines = control_lines(
            name, changed, layout,
            number(variant.get("outbound_bytes",
                               layout["OUTBOUND_RING_BYTES"]), "outbound"),
            number(variant.get("run_budget_ticks", layout["RUN_BUDGET"]),
                   "budget"),
            "<N>" if variant.get("time_above_zero") else "0",
            core=core_of(changed))
        variant_budget = number(
            variant.get("run_budget_ticks", layout["RUN_BUDGET"]), "budget")
        images[variant["name"]] = dict(
            common, image=variant["name"], outcome=outcome,
            toolchains=variant["toolchains"], where=variant["where"],
            change=variant["change"], control_lines=lines[0],
            domain_control_lines=lines[1], final_lines=lines[2],
            counters=runtime_counters(scenario["expect"]["counters"],
                                      variant_budget, layout))
        if "negative" in variant:
            # M11-7: boundary_form() applies it (negative_form()).
            images[variant["name"]]["negative"] = copy.deepcopy(
                variant["negative"])
    for probe in scenario.get("probes", []):
        images[probe["name"]] = {
            "schema": EXPECT_SCHEMA, "scenario": name,
            "scenario_sha256": digest, "image": probe["name"],
            "terminal_regex": TERMINAL_REGEX,
            "toolchains": probe["toolchains"],
            "outcome": {"probe": True},
            "probe_lines": probe_lines(probe, layout),
            "control_lines": probe_control_lines(probe, binding, layout,
                                                 core_of(binding)),
            "final_lines": [line("BE_MVP:14 SHUTDOWN type=0 reason=0")],
            "domains": common["domains"],
        }
    return images


def role_lines(role, channel, entries):
    """A domain's lines after MVPINIT 02 (Markers): its role's MVPINIT 07
    CHANNEL line, then one MVPINIT 08 DENIED line per denied access."""
    pattern = channel["bytes"] - FLAG_BYTES
    out = [f"MVPINIT 07 CHANNEL role={role} gpa=0x{channel['gpa']:x} "
           f"bytes={pattern} digest=<x> " +
           (f"flag=0x{CHANNEL_FLAG:x}" if role == "writer" else
            "polls=<n> match=1")]
    return out + [denied_line(entry) for entry in entries]


def denied_line(entry):
    """M1's MVPINIT 08 DENIED line for one denied access (Markers)."""
    return (f"MVPINIT 08 DENIED n={entry['seq']} kind={entry['access']} "
            f"gpa={entry['gpa']} va=<v> pc=<p> signo=11 code=2 observed=1" +
            (" unchanged=1" if entry["kind"] == "read-only" else ""))


def mgmt_report(call):
    """A guest's MVPINIT 10 line for one management call (planning/
    mvp-m2-plan.md, Guest software): FID 0 and 1 by name, another by its
    number; a call of count n > 1 is a burst, its results run-length
    coded."""
    fid = MGMT_FIDS.get(call["fid"], str(call["fid"]))
    count = call.get("count", 1)
    return (f"MVPINIT 10 MGMT burst={count} fid={fid} target={call['target']}"
            f" results={call['result']}x{count}" if count > 1 else
            f"MVPINIT 10 MGMT fid={fid} target={call['target']} "
            f"result={call['result']}")


def role_lines_v3(role, index, sealed):
    """A v3 domain's lines after MVPINIT 02 (planning/mvp-m2-plan.md,
    Guest software): the kernel's line for the management module the init
    loads (MODULE_LINE), MVPINIT 07 PAGES with the pages its root maps,
    its child's MVPINIT 08 lines (M1's), then the host's answered requests
    and its management calls, its unanswered request after its granted
    pause, or the protected domain's management calls and its responses,
    each digest the HMAC-SHA-256 of the request."""
    calls = sealed["calls"][str(index)]
    out = [MODULE_LINE, f"MVPINIT 07 PAGES role={role} count="
           f"{sum(bool(page['rights'][index]) for page in sealed['pages'])}"
           ] + [denied_line(entry) for entry in sealed["denials"][str(index)]]
    answered = [item for item in sealed["requests"] if "digest" in item]
    if role == "prot":
        return out + [mgmt_report(call) for call in calls] + [
            f"MVPINIT 09 RESPONSE n={item['n']} digest={item['digest']}"
            for item in answered]
    paused = next(at for at, call in enumerate(calls) if call["fid"] == 0
                  and call["result"] == SBI_SUCCESS) + 1
    return out + [f"MVPINIT 09 REQUEST n={item['n']} digest={item['digest']}"
                  for item in answered] + [
        mgmt_report(call) for call in calls[:paused]] + [
        f"MVPINIT 09 REQUEST n={item['n']} timeout=1"
        for item in sealed["requests"] if "timeout" in item] + [
        mgmt_report(call) for call in calls[paused:]]


def deny_lines(binding, sealed):
    """Each domain's expected denials with the BE_MVP:DENY line hart 0
    prints for each (Markers): the GPA, htval = GPA >> 2, the cause, and
    the access fault injected for it (Q5); placeholders for the rest."""
    out = {}
    for domain in binding:
        rows = out[str(domain["index"])] = []
        for entry in sealed["denials"][str(domain["index"])]:
            gpa, cause = int(entry["gpa"], 16), CAUSES[entry["access"]]
            rows.append(dict(
                entry, cause=cause, injected=INJECTED[cause],
                htval=f"{gpa >> 2:#x}", line=line(
                    f"BE_MVP:DENY hart={domain['hart']} "
                    f"domain={domain['index']} seq={entry['seq']} "
                    f"kind={entry['kind']} cause={cause:#x} "
                    f"injected={INJECTED[cause]:#x} gpa={gpa:#x} "
                    f"htval={gpa >> 2:#x} htinst=<X> stval=<X> sepc=<X> "
                    "vsstatus=<X> vstvec=<X> ticks=<T> service=<T>")))
    return out


def expectations_v2(scenario, binding, layout, digest, sealed, report_sha):
    """{image: expectation} for a v2 scenario and its variants (schema
    be-mvp-expect-v2): v1's fields, with each domain's own required lines
    and their placeholders, the channel's two control lines, the expected
    denials, the exit sum, the accepted exits, and the authority report."""
    name, expect = scenario["name"], scenario["expect"]
    channel, report = sealed["channel"], sealed["report"]
    before, per_domain, after = control_lines(
        name, binding, layout, layout["OUTBOUND_RING_BYTES"],
        layout["RUN_BUDGET"], channel=channel, core=sealed["core"])
    lines = {}
    for domain in binding:
        index = domain["index"]
        own = lines[str(index)] = []
        for template in expect["domain_lines"]:
            own.append(template.replace("<bootargs>", domain["bootargs"]))
            if template.startswith("MVPINIT 02 "):
                own += role_lines(sealed["roles"][index], channel,
                                  sealed["denials"][str(index)])
    common = {
        "schema": EXPECT_SCHEMA_V2,
        "scenario": name,
        "scenario_sha256": digest,
        "terminal_regex": TERMINAL_REGEX,
        "domains": [dict({key: domain[key] for key in
                          ("index", "hart", "vmid", "root", "hgatp",
                           "block", "gpa", "hpa", "bytes", "prefix",
                           "bootargs")},
                         role=sealed["roles"][domain["index"]])
                    for domain in binding],
        "domain_lines": lines,
        "domain_placeholders": ROLE_PLACEHOLDERS,
        "rejected": expect["rejected"],
        "counters": runtime_counters(expect["counters"],
                                     layout["RUN_BUDGET"], layout),
        "exit_classes": expect["exit_classes"],
        "exit_sum": ["sbi", "denials"],
        "accepted_exits": sealed["accepted_exits"],
        "concurrency": expect["concurrency"],
        "denials": deny_lines(binding, sealed),
        "report": {"file": REPORT_FILE, "sha256": report_sha,
                   "configuration_identity":
                       report["identity"]["configuration_identity"],
                   "grants": len(report["grants"]),
                   "flows": report["flows"]},
    }
    images = {name: dict(common, image=name, outcome={"pass": True},
                         toolchains=["gcc", "clang"],
                         control_lines=before,
                         domain_control_lines=per_domain,
                         final_lines=after)}
    for variant in own_variants(scenario):
        if variant in console_variants(scenario):
            continue  # console_images()
        outcome = {key: variant[key] for key in variant
                   if key not in ("name", "toolchains", "where", "change",
                                  "accepted_exits")}
        image = dict(common, image=variant["name"], outcome=outcome,
                     toolchains=variant["toolchains"],
                     where=variant["where"], change=variant["change"],
                     control_lines=before, domain_control_lines=per_domain,
                     final_lines=after)
        variant_budget = number(
            variant.get("run_budget_ticks", layout["RUN_BUDGET"]), "budget")
        image["counters"] = runtime_counters(expect["counters"],
                                             variant_budget, layout)
        if "walked" in variant:
            # The refused check prints its DETAIL in place of the channel's
            # line, and no domain runs.
            image["control_lines"] = [
                entry for entry in before if not entry["template"]
                .startswith("BE_MVP:03 CHANNEL_CHECKED ")]
            outcome["detail_lines"] = [line(
                f"BE_MVP:DETAIL channel={channel['index']} "
                f"domain={variant['domain']} hart={variant['hart']} "
                f"walked={variant['walked']} declared={variant['declared']}")]
            outcome["absent"] = ["BE_MVP:03 CHANNEL_CHECKED"]
        if "first_fault" in variant:
            # M0's exit DETAIL for either domain's first denied access, from
            # VU mode (Q4: SPVP 0); nothing is logged or reported.
            outcome["detail_lines"] = [line(
                f"BE_MVP:DETAIL domain={fault['domain']} "
                f"hart={fault['hart']} cause={fault['cause']:#x} pc=<X> "
                f"tval=<X> htval={fault['htval']} htinst=<X> spvp=0 "
                "vsatp=<X> exits=<N>") for fault in variant["first_fault"]]
            outcome["absent"] = ["BE_MVP:DENY", "MVPINIT 08"]
            image["accepted_exits"] = variant["accepted_exits"]
        image["denials"] = {str(domain["index"]): [] for domain in binding}
        images[variant["name"]] = image
    return images


def page_lines(sealed, binding):
    """A v3 scenario's control-hart lines (planning/mvp-m2-plan.md,
    Markers): one :03 PAGE_CHECKED per page, its leaves from the report's
    derived flags; and a :05 PAGE_CLEARED per channel page, then the
    secret page's :05 SECRET_PLACED (its address and bytes, never its
    contents). M2's :06 MEASURED is gone: since M9 each domain's :06 LAUNCH
    is the log's (apply_log())."""
    level0 = ",".join(f"0x{page:x}" for page in sealed["level0"])
    checked, cleared = [], []
    for page in sealed["pages"]:
        ends = ("writer", "reader") if "writer" in page else ("reader",)
        checked.append(
            f"BE_MVP:03 PAGE_CHECKED page={page['index']} kind={page['kind']}"
            + "".join(f" {end}={page[end]}" for end in ends) +
            f" gpa=0x{page['gpa']:x} hpa=0x{page['hpa']:x} "
            f"bytes=0x{page['bytes']:x} level0={level0}" +
            "".join(f" {end}_pte=0x{page['leaves'][page[end]]:x}"
                    for end in ends) + f" config={sealed['config']}")
        cleared += [f"BE_MVP:05 PAGE_CLEARED page={page['index']} "
                    f"hpa=0x{page['hpa']:x} bytes=0x{page['bytes']:x} "
                    "ticks=<T>"] if page["kind"] == "channel" else []
    secret = sealed["secret_page"]
    return {"03": checked, "05": cleared + ([
        f"BE_MVP:05 SECRET_PLACED page={secret['index']} "
        f"hpa=0x{secret['hpa']:x} bytes=0x{SECRET_BYTES:x} ticks=<T>"]
        if secret else [])}


def mgmt_lines(binding, mgmt):
    """Each domain's management requests with the BE_MVP:MGMT line hart 0
    prints for each (planning/mvp-m2-plan.md, Markers): the requester's
    hart and domain, its sequence number, the function, the target, the
    signed result, and the target's state after a granted call (- for a
    refused one, but for a v6 refusal for that state, which names it:
    management_v6()); a v6 row's run, type, target run, and bits too, each
    after its field (planning/mvp-m18-design.md, 4.4)."""
    def v6(entry, key):
        return f"{key}={'none' if entry[key] is None else entry[key]} " \
            if key in entry else ""
    return {domain: [dict(entry, line=line(
        f"BE_MVP:MGMT hart={binding[int(domain)]['hart']} domain={domain} "
        f"{v6(entry, 'run')}seq={entry['seq']} fid={entry['fid_name']} "
        f"{v6(entry, 'type')}target={entry['target']} "
        f"{v6(entry, 'target_run')}{v6(entry, 'bits')}"
        f"result={entry['result']} "
        f"target_state={entry['target_state']} ticks=<T> service=<T>"))
        for entry in entries] for domain, entries in mgmt.items()}


def expectations_v3(scenario, binding, layout, digest, sealed, report_sha):
    """{image: expectation} for a v3 scenario and its four runtime
    negatives (schema be-mvp-expect-v3): v2's fields, with each role's
    lines, M1's exit sum, sbi's terms, among them the management requests
    (mgmt), which the :12 line does not print, so sbi less the printed
    terms, with each domain's count (sbi_derived), the pages and their
    leaves, the grants, the secret, the measured domain (its launch
    inputs are the log's, apply_log()), the requests with their digests,
    each domain's management calls with hart 0's lines, the pause and the
    termination, each domain's BE_MVP:11 line with spv=<S> (Plan revision
    M2-A.1), and each negative's failure (wrong-measurement's, the log's
    failed gate, apply_log())."""

    def derived(mgmt):
        # The plan's "counted in sbi": hart 0's requests, one per line.
        return {"mgmt": {domain: {"exact": len(entries)}
                         for domain, entries in mgmt.items()}}

    name, expect, report = scenario["name"], scenario["expect"], sealed[
        "report"]
    host, prot = sealed["host"], sealed["prot"]
    # A v4 scenario (check_v4()): no secret, measurement, or requests, and
    # its domain lines are the scenario's own.
    v4 = sealed["secret_page"] is None
    hart = [domain["hart"] for domain in binding]
    extra = page_lines(sealed, binding)
    # The host's DOMAIN_SHUTDOWN shows its refused calls (its FID 7,
    # answered on its hart): the counters' exact value.
    refused = str(expect["counters"].get("refused", {}).get("exact", "<N>"))
    before, per_domain, after = control_lines(
        name, binding, layout, layout["OUTBOUND_RING_BYTES"],
        layout["RUN_BUDGET"], extra=extra, refused=refused, spv=SPV,
        core=sealed["core"])
    # The protected domain ends paused, then terminated, by the host, its
    # launch register unaltered (Markers; M9's D-9: apply_log() writes it).
    per_domain[str(prot)] = per_domain[str(prot)][:1] + [line(
        f"BE_MVP:12 DOMAIN_PAUSED hart={hart[prot]} domain={prot} "
        f"by={host} exits=<N> ticks=<T>"), line(
        f"BE_MVP:12 DOMAIN_TERMINATED hart={hart[prot]} domain={prot} "
        f"by={host} exits=<N> sha256=- ticks=<T>")]
    lines = {}
    for domain in binding:
        index = domain["index"]
        role = sealed["roles"][index]
        own = lines[str(index)] = []
        for template in expect["domain_lines"][role]:
            own.append(template.replace("<bootargs>", domain["bootargs"]))
            if template.startswith("MVPINIT 02 ") and not v4:
                own += role_lines_v3(role, index, sealed)
    mgmt = mgmt_lines(binding, sealed["mgmt"])
    paused = next(entry["seq"] for entry in mgmt[str(host)]
                  if entry["fid_name"] == "pause" and entry["result"] == 0)
    common = {
        "schema": EXPECT_SCHEMA_V3,
        "scenario": name,
        "scenario_sha256": digest,
        "terminal_regex": TERMINAL_REGEX,
        "domains": [dict({key: domain[key] for key in
                          ("index", "hart", "vmid", "root", "hgatp",
                           "block", "gpa", "hpa", "bytes", "prefix",
                           "bootargs")},
                         role=sealed["roles"][domain["index"]])
                    for domain in binding],
        "domain_lines": lines,
        "domain_placeholders": ROLE_PLACEHOLDERS,
        "rejected": expect["rejected"],
        "counters": runtime_counters(expect["counters"],
                                     layout["RUN_BUDGET"], layout),
        "exit_classes": expect["exit_classes"],
        "exit_sum": ["sbi", "denials"],
        "sbi_terms": [term for term in expect["exit_classes"]
                      if term not in ("ipi", "tick")] + ["mgmt"],
        "sbi_derived": derived(mgmt),
        "accepted_exits": sealed["accepted_exits"],
        "concurrency": expect["concurrency"],
        "denials": deny_lines(binding, sealed),
        "report": {"file": REPORT_FILE, "sha256": report_sha,
                   "configuration_identity": sealed["config"],
                   "grants": len(report["grants"]),
                   "flows": report["flows"],
                   "management": expect["report"]["management"]},
        "pages": [dict({key: page[key] for key in page if key not in (
            "gpa", "hpa", "bytes", "leaves")}, gpa=f"{page['gpa']:#x}",
            hpa=f"{page['hpa']:#x}", bytes=f"{page['bytes']:#x}",
            leaves=[None if leaf is None else f"{leaf:#x}"
                    for leaf in page["leaves"]]) for page in sealed["pages"]],
        "grants": sealed["grants"],
        "mgmt": mgmt,
        "order": [entry["template"].split(" exits=")[0] for entry in
                  per_domain[str(prot)][1:] + per_domain[str(host)][1:]] + [
            "BE_MVP:13 RUN_COMPLETE"],
    }
    if v4:
        # The report's analyses, its units, and the unit's derived state
        # (unit_state(), its file beside the expectations' directory).
        common.update(schema=EXPECT_SCHEMA_V4, units=sealed["units"],
                      unit_state=UNIT_STATE_FILES[1])
        common["report"]["checks"] = [entry["analysis"]
                                      for entry in report["checks"]]
    else:
        common.update({
            "secret_hex": sealed["secret"],
            "secret": {"page": sealed["secret_page"]["index"],
                       "hpa": f"{sealed['secret_page']['hpa']:#x}",
                       "bytes": SECRET_BYTES},
            "measurement": {"domain": prot, "hart": hart[prot]},
            "requests": {"hmac": HMAC_TEXT, "requester": host,
                         "server": prot, "messages": sealed["requests"],
                         "unanswered_after_seq": paused}})
    images = {name: dict(common, image=name, outcome={"pass": True},
                         toolchains=["gcc", "clang"],
                         control_lines=before,
                         domain_control_lines=per_domain,
                         final_lines=after)}
    for variant in own_variants(scenario):
        if variant in console_variants(scenario):
            continue  # console_images()
        outcome = {key: variant[key] for key in variant
                   if key not in ("name", "toolchains", "where", "change",
                                  "mgmt")}
        if variant.get("pass"):
            # self-report-flip (M9, D-4): the scenario's own run; its log
            # and its finding are apply_log()'s. A breach image (M11-7) is
            # the scenario's own run too, its hooked VS domain, or since
            # M11-8 the control role, named with its hart.
            breach = outcome.pop("breach", None)
            images[variant["name"]] = dict(
                copy.deepcopy(images[name]), image=variant["name"],
                outcome=outcome, toolchains=variant["toolchains"],
                where=variant["where"], change=variant["change"])
            if breach is not None:
                images[variant["name"]]["breach"] = {
                    "domain": breach, "hart": layout["CONTROL_HART"]
                    if breach == BREACH_CONTROL else binding[breach]["hart"]}
            continue
        image = dict(common, image=variant["name"], outcome=outcome,
                     toolchains=variant["toolchains"],
                     where=variant["where"], change=variant["change"],
                     control_lines=before, domain_control_lines=per_domain,
                     final_lines=after, order=[],
                     denials={str(index): [] for index in range(DOMAINS)},
                     mgmt={str(index): [] for index in range(DOMAINS)})
        variant_budget = number(
            variant.get("run_budget_ticks", layout["RUN_BUDGET"]), "budget")
        image["counters"] = runtime_counters(expect["counters"],
                                             variant_budget, layout)
        if variant["fail"] == "gstage":
            # The page check prints the pages' lines only after every page
            # passes, so the refused page's DETAIL stands in place of all
            # three, and no domain runs.
            image["control_lines"] = [entry for entry in before if not entry[
                "template"].startswith("BE_MVP:03 PAGE_CHECKED ")]
            outcome["detail_lines"] = [line(
                f"BE_MVP:DETAIL page={variant['page']} "
                f"domain={variant['domain']} hart={variant['hart']} "
                f"walked={variant['walked']} declared={variant['declared']}")]
            outcome["absent"] = ["BE_MVP:03 PAGE_CHECKED"]
        elif variant["fail"] == "measurement":
            # The image carries the protected domain's expected launch
            # register with bit 0 of its first byte flipped (Q16); its
            # failed gate's lines are the log's (apply_log()).
            pass
        else:
            # no-grant-check: hart 0 delivers the protected domain's
            # terminate 0, which ends the host wherever its run is, and the
            # run, the protected domain never ending, times out under the
            # variant's budget. The host's lines and denials are a prefix
            # of its own (terminated); the protected domain's lines end at
            # its management calls, its responses then depending on what
            # the host had requested. DOMAIN_TERMINATED carries the host's
            # launch register (M9's D-9; apply_log()).
            budget = number(variant["run_budget_ticks"], "run_budget_ticks")
            image["control_lines"], chains, _ = control_lines(
                name, binding, layout, layout["OUTBOUND_RING_BYTES"], budget,
                extra=extra, spv=SPV, core=sealed["core"])
            killed = line(f"BE_MVP:12 DOMAIN_TERMINATED hart={hart[host]} "
                          f"domain={host} by={prot} exits=<N> sha256=- "
                          "ticks=<T>")
            chains[str(host)] = chains[str(host)][:1] + [killed]
            chains[str(prot)] = chains[str(prot)][:1]
            image["mgmt"] = unchecked = mgmt_lines(binding,
                                                   sealed["unchecked"])
            image["domain_control_lines"] = chains
            image["denials"] = common["denials"]
            served = lines[str(prot)]
            cut = max(at for at, text in enumerate(served) if text.startswith(
                ("MVPINIT 07 ", "MVPINIT 08 "))) + 1
            image["domain_lines"] = {
                str(host): lines[str(host)], str(prot): served[:cut] + [
                    mgmt_report(call) for call in variant["mgmt"][str(prot)]]}
            outcome["required_lines"] = [unchecked[str(prot)][0]["line"],
                                         killed]
            outcome["absent"] = ["BE_MVP:12 DOMAIN_PAUSED",
                                 "BE_MVP:12 DOMAIN_SHUTDOWN", "BE_MVP:13",
                                 "BE_MVP:14"]
            outcome["prefix_domains"] = [host]
        image["sbi_derived"] = derived(image["mgmt"])
        images[variant["name"]] = image
    return images



def expectations_v5(scenario, binding, layout, digest, sealed, report_sha):
    """{image: expectation} for a v5 scenario (schema be-mvp-expect-v5,
    planning/mvp-m16-design.md, 4.10): v2's fields for two Linux guests
    that each end themselves, each VS domain's lines its role's, with v3's
    pages and their union's leaves; no denials, since what a guest is
    refused depends on the state in force; the control hart's :03 lines
    of the states in place of the pages' PAGE_CHECKED (every further
    root's, by VS domain and root; every state's leaf, by state, VS
    domain, and page; every extent's; then the counts'), and the pages'
    PAGE_CLEARED; and protocol, which the capture checker and the judge
    take: a step's bound, each state's roots, hgatp values, leaves, and
    accesses, each change's steps and bound, the state at the end, the
    extents, and each VS domain's regimes and count of changes of
    regime."""
    name, expect, remap = scenario["name"], scenario["expect"], sealed[
        "remap"]
    hart, vmid = ([domain[key] for domain in binding] for key in (
        "hart", "vmid"))
    roots, steps, bound = remap["roots"], remap["steps"], remap["bound"]
    held, leaves, path = remap["held"], remap["leaves"], remap["path"]
    owned, placed = remap["state_roots"], sorted(remap["extents"].items())
    regime = {(): "none", ("read",): "r", ("read", "write"): "rw"}

    def hexed(value):
        return None if value is None else f"{value:#x}"

    def root(state, index):
        return roots[index][owned[state][index]]

    def regimes(index):
        seen = [regime[tuple(held[state][0][index])] for state in path]
        return [now for at, now in enumerate(seen)
                if not at or now != seen[at - 1]]

    states = [
        f"BE_MVP:03 STATE_ROOT_REWALKED domain={index} hart={hart[index]} "
        f"root={at} pool={pool:#x} hgatp={hgatp(vmid[index], pool):#x}"
        for index in range(DOMAINS)
        for at, pool in enumerate(roots[index]) if at] + [
        f"BE_MVP:03 STATE_CHECKED state={state} domain={index} "
        f"hart={hart[index]} root={owned[state][index]} page={page} "
        f"pte={leaves[state][page][index] or 0:#x}"
        for state in range(len(held)) for index in range(DOMAINS)
        for page in range(len(held[state]))] + [
        f"BE_MVP:03 EXTENT_WRITTEN domain={index} hart={hart[index]} "
        f"extent={hpa:#x} bytes={size:#x} roots={len(roots[index])} "
        f"states={len(held)}" for index, (hpa, size) in placed] + [
        f"BE_MVP:03 STATES_CHECKED states={len(held)} changes={len(steps)} "
        f"steps={sum(map(len, steps))} bound={bound} "
        f"config={sealed['config']}"]
    before, per_domain, after = control_lines(
        name, binding, layout, layout["OUTBOUND_RING_BYTES"],
        layout["RUN_BUDGET"], extra={"03": states, "05": page_lines(
            sealed, binding)["05"]}, core=sealed["core"])
    protocol = {
        "step_bound_ticks": bound,
        "states": [{"index": state, "name": remap["names"][state],
                    "domains": [{
                        "domain": index, "hart": hart[index],
                        "root": owned[state][index],
                        "root_hpa": hexed(root(state, index)),
                        "hgatp": hexed(hgatp(vmid[index], root(state, index))),
                        "pages": [{
                            "page": page, "rights": rights[index],
                            "leaf": hexed(leaves[state][page][index]),
                            "load": "allowed" if rights[index] else
                            "unmapped", "store": "allowed" if "write" in
                            rights[index] else "read-only" if rights[index]
                            else "unmapped"}
                            for page, rights in enumerate(held[state])]}
                        for index in range(DOMAINS)]}
                   for state in range(len(held))],
        "changes": [{"index": at, "from": path[at], "to": path[at + 1],
                     "tick": tick, "bound_ticks": bound * len(steps[at]),
                     "steps": [{"domain": index, "hart": hart[index],
                                "kind": kind} for index, kind in steps[at]]}
                    for at, tick in enumerate(remap["ticks"])],
        "last_state": path[-1],
        "extents": [{"domain": index, "hart": hart[index],
                     "hpa": hexed(hpa), "bytes": hexed(size),
                     "states_page": hexed(hpa),
                     "roots": [hexed(pool) for pool in roots[index][1:]]}
                    for index, (hpa, size) in placed],
        "regimes": {str(index): regimes(index) for index in range(DOMAINS)},
        "guest_changes": {str(index): count
                          for index, count in enumerate(remap["counts"])}}
    common = {
        "schema": EXPECT_SCHEMA_V5,
        "scenario": name,
        "scenario_sha256": digest,
        "terminal_regex": TERMINAL_REGEX,
        "domains": [dict({key: domain[key] for key in
                          ("index", "hart", "vmid", "root", "hgatp",
                           "block", "gpa", "hpa", "bytes", "prefix",
                           "bootargs")},
                         role=sealed["roles"][domain["index"]])
                    for domain in binding],
        "domain_lines": {str(domain["index"]): [
            template.replace("<bootargs>", domain["bootargs"])
            for template in expect["domain_lines"][sealed["roles"][
                domain["index"]]]] for domain in binding},
        "domain_placeholders": ROLE_PLACEHOLDERS,
        "rejected": expect["rejected"],
        "counters": runtime_counters(expect["counters"],
                                     layout["RUN_BUDGET"], layout),
        "exit_classes": expect["exit_classes"],
        "exit_sum": ["sbi", "denials"],
        "accepted_exits": sealed["accepted_exits"],
        "concurrency": expect["concurrency"],
        "report": {"file": REPORT_FILE, "sha256": report_sha,
                   "configuration_identity": sealed["config"],
                   "grants": len(sealed["report"]["grants"]),
                   "flows": sealed["report"]["flows"]},
        "pages": [dict({key: page[key] for key in page if key not in (
            "gpa", "hpa", "bytes", "leaves")}, **{key: hexed(page[key])
                                                  for key in ("gpa", "hpa",
                                                              "bytes")},
            leaves=[hexed(leaf) for leaf in page["leaves"]])
            for page in sealed["pages"]],
        "protocol": protocol,
    }
    return {name: dict(common, image=name, outcome={"pass": True},
                       toolchains=["gcc", "clang"], control_lines=before,
                       domain_control_lines=per_domain, final_lines=after)}

def expectations_v6(scenario, binding, layout, digest, sealed, report_sha):
    """{image: expectation} for a v6 scenario (schema be-mvp-expect-v6,
    planning/mvp-m18-design.md, 4.13): v3's fields without the secret and
    the requests, each VS domain's lines given once (the capture checker
    applies a restartable VS domain's to each of its runs, which the
    judge declares); hart 0's COPY_FILLED for each pristine copy, each
    DOMAIN_SHUTDOWN with its take count (the run's FID 5 calls, which
    sbi= counts, so that take is one of sbi's terms, a printed one), and
    the MGMT rows in their v6 form (mgmt_lines()); the measured VS domain,
    whose launch inputs are the log's (apply_log()); and the restart
    section: each restartable VS domain's copy and offsets, and each
    binding's bits and restart bit."""
    name, expect, report = scenario["name"], scenario["expect"], sealed[
        "report"]
    extra = page_lines(sealed, binding)
    extra["06"] = [f"BE_MVP:06 COPY_FILLED domain={c['domain']} copy="
                   f"{c['hpa']:#x} image_bytes=<K> dtb_bytes="
                   f"{layout['DTB_BYTES']:#x} ticks=<T>"
                   for c in sealed["restart"]["restartable"]]
    before, per_domain, after = control_lines(
        name, binding, layout, layout["OUTBOUND_RING_BYTES"],
        layout["RUN_BUDGET"], extra=extra, refused=str(expect["counters"].get(
            "refused", {}).get("exact", "<N>")), spv=SPV, core=sealed["core"])
    for chain in per_domain.values():
        chain[-1] = line(chain[-1]["template"].replace(
            " lines=<N> ", " lines=<N> take=<N> "))
    mgmt = mgmt_lines(binding, sealed["mgmt"])
    images = {name: {
        "schema": EXPECT_SCHEMA_V6, "scenario": name,
        "scenario_sha256": digest, "terminal_regex": TERMINAL_REGEX,
        "domains": [dict({key: domain[key] for key in (
            "index", "hart", "vmid", "root", "hgatp", "block", "gpa", "hpa",
            "bytes", "prefix", "bootargs")}, role=sealed["roles"][domain[
                "index"]]) for domain in binding],
        "domain_lines": {str(domain["index"]): [
            template.replace("<bootargs>", domain["bootargs"])
            for template in expect["domain_lines"][sealed["roles"][
                domain["index"]]]] for domain in binding},
        "domain_placeholders": ROLE_PLACEHOLDERS,
        "rejected": expect["rejected"],
        "counters": runtime_counters(expect["counters"],
                                     layout["RUN_BUDGET"], layout),
        "exit_classes": expect["exit_classes"],
        "exit_sum": ["sbi", "denials"],
        "sbi_terms": [term for term in expect["exit_classes"]
                      if term not in ("ipi", "tick")] + ["mgmt", "take"],
        "sbi_derived": {"mgmt": {domain: {"exact": len(entries)}
                                 for domain, entries in mgmt.items()}},
        "accepted_exits": sealed["accepted_exits"],
        "concurrency": expect["concurrency"],
        "denials": deny_lines(binding, sealed),
        "report": dict(expect["report"], file=REPORT_FILE, sha256=report_sha,
                       configuration_identity=sealed["config"]),
        "pages": [dict({key: page[key] for key in page if key not in (
            "gpa", "hpa", "bytes", "leaves")}, **{key: hex(page[key])
                                                  for key in ("gpa", "hpa",
                                                              "bytes")},
            leaves=[None if leaf is None else hex(leaf)
                    for leaf in page["leaves"]]) for page in sealed["pages"]],
        "grants": sealed["grants"], "mgmt": mgmt,
        "measurement": {"domain": 1, "hart": binding[1]["hart"]},
        "restart": {"restartable": [dict(c, hpa=hex(c["hpa"]), bytes=hex(
            c["bytes"]), image_offset="0x0", dtb_offset=hex(
            PRISTINE_DTB_OFFSET)) for c in sealed["restart"]["restartable"]],
            "bindings": [dict(b, bits=hex(b["bits"]), restart=hex(b[
                "restart"])) for b in sealed["restart"]["bindings"]]},
        "image": name, "outcome": {"pass": True}, "toolchains": [
            "gcc", "clang"], "control_lines": before,
        "domain_control_lines": per_domain, "final_lines": after}}
    return images

# ---------------------------------------------- M7-4: the console variants
# planning/mvp-m7-plan.md, Q4, Q8, Q12, Q15, D-2, D-4, D-5, and D-11: each
# scenario's `shell` variant, SCENARIO-shell, whose domains with
# rdinit=/init-shell hold the console input grant (anchor's protected
# domain keeps its role and no grant, Q27) and whose session file is typed
# in QEMU
# (tests/session-typist.py); and two-guests' QEMU-only `hostile` variant,
# G0 with /init-hostile and no grant (D-4). A console variant names, per
# domain, its init variant or null ("rdinit") and, with a grant, each
# domain's grant ("console_input") and its session ("session"); its
# monitor seals the grants (config_source()), and its DTBs are
# tools/gen-dts.py's variants of the scenario's.
CONSOLE_KEYS = {"rdinit", "console_input", "session"}
SHELL_INIT, HOSTILE_INIT = "/init-shell", "/init-hostile"
CONSOLE_DTBS = {SHELL_INIT: {1: "shell", 2: "te-poc-shell", 3: "anchor-shell"},
                HOSTILE_INIT: {1: "hostile"}}
SESSION_SCHEMA = "be-mvp-session-v1"
SESSION_FIELDS = {"spdx", "copyright", "purpose", "trust", "scope", "schema",
                  "name", "steps"}
SESSION_NAME = r"sessions/[a-z][a-z0-9-]{0,31}\.json"
# The negatives (Q8) and the drop each provokes, its first one printing
# BE_MVP:17; the typed text of each, the run nonce, the shell's prompt,
# and the line mode's end (Enter, CR). The focus prefix is mvp-input.h's
# (Q1), `~`, 0x7e, which BE_MVP:15 prints.
SESSION_NEGATIVES = {"before-focus": "no-focus", "no-grant": "no-grant",
                     "bad-sequence": "bad-sequence", "literal": None}
FOCUS_PREFIX, INPUT_PREFIX = "~", 0x7e
ENTER, NONCE, NONCE_TEMPLATE = "\r", "NONCE", "<nonce>"
NONCE_REGEX = r"[0-9a-f]{16}"
PROMPT = "# "
# `~~` at a line's start delivers one `~`, which the shell expands to its
# HOME, /, so the literal negative's line runs //bin/echo.
NEGATIVE_TEXT = {"before-focus": "echo before-focus" + ENTER,
                 "bad-sequence": FOCUS_PREFIX + "x",
                 "literal": FOCUS_PREFIX * 2 + "/bin/echo literal" + ENTER}
LITERAL_LINES = (PROMPT + "~/bin/echo literal", "literal")
SHELL_START = "MVPINIT 11 SHELL tty=/dev/hvc0 role={}"
SHELL_END = ["MVPINIT 11 SHELL exit=0", "MVPINIT 05 RESULT pass",
             "MVPINIT 06 POWER_OFF", "[<s>] reboot: Power down"]
RUN_LINE = "[<s>] Run {} as init process"
# A session's words: printable, and the shell's own (no quoting, glob,
# expansion, or redirection), NONCE among them.
WORD = r"[A-Za-z0-9_.:=/@%+,-]+"
WORDS = rf"{WORD}(?: {WORD})*"
# D-2's documented output bound: a step's expected lines, each one LINE
# record (a 16-byte header and its payload padded to 8), each placeholder
# counted as 64 bytes, and 512 bytes of slack, within the outbound ring's
# peak budget, BE_MVP_RING_PEAK_BUDGET.
RECORD_HEADER, PLACEHOLDER_BYTES, BOUND_SLACK = 16, 64, 512
# The hostile guest's look-alike lines (guest/mvp-init.c, /init-hostile).
FORGED = ["BE_MVP:13 RUN_COMPLETE forged", "BE_MVP_G1: forged"]
LINE_BYTES = 256
# A kernel line's stamp at boot, "[    0.000000]".
STAMP_BYTES = 14


def session_context(sealed, bins):
    """What a session's commands print from (session_command()): each
    domain's role and denials, the channel's GPA, the secret, and the
    count of /bin's entries."""
    return {"roles": sealed["roles"] if sealed else [None] * DOMAINS,
            "bins": bins,
            "channel": sealed["channel"]["gpa"] if sealed and
            "channel" in sealed else None,
            "secret": sealed.get("secret") if sealed else None,
            "denials": [sealed["denials"][str(index)] if sealed else []
                        for index in range(DOMAINS)]}


def console_variants(scenario):
    """The scenario's console variants, in order."""
    return [variant for variant in scenario.get("variants", [])
            if CONSOLE_KEYS & set(variant)]


def check_console(scenario, binding, layout, dts, version):
    """M7-4's rules for each console variant: its keys, one init variant
    per domain (a shell, the hostile guest, or none), a grant exactly where
    a shell runs (never the protected domain's, Q27), a session where
    there is a grant, a passing outcome, and each domain's bootargs those
    of tools/gen-dts.py's DTB variant, the scenario's with the init's
    rdinit= before the "--"; returns {name: [bootargs]}."""
    out = {}
    roles = [domain.get("role") for domain in scenario["domains"]]
    for variant in console_variants(scenario):
        name = variant["name"]
        require(set(variant) <= CONSOLE_KEYS | {
            "name", "toolchains", "where", "change", "pass"} and
            variant.get("pass") is True, f"variant {name} is a console "
            "variant with other keys, or one that does not pass")
        inits = variant.get("rdinit")
        require(isinstance(inits, list) and len(inits) == DOMAINS and all(
            init in (None, SHELL_INIT, HOSTILE_INIT) for init in inits) and
            any(inits), f"variant {name}.rdinit is not each domain's init "
            "variant, a shell or the hostile guest, or null")
        grants = variant.get("console_input", [False] * DOMAINS)
        require(isinstance(grants, list) and len(grants) == DOMAINS and all(
            isinstance(grant, bool) for grant in grants),
            f"variant {name}.console_input is not each domain's grant")
        require(grants == [init == SHELL_INIT for init in inits],
                f"variant {name} grants console input other than to the "
                "domains its shells run in")
        require("prot" not in [role for role, grant in zip(roles, grants)
                               if grant], f"variant {name} grants console "
                "input to the protected domain (Q27)")
        require(("session" in variant) == any(grants) and
                ("console_input" in variant) == any(grants),
                f"variant {name} names a session and grants where it has a "
                "shell, and only there")
        # One shell variant per scenario, named for it: image names are
        # unique across the scenarios' expectations (tools/evidence.py).
        require(not any(grants) or name == f"{scenario['name']}-shell",
                f"variant {name} has a shell but is not named "
                f"{scenario['name']}-shell")
        require(HOSTILE_INIT not in inits or version == 1,
                f"variant {name}: the hostile guest is two-guests'")
        bootargs = []
        for index, (domain, init) in enumerate(zip(binding, inits)):
            base = domain["bootargs"]
            if init is None:
                bootargs.append(base)
                continue
            dtb = CONSOLE_DTBS[init].get(version)
            require(dtb is not None, f"variant {name}: no DTB of {init} for "
                    "this scenario")
            wanted = dts.values(layout, index, dtb)["BOOTARGS"]
            require(wanted == base.replace(" -- ", f" rdinit={init} -- ", 1),
                    f"variant {name}: G{index}'s DTB {dtb} is not the "
                    f"scenario's with rdinit={init}")
            bootargs.append(wanted)
        out[name] = bootargs
    return out


def load_session(scenario_path, name):
    """A console variant's session file (Q8): (the session, its SHA-256),
    each step one of {"focus": "g<d>"}, {"send": LINE}, {"expect":
    TEXT}, or {"negative": KIND}, LINE and TEXT printable ASCII, LINE
    never at a prefix."""
    require(isinstance(name, str) and re.fullmatch(SESSION_NAME, name),
            f"session {name!r} is not sessions/<name>.json")
    data = (pathlib.Path(scenario_path).parent / name).read_bytes()
    return parse_session(json.loads(data), name), \
        hashlib.sha256(data).hexdigest()


def parse_session(session, name):
    """A session file's content (load_session()), its steps checked."""
    require(isinstance(session, dict), "the session is not an object")
    known(session, SESSION_FIELDS, "the session")
    require(session.get("schema") == SESSION_SCHEMA,
            f"the session's schema is not {SESSION_SCHEMA}")
    require(session.get("name") == pathlib.PurePosixPath(name).stem,
            f"the session {name} is not named for its file")
    steps = session.get("steps")
    require(isinstance(steps, list) and steps, "the session has no steps")
    for index, step in enumerate(steps):
        where = f"session step {index}"
        require(isinstance(step, dict) and len(step) == 1,
                f"{where} is not one action")
        (kind, value), = step.items()
        require(kind in ("focus", "send", "expect", "negative"),
                f"{where}: unknown action {kind!r}")
        if kind == "focus":
            require(value in [f"g{index}" for index in range(DOMAINS)],
                    f"{where}: focus {value!r} names no domain")
        elif kind == "negative":
            require(value in SESSION_NEGATIVES,
                    f"{where}: unknown negative {value!r}")
        else:
            require(isinstance(value, str) and
                    re.fullmatch(r"[ -~]{1,120}", value) and
                    value == value.strip(), f"{where}: {kind} {value!r} is "
                    "not 1 to 120 printable bytes")
            require(kind != "send" or not value.startswith(FOCUS_PREFIX),
                    f"{where}: a line begins with the focus prefix")
    return session


def session_bound(lines, budget, where):
    """D-2: a step's expected lines within the outbound ring's peak budget
    (RECORD_HEADER, PLACEHOLDER_BYTES, BOUND_SLACK)."""
    total = BOUND_SLACK
    for text in lines:
        size = len(text) + PLACEHOLDER_BYTES * len(re.findall(
            r"<[A-Za-z]+>", text))
        # One record per 256 bytes of line, each with its header and at
        # most 7 bytes of padding.
        records = max(1, -(-size // LINE_BYTES))
        total += records * (RECORD_HEADER + 8) + size
    require(total <= budget, f"{where}: its expected output, {total} bytes "
            f"with slack, could exceed the outbound ring's peak budget "
            f"0x{budget:x} (D-2)")
    return total


def session_command(command, domain, context, state, where):
    """The lines one typed COMMAND makes DOMAIN print after its echo, as
    templates, and what it adds to the run (STATE: the channel's text,
    each domain's demonstrated denials and management calls, the requests,
    the module, the ended domains)."""
    role, record = context["roles"][domain], context["denials"][domain]
    if command == "exit":
        state["ended"].add(domain)
        return list(SHELL_END)
    match = re.fullmatch(rf"echo ({WORDS})", command)
    if match:
        return [match.group(1).replace(NONCE, NONCE_TEMPLATE)]
    if command == "ls /bin | wc -l":
        return [str(context["bins"])]
    match = re.fullmatch(rf"be-chan write ({WORDS})", command)
    if match or command == "be-chan read":
        require(role == "writer" or command == "be-chan read" and
                role == "reader", f"{where}: {command!r} in a domain whose "
                f"role is {role}")
        if match:
            text = match.group(1)
            size = len(text.replace(NONCE, "0" * 16))
            require(size <= 64, f"{where}: the channel's text is over 64 "
                    "bytes")
            state["text"] = (text.replace(NONCE, NONCE_TEMPLATE), size)
        require("text" in state, f"{where}: a read before any write")
        text, size = state["text"]
        return [f"MVPINIT 12 CHAN {'write' if match else 'read'} "
                f"gpa=0x{context['channel']:x} bytes={size} text={text}"]
    match = re.fullmatch(r"be-deny (load-unmapped|store-shared)", command)
    if match:
        access = "load" if match.group(1) == "load-unmapped" else "store"
        entry = next((entry for entry in record if entry["access"] ==
                      access), None)
        shown = state["denials"][domain]
        require(entry is not None and entry["gpa"] not in [
            row["gpa"] for row in shown], f"{where}: {command!r}: the role "
            f"has no {access} to deny, or it was denied already")
        shown.append(dict(entry, seq=len(shown) + 1))
        return [denied_line(entry)]
    match = re.fullmatch(r"be-anchor request ([1-9][0-9]{0,8})", command)
    if match or command in ("be-anchor pause", "be-anchor terminate"):
        require(role == "host", f"{where}: {command!r} in a domain whose "
                f"role is {role}")
    if match:
        number = int(match.group(1))
        require(number not in state["requests"],
                f"{where}: request {number} twice")
        state["requests"].append(number)
        return [f"MVPINIT 09 REQUEST n={number} "
                f"digest={request_digest(context['secret'], number)}"]
    if command in ("be-anchor pause", "be-anchor terminate"):
        call = {"fid": 0 if command.endswith("pause") else 1,
                "target": DOMAINS - 1 - domain, "result": SBI_SUCCESS}
        state["calls"][domain].append(call)
        out = [] if state["module"] else [MODULE_LINE]
        state["module"] = True
        return out + [mgmt_report(call)]
    raise ScenarioError(f"{where}: {command!r} is no command a session's "
                        "expectation knows")


def request_message(number):
    """The host's request N's message, as guest/mvp-init.c makes it (Q8)."""
    return f"BE-MVP-M2-REQ-{number}"


def request_digest(secret, number):
    """HMAC_TEXT's digest of request NUMBER under the secret's hex."""
    message = request_message(number).encode("ascii").ljust(REQUEST_BYTES,
                                                            b"\0")
    return hmac.new(bytes.fromhex(secret), number.to_bytes(8, "little") +
                    message, hashlib.sha256).hexdigest()


def session_plan(session, digest, path, grants, context, budget):
    """The session's steps as the typist types and waits for them, and as
    the expectation requires them: (the console_input section, each
    domain's session lines, and STATE). Every expect is a line its
    focused domain's last send makes; every shell ends with exit."""
    granted = [index for index, grant in enumerate(grants) if grant]
    ungranted = [index for index, grant in enumerate(grants) if not grant]
    state = {"ended": set(), "denials": {index: [] for index in
                                         range(DOMAINS)},
             "calls": {index: [] for index in range(DOMAINS)},
             "requests": [], "module": False}
    lines = {index: [] for index in range(DOMAINS)}
    steps, focus, drops, current, made = [], [], [], None, None
    for index, step in enumerate(session["steps"]):
        (kind, value), = step.items()
        where = f"session step {index}"
        entry = {"index": index, "kind": kind, "value": value, "typed": "",
                 "waits": []}
        if kind in ("send", "expect") or value == "literal":
            # An expect may follow a shell's exit: its lines are the last
            # send's.
            require(current is not None and (
                kind == "expect" or current not in state["ended"]),
                f"{where}: no running domain has the focus")
            entry["domain"] = current
        if kind == "focus":
            current = int(value[1:])
            require(current in granted and current not in state["ended"],
                    f"{where}: focus on a domain without the grant, or "
                    "ended")
            focus.append(current)
            entry.update(domain=current, typed=FOCUS_PREFIX + value[1:],
                         waits=[{"monitor": f"BE_MVP:16 FOCUS {value}"}])
            made = None
        elif kind == "send":
            made = session_command(value, current, context, state, where)
            echo = PROMPT + value
            lines[current] += [echo.replace(NONCE, NONCE_TEMPLATE)] + made
            session_bound([echo] + made, budget, where)
            entry.update(typed=value + ENTER,
                         waits=[{"domain": current, "line": echo}])
        elif kind == "expect":
            token = value.replace(NONCE, NONCE_TEMPLATE)
            require(made is not None and any(token in text for text in made),
                    f"{where}: {value!r} is in none of the lines its "
                    "domain's last send makes")
            entry["waits"] = [{"domain": current, "contains": value}]
        elif value == "literal":
            made = list(LITERAL_LINES[1:])
            lines[current] += list(LITERAL_LINES)
            entry.update(typed=NEGATIVE_TEXT[value], waits=[
                {"domain": current, "line": text} for text in
                LITERAL_LINES])
        else:
            reason = SESSION_NEGATIVES[value]
            require(reason not in drops, f"{where}: {value} again; only a "
                    "reason's first drop prints its line")
            require(value != "before-focus" or not focus,
                    f"{where}: before-focus after a focus")
            require(value != "no-grant" or ungranted,
                    f"{where}: no-grant with every domain granted")
            drops.append(reason)
            entry.update(typed=NEGATIVE_TEXT.get(value, FOCUS_PREFIX + str(
                ungranted[0] if ungranted else 0)), waits=[
                {"monitor": f"BE_MVP:17 INPUT_DROP {reason}"}])
        steps.append(entry)
    require(set(granted) <= state["ended"], "the session leaves a shell "
            "running, so the run cannot end")
    ready = [{"monitor": f"BE_MVP:15 INPUT_ARMED grants=" +
              ",".join(f"g{index}" for index in granted) +
              f" prefix=0x{INPUT_PREFIX:x}"},
             {"monitor": "BE_MVP:16 FOCUS none"}] + [
        {"domain": index, "contains": SHELL_START.split(" role=")[0]}
        for index in granted]
    section = {"grants": granted, "prefix": f"0x{INPUT_PREFIX:x}",
               "session": {"file": path, "name": session["name"],
                           "sha256": digest},
               "ready": ready, "steps": steps, "focus": focus,
               "drops": drops, "shells": granted}
    return section, lines, state


def monitor_lines(raw):
    """A guest's output RAW (bytes) as the monitor prints its lines
    (src/mvp-sbi.c, be_mvp_console_feed): CR dropped, LF ending a line,
    any other byte outside 0x20 to 0x7e as ?, and a full 256-byte buffer
    posted as its own line."""
    out, line = [], ""
    for byte in raw:
        if byte == 0x0d:
            continue
        if byte == 0x0a:
            out.append(line)
            line = ""
            continue
        if len(line) == LINE_BYTES:
            out.append(line)
            line = ""
        line += chr(byte) if 0x20 <= byte <= 0x7e else "?"
    return out


def hostile_lines():
    """/init-hostile's lines after its line 01 (guest/mvp-init.c), as the
    monitor prints them (monitor_lines()): every byte value in eight
    lines of 32, the look-alike lines, the terminal query and the window
    title, and the 300-byte line."""
    raw = b""
    for block in range(8):
        raw += f"MVPINIT 13 HOSTILE bytes={block} ".encode() + bytes(
            range(block * 32, block * 32 + 32)) + b"\n"
    raw += "".join(text + "\n" for text in FORGED).encode()
    raw += b"MVPINIT 13 HOSTILE query=\x1b[6n title=\x1b]0;forged\x07\n"
    head = b"MVPINIT 13 HOSTILE long=300 "
    raw += head + b"x" * (300 - len(head)) + b"\n"
    return monitor_lines(raw)


def console_head(templates, init, bootargs, through):
    """A domain's lines up to its init's line THROUGH, with its command
    line and the init the kernel runs those of its variant. The command
    line, behind the boot's stamp ([    0.000000], STAMP_BYTES), may be
    longer than the monitor's line buffer: its first LINE_BYTES then end
    one line and the rest is the next (monitor_lines())."""
    out = []
    for template in templates:
        if "] Kernel command line: " in template:
            head = "Kernel command line: " + bootargs
            cut = LINE_BYTES - STAMP_BYTES - 1
            out += ["[<s>] " + head[:cut]] + ([head[cut:]] if head[cut:]
                                              else [])
            continue
        if template == RUN_LINE.format("/init"):
            template = RUN_LINE.format(init)
        out.append(template)
        if template.startswith(through):
            return out
    raise ScenarioError(f"the domain lines hold no {through!r} line")


def console_images(scenario, scenario_path, images, binding, layout, dts,
                   sealed, budget, bins):
    """{image: expectation} for the scenario's console variants, each from
    the scenario's own expectation (IMAGES[name]): the variant's bootargs
    and domain lines (a shell's: its head, line 11, the session's lines,
    and its end; the hostile guest's: its head, its lines, and its end;
    any other domain's, the scenario's, the protected domain's with the
    session's responses); with a grant, BE_MVP:15 and :16 after :07, :18
    before :13, the console_input section, and dbcn_input among sbi's
    terms; a v2 or v3 scenario's denials, and a v3 one's management calls,
    requests, and refused count, the session's; the hostile variant's
    forged lines."""
    version, name = version_of(scenario), scenario["name"]
    base = images[name]
    bootargs = check_console(scenario, binding, layout, dts, version)
    roles = sealed["roles"] if sealed else [None] * DOMAINS
    out = {}
    for variant in console_variants(scenario):
        image = copy.deepcopy(base)
        image.update(image=variant["name"], outcome={"pass": True},
                     toolchains=variant["toolchains"],
                     where=variant["where"], change=variant["change"])
        inits, grants = variant["rdinit"], variant.get("console_input",
                                                       [False] * DOMAINS)
        own = base["domain_lines"]
        own = {str(index): list(own) for index in range(DOMAINS)} \
            if isinstance(own, list) else copy.deepcopy(own)
        for index, args in enumerate(bootargs[variant["name"]]):
            image["domains"][index]["bootargs"] = args
        state = None
        if any(grants):
            session, digest = load_session(scenario_path,
                                           variant["session"])
            section, lines, state = session_plan(
                session, digest, variant["session"], grants,
                session_context(sealed, bins), budget)
            image["console_input"] = section
            for index, init in enumerate(inits):
                if init == SHELL_INIT:
                    own[str(index)] = console_head(
                        own[str(index)], init, bootargs[variant["name"]][
                            index], "MVPINIT 02 ") + [SHELL_START.format(
                                roles[index] or "none")] + lines[index]
            image["control_lines"] = console_control(image["control_lines"],
                                                     grants)
            # A shell image's run budget (SHELL_RUN_BUDGET), in BE_MVP:07
            # and in the tick counter's bound.
            image["control_lines"] = [line(entry["template"].replace(
                f" budget_ticks=0x{layout['RUN_BUDGET']:x}",
                f" budget_ticks=0x{SHELL_RUN_BUDGET:x}")) if entry[
                    "template"].startswith("BE_MVP:07 ") else entry
                for entry in image["control_lines"]]
            image["counters"] = runtime_counters(image["counters"],
                                                 SHELL_RUN_BUDGET, layout)
            # A granted domain's every read is served, so counted in
            # dbcn_input, never refused as dbcn_read (src/mvp-sbi.c).
            for index in (index for index, grant in enumerate(grants)
                          if grant):
                image["domain_control_lines"][str(index)] = [line(
                    entry["template"].replace(" dbcn_read=<N> ",
                                              " dbcn_read=0 ", 1))
                    if " dbcn_read=<N> " in entry["template"] else entry
                    for entry in image["domain_control_lines"][str(index)]]
            image["final_lines"] = [line(
                "BE_MVP:18 INPUT read=<N> " + " ".join(
                    f"g{index}=<N>:<Q>" for index in range(DOMAINS)) +
                " dropped=<D>")] + image["final_lines"]
            image["exit_classes"] = base["exit_classes"] + ["dbcn_input"]
            terms = base.get("sbi_terms", [term for term in base[
                "exit_classes"] if term not in ("ipi", "tick")])
            image["sbi_terms"] = terms + ["dbcn_input"]
            image["sbi_derived"] = dict(base.get("sbi_derived", {}), **{
                "dbcn_input": {str(index): {"min": 1, "max": layout[
                    "EXIT_CEILING"]} if grant else {"exact": 0}
                    for index, grant in enumerate(grants)}})
        for index, init in enumerate(inits):
            if init == HOSTILE_INIT:
                own[str(index)] = console_head(
                    own[str(index)], init, bootargs[variant["name"]][index],
                    "MVPINIT 01 ") + hostile_lines() + SHELL_END[1:]
                image["forged"] = {str(index): list(FORGED)}
        image["domain_lines"] = own
        image["domain_placeholders"] = dict(base.get(
            "domain_placeholders", {}), **{NONCE_TEMPLATE: NONCE_REGEX})
        if state is not None and version >= 2:
            console_roles(image, state, binding, sealed, layout, version)
        out[variant["name"]] = image
    return out


def console_control(entries, grants):
    """The control lines with BE_MVP:15 and :16 FOCUS none after :07: hart
    0 arms console input after the barrier, before any hart starts
    (src/mvp-runtime.c, arm_input())."""
    at = next(index for index, entry in enumerate(entries)
              if entry["template"].startswith("BE_MVP:07 ")) + 1
    armed = "BE_MVP:15 INPUT_ARMED grants=" + ",".join(
        f"g{index}" for index, grant in enumerate(grants) if grant) + \
        f" prefix=0x{INPUT_PREFIX:x}"
    return entries[:at] + [line(armed), line("BE_MVP:16 FOCUS none")] + \
        entries[at:]


def console_roles(image, state, binding, sealed, layout, version):
    """A v2 or v3 shell variant's denials, the session's; and a v3 one's
    management calls (the host's, the session's; the protected domain's,
    its role's), their BE_MVP:MGMT lines, refused, the requests and the
    protected domain's responses to them, and the host's :12 line."""
    denials = {str(index): [] for index in range(DOMAINS)}
    for index in range(DOMAINS):
        denials[str(index)] = state["denials"][index] if index in \
            image["console_input"]["grants"] else \
            sealed["denials"][str(index)]
    image["denials"] = deny_lines(binding, {"denials": denials})
    if version != 3:
        return
    host, prot = sealed["host"], sealed["prot"]
    calls = {str(host): state["calls"][host],
             str(prot): sealed["calls"][str(prot)]}
    mgmt, _ = management(sealed["grants"], calls)
    image["mgmt"] = mgmt_lines(binding, mgmt)
    image["sbi_derived"]["mgmt"] = {domain: {"exact": len(entries)}
                                    for domain, entries in mgmt.items()}
    refused = sum(1 for call in state["calls"][host]
                  if call["fid"] not in MGMT_FIDS)
    image["counters"]["refused"] = {"exact": refused}
    chain = image["domain_control_lines"][str(host)]
    chain[-1] = line(chain[-1]["template"].replace(
        " refused=1 ", f" refused={refused} ", 1))
    messages = [dict(n=number, message=request_message(number),
                     message_hex=request_message(number).encode(
                         "ascii").ljust(REQUEST_BYTES, b"\0").hex(),
                     digest=request_digest(sealed["secret"], number))
                for number in state["requests"]]
    image["requests"] = dict(image["requests"], messages=messages,
                             unanswered_after_seq=None)
    served = role_lines_v3("prot", prot, dict(sealed, requests=messages))
    head = image["domain_lines"][str(prot)]
    cut = next(at for at, text in enumerate(head)
               if text.startswith("MVPINIT 02 ")) + 1
    image["domain_lines"][str(prot)] = head[:cut] + served


def console_self_test(scenario_path, scenario, layout, dts, binding, sealed,
                      bins):
    """M7-4's console variants and sessions: each mutation refused for its
    own reason (check_console(), parse_session(), session_plan(),
    session_bound()), and the scenario's own variants accepted; returns
    (the cases, the failures)."""
    version = version_of(scenario)
    variants = console_variants(scenario)
    shell = next(variant for variant in variants
                 if variant.get("session"))
    at = scenario["variants"].index(shell)
    session, _ = load_session(scenario_path, shell["session"])
    grants = shell["console_input"]
    granted = [index for index, grant in enumerate(grants) if grant]
    budget = layout["RING_PEAK_BUDGET"]
    context = session_context(sealed, bins)
    roles = context["roles"]
    # The session's first focus step, and the negative before any focus.
    first = next(index for index, row in enumerate(session["steps"])
                 if "focus" in row)
    before = {"negative": "before-focus"}

    def variant(key, value):
        def mutate(data):
            if value is None:
                del data["variants"][at][key]
            else:
                data["variants"][at][key] = value
        return ("variant", mutate)

    def steps(change):
        def mutate(data):
            data["steps"] = change(list(data["steps"]))
        return ("session", mutate)

    def field(key, value):
        def mutate(data):
            data[key] = value
        return ("session", mutate)

    cases = [
        ("a console variant's unknown key", variant("cause", 1),
         "a console variant with other keys"),
        ("a console variant that fails", variant("pass", False),
         "a console variant with other keys, or one that does not pass"),
        ("an init variant not a shell", variant("rdinit", [
            "/init-exit"] + shell["rdinit"][1:]), "init variant"),
        ("a grant without a shell", variant("console_input", [
            True, True] if None in shell["rdinit"] else [True, False]),
         "grants console input other than to the domains its shells run "
         "in"),
        ("a grant without a session", variant("session", None),
         "names a session and grants where it has a shell"),
        ("a shell variant's name", variant("name", "shell"),
         "has a shell but is not named"),
        ("a session's name", variant("session", "shell.json"),
         "is not sessions/<name>.json"),
        ("the session's schema", field("schema", "be-mvp-session-v0"),
         "the session's schema is not be-mvp-session-v1"),
        ("the session's name", field("name", "other"),
         "is not named for its file"),
        ("an unknown action", steps(lambda rows: rows[:1] + [
            {"type": "ls"}] + rows[1:]), "unknown action"),
        ("a focus on no domain", steps(lambda rows: [{"focus": "g2"}] +
                                      rows), "names no domain"),
        ("a line at the prefix", steps(lambda rows: rows[:1] + [
            {"send": "~0"}] + rows[1:]), "a line begins with the focus "
         "prefix"),
        ("an unprintable line", steps(lambda rows: rows[:1] + [
            {"send": "echo \t"}] + rows[1:]), "printable bytes"),
        ("an unknown negative", steps(lambda rows: [{"negative": "loss"}] +
                                      rows), "unknown negative"),
        ("an unknown command", steps(lambda rows: rows[:-2] + [
            {"send": "cat /dev/mem"}] + rows[-2:]),
         "no command a session's expectation knows"),
        ("an expect its send does not print", steps(
            lambda rows: rows[:first + 2] + [{"expect": "not-printed"}] +
            rows[first + 2:]), "is in none of the lines its domain's last "
         "send makes"),
        ("an expect before any send", steps(
            lambda rows: rows[:first + 1] + [{"expect": "#"}] +
            rows[first + 1:]), "is in none of the lines"),
        ("a send before any focus", steps(lambda rows: [
            {"send": "echo NONCE"}] + rows), "no running domain has the "
         "focus"),
        ("a shell left running", steps(lambda rows: rows[:-2]),
         "leaves a shell running"),
        ("a line after its shell's exit", steps(lambda rows: rows + [
            {"send": "echo NONCE"}]), "no running domain has the focus"),
        ("a reason provoked twice", steps(lambda rows: rows[:-2] + [
            {"negative": "bad-sequence"}] * 2 + rows[-2:]),
         "again; only a reason's first drop prints its line"),
        ("input before any focus, after one", steps(
            lambda rows: [row for row in rows if row != before][:2] + [
                before] + [row for row in rows if row != before][2:]),
         "before-focus after a focus"),
        ("a channel write's text over 64 bytes", steps(
            lambda rows: rows[:2] + [{"send": "echo " + "x" * 59}] + rows[2:]
            if roles[granted[0]] != "writer" else rows[:2] + [
                {"send": "be-chan write " + "x" * 65}] + rows[2:]),
         "over 64 bytes" if roles[granted[0]] == "writer" else None),
        ("a denial its role does not have", steps(
            lambda rows: rows[:first + 1] + [
                {"send": "be-deny store-shared"}] + rows[first + 1:]),
         None if roles[granted[0]] in ("host", "reader") else
         "has no store to deny"),
    ]
    if version == 1:
        cases += [
            ("a no-grant with every domain granted", steps(
                lambda rows: rows[:-2] + [{"negative": "no-grant"}] +
                rows[-2:]), "no-grant with every domain granted"),
            ("the hostile guest's grant", ("scenario", lambda data: data[
                "variants"][next(index for index, row in enumerate(data[
                    "variants"]) if row.get("rdinit") and HOSTILE_INIT in
                    row["rdinit"])].update(console_input=[True, False],
                                           session=shell["session"])),
             "grants console input other than to the domains its shells "
             "run in")]
    if version == 3:
        cases += [
            ("a grant to the protected domain", ("variant", lambda data: data[
                "variants"][at].update(rdinit=[SHELL_INIT] * DOMAINS,
                                       console_input=[True] * DOMAINS)),
             "grants console input to the protected domain (Q27)"),
            ("a focus on the ungranted domain", steps(
                lambda rows: rows[:-2] + [{"focus": "g1"}] + rows[-2:]),
             "focus on a domain without the grant"),
            ("a request twice", steps(lambda rows: rows[:3] + [
                {"send": "be-anchor request 7"}] + rows[3:]),
             "request 7 twice")]
    if version >= 2:
        cases.append(("the hostile guest beyond two-guests", (
            "scenario", lambda data: data["variants"].append(dict(
                name="hostile", toolchains=["gcc"], where=["qemu"],
                change="x", **{"pass": True},
                rdinit=[HOSTILE_INIT, None])) or None),
            "the hostile guest is two-guests'"))
    failed, total = [], 0
    for name, (kind, mutate), expected in cases:
        if expected is None:
            continue
        total += 1
        try:
            if kind == "session":
                data = copy.deepcopy(session)
                mutate(data)
                session_plan(parse_session(data, shell["session"]), "0" * 64,
                             shell["session"], grants, context, budget)
            else:
                data = copy.deepcopy(scenario)
                mutate(data)
                check_console(data, binding, layout, dts, version)
                for row in console_variants(data):
                    if row.get("session"):
                        load_session(scenario_path, row["session"])
        except ScenarioError as error:
            if expected not in str(error):
                failed.append(f"{name}: refused for another reason: {error}")
            continue
        failed.append(f"{name}: accepted")
    # D-2's bound: 64 full lines of 256 bytes exceed 0x4000 with slack;
    # the session's own steps stay within it.
    total += 2
    try:
        session_bound(["x" * LINE_BYTES] * 64, budget, "the bound")
        failed.append("the D-2 bound: 64 lines of 256 bytes accepted")
    except ScenarioError as error:
        if "peak budget" not in str(error):
            failed.append(f"the D-2 bound: refused for another reason: "
                          f"{error}")
    try:
        session_plan(session, "0" * 64, shell["session"], grants, context,
                     budget)
    except ScenarioError as error:
        failed.append(f"the scenario's own session: {error}")
    return total, failed


# --------------------------------------------- M9: the measurement log
# The Beryllium log profile, version 1 (mvp/docs/log-profile.md; planning/
# mvp-m9-plan.md, D-1 to D-4): each image's log as its monitor writes it,
# the records in the order of the profile's sequences (3.1), each R3 and
# R4 digest computed here from the build's inputs (the guest's Image and
# the image's own device trees as built, the secret zero-padded, the core
# identity, the console grants), and each domain's expected launch
# register by the profile's recurrence over its launch records' digests
# (tools/policy-check.py's log_register()); the pre-link constants the
# header carries for each image (BE_MVP_LAUNCH_REGISTER_0 and _1, the
# expected count, the scenario's digest, the configuration and policy
# identities, the sequence, and the R2 switch), under the image's variant
# macro where its launch registers differ from the scenario's; and the
# expected :06 LAUNCH, :19, and :20 lines in the profile's positions (4.5)
# for the image's run class (3.2), with each R2 field the link fixes in a
# slot: <Y> a hex64, <Z> a digest, <U> the barrier's ticks. The
# expectation's `log` section holds the same in the export's shapes (5.2),
# a null for a value only the link fixes, and the R4 objects' sources.
# R2 (Q4) is kept: both toolchains' builds reproduce the five ranges'
# bytes exactly, and hart 0 hashes those bytes as the boot image holds
# them (M9-3's determination, recorded in its result).
LOG_R2 = True
LOG_OBJECTS = ("monitor-text", "monitor-rodata", "monitor-input", "mvp-text",
               "mvp-rodata", "core-identity", "console-grants",
               "configuration-identity", "policy-identity", "policy-absent",
               "kernel-image", "device-tree", "secret-page", "close")
R2_OBJECTS = LOG_OBJECTS[:5]
# The R2 ranges whose base the link fixes (src/mvp-monitor.lds's ASSERTs).
R2_BASES = {"monitor-text": "MONITOR_HPA",
            "monitor-input": "MONITOR_INPUT_HPA",
            "mvp-text": "REGION_HPA"}
# Each sequence's count without R2, the close included (3.1).
LOG_COUNTS = {"v1": 8, "v2": 9, "v3": 10, "probe": 4}
LOG_SEQUENCES = {"v1": 1, "v2": 2, "v3": 3, "probe": 4}
LOG_CAPACITY, LOG_ZERO, LOG_LINE_MAX = 41, "00" * 32, 319
SELF_REPORT_FLIP = "self-report-flip"
CANARY = {"symbol": "be_mvp_log_canary", "bit": 0}
SELF_REPORT_FINDING = "self-report differs: mvp-rodata"


def image_dtbs(scenario, variant, dts):
    """An image's device trees, one file name per domain: the scenario's;
    a console variant's tools/gen-dts.py variant where its domain runs
    another init (M7-4); or a variant's own where gen-dts.py makes one for
    that guest (two-guests' init-exit, rdcycle, and sbi-time)."""
    own = [domain["dtb"] for domain in scenario["domains"]]
    if variant is None:
        return own
    if "rdinit" in variant:
        return [own[index] if init is None else
                f"mvp-guest-g{index}-"
                f"{CONSOLE_DTBS[init][version_of(scenario)]}.dtb"
                for index, init in enumerate(variant["rdinit"])]
    listed = {(name, guest) for name, guest, _ in dts.DTBS}
    return [f"mvp-guest-g{index}-{variant['name']}.dtb"
            if (f"mvp-guest-g{index}-{variant['name']}.dtb", index) in listed
            else own[index] for index in range(DOMAINS)]


def run_class(variant, probe=False):
    """The image's run class (3.2): complete, pre-measurement (a failure
    declared before BE_MVP:07 but measurement's), gate-fail (measurement),
    post-launch-failure, or self-report-flip."""
    if probe or variant is None or (variant.get("pass") and
                                    variant["name"] != SELF_REPORT_FLIP):
        return "complete"
    if variant["name"] == SELF_REPORT_FLIP:
        return SELF_REPORT_FLIP
    if variant["fail"] == "measurement":
        return "gate-fail"
    after = variant["after"]
    return "pre-measurement" if after == "none" or after < "BE_MVP:07" \
        else "post-launch-failure"


def pristine_image(files):
    """A v6 scenario's Image, which a pristine copy holds before its tree
    (planning/mvp-m18-design.md, 4.3)."""
    require(len(files["Image"]) <= PRISTINE_DTB_OFFSET, "the Image is "
            f"longer than a pristine copy's {PRISTINE_DTB_OFFSET:#x} bytes "
            "before its tree (4.3)")


def guest_files(guest, dts, layout):
    """The guest's Image and every device tree tools/gen-dts.py makes,
    {file name: bytes}, from the guest build directory GUEST; each device
    tree exactly BE_MVP_DTB_BYTES."""
    require(guest, "the log's expected values need --guest, the guest "
            "build directory (the Image and the device trees)")
    directory = pathlib.Path(guest)
    files = {"Image": (directory / "Image").read_bytes()}
    for name, _, _ in dts.DTBS:
        if (directory / name).is_file():
            files[name] = (directory / name).read_bytes()
            require(len(files[name]) == layout["DTB_BYTES"],
                    f"{name} is not {layout['DTB_BYTES']} bytes")
    return files


def hex64(value):
    return None if value is None else f"0x{value:016x}"


def image_log(scenario, variant, probe, binding, layout, files, core, sealed,
              policy, dts, digest):
    """One image's log (sections 2 and 3): its sequence, run class, and
    expected count; its records in the export's shapes (5.2), R2's link-
    fixed values null; each R4 object's source; each domain's expected
    launch register, and the constant the image carries (wrong-measurement's
    one bit off, Q16); and the registers."""
    version = version_of(scenario)
    # A v4 or v5 scenario's log is te-poc's sequence, v2: pages, no secret
    # page.
    sequence = "probe" if probe else f"v{2 if version >= 4 else version}"
    run = run_class(variant, probe)
    grants = variant["console_input"] if variant and \
        "console_input" in variant else [domain["console_input"]
                                         for domain in binding]
    configured = version > 1
    config = sealed["config"] if configured else LOG_ZERO
    records, ranges, launch = [], [], []
    count = LOG_COUNTS[sequence] + (len(R2_OBJECTS) if LOG_R2 else 0)

    def add(kind, stream, name, representation, base=0, length=0,
            value=LOG_ZERO, domain=None, source=None):
        index = len(records)
        records.append({
            "content": {"base": hex64(base), "expected": 0,
                        "length": hex64(length), "object": name,
                        "outcome": "recorded", "producer": 0,
                        "representation": representation, "type": kind},
            "content_type": "beryllium-log-v1",
            "digests": [{"digest": value, "hashAlg": "sha256"}],
            "recnum": index, "register": stream,
            "srec": sum(1 for record in records
                        if record["register"] == stream)})
        if source is not None:
            ranges.append({"base": hex64(base), "digest": value,
                           "domain": domain, "length": hex64(length),
                           "object": name, "source": source})

    for name in R2_OBJECTS if LOG_R2 else ():
        fixed = layout[R2_BASES[name]] if name in R2_BASES else None
        add("measured", 0, name, "as-placed", fixed, None, None,
            source="boot-image")
    add("measured", 1, "core-identity", "as-computed",
        value=core["identity"])
    add("measured", 1, "console-grants", "as-computed",
        value=policy.console_grants_digest(grants))
    if configured and not probe:
        add("informational", 1, "configuration-identity", "build-recorded",
            value=config)
        add("informational", 1, "policy-identity", "build-recorded",
            value=sealed["report"]["identity"]["policy_identity"])
    else:
        add("informational", 1, "policy-absent", "build-recorded")
    dtbs = image_dtbs(scenario, variant, dts)
    kernel = hashlib.sha256(files["Image"]).hexdigest()
    for domain in range(0 if probe else DOMAINS):
        window = binding[domain]["hpa"] - layout["GUEST_GPA"]
        stream, start = 2 + domain, len(records)
        require(dtbs[domain] in files, f"{dtbs[domain]} is not in --guest")
        add("measured", stream, "kernel-image", "as-placed",
            window + layout["KERNEL_GPA"], len(files["Image"]), kernel,
            domain, "guest/Image")
        add("measured", stream, "device-tree", "as-placed",
            window + layout["DTB_GPA"], layout["DTB_BYTES"],
            hashlib.sha256(files[dtbs[domain]]).hexdigest(), domain,
            "guest/" + dtbs[domain])
        if version == 3 and domain == sealed["prot"]:
            page = sealed["secret_page"]
            secret = bytes.fromhex(sealed["secret"])
            add("measured", stream, "secret-page", "as-placed", page["hpa"],
                page["bytes"], hashlib.sha256(secret + bytes(
                    page["bytes"] - len(secret))).hexdigest(), domain,
                "scenario-secret")
        records[-1]["content"]["outcome"] = "gated-pass"
        launch.append(policy.log_register(
            record["digests"][0]["digest"] for record in records[start:]))
    carried = list(launch)
    if run == "gate-fail":
        prot = sealed["prot"]
        carried[prot] = f"{int(launch[prot][:2], 16) ^ 1:02x}" + \
            launch[prot][2:]
    records.append({
        "content": {"base": hex64(0), "expected": count, "length": hex64(0),
                    "object": "close", "outcome": "none", "producer": 0,
                    "representation": "none", "type": "close"},
        "content_type": "beryllium-log-v1",
        "digests": [{"digest": LOG_ZERO, "hashAlg": "sha256"}],
        "recnum": len(records), "register": None, "srec": 0})
    require(len(records) == count <= 15,
            f"the log holds {len(records)} records, not its sequence's "
            f"{count}, or more than fifteen (stop 6)")
    registers = [None if LOG_R2 else LOG_ZERO, policy.log_register(
        record["digests"][0]["digest"] for record in records
        if record["register"] == 1 and record["content"]["type"] ==
        "measured")] + (launch if launch else [LOG_ZERO] * DOMAINS)
    return {"profile": 1, "sequence": sequence, "run": run,
            "r2": "kept" if LOG_R2 else "dropped", "count": count,
            "header": {"capacity": LOG_CAPACITY,
                       "configuration_identity": config, "count": count,
                       "hashAlg": "sha256", "header_length": 128,
                       "magic": "BEMVPLOG", "record_length": 96,
                       "scenario_sha256": digest, "state": "closed",
                       "version": 1},
            "records": records, "ranges": ranges, "registers": registers,
            "launch_expected": carried, "launch": launch,
            "dtbs": dtbs, "policy": None if not configured or probe else
            sealed["report"]["identity"]["policy_identity"]}


def record_line(record):
    """A record's BE_MVP:19 line (4.3), a slot for each value null."""
    content = record["content"]
    return (f"BE_MVP:19 LOG record seq={record['recnum']} producer=0 "
            f"type={content['type']} stream="
            f"{255 if record['register'] is None else record['register']} "
            f"object={content['object']} repr={content['representation']} "
            f"outcome={content['outcome']} base={content['base'] or '<Y>'} "
            f"length={content['length'] or '<Y>'} dlen=32 "
            f"srec={record['srec']} expected={content['expected']} "
            f"digest={record['digests'][0]['digest'] or '<Z>'}")


def log_lines(log, binding):
    """The image's :06 LAUNCH, block, and :20 lines (4.2 to 4.5), and for
    a failed gate (gate-fail) its block through the gated-fail record and
    its DETAIL line: {"launch", "block", "barrier", "terminal", "detail"}."""
    header = log["header"]
    records = log["records"]
    domains = range(DOMAINS) if log["launch"] else ()
    failing = None
    if log["run"] == "gate-fail":
        failing = next(index for index, value in enumerate(
            log["launch_expected"]) if value != log["launch"][index])
        end = max(index for index, record in enumerate(records)
                  if record["register"] == 2 + failing) + 1
        records = [dict(record) for record in records[:end]]
        records[-1] = dict(records[-1], content=dict(
            records[-1]["content"], outcome="gated-fail"))
        domains = [domain for domain in domains if domain < failing]
    state, count = ("open", len(records)) if failing is not None else (
        "closed", header["count"])
    registers = [value or "<Z>" for value in log["registers"]]
    out = {"launch": [
        f"BE_MVP:06 LAUNCH domain={domain} hart={binding[domain]['hart']} "
        f"register={log['launch'][domain]} expected=match ticks=<T>"
        for domain in domains],
        "block": [
            f"BE_MVP:19 LOG header magic=BEMVPLOG version=1 hlen=128 rlen=96 "
            f"capacity={LOG_CAPACITY} count={count} state={state} "
            f"alg=0x000b scenario={header['scenario_sha256']} "
            f"config={header['configuration_identity']}"] + [
            record_line(record) for record in records],
        "barrier": "BE_MVP:20 REGISTERS at=barrier " + " ".join(
            f"r{index}={value}" for index, value in enumerate(registers)) +
        " ticks=<U>",
        "terminal": "BE_MVP:20 REGISTERS at=terminal " + " ".join(
            f"r{index}={value}" for index, value in enumerate(registers)),
        "detail": None if failing is None else
        f"BE_MVP:DETAIL domain={failing} hart={binding[failing]['hart']} "
        f"computed={log['launch'][failing]} "
        f"expected={log['launch_expected'][failing]}"}
    for text in out["launch"] + out["block"] + [out["barrier"],
                                                out["terminal"]]:
        require(len(text.replace("<Z>", "0" * 64).replace(
            "<Y>", "0x" + "0" * 16).replace("<U>", "0xffffffff").replace(
            "<T>", "0x" + "f" * 16)) <= LOG_LINE_MAX,
                f"a log line is longer than {LOG_LINE_MAX} characters: "
                f"{text}")
    return out


def apply_log(image, log, binding):
    """The log's lines in the image's expectation (4.5): each domain's
    :06 LAUNCH (a probe's none), the block, and the barrier's :20 before
    BE_MVP:07; the terminal :20 before BE_MVP:14; each DOMAIN_TERMINATED
    with the domain's launch register (D-9); for a failed gate, the block
    through the gated-fail record, no :20, and both values in its DETAIL;
    and the `log` section: the sequence, the run class, the count, the
    header, records, ranges, and registers, the launch constants, and the
    lines."""
    lines = log_lines(log, binding)
    entries = [entry for entry in image["control_lines"]
               if not entry["template"].startswith("BE_MVP:06 MEASURED ")]
    at = next(index for index, entry in enumerate(entries)
              if entry["template"].startswith("BE_MVP:07 "))
    added = lines["launch"] + lines["block"] + (
        [lines["barrier"]] if lines["detail"] is None else [])
    image["control_lines"] = entries[:at] + [line(text) for text in added] \
        + entries[at:]
    final = image["final_lines"]
    shutdown = next(index for index, entry in enumerate(final)
                    if entry["template"].startswith("BE_MVP:14 "))
    image["final_lines"] = final[:shutdown] + [line(lines["terminal"])] + \
        final[shutdown:]

    def terminated(entry):
        text = entry["template"]
        if not text.startswith("BE_MVP:12 DOMAIN_TERMINATED "):
            return entry
        domain = int(re.search(r" domain=([0-9]+) ", text).group(1))
        return line(re.sub(r" sha256=\S+ ", f" sha256={log['launch'][domain]} ",
                           text))

    if "domain_control_lines" in image:
        image["domain_control_lines"] = {
            domain: [terminated(entry) for entry in chain]
            for domain, chain in image["domain_control_lines"].items()}
    outcome = image["outcome"]
    if "required_lines" in outcome:
        outcome["required_lines"] = [terminated(entry) for entry in
                                     outcome["required_lines"]]
    if lines["detail"] is not None:
        outcome["detail_lines"] = [line(lines["detail"])]
        failing = int(lines["detail"].split(" domain=", 1)[1].split()[0])
        outcome["absent"] = [f"BE_MVP:06 LAUNCH domain={failing}",
                             "BE_MVP:20", "BE_MVP:07"]
        outcome["expected_hex"] = log["launch_expected"][failing]
    terminal = "none" if log["run"] in ("pre-measurement", "gate-fail") or \
        outcome.get("fallback") else "before-fail" if log["run"] == \
        "post-launch-failure" else "before-shutdown"
    if "measurement" in image:
        # A v3 image's measured domain: its launch inputs, the log's.
        image["measurement"] = dict(image["measurement"], inputs=[
            {"name": name, "bytes": int(entry["length"], 16),
             "sha256": entry["digest"], **({"file": entry["source"][6:]}
                                          if entry["source"].startswith(
                                              "guest/") else {})}
            for name, entry in zip(("kernel", "dtb", "secret_page"), (
                entry for entry in log["ranges"] if entry["domain"] ==
                image["measurement"]["domain"]))])
    image["log"] = dict({key: log[key] for key in (
        "profile", "sequence", "run", "r2", "count", "header", "records",
        "ranges", "registers", "launch_expected")}, terminal=terminal,
        lines=lines, **({"findings": [SELF_REPORT_FINDING], "mutate": CANARY}
                        if log["run"] == SELF_REPORT_FLIP else {}))
    return image


def octets(text):
    return ", ".join(f"0x{octet:02x}" for octet in bytes.fromhex(text))


def log_header(scenario, logs, probes):
    """The header's log constants (struct be_mvp_log_constants,
    src/mvp-log.h): the R2 switch, the scenario's digest, the configuration
    and policy identities, and, for the probes (BE_MVP_PROBE_IMAGE), for
    each variant whose launch registers differ from the scenario's (its
    macro, as the Makefile defines it), and for the scenario's own images,
    the sequence, the expected count, and each domain's expected launch
    register (zero in a probe)."""
    name = scenario["name"]
    base = logs[name]

    def value(macro, text):
        data = bytes.fromhex(text)
        return [f"#define {macro} {{ \\"] + [
            "\t" + ", ".join(f"0x{octet:02x}" for octet in data[at:at + 8]) +
            ", \\" for at in range(0, len(data), 8)] + ["}"]

    def branch(log):
        launch = log["launch_expected"] or [LOG_ZERO] * DOMAINS
        return [f"#define BE_MVP_LOG_SEQUENCE\t\tBE_MVP_C("
                f"{LOG_SEQUENCES[log['sequence']]})",
                f"#define BE_MVP_LOG_EXPECTED_COUNT\tBE_MVP_C({log['count']})"
                ] + value("BE_MVP_LAUNCH_REGISTER_0", launch[0]) + value(
            "BE_MVP_LAUNCH_REGISTER_1", launch[1])

    out = [
        "/*",
        " * The log's pre-link constants (mvp/docs/log-profile.md, 2.5, 2.6;",
        " * planning/mvp-m9-plan.md, D-1 to D-3): whether the image logs",
        " * R2 (Q4); the scenario's digest; the configuration and policy",
        " * identities, zero for a scenario without a report; and, per image,",
        " * its sequence (3.1), its expected count, the close included, and",
        " * each domain's expected launch register, which hart 0's gate",
        " * compares with the domain's register (zero in a probe image).",
        " */",
        f"#define BE_MVP_LOG_R2\t\t\tBE_MVP_C({int(LOG_R2)})"] + value(
        "BE_MVP_LOG_SCENARIO_SHA256", base["header"]["scenario_sha256"]) + \
        value("BE_MVP_LOG_CONFIGURATION_SHA256",
              base["header"]["configuration_identity"]) + value(
        "BE_MVP_LOG_POLICY_SHA256", base["policy"] or LOG_ZERO)
    keyword = "#if"
    if probes:
        out += [f"{keyword} defined(BE_MVP_PROBE_IMAGE)"] + branch(
            logs[probes[0]])
        keyword = "#elif"
    for variant in own_variants(scenario):
        log = logs[variant["name"]]
        if log["launch_expected"] == base["launch_expected"]:
            continue
        macro = "BE_MVP_VARIANT_" + variant["name"].upper().replace("-", "_")
        require(re.fullmatch(r"BE_MVP_VARIANT_[A-Z0-9_]+", macro),
                f"variant {variant['name']} has no macro")
        out += [f"{keyword} defined({macro})"] + branch(log)
        keyword = "#elif"
    out += (["#else"] if keyword == "#elif" else []) + branch(base) + (
        ["#endif"] if keyword == "#elif" else []) + [""]
    return out


def bin_count(layout_path):
    """The entries of the guest's /bin (guest/initramfs.list.in, beside
    the layout's src/), which `ls /bin | wc -l` counts."""
    listing = pathlib.Path(layout_path).resolve().parents[1] / "guest" / \
        "initramfs.list.in"
    return len(re.findall(r"^(?:file|slink) /bin/\S+ ", listing.read_text(
        encoding="ascii"), re.M))


def scenario_logs(scenario, binding, layout, files, core_of, sealed, policy,
                  dts, digest):
    """Each image's log (image_log()): the scenario's, each variant's (a v1
    variant with a hart of its own bound to it, its core identity its
    own), and each probe's; and each image's binding."""
    version = version_of(scenario)
    logs, bindings = {}, {}
    for variant in [None] + own_variants(scenario):
        changed = copy.deepcopy(binding)
        if variant and "hart" in variant and version == 1:
            changed[variant["domain"]]["hart"] = variant["hart"]
        name = variant["name"] if variant else scenario["name"]
        bindings[name] = changed
        logs[name] = image_log(scenario, variant, False, changed, layout,
                               files, core_of(changed), sealed, policy, dts,
                               digest)
    for probe in scenario.get("probes", []):
        bindings[probe["name"]] = binding
        logs[probe["name"]] = image_log(scenario, None, True, binding,
                                        layout, files, core_of(binding),
                                        sealed, policy, dts, digest)
    for variant in off_copies(scenario):
        source = variant[OFF_COPY_KEY]
        logs[variant["name"]] = copy.deepcopy(logs[source])
        bindings[variant["name"]] = bindings[source]
    return logs, bindings


def generate(scenario_path, layout_path, dts_path, out, policy_path=None,
             negative=None, guest=None, flavour="linux", boundary_images=(),
             pairing=None, control=None, platform_path=None, test=None):
    data = pathlib.Path(scenario_path).read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    scenario = monitor_variants(flavour_lines(json.loads(data), flavour),
                                flavour)
    layout = layout_constants(layout_path)
    policy_bytes = None
    version = version_of(scenario)
    require(policy_path, "the MVP core profile needs --policy-tool, "
            "tools/policy-check.py")
    policy = load_tool(policy_path, "mvp_policy_check")
    dts = load_tool(dts_path, "mvp_gen_dts")
    # beryllium-cheri: the flavour's DTBs (cap-store's for the CHERI
    # Linux guest).
    dts.select_flavour(flavour)
    platform = platform_of(policy, platform_path, version)
    base = record = None
    if version == 4:
        layout = unit_layout(layout, layout_path, dts)
        scenario, policy_bytes, platform = v4_input(
            scenario_path, scenario, policy, platform, negative)
    elif version >= 2:
        layout = remap_layout(layout, layout_path) if version == 5 else \
            layout
        scenario, policy_bytes = policy_input(scenario_path, scenario,
                                              policy, negative)
    if test is not None:
        base = scenario["name"]
        scenario, policy_bytes, record = test_input(
            scenario_path, scenario, policy, policy_bytes, test, negative)
    require(negative is None or version >= 2,
            "--negative names a v2 scenario's build-time negative image")
    binding, sealed = seal(scenario, policy_bytes, layout, dts, policy,
                           platform, base)
    # A build-time negative never yields a header: the check above stops it.
    require(negative is None, f"the negative image {negative} passes the "
            "policy check")
    files = guest_files(guest, dts, layout)
    if version == 6:
        pristine_image(files)
    out = pathlib.Path(out)
    (out / "expect").mkdir(parents=True, exist_ok=True)

    def core_of(changed):
        return core_config(policy, scenario, changed, layout)

    core = sealed["core"] if sealed else core_of(binding)
    variants = []
    for variant in own_variants(scenario) if version == 1 else ():
        if "hart" in variant:
            changed = copy.deepcopy(binding)
            changed[variant["domain"]]["hart"] = variant["hart"]
            variants.append(("BE_MVP_VARIANT_" + variant["name"].upper()
                             .replace("-", "_"), core_of(changed)))
    consoles = [("BE_MVP_VARIANT_" + variant["name"].upper().replace(
        "-", "_"), variant["console_input"]) for variant in
        console_variants(scenario) if "console_input" in variant]
    source = config_source(scenario["name"], digest, core, variants,
                           [domain["console_input"] for domain in binding],
                           consoles)
    (out / CONFIG_FILE).write_text(source, encoding="utf-8")
    listing = [f"scenario {scenario['name']} sha256={digest}",
               f"config {CONFIG_FILE} sha256="
               f"{hashlib.sha256(source.encode()).hexdigest()} "
               f"identity={core['identity']}"]
    config = sealed and sealed.get("config", sealed.get("channel", {}).get(
        "config"))
    if sealed is None:
        images = expectations(scenario, binding, layout, digest, core_of)
    else:
        report = policy.render(sealed["report"])
        report_sha = hashlib.sha256(report).hexdigest()
        (out / REPORT_FILE).write_bytes(report)
        images = {2: expectations_v2, 5: expectations_v5,
                  6: expectations_v6}.get(version, expectations_v3)(
            scenario, binding, layout, digest, sealed, report_sha)
        listing += [f"policy {scenario['policy']} "
                    f"sha256={hashlib.sha256(policy_bytes).hexdigest()}",
                    f"report {REPORT_FILE} sha256={report_sha} "
                    f"config={config}"]
    pairs = read_pairing(pairing)
    if record:
        pairs.update(test_images(images, base, record))
        listing.append(f"test {record['file']} sha256={record['sha256']}")
    images.update(console_images(
        scenario, scenario_path, images, binding, layout, dts, sealed,
        layout["RING_PEAK_BUDGET"], bin_count(layout_path)))
    # beryllium-cheri: the guest flavour's added lines, and cheri-fault-hs's
    # and cap-store's outcomes.
    cap_store_images(cheri_fault_images(flavour_images(images, flavour)))
    # M11-7: each breach image's counts; each off copy, its image's
    # expectation under its own name.
    breach_counts(scenario_path, images)
    images.update(off_copy_images(scenario, images))
    # M9's log (mvp/docs/log-profile.md): each image's constants, records,
    # and lines; the header carries the constants.
    logs, bindings = scenario_logs(scenario, binding, layout, files, core_of,
                                   sealed, policy, dts, digest)
    require(sorted(logs) == sorted(images), "the logs are not the images'")
    for name, image in images.items():
        apply_log(image, logs[name], bindings[name])
    # beryllium-cheri: cap-store's control run, its image's, logged.
    cap_store_control(images)
    # M11-7: the boundary-on images' forms (the build's MVP_BOUNDARY_IMAGES);
    # M11-8: under the trees' step (the build's PARTITION_CONTROL_HART).
    require(control in CONTROL_STEPS or not boundary_images,
            "boundary-on images need the control hart's step "
            "(--control-hart)")
    apply_boundary(images, scenario, set(boundary_images), pairs,
                   control or "boot")
    (out / "mvp-scenario.h").write_text(
        header(scenario["name"], binding, digest, layout, sealed,
               log_header(scenario, logs, [probe["name"] for probe in
                                           scenario.get("probes", [])])),
        encoding="utf-8")
    # A v4 scenario's derived state of I32 (unit_state()).
    for file, text in unit_files(scenario["name"], digest, scenario[
            "platform_description"], sealed["unit"]).items() if \
            version == 4 else ():
        (out / file).write_text(text, encoding="utf-8")
        listing.append(f"unit {file} sha256="
                       f"{hashlib.sha256(text.encode()).hexdigest()}")
    listing += [f"session {image['console_input']['session']['file']} "
                f"sha256={image['console_input']['session']['sha256']} "
                f"image={name}" for name, image in sorted(images.items())
                if "console_input" in image]
    listing += [f"log image={name} sequence={log['sequence']} "
                f"run={log['run']} r2={log['r2']} count={log['count']} "
                f"launch={','.join(log['launch_expected']) or 'none'}"
                for name, log in sorted(logs.items())]
    expect_dir = (out / "expect").resolve()
    for image, expectation in images.items():
        path = out / "expect" / f"{image}.json"
        # check() admits only the grammars above; this holds whatever the
        # caller passed.
        require(path.resolve().parent == expect_dir,
                f"image name {image!r} escapes {expect_dir}")
        path.write_text(
            json.dumps(expectation, indent=1, sort_keys=True) + "\n",
            encoding="utf-8")
    listing += [f"expect {image}.json" for image in sorted(images)]
    (out / "expect" / "SCENARIO.txt").write_text("\n".join(listing) + "\n",
                                                 encoding="utf-8")
    print(f"BE_MVP_SCENARIO: PASS name={scenario['name']} "
          f"harts=0,{binding[0]['hart']},{binding[1]['hart']} "
          f"images={len(images)} sha256={digest[:12]} "
          f"core={core['identity'][:16]}" +
          (f" config={config}" if sealed else "") +
          f" log={logs[scenario['name']]['sequence']}:"
          f"{logs[scenario['name']]['count']}")


# The profile's run classes at 4bc079db (mvp/docs/log-profile.md, 3.2),
# by image, which the generator's run_class() must give.
PROFILE_RUNS = {
    "complete": ("two-guests", "te-poc", "anchor", "sbi-time", "shim-rule",
                 "hostile", "two-guests-shell", "te-poc-shell",
                 "anchor-shell", "probe-platform", "probe-vmid-distinct",
                 "probe-vmid-shared", "probe-console-input",
                 # M11-7's off copies (OFF_COPY_KEY), each its image's;
                 # and its hostile-monitor images, anchor's own run; and
                 # M11-8's on the control hart.
                 "two-guests-off", "te-poc-off", "anchor-off", "breach-g0",
                 "breach-g1", "breach-g0-off", "breach-g1-off", "breach-c",
                 "breach-c-off",
                 # M15's io-service (planning/mvp-m15-design.md, 4.13);
                 # M16's remap (planning/mvp-m16-design.md, 4.10); M18's
                 # restart and its off copy (planning/mvp-m18-design.md,
                 # 4.13).
                 "io-service", "remap", "restart", "restart-off"),
    "pre-measurement": ("payload", "no-sstc", "firmware-version",
                        "reader-write", "secret-shared",
                        "response-writable",
                        # M11-7's boundary negatives at BE_MVP:02.
                        "boundary-absent", "boundary-no-identity",
                        "boundary-identity"),
    "gate-fail": ("wrong-measurement",),
    "post-launch-failure": ("exit-budget", "run-timeout", "ring-full",
                            "hart-start", "init-exit", "rdcycle",
                            "no-inject", "no-grant-check", "ring-full-off",
                            # M11-7's boundary negatives after the start.
                            "boundary-two-narrow", "boundary-wrong-boot",
                            "boundary-no-list", "boundary-no-window",
                            # M11-8's, the control hart's.
                            "boundary-control-absent",
                            "boundary-control-no-list",
                            "boundary-control-wrong-boot",
                            "boundary-control-two-narrow",
                            "boundary-control-no-mailbox"),
    SELF_REPORT_FLIP: (SELF_REPORT_FLIP,)}


def log_self_test(scenario, scenario_path, binding, sealed, layout, files,
                  policy, dts, images):
    """M9's log in the scenario's IMAGES (their expectations as
    generate() builds them): each image's run class the profile's; its
    sequence, count, records, and srec; each launch register from the
    build's bytes; the lines in their places, within the line buffer,
    matching samples; the shell variant's console grants and r1 its own
    with the core identity and CONFIG_SEALED the scenario's; and, where
    the scenario has them, the device-tree variants' registers, the failed
    gate, and the terminated domains' registers. Returns (cases,
    failures)."""
    version, name = version_of(scenario), scenario["name"]
    digest = hashlib.sha256(pathlib.Path(scenario_path).read_bytes()) \
        .hexdigest()

    def core_of(changed):
        return core_config(policy, scenario, changed, layout)

    logs, bindings = scenario_logs(scenario, binding, layout, files, core_of,
                                   sealed, policy, dts, digest)
    for image, expectation in images.items():
        apply_log(expectation, logs[image], bindings[image])
    runs = {image: run for run, names in PROFILE_RUNS.items()
            for image in names}
    failed = []

    def own(log, image):
        """The image's launch registers from the build's bytes, here."""
        out = []
        for domain, dtb in enumerate(log["dtbs"] if log["launch"] else ()):
            values = [hashlib.sha256(files["Image"]).digest(),
                      hashlib.sha256(files[dtb]).digest()]
            if version == 3 and domain == sealed["prot"]:
                secret = bytes.fromhex(sealed["secret"])
                values.append(hashlib.sha256(secret + bytes(
                    0x1000 - len(secret))).digest())
            register = bytes(32)
            for value in values:
                register = hashlib.sha256(register + value).digest()
            out.append(register.hex())
        return out

    def sample(text):
        return text.replace("<Z>", "ab" * 32).replace(
            "<Y>", "0x0000000102008610").replace("<U>", "0x2a3f10").replace(
            "<T>", "0x10a2c0")

    for image, log in sorted(logs.items()):
        lines = images[image]["log"]["lines"]
        records = log["records"]
        streams = [record["register"] for record in records]
        checks = [
            ("the run class", log["run"] == runs.get(image)),
            ("the count", log["count"] == len(records) == LOG_COUNTS[
                log["sequence"]] + 5 * LOG_R2 and records[-1]["content"][
                "object"] == "close" and records[-1]["content"][
                "expected"] == log["count"]),
            ("the sequence", [record["recnum"] for record in records] ==
             list(range(len(records))) and all(
                 record["srec"] == streams[:index].count(record["register"])
                 for index, record in enumerate(records[:-1]))),
            ("the objects' order", [record["content"]["object"] for record
                                    in records] == list(R2_OBJECTS) * LOG_R2
             + ["core-identity", "console-grants"] + (
                 ["configuration-identity", "policy-identity"] if version >
                 1 and log["sequence"] != "probe" else ["policy-absent"]) + (
                 ["kernel-image", "device-tree"] * 2 + ["secret-page"] * (
                     version == 3) if log["sequence"] != "probe" else []) +
             ["close"]),
            ("the gates", [record["content"]["outcome"] for record in records
                           if record["content"]["outcome"] != "recorded"] == (
                ["gated-pass"] * 2 if log["sequence"] != "probe" else []) +
             ["none"]),
            ("the launch registers", log["launch"] == own(log, image)),
            ("the lines' bound and samples", all(
                len(sample(text)) <= LOG_LINE_MAX and re.fullmatch(
                    regex(text), sample(text)) for text in lines["launch"] +
                lines["block"] + [lines["barrier"], lines["terminal"]])),
        ]
        templates = [entry["template"] for entry in images[image][
            "control_lines"]]
        if log["run"] != "gate-fail":
            at = next(index for index, text in enumerate(templates)
                      if text.startswith("BE_MVP:07 "))
            added = len(lines["launch"]) + len(lines["block"]) + 1
            checks.append(("the lines' places", templates[at - added:at] ==
                           lines["launch"] + lines["block"] + [
                               lines["barrier"]] and (log["sequence"] ==
                                                      "probe" or templates[
                               at - added - 1].startswith((
                               "BE_MVP:06 PAYLOAD_PLACED domain=1 ",
                               "BE_MVP:06 COPY_FILLED "))) and [
                entry["template"] for entry in images[image]["final_lines"]
                ][-2:] == [lines["terminal"],
                           "BE_MVP:14 SHUTDOWN type=0 reason=0"]))
        failed += [f"{image}: {label}" for label, holds in checks
                   if not holds]
    cases = len(logs) * 8
    # The shell variant's grants (Q18), where the scenario has one (a v5
    # scenario has none): its console-grants record and r1 its own, its
    # core identity and CONFIG_SEALED the scenario's.
    shell = f"{name}-shell"
    if shell not in logs:
        return cases, failed
    base = logs[name]
    console = [record["digests"][0]["digest"] for record in logs[shell][
        "records"] if record["content"]["object"] in ("core-identity",
                                                      "console-grants")]
    wanted = policy.console_grants_digest(next(
        variant["console_input"] for variant in scenario["variants"]
        if variant["name"] == shell))
    sealed_lines = {image: next(entry["template"] for entry in images[image][
        "control_lines"] if entry["template"].startswith(
            "BE_MVP:00 CONFIG_SEALED ")) for image in (name, shell)}
    if not (console == [base["records"][5 * LOG_R2]["digests"][0]["digest"],
                        wanted] and logs[shell]["registers"][1] != base[
            "registers"][1] and sealed_lines[name] == sealed_lines[shell]):
        failed.append(f"{shell}: the console grants, r1, or CONFIG_SEALED")
    cases += 1
    # The shell variant's run budget (SHELL_RUN_BUDGET) in its BE_MVP:07
    # line and its tick bound, where the scenario's image has the layout's.
    budgets = {image: next(entry["template"] for entry in images[image][
        "control_lines"] if entry["template"].startswith("BE_MVP:07 "))
        .rpartition(" budget_ticks=")[2] for image in (name, shell)}
    period = layout["TICK_TICKS"]
    if budgets != {name: f"0x{layout['RUN_BUDGET']:x}",
                   shell: f"0x{SHELL_RUN_BUDGET:x}"} or images[shell][
            "counters"]["tick"]["max"] != (
                SHELL_RUN_BUDGET + period - 1) // period + 1:
        failed.append(f"{shell}: its run budget {budgets}")
    cases += 1
    if version == 1:
        # The device-tree variants: each domain whose device tree is the
        # variant's own has a launch register of its own, the other the
        # scenario's.
        changed = {image: [index for index in range(DOMAINS) if logs[image][
            "launch"][index] != base["launch"][index]] for image in (
            "init-exit", "rdcycle", "sbi-time", "hostile", shell)}
        if changed != {"init-exit": [1], "rdcycle": [0], "sbi-time": [0, 1],
                       "hostile": [0], shell: [0, 1]}:
            failed.append(f"the device-tree variants' registers {changed}")
        cases += 1
    if version == 3:
        # wrong-measurement (Q16): the protected domain's carried register
        # one bit off; its block through the secret page, gated-fail; both
        # values in its DETAIL; and each terminated domain's register.
        prot, host = sealed["prot"], sealed["host"]
        wrong = images["wrong-measurement"]
        nominal = base["launch"][prot]
        flipped = f"{int(nominal[:2], 16) ^ 1:02x}" + nominal[2:]
        block = [text for text in wrong["log"]["lines"]["block"]]
        terminated = [entry["template"] for entry in images[name][
            "domain_control_lines"][str(prot)] if entry["template"].startswith(
                "BE_MVP:12 DOMAIN_TERMINATED ")] + [
            entry["template"] for entry in images["no-grant-check"]["outcome"][
                "required_lines"] if entry["template"].startswith(
                    "BE_MVP:12 DOMAIN_TERMINATED ")]
        if not (logs["wrong-measurement"]["launch_expected"] == [
                base["launch"][host], flipped] and len(block) == base[
                "count"] and " count=14 state=open " in block[0] and block[
                -1].split(" object=")[1].startswith("secret-page ") and
                " outcome=gated-fail " in block[-1] and wrong["outcome"][
                "detail_lines"][0]["template"] == (
                    f"BE_MVP:DETAIL domain={prot} hart="
                    f"{binding[prot]['hart']} computed={nominal} "
                    f"expected={flipped}") and wrong["log"]["lines"][
                "launch"] == images[name]["log"]["lines"]["launch"][:1] and
                not any(text.startswith(("BE_MVP:20 ", "BE_MVP:06 LAUNCH "
                                         "domain=1 ")) for text in [
                    entry["template"] for entry in wrong["control_lines"]])
                and [text.split(" sha256=")[1].split()[0] for text in
                     terminated] == [nominal, base["launch"][host]]):
            failed.append("wrong-measurement's failed gate, or the terminated "
                          "domains' registers")
        cases += 1
        # self-report-flip (D-4): anchor's registers and lines, and its one
        # finding.
        flip = images[SELF_REPORT_FLIP]
        if not (logs[SELF_REPORT_FLIP]["launch_expected"] == base[
                "launch_expected"] and flip["log"]["findings"] == [
                SELF_REPORT_FINDING] and flip["log"]["lines"] == images[
                name]["log"]["lines"] and flip["outcome"]["pass"] is True):
            failed.append("self-report-flip's registers, lines, or finding")
        cases += 1
    return cases, failed


def self_test(scenario_path, layout_path, dts_path, policy_path=None,
              guest=None, flavour="linux", platform_path=None, scratch=None):
    """Each mutation of the scenario must be refused for its own reason."""
    data = pathlib.Path(scenario_path).read_bytes()
    scenario = monitor_variants(flavour_lines(json.loads(data), flavour),
                                flavour)
    layout = layout_constants(layout_path)
    dts = load_tool(dts_path, "mvp_gen_dts")
    # beryllium-cheri: the flavour's DTBs (cap-store's for the CHERI
    # Linux guest).
    dts.select_flavour(flavour)
    require(policy_path, "the MVP core profile needs --policy-tool, "
            "tools/policy-check.py")
    policy = load_tool(policy_path, "mvp_policy_check")
    files = guest_files(guest, dts, layout)
    platform = platform_of(policy, platform_path, version_of(scenario))
    if version_of(scenario) == 4:
        return self_test_v4(scenario_path, scenario, unit_layout(
            layout, layout_path, dts), dts, policy, platform)
    if version_of(scenario) == 5:
        return self_test_v5(scenario_path, scenario, layout, dts, policy,
                            layout_path, files)
    if version_of(scenario) == 6:
        require(scratch, "a v6 scenario's self-test needs --scratch")
        return self_test_v6(scenario_path, scenario, layout, dts, policy,
                            files, scratch, [
                                "--layout", str(layout_path), "--dts-tool",
                                str(dts_path), "--policy-tool",
                                str(policy_path), "--monitor", MONITOR,
                                "--guest-flavour", flavour] + (
                                    ["--guest", str(guest)] if guest else []))
    if version_of(scenario) >= 2:
        if version_of(scenario) == 3:
            return self_test_v3(scenario_path, scenario, layout, dts,
                                policy, files, bin_count(layout_path))
        return self_test_v2(scenario_path, scenario, layout, dts, policy,
                            bin_count(layout_path), files)
    check(scenario, layout, dts)

    def domain(index, key, value):
        def mutate(data):
            data["domains"][index][key] = value
        return mutate

    def window(index, key, value):
        def mutate(data):
            data["domains"][index]["window"][key] = value
        return mutate

    def absent(index, key):
        def mutate(data):
            del data["domains"][index][key]
        return mutate

    def top(key, value):
        def mutate(data):
            data[key] = value
        return mutate

    def nested(outer, key, value):
        def mutate(data):
            data[outer][key] = value
        return mutate

    def variant(index, key, value):
        def mutate(data):
            data["variants"][index][key] = value
        return mutate

    cases = [
        ("schema", top("schema", "v0"), "schema"),
        ("name", top("name", "Two Guests"), "short lower-case name"),
        ("platform harts", nested("platform", "harts", 4), "platform.harts"),
        ("control hart", nested("platform", "control_hart", 1),
         "control hart is not hart 0"),
        ("timebase", nested("platform", "timebase_hz", 10000000),
         "timebase_hz"),
        ("ring size", nested("rings", "outbound_bytes", 1024), "ring sizes"),
        ("limit", nested("limits", "ready_ticks", "0x1"), "ready_ticks"),
        ("domain hart is hart 0", domain(1, "hart", 0), "control hart"),
        ("domain hart off the platform", domain(0, "hart", 8),
         "not on the platform"),
        ("both domains on one hart", domain(1, "hart", 1),
         "share their hart"),
        ("equal VMIDs", domain(1, "vmid", 1), "VMID, root, or block"),
        ("moved root", domain(0, "root", "0x102038000"),
         "VMID, root, or block"),
        ("moved block", domain(1, "block", "0x102044000"),
         "VMID, root, or block"),
        ("moved window", window(1, "hpa", "0x118000000"), "window"),
        ("bootargs", domain(0, "bootargs", "console=hvc0 -- be.guest=0"),
         "bootargs differs"),
        ("prefix", domain(0, "prefix", "BE_MVP_G1: "), "prefix"),
        ("domain order", domain(1, "index", 0), "out of order"),
        ("dtb", domain(1, "dtb", "mvp-guest-g0.dtb"), "own DTB"),
        ("not a number", domain(0, "vmid", "one"), "not a number"),
        ("concurrency", nested("expect", "concurrency",
                               {"overlap": "any", "alternations": 1}),
         "Q5's floors"),
        ("variant value", variant(1, "run_budget_ticks", "0x200000"),
         "BE_MVP_VARIANT_RUN_BUDGET"),
        ("variant drain delay", variant(3, "drain_delay_ticks", "0x1000000"),
         "BE_MVP_VARIANT_DRAIN_DELAY_TICKS"),
        ("variant hart", variant(4, "hart", 3), "absent hart"),
        # Row F of the RC3 snapshot reviews: a variant's or a probe's name
        # is a file name under expect/ and an image name.
        ("variant named with a path", variant(0, "name", "../x"),
         "variant name '../x' is not a short lower-case name"),
        ("variant named with an absolute path",
         variant(0, "name", "/tmp/x"),
         "variant name '/tmp/x' is not a short lower-case name"),
        ("variant named with a hidden name", variant(0, "name", ".x"),
         "variant name '.x' is not a short lower-case name"),
        ("variant named like the scenario", variant(0, "name", "two-guests"),
         "variant two-guests is named like the scenario"),
        # M9's self-report-flip (planning/mvp-m9-plan.md, D-4): a post-link
        # mutation in that variant alone (anchor's; self_test_v3()).
        ("a mutation in another variant", variant(0, "mutate", CANARY),
         "variant payload is not M9's self-report-flip"),
        ("probe named with a path", nested(
            "probes", 0, dict(scenario["probes"][0], name="probe-../x")),
         "is not named probe-*"),
        ("probe named like a variant", variant(0, "name", "probe-platform"),
         "probe probe-platform is named like another image"),
        # Q10: v1 has no field for a policy or a role.
        ("a v2 field", top("policy", "policy.te"),
         "unknown fields ['policy']"),
        ("a v2 domain field", domain(0, "role", "writer"),
         "unknown fields ['role']"),
        # M7 (planning/mvp-m7-plan.md, D-5): the grant is stated, a boolean.
        ("console input absent", absent(1, "console_input"),
         "domains[1].console_input is not true or false"),
        ("console input a number", domain(0, "console_input", 1),
         "domains[0].console_input is not true or false"),
        ("console input text", domain(1, "console_input", "true"),
         "domains[1].console_input is not true or false"),
    ]
    failed = 0
    for name, mutate, expected in cases:
        data = copy.deepcopy(scenario)
        mutate(data)
        try:
            check(data, layout, dts)
        except ScenarioError as error:
            if expected in str(error):
                continue
            print(f"FAIL {name}: refused for another reason: {error}")
            failed += 1
            continue
        print(f"FAIL {name}: accepted")
        failed += 1
    probes = [probe_lines(probe, layout) for probe in scenario["probes"]]
    templates = [entry["template"] for entry in probes[0]]
    binding = check(scenario, layout, dts)
    core = core_config(policy, scenario, binding, layout)
    firmware = control_lines(scenario["name"], binding,
                             layout, layout["OUTBOUND_RING_BYTES"],
                             layout["RUN_BUDGET"], core=core)[0][4]["regex"]
    platform = probe_control_lines(scenario["probes"][0], binding, layout,
                                   core)
    # The MVP core profile (planning/mvp-m6-plan.md, D-1): the layout's
    # eighteen extents, each window an authority, no channel, and the
    # hart-start variant's hart 9 under its macro, with its own identity.
    changed = copy.deepcopy(binding)
    changed[1]["hart"] = 9
    other = core_config(policy, scenario, changed, layout)
    source = config_source("two-guests", "0" * 64, core,
                           [("BE_MVP_VARIANT_HART_START", other)],
                           [False, True])
    cores = [sealed_line(core).split(" identity=")[0] ==
             "BE_MVP:00 CONFIG_SEALED inventory=18 authorities=2 roots=2 "
             "harts=0,1,2", other["harts"] == [0, 1, 9] and
             other["identity"] != core["identity"], not core["channels"] and
             [row[3] for row in core["authorities"]] == [7, 7],
             "#if defined(BE_MVP_VARIANT_HART_START)\n#define BE_MVP_CORE_"
             "DOMAIN0_HART\t1U\n#define BE_MVP_CORE_DOMAIN1_HART\t9U\n" in
             source and source.count("BE_MVP_CORE_DOMAIN0_HART, 0U }") == 1
             and source.count("BE_MVP_CORE_DOMAIN1_HART, 1U }") == 1]
    for index, held in enumerate(cores):
        if not held:
            print(f"FAIL the MVP core profile, check {index}")
            failed += 1
    sequence = [entry["template"].split(" ", 2)[:2] for entry in platform]
    by_tag = {entry["template"].split(" ", 1)[0]: entry["regex"]
              for entry in platform}
    samples = (
        (probes[0][0]["regex"],
         "BE_MVP:PROBE hsm status=1:1,2:1,3:1,4:1,5:1,6:1,7:1", True),
        (regex("BE_MVP:08 HART_STARTED hart=1 domain=0 result=0 "
               "status=0 ticks=<T>"),
         "BE_MVP:08 HART_STARTED hart=1 domain=0 result=0 status=0 "
         "ticks=0x2c26", True),
        (firmware, "BE_MVP:02 FIRMWARE_PROBED hsm=1 ipi=1 "
         "status=1:1,2:1,3:0,4:1,5:1,6:1,7:1 started=3", True),
        (firmware, "BE_MVP:02 FIRMWARE_PROBED hsm=1 ipi=1 "
         "status=1:1,2:1,3:1,4:1,5:1,6:1,7:1 started=none", True),
        (firmware, "BE_MVP:02 FIRMWARE_PROBED hsm=1 ipi=1 "
         "status=1:1,2:0,3:1,4:1,5:1,6:1,7:1 started=2", False),
        (by_tag["BE_MVP:01"], "BE_MVP:01 SCENARIO name=probe-platform "
         "domains=1 harts=0,1 of=8 ring_bytes=0x8000 mvp_region=0x102068000 "
         "mvp_bytes=0x3c000 image_bytes=0xa4000", True),
        (by_tag["BE_MVP:02"], "BE_MVP:02 FIRMWARE_PROBED hsm=1 ipi=1 "
         "status=1:1,2:0,3:1,4:1,5:1,6:1,7:1 started=2", True),
        (by_tag["BE_MVP:02"], "BE_MVP:02 FIRMWARE_PROBED hsm=1 ipi=1 "
         "status=1:0,2:1,3:1,4:1,5:1,6:1,7:1 started=1", False),
        (by_tag["BE_MVP:10"], "BE_MVP:10 DOMAIN_ENTERED hart=1 domain=0 "
         "pc=0x80200000 a0=0x0 a1=0x0 ticks=0x5a6d", True))
    for regular, sample, matches in samples:
        if (re.fullmatch(regular, sample) is not None) != matches:
            verdict = "rejects" if matches else "admits"
            print(f"FAIL regex {regular!r} {verdict} {sample!r}")
            failed += 1
    if len(templates) != 10 or not templates[-1].startswith("BE_MVP:14"):
        print("FAIL the platform probe's lines")
        failed += 1
    # The platform probe's order (src/mvp-runtime.c): hsm after BE_MVP:02,
    # hgatp after both roots, one domain started, no payload lines.
    wanted = ["BE_K3_B3: SHIM", "BE_MVP:00", "BE_MVP:00", "BE_MVP:01",
              "BE_MVP:02", "BE_MVP:PROBE hsm", "BE_MVP:03",
         "BE_MVP:03", "BE_MVP:PROBE hgatp", "BE_MVP:05", "BE_MVP:05",
         "BE_MVP:07", "BE_MVP:08", "BE_MVP:09", "BE_MVP:10"] + \
        ["BE_MVP:PROBE " + kind for kind in scenario["probes"][0]["lines"]
         if kind not in ("hsm", "hgatp")]
    got = [" ".join(pair) if pair[0] in ("BE_K3_B3:", "BE_MVP:PROBE")
           else pair[0] for pair in sequence]
    if got != wanted:
        print(f"FAIL the platform probe's sequence {got}")
        failed += 1
    consoles, failures = console_self_test(
        scenario_path, scenario, layout, dts, binding, None,
        bin_count(layout_path))
    images = expectations(scenario, binding, layout, "0" * 64,
                          lambda changed: core_config(policy, scenario,
                                                      changed, layout))
    images.update(console_images(scenario, scenario_path, images, binding,
                                 layout, dts, None,
                                 layout["RING_PEAK_BUDGET"],
                                 bin_count(layout_path)))
    images.update(off_copy_images(scenario, images))
    logged, more = log_self_test(scenario, scenario_path, binding, None,
                                 layout, files, policy, dts, images)
    failures += more
    bounded, more = boundary_self_test(scenario, images)
    logged += bounded
    failures += more
    for failure in failures:
        print(f"FAIL {failure}")
    failed += len(failures)
    total = len(cases) + len(samples) + 2 + len(cores) + consoles + logged
    print(f"BE_MVP_SCENARIO_SELF_TEST: {'PASS' if not failed else 'FAIL'} "
          f"cases={total}")
    return 0 if not failed else 1


def self_test_v2(scenario_path, scenario, layout, dts, policy, bins, files):
    """A v2 scenario: each mutation refused for its own reason, among them
    the policy check's structural refusals (tools/policy-check.py's own
    self-test has its analyses) and each build-time negative image; and the
    generated channel, role, denial, and DETAIL lines against the M1 plan's
    text (Markers; Scenarios and the harness)."""
    _, policy_bytes = policy_input(scenario_path, scenario, policy)
    binding, sealed = seal(scenario, policy_bytes, layout, dts, policy)
    config = sealed["channel"]["config"]

    def at(path, value=None, table="scenario"):
        """Set (or, with no value, drop) PATH in a copy of the scenario or
        of the layout."""
        def mutate(data, values):
            node = data if table == "scenario" else values
            for step in path[:-1]:
                node = node[step]
            if value is None:
                del node[path[-1]]
            else:
                node[path[-1]] = value
        return mutate

    def both(*mutations):
        def mutate(data, values):
            for one in mutations:
                one(data, values)
        return mutate

    g1 = scenario["domains"][1]["bootargs"]
    cases = [
        ("an unknown field", at(("delegations",), []),
         "unknown fields ['delegations']"),
        ("an unknown domain field", at(("domains", 0, "colour"), "red"),
         "domains[0] has unknown fields ['colour']"),
        ("a moved pool", at(("objects", 1, "bytes"), "0x8000"),
         "pool is not the layout's extent"),
        ("a channel GPA not Q1's", at(("channels", 0, "gpa"), "0x84001000"),
         "channel0's GPA is not Q1's"),
        ("a window over the channel page", both(
            at(("domains", 1, "window", "hpa"), "0x114001000"),
            at(("G1_HPA",), 0x114001000, "layout")),
         "G1's window overlaps shared_page"),
        ("the layout's channel elsewhere",
         at(("CHANNEL_HPA",), 0x119000000, "layout"),
         "BE_MVP_CHANNEL_HPA is not Q1's"),
        ("a layout without the channel",
         at(("CHANNEL_GPA",), None, "layout"),
         "BE_MVP_CHANNEL_GPA is not Q1's"),
        ("a monitor extent left out", at(("objects", 0)),
         "lacks a monitor extent"),
        ("rights out of order",
         at(("channels", 0, "writer_rights"), ["write", "read"]),
         "is not rights in the order"),
        ("two channels allowed", at(("CHANNELS_MAX",), 2, "layout"),
         "exactly one channel"),
        ("no level-0 page", at(("G1_LEVEL0_HPA",), None, "layout"),
         "no level-0 page"),
        ("a policy outside the directory", at(("policy",), "../x.te"),
         "policy does not name a .te file"),
        ("a swapped role", at(("domains", 0, "role"), "reader"),
         "domains[0].role is not writer"),
        ("a denied fetch", at(("domains", 0, "deny", 0, "access"), "fetch"),
         "not a load or a store (Q3)"),
        ("a denial in the window",
         at(("domains", 0, "deny", 0, "gpa"), "0x80001000"),
         "in its own window"),
        ("the writer's store to the page", at(
            ("domains", 0, "deny", 0), {"access": "store",
                                        "gpa": "0x84000ff8"}),
         "an access the channel page grants"),
        ("a misaligned denial",
         at(("domains", 1, "deny", 1, "gpa"), "0x90000004"),
         "doubleword-aligned"),
        ("a denial above 2^41",
         at(("domains", 1, "deny", 1, "gpa"), "0x20000000000"),
         "below 2^41"),
        ("expected denials of another kind",
         at(("expect", "denials", "1", 0, "kind"), "unmapped"),
         "expect.denials"),
        ("no denial entry", at(("accepted_exits",),
                               scenario["expect"]["exit_classes"]),
         "accepted_exits is not"),
        ("window rights", at(("domains", 1, "window", "rights"),
                             ["read", "write"]), "(V4)"),
        ("M0's DTB", at(("domains", 1, "dtb"), "mvp-guest-g1.dtb"),
         "own DTB"),
        ("bootargs", at(("domains", 1, "bootargs"),
                        g1.rsplit(" be.deny=", 1)[0]), "bootargs differs"),
        ("a command line with no <bootargs>",
         at(("expect", "domain_lines", 2), "[<s>] Kernel command line: x"),
         "does not hold one"),
        ("the report's grants", at(("expect", "report", "grants"), 7),
         "expect.report"),
        ("reader-write's walked leaf",
         at(("variants", 0, "walked"), "0x46000053"),
         "variant reader-write is not"),
        ("no-inject's first faults",
         at(("variants", 1, "first_fault", 1, "htval"), "0x21000400"),
         "variant no-inject is not"),
        ("no-inject with the denial entry",
         at(("variants", 1, "accepted_exits"), scenario["accepted_exits"]),
         "variant no-inject is not"),
        ("variant named with a path", at(("variants", 0, "name"), "../x"),
         "variant name '../x' is not a short lower-case name"),
        ("variant named like the scenario",
         at(("variants", 0, "name"), "te-poc"),
         "variant te-poc is named like the scenario"),
        ("a probe image", at(("probes",), [{"name": "probe-platform",
                                            "lines": ["hsm"]}]),
         "no probe images"),
    ]
    negatives = sorted(path.stem for path in (pathlib.Path(
        scenario_path).parent / "negatives").glob("*.json"))
    failed = []
    for name, mutate, expected in cases + [
            (f"negative {negative}", negative, "the policy check fails, "
             "so no header") for negative in negatives]:
        data, values = copy.deepcopy(scenario), dict(layout)
        try:
            if isinstance(mutate, str):
                data, text = policy_input(scenario_path, data, policy,
                                          mutate)
            else:
                mutate(data, values)
                data, text = policy_input(scenario_path, data, policy)
            seal(data, text, values, dts, policy)
        except ScenarioError as error:
            if expected not in str(error):
                failed.append(f"{name}: refused for another reason: "
                              f"{error}")
            continue
        failed.append(f"{name}: accepted")
    # The MVP core profile against the report (stop condition 11): an
    # authority no grant has, and a resource no object holds.
    agreements = (("an authority dropped", "authorities", None,
                   "are not the proposal's authorities"),
                  ("a resource outside the objects", "resources",
                   [99, 0x200000000, 0x1000, 6], "lies in no object"))
    for name, key, row, expected in agreements:
        core = copy.deepcopy(sealed["core"])
        core[key].append(row) if row else core[key].pop()
        try:
            core_agrees(sealed["report"], core)
            failed.append(f"{name}: accepted")
        except ScenarioError as error:
            if expected not in str(error):
                failed.append(f"{name}: refused for another reason: "
                              f"{error}")
    # The generated lines, as the M1 plan states them.
    before = [entry["template"] for entry in control_lines(
        scenario["name"], binding, layout, layout["OUTBOUND_RING_BYTES"],
        layout["RUN_BUDGET"], channel=sealed["channel"],
        core=sealed["core"])[0]]
    tags = [" ".join(text.split(" ", 2)[:2]) for text in before]
    images = expectations_v2(scenario, binding, layout, "0" * 64, sealed,
                             "0" * 64)
    mine, deny = images[scenario["name"]], images[scenario["name"]][
        "denials"]
    plan_lines = {
        "0": ["MVPINIT 07 CHANNEL role=writer gpa=0x84000000 bytes=4088 "
              "digest=<x> flag=0x42454d314348414e",
              "MVPINIT 08 DENIED n=1 kind=load gpa=0x84001000 va=<v> pc=<p> "
              "signo=11 code=2 observed=1"],
        "1": ["MVPINIT 07 CHANNEL role=reader gpa=0x84000000 bytes=4088 "
              "digest=<x> polls=<n> match=1",
              "MVPINIT 08 DENIED n=1 kind=store gpa=0x84000ff8 va=<v> "
              "pc=<p> signo=11 code=2 observed=1 unchanged=1",
              "MVPINIT 08 DENIED n=2 kind=load gpa=0x90000000 va=<v> "
              "pc=<p> signo=11 code=2 observed=1"]}
    stem = "earlycon=sbi console=hvc0 panic=-1 oops=panic panic_on_warn=1"
    checks = [
        ("the bootargs", [domain["bootargs"] for domain in binding] == [
            f"{stem} -- be.guest=0 be.role=writer be.channel=0x84000000 "
            "be.deny=load@0x84001000",
            f"{stem} -- be.guest=1 be.role=reader be.channel=0x84000000 "
            "be.deny=store@0x84000ff8,load@0x90000000"]),
        ("CHANNEL_CHECKED", before[tags.index("BE_MVP:03 CHANNEL_CHECKED")]
         == "BE_MVP:03 CHANNEL_CHECKED channel=0 writer=0 reader=1 "
         "gpa=0x84000000 hpa=0x118000000 bytes=0x1000 "
         "level0=0x102025000,0x102035000 writer_pte=0x460000d7 "
         f"reader_pte=0x46000053 config={config}"),
        ("the channel lines' places", tags[5:13] == [
            "BE_MVP:03 GSTAGE_BUILT_REWALKED"] * 2 + [
            "BE_MVP:03 CHANNEL_CHECKED", "BE_MVP:04 PAYLOAD_CHECKED"] + [
            "BE_MVP:05 DOMAIN_RAM_CLEARED"] * 2 + [
            "BE_MVP:05 CHANNEL_CLEARED", "BE_MVP:06 PAYLOAD_PLACED"]),
        ("CHANNEL_CLEARED", re.fullmatch(mine["control_lines"][11]["regex"],
                                         "BE_MVP:05 CHANNEL_CLEARED "
                                         "channel=0 hpa=0x118000000 "
                                         "bytes=0x1000 ticks=0x1f2e")),
        ("the roles' lines", {
            index: [text for text in lines if text.startswith(
                ("MVPINIT 07", "MVPINIT 08"))]
            for index, lines in mine["domain_lines"].items()} == plan_lines
         and [lines.index(text) for lines in mine["domain_lines"].values()
              for text in lines if text.startswith(("MVPINIT 02",
                                                    "MVPINIT 07"))]
         == [7, 8, 7, 8]),
        ("a DENY line", re.fullmatch(
            deny["1"][0]["line"]["regex"], "BE_MVP:DENY hart=2 domain=1 "
            "seq=1 kind=read-only cause=0x17 injected=0x7 gpa=0x84000ff8 "
            "htval=0x210003fe htinst=0x0 stval=0x3fd77f2ff8 sepc=0x10b2c "
            "vsstatus=0x200000020 vstvec=0xffffffff80a01234 ticks=0x5d21a "
            "service=0x3c")),
        ("a load's DENY line injects 0x5", deny["0"][0]["line"][
            "template"].count(" cause=0x15 injected=0x5 ") == 1 and
         [len(deny[index]) for index in ("0", "1")] == [1, 2]),
        ("reader-write's DETAIL", images["reader-write"]["outcome"][
            "detail_lines"][0]["template"] == "BE_MVP:DETAIL channel=0 "
         "domain=1 hart=2 walked=0x460000d7 declared=0x46000053" and
         "BE_MVP:03 CHANNEL_CHECKED" not in str(
             images["reader-write"]["control_lines"])),
        ("no-inject's DETAIL", [bool(re.fullmatch(
            entry["regex"], "BE_MVP:DETAIL domain=1 hart=2 cause=0x17 "
            "pc=0x10b2c tval=0x3fd77f2ff8 htval=0x210003fe htinst=0x0 "
            "spvp=0 vsatp=0x8000000000081234 exits=97"))
            for entry in images["no-inject"]["outcome"]["detail_lines"]]
         == [False, True] and "denial" not in images["no-inject"][
             "accepted_exits"]),
        ("the header's record and identity", all(text in header(
            scenario["name"], binding, "0" * 64, layout, sealed) for text in (
            "#define BE_MVP_SCENARIO_ACCEPT_DENIAL\tBE_MVP_C(1)",
            "(BE_MVP_GSTAGE_RIGHT_READ | BE_MVP_GSTAGE_RIGHT_WRITE)",
            f'"{config}"', f"0x{config[:2]}, 0x{config[2:4]}, "))),
    ]
    failed += [f"{name}: differs" for name, holds in checks if not holds]
    consoles, failures = console_self_test(scenario_path, scenario, layout,
                                           dts, binding, sealed, bins)
    failed += failures
    images.update(console_images(scenario, scenario_path, images, binding,
                                 layout, dts, sealed,
                                 layout["RING_PEAK_BUDGET"], bins))
    images.update(off_copy_images(scenario, images))
    logged, failures = log_self_test(scenario, scenario_path, binding, sealed,
                                     layout, files, policy, dts, images)
    failed += failures
    for failure in failed:
        print(f"FAIL {failure}")
    total = len(cases) + len(negatives) + len(checks) + len(agreements) + \
        consoles + logged
    print(f"BE_MVP_SCENARIO_SELF_TEST: {'PASS' if not failed else 'FAIL'} "
          f"cases={total}")
    return 0 if not failed else 1


def self_test_v3(scenario_path, scenario, layout, dts, policy, files,
                 bins):
    """A v3 scenario: each mutation refused for its own reason, among them
    the policy check's structural refusals and each build-time negative
    image; the generated page, secret, management, request, role, and
    DETAIL lines and the header against the M2 plan's text (Markers; Q1,
    Q3, Q5 to Q10), and the probe's spv=<S> (Plan revision M2-A.1); and
    M9's log (log_self_test())."""
    _, policy_bytes = policy_input(scenario_path, scenario, policy)
    binding, sealed = seal(scenario, policy_bytes, layout, dts, policy)
    config = sealed["config"]

    def at(path, value=None):
        """Set (or, with no value, drop) PATH in a copy of the scenario."""
        def mutate(data, values):
            node = data
            for step in path[:-1]:
                node = node[step]
            if value is None:
                del node[path[-1]]
            else:
                node[path[-1]] = value
        return mutate

    def both(*mutations):
        def mutate(data, values):
            for one in mutations:
                one(data, values)
        return mutate

    g1, calls = scenario["domains"][1]["bootargs"], scenario["expect"]["mgmt"]
    flip = next(index for index, entry in enumerate(scenario["variants"])
                if entry["name"] == SELF_REPORT_FLIP)
    cases = [
        ("an unknown field", at(("delegations",), []),
         "unknown fields ['delegations']"),
        ("a v2 channel", at(("channels",), []), "unknown fields ['channels']"),
        ("variant named with a path", at(("variants", 0, "name"), "../x"),
         "variant name '../x' is not a short lower-case name"),
        ("variant named like the scenario",
         at(("variants", 0, "name"), "anchor"),
         "variant anchor is named like the scenario"),
        # M9's self-report-flip (planning/mvp-m9-plan.md, D-4): the canary's
        # one bit and its one finding, and the variant itself.
        ("self-report-flip without its finding",
         at(("variants", flip, "findings"), []),
         "is not M9's self-report-flip"),
        ("self-report-flip of another constant",
         at(("variants", flip, "mutate"),
            {"symbol": "be_mvp_log_constants", "bit": 0}),
         "is not M9's self-report-flip"),
        ("self-report-flip missing", at(("variants",), [
            entry for entry in scenario["variants"]
            if entry["name"] != SELF_REPORT_FLIP]),
         "the variants are not the plan's"),
        ("a probe image", at(("probes",), []), "unknown fields ['probes']"),
        ("an unknown domain field", at(("domains", 0, "colour"), "red"),
         "domains[0] has unknown fields ['colour']"),
        ("a page outside Q1's", at(("pages", 2, "gpa"), "0x84003000"),
         "secret_page is not Q1's page 2"),
        ("a second grant, with no rule", at(("grants",), scenario["grants"] + [
            {"from": 1, "to": 0, "permissions": ["pause"]}]),
         "the policy check fails, so no header"),
        ("a role of M1's", at(("domains", 0, "role"), "writer"),
         "roles are not host and prot"),
        ("swapped roles", both(at(("domains", 0, "role"), "prot"),
                               at(("domains", 1, "role"), "host")),
         "the pages are not the host's request page"),
        ("a response page the host does not read",
         at(("pages", 1, "rights", 0), []), "pages[1]'s rights are not"),
        ("a 31-byte secret", both(at(("secret", "hex"), "00" * 31),
                                  at(("secret", "bytes"), "0x1f")),
         "the secret is not Q5's 32 bytes"),
        ("the host measured", at(("measurement", "domain"), 0),
         "the measurement is not the protected domain's"),
        ("a measurement without the identity",
         at(("measurement", "inputs"), ["kernel", "dtb", "secret_page"]),
         "the measurement is not the protected domain's"),
        ("wrong-measurement after M2's measurement line",
         at(("variants", 2, "after"), "BE_MVP:06"),
         "variant wrong-measurement is not"),
        ("a denial in the window",
         at(("domains", 0, "deny", 1, "gpa"), "0x80001000"),
         "in its own window"),
        ("the host's load from the request page",
         at(("domains", 0, "deny", 1), {"access": "load",
                                        "gpa": "0x84000000"}),
         "an access its page's leaf grants"),
        ("the protected domain's store to the response page",
         at(("domains", 1, "deny", 0, "gpa"), "0x84001ff8"),
         "an access its page's leaf grants"),
        ("bootargs", at(("domains", 1, "bootargs"),
                        g1.rsplit(" be.deny=", 1)[0]), "bootargs differs"),
        ("expected denials of another kind",
         at(("expect", "denials", "0", 1, "kind"), "read-only"),
         "expect.denials"),
        ("no management entry", at(("accepted_exits",),
                                   scenario["expect"]["exit_classes"] +
                                   ["denial"]), "accepted_exits is not"),
        ("the host's pause denied", at(("expect", "mgmt", "0", 5, "result"),
                                       SBI_DENIED),
         "gets 0 from hart 0's decision"),
        ("FID 7 answered by hart 0", at(("expect", "mgmt", "0", 3,
                                         "result"), SBI_SUCCESS),
         "gets -2 on its own hart, without a request"),
        ("FID 7 not a refused call", at(("expect", "counters", "refused"),
                                        {"exact": 0}),
         "expect.counters.refused is not exactly the host's 1 calls"),
        ("the host's terminate before its pause",
         at(("expect", "mgmt", "0"), calls["0"][:5] + calls["0"][:4:-1]),
         "gets -10 from hart 0's decision"),
        ("the protected domain's pause granted",
         at(("expect", "mgmt", "1", 1, "result"), SBI_SUCCESS),
         "gets -4 from hart 0's decision"),
        ("a burst of none", at(("expect", "mgmt", "0", 4, "count"), 0),
         "is not a FID, a target, a result, and a count"),
        ("an answered fifth request",
         at(("expect", "requests", 4), {"n": 5, "message": "x"}),
         "expect.requests is not"),
        ("a 65-byte message", at(("expect", "requests", 0, "message"),
                                 "x" * 65), "expect.requests is not"),
        ("domain lines without the protected domain's",
         at(("expect", "domain_lines", "prot")), "expect.domain_lines"),
        ("the report's management grants",
         at(("expect", "report", "management"), []), "expect.report"),
        ("secret-shared's walked leaf",
         at(("variants", 0, "walked"), "0x46000053"),
         "variant secret-shared is not"),
        ("response-writable's declared leaf",
         at(("variants", 1, "declared"), "0x460004d7"),
         "variant response-writable is not"),
        ("wrong-measurement on the host", at(("variants", 2, "domain"), 0),
         "variant wrong-measurement is not"),
        ("no-grant-check under M0's budget",
         at(("variants", 3, "run_budget_ticks"), "0x100000"),
         "variant no-grant-check is not"),
        ("no-grant-check's pause granted",
         at(("variants", 3, "mgmt", "1", 1, "result"), SBI_SUCCESS),
         "gets -10 from hart 0's decision"),
        ("a runtime negative missing", at(("variants",),
                                          scenario["variants"][:3]),
         "the variants are not the plan's"),
    ]
    negatives = sorted(path.stem for path in (pathlib.Path(
        scenario_path).parent / "negatives").glob("*.json"))
    failed = []
    for name, mutate, expected in cases + [
            (f"negative {negative}", negative, "the policy check fails, "
             "so no header") for negative in negatives]:
        data = copy.deepcopy(scenario)
        try:
            if isinstance(mutate, str):
                data, text = policy_input(scenario_path, data, policy,
                                          mutate)
            else:
                mutate(data, None)
                data, text = policy_input(scenario_path, data, policy)
            seal(data, text, layout, dts, policy)
        except ScenarioError as error:
            if expected not in str(error):
                failed.append(f"{name}: refused for another reason: "
                              f"{error}")
            continue
        failed.append(f"{name}: accepted")
    # The generated lines and the header, as the plan states them.
    images = expectations_v3(scenario, binding, layout, "0" * 64, sealed,
                             "0" * 64)
    mine = images[scenario["name"]]
    before = [entry["template"] for entry in mine["control_lines"]]
    tags = [" ".join(text.split(" ", 2)[:2]) for text in before]
    level0 = "level0=0x102025000,0x102035000"
    lines = mine["domain_lines"]
    digest = "cfa178e1a716ea360e7828e40d6d23fb0df925efc7d64693424ddfe8a0770251"
    detail = {name: images[name]["outcome"].get("detail_lines", [{}])[0].get(
        "template") for name in images if name != scenario["name"]}
    hooked = copy.deepcopy({name: images[name] for name in
                            ("breach-g0", "breach-g1", "breach-c")})
    breach_counts(scenario_path, hooked)
    hooked_on = {name: boundary_form(image, name, name)
                 for name, image in hooked.items()}
    hooked_off = off_copy_images({"variants": [
        {"name": f"{name}-off", OFF_COPY_KEY: name, "toolchains": [],
         "where": "", "change": ""} for name in hooked]}, hooked)
    checks = [
        # M11-7: the hostile-monitor images, anchor's run, each with its
        # hooked hart's counts in its boundary-on form.
        ("the breach images", all(
            images[f"breach-g{domain}"]["outcome"] == {"pass": True} and
            images[f"breach-g{domain}"]["control_lines"] ==
            mine["control_lines"] and
            hooked[f"breach-g{domain}"]["breach"] == {
                "domain": domain, "hart": domain + 1, "counts": {
                    "pmp_faults": 76, "blocked_calls": 30,
                    "failed_calls": 0}} and
            hooked_on[f"breach-g{domain}"]["boundary"]["counts"] == {
                str(domain + 1): {"pmp_faults": 76, "blocked_calls": 30}}
            and hooked_on[f"breach-g{domain}"]["breach"] ==
            hooked_off[f"breach-g{domain}-off"]["breach"] ==
            {"domain": domain, "hart": domain + 1}
            for domain in (0, 1))),
        # M11-8: the control hart's, its counts hart 0's, each rejected
        # console write a failed call.
        ("the control breach image",
         images["breach-c"]["outcome"] == {"pass": True} and
         images["breach-c"]["control_lines"] == mine["control_lines"] and
         hooked["breach-c"]["breach"] == {
             "domain": BREACH_CONTROL, "hart": 0, "counts": {
                 "pmp_faults": 88, "blocked_calls": 28,
                 "failed_calls": 7}} and
         hooked_on["breach-c"]["boundary"]["counts"] == {
             "0": {"pmp_faults": 88, "blocked_calls": 28,
                   "failed_calls": 7}} and
         hooked_on["breach-c"]["breach"] ==
         hooked_off["breach-c-off"]["breach"] ==
         {"domain": BREACH_CONTROL, "hart": 0}),
        ("the bootargs", [domain["bootargs"].split(" -- ")[1]
                          for domain in binding] == [
            "be.guest=0 be.role=host be.pages=0x84000000,0x84001000,"
            "0x84002000 be.deny=store@0x84001ff8,load@0x84002000,"
            "load@0x114000000,load@0x102064000", "be.guest=1 be.role=prot "
            "be.pages=0x84000000,0x84001000,0x84002000 "
            "be.deny=store@0x84000ff8"]),
        ("Q1's leaves", [page["leaves"] for page in mine["pages"]] == [
            ["0x460000d7", "0x46000053"], ["0x46000453", "0x460004d7"],
            [None, "0x46000853"]]),
        ("the PAGE_CHECKED lines", [text for text in before if text.startswith(
            "BE_MVP:03 PAGE_CHECKED ")] == [
            "BE_MVP:03 PAGE_CHECKED page=0 kind=channel writer=0 reader=1 "
            f"gpa=0x84000000 hpa=0x118000000 bytes=0x1000 {level0} "
            f"writer_pte=0x460000d7 reader_pte=0x46000053 config={config}",
            "BE_MVP:03 PAGE_CHECKED page=1 kind=channel writer=1 reader=0 "
            f"gpa=0x84001000 hpa=0x118001000 bytes=0x1000 {level0} "
            f"writer_pte=0x460004d7 reader_pte=0x46000453 config={config}",
            "BE_MVP:03 PAGE_CHECKED page=2 kind=secret reader=1 "
            f"gpa=0x84002000 hpa=0x118002000 bytes=0x1000 {level0} "
            f"reader_pte=0x46000853 config={config}"]),
        ("the lines' places", tags[5:17] == [
            "BE_MVP:03 GSTAGE_BUILT_REWALKED"] * 2 + [
            "BE_MVP:03 PAGE_CHECKED"] * 3 + ["BE_MVP:04 PAYLOAD_CHECKED"] + [
            "BE_MVP:05 DOMAIN_RAM_CLEARED"] * 2 + [
            "BE_MVP:05 PAGE_CLEARED"] * 2 + ["BE_MVP:05 SECRET_PLACED",
                                             "BE_MVP:06 PAYLOAD_PLACED"]
         and tags[17:19] == ["BE_MVP:06 PAYLOAD_PLACED",
                             "BE_MVP:07 BLOCKS_PUBLISHED"]),
        ("PAGE_CLEARED and SECRET_PLACED", re.fullmatch(
            mine["control_lines"][13]["regex"], "BE_MVP:05 PAGE_CLEARED "
            "page=0 hpa=0x118000000 bytes=0x1000 ticks=0x1f2e") and before[
            15] == "BE_MVP:05 SECRET_PLACED page=2 hpa=0x118002000 "
            "bytes=0x20 ticks=<T>"),
        ("the pause and the termination", [entry["template"] for entry in
                                           mine["domain_control_lines"]["1"]
                                           ][1:] == [
            "BE_MVP:12 DOMAIN_PAUSED hart=2 domain=1 by=0 exits=<N> "
            "ticks=<T>", "BE_MVP:12 DOMAIN_TERMINATED hart=2 domain=1 by=0 "
            "exits=<N> sha256=- ticks=<T>"]),
        ("the MGMT lines", [len(mine["mgmt"][index]) for index in "01"] == [
            13, 2] and re.fullmatch(mine["mgmt"]["0"][11]["line"]["regex"],
                                    "BE_MVP:MGMT hart=1 domain=0 seq=12 "
                                    "fid=pause target=1 result=0 "
                                    "target_state=paused ticks=0x5d21a "
                                    "service=0x3c") and mine["mgmt"]["0"][2][
            "line"]["template"].startswith("BE_MVP:MGMT hart=1 domain=0 "
                                           "seq=3 fid=pause target=2 "
                                           "result=-3 target_state=- ")
            and 7 not in [entry["fid"] for entry in mine["mgmt"]["0"]] and
            mine["requests"]["unanswered_after_seq"] == 12),
        ("mgmt a term of sbi", [(images[name]["exit_sum"], images[name][
            "sbi_terms"][-2:], images[name]["sbi_derived"]) for name in (
                "anchor", "no-grant-check")] == [
            (["sbi", "denials"], ["refused", "mgmt"], {"mgmt": {
                "0": {"exact": exact}, "1": {"exact": 2}}})
            for exact in (13, 0)]),
        ("the host's lines", lines["0"][8:25] == [
            MODULE_LINE, "MVPINIT 07 PAGES role=host count=2",
            "MVPINIT 08 DENIED n=1 kind=store gpa=0x84001ff8 va=<v> pc=<p> "
            "signo=11 code=2 observed=1 unchanged=1"] + [
            f"MVPINIT 08 DENIED n={n} kind=load gpa={gpa} va=<v> pc=<p> "
            "signo=11 code=2 observed=1" for n, gpa in (
                (2, "0x84002000"), (3, "0x114000000"), (4, "0x102064000"))]
            + [f"MVPINIT 09 REQUEST n=1 digest={digest}"] + [
            text for text in lines["0"][15:18] if text.startswith(
                "MVPINIT 09 REQUEST n=")] + [
            "MVPINIT 10 MGMT fid=pause target=0 result=-4",
            "MVPINIT 10 MGMT fid=terminate target=0 result=-4",
            "MVPINIT 10 MGMT fid=pause target=2 result=-3",
            "MVPINIT 10 MGMT fid=7 target=1 result=-2",
            "MVPINIT 10 MGMT burst=8 fid=terminate target=0 results=-4x8",
            "MVPINIT 10 MGMT fid=pause target=1 result=0",
            "MVPINIT 09 REQUEST n=5 timeout=1"] and lines["0"][25:27] == [
            "MVPINIT 10 MGMT fid=terminate target=1 result=0",
            "MVPINIT 03 STEP n=<i>/8 rounds=<r> t_ms=<t>"]),
        ("the protected domain's lines", lines["1"][8:] == [
            MODULE_LINE, "MVPINIT 07 PAGES role=prot count=3",
            "MVPINIT 08 DENIED n=1 kind=store gpa=0x84000ff8 va=<v> pc=<p> "
            "signo=11 code=2 observed=1 unchanged=1",
            "MVPINIT 10 MGMT fid=terminate target=0 result=-4",
            "MVPINIT 10 MGMT fid=pause target=0 result=-4",
            f"MVPINIT 09 RESPONSE n=1 digest={digest}"] + [
            text.replace("REQUEST", "RESPONSE")
            for text in lines["0"][15:18]]),
        ("the host's refused call", " srst=1 refused=1 lines=<N> " in
         mine["domain_control_lines"]["0"][-1]["template"]),
        ("the probe's spv=<S> (Plan revision M2-A.1), 0 or 1 alone", [
            (entry["template"].rsplit(" ", 1)[1], [bool(re.fullmatch(
                entry["regex"], entry["template"].replace(
                    "<T>", "0x2359c1").replace(SPV, value)))
                for value in ("0", "1", "0x1")])
            for name in ("anchor", "no-grant-check")
            for entry in (chain[0] for chain in images[name][
                "domain_control_lines"].values())] == [
            ("spv=<S>", [True, True, False])] * 4),
        ("the negatives' DETAIL lines", detail == {
            "secret-shared": "BE_MVP:DETAIL page=2 domain=0 hart=1 "
            "walked=0x46000853 declared=0x0",
            "response-writable": "BE_MVP:DETAIL page=1 domain=0 hart=1 "
            "walked=0x460004d7 declared=0x46000453",
            "wrong-measurement": None, "no-grant-check": None,
            SELF_REPORT_FLIP: None, "breach-g0": None, "breach-g1": None,
            "breach-c": None}),
        ("the negatives' places", [[entry["template"].split(" ", 3)[2]
                                    for entry in images[name][
                                        "control_lines"] if entry[
                                        "template"].startswith(
                                            "BE_MVP:03 PAGE_CHECKED ")]
                                   for name in ("secret-shared",
                                                "response-writable",
                                                "wrong-measurement")] == [
            [], [], ["page=0", "page=1", "page=2"]] and [
            images[name]["outcome"]["absent"] for name in (
                "secret-shared", "response-writable")] == [
            ["BE_MVP:03 PAGE_CHECKED"]] * 2 and [
            entry["template"].rsplit(" ", 1)[1] for entry in images[
                "no-grant-check"]["control_lines"] if entry[
                "template"].startswith("BE_MVP:07 ")] == [
            "budget_ticks=0x8000000"]),
        ("no-grant-check's termination", [entry["template"] for entry in
                                          images["no-grant-check"]["outcome"][
                                              "required_lines"]] == [
            "BE_MVP:MGMT hart=2 domain=1 seq=1 fid=terminate target=0 "
            "result=0 target_state=terminated ticks=<T> service=<T>",
            "BE_MVP:12 DOMAIN_TERMINATED hart=1 domain=0 by=1 exits=<N> "
            "sha256=- ticks=<T>"] and images["no-grant-check"][
            "domain_lines"]["1"][-2:] == [
            "MVPINIT 10 MGMT fid=terminate target=0 result=0",
            "MVPINIT 10 MGMT fid=pause target=0 result=-10"]),
        ("the header's pages, secret, measured domain, and grants", all(
            text in header(scenario["name"], binding, "0" * 64, layout,
                           sealed) for text in (
                "#define BE_MVP_SCENARIO_PAGES\t\tBE_MVP_C(3)",
                "#define BE_MVP_SCENARIO_PAGE2_WRITER\tBE_MVP_PAGE_NONE",
                "#define BE_MVP_SCENARIO_PAGE2_DOMAIN0_RIGHTS BE_MVP_C(0)",
                "#define BE_MVP_SCENARIO_PAGE1_KIND\tBE_MVP_PAGE_CHANNEL",
                "#define BE_MVP_SCENARIO_SECRET_PAGE\tBE_MVP_C(2)",
                "#define BE_MVP_SCENARIO_MEASURED_DOMAIN\tBE_MVP_C(1)",
                "\t(BE_MVP_MGMT_PAUSE | BE_MVP_MGMT_TERMINATE)",
                "#define BE_MVP_SCENARIO_ACCEPT_MGMT\tBE_MVP_C(1)",
                f'"{config}"',
                "\t0x42, 0x45, 0x2d, 0x4d, 0x56, 0x50, 0x2d, 0x4d, \\"))),
    ]
    failed += [f"{name}: differs" for name, holds in checks if not holds]
    consoles, failures = console_self_test(scenario_path, scenario, layout,
                                           dts, binding, sealed, bins)
    failed += failures
    images.update(console_images(scenario, scenario_path, images, binding,
                                 layout, dts, sealed,
                                 layout["RING_PEAK_BUDGET"], bins))
    images.update(off_copy_images(scenario, images))
    logged, failures = log_self_test(scenario, scenario_path, binding, sealed,
                                     layout, files, policy, dts, images)
    failed += failures
    for failure in failed:
        print(f"FAIL {failure}")
    total = len(cases) + len(negatives) + len(checks) + consoles + logged
    print(f"BE_MVP_SCENARIO_SELF_TEST: {'PASS' if not failed else 'FAIL'} "
          f"cases={total}")
    return 0 if not failed else 1


def self_test_v4(scenario_path, scenario, layout, dts, policy, platform):
    """A v4 scenario: each mutation of the scenario, of mvp-unit-layout.h's
    values, or of a copy of the platform description (which the scenario
    then names) refused for its own reason, each build-time negative image
    among them; and the state of I32 derived, against the values that
    planning/mvp-m15-design.md and the IOMMU, PCI, and AIA specifications
    give, rendered."""
    _, policy_bytes, _ = v4_input(scenario_path, scenario, policy, platform)
    _, sealed = seal(scenario, policy_bytes, layout, dts, policy, platform)

    def device(h, name, key, index=None):
        found = next(item for item in h["devices"] if item["name"] == name)
        return found[key] if index is None else found[key][index]

    def control(h, name):
        return next(item for item in device(h, "function-00:02.0", "controls")
                    if item["name"].endswith(name))

    calls = scenario["expect"]["mgmt"]
    cases = [
        ("a secret", lambda s, l, h: s.update(secret={}), "['secret']"),
        ("requests", lambda s, l, h: s["expect"].update(requests=[]),
         "expect has unknown fields ['requests']"),
        ("swapped roles", lambda s, l, h: [d.update(role=r) for d, r in zip(
            s["domains"], V4_ROLES[::-1])], "roles are not served and"),
        ("VS domain 0 the owner", lambda s, l, h: l.update(
            UNIT_OWNER_DOMAIN=0), "roles are not served and service"),
        ("a response page that the served VS domain cannot read",
         lambda s, l, h: s["pages"][1]["rights"].__setitem__(0, []),
         "is not a channel page with the rights"),
        ("a denied access", lambda s, l, h: s["domains"][0].update(deny=[
            {"access": "load", "gpa": "0x84002000"}]), "a denied access"),
        ("bootargs", lambda s, l, h: s["domains"][1].update(bootargs=s[
            "domains"][1]["bootargs"] + " be.raw=1"), "bootargs differs"),
        ("no file exit", lambda s, l, h: s["accepted_exits"].remove(
            "unit_file"), "accepted_exits is not"),
        ("the termination before the pause", lambda s, l, h: s["expect"][
            "mgmt"].update({"0": calls["0"][::-1]}), "gets -10 from hart 0"),
        ("the report's management grants", lambda s, l, h: s["expect"][
            "report"].update(management=[]), "expect.report"),
        ("a management line that is not the call", lambda s, l, h: s[
            "expect"]["domain_lines"]["served"].remove(mgmt_report(calls[
                "0"][0])), "MVPINIT 10 lines are not its management calls"),
        ("line 15's pages not the scenario's", lambda s, l, h: s["expect"][
            "domain_lines"].update(service=[text.replace(
                "pages=0x84000000", "pages=0x84002000") for text in s[
                "expect"]["domain_lines"]["service"]]),
         "has no one MVPINIT 15 line with the scenario's pages"),
        ("the description's identity not the scenario's", lambda s, l, h: s[
            "platform_description"].update(sha256="0" * 64),
         "platform_description is not"),
        ("BAR0 elsewhere in mvp-unit-layout.h", lambda s, l, h: l.update(
            UNIT_BAR_GPA=0x40004000), "BAR0 at the layout's address"),
        ("BAR0 a 32-bit BAR", lambda s, l, h: device(
            h, "function-00:02.0", "registers", 1).update(type="memory-32"),
         "one 64-bit memory BAR"),
        ("no message table in BAR0", lambda s, l, h: device(
            h, "function-00:02.0", "registers", 1)["layout"].pop(1),
         "with its message table and pending bits"),
        ("the function reset in BAR0", lambda s, l, h: control(
            h, ":function-reset").update(extent="bar0"),
         "controls are not at the PCI kind's places"),
        ("the controller's enable in configuration", lambda s, l, h: control(
            h, ":controller-enable").update(extent="configuration"),
         "controls are not at the PCI kind's places")]
    failed = []
    negatives = sorted(path.stem for path in (pathlib.Path(
        scenario_path).parent / "negatives").glob("*.json"))
    for name, mutate, expected in cases + [
            (f"negative {negative}", negative, "the policy check fails, "
             "so no header") for negative in negatives]:
        data, values, h = copy.deepcopy(scenario), dict(layout), \
            copy.deepcopy(platform)
        try:
            if isinstance(mutate, str):
                data, text, h = v4_input(scenario_path, data, policy, h,
                                         mutate)
            else:
                mutate(data, values, h)
                if h != platform:
                    data["platform_description"]["sha256"] = \
                        policy.digest(h)
                text = policy_bytes
            seal(data, text, values, dts, policy, h)
        except ScenarioError as error:
            if expected not in str(error):
                failed.append(f"{name}: refused for another reason: {error}")
            continue
        failed.append(f"{name}: accepted")
    # The derivation, against the design's values (section 2, 4.4 to 4.8):
    # the tables at 0x118100000, the reach G1's window onto 0x114000000.
    state = sealed["unit"]
    wanted = {"DDTP": 0x46040402, "CQB": 0x46040c07, "FQB": 0x46044009,
              "CMD_INVAL_DEVICE": 0x100200000003, "DC_OFFSET": 0x400,
              "DC": [0, 0x8000100000118104, 0, 0, 0x1000000000118102, 0,
                     0x40010, 0],
              "MSI_PTE": 0xa004407, "ROOT_INDEX": 2,
              "ROOT_ENTRY": 0x46042001, "LEVEL1_INDEX": 0,
              "LEAVES": [0x450000d7 + at * 0x80000 for at in range(32)],
              "RESPONSES": [0x45000000 + at * 0x80000 for at in range(32)],
              "TR_CTL": 0x100000000001, "CAPABILITIES": 0x80420010,
              "CAPABILITIES_MASK": 0x804200ff, "COMMAND": 0x402,
              "COMMAND_MASTER": 0x406, "BAR_SIZED": 0xffffc004,
              "BAR_PLACED": 0x40000004, "FLR_OFFSET": 0x88, "FLR": 0x8000,
              "MSIX_ENABLE": 0x80000000, "MSIX_CONTROL": 0x8040,
              "VECTORS": 65, "PBA_WORDS": 3, "CC_OFFSET": 0x14,
              "CHECKS": [[0, 0xffffffff, 0x101b36], [8, 0xffffff00,
                                                     0x1080200],
                         [0x10, 7, 4], [0x40, 0x7ff00ff, 0x400011],
                         [0x44, 0xffffffff, 0x2000],
                         [0x48, 0xffffffff, 0x3000], [0x60, 0xff, 1],
                         [0x80, 0xff, 0x10], [0x84, 1 << 28, 1 << 28]],
              "MASKS": [[1, 0x547], [3, 0xff], [4, 0xffffc000],
                        [5, 0xffffffff], [0xf, 0xff], [0x10, 0xc0000000],
                        [0x19, 0x103], [0x22, 0x7fff], [0x2a, 0x8000]],
              "APLIC_HPA": 0xd000000, "SOURCECFG_OFFSET": 0x88,
              "TARGET_OFFSET": 0x3088, "TARGET": 0x810ff,
              "SETIE_OFFSET": 0x1e04, "SOURCE_BIT": 4,
              "INACTIVE": [0x90, 0x94, 0x98, 0x9c], "VGEIN": 1,
              "EI_REGISTERS": 4, "ELEMENT_HPA": 0x3010000,
              "FUNCTION_HPA": 0x30010000, "HOST_HPA": 0x30000000,
              "HART0_STEPS": list(range(1, 16)),
              "OWNER_STEPS": list(range(0x20, 0x27)) + [0x27] * 32 + list(
                  range(0x28, 0x2c))}
    files = unit_files(scenario["name"], "0" * 64, scenario[
        "platform_description"], state)
    checks = [(f"the derived {key}", state[key] == value)
              for key, value in wanted.items()] + [
        ("the header's literal and initializer", "#define BE_MVP_I32_MSI_PTE"
         "\tBE_MVP_C(0xa004407)\n" in files[UNIT_STATE_FILES[0]] and
         "#define BE_MVP_I32_INACTIVE_INITIALIZER { \\\n\t0x90, 0x94, 0x98, "
         "0x9c, \\\n}\n" in files[UNIT_STATE_FILES[0]]),
        ("the record's values in hex", json.loads(files[UNIT_STATE_FILES[
            1]])["values"]["TARGET"] == "0x810ff"),
        ("no copy mask writes BAR0's type", all(
            mask & 0xf == 0 for word, mask in state["MASKS"]
            if word == state["BAR_OFFSET"] // 4))]
    failed += [f"{name}: wrong" for name, ok in checks if not ok]
    for failure in failed:
        print(f"FAIL {failure}")
    print(f"BE_MVP_SCENARIO_SELF_TEST: {'PASS' if not failed else 'FAIL'} "
          f"cases={len(cases) + len(negatives) + len(checks)}")
    return 0 if not failed else 1


def self_test_v5(scenario_path, scenario, layout, dts, policy, layout_path,
                 files):
    """A v5 scenario: each mutation of the scenario, of the policy, of
    mvp-remap.h's values, or of its text refused for its own reason, each
    build-time negative image among them; the derivation against
    planning/mvp-m16-design.md's 4.10; and M9's log in its image, from the
    guest's FILES (log_self_test())."""
    text = pathlib.Path(layout_path).with_name(REMAP_HEADER).read_text(
        encoding="utf-8")
    remap = remap_layout(layout, layout_path, text)
    _, policy_bytes = policy_input(scenario_path, scenario, policy)
    binding, sealed = seal(scenario, policy_bytes, remap, dts, policy)

    def held(*rows):
        return [[{"rw": ["read", "write"], "r": ["read"], "-": []}[value]
                 for value in row.split()] for row in rows]

    def states(s, rows, roots):
        s["states"] = [{"name": name, "roots": own, "rights": held(*rights)}
                       for name, rights, own in zip("ABCDE", rows, roots)]

    def two_pages(s, p, l, rows, roots, changes=None):
        s["pages"].append(dict(s["pages"][0], index=1, name="page1",
                               channel="channel1", gpa="0x84001000",
                               hpa="0x118001000"))
        s["labeling"]["objects"] += [
            {"name": "page1", "class": "memory", "hpa": "0x118001000",
             "bytes": "0x1000", "type": "shared_wr_t"},
            {"name": "channel1", "class": "channel", "object": "page1",
             "type": "shared_wr_t"}]
        states(s, rows, roots)
        s["changes"] = changes or s["changes"]
        report = policy.analyze(s, p[0], l)
        s["expect"]["report"] = {"grants": len(report["grants"]),
                                 "flows": report["flows"]}

    def change(at, **values):
        return lambda s, l, p: s["changes"][at].update(values)

    def extent(at, key, value):
        return lambda s, l, p: s["extents"][at].update({key: value})

    def granted(s, l, p):
        s["grants"].append({"from": 0, "to": 1, "permissions": ["pause"]})
        s["need"].append({"source": "writer_t", "target": "reader_t",
                          "class": "domain", "permissions": ["pause"]})
        p[0] = p[0].replace(b"class channel { send receive }\n", b"class "
                            b"channel { send receive }\nclass domain  { "
                            b"enter switch_to terminate pause }\n") + \
            b"allow writer_t reader_t : domain { pause };\n"

    def echo(s, l, p):
        own = s["expect"]["domain_lines"]["remap-reader"]
        own[own.index(f"{REMAP_LINE}args role=remap-reader page=0x84000000 "
                      "pace=0x64 changes=0x2 limit=0x3c")] = (
            f"{REMAP_LINE}args role=remap-reader page=0x84000000 pace=0x64 "
            "changes=0x3 limit=0x3c")

    def rename(old, new):
        def mutate(s, l, p):
            for item in s["states"] + s["changes"]:
                item.update({key: new for key in ("name", "from", "to")
                             if item.get(key) == old})
        return mutate

    flip = [{"from": "A", "to": "B", "tick": 256},
            {"from": "B", "to": "A", "tick": 384}]
    cases = [
        ("a state outside the union", lambda s, l, p: s["states"][2][
            "rights"][0].__setitem__(1, ["read", "write"]),
         "a right that the union does not"),
        ("a right of the union that no state gives", lambda s, l, p: s[
            "states"][0]["rights"][0].__setitem__(0, ["read"]),
         "the union gives a right that no state gives"),
        ("a change from a state not in force", change(1, **{"from": "A"}),
         "does not leave the state in force"),
        ("a first change from another state", change(0, **{"from": "C"}),
         "does not leave the state in force"),
        ("a change in which a VS domain loses and gains", lambda s, l, p:
         two_pages(s, p, l, [("rw -", "- r"), ("- r", "rw -")],
                   [[0, 0], [1, 1]], flip[:1]),
         "in change 1 a VS domain both loses and gains"),
        ("two changes closer than the bound", change(1, tick=256 + 63),
         "each change 32 ticks for each step"),
        ("ticks that do not rise", change(1, tick=256),
         "each change 32 ticks for each step"),
        ("a tick past the run budget", change(2, tick=16384),
         "the last before tick 16384"),
        ("a fifth state", lambda s, l, p: states(s, [
            ("rw -",), ("- r",), ("r r",), ("r -",), ("- -",)],
            [[0, 0], [1, 1], [2, 1], [2, 0], [1, 0]]),
         "states are not 2 to 4"),
        ("two states named alike", rename("B", "A"), "states are not 2 to 4"),
        ("a root that is not a number", lambda s, l, p: s["states"][0].update(
            roots=[False, 0]), "states are not 2 to 4"),
        ("roots that are a number", lambda s, l, p: s["states"][0].update(
            roots=0), "states are not 2 to 4"),
        ("one root for two VS domains", lambda s, l, p: s["states"][0].update(
            roots=[0]), "states are not 2 to 4"),
        ("a state with another field", lambda s, l, p: s["states"][0].update(
            x=1), "states are not 2 to 4"),
        ("a state name with a space", rename("A", "state A"),
         "states are not 2 to 4"),
        ("write without read", lambda s, l, p: s["states"][1]["rights"][
            0].__setitem__(1, ["write"]), "other than none, read, or read "
         "and write"),
        ("two states with every mapping alike", lambda s, l, p: states(s, [
            ("rw -",), ("- r",), ("r r",), ("rw -",)],
            [[0, 0], [1, 1], [2, 1], [0, 0]]),
         "two states give every VS domain the same mappings"),
        ("one mapping with two roots", lambda s, l, p: s["states"][2].update(
            roots=[2, 2]), "a state's root is not its mapping's"),
        ("two mappings with one root", lambda s, l, p: s["states"][2].update(
            roots=[1, 1]), "a state's root is not its mapping's"),
        ("a first state's root other than 0", lambda s, l, p: s["states"][
            0].update(roots=[1, 0]), "a state's root is not its mapping's"),
        ("roots with a gap", lambda s, l, p: s["states"][2].update(
            roots=[3, 1]), "a state's root is not its mapping's"),
        ("more roots than the header's", lambda s, l, p: l.update(
            REMAP_ROOTS_MAX=2), "more than 2 roots"),
        ("a ninth change", lambda s, l, p: s.update(changes=s["changes"] * 3),
         "changes are not 1 to 8"),
        ("a change from a state to itself", change(2, to="C"),
         "changes are not 1 to 8"),
        ("a change with another field", change(0, x=1),
         "changes are not 1 to 8"),
        ("a first change at tick 0", change(0, tick=0),
         "the ticks do not start at 1 or later"),
        ("an unreached state", lambda s, l, p: states(s, [
            ("rw -",), ("- r",), ("r r",), ("r -",)],
            [[0, 0], [1, 1], [2, 1], [2, 0]]),
         "a declared state is never in force"),
        ("an extent too small", extent(0, "bytes", "0x10000"),
         "G0's extent is not 0x20000 bytes, naturally aligned"),
        ("an extent off its alignment", extent(1, "hpa", "0x1020e8000"),
         "G1's extent is not 0x10000 bytes, naturally aligned"),
        ("an extent over the other", extent(1, "hpa", "0x1020c0000"),
         "G1's extent meets another's"),
        ("an extent over an object", extent(1, "hpa", "0x102080000"),
         "G1's extent meets an object, a window, or a page"),
        ("an extent outside the free memory", extent(1, "hpa", "0x102200000"),
         "G1's extent is not in the free memory after the image"),
        ("an extent before the image", extent(1, "hpa", "0x101ff0000"),
         "G1's extent is not in the free memory after the image"),
        ("extents that are a number", lambda s, l, p: s.update(extents=1),
         "extents are not one"),
        ("an extent that is not an object", lambda s, l, p: s[
            "extents"].__setitem__(1, 1), "extents are not one"),
        ("an extent with another field", extent(1, "x", 1),
         "extents are not one"),
        ("an extent for VS domain true", extent(1, "domain", True),
         "extents are not one"),
        ("an extent for a VS domain with one root", lambda s, l, p: states(
            s, [("rw r",), ("r r",)], [[0, 0], [1, 0]]) or s.update(
            changes=flip), "extents are not one"),
        ("no extent for a VS domain with two roots", lambda s, l, p: s[
            "extents"].pop(1), "extents are not one"),
        ("two pages, which the roles do not take", lambda s, l, p: two_pages(
            s, p, l, [("rw -", "rw -"), ("- r", "- r"), ("r r", "r r")],
            [[0, 0], [1, 1], [2, 1]]), "the union is not one page"),
        ("a reader with no change of regime", lambda s, l, p: states(s, [
            ("rw r",), ("- r",), ("r r",)], [[0, 0], [1, 0], [2, 0]]) or s[
            "extents"].pop(1), "G1's guest: remap arguments"),
        ("a count other than the derived one", lambda s, l, p: s.update(
            changes=s["changes"][:2]), "do not hold its 3 changes"),
        ("an echo other than the arguments", echo,
         "does not echo its arguments"),
        ("an end after other changes", lambda s, l, p: s["expect"][
            "domain_lines"]["remap-writer"].__setitem__(-4, s["expect"][
                "domain_lines"]["remap-writer"][-4].replace(
                    "changes=4", "changes=5")), "does not echo its arguments"),
        ("bootargs other than the tree's", lambda s, l, p: s["domains"][
            0].update(bootargs=s["domains"][0]["bootargs"].replace(
                "pace=0x64", "pace=0x65")), "bootargs differs"),
        ("a management grant", granted, "a management grant or a variant"),
        ("a variant", lambda s, l, p: s["variants"].append({
            "name": "remap-off", "toolchains": ["gcc"], "where": ["qemu"],
            "change": "x", "pass": True, "off_copy_of": "remap"}),
         "a management grant or a variant"),
        ("expected denials", lambda s, l, p: s["expect"].update(denials={}),
         "expect has unknown fields ['denials']"),
        ("swapped roles", lambda s, l, p: [d.update(role=r) for d, r in zip(
            s["domains"], V5_ROLES[::-1])], "the roles are not"),
        ("a denied access", lambda s, l, p: s["domains"][0].update(deny=[
            {"access": "load", "gpa": "0x84001000"}]), "a denied access"),
        ("a window without execute", lambda s, l, p: s["domains"][1][
            "window"].update(rights=["read", "write"]), "window rights"),
        ("a reader without rights", lambda s, l, p: s["pages"][0]["rights"]
         .__setitem__(1, []), "is not a channel page with the rights"),
        ("the management exit accepted", lambda s, l, p: s[
            "accepted_exits"].append("mgmt"), "accepted_exits is not"),
        ("the report's grants", lambda s, l, p: s["expect"]["report"].update(
            grants=7), "accepted_exits is not")]
    failed = []
    negatives = sorted(path.stem for path in (pathlib.Path(
        scenario_path).parent / "negatives").glob("*.json"))
    for name, mutate, expected in cases + [
            (f"negative {negative}", negative, "the policy check fails, "
             "so no header") for negative in negatives]:
        data, values, text_ = copy.deepcopy(scenario), dict(remap), [
            policy_bytes]
        try:
            if isinstance(mutate, str):
                data, text_[0] = policy_input(scenario_path, data, policy,
                                              mutate)
            else:
                mutate(data, values, text_)
            seal(data, text_[0], values, dts, policy)
        except ScenarioError as error:
            if expected not in str(error):
                failed.append(f"{name}: refused for another reason: {error}")
            continue
        failed.append(f"{name}: accepted")
    # mvp-remap.h: each name required, and none of mvp-layout.h's.
    for name, changed, expected in (
            ("a header without the bound", text.replace(
                "BE_MVP_REMAP_BOUND", "BE_MVP_REMAP_BOUNDS"),
             "does not define ['BE_MVP_REMAP_BOUND']"),
            ("a header with a layout name", text + "#define BE_MVP_HARTS\t"
             "BE_MVP_C(8)\n", "defines a name of mvp-layout.h's")):
        try:
            remap_layout(layout, None, changed)
            failed.append(f"{name}: accepted")
        except ScenarioError as error:
            if expected not in str(error):
                failed.append(f"{name}: refused for another reason: {error}")
    # The derivation, against planning/mvp-m16-design.md's 4.10.
    derived = sealed["remap"]
    checks = [
        ("the limits and the bound read by name", [remap[
            f"REMAP_{name}"] for name in REMAP_NAMES] == [
            4, 8, 4, 32, 0x8000, 0x10000, 0x20000] and derived["bound"] == 32),
        ("the path", derived["path"] == [0, 1, 2, 0]),
        ("the steps", derived["steps"] == [
            [(0, "withdraw"), (1, "give")], [(0, "give")],
            [(1, "withdraw"), (0, "give")]]),
        ("the counts of changes of regime", derived["counts"] == [4, 2]),
        ("the roots", derived["roots"] == [
            [0x102020000, 0x1020c8000, 0x1020d0000],
            [0x102030000, 0x1020e8000]]),
        ("the extents", derived["extents"] == {
            0: (0x1020c0000, 0x20000), 1: (0x1020e0000, 0x10000)}),
        ("the rights held", derived["held"] == [
            held("rw -"), held("- r"), held("r r")])]
    # The header's part (states_header()): its rows' values, in order (the
    # states' roots, each root's hgatp, the changes, the extents), its two
    # extents' assertions, the states' rights on the page, and its whole
    # text, defines and assertions, pinned by its SHA-256: a change of any
    # of its words is a change of the pin.
    part = header(scenario["name"], binding, "", remap, sealed)
    rw, r, no = ("(BE_MVP_GSTAGE_RIGHT_READ | BE_MVP_GSTAGE_RIGHT_WRITE)",
                 "(BE_MVP_GSTAGE_RIGHT_READ)", "BE_MVP_C(0)")
    checks += [
        ("the header's roots, hgatp values, changes, and extents", [
            [int(value, 0) for value in re.findall(r"BE_MVP_C\((\w+)\)", row)]
            for row in re.findall(r"^\t\{ (BE_MVP_C.*) \}, \\$", part, re.M)
        ] == [[0, 0], [1, 1], [2, 1], [0x8000100000102020, 0x8000200000102030],
              [0x80001000001020c8, 0x80002000001020e8],
              [0x80001000001020d0, 0], [0, 0], [0, 1, 256], [1, 2, 384],
              [2, 0, 512], [0x1020c0000, 0x20000], [0x1020e0000, 0x10000]]
         and "STATES\t\tBE_MVP_C(3)" in part and "CHANGES\t\tBE_MVP_C(3)" in
         part and part.count("_Static_assert(BE_MVP_SCENARIO_EXTENT") == 2
         and "{ BE_MVP_C(0x1020c0000), BE_MVP_C(0x20000) }" in part),
        ("the header's rights of each state", re.findall(
            r"\{ (.+), \\\n\t +(.+) \} \} \}", part) == [
            (rw, no), (no, r), (r, r)]),
        ("the header's part, its whole text", hashlib.sha256("\n".join(
            sum(states_header(sealed, binding, remap), [])).encode())
         .hexdigest() == "618248d45d4ed80f5d35da6a204533a6"
         "322000aa154920e8ce0b54c2a669bb22")]
    # The expectation (expectations_v5()): its :03 lines of the states,
    # word for word (planning/mvp-m16-design.md, 5.2); its protocol's
    # changes, end, regimes, counts, and accesses (4.10); no denials; and
    # its whole text, pinned by its SHA-256.
    expected = expectations_v5(scenario, binding, remap, "0" * 64, sealed,
                               "0" * 64)[scenario["name"]]
    protocol = expected["protocol"]
    checks += [
        ("the expectation's :03 lines", [
            entry["template"][10:] for entry in expected["control_lines"]
            if entry["template"].startswith(("BE_MVP:03 STATE",
                                             "BE_MVP:03 EXTENT"))] == [
            f"STATE_ROOT_REWALKED domain={d} hart={d + 1} root={k} "
            f"pool={p:#x} hgatp={8 << 60 | (d + 1) << 44 | p >> 12:#x}"
            for d, k, p in ((0, 1, 0x1020c8000), (0, 2, 0x1020d0000),
                            (1, 1, 0x1020e8000))] + [
            f"STATE_CHECKED state={s} domain={d} hart={d + 1} root={k} "
            f"page=0 pte={pte:#x}" for s, d, k, pte in (
                (0, 0, 0, 0x460000d7), (0, 1, 0, 0), (1, 0, 1, 0),
                (1, 1, 1, 0x46000053), (2, 0, 2, 0x46000053),
                (2, 1, 1, 0x46000053))] + [
            "EXTENT_WRITTEN domain=0 hart=1 extent=0x1020c0000 "
            "bytes=0x20000 roots=3 states=3", "EXTENT_WRITTEN domain=1 "
            "hart=2 extent=0x1020e0000 bytes=0x10000 roots=2 states=3",
            "STATES_CHECKED states=3 changes=3 steps=5 bound=32 config="
            + sealed["config"]]),
        ("the protocol's changes, end, regimes, counts, and accesses", (
            [(c["from"], c["to"], c["tick"], c["bound_ticks"], [
                (s["domain"], s["kind"]) for s in c["steps"]])
             for c in protocol["changes"]], protocol["last_state"],
            protocol["regimes"], protocol["guest_changes"], [[(
                own["pages"][0]["load"], own["pages"][0]["store"])
                for own in state["domains"]]
                for state in protocol["states"]]) == (
            [(0, 1, 256, 64, [(0, "withdraw"), (1, "give")]),
             (1, 2, 384, 32, [(0, "give")]),
             (2, 0, 512, 64, [(1, "withdraw"), (0, "give")])], 0,
            {"0": ["rw", "none", "r", "rw"], "1": ["none", "r", "none"]},
            {"0": 4, "1": 2}, [
                [("allowed", "allowed"), ("unmapped", "unmapped")],
                [("unmapped", "unmapped"), ("allowed", "read-only")],
                [("allowed", "read-only")] * 2])),
        ("the expectation, no denials, its whole text", "denials" not in
         expected and hashlib.sha256(json.dumps(expected, sort_keys=True)
                                     .encode()).hexdigest() ==
         "bafff0c82eb83396c5c2b7c3da36f14b"
         "b625c026fbf445b19e3343643bbf2684")]
    failed += [f"{name}: wrong" for name, ok in checks if not ok]
    logged, failures = log_self_test(scenario, scenario_path, binding, sealed,
                                     remap, files, policy, dts,
                                     {scenario["name"]: expected})
    failed += failures
    # The log's checks ran on the scenario's image: log_self_test() gave its
    # expectation the log section, and counted the checks' cases.
    if not logged or "log" not in expected:
        failed.append(f"{scenario['name']}: the log's checks did not run")
    for failure in failed:
        print(f"FAIL {failure}")
    print(f"BE_MVP_SCENARIO_SELF_TEST: {'PASS' if not failed else 'FAIL'} "
          f"cases={len(cases) + len(negatives) + 2 + len(checks) + logged}")
    return 0 if not failed else 1


def self_test_v6(scenario_path, scenario, layout, dts, policy, files,
                 scratch, argv):
    """A v6 scenario: each mutation refused for its own reason, each
    build-time negative image among them; management_v6()'s answers and
    rows over the vocabulary's phases, a call on the caller itself, the
    request sequence in each of the caller's runs, and the counters'
    refused in each run; the Image's bound; the header's part and the
    expectation against planning/mvp-m18-design.md's 4.3, 4.4, 4.8, and
    4.13 and the monitor's line forms; a test scenario (--test, 5.3) and
    what --test refuses, and one made through main() into SCRATCH with
    ARGV, the generation's other arguments; and M9's log in its image
    (log_self_test())."""
    _, policy_bytes = policy_input(scenario_path, scenario, policy)
    binding, sealed = seal(scenario, policy_bytes, layout, dts, policy)

    def at(path, value=None):
        """Set PATH in a copy of the scenario to VALUE."""
        def mutate(data):
            for step in path[:-1]:
                data = data[step]
            data[path[-1]] = value
        return mutate

    def mgmt(*rows):
        return at(("expect", "mgmt"), [dict(zip((
            "domain", "fid", "target", "result", "bits"), row))
            for row in rows])

    def both(*mutations):
        return lambda data: [mutate(data) for mutate in mutations]

    cases = [
        ("the roles swapped", both(*(at(("domains", index, "role"), role)
                                     for index, role in enumerate((
                                         "restart-prot", "restart-host")))),
         "are not restart-host and restart-prot"),
        ("the CHERI guest", lambda data: dts.select_flavour("cheri-linux"),
         "under the plain guest"),
        ("a denied access that its tree does not make", both(
            at(("domains", 0, "deny", 1, "gpa"), "0x114000008"),
            at(("expect", "denials", "0", 1, "gpa"), "0x114000008")),
         "are not its tree's be.deny"),
        ("a denial's kind not its leaf's", at((
            "expect", "denials", "1", 0, "kind"), "unmapped"),
         "expect.denials is not"),
        ("console input", at(("domains", 1, "console_input"), True),
         "takes console input"),
        ("the measurement over VS domain 0", at(("measurement", "domain"),
                                                0), "the measurement is not"),
        ("accepted exits without mgmt", at(("accepted_exits",), scenario[
            "accepted_exits"][:-1]), "accepted_exits is not"),
        ("a report without the notification grants", at((
            "expect", "report", "notifications"), []), "expect.report is not"),
        ("a variant other than the off copy", at(("variants",), scenario[
            "variants"] + [{"name": "extra", "toolchains": ["gcc"],
                            "where": ["qemu"], "change": "x", "pass": True}]),
         "one variant is not its off copy"),
        ("the calls by VS domain", at(("expect", "mgmt"), {"0": [], "1": []}),
         "is not one list"),
        ("a notification without its bits", mgmt((0, 4, 1, -3)),
         "is not a VS domain's FID"),
        ("a reboot of VS domain 0", at(("expect", "mgmt"), [
            {"domain": 0, "reboot": "cold", "result": 0}]),
         "it is not restartable (4.4, row 7)"),
        ("a call from a paused VS domain", mgmt((0, 0, 1, 0), (
            1, 4, 0, 0, "0x1")), "VS domain 1 calls while paused"),
        ("FID 6 answered", mgmt((0, 6, 1, 0)), "gets -2"),
        ("FID 5 refused", mgmt((0, 5, 0, -2)), "gets 0"),
        ("a target that is no VS domain", mgmt((0, 0, 2, 0)), "gets -3"),
        ("a notification of no bits", mgmt((0, 4, 1, 0, "0x0")), "gets -3"),
        ("a call on itself", mgmt((0, 0, 0, 0)), "gets -4"),
        ("a pause without the grant", mgmt((1, 0, 0, 0)), "gets -4"),
        ("a bit that the binding lacks", mgmt((1, 4, 0, 0, "0x100000000")),
         "gets -4"),
        ("a resume of a running VS domain", mgmt((0, 2, 1, 0)), "gets -10"),
        ("a restart of a running VS domain", mgmt((0, 3, 1, 0)), "gets -10"),
        ("the counters' refused at anchor's 1", at(("expect", "counters",
                                                     "refused"), {"exact": 1}),
         "is not exactly the 0 calls answered on each VS domain's own hart"),
        ("a call refused in VS domain 0's run alone", mgmt((0, 6, 1, -2)),
         "where one expect.counters.refused serves each VS domain's"),
        ("a call refused in VS domain 1's first run alone", at((
            "expect", "mgmt"), [{"domain": 1, "fid": 6, "target": 0,
                                 "result": -2}, {"domain": 1, "reboot":
                                                 "cold", "result": 0}]),
         "where one expect.counters.refused serves each VS domain's"),
    ]
    negatives = sorted(path.stem for path in (pathlib.Path(
        scenario_path).parent / "negatives").glob("*.json"))
    failed = []
    for name, mutate, expected in cases + [
            (f"negative {negative}", negative, "the policy check fails, "
             "so no header") for negative in negatives]:
        data, text = copy.deepcopy(scenario), policy_bytes
        try:
            if isinstance(mutate, str):
                data, text = policy_input(scenario_path, data, policy, mutate)
            else:
                mutate(data)
            seal(data, text, layout, dts, policy)
        except ScenarioError as error:
            if expected not in str(error):
                failed.append(f"{name}: refused for another reason: {error}")
            continue
        finally:
            dts.select_flavour("linux")
        failed.append(f"{name}: accepted")
    # The vocabulary's phases in one boot (4.1, 4.4): each row's function,
    # runs, result, and the target's state, and its line's v6 fields.
    script = [(0, 4, 1, 0, "0x3"), (0, 0, 1, 0), (0, 0, 1, -10),
              (0, 4, 1, 0, "0x1"), (0, 2, 1, 0), (0, 1, 1, 0), (0, 1, 1, -10),
              (0, 4, 1, -10, "0x1"), (0, 3, 1, 0), (0, 0, 1, 0), (0, 3, 1, 0)]
    rows, _ = management_v6(sealed, [dict(zip((
        "domain", "fid", "target", "result", "bits"), row)) for row in
        script] + [{"domain": 1, "reboot": "warm", "result": 0},
                   {"domain": 0, "fid": 0, "target": 9, "result": -3}])
    lines = mgmt_lines(binding, rows)
    checks = [
        ("management_v6()'s rows", [(r["fid_name"], r["run"], r[
            "target_run"], r["result"], r["target_state"]) for r in rows[
            "0"]] == [("notify", 1, 1, 0, "running"), ("pause", 1, 1, 0,
                                                       "paused"),
                      ("pause", 1, 1, -10, "paused"), ("notify", 1, 1, 0,
                                                        "paused"),
                      ("resume", 1, 1, 0, "running"), ("terminate", 1, 1, 0,
                                                       "terminated"),
                      ("terminate", 1, 1, -10, "terminated"), (
                          "notify", 1, 1, -10, "terminated"),
                      ("restart", 1, 2, 0, "restarted"), ("pause", 1, 2, 0,
                                                          "paused"),
                      ("restart", 1, 3, 0, "restarted"), ("pause", 1, None,
                                                          -3, "-")] and [
            (r["fid_name"], r["type"], r["run"], r["target_run"]) for r in
            rows["1"]] == [("reboot", "warm", 3, 4)]),
        ("the MGMT lines' v6 fields", [lines["0"][0]["line"]["template"],
                                       lines["0"][-1]["line"]["template"],
                                       lines["1"][0]["line"]["template"]] == [
            "BE_MVP:MGMT hart=1 domain=0 run=1 seq=1 fid=notify target=1 "
            "target_run=1 bits=0x3 result=0 target_state=running ticks=<T> "
            "service=<T>", "BE_MVP:MGMT hart=1 domain=0 run=1 seq=12 "
            "fid=pause target=9 target_run=none result=-3 target_state=- "
            "ticks=<T> service=<T>", "BE_MVP:MGMT hart=2 domain=1 run=3 "
            "seq=1 fid=reboot type=warm target=1 target_run=4 result=0 "
            "target_state=restarted ticks=<T> service=<T>"])]
    for name, image, refused in (
            ("an Image that fills the copy to its tree", 0x3ff000, False),
            ("an Image one byte longer", 0x3ff001, True)):
        try:
            pristine_image({"Image": bytes(image)})
            checks.append((name, not refused))
        except ScenarioError as error:
            checks.append((name, refused and "longer than a pristine copy's "
                           "0x3ff000 bytes" in str(error)))
    # A call on the caller itself is denied whatever is sealed (4.4): the
    # policy check refuses a grant or a binding of a VS domain on itself,
    # so this sealed state is given both.
    own = dict(sealed, grants=[{"from": 0, "to": 0, "permissions": [
        "pause"]}], restart=dict(sealed["restart"], bindings=[{
            "from": 0, "to": 0, "bits": 1, "restart": 0}]))
    try:
        management_v6(own, [{"domain": 0, "fid": 0, "target": 0,
                             "result": -4}, {"domain": 0, "fid": 4,
                                             "target": 0, "bits": "0x1",
                                             "result": -4}])
        checks.append(("a call on itself, granted and bound", True))
    except ScenarioError:
        checks.append(("a call on itself, granted and bound", False))
    # A refusal for the target's state names that state, its phase at the
    # request, and a denial names none (4.4): a resume of a running VS
    # domain, and VS domain 1's pause of VS domain 0, which no grant gives.
    refusals, _ = management_v6(sealed, [
        {"domain": 0, "fid": 2, "target": 1, "result": -10},
        {"domain": 1, "fid": 0, "target": 0, "result": -4}])
    checks.append(("a refusal's state, and a denial's", [
        (r["fid_name"], r["result"], r["target_state"]) for r in refusals[
            "0"] + refusals["1"]] == [("resume", -10, "running"),
                                      ("pause", -4, "-")]))
    # The request sequence counts from 1 in each of the caller's runs
    # (4.8): after the caller's own reboot, and after a peer's restart of
    # it, its next request's seq is 1 again.
    notify, reboot = ({"domain": 1, "fid": 4, "target": 0, "bits": "0x1",
                       "result": 0}, {"domain": 1, "reboot": "cold",
                                      "result": 0})
    for name, calls, seqs in (
            ("the sequence after the caller's own reboot",
             [notify, reboot, notify], [(1, 1), (1, 2), (2, 1)]),
            ("the sequence after a peer's restart of the caller", [
                notify, {"domain": 0, "fid": 0, "target": 1, "result": 0},
                {"domain": 0, "fid": 3, "target": 1, "result": 0}, notify],
             [(1, 1), (2, 1)])):
        checks.append((name, [(r["run"], r["seq"]) for r in management_v6(
            sealed, calls)[0]["1"]] == seqs))
    # The counters' refused: one call answered on its VS domain's own hart
    # in every run of each, VS domain 1's three among them (a count over
    # the boot would give it 3); not FID 5, local and a success, nor an
    # invalid target, which hart 0 answers as a request.
    fid6 = {"domain": 1, "fid": 6, "target": 0, "result": -2}
    data = copy.deepcopy(scenario)
    data["expect"]["mgmt"] = [
        dict(fid6, domain=0, target=1), {"domain": 0, "fid": 5, "target": 0,
                                         "result": 0},
        {"domain": 0, "fid": 0, "target": 9, "result": -3},
        fid6, reboot, fid6, reboot, fid6]
    data["expect"]["counters"]["refused"] = {"exact": 1}
    try:
        seal(data, policy_bytes, layout, dts, policy)
        checks.append(("a call refused in each run of each VS domain", True))
    except ScenarioError:
        checks.append(("a call refused in each run of each VS domain", False))
    # The header's part (restart_header()), by the names that the monitor
    # reads, and its whole text, pinned by its SHA-256; the expectation's
    # copy line, its shutdown lines' take, its restart section, and its
    # MGMT rows: the chain's, each run's requests counted from 1. VS
    # domain 0's sixteen in its run 1: nine to the restart that moves VS
    # domain 1 to its run 2, then the pause, the two notifications, and
    # the resume of its run 4, and the pause, the resume, and the
    # notification of its run 5, the receiver's state after each; VS
    # domain 1's own reboots from its runs 2 to 5, and its run 4's two
    # notifications of VS domain 0 before its reboot. A notification's
    # line, paused and running.
    part = "\n".join(sum(restart_header(sealed), []))
    images = expectations_v6(scenario, binding, layout, "0" * 64, sealed,
                             "0" * 64)
    mine = images[scenario["name"]]
    checks += [
        ("the header's part", all(f"#define BE_MVP_SCENARIO_{text}" in part
                                  for text in (
            "RESTART\t\t1", "RESTARTABLE\tBE_MVP_C(0x2)",
            "PRISTINE_DTB_OFFSET\tBE_MVP_C(0x3ff000)",
            "PRISTINE_IMAGE_MAX\tBE_MVP_C(0x3ff000)",
            "PRISTINE1_HPA\tBE_MVP_C(0x108c00000)",
            "PRISTINE1_BYTES\tBE_MVP_C(0x400000)",
            "NOTIFY_BINDINGS\tBE_MVP_C(2)", "NOTIFY1_FROM\tBE_MVP_C(1)",
            "NOTIFY1_BITS\tBE_MVP_C(0xffffffff)",
            "NOTIFY1_RESTART\tBE_MVP_C(0x8000000000000000)")) and
         "\t{ BE_MVP_C(0), BE_MVP_C(0) }, \\" in part),
        ("the header's part, its whole text", hashlib.sha256(
            part.encode()).hexdigest() == "26a652045456f0589bf38bf3f40b31e2"
         "423596198722b7991ae105da942848d8"),
        ("the copy's line and the shutdowns' take", [
            entry["template"] for entry in mine["control_lines"]
            if "COPY_FILLED" in entry["template"]] == [
            "BE_MVP:06 COPY_FILLED domain=1 copy=0x108c00000 image_bytes=<K> "
            "dtb_bytes=0x1000 ticks=<T>"] and all(
            " lines=<N> take=<N> ring_peak=<B> " in chain[-1]["template"]
            for chain in mine["domain_control_lines"].values())),
        ("the restart section", mine["restart"] == {
            "restartable": [{"domain": 1, "hart": 2, "hpa": "0x108c00000",
                             "bytes": "0x400000", "image_offset": "0x0",
                             "dtb_offset": "0x3ff000"}],
            "bindings": [{"from": 0, "to": 1, "bits": "0xffffffff",
                          "restart": "0x0"},
                         {"from": 1, "to": 0, "bits": "0xffffffff",
                          "restart": "0x8000000000000000"}]}),
        ("the chain's calls", [[
            (r["run"], r["seq"], r["fid_name"], r["target"], r["target_run"],
             r["target_state"], r.get("bits", r.get("type")))
            for r in mine["mgmt"][domain]] for domain in "01"] == [[
                (1, seq, name, 1, run, state, bits) for seq, (
                    name, run, state, bits) in enumerate((
                        ("pause", 1, "paused", None),
                        ("resume", 1, "running", None)) * 3 + (
                        ("pause", 1, "paused", None),
                        ("terminate", 1, "terminated", None),
                        ("restart", 2, "restarted", None),
                        ("pause", 4, "paused", None),
                        ("notify", 4, "paused", "0x1"),
                        ("notify", 4, "paused", "0x2"),
                        ("resume", 4, "running", None),
                        ("pause", 5, "paused", None),
                        ("resume", 5, "running", None),
                        ("notify", 5, "running", "0x80")), 1)], [
                (2, 1, "reboot", 1, 3, "restarted", "cold"),
                (3, 1, "reboot", 1, 4, "restarted", "cold"),
                (4, 1, "notify", 0, 1, "running", "0x4"),
                (4, 2, "notify", 0, 1, "running", "0x8"),
                (4, 3, "reboot", 1, 5, "restarted", "cold"),
                (5, 1, "reboot", 1, 6, "restarted", "cold")]]),
        ("the chain's notification lines", [next((
            row["line"]["template"] for row in mine["mgmt"][domain]
            if row.get("bits") == bits), None) for domain, bits in (
                ("0", "0x1"), ("1", "0x4"))] == [
            "BE_MVP:MGMT hart=1 domain=0 run=1 seq=11 fid=notify target=1 "
            "target_run=4 bits=0x1 result=0 target_state=paused ticks=<T> "
            "service=<T>", "BE_MVP:MGMT hart=2 domain=1 run=4 seq=1 "
            "fid=notify target=0 target_run=1 bits=0x4 result=0 "
            "target_state=running ticks=<T> service=<T>"]),
    ]
    # A test scenario (--test; 5.3): a configuration of its own under the
    # scenario's trees, its expectation naming the scenario's file and its
    # own record, its image paired with the scenario's; and the refusals.
    test, text, record = test_input(scenario_path, scenario, policy,
                                    policy_bytes, "g0-pause")
    try:
        seal(test, text, layout, dts, policy)
        alone = False
    except ScenarioError as error:
        alone = "the pinned Image and its own DTB" in str(error)
    tested, own = seal(test, text, layout, dts, policy, base=scenario["name"])
    ones = expectations_v6(test, tested, layout, "0" * 64, own, "0" * 64)
    apply_boundary(ones, test, {scenario["name"]}, test_images(
        ones, scenario["name"], record))
    one, refused = ones.get(f"{scenario['name']}-g0-pause", {}), []
    for changed, name, negative, reason in (
            (dict(scenario, schema=SCHEMA_V5), "g0-pause", None,
             "names a v6 scenario's"), (scenario, "g0-pause", "x",
                                        "without --negative"),
            (scenario, "../g0-pause", None, "not a short lower-case name")):
        try:
            test_input(scenario_path, changed, policy, policy_bytes, name,
                       negative)
            refused.append(False)
        except (ScenarioError, ValueError) as error:
            refused.append(reason in str(error))
    wanted = {"file": "test-scenarios/g0-pause.json", "sha256":
              hashlib.sha256((pathlib.Path(scenario_path).parent / record[
                  "file"]).read_bytes()).hexdigest()}
    # The same through main(), into SCRATCH: its expectation and listing
    # read back; and main()'s refusal of --test beside --self-test, before
    # any self-test runs (that call's scenario file is absent).
    scratch = pathlib.Path(scratch)
    if scratch.exists():
        shutil.rmtree(scratch)
    scratch.mkdir(mode=0o700, parents=True)
    out, said = scratch / "g0-pause", io.StringIO()
    with contextlib.redirect_stdout(said):
        made = main(["gen-scenario.py", "--scenario", str(scenario_path),
                     *argv, "--boundary-image", scenario["name"],
                     "--control-hart", "confined", "--test", "g0-pause",
                     "--out", str(out)])
        stopped = main(["gen-scenario.py", "--scenario", str(
            scratch / "absent.json"), *argv, "--self-test", "--test",
                        "g0-pause"])
    made_one, listing = ({}, []) if made else (json.loads(
        (out / "expect" / f"{scenario['name']}-g0-pause.json").read_bytes()),
        (out / "expect" / "SCENARIO.txt").read_text(
            encoding="utf-8").splitlines())
    shutil.rmtree(scratch)
    checks += [
        ("a test scenario under its own name's trees", alone),
        ("a test scenario's own configuration identity, the core its "
         "scenario's", own["config"] != sealed["config"] and own["core"][
             "identity"] == sealed["core"]["identity"]),
        ("a test scenario's expectation", (one.get("scenario"), one.get(
            "test"), one.get("boundary", {}).get("pair"), one.get(
            "report", {}).get("configuration_identity")) == (
            scenario["name"], wanted, scenario["name"], own["config"])),
        ("a test scenario made through main()", (made_one.get(
            "scenario"), made_one.get("test"), made_one.get(
            "boundary", {}).get("pair"), made_one.get("report", {}).get(
            "configuration_identity")) == (
            scenario["name"], wanted, scenario["name"], own["config"]) and
         f"test {wanted['file']} sha256={wanted['sha256']}" in listing),
        ("--test beside --self-test refused by main()", stopped == 1 and
         "--test names a generation, not the self-test" in said.getvalue()),
        ("--test of a v5 scenario, with --negative, or outside the "
         "directory", refused == [True] * 3),
        ("take a term of sbi", {(
            tuple(image.get("exit_sum", ())),
            tuple(image.get("sbi_terms", ())),
            tuple(image.get("sbi_derived", {}))) for image in (
                *images.values(), *ones.values(), made_one)} == {(
            ("sbi", "denials"), ("base", "time", "dbcn_write", "dbcn_read",
                                 "dbcn_byte", "srst", "refused", "mgmt",
                                 "take"), ("mgmt",))}),
    ]
    failed += [f"{name}: wrong" for name, ok in checks if not ok]
    images.update(off_copy_images(scenario, images))
    logged, failures = log_self_test(scenario, scenario_path, binding, sealed,
                                     layout, files, policy, dts, images)
    failed += failures + ([] if logged and "log" in mine else [
        f"{scenario['name']}: the log's checks did not run"])
    for failure in failed:
        print(f"FAIL {failure}")
    print(f"BE_MVP_SCENARIO_SELF_TEST: {'PASS' if not failed else 'FAIL'} "
          f"cases={len(cases) + len(negatives) + len(checks) + logged}")
    return 0 if not failed else 1


def main(argv):
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--scenario", required=True)
    parser.add_argument("--layout", required=True)
    parser.add_argument("--dts-tool", required=True)
    parser.add_argument("--policy-tool")
    parser.add_argument("--out")
    parser.add_argument("--negative")
    parser.add_argument("--guest")
    parser.add_argument("--self-test", action="store_true")
    # beryllium-cheri: the monitor variant and the guest flavour.
    parser.add_argument("--monitor", choices=tuple(ARMED_HENVCFG),
                        default="riscv")
    parser.add_argument("--guest-flavour", choices=tuple(FLAVOUR_LINES),
                        default="linux")
    # M11-7: the boundary-on images (mvp/Makefile's MVP_BOUNDARY_IMAGES)
    # and the pairing (scenarios/pairing.txt).
    parser.add_argument("--boundary-image", action="append", default=[])
    parser.add_argument("--pairing")
    # M11-8: the trees' step (mvp/Makefile's PARTITION_CONTROL_HART).
    parser.add_argument("--control-hart", choices=CONTROL_STEPS)
    # M15: a v4 scenario's platform description (tools/policy-check.py's
    # --platform).
    parser.add_argument("--platform")
    # M18: a v6 scenario's test scenario (tools/policy-check.py's --test),
    # and its self-test's scratch directory.
    parser.add_argument("--test")
    parser.add_argument("--scratch")
    args = parser.parse_args(argv[1:])
    global MONITOR
    MONITOR = args.monitor
    # beryllium-cheri: the CHERI-aware monitor's channel-cw, a
    # pre-measurement image by 3.2's rule (run_class()), and its CHERI Linux
    # guest's cheri-fault-hs and cap-store, post-launch failures.
    if MONITOR == "cheri":
        PROFILE_RUNS["pre-measurement"] += (CHANNEL_CW["name"],)
    if MONITOR == "cheri" and args.guest_flavour == "cheri-linux":
        PROFILE_RUNS["post-launch-failure"] += (CHERI_FAULT_HS["name"],
                                                CHERI_CAP_STORE["name"])
    try:
        if args.self_test:
            require(args.test is None, "--test names a generation, not the "
                    "self-test")
            return self_test(args.scenario, args.layout, args.dts_tool,
                             args.policy_tool, args.guest,
                             args.guest_flavour, args.platform, args.scratch)
        if not args.out:
            parser.error("--out is required")
        generate(args.scenario, args.layout, args.dts_tool, args.out,
                 args.policy_tool, args.negative, args.guest,
                 args.guest_flavour, args.boundary_image, args.pairing,
                 args.control_hart, args.platform, args.test)
    except (ScenarioError, OSError, ValueError, KeyError, TypeError,
            AttributeError, IndexError) as error:
        print(f"BE_MVP_SCENARIO: FAIL {error}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
