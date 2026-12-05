(* SPDX-License-Identifier: GPL-3.0-only *)
(*
 * Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
 *)

(*
 * Purpose: the claims about MappingModel.v's model of the mapping and
 * invalidation protocol (planning/mvp-m16-design.md, 4.14), each in the
 * words of 4.14 where 4.14 has words. Each theorem names the scenarios
 * and the variants of which it is stated: every scenario and both
 * variants, unless it names a well-formed scenario (wf) or the honest
 * model, or excludes a skipped fence or a forged request.
 * Bound: statements about the abstract model alone; nothing here is a
 * statement about the monitor's code or a compiled image.
 * Imports: the standard library and the Mapping modules before it.
 *)

From Stdlib Require Import Bool List PeanoNat Lia.
Require Import MappingModel MappingFacts MappingLocal MappingProtocol MappingSimulation
  MappingProgress.
Import ListNotations.

(* ------------------------------------------------------------------ *)
(* Target 2: the atomic model                                          *)
(* ------------------------------------------------------------------ *)

(* "Of the protocol's model: every run has the guests' successful
   accesses, in order, of a run of the atomic model." Every run of the
   honest model from boot, in every well-formed scenario: any
   interleaving of any length, with any fills and accesses, and any
   failures (a hart's, LFail, and the control hart's, LHalt). The atomic
   run starts at the state at boot before the first change, (0, 0), and
   ends at what abstract reads at the run's end. *)
Theorem atomic_accesses : forall sc tr s,
  wf sc -> run sc honest (init sc) tr s ->
  exists atr, arun sc (0, 0) atr (abstract sc s) /\ aaccesses atr = accesses tr.
Proof.
  intros sc tr s Hwf Hr. rewrite <- (abstract_init sc).
  apply (sim_run sc (init sc) tr s Hwf); [| exact Hr].
  split; [exact (proj1 (wf_states sc Hwf)) | exists []; constructor].
Qed.

(* "The atomic model's state is read from the protocol's by one fixed
   function, under which each change happens at one step: the taking of
   its last withdrawal's record, or its start where it withdraws nothing.
   The control hart's own word for the state reached changes later, at
   the change's last record." The function is abstract, which reads the
   control hart's words alone. Of every step from a state that a run
   reaches, in every well-formed scenario, whether or not a hart may skip
   its fence, where the control hart writes only the requests that 4.5
   asks for: the step leaves what abstract reads as it was, and is not
   the control hart's step at a change's point (change_point); or it is
   that step, and moves what abstract reads by one change of the atomic
   model. And the control hart's word for the state reached changes only
   at the take of a change's last record. *)
Theorem each_change_at_one_step : forall sc va s l s',
  wf sc -> v_any_request va = false -> reachable sc va s -> step sc va s l s' ->
  ((abstract sc s' = abstract sc s /\ ~ (l = LCtl /\ change_point sc (s_ctl s))) \/
   (l = LCtl /\ change_point sc (s_ctl s) /\
    astep sc (abstract sc s) AChange (abstract sc s'))) /\
  (c_state (s_ctl s') = c_state (s_ctl s) \/
   (l = LCtl /\ c_wait (s_ctl s) = true /\
    S (c_step (s_ctl s)) = length (csteps sc (s_ctl s)))).
Proof.
  exact step_abstract.
Qed.

(* ------------------------------------------------------------------ *)
(* Target 3: per-core state separation                                 *)
(* ------------------------------------------------------------------ *)

(* "A step of a VS-domain hart writes no word of the control hart's or
   of another hart's, and a step of the control hart writes no hart's
   word." Every scenario, both variants. *)
Theorem state_separation : forall sc va s l s',
  step sc va s l s' -> separated l s s'.
Proof.
  intros sc va s l s' H.
  destruct H as [s d h Hh | s d Hnf | s d p k Hnf Hg | s d e Hg Hin | s rq C Hc | s Hf];
    simpl; splits; auto; intros e' Hne; apply with_hart_other; exact Hne.
Qed.

(* ------------------------------------------------------------------ *)
(* Target 4: no lock; one request; the guests' steps; progress         *)
(* ------------------------------------------------------------------ *)

(* "At most one request is outstanding, and it is the awaited step's."
   Every scenario, whether or not a hart may skip its fence, where the
   control hart writes only the requests that 4.5 asks for. *)
Theorem one_request_outstanding : forall sc va s d,
  v_any_request va = false -> reachable sc va s -> outstanding s d ->
  c_wait (s_ctl s) = true /\ cawaited sc (s_ctl s) = d /\
  s_req s d = (snd (cchange sc (s_ctl s)), c_num (s_ctl s)).
Proof.
  intros sc va s d Hva Hr Ho.
  destruct (outstanding_awaited sc s d (ninv_reachable sc va s Hva Hr) Ho) as [[Hw Ha] Hq].
  splits; [exact Hw | exact Ha | exact Hq].
Qed.

(* "A guest's step changes its own hart's cache alone". Every scenario,
   both variants. *)
Theorem guest_step_own_cache : forall sc va s l s' d,
  guest_label l d -> step sc va s l s' -> only_cache_changed s s' d.
Proof.
  intros sc va s l s' d Hl Hs.
  destruct (guest_step_same_but_cache sc va s l s' d Hl Hs)
    as [Hc [Hr [Ho [Hg [Hp [Hv [Hu Hrec]]]]]]].
  unfold only_cache_changed. splits; auto. intros e. now rewrite Hr.
Qed.

(* "... and enables or disables no step of the protocol": no step but its
   own guest's, whose accesses a fill of its cache enables. Every
   scenario, both variants. *)
Theorem guest_step_enables_nothing : forall sc va s l s' d m,
  guest_label l d -> step sc va s l s' -> ~ guest_label m d ->
  (enabled sc va s m <-> enabled sc va s' m).
Proof.
  intros sc va s l s' d m Hl Hs Hm.
  pose proof (guest_step_same_but_cache sc va s l s' d Hl Hs) as Hsame.
  split; intros He.
  - eapply enabled_same_but_cache; eauto.
  - eapply enabled_same_but_cache; eauto. apply same_but_cache_at_sym. exact Hsame.
Qed.

(* "From any state in which a step is awaited and neither the control
   hart nor the changed hart has failed, there is a run of at most six
   steps, each the changed hart's own and none a guest's, after which the
   control hart can take its record, or that hart has failed": and it has
   failed only if its write of hgatp had already not taken, or its request
   names a state that the states page refuses (in a well-formed scenario,
   none). Every scenario, whether or not a hart may skip its fence, where
   the control hart writes only the requests that 4.5 asks for. *)
Theorem step_progress : forall sc va s,
  v_any_request va = false -> reachable sc va s ->
  c_wait (s_ctl s) = true -> c_failed (s_ctl s) = false ->
  h_phase (s_hart s (cawaited sc (s_ctl s))) <> Failed ->
  exists tr s', length tr <= 6 /\ Forall (fun l => l = LHart (cawaited sc (s_ctl s))) tr /\
    run sc va s tr s' /\
    (take_enabled sc s' \/
     (h_phase (s_hart s' (cawaited sc (s_ctl s))) = Failed /\
      (past_untaken_write (s_hart s (cawaited sc (s_ctl s))) \/
       slot sc (cawaited sc (s_ctl s)) (snd (cchange sc (s_ctl s))) = None))).
Proof.
  intros sc va s Hva Hr Hw Hf Hnf.
  destruct (progress_run sc va s Hva Hr Hw Hf Hnf) as [k [s' [Hk [Hrun Hend]]]].
  exists (repeat (LHart (cawaited sc (s_ctl s))) k), s'. splits.
  - rewrite repeat_length. exact Hk.
  - apply Forall_forall. intros l Hl. apply repeat_spec in Hl. exact Hl.
  - exact Hrun.
  - exact Hend.
Qed.

(* "After a write of hgatp that did not take, no step of that hart's lets
   the control hart take a record": nor does any other step, and the
   hart's record does not change. Every scenario, whether or not a hart
   may skip its fence, where the control hart writes only the requests
   that 4.5 asks for. *)
Theorem failed_write_no_record : forall sc va s d i n v tr s',
  v_any_request va = false -> reachable sc va s -> h_phase (s_hart s d) = Written i n v ->
  h_hgatp (s_hart s d) <> v -> run sc va s tr s' ->
  h_rec (s_hart s' d) = h_rec (s_hart s d) /\ ~ take_enabled sc s'.
Proof.
  intros sc va s d i n v tr s' Hva Hr Hp Hv Hrun.
  destruct (ninv_reachable sc va s Hva Hr) as [_ [Ha Hi]].
  destruct (awaited_dec sc (s_ctl s) d) as [[Hw Hd] | Had].
  - destruct (Ha d (conj Hw Hd)) as [_ Hm]. rewrite Hp in Hm.
    destruct Hm as [_ [_ [_ [_ Hn]]]].
    destruct (stuck_run sc va s tr s' d i n v Hva Hrun (conj (or_introl Hp) Hv) Hw Hd Hn)
      as [_ [Hrec [_ [Ha' Hn']]]].
    split; [exact Hrec |].
    intros [_ [_ He]]. rewrite Ha' in He. unfold rec_num in Hn.
    rewrite <- Hrec, He in Hn. simpl in Hn. lia.
  - exfalso. destruct (Hi d Had) as [[Hg | Hg] _]; congruence.
Qed.

(* ------------------------------------------------------------------ *)
(* Target 5: invalidation before reuse                                 *)
(* ------------------------------------------------------------------ *)

(* "A hart in its guest has only translations that its root in force
   gives." Every scenario, whatever requests are written, where no fence
   is skipped. *)
Theorem guest_translations_from_root : forall sc va s d e,
  v_skip_fence va = false -> reachable sc va s -> h_phase (s_hart s d) = Guest ->
  In e (h_cache (s_hart s d)) ->
  e_root e = h_hgatp (s_hart s d) /\
  gives sc (h_hgatp (s_hart s d)) d (e_page e) (e_kind e).
Proof.
  intros sc va s d e Hsk Hr Hg He.
  destruct (reachable_local sc va s Hr d) as [_ [Hgive [_ [Hroot _]]]].
  unfold cache_root in Hroot. specialize (Hroot Hsk). rewrite Hg in Hroot.
  rewrite <- (Hroot e He). split; [reflexivity | exact (Hgive e He)].
Qed.

(* "While a change is in progress, if any VS domain can use a right to a
   page that the state left does not give it, then no VS domain can use a
   right to that page that the change withdraws, and each such loser's
   record has been taken." A well-formed scenario, the honest model. *)
Theorem change_order : forall sc s d p k d' k',
  wf sc -> reachable sc honest s -> c_pos (s_ctl s) < length (sc_changes sc) ->
  can_use sc s d p k -> ~ has sc (fst (cchange sc (s_ctl s))) d p k ->
  withdraws sc (cchange sc (s_ctl s)) d' p k' ->
  ~ can_use sc s d' p k' /\ takenb sc (s_ctl s) d' = true.
Proof.
  intros sc s d p k d' k' Hwf Hr Hpos Hu Hnot [Hw1 Hw2].
  destruct (inv_reachable sc honest s Hwf eq_refl Hr) as [Hn Hs].
  destruct (wf_change sc (c_pos (s_ctl s)) Hwf Hpos) as [Hfst [_ [Hch _]]].
  assert (Hstate : fst (cchange sc (s_ctl s)) = c_state (s_ctl s)).
  { destruct Hs as [_ [H2 _]]. rewrite H2. exact Hch. }
  assert (Hd' : d' < sc_ndom sc) by exact (wf_rights sc _ d' p k' Hwf Hfst Hw1).
  assert (Hl' : loserb sc (cchange sc (s_ctl s)) d' = true)
    by (apply loserb_spec; exists p, k'; split; assumption).
  assert (Hh := use_has sc honest s d p k Hwf eq_refl Hr Hu).
  assert (Htaken : takenb sc (s_ctl s) d' = true).
  { destruct (guest_holds sc s d Hn Hs (proj1 Hu)) as [Hm | [[Ht [_ Hm]] | [[Hw Ha] Hc]]].
    - exfalso. apply Hnot. rewrite Hstate. apply Hm. exact Hh.
    - apply (losers_taken sc (s_ctl s) d d' Hwf Hpos); [| exact Hl' | exact Hd' | left; exact Ht].
      apply gainerb_spec. exists p, k. split; [apply Hm; exact Hh | exact Hnot].
    - apply (losers_taken sc (s_ctl s) d d' Hwf Hpos); [| exact Hl' | exact Hd' |].
      + apply gainerb_spec. exists p, k. split; [| exact Hnot].
        rewrite Hc in Hh. exact Hh.
      + right. split; [exact (proj2 (proj1 Hn Hw)) | exact Ha]. }
  split; [| exact Htaken].
  intros Hu'.
  assert (Hh' := use_has sc honest s d' p k' Hwf eq_refl Hr Hu').
  assert (Hna := taken_not_awaited sc s d' Hn Htaken).
  destruct Hs as [_ [_ [_ [_ Hi]]]].
  specialize (Hi d' Hna). unfold held in Hi. rewrite Htaken in Hi.
  apply Hw2. apply Hi. exact Hh'.
Qed.

(* "Whatever a VS domain can use, some declared state gives it: this
   holds for every scenario, after any failure, and whatever requests are
   written." Every scenario with a state at boot, both variants. *)
Theorem union_bound : forall sc va s d p k,
  reachable sc va s -> can_use sc s d p k ->
  exists i, i < nstates sc /\ has sc i d p k.
Proof.
  intros sc va s d p k Hr [Hg Hu].
  destruct (reachable_local sc va s Hr d) as [_ [Hgive [Hdecl [_ Hph]]]].
  unfold phase_root in Hph. rewrite Hg in Hph. destruct Hph as [Hd _].
  destruct Hu as [[e [He [Hp Hk]]] | Hu].
  - destruct (Hgive e He) as [[i [Hi [_ Hh]]] | Hn].
    + exists i. subst. auto.
    + exfalso. apply Hn.
      destruct (Hdecl e He) as [Hx | Hx]; [exact Hx | rewrite Hx; exact Hd].
  - destruct Hu as [[i [Hi [_ Hh]]] | Hn]; [exists i; auto | contradiction].
Qed.

(* ------------------------------------------------------------------ *)
(* From Model 0.2's switch, restated for every hart and every change   *)
(* ------------------------------------------------------------------ *)

(* switch_freshness, its last part: after its step's fence and readback
   a hart holds no translation of any root but the step's value. Every
   scenario, where no fence is skipped. *)
Theorem switch_freshness_each_hart : forall sc va s d i n v e,
  v_skip_fence va = false -> reachable sc va s ->
  after_step (h_phase (s_hart s d)) i n v ->
  h_hgatp (s_hart s d) = v /\ (In e (h_cache (s_hart s d)) -> e_root e = v).
Proof.
  intros sc va s d i n v e Hsk Hr Ha.
  destruct (reachable_local sc va s Hr d) as [_ [_ [_ [Hroot Hph]]]].
  unfold cache_root in Hroot. specialize (Hroot Hsk). unfold phase_root in Hph.
  destruct Ha as [Ha | Ha]; rewrite Ha in Hroot, Hph.
  - split; [exact Hph | intros He; rewrite (Hroot e He); exact Hph].
  - destruct Hph as [Hv _].
    split; [exact Hv | intros He; rewrite (Hroot e He); exact Hv].
Qed.

(* switch_freshness, its first parts: the write of hgatp keeps the cache,
   and the fence empties it. Every scenario, where no fence is
   skipped. *)
Theorem write_keeps_fence_empties : forall sc va d rq h h' i n v,
  v_skip_fence va = false -> hstep sc va d rq h h' ->
  (h_phase h = Checked i n v -> h_cache h' = h_cache h) /\
  (h_phase h = Written i n v -> h_cache h' = []).
Proof.
  intros sc va d rq h h' i n v Hsk Hh.
  destruct Hh as [h i' n' v' Hp Hrq Hsv Hsl | h i' n' Hp Hrq Hne Hbad
    | h i' n' v' w Hp | h i' n' v' Hp | h i' n' v' Hsk' Hp | h i' n' v' Hp Hv
    | h i' n' v' Hp Hv | h i' n' v' Hp | h i' n' v' Hp];
    split; intros Hq; rewrite Hp in Hq; try discriminate; try reflexivity.
  congruence.
Qed.

(* pre_fence_target_entry_denied, as "a hart runs no step of its guest
   between its read of a request and its record": a guest's access needs
   its hart in its guest. Every scenario, both variants. *)
Theorem no_guest_step_during_a_step : forall sc va s d p k s',
  step sc va s (LAcc d p k) s' -> h_phase (s_hart s d) = Guest.
Proof.
  intros sc va s d p k s' H. inversion H; subst. assumption.
Qed.

(* ------------------------------------------------------------------ *)
(* What the proofs do not give: the checks never fail                  *)
(* ------------------------------------------------------------------ *)

(* "Under the premises, a hart's check of its request ... never
   fail[s]": of a hart's protocol steps, only the readback after a write
   of hgatp that did not take fails it. A well-formed scenario, whether or
   not a hart may skip its fence, where the control hart writes only the
   requests that 4.5 asks for. *)
Theorem hart_check_never_fails : forall sc va s d s',
  wf sc -> v_any_request va = false -> reachable sc va s -> step sc va s (LHart d) s' ->
  h_phase (s_hart s' d) = Failed -> untaken_write (s_hart s d).
Proof.
  intros sc va s d s' Hwf Hva Hr Hst Hf.
  destruct (ninv_reachable sc va s Hva Hr) as [Hctl [Ha Hi]].
  destruct (step_hart_inv sc va s d s' Hst) as [h [Hh ->]].
  rewrite with_hart_same in Hf.
  destruct (awaited_dec sc (s_ctl s) d) as [Had | Had].
  - apply (await_hstep_fails sc va (s_ctl s) d (s_req s d) (s_hart s d) h Hwf);
      [exact (proj1 (Hctl (proj1 Had))) | apply Ha; exact Had | exact Hh | exact Hf].
  - exfalso. eapply idle_no_hstep; [apply Hi; exact Had | exact Hh].
Qed.

(* "... and the control hart's comparison at a take never fail[s]": no
   protocol step of the control hart fails it. Every scenario, whether or
   not a hart may skip its fence, where the control hart writes only the
   requests that 4.5 asks for. *)
Theorem take_comparison_never_fails : forall sc va s s',
  v_any_request va = false -> reachable sc va s -> step sc va s LCtl s' ->
  c_failed (s_ctl s') = c_failed (s_ctl s).
Proof.
  intros sc va s s' Hva Hr Hst.
  destruct (step_ctl_inv sc va s s' Hst) as [_ Hc].
  destruct (ninv_reachable sc va s Hva Hr) as [_ [Ha _]].
  destruct s as [hs rq0 C0]. destruct s' as [hs' rq C].
  cbn [s_ctl s_req s_hart] in *.
  destruct Hc as [rq0 C0 Hf Hw Hp Hs | rq0 C0 Hf Hw Hrec | rq0 C0 i v Hf Hw Hrec Hne
    | rq0 C0 e i n Hv].
  - simpl. congruence.
  - unfold ctaken. destruct (S (c_step C0) =? length (csteps sc C0)); simpl; congruence.
  - exfalso. apply Hne.
    assert (Hr' := await_rec sc C0 (cawaited sc C0) _ _ (Ha (cawaited sc C0) (conj Hw eq_refl))).
    unfold rec_num, right_rec in Hr'. rewrite Hrec in Hr'.
    specialize (Hr' eq_refl). inversion Hr'. reflexivity.
  - congruence.
Qed.

(* ------------------------------------------------------------------ *)
(* The monitor's own copies (4.7)                                      *)
(* ------------------------------------------------------------------ *)

(* A hart in its guest: the resume tail's hgatp value (the root of the
   state that its private word names) is its root in force, and the
   denial decision's leaves (that state's rights) are exactly what its
   root in force gives. A well-formed scenario, both variants. *)
Theorem copies_follow_the_root : forall sc va s d p k,
  wf sc -> reachable sc va s -> h_phase (s_hart s d) = Guest ->
  h_hgatp (s_hart s d) = sc_root sc (h_cur (s_hart s d)) d /\
  (gives sc (h_hgatp (s_hart s d)) d p k <-> has sc (h_cur (s_hart s d)) d p k).
Proof.
  intros sc va s d p k Hwf Hr Hg.
  destruct (reachable_local sc va s Hr d) as [_ [_ [_ [_ Hph]]]].
  unfold phase_root in Hph. rewrite Hg in Hph. destruct Hph as [_ [Hc Hi]].
  split; [exact Hc |]. rewrite Hc. apply gives_root; assumption.
Qed.

(* ------------------------------------------------------------------ *)
(* Between changes, and every change complete                          *)
(* ------------------------------------------------------------------ *)

(* "Two states that give a VS domain the same mappings give it one root
   (4.2). Without the second, a hart's root at the end of a change need
   not be the reached state's (fact F-31)": with it, between changes
   every hart in its guest has the reached state's root. A well-formed
   scenario, whether or not a hart may skip its fence, where the control
   hart writes only the requests that 4.5 asks for. *)
Theorem roots_between_changes : forall sc va s d,
  wf sc -> v_any_request va = false -> reachable sc va s ->
  c_wait (s_ctl s) = false -> c_step (s_ctl s) = 0 -> d < sc_ndom sc ->
  h_phase (s_hart s d) = Guest -> h_hgatp (s_hart s d) = sc_root sc (c_state (s_ctl s)) d.
Proof.
  intros sc va s d Hwf Hva Hr Hw Hs Hd Hg.
  destruct (inv_reachable sc va s Hwf Hva Hr) as [_ [H1 [_ [_ [_ Hi]]]]].
  destruct (reachable_local sc va s Hr d) as [_ [_ [_ [_ Hph]]]].
  unfold phase_root in Hph. rewrite Hg in Hph. destruct Hph as [_ [Hc Hcur]].
  rewrite Hc. apply wf_roots; [exact Hwf | exact Hcur | exact H1 | exact Hd |].
  assert (Hna : ~ awaited sc (s_ctl s) d) by (intros [H _]; congruence).
  specialize (Hi d Hna). unfold held, takenb in Hi. rewrite Hs in Hi. exact Hi.
Qed.

(* That no claim holds vacuously: in every well-formed scenario a run of
   the honest model takes every change in turn, with no failure, to the
   state that the last change reaches, every hart in its guest with that
   state's root. *)
Theorem changes_complete : forall sc, wf sc ->
  exists tr s, run sc honest (init sc) tr s /\
    c_pos (s_ctl s) = length (sc_changes sc) /\ c_failed (s_ctl s) = false /\
    c_state (s_ctl s) = after_changes sc (length (sc_changes sc)) /\
    (forall d, h_phase (s_hart s d) = Guest) /\
    (forall d, d < sc_ndom sc -> h_hgatp (s_hart s d) = sc_root sc (c_state (s_ctl s)) d).
Proof.
  intros sc Hwf.
  destruct (all_changes_run sc (length (sc_changes sc)) Hwf (le_n _)) as [s [Hr Hset]].
  destruct Hset as [Hp [Hj [Hw [Hf Hg]]]].
  destruct (inv_reachable sc honest s Hwf eq_refl Hr) as [_ [_ [Hst _]]].
  pose proof Hr as [_ [tr Hrun]].
  exists tr, s. splits; [exact Hrun | exact Hp | exact Hf | rewrite Hst, Hp; reflexivity
    | exact Hg |].
  intros d Hd. apply (roots_between_changes sc honest s d Hwf eq_refl Hr Hw Hj Hd (Hg d)).
Qed.
