(* SPDX-License-Identifier: GPL-3.0-only *)
(*
 * Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
 *)

(*
 * Purpose: one assumption report for each theorem of the claim modules,
 * in their order, each to be closed under the global context.
 *)

Require Import LifecycleClaims LifecycleRestart.

Print Assumptions entry_after_resume.
Print Assumptions first_entry_start.
Print Assumptions no_entry_while_stopped.
Print Assumptions stopped_until_resume_or_restart.
Print Assumptions shutdown_final.
Print Assumptions entry_after_events.
Print Assumptions step_keeps_authority.
Print Assumptions authority_at_reach.
Print Assumptions authority_immutable.
Print Assumptions every_action_decided.
Print Assumptions delivered_in_phase.
Print Assumptions no_stale_delivery.
Print Assumptions target_exclusive.
Print Assumptions one_outstanding_request.
Print Assumptions one_request_involves.
Print Assumptions every_action_admitted.
Print Assumptions request_safety.
Print Assumptions records_name_runs.
Print Assumptions nothing_stale_at_restart.
Print Assumptions restart_keeps_peers.
Print Assumptions first_entry_fresh.
Print Assumptions entry_installed.
Print Assumptions installed_kept.
Print Assumptions installed_by_install.
Print Assumptions install_before_entry.
Print Assumptions word_bounded.
Print Assumptions restart_bit_by_notice.
Print Assumptions run_rises.
Print Assumptions harts_settle.
Print Assumptions restart_completes.
Print Assumptions resume_completes.
Print Assumptions notification_completes.
Print Assumptions no_wait_on_guest.
Print Assumptions restart_config_wf.
Print Assumptions resume_raises_the_doorbell.
Print Assumptions restart_reports_dropped_bits.
Print Assumptions restart_answer_then_notice.
Print Assumptions run_one_ends_fresh.
Print Assumptions restart_waits_for_the_mark.
Print Assumptions stale_request_refused.
Print Assumptions own_restart_ends_fresh.
Print Assumptions three_config_wf.
Print Assumptions three_domains_two_requests.
Print Assumptions three_domains_complete.
