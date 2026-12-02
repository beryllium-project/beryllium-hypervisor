<!-- SPDX-License-Identifier: GPL-3.0-only -->
<!-- Copyright (C) 2026 James Morris <jmorris@namei.org> -->

# Architecture Model 0.3: the generalized model (M17)

This page is M17-2's: the model's page of the
[M17 plan](mvp-m17-plan.md) (its section 8). It makes the twelve
decisions that the plan's section 5 leaves to it, lists the facts that
they rest on, says how each of the plan's requirements is met, and fixes
the build's work packages, its gate, its soft limits, and the words that
the result may use. It rests on a characterization in scratch (the
plan's rule 6): a trial of the model in the pinned proof assistant, in
files that no repository tracks. Nothing of that trial is committed, and
it is evidence for no claim. Where this page gives a number from it, it
says so.

Model 0.3 is to be an abstract model beside
[Model 0.2](architecture-model-0.2.md), whose types enumerate one fixed
profile. Its inventory, its proposal, and its sealed state are lists of
records, so that the configurations that the MVP's monitor seals at boot
can be instances of it. It is a model: nothing here is a proof about the
monitor's C code, and the result will claim none.

## Status

**Proposed by the commit that adds this page**, on the public
development line, where each commit is prepared unsigned and the
responsible human signs it off and pushes it. If that commit is on the
public `main` with the responsible human's `Signed-off-by`, this page is
accepted as written, with its questions at their defaults (section 8),
and with the decisions that section 7 lists. That sign-off authorizes
M17-3 and M17-4, as section 6 lists them, and nothing else. Any other
answer needs a revised commit before the sign-off. The project's
internal records keep the commit IDs and the instruction.

The commit that adds this page changes no accepted text, and nothing
outside `planning/`. The commit before it adds the AI-assistance
disclosure's section, which covers the M17 plan too (the plan's section
8), and the responsible human signs off both. Nothing under `model/` is
committed before that sign-off (the plan's stop 11).

## 1. In short

- **Beside, not in place.** Twelve new modules under `model/proof/`,
  named `Model03*.v`, import Model 0.2's, the policy layer's, the hart
  binding's, and stage 1's modules, and edit none of them. The gate's
  accepted files gain the lines that section 4.9 enumerates, and no
  others.
- **The input is data.** An inventory and a proposal are lists of
  records whose numbers are binary naturals; the bounds of the MVP core
  profile are parameters that an instance fixes. No type enumerates a
  profile's objects.
- **A validator that computes.** Each rule that Model 0.2 holds by its
  closed types, as a fixed table, or as a recorded answer is a check
  that Model 0.3's validator computes from its input. The validator is
  the model's own: each of its rules cites the function of the accepted
  mechanism that it was read against, and a new check of the gate reads
  those citations. It differs from the monitor's validator in four
  ways, by design, each named (section 4.3).
- **The obligations.** Model 0.3 has Model 0.2's phases without the
  switch, and two operations after sealing: the access check, and each
  hart's one entry into its VS domain. Of Model 0.2's 24 theorems, the
  characterization closed a restatement of eighteen for every accepted
  input or every reachable state; five are narrowed, each by name and
  for the responsible human's decision (section 4.4); and the bundle
  that joins them is made in the build. Each hart's entry is restated,
  not kept as a gap.
- **Four instances, generated.** The core inventory and proposal of
  `two-guests`, `te-poc`, `anchor`, and `io-service` are generated at
  each build, by a tool that calls the functions of the MVP's own
  generator, and each is shown to be accepted by computation.
  `io-service` is an instance by its core inventory and proposal alone.
- **Two bridges**, for `te-poc` and `anchor`: the roots that stage 1
  starts from are the ones that Model 0.3 derives; and the policy
  layer's view of the sealed state is the generated policy instance's,
  with the rule that sealing requires conformance to the policy
  restated over Model 0.3's sealed state. `anchor`'s management grant
  is a further input of that bridge.
- **Agreement with the code that runs.** The monitor's ported validator
  and derivation, compiled for the host, and the model's, computed in
  the proof assistant, are compared on 365 cases: the four instances,
  and 361 seeded changes of one of them. That is agreement on the cases
  compared, and it is reported as that.
- **What it will not say.** That the monitor's validator is proved;
  that the monitor refines the model; or anything of a unit, a master,
  a device's registers, a mapping that changes, or the board.

## 2. The facts that this page rests on

Each fact is a premise of this page, and not evidence for Model 0.3's
result: the build establishes again, in a committed test or proof, each
fact that a statement of the result uses. A source is a file at the
commit `11c681b2` of this line, cited by path, symbol, and line; or a
**measurement** of the characterization, made at that commit in a clean
environment on four CPUs at low priority, with the tools of the model's
tool profile (Rocq 9.3.0, GCC 16.2.1, Clang 22.1.8, Node.js 22.23.1, and
Python 3.14.10). Here and below, a statement is **closed** when the
proof assistant has checked its proof and its assumption report reads
"Closed under the global context": no axiom, and nothing left open.

### 2.1 The plan's fifteen facts, checked

All fifteen hold at `11c681b2`. Two are wider than the plan says (F-12,
F-13).

| # | The plan's fact | Source |
| --- | --- | --- |
| F-1 | Model 0.2's types are the fixed profile's: `frame` has eleven constructors, `gpa` two, `canonical_state` one | `model/proof/Model.v` :44, :58, :326 |
| F-2 | Its validation inspects nothing: `proposal_valid` reads an identity, the record order, and four booleans of the proposal | `Model.v` :294 |
| F-3 | Its obligations: 23 in one record, 24 closed assumption reports with the bundle | `model/proof/Claims.v`; `model/tests/run-proofs.sh` (requires 24) |
| F-4 | The policy layer is general, except where it reads Model 0.2's sealed state: of Policy.v's 13 theorems, 7 are general, one (`policy_seal_requires_conformance`) is over Model 0.2's sealed state, and 5 are the projection's; `policy_access_permission_bridge` is stated over Model.v's `rights` and `access_kind`, which Model 0.3 reuses | `model/proof/Policy.v` :1704 |
| F-5 | The hart binding is general in form; its one literal instance has old block addresses (0x102044000, 0x102054000; today 0x102060000, 0x102064000) | `model/proof/Binding.v` :69-87; `model/proof/ConcreteLayout.v` |
| F-6 | Stage 1 stands on its own objects: its lineage table, one `prepare` step, `te-poc` and `anchor` only, no CSR or fence; ledger row C-05's non-claim | `model/proof/ConcreteClaims.v`; `mvp/docs/claim-ledger.md` |
| F-7 | The mechanism that runs is the accepted `virt/be` validator widened by `mvp/tools/port.py`'s counted rules; `seal_config` runs it at boot; the configuration test has no `io-service`; ledger row C-40's non-claim | `mvp/tools/port.py` :62-63; `mvp/src/mvp-runtime.c` :1218; `mvp/tests/config-test.c`; `mvp/docs/claim-ledger.md` :68 |
| F-8 | The four scenarios: two VS domains each, on harts 1 and 2, VMIDs 1 and 2; 18, 19, 21, and 20 resources; 2, 4, 7, and 6 authorities (`two-guests`, `te-poc`, `anchor`, `io-service`) | the `BE_MVP:00 CONFIG_SEALED` lines on record; **measurement** (the generator's counts) |
| F-9 | The policy layer's instances: Instance 1, `te-poc`, `anchor`, and Model 0.2's projection; `two-guests` has no policy; `io-service`'s policy declares the `device` class | `build/model/policy/Instances.v` (generated); `mvp/scenarios/io-service/policy.te` :26 |
| F-10 | `io-service`'s unit is outside the core profile: its core inventory and proposal hold nothing of it, and the core derivation is made before the monitor adds anything for it | `mvp/src/mvp-runtime.c` `walk_root`; `mvp/src/mvp-gstage.c` :1075-1170 |
| F-11 | No accepted text defines Model 0.3 beyond four statements of what it is to be | `planning/mvp-plan.md` :1279, :1520-1535; `planning/security-model-v1.md` :989; `planning/mvp-m15-plan.md` :502 |
| F-12 | `./be model-check` takes between about 2 and 4 minutes; five runs are on record at `11c681b2` (four at the plan's commit) | `planning/mvp-m15-evidence.md` :105-108, :180, :323-326 |
| F-13 | A policy instance holds more than the sealed core state; `anchor`'s management grant is outside the core proposal, **and so is `io-service`'s** (the same grant) | `mvp/tools/policy-check.py` `core` (:1546); the two `scenario.json` |
| F-14 | Stage 1's readings gate reads stage 1's modules alone, and cites paths under `mvp/src/` only | `model/tests/check-concrete-readings.sh` :9-34 |
| F-15 | The gate names Model 0.2 in its evidence and its wrapper | `model/tests/generate-evidence.sh` :103, :118; `be` :182; `mvp/tools/rc-record.py` :96 |

### 2.2 What the characterization adds

| # | Fact | Source |
| --- | --- | --- |
| **The monitor's validator, as read** | | |
| F-16 | The mechanism is `virt/be/manifest.c` and `virt/be/state.c` with their headers. The port changes `manifest.c` by named, counted rules and leaves `state.c` byte for byte; `make -C mvp port` takes 0.3 s and prints `BE_MVP_PORT: PASS files=32 changed=8 rules=83 substitutions=87` | `mvp/tools/port.py` `CORE_RULES` (:485); **measurement** |
| F-17 | The bounds: configuration version 1; control hart 0; 2 VS domains; 24 resources; 12 authorities; 8 mappings; 3 channels; 3 harts at least; VMIDs below 16384; seventeen check results, `OK` to `INTEGRITY`; IDs, VMIDs, harts, console grants, and rights 32-bit, bases, sizes, and GPAs 64-bit | the ported `include/be/manifest.h` |
| F-18 | The canonical state keeps the proposal's order of channel records, and the FNV identity covers them in that order; frames, VS domains, saved states, and authorities do not depend on the records' order | `virt/be/manifest.c` `canonicalize_channel`, `be_configuration_identity` (the port's :991) |
| F-19 | A VS domain's hart is compared with the control hart and with the other VS domain's hart, not with the inventory's hart count; the scenario generator refuses such a hart at build time | `canonicalize_domains`; `mvp/tools/gen-scenario.py` `check` (:778); ledger row C-40 |
| F-20 | An authority's GPA is checked for alignment and the 64-bit wrap only; `be_mvp_core_gstage` then requires one guest-code window per root and at most 3 pages of 4 KiB | `check_canonical_authorities`; `mvp/src/mvp-core.c` :173 |
| F-21 | Two identities: `be_configuration_identity`, 64-bit FNV-1a over every field of the canonical state in order; and `be_mvp_core_identity`, SHA-256 of the inventory's and proposal's fields in record order, which `CONFIG_SEALED` prints and `policy-check.py`'s `core()` also computes | `virt/be/manifest.c` `identity_byte`, `identity_u64`, `be_configuration_identity` (the port's :973-991); `mvp/src/mvp-core.c` :30; `mvp/src/mvp-core.h` :31-47 |
| F-22 | The accepted `rights_are_valid` refuses write with execute; the port drops that refusal, so write and execute are accepted together only on a guest-code frame | `virt/be/manifest.c` `rights_are_valid`; `mvp/tools/port.py` (rule `rights`) |
| F-23 | The port's rules have names: 33 for `virt/be/manifest.c` (35 substitutions), 20 for `include/be/manifest.h`, none for `virt/be/state.c` | `mvp/tools/port.py` :485-667 |
| F-24 | A VS domain's authorities name distinct frames of no monitor class, of which a sealed state has at most 2*n* + *c* (*n* guest-code, at most *n* private, *c* shared); with 2 VS domains and 3 channels that is 7, below the bound of 8 mappings | `virt/be/manifest.c` `be_derive_enforcement`; **measurement** (closed, of the model) |
| **The generator's sources** | | |
| F-25 | `policy-check.py`'s `core()` computes the core inventory and proposal of the v2 to v4 scenarios (by the number of a scenario file's schema: `two-guests` is v1, `te-poc` v2, `anchor` v3, and `io-service` v4) from the scenario file and the layout header (`read_layout` reads only `#define BE_MVP_X BE_MVP_C(literal)` lines); its file is importable; for `two-guests` (v1) the domain fields are read from the scenario; every scenario's console grant is false | `mvp/tools/policy-check.py` :206, :1521, :1546, :2932 |
| F-26 | `gen-scenario.py`'s `core_agrees` checks at build time that the policy report's memory grants are the proposal's authorities and that each policy memory object is tiled by the inventory's resources | `mvp/tools/gen-scenario.py` :2527 |
| **The layout** | | |
| F-27 | One header and one generated module: `ConcreteLayout.v` is generated from `mvp/src/mvp-layout.h` (153 constants; its source digest `95458506…`), with a drift check | `model/proof/ConcreteLayout.v` :7-15; `model/tests/check-concrete-readings.sh` :103 |
| F-28 | Today's block offsets: stack 0x0 (0x2000), saved state 0x2000 (0x1000), state 0x3000 (0x1000), equal to Binding.v's own; the blocks at 0x102060000 and 0x102064000; the shared pages at 0x118000000; the inventory's hart count is the layout's 8 | `ConcreteLayout.v`; `Binding.v` :69-87 |
| **The policy instances** | | |
| F-29 | `translate` numbers a view's objects by the labeling's objects first (matched by host physical address, HPA, and size, or by channel name), then the configuration's others; its grants are, for each VS domain, the window and each page (`map` and the rights), each channel end (`send` or `receive`), and, for a v3 scenario, each scenario grant (class `domain`). `mvpConfiguration` takes v2 and v3 scenarios only. The module's main is guarded, so importing `translate` runs nothing | `model/tools/gen-policy-fixtures.mjs` :163, :340 |
| F-30 | `te-poc`'s view has 9 objects (2 windows, 1 page, 1 channel, 5 of the monitor); `anchor`'s 12 (2 windows, 3 pages, 2 channels, 5 of the monitor) and one grant of class `domain`: pause and terminate of VS domain 2 by VS domain 1 | `build/model/policy/Instances.v`; **measurement** |
| F-31 | A policy object groups core resources: the accepted image is the monitor's code and data; the pool both roots and both read-rests; the hart region both mailboxes, stacks, saved pages, and blocks; each other object one resource | the scenario files; `policy-check.py` `core`; **measurement** (a tiling of the sealed state) |
| **Stage 1** | | |
| F-32 | Stage 1 assumes one thing of an instance: that its scenario lists its pages in GPA order from `be_mvp_channel_gpa`; `roots_from_instance` and `flow_is_declared_channel` take `cfg_root c d = root_of_instance inst d` for `d < 2`, and `mgmt_grants_from_instance` takes the configuration's management grants equal to the view's | `model/proof/ConcreteBridge.v` :30-40, :458, :537, :601, :732 |
| **The gate** | | |
| F-33 | `proof:` runs the policy fixtures, then `run-proofs.sh`, `run-input-ring.sh`, and `run-concrete.sh`; `run-proofs.sh` greps its escape pattern over every `model/proof/*.v` and requires 24 and 22 closed reports; `run-concrete.sh` requires one closed report for each `Theorem` of stage 1's proof modules | `model/Makefile` :77-80, :160; `model/tests/run-proofs.sh` :23-25, :76, :107; `model/tests/run-concrete.sh` |
| F-34 | The model's evaluator runs `make -C model clean check`, with no network, in the image of `model/Containerfile`, which installs `clang`, `coreutils`, `findutils`, `gcc`, `git`, `make`, `nodejs`, `python3`, and `rocq` | `model/tests/run-rootless.sh` :50-56; `model/Containerfile` |
| F-35 | `rc-record.py` requires the evaluator log's last line to be Model 0.2's evidence line | `mvp/tools/rc-record.py` :96, :286 |
| F-36 | `make -C model proof` takes 112.6 s | **measurement** |
| **The characterization's measurements** | | |
| F-37 | 165 statements, each closed under the global context: 75 `Theorem`, 75 `Lemma`, 15 `Corollary`; no escape in any file; no accepted file edited | **measurement** |
| F-38 | Compile times: the ten proof modules and the generated instances and names, 14.8 s in all (the instances' facts 4.7 s, the policy bridge 3.7 s, the stage-1 bridge 2.1 s, each other module under 1 s); the closure report module 5.6 s; peak memory at most 529 MiB | **measurement** |
| F-39 | The four sealed states' FNV identities, each equal to the C's: `two-guests` `0x432e58b47bbccdc9`, `te-poc` `0x1a898c67f00a81cc`, `anchor` `0x30e0f20288460592`, `io-service` `0x3380e9fb0349105a` | **measurement** (by computation, and the C harness) |
| F-40 | The differential's model side took 111.7 s for 365 cases (513 MiB); the C side's two builds and runs 0.6 s. The input checks of all 365 take 0.26 s and their identities 52.1 s, and `validate` computes the identity twice: so about 95% of the time is the 64-bit FNV identity over `N`. `native_compute` gave 40 identities in 1.4 s against `vm_compute`'s 5.6 s | **measurement** |
| F-41 | The policy bridge's combined identities: `te-poc` `0x20cc9da58367e822`; `anchor` `0x9543d524d8e4b23c`, with the domain-class grant as a further input and without it alike | **measurement** (by computation) |
| F-42 | Lines: the ten proof modules 3,972; the closure report module 167; generated instances 221, names 39, differential cases 736; generators 616; tests and the differential's library 521 | **measurement** (`wc -l`) |
| F-43 | The port's two scripts, run alone into another directory (`bringup/k3-b2/scripts/port.py`, then `mvp/tools/port.py`, then its `--check`), give the MVP build's port byte for byte; from that copy, with the model's own compiler flags (`model/Makefile`'s `WARNINGS`, `-std=gnu11 -O2 -g3`), the differential's C side builds under GCC and under Clang and prints the same 365 lines as with the MVP's host flags | **measurement**, made for this page |

## 3. The twelve decisions

The plan's section 5 asks for twelve decisions. Each is one line here,
and section 4 has each with its reason.

| # | Decision | Section |
| --- | --- | --- |
| 1 | Twelve new modules `Model03*.v` under `model/proof/`; three generated files under `build/model/`; three tools and five tests; the accepted modules imported and not edited; the gate's lines by file | 4.1, 4.9 |
| 2 | Records and lists that mirror the monitor's structures; every number a binary natural (`N`); the bounds as parameters; a typed sealed state, its rights a validated bit mask | 4.2 |
| 3 | The validator's rules, each with the accepted function that it reads and the port rule that rewrites it; a new check that reads the citations; four differences by design | 4.3 |
| 4 | Model 0.2's phases without the switch; the access check and each hart's one entry; the obligations, their classes, and the narrowings; the entry restated | 4.4 |
| 5 | The binding built from a sealed state and the generated layout; H0 and H1 for every sealed state; H2 by computation; `Binding.v`'s offsets checked equal to the generated ones; H3 left to stage 1 | 4.5 |
| 6 | The instances generated at each build, never committed, with their inputs' SHA-256 in the evidence | 4.6 |
| 7 | The bridge to stage 1 and the bridge to the policy layer, for `te-poc` and `anchor`; the management grant a further input, bound by an identity of Model 0.3's own | 4.7 |
| 8 | A differential check of 365 cases against the ported validator, compiled by GCC and by Clang; the seed; what agreement means | 4.8 |
| 9 | One new script in the model's gate; the count of closed assumption reports; new evidence lines; Model 0.2's names and PASS lines unchanged; what the gate newly depends on; its time | 4.9 |
| 10 | The words of the ledger's rows; a lineage table in the evidence record | 4.10 |
| 11 | The plan's soft limits confirmed, with the rule for what counts | 4.11 |
| 12 | What is left to later plans, and what step (4) may build on | 4.12 |

## 4. The decisions, each with its reason

### 4.1 The modules and the files (row 1)

**Twelve new modules under `model/proof/`**, each importing accepted
modules and editing none. Each new file carries the licence and
copyright lines that `model/tests/check-source-policy.sh` requires of
the model's files. The sizes are those of the characterization's
counterpart of each file.

| File | Holds | Imports | Lines |
| --- | --- | --- | ---: |
| `Model03List.v` | List facts: insertion sort, permutations, strict order, counting | the standard library | 273 |
| `Model03Repr.v` | The input's records, the sealed state, the findings, the bounds | `Binding` (its `extent`) | 136 |
| `Model03Validate.v` | The validator: the sorting, the input's checks, the seal and its identity, the sealed state's checks | the two above; `Binding`; `Policy` (its FNV helpers) | 549 |
| `Model03Sound.v` | The validator's obligations | the above | 751 |
| `Model03Derive.v` | The derivation and the access check | the above; `Model` (`rights`, `access_kind`, `rights_allow`) | 508 |
| `Model03Machine.v` | The phases, the operations, the invariant | the above | 798 |
| `Model03Order.v` | Independence of the records' order and of the vocabulary | the above | 186 |
| `Model03Facts.v` | The instances by computation; the binding | the above; the generated instances; `Binding`; `ConcreteLayout` | 196 |
| `Model03Stage1.v` | The bridge to stage 1 | the above; `Policy`; `Instances`; `Concrete`; `ConcreteBridge`; `ConcreteLayout` | 209 |
| `Model03Policy.v` | The bridge to the policy layer, and Model 0.3's combined identity | the above; the generated names; `Policy`; `Instances` | 366 |
| `Model03Claims.v` | The bundle: one record of the obligations, and its theorem, as `Claims.v` has for Model 0.2 | the above | not tried (`Claims.v` has 288) |
| `Model03Assumptions.v` | One `Print Assumptions` for each `Theorem`, `Lemma`, and `Corollary` of the eleven modules above | all of them | 167 |

**Generated at each build, under `build/model/model03/`, and never
committed:** `Model03Instances.v` (the four instances and the bounds),
`Model03Names.v` (the policy bridge's objects), and `Model03Cases.v`
(the differential's cases, as terms).

**Three tools, under `model/tools/`:** `gen-model03-instances.py` (161
lines in the characterization; it imports `mvp/tools/policy-check.py`),
`gen-model03-names.mjs` (66; it imports `translate` from
`gen-policy-fixtures.mjs`), and `gen-model03-cases.py` (389).

**Five tests, under `model/tests/`:** `run-model03.sh`, the gate's one
new script (section 4.9); `model03-harness.c`, the differential's C side
(216); `Model03Oracle.v`, which encodes the model's verdict as the
comparer reads it (65; test support, and no part of the model);
`compare-model03.py` (129); and `check-model03-citations.py` (57).

The modules follow the model's parts, one family of statements each, so
that a reader finds an obligation by its module, and so that a change to
one family recompiles little. No name collides with an accepted
module's: every accepted module is compiled into the empty logical
path, which is why each new name begins `Model03`.

### 4.2 The representation (row 2)

**The input mirrors what the monitor's boot copies.** An inventory is a
record of the profile's words (version, architecture, profile, the
control hart, the hart count) and a list of resources, each an
identifier, a base, a size, and a kind. A proposal is a record of four
lists (the VS domains' requests, the resources' requests, the
authorities' requests, and the channels' requests), its source
vocabulary, and the three "published" words that a proposal must leave
zero. Each record has the fields of the ported `include/be/manifest.h`
(F-17), in its order; each count is a list's length.

**Every number is a binary natural**, Rocq's `N`: an address such as
`0x102000000` then costs a few operations when a term is computed; the
type is unsigned, as the C's is; and it is the type of `Binding.v`, of
the generated layout, and of stage 1. The alternatives were tried or
weighed: unary naturals are too slow for these addresses, and signed
integers gain nothing.

**The bounds are parameters** (the plan's Q3): a record `bounds` holds
the version words, the control hart, the least hart count, the number
of VS domains, the most resources, authorities, mappings, and channels,
the VMID limit, the page size, and the word's width. The instances'
generator emits it from the ported header. No theorem that is said to
hold for every accepted input fixes one of them, but for the room that
the derivation needs (section 4.4).

**The sealed state is typed.** A frame's class and its owner are
constructors (`OMonitor`, `ODomain d`, `ONone`), not codes; its extent
is `Binding.v`'s `extent`. Rights stay the validated bit mask of the
input, read through one decoding function, so that the identity, the
sort order, and the comparison with the C read the same number; a bridge
statement (`rights_allow_bridge`) takes a mask to Model 0.2's `rights`
record, and the access check is stated over that. The sealed state
carries its identity: FNV-1a, 64 bits wide, over its fields in the order
of the accepted `be_configuration_identity` (F-21). A refusal carries a
list of findings, each named by the result code that the same defect
gives in the C.

### 4.3 The validator (row 3)

The validator is the model's own, written from the rules that it must
state and then read, rule by rule, against the monitor's (the plan's
rule 4). It sorts each list of the input by its key (resources, resource
requests, VS domain requests, and channel requests by ID; authority
requests by VS domain, GPA, and frame), checks the sorted input, builds
the sealed state from it with its identity, and checks the sealed state.
A refusal carries every finding; an acceptance carries the sealed state.
Each rule below reads an accepted function of `virt/be/manifest.c`, and
the port rule that `mvp/tools/port.py` applies to it where one does; the
C's result code is the finding's name.

**Citations.** Each definition that models a rule carries one or two
comments, which the new check `check-model03-citations.py` reads:
`(* reads: <path>:<function> *)` names a function of a source file of
this repository, for a rule of the validator a function of the accepted
`virt/be/manifest.c`, and the check requires that name in the file at
that path; `(* port: mvp/tools/port.py:virt/be/manifest.c:<rule> *)`
names a rule of `CORE_RULES`, and the check requires that the port has
that rule for that file, and that the text which the rule replaces lies
in a function that the same definition's `reads` comments name. The
check finds that function by applying the port's rules in the port's
own order. It also requires each of the port's 33 rules for that file
to be cited by some definition, or to be one of six that it lists with
their reasons (below the tables). A citation names an accepted
function, never a helper that only the port defines: the check reads
the accepted file, not the port, so such a citation fails.

In the characterization the check was weaker: it required only that a
cited rule exist. It caught three citations of helpers, and passed on
33 `reads` and 24 `port` citations, some of which named a rule beside a
function that the rule does not rewrite. The two tables below were made
again from the port's own application of its rules, function by
function, as the build's check does at each run.

Notation: *n* is the profile's number of VS domains, *c* its bound on
channels.

#### On the input, after sorting

| # | Rule | Finding | Reads | Port rule |
| --- | --- | --- | --- | --- |
| 1 | The inventory's version, architecture, profile, and control hart are the profile's, and its hart count is at least the profile's minimum | `UNSUPPORTED` | `be_check_inventory` | `profile`, `inventory-harts` |
| 2 | The inventory holds from one resource to the profile's bound | `INCOMPLETE` | `be_check_inventory` | `inventory-harts` |
| 3 | Each resource has a nonzero ID and size, a page-aligned base and size, no wrap past 2^64, and a kind from 1 to 7 | `UNSUPPORTED` | `be_check_inventory`, `resource_extent_is_valid` | |
| 4 | Resource IDs are strictly increasing | `DUPLICATE_RESOURCE` | `be_check_inventory` | |
| 5 | Resource extents are pairwise disjoint | `OVERLAPPING_RESOURCE` | `be_check_inventory` | |
| 6 | At least one monitor-code and one monitor-data resource; exactly *n* root tables, trusted stacks, saved states, and guest-code resources; at most *c* + *n* assignable resources | `INCOMPLETE` | `be_check_inventory` | `monitor-extents`, `assignable` |
| 7 | The proposal's ID is nonzero, and its vocabulary is A or B | `UNSUPPORTED` | `be_canonicalize` | |
| 8 | *n* VS domain requests; one resource request for each resource; from one authority to the profile's bound; at most *c* channels | `INCOMPLETE` | `be_canonicalize` | `counts` |
| 9 | The published roots, mappings, and active binding are zero | `DIRECT_AUTHORITY` | `be_canonicalize` | |
| 10 | Resource request IDs are strictly increasing | `DUPLICATE_RESOURCE` | `canonicalize_frames` | |
| 11 | Each resource request names an inventory resource, with its base and size | `INVENTORY_CLOSURE` | `canonicalize_frames` | |
| 12 | A request's class: a resource of a fixed kind keeps its kind and has no owner (else `EXCLUDED_MAPPING`); an assignable resource requested private has a valid VS domain as owner (else `PRIVATE_OWNER`), and requested shared has no owner (else `UNDECLARED_SHARED`); a guest-code resource has a valid VS domain as owner (else `PRIVATE_OWNER`); any other class is `EXCLUDED_MAPPING` | as stated | `canonicalize_frames`, `fixed_frame_class` | |
| 13 | Every inventory resource has a request | `INVENTORY_CLOSURE` | `canonicalize_frames` | |
| 14 | Each VS domain ID is from 1 to *n* | `UNSUPPORTED` | `canonicalize_domains`, `domain_is_valid` | |
| 15 | VS domain request IDs are strictly increasing | `BINDING` | `canonicalize_domains` | |
| 16 | Each VS domain request: nonzero vCPU, root ID, root resource, VMID, stack resource, saved-state ID, and saved-state resource; a VMID below the profile's limit; a hart that is not the control hart; a console grant of 0 or 1; root, stack, and saved-state resources of the kinds root table, trusted stack, and saved state | `BINDING` | `canonicalize_domains` | `domain-binding`, `request-console` |
| 17 | Any two VS domains differ in vCPU, VMID, hart, root ID, root resource, stack resource, saved-state ID, and saved-state resource | `BINDING` | `canonicalize_domains` | `domains-distinct` |
| 18 | Every authority request names a requested resource | `INVENTORY_CLOSURE` | `canonicalize_authorities` | `authorities` |
| 19 | Every channel request names a requested resource | `UNDECLARED_SHARED` | `canonicalize_channel` | `channels` |

#### On the sealed state

| # | Rule | Finding | Reads | Port rule |
| --- | --- | --- | --- | --- |
| 20 | Rule 1, of the sealed state | `UNSUPPORTED` | `be_check_canonical` | `profile`, `canonical-counts` |
| 21 | *n* VS domains; from one frame to the profile's bound; from one authority to its bound; at most *c* channels | `INCOMPLETE` | `be_check_canonical` | `canonical-counts`, `canonical-channels` |
| 22 | Each frame has a nonzero ID and size, a page-aligned base and size, and no wrap (else `UNSUPPORTED`); a private or a guest-code frame is owned by one valid VS domain, and a frame of one of the five monitor classes by the monitor (else `PRIVATE_OWNER`); a shared frame has no owner (else `UNDECLARED_SHARED`) | as stated | `check_canonical_frames` | |
| 23 | Frame IDs are strictly increasing | `DUPLICATE_RESOURCE` | `check_canonical_frames` | |
| 24 | Frames are pairwise disjoint | `OVERLAPPING_RESOURCE` | `check_canonical_frames` | |
| 25 | At least one monitor-code and one monitor-data frame; exactly *n* root-table, trusted-stack, saved-state, and guest-code frames; at most *n* private frames; as many shared frames as channels | `INCOMPLETE` | `check_canonical_frames` | `monitor-extents`, `assignable-frames` |
| 26 | The VS domains' IDs are 1 to *n*, in order | `BINDING` | `check_canonical_domains` | |
| 27 | Rule 16, of each sealed VS domain, its root, stack, and saved state named by frame and class | `BINDING` | `check_canonical_domains` | `canonical-binding`, `canonical-console` |
| 28 | Rule 17, of the sealed VS domains | `BINDING` | `check_canonical_domains` | `canonical-distinct` |
| 29 | Each channel: a nonzero ID; source and target valid and different; the source's rights read and write, the target's read | `CHANNEL_RIGHTS` | `canonicalize_channel`, `check_canonical_channel` | `channels`, `check-channels` |
| 30 | Each channel's frame is shared; channel IDs are strictly increasing; no two channels name one frame | `UNDECLARED_SHARED` | `canonicalize_channel`, `check_canonical_channel` | `channels`, `check-channels` |
| 31 | Authorities are strictly increasing by (VS domain, GPA, frame) | `UNDECLARED_MAPPING` | `check_canonical_authorities` | `check-authorities` |
| 32 | Each authority names a sealed frame | `UNDECLARED_MAPPING` | `check_canonical_authorities` | `check-authorities` |
| 33 | Each authority: a valid VS domain; a page-aligned GPA; no wrap of the GPA plus the frame's size; rights that are valid (nonzero, at most 7, write only with read) | `UNSUPPORTED` | `canonicalize_authorities`, `check_canonical_authorities`, `rights_are_valid` | `rights`, `authorities`, `check-authorities` |
| 34 | On a private frame: the VS domain owns it (else `PRIVATE_OWNER`), and no execute (else `EXCESS_RIGHTS`) | as stated | `canonicalize_authorities`, `check_canonical_authorities` | `authorities`, `check-authorities` |
| 35 | On a guest-code frame: the VS domain owns it (else `PRIVATE_OWNER`), and the rights include read and execute (else `EXCESS_RIGHTS`) | as stated | `canonicalize_authorities`, `check_canonical_authorities` | `authorities`, `check-authorities` |
| 36 | On a shared frame: a channel holds the frame (else `UNDECLARED_SHARED`); the VS domain is the channel's source, with the source's rights, or its target, with the target's (else `CHANNEL_RIGHTS`); an authority of neither end is `UNDECLARED_SHARED` | as stated | `canonicalize_authorities`, `check_canonical_authorities` | `authorities`, `check-authorities` |
| 37 | No authority on a frame of a monitor class | `EXCLUDED_MAPPING` | `canonicalize_authorities`, `check_canonical_authorities` | `authorities`, `check-authorities` |
| 38 | No two authorities of one VS domain name one frame, or overlapping GPA ranges | `UNDECLARED_MAPPING` | `canonicalize_authorities`, `check_canonical_authorities` | `authorities`, `check-authorities` |
| 39 | Each VS domain has exactly one guest-code authority, and there are two shared authorities for each channel | `INCOMPLETE` | `check_canonical_authorities` | `check-authorities` |
| 40 | The sealed identity is nonzero and equals the identity computed again | `INTEGRITY` | `be_check_canonical`, `be_configuration_identity` | `identity-harts`, `identity-hart`, `identity-console` |

**The port's helpers.** The checks of rules 19, 29, and 30 are made by
`channel_result`, and those of rules 33 to 38 by `authority_result` and
`authorities_collide`: helpers that the port's rules `channels` and
`authorities` define, and that the C calls both when it builds the
sealed state and when it checks it. So those rows name both accepted
functions and both rules.

**What has no row.** Three kinds of check of the C's have no rule of
their own here, by the model's representation: the null-pointer checks
(`BE_CHECK_NULL`), since the model's inputs are values; the count of
saved states and each saved state's agreement with its VS domain
(`be_check_canonical`, `check_canonical_domains`), since a sealed VS
domain holds its saved state's ID and frame itself; and the check of
the derived enforcement state (`be_check_enforcement`), whose
properties are theorems of the model's derivation (section 4.4). A
class or an owner mask outside the C's range has no counterpart
either: the model's classes and owners are constructors.

**The port's other rules.** The construction of the sealed state reads
`be_canonicalize` and `canonicalize_domains` (the port's
`canonical-harts`, `domain-hart`, and `domain-console`, which copy the
hart count, each VS domain's hart, and its console grant), and the
derivation reads `be_derive_enforcement` (`derive-hart`,
`derive-console`). Six rules are cited by no definition, and the check
lists them: `note` and `profile-name`, which change no check;
`find-channel`, which adds the helper that `authority_result` calls;
and `root-hart`, `root-console`, and `mappings`, which are of
`be_check_enforcement`.

**Rule 22's findings are the C's.** The characterization's validator
gave `PRIVATE_OWNER` for each of the rule's three parts. No compared
case could tell the difference, since an input rule refuses such a
frame first; the build's validator gives the C's three.

The identity is the C's `be_configuration_identity`: 64-bit FNV-1a over
every field of the sealed state, in its order, each field as eight
little-endian bytes, with Policy.v's FNV helpers. An owner enters it as
the C's owner mask (`owner_mask_for`: the monitor 1, VS domain *d*
2^*d*, none 0). `INTEGRITY` cannot follow from an input: the identity is
computed, not read.

#### The differences by design

Each difference below is named here so that the differential's
comparison can tell it from a disagreement (M17-R10; the plan's stop 4).
None changes which inputs are accepted, on the cases compared.

1. **The channels are sorted by ID.** The C's canonical state keeps the
   proposal's channel order, and its identity covers the channels in
   that order; Model 0.3's normal form sorts them. In the
   characterization's run of the differential, three of the 30 inputs
   that both sides accept differed by it, and by nothing else: `anchor`
   and `io-service` with their two channel records swapped, and one
   `anchor` input with a channel's ID raised above the other's. In each,
   the frames, VS domains, authorities, and derived mappings were equal;
   the channel order and the identity were not. On a swapped input the
   model seals the unswapped instance's state and identity (independence
   of the records' order, section 4.4).
2. **Every finding.** A refusal carries every finding; the C returns at
   its first. In that run the C's code was among the model's
   findings in all 335 refused cases, and was the model's first finding
   in 334; in the other, a resource request's ID made a duplicate, the
   C reports `INVENTORY_CLOSURE` and the model lists
   `DUPLICATE_RESOURCE` first, then `INVENTORY_CLOSURE`.
3. **Strict order after sorting** stands for the C's pairwise checks for
   duplicates: a list sorted by its key is strictly increasing exactly
   when no two records share a key. That run's duplicate
   defects were refused by both, with the C's code among the model's
   findings.
4. **Any number of VS domains, an owner as a constructor.** The model
   takes *n* VS domains with IDs 1 to *n*, where the C has two named
   ones, `MANAGEMENT` and `PROTECTED`; an owner is the monitor, a VS
   domain, or none, where the C has a bit mask. The identity folds the
   C's mask, so the two agree where *n* is 2. The differential runs with
   *n* = 2 alone, the MVP's bound: it shows nothing for a larger *n*.

#### A VS domain's hart

Model 0.3's validator does not check a VS domain's hart against the
inventory's hart count, **as the C does not**: `canonicalize_domains`
compares a VS domain's hart with the control hart and with the other VS
domain's, and nothing more. The bound is enforced elsewhere: at build
time, `mvp/tools/gen-scenario.py`'s `check()` refuses a VS domain hart
that is not below the platform's hart count; at run time, the claim
ledger's row C-40 records that the firmware's probe (`BE_MVP:02`)
enforces it. In the characterization's run, an input with a VS domain on
a hart beyond the hart count was accepted by both sides for each of the
four scenarios. So this is not a difference.

The stricter rule (a VS domain's hart below the hart count, else
`BINDING`) is the alternative of Q1 (section 8). Taken, it would be a
fifth difference by design: the model would refuse inputs that the C
accepts, and the differential's comparison would have to name it. The
default keeps the two validators' accepted sets equal on every case
compared, so that any difference of accept and refuse is a finding.

### 4.4 The states, the operations, and the obligations (row 4)

#### The phases and the operations

Model 0.3 has the phases of the accepted runtime (`virt/be/state.c`),
which are Model 0.2's but for a switch under way: empty, inventory
copied, proposal copied, validation passed, sealed, derived, and failed.
Its operations are those of the phases (copy the inventory, copy the
proposal, validate, seal, derive), and, after the derivation, the
operations of each hart:

- **write the root:** the hart writes a G-stage root, a root frame and a
  VMID, what `hgatp` holds;
- **fence:** the hart invalidates its translations;
- **enter:** the hart reads back the root that it wrote, and enters its
  VS domain only if that root is the root of the VS domain bound to the
  hart and a fence followed the last write; otherwise the machine fails;
- **access:** a hart that has entered makes an access of a kind (read,
  write, execute) at a GPA; the access check answers from the hart's
  translation cache, whose first content is arbitrary, or refuses.

So after sealing there are two operations, as the plan has them: each
hart's one entry into its VS domain (its write, fence, and read-back),
and the access check. There is no switch between VS domains on a hart,
and no operation changes a mapping after sealing. A failure is
terminal: every operation of a failed machine leaves it as it is.

**The entry is restated, not left as a gap.** Each hart's one entry has
the counterparts of Model 0.2's activation, binding, and freshness
obligations: an entered hart runs the root, VMID, and saved state of
the VS domain bound to it, and no access succeeds before an entry that a
fence preceded (I7 as Revision 1's R1.2 reads it, for each hart's single
entry).

#### The obligations

"General" means a statement about the abstract model for every input
that the validator accepts (or refuses, where so stated), for every
sealed state that passes the sealed state's checks, or for every
reachable state of the machine, whatever the bounds, with no case
analysis over a scenario's objects (the plan's rule 3). "By
computation" means a fact of one instance. The names are the
characterization's, and the build keeps them unless the result's
lineage table says otherwise.

| Obligation | Statement | Holds | Restates |
| --- | --- | --- | --- |
| **Validation** | | | |
| An accepted input's sealed state passes every check of the sealed state, and its input has no finding | `validate_accepted_sealed_ok`, `validate_accepted_raw` | general | (the validator's form) |
| A refused input has at least one finding | `validate_refused_nonempty` | general | (the validator's form) |
| An accepted proposal publishes no root, mapping, or active binding | `validate_published_zero` | general | 3; I8 |
| Every sealed authority is one of the proposal's authority requests | `validate_authorities_from_proposal` | general | 3; I8 |
| Every sealed frame is an inventory resource, with its base and size, and every resource is a frame | `validate_inventory_closure` | general | 1 |
| The monitor's resources are sealed as frames of the monitor's classes, owned by the monitor | `validate_monitor_resources` | general | 2, 10; I1, I2 |
| A refused input publishes nothing | `refused_publishes_nothing` | general | 6; I6 |
| **The sealed state** | | | |
| Frames are pairwise disjoint, and their IDs unique | `sealed_frames_disjoint`, `sealed_frame_ids_unique`, `sealed_frame_of_id` | general | 9 |
| No authority names a frame of a monitor class | `sealed_monitor_exclusion` | general | 10; I1, I2 |
| Every authority's VS domain and rights are valid | `sealed_authority_rights` | general | 12; I3, I4 |
| Each frame's owner agrees with its class | `sealed_frame_owner` | general | 2 |
| A private frame is mapped only by its one owner, never with execute | `sealed_private_owner`, `sealed_private_single_owner`, `sealed_private_rights` | general | 8; I1 |
| A shared frame belongs to exactly one channel, is mapped only by its two ends with their rights, and is written by its source alone | `sealed_shared_channel`, `sealed_shared_write_by_source`, `sealed_channel_frames_unique`, `sealed_shared_frame_channel` | general | 14; I3 |
| A VS domain's authorities name distinct frames and disjoint GPA ranges | `sealed_authorities_disjoint` | general | (the validator's rule 38) |
| The VS domains' IDs are 1 to *n*; each binding meets every condition of the validator's rule 27, and differs from every other in each of the eight parts of rule 28 | `sealed_domain_ids`, `sealed_domain_binding`, `sealed_domains_differ` | general | 2, 19 |
| Each VS domain has exactly one guest-code authority | `sealed_one_guest_code` | general | (M17-R3: the bindings complete) |
| **The derivation and the access check** | | | |
| The derivation exists for every sealed state, when 2*n* + *c* is at most the bound on mappings | `derive_total` | general, under that bound | (narrowing 4) |
| Each derived root is its VS domain's binding, and its mappings are exactly the VS domain's authorities, with their rights | `derived_root_binding`, `derived_root_fields`, `derived_mappings_iff` | general | 11, 12; I3, I4 |
| An access succeeds exactly when a mapping of the hart's VS domain holds the GPA and allows the kind; the host address is the frame's base plus the offset; otherwise it is refused | `access_sound`, `access_complete`, `access_iff`, `access_refused` | general | 13; I1 |
| No access reaches a frame of a monitor class | `access_never_monitor` | general | 10; I1, I2 |
| An access to a private frame is by its owner | `access_own_private` | general | 8; I1 |
| An access to a shared frame is by one of its channel's ends; a write, by its source; a frame that two VS domains reach is a shared frame | `access_shared_end`, `access_write_shared_by_source`, `cross_domain_only_shared` | general | 14; I3 |
| **The machine** | | | |
| Every reachable state keeps one invariant (phases, sealed state, derivation, harts) | `reachable_inv` | general | (the invariant) |
| A sealed state is the validator's acceptance of the copied inputs | `sealing_requires_validation` | general | 4; I6 |
| A derivation is the derivation of the sealed state | `derivation_requires_sealing` | general | 5; I6 |
| A failed validation fails the machine, and nothing is sealed or derived after it, whatever operations follow | `failed_validation_no_publication` | general | 6; I6 |
| A failed machine stays failed; a refused access changes nothing, whether or not its hart has entered; a refused entry fails the machine, and so does an entry in any phase but the derived one | `failed_terminal`, `refused_access_unchanged`, `refused_entry_fails` | general | 23 (narrowing 1); I6 |
| The sealed state and the derivation never change once made | `sealed_immutable`, `derivation_immutable` | general | 22 (narrowing 2); I8 |
| No access before an entry; an entry after a write without a fence fails | `no_access_before_entry`, `pre_fence_entry_denied` | general | 20; I7 |
| An entered hart runs its own VS domain's root, VMID, and saved state; one hart is bound to one VS domain | `entry_binding`, `entry_binding_unique` | general | 7, 18 |
| An access that succeeds is through the root of the hart's VS domain, entered after a fence | `entry_freshness` | general | 21; I7 |
| Two entered harts have different saved states | `entered_saved_separate` | general | 19 (narrowing 5); I5 |
| **Independence of the records' order** | | | |
| Every permutation of an accepted input's records is accepted with the same sealed state, identity, and derivation; a refused input has no accepted permutation | `validate_order_independent`, `order_independent_identity_derivation`, `order_independent_refusal` | general | 15, 16 (narrowing 3) |
| A proposal seals alike in vocabulary A and B | `validate_vocabulary_independent` | general | 17 |
| **The binding** | | | |
| H0 and H1 hold of the binding built from every sealed state | `binding_of_h0`, `binding_of_h1` | general | (Binding.v) |
| H2 of each scenario's binding | `h2_two_guests`, `h2_te_poc`, `h2_anchor`, `h2_io_service` | by computation | (Binding.v) |
| **The instances** | | | |
| Each scenario's core inventory and proposal are accepted | `accepted_two_guests`, `accepted_te_poc`, `accepted_anchor`, `accepted_io_service` | by computation | (M17-R7) |

The numbers in the last column are the rows of the lineage table below;
I1 to I9 are the security model's mechanism invariants (Part 1), each
named where the security model's table names the Model 0.2 theorem
that the row restates. I9 (untrusted inputs) is restated by no
statement: the validator's rules are its counterpart for the inputs of
the configuration.

Two statements were narrower in the characterization than their row
here, and the build states the row. `sealed_domain_binding` named a
binding's hart, its VMID, and the classes of its three frames, and not
its vCPU, its root ID, its saved state's ID, or its console grant;
`sealed_domains_differ` named seven of the eight parts in which two
bindings differ, and not the root ID. The validator checks each
(rules 27 and 28), so each follows as the others do.
`refused_entry_fails` was stated for the derived phase; in any other
phase the machine's step fails an entry by its default.

#### The narrowings, for the sign-off

M17-R5 leaves each narrowing to the sign-off of this page (section 7).
The first three are those that the plan names; the fifth is the
counterpart that the plan gives for the saved state; the fourth was
found in the characterization.

1. **No refused switch, and no access that fails the machine.** Model
   0.2's fail-closed behaviour has four parts. A refused access on a
   valid running context changes nothing: restated. A refused entry
   fails the machine: restated. A refused switch fails the machine:
   Model 0.3 has no switch, so this part has no counterpart. And an
   access in a state whose running context is not valid fails the
   machine: this part has no counterpart either. Model 0.2 has one
   hart, and its running context is valid in its active phase alone,
   so an access in any other phase is an event that should not occur.
   Model 0.3 has several harts, which enter in their own time: that
   one hart has entered and another has not is an ordinary state. An
   access by a hart that has not entered, or before the derivation, is
   refused by the access check (`no_access_before_entry`), and the
   state is unchanged. So an access never fails Model 0.3's machine:
   it succeeds or is refused.
2. **Immutability over fewer operations.** The sealed state and the
   derivation are immutable over every operation of Model 0.3, which
   has no switch.
3. **Source independence as the records' order.** Model 0.2 states that
   any two accepted proposals seal and derive alike, which holds there
   because it has one configuration. Model 0.3 states it of inputs that
   differ in their records' order, or in their vocabulary alone.
4. **The derivation's room.** The derivation is total when 2*n* + *c* is
   at most the bound on mappings (7 and 8 for the MVP's profile). A
   profile whose bounds break it could have a sealed state with no
   derivation; the derivation's check then refuses it, as the C's does.
5. **The saved state.** Model 0.3 states that each VS domain's saved
   state is its own, and that two entered harts hold different ones.
   That each hart alone writes its saved frame stays stage 1's.

#### Lineage: Model 0.2's 24 theorems

Classes: **general** (for every accepted input or every reachable
state); **narrowed** (with the narrowing named above); **to be made**
(in the build, not tried in the characterization).

| # | Model 0.2 theorem | Model 0.3's counterpart | Class |
| --- | --- | --- | --- |
| 1 | `validation_success_inventory_closure` | `validate_inventory_closure` | general |
| 2 | `validation_success_complete_ownership_binding` | `sealed_frame_owner`, `validate_monitor_resources`, `validate_inventory_closure`, `sealed_domain_ids`, `sealed_domain_binding`, `sealed_domains_differ` | general |
| 3 | `accepted_proposal_has_no_direct_authority` | `validate_published_zero`, `validate_authorities_from_proposal` | general |
| 4 | `sealing_requires_validation` | `sealing_requires_validation` | general, every reachable state |
| 5 | `root_derivation_requires_sealing` | `derivation_requires_sealing` | general |
| 6 | `failed_validation_no_publication` | `refused_publishes_nothing`, `failed_validation_no_publication` | general, after any later operations |
| 7 | `activation_completeness` | `entry_binding` | general, for each hart's entry |
| 8 | `unique_private_ownership` | `sealed_private_owner`, `sealed_private_single_owner`, `access_own_private` | general |
| 9 | `canonical_resource_non_overlap` | `sealed_frames_disjoint` | general, over the whole list of frames |
| 10 | `monitor_exclusion` | `sealed_monitor_exclusion`, `validate_monitor_resources`, `access_never_monitor` | general |
| 11 | `derived_root_soundness` | `derived_root_binding`, `derived_mappings_iff` | general |
| 12 | `derived_rights_bounded` | `derived_mappings_iff` (the rights equal), `sealed_private_rights`, `sealed_authority_rights` | general |
| 13 | `mapping_soundness` | `access_sound`, `access_iff`, with `access_complete` and `access_refused` (nothing else is reached) | general |
| 14 | `directional_channel_confinement` | `sealed_shared_channel`, `sealed_shared_write_by_source`, `access_shared_end`, `access_write_shared_by_source`, `cross_domain_only_shared` | general |
| 15 | `proposal_source_independence` | `validate_order_independent`, `order_independent_identity_derivation` | narrowed (3) |
| 16 | `source_independent_enforcement_behavior` | `order_independent_identity_derivation`, the access check being a function of the sealed state and the derivation | narrowed (3) |
| 17 | `maintained_proposals_canonicalize_equally` | `validate_vocabulary_independent` | general: any proposal, in vocabulary A or B |
| 18 | `root_domain_binding` | `entry_binding`, `entry_binding_unique`, `derived_root_binding` | general, for each hart's one entry |
| 19 | `saved_state_separation` | `sealed_domains_differ`, `entered_saved_separate` | narrowed (5) |
| 20 | `pre_fence_target_entry_denied` | `pre_fence_entry_denied`, `no_access_before_entry` | general, for the entry |
| 21 | `switch_freshness` | `entry_freshness` | general, for each hart's one entry (I7 as R1.2 reads it) |
| 22 | `canonical_state_immutable_after_sealing` | `sealed_immutable`, `derivation_immutable` | narrowed (2) |
| 23 | `terminal_fail_closed_behavior` | `failed_terminal`, `refused_access_unchanged`, `refused_entry_fails`; its parts on a refused switch and on an access without a valid running context have no counterpart | narrowed (1) |
| 24 | `architecture_model_0_2_claims` (the bundle) | a bundle record in `Model03Claims.v` | to be made |

Of Model 0.2's 23 obligations, eighteen are restated in general and five
are narrowed as named; the bundle is made in the build. In the
characterization every statement of the two tables was closed, with a
closed assumption report (165 statements in all, lemmas among them).
That is a measurement of scratch: the result's evidence is the build's.

### 4.5 The binding (row 5)

`binding_of s` builds `Binding.v`'s `binding_instance` from a sealed
state and the generated layout (`ConcreteLayout.v`), with no literal of
its own (M17-R6):

- the control hart is the sealed state's; the harts are the control
  hart and each VS domain's hart; the VS domains' indices are 0 to
  *n* − 1, each the VS domain's ID less one, as Binding.v numbers them;
- each VS domain's block is the base of its sealed trusted-stack frame
  less the layout's block stack offset (`be_mvp_block_stack_offset`);
- each VS domain's window is the extent of its sealed guest-code frame;
- `bi_pages` is the layout's extent of the shared pages
  (`be_mvp_shared_pages_hpa`, `be_mvp_shared_pages_bytes`);
- the core is the layout's monitor extent (`be_mvp_monitor_hpa`,
  `be_mvp_core_bytes`), and the MVP region the layout's
  (`be_mvp_region_hpa`, `be_mvp_region_bytes`).

`Binding.v` states four obligations of a binding. H0: no VS domain's
hart is the control hart. H1: each hart runs at most one VS domain, and
each VS domain runs on exactly one hart. H2: each hart's private
objects lie in extents that are disjoint from every other hart's
private objects, from every VS domain's memory, and from all that a VS
domain's root can map. H3: each word has a single writer, before the
barrier and after it.

H0 and H1 hold of the binding of every sealed state that passes the
sealed state's checks (`binding_of_h0`, `binding_of_h1`): general
statements. H2 holds of each scenario's binding by computation
(`h2_two_guests`, `h2_te_poc`, `h2_anchor`, `h2_io_service`), through
Binding.v's `h2_check_sound`. H3, the single writer, stays stage 1's.

This is the first of the two ways that the plan's row 5 allows:
`Binding.v`'s own block offsets and sizes (stack, saved state, state),
which were copied by hand, are checked equal to the generated layout's.
`binding_offsets_generated` is closed by conversion, so a change of the
layout that moved them would make the module fail to compile.
Binding.v's own literal instance is not today's: its first block is not
the one that `anchor`'s sealed state gives
(`binding_literal_stale_anchor`). Model 0.3 uses the binding built from
the sealed state, and Binding.v stays as accepted.

### 4.6 The instances (row 6)

The four scenarios' core inventories and proposals are instances,
generated at each build by `model/tools/gen-model03-instances.py` into
`build/model/model03/Model03Instances.v`, never committed. The generator
computes no rule of its own. Its inputs:

- each scenario's `scenario.json`;
- `mvp/tools/policy-check.py`, imported unedited: its `read_layout`,
  `manifest`, `core_inputs`, and `core`, the functions with which the
  MVP's own scenario generator computes the core inventory and
  proposal of the v2 to v4 scenarios; for `two-guests`, a v1 scenario,
  the generator reads the VS domains' fields from the scenario itself;
- `mvp/src/mvp-layout.h`, through `read_layout`;
- the ported `include/be/manifest.h`, in the gate's own copy of the
  port (section 4.9), for the bounds, the kinds, and the vocabulary's
  value.

They are generated at each build, and not committed with a drift check,
because the generator takes 0.03 s and a committed copy would be one
more file that can fall behind its source (Q4 of section 8 has the
alternative).

The evidence records each input by SHA-256, and the gate's search for
an escape reads the generated file. Each instance is accepted by
computation (`accepted_two_guests`, `accepted_te_poc`,
`accepted_anchor`, `accepted_io_service`), and its derivation exists by
`derive_total` and the profile's bounds (`bounds_room_mvp`, by
computation). In the characterization, each generated input's SHA-256
core identity equalled the one that `CONFIG_SEALED` printed in the
captures made at this layout (`two-guests` and `io-service`; there is no
capture of `te-poc` or `anchor` at this layout); and each sealed state's
FNV identity equalled the C's (the differential).

**What a reader must trust:** that `core()` computes the inputs that the
monitor seals (the MVP's own generator uses it, and the SHA-256 core
identity that the generator computes from its records equals the
captures' where there are captures); that the records reach the Rocq
terms field for field (the model and the C harness each compute the FNV
identity from their own transcription of the same records, and the two
are equal for the four scenarios, which checks the transcriptions
against each other, not against the scenario files); and Rocq's
`vm_compute`, as every proof by computation does.

### 4.7 The two bridges (row 7)

#### The bridge to stage 1 (M17-R9)

`walked_of` reads `be_mvp_core_gstage` and `add_page`
(`mvp/src/mvp-core.c`): the mapping of a VS domain's guest-code frame
is its window (the mapping's GPA, the frame's size), and every other
mapping is a leaf at its GPA, of its frame's size, with stage 1's leaf
bits (`pte_of`'s form: valid, then read, write, and execute as the
rights give them). The mappings come in the authorities' canonical
order, which is GPA order within a VS domain. `walked_root b s d` is the
walked root of the derivation's `d`-th root.

- **In general:** every leaf of a walked root is one of the VS domain's
  authorities, not on a guest-code frame, at its GPA and of its frame's
  size, its W and R bits the authority's write and read rights
  (`walked_leaf_authority`, with `pte_rights_bits`).
- **By computation:** for `d < 2`, the walked root of `te-poc`'s and
  `anchor`'s derivation equals stage 1's `root_of_instance instance2 d`
  and `root_of_instance instance3 d` (`walked_te_poc`,
  `walked_anchor`). Stage 1 computes a leaf's GPA from the object's
  number; Model 0.3 takes it from the scenario's authority. Their
  equality checks, for these two scenarios, the one thing that stage 1
  assumes of an instance: that its pages are in GPA order from
  `be_mvp_channel_gpa`.
- **The composition:** a stage-1 configuration whose two roots are
  those of the Model 0.3 derivation meets the hypothesis of
  `roots_from_instance` and `flow_is_declared_channel`
  (`model03_meets_stage1`), so their conclusions hold of it
  (`model03_roots_from_instance`, `model03_flow_is_declared_channel`).
  Stage 1's modules are not edited: the corollaries apply its theorems
  as they are.

**What it does not carry.** `mgmt_grants_from_instance`: a
configuration's management grants are not in the core derivation, since
the management grant is outside the core proposal. `two-guests` and
`io-service`: stage 1 has no instance of either.

#### The bridge to the policy layer (M17-R8)

The view's inputs:

- **the objects:** each policy object of `te-poc` and `anchor`, numbered
  by the model's own `translate` (imported unedited from
  `model/tools/gen-policy-fixtures.mjs`), with its class, and, for a
  memory object, its extent (from the scenario: the window, object,
  page, or labeling entry of that name), or, for a channel object, its
  storage object; generated at each build by
  `model/tools/gen-model03-names.mjs`;
- **the grouping, computed:** a memory object holds the sealed frames
  inside its extent; `grouping_ok` requires every sealed frame in
  exactly one object, and each memory object's frames to tile it;
- **the labeling:** the generated instance's, checked to be of exactly
  the sealed state's entities (`labeling_of_sealed`, the counterpart of
  Policy.v's `canonical_labeling`);
- **the further grants:** the view's grants of class `domain`, from
  `translate` (`anchor`'s management grant).

`view_of_sealed` builds Policy.v's `raw_view` from the sealed state, the
grouping, and the further grants: an ownership for each object whose
frames one VS domain owns; a channel for each sealed channel; a memory
grant for each authority (`map`, then read, write, and execute as its
rights give them); a channel grant for each end, as Policy.v's
`endpoint_grants` gives them (`send` for the writer, `receive` for the
reader); the bindings, the harts, and the control hart from the sealed
state.

- **By computation:** the grouping tiles `te-poc`'s and `anchor`'s
  sealed states (`grouping_te_poc`, `grouping_anchor`); the view of each
  equals `instance2`'s and `instance3`'s view as sets, in every part
  (`view_te_poc`, `view_anchor`); the policy seal passes A1 to A6 and A8
  for both (`policy_sealed_te_poc`, `policy_sealed_anchor`). A1 to A8
  are the security model's analyses of a policy (its Part 3), as
  `Policy.v` computes them; A7 is of grants made while the system
  runs, and there are none.
- **In general:** `seal03_with_policy` restates `seal_with_policy` over
  the Model 0.3 sealed state by new definitions over Policy.v's terms.
  `policy_seal03_requires_conformance` is T5 restated (`Policy.v`'s
  theorem that a policy seal requires conformance): a policy seal
  exists only for a sealed state that passes its checks, a grouping
  that tiles it, a labeling of exactly its entities, and A1 to A6 and
  A8 on its view, and it binds the Model 0.3 identity, the policy's,
  and the labeling's. `policy_sealed03_authorities_permitted` carries
  A8 to the sealed authorities: under a policy seal, every right that
  an authority of the sealed state gives is one that the policy's rules
  allow between the VS domain's type and the type of the object that
  holds the frame. Policy.v is not edited.

#### `anchor`'s management grant

The management grant is a **further input** of the policy bridge: the
view's grants of class `domain`, from `translate`. So A8 checks it with
every other grant. For this one part, `view_anchor`'s equality holds by
construction: both of its sides take the grant from `translate`, where
the memory and channel grants of the view come from the Model 0.3
sealed state. What the further input adds is the two things that
follow: A8's check of it, and the identity that binds it. In the
characterization, the seal passed for `anchor`
with the grant and without it, and its combined identity was the same
both ways (`identity_ignores_extra`): Policy.v's `combined_identity`
folds the canonical, policy, and labeling identities, and nothing of
the view.

M17-R8 lets this page take the grant as a further input or name it as
outside Model 0.3. It is taken as a further input, since the policy's
rule for it is then checked with every other. And the build defines a
**combined identity of Model 0.3's own**, by `Policy.v`'s FNV method,
that also folds an identity of the further grants, and restates T5
with it, so that two configurations that differ in a management grant
alone do not seal to one identity; `Policy.v` is not edited. **That
fold was not tried in the characterization.** If the build cannot
close its statements, the grant stays checked by A8 and is not bound by
the identity, and the result's row says so in the words of section
4.10 (Q2 of section 8).

`io-service` gets no policy instance in M17: its policy declares the
`device` class, which Policy.v's A1 refuses, and the policy fixtures'
generator takes v2 and v3 scenarios only (F-29). Both are left to the
units' plan. `two-guests` has no policy.

### 4.8 The differential check (row 8)

The differential compares Model 0.3's validator and derivation with the
validator that the monitor runs, on the four scenarios and on seeded
defects of them. Its result is agreement on the cases compared, and
nothing more: it says nothing of an input that it does not hold.

#### The sides

- **The C side:** `model/tests/model03-harness.c` is compiled with the
  port's `virt/be/manifest.c` and `virt/be/state.c`, unedited, from the
  gate's own copy of the port (section 4.9), by GCC and by Clang, with
  the warning flags of the model's own C tests, `-Werror` among them
  (they are the MVP's host flags' list: F-43). It runs each case
  through the runtime's phases as the boot's `seal_config` does: copy
  the inventory, copy the proposal, validate, seal, derive. For each
  case it prints the phase reached and, on a refusal, the result code;
  on an acceptance, the FNV identity, the sealed frames, VS domains,
  authorities, and channels, and each derived root with its binding and
  mappings. The GCC and Clang builds must print the same.
- **The model's side:** Rocq evaluates the model's `validate` and
  `derive` on each case by `vm_compute`, and prints the same encoding:
  on a refusal, the C's result code of each finding.
- **The comparer:** `model/tests/compare-model03.py` reads both outputs
  and writes one line for each case, and a PASS line.

#### The inputs

The cases are the four scenarios' core inventories and proposals as the
instances' generator computes them, `io-service`'s among them, and
seeded defects of each; `model/tools/gen-model03-cases.py` writes them,
at each build, as C initializers and as Rocq terms from one list. The
MVP's own configuration test (`mvp/tests/config-test.c`) and its pinned
counts stay as they are.

#### The defects

365 cases: the four scenarios; 281 targeted defects, of 76 kinds, each
kind applied to each scenario where it applies; and 80 random defects,
20 for each scenario, each setting one field of one record to a value
from a fixed list that fits the field's C width, drawn with the seed
`0x4d17`.

| Group | Kinds | Cases | The kinds |
| --- | ---: | ---: | --- |
| The inventory's header | 5 | 20 | version, architecture, profile, control hart, hart count |
| A resource | 11 | 44 | ID zero, a duplicate ID, size zero, base or size misaligned, wrap, kind zero or out of range, an overlap, a root table made assignable, a resource dropped |
| The proposal's header | 6 | 24 | ID zero, vocabulary B, an invalid vocabulary, published roots, mappings, or active binding |
| A resource request | 11 | 39 | base or size not the resource's, an invalid class, a duplicate, a fixed kind's class or owner changed, guest code on an assignable resource, an owner of zero or out of range, a shared request with an owner, an unknown resource |
| A VS domain | 16 | 64 | ID invalid or a duplicate; vCPU, VMID, or saved-state ID zero; VMID at the limit; hart the control hart, the other's, or beyond the hart count; console grant 1 or 2; root ID or root frame shared; root, stack, or saved state of the wrong kind |
| A channel | 9 | 24 | ID zero or a duplicate, source out of range or equal to the target, the source's or the target's rights, a frame not shared or named twice, the two channels' records swapped |
| An authority | 18 | 66 | VS domain invalid; GPA misaligned, wrapping, or overlapping; rights zero, 8, or write alone; a guest-code window without execute, or with read and execute; execute on a private frame; all rights on a shared frame or the wrong channel rights; a monitor frame; another VS domain's frame; a frame named twice; the window or the last authority dropped; an unknown frame |
| Random | | 80 | one field of one record, seed `0x4d17` |

#### What agreement means

The model's verdicts are finer than the C's: a refusal carries every
finding. So a case agrees when:

- **both refuse**, and the C's result code is one of the model's
  findings; or
- **both accept**, and the derived roots are equal (each root's binding
  and its mappings); the sealed state and the identity are also equal,
  unless the channels' order differs, which is the first difference by
  design: then the frames, VS domains, and authorities are equal, and
  only the channel list's order and the identity differ.

#### What the characterization's run showed

- **365 agreements, no disagreement**; GCC's and Clang's outputs equal
  on all 365.
- **335 refused by both.** The C refused each in its validate phase,
  none at seal or derive, with every result code that an input can
  cause: `UNSUPPORTED` 116, `BINDING` 57, `CHANNEL_RIGHTS` 27,
  `EXCLUDED_MAPPING` 25, `INVENTORY_CLOSURE` 23, `INCOMPLETE` 21,
  `DIRECT_AUTHORITY` 21, `UNDECLARED_SHARED` 14, `PRIVATE_OWNER` 9,
  `UNDECLARED_MAPPING` 7, `DUPLICATE_RESOURCE` 6, `EXCESS_RIGHTS` 5,
  `OVERLAPPING_RESOURCE` 4. The model's first finding was the C's code
  in 334; in the other, the second difference by design (one case).
- **30 accepted by both**, with equal derived roots in all 30: the four
  scenarios; for each scenario, vocabulary B, a VS domain on a hart
  beyond the hart count, a console grant of 1, and a guest-code window
  with read and execute (16); the two channel swaps; and eight random
  defects that leave an accepted input. The sealed state and the
  identity were equal in 27, the four scenarios among them; the three
  others differed by the channels' order alone (the two swaps, and one
  random defect that raised a channel's ID).

#### The cost, and the choice

In the characterization the model's side took 111.7 s for the 365 cases
(one evaluation each; one evaluation of all of them together took as
long), and the C side's two builds and runs 0.6 s. The input checks of
all 365 cases take 0.26 s and their identities 52.1 s; `validate`
computes the identity twice, once to seal and once in the integrity
check. So about 95% of the time is the 64-bit FNV identity, which the
evaluation computes bit by bit over `N`.

**Decided: the 365 cases, the identity computed once, and
`vm_compute`.** The integrity check has two halves: the sealed identity
equals the identity computed again, and it is not zero. For a state that
the validator itself sealed the first half holds by construction, since
the identity is computed from the state's own fields; the second is
still checked. So the check can read the identity computed when sealing,
and a lemma states that the result is the validator's. Computed once,
the identities take about half the time: projected from the two
measurements above, the model's side then takes about 60 s; this was not
measured. `native_compute` gave 40 identities four times faster, and is
not used: it would add the OCaml native compiler to what this evidence
trusts.

### 4.9 The gate (row 9)

**One new script, `model/tests/run-model03.sh`**, in the manner of
stage 1's `run-concrete.sh` and after it. It reads the outputs of the
accepted scripts (`build/model/proof/checked/`,
`build/model/input-ring/`, `build/model/concrete/`) and writes only
`build/model/model03/`, so that the accepted gates' outputs, counts,
and evidence are as they were. Its steps:

1. make its own copy of the MVP's port, under `build/model/model03/`,
   with the port's two scripts as the MVP's build runs them
   (`bringup/k3-b2/scripts/port.py`, then `mvp/tools/port.py`), and
   check it with the port tool's own `--check` (F-43);
2. run the three generators;
3. run the citations' check over `model/proof/Model03*.v` and
   `model/tests/Model03Oracle.v`;
4. search for an escape, with `run-proofs.sh`'s pattern read from that
   script, in the three generated files and in `Model03Oracle.v`
   (`run-proofs.sh` itself searches every `model/proof/*.v`, the new
   modules among them: the plan's rule 8);
5. compile the modules in section 4.1's order, the generated instances
   before `Model03Facts.v` and the generated names before
   `Model03Policy.v`, then `Model03Assumptions.v`, and run `rocq check`
   on them all;
6. require one closed assumption report for each `Theorem`, `Lemma`,
   and `Corollary` of the eleven proof modules, the reports naming
   exactly those statements;
7. build the harness with each compiler, run both, evaluate the
   model's side, and compare;
8. print its PASS lines.

It makes its own copy of the port, and does not call `make -C mvp
port`, so that the model's gate does not write into the MVP's build
directory and does not need the MVP's tool lock to be met.

**Closed assumption reports.** Stage 1's gate requires one for each
`Theorem`. Model 0.3's requires one for each `Theorem`, `Lemma`, and
`Corollary`: in the characterization that was 165 statements (75, 75,
and 15), and the report module took 5.6 s. The build's count is that
of its final modules, with the bundle's theorem.

**The lines that accepted files gain** (M17-R1; S3-C's stop (e) is
decided for exactly these, section 7):

`model/Makefile` gains one line, the last of the `proof:` recipe, after
`tests/run-concrete.sh`:

```make
	tests/run-model03.sh
```

`model/tests/generate-evidence.sh` gains a blank line and these 35
lines, after the check that the policy layer's differential passed and
before the block that writes `claim-status.txt`, so that Model 0.2's
evidence line stays the script's last line (F-35). They were tried in
scratch on the characterization's outputs:

```sh
# MVP M17: Model 0.3's generated inputs, its closed assumption reports,
# and its differential's table; the MVP inputs that its generators read
# across trees, and its own copy of the port.
sha256sum \
	build/model/model03/Model03Instances.v \
	build/model/model03/Model03Names.v \
	build/model/model03/Model03Cases.v \
	build/model/model03/Model03Assumptions.log \
	build/model/model03/differential.txt \
	>"$output/model03-artifacts.sha256"
sha256sum \
	mvp/scenarios/two-guests/scenario.json \
	mvp/scenarios/io-service/scenario.json \
	bringup/k3-b2/scripts/port.py \
	mvp/tools/port.py \
	build/model/model03/port/PORT-MANIFEST.txt \
	build/model/model03/port/include/be/manifest.h \
	build/model/model03/port/include/be/state.h \
	build/model/model03/port/virt/be/manifest.c \
	build/model/model03/port/virt/be/state.c \
	>"$output/model03-inputs.sha256"
model03=$(
	sed -n 's/^BE_MODEL03_DIFFERENTIAL: PASS //p' \
		build/model/model03/differential.txt | tr ' =_' '---'
)
if [ -z "$model03" ]; then
	printf 'no passing Model 0.3 differential in build/model/model03\n' >&2
	exit 1
fi
{
	printf 'model=architecture-model-0.3\n'
	printf 'differential=model03-oracle-mvp-port-agree-%s-not-a-refinement\n' \
		"$model03"
} >"$output/model03-status.txt"
printf 'Beryllium Architecture Model 0.3 evidence: PASS\n'
```

`te-poc`'s and `anchor`'s scenario files, `policy-check.py`, and the
layout header are recorded there already, and the evidence's list of
the model's own files takes the new ones without a new line.

**No other accepted file gains a line:** not `run-proofs.sh`,
`run-concrete.sh`, or `differential.sh`; not the model's Containerfile
or its tool profile; not `check-tools.sh` or `check-source-policy.sh`;
not the root wrapper `be`; and, for the gate, no file under `mvp/`
(M17-4's words change the ledger's two files, the guide, the README,
and the disclosure: section 6.2). One effect on an
accepted script's output is named: `run-proofs.sh` lists every
`Theorem` of `model/proof/*.v` in a log, under a heading that names
Model 0.2, as it lists stage 1's today. That log will list Model 0.3's
too. Nothing compares that list, and the script's two counts (24 and
22) are of its own modules' reports.

**The evidence's lines.** `run-model03.sh` ends with:

- `BE_MODEL03_CITATIONS: PASS reads=<n> port_rules=<n>`
- `BE_MODEL03_DIFFERENTIAL: PASS cases=<n> agree=<n> accepted=<n> refused=<n> gcc_clang_equal=<n>`
- `BE_MODEL03: PASS statements=<n> assumptions_closed=<n>`

and the evidence script prints `Beryllium Architecture Model 0.3
evidence: PASS` before Model 0.2's line. Every name and PASS line of
Model 0.2's, of the policy layer's, of the input ring's, and of stage
1's stays as it is, with `BE_MODEL_DIFFERENTIAL`, which is the policy
layer's. The wrapper's and the evaluator's labels go on naming Model
0.2 (F-15): the gates' record tool reads them.

**What the gate and the model's evaluator newly read.** The evaluator
runs the model's `clean check` with no network, in the image of
`model/Containerfile`.

| Newly read | Needs | In the evaluator's image today |
| --- | --- | --- |
| The port's two scripts, and the 32 accepted files that they read (under `virt/be/`, `include/be/`, `arch/riscv/be/`, and `tests/r3` to `tests/r5`) | Python 3 | yes |
| `mvp/tools/policy-check.py`, imported unedited, and `mvp/src/mvp-layout.h` | Python 3 | yes; the gate reads both today, for the policy layer's differential |
| The four scenarios' files (two of them are read today) | the repository | yes |
| `model/tools/gen-policy-fixtures.mjs`'s `translate` | Node.js | yes; the gate runs that tool today |
| The harness's two builds | GCC and Clang | yes; the model's own C tests use both |

No tool lock changes (the plan's rule 14). That the whole of
`run-model03.sh` runs in the evaluator's image is shown by the build
(M17-3f): the characterization ran on the host alone.

**Time** (the characterization's measurements, four CPUs): the proof
modules with the generated instances and names 14.8 s; the report
module 5.6 s; the generators 0.1 s; the port 0.3 s; the harness's two
builds and runs 0.6 s; the model's side of the differential 111.7 s;
the comparison under 1 s: about 134 s, of the 3 minutes that the plan
allows. With the identity computed once (section 4.8), the model's side
is projected at about 60 s, and the whole at about 82 s; that was not
measured. Today's `proof` target takes 112.6 s (F-36).

### 4.10 What the result may say (row 10)

**The classes.** The result names each of its results by its class
(M17-R12), in the claim ledger's method vocabulary: *proof about the
abstract model*, for a statement that holds for every accepted input or
every reachable state, and for a fact of one instance that the proof
assistant computes, which is said to be by computation wherever it is
cited; and *differential agreement*, for the comparison with the ported
code, always with the count of the cases compared.

**The ledger's rows.** No claim's page changes (M17-R12): not
`mvp/docs/claim.md`, not `mvp/docs/claim-boundary.md`, and no later
milestone's. The ledger's first list gains three rows, its
row U-13 is replaced, and one sentence of C-40's non-claim is reworded.
The words are fixed here. The build gives the new rows the next free
identifiers, which it puts where `[id]` stands, and puts the gate's
numbers where `[n]` stands; a change of any other word is the plan's
stop 6. With numbers and identifiers in the brackets, the five changes
were tried in scratch through the ledger's own rendering and check,
which pass.

1. **The model** (method: proof about the abstract model). Claim: "After
   MVP 1.0 (M17): in Model 0.3, an abstract model beside Model 0.2
   whose inventory, proposal, and sealed state are lists of records,
   the obligations that its page states hold for every inventory and
   proposal that its validator accepts and for every state that its
   operations reach: those of validation, of sealing and derivation, of
   isolation by the access check, of each hart's one entry into its VS
   domain, of the sealed state's immutability, and of fail-closed
   behaviour; each statement has a closed assumption report, [n] in
   all."
   Non-claim: "A proof about an abstract model and not about the C: the
   monitor's validator is not proved, and the monitor does not refine
   the model. Model 0.3 has no switch, no pause, and no termination,
   and five of Model 0.2's obligations are restated in a narrower form,
   which its page names. Nothing in it models a unit, a master, a
   device's registers, a mapping that changes, or the board."
2. **The instances** (method: proof about the abstract model). Claim:
   "After MVP 1.0 (M17): the core inventory and proposal of each of the
   four scenarios (two-guests, te-poc, anchor, io-service),
   generated at each build from the scenario's file and the layout
   header through the functions of the MVP's own generator, are
   accepted by Model 0.3's validator, by computation in the proof
   assistant on the generated terms. For te-poc and anchor, also by
   computation, the roots that stage 1's instances start from are the
   roots that Model 0.3 derives, and the policy layer's view of the
   Model 0.3 sealed state is the generated policy instance's."
   Non-claim: "Facts of four instances, by computation, and not
   theorems about every configuration. io-service is an instance by
   its core inventory and proposal alone: its unit, and the leaves that
   its owner's root holds for the unit's registers, are outside Model
   0.3, and neither it nor two-guests has a policy instance or a
   stage-1 instance. The generator is trusted to pass on what the MVP's
   generator computes. Stage 1's prepare step stays one abstract
   step, and Model 0.3 does not derive stage 1's management grants."
   The page's row 7 decides one more sentence of this non-claim: if the
   build binds `anchor`'s management grant in Model 0.3's combined
   identity, nothing is added; if it cannot, the sentence "anchor's
   management grant is checked against the policy and is not bound by
   the identity." is added.
3. **The agreement** (methods: adversarial test, differential
   agreement). Claim: "After MVP 1.0 (M17): Model 0.3's validator and
   derivation, computed in the proof assistant, and the monitor's
   ported validator and derivation, compiled for the host by GCC and by
   Clang, agree on [n] cases, the four instances and [n] seeded changes
   of them: both refuse, with the C's result among the model's
   findings, or both accept, with the same derived mappings." Non-claim:
   "Agreement on the cases compared, and no more: the monitor's
   validator is not proved, and no refinement is shown. By design the
   model sorts a proposal's channels by identifier where the C keeps
   their order, so that in [n] accepted cases the two sealed states and
   their identities differ and the derived mappings do not; and the
   model reports every finding where the C returns the first."
4. **U-13, replaced.** Item: "The MVP core profile against the model,
   since M17: the monitor's ported validate-seal-derive mechanism
   conforms to Model 0.3 by agreement on the cases compared, and not by
   proof; the monitor's validator is not proved, and the monitor
   refines neither Model 0.3 nor Model 0.2. Not made by M17: a model of
   units, masters, the platform description, and the device class,
   which waits for a plan of its own; a model of the management
   operations, which stay stage 1's, for its instances; a derivation
   inside stage 1's prepare step; and Revision 4's objects (the
   profile, the shared region, the descriptor, and the firmware call)."
   Its coverage stays as it is (`host unit test`, `semantic checker`):
   the ledger's tool admits no other word for a row of that list, and
   the agreement is the third new row's, with its method. Its note's
   last sentence, "Model 0.3 is 2.0's, under its own plan.", becomes:
   "Since M17, Model 0.3, its four instances, and the agreement on the
   cases compared are the rows [id], [id], and [id]."
5. **C-40's non-claim.** In its first sentence, the clause after the
   semicolon, "the Rocq model's validation, sealing, and derivation
   proofs are about the abstract model's fixed frames and take no
   instance of this profile (U-13)", becomes: "Model 0.2's validation,
   sealing, and derivation proofs are about its fixed frames; since M17
   the four scenarios' core inventories and proposals are instances of
   Model 0.3, by computation, and the ported mechanism's conformance to
   that model is by agreement on the cases compared, not by proof
   (U-13)". The clause before the semicolon, on the ported copies, and
   the row's other sentences stay.

**The lineage table.** The evidence record,
`planning/architecture-model-0.3-evidence.md`, holds a table of Model
0.3's own: each of Model 0.2's 24 theorems against its restatement,
with its class, in the form of section 4.4's table and with the build's
final names. M8's lineage table, and its index in `ConcreteClaims.v`,
stay as they are.

**Never** (the plan's section 9): that the monitor's validator is
proved; that the monitor refines the model; or that anything is shown
of a unit, of a master, or of a device's registers in any
configuration, of a mapping that changes, or of the board.

### 4.11 The soft limits (row 11)

The plan's limits are confirmed for the build, with one rule for what
counts: a file that a tool writes at each build is an output, and is
not counted as proof text; the tool that writes it counts among the
tools and tests.

| Lane | The characterization | Limit |
| --- | ---: | ---: |
| New proof text (`model/proof/`) | 4,139 lines: the ten modules 3,972 and the report module 167; `Model03Claims.v` and the combined identity are to come | 6,000 |
| New tools and tests | 1,137 lines: the generators 616; the harness 216, the comparison 129, the citations' check 57, the verdict's encoding 65, and three scripts 54 (the harness's build, the closure report, and the search for an escape) | 4,000 |
| Time added to `./be model-check` | about 134 s as measured; about 82 s projected (section 4.9) | 3 minutes |
| Generated at each build (not counted) | 996 lines: the instances 221, the names 39, the cases 736 | |

The lane that the build could fill is proof text, if the generated
files were counted there: with them the characterization stands at
5,135 of 6,000. The time depends on section 4.8's choice. This page's
own limit is the subject of section 7, item 6.

### 4.12 What is left to later plans, and what step (4) may build on (row 12)

Each item below is outside Model 0.3, by name, and this page claims
nothing of it.

- **The units and the `device` class.** No obligation of Model 0.3
  needs a unit, a master, or the `device` class. `io-service`'s core
  inventory and proposal are an instance like the others, and nothing
  of its unit is in the model. `io-service`'s policy instance waits with
  them: its policy
  declares the `device` class, which Policy.v's A1 refuses, and the
  policy fixtures' generator takes v2 and v3 scenarios only. Left to
  the units' plan.
- **The management operations** (`pause`, `terminate`). Model 0.3 holds
  `anchor`'s management grant only as the policy bridge's further input,
  checked by A8; stage 1 models the operations for its two instances.
- **Revision 4's objects:** the profile, the shared region, the
  descriptor, and the firmware call. None is in Model 0.3.
- **A switch between VS domains on a hart, and any operation that
  changes a mapping after sealing.** Model 0.3 is of the configuration
  that is sealed at boot and of each hart's one entry. Mappings that
  change are MVP 2.0's step (4), under a plan of its own.
- **Stage-1 instances of `two-guests` and `io-service`.** The bridge to
  stage 1 holds for `te-poc` and `anchor`, the two instances that stage
  1 has.
- **More than two VS domains against a C.** The model takes any number
  of VS domains; the monitor's validator has two, so the differential
  compares two alone.

#### What step (4) may build on

This page decides nothing for step (4), the mapping and invalidation
protocol (the plan's Q10). Its design may take these statements as they
are made: each is about the abstract model, for every accepted input or
every reachable state, unless marked.

| What | Statements |
| --- | --- |
| The access check answers exactly from the derived mappings, and refuses otherwise | `access_iff`, `access_sound`, `access_complete`, `access_refused` |
| No access reaches the monitor; a private frame is reached by its owner alone; a shared frame by its channel's ends, written by its source; a frame that two VS domains reach is shared | `access_never_monitor`, `access_own_private`, `access_shared_end`, `access_write_shared_by_source`, `cross_domain_only_shared` |
| The derivation exists, and each root is its VS domain's binding with exactly its authorities | `derive_total` (when 2*n* + *c* is at most the bound on mappings), `derived_root_binding`, `derived_mappings_iff` |
| Each hart's one entry: its own VS domain's root, VMID, and saved state, after a fence; no access before it | `entry_binding`, `entry_binding_unique`, `entry_freshness`, `pre_fence_entry_denied`, `no_access_before_entry` |
| The sealed state and the derivation do not change after they are made | `sealed_immutable`, `derivation_immutable` |
| A failure is terminal; a refused access changes nothing | `failed_terminal`, `refused_access_unchanged`, `refused_entry_fails` |
| The sealed state does not depend on the records' order | `validate_order_independent`, `order_independent_identity_derivation` |
| The binding of every sealed state meets H0 and H1 | `binding_of_h0`, `binding_of_h1` |
| Under a policy seal, every right that a sealed authority gives is allowed by the policy's rules | `policy_sealed03_authorities_permitted`, with `policy_seal03_requires_conformance` |
| A configuration whose roots are the derivation's meets stage 1's root theorems | `model03_meets_stage1`, `model03_roots_from_instance`, `model03_flow_is_declared_channel` (`te-poc` and `anchor`; their roots' equality is by computation) |

## 5. The requirements

How this page meets each requirement of the plan's section 4. "Tried"
means that the characterization closed it, or computed it, in scratch;
the build makes it again in the repository, and the result's evidence
is the build's alone.

| Requirement | How it is met | Where |
| --- | --- | --- |
| M17-R1, beside | New modules only. They import Model 0.2's `Model.v`, the policy layer's `Policy.v`, `Binding.v`, the generated layout, and stage 1's `ConcreteBridge.v`, each unedited. The accepted files that gain lines are the gate's, and section 4.9 has every line | 4.1, 4.9 |
| M17-R2, the input is data | Lists of records; every address and size a binary natural; no type enumerates a profile's objects | 4.2 |
| M17-R3, the validator inspects its input | Every rule that the requirement lists is a check that the validator computes: section 4.3's table has each. A VS domain's hart is checked as the monitor checks it, and not against the inventory's hart count (section 4.3, and Q1 of section 8) | 4.3 |
| M17-R4, the sealed state is data | The sealed state is a function of the accepted input; it carries one identity, computed from the sealed state itself, so that equal states have equal identities; the derivation is a function of the sealed state alone; and only a state that validation produced can be sealed, derived from, or entered, as a theorem over every reachable state. Two accepted inputs whose records are permutations of one another seal to one state, identity, and derivation, the channels' records among them; so do two that differ in the source vocabulary alone. Tried | 4.2, 4.4 |
| M17-R5, the obligations | Section 4.4's table: of Model 0.2's 24 theorems, eighteen restated and tried for every accepted input or every reachable state; five narrowed, each named with its reason, among them the plan's three; the bundle made in the build. Each hart's entry is restated, and tried: no access before the root is written, fenced, and read back, and every access of an entered hart is one that its own VS domain's derived root gives | 4.4 |
| M17-R6, the binding | The hart's and the VMID's rules are checks of the validator and facts of every sealed state. The binding is built from the sealed state and the generated layout; `Binding.v`'s own offsets are checked equal to the generated ones | 4.3, 4.5 |
| M17-R7, the instances | Four, generated at each build from each scenario's file and the layout header, through the functions of the MVP's own generator; each accepted by computation; the derived mappings compared with the ported derivation's on the host. Tried | 4.6, 4.8 |
| M17-R8, the policy layer | For `te-poc` and `anchor`: the view of the sealed state equals the generated policy instance's, part by part, by computation; the management grant is a further input of the bridge, compared likewise; the rule that sealing requires conformance, with its binding of the identity, is restated by new definitions over `Policy.v`'s terms, and `Policy.v` and its theorem stay. Tried, but for the fold of the further grants into the identity | 4.7 |
| M17-R9, stage 1 | For `te-poc` and `anchor`, the roots and the leaf rights that stage 1's instances take equal the derivation of the Model 0.3 sealed state, by computation, and stage 1's two theorems about its roots then apply to that derivation, with stage 1's modules unedited. Its management grants are not carried. Tried | 4.7 |
| M17-R10, agreement with the code that runs | The differential check of section 4.8: verdict by verdict, and mapping by mapping for an accepted input. Its differences by design are named in section 4.3. Tried: every case compared agreed | 4.8 |
| M17-R11, no escape | No axiom and no proof left open; one closed assumption report for each `Theorem`, `Lemma`, and `Corollary`, counted by the gate; the gate's search for an escape over the new modules and over each generated file; each rule of the validator cites what it reads, and a new check reads the citations. Stage 1's readings gate is unchanged: it reads `Concrete*.v` alone | 4.3, 4.9 |
| M17-R12, words | Section 4.10 fixes them. Nothing is said of the C code beyond agreement on the cases compared, and no claim's page changes | 4.10 |

No requirement is unmet, and none is met only in part but M17-R8's
fold, which section 4.7 gives a named fallback.

## 6. The build

The sign-off of this page authorizes M17-3 and M17-4 (the plan's
section 8). Nothing of them is put to the responsible human before
M15's result is accepted (the plan's rule 13): the model's gate is one
of M15's gates, and M15's candidate is not to move under it. Until
then, M17-3's commits stay on the working branch `m17`.

### 6.1 M17-3, the model

Six packages, in this order. Each is a range of commits on `m17`.
Proofs and tools are written by AI tools that can be named, afresh in
the repository; text that is taken from the characterization is read
line by line, as any other (the plan's rules 6 and 11). Each tool has a
self-test with seeded defects, as the model's tools have. After each
package a checkpoint report goes to the responsible human; none needs a
decision.

| WP | Delivers | Exit |
| --- | --- | --- |
| M17-3a | The representation and the validator: `Model03List.v`, `Model03Repr.v`, `Model03Validate.v`; the check of the citations | The modules compile under the pinned proof assistant. The citation check passes, and it fails on a seeded citation of each wrong kind: a file that is absent, a symbol that the file lacks, a helper that only the port defines, a port rule that the port does not have, a port rule beside a function that it does not rewrite, and a port rule that no definition cites and the check does not list |
| M17-3b | The obligations: `Model03Sound.v`, `Model03Derive.v`, `Model03Machine.v`, `Model03Order.v` | Each statement of section 4.4's table is closed in the form given there, for every accepted input or every reachable state, with no case analysis over a scenario's objects (the plan's rule 3). A statement that closes only in a weaker form is the plan's stop 3 |
| M17-3c | The instances and the binding: the instances' generator; `Model03Facts.v` | Each of the four instances is accepted by computation. H0 and H1 hold of the binding of every sealed state; H2 holds of each instance by computation; `Binding.v`'s offsets equal the generated layout's. Two runs of the generator give the same bytes, and its inputs' SHA-256 are recorded |
| M17-3d | The bridges: `Model03Stage1.v`, `Model03Policy.v`, the generator of the policy bridge's names | For `te-poc` and `anchor`, each equality of section 4.7 holds by computation; the restated sealing rule and the two general statements are closed; the combined identity binds the further grants, or the fallback of section 4.7 is taken and reported |
| M17-3e | The differential check: the host harness, the cases' generator, the comparison | Every case agrees, under GCC and under Clang, but for the two differences that section 4.3 names, each counted. The comparison's self-test fails on a seeded disagreement of each kind: a verdict, a finding that the model lacks, a mapping, and an unnamed difference of state |
| M17-3f | The bundle and the gate: `Model03Claims.v`, `Model03Assumptions.v`, `model/tests/run-model03.sh`, the lines of section 4.9 | `./be model-check` passes with exactly the lines of section 4.9 added, and Model 0.2's, the policy layer's, the input ring's, and stage 1's PASS lines are as they were. The model's evaluator passes, in its image as it is. The new script fails on a seeded defect of each of its steps: a wrong citation, an escape in a generated file, a statement without a report, and a disagreement. The time that it adds is within the limit |

### 6.2 M17-4, the words and the gates

As the plan's section 8 has it: the ledger's rows, in the words of
section 4.10; the guide's and the README's lines; the disclosure; the
glossary's and the roadmap's lines; and the evidence record,
`planning/architecture-model-0.3-evidence.md`, with the lineage table
and with its entries in the planning index and the navigation.

**The gates**, from a clean checkout at one exact commit: the MVP's
tool lock; `./be model-check`; the model's evaluator; and one whole
`./mvp/mvp check`. This page confirms the plan's default that `verify`
and the CHERI check are not run again for M17. The build changes no
path that the proofs' records bind (the plan's rule 9), nothing under
`mvp/verify/`, and nothing that the CHERI variant builds; it reads the
MVP's port, its scenario files, and one of its tools, and edits none of
them. If the build finds that it must change such a path, that is the
plan's stop 5, and the gates are decided again with it.

An independent, read-only, automated review reads the result before it
is presented (the plan's rule 12).

### 6.3 The stops

The plan's twelve stop conditions stand. Three are read for the build
as follows. A narrowing that section 4.4 names is this page's
statement of the obligation, and is not stop 3; any further weakening
is. A difference that section 4.3 names is not stop 4; any other
disagreement is, and neither side is changed before the responsible
human has seen the case. A line that section 4.9 enumerates is not stop
1; any other change to an accepted file under `model/`, or to an
accepted gate script, is.

## 7. What the sign-off of this page decides

By name, and nothing else:

1. **S3-C's stop (e), for one list** (the plan's section 12). The stop
   bars a change "to an accepted model file or gate" other than new
   importing modules and gate extensions that an accepted plan
   enumerates. The sign-off decides it for exactly this list: the
   twelve new modules of section 4.1, and the lines of section 4.9 in
   `model/Makefile` and `model/tests/generate-evidence.sh`. Every other
   part of the stop stands: no accepted module is edited, no monitor
   source changes, and no module has a global axiom.
2. **The narrowings** (M17-R5, which leaves each to this sign-off).
   Five of Model 0.2's theorems are restated in a narrower form, as
   section 4.4 names them: the two of source independence, which
   become independence of the records' order and of the source
   vocabulary; the saved state's separation, of which Model 0.3 keeps
   that each VS domain's saved state is its own; the sealed state's
   immutability, over Model 0.3's operations, which have no switch;
   and fail-closed behaviour, without a refused switch and without an
   access that fails the machine: in Model 0.3 an access succeeds or
   is refused, and a refused access changes nothing. One bound is
   also named there: the derivation is total where twice the number of
   VS domains, plus the bound on channels, is at most the bound on
   mappings (7 and 8 in the MVP's profile).
3. **The differences by design** between the model's validator and the
   monitor's (M17-R10): the four of section 4.3. On the cases compared
   they change no verdict of accept or refuse.
4. **What the model's gate newly reads.** `./be model-check` and the
   model's evaluator come to run the port's two scripts, on the
   accepted sources that those scripts read, and to compile two of the
   port's C files for the host (section 4.9). Until now the model's
   gate read the MVP's tree for stage 1's readings and layout, and for
   the policy layer's instances and differential; it ran none of the
   monitor's own code.
5. **Readings of the plan.**
   - Rule 8 has the gate's search for an escape cover "every module
     under `model/proof/`", and a generated file outside it. The
     accepted `run-proofs.sh` already searches every module under
     `model/proof/`, the new ones among them; the new script searches
     each generated file and the differential's own module.
   - M17-R7's "from the scenario's file and the layout header" is read
     with the ported `manifest.h`, from which the generator takes the
     bounds and the codes. The port makes that header from the accepted
     one, and the evidence records each input by SHA-256.
   - M17-R11's "Each theorem has a closed assumption report" is read as
     each `Theorem`, `Lemma`, and `Corollary` of the new modules
     (section 4.9).
   - M17-R8's view covers `te-poc` and `anchor`, the two scenarios that
     have a policy. `io-service` has a policy too, with the `device`
     class, which the policy layer's generator does not take; its
     policy instance is left to the units' plan (section 4.12).
   - The plan's soft limit for proof text counts what is written by
     hand; a file that a tool generates at each build is an output
     (section 4.11).
6. **This page's length.** The plan's soft limit for it is 1,000 lines
   (its stop 9), and it has 1,473: it holds each rule of the
   validator, each obligation, and each line that the gate gains. The
   sign-off re-sets that limit to 1,500 lines.
7. **The words** of section 4.10 are fixed for the build. The result's
   sign-off accepts the rows themselves (the plan's section 12).

It decides nothing else. No claim's text changes; no revision of the
security model is made (the plan's Q14); the build is presented after
M15's result (the plan's rule 13); and nothing is run on the board.

## 8. Questions and defaults

The plan's Q1 to Q15 stand at their defaults. This page adds four.

| ID | Question | Default | Alternative |
| --- | --- | --- | --- |
| Q1 | A VS domain's hart against the inventory's hart count | As the monitor's validator: the hart is not the control hart and not another VS domain's, and no more. The firmware's probe and the scenario generator enforce the bound (the ledger's C-40). The model and the C then accept the same inputs | The model also requires the hart to be below the hart count. Every sealed VS domain's hart is then one that the inventory counts; the model refuses inputs that the C accepts, a fifth difference by design, with its own class of seeded cases |
| Q2 | `anchor`'s management grant | A further input of the policy bridge, checked by A8 and bound by a combined identity of Model 0.3's own. If the build cannot close that identity's statements, the grant is checked and not bound, and the result says so | Outside Model 0.3, named as such (M17-R8 allows it) |
| Q3 | The differential check's size | 365 cases, the identity computed once for each, by the proof assistant's bytecode evaluation | Fewer seeded cases; or native compilation, which is faster and adds the OCaml native compiler to what that check trusts |
| Q4 | The instances | Generated at each build, with their inputs' SHA-256 in the evidence | Committed, with a drift check, as the layout module is |

## Review record

An independent, read-only, automated review read this page's draft
before it was presented (the plan's rule 12). Its findings and their
disposition are in the project's internal records.

## Status record

```text
model_0_3_page=accepted-if-its-proposing-commit-is-on-the-public-main-with-the-responsible-human's-sign-off;otherwise-proposed
model_0_3=MVP-2.0;the-generalized-model;M17;beside-Model-0.2;new-modules-only
model_0_3_decisions=12;the-plan's-section-5
model_0_3_requirements=M17-R1-to-M17-R12;each-met;M17-R8's-identity-fold-with-a-named-fallback
model_0_3_narrowings=5-of-Model-0.2's-24-theorems;named-in-section-4.4;for-the-sign-off
model_0_3_differences_by_design=4;named-in-section-4.3
model_0_3_instances=two-guests;te-poc;anchor;io-service;by-computation;io-service-by-its-core-inventory-and-proposal-alone
model_0_3_bridges=stage-1-and-the-policy-layer;te-poc-and-anchor
model_0_3_differential=agreement-on-the-cases-compared;not-a-proof
model_0_3_authorizes=M17-3-and-M17-4;presented-after-the-M15-result
model_0_3_stop_e=decided-for-the-twelve-new-modules-and-the-enumerated-gate-lines-only
model_0_3_questions=the-plan's-Q1-to-Q15-and-this-page's-Q1-to-Q4-at-their-defaults
model_0_3_page_limit=re-set-by-the-sign-off-to-1500-lines
model_0_3_characterization=scratch;evidence-for-no-claim
model_0_3_claim=none-before-the-result;no-claim's-text-changes
model_0_3_board=nothing
model_0_3_sent=nothing
```
