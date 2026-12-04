(* SPDX-License-Identifier: GPL-3.0-only *)
(*
 * Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
 *)

(*
 * Purpose: Architecture Model 0.3's validator (MVP M17;
 * planning/architecture-model-0.3.md, 4.3). It is the model's own: each
 * rule was written from what it must state, then read against the
 * monitor's validator, the accepted virt/be/manifest.c as the counted
 * rules of mvp/tools/port.py rewrite it. Its form: sort each list of the
 * input by its key; check the sorted input (rules 1 to 19); build the
 * sealed state from the sorted records, with its identity; check the
 * sealed state (rules 20 to 40); accept when nothing is found, and refuse
 * with every finding otherwise. Each rule is one definition, named by its
 * number in the page's two tables, and a finding is named by the C's
 * result for the same defect.
 *
 * Citations: before a definition that states a rule, a "reads" comment
 * names each accepted function that the rule was read against, and a
 * "port" comment each rule of the port tool that rewrites one of them;
 * tests/check-model03-citations.py reads both. The construction of the
 * sealed state and its identity carry theirs the same way.
 *
 * Differences by design from the ported C (the page's 4.3): the channels
 * are sorted by identifier, where the C keeps the proposal's order, so the
 * identity covers them in that order; a refusal carries every finding,
 * where the C returns its first; a list sorted by its key and strictly
 * increasing stands for the C's pairwise checks for duplicates; and the
 * model takes any number of VS domains, with identifiers 1 to
 * [b_domains], and an owner as a constructor, where the C has two named
 * VS domains and an owner mask (the identity folds the C's mask). As in
 * the C, a VS domain's hart is compared with the control hart and with the
 * other VS domains' harts, and not with the inventory's hart count.
 *
 * Without a rule of their own, by the representation: the C's checks of
 * null pointers; of a class or an owner mask out of range; of the count of
 * saved states and each saved state's agreement with its VS domain, since
 * a sealed VS domain holds its saved state's identifier and frame; and of
 * the derived state, whose properties are statements about the model's
 * derivation.
 *)

From Stdlib Require Import Bool List NArith.
Require Import Model03List Model03Repr.
Require Binding Policy.
Import ListNotations.
Local Open Scope N_scope.

(** * Helpers *)

(** One rule's verdict: nothing when it holds, its finding otherwise. *)
Definition check (holds : bool) (f : finding) : list finding :=
  if holds then [] else [f].

Lemma check_nil : forall holds f, check holds f = [] -> holds = true.
Proof. intros [] f H; [reflexivity | discriminate]. Qed.

Definition present {A : Type} (o : option A) : bool :=
  match o with Some _ => true | None => false end.

(** A base, a size, or a GPA fits below [word_limit]. *)
Definition word_limit (b : bounds) : N := 2 ^ b_word_bits b.

Definition aligned (b : bounds) (x : N) : bool := N.modulo x (b_page b) =? 0.

(** An extent that does not wrap past the word's width. *)
Definition no_wrap (b : bounds) (base size : N) : bool :=
  base + size <? word_limit b.

(* reads: virt/be/manifest.c:domain_is_valid *)
Definition domain_valid (b : bounds) (d : N) : bool :=
  (1 <=? d) && (d <=? b_domains b).

(** Valid rights: not empty, no bit beyond execute, and write only with
    read. The port drops the accepted refusal of write with execute, which
    rule 35 allows on a guest-code frame alone. *)
(* reads: virt/be/manifest.c:rights_are_valid *)
(* port: mvp/tools/port.py:virt/be/manifest.c:rights *)
Definition rights_valid (r : N) : bool :=
  negb (r =? 0) && (r <=? right_read + right_write + right_execute) &&
  (negb (has_right r right_write) || has_right r right_read).

(** The resource kinds whose frame class is fixed: the monitor's five. *)
(* reads: virt/be/manifest.c:fixed_frame_class *)
Definition fixed_kind (k : N) : bool := (1 <=? k) && (k <=? kind_saved_state).

Definition class_eqb (x y : fclass) : bool := class_code x =? class_code y.

(** The classes of the monitor's frames. *)
Definition monitor_class (c : fclass) : bool :=
  match c with
  | CMonitorCode | CMonitorData | CRootTable | CTrustedStack | CSavedState =>
      true
  | CPrivate | CShared | CGuestCode => false
  end.

(* reads: virt/be/manifest.c:owner_mask_for *)
Definition owner_mask (o : owner) : N :=
  match o with OMonitor => 1 | ODomain d => 2 ^ d | ONone => 0 end.

(** * The keys, and the sorted input *)

Definition res_ltb : resource -> resource -> bool := key_ltb res_id.
Definition rq_ltb : resource_request -> resource_request -> bool :=
  key_ltb rq_resource.
Definition dr_ltb : domain_request -> domain_request -> bool := key_ltb dr_id.

(** The channels' order, by identifier, is the first difference by
    design: the C keeps the proposal's order. *)
Definition cr_ltb : channel_request -> channel_request -> bool := key_ltb cr_id.

(* reads: virt/be/manifest.c:authority_before *)
Definition ar_key (a : authority_request) : N * N * N :=
  (ar_domain a, ar_gpa a, ar_resource a).

Definition ar_ltb : authority_request -> authority_request -> bool :=
  triple_ltb ar_key.

Definition sort_inventory (inv : inventory) : inventory :=
  mk_inventory (inv_version inv) (inv_arch inv) (inv_profile inv)
    (inv_hart_id inv) (inv_hart_count inv)
    (isort res_ltb (inv_resources inv)).

(* reads: virt/be/manifest.c:sort_frames *)
(* reads: virt/be/manifest.c:sort_authorities *)
Definition sort_proposal (p : proposal) : proposal :=
  mk_proposal (pr_id p) (pr_vocabulary p) (isort dr_ltb (pr_domains p))
    (isort rq_ltb (pr_resources p)) (isort ar_ltb (pr_authorities p))
    (isort cr_ltb (pr_channels p)) (pr_published_roots p)
    (pr_published_mappings p) (pr_published_active p).

(* reads: virt/be/manifest.c:find_resource *)
Definition find_resource (inv : inventory) (id : N) : option resource :=
  find (fun r => res_id r =? id) (inv_resources inv).

(* reads: virt/be/manifest.c:find_resource_request *)
Definition find_request (p : proposal) (id : N) : option resource_request :=
  find (fun q => rq_resource q =? id) (pr_resources p).

Definition kind_is (inv : inventory) (id kind : N) : bool :=
  match find_resource inv id with
  | Some r => res_kind r =? kind
  | None => false
  end.

(** * The rules on the input, after sorting *)

(** Rule 1: the inventory's version, architecture, profile, and control
    hart are the profile's, and its hart count is at least the profile's
    least. *)
(* reads: virt/be/manifest.c:be_check_inventory *)
(* port: mvp/tools/port.py:virt/be/manifest.c:profile *)
(* port: mvp/tools/port.py:virt/be/manifest.c:inventory-harts *)
Definition rule_01_inventory_profile (b : bounds) (inv : inventory)
    : list finding :=
  check ((inv_version inv =? b_version b) && (inv_arch inv =? b_arch b) &&
         (inv_profile inv =? b_profile b) &&
         (inv_hart_id inv =? b_control_hart b) &&
         (b_min_harts b <=? inv_hart_count inv)) FUnsupported.

(** Rule 2: the inventory holds from one resource to the profile's bound. *)
(* reads: virt/be/manifest.c:be_check_inventory *)
(* port: mvp/tools/port.py:virt/be/manifest.c:inventory-harts *)
Definition rule_02_inventory_size (b : bounds) (inv : inventory)
    : list finding :=
  check ((1 <=? len (inv_resources inv)) &&
         (len (inv_resources inv) <=? b_max_resources b)) FIncomplete.

(** Rule 3, of one resource: a nonzero identifier and size, a page-aligned
    base and size, no wrap, and a kind from 1 to 7. *)
Definition resource_shape_ok (b : bounds) (r : resource) : bool :=
  negb (res_id r =? 0) && negb (res_size r =? 0) && aligned b (res_base r) &&
  aligned b (res_size r) && no_wrap b (res_base r) (res_size r) &&
  (1 <=? res_kind r) && (res_kind r <=? kind_guest_code).

(* reads: virt/be/manifest.c:be_check_inventory *)
(* reads: virt/be/manifest.c:resource_extent_is_valid *)
Definition rule_03_resource_shape (b : bounds) (inv : inventory)
    : list finding :=
  check (forallb (resource_shape_ok b) (inv_resources inv)) FUnsupported.

(** Rule 4: the resources' identifiers are strictly increasing. *)
(* reads: virt/be/manifest.c:be_check_inventory *)
Definition rule_04_resource_ids (inv : inventory) : list finding :=
  check (pairwiseb res_ltb (inv_resources inv)) FDuplicateResource.

(** Rule 5: the resources' extents are pairwise disjoint. *)
(* reads: virt/be/manifest.c:be_check_inventory *)
Definition rule_05_resources_disjoint (inv : inventory) : list finding :=
  check (pairwiseb (fun x y => Binding.extents_disjointb (resource_extent x)
                                 (resource_extent y)) (inv_resources inv))
    FOverlappingResource.

(** Rule 6: at least one monitor-code and one monitor-data resource;
    exactly as many root tables, trusted stacks, saved states, and
    guest-code resources as VS domains; at most as many assignable
    resources as channels and VS domains together. *)
(* reads: virt/be/manifest.c:be_check_inventory *)
(* port: mvp/tools/port.py:virt/be/manifest.c:monitor-extents *)
(* port: mvp/tools/port.py:virt/be/manifest.c:assignable *)
Definition rule_06_resource_kinds (b : bounds) (inv : inventory)
    : list finding :=
  let n := b_domains b in
  let rs := inv_resources inv in
  let kind k := fun r => res_kind r =? k in
  check ((1 <=? count (kind kind_monitor_code) rs) &&
         (1 <=? count (kind kind_monitor_data) rs) &&
         (count (kind kind_root_table) rs =? n) &&
         (count (kind kind_trusted_stack) rs =? n) &&
         (count (kind kind_saved_state) rs =? n) &&
         (count (kind kind_assignable) rs <=? b_max_channels b + n) &&
         (count (kind kind_guest_code) rs =? n)) FIncomplete.

(** Rule 7: the proposal's identifier is nonzero, and its vocabulary is A
    or B. *)
(* reads: virt/be/manifest.c:be_canonicalize *)
Definition rule_07_proposal_header (p : proposal) : list finding :=
  check (negb (pr_id p =? 0) &&
         ((pr_vocabulary p =? vocabulary_a) ||
          (pr_vocabulary p =? vocabulary_b))) FUnsupported.

(** Rule 8: a request for each VS domain; one resource request for each
    resource; from one authority to the profile's bound; at most the
    profile's channels. *)
(* reads: virt/be/manifest.c:be_canonicalize *)
(* port: mvp/tools/port.py:virt/be/manifest.c:counts *)
Definition rule_08_proposal_counts (b : bounds) (inv : inventory)
    (p : proposal) : list finding :=
  check ((len (pr_domains p) =? b_domains b) &&
         (len (pr_resources p) =? len (inv_resources inv)) &&
         (1 <=? len (pr_authorities p)) &&
         (len (pr_authorities p) <=? b_max_authorities b) &&
         (len (pr_channels p) <=? b_max_channels b)) FIncomplete.

(** Rule 9: the published roots, mappings, and active binding are zero. *)
(* reads: virt/be/manifest.c:be_canonicalize *)
Definition rule_09_published_zero (p : proposal) : list finding :=
  check ((pr_published_roots p =? 0) && (pr_published_mappings p =? 0) &&
         (pr_published_active p =? 0)) FDirectAuthority.

(** Rule 10: the resource requests' identifiers are strictly increasing. *)
(* reads: virt/be/manifest.c:canonicalize_frames *)
Definition rule_10_request_ids (p : proposal) : list finding :=
  check (pairwiseb rq_ltb (pr_resources p)) FDuplicateResource.

(** Rule 11, of one request: it names an inventory resource, with its base
    and size. *)
Definition request_matches (inv : inventory) (q : resource_request) : bool :=
  match find_resource inv (rq_resource q) with
  | Some r => (rq_base q =? res_base r) && (rq_size q =? res_size r)
  | None => false
  end.

(* reads: virt/be/manifest.c:canonicalize_frames *)
Definition rule_11_request_resource (inv : inventory) (p : proposal)
    : list finding :=
  check (forallb (request_matches inv) (pr_resources p)) FInventoryClosure.

(** Rule 12, of one request whose resource exists: a resource of a fixed
    kind keeps its kind as its class and has no owner; an assignable
    resource requested private has a valid VS domain as its owner, and one
    requested shared has none; a guest-code resource has a valid VS domain
    as its owner; any other class is excluded. *)
Definition request_class_findings (b : bounds) (inv : inventory)
    (q : resource_request) : list finding :=
  match find_resource inv (rq_resource q) with
  | None => []
  | Some r =>
      if fixed_kind (res_kind r) then
        check ((rq_class q =? res_kind r) && (rq_owner q =? 0))
          FExcludedMapping
      else if (res_kind r =? kind_assignable) &&
              (rq_class q =? class_code CPrivate) then
        check (domain_valid b (rq_owner q)) FPrivateOwner
      else if (res_kind r =? kind_assignable) &&
              (rq_class q =? class_code CShared) then
        check (rq_owner q =? 0) FUndeclaredShared
      else if (res_kind r =? kind_guest_code) &&
              (rq_class q =? class_code CGuestCode) then
        check (domain_valid b (rq_owner q)) FPrivateOwner
      else [FExcludedMapping]
  end.

(* reads: virt/be/manifest.c:canonicalize_frames *)
(* reads: virt/be/manifest.c:fixed_frame_class *)
Definition rule_12_request_class (b : bounds) (inv : inventory)
    (p : proposal) : list finding :=
  flat_map (request_class_findings b inv) (pr_resources p).

(** Rule 13: every inventory resource has a request. *)
(* reads: virt/be/manifest.c:canonicalize_frames *)
Definition rule_13_inventory_requested (inv : inventory) (p : proposal)
    : list finding :=
  check (forallb (fun r => present (find_request p (res_id r)))
           (inv_resources inv)) FInventoryClosure.

(** Rule 14: each VS domain's identifier is from 1 to [b_domains]. *)
(* reads: virt/be/manifest.c:canonicalize_domains *)
(* reads: virt/be/manifest.c:domain_is_valid *)
Definition rule_14_domain_ids_valid (b : bounds) (p : proposal)
    : list finding :=
  check (forallb (fun d => domain_valid b (dr_id d)) (pr_domains p))
    FUnsupported.

(** Rule 15: the VS domain requests' identifiers are strictly
    increasing. *)
(* reads: virt/be/manifest.c:canonicalize_domains *)
Definition rule_15_domain_ids_order (p : proposal) : list finding :=
  check (pairwiseb dr_ltb (pr_domains p)) FBinding.

(** Rule 16, of one VS domain request: a nonzero vCPU, root identifier,
    root resource, VMID, stack resource, saved state's identifier, and
    saved state's resource; a VMID below the profile's limit; a hart that
    is not the control hart; a console grant of 0 or 1; and root, stack,
    and saved-state resources of the kinds root table, trusted stack, and
    saved state. *)
Definition domain_request_ok (b : bounds) (inv : inventory)
    (d : domain_request) : bool :=
  negb (dr_vcpu d =? 0) && negb (dr_root_id d =? 0) &&
  negb (dr_root_resource d =? 0) && negb (dr_vmid d =? 0) &&
  (dr_vmid d <? b_vmid_limit b) && negb (dr_hart d =? inv_hart_id inv) &&
  (dr_console d <=? 1) && negb (dr_stack_resource d =? 0) &&
  negb (dr_saved_id d =? 0) && negb (dr_saved_resource d =? 0) &&
  kind_is inv (dr_root_resource d) kind_root_table &&
  kind_is inv (dr_stack_resource d) kind_trusted_stack &&
  kind_is inv (dr_saved_resource d) kind_saved_state.

(* reads: virt/be/manifest.c:canonicalize_domains *)
(* port: mvp/tools/port.py:virt/be/manifest.c:domain-binding *)
(* port: mvp/tools/port.py:virt/be/manifest.c:request-console *)
Definition rule_16_domain_request (b : bounds) (inv : inventory)
    (p : proposal) : list finding :=
  check (forallb (domain_request_ok b inv) (pr_domains p)) FBinding.

(** Rule 17, of two VS domain requests: they differ in vCPU, VMID, hart,
    root identifier, root resource, stack resource, saved state's
    identifier, and saved state's resource. *)
Definition domain_requests_differ (x y : domain_request) : bool :=
  negb (dr_vcpu x =? dr_vcpu y) && negb (dr_vmid x =? dr_vmid y) &&
  negb (dr_hart x =? dr_hart y) && negb (dr_root_id x =? dr_root_id y) &&
  negb (dr_root_resource x =? dr_root_resource y) &&
  negb (dr_stack_resource x =? dr_stack_resource y) &&
  negb (dr_saved_id x =? dr_saved_id y) &&
  negb (dr_saved_resource x =? dr_saved_resource y).

(* reads: virt/be/manifest.c:canonicalize_domains *)
(* port: mvp/tools/port.py:virt/be/manifest.c:domains-distinct *)
Definition rule_17_domain_requests_differ (p : proposal) : list finding :=
  check (pairwiseb domain_requests_differ (pr_domains p)) FBinding.

(** Rule 18: every authority request names a requested resource. *)
(* reads: virt/be/manifest.c:canonicalize_authorities *)
(* port: mvp/tools/port.py:virt/be/manifest.c:authorities *)
Definition rule_18_authority_resource (p : proposal) : list finding :=
  check (forallb (fun a => present (find_request p (ar_resource a)))
           (pr_authorities p)) FInventoryClosure.

(** Rule 19: every channel request names a requested resource. *)
(* reads: virt/be/manifest.c:canonicalize_channel *)
(* port: mvp/tools/port.py:virt/be/manifest.c:channels *)
Definition rule_19_channel_resource (p : proposal) : list finding :=
  check (forallb (fun c => present (find_request p (cr_resource c)))
           (pr_channels p)) FUndeclaredShared.

(** Every finding of the sorted input, rule by rule. *)
Definition raw_findings (b : bounds) (inv : inventory) (p : proposal)
    : list finding :=
  rule_01_inventory_profile b inv ++ rule_02_inventory_size b inv ++
  rule_03_resource_shape b inv ++ rule_04_resource_ids inv ++
  rule_05_resources_disjoint inv ++ rule_06_resource_kinds b inv ++
  rule_07_proposal_header p ++ rule_08_proposal_counts b inv p ++
  rule_09_published_zero p ++ rule_10_request_ids p ++
  rule_11_request_resource inv p ++ rule_12_request_class b inv p ++
  rule_13_inventory_requested inv p ++ rule_14_domain_ids_valid b p ++
  rule_15_domain_ids_order p ++ rule_16_domain_request b inv p ++
  rule_17_domain_requests_differ p ++ rule_18_authority_resource p ++
  rule_19_channel_resource p.

(** * The sealed state, from the sorted records *)

(** A VS domain's binding, its hart and its console grant among it. *)
(* reads: virt/be/manifest.c:canonicalize_domains *)
(* port: mvp/tools/port.py:virt/be/manifest.c:domain-hart *)
(* port: mvp/tools/port.py:virt/be/manifest.c:domain-console *)
Definition vsdomain_of (d : domain_request) : vsdomain :=
  mk_vsdomain (dr_id d) (dr_vcpu d) (dr_root_id d) (dr_root_resource d)
    (dr_vmid d) (dr_stack_resource d) (dr_saved_id d) (dr_saved_resource d)
    (dr_hart d) (dr_console d).

(** A frame, its class and owner the request's: the owner of a private or
    a guest-code frame is the request's VS domain, a shared frame has
    none, and the monitor owns every other. *)
(* reads: virt/be/manifest.c:canonicalize_frames *)
Definition frame_of_request (q : resource_request) : frame :=
  let c := class_of_code (rq_class q) in
  mk_frame (rq_resource q) (Binding.mk_extent (rq_base q) (rq_size q)) c
    (match c with
     | CPrivate | CGuestCode => ODomain (rq_owner q)
     | CShared => ONone
     | CMonitorCode | CMonitorData | CRootTable | CTrustedStack
     | CSavedState => OMonitor
     end).

(* reads: virt/be/manifest.c:canonicalize_authorities *)
Definition authority_of (a : authority_request) : authority :=
  mk_authority (ar_domain a) (ar_gpa a) (ar_resource a) (ar_rights a).

(* reads: virt/be/manifest.c:canonicalize_channel *)
Definition channel_of (c : channel_request) : channel :=
  mk_channel (cr_id c) (cr_source c) (cr_target c) (cr_resource c)
    (cr_source_rights c) (cr_target_rights c).

(** The identity folds each field as eight little-endian bytes, with
    Policy.v's 64-bit FNV-1a helpers. *)
(* reads: virt/be/manifest.c:identity_u64 *)
(* reads: virt/be/manifest.c:identity_byte *)
Definition fnv_u64 (h w : N) : N := Policy.fnv_bytes 8 h w.

Definition fnv_words (h : N) (ws : list N) : N := fold_left fnv_u64 ws h.

(** The identity of a sealed state: every field but the identity, in the
    C's order. The saved states' part folds, for each VS domain, its saved
    state's identifier, its own identifier as the saved state's owner, and
    the saved state's frame. *)
(* reads: virt/be/manifest.c:be_configuration_identity *)
(* port: mvp/tools/port.py:virt/be/manifest.c:identity-harts *)
(* port: mvp/tools/port.py:virt/be/manifest.c:identity-hart *)
(* port: mvp/tools/port.py:virt/be/manifest.c:identity-console *)
Definition identity (s : sealed) : N :=
  let h := fnv_words Policy.fnv_offset
             [s_version s; s_arch s; s_profile s; s_hart_id s;
              s_hart_count s; len (s_domains s)] in
  let h := fold_left (fun h d =>
             fnv_words h [vd_id d; vd_vcpu d; vd_root_id d; vd_root_frame d;
                          vd_vmid d; vd_stack_frame d; vd_saved_id d;
                          vd_saved_frame d; vd_hart d; vd_console d])
             (s_domains s) h in
  let h := fnv_u64 h (len (s_frames s)) in
  let h := fold_left (fun h f =>
             fnv_words h [fr_id f; fr_base f; fr_size f;
                          class_code (fr_class f); owner_mask (fr_owner f)])
             (s_frames s) h in
  let h := fnv_u64 h (len (s_authorities s)) in
  let h := fold_left (fun h a =>
             fnv_words h [au_domain a; au_gpa a; au_frame a; au_rights a])
             (s_authorities s) h in
  let h := fnv_u64 h (len (s_domains s)) in
  let h := fold_left (fun h d =>
             fnv_words h [vd_saved_id d; vd_id d; vd_saved_frame d])
             (s_domains s) h in
  let h := fnv_u64 h (len (s_channels s)) in
  fold_left (fun h c =>
      fnv_words h [ch_id c; ch_source c; ch_target c; ch_frame c;
                   ch_source_rights c; ch_target_rights c]) (s_channels s) h.

(** The sealed state of a sorted input, with a given identity. *)
(* reads: virt/be/manifest.c:be_canonicalize *)
(* port: mvp/tools/port.py:virt/be/manifest.c:canonical-harts *)
Definition seal_with (inv : inventory) (p : proposal) (id : N) : sealed :=
  mk_sealed (inv_version inv) (inv_arch inv) (inv_profile inv)
    (inv_hart_id inv) (inv_hart_count inv) id
    (map vsdomain_of (pr_domains p)) (map frame_of_request (pr_resources p))
    (map authority_of (pr_authorities p)) (map channel_of (pr_channels p)).

(** The sealed state with its identity, computed from its own fields. *)
Definition seal_of (inv : inventory) (p : proposal) : sealed :=
  seal_with inv p (identity (seal_with inv p 0)).

(** * Lookups in the sealed state *)

(* reads: virt/be/manifest.c:find_frame *)
Definition frame_of_id (s : sealed) (id : N) : option frame :=
  find (fun f => fr_id f =? id) (s_frames s).

(** The first channel that names a frame. *)
Definition channel_of_frame (s : sealed) (fid : N) : option channel :=
  find (fun c => ch_frame c =? fid) (s_channels s).

Definition frame_has_class (s : sealed) (id : N) (c : fclass) : bool :=
  match frame_of_id s id with
  | Some f => class_eqb (fr_class f) c
  | None => false
  end.

(** A frame's size, and zero for a frame that the state does not have. *)
Definition frame_size_of (s : sealed) (id : N) : N :=
  match frame_of_id s id with Some f => fr_size f | None => 0 end.

Definition owner_is (f : frame) (d : N) : bool :=
  match fr_owner f with ODomain e => e =? d | OMonitor | ONone => false end.

Definition class_count (s : sealed) (c : fclass) : N :=
  count (fun f => class_eqb (fr_class f) c) (s_frames s).

(** The VS domains' identifiers, 1 to [n]. *)
Definition domain_ids (n : N) : list N := map N.of_nat (seq 1 (N.to_nat n)).

(* reads: virt/be/manifest.c:authority_before *)
Definition au_key (a : authority) : N * N * N :=
  (au_domain a, au_gpa a, au_frame a).

(** * The rules on the sealed state *)

(** Rule 20: rule 1, of the sealed state. *)
(* reads: virt/be/manifest.c:be_check_canonical *)
(* port: mvp/tools/port.py:virt/be/manifest.c:profile *)
(* port: mvp/tools/port.py:virt/be/manifest.c:canonical-counts *)
Definition rule_20_sealed_profile (b : bounds) (s : sealed) : list finding :=
  check ((s_version s =? b_version b) && (s_arch s =? b_arch b) &&
         (s_profile s =? b_profile b) && (s_hart_id s =? b_control_hart b) &&
         (b_min_harts b <=? s_hart_count s)) FUnsupported.

(** Rule 21: a VS domain for each of [b_domains]; from one frame to the
    profile's bound; from one authority to its bound; at most the
    profile's channels. *)
(* reads: virt/be/manifest.c:be_check_canonical *)
(* port: mvp/tools/port.py:virt/be/manifest.c:canonical-counts *)
(* port: mvp/tools/port.py:virt/be/manifest.c:canonical-channels *)
Definition rule_21_sealed_counts (b : bounds) (s : sealed) : list finding :=
  check ((len (s_domains s) =? b_domains b) && (1 <=? len (s_frames s)) &&
         (len (s_frames s) <=? b_max_resources b) &&
         (1 <=? len (s_authorities s)) &&
         (len (s_authorities s) <=? b_max_authorities b) &&
         (len (s_channels s) <=? b_max_channels b)) FIncomplete.

(** Rule 22, of one frame: a nonzero identifier and size, a page-aligned
    base and size, and no wrap (else UNSUPPORTED); a private or a
    guest-code frame owned by one valid VS domain, and a frame of a
    monitor class by the monitor (else PRIVATE_OWNER); a shared frame with
    no owner (else UNDECLARED_SHARED). *)
Definition frame_findings (b : bounds) (f : frame) : list finding :=
  check (negb (fr_id f =? 0) && negb (fr_size f =? 0) &&
         aligned b (fr_base f) && aligned b (fr_size f) &&
         no_wrap b (fr_base f) (fr_size f)) FUnsupported ++
  match fr_class f, fr_owner f with
  | CPrivate, ODomain d | CGuestCode, ODomain d =>
      check (domain_valid b d) FPrivateOwner
  | CPrivate, _ | CGuestCode, _ => [FPrivateOwner]
  | CShared, ONone => []
  | CShared, _ => [FUndeclaredShared]
  | _, OMonitor => []
  | _, _ => [FPrivateOwner]
  end.

(* reads: virt/be/manifest.c:check_canonical_frames *)
Definition rule_22_frame_shape (b : bounds) (s : sealed) : list finding :=
  flat_map (frame_findings b) (s_frames s).

(** Rule 23: the frames' identifiers are strictly increasing. *)
(* reads: virt/be/manifest.c:check_canonical_frames *)
Definition rule_23_frame_ids (s : sealed) : list finding :=
  check (pairwiseb (key_ltb fr_id) (s_frames s)) FDuplicateResource.

(** Rule 24: the frames are pairwise disjoint. *)
(* reads: virt/be/manifest.c:check_canonical_frames *)
Definition rule_24_frames_disjoint (s : sealed) : list finding :=
  check (pairwiseb (fun x y => Binding.extents_disjointb (fr_extent x)
                                 (fr_extent y)) (s_frames s))
    FOverlappingResource.

(** Rule 25: at least one monitor-code and one monitor-data frame; exactly
    as many root-table, trusted-stack, saved-state, and guest-code frames
    as VS domains; at most as many private frames; as many shared frames
    as channels. *)
(* reads: virt/be/manifest.c:check_canonical_frames *)
(* port: mvp/tools/port.py:virt/be/manifest.c:monitor-extents *)
(* port: mvp/tools/port.py:virt/be/manifest.c:assignable-frames *)
Definition rule_25_frame_classes (b : bounds) (s : sealed) : list finding :=
  let n := b_domains b in
  check ((1 <=? class_count s CMonitorCode) &&
         (1 <=? class_count s CMonitorData) &&
         (class_count s CRootTable =? n) &&
         (class_count s CTrustedStack =? n) &&
         (class_count s CSavedState =? n) &&
         (class_count s CPrivate <=? n) &&
         (class_count s CShared =? len (s_channels s)) &&
         (class_count s CGuestCode =? n)) FIncomplete.

(** Rule 26: the VS domains' identifiers are 1 to [b_domains], in
    order. *)
(* reads: virt/be/manifest.c:check_canonical_domains *)
Definition rule_26_domain_ids (b : bounds) (s : sealed) : list finding :=
  check (nlist_eqb (map vd_id (s_domains s)) (domain_ids (b_domains b)))
    FBinding.

(** Rule 27, of one sealed VS domain: rule 16, its root, stack, and saved
    state named by frame and class. *)
Definition vsdomain_ok (b : bounds) (s : sealed) (d : vsdomain) : bool :=
  negb (vd_vcpu d =? 0) && negb (vd_root_id d =? 0) &&
  negb (vd_vmid d =? 0) && (vd_vmid d <? b_vmid_limit b) &&
  negb (vd_hart d =? s_hart_id s) && (vd_console d <=? 1) &&
  negb (vd_saved_id d =? 0) &&
  frame_has_class s (vd_root_frame d) CRootTable &&
  frame_has_class s (vd_stack_frame d) CTrustedStack &&
  frame_has_class s (vd_saved_frame d) CSavedState.

(* reads: virt/be/manifest.c:check_canonical_domains *)
(* port: mvp/tools/port.py:virt/be/manifest.c:canonical-binding *)
(* port: mvp/tools/port.py:virt/be/manifest.c:canonical-console *)
Definition rule_27_domain_binding (b : bounds) (s : sealed) : list finding :=
  check (forallb (vsdomain_ok b s) (s_domains s)) FBinding.

(** Rule 28, of two sealed VS domains: rule 17. *)
Definition vsdomains_differ (x y : vsdomain) : bool :=
  negb (vd_vcpu x =? vd_vcpu y) && negb (vd_vmid x =? vd_vmid y) &&
  negb (vd_hart x =? vd_hart y) && negb (vd_root_id x =? vd_root_id y) &&
  negb (vd_root_frame x =? vd_root_frame y) &&
  negb (vd_stack_frame x =? vd_stack_frame y) &&
  negb (vd_saved_id x =? vd_saved_id y) &&
  negb (vd_saved_frame x =? vd_saved_frame y).

(* reads: virt/be/manifest.c:check_canonical_domains *)
(* port: mvp/tools/port.py:virt/be/manifest.c:canonical-distinct *)
Definition rule_28_domains_differ (s : sealed) : list finding :=
  check (pairwiseb vsdomains_differ (s_domains s)) FBinding.

(** Rule 29, of one channel: a nonzero identifier; a source and a target
    that are valid and different; the source's rights read and write, the
    target's read. *)
Definition channel_ok (b : bounds) (c : channel) : bool :=
  negb (ch_id c =? 0) && domain_valid b (ch_source c) &&
  domain_valid b (ch_target c) && negb (ch_source c =? ch_target c) &&
  (ch_source_rights c =? right_read + right_write) &&
  (ch_target_rights c =? right_read).

(* reads: virt/be/manifest.c:canonicalize_channel *)
(* reads: virt/be/manifest.c:check_canonical_channel *)
(* port: mvp/tools/port.py:virt/be/manifest.c:channels *)
(* port: mvp/tools/port.py:virt/be/manifest.c:check-channels *)
Definition rule_29_channel_rights (b : bounds) (s : sealed) : list finding :=
  check (forallb (channel_ok b) (s_channels s)) FChannelRights.

(** Rule 30: each channel's frame is shared; the channels' identifiers
    are strictly increasing; no two channels name one frame. *)
(* reads: virt/be/manifest.c:canonicalize_channel *)
(* reads: virt/be/manifest.c:check_canonical_channel *)
(* port: mvp/tools/port.py:virt/be/manifest.c:channels *)
(* port: mvp/tools/port.py:virt/be/manifest.c:check-channels *)
Definition rule_30_channel_frames (s : sealed) : list finding :=
  check (forallb (fun c => frame_has_class s (ch_frame c) CShared)
           (s_channels s) &&
         pairwiseb (key_ltb ch_id) (s_channels s) &&
         pairwiseb (fun x y => negb (ch_frame x =? ch_frame y))
           (s_channels s)) FUndeclaredShared.

(** Rule 31: the authorities are strictly increasing by VS domain, GPA,
    and frame. *)
(* reads: virt/be/manifest.c:check_canonical_authorities *)
(* port: mvp/tools/port.py:virt/be/manifest.c:check-authorities *)
Definition rule_31_authority_order (s : sealed) : list finding :=
  check (pairwiseb (triple_ltb au_key) (s_authorities s)) FUndeclaredMapping.

(** Rule 32: each authority names a sealed frame. *)
(* reads: virt/be/manifest.c:check_canonical_authorities *)
(* port: mvp/tools/port.py:virt/be/manifest.c:check-authorities *)
Definition rule_32_authority_frame (s : sealed) : list finding :=
  check (forallb (fun a => present (frame_of_id s (au_frame a)))
           (s_authorities s)) FUndeclaredMapping.

(** Rule 33, of one authority whose frame exists: a valid VS domain; a
    page-aligned GPA; no wrap of the GPA plus the frame's size; valid
    rights. An authority without a frame is rule 32's. *)
Definition authority_shape_ok (b : bounds) (s : sealed) (a : authority)
    : bool :=
  match frame_of_id s (au_frame a) with
  | Some f =>
      domain_valid b (au_domain a) && aligned b (au_gpa a) &&
      no_wrap b (au_gpa a) (fr_size f) && rights_valid (au_rights a)
  | None => true
  end.

(* reads: virt/be/manifest.c:canonicalize_authorities *)
(* reads: virt/be/manifest.c:check_canonical_authorities *)
(* reads: virt/be/manifest.c:rights_are_valid *)
(* port: mvp/tools/port.py:virt/be/manifest.c:rights *)
(* port: mvp/tools/port.py:virt/be/manifest.c:authorities *)
(* port: mvp/tools/port.py:virt/be/manifest.c:check-authorities *)
Definition rule_33_authority_shape (b : bounds) (s : sealed) : list finding :=
  check (forallb (authority_shape_ok b s) (s_authorities s)) FUnsupported.

(** Rule 34, of one authority on a private frame: its VS domain owns the
    frame (else PRIVATE_OWNER), and it gives no execute (else
    EXCESS_RIGHTS). *)
Definition private_findings (s : sealed) (a : authority) : list finding :=
  match frame_of_id s (au_frame a) with
  | Some f =>
      match fr_class f with
      | CPrivate =>
          check (owner_is f (au_domain a)) FPrivateOwner ++
          check (negb (has_right (au_rights a) right_execute)) FExcessRights
      | _ => []
      end
  | None => []
  end.

(* reads: virt/be/manifest.c:canonicalize_authorities *)
(* reads: virt/be/manifest.c:check_canonical_authorities *)
(* port: mvp/tools/port.py:virt/be/manifest.c:authorities *)
(* port: mvp/tools/port.py:virt/be/manifest.c:check-authorities *)
Definition rule_34_private_authority (s : sealed) : list finding :=
  flat_map (private_findings s) (s_authorities s).

(** Rule 35, of one authority on a guest-code frame: its VS domain owns
    the frame (else PRIVATE_OWNER), and its rights include read and
    execute (else EXCESS_RIGHTS). *)
Definition guest_code_findings (s : sealed) (a : authority) : list finding :=
  match frame_of_id s (au_frame a) with
  | Some f =>
      match fr_class f with
      | CGuestCode =>
          check (owner_is f (au_domain a)) FPrivateOwner ++
          check (has_right (au_rights a) right_read &&
                 has_right (au_rights a) right_execute) FExcessRights
      | _ => []
      end
  | None => []
  end.

(* reads: virt/be/manifest.c:canonicalize_authorities *)
(* reads: virt/be/manifest.c:check_canonical_authorities *)
(* port: mvp/tools/port.py:virt/be/manifest.c:authorities *)
(* port: mvp/tools/port.py:virt/be/manifest.c:check-authorities *)
Definition rule_35_guest_code_authority (s : sealed) : list finding :=
  flat_map (guest_code_findings s) (s_authorities s).

(** Rule 36, of one authority on a shared frame: a channel holds the frame
    (else UNDECLARED_SHARED); its VS domain is the channel's source, with
    the source's rights, or its target, with the target's (else
    CHANNEL_RIGHTS); an authority of neither end is UNDECLARED_SHARED. *)
Definition shared_findings (s : sealed) (a : authority) : list finding :=
  match frame_of_id s (au_frame a) with
  | Some f =>
      match fr_class f with
      | CShared =>
          match channel_of_frame s (fr_id f) with
          | None => [FUndeclaredShared]
          | Some c =>
              if au_domain a =? ch_source c then
                check (au_rights a =? ch_source_rights c) FChannelRights
              else if au_domain a =? ch_target c then
                check (au_rights a =? ch_target_rights c) FChannelRights
              else [FUndeclaredShared]
          end
      | _ => []
      end
  | None => []
  end.

(* reads: virt/be/manifest.c:canonicalize_authorities *)
(* reads: virt/be/manifest.c:check_canonical_authorities *)
(* port: mvp/tools/port.py:virt/be/manifest.c:authorities *)
(* port: mvp/tools/port.py:virt/be/manifest.c:check-authorities *)
Definition rule_36_shared_authority (s : sealed) : list finding :=
  flat_map (shared_findings s) (s_authorities s).

(** Rule 37: no authority on a frame of a monitor class. *)
(* reads: virt/be/manifest.c:canonicalize_authorities *)
(* reads: virt/be/manifest.c:check_canonical_authorities *)
(* port: mvp/tools/port.py:virt/be/manifest.c:authorities *)
(* port: mvp/tools/port.py:virt/be/manifest.c:check-authorities *)
Definition rule_37_monitor_authority (s : sealed) : list finding :=
  check (forallb (fun a => match frame_of_id s (au_frame a) with
                           | Some f => negb (monitor_class (fr_class f))
                           | None => true
                           end) (s_authorities s)) FExcludedMapping.

(** Rule 38, of two authorities: of one VS domain, they name one frame or
    overlapping GPA ranges. *)
Definition collide (s : sealed) (x y : authority) : bool :=
  (au_domain x =? au_domain y) &&
  ((au_frame x =? au_frame y) ||
   ((au_gpa x <? au_gpa y + frame_size_of s (au_frame y)) &&
    (au_gpa y <? au_gpa x + frame_size_of s (au_frame x)))).

(* reads: virt/be/manifest.c:canonicalize_authorities *)
(* reads: virt/be/manifest.c:check_canonical_authorities *)
(* port: mvp/tools/port.py:virt/be/manifest.c:authorities *)
(* port: mvp/tools/port.py:virt/be/manifest.c:check-authorities *)
Definition rule_38_authorities_collide (s : sealed) : list finding :=
  check (pairwiseb (fun x y => negb (collide s x y)) (s_authorities s))
    FUndeclaredMapping.

(** Rule 39: each VS domain has exactly one guest-code authority, and
    there are two shared authorities for each channel. *)
Definition guest_code_authorities (s : sealed) (d : N) : N :=
  count (fun a => (au_domain a =? d) &&
                  frame_has_class s (au_frame a) CGuestCode)
    (s_authorities s).

(* reads: virt/be/manifest.c:check_canonical_authorities *)
(* port: mvp/tools/port.py:virt/be/manifest.c:check-authorities *)
Definition rule_39_authority_counts (s : sealed) : list finding :=
  check (forallb (fun d => guest_code_authorities s (vd_id d) =? 1)
           (s_domains s) &&
         (count (fun a => frame_has_class s (au_frame a) CShared)
            (s_authorities s) =? 2 * len (s_channels s))) FIncomplete.

(** Rule 40: the sealed identity is nonzero and equals the identity
    computed again. *)
(* reads: virt/be/manifest.c:be_check_canonical *)
(* reads: virt/be/manifest.c:be_configuration_identity *)
(* port: mvp/tools/port.py:virt/be/manifest.c:identity-harts *)
(* port: mvp/tools/port.py:virt/be/manifest.c:identity-hart *)
(* port: mvp/tools/port.py:virt/be/manifest.c:identity-console *)
Definition rule_40_integrity (s : sealed) : list finding :=
  check ((s_identity s =? identity s) && negb (s_identity s =? 0))
    FIntegrity.

(** Every finding of the sealed state but its identity's, rule by rule. *)
Definition sealed_checks (b : bounds) (s : sealed) : list finding :=
  rule_20_sealed_profile b s ++ rule_21_sealed_counts b s ++
  rule_22_frame_shape b s ++ rule_23_frame_ids s ++
  rule_24_frames_disjoint s ++ rule_25_frame_classes b s ++
  rule_26_domain_ids b s ++ rule_27_domain_binding b s ++
  rule_28_domains_differ s ++ rule_29_channel_rights b s ++
  rule_30_channel_frames s ++ rule_31_authority_order s ++
  rule_32_authority_frame s ++ rule_33_authority_shape b s ++
  rule_34_private_authority s ++ rule_35_guest_code_authority s ++
  rule_36_shared_authority s ++ rule_37_monitor_authority s ++
  rule_38_authorities_collide s ++ rule_39_authority_counts s.

(** Every finding of the sealed state. *)
Definition sealed_findings (b : bounds) (s : sealed) : list finding :=
  sealed_checks b s ++ rule_40_integrity s.

(** A sealed state passes every check of the sealed state. *)
Definition sealed_ok (b : bounds) (s : sealed) : bool :=
  match sealed_findings b s with [] => true | _ :: _ => false end.

(** * The validator *)

(** The half of rule 40 that a state built by [seal_of] can fail: its
    identity is the one computed from its own fields
    ([seal_of_identity]), so only its being zero is checked again. *)
Definition identity_nonzero (s : sealed) : list finding :=
  check (negb (s_identity s =? 0)) FIntegrity.

(** The validator computes the identity once; [validate_identity_once]
    states that its result is the one with every check of the sealed
    state, rule 40 whole. *)
Definition validate (b : bounds) (inv : inventory) (p : proposal) : result :=
  let inv := sort_inventory inv in
  let p := sort_proposal p in
  let s := seal_of inv p in
  match raw_findings b inv p ++ sealed_checks b s ++ identity_nonzero s with
  | [] => Accepted s
  | fs => Refused fs
  end.

(** * The validator's form *)

(** The identity reads no identity field. *)
Lemma identity_seal_with :
  forall inv p x y, identity (seal_with inv p x) = identity (seal_with inv p y).
Proof. reflexivity. Qed.

Lemma seal_of_identity :
  forall inv p, identity (seal_of inv p) = s_identity (seal_of inv p).
Proof.
  intros inv p; exact (identity_seal_with inv p _ 0).
Qed.

Lemma rule_40_seal_of :
  forall inv p,
    rule_40_integrity (seal_of inv p) = identity_nonzero (seal_of inv p).
Proof.
  intros inv p; unfold rule_40_integrity, identity_nonzero.
  rewrite <- seal_of_identity, N.eqb_refl; reflexivity.
Qed.

(** The result of [validate] is the one with rule 40 whole: the page's
    4.8, the identity computed once. *)
Theorem validate_identity_once :
  forall b inv p,
    validate b inv p =
    match raw_findings b (sort_inventory inv) (sort_proposal p) ++
          sealed_findings b (seal_of (sort_inventory inv) (sort_proposal p))
    with
    | [] => Accepted (seal_of (sort_inventory inv) (sort_proposal p))
    | fs => Refused fs
    end.
Proof.
  intros b inv p; unfold validate, sealed_findings; cbv zeta.
  rewrite rule_40_seal_of; reflexivity.
Qed.

(** An accepted input has no finding, and its sealed state is built from
    the sorted input. *)
Theorem validate_accepted_raw :
  forall b inv p s, validate b inv p = Accepted s ->
    raw_findings b (sort_inventory inv) (sort_proposal p) = [] /\
    s = seal_of (sort_inventory inv) (sort_proposal p).
Proof.
  intros b inv p s H; rewrite validate_identity_once in H.
  destruct (raw_findings b (sort_inventory inv) (sort_proposal p) ++
            sealed_findings b (seal_of (sort_inventory inv)
                                 (sort_proposal p))) as [|f fs] eqn:E;
    [|discriminate].
  injection H as H; subst s.
  apply app_eq_nil in E as [E _]; split; [exact E | reflexivity].
Qed.

(** An accepted input's sealed state passes every check of the sealed
    state. *)
Theorem validate_accepted_sealed_ok :
  forall b inv p s, validate b inv p = Accepted s -> sealed_ok b s = true.
Proof.
  intros b inv p s H; rewrite validate_identity_once in H.
  destruct (raw_findings b (sort_inventory inv) (sort_proposal p) ++
            sealed_findings b (seal_of (sort_inventory inv)
                                 (sort_proposal p))) as [|f fs] eqn:E;
    [|discriminate].
  injection H as H; subst s.
  apply app_eq_nil in E as [_ E].
  unfold sealed_ok; rewrite E; reflexivity.
Qed.

(** A refused input has at least one finding. *)
Theorem validate_refused_nonempty :
  forall b inv p fs, validate b inv p = Refused fs -> fs <> [].
Proof.
  intros b inv p fs H; rewrite validate_identity_once in H.
  destruct (raw_findings b (sort_inventory inv) (sort_proposal p) ++
            sealed_findings b (seal_of (sort_inventory inv)
                                 (sort_proposal p))) as [|f rest] eqn:E;
    [discriminate|].
  injection H as H; subst fs; discriminate.
Qed.
