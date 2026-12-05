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
