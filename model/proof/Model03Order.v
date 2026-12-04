(* SPDX-License-Identifier: GPL-3.0-only *)
(*
 * Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
 *)

(*
 * Purpose: Architecture Model 0.3's independence of the records' order and
 * of the vocabulary (MVP M17; planning/architecture-model-0.3.md, 4.4, the
 * rows "Independence of the records' order", and its narrowing 3: Model
 * 0.2's source independence, stated of inputs that differ in their
 * records' order, or in their vocabulary alone). Two inputs whose record
 * lists are permutations of one another, with the same fields otherwise,
 * are validated alike: if one is accepted, the other is accepted with the
 * same sealed state, and so the same identity and the same derivation; if
 * one is refused, no other order is accepted. The channels' records are
 * among them: the validator sorts the channels by identifier, the first
 * difference from the monitor's validator by design. The vocabulary (A or
 * B) is read by no rule but its own check, so a proposal seals alike in
 * either. Every statement is about the abstract model, for every input,
 * whatever the bounds, with no case analysis over a scenario's objects.
 *)

From Stdlib Require Import Bool List NArith Lia.
From Stdlib Require Import Sorting.Permutation Sorting.Sorted.
Require Import Model03List Model03Repr Model03Validate Model03Sound.
Require Import Model03Derive.
Import ListNotations.
Local Open Scope N_scope.

(** * Inputs that differ in their records' order *)

Definition inventory_perm (i i' : inventory) : Prop :=
  inv_version i = inv_version i' /\ inv_arch i = inv_arch i' /\
  inv_profile i = inv_profile i' /\ inv_hart_id i = inv_hart_id i' /\
  inv_hart_count i = inv_hart_count i' /\
  Permutation (inv_resources i) (inv_resources i').

Definition proposal_perm (p p' : proposal) : Prop :=
  pr_id p = pr_id p' /\ pr_vocabulary p = pr_vocabulary p' /\
  Permutation (pr_domains p) (pr_domains p') /\
  Permutation (pr_resources p) (pr_resources p') /\
  Permutation (pr_authorities p) (pr_authorities p') /\
  Permutation (pr_channels p) (pr_channels p') /\
  pr_published_roots p = pr_published_roots p' /\
  pr_published_mappings p = pr_published_mappings p' /\
  pr_published_active p = pr_published_active p'.

Lemma forallb_map_local :
  forall (A B : Type) (f : B -> bool) (g : A -> B) (l : list A),
    forallb f (map g l) = forallb (fun x => f (g x)) l.
Proof.
  intros A B f g l; induction l as [|x r IH]; simpl; [reflexivity|].
  rewrite IH; reflexivity.
Qed.

Lemma pairwiseb_map :
  forall (A B : Type) (f : B -> B -> bool) (g : A -> B) (l : list A),
    pairwiseb f (map g l) = pairwiseb (fun x y => f (g x) (g y)) l.
Proof.
  intros A B f g l; induction l as [|x r IH]; simpl; [reflexivity|].
  rewrite IH, forallb_map_local; reflexivity.
Qed.

(** An accepted input's sorted record lists are strictly sorted: by the
    input's rules 4, 10, and 15, and by the sealed state's rules 30 (the
    channels' identifiers) and 31 (the authorities' keys). *)
Lemma accepted_strict :
  forall b i p s, validate b i p = Accepted s ->
    StronglySorted (fun x y => res_ltb x y = true)
      (isort res_ltb (inv_resources i)) /\
    StronglySorted (fun x y => rq_ltb x y = true)
      (isort rq_ltb (pr_resources p)) /\
    StronglySorted (fun x y => dr_ltb x y = true)
      (isort dr_ltb (pr_domains p)) /\
    StronglySorted (fun x y => ar_ltb x y = true)
      (isort ar_ltb (pr_authorities p)) /\
    StronglySorted (fun x y => cr_ltb x y = true)
      (isort cr_ltb (pr_channels p)).
Proof.
  intros b i p s H.
  pose proof (validate_accepted_sealed_ok b i p s H) as Hok.
  apply validate_accepted_raw in H as [Hraw Hs].
  assert (H4 : rule_04_resource_ids (sort_inventory i) = []) by raw_rule Hraw.
  assert (H10 : rule_10_request_ids (sort_proposal p) = []) by raw_rule Hraw.
  assert (H15 : rule_15_domain_ids_order (sort_proposal p) = [])
    by raw_rule Hraw.
  assert (H30 : rule_30_channel_frames s = []) by sealed_rule Hok.
  assert (H31 : rule_31_authority_order s = []) by sealed_rule Hok.
  unfold rule_04_resource_ids in H4; apply check_nil in H4.
  unfold rule_10_request_ids in H10; apply check_nil in H10.
  unfold rule_15_domain_ids_order in H15; apply check_nil in H15.
  unfold rule_30_channel_frames in H30; apply check_nil in H30.
  unfold rule_31_authority_order in H31; apply check_nil in H31.
  apply andb_true_iff in H30 as [H30 _]; apply andb_true_iff in H30 as [_ H30].
  rewrite Hs in H30, H31; cbn [seal_of seal_with s_channels s_authorities]
    in H30, H31.
  rewrite pairwiseb_map in H30, H31.
  repeat split; apply pairwiseb_strongly_sorted; assumption.
Qed.

Lemma sort_inventory_perm :
  forall b i i' p s, validate b i p = Accepted s -> inventory_perm i i' ->
    sort_inventory i' = sort_inventory i.
Proof.
  intros b i i' p s H [Hv [Ha [Hp [Hh [Hc Hr]]]]].
  destruct (accepted_strict b i p s H) as [Hs _].
  unfold sort_inventory; rewrite Hv, Ha, Hp, Hh, Hc.
  f_equal; apply (isort_unique _ res_ltb); try assumption.
  - apply key_ltb_asym.
  - apply key_ltb_ntrans.
Qed.

Lemma sort_proposal_perm :
  forall b i p p' s, validate b i p = Accepted s -> proposal_perm p p' ->
    sort_proposal p' = sort_proposal p.
Proof.
  intros b i p p' s H [Hid [Hvo [Hd [Hr [Ha [Hc [H1 [H2 H3]]]]]]]].
  destruct (accepted_strict b i p s H) as [_ [Srq [Sdr [Sar Scr]]]].
  unfold sort_proposal; rewrite Hid, Hvo, H1, H2, H3.
  f_equal.
  - apply (isort_unique _ dr_ltb); try assumption;
      [apply key_ltb_asym | apply key_ltb_ntrans].
  - apply (isort_unique _ rq_ltb); try assumption;
      [apply key_ltb_asym | apply key_ltb_ntrans].
  - apply (isort_unique _ ar_ltb); try assumption;
      [apply triple_ltb_asym | apply triple_ltb_ntrans].
  - apply (isort_unique _ cr_ltb); try assumption;
      [apply key_ltb_asym | apply key_ltb_ntrans].
Qed.

(** Every order of an accepted input's records is accepted, with the same
    sealed state (Model 0.2's proposal_source_independence; narrowed:
    the inputs differ in their records' order). *)
Theorem validate_order_independent :
  forall b i i' p p' s, inventory_perm i i' -> proposal_perm p p' ->
    validate b i p = Accepted s -> validate b i' p' = Accepted s.
Proof.
  intros b i i' p p' s Hi Hp H.
  assert (E : validate b i' p' = validate b i p).
  { rewrite !validate_identity_once.
    rewrite (sort_inventory_perm b i i' p s H Hi),
      (sort_proposal_perm b i p p' s H Hp).
    reflexivity. }
  rewrite E; exact H.
Qed.

(** So the two get the same sealed state, the same identity, and the same
    derivation (source_independent_enforcement_behavior's counterpart: the
    access check is a function of the sealed state and the derivation). *)
Corollary order_independent_identity_derivation :
  forall b i i' p p' s s', inventory_perm i i' -> proposal_perm p p' ->
    validate b i p = Accepted s -> validate b i' p' = Accepted s' ->
    s' = s /\ s_identity s' = s_identity s /\ derive b s' = derive b s.
Proof.
  intros b i i' p p' s s' Hi Hp H H'.
  rewrite (validate_order_independent b i i' p p' s Hi Hp H) in H'.
  injection H' as H'; subst s'; auto.
Qed.

(** A refused input has no accepted order. Only the verdict is stated: a
    refused input's sorted lists may hold duplicate keys, whose order the
    sort keeps, so its findings may follow its records' order. *)
Corollary order_independent_refusal :
  forall b i i' p p' fs, inventory_perm i i' -> proposal_perm p p' ->
    validate b i p = Refused fs -> forall s, validate b i' p' <> Accepted s.
Proof.
  intros b i i' p p' fs Hi Hp H s H'.
  assert (Hi' : inventory_perm i' i).
  { destruct Hi as [A [B [C [D [E F]]]]];
      repeat split; auto; apply Permutation_sym; exact F. }
  assert (Hp' : proposal_perm p' p).
  { destruct Hp as [A [B [C [D [E [F [G [I J]]]]]]]];
      repeat split; auto; apply Permutation_sym; assumption. }
  rewrite (validate_order_independent b i' i p' p s Hi' Hp' H') in H.
  discriminate.
Qed.

(** * The two vocabularies *)

Definition with_vocabulary (p : proposal) (v : N) : proposal :=
  mk_proposal (pr_id p) v (pr_domains p) (pr_resources p) (pr_authorities p)
    (pr_channels p) (pr_published_roots p) (pr_published_mappings p)
    (pr_published_active p).

(** Rule 7's test of a vocabulary: A or B. *)
Definition vocabulary_ok (v : N) : bool :=
  (v =? vocabulary_a) || (v =? vocabulary_b).

Lemma sort_with_vocabulary :
  forall p v, sort_proposal (with_vocabulary p v) =
              with_vocabulary (sort_proposal p) v.
Proof. reflexivity. Qed.

(** The vocabulary is read by rule 7 alone. *)
Lemma raw_vocabulary :
  forall b i q v w, vocabulary_ok v = true -> vocabulary_ok w = true ->
    raw_findings b i (with_vocabulary q v) =
    raw_findings b i (with_vocabulary q w).
Proof.
  intros b i q v w Hv Hw.
  assert (E : rule_07_proposal_header (with_vocabulary q v) =
              rule_07_proposal_header (with_vocabulary q w)).
  { unfold rule_07_proposal_header; cbn [with_vocabulary pr_id pr_vocabulary].
    unfold vocabulary_ok in Hv, Hw; rewrite Hv, Hw; reflexivity. }
  unfold raw_findings; rewrite E; reflexivity.
Qed.

(** The sealed state reads no vocabulary. *)
Lemma seal_with_vocabulary :
  forall i q v w,
    seal_of i (with_vocabulary q v) = seal_of i (with_vocabulary q w).
Proof. reflexivity. Qed.

(** A proposal is validated alike in either vocabulary that rule 7 admits:
    accepted with the same sealed state, or refused with the same findings
    (Model 0.2's maintained_proposals_canonicalize_equally, for any
    proposal). *)
Theorem validate_vocabulary_independent :
  forall b i p v w, vocabulary_ok v = true -> vocabulary_ok w = true ->
    validate b i (with_vocabulary p v) = validate b i (with_vocabulary p w).
Proof.
  intros b i p v w Hv Hw.
  rewrite !validate_identity_once, !sort_with_vocabulary.
  rewrite (raw_vocabulary b (sort_inventory i) (sort_proposal p) v w Hv Hw),
    (seal_with_vocabulary (sort_inventory i) (sort_proposal p) v w).
  reflexivity.
Qed.

(** In vocabulary A and in vocabulary B. *)
Corollary validate_vocabulary_a_b :
  forall b i p,
    validate b i (with_vocabulary p vocabulary_a) =
    validate b i (with_vocabulary p vocabulary_b).
Proof. intros b i p; apply validate_vocabulary_independent; reflexivity. Qed.
