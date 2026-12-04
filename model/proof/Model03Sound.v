(* SPDX-License-Identifier: GPL-3.0-only *)
(*
 * Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
 *)

(*
 * Purpose: Architecture Model 0.3's obligations of the validator (MVP M17;
 * planning/architecture-model-0.3.md, 4.4, the rows "Validation" and "The
 * sealed state"). Each statement is about the abstract model: for every
 * input that the validator accepts, or refuses, or for every sealed state
 * that passes every check of the sealed state ([sealed_ok]), whatever the
 * bounds. By [validate_accepted_sealed_ok], a statement about such a
 * sealed state holds of every accepted input's. No proof proceeds by cases
 * over a scenario's objects: the case analyses here are over the eight
 * frame classes, the three owners, and the monitor's five kind codes.
 *
 * The three statements of the validator's form (validate_accepted_raw,
 * validate_accepted_sealed_ok, validate_refused_nonempty) are in
 * Model03Validate.v, with validate_identity_once.
 *)

From Stdlib Require Import Bool List NArith Lia.
From Stdlib Require Import Sorting.Sorted.
Require Import Model03List Model03Repr Model03Validate.
Require Binding.
Import ListNotations.
Local Open Scope N_scope.

(** * The checks, rule by rule *)

Lemma sealed_ok_nil :
  forall b s, sealed_ok b s = true -> sealed_findings b s = [].
Proof.
  unfold sealed_ok; intros b s H.
  destruct (sealed_findings b s); [reflexivity | discriminate].
Qed.

(** Every rule of the sealed state holds of a state that passes them
    all. *)
Lemma sealed_rules_hold :
  forall b s, sealed_ok b s = true ->
    rule_20_sealed_profile b s = [] /\ rule_21_sealed_counts b s = [] /\
    rule_22_frame_shape b s = [] /\ rule_23_frame_ids s = [] /\
    rule_24_frames_disjoint s = [] /\ rule_25_frame_classes b s = [] /\
    rule_26_domain_ids b s = [] /\ rule_27_domain_binding b s = [] /\
    rule_28_domains_differ s = [] /\ rule_29_channel_rights b s = [] /\
    rule_30_channel_frames s = [] /\ rule_31_authority_order s = [] /\
    rule_32_authority_frame s = [] /\ rule_33_authority_shape b s = [] /\
    rule_34_private_authority s = [] /\
    rule_35_guest_code_authority s = [] /\
    rule_36_shared_authority s = [] /\ rule_37_monitor_authority s = [] /\
    rule_38_authorities_collide s = [] /\
    rule_39_authority_counts s = [] /\ rule_40_integrity s = [].
Proof.
  intros b s H; apply sealed_ok_nil in H.
  unfold sealed_findings, sealed_checks in H.
  repeat match goal with
         | H : _ ++ _ = [] |- _ => apply app_eq_nil in H as [? ?]
         end.
  repeat split; assumption.
Qed.

(** One rule of the sealed state, from [sealed_ok]. *)
Ltac sealed_rule Hok :=
  let R := fresh "R" in pose proof (sealed_rules_hold _ _ Hok) as R; tauto.

(** Every rule of the input holds of an input that has no finding. *)
Lemma raw_rules_hold :
  forall b inv p, raw_findings b inv p = [] ->
    rule_01_inventory_profile b inv = [] /\
    rule_02_inventory_size b inv = [] /\
    rule_03_resource_shape b inv = [] /\ rule_04_resource_ids inv = [] /\
    rule_05_resources_disjoint inv = [] /\
    rule_06_resource_kinds b inv = [] /\ rule_07_proposal_header p = [] /\
    rule_08_proposal_counts b inv p = [] /\ rule_09_published_zero p = [] /\
    rule_10_request_ids p = [] /\ rule_11_request_resource inv p = [] /\
    rule_12_request_class b inv p = [] /\
    rule_13_inventory_requested inv p = [] /\
    rule_14_domain_ids_valid b p = [] /\ rule_15_domain_ids_order p = [] /\
    rule_16_domain_request b inv p = [] /\
    rule_17_domain_requests_differ p = [] /\
    rule_18_authority_resource p = [] /\ rule_19_channel_resource p = [].
Proof.
  intros b inv p H; unfold raw_findings in H.
  repeat match goal with
         | H : _ ++ _ = [] |- _ => apply app_eq_nil in H as [? ?]
         end.
  repeat split; assumption.
Qed.

(** One rule of the input, from an input that has no finding. *)
Ltac raw_rule Hraw :=
  let R := fresh "R" in pose proof (raw_rules_hold _ _ _ Hraw) as R; tauto.

(** * Lookups, and unique keys *)

Lemma frame_of_id_some :
  forall s id f, frame_of_id s id = Some f -> In f (s_frames s) /\ fr_id f = id.
Proof.
  unfold frame_of_id; intros s id f H.
  apply find_some in H as [Hin Heq]; apply N.eqb_eq in Heq; auto.
Qed.

Lemma channel_of_frame_some :
  forall s fid c, channel_of_frame s fid = Some c ->
    In c (s_channels s) /\ ch_frame c = fid.
Proof.
  unfold channel_of_frame; intros s fid c H.
  apply find_some in H as [Hin Heq]; apply N.eqb_eq in Heq; auto.
Qed.

Lemma find_resource_some :
  forall inv id r, find_resource inv id = Some r ->
    In r (inv_resources inv) /\ res_id r = id.
Proof.
  unfold find_resource; intros inv id r H.
  apply find_some in H as [Hin Heq]; apply N.eqb_eq in Heq; auto.
Qed.

Lemma find_request_some :
  forall p id q, find_request p id = Some q ->
    In q (pr_resources p) /\ rq_resource q = id.
Proof.
  unfold find_request; intros p id q H.
  apply find_some in H as [Hin Heq]; apply N.eqb_eq in Heq; auto.
Qed.

Lemma class_eqb_eq : forall x y, class_eqb x y = true <-> x = y.
Proof.
  intros x y; unfold class_eqb; split; intros H.
  - apply N.eqb_eq in H; destruct x, y; simpl in H; try discriminate;
      reflexivity.
  - subst y; apply N.eqb_refl.
Qed.

Lemma frame_has_class_some :
  forall s id c, frame_has_class s id c = true ->
    exists f, frame_of_id s id = Some f /\ fr_class f = c.
Proof.
  unfold frame_has_class; intros s id c H.
  destruct (frame_of_id s id) as [f|]; [|discriminate].
  exists f; split; [reflexivity | apply class_eqb_eq; exact H].
Qed.

(** Keys that a list holds strictly increasing are unique keys. *)
Lemma sorted_keys_nodup :
  forall (A : Type) (key : A -> N) (l : list A),
    StronglySorted (fun a b => key_ltb key a b = true) l -> NoDup (map key l).
Proof.
  intros A key l; induction l as [|x r IH]; simpl; intros H.
  - constructor.
  - apply StronglySorted_inv in H as [Hr Hx]; rewrite Forall_forall in Hx.
    constructor; [|exact (IH Hr)].
    intros Hin; apply in_map_iff in Hin as [y [Hy Hyin]].
    pose proof (Hx y Hyin) as Hlt; unfold key_ltb in Hlt.
    apply N.ltb_lt in Hlt; lia.
Qed.

Lemma nodup_map_same :
  forall (A : Type) (key : A -> N) (l : list A) (x y : A),
    NoDup (map key l) -> In x l -> In y l -> key x = key y -> x = y.
Proof.
  intros A key l; induction l as [|z r IH]; simpl; intros x y Hnd Hx Hy Hk.
  - destruct Hx.
  - inversion Hnd as [|k ks Hnot Hnd' Heq]; subst.
    destruct Hx as [Hx|Hx]; destruct Hy as [Hy|Hy]; subst.
    + reflexivity.
    + exfalso; apply Hnot; rewrite Hk; apply in_map; exact Hy.
    + exfalso; apply Hnot; rewrite <- Hk; apply in_map; exact Hx.
    + exact (IH x y Hnd' Hx Hy Hk).
Qed.

(** Keys that every two members of a list hold different are unique. *)
Lemma pairwiseb_neq_nodup :
  forall (A : Type) (key : A -> N) (l : list A),
    pairwiseb (fun x y => negb (key x =? key y)) l = true -> NoDup (map key l).
Proof.
  intros A key l; induction l as [|x r IH]; simpl; intros H.
  - constructor.
  - apply andb_true_iff in H as [Hx Hr]; constructor; [|exact (IH Hr)].
    intros Hin; apply in_map_iff in Hin as [y [Hy Hyin]].
    rewrite forallb_forall in Hx; specialize (Hx y Hyin); cbv beta in Hx.
    rewrite Hy, N.eqb_refl in Hx; discriminate.
Qed.

(** * The sealed state's frames *)

(** Frame IDs are unique. *)
Theorem sealed_frame_ids_unique :
  forall b s f1 f2, sealed_ok b s = true ->
    In f1 (s_frames s) -> In f2 (s_frames s) -> fr_id f1 = fr_id f2 -> f1 = f2.
Proof.
  intros b s f1 f2 Hok H1 H2 Heq.
  assert (H23 : rule_23_frame_ids s = []) by sealed_rule Hok.
  unfold rule_23_frame_ids in H23; apply check_nil in H23.
  apply (nodup_map_same _ fr_id (s_frames s)); auto.
  apply sorted_keys_nodup, pairwiseb_strongly_sorted; exact H23.
Qed.

(** The lookup by ID finds the frame itself. *)
Theorem sealed_frame_of_id :
  forall b s f, sealed_ok b s = true -> In f (s_frames s) ->
    frame_of_id s (fr_id f) = Some f.
Proof.
  intros b s f Hok Hin; unfold frame_of_id.
  destruct (find (fun g => fr_id g =? fr_id f) (s_frames s)) as [g|] eqn:E.
  - apply find_some in E as [Hg Heq]; apply N.eqb_eq in Heq.
    f_equal; exact (sealed_frame_ids_unique b s g f Hok Hg Hin Heq).
  - pose proof (find_none _ _ E f Hin) as Hf; cbv beta in Hf;
      rewrite N.eqb_refl in Hf; discriminate.
Qed.

(** I1, I2: any two frames are disjoint, over the whole list (Model 0.2's
    canonical_resource_non_overlap, for every accepted input). *)
Theorem sealed_frames_disjoint :
  forall b s f1 f2, sealed_ok b s = true ->
    In f1 (s_frames s) -> In f2 (s_frames s) -> f1 <> f2 ->
    Binding.extents_disjoint (fr_extent f1) (fr_extent f2).
Proof.
  intros b s f1 f2 Hok H1 H2 Hne.
  assert (H24 : rule_24_frames_disjoint s = []) by sealed_rule Hok.
  unfold rule_24_frames_disjoint in H24; apply check_nil in H24.
  apply Binding.extents_disjointb_sound.
  apply (pairwiseb_sym_In _ (fun x y => Binding.extents_disjointb
                                          (fr_extent x) (fr_extent y))
           (s_frames s)); auto.
  intros x y; cbv beta; unfold Binding.extents_disjointb; apply orb_comm.
Qed.

Lemma sealed_frame_findings :
  forall b s f, sealed_ok b s = true -> In f (s_frames s) ->
    frame_findings b f = [].
Proof.
  intros b s f Hok Hf.
  assert (H22 : rule_22_frame_shape b s = []) by sealed_rule Hok.
  unfold rule_22_frame_shape in H22.
  exact (proj1 (flat_map_nil _ _ _ _) H22 f Hf).
Qed.

(** Each frame's owner agrees with its class: the monitor owns a frame of
    a monitor class; one valid VS domain a private or a guest-code frame;
    and nothing a shared frame. *)
Theorem sealed_frame_owner :
  forall b s f, sealed_ok b s = true -> In f (s_frames s) ->
    (monitor_class (fr_class f) = true /\ fr_owner f = OMonitor) \/
    ((fr_class f = CPrivate \/ fr_class f = CGuestCode) /\
      exists d, fr_owner f = ODomain d /\ domain_valid b d = true) \/
    (fr_class f = CShared /\ fr_owner f = ONone).
Proof.
  intros b s f Hok Hf.
  pose proof (sealed_frame_findings b s f Hok Hf) as H.
  unfold frame_findings in H; apply app_eq_nil in H as [_ H].
  destruct (fr_class f) eqn:Ec; destruct (fr_owner f) as [|d|] eqn:Eo;
    cbv beta iota in H; try discriminate;
    first [ left; split; reflexivity
          | right; left; split;
              [auto | exists d; split; [reflexivity | exact (check_nil _ _ H)]]
          | right; right; split; reflexivity ].
Qed.

(** A frame of a sealed VS domain's binding has a nonzero ID. *)
Lemma sealed_frame_id_nonzero :
  forall b s id c, sealed_ok b s = true -> frame_has_class s id c = true ->
    id <> 0.
Proof.
  intros b s id c Hok H.
  destruct (frame_has_class_some s id c H) as [f [Hf _]].
  apply frame_of_id_some in Hf as [Hin Hid]; subst id.
  pose proof (sealed_frame_findings b s f Hok Hin) as Hff.
  unfold frame_findings in Hff; apply app_eq_nil in Hff as [Hsh _].
  apply check_nil in Hsh.
  repeat (apply andb_true_iff in Hsh as [Hsh _]).
  apply negb_true_iff, N.eqb_neq in Hsh; exact Hsh.
Qed.

(** The counts of rule 25 and rule 21 that the derivation's room needs. *)
Lemma sealed_class_counts :
  forall b s, sealed_ok b s = true ->
    class_count s CPrivate <= b_domains b /\
    class_count s CShared = len (s_channels s) /\
    class_count s CGuestCode = b_domains b /\
    len (s_channels s) <= b_max_channels b.
Proof.
  intros b s Hok.
  assert (H21 : rule_21_sealed_counts b s = []) by sealed_rule Hok.
  assert (H25 : rule_25_frame_classes b s = []) by sealed_rule Hok.
  unfold rule_21_sealed_counts in H21; apply check_nil in H21.
  apply andb_true_iff in H21 as [_ Hch]; apply N.leb_le in Hch.
  unfold rule_25_frame_classes in H25; cbv zeta in H25.
  apply check_nil in H25.
  apply andb_true_iff in H25 as [H25 Hgc];
    apply andb_true_iff in H25 as [H25 Hsh];
    apply andb_true_iff in H25 as [_ Hpr].
  apply N.eqb_eq in Hgc; apply N.eqb_eq in Hsh; apply N.leb_le in Hpr.
  repeat split; assumption.
Qed.

(** * The sealed state's authorities *)

Lemma sealed_authority_frame :
  forall b s a, sealed_ok b s = true -> In a (s_authorities s) ->
    exists f, frame_of_id s (au_frame a) = Some f.
Proof.
  intros b s a Hok Hin.
  assert (H32 : rule_32_authority_frame s = []) by sealed_rule Hok.
  unfold rule_32_authority_frame in H32; apply check_nil in H32.
  rewrite forallb_forall in H32; specialize (H32 a Hin).
  destruct (frame_of_id s (au_frame a)) as [f|]; [|discriminate].
  exists f; reflexivity.
Qed.

(** I1, I2: every authority names a sealed frame, and never one of a
    monitor class (Model 0.2's monitor_exclusion). *)
Theorem sealed_monitor_exclusion :
  forall b s a, sealed_ok b s = true -> In a (s_authorities s) ->
    exists f, frame_of_id s (au_frame a) = Some f /\
              monitor_class (fr_class f) = false.
Proof.
  intros b s a Hok Hin.
  destruct (sealed_authority_frame b s a Hok Hin) as [f Hf].
  assert (H37 : rule_37_monitor_authority s = []) by sealed_rule Hok.
  unfold rule_37_monitor_authority in H37; apply check_nil in H37.
  rewrite forallb_forall in H37; specialize (H37 a Hin).
  rewrite Hf in H37; exists f; split; [exact Hf|].
  apply negb_true_iff; exact H37.
Qed.

(** I3, I4: every authority's VS domain and rights are valid. *)
Theorem sealed_authority_rights :
  forall b s a, sealed_ok b s = true -> In a (s_authorities s) ->
    domain_valid b (au_domain a) = true /\ rights_valid (au_rights a) = true.
Proof.
  intros b s a Hok Hin.
  destruct (sealed_authority_frame b s a Hok Hin) as [f Hf].
  assert (H33 : rule_33_authority_shape b s = []) by sealed_rule Hok.
  unfold rule_33_authority_shape in H33; apply check_nil in H33.
  rewrite forallb_forall in H33; specialize (H33 a Hin).
  unfold authority_shape_ok in H33; rewrite Hf in H33.
  apply andb_true_iff in H33 as [H33 Hr];
    apply andb_true_iff in H33 as [H33 _];
    apply andb_true_iff in H33 as [Hd _].
  split; assumption.
Qed.

Lemma sealed_authority_findings :
  forall b s a, sealed_ok b s = true -> In a (s_authorities s) ->
    private_findings s a = [] /\ guest_code_findings s a = [] /\
    shared_findings s a = [].
Proof.
  intros b s a Hok Hin.
  assert (H34 : rule_34_private_authority s = []) by sealed_rule Hok.
  assert (H35 : rule_35_guest_code_authority s = []) by sealed_rule Hok.
  assert (H36 : rule_36_shared_authority s = []) by sealed_rule Hok.
  unfold rule_34_private_authority in H34;
    unfold rule_35_guest_code_authority in H35;
    unfold rule_36_shared_authority in H36.
  split; [exact (proj1 (flat_map_nil _ _ _ _) H34 a Hin)|].
  split; [exact (proj1 (flat_map_nil _ _ _ _) H35 a Hin)|].
  exact (proj1 (flat_map_nil _ _ _ _) H36 a Hin).
Qed.

(** I1: a private or a guest-code frame is named only by its owner's
    authorities (Model 0.2's unique_private_ownership). *)
Theorem sealed_private_owner :
  forall b s a f, sealed_ok b s = true -> In a (s_authorities s) ->
    frame_of_id s (au_frame a) = Some f ->
    (fr_class f = CPrivate \/ fr_class f = CGuestCode) ->
    fr_owner f = ODomain (au_domain a).
Proof.
  intros b s a f Hok Hin Hf Hc.
  destruct (sealed_authority_findings b s a Hok Hin) as [Hp [Hg _]].
  assert (owner_is f (au_domain a) = true) as Ho.
  { destruct Hc as [Hc|Hc].
    - unfold private_findings in Hp; rewrite Hf in Hp; cbv beta iota in Hp.
      rewrite Hc in Hp; apply app_eq_nil in Hp as [Hp _].
      exact (check_nil _ _ Hp).
    - unfold guest_code_findings in Hg; rewrite Hf in Hg; cbv beta iota in Hg.
      rewrite Hc in Hg; apply app_eq_nil in Hg as [Hg _].
      exact (check_nil _ _ Hg). }
  unfold owner_is in Ho; destruct (fr_owner f); try discriminate.
  apply N.eqb_eq in Ho; subst; reflexivity.
Qed.

(** I4: no execute on a private frame; read and execute on a guest-code
    frame. *)
Theorem sealed_private_rights :
  forall b s a f, sealed_ok b s = true -> In a (s_authorities s) ->
    frame_of_id s (au_frame a) = Some f ->
    (fr_class f = CPrivate -> has_right (au_rights a) right_execute = false) /\
    (fr_class f = CGuestCode ->
       has_right (au_rights a) right_read = true /\
       has_right (au_rights a) right_execute = true).
Proof.
  intros b s a f Hok Hin Hf.
  destruct (sealed_authority_findings b s a Hok Hin) as [Hp [Hg _]].
  split; intros Hc.
  - unfold private_findings in Hp; rewrite Hf in Hp; cbv beta iota in Hp.
    rewrite Hc in Hp; apply app_eq_nil in Hp as [_ Hp].
    apply check_nil, negb_true_iff in Hp; exact Hp.
  - unfold guest_code_findings in Hg; rewrite Hf in Hg; cbv beta iota in Hg.
    rewrite Hc in Hg; apply app_eq_nil in Hg as [_ Hg].
    apply check_nil, andb_true_iff in Hg; exact Hg.
Qed.

Corollary sealed_private_single_owner :
  forall b s a1 a2 f, sealed_ok b s = true ->
    In a1 (s_authorities s) -> In a2 (s_authorities s) ->
    frame_of_id s (au_frame a1) = Some f ->
    frame_of_id s (au_frame a2) = Some f ->
    (fr_class f = CPrivate \/ fr_class f = CGuestCode) ->
    au_domain a1 = au_domain a2.
Proof.
  intros b s a1 a2 f Hok H1 H2 Hf1 Hf2 Hc.
  pose proof (sealed_private_owner b s a1 f Hok H1 Hf1 Hc) as E1.
  pose proof (sealed_private_owner b s a2 f Hok H2 Hf2 Hc) as E2.
  rewrite E1 in E2; injection E2 as E2; exact E2.
Qed.

(** I3: an authority on a shared frame is the frame's channel's source,
    with the source's rights, or its target, with the target's (Model
    0.2's directional_channel_confinement). *)
Theorem sealed_shared_channel :
  forall b s a f, sealed_ok b s = true -> In a (s_authorities s) ->
    frame_of_id s (au_frame a) = Some f -> fr_class f = CShared ->
    exists c, channel_of_frame s (fr_id f) = Some c /\ In c (s_channels s) /\
      channel_ok b c = true /\
      ((au_domain a = ch_source c /\ au_rights a = ch_source_rights c) \/
       (au_domain a = ch_target c /\ au_rights a = ch_target_rights c)).
Proof.
  intros b s a f Hok Hin Hf Hc.
  destruct (sealed_authority_findings b s a Hok Hin) as [_ [_ Hs]].
  unfold shared_findings in Hs; rewrite Hf in Hs; cbv beta iota in Hs.
  rewrite Hc in Hs; cbv beta iota in Hs.
  destruct (channel_of_frame s (fr_id f)) as [c|] eqn:Ec; [|discriminate].
  pose proof Ec as Ec0; apply channel_of_frame_some in Ec0 as [Hcin _].
  assert (H29 : rule_29_channel_rights b s = []) by sealed_rule Hok.
  unfold rule_29_channel_rights in H29; apply check_nil in H29.
  rewrite forallb_forall in H29.
  exists c; split; [reflexivity|]; split; [exact Hcin|].
  split; [exact (H29 c Hcin)|].
  destruct (au_domain a =? ch_source c) eqn:Es.
  - left; apply N.eqb_eq in Es; apply check_nil, N.eqb_eq in Hs; auto.
  - destruct (au_domain a =? ch_target c) eqn:Et; [|discriminate].
    right; apply N.eqb_eq in Et; apply check_nil, N.eqb_eq in Hs; auto.
Qed.

(** A write right on a shared frame is its channel's source's alone. *)
Corollary sealed_shared_write_by_source :
  forall b s a f, sealed_ok b s = true -> In a (s_authorities s) ->
    frame_of_id s (au_frame a) = Some f -> fr_class f = CShared ->
    has_right (au_rights a) right_write = true ->
    exists c, channel_of_frame s (fr_id f) = Some c /\ au_domain a = ch_source c.
Proof.
  intros b s a f Hok Hin Hf Hc Hw.
  destruct (sealed_shared_channel b s a f Hok Hin Hf Hc)
    as [c [Ec [_ [Hok_c [[Hd Hr]|[Hd Hr]]]]]]; exists c; split; auto.
  unfold channel_ok in Hok_c.
  apply andb_true_iff in Hok_c as [_ Ht]; apply N.eqb_eq in Ht.
  rewrite Hr, Ht in Hw; discriminate.
Qed.

(** No two channels name one frame. *)
Theorem sealed_channel_frames_unique :
  forall b s c1 c2, sealed_ok b s = true ->
    In c1 (s_channels s) -> In c2 (s_channels s) ->
    ch_frame c1 = ch_frame c2 -> c1 = c2.
Proof.
  intros b s c1 c2 Hok H1 H2 Heq.
  assert (H30 : rule_30_channel_frames s = []) by sealed_rule Hok.
  unfold rule_30_channel_frames in H30; apply check_nil in H30.
  apply andb_true_iff in H30 as [_ Hfr].
  exact (nodup_map_same _ ch_frame (s_channels s) c1 c2
           (pairwiseb_neq_nodup _ ch_frame _ Hfr) H1 H2 Heq).
Qed.

Definition shared_frames (s : sealed) : list frame :=
  filter (fun g => class_eqb (fr_class g) CShared) (s_frames s).

(** Every shared frame has a channel: as many shared frames as channels,
    each channel's frame a distinct shared frame. *)
Theorem sealed_shared_frame_channel :
  forall b s f, sealed_ok b s = true -> In f (s_frames s) ->
    fr_class f = CShared ->
    exists c, In c (s_channels s) /\ ch_frame c = fr_id f /\
              channel_of_frame s (fr_id f) = Some c.
Proof.
  intros b s f Hok Hf Hc.
  destruct (sealed_class_counts b s Hok) as [_ [Hcount _]].
  unfold class_count, count, len in Hcount; apply Nat2N.inj in Hcount.
  assert (H30 : rule_30_channel_frames s = []) by sealed_rule Hok.
  unfold rule_30_channel_frames in H30; apply check_nil in H30.
  apply andb_true_iff in H30 as [H30 Hfr];
    apply andb_true_iff in H30 as [Hcls _].
  assert (NoDup (map ch_frame (s_channels s))) as Hnd_ch
    by exact (pairwiseb_neq_nodup _ ch_frame _ Hfr).
  assert (incl (map ch_frame (s_channels s)) (map fr_id (shared_frames s)))
    as Hincl.
  { intros k Hk; apply in_map_iff in Hk as [c [Hck Hcin]]; subst k.
    rewrite forallb_forall in Hcls; specialize (Hcls c Hcin).
    destruct (frame_has_class_some s (ch_frame c) CShared Hcls)
      as [g [Eg Hgc]].
    apply frame_of_id_some in Eg as [Hgin Hgid].
    rewrite <- Hgid; apply in_map; apply filter_In; split; [exact Hgin|].
    rewrite Hgc; reflexivity. }
  assert (length (map fr_id (shared_frames s)) <=
          length (map ch_frame (s_channels s)))%nat as Hlen.
  { unfold shared_frames; rewrite !length_map; lia. }
  pose proof (NoDup_length_incl Hnd_ch Hlen Hincl) as Hback.
  assert (In (fr_id f) (map fr_id (shared_frames s))) as Hin.
  { apply in_map; apply filter_In; split; [exact Hf | rewrite Hc; reflexivity]. }
  apply Hback in Hin; apply in_map_iff in Hin as [c [Hcf Hcin]].
  unfold channel_of_frame.
  destruct (find (fun x => ch_frame x =? fr_id f) (s_channels s))
    as [c'|] eqn:E.
  - apply find_some in E as [Hc'in Heq]; apply N.eqb_eq in Heq.
    exists c'; split; [exact Hc'in | split; [exact Heq | reflexivity]].
  - pose proof (find_none _ _ E c Hcin) as Hn; cbv beta in Hn.
    rewrite Hcf, N.eqb_refl in Hn; discriminate.
Qed.

Lemma collide_sym : forall s x y, collide s x y = collide s y x.
Proof.
  intros s x y; unfold collide.
  rewrite (N.eqb_sym (au_domain x)), (N.eqb_sym (au_frame x)).
  f_equal; f_equal; apply andb_comm.
Qed.

(** Within one VS domain, two authorities name different frames at
    disjoint GPA ranges (the validator's rule 38). *)
Theorem sealed_authorities_disjoint :
  forall b s a1 a2, sealed_ok b s = true ->
    In a1 (s_authorities s) -> In a2 (s_authorities s) -> a1 <> a2 ->
    au_domain a1 = au_domain a2 ->
    au_frame a1 <> au_frame a2 /\
    (au_gpa a1 + frame_size_of s (au_frame a1) <= au_gpa a2 \/
     au_gpa a2 + frame_size_of s (au_frame a2) <= au_gpa a1).
Proof.
  intros b s a1 a2 Hok H1 H2 Hne Hd.
  assert (H38 : rule_38_authorities_collide s = []) by sealed_rule Hok.
  unfold rule_38_authorities_collide in H38; apply check_nil in H38.
  assert (negb (collide s a1 a2) = true) as Hn.
  { apply (pairwiseb_sym_In _ (fun x y => negb (collide s x y))
             (s_authorities s)); auto.
    intros x y; cbv beta; rewrite collide_sym; reflexivity. }
  apply negb_true_iff in Hn; unfold collide in Hn.
  rewrite Hd, N.eqb_refl in Hn; simpl in Hn.
  apply orb_false_iff in Hn as [Hf Ho].
  apply N.eqb_neq in Hf; split; [exact Hf|].
  apply andb_false_iff in Ho as [Ho|Ho]; apply N.ltb_ge in Ho; lia.
Qed.

(** Each VS domain has exactly one guest-code authority (M17-R3: the
    bindings complete). *)
Theorem sealed_one_guest_code :
  forall b s d, sealed_ok b s = true -> In d (s_domains s) ->
    guest_code_authorities s (vd_id d) = 1.
Proof.
  intros b s d Hok Hd.
  assert (H39 : rule_39_authority_counts s = []) by sealed_rule Hok.
  unfold rule_39_authority_counts in H39; apply check_nil in H39.
  apply andb_true_iff in H39 as [H39 _]; rewrite forallb_forall in H39.
  apply N.eqb_eq; exact (H39 d Hd).
Qed.

(** * The sealed state's VS domains *)

Lemma vsdomains_differ_sym :
  forall x y, vsdomains_differ x y = vsdomains_differ y x.
Proof.
  intros x y; unfold vsdomains_differ.
  rewrite (N.eqb_sym (vd_vcpu x)), (N.eqb_sym (vd_vmid x)),
    (N.eqb_sym (vd_hart x)), (N.eqb_sym (vd_root_id x)),
    (N.eqb_sym (vd_root_frame x)), (N.eqb_sym (vd_stack_frame x)),
    (N.eqb_sym (vd_saved_id x)), (N.eqb_sym (vd_saved_frame x)).
  reflexivity.
Qed.

(** The VS domains' IDs are 1 to [b_domains], in order. *)
Theorem sealed_domain_ids :
  forall b s, sealed_ok b s = true ->
    map vd_id (s_domains s) = domain_ids (b_domains b).
Proof.
  intros b s Hok.
  assert (H26 : rule_26_domain_ids b s = []) by sealed_rule Hok.
  unfold rule_26_domain_ids in H26; apply check_nil in H26.
  apply nlist_eqb_eq; exact H26.
Qed.

(** M17-R6, the binding: each sealed VS domain meets every condition of
    the validator's rule 27, rule 16 of the sealed state: a nonzero vCPU,
    root ID, root frame, VMID, stack frame, saved state's ID, and saved
    state's frame; a VMID below the profile's limit; a hart that is not
    the control hart; a console grant of 0 or 1; and its root, stack, and
    saved state frames of the classes root table, trusted stack, and saved
    state. *)
Theorem sealed_domain_binding :
  forall b s d, sealed_ok b s = true -> In d (s_domains s) ->
    vd_vcpu d <> 0 /\ vd_root_id d <> 0 /\ vd_root_frame d <> 0 /\
    0 < vd_vmid d < b_vmid_limit b /\ vd_stack_frame d <> 0 /\
    vd_saved_id d <> 0 /\ vd_saved_frame d <> 0 /\
    vd_hart d <> s_hart_id s /\ vd_console d <= 1 /\
    frame_has_class s (vd_root_frame d) CRootTable = true /\
    frame_has_class s (vd_stack_frame d) CTrustedStack = true /\
    frame_has_class s (vd_saved_frame d) CSavedState = true.
Proof.
  intros b s d Hok Hin.
  assert (H27 : rule_27_domain_binding b s = []) by sealed_rule Hok.
  unfold rule_27_domain_binding in H27; apply check_nil in H27.
  rewrite forallb_forall in H27; specialize (H27 d Hin).
  unfold vsdomain_ok in H27.
  repeat (apply andb_true_iff in H27 as [H27 ?]).
  repeat match goal with
         | Hx : negb (_ =? _) = true |- _ => apply negb_true_iff, N.eqb_neq in Hx
         | Hx : (_ <? _) = true |- _ => apply N.ltb_lt in Hx
         | Hx : (_ <=? _) = true |- _ => apply N.leb_le in Hx
         end.
  repeat split; try assumption; try lia;
    eapply sealed_frame_id_nonzero; eassumption.
Qed.

(** Any two sealed VS domains differ in each of the eight parts of the
    validator's rule 28: vCPU, VMID, hart, root ID, root frame, stack
    frame, saved state's ID, and saved state's frame (each VS domain's
    saved state is its own: Model 0.2's saved_state_separation, narrowed as
    the page's 4.4 names it). *)
Theorem sealed_domains_differ :
  forall b s d1 d2, sealed_ok b s = true ->
    In d1 (s_domains s) -> In d2 (s_domains s) -> d1 <> d2 ->
    vd_vcpu d1 <> vd_vcpu d2 /\ vd_vmid d1 <> vd_vmid d2 /\
    vd_hart d1 <> vd_hart d2 /\ vd_root_id d1 <> vd_root_id d2 /\
    vd_root_frame d1 <> vd_root_frame d2 /\
    vd_stack_frame d1 <> vd_stack_frame d2 /\
    vd_saved_id d1 <> vd_saved_id d2 /\
    vd_saved_frame d1 <> vd_saved_frame d2.
Proof.
  intros b s d1 d2 Hok H1 H2 Hne.
  assert (H28 : rule_28_domains_differ s = []) by sealed_rule Hok.
  unfold rule_28_domains_differ in H28; apply check_nil in H28.
  pose proof (pairwiseb_sym_In _ vsdomains_differ (s_domains s) d1 d2
                vsdomains_differ_sym H28 H1 H2 Hne) as Hd.
  unfold vsdomains_differ in Hd.
  repeat (apply andb_true_iff in Hd as [Hd ?]).
  repeat match goal with
         | Hx : negb (_ =? _) = true |- _ => apply negb_true_iff, N.eqb_neq in Hx
         end.
  repeat split; assumption.
Qed.

(** * The validator's obligations, for every input *)

(** An accepted input's parts: its sorted input has no finding, its sealed
    state is built from it, and that state passes every check. *)
Lemma accepted_parts :
  forall b inv p s, validate b inv p = Accepted s ->
    raw_findings b (sort_inventory inv) (sort_proposal p) = [] /\
    s = seal_of (sort_inventory inv) (sort_proposal p) /\
    sealed_ok b s = true.
Proof.
  intros b inv p s H.
  destruct (validate_accepted_raw b inv p s H) as [Hraw Hs].
  exact (conj Hraw (conj Hs (validate_accepted_sealed_ok b inv p s H))).
Qed.

(** I8: an accepted proposal publishes no root, mapping, or active binding
    (Model 0.2's accepted_proposal_has_no_direct_authority). *)
Theorem validate_published_zero :
  forall b inv p s, validate b inv p = Accepted s ->
    pr_published_roots p = 0 /\ pr_published_mappings p = 0 /\
    pr_published_active p = 0.
Proof.
  intros b inv p s H.
  destruct (accepted_parts b inv p s H) as [Hraw _].
  assert (H9 : rule_09_published_zero (sort_proposal p) = []) by raw_rule Hraw.
  unfold rule_09_published_zero in H9; apply check_nil in H9.
  cbn [sort_proposal pr_published_roots pr_published_mappings
       pr_published_active] in H9.
  apply andb_true_iff in H9 as [H9 H3]; apply andb_true_iff in H9 as [H1 H2].
  apply N.eqb_eq in H1; apply N.eqb_eq in H2; apply N.eqb_eq in H3.
  repeat split; assumption.
Qed.

(** I8: the sealed authorities are exactly the proposal's authority
    requests (Model 0.2's accepted_proposal_has_no_direct_authority). *)
Theorem validate_authorities_from_proposal :
  forall b inv p s a, validate b inv p = Accepted s ->
    In a (s_authorities s) <->
    exists r, In r (pr_authorities p) /\ a = authority_of r.
Proof.
  intros b inv p s a H.
  destruct (accepted_parts b inv p s H) as [_ [Hs _]]; subst s.
  cbn [seal_of seal_with s_authorities sort_proposal pr_authorities].
  rewrite in_map_iff; split.
  - intros [r [Hr Hin]]; exists r; split;
      [exact (proj1 (isort_In _ ar_ltb _ r) Hin) | symmetry; exact Hr].
  - intros [r [Hin Hr]]; exists r; split;
      [symmetry; exact Hr | exact (proj2 (isort_In _ ar_ltb _ r) Hin)].
Qed.

(** Each sealed frame is a sorted request's, which names an inventory
    resource with its base and size. *)
Lemma accepted_frame_request :
  forall b inv p s f, validate b inv p = Accepted s -> In f (s_frames s) ->
    exists q r, In q (pr_resources (sort_proposal p)) /\
      f = frame_of_request q /\
      find_resource (sort_inventory inv) (rq_resource q) = Some r /\
      rq_base q = res_base r /\ rq_size q = res_size r.
Proof.
  intros b inv p s f H Hf.
  destruct (accepted_parts b inv p s H) as [Hraw [Hs _]]; subst s.
  assert (H11 : rule_11_request_resource (sort_inventory inv)
                  (sort_proposal p) = []) by raw_rule Hraw.
  unfold rule_11_request_resource in H11; apply check_nil in H11.
  rewrite forallb_forall in H11.
  change (In f (map frame_of_request (pr_resources (sort_proposal p)))) in Hf.
  apply in_map_iff in Hf as [q [Hq Hqin]].
  specialize (H11 q Hqin); unfold request_matches in H11.
  destruct (find_resource (sort_inventory inv) (rq_resource q)) as [r|] eqn:Er;
    [|discriminate].
  apply andb_true_iff in H11 as [Hb Hsz].
  apply N.eqb_eq in Hb; apply N.eqb_eq in Hsz.
  exists q, r; split; [exact Hqin|]; split; [symmetry; exact Hq|].
  split; [exact Er|]; split; assumption.
Qed.

Lemma frame_of_request_parts :
  forall q,
    fr_id (frame_of_request q) = rq_resource q /\
    fr_base (frame_of_request q) = rq_base q /\
    fr_size (frame_of_request q) = rq_size q /\
    fr_class (frame_of_request q) = class_of_code (rq_class q).
Proof. intros q; repeat split. Qed.

Lemma sorted_inventory_unique :
  forall b inv p r1 r2,
    raw_findings b (sort_inventory inv) (sort_proposal p) = [] ->
    In r1 (inv_resources (sort_inventory inv)) ->
    In r2 (inv_resources (sort_inventory inv)) -> res_id r1 = res_id r2 ->
    r1 = r2.
Proof.
  intros b inv p r1 r2 Hraw H1 H2 Heq.
  assert (H4 : rule_04_resource_ids (sort_inventory inv) = []) by raw_rule Hraw.
  unfold rule_04_resource_ids in H4; apply check_nil in H4.
  apply (nodup_map_same _ res_id (inv_resources (sort_inventory inv))); auto.
  apply sorted_keys_nodup, pairwiseb_strongly_sorted; exact H4.
Qed.

(** Inventory closure (Model 0.2's validation_success_inventory_closure):
    every sealed frame is an inventory resource, with its base and size,
    and every resource is a frame. *)
Theorem validate_inventory_closure :
  forall b inv p s, validate b inv p = Accepted s ->
    (forall f, In f (s_frames s) ->
       exists r, In r (inv_resources inv) /\ res_id r = fr_id f /\
                 res_base r = fr_base f /\ res_size r = fr_size f) /\
    (forall r, In r (inv_resources inv) ->
       exists f, In f (s_frames s) /\ fr_id f = res_id r /\
                 fr_base f = res_base r /\ fr_size f = res_size r).
Proof.
  intros b inv p s H; split.
  - intros f Hf.
    destruct (accepted_frame_request b inv p s f H Hf)
      as [q [r [_ [Hfq [Hr [Hb Hsz]]]]]].
    apply find_resource_some in Hr as [Hrin Hid].
    destruct (frame_of_request_parts q) as [Fi [Fb [Fs _]]].
    subst f; exists r; split.
    + exact (proj1 (isort_In _ res_ltb (inv_resources inv) r) Hrin).
    + rewrite Fi, Fb, Fs; repeat split; congruence.
  - intros r Hr.
    destruct (accepted_parts b inv p s H) as [Hraw [Hs _]].
    assert (Hr' : In r (inv_resources (sort_inventory inv)))
      by exact (proj2 (isort_In _ res_ltb (inv_resources inv) r) Hr).
    assert (H13 : rule_13_inventory_requested (sort_inventory inv)
                    (sort_proposal p) = []) by raw_rule Hraw.
    assert (H11 : rule_11_request_resource (sort_inventory inv)
                    (sort_proposal p) = []) by raw_rule Hraw.
    unfold rule_13_inventory_requested in H13; apply check_nil in H13.
    rewrite forallb_forall in H13; specialize (H13 r Hr').
    destruct (find_request (sort_proposal p) (res_id r)) as [q|] eqn:Eq;
      [|discriminate].
    apply find_request_some in Eq as [Hqin Hqid].
    unfold rule_11_request_resource in H11; apply check_nil in H11.
    rewrite forallb_forall in H11; specialize (H11 q Hqin).
    unfold request_matches in H11.
    destruct (find_resource (sort_inventory inv) (rq_resource q))
      as [r'|] eqn:Er'; [|discriminate].
    apply find_resource_some in Er' as [Hr'in Hid'].
    assert (r' = r) as E
      by exact (sorted_inventory_unique b inv p r' r Hraw Hr'in Hr'
                  (eq_trans Hid' Hqid)).
    subst r'.
    apply andb_true_iff in H11 as [Hb Hsz].
    apply N.eqb_eq in Hb; apply N.eqb_eq in Hsz.
    destruct (frame_of_request_parts q) as [Fi [Fb [Fs _]]].
    exists (frame_of_request q); split.
    + subst s; change (In (frame_of_request q)
                         (map frame_of_request
                            (pr_resources (sort_proposal p)))).
      apply in_map; exact Hqin.
    + rewrite Fi, Fb, Fs; repeat split; assumption.
Qed.

Lemma class_of_code_monitor :
  forall k, 1 <= k -> k <= kind_saved_state ->
    monitor_class (class_of_code k) = true /\ class_code (class_of_code k) = k.
Proof.
  intros k H1 H2; unfold kind_saved_state in H2.
  assert (k = 1 \/ k = 2 \/ k = 3 \/ k = 4 \/ k = 5) as Hk by lia.
  destruct Hk as [->|[->|[->|[->| ->]]]]; split; reflexivity.
Qed.

Lemma frame_of_request_monitor :
  forall q, monitor_class (class_of_code (rq_class q)) = true ->
    fr_owner (frame_of_request q) = OMonitor.
Proof.
  intros q H; unfold frame_of_request; cbv zeta; simpl.
  destruct (class_of_code (rq_class q)); simpl in *; try discriminate;
    reflexivity.
Qed.

(** I1, I2: a resource of one of the monitor's five kinds is sealed as a
    frame of the monitor's class of that kind, owned by the monitor. *)
Theorem validate_monitor_resources :
  forall b inv p s r f, validate b inv p = Accepted s ->
    In r (inv_resources inv) -> In f (s_frames s) -> fr_id f = res_id r ->
    res_kind r <= kind_saved_state ->
    monitor_class (fr_class f) = true /\
    class_code (fr_class f) = res_kind r /\ fr_owner f = OMonitor.
Proof.
  intros b inv p s r f H Hr Hf Hid Hk.
  destruct (accepted_parts b inv p s H) as [Hraw _].
  assert (Hrs : In r (inv_resources (sort_inventory inv)))
    by exact (proj2 (isort_In _ res_ltb (inv_resources inv) r) Hr).
  destruct (accepted_frame_request b inv p s f H Hf)
    as [q [r' [Hq [Hfq [Hr' _]]]]].
  pose proof Hr' as Hr'0; apply find_resource_some in Hr'0 as [Hr'in Hid'].
  assert (r' = r) as E.
  { apply (sorted_inventory_unique b inv p r' r Hraw Hr'in Hrs).
    rewrite Hid', <- Hid, Hfq; reflexivity. }
  subst r' f.
  assert (H3 : rule_03_resource_shape b (sort_inventory inv) = [])
    by raw_rule Hraw.
  unfold rule_03_resource_shape in H3; apply check_nil in H3.
  rewrite forallb_forall in H3; specialize (H3 r Hrs).
  unfold resource_shape_ok in H3.
  apply andb_true_iff in H3 as [H3 _]; apply andb_true_iff in H3 as [_ Hlo].
  apply N.leb_le in Hlo.
  assert (H12 : rule_12_request_class b (sort_inventory inv)
                  (sort_proposal p) = []) by raw_rule Hraw.
  unfold rule_12_request_class in H12.
  pose proof (proj1 (flat_map_nil _ _ _ _) H12 q Hq) as Hc.
  unfold request_class_findings in Hc; rewrite Hr' in Hc; cbv beta iota in Hc.
  assert (fixed_kind (res_kind r) = true) as Hfix.
  { unfold fixed_kind; apply andb_true_iff; split; apply N.leb_le; assumption. }
  rewrite Hfix in Hc; apply check_nil in Hc.
  apply andb_true_iff in Hc as [Hcl _]; apply N.eqb_eq in Hcl.
  destruct (class_of_code_monitor (res_kind r) Hlo Hk) as [Hm Hcode].
  destruct (frame_of_request_parts q) as [_ [_ [_ Fc]]].
  rewrite Fc, Hcl; split; [exact Hm|]; split; [exact Hcode|].
  apply frame_of_request_monitor; rewrite Hcl; exact Hm.
Qed.

(** I6: a refused input publishes nothing: its verdict carries at least one
    finding and no sealed state (the validation half of Model 0.2's
    failed_validation_no_publication; Model03Machine.v has its phases). *)
Theorem refused_publishes_nothing :
  forall b inv p fs, validate b inv p = Refused fs ->
    fs <> [] /\ forall s, validate b inv p <> Accepted s.
Proof.
  intros b inv p fs H; split.
  - exact (validate_refused_nonempty b inv p fs H).
  - intros s Hs; rewrite H in Hs; discriminate.
Qed.
