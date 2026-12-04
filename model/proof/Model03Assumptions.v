(* SPDX-License-Identifier: GPL-3.0-only *)
(*
 * Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
 *)

(*
 * Architecture Model 0.3's assumption reports (MVP M17;
 * planning/architecture-model-0.3.md, 4.1 and 4.9): one Print Assumptions
 * for each Theorem, Lemma, and Corollary of the eleven proof modules, by
 * its qualified name, in the modules' order and each module's own order,
 * and for no other name. model/tests/run-model03.sh compiles this module
 * into build/model/model03/Model03Assumptions.log, and requires the reports
 * to name exactly those statements and each to read "Closed under the
 * global context".
 *)

Require Model03List Model03Repr Model03Validate Model03Sound Model03Derive.
Require Model03Machine Model03Order Model03Facts Model03Stage1 Model03Policy.
Require Model03Claims.

(* Model03List.v: 21. *)
Print Assumptions Model03List.pairwiseb_sound.
Print Assumptions Model03List.pairwiseb_strongly_sorted.
Print Assumptions Model03List.ForallOrdPairs_In.
Print Assumptions Model03List.pairwiseb_sym_In.
Print Assumptions Model03List.insert_perm.
Print Assumptions Model03List.isort_perm.
Print Assumptions Model03List.isort_In.
Print Assumptions Model03List.insert_sorted.
Print Assumptions Model03List.isort_sorted.
Print Assumptions Model03List.sorted_perm_eq.
Print Assumptions Model03List.isort_unique.
Print Assumptions Model03List.key_ltb_asym.
Print Assumptions Model03List.key_ltb_ntrans.
Print Assumptions Model03List.lex3_ltb_spec.
Print Assumptions Model03List.triple_ltb_asym.
Print Assumptions Model03List.triple_ltb_ntrans.
Print Assumptions Model03List.len_perm.
Print Assumptions Model03List.count_perm.
Print Assumptions Model03List.count_le_len.
Print Assumptions Model03List.flat_map_nil.
Print Assumptions Model03List.nlist_eqb_eq.

(* Model03Validate.v: 8. *)
Print Assumptions Model03Validate.check_nil.
Print Assumptions Model03Validate.identity_seal_with.
Print Assumptions Model03Validate.seal_of_identity.
Print Assumptions Model03Validate.rule_40_seal_of.
Print Assumptions Model03Validate.validate_identity_once.
Print Assumptions Model03Validate.validate_accepted_raw.
Print Assumptions Model03Validate.validate_accepted_sealed_ok.
Print Assumptions Model03Validate.validate_refused_nonempty.

(* Model03Sound.v: 48. *)
Print Assumptions Model03Sound.sealed_ok_nil.
Print Assumptions Model03Sound.sealed_rules_hold.
Print Assumptions Model03Sound.raw_rules_hold.
Print Assumptions Model03Sound.frame_of_id_some.
Print Assumptions Model03Sound.channel_of_frame_some.
Print Assumptions Model03Sound.find_resource_some.
Print Assumptions Model03Sound.find_request_some.
Print Assumptions Model03Sound.class_eqb_eq.
Print Assumptions Model03Sound.frame_has_class_some.
Print Assumptions Model03Sound.sorted_keys_nodup.
Print Assumptions Model03Sound.nodup_map_same.
Print Assumptions Model03Sound.pairwiseb_neq_nodup.
Print Assumptions Model03Sound.sealed_frame_ids_unique.
Print Assumptions Model03Sound.sealed_frame_of_id.
Print Assumptions Model03Sound.sealed_frames_disjoint.
Print Assumptions Model03Sound.sealed_frame_findings.
Print Assumptions Model03Sound.sealed_frame_owner.
Print Assumptions Model03Sound.sealed_frame_id_nonzero.
Print Assumptions Model03Sound.sealed_class_counts.
Print Assumptions Model03Sound.sealed_authority_frame.
Print Assumptions Model03Sound.sealed_monitor_exclusion.
Print Assumptions Model03Sound.sealed_authority_rights.
Print Assumptions Model03Sound.sealed_authority_findings.
Print Assumptions Model03Sound.sealed_private_owner.
Print Assumptions Model03Sound.sealed_private_rights.
Print Assumptions Model03Sound.sealed_private_single_owner.
Print Assumptions Model03Sound.sealed_shared_channel.
Print Assumptions Model03Sound.sealed_shared_write_by_source.
Print Assumptions Model03Sound.sealed_channel_frames_unique.
Print Assumptions Model03Sound.sealed_shared_frame_channel.
Print Assumptions Model03Sound.collide_sym.
Print Assumptions Model03Sound.sealed_authorities_disjoint.
Print Assumptions Model03Sound.sealed_one_guest_code.
Print Assumptions Model03Sound.vsdomains_differ_sym.
Print Assumptions Model03Sound.sealed_domain_ids.
Print Assumptions Model03Sound.sealed_domain_binding.
Print Assumptions Model03Sound.sealed_domains_differ.
Print Assumptions Model03Sound.accepted_parts.
Print Assumptions Model03Sound.validate_published_zero.
Print Assumptions Model03Sound.validate_authorities_from_proposal.
Print Assumptions Model03Sound.accepted_frame_request.
Print Assumptions Model03Sound.frame_of_request_parts.
Print Assumptions Model03Sound.sorted_inventory_unique.
Print Assumptions Model03Sound.validate_inventory_closure.
Print Assumptions Model03Sound.class_of_code_monitor.
Print Assumptions Model03Sound.frame_of_request_monitor.
Print Assumptions Model03Sound.validate_monitor_resources.
Print Assumptions Model03Sound.refused_publishes_nothing.

(* Model03Derive.v: 33. *)
Print Assumptions Model03Derive.derive_some.
Print Assumptions Model03Derive.triple_irrefl.
Print Assumptions Model03Derive.strongly_sorted_nodup.
Print Assumptions Model03Derive.nodup_map_distinct.
Print Assumptions Model03Derive.length_filter_nonmonitor.
Print Assumptions Model03Derive.domain_authorities_bound.
Print Assumptions Model03Derive.derive_total.
Print Assumptions Model03Derive.domain_ids_nodup.
Print Assumptions Model03Derive.sealed_domain_unique.
Print Assumptions Model03Derive.domain_of_valid.
Print Assumptions Model03Derive.derived_root_binding.
Print Assumptions Model03Derive.derived_root_fields.
Print Assumptions Model03Derive.derived_mappings_iff.
Print Assumptions Model03Derive.domain_mappings_of.
Print Assumptions Model03Derive.domain_mappings_iff.
Print Assumptions Model03Derive.derived_root_domains.
Print Assumptions Model03Derive.count_pos_In.
Print Assumptions Model03Derive.derived_root_mapping_count.
Print Assumptions Model03Derive.derived_mappings_aligned.
Print Assumptions Model03Derive.strongly_sorted_filter_map.
Print Assumptions Model03Derive.derived_mappings_ordered.
Print Assumptions Model03Derive.rights_allow_bridge.
Print Assumptions Model03Derive.access_sound.
Print Assumptions Model03Derive.authority_eq_dec.
Print Assumptions Model03Derive.access_complete.
Print Assumptions Model03Derive.access_iff.
Print Assumptions Model03Derive.access_refused.
Print Assumptions Model03Derive.access_never_monitor.
Print Assumptions Model03Derive.access_own_private.
Print Assumptions Model03Derive.access_shared_end.
Print Assumptions Model03Derive.access_write_shared_by_source.
Print Assumptions Model03Derive.cross_domain_only_shared.
Print Assumptions Model03Derive.access_cross_domain_shared.

(* Model03Machine.v: 38. *)
Print Assumptions Model03Machine.inv_none.
Print Assumptions Model03Machine.fail_inv.
Print Assumptions Model03Machine.invalid_phase_cases.
Print Assumptions Model03Machine.invalid_phase_failed.
Print Assumptions Model03Machine.invalid_phase_inv.
Print Assumptions Model03Machine.inv_early.
Print Assumptions Model03Machine.set_hart_same.
Print Assumptions Model03Machine.set_hart_other.
Print Assumptions Model03Machine.entered_ok_set_other.
Print Assumptions Model03Machine.hgatp_is_iff.
Print Assumptions Model03Machine.kind_eqb_eq.
Print Assumptions Model03Machine.vsdomain_eq_dec.
Print Assumptions Model03Machine.entry_domain_some.
Print Assumptions Model03Machine.step_inv.
Print Assumptions Model03Machine.reachable_inv.
Print Assumptions Model03Machine.sealing_requires_validation.
Print Assumptions Model03Machine.derivation_requires_sealing.
Print Assumptions Model03Machine.failed_terminal.
Print Assumptions Model03Machine.run_failed.
Print Assumptions Model03Machine.failed_validation_no_publication.
Print Assumptions Model03Machine.step_keeps_sealed.
Print Assumptions Model03Machine.step_keeps_derivation.
Print Assumptions Model03Machine.sealed_immutable.
Print Assumptions Model03Machine.derivation_immutable.
Print Assumptions Model03Machine.refused_access_unchanged.
Print Assumptions Model03Machine.access_never_fails.
Print Assumptions Model03Machine.refused_entry_fails.
Print Assumptions Model03Machine.entry_succeeds.
Print Assumptions Model03Machine.no_access_before_entry.
Print Assumptions Model03Machine.unfenced_entry_fails.
Print Assumptions Model03Machine.write_unfenced.
Print Assumptions Model03Machine.unfenced_step.
Print Assumptions Model03Machine.unfenced_run.
Print Assumptions Model03Machine.pre_fence_entry_denied.
Print Assumptions Model03Machine.entry_binding.
Print Assumptions Model03Machine.entry_binding_unique.
Print Assumptions Model03Machine.entry_freshness.
Print Assumptions Model03Machine.entered_saved_separate.

(* Model03Order.v: 13. *)
Print Assumptions Model03Order.forallb_map_local.
Print Assumptions Model03Order.pairwiseb_map.
Print Assumptions Model03Order.accepted_strict.
Print Assumptions Model03Order.sort_inventory_perm.
Print Assumptions Model03Order.sort_proposal_perm.
Print Assumptions Model03Order.validate_order_independent.
Print Assumptions Model03Order.order_independent_identity_derivation.
Print Assumptions Model03Order.order_independent_refusal.
Print Assumptions Model03Order.sort_with_vocabulary.
Print Assumptions Model03Order.raw_vocabulary.
Print Assumptions Model03Order.seal_with_vocabulary.
Print Assumptions Model03Order.validate_vocabulary_independent.
Print Assumptions Model03Order.validate_vocabulary_a_b.

(* Model03Facts.v: 19. *)
Print Assumptions Model03Facts.accepted_two_guests.
Print Assumptions Model03Facts.accepted_te_poc.
Print Assumptions Model03Facts.accepted_anchor.
Print Assumptions Model03Facts.accepted_io_service.
Print Assumptions Model03Facts.bounds_room_mvp.
Print Assumptions Model03Facts.derived_two_guests.
Print Assumptions Model03Facts.derived_te_poc.
Print Assumptions Model03Facts.derived_anchor.
Print Assumptions Model03Facts.derived_io_service.
Print Assumptions Model03Facts.sealed_domain_id_pos.
Print Assumptions Model03Facts.domain_at_index.
Print Assumptions Model03Facts.binding_of_h0.
Print Assumptions Model03Facts.binding_of_h1.
Print Assumptions Model03Facts.h2_two_guests.
Print Assumptions Model03Facts.h2_te_poc.
Print Assumptions Model03Facts.h2_anchor.
Print Assumptions Model03Facts.h2_io_service.
Print Assumptions Model03Facts.binding_offsets_generated.
Print Assumptions Model03Facts.binding_literal_stale_anchor.

(* Model03Stage1.v: 8. *)
Print Assumptions Model03Stage1.pte_rights_bits.
Print Assumptions Model03Stage1.walked_leaf_authority.
Print Assumptions Model03Stage1.walked_root_derived.
Print Assumptions Model03Stage1.walked_te_poc.
Print Assumptions Model03Stage1.walked_anchor.
Print Assumptions Model03Stage1.model03_meets_stage1.
Print Assumptions Model03Stage1.model03_roots_from_instance.
Print Assumptions Model03Stage1.model03_flow_is_declared_channel.

(* Model03Policy.v: 31. *)
Print Assumptions Model03Policy.fnv_prime_inverse.
Print Assumptions Model03Policy.fnv_modulus_pow.
Print Assumptions Model03Policy.fnv_modulus_nonzero.
Print Assumptions Model03Policy.lxor_below.
Print Assumptions Model03Policy.fnv_byte_lt.
Print Assumptions Model03Policy.fnv_byte_injective.
Print Assumptions Model03Policy.fnv_bytes_lt.
Print Assumptions Model03Policy.fnv_bytes_injective.
Print Assumptions Model03Policy.fnv_bytes_succ_lt.
Print Assumptions Model03Policy.fnv_word_lt.
Print Assumptions Model03Policy.fold_left_lt.
Print Assumptions Model03Policy.fnv_list_lt.
Print Assumptions Model03Policy.further_identity_lt.
Print Assumptions Model03Policy.combined03_identity_injective.
Print Assumptions Model03Policy.policy_seal03_requires_conformance.
Print Assumptions Model03Policy.policy_seal03_identity.
Print Assumptions Model03Policy.policy_seal03_binds_further.
Print Assumptions Model03Policy.policy_sealed03_authorities_permitted.
Print Assumptions Model03Policy.policy_sealed03_further_permitted.
Print Assumptions Model03Policy.seal03_exists_iff.
Print Assumptions Model03Policy.grouping_without_further.
Print Assumptions Model03Policy.labeling_without_further.
Print Assumptions Model03Policy.grouping_te_poc.
Print Assumptions Model03Policy.grouping_anchor.
Print Assumptions Model03Policy.view_te_poc.
Print Assumptions Model03Policy.view_anchor.
Print Assumptions Model03Policy.policy_sealed_te_poc.
Print Assumptions Model03Policy.policy_sealed_anchor.
Print Assumptions Model03Policy.identity_binds_further_anchor.
Print Assumptions Model03Policy.is_some_exists.
Print Assumptions Model03Policy.anchor_grant_bound.

(* Model03Claims.v: 1. *)
Print Assumptions Model03Claims.architecture_model_0_3_claims.
