(* SPDX-License-Identifier: GPL-3.0-only *)
(*
 * Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
 *)

(*
 * Purpose: an instance of the lifecycle model, restart_config, of the
 * scenario restart's shape (planning/mvp-m18-design.md, 4.5 and 4.13):
 * two VS domains; VS domain 0 (host_t) holds the grants pause, terminate,
 * enter, and restart on VS domain 1 (prot_t); a binding each way, of bits
 * 0 to 31; VS domain 1 restartable, with bit 63 as its restart's bit on
 * its binding to VS domain 0. Its well-formedness (4.5's validation), and
 * runs of labels computed from its start, each of which reaches a state
 * where the boot has not failed, with named facts: they show that the
 * model's checks pass on these runs, and that the statements about the
 * model have cases that meet their antecedents.
 * Run one: VS domain 0 pauses VS domain 1, notifies it while it is
 * paused, resumes it (the doorbell raised at the resume, VS domain 1's
 * guest having taken its word before the pause), terminates it, and
 * restarts it: the answer, then the restart's notice to VS domain 0,
 * then its receipt; the new run enters at its start state.
 * Run two: VS domain 1 reboots itself while VS domain 0's request to
 * pause it waits in VS domain 0's ring below the mark: RESTART is not
 * posted before that request is answered INVALID_STATE, naming the new
 * run; the new run enters at its start state, and VS domain 0's pages are
 * as its own steps left them.
 * A second instance, three_config, of three VS domains: a run on which
 * two requests involve one VS domain at once, and both complete, so that
 * the statement that one request at a time involves a VS domain
 * (LifecycleClaims) holds of two VS domains alone.
 * Bound: the values of G-stage roots, frames, copies, and profiles are
 * numbers that stand for what they name.
 * Imports: the standard library alone, and the lifecycle modules.
 *)

From Stdlib Require Import Bool List PeanoNat Lia.
Require Import LifecycleModel LifecycleFacts LifecycleClaims.
Import ListNotations.

(* ------------------------------------------------------------------ *)
(* The configuration                                                   *)
(* ------------------------------------------------------------------ *)

Definition restart_grant (r t : nat) : list func :=
  match r, t with
  | 0, 1 => [FPause; FTerm; FResume; FRestart]
  | _, _ => []
  end.

Definition restart_mask (s r : nat) : bits :=
  match s, r with
  | 0, 1 | 1, 0 => seq 0 32
  | _, _ => []
  end.

Definition restart_rbit (s r : nat) : option nat :=
  match s, r with
  | 1, 0 => Some 63
  | _, _ => None
  end.

Definition restart_config : config :=
  mkConfig 2 restart_grant restart_mask restart_rbit (fun d => Nat.eqb d 1)
    (fun d => 100 + d) (fun d => 200 + d) (fun d => 300 + d)
    (fun d => 400 + d).

(* Each grant, binding, and restart bit of restart_config, by cases. *)
Theorem restart_config_wf : wf restart_config.
Proof.
  unfold wf. simpl.
  refine (conj _ (conj _ (conj _ (conj _ (conj _ _))))).
  - lia.
  - intros r t f H. destruct r as [|[|r]]; destruct t as [|[|t]];
      simpl in H; try contradiction.
    destruct H as [<-|[<-|[<-|[<-|[]]]]]; repeat split; try lia;
      try discriminate; intros; reflexivity.
  - intros s r H; destruct s as [|[|s]]; destruct r as [|[|r]];
      simpl in H; try (exfalso; apply H; reflexivity); lia.
  - intros s r b H; destruct s as [|[|s]]; destruct r as [|[|r]];
      simpl in H; try discriminate H; injection H as <-.
    split; [discriminate|]. split; [reflexivity|].
    unfold restart_mask. rewrite in_seq. lia.
  - intros s1 s2 r b E H1 H2; try unfold bound_bits in *;
      destruct s1 as [|[|s1]]; destruct s2 as [|[|s2]];
      destruct r as [|[|r]]; simpl in H1, H2; try contradiction; lia.
  - intros d H. apply Nat.eqb_eq in H. lia.
Qed.

(* ------------------------------------------------------------------ *)
(* Run one: pause, notify, resume, terminate, restart                  *)
(* ------------------------------------------------------------------ *)

Definition boot_labels : list label :=
  [LInstall 0; LInstall 1; LEnter 0; LEnter 1].

(* VS domain 1's guest takes its word (and arms its doorbell) and
   computes; VS domain 0 pauses it, notifies it of bit 5 while it is
   paused, and resumes it. *)
Definition run_one_resumed : list label :=
  boot_labels ++
  [LGuest 1 GTake; LGuest 1 (GRun 11 12 13 14 false);
   LGuest 0 (GCall FPause 1 []); LTake 0; LExit 1; LServe 1; LTake 1;
   LServe 0; LEnter 0;
   LGuest 0 (GCall FNotify 1 [5]); LTake 0; LServe 1; LTake 1;
   LServe 0; LEnter 0;
   LGuest 0 (GCall FResume 1 []); LTake 0; LServe 1; LTake 1;
   LServe 0; LEnter 0; LEnter 1].

(* VS domain 0 terminates VS domain 1, then restarts it; VS domain 1's
   hart reaches the restart's completion point and reports. *)
Definition run_one_reported : list label :=
  run_one_resumed ++
  [LGuest 0 (GCall FTerm 1 []); LTake 0; LExit 1; LServe 1; LTake 1;
   LServe 0; LEnter 0;
   LGuest 0 (GCall FRestart 1 []); LTake 0; LPost 1; LServe 1; LReport 1].

(* Hart 0 takes RESTARTED: the answer to VS domain 0, then the notice. *)
Definition run_one_restarted : list label :=
  run_one_reported ++ [LTake 1].

(* VS domain 0's hart takes the answer and the notice; hart 0 its
   receipt; both enter. *)
Definition run_one : list label :=
  run_one_restarted ++ [LServe 0; LServe 0; LTake 0; LEnter 1; LEnter 0].

(* The paused frame is the resumed run's; the bit sent while paused waits
   in the word, and the resume raises the doorbell, armed in this run. *)
Theorem resume_raises_the_doorbell : run_reaches restart_config
  run_one_resumed
  (fun s => t_ph (s_track s 1) = CRun /\ h_ph (s_hart s 1) = PVS /\
     h_frame (s_hart s 1) = 13 /\ h_run (s_hart s 1) = 1 /\
     h_word (s_hart s 1) = [5] /\ h_db (s_hart s 1) = true).
Proof.
  vm_compute. repeat split.
Qed.

(* At its completion point and report: the new run, the start state, and
   the earlier run's bits dropped and reported; hart 0 holds it restarting
   until it takes the report. *)
Theorem restart_reports_dropped_bits : run_reaches restart_config
  run_one_reported
  (fun s => s_out s 1 = [ORestarted 2 [5]] /\ h_ph (s_hart s 1) = PFirst /\
     h_run (s_hart s 1) = 2 /\ h_word (s_hart s 1) = [] /\
     h_armed (s_hart s 1) = false /\ h_db (s_hart s 1) = false /\
     h_frame (s_hart s 1) = c_frame0 restart_config 1 /\
     h_win (s_hart s 1) = c_copy restart_config 1 /\
     t_ph (s_track s 1) = CRestarting /\ t_run (s_track s 1) = 2).
Proof.
  vm_compute. repeat split.
Qed.

(* RESTARTED taken: the request completed first, with both runs, then the
   notice of the restart's bit to VS domain 0, which is running and no
   longer involved. *)
Theorem restart_answer_then_notice : run_reaches restart_config
  run_one_restarted
  (fun s => s_in s 0 = [IAnswer 5 ASuccess 1 2; INotify 1 2 [63] 1 true] /\
     t_notice (s_track s 0) = Some (1, 2) /\
     t_ph (s_track s 1) = CRun /\ t_await (s_track s 0) = false).
Proof.
  vm_compute. repeat split.
Qed.

(* The new run entered at its start state; VS domain 0 took the notice;
   nothing is in flight. *)
Theorem run_one_ends_fresh : run_reaches restart_config run_one
  (fun s => h_ph (s_hart s 1) = PVS /\ h_run (s_hart s 1) = 2 /\
     h_lrun (s_hart s 1) = 2 /\
     h_frame (s_hart s 1) = c_frame0 restart_config 1 /\
     h_word (s_hart s 0) = [63] /\ t_notice (s_track s 0) = None /\
     t_ph (s_track s 1) = CRun /\ t_run (s_track s 1) = 2 /\
     s_in s 0 = [] /\ s_in s 1 = [] /\ s_out s 0 = [] /\ s_out s 1 = []).
Proof.
  vm_compute. repeat split.
Qed.

(* ------------------------------------------------------------------ *)
(* Run two: an own reboot, and a stale request                         *)
(* ------------------------------------------------------------------ *)

(* Both guests compute; VS domain 1 reboots itself; VS domain 0 asks to
   pause it; hart 0 takes VS domain 1's request first and decides its
   restart, which marks VS domain 0's ring after that request. *)
Definition run_two_decided : list label :=
  boot_labels ++
  [LGuest 0 (GRun 70 71 72 73 false); LGuest 1 (GRun 7 8 9 10 true);
   LGuest 1 GReboot; LGuest 0 (GCall FPause 1 []); LTake 1].

(* Hart 0 takes VS domain 0's request, below the mark. *)
Definition run_two_stale : list label := run_two_decided ++ [LTake 0].

Definition run_two : list label :=
  run_two_stale ++
  [LPost 1; LServe 1; LReport 1; LTake 1; LServe 0; LServe 0; LTake 0;
   LEnter 1; LEnter 0].

(* Decided: VS domain 1 restarting at run 2, its mark in VS domain 0's
   ring after the queued request, and RESTART not yet postable. *)
Theorem restart_waits_for_the_mark : run_reaches restart_config
  run_two_decided
  (fun s => t_ph (s_track s 1) = CRestarting /\ t_run (s_track s 1) = 2 /\
     t_mark (s_track s 1) 0 = 1 /\ t_taken (s_track s 0) = 0 /\
     step s (LPost 1) = None).
Proof.
  vm_compute. repeat split.
Qed.

(* The request queued before the decision is stale: answered
   INVALID_STATE, naming VS domain 1's new run. *)
Theorem stale_request_refused : run_reaches restart_config run_two_stale
  (fun s => s_in s 0 = [IAnswer 1 AState 1 2] /\
     t_pend (s_track s 1) <> None /\ t_post (s_track s 1) = true).
Proof.
  vm_compute. repeat split. intro E. discriminate E.
Qed.

(* The own restart completed with no answer; the new run entered at its
   start state; VS domain 0's pages as its own steps left them. *)
Theorem own_restart_ends_fresh : run_reaches restart_config run_two
  (fun s => h_ph (s_hart s 1) = PVS /\ h_run (s_hart s 1) = 2 /\
     h_lrun (s_hart s 1) = 2 /\
     h_frame (s_hart s 1) = c_frame0 restart_config 1 /\
     h_win (s_hart s 1) = c_copy restart_config 1 /\
     h_page (s_hart s 1) = 0 /\ h_csr (s_hart s 1) = 0 /\
     h_db (s_hart s 1) = false /\ h_page (s_hart s 0) = 71 /\
     h_word (s_hart s 0) = [63] /\ t_await (s_track s 1) = false /\
     t_ph (s_track s 1) = CRun /\ s_in s 0 = [] /\ s_in s 1 = [] /\
     s_out s 0 = [] /\ s_out s 1 = []).
Proof.
  vm_compute. repeat split.
Qed.

(* ------------------------------------------------------------------ *)
(* Three VS domains: two requests involve one VS domain                *)
(* ------------------------------------------------------------------ *)

(* VS domain 1 holds a binding to VS domain 0, of bit 0; VS domain 0 holds
   the grant pause on VS domain 2; none is restartable. *)
Definition three_grant (r t : nat) : list func :=
  match r, t with 0, 2 => [FPause] | _, _ => [] end.

Definition three_mask (s r : nat) : bits :=
  match s, r with 1, 0 => [0] | _, _ => [] end.

Definition three_config : config :=
  mkConfig 3 three_grant three_mask (fun _ _ => None) (fun _ => false)
    (fun d => 100 + d) (fun d => 200 + d) (fun d => 300 + d)
    (fun d => 400 + d).

Theorem three_config_wf : wf three_config.
Proof.
  unfold wf. simpl.
  refine (conj _ (conj _ (conj _ (conj _ (conj _ _))))).
  - lia.
  - intros r t f H. destruct r as [|[|[|r]]]; destruct t as [|[|[|t]]];
      simpl in H; try contradiction.
    destruct H as [<-|[]]. repeat split; try lia; discriminate.
  - intros s r H; destruct s as [|[|s]]; destruct r as [|r];
      simpl in H; try (exfalso; apply H; reflexivity); lia.
  - intros s r b H. discriminate H.
  - intros s1 s2 r b E H1 H2; try unfold bound_bits in *;
      destruct s1 as [|[|s1]]; destruct s2 as [|[|s2]];
      destruct r as [|r]; simpl in H1, H2; try contradiction; lia.
  - intros d H. discriminate H.
Qed.

Definition three_boot : list label :=
  [LInstall 0; LInstall 1; LInstall 2; LEnter 0; LEnter 1; LEnter 2].

(* VS domain 1 notifies VS domain 0, which hart 0 delivers; before VS
   domain 0's hart takes the NOTIFY, its guest asks to pause VS domain 2,
   which hart 0 delivers too: VS domain 0 awaits no answer at hart 0 when
   it asks, and VS domain 2 is involved in nothing. *)
Definition three_two : list label :=
  three_boot ++
  [LGuest 1 (GCall FNotify 0 [0]); LTake 1; LGuest 0 (GCall FPause 2 []);
   LTake 0].

(* VS domain 0's hart takes the NOTIFY in its wait; both requests
   complete. *)
Definition three_done : list label :=
  three_two ++
  [LServe 0; LTake 0; LExit 2; LServe 2; LTake 2; LServe 0; LServe 1;
   LEnter 0; LEnter 1].

(* Two requests involve VS domain 0 at once, as their target and as their
   requester, on a run where the boot has not failed. *)
Theorem three_domains_two_requests : run_reaches three_config three_two
  (fun s => involving s 0 = [0; 2]).
Proof.
  vm_compute. repeat split.
Qed.

(* Both complete: the NOTIFY's bit in VS domain 0's word, VS domain 2
   paused, and nothing in flight. *)
Theorem three_domains_complete : run_reaches three_config three_done
  (fun s => h_word (s_hart s 0) = [0] /\ t_ph (s_track s 2) = CPaused /\
     h_ph (s_hart s 0) = PVS /\ h_ph (s_hart s 1) = PVS /\
     involving s 0 = [] /\ s_in s 0 = [] /\ s_in s 1 = [] /\
     s_in s 2 = [] /\ s_out s 0 = [] /\ s_out s 1 = [] /\ s_out s 2 = []).
Proof.
  vm_compute. repeat split.
Qed.
