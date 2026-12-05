(* SPDX-License-Identifier: GPL-3.0-only *)
(*
 * Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
 *)

(*
 * Purpose: the model of MVP M16's mapping and invalidation protocol
 * (planning/mvp-m16-design.md, 4.14, with 4.1 to 4.8). A scenario
 * declares states and changes and a root for each state and VS domain.
 * Each VS-domain hart serves a request in the five steps of 4.5, with
 * the install's three instructions of 4.6 as steps of their own; the
 * control hart asks for each step of a change and takes its record; the
 * hardware may fill a hart's translation cache at any time from the
 * root in force; a guest accesses what its cache holds. A run is any
 * interleaving of those steps. A second, atomic model makes a whole
 * change one step, and one fixed function reads its state from the
 * protocol's.
 * Premises: the scenario's well-formedness is a hypothesis of each
 * theorem that needs it. Each other premise of 4.14 that the model takes
 * is a definition here: what a root gives (gives), the states page's one
 * function (slot), a fence that empties its hart's cache, a request and
 * a record each read and written as one step, numbers that do not wrap
 * (nat), and the interleaving of whole steps, which is sequential
 * consistency (4.14, O4), labelled and not promoted.
 * Bound: an abstract model. It has no data, no rings, no ticks, and no
 * tables; a root is a value whose meaning is the states that name it.
 * The two variants switch on the two defects of the design's fact F-32:
 * a hart that may skip its fence, and a control hart that may write any
 * request at any time.
 * Imports: the standard library alone. Nothing of Model 0.2, of stage
 * 1, or of Model 0.3 is a premise.
 *)

From Stdlib Require Import Bool List PeanoNat Lia.
Import ListNotations.

(* ------------------------------------------------------------------ *)
(* Scenarios (4.1 to 4.3)                                              *)
(* ------------------------------------------------------------------ *)

(* A right is a VS domain's right to read or to write a page: a triple
   (VS domain, page, kind). *)
Inductive kind : Type := KRead | KWrite.

Definition kind_eqb (a b : kind) : bool :=
  match a, b with
  | KRead, KRead | KWrite, KWrite => true
  | _, _ => false
  end.

Definition right_eqb (a b : nat * nat * kind) : bool :=
  let '(d1, p1, k1) := a in
  let '(d2, p2, k2) := b in
  (d1 =? d2) && (p1 =? p2) && kind_eqb k1 k2.

(* VS domains are 0 to sc_ndom - 1, each with its own hart. State 0 is
   the state at boot. A change is (the state that it leaves, the state
   that it reaches). sc_root i d is the hgatp value of state i's G-stage
   root for VS domain d: only the equalities of those values matter. *)
Record scenario : Type := {
  sc_ndom : nat;
  sc_states : list (list (nat * nat * kind));
  sc_changes : list (nat * nat);
  sc_root : nat -> nat -> nat
}.

Definition nstates (sc : scenario) : nat := length (sc_states sc).

Definition state (sc : scenario) (i : nat) : list (nat * nat * kind) :=
  nth i (sc_states sc) [].

Definition has (sc : scenario) (i d p : nat) (k : kind) : Prop :=
  In (d, p, k) (state sc i).

Definition change (sc : scenario) (j : nat) : nat * nat :=
  nth j (sc_changes sc) (0, 0).

Definition declared (sc : scenario) (d r : nat) : Prop :=
  exists i, i < nstates sc /\ sc_root sc i d = r.

(* What a root gives (4.14's second premise, as a definition): a
   declared root gives what the states that name it give; a value that
   no declared state names, which only a write of hgatp that did not
   take can leave on a hart, gives anything. *)
Definition gives (sc : scenario) (r d p : nat) (k : kind) : Prop :=
  (exists i, i < nstates sc /\ sc_root sc i d = r /\ has sc i d p k) \/
  ~ declared sc d r.

(* The states page's one function (4.4): it refuses an index that is not
   below four, and a slot past the number of states, whose value is
   zero. *)
Definition slot (sc : scenario) (d i : nat) : option nat :=
  if (i <? nstates sc) && (i <? 4) then Some (sc_root sc i d) else None.

Definition inb (r : nat * nat * kind) (l : list (nat * nat * kind)) : bool :=
  existsb (right_eqb r) l.

(* VS domain d loses in change c: the state left gives it a right that
   the state reached does not. *)
Definition loserb (sc : scenario) (c : nat * nat) (d : nat) : bool :=
  existsb
    (fun r => let '(e, _, _) := r in (e =? d) && negb (inb r (state sc (snd c))))
    (state sc (fst c)).

(* VS domain d gains in change c: the state reached gives it a right that
   the state left does not. *)
Definition gainerb (sc : scenario) (c : nat * nat) (d : nat) : bool :=
  existsb
    (fun r => let '(e, _, _) := r in (e =? d) && negb (inb r (state sc (fst c))))
    (state sc (snd c)).

Definition losers (sc : scenario) (c : nat * nat) : list nat :=
  filter (loserb sc c) (seq 0 (sc_ndom sc)).

Definition gainers (sc : scenario) (c : nat * nat) : list nat :=
  filter (fun d => gainerb sc c d && negb (loserb sc c d)) (seq 0 (sc_ndom sc)).

(* A change's steps (4.1): every withdrawal step first, in the VS
   domains' order, and then every give step. *)
Definition steps (sc : scenario) (c : nat * nat) : list nat :=
  losers sc c ++ gainers sc c.

Definition same_map (sc : scenario) (i j d : nat) : Prop :=
  forall p k, has sc i d p k <-> has sc j d p k.

(* A well-formed scenario (4.2, 4.3): one to four states; every right
   names a VS domain; two states that give a VS domain the same mappings
   name one root for it, and two that differ name two; each change leaves
   and reaches declared states, the first leaves the state at boot and
   each later one the state that the one before it reached; in each
   change each VS domain only loses or only gains; and a change's two
   states do not give every VS domain the same mappings, which the
   generator's checks also give (no two states give every VS domain the
   same mappings, and a change's two states differ). *)
Definition wf (sc : scenario) : Prop :=
  0 < nstates sc /\ nstates sc <= 4 /\
  (forall i d p k, i < nstates sc -> has sc i d p k -> d < sc_ndom sc) /\
  (forall i j d, i < nstates sc -> j < nstates sc -> d < sc_ndom sc ->
     (sc_root sc i d = sc_root sc j d <-> same_map sc i j d)) /\
  (forall j, j < length (sc_changes sc) ->
     fst (change sc j) < nstates sc /\ snd (change sc j) < nstates sc /\
     fst (change sc j) = match j with 0 => 0 | S j' => snd (change sc j') end /\
     (forall d, loserb sc (change sc j) d = false \/
                gainerb sc (change sc j) d = false) /\
     (exists d, d < sc_ndom sc /\
        ~ same_map sc (fst (change sc j)) (snd (change sc j)) d)).

(* ------------------------------------------------------------------ *)
(* The VS-domain harts (4.4 to 4.6)                                    *)
(* ------------------------------------------------------------------ *)

(* A hart's place in a step. Checked: the request (i, n) read and
   checked, v the value that the states page gives for state i. Written:
   hgatp written (the write may not have taken). Fenced: hfence.gvma zero,
   zero made. Backed: hgatp read back and found to be v. Noted: the
   hart's private words written. Guest: in its guest, or in HS mode
   outside a step. *)
Inductive phase : Type :=
| Guest
| Checked (i n v : nat)
| Written (i n v : nat)
| Fenced (i n v : nat)
| Backed (i n v : nat)
| Noted (i n v : nat)
| Failed.

(* A cached G-stage translation, with the root that it was filled
   from. *)
Record entry : Type := { e_root : nat; e_page : nat; e_kind : kind }.

(* A VS-domain hart: its root in force; its translation cache; its place
   in a step; its private words (the change number last served, and the
   index of the state last installed); its record (the state's index, the
   hgatp value read back, the change number). *)
Record hart : Type := {
  h_hgatp : nat;
  h_cache : list entry;
  h_phase : phase;
  h_served : nat;
  h_cur : nat;
  h_rec : nat * nat * nat
}.

(* The control hart's own words (4.4): its place in the list of changes;
   the step of the change; whether a step is awaited; the change number
   of its last request; its word for the state reached; whether it has
   failed the run. *)
Record ctl : Type := {
  c_pos : nat;
  c_step : nat;
  c_wait : bool;
  c_num : nat;
  c_state : nat;
  c_failed : bool
}.

(* The harts, indexed by VS domain; the requests, the control hart's
   words in each VS domain's control mailbox; the control hart's own. *)
Record sys : Type := {
  s_hart : nat -> hart;
  s_req : nat -> nat * nat;
  s_ctl : ctl
}.

(* The honest model, and the two variants of fact F-32. *)
Record variant : Type := { v_any_request : bool; v_skip_fence : bool }.

Definition honest : variant := {| v_any_request := false; v_skip_fence := false |}.

Definition skip_fence : variant := {| v_any_request := false; v_skip_fence := true |}.

Definition any_request : variant := {| v_any_request := true; v_skip_fence := false |}.

Definition upd {A : Type} (f : nat -> A) (d : nat) (x : A) : nat -> A :=
  fun e => if e =? d then x else f e.

Definition hset (g : nat) (cache : list entry) (ph : phase) (served cur : nat)
    (rec : nat * nat * nat) : hart :=
  {| h_hgatp := g; h_cache := cache; h_phase := ph; h_served := served;
     h_cur := cur; h_rec := rec |}.

Definition hphase (h : hart) (ph : phase) : hart :=
  hset (h_hgatp h) (h_cache h) ph (h_served h) (h_cur h) (h_rec h).

(* A VS-domain hart's steps (4.5, 4.6), each one step of the model: rq is
   the request that it reads, as one step (O1). *)
Inductive hstep (sc : scenario) (va : variant) (d : nat) (rq : nat * nat)
    : hart -> hart -> Prop :=
| hs_read : forall h i n v,
    h_phase h = Guest -> rq = (i, n) -> h_served h < n ->
    slot sc d i = Some v ->
    hstep sc va d rq h (hphase h (Checked i n v))
| hs_read_refused : forall h i n,
    h_phase h = Guest -> rq = (i, n) -> n <> h_served h ->
    n < h_served h \/ slot sc d i = None ->
    hstep sc va d rq h (hphase h Failed)
| hs_write : forall h i n v w,
    h_phase h = Checked i n v ->
    hstep sc va d rq h
      (hset w (h_cache h) (Written i n v) (h_served h) (h_cur h) (h_rec h))
| hs_fence : forall h i n v,
    h_phase h = Written i n v ->
    hstep sc va d rq h
      (hset (h_hgatp h) [] (Fenced i n v) (h_served h) (h_cur h) (h_rec h))
| hs_fence_skipped : forall h i n v,
    v_skip_fence va = true -> h_phase h = Written i n v ->
    hstep sc va d rq h (hphase h (Fenced i n v))
| hs_readback : forall h i n v,
    h_phase h = Fenced i n v -> h_hgatp h = v ->
    hstep sc va d rq h (hphase h (Backed i n v))
| hs_readback_refused : forall h i n v,
    h_phase h = Fenced i n v -> h_hgatp h <> v ->
    hstep sc va d rq h (hphase h Failed)
| hs_note : forall h i n v,
    h_phase h = Backed i n v ->
    hstep sc va d rq h (hset (h_hgatp h) (h_cache h) (Noted i n v) n i (h_rec h))
| hs_record : forall h i n v,
    h_phase h = Noted i n v ->
    hstep sc va d rq h
      (hset (h_hgatp h) (h_cache h) Guest (h_served h) (h_cur h) (i, v, n)).

(* ------------------------------------------------------------------ *)
(* The control hart (4.5)                                              *)
(* ------------------------------------------------------------------ *)

Definition cset (pos stp : nat) (wait : bool) (num st : nat) (failed : bool) : ctl :=
  {| c_pos := pos; c_step := stp; c_wait := wait; c_num := num; c_state := st;
     c_failed := failed |}.

Definition cfail (C : ctl) : ctl :=
  cset (c_pos C) (c_step C) (c_wait C) (c_num C) (c_state C) true.

Definition cchange (sc : scenario) (C : ctl) : nat * nat := change sc (c_pos C).

Definition csteps (sc : scenario) (C : ctl) : list nat := steps sc (cchange sc C).

Definition cawaited (sc : scenario) (C : ctl) : nat := nth (c_step C) (csteps sc C) 0.

(* After a record is taken: the next step of the change, or, after its
   last, the next change, with the control hart's word for the state
   reached. *)
Definition ctaken (sc : scenario) (C : ctl) : ctl :=
  if S (c_step C) =? length (csteps sc C)
  then cset (S (c_pos C)) 0 false (c_num C) (snd (cchange sc C)) false
  else cset (c_pos C) (S (c_step C)) false (c_num C) (c_state C) false.

(* The control hart's steps: hs is the harts, whose records it reads as
   one step each (O2); it writes the requests and its own words. *)
Inductive cstep (sc : scenario) (va : variant) (hs : nat -> hart)
    : (nat -> nat * nat) -> ctl -> (nat -> nat * nat) -> ctl -> Prop :=
| cs_ask : forall rq C,
    c_failed C = false -> c_wait C = false ->
    c_pos C < length (sc_changes sc) -> c_step C < length (csteps sc C) ->
    cstep sc va hs rq C
      (upd rq (cawaited sc C) (snd (cchange sc C), S (c_num C)))
      (cset (c_pos C) (c_step C) true (S (c_num C)) (c_state C) false)
| cs_take : forall rq C,
    c_failed C = false -> c_wait C = true ->
    h_rec (hs (cawaited sc C)) =
      (snd (cchange sc C), sc_root sc (snd (cchange sc C)) (cawaited sc C), c_num C) ->
    cstep sc va hs rq C rq (ctaken sc C)
| cs_take_refused : forall rq C i v,
    c_failed C = false -> c_wait C = true ->
    h_rec (hs (cawaited sc C)) = (i, v, c_num C) ->
    (i, v) <> (snd (cchange sc C), sc_root sc (snd (cchange sc C)) (cawaited sc C)) ->
    cstep sc va hs rq C rq (cfail C)
| cs_forge : forall rq C d i n,
    v_any_request va = true ->
    cstep sc va hs rq C (upd rq d (i, n)) C.

(* ------------------------------------------------------------------ *)
(* Runs                                                                *)
(* ------------------------------------------------------------------ *)

(* LHart d: a protocol step of VS domain d's hart. LFail d: that hart
   fails for any reason of 4.8's other than its own checks. LFill d p k:
   the hardware fills its cache. LAcc d p k: its guest makes a successful
   access. LCtl: a protocol step of the control hart. LHalt: the control
   hart fails the run (the bound of 4.5, or any failure of its own). *)
Inductive label : Type :=
| LHart (d : nat)
| LFail (d : nat)
| LFill (d p : nat) (k : kind)
| LAcc (d p : nat) (k : kind)
| LCtl
| LHalt.

Definition with_hart (s : sys) (d : nat) (h : hart) : sys :=
  {| s_hart := upd (s_hart s) d h; s_req := s_req s; s_ctl := s_ctl s |}.

Definition filled (h : hart) (p : nat) (k : kind) : hart :=
  hset (h_hgatp h) ({| e_root := h_hgatp h; e_page := p; e_kind := k |} :: h_cache h)
    (h_phase h) (h_served h) (h_cur h) (h_rec h).

Inductive step (sc : scenario) (va : variant) : sys -> label -> sys -> Prop :=
| st_hart : forall s d h,
    hstep sc va d (s_req s d) (s_hart s d) h ->
    step sc va s (LHart d) (with_hart s d h)
| st_fail : forall s d,
    h_phase (s_hart s d) <> Failed ->
    step sc va s (LFail d) (with_hart s d (hphase (s_hart s d) Failed))
| st_fill : forall s d p k,
    h_phase (s_hart s d) <> Failed -> gives sc (h_hgatp (s_hart s d)) d p k ->
    step sc va s (LFill d p k) (with_hart s d (filled (s_hart s d) p k))
| st_access : forall s d e,
    h_phase (s_hart s d) = Guest -> In e (h_cache (s_hart s d)) ->
    step sc va s (LAcc d (e_page e) (e_kind e)) s
| st_ctl : forall s rq C,
    cstep sc va (s_hart s) (s_req s) (s_ctl s) rq C ->
    step sc va s LCtl {| s_hart := s_hart s; s_req := rq; s_ctl := C |}
| st_halt : forall s,
    c_failed (s_ctl s) = false ->
    step sc va s LHalt {| s_hart := s_hart s; s_req := s_req s; s_ctl := cfail (s_ctl s) |}.

Inductive run (sc : scenario) (va : variant) : sys -> list label -> sys -> Prop :=
| run_nil : forall s, run sc va s [] s
| run_cons : forall s l s1 tr s2,
    step sc va s l s1 -> run sc va s1 tr s2 -> run sc va s (l :: tr) s2.

(* At boot each hart has the state at boot's root, an empty cache, no
   request served, and an empty record; no request is written. *)
Definition init (sc : scenario) : sys :=
  {| s_hart := fun d => hset (sc_root sc 0 d) [] Guest 0 0 (0, 0, 0);
     s_req := fun _ => (0, 0);
     s_ctl := cset 0 0 false 0 0 false |}.

Definition reachable (sc : scenario) (va : variant) (s : sys) : Prop :=
  0 < nstates sc /\ exists tr, run sc va (init sc) tr s.

(* ------------------------------------------------------------------ *)
(* The words of the statements                                         *)
(* ------------------------------------------------------------------ *)

(* A guest can make the access now, from its cache or after a fill. *)
Definition can_use (sc : scenario) (s : sys) (d p : nat) (k : kind) : Prop :=
  h_phase (s_hart s d) = Guest /\
  ((exists e, In e (h_cache (s_hart s d)) /\ e_page e = p /\ e_kind e = k) \/
   gives sc (h_hgatp (s_hart s d)) d p k).

(* The control hart can take the awaited step's record (cs_take's
   guard). *)
Definition take_enabled (sc : scenario) (s : sys) : Prop :=
  c_failed (s_ctl s) = false /\ c_wait (s_ctl s) = true /\
  h_rec (s_hart s (cawaited sc (s_ctl s))) =
    (snd (cchange sc (s_ctl s)),
     sc_root sc (snd (cchange sc (s_ctl s))) (cawaited sc (s_ctl s)),
     c_num (s_ctl s)).

(* A request whose change number no record of its hart carries. *)
Definition outstanding (s : sys) (d : nat) : Prop :=
  snd (s_req s d) <> snd (h_rec (s_hart s d)).

(* VS domain d's record has been taken in the change in progress. *)
Definition takenb (sc : scenario) (C : ctl) (d : nat) : bool :=
  existsb (Nat.eqb d) (firstn (c_step C) (csteps sc C)).

Definition withdraws (sc : scenario) (c : nat * nat) (d p : nat) (k : kind) : Prop :=
  has sc (fst c) d p k /\ ~ has sc (snd c) d p k.

Definition guest_label (l : label) (d : nat) : Prop :=
  (exists p k, l = LFill d p k) \/ (exists p k, l = LAcc d p k).

Definition enabled (sc : scenario) (va : variant) (s : sys) (l : label) : Prop :=
  exists s', step sc va s l s'.

(* Target 3: what a step may write. *)
Definition separated (l : label) (s s' : sys) : Prop :=
  match l with
  | LCtl | LHalt => forall d, s_hart s' d = s_hart s d
  | LHart d | LFail d | LFill d _ _ | LAcc d _ _ =>
      s_ctl s' = s_ctl s /\ (forall e, s_req s' e = s_req s e) /\
      (forall e, e <> d -> s_hart s' e = s_hart s e)
  end.

Definition only_cache_changed (s s' : sys) (d : nat) : Prop :=
  s_ctl s' = s_ctl s /\ (forall e, s_req s' e = s_req s e) /\
  (forall e, e <> d -> s_hart s' e = s_hart s e) /\
  h_hgatp (s_hart s' d) = h_hgatp (s_hart s d) /\
  h_phase (s_hart s' d) = h_phase (s_hart s d) /\
  h_served (s_hart s' d) = h_served (s_hart s d) /\
  h_cur (s_hart s' d) = h_cur (s_hart s d) /\
  h_rec (s_hart s' d) = h_rec (s_hart s d).

Definition after_step (ph : phase) (i n v : nat) : Prop :=
  ph = Backed i n v \/ ph = Noted i n v.

Definition untaken_write (h : hart) : Prop :=
  exists i n v, h_phase h = Fenced i n v /\ h_hgatp h <> v.

(* A hart past a write of hgatp that did not take, before its
   readback. *)
Definition past_untaken_write (h : hart) : Prop :=
  exists i n v, (h_phase h = Written i n v \/ h_phase h = Fenced i n v) /\ h_hgatp h <> v.

(* The state that the scenario's first pos changes reach: the state at
   boot before any change. *)
Definition after_changes (sc : scenario) (pos : nat) : nat :=
  match pos with
  | 0 => 0
  | S p => snd (change sc p)
  end.

(* The control hart's state at the step at which a change happens in the
   atomic model: the take of its last withdrawal's record, or its first
   request where it withdraws nothing. *)
Definition change_point (sc : scenario) (C : ctl) : Prop :=
  c_failed C = false /\ c_pos C < length (sc_changes sc) /\
  ((c_wait C = true /\ S (c_step C) = length (losers sc (cchange sc C))) \/
   (c_wait C = false /\ c_step C = 0 /\ length (losers sc (cchange sc C)) = 0)).

(* The conclusion of target 5's second statement, as a property of one
   state. *)
Definition change_order_at (sc : scenario) (s : sys) : Prop :=
  forall d p k d' k',
    can_use sc s d p k -> ~ has sc (fst (cchange sc (s_ctl s))) d p k ->
    withdraws sc (cchange sc (s_ctl s)) d' p k' ->
    ~ can_use sc s d' p k' /\ takenb sc (s_ctl s) d' = true.

(* ------------------------------------------------------------------ *)
(* The atomic model (target 2)                                         *)
(* ------------------------------------------------------------------ *)

Inductive alabel : Type := AChange | AAcc (d p : nat) (k : kind).

(* Its state: (the state in force, the next change). *)
Inductive astep (sc : scenario) : nat * nat -> alabel -> nat * nat -> Prop :=
| as_change : forall pos,
    pos < length (sc_changes sc) ->
    astep sc (fst (change sc pos), pos) AChange (snd (change sc pos), S pos)
| as_access : forall i pos d p k,
    has sc i d p k -> astep sc (i, pos) (AAcc d p k) (i, pos).

Inductive arun (sc : scenario) : nat * nat -> list alabel -> nat * nat -> Prop :=
| arun_nil : forall a, arun sc a [] a
| arun_cons : forall a l a1 atr a2,
    astep sc a l a1 -> arun sc a1 atr a2 -> arun sc a (l :: atr) a2.

Fixpoint accesses (tr : list label) : list (nat * nat * kind) :=
  match tr with
  | [] => []
  | LAcc d p k :: rest => (d, p, k) :: accesses rest
  | _ :: rest => accesses rest
  end.

Fixpoint aaccesses (atr : list alabel) : list (nat * nat * kind) :=
  match atr with
  | [] => []
  | AAcc d p k :: rest => (d, p, k) :: aaccesses rest
  | AChange :: rest => aaccesses rest
  end.

(* The one fixed function (4.14, target 2): a change happens at the take
   of its last withdrawal's record, or at its first request where it
   withdraws nothing. The control hart's own word, c_state, changes
   later, at the change's last record. *)
Definition switchedb (sc : scenario) (C : ctl) : bool :=
  (c_pos C <? length (sc_changes sc)) &&
  (if length (losers sc (cchange sc C)) =? 0
   then c_wait C || (0 <? c_step C)
   else length (losers sc (cchange sc C)) <=? c_step C).

Definition abstract (sc : scenario) (s : sys) : nat * nat :=
  if switchedb sc (s_ctl s)
  then (snd (cchange sc (s_ctl s)), S (c_pos (s_ctl s)))
  else (c_state (s_ctl s), c_pos (s_ctl s)).
