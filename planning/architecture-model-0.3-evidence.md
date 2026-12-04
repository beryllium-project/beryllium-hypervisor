<!-- SPDX-License-Identifier: GPL-3.0-only -->
<!-- Copyright (C) 2026 James Morris <jmorris@namei.org> -->

# Architecture Model 0.3 evidence record (M17)

This record holds the evidence of M17's build, Architecture Model 0.3,
made under the accepted [M17 plan](mvp-m17-plan.md) (accepted
2026-12-01, `9048d061` on `main`) and the model's
[page](architecture-model-0.3.md) (accepted 2026-12-03, `829f5204`). It
records what the build made, commit by commit; what its gate checks and
printed; the lineage of Model 0.2's 24 theorems; the instances, the
bridges, and the differential check; the soft limits; the gates at the
result; and what is not shown. It makes no claim beyond those lines.
Nothing here ran on a hart or on a board: every result is a proof about
the abstract model, checked by the pinned proof assistant, or agreement
of the model with the monitor's ported code on cases compared on the
host.

Each result is named by its class, in the claim ledger's method
vocabulary: **proof about the abstract model**, for a statement that
holds for every accepted input, every sealed state that passes the
sealed state's checks, or every reachable state (*general*), for a
fact of one instance that the proof assistant computes (*by
computation*), and for stage 1's theorems carried to a configuration
whose roots are an instance's derivation (*the composition*); and
**differential agreement**, with the count of the cases compared.

## Outcome first

- **The build is seventeen commits under `model/`** (M17-3a to M17-3f),
  over `d7531c0b`, the commit of M16's design: twelve new modules
  (`model/proof/Model03*.v`), three generators, the C and the model
  sides of a differential check with its comparison, two checks of the
  model's own text, and one gate script, `model/tests/run-model03.sh`.
  Two accepted files gain exactly the lines that the page's 4.9
  enumerates: `model/Makefile` one line, and
  `model/tests/generate-evidence.sh` one block of 36. No accepted module
  is edited, no file under `mvp/` changes, and no module has an axiom.
- **The obligations.** The eleven proof modules hold 220 statements
  (86 theorems, 115 lemmas, and 19 corollaries), each with an
  assumption report that reads "Closed under the global context". Of
  Model 0.2's 23 obligations, 18 are restated in general and 5 in the
  narrower forms that the page names; Model 0.2's bundle has its
  counterpart, `architecture_model_0_3_claim_set` (the lineage table,
  below). Proof about the abstract model.
- **The instances.** The core inventory and proposal of each of the
  four scenarios, `two-guests`, `te-poc`, `anchor`, and `io-service`,
  generated at each build from the scenario's file and the layout
  header through the functions that the MVP's own generator uses, are
  accepted by Model 0.3's validator. Proof about the abstract model, by
  computation.
- **The bridges.** For `te-poc` and `anchor`, the roots that stage 1's
  instances start from are the walked roots of Model 0.3's derivation,
  and the policy layer's view of the Model 0.3 sealed state is the
  generated policy instance's, as sets, in every part, by computation;
  stage 1's two theorems about its roots apply to a configuration whose
  roots are the derivation's; and the sealing rule of the policy layer
  is restated over the Model 0.3 sealed state, with a combined identity
  that binds `anchor`'s management grant. Proof about the abstract
  model: general, by computation, or the composition, as each statement
  is.
- **The differential check.** Model 0.3's validator and derivation,
  computed in the proof assistant, and the monitor's ported validator
  and derivation, compiled for the host by GCC and by Clang, agree on
  395 cases: the four instances and 391 seeded changes of them. Both
  sides accept 31 and refuse 364; GCC's and Clang's outputs are equal
  in all 395. Differential agreement on 395 cases.
- **The gate** ends with three PASS lines:

  ```text
  BE_MODEL03_CITATIONS: PASS reads=83 port_rules=52
  BE_MODEL03_DIFFERENTIAL: PASS cases=395 agree=395 accepted=31 refused=364 gcc_clang_equal=395
  BE_MODEL03: PASS statements=220 assumptions_closed=220
  ```

  and the evidence script prints `Beryllium Architecture Model 0.3
  evidence: PASS` before Model 0.2's line. The accepted gates' lines
  are as they were.
- **The soft limits.** Proof text, 6,359 lines of 7,500; tools and
  tests, 5,652 lines of 6,000. Both totals are above the page's limits
  of 6,000 and 4,000 lines, each of which the responsible human re-set
  on 2026-12-04 before the build passed it (below). The gate adds 143 s
  and 153 s (two paired runs) to `./be model-check`. The plan allowed 3
  minutes; the responsible human re-set that limit to 240 s on
  2026-12-04, with his sign-off of the build (below).
- **The words.** The claim ledger's first list gains C-59 (the model),
  C-60 (the instances), and C-61 (the agreement); U-13 is replaced; and
  one clause of C-40's non-claim is reworded, each in the words that the
  page's 4.10 fixes. No claim's page changes. The page fixes each row's
  claim, non-claim, and methods; the rows' evidence entries, which the
  ledger's form requires, cite the build's files at `24afdea4`, each
  with a note.
- **The gates at the result** passed, each from a clean clone at the
  tree of this range's first commit, in the page's order (below).
- **Not shown:** the monitor's validator is not proved, and the monitor
  does not refine the model. Nothing in Model 0.3 models a unit, a
  master, a device's registers, a mapping that changes, or the board.

## The commits

The build is seventeen commits on `main` over `d7531c0b`, the commit of
M16's design, in the order of the page's 6.1. This record names them by
their place in it and by their signed IDs, from `bd62c4e0` (the first)
to `24afdea4` (the seventeenth).

| # | Package | Commit | Adds |
| --- | --- | --- | --- |
| 1 | M17-3a | model: Model 0.3's representation, validator, and citation check | `Model03List.v`, `Model03Repr.v`, `Model03Validate.v`; `tests/check-model03-citations.py` |
| 2 | M17-3b | model: Model 0.3's obligations of validation, derivation, and access | `Model03Sound.v`, `Model03Derive.v` |
| 3 | M17-3b | model: Model 0.3's machine, and independence of the records' order | `Model03Machine.v`, `Model03Order.v` |
| 4 | M17-3c | model: the generator of Model 0.3's instances | `tools/gen-model03-instances.py` |
| 5 | M17-3c | model: Model 0.3's instances by computation, and its binding | `Model03Facts.v` |
| 6 | M17-3d | model: the generator of the policy bridge's names | `tools/gen-model03-names.mjs` |
| 7 | M17-3d | model: Model 0.3's bridge to stage 1 | `Model03Stage1.v` |
| 8 | M17-3d | model: Model 0.3's policy bridge, and its combined identity | `Model03Policy.v` |
| 9 | M17-3e | model: the cases of Model 0.3's differential check | `tools/gen-model03-cases.py`; the instances' generator split so that the cases take its computation |
| 10 | M17-3e | model: the C side of Model 0.3's differential check | `tests/model03-harness.c` |
| 11 | M17-3e | model: the model's side of Model 0.3's differential check | `tests/Model03Oracle.v` |
| 12 | M17-3e | model: the comparison of Model 0.3's differential check | `tests/compare-model03.py` |
| 13 | M17-3f | model: Model 0.3's theorem bundle | `Model03Claims.v` |
| 14 | M17-3f | model: Model 0.3's assumption reports | `Model03Assumptions.v` |
| 15 | M17-3f | model: check Model 0.3's statements and their reports | `tests/check-model03-statements.py` |
| 16 | M17-3f | model: Model 0.3's gate | `tests/run-model03.sh` |
| 17 | M17-3f | model: run Model 0.3's gate, and record its evidence | the line of `model/Makefile` and the block of `tests/generate-evidence.sh` |

Paths are under `model/`, and the modules under `model/proof/`. Until
the seventeenth commit nothing compiles the new modules or runs the new
tools: `model/Makefile` calls the gate only from that commit. Until
then the accepted proofs script's search for an escape, and the source
policy's checks, read the new modules as they read every file under
`model/proof/`. Each commit's message says which of its parts were run
by hand at it, and what they printed.

Who wrote what, and with which tools, is the AI-assistance
disclosure's section 29.

### The work packages and their exits

| Package | Its exit (the page's 6.1) | How it was met |
| --- | --- | --- |
| M17-3a | The modules compile under the pinned proof assistant. The citation check passes, and fails on a seeded citation of each wrong kind | The three modules compile in the gate's order. The citation check's self-test seeds each wrong kind that 6.1 names (a file that is absent, a symbol that the file lacks, a helper that only the port defines, a port rule that the port does not have, a port rule beside a function that it does not rewrite, a port rule that no definition cites and the check does not list), among 26 cases. At commit 1 the check itself gave two findings, the port rules `derive-hart` and `derive-console`, which only the derivation (commit 2) can cite; from commit 2 on it passes |
| M17-3b | Each statement of 4.4's table closed in the form given there, for every accepted input or every reachable state, with no case analysis over a scenario's objects | Every statement that 4.4's tables name is in the build under its name, proved for every input that the validator accepts or refuses, every sealed state that passes the sealed state's checks, or every reachable state, whatever the bounds. Two statements are as 4.4 has them where the characterization's were narrower: `sealed_domain_binding` names every part of rule 27, and `sealed_domains_differ` all eight parts of rule 28. `derive_total` holds under its bound (narrowing 4) |
| M17-3c | Each instance accepted by computation; H0 and H1 of the binding of every sealed state; H2 of each instance by computation; `Binding.v`'s offsets equal the generated layout's; two runs of the generator give the same bytes, and its inputs' SHA-256 are recorded | `accepted_two_guests`, `accepted_te_poc`, `accepted_anchor`, `accepted_io_service`; `binding_of_h0`, `binding_of_h1`; `h2_two_guests`, `h2_te_poc`, `h2_anchor`, `h2_io_service`; `binding_offsets_generated`. The generator's self-test has two runs that give the same bytes, and the generated module's header holds each input's SHA-256 |
| M17-3d | Each equality of 4.7 by computation for `te-poc` and `anchor`; the restated sealing rule and the two general statements closed; the combined identity binds the further grants, or the fallback is taken | `walked_te_poc`, `walked_anchor`, `view_te_poc`, `view_anchor`, `grouping_te_poc`, `grouping_anchor`, `policy_sealed_te_poc`, `policy_sealed_anchor` by computation; the sealing rule restated, `seal03_with_policy`, with `policy_seal03_requires_conformance` (T5 restated) and `policy_sealed03_authorities_permitted`, and `walked_leaf_authority`, general; and the composition, `model03_meets_stage1` with its two corollaries. The combined identity binds the further grants (`policy_seal03_binds_further`, general; `anchor_grant_bound`, by computation): the fallback is not taken |
| M17-3e | Every case agrees, under GCC and under Clang, but for the two differences that 4.3 names, each counted; the comparison's self-test fails on a seeded disagreement of each kind | 395 cases, 395 agreements, `gcc_clang_equal=395`; the two differences counted, `channel_order=3` and `first_finding=1`. The comparison's self-test, 23 cases, holds a disagreement of each kind that 6.1 names: a verdict, a finding that the model lacks, a mapping, and a difference of state |
| M17-3f | `./be model-check` passes with exactly 4.9's lines added, the accepted gates' PASS lines as they were; the model's evaluator passes in its image as it is; the new script fails on a seeded defect of each of its steps; the time within the limit | `./be model-check` passes at commit 17 with the accepted lines as they were (below). The gate's self-test, 78 cases, 15 of them controls, seeds a defect for each rule of the script, among them those that 6.1 names (a wrong citation, an escape in a generated file, a statement without a report, a disagreement); and each rule, removed from a copy one at a time, made that copy's self-test fail. The model's evaluator and the time are the gates' at the result (below) |

### The checks at each commit

Each of the seventeen commits had one `./be model-check` from a clean
clone of a commit with its tree, on the development host, on
2026-12-04 between 10:27Z and 10:52Z (UTC). Each passed, and at each the
accepted gates' lines were as they were: stage 1's `theorems=26
assumptions_closed=26 citations=100`; the policy layer's differential
check, `instances=4 mutations=91 three_way=73 two_way=22
comparisons=241`; and `Beryllium Architecture Model 0.2 evidence: PASS`.

Before commit 17 the gate does not run inside `./be model-check`, so at
each earlier commit its parts were run by hand in the same build: the
self-tests of the tools present, the citation check, the generators
present, and the modules present, compiled in the gate's order, with a
closed report for each statement present; from commit 10 the harness,
from commit 11 the model's side, and from commit 12 the comparison.
Each commit's message gives the counts at it. At commit 16 the gate's
script, run by hand, passed, and its self-test passed with 78 cases; at
commit 17 the gate runs inside `./be model-check` and passes, and its
self-test, run by hand, passes with 78 cases.

## Model 0.3's statements

| Module | Theorems | Lemmas | Corollaries | All |
| --- | ---: | ---: | ---: | ---: |
| `Model03List.v` | 0 | 21 | 0 | 21 |
| `Model03Repr.v` | 0 | 0 | 0 | 0 |
| `Model03Validate.v` | 4 | 4 | 0 | 8 |
| `Model03Sound.v` | 21 | 25 | 2 | 48 |
| `Model03Derive.v` | 12 | 15 | 6 | 33 |
| `Model03Machine.v` | 17 | 21 | 0 | 38 |
| `Model03Order.v` | 2 | 8 | 3 | 13 |
| `Model03Facts.v` | 13 | 2 | 4 | 19 |
| `Model03Stage1.v` | 4 | 2 | 2 | 8 |
| `Model03Policy.v` | 12 | 17 | 2 | 31 |
| `Model03Claims.v` | 1 | 0 | 0 | 1 |
| **The eleven proof modules** | **86** | **115** | **19** | **220** |

`Model03Assumptions.v` holds one `Print Assumptions` for each of the
220, in this order, and nothing else; the gate requires each report to
read "Closed under the global context". The differential check's
model side, `model/tests/Model03Oracle.v`, is test support and no part
of the model: its one statement, `oracle_verdict`, has a closed report
of its own, which the gate checks apart.

The model's definitions cite what they were read against, in 83 `reads`
comments and 52 `port` comments. In `Model03Validate.v` (72 and 50),
each of the validator's forty rules cites the accepted function of
`virt/be/manifest.c` that it was read against (53 `reads` in all) and,
where one rewrites it, the rule of `mvp/tools/port.py` (43 `port`); and
seventeen further definitions of the module (helpers of the rules, the
sort and its keys, the lookups, the identity, and the sealing) cite
theirs (19 and 7). The derivation cites `be_derive_enforcement` and the
port's rules `derive-hart` and `derive-console` (2 and 2); the machine,
six functions of `virt/be/state.c`; and the walk to stage 1, three
readings of `mvp/src/mvp-core.c`. Six rules of the port for
`virt/be/manifest.c` are cited by no definition, each listed with its
reason in the citation check: `note`, `profile-name`, `find-channel`,
`root-hart`, `root-console`, and `mappings`. A citation is a reading,
not a proof of the C.

## The lineage: Model 0.2's 24 theorems

Each row is one of Model 0.2's theorems and its counterpart in Model
0.3, as the bundle `architecture_model_0_3_claim_set`
(`model/proof/Model03Claims.v`) records it: one field, named `claim03_`
and its statement's name, for each statement that a row names, in the
table's order. A statement that several rows name is a field once,
under its first row; the table names it in each row. Classes: **general**
(proof about the abstract model, for every accepted input, every sealed
state that passes the sealed state's checks, or every reachable state);
**narrowed** (general, in the narrower form that the page's 4.4 names,
with its number there). No row is a fact of one instance.

| # | Model 0.2 theorem | Model 0.3's counterpart | Class |
| --- | --- | --- | --- |
| 1 | `validation_success_inventory_closure` | `validate_inventory_closure` | general |
| 2 | `validation_success_complete_ownership_binding` | `sealed_frame_owner`, `validate_monitor_resources`, `validate_inventory_closure` (row 1's field), `sealed_domain_ids`, `sealed_domain_binding`, `sealed_domains_differ` | general |
| 3 | `accepted_proposal_has_no_direct_authority` | `validate_published_zero`, `validate_authorities_from_proposal` | general |
| 4 | `sealing_requires_validation` | `sealing_requires_validation` | general, every reachable state |
| 5 | `root_derivation_requires_sealing` | `derivation_requires_sealing` | general |
| 6 | `failed_validation_no_publication` | `refused_publishes_nothing`, `failed_validation_no_publication` | general, after any later operations |
| 7 | `activation_completeness` | `entry_binding` | general, for each hart's entry |
| 8 | `unique_private_ownership` | `sealed_private_owner`, `sealed_private_single_owner`, `access_own_private` | general |
| 9 | `canonical_resource_non_overlap` | `sealed_frames_disjoint` | general, over the whole list of frames |
| 10 | `monitor_exclusion` | `sealed_monitor_exclusion`, `validate_monitor_resources` (row 2's field), `access_never_monitor` | general |
| 11 | `derived_root_soundness` | `derived_root_binding`, `derived_mappings_iff` | general |
| 12 | `derived_rights_bounded` | `derived_mappings_iff` (row 11's field: the rights equal), `sealed_private_rights`, `sealed_authority_rights` | general |
| 13 | `mapping_soundness` | `access_sound`, `access_iff`, `access_complete`, `access_refused` | general |
| 14 | `directional_channel_confinement` | `sealed_shared_channel`, `sealed_shared_write_by_source`, `access_shared_end`, `access_write_shared_by_source`, `cross_domain_only_shared` | general |
| 15 | `proposal_source_independence` | `validate_order_independent`, `order_independent_identity_derivation` | narrowed (3) |
| 16 | `source_independent_enforcement_behavior` | `order_independent_identity_derivation` (row 15's field); the access check is a function of the sealed state and the derivation alone, by its definition | narrowed (3) |
| 17 | `maintained_proposals_canonicalize_equally` | `validate_vocabulary_independent` | general: any proposal, in vocabulary A or B |
| 18 | `root_domain_binding` | `entry_binding` (row 7's field), `entry_binding_unique`, `derived_root_binding` (row 11's field) | general, for each hart's one entry |
| 19 | `saved_state_separation` | `sealed_domains_differ` (row 2's field), `entered_saved_separate` | narrowed (5) |
| 20 | `pre_fence_target_entry_denied` | `pre_fence_entry_denied`, `no_access_before_entry` | general, for the entry |
| 21 | `switch_freshness` | `entry_freshness` | general, for each hart's one entry (I7 as R1.2 reads it) |
| 22 | `canonical_state_immutable_after_sealing` | `sealed_immutable`, `derivation_immutable` | narrowed (2) |
| 23 | `terminal_fail_closed_behavior` | `failed_terminal`, `refused_access_unchanged`, `refused_entry_fails`; its parts on a refused switch and on an access without a valid running context have no counterpart | narrowed (1) |
| 24 | `architecture_model_0_2_claims` (the bundle) | `architecture_model_0_3_claim_set`, and the theorem `architecture_model_0_3_claims`, which fills each of its 45 fields with its statement and nothing else | the bundle of rows 1 to 23 |

The narrowings, by the names that the page's 4.4 gives them:
(1) **No refused switch, and no access that fails the machine**: an
access succeeds or is refused, and a refused access changes nothing;
(2) **Immutability over fewer operations**: Model 0.3's operations
have no switch; (3) **Source independence as the records' order**:
inputs that differ in their records' order, or in their vocabulary
alone; (5) **The saved state**: each VS domain's saved state is its
own, and two entered harts hold different ones; that each hart alone
writes its saved frame stays stage 1's. The fourth, **the derivation's
room**, is a bound of `derive_total`, which is in no row: the
derivation exists when twice the number of VS domains, plus the bound
on channels, is at most the bound on mappings (7 and 8 in the MVP's
profile; `bounds_room_mvp`, by computation). Of Model 0.2's 23
obligations, 18 are restated in general and 5 are narrowed.

M8's lineage table, and its index in `ConcreteClaims.v`, are as they
were.

## The instances

`model/tools/gen-model03-instances.py` writes, at each build and never
committed, `build/model/model03/Model03Instances.v`: the profile's
bounds and each scenario's core inventory and proposal, as terms of the
representation, with each input's SHA-256 in its header. It computes no
rule of its own: it runs `mvp/tools/policy-check.py`'s `read_layout`
and `core`, after its `manifest` and `core_inputs` (for `two-guests`, a
v1 scenario, the VS domains' fields are read from its file), from the
bytes that it records, and takes the bounds and the codes from the ported
`include/be/manifest.h` in the gate's own copy of the port. It printed:

```text
BE_MODEL03_INSTANCES: two-guests schema=v1 resources=18 domains=2 requests=18 authorities=2 channels=0 core_identity=ab7cf6b5675539aa
BE_MODEL03_INSTANCES: te-poc schema=v2 resources=19 domains=2 requests=19 authorities=4 channels=1 core_identity=45c2aeac61cd6df4
BE_MODEL03_INSTANCES: anchor schema=v3 resources=21 domains=2 requests=21 authorities=7 channels=2 core_identity=89dc398ef1824154
BE_MODEL03_INSTANCES: io-service schema=v4 resources=20 domains=2 requests=20 authorities=6 channels=2 core_identity=8bfa099fbe98dd50
BE_MODEL03_INSTANCES: PASS instances=4 inputs=7 sha256=55071facf494
```

`model/proof/Model03Facts.v` writes no number of a scenario: each
scenario's sealed state is the one that the validator builds from the
generated terms.

| Statement | What it states | Class |
| --- | --- | --- |
| `accepted_two_guests`, `accepted_te_poc`, `accepted_anchor`, `accepted_io_service` | Each scenario's core inventory and proposal are accepted under the MVP's bounds | by computation |
| `bounds_room_mvp` | The MVP's bounds leave the derivation its room (narrowing 4) | by computation |
| `derived_two_guests`, `derived_te_poc`, `derived_anchor`, `derived_io_service` | Each sealed state has a derivation (from `derive_total`, general, and the two above) | by computation |
| `binding_of_h0`, `binding_of_h1` | `Binding.v`'s H0 and H1 hold of the binding built from every sealed state that passes the sealed state's checks | general |
| `h2_two_guests`, `h2_te_poc`, `h2_anchor`, `h2_io_service` | H2 holds of each scenario's binding | by computation |
| `binding_offsets_generated` | `Binding.v`'s own block offsets and sizes, copied there by hand, are the generated layout's; a layout that moved one would make the module fail to compile | by conversion |
| `binding_literal_stale_anchor` | `Binding.v`'s own literal binding is not today's: its first block is not the one that `anchor`'s sealed state gives. Model 0.3 uses the binding built from the sealed state, and `Binding.v` stays as accepted | by computation |

`io-service` is an instance by its core inventory and proposal alone:
its unit, and the leaves that its owner's root holds for the unit's
registers, are outside Model 0.3.

## The bridges

### To stage 1

`model/proof/Model03Stage1.v` walks each derived root as the MVP's
`be_mvp_core_gstage` and `add_page` read it (`mvp/src/mvp-core.c`): the
guest-code mapping as the VS domain's window, every other mapping as a
leaf at its GPA, of its frame's size, with stage 1's leaf bits. Stage
1's modules are not edited.

| Statement | What it states | Class |
| --- | --- | --- |
| `walked_leaf_authority` | Every leaf of a walked root is one of the VS domain's authorities, not on a guest-code frame, at its GPA and of its frame's size, its W and R bits the authority's write and read rights | general |
| `walked_te_poc`, `walked_anchor` | For each of the two VS domains, the walked root of the derivation is stage 1's `root_of_instance` of `instance2` and of `instance3` | by computation |
| `model03_meets_stage1` | A stage-1 configuration whose two roots are those walked from `te-poc`'s or `anchor`'s derivation meets the premise of stage 1's `roots_from_instance` and `flow_is_declared_channel` | the composition: every such configuration, for the two instances, from the two equalities above |
| `model03_roots_from_instance`, `model03_flow_is_declared_channel` | Stage 1's two theorems, as they are, carried to such a configuration | the composition |

Stage 1's `mgmt_grants_from_instance` is not carried: a configuration's
management grants are outside the core proposal. `two-guests` and
`io-service` have no stage-1 instance.

### To the policy layer

`model/tools/gen-model03-names.mjs` writes, at each build and never
committed, `build/model/model03/Model03Names.v`: for `te-poc` and
`anchor`, each policy object in the numbering of the policy layer's
`translate` (imported unedited from `model/tools/gen-policy-fixtures.mjs`),
a memory object with its extent, a channel object with its storage
object, and the further grants, the view's grants of class `domain`. It
printed:

```text
BE_MODEL03_NAMES: te-poc schema=v2 objects=9 memory=8 channels=1 further_grants=0
BE_MODEL03_NAMES: anchor schema=v3 objects=12 memory=10 channels=2 further_grants=1
BE_MODEL03_NAMES: PASS instances=2 inputs=5 sha256=857989fafd4f
```

`anchor`'s one further grant is its management grant. In
`model/proof/Model03Policy.v`, `seal03_with_policy` restates the policy
layer's sealing rule over the Model 0.3 sealed state, by new
definitions over `Policy.v`'s terms, and `Policy.v` is not edited. Its
identity is Model 0.3's own combined identity, `combined03_identity`:
the further grants' identity, by `Policy.v`'s FNV method, with
`Policy.v`'s combined identity of the sealed state's, the policy's, and
the labeling's identities folded after it.

| Statement | What it states | Class |
| --- | --- | --- |
| `grouping_te_poc`, `grouping_anchor` | The memory objects tile each sealed state | by computation |
| `view_te_poc`, `view_anchor` | The view of each sealed state equals `instance2`'s and `instance3`'s, as sets, in every part; the labeling is of exactly the sealed state's entities | by computation |
| `policy_sealed_te_poc`, `policy_sealed_anchor` | Each policy seal, with the instance's policy, labeling, and need sets, passes; `anchor`'s with its management grant and without it | by computation |
| `policy_seal03_requires_conformance`, and its corollary `policy_seal03_identity` | `Policy.v`'s T5, restated: a policy seal exists only for a sealed state that passes its checks, a grouping that tiles it, a labeling of exactly its entities, and A1 (`Policy.v`'s `validate`) to A6 and A8 on its view; its identity is the combined identity of the four identities | general |
| `policy_sealed03_authorities_permitted` | Under a policy seal, every right that a sealed authority gives is one that the policy's rules allow | general |
| `policy_sealed03_further_permitted` | Each further grant is in the validated view, and the policy allows each of its permissions | general |
| `combined03_identity_injective` | For one sealed state, policy, and labeling, two further identities below 2^64 that give one combined identity are equal | general |
| `policy_seal03_binds_further` | Two policy seals of one sealed state, policy, labeling, and need sets, whose further grants' identities differ, have different identities | general |
| `identity_binds_further_anchor`, and its corollary `anchor_grant_bound` | `anchor`'s two configurations that differ in its management grant alone each seal, and their identities differ | by computation |

`two-guests` and `io-service` have no policy instance in Model 0.3:
`two-guests` has no policy, and `io-service`'s policy declares the
`device` class, which `Policy.v`'s A1 refuses, and the policy layer's
generator takes v2 and v3 scenarios alone.

## The differential check

**The cases.** `model/tools/gen-model03-cases.py` writes, at each build
and never committed, `Model03Cases.v` and its C header from one list:
the four scenarios, as the instances' generator computes them; for each
scenario in turn, each of 85 kinds of targeted defect that applies to
it; and 20 random defects for each scenario, each one field of one
record set to another value, drawn with the seed `0x4d17`.

```text
BE_MODEL03_CASES: groups scenario=4 header=24 resource=48 proposal=28 request=39 domain=68 channel=27 authority=77 random=80
BE_MODEL03_CASES: PASS cases=395 kinds=85 inputs=8 sha256=86ed0fae9e6a
```

So the 395 cases are the 4 instances and 391 seeded changes of them:
311 targeted and 80 random. The page's 4.8 names 365 cases, of 76
kinds, which were the characterization's; the build adds nine kinds,
renames one, and changes one (the commit of the cases gives each), and
one kind drops the proposal's last authority, as 4.8 words it, where
the characterization's dropped the first.

**The two sides.** `model/tests/model03-harness.c`, compiled with the
port's `virt/be/manifest.c` and `virt/be/state.c`, unedited, from the
gate's own copy of the port, by GCC and by Clang with
`model/Makefile`'s warning flags (`-Werror` among them), runs each case
through the runtime's phases as the boot's `seal_config` runs them:
copy the inventory, copy the proposal, validate, seal, derive.
`model/tests/Model03Oracle.v` evaluates the model's `validate` and
`derive` for each case by `vm_compute`, in the C side's encoding, with
the identity computed once.

**The comparison.** `model/tests/compare-model03.py` judges a case an
agreement where both sides refuse and the C's result is the model's
first finding, or both accept with equal derived roots, sealed state,
and identity; and counts apart the two differences by design of the
page's 4.3, each an agreement: `first-finding`, where the C's result is
one of the model's findings but not its first; and `channel-order`,
where both accept, everything but the channels and the identity is
equal, the model's channels are the C's sorted by identifier, and the
model's identity is nonzero and not the C's. Any other difference is a
disagreement, and the gate fails.

**The result.**

```text
BE_MODEL03_DIFFERENTIAL: refused binding=57 channel-rights=30 direct-authority=21 duplicate-resource=10 excess-rights=5 excluded-mapping=25 incomplete=35 inventory-closure=23 overlapping-resource=4 private-owner=10 undeclared-mapping=11 undeclared-shared=17 unsupported=116
BE_MODEL03_DIFFERENTIAL: by-design channel_order=3 first_finding=1
BE_MODEL03_DIFFERENTIAL: PASS cases=395 agree=395 accepted=31 refused=364 gcc_clang_equal=395
```

- The C side refuses each of the 364 at its validate phase. By the C's
  result code: `UNSUPPORTED` 116, `BINDING` 57, `INCOMPLETE` 35,
  `CHANNEL_RIGHTS` 30, `EXCLUDED_MAPPING` 25, `INVENTORY_CLOSURE` 23,
  `DIRECT_AUTHORITY` 21, `UNDECLARED_SHARED` 17, `UNDECLARED_MAPPING`
  11, `DUPLICATE_RESOURCE` 10, `PRIVATE_OWNER` 10, `EXCESS_RIGHTS` 5,
  and `OVERLAPPING_RESOURCE` 4.
- The 31 that both sides accept: the four instances; for each scenario,
  four kinds that both sides accept (`prop-vocab-b`,
  `dom-hart-beyond-count`, `dom-console-1`, `au-guest-read-exec`), 16;
  `anchor/ch-swap` and `io-service/ch-swap`; `anchor/au-drop-last`; and
  eight random cases. `dom-hart-beyond-count`, a VS domain's hart past
  the inventory's hart count, is accepted by both, as the page's Q1
  default and the ledger's C-40 have it.
- `channel_order=3`: `anchor/ch-swap`, `io-service/ch-swap`, and
  `anchor/random-1:channels[0].0=0x7`. In each, the two sealed states
  and their identities differ by the channels' order, and the derived
  mappings do not.
- `first_finding=1`: `te-poc/random-15:requests[2].0=0x7`, a resource
  request's ID set to 7, where the C returns `INVENTORY_CLOSURE` and the
  model's findings are, in its order, `DUPLICATE_RESOURCE`,
  `INVENTORY_CLOSURE`, `EXCLUDED_MAPPING`, `INVENTORY_CLOSURE`,
  `DUPLICATE_RESOURCE`, and `BINDING` (the codes 6, 8, 10, 8, 6, and
  15 of the port's `enum be_check_result`): the kind of case that the
  page's 4.3 describes.
- GCC's and Clang's outputs are equal in all 395 cases.

That is differential agreement on 395 cases, and no more: it says
nothing of an input that the cases do not hold. The page's 4.12 names
what the differential does not compare: more than two VS domains (the
monitor's validator has two). The cases' commit names what is not
written as a case, each for its reason: a count over a bound, which the
C's arrays cannot hold; two checks of the sealed state that an input
meets only after another rule has refused or passed it; and single
parts of four rules that other cases reach, where a refusal's code does
not say which part refused.

## The gate

`model/tests/run-model03.sh` is the last line of `model/Makefile`'s
`proof` target, after `tests/run-concrete.sh`, so `./be model-check`
and the model's evaluator run it. It reads the accepted scripts'
outputs and writes only `build/model/model03/`, which it removes and
makes again at its start. It runs the self-tests of its six tools,
each of which must pass with one case at least, and then its steps:

1. its own copy of the MVP's port, made with the port's two scripts as
   the MVP's build runs them (`bringup/k3-b2/scripts/port.py`, then
   `mvp/tools/port.py`), and checked with the port tool's `--check`;
2. the three generators: the instances, the names, and the cases;
3. the citation check, over `model/proof/Model03*.v` and
   `model/tests/Model03Oracle.v`;
4. the search for an escape, with `tests/run-proofs.sh`'s pattern read
   from that script, in the three generated files and in
   `Model03Oracle.v` (`tests/run-proofs.sh` searches every module under
   `model/proof/`);
5. the modules compiled in the page's order, the generated instances
   before `Model03Facts` and the generated names before
   `Model03Policy`, then `Model03Assumptions`; and `rocq check` of them
   all, with every dependency;
6. the statements' check, `model/tests/check-model03-statements.py`:
   in the eleven proof modules, without their comments and strings, as
   the proof assistant's lexer reads them, each proof a `Theorem`,
   `Lemma`, or `Corollary` that begins its line and is closed by `Qed`,
   and in `Model03Assumptions.v` one report for each, in order, and
   nothing else; then as many reports "Closed under the global context"
   as it counts statements, and nothing else in their output;
7. the differential check: the harness built by GCC and by Clang and
   run, the model's side evaluated, and the comparison, whose PASS line
   must count every case that the cases' generator wrote, each an
   agreement and equal under the two compilers; then `rocq check` of
   the cases and of the model's side, and one closed report for
   `oracle_verdict`;
8. its three PASS lines, the last three lines that it prints.

| Tool | Its self-test |
| --- | ---: |
| `model/tools/gen-model03-instances.py` | 54 cases |
| `model/tools/gen-model03-names.mjs` | 35 cases |
| `model/tools/gen-model03-cases.py` | 25 cases |
| `model/tests/check-model03-citations.py` | 26 cases |
| `model/tests/compare-model03.py` | 23 cases |
| `model/tests/check-model03-statements.py` | 59 cases |

`model/tests/run-model03.sh --self-test`, which the gate does not run,
needs the outputs of a passing run. In a copy, never in the tree, it
seeds one defect for each rule of the script and requires the step that
the rule is of to fail by that rule's message: 78 cases, 15 of them
controls. One control runs the gate itself with its steps replaced by
records of them, so that their order is checked too.

The evidence script, `model/tests/generate-evidence.sh`, gains one
block, before Model 0.2's claim status, so that Model 0.2's PASS line
stays its last. It writes `model03-artifacts.sha256` (the three
generated modules, the assumption reports' log, and the differential's
table), `model03-inputs.sha256` (`two-guests`' and `io-service`'s
scenario files, the port's two scripts, and the gate's own copy of the
port: its manifest, the two ported headers, and the two ported
sources), and `model03-status.txt` (the model's name, and the
differential's counts, marked as not a refinement), and prints
`Beryllium Architecture Model 0.3 evidence: PASS`. `te-poc`'s and
`anchor`'s scenario files, `policy-check.py`, and the layout header are
recorded in the evidence already.

At the build's tip the accepted gates' lines are as they were:

```text
Beryllium security model v1 policy and hart binding proofs: PASS instances=generated
Beryllium Architecture Model 0.2 proofs: PASS
Beryllium MVP input ring proofs: PASS theorems=4 assumptions_closed=4
Beryllium MVP concrete model (stage 1): PASS theorems=26 assumptions_closed=26 citations=100 layout_sha256=954585062acd
BE_MODEL_DIFFERENTIAL: PASS instances=4 mutations=91 three_way=73 two_way=22 comparisons=241
Beryllium Architecture Model 0.2 evidence: PASS
```

As the page's 4.9 names, `tests/run-proofs.sh`'s log lists Model 0.3's
theorems under its heading for Model 0.2, as it lists stage 1's;
nothing compares that list, and its two counts (24 and 22) are of its
own modules' reports.

What the model's gate newly does (the page's section 7, item 4): it
runs the port's two scripts on the accepted sources that they read, and
compiles two of the port's C files for the host. It reads the MVP's
port, its scenario files, and one of its tools
(`mvp/tools/policy-check.py`), and edits none of them.

## The soft limits

| Lane | At the build's tip | Limit |
| --- | ---: | ---: |
| New proof text (`model/proof/Model03*.v`) | 6,359 lines | 7,500 (re-set from 6,000 on 2026-12-04) |
| New tools and tests | 5,652 lines | 6,000 (re-set from 4,000 on 2026-12-04) |
| Lines that two accepted files gain | 37 (`model/Makefile` 1, `model/tests/generate-evidence.sh` 36) | the page's 4.9, line by line |
| Time that the gate adds to `./be model-check` | 143 s and 153 s (two paired runs) | 240 s (re-set from 3 minutes on 2026-12-04) |
| Generated at each build (not counted) | 2,752 lines: the instances 276, the names 58, the cases 1,211 and their C header 1,207 | |

- **Proof text**, by module: `Model03List.v` 356, `Model03Repr.v` 190,
  `Model03Validate.v` 929, `Model03Sound.v` 872, `Model03Derive.v` 724,
  `Model03Machine.v` 1,068, `Model03Order.v` 234, `Model03Facts.v` 268,
  `Model03Stage1.v` 267, `Model03Policy.v` 743, `Model03Claims.v` 449,
  and `Model03Assumptions.v` 259. It passed 6,000 lines with the bundle
  (6,100, the thirteenth commit), and the responsible human re-set the
  limit to 7,500 on 2026-12-04, as that commit's message says.
- **Tools and tests:** the instances' generator 1,095, the names' 701,
  the cases' 839; the citation check 588, the statements' check 646,
  the comparison 357, the harness 153, the model's side 122, and the
  gate 1,151. They passed 4,000 lines with the statements' check (4,501,
  the fifteenth commit), and the responsible human re-set the limit to
  6,000 on 2026-12-04, as that commit's message says.
- The page's 4.11 counted a file that a tool writes at each build as an
  output, and not as proof text; the table follows it.
- **The time** is the plan's measure, "the time that the new modules
  add": the time that the gate adds to `./be model-check`, measured
  at the result (below). It follows the load of the host. Before the
  build's sign-off it had been measured four times, each as a pair of
  runs of `./be model-check`, without the gate and with it, in clean
  clones: 175 s and then 149 s at commits with the trees of the
  build's last two, and 146 s and then 182 s in a rehearsal of these
  gates on a trial of this range, the larger number each time beside
  other work on the host. One of the four was above the plan's 3
  minutes. The responsible human re-set the limit to 240 s on
  2026-12-04, with his sign-off of the build. Nothing was cut to meet
  either limit.

## The gates at the result

As the page's 6.2 has them, from a clean checkout at one exact commit:
the MVP's tool lock; `./be model-check`; the model's evaluator, `./be
evaluate`; and one whole `./mvp/mvp check`. They ran in clean clones of
a commit with the tree of this range's first commit, which holds every
change under `mvp/` (tree `0a0db1c9b16b1da96b2778b2a16fd796df4da4ac`);
the second commit adds this record and the other pages under
`planning/`, and changes nothing else. The first commit's own ID is not
given here: the sign-off that puts it on `main` changes the ID and keeps
the tree. The page confirms the plan's default that `verify` and the
CHERI check are not run again for M17: the build changes no path that
the proofs' records bind, nothing under `mvp/verify/`, and nothing that
the CHERI variant builds.

| Gate | Start (UTC) | End (UTC) | Its line |
| --- | --- | --- | --- |
| The MVP's tool lock, `./mvp/mvp tool-lock check` | 2026-12-04T19:12:31Z | 2026-12-04T19:12:33Z | `BE_MVP_LOCK: PASS roles=33 host_only_skipped=0 closure=259 lock_sha256=7fba0ae202de` |
| `./be model-check` | 2026-12-04T19:14:48Z | 2026-12-04T19:19:25Z | `Beryllium Architecture Model 0.2 evidence: PASS` |
| The model's evaluator, `./be evaluate` | 2026-12-04T19:26:07Z | 2026-12-04T19:30:54Z | `BE_EVALUATION: Model 0.2 rootless evidence PASS` |
| `./mvp/mvp check` | 2026-12-04T19:30:54Z | 2026-12-04T20:32:20Z | `BE_MVP_CHECK: PASS` |

**The time that the gate adds.** Two paired runs of `./be model-check`,
in alternation, each in a clean clone, on 2026-12-04 from 19:12Z to
19:26Z: at the build's sixteenth commit (`74029c08`), the last before
`model/Makefile` calls the gate, and at the gates' tree. They took 134.3
s and 277.6 s, then 124.1 s and 277.3 s, so the gate added 143.3 s and
then 153.2 s. Other work ran on the host's other CPUs meanwhile. Both
are within the 240 s that the limit now allows ("The soft limits").

## The review

The result's texts had one review round, by an independent reviewer on
another model family than their writers', read-only, before the
build's sign-off. It read a trial of this range's two commits over the
build's last commit as it then stood, with each fact that did not yet
exist left open (the build's signed commit, the gates, the time), and
a copy of the gate's outputs at that commit. It compared the ledger's
five changes with the page's 4.10 word for word, in the source and in
the rendering, and found no difference, and no other row changed; it
found no phrasing that the claim's page forbids, and no sentence that
says more of the monitor's code than the build shows. It reported
eleven findings, none a blocker:

| # | Severity | Finding | Answer |
| --- | --- | --- | --- |
| 1 | major | This record gave the validator's forty rules all 72 `reads` and 50 `port` comments of `Model03Validate.v`; the rules carry 53 and 43 | The counts are given by what cites ("Model 0.3's statements") |
| 2 | major | The guide, and C-59's note for the gate, placed Model 0.3's gate last in `./be model-check`; the policy layer's differential check and the evidence script follow it | Both corrected |
| 3 | major | C-59's evidence left out `Model03List.v`, which holds 21 of the 220 statements | An entry of its own |
| 4 | minor | C-59's note called all 38 statements of `Model03Machine.v` statements of states | Corrected |
| 5 | minor | "twelve new proof modules", beside "the eleven proof modules" | "twelve new modules" |
| 6 | minor | The disclosure's section 29 named "the session of sections 26 to 28", each of which names two | Named by its date |
| 7 | minor | Section 29 had each fix folded into the commit that it corrects; the statements' check is a commit of its own | Said so |
| 8 | minor | The guide's account of the search for an escape left out the differential check's model side | Added |
| 9 | nit | Open item 171's "commits of M17's build" | "the last commit" |
| 10 | nit | The gates' table had two cells in a row while its facts were open | Checked in the filled page |
| 11 | nit | The glossary gave one commit for Revision 6 and for M16's design | Both given |

The owner session checked each against the tree and took all eleven;
the texts did not go back to the reviewer. The reviewer could not
judge the facts that were still open, who did what, or anything that
runs: the gates above were run afterwards, and the owner session
checked the texts again with every fact in place.

## What is not shown

In the words of the page's 4.10 and the plan's section 9:

- **The C is not proved.** Model 0.3 is an abstract model, and every
  statement in it is about that model. The monitor's validator is not
  proved, and the monitor does not refine the model. Its conformance to
  the model is by agreement on the 395 cases compared, and not by
  proof; nothing is said of an input that the cases do not hold.
- **No unit, master, or device.** Nothing in Model 0.3 models a unit, a
  master, or a device's registers, in any configuration. `io-service`
  is an instance by its core inventory and proposal alone, and the
  leaves that its owner's root holds for the unit's registers are
  outside Model 0.3.
- **No mapping that changes, and no board.** Model 0.3 is of the
  configuration that is sealed at boot and of each hart's one entry. It
  has no switch, no pause, and no termination. Nothing of it ran on a
  hart or on a board.
- **Facts of four instances.** The instances' facts are by computation,
  and not theorems about every configuration. The generators are
  trusted to pass on what the MVP's generator and the policy layer's
  `translate` compute.
- **The identities name, and do not measure.** The further grants'
  identity is a fold into 64 bits; of it, as of `Policy.v`'s own
  identities, only determinism is claimed. What is proved is that the
  step from it to the combined identity loses nothing, and that
  `anchor`'s two configurations seal to two identities. The names'
  other inputs, each memory object's extent and each channel object's
  storage object, are held by no identity: the grouping that they give
  is checked to tile the sealed state.
- **Where the C's tables refuse.** The walk of a derived root gives a
  value where `be_mvp_core_gstage` refuses (a root without exactly one
  window, a page whose frame is not 4 KiB, more pages than the MVP
  holds, one frame at two GPAs): `walked_leaf_authority` is of leaves
  alone, and the walks' equalities are of two derivations.
- **A failure, by design.** Model 0.3's failure keeps every field but
  the phase, as Model 0.2's failed state keeps its evidence; the C's
  failure also clears what it derived and, before sealing, its
  canonical state. A failed machine refuses every access, so no access
  tells the two apart.

## What M17 leaves to later plans

As the page's 4.12 and the plan's section 9 name them, and as U-13 now
says; Model 0.3 claims nothing of any of them:

- **The units and the `device` class**, with `io-service`'s policy
  instance, which waits with them: left to the units' plan.
- **The management operations** (`pause`, `terminate`): Model 0.3 holds
  `anchor`'s management grant only as the policy bridge's further
  input; stage 1 models the operations for its two instances, and Model
  0.3 does not derive stage 1's management grants.
- **Stage 1's prepare step** stays one abstract step: no derivation is
  made inside it.
- **Revision 4's objects:** the profile, the shared region, the
  descriptor, and the firmware call.
- **A switch between VS domains on a hart, and any operation that
  changes a mapping after sealing:** MVP 2.0's step (4), under a plan
  of its own.
- **Stage-1 instances of `two-guests` and `io-service`.**
- **More than two VS domains against a C.**
- Of Model 0.2's obligations, the parts that the narrowings leave
  without a counterpart: a refused switch, and an access without a
  valid running context.

## Departures and readings for review

Each is told in the commit message that it bears on, or here for the
first time. The result's sign-off accepts each, or sends it back.

1. **The citation check passes from the second commit on**, where the
   page's exit for M17-3a has it pass at the first: two of the port's
   rules can be cited only by the derivation, which the page puts in
   M17-3b.
2. **More cases than the page's.** The page's 4.8 decides 365 cases,
   281 of them targeted defects, of 76 kinds, which were the
   characterization's. The build has 395, 311 of them targeted, of 85
   kinds: the build's review found rules of the C validator that no
   case reached first, and kinds that missed the rule of their names;
   nine kinds were added, one renamed, and one changed.
3. **Six files under `model/tests/`**, where the page's 4.1 lists
   five: the statements' check, which the gate's step 6 uses, came
   with the build's review.
4. **A fifth difference by design**, from the monitor's runtime and
   not from its validator: after a failure Model 0.3's machine keeps
   every field but its phase, where the runtime clears its derivation
   and, before sealing, its canonical state and its identities ("What
   is not shown").
5. **A VS domain's number** is its position in the C's enumeration,
   where the monitor's configuration writes the member by name; the
   two agree on today's header. A guest-code window's rights are
   written in the instances' generator, since a version-1 scenario
   states none.
6. **"Binds"**, of `anchor`'s management grant, is used in the proved
   form ("The bridges"): the step from the further grants' identity to
   the combined identity loses nothing, and `anchor`'s two
   configurations seal to two identities. The page's fallback sentence
   is therefore not added to C-60.
7. **The walk gives a value where the C refuses** ("What is not
   shown").
8. **What the comparison compares.** The sealed state's header fields
   and the saved states are compared through the identity alone; in
   the three cases that differ by the channels' order they are not
   compared.
9. **The gate does more than the page's eight steps** (its tools'
   self-tests first; `rocq check` of the differential check's own
   modules; every dependency checked), and takes longer than the page
   projected.
10. **`au-duplicate`.** The C refuses a repeated authority by its
    check of two authorities on one frame, before the rule of strictly
    increasing authorities that the case is named for; the model's
    first finding is the named rule's, with the same code, and the
    case agrees.
11. **One name lookup on the network** was made by a coding sub-agent
    while it tried its own isolation of a run during the build;
    nothing was fetched, and that package's heavy runs of `./be
    model-check` then used the loopback alone.
12. **The ledger's evidence entries.** The page's 4.10 fixes each new
    row's claim, non-claim, and methods; the ledger's form also needs
    each row's evidence entries, with their notes, which the page does
    not word. The plan's stop 6 is read as not reaching them.
13. **"is the generated policy instance's"** (C-60) is read as the
    equality of the two views as sets, in every part, which is what
    `view_te_poc` and `view_anchor` state.
14. **The ledger's rendering** opens with the tool's own sentence,
    that it maps each claim of the MVP claim. C-59 to C-61 are not
    claims of that page, and their own words begin "After MVP 1.0
    (M17):". The tool is not changed.
15. **The disclosure's section 26** says that the build writes its
    modules and tools afresh. Most of them began as the
    characterization's files, which the plan's rule 6 and the page's
    6.1 allow; the disclosure's section 29 says which kinds of file
    began so.
16. **The gates of record are at the result alone.** No whole
    `./mvp/mvp check` of record was run on the build's range, which
    changes nothing under `mvp/`; and M17-3f's exit names the model's
    evaluator and the gate's time, which the gates at the result
    record.
17. **Open items 171 and 172** of the MVP README: the ledger's commits
    check does not reach rows that cite this line's commits, and the
    model's evidence script does not hash Model 0.3's pages.
18. **The limit for the gate's time** is 240 s, where the plan has 3
    minutes: the responsible human re-set it on 2026-12-04, with his
    sign-off of the build ("The soft limits").
