(* SPDX-License-Identifier: GPL-3.0-only *)
(*
 * Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
 *)

(*
 * Purpose: Architecture Model 0.3's states and operations (MVP M17;
 * planning/architecture-model-0.3.md, 4.4, "The phases and the
 * operations" and the rows "The machine"). The phases are those of the
 * accepted runtime (virt/be/state.c), which are Model 0.2's but for a
 * switch under way: empty, inventory copied, proposal copied, validation
 * passed, sealed, derived, and failed. Their operations copy the
 * inventory, copy the proposal, validate, seal, and derive. After the
 * derivation each hart has its one entry: it writes a G-stage root (a
 * root frame and a VMID, what hgatp holds), fences, and enters; the entry
 * reads the written value back, and the hart enters only if it is the
 * root of the VS domain bound to the hart and a fence followed the last
 * write; otherwise the machine fails. A hart that has entered makes
 * accesses, which the access check answers from the hart's translation
 * cache, whose first content is arbitrary, or refuses. There is no switch
 * between VS domains on a hart, and no operation changes a mapping after
 * sealing. A failure is terminal.
 *
 * The entry is restated: an entered hart runs the root, VMID, and saved
 * state of the VS domain bound to it, and no access succeeds before an
 * entry that a fence preceded (I7 as Revision 1's R1.2 reads it, for each
 * hart's single entry). Three of the page's narrowings are stated here:
 * 1, no refused switch and no access that fails the machine; 2, the
 * sealed state and the derivation immutable over Model 0.3's operations,
 * which have no switch; 5, the saved state. Every statement is about the
 * abstract model, for every reachable state or every state, whatever the
 * bounds and the inputs, with no case analysis over a scenario's objects.
 *)

From Stdlib Require Import Bool List NArith Lia.
Require Import Model03List Model03Repr Model03Validate Model03Sound.
Require Import Model03Derive.
Require Model.
Import ListNotations.
Local Open Scope N_scope.

(** * The phases, the harts, and the operations *)

(** The phases of the accepted runtime's be_runtime_phase. *)
Inductive phase : Type :=
| PEmpty | PInventoryCopied | PProposalCopied | PValidated | PSealed
| PDerived | PFailed.

(** A translation that a hart holds in its cache: a GPA and an access
    kind, with the frame and the host address that the access gave. *)
Record cache_entry := mk_cache_entry {
  ce_gpa : N; ce_kind : Model.access_kind; ce_frame : frame; ce_hpa : N
}.

(** A hart: the root frame and the VMID that its hgatp holds; whether a
    fence followed its last write; whether it has entered; the VS domain,
    VMID, and saved state that it runs once entered; its translation
    cache. *)
Record hart_state := mk_hart_state {
  hs_hgatp : option (N * N); hs_fenced : bool; hs_entered : bool;
  hs_domain : option N; hs_vmid : option N; hs_saved : option N;
  hs_cache : list cache_entry
}.

(** The machine: its phase; the copied inventory and proposal; the
    candidate that validation produced; the sealed state; the derivation;
    and each hart. *)
Record machine := mk_machine {
  m_phase : phase; m_inventory : option inventory;
  m_proposal : option proposal; m_candidate : option sealed;
  m_sealed : option sealed; m_enforcement : option enforcement;
  m_harts : N -> hart_state
}.

Inductive operation : Type :=
| OpCopyInventory (i : inventory)
| OpCopyProposal (p : proposal)
| OpValidate | OpSeal | OpDerive
| OpWriteRoot (h root vmid : N)
| OpFence (h : N)
| OpEnter (h : N)
| OpAccess (h gpa : N) (k : Model.access_kind).

(** A failure: the phase is failed, and every other field is kept, as
    Model 0.2's failed_state keeps its audit evidence. The C's
    fail_runtime also clears the derived state, and, before sealing, the
    candidate; a failed machine refuses every access, and every operation
    leaves it as it is, so no access tells the two apart. *)
(* reads: virt/be/state.c:fail_runtime *)
Definition fail_state (st : machine) : machine :=
  mk_machine PFailed (m_inventory st) (m_proposal st) (m_candidate st)
    (m_sealed st) (m_enforcement st) (m_harts st).

(** An operation outside its own phase fails the machine, unless the
    machine has failed already (the C's invalid phase, and its early
    return from a failed runtime). *)
Definition invalid_phase (st : machine) : machine :=
  match m_phase st with PFailed => st | _ => fail_state st end.

Definition set_hart (st : machine) (h : N) (x : hart_state) : machine :=
  mk_machine (m_phase st) (m_inventory st) (m_proposal st) (m_candidate st)
    (m_sealed st) (m_enforcement st)
    (fun h' => if h' =? h then x else m_harts st h').

Definition kind_eqb (x y : Model.access_kind) : bool :=
  match x, y with
  | Model.AccessRead, Model.AccessRead | Model.AccessWrite, Model.AccessWrite
  | Model.AccessExecute, Model.AccessExecute => true
  | _, _ => false
  end.

Definition cache_lookup (c : list cache_entry) (gpa : N)
    (k : Model.access_kind) : option cache_entry :=
  find (fun x => (ce_gpa x =? gpa) && kind_eqb (ce_kind x) k) c.

(** The sealed state's VS domain bound to hart h. *)
Definition domain_of_hart (s : sealed) (h : N) : option vsdomain :=
  find (fun d => vd_hart d =? h) (s_domains s).

Definition hgatp_is (x : option (N * N)) (r v : N) : bool :=
  match x with Some (r', v') => (r' =? r) && (v' =? v) | None => false end.

(** The VS domain that hart h enters: in the derived phase, the sealed
    state's VS domain bound to h, if the hart has not entered, a fence
    followed its last write, and its hgatp reads back that VS domain's
    root frame and VMID; otherwise none. *)
Definition entry_domain (st : machine) (h : N) : option vsdomain :=
  match m_phase st, m_sealed st with
  | PDerived, Some s =>
      match domain_of_hart s h with
      | Some d =>
          if negb (hs_entered (m_harts st h)) && hs_fenced (m_harts st h) &&
             hgatp_is (hs_hgatp (m_harts st h)) (vd_root_frame d) (vd_vmid d)
          then Some d else None
      | None => None
      end
  | _, _ => None
  end.

(** What an access of hart h gives: in the derived phase, once the hart
    has entered, a translation from its cache or the access check of its
    VS domain; otherwise nothing. *)
Definition access_result (st : machine) (h gpa : N) (k : Model.access_kind)
    : option (frame * N) :=
  match m_phase st, m_sealed st, m_enforcement st with
  | PDerived, Some s, Some e =>
      if hs_entered (m_harts st h) then
        match hs_domain (m_harts st h) with
        | Some d =>
            match cache_lookup (hs_cache (m_harts st h)) gpa k with
            | Some c => Some (ce_frame c, ce_hpa c)
            | None => access s e d gpa k
            end
        | None => None
        end
      else None
  | _, _, _ => None
  end.

(** One operation. The phases' operations are the runtime's: each in its
    own phase alone; each copy clearing what follows it; sealing only a
    candidate that passes the sealed state's checks, with nothing sealed
    or derived yet; deriving only from a sealed state with no derivation
    yet. A hart writes its root only before its entry (after it, a write
    would be a switch, and the machine fails); a fence empties its cache;
    an entry that [entry_domain] refuses fails the machine; an access that
    succeeds caches its translation, and a refused one changes nothing. *)
(* reads: virt/be/state.c:be_runtime_copy_inventory *)
(* reads: virt/be/state.c:be_runtime_copy_proposal *)
(* reads: virt/be/state.c:be_runtime_validate *)
(* reads: virt/be/state.c:be_runtime_seal *)
(* reads: virt/be/state.c:be_runtime_derive *)
Definition step (b : bounds) (st : machine) (op : operation) : machine :=
  match op with
  | OpCopyInventory i =>
      match m_phase st with
      | PEmpty =>
          mk_machine PInventoryCopied (Some i) None None None None
            (m_harts st)
      | _ => invalid_phase st
      end
  | OpCopyProposal p =>
      match m_phase st with
      | PInventoryCopied =>
          mk_machine PProposalCopied (m_inventory st) (Some p) None None None
            (m_harts st)
      | _ => invalid_phase st
      end
  | OpValidate =>
      match m_phase st with
      | PProposalCopied =>
          match m_inventory st with
          | Some i =>
              match m_proposal st with
              | Some p =>
                  match validate b i p with
                  | Accepted s =>
                      mk_machine PValidated (Some i) (Some p) (Some s) None
                        None (m_harts st)
                  | Refused _ => fail_state st
                  end
              | None => fail_state st
              end
          | None => fail_state st
          end
      | _ => invalid_phase st
      end
  | OpSeal =>
      match m_phase st with
      | PValidated =>
          match m_candidate st with
          | Some s =>
              match m_sealed st with
              | None =>
                  match m_enforcement st with
                  | None =>
                      if sealed_ok b s then
                        mk_machine PSealed (m_inventory st) (m_proposal st)
                          (Some s) (Some s) None (m_harts st)
                      else fail_state st
                  | Some _ => fail_state st
                  end
              | Some _ => fail_state st
              end
          | None => fail_state st
          end
      | _ => invalid_phase st
      end
  | OpDerive =>
      match m_phase st with
      | PSealed =>
          match m_sealed st with
          | Some s =>
              match m_enforcement st with
              | None =>
                  match derive b s with
                  | Some e =>
                      mk_machine PDerived (m_inventory st) (m_proposal st)
                        (m_candidate st) (Some s) (Some e) (m_harts st)
                  | None => fail_state st
                  end
              | Some _ => fail_state st
              end
          | None => fail_state st
          end
      | _ => invalid_phase st
      end
  | OpWriteRoot h r v =>
      match m_phase st with
      | PDerived =>
          if hs_entered (m_harts st h) then fail_state st
          else set_hart st h (mk_hart_state (Some (r, v)) false false None None
                                None (hs_cache (m_harts st h)))
      | _ => invalid_phase st
      end
  | OpFence h =>
      match m_phase st with
      | PDerived =>
          set_hart st h
            (mk_hart_state (hs_hgatp (m_harts st h)) true
               (hs_entered (m_harts st h)) (hs_domain (m_harts st h))
               (hs_vmid (m_harts st h)) (hs_saved (m_harts st h)) [])
      | _ => invalid_phase st
      end
  | OpEnter h =>
      match entry_domain st h with
      | Some d =>
          set_hart st h
            (mk_hart_state (hs_hgatp (m_harts st h)) true true
               (Some (vd_id d)) (Some (vd_vmid d)) (Some (vd_saved_frame d))
               (hs_cache (m_harts st h)))
      | None => invalid_phase st
      end
  | OpAccess h gpa k =>
      match access_result st h gpa k with
      | Some (f, hpa) =>
          match cache_lookup (hs_cache (m_harts st h)) gpa k with
          | Some _ => st
          | None =>
              set_hart st h
                (mk_hart_state (hs_hgatp (m_harts st h))
                   (hs_fenced (m_harts st h)) (hs_entered (m_harts st h))
                   (hs_domain (m_harts st h)) (hs_vmid (m_harts st h))
                   (hs_saved (m_harts st h))
                   (mk_cache_entry gpa k f hpa :: hs_cache (m_harts st h)))
          end
      | None => st
      end
  end.

Fixpoint run (b : bounds) (st : machine) (ops : list operation) : machine :=
  match ops with [] => st | op :: rest => run b (step b st op) rest end.

(** The reachable states: from a cold machine whose harts have entered
    nothing and fenced nothing, but whose caches, written roots, and other
    fields are arbitrary, by any sequence of operations. *)
Inductive reachable (b : bounds) : machine -> Prop :=
| reach_cold : forall hs,
    (forall h, hs_entered (hs h) = false /\ hs_fenced (hs h) = false) ->
    reachable b (mk_machine PEmpty None None None None None hs)
| reach_step : forall st op, reachable b st -> reachable b (step b st op).

(** * The invariant *)

Definition validated_phase (p : phase) : bool :=
  match p with
  | PValidated | PSealed | PDerived | PFailed => true
  | _ => false
  end.
Definition sealed_phase (p : phase) : bool :=
  match p with PSealed | PDerived | PFailed => true | _ => false end.
Definition derived_phase (p : phase) : bool :=
  match p with PDerived | PFailed => true | _ => false end.

(** What an entered hart holds: its own VS domain's binding, a fence, and
    only translations that the access check of that VS domain gives. *)
Definition entered_ok (b : bounds) (st : machine) (h : N) : Prop :=
  exists s e d,
    m_sealed st = Some s /\ m_enforcement st = Some e /\
    In d (s_domains s) /\ vd_hart d = h /\
    hs_fenced (m_harts st h) = true /\
    hs_domain (m_harts st h) = Some (vd_id d) /\
    hs_vmid (m_harts st h) = Some (vd_vmid d) /\
    hs_saved (m_harts st h) = Some (vd_saved_frame d) /\
    hs_hgatp (m_harts st h) = Some (vd_root_frame d, vd_vmid d) /\
    forall c, In c (hs_cache (m_harts st h)) ->
      access s e (vd_id d) (ce_gpa c) (ce_kind c) = Some (ce_frame c, ce_hpa c).

Record inv (b : bounds) (st : machine) : Prop := mk_inv {
  inv_candidate : forall s, m_candidate st = Some s ->
    exists i p, m_inventory st = Some i /\ m_proposal st = Some p /\
                validate b i p = Accepted s;
  inv_sealed : forall s, m_sealed st = Some s -> m_candidate st = Some s;
  inv_enforcement : forall e, m_enforcement st = Some e ->
    exists s, m_sealed st = Some s /\ derive b s = Some e;
  inv_candidate_phase :
    m_candidate st <> None -> validated_phase (m_phase st) = true;
  inv_sealed_phase : m_sealed st <> None -> sealed_phase (m_phase st) = true;
  inv_enforcement_phase :
    m_enforcement st <> None -> derived_phase (m_phase st) = true;
  inv_derived : m_phase st = PDerived -> m_enforcement st <> None;
  inv_entered_phase : forall h, hs_entered (m_harts st h) = true ->
    derived_phase (m_phase st) = true;
  inv_fenced : forall h, hs_fenced (m_harts st h) = true ->
    hs_entered (m_harts st h) = false -> hs_cache (m_harts st h) = [];
  inv_entered : forall h, hs_entered (m_harts st h) = true -> entered_ok b st h
}.

Lemma inv_none :
  forall b st, inv b st ->
    (validated_phase (m_phase st) = false -> m_candidate st = None) /\
    (sealed_phase (m_phase st) = false -> m_sealed st = None) /\
    (derived_phase (m_phase st) = false -> m_enforcement st = None) /\
    (derived_phase (m_phase st) = false ->
       forall h, hs_entered (m_harts st h) = false).
Proof.
  intros b st H; split; [|split; [|split]].
  - intros Hp; destruct (m_candidate st) eqn:E; [|reflexivity]; exfalso.
    rewrite (inv_candidate_phase b st H) in Hp; [discriminate | congruence].
  - intros Hp; destruct (m_sealed st) eqn:E; [|reflexivity]; exfalso.
    rewrite (inv_sealed_phase b st H) in Hp; [discriminate | congruence].
  - intros Hp; destruct (m_enforcement st) eqn:E; [|reflexivity]; exfalso.
    rewrite (inv_enforcement_phase b st H) in Hp; [discriminate | congruence].
  - intros Hp h; destruct (hs_entered (m_harts st h)) eqn:E; [|reflexivity].
    rewrite (inv_entered_phase b st H h E) in Hp; discriminate.
Qed.

Lemma fail_inv : forall b st, inv b st -> inv b (fail_state st).
Proof.
  intros b st H; destruct H; constructor; cbn; try assumption;
    try (intros; reflexivity); try discriminate.
Qed.

Lemma invalid_phase_cases :
  forall st, invalid_phase st = st \/ invalid_phase st = fail_state st.
Proof. intros st; unfold invalid_phase; destruct (m_phase st); auto. Qed.

Lemma invalid_phase_failed : forall st, m_phase (invalid_phase st) = PFailed.
Proof.
  intros st; unfold invalid_phase; destruct (m_phase st) eqn:E;
    first [exact E | reflexivity].
Qed.

Lemma invalid_phase_inv : forall b st, inv b st -> inv b (invalid_phase st).
Proof.
  intros b st H; destruct (invalid_phase_cases st) as [E|E]; rewrite E;
    [exact H | apply fail_inv; exact H].
Qed.

(** A machine before validation: nothing sealed, derived, or entered. *)
Lemma inv_early :
  forall b ph i p hs,
    validated_phase ph = false ->
    (forall h, hs_fenced (hs h) = true -> hs_entered (hs h) = false ->
               hs_cache (hs h) = []) ->
    (forall h, hs_entered (hs h) = false) ->
    inv b (mk_machine ph i p None None None hs).
Proof.
  intros b ph i p hs Hph Hf Hn; constructor; cbn;
    try (intros; discriminate); try (intros H; contradiction H; reflexivity).
  - intros Hd; subst ph; discriminate.
  - intros h E; rewrite Hn in E; discriminate.
  - exact Hf.
  - intros h E; rewrite Hn in E; discriminate.
Qed.

Lemma set_hart_same : forall st h x, m_harts (set_hart st h x) h = x.
Proof. intros st h x; cbn; rewrite N.eqb_refl; reflexivity. Qed.

Lemma set_hart_other :
  forall st h h' x, h' <> h -> m_harts (set_hart st h x) h' = m_harts st h'.
Proof.
  intros st h h' x Hne; cbn.
  destruct (h' =? h) eqn:E; [apply N.eqb_eq in E; contradiction|reflexivity].
Qed.

Lemma entered_ok_set_other :
  forall b st h h' x, h' <> h -> entered_ok b st h' ->
    entered_ok b (set_hart st h x) h'.
Proof.
  intros b st h h' x Hne H; unfold entered_ok in *.
  rewrite (set_hart_other st h h' x Hne); exact H.
Qed.

Lemma hgatp_is_iff :
  forall x r v, hgatp_is x r v = true <-> x = Some (r, v).
Proof.
  intros [[r' v']|] r v; cbn; [|split; intros E; discriminate E].
  rewrite andb_true_iff, !N.eqb_eq; split.
  - intros [-> ->]; reflexivity.
  - intros E; injection E as -> ->; split; reflexivity.
Qed.

Lemma kind_eqb_eq : forall x y, kind_eqb x y = true -> x = y.
Proof. intros [] [] E; cbn in E; first [reflexivity | discriminate E]. Qed.

Lemma vsdomain_eq_dec : forall x y : vsdomain, {x = y} + {x <> y}.
Proof. decide equality; apply N.eq_dec. Qed.

(** What an entry that [entry_domain] admits rests on. *)
Lemma entry_domain_some :
  forall st h d, entry_domain st h = Some d ->
    exists s, m_phase st = PDerived /\ m_sealed st = Some s /\
      domain_of_hart s h = Some d /\ hs_entered (m_harts st h) = false /\
      hs_fenced (m_harts st h) = true /\
      hs_hgatp (m_harts st h) = Some (vd_root_frame d, vd_vmid d).
Proof.
  intros st h d E; unfold entry_domain in E.
  destruct (m_phase st) eqn:Hp; try discriminate.
  destruct (m_sealed st) as [s|] eqn:Hs; [|discriminate].
  destruct (domain_of_hart s h) as [d'|] eqn:Hd; [|discriminate].
  destruct (negb (hs_entered (m_harts st h)) && hs_fenced (m_harts st h) &&
            hgatp_is (hs_hgatp (m_harts st h)) (vd_root_frame d') (vd_vmid d'))
    eqn:R; [|discriminate].
  injection E as E; subst d'.
  apply andb_true_iff in R as [R G]; apply andb_true_iff in R as [Hn Hf].
  apply negb_true_iff in Hn; apply hgatp_is_iff in G.
  exists s; repeat split; assumption.
Qed.

(** The invariant holds after every operation. *)
Lemma step_inv : forall b st op, inv b st -> inv b (step b st op).
Proof.
  intros b st op H.
  destruct (inv_none b st H) as [Nc [Ns [Ne Nh]]].
  destruct op as [i|p| | | |h r v|h|h|h gpa k]; cbn [step].
  - (* copy the inventory *)
    destruct (m_phase st) eqn:Hp; try (apply invalid_phase_inv; exact H).
    apply inv_early; [reflexivity | exact (inv_fenced b st H) |].
    apply Nh; reflexivity.
  - (* copy the proposal *)
    destruct (m_phase st) eqn:Hp; try (apply invalid_phase_inv; exact H).
    apply inv_early; [reflexivity | exact (inv_fenced b st H) |].
    apply Nh; reflexivity.
  - (* validate *)
    destruct (m_phase st) eqn:Hp; try (apply invalid_phase_inv; exact H).
    destruct (m_inventory st) as [i|] eqn:Hi; [|apply fail_inv; exact H].
    destruct (m_proposal st) as [p|] eqn:Hq; [|apply fail_inv; exact H].
    destruct (validate b i p) as [s|fs] eqn:Hv; [|apply fail_inv; exact H].
    assert (Hn : forall h, hs_entered (m_harts st h) = false)
      by (apply Nh; reflexivity).
    constructor; cbn.
    + intros s' E; injection E as E; subst s'.
      exists i, p; split; [reflexivity|]; split; [reflexivity | exact Hv].
    + intros s' E; discriminate.
    + intros e E; discriminate.
    + intros _; reflexivity.
    + intros E; contradiction E; reflexivity.
    + intros E; contradiction E; reflexivity.
    + intros E; discriminate.
    + intros h E; rewrite Hn in E; discriminate.
    + exact (inv_fenced b st H).
    + intros h E; rewrite Hn in E; discriminate.
  - (* seal *)
    destruct (m_phase st) eqn:Hp; try (apply invalid_phase_inv; exact H).
    rewrite Ns, Ne by reflexivity.
    destruct (m_candidate st) as [s|] eqn:Hc; [|apply fail_inv; exact H].
    destruct (sealed_ok b s) eqn:Hok; [|apply fail_inv; exact H].
    assert (Hn : forall h, hs_entered (m_harts st h) = false)
      by (apply Nh; reflexivity).
    constructor; cbn.
    + intros s' E; injection E as E; subst s'.
      exact (inv_candidate b st H s Hc).
    + intros s' E; exact E.
    + intros e E; discriminate.
    + intros _; reflexivity.
    + intros _; reflexivity.
    + intros E; contradiction E; reflexivity.
    + intros E; discriminate.
    + intros h E; rewrite Hn in E; discriminate.
    + exact (inv_fenced b st H).
    + intros h E; rewrite Hn in E; discriminate.
  - (* derive *)
    destruct (m_phase st) eqn:Hp; try (apply invalid_phase_inv; exact H).
    rewrite Ne by reflexivity.
    destruct (m_sealed st) as [s|] eqn:Hs; [|apply fail_inv; exact H].
    destruct (derive b s) as [e|] eqn:Hd; [|apply fail_inv; exact H].
    assert (Hn : forall h, hs_entered (m_harts st h) = false)
      by (apply Nh; reflexivity).
    constructor; cbn.
    + exact (inv_candidate b st H).
    + intros s' E; injection E as E; subst s'.
      exact (inv_sealed b st H s Hs).
    + intros e' E; injection E as E; subst e'.
      exists s; split; [reflexivity | exact Hd].
    + intros _; reflexivity.
    + intros _; reflexivity.
    + intros _; reflexivity.
    + intros _ E; discriminate.
    + intros _ _; reflexivity.
    + exact (inv_fenced b st H).
    + intros h E; rewrite Hn in E; discriminate.
  - (* write a hart's root *)
    destruct (m_phase st) eqn:Hp; try (apply invalid_phase_inv; exact H).
    destruct (hs_entered (m_harts st h)) eqn:Hent; [apply fail_inv; exact H|].
    constructor; cbn [set_hart m_phase m_inventory m_proposal m_candidate
                      m_sealed m_enforcement].
    + exact (inv_candidate b st H).
    + exact (inv_sealed b st H).
    + exact (inv_enforcement b st H).
    + rewrite Hp; intros _; reflexivity.
    + rewrite Hp; intros _; reflexivity.
    + rewrite Hp; intros _; reflexivity.
    + exact (inv_derived b st H).
    + intros _ _; rewrite Hp; reflexivity.
    + intros h'; destruct (N.eq_dec h' h) as [->|Hne].
      * rewrite set_hart_same; cbn; discriminate.
      * rewrite (set_hart_other st h h' _ Hne); exact (inv_fenced b st H h').
    + intros h'; destruct (N.eq_dec h' h) as [->|Hne].
      * rewrite set_hart_same; cbn; discriminate.
      * rewrite (set_hart_other st h h' _ Hne); intros E.
        apply entered_ok_set_other;
          [exact Hne | exact (inv_entered b st H h' E)].
  - (* fence *)
    destruct (m_phase st) eqn:Hp; try (apply invalid_phase_inv; exact H).
    constructor; cbn [set_hart m_phase m_inventory m_proposal m_candidate
                      m_sealed m_enforcement].
    + exact (inv_candidate b st H).
    + exact (inv_sealed b st H).
    + exact (inv_enforcement b st H).
    + rewrite Hp; intros _; reflexivity.
    + rewrite Hp; intros _; reflexivity.
    + rewrite Hp; intros _; reflexivity.
    + exact (inv_derived b st H).
    + intros _ _; rewrite Hp; reflexivity.
    + intros h'; destruct (N.eq_dec h' h) as [->|Hne].
      * rewrite set_hart_same; cbn; intros _ _; reflexivity.
      * rewrite (set_hart_other st h h' _ Hne); exact (inv_fenced b st H h').
    + intros h'; destruct (N.eq_dec h' h) as [->|Hne].
      * rewrite set_hart_same; cbn; intros E.
        destruct (inv_entered b st H h E)
          as [s [e [d [Hs [He [Hd [Hh [Hf [Hdom [Hvm [Hsv [Hgt _]]]]]]]]]]]].
        exists s, e, d; unfold entered_ok; rewrite set_hart_same; cbn.
        repeat (split; [first [assumption | reflexivity]|]).
        intros c Hc; destruct Hc.
      * rewrite (set_hart_other st h h' _ Hne); intros E.
        apply entered_ok_set_other;
          [exact Hne | exact (inv_entered b st H h' E)].
  - (* enter *)
    destruct (entry_domain st h) as [d|] eqn:Hed;
      [|apply invalid_phase_inv; exact H].
    destruct (entry_domain_some st h d Hed)
      as [s [Hp [Hs [Hdh [Hne0 [Hfen Hgt]]]]]].
    destruct (m_enforcement st) as [e|] eqn:He;
      [|exfalso; apply (inv_derived b st H Hp); exact He].
    constructor; cbn [set_hart m_phase m_inventory m_proposal m_candidate
                      m_sealed m_enforcement].
    + exact (inv_candidate b st H).
    + exact (inv_sealed b st H).
    + exact (inv_enforcement b st H).
    + rewrite Hp; intros _; reflexivity.
    + rewrite Hp; intros _; reflexivity.
    + rewrite Hp; intros _; reflexivity.
    + exact (inv_derived b st H).
    + intros _ _; rewrite Hp; reflexivity.
    + intros h'; destruct (N.eq_dec h' h) as [->|Hne].
      * rewrite set_hart_same; cbn; discriminate.
      * rewrite (set_hart_other st h h' _ Hne); exact (inv_fenced b st H h').
    + intros h'; destruct (N.eq_dec h' h) as [->|Hne].
      * intros _; unfold entered_ok; rewrite set_hart_same; cbn.
        unfold domain_of_hart in Hdh; apply find_some in Hdh as [Hdin Hdh].
        apply N.eqb_eq in Hdh.
        exists s, e, d.
        split; [exact Hs|]; split; [exact He|]; split; [exact Hdin|].
        split; [exact Hdh|]; split; [reflexivity|]; split; [reflexivity|].
        split; [reflexivity|]; split; [reflexivity|]; split; [exact Hgt|].
        rewrite (inv_fenced b st H h Hfen Hne0); intros c Hc; destruct Hc.
      * rewrite (set_hart_other st h h' _ Hne); intros E.
        apply entered_ok_set_other;
          [exact Hne | exact (inv_entered b st H h' E)].
  - (* access *)
    destruct (access_result st h gpa k) as [[f hpa]|] eqn:Ha; [|exact H].
    destruct (cache_lookup (hs_cache (m_harts st h)) gpa k) as [c|] eqn:Hl;
      [exact H|].
    unfold access_result in Ha.
    destruct (m_phase st) eqn:Hp; try discriminate.
    destruct (m_sealed st) as [s|] eqn:Hs; try discriminate.
    destruct (m_enforcement st) as [e|] eqn:He; try discriminate.
    destruct (hs_entered (m_harts st h)) eqn:Hent; [|discriminate].
    destruct (hs_domain (m_harts st h)) as [dd|] eqn:Hdd; [|discriminate].
    rewrite Hl in Ha.
    constructor; cbn [set_hart m_phase m_inventory m_proposal m_candidate
                      m_sealed m_enforcement].
    + exact (inv_candidate b st H).
    + exact (inv_sealed b st H).
    + exact (inv_enforcement b st H).
    + rewrite Hp; intros _; reflexivity.
    + rewrite Hp; intros _; reflexivity.
    + rewrite Hp; intros _; reflexivity.
    + intros _; rewrite He; discriminate.
    + intros _ _; rewrite Hp; reflexivity.
    + intros h'; destruct (N.eq_dec h' h) as [->|Hne].
      * rewrite set_hart_same; cbn; intros _ E; discriminate.
      * rewrite (set_hart_other st h h' _ Hne); exact (inv_fenced b st H h').
    + intros h'; destruct (N.eq_dec h' h) as [->|Hne].
      * intros _.
        destruct (inv_entered b st H h Hent) as
          [s' [e' [d [Hs' [He' [Hd [Hh [Hf [Hdom [Hvm [Hsv [Hgt Hc]]]]]]]]]]]].
        rewrite Hs in Hs'; injection Hs' as Hs'; subst s'.
        rewrite He in He'; injection He' as He'; subst e'.
        rewrite Hdd in Hdom; injection Hdom as Hdom; subst dd.
        unfold entered_ok; rewrite set_hart_same; cbn.
        exists s, e, d.
        repeat (split; [first [reflexivity | assumption]|]).
        intros c' [Hc'|Hc']; [subst c'; cbn; exact Ha | exact (Hc c' Hc')].
      * rewrite (set_hart_other st h h' _ Hne); intros E.
        apply entered_ok_set_other;
          [exact Hne | exact (inv_entered b st H h' E)].
Qed.

(** Every reachable state keeps the invariant. *)
Theorem reachable_inv : forall b st, reachable b st -> inv b st.
Proof.
  intros b st Hr; induction Hr as [hs Hhs|st op Hr IH].
  - apply inv_early; [reflexivity| |].
    + intros h Hf; rewrite (proj2 (Hhs h)) in Hf; discriminate.
    + intros h; exact (proj1 (Hhs h)).
  - exact (step_inv b st op IH).
Qed.

(** * The phases *)

(** A sealed state is the validator's acceptance of the copied inputs
    (Model 0.2's sealing_requires_validation, I6), in every reachable
    state. *)
Theorem sealing_requires_validation :
  forall b st s, reachable b st -> m_sealed st = Some s ->
    exists i p, m_inventory st = Some i /\ m_proposal st = Some p /\
                validate b i p = Accepted s.
Proof.
  intros b st s Hr Hs; pose proof (reachable_inv b st Hr) as H.
  exact (inv_candidate b st H s (inv_sealed b st H s Hs)).
Qed.

(** A derivation is the derivation of the sealed state
    (root_derivation_requires_sealing, I6). *)
Theorem derivation_requires_sealing :
  forall b st e, reachable b st -> m_enforcement st = Some e ->
    exists s, m_sealed st = Some s /\ derive b s = Some e.
Proof.
  intros b st e Hr He.
  exact (inv_enforcement b st (reachable_inv b st Hr) e He).
Qed.

(** A failure is terminal: every operation leaves a failed machine as it
    is (terminal_fail_closed_behavior's last part). *)
Theorem failed_terminal :
  forall b st op, m_phase st = PFailed -> step b st op = st.
Proof.
  intros b st op Hp.
  assert (Ho : invalid_phase st = st)
    by (unfold invalid_phase; rewrite Hp; reflexivity).
  assert (He : forall h, entry_domain st h = None)
    by (intros h; unfold entry_domain; rewrite Hp; reflexivity).
  assert (Ha : forall h gpa k, access_result st h gpa k = None)
    by (intros; unfold access_result; rewrite Hp; reflexivity).
  destruct op; cbn [step]; rewrite ?Hp; try exact Ho.
  - rewrite He; exact Ho.
  - rewrite Ha; reflexivity.
Qed.

Lemma run_failed :
  forall b ops st, m_phase st = PFailed -> run b st ops = st.
Proof.
  intros b ops; induction ops as [|op rest IH]; intros st Hp; [reflexivity|].
  cbn [run]; rewrite (failed_terminal b st op Hp); exact (IH st Hp).
Qed.

(** A refused validation fails the machine, and nothing is sealed or
    derived after it, whatever operations follow
    (failed_validation_no_publication, I6). *)
Theorem failed_validation_no_publication :
  forall b st i p fs ops, reachable b st -> m_phase st = PProposalCopied ->
    m_inventory st = Some i -> m_proposal st = Some p ->
    validate b i p = Refused fs ->
    let st' := run b (step b st OpValidate) ops in
    m_phase st' = PFailed /\ m_candidate st' = None /\ m_sealed st' = None /\
    m_enforcement st' = None.
Proof.
  intros b st i p fs ops Hr Hp Hi Hq Hv; cbv zeta.
  destruct (inv_none b st (reachable_inv b st Hr)) as [Nc [Ns [Ne _]]].
  assert (Hstep : step b st OpValidate = fail_state st)
    by (cbn [step]; rewrite Hp, Hi, Hq, Hv; reflexivity).
  rewrite Hstep, (run_failed b ops (fail_state st) eq_refl); cbn.
  rewrite Nc, Ns, Ne by (rewrite Hp; reflexivity); repeat split.
Qed.

(** * Immutability (narrowing 2) *)

Lemma step_keeps_sealed :
  forall b st op, sealed_phase (m_phase st) = true ->
    m_sealed (step b st op) = m_sealed st.
Proof.
  intros b st op Hph.
  assert (Ho : m_sealed (invalid_phase st) = m_sealed st)
    by (destruct (invalid_phase_cases st) as [E|E]; rewrite E; reflexivity).
  destruct op as [i|p| | | |h r v|h|h|h gpa k]; cbn [step].
  - destruct (m_phase st); try discriminate; exact Ho.
  - destruct (m_phase st); try discriminate; exact Ho.
  - destruct (m_phase st); try discriminate; exact Ho.
  - destruct (m_phase st); try discriminate; exact Ho.
  - destruct (m_phase st); try discriminate; try exact Ho.
    destruct (m_sealed st) as [s|] eqn:Hs;
      [destruct (m_enforcement st); [|destruct (derive b s)]|];
      cbn; first [reflexivity | exact Hs].
  - destruct (m_phase st); try exact Ho.
    destruct (hs_entered (m_harts st h)); reflexivity.
  - destruct (m_phase st); try exact Ho; reflexivity.
  - destruct (entry_domain st h); [reflexivity | exact Ho].
  - destruct (access_result st h gpa k) as [[f hpa]|]; [|reflexivity].
    destruct (cache_lookup (hs_cache (m_harts st h)) gpa k); reflexivity.
Qed.

Lemma step_keeps_derivation :
  forall b st op, derived_phase (m_phase st) = true ->
    m_enforcement (step b st op) = m_enforcement st.
Proof.
  intros b st op Hph.
  assert (Ho : m_enforcement (invalid_phase st) = m_enforcement st)
    by (destruct (invalid_phase_cases st) as [E|E]; rewrite E; reflexivity).
  destruct op as [i|p| | | |h r v|h|h|h gpa k]; cbn [step].
  1-5: destruct (m_phase st); try discriminate; exact Ho.
  - destruct (m_phase st); try exact Ho.
    destruct (hs_entered (m_harts st h)); reflexivity.
  - destruct (m_phase st); try exact Ho; reflexivity.
  - destruct (entry_domain st h); [reflexivity | exact Ho].
  - destruct (access_result st h gpa k) as [[f hpa]|]; [|reflexivity].
    destruct (cache_lookup (hs_cache (m_harts st h)) gpa k); reflexivity.
Qed.

(** The sealed state never changes once made, whatever operations follow
    (canonical_state_immutable_after_sealing; narrowed: Model 0.3 has no
    switch). *)
Theorem sealed_immutable :
  forall b st ops s, reachable b st -> m_sealed st = Some s ->
    m_sealed (run b st ops) = Some s.
Proof.
  intros b st ops; revert st.
  induction ops as [|op rest IH]; intros st s Hr Hs; [exact Hs|].
  cbn [run]; apply IH; [apply reach_step; exact Hr|].
  rewrite step_keeps_sealed; [exact Hs|].
  apply (inv_sealed_phase b st (reachable_inv b st Hr)); congruence.
Qed.

(** Nor does the derivation. *)
Theorem derivation_immutable :
  forall b st ops e, reachable b st -> m_enforcement st = Some e ->
    m_enforcement (run b st ops) = Some e.
Proof.
  intros b st ops; revert st.
  induction ops as [|op rest IH]; intros st e Hr He; [exact He|].
  cbn [run]; apply IH; [apply reach_step; exact Hr|].
  rewrite step_keeps_derivation; [exact He|].
  apply (inv_enforcement_phase b st (reachable_inv b st Hr)); congruence.
Qed.

(** * Fail-closed (narrowing 1) *)

(** A refused access changes nothing, whether or not its hart has
    entered. *)
Theorem refused_access_unchanged :
  forall b st h gpa k, access_result st h gpa k = None ->
    step b st (OpAccess h gpa k) = st.
Proof. intros b st h gpa k H; cbn [step]; rewrite H; reflexivity. Qed.

(** An access never fails the machine: it succeeds or is refused, and the
    phase stays as it was (narrowing 1: Model 0.2's failure of an access
    without a valid running context has no counterpart). *)
Theorem access_never_fails :
  forall b st h gpa k, m_phase (step b st (OpAccess h gpa k)) = m_phase st.
Proof.
  intros b st h gpa k; cbn [step].
  destruct (access_result st h gpa k) as [[f hpa]|]; [|reflexivity].
  destruct (cache_lookup (hs_cache (m_harts st h)) gpa k); reflexivity.
Qed.

(** A refused entry fails the machine, and so does an entry in any phase
    but the derived one. In the derived phase an entry is refused when,
    for the VS domain bound to its hart (if any), the hart has entered
    already, or no fence followed its last write, or its hgatp does not
    read back that VS domain's root frame and VMID. *)
Theorem refused_entry_fails :
  forall b st h,
    (m_phase st <> PDerived \/
     forall s d, m_sealed st = Some s -> domain_of_hart s h = Some d ->
       hs_entered (m_harts st h) = true \/ hs_fenced (m_harts st h) = false \/
       hs_hgatp (m_harts st h) <> Some (vd_root_frame d, vd_vmid d)) ->
    m_phase (step b st (OpEnter h)) = PFailed.
Proof.
  intros b st h Hno; cbn [step].
  assert (E : entry_domain st h = None).
  { unfold entry_domain.
    destruct (m_phase st) eqn:Hp; try reflexivity.
    destruct Hno as [Hno|Hno]; [exfalso; apply Hno; reflexivity|].
    destruct (m_sealed st) as [s|] eqn:Hs; [|reflexivity].
    destruct (domain_of_hart s h) as [d|] eqn:Hd; [|reflexivity].
    destruct (Hno s d eq_refl Hd) as [R|[R|R]].
    - rewrite R; reflexivity.
    - rewrite R, andb_false_r; reflexivity.
    - destruct (hgatp_is (hs_hgatp (m_harts st h)) (vd_root_frame d)
                  (vd_vmid d)) eqn:G;
        [apply hgatp_is_iff in G; contradiction|].
      rewrite andb_false_r; reflexivity. }
  rewrite E; apply invalid_phase_failed.
Qed.

(** An entry whose conditions hold succeeds: the hart enters the VS domain
    bound to it, and the machine stays derived. *)
Theorem entry_succeeds :
  forall b st h s d, m_phase st = PDerived -> m_sealed st = Some s ->
    domain_of_hart s h = Some d -> hs_entered (m_harts st h) = false ->
    hs_fenced (m_harts st h) = true ->
    hs_hgatp (m_harts st h) = Some (vd_root_frame d, vd_vmid d) ->
    m_phase (step b st (OpEnter h)) = PDerived /\
    hs_entered (m_harts (step b st (OpEnter h)) h) = true /\
    hs_domain (m_harts (step b st (OpEnter h)) h) = Some (vd_id d).
Proof.
  intros b st h s d Hp Hs Hd Hn Hf Hg.
  assert (E : entry_domain st h = Some d).
  { unfold entry_domain; rewrite Hp, Hs, Hd, Hn, Hf, Hg; cbn.
    rewrite !N.eqb_refl; reflexivity. }
  cbn [step]; rewrite E, set_hart_same; cbn; auto.
Qed.

(** * The entry, restated *)

(** No access before an entry: an access of a hart that has not entered,
    or before the derivation, is refused (pre_fence_target_entry_denied's
    counterpart, with the entry below). *)
Theorem no_access_before_entry :
  forall st h gpa k,
    hs_entered (m_harts st h) = false \/ m_phase st <> PDerived ->
    access_result st h gpa k = None.
Proof.
  intros st h gpa k [Hn|Hp]; unfold access_result.
  - destruct (m_phase st), (m_sealed st), (m_enforcement st); try reflexivity.
    rewrite Hn; reflexivity.
  - destruct (m_phase st); try reflexivity; exfalso; apply Hp; reflexivity.
Qed.

(** A hart that no fence has followed since its last write, or a failed
    machine. *)
Definition unfenced (st : machine) (h : N) : Prop :=
  hs_fenced (m_harts st h) = false \/ m_phase st = PFailed.

Lemma unfenced_entry_fails :
  forall b st h, unfenced st h -> m_phase (step b st (OpEnter h)) = PFailed.
Proof.
  intros b st h [Hf|Hp].
  - apply refused_entry_fails; right; intros s d _ _; right; left; exact Hf.
  - rewrite (failed_terminal b st (OpEnter h) Hp); exact Hp.
Qed.

Lemma write_unfenced :
  forall b st h r v, unfenced (step b st (OpWriteRoot h r v)) h.
Proof.
  intros b st h r v; unfold unfenced; cbn [step].
  destruct (m_phase st); try (right; apply invalid_phase_failed).
  destruct (hs_entered (m_harts st h)); [right; reflexivity|].
  left; rewrite set_hart_same; reflexivity.
Qed.

Lemma unfenced_step :
  forall b st h op, op <> OpFence h -> unfenced st h ->
    unfenced (step b st op) h.
Proof.
  intros b st h op Hop [Hf|Hp];
    [|right; rewrite (failed_terminal b st op Hp); exact Hp].
  unfold unfenced.
  destruct op as [i|p| | | |h' r v|h'|h'|h' gpa k]; cbn [step].
  1-5: repeat match goal with
         | |- context [match ?x with _ => _ end] => destruct x
         end;
       first [left; exact Hf | right; reflexivity
             | right; apply invalid_phase_failed].
  - destruct (m_phase st); try (right; apply invalid_phase_failed).
    destruct (hs_entered (m_harts st h')); [right; reflexivity|left].
    destruct (N.eq_dec h h') as [->|Hne];
      [rewrite set_hart_same; reflexivity
      |rewrite (set_hart_other st h' h _ Hne); exact Hf].
  - destruct (m_phase st); try (right; apply invalid_phase_failed); left.
    assert (Hne : h <> h') by (intros ->; apply Hop; reflexivity).
    rewrite (set_hart_other st h' h _ Hne); exact Hf.
  - destruct (entry_domain st h') as [d|] eqn:Hed;
      [|right; apply invalid_phase_failed].
    left; destruct (N.eq_dec h h') as [->|Hne].
    + destruct (entry_domain_some st h' d Hed) as [s [_ [_ [_ [_ [Hf' _]]]]]].
      rewrite Hf in Hf'; discriminate.
    + rewrite (set_hart_other st h' h _ Hne); exact Hf.
  - destruct (access_result st h' gpa k) as [[f hpa]|]; [|left; exact Hf].
    destruct (cache_lookup (hs_cache (m_harts st h')) gpa k);
      [left; exact Hf|left].
    destruct (N.eq_dec h h') as [->|Hne];
      [rewrite set_hart_same; exact Hf
      |rewrite (set_hart_other st h' h _ Hne); exact Hf].
Qed.

Lemma unfenced_run :
  forall b h ops st, ~ In (OpFence h) ops -> unfenced st h ->
    unfenced (run b st ops) h.
Proof.
  intros b h ops; induction ops as [|op rest IH]; intros st Hn Hu; [exact Hu|].
  cbn [run]; apply IH.
  - intros E; apply Hn; right; exact E.
  - apply unfenced_step; [intros E; apply Hn; left; exact E | exact Hu].
Qed.

(** An entry after a root write fails unless a fence of that hart came
    between, whatever other operations came between (Model 0.2's
    pre_fence_target_entry_denied). *)
Theorem pre_fence_entry_denied :
  forall b st h r v ops, ~ In (OpFence h) ops ->
    m_phase (step b (run b (step b st (OpWriteRoot h r v)) ops) (OpEnter h))
      = PFailed.
Proof.
  intros b st h r v ops Hn.
  apply unfenced_entry_fails, unfenced_run; [exact Hn|].
  apply write_unfenced.
Qed.

(** An entered hart runs its own VS domain's root, VMID, and saved state:
    those of the VS domain bound to it, whose derived root is the one of
    the derivation of the sealed state (activation_completeness,
    root_domain_binding). *)
Theorem entry_binding :
  forall b st h, reachable b st -> hs_entered (m_harts st h) = true ->
    exists s e d,
      m_sealed st = Some s /\ m_enforcement st = Some e /\
      derive b s = Some e /\ In d (s_domains s) /\ vd_hart d = h /\
      root_of_domain e (vd_id d) = Some (root_of s d) /\
      hs_domain (m_harts st h) = Some (vd_id d) /\
      hs_hgatp (m_harts st h) = Some (vd_root_frame d, vd_vmid d) /\
      hs_vmid (m_harts st h) = Some (vd_vmid d) /\
      hs_saved (m_harts st h) = Some (vd_saved_frame d).
Proof.
  intros b st h Hr Hn; pose proof (reachable_inv b st Hr) as H.
  destruct (inv_entered b st H h Hn)
    as [s [e [d [Hs [He [Hd [Hh [_ [Hdom [Hvm [Hsv [Hgt _]]]]]]]]]]]].
  destruct (inv_enforcement b st H e He) as [s' [Hs' Hde]].
  rewrite Hs in Hs'; injection Hs' as Hs'; subst s'.
  exists s, e, d.
  split; [exact Hs|]; split; [exact He|]; split; [exact Hde|].
  split; [exact Hd|]; split; [exact Hh|].
  split; [exact (derived_root_binding b s e d Hde Hd)|].
  split; [exact Hdom|]; split; [exact Hgt|]; split; [exact Hvm | exact Hsv].
Qed.

(** One hart is bound to one VS domain (root_domain_binding). *)
Theorem entry_binding_unique :
  forall b st h s d d', reachable b st -> m_sealed st = Some s ->
    In d (s_domains s) -> In d' (s_domains s) ->
    vd_hart d = h -> vd_hart d' = h -> d = d'.
Proof.
  intros b st h s d d' Hr Hs Hd Hd' Hh Hh'.
  destruct (sealing_requires_validation b st s Hr Hs) as [i [p [_ [_ Hv]]]].
  pose proof (validate_accepted_sealed_ok b i p s Hv) as Hok.
  destruct (vsdomain_eq_dec d d') as [E|Hne]; [exact E|exfalso].
  destruct (sealed_domains_differ b s d d' Hok Hd Hd' Hne) as [_ [_ [Hx _]]].
  apply Hx; congruence.
Qed.

(** An access that succeeds is through the root of the hart's VS domain,
    entered after a fence: it is the access check of that VS domain over
    the derivation, whatever the hart's cache held before its fence
    (switch_freshness; I7 as Revision 1's R1.2 reads it, for each hart's
    one entry). *)
Theorem entry_freshness :
  forall b st h gpa k f hpa, reachable b st ->
    access_result st h gpa k = Some (f, hpa) ->
    exists s e d,
      m_sealed st = Some s /\ m_enforcement st = Some e /\
      In d (s_domains s) /\ vd_hart d = h /\
      root_of_domain e (vd_id d) = Some (root_of s d) /\
      hs_entered (m_harts st h) = true /\ hs_fenced (m_harts st h) = true /\
      hs_hgatp (m_harts st h) = Some (vd_root_frame d, vd_vmid d) /\
      access s e (vd_id d) gpa k = Some (f, hpa).
Proof.
  intros b st h gpa k f hpa Hr Ha.
  pose proof (reachable_inv b st Hr) as H.
  unfold access_result in Ha.
  destruct (m_phase st) eqn:Hp; try discriminate.
  destruct (m_sealed st) as [s|] eqn:Hs; try discriminate.
  destruct (m_enforcement st) as [e|] eqn:He; try discriminate.
  destruct (hs_entered (m_harts st h)) eqn:Hent; [|discriminate].
  destruct (inv_entered b st H h Hent)
    as [s' [e' [d [Hs' [He' [Hd [Hh [Hf [Hdom [_ [_ [Hgt Hc]]]]]]]]]]]].
  rewrite Hs in Hs'; injection Hs' as Hs'; subst s'.
  rewrite He in He'; injection He' as He'; subst e'.
  destruct (inv_enforcement b st H e He) as [s' [Hs' Hde]].
  rewrite Hs in Hs'; injection Hs' as Hs'; subst s'.
  rewrite Hdom in Ha.
  exists s, e, d.
  split; [reflexivity|]; split; [reflexivity|]; split; [exact Hd|].
  split; [exact Hh|]; split; [exact (derived_root_binding b s e d Hde Hd)|].
  split; [reflexivity|]; split; [exact Hf|]; split; [exact Hgt|].
  destruct (cache_lookup (hs_cache (m_harts st h)) gpa k) as [c|] eqn:Hl;
    [|exact Ha].
  injection Ha as Hf' Hhpa; subst f hpa.
  unfold cache_lookup in Hl; apply find_some in Hl as [Hin Hm].
  apply andb_true_iff in Hm as [Hg Hk]; apply N.eqb_eq in Hg.
  apply kind_eqb_eq in Hk.
  pose proof (Hc c Hin) as Hcc; rewrite Hg, Hk in Hcc; exact Hcc.
Qed.

(** * The saved state (narrowing 5) *)

(** Two entered harts hold different saved states: each runs its own VS
    domain's, and the sealed state's VS domains differ in their saved
    states' frames (saved_state_separation's counterpart). *)
Theorem entered_saved_separate :
  forall b st h1 h2, reachable b st -> h1 <> h2 ->
    hs_entered (m_harts st h1) = true -> hs_entered (m_harts st h2) = true ->
    hs_saved (m_harts st h1) <> hs_saved (m_harts st h2).
Proof.
  intros b st h1 h2 Hr Hne H1 H2.
  destruct (entry_binding b st h1 Hr H1)
    as [s [e [d1 [Hs [_ [_ [Hd1 [Hh1 [_ [_ [_ [_ Hsv1]]]]]]]]]]]].
  destruct (entry_binding b st h2 Hr H2)
    as [s' [e' [d2 [Hs' [_ [_ [Hd2 [Hh2 [_ [_ [_ [_ Hsv2]]]]]]]]]]]].
  rewrite Hs in Hs'; injection Hs' as Hs'; subst s'.
  destruct (sealing_requires_validation b st s Hr Hs) as [i [p [_ [_ Hv]]]].
  pose proof (validate_accepted_sealed_ok b i p s Hv) as Hok.
  rewrite Hsv1, Hsv2; intros E; injection E as E.
  destruct (vsdomain_eq_dec d1 d2) as [->|Hd]; [apply Hne; congruence|].
  destruct (sealed_domains_differ b s d1 d2 Hok Hd1 Hd2 Hd)
    as [_ [_ [_ [_ [_ [_ [_ Hx]]]]]]].
  exact (Hx E).
Qed.
