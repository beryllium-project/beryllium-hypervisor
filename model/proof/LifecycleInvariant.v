(* SPDX-License-Identifier: GPL-3.0-only *)
(*
 * Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
 *)

(*
 * Purpose: the lifecycle model's invariant (planning/mvp-m18-design.md,
 * 4.12, with 4.2, 4.4, 4.7, and 4.8). inv c s holds at the start, and
 * after each step of a well-formed configuration that leaves the boot
 * live, so at every live state that a run reaches (inv_reach). It ties
 * each VS-domain hart's own fields together (its phase and its last
 * event; the saved frame; the start state from a restart, or the boot,
 * to the next entry; the G-stage root installed; the word's bits); for
 * each VS domain, hart 0's track of it (a pending request, authorized; a
 * notice; a decided restart), its two rings, and its hart's phase, run,
 * and sequence as the protocol sees them (proto_ok); the requests pending
 * and awaited across the VS domains (links); and the marks that make a
 * request stale (rings).
 * Bound: a statement about the lifecycle model's definitions alone; the
 * premises are LifecycleModel's, and wf is a hypothesis of each lemma
 * that needs it. A state where the boot has failed is not live: the
 * invariant says nothing of it.
 * Imports: the standard library alone, and the lifecycle modules.
 *)

From Stdlib Require Import Bool List PeanoNat Lia.
Require Import LifecycleModel LifecycleFacts.
Import ListNotations.

(* ------------------------------------------------------------------ *)
(* The classes of the records                                          *)
(* ------------------------------------------------------------------ *)

(* An inbound record is an order or a NOTIFY of a pending request, a
   RESTART, a restart's notice, or an answer. *)
Definition is_ord (r : irec) : bool :=
  match r with
  | IOrder FRestart _ _ => false
  | IOrder _ _ _ => true
  | INotify _ _ _ _ tag => negb tag
  | IAnswer _ _ _ _ => false
  end.

Definition is_rst (r : irec) : bool :=
  match r with IOrder FRestart _ _ => true | _ => false end.

Definition is_ntc (r : irec) : bool :=
  match r with INotify _ _ _ _ tag => tag | _ => false end.

Definition is_ans (r : irec) : bool :=
  match r with IAnswer _ _ _ _ => true | _ => false end.

(* An outbound record is a request, a report, a notice's receipt,
   RESTARTED, or SHUTDOWN. *)
Definition is_req (r : orec) : bool :=
  match r with ORequest _ => true | _ => false end.

Definition is_rep (r : orec) : bool :=
  match r with OReport _ _ _ => true | _ => false end.

Definition is_rcp (r : orec) : bool :=
  match r with ONoticed _ _ _ => true | _ => false end.

Definition is_rsd (r : orec) : bool :=
  match r with ORestarted _ _ => true | _ => false end.

Definition is_shd (r : orec) : bool :=
  match r with OShutdown _ => true | _ => false end.

(* The order that a pending request sends its target, and the report
   that the target's hart answers it with. *)
Definition order_of (p : pend) : irec :=
  if func_eqb (p_fn p) FNotify
  then INotify (p_req p) (p_rrun p) (p_bits p) (p_trun p) false
  else IOrder (p_fn p) (p_req p) (p_trun p).

Definition report_of (p : pend) : orec :=
  OReport (p_fn p) (p_trun p) (p_req p).

(* ------------------------------------------------------------------ *)
(* One hart's own fields                                               *)
(* ------------------------------------------------------------------ *)

(* The phases and the last events that go together. *)
Definition ev_ok (p : phase) (v : event) : bool :=
  match p, v with
  | PBoot, EvBoot | PFirst, EvBoot | PFirst, EvRestart | PVS, EvEntered
  | PHS, EvEntered | PHS, EvResume | PWait _, EvEntered | PPaused, EvPause
  | PTerm, EvTerm | PStop, EvShut | PDone _, EvRestart => true
  | _, _ => false
  end.

(* The model's classes at 4.2's start state, but for the G-stage root. *)
Definition start_classes (c : config) (d : nat) (h : hart) : Prop :=
  h_win h = c_copy c d /\ h_page h = 0 /\ h_frame h = c_frame0 c d /\
  h_csr h = 0 /\ h_word h = [] /\ h_armed h = false /\ h_db h = false /\
  h_seq h = 0.

(* The G-stage root installed in a phase: none before the boot's
   install. *)
Definition inst_of (c : config) (d : nat) (p : phase) : option nat :=
  match p with PBoot => None | _ => Some (c_root c d) end.

(* Every bit that a binding to d names, restart bits included. *)
Definition bits_to (c : config) (d : nat) : bits :=
  flat_map (fun y => bound_bits c y d) (seq 0 (c_n c)).

(* The saved frame from a pause to the next entry; the start state, and
   a run one past the last entry's, from a restart (or the boot) to the
   next entry; otherwise the last entry's run. *)
Definition local_ok (c : config) (d : nat) (h : hart) : Prop :=
  ev_ok (h_ph h) (h_ev h) = true /\
  (h_ev h = EvPause \/ h_ev h = EvResume -> h_frame h = h_pframe h) /\
  (h_ev h = EvBoot \/ h_ev h = EvRestart ->
     start_classes c d h /\ h_run h = S (h_lrun h)) /\
  (h_ev h <> EvBoot -> h_ev h <> EvRestart -> h_lrun h = h_run h) /\
  h_inst h = inst_of c d (h_ph h) /\
  incl (h_word h) (bits_to c d).

(* ------------------------------------------------------------------ *)
(* The protocol's view of one VS domain                                *)
(* ------------------------------------------------------------------ *)

(* The phases that the protocol tells apart: before the boot's install,
   installed, in the VS domain, and in HS mode are one to it. *)
Definition pclass (p : phase) : phase :=
  match p with PBoot | PFirst | PVS | PHS => PHS | _ => p end.

(* The phases in which a restart's target waits for RESTART: its own
   request's wait, or paused or terminated. *)
Definition waits_restart (own : bool) (ph : phase) : Prop :=
  if own then ph = PWait true else ph = PPaused \/ ph = PTerm.

(* A decided restart, with the target's phase, run, track, and rings:
   RESTART to be posted; RESTART queued; the hart at the restart's
   completion point; RESTARTED queued, with the new run's records after
   it. *)
Definition rst_flow (ph : phase) (run : nat) (k : track) (o : list orec)
  (i : list irec) (p : pend) : Prop :=
  (t_post k = true /\ i = [] /\ o = [] /\ waits_restart (p_own p) ph /\
   t_run k = S run) \/
  (t_post k = false /\ i = [IOrder FRestart (p_req p) (t_run k)] /\
   o = [] /\ waits_restart (p_own p) ph /\ t_run k = S run) \/
  (t_post k = false /\ i = [] /\ o = [] /\ (exists dr, ph = PDone dr) /\
   run = t_run k) \/
  (t_post k = false /\ i = [] /\ run = t_run k /\
   match ph with PDone _ => False | _ => True end /\
   exists dr rest, o = ORestarted run dr :: rest /\ filter is_rsd rest = []).

(* A request pending on x: authorized, bound to x's run (for a restart,
   the decided new run), and, for x's own restart, its own. *)
Definition pend_ok (c : config) (x : nat) (ph : phase) (run : nat)
  (k : track) (o : list orec) (i : list irec) (p : pend) : Prop :=
  x < c_n c /\ p_req p < c_n c /\ p_trun p = t_run k /\
  (p_fn p = FRestart <-> t_ph k = CRestarting) /\
  (p_fn p = FRestart -> rst_flow ph run k o i p) /\
  (p_own p = true ->
     p_req p = x /\ p_fn p = FRestart /\ c_restartable c x = true) /\
  (p_own p = false ->
     p_req p <> x /\ authorized c (p_req p) x (p_fn p) (p_bits p) = true).

(* A requester awaiting its answer at hart 0 runs, at its sequence, and
   waits for that answer, with nothing of its own on its way. *)
Definition waiter_ok (ph : phase) (seq : nat) (k : track) (o : list orec)
  (i : list irec) : Prop :=
  match ph with
  | PWait false =>
      t_ph k = CRun /\ t_seq k = seq /\ filter is_req o = [] /\
      filter is_ans i = []
  | _ => False
  end.

(* Hart 0's stopped, terminated, and paused VS domains, by their harts:
   shut down, with nothing in flight and nothing queued from them;
   terminated with nothing pending; paused, or a report on its way. *)
Definition stop_ok (ph : phase) (k : track) (o : list orec) : Prop :=
  match ph with
  | PStop =>
      t_pend k = None /\ t_notice k = None /\ t_await k = false /\ o = []
  | _ => False
  end.

Definition term_ok (ph : phase) (k : track) : Prop :=
  match ph with PTerm => t_pend k = None | _ => False end.

Definition paused_ok (ph : phase) (o : list orec) : Prop :=
  match ph with PPaused => True | _ => filter is_rep o <> [] end.

(* The phase that a queued report has put its hart in. *)
Definition report_ok (ph : phase) (k : track) (f : func) : Prop :=
  match f with
  | FPause => ph = PPaused
  | FTerm => ph = PTerm
  | FNotify => t_ph k = CPaused -> ph = PPaused
  | _ => True
  end.

(* A pending request's order is queued to its target, or its report is
   queued from it; with none pending, no report, and no order but a
   stopped hart's leftover. *)
Definition ord_flow (k : track) (o : list orec) (i : list irec) : Prop :=
  match t_pend k with
  | Some p =>
      if func_eqb (p_fn p) FRestart
      then filter is_ord i = [] /\ filter is_rep o = []
      else (filter is_ord i = [order_of p] /\ filter is_rep o = []) \/
           (filter is_ord i = [] /\ filter is_rep o = [report_of p])
  | None =>
      filter is_rep o = [] /\ (t_ph k = CStop \/ filter is_ord i = [])
  end.

(* A notice in flight is queued with its restart bit, or its receipt;
   with none, no receipt, and no notice but a stopped hart's
   leftover. *)
Definition ntc_flow (c : config) (x : nat) (k : track) (o : list orec)
  (i : list irec) : Prop :=
  match t_notice k with
  | Some (y, yr) =>
      exists rb, c_rbit c y x = Some rb /\
      ((filter is_ntc i = [INotify y yr [rb] (t_run k) true] /\
        filter is_rcp o = []) \/
       (filter is_ntc i = [] /\ filter is_rcp o = [ONoticed (t_run k) y yr]))
  | None => filter is_rcp o = [] /\ (t_ph k = CStop \/ filter is_ntc i = [])
  end.

(* A queued request is its waiting hart's one request, of its run and
   sequence; a hart that does not wait has none queued. *)
Definition req_flow (x : nat) (ph : phase) (run seq : nat) (k : track)
  (o : list orec) (i : list irec) : Prop :=
  match ph with
  | PWait w =>
      filter is_req o = [] \/
      exists q, filter is_req o = [ORequest q] /\ q_own q = w /\
        q_run q = run /\ q_seq q = seq /\ filter is_ans i = [] /\
        (w = true -> q_fn q = FRestart /\ q_tgt q = x /\ q_trun q = t_run k)
  | _ => filter is_req o = []
  end.

(* A queued answer answers its waiting hart's one request. *)
Definition ans_flow (ph : phase) (run seq : nat) (k : track)
  (o : list orec) (i : list irec) : Prop :=
  match ph with
  | PWait _ =>
      filter is_ans i = [] \/
      exists a trun, filter is_ans i = [IAnswer seq a run trun] /\
        t_await k = false /\ filter is_req o = []
  | _ => filter is_ans i = []
  end.

(* SHUTDOWN, if queued, is its ring's last record, of a stopped hart. *)
Definition shut_ok (ph : phase) (o : list orec) : Prop :=
  match ph with
  | PStop =>
      filter is_shd o = [] \/
      exists pre n, o = pre ++ [OShutdown n] /\ filter is_shd pre = []
  | _ => filter is_shd o = []
  end.

(* What a waiting hart waits for is on its way: its request queued; its
   request pending at hart 0; its own restart decided, RESTART to be
   posted or queued; its answer queued. A stopped hart is stopped at
   hart 0, or its SHUTDOWN is queued; a hart at a restart's completion
   point is restarting at hart 0. *)
Definition wait_ok (ph : phase) (k : track) (o : list orec) (i : list irec)
  : Prop :=
  match ph with
  | PWait w =>
      (exists q, filter is_req o = [ORequest q] /\ q_own q = w) \/
      (w = false /\ t_await k = true /\ t_ph k <> CRestarting) \/
      (w = true /\ t_ph k = CRestarting /\
       (t_post k = true \/ filter is_rst i <> [])) \/
      filter is_ans i <> []
  | PStop => t_ph k = CStop \/ filter is_shd o <> []
  | PDone _ => t_ph k = CRestarting
  | _ => True
  end.

(* The run that each record names (4.4, 4.8), and each answer's
   sequence. *)
Definition in_run_ok (run seq : nat) (r : irec) : Prop :=
  match r with
  | IOrder FRestart _ n => n = S run
  | IOrder _ _ n | INotify _ _ _ n _ => n = run
  | IAnswer sq _ n _ => n = run /\ sq = seq
  end.

(* A NOTIFY's bits are within its binding; a notice carries the
   binding's restart bit alone (4.7). *)
Definition in_rec_ok (c : config) (x : nat) (r : irec) : Prop :=
  match r with
  | INotify y _ b _ true => exists rb, c_rbit c y x = Some rb /\ b = [rb]
  | INotify y _ b _ false => c_mask c y x <> [] /\ incl b (c_mask c y x)
  | _ => True
  end.

Definition out_run_ok (run : nat) (r : orec) : Prop :=
  match r with
  | ORequest q => q_run q = run
  | OReport _ n _ | ONoticed n _ _ | ORestarted n _ | OShutdown n => n = run
  end.

(* VS domain x, by the protocol's view of its hart (phase, run, and
   sequence), hart 0's track of it, and its two rings. *)
Record proto_ok (c : config) (x : nat) (ph : phase) (run seq : nat)
  (k : track) (o : list orec) (i : list irec) : Prop := mkProto {
  pr_pend : forall p, t_pend k = Some p -> pend_ok c x ph run k o i p;
  pr_restarting : t_ph k = CRestarting -> t_pend k <> None;
  pr_notice : forall y yr, t_notice k = Some (y, yr) ->
    t_pend k = None /\ x < c_n c /\ (t_ph k = CRun \/ t_ph k = CPaused);
  pr_post : t_post k = true -> t_ph k = CRestarting;
  pr_waiter : t_await k = true -> t_ph k <> CRestarting ->
    waiter_ok ph seq k o i;
  pr_stop : t_ph k = CStop -> stop_ok ph k o;
  pr_term : t_ph k = CTerm -> term_ok ph k;
  pr_paused : t_ph k = CPaused -> paused_ok ph o;
  pr_report : forall f n rq, filter is_rep o = [OReport f n rq] ->
    report_ok ph k f;
  pr_norst : t_ph k <> CRestarting ->
    filter is_rst i = [] /\ filter is_rsd o = [];
  pr_ord : ord_flow k o i;
  pr_ntc : ntc_flow c x k o i;
  pr_req : req_flow x ph run seq k o i;
  pr_ans : ans_flow ph run seq k o i;
  pr_shut : shut_ok ph o;
  pr_wait : wait_ok ph k o i;
  pr_run : t_ph k <> CRestarting -> t_run k = run;
  pr_in : forall r, In r i -> in_run_ok run seq r /\ in_rec_ok c x r;
  pr_out : forall r, In r o -> out_run_ok run r }.

(* Each VS domain that awaits an answer has one request pending at
   hart 0, on another VS domain or, for its own restart, on itself; the
   requester of a request pending on another VS domain runs, at the
   request's run and sequence; no two VS domains hold each other's
   requests. *)
Record links (k : nat -> track) : Prop := mkLinks {
  ln_await : forall r, t_await (k r) = true ->
    exists t p, t_pend (k t) = Some p /\ p_req p = r;
  ln_uniq : forall t1 t2 p1 p2, t_pend (k t1) = Some p1 ->
    t_pend (k t2) = Some p2 -> p_req p1 = p_req p2 -> t1 = t2;
  ln_mutual : forall t p p', t_pend (k t) = Some p -> p_own p = false ->
    t_pend (k (p_req p)) = Some p' -> p_req p' <> t;
  ln_reqr : forall t p, t_pend (k t) = Some p ->
    t_await (k (p_req p)) = true /\
    (p_own p = false -> t_ph (k (p_req p)) = CRun /\
       p_rrun p = t_run (k (p_req p)) /\ p_seq p = t_seq (k (p_req p))) }.

(* A request at position i of e's outbound ring that names another VS
   domain is below that VS domain's mark for e's ring exactly when it
   was published before its target's latest restart was decided (4.8);
   the marks are within the rings; the rings beyond the configuration
   are empty. *)
Definition stale_ok (ke kt : track) (e i : nat) (q : req) : Prop :=
  q_trun q <= t_run kt /\
  (t_taken ke + i < t_mark kt e <-> q_trun q < t_run kt).

Record rings (n : nat) (k : nat -> track) (o : nat -> list orec) : Prop :=
  mkRings {
  rg_mark : forall t e, t_mark (k t) e <= t_taken (k e) + length (o e);
  rg_stale : forall e i q, nth_error (o e) i = Some (ORequest q) ->
    q_own q = false -> q_tgt q <> e -> stale_ok (k e) (k (q_tgt q)) e i q;
  rg_range : forall d, n <= d -> o d = [] }.

(* ------------------------------------------------------------------ *)
(* The invariant                                                       *)
(* ------------------------------------------------------------------ *)

(* The sealed records; each hart's own fields; each VS domain by the
   protocol's view; the requests pending and awaited; the marks. *)
Record inv (c : config) (s : sys) : Prop := mkInv {
  inv_seal : s_seal s = c;
  inv_pub : forall d, s_pub s d = c;
  inv_local : forall d, local_ok c d (s_hart s d);
  inv_proto : forall x, proto_ok c x (pclass (h_ph (s_hart s x)))
    (h_run (s_hart s x)) (h_seq (s_hart s x)) (s_track s x) (s_out s x)
    (s_in s x);
  inv_links : links (s_track s);
  inv_rings : rings (c_n c) (s_track s) (s_out s) }.

(* ------------------------------------------------------------------ *)
(* Phases and records named in the lemmas                              *)
(* ------------------------------------------------------------------ *)

(* Every phase but the restart's completion point. *)
Definition not_done (ph : phase) : Prop :=
  match ph with PDone _ => False | _ => True end.

(* The phases in which a hart takes a NOTIFY. *)
Definition serving (ph : phase) : Prop :=
  match ph with PHS | PWait _ | PPaused => True | _ => False end.

(* The phase at hart 0 that a report of f leaves its VS domain in. *)
Definition reported_ph (f : func) (p : cphase) : cphase :=
  match f with FPause => CPaused | FTerm => CTerm | FResume => CRun
  | _ => p end.

(* ------------------------------------------------------------------ *)
(* The start                                                           *)
(* ------------------------------------------------------------------ *)

(* The start, of any configuration. *)
Lemma inv_init : forall c, inv c (init c).
Proof.
  intros c. constructor; cbn; intros; try discriminate; auto.
  - unfold local_ok, start_classes; cbn.
    repeat split; try (intros [H|H]; discriminate); try tauto.
    intros b [].
  - constructor; cbn; intros; try discriminate; try contradiction; auto.
  - constructor; cbn; intros; try discriminate; auto.
  - constructor; cbn; intros; auto. destruct i; discriminate.
Qed.

(* ------------------------------------------------------------------ *)
(* The invariant under a VS-domain hart's step                         *)
(* ------------------------------------------------------------------ *)

(* A step of one VS-domain hart d: its hart and its rings change, hart
   0's tracks do not, and its outbound ring grows at its end. *)
Lemma inv_hstep : forall c s s' d, inv c s -> d < c_n c ->
  s_seal s' = c -> (forall x, s_pub s' x = c) -> s_track s' = s_track s ->
  (forall x, x <> d -> s_hart s' x = s_hart s x /\
     s_out s' x = s_out s x /\ s_in s' x = s_in s x) ->
  local_ok c d (s_hart s' d) ->
  proto_ok c d (pclass (h_ph (s_hart s' d))) (h_run (s_hart s' d))
    (h_seq (s_hart s' d)) (s_track s d) (s_out s' d) (s_in s' d) ->
  (exists l, s_out s' d = s_out s d ++ l /\
     forall q, In (ORequest q) l -> q_own q = false -> q_tgt q <> d ->
       q_trun q = t_run (s_track s (q_tgt q))) ->
  inv c s'.
Proof.
  intros c s s' d H Hd Hs Hp Ht Ho Hl Hpr [l [Hout Hq]].
  destruct H as [_ _ Sl Sp Sn [Sk Ss Sg]].
  constructor; auto; rewrite ?Ht; auto.
  - intros d0. destruct (Nat.eq_dec d0 d) as [->|E]; [exact Hl|].
    rewrite (proj1 (Ho d0 E)). apply Sl.
  - intros x. destruct (Nat.eq_dec x d) as [->|E]; [exact Hpr|].
    destruct (Ho x E) as [H1 [H2 H3]]. rewrite H1, H2, H3. apply Sp.
  - constructor; intros.
    + destruct (Nat.eq_dec e d) as [->|E].
      * rewrite Hout, length_app. specialize (Sk t d). lia.
      * rewrite (proj1 (proj2 (Ho e E))). apply Sk.
    + destruct (Nat.eq_dec e d) as [->|E].
      * rewrite Hout in H.
        destruct (Nat.lt_ge_cases i (length (s_out s d))) as [L|L].
        -- rewrite nth_error_app1 in H by exact L. apply Ss; auto.
        -- rewrite nth_error_app2 in H by exact L.
           apply nth_error_In in H. specialize (Hq q H H0 H1).
           specialize (Sk (q_tgt q) d). unfold stale_ok. lia.
      * rewrite (proj1 (proj2 (Ho e E))) in H. apply Ss; auto.
    + destruct (Nat.eq_dec d0 d) as [->|E]; [lia|].
      rewrite (proj1 (proj2 (Ho d0 E))). auto.
Qed.

(* A step of d's hart that changes neither the protocol's view of it
   nor a ring. *)
Lemma inv_neutral : forall c s d h, inv c s -> d < c_n c -> local_ok c d h ->
  pclass (h_ph h) = pclass (h_ph (s_hart s d)) ->
  h_run h = h_run (s_hart s d) -> h_seq h = h_seq (s_hart s d) ->
  inv c (set_hart s d h).
Proof.
  intros c s d h H Hd Hl E1 E2 E3. apply (inv_hstep c s _ d H Hd); cbn;
    try reflexivity; try apply H.
  - intros x E. rewrite upd_ne by exact E. auto.
  - rewrite upd_eq. exact Hl.
  - rewrite upd_eq, E1, E2, E3. apply H.
  - exists []. rewrite app_nil_r. split; [reflexivity | intros q []].
Qed.

(* One hart's own fields, unfolded and decided. *)
Ltac local_tac :=
  unfold local_ok, start_classes in *; cbn in *;
  repeat match goal with
  | V : h_ev _ = _ |- _ => rewrite V in *; clear V
  | V : h_ph _ = _ |- _ => rewrite V in *; clear V
  end; cbn in *;
  intuition (try discriminate; try congruence).

(* One hart's own fields after its boot's install, an entry, and an
   exit. *)
Lemma local_install : forall c d h, local_ok c d h -> h_ph h = PBoot ->
  local_ok c d (set_inst (Some (c_root c d)) (set_ph PFirst h)).
Proof.
  intros c d h L P. destruct L as [L1 L]. rewrite P in L1.
  destruct (h_ev h) eqn:V; try discriminate L1. local_tac.
Qed.

Lemma local_enter : forall c d h, local_ok c d h ->
  (h_ph h = PFirst \/ h_ph h = PHS) ->
  local_ok c d (set_lrun (h_run h) (set_ev EvEntered (set_ph PVS h))).
Proof.
  intros c d h L [P|P]; local_tac.
Qed.

Lemma local_exit : forall c d h, local_ok c d h -> h_ph h = PVS ->
  local_ok c d (set_ph PHS h).
Proof.
  intros c d h L P. destruct L as [L1 L]. rewrite P in L1.
  destruct (h_ev h) eqn:V; try discriminate L1. local_tac.
Qed.

(* The protocol's clauses unfolded; the filters of the rings
   normalized. *)
Ltac unfold_pr :=
  unfold waiter_ok, stop_ok, term_ok, paused_ok, ord_flow, ntc_flow,
    req_flow, ans_flow, shut_ok, wait_ok in *.

Ltac fnorm :=
  rewrite ?filter_app in *;
  cbn [filter is_req is_rep is_rcp is_rsd is_shd is_ord is_rst is_ntc is_ans
       negb app] in *;
  rewrite ?app_nil_r in *.

(* A pending request's clauses, with a restart's flow rebuilt. *)
Lemma pend_rst : forall c x ph run k o i ph' run' o' i' p,
  pend_ok c x ph run k o i p ->
  (p_fn p = FRestart -> rst_flow ph run k o i p ->
     rst_flow ph' run' k o' i' p) ->
  pend_ok c x ph' run' k o' i' p.
Proof.
  unfold pend_ok. intuition.
Qed.

(* A report queued from a hart that is neither paused nor terminated
   holds for any phase of that hart. *)
Lemma report_keep : forall ph ph' k f, report_ok ph k f ->
  ph <> PPaused -> ph <> PTerm -> report_ok ph' k f.
Proof.
  intros ph ph' k [] R P T; cbn in *; try tauto; congruence.
Qed.

(* A record of a list with an empty filter is not of its class. *)
Lemma filter_nil_In : forall (A : Type) (f : A -> bool) l r,
  filter f l = [] -> In r l -> f r = false.
Proof.
  intros A f l r H I. destruct (f r) eqn:F; [|reflexivity].
  assert (In r (filter f l)) by (apply filter_In; auto).
  rewrite H in H0. contradiction.
Qed.

(* The phases in which a restart's target waits for RESTART. *)
Lemma waits_ph : forall own ph, waits_restart own ph ->
  ph = PWait true \/ ph = PPaused \/ ph = PTerm.
Proof.
  intros [] ph W; cbn in W; tauto.
Qed.

(* After RESTARTED, the hart in its new run: its outbound ring grows. *)
Lemma rst_grow : forall ph run k o i p ph' r, rst_flow ph run k o i p ->
  pclass ph = PHS -> is_rsd r = false -> not_done ph' ->
  rst_flow ph' run k (o ++ [r]) i p.
Proof.
  intros ph run k o i p ph' r R C D N. unfold not_done in N.
  destruct R as [R|[R|[R|R]]];
    [exfalso; destruct (waits_ph (p_own p) ph) as [E|[E|E]];
     [apply R|subst ph; discriminate C..]..
    |destruct R as [_ [_ [_ [[dr E] _]]]]; subst ph; discriminate C|].
  destruct R as [R1 [R2 [R3 [_ [dr [rest [R4 R5]]]]]]]. subst o.
  right; right; right. repeat split; auto.
  exists dr, (rest ++ [r]). split; [reflexivity|]. fnorm. rewrite D.
  rewrite app_nil_r. exact R5.
Qed.

(* A pending request's clauses after its target's outbound ring
   grows. *)
Lemma pend_grow : forall c x run k o i p ph' r,
  pend_ok c x PHS run k o i p -> is_rsd r = false -> not_done ph' ->
  pend_ok c x ph' run k (o ++ [r]) i p.
Proof.
  intros. apply (pend_rst _ _ _ _ _ _ _ _ _ _ _ _ H). intros _ R.
  apply (rst_grow PHS); auto.
Qed.

(* A VS domain restarting at hart 0: its restart pending, with its
   flow. *)
Lemma rst_of : forall c x ph run seq k o i, proto_ok c x ph run seq k o i ->
  t_ph k = CRestarting ->
  exists p, t_pend k = Some p /\ p_fn p = FRestart /\ rst_flow ph run k o i p.
Proof.
  intros c x ph run seq k o i P R.
  destruct (t_pend k) as [p|] eqn:E;
    [|exfalso; exact (pr_restarting _ _ _ _ _ _ _ _ P R E)].
  destruct (pr_pend _ _ _ _ _ _ _ _ P p E) as [_ [_ [_ [Q4 [Q5 _]]]]].
  exists p. split; [reflexivity|]. split; [apply Q4; exact R|].
  apply Q5. apply Q4. exact R.
Qed.

(* The protocol's clauses, each named. *)
Ltac destr_pr P :=
  destruct P as [Ppend Prst Pntc Ppost Pwtr Pstop Pterm Ppsd Prep Pnorst
                 Pord Pnf Preq Pans Pshut Pwait Prun Pin Pout].

(* A guest's call: its request queued, its hart waiting. *)
Lemma proto_call : forall c d run seq k o i q,
  proto_ok c d PHS run seq k o i -> q_run q = run -> q_seq q = S seq ->
  (q_own q = true ->
     q_fn q = FRestart /\ q_tgt q = d /\ q_trun q = t_run k) ->
  proto_ok c d (PWait (q_own q)) run (S seq) k (o ++ [ORequest q]) i.
Proof.
  intros c d run seq k o i q P Hr Hs Hw. destr_pr P.
  constructor; unfold_pr; fnorm; try assumption.
  - intros p E. apply pend_grow; [apply Ppend; exact E|reflexivity|exact I].
  - intros A R. exfalso. exact (Pwtr A R).
  - intros f n rq E. apply (report_keep PHS); [exact (Prep f n rq E)|..];
      discriminate.
  - right. exists q. rewrite Preq.
    repeat split; auto; apply Hw; assumption.
  - left. exact Pans.
  - left. exists q. rewrite Preq. auto.
  - intros r I. destruct (Pin r I) as [R1 R2]. split; [|exact R2].
    destruct r as [[] ? ?|? ? ? ? ?|sq a n tr]; auto.
    pose proof (filter_nil_In _ _ _ _ Pans I) as F. discriminate F.
  - intros r I. apply in_app_iff in I. destruct I as [I|[<-|[]]].
    + apply Pout. exact I.
    + exact Hr.
Qed.

(* A guest's shutdown: SHUTDOWN queued, its hart stopped. *)
Lemma proto_shutdown : forall c d run seq k o i,
  proto_ok c d PHS run seq k o i ->
  proto_ok c d PStop run seq k (o ++ [OShutdown run]) i.
Proof.
  intros c d run seq k o i P. destr_pr P.
  constructor; unfold_pr; fnorm; try assumption.
  - intros p E. apply pend_grow; [apply Ppend; exact E|reflexivity|exact I].
  - intros S. exfalso. exact (Pstop S).
  - intros f n rq E. apply (report_keep PHS); [exact (Prep f n rq E)|..];
      discriminate.
  - right. exists o, run. auto.
  - right. rewrite Pshut. discriminate.
  - intros r I. apply in_app_iff in I. destruct I as [I|[<-|[]]].
    + apply Pout. exact I.
    + reflexivity.
Qed.

(* RESTARTED queued, the hart at its new run's first entry. *)
Lemma proto_restarted : forall c d run seq k o i dr,
  proto_ok c d (PDone dr) run seq k o i ->
  proto_ok c d PHS run seq k (o ++ [ORestarted run dr]) i.
Proof.
  intros c d run seq k o i dr P.
  assert (C : t_ph k = CRestarting) by exact (pr_wait _ _ _ _ _ _ _ _ P).
  destruct (rst_of _ _ _ _ _ _ _ _ P C) as [p [E [F R]]].
  destruct R as [R|[R|[R|R]]];
    [exfalso; destruct (waits_ph (p_own p) (PDone dr)) as [X|[X|X]];
     [apply R|discriminate X..]..
    |destruct R as [R1 [-> [-> [_ R5]]]]
    |destruct R as [_ [_ [_ [[] _]]]]].
  destr_pr P. cbn. constructor; unfold_pr; fnorm; try assumption; auto.
  - intros p0 E0. rewrite E in E0. injection E0 as <-.
    apply (pend_rst _ _ _ _ _ _ _ _ _ _ _ _ (Ppend p E)). intros _ _.
    right; right; right. repeat split; auto. exists dr, []. auto.
  - intros f n rq X. discriminate X.
  - intros N. contradiction.
  - intros r [<-|[]]. reflexivity.
Qed.

(* An order's fields are those of the request pending on its hart. *)
Lemma order_inv : forall p f rq n, order_of p = IOrder f rq n ->
  p_fn p = f /\ p_req p = rq /\ p_trun p = n.
Proof.
  intros p f rq n H. unfold order_of in H.
  destruct (func_eqb (p_fn p) FNotify); [discriminate H|].
  injection H as H1 H2 H3. auto.
Qed.

(* An order at the head of the inbound ring of a hart that has not
   stopped is the pending request's, with no report yet. *)
Lemma ord_head : forall k o r rest, ord_flow k o (r :: rest) ->
  is_ord r = true -> t_ph k <> CStop ->
  exists p, t_pend k = Some p /\ p_fn p <> FRestart /\ r = order_of p /\
    filter is_ord rest = [] /\ filter is_rep o = [].
Proof.
  intros k o r rest H R S. unfold ord_flow in H. cbn in H. rewrite R in H.
  destruct (t_pend k) as [p|]; [|destruct H as [_ [H|H]];
    [contradiction|discriminate H]].
  exists p. destruct (func_eqb (p_fn p) FRestart) eqn:F;
    [destruct H as [H _]; discriminate H|].
  destruct H as [[H1 H2]|[H1 _]]; [|discriminate H1].
  injection H1 as H1 H3. split; [reflexivity|]. split; [|auto].
  intro E. rewrite E in F. discriminate F.
Qed.

(* A report queued in place of its order. *)
Lemma ord_report : forall k o rest p, t_pend k = Some p ->
  p_fn p <> FRestart -> filter is_ord rest = [] -> filter is_rep o = [] ->
  ord_flow k (o ++ [report_of p]) rest.
Proof.
  intros k o rest p E F H1 H2. unfold ord_flow. rewrite E.
  destruct (func_eqb (p_fn p) FRestart) eqn:G;
    [apply func_eqb_spec in G; contradiction|].
  right. fnorm. rewrite H2. auto.
Qed.

(* The phases in which a hart takes an order or a NOTIFY of each
   function, and the phase that it leaves the hart in. *)
Definition serve_ph (f : func) (ph ph' : phase) : Prop :=
  match f with
  | FPause => ph = PHS /\ ph' = PPaused
  | FTerm => (ph = PHS \/ ph = PPaused) /\ ph' = PTerm
  | FResume => ph = PPaused /\ ph' = PHS
  | FNotify => (ph = PHS \/ (exists w, ph = PWait w) \/ ph = PPaused) /\
      ph' = ph
  | FRestart => False
  end.

(* A hart takes the pending request's order, or its NOTIFY, and queues
   its report. *)
Lemma proto_order : forall c d ph ph' run seq k o rest p,
  proto_ok c d ph run seq k o (order_of p :: rest) ->
  t_pend k = Some p -> serve_ph (p_fn p) ph ph' ->
  filter is_ord rest = [] -> filter is_rep o = [] -> p_trun p = run ->
  proto_ok c d ph' run seq k (o ++ [report_of p]) rest.
Proof.
  intros c d ph ph' run seq k o rest p P E Hph Ho Hr Ht.
  assert (Fr : p_fn p <> FRestart) by (intro F; rewrite F in Hph; exact Hph).
  assert (Ord : ord_flow k (o ++ [report_of p]) rest)
    by (apply ord_report; auto).
  assert (Pd : forall p0, t_pend k = Some p0 ->
            pend_ok c d ph' run k (o ++ [report_of p]) rest p0).
  { intros p0 E0. rewrite E in E0. injection E0 as <-.
    apply (pend_rst _ _ _ _ _ _ _ _ _ _ _ _ (pr_pend _ _ _ _ _ _ _ _ P p E)).
    intro F. contradiction. }
  assert (In0 : forall r, In r rest -> in_run_ok run seq r /\ in_rec_ok c d r)
    by (intros r I; apply (pr_in _ _ _ _ _ _ _ _ P); right; exact I).
  assert (Out0 : forall r, In r (o ++ [report_of p]) -> out_run_ok run r).
  { intros r I. apply in_app_iff in I. destruct I as [I|[<-|[]]];
      [exact (pr_out _ _ _ _ _ _ _ _ P r I)|exact Ht]. }
  unfold report_of, order_of in *.
  destruct (p_fn p) eqn:F; cbn in Hph; try contradiction;
    repeat match goal with
    | H : _ /\ _ |- _ => destruct H
    | H : _ \/ _ |- _ => destruct H
    | H : exists _, _ |- _ => destruct H
    end; subst; destr_pr P;
    constructor; unfold_pr; fnorm; try assumption; auto.
  all: try (intros T; exfalso; apply Pterm; exact T).
  all: try (intros _; rewrite Hr; discriminate).
  all: intros f0 n0 rq0 X; rewrite Hr in X; injection X as <- _ _; cbn;
    auto; intros C; exfalso; apply (Ppsd C); exact Hr.
Qed.

(* A notice at the head of the inbound ring of a hart that has not
   stopped is the notice in flight, with no receipt yet. *)
Lemma ntc_head : forall c x k o r rest, ntc_flow c x k o (r :: rest) ->
  is_ntc r = true -> t_ph k <> CStop ->
  exists y yr rb, t_notice k = Some (y, yr) /\
    c_rbit c y x = Some rb /\ r = INotify y yr [rb] (t_run k) true /\
    filter is_ntc rest = [] /\ filter is_rcp o = [].
Proof.
  intros c x k o r rest H R S. unfold ntc_flow in H. cbn in H. rewrite R in H.
  destruct (t_notice k) as [[y yr]|]; [|destruct H as [_ [H|H]];
    [contradiction|discriminate H]].
  destruct H as [rb [B [[H1 H2]|[H1 _]]]]; [|discriminate H1].
  injection H1 as H1 H3. exists y, yr, rb. auto.
Qed.

(* A hart takes the notice in flight and queues its receipt. *)
Lemma proto_notice : forall c d ph run seq k o rest y yr rb,
  proto_ok c d ph run seq k o (INotify y yr [rb] run true :: rest) ->
  t_notice k = Some (y, yr) -> c_rbit c y d = Some rb ->
  filter is_ntc rest = [] -> filter is_rcp o = [] -> t_run k = run ->
  serving ph -> proto_ok c d ph run seq k (o ++ [ONoticed run y yr]) rest.
Proof.
  intros c d ph run seq k o rest y yr rb P N B Hn Hc Ht Hph.
  unfold serving in Hph.
  destruct ph; try contradiction; destr_pr P;
    constructor; unfold_pr; fnorm; try assumption; auto.
  all: try (intros p0 E0; destruct (Pntc y yr N) as [X _];
            rewrite X in E0; discriminate E0).
  all: try (intros r I; apply Pin; right; exact I).
  all: try (intros r I; apply in_app_iff in I; destruct I as [I|[<-|[]]];
            [apply Pout; exact I|reflexivity]).
  all: rewrite N; exists rb; split; [exact B|right]; rewrite Hc, Ht; auto.
Qed.

(* A waiting hart takes its answer. *)
Lemma proto_answer : forall c d w run seq k o rest a trun,
  proto_ok c d (PWait w) run seq k o (IAnswer seq a run trun :: rest) ->
  proto_ok c d PHS run seq k o rest.
Proof.
  intros c d w run seq k o rest a trun P.
  assert (Pa := pr_ans _ _ _ _ _ _ _ _ P). unfold ans_flow in Pa. cbn in Pa.
  destruct Pa as [X|[a' [t' [X [Aw Rq]]]]]; [discriminate X|].
  assert (Ha : filter is_ans rest = []) by (injection X; auto).
  destr_pr P; constructor; unfold_pr; fnorm; try assumption; auto.
  - intros p E. apply (pend_rst _ _ _ _ _ _ _ _ _ _ _ _ (Ppend p E)).
    intros _ [R|[R|[R|R]]]; destruct R as [_ [R _]]; discriminate R.
  - intros A. rewrite Aw in A. discriminate A.
  - intros f n rq E. apply (report_keep (PWait w)); [exact (Prep f n rq E)|..];
      discriminate.
  - intros r I. apply Pin. right. exact I.
Qed.

(* A hart takes RESTART and reaches the restart's completion point. *)
Lemma proto_restart : forall c d ph run seq k o rq rest dr,
  proto_ok c d ph run seq k o (IOrder FRestart rq (S run) :: rest) ->
  proto_ok c d (PDone dr) (S run) 0 k o [].
Proof.
  intros c d ph run seq k o rq rest dr P.
  assert (C : t_ph k = CRestarting).
  { destruct (cphase_eqb (t_ph k) CRestarting) eqn:E;
      [apply cphase_eqb_spec in E; exact E|exfalso].
    destruct (pr_norst _ _ _ _ _ _ _ _ P) as [X _];
      [intro F; rewrite F in E; discriminate E|discriminate X]. }
  destruct (rst_of _ _ _ _ _ _ _ _ P C) as [p [E [F R]]].
  destruct R as [R|[R|[R|R]]];
    [destruct R as [_ [R _]]; discriminate R| |
     destruct R as [_ [R _]]; discriminate R|
     destruct R as [_ [R _]]; discriminate R].
  destruct R as [R1 [R2 [-> [_ R5]]]].
  destr_pr P; constructor; unfold_pr; fnorm; try assumption; auto;
    try (intros X; rewrite C in X; discriminate X); try contradiction;
    try (intros f n rq0 X; discriminate X).
  - intros p0 E0. rewrite E in E0. injection E0 as <-.
    apply (pend_rst _ _ _ _ _ _ _ _ _ _ _ _ (Ppend p E)). intros _ _.
    right; right; left. repeat split; auto. exists dr. reflexivity.
  - rewrite E. cbn. rewrite F. cbn. auto.
  - destruct (t_notice k) as [[y yr]|] eqn:N; [|auto].
    destruct (Pntc y yr eq_refl) as [X _]. rewrite X in E. discriminate E.
Qed.

(* local_ok after one of a hart's own steps, by the cases of its last
   event. *)
Ltac local_by L P h :=
  destruct L as [L1 L]; rewrite P in L1;
  destruct (h_ev h) eqn:V; try discriminate L1; local_tac.

(* One hart's own fields after each of its own steps. *)
Lemma local_vs : forall c d h h', local_ok c d h -> h_ph h = PVS ->
  h_ev h' = h_ev h -> h_inst h' = h_inst h -> h_lrun h' = h_lrun h ->
  h_run h' = h_run h -> incl (h_word h') (h_word h) ->
  (h_ph h' = PVS \/ (exists w, h_ph h' = PWait w)) ->
  local_ok c d h'.
Proof.
  intros c d h h' L P E1 E2 E3 E4 E5 E6.
  destruct L as [L1 [_ [_ [L4 [L5 L6]]]]]. rewrite P in L1, L5.
  destruct (h_ev h) eqn:V; try discriminate L1.
  unfold local_ok. rewrite E1, E2, E3, E4.
  split; [|split; [intros [X|X]; discriminate X|]].
  { destruct E6 as [X|[w X]]; rewrite X; reflexivity. }
  split; [intros [X|X]; discriminate X|].
  split; [intros _ _; apply L4; rewrite ?V; discriminate|].
  split; [destruct E6 as [X|[w X]]; rewrite X; exact L5|].
  intros b I. apply L6, E5, I.
Qed.

Lemma local_shut : forall c d h, local_ok c d h -> h_ph h = PVS ->
  local_ok c d (set_ev EvShut (set_ph PStop h)).
Proof. intros c d h L P. local_by L P h. Qed.

Lemma local_pause : forall c d h, local_ok c d h -> h_ph h = PHS ->
  local_ok c d (set_pframe (h_frame h) (set_ev EvPause (set_ph PPaused h))).
Proof. intros c d h L P. local_by L P h. Qed.

Lemma local_term : forall c d h, local_ok c d h ->
  h_ph h = PHS \/ h_ph h = PPaused ->
  local_ok c d (set_ev EvTerm (set_ph PTerm h)).
Proof. intros c d h L [P|P]; local_by L P h. Qed.

Lemma local_resume : forall c d h b, local_ok c d h -> h_ph h = PPaused ->
  local_ok c d (set_db b (set_ev EvResume (set_ph PHS h))).
Proof. intros c d h b L P. local_by L P h. Qed.

Lemma local_answer : forall c d h w, local_ok c d h -> h_ph h = PWait w ->
  local_ok c d (set_ph PHS h).
Proof. intros c d h w L P. local_by L P h. Qed.

Lemma local_report : forall c d h dr, local_ok c d h -> h_ph h = PDone dr ->
  local_ok c d (set_ph PFirst h).
Proof. intros c d h dr L P. local_by L P h. Qed.

Lemma local_restart : forall c d h run, local_ok c d h ->
  h_ph h = PWait true \/ h_ph h = PPaused \/ h_ph h = PTerm ->
  run = S (h_run h) -> local_ok c d (restarted c d run h).
Proof.
  intros c d h run L P ->.
  assert (E : h_lrun h = h_run h).
  { destruct L as [L1 [_ [_ [L4 _]]]].
    destruct P as [P|[P|P]]; rewrite P in L1;
      destruct (h_ev h); try discriminate L1; apply L4; discriminate. }
  unfold restarted, local_ok, start_classes. cbn. rewrite E.
  repeat split; try (intros [X|X]; discriminate X); auto.
  - intros X. contradiction.
  - intros b [].
Qed.

(* A NOTIFY that its receiver accepts names only bits that the
   bindings to it name. *)
Lemma notify_bits : forall c d y b tag, wf c ->
  notify_ok c d y b tag = true -> incl b (bits_to c d).
Proof.
  intros c d y b tag W H. apply notify_ok_spec in H. destruct H as [H1 H2].
  destruct W as [_ [_ [Wm [Wr _]]]].
  intros x I. unfold bits_to. apply in_flat_map. exists y.
  destruct tag.
  - destruct (H1 eq_refl) as [rb [B ->]]. destruct I as [<-|[]].
    destruct (Wr y d rb B) as [M _].
    split; [apply in_seq; specialize (Wm y d M); lia|].
    unfold bound_bits. rewrite B. apply in_app_iff. right. left. reflexivity.
  - destruct (H2 eq_refl) as [M [S _]].
    split; [apply in_seq; specialize (Wm y d M); lia|].
    unfold bound_bits. apply in_app_iff. left. apply S, I.
Qed.

(* One hart's own fields after it takes a NOTIFY. *)
Lemma local_notify : forall c d h b h', local_ok c d h ->
  h_ph h = PHS \/ (exists w, h_ph h = PWait w) \/ h_ph h = PPaused ->
  incl b (bits_to c d) ->
  h' = set_word (h_word h ++ b) h \/
    (exists db, h' = set_db db (set_word (h_word h ++ b) h)) ->
  local_ok c d h'.
Proof.
  intros c d h b h' L P B E.
  destruct L as [L1 [L2 [_ [L4 [L5 L6]]]]].
  assert (V : h_ev h <> EvBoot /\ h_ev h <> EvRestart).
  { destruct P as [P|[[w P]|P]]; rewrite P in L1;
      destruct (h_ev h); try discriminate L1; split; discriminate. }
  destruct V as [V1 V2].
  destruct E as [->|[db ->]]; (unfold local_ok; cbn; split; [exact L1|];
    split; [exact L2|]; split; [intros [X|X]; contradiction|];
    split; [exact L4|]; split; [exact L5|]; apply incl_app; auto).
Qed.

(* ------------------------------------------------------------------ *)
(* Each VS-domain hart's steps                                         *)
(* ------------------------------------------------------------------ *)

(* LInstall d, LEnter d, LExit d. *)
Lemma inv_install : forall c s d s', inv c s ->
  step s (LInstall d) = Some s' -> inv c s'.
Proof.
  intros c s d s' H S. apply step_install_inv in S.
  destruct S as [_ [Hd [P ->]]]. rewrite (inv_seal _ _ H) in Hd.
  rewrite (inv_pub _ _ H d). apply inv_neutral; auto; cbn; rewrite ?P; auto.
  apply local_install; [apply H|exact P].
Qed.

Lemma inv_enter : forall c s d s', inv c s ->
  step s (LEnter d) = Some s' -> inv c s'.
Proof.
  intros c s d s' H S. apply step_enter_inv in S.
  destruct S as [_ [Hd [P [_ ->]]]]. rewrite (inv_seal _ _ H) in Hd.
  apply inv_neutral; auto; [apply local_enter; [apply H|exact P]|].
  cbn. destruct P as [P|P]; rewrite P; reflexivity.
Qed.

Lemma inv_exit : forall c s d s', inv c s ->
  step s (LExit d) = Some s' -> inv c s'.
Proof.
  intros c s d s' H S. apply step_exit_inv in S.
  destruct S as [_ [Hd [P ->]]]. rewrite (inv_seal _ _ H) in Hd.
  apply inv_neutral; auto; [apply local_exit; [apply H|exact P]|].
  cbn. rewrite P. reflexivity.
Qed.

(* A hart's step that queues a record of its own, and one that takes the
   head of its inbound ring, with a report or none. *)
Lemma inv_post : forall c s d h' r, inv c s -> d < c_n c ->
  local_ok c d h' ->
  proto_ok c d (pclass (h_ph h')) (h_run h') (h_seq h') (s_track s d)
    (s_out s d ++ [r]) (s_in s d) ->
  (forall q, r = ORequest q -> q_own q = false -> q_tgt q <> d ->
     q_trun q = t_run (s_track s (q_tgt q))) ->
  inv c (post_out (set_hart s d h') d r).
Proof.
  intros c s d h' r H Hd Hl Hp Hq. apply (inv_hstep c s _ d H Hd);
    cbn; try reflexivity; try apply H; rewrite ?upd_eq; auto.
  - intros x E. rewrite !upd_ne by exact E. auto.
  - exists [r]. split; [reflexivity|]. intros q [E|[]]. apply Hq. auto.
Qed.

(* A hart takes a record from its inbound ring and queues one of its
   own. *)
Lemma inv_take_in : forall c s d h' rest r, inv c s -> d < c_n c ->
  local_ok c d h' ->
  proto_ok c d (pclass (h_ph h')) (h_run h') (h_seq h') (s_track s d)
    (s_out s d ++ [r]) rest -> is_req r = false ->
  inv c (post_out (set_hart (set_in s d rest) d h') d r).
Proof.
  intros c s d h' rest r H Hd Hl Hp Hq. apply (inv_hstep c s _ d H Hd);
    cbn; try reflexivity; try apply H; rewrite ?upd_eq; auto.
  - intros x E. rewrite !upd_ne by exact E. auto.
  - exists [r]. split; [reflexivity|]. intros q [E|[]]. subst r.
    discriminate Hq.
Qed.

(* LGuest d g: the guest's own steps. *)
Lemma inv_guest : forall c s d g s', inv c s ->
  step s (LGuest d g) = Some s' -> s_failed s' = false -> inv c s'.
Proof.
  intros c s d g s' H S F. apply step_guest_inv in S.
  destruct S as [_ [Hd [P ->]]]. rewrite (inv_seal _ _ H) in Hd.
  assert (L := inv_local _ _ H d). assert (Pr := inv_proto _ _ H d).
  rewrite P in Pr. cbn in Pr.
  destruct g as [w pg f v db|f t b| | | |]; cbn [guest_one] in F |- *.
  - apply inv_neutral; auto. apply (local_vs c d (s_hart s d)); auto.
    intros x I. exact I.
  - apply inv_post; auto.
    + apply (local_vs c d (s_hart s d)); cbn; eauto. intros x I. exact I.
    + cbn. apply (proto_call c d (h_run (s_hart s d)) (h_seq (s_hart s d))
        _ _ _ (mkReq _ _ f t b false _) Pr); auto. intros X. discriminate X.
    + intros q E _ _. injection E as <-. reflexivity.
  - apply inv_neutral; auto. apply (local_vs c d (s_hart s d)); auto.
    intros x [].
  - rewrite (inv_pub _ _ H d) in F |- *.
    destruct (c_restartable c d); [|discriminate F]. apply inv_post; auto.
    + apply (local_vs c d (s_hart s d)); cbn; eauto. intros x I. exact I.
    + cbn. apply (proto_call c d (h_run (s_hart s d)) (h_seq (s_hart s d))
        _ _ _ (mkReq _ _ FRestart d [] true _) Pr); auto.
    + intros q E X. injection E as <-. discriminate X.
  - apply inv_post; auto.
    + apply local_shut; auto.
    + apply proto_shutdown. exact Pr.
    + intros q E. discriminate E.
  - discriminate F.
Qed.

(* A hart takes a record from its inbound ring and queues nothing. *)
Lemma inv_take_in0 : forall c s d h' rest, inv c s -> d < c_n c ->
  local_ok c d h' ->
  proto_ok c d (pclass (h_ph h')) (h_run h') (h_seq h') (s_track s d)
    (s_out s d) rest ->
  inv c (set_hart (set_in s d rest) d h').
Proof.
  intros c s d h' rest H Hd Hl Hp. apply (inv_hstep c s _ d H Hd);
    cbn; try reflexivity; try apply H; rewrite ?upd_eq; auto.
  - intros x E. rewrite !upd_ne by exact E. auto.
  - exists []. rewrite app_nil_r. split; [reflexivity|]. intros q [].
Qed.

(* LReport d: RESTARTED queued at the restart's completion point. *)
Lemma inv_report : forall c s d s', inv c s ->
  step s (LReport d) = Some s' -> inv c s'.
Proof.
  intros c s d s' H S. apply step_report_inv in S.
  destruct S as [_ [Hd [dr [P ->]]]]. rewrite (inv_seal _ _ H) in Hd.
  assert (Pr := inv_proto _ _ H d). rewrite P in Pr.
  apply inv_post; auto.
  - apply (local_report c d _ dr); [apply H|exact P].
  - apply (proto_restarted c d _ _ _ _ _ dr Pr).
  - intros q E. discriminate E.
Qed.

(* A hart that takes records is not stopped at hart 0. *)
Lemma not_stopped : forall c d ph run seq k o i,
  proto_ok c d (pclass ph) run seq k o i -> serves ph = true ->
  t_ph k <> CStop.
Proof.
  intros c d ph run seq k o i P S C. pose proof (pr_stop _ _ _ _ _ _ _ _ P C).
  destruct ph; cbn in *; try discriminate S; contradiction.
Qed.

(* A NOTIFY's fields are those of the request pending on its hart. *)
Lemma order_inv2 : forall p y yr b n, order_of p = INotify y yr b n false ->
  p_fn p = FNotify /\ p_req p = y /\ p_trun p = n.
Proof.
  intros p y yr b n H. unfold order_of in H.
  destruct (func_eqb (p_fn p) FNotify) eqn:F; [|discriminate H].
  apply func_eqb_spec in F. injection H as H1 _ _ H2. auto.
Qed.

(* A hart takes an order or a NOTIFY, and queues its report. *)
Lemma serve_ord : forall c d ph ph' run seq k o r rest f rq n,
  proto_ok c d ph run seq k o (r :: rest) -> t_ph k <> CStop ->
  is_ord r = true ->
  (forall p, order_of p = r -> p_fn p = f /\ p_req p = rq /\ p_trun p = n) ->
  serve_ph f ph ph' -> n = run ->
  proto_ok c d ph' run seq k (o ++ [OReport f n rq]) rest.
Proof.
  intros c d ph ph' run seq k o r rest f rq n P S R Q Hs Hn.
  destruct (ord_head _ _ _ _ (pr_ord _ _ _ _ _ _ _ _ P) R S)
    as [p [E [_ [Er [Ho Hr]]]]].
  destruct (Q p (eq_sym Er)) as [F1 [F2 F3]]. subst r.
  replace (OReport f n rq) with (report_of p)
    by (unfold report_of; congruence).
  apply (proto_order c d ph); auto; [rewrite F1; exact Hs|congruence].
Qed.

(* A hart takes the notice in flight, and queues its receipt. *)
Lemma serve_ntc : forall c d ph run seq k o rest y yr b n,
  proto_ok c d ph run seq k o (INotify y yr b n true :: rest) ->
  t_ph k <> CStop -> n = run -> serving ph ->
  proto_ok c d ph run seq k (o ++ [ONoticed n y yr]) rest.
Proof.
  intros c d ph run seq k o rest y yr b n P S Hn Hph.
  destruct (ntc_head _ _ _ _ _ _ (pr_ntc _ _ _ _ _ _ _ _ P) eq_refl S)
    as [y' [yr' [rb [N [B [Er [Hn' Hc]]]]]]].
  injection Er as <- <- -> En. rewrite Hn in En. subst n.
  apply (proto_notice c d ph run seq k o rest y yr rb); auto.
Qed.

(* LServe d: the head of d's inbound ring taken by its hart. *)
Lemma inv_serve : forall c s d s', wf c -> inv c s ->
  step s (LServe d) = Some s' -> s_failed s' = false -> inv c s'.
Proof.
  intros c s d s' W H S F. apply step_serve_inv in S.
  destruct S as [_ [Hd [Sv [r [rest [Hi ->]]]]]].
  rewrite (inv_seal _ _ H) in Hd.
  assert (L := inv_local _ _ H d). assert (Pr := inv_proto _ _ H d).
  rewrite Hi in Pr. pose proof (not_stopped _ _ _ _ _ _ _ _ Pr Sv) as NS.
  unfold serve_one in F |- *. rewrite (inv_pub _ _ H d) in F |- *.
  cbv beta zeta in F |- *.
  destruct (h_ph (s_hart s d)) as [| | | |[]| | | |dr] eqn:P;
    try discriminate Sv; rewrite ?P in Pr; cbn [pclass] in Pr;
    destruct r as [[] rq run|y yr b run tag|sq a run trun];
    cbv beta iota in F |- *; try (cbn in F; discriminate F);
    match goal with |- context [if ?b then _ else _] => destruct b eqn:E end;
    try (cbn in F; discriminate F);
    repeat match goal with
    | X : (_ && _) = true |- _ => apply andb_true_iff in X; destruct X
    | X : Nat.eqb _ _ = true |- _ => apply Nat.eqb_eq in X
    | X : is_nil _ = true |- _ => apply is_nil_spec in X
    end; subst.
  all: try (apply inv_take_in0; auto;
    [apply (local_restart c d); auto; tauto|
     cbn; apply (proto_restart _ _ _ _ _ _ _ _ _ _ Pr)]).
  all: try (apply inv_take_in0; auto;
    [eapply local_answer; eauto|
     cbn; apply (proto_answer _ _ _ _ _ _ _ _ _ _ Pr)]).
  all: try (apply inv_take_in; auto;
    [|cbn; apply (serve_ord _ _ _ _ _ _ _ _ _ _ _ _ _ Pr NS); auto;
      [intros p0 X0; apply (order_inv p0 _ _ _ X0)|cbn; auto]];
    first [apply local_pause | apply local_term | apply local_resume]; auto).
  all: destruct tag; (apply inv_take_in; auto;
    [eapply local_notify; eauto; eapply notify_bits; eauto|]).
  all: cbn; rewrite ?P; cbn [pclass];
    first [eapply serve_ntc; [exact Pr|exact NS|reflexivity|exact I]
          |apply (serve_ord _ _ _ _ _ _ _ _ _ _ _ _ _ Pr NS); auto;
           [intros p0 X0; apply (order_inv2 p0 _ _ _ _ X0)|cbn; eauto]].
Qed.

(* ------------------------------------------------------------------ *)
(* The requests pending and awaited, and the marks, under hart 0's     *)
(* changes                                                             *)
(* ------------------------------------------------------------------ *)

(* Neither a request pending nor an awaited one changes, nor the phase,
   run, or sequence of a VS domain that awaits. *)
Lemma links_same : forall k k', links k ->
  (forall x, t_pend (k' x) = t_pend (k x) /\ t_await (k' x) = t_await (k x) /\
     (t_await (k x) = true -> t_ph (k' x) = t_ph (k x) /\
        t_run (k' x) = t_run (k x) /\ t_seq (k' x) = t_seq (k x))) ->
  links k'.
Proof.
  intros k k' [La Lu Lm Lr] E. constructor.
  - intros r A. rewrite (proj1 (proj2 (E r))) in A.
    destruct (La r A) as [t [p [H1 H2]]]. exists t, p.
    rewrite (proj1 (E t)). auto.
  - intros t1 t2 p1 p2 H1 H2. rewrite (proj1 (E t1)) in H1.
    rewrite (proj1 (E t2)) in H2. eauto.
  - intros t p p' H1 H2 H3. rewrite (proj1 (E t)) in H1.
    rewrite (proj1 (E (p_req p))) in H3. eauto.
  - intros t p H. rewrite (proj1 (E t)) in H.
    destruct (Lr t p H) as [A B]. destruct (E (p_req p)) as [_ [E2 E3]].
    rewrite E2. split; [exact A|]. destruct (E3 A) as [-> [-> ->]].
    exact B.
Qed.

(* A request delivered: pending on t, from e, which awaits it; neither
   involved before. *)
Lemma links_add : forall k k' t e p, links k ->
  t_pend (k t) = None -> t_await (k t) = false -> t_await (k e) = false ->
  t_pend (k' t) = Some p -> p_req p = e ->
  (forall x, x <> t -> t_pend (k' x) = t_pend (k x)) ->
  t_await (k' e) = true ->
  (forall x, x <> e -> t_await (k' x) = t_await (k x)) ->
  (forall x, t_await (k x) = true -> t_ph (k' x) = t_ph (k x) /\
     t_run (k' x) = t_run (k x) /\ t_seq (k' x) = t_seq (k x)) ->
  (p_own p = false -> e <> t /\ t_ph (k' e) = CRun /\
     p_rrun p = t_run (k' e) /\ p_seq p = t_seq (k' e)) ->
  links k'.
Proof.
  intros k k' t e p [La Lu Lm Lr] Pt At Ae Pt' Rq Po Ae' Ao Ko Hn.
  assert (Ne : forall t2 p2, t_pend (k t2) = Some p2 -> p_req p2 <> e /\
            p_req p2 <> t).
  { intros t2 p2 H. destruct (Lr t2 p2 H) as [A _].
    split; intro X; rewrite X in A; congruence. }
  constructor.
  - intros r A. destruct (Nat.eq_dec r e) as [->|N]; [eauto|].
    rewrite (Ao r N) in A. destruct (La r A) as [t2 [p2 [H1 H2]]].
    exists t2, p2. destruct (Nat.eq_dec t2 t) as [->|N2]; [congruence|].
    rewrite Po by exact N2. auto.
  - intros t1 t2 p1 p2 H1 H2 E.
    destruct (Nat.eq_dec t1 t) as [->|N1], (Nat.eq_dec t2 t) as [->|N2];
      auto; rewrite ?Po in * by assumption.
    + rewrite Pt' in H1. injection H1 as <-.
      destruct (Ne t2 p2 H2). congruence.
    + rewrite Pt' in H2. injection H2 as <-.
      destruct (Ne t1 p1 H1). congruence.
    + eauto.
  - intros t1 p1 p' H1 O H3. destruct (Nat.eq_dec t1 t) as [->|N1].
    + rewrite Pt' in H1. injection H1 as <-. destruct (Hn O) as [N _].
      rewrite Rq in H3. rewrite Po in H3 by exact N.
      destruct (Ne e p' H3). auto.
    + rewrite Po in H1 by exact N1. destruct (Ne t1 p1 H1) as [N3 N4].
      rewrite Po in H3 by exact N4. eauto.
  - intros t1 p1 H1. destruct (Nat.eq_dec t1 t) as [->|N1].
    + rewrite Pt' in H1. injection H1 as <-. rewrite Rq. split; auto.
      intros O. destruct (Hn O) as [_ X]. exact X.
    + rewrite Po in H1 by exact N1. destruct (Ne t1 p1 H1) as [N3 _].
      destruct (Lr t1 p1 H1) as [A B]. rewrite (Ao _ N3).
      split; [exact A|]. destruct (Ko _ A) as [-> [-> ->]]. exact B.
Qed.

(* The request pending on e completed: no longer pending, its requester
   awaiting nothing. *)
Lemma links_del : forall k k' e p, links k -> t_pend (k e) = Some p ->
  t_pend (k' e) = None -> (forall x, x <> e -> t_pend (k' x) = t_pend (k x)) ->
  t_await (k' (p_req p)) = false ->
  (forall x, x <> p_req p -> t_await (k' x) = t_await (k x)) ->
  (forall x, t_await (k' x) = true -> t_ph (k' x) = t_ph (k x) /\
     t_run (k' x) = t_run (k x) /\ t_seq (k' x) = t_seq (k x)) ->
  links k'.
Proof.
  intros k k' e p [La Lu Lm Lr] Pe Pe' Po Ar Ao Ko.
  assert (P2 : forall t2 p2, t_pend (k' t2) = Some p2 ->
            t2 <> e /\ t_pend (k t2) = Some p2).
  { intros t2 p2 H. destruct (Nat.eq_dec t2 e) as [->|N]; [congruence|].
    rewrite Po in H by exact N. auto. }
  constructor.
  - intros r A. destruct (Nat.eq_dec r (p_req p)) as [->|N]; [congruence|].
    rewrite (Ao r N) in A. destruct (La r A) as [t2 [p2 [H1 H2]]].
    destruct (Nat.eq_dec t2 e) as [->|N2]; [congruence|].
    exists t2, p2. rewrite Po by exact N2. auto.
  - intros t1 t2 p1 p2 H1 H2. apply P2 in H1, H2.
    destruct H1 as [_ H1], H2 as [_ H2]. eauto.
  - intros t1 p1 p' H1 O H3. apply P2 in H1, H3.
    destruct H1 as [_ H1], H3 as [_ H3]. eauto.
  - intros t1 p1 H1. apply P2 in H1. destruct H1 as [N1 H1].
    destruct (Lr t1 p1 H1) as [A B].
    assert (N : p_req p1 <> p_req p) by (intro X; apply N1; eauto).
    rewrite (Ao _ N). split; [exact A|].
    rewrite <- (Ao _ N) in A. destruct (Ko _ A) as [-> [-> ->]]. exact B.
Qed.

(* The marks under hart 0's changes. *)
Lemma rings_same : forall n k k' o, rings n k o ->
  (forall x, t_mark (k' x) = t_mark (k x) /\ t_taken (k' x) = t_taken (k x) /\
     t_run (k' x) = t_run (k x)) -> rings n k' o.
Proof.
  intros n k k' o [Rm Rs Rr] E. constructor; auto.
  - intros t e. destruct (E t) as [-> _]. destruct (E e) as [_ [-> _]].
    apply Rm.
  - intros e i q H1 H2 H3. unfold stale_ok.
    destruct (E e) as [_ [-> _]]. destruct (E (q_tgt q)) as [-> [_ ->]].
    apply Rs; auto.
Qed.

(* The head of e's outbound ring taken: e's position moves on by
   one. *)
Lemma rings_take : forall n k o e r rest, rings n k o -> o e = r :: rest ->
  rings n (upd k e (set_taken (S (t_taken (k e))) (k e))) (upd o e rest).
Proof.
  intros n k o e r rest [Rm Rs Rr] Ho.
  assert (T : forall y, t_run (upd k e (set_taken (S (t_taken (k e))) (k e))
    y) = t_run (k y) /\ t_mark (upd k e (set_taken (S (t_taken (k e)))
    (k e)) y) = t_mark (k y)).
  { intros y. destruct (Nat.eq_dec y e) as [->|N];
      [rewrite upd_eq|rewrite upd_ne]; auto. }
  constructor.
  - intros t x. rewrite (proj2 (T t)). destruct (Nat.eq_dec x e) as [->|N].
    + rewrite !upd_eq. cbn. specialize (Rm t e). rewrite Ho in Rm.
      cbn in Rm. lia.
    + rewrite !upd_ne by exact N. apply Rm.
  - intros x i q H1 H2 H3. unfold stale_ok.
    rewrite (proj1 (T (q_tgt q))), (proj2 (T (q_tgt q))).
    destruct (Nat.eq_dec x e) as [->|N].
    + rewrite upd_eq in *. cbn. specialize (Rs e (S i) q).
      rewrite Ho in Rs. cbn in Rs. unfold stale_ok in Rs.
      replace (S (t_taken (k e) + i)) with (t_taken (k e) + S i) by lia.
      apply Rs; auto.
    + rewrite !upd_ne in * by exact N. apply Rs; auto.
  - intros d D. destruct (Nat.eq_dec d e) as [->|N].
    + rewrite Rr in Ho by exact D. discriminate Ho.
    + rewrite upd_ne by exact N. auto.
Qed.

(* A restart decided on t: its run one more, its marks at the heads of
   the outbound rings. *)
Lemma rings_restart : forall n k k' o t, rings n k o ->
  (forall x, x <> t -> t_mark (k' x) = t_mark (k x) /\
     t_taken (k' x) = t_taken (k x) /\ t_run (k' x) = t_run (k x)) ->
  t_taken (k' t) = t_taken (k t) -> t_run (k' t) = S (t_run (k t)) ->
  (forall x, t_mark (k' t) x = t_taken (k x) + length (o x)) ->
  rings n k' o.
Proof.
  intros n k k' o t [Rm Rs Rr] E Tt Rt Mt.
  assert (Tk : forall x, t_taken (k' x) = t_taken (k x)).
  { intros x. destruct (Nat.eq_dec x t) as [->|N]; [auto|apply E, N]. }
  constructor; auto.
  - intros t1 x. rewrite Tk. destruct (Nat.eq_dec t1 t) as [->|N].
    + rewrite Mt. lia.
    + rewrite (proj1 (E t1 N)). apply Rm.
  - intros x i q H1 H2 H3. unfold stale_ok. rewrite Tk.
    pose proof (Rs x i q H1 H2 H3) as S. unfold stale_ok in S.
    destruct (Nat.eq_dec (q_tgt q) t) as [Q|N].
    + rewrite Q in *. rewrite Mt, Rt.
      assert (i < length (o x)) by (apply nth_error_Some; congruence).
      lia.
    + destruct (E _ N) as [-> [_ ->]]. exact S.
Qed.

(* ------------------------------------------------------------------ *)
(* The protocol's view of a VS domain under hart 0's steps             *)
(* ------------------------------------------------------------------ *)

(* A ring that holds no record of any class is empty. *)
Lemma orec_nil : forall o, filter is_req o = [] -> filter is_rep o = [] ->
  filter is_rcp o = [] -> filter is_rsd o = [] -> filter is_shd o = [] ->
  o = [].
Proof.
  intros [|[] o]; cbn; auto; intros; discriminate.
Qed.

Lemma irec_nil : forall i, filter is_ord i = [] -> filter is_rst i = [] ->
  filter is_ntc i = [] -> filter is_ans i = [] -> i = [].
Proof.
  intros [|[[] | ? ? ? ? [] | ] i]; cbn; auto; intros; discriminate.
Qed.

(* SHUTDOWN's place, after a head that is not SHUTDOWN is taken. *)
Lemma shut_tail : forall ph r o, shut_ok ph (r :: o) -> is_shd r = false ->
  shut_ok ph o.
Proof.
  intros ph r o S R. unfold shut_ok in *. cbn in S. rewrite R in S.
  destruct ph; auto. destruct S as [S|[pre [n [E S]]]]; [left; exact S|].
  destruct pre as [|r' pre]; cbn in E; injection E as -> E;
    [discriminate R|].
  right. exists pre, n. split; [exact E|]. cbn in S. rewrite R in S.
  exact S.
Qed.

(* A track that differs in nothing that the protocol's view reads. *)
Lemma proto_same : forall c x ph run seq k k' o i,
  proto_ok c x ph run seq k o i ->
  t_ph k' = t_ph k -> t_run k' = t_run k -> t_await k' = t_await k ->
  t_pend k' = t_pend k -> t_notice k' = t_notice k -> t_post k' = t_post k ->
  (t_await k = true -> t_seq k' = t_seq k) ->
  proto_ok c x ph run seq k' o i.
Proof.
  intros c x ph run seq k k' o i P E1 E2 E3 E4 E5 E6 E7. destr_pr P.
  constructor; unfold_pr; unfold pend_ok, rst_flow, report_ok in *;
    rewrite ?E1, ?E2, ?E3, ?E4, ?E5, ?E6 in *; auto.
  intros A R. specialize (Pwtr A R). destruct ph as [| | | |[]| | | |];
    auto. rewrite E7 by exact A. exact Pwtr.
Qed.

(* A request at the head of the outbound ring: its hart waits, at the
   request's run and sequence. *)
Lemma req_head : forall c x ph run seq k q o i,
  proto_ok c x ph run seq k (ORequest q :: o) i ->
  exists w, ph = PWait w /\ q_own q = w /\ q_run q = run /\ q_seq q = seq /\
    filter is_ans i = [] /\ filter is_req o = [] /\
    (w = true -> q_fn q = FRestart /\ q_tgt q = x /\ q_trun q = t_run k).
Proof.
  intros c x ph run seq k q o i P. pose proof (pr_req _ _ _ _ _ _ _ _ P) as R.
  unfold req_flow in R. cbn in R. destruct ph; try discriminate R.
  destruct R as [R|[q' [R [O [Ru [Rs [Ra Rw]]]]]]]; [discriminate R|].
  injection R as <- Ro. exists own. auto 10.
Qed.

(* A request refused: answered at once. *)
Lemma proto_refuse : forall c x ph run seq k k' q o i a trun,
  proto_ok c x ph run seq k (ORequest q :: o) i ->
  t_ph k = CRun -> t_await k = false ->
  t_ph k' = t_ph k -> t_run k' = t_run k -> t_await k' = t_await k ->
  t_pend k' = t_pend k -> t_notice k' = t_notice k -> t_post k' = t_post k ->
  proto_ok c x ph run seq k' o (i ++ [IAnswer (q_seq q) a (q_run q) trun]).
Proof.
  intros c x ph run seq k k' q o i a trun P C A E1 E2 E3 E4 E5 E6.
  destruct (req_head _ _ _ _ _ _ _ _ _ P)
    as [w [-> [_ [Qr [Qs [Ha [Hq _]]]]]]].
  apply (proto_same _ _ _ _ _ _ k') in P; auto; [|intro X; congruence].
  rewrite <- E1, <- E3 in *. destr_pr P.
  constructor; unfold_pr; fnorm; auto.
  - intros p E. apply (pend_rst _ _ _ _ _ _ _ _ _ _ _ _ (Ppend p E)).
    intros F. destruct (Ppend p E) as [_ [_ [_ [X _]]]].
    apply X in F. congruence.
  - intros X. congruence.
  - right. exists a, trun. rewrite Ha, Qr, Qs. auto.
  - right; right; right. rewrite Ha. discriminate.
  - intros r I. apply in_app_iff in I. destruct I as [I|[<-|[]]];
      [apply Pin; exact I|]. cbn. auto.
  - intros r I. apply Pout. right. exact I.
Qed.

(* The requester of a request delivered to another VS domain awaits its
   answer. *)
Lemma proto_await : forall c x ph run seq k k' q o i,
  proto_ok c x ph run seq k (ORequest q :: o) i -> q_own q = false ->
  t_ph k = CRun -> t_await k = false ->
  t_ph k' = t_ph k -> t_run k' = t_run k -> t_await k' = true ->
  t_pend k' = t_pend k -> t_notice k' = t_notice k -> t_post k' = t_post k ->
  t_seq k' = q_seq q ->
  proto_ok c x ph run seq k' o i.
Proof.
  intros c x ph run seq k k' q o i P O C A E1 E2 E3 E4 E5 E6 E7.
  destruct (req_head _ _ _ _ _ _ _ _ _ P)
    as [w [-> [Qo [_ [Qs [Ha [Hq _]]]]]]]. rewrite O in Qo. subst w.
  destr_pr P. constructor; unfold_pr; unfold pend_ok, rst_flow, report_ok in *;
    rewrite ?E1, ?E2, ?E3, ?E4, ?E5, ?E6, ?E7, ?C, ?A in *; fnorm; auto;
    try congruence.
  - intros p E. destruct (Ppend p E) as [X1 [X2 [X3 [X4 [_ X6]]]]].
    do 4 (split; [assumption|]).
    split; [intros F; apply X4 in F; discriminate F|exact X6].
  - right; left. split; [reflexivity|]. split; [reflexivity|discriminate].
  - intros r I. apply Pout. right. exact I.
Qed.

(* A restart decided on x, with nothing in either of its rings. *)
Lemma proto_decided : forall c x ph run seq k p,
  t_ph k = CRestarting -> t_run k = S run -> t_pend k = Some p ->
  t_notice k = None -> t_post k = true -> p_fn p = FRestart ->
  p_trun p = S run -> x < c_n c -> p_req p < c_n c ->
  waits_restart (p_own p) ph ->
  (p_own p = true -> p_req p = x /\ c_restartable c x = true) ->
  (p_own p = false -> p_req p <> x /\
     authorized c (p_req p) x FRestart (p_bits p) = true) ->
  proto_ok c x ph run seq k [] [].
Proof.
  intros c x ph run seq k p C R E N Po F T Hx Hr W Ho Hn.
  assert (Pd : pend_ok c x ph run k [] [] p).
  { unfold pend_ok, rst_flow. rewrite C, R.
    split; [exact Hx|]. split; [exact Hr|]. split; [exact T|].
    split; [split; auto|]. split; [intros _; left; auto|].
    split; [intros O; destruct (Ho O); auto|].
    intros O. rewrite F. apply Hn, O. }
  destruct (waits_ph _ _ W) as [-> | [-> | ->]];
    constructor; unfold_pr; rewrite ?C, ?E, ?N, ?F, ?Po; cbn; auto;
    try congruence; try (intros p0 X; injection X as <-; exact Pd);
    try (intros ? []).
  right; right; left. auto.
Qed.

(* A restart decided on x by its own request. *)
Lemma proto_own : forall c x ph run seq k k' q o i p,
  proto_ok c x ph run seq k (ORequest q :: o) i -> q_own q = true ->
  t_ph k = CRun -> t_pend k = None -> t_notice k = None ->
  c_restartable c x = true -> x < c_n c ->
  t_ph k' = CRestarting -> t_run k' = S (t_run k) -> t_pend k' = Some p ->
  t_notice k' = None -> t_post k' = true -> p_fn p = FRestart ->
  p_own p = true -> p_req p = x -> p_trun p = S (t_run k) ->
  o = [] /\ i = [] /\ proto_ok c x ph run seq k' [] [].
Proof.
  intros c x ph run seq k k' q o i p P Qo C Pn Nn Rx Hx C' R' P' N' Po' F'
    O' Q' T'.
  destruct (req_head _ _ _ _ _ _ _ _ _ P)
    as [w [-> [Qw [_ [_ [Ha [Hq _]]]]]]]. rewrite Qo in Qw. subst w.
  destr_pr P. unfold_pr. rewrite Pn, Nn, C in *. fnorm.
  assert (Rn : t_run k = run) by (apply Prun; congruence).
  destruct (Pnorst ltac:(congruence)) as [Ri Ro].
  destruct Pord as [Po Pi]. destruct Pnf as [Pc Pt].
  destruct Pi as [Pi|Pi]; [discriminate Pi|].
  destruct Pt as [Pt|Pt]; [discriminate Pt|].
  split; [apply orec_nil; auto|]. split; [apply irec_nil; auto|].
  apply (proto_decided c x _ run seq k' p); auto; try congruence.
  rewrite O'. reflexivity.
Qed.

(* A restart decided on x by another VS domain's request. *)
Lemma proto_rtarget : forall c x ph run seq k k' o i p,
  proto_ok c x ph run seq k o i -> involved k = false ->
  phase_ok FRestart (t_ph k) = true -> x < c_n c ->
  t_ph k' = CRestarting -> t_run k' = S (t_run k) -> t_pend k' = Some p ->
  t_notice k' = None -> t_post k' = true -> p_fn p = FRestart ->
  p_own p = false -> p_req p <> x -> p_req p < c_n c ->
  authorized c (p_req p) x FRestart (p_bits p) = true ->
  p_trun p = S (t_run k) ->
  o = [] /\ i = [] /\ proto_ok c x ph run seq k' [] [].
Proof.
  intros c x ph run seq k k' o i p P Iv Ph Hx C' R' P' N' Po' F' O' Rq Hr
    Au T'.
  apply involved_false in Iv. destruct Iv as [Pn [Aw Nn]].
  destr_pr P. unfold_pr. rewrite Pn, Nn in *. fnorm.
  assert (Rn : t_run k = run)
    by (apply Prun; intro X; rewrite X in Ph; discriminate Ph).
  assert (Cr : t_ph k <> CRestarting)
    by (intro X; rewrite X in Ph; discriminate Ph).
  destruct (Pnorst Cr) as [Ri Ro]. destruct Pord as [Po Pi].
  destruct Pnf as [Pc Pt].
  assert (W : ph = PPaused \/ ph = PTerm).
  { destruct (t_ph k) eqn:C; try discriminate Ph.
    - specialize (Ppsd eq_refl). destruct ph; auto; contradiction.
    - specialize (Pterm eq_refl). destruct ph; auto; contradiction. }
  assert (Ns : t_ph k <> CStop)
    by (intro X; rewrite X in Ph; discriminate Ph).
  destruct Pi as [Pi|Pi]; [contradiction|].
  destruct Pt as [Pt|Pt]; [contradiction|].
  split; [|split]; [destruct W as [->| ->]; apply orec_nil; auto..|
    destruct W as [->| ->]; apply irec_nil; auto|].
  apply (proto_decided c x _ run seq k' p); auto; try congruence.
  rewrite O'. cbn. exact W.
Qed.

(* An order's classes, run, and bits. *)
Lemma order_facts : forall c x run seq p, p_fn p <> FRestart ->
  p_trun p = run -> authorized c (p_req p) x (p_fn p) (p_bits p) = true ->
  is_ord (order_of p) = true /\ is_rst (order_of p) = false /\
  is_ntc (order_of p) = false /\ is_ans (order_of p) = false /\
  in_run_ok run seq (order_of p) /\ in_rec_ok c x (order_of p).
Proof.
  intros c x run seq p F T A. apply authorized_spec in A.
  unfold order_of. destruct (p_fn p) eqn:G; cbn;
    try (exfalso; apply F; reflexivity); repeat split; auto.
  all: destruct A as [[_ [X Y]]|[X _]]; auto; congruence.
Qed.

(* A request delivered to x: pending on it, its order or NOTIFY queued. *)
Lemma proto_target : forall c x ph run seq k k' o i p,
  proto_ok c x ph run seq k o i -> involved k = false ->
  phase_ok (p_fn p) (t_ph k) = true -> p_fn p <> FRestart -> x < c_n c ->
  p_req p < c_n c -> p_req p <> x -> p_own p = false ->
  authorized c (p_req p) x (p_fn p) (p_bits p) = true ->
  p_trun p = t_run k ->
  t_ph k' = t_ph k -> t_run k' = t_run k -> t_await k' = t_await k ->
  t_pend k' = Some p -> t_notice k' = t_notice k -> t_post k' = t_post k ->
  proto_ok c x ph run seq k' o (i ++ [order_of p]).
Proof.
  intros c x ph run seq k k' o i p P Iv Ph F Hx Hr Rq O Au T E1 E2 E3 E4 E5
    E6.
  apply involved_false in Iv. destruct Iv as [Pn [Aw Nn]].
  assert (C : t_ph k = CRun \/ t_ph k = CPaused).
  { apply phase_ok_spec in Ph. intuition congruence. }
  assert (Rn : t_run k = run).
  { apply (pr_run _ _ _ _ _ _ _ _ P). destruct C as [C|C]; rewrite C;
      discriminate. }
  destruct (order_facts c x run seq p F (eq_trans T Rn) Au)
    as [F1 [F2 [F3 [F4 [F5 F6]]]]].
  destr_pr P. constructor; unfold_pr; unfold report_ok in *;
    rewrite ?E1, ?E2, ?E3, ?E4, ?E5, ?E6, ?Pn, ?Nn, ?Aw in *; fnorm;
    rewrite ?F1, ?F2, ?F3, ?F4 in *; fnorm; auto;
    try (destruct C as [C|C]; rewrite C in *; discriminate).
  - intros p0 X. injection X as <-. unfold pend_ok. rewrite E1, E2.
    split; [exact Hx|]. split; [exact Hr|]. split; [exact T|].
    split; [split; intros X; [contradiction|destruct C as [C|C]; congruence]|].
    split; [intros X; contradiction|].
    split; [intros X; congruence|]. auto.
  - destruct (func_eqb (p_fn p) FRestart) eqn:G;
      [apply func_eqb_spec in G; contradiction|].
    left. destruct Pord as [Po [Ps|Pi]]; [destruct C as [C|C]; congruence|].
    rewrite Pi. auto.
  - intros r I. apply in_app_iff in I. destruct I as [I|[<-|[]]]; auto.
Qed.

(* The report of the request pending on x taken: x in the phase that
   the function sets, nothing pending on it. *)
Lemma proto_reported : forall c x ph run seq k k' o i p f n rq,
  proto_ok c x ph run seq k (OReport f n rq :: o) i ->
  t_pend k = Some p -> p_fn p = f -> f <> FRestart ->
  t_ph k' = reported_ph f (t_ph k) ->
  t_run k' = t_run k -> t_await k' = t_await k -> t_pend k' = None ->
  t_notice k' = t_notice k -> t_post k' = t_post k -> t_seq k' = t_seq k ->
  proto_ok c x ph run seq k' o i.
Proof.
  intros c x ph run seq k k' o i p f n rq P E F Fr E1 E2 E3 E4 E5 E6 E7.
  unfold reported_ph in E1.
  destruct (pr_pend _ _ _ _ _ _ _ _ P p E) as [_ [_ [_ [Pi _]]]].
  assert (Cr : t_ph k <> CRestarting)
    by (intro X; apply Pi in X; congruence).
  assert (Hn : t_notice k = None).
  { destruct (t_notice k) as [[y yr]|] eqn:N; auto.
    destruct (pr_notice _ _ _ _ _ _ _ _ P y yr N) as [X _]. congruence. }
  assert (Hp : t_post k = false).
  { destruct (t_post k) eqn:X; auto.
    apply (pr_post _ _ _ _ _ _ _ _ P) in X. contradiction. }
  assert (Hs : t_ph k <> CStop).
  { intro X. pose proof (pr_stop _ _ _ _ _ _ _ _ P X) as S.
    destruct ph; try contradiction. destruct S as [S _]. congruence. }
  assert (Ht : t_ph k <> CTerm).
  { intro X. pose proof (pr_term _ _ _ _ _ _ _ _ P X) as S.
    destruct ph; try contradiction. cbn in S. congruence. }
  pose proof (pr_ord _ _ _ _ _ _ _ _ P) as Po. unfold ord_flow in Po.
  rewrite E in Po. destruct (func_eqb (p_fn p) FRestart) eqn:G;
    [apply func_eqb_spec in G; congruence|].
  cbn in Po. destruct Po as [[_ X]|[Oi Or]]; [discriminate X|].
  assert (Rp : filter is_rep o = []) by (injection Or; intros; assumption).
  clear Or. rename Rp into Or.
  pose proof (pr_report _ _ _ _ _ _ _ _ P f n rq) as R. cbn in R.
  rewrite Or in R. specialize (R eq_refl).
  pose proof (shut_tail _ _ _ (pr_shut _ _ _ _ _ _ _ _ P) eq_refl) as Sh.
  destr_pr P. unfold_pr.
  rewrite Hn in Pnf. destruct Pnf as [Pc [Pt|Pt]]; [contradiction|].
  destruct (Pnorst Cr) as [Ri Ro]. specialize (Prun Cr).
  constructor; unfold_pr; unfold pend_ok, rst_flow in *;
    rewrite ?E1, ?E2, ?E3, ?E4, ?E5, ?E6, ?E7, ?Hn, ?Hp in *; fnorm;
    try (intros ? X; discriminate X); try (intros ? ? X; discriminate X);
    try (intros ? ? ? X; rewrite Or in X; discriminate X); auto.
  all: destruct f; try (exfalso; apply Fr; reflexivity); cbn in R |- *;
    try discriminate; subst; auto; try contradiction.
  all: try (intros r I; apply Pout; right; exact I).
  - intros A _. specialize (Pwtr A Cr).
    destruct ph as [| | | |[]| | | |]; auto. destruct Pwtr as [_ X]. auto.
  - intros X. rewrite (R X). exact I.
  - destruct ph as [| | | |w| | | |dr]; auto.
    + destruct Pwait as [X|[[X1 [X2 _]]|[[_ [X _]]|X]]];
        [left; exact X|right; left; split; [exact X1|split;
         [exact X2|discriminate]]|contradiction|right; right; right; exact X].
    + destruct Pwait as [X|X]; [contradiction|right; exact X].
    + exfalso. apply Cr. assumption.
Qed.

(* A requester's answer queued, and nothing awaited any more. *)
Lemma proto_answered : forall c x ph run seq k k' o i p a trun,
  proto_ok c x ph run seq k o i -> t_await k = true -> t_ph k = CRun ->
  p_rrun p = t_run k -> p_seq p = t_seq k ->
  t_ph k' = t_ph k -> t_run k' = t_run k -> t_await k' = false ->
  t_pend k' = t_pend k -> t_notice k' = t_notice k -> t_post k' = t_post k ->
  proto_ok c x ph run seq k' o (i ++ [IAnswer (p_seq p) a (p_rrun p) trun]).
Proof.
  intros c x ph run seq k k' o i p a trun P A C R S E1 E2 E3 E4 E5 E6.
  pose proof (pr_waiter _ _ _ _ _ _ _ _ P A ltac:(congruence)) as W.
  pose proof (pr_run _ _ _ _ _ _ _ _ P ltac:(congruence)) as Rn.
  destruct ph as [| | | |[]| | | |]; try contradiction.
  destruct W as [_ [Ws [Wq Wa]]].
  destr_pr P. constructor; unfold_pr; unfold pend_ok, rst_flow, report_ok in *;
    rewrite ?E1, ?E2, ?E3, ?E4, ?E5, ?E6, ?C in *; fnorm; rewrite ?Wa; auto;
    try congruence.
  - intros p0 X. destruct (Ppend p0 X) as [X1 [X2 [X3 [X4 [_ X6]]]]].
    do 4 (split; [assumption|]).
    split; [intros F; apply X4 in F; discriminate F|exact X6].
  - right. exists a, trun. cbn. rewrite S, R, Ws, Rn. auto.
  - right; right; right. cbn. discriminate.
  - intros r I. apply in_app_or in I. destruct I as [I|[I|[]]];
      [apply Pin; exact I|subst r; cbn; rewrite S, R, Ws, Rn; auto].
Qed.

(* The receipt of the notice in flight to x taken. *)
Lemma proto_noticed : forall c x ph run seq k k' o i n y yr,
  proto_ok c x ph run seq k (ONoticed n y yr :: o) i ->
  t_notice k = Some (y, yr) ->
  t_ph k' = t_ph k -> t_run k' = t_run k -> t_await k' = t_await k ->
  t_pend k' = t_pend k -> t_notice k' = None -> t_post k' = t_post k ->
  t_seq k' = t_seq k ->
  proto_ok c x ph run seq k' o i.
Proof.
  intros c x ph run seq k k' o i n y yr P N E1 E2 E3 E4 E5 E6 E7.
  pose proof (pr_ntc _ _ _ _ _ _ _ _ P) as Nf. unfold ntc_flow in Nf.
  rewrite N in Nf. destruct Nf as [rb [_ [[_ X]|[Ni Nr]]]];
    [discriminate X|].
  assert (Rc : filter is_rcp o = []) by (injection Nr; intros; assumption).
  destruct (pr_notice _ _ _ _ _ _ _ _ P y yr N) as [Pn [_ Cs]].
  pose proof (shut_tail _ _ _ (pr_shut _ _ _ _ _ _ _ _ P) eq_refl) as Sh.
  destr_pr P. constructor; unfold_pr; unfold pend_ok, rst_flow, report_ok in *;
    rewrite ?E1, ?E2, ?E3, ?E4, ?E5, ?E6, ?E7, ?Pn in *; fnorm; auto;
    try (intros ? X; discriminate X).
  - intros ? ? X. discriminate X.
  - intros S. destruct Cs as [X|X]; congruence.
  - intros r I. apply Pout. right. exact I.
Qed.

(* RESTARTED taken: the new run begun at hart 0, nothing queued to the
   hart, and the rest of its ring its new run's. *)
Lemma proto_back : forall c x ph run seq k k' o i p n dr,
  proto_ok c x ph run seq k (ORestarted n dr :: o) i ->
  t_ph k = CRestarting -> t_post k = false -> t_pend k = Some p ->
  t_ph k' = CRun -> t_run k' = t_run k -> t_await k' = false ->
  t_pend k' = None -> t_notice k' = t_notice k -> t_post k' = false ->
  i = [] /\ t_notice k = None /\ run = t_run k /\
  proto_ok c x ph run seq k' o [].
Proof.
  intros c x ph run seq k k' o i p n dr P C Po E E1 E2 E3 E4 E5 E6.
  destruct (pr_pend _ _ _ _ _ _ _ _ P p E) as [_ [_ [_ [Pi [Pr _]]]]].
  assert (F : p_fn p = FRestart) by (apply Pi; exact C).
  specialize (Pr F).
  assert (Hn : t_notice k = None).
  { destruct (t_notice k) as [[y yr]|] eqn:N; auto.
    destruct (pr_notice _ _ _ _ _ _ _ _ P y yr N) as [X _]. congruence. }
  destruct Pr as [[X _]|[[_ [_ [X _]]]|[[_ [_ [X _]]]|Pd]]];
    [congruence|discriminate X|discriminate X|].
  destruct Pd as [_ [Ri [Rr [Rph [dr' [rest [Ro Rs]]]]]]].
  assert (Ho : rest = o) by (injection Ro; intros; congruence).
  subst rest i.
  pose proof (pr_ord _ _ _ _ _ _ _ _ P) as Od. unfold ord_flow in Od.
  rewrite E, F in Od. cbn in Od. destruct Od as [_ Orp].
  pose proof (pr_ntc _ _ _ _ _ _ _ _ P) as Nt. unfold ntc_flow in Nt.
  rewrite Hn in Nt. cbn in Nt. destruct Nt as [Nrc _].
  pose proof (shut_tail _ _ _ (pr_shut _ _ _ _ _ _ _ _ P) eq_refl) as Sh.
  split; [reflexivity|]. split; [exact Hn|]. split; [exact Rr|].
  destr_pr P. constructor; unfold_pr; unfold pend_ok, rst_flow, report_ok in *;
    rewrite ?E1, ?E2, ?E3, ?E4, ?E5, ?E6, ?Hn, ?C in *; fnorm; auto;
    try (intros X; discriminate X); try (intros ? X; discriminate X);
    try (intros ? ? X; discriminate X).
  - intros f m rq X. rewrite Orp in X. discriminate X.
  - destruct ph; auto.
  - destruct ph as [| | | |w| | | |d0]; auto; try contradiction.
    + destruct Pwait as [X|[[_ [_ X]]|[[_ [_ [X|X]]]|X]]];
        [left; exact X|exfalso; apply X; reflexivity|congruence|
         exfalso; apply X; reflexivity|exfalso; apply X; reflexivity].
    + destruct Pwait as [X|X]; [discriminate X|right; exact X].
  - intros r I. apply Pout. right. exact I.
Qed.

(* SHUTDOWN taken: the hart stopped at hart 0, nothing pending on it,
   no notice in flight to it. *)
Lemma proto_shut0 : forall c x ph run seq k k' o i n,
  proto_ok c x ph run seq k (OShutdown n :: o) i -> t_ph k = CRun ->
  t_ph k' = CStop -> t_run k' = t_run k -> t_await k' = false ->
  t_pend k' = None -> t_notice k' = None -> t_post k' = false ->
  o = [] /\ ph = PStop /\ proto_ok c x ph run seq k' [] i.
Proof.
  intros c x ph run seq k k' o i n P C E1 E2 E3 E4 E5 E6.
  pose proof (pr_shut _ _ _ _ _ _ _ _ P) as Sh. unfold shut_ok in Sh.
  assert (Ph : ph = PStop)
    by (destruct ph; auto; cbn in Sh; discriminate Sh).
  subst ph. assert (Ho : o = []).
  { destruct Sh as [X|[pre [m [X Y]]]]; [cbn in X; discriminate X|].
    destruct pre as [|a pre]; cbn in X.
    - injection X; intros; assumption.
    - injection X; intros; subst; cbn in Y; discriminate Y. }
  subst o. split; [reflexivity|]. split; [reflexivity|].
  destr_pr P. constructor; unfold_pr; unfold pend_ok, rst_flow, report_ok in *;
    rewrite ?E1, ?E2, ?E3, ?E4, ?E5, ?E6, ?C in *; fnorm; auto;
    try (intros X; discriminate X); try (intros ? X; discriminate X);
    try (intros ? ? X; discriminate X).
  - intros ? ? ? X. discriminate X.
  - intros _. split; [apply Pnorst; discriminate|reflexivity].
  - intros _. apply Prun. discriminate.
  - intros r [].
Qed.

(* A decided restart's RESTART posted to its target. *)
Lemma proto_post : forall c x ph run seq k k' o i p,
  proto_ok c x ph run seq k o i -> t_post k = true -> t_pend k = Some p ->
  t_ph k' = t_ph k -> t_run k' = t_run k -> t_await k' = t_await k ->
  t_pend k' = t_pend k -> t_notice k' = t_notice k -> t_post k' = false ->
  proto_ok c x ph run seq k' o (i ++ [IOrder FRestart (p_req p) (t_run k)]).
Proof.
  intros c x ph run seq k k' o i p P Po E E1 E2 E3 E4 E5 E6.
  pose proof (pr_post _ _ _ _ _ _ _ _ P Po) as C.
  destruct (pr_pend _ _ _ _ _ _ _ _ P p E) as [Px [Pq [Pt [Pi [Pr Pw]]]]].
  assert (F : p_fn p = FRestart) by (apply Pi; exact C).
  specialize (Pr F).
  assert (Hn : t_notice k = None).
  { destruct (t_notice k) as [[y yr]|] eqn:N; auto.
    destruct (pr_notice _ _ _ _ _ _ _ _ P y yr N) as [X _]. congruence. }
  destruct Pr as [[_ [Ri [Ro [Rw Rr]]]]|[[X _]|[[X _]|[X _]]]];
    try congruence.
  subst i o. cbn [app].
  destr_pr P. constructor; unfold_pr; unfold pend_ok, rst_flow, report_ok in *;
    rewrite ?E1, ?E2, ?E3, ?E4, ?E5, ?E6, ?Hn, ?C, ?E in *; fnorm; auto;
    try (intros X; discriminate X); try (intros ? X; discriminate X);
    try (intros ? ? X; discriminate X); try (intros ? ? ? X; discriminate X).
  - intros p0 X. injection X; intros; subst p0.
    split; [exact Px|]. split; [exact Pq|]. split; [exact Pt|].
    split; [split; intros; [reflexivity|exact F]|].
    split; [intros _; right; left; repeat split; auto|exact Pw].
  - intros _ X. exfalso. apply X. reflexivity.
  - intros X. exfalso. apply X. reflexivity.
  - unfold waits_restart in Rw.
    destruct ph as [| | | |w| | | |d0]; auto;
      destruct (p_own p); try discriminate Rw;
      try (destruct Rw as [Y|Y]; discriminate Y).
    injection Rw; intros; subst w. right; right; left.
    split; [reflexivity|]. split; [reflexivity|]. right. discriminate.
  - intros r [X|[]]. subst r. cbn. split; [exact Rr|exact I].
Qed.

(* A restart's notice posted to x, if x receives one (4.7). *)
Lemma proto_notice_recv : forall c x ph run seq k o i y yr,
  proto_ok c x ph run seq k o i ->
  proto_ok c x ph run seq (notice_track c y yr x k) o
    (i ++ notice_in c y yr x k).
Proof.
  intros c x ph run seq k o i y yr P. unfold notice_track, notice_in.
  destruct (c_rbit c y x) as [rb|] eqn:Rb; cbn [is_some].
  2: { rewrite andb_false_r. cbn [andb]. rewrite app_nil_r. exact P. }
  rewrite andb_true_r.
  destruct ((x <? c_n c) && eligible k) eqn:G;
    [|rewrite app_nil_r; exact P].
  apply andb_true_iff in G. destruct G as [Gx Ge].
  apply Nat.ltb_lt in Gx. apply eligible_true in Ge.
  destruct Ge as [Cs Ge]. apply involved_false in Ge.
  destruct Ge as [Hp [Ha Hn]].
  assert (Cr : t_ph k <> CRestarting) by (destruct Cs; congruence).
  pose proof (pr_ntc _ _ _ _ _ _ _ _ P) as Nt. unfold ntc_flow in Nt.
  rewrite Hn in Nt. destruct Nt as [Nrc [X|Ni]];
    [destruct Cs; congruence|].
  pose proof (pr_run _ _ _ _ _ _ _ _ P Cr) as Rn.
  remember (set_notice (Some (y, yr)) k) as k' eqn:K.
  assert (E1 : t_ph k' = t_ph k) by (rewrite K; reflexivity).
  assert (E2 : t_run k' = t_run k) by (rewrite K; reflexivity).
  assert (E3 : t_await k' = t_await k) by (rewrite K; reflexivity).
  assert (E4 : t_pend k' = t_pend k) by (rewrite K; reflexivity).
  assert (E5 : t_notice k' = Some (y, yr)) by (rewrite K; reflexivity).
  assert (E6 : t_post k' = t_post k) by (rewrite K; reflexivity).
  destr_pr P. constructor; unfold_pr; unfold pend_ok, rst_flow, report_ok in *;
    rewrite ?E1, ?E2, ?E3, ?E4, ?E5, ?E6, ?Hp, ?Ha in *; fnorm; auto;
    try (intros X; discriminate X); try (intros ? X; discriminate X);
    try (intros ? ? X; discriminate X); try (intros ? ? ? X; discriminate X).
  - intros X. destruct Cs; congruence.
  - exists rb. split; [exact Rb|]. left. rewrite Ni.
    split; [reflexivity|exact Nrc].
  - intros r I. apply in_app_or in I. destruct I as [I|[I|[]]];
      [apply Pin; exact I|].
    subst r. cbn. split; [exact Rn|]. exists rb. split; [exact Rb|].
    reflexivity.
Qed.

(* ------------------------------------------------------------------ *)
(* Hart 0's steps                                                      *)
(* ------------------------------------------------------------------ *)

(* The state's fields under its setters. *)
Ltac sys_simp :=
  cbn [s_seal s_pub s_hart s_track s_out s_in s_failed set_hart set_track
       set_out set_in post_in post_out fails await answer_to] in *.

(* A step of hart 0: the harts and the sealed records unchanged. *)
Lemma inv_h0 : forall c s s', inv c s ->
  s_seal s' = s_seal s -> s_pub s' = s_pub s -> s_hart s' = s_hart s ->
  (forall x, proto_ok c x (pclass (h_ph (s_hart s x)))
     (h_run (s_hart s x)) (h_seq (s_hart s x)) (s_track s' x) (s_out s' x)
     (s_in s' x)) ->
  links (s_track s') -> rings (c_n c) (s_track s') (s_out s') ->
  inv c s'.
Proof.
  intros c s s' I E1 E2 E3 P L R. destruct I as [Is Ip Il _ _ _].
  constructor; rewrite ?E1, ?E2, ?E3; auto.
Qed.

(* A restart's notices posted (4.7). *)
Lemma inv_notices : forall c s y yr, inv c s -> inv c (notices s y yr).
Proof.
  intros c s y yr I. destruct I as [Is Ip Il Ipr Iln Irg].
  constructor; cbn [notices s_seal s_pub s_hart s_track s_out s_in]; auto.
  - intros x. rewrite Is. apply proto_notice_recv. apply Ipr.
  - apply (links_same (s_track s)); [exact Iln|]. intros x.
    unfold notice_track.
    match goal with |- context [if ?b then _ else _] => destruct b end;
      cbn; auto.
  - apply (rings_same _ (s_track s)); [exact Irg|]. intros x.
    unfold notice_track.
    match goal with |- context [if ?b then _ else _] => destruct b end;
      cbn; auto.
Qed.

(* The head of e's outbound ring taken, before its handler: e's
   position moved on by one. *)
Lemma take0_facts : forall c s e r rest s0, inv c s ->
  s_out s e = r :: rest ->
  s0 = set_out (set_track s e
         (set_taken (S (t_taken (s_track s e))) (s_track s e))) e rest ->
  s_seal s0 = c /\ s_pub s0 = s_pub s /\ s_hart s0 = s_hart s /\
  s_in s0 = s_in s /\ s_failed s0 = s_failed s /\
  s_track s0 e = set_taken (S (t_taken (s_track s e))) (s_track s e) /\
  s_out s0 e = rest /\
  (forall x, x <> e -> s_track s0 x = s_track s x /\
     s_out s0 x = s_out s x) /\
  links (s_track s0) /\ rings (c_n c) (s_track s0) (s_out s0).
Proof.
  intros c s e r rest s0 I O S0. subst s0. sys_simp.
  rewrite !upd_eq. split; [apply I|].
  do 6 (split; [reflexivity|]).
  split; [intros x X; rewrite !upd_ne by exact X; auto|].
  split.
  - apply (links_same (s_track s)); [apply I|]. intros x.
    destruct (Nat.eq_dec x e) as [->|X];
      [rewrite upd_eq|rewrite upd_ne by exact X]; cbn; auto.
  - apply rings_take with (r := r); [apply I|exact O].
Qed.

(* The requester's checks, passed. *)
Lemma requester_ok_true : forall k e q, requester_ok k e q = true ->
  q_run q = t_run k /\ t_ph k = CRun /\ t_await k = false /\
  q_seq q = S (t_seq k) /\
  (q_own q = true -> q_tgt q = e /\ q_fn q = FRestart).
Proof.
  intros k e q H. unfold requester_ok in H.
  destruct (Nat.eqb (q_run q) (t_run k)) eqn:E1; [|cbn in H; discriminate H].
  destruct (cphase_eqb (t_ph k) CRun) eqn:E2; [|cbn in H; discriminate H].
  destruct (t_await k) eqn:E3; [cbn in H; discriminate H|].
  destruct (Nat.eqb (q_seq q) (S (t_seq k))) eqn:E4;
    [|cbn in H; discriminate H].
  cbn in H. apply Nat.eqb_eq in E1. apply cphase_eqb_spec in E2.
  apply Nat.eqb_eq in E4. split; [exact E1|]. split; [exact E2|].
  split; [reflexivity|]. split; [exact E4|]. intros Ow. rewrite Ow in H.
  cbn in H. apply andb_true_iff in H. destruct H as [H1 H2].
  apply Nat.eqb_eq in H1. apply func_eqb_spec in H2. auto.
Qed.

(* The protocol's view of a VS domain whose two rings are empty. *)
Lemma proto_nil : forall c x ph run seq k o i,
  o = [] /\ i = [] /\ proto_ok c x ph run seq k [] [] ->
  proto_ok c x ph run seq k o i.
Proof.
  intros c x ph run seq k o i [-> [-> P]]. exact P.
Qed.

(* A request refused at once: its answer queued to its requester. *)
Lemma inv_refuse : forall c s e q rest s0 s1 a trun, inv c s ->
  s_out s e = ORequest q :: rest ->
  s0 = set_out (set_track s e
         (set_taken (S (t_taken (s_track s e))) (s_track s e))) e rest ->
  s1 = set_track s0 e (set_tseq (q_seq q)
         (set_taken (S (t_taken (s_track s e))) (s_track s e))) ->
  t_ph (s_track s e) = CRun -> t_await (s_track s e) = false ->
  inv c (answer_to s1 e q a trun).
Proof.
  intros c s e q rest s0 s1 a trun I O S0 S1 C A.
  pose proof (inv_proto _ _ I e) as Pe. rewrite O in Pe.
  pose proof (rings_take _ _ _ e _ rest (inv_rings _ _ I) O) as Rg.
  subst s1 s0. sys_simp.
  apply inv_h0 with (s := s); [exact I|reflexivity|reflexivity|
    reflexivity| | |]; sys_simp.
  - intros x. destruct (Nat.eq_dec x e) as [->|X].
    + rewrite !upd_eq. eapply proto_refuse; [exact Pe|exact C|exact A|..];
        reflexivity.
    + rewrite !upd_ne by exact X. apply I.
  - apply (links_same (s_track s)); [apply I|]. intros x.
    destruct (Nat.eq_dec x e) as [->|X];
      [rewrite !upd_eq|rewrite !upd_ne by exact X]; cbn; auto.
    split; [reflexivity|]. split; [reflexivity|]. intros X. congruence.
  - apply (rings_same _ _ _ _ Rg). intros x.
    destruct (Nat.eq_dec x e) as [->|X];
      [rewrite !upd_eq|rewrite !upd_ne by exact X]; cbn; auto.
Qed.

(* The pointwise updates at a known VS domain. *)
Ltac upd_simp :=
  repeat first [rewrite upd_eq | rewrite upd_ne by congruence].

(* A request delivered (4.4, 4.8): a restart decided on its target, or
   its order queued to it; its requester awaits the answer. *)
Lemma inv_deliver : forall c s e q rest s0 s1, inv c s ->
  s_out s e = ORequest q :: rest -> e < c_n c ->
  s0 = set_out (set_track s e
         (set_taken (S (t_taken (s_track s e))) (s_track s e))) e rest ->
  s1 = set_track s0 e (set_tseq (q_seq q)
         (set_taken (S (t_taken (s_track s e))) (s_track s e))) ->
  requester_ok (s_track s e) e q = true -> q_tgt q < c_n c ->
  decide c (s_track s1) e q = None ->
  inv c (deliver s1 e q).
Proof.
  intros c s e q rest s0 s1 I O He S0 S1 Rq Ht D.
  pose proof (inv_proto _ _ I e) as Pe. rewrite O in Pe.
  pose proof (rings_take _ _ _ e _ rest (inv_rings _ _ I) O) as Rg.
  apply requester_ok_true in Rq. destruct Rq as [Rr [Rc [Ra [Rs Ro]]]].
  apply decide_deliver in D. subst s1 s0. unfold deliver. cbv zeta.
  sys_simp.
  destruct D as [[Ow [Rst [Dp Dn]]]|[Ow [Tn [Au [Iv Ph]]]]].
  - destruct (Ro Ow) as [Tg Fr]. rewrite Ow. cbn [orb]. rewrite Tg in *.
    rewrite upd_eq in Dp, Dn. cbn in Dp, Dn.
    apply inv_h0 with (s := s); [exact I|reflexivity|reflexivity|
      reflexivity| | |]; sys_simp.
    + intros x. destruct (Nat.eq_dec x e) as [->|X].
      * upd_simp. apply proto_nil.
        eapply proto_own with (k := s_track s e) (q := q);
          [exact Pe|exact Ow|exact Rc|exact Dp|exact Dn|exact Rst|
           exact He|..]; cbn; try reflexivity; [exact Dn|exact Fr].
      * upd_simp. apply I.
    + eapply links_add with (k := s_track s) (t := e) (e := e);
        [apply I|exact Dp|exact Ra|exact Ra|upd_simp; reflexivity|
         reflexivity|..].
      * intros x X. upd_simp. reflexivity.
      * upd_simp. reflexivity.
      * intros x X. upd_simp. reflexivity.
      * intros x X. destruct (Nat.eq_dec x e) as [->|Y]; [congruence|].
        upd_simp. auto.
      * intros X. discriminate X.
    + eapply rings_restart with (t := e); [exact Rg|..].
      * intros x X. upd_simp. auto.
      * upd_simp. reflexivity.
      * upd_simp. reflexivity.
      * upd_simp. intros x. cbn.
        destruct (Nat.eq_dec x e) as [->|Y]; upd_simp; reflexivity.
  - rewrite Ow. cbn [orb]. rewrite !upd_ne in Iv, Ph by exact Tn.
    pose proof Iv as Iv'. apply involved_false in Iv'.
    destruct Iv' as [Tp [Ta Tnn]].
    pose proof (inv_proto _ _ I (q_tgt q)) as Pt.
    destruct (func_eqb (q_fn q) FRestart) eqn:Fr.
    + apply func_eqb_spec in Fr. sys_simp.
      apply inv_h0 with (s := s); [exact I|reflexivity|reflexivity|
        reflexivity| | |]; sys_simp.
      * intros x. destruct (Nat.eq_dec x (q_tgt q)) as [->|X1].
        -- upd_simp. apply proto_nil.
           eapply proto_rtarget with (k := s_track s (q_tgt q));
             [exact Pt|exact Iv|rewrite <- Fr; exact Ph|exact Ht|..];
             cbn; try reflexivity;
             [exact Tnn|exact Fr|cbn; congruence|exact He|
              rewrite Fr in Au; exact Au].
        -- destruct (Nat.eq_dec x e) as [->|X2].
           ++ upd_simp. eapply proto_await with (k := s_track s e) (q := q);
                [exact Pe|exact Ow|exact Rc|exact Ra|..]; reflexivity.
           ++ upd_simp. apply I.
      * eapply links_add with (k := s_track s) (t := q_tgt q) (e := e);
          [apply I|exact Tp|exact Ta|exact Ra|upd_simp; reflexivity|
           reflexivity|..].
        -- intros x X. destruct (Nat.eq_dec x e) as [->|Y]; upd_simp;
             reflexivity.
        -- upd_simp. reflexivity.
        -- intros x X. destruct (Nat.eq_dec x (q_tgt q)) as [->|Y];
             upd_simp; reflexivity.
        -- intros x X. destruct (Nat.eq_dec x e) as [->|Y1]; [congruence|].
           destruct (Nat.eq_dec x (q_tgt q)) as [->|Y2]; [congruence|].
           upd_simp. auto.
        -- intros _. upd_simp. cbn. auto.
      * eapply rings_restart with (t := q_tgt q); [exact Rg|..].
        -- intros x X. destruct (Nat.eq_dec x e) as [->|Y]; upd_simp;
             cbn; auto.
        -- upd_simp. reflexivity.
        -- upd_simp. reflexivity.
        -- upd_simp. intros x. cbn.
           destruct (Nat.eq_dec x e) as [->|Y]; upd_simp; reflexivity.
    + assert (Fn : q_fn q <> FRestart)
        by (intro X; rewrite X in Fr; cbn in Fr; discriminate Fr).
      sys_simp.
      apply inv_h0 with (s := s); [exact I|reflexivity|reflexivity|
        reflexivity| | |]; sys_simp.
      * intros x. destruct (Nat.eq_dec x (q_tgt q)) as [->|X1].
        -- upd_simp.
           eapply proto_target with (k := s_track s (q_tgt q))
             (p := mkPend e (q_fn q) false (q_bits q) (q_seq q) (q_run q)
                     (t_run (s_track s (q_tgt q))));
             [exact Pt|exact Iv|exact Ph|exact Fn|exact Ht|exact He|
              cbn; congruence|reflexivity|exact Au|reflexivity|..];
             reflexivity.
        -- destruct (Nat.eq_dec x e) as [->|X2].
           ++ upd_simp. eapply proto_await with (k := s_track s e) (q := q);
                [exact Pe|exact Ow|exact Rc|exact Ra|..]; reflexivity.
           ++ upd_simp. apply I.
      * eapply links_add with (k := s_track s) (t := q_tgt q) (e := e);
          [apply I|exact Tp|exact Ta|exact Ra|upd_simp; reflexivity|
           reflexivity|..].
        -- intros x X. destruct (Nat.eq_dec x e) as [->|Y]; upd_simp;
             reflexivity.
        -- upd_simp. reflexivity.
        -- intros x X. destruct (Nat.eq_dec x (q_tgt q)) as [->|Y];
             upd_simp; reflexivity.
        -- intros x X. destruct (Nat.eq_dec x e) as [->|Y1]; [congruence|].
           destruct (Nat.eq_dec x (q_tgt q)) as [->|Y2]; [congruence|].
           upd_simp. auto.
        -- intros _. upd_simp. cbn. auto.
      * apply (rings_same _ _ _ _ Rg). intros x.
        destruct (Nat.eq_dec x e) as [->|Y1]; [upd_simp; cbn; auto|].
        destruct (Nat.eq_dec x (q_tgt q)) as [->|Y2]; upd_simp; cbn; auto.
Qed.

(* A track's fields under its setters. *)
Ltac trk_simp :=
  cbn [t_ph t_run t_seq t_await t_pend t_notice t_post t_taken t_mark
       set_taken set_tseq set_await set_pend set_notice set_post set_tph]
    in *.

(* A request taken by hart 0 (4.4, 4.8). *)
Lemma inv_request : forall c s e q rest s0, inv c s ->
  s_out s e = ORequest q :: rest -> e < c_n c ->
  s0 = set_out (set_track s e
         (set_taken (S (t_taken (s_track s e))) (s_track s e))) e rest ->
  s_failed (on_request s0 e (t_taken (s_track s e)) q) = false ->
  inv c (on_request s0 e (t_taken (s_track s e)) q).
Proof.
  intros c s e q rest s0 I O He S0 F.
  destruct (take0_facts c s e _ rest s0 I O S0)
    as [Z1 [_ [_ [_ [_ [Z6 _]]]]]].
  unfold on_request in *. cbv zeta in *. rewrite Z1, Z6 in *.
  change (requester_ok (set_taken (S (t_taken (s_track s e)))
            (s_track s e)) e q) with (requester_ok (s_track s e) e q) in *.
  destruct (requester_ok (s_track s e) e q) eqn:Rq; cbn [negb] in *;
    [|sys_simp; discriminate F].
  pose proof (requester_ok_true _ _ _ Rq) as [_ [C [A _]]].
  destruct ((c_n c <=? q_tgt q) ||
            (func_eqb (q_fn q) FNotify && is_nil (q_bits q))) eqn:Pm;
    [apply (inv_refuse c s e q rest s0 _ _ _ I O S0 eq_refl C A)|].
  apply orb_false_iff in Pm. destruct Pm as [Pm _].
  apply Nat.leb_gt in Pm.
  match goal with
  | |- context [if ?b then answer_to _ _ _ _ _ else _] =>
      destruct b;
        [apply (inv_refuse c s e q rest s0 _ _ _ I O S0 eq_refl C A)|]
  end.
  match goal with
  | |- context [match ?d with Some _ => _ | None => _ end] =>
      destruct d as [a|] eqn:D;
        [apply (inv_refuse c s e q rest s0 _ _ _ I O S0 eq_refl C A)|]
  end.
  eapply inv_deliver; [exact I|exact O|exact He|exact S0|reflexivity|
    exact Rq|exact Pm|exact D].
Qed.

(* The pointwise updates at a known VS domain, in a hypothesis. *)
Ltac upd_simp_in H :=
  repeat first [rewrite upd_eq in H | rewrite upd_ne in H by congruence].

(* A report on its way from a VS domain that awaits an answer is neither
   a pause's nor a terminate's, and that VS domain runs at hart 0. *)
Lemma report_await : forall c x ph run seq k o i p f n rq,
  proto_ok c x ph run seq k (OReport f n rq :: o) i -> t_pend k = Some p ->
  p_fn p = f -> f <> FRestart -> t_await k = true ->
  t_ph k = CRun /\ f <> FPause /\ f <> FTerm.
Proof.
  intros c x ph run seq k o i p f n rq P E F Fr A.
  destruct (pr_pend _ _ _ _ _ _ _ _ P p E) as [_ [_ [_ [Pi _]]]].
  assert (Cr : t_ph k <> CRestarting)
    by (intro X; apply Pi in X; congruence).
  pose proof (pr_waiter _ _ _ _ _ _ _ _ P A Cr) as W.
  pose proof (pr_ord _ _ _ _ _ _ _ _ P) as Po. unfold ord_flow in Po.
  rewrite E in Po. destruct (func_eqb (p_fn p) FRestart) eqn:G;
    [apply func_eqb_spec in G; congruence|].
  cbn in Po. destruct Po as [[_ X]|[_ Or]]; [discriminate X|].
  assert (Rp : filter is_rep o = []) by (injection Or; intros; assumption).
  pose proof (pr_report _ _ _ _ _ _ _ _ P f n rq) as R. cbn in R.
  rewrite Rp in R. specialize (R eq_refl).
  unfold waiter_ok in W. destruct ph as [| | | |[]| | | |]; try contradiction.
  destruct W as [Wc _]. split; [exact Wc|].
  unfold report_ok in R.
  split; intro X; rewrite X in R; cbn in R; discriminate R.
Qed.

(* A report taken (4.4): the request cleared, the target's phase set, its
   requester answered. *)
Lemma inv_on_report : forall c s e f n rq rest s0, inv c s ->
  s_out s e = OReport f n rq :: rest ->
  s0 = set_out (set_track s e
         (set_taken (S (t_taken (s_track s e))) (s_track s e))) e rest ->
  s_failed (on_report s0 e f n rq) = false ->
  inv c (on_report s0 e f n rq).
Proof.
  intros c s e f n rq rest s0 I O S0 F.
  pose proof (inv_proto _ _ I e) as Pe. rewrite O in Pe.
  pose proof (rings_take _ _ _ e _ rest (inv_rings _ _ I) O) as Rg.
  subst s0. unfold on_report in *. cbv zeta in *. sys_simp.
  rewrite upd_eq in *. trk_simp.
  destruct (t_pend (s_track s e)) as [p|] eqn:E;
    [|sys_simp; discriminate F].
  destruct (func_eqb (p_fn p) f && (p_req p =? rq) && negb (p_own p) &&
            negb (func_eqb f FRestart) && (n =? p_trun p)) eqn:G;
    [|sys_simp; discriminate F].
  repeat rewrite andb_true_iff in G.
  destruct G as [[[[G1 G2] G3] G4] G5].
  apply func_eqb_spec in G1. apply Nat.eqb_eq in G2.
  apply negb_true_iff in G3. apply negb_true_iff in G4.
  assert (Fr : f <> FRestart)
    by (intro X; rewrite X in G4; cbn in G4; discriminate G4).
  subst rq.
  destruct (pr_pend _ _ _ _ _ _ _ _ Pe p E)
    as [_ [_ [_ [_ [_ [_ Po]]]]]].
  destruct (Po G3) as [Ne _].
  destruct (ln_reqr _ (inv_links _ _ I) e p E) as [Ra Rr].
  destruct (Rr G3) as [Rc [Rrun Rseq]].
  apply inv_h0 with (s := s); [exact I|reflexivity|reflexivity|
    reflexivity| | |]; sys_simp.
  - intros x. destruct (Nat.eq_dec x (p_req p)) as [->|X1].
    + upd_simp. eapply proto_answered with (k := s_track s (p_req p));
        [apply I|exact Ra|exact Rc|exact Rrun|exact Rseq|..]; reflexivity.
    + destruct (Nat.eq_dec x e) as [->|X2].
      * upd_simp. eapply proto_reported with (k := s_track s e) (p := p);
          [exact Pe|exact E|exact G1|exact Fr|..]; reflexivity.
      * upd_simp. apply I.
  - eapply links_del with (k := s_track s) (e := e) (p := p);
      [apply I|exact E|upd_simp; reflexivity|..].
    + intros x X. destruct (Nat.eq_dec x (p_req p)) as [->|Y]; upd_simp;
        reflexivity.
    + upd_simp. reflexivity.
    + intros x X. destruct (Nat.eq_dec x e) as [->|Y]; upd_simp;
        reflexivity.
    + intros x X. destruct (Nat.eq_dec x (p_req p)) as [->|Y1].
      * upd_simp_in X. cbn in X. discriminate X.
      * destruct (Nat.eq_dec x e) as [->|Y2].
        -- upd_simp_in X. cbn in X. upd_simp.
           destruct (report_await _ _ _ _ _ _ _ _ _ _ _ _ Pe E G1 Fr X)
             as [Rc' [Np Nt]].
           destruct f; try contradiction; cbn; repeat split; congruence.
        -- upd_simp. auto.
  - apply (rings_same _ _ _ _ Rg). intros x.
    destruct (Nat.eq_dec x e) as [->|Y1]; [upd_simp; cbn; auto|].
    destruct (Nat.eq_dec x (p_req p)) as [->|Y2]; upd_simp; cbn; auto.
Qed.

(* A notice's receipt taken (4.7). *)
Lemma inv_on_noticed : forall c s e n y yr rest s0, inv c s ->
  s_out s e = ONoticed n y yr :: rest ->
  s0 = set_out (set_track s e
         (set_taken (S (t_taken (s_track s e))) (s_track s e))) e rest ->
  s_failed (on_noticed s0 e n y yr) = false ->
  inv c (on_noticed s0 e n y yr).
Proof.
  intros c s e n y yr rest s0 I O S0 F.
  pose proof (inv_proto _ _ I e) as Pe. rewrite O in Pe.
  pose proof (rings_take _ _ _ e _ rest (inv_rings _ _ I) O) as Rg.
  subst s0. unfold on_noticed in *. cbv zeta in *. sys_simp.
  rewrite upd_eq in *. trk_simp.
  destruct (t_notice (s_track s e)) as [[y' yr']|] eqn:N;
    [|sys_simp; discriminate F].
  match goal with
  | |- context [if ?b then _ else _] => destruct b eqn:G
  end; [|sys_simp; discriminate F].
  repeat rewrite andb_true_iff in G. destruct G as [[G1 G2] _].
  apply Nat.eqb_eq in G1. apply Nat.eqb_eq in G2. subst y' yr'.
  sys_simp.
  apply inv_h0 with (s := s); [exact I|reflexivity|reflexivity|
    reflexivity| | |]; sys_simp.
  - intros x. destruct (Nat.eq_dec x e) as [->|X]; upd_simp.
    + eapply proto_noticed with (k := s_track s e); [exact Pe|exact N|..];
        reflexivity.
    + apply I.
  - apply (links_same (s_track s)); [apply I|]. intros x.
    destruct (Nat.eq_dec x e) as [->|X]; upd_simp; cbn; auto.
  - apply (rings_same _ _ _ _ Rg). intros x.
    destruct (Nat.eq_dec x e) as [->|X]; upd_simp; cbn; auto.
Qed.

(* The target of a peer's restart awaits no answer of its own. *)
Lemma peer_await : forall c s e p, inv c s ->
  t_ph (s_track s e) = CRestarting -> t_pend (s_track s e) = Some p ->
  p_own p = false -> t_await (s_track s e) = false.
Proof.
  intros c s e p I C E Ow.
  destruct (t_await (s_track s e)) eqn:A; [|reflexivity].
  destruct (ln_await _ (inv_links _ _ I) e A) as [t [p' [E' R']]].
  destruct (ln_reqr _ (inv_links _ _ I) t p' E') as [_ Rq].
  destruct (p_own p') eqn:Ow'.
  - destruct (pr_pend _ _ _ _ _ _ _ _ (inv_proto _ _ I t) p' E')
      as [_ [_ [_ [_ [_ [Po _]]]]]].
    destruct (Po Ow') as [X _]. rewrite R' in X. subst t.
    rewrite E in E'. injection E'; intros; subst p'. congruence.
  - destruct (Rq eq_refl) as [X _]. rewrite R' in X. congruence.
Qed.

(* RESTARTED taken, the hart's inbound ring named as it is. *)
Lemma proto_back_ok : forall c x ph run seq k k' o i p n dr,
  proto_ok c x ph run seq k (ORestarted n dr :: o) i ->
  t_ph k = CRestarting -> t_post k = false -> t_pend k = Some p ->
  t_ph k' = CRun -> t_run k' = t_run k -> t_await k' = false ->
  t_pend k' = None -> t_notice k' = t_notice k -> t_post k' = false ->
  proto_ok c x ph run seq k' o i.
Proof.
  intros c x ph run seq k k' o i p n dr P H1 H2 H3 H4 H5 H6 H7 H8 H9.
  destruct (proto_back c x ph run seq k k' o i p n dr P H1 H2 H3 H4 H5 H6
              H7 H8 H9) as [-> [_ [_ Q]]].
  exact Q.
Qed.

(* RESTARTED taken (4.4, 4.7): the target in its new run, a peer's
   request answered, then the restart's notices. *)
Lemma inv_on_restarted : forall c s e n dr rest s0, inv c s ->
  s_out s e = ORestarted n dr :: rest ->
  s0 = set_out (set_track s e
         (set_taken (S (t_taken (s_track s e))) (s_track s e))) e rest ->
  s_failed (on_restarted s0 e n) = false ->
  inv c (on_restarted s0 e n).
Proof.
  intros c s e n dr rest s0 I O S0 F.
  pose proof (inv_proto _ _ I e) as Pe. rewrite O in Pe.
  pose proof (rings_take _ _ _ e _ rest (inv_rings _ _ I) O) as Rg.
  subst s0. unfold on_restarted in *. cbv zeta in *. sys_simp.
  rewrite upd_eq in *. trk_simp.
  destruct (t_pend (s_track s e)) as [p|] eqn:E;
    [|sys_simp; discriminate F].
  match goal with
  | |- context [if ?b then _ else _] => destruct b eqn:G
  end; [|sys_simp; discriminate F].
  repeat rewrite andb_true_iff in G.
  destruct G as [[[[G1 G2] G3] _] _].
  apply cphase_eqb_spec in G1. apply negb_true_iff in G2.
  apply func_eqb_spec in G3.
  apply inv_notices.
  destruct (pr_pend _ _ _ _ _ _ _ _ Pe p E)
    as [_ [_ [_ [_ [_ [Pw Po]]]]]].
  destruct (p_own p) eqn:Ow.
  - destruct (Pw eq_refl) as [Rq _]. sys_simp.
    apply inv_h0 with (s := s); [exact I|reflexivity|reflexivity|
      reflexivity| | |]; sys_simp.
    + intros x. destruct (Nat.eq_dec x e) as [->|X]; upd_simp.
      * eapply proto_back_ok with (k := s_track s e) (p := p);
          [exact Pe|exact G1|exact G2|exact E|..]; reflexivity.
      * apply I.
    + eapply links_del with (k := s_track s) (e := e) (p := p);
        [apply I|exact E|upd_simp; reflexivity|..]; rewrite ?Rq.
      * intros x X. upd_simp. reflexivity.
      * upd_simp. reflexivity.
      * intros x X. upd_simp. reflexivity.
      * intros x X. destruct (Nat.eq_dec x e) as [->|Y].
        -- upd_simp_in X. cbn in X. discriminate X.
        -- upd_simp. auto.
    + apply (rings_same _ _ _ _ Rg). intros x.
      destruct (Nat.eq_dec x e) as [->|X]; upd_simp; cbn; auto.
  - destruct (Po eq_refl) as [Ne _].
    pose proof (peer_await c s e p I G1 E Ow) as Ae.
    destruct (ln_reqr _ (inv_links _ _ I) e p E) as [Ra Rr].
    destruct (Rr Ow) as [Rc [Rrun Rseq]]. sys_simp.
    apply inv_h0 with (s := s); [exact I|reflexivity|reflexivity|
      reflexivity| | |]; sys_simp.
    + intros x. destruct (Nat.eq_dec x (p_req p)) as [->|X1].
      * upd_simp. eapply proto_answered with (k := s_track s (p_req p));
          [apply I|exact Ra|exact Rc|exact Rrun|exact Rseq|..];
          reflexivity.
      * destruct (Nat.eq_dec x e) as [->|X2]; upd_simp.
        -- eapply proto_back_ok with (k := s_track s e) (p := p);
             [exact Pe|exact G1|exact G2|exact E|..]; reflexivity.
        -- apply I.
    + eapply links_del with (k := s_track s) (e := e) (p := p);
        [apply I|exact E|upd_simp; reflexivity|..].
      * intros x X. destruct (Nat.eq_dec x (p_req p)) as [->|Y];
          upd_simp; reflexivity.
      * upd_simp. reflexivity.
      * intros x X. destruct (Nat.eq_dec x e) as [->|Y]; upd_simp;
          cbn; auto.
      * intros x X. destruct (Nat.eq_dec x (p_req p)) as [->|Y1].
        -- upd_simp_in X. cbn in X. discriminate X.
        -- destruct (Nat.eq_dec x e) as [->|Y2].
           ++ upd_simp_in X. cbn in X. discriminate X.
           ++ upd_simp. auto.
    + apply (rings_same _ _ _ _ Rg). intros x.
      destruct (Nat.eq_dec x e) as [->|Y1]; [upd_simp; cbn; auto|].
      destruct (Nat.eq_dec x (p_req p)) as [->|Y2]; upd_simp; cbn; auto.
Qed.

(* SHUTDOWN taken, the hart's outbound ring named as it is. *)
Lemma proto_shut_ok : forall c x ph run seq k k' o i n,
  proto_ok c x ph run seq k (OShutdown n :: o) i -> t_ph k = CRun ->
  t_ph k' = CStop -> t_run k' = t_run k -> t_await k' = false ->
  t_pend k' = None -> t_notice k' = None -> t_post k' = false ->
  proto_ok c x ph run seq k' o i.
Proof.
  intros c x ph run seq k k' o i n P H1 H2 H3 H4 H5 H6 H7.
  destruct (proto_shut0 c x ph run seq k k' o i n P H1 H2 H3 H4 H5 H6 H7)
    as [-> [_ Q]].
  exact Q.
Qed.

(* SHUTDOWN taken (4.4, 4.7): the VS domain stopped; a request pending on
   it answered INVALID_STATE; a notice in flight to it dropped. *)
Lemma inv_on_shutdown : forall c s e n rest s0, inv c s ->
  s_out s e = OShutdown n :: rest ->
  s0 = set_out (set_track s e
         (set_taken (S (t_taken (s_track s e))) (s_track s e))) e rest ->
  s_failed (on_shutdown s0 e n) = false ->
  inv c (on_shutdown s0 e n).
Proof.
  intros c s e n rest s0 I O S0 F.
  pose proof (inv_proto _ _ I e) as Pe. rewrite O in Pe.
  pose proof (rings_take _ _ _ e _ rest (inv_rings _ _ I) O) as Rg.
  subst s0. unfold on_shutdown in *. cbv zeta in *. sys_simp.
  rewrite upd_eq in *. trk_simp.
  match goal with
  | |- context [if ?b then _ else _] => destruct b eqn:G
  end; [|sys_simp; discriminate F].
  repeat rewrite andb_true_iff in G. destruct G as [[G1 G2] _].
  apply cphase_eqb_spec in G1. apply negb_true_iff in G2.
  destruct (t_pend (s_track s e)) as [p|] eqn:E.
  - destruct (pr_pend _ _ _ _ _ _ _ _ Pe p E)
      as [_ [_ [_ [Pi [_ [Pw Po]]]]]].
    assert (Ow : p_own p = false).
    { destruct (p_own p) eqn:X; auto. destruct (Pw eq_refl) as [_ [Y _]].
      apply Pi in Y. congruence. }
    destruct (Po Ow) as [Ne _].
    destruct (ln_reqr _ (inv_links _ _ I) e p E) as [Ra Rr].
    destruct (Rr Ow) as [Rc [Rrun Rseq]]. sys_simp.
    apply inv_h0 with (s := s); [exact I|reflexivity|reflexivity|
      reflexivity| | |]; sys_simp.
    + intros x. destruct (Nat.eq_dec x (p_req p)) as [->|X1].
      * upd_simp. eapply proto_answered with (k := s_track s (p_req p));
          [apply I|exact Ra|exact Rc|exact Rrun|exact Rseq|..];
          reflexivity.
      * destruct (Nat.eq_dec x e) as [->|X2]; upd_simp.
        -- eapply proto_shut_ok with (k := s_track s e);
             [exact Pe|exact G1|..]; reflexivity.
        -- apply I.
    + eapply links_del with (k := s_track s) (e := e) (p := p);
        [apply I|exact E|upd_simp; reflexivity|..].
      * intros x X. destruct (Nat.eq_dec x (p_req p)) as [->|Y];
          upd_simp; reflexivity.
      * upd_simp. reflexivity.
      * intros x X. destruct (Nat.eq_dec x e) as [->|Y]; upd_simp;
          cbn; auto.
      * intros x X. destruct (Nat.eq_dec x (p_req p)) as [->|Y1].
        -- upd_simp_in X. cbn in X. discriminate X.
        -- destruct (Nat.eq_dec x e) as [->|Y2].
           ++ upd_simp_in X. cbn in X. discriminate X.
           ++ upd_simp. auto.
    + apply (rings_same _ _ _ _ Rg). intros x.
      destruct (Nat.eq_dec x e) as [->|Y1]; [upd_simp; cbn; auto|].
      destruct (Nat.eq_dec x (p_req p)) as [->|Y2]; upd_simp; cbn; auto.
  - sys_simp.
    apply inv_h0 with (s := s); [exact I|reflexivity|reflexivity|
      reflexivity| | |]; sys_simp.
    + intros x. destruct (Nat.eq_dec x e) as [->|X]; upd_simp.
      * eapply proto_shut_ok with (k := s_track s e);
          [exact Pe|exact G1|..]; reflexivity.
      * apply I.
    + apply (links_same (s_track s)); [apply I|]. intros x.
      destruct (Nat.eq_dec x e) as [->|X]; upd_simp; cbn; auto.
      rewrite E, G2. split; [reflexivity|]. split; [reflexivity|].
      intros Y. discriminate Y.
    + apply (rings_same _ _ _ _ Rg). intros x.
      destruct (Nat.eq_dec x e) as [->|X]; upd_simp; cbn; auto.
Qed.

(* LTake e: the head of e's outbound ring taken by hart 0. *)
Lemma inv_take : forall c s e s', inv c s ->
  step s (LTake e) = Some s' -> s_failed s' = false -> inv c s'.
Proof.
  intros c s e s' I S F. apply step_take_inv in S.
  destruct S as [_ [He [r [rest [O ->]]]]].
  rewrite (inv_seal _ _ I) in He.
  destruct r as [q|f n rq|n y yr|n dr|n]; cbn [take_record] in *.
  - eapply inv_request; [exact I|exact O|exact He|reflexivity|exact F].
  - eapply inv_on_report; [exact I|exact O|reflexivity|exact F].
  - eapply inv_on_noticed; [exact I|exact O|reflexivity|exact F].
  - eapply inv_on_restarted; [exact I|exact O|reflexivity|exact F].
  - eapply inv_on_shutdown; [exact I|exact O|reflexivity|exact F].
Qed.

(* LPost t: a decided restart's RESTART posted. *)
Lemma inv_lpost : forall c s t s', inv c s ->
  step s (LPost t) = Some s' -> s_failed s' = false -> inv c s'.
Proof.
  intros c s t s' I S F. apply step_post_inv in S.
  destruct S as [_ [_ [Po [_ [[p [E ->]]|[_ ->]]]]]];
    [|cbn in F; discriminate F].
  sys_simp. apply inv_h0 with (s := s); [exact I|reflexivity|reflexivity|
    reflexivity| | |]; sys_simp.
  - intros x. destruct (Nat.eq_dec x t) as [->|X]; upd_simp.
    + eapply proto_post; [apply I|exact Po|exact E|..]; reflexivity.
    + apply I.
  - apply (links_same (s_track s)); [apply I|]. intros x.
    destruct (Nat.eq_dec x t) as [->|X]; upd_simp; cbn; auto.
  - apply (rings_same _ (s_track s)); [apply I|]. intros x.
    destruct (Nat.eq_dec x t) as [->|X]; upd_simp; cbn; auto.
Qed.

(* Each step to a live state keeps the invariant. *)
Lemma inv_step : forall c s l s', wf c -> inv c s ->
  step s l = Some s' -> s_failed s' = false -> inv c s'.
Proof.
  intros c s l s' W I S F.
  destruct l as [d g|d|d|d|d|d|e|t|].
  - exact (inv_guest c s d g s' I S F).
  - exact (inv_install c s d s' I S).
  - exact (inv_enter c s d s' I S).
  - exact (inv_exit c s d s' I S).
  - exact (inv_serve c s d s' W I S F).
  - exact (inv_report c s d s' I S).
  - exact (inv_take c s e s' I S F).
  - exact (inv_lpost c s t s' I S F).
  - apply step_fail_inv in S. destruct S as [_ ->]. cbn in F.
    discriminate F.
Qed.

(* A live state that a run reaches. *)
Lemma inv_reach : forall c s, wf c -> reach c s -> s_failed s = false ->
  inv c s.
Proof.
  intros c s W R. induction R as [|s l s' R IH S]; intros F.
  - apply inv_init.
  - apply (inv_step c s l s' W); [|exact S|exact F]. apply IH.
    destruct (s_failed s) eqn:X; [|reflexivity].
    rewrite (step_failed s l X) in S. discriminate S.
Qed.
