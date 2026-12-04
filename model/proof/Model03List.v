(* SPDX-License-Identifier: GPL-3.0-only *)
(*
 * Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
 *)

(*
 * Purpose: Architecture Model 0.3's list facts (MVP M17;
 * planning/architecture-model-0.3.md, 4.1): a check of every ordered pair
 * of a list, an insertion sort by a strict comparison with its permutation
 * and order facts, strict comparisons of numeric keys and of triples of
 * numbers, counting, and the equality of two lists of numbers. Every
 * statement is quantified over its arguments, a comparison's two
 * properties included; none fixes a list.
 *)

From Stdlib Require Import Bool List NArith Lia.
From Stdlib Require Import Sorting.Permutation Sorting.Sorted.
Import ListNotations.

(** [pairwiseb f l]: [f] holds of every element against every later one. *)
Fixpoint pairwiseb {A : Type} (f : A -> A -> bool) (l : list A) : bool :=
  match l with
  | [] => true
  | x :: rest => forallb (f x) rest && pairwiseb f rest
  end.

Lemma pairwiseb_sound :
  forall (A : Type) (f : A -> A -> bool) (l : list A),
    pairwiseb f l = true -> ForallOrdPairs (fun a b => f a b = true) l.
Proof.
  intros A f l; induction l as [|x rest IH]; simpl; intros H.
  - constructor.
  - apply andb_true_iff in H as [Hx Hrest].
    constructor.
    + rewrite forallb_forall in Hx; apply Forall_forall; exact Hx.
    + exact (IH Hrest).
Qed.

Lemma pairwiseb_strongly_sorted :
  forall (A : Type) (f : A -> A -> bool) (l : list A),
    pairwiseb f l = true -> StronglySorted (fun a b => f a b = true) l.
Proof.
  intros A f l; induction l as [|x rest IH]; simpl; intros H.
  - constructor.
  - apply andb_true_iff in H as [Hx Hrest].
    constructor.
    + exact (IH Hrest).
    + rewrite forallb_forall in Hx; apply Forall_forall; exact Hx.
Qed.

(** Two distinct members of a list that every ordered pair relates are
    related one way or the other. *)
Lemma ForallOrdPairs_In :
  forall (A : Type) (R : A -> A -> Prop) (l : list A) (a b : A),
    ForallOrdPairs R l -> In a l -> In b l -> a <> b -> R a b \/ R b a.
Proof.
  intros A R l; induction l as [|x rest IH]; intros a b Hall Ha Hb Hne.
  - destruct Ha.
  - inversion Hall as [|x' rest' Hx Hrest]; subst.
    rewrite Forall_forall in Hx.
    destruct Ha as [Ha|Ha]; destruct Hb as [Hb|Hb]; subst.
    + contradiction.
    + left; apply Hx; exact Hb.
    + right; apply Hx; exact Ha.
    + exact (IH a b Hrest Ha Hb Hne).
Qed.

(** For a symmetric check, every two distinct members are related. *)
Lemma pairwiseb_sym_In :
  forall (A : Type) (f : A -> A -> bool) (l : list A) (a b : A),
    (forall x y, f x y = f y x) ->
    pairwiseb f l = true -> In a l -> In b l -> a <> b -> f a b = true.
Proof.
  intros A f l a b Hsym Hl Ha Hb Hne.
  destruct (ForallOrdPairs_In A (fun x y => f x y = true) l a b
              (pairwiseb_sound A f l Hl) Ha Hb Hne) as [H|H].
  - exact H.
  - rewrite Hsym; exact H.
Qed.

(** Insertion sort by a strict comparison [ltb]: an element goes before
    the first element that is not below it. *)
Fixpoint insert {A : Type} (ltb : A -> A -> bool) (x : A) (l : list A)
    : list A :=
  match l with
  | [] => [x]
  | y :: rest => if ltb y x then y :: insert ltb x rest else x :: l
  end.

Fixpoint isort {A : Type} (ltb : A -> A -> bool) (l : list A) : list A :=
  match l with
  | [] => []
  | x :: rest => insert ltb x (isort ltb rest)
  end.

Lemma insert_perm :
  forall (A : Type) (ltb : A -> A -> bool) (x : A) (l : list A),
    Permutation (insert ltb x l) (x :: l).
Proof.
  intros A ltb x l; induction l as [|y rest IH]; simpl.
  - apply Permutation_refl.
  - destruct (ltb y x).
    + apply Permutation_trans with (y :: x :: rest).
      * apply perm_skip; exact IH.
      * apply perm_swap.
    + apply Permutation_refl.
Qed.

Lemma isort_perm :
  forall (A : Type) (ltb : A -> A -> bool) (l : list A),
    Permutation (isort ltb l) l.
Proof.
  intros A ltb l; induction l as [|x rest IH]; simpl.
  - apply perm_nil.
  - apply Permutation_trans with (x :: isort ltb rest).
    + apply insert_perm.
    + apply perm_skip; exact IH.
Qed.

Lemma isort_In :
  forall (A : Type) (ltb : A -> A -> bool) (l : list A) (x : A),
    In x (isort ltb l) <-> In x l.
Proof.
  intros A ltb l x; split; intros H.
  - exact (Permutation_in x (isort_perm A ltb l) H).
  - exact (Permutation_in x (Permutation_sym (isort_perm A ltb l)) H).
Qed.

(** The sort needs two properties of its comparison, given as arguments:
    asymmetry, and that "not below" is transitive. *)
Lemma insert_sorted :
  forall (A : Type) (ltb : A -> A -> bool),
    (forall a b, ltb a b = true -> ltb b a = false) ->
    (forall a b c, ltb a b = false -> ltb b c = false -> ltb a c = false) ->
    forall (x : A) (l : list A),
      StronglySorted (fun a b => ltb b a = false) l ->
      StronglySorted (fun a b => ltb b a = false) (insert ltb x l).
Proof.
  intros A ltb Hasym Hntrans x l; induction l as [|y rest IH]; simpl;
    intros Hsorted.
  - repeat constructor.
  - apply StronglySorted_inv in Hsorted as [Hrest Hy].
    rewrite Forall_forall in Hy.
    destruct (ltb y x) eqn:Hyx.
    + constructor.
      * exact (IH Hrest).
      * apply Forall_forall; intros z Hz.
        apply (Permutation_in z (insert_perm A ltb x rest)) in Hz.
        destruct Hz as [Hz|Hz].
        -- subst z; exact (Hasym y x Hyx).
        -- exact (Hy z Hz).
    + constructor.
      * constructor; [exact Hrest | apply Forall_forall; exact Hy].
      * constructor.
        -- exact Hyx.
        -- apply Forall_forall; intros z Hz.
           exact (Hntrans z y x (Hy z Hz) Hyx).
Qed.

Lemma isort_sorted :
  forall (A : Type) (ltb : A -> A -> bool),
    (forall a b, ltb a b = true -> ltb b a = false) ->
    (forall a b c, ltb a b = false -> ltb b c = false -> ltb a c = false) ->
    forall (l : list A),
      StronglySorted (fun a b => ltb b a = false) (isort ltb l).
Proof.
  intros A ltb Hasym Hntrans l; induction l as [|x rest IH]; simpl.
  - constructor.
  - exact (insert_sorted A ltb Hasym Hntrans x (isort ltb rest) IH).
Qed.

(** A strictly sorted list and a sorted permutation of it are equal; no
    decidable equality of the elements is needed. *)
Lemma sorted_perm_eq :
  forall (A : Type) (ltb : A -> A -> bool) (l1 l2 : list A),
    StronglySorted (fun a b => ltb a b = true) l1 ->
    StronglySorted (fun a b => ltb b a = false) l2 ->
    Permutation l1 l2 -> l1 = l2.
Proof.
  intros A ltb l1; induction l1 as [|x r1 IH]; intros l2 H1 H2 Hperm.
  - symmetry; apply Permutation_nil; exact Hperm.
  - destruct l2 as [|y r2].
    + apply Permutation_sym, Permutation_nil in Hperm; discriminate.
    + apply StronglySorted_inv in H1 as [Hr1 Hx].
      apply StronglySorted_inv in H2 as [Hr2 Hy].
      rewrite Forall_forall in Hx, Hy.
      assert (x = y) as Hxy.
      { assert (In y (x :: r1)) as Hyin.
        { apply (Permutation_in y (Permutation_sym Hperm)); left; reflexivity. }
        destruct Hyin as [Hyx|Hyr1]; [exact Hyx|].
        assert (In x (y :: r2)) as Hxin.
        { apply (Permutation_in x Hperm); left; reflexivity. }
        destruct Hxin as [Hxy|Hxr2]; [symmetry; exact Hxy|].
        pose proof (Hx y Hyr1) as Hlt; pose proof (Hy x Hxr2) as Hge.
        rewrite Hlt in Hge; discriminate. }
      subst y; f_equal.
      apply IH; [exact Hr1 | exact Hr2 | exact (Permutation_cons_inv Hperm)].
Qed.

(** If a list sorts strictly, every permutation of it sorts to the same
    list. *)
Lemma isort_unique :
  forall (A : Type) (ltb : A -> A -> bool),
    (forall a b, ltb a b = true -> ltb b a = false) ->
    (forall a b c, ltb a b = false -> ltb b c = false -> ltb a c = false) ->
    forall (l l' : list A),
      Permutation l l' ->
      StronglySorted (fun a b => ltb a b = true) (isort ltb l) ->
      isort ltb l' = isort ltb l.
Proof.
  intros A ltb Hasym Hntrans l l' Hperm Hstrict.
  symmetry; apply (sorted_perm_eq A ltb).
  - exact Hstrict.
  - exact (isort_sorted A ltb Hasym Hntrans l').
  - apply Permutation_trans with l; [apply isort_perm|].
    apply Permutation_trans with l'; [exact Hperm|].
    apply Permutation_sym, isort_perm.
Qed.

(** The strict comparison of a numeric key, and its two properties. *)
Definition key_ltb {A : Type} (key : A -> N) (a b : A) : bool :=
  N.ltb (key a) (key b).

Lemma key_ltb_asym :
  forall (A : Type) (key : A -> N) (a b : A),
    key_ltb key a b = true -> key_ltb key b a = false.
Proof.
  unfold key_ltb; intros A key a b H.
  apply N.ltb_lt in H; apply N.ltb_ge; lia.
Qed.

Lemma key_ltb_ntrans :
  forall (A : Type) (key : A -> N) (a b c : A),
    key_ltb key a b = false -> key_ltb key b c = false ->
    key_ltb key a c = false.
Proof.
  unfold key_ltb; intros A key a b c H1 H2.
  apply N.ltb_ge in H1; apply N.ltb_ge in H2; apply N.ltb_ge; lia.
Qed.

(** The lexicographic strict comparison of triples of numbers. *)
Definition lex3_ltb (a b : N * N * N) : bool :=
  let '(a1, a2, a3) := a in
  let '(b1, b2, b3) := b in
  N.ltb a1 b1 ||
  (N.eqb a1 b1 && (N.ltb a2 b2 || (N.eqb a2 b2 && N.ltb a3 b3))).

Lemma lex3_ltb_spec :
  forall a1 a2 a3 b1 b2 b3,
    lex3_ltb (a1, a2, a3) (b1, b2, b3) = true <->
    (a1 < b1 \/ (a1 = b1 /\ (a2 < b2 \/ (a2 = b2 /\ a3 < b3))))%N.
Proof.
  intros; unfold lex3_ltb.
  rewrite orb_true_iff, andb_true_iff, orb_true_iff, andb_true_iff,
    N.ltb_lt, N.eqb_eq, N.ltb_lt, N.eqb_eq, N.ltb_lt.
  tauto.
Qed.

Definition triple_ltb {A : Type} (key : A -> N * N * N) (a b : A) : bool :=
  lex3_ltb (key a) (key b).

Lemma triple_ltb_asym :
  forall (A : Type) (key : A -> N * N * N) (a b : A),
    triple_ltb key a b = true -> triple_ltb key b a = false.
Proof.
  unfold triple_ltb; intros A key a b H.
  destruct (key a) as [[a1 a2] a3]; destruct (key b) as [[b1 b2] b3].
  apply lex3_ltb_spec in H.
  destruct (lex3_ltb (b1, b2, b3) (a1, a2, a3)) eqn:E; [|reflexivity].
  apply lex3_ltb_spec in E; exfalso; lia.
Qed.

Lemma triple_ltb_ntrans :
  forall (A : Type) (key : A -> N * N * N) (a b c : A),
    triple_ltb key a b = false -> triple_ltb key b c = false ->
    triple_ltb key a c = false.
Proof.
  unfold triple_ltb; intros A key a b c H1 H2.
  destruct (key a) as [[a1 a2] a3]; destruct (key b) as [[b1 b2] b3];
    destruct (key c) as [[c1 c2] c3].
  destruct (lex3_ltb (a1, a2, a3) (c1, c2, c3)) eqn:E; [|reflexivity].
  apply lex3_ltb_spec in E.
  assert (~ (a1 < b1 \/ (a1 = b1 /\ (a2 < b2 \/ (a2 = b2 /\ a3 < b3))))%N)
    as N1 by (rewrite <- lex3_ltb_spec; rewrite H1; discriminate).
  assert (~ (b1 < c1 \/ (b1 = c1 /\ (b2 < c2 \/ (b2 = c2 /\ b3 < c3))))%N)
    as N2 by (rewrite <- lex3_ltb_spec; rewrite H2; discriminate).
  exfalso; lia.
Qed.

(** Counting: a list's length, and how many of its members pass a test,
    as binary naturals. *)
Definition len {A : Type} (l : list A) : N := N.of_nat (length l).

Definition count {A : Type} (f : A -> bool) (l : list A) : N :=
  N.of_nat (length (filter f l)).

Lemma len_perm :
  forall (A : Type) (l l' : list A), Permutation l l' -> len l = len l'.
Proof.
  intros A l l' H; unfold len; rewrite (Permutation_length H); reflexivity.
Qed.

Lemma count_perm :
  forall (A : Type) (f : A -> bool) (l l' : list A),
    Permutation l l' -> count f l = count f l'.
Proof.
  intros A f l l' H; unfold count; f_equal.
  induction H as [|x l l' _ IH|x y l|l l' l'' _ IH1 _ IH2]; simpl.
  - reflexivity.
  - destruct (f x); simpl; rewrite IH; reflexivity.
  - destruct (f x), (f y); reflexivity.
  - rewrite IH1; exact IH2.
Qed.

Lemma count_le_len :
  forall (A : Type) (f : A -> bool) (l : list A), (count f l <= len l)%N.
Proof.
  intros A f l; unfold count, len.
  assert (length (filter f l) <= length l)%nat as H.
  { induction l as [|x rest IH]; simpl; [lia|].
    destruct (f x); simpl; lia. }
  lia.
Qed.

(** A [flat_map] is empty exactly when its function gives nothing for each
    member. *)
Lemma flat_map_nil :
  forall (A B : Type) (f : A -> list B) (l : list A),
    flat_map f l = [] <-> forall x, In x l -> f x = [].
Proof.
  intros A B f l; induction l as [|x rest IH]; simpl; split.
  - intros _ y [].
  - intros _; reflexivity.
  - intros H; apply app_eq_nil in H as [Hx Hrest].
    intros y [Hy|Hy]; [subst y; exact Hx | exact (proj1 IH Hrest y Hy)].
  - intros H; rewrite (H x (or_introl eq_refl)); simpl.
    apply IH; intros y Hy; exact (H y (or_intror Hy)).
Qed.

(** The equality of two lists of numbers, by computation. *)
Fixpoint nlist_eqb (l1 l2 : list N) : bool :=
  match l1, l2 with
  | [], [] => true
  | x :: r1, y :: r2 => N.eqb x y && nlist_eqb r1 r2
  | _, _ => false
  end.

Lemma nlist_eqb_eq : forall l1 l2, nlist_eqb l1 l2 = true <-> l1 = l2.
Proof.
  induction l1 as [|x r1 IH]; intros [|y r2]; simpl; split; intros H;
    try discriminate; try reflexivity.
  - apply andb_true_iff in H as [Hxy Hr]; apply N.eqb_eq in Hxy.
    apply IH in Hr; subst; reflexivity.
  - injection H as Hxy Hr; subst.
    apply andb_true_iff; split; [apply N.eqb_refl | apply IH; reflexivity].
Qed.
