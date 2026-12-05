(* SPDX-License-Identifier: GPL-3.0-only *)
(*
 * Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
 *)

(*
 * Purpose: one assumption report for each theorem of the claim modules,
 * in their order. tests/run-mapping.sh requires this module's exact
 * form, and each report to be closed under the global context.
 *)

Require Import MappingClaims.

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
