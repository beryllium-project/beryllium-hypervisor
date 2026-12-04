(* SPDX-License-Identifier: GPL-3.0-only *)
(*
 * Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
 *)

(*
 * Purpose: Architecture Model 0.3's bridge to stage 1 (MVP M17;
 * planning/architecture-model-0.3.md, 4.7, "The bridge to stage 1"; the
 * plan's M17-R9). [walked_of] reads be_mvp_core_gstage's turning of a
 * derived root image into what stage 1's configurations hold (Concrete.v's
 * [walked]): the mapping of the VS domain's guest-code frame is its window
 * (the mapping's GPA, the frame's size); every other mapping is a leaf at
 * its GPA, of its frame's size, with stage 1's leaf bits (pte_of's form:
 * valid, then read, write, and execute as the rights give them), in the
 * order of the mappings, which the authorities' canonical order makes GPA
 * order within a VS domain. [walked_root b s d] is the walked root of the
 * derivation's d-th root.
 * Where be_mvp_core_gstage passes, [walked_of] is its result; it gives a
 * value too where that function refuses: a root without exactly one window,
 * a page whose frame is not 4 KiB, more pages than BE_MVP_PAGES_MAX, or one
 * frame at two GPAs.
 *
 * Each statement is labelled with its class. "General": about the
 * abstract model, for every sealed state and every bounds, with no case
 * analysis over a scenario's objects. "By computation": a fact of one
 * instance, computed on its terms: for te-poc and anchor, the walked roots
 * of the Model 0.3 derivation are stage 1's roots of instance2 and
 * instance3. The composition carries stage 1's obligation 2 and its A6
 * application to a stage-1 configuration whose roots are the Model 0.3
 * derivation's; stage 1's modules are applied as they are, and none is
 * edited.
 *
 * What it does not carry: a configuration's management grants (stage 1's
 * mgmt_grants_from_instance), which are outside the core proposal; and
 * two-guests and io-service, of which stage 1 has no instance.
 *)

From Stdlib Require Import Bool List NArith Relations.
Require Import Model03Repr Model03Validate Model03Derive.
Require Import Model03Instances Model03Facts.
Require Policy Instances ConcreteLayout Concrete ConcreteBridge.
Import ListNotations.
Local Open Scope N_scope.

(** * The walked root of a derived root image *)

(** A leaf's bits: valid, then read, write, and execute as the rights
    give them (ConcreteBridge.v's pte_of, over Model 0.3's rights). *)
(* reads: mvp/src/mvp-core.c:add_page *)
Definition pte_of_rights (r : N) : N :=
  1 + (if has_right r right_read then 2 else 0) +
  (if has_right r right_write then 4 else 0) +
  (if has_right r right_execute then 8 else 0).

(** The mapping of a guest-code frame: the VS domain's window. *)
Definition is_window (s : sealed) (m : mapping) : bool :=
  frame_has_class s (mp_frame m) CGuestCode.

Definition leaf_of (s : sealed) (m : mapping) : Concrete.leaf :=
  Concrete.mk_leaf (mp_gpa m) (frame_size_of s (mp_frame m))
    (pte_of_rights (mp_rights m)).

(** The walked root: the window (the first guest-code mapping), and a
    leaf for each other mapping, in the mappings' order. *)
(* reads: mvp/src/mvp-core.c:be_mvp_core_gstage *)
(* reads: mvp/src/mvp-core.c:add_page *)
Definition walked_of (s : sealed) (r : root_image) : Concrete.walked :=
  match find (is_window s) (ri_mappings r) with
  | Some w =>
      Concrete.mk_walked (mp_gpa w) (frame_size_of s (mp_frame w))
        (map (leaf_of s) (filter (fun m => negb (is_window s m))
                            (ri_mappings r)))
  | None => Concrete.mk_walked 0 0 []
  end.

Definition no_root : Concrete.walked := Concrete.mk_walked 0 0 [].

(** The walked root of the derivation's d-th root (VS domain d + 1). *)
Definition walked_root (b : bounds) (s : sealed) (d : nat) : Concrete.walked :=
  match derive b s with
  | Some e =>
      match nth_error (en_roots e) d with
      | Some r => walked_of s r
      | None => no_root
      end
  | None => no_root
  end.

(** * The leaves, in general *)

(** General: a leaf's W and R bits are the rights' write and read, the
    general form of ConcreteBridge.v's pte_bits. *)
Lemma pte_rights_bits :
  forall r,
    N.testbit (pte_of_rights r) Concrete.pte_w_bit = has_right r right_write /\
    N.testbit (pte_of_rights r) ConcreteBridge.pte_r_bit =
      has_right r right_read.
Proof.
  intros r; unfold pte_of_rights.
  destruct (has_right r right_read), (has_right r right_write),
    (has_right r right_execute); split; reflexivity.
Qed.

(** General: every leaf of a walked root is one of the VS domain's
    authorities, not on a guest-code frame, at its GPA and of its frame's
    size, its W and R bits the authority's write and read rights. *)
Theorem walked_leaf_authority :
  forall b s d l, In l (Concrete.map_leaves (walked_root b s d)) ->
    exists vd a, nth_error (s_domains s) d = Some vd /\
      In a (s_authorities s) /\ au_domain a = vd_id vd /\
      frame_has_class s (au_frame a) CGuestCode = false /\
      Concrete.leaf_gpa l = au_gpa a /\
      Concrete.leaf_bytes l = frame_size_of s (au_frame a) /\
      N.testbit (Concrete.leaf_pte l) Concrete.pte_w_bit =
        has_right (au_rights a) right_write /\
      N.testbit (Concrete.leaf_pte l) ConcreteBridge.pte_r_bit =
        has_right (au_rights a) right_read.
Proof.
  intros b s d l Hl; unfold walked_root in Hl.
  destruct (derive b s) as [e|] eqn:He; [| cbn in Hl; contradiction].
  apply derive_some in He as [_ [_ Hroots]].
  rewrite Hroots, nth_error_map in Hl.
  destruct (nth_error (s_domains s) d) as [vd|] eqn:Hvd;
    cbn [option_map] in Hl; [| cbn in Hl; contradiction].
  unfold walked_of in Hl.
  destruct (find (is_window s) (ri_mappings (root_of s vd))) as [w|];
    cbn [Concrete.map_leaves] in Hl; [| contradiction].
  apply in_map_iff in Hl as [m [<- Hm]].
  apply filter_In in Hm as [Hm Hnw]; apply negb_true_iff in Hnw.
  unfold root_of in Hm; cbn [ri_mappings] in Hm.
  apply in_map_iff in Hm as [a [<- Ha]].
  unfold domain_authorities in Ha; apply filter_In in Ha as [Ha Hda].
  apply N.eqb_eq in Hda.
  exists vd, a; split; [reflexivity |].
  split; [exact Ha |]; split; [exact Hda |]; split; [exact Hnw |].
  cbn [leaf_of mapping_of mp_gpa mp_frame mp_rights Concrete.leaf_gpa
         Concrete.leaf_bytes Concrete.leaf_pte].
  split; [reflexivity | split; [reflexivity |]].
  apply pte_rights_bits.
Qed.

(** General: when the derivation exists, the walked root is that of the
    root image of the sealed state's d-th VS domain. *)
Lemma walked_root_derived :
  forall b s e d, derive b s = Some e ->
    walked_root b s d =
    match nth_error (s_domains s) d with
    | Some vd => walked_of s (root_of s vd)
    | None => no_root
    end.
Proof.
  intros b s e d He; unfold walked_root; rewrite He.
  apply derive_some in He as [_ [_ ->]].
  rewrite nth_error_map; destruct (nth_error (s_domains s) d); reflexivity.
Qed.

(** * The two instances, by computation *)

(** By computation, a fact of te-poc's instance: for d < 2, the walked
    root of the Model 0.3 derivation is stage 1's root of instance2. The
    derivation exists (derived_te_poc), so the walked root is that of the
    VS domain's root image (walked_root_derived), which is computed. Stage
    1 computes a leaf's GPA from the object's number, Model 0.3 takes it
    from the scenario's authority: their equality checks that the pages
    are in GPA order from be_mvp_channel_gpa. *)
Theorem walked_te_poc :
  forall d, (d < 2)%nat ->
    walked_root mvp_bounds te_poc_sealed d =
    ConcreteBridge.root_of_instance Instances.instance2 d.
Proof.
  intros d Hd; destruct derived_te_poc as [e He].
  rewrite (walked_root_derived _ _ _ d He).
  destruct (ConcreteBridge.two_cases d Hd) as [-> | ->]; vm_compute; reflexivity.
Qed.

(** By computation, a fact of anchor's instance: likewise, with
    instance3. *)
Theorem walked_anchor :
  forall d, (d < 2)%nat ->
    walked_root mvp_bounds anchor_sealed d =
    ConcreteBridge.root_of_instance Instances.instance3 d.
Proof.
  intros d Hd; destruct derived_anchor as [e He].
  rewrite (walked_root_derived _ _ _ d He).
  destruct (ConcreteBridge.two_cases d Hd) as [-> | ->]; vm_compute; reflexivity.
Qed.

(** * The composition *)

(** The policy instance of stage 1 that a Model 0.3 sealed state stands
    for: te-poc's and anchor's. *)
Definition model03_instance (inst : Policy.raw_instance) (s : sealed) : Prop :=
  (inst = Instances.instance2 /\ s = te_poc_sealed) \/
  (inst = Instances.instance3 /\ s = anchor_sealed).

(** A stage-1 configuration whose two roots are the Model 0.3
    derivation's meets the premise of stage 1's obligation 2 and of its A6
    application: its roots are the instance's root_of_instance. *)
Theorem model03_meets_stage1 :
  forall inst s c, model03_instance inst s ->
    (forall d, (d < 2)%nat ->
       Concrete.cfg_root c d = walked_root mvp_bounds s d) ->
    (inst = Instances.instance2 \/ inst = Instances.instance3) /\
    forall d, (d < 2)%nat ->
      Concrete.cfg_root c d = ConcreteBridge.root_of_instance inst d.
Proof.
  intros inst s c Hi Hc.
  destruct Hi as [[-> ->] | [-> ->]]; (split; [auto |]);
    intros d Hd; rewrite (Hc d Hd);
    [exact (walked_te_poc d Hd) | exact (walked_anchor d Hd)].
Qed.

Import Policy Concrete ConcreteLayout ConcreteBridge.

(** Stage 1's obligation 2 (roots_from_instance), carried to a stage-1
    configuration whose roots are the Model 0.3 derivation's. *)
Corollary model03_roots_from_instance :
  forall inst s c, model03_instance inst s ->
    (forall d, (d < 2)%nat -> cfg_root c d = walked_root mvp_bounds s d) ->
    exists checked,
      validate_instance inst = Some checked /\ a8 checked = true /\
      forall d, (d < 2)%nat ->
        map_gpa (cfg_root c d) = be_mvp_guest_gpa /\
        map_size (cfg_root c d) = be_mvp_guest_bytes /\
        (exists g, In g (rv_grants (v_view checked)) /\ rg_subject g = S d /\
           rg_object g = d /\ rg_class g = class_memory /\
           In perm_read (rg_perms g) /\ In perm_write (rg_perms g) /\
           In perm_execute (rg_perms g) /\
           forall perm, In perm (rg_perms g) ->
             decide checked (subject_type checked (S d))
               (grant_target_type checked g) class_memory perm = true) /\
        (forall l, In l (map_leaves (cfg_root c d)) ->
           exists g, In g (rv_grants (v_view checked)) /\ rg_subject g = S d /\
             rg_class g = class_memory /\ l = page_leaf g /\
             (N.testbit (leaf_pte l) pte_w_bit = true <->
              In perm_write (rg_perms g)) /\
             (forall perm, In perm (rg_perms g) ->
                decide checked (subject_type checked (S d))
                  (grant_target_type checked g) class_memory perm = true)).
Proof.
  intros inst s c Hi Hc.
  destruct (model03_meets_stage1 inst s c Hi Hc) as [Hinst Hroot].
  exact (roots_from_instance inst c Hinst Hroot).
Qed.

(** Stage 1's A6 application (flow_is_declared_channel), likewise: a page
    that one VS domain's root maps writable and another's maps readable,
    the two of different types, is a flow that the declared channels'
    transitive closure holds. *)
Corollary model03_flow_is_declared_channel :
  forall inst s c, model03_instance inst s ->
    (forall d, (d < 2)%nat -> cfg_root c d = walked_root mvp_bounds s d) ->
    exists checked, validate_instance inst = Some checked /\
      forall d1 d2 l1 l2, (d1 < 2)%nat -> (d2 < 2)%nat ->
        In l1 (map_leaves (cfg_root c d1)) ->
        In l2 (map_leaves (cfg_root c d2)) ->
        leaf_gpa l1 = leaf_gpa l2 ->
        N.testbit (leaf_pte l1) pte_w_bit = true ->
        N.testbit (leaf_pte l2) pte_r_bit = true ->
        subject_type checked (S d1) <> subject_type checked (S d2) ->
        clos_trans nat (declared_channel checked)
          (subject_type checked (S d1)) (subject_type checked (S d2)).
Proof.
  intros inst s c Hi Hc.
  destruct (model03_meets_stage1 inst s c Hi Hc) as [Hinst Hroot].
  exact (flow_is_declared_channel inst c Hinst Hroot).
Qed.
