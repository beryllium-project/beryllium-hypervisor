(* SPDX-License-Identifier: GPL-3.0-only *)
(*
 * Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
 *)

(*
 * Purpose: facts about MappingModel.v's definitions that the invariants
 * and the claims use: updates of a function at one point, the states
 * page's one function, what a declared root gives in a well-formed
 * scenario, and runs joined end to end.
 * Imports: the standard library and MappingModel alone.
 *)

From Stdlib Require Import Bool List PeanoNat Lia.
Require Import MappingModel.
Import ListNotations.

Ltac splits := repeat match goal with |- _ /\ _ => split end.

Lemma upd_eq : forall (A : Type) (f : nat -> A) d x, upd f d x d = x.
Proof.
  intros A f d x. unfold upd. now rewrite Nat.eqb_refl.
Qed.

Lemma upd_ne : forall (A : Type) (f : nat -> A) d e x, e <> d -> upd f d x e = f e.
Proof.
  intros A f d e x Hne. unfold upd.
  destruct (e =? d) eqn:E; [apply Nat.eqb_eq in E; congruence | reflexivity].
Qed.

Lemma with_hart_same : forall s d h, s_hart (with_hart s d h) d = h.
Proof.
  intros s d h. unfold with_hart. simpl. apply upd_eq.
Qed.

Lemma with_hart_other : forall s d e h, e <> d -> s_hart (with_hart s d h) e = s_hart s e.
Proof.
  intros s d e h Hne. unfold with_hart. simpl. now apply upd_ne.
Qed.

Lemma slot_some : forall sc d i v,
  slot sc d i = Some v -> i < nstates sc /\ i < 4 /\ v = sc_root sc i d.
Proof.
  unfold slot. intros sc d i v H.
  destruct (i <? nstates sc) eqn:E1; destruct (i <? 4) eqn:E2; simpl in H;
    try discriminate.
  apply Nat.ltb_lt in E1. apply Nat.ltb_lt in E2. inversion H. auto.
Qed.

Lemma slot_declared : forall sc d i v, slot sc d i = Some v -> declared sc d v.
Proof.
  intros sc d i v H. apply slot_some in H as [Hi [_ Hv]].
  exists i. split; [exact Hi | now rewrite Hv].
Qed.

Lemma slot_of_state : forall sc d t,
  t < nstates sc -> nstates sc <= 4 -> slot sc d t = Some (sc_root sc t d).
Proof.
  intros sc d t Ht H4. unfold slot.
  replace (t <? nstates sc) with true by (symmetry; apply Nat.ltb_lt; lia).
  replace (t <? 4) with true by (symmetry; apply Nat.ltb_lt; lia).
  reflexivity.
Qed.

(* In a well-formed scenario a state's root gives exactly that state's
   mappings (4.14's second premise, with 4.2's rule for roots). *)
Lemma gives_root : forall sc i d p k,
  wf sc -> i < nstates sc ->
  (gives sc (sc_root sc i d) d p k <-> has sc i d p k).
Proof.
  intros sc i d p k Hwf Hi.
  destruct Hwf as [_ [_ [Hdom [Hroot _]]]].
  unfold gives. split.
  - intros [[j [Hj [Hr Hh]]] | Hn].
    + assert (Hd : d < sc_ndom sc) by exact (Hdom j d p k Hj Hh).
      apply (proj1 (Hroot j i d Hj Hi Hd) Hr). exact Hh.
    + exfalso. apply Hn. exists i. split; [exact Hi | reflexivity].
  - intros Hh. left. exists i. auto.
Qed.

Lemma run_app : forall sc va s tr1 s1 tr2 s2,
  run sc va s tr1 s1 -> run sc va s1 tr2 s2 -> run sc va s (tr1 ++ tr2) s2.
Proof.
  intros sc va s tr1 s1 tr2 s2 H1. revert tr2 s2.
  induction H1 as [s | s l s0 tr s1 Hs Hr IH]; intros tr2 s2 H2; simpl.
  - exact H2.
  - eapply run_cons; [exact Hs | apply IH; exact H2].
Qed.

Lemma reachable_step : forall sc va s l s',
  reachable sc va s -> step sc va s l s' -> reachable sc va s'.
Proof.
  intros sc va s l s' [Hn [tr Hr]] Hs. split; [exact Hn |].
  exists (tr ++ [l]). eapply run_app; [exact Hr |].
  eapply run_cons; [exact Hs | apply run_nil].
Qed.

Lemma reachable_run : forall sc va s tr s',
  reachable sc va s -> run sc va s tr s' -> reachable sc va s'.
Proof.
  intros sc va s tr s' Hs Hr. revert Hs.
  induction Hr as [s | s l s1 tr s2 Hst Hr IH]; intros Hs; [exact Hs |].
  apply IH. eapply reachable_step; eauto.
Qed.

(* ------------------------------------------------------------------ *)
(* Lists of VS domains                                                 *)
(* ------------------------------------------------------------------ *)

Lemma in_firstn_in : forall (l : list nat) j x, In x (firstn j l) -> In x l.
Proof.
  induction l as [| a l IH]; intros j x H; destruct j as [| j]; simpl in *;
    try contradiction.
  destruct H as [H | H]; [left; exact H | right; eapply IH; exact H].
Qed.

(* A list's first j + 1 members: its first j, and its member at j. *)
Lemma in_firstn_succ : forall (l : list nat) j x,
  j < length l -> (In x (firstn (S j) l) <-> In x (firstn j l) \/ x = nth j l 0).
Proof.
  induction l as [| a l IH]; intros j x Hj; simpl in Hj; [lia |].
  destruct j as [| j].
  - cbn [firstn nth In].
    split; [intros [-> | []]; right; reflexivity | intros [[] | ->]; left; reflexivity].
  - rewrite !firstn_cons. change (nth (S j) (a :: l) 0) with (nth j l 0).
    cbn [In]. rewrite IH by lia. tauto.
Qed.

Lemma nth_not_in_firstn : forall (l : list nat) j,
  NoDup l -> j < length l -> ~ In (nth j l 0) (firstn j l).
Proof.
  induction l as [| a l IH]; intros j Hnd Hj; simpl in Hj; [lia |].
  inversion Hnd as [| a' l' Ha Hnd']; subst.
  destruct j as [| j]; [cbn [firstn In]; tauto |].
  rewrite firstn_cons. change (nth (S j) (a :: l) 0) with (nth j l 0). cbn [In].
  intros [Heq | Hin].
  - apply Ha. rewrite Heq. apply nth_In. lia.
  - apply (IH j Hnd'); [lia | exact Hin].
Qed.

(* At a list's last place, every other member is before it. *)
Lemma in_firstn_last : forall (l : list nat) j x,
  S j = length l -> In x l -> In x (firstn j l) \/ x = nth j l 0.
Proof.
  intros l j x Hj Hx. apply in_firstn_succ; [lia |].
  rewrite Hj, firstn_all. exact Hx.
Qed.

(* Every member of the first list is before a place that holds, or is
   past, a member of the second alone. *)
Lemma firstn_covers : forall (l1 l2 : list nat) j x y,
  ~ In x l1 -> In y l1 ->
  In x (firstn j (l1 ++ l2)) \/ (j < length (l1 ++ l2) /\ nth j (l1 ++ l2) 0 = x) ->
  In y (firstn j (l1 ++ l2)).
Proof.
  intros l1 l2 j x y Hx Hy H. rewrite firstn_app. apply in_or_app.
  destruct (Nat.le_gt_cases (length l1) j) as [Hle | Hgt].
  - left. rewrite firstn_all2 by exact Hle. exact Hy.
  - exfalso. apply Hx. destruct H as [H | [_ H]].
    + rewrite firstn_app in H. replace (j - length l1) with 0 in H by lia.
      rewrite firstn_0, app_nil_r in H. eapply in_firstn_in. exact H.
    + rewrite app_nth1 in H by lia. rewrite <- H. apply nth_In. lia.
Qed.

(* ------------------------------------------------------------------ *)
(* Rights, and a change's steps                                        *)
(* ------------------------------------------------------------------ *)

Lemma kind_eqb_eq : forall a b, kind_eqb a b = true <-> a = b.
Proof.
  intros [] []; simpl; split; congruence.
Qed.

Lemma right_eqb_eq : forall a b, right_eqb a b = true <-> a = b.
Proof.
  intros [[d1 p1] k1] [[d2 p2] k2]. unfold right_eqb.
  rewrite !andb_true_iff, !Nat.eqb_eq, kind_eqb_eq. split.
  - intros [[-> ->] ->]. reflexivity.
  - intros H. inversion H. auto.
Qed.

Lemma inb_in : forall r l, inb r l = true <-> In r l.
Proof.
  intros r l. unfold inb. rewrite existsb_exists. split.
  - intros [x [Hx He]]. apply right_eqb_eq in He. subst. exact Hx.
  - intros H. exists r. split; [exact H | apply right_eqb_eq; reflexivity].
Qed.

Lemma has_dec : forall sc i d p k, has sc i d p k \/ ~ has sc i d p k.
Proof.
  intros sc i d p k. unfold has.
  destruct (inb (d, p, k) (state sc i)) eqn:E.
  - left. apply inb_in. exact E.
  - right. intros H. apply inb_in in H. congruence.
Qed.

Lemma loserb_spec : forall sc c d,
  loserb sc c d = true <-> exists p k, has sc (fst c) d p k /\ ~ has sc (snd c) d p k.
Proof.
  intros sc c d. unfold loserb, has. rewrite existsb_exists. split.
  - intros [[[e p] k] [Hin Hb]]. apply andb_true_iff in Hb as [He Hn].
    apply Nat.eqb_eq in He. subst e. exists p, k. split; [exact Hin |].
    intros Hs. apply negb_true_iff in Hn. apply inb_in in Hs. congruence.
  - intros [p [k [Hin Hn]]]. exists (d, p, k). split; [exact Hin |].
    apply andb_true_iff. split; [apply Nat.eqb_refl |]. apply negb_true_iff.
    destruct (inb (d, p, k) (state sc (snd c))) eqn:E; [| reflexivity].
    apply inb_in in E. contradiction.
Qed.

Lemma gainerb_spec : forall sc c d,
  gainerb sc c d = true <-> exists p k, has sc (snd c) d p k /\ ~ has sc (fst c) d p k.
Proof.
  intros sc c d. unfold gainerb, has. rewrite existsb_exists. split.
  - intros [[[e p] k] [Hin Hb]]. apply andb_true_iff in Hb as [He Hn].
    apply Nat.eqb_eq in He. subst e. exists p, k. split; [exact Hin |].
    intros Hs. apply negb_true_iff in Hn. apply inb_in in Hs. congruence.
  - intros [p [k [Hin Hn]]]. exists (d, p, k). split; [exact Hin |].
    apply andb_true_iff. split; [apply Nat.eqb_refl |]. apply negb_true_iff.
    destruct (inb (d, p, k) (state sc (fst c))) eqn:E; [| reflexivity].
    apply inb_in in E. contradiction.
Qed.

Lemma in_losers : forall sc c d,
  In d (losers sc c) <-> d < sc_ndom sc /\ loserb sc c d = true.
Proof.
  intros sc c d. unfold losers. rewrite filter_In, in_seq.
  split; intros [H1 H2]; split; auto; lia.
Qed.

Lemma steps_spec : forall sc c d,
  In d (steps sc c) <-> d < sc_ndom sc /\ (loserb sc c d = true \/ gainerb sc c d = true).
Proof.
  intros sc c d. unfold steps, losers, gainers.
  rewrite in_app_iff, !filter_In, in_seq, andb_true_iff, negb_true_iff.
  destruct (loserb sc c d), (gainerb sc c d); intuition (try lia; try discriminate).
Qed.

Lemma steps_nodup : forall sc c, NoDup (steps sc c).
Proof.
  intros sc c. unfold steps, losers, gainers. apply NoDup_app.
  - apply NoDup_filter, seq_NoDup.
  - apply NoDup_filter, seq_NoDup.
  - intros a Ha Hb. apply filter_In in Ha as [_ Ha]. apply filter_In in Hb as [_ Hb].
    rewrite Ha, andb_false_r in Hb. discriminate.
Qed.

Lemma same_map_refl : forall sc i d, same_map sc i i d.
Proof.
  intros sc i d p k. tauto.
Qed.

Lemma same_map_sym : forall sc i j d, same_map sc i j d -> same_map sc j i d.
Proof.
  intros sc i j d H p k. specialize (H p k). tauto.
Qed.

Lemma same_map_trans : forall sc i j m d,
  same_map sc i j d -> same_map sc j m d -> same_map sc i m d.
Proof.
  intros sc i j m d H1 H2 p k. specialize (H1 p k). specialize (H2 p k). tauto.
Qed.

(* ------------------------------------------------------------------ *)
(* Well-formed scenarios                                               *)
(* ------------------------------------------------------------------ *)

Lemma wf_states : forall sc, wf sc -> 0 < nstates sc /\ nstates sc <= 4.
Proof.
  intros sc Hwf. destruct Hwf as [H0 [H4 _]]. auto.
Qed.

Lemma wf_rights : forall sc i d p k,
  wf sc -> i < nstates sc -> has sc i d p k -> d < sc_ndom sc.
Proof.
  intros sc i d p k Hwf. destruct Hwf as [_ [_ [Hdom _]]]. apply Hdom.
Qed.

Lemma wf_roots : forall sc i j d,
  wf sc -> i < nstates sc -> j < nstates sc -> d < sc_ndom sc ->
  same_map sc i j d -> sc_root sc i d = sc_root sc j d.
Proof.
  intros sc i j d Hwf Hi Hj Hd. destruct Hwf as [_ [_ [_ [Hroot _]]]].
  apply (Hroot i j d Hi Hj Hd).
Qed.

Lemma wf_change : forall sc j,
  wf sc -> j < length (sc_changes sc) ->
  fst (change sc j) < nstates sc /\ snd (change sc j) < nstates sc /\
  fst (change sc j) = after_changes sc j /\
  (forall d, loserb sc (change sc j) d = false \/ gainerb sc (change sc j) d = false) /\
  (exists d, d < sc_ndom sc /\ ~ same_map sc (fst (change sc j)) (snd (change sc j)) d).
Proof.
  intros sc j Hwf Hj. destruct Hwf as [_ [_ [_ [_ Hch]]]].
  destruct (Hch j Hj) as [Hf [Hs [Hc [Hlg Hd]]]].
  splits; auto.
Qed.

(* A VS domain that a change's steps leave out keeps its mappings. *)
Lemma unchanged_same_map : forall sc j d,
  wf sc -> j < length (sc_changes sc) -> ~ In d (steps sc (change sc j)) ->
  same_map sc (fst (change sc j)) (snd (change sc j)) d.
Proof.
  intros sc j d Hwf Hj Hn p k.
  destruct (wf_change sc j Hwf Hj) as [Hf [Hs _]].
  destruct (Nat.lt_ge_cases d (sc_ndom sc)) as [Hd | Hd].
  - split; intros H.
    + destruct (has_dec sc (snd (change sc j)) d p k) as [H' | H']; [exact H' |].
      exfalso. apply Hn, steps_spec. split; [exact Hd |]. left.
      apply loserb_spec. exists p, k. auto.
    + destruct (has_dec sc (fst (change sc j)) d p k) as [H' | H']; [exact H' |].
      exfalso. apply Hn, steps_spec. split; [exact Hd |]. right.
      apply gainerb_spec. exists p, k. auto.
  - split; intros H; exfalso.
    + apply (wf_rights sc _ d p k Hwf Hf) in H. lia.
    + apply (wf_rights sc _ d p k Hwf Hs) in H. lia.
Qed.

(* A well-formed change has a step. *)
Lemma wf_steps : forall sc j,
  wf sc -> j < length (sc_changes sc) -> 0 < length (steps sc (change sc j)).
Proof.
  intros sc j Hwf Hj.
  destruct (wf_change sc j Hwf Hj) as [_ [_ [_ [_ [d [Hd Hne]]]]]].
  destruct (steps sc (change sc j)) as [| a l] eqn:E; simpl; [| lia].
  exfalso. apply Hne. apply unchanged_same_map; [exact Hwf | exact Hj |].
  rewrite E. intros [].
Qed.

(* ------------------------------------------------------------------ *)
(* The control hart's words                                            *)
(* ------------------------------------------------------------------ *)

Lemma with_hart_ctl : forall s d h, s_ctl (with_hart s d h) = s_ctl s.
Proof.
  reflexivity.
Qed.

Lemma with_hart_req : forall s d h, s_req (with_hart s d h) = s_req s.
Proof.
  reflexivity.
Qed.

(* A step of a change, the change, and the step awaited depend on the
   control hart's place alone. *)
Lemma csteps_cset : forall sc C j w n st f,
  csteps sc (cset (c_pos C) j w n st f) = csteps sc C.
Proof.
  reflexivity.
Qed.

Lemma cchange_cset : forall sc C j w n st f,
  cchange sc (cset (c_pos C) j w n st f) = cchange sc C.
Proof.
  reflexivity.
Qed.

Lemma cawaited_cset : forall sc C w n st f,
  cawaited sc (cset (c_pos C) (c_step C) w n st f) = cawaited sc C.
Proof.
  reflexivity.
Qed.

Lemma ctaken_next : forall sc C,
  S (c_step C) <> length (csteps sc C) ->
  ctaken sc C = cset (c_pos C) (S (c_step C)) false (c_num C) (c_state C) false.
Proof.
  intros sc C H. unfold ctaken. apply Nat.eqb_neq in H. rewrite H. reflexivity.
Qed.

Lemma ctaken_last : forall sc C,
  S (c_step C) = length (csteps sc C) ->
  ctaken sc C = cset (S (c_pos C)) 0 false (c_num C) (snd (cchange sc C)) false.
Proof.
  intros sc C H. unfold ctaken. apply Nat.eqb_eq in H. rewrite H. reflexivity.
Qed.

Lemma takenb_spec : forall sc C d,
  takenb sc C d = true <-> In d (firstn (c_step C) (csteps sc C)).
Proof.
  intros sc C d. unfold takenb. rewrite existsb_exists. split.
  - intros [x [Hx He]]. apply Nat.eqb_eq in He. subst. exact Hx.
  - intros H. exists d. split; [exact H | apply Nat.eqb_refl].
Qed.

(* ------------------------------------------------------------------ *)
(* One step, by its label                                              *)
(* ------------------------------------------------------------------ *)

Lemma step_hart_inv : forall sc va s d s',
  step sc va s (LHart d) s' ->
  exists h, hstep sc va d (s_req s d) (s_hart s d) h /\ s' = with_hart s d h.
Proof.
  intros sc va s d s' H. inversion H; subst. eexists. split; [eassumption | reflexivity].
Qed.

Lemma step_ctl_inv : forall sc va s s',
  step sc va s LCtl s' ->
  s_hart s' = s_hart s /\ cstep sc va (s_hart s) (s_req s) (s_ctl s) (s_req s') (s_ctl s').
Proof.
  intros sc va s s' H. inversion H; subst. split; [reflexivity | assumption].
Qed.
