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
 * model, or excludes a skipped fence.
 * Bound: statements about the abstract model alone; nothing here is a
 * statement about the monitor's code or a compiled image.
 * Imports: the standard library and the Mapping modules before it.
 *)

From Stdlib Require Import Bool List PeanoNat Lia.
Require Import MappingModel MappingFacts MappingLocal.
Import ListNotations.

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
(* Target 4: no lock; the guests' steps                                *)
(* ------------------------------------------------------------------ *)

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
