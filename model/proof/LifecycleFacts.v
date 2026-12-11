(* SPDX-License-Identifier: GPL-3.0-only *)
(*
 * Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
 *)

(*
 * Purpose: facts of the lifecycle model's definitions, for the
 * statements of the modules that follow (planning/mvp-m18-design.md,
 * 4.12): the pointwise update, the words of bits as sets, the boolean
 * tests and what each says, the decision's cases, a step of each label
 * and its form, and runs of labels.
 * Bound: lemmas of LifecycleModel's definitions alone; no premise.
 * Imports: the standard library alone, and LifecycleModel.
 *)

From Stdlib Require Import Bool List PeanoNat Lia.
Require Import LifecycleModel.
Import ListNotations.

(* ------------------------------------------------------------------ *)
(* Updates, words, and boolean tests                                   *)
(* ------------------------------------------------------------------ *)

Lemma upd_eq : forall (A : Type) (f : nat -> A) k v, upd f k v k = v.
Proof.
  intros A f k v. unfold upd. rewrite Nat.eqb_refl. reflexivity.
Qed.

Lemma upd_ne : forall (A : Type) (f : nat -> A) k v x,
  x <> k -> upd f k v x = f x.
Proof.
  intros A f k v x H. unfold upd. apply Nat.eqb_neq in H. rewrite H.
  reflexivity.
Qed.

Lemma memb_spec : forall x b, memb x b = true <-> In x b.
Proof.
  intros x b. unfold memb. rewrite existsb_exists. split.
  - intros [y [Hy He]]. apply Nat.eqb_eq in He. subst. exact Hy.
  - intros H. exists x. split; [exact H | apply Nat.eqb_refl].
Qed.

Lemma subsetb_spec : forall a b, subsetb a b = true <-> incl a b.
Proof.
  intros a b. unfold subsetb, incl. rewrite forallb_forall. split.
  - intros H x Hx. apply memb_spec. apply H. exact Hx.
  - intros H x Hx. apply memb_spec. apply H. exact Hx.
Qed.

Lemma is_nil_spec : forall (A : Type) (l : list A), is_nil l = true <-> l = [].
Proof.
  intros A [|x l]; simpl; split; intro H; congruence.
Qed.

Lemma is_some_spec : forall (A : Type) (o : option A),
  is_some o = false <-> o = None.
Proof.
  intros A [x|]; simpl; split; intro H; congruence.
Qed.

Lemma func_eqb_spec : forall a b, func_eqb a b = true <-> a = b.
Proof.
  intros [] []; simpl; split; intro H; congruence.
Qed.

Lemma cphase_eqb_spec : forall a b, cphase_eqb a b = true <-> a = b.
Proof.
  intros [] []; simpl; split; intro H; congruence.
Qed.

Lemma installedb_spec : forall c d h,
  installedb c d h = true <-> installed c d h.
Proof.
  intros c d h. unfold installedb, installed.
  destruct (h_inst h) as [r|]; split; intro H; try discriminate.
  - apply Nat.eqb_eq in H. subst. reflexivity.
  - injection H as H. subst. apply Nat.eqb_refl.
Qed.

Lemma involved_false : forall k, involved k = false <->
  t_pend k = None /\ t_await k = false /\ t_notice k = None.
Proof.
  intros k. unfold involved.
  destruct (t_pend k), (t_await k), (t_notice k); simpl;
    intuition congruence.
Qed.

Lemma eligible_true : forall k, eligible k = true <->
  (t_ph k = CRun \/ t_ph k = CPaused) /\ involved k = false.
Proof.
  intros k. unfold eligible. rewrite andb_true_iff, orb_true_iff,
    !cphase_eqb_spec, negb_true_iff. tauto.
Qed.

Lemma phase_ok_stopped : forall f,
  phase_ok f CRestarting = false /\ phase_ok f CStop = false.
Proof.
  intros []; split; reflexivity.
Qed.

(* Solves a goal of equalities that hold by reflexivity, joined by /\
   and \/, trying each branch. *)
Ltac refl_or :=
  first [reflexivity | split; refl_or | left; refl_or | right; refl_or].

Lemma phase_ok_spec : forall f p, phase_ok f p = true ->
  (f = FPause /\ p = CRun) \/ (f = FTerm /\ (p = CRun \/ p = CPaused)) \/
  (f = FResume /\ p = CPaused) \/
  (f = FRestart /\ (p = CPaused \/ p = CTerm)) \/
  (f = FNotify /\ (p = CRun \/ p = CPaused)).
Proof.
  intros [] []; simpl; intro H; try discriminate H; refl_or.
Qed.

(* ------------------------------------------------------------------ *)
(* The decision and the receiver's check                               *)
(* ------------------------------------------------------------------ *)

Lemma authorized_spec : forall c r t f b, authorized c r t f b = true ->
  (f = FNotify /\ c_mask c r t <> [] /\ incl b (c_mask c r t)) \/
  (f <> FNotify /\ In f (c_grant c r t)).
Proof.
  intros c r t f b H. destruct f; unfold authorized in H;
    try (right; split; [discriminate|];
         apply existsb_exists in H; destruct H as [g [Hg He]];
         apply func_eqb_spec in He; subst; exact Hg).
  left. apply andb_true_iff in H. destruct H as [H1 H2].
  apply negb_true_iff in H1. apply subsetb_spec in H2.
  split; [reflexivity | split; [|exact H2]].
  intro E. rewrite E in H1. discriminate.
Qed.

(* A delivery by the decision: an own restart of a restartable requester
   with nothing pending on it and no notice to it, or a request of
   another VS domain, authorized, on a target involved in nothing, in a
   phase that the function allows. *)
Lemma decide_deliver : forall c k r q, decide c k r q = None ->
  (q_own q = true /\ c_restartable c r = true /\ t_pend (k r) = None /\
   t_notice (k r) = None) \/
  (q_own q = false /\ q_tgt q <> r /\
   authorized c r (q_tgt q) (q_fn q) (q_bits q) = true /\
   involved (k (q_tgt q)) = false /\
   phase_ok (q_fn q) (t_ph (k (q_tgt q))) = true).
Proof.
  intros c k r q H. unfold decide in H. destruct (q_own q).
  - left. destruct (c_restartable c r); simpl in H; [|discriminate].
    destruct (t_pend (k r)), (t_notice (k r)); simpl in H;
      try discriminate; repeat split; auto.
  - right. destruct (Nat.eqb (q_tgt q) r) eqn:E; simpl in H;
      [discriminate|].
    destruct (authorized c r (q_tgt q) (q_fn q) (q_bits q)); simpl in H;
      [|discriminate].
    destruct (involved (k (q_tgt q))); simpl in H; [discriminate|].
    destruct (phase_ok (q_fn q) (t_ph (k (q_tgt q)))); simpl in H;
      [|discriminate].
    apply Nat.eqb_neq in E. repeat split; auto.
Qed.

Lemma notify_ok_spec : forall c d y b tag, notify_ok c d y b tag = true ->
  (tag = true -> exists rb, c_rbit c y d = Some rb /\ b = [rb]) /\
  (tag = false -> c_mask c y d <> [] /\ incl b (c_mask c y d) /\
     forall rb, c_rbit c y d = Some rb -> ~ In rb b).
Proof.
  intros c d y b tag H. unfold notify_ok in H. destruct tag.
  - split; [|intro E; discriminate E]. intros _.
    destruct (c_rbit c y d) as [rb|]; [|discriminate].
    destruct b as [|x [|x' b]]; try discriminate.
    apply Nat.eqb_eq in H. subst. exists rb. auto.
  - split; [intro E; discriminate E|]. intros _.
    apply andb_true_iff in H. destruct H as [H H3].
    apply andb_true_iff in H. destruct H as [H1 H2].
    apply negb_true_iff in H1. apply subsetb_spec in H2.
    split; [intro E; rewrite E in H1; discriminate|]. split; [exact H2|].
    intros rb Hr Hin. rewrite Hr in H3. apply negb_true_iff in H3.
    apply (proj2 (memb_spec rb b)) in Hin. congruence.
Qed.

Lemma drained_spec : forall s t, drained s t = true <->
  (forall x, x < c_n (s_seal s) -> x <> t ->
     t_mark (s_track s t) x <= t_taken (s_track s x)).
Proof.
  intros s t. unfold drained. rewrite forallb_forall. split.
  - intros H x Hx Ht. assert (Hin : In x (seq 0 (c_n (s_seal s)))).
    { apply in_seq. lia. }
    specialize (H x Hin). apply orb_true_iff in H.
    destruct H as [H|H]; [apply Nat.eqb_eq in H; contradiction|].
    apply Nat.leb_le in H. exact H.
  - intros H x Hin. apply in_seq in Hin. apply orb_true_iff.
    destruct (Nat.eq_dec x t) as [E|E]; [left; apply Nat.eqb_eq; exact E|].
    right. apply Nat.leb_le. apply H; [lia | exact E].
Qed.

(* ------------------------------------------------------------------ *)
(* One step of each label                                              *)
(* ------------------------------------------------------------------ *)

Lemma step_failed : forall s l, s_failed s = true -> step s l = None.
Proof.
  intros s l H. unfold step. rewrite H. reflexivity.
Qed.

Lemma step_live : forall s l s', step s l = Some s' -> s_failed s = false.
Proof.
  intros s l s' H. destruct (s_failed s) eqn:E; [|reflexivity].
  rewrite (step_failed s l E) in H. discriminate.
Qed.

(* Each label but LFail names a VS domain of the configuration. *)
Ltac step_open H :=
  unfold step in H;
  match type of H with
  | context [if s_failed ?s then _ else _] =>
      let F := fresh "F" in
      destruct (s_failed s) eqn:F; cbv beta iota in H; [discriminate H|]
  end;
  try match type of H with
  | context [if ?d <? ?n then _ else _] =>
      let R := fresh "R" in
      destruct (d <? n) eqn:R; cbv beta iota in H;
        [apply Nat.ltb_lt in R | discriminate H]
  end.

Lemma step_install_inv : forall s d s', step s (LInstall d) = Some s' ->
  s_failed s = false /\ d < c_n (s_seal s) /\ h_ph (s_hart s d) = PBoot /\
  s' = set_hart s d (set_inst (Some (c_root (s_pub s d) d))
                       (set_ph PFirst (s_hart s d))).
Proof.
  intros s d s' H. step_open H. unfold step_install in H.
  destruct (h_ph (s_hart s d)) eqn:P; try discriminate H.
  injection H as H. subst. auto.
Qed.

Lemma step_enter_inv : forall s d s', step s (LEnter d) = Some s' ->
  s_failed s = false /\ d < c_n (s_seal s) /\
  (h_ph (s_hart s d) = PFirst \/ h_ph (s_hart s d) = PHS) /\
  installed (s_pub s d) d (s_hart s d) /\
  s' = set_hart s d (set_lrun (h_run (s_hart s d))
                       (set_ev EvEntered (set_ph PVS (s_hart s d)))).
Proof.
  intros s d s' H. step_open H. unfold step_enter in H.
  destruct (h_ph (s_hart s d)) eqn:P; try discriminate H;
    destruct (installedb (s_pub s d) d (s_hart s d)) eqn:I; try discriminate H;
    apply installedb_spec in I; injection H as H; subst; auto.
Qed.

Lemma step_exit_inv : forall s d s', step s (LExit d) = Some s' ->
  s_failed s = false /\ d < c_n (s_seal s) /\ h_ph (s_hart s d) = PVS /\
  s' = set_hart s d (set_ph PHS (s_hart s d)).
Proof.
  intros s d s' H. step_open H. unfold step_exit in H.
  destruct (h_ph (s_hart s d)) eqn:P; try discriminate H.
  injection H as H. subst. auto.
Qed.

Lemma step_report_inv : forall s d s', step s (LReport d) = Some s' ->
  s_failed s = false /\ d < c_n (s_seal s) /\
  exists dr, h_ph (s_hart s d) = PDone dr /\
    s' = post_out (set_hart s d (set_ph PFirst (s_hart s d))) d
           (ORestarted (h_run (s_hart s d)) dr).
Proof.
  intros s d s' H. step_open H. unfold step_report in H.
  destruct (h_ph (s_hart s d)) eqn:P; try discriminate H.
  injection H as H. subst. eauto 6.
Qed.

Lemma step_serve_inv : forall s d s', step s (LServe d) = Some s' ->
  s_failed s = false /\ d < c_n (s_seal s) /\
  serves (h_ph (s_hart s d)) = true /\
  exists r rest, s_in s d = r :: rest /\ s' = serve_one s d r rest.
Proof.
  intros s d s' H. step_open H. unfold step_serve in H.
  destruct (s_in s d) as [|r rest] eqn:I; [discriminate H|].
  destruct (serves (h_ph (s_hart s d))) eqn:P; [|discriminate H].
  injection H as H. subst. eauto 7.
Qed.

Lemma step_guest_inv : forall s d g s', step s (LGuest d g) = Some s' ->
  s_failed s = false /\ d < c_n (s_seal s) /\ h_ph (s_hart s d) = PVS /\
  s' = guest_one s d g.
Proof.
  intros s d g s' H. step_open H. unfold step_guest in H.
  destruct (h_ph (s_hart s d)) eqn:P; try discriminate H.
  injection H as H. subst. auto.
Qed.

Lemma step_take_inv : forall s e s', step s (LTake e) = Some s' ->
  s_failed s = false /\ e < c_n (s_seal s) /\
  exists r rest, s_out s e = r :: rest /\
    s' = take_record (set_out (set_track s e
                                 (set_taken (S (t_taken (s_track s e)))
                                    (s_track s e))) e rest)
           e (t_taken (s_track s e)) r.
Proof.
  intros s e s' H. step_open H. unfold step_take in H.
  destruct (s_out s e) as [|r rest] eqn:O; [discriminate H|].
  injection H as H. subst. eauto 6.
Qed.

Lemma step_post_inv : forall s t s', step s (LPost t) = Some s' ->
  s_failed s = false /\ t < c_n (s_seal s) /\
  t_post (s_track s t) = true /\ drained s t = true /\
  ((exists p, t_pend (s_track s t) = Some p /\
     s' = post_in (set_track s t (set_post false (s_track s t))) t
            (IOrder FRestart (p_req p) (t_run (s_track s t)))) \/
   (t_pend (s_track s t) = None /\ s' = fails s)).
Proof.
  intros s t s' H. step_open H. unfold step_post in H.
  destruct (t_post (s_track s t)) eqn:P; [|discriminate H].
  destruct (drained s t) eqn:D; [|discriminate H].
  destruct (t_pend (s_track s t)) as [p|] eqn:E;
    injection H as H; subst; eauto 8.
Qed.

Lemma step_fail_inv : forall s s', step s LFail = Some s' ->
  s_failed s = false /\ s' = fails s.
Proof.
  intros s s' H. unfold step in H. destruct (s_failed s); [discriminate H|].
  injection H as H. subst. auto.
Qed.

(* ------------------------------------------------------------------ *)
(* No step writes the sealed records or a published copy               *)
(* ------------------------------------------------------------------ *)

Ltac seal_cases :=
  cbv beta zeta;
  repeat match goal with
  | |- context [if ?b then _ else _] => destruct b
  | |- context [match ?x with Some _ => _ | None => _ end] => destruct x
  | |- context [match ?x with [] => _ | _ :: _ => _ end] => destruct x
  | |- context [match ?x with (_, _) => _ end] => destruct x
  end; split; reflexivity.

Lemma deliver_seal : forall s e q,
  s_seal (deliver s e q) = s_seal s /\ s_pub (deliver s e q) = s_pub s.
Proof.
  intros s e q. unfold deliver. seal_cases.
Qed.

Lemma on_request_seal : forall s e pos q,
  s_seal (on_request s e pos q) = s_seal s /\
  s_pub (on_request s e pos q) = s_pub s.
Proof.
  intros s e pos q. unfold on_request.
  destruct (negb (requester_ok (s_track s e) e q)); [split; reflexivity|].
  match goal with
  | |- context [deliver ?s1 e q] => destruct (deliver_seal s1 e q) as [D1 D2]
  end.
  repeat match goal with
  | |- context [if ?b then _ else _] => destruct b
  | |- context [match ?x with Some _ => _ | None => _ end] => destruct x
  end; try (split; reflexivity); rewrite D1, D2; split; reflexivity.
Qed.

Lemma take_record_seal : forall s e pos r,
  s_seal (take_record s e pos r) = s_seal s /\
  s_pub (take_record s e pos r) = s_pub s.
Proof.
  intros s e pos r. destruct r as [q|f run rq|run y yr|run dr|run];
    simpl; [apply on_request_seal | | | |].
  - unfold on_report. seal_cases.
  - unfold on_noticed. seal_cases.
  - unfold on_restarted, notices. seal_cases.
  - unfold on_shutdown. seal_cases.
Qed.

Lemma serve_one_seal : forall s d r rest,
  s_seal (serve_one s d r rest) = s_seal s /\
  s_pub (serve_one s d r rest) = s_pub s.
Proof.
  intros s d r rest. unfold serve_one. cbv beta zeta.
  destruct (h_ph (s_hart s d)) as [| | | |[]| | | |dr];
    destruct r as [[] rq run|y yr b run tag|seq a run trun]; seal_cases.
Qed.

Lemma guest_one_seal : forall s d g,
  s_seal (guest_one s d g) = s_seal s /\ s_pub (guest_one s d g) = s_pub s.
Proof.
  intros s d g. unfold guest_one. destruct g; seal_cases.
Qed.

Lemma step_seal : forall s l s', step s l = Some s' ->
  s_seal s' = s_seal s /\ s_pub s' = s_pub s.
Proof.
  intros s l s' H. destruct l as [d g|d|d|d|d|d|e|t|].
  - apply step_guest_inv in H. destruct H as [_ [_ [_ ->]]].
    apply guest_one_seal.
  - apply step_install_inv in H. destruct H as [_ [_ [_ ->]]].
    split; reflexivity.
  - apply step_enter_inv in H. destruct H as [_ [_ [_ [_ ->]]]].
    split; reflexivity.
  - apply step_exit_inv in H. destruct H as [_ [_ [_ ->]]].
    split; reflexivity.
  - apply step_serve_inv in H. destruct H as [_ [_ [_ [r [rest [_ ->]]]]]].
    apply serve_one_seal.
  - apply step_report_inv in H. destruct H as [_ [_ [dr [_ ->]]]].
    split; reflexivity.
  - apply step_take_inv in H. destruct H as [_ [_ [r [rest [_ ->]]]]].
    destruct (take_record_seal
                (set_out (set_track s e (set_taken (S (t_taken (s_track s e)))
                                           (s_track s e))) e rest)
                e (t_taken (s_track s e)) r) as [H1 H2].
    rewrite H1, H2. split; reflexivity.
  - apply step_post_inv in H.
    destruct H as [_ [_ [_ [_ [[p [_ ->]]|[_ ->]]]]]]; split; reflexivity.
  - apply step_fail_inv in H. destruct H as [_ ->]. split; reflexivity.
Qed.

(* ------------------------------------------------------------------ *)
(* Runs of labels                                                      *)
(* ------------------------------------------------------------------ *)

Lemma exec_app : forall ls1 ls2 s s1, exec s ls1 = Some s1 ->
  exec s (ls1 ++ ls2) = exec s1 ls2.
Proof.
  induction ls1 as [|l ls1 IH]; intros ls2 s s1 H; simpl in *.
  - injection H as H. subst. reflexivity.
  - destruct (step s l) as [s2|]; [|discriminate H]. apply IH. exact H.
Qed.

Lemma exec_reach : forall c ls s s', reach c s -> exec s ls = Some s' ->
  reach c s'.
Proof.
  intros c ls. induction ls as [|l ls IH]; intros s s' Hr H; simpl in H.
  - injection H as H. subst. exact Hr.
  - destruct (step s l) as [s1|] eqn:E; [|discriminate H].
    apply (IH s1); [apply (reach_step c s l s1 Hr E) | exact H].
Qed.

Lemma run_reaches_reach : forall c ls P, run_reaches c ls P ->
  exists s, reach c s /\ s_failed s = false /\ P s.
Proof.
  intros c ls P H. unfold run_reaches in H.
  destruct (exec (init c) ls) as [s|] eqn:E; [|contradiction].
  exists s. split; [apply (exec_reach c ls (init c)); [apply reach_init|]|];
    tauto.
Qed.
