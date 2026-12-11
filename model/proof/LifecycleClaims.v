(* SPDX-License-Identifier: GPL-3.0-only *)
(*
 * Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
 *)

(*
 * Purpose: the six obligations of planning/mvp-m18-design.md, 4.12, as
 * statements about the lifecycle model, each a Theorem with its parts:
 * an entry after each lifecycle event (entry_after_events); the authority
 * that no step writes (authority_immutable); each action decided by hart
 * 0 under 4.4's checks, and taken by its hart in a phase that admits it,
 * one request at a time (request_safety); each
 * run's first entry at its start state, with nothing of an earlier run
 * acted on (first_entry_fresh); the install before every entry
 * (install_before_entry); no wait on a guest: the harts' own steps reach
 * a quiet state or a failed boot, and each decided restart, resume, and
 * notification completes (no_wait_on_guest); and those that Revision 7
 * names beside them (word_bounded, restart_bit_by_notice, run_rises).
 * Each part's statement is a Definition, and its Theorem has that type.
 * Bound: statements about the model's definitions alone, for a well-formed
 * configuration (wf) and the states that a run reaches (reach). A
 * statement about one state that rests on the invariant holds where the
 * boot has not failed (s_failed s = false): a failed boot takes no step.
 * The statements of no wait on a guest hold from every state that a run
 * reaches, a failed boot among their ends; the model has no clock, so
 * they give no wait a bound in time.
 * What holds by the step function's construction is stated too, and its
 * comment says so.
 * Imports: the standard library alone, and the lifecycle modules.
 *)

From Stdlib Require Import Bool List PeanoNat Lia.
Require Import LifecycleModel LifecycleFacts LifecycleInvariant
  LifecycleProgress.
Import ListNotations.

(* ------------------------------------------------------------------ *)
(* What the claims rest on                                             *)
(* ------------------------------------------------------------------ *)

(* The invariant at a state from which a step is taken. *)
Lemma inv_before : forall c s l s', wf c -> reach c s ->
  step s l = Some s' -> inv c s.
Proof.
  intros c s l s' W R S. exact (inv_reach c s W R (step_live s l s' S)).
Qed.

(* A VS-domain hart's own labels. *)
Definition own_label (d : nat) (l : label) : Prop :=
  match l with
  | LGuest x _ | LInstall x | LEnter x | LExit x | LServe x | LReport x =>
      x = d
  | _ => False
  end.

(* A function of the state, by the cases of its tests. *)
Ltac cases :=
  cbv beta zeta;
  repeat match goal with
  | |- context [if ?b then _ else _] => destruct b
  | |- context [match ?x with Some _ => _ | None => _ end] => destruct x
  | |- context [match ?x with (_, _) => _ end] => destruct x
  end.

(* Hart 0's steps change no VS-domain hart. *)
Lemma take_record_hart : forall s e pos r,
  s_hart (take_record s e pos r) = s_hart s.
Proof.
  intros s e pos [q|f n rq|n y yr|n dr|n]; cbn [take_record].
  - unfold on_request, deliver. cases; reflexivity.
  - unfold on_report. cases; reflexivity.
  - unfold on_noticed. cases; reflexivity.
  - unfold on_restarted. cases; reflexivity.
  - unfold on_shutdown. cases; reflexivity.
Qed.

(* A step changes a VS-domain hart only by that hart's own labels. *)
Lemma hart_step : forall s l s' d, step s l = Some s' ->
  own_label d l \/ s_hart s' d = s_hart s d.
Proof.
  intros s l s' d S. destruct l as [x g|x|x|x|x|x|e|t|]; cbn [own_label];
    try (destruct (Nat.eq_dec d x) as [E|X]; [left; congruence|right]).
  - apply step_guest_inv in S. destruct S as [_ [_ [_ ->]]].
    unfold guest_one. destruct g; cases; cbn; rewrite ?upd_ne by exact X;
      reflexivity.
  - apply step_install_inv in S. destruct S as [_ [_ [_ ->]]].
    cbn. rewrite upd_ne by exact X. reflexivity.
  - apply step_enter_inv in S. destruct S as [_ [_ [_ [_ ->]]]].
    cbn. rewrite upd_ne by exact X. reflexivity.
  - apply step_exit_inv in S. destruct S as [_ [_ [_ ->]]].
    cbn. rewrite upd_ne by exact X. reflexivity.
  - apply step_serve_inv in S. destruct S as [_ [_ [_ [r [rest [_ ->]]]]]].
    unfold serve_one. cbv beta zeta.
    destruct (h_ph (s_hart s x)) as [| | | |[]| | | |dr];
      destruct r as [[] rq n|y yr b n tag|sq a n tr]; cases; cbn;
      rewrite ?upd_ne by exact X; reflexivity.
  - apply step_report_inv in S. destruct S as [_ [_ [dr [_ ->]]]].
    cbn. rewrite upd_ne by exact X. reflexivity.
  - right. apply step_take_inv in S. destruct S as [_ [_ [r [rest [_ ->]]]]].
    rewrite take_record_hart. reflexivity.
  - right. apply step_post_inv in S.
    destruct S as [_ [_ [_ [_ [[p [_ ->]]|[_ ->]]]]]]; reflexivity.
  - right. apply step_fail_inv in S. destruct S as [_ ->]. reflexivity.
Qed.

(* Only the boot's install and the restart's step set a hart's G-stage
   root, each to the one that its copy publishes. *)
Lemma inst_step : forall s l s' d, step s l = Some s' ->
  h_inst (s_hart s' d) = h_inst (s_hart s d) \/
  (h_inst (s_hart s' d) = Some (c_root (s_pub s d) d) /\
   (l = LInstall d \/ l = LServe d)).
Proof.
  intros s l s' d S. destruct (hart_step s l s' d S) as [O|H];
    [|left; rewrite H; reflexivity].
  destruct l as [x g|x|x|x|x|x|x|x|]; cbn in O; try contradiction; subst x.
  - left. apply step_guest_inv in S. destruct S as [_ [_ [_ ->]]].
    unfold guest_one. destruct g; cases; cbn; rewrite ?upd_eq; reflexivity.
  - right. apply step_install_inv in S. destruct S as [_ [_ [_ ->]]].
    cbn. rewrite upd_eq. auto.
  - left. apply step_enter_inv in S. destruct S as [_ [_ [_ [_ ->]]]].
    cbn. rewrite upd_eq. reflexivity.
  - left. apply step_exit_inv in S. destruct S as [_ [_ [_ ->]]].
    cbn. rewrite upd_eq. reflexivity.
  - apply step_serve_inv in S. destruct S as [_ [_ [_ [r [rest [_ ->]]]]]].
    unfold serve_one. cbv beta zeta.
    destruct (h_ph (s_hart s d)) as [| | | |[]| | | |dr];
      destruct r as [[] rq n|y yr b n tag|sq a n tr]; cases; cbn;
      rewrite ?upd_eq; cbn; auto.
  - left. apply step_report_inv in S. destruct S as [_ [_ [dr [_ ->]]]].
    cbn. rewrite upd_eq. reflexivity.
Qed.

(* A paused or terminated hart's take of a record leaves its last event,
   or makes it a terminate, a resume, or a restart. *)
Lemma serve_stopped : forall s d r rest,
  h_ph (s_hart s d) = PPaused \/ h_ph (s_hart s d) = PTerm ->
  h_ev (s_hart (serve_one s d r rest) d) = h_ev (s_hart s d) \/
  h_ev (s_hart (serve_one s d r rest) d) = EvTerm \/
  h_ev (s_hart (serve_one s d r rest) d) = EvResume \/
  h_ev (s_hart (serve_one s d r rest) d) = EvRestart.
Proof.
  intros s d r rest P. unfold serve_one. cbv beta zeta.
  destruct P as [P|P]; rewrite P;
    destruct r as [[] rq n|y yr b n tag|sq a n tr]; cases; cbn;
    rewrite ?upd_eq; cbn; auto.
Qed.

(* A pending request's maker: its target's own restart, restartable, or
   another VS domain with the authority of a grant or a binding (4.4,
   check 3). *)
Definition made (c : config) (x : nat) (p : pend) : Prop :=
  (p_own p = true /\ p_req p = x /\ p_fn p = FRestart /\
   c_restartable c x = true) \/
  (p_own p = false /\ p_req p <> x /\
   authorized c (p_req p) x (p_fn p) (p_bits p) = true).

Lemma pend_made : forall c x ph run seq k o i p,
  proto_ok c x ph run seq k o i -> t_pend k = Some p -> made c x p.
Proof.
  intros c x ph run seq k o i p P E. unfold made.
  destruct (pr_pend _ _ _ _ _ _ _ _ P p E) as [_ [_ [_ [_ [_ [Ho Hn]]]]]].
  destruct (p_own p); [left|right].
  - destruct (Ho eq_refl) as [A [B C]]. auto.
  - destruct (Hn eq_refl) as [A B]. auto.
Qed.

(* ------------------------------------------------------------------ *)
(* An entry after each lifecycle event (4.12, row 1)                   *)
(* ------------------------------------------------------------------ *)

(* An entry after a resume: from the frame saved at the pause, in the run
   of the last entry (4.2). *)
Definition resume_entry : Prop := forall c s d s', wf c -> reach c s ->
  step s (LEnter d) = Some s' -> h_ev (s_hart s d) = EvResume ->
  h_frame (s_hart s' d) = h_pframe (s_hart s d) /\
  h_run (s_hart s' d) = h_lrun (s_hart s d).

Theorem entry_after_resume : resume_entry.
Proof.
  intros c s d s' W R S E.
  destruct (inv_local _ _ (inv_before c s _ s' W R S) d)
    as [_ [L2 [_ [L4 _]]]].
  apply step_enter_inv in S. destruct S as [_ [_ [_ [_ ->]]]].
  cbn. rewrite upd_eq. cbn. split; [apply L2; right; exact E|].
  symmetry. apply L4; rewrite E; discriminate.
Qed.

(* A run's first entry, after the boot or a restart: at the start state
   with the G-stage root installed, in a run one past the last entry's
   (4.2, 4.9). *)
Definition first_entry : Prop := forall c s d s', wf c -> reach c s ->
  step s (LEnter d) = Some s' ->
  h_ev (s_hart s d) = EvBoot \/ h_ev (s_hart s d) = EvRestart ->
  at_start c d (s_hart s' d) /\
  h_run (s_hart s' d) = S (h_lrun (s_hart s d)).

Theorem first_entry_start : first_entry.
Proof.
  intros c s d s' W R S E.
  destruct (inv_local _ _ (inv_before c s _ s' W R S) d)
    as [_ [_ [L3 [_ [L5 _]]]]].
  destruct (L3 E) as [C Rn]. unfold start_classes in C.
  apply step_enter_inv in S. destruct S as [_ [_ [P [_ ->]]]].
  cbn. rewrite upd_eq. unfold at_start. cbn. rewrite L5.
  destruct P as [P|P]; rewrite P; cbn; split; [|exact Rn|split|exact Rn];
    tauto.
Qed.

(* The events that leave a VS domain stopped: a pause, a terminate, and a
   shutdown. *)
Definition stopped_ev (v : event) : bool :=
  match v with EvPause | EvTerm | EvShut => true | _ => false end.

(* No entry while paused, terminated, or shut down. *)
Definition stopped_no_entry : Prop := forall c s d, wf c -> reach c s ->
  stopped_ev (h_ev (s_hart s d)) = true -> step s (LEnter d) = None.

Theorem no_entry_while_stopped : stopped_no_entry.
Proof.
  intros c s d W R E. destruct (step s (LEnter d)) eqn:S; [|reflexivity].
  destruct (inv_local _ _ (inv_before c s _ _ W R S) d) as [L1 _].
  apply step_enter_inv in S. destruct S as [_ [_ [[P|P] _]]];
    rewrite P in L1; destruct (h_ev (s_hart s d)); discriminate.
Qed.

(* A paused, terminated, or shut-down VS domain leaves that state only by
   a resume or a restart (4.1, 4.2). *)
Definition stopped_until : Prop := forall c s l s' d, wf c -> reach c s ->
  step s l = Some s' -> stopped_ev (h_ev (s_hart s d)) = true ->
  stopped_ev (h_ev (s_hart s' d)) = false ->
  h_ev (s_hart s' d) = EvResume \/ h_ev (s_hart s' d) = EvRestart.

Theorem stopped_until_resume_or_restart : stopped_until.
Proof.
  intros c s l s' d W R S E E'.
  destruct (inv_local _ _ (inv_before c s l s' W R S) d) as [L1 _].
  destruct (hart_step s l s' d S) as [O|H]; [|rewrite H in E'; congruence].
  destruct l as [x g|x|x|x|x|x|x|x|]; cbn in O; try contradiction; subst x.
  - apply step_guest_inv in S. destruct S as [_ [_ [P _]]].
    rewrite P in L1. destruct (h_ev (s_hart s d)); discriminate.
  - apply step_install_inv in S. destruct S as [_ [_ [P _]]].
    rewrite P in L1. destruct (h_ev (s_hart s d)); discriminate.
  - apply step_enter_inv in S. destruct S as [_ [_ [[P|P] _]]];
      rewrite P in L1; destruct (h_ev (s_hart s d)); discriminate.
  - apply step_exit_inv in S. destruct S as [_ [_ [P _]]].
    rewrite P in L1. destruct (h_ev (s_hart s d)); discriminate.
  - apply step_serve_inv in S. destruct S as [_ [_ [Sv [r [rest [_ ->]]]]]].
    assert (P : h_ph (s_hart s d) = PPaused \/ h_ph (s_hart s d) = PTerm).
    { destruct (h_ph (s_hart s d)); try discriminate Sv; auto;
        destruct (h_ev (s_hart s d)); discriminate. }
    destruct (serve_stopped s d r rest P) as [V|[V|[V|V]]]; rewrite V in *;
      auto; [congruence|discriminate E'].
  - apply step_report_inv in S. destruct S as [_ [_ [dr [P _]]]].
    rewrite P in L1. destruct (h_ev (s_hart s d)); discriminate.
Qed.

(* A shutdown is final: no step changes a shut-down hart's last event. *)
Definition shut_final : Prop := forall c s l s' d, wf c -> reach c s ->
  step s l = Some s' -> h_ev (s_hart s d) = EvShut ->
  h_ev (s_hart s' d) = EvShut.

Theorem shutdown_final : shut_final.
Proof.
  intros c s l s' d W R S E.
  destruct (hart_step s l s' d S) as [O|H]; [|rewrite H; exact E].
  destruct (inv_local _ _ (inv_before c s l s' W R S) d) as [L1 _].
  rewrite E in L1. destruct (h_ph (s_hart s d)) eqn:P; try discriminate L1.
  destruct l as [x g|x|x|x|x|x|x|x|]; cbn in O; try contradiction; subst x.
  - apply step_guest_inv in S. destruct S as [_ [_ [Q _]]]. congruence.
  - apply step_install_inv in S. destruct S as [_ [_ [Q _]]]. congruence.
  - apply step_enter_inv in S. destruct S as [_ [_ [[Q|Q] _]]]; congruence.
  - apply step_exit_inv in S. destruct S as [_ [_ [Q _]]]. congruence.
  - apply step_serve_inv in S. destruct S as [_ [_ [Q _]]].
    rewrite P in Q. discriminate Q.
  - apply step_report_inv in S. destruct S as [_ [_ [dr [Q _]]]].
    congruence.
Qed.

Theorem entry_after_events : resume_entry /\ first_entry /\
  stopped_no_entry /\ stopped_until /\ shut_final.
Proof.
  exact (conj entry_after_resume (conj first_entry_start
    (conj no_entry_while_stopped (conj stopped_until_resume_or_restart
       shutdown_final)))).
Qed.

(* ------------------------------------------------------------------ *)
(* The authority that no step writes (4.12, row 2)                     *)
(* ------------------------------------------------------------------ *)

(* No step, a guest's included, writes the sealed records or a published
   copy; it holds by the step function's construction. *)
Definition keeps_authority : Prop := forall s l s', step s l = Some s' ->
  s_seal s' = s_seal s /\ s_pub s' = s_pub s.

Theorem step_keeps_authority : keeps_authority.
Proof. exact step_seal. Qed.

(* Every state that a run reaches holds the configuration's sealed
   records, and each VS domain's copy of them. *)
Definition authority_reach : Prop := forall c s, reach c s ->
  s_seal s = c /\ forall d, s_pub s d = c.

Theorem authority_at_reach : authority_reach.
Proof.
  intros c s R. induction R as [|s l s' R [IH1 IH2] S].
  - split; [reflexivity|intros; reflexivity].
  - destruct (step_seal s l s' S) as [E1 E2]. rewrite E1, E2. auto.
Qed.

Theorem authority_immutable : keeps_authority /\ authority_reach.
Proof. exact (conj step_keeps_authority authority_at_reach). Qed.

(* ------------------------------------------------------------------ *)
(* Each action decided by hart 0 (4.12, row 3)                         *)
(* ------------------------------------------------------------------ *)

(* What hart 0 decided for a record that d's hart takes: an order, a
   NOTIFY, or a RESTART is the order of the request pending on d, with its
   maker; a notice is the one in flight to d, of a binding with a restart
   bit, in d's run. An answer is no action. *)
Definition made_by (c : config) (s : sys) (d : nat) (r : irec) : Prop :=
  if is_ans r then True
  else if is_ntc r then exists y yr rb,
    t_notice (s_track s d) = Some (y, yr) /\ c_rbit c y d = Some rb /\
    r = INotify y yr [rb] (t_run (s_track s d)) true
  else exists p, t_pend (s_track s d) = Some p /\ r = order_of p /\ made c d p.

(* Every action that a VS-domain hart takes was decided by hart 0 (4.4,
   4.7). *)
Definition action_decided : Prop := forall c s d s' r rest, wf c ->
  reach c s -> step s (LServe d) = Some s' -> s_in s d = r :: rest ->
  made_by c s d r.

Theorem every_action_decided : action_decided.
Proof.
  intros c s d s' r rest W R S E.
  pose proof (inv_proto _ _ (inv_before c s _ s' W R S) d) as P.
  apply step_serve_inv in S. destruct S as [_ [_ [Sv _]]].
  rewrite E in P. pose proof (not_stopped _ _ _ _ _ _ _ _ P Sv) as N.
  unfold made_by. destruct (is_ans r) eqn:An; [exact I|].
  destruct (is_ntc r) eqn:Nt.
  { destruct (ntc_head _ _ _ _ _ _ (pr_ntc _ _ _ _ _ _ _ _ P) Nt N)
      as [y [yr [rb [A [B [C _]]]]]]. exists y, yr, rb. auto. }
  destruct (is_ord r) eqn:Or.
  { destruct (ord_head _ _ _ _ (pr_ord _ _ _ _ _ _ _ _ P) Or N)
      as [p [Ep [_ [Er _]]]].
    exists p. split; [exact Ep|]. split; [exact Er|].
    exact (pend_made _ _ _ _ _ _ _ _ _ P Ep). }
  assert (Rs : is_rst r = true) by (destruct r as [[] ? ?|? ? ? ? []|? ? ? ?];
    cbn in Or, Nt, An |- *; congruence).
  assert (C : t_ph (s_track s d) = CRestarting).
  { destruct (t_ph (s_track s d)) eqn:T; trivial; exfalso;
      destruct (pr_norst _ _ _ _ _ _ _ _ P) as [F _];
      try (rewrite T; discriminate);
      rewrite (filter_nil_In _ _ _ r F (or_introl eq_refl)) in Rs;
      discriminate Rs. }
  destruct (rst_of _ _ _ _ _ _ _ _ P C) as [p [Ep [Fp Fl]]].
  exists p. split; [exact Ep|].
  split; [|exact (pend_made _ _ _ _ _ _ _ _ _ P Ep)].
  destruct (pr_pend _ _ _ _ _ _ _ _ P p Ep) as [_ [_ [Tr _]]].
  unfold order_of. rewrite Fp, Tr. cbn.
  destruct Fl as [[_ [I1 _]]|[[_ [I1 _]]|[[_ [I1 _]]|[_ [I1 _]]]]];
    try discriminate I1.
  injection I1 as -> _. reflexivity.
Qed.

(* A request that hart 0 delivers (4.4): its maker's own restart,
   restartable, with nothing pending on it and no notice to it; or another
   VS domain's request, authorized, on a target involved in nothing, in a
   phase that the function allows, and published in the target's run. A
   delivery is the take after which the requester awaits its answer. *)
Definition delivered_ok : Prop := forall c s e s' q rest, wf c ->
  reach c s -> step s (LTake e) = Some s' -> s_out s e = ORequest q :: rest ->
  s_failed s' = false -> t_await (s_track s' e) = true ->
  (q_own q = true /\ c_restartable c e = true /\
   t_pend (s_track s e) = None /\ t_notice (s_track s e) = None) \/
  (q_own q = false /\ q_tgt q <> e /\
   authorized c e (q_tgt q) (q_fn q) (q_bits q) = true /\
   involved (s_track s (q_tgt q)) = false /\
   phase_ok (q_fn q) (t_ph (s_track s (q_tgt q))) = true /\
   q_trun q = t_run (s_track s (q_tgt q))).

Theorem delivered_in_phase : delivered_ok.
Proof.
  intros c s e s' q rest W R S O F A.
  pose proof (inv_before c s _ s' W R S) as I.
  apply step_take_inv in S. destruct S as [_ [_ [r [rest' [O' ->]]]]].
  rewrite O in O'. injection O' as <- <-.
  remember (set_out (set_track s e (set_taken (S (t_taken (s_track s e)))
    (s_track s e))) e rest) as s0 eqn:E0.
  destruct (take0_facts c s e (ORequest q) rest s0 I O E0)
    as [Sl [_ [_ [_ [_ [Te [_ [Ox _]]]]]]]].
  revert F A. cbn [take_record]. unfold on_request. cbv beta zeta.
  rewrite Sl.
  destruct (requester_ok (s_track s0 e) e q) eqn:Rq; cbn [negb];
    [|intros F; discriminate F].
  destruct (requester_ok_true _ _ _ Rq) as [_ [_ [Aw _]]].
  remember (set_track s0 e (set_tseq (q_seq q) (s_track s0 e))) as s1 eqn:E1.
  assert (NA : t_await (s_track s1 e) = false).
  { rewrite E1. unfold set_track. cbn. rewrite upd_eq. exact Aw. }
  assert (KE : t_pend (s_track s1 e) = t_pend (s_track s e) /\
               t_notice (s_track s1 e) = t_notice (s_track s e)).
  { rewrite E1. unfold set_track. cbn. rewrite upd_eq, Te. auto. }
  assert (KT : forall x, x <> e -> s_track s1 x = s_track s x).
  { intros x X. rewrite E1. unfold set_track. cbn. rewrite upd_ne by exact X.
    exact (proj1 (Ox x X)). }
  destruct ((c_n c <=? q_tgt q) ||
            (func_eqb (q_fn q) FNotify && is_nil (q_bits q))) eqn:B1;
    [intros _ X; cbn in X; congruence|].
  destruct (negb (q_own q) && negb (q_tgt q =? e) &&
            (t_taken (s_track s e) <? t_mark (s_track s1 (q_tgt q)) e)) eqn:B2;
    [intros _ X; cbn in X; congruence|].
  destruct (decide c (s_track s1) e q) as [a|] eqn:Dc;
    [intros _ X; cbn in X; congruence|intros _ _].
  destruct (decide_deliver _ _ _ _ Dc) as [[Ow [Rs [Pn Nn]]]|
    [Ow [Tg [Au [Iv Ph]]]]]; [left|right].
  - destruct KE as [K1 K2]. rewrite <- K1, <- K2. auto.
  - rewrite KT in Iv, Ph, B2 by exact Tg.
    rewrite Ow, (proj2 (Nat.eqb_neq _ _) Tg) in B2. cbn in B2.
    apply Nat.ltb_ge in B2.
    destruct (rg_stale _ _ _ (inv_rings _ _ I) e 0 q) as [L1 L2];
      [rewrite O; reflexivity|exact Ow|exact Tg|].
    repeat split; auto. lia.
Qed.

(* No delivered request of another VS domain was published before its
   target's latest restart was decided (4.8). *)
Definition no_stale : Prop := forall c s e s' q rest, wf c -> reach c s ->
  step s (LTake e) = Some s' -> s_out s e = ORequest q :: rest ->
  s_failed s' = false -> t_await (s_track s' e) = true -> q_own q = false ->
  q_trun q = t_run (s_track s (q_tgt q)).

Theorem no_stale_delivery : no_stale.
Proof.
  intros c s e s' q rest W R S O F A Ow.
  destruct (delivered_in_phase c s e s' q rest W R S O F A)
    as [[Ow' _]|[_ [_ [_ [_ [_ T]]]]]]; [congruence|exact T].
Qed.

(* No VS domain is the target of a request and of a notice at once (4.4,
   check 4; 4.7). *)
Definition exclusive_target : Prop := forall c s t, wf c -> reach c s ->
  s_failed s = false ->
  t_pend (s_track s t) = None \/ t_notice (s_track s t) = None.

Theorem target_exclusive : exclusive_target.
Proof.
  intros c s t W R F. pose proof (inv_reach c s W R F) as I.
  destruct (t_notice (s_track s t)) as [[y yr]|] eqn:N;
    [left|right; reflexivity].
  exact (proj1 (pr_notice _ _ _ _ _ _ _ _ (inv_proto _ _ I t) y yr N)).
Qed.

(* A VS domain has at most one request pending at hart 0, and awaits its
   answer exactly then (4.4). *)
Definition one_outstanding : Prop := forall c s r, wf c -> reach c s ->
  s_failed s = false ->
  (t_await (s_track s r) = true <->
   exists t p, t_pend (s_track s t) = Some p /\ p_req p = r) /\
  (forall t1 t2 p1 p2, t_pend (s_track s t1) = Some p1 ->
     t_pend (s_track s t2) = Some p2 -> p_req p1 = r -> p_req p2 = r ->
     t1 = t2).

Theorem one_outstanding_request : one_outstanding.
Proof.
  intros c s r W R F. pose proof (inv_links _ _ (inv_reach c s W R F)) as L.
  split; [split|].
  - exact (ln_await _ L r).
  - intros [t [p [E Q]]]. rewrite <- Q. exact (proj1 (ln_reqr _ L t p E)).
  - intros t1 t2 p1 p2 E1 E2 Q1 Q2.
    apply (ln_uniq _ L t1 t2 p1 p2 E1 E2). congruence.
Qed.

(* The VS domains that hold a request pending at hart 0 whose target or
   requester is d. *)
Definition involving (s : sys) (d : nat) : list nat :=
  filter (fun t => match t_pend (s_track s t) with
                   | Some p => Nat.eqb t d || Nat.eqb (p_req p) d
                   | None => false
                   end) (seq 0 (c_n (s_seal s))).

(* Of two VS domains, at most one request involves a VS domain at a time,
   as its target or its requester (4.4). The MVP admits exactly two VS
   domains: BE_MVP_DOMAINS in mvp/src/mvp-layout.h, and the rule
   len(domains) == DOMAINS of mvp/tools/gen-scenario.py. For three, a run
   that LifecycleRestart computes has two (three_domains_two_requests):
   the obligation is stated here for two VS domains alone. *)
Definition one_involves : Prop := forall c s d, wf c -> c_n c = 2 ->
  reach c s -> s_failed s = false -> d < 2 -> length (involving s d) <= 1.

Theorem one_request_involves : one_involves.
Proof.
  intros c s d W N R F D. pose proof (inv_reach c s W R F) as I.
  pose proof (inv_links _ _ I) as L.
  assert (X : forall t t' p p', t <> t' -> t_pend (s_track s t) = Some p ->
    t_pend (s_track s t') = Some p' -> p_req p' = t -> p_req p < 2 ->
    p_req p <> t /\ p_req p <> t').
  { intros t t' p p' T E E' Q _. split; intro Z.
    - apply T. apply (ln_uniq _ L t t' p p' E E'). congruence.
    - destruct (pr_pend _ _ _ _ _ _ _ _ (inv_proto _ _ I t') p' E')
        as [_ [_ [_ [_ [_ [Ho _]]]]]].
      apply (ln_mutual _ L t' p' p E'); [|rewrite Q; exact E|exact Z].
      destruct (p_own p'); [|reflexivity]. destruct (Ho eq_refl). congruence. }
  assert (Q2 : forall x p, t_pend (s_track s x) = Some p -> p_req p < 2).
  { intros x p E. rewrite <- N.
    exact (proj1 (proj2 (pr_pend _ _ _ _ _ _ _ _ (inv_proto _ _ I x) p E))). }
  unfold involving. rewrite (inv_seal _ _ I), N. cbn [seq filter].
  destruct (t_pend (s_track s 0)) as [p0|] eqn:E0;
    destruct (t_pend (s_track s 1)) as [p1|] eqn:E1;
    [|repeat match goal with |- context [if ?b then _ else _] => destruct b
     end; cbn; lia ..].
  pose proof (X 0 1 p0 p1 ltac:(lia) E0 E1).
  pose proof (X 1 0 p1 p0 ltac:(lia) E1 E0).
  pose proof (Q2 0 p0 E0). pose proof (Q2 1 p1 E1).
  destruct (Nat.eqb_spec 0 d), (Nat.eqb_spec (p_req p0) d),
    (Nat.eqb_spec 1 d), (Nat.eqb_spec (p_req p1) d); cbn; lia.
Qed.

(* The phases in which its hart takes each record that hart 0 sends:
   PAUSE in HS mode; TERMINATE in HS mode or paused; RESUME paused;
   RESTART in its own restart's wait, paused, or terminated; a NOTIFY or
   a notice in HS mode, in a wait, or paused; an answer in a wait (4.1,
   4.4, 4.7). *)
Definition admits (r : irec) (ph : phase) : bool :=
  match r, ph with
  | IOrder FPause _ _, PHS => true
  | IOrder FTerm _ _, (PHS | PPaused) => true
  | IOrder FResume _ _, PPaused => true
  | IOrder FRestart _ _, (PWait true | PPaused | PTerm) => true
  | INotify _ _ _ _ _, (PHS | PWait _ | PPaused) => true
  | IAnswer _ _ _ _, PWait _ => true
  | _, _ => false
  end.

(* Every record that a VS-domain hart takes is admitted by its phase: a
   take of any other leaves the boot failed. It holds by serve_one's
   construction. *)
Definition action_admitted : Prop := forall s d s' r rest,
  step s (LServe d) = Some s' -> s_in s d = r :: rest ->
  s_failed s' = false -> admits r (h_ph (s_hart s d)) = true.

Theorem every_action_admitted : action_admitted.
Proof.
  intros s d s' r rest S E F.
  apply step_serve_inv in S. destruct S as [_ [_ [_ [r' [rest' [E' ->]]]]]].
  rewrite E in E'. injection E' as <- <-. revert F. unfold serve_one.
  destruct (h_ph (s_hart s d)) as [| | | |[]| | | |dr];
    destruct r as [[] rq n|y yr b n tag|sq a n tr]; cbn; cases; intros F;
    first [reflexivity|discriminate F].
Qed.

Theorem request_safety : action_decided /\ delivered_ok /\
  exclusive_target /\ one_outstanding /\ one_involves /\ action_admitted.
Proof.
  exact (conj every_action_decided (conj delivered_in_phase
    (conj target_exclusive (conj one_outstanding_request
       (conj one_request_involves every_action_admitted))))).
Qed.

(* ------------------------------------------------------------------ *)
(* Each run's first entry, and nothing of an earlier run (4.12, row 4) *)
(* ------------------------------------------------------------------ *)

(* Every record in a VS domain's rings names its hart's run (a RESTART,
   the run that it starts; an answer, the hart's sequence too) (4.4,
   4.8). *)
Definition records_runs : Prop := forall c s d, wf c -> reach c s ->
  s_failed s = false ->
  (forall r, In r (s_in s d) ->
     in_run_ok (h_run (s_hart s d)) (h_seq (s_hart s d)) r) /\
  (forall r, In r (s_out s d) -> out_run_ok (h_run (s_hart s d)) r).

Theorem records_name_runs : records_runs.
Proof.
  intros c s d W R F. pose proof (inv_proto _ _ (inv_reach c s W R F) d) as P.
  split; [intros r Ir; exact (proj1 (pr_in _ _ _ _ _ _ _ _ P r Ir))|].
  exact (pr_out _ _ _ _ _ _ _ _ P).
Qed.

(* When a restart's RESTART is posted, every request of another VS domain
   to the restarted one that is left in a ring names its new run: none
   was published before the restart was decided (4.8). *)
Definition none_stale_at_post : Prop := forall c s t s', wf c ->
  reach c s -> step s (LPost t) = Some s' -> forall e q, e <> t ->
  In (ORequest q) (s_out s e) -> q_tgt q = t -> q_own q = false ->
  q_trun q = t_run (s_track s t).

Theorem nothing_stale_at_restart : none_stale_at_post.
Proof.
  intros c s t s' W R S e q Et Iq Tq Ow.
  pose proof (inv_before c s _ s' W R S) as I.
  apply step_post_inv in S. destruct S as [_ [_ [_ [D _]]]].
  rewrite drained_spec, (inv_seal _ _ I) in D.
  assert (Le : e < c_n c).
  { destruct (Nat.lt_ge_cases e (c_n c)) as [L|L]; [exact L|].
    rewrite (rg_range _ _ _ (inv_rings _ _ I) e L) in Iq. destruct Iq. }
  destruct (In_nth_error _ _ Iq) as [i Ni].
  destruct (rg_stale _ _ _ (inv_rings _ _ I) e i q Ni Ow) as [L1 L2];
    [congruence|].
  rewrite Tq in L1, L2. specialize (D e Le Et). lia.
Qed.

(* The restart's step on its hart changes no other hart, no ring but its
   own inbound one, and nothing of hart 0 (4.9); it holds by the step
   function's construction. *)
Definition keeps_peers : Prop := forall s d s' rq n rest,
  step s (LServe d) = Some s' -> s_in s d = IOrder FRestart rq n :: rest ->
  s_failed s' = false ->
  (forall x, x <> d -> s_hart s' x = s_hart s x /\ s_in s' x = s_in s x) /\
  s_track s' = s_track s /\ s_out s' = s_out s.

Theorem restart_keeps_peers : keeps_peers.
Proof.
  intros s d s' rq n rest S E F.
  apply step_serve_inv in S. destruct S as [_ [_ [_ [r [rest' [E' ->]]]]]].
  rewrite E in E'. injection E' as <- <-. revert F. unfold serve_one.
  cbv beta zeta iota.
  destruct (h_ph (s_hart s d)) as [| | | |[]| | | |dr]; cases; intros F;
    try discriminate F;
    (split; [intros x X; cbn; rewrite !upd_ne by exact X; auto|
             split; reflexivity]).
Qed.

Theorem first_entry_fresh : first_entry /\ records_runs /\ no_stale /\
  none_stale_at_post /\ keeps_peers.
Proof.
  exact (conj first_entry_start (conj records_name_runs
    (conj no_stale_delivery (conj nothing_stale_at_restart
       restart_keeps_peers)))).
Qed.

(* ------------------------------------------------------------------ *)
(* The install before every entry (4.12, row 5)                        *)
(* ------------------------------------------------------------------ *)

(* Every entry is from a hart that its boot's install, or its restart's
   step, has installed with its sealed G-stage root. *)
Definition entry_inst : Prop := forall c s d s', reach c s ->
  step s (LEnter d) = Some s' -> installed c d (s_hart s d).

Theorem entry_installed : entry_inst.
Proof.
  intros c s d s' R S. apply step_enter_inv in S.
  destruct S as [_ [_ [_ [In _]]]].
  rewrite (proj2 (authority_at_reach c s R) d) in In. exact In.
Qed.

(* No step clears a hart's G-stage root, or sets another one. *)
Definition inst_kept : Prop := forall c s l s' d x, wf c -> reach c s ->
  step s l = Some s' -> h_inst (s_hart s d) = Some x ->
  h_inst (s_hart s' d) = Some x.

Theorem installed_kept : inst_kept.
Proof.
  intros c s l s' d x W R S E.
  destruct (inst_step s l s' d S) as [K|[K _]]; [congruence|].
  destruct (inv_local _ _ (inv_before c s l s' W R S) d)
    as [_ [_ [_ [_ [L5 _]]]]].
  rewrite K, (proj2 (authority_at_reach c s R) d). rewrite L5 in E.
  unfold inst_of in E. destruct (h_ph (s_hart s d)); congruence.
Qed.

(* A hart's first G-stage root is set by its boot's install. *)
Definition by_install : Prop := forall c s l s' d, wf c -> reach c s ->
  step s l = Some s' -> h_inst (s_hart s d) = None ->
  h_inst (s_hart s' d) <> None -> l = LInstall d.

Theorem installed_by_install : by_install.
Proof.
  intros c s l s' d W R S E N.
  destruct (inst_step s l s' d S) as [K|[_ [L|L]]];
    [congruence|exact L|subst l].
  destruct (inv_local _ _ (inv_before c s _ s' W R S) d)
    as [_ [_ [_ [_ [L5 _]]]]].
  apply step_serve_inv in S. destruct S as [_ [_ [Sv _]]].
  rewrite L5 in E. destruct (h_ph (s_hart s d)); discriminate.
Qed.

Theorem install_before_entry : entry_inst /\ inst_kept /\ by_install.
Proof.
  exact (conj entry_installed (conj installed_kept installed_by_install)).
Qed.

(* ------------------------------------------------------------------ *)
(* Further statements of Revision 7                                    *)
(* ------------------------------------------------------------------ *)

(* A VS domain's word holds only bits that a binding to it names, its
   restart bits included (4.7). *)
Definition word_ok : Prop := forall c s d, wf c -> reach c s ->
  s_failed s = false -> incl (h_word (s_hart s d)) (bits_to c d).

Theorem word_bounded : word_ok.
Proof.
  intros c s d W R F.
  destruct (inv_local _ _ (inv_reach c s W R F) d) as [_ [_ [_ [_ [_ B]]]]].
  exact B.
Qed.

(* A restart bit reaches a VS domain only by a notice: a notice carries
   exactly the restart bit of the binding from the restarted VS domain,
   and is the one in flight to its receiver, but in a stopped hart's
   leftovers; any other NOTIFY carries bits of its binding's mask, and
   no restart bit (4.7). *)
Definition rbit_notice : Prop := forall c s x y yr b n tag, wf c ->
  reach c s -> s_failed s = false -> In (INotify y yr b n tag) (s_in s x) ->
  (tag = true -> exists rb, c_rbit c y x = Some rb /\ b = [rb] /\
     (h_ph (s_hart s x) <> PStop -> t_notice (s_track s x) = Some (y, yr))) /\
  (tag = false -> incl b (c_mask c y x) /\
     forall rb, c_rbit c y x = Some rb -> ~ In rb b).

Theorem restart_bit_by_notice : rbit_notice.
Proof.
  intros c s x y yr b n tag W R F Ir. pose proof (inv_reach c s W R F) as I.
  pose proof (inv_proto _ _ I x) as P.
  destruct (pr_in _ _ _ _ _ _ _ _ P _ Ir) as [_ Rk]. cbn in Rk.
  split; intros ->.
  - destruct Rk as [rb [B ->]]. exists rb. split; [exact B|].
    split; [reflexivity|]. intros Ns.
    assert (Nc : t_ph (s_track s x) <> CStop).
    { intro C. pose proof (pr_stop _ _ _ _ _ _ _ _ P C) as St.
      destruct (h_ph (s_hart s x)); cbn in St; tauto. }
    assert (Inf : In (INotify y yr [rb] n true) (filter is_ntc (s_in s x)))
      by (apply filter_In; auto).
    pose proof (pr_ntc _ _ _ _ _ _ _ _ P) as Nf. unfold ntc_flow in Nf.
    destruct (t_notice (s_track s x)) as [[y' yr']|];
      [destruct Nf as [rb' [_ [[Nf _]|[Nf _]]]]|destruct Nf as [_ [Nf|Nf]]];
      rewrite ?Nf in Inf; cbn in Inf; try contradiction;
      destruct Inf as [Inf|[]]; congruence.
  - destruct Rk as [Mk Ib]. split; [exact Ib|]. intros rb B Inb.
    destruct W as [_ [_ [_ [Wr _]]]]. destruct (Wr _ _ _ B) as [_ [_ Nm]].
    exact (Nm (Ib rb Inb)).
Qed.

(* The writes of upd, resolved at the index read. *)
Ltac upd_cases :=
  repeat match goal with
  | |- context [upd ?f ?k ?v ?k] => rewrite upd_eq
  | |- context [upd ?f ?k ?v ?x] =>
      destruct (Nat.eq_dec x k) as [<-|?];
      [rewrite upd_eq|rewrite upd_ne by assumption]
  end.

(* Hart 0's run of a VS domain rises only by one, at its take of a
   restart's request, which leaves the VS domain restarting (4.4, 4.9);
   it holds by the step function's construction. *)
Definition runs_rise : Prop := forall s l s' t, step s l = Some s' ->
  t_run (s_track s' t) = t_run (s_track s t) \/
  (t_run (s_track s' t) = S (t_run (s_track s t)) /\
   t_ph (s_track s' t) = CRestarting /\ exists e, l = LTake e).

Theorem run_rises : runs_rise.
Proof.
  intros s l s' t S. destruct l as [x g|x|x|x|x|x|e|x|].
  - left. apply step_guest_inv in S. destruct S as [_ [_ [_ ->]]].
    unfold guest_one. destruct g; cases; reflexivity.
  - left. apply step_install_inv in S. destruct S as [_ [_ [_ ->]]].
    reflexivity.
  - left. apply step_enter_inv in S. destruct S as [_ [_ [_ [_ ->]]]].
    reflexivity.
  - left. apply step_exit_inv in S. destruct S as [_ [_ [_ ->]]].
    reflexivity.
  - left. apply step_serve_inv in S.
    destruct S as [_ [_ [_ [r [rest [_ ->]]]]]].
    unfold serve_one. cbv beta zeta.
    destruct (h_ph (s_hart s x)) as [| | | |[]| | | |dr];
      destruct r as [[] rq n|y yr b n tag|sq a n tr]; cases; reflexivity.
  - left. apply step_report_inv in S. destruct S as [_ [_ [dr [_ ->]]]].
    reflexivity.
  - apply step_take_inv in S. destruct S as [_ [_ [r [rest [_ ->]]]]].
    destruct r as [q|f n rq|n y yr|n dr|n];
      cbv beta zeta iota delta [take_record on_request deliver answer_to await
        on_report on_noticed on_restarted notices notice_track on_shutdown];
      cases; cbn; upd_cases; cases; cbn;
      first [left; reflexivity|right; repeat split; eauto].
  - left. apply step_post_inv in S.
    destruct S as [_ [_ [_ [_ [[p [_ ->]]|[_ ->]]]]]]; cbn; upd_cases;
      reflexivity.
  - left. apply step_fail_inv in S. destruct S as [_ ->]. reflexivity.
Qed.

(* ------------------------------------------------------------------ *)
(* No wait on a guest (4.12, row 6)                                    *)
(* ------------------------------------------------------------------ *)

(* From every state that a run reaches, the harts' own steps alone, with
   no guest's step and no failure label, reach a quiet state or a failed
   boot: every ring taken, but a shut-down hart's inbound leftovers;
   every hart at rest; nothing in flight at hart 0 (I52, without its
   bounds: the model has no clock). *)
Definition settles : Prop := forall c s, wf c -> reach c s ->
  exists s', hrun s s' /\ (s_failed s' = true \/ quiet c s').

Theorem harts_settle : settles.
Proof.
  exact reach_quiet.
Qed.

(* Along the harts' own steps, hart 0's run of a VS domain never falls. *)
Lemma hrun_run : forall s s' t, hrun s s' ->
  t_run (s_track s t) <= t_run (s_track s' t).
Proof.
  intros s s' t H. induction H as [s|s l s1 s2 _ S _ IH]; [lia|].
  destruct (run_rises s l s1 t S) as [E|[E _]]; lia.
Qed.

(* No hart label shuts a hart down: only its guest's shutdown does. *)
Lemma hrun_stop : forall s s' d, hrun s s' ->
  h_ph (s_hart s d) <> PStop -> h_ph (s_hart s' d) <> PStop.
Proof.
  intros s s' d H. induction H as [s|s l s1 s2 Hl S _ IH]; [tauto|].
  intros N. apply IH. clear IH.
  destruct (hart_step s l s1 d S) as [O|E]; [|rewrite E; exact N].
  destruct l as [x g|x|x|x|x|x|x|x|]; cbn in O, Hl; try contradiction;
    try discriminate Hl; subst x.
  - apply step_install_inv in S. destruct S as [_ [_ [_ ->]]].
    cbn. rewrite upd_eq. cbn. congruence.
  - apply step_enter_inv in S. destruct S as [_ [_ [_ [_ ->]]]].
    cbn. rewrite upd_eq. cbn. congruence.
  - apply step_exit_inv in S. destruct S as [_ [_ [_ ->]]].
    cbn. rewrite upd_eq. cbn. congruence.
  - apply step_serve_inv in S. destruct S as [_ [_ [_ [r [rest [_ ->]]]]]].
    unfold serve_one. cbv beta zeta.
    destruct (h_ph (s_hart s d)) as [| | | |[]| | | |dr] eqn:P;
      destruct r as [[] rq n|y yr b n tag|sq a n tr]; cases; cbn;
      rewrite ?upd_eq; cbn; congruence.
  - apply step_report_inv in S. destruct S as [_ [_ [dr [_ ->]]]].
    cbn. rewrite upd_eq. cbn. congruence.
Qed.

(* A decided restart completes: hart 0 no longer holds its VS domain
   restarting, the hart runs the new run, the request is no longer
   pending, its requester awaits nothing, and every notice is taken
   (4.4, 4.7, 4.9). The boot's end, which a decided restart holds back
   (4.10), is not a state of the model. *)
Definition restart_done : Prop := forall c s t, wf c -> reach c s ->
  t_ph (s_track s t) = CRestarting -> exists s', hrun s s' /\
  (s_failed s' = true \/
   (t_ph (s_track s' t) <> CRestarting /\
    t_run (s_track s t) <= h_run (s_hart s' t) /\
    t_pend (s_track s' t) = None /\
    (forall p, t_pend (s_track s t) = Some p ->
       t_await (s_track s' (p_req p)) = false) /\
    forall x, x < c_n c -> t_notice (s_track s' x) = None)).

Theorem restart_completes : restart_done.
Proof.
  intros c s t W R Cr. destruct (s_failed s) eqn:F.
  { exists s. split; [constructor|left; exact F]. }
  pose proof (inv_reach c s W R F) as I. pose proof (inv_proto _ _ I t) as Pr.
  destruct (t_pend (s_track s t)) as [p|] eqn:E;
    [|exfalso; exact (pr_restarting _ _ _ _ _ _ _ _ Pr Cr E)].
  destruct (pr_pend _ _ _ _ _ _ _ _ Pr p E) as [T [Rq _]].
  destruct (reach_quiet c s W R) as [s' [H [Fs|Q]]];
    [exists s'; split; [exact H|left; exact Fs]|].
  exists s'. split; [exact H|].
  destruct (s_failed s') eqn:Fs; [left; reflexivity|right].
  pose proof (inv_reach c s' W (hrun_reach c s s' R H) Fs) as I'.
  destruct (Q t T) as [_ [_ [_ Nt]]]. apply no_flight_spec in Nt.
  destruct Nt as [Pn [_ [_ [_ Nr]]]].
  split; [exact Nr|]. split.
  { rewrite <- (pr_run _ _ _ _ _ _ _ _ (inv_proto _ _ I' t) Nr).
    exact (hrun_run s s' t H). }
  split; [exact Pn|]. split.
  - intros p' E'. assert (p' = p) as -> by congruence.
    destruct (Q (p_req p) Rq) as [_ [_ [_ Nq]]].
    apply no_flight_spec in Nq. tauto.
  - intros x X. destruct (Q x X) as [_ [_ [_ Nx]]].
    apply no_flight_spec in Nx. tauto.
Qed.

(* A request pending on t no longer pending, and its answer taken by its
   requester: the requester awaits nothing, and its hart is at rest, not
   shut down, with nothing left to take. *)
Definition answered (s : sys) (t : nat) (p : pend) : Prop :=
  t_pend (s_track s t) = None /\ t_await (s_track s (p_req p)) = false /\
  rests (h_ph (s_hart s (p_req p))) = true /\
  h_ph (s_hart s (p_req p)) <> PStop /\ s_in s (p_req p) = [].

(* A request on another VS domain, other than a restart, is answered by
   the harts' own steps alone: its requester waits for it, so its hart
   is not shut down, and no hart label shuts it down. *)
Lemma other_answered : forall c s t p, wf c -> reach c s ->
  t_pend (s_track s t) = Some p -> p_fn p <> FRestart ->
  exists s', hrun s s' /\ (s_failed s' = true \/ answered s' t p).
Proof.
  intros c s t p W R E Nr. destruct (s_failed s) eqn:F.
  { exists s. split; [constructor|left; exact F]. }
  pose proof (inv_reach c s W R F) as I.
  destruct (pr_pend _ _ _ _ _ _ _ _ (inv_proto _ _ I t) p E)
    as [T [Rq [_ [_ [_ [Own _]]]]]].
  assert (O : p_own p = false).
  { destruct (p_own p) eqn:Ow; [|reflexivity].
    destruct (Own eq_refl) as [_ [Fr _]]. contradiction. }
  destruct (ln_reqr _ (inv_links _ _ I) t p E) as [Aw Rr].
  destruct (Rr O) as [Cr _].
  assert (Ns : h_ph (s_hart s (p_req p)) <> PStop).
  { intros P. pose proof (pr_waiter _ _ _ _ _ _ _ _
      (inv_proto _ _ I (p_req p)) Aw ltac:(congruence)) as Wt.
    rewrite P in Wt. cbn in Wt. exact Wt. }
  destruct (reach_quiet c s W R) as [s' [H [Fs|Q]]];
    [exists s'; split; [exact H|left; exact Fs]|].
  exists s'. split; [exact H|right].
  destruct (Q t T) as [_ [_ [_ Nt]]]. apply no_flight_spec in Nt.
  destruct (Q (p_req p) Rq) as [_ [Ir [Rs Nq]]]. apply no_flight_spec in Nq.
  pose proof (hrun_stop s s' (p_req p) H Ns) as Ns'.
  exact (conj (proj1 Nt) (conj (proj1 (proj2 Nq))
    (conj Rs (conj Ns' (Ir Ns'))))).
Qed.

(* A decided resume completes: no longer pending at hart 0, and its
   answer taken by its requester (4.4). *)
Definition resume_done : Prop := forall c s t p, wf c -> reach c s ->
  t_pend (s_track s t) = Some p -> p_fn p = FResume ->
  exists s', hrun s s' /\ (s_failed s' = true \/ answered s' t p).

Theorem resume_completes : resume_done.
Proof.
  intros c s t p W R E Fn. apply (other_answered c s t p W R E).
  rewrite Fn. discriminate.
Qed.

(* A decided notification completes likewise (4.4, 4.7). *)
Definition notify_done : Prop := forall c s t p, wf c -> reach c s ->
  t_pend (s_track s t) = Some p -> p_fn p = FNotify ->
  exists s', hrun s s' /\ (s_failed s' = true \/ answered s' t p).

Theorem notification_completes : notify_done.
Proof.
  intros c s t p W R E Fn. apply (other_answered c s t p W R E).
  rewrite Fn. discriminate.
Qed.

(* No wait on a guest (4.12, row 6): the harts settle, and each decided
   restart, resume, and notification completes, by the harts' own steps
   alone. *)
Theorem no_wait_on_guest : settles /\ restart_done /\ resume_done /\
  notify_done.
Proof.
  exact (conj harts_settle (conj restart_completes
    (conj resume_completes notification_completes))).
Qed.
