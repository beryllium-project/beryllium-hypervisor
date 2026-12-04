(* SPDX-License-Identifier: GPL-3.0-only *)
(*
 * Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
 *)

(*
 * Purpose: Architecture Model 0.3's instances and binding (MVP M17;
 * planning/architecture-model-0.3.md, 4.5 and 4.6; the rows "The binding"
 * and "The instances" of 4.4). The instances are the generated
 * Model03Instances.v's: the profile's bounds, and each scenario's core
 * inventory and proposal as the MVP's generated configuration holds them
 * (model/tools/gen-model03-instances.py, at each build). No number of a
 * scenario is written here: each sealed state is the one that the model's
 * validator builds from the generated terms, and the binding is built from
 * a sealed state and the generated layout, ConcreteLayout.v, with no
 * literal of its own (M17-R6).
 *
 * Each statement is labelled with its class. "General": about the
 * abstract model, for every sealed state that passes the sealed state's
 * checks, whatever the bounds, with no case analysis over a scenario's
 * objects. "By computation": a fact of one instance, of the profile's
 * bounds, or of two accepted files, computed on their terms.
 *)

From Stdlib Require Import Bool List NArith Arith Lia.
Require Import Model03Repr Model03Validate Model03Sound Model03Derive.
Require Import Model03Instances.
Require Binding ConcreteLayout.
Import ListNotations.
Local Open Scope N_scope.

(** * The instances *)

(** Each scenario's sealed state: the one that the validator builds from
    its core inventory and proposal, each sorted. *)
Definition two_guests_sealed : sealed :=
  seal_of (sort_inventory two_guests_inventory)
    (sort_proposal two_guests_proposal).

Definition te_poc_sealed : sealed :=
  seal_of (sort_inventory te_poc_inventory) (sort_proposal te_poc_proposal).

Definition anchor_sealed : sealed :=
  seal_of (sort_inventory anchor_inventory) (sort_proposal anchor_proposal).

Definition io_service_sealed : sealed :=
  seal_of (sort_inventory io_service_inventory)
    (sort_proposal io_service_proposal).

(** By computation, each a fact of one instance (M17-R7): the scenario's
    core inventory and proposal are accepted under the profile's bounds,
    and seal to that state. *)
Theorem accepted_two_guests :
  validate mvp_bounds two_guests_inventory two_guests_proposal =
  Accepted two_guests_sealed.
Proof. vm_compute. reflexivity. Qed.

Theorem accepted_te_poc :
  validate mvp_bounds te_poc_inventory te_poc_proposal =
  Accepted te_poc_sealed.
Proof. vm_compute. reflexivity. Qed.

Theorem accepted_anchor :
  validate mvp_bounds anchor_inventory anchor_proposal =
  Accepted anchor_sealed.
Proof. vm_compute. reflexivity. Qed.

Theorem accepted_io_service :
  validate mvp_bounds io_service_inventory io_service_proposal =
  Accepted io_service_sealed.
Proof. vm_compute. reflexivity. Qed.

(** By computation, a fact of the profile's bounds: they leave the
    derivation its room, 2n + c at most the bound on mappings (the page's
    4.4, narrowing 4). *)
Theorem bounds_room_mvp :
  2 * b_domains mvp_bounds + b_max_channels mvp_bounds <=
  b_max_mappings mvp_bounds.
Proof. apply N.leb_le. vm_compute. reflexivity. Qed.

(** Each instance's derivation exists: the general derive_total, applied
    to the instance's acceptance and to bounds_room_mvp, both by
    computation. *)
Corollary derived_two_guests :
  exists e, derive mvp_bounds two_guests_sealed = Some e.
Proof.
  apply derive_total; [|exact bounds_room_mvp].
  exact (validate_accepted_sealed_ok _ _ _ _ accepted_two_guests).
Qed.

Corollary derived_te_poc : exists e, derive mvp_bounds te_poc_sealed = Some e.
Proof.
  apply derive_total; [|exact bounds_room_mvp].
  exact (validate_accepted_sealed_ok _ _ _ _ accepted_te_poc).
Qed.

Corollary derived_anchor : exists e, derive mvp_bounds anchor_sealed = Some e.
Proof.
  apply derive_total; [|exact bounds_room_mvp].
  exact (validate_accepted_sealed_ok _ _ _ _ accepted_anchor).
Qed.

Corollary derived_io_service :
  exists e, derive mvp_bounds io_service_sealed = Some e.
Proof.
  apply derive_total; [|exact bounds_room_mvp].
  exact (validate_accepted_sealed_ok _ _ _ _ accepted_io_service).
Qed.

(** * The binding (the page's 4.5) *)

(** Binding.v's index of a VS domain: its ID less one. *)
Definition domain_index (d : vsdomain) : nat := (N.to_nat (vd_id d) - 1)%nat.

(** What an index that names no sealed VS domain reads as. *)
Definition no_domain : vsdomain := mk_vsdomain 0 0 0 0 0 0 0 0 0 0.

(** The sealed VS domain at Binding.v's index [i]: the one whose ID is
    [i] + 1. *)
Definition domain_at (s : sealed) (i : nat) : vsdomain :=
  match find (fun d => vd_id d =? N.of_nat (S i)) (s_domains s) with
  | Some d => d
  | None => no_domain
  end.

(** The base of a sealed frame, and zero for a frame that the state does
    not have. *)
Definition frame_base_of (s : sealed) (id : N) : N :=
  match frame_of_id s id with Some f => fr_base f | None => 0 end.

(** A VS domain's window: the extent of its sealed guest-code frame. *)
Definition window_of (s : sealed) (d : N) : Binding.extent :=
  match find (fun f => class_eqb (fr_class f) CGuestCode && owner_is f d)
         (s_frames s) with
  | Some f => fr_extent f
  | None => Binding.mk_extent 0 0
  end.

(** The binding of a sealed state: the control hart is the sealed state's;
    the harts are the control hart and each VS domain's; the VS domains'
    indices are their IDs less one; each VS domain's block is the base of
    its sealed trusted-stack frame less the layout's block stack offset,
    and its window the extent of its sealed guest-code frame; the shared
    pages, the core, and the MVP region are the layout's extents. *)
Definition binding_of (s : sealed) : Binding.binding_instance :=
  Binding.mk_binding_instance
    (N.to_nat (s_hart_id s))
    (N.to_nat (s_hart_id s) :: map (fun d => N.to_nat (vd_hart d))
                                   (s_domains s))
    (map domain_index (s_domains s))
    (fun i => N.to_nat (vd_hart (domain_at s i)))
    (fun i => frame_base_of s (vd_stack_frame (domain_at s i)) -
              ConcreteLayout.be_mvp_block_stack_offset)
    (fun i => window_of s (vd_id (domain_at s i)))
    (Binding.mk_extent ConcreteLayout.be_mvp_shared_pages_hpa
       ConcreteLayout.be_mvp_shared_pages_bytes)
    (Binding.mk_extent ConcreteLayout.be_mvp_monitor_hpa
       ConcreteLayout.be_mvp_core_bytes)
    (Binding.mk_extent ConcreteLayout.be_mvp_region_hpa
       ConcreteLayout.be_mvp_region_bytes).

(** A sealed VS domain's ID is at least one. *)
Lemma sealed_domain_id_pos :
  forall b s d, sealed_ok b s = true -> In d (s_domains s) -> 1 <= vd_id d.
Proof.
  intros b s d Hok Hd.
  assert (In (vd_id d) (domain_ids (b_domains b))) as Hin.
  { rewrite <- (sealed_domain_ids b s Hok); apply in_map; exact Hd. }
  unfold domain_ids in Hin; apply in_map_iff in Hin as [k [Hk Hseq]].
  apply in_seq in Hseq; lia.
Qed.

(** The index of a sealed VS domain names that VS domain. *)
Lemma domain_at_index :
  forall b s d, sealed_ok b s = true -> In d (s_domains s) ->
    domain_at s (domain_index d) = d.
Proof.
  intros b s d Hok Hd.
  pose proof (sealed_domain_id_pos b s d Hok Hd) as Hpos.
  assert (N.of_nat (S (domain_index d)) = vd_id d) as Hid
    by (unfold domain_index; lia).
  unfold domain_at; rewrite Hid.
  destruct (find (fun d' => vd_id d' =? vd_id d) (s_domains s))
    as [d'|] eqn:Hf.
  - apply find_some in Hf as [Hin' Heq]; apply N.eqb_eq in Heq.
    exact (sealed_domain_unique b s d' d Hok Hin' Hd Heq).
  - exfalso; pose proof (find_none _ _ Hf d Hd) as H; cbn in H.
    rewrite N.eqb_refl in H; discriminate.
Qed.

(** General: H0, no VS domain runs on the control hart, holds of the
    binding of every sealed state that passes the sealed state's checks. *)
Theorem binding_of_h0 :
  forall b s, sealed_ok b s = true -> Binding.H0 (binding_of s).
Proof.
  intros b s Hok i Hi; cbn in Hi |- *.
  apply in_map_iff in Hi as [d [<- Hd]].
  rewrite (domain_at_index b s d Hok Hd).
  destruct (sealed_domain_binding b s d Hok Hd)
    as (_ & _ & _ & _ & _ & _ & _ & Hne & _).
  intros E; apply Hne, N2Nat.inj, E.
Qed.

(** General: H1, each hart runs at most one VS domain, and each VS domain
    runs on exactly one of the started harts other than the control hart,
    holds of the binding of every sealed state that passes the sealed
    state's checks. *)
Theorem binding_of_h1 :
  forall b s, sealed_ok b s = true -> Binding.H1 (binding_of s).
Proof.
  intros b s Hok; split.
  - intros i j Hi Hj E; cbn in Hi, Hj, E.
    apply in_map_iff in Hi as [d1 [<- Hd1]].
    apply in_map_iff in Hj as [d2 [<- Hd2]].
    rewrite (domain_at_index b s d1 Hok Hd1),
      (domain_at_index b s d2 Hok Hd2) in E.
    destruct (N.eq_dec (vd_id d1) (vd_id d2)) as [Hid|Hid].
    + rewrite (sealed_domain_unique b s d1 d2 Hok Hd1 Hd2 Hid); reflexivity.
    + exfalso.
      assert (d1 <> d2) as Hne by (intros ->; apply Hid; reflexivity).
      destruct (sealed_domains_differ b s d1 d2 Hok Hd1 Hd2 Hne)
        as (_ & _ & Hh & _).
      apply Hh, N2Nat.inj, E.
  - intros i Hi; cbn in Hi |- *.
    apply in_map_iff in Hi as [d [<- Hd]].
    rewrite (domain_at_index b s d Hok Hd); split.
    + right; apply (in_map (fun d => N.to_nat (vd_hart d))); exact Hd.
    + destruct (sealed_domain_binding b s d Hok Hd)
        as (_ & _ & _ & _ & _ & _ & _ & Hne & _).
      intros E; apply Hne, N2Nat.inj, E.
Qed.

(** By computation, each a fact of one instance: H2, each hart's private
    objects in extents disjoint from every other hart's, from every VS
    domain's memory, and from all that a VS domain's root can map, holds
    of the instance's binding (Binding.v's h2_check_sound). *)
Theorem h2_two_guests : Binding.H2 (binding_of two_guests_sealed).
Proof. apply Binding.h2_check_sound. vm_compute. reflexivity. Qed.

Theorem h2_te_poc : Binding.H2 (binding_of te_poc_sealed).
Proof. apply Binding.h2_check_sound. vm_compute. reflexivity. Qed.

Theorem h2_anchor : Binding.H2 (binding_of anchor_sealed).
Proof. apply Binding.h2_check_sound. vm_compute. reflexivity. Qed.

Theorem h2_io_service : Binding.H2 (binding_of io_service_sealed).
Proof. apply Binding.h2_check_sound. vm_compute. reflexivity. Qed.

(** By conversion, a fact of two accepted files: Binding.v's block
    offsets and sizes, copied there by hand, are the generated layout's;
    a layout that moved one would make this module fail to compile. *)
Theorem binding_offsets_generated :
  Binding.block_stack_offset = ConcreteLayout.be_mvp_block_stack_offset /\
  Binding.block_stack_bytes = ConcreteLayout.be_mvp_block_stack_bytes /\
  Binding.block_saved_offset = ConcreteLayout.be_mvp_block_saved_offset /\
  Binding.block_saved_bytes = ConcreteLayout.be_mvp_block_saved_bytes /\
  Binding.block_state_offset = ConcreteLayout.be_mvp_block_state_offset /\
  Binding.block_state_bytes = ConcreteLayout.be_mvp_block_state_bytes.
Proof. repeat split. Qed.

(** By computation, a fact of one instance: Binding.v's own literal
    binding is not today's; its first VS domain's block is not the one that
    anchor's sealed state gives. Model 0.3 uses the binding built from the
    sealed state, and Binding.v stays as accepted. *)
Theorem binding_literal_stale_anchor :
  Binding.bi_block Binding.mvp_binding 0%nat <>
  Binding.bi_block (binding_of anchor_sealed) 0%nat.
Proof. vm_compute. discriminate. Qed.
