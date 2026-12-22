<!-- SPDX-License-Identifier: GPL-3.0-only -->
<!-- Copyright (C) 2026 James Morris <jmorris@namei.org> -->

# MVP 2.0 milestone M22 specifications: the decision functions' contracts, and their relations to the models

This page is M22-R4, the specifications that section 4.5 of the
[M22 plan](mvp-m22-plan.md) sets. It states, in prose with a formal
reading for each statement, the per-call contracts of M22's three stage-2
targets, T1 to T3, and their relations to the project's Rocq models: for
T1 and T2, the relation to stage 1's function, its theorem, and the
refinement corollary of S3-C.4's relational target; for T3, the relation
to the lifecycle model's decision, in form (a) of the plan's 4.3. Bare
section numbers (4.3) are the plan's, "M18 design 4.4" names the M18
design's, and this page's own are §1 to §11.

Stage 3 is left on the responsible human's decision of 2026-12-22 at the
plan's stop 5, recorded in the plan's review packet in the project's
internal records. It adds T4 and T5 to what M22 leaves, beside section
4.7's list; with them go section 4.4, stage 3's bar, and their rows of
sections 4.2 and 4.8, and this page, section 4.5's, states no contract of
T4 or T5. His answer was `m22 isa: no stage 3`.

**Status.** Proposed by the commit that adds this page, on the public
development line, where each commit is prepared unsigned and the
responsible human signs it off and pushes it. It is accepted by the
sign-off of that commit, the responsible human its reviewer of record
(section 8, M22-3), and frozen by hash: its SHA-256 is recorded in the
design and in every result's header. Proof drafting starts against the
frozen hash; "a change re-freezes it, and runs again every result that
cites it" (4.5).

**How it was drafted.** Under D22, which section 12 takes for M22: "M8's
specifications are drafted from the plans and the claim, not from the C,
frozen by hash before proof drafting, and the human is their reviewer of
record". Its sources (§11) are the plans, the M16 and M18 designs,
security model v1, M8's specifications, the claim, and the models under
`model/`, at the signed public `main` `a7882634`. Its drafter did not open
`mvp/src/mvp-sbi.c`, `mvp/src/mvp.h`, `mvp/src/mvp-trap.S`, or any file
under `mvp/src`, `mvp/tests`, or `mvp/verify`. Two exceptions are
recorded: the fact sheet (§11), whose "type and layout readings" hold "no
behavioural clause" (4.5); and the owner's account, the owner session's
account of the C at `a7882634` in eight facts, F1 to F8, given without
the C's text on the responsible human's answer to stop 4 and recorded in the
M22 plan's review packet in the project's internal records (§6's departure;
§11). No clause of a contract rests on the
relations' targets, stage 1's functions and the lifecycle model's
`decide`: of stage 1, "the model is an abstraction read from the sources
by symbol, not a refinement" (U-18, as the plan's 3.3 quotes it).

**The second reader.** Once frozen, each statement is compared by a second
reader, who did not draft it, with the target's contract comment and its
callers' checks; "a disagreement is stop 4, never a silent edit" (4.5).
Each clause to compare carries a mark, **[SR-n]**; §9 lists them. Where
this page and the C disagree, stop 2 or stop 4 applies, and this page is
edited to match the C only on the responsible human's word, as on stop
4's answer (§6).

## §1 Notation

- **Values.** N, the natural numbers. A `be_u64` (`unsigned long`, of 8
  bytes) holds a value in [0, 2^64), read as that value in N. T1's result
  is an `int`; T2's and T3's are `long`s, and a negative one, an SBI error,
  is read modulo 2^64 where it is related to a word of stage 1. For a
  `be_u64` x, `bits(x)` is the set {i < 64 : bit i of x is 1}. A range
  `p[0 .. n − 1]` is exactly the `p[i]` with i ∈ N and i < n: none at
  n = 0, where no element is read, and p may still be asked to be valid
  and non-null **[SR-13, SR-17]**.
- **Calls.** For a target f, σ is the C state of a call of f: "the
  function's arguments and the objects that they point to" (4.3). `σ.x` is
  argument x; `*p` the object that a pointer p points to; `p[i]` its
  element i. `exec f σ ⇓ (σ', v)` holds when an execution of f from σ is
  defined, terminates, and ends in the state σ' with the result v, in the
  semantics of restricted C that the design names (rule 7; section 6,
  decision 4). No statement here depends on which semantics that is.
- **Contracts.** A contract C of f gives a precondition `Pre_C(σ)`, a
  result `Post_C(σ, σ', v)`, and a footprint: a read set `R_C` and a
  write set `W_C`, of objects that exist before the call, with their
  subobjects. It holds of f (4.3, its first bullet) when, for every σ with
  `Pre_C(σ)`, in any memory that holds σ's objects among others:
  `Total(f, σ)`; each `exec f σ ⇓ (σ', v)` has `Post_C(σ, σ', v)` and
  `frame(σ, σ', W_C)`; throughout each execution, every read of an object
  that exists before the call is of `R_C` and every write, of an unchanged
  value too, is to `W_C` (it "writes only its footprint", 4.3), storage
  that it makes for itself being in neither; and v and the values that f
  writes are functions of the arguments and the values in `R_C` alone. So
  an object of `W_C` outside `R_C` (T1's `*out`) is never read **[SR-18]**.
  `Total(f, σ)`: an execution of f from σ exists, and each is defined and
  terminates with a result. `frame(σ, σ', W)`: each object outside W, of
  σ or not, holds at return the value that it held at the call.
- **Relations.** `R(σ, m)` relates a call to an input m of a model
  function F; `R-out` relates the call's result, and its output object
  where it writes one, to F's result. F is pure: its next state is its
  input, with its result. **The relation's theorem** (4.3, its second
  bullet): `∀ σ m. R(σ, m) ⇒ ∀ σ' v. exec f σ ⇓ (σ', v) ⇒
  R-out(σ', v, F(m))`; for T3, its antecedent holds R3's hypotheses H
  too, and R3-P relates the calls that check 2 refuses (§7).
- **The refinement corollary** (4.3, its third bullet), for T1 and T2,
  states S3-C.4's relational target in the plan's words (3.1; S3-C.4's
  own sentence holds a word of the claim's forbidden list): "for every
  concrete state related by `R` to a model state, that terminating defined
  execution of the exact function in the tree preserves the stated frame,
  returns the model's result, and leaves a state related by `R` to the
  model's next state". Formally:
  `∀ σ m. R(σ, m) ⇒ Pre_C(σ) ∧ Total(f, σ) ∧ ∀ σ' v. exec f σ ⇓ (σ', v)
  ⇒ frame(σ, σ', W_C) ∧ R(σ', m) ∧ R-out(σ', v, F(m))` **[SR-18]**.
  Where it closes, that function's result is refinement under S3-C.4's
  relational target, of that function alone (M22-R7). Where the contract
  and the relation close and it does not, the result is a contract proof,
  with what the corollary lacks named as an assumption (4.3); 4.8 requires
  the corollary, so that is stop 17, and the assumption narrows M22's
  result only on the responsible human's word there.
- **Names.** The targets' declarations, their types' members, and the
  macros' values are the fact sheet's (§11), at `a7882634`; the other C
  symbols and the extension's ID are those of the plans and designs cited,
  but §8's test switch, which is the owner's account's (F8). Stage 1's
  names are those of `model/proof/Concrete.v`, the lifecycle model's those
  of `model/proof/LifecycleModel.v`; `decide` here is always the lifecycle
  model's (its line 520), never `Policy.v`'s (its line 402).

## §2 T1, the denial decision: its contract, C1

T1 is `be_mvp_denial_decide` with its four static helpers (4.2). **Its
contract is section 4 of M8's specifications, "Leaf A: the contract of
`be_mvp_denial_decide` and its helpers", in Revision 1 as frozen**: SHA-256
`aeb75682f4c300b44f98c3ba3710e6f7142ed686a597bec3bf8a484c69693b8b`, kept on
the public line as `mvp/verify/specification-93a8d136.md`, which the
target digests pin. Its sections 4.1 to 4.6, [R1-1] to [R1-3] among them,
are C1 as they stand. The planning page on `main`,
`planning/mvp-m8-specifications.md`, holds the same section 4, with
acceptance lines added after the freeze. This page restates none of it. A
change to C1 is a revision of this page, and re-freezes it (4.5).

| C1's part, as R1 uses it | M8's clause |
| --- | --- |
| `GPA`, `HTINST_OK`, `INSIDE`, `PAGE`, `W`, `ACCESS_FAULT`, `VSTVEC_MODE`, `SPV`, `SPVP`, `GVA` | 4.1 |
| `Entry(state, map, leaves, record)`, its conditions E1 to E7, and `KIND` | 4.2 |
| `Pre_C1`, the preconditions | 4.3 |
| `Post_C1`: the result, `1` iff `Entry`; `out` on 1 and on 0 | 4.4 |
| `W_C1 = {*out}`; `R_C1`, the four inputs | 4.4, "Frame" and "Determinism and purity" |
| The helpers' contracts | 4.5 |

M8's "The function writes `*out` and nothing else; it reads no object but
the four inputs" (its 4.4) holds throughout the execution (§1): `out`'s prior
contents are never read, and C1's own clauses read the same **[SR-2, SR-18]**.

M8's 4.1 writes the record's fields in `GPA` as `record.htval` and
`record.stval`, and its 4.2 and 4.4 write `record.frame.htval` and
`record.frame.stval`. `htval` and `stval` are members of `record.frame`
alone, a `struct be_r4_frame`, so M8's `record.htval` and `record.stval`
name `record.frame.htval` and `record.frame.stval` **[SR-1]**.

C1 binds T1 in each compile context of its unit that the inventory lists
for it (M22-R3). Its declaration, the same in the plain form and the
`restart` form (fact sheet, section 1): `int be_mvp_denial_decide(const
struct be_mvp_state *state, const struct be_mvp_gstage_map *map, const
struct be_mvp_gstage_leaves *leaves, const struct be_mvp_exit *record,
struct be_mvp_denial *out);`. Of `remap`'s images, the M16 design's 6.3:
"The denial decision is given another state's leaves through its existing
argument; its contract speaks of its inputs' values alone."

**[SR-2]** C1, at the baseline, against `mvp.h`'s contract of T1 and its
callers' checks (the M1 plan places T1 "beside `be_mvp_handle_exit`").

## §3 R1: T1 to stage 1's `denial_decide`

Stage 1's `denial_decide (accept : bool) (w : walked) (e : exit_rec) :
option denial` (`Concrete.v`, line 934) is read by symbol from
`be_mvp_denial_decide`.

**R1(σ, (a, w, e))** holds iff all of:

| | Condition |
| --- | --- |
| R1.1 | `Pre_C1(σ)`: R1's domain lies within C1's precondition (M8's 4.3), so that R1-C's first conjunct holds by construction |
| R1.2 | `a = true` iff `state.accept_denial = 1` (E1); stage 1's caller, `exit_decide`, passes `accept_denial =? 1` |
| R1.3 | `map_gpa w = map.gpa_base` and `map_size w = map.size` |
| R1.4 | `map_leaves w` lists `leaves.page[0]`, `leaves.page[1]`, and `leaves.page[2]` in their order (`BE_MVP_PAGES_MAX` is 3), page p as `mk_leaf p.gpa p.bytes p.pte` |
| R1.5 | Of `e`: `ex_scause = record.frame.scause`, `ex_hstatus = record.hstatus`, `ex_htval = record.frame.htval`, `ex_htinst = record.htinst`, `ex_stval = record.frame.stval`, `ex_sepc = record.frame.sepc`, `ex_vsstatus = record.vsstatus`, `ex_vstvec = record.frame.vstvec`, `ex_time = record.time`. `ex_a7`, `ex_a6`, `ex_a0`, `ex_a1`, and `ex_line`, which `denial_decide` does not read, are any values |

**R1-out(σ', v, r)**, for `r : option denial`:

- `r = Some dn`: `v = 1`, and the fields of `out` in σ' equal `dn`'s:
  `cause = dn_cause`, `kind = dn_kind`, `gpa = dn_gpa`, `htval = dn_htval`,
  `htinst = dn_htinst`, `stval = dn_stval`, `sepc = dn_sepc`,
  `vsstatus = dn_vsstatus`, `vstvec = dn_vstvec`, `time = dn_time`,
  `inject_vscause = dn_inject_vscause`, `inject_vstval = dn_inject_vstval`,
  `inject_vsepc = dn_inject_vsepc`, `inject_vsstatus = dn_inject_vsstatus`,
  and `resume_pc = dn_resume_pc`, `struct be_mvp_denial`'s fifteen members;
- `r = None`: `v = 0`, and every field of `out` in σ' is 0: "T1 writes
  `*out` when it refuses, where stage 1's function returns `None`" (4.3).

**R1-T, the relation's theorem.** `∀ σ m. R1(σ, m) ⇒ ∀ σ' v.
exec T1 σ ⇓ (σ', v) ⇒ R1-out(σ', v, denial_decide m)`: for every call
whose inputs are related to stage 1's, T1's result and `*out` are stage
1's function's result.

**R1-C, the refinement corollary.** `∀ σ m. R1(σ, m) ⇒ Pre_C1(σ) ∧
Total(T1, σ) ∧ ∀ σ' v. exec T1 σ ⇓ (σ', v) ⇒ frame(σ, σ', {*out}) ∧
R1(σ', m) ∧ R1-out(σ', v, denial_decide m)` **[SR-18]**. The model's next
state is its input with `denial_decide m`: σ' is related to it by R1, of
the inputs that the frame keeps, and by R1-out, of the output object and
the result.

**What R1 does with what one side has and the other has not** (section 6,
decision 5): a `map` of size 0, a wrapping range, and an invalid or
aliasing pointer are outside R1, as outside C1's precondition ([R1-2]);
stage 1 refuses a map of size 0, and C1 states no result for it.
`state`'s other fields, and `record`'s fields that R1.5 does not name, are
free. A page of `leaves` with zero bytes is absent on both sides (M8's
`PAGE`; stage 1's `inside`). Each field that R1 names is a `be_u64`,
related to its value in N. R1 asserts none of stage 1's theorems of
`remap`'s or `restart`'s images, of which stage 1 is not asserted (the
M16 design's 6.3; the M18 design's 4.12): R1-T and R1-C are about two
functions, per call, in each compile context that the inventory lists.

## §4 T2, the plain management decision: its contract, C2

T2 is `be_mvp_mgmt_decide` without `BE_MVP_RESTART` (4.2): "A pure function
in the SBI core, `be_mvp_mgmt_decide`, over the sealed manifest's grants,
the requester, the FID, the target, and the target's state, answering
deliver or a result code" (the M2 plan's Q14). Sources: the M2 plan's Q3,
Q9, Q10 (its `no-grant-check` image), Q14, and "The management
extension"; P6 of M8's specifications; the M18 plan's F10; the M18
design's 4.4 and 4.5; security model v1's Part 6 (item 6), R1.2, and R1.4
(Instance 3).

### §4.1 Definitions

- **VS domains**: `0 .. ND − 1`, with `ND = BE_MVP_DOMAINS`, `2UL`.
- **Inputs**, by T2's declaration (fact sheet, section 1): `long
  be_mvp_mgmt_decide(const struct be_mvp_mgmt_grant *grants, be_u64
  count, be_u64 requester, be_u64 fid, be_u64 target, enum
  be_mvp_target_state state);`. A grant record, `struct
  be_mvp_mgmt_grant`, has three `be_u64` members: `from`, `to`, and
  `permissions`.
- **Functions**: `PAUSE` and `TERMINATE`, FIDs 0 and 1 of the extension
  `0x08004245` (the M2 plan's Q3): `BE_MVP_SBI_MGMT_PAUSE` (0) and
  `BE_MVP_SBI_MGMT_TERMINATE` (1).
- **Permissions**: `perm(PAUSE)` and `perm(TERMINATE)`, a grant record's
  bits for the `domain` permissions `pause` and `terminate` (the M2 plan's
  grants): `BE_MVP_MGMT_PAUSE` (1) and `BE_MVP_MGMT_TERMINATE` (2).
- **The target's state**: `RUNNING`, `PAUSED`, `TERMINATED`, `SHUTDOWN`, or
  `PENDING`, for a target that, as hart 0 tracks it, runs, is paused, is
  terminated, has shut down, or has a request pending (the M2 plan, "The
  management extension"): `BE_MVP_TARGET_RUNNING` (0) to
  `BE_MVP_TARGET_PENDING` (4), in that order.
- **`GRANTED(r, t, f)`** holds iff some record g of `grants[0 .. count − 1]`
  has `g.from = r`, `g.to = t`, and `perm(f)` set in `g.permissions`.
- **Answers**: `DELIVER`, `BE_MVP_MGMT_DELIVER` (`1L`); and the SBI errors
  `SBI_ERR_INVALID_PARAM`, `SBI_ERR_DENIED`, and `SBI_ERR_INVALID_STATE`
  (the M2 plan's Q3), whose C names add the prefix `BE_MVP_`: `-3L`,
  `-4L`, and `-10L`.

### §4.2 Preconditions

| | Condition | Source |
| --- | --- | --- |
| P2.1 | `grants` is a valid, non-null pointer to `count` complete grant records, at `count = 0` too, where no record is read; and `count ≤ BE_MVP_MGMT_GRANTS_MAX`, `4UL` | this page's choice (section 6, decision 5); no declaration ties `count` to the macro. **[SR-13]** |
| P2.2 | `requester < ND` | the requester is a VS domain, named by its ring: "The reader attributes it to the region's writer" (Revision 4's I23). **[SR-5]** |
| P2.3 | `fid ∈ {PAUSE, TERMINATE}` | the plans answer any other function before the call: "Any other FID is answered `SBI_ERR_NOT_SUPPORTED` on the hart without a request" (the M2 plan). **[SR-3]** |
| P2.4 | `state` is one of its five values, 0 to 4 | §4.1. **[SR-5]** |

C2 asks nothing more of the records **[SR-4]**: T2 answers by `ANSWER2`
for any records. In the M2 plan's `no-grant-check` image, where "Hart 0
delivers every well-formed request", its caller passes one record, from
the requester to the target with `BE_MVP_MGMT_PAUSE |
BE_MVP_MGMT_TERMINATE`, and `count = 1`; its `target` is unchecked, so
that the record can name the requester itself, or a target at or above
`ND` (the owner's account, F6). `target`, and a grant's permission bits
beyond `perm(f)`, on which `GRANTED` does not depend, take any value
**[SR-5]**.

### §4.3 Result and postconditions

- **Result.** `Post_C2(σ, σ', v)` is `v = ANSWER2(σ)`, the first row that
  applies ("Each call meets the first that applies", and "The decision
  function makes checks 3 and 4 in that order, as `be_mvp_mgmt_decide`
  does today": the M18 design's 4.4). **[SR-5]**

| # | When | `ANSWER2` | Source |
| --- | --- | --- | --- |
| 1 | `target ≥ ND` | `SBI_ERR_INVALID_PARAM` | "an unknown target is `SBI_ERR_INVALID_PARAM`" (the M2 plan); its Q9 answers the host's `pause 2` so, where the host holds no grant on target 2 |
| 2 | `¬GRANTED(requester, target, fid)` | `SBI_ERR_DENIED` | "a target without a grant from the requester for that FID, the requester itself included, is `SBI_ERR_DENIED`" (the M2 plan): a target equal to the requester is here, unless a record names the requester to itself, as the `no-grant-check` image's one record can; the state then answers, and for such a request the caller passes `PENDING` (the owner's account, F6) **[SR-20]** |
| 3 | `state = RUNNING` | `DELIVER` | "otherwise the request is delivered" (the M2 plan) |
| 4 | `state = PAUSED` and `fid = TERMINATE` | `DELIVER` | the same |
| 5 | `state = PAUSED` and `fid = PAUSE` | `SBI_ERR_INVALID_STATE` | "`pause` on a paused target" (the M2 plan) |
| 6 | `state ∈ {TERMINATED, SHUTDOWN, PENDING}` | `SBI_ERR_INVALID_STATE` | "a target that is terminated, has shut down, or has a request pending" (the M2 plan) |

- **Frame.** `W_C2 = ∅`: T2 writes no object that exists before the call.
  `R_C2`: the records `grants[0 .. count − 1]` **[SR-5]**.
- **Runtime errors.** Under the precondition, no undefined behaviour: all
  accesses respect the footprint, and every operation is defined in the
  design's semantics (rule 7). T2 terminates **[SR-5]**.
- **Determinism and purity.** v is a function of the arguments' and the
  records' values alone (the M2 plan's Q14; the M18 plan's F10) **[SR-5]**.

Formally, `Pre_C2 ≜ P2.1 ∧ P2.2 ∧ P2.3 ∧ P2.4`;
`Post_C2(σ, σ', v) ≜ v = ANSWER2(σ)`; `W_C2 = ∅`.

## §5 R2: T2 to stage 1's `mgmt_decide`

Stage 1's `mgmt_decide (grants : list mgmt_grant) (requester fid target :
N) (state : target_state) : N` (`Concrete.v`, line 1011) is read by symbol
from `be_mvp_mgmt_decide`, "for pause and terminate alone" (the plan's
3.3).

**R2(σ, (g, r, f, t, s))** holds iff all of:

| | Condition |
| --- | --- |
| R2.1 | `Pre_C2(σ)` |
| R2.2 | `g` lists `grants[0 .. count − 1]` in their order, record x as `mk_mgmt_grant x.from x.to x.permissions` |
| R2.3 | `r = requester`, `f = fid`, and `t = target` |
| R2.4 | `s` is `TRunning`, `TPaused`, `TTerminated`, `TShutdown`, or `TPending` as `state` is `RUNNING`, `PAUSED`, `TERMINATED`, `SHUTDOWN`, or `PENDING` |
| R2.5 | Stage 1's own bounds, which its `granted` reads (`Concrete.v`, line 996): `count ≤ 4` and `requester < 2`, which P2.1 and P2.2 give |

**R2-out(v, w)** ≜ `v ∈ {DELIVER, SBI_ERR_INVALID_PARAM, SBI_ERR_DENIED,
SBI_ERR_INVALID_STATE}` and `w = v mod 2^64`: stage 1's `mgmt_deliver` is
1, and its `sbi_invalid_param`, `sbi_denied`, and `sbi_invalid_state` are
`2^64 − 3`, `2^64 − 4`, and `2^64 − 10` **[SR-5]**.

**R2-T.** `∀ σ m. R2(σ, m) ⇒ ∀ σ' v. exec T2 σ ⇓ (σ', v) ⇒
R2-out(v, mgmt_decide m)`.

**R2-C.** `∀ σ m. R2(σ, m) ⇒ Pre_C2(σ) ∧ Total(T2, σ) ∧ ∀ σ' v.
exec T2 σ ⇓ (σ', v) ⇒ frame(σ, σ', ∅) ∧ R2(σ', m) ∧
R2-out(v, mgmt_decide m)` **[SR-18]**.

**What R2 does with what one side has and the other has not.** Stage 1
reads a grant's pause permission as the value 1 and its terminate
permission as 2, `PAUSE` as 0, `TERMINATE` as 1, and a target at or above
2 as unknown: the fact sheet's values are the same (§4.1). Stage 1's
caller, `handle_mgmt`, passes pause or terminate alone, so P2.3 leaves out
no function value that stage 1 passes. R2.4 relates the states by name;
which value the C's caller passes is that caller's correspondence (§8).
Stage 1's `granted` (line 996) is an `existsb` over the records as given,
within `length ≤ 4` and `requester < 2`, and assumes no validation of
them: R2, as C2, asks none of the records **[SR-4]**.

## §6 T3, the management decision's `restart` form: its contract, C3

T3 is `be_mvp_mgmt_decide` under `BE_MVP_RESTART` (4.2), in `restart`'s
images, stated from the M18 design's 4.4 to 4.8 and security model v1's
Revision 7, with the design's 4.1 for the target phases, "never from
`mvp/src/mvp.h`" (4.3). "The decision function makes checks 3 and 4 in
that order, as `be_mvp_mgmt_decide` does today; `domain_request` makes
check 2 and the staleness of check 4 before it." (M18 design 4.4.) It
"stays pure, and reads only its arguments" (M18 design 4.6). Sources
also: M18 design 5.3, rows 6, 7, 11 to 15, and 21, as cases; Revision
7's Terms, R7.1, I49 (c), (d), I51 (a), (b), (e), R7.4, R7.5, and R7.6,
Parts 2 to 6.

**A departure from that sentence**, on the responsible human's answer to
stop 4, `stop 4: follow the code` (2026-12-22) **[SR-20]**. At
`a7882634`, T3 makes check 2 itself, before it reads any grant, binding,
attribute, or state (rows I.1 and I.2; P3.2), and a stale notification
with no bits reaches T3 as `STALE` (P3.3); the caller judges the
staleness of every other request. This page follows the code, by the
owner's account (F1, F3). The design's text is not edited, and the
quotation above stays as it is.

### §6.1 Definitions

- **VS domains**: `0 .. ND − 1`, as in §4.1.
- **Inputs** (M18 design 4.6), by T3's declaration (fact sheet, section
  1): T2's six parameters, then `be_u64 restartable`, `const struct
  be_mvp_notify_binding *bindings`, `be_u64 binding_count`, and `be_u64
  bits`; its result a `long`.
- **Functions** (M18 design 4.4's table): `PAUSE`, `TERMINATE`, `RESUME`,
  `RESTART`, and `NOTIFY`, FIDs 0 to 4, `BE_MVP_SBI_MGMT_PAUSE` (0) to
  `BE_MVP_SBI_MGMT_NOTIFY` (4); and `OWN`, the requester's own restart: "A
  system reset of type cold reboot with reason none, from a restartable VS
  domain, is its own restart request" (M18 design 4.4), a warm one taken
  as cold (its table, row 4). A call presents `OWN` by its function value
  alone: `fid` is `BE_MVP_MGMT_REBOOT | BE_MVP_SRST_TYPE_COLD_REBOOT` or
  `BE_MVP_MGMT_REBOOT | BE_MVP_SRST_TYPE_WARM_REBOOT`, `0x101` or `0x102`,
  the values for which `BE_MVP_MGMT_IS_REBOOT(fid)` holds.
- **Permissions** (M18 design 4.5; R7.6, Part 2): a grant's bits for
  `pause`, `terminate`, `enter`, and `restart`: `BE_MVP_MGMT_PAUSE` (1),
  `BE_MVP_MGMT_TERMINATE` (2), `BE_MVP_MGMT_ENTER` (4), and
  `BE_MVP_MGMT_RESTART` (8). `perm(PAUSE) = pause`, `perm(TERMINATE) =
  terminate`, `perm(RESUME) = enter` ("`enter` grants a resume of a paused
  VS domain"), and `perm(RESTART) = restart`.
- **A binding** (M18 design 4.5) names a sender and a receiver, with "the
  bits that the sender may set, a 64-bit mask, not zero", and, "on a
  binding from a restartable VS domain, one restart bit outside that
  mask", which is optional: its 5.3, row 21, is "A test scenario whose
  binding from VS domain 1 has no restart bit". Its record, `struct
  be_mvp_notify_binding`, has four `be_u64` members, `from`, `to`, `bits`,
  and `restart`; no declaration gives the last two's layout, and this page
  reads `bits(bits)` as the mask's bit numbers, and `restart` as `0` where
  the binding has no restart bit, and else as a word whose one set bit is
  the restart bit (M18 design 4.5; 4.7) **[SR-14]**.
- **The restart attribute**: `RESTARTABLE(d)` iff `d ∈ bits(restartable)`,
  "the mask of restartable VS domains (bit d for each restartable VS domain
  d)", the plan's 3.4 convention, a layout alone and no behavioural
  premise **[SR-15]**; the M18 design's 4.6 calls it "the requester's
  restart attribute (for its own reboot)".
- **The target's state**, as hart 0 tracks it: `RUNNING`, `PAUSED`,
  `TERMINATED`, `STOPPED` (shut down), `INVOLVED` (a request pending on
  it, its own answer awaited, or a restart's notice in flight to it: M18
  design 4.4, check 4; 4.7), or `RESTARTING` (from hart 0's decision to
  restart it until hart 0 takes its report: M18 design 4.1; 4.8); and
  `STALE`, which the caller passes for a stale notification with no bits
  (P3.3; the owner's account, F3). By the design's words, these are
  `BE_MVP_TARGET_RUNNING` (0), `BE_MVP_TARGET_PAUSED` (1),
  `BE_MVP_TARGET_TERMINATED` (2), `BE_MVP_TARGET_SHUTDOWN` (3),
  `BE_MVP_TARGET_PENDING` (4), `BE_MVP_TARGET_RESTARTING` (5), and
  `BE_MVP_TARGET_STALE` (7); `BE_MVP_TARGET_RESTARTED` (6) is left out by
  P3.6 **[SR-16]**.
- **`ADMITS(f, s)`**, the target phases of M18 design 4.1's table:
  `PAUSE`, `RUNNING`; `TERMINATE`, `RUNNING` and `PAUSED`; `RESUME`,
  `PAUSED`; `RESTART`, `PAUSED` and `TERMINATED`; `NOTIFY`, `RUNNING` and
  `PAUSED`. No function admits `STOPPED`, `INVOLVED`, `RESTARTING`, or
  `STALE`: a restarting VS domain "is a target phase of no action" (M18
  design 4.1), and a stale request is refused at check 4 (M18 design 4.4).
- **`GRANTED(r, t, f)`**: some record g of `grants[0 .. count − 1]` has
  `g.from = r`, `g.to = t`, and `perm(f)` set in `g.permissions`.
- **`BOUND(r, t, b)`**: some record x of `bindings[0 .. binding_count − 1]`
  has `x.from = r`, `x.to = t`, and `bits(b) ⊆ bits(x.bits)`: "a binding
  from the requester to the receiver that names every bit" (M18 design 4.4).
- **Answers**: `DELIVER`, `SBI_ERR_INVALID_PARAM`, `SBI_ERR_DENIED`, and
  `SBI_ERR_INVALID_STATE`, as in §4.1.

### §6.2 Preconditions

| | Condition | Source |
| --- | --- | --- |
| P3.1 | `fid` is `PAUSE` to `NOTIFY` (0 to 4), or `OWN` (`0x101`, `0x102`): check 1 is made on the caller's hart, and FID 5, `BE_MVP_SBI_MGMT_TAKE`, "is no request" | M18 design 4.4, check 1. **[SR-6]** |
| P3.2 | None (`true`): removed, since T3 makes check 2 itself, before it reads any grant, binding, attribute, or state (rows I.1 and I.2) | §6's departure; the owner's account, F1. **[SR-7]** |
| P3.3 | `state = STALE` only where `fid = NOTIFY` and `bits = 0`: the staleness of every other request is judged before the call, and T3 reads no run number | the owner's account, F3; M18 design 4.6: "The run numbers are checked before it, by `domain_request`". **[SR-7]** |
| P3.4 | `requester < ND`; for `OWN`, `target = requester`, and `state ∈ {RUNNING, INVOLVED}`, the requester's state "without the request that it has just made" (M18 design 4.4) | M18 design 4.4; 4.8's table: the requester runs. **[SR-8]** |
| P3.5 | `grants` and `bindings` are valid, non-null pointers to `count` and `binding_count` complete records, at a count of 0 too, where no record is read; `count ≤ BE_MVP_MGMT_GRANTS_MAX`, `4UL` **[SR-13]**; and `binding_count ≤ ND · (ND − 1)`, one binding for each ordered pair of two distinct VS domains (M18 design 4.5; 4.7) **[SR-17]** | this page's choice (section 6, decision 5) |
| P3.6 | `state` is one of `RUNNING` to `RESTARTING`, 0 to 5, or `STALE`, 7, under P3.3; `BE_MVP_TARGET_RESTARTED`, 6, to which the plans give no counterpart, is passed by no caller | §6.1; the owner's account, F3. **[SR-16]** |
| P3.7 | These consequences of validation: (a) each grant names two distinct VS domains, and no ordered pair twice; (b) a grant that holds `restart` names a restartable target; (c) each binding names two distinct VS domains, and no ordered pair twice; (d) each mask is not zero; (e) a binding's `restart` is 0, or has one set bit, outside its mask; it is not 0 only on a binding from a restartable VS domain, and may be 0 there (M18 design 5.3, row 21) **[SR-14]**; (f) no two bindings to one receiver share a bit, restart bits included | M18 design 4.5 ("A grant of `restart` whose target is not restartable fails validation"); R7.6, A3 and A5, and its Part 4; I51 (b). **[SR-9]** |

`bits` takes any value, and so does a grant's permission bit beyond the four.

P3.7 states consequences of validation, which checks more (security model
v1, Part 4; R7.6; the M18 design's 4.5): nothing further is assumed of a
record, and a grant whose `permissions` is 0 can meet it **[SR-9]**.

### §6.3 Result and postconditions

- **Result.** `Post_C3(σ, σ', v)` is `v = ANSWER3(σ)`, the first row that
  applies: check 2 (I.1, I.2), then check 3, then check 4 (M18 design 4.4;
  §6's departure). **[SR-10]**

First, for every function, `OWN` included, T3 makes check 2 itself (§6's
departure; the owner's account, F1) **[SR-20]**:

| # | When | `ANSWER3` | Source |
| --- | --- | --- | --- |
| I.1 | `target ≥ ND` | `SBI_ERR_INVALID_PARAM` | M18 design 4.4, check 2: "a target that is no VS domain" |
| I.2 | `fid = NOTIFY` and `bits = 0` | `SBI_ERR_INVALID_PARAM` | the same: "a notification with no bits"; under P3.3 every `STALE` call ends here |

Then, for `OWN`, where "it checks the restart attribute in place of a grant"
(M18 design 4.4):

| # | When | `ANSWER3` | Source |
| --- | --- | --- | --- |
| O.1 | `¬RESTARTABLE(requester)` | `SBI_ERR_DENIED` | M18 design 4.4; R7.6, Part 2: "A restartable VS domain's own restart is allowed by its restart attribute" |
| O.2 | `state = INVOLVED` | `SBI_ERR_INVALID_STATE` | M18 design 4.4's self-reboot table, row 5: "a request involves it" |
| O.3 | otherwise | `DELIVER` | the same table, rows 3 and 4 |

O.1 is what the attribute's check answers, call by call, as `decide`'s
`ADenied` does. A VS domain that is not restartable gets no SBI answer to
its own reboot: "the boot fails (today)" (the same table, row 7), as the
lifecycle model's `guest_one` has it (line 896) **[SR-10]**.

For `f ∈ {PAUSE, TERMINATE, RESUME, RESTART, NOTIFY}`:

| # | When | `ANSWER3` | Source |
| --- | --- | --- | --- |
| A.1 | `target = requester` | `SBI_ERR_DENIED` | M18 design 4.4, check 3: "a target that is the caller itself"; M18 design 4.1 |
| A.2 | `f ≠ NOTIFY` and `¬GRANTED(requester, target, f)` | `SBI_ERR_DENIED` | check 3: "No grant"; under P3.7 (b) a restart of a target that is not restartable ends here: "a grant of `restart` can name a restartable VS domain alone" (M18 design 4.4) |
| A.3 | `f = NOTIFY` and `¬BOUND(requester, target, bits)` | `SBI_ERR_DENIED` | M18 design 4.4, check 3: "no binding, a bit that the binding does not name"; by P3.7 (e) and (f), a restart bit of a binding to this receiver lies outside every mask of a binding to this receiver, so a notification to it that holds one ends here (M18 design 5.3, row 11) **[SR-10]** |
| A.4 | `¬ADMITS(f, state)` | `SBI_ERR_INVALID_STATE` | check 4 |
| A.5 | otherwise | `DELIVER` | check 5 |

- **The bits.** For `OWN`, and for every `f ≠ NOTIFY`, v is the same for
  every value of `bits`: the M18 design's 4.4 table names the bits, in
  `a1`, for FID 4 alone. This rests on that table **[SR-11]**.
- **Frame.** `W_C3 = ∅`. `R_C3`: the records `grants[0 .. count − 1]`
  and `bindings[0 .. binding_count − 1]` **[SR-10]**.
- **Runtime errors.** As T2's; T3 terminates **[SR-10]**.
- **Determinism and purity.** v is a function of the arguments and the
  values in `R_C3` alone (M18 design 4.6) **[SR-10]**.

Formally, `Pre_C3 ≜ P3.1 ∧ … ∧ P3.7`; `Post_C3(σ, σ', v) ≜
v = ANSWER3(σ)`; `W_C3 = ∅`.

## §7 R3: T3 to the lifecycle model's `decide`, in form (a)

`decide (c : config) (k : nat -> track) (r : nat) (q : req) : option
answer` (`LifecycleModel.v`, line 520) makes "Checks 3 and 4, in that
order, over the sealed records and the tracked states alone" (its
comment). R3 is form (a) of the plan's 4.3: "a relation to `decide` that
accounts for every difference between the C's checks and `decide`'s checks
3 and 4, those that `domain_request` makes before the call among them,
closed as a theorem". The design chooses the form (section 6, decision 5),
and form (b) only "where (a) cannot be stated" (4.3): a revision of this
page then states form (b)'s function, T3's relation to it, and that
function's tie to `decide`, and is frozen again before the build. A
required relation that is open at the design's bound is stop 17 (4.8).
As 4.3 has it: "Never stage 1's `mgmt_decide`, and never T2's result
reused under the define."

**R3(σ, (c, k, r, q))** holds iff all of:

| | Condition |
| --- | --- |
| R3.1 | `Pre_C3(σ)` |
| R3.2 | The configuration: `c_n c = ND`. For `x, y < ND`: `c_grant c x y` lists the functions among `FPause`, `FTerm`, `FResume`, and `FRestart` whose permission (`pause`, `terminate`, `enter`, `restart`) the `permissions` of the grant that names `x` to `y` hold, and is `[]` where none names it; `c_mask c x y` lists `bits(b.bits)` of the binding b from `x` to `y`, and is `[]` where there is none; `c_rbit c x y` is `Some i` where that binding's `bits(b.restart) = {i}`, and `None` where `b.restart = 0` or no binding names `x` to `y` **[SR-14]**; `c_restartable c x = RESTARTABLE(x)`. Beyond `ND` they are `[]`, `[]`, `None`, and `false`. `c_root`, `c_frame0`, `c_copy`, and `c_profile`, which `decide` does not read, are any values |
| R3.3 | The request: `r = requester`; `q_own q` iff `fid` presents `OWN`; `q_fn q` is `FPause`, `FTerm`, `FResume`, `FRestart`, or `FNotify` as `fid` is `PAUSE`, `TERMINATE`, `RESUME`, `RESTART`, or `NOTIFY`, and `FRestart` for `OWN`; `q_tgt q = target`, and `r` for `OWN`; `q_bits q` lists `bits(bits)`. `q_run`, `q_seq`, and `q_trun`, which `decide` does not read, are any values in R3 (H.2 constrains the first two) **[SR-12]** |
| R3.4 | The state: `state = α(k, r, q)`, with two exceptions **[SR-12]** **[SR-20]**. For a request that is not an own one and names its maker (`¬q_own q` and `q_tgt q = r`), `INVOLVED`: the caller passes it, having marked the maker as awaiting this answer before it reads the state (the owner's account, F4), and A.1 answers before the state matters. Where check 2 fails (I.1, I.2), any value that P3.6 admits: T3 answers before it reads the state, and for a target that is no VS domain the caller passes `RUNNING` (the owner's account, F1, F3) |

**α(k, r, q), the target's state from the tracks.** For `OWN`: `INVOLVED`
if `t_pend (k r) ≠ None` or `t_notice (k r) ≠ None`, and `RUNNING`
otherwise: the requester's state "without the request that it has just
made" (M18 design 4.4). Otherwise, with `kt = k (q_tgt q)`: `STOPPED` if
`t_ph kt = CStop`; else `RESTARTING` if `t_ph kt = CRestarting`; else
`INVOLVED` if `involved kt`; else `TERMINATED`, `PAUSED`, or `RUNNING` as
`t_ph kt` is `CTerm`, `CPaused`, or `CRun`. α is R3's own: that the
monitor passes α of its tracks is the caller's correspondence, which M22
does not show (§8).

**H(c, k0, r, q), the hypotheses** **[SR-12]**, of a request q that
`on_request` (line 584) takes from r's outbound ring, k0 the tracks on
its entry. It calls `decide c k1 r q` on the tracks after its update,
`k1 = upd k0 r (set_tseq (q_seq q) (k0 r))` (lines 77, 365), in which
r's sequence is already `q_seq q`. H stands on k0, R3 on k1.

- H.1 `wf c` (line 128): "4.5's validation and 4.1's bounds, as far as the
  model's records reach" (its comment), which P3.7 states of T3's inputs.
- H.2 `requester_ok (k0 r) r q = true` (line 542): the requester's run is
  the one that hart 0 holds, it runs, it awaits no other answer, its
  sequence is the next, and an own request names its maker and a restart
  (the M18 design's 4.8, its table's row for a request).
- H.3 Check 2: `q_tgt q < c_n c`, and `q_fn q = FNotify` implies
  `q_bits q ≠ []`.

The staleness that `on_request` judges before `decide` reads the request's
place in its ring, which neither `decide` nor T3 reads: it is no
hypothesis of R3-T. The one stale request that T3 sees, a notification
with no bits, passed as `STALE` (P3.3), falls under R3-P.

**Why H holds of each request that `decide` decides.** `on_request` fails
the boot unless H.2 holds, answers `AParam` unless H.3 holds, and answers
a stale request `AState`; only then does it call `decide c k1 r q`, with
c the sealed configuration and r its `e`, and no other step calls
`decide`. H.1 is the hypothesis under which `LifecycleClaims.v` states its
claims of hart 0's decisions (`delivered_ok`, line 373, and `no_stale`,
line 429, among them). H.2 on k1 would ask `q_seq q = S (q_seq q)`.

**R3-out(v, a)** ≜ `a = None` and `v = DELIVER`; or `a = Some ADenied`
and `v = SBI_ERR_DENIED`; or `a = Some AState` and
`v = SBI_ERR_INVALID_STATE`.

**R3-T, the relation's theorem, in form (a).** With k1 as above,
`∀ σ c k0 r q. H(c, k0, r, q) ∧ R3(σ, (c, k1, r, q)) ⇒
∀ σ' v. exec T3 σ ⇓ (σ', v) ⇒ R3-out(v, decide c k1 r q)` **[SR-12]**:
for every call related to a request that `on_request` decides after its
own checks, T3's answer is `decide`'s. No refinement corollary is stated
for T3, since 4.8 asks none, and nothing of T3 is called refinement.

**R3-P, for the calls that check 2 refuses.** `on_request` makes check 2
first, then the staleness, then calls `decide` (lines 584 to 597): a
request that fails check 2 is answered `AParam`, and `decide` is not
called. With k1 as above, `∀ σ c k0 r q. H.2 ∧ ¬H.3 ∧ R3(σ, (c, k1, r,
q)) ⇒ ∀ σ' v. exec T3 σ ⇓ (σ', v) ⇒ v = SBI_ERR_INVALID_PARAM`
**[SR-12]** **[SR-20]**: where `on_request` answers `AParam`, T3 answers
`SBI_ERR_INVALID_PARAM` (I.1, I.2). Under P3.3 every `STALE` call is one
of these.

**What form (a) accounts for** (4.3):

| | Difference | Where |
| --- | --- | --- |
| D1 | The target's state: one value of the C's, a track of the model's | α (R3.4) |
| D2 | Check 1, and the staleness of every request but a notification with no bits, made before the call; check 2, made by T3 itself (§6's departure), and by `on_request` before the staleness and `decide` | P3.1 and P3.3; I.1 and I.2; H.2 and H.3; R3-P **[SR-12]** |
| D3 | The C's records and words; the model's maps and lists | R3.2 and R3.3 |
| D4 | The answers | R3-out |
| D5 | The own restart: the C's function values `0x101` and `0x102`; in the model, `q_own`, with the requester's track read without its own request | R3.3; α for `OWN` |
| D6 | For a request that is not an own one (`q_own q = false`): a target that is the requester, which `decide` refuses by name and C3 by A.1, the caller passing `INVOLVED` for it (R3.4); and a restart of a target that is not restartable, which `decide` refuses through `wf` (it admits no such grant) and C3 by A.2 under P3.7 (b). An own request names its maker (H.2), and O.1 to O.3 answer it | H.1 and H.2; R3.4; P3.7 **[SR-12]** |
| D7 | Masks of 64 bits; the model's masks "are not bounded to 64 bits here" (`wf`'s comment) | R3.2 relates only bit numbers below 64 |
| D8 | The tracks: `requester_ok` reads them before `on_request` sets the requester's sequence, `decide` after. For a request that names its maker, the caller marks the maker as awaiting this answer before it reads the state, and passes `INVOLVED`, where α reads the maker's track, which H.2 holds running and awaiting nothing | H on k0; R3 and α on k1; R3.4 **[SR-12]** |

**[SR-12]** H.2, H.3, R3.4's exceptions, R3-P, and P3.1 to P3.4, against
`domain_request`'s checks before the call and those of `sbi_mgmt` and
`sbi_srst`, which the M18 design's 4.6 names among the unit's changes
under the define.

## §8 What this page does not say

- **T4 and T5**: no cut-point contract (the decision of 2026-12-22, above).
- **The arguments' correspondence**: that the arguments that the monitor
  passes are the state that they stand for, "Captured inputs carry a
  separate correspondence obligation" (S1's H22, as section 1 quotes it):
  α, the walked map and leaves, the grants and bindings as passed, and the
  checks made before each call.
- **Compiled execution** (stage 4, milestone 9's): the contracts are of the
  source text, in the design's semantics; nor **the concurrent protocol**
  (stage 1's, the lifecycle model's), the hardware, the board, the
  firmware, or any guest.
- **Any input outside its target's precondition**: T2's and T3's answers
  for a count above its bound, or a requester that is no VS domain; T3's
  for grants or bindings that break P3.7, a stale request other than a
  notification with no bits, or the state `RESTARTED`, none of which its
  caller passes (the owner's account, F3, F5); T1's for a map of size 0
  or a wrapping range ([R1-2]). Nor does a contract conclude that a
  configuration passes validation **[SR-20]**.
- **An excluded function**: no contract covers one that P2.3 or P3.1
  leaves out. An unknown management FID is answered
  `SBI_ERR_NOT_SUPPORTED` on the caller's hart, with no request (the M2
  plan; M18 design 4.4, check 1); in the `restart` form, FID 5 is a
  supported take, local to its caller and no request; and `OWN` presents
  a system reset's own restart in `fid`, and is no FID of the extension.
- **A test's deliberate state**: the M18 design's 5.3, row 10, seeds "the
  state that the rule keeps out" (4.8) with "A switch that skips the
  involvement check at one decision". By the owner's account (F8), that
  switch is `BE_MVP_RESTART_TEST_SKIP_INVOLVED`, which the inventory finds
  in one row's image, `t-involved`, and in the `restart-involved` host
  tests; under it the caller passes `RUNNING` for one own reboot of an
  involved VS domain, where α gives `INVOLVED`. That call is outside R3
  (R3.4), and C3 holds of it: its answer is O.3's **[SR-20]**.
- **Stage 1's theorems** of `remap`'s or `restart`'s images (§3, §5); **the
  lifecycle model's** statements but `decide`'s, H's, and R3-P's readings
  of `on_request`'s checks (§7): `deliver`, the marks, the run numbers, and
  the waits among them; **other helpers**: T1's four are in C1, with M8's
  4.5 contracts unchanged, and only further auxiliary statements, where
  the design needs them, are the design's, from these clauses; and
  **other compile contexts**: any that the inventory does not list, and
  the CHERI-aware monitor's compiled C (rule 15).
- **A result's name**: the method terms are the design's (section 6,
  decision 12). Nothing here is called refinement but what R1-C or R2-C
  closes, of that function alone. M8's pilot stays inconclusive, and the
  two leaves of M8's pilot keep their verdicts.
- **A claim**: none before the result (section 9); nor a revision of the
  security model (rule 2): each clause states what an accepted text asks.

## §9 The second reader's comparisons

Each disagreement that the second reader finds is stop 4 (4.5), and goes to
the responsible human. SR-5 and SR-10 each compare the whole contract of
their form with its comment and every caller's checks: the pointers
(valid and non-null at a count of 0), the requester's and the state's
bounds, the free inputs, the reads, writes, purity, and termination; the
other marks name particular comparisons, and narrow none of that.

| Mark | Clause | Compared with |
| --- | --- | --- |
| SR-1 | §2's reading of `record.htval` and `record.stval` | `mvp.h`'s record type |
| SR-2 | C1, read through §1's footprint (§2) | `mvp.h`'s contract of T1, and its callers' checks |
| SR-3 | P2.3, the function pause or terminate | every caller of T2: if one can pass another value, stop 4 |
| SR-4 | §4.2: C2 asks nothing more of the records; §5's sentence on `granted` | every caller of T2, and what it passes, the `no-grant-check` image's one record among them |
| SR-5 | C2 whole: P2.1 to P2.4, rows 1 to 6, its frame, runtime, and purity clauses, and R2-out's values | `mvp.h`'s contract of the plain form, and every caller's checks |
| SR-6 to SR-9 | P3.1 to P3.7, P3.2 removed | `domain_request`'s checks before the call, `sbi_mgmt`, `sbi_srst`, and `mvp.h`'s contract of the `restart` form |
| SR-10 | C3 whole: P3.1 to P3.7, rows I.1 to A.5 (O.1 beside row 7; A.3 by receiver), and its frame, runtime, and purity clauses | `mvp.h`'s contract of the `restart` form, and every caller's checks |
| SR-11 | The bits, for a function other than notify | the same, and T3's callers |
| SR-12 | R3's hypotheses H.2 and H.3 on k0; R3 and α on k1, with R3.4's exceptions; R3-P; D2, D6, and D8 | `domain_request`'s checks before the call, `sbi_mgmt`, and `sbi_srst` |
| SR-13, SR-17 | The bounds of `count` and of `binding_count`, which no declaration gives, and the pointers at a count of 0 (P2.1, P3.5) | T2's and T3's callers, and what they pass |
| SR-14 | §6.1's reading of a binding's `bits` and `restart`, its restart bit optional; P3.7 (e); R3.2's `c_rbit` | `mvp.h`'s comments of `struct be_mvp_notify_binding`, and T3's callers |
| SR-15 | `restartable`'s bit layout, the plan's 3.4 convention | `mvp.h`'s comment of the parameter, and T3's callers |
| SR-16 | §6.1's states; P3.3 and P3.6: `BE_MVP_TARGET_STALE` for a stale notification with no bits alone, `BE_MVP_TARGET_RESTARTED` left out | `mvp.h`'s comments of `enum be_mvp_target_state`; every caller of T3: if one can pass `RESTARTED`, or `STALE` for another call, stop 4 |
| SR-18 | §1's footprint and `Total`, and the corollaries' `Total` | the three contract comments, and the targets' callers |
| SR-19 | §10's witnesses | the contract comments: each witness a call that they admit |
| SR-20 | §6's departure, and the clauses that rest on the owner's account: §4.2's records and row 2's note; P3.2, P3.3, P3.6; I.1 and I.2; R3.4's exceptions and R3-P; §8's exclusions and test state | the C at `a7882634`: T3's own checks, its callers', and T2's caller in the `no-grant-check` image |

## §10 The checks' expectations

- **Vacuity.** A witness is exhibited for each precondition (C1's, each
  of T1's four helpers', C2's, and C3's) and each relation's whole
  antecedent (for R3, H and R3 over one request's tracks before and after
  `on_request`'s update; for R3-P, H.2 and R3 where check 2 fails), as
  below. Rule 5: "a timeout or an open goal is a non-result", so neither
  is a witness or a catch. Apart from the witnesses, a contradictory
  precondition or relation must be detected, and an impossible
  postcondition must not close (rule 5).
- **Catches.** "A mutant is caught only when the target's own obligation
  fails with the mutant in place" (M22-R11), against this page's frozen
  statements; a digest's or a binding's failure, and the image checker's
  refusals, are integrity checks, never catches. The mutants, chosen in
  advance, are the design's (section 6, decision 10), and so is the
  oracle for one that no obligation catches, the host test for stage 2;
  one observable only outside a precondition is a contract finding for
  the responsible human (M22-R11).

**The witnesses** **[SR-19]**, each meeting the definitions here:

| For | The call | The model's input, and the answers |
| --- | --- | --- |
| C1, R1 | `state.accept_denial = 0`; `map.gpa_base = 2^31`, `map.size = 2^26`; every other member of `state`, `leaves`, and `record` 0; the five pointers valid, non-null, and separate | `(false, mk_walked 2^31 2^26 [l; l; l], e)`, with `l = mk_leaf 0 0 0` and every field of `e` 0: C1's result is 0 (E1 fails), and `denial_decide` gives `None` |
| T1's helpers | `access_fault(0)`; `htinst_accepted(0, 0)`; `inside(0, 0, 0)`; `leaf_at` on C1's witness's `leaves`, at `gpa = 0` | none: M8's 4.5 relates them to no model function |
| C2, R2 | `grants` valid and non-null, `count = 0`; `requester = 0`, `fid = PAUSE`, `target = 1`, `state = RUNNING` | `([], 0, 0, 1, TRunning)`: both deny (row 2; `sbi_denied`) |
| C3, R3, H | C2's, with `restartable = 0`, `bindings` valid and non-null, `binding_count = 0`, and `bits = 0` | `c` with `c_n c = 2`, and no grant, mask, restart bit, or restart attribute; `k0` every VS domain's `start_track` (line 441), every mark 0, so that `on_request` finds the request not stale, and P3.3 holds, `state` being `RUNNING`; `r = 0`; `q = mkReq 1 1 FPause 1 [] false 1`. H.2 reads `t_seq (k0 0) = 0`; `decide c k1 0 q`, with `t_seq (k1 0) = 1`, is `Some ADenied`, and A.2 is `SBI_ERR_DENIED` |
| R3-P | C3's witness with `target = 2`, for which the caller passes `RUNNING` | the same `c`, `k0`, and `r`, and `q = mkReq 1 1 FPause 2 [] false 1`: H.2 holds, H.3 fails (`2 < c_n c` is false), `on_request` answers `AParam`, and I.1 is `SBI_ERR_INVALID_PARAM` |

## §11 The fact sheet, and the sources

**The fact sheet**, of 2026-12-22, holds declarations, types, and layouts
alone, no comment or function body, from M22-2's characterization of the
tree at `a7882634`: SHA-256
`7f066e4f9a9c67d785251ce858853f65cd912ddcd6937106362dfd200fca5c3e`. The
targets' declarations, members, and macro values here are its own (§1).
What no declaration gives, this page marks: as its own choices, the
bounds of `count` (SR-13) and `binding_count` (SR-17); as readings of the
M18 design, a binding's `bits` and `restart` (SR-14) and the states
(SR-16); as a layout convention alone, `restartable`'s, from the plan's
3.4 (SR-15). Whether another compile context changes a type is the
inventory's to say (M22-R3).

**The owner's account**, F1 to F8, recorded in the M22 plan's review packet in
the project's internal records, is the owner
session's account of the C at `a7882634`, given without its text on the
responsible human's `stop 4: follow the code` (2026-12-22): what T3
checks, and what the monitor passes to T2 and T3. The clauses that rest
on it name it, and the second reader checks them against the C (SR-20).

**The sources that this page cites**, at `a7882634`: the M22 plan; the MVP
plan (S3-C.4); the M1 ("The denial path"), M2 (Q3, Q9, Q10, Q14, "The
management extension"), and M18 (F10) plans; the M16 (6.3) and M18 (4.1,
4.4 to 4.8, 4.12, 5.3) designs; security model v1 (Parts 4 and 6, R1.2,
R1.4, Revision 4's I23, and Revision 7); M8's specifications, Revision 1,
with its review packet; the claim (`mvp/docs/claim.md`); and `Concrete.v`,
`LifecycleModel.v`, `LifecycleClaims.v`, and `Policy.v`. Set aside,
unused: M8's specifications' note on the vacuity check's dead branch,
which quotes an expression of `mvp-sbi.c`, and the plan's 3.4 quotations
of `mvp.h`'s two contract comments, on which this page does not rest (4.3).

## Status record

```text
mvp_m22_specifications=proposed-by-the-commit-that-adds-this-page;accepted-by-its-sign-off;the-responsible-human-its-reviewer-of-record
mvp_m22_specifications_freeze=its-SHA-256-in-the-design-and-in-every-result's-header;a-change-re-freezes-it-and-runs-again-every-result-that-cites-it
mvp_m22_specifications_targets=T1-be_mvp_denial_decide;T2-be_mvp_mgmt_decide-plain;T3-be_mvp_mgmt_decide-restart
mvp_m22_specifications_t1=M8's-specifications-section-4-in-Revision-1-as-frozen;sha256-aeb75682f4c300b44f98c3ba3710e6f7142ed686a597bec3bf8a484c69693b8b
mvp_m22_specifications_relations=R1-to-stage-1's-denial_decide;R2-to-stage-1's-mgmt_decide;each-with-its-theorem-and-its-refinement-corollary;R3-to-the-lifecycle-model's-decide-in-form-(a);R3-P-for-the-calls-that-check-2-refuses
mvp_m22_specifications_left=T4-and-T5-added-to-section-4.7's-list;stage-3-left-on-2026-12-22-at-the-plan's-stop-5
mvp_m22_specifications_drafted=under-D22;not-from-the-C;two-recorded-exceptions;the-fact-sheet-sha256-7f066e4f9a9c67d785251ce858853f65cd912ddcd6937106362dfd200fca5c3e;the-owner's-account-F1-to-F8-on-stop-4
mvp_m22_specifications_departure=the-M18-design's-4.4-sentence-on-check-2-and-the-staleness;the-code-followed-on-stop-4-follow-the-code-2026-12-22;the-design-not-edited
mvp_m22_specifications_second_reader=SR-1-to-SR-20;a-disagreement-is-stop-4
```
