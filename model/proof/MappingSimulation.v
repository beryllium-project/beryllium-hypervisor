(* SPDX-License-Identifier: GPL-3.0-only *)
(*
 * Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
 *)

(*
 * Purpose: how the atomic model of MappingModel.v follows the protocol's
 * model (planning/mvp-m16-design.md, 4.14, the second target). The one
 * fixed function, abstract, reads the control hart's words alone.
 * In the honest model, whatever a guest can use, the state that it reads
 * gives (the key lemma). Where the control hart writes only the
 * requests that 4.5 asks for, each step leaves what it reads as it was,
 * or is the control hart's step at a change's one point and moves it by
 * one change of the atomic model. So a run of the honest model has the
 * guests' accesses of a run of the atomic model.
 * Imports: the standard library, MappingModel, MappingFacts,
 * MappingLocal, and MappingProtocol.
 *)

From Stdlib Require Import Bool List PeanoNat Lia.
Require Import MappingModel MappingFacts MappingLocal MappingProtocol.
Import ListNotations.

(* ------------------------------------------------------------------ *)
(* What abstract reads                                                 *)
(* ------------------------------------------------------------------ *)

(* abstract, as a function of the control hart's words. *)
Definition actl (sc : scenario) (C : ctl) : nat * nat :=
  if switchedb sc C
  then (snd (cchange sc C), S (c_pos C))
  else (c_state C, c_pos C).

(* Before its first request a change has not happened. *)
Lemma switchedb_start : forall sc C,
  c_wait C = false -> c_step C = 0 -> switchedb sc C = false.
Proof.
  intros sc C Hw Hs. unfold switchedb. rewrite Hw, Hs.
  destruct (c_pos C <? length (sc_changes sc)); [| reflexivity]. cbn [andb].
  destruct (length (losers sc (cchange sc C))); reflexivity.
Qed.

Lemma abstract_init : forall sc, abstract sc (init sc) = (0, 0).
Proof.
  intros sc. unfold abstract. rewrite switchedb_start by reflexivity. reflexivity.
Qed.

Lemma astep_access : forall sc a d p k, has sc (fst a) d p k -> astep sc a (AAcc d p k) a.
Proof.
  intros sc [i pos] d p k H. apply as_access. exact H.
Qed.

(* ------------------------------------------------------------------ *)
(* A change's withdrawals                                              *)
(* ------------------------------------------------------------------ *)

(* The first j steps of a change, j at most its withdrawals, are
   withdrawals. *)
Lemma firstn_losers : forall sc c j d,
  j <= length (losers sc c) -> In d (firstn j (steps sc c)) -> loserb sc c d = true.
Proof.
  intros sc c j d Hj H. unfold steps in H. rewrite firstn_app in H.
  replace (j - length (losers sc c)) with 0 in H by lia.
  rewrite firstn_0, app_nil_r in H. apply in_firstn_in, in_losers in H.
  exact (proj2 H).
Qed.

(* The step at place j, j below the withdrawals, is a withdrawal. *)
Lemma nth_loser : forall sc c j,
  j < length (losers sc c) -> loserb sc c (nth j (steps sc c) 0) = true.
Proof.
  intros sc c j Hj. unfold steps. rewrite app_nth1 by exact Hj.
  assert (Hin : In (nth j (losers sc c) 0) (losers sc c)) by (apply nth_In; exact Hj).
  apply in_losers in Hin. exact (proj2 Hin).
Qed.

(* From the place of the last withdrawal on, the steps before hold every
   withdrawal. *)
Lemma losers_in_firstn : forall sc c j d,
  length (losers sc c) <= j -> d < sc_ndom sc -> loserb sc c d = true ->
  In d (firstn j (steps sc c)).
Proof.
  intros sc c j d Hj Hd Hl. unfold steps. rewrite firstn_app. apply in_or_app.
  left. rewrite firstn_all2 by exact Hj. apply in_losers. split; assumption.
Qed.

(* A VS domain that does not lose in a change keeps each right. *)
Lemma keeps_rights : forall sc c d p k,
  loserb sc c d = false -> has sc (fst c) d p k -> has sc (snd c) d p k.
Proof.
  intros sc c d p k Hl Hf.
  destruct (has_dec sc (snd c) d p k) as [H | H]; [exact H |].
  assert (Ht : loserb sc c d = true) by (apply loserb_spec; exists p, k; split; assumption).
  congruence.
Qed.

(* In a well-formed scenario, one that loses in a change gains nothing. *)
Lemma only_loses : forall sc j d p k,
  wf sc -> j < length (sc_changes sc) -> loserb sc (change sc j) d = true ->
  has sc (snd (change sc j)) d p k -> has sc (fst (change sc j)) d p k.
Proof.
  intros sc j d p k Hwf Hj Hl Hs.
  destruct (wf_change sc j Hwf Hj) as [_ [_ [_ [Hlg _]]]].
  destruct (has_dec sc (fst (change sc j)) d p k) as [H | H]; [exact H |].
  exfalso. destruct (Hlg d) as [Hn | Hn]; [congruence |].
  assert (Hg : gainerb sc (change sc j) d = true)
    by (apply gainerb_spec; exists p, k; split; assumption).
  congruence.
Qed.

(* The control hart's word for the state reached is the state that the
   change at its place leaves. *)
Lemma state_left : forall sc s,
  wf sc -> sinv sc s -> c_pos (s_ctl s) < length (sc_changes sc) ->
  c_state (s_ctl s) = fst (cchange sc (s_ctl s)).
Proof.
  intros sc s Hwf [_ [Hst _]] Hpos.
  destruct (wf_change sc (c_pos (s_ctl s)) Hwf Hpos) as [_ [_ [Hch _]]].
  unfold cchange. rewrite Hst, Hch. reflexivity.
Qed.

(* Past the last change no record has been taken. *)
Lemma takenb_past : forall sc C d,
  length (sc_changes sc) <= c_pos C -> takenb sc C d = false.
Proof.
  intros sc C d Hp. destruct (takenb sc C d) eqn:E; [exfalso | reflexivity].
  apply takenb_spec, in_firstn_in in E. unfold csteps, cchange, change in E.
  rewrite nth_overflow in E by exact Hp. apply steps_spec in E as [_ [E | E]].
  - apply loserb_spec in E as [p [k [H1 H2]]]. contradiction.
  - apply gainerb_spec in E as [p [k [H1 H2]]]. contradiction.
Qed.

(* ------------------------------------------------------------------ *)
(* The key lemma                                                       *)
(* ------------------------------------------------------------------ *)

(* Whatever a guest can use, the state that abstract reads gives it. *)
Lemma use_is_atomic : forall sc s d p k,
  wf sc -> reachable sc honest s -> can_use sc s d p k ->
  has sc (fst (abstract sc s)) d p k.
Proof.
  intros sc s d p k Hwf Hr Hu.
  destruct (inv_reachable sc honest s Hwf eq_refl Hr) as [Hn Hs].
  assert (Hh := use_has sc honest s d p k Hwf eq_refl Hr Hu).
  assert (Hg := guest_holds sc s d Hn Hs (proj1 Hu)).
  unfold abstract, switchedb.
  destruct (c_pos (s_ctl s) <? length (sc_changes sc)) eqn:Hpos; cbn [andb].
  2: { (* past the last change: the state reached *)
    apply Nat.ltb_ge in Hpos. cbn [fst].
    destruct Hg as [Hm | [[Ht _] | [[Hw _] _]]]; [apply Hm; exact Hh | |].
    - rewrite takenb_past in Ht by exact Hpos. discriminate.
    - destruct Hn as [Hctl _]. destruct (Hctl Hw) as [Hp _]. lia. }
  apply Nat.ltb_lt in Hpos.
  assert (Hleft := state_left sc s Hwf Hs Hpos).
  destruct (length (losers sc (cchange sc (s_ctl s))) =? 0) eqn:HL.
  - (* a change with no withdrawal: it happens at its first request *)
    apply Nat.eqb_eq in HL.
    destruct (c_wait (s_ctl s) || (0 <? c_step (s_ctl s))) eqn:Hsw; cbn [fst].
    + destruct Hg as [Hm | [[_ [_ Hm]] | [_ Hc]]].
      * apply keeps_rights; [| rewrite <- Hleft; apply Hm; exact Hh].
        destruct (loserb sc (cchange sc (s_ctl s)) d) eqn:Hl; [exfalso | reflexivity].
        assert (Hd : d < sc_ndom sc).
        { apply (wf_rights sc (c_state (s_ctl s)) d p k Hwf (proj1 Hs)). apply Hm. exact Hh. }
        assert (Hin : In d (losers sc (cchange sc (s_ctl s))))
          by (apply in_losers; split; assumption).
        rewrite length_zero_iff_nil in HL. rewrite HL in Hin. contradiction.
      * apply Hm. exact Hh.
      * rewrite Hc in Hh. exact Hh.
    + apply orb_false_iff in Hsw as [Hw Hst]. apply Nat.ltb_ge in Hst.
      destruct Hg as [Hm | [[Ht _] | [[Hw' _] _]]]; [apply Hm; exact Hh | |].
      * unfold takenb in Ht. replace (c_step (s_ctl s)) with 0 in Ht by lia.
        cbn in Ht. discriminate.
      * congruence.
  - (* a change with withdrawals: it happens at its last withdrawal's take *)
    apply Nat.eqb_neq in HL.
    destruct (length (losers sc (cchange sc (s_ctl s))) <=? c_step (s_ctl s)) eqn:Hsw;
      cbn [fst].
    + apply Nat.leb_le in Hsw.
      destruct Hg as [Hm | [[_ [_ Hm]] | [_ Hc]]].
      * destruct (loserb sc (cchange sc (s_ctl s)) d) eqn:Hl.
        -- (* each withdrawal's record has been taken *)
           assert (Hd : d < sc_ndom sc).
           { apply (wf_rights sc (c_state (s_ctl s)) d p k Hwf (proj1 Hs)).
             apply Hm. exact Hh. }
           assert (Ht : takenb sc (s_ctl s) d = true).
           { apply takenb_spec. apply losers_in_firstn; assumption. }
           destruct Hs as [_ [_ [_ [_ Hi]]]].
           assert (Hi' := Hi d (taken_not_awaited sc s d Hn Ht)).
           assert (Hm' : same_map sc (h_cur (s_hart s d)) (target sc (s_ctl s)) d)
             by (unfold held in Hi'; rewrite Ht in Hi'; exact Hi').
           apply Hm'. exact Hh.
        -- apply keeps_rights; [exact Hl |]. rewrite <- Hleft. apply Hm. exact Hh.
      * apply Hm. exact Hh.
      * rewrite Hc in Hh. exact Hh.
    + apply Nat.leb_gt in Hsw. rewrite Hleft. unfold cchange in *.
      destruct Hg as [Hm | [[Ht [_ Hm]] | [[Hw Ha] Hc]]].
      * rewrite <- Hleft. apply Hm. exact Hh.
      * apply (only_loses sc (c_pos (s_ctl s)) d p k Hwf Hpos).
        -- apply takenb_spec in Ht. unfold csteps, cchange in Ht.
           apply (firstn_losers sc _ (c_step (s_ctl s))); [lia | exact Ht].
        -- apply Hm. exact Hh.
      * apply (only_loses sc (c_pos (s_ctl s)) d p k Hwf Hpos).
        -- rewrite <- Ha. unfold cawaited, csteps, cchange. apply nth_loser. exact Hsw.
        -- rewrite Hc in Hh. exact Hh.
Qed.

(* ------------------------------------------------------------------ *)
(* One step                                                            *)
(* ------------------------------------------------------------------ *)

(* Each step of the control hart, where it writes only the requests that
   4.5 asks for, leaves what abstract reads as it was and is not at a
   change's point, or is at a change's point and moves it by that change.
   Its word for the state reached changes only at the take of a change's
   last record. *)
Lemma ctl_abstract : forall sc va hs rq C rq' C',
  wf sc -> v_any_request va = false ->
  (c_wait C = true ->
     c_pos C < length (sc_changes sc) /\ c_step C < length (csteps sc C)) ->
  (c_pos C < length (sc_changes sc) -> c_state C = fst (cchange sc C)) ->
  (c_wait C = true -> rec_num (hs (cawaited sc C)) = c_num C ->
     h_rec (hs (cawaited sc C)) = right_rec sc C (cawaited sc C)) ->
  cstep sc va hs rq C rq' C' ->
  ((actl sc C' = actl sc C /\ ~ change_point sc C) \/
   (change_point sc C /\ astep sc (actl sc C) AChange (actl sc C'))) /\
  (c_state C' = c_state C \/ (c_wait C = true /\ S (c_step C) = length (csteps sc C))).
Proof.
  intros sc va hs rq C rq' C' Hwf Hva Hctl Hleft Hrec Hc.
  destruct Hc as [rq C Hf Hw Hp Hstp | rq C Hf Hw Hrc | rq C i v Hf Hw Hrc Hne
    | rq C d i n Hany].
  - (* a request *)
    split; [| left; reflexivity].
    unfold actl, switchedb. rewrite cchange_cset. cbn [c_pos c_step c_wait c_state cset].
    assert (Hlt : (c_pos C <? length (sc_changes sc)) = true) by (apply Nat.ltb_lt; exact Hp).
    rewrite Hlt. cbn [andb orb].
    destruct (length (losers sc (cchange sc C)) =? 0) eqn:HL.
    + rewrite Hw. cbn [orb]. destruct (c_step C) as [| j] eqn:Hj.
      * (* its first request: the change happens here *)
        right. split.
        -- unfold change_point. splits; [exact Hf | exact Hp |]. right.
           splits; [exact Hw | exact Hj | apply Nat.eqb_eq; exact HL].
        -- change (astep sc (c_state C, c_pos C) AChange (snd (cchange sc C), S (c_pos C))).
           rewrite (Hleft Hp). unfold cchange. apply as_change. exact Hp.
      * left. split; [reflexivity |].
        intros [_ [_ [[Hw' _] | [_ [Hs0 _]]]]]; congruence.
    + apply Nat.eqb_neq in HL. left. split.
      * destruct (length (losers sc (cchange sc C)) <=? c_step C); reflexivity.
      * intros [_ [_ [[Hw' _] | [_ [_ HL0]]]]]; [congruence | contradiction].
  - (* a take *)
    destruct (Hctl Hw) as [Hp Hstp].
    assert (Hlt : (c_pos C <? length (sc_changes sc)) = true) by (apply Nat.ltb_lt; exact Hp).
    assert (Hlen : length (csteps sc C) =
      length (losers sc (cchange sc C)) + length (gainers sc (cchange sc C)))
      by (unfold csteps, steps; apply length_app).
    destruct (Nat.eq_dec (S (c_step C)) (length (csteps sc C))) as [Hlast | Hnext].
    + (* the change's last record *)
      rewrite ctaken_last by exact Hlast. split; [| right; split; [exact Hw | exact Hlast]].
      assert (Hnew : actl sc (cset (S (c_pos C)) 0 false (c_num C) (snd (cchange sc C)) false)
        = (snd (cchange sc C), S (c_pos C))).
      { unfold actl. rewrite switchedb_start by reflexivity. reflexivity. }
      rewrite Hnew. unfold actl, switchedb. rewrite Hlt, Hw. cbn [andb orb].
      destruct (length (losers sc (cchange sc C)) =? 0) eqn:HL.
      * apply Nat.eqb_eq in HL. left. split; [reflexivity |].
        intros [_ [_ [[_ HSL] | [Hw' _]]]]; [lia | congruence].
      * apply Nat.eqb_neq in HL.
        destruct (length (losers sc (cchange sc C)) <=? c_step C) eqn:Hle.
        -- apply Nat.leb_le in Hle. left. split; [reflexivity |].
           intros [_ [_ [[_ HSL] | [Hw' _]]]]; [lia | congruence].
        -- (* its last withdrawal's record is its last record *)
           apply Nat.leb_gt in Hle. right. split.
           ++ unfold change_point. splits; [exact Hf | exact Hp |]. left.
              split; [exact Hw | lia].
           ++ change (astep sc (c_state C, c_pos C) AChange (snd (cchange sc C), S (c_pos C))).
              rewrite (Hleft Hp). unfold cchange. apply as_change. exact Hp.
    + (* a later step of the change *)
      rewrite ctaken_next by exact Hnext. split; [| left; reflexivity].
      unfold actl, switchedb. rewrite cchange_cset. cbn [c_pos c_step c_wait c_state cset].
      rewrite Hlt, Hw. cbn [andb orb].
      destruct (length (losers sc (cchange sc C)) =? 0) eqn:HL.
      * apply Nat.eqb_eq in HL. left. split; [reflexivity |].
        intros [_ [_ [[_ HSL] | [Hw' _]]]]; [lia | congruence].
      * apply Nat.eqb_neq in HL.
        destruct (Nat.eq_dec (S (c_step C)) (length (losers sc (cchange sc C))))
          as [HSL | HSL].
        -- (* the take of the last withdrawal's record *)
           right. split.
           ++ unfold change_point. splits; [exact Hf | exact Hp |]. left.
              split; [exact Hw | exact HSL].
           ++ replace (length (losers sc (cchange sc C)) <=? c_step C) with false
                by (symmetry; apply Nat.leb_gt; lia).
              replace (length (losers sc (cchange sc C)) <=? S (c_step C)) with true
                by (symmetry; apply Nat.leb_le; lia).
              change (astep sc (c_state C, c_pos C) AChange (snd (cchange sc C), S (c_pos C))).
              rewrite (Hleft Hp). unfold cchange. apply as_change. exact Hp.
        -- left. split.
           ++ replace (length (losers sc (cchange sc C)) <=? S (c_step C))
                with (length (losers sc (cchange sc C)) <=? c_step C).
              ** destruct (length (losers sc (cchange sc C)) <=? c_step C); reflexivity.
              ** destruct (length (losers sc (cchange sc C)) <=? c_step C) eqn:E1,
                   (length (losers sc (cchange sc C)) <=? S (c_step C)) eqn:E2;
                   try reflexivity.
                 --- apply Nat.leb_le in E1. apply Nat.leb_gt in E2. lia.
                 --- apply Nat.leb_gt in E1. apply Nat.leb_le in E2. lia.
           ++ intros [_ [_ [[_ HSL'] | [Hw' _]]]]; [contradiction | congruence].
  - (* a refused take: it cannot happen, since the record compared is the
       step's *)
    exfalso. apply Hne.
    assert (Hr : h_rec (hs (cawaited sc C)) = right_rec sc C (cawaited sc C)).
    { apply (Hrec Hw). unfold rec_num. rewrite Hrc. reflexivity. }
    rewrite Hrc in Hr. unfold right_rec, target in Hr. inversion Hr. reflexivity.
  - congruence.
Qed.

(* Every step, from a state that it reaches, where the control hart
   writes only the requests that 4.5 asks for. *)
Lemma step_abstract : forall sc va s l s',
  wf sc -> v_any_request va = false -> reachable sc va s -> step sc va s l s' ->
  ((abstract sc s' = abstract sc s /\ ~ (l = LCtl /\ change_point sc (s_ctl s))) \/
   (l = LCtl /\ change_point sc (s_ctl s) /\
    astep sc (abstract sc s) AChange (abstract sc s'))) /\
  (c_state (s_ctl s') = c_state (s_ctl s) \/
   (l = LCtl /\ c_wait (s_ctl s) = true /\
    S (c_step (s_ctl s)) = length (csteps sc (s_ctl s)))).
Proof.
  intros sc va s l s' Hwf Hva Hr Hst.
  destruct (inv_reachable sc va s Hwf Hva Hr) as [Hn Hs].
  destruct Hst as [s d h Hh | s d Hf | s d p k Hf Hgv | s d e Hg He | s rq C Hc | s Hf].
  1-4: split; left; [split; [reflexivity | intros [H _]; discriminate] | reflexivity].
  - (* the control hart's step *)
    assert (Hrec : c_wait (s_ctl s) = true ->
      rec_num (s_hart s (cawaited sc (s_ctl s))) = c_num (s_ctl s) ->
      h_rec (s_hart s (cawaited sc (s_ctl s))) =
        right_rec sc (s_ctl s) (cawaited sc (s_ctl s))).
    { intros Hw Hnum. destruct Hn as [_ [Ha _]].
      exact (await_rec _ _ _ _ _ (Ha _ (conj Hw eq_refl)) Hnum). }
    destruct (ctl_abstract sc va (s_hart s) (s_req s) (s_ctl s) rq C Hwf Hva (proj1 Hn)
      (state_left sc s Hwf Hs) Hrec Hc) as [[[Heq Hnot] | [Hcp Has]] Hst].
    + split; [left; split; [exact Heq | intros [_ H]; contradiction] |].
      destruct Hst as [Hst | Hst]; [left; exact Hst | right; split; [reflexivity | exact Hst]].
    + split; [right; splits; [reflexivity | exact Hcp | exact Has] |].
      destruct Hst as [Hst | Hst]; [left; exact Hst | right; split; [reflexivity | exact Hst]].
  - (* a failure of the control hart: none of its words but that changes *)
    split; left; [split; [reflexivity | intros [H _]; discriminate] | reflexivity].
Qed.

(* ------------------------------------------------------------------ *)
(* Runs                                                                *)
(* ------------------------------------------------------------------ *)

Lemma step_access_inv : forall sc va s d p k s',
  step sc va s (LAcc d p k) s' ->
  s' = s /\ h_phase (s_hart s d) = Guest /\
  exists e, In e (h_cache (s_hart s d)) /\ e_page e = p /\ e_kind e = k.
Proof.
  intros sc va s d p k s' H. inversion H; subst.
  split; [reflexivity |]. split; [assumption |]. eexists. split; [eassumption | auto].
Qed.

Lemma sim_run : forall sc s tr s',
  wf sc -> reachable sc honest s -> run sc honest s tr s' ->
  exists atr, arun sc (abstract sc s) atr (abstract sc s') /\ aaccesses atr = accesses tr.
Proof.
  intros sc s tr s' Hwf Hr Hrun. revert Hr.
  induction Hrun as [s | s l s1 tr s2 Hst Hrun IH]; intros Hr.
  - exists []. split; [constructor | reflexivity].
  - destruct (IH (reachable_step sc honest s l s1 Hr Hst)) as [atr [Ha Hacc]].
    destruct (proj1 (step_abstract sc honest s l s1 Hwf eq_refl Hr Hst))
      as [[Heq _] | [Hl [_ Has]]].
    + rewrite Heq in Ha. destruct l as [d | d | d p k | d p k | |];
        try (exists atr; split; [exact Ha | exact Hacc]).
      (* an access: the state that abstract reads gives it *)
      destruct (step_access_inv sc honest s d p k s1 Hst) as [-> [Hg [e [He [Hp Hk]]]]].
      assert (Hu : can_use sc s d p k) by (split; [exact Hg | left; exists e; auto]).
      exists (AAcc d p k :: atr). split; [| cbn; f_equal; exact Hacc].
      econstructor; [apply astep_access; exact (use_is_atomic sc s d p k Hwf Hr Hu) | exact Ha].
    + subst l. exists (AChange :: atr). split; [econstructor; [exact Has | exact Ha] |].
      exact Hacc.
Qed.
