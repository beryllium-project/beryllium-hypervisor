(* SPDX-License-Identifier: GPL-3.0-only *)
(*
 * Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
 *)

(*
 * Purpose: the protocol invariant of MappingModel.v's model, in two
 * parts, and what each gives. The first (ninv) is of the change numbers
 * and of each hart's place in its step: it holds in every scenario,
 * whether or not a hart may skip its fence, when the control hart writes
 * only the requests that 4.5 asks for. The second (sinv) is of the
 * states that the harts hold: it holds in every well-formed scenario,
 * under the same condition.
 * Imports: the standard library, MappingModel, MappingFacts, and
 * MappingLocal.
 *)

From Stdlib Require Import Bool List PeanoNat Lia.
Require Import MappingModel MappingFacts MappingLocal.
Import ListNotations.

(* ------------------------------------------------------------------ *)
(* The numbers, and each hart's place                                  *)
(* ------------------------------------------------------------------ *)

(* The hart whose record the control hart waits for. *)
Definition awaited (sc : scenario) (C : ctl) (d : nat) : Prop :=
  c_wait C = true /\ cawaited sc C = d.

(* The state that the change in progress reaches. *)
Definition target (sc : scenario) (C : ctl) : nat := snd (cchange sc C).

Definition rec_num (h : hart) : nat := snd (h_rec h).

(* The record that the control hart's take of d's step compares. *)
Definition right_rec (sc : scenario) (C : ctl) (d : nat) : nat * nat * nat :=
  (target sc C, sc_root sc (target sc C) d, c_num C).

(* The awaited hart: its request is the step's; before its step, its
   numbers are below the step's; in its step, it holds the step's words;
   after its record, that record is the one compared. *)
Definition await_inv (sc : scenario) (C : ctl) (d : nat) (rq : nat * nat) (h : hart)
    : Prop :=
  rq = (target sc C, c_num C) /\
  match h_phase h with
  | Guest =>
      (h_served h < c_num C /\ rec_num h < c_num C) \/
      (h_served h = c_num C /\ h_cur h = target sc C /\ h_rec h = right_rec sc C d)
  | Checked i n v | Written i n v | Fenced i n v | Backed i n v =>
      i = target sc C /\ n = c_num C /\ v = sc_root sc (target sc C) d /\
      h_served h < c_num C /\ rec_num h < c_num C
  | Noted i n v =>
      i = target sc C /\ n = c_num C /\ v = sc_root sc (target sc C) d /\
      h_served h = c_num C /\ h_cur h = target sc C /\ rec_num h < c_num C
  | Failed =>
      rec_num h < c_num C \/
      (h_served h = c_num C /\ h_cur h = target sc C /\ h_rec h = right_rec sc C d)
  end.

(* Every other hart: in its guest or failed, its last request served and
   recorded. *)
Definition idle_inv (C : ctl) (rq : nat * nat) (h : hart) : Prop :=
  (h_phase h = Guest \/ h_phase h = Failed) /\
  snd rq = h_served h /\ rec_num h = h_served h /\ h_served h <= c_num C.

Definition ninv (sc : scenario) (s : sys) : Prop :=
  (c_wait (s_ctl s) = true ->
     c_pos (s_ctl s) < length (sc_changes sc) /\
     c_step (s_ctl s) < length (csteps sc (s_ctl s))) /\
  (forall d, awaited sc (s_ctl s) d -> await_inv sc (s_ctl s) d (s_req s d) (s_hart s d)) /\
  (forall d, ~ awaited sc (s_ctl s) d -> idle_inv (s_ctl s) (s_req s d) (s_hart s d)).

Lemma awaited_dec : forall sc C d, awaited sc C d \/ ~ awaited sc C d.
Proof.
  intros sc C d. unfold awaited.
  destruct (c_wait C); [| right; intros [H _]; discriminate].
  destruct (Nat.eq_dec (cawaited sc C) d) as [H | H];
    [left; split; [reflexivity | exact H] | right; intros [_ H']; contradiction].
Qed.

Lemma ninv_init : forall sc, ninv sc (init sc).
Proof.
  intros sc. unfold ninv, awaited, idle_inv, rec_num. simpl. splits.
  - intros H. discriminate.
  - intros d [H _]. discriminate.
  - intros d _. splits; auto.
Qed.

(* A hart that is not awaited takes no protocol step. *)
Lemma idle_no_hstep : forall sc va d C rq h h',
  idle_inv C rq h -> hstep sc va d rq h h' -> False.
Proof.
  intros sc va d C rq h h' [Hph [Hrq _]] Hh.
  destruct Hh as [h i n v Hp Hr Hsv Hsl | h i n Hp Hr Hne Hbad
    | h i n v w Hp | h i n v Hp | h i n v Hsk Hp | h i n v Hp Hv
    | h i n v Hp Hv | h i n v Hp | h i n v Hp];
    try (destruct Hph as [Hph | Hph]; rewrite Hp in Hph; discriminate).
  - subst rq. simpl in Hrq. lia.
  - subst rq. simpl in Hrq. lia.
Qed.

Lemma await_hstep : forall sc va C d rq h h',
  await_inv sc C d rq h -> hstep sc va d rq h h' -> await_inv sc C d rq h'.
Proof.
  intros sc va C d rq h h' [Hrq Hm] Hh. split; [exact Hrq |].
  unfold rec_num in *.
  destruct Hh as [h i n v Hp Hr Hsv Hsl | h i n Hp Hr Hne Hbad
    | h i n v w Hp | h i n v Hp | h i n v Hsk Hp | h i n v Hp Hv
    | h i n v Hp Hv | h i n v Hp | h i n v Hp];
    rewrite Hp in Hm; unfold hphase, hset; simpl.
  - rewrite Hrq in Hr. inversion Hr; subst i n.
    destruct Hm as [[Hs Hr'] | [Hs _]]; [| lia].
    apply slot_some in Hsl as [_ [_ Hv]]. splits; auto.
  - destruct Hm as [[_ Hr'] | Hm]; [left; exact Hr' | right; exact Hm].
  - exact Hm.
  - exact Hm.
  - exact Hm.
  - exact Hm.
  - left. tauto.
  - destruct Hm as [Hi [Hn [Hv [_ Hr']]]]. splits; auto.
  - destruct Hm as [Hi [Hn [Hv [Hs [Hc _]]]]]. right. unfold right_rec. subst. splits; auto.
Qed.

(* What a hart's step leaves of the words that the states part reads. *)
Lemma await_hstep_cur : forall sc va C d rq h h',
  await_inv sc C d rq h -> hstep sc va d rq h h' ->
  (h_cur h' = h_cur h /\ h_served h' = h_served h) \/ h_served h' = c_num C.
Proof.
  intros sc va C d rq h h' [_ Hm] Hh.
  destruct Hh as [h i n v Hp Hr Hsv Hsl | h i n Hp Hr Hne Hbad
    | h i n v w Hp | h i n v Hp | h i n v Hsk Hp | h i n v Hp Hv
    | h i n v Hp Hv | h i n v Hp | h i n v Hp];
    unfold hphase, hset; simpl; auto.
  right. rewrite Hp in Hm. tauto.
Qed.

Lemma await_fail : forall sc C d rq h,
  h_phase h <> Failed -> await_inv sc C d rq h -> await_inv sc C d rq (hphase h Failed).
Proof.
  intros sc C d rq h Hnf [Hrq Hm]. split; [exact Hrq |].
  unfold hphase, hset, rec_num in *; simpl.
  destruct (h_phase h); try tauto.
Qed.

Lemma await_same : forall sc C d rq h1 h2,
  same_but_cache h1 h2 -> await_inv sc C d rq h1 -> await_inv sc C d rq h2.
Proof.
  intros sc C d rq h1 h2 [Hg [Hp [Hs [Hc Hr]]]] [Hrq Hm]. split; [exact Hrq |].
  unfold rec_num. rewrite Hp, Hs, Hc, Hr. exact Hm.
Qed.

Lemma idle_same : forall C rq h1 h2,
  same_but_cache h1 h2 -> idle_inv C rq h1 -> idle_inv C rq h2.
Proof.
  intros C rq h1 h2 [Hg [Hp [Hs [Hc Hr]]]] Hi.
  unfold idle_inv, rec_num in *. rewrite Hp, Hs, Hr. exact Hi.
Qed.

(* The awaited hart whose record is the right one becomes idle. *)
Lemma await_taken : forall sc C d rq h,
  await_inv sc C d rq h -> h_rec h = right_rec sc C d -> idle_inv C rq h.
Proof.
  intros sc C d rq h [Hrq Hm] Hrec. unfold idle_inv, rec_num in *.
  rewrite Hrq. simpl. rewrite Hrec in *. unfold right_rec in *. simpl in *.
  destruct (h_phase h); try lia.
  - destruct Hm as [[_ H] | [Hs _]]; [lia | splits; auto; lia].
  - destruct Hm as [H | [Hs _]]; [lia | splits; auto; lia].
Qed.

Lemma ninv_with_hart : forall sc s d h,
  ninv sc s ->
  (awaited sc (s_ctl s) d -> await_inv sc (s_ctl s) d (s_req s d) h) ->
  (~ awaited sc (s_ctl s) d -> idle_inv (s_ctl s) (s_req s d) h) ->
  ninv sc (with_hart s d h).
Proof.
  intros sc s d h [Hc [Ha Hi]] Hd1 Hd2. unfold ninv.
  rewrite with_hart_ctl, with_hart_req. splits; [exact Hc | |].
  - intros e He. destruct (Nat.eq_dec e d) as [-> | Hne].
    + rewrite with_hart_same. apply Hd1. exact He.
    + rewrite with_hart_other by exact Hne. apply Ha. exact He.
  - intros e He. destruct (Nat.eq_dec e d) as [-> | Hne].
    + rewrite with_hart_same. apply Hd2. exact He.
    + rewrite with_hart_other by exact Hne. apply Hi. exact He.
Qed.

Lemma ninv_ctl : forall sc va s s',
  v_any_request va = false -> ninv sc s -> s_hart s' = s_hart s ->
  cstep sc va (s_hart s) (s_req s) (s_ctl s) (s_req s') (s_ctl s') -> ninv sc s'.
Proof.
  intros sc va s s' Hva Hinv Hh Hc.
  destruct s as [hs rq0 C0]. destruct s' as [hs' rq C].
  unfold ninv in Hinv. cbn [s_ctl s_req s_hart] in *. subst hs'.
  destruct Hinv as [Hctl [Ha Hi]].
  destruct Hc as [rq0 C0 Hf Hw Hp Hs | rq0 C0 Hf Hw Hr | rq0 C0 i v Hf Hw Hr Hne
    | rq0 C0 d i n Hv].
  - (* the request of the next step *)
    unfold ninv. simpl. splits.
    + intros _. split; [exact Hp | exact Hs].
    + intros d [_ Hd]. rewrite cawaited_cset in Hd. subst d.
      assert (Hidle : idle_inv C0 (rq0 (cawaited sc C0)) (hs (cawaited sc C0))).
      { apply Hi. intros [H _]. congruence. }
      destruct Hidle as [Hph [Hrq [Hrec Hsv]]].
      split; [rewrite upd_eq; reflexivity |].
      unfold rec_num in *. simpl.
      destruct Hph as [Hph | Hph]; rewrite Hph; [left | left]; lia.
    + intros d Hd. assert (Hne : d <> cawaited sc C0).
      { intros ->. apply Hd. split; [reflexivity | apply cawaited_cset]. }
      rewrite upd_ne by exact Hne.
      assert (Hidle : idle_inv C0 (rq0 d) (hs d)).
      { apply Hi. intros [H _]. congruence. }
      destruct Hidle as [Hph [Hrq [Hrec Hsv]]]. unfold idle_inv. simpl. splits; auto.
  - (* a take *)
    assert (Hn : c_num (ctaken sc C0) = c_num C0 /\ c_wait (ctaken sc C0) = false).
    { unfold ctaken. destruct (S (c_step C0) =? length (csteps sc C0)); split; reflexivity. }
    destruct Hn as [Hn Hw'].
    unfold ninv. simpl. splits.
    + intros H. congruence.
    + intros d [H _]. congruence.
    + intros d _.
      assert (Hidle : idle_inv C0 (rq0 d) (hs d)).
      { destruct (awaited_dec sc C0 d) as [Had | Had]; [| apply Hi; exact Had].
        destruct Had as [_ Had]. subst d. eapply await_taken; [| exact Hr].
        apply Ha. split; [exact Hw | reflexivity]. }
      unfold idle_inv in *. rewrite Hn. exact Hidle.
  - (* a refused take: the control hart has failed *)
    unfold ninv. simpl. splits; [exact Hctl | exact Ha | exact Hi].
  - (* a forged request *)
    congruence.
Qed.

Lemma ninv_step : forall sc va s l s',
  v_any_request va = false -> ninv sc s -> step sc va s l s' -> ninv sc s'.
Proof.
  intros sc va s l s' Hva Hinv Hst.
  destruct Hst as [s d h Hh | s d Hnf | s d p k Hnf Hg | s d e Hg Hin | s rq C Hc | s Hf].
  - apply ninv_with_hart; [exact Hinv | |].
    + intros Ha. eapply await_hstep; [| exact Hh]. apply (proj1 (proj2 Hinv)). exact Ha.
    + intros Ha. exfalso. eapply idle_no_hstep; [| exact Hh].
      apply (proj2 (proj2 Hinv)). exact Ha.
  - apply ninv_with_hart; [exact Hinv | |].
    + intros Ha. apply await_fail; [exact Hnf |]. apply (proj1 (proj2 Hinv)). exact Ha.
    + intros Ha. destruct (proj2 (proj2 Hinv) d Ha) as [_ Hi].
      unfold idle_inv, hphase, hset, rec_num in *. simpl. auto.
  - assert (Hsame : same_but_cache (s_hart s d) (filled (s_hart s d) p k)).
    { unfold same_but_cache, filled, hset. simpl. auto. }
    apply ninv_with_hart; [exact Hinv | |].
    + intros Ha. eapply await_same; [exact Hsame |]. apply (proj1 (proj2 Hinv)). exact Ha.
    + intros Ha. eapply idle_same; [exact Hsame |]. apply (proj2 (proj2 Hinv)). exact Ha.
  - exact Hinv.
  - eapply ninv_ctl; [exact Hva | exact Hinv | reflexivity | exact Hc].
  - exact Hinv.
Qed.

Lemma ninv_run : forall sc va s tr s',
  v_any_request va = false -> run sc va s tr s' -> ninv sc s -> ninv sc s'.
Proof.
  intros sc va s tr s' Hva Hr. induction Hr as [s | s l s1 tr s2 Hs Hr IH]; auto.
  intros Hi. apply IH. eapply ninv_step; eauto.
Qed.

Lemma ninv_reachable : forall sc va s,
  v_any_request va = false -> reachable sc va s -> ninv sc s.
Proof.
  intros sc va s Hva [_ [tr Hr]]. eapply ninv_run; [exact Hva | exact Hr |].
  apply ninv_init.
Qed.

(* ------------------------------------------------------------------ *)
(* The states that the harts hold                                      *)
(* ------------------------------------------------------------------ *)

(* The state that an idle hart holds: the state that the change in
   progress reaches if its record has been taken, else the state
   reached. *)
Definition held (sc : scenario) (C : ctl) (d : nat) : nat :=
  if takenb sc C d then target sc C else c_state C.

Definition sinv (sc : scenario) (s : sys) : Prop :=
  c_state (s_ctl s) < nstates sc /\
  c_state (s_ctl s) = after_changes sc (c_pos (s_ctl s)) /\
  c_pos (s_ctl s) <= length (sc_changes sc) /\
  (forall d, awaited sc (s_ctl s) d -> h_served (s_hart s d) < c_num (s_ctl s) ->
     same_map sc (h_cur (s_hart s d)) (c_state (s_ctl s)) d) /\
  (forall d, ~ awaited sc (s_ctl s) d ->
     same_map sc (h_cur (s_hart s d)) (held sc (s_ctl s) d) d).

Lemma sinv_init : forall sc, wf sc -> sinv sc (init sc).
Proof.
  intros sc Hwf. destruct (wf_states sc Hwf) as [H0 _].
  unfold sinv, held, awaited. simpl. splits; auto; [lia | |].
  - intros d [H _]. discriminate.
  - intros d _. apply same_map_refl.
Qed.

(* The awaited hart's record has not been taken yet. *)
Lemma awaited_not_taken : forall sc C,
  c_step C < length (csteps sc C) -> takenb sc C (cawaited sc C) = false.
Proof.
  intros sc C Hs. destruct (takenb sc C (cawaited sc C)) eqn:E; [| reflexivity].
  exfalso. apply takenb_spec in E. unfold cawaited in E.
  eapply nth_not_in_firstn; [apply steps_nodup | exact Hs | exact E].
Qed.

Lemma sinv_with_hart : forall sc s d h,
  sinv sc s ->
  (awaited sc (s_ctl s) d -> h_served h < c_num (s_ctl s) ->
     same_map sc (h_cur h) (c_state (s_ctl s)) d) ->
  (~ awaited sc (s_ctl s) d -> same_map sc (h_cur h) (held sc (s_ctl s) d) d) ->
  sinv sc (with_hart s d h).
Proof.
  intros sc s d h [H1 [H2 [H3 [Ha Hi]]]] Hd1 Hd2. unfold sinv.
  rewrite with_hart_ctl. splits; [exact H1 | exact H2 | exact H3 | |].
  - intros e He Hs. destruct (Nat.eq_dec e d) as [-> | Hne].
    + rewrite with_hart_same in *. apply Hd1; assumption.
    + rewrite with_hart_other in * by exact Hne. apply Ha; assumption.
  - intros e He. destruct (Nat.eq_dec e d) as [-> | Hne].
    + rewrite with_hart_same. apply Hd2. exact He.
    + rewrite with_hart_other by exact Hne. apply Hi. exact He.
Qed.

Lemma sinv_ctl : forall sc va s s',
  wf sc -> v_any_request va = false -> ninv sc s -> sinv sc s -> s_hart s' = s_hart s ->
  cstep sc va (s_hart s) (s_req s) (s_ctl s) (s_req s') (s_ctl s') -> sinv sc s'.
Proof.
  intros sc va s s' Hwf Hva Hn Hinv Hh Hc.
  destruct s as [hs rq0 C0]. destruct s' as [hs' rq C]. unfold ninv, sinv in Hn, Hinv.
  cbn [s_ctl s_req s_hart] in *. subst hs'.
  destruct Hn as [Hctl [Hna Hni]].
  destruct Hinv as [H1 [H2 [H3 [Ha Hi]]]].
  destruct Hc as [rq0 C0 Hf Hw Hp Hs | rq0 C0 Hf Hw Hr | rq0 C0 i v Hf Hw Hr Hne
    | rq0 C0 d i n Hv].
  - (* the request of the next step *)
    unfold sinv. simpl. splits; [exact H1 | exact H2 | exact H3 | |].
    + intros d [_ Hd] _. rewrite cawaited_cset in Hd. subst d.
      assert (Hm : same_map sc (h_cur (hs (cawaited sc C0))) (held sc C0 (cawaited sc C0))
        (cawaited sc C0)) by (apply Hi; intros [H _]; congruence).
      unfold held in Hm. rewrite awaited_not_taken in Hm by exact Hs. exact Hm.
    + intros d Hd. assert (Hne : d <> cawaited sc C0).
      { intros ->. apply Hd. split; [reflexivity | apply cawaited_cset]. }
      apply Hi. intros [H _]. congruence.
  - (* a take: the hart whose record is taken holds the state that the
       change reaches *)
    destruct (Hctl Hw) as [Hpos Hstep].
    assert (Hcur : h_cur (hs (cawaited sc C0)) = target sc C0).
    { destruct (Hna (cawaited sc C0) (conj Hw eq_refl)) as [_ Hm].
      unfold right_rec, rec_num in *. rewrite Hr in Hm. simpl in Hm.
      destruct (h_phase (hs (cawaited sc C0))); try lia; tauto. }
    destruct (Nat.eq_dec (S (c_step C0)) (length (csteps sc C0))) as [Hlast | Hnext].
    + (* the change's last step *)
      rewrite ctaken_last by exact Hlast. destruct (wf_change sc (c_pos C0) Hwf Hpos)
        as [Hfst [Hsnd [Hch _]]].
      unfold sinv. simpl. splits; [exact Hsnd | reflexivity | lia | |].
      * intros d [H _]. discriminate.
      * intros d _. unfold held, takenb. simpl.
        destruct (Nat.eq_dec d (cawaited sc C0)) as [-> | Hne];
          [rewrite Hcur; apply same_map_refl |].
        destruct (in_dec Nat.eq_dec d (csteps sc C0)) as [Hin | Hout].
        -- destruct (in_firstn_last _ _ _ Hlast Hin) as [Hf' | Heq]; [| contradiction].
           assert (Ht : takenb sc C0 d = true) by (apply takenb_spec; exact Hf').
           assert (Hm : same_map sc (h_cur (hs d)) (held sc C0 d) d)
             by (apply Hi; intros [_ H]; congruence).
           unfold held in Hm. rewrite Ht in Hm. exact Hm.
        -- assert (Ht : takenb sc C0 d = false).
           { destruct (takenb sc C0 d) eqn:E; [| reflexivity].
             apply takenb_spec, in_firstn_in in E. contradiction. }
           assert (Hm : same_map sc (h_cur (hs d)) (held sc C0 d) d)
             by (apply Hi; intros [_ H]; congruence).
           unfold held in Hm. rewrite Ht in Hm.
           eapply same_map_trans; [exact Hm |]. rewrite H2, <- Hch.
           apply unchanged_same_map; [exact Hwf | exact Hpos | exact Hout].
    + (* a later step of the change *)
      rewrite ctaken_next by exact Hnext.
      unfold sinv. simpl. splits; [exact H1 | exact H2 | exact H3 | |].
      * intros d [H _]. discriminate.
      * intros d _.
        assert (Htk : forall e, takenb sc (cset (c_pos C0) (S (c_step C0)) false (c_num C0)
            (c_state C0) false) e = true <-> takenb sc C0 e = true \/ e = cawaited sc C0).
        { intros e. rewrite !takenb_spec, csteps_cset. simpl.
          apply in_firstn_succ. exact Hstep. }
        unfold held at 1. destruct (Nat.eq_dec d (cawaited sc C0)) as [-> | Hne].
        -- replace (takenb sc _ (cawaited sc C0)) with true
             by (symmetry; apply Htk; right; reflexivity).
           rewrite Hcur. apply same_map_refl.
        -- assert (Hm : same_map sc (h_cur (hs d)) (held sc C0 d) d)
             by (apply Hi; intros [_ H]; congruence).
           unfold held in Hm.
           destruct (takenb sc C0 d) eqn:E.
           ++ replace (takenb sc _ d) with true by (symmetry; apply Htk; left; exact E).
              exact Hm.
           ++ replace (takenb sc _ d) with false.
              ** exact Hm.
              ** symmetry. destruct (takenb sc (cset _ _ _ _ _ _) d) eqn:E'; [| reflexivity].
                 apply Htk in E'. destruct E' as [E' | E']; congruence.
  - (* a refused take: the control hart has failed *)
    unfold sinv. simpl. splits; [exact H1 | exact H2 | exact H3 | exact Ha | exact Hi].
  - congruence.
Qed.

Lemma sinv_step : forall sc va s l s',
  wf sc -> v_any_request va = false -> ninv sc s -> sinv sc s -> step sc va s l s' ->
  sinv sc s'.
Proof.
  intros sc va s l s' Hwf Hva Hn Hinv Hst.
  destruct Hst as [s d h Hh | s d Hnf | s d p k Hnf Hg | s d e Hg Hin | s rq C Hc | s Hf].
  - apply sinv_with_hart; [exact Hinv | |].
    + intros Ha Hs. destruct (await_hstep_cur sc va (s_ctl s) d (s_req s d) (s_hart s d) h
        (proj1 (proj2 Hn) d Ha) Hh) as [[Hc Hs'] | Hs']; [| lia].
      rewrite Hc. apply (proj1 (proj2 (proj2 (proj2 Hinv)))); [exact Ha | lia].
    + intros Ha. exfalso. eapply idle_no_hstep; [| exact Hh].
      apply (proj2 (proj2 Hn)). exact Ha.
  - apply sinv_with_hart; [exact Hinv | |].
    + intros Ha Hs. apply (proj1 (proj2 (proj2 (proj2 Hinv)))); assumption.
    + intros Ha. apply (proj2 (proj2 (proj2 (proj2 Hinv)))). exact Ha.
  - apply sinv_with_hart; [exact Hinv | |].
    + intros Ha Hs. apply (proj1 (proj2 (proj2 (proj2 Hinv)))); assumption.
    + intros Ha. apply (proj2 (proj2 (proj2 (proj2 Hinv)))). exact Ha.
  - exact Hinv.
  - eapply sinv_ctl; [exact Hwf | exact Hva | exact Hn | exact Hinv | reflexivity | exact Hc].
  - exact Hinv.
Qed.

Lemma inv_run : forall sc va s tr s',
  wf sc -> v_any_request va = false -> run sc va s tr s' ->
  ninv sc s /\ sinv sc s -> ninv sc s' /\ sinv sc s'.
Proof.
  intros sc va s tr s' Hwf Hva Hr. induction Hr as [s | s l s1 tr s2 Hs Hr IH]; auto.
  intros [Hn Hi]. apply IH. split.
  - eapply ninv_step; eauto.
  - eapply sinv_step; eauto.
Qed.

Lemma inv_reachable : forall sc va s,
  wf sc -> v_any_request va = false -> reachable sc va s -> ninv sc s /\ sinv sc s.
Proof.
  intros sc va s Hwf Hva [_ [tr Hr]]. eapply inv_run; [exact Hwf | exact Hva | exact Hr |].
  split; [apply ninv_init | apply sinv_init; exact Hwf].
Qed.

(* ------------------------------------------------------------------ *)
(* What the invariant gives                                            *)
(* ------------------------------------------------------------------ *)

(* A request whose number no record of its hart carries is the awaited
   step's. *)
Lemma outstanding_awaited : forall sc s d,
  ninv sc s -> outstanding s d ->
  awaited sc (s_ctl s) d /\ s_req s d = (target sc (s_ctl s), c_num (s_ctl s)).
Proof.
  intros sc s d [_ [Ha Hi]] Ho. destruct (awaited_dec sc (s_ctl s) d) as [Had | Had].
  - split; [exact Had | apply (Ha d Had)].
  - exfalso. destruct (Hi d Had) as [_ [Hrq [Hrec _]]].
    unfold outstanding, rec_num in *. lia.
Qed.

(* The awaited hart's record that carries the step's number is the right
   one. *)
Lemma await_rec : forall sc C d rq h,
  await_inv sc C d rq h -> rec_num h = c_num C -> h_rec h = right_rec sc C d.
Proof.
  intros sc C d rq h [_ Hm] Hn. destruct (h_phase h).
  - destruct Hm as [[_ H] | [_ [_ H]]]; [lia | exact H].
  - destruct Hm as [_ [_ [_ [_ H]]]]. lia.
  - destruct Hm as [_ [_ [_ [_ H]]]]. lia.
  - destruct Hm as [_ [_ [_ [_ H]]]]. lia.
  - destruct Hm as [_ [_ [_ [_ H]]]]. lia.
  - destruct Hm as [_ [_ [_ [_ [_ H]]]]]. lia.
  - destruct Hm as [H | [_ [_ H]]]; [lia | exact H].
Qed.

(* Of the awaited hart's protocol steps, only the readback after a write
   that did not take fails it. *)
Lemma await_hstep_fails : forall sc va C d rq h h',
  wf sc -> c_pos C < length (sc_changes sc) ->
  await_inv sc C d rq h -> hstep sc va d rq h h' -> h_phase h' = Failed ->
  untaken_write h.
Proof.
  intros sc va C d rq h h' Hwf Hpos [Hrq Hm] Hh Hf.
  destruct Hh as [h i n v Hp Hr Hsv Hsl | h i n Hp Hr Hne Hbad
    | h i n v w Hp | h i n v Hp | h i n v Hsk Hp | h i n v Hp Hv
    | h i n v Hp Hv | h i n v Hp | h i n v Hp];
    unfold hphase, hset in Hf; simpl in Hf; try discriminate.
  - exfalso. rewrite Hp in Hm. rewrite Hrq in Hr. inversion Hr; subst i n.
    destruct Hm as [[Hs _] | [Hs _]]; [| lia].
    destruct Hbad as [Hlt | Hnone]; [lia |].
    destruct (wf_change sc (c_pos C) Hwf Hpos) as [_ [Hsnd _]].
    destruct (wf_states sc Hwf) as [_ H4].
    rewrite (slot_of_state sc d (target sc C) Hsnd H4) in Hnone. discriminate.
  - exists i, n, v. split; assumption.
Qed.

(* Each hart in its guest holds the state reached, or, once its record
   has been taken or its step is done, the state that the change
   reaches. *)
Lemma guest_holds : forall sc s d,
  ninv sc s -> sinv sc s -> h_phase (s_hart s d) = Guest ->
  same_map sc (h_cur (s_hart s d)) (c_state (s_ctl s)) d \/
  (takenb sc (s_ctl s) d = true /\ ~ awaited sc (s_ctl s) d /\
   same_map sc (h_cur (s_hart s d)) (target sc (s_ctl s)) d) \/
  (awaited sc (s_ctl s) d /\ h_cur (s_hart s d) = target sc (s_ctl s)).
Proof.
  intros sc s d [_ [Ha _]] [_ [_ [_ [Hsa Hsi]]]] Hg.
  destruct (awaited_dec sc (s_ctl s) d) as [Had | Had].
  - destruct (Ha d Had) as [_ Hm]. rewrite Hg in Hm.
    destruct Hm as [[Hs _] | [_ [Hc _]]]; [left; apply Hsa; assumption | right; right; auto].
  - specialize (Hsi d Had). unfold held in Hsi.
    destruct (takenb sc (s_ctl s) d) eqn:E; [right; left; auto | left; exact Hsi].
Qed.

(* A VS domain whose step of a change gives has its step after every
   withdrawal's: once its step is asked, each loser's record has been
   taken. *)
Lemma losers_taken : forall sc C d d',
  wf sc -> c_pos C < length (sc_changes sc) ->
  gainerb sc (cchange sc C) d = true -> loserb sc (cchange sc C) d' = true ->
  d' < sc_ndom sc ->
  takenb sc C d = true \/ (c_step C < length (csteps sc C) /\ cawaited sc C = d) ->
  takenb sc C d' = true.
Proof.
  intros sc C d d' Hwf Hpos Hgd Hld' Hd' Hd.
  destruct (wf_change sc (c_pos C) Hwf Hpos) as [_ [_ [_ [Hlg _]]]].
  unfold cchange in *.
  assert (Hld : loserb sc (change sc (c_pos C)) d = false).
  { destruct (Hlg d) as [H | H]; [exact H | congruence]. }
  apply takenb_spec. unfold csteps, cchange, steps.
  apply (firstn_covers (losers sc (change sc (c_pos C))) (gainers sc (change sc (c_pos C)))
    (c_step C) d d').
  - intros Hin. apply in_losers in Hin as [_ Hin]. congruence.
  - apply in_losers. split; assumption.
  - destruct Hd as [Hd | [Hs Hd]]; [left | right; split; [exact Hs | exact Hd]].
    apply takenb_spec in Hd. exact Hd.
Qed.

(* A hart in its guest uses only what the state that its private word
   names gives, where no fence is skipped. *)
Lemma use_has : forall sc va s d p k,
  wf sc -> v_skip_fence va = false -> reachable sc va s -> can_use sc s d p k ->
  has sc (h_cur (s_hart s d)) d p k.
Proof.
  intros sc va s d p k Hwf Hsk Hr [Hg Hu].
  destruct (reachable_local sc va s Hr d) as [_ [Hgive [_ [Hroot Hph]]]].
  unfold cache_root in Hroot. specialize (Hroot Hsk). rewrite Hg in Hroot.
  unfold phase_root in Hph. rewrite Hg in Hph. destruct Hph as [_ [Hc Hcur]].
  apply (proj1 (gives_root sc (h_cur (s_hart s d)) d p k Hwf Hcur)). rewrite <- Hc.
  destruct Hu as [[e [He [Hp Hk]]] | Hu]; [| exact Hu].
  rewrite <- (Hroot e He), <- Hp, <- Hk. apply Hgive. exact He.
Qed.

(* A hart whose record has been taken is not the awaited one. *)
Lemma taken_not_awaited : forall sc s d,
  ninv sc s -> takenb sc (s_ctl s) d = true -> ~ awaited sc (s_ctl s) d.
Proof.
  intros sc s d [Hctl _] Ht [Hw Ha]. destruct (Hctl Hw) as [_ Hs].
  apply takenb_spec in Ht. rewrite <- Ha in Ht. unfold cawaited in Ht.
  eapply nth_not_in_firstn; [apply steps_nodup | exact Hs | exact Ht].
Qed.
