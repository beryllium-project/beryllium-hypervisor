(* SPDX-License-Identifier: GPL-3.0-only *)
(*
 * Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
 *)

(*
 * Purpose: Architecture Model 0.3's bridge to the policy layer, and its
 * combined identity (MVP M17; planning/architecture-model-0.3.md, 4.7,
 * "The bridge to the policy layer" and "anchor's management grant"; the
 * plan's M17-R8). Policy.v is imported, and not edited.
 *
 * The view's inputs, for te-poc and anchor: each policy object numbered
 * by the policy layer's translate (model/tools/gen-policy-fixtures.mjs,
 * imported unedited by model/tools/gen-model03-names.mjs, which writes
 * the generated Model03Names.v at each build), with its extent for a
 * memory object and its storage object for a channel object; and the
 * further grants, the view's grants of class domain (anchor's management
 * grant). The grouping is computed: a memory object holds the sealed
 * frames inside its extent; [grouping_ok] requires every sealed frame in
 * exactly one memory object, and each memory object's frames to tile it.
 * [labeling_of_sealed] is the counterpart of Policy.v's
 * canonical_labeling: a labeling of exactly the sealed state's entities.
 *
 * [view_of_sealed] builds Policy.v's raw_view from the sealed state, the
 * grouping, and the further grants: an ownership for each memory object
 * whose frames one VS domain owns; a channel for each sealed channel; a
 * memory grant for each authority (map, then read, write, and execute as
 * its rights give them); a channel grant for each end, as Policy.v's
 * endpoint_grants gives them (send for the writer, receive for the
 * reader); the further grants; the bindings, the harts, and the control
 * hart from the sealed state. [seal03_with_policy] restates
 * seal_with_policy over the Model 0.3 sealed state.
 *
 * The combined identity of Model 0.3's own is an identity of the further
 * grants, by Policy.v's FNV method, with Policy.v's combined identity of
 * the sealed state's, the policy's, and the labeling's folded after it;
 * the restated T5 binds a policy seal's identity to it. Each step of the
 * FNV method maps distinct 64-bit states to distinct states, so in
 * general two policy seals of one sealed state, policy, labeling, and
 * need sets, whose further grants have different identities, do not seal
 * to one identity. The further grants' own identity is a fold into 64
 * bits, of which, as of Policy.v's identities, only determinism is
 * claimed: two lists of grants may have one. By computation, anchor's two
 * configurations that differ in its management grant alone each seal, to
 * two identities.
 *
 * Each statement is labelled with its class. "General": about the
 * abstract model, for every sealed state, every set of names, policy,
 * labeling, and need sets, with no case analysis over a scenario's
 * objects. "By computation": a fact of one instance, or of the FNV
 * method's constants, computed on its terms. A1 to A8 are the security model's analyses of a policy (its
 * Part 3), as Policy.v computes them; A7 is of grants made while the
 * system runs, and there are none.
 *)

From Stdlib Require Import Bool List NArith Arith.
Require Import Model03List Model03Repr Model03Validate Model03Sound.
Require Import Model03Derive Model03Instances Model03Facts Model03Names.
Require Binding Policy Instances.
Import ListNotations.
Local Open Scope N_scope.

(** * The view's inputs *)

(** One scenario's policy objects, in translate's numbering: each memory
    object with its extent, each channel object with its storage object;
    and the further grants, each its subject, object, class, and
    permissions. *)
Record pnames : Type := mk_pnames {
  pn_memory : list (nat * Binding.extent);
  pn_channels : list (nat * nat);
  pn_further : list (nat * nat * nat * list nat)
}.

Definition te_poc_names : pnames :=
  mk_pnames te_poc_memory_objects te_poc_channel_objects te_poc_further_grants.

Definition anchor_names : pnames :=
  mk_pnames anchor_memory_objects anchor_channel_objects anchor_further_grants.

(** The same names without the further grants. *)
Definition without_further (n : pnames) : pnames :=
  mk_pnames (pn_memory n) (pn_channels n) [].

(** The further grants, as Policy.v's grants. *)
Definition further_grants (n : pnames) : list Policy.raw_grant :=
  map (fun '(subject, object, class, perms) =>
         Policy.mk_raw_grant subject object class perms) (pn_further n).

(** * The grouping *)

(** A memory object holds the frames inside its extent. *)
Definition holds (o : nat * Binding.extent) (f : frame) : bool :=
  (Binding.extent_base (snd o) <=? fr_base f) &&
  (fr_base f + fr_size f <=?
   Binding.extent_base (snd o) + Binding.extent_size (snd o)).

Definition frames_in (s : sealed) (o : nat * Binding.extent) : list frame :=
  filter (holds o) (s_frames s).

(** The frames inside a memory object, which the sealed state's checks
    keep pairwise disjoint (rule 24), tile it when their sizes sum to its
    size. *)
Definition tiled (s : sealed) (o : nat * Binding.extent) : bool :=
  fold_left N.add (map fr_size (frames_in s o)) 0 =?
  Binding.extent_size (snd o).

Definition grouping_ok (s : sealed) (n : pnames) : bool :=
  forallb (tiled s) (pn_memory n) &&
  forallb (fun f => Nat.eqb (length (filter (fun o => holds o f) (pn_memory n))) 1)
    (s_frames s).

(** The memory object that holds a sealed frame (0 for none). *)
Definition frame_object (s : sealed) (n : pnames) (id : N) : nat :=
  match frame_of_id s id with
  | Some f =>
      match find (fun o => holds o f) (pn_memory n) with
      | Some o => fst o
      | None => 0%nat
      end
  | None => 0%nat
  end.

(** * The view *)

(** A VS domain's subject is its ID (the monitor's is 0). *)
Definition subject_of (d : N) : nat := N.to_nat d.

(** The VS domain that owns every frame of a memory object, if one does. *)
Definition owner_of_object (s : sealed) (o : nat * Binding.extent) : option N :=
  match frames_in s o with
  | f :: rest =>
      match fr_owner f with
      | ODomain d => if forallb (fun g => owner_is g d) rest then Some d else None
      | OMonitor | ONone => None
      end
  | [] => None
  end.

(** A memory grant's permissions: map, then read, write, and execute as
    the rights give them. *)
Definition perms_of (r : N) : list nat :=
  Policy.perm_map ::
  (if has_right r right_read then [Policy.perm_read] else []) ++
  (if has_right r right_write then [Policy.perm_write] else []) ++
  (if has_right r right_execute then [Policy.perm_execute] else []).

Definition memory_grant (s : sealed) (n : pnames) (a : authority)
    : Policy.raw_grant :=
  Policy.mk_raw_grant (subject_of (au_domain a)) (frame_object s n (au_frame a))
    Policy.class_memory (perms_of (au_rights a)).

(** The channel object whose storage holds a sealed channel's frame (0 for
    none). *)
Definition channel_object (s : sealed) (n : pnames) (c : channel) : nat :=
  match find (fun co => Nat.eqb (snd co) (frame_object s n (ch_frame c)))
             (pn_channels n) with
  | Some co => fst co
  | None => 0%nat
  end.

(** An end's channel grant, as Policy.v's endpoint_grants: send for a
    writer, receive for a reader. *)
Definition end_grant (subject rights : N) (object : nat)
    : list Policy.raw_grant :=
  if has_right rights right_write then
    [Policy.mk_raw_grant (subject_of subject) object Policy.class_channel
       [Policy.perm_send]]
  else if has_right rights right_read then
    [Policy.mk_raw_grant (subject_of subject) object Policy.class_channel
       [Policy.perm_receive]]
  else [].

Definition end_grants (s : sealed) (n : pnames) (d : vsdomain) (c : channel)
    : list Policy.raw_grant :=
  (if ch_source c =? vd_id d
   then end_grant (ch_source c) (ch_source_rights c) (channel_object s n c)
   else []) ++
  (if ch_target c =? vd_id d
   then end_grant (ch_target c) (ch_target_rights c) (channel_object s n c)
   else []).

(** A VS domain's grants: a memory grant for each of its authorities, then
    its channel ends'. *)
Definition domain_grants (s : sealed) (n : pnames) (d : vsdomain)
    : list Policy.raw_grant :=
  map (memory_grant s n) (domain_authorities s (vd_id d)) ++
  flat_map (end_grants s n d) (s_channels s).

Definition view_of_sealed (s : sealed) (n : pnames) : Policy.raw_view :=
  {| Policy.rv_ownerships :=
       flat_map (fun o => match owner_of_object s o with
                          | Some d =>
                              [Policy.mk_raw_ownership (fst o) (subject_of d)]
                          | None => []
                          end) (pn_memory n);
     Policy.rv_channels :=
       map (fun c => Policy.mk_raw_channel (channel_object s n c)
                       (frame_object s n (ch_frame c))
                       (subject_of (ch_source c)) (subject_of (ch_target c)))
         (s_channels s);
     Policy.rv_grants :=
       flat_map (domain_grants s n) (s_domains s) ++ further_grants n;
     Policy.rv_bindings :=
       map (fun d => Policy.mk_raw_binding (subject_of (vd_id d))
                       (N.to_nat (vd_hart d))) (s_domains s);
     Policy.rv_harts :=
       N.to_nat (s_hart_id s) :: map (fun d => N.to_nat (vd_hart d)) (s_domains s);
     Policy.rv_control_hart := N.to_nat (s_hart_id s) |}.

(** * The comparison with an instance's view, as sets *)

Fixpoint nats_eqb (x y : list nat) : bool :=
  match x, y with
  | [], [] => true
  | a :: x', b :: y' => Nat.eqb a b && nats_eqb x' y'
  | _, _ => false
  end.

(** Two grants are the same when their subjects, objects, classes, and
    permissions, in order, are. *)
Definition grant_eqb (x y : Policy.raw_grant) : bool :=
  Nat.eqb (Policy.rg_subject x) (Policy.rg_subject y) &&
  Nat.eqb (Policy.rg_object x) (Policy.rg_object y) &&
  Nat.eqb (Policy.rg_class x) (Policy.rg_class y) &&
  nats_eqb (Policy.rg_perms x) (Policy.rg_perms y).

Definition channel_eqb (x y : Policy.raw_channel) : bool :=
  Nat.eqb (Policy.rch_object x) (Policy.rch_object y) &&
  Nat.eqb (Policy.rch_storage x) (Policy.rch_storage y) &&
  Nat.eqb (Policy.rch_writer x) (Policy.rch_writer y) &&
  Nat.eqb (Policy.rch_reader x) (Policy.rch_reader y).

Definition ownership_eqb (x y : Policy.raw_ownership) : bool :=
  Nat.eqb (Policy.row_object x) (Policy.row_object y) &&
  Nat.eqb (Policy.row_owner x) (Policy.row_owner y).

Definition binding_eqb (x y : Policy.raw_binding) : bool :=
  Nat.eqb (Policy.rb_domain x) (Policy.rb_domain y) &&
  Nat.eqb (Policy.rb_hart x) (Policy.rb_hart y).

Definition same_set {A : Type} (eqb : A -> A -> bool) (x y : list A) : bool :=
  forallb (fun a => existsb (eqb a) y) x && forallb (fun b => existsb (eqb b) x) y.

(** Two views are the same as sets, in every part. *)
Definition view_same (v w : Policy.raw_view) : bool :=
  same_set ownership_eqb (Policy.rv_ownerships v) (Policy.rv_ownerships w) &&
  same_set channel_eqb (Policy.rv_channels v) (Policy.rv_channels w) &&
  same_set grant_eqb (Policy.rv_grants v) (Policy.rv_grants w) &&
  same_set binding_eqb (Policy.rv_bindings v) (Policy.rv_bindings w) &&
  same_set Nat.eqb (Policy.rv_harts v) (Policy.rv_harts w) &&
  Nat.eqb (Policy.rv_control_hart v) (Policy.rv_control_hart w).

(** * The labeling *)

Definition listed (labeling : Policy.raw_labeling) (object class : nat)
    : bool :=
  existsb (fun o => Nat.eqb (Policy.ro_object o) object &&
                    Nat.eqb (Policy.ro_class o) class)
    (Policy.rl_objects labeling).

(** A labeling of exactly the sealed state's entities, as canonical_labeling
    is of the canonical state's: the monitor and the VS domains as subjects
    0 to n; and the policy objects, numbered 0 to m - 1, each of its
    class. *)
Definition labeling_of_sealed (s : sealed) (n : pnames)
    (labeling : Policy.raw_labeling) : bool :=
  let subjects := S (length (s_domains s)) in
  let objects := (length (pn_memory n) + length (pn_channels n))%nat in
  Nat.eqb (length (Policy.rl_subjects labeling)) subjects &&
  forallb (fun subject => Policy.mem subject (Policy.rl_subjects labeling))
    (seq 0 subjects) &&
  Nat.eqb (length (Policy.rl_objects labeling)) objects &&
  forallb (fun o => listed labeling (fst o) Policy.class_memory) (pn_memory n) &&
  forallb (fun c => listed labeling (fst c) Policy.class_channel) (pn_channels n) &&
  forallb (fun k => existsb (fun o => Nat.eqb (fst o) k) (pn_memory n) ||
                    existsb (fun c => Nat.eqb (fst c) k) (pn_channels n))
    (seq 0 objects).

(** * Model 0.3's combined identity *)

(** The further grants' identity, by Policy.v's FNV method: a tag (5,
    which none of Policy.v's identities takes), the number of grants, then
    each grant's subject, object, class, and permissions. *)
Definition further_identity (grants : list Policy.raw_grant) : N :=
  fold_left (fun identity g =>
      Policy.fnv_list
        (Policy.fnv_word (Policy.fnv_word (Policy.fnv_word identity
           (Policy.rg_subject g)) (Policy.rg_object g)) (Policy.rg_class g))
        (Policy.rg_perms g))
    grants (Policy.fnv_word (Policy.fnv_word Policy.fnv_offset 5) (length grants)).

(** The combined identity of Model 0.3's own: the further grants'
    identity, with Policy.v's combined identity of the sealed state's, the
    policy's, and the labeling's folded after it as eight bytes. *)
Definition combined03_identity (sealed policy labeling further : N) : N :=
  Policy.fnv_bytes 8 further (Policy.combined_identity sealed policy labeling).

(** A step of the FNV method takes the exclusive or of the state and a
    byte, then multiplies by Policy.v's prime modulo 2^64. The prime is odd,
    so it has an inverse modulo 2^64, [fnv_inverse]: the step maps
    distinct states below 2^64 to distinct states, and so does a fold of
    bytes.

    By computation, facts of the FNV method's constants: [fnv_inverse] is
    the prime's inverse modulo Policy.v's modulus, which is 2^64. *)
Definition fnv_inverse : N := 14886173955864302971.

Lemma fnv_prime_inverse :
  (Policy.fnv_prime * fnv_inverse) mod Policy.fnv_modulus = 1.
Proof. vm_compute; reflexivity. Qed.

Lemma fnv_modulus_pow : Policy.fnv_modulus = 2 ^ 64.
Proof. vm_compute; reflexivity. Qed.

Lemma fnv_modulus_nonzero : Policy.fnv_modulus <> 0.
Proof. unfold Policy.fnv_modulus; discriminate. Qed.

(** General: the exclusive or of two numbers below 2^64 is below 2^64. *)
Lemma lxor_below :
  forall a b, a < Policy.fnv_modulus -> b < Policy.fnv_modulus ->
    N.lxor a b < Policy.fnv_modulus.
Proof.
  intros a b Ha Hb; rewrite fnv_modulus_pow in *.
  assert (Hbits : forall x i, x < 2 ^ 64 -> 64 <= i -> N.testbit x i = false).
  { intros x i Hx Hi; rewrite <- (N.mod_small x (2 ^ 64) Hx).
    apply N.mod_pow2_bits_high, Hi. }
  assert (E : N.lxor a b = N.lxor a b mod 2 ^ 64).
  { apply N.bits_inj; intros i; rewrite N.lxor_spec.
    destruct (N.lt_ge_cases i 64) as [Hi|Hi].
    - rewrite N.mod_pow2_bits_low by exact Hi; rewrite N.lxor_spec; reflexivity.
    - rewrite N.mod_pow2_bits_high by exact Hi.
      rewrite (Hbits a i Ha Hi), (Hbits b i Hb Hi); reflexivity. }
  rewrite E; apply N.mod_lt, N.pow_nonzero; discriminate.
Qed.

(** General: a step gives a state below 2^64, and maps distinct states
    below 2^64 to distinct states. *)
Lemma fnv_byte_lt : forall h b, Policy.fnv_byte h b < Policy.fnv_modulus.
Proof. intros h b; unfold Policy.fnv_byte; apply N.mod_lt, fnv_modulus_nonzero. Qed.

Lemma fnv_byte_injective :
  forall h1 h2 b, h1 < Policy.fnv_modulus -> h2 < Policy.fnv_modulus ->
    b < Policy.fnv_modulus ->
    Policy.fnv_byte h1 b = Policy.fnv_byte h2 b -> h1 = h2.
Proof.
  intros h1 h2 b H1 H2 Hb E; unfold Policy.fnv_byte in E.
  assert (Hundo : forall x,
    ((x * Policy.fnv_prime) mod Policy.fnv_modulus * fnv_inverse)
      mod Policy.fnv_modulus = x mod Policy.fnv_modulus).
  { intros x; rewrite N.Div0.mul_mod_idemp_l, <- N.mul_assoc,
      <- N.Div0.mul_mod_idemp_r, fnv_prime_inverse, N.mul_1_r; reflexivity. }
  apply (f_equal (fun z => (z * fnv_inverse) mod Policy.fnv_modulus)) in E.
  cbn beta in E; rewrite !Hundo in E.
  rewrite !N.mod_small in E by (apply lxor_below; assumption).
  apply (f_equal (fun z => N.lxor z b)) in E; cbn beta in E.
  rewrite !N.lxor_assoc, N.lxor_nilpotent, !N.lxor_0_r in E; exact E.
Qed.

(** General: so does a fold of bytes; and a word's fold, a list's fold,
    and every fold of such steps give a state below 2^64. *)
Lemma fnv_bytes_lt :
  forall count h w, h < Policy.fnv_modulus ->
    Policy.fnv_bytes count h w < Policy.fnv_modulus.
Proof.
  induction count as [|count IH]; intros h w H; cbn [Policy.fnv_bytes];
    [exact H | apply IH, fnv_byte_lt].
Qed.

Lemma fnv_bytes_injective :
  forall count w h1 h2, h1 < Policy.fnv_modulus -> h2 < Policy.fnv_modulus ->
    Policy.fnv_bytes count h1 w = Policy.fnv_bytes count h2 w -> h1 = h2.
Proof.
  induction count as [|count IH]; intros w h1 h2 H1 H2 E;
    cbn [Policy.fnv_bytes] in E; [exact E |].
  apply IH in E; [| apply fnv_byte_lt | apply fnv_byte_lt].
  apply (fnv_byte_injective _ _ (w mod 256) H1 H2); [| exact E].
  apply N.lt_trans with 256; [apply N.mod_lt; discriminate | vm_compute; reflexivity].
Qed.

Lemma fnv_bytes_succ_lt :
  forall count h w, Policy.fnv_bytes (S count) h w < Policy.fnv_modulus.
Proof. intros count h w; cbn [Policy.fnv_bytes]; apply fnv_bytes_lt, fnv_byte_lt. Qed.

Lemma fnv_word_lt : forall h w, Policy.fnv_word h w < Policy.fnv_modulus.
Proof. intros h w; unfold Policy.fnv_word; apply fnv_bytes_succ_lt. Qed.

Lemma fold_left_lt :
  forall (A : Type) (f : N -> A -> N) (l : list A) i,
    (forall j x, f j x < Policy.fnv_modulus) -> i < Policy.fnv_modulus ->
    fold_left f l i < Policy.fnv_modulus.
Proof.
  intros A f l; induction l as [|x l IH]; intros i Hf Hi; cbn [fold_left];
    [exact Hi | apply IH; [exact Hf | apply Hf]].
Qed.

Lemma fnv_list_lt : forall h ws, Policy.fnv_list h ws < Policy.fnv_modulus.
Proof.
  intros h ws; unfold Policy.fnv_list.
  apply fold_left_lt; [apply fnv_word_lt | apply fnv_word_lt].
Qed.

(** General: an identity of the further grants is below 2^64. *)
Lemma further_identity_lt :
  forall grants, further_identity grants < Policy.fnv_modulus.
Proof.
  intros grants; unfold further_identity.
  apply fold_left_lt; [intros j g; apply fnv_list_lt | apply fnv_word_lt].
Qed.

(** General: for one sealed state's, policy's, and labeling's identities,
    two further grants' identities below 2^64 that give one combined
    identity are one identity. *)
Theorem combined03_identity_injective :
  forall sealed policy labeling f1 f2,
    f1 < Policy.fnv_modulus -> f2 < Policy.fnv_modulus ->
    combined03_identity sealed policy labeling f1 =
    combined03_identity sealed policy labeling f2 -> f1 = f2.
Proof.
  intros sealed policy labeling f1 f2 H1 H2 E.
  exact (fnv_bytes_injective _ _ _ _ H1 H2 E).
Qed.

(** * The sealing rule, restated *)

Record sealed03_with_policy : Type := mk_sealed03_with_policy {
  swp3_sealed : sealed;
  swp3_validated : Policy.validated;
  swp3_identity : N;
  swp3_policy_identity : N;
  swp3_labeling_identity : N;
  swp3_further_identity : N;
  swp3_configuration_identity : N
}.

(** seal_with_policy over the Model 0.3 sealed state: a policy-sealed
    record exists only when the sealed state passes its checks, the
    grouping tiles it, the labeling is of exactly its entities, and A1 to
    A6 and A8 pass on its view. *)
Definition seal03_with_policy (b : bounds) (s : sealed) (n : pnames)
    (policy : Policy.raw_policy) (labeling : Policy.raw_labeling)
    (needs : list Policy.raw_need) : option sealed03_with_policy :=
  if sealed_ok b s && grouping_ok s n && labeling_of_sealed s n labeling then
    match Policy.validate policy labeling needs (view_of_sealed s n) with
    | Some checked =>
        if Policy.conforms checked then
          Some (mk_sealed03_with_policy s checked (s_identity s)
                  (Policy.policy_identity policy)
                  (Policy.labeling_identity labeling)
                  (further_identity (further_grants n))
                  (combined03_identity (s_identity s)
                     (Policy.policy_identity policy)
                     (Policy.labeling_identity labeling)
                     (further_identity (further_grants n))))
        else None
    | None => None
    end
  else None.

(** General, T5 restated: a policy-sealed record exists only for a sealed
    state that passes its checks, a grouping that tiles it, a labeling of
    exactly its entities, and A1 to A6 and A8 on its view; and it binds
    the Model 0.3 identity, the policy's, the labeling's, and the further
    grants' through Model 0.3's combined identity. *)
Theorem policy_seal03_requires_conformance :
  forall b s n policy labeling needs sp,
    seal03_with_policy b s n policy labeling needs = Some sp ->
    exists checked,
      sealed_ok b s = true /\ grouping_ok s n = true /\
      labeling_of_sealed s n labeling = true /\
      Policy.validate policy labeling needs (view_of_sealed s n) =
        Some checked /\
      Policy.a2 checked = true /\ Policy.a3 checked = true /\
      Policy.a4 checked = true /\ Policy.a5 checked = true /\
      Policy.a6 checked = true /\ Policy.a8 checked = true /\
      swp3_sealed sp = s /\ swp3_validated sp = checked /\
      swp3_identity sp = s_identity s /\
      swp3_policy_identity sp = Policy.policy_identity policy /\
      swp3_labeling_identity sp = Policy.labeling_identity labeling /\
      swp3_further_identity sp = further_identity (further_grants n) /\
      swp3_configuration_identity sp =
        combined03_identity (s_identity s) (Policy.policy_identity policy)
          (Policy.labeling_identity labeling)
          (further_identity (further_grants n)).
Proof.
  intros b s n policy labeling needs sp H.
  unfold seal03_with_policy in H.
  destruct (sealed_ok b s && grouping_ok s n && labeling_of_sealed s n labeling)
    eqn:Hc; [| discriminate H].
  destruct (Policy.validate policy labeling needs (view_of_sealed s n))
    as [checked|] eqn:Hv; [| discriminate H].
  destruct (Policy.conforms checked) eqn:Hconf; [| discriminate H].
  injection H as <-.
  apply andb_true_iff in Hc as [Hc Hl]; apply andb_true_iff in Hc as [Hok Hg].
  unfold Policy.conforms in Hconf.
  repeat rewrite andb_true_iff in Hconf.
  destruct Hconf as [[[[[H2 H3] H4] H5] H6] H8].
  exists checked; repeat split; assumption.
Qed.

(** General: a policy seal's identity is Model 0.3's combined identity of
    its sealed state's, its policy's, its labeling's, and its further
    grants' (the last part of the restated T5). *)
Corollary policy_seal03_identity :
  forall b s n policy labeling needs sp,
    seal03_with_policy b s n policy labeling needs = Some sp ->
    swp3_configuration_identity sp =
    combined03_identity (s_identity s) (Policy.policy_identity policy)
      (Policy.labeling_identity labeling) (further_identity (further_grants n)).
Proof.
  intros b s n policy labeling needs sp H.
  destruct (policy_seal03_requires_conformance _ _ _ _ _ _ _ H)
    as (checked & _ & _ & _ & _ & _ & _ & _ & _ & _ & _ & _ & _ & _ & _ & _ & _ & E).
  exact E.
Qed.

(** General: the policy seal binds the further grants. Two policy seals of
    one sealed state, policy, labeling, and need sets, whose further grants
    have different identities, do not seal to one identity: so two
    configurations that differ in their management grants alone, as those
    grants' identities differ, have two identities. *)
Theorem policy_seal03_binds_further :
  forall b s n1 n2 policy labeling needs sp1 sp2,
    seal03_with_policy b s n1 policy labeling needs = Some sp1 ->
    seal03_with_policy b s n2 policy labeling needs = Some sp2 ->
    further_identity (further_grants n1) <> further_identity (further_grants n2) ->
    swp3_configuration_identity sp1 <> swp3_configuration_identity sp2.
Proof.
  intros b s n1 n2 policy labeling needs sp1 sp2 H1 H2 Hne E.
  rewrite (policy_seal03_identity _ _ _ _ _ _ _ H1),
    (policy_seal03_identity _ _ _ _ _ _ _ H2) in E.
  exact (Hne (combined03_identity_injective _ _ _ _ _
                (further_identity_lt _) (further_identity_lt _) E)).
Qed.

(** General: under a policy seal, every right that an authority of the
    sealed state gives (map, then its read, write, and execute) is one that
    the policy's rules allow between the VS domain's type and the type of
    the memory object that holds the authority's frame. *)
Theorem policy_sealed03_authorities_permitted :
  forall b s n policy labeling needs sp,
    seal03_with_policy b s n policy labeling needs = Some sp ->
    forall a perm, In a (s_authorities s) -> In perm (perms_of (au_rights a)) ->
      Policy.decide (swp3_validated sp)
        (Policy.subject_type (swp3_validated sp) (subject_of (au_domain a)))
        (Policy.object_type (swp3_validated sp) (frame_object s n (au_frame a)))
        Policy.class_memory perm = true.
Proof.
  intros b s n policy labeling needs sp H a perm Ha Hp.
  destruct (policy_seal03_requires_conformance _ _ _ _ _ _ _ H)
    as [checked [Hok [_ [_ [Hv [_ [_ [_ [_ [_ [H8 [_ [Hsp _]]]]]]]]]]]]].
  rewrite Hsp.
  destruct (Policy.validate_fields _ _ _ _ _ Hv) as [_ [_ [_ Hview]]].
  destruct (Policy.policy_a8_sound checked H8) as [Hgr _].
  destruct (domain_of_valid b s (au_domain a) Hok
              (proj1 (sealed_authority_rights b s a Hok Ha))) as [d [Hd Hid]].
  assert (Hin : In (memory_grant s n a) (Policy.rv_grants (Policy.v_view checked))).
  { rewrite Hview; cbn [Policy.rv_grants view_of_sealed].
    apply in_or_app; left; apply in_flat_map; exists d; split; [exact Hd |].
    unfold domain_grants; apply in_or_app; left; apply in_map.
    unfold domain_authorities; apply filter_In; split; [exact Ha |].
    rewrite Hid; apply N.eqb_refl. }
  exact (Hgr _ perm Hin Hp).
Qed.

(** General: under a policy seal, every further grant is in the validated
    view, and A8 has admitted each of its permissions, as it admits every
    other grant's. *)
Theorem policy_sealed03_further_permitted :
  forall b s n policy labeling needs sp,
    seal03_with_policy b s n policy labeling needs = Some sp ->
    forall g perm, In g (further_grants n) -> In perm (Policy.rg_perms g) ->
      In g (Policy.rv_grants (Policy.v_view (swp3_validated sp))) /\
      Policy.decide (swp3_validated sp)
        (Policy.subject_type (swp3_validated sp) (Policy.rg_subject g))
        (Policy.grant_target_type (swp3_validated sp) g)
        (Policy.rg_class g) perm = true.
Proof.
  intros b s n policy labeling needs sp H g perm Hg Hp.
  destruct (policy_seal03_requires_conformance _ _ _ _ _ _ _ H)
    as [checked [_ [_ [_ [Hv [_ [_ [_ [_ [_ [H8 [_ [Hsp _]]]]]]]]]]]]].
  rewrite Hsp.
  destruct (Policy.validate_fields _ _ _ _ _ Hv) as [_ [_ [_ Hview]]].
  assert (Hin : In g (Policy.rv_grants (Policy.v_view checked))).
  { rewrite Hview; cbn [Policy.rv_grants view_of_sealed].
    apply in_or_app; right; exact Hg. }
  split; [exact Hin |].
  exact (proj1 (Policy.policy_a8_sound checked H8) g perm Hin Hp).
Qed.

Definition is_some {A : Type} (o : option A) : bool :=
  match o with Some _ => true | None => false end.

(** General: for a sealed state that passes its checks, a grouping that
    tiles it, and a labeling of exactly its entities, the policy seal
    exists exactly when A1 and then A2 to A6 and A8 pass on the view. *)
Lemma seal03_exists_iff :
  forall b s n policy labeling needs,
    sealed_ok b s = true -> grouping_ok s n = true ->
    labeling_of_sealed s n labeling = true ->
    is_some (seal03_with_policy b s n policy labeling needs) =
    match Policy.validate policy labeling needs (view_of_sealed s n) with
    | Some checked => Policy.conforms checked
    | None => false
    end.
Proof.
  intros b s n policy labeling needs Hok Hg Hl.
  unfold seal03_with_policy; rewrite Hok, Hg, Hl; cbn [andb].
  destruct (Policy.validate policy labeling needs (view_of_sealed s n))
    as [checked|]; [destruct (Policy.conforms checked)|]; reflexivity.
Qed.

(** General: the grouping and the labeling's check do not read the
    further grants. *)
Lemma grouping_without_further :
  forall s n, grouping_ok s (without_further n) = grouping_ok s n.
Proof. reflexivity. Qed.

Lemma labeling_without_further :
  forall s n labeling,
    labeling_of_sealed s (without_further n) labeling =
    labeling_of_sealed s n labeling.
Proof. reflexivity. Qed.

(** * The two instances, by computation *)

(** By computation, a fact of each instance: the grouping tiles te-poc's
    and anchor's sealed states. *)
Theorem grouping_te_poc : grouping_ok te_poc_sealed te_poc_names = true.
Proof. vm_compute; reflexivity. Qed.

Theorem grouping_anchor : grouping_ok anchor_sealed anchor_names = true.
Proof. vm_compute; reflexivity. Qed.

(** By computation, a fact of te-poc's instance: the view of its sealed
    state is instance2's, as sets, in every part; and instance2's labeling
    is of exactly its sealed state's entities. *)
Theorem view_te_poc :
  view_same (view_of_sealed te_poc_sealed te_poc_names)
    (Policy.ri_view Instances.instance2) = true /\
  labeling_of_sealed te_poc_sealed te_poc_names
    (Policy.ri_labeling Instances.instance2) = true.
Proof. split; vm_compute; reflexivity. Qed.

(** By computation, a fact of anchor's instance: likewise with instance3,
    its management grant a further input. Of the view's grants, that one
    is on both sides from translate; the others are from the sealed
    state. *)
Theorem view_anchor :
  view_same (view_of_sealed anchor_sealed anchor_names)
    (Policy.ri_view Instances.instance3) = true /\
  labeling_of_sealed anchor_sealed anchor_names
    (Policy.ri_labeling Instances.instance3) = true.
Proof. split; vm_compute; reflexivity. Qed.

(** By computation, a fact of te-poc's instance: its policy seal, with
    instance2's policy, labeling, and need sets under the profile's bounds,
    passes A1 to A6 and A8 on the Model 0.3 view. The sealed state's checks
    are accepted_te_poc's, the grouping and the labeling grouping_te_poc's
    and view_te_poc's; A1 to A8 are computed. The seals are written out in
    full in these statements: a name for a seal would have the proof
    checker compute the seal to compare the two. *)
Theorem policy_sealed_te_poc :
  is_some (seal03_with_policy mvp_bounds te_poc_sealed te_poc_names
             (Policy.ri_policy Instances.instance2)
             (Policy.ri_labeling Instances.instance2)
             (Policy.ri_needs Instances.instance2)) = true.
Proof.
  rewrite (seal03_exists_iff _ _ _ _ _ _
             (validate_accepted_sealed_ok _ _ _ _ accepted_te_poc)
             grouping_te_poc (proj2 view_te_poc)).
  vm_compute; reflexivity.
Qed.

(** By computation, a fact of anchor's instance: its policy seal passes,
    with its management grant and without it. *)
Theorem policy_sealed_anchor :
  is_some (seal03_with_policy mvp_bounds anchor_sealed anchor_names
             (Policy.ri_policy Instances.instance3)
             (Policy.ri_labeling Instances.instance3)
             (Policy.ri_needs Instances.instance3)) = true /\
  is_some (seal03_with_policy mvp_bounds anchor_sealed
             (without_further anchor_names)
             (Policy.ri_policy Instances.instance3)
             (Policy.ri_labeling Instances.instance3)
             (Policy.ri_needs Instances.instance3)) = true.
Proof.
  pose proof (validate_accepted_sealed_ok _ _ _ _ accepted_anchor) as Hok.
  split.
  - rewrite (seal03_exists_iff _ _ _ _ _ _ Hok grouping_anchor (proj2 view_anchor)).
    vm_compute; reflexivity.
  - rewrite (seal03_exists_iff _ _ _ _ _ _ Hok
               (eq_trans (grouping_without_further _ _) grouping_anchor)
               (eq_trans (labeling_without_further _ _ _) (proj2 view_anchor))).
    vm_compute; reflexivity.
Qed.

(** By computation, a fact of anchor's instance: its seals with and
    without its management grant, which differ in that grant alone, do not
    have one identity. The general policy_seal03_binds_further leaves the
    further grants' two identities to compute. *)
Theorem identity_binds_further_anchor :
  forall sp1 sp2,
    seal03_with_policy mvp_bounds anchor_sealed anchor_names
      (Policy.ri_policy Instances.instance3)
      (Policy.ri_labeling Instances.instance3)
      (Policy.ri_needs Instances.instance3) = Some sp1 ->
    seal03_with_policy mvp_bounds anchor_sealed (without_further anchor_names)
      (Policy.ri_policy Instances.instance3)
      (Policy.ri_labeling Instances.instance3)
      (Policy.ri_needs Instances.instance3) = Some sp2 ->
    swp3_configuration_identity sp1 <> swp3_configuration_identity sp2.
Proof.
  intros sp1 sp2 H1 H2; apply (policy_seal03_binds_further _ _ _ _ _ _ _ _ _ H1 H2).
  apply N.eqb_neq; vm_compute; reflexivity.
Qed.

(** General: a value that is_some holds of is one. *)
Lemma is_some_exists :
  forall (A : Type) (o : option A), is_some o = true -> exists x, o = Some x.
Proof. intros A [x|] H; [exists x; reflexivity | discriminate H]. Qed.

(** By computation, a fact of anchor's instance: its two configurations
    that differ in its management grant alone each seal, and they do not
    seal to one identity (policy_sealed_anchor and
    identity_binds_further_anchor). *)
Corollary anchor_grant_bound :
  exists sp1 sp2,
    seal03_with_policy mvp_bounds anchor_sealed anchor_names
      (Policy.ri_policy Instances.instance3)
      (Policy.ri_labeling Instances.instance3)
      (Policy.ri_needs Instances.instance3) = Some sp1 /\
    seal03_with_policy mvp_bounds anchor_sealed (without_further anchor_names)
      (Policy.ri_policy Instances.instance3)
      (Policy.ri_labeling Instances.instance3)
      (Policy.ri_needs Instances.instance3) = Some sp2 /\
    swp3_configuration_identity sp1 <> swp3_configuration_identity sp2.
Proof.
  destruct policy_sealed_anchor as [H1 H2].
  apply is_some_exists in H1 as [sp1 H1]; apply is_some_exists in H2 as [sp2 H2].
  exists sp1, sp2; split; [exact H1 | split; [exact H2 |]].
  exact (identity_binds_further_anchor sp1 sp2 H1 H2).
Qed.
