(* SPDX-License-Identifier: GPL-3.0-only *)
(*
 * Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
 *)

(*
 * Public Architecture Model 0.3 theorem bundle (MVP M17;
 * planning/architecture-model-0.3.md, 4.4): the counterparts of Model 0.2's
 * 23 obligations, rows 1 to 23 of the page's lineage table, one field for
 * each statement that a row names, in the table's order. Each field's type
 * is the statement as its module states it, and the bundle's theorem fills
 * each field with that statement and nothing else: this module states
 * nothing new about the model. Row 24, Model 0.2's bundle, is this record
 * and its theorem.
 *
 * A statement that several rows name is a field once, under its first row:
 * validate_inventory_closure serves rows 1 and 2; validate_monitor_resources
 * rows 2 and 10; sealed_domains_differ rows 2 and 19; entry_binding rows 7
 * and 18; derived_root_binding rows 11 and 18; derived_mappings_iff rows 11
 * and 12; and order_independent_identity_derivation rows 15 and 16.
 *
 * Row 16's second part, the access check being a function of the sealed
 * state and the derivation, is no statement. Model03Derive's access takes
 * the sealed state and the derivation as its arguments and reads nothing
 * else, so inputs that seal to one state and derive alike, as
 * order_independent_identity_derivation gives them, get the same answers.
 * The bundle covers that part by that field and that definition; it has no
 * field of its own.
 *
 * Rows 15, 16, 19, 22, and 23 are narrowed, as the page's 4.4 names their
 * narrowings: independence of the records' order and of the vocabulary;
 * each VS domain's saved state its own; immutability over Model 0.3's
 * operations, which have no switch; and fail-closed behaviour without a
 * refused switch and without an access that fails the machine. Every other
 * row is restated in general.
 *
 * Each statement is proved about the abstract model, for every input that
 * its validator accepts or refuses, every sealed state that passes the
 * sealed state's checks, or every reachable state of its machine; none is a
 * fact of one instance. The bundle is not a C, assembly, compiler,
 * firmware, or hardware refinement: the monitor's validator is not proved,
 * and the monitor does not refine the model.
 *)

From Stdlib Require Import List NArith.
Require Import Model03List Model03Repr Model03Validate Model03Sound.
Require Import Model03Derive Model03Machine Model03Order.
Require Model Binding.
Import ListNotations.
Local Open Scope N_scope.

(** [architecture_model_0_3_claim_set] records the counterparts of Model
    0.2's obligations, row by row. *)
Record architecture_model_0_3_claim_set : Prop := {
  (* Row 1, validation_success_inventory_closure: general. *)
  claim03_validate_inventory_closure :
    forall b inv p s, validate b inv p = Accepted s ->
      (forall f, In f (s_frames s) ->
         exists r, In r (inv_resources inv) /\ res_id r = fr_id f /\
                   res_base r = fr_base f /\ res_size r = fr_size f) /\
      (forall r, In r (inv_resources inv) ->
         exists f, In f (s_frames s) /\ fr_id f = res_id r /\
                   fr_base f = res_base r /\ fr_size f = res_size r);

  (* Row 2, validation_success_complete_ownership_binding: general; with
     validate_inventory_closure, under row 1. *)
  claim03_sealed_frame_owner :
    forall b s f, sealed_ok b s = true -> In f (s_frames s) ->
      (monitor_class (fr_class f) = true /\ fr_owner f = OMonitor) \/
      ((fr_class f = CPrivate \/ fr_class f = CGuestCode) /\
        exists d, fr_owner f = ODomain d /\ domain_valid b d = true) \/
      (fr_class f = CShared /\ fr_owner f = ONone);
  claim03_validate_monitor_resources :
    forall b inv p s r f, validate b inv p = Accepted s ->
      In r (inv_resources inv) -> In f (s_frames s) -> fr_id f = res_id r ->
      res_kind r <= kind_saved_state ->
      monitor_class (fr_class f) = true /\
      class_code (fr_class f) = res_kind r /\ fr_owner f = OMonitor;
  claim03_sealed_domain_ids :
    forall b s, sealed_ok b s = true ->
      map vd_id (s_domains s) = domain_ids (b_domains b);
  claim03_sealed_domain_binding :
    forall b s d, sealed_ok b s = true -> In d (s_domains s) ->
      vd_vcpu d <> 0 /\ vd_root_id d <> 0 /\ vd_root_frame d <> 0 /\
      0 < vd_vmid d < b_vmid_limit b /\ vd_stack_frame d <> 0 /\
      vd_saved_id d <> 0 /\ vd_saved_frame d <> 0 /\
      vd_hart d <> s_hart_id s /\ vd_console d <= 1 /\
      frame_has_class s (vd_root_frame d) CRootTable = true /\
      frame_has_class s (vd_stack_frame d) CTrustedStack = true /\
      frame_has_class s (vd_saved_frame d) CSavedState = true;
  claim03_sealed_domains_differ :
    forall b s d1 d2, sealed_ok b s = true ->
      In d1 (s_domains s) -> In d2 (s_domains s) -> d1 <> d2 ->
      vd_vcpu d1 <> vd_vcpu d2 /\ vd_vmid d1 <> vd_vmid d2 /\
      vd_hart d1 <> vd_hart d2 /\ vd_root_id d1 <> vd_root_id d2 /\
      vd_root_frame d1 <> vd_root_frame d2 /\
      vd_stack_frame d1 <> vd_stack_frame d2 /\
      vd_saved_id d1 <> vd_saved_id d2 /\
      vd_saved_frame d1 <> vd_saved_frame d2;

  (* Row 3, accepted_proposal_has_no_direct_authority: general. *)
  claim03_validate_published_zero :
    forall b inv p s, validate b inv p = Accepted s ->
      pr_published_roots p = 0 /\ pr_published_mappings p = 0 /\
      pr_published_active p = 0;
  claim03_validate_authorities_from_proposal :
    forall b inv p s a, validate b inv p = Accepted s ->
      In a (s_authorities s) <->
      exists r, In r (pr_authorities p) /\ a = authority_of r;

  (* Row 4, sealing_requires_validation: general, every reachable state. *)
  claim03_sealing_requires_validation :
    forall b st s, reachable b st -> m_sealed st = Some s ->
      exists i p, m_inventory st = Some i /\ m_proposal st = Some p /\
                  validate b i p = Accepted s;

  (* Row 5, root_derivation_requires_sealing: general. *)
  claim03_derivation_requires_sealing :
    forall b st e, reachable b st -> m_enforcement st = Some e ->
      exists s, m_sealed st = Some s /\ derive b s = Some e;

  (* Row 6, failed_validation_no_publication: general, after any later
     operations. *)
  claim03_refused_publishes_nothing :
    forall b inv p fs, validate b inv p = Refused fs ->
      fs <> [] /\ forall s, validate b inv p <> Accepted s;
  claim03_failed_validation_no_publication :
    forall b st i p fs ops, reachable b st -> m_phase st = PProposalCopied ->
      m_inventory st = Some i -> m_proposal st = Some p ->
      validate b i p = Refused fs ->
      let st' := run b (step b st OpValidate) ops in
      m_phase st' = PFailed /\ m_candidate st' = None /\ m_sealed st' = None /\
      m_enforcement st' = None;

  (* Row 7, activation_completeness: general, for each hart's entry. *)
  claim03_entry_binding :
    forall b st h, reachable b st -> hs_entered (m_harts st h) = true ->
      exists s e d,
        m_sealed st = Some s /\ m_enforcement st = Some e /\
        derive b s = Some e /\ In d (s_domains s) /\ vd_hart d = h /\
        root_of_domain e (vd_id d) = Some (root_of s d) /\
        hs_domain (m_harts st h) = Some (vd_id d) /\
        hs_hgatp (m_harts st h) = Some (vd_root_frame d, vd_vmid d) /\
        hs_vmid (m_harts st h) = Some (vd_vmid d) /\
        hs_saved (m_harts st h) = Some (vd_saved_frame d);

  (* Row 8, unique_private_ownership: general. *)
  claim03_sealed_private_owner :
    forall b s a f, sealed_ok b s = true -> In a (s_authorities s) ->
      frame_of_id s (au_frame a) = Some f ->
      (fr_class f = CPrivate \/ fr_class f = CGuestCode) ->
      fr_owner f = ODomain (au_domain a);
  claim03_sealed_private_single_owner :
    forall b s a1 a2 f, sealed_ok b s = true ->
      In a1 (s_authorities s) -> In a2 (s_authorities s) ->
      frame_of_id s (au_frame a1) = Some f ->
      frame_of_id s (au_frame a2) = Some f ->
      (fr_class f = CPrivate \/ fr_class f = CGuestCode) ->
      au_domain a1 = au_domain a2;
  claim03_access_own_private :
    forall b s e d gpa k f hpa, derive b s = Some e ->
      access s e d gpa k = Some (f, hpa) ->
      (fr_class f = CPrivate \/ fr_class f = CGuestCode) ->
      fr_owner f = ODomain d;

  (* Row 9, canonical_resource_non_overlap: general, over the whole list of
     frames. *)
  claim03_sealed_frames_disjoint :
    forall b s f1 f2, sealed_ok b s = true ->
      In f1 (s_frames s) -> In f2 (s_frames s) -> f1 <> f2 ->
      Binding.extents_disjoint (fr_extent f1) (fr_extent f2);

  (* Row 10, monitor_exclusion: general; with validate_monitor_resources,
     under row 2. *)
  claim03_sealed_monitor_exclusion :
    forall b s a, sealed_ok b s = true -> In a (s_authorities s) ->
      exists f, frame_of_id s (au_frame a) = Some f /\
                monitor_class (fr_class f) = false;
  claim03_access_never_monitor :
    forall b s e d gpa k f hpa, derive b s = Some e ->
      access s e d gpa k = Some (f, hpa) -> monitor_class (fr_class f) = false;

  (* Row 11, derived_root_soundness: general. *)
  claim03_derived_root_binding :
    forall b s e d, derive b s = Some e -> In d (s_domains s) ->
      root_of_domain e (vd_id d) = Some (root_of s d);
  claim03_derived_mappings_iff :
    forall s d m,
      In m (ri_mappings (root_of s d)) <->
      exists a, In a (s_authorities s) /\ au_domain a = vd_id d /\
                m = mapping_of a;

  (* Row 12, derived_rights_bounded: general; with derived_mappings_iff,
     under row 11, by which the rights are equal. *)
  claim03_sealed_private_rights :
    forall b s a f, sealed_ok b s = true -> In a (s_authorities s) ->
      frame_of_id s (au_frame a) = Some f ->
      (fr_class f = CPrivate ->
         has_right (au_rights a) right_execute = false) /\
      (fr_class f = CGuestCode ->
         has_right (au_rights a) right_read = true /\
         has_right (au_rights a) right_execute = true);
  claim03_sealed_authority_rights :
    forall b s a, sealed_ok b s = true -> In a (s_authorities s) ->
      domain_valid b (au_domain a) = true /\ rights_valid (au_rights a) = true;

  (* Row 13, mapping_soundness: general; access_complete and access_refused
     say that nothing else is reached. *)
  claim03_access_sound :
    forall b s e d gpa k f hpa, derive b s = Some e ->
      access s e d gpa k = Some (f, hpa) ->
      exists a, In a (s_authorities s) /\ au_domain a = d /\
        In (mapping_of a) (domain_mappings e d) /\
        frame_of_id s (au_frame a) = Some f /\ In f (s_frames s) /\
        au_gpa a <= gpa < au_gpa a + fr_size f /\
        hpa = fr_base f + (gpa - au_gpa a) /\
        fr_base f <= hpa < fr_base f + fr_size f /\
        Model.rights_allow (rights_of (au_rights a)) k = true;
  claim03_access_iff :
    forall b s e d gpa k f hpa, derive b s = Some e ->
      access s e d gpa k = Some (f, hpa) <->
      exists m, In m (domain_mappings e d) /\
        frame_of_id s (mp_frame m) = Some f /\
        mp_gpa m <= gpa < mp_gpa m + fr_size f /\
        hpa = fr_base f + (gpa - mp_gpa m) /\
        Model.rights_allow (rights_of (mp_rights m)) k = true;
  claim03_access_complete :
    forall b s e d m gpa k f, derive b s = Some e ->
      In m (domain_mappings e d) -> frame_of_id s (mp_frame m) = Some f ->
      mp_gpa m <= gpa < mp_gpa m + fr_size f ->
      Model.rights_allow (rights_of (mp_rights m)) k = true ->
      access s e d gpa k = Some (f, fr_base f + (gpa - mp_gpa m));
  claim03_access_refused :
    forall b s e d gpa k, derive b s = Some e ->
      (forall m f, In m (domain_mappings e d) ->
         frame_of_id s (mp_frame m) = Some f ->
         mp_gpa m <= gpa < mp_gpa m + fr_size f ->
         Model.rights_allow (rights_of (mp_rights m)) k = false) ->
      access s e d gpa k = None;

  (* Row 14, directional_channel_confinement: general. *)
  claim03_sealed_shared_channel :
    forall b s a f, sealed_ok b s = true -> In a (s_authorities s) ->
      frame_of_id s (au_frame a) = Some f -> fr_class f = CShared ->
      exists c, channel_of_frame s (fr_id f) = Some c /\ In c (s_channels s) /\
        channel_ok b c = true /\
        ((au_domain a = ch_source c /\ au_rights a = ch_source_rights c) \/
         (au_domain a = ch_target c /\ au_rights a = ch_target_rights c));
  claim03_sealed_shared_write_by_source :
    forall b s a f, sealed_ok b s = true -> In a (s_authorities s) ->
      frame_of_id s (au_frame a) = Some f -> fr_class f = CShared ->
      has_right (au_rights a) right_write = true ->
      exists c, channel_of_frame s (fr_id f) = Some c /\
        au_domain a = ch_source c;
  claim03_access_shared_end :
    forall b s e d gpa k f hpa, derive b s = Some e ->
      access s e d gpa k = Some (f, hpa) -> fr_class f = CShared ->
      exists c, channel_of_frame s (fr_id f) = Some c /\
        (d = ch_source c \/ d = ch_target c);
  claim03_access_write_shared_by_source :
    forall b s e d gpa f hpa, derive b s = Some e ->
      access s e d gpa Model.AccessWrite = Some (f, hpa) ->
      fr_class f = CShared ->
      exists c, channel_of_frame s (fr_id f) = Some c /\ d = ch_source c;
  claim03_cross_domain_only_shared :
    forall b s a1 a2 f, sealed_ok b s = true ->
      In a1 (s_authorities s) -> In a2 (s_authorities s) ->
      au_domain a1 <> au_domain a2 ->
      frame_of_id s (au_frame a1) = Some f ->
      frame_of_id s (au_frame a2) = Some f ->
      fr_class f = CShared;

  (* Row 15, proposal_source_independence: narrowed (3). *)
  claim03_validate_order_independent :
    forall b i i' p p' s, inventory_perm i i' -> proposal_perm p p' ->
      validate b i p = Accepted s -> validate b i' p' = Accepted s;
  claim03_order_independent_identity_derivation :
    forall b i i' p p' s s', inventory_perm i i' -> proposal_perm p p' ->
      validate b i p = Accepted s -> validate b i' p' = Accepted s' ->
      s' = s /\ s_identity s' = s_identity s /\ derive b s' = derive b s;

  (* Row 16, source_independent_enforcement_behavior: narrowed (3); its
     counterpart is order_independent_identity_derivation, under row 15,
     with the access check being a function of the sealed state and the
     derivation (this module's opening comment). No field of its own. *)

  (* Row 17, maintained_proposals_canonicalize_equally: general, any
     proposal, in vocabulary A or B. *)
  claim03_validate_vocabulary_independent :
    forall b i p v w, vocabulary_ok v = true -> vocabulary_ok w = true ->
      validate b i (with_vocabulary p v) = validate b i (with_vocabulary p w);

  (* Row 18, root_domain_binding: general, for each hart's one entry; with
     entry_binding, under row 7, and derived_root_binding, under row 11. *)
  claim03_entry_binding_unique :
    forall b st h s d d', reachable b st -> m_sealed st = Some s ->
      In d (s_domains s) -> In d' (s_domains s) ->
      vd_hart d = h -> vd_hart d' = h -> d = d';

  (* Row 19, saved_state_separation: narrowed (5); with
     sealed_domains_differ, under row 2. *)
  claim03_entered_saved_separate :
    forall b st h1 h2, reachable b st -> h1 <> h2 ->
      hs_entered (m_harts st h1) = true -> hs_entered (m_harts st h2) = true ->
      hs_saved (m_harts st h1) <> hs_saved (m_harts st h2);

  (* Row 20, pre_fence_target_entry_denied: general, for the entry. *)
  claim03_pre_fence_entry_denied :
    forall b st h r v ops, ~ In (OpFence h) ops ->
      m_phase (step b (run b (step b st (OpWriteRoot h r v)) ops) (OpEnter h))
        = PFailed;
  claim03_no_access_before_entry :
    forall st h gpa k,
      hs_entered (m_harts st h) = false \/ m_phase st <> PDerived ->
      access_result st h gpa k = None;

  (* Row 21, switch_freshness: general, for each hart's one entry. *)
  claim03_entry_freshness :
    forall b st h gpa k f hpa, reachable b st ->
      access_result st h gpa k = Some (f, hpa) ->
      exists s e d,
        m_sealed st = Some s /\ m_enforcement st = Some e /\
        In d (s_domains s) /\ vd_hart d = h /\
        root_of_domain e (vd_id d) = Some (root_of s d) /\
        hs_entered (m_harts st h) = true /\ hs_fenced (m_harts st h) = true /\
        hs_hgatp (m_harts st h) = Some (vd_root_frame d, vd_vmid d) /\
        access s e (vd_id d) gpa k = Some (f, hpa);

  (* Row 22, canonical_state_immutable_after_sealing: narrowed (2). *)
  claim03_sealed_immutable :
    forall b st ops s, reachable b st -> m_sealed st = Some s ->
      m_sealed (run b st ops) = Some s;
  claim03_derivation_immutable :
    forall b st ops e, reachable b st -> m_enforcement st = Some e ->
      m_enforcement (run b st ops) = Some e;

  (* Row 23, terminal_fail_closed_behavior: narrowed (1); its parts on a
     refused switch and on an access without a valid running context have
     no counterpart. *)
  claim03_failed_terminal :
    forall b st op, m_phase st = PFailed -> step b st op = st;
  claim03_refused_access_unchanged :
    forall b st h gpa k, access_result st h gpa k = None ->
      step b st (OpAccess h gpa k) = st;
  claim03_refused_entry_fails :
    forall b st h,
      (m_phase st <> PDerived \/
       forall s d, m_sealed st = Some s -> domain_of_hart s h = Some d ->
         hs_entered (m_harts st h) = true \/ hs_fenced (m_harts st h) = false \/
         hs_hgatp (m_harts st h) <> Some (vd_root_frame d, vd_vmid d)) ->
      m_phase (step b st (OpEnter h)) = PFailed
}.

(** [architecture_model_0_3_claims] packages them, each field the statement
    that its module proves. *)
Theorem architecture_model_0_3_claims : architecture_model_0_3_claim_set.
Proof.
  refine
    {| claim03_validate_inventory_closure :=
         Model03Sound.validate_inventory_closure;
       claim03_sealed_frame_owner :=
         Model03Sound.sealed_frame_owner;
       claim03_validate_monitor_resources :=
         Model03Sound.validate_monitor_resources;
       claim03_sealed_domain_ids :=
         Model03Sound.sealed_domain_ids;
       claim03_sealed_domain_binding :=
         Model03Sound.sealed_domain_binding;
       claim03_sealed_domains_differ :=
         Model03Sound.sealed_domains_differ;
       claim03_validate_published_zero :=
         Model03Sound.validate_published_zero;
       claim03_validate_authorities_from_proposal :=
         Model03Sound.validate_authorities_from_proposal;
       claim03_sealing_requires_validation :=
         Model03Machine.sealing_requires_validation;
       claim03_derivation_requires_sealing :=
         Model03Machine.derivation_requires_sealing;
       claim03_refused_publishes_nothing :=
         Model03Sound.refused_publishes_nothing;
       claim03_failed_validation_no_publication :=
         Model03Machine.failed_validation_no_publication;
       claim03_entry_binding :=
         Model03Machine.entry_binding;
       claim03_sealed_private_owner :=
         Model03Sound.sealed_private_owner;
       claim03_sealed_private_single_owner :=
         Model03Sound.sealed_private_single_owner;
       claim03_access_own_private :=
         Model03Derive.access_own_private;
       claim03_sealed_frames_disjoint :=
         Model03Sound.sealed_frames_disjoint;
       claim03_sealed_monitor_exclusion :=
         Model03Sound.sealed_monitor_exclusion;
       claim03_access_never_monitor :=
         Model03Derive.access_never_monitor;
       claim03_derived_root_binding :=
         Model03Derive.derived_root_binding;
       claim03_derived_mappings_iff :=
         Model03Derive.derived_mappings_iff;
       claim03_sealed_private_rights :=
         Model03Sound.sealed_private_rights;
       claim03_sealed_authority_rights :=
         Model03Sound.sealed_authority_rights;
       claim03_access_sound :=
         Model03Derive.access_sound;
       claim03_access_iff :=
         Model03Derive.access_iff;
       claim03_access_complete :=
         Model03Derive.access_complete;
       claim03_access_refused :=
         Model03Derive.access_refused;
       claim03_sealed_shared_channel :=
         Model03Sound.sealed_shared_channel;
       claim03_sealed_shared_write_by_source :=
         Model03Sound.sealed_shared_write_by_source;
       claim03_access_shared_end :=
         Model03Derive.access_shared_end;
       claim03_access_write_shared_by_source :=
         Model03Derive.access_write_shared_by_source;
       claim03_cross_domain_only_shared :=
         Model03Derive.cross_domain_only_shared;
       claim03_validate_order_independent :=
         Model03Order.validate_order_independent;
       claim03_order_independent_identity_derivation :=
         Model03Order.order_independent_identity_derivation;
       claim03_validate_vocabulary_independent :=
         Model03Order.validate_vocabulary_independent;
       claim03_entry_binding_unique :=
         Model03Machine.entry_binding_unique;
       claim03_entered_saved_separate :=
         Model03Machine.entered_saved_separate;
       claim03_pre_fence_entry_denied :=
         Model03Machine.pre_fence_entry_denied;
       claim03_no_access_before_entry :=
         Model03Machine.no_access_before_entry;
       claim03_entry_freshness :=
         Model03Machine.entry_freshness;
       claim03_sealed_immutable :=
         Model03Machine.sealed_immutable;
       claim03_derivation_immutable :=
         Model03Machine.derivation_immutable;
       claim03_failed_terminal :=
         Model03Machine.failed_terminal;
       claim03_refused_access_unchanged :=
         Model03Machine.refused_access_unchanged;
       claim03_refused_entry_fails :=
         Model03Machine.refused_entry_fails |}.
Qed.
