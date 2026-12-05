(* SPDX-License-Identifier: GPL-3.0-only *)
(*
 * Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
 *)

(*
 * Purpose: what each VS-domain hart keeps true by itself, in every
 * scenario and in both variants, whatever requests are written: the
 * hart-local invariant and its preservation by every step of
 * MappingModel.v; and the facts that the guests' steps change their own
 * hart's cache alone and enable or disable no other step.
 * Imports: the standard library, MappingModel, and MappingFacts.
 *)

From Stdlib Require Import Bool List PeanoNat Lia.
Require Import MappingModel MappingFacts.
Import ListNotations.

(* A hart in a step holds the value that the states page gave it. *)
Definition in_step_slot (sc : scenario) (d : nat) (ph : phase) : Prop :=
  match ph with
  | Checked i _ v | Written i _ v | Fenced i _ v | Backed i _ v | Noted i _ v =>
      slot sc d i = Some v
  | Guest | Failed => True
  end.

(* What each phase says of the root in force and of the private words. *)
Definition phase_root (sc : scenario) (d : nat) (h : hart) : Prop :=
  match h_phase h with
  | Guest | Checked _ _ _ =>
      declared sc d (h_hgatp h) /\ h_hgatp h = sc_root sc (h_cur h) d /\
      h_cur h < nstates sc
  | Backed _ _ v => h_hgatp h = v
  | Noted i _ v => h_hgatp h = v /\ h_cur h = i
  | Written _ _ _ | Fenced _ _ _ | Failed => True
  end.

(* Every cached translation is of the root in force, outside a write's
   window and a failure, where no fence is skipped. *)
Definition cache_root (va : variant) (h : hart) : Prop :=
  v_skip_fence va = false ->
  match h_phase h with
  | Written _ _ _ | Failed => True
  | _ => forall e, In e (h_cache h) -> e_root e = h_hgatp h
  end.

Definition hart_inv (sc : scenario) (va : variant) (d : nat) (h : hart) : Prop :=
  in_step_slot sc d (h_phase h) /\
  (forall e, In e (h_cache h) -> gives sc (e_root e) d (e_page e) (e_kind e)) /\
  (forall e, In e (h_cache h) -> declared sc d (e_root e) \/ e_root e = h_hgatp h) /\
  cache_root va h /\
  phase_root sc d h.

Definition local_inv (sc : scenario) (va : variant) (s : sys) : Prop :=
  forall d, hart_inv sc va d (s_hart s d).

Lemma local_inv_init : forall sc va, 0 < nstates sc -> local_inv sc va (init sc).
Proof.
  intros sc va Hn d. unfold hart_inv, cache_root, phase_root. simpl.
  splits.
  - exact I.
  - intros e [].
  - intros e [].
  - intros _ e [].
  - exists 0. split; [exact Hn | reflexivity].
  - reflexivity.
  - exact Hn.
Qed.

Lemma hart_inv_hstep : forall sc va d rq h h',
  hstep sc va d rq h h' -> hart_inv sc va d h -> hart_inv sc va d h'.
Proof.
  intros sc va d rq h h' Hh [Hslot [Hgive [Hdecl [Hroot Hph]]]].
  unfold hart_inv, cache_root, phase_root in *.
  destruct Hh as [h i n v Hp Hrq Hsv Hsl | h i n Hp Hrq Hne Hbad
    | h i n v w Hp | h i n v Hp | h i n v Hsk Hp | h i n v Hp Hv
    | h i n v Hp Hv | h i n v Hp | h i n v Hp];
    unfold hphase, hset in *; simpl in *; rewrite Hp in *; simpl in *.
  - (* read *) splits; auto; tauto.
  - (* read refused *) splits; auto; tauto.
  - (* write: the old root was declared *)
    destruct Hph as [Hd _]. splits; auto.
    intros e He. destruct (Hdecl e He) as [Hx | Hx]; left; [exact Hx | rewrite Hx; exact Hd].
  - (* fence *) splits; auto; intros; simpl in *; contradiction.
  - (* fence skipped *) splits; auto. intros Hsk'. congruence.
  - (* readback *) splits; auto.
  - (* readback refused *) splits; auto; tauto.
  - (* note *) splits; auto.
  - (* record *)
    apply slot_some in Hslot as [Hi [_ Hv']]. destruct Hph as [Hg Hc]. splits; auto.
    + exists i. split; [exact Hi | congruence].
    + congruence.
    + rewrite Hc. exact Hi.
Qed.

Lemma hart_inv_fail : forall sc va d h,
  hart_inv sc va d h -> hart_inv sc va d (hphase h Failed).
Proof.
  intros sc va d h [Hslot [Hgive [Hdecl [Hroot Hph]]]].
  unfold hart_inv, cache_root, phase_root, hphase, hset in *. simpl.
  splits; auto.
Qed.

Lemma hart_inv_fill : forall sc va d h p k,
  h_phase h <> Failed -> gives sc (h_hgatp h) d p k ->
  hart_inv sc va d h -> hart_inv sc va d (filled h p k).
Proof.
  intros sc va d h p k Hnf Hg [Hslot [Hgive [Hdecl [Hroot Hph]]]].
  unfold hart_inv, cache_root, phase_root, filled, hset in *. simpl.
  splits; auto.
  - intros e [<- | He]; simpl; auto.
  - intros e [<- | He]; simpl; auto.
  - intros Hsk. specialize (Hroot Hsk).
    destruct (h_phase h); auto; intros e [<- | He]; simpl; auto.
Qed.

Lemma local_inv_step : forall sc va s l s',
  local_inv sc va s -> step sc va s l s' -> local_inv sc va s'.
Proof.
  intros sc va s l s' Hinv Hst.
  destruct Hst as [s d h Hh | s d Hnf | s d p k Hnf Hg | s d e Hg Hin | s rq C Hc | s Hf];
    intros e'.
  - destruct (Nat.eq_dec e' d) as [-> | Hne].
    + rewrite with_hart_same. eapply hart_inv_hstep; eauto.
    + rewrite (with_hart_other s d e' h Hne). apply Hinv.
  - destruct (Nat.eq_dec e' d) as [-> | Hne].
    + rewrite with_hart_same. apply hart_inv_fail. apply Hinv.
    + rewrite with_hart_other by exact Hne. apply Hinv.
  - destruct (Nat.eq_dec e' d) as [-> | Hne].
    + rewrite with_hart_same. apply hart_inv_fill; auto.
    + rewrite with_hart_other by exact Hne. apply Hinv.
  - apply Hinv.
  - apply Hinv.
  - apply Hinv.
Qed.

Lemma local_inv_run : forall sc va s tr s',
  run sc va s tr s' -> local_inv sc va s -> local_inv sc va s'.
Proof.
  intros sc va s tr s' Hr. induction Hr as [s | s l s1 tr s2 Hs Hr IH]; auto.
  intros Hi. apply IH. eapply local_inv_step; eauto.
Qed.

Lemma reachable_local : forall sc va s, reachable sc va s -> local_inv sc va s.
Proof.
  intros sc va s [Hn [tr Hr]]. eapply local_inv_run; eauto.
  apply local_inv_init. exact Hn.
Qed.

(* ------------------------------------------------------------------ *)
(* The guests' steps                                                   *)
(* ------------------------------------------------------------------ *)

(* Two harts that differ in their caches alone. *)
Definition same_but_cache (h1 h2 : hart) : Prop :=
  h_hgatp h2 = h_hgatp h1 /\ h_phase h2 = h_phase h1 /\ h_served h2 = h_served h1 /\
  h_cur h2 = h_cur h1 /\ h_rec h2 = h_rec h1.

(* Two systems that differ in VS domain d's cache alone. *)
Definition same_but_cache_at (s1 s2 : sys) (d : nat) : Prop :=
  s_ctl s2 = s_ctl s1 /\ s_req s2 = s_req s1 /\
  (forall e, e <> d -> s_hart s2 e = s_hart s1 e) /\
  same_but_cache (s_hart s1 d) (s_hart s2 d).

Lemma same_but_cache_sym : forall h1 h2, same_but_cache h1 h2 -> same_but_cache h2 h1.
Proof.
  unfold same_but_cache. intros h1 h2 H. splits; symmetry; apply H.
Qed.

Lemma same_but_cache_at_sym : forall s1 s2 d,
  same_but_cache_at s1 s2 d -> same_but_cache_at s2 s1 d.
Proof.
  unfold same_but_cache_at. intros s1 s2 d [Hc [Hr [Ho Hd]]].
  splits; auto.
  - intros e He. symmetry. auto.
  - apply same_but_cache_sym. exact Hd.
Qed.

(* A hart's protocol steps read no translation: a hart that differs only
   in its cache has the same steps. *)
Lemma hstep_cache_free : forall sc va d rq h1 h1' h2,
  hstep sc va d rq h1 h1' -> same_but_cache h1 h2 -> exists h2', hstep sc va d rq h2 h2'.
Proof.
  intros sc va d rq h1 h1' h2 Hh [Hg [Hp [Hs [Hc Hr]]]].
  destruct Hh as [h i n v Hph Hrq Hsv Hsl | h i n Hph Hrq Hne Hbad
    | h i n v w Hph | h i n v Hph | h i n v Hsk Hph | h i n v Hph Hv
    | h i n v Hph Hv | h i n v Hph | h i n v Hph].
  - eexists. apply hs_read with (i := i) (n := n) (v := v); congruence.
  - eexists. apply hs_read_refused with (i := i) (n := n); try congruence.
  - eexists. apply hs_write with (i := i) (n := n) (v := v) (w := w). congruence.
  - eexists. apply hs_fence with (i := i) (n := n) (v := v). congruence.
  - eexists. apply hs_fence_skipped with (i := i) (n := n) (v := v); congruence.
  - eexists. apply hs_readback with (i := i) (n := n) (v := v); congruence.
  - eexists. apply hs_readback_refused with (i := i) (n := n) (v := v); congruence.
  - eexists. apply hs_note with (i := i) (n := n) (v := v). congruence.
  - eexists. apply hs_record with (i := i) (n := n) (v := v). congruence.
Qed.

(* The control hart reads a hart's record alone. *)
Lemma cstep_records_only : forall sc va hs1 hs2 rq C rq' C',
  cstep sc va hs1 rq C rq' C' -> (forall e, h_rec (hs2 e) = h_rec (hs1 e)) ->
  cstep sc va hs2 rq C rq' C'.
Proof.
  intros sc va hs1 hs2 rq C rq' C' Hc Hrec.
  destruct Hc as [rq C Hf Hw Hp Hs | rq C Hf Hw Hr | rq C i v Hf Hw Hr Hne
    | rq C d i n Hv].
  - apply cs_ask; assumption.
  - apply cs_take; [exact Hf | exact Hw | rewrite Hrec; exact Hr].
  - apply cs_take_refused with (i := i) (v := v);
      [exact Hf | exact Hw | rewrite Hrec; exact Hr | exact Hne].
  - apply cs_forge. exact Hv.
Qed.

Lemma enabled_same_but_cache : forall sc va s1 s2 d m,
  same_but_cache_at s1 s2 d -> ~ guest_label m d ->
  enabled sc va s1 m -> enabled sc va s2 m.
Proof.
  intros sc va s1 s2 d m [Hc [Hr [Ho Hd]]] Hm [t Ht].
  assert (Hrec : forall e, h_rec (s_hart s2 e) = h_rec (s_hart s1 e)).
  { intros e. destruct (Nat.eq_dec e d) as [-> | Hne].
    - apply Hd.
    - now rewrite (Ho e Hne). }
  destruct Ht as [s e h Hh | s e Hnf | s e p k Hnf Hg | s e en Hg Hin | s rq C Hcs | s Hf].
  - destruct (Nat.eq_dec e d) as [-> | Hne].
    + destruct (hstep_cache_free sc va d (s_req s d) (s_hart s d) h (s_hart s2 d) Hh Hd)
        as [h2 Hh2].
      exists (with_hart s2 d h2). apply st_hart. rewrite Hr. exact Hh2.
    + exists (with_hart s2 e h). apply st_hart. rewrite Hr, (Ho e Hne). exact Hh.
  - exists (with_hart s2 e (hphase (s_hart s2 e) Failed)). apply st_fail.
    destruct (Nat.eq_dec e d) as [-> | Hne].
    + destruct Hd as [_ [Hp _]]. congruence.
    + rewrite (Ho e Hne). exact Hnf.
  - destruct (Nat.eq_dec e d) as [-> | Hne].
    + exfalso. apply Hm. left. exists p, k. reflexivity.
    + exists (with_hart s2 e (filled (s_hart s2 e) p k)). apply st_fill;
        rewrite (Ho e Hne); assumption.
  - destruct (Nat.eq_dec e d) as [-> | Hne].
    + exfalso. apply Hm. right. exists (e_page en), (e_kind en). reflexivity.
    + exists s2. apply st_access; rewrite (Ho e Hne); assumption.
  - exists {| s_hart := s_hart s2; s_req := rq; s_ctl := C |}. apply st_ctl.
    rewrite Hr, Hc. eapply cstep_records_only; [exact Hcs | exact Hrec].
  - exists {| s_hart := s_hart s2; s_req := s_req s2; s_ctl := cfail (s_ctl s2) |}.
    apply st_halt. rewrite Hc. exact Hf.
Qed.

Lemma guest_step_same_but_cache : forall sc va s l s' d,
  guest_label l d -> step sc va s l s' -> same_but_cache_at s s' d.
Proof.
  intros sc va s l s' d [[p [k ->]] | [p [k ->]]] Hs.
  - inversion Hs; subst.
    unfold same_but_cache_at, with_hart, same_but_cache, filled, hset. simpl.
    rewrite upd_eq. simpl. splits; auto.
    intros e He. now apply upd_ne.
  - inversion Hs; subst.
    unfold same_but_cache_at, same_but_cache. splits; auto.
Qed.
