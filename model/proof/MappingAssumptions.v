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
Print Assumptions guest_step_own_cache.
Print Assumptions guest_step_enables_nothing.
Print Assumptions guest_translations_from_root.
Print Assumptions union_bound.
Print Assumptions switch_freshness_each_hart.
Print Assumptions write_keeps_fence_empties.
Print Assumptions no_guest_step_during_a_step.
Print Assumptions copies_follow_the_root.
