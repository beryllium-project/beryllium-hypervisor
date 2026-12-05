(* SPDX-License-Identifier: GPL-3.0-only *)
(*
 * Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
 *)

(*
 * Purpose: the runs of MappingModel.v's model that the claims need: the
 * awaited hart's own steps to the end of its step, or to its failure;
 * the runs after a write of hgatp that did not take; and, in a
 * well-formed scenario, a run of the honest model through every change.
 * Imports: the standard library, MappingModel, MappingFacts,
 * MappingLocal, and MappingProtocol.
 *)

From Stdlib Require Import Bool List PeanoNat Lia.
Require Import MappingModel MappingFacts MappingLocal MappingProtocol.
Import ListNotations.

(* ------------------------------------------------------------------ *)
(* One hart's own steps                                                *)
(* ------------------------------------------------------------------ *)

(* What a run of hart d's own steps leaves of the rest. *)
Definition frame_at (s s' : sys) (d : nat) : Prop :=
  s_ctl s' = s_ctl s /\ s_req s' = s_req s /\
  (forall e, e <> d -> s_hart s' e = s_hart s e).

Lemma frame_with_hart : forall s d h, frame_at s (with_hart s d h) d.
Proof.
  intros s d h. unfold frame_at. splits; [reflexivity | reflexivity |].
  intros e He. apply with_hart_other. exact He.
Qed.

Lemma frame_trans : forall s1 s2 s3 d,
  frame_at s1 s2 d -> frame_at s2 s3 d -> frame_at s1 s3 d.
Proof.
  intros s1 s2 s3 d [C1 [R1 H1]] [C2 [R2 H2]]. unfold frame_at.
  splits; [congruence | congruence |]. intros e He. rewrite (H2 e He). apply H1. exact He.
Qed.

Lemma run_hart : forall sc va s d h tr s',
  hstep sc va d (s_req s d) (s_hart s d) h -> run sc va (with_hart s d h) tr s' ->
  run sc va s (LHart d :: tr) s'.
Proof.
  intros sc va s d h tr s' Hh Hr. eapply run_cons; [apply st_hart; exact Hh | exact Hr].
Qed.

Lemma finish_noted : forall sc va s d i n v,
  h_phase (s_hart s d) = Noted i n v ->
  exists s', run sc va s (repeat (LHart d) 1) s' /\ frame_at s s' d /\
    h_phase (s_hart s' d) = Guest /\ h_rec (s_hart s' d) = (i, v, n).
Proof.
  intros sc va s d i n v Hp.
  exists (with_hart s d (hset (h_hgatp (s_hart s d)) (h_cache (s_hart s d)) Guest
    (h_served (s_hart s d)) (h_cur (s_hart s d)) (i, v, n))).
  splits.
  - eapply run_hart; [apply hs_record; exact Hp | apply run_nil].
  - apply frame_with_hart.
  - rewrite with_hart_same. reflexivity.
  - rewrite with_hart_same. reflexivity.
Qed.

Lemma finish_backed : forall sc va s d i n v,
  h_phase (s_hart s d) = Backed i n v ->
  exists s', run sc va s (repeat (LHart d) 2) s' /\ frame_at s s' d /\
    h_phase (s_hart s' d) = Guest /\ h_rec (s_hart s' d) = (i, v, n).
Proof.
  intros sc va s d i n v Hp.
  destruct (finish_noted sc va (with_hart s d (hset (h_hgatp (s_hart s d))
    (h_cache (s_hart s d)) (Noted i n v) n i (h_rec (s_hart s d)))) d i n v)
    as [s' [Hr [Hf [Hg Hrec]]]].
  { rewrite with_hart_same. reflexivity. }
  exists s'. splits; [| eapply frame_trans; [apply frame_with_hart | exact Hf]
    | exact Hg | exact Hrec].
  eapply run_hart; [| exact Hr]. apply hs_note; exact Hp.
Qed.

Lemma finish_fenced : forall sc va s d i n v,
  h_phase (s_hart s d) = Fenced i n v -> h_hgatp (s_hart s d) = v ->
  exists s', run sc va s (repeat (LHart d) 3) s' /\ frame_at s s' d /\
    h_phase (s_hart s' d) = Guest /\ h_rec (s_hart s' d) = (i, v, n).
Proof.
  intros sc va s d i n v Hp Hv.
  destruct (finish_backed sc va (with_hart s d (hphase (s_hart s d) (Backed i n v))) d i n v)
    as [s' [Hr [Hf [Hg Hrec]]]].
  { rewrite with_hart_same. reflexivity. }
  exists s'. splits; [| eapply frame_trans; [apply frame_with_hart | exact Hf]
    | exact Hg | exact Hrec].
  eapply run_hart; [| exact Hr]. apply hs_readback; assumption.
Qed.

Lemma finish_written : forall sc va s d i n v,
  h_phase (s_hart s d) = Written i n v -> h_hgatp (s_hart s d) = v ->
  exists s', run sc va s (repeat (LHart d) 4) s' /\ frame_at s s' d /\
    h_phase (s_hart s' d) = Guest /\ h_rec (s_hart s' d) = (i, v, n).
Proof.
  intros sc va s d i n v Hp Hv.
  destruct (finish_fenced sc va (with_hart s d (hset (h_hgatp (s_hart s d)) []
    (Fenced i n v) (h_served (s_hart s d)) (h_cur (s_hart s d)) (h_rec (s_hart s d))))
    d i n v) as [s' [Hr [Hf [Hg Hrec]]]].
  { rewrite with_hart_same. reflexivity. }
  { rewrite with_hart_same. exact Hv. }
  exists s'. splits; [| eapply frame_trans; [apply frame_with_hart | exact Hf]
    | exact Hg | exact Hrec].
  eapply run_hart; [| exact Hr]. apply hs_fence; exact Hp.
Qed.

Lemma finish_checked : forall sc va s d i n v,
  h_phase (s_hart s d) = Checked i n v ->
  exists s', run sc va s (repeat (LHart d) 5) s' /\ frame_at s s' d /\
    h_phase (s_hart s' d) = Guest /\ h_rec (s_hart s' d) = (i, v, n).
Proof.
  intros sc va s d i n v Hp.
  destruct (finish_written sc va (with_hart s d (hset v (h_cache (s_hart s d))
    (Written i n v) (h_served (s_hart s d)) (h_cur (s_hart s d)) (h_rec (s_hart s d))))
    d i n v) as [s' [Hr [Hf [Hg Hrec]]]].
  { rewrite with_hart_same. reflexivity. }
  { rewrite with_hart_same. reflexivity. }
  exists s'. splits; [| eapply frame_trans; [apply frame_with_hart | exact Hf]
    | exact Hg | exact Hrec].
  eapply run_hart; [| exact Hr]. apply hs_write; exact Hp.
Qed.

Lemma finish_guest : forall sc va s d i n v,
  h_phase (s_hart s d) = Guest -> s_req s d = (i, n) -> h_served (s_hart s d) < n ->
  slot sc d i = Some v ->
  exists s', run sc va s (repeat (LHart d) 6) s' /\ frame_at s s' d /\
    h_phase (s_hart s' d) = Guest /\ h_rec (s_hart s' d) = (i, v, n).
Proof.
  intros sc va s d i n v Hp Hrq Hsv Hsl.
  destruct (finish_checked sc va (with_hart s d (hphase (s_hart s d) (Checked i n v))) d i n v)
    as [s' [Hr [Hf [Hg Hrec]]]].
  { rewrite with_hart_same. reflexivity. }
  exists s'. splits; [| eapply frame_trans; [apply frame_with_hart | exact Hf]
    | exact Hg | exact Hrec].
  eapply run_hart; [| exact Hr]. eapply hs_read; eassumption.
Qed.

Lemma fail_fenced : forall sc va s d i n v,
  h_phase (s_hart s d) = Fenced i n v -> h_hgatp (s_hart s d) <> v ->
  exists s', run sc va s (repeat (LHart d) 1) s' /\ frame_at s s' d /\
    h_phase (s_hart s' d) = Failed.
Proof.
  intros sc va s d i n v Hp Hv. exists (with_hart s d (hphase (s_hart s d) Failed)). splits.
  - eapply run_hart; [eapply hs_readback_refused; eassumption | apply run_nil].
  - apply frame_with_hart.
  - rewrite with_hart_same. reflexivity.
Qed.

Lemma fail_written : forall sc va s d i n v,
  h_phase (s_hart s d) = Written i n v -> h_hgatp (s_hart s d) <> v ->
  exists s', run sc va s (repeat (LHart d) 2) s' /\ frame_at s s' d /\
    h_phase (s_hart s' d) = Failed.
Proof.
  intros sc va s d i n v Hp Hv.
  destruct (fail_fenced sc va (with_hart s d (hset (h_hgatp (s_hart s d)) []
    (Fenced i n v) (h_served (s_hart s d)) (h_cur (s_hart s d)) (h_rec (s_hart s d))))
    d i n v) as [s' [Hr [Hf Hg]]].
  { rewrite with_hart_same. reflexivity. }
  { rewrite with_hart_same. exact Hv. }
  exists s'. splits; [| eapply frame_trans; [apply frame_with_hart | exact Hf] | exact Hg].
  eapply run_hart; [| exact Hr]. apply hs_fence; exact Hp.
Qed.

Lemma fail_guest : forall sc va s d i n,
  h_phase (s_hart s d) = Guest -> s_req s d = (i, n) -> n <> h_served (s_hart s d) ->
  n < h_served (s_hart s d) \/ slot sc d i = None ->
  exists s', run sc va s (repeat (LHart d) 1) s' /\ frame_at s s' d /\
    h_phase (s_hart s' d) = Failed.
Proof.
  intros sc va s d i n Hp Hrq Hne Hbad. exists (with_hart s d (hphase (s_hart s d) Failed)).
  splits.
  - eapply run_hart; [eapply hs_read_refused; eassumption | apply run_nil].
  - apply frame_with_hart.
  - rewrite with_hart_same. reflexivity.
Qed.

(* After the awaited hart's own steps, the control hart can take its
   record. *)
Lemma take_after : forall sc s s' d,
  frame_at s s' d -> cawaited sc (s_ctl s) = d -> c_wait (s_ctl s) = true ->
  c_failed (s_ctl s) = false -> h_rec (s_hart s' d) = right_rec sc (s_ctl s) d ->
  take_enabled sc s'.
Proof.
  intros sc s s' d [Hc _] Ha Hw Hf Hr. unfold take_enabled. rewrite Hc, Ha.
  splits; assumption.
Qed.

(* From wherever the awaited hart is in its step, its own steps lead to
   a record that the control hart can take, or to its failure, which
   comes only after a write of hgatp that had already not taken, or from
   a request whose state the states page refuses. *)
Lemma progress_run : forall sc va s,
  v_any_request va = false -> reachable sc va s ->
  c_wait (s_ctl s) = true -> c_failed (s_ctl s) = false ->
  h_phase (s_hart s (cawaited sc (s_ctl s))) <> Failed ->
  exists k s', k <= 6 /\ run sc va s (repeat (LHart (cawaited sc (s_ctl s))) k) s' /\
    (take_enabled sc s' \/
     (h_phase (s_hart s' (cawaited sc (s_ctl s))) = Failed /\
      (past_untaken_write (s_hart s (cawaited sc (s_ctl s))) \/
       slot sc (cawaited sc (s_ctl s)) (snd (cchange sc (s_ctl s))) = None))).
Proof.
  intros sc va s Hva Hr Hw Hf Hnf.
  set (d := cawaited sc (s_ctl s)) in *.
  assert (Had : awaited sc (s_ctl s) d) by (split; [exact Hw | reflexivity]).
  destruct (proj1 (proj2 (ninv_reachable sc va s Hva Hr)) d Had) as [Hrq Hm].
  destruct (h_phase (s_hart s d)) as [| i n v | i n v | i n v | i n v | i n v |] eqn:Hp.
  - destruct Hm as [[Hs _] | [_ [_ Hrec]]].
    + destruct (slot sc d (target sc (s_ctl s))) as [v |] eqn:Hsl.
      * destruct (finish_guest sc va s d (target sc (s_ctl s)) (c_num (s_ctl s)) v Hp Hrq Hs Hsl)
          as [s' [Hr' [Hfr [_ Hrec]]]].
        exists 6, s'. splits; [lia | exact Hr' |]. left.
        eapply take_after; [exact Hfr | reflexivity | exact Hw | exact Hf |].
        rewrite Hrec. unfold right_rec. apply slot_some in Hsl as [_ [_ ->]]. reflexivity.
      * destruct (fail_guest sc va s d (target sc (s_ctl s)) (c_num (s_ctl s)) Hp Hrq
          ltac:(lia) (or_intror Hsl)) as [s' [Hr' [_ Hg]]].
        exists 1, s'. splits; [lia | exact Hr' | right; split; [exact Hg | right; exact Hsl]].
    + exists 0, s. splits; [lia | apply run_nil |]. left.
      eapply take_after; [| reflexivity | exact Hw | exact Hf | exact Hrec].
      unfold frame_at. splits; reflexivity.
  - destruct Hm as [-> [-> [-> _]]].
    destruct (finish_checked sc va s d _ _ _ Hp) as [s' [Hr' [Hfr [_ Hrec]]]].
    exists 5, s'. splits; [lia | exact Hr' |]. left.
    eapply take_after; [exact Hfr | reflexivity | exact Hw | exact Hf | exact Hrec].
  - destruct Hm as [-> [-> [-> _]]].
    destruct (Nat.eq_dec (h_hgatp (s_hart s d)) (sc_root sc (target sc (s_ctl s)) d))
      as [Hv | Hv].
    + destruct (finish_written sc va s d _ _ _ Hp Hv) as [s' [Hr' [Hfr [_ Hrec]]]].
      exists 4, s'. splits; [lia | exact Hr' |]. left.
      eapply take_after; [exact Hfr | reflexivity | exact Hw | exact Hf | exact Hrec].
    + destruct (fail_written sc va s d _ _ _ Hp Hv) as [s' [Hr' [_ Hg]]].
      exists 2, s'. splits; [lia | exact Hr' |]. right. split; [exact Hg |].
      left. exists (target sc (s_ctl s)), (c_num (s_ctl s)), (sc_root sc (target sc (s_ctl s)) d).
      split; [left; exact Hp | exact Hv].
  - destruct Hm as [-> [-> [-> _]]].
    destruct (Nat.eq_dec (h_hgatp (s_hart s d)) (sc_root sc (target sc (s_ctl s)) d))
      as [Hv | Hv].
    + destruct (finish_fenced sc va s d _ _ _ Hp Hv) as [s' [Hr' [Hfr [_ Hrec]]]].
      exists 3, s'. splits; [lia | exact Hr' |]. left.
      eapply take_after; [exact Hfr | reflexivity | exact Hw | exact Hf | exact Hrec].
    + destruct (fail_fenced sc va s d _ _ _ Hp Hv) as [s' [Hr' [_ Hg]]].
      exists 1, s'. splits; [lia | exact Hr' |]. right. split; [exact Hg |].
      left. exists (target sc (s_ctl s)), (c_num (s_ctl s)), (sc_root sc (target sc (s_ctl s)) d).
      split; [right; exact Hp | exact Hv].
  - destruct Hm as [-> [-> [-> _]]].
    destruct (finish_backed sc va s d _ _ _ Hp) as [s' [Hr' [Hfr [_ Hrec]]]].
    exists 2, s'. splits; [lia | exact Hr' |]. left.
    eapply take_after; [exact Hfr | reflexivity | exact Hw | exact Hf | exact Hrec].
  - destruct Hm as [-> [-> [-> _]]].
    destruct (finish_noted sc va s d _ _ _ Hp) as [s' [Hr' [Hfr [_ Hrec]]]].
    exists 1, s'. splits; [lia | exact Hr' |]. left.
    eapply take_after; [exact Hfr | reflexivity | exact Hw | exact Hf | exact Hrec].
  - contradiction.
Qed.

(* ------------------------------------------------------------------ *)
(* After a write of hgatp that did not take                            *)
(* ------------------------------------------------------------------ *)

(* A hart whose write of hgatp, for the value v, did not take: it is
   between that write and its readback, or it has failed. *)
Definition stuck (h : hart) (i n v : nat) : Prop :=
  (h_phase h = Written i n v \/ h_phase h = Fenced i n v \/ h_phase h = Failed) /\
  h_hgatp h <> v.

Lemma stuck_hstep : forall sc va d rq h h' i n v,
  stuck h i n v -> hstep sc va d rq h h' -> stuck h' i n v /\ h_rec h' = h_rec h.
Proof.
  intros sc va d rq h h' i n v [Hph Hv] Hh.
  destruct Hh as [h i' n' v' Hp Hr Hsv Hsl | h i' n' Hp Hr Hne Hbad
    | h i' n' v' w Hp | h i' n' v' Hp | h i' n' v' Hsk Hp | h i' n' v' Hp Hv'
    | h i' n' v' Hp Hv' | h i' n' v' Hp | h i' n' v' Hp];
    unfold stuck, hphase, hset; simpl;
    destruct Hph as [Hph | [Hph | Hph]]; rewrite Hp in Hph; try discriminate;
    inversion Hph; subst.
  - splits; auto.
  - splits; auto.
  - contradiction.
  - splits; auto.
Qed.

Lemma stuck_run : forall sc va s tr s' d i n v,
  v_any_request va = false -> run sc va s tr s' ->
  stuck (s_hart s d) i n v -> c_wait (s_ctl s) = true -> cawaited sc (s_ctl s) = d ->
  rec_num (s_hart s d) < c_num (s_ctl s) ->
  stuck (s_hart s' d) i n v /\ h_rec (s_hart s' d) = h_rec (s_hart s d) /\
  c_wait (s_ctl s') = true /\ cawaited sc (s_ctl s') = d /\
  c_num (s_ctl s') = c_num (s_ctl s).
Proof.
  intros sc va s tr s' d i n v Hva Hr.
  induction Hr as [s | s l s1 tr s2 Hs Hr IH]; intros Hst Hw Ha Hn; [splits; auto |].
  assert (H1 : stuck (s_hart s1 d) i n v /\ h_rec (s_hart s1 d) = h_rec (s_hart s d) /\
    c_wait (s_ctl s1) = true /\ cawaited sc (s_ctl s1) = d /\
    c_num (s_ctl s1) = c_num (s_ctl s)).
  { destruct Hs as [s e h Hh | s e Hnf | s e p k Hnf Hg | s e en Hg Hin | s rq C Hc | s Hf].
    - rewrite !with_hart_ctl. destruct (Nat.eq_dec e d) as [-> | Hne].
      + rewrite with_hart_same. destruct (stuck_hstep sc va d _ _ _ i n v Hst Hh) as [H1 H2].
        splits; auto.
      + rewrite with_hart_other by (intros H; apply Hne; symmetry; exact H). splits; auto.
    - rewrite !with_hart_ctl. destruct (Nat.eq_dec e d) as [-> | Hne].
      + rewrite with_hart_same. destruct Hst as [_ Hv].
        unfold stuck, hphase, hset. simpl. splits; auto.
      + rewrite with_hart_other by (intros H; apply Hne; symmetry; exact H). splits; auto.
    - rewrite !with_hart_ctl. destruct (Nat.eq_dec e d) as [-> | Hne].
      + rewrite with_hart_same. destruct Hst as [Hph Hv].
        unfold stuck, filled, hset. simpl. splits; auto.
      + rewrite with_hart_other by (intros H; apply Hne; symmetry; exact H). splits; auto.
    - splits; auto.
    - exfalso. destruct s as [hs rq0 C0]. cbn [s_ctl s_req s_hart] in *.
      unfold rec_num in Hn.
      destruct Hc as [rq0 C0 Hf Hw' Hp Hs | rq0 C0 Hf Hw' Hr' | rq0 C0 i' v' Hf Hw' Hr' Hne
        | rq0 C0 e i' n' Hv]; try congruence.
      + rewrite Ha in Hr'. rewrite Hr' in Hn. simpl in Hn. lia.
      + rewrite Ha in Hr'. rewrite Hr' in Hn. simpl in Hn. lia.
    - simpl. splits; auto. }
  destruct H1 as [Hst1 [Hr1 [Hw1 [Ha1 Hn1]]]].
  destruct (IH Hst1 Hw1 Ha1) as [Hst2 [Hr2 [Hw2 [Ha2 Hn2]]]].
  { unfold rec_num in *. rewrite Hr1, Hn1. exact Hn. }
  splits; congruence.
Qed.

(* ------------------------------------------------------------------ *)
(* Every change completes                                              *)
(* ------------------------------------------------------------------ *)

(* The control hart between two steps of a change, and every hart in its
   guest. *)
Definition settled (sc : scenario) (s : sys) (pos j : nat) : Prop :=
  c_pos (s_ctl s) = pos /\ c_step (s_ctl s) = j /\ c_wait (s_ctl s) = false /\
  c_failed (s_ctl s) = false /\ (forall d, h_phase (s_hart s d) = Guest).

(* The request of a step, the six steps of its hart, and the take of its
   record. *)
Lemma one_step_runs : forall sc s pos j,
  wf sc -> reachable sc honest s -> settled sc s pos j ->
  pos < length (sc_changes sc) -> j < length (steps sc (change sc pos)) ->
  exists s', reachable sc honest s' /\ (forall d, h_phase (s_hart s' d) = Guest) /\
    s_ctl s' = ctaken sc (cset pos j true (S (c_num (s_ctl s))) (c_state (s_ctl s)) false).
Proof.
  intros sc s pos j Hwf Hr [Hp [Hj [Hw [Hf Hg]]]] Hpos Hjl.
  destruct s as [hs rq C]. cbn [s_ctl s_req s_hart] in *.
  assert (Hs1 : step sc honest {| s_hart := hs; s_req := rq; s_ctl := C |} LCtl
    {| s_hart := hs;
       s_req := upd rq (cawaited sc C) (snd (cchange sc C), S (c_num C));
       s_ctl := cset (c_pos C) (c_step C) true (S (c_num C)) (c_state C) false |}).
  { apply (st_ctl sc honest {| s_hart := hs; s_req := rq; s_ctl := C |}).
    apply cs_ask; [exact Hf | exact Hw | rewrite Hp; exact Hpos |].
    unfold csteps, cchange. rewrite Hp, Hj. exact Hjl. }
  assert (Hidle : idle_inv C (rq (cawaited sc C)) (hs (cawaited sc C))).
  { apply (proj2 (proj2 (ninv_reachable sc honest _ eq_refl Hr))). intros [H _].
    cbn [s_ctl] in H. congruence. }
  destruct (wf_change sc pos Hwf Hpos) as [_ [Hsnd _]].
  destruct (wf_states sc Hwf) as [_ H4].
  destruct (finish_guest sc honest
    {| s_hart := hs;
       s_req := upd rq (cawaited sc C) (snd (cchange sc C), S (c_num C));
       s_ctl := cset (c_pos C) (c_step C) true (S (c_num C)) (c_state C) false |}
    (cawaited sc C) (snd (cchange sc C)) (S (c_num C))
    (sc_root sc (snd (cchange sc C)) (cawaited sc C)))
    as [s2 [Hr2 [[Hc2 [Hq2 Ho2]] [Hg2 Hrec2]]]].
  - apply Hg.
  - cbn [s_req]. apply upd_eq.
  - destruct Hidle as [_ [_ [_ Hsv]]]. cbn [s_hart]. lia.
  - apply slot_of_state; [unfold cchange; rewrite Hp; exact Hsnd | exact H4].
  - cbn [s_ctl] in Hc2.
    assert (Hs3 : step sc honest s2 LCtl
      {| s_hart := s_hart s2; s_req := s_req s2; s_ctl := ctaken sc (s_ctl s2) |}).
    { apply st_ctl. apply cs_take; rewrite Hc2; [reflexivity | reflexivity | exact Hrec2]. }
    exists {| s_hart := s_hart s2; s_req := s_req s2; s_ctl := ctaken sc (s_ctl s2) |}.
    splits.
    + eapply reachable_step; [| exact Hs3]. eapply reachable_run; [| exact Hr2].
      eapply reachable_step; [exact Hr | exact Hs1].
    + intros e. cbn [s_hart]. destruct (Nat.eq_dec e (cawaited sc C)) as [-> | Hne];
        [exact Hg2 | rewrite (Ho2 e Hne); apply Hg].
    + cbn [s_ctl]. rewrite Hc2, <- Hp, <- Hj. reflexivity.
Qed.

Lemma change_runs : forall sc pos,
  wf sc -> pos < length (sc_changes sc) ->
  forall m s j, reachable sc honest s -> settled sc s pos j ->
  j + m = length (steps sc (change sc pos)) -> 0 < m ->
  exists s', reachable sc honest s' /\ settled sc s' (S pos) 0.
Proof.
  intros sc pos Hwf Hpos m. induction m as [| m IH]; intros s j Hr Hset Hjm Hm; [lia |].
  destruct (one_step_runs sc s pos j Hwf Hr Hset Hpos ltac:(lia)) as [s1 [Hr1 [Hg1 Hc1]]].
  destruct (Nat.eq_dec (S j) (length (steps sc (change sc pos)))) as [Hlast | Hnext].
  - exists s1. split; [exact Hr1 |].
    rewrite (ctaken_last sc (cset pos j true (S (c_num (s_ctl s))) (c_state (s_ctl s)) false)
      Hlast) in Hc1.
    unfold settled. rewrite Hc1. simpl. splits; auto.
  - apply (IH s1 (S j)); [exact Hr1 | | lia | lia].
    rewrite (ctaken_next sc (cset pos j true (S (c_num (s_ctl s))) (c_state (s_ctl s)) false)
      Hnext) in Hc1.
    unfold settled. rewrite Hc1. simpl. splits; auto.
Qed.

Lemma all_changes_run : forall sc k,
  wf sc -> k <= length (sc_changes sc) ->
  exists s, reachable sc honest s /\ settled sc s k 0.
Proof.
  intros sc k Hwf. induction k as [| k IH]; intros Hk.
  - exists (init sc). split.
    + split; [apply (proj1 (wf_states sc Hwf)) | exists []; apply run_nil].
    + unfold settled. simpl. splits; auto.
  - destruct (IH ltac:(lia)) as [s [Hr Hset]].
    apply (change_runs sc k Hwf ltac:(lia) (length (steps sc (change sc k))) s 0 Hr Hset);
      [lia | apply wf_steps; [exact Hwf | lia]].
Qed.
