(* SPDX-License-Identifier: GPL-3.0-only *)
(*
 * Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
 *)

(*
 * Purpose: one assumption report for each theorem of the claim modules,
 * in their order. tests/run-mapping.sh requires this module's exact
 * form, and each report to be closed under the global context.
 *)

Require Import MappingClaims MappingRemap.

Print Assumptions atomic_accesses.
Print Assumptions each_change_at_one_step.
Print Assumptions state_separation.
Print Assumptions one_request_outstanding.
Print Assumptions guest_step_own_cache.
Print Assumptions guest_step_enables_nothing.
Print Assumptions step_progress.
Print Assumptions failed_write_no_record.
Print Assumptions guest_translations_from_root.
Print Assumptions change_order.
Print Assumptions union_bound.
Print Assumptions switch_freshness_each_hart.
Print Assumptions write_keeps_fence_empties.
Print Assumptions no_guest_step_during_a_step.
Print Assumptions hart_check_never_fails.
Print Assumptions take_comparison_never_fails.
Print Assumptions copies_follow_the_root.
Print Assumptions roots_between_changes.
Print Assumptions changes_complete.
Print Assumptions remap_wf.
Print Assumptions remap_steps.
Print Assumptions remap_runs_to_its_end.
Print Assumptions skip_fence_stale_translation.
Print Assumptions skip_fence_breaks_switch_freshness_each_hart.
Print Assumptions skip_fence_breaks_write_keeps_fence_empties.
Print Assumptions skip_fence_breaks_change_order.
Print Assumptions skip_fence_breaks_atomic_accesses.
Print Assumptions any_request_breaks_change_order.
Print Assumptions any_request_breaks_atomic_accesses.
Print Assumptions any_request_breaks_one_outstanding.
Print Assumptions any_request_breaks_step_progress.
Print Assumptions any_request_breaks_failed_write_no_record.
Print Assumptions any_request_breaks_hart_check_never_fails.
Print Assumptions any_request_breaks_take_comparison_never_fails.
Print Assumptions any_request_breaks_roots_between_changes.
Print Assumptions any_request_breaks_each_change_at_one_step.
