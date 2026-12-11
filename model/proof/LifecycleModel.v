(* SPDX-License-Identifier: GPL-3.0-only *)
(*
 * Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
 *)

(*
 * Purpose: the model of MVP M18's lifecycle of a VS domain (pause,
 * resume, terminate, restart) and of its notifications, with run numbers
 * (planning/mvp-m18-design.md, 4.12, with 4.1, 4.2, 4.4, and 4.6 to 4.8).
 * A configuration declares VS domains with their grants, bindings,
 * restart attributes, G-stage roots, first-entry frames, and pristine
 * copies. Hart 0, the control hart, takes each VS domain's records from its
 * outbound ring, decides each request against the sealed records and its
 * tracked phases and runs, and posts orders, notifications, the restart's
 * notices, and answers to the inbound rings. Each VS-domain hart enters
 * its VS domain, exits, takes its records, and carries out a pause, a
 * resume, a terminate, a notification, and a restart, which is one step
 * to the start state ending at its completion point (4.2), then its
 * report. Each guest's own steps are labels of their own. A run is any
 * interleaving of those steps (exec, reach).
 * Premises: 4.5's validation and 4.1's bounds (wf) are a hypothesis of
 * each theorem that needs them. Each other premise of 4.12 that the model
 * takes is a definition here: the harts run the monitor's code (the step
 * function); each ring carries whole records in order (lists, appended at
 * the end and taken at the head); run numbers do not wrap (nat); one step
 * at a time, each atomic, which is sequential consistency, labelled and
 * not promoted; the restart is one step whose post-state is installed
 * (4.12's model assumption); a guest writes its own window, pages, frame,
 * VS-level state, and doorbell alone (GRun).
 * Left out, each outside the protocol's state (4.12's obligations rest on
 * none of them): the boot before the barrier and the boot's end
 * (complete()); console lines, denials, PING and PONG, the input ring,
 * every count, the entry's stamp, and every audit line; the local answers
 * of FID 5 and of SRST (NOT_SUPPORTED, a type or a reason out of range);
 * the restart's inner steps 2 to 17, with their residues, comparisons,
 * digests, readbacks, and the three orders of 4.2, which are premises,
 * named and not modelled; a full ring, a wait that passes its bound, and
 * a readback that fails, which the label LFail stands for (any hart may
 * fail the boot at any step); the guard of 4.8 that answers a target
 * involved at a restart's decision, which this model's decision makes
 * unreachable; a breached hart (Revision 7, R7.4); secret pages,
 * assignment units, M16's changes, the copy's extent and its row of the
 * physical access profile, and bit widths, which 4.5's validation
 * refuses, places, or bounds; the classes of the start state that it
 * keeps (hstateen0, the FP and vector state, vsiselect), which no step
 * writes.
 * Bound: an abstract model. A value of a field stands for what it names
 * (a window's contents, a frame, the VS-level state): only its
 * equalities matter.
 * Imports: the standard library alone. Nothing of Model 0.2, of stage 1,
 * of Model 0.3, or of M16's mapping model is a premise.
 *)

From Stdlib Require Import Bool List PeanoNat.
Import ListNotations.

(* ------------------------------------------------------------------ *)
(* Words of bits, and small functions                                  *)
(* ------------------------------------------------------------------ *)

(* A word of bits is the set of its bit numbers: ORing two words is
   their union (here their concatenation), and "names every bit" is
   inclusion. *)
Definition bits : Type := list nat.

Definition memb (x : nat) (b : bits) : bool := existsb (Nat.eqb x) b.

Definition subsetb (a b : bits) : bool := forallb (fun x => memb x b) a.

Definition is_nil {A : Type} (l : list A) : bool :=
  match l with [] => true | _ => false end.

Definition is_some {A : Type} (o : option A) : bool :=
  match o with Some _ => true | None => false end.

(* The pointwise update of a map over VS domains. *)
Definition upd {A : Type} (f : nat -> A) (k : nat) (v : A) : nat -> A :=
  fun x => if Nat.eqb x k then v else f x.

(* ------------------------------------------------------------------ *)
(* The sealed configuration (4.1, 4.5)                                 *)
(* ------------------------------------------------------------------ *)

(* The functions of the vocabulary that cross to hart 0: FIDs 0 to 4
   (4.4). FID 5, the take, is local to its caller's hart: a guest label
   of its own. *)
Inductive func : Type := FPause | FTerm | FResume | FRestart | FNotify.

Definition func_eqb (a b : func) : bool :=
  match a, b with
  | FPause, FPause | FTerm, FTerm | FResume, FResume
  | FRestart, FRestart | FNotify, FNotify => true
  | _, _ => false
  end.

(* VS domains are 0 to c_n - 1. c_grant r t: the functions that r may ask
   of t (pause, terminate, resume for the permission enter, restart);
   c_mask s r: the bits of the binding from sender s to receiver r, []
   where there is none; c_rbit s r: that binding's restart bit;
   c_restartable d: the restart attribute; c_root d: the sealed G-stage
   root and VMID; c_frame0 d: the sealed first-entry frame; c_copy d: the
   window's start value, placed from the pristine copy; c_profile d: the
   physical access profile. *)
Record config : Type := mkConfig {
  c_n : nat;
  c_grant : nat -> nat -> list func;
  c_mask : nat -> nat -> bits;
  c_rbit : nat -> nat -> option nat;
  c_restartable : nat -> bool;
  c_root : nat -> nat;
  c_frame0 : nat -> nat;
  c_copy : nat -> nat;
  c_profile : nat -> nat }.

(* The bits that the binding from s to r lets a record carry to r: its
   mask and its restart bit. *)
Definition bound_bits (c : config) (s r : nat) : bits :=
  c_mask c s r ++ match c_rbit c s r with Some b => [b] | None => [] end.

(* 4.5's validation and 4.1's bounds, as far as the model's records
   reach: a grant names two distinct VS domains, holds no notification,
   and holds restart only towards a restartable VS domain (4.5; A3); a
   binding names two distinct VS domains (A3); a restart bit is on a
   binding from a restartable sender, and outside its mask (4.5); a
   binding has at most one, and may have none (5.3, row 21); two bindings
   to one receiver share no bit, restart bits included (A5, as Revision
   7's R7.6 reads it). The masks are not bounded to 64 bits here. *)
Definition wf (c : config) : Prop :=
  1 <= c_n c /\
  (forall r t f, In f (c_grant c r t) ->
     r < c_n c /\ t < c_n c /\ r <> t /\ f <> FNotify /\
     (f = FRestart -> c_restartable c t = true)) /\
  (forall s r, c_mask c s r <> [] -> s < c_n c /\ r < c_n c /\ s <> r) /\
  (forall s r b, c_rbit c s r = Some b ->
     c_mask c s r <> [] /\ c_restartable c s = true /\
     ~ In b (c_mask c s r)) /\
  (forall s1 s2 r b, s1 <> s2 -> In b (bound_bits c s1 r) ->
     ~ In b (bound_bits c s2 r)) /\
  (forall d, c_restartable c d = true -> d < c_n c).

(* ------------------------------------------------------------------ *)
(* The records (4.4, 4.8)                                              *)
(* ------------------------------------------------------------------ *)

(* A request, as its requester's hart writes it: the requester's run, its
   sequence number, the function, the target, the bits of a notification,
   and whether it is the VS domain's own restart (its system-reset reboot
   with reason none). q_trun is a ghost that no check reads: hart 0's run
   of the target when the request was published, the run that 4.8 binds
   by the request's place in its ring. *)
Record req : Type := mkReq {
  q_run : nat;
  q_seq : nat;
  q_fn : func;
  q_tgt : nat;
  q_bits : bits;
  q_own : bool;
  q_trun : nat }.

(* A VS-domain hart's records to hart 0: a request (MGMT_REQUEST, or the
   own restart's); a report (PAUSED, TERMINATED, RESUMED, NOTIFIED), with
   the reporter's run and the requester; the notice's receipt, with the
   receiver's run, the restarted VS domain, and its new run; RESTARTED,
   with the new run and the dropped bits; SHUTDOWN. *)
Inductive orec : Type :=
| ORequest (q : req)
| OReport (f : func) (run requester : nat)
| ONoticed (run sender srun : nat)
| ORestarted (run : nat) (dropped : bits)
| OShutdown (run : nat).

(* The answers of 4.4: success, SBI_ERR_INVALID_PARAM, SBI_ERR_DENIED,
   SBI_ERR_INVALID_STATE. *)
Inductive answer : Type := ASuccess | AParam | ADenied | AState.

(* Hart 0's records to a VS-domain hart: an order (PAUSE, TERMINATE,
   RESUME, and RESTART, which names the new run), with the requester and
   the run of the hart that takes it; a NOTIFY, with the sender, its run,
   the bits, the receiver's run, and the notice's tag; an answer
   (MGMT_RESULT), with the sequence, the code, and both runs. *)
Inductive irec : Type :=
| IOrder (f : func) (requester run : nat)
| INotify (sender srun : nat) (b : bits) (run : nat) (notice : bool)
| IAnswer (seq : nat) (a : answer) (run trun : nat).

(* ------------------------------------------------------------------ *)
(* A VS-domain hart (4.2, 4.7, 4.9)                                    *)
(* ------------------------------------------------------------------ *)

(* PBoot: before the boot's install. PFirst: installed; the next entry
   is its run's first. PVS: its guest runs. PHS: in HS mode after an exit
   or a tick, taking records, then entering. PWait own: waiting in HS mode
   for the answer to its request (own: its own restart's). PPaused,
   PTerm, PStop: paused, terminated, shut down. PDone dropped: at the
   restart's completion point, its report to come. *)
Inductive phase : Type :=
| PBoot
| PFirst
| PVS
| PHS
| PWait (own : bool)
| PPaused
| PTerm
| PStop
| PDone (dropped : bits).

(* The last lifecycle event of a hart: a ghost, read by the statements
   alone. *)
Inductive event : Type :=
| EvBoot
| EvEntered
| EvPause
| EvResume
| EvTerm
| EvShut
| EvRestart.

(* The hart's state, its classes grouped as the protocol treats them
   (4.2's matrix): h_run, its run; h_seq, its request sequence; h_inst,
   the G-stage root that its install set (installed, 4.12); h_win, the
   window; h_page, the declared pages that its VS domain writes; h_frame,
   the saved frame; h_csr, the VS-level and entry state of the entry reset
   and the arm helper, as one value; h_word, h_armed, h_db, the word of
   bits, the arming, and the doorbell (hvip.VSSIP). Ghosts: h_ev, the
   last event; h_pframe, the frame saved at the last pause; h_lrun, the
   run at the last entry. *)
Record hart : Type := mkHart {
  h_ph : phase;
  h_run : nat;
  h_seq : nat;
  h_inst : option nat;
  h_win : nat;
  h_page : nat;
  h_frame : nat;
  h_csr : nat;
  h_word : bits;
  h_armed : bool;
  h_db : bool;
  h_ev : event;
  h_pframe : nat;
  h_lrun : nat }.

(* 4.12's predicate: the hart's install of its sealed G-stage root, with
   its readback, has set it. *)
Definition installed (c : config) (d : nat) (h : hart) : Prop :=
  h_inst h = Some (c_root c d).

Definition installedb (c : config) (d : nat) (h : hart) : bool :=
  match h_inst h with Some r => Nat.eqb r (c_root c d) | None => false end.

(* The start state of 4.2's matrix, for the model's classes. *)
Definition at_start (c : config) (d : nat) (h : hart) : Prop :=
  h_inst h = Some (c_root c d) /\ h_win h = c_copy c d /\ h_page h = 0 /\
  h_frame h = c_frame0 c d /\ h_csr h = 0 /\ h_word h = [] /\
  h_armed h = false /\ h_db h = false /\ h_seq h = 0.

Definition set_ph (p : phase) (h : hart) : hart :=
  mkHart p (h_run h) (h_seq h) (h_inst h) (h_win h) (h_page h)
    (h_frame h) (h_csr h) (h_word h) (h_armed h) (h_db h) (h_ev h)
    (h_pframe h) (h_lrun h).

Definition set_seq (n : nat) (h : hart) : hart :=
  mkHart (h_ph h) (h_run h) n (h_inst h) (h_win h) (h_page h)
    (h_frame h) (h_csr h) (h_word h) (h_armed h) (h_db h) (h_ev h)
    (h_pframe h) (h_lrun h).

Definition set_inst (r : option nat) (h : hart) : hart :=
  mkHart (h_ph h) (h_run h) (h_seq h) r (h_win h) (h_page h)
    (h_frame h) (h_csr h) (h_word h) (h_armed h) (h_db h) (h_ev h)
    (h_pframe h) (h_lrun h).

Definition set_word (b : bits) (h : hart) : hart :=
  mkHart (h_ph h) (h_run h) (h_seq h) (h_inst h) (h_win h) (h_page h)
    (h_frame h) (h_csr h) b (h_armed h) (h_db h) (h_ev h)
    (h_pframe h) (h_lrun h).

Definition set_armed (a : bool) (h : hart) : hart :=
  mkHart (h_ph h) (h_run h) (h_seq h) (h_inst h) (h_win h) (h_page h)
    (h_frame h) (h_csr h) (h_word h) a (h_db h) (h_ev h)
    (h_pframe h) (h_lrun h).

Definition set_db (a : bool) (h : hart) : hart :=
  mkHart (h_ph h) (h_run h) (h_seq h) (h_inst h) (h_win h) (h_page h)
    (h_frame h) (h_csr h) (h_word h) (h_armed h) a (h_ev h)
    (h_pframe h) (h_lrun h).

Definition set_ev (v : event) (h : hart) : hart :=
  mkHart (h_ph h) (h_run h) (h_seq h) (h_inst h) (h_win h) (h_page h)
    (h_frame h) (h_csr h) (h_word h) (h_armed h) (h_db h) v
    (h_pframe h) (h_lrun h).

Definition set_pframe (f : nat) (h : hart) : hart :=
  mkHart (h_ph h) (h_run h) (h_seq h) (h_inst h) (h_win h) (h_page h)
    (h_frame h) (h_csr h) (h_word h) (h_armed h) (h_db h) (h_ev h)
    f (h_lrun h).

Definition set_lrun (n : nat) (h : hart) : hart :=
  mkHart (h_ph h) (h_run h) (h_seq h) (h_inst h) (h_win h) (h_page h)
    (h_frame h) (h_csr h) (h_word h) (h_armed h) (h_db h) (h_ev h)
    (h_pframe h) n.

(* What a guest's computation writes: its window, its pages, its frame,
   its VS-level state, and its own doorbell (with hideleg bit 2 set,
   vsip.SSIP is an alias of hip.VSSIP: 4.7). *)
Definition set_guest (w p f v : nat) (db : bool) (h : hart) : hart :=
  mkHart (h_ph h) (h_run h) (h_seq h) (h_inst h) w p f v (h_word h)
    (h_armed h) db (h_ev h) (h_pframe h) (h_lrun h).

(* The restart's step on the hart (4.2, steps 1 to 17, as one step): the
   new run, the request sequence zero, the G-stage root installed, the
   window placed from the copy, the pages cleared, the first-entry frame,
   the entry and VS-level state at its start value, the word cleared and
   its bits kept for the report, the doorbell disarmed and cleared. *)
Definition restarted (c : config) (d run : nat) (h : hart) : hart :=
  mkHart (PDone (h_word h)) run 0 (Some (c_root c d)) (c_copy c d) 0
    (c_frame0 c d) 0 [] false false EvRestart (h_pframe h) (h_lrun h).

(* ------------------------------------------------------------------ *)
(* Hart 0's state of each VS domain (4.4, 4.7, 4.8)                    *)
(* ------------------------------------------------------------------ *)

Inductive cphase : Type := CRun | CPaused | CTerm | CStop | CRestarting.

Definition cphase_eqb (a b : cphase) : bool :=
  match a, b with
  | CRun, CRun | CPaused, CPaused | CTerm, CTerm | CStop, CStop
  | CRestarting, CRestarting => true
  | _, _ => false
  end.

(* A request pending on a target: its requester, function, own flag,
   bits, sequence, the requester's run, and the target's run as bound
   (for a restart, the decided new run). *)
Record pend : Type := mkPend {
  p_req : nat;
  p_fn : func;
  p_own : bool;
  p_bits : bits;
  p_seq : nat;
  p_rrun : nat;
  p_trun : nat }.

(* Hart 0's state of a VS domain: its phase, its run, its last request
   sequence; t_await, whether it awaits its own request's answer; t_pend,
   the request pending on it; t_notice, the restart's notice in flight to
   it (the restarted VS domain and its new run); t_post, a restart decided
   whose RESTART is not yet posted; t_taken, the records taken from its
   outbound ring (the reader's position); t_mark x, its mark in VS domain
   x's outbound ring (4.8). *)
Record track : Type := mkTrack {
  t_ph : cphase;
  t_run : nat;
  t_seq : nat;
  t_await : bool;
  t_pend : option pend;
  t_notice : option (nat * nat);
  t_post : bool;
  t_taken : nat;
  t_mark : nat -> nat }.

Definition set_tph (p : cphase) (k : track) : track :=
  mkTrack p (t_run k) (t_seq k) (t_await k) (t_pend k) (t_notice k)
    (t_post k) (t_taken k) (t_mark k).

Definition set_tseq (n : nat) (k : track) : track :=
  mkTrack (t_ph k) (t_run k) n (t_await k) (t_pend k) (t_notice k)
    (t_post k) (t_taken k) (t_mark k).

Definition set_await (a : bool) (k : track) : track :=
  mkTrack (t_ph k) (t_run k) (t_seq k) a (t_pend k) (t_notice k)
    (t_post k) (t_taken k) (t_mark k).

Definition set_pend (p : option pend) (k : track) : track :=
  mkTrack (t_ph k) (t_run k) (t_seq k) (t_await k) p (t_notice k)
    (t_post k) (t_taken k) (t_mark k).

Definition set_notice (n : option (nat * nat)) (k : track) : track :=
  mkTrack (t_ph k) (t_run k) (t_seq k) (t_await k) (t_pend k) n
    (t_post k) (t_taken k) (t_mark k).

Definition set_post (a : bool) (k : track) : track :=
  mkTrack (t_ph k) (t_run k) (t_seq k) (t_await k) (t_pend k)
    (t_notice k) a (t_taken k) (t_mark k).

Definition set_taken (n : nat) (k : track) : track :=
  mkTrack (t_ph k) (t_run k) (t_seq k) (t_await k) (t_pend k)
    (t_notice k) (t_post k) n (t_mark k).

(* ------------------------------------------------------------------ *)
(* The state                                                           *)
(* ------------------------------------------------------------------ *)

(* s_seal: hart 0's sealed records; s_pub d: VS domain d's hart's
   published copy of them (its bindings, attribute, G-stage root, frame,
   and copy); the harts; hart 0's tracks; each VS domain's outbound ring
   (to hart 0) and inbound ring (from hart 0); and whether the boot has
   failed. No step writes s_seal or s_pub. *)
Record sys : Type := mkSys {
  s_seal : config;
  s_pub : nat -> config;
  s_hart : nat -> hart;
  s_track : nat -> track;
  s_out : nat -> list orec;
  s_in : nat -> list irec;
  s_failed : bool }.

Definition set_hart (s : sys) (d : nat) (h : hart) : sys :=
  mkSys (s_seal s) (s_pub s) (upd (s_hart s) d h) (s_track s) (s_out s)
    (s_in s) (s_failed s).

Definition set_track (s : sys) (d : nat) (k : track) : sys :=
  mkSys (s_seal s) (s_pub s) (s_hart s) (upd (s_track s) d k) (s_out s)
    (s_in s) (s_failed s).

Definition set_out (s : sys) (d : nat) (l : list orec) : sys :=
  mkSys (s_seal s) (s_pub s) (s_hart s) (s_track s) (upd (s_out s) d l)
    (s_in s) (s_failed s).

Definition set_in (s : sys) (d : nat) (l : list irec) : sys :=
  mkSys (s_seal s) (s_pub s) (s_hart s) (s_track s) (s_out s)
    (upd (s_in s) d l) (s_failed s).

(* A check that fails fails the boot (4.10), and changes nothing else. *)
Definition fails (s : sys) : sys :=
  mkSys (s_seal s) (s_pub s) (s_hart s) (s_track s) (s_out s) (s_in s)
    true.

Definition post_out (s : sys) (d : nat) (r : orec) : sys :=
  set_out s d (s_out s d ++ [r]).

Definition post_in (s : sys) (d : nat) (r : irec) : sys :=
  set_in s d (s_in s d ++ [r]).

(* After the barrier: each VS-domain hart before its boot's install, at
   run 1, with its classes at their start values; hart 0 holds each VS
   domain running, at run 1, with nothing in flight; the rings empty. *)
Definition start_hart (c : config) (d : nat) : hart :=
  mkHart PBoot 1 0 None (c_copy c d) 0 (c_frame0 c d) 0 [] false false
    EvBoot 0 0.

Definition start_track : track :=
  mkTrack CRun 1 0 false None None false 0 (fun _ => 0).

Definition init (c : config) : sys :=
  mkSys c (fun _ => c) (start_hart c) (fun _ => start_track)
    (fun _ => []) (fun _ => []) false.

(* ------------------------------------------------------------------ *)
(* The labels                                                          *)
(* ------------------------------------------------------------------ *)

(* A guest's own steps: GRun, its computation, which writes what its
   guest can reach; GCall f t b, a call of FIDs 0 to 4; GTake, FID 5,
   which returns its word, clears it, and arms the doorbell; GReboot, a
   system reset of type cold or warm reboot with reason none (4.4, rows 3,
   4, 5, and 7 of the self-reboot's table: a warm reboot is a cold one);
   GShutdown, a shutdown with reason none (row 1); GFailure, reason
   failure (rows 2 and 6). *)
Inductive glabel : Type :=
| GRun (win page frame csr : nat) (db : bool)
| GCall (f : func) (t : nat) (b : bits)
| GTake
| GReboot
| GShutdown
| GFailure.

(* The harts' steps: a VS-domain hart's boot install, entry, exit (an
   exit of its guest or its tick), take of one record from its inbound
   ring, and the restart's report; hart 0's take of one record from a VS
   domain's outbound ring, and its post of a decided RESTART; and LFail,
   by which any hart fails the boot. *)
Inductive label : Type :=
| LGuest (d : nat) (g : glabel)
| LInstall (d : nat)
| LEnter (d : nat)
| LExit (d : nat)
| LServe (d : nat)
| LReport (d : nat)
| LTake (e : nat)
| LPost (t : nat)
| LFail.

(* The labels of the harts' own code: neither a guest's nor a failure. *)
Definition hart_label (l : label) : bool :=
  match l with LGuest _ _ | LFail => false | _ => true end.

(* ------------------------------------------------------------------ *)
(* Hart 0's decision (4.4, 4.6)                                        *)
(* ------------------------------------------------------------------ *)

(* A VS domain is involved while a request is pending on it, while it
   awaits its own request's answer, or while a notice is in flight to it
   (4.4, check 4; 4.7). *)
Definition involved (k : track) : bool :=
  is_some (t_pend k) || t_await k || is_some (t_notice k).

(* The target phases of 4.1's table. A restarting or a stopped target
   has none (Q17). *)
Definition phase_ok (f : func) (p : cphase) : bool :=
  match f, p with
  | FPause, CRun | FTerm, CRun | FTerm, CPaused | FResume, CPaused
  | FRestart, CPaused | FRestart, CTerm | FNotify, CRun
  | FNotify, CPaused => true
  | _, _ => false
  end.

(* Check 3's authority: a grant of the function, or, for a notification,
   a binding from r to t that names every bit. *)
Definition authorized (c : config) (r t : nat) (f : func) (b : bits)
  : bool :=
  match f with
  | FNotify => negb (is_nil (c_mask c r t)) && subsetb b (c_mask c r t)
  | _ => existsb (func_eqb f) (c_grant c r t)
  end.

(* Checks 3 and 4, in that order, over the sealed records and the tracked
   states alone; None delivers. For a VS domain's own restart, its
   restart attribute stands for a grant, and its state is read without
   the request that it has just made (4.4). *)
Definition decide (c : config) (k : nat -> track) (r : nat) (q : req)
  : option answer :=
  if q_own q then
    if negb (c_restartable c r) then Some ADenied
    else if is_some (t_pend (k r)) || is_some (t_notice (k r))
    then Some AState
    else None
  else if Nat.eqb (q_tgt q) r ||
          negb (authorized c r (q_tgt q) (q_fn q) (q_bits q))
  then Some ADenied
  else if involved (k (q_tgt q)) ||
          negb (phase_ok (q_fn q) (t_ph (k (q_tgt q))))
  then Some AState
  else None.

(* ------------------------------------------------------------------ *)
(* Hart 0's steps (4.4, 4.7, 4.8)                                      *)
(* ------------------------------------------------------------------ *)

(* The requester's checks, made before any other: its run is the one that
   hart 0 holds for it, it runs, it awaits no other answer, its sequence
   is the next, and an own request names its maker and a restart. *)
Definition requester_ok (k : track) (e : nat) (q : req) : bool :=
  Nat.eqb (q_run q) (t_run k) && cphase_eqb (t_ph k) CRun &&
  negb (t_await k) && Nat.eqb (q_seq q) (S (t_seq k)) &&
  (negb (q_own q) || (Nat.eqb (q_tgt q) e && func_eqb (q_fn q) FRestart)).

Definition answer_to (s : sys) (e : nat) (q : req) (a : answer)
  (trun : nat) : sys :=
  post_in s e (IAnswer (q_seq q) a (q_run q) trun).

Definition await (s : sys) (e : nat) : sys :=
  set_track s e (set_await true (s_track s e)).

(* A delivered request. A restart (a peer's, or an own reboot): the
   target restarting, its run advanced, the request pending with the new
   run, RESTART to be posted, and the target's marks set to the heads of
   the outbound rings; nothing is posted to the target yet. Any other: the
   request pending with the target's run, and its order or NOTIFY posted.
   The requester awaits its answer. *)
Definition deliver (s : sys) (e : nat) (q : req) : sys :=
  let t := q_tgt q in
  let kt := s_track s t in
  if q_own q || func_eqb (q_fn q) FRestart then
    await (set_track s t
      (mkTrack CRestarting (S (t_run kt)) (t_seq kt) (t_await kt)
         (Some (mkPend e (q_fn q) (q_own q) (q_bits q) (q_seq q) (q_run q)
                  (S (t_run kt))))
         (t_notice kt) true (t_taken kt)
         (fun x => t_taken (s_track s x) + length (s_out s x)))) e
  else
    await (post_in (set_track s t
      (set_pend (Some (mkPend e (q_fn q) false (q_bits q) (q_seq q)
                         (q_run q) (t_run kt))) kt)) t
      (if func_eqb (q_fn q) FNotify
       then INotify e (q_run q) (q_bits q) (t_run kt) false
       else IOrder (q_fn q) e (t_run kt))) e.

(* A request taken at position pos of e's outbound ring: the requester's
   checks (else the boot fails), then check 2 (INVALID_PARAM, with no
   target run), then the staleness of check 4 (a request that names
   another VS domain, below that VS domain's mark for e's ring:
   INVALID_STATE), then the decision. A refused request is answered at
   once. *)
Definition on_request (s : sys) (e pos : nat) (q : req) : sys :=
  let c := s_seal s in
  let k := s_track s e in
  if negb (requester_ok k e q) then fails s else
  let s1 := set_track s e (set_tseq (q_seq q) k) in
  let kt := s_track s1 (q_tgt q) in
  if (c_n c <=? q_tgt q) || (func_eqb (q_fn q) FNotify && is_nil (q_bits q))
  then answer_to s1 e q AParam 0
  else if negb (q_own q) && negb (Nat.eqb (q_tgt q) e) &&
          (pos <? t_mark kt e)
  then answer_to s1 e q AState (t_run kt)
  else match decide c (s_track s1) e q with
       | Some a => answer_to s1 e q a (t_run kt)
       | None => deliver s1 e q
       end.

(* A report of the target e: a request of f from rq pending on it, bound
   to e's run (else the boot fails); then e's phase, the request cleared,
   and the answer, success with both runs, to the requester. *)
Definition on_report (s : sys) (e : nat) (f : func) (run rq : nat) : sys :=
  let k := s_track s e in
  match t_pend k with
  | Some p =>
      if func_eqb (p_fn p) f && Nat.eqb (p_req p) rq && negb (p_own p) &&
         negb (func_eqb f FRestart) && Nat.eqb run (p_trun p)
      then
        let s1 := set_track s e (set_pend None (set_tph
                    (match f with
                     | FPause => CPaused
                     | FTerm => CTerm
                     | FResume => CRun
                     | _ => t_ph k
                     end) k)) in
        post_in (set_track s1 rq (set_await false (s_track s1 rq))) rq
          (IAnswer (p_seq p) ASuccess (p_rrun p) (p_trun p))
      else fails s
  | None => fails s
  end.

(* The receipt of the notice in flight to e (4.7). *)
Definition on_noticed (s : sys) (e run y yr : nat) : sys :=
  let k := s_track s e in
  match t_notice k with
  | Some (y', yr') =>
      if Nat.eqb y y' && Nat.eqb yr yr' && Nat.eqb run (t_run k)
      then set_track s e (set_notice None k)
      else fails s
  | None => fails s
  end.

(* The restart's notice to one receiver x of a binding from y with a
   restart bit, where x is a VS domain, running or paused, and involved in
   nothing else (4.7). *)
Definition eligible (k : track) : bool :=
  (cphase_eqb (t_ph k) CRun || cphase_eqb (t_ph k) CPaused) &&
  negb (involved k).

Definition notice_track (c : config) (y run x : nat) (k : track) : track :=
  if (x <? c_n c) && is_some (c_rbit c y x) && eligible k
  then set_notice (Some (y, run)) k else k.

Definition notice_in (c : config) (y run x : nat) (k : track) : list irec :=
  match c_rbit c y x with
  | Some rb =>
      if (x <? c_n c) && eligible k
      then [INotify y run [rb] (t_run k) true] else []
  | None => []
  end.

(* Hart 0 posts each receiver's notice, as its own effect. *)
Definition notices (s : sys) (y run : nat) : sys :=
  mkSys (s_seal s) (s_pub s) (s_hart s)
    (fun x => notice_track (s_seal s) y run x (s_track s x)) (s_out s)
    (fun x => s_in s x ++ notice_in (s_seal s) y run x (s_track s x))
    (s_failed s).

(* RESTARTED from e: e restarting, RESTART posted, a restart pending, and
   the run the decided one (else the boot fails); then e running, its
   sequence zero, the request completed (a peer's answered success with
   both runs; an own one with no answer), then the notices. *)
Definition on_restarted (s : sys) (e run : nat) : sys :=
  let k := s_track s e in
  match t_pend k with
  | Some p =>
      if cphase_eqb (t_ph k) CRestarting && negb (t_post k) &&
         func_eqb (p_fn p) FRestart && Nat.eqb run (t_run k) &&
         Nat.eqb run (p_trun p)
      then
        let s1 := set_track s e (mkTrack CRun (t_run k) 0 false None
                                   (t_notice k) false (t_taken k)
                                   (t_mark k)) in
        notices
          (if p_own p then s1
           else post_in (set_track s1 (p_req p)
                           (set_await false (s_track s1 (p_req p))))
                  (p_req p) (IAnswer (p_seq p) ASuccess (p_rrun p) run))
          e run
      else fails s
  | None => fails s
  end.

(* SHUTDOWN from e: e running, awaiting nothing, at its run (else the
   boot fails); then e stopped, a request pending on it answered
   INVALID_STATE to its requester, a notice to it dropped (4.7). *)
Definition on_shutdown (s : sys) (e run : nat) : sys :=
  let k := s_track s e in
  if cphase_eqb (t_ph k) CRun && negb (t_await k) && Nat.eqb run (t_run k)
  then
    let s1 := set_track s e (mkTrack CStop (t_run k) (t_seq k) false None
                               None false (t_taken k) (t_mark k)) in
    match t_pend k with
    | Some p =>
        post_in (set_track s1 (p_req p)
                   (set_await false (s_track s1 (p_req p))))
          (p_req p) (IAnswer (p_seq p) AState (p_rrun p) (p_trun p))
    | None => s1
    end
  else fails s.

(* A record taken from e's outbound ring at position pos. *)
Definition take_record (s : sys) (e pos : nat) (r : orec) : sys :=
  match r with
  | ORequest q => on_request s e pos q
  | OReport f run rq => on_report s e f run rq
  | ONoticed run y yr => on_noticed s e run y yr
  | ORestarted run _ => on_restarted s e run
  | OShutdown run => on_shutdown s e run
  end.

(* LTake e: the head of e's outbound ring, taken at its position, which
   moves on by one. *)
Definition step_take (s : sys) (e : nat) : option sys :=
  match s_out s e with
  | [] => None
  | r :: rest =>
      let k := s_track s e in
      Some (take_record
              (set_out (set_track s e (set_taken (S (t_taken k)) k)) e rest)
              e (t_taken k) r)
  end.

(* Hart 0 has taken each other VS domain's outbound ring up to t's mark
   for it (4.8). *)
Definition drained (s : sys) (t : nat) : bool :=
  forallb (fun x => Nat.eqb x t ||
                    (t_mark (s_track s t) x <=? t_taken (s_track s x)))
    (seq 0 (c_n (s_seal s))).

(* LPost t: a decided restart's RESTART, with the new run, once every
   stale request is answered. *)
Definition step_post (s : sys) (t : nat) : option sys :=
  let k := s_track s t in
  if t_post k && drained s t then
    match t_pend k with
    | Some p => Some (post_in (set_track s t (set_post false k)) t
                        (IOrder FRestart (p_req p) (t_run k)))
    | None => Some (fails s)
    end
  else None.

(* ------------------------------------------------------------------ *)
(* A VS-domain hart's steps (4.2, 4.4, 4.7)                            *)
(* ------------------------------------------------------------------ *)

(* LInstall d: the boot's install of the sealed G-stage root, with its
   readback. *)
Definition step_install (s : sys) (d : nat) : option sys :=
  let h := s_hart s d in
  match h_ph h with
  | PBoot =>
      Some (set_hart s d (set_inst (Some (c_root (s_pub s d) d))
                            (set_ph PFirst h)))
  | _ => None
  end.

(* LEnter d: an entry, from the saved frame, enabled only where the hart
   is installed with its sealed G-stage root. *)
Definition step_enter (s : sys) (d : nat) : option sys :=
  let h := s_hart s d in
  match h_ph h with
  | PFirst | PHS =>
      if installedb (s_pub s d) d h
      then Some (set_hart s d (set_lrun (h_run h)
                                 (set_ev EvEntered (set_ph PVS h))))
      else None
  | _ => None
  end.

(* LExit d: an exit of the guest, or the hart's tick. *)
Definition step_exit (s : sys) (d : nat) : option sys :=
  let h := s_hart s d in
  match h_ph h with
  | PVS => Some (set_hart s d (set_ph PHS h))
  | _ => None
  end.

(* LReport d: RESTARTED, with the new run and the dropped bits (4.2,
   step 18). *)
Definition step_report (s : sys) (d : nat) : option sys :=
  let h := s_hart s d in
  match h_ph h with
  | PDone dr =>
      Some (post_out (set_hart s d (set_ph PFirst h)) d
              (ORestarted (h_run h) dr))
  | _ => None
  end.

(* The phases in which a hart takes records. *)
Definition serves (p : phase) : bool :=
  match p with PHS | PWait _ | PPaused | PTerm => true | _ => false end.

(* The receiver's check of a NOTIFY against its own copy of the bindings
   (4.7, step 4): a notice carries exactly the restart bit of a binding
   from its sender; any other NOTIFY, bits within the binding's mask and
   no restart bit. *)
Definition notify_ok (c : config) (d y : nat) (b : bits) (tag : bool)
  : bool :=
  if tag then
    match c_rbit c y d, b with
    | Some rb, [x] => Nat.eqb x rb
    | _, _ => false
    end
  else
    negb (is_nil (c_mask c y d)) && subsetb b (c_mask c y d) &&
    match c_rbit c y d with Some rb => negb (memb rb b) | None => true end.

(* LServe d: the head of d's inbound ring, by the record and the hart's
   phase. Each record names the hart's run (RESTART, one more); RESTART
   needs the attribute and no record after it (4.2, step 1); every other
   pair fails the boot, as a pause or a terminate that crosses its maker's
   own request does (4.4). *)
Definition serve_one (s : sys) (d : nat) (r : irec) (rest : list irec)
  : sys :=
  let h := s_hart s d in
  let pub := s_pub s d in
  let s1 := set_in s d rest in
  match r with
  | IOrder FPause rq run =>
      match h_ph h with
      | PHS =>
          if Nat.eqb run (h_run h)
          then post_out (set_hart s1 d (set_pframe (h_frame h)
                                          (set_ev EvPause (set_ph PPaused h))))
                 d (OReport FPause run rq)
          else fails s
      | _ => fails s
      end
  | IOrder FTerm rq run =>
      match h_ph h with
      | PHS | PPaused =>
          if Nat.eqb run (h_run h)
          then post_out (set_hart s1 d (set_ev EvTerm (set_ph PTerm h))) d
                 (OReport FTerm run rq)
          else fails s
      | _ => fails s
      end
  | IOrder FResume rq run =>
      match h_ph h with
      | PPaused =>
          if Nat.eqb run (h_run h)
          then post_out
                 (set_hart s1 d
                    (set_db (h_db h || (h_armed h && negb (is_nil (h_word h))))
                       (set_ev EvResume (set_ph PHS h))))
                 d (OReport FResume run rq)
          else fails s
      | _ => fails s
      end
  | IOrder FRestart _ run =>
      match h_ph h with
      | PWait true | PPaused | PTerm =>
          if Nat.eqb run (S (h_run h)) && c_restartable pub d && is_nil rest
          then set_hart s1 d (restarted pub d run h)
          else fails s
      | _ => fails s
      end
  | IOrder FNotify _ _ => fails s
  | INotify y yr b run tag =>
      if Nat.eqb run (h_run h) && notify_ok pub d y b tag then
        match h_ph h with
        | PHS | PWait _ =>
            post_out (set_hart s1 d (set_db (h_db h || h_armed h)
                                       (set_word (h_word h ++ b) h))) d
              (if tag then ONoticed run y yr else OReport FNotify run y)
        | PPaused =>
            post_out (set_hart s1 d (set_word (h_word h ++ b) h)) d
              (if tag then ONoticed run y yr else OReport FNotify run y)
        | _ => fails s
        end
      else fails s
  | IAnswer seq _ run _ =>
      match h_ph h with
      | PWait _ =>
          if Nat.eqb run (h_run h) && Nat.eqb seq (h_seq h)
          then set_hart s1 d (set_ph PHS h)
          else fails s
      | _ => fails s
      end
  end.

Definition step_serve (s : sys) (d : nat) : option sys :=
  match s_in s d with
  | r :: rest =>
      if serves (h_ph (s_hart s d)) then Some (serve_one s d r rest)
      else None
  | [] => None
  end.

(* LGuest d g: a guest's step, while its VS domain runs. A call posts its
   request with the next sequence and waits; an own reboot is a restart's
   request where the VS domain's own copy says restartable, and fails the
   boot otherwise (row 7). *)
Definition guest_one (s : sys) (d : nat) (g : glabel) : sys :=
  let h := s_hart s d in
  match g with
  | GRun w p f v db => set_hart s d (set_guest w p f v db h)
  | GCall f t b =>
      post_out (set_hart s d (set_seq (S (h_seq h)) (set_ph (PWait false) h)))
        d (ORequest (mkReq (h_run h) (S (h_seq h)) f t b false
                       (t_run (s_track s t))))
  | GTake => set_hart s d (set_armed true (set_word [] h))
  | GReboot =>
      if c_restartable (s_pub s d) d
      then post_out (set_hart s d (set_seq (S (h_seq h))
                                     (set_ph (PWait true) h))) d
             (ORequest (mkReq (h_run h) (S (h_seq h)) FRestart d [] true
                          (t_run (s_track s d))))
      else fails s
  | GShutdown =>
      post_out (set_hart s d (set_ev EvShut (set_ph PStop h))) d
        (OShutdown (h_run h))
  | GFailure => fails s
  end.

Definition step_guest (s : sys) (d : nat) (g : glabel) : option sys :=
  match h_ph (s_hart s d) with
  | PVS => Some (guest_one s d g)
  | _ => None
  end.

(* ------------------------------------------------------------------ *)
(* Runs                                                                *)
(* ------------------------------------------------------------------ *)

(* One step: None where the label is not enabled. A failed boot takes no
   step, and a label names a VS domain of the configuration. *)
Definition step (s : sys) (l : label) : option sys :=
  if s_failed s then None else
  match l with
  | LGuest d g => if d <? c_n (s_seal s) then step_guest s d g else None
  | LInstall d => if d <? c_n (s_seal s) then step_install s d else None
  | LEnter d => if d <? c_n (s_seal s) then step_enter s d else None
  | LExit d => if d <? c_n (s_seal s) then step_exit s d else None
  | LServe d => if d <? c_n (s_seal s) then step_serve s d else None
  | LReport d => if d <? c_n (s_seal s) then step_report s d else None
  | LTake e => if e <? c_n (s_seal s) then step_take s e else None
  | LPost t => if t <? c_n (s_seal s) then step_post s t else None
  | LFail => Some (fails s)
  end.

Fixpoint exec (s : sys) (ls : list label) : option sys :=
  match ls with
  | [] => Some s
  | l :: rest =>
      match step s l with
      | Some s1 => exec s1 rest
      | None => None
      end
  end.

(* The states that some run reaches from the configuration's start. *)
Inductive reach (c : config) : sys -> Prop :=
| reach_init : reach c (init c)
| reach_step : forall s l s', reach c s -> step s l = Some s' -> reach c s'.

(* The runs of the harts' own labels alone. *)
Inductive hrun : sys -> sys -> Prop :=
| hrun_nil : forall s, hrun s s
| hrun_cons : forall s l s1 s2, hart_label l = true -> step s l = Some s1 ->
    hrun s1 s2 -> hrun s s2.

(* A run of labels from the start reaches a state where the boot has not
   failed and P holds. *)
Definition run_reaches (c : config) (ls : list label) (P : sys -> Prop)
  : Prop :=
  match exec (init c) ls with
  | Some s => s_failed s = false /\ P s
  | None => False
  end.
