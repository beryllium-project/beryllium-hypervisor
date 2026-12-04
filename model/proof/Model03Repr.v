(* SPDX-License-Identifier: GPL-3.0-only *)
(*
 * Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
 *)

(*
 * Purpose: Architecture Model 0.3's representation (MVP M17;
 * planning/architecture-model-0.3.md, 4.2). The input mirrors what the
 * monitor's boot copies: each record has the fields of the ported
 * include/be/manifest.h's structure of the same name, in its order (a
 * resource, the inventory, the requests of a proposal, and a proposal),
 * every number is a binary natural (N), a code included, and every count
 * is a list's length. [bounds] holds the profile's numbers, which an
 * instance fixes from the ported header. The sealed state is typed: a
 * frame's class and its owner are constructors, not codes, and its extent
 * is Binding.v's [extent]; rights stay the validated bit mask of the
 * input, read through one decoding function, [has_right]. The sealed
 * state carries its identity. A refusal is a list of findings, each named
 * by the result code that the same defect gives in the ported C.
 *)

From Stdlib Require Import Bool List NArith.
Require Binding.
Import ListNotations.
Local Open Scope N_scope.

(** * The input *)

(** A resource of the inventory (struct be_resource_desc); its kind is a
    code, [kind_monitor_code] to [kind_guest_code]. *)
Record resource := mk_resource {
  res_id : N; res_base : N; res_size : N; res_kind : N
}.

(** The platform inventory (struct be_platform_inventory): the profile's
    words (version, architecture, profile, the control hart, the hart
    count), then the resources. *)
Record inventory := mk_inventory {
  inv_version : N; inv_arch : N; inv_profile : N; inv_hart_id : N;
  inv_hart_count : N; inv_resources : list resource
}.

(** A VS domain's request (struct be_domain_request). *)
Record domain_request := mk_domain_request {
  dr_id : N; dr_vcpu : N; dr_root_id : N; dr_root_resource : N; dr_vmid : N;
  dr_stack_resource : N; dr_saved_id : N; dr_saved_resource : N;
  dr_hart : N; dr_console : N
}.

(** A resource's request (struct be_resource_request): the frame class
    and the owner that it asks for, as codes. *)
Record resource_request := mk_resource_request {
  rq_resource : N; rq_base : N; rq_size : N; rq_class : N; rq_owner : N
}.

(** An authority's request (struct be_authority_request). *)
Record authority_request := mk_authority_request {
  ar_domain : N; ar_gpa : N; ar_resource : N; ar_rights : N
}.

(** A channel's request (struct be_channel_request). *)
Record channel_request := mk_channel_request {
  cr_id : N; cr_source : N; cr_target : N; cr_resource : N;
  cr_source_rights : N; cr_target_rights : N
}.

(** A proposal (struct be_proposal): its identifier, its source
    vocabulary, four lists of requests, and the three published words
    that a proposal must leave zero. *)
Record proposal := mk_proposal {
  pr_id : N; pr_vocabulary : N;
  pr_domains : list domain_request;
  pr_resources : list resource_request;
  pr_authorities : list authority_request;
  pr_channels : list channel_request;
  pr_published_roots : N; pr_published_mappings : N;
  pr_published_active : N
}.

(** The profile's numbers: the version words, the control hart, the least
    hart count, the number of VS domains (each VS domain's identifier is
    one of 1 to [b_domains]), the most resources, authorities, mappings,
    and channels, the VMID limit, the page size, and the width in bits of
    a base, a size, and a GPA. *)
Record bounds := mk_bounds {
  b_version : N; b_arch : N; b_profile : N; b_control_hart : N;
  b_min_harts : N; b_domains : N;
  b_max_resources : N; b_max_authorities : N; b_max_mappings : N;
  b_max_channels : N; b_vmid_limit : N; b_page : N; b_word_bits : N
}.

(** Codes, as the ported include/be/manifest.h numbers them. *)
Definition kind_monitor_code : N := 1.
Definition kind_monitor_data : N := 2.
Definition kind_root_table : N := 3.
Definition kind_trusted_stack : N := 4.
Definition kind_saved_state : N := 5.
Definition kind_assignable : N := 6.
Definition kind_guest_code : N := 7.

Definition right_read : N := 1.
Definition right_write : N := 2.
Definition right_execute : N := 4.

Definition vocabulary_a : N := 1.
Definition vocabulary_b : N := 2.

(** * The sealed state *)

(** A frame's class (enum be_frame_class, but for its invalid value). *)
Inductive fclass : Type :=
| CMonitorCode | CMonitorData | CRootTable | CTrustedStack | CSavedState
| CPrivate | CShared | CGuestCode.

Definition class_code (c : fclass) : N :=
  match c with
  | CMonitorCode => 1 | CMonitorData => 2 | CRootTable => 3
  | CTrustedStack => 4 | CSavedState => 5 | CPrivate => 6 | CShared => 7
  | CGuestCode => 8
  end.

(** The class that a request's code names. A code outside 1 to 8 names
    no class; the validator refuses every such request, and it reads here
    as [CGuestCode]. *)
Definition class_of_code (c : N) : fclass :=
  if c =? 1 then CMonitorCode else if c =? 2 then CMonitorData else
  if c =? 3 then CRootTable else if c =? 4 then CTrustedStack else
  if c =? 5 then CSavedState else if c =? 6 then CPrivate else
  if c =? 7 then CShared else CGuestCode.

(** A frame's owner: the monitor, one VS domain, or none. *)
Inductive owner : Type := OMonitor | ODomain (d : N) | ONone.

(** A frame (struct be_frame_desc). *)
Record frame := mk_frame {
  fr_id : N; fr_extent : Binding.extent; fr_class : fclass; fr_owner : owner
}.

Definition fr_base (f : frame) : N := Binding.extent_base (fr_extent f).
Definition fr_size (f : frame) : N := Binding.extent_size (fr_extent f).

(** A sealed VS domain (struct be_domain_desc): its binding. *)
Record vsdomain := mk_vsdomain {
  vd_id : N; vd_vcpu : N; vd_root_id : N; vd_root_frame : N; vd_vmid : N;
  vd_stack_frame : N; vd_saved_id : N; vd_saved_frame : N; vd_hart : N;
  vd_console : N
}.

(** A sealed authority (struct be_authority_desc). *)
Record authority := mk_authority {
  au_domain : N; au_gpa : N; au_frame : N; au_rights : N
}.

(** A sealed channel (struct be_channel_desc). *)
Record channel := mk_channel {
  ch_id : N; ch_source : N; ch_target : N; ch_frame : N;
  ch_source_rights : N; ch_target_rights : N
}.

(** The sealed state (struct be_canonical_state): its words, its identity,
    and its lists. A VS domain holds its saved state's identifier and
    frame, so the C's separate list of saved states has no counterpart. *)
Record sealed := mk_sealed {
  s_version : N; s_arch : N; s_profile : N; s_hart_id : N; s_hart_count : N;
  s_identity : N;
  s_domains : list vsdomain; s_frames : list frame;
  s_authorities : list authority; s_channels : list channel
}.

(** * The validator's verdict *)

(** A finding, named by the result code (enum be_check_result) that the
    same defect gives in the ported C. *)
Inductive finding : Type :=
| FIncomplete | FUnsupported | FDirectAuthority | FDuplicateResource
| FOverlappingResource | FInventoryClosure | FPrivateOwner
| FExcludedMapping | FUndeclaredMapping | FExcessRights | FUndeclaredShared
| FChannelRights | FBinding | FIntegrity.

(** The verdict: the sealed state, or every finding. *)
Inductive result : Type :=
| Accepted (s : sealed)
| Refused (findings : list finding).

(** A resource's extent, as Binding.v defines extents. *)
Definition resource_extent (r : resource) : Binding.extent :=
  Binding.mk_extent (res_base r) (res_size r).

(** The one decoding of a rights mask: whether it holds [bit]. *)
Definition has_right (rights bit : N) : bool := negb (N.land rights bit =? 0).
