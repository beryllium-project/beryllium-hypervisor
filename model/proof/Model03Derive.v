(* SPDX-License-Identifier: GPL-3.0-only *)
(*
 * Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
 *)

(*
 * Purpose: Architecture Model 0.3's derivation and access check (MVP M17;
 * planning/architecture-model-0.3.md, 4.4, the rows "The derivation and
 * the access check"). The derivation is the accepted be_derive_enforcement
 * as the port's counted rules widen it: nothing unless the sealed state
 * passes every check of the sealed state; then, for each VS domain in
 * order, a root image with the VS domain's binding, its hart and console
 * grant among it, and a mapping for each of its authorities, in their
 * canonical order; nothing if a root would hold more mappings than the
 * profile's bound. It reads the sealed state alone. The C's check of the
 * derived state (be_check_enforcement) has no definition here: its
 * properties are the statements below.
 *
 * The access check of a VS domain answers from its derived root: the
 * mapping whose GPA range holds the address, if the mapping's rights allow
 * the kind, read as Model 0.2's rights record ([rights_of],
 * [rights_allow_bridge]); the host address is the frame's base plus the
 * offset. Every statement is about the abstract model, for every sealed
 * state or every derivation of one, whatever the bounds, with no case
 * analysis over a scenario's objects.
 *)

From Stdlib Require Import Bool List NArith Lia.
From Stdlib Require Import Sorting.Sorted.
Require Import Model03List Model03Repr Model03Validate Model03Sound.
Require Model.
Import ListNotations.
Local Open Scope N_scope.

(** * The derived enforcement state *)

(** A mapping (struct be_mapping_desc). *)
Record mapping := mk_mapping { mp_gpa : N; mp_frame : N; mp_rights : N }.

(** A VS domain's root image (struct be_root_image), in its fields' order:
    its binding, then its mappings. *)
Record root_image := mk_root_image {
  ri_root_id : N; ri_root_frame : N; ri_domain : N; ri_vcpu : N;
  ri_vmid : N; ri_stack_frame : N; ri_saved_id : N; ri_saved_frame : N;
  ri_hart : N; ri_console : N; ri_mappings : list mapping
}.

(** The derived state (struct be_enforcement_state): the sealed state's
    identity, and a root for each VS domain. *)
Record enforcement := mk_enforcement {
  en_identity : N; en_roots : list root_image
}.

Definition mapping_of (a : authority) : mapping :=
  mk_mapping (au_gpa a) (au_frame a) (au_rights a).

(** A VS domain's authorities, in their canonical order. *)
Definition domain_authorities (s : sealed) (d : N) : list authority :=
  filter (fun a => au_domain a =? d) (s_authorities s).

(** A VS domain's root image: its binding, its hart and its console grant
    among it, and a mapping for each of its authorities. *)
(* reads: virt/be/manifest.c:be_derive_enforcement *)
(* port: mvp/tools/port.py:virt/be/manifest.c:derive-hart *)
(* port: mvp/tools/port.py:virt/be/manifest.c:derive-console *)
Definition root_of (s : sealed) (d : vsdomain) : root_image :=
  mk_root_image (vd_root_id d) (vd_root_frame d) (vd_id d) (vd_vcpu d)
    (vd_vmid d) (vd_stack_frame d) (vd_saved_id d) (vd_saved_frame d)
    (vd_hart d) (vd_console d)
    (map mapping_of (domain_authorities s (vd_id d))).

(** The derivation: nothing unless the sealed state passes every check;
    a root for each VS domain, in order; nothing if a root would hold more
    mappings than the profile's bound (the C's INCOMPLETE). *)
(* reads: virt/be/manifest.c:be_derive_enforcement *)
Definition derive (b : bounds) (s : sealed) : option enforcement :=
  if sealed_ok b s then
    let roots := map (root_of s) (s_domains s) in
    if forallb (fun r => len (ri_mappings r) <=? b_max_mappings b) roots
    then Some (mk_enforcement (s_identity s) roots) else None
  else None.

(** A derivation is of a sealed state that passes every check, carries its
    identity, and holds one root for each of its VS domains, in order. *)
Lemma derive_some :
  forall b s e, derive b s = Some e ->
    sealed_ok b s = true /\ en_identity e = s_identity s /\
    en_roots e = map (root_of s) (s_domains s).
Proof.
  unfold derive; intros b s e H.
  destruct (sealed_ok b s) eqn:Hok; [|discriminate]; cbv zeta in H.
  destruct (forallb (fun r => len (ri_mappings r) <=? b_max_mappings b)
              (map (root_of s) (s_domains s))); [|discriminate].
  injection H as H; subst e; simpl; auto.
Qed.

(** * The derivation's room *)

Lemma triple_irrefl :
  forall (A : Type) (key : A -> N * N * N) (a : A), triple_ltb key a a = false.
Proof.
  intros A key a; destruct (triple_ltb key a a) eqn:E; [|reflexivity].
  pose proof (triple_ltb_asym A key a a E) as H; rewrite E in H; discriminate.
Qed.

Lemma strongly_sorted_nodup :
  forall (A : Type) (ltb : A -> A -> bool) (l : list A),
    (forall a, ltb a a = false) ->
    StronglySorted (fun a b => ltb a b = true) l -> NoDup l.
Proof.
  intros A ltb l Hirr; induction l as [|x r IH]; intros H.
  - constructor.
  - apply StronglySorted_inv in H as [Hr Hx]; rewrite Forall_forall in Hx.
    constructor; [|exact (IH Hr)].
    intros Hin; specialize (Hx x Hin); rewrite Hirr in Hx; discriminate.
Qed.

Lemma nodup_map_distinct :
  forall (A B : Type) (key : A -> B) (l : list A),
    NoDup l -> (forall x y, In x l -> In y l -> x <> y -> key x <> key y) ->
    NoDup (map key l).
Proof.
  intros A B key l; induction l as [|x r IH]; simpl; intros Hnd Hd.
  - constructor.
  - inversion Hnd as [|x' r' Hnot Hnd' Heq]; subst.
    constructor.
    + intros Hin; apply in_map_iff in Hin as [y [Hy Hyin]].
      assert (x <> y) as Hne by (intros E; subst; contradiction).
      exact (Hd x y (or_introl eq_refl) (or_intror Hyin) Hne (eq_sym Hy)).
    + apply IH; [exact Hnd'|]; intros u v Hu Hv Huv.
      apply Hd; [right; exact Hu | right; exact Hv | exact Huv].
Qed.

Definition nonmonitor (f : frame) : bool := negb (monitor_class (fr_class f)).

Lemma length_filter_nonmonitor :
  forall l : list frame,
    length (filter nonmonitor l) =
    (length (filter (fun f => class_eqb (fr_class f) CPrivate) l) +
     length (filter (fun f => class_eqb (fr_class f) CShared) l) +
     length (filter (fun f => class_eqb (fr_class f) CGuestCode) l))%nat.
Proof.
  induction l as [|f r IH]; [reflexivity|].
  simpl; unfold nonmonitor in *.
  destruct (fr_class f); simpl; rewrite IH; lia.
Qed.

(** A VS domain's authorities name distinct frames, none of a monitor
    class; a sealed state has at most 2n + c such frames. *)
Lemma domain_authorities_bound :
  forall b s d, sealed_ok b s = true ->
    (length (domain_authorities s d) <=
     2 * N.to_nat (b_domains b) + N.to_nat (b_max_channels b))%nat.
Proof.
  intros b s d Hok.
  assert (H31 : rule_31_authority_order s = []) by sealed_rule Hok.
  unfold rule_31_authority_order in H31; apply check_nil in H31.
  assert (NoDup (s_authorities s)) as Hnd.
  { apply (strongly_sorted_nodup _ (triple_ltb au_key));
      [apply triple_irrefl|].
    apply pairwiseb_strongly_sorted; exact H31. }
  assert (NoDup (map au_frame (domain_authorities s d))) as Hndf.
  { apply nodup_map_distinct; [apply NoDup_filter; exact Hnd|].
    intros x y Hx Hy Hne; unfold domain_authorities in Hx, Hy.
    apply filter_In in Hx as [Hx Hdx]; apply filter_In in Hy as [Hy Hdy].
    cbv beta in Hdx, Hdy; apply N.eqb_eq in Hdx; apply N.eqb_eq in Hdy.
    exact (proj1 (sealed_authorities_disjoint b s x y Hok Hx Hy Hne
                    (eq_trans Hdx (eq_sym Hdy)))). }
  assert (incl (map au_frame (domain_authorities s d))
            (map fr_id (filter nonmonitor (s_frames s)))) as Hincl.
  { intros k Hk; apply in_map_iff in Hk as [a [Hak Ha]]; subst k.
    unfold domain_authorities in Ha; apply filter_In in Ha as [Ha _].
    destruct (sealed_monitor_exclusion b s a Hok Ha) as [f [Hf Hm]].
    apply frame_of_id_some in Hf as [Hfin Hfid].
    rewrite <- Hfid; apply in_map; apply filter_In; split; [exact Hfin|].
    unfold nonmonitor; rewrite Hm; reflexivity. }
  pose proof (NoDup_incl_length Hndf Hincl) as Hlen.
  rewrite !length_map, length_filter_nonmonitor in Hlen.
  destruct (sealed_class_counts b s Hok) as [Hpr [Hsh [Hgc Hch]]].
  unfold class_count, count, len in Hpr, Hsh, Hgc, Hch.
  lia.
Qed.

(** The derivation exists for every sealed state that passes every check,
    when 2n + c is at most the bound on mappings (the MVP's profile: 7 and
    8): the page's 4.4, narrowing 4. *)
Theorem derive_total :
  forall b s, sealed_ok b s = true ->
    2 * b_domains b + b_max_channels b <= b_max_mappings b ->
    exists e, derive b s = Some e.
Proof.
  intros b s Hok Hb; unfold derive; rewrite Hok; cbv zeta.
  assert (forallb (fun r => len (ri_mappings r) <=? b_max_mappings b)
            (map (root_of s) (s_domains s)) = true) as Hall.
  { apply forallb_forall; intros r Hr.
    apply in_map_iff in Hr as [d [Hrd Hd]]; subst r.
    apply N.leb_le; unfold len; simpl; rewrite length_map.
    pose proof (domain_authorities_bound b s (vd_id d) Hok) as Hle.
    lia. }
  rewrite Hall; eexists; reflexivity.
Qed.

(** * Each VS domain's root *)

(** The root of the VS domain whose ID is [d]. *)
Definition root_of_domain (e : enforcement) (d : N) : option root_image :=
  find (fun r => ri_domain r =? d) (en_roots e).

Lemma domain_ids_nodup : forall n, NoDup (domain_ids n).
Proof.
  intros n; unfold domain_ids.
  apply nodup_map_distinct; [apply seq_NoDup|].
  intros x y _ _ Hne E; apply Hne; apply Nat2N.inj; exact E.
Qed.

Lemma sealed_domain_unique :
  forall b s d1 d2, sealed_ok b s = true ->
    In d1 (s_domains s) -> In d2 (s_domains s) -> vd_id d1 = vd_id d2 ->
    d1 = d2.
Proof.
  intros b s d1 d2 Hok H1 H2 E.
  apply (nodup_map_same _ vd_id (s_domains s)); auto.
  rewrite (sealed_domain_ids b s Hok); apply domain_ids_nodup.
Qed.

(** A valid VS domain's ID is a sealed VS domain's. *)
Lemma domain_of_valid :
  forall b s x, sealed_ok b s = true -> domain_valid b x = true ->
    exists d, In d (s_domains s) /\ vd_id d = x.
Proof.
  intros b s x Hok Hx.
  pose proof (sealed_domain_ids b s Hok) as Hids.
  assert (In x (domain_ids (b_domains b))) as Hin.
  { unfold domain_valid in Hx; apply andb_true_iff in Hx as [H1 H2].
    apply N.leb_le in H1; apply N.leb_le in H2.
    unfold domain_ids; apply in_map_iff; exists (N.to_nat x); split;
      [apply N2Nat.id|].
    apply in_seq; lia. }
  rewrite <- Hids in Hin; apply in_map_iff in Hin as [d [Hd Hdin]].
  exists d; split; assumption.
Qed.

(** Each VS domain's root is found by its ID, and is the root image of its
    binding (Model 0.2's derived_root_soundness, its root half). *)
Theorem derived_root_binding :
  forall b s e d, derive b s = Some e -> In d (s_domains s) ->
    root_of_domain e (vd_id d) = Some (root_of s d).
Proof.
  intros b s e d H Hd.
  destruct (derive_some b s e H) as [Hok [_ Hroots]].
  unfold root_of_domain; rewrite Hroots.
  destruct (find (fun r => ri_domain r =? vd_id d)
              (map (root_of s) (s_domains s))) as [r|] eqn:E.
  - apply find_some in E as [Hr Heq]; apply N.eqb_eq in Heq.
    apply in_map_iff in Hr as [d' [Hrd Hd']]; subst r.
    simpl in Heq.
    rewrite (sealed_domain_unique b s d' d Hok Hd' Hd Heq); reflexivity.
  - pose proof (find_none _ _ E (root_of s d) (in_map _ _ _ Hd)) as Hn.
    cbv beta in Hn; simpl in Hn; rewrite N.eqb_refl in Hn; discriminate.
Qed.

(** A VS domain's root carries its binding: its ID, root ID and root
    frame, VMID, hart, vCPU, stack frame, saved state's ID and frame, and
    console grant. *)
Theorem derived_root_fields :
  forall s d,
    ri_domain (root_of s d) = vd_id d /\
    ri_root_id (root_of s d) = vd_root_id d /\
    ri_root_frame (root_of s d) = vd_root_frame d /\
    ri_vmid (root_of s d) = vd_vmid d /\ ri_hart (root_of s d) = vd_hart d /\
    ri_vcpu (root_of s d) = vd_vcpu d /\
    ri_stack_frame (root_of s d) = vd_stack_frame d /\
    ri_saved_id (root_of s d) = vd_saved_id d /\
    ri_saved_frame (root_of s d) = vd_saved_frame d /\
    ri_console (root_of s d) = vd_console d.
Proof. intros s d; repeat split. Qed.

(** I3, I4: a mapping is in a VS domain's root exactly when an authority of
    that VS domain gives it, with its GPA, frame, and rights (Model 0.2's
    derived_root_soundness and derived_rights_bounded: the rights are
    equal). *)
Theorem derived_mappings_iff :
  forall s d m,
    In m (ri_mappings (root_of s d)) <->
    exists a, In a (s_authorities s) /\ au_domain a = vd_id d /\
              m = mapping_of a.
Proof.
  intros s d m; simpl; unfold domain_authorities; rewrite in_map_iff; split.
  - intros [a [Hm Ha]]; apply filter_In in Ha as [Ha Hd]; cbv beta in Hd.
    apply N.eqb_eq in Hd.
    exists a; split; [exact Ha|]; split; [exact Hd | symmetry; exact Hm].
  - intros [a [Ha [Hd Hm]]]; exists a; split; [symmetry; exact Hm|].
    apply filter_In; split; [exact Ha | cbv beta; apply N.eqb_eq; exact Hd].
Qed.

(** The mappings of a VS domain's root in a derivation; none if the
    derivation has no root for that ID. *)
Definition domain_mappings (e : enforcement) (d : N) : list mapping :=
  match root_of_domain e d with Some r => ri_mappings r | None => [] end.

Lemma domain_mappings_of :
  forall b s e d, derive b s = Some e -> In d (s_domains s) ->
    domain_mappings e (vd_id d) = ri_mappings (root_of s d).
Proof.
  intros b s e d He Hd; unfold domain_mappings.
  rewrite (derived_root_binding b s e d He Hd); reflexivity.
Qed.

(** In a derivation, the mappings of the VS domain whose ID is [d] are
    exactly its authorities'. *)
Lemma domain_mappings_iff :
  forall b s e d m, derive b s = Some e ->
    In m (domain_mappings e d) <->
    exists a, In a (s_authorities s) /\ au_domain a = d /\ m = mapping_of a.
Proof.
  intros b s e d m He; destruct (derive_some b s e He) as [Hok [_ Hroots]].
  split.
  - intros Hm; unfold domain_mappings in Hm.
    destruct (root_of_domain e d) as [r|] eqn:Er; [|destruct Hm].
    unfold root_of_domain in Er; rewrite Hroots in Er.
    apply find_some in Er as [Hr Hrd]; apply N.eqb_eq in Hrd.
    apply in_map_iff in Hr as [d' [Hrd' Hd']]; subst r.
    simpl in Hrd.
    apply (proj1 (derived_mappings_iff s d' m)) in Hm as [a [Ha [Had Hma]]].
    exists a; split; [exact Ha|]; split; [congruence | exact Hma].
  - intros [a [Ha [Had Hma]]].
    destruct (sealed_authority_rights b s a Hok Ha) as [Hdv _].
    destruct (domain_of_valid b s (au_domain a) Hok Hdv) as [d' [Hd' Hid]].
    rewrite <- Had, <- Hid, (domain_mappings_of b s e d' He Hd').
    apply (proj2 (derived_mappings_iff s d' m)).
    exists a; split; [exact Ha|]; split; [congruence | exact Hma].
Qed.

(** * The checks of the derived state, by name *)

(** Each check that the ported be_check_enforcement makes of a derived
    state holds of every derivation of a sealed state. The binding of each
    root and its mappings' equality with its VS domain's authorities are
    [derived_root_binding], [derived_root_fields], and
    [derived_mappings_iff]; the four below are the rest: the roots' count
    and order, each root's number of mappings, each mapping's GPA and
    rights, and the mappings' order. *)

(** A root for each VS domain, in the IDs' order: the C's root count, and
    each root's VS domain that of the sealed VS domain at its index. *)
Theorem derived_root_domains :
  forall b s e, derive b s = Some e ->
    map ri_domain (en_roots e) = domain_ids (b_domains b) /\
    len (en_roots e) = b_domains b.
Proof.
  intros b s e He; destruct (derive_some b s e He) as [Hok [_ Hroots]].
  rewrite Hroots; split.
  - rewrite map_map.
    change (map (fun x => ri_domain (root_of s x)) (s_domains s))
      with (map vd_id (s_domains s)).
    exact (sealed_domain_ids b s Hok).
  - assert (H21 : rule_21_sealed_counts b s = []) by sealed_rule Hok.
    unfold rule_21_sealed_counts in H21; apply check_nil in H21.
    repeat (apply andb_true_iff in H21 as [H21 _]).
    apply N.eqb_eq in H21.
    unfold len in *; rewrite length_map; exact H21.
Qed.

Lemma count_pos_In :
  forall (A : Type) (f : A -> bool) (l : list A),
    count f l <> 0 -> exists x, In x l /\ f x = true.
Proof.
  intros A f l H; unfold count in H.
  destruct (filter f l) as [|x r] eqn:E; [exfalso; apply H; reflexivity|].
  assert (In x (filter f l)) as Hx by (rewrite E; left; reflexivity).
  apply filter_In in Hx; exists x; exact Hx.
Qed.

(** Each root holds at least one mapping, its VS domain's guest-code
    window (rule 39), and at most the profile's bound. *)
Theorem derived_root_mapping_count :
  forall b s e r, derive b s = Some e -> In r (en_roots e) ->
    1 <= len (ri_mappings r) <= b_max_mappings b.
Proof.
  intros b s e r He Hr.
  pose proof He as He0; unfold derive in He0.
  destruct (sealed_ok b s) eqn:Hok; [|discriminate]; cbv zeta in He0.
  destruct (forallb (fun r => len (ri_mappings r) <=? b_max_mappings b)
              (map (root_of s) (s_domains s))) eqn:Hall; [|discriminate].
  injection He0 as He0; subst e; simpl in Hr.
  rewrite forallb_forall in Hall; pose proof (Hall r Hr) as Hle.
  apply N.leb_le in Hle; split; [|exact Hle].
  apply in_map_iff in Hr as [d [Hrd Hd]]; subst r.
  assert (Hne : guest_code_authorities s (vd_id d) <> 0)
    by (rewrite (sealed_one_guest_code b s d Hok Hd); discriminate).
  unfold guest_code_authorities in Hne.
  apply count_pos_In in Hne as [a [Ha Hfa]].
  apply andb_true_iff in Hfa as [Had _]; apply N.eqb_eq in Had.
  assert (In (mapping_of a) (ri_mappings (root_of s d))) as Hin.
  { apply (proj2 (derived_mappings_iff s d (mapping_of a))).
    exists a; split; [exact Ha|]; split; [exact Had | reflexivity]. }
  destruct (ri_mappings (root_of s d)) as [|m ms]; [destruct Hin|].
  unfold len; simpl; lia.
Qed.

(** Each mapping's GPA is page-aligned, and its rights valid (rule 33). *)
Theorem derived_mappings_aligned :
  forall b s e r m, derive b s = Some e -> In r (en_roots e) ->
    In m (ri_mappings r) ->
    N.modulo (mp_gpa m) (b_page b) = 0 /\ rights_valid (mp_rights m) = true.
Proof.
  intros b s e r m He Hr Hm.
  destruct (derive_some b s e He) as [Hok [_ Hroots]].
  rewrite Hroots in Hr; apply in_map_iff in Hr as [d [Hrd Hd]]; subst r.
  apply (proj1 (derived_mappings_iff s d m)) in Hm as [a [Ha [_ Hma]]].
  subst m.
  destruct (sealed_authority_frame b s a Hok Ha) as [f Hf].
  assert (H33 : rule_33_authority_shape b s = []) by sealed_rule Hok.
  unfold rule_33_authority_shape in H33; apply check_nil in H33.
  rewrite forallb_forall in H33; specialize (H33 a Ha).
  unfold authority_shape_ok in H33; rewrite Hf in H33.
  apply andb_true_iff in H33 as [H33 Hrv];
    apply andb_true_iff in H33 as [H33 _];
    apply andb_true_iff in H33 as [_ Hal].
  unfold aligned in Hal; apply N.eqb_eq in Hal.
  split; [exact Hal | exact Hrv].
Qed.

(** A sublist that a test keeps, mapped, is sorted by a relation that the
    map takes the list's relation to, between members that pass the
    test. *)
Lemma strongly_sorted_filter_map :
  forall (A B : Type) (R : A -> A -> Prop) (R' : B -> B -> Prop)
    (p : A -> bool) (f : A -> B) (l : list A),
    (forall x y, p x = true -> p y = true -> R x y -> R' (f x) (f y)) ->
    StronglySorted R l -> StronglySorted R' (map f (filter p l)).
Proof.
  intros A B R R' p f l Hrel; induction l as [|x r IH]; simpl; intros H.
  - constructor.
  - apply StronglySorted_inv in H as [Hr Hx]; rewrite Forall_forall in Hx.
    destruct (p x) eqn:Hp; simpl; [|exact (IH Hr)].
    constructor; [exact (IH Hr)|].
    apply Forall_forall; intros y Hy.
    apply in_map_iff in Hy as [z [Hzy Hz]]; subst y.
    apply filter_In in Hz as [Hz Hpz].
    exact (Hrel x z Hp Hpz (Hx z Hz)).
Qed.

(** A root's mappings are strictly increasing by GPA, then frame (rule
    31): each below every later one. *)
Theorem derived_mappings_ordered :
  forall b s e r, derive b s = Some e -> In r (en_roots e) ->
    StronglySorted (fun x y => mp_gpa x < mp_gpa y \/
                               (mp_gpa x = mp_gpa y /\ mp_frame x < mp_frame y))
      (ri_mappings r).
Proof.
  intros b s e r He Hr.
  destruct (derive_some b s e He) as [Hok [_ Hroots]].
  rewrite Hroots in Hr; apply in_map_iff in Hr as [d [Hrd Hd]]; subst r.
  assert (H31 : rule_31_authority_order s = []) by sealed_rule Hok.
  unfold rule_31_authority_order in H31; apply check_nil in H31.
  apply pairwiseb_strongly_sorted in H31.
  simpl; unfold domain_authorities.
  refine (strongly_sorted_filter_map _ _
            (fun x y => triple_ltb au_key x y = true) _ _ _ _ _ H31).
  intros x y Hx Hy Hxy; cbv beta in Hx, Hy, Hxy.
  apply N.eqb_eq in Hx; apply N.eqb_eq in Hy.
  unfold triple_ltb, au_key in Hxy; apply lex3_ltb_spec in Hxy.
  cbn [mapping_of mp_gpa mp_frame]; lia.
Qed.

(** * The access check *)

(** The bit of a rights mask that an access of a kind needs. *)
Definition kind_bit (k : Model.access_kind) : N :=
  match k with
  | Model.AccessRead => right_read
  | Model.AccessWrite => right_write
  | Model.AccessExecute => right_execute
  end.

(** Model 0.2's rights record of a validated rights mask. *)
Definition rights_of (r : N) : Model.rights :=
  {| Model.right_read := has_right r right_read;
     Model.right_write := has_right r right_write;
     Model.right_execute := has_right r right_execute |}.

(** The access check is stated over Model 0.2's rights: a mask allows a
    kind exactly when it holds the kind's bit. *)
Lemma rights_allow_bridge :
  forall r k, Model.rights_allow (rights_of r) k = has_right r (kind_bit k).
Proof. intros r k; destruct k; reflexivity. Qed.

(** A mapping's GPA range, of its frame's size, holds [gpa]. *)
Definition in_mapping (s : sealed) (gpa : N) (m : mapping) : bool :=
  (mp_gpa m <=? gpa) && (gpa <? mp_gpa m + frame_size_of s (mp_frame m)).

(** The access check of the VS domain whose ID is [d], at [gpa], for an
    access of kind [k]: the frame reached and the host address, or nothing,
    a refusal. *)
Definition access (s : sealed) (e : enforcement) (d gpa : N)
    (k : Model.access_kind) : option (frame * N) :=
  match find (in_mapping s gpa) (domain_mappings e d) with
  | None => None
  | Some m =>
      match frame_of_id s (mp_frame m) with
      | None => None
      | Some f =>
          if Model.rights_allow (rights_of (mp_rights m)) k
          then Some (f, fr_base f + (gpa - mp_gpa m)) else None
      end
  end.

(** I1, I4: an access that succeeds is through one authority of its VS
    domain, whose mapping is in the VS domain's root, whose GPA range holds
    the address, and whose rights allow the kind; the frame is a sealed
    frame, and the host address its base plus the offset, inside it
    (Model 0.2's mapping_soundness). *)
Theorem access_sound :
  forall b s e d gpa k f hpa, derive b s = Some e ->
    access s e d gpa k = Some (f, hpa) ->
    exists a, In a (s_authorities s) /\ au_domain a = d /\
      In (mapping_of a) (domain_mappings e d) /\
      frame_of_id s (au_frame a) = Some f /\ In f (s_frames s) /\
      au_gpa a <= gpa < au_gpa a + fr_size f /\
      hpa = fr_base f + (gpa - au_gpa a) /\
      fr_base f <= hpa < fr_base f + fr_size f /\
      Model.rights_allow (rights_of (au_rights a)) k = true.
Proof.
  intros b s e d gpa k f hpa He H; unfold access in H.
  destruct (find (in_mapping s gpa) (domain_mappings e d)) as [m|] eqn:Em;
    [|discriminate].
  destruct (frame_of_id s (mp_frame m)) as [g|] eqn:Eg; [|discriminate].
  destruct (Model.rights_allow (rights_of (mp_rights m)) k) eqn:Ek;
    [|discriminate].
  injection H as Hg Hhpa; subst g hpa.
  apply find_some in Em as [Hm Hin].
  pose proof Hm as Hm0.
  apply (proj1 (domain_mappings_iff b s e d m He)) in Hm0
    as [a [Ha [Had Hma]]].
  subst m.
  unfold in_mapping, frame_size_of in Hin; cbn [mapping_of mp_gpa mp_frame]
    in Hin, Eg, Ek.
  rewrite Eg in Hin; cbv beta iota in Hin.
  apply andb_true_iff in Hin as [Hlo Hhi].
  apply N.leb_le in Hlo; apply N.ltb_lt in Hhi.
  exists a; split; [exact Ha|]; split; [exact Had|]; split; [exact Hm|].
  split; [exact Eg|]; split; [exact (proj1 (frame_of_id_some s _ f Eg))|].
  split; [lia|]; split; [reflexivity|].
  split; [cbn [mapping_of mp_gpa]; lia | exact Ek].
Qed.

Lemma authority_eq_dec : forall x y : authority, {x = y} + {x <> y}.
Proof. decide equality; apply N.eq_dec. Qed.

(** Nothing else is reached, and nothing that a mapping gives is refused:
    the GPA ranges of one VS domain's mappings being disjoint, the mapping
    that the check finds is the one that holds the address. *)
Theorem access_complete :
  forall b s e d m gpa k f, derive b s = Some e ->
    In m (domain_mappings e d) -> frame_of_id s (mp_frame m) = Some f ->
    mp_gpa m <= gpa < mp_gpa m + fr_size f ->
    Model.rights_allow (rights_of (mp_rights m)) k = true ->
    access s e d gpa k = Some (f, fr_base f + (gpa - mp_gpa m)).
Proof.
  intros b s e d m gpa k f He Hm Hf Hr Hk.
  destruct (derive_some b s e He) as [Hok _].
  assert (in_mapping s gpa m = true) as Hin.
  { unfold in_mapping, frame_size_of; rewrite Hf; apply andb_true_iff; split;
      [apply N.leb_le | apply N.ltb_lt]; lia. }
  unfold access.
  destruct (find (in_mapping s gpa) (domain_mappings e d)) as [m'|] eqn:Em.
  - apply find_some in Em as [Hm' Hinm'].
    assert (m' = m) as E.
    { destruct (proj1 (domain_mappings_iff b s e d m He) Hm)
        as [a [Ha [Had Hma]]].
      destruct (proj1 (domain_mappings_iff b s e d m' He) Hm')
        as [a' [Ha' [Had' Hma']]].
      destruct (authority_eq_dec a' a) as [->|Hne]; [congruence|].
      exfalso.
      destruct (sealed_authorities_disjoint b s a' a Hok Ha' Ha Hne
                  (eq_trans Had' (eq_sym Had))) as [_ Hdis].
      subst m m'.
      unfold in_mapping in Hin, Hinm'; cbn [mapping_of mp_gpa mp_frame]
        in Hin, Hinm'.
      apply andb_true_iff in Hin as [Hlo Hhi].
      apply andb_true_iff in Hinm' as [Hlo' Hhi'].
      apply N.leb_le in Hlo; apply N.leb_le in Hlo'.
      apply N.ltb_lt in Hhi; apply N.ltb_lt in Hhi'.
      lia. }
    subst m'; rewrite Hf, Hk; reflexivity.
  - pose proof (find_none _ _ Em m Hm) as Hn; rewrite Hin in Hn; discriminate.
Qed.

(** I1: an access succeeds exactly when a mapping of its VS domain holds
    the GPA and allows the kind; the host address is the frame's base plus
    the offset. *)
Theorem access_iff :
  forall b s e d gpa k f hpa, derive b s = Some e ->
    access s e d gpa k = Some (f, hpa) <->
    exists m, In m (domain_mappings e d) /\
      frame_of_id s (mp_frame m) = Some f /\
      mp_gpa m <= gpa < mp_gpa m + fr_size f /\
      hpa = fr_base f + (gpa - mp_gpa m) /\
      Model.rights_allow (rights_of (mp_rights m)) k = true.
Proof.
  intros b s e d gpa k f hpa He; split.
  - intros H.
    destruct (access_sound b s e d gpa k f hpa He H)
      as [a [_ [_ [Hm [Hf [_ [Hr [Hh [_ Hk]]]]]]]]].
    exists (mapping_of a); split; [exact Hm|]; split; [exact Hf|].
    split; [exact Hr|]; split; [exact Hh | exact Hk].
  - intros [m [Hm [Hf [Hr [Hh Hk]]]]]; subst hpa.
    exact (access_complete b s e d m gpa k f He Hm Hf Hr Hk).
Qed.

(** Otherwise the access is refused. *)
Corollary access_refused :
  forall b s e d gpa k, derive b s = Some e ->
    (forall m f, In m (domain_mappings e d) ->
       frame_of_id s (mp_frame m) = Some f ->
       mp_gpa m <= gpa < mp_gpa m + fr_size f ->
       Model.rights_allow (rights_of (mp_rights m)) k = false) ->
    access s e d gpa k = None.
Proof.
  intros b s e d gpa k He Hnone.
  destruct (access s e d gpa k) as [[f hpa]|] eqn:E; [|reflexivity].
  destruct (proj1 (access_iff b s e d gpa k f hpa He) E)
    as [m [Hm [Hf [Hr [_ Hk]]]]].
  rewrite (Hnone m f Hm Hf Hr) in Hk; discriminate.
Qed.

(** * Confinement *)

(** I1, I2: no access reaches a frame of a monitor class (Model 0.2's
    monitor_exclusion). *)
Corollary access_never_monitor :
  forall b s e d gpa k f hpa, derive b s = Some e ->
    access s e d gpa k = Some (f, hpa) -> monitor_class (fr_class f) = false.
Proof.
  intros b s e d gpa k f hpa He H.
  destruct (access_sound b s e d gpa k f hpa He H)
    as [a [Ha [_ [_ [Hf _]]]]].
  destruct (derive_some b s e He) as [Hok _].
  destruct (sealed_monitor_exclusion b s a Hok Ha) as [f' [Hf' Hm]].
  rewrite Hf in Hf'; injection Hf' as Hf'; subst f'; exact Hm.
Qed.

(** I1: an access to a private or a guest-code frame is by its owner
    (Model 0.2's unique_private_ownership). *)
Corollary access_own_private :
  forall b s e d gpa k f hpa, derive b s = Some e ->
    access s e d gpa k = Some (f, hpa) ->
    (fr_class f = CPrivate \/ fr_class f = CGuestCode) ->
    fr_owner f = ODomain d.
Proof.
  intros b s e d gpa k f hpa He H Hc.
  destruct (access_sound b s e d gpa k f hpa He H)
    as [a [Ha [Had [_ [Hf _]]]]].
  destruct (derive_some b s e He) as [Hok _].
  rewrite <- Had; exact (sealed_private_owner b s a f Hok Ha Hf Hc).
Qed.

(** I3: an access to a shared frame is by one end of its channel (Model
    0.2's directional_channel_confinement). *)
Corollary access_shared_end :
  forall b s e d gpa k f hpa, derive b s = Some e ->
    access s e d gpa k = Some (f, hpa) -> fr_class f = CShared ->
    exists c, channel_of_frame s (fr_id f) = Some c /\
      (d = ch_source c \/ d = ch_target c).
Proof.
  intros b s e d gpa k f hpa He H Hc.
  destruct (access_sound b s e d gpa k f hpa He H)
    as [a [Ha [Had [_ [Hf _]]]]].
  destruct (derive_some b s e He) as [Hok _].
  destruct (sealed_shared_channel b s a f Hok Ha Hf Hc)
    as [c [Ec [_ [_ [[Hd _]|[Hd _]]]]]]; exists c; split; auto;
    [left | right]; congruence.
Qed.

(** I3: a write to a shared frame is by its channel's source. *)
Corollary access_write_shared_by_source :
  forall b s e d gpa f hpa, derive b s = Some e ->
    access s e d gpa Model.AccessWrite = Some (f, hpa) ->
    fr_class f = CShared ->
    exists c, channel_of_frame s (fr_id f) = Some c /\ d = ch_source c.
Proof.
  intros b s e d gpa f hpa He H Hc.
  destruct (access_sound b s e d gpa _ f hpa He H)
    as [a [Ha [Had [_ [Hf [_ [_ [_ [_ Hw]]]]]]]]].
  destruct (derive_some b s e He) as [Hok _].
  destruct (sealed_shared_write_by_source b s a f Hok Ha Hf Hc Hw)
    as [c [Ec Hd]]; exists c; split; [exact Ec | congruence].
Qed.

(** I3: a frame that two VS domains' authorities name is a shared frame
    (Model 0.2's directional_channel_confinement, its second half). *)
Theorem cross_domain_only_shared :
  forall b s a1 a2 f, sealed_ok b s = true ->
    In a1 (s_authorities s) -> In a2 (s_authorities s) ->
    au_domain a1 <> au_domain a2 ->
    frame_of_id s (au_frame a1) = Some f ->
    frame_of_id s (au_frame a2) = Some f ->
    fr_class f = CShared.
Proof.
  intros b s a1 a2 f Hok H1 H2 Hne Hf1 Hf2.
  destruct (sealed_monitor_exclusion b s a1 Hok H1) as [f' [Hf' Hm]].
  rewrite Hf1 in Hf'; injection Hf' as Hf'; subst f'.
  destruct (fr_class f) eqn:Ec; try discriminate; try reflexivity;
    exfalso; apply Hne;
    apply (sealed_private_single_owner b s a1 a2 f Hok H1 H2 Hf1 Hf2); auto.
Qed.

(** I3: a frame that two VS domains reach by the access check is a shared
    frame. *)
Corollary access_cross_domain_shared :
  forall b s e d1 d2 g1 g2 k1 k2 f h1 h2, derive b s = Some e ->
    access s e d1 g1 k1 = Some (f, h1) -> access s e d2 g2 k2 = Some (f, h2) ->
    d1 <> d2 -> fr_class f = CShared.
Proof.
  intros b s e d1 d2 g1 g2 k1 k2 f h1 h2 He H1 H2 Hne.
  destruct (derive_some b s e He) as [Hok _].
  destruct (access_sound b s e d1 g1 k1 f h1 He H1)
    as [a1 [Ha1 [Hd1 [_ [Hf1 _]]]]].
  destruct (access_sound b s e d2 g2 k2 f h2 He H2)
    as [a2 [Ha2 [Hd2 [_ [Hf2 _]]]]].
  apply (cross_domain_only_shared b s a1 a2 f Hok Ha1 Ha2);
    [congruence | exact Hf1 | exact Hf2].
Qed.
